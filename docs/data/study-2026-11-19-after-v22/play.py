"""The games of v22's play in Gold, for the study of 2026-11-19 (the next candidate after v22's uploads).

v22 is v21 with the archers against the enemy's giants (ARCHERS=40); the rule acts only once an enemy giant barracks
stands or an enemy giant is out, so wherever the opponent builds no giant barracks v22 prints v21's commands (on v22's
own games `cgAttribute -Pbot=v21` says SAME in 181 of 270, DIFF in 89, all of them games with a giant barracks). v21 is
v20 with the rule of the early barracks, which acted in 8 of v21's 371 games and would have changed 29 of v20's 295 (the
experiment of 2026-11-18, docs/data/exp-2026-11-18-rush-towers/arena.py, changed_for_v20).

The play's games, used through the study:
- every one of v22's 270 Gold games (agents 6906593, 6906628, 6908887; 2026-11-19);
- v21's Gold games without an enemy giant barracks (all five uploads, the cut-short first one included; 2026-11-18);
- v20's Gold games without an enemy giant barracks that the rule of the early barracks would not change (2026-11-17).
So the play's games with a giant barracks are v22's alone (91), and those without one are three days' worth.

Usage from a script in this folder:
    import importlib.util, os
    _s = importlib.util.spec_from_file_location("v22_play", os.path.join(HERE, "play.py")); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
    games = P.play()          # list of game dicts, each with g["ver"] in ("v20", "v21", "v22")
    v20, v21, v22 = P.versions()
The game dicts are the loaders' of the earlier rounds (see docs/data/exp-2026-11-18-archers/arena.py, load(), and the
definitions in docs/data/exp-2026-11-17-press-towers/arena.py and docs/data/study-2026-11-18-after-v21/losses.py), with:
  won, death, race_lost, kill, race_won, tie, tie1, tie0, removed, margin, turns, race, standoff, seat, upload, rating, opp,
  ts (our turns.csv rows), op (theirs), ev / wv (our events and waves), kd0_50 ... okd0_250 (HP to knights by phase),
  kdp / okdp (by the phases 0-24, 25-49, 50-99, 100-149, 150-199, 200-249), rel*/orel* (knight releases), T50..T200 (own
  towers), inc*/oinc* (income), oM* (their mines), gold / ogold (mined over the game), giants (a giant wave of theirs),
  boom (four mines before turn 120), td / otd (HP to towers), obar (their first knight barracks' turn), early (it on turns
  0-5), hasgb (a giant barracks of theirs), gbar, grel (their giant trainings' turns), ngi, tlost / ntl (own towers lost
  to giants), abar / arel / nar (our archer barracks and releases), fc / fcT (the first contact's turn and own towers).
Run python with -B so that no __pycache__ lands in docs/.
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("archers_arena", os.path.join(HERE, "..", "exp-2026-11-18-archers", "arena.py"))
AR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(AR)
R, A, Lz, C = AR.R, AR.A, AR.Lz, AR.C

_cache = {}


def versions():
    """v20's, v21's and v22's Gold games, loaded once."""
    if not _cache:
        for name in ("v20", "v21", "v22"):
            _cache[name] = AR.load(name)
        _cache["changed20"], _ = R.changed_for_v20()
    return _cache["v20"], _cache["v21"], _cache["v22"]


def play():
    v20, v21, v22 = versions()
    changed = _cache["changed20"]
    out = list(v22)
    out += [g for g in v21 if not g["hasgb"]]
    out += [g for g in v20 if not g["hasgb"] and g["gid"] not in changed]
    return out


def m(xs):
    return A.mean(list(xs))


if __name__ == "__main__":
    v20, v21, v22 = versions()
    p = play()
    from collections import Counter
    print("v20 %d, v21 %d, v22 %d; the play %d: %s" % (len(v20), len(v21), len(v22), len(p), dict(Counter(g["ver"] for g in p))))
    print("with a giant barracks: %d (all v22's); without: %d" % (sum(1 for g in p if g["hasgb"]), sum(1 for g in p if not g["hasgb"])))
