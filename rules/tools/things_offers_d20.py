#!/usr/bin/env python3
"""What the chests and the traders lay out, and what the things say, written down for the Java twin: rules/results/d20/things_offers.jsonl.

A line of "deal": a band and what it has, the seed, and everything a chest of that kind (or a stall) then holds, the seed as it stands after the
draws, and what is left of the band's things after taking some. A line of "texts": a hero of a level, and every thing's two texts at both steps
with that hero's own numbers. The Java test plays the same and holds each to these (dev.fragment.rpg.rules.growth.TreasureTest).

  python3 rules/tools/things_offers_d20.py            writes the file (Python 3.12 or later)
  python3 rules/tools/things_offers_d20.py --check    writes nothing; fails if the file is not what the model plays
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import rules_d20 as M                   # noqa: E402

T = M.T
OUT = os.path.join(HERE, "..", "results", "d20", "things_offers.jsonl")
KINDS = ("fight", "elite", "mini", "boss", "stall")
CLASSES = ("Tank", "Warrior", "Mage", "Healer", "Ranger")
BANDS = [("Tank", "Warrior", "Mage", "Healer"), ("Mage",), ("Warrior", "Healer"), ("Ranger", "Tank", "Ranger"), ("Healer", "Mage", "Warrior", "Ranger")]
LEVELS = (1, 6, 15)


def held(state, heroes):
    """What the band has, in words both sides use."""
    return dict(potions=state["potions"], belt=list(state["belt"]), relics=list(state["relics"]), worn={
        str(s): dict(weapon=g.get("weapon"), charm=g.get("charm"), great=sorted(g.get("great") or ()), relics=list(g.get("relics") or ()))
        for s, g in ((s, state["grown"].get(s, {})) for s, _ in heroes)})


def band(pick):
    """Some band and what it has: more the further on it is."""
    heroes = list(enumerate(pick.choice(BANDS)))
    far = pick.random()
    state = dict(potions=0, belt=[], relics=[], grown={})
    free = [x["id"] for x in T.of_kind("charm")]
    pick.shuffle(free)
    for seat, cls in heroes:
        g = dict(forms={}, cards={}, trophy=None)
        if pick.random() < far:
            mine = [x["id"] for x in T.of_kind("weapon", cls) if not any(o.get("weapon") == x["id"] for o in state["grown"].values())]
            g["weapon"] = pick.choice(mine)
        if pick.random() < far:
            g["charm"] = free.pop()
        g["great"] = [k for k in ("weapon", "charm") if g.get(k) and pick.random() < far / 2]
        state["grown"][seat] = g
    for x in pick.sample(T.of_kind("relic"), pick.choice((0, 0, 1, 2)) if far > 0.4 else 0):
        T.put(state, dict(id=x["id"], seat=None), heroes)
    others = [x["id"] for x in T.of_kind("bottle") if not x.get("potion")]
    state["belt"] = pick.sample(others, pick.randint(0, 3))
    state["potions"] = pick.randint(0, 3 - len(state["belt"]))
    return heroes, state


def deal(i):
    pick = random.Random(i)
    heroes, state = band(pick)
    kind, land = KINDS[i % len(KINDS)], pick.choice((1, 2, 2, 3))
    foes = pick.sample([x["boss"] for x in T.of_kind("relic")] + ["Trork Warrior"], 1)
    left = pick.sample([x["id"] for x in T.DATA["things"]], pick.randint(0, 4))
    lands = pick.choice((None, 0, 0, 1, 3))
    stock = None if lands is None else T.stock(lands)
    rng = M.Rng(9000 + i)
    doc = dict(deal=kind, heroes=[c for _, c in heroes], has=held(state, heroes), land=land, foes=foes, left=left, lands=lands, seed=9000 + i)
    on = T.stall(heroes, state, rng, stock) if kind == "stall" else T.chest(kind, foes, heroes, state, left, rng, land, stock)
    doc["on"] = [[x["id"], x["seat"] if x["seat"] is not None else -1, int(bool(x.get("great")))] for x in on]
    doc["after"] = str(rng.s)
    doc["takes"] = []
    for n in range(min(len(on), 2)):
        i = pick.randrange(len(on))
        old = T.put(state, on.pop(i), heroes)
        doc["takes"].append(dict(i=i, old=old, has=held(state, heroes)))
    return doc


def texts(cls, level):
    u = M.hero(cls, level)
    return dict(texts=cls, level=level, says={x["id"]: [[T.says(x, u, "say", s), T.says(x, u, "more", s)] for s in range(1, T.STEPS[x["kind"]] + 1)]
                                             for x in T.DATA["things"] if x.get("cls", cls) == cls})


def lines():
    was = dict(M.D)
    M.D.update(M.SETS["foes"])
    M.D["THINGS"] = 1
    try:
        return [json.dumps(x, ensure_ascii=False) for x in [deal(i) for i in range(1, 301)] + [texts(c, lv) for c in CLASSES for lv in LEVELS]]
    finally:
        M.D.clear()
        M.D.update(was)


if __name__ == "__main__":
    now = "\n".join(lines()) + "\n"
    if "--check" in sys.argv:
        with open(OUT, encoding="utf-8") as fh:
            ok = fh.read() == now
        print("things_offers.jsonl is what the model lays out" if ok else "things_offers.jsonl is stale: run %s" % os.path.basename(__file__))
        sys.exit(0 if ok else 1)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(now)
    print("wrote %d lines, %d kB" % (now.count("\n"), len(now) // 1024))
