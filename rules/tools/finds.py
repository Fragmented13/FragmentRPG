#!/usr/bin/env python3
"""What a band finds on ROAD.md's road by loot.json's drop tables: how many, how often, how many runes stand on each die
by the last boss, and how often each will have woken. Minutes: fights as the model reads them (met 200 coop SET=play,
out/met200.txt); places, forks, events and nights as named below (targets of ROAD.md and between/REPORT.md, not measured).
    python3 finds.py [runs=20000]"""
import json, os, random, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
L = json.load(open(os.path.join(ROOT, "loot.json"))); DR = L["drops"]
RATE = json.load(open(os.path.join(ROOT, "out", "rate_coop.json")))
FIGHT = {1: 2.4, 2: 2.6, 3: 2.2}; MINI = {1: 3.7, 2: 3.2, 3: 3.2}; BOSS = {1: 4.9, 2: 4.1, 3: 3.5}
MIN = dict(place=3.0, fork=0.4, event=1.0, night=3.0, walk=0.6)          # walk: from one stop to the next
HOME = {r["id"]: r["home"] for r in L["runes"]}; NEED = {"low": (2, 4), "any": (2, 9), "high": (7, 9), "fool": (1, 1), "crown": (10, 10)}
def pick(rng, w):
    x = rng.random() * sum(w.values())
    for k, v in w.items():
        x -= v
        if x < 0: return k
    return k
def run(rng, buy=True):
    t, gold, out, finds, stones, night_no = 0.0, 0, [], [], 0, 0
    dice = [{L["die"]["birth"][c]["rune"]: 0.0} for c in ("Tank", "Warrior", "Mage", "Healer")]   # rune -> fights fought when cut
    fights = 0; c = dict(stone=0, charm=0, road=0, weapon=0, heart=0, potion=0, food=0, gold=0); fc = dict(fight=0, elite=0, place=0, event=0, trader=0)
    held = {"charm": 0, "road": 0}
    def find(kind, src):
        nonlocal stones
        c[kind] += 1
        if kind in ("stone", "charm", "road", "weapon", "heart"): finds.append((t, kind, src))
        if kind == "stone": stones += 1
        if kind in held: held[kind] += 1
    def thing(w, src):
        k = pick(rng, w)
        if k in ("charm", "road") and held[k] >= 14: k = "stone"
        if k.startswith("gold"): c["gold"] += 10
        elif k != "nothing": find(k, src)
    def fight(land, elite=False):
        nonlocal t, fights
        t += FIGHT[land]; fights += 1
        if elite: c["gold"] += 24; fc["elite"] += 1; find(pick(rng, DR["elite"]["of"]), "elite")
        else: c["gold"] += 12; fc["fight"] += 1; thing(DR["fight"]["leaves"], "fight")
    def place():
        nonlocal t
        t += MIN["place"]; fc["place"] += 1; n = rng.randint(1, 3)                     # of the two to four things, what is carried out
        find(pick(rng, {k: v for k, v in DR["place"]["of"].items() if k in ("stone", "charm", "road")}), "place")
        for _ in range(n - 1): thing(DR["place"]["of"], "place")
    def event():
        nonlocal t
        t += MIN["event"]; fc["event"] += 1
        if rng.random() < 0.33: find(pick(rng, {"stone": 18, "road": 15}), "event")
    def fork(land):
        nonlocal t
        t += MIN["fork"]; k = pick(rng, dict(fight=36, elite=26, place=18, event=10, trader=6, shrine=4))
        if k in ("fight", "elite"): fight(land, k == "elite")
        elif k == "place": place()
        elif k == "event": event()
        elif k == "trader": trade(True, land)
        else: t += 0.5
    def trade(cart, land):
        nonlocal stones
        fc["trader"] += cart
        for ware, price in (("potion", 25), ("stone", 30), ("charm" if rng.random() < .5 else "road", 40), ("potion", 25), ("food", 40)):
            if c["gold"] - spent[0] >= price + 10 and (ware != "stone" or rng.random() < 0.7) and (ware not in ("charm", "road") or rng.random() < 0.35) and (ware != "food" or rng.random() < 0.2):
                spent[0] += price; find(ware, "trader") if ware != "food" else c.__setitem__("food", c["food"] + 1)
    def night(land):
        nonlocal t, stones, night_no
        t += MIN["night"]; night_no += 1; trade(False, land)
        for _ in range(DR and 3):                                                 # three strokes: to the die with the fewest runes
            if stones <= 0: break
            d = min(dice, key=lambda x: (len(x), rng.random())); names = [r for r in HOME if HOME[r] not in ("fool", "crown") and r not in d]
            d[rng.choice(names)] = fights; stones -= 1
    spent = [0]
    for land in (1, 2, 3):
        for stop in ("fight", "fork", "place", "N", "fight", "fork", "mini", "N", "pe", "fight", "fork", "N", "boss"):
            if stop != "N": t += MIN["walk"]
            if stop == "fight": fight(land)
            elif stop == "fork": fork(land)
            elif stop == "place": place()
            elif stop == "pe": place() if rng.random() < .5 else event()
            elif stop == "N": night(land)
            elif stop == "mini": t += MINI[land]; fights += 1; c["gold"] += 36; find("weapon", "mini")
            else:
                t += BOSS[land]; fights += 1; c["gold"] += 48
                if land < 3:
                    for r in rng.sample(["Wish", "Trapdoor", "Held Breath", "All Bells"], 2):
                        find("heart", "boss"); d = min([x for x in dice if r not in x], key=lambda x: (sum(HOME[q] in ("fool", "crown") for q in x), rng.random())); d[r] = fights
    return t, c, fc, finds, [len(d) for d in dice], fights, dice, stones, spent[0]
def main(n):
    rng = random.Random(4); tot = {}; add = lambda k, v: tot.__setitem__(k, tot.get(k, 0.0) + v)
    gaps, src, life = [], {}, {}
    who = ("Tank", "Warrior", "Mage", "Healer")
    for _ in range(n):
        t, c, fc, f, dl, fights, dice, left, spent = run(rng)
        add("min", t); add("fights", fights); add("left", left); add("spent", spent); add("finds", len(f)); add("die", sum(dl) / 4.0); add("diemin", min(dl)); add("diemax", max(dl))
        for k, v in c.items(): add(k, v)
        for k, v in fc.items(): add("n " + k, v)
        ts = [0.0] + [x[0] for x in f]; gaps += [b - a for a, b in zip(ts, ts[1:])]
        for x in f: src[(x[2], x[1])] = src.get((x[2], x[1]), 0) + 1
        for h, d in zip(who, dice):
            for r, at in d.items():
                w = (fights - at) * RATE["runes"][r]["by"][h]
                a = life.setdefault(r, [0, 0.0, 0.0]); a[0] += 1; a[1] += w; a[2] += fights - at
    m = {k: v / n for k, v in tot.items()}
    gaps.sort()
    print("a whole run: %.0f minutes, %.1f fights; gold earned %.0f, spent %.0f" % (m["min"], m["fights"], m["gold"], m["spent"]))
    print("stops: fights %.1f, elites %.1f, places %.1f, events %.1f, carts %.1f" % tuple(m["n " + k] for k in ("fight", "elite", "place", "event", "trader")))
    print("finds %.1f a band: stones %.1f, hearts %.1f, charms %.1f, road things %.1f, weapons %.1f; and potions %.1f" % tuple(m[k] for k in ("finds", "stone", "heart", "charm", "road", "weapon", "potion")))
    print("one find each %.1f minutes for the band, each %.1f for a hero; half the waits are under %.1f, nine in ten under %.1f" % (m["min"] / m["finds"], 4 * m["min"] / m["finds"], gaps[len(gaps) // 2], gaps[int(.9 * len(gaps))]))
    print("runes on a die at the end %.1f (the emptiest %.1f, the fullest %.1f); stones never cut %.1f" % (m["die"], m["diemin"], m["diemax"], m["left"]))
    for k, v in sorted(src.items(), key=lambda x: -x[1]): print("   %-8s %-7s %.2f a run" % (k[0], k[1], v / n))
    allw = [a[1] / a[0] for a in life.values()]
    print("wakes in a rune's life, from the night it is cut to the end: %.1f on average" % (sum(a[1] for a in life.values()) / sum(a[0] for a in life.values())))
    print("   " + ", ".join("%s %.1f" % (r, a[1] / a[0]) for r, a in sorted(life.items(), key=lambda x: -x[1][1] / x[1][0])))
    json.dump(dict(m, sources={"%s %s" % k: round(v / n, 2) for k, v in src.items()}, life={r: round(a[1] / a[0], 1) for r, a in life.items()}), open(os.path.join(ROOT, "out", "finds.json"), "w"), indent=1)
main(int(sys.argv[1]) if len(sys.argv) > 1 else 20000)
