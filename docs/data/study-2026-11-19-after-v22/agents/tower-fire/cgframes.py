"""CG replay frames decoded into board states, in Python: a port of cr.tools.CgReplay.load and cr.tools.CgViewReplay.decode
(the recorded viewer graphics, no rules run), for the tower-fire study of 2026-11-19 (Java runs are the main session's).

decode(path) -> dict with gameId, seed, agents [id0, id1], pseudo, ranks, scores, sites [(id, x, y, r)], frames: frames[0]
is the initial board (before turn 0) and frames[t] the board after turn t-1, that is the bot's input before turn t. A frame:
  gold [g0, g1], hp [h0, h1], queens [(x, y), (x, y)], creeps [(owner, type, x, y, hp)] (type 0 knight, 1 archer, 2 giant),
  structures [(type, owner, p1, p2, gold)] by site (type -1 none, 0 mine (p1 rate), 1 tower (p1 HP, p2 range), 2 barracks
  (p2 creep type)), training [bool or None] by site (a barracks' gauge visible), cmds [stdout0, stdout1] (the turn that led to it).
Owners and seats are global (player 0 red, player 1 blue).
"""
import json
import re

UPDATE = re.compile(r"^U (\d+) ([0-9.]+) (.*)$")
NUMBER = re.compile(r"(?:^| )(x|y|v|a) (-?\d+(?:\.\d+)?)(?= |$)")
IMAGE = re.compile(r"(?:^| )(i|I) (\S+)")
TEXT_NUMBER = re.compile(r"(?:^| )T (-?\d+)(?= |$)")
MINE = re.compile(r"^MINE \(\+(\d+)\)$")
CREEP = {"KNIGHT": 0, "ARCHER": 1, "GIANT": 2}


class Entity(object):
    __slots__ = ("x", "y", "text", "image", "images", "visible", "alpha")

    def __init__(self):
        self.x = self.y = self.text = self.image = self.images = None
        self.visible = True
        self.alpha = 1.0


def parse_view(raw):
    ents, reg, texts = [], {}, {}
    if not raw:
        return ents, reg, texts
    nl = raw.find("\n")
    if nl < 0 or nl + 1 >= len(raw):
        return ents, reg, texts
    body = raw[nl + 1:].strip()
    if not body:
        return ents, reg, texts
    o = json.loads(body)
    fr = o.get("frame", o)
    ents = list(fr.get("entitymodule", []))
    tt = fr.get("tooltips")
    if tt:
        if len(tt) > 0:
            for k, v in tt[0].items():
                reg[int(k)] = v
        if len(tt) > 1:
            for k, v in tt[1].items():
                texts[int(k)] = list(v)
    return ents, reg, texts


class State(object):
    def __init__(self):
        self.entities = {}
        self.registered = {}
        self.texts = {}

    def apply(self, view):
        ents, reg, texts = view
        self.registered.update(reg)
        self.texts.update(texts)
        for cmd in ents:
            m = UPDATE.match(cmd)
            if not m:
                continue
            e = self.entities.get(int(m.group(1)))
            if e is None:
                e = Entity()
                self.entities[int(m.group(1))] = e
            props = m.group(3)
            for n in NUMBER.finditer(props):
                v = float(n.group(2))
                k = n.group(1)
                if k == "x":
                    e.x = int(v)
                elif k == "y":
                    e.y = int(v)
                elif k == "v":
                    e.visible = v != 0
                elif k == "a":
                    e.alpha = v
            for im in IMAGE.finditer(props):
                if im.group(1) == "i":
                    e.image = im.group(2)
                else:
                    e.images = im.group(2)
            for t in TEXT_NUMBER.finditer(props):
                e.text = int(t.group(1))

    @staticmethod
    def value(lines, prefix):
        if lines:
            for line in lines:
                if line.startswith(prefix):
                    return int(line[len(prefix):])
        return None

    def hud(self, x, y):
        for e in self.entities.values():
            if e.x == x and e.y == y and e.text is not None:
                return e.text
        return None

    def unit_owner(self, group):
        c = self.entities[group - 2]
        if c.image == "Unite_Base_Rouge":
            return 0
        if c.image == "Unite_Base_Bleu":
            return 1
        raise ValueError("unknown unit owner %d" % group)

    def building_owner(self, typ, x, y):
        for e in self.entities.values():
            if not e.visible or e.alpha == 0 or e.x != x:
                continue
            if typ == 0 and e.y == y - 40:
                if e.image == "Mine_Rouge":
                    return 0
                if e.image == "Mine_Bleu":
                    return 1
            if e.y != y:
                continue
            if typ == 1 and e.images is not None:
                if e.images.startswith("TR01,"):
                    return 0
                if e.images.startswith("TB01,"):
                    return 1
            if typ == 2:
                if e.image == "Caserne_Rouge":
                    return 0
                if e.image == "Caserne_Bleu":
                    return 1
        return None

    def training(self, x, y, radius, owner):
        if owner is None:
            return None
        image = "Caserne_Rouge_Jauge" if owner == 0 else "Caserne_Bleu_Jauge"
        res = None
        for e in self.entities.values():
            if e.image == image and e.x == x and e.y == y + radius * 53 // 68:
                res = e.visible
        return res


def frame(st, site_ents, sites, cmds):
    f = {"cmds": cmds}
    f["gold"] = [st.hud(700, 1040), st.hud(1020, 1040)]
    f["hp"] = [st.hud(553, 1053), st.hud(1771, 1053)]
    queens = [None, None]
    creeps = []
    for eid, props in st.registered.items():
        typ = props.get("type", "")
        if typ == "Site":
            continue
        owner = st.unit_owner(eid)
        e = st.entities[eid]
        if typ == "Queen":
            queens[owner] = (e.x, e.y)
        else:
            hp = st.value(st.texts.get(eid - 2), "Health: ")
            if hp is not None and hp <= 0:
                continue
            if not e.visible or st.entities[eid - 2].alpha == 0:
                continue
            creeps.append((owner, CREEP[typ], e.x, e.y, hp))
    f["queens"] = queens
    f["creeps"] = creeps
    structs, train = [], []
    for k, (sid, eid) in enumerate(site_ents):
        g = sites[k]
        lines = st.texts.get(eid, [])
        typ, p1, p2 = -1, None, None
        for line in lines:
            m = MINE.match(line)
            if m:
                typ, p1 = 0, int(m.group(1))
            elif line == "TOWER":
                typ = 1
                p1 = State.value(lines, "Health: ")
                p2 = State.value(lines, "Range: ")
            elif line.startswith("BARRACKS (") and line.endswith(")"):
                typ = 2
                p2 = CREEP[line[10:-1]]
        owner = -1 if typ == -1 else st.building_owner(typ, g[1], g[2])
        structs.append((typ, owner, p1, p2, State.value(lines, "Remaining gold: ")))
        train.append(st.training(g[1], g[2], g[3], owner) if typ == 2 else None)
    f["structures"] = structs
    f["training"] = train
    return f


def decode(path):
    with open(path, encoding="utf-8") as fh:
        g = json.load(fh)
    out = {"gameId": g["gameId"], "seed": None, "agents": [None, None], "pseudo": [None, None]}
    for line in g["refereeInput"].split("\n"):
        line = line.strip()
        if line.startswith("seed="):
            out["seed"] = int(line[5:])
    for a in g["agents"]:
        out["agents"][a["index"]] = a["agentId"]
        out["pseudo"][a["index"]] = (a.get("codingamer") or {}).get("pseudo")
    out["ranks"] = list(g["ranks"])
    out["scores"] = list(g["scores"])
    frs = g["frames"]
    st = State()
    st.apply(parse_view(frs[0]["view"]))
    site_ents = sorted((props["id"], eid) for eid, props in st.registered.items() if props.get("type") == "Site")
    sites = []
    for sid, eid in site_ents:
        e = st.entities[eid]
        r = st.value(st.texts.get(eid), "Radius: ")
        sites.append((sid, e.x, e.y, r))
    out["sites"] = sites
    frames = [frame(st, site_ents, sites, ["", ""])]
    cur = [None, None]
    for f in frs[1:]:
        agent = f.get("agentId", -1)
        if agent is not None and agent >= 0 and "stdout" in f:
            cur[agent] = f["stdout"]
        if f.get("keyframe"):
            st.apply(parse_view(f["view"]))
            frames.append(frame(st, site_ents, sites, cur))
            cur = [None, None]
    out["frames"] = frames
    if out["seed"] is not None:
        out["maxMine"], out["maxMineChecked"] = max_mine(out["seed"], sites)
    return out


class JRandom(object):
    """java.util.Random."""
    MASK = (1 << 48) - 1

    def __init__(self, seed):
        self.seed = (seed ^ 0x5DEECE66D) & JRandom.MASK

    def next(self, bits):
        self.seed = (self.seed * 0x5DEECE66D + 0xB) & JRandom.MASK
        r = self.seed >> (48 - bits)
        return r - (1 << 32) if r >= (1 << 31) else r

    def next_int(self, bound):
        if bound & (-bound) == bound:
            return (bound * self.next(31)) >> 31
        while True:
            bits = self.next(31)
            val = bits % bound
            if bits - val + (bound - 1) < (1 << 31):
                return val


def max_mine(seed, sites):
    """The sites' maxMineSize as cr.core.MapGen draws it (level 4: the queens' HP first, then rate, gold, radius, x, y a pair),
    with the increments by the final position; and a check: the drawn radii against the recorded ones (True when all agree)."""
    rnd = JRandom(seed)
    rnd.next_int(16)
    rates, radii = [], []
    for p in range(len(sites) // 2):
        r = rnd.next_int(3) + 1
        rnd.next_int(51)
        rad = rnd.next_int(31) + 60
        rnd.next_int(1920)
        rnd.next_int(1000)
        rates += [r, r]
        radii += [rad, rad]
    out = []
    for i, (sid, x, y, rr) in enumerate(sites):
        m = rates[i]
        dd = (x - 960) ** 2 + (y - 500) ** 2
        if dd < 500 * 500:
            m += 1
        if dd < 200 * 200:
            m += 1
        out.append(m)
    return out, all(radii[i] == sites[i][3] for i in range(len(sites)))


def lines(stdout):
    if stdout is None:
        return None, None
    ls = stdout.split("\n")
    return (ls[0] if ls else None), (ls[1] if len(ls) > 1 else None)
