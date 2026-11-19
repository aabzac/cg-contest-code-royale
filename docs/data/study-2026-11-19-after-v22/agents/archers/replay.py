"""The recorded viewer state of a CG Code Royale replay, decoded in Python (a port of cr.tools.CgViewReplay and
cr.tools.CgReplay; docs/replay_format.md). No game rules run here: every value is the recorded viewer's.

decode(path) -> dict with
  gid, seed, agents [id0, id1], pseudo [p0, p1], ranks, scores,
  sites: {site id: (x, y, radius)},
  frames: list; frames[k] is the state after k turns (frames[0] the initial state), so frames[t] is the state the bots
    read before turn t (the study probe's row t). Each frame: gold [g0, g1], hp [h0, h1], queens [(x, y), (x, y)],
    creeps [(entity id, owner, type 'K'/'A'/'G', x, y, hp)], structures {site: (kind 'M'/'T'/'B', owner, p1, p2)} with
    p1 = mine rate / tower HP, p2 = tower range / barracks kind ('K'/'A'/'G'),
    cmds [stdout of player 0, of player 1] of the turn that led to the frame (frames[t + 1]["cmds"] are turn t's).
An entity id names one unit for the whole game (the SDK does not reuse ids), so a unit can be followed across frames.
"""
import json
import re

UPDATE = re.compile(r"^U (\d+) ([0-9.]+) (.*)$")
NUMBER = re.compile(r"(?:^| )(x|y|v|a) (-?\d+(?:\.\d+)?)(?= |$)")
IMAGE = re.compile(r"(?:^| )(i|I) (\S+)")
TEXT_NUMBER = re.compile(r"(?:^| )T (-?\d+)(?= |$)")
MINE = re.compile(r"MINE \(\+(\d+)\)")
KIND = {"KNIGHT": "K", "ARCHER": "A", "GIANT": "G"}


class _Entity(object):
    __slots__ = ("x", "y", "text", "image", "images", "visible", "alpha")

    def __init__(self):
        self.x = self.y = self.text = self.image = self.images = None
        self.visible = True
        self.alpha = 1.0


def _parse_view(raw):
    """(entity commands, registrations, texts) of one view string, or empty ones."""
    if not raw:
        return [], {}, {}
    nl = raw.find("\n")
    if nl < 0 or nl + 1 >= len(raw):
        return [], {}, {}
    body = raw[nl + 1:].strip()
    if not body:
        return [], {}, {}
    o = json.loads(body)
    frame = o.get("frame", o)
    ents = frame.get("entitymodule", []) or []
    reg, texts = {}, {}
    tt = frame.get("tooltips")
    if tt:
        if len(tt) > 0:
            for k, v in tt[0].items():
                reg[int(k)] = v
        if len(tt) > 1:
            for k, v in tt[1].items():
                texts[int(k)] = list(v)
    return ents, reg, texts


class _State(object):
    def __init__(self):
        self.entities = {}
        self.registered = {}
        self.texts = {}

    def apply(self, view):
        ents, reg, texts = view
        self.registered.update(reg)
        self.texts.update(texts)
        for command in ents:
            m = UPDATE.match(command)
            if not m:
                continue
            eid = int(m.group(1))
            e = self.entities.get(eid)
            if e is None:
                e = self.entities[eid] = _Entity()
            props = m.group(3)
            for n in NUMBER.finditer(props):
                val = float(n.group(2))
                k = n.group(1)
                if k == "x":
                    e.x = int(val)
                elif k == "y":
                    e.y = int(val)
                elif k == "v":
                    e.visible = val != 0
                elif k == "a":
                    e.alpha = val
            for im in IMAGE.finditer(props):
                if im.group(1) == "i":
                    e.image = im.group(2)
                else:
                    e.images = im.group(2)
            for t in TEXT_NUMBER.finditer(props):
                e.text = int(t.group(1))

    def value(self, eid, prefix):
        lines = self.texts.get(eid)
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
        c = self.entities.get(group - 2)
        if c is None:
            return None
        if c.image == "Unite_Base_Rouge":
            return 0
        if c.image == "Unite_Base_Bleu":
            return 1
        return None

    def building_owner(self, kind, x, y):
        for e in self.entities.values():
            if not e.visible or e.alpha == 0 or e.x != x:
                continue
            if kind == "M" and e.y == y - 40:
                if e.image == "Mine_Rouge":
                    return 0
                if e.image == "Mine_Bleu":
                    return 1
            if e.y != y:
                continue
            if kind == "T" and e.images is not None:
                if e.images.startswith("TR01,"):
                    return 0
                if e.images.startswith("TB01,"):
                    return 1
            if kind == "B":
                if e.image == "Caserne_Rouge":
                    return 0
                if e.image == "Caserne_Bleu":
                    return 1
        return None


def decode(path):
    g = json.load(open(path, encoding="utf-8"))
    out = {"gid": int(g["gameId"]), "ranks": list(g["ranks"]), "scores": list(g["scores"]), "agents": [None, None], "pseudo": [None, None]}
    for line in g["refereeInput"].split("\n"):
        line = line.strip()
        if line.startswith("seed="):
            out["seed"] = int(line[5:])
    for a in g["agents"]:
        idx = a["index"]
        out["agents"][idx] = a["agentId"]
        out["pseudo"][idx] = (a.get("codingamer") or {}).get("pseudo")
    frames = g["frames"]
    st = _State()
    st.apply(_parse_view(frames[0]["view"]))
    sites = {}
    site_ent = {}
    for eid, props in st.registered.items():
        if props.get("type") == "Site":
            site_ent[props["id"]] = eid
    for sid, eid in sorted(site_ent.items()):
        e = st.entities[eid]
        sites[sid] = (e.x, e.y, st.value(eid, "Radius: "))
    out["sites"] = sites
    res = [_frame(st, site_ent, sites, ["", ""])]
    cur = [None, None]
    for f in frames[1:]:
        agent = f.get("agentId", -1)
        if agent is not None and agent >= 0 and "stdout" in f:
            cur[agent] = f["stdout"]
        if f.get("keyframe"):
            st.apply(_parse_view(f.get("view")))
            res.append(_frame(st, site_ent, sites, cur))
            cur = [None, None]
    out["frames"] = res
    return out


def _frame(st, site_ent, sites, cmds):
    fr = {"gold": [st.hud(700, 1040), st.hud(1020, 1040)], "hp": [st.hud(553, 1053), st.hud(1771, 1053)], "queens": [None, None], "creeps": [],
          "structures": {}, "cmds": list(cmds)}
    for eid, props in st.registered.items():
        typ = props.get("type", "")
        if typ == "Site":
            continue
        owner = st.unit_owner(eid)
        e = st.entities.get(eid)
        if e is None or owner is None:
            continue
        if typ == "Queen":
            fr["queens"][owner] = (e.x, e.y)
            continue
        hp = st.value(eid - 2, "Health: ")
        if hp is not None and hp <= 0:
            continue
        c = st.entities.get(eid - 2)
        if not e.visible or (c is not None and c.alpha == 0):
            continue
        fr["creeps"].append((eid, owner, KIND[typ], e.x, e.y, hp))
    for sid, eid in site_ent.items():
        lines = st.texts.get(eid, [])
        kind, p1, p2 = None, None, None
        for line in lines:
            m = MINE.match(line)
            if m:
                kind, p1 = "M", int(m.group(1))
            elif line == "TOWER":
                kind = "T"
                p1 = _value(lines, "Health: ")
                p2 = _value(lines, "Range: ")
            elif line.startswith("BARRACKS (") and line.endswith(")"):
                kind, p2 = "B", KIND[line[10:-1]]
        if kind is None:
            continue
        x, y, r = sites[sid]
        fr["structures"][sid] = (kind, st.building_owner(kind, x, y), p1, p2)
    return fr


def _value(lines, prefix):
    for line in lines:
        if line.startswith(prefix):
            return int(line[len(prefix):])
    return None


def lines(stdout):
    """The first two lines of a stdout block (the referee reads two a turn)."""
    if stdout is None:
        return None, None
    ls = stdout.split("\n")
    return (ls[0] if ls else None), (ls[1] if len(ls) > 1 else None)
