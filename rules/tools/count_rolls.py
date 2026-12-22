#!/usr/bin/env python3
"""How often each face of a hero's die comes up in a run (the model, SET=play), and what stood round it.

Reads rules/rules_d20.py (never changes it): the source is loaded into a module of its own with
one line put into attack(), after the flips and before any damage, that hands the roll to HOOK. Nothing else is touched,
so the runs are the model's own runs, draw for draw.

    python3 count_rolls.py [runs=200] [party=coop] [seed=77] [KEY=value ...]
writes out/rolls_<party>.json: one row a roll, and prints the table.
"""
import json
import os
import sys
import types

RULES = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
sys.path.insert(0, RULES)
sys.dont_write_bytecode = True


def load(patches=()):
    path = os.path.join(RULES, "rules_d20.py")
    src = open(path, encoding="utf-8").read()
    at = "        hit = [o[0] for o in out if o[1] > MISS]\n        for tgt, deg, dmg, face, rneed, spell, kept, need, kill in out:\n"
    assert src.count(at) == 1
    src = src.replace(at, "        HOOK and HOOK(att, skl, dice, out, flipped, free, follow, res)\n" + at)
    for a, b in patches:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    m = types.ModuleType("rules_d20_loot")
    m.__file__ = path
    m.HOOK = None
    exec(compile(src, path, "exec"), m.__dict__)
    return m


def main(argv):
    n = next((int(a) for a in argv if a.isdigit()), 200)
    party = next((a for a in argv if not a.isdigit() and "=" not in a), "coop")
    m = load()
    for k, v in m.SETS["play"].items():
        m.setting(k, str(v))
    for a in argv:
        if "=" in a and not a.startswith("seed"):
            k, v = a.split("=")
            m.setting(k, v)
    if party not in m.PARTIES:
        m.written_party(party)
    rows, now = [], dict(run=0, fight=0, stage=0)
    base_fight = m.fight

    def fight(p, foes, rng, state=None, log=None, ambush=False):
        now["fight"] += 1
        now["stage"] = foes[0].stage if foes else 0
        now["n"] = len(foes)
        res = base_fight(p, foes, rng, state, log, ambush)
        fights.append((now["run"], now["fight"], now["stage"], res["rounds"], res["pa"], bool(res["win"]),
                       [dict(name=q.name, hero=q.hero) for q in p if q.hero] and len(foes)))
        return res
    m.fight = fight
    fights, foe_rolls = [], []

    def hook(att, skl, dice, out, flipped, free, follow, res):
        kept = out[0][6]
        if att.side == 0 and att.hero:
            rows.append((now["run"], now["fight"], now["stage"], att.name, skl["name"], kept, list(dice), bool(flipped),
                         [o[1] for o in out], bool(free or follow), m._CLOCK[1], m._CLOCK[0],
                         [round(o[2]) for o in out], round(att.hp / float(att.max_hp), 2)))
        elif att.side == 1:
            foe_rolls.append((now["run"], now["fight"], now["stage"], att.name, skl["name"], kept,
                              [o[0].name for o in out if o[0].hero], [o[1] for o in out], [round(o[2]) for o in out]))
    m.HOOK = hook
    rng = m.Rng(77)
    runs = []
    for i in range(n):
        now["run"] = i
        runs.append(m.run(party, rng, 2, None))
    json.dump(dict(n=n, party=party, rows=rows, foe=foe_rolls, fights=fights,
                   runs=[dict(cleared=r["cleared"], mins=r["mins"], lost=r["lost_at"], tally={k: v for k, v in r["tally"].items() if isinstance(v, (int, float))}) for r in runs]),
              open(os.path.join(OUT, "rolls_%s.json" % party.replace("/", "_").replace("+", "-")), "w"))
    full = {i for i, r in enumerate(runs) if r["cleared"] == 27}
    print("%s: %d runs, %.1f%% cleared, %.0f min a full run" % (party, n, 100.0 * len(full) / n, sum(runs[i]["mins"] for i in full) / max(1, len(full))))
    nf = sum(1 for f in fights if f[0] in full)
    print("fights a full run %.1f" % (nf / max(1, len(full))))
    for h in m.PARTIES[party][0]:
        rs = [r for r in rows if r[3] == h and r[0] in full]
        faces = [sum(1 for r in rs if r[5] == f) for f in range(1, 21)]
        k = float(max(1, len(full)))
        hits = sum(1 for r in rs if max(r[8]) >= 2) / k
        print("%-8s rolls a full run %.1f (a fight %.1f), two dice %.0f%%, flipped %.1f, any hit %.0f%%" % (
            h, len(rs) / k, len(rs) / max(1, nf), 100.0 * sum(1 for r in rs if len(r[6]) > 1) / max(1, len(rs)), sum(1 for r in rs if r[7]) / k, 100 * hits / (len(rs) / k)))
        print("         face as it lies, times a full run: " + " ".join("%d:%.1f" % (f + 1, c / k) for f, c in enumerate(faces)))
        sk = {}
        for r in rs:
            sk[r[4]] = sk.get(r[4], 0) + 1
        print("         moves: " + ", ".join("%s %.1f" % (a, b / k) for a, b in sorted(sk.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main(sys.argv[1:])
