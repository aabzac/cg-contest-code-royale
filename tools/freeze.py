"""Freeze the current bot as a new version in one command (2026-11-14, the user's decision after v16's freeze took 43 minutes).

Usage (from the repository root, in the worktree or the main checkout; Python 3.10+, Git, the JDK of the build):
  python -B -I tools/freeze.py vNN "K=v[,K2=v]" "<what the version is, one sentence>" --block K
         [--ru "<the visualizer's description in Russian>"] [--experiment docs/data/exp-...] [--screen "<the screen's verdict>"]
         [--opp v01] [--games 30] [--seed-base 5000] [--main <main checkout>] [--kit <cg-agent-kit checkout>]
         [--co-author "<name> <email>"] [--no-commit] [--no-merge] [--skip-checks] [--dry-run]

What it does, each step timed and printed:
  1. the defaults: cr/bot/current/Params.java gets the new values (the old ones go into the version-chain tests);
  2. the frozen copy: cr.bot.vNN.GreedyBot, RoutePlanner and Params from cr.bot.current (the package, the class name, the
     frozen header, name(), queenSteps() left out; since 2026-11-14 every frozen version from v17 on has its own Params
     class, v01-v16 share cr.bot.Params); versions/vNN.properties = the fields of the new Params.java with their defaults;
     BotFactory (create and describe on the version's own class); LocalGames (the choice, the default opponent, the snapshot list), the
     visualizer's fallback and docs, the version ranges of .ai/project.md; MainBotTest (the old values appended to every
     older parameter string that does not carry the field already: a field that changes a second time keeps the older
     versions' own values; a constant for the previous version, its test renamed to withVPREVParams..., a new
     withDefaultsCurrentPlaysAsVNN on the fixture seeds and the screen block's first maps), BotFactoryTest (the chain through
     restricted(), the live defaults, the version list), LocalGamesTest (the count and the default opponent); then the kit's
     synchronizer (.ai/sync.py sync . --source <kit>), so that AGENTS.md follows .ai/project.md (since 2026-11-15);
  3. the targeted tests (MainBotTest, BotFactoryTest, StrategyParamsTest, LocalGamesTest): a test that pins an older
     default fails here and is left to the human (the script stops and names it);
  4. the identity: current at its defaults against vNN repeats vNN's mirror on 100 development maps;
  5. the artifact: submit, procCheck against one opponent on --games maps, playsAs vNN, the kept copy in the main
     checkout's artifacts/<8 hex>/Player.java;
  6. the records: a DEVLOG entry and STATUS's champion lines (BOTS' version row and the architecture page come when
     the version is selected by P1);
  7. git add -A (stray __pycache__ dropped), a clean export of the staged tree rebuilt into the same artifact bytes, the
     commit; the fast-forward of master in the main checkout when its tracked files are clean.
--dry-run performs the text transformations in memory and prints what would change, runs nothing and writes nothing.
The full test suite is not run here: run ./gradlew test once in the main checkout after the merge.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import date

ROOT = os.getcwd()
WIN = sys.platform.startswith("win")

FILES = {
    "params": "src/main/java/cr/bot/current/Params.java",
    "main_bot": "src/main/java/cr/bot/current/MainBot.java",
    "route": "src/main/java/cr/bot/current/RoutePlanner.java",
    "factory": "src/main/java/cr/bot/BotFactory.java",
    "local_games": "src/main/java/cr/tools/LocalGames.java",
    "local_js": "visualizer/local.js",
    "visualizer_md": "docs/visualizer.md",
    "project_md": ".ai/project.md",
    "main_bot_test": "src/test/java/cr/bot/current/MainBotTest.java",
    "factory_test": "src/test/java/cr/bot/BotFactoryTest.java",
    "local_games_test": "src/test/java/cr/tools/LocalGamesTest.java",
    "status": "docs/STATUS.md",
    "devlog": "docs/DEVLOG.md",
}
VERSIONS_DIR = "src/main/resources/cr/bot/versions"
FIXTURE_SEEDS = (100000, 110135, 10394, 10477)


class FreezeError(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise FreezeError(msg)


def nl_of(s):
    return "\r\n" if "\r\n" in s else "\n"


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def replace_once(text, old, new, where, n=1):
    c = text.count(old)
    check(c == n, "%s: expected %d of %r, found %d" % (where, n, old[:80], c))
    return text.replace(old, new)


def parse_params(spec):
    """"K=v,K2=v" -> [(K, v)], integers only, no repeats."""
    out = []
    for kv in spec.split(","):
        kv = kv.strip()
        if not kv:
            continue
        check("=" in kv, "bad parameter %r" % kv)
        k, v = kv.split("=", 1)
        k, v = k.strip(), v.strip()
        check(re.fullmatch(r"[A-Z][A-Z0-9_]*", k) is not None, "bad parameter name %r" % k)
        check(re.fullmatch(r"-?\d+", v) is not None, "the value of %s must be an integer, not %r" % (k, v))
        check(k not in [x[0] for x in out], "parameter %s given twice" % k)
        out.append((k, v))
    check(out, "no parameters")
    return out


def version_number(v):
    m = re.fullmatch(r"v(\d{2})", v)
    check(m is not None, "a version is vNN, not %r" % v)
    return int(m.group(1))


# --- the text transformations (pure; each asserts its anchors) ---

def set_defaults(params_java, changes):
    """Returns (text, {key: old value}) with Params' defaults set to the new values."""
    old = {}
    for k, v in changes:
        pat = re.compile(r"^(\s*public (?:int|long) %s = )(-?\d+);" % re.escape(k), re.M)
        ms = pat.findall(params_java)
        check(len(ms) == 1, "Params.java: field %s found %d times" % (k, len(ms)))
        old[k] = ms[0][1]
        check(old[k] != v, "Params.java: %s already is %s" % (k, v))
        params_java = pat.sub(lambda m: m.group(1) + v + ";", params_java)
    return params_java, old


def frozen_copy(main_bot, version, prev, today, description, params_text):
    nl = nl_of(main_bot)
    i = main_bot.find("/**" + nl + " * ")
    check(i >= 0, "MainBot: the class javadoc not found")
    header = (" * %s (frozen copy of current at the freeze of %s; %s: %s, over %s's rules, see cr.bot.%s.GreedyBot; the parameters"
              " in this package's Params):" % (version, today, description, params_text, prev, prev)) + nl
    text = main_bot[:i + len("/**" + nl)] + header + main_bot[i + len("/**" + nl):]
    text = replace_once(text, "package cr.bot.current;", "package cr.bot.%s;" % version, "MainBot package")
    name = '    @Override public String name() { return "current"; }'
    i = text.find(name)
    check(i >= 0, "MainBot: name() not found")
    j = text.find("@Override public long queenSteps()", i)
    check(j >= 0, "MainBot: queenSteps() not found after name()")
    k = text.find(nl, j) + len(nl)
    text = text[:i] + '    @Override public String name() { return "%s"; }' % version + nl + text[k:]
    check("MainBot" in text, "MainBot: class name not found")
    return text.replace("MainBot", "GreedyBot")


def frozen_planner(text, version, what):
    text = replace_once(text, "package cr.bot.current;", "package cr.bot.%s;" % version, what + " package")
    check("MainBot" in text, what + ": no MainBot reference")
    text = text.replace("MainBot", "GreedyBot")
    check("cr.bot.current" not in text, what + ": a cr.bot.current reference is left")
    return text


def frozen_params(text, version):
    """cr.bot.current.Params as the version's own class: the package line changes, the class keeps its name."""
    text = replace_once(text, "package cr.bot.current;", "package cr.bot.%s;" % version, "Params package")
    check("cr.bot.current" not in text, "Params: a cr.bot.current reference is left")
    return text


def fields(params_java):
    """The int and long fields of a Params class with their defaults, in declaration order: [(name, value)]."""
    out = re.findall(r"^\s*public (?:int|long) ([A-Z][A-Z_0-9]*) = (-?\d+);", params_java, re.M)
    check(len(out) >= 1, "Params.java: no fields found")
    return out


def snapshot(params_java, version, prev, today, description, changes, experiment, screen):
    """versions/vNN.properties: the fields of the new Params.java (the defaults already set) as the PARAMS line."""
    nl = nl_of(params_java)
    line = "PARAMS=" + ",".join("%s=%s" % kv for kv in fields(params_java))
    for k, v in changes:
        check(("%s=%s" % (k, v)) in line.split(","), "Params.java does not hold %s=%s" % (k, v))
    header = "# %s frozen %s: %s with %s (%s); cr.bot.%s.GreedyBot, a copy of current at the freeze, with its own Params; P2 %s%s; the local champion by P2, the default by the user's decision" % (
        version, today, prev, description, ", ".join("%s=%s" % kv for kv in changes), version, experiment or "(experiment not named)",
        (" (%s)" % screen) if screen else "")
    return header + nl + line + nl


def factory_cases(text, version, prev):
    nl = nl_of(text)
    create = re.compile(r'^(\s*)case "%s": return new cr\.bot\.%s\.GreedyBot\(.*\);\r?\n' % (prev, prev), re.M)
    ms = create.findall(text)
    check(len(ms) == 1, "BotFactory create: the case of %s found %d times" % (prev, len(ms)))
    text = create.sub(lambda m: m.group(0) + '%scase "%s": return new cr.bot.%s.GreedyBot(new cr.bot.%s.Params().apply(params("%s")).apply(overrides));%s'
                      % (m.group(1), version, version, version, version, nl), text)
    describe = re.compile(r'^(\s*)case "%s": return "%s " \+ .*;\r?\n' % (prev, prev), re.M)
    ms = describe.findall(text)
    check(len(ms) == 1, "BotFactory describe: the case of %s found %d times" % (prev, len(ms)))
    return describe.sub(lambda m: m.group(0) + '%scase "%s": return "%s " + new cr.bot.%s.Params().apply(params("%s")).apply(overrides);%s'
                        % (m.group(1), version, version, version, version, nl), text)


def local_games(text, version, prev, ru):
    nl = nl_of(text)
    pat = re.compile(r'^(\s*)new Choice\("%s", "%s", "(.*?)", "%s"\),(\r?\n)' % (prev, prev, prev), re.M)
    ms = pat.findall(text)
    check(len(ms) == 1, "LocalGames: the choice of %s found %d times" % (prev, len(ms)))
    indent, prev_desc, _ = ms[0]
    prev_desc_new = prev_desc.replace("замороженный локальный чемпион", "прежняя замороженная версия")
    new_line = '%snew Choice("%s", "%s", "%s", "%s"),%s' % (indent, version, version, ru, version, nl)
    text = pat.sub(lambda m: '%snew Choice("%s", "%s", "%s", "%s"),%s' % (indent, prev, prev, prev_desc_new, prev, nl) + new_line, text)
    text = replace_once(text, '"defaults", Map.of("bot0", "current", "bot1", "%s")' % prev, '"defaults", Map.of("bot0", "current", "bot1", "%s")' % version, "LocalGames defaults")
    return replace_once(text, '"%s")) {' % prev, '"%s", "%s")) {' % (prev, version), "LocalGames snapshot list")


def local_games_test(text, version, prev):
    pat = re.compile(r'assertEquals\((\d+), choices\.getAsJsonArray\("bots"\)\.size\(\)\);')
    ms = pat.findall(text)
    check(len(ms) == 1, "LocalGamesTest: the bots' count found %d times" % len(ms))
    text = pat.sub('assertEquals(%d, choices.getAsJsonArray("bots").size());' % (int(ms[0]) + 1), text)
    return replace_once(text, 'assertEquals("%s", choices.getAsJsonObject("defaults").get("bot1").getAsString());' % prev,
                        'assertEquals("%s", choices.getAsJsonObject("defaults").get("bot1").getAsString());' % version, "LocalGamesTest default opponent")


def local_js(text, version, prev):
    return replace_once(text, "['bot1', '%s']" % prev, "['bot1', '%s']" % version, "local.js fallback")


def visualizer_md(text, version, prev):
    old = "v00–%s" % prev
    check(text.count(old) >= 1, "visualizer.md: %r not found" % old)
    return text.replace(old, "v00–%s" % version)


def project_md(text, version, prev):
    text = replace_once(text, "`v00`–`%s`" % prev, "`v00`–`%s`" % version, "project.md run row")
    text = replace_once(text, "`v01`–`%s`" % prev, "`v01`–`%s`" % version, "project.md bench row")
    return replace_once(text, "из v00–%s и current" % prev, "из v00–%s и current" % version, "project.md visualizer row")


def main_bot_test(text, version, prev, old_values, description, block):
    nl = nl_of(text)
    added = "".join("%s=%s," % (k, v) for k, v in old_values.items())
    pat = re.compile(r'^(\s*(?:private )?static final String V\d\d = .*),";(\r?)$', re.M)
    consts = pat.findall(text)
    check(len(consts) >= 1, "MainBotTest: no version constants")

    def extended(m):
        # A constant that carries a field already keeps its own value: the field changed before (SITE_NEAR at v15 and at
        # v20), and Params.apply takes the last value of a repeated key.
        have = set(re.findall(r'[",]([A-Z][A-Z0-9_]*)=', m.group(1)))
        return m.group(1) + "," + "".join("%s=%s," % (k, v) for k, v in old_values.items() if k not in have) + '";' + m.group(2)
    text = pat.sub(extended, text)
    last = list(re.finditer(r'^(\s*)(?:private )?static final String (V\d\d) = .*";\r?\n', text, re.M))[-1]
    const_name = "V" + prev[1:]
    check(const_name not in [c for c in re.findall(r"static final String (V\d\d) =", text)], "MainBotTest: %s exists" % const_name)
    new_const = ("    /** %s's values of the fields %s changed: %s. */" % (prev, version, description) + nl
                 + '    static final String %s = "%s";' % (const_name, added) + nl)
    text = text[:last.end()] + new_const + text[last.end():]
    # the previous version's defaults test becomes a parameters test
    doc = re.compile(r"/\*\* With its defaults \((.*?) since %s\), current plays the frozen %s's games command for command \((.*?)\)\. \*/" % (prev, prev))
    ms = doc.findall(text)
    check(len(ms) == 1, "MainBotTest: the defaults test's javadoc of %s found %d times" % (prev, len(ms)))
    text = doc.sub(lambda m: "/** With %s's parameters (the fields %s changed: %s), current plays the frozen %s's games command for command (%s). */"
                   % (prev, version, added.rstrip(","), prev, m.group(2)), text)
    text = replace_once(text, "void withDefaultsCurrentPlaysAs%s() {" % prev.upper(), "void with%sParamsCurrentPlaysAs%s() {" % (prev.upper(), prev.upper()), "MainBotTest method")
    text = replace_once(text, 'assertSamePlay("current", "%s",' % prev, 'assertSamePlay("current?" + %s, "%s",' % (const_name, prev), "MainBotTest call")
    # the new defaults test after that method
    start = text.index("void with%sParamsCurrentPlaysAs%s() {" % (prev.upper(), prev.upper()))
    end = text.index(nl + "    }" + nl, start) + len(nl + "    }" + nl)
    base = 1000000000 + 1000000 * block
    seeds = ", ".join(str(s) for s in FIXTURE_SEEDS + (base, base + 397, base + 794))
    new_test = (nl + "    /** With its defaults (%s since %s), current plays the frozen %s's games command for command (fixture seeds and PV3 screen block %d's maps). */"
                % (", ".join(k + "=" + v for k, v in []), version, version, block)).replace("( since", "(the defaults since") + nl
    # the javadoc names the new values
    return text[:end] + new_test + "    @Test" + nl + "    void withDefaultsCurrentPlaysAs%s() {" % version.upper() + nl \
        + '        assertSamePlay("current", "%s", new long[]{%s});' % (version, seeds) + nl + "    }" + nl + text[end:]


def factory_test(text, version, prev, changes, old_values, prev_params, live_fields=()):
    """The chain: the previous snapshot restricted to the new snapshot's fields (the live fields at the freeze; the frozen
    snapshot's keys in the test, so parameters added to the live class later do not touch it), with the changed values, is the new snapshot (every
    live key the previous snapshot lacks gets its value from before the freeze through restricted's third argument: a
    changed key its old value, a key added since and left as it is (2026-11-14, KITE_SIM's weights) its default); the live
    defaults are the new snapshot; the version joins the list of versions with their own Params class."""
    nl = nl_of(text)
    pat = re.compile(r'^(\s*)assertEquals\((?:(?!assertEquals\()[\s\S])*?"the live defaults are %s\'s until the next champion"\);\r?\n' % prev, re.M)
    ms = pat.findall(text)
    check(len(ms) == 1, "BotFactoryTest: the live-defaults assertion of %s found %d times" % (prev, len(ms)))
    prev_keys = {kv.split("=")[0] for kv in prev_params.split(",")}
    keys = [k for k, v in changes if k not in prev_keys]
    keys += [k for k, v in live_fields if k not in prev_keys and k not in keys]
    check(len(keys) <= 10, "BotFactoryTest: %d keys the previous snapshot lacks, more than Map.of takes" % len(keys))
    before = dict(live_fields)
    before.update(old_values)
    missing = ", ".join('"%s", "%s"' % (k, before[k]) for k in keys)
    chain = ('        assertEquals(restricted(BotFactory.params("%s"), BotFactory.params("%s"), java.util.Map.of(%s))%s, BotFactory.params("%s"));'
             % (prev, version, missing, "".join('.replace("%s=%s", "%s=%s")' % (k, old_values[k], k, v) for k, v in changes), version)) + nl \
        + '        assertEquals(new cr.bot.current.Params().toString(), BotFactory.params("%s"), "the live defaults are %s\'s until the next champion");' % (version, version) + nl
    text = pat.sub(lambda m: chain, text)
    own = re.compile(r'(OWN_PARAMS = new String\[\]\{)([^}]*)\}')
    ms = own.findall(text)
    check(len(ms) == 1, "BotFactoryTest: OWN_PARAMS not found")
    return own.sub(lambda m: m.group(1) + (m.group(2) + ', ' if m.group(2).strip() else '') + '"%s"}' % version, text)


def status_update(text, version, prev, today, champion_bullet):
    nl = nl_of(text)
    text = re.sub(r"^- Date: \d{4}-\d{2}-\d{2}\.", "- Date: %s." % today, text, count=1, flags=re.M)
    anchor = "- Local champion and `current` defaults: **%s**" % prev
    check(text.count(anchor) == 1, "STATUS: the champion's bullet of %s not found once" % prev)
    i = text.index(anchor)
    # \s+: the bullet is wrapped, and v20's date stood on the line after "frozen" (v21's freeze wrote "? to ...")
    prev_date = re.search(r"frozen\s+(\d{4}-\d{2}-\d{2})", text[i:i + 2000])
    demoted = "- Previous local champion: %s (%s to %s)" % (prev, prev_date.group(1) if prev_date else "?", today)
    return text[:i] + champion_bullet.replace("\n", nl) + nl + demoted + text[i + len(anchor):]


def wrap(text, width=118, indent="  "):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = indent + w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        lines.append(cur)
    return "\n".join(lines)


# --- the orchestration ---

class Freeze:
    def __init__(self, args):
        self.a = args
        self.version = args.version
        self.n = version_number(self.version)
        self.prev = "v%02d" % (self.n - 1)
        self.changes = parse_params(args.params)
        self.params_text = ", ".join("%s=%s" % kv for kv in self.changes)
        self.today = date.today().isoformat()
        self.times = []
        self.facts = {}
        self.texts = {}
        self.new_files = {}

    def step(self, name):
        self.times.append((name, time.monotonic()))
        print("== %s" % name, flush=True)

    def gradle(self, *task_args, cwd=None):
        # The wrapper by its absolute path: with NoDefaultCurrentDirectoryInExePath set (as agent shells set it) cmd does not
        # look in the current directory, and the first live freeze (v17, 2026-11-14) stopped on that.
        cmd = (["cmd", "/c", os.path.join(cwd or ROOT, "gradlew.bat")] if WIN else [os.path.join(cwd or ROOT, "gradlew")]) + ["-q"] + list(task_args)
        return subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")

    def git(self, *args, cwd=None):
        return subprocess.run(["git"] + list(args), cwd=cwd or ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")

    # 1-2: the transformations
    def transform(self):
        self.step("the defaults and the frozen copy (in memory)")
        a, v, p = self.a, self.version, self.prev
        check(not os.path.exists(os.path.join(VERSIONS_DIR, v + ".properties")), "%s exists" % v)
        check(os.path.exists(os.path.join(VERSIONS_DIR, p + ".properties")), "%s.properties missing: %s is not the next version" % (p, v))
        check(not os.path.isdir("src/main/java/cr/bot/" + v), "cr.bot.%s exists" % v)
        t = {k: read(f) for k, f in FILES.items()}
        t["params"], old = set_defaults(t["params"], self.changes)
        self.old = old
        self.new_files["src/main/java/cr/bot/%s/GreedyBot.java" % v] = frozen_copy(t["main_bot"], v, p, self.today, a.description, self.params_text)
        self.new_files["src/main/java/cr/bot/%s/RoutePlanner.java" % v] = frozen_planner(t["route"], v, "RoutePlanner")
        self.new_files["src/main/java/cr/bot/%s/Params.java" % v] = frozen_params(t["params"], v)
        self.new_files[os.path.join(VERSIONS_DIR, v + ".properties")] = snapshot(t["params"], v, p, self.today, a.description, self.changes, a.experiment, a.screen)
        prev_props = read(os.path.join(VERSIONS_DIR, p + ".properties"))
        prev_params = [l for l in prev_props.splitlines() if l.startswith("PARAMS=")]
        check(len(prev_params) == 1, "%s.properties: one PARAMS line expected" % p)
        t["factory"] = factory_cases(t["factory"], v, p)
        t["local_games"] = local_games(t["local_games"], v, p, a.ru or a.description)
        t["local_games_test"] = local_games_test(t["local_games_test"], v, p)
        t["local_js"] = local_js(t["local_js"], v, p)
        t["visualizer_md"] = visualizer_md(t["visualizer_md"], v, p)
        t["project_md"] = project_md(t["project_md"], v, p)
        t["main_bot_test"] = main_bot_test(t["main_bot_test"], v, p, old, a.description, a.block)
        t["factory_test"] = factory_test(t["factory_test"], v, p, self.changes, old, prev_params[0][len("PARAMS="):], fields(t["params"]))
        self.texts = {k: t[k] for k in ("params", "factory", "local_games", "local_games_test", "local_js", "visualizer_md", "project_md", "main_bot_test", "factory_test")}
        # files that change (unchanged ones are dropped)
        self.texts = {k: s for k, s in self.texts.items() if s != read(FILES[k])}

    def report_dry(self):
        for k, s in self.texts.items():
            old = read(FILES[k]).splitlines()
            new = s.splitlines()
            diff = [l for l in difflib.unified_diff(old, new, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
            print("%s: %d lines added or removed" % (FILES[k], len(diff)))
            for l in diff[:12]:
                print("    " + l[:150])
        for f, s in self.new_files.items():
            print("%s: new, %d lines" % (f, s.count("\n")))
        print("dry run: nothing written, nothing run")

    def write_all(self):
        self.step("writing the files")
        for k, s in self.texts.items():
            write(FILES[k], s)
        for f, s in self.new_files.items():
            write(f, s)

    def resync(self):
        """AGENTS.md is generated from .ai/project.md, which the transformations edit: the kit's synchronizer rebuilds it (the
        v17 freeze left that to a later commit)."""
        self.step("the kit's synchronizer: AGENTS.md follows .ai/project.md")
        script, kit = os.path.join(".ai", "sync.py"), self.a.kit
        if not os.path.exists(script) or not kit or not os.path.isdir(kit):
            print("   skipped: no .ai/sync.py or no kit checkout at %s; run the synchronizer by hand" % kit)
            self.facts["sync"] = "the kit's synchronizer was not run (no kit checkout): `AGENTS.md` waits for it"
            return
        r = subprocess.run([sys.executable, "-B", "-I", script, "sync", ".", "--source", kit], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        check(r.returncode == 0, "the kit's synchronizer failed: " + (r.stdout + r.stderr)[-600:])
        print("   " + (r.stdout.strip().splitlines() or ["done"])[-1])
        self.facts["sync"] = "`AGENTS.md` regenerated from `.ai/project.md` by the kit's synchronizer"

    # 3: the targeted tests
    def targeted_tests(self):
        self.step("the targeted tests (MainBotTest, BotFactoryTest, StrategyParamsTest, LocalGamesTest)")
        r = self.gradle("test", "--tests", "cr.bot.current.MainBotTest", "--tests", "cr.bot.BotFactoryTest",
                        "--tests", "cr.bot.current.StrategyParamsTest", "--tests", "cr.tools.LocalGamesTest")
        if r.returncode != 0:
            failed = self.failed_tests()
            raise FreezeError("the targeted tests failed%s: a test that pins the older defaults must be adjusted by hand "
                              "(pin %s in its parameter string), then rerun from this step (the files are written)"
                              % ((": " + "; ".join(failed)) if failed else "", ", ".join("%s=%s" % (k, v) for k, v in self.old.items())))
        self.facts["tests"] = "the targeted tests pass"

    def failed_tests(self):
        import glob
        import xml.etree.ElementTree as ET
        out = []
        for p in glob.glob("build/test-results/test/*.xml"):
            r = ET.parse(p).getroot()
            for tc in r.iter("testcase"):
                f = tc.find("failure")
                if f is None:
                    f = tc.find("error")
                if f is not None:
                    out.append("%s.%s: %s" % (r.get("name"), tc.get("name"), (f.get("message") or "")[:160]))
        return out

    # 4: the identity
    def identity(self, tmp):
        self.step("the identity: current at its defaults repeats %s's mirror on 100 maps" % self.version)
        series = "-Pmaps=100 -Pthreads=8 -PturnMs=50 -PseedBase=1 -PseedStride=397".split()
        mirror, ident = os.path.join(tmp, "mirror.json"), os.path.join(tmp, "identity.json")
        for bot1, out in ((self.version, mirror), ("current", ident)):
            r = self.gradle("bench", "-Pbot1=" + bot1, "-Pbot2=" + self.version, *series, "-Pout=" + out)
            check(r.returncode == 0 and os.path.exists(out), "bench failed: " + (r.stdout + r.stderr)[-600:])
        a, b = json.load(open(mirror, encoding="utf-8")), json.load(open(ident, encoding="utf-8"))
        ga = {(g["seed"], g["aSeat"]): (g["winner"], g["turns"], list(g["score"])) for g in a["games"]}
        gb = {(g["seed"], g["aSeat"]): (g["winner"], g["turns"], list(g["score"])) for g in b["games"]}
        differ = [k for k in ga if ga[k] != gb.get(k)]
        check(not differ, "current at its defaults does not repeat %s's mirror: %d of %d games differ, e.g. %s" % (self.version, len(differ), len(ga), differ[:5]))
        check(b["errorsA"] == 0 and b["timeoutsA"] == 0 and b["extraLinesA"] == 0, "current failed a game in the identity series")
        self.facts["identity"] = "current at its defaults repeats %s's mirror game for game on the 100 development maps 1 + 397 k (0 of %d games differ)" % (self.version, len(ga))

    # 5: the artifact
    def artifact(self):
        self.step("the artifact: submit, procCheck (%s, %d maps), playsAs" % (self.a.opp, self.a.games))
        r = self.gradle("submit")
        m = re.search(r"(\d+) chars \(limit (\d+)\).*?build=(\w+), config=(\w+), sha256=([0-9a-f]{64})", r.stdout + r.stderr)
        check(r.returncode == 0 and m, "submit failed: " + (r.stdout + r.stderr)[-800:])
        chars, limit, build, config, sha = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4), m.group(5)
        self.facts.update(chars=chars, limit=limit, build=build, config=config, sha=sha)
        src = read("build/submit/Player.java")
        check(hashlib.sha256(src.encode("ascii")).hexdigest() == sha, "the artifact's bytes do not match the printed sha256")
        r = self.gradle("procCheck", "-Popp=" + self.a.opp, "-Pgames=%d" % self.a.games, "-PseedBase=%d" % self.a.seed_base)
        pm = re.search(r"procCheck vs \S+: games=(\d+) wins=(\d+) timeouts=(\d+) kills=(\d+) sameAsCurrent=(\d+)/(\d+) notCompared=(\d+) extraLines=(\d+) lateLines=(\d+) stderrLines=(\d+) slowLines=(\d+) minTurns=(\d+) maxFirst=([\d.]+)ms maxLater=([\d.]+)ms", r.stdout + r.stderr)
        check(pm is not None, "procCheck printed no summary: " + (r.stdout + r.stderr)[-800:])
        games, same, total, timeouts = int(pm.group(1)), int(pm.group(5)), int(pm.group(6)), int(pm.group(3))
        check(r.returncode == 0 and same == total == games and timeouts == 0, "procCheck failed: " + pm.group(0))
        self.facts["proccheck"] = "procCheck against %s on %d maps: %d/%d identical to current, %s wins, %s timeouts, max first turn %s ms, later %s ms" % (
            self.a.opp, self.a.games, same, total, pm.group(2), pm.group(3), pm.group(13), pm.group(14))
        r = self.gradle("playsAs", "-Pfile=build/submit/Player.java", "-Pas=" + self.version)
        js = re.search(r"\{.*\}", r.stdout + r.stderr, re.S)
        check(js is not None, "playsAs printed no JSON: " + (r.stdout + r.stderr)[-600:])
        d = json.loads(js.group(0))
        check(d.get("known") and d.get("same") == d.get("games") and d.get("different") == 0, "playsAs: the artifact does not play as %s: %s" % (self.version, js.group(0)))
        self.facts["playsas"] = "playsAs %s: %d of %d games the same, told from %d other versions" % (self.version, d["same"], d["games"], d.get("toldFrom", 0))
        kept = os.path.join(self.a.main, "artifacts", sha[:8], "Player.java")
        if os.path.exists(kept):
            check(read(kept) == src, "the kept copy %s holds other bytes: never replace an artifact" % kept)
        else:
            write(kept, src)
        self.facts["kept"] = kept

    # 6: the records
    def records(self):
        self.step("the records: a DEVLOG entry and STATUS's champion lines")
        a, v, p, f = self.a, self.version, self.prev, self.facts
        bullet = wrap("- Local champion and `current` defaults: **%s** = %s with %s (%s), frozen %s by the user's decision (`cr.bot.%s.GreedyBot`, "
                      "`versions/%s.properties`; `MainBotTest.withDefaultsCurrentPlaysAs%s`). %s%s Artifact `%s…` (%d chars of %d, build `%s`, config `%s`; "
                      "the kept copy `artifacts/%s/Player.java`); %s; %s. Frozen by `tools/freeze.py`; BOTS' version row and the architecture page follow "
                      "the selection by P1. The next P2 candidates are screened against %s."
                      % (v, p, a.description, self.params_text, self.today, v, v, v.upper(),
                         ("P2: %s (%s). " % (a.screen, a.experiment)) if a.screen else ("P2: %s. " % a.experiment if a.experiment else ""),
                         "", f["sha"][:8], f["chars"], f["limit"], f["build"], f["config"], f["sha"][:8], f["proccheck"], f["playsas"], v))
        status = status_update(read(FILES["status"]), v, p, self.today, bullet)
        write(FILES["status"], status)
        devlog = read(FILES["devlog"])
        nl = "\n"
        entry = nl + "## %s — Freeze %s: %s (%s); frozen by `tools/freeze.py`" % (self.today, v, a.description, self.params_text) + nl + nl \
            + wrap("The user's decision. `tools/freeze.py %s \"%s\" --block %d`%s: the defaults in `cr.bot.current.Params`, the copy `cr.bot.%s` (GreedyBot, RoutePlanner, "
                   "Params, the diff against `current` that every frozen copy has), `versions/%s.properties` (the fields of the new Params with their defaults; %s's chain through restricted()), "
                   "`BotFactory`, `LocalGames` with the visualizer's fallback and docs, the version ranges of `.ai/project.md` (%s), the version-chain tests "
                   "(`withDefaultsCurrentPlaysAs%s`, %s's test renamed, the old values appended to the older parameter strings, the chain in `BotFactoryTest`, "
                   "`LocalGamesTest`). %s. %s. %s; %s; %s. %s"
                   % (v, a.params, a.block, (" (experiment %s)" % a.experiment) if a.experiment else "", v, v, p, f.get("sync", "not resynchronized"), v.upper(), p,
                      f["tests"], f["identity"], "`./gradlew submit`: %d characters of %d, build `%s`, config `%s`, sha256 `%s`" % (f["chars"], f["limit"], f["build"], f["config"], f["sha"]),
                      f["proccheck"], f["playsas"], "The kept copy `%s`." % f["kept"].replace("\\", "/"))) + nl
        self.devlog_entry = entry
        write(FILES["devlog"], devlog + entry)

    # 7: the commit and the merge
    def commit(self, tmp):
        self.step("git add -A, the clean export rebuilt into the artifact, the commit")
        for root, dirs, _ in os.walk("."):
            if ".git" in root or root.startswith((".\\build", "./build", ".\\replays", "./replays")):
                continue
            for d in list(dirs):
                if d == "__pycache__":
                    shutil.rmtree(os.path.join(root, d), ignore_errors=True)
        check(self.git("add", "-A").returncode == 0, "git add failed")
        tree = self.git("write-tree").stdout.strip()
        check(re.fullmatch(r"[0-9a-f]{40}", tree) is not None, "git write-tree failed")
        export = os.path.join(tmp, "export")
        os.makedirs(export)
        tar = os.path.join(tmp, "tree.tar")
        r = self.git("archive", "--format=tar", "-o", tar, tree)
        check(r.returncode == 0, "git archive failed: " + r.stderr)
        with tarfile.open(tar) as t:
            t.extractall(export)
        r = self.gradle("submit", cwd=export)
        check(r.returncode == 0, "the clean export does not build the artifact: " + (r.stdout + r.stderr)[-600:])
        rebuilt = hashlib.sha256(read(os.path.join(export, "build/submit/Player.java")).encode("ascii")).hexdigest()
        check(rebuilt == self.facts["sha"], "the clean export of the staged tree rebuilds other bytes (%s): the artifact is not reproducible from the commit" % rebuilt[:8])
        msg = os.path.join(tmp, "msg.txt")
        write(msg, "Freeze %s: %s (%s)\n\n%s\n\nThe artifact %s (%d chars, build %s, config %s) is rebuilt by a clean export of this tree; %s; %s.\n\nCo-Authored-By: %s\n"
              % (self.version, self.a.description, self.params_text, wrap(self.devlog_entry.strip().split("\n\n", 1)[1] if "\n\n" in self.devlog_entry.strip() else ""),
                 self.facts["sha"][:8], self.facts["chars"], self.facts["build"], self.facts["config"], self.facts["proccheck"], self.facts["playsas"],
                 self.a.co_author))
        r = self.git("commit", "-q", "-F", msg)
        check(r.returncode == 0, "git commit failed: " + r.stderr)
        self.facts["commit"] = self.git("rev-parse", "--short", "HEAD").stdout.strip()
        self.facts["tree"] = tree[:8]
        print("   committed %s (tree %s), the export rebuilt %s" % (self.facts["commit"], tree[:8], self.facts["sha"][:8]))

    def merge(self):
        self.step("the fast-forward of master in the main checkout")
        main = self.a.main
        branch = self.git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        if os.path.realpath(main) == os.path.realpath(ROOT):
            print("   this is the main checkout (%s): nothing to merge" % branch)
            return
        st = self.git("status", "--porcelain", cwd=main).stdout
        dirty = [l for l in st.splitlines() if l and not l.startswith("??")]
        check(not dirty, "the main checkout has modified tracked files, no merge: %s" % dirty[:5])
        check(self.git("rev-parse", "--abbrev-ref", "HEAD", cwd=main).stdout.strip() == "master", "the main checkout is not on master")
        r = self.git("merge", "--ff-only", branch, cwd=main)
        check(r.returncode == 0, "fast-forward failed: " + r.stderr + r.stdout)
        self.facts["merged"] = self.git("rev-parse", "--short", "HEAD", cwd=main).stdout.strip()
        print("   master is at %s" % self.facts["merged"])

    def run(self):
        start = time.monotonic()
        self.transform()
        if self.a.dry_run:
            self.report_dry()
            return
        check(self.a.block is not None, "--block K (the screen block's k) is required: the new identity test plays its first maps")
        self.write_all()
        self.resync()
        tmp = tempfile.mkdtemp(prefix="freeze-")
        try:
            if not self.a.skip_checks:
                self.targeted_tests()
                self.identity(tmp)
                self.artifact()
            else:
                self.facts.update(tests="checks skipped by --skip-checks", identity="identity not checked", proccheck="procCheck not run", playsas="playsAs not run",
                                  chars=0, limit=0, build="?", config="?", sha="?" * 64, kept="(no kept copy)")
            self.records()
            if not self.a.no_commit:
                check(not self.a.skip_checks, "a commit needs the checks (the export must rebuild the artifact)")
                self.commit(tmp)
                if not self.a.no_merge:
                    self.merge()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            self.times.append(("end", time.monotonic()))
            print("== times")
            for (name, t0), (_, t1) in zip(self.times, self.times[1:]):
                print("   %6.1f s  %s" % (t1 - t0, name))
            print("   %6.1f s  total" % (time.monotonic() - start))
        if "sha" in self.facts and self.facts["sha"][0] != "?":
            print("== paste %s in the IDE (sha256 %s, build %s) after `python -B -I tools/arena.py follow %s --selected <the selected version>` from the main checkout"
                  % (self.facts.get("kept", "build/submit/Player.java").replace("\\", "/"), self.facts["sha"][:8], self.facts["build"], self.version))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):   # the files are UTF-8 and the console may be cp1252
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version", help="the new version, vNN (the previous must be v(NN-1))")
    ap.add_argument("params", help='the defaults that change, "K=v,K2=v"')
    ap.add_argument("description", help="what the version is, one sentence (English, for the code and the records)")
    ap.add_argument("--ru", help="the visualizer's description of the version, in Russian (default: the description)")
    ap.add_argument("--block", type=int, help="the P2 screen block's k: the new identity test plays its first three maps")
    ap.add_argument("--experiment", help="the experiment's directory, docs/data/exp-...")
    ap.add_argument("--screen", help="the screen's verdict in a few words, e.g. 'S 0.5413 against v15 on screen block 9, boss 0, field +0.09 pp, rival1 +0.51 pp'")
    ap.add_argument("--opp", default="v01", help="the procCheck opponent (default v01)")
    ap.add_argument("--games", type=int, default=30, help="the procCheck maps (default 30)")
    ap.add_argument("--seed-base", type=int, default=5000)
    ap.add_argument("--main", default=main_checkout_default(), help="the main checkout (default: the worktree's parent repository, or this directory)")
    ap.add_argument("--kit", help="the cg-agent-kit checkout for the synchronizer (default: cg-agent-kit beside the main checkout)")
    ap.add_argument("--co-author", default="Claude Fable 5.2 <noreply@anthropic.com>", help="the commit's Co-Authored-By line (the session's model)")
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--no-merge", action="store_true")
    ap.add_argument("--skip-checks", action="store_true", help="no tests, identity, artifact (then --no-commit is implied)")
    ap.add_argument("--dry-run", action="store_true", help="show the transformations, write nothing, run nothing")
    args = ap.parse_args(argv)
    if not args.kit:
        args.kit = os.path.join(os.path.dirname(os.path.abspath(args.main)), "cg-agent-kit")
    try:
        Freeze(args).run()
    except FreezeError as e:
        print("freeze stopped: %s" % e, file=sys.stderr)
        return 1
    return 0


def main_checkout_default():
    """The main checkout of a git worktree (git rev-parse --git-common-dir's parent), or the current directory."""
    try:
        common = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
        if common and os.path.basename(common.rstrip("/\\")) == ".git":
            return os.path.dirname(os.path.abspath(common))
    except OSError:
        pass
    return ROOT


if __name__ == "__main__":
    sys.exit(main())
