"""Styles that grow (RANKS, a draft of Dec 13): how far each style climbs in whole runs with RANKS=1. For each party,
in how many runs each style was taken and the rank it ended at (the run's state at its end, after any loss sent it
back to a checkpoint).

    python3 tools/ranks_d20.py [runs a party]      from rules/; 150 runs a party take about a minute and a half"""
import collections
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M
M.D["RANKS"] = 1
n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
for kind in ("coop", "solo"):
    rng = M.Rng(77)
    got = collections.Counter()
    taken = collections.Counter()
    real_take = M.take_styles
    final = {}

    def watch(party, state, deeds, tally, stage, log=None):
        real_take(party, state, deeds, tally, stage, log)
        final["state"] = state
    M.take_styles = watch
    real_climb = M.climb
    def watch_climb(party, state, deeds, tally):
        real_climb(party, state, deeds, tally)
        final["state"] = state
    M.climb = watch_climb
    for i in range(n):
        final.clear()
        r = M.run(kind, rng)
        st = final.get("state")
        if not st:
            continue
        for seat, style in st["styles"]:        # by seat since the run's state is kept by seat
            taken[style] += 1
            got[(style, st["ranks"].get(seat, 1))] += 1
    M.take_styles, M.climb = real_take, real_climb
    print(kind, n, "runs")
    for style in M.STYLE_NAME:
        if taken[style]:
            print("  %-10s taken %4d  I %3d  II %3d  III %3d" % (style, taken[style], got[(style, 1)], got[(style, 2)], got[(style, 3)]))
