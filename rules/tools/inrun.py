"""What a fight looks like as a run meets it (health and potions as they stand), by kind of stage and act.
   python3 inrun.py <n runs> <parties, comma-separated> [KEY=value ...]"""
import collections, sys
import rules_v0 as R

n, kinds = int(sys.argv[1]), sys.argv[2].split(",")
for a in sys.argv[3:]:
    k, v = a.split("=")
    if "." in k:
        R.K[k.split(".")[0]][k.split(".")[1]] = float(v)
    else:
        R.K[k] = float(v)
cur = {}
_enc, _fight = R.encounter, R.fight


def encounter(st, rng, heroes=1):
    cur["st"] = st
    return _enc(st, rng, heroes)


def fight(party, foes, rng, state=None, log=None):
    st = cur["st"]
    start = sum(p.hp for p in party) / sum(p.max_hp for p in party)
    pots = state["potions"]
    res = _fight(party, foes, rng, state, log)
    d = STATS[(st["kind"], st["act"])]
    d["n"] += 1
    d["win"] += res["win"]
    d["rounds"] += res["rounds"]
    d["min"] += R.minutes(res)
    d["start"] += start
    d["pots"] += pots
    d["drunk"] += pots - state["potions"]
    d["pa"] += res["pa"]
    d["rep"] += res["rep"]
    d["downs"] += res["downs"]
    if res["win"]:
        d["left"] += sum(p.hp for p in party) / sum(p.max_hp for p in party)
    return res


R.encounter, R.fight = encounter, fight
for kind in kinds:
    STATS = collections.defaultdict(lambda: collections.Counter())
    rng = R.Rng(77)
    for _ in range(n):
        R.run(kind, rng, 2)
    print("== %s: fights as a run meets them (two fails allowed)" % kind)
    print("  kind   act  fights  won%  rounds   min  health in  health left  potions in  drunk  downs  repeats")
    tot = collections.Counter()
    for key in sorted(STATS, key=lambda k: (k[1], ("normal", "mini", "boss").index(k[0]))):
        d = STATS[key]
        tot.update(d)
        print("  %-6s %3d  %6d  %4.1f  %6.1f  %4.1f  %8.0f%%  %10.0f%%  %10.1f  %5.1f  %5.2f  %6.0f%%" % (
            key[0], key[1], d["n"], 100.0 * d["win"] / d["n"], d["rounds"] / d["n"], d["min"] / d["n"], 100.0 * d["start"] / d["n"],
            100.0 * d["left"] / max(1, d["win"]), d["pots"] / d["n"], d["drunk"] / d["n"], d["downs"] / d["n"],
            100.0 * d["rep"] / d["pa"]))
    print("  all: %.1f%% of party actions repeat the last order; %.1f potions drunk in a fight" % (
        100.0 * tot["rep"] / tot["pa"], tot["drunk"] / tot["n"]))
