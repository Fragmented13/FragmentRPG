#!/usr/bin/env python3
"""A dice box and a ledger for a paper playtest: it rolls blind (nothing is shown before it is asked for),
keeps health and mana, and applies an attack's degree. The referee (the player) does everything else."""
import sys, json, pickle, random, os
D = os.path.dirname(os.path.abspath(__file__))
S, R = os.path.join(D, "state.json"), os.path.join(D, "rng.pkl")

UNITS = {  # name: hp, ac, ward, mana, flow. Level 9, act 2, four heroes (rules v0.3: enemy health x 1.0006, damage x 2.1336); the meal's tenth is in
    "Tank": (158, 16, 14, 16, 7), "Warrior": (106, 14, 13, 8, 5), "Mage": (73, 11, 16, 26, 9), "Healer": (86, 12, 17, 30, 10),
    "Trork": (120, 14, 14, 0, 0), "Ghoul": (78, 14, 12, 0, 0), "Archer": (78, 13, 13, 0, 0), "Witch": (78, 11, 16, 0, 0),
}

def half_up(x):
    return int(x + 0.5)

def load():
    st = json.load(open(S)); rng = random.Random(); rng.setstate(pickle.load(open(R, "rb"))); return st, rng

def save(st, rng):
    json.dump(st, open(S, "w")); pickle.dump(rng.getstate(), open(R, "wb"))

def show(st):
    out = []
    for n, u in st["u"].items():
        out.append("%s %d/%d%s" % (n, u["hp"], u["max"], (" m%d" % u["mana"]) if u["flow"] else ""))
    print("   [" + " | ".join(out) + "]  rolls so far: d20 %d, small %d" % (st["n20"], st["nsm"]))

def resolve(st, a):
    """a: the stored attack. Work its degree out again from its dice and apply it."""
    dice = list(a["dice"])
    floor = a.get("floor", 0)
    eff = [max(d, floor) if floor else d for d in dice]
    mode = a["mode"]
    kept = max(eff) if mode == "adv" else min(eff) if mode == "dis" else eff[0]
    total = kept + a["bonus"] + a["small"] + a.get("added", 0)
    tgt = st["u"][a["tgt"]]
    df = (tgt["ward"] if a["vs"] == "ward" else tgt["ac"]) + a.get("cover", 0)
    if kept >= a["crit"]: deg, mult = "CRIT", 1.5
    elif not a["spell"] and kept <= a["fumble"]: deg, mult = "MISS (fumble)", 0
    elif total >= df: deg, mult = "HIT", 1
    elif a["spell"] or total >= df - 4: deg, mult = "graze", 0.5
    else: deg, mult = "MISS", 0
    dmg = half_up(a["dmg"] * mult * a.get("x", 1))
    tgt["hp"] = max(0, a["hp0"] - dmg)
    rider = ""
    if a.get("rider") and mult >= 1:
        rider = "; rider (needs %d vs Ward %d): %s" % (total, tgt["ward"], "LANDS" if total >= tgt["ward"] or deg == "CRIT" else "no")
    print("   %s -> %s: dice %s%s kept %d, total %d vs %s %d: %s, %d damage -> %s %d/%d%s"
          % (a["att"], a["tgt"], dice, (" (" + mode + ")") if mode != "one" else "", kept, total, a["vs"].upper(), df, deg, dmg, a["tgt"], tgt["hp"], tgt["max"], rider))
    a["kept"] = kept; a["deg"] = deg
    return a

def main():
    if sys.argv[1] == "init":
        seed = int(sys.argv[2]); rng = random.Random(seed)
        st = {"u": {n: {"hp": h, "max": h, "ac": ac, "ward": w, "mana": m, "flow": f} for n, (h, ac, w, m, f) in UNITS.items()},
              "last": None, "n20": 0, "nsm": 0, "seed": seed}
        save(st, rng); print("ready, seed", seed); return
    st, rng = load()
    for cmd in " ".join(sys.argv[1:]).split(";"):
        w = cmd.split()
        if not w: continue
        c = w[0]
        if c == "r":
            sides = int(w[1][1:]); n = int(w[2]) if len(w) > 2 else 1
            v = [rng.randint(1, sides) for _ in range(n)]
            if sides == 20: st["n20"] += n
            else: st["nsm"] += n
            print("   %s x%d: %s%s" % (w[1], n, v, ("  # " + " ".join(w[3:])) if len(w) > 3 else ""))
        elif c == "atk":
            att, tgt, dmg = w[1], w[2], float(w[3]); o = w[4:]
            adv, dis = "adv" in o, "dis" in o
            mode = "one" if adv == dis else ("adv" if adv else "dis")
            a = {"att": att, "tgt": tgt, "dmg": dmg, "mode": mode, "vs": "ac", "bonus": 5, "small": 0, "crit": 20, "fumble": 1,
                 "spell": "spell" in o, "rider": "rider" in o, "hp0": st["u"][tgt]["hp"], "x": 1}
            nat = None
            for t in o:
                if t.startswith("vs="): a["vs"] = t[3:]
                elif t.startswith("bonus="): a["bonus"] = int(t[6:])
                elif t.startswith("crit="): a["crit"] = int(t[5:])
                elif t.startswith("fumble="): a["fumble"] = int(t[7:])
                elif t.startswith("floor="): a["floor"] = int(t[6:])
                elif t.startswith("cover="): a["cover"] = int(t[6:])
                elif t.startswith("nat="): nat = int(t[4:])
                elif t == "x2": a["x"] = 2
                elif t == "x1.25": a["x"] = 1.25
            if a["spell"] and a["vs"] == "ac": a["vs"] = "ward"
            if nat is not None: a["dice"] = [nat]; a["mode"] = "one"
            else:
                k = 1 if mode == "one" else 2
                a["dice"] = [rng.randint(1, 20) for _ in range(k)]; st["n20"] += k
            sm = []
            for t in o:
                if t in ("+d4", "-d4", "+d6", "-d6"):
                    v = rng.randint(1, int(t[2:])); st["nsm"] += 1; sm.append(t[0] + str(v)); a["small"] += v if t[0] == "+" else -v
            if sm: print("   small dice:", " ".join(sm))
            st["last"] = resolve(st, a)
        elif c == "flip":           # turn one die of the last attack over: opposite faces add to 21
            a = st["last"]; i = int(w[1]) if len(w) > 1 else a["dice"].index(min(a["dice"]))
            print("   flip: die %d becomes %d" % (a["dice"][i], 21 - a["dice"][i])); a["dice"][i] = 21 - a["dice"][i]
            st["last"] = resolve(st, a)
        elif c == "add":            # a spare die added to the last attack after it was seen
            a = st["last"]; a["added"] = a.get("added", 0) + int(w[1]); st["last"] = resolve(st, a)
        elif c == "dmg": u = st["u"][w[1]]; u["hp"] = max(0, u["hp"] - int(w[2])); print("   %s takes %s -> %d/%d" % (w[1], w[2], u["hp"], u["max"]))
        elif c == "heal": u = st["u"][w[1]]; u["hp"] = min(u["max"], u["hp"] + int(w[2])); print("   %s heals %s -> %d/%d" % (w[1], w[2], u["hp"], u["max"]))
        elif c == "mana": u = st["u"][w[1]]; u["mana"] += int(w[2]); print("   %s mana %+d -> %d" % (w[1], int(w[2]), u["mana"]))
        elif c == "flow":
            u = st["u"][w[1]]; u["mana"] += u["flow"]; print("   %s Flow +%d -> %d mana" % (w[1], u["flow"], u["mana"]))
        elif c == "set": st["u"][w[1]][w[2]] = int(w[3]); print("   %s %s = %s" % (w[1], w[2], w[3]))
        elif c == "show": pass
        else: print("   ? " + cmd)
    show(st); save(st, rng)

main()
