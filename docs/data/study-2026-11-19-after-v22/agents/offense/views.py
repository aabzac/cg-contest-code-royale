"""The recorded viewer frames of a CG Code Royale replay, read without the game rules: every creep's position and HP after
each turn, the queens' positions and HP, the towers with their owner, HP and range. A Python port of the parts of
cr.tools.CgReplay (frame grouping) and cr.tools.CgViewReplay (entity and tooltip deltas, owners) that this needs.

- A turn k (0-based) is the keyframe that closes the turn's two stdout frames; its view is the state after turn k.
- A creep is a registered unit entity (tooltip type KNIGHT, ARCHER or GIANT); its owner is the image of the entity two ids
  below (Unite_Base_Rouge: seat 0, Unite_Base_Bleu: seat 1), its HP that entity's "Health: N" tooltip. Entity ids are not
  reused, so the id follows one creep from its spawn to its end. The position is kept whatever the HP, so the turn a creep
  dies still shows where it ended (a knight deals its damage before it ages and before the towers shoot).
- A queen: the registered Queen entities (owner as for a creep); her HP: the HUD texts at (553, 1053) and (1771, 1053).
- A site: the registered Site entities ("id" the site id); its centre the entity's x, y; "Radius: N". A tower: the site's
  tooltip holds "TOWER", "Health: N" and "Range: N"; its owner the visible tower sprite at the centre (images "TR01," for
  seat 0, "TB01," for seat 1), as CgViewReplay.buildingOwner reads it.
"""
import json
import re

UPD = re.compile(r"^U (\d+) ([0-9.]+) (.*)$")
NUM = re.compile(r"(?:^| )(x|y|v|a) (-?\d+(?:\.\d+)?)(?= |$)")
IMG = re.compile(r"(?:^| )(i|I) (\S+)")
TXT = re.compile(r"(?:^| )T (-?\d+)(?= |$)")
CREEPS = {"KNIGHT": 0, "ARCHER": 1, "GIANT": 2}


def _view(raw):
    if not raw:
        return None
    nl = raw.find("\n")
    if nl < 0:
        return None
    body = raw[nl + 1:].strip()
    if not body:
        return None
    o = json.loads(body)
    f = o.get("frame", o)
    reg, texts = {}, {}
    tt = f.get("tooltips") or []
    if len(tt) > 0:
        reg = {int(k): v for k, v in tt[0].items()}
    if len(tt) > 1:
        texts = {int(k): v for k, v in tt[1].items()}
    return f.get("entitymodule", []), reg, texts


def _value(lines, prefix):
    if lines:
        for line in lines:
            if line.startswith(prefix):
                try:
                    return int(line[len(prefix):])
                except ValueError:
                    return None
    return None


class _State:
    def __init__(self):
        # entity id -> [x, y, visible, alpha, image, images, text]
        self.ent = {}
        self.reg = {}
        self.texts = {}
        self.towerimg = set()

    def apply(self, view):
        if view is None:
            return
        ents, reg, texts = view
        self.reg.update(reg)
        self.texts.update(texts)
        for cmd in ents:
            m = UPD.match(cmd)
            if not m:
                continue
            i = int(m.group(1))
            e = self.ent.get(i)
            if e is None:
                e = [None, None, True, 1.0, None, None, None]
                self.ent[i] = e
            props = m.group(3)
            for k, v in NUM.findall(props):
                if k == "x":
                    e[0] = int(float(v))
                elif k == "y":
                    e[1] = int(float(v))
                elif k == "v":
                    e[2] = float(v) != 0
                else:
                    e[3] = float(v)
            for k, v in IMG.findall(props):
                if k == "i":
                    e[4] = v
                else:
                    e[5] = v
                    self.towerimg.add(i)
            for v in TXT.findall(props):
                e[6] = int(v)

    def owner(self, unit):
        base = self.ent.get(unit - 2)
        img = base[4] if base else None
        return 0 if img == "Unite_Base_Rouge" else 1 if img == "Unite_Base_Bleu" else None


def load(path):
    """The game: {"gid", "seed", "agents", "pseudo", "ranks", "scores", "sites": {site: (x, y, r)}, "turns": [turn...]}; a
    turn: {"q": [(x, y), (x, y)], "hp": [h0, h1], "gold": [g0, g1] (the HUD's), "c": {id: (owner, type, x, y, hp, shown)},
    "tw": [(site, owner, x, y, range, hp)], "st": {site: -1 free, 0 mine, 1 tower, 2 barracks (from its tooltip)},
    "cmd": [stdout0, stdout1]}."""
    d = json.load(open(path, encoding="utf-8"))
    frames = d["frames"]
    seed = None
    for line in d.get("refereeInput", "").split("\n"):
        line = line.strip()
        if line.startswith("seed="):
            seed = int(line[5:])
    agents, pseudo = [None, None], [None, None]
    for a in d.get("agents", []):
        agents[a["index"]] = a.get("agentId")
        pseudo[a["index"]] = (a.get("codingamer") or {}).get("pseudo")
    st = _State()
    st.apply(_view(frames[0].get("view")))
    sites = {}
    for eid, props in st.reg.items():
        if props.get("type") == "Site":
            e = st.ent[eid]
            sites[props["id"]] = (e[0], e[1], _value(st.texts.get(eid), "Radius: "), eid)
    hud, gud = [None, None], [None, None]
    for eid, e in st.ent.items():
        if e[6] is not None and e[1] == 1053:
            if e[0] == 553:
                hud[0] = eid
            elif e[0] == 1771:
                hud[1] = eid
        if e[6] is not None and e[1] == 1040:
            if e[0] == 700:
                gud[0] = eid
            elif e[0] == 1020:
                gud[1] = eid
    queens = [i for i, p in st.reg.items() if p.get("type") == "Queen"]
    turns = []
    cur = [None, None]
    for f in frames[1:]:
        ag = f.get("agentId", -1)
        if ag is not None and ag >= 0 and "stdout" in f:
            cur[ag] = f["stdout"]
        if not f.get("keyframe"):
            continue
        st.apply(_view(f.get("view")))
        q = [None, None]
        for i in queens:
            o = st.owner(i)
            if o is not None:
                q[o] = (st.ent[i][0], st.ent[i][1])
        hp = [st.ent[hud[0]][6] if hud[0] is not None else None, st.ent[hud[1]][6] if hud[1] is not None else None]
        gold = [st.ent[gud[0]][6] if gud[0] is not None else None, st.ent[gud[1]][6] if gud[1] is not None else None]
        cr = {}
        for i, p in st.reg.items():
            t = CREEPS.get(p.get("type"))
            if t is None:
                continue
            e = st.ent.get(i)
            if e is None or e[0] is None:
                continue
            o = st.owner(i)
            h = _value(st.texts.get(i - 2), "Health: ")
            base = st.ent.get(i - 2)
            shown = e[2] and (base is None or base[3] != 0)
            cr[i] = (o, t, e[0], e[1], h, shown)
        tw = []
        stype = {}
        for s, (x, y, r, eid) in sites.items():
            lines = st.texts.get(eid)
            kind = -1
            for line in lines or ():
                if line.startswith("MINE ("):
                    kind = 0
                elif line == "TOWER":
                    kind = 1
                elif line.startswith("BARRACKS ("):
                    kind = 2
            stype[s] = kind
            if not lines or "TOWER" not in lines:
                continue
            ow = None
            for k in st.towerimg:
                e = st.ent[k]
                if e[0] == x and e[1] == y and e[2] and e[3] != 0 and e[5]:
                    if e[5].startswith("TR01,"):
                        ow = 0
                    elif e[5].startswith("TB01,"):
                        ow = 1
            tw.append((s, ow, x, y, _value(lines, "Range: "), _value(lines, "Health: ")))
        turns.append({"q": q, "hp": hp, "gold": gold, "c": cr, "tw": tw, "st": stype, "cmd": cur})
        cur = [None, None]
    return {"gid": d.get("gameId"), "seed": seed, "agents": agents, "pseudo": pseudo, "ranks": d.get("ranks"),
            "scores": d.get("scores"), "sites": {s: v[:3] for s, v in sites.items()}, "turns": turns}
