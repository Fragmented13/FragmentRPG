"""Spell upgrades (Angel, Dec 13, late; a proposal, UPGRADES=1): which upgrades the simulated player ends a run with.
For each party, over n runs with the proposal's numbers (no styles during a run, the retune of Dec 13), each class's
upgrades and how many runs ended with them at rank I, II and III (the run's state at its end, after any loss sent it
back to a checkpoint).

    python3 tools/upgrades_d20.py [runs a party]      from rules/; 150 runs a party take about two minutes"""
import collections
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

TUNED = dict(STYLES=0, UPGRADES=1, COOP_DMG=0.25)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
for k, v in TUNED.items():
    M.setting(k, v)
for kind in ("NORMAL", "MINIBOSS"):
    M.D[kind]["dmg"] = 1.86
M.D["BOSS"]["dmg"] = 2.13
final = {}
real = M.pick_ups


def watch(party, state, frm, to, rng):
    real(party, state, frm, to, rng)
    final["state"] = state


M.pick_ups = watch
for kind in ("coop", "solo"):
    rng, won = M.Rng(77), 0
    ranks = collections.defaultdict(collections.Counter)
    for _ in range(n):
        final.clear()
        won += M.run(kind, rng, 2)["cleared"] == 27
        for seat, got in (final.get("state") or {"ups": {}})["ups"].items():
            cls = M.PARTIES[kind][0][seat]      # the run keeps upgrades by seat; heroes sit first
            for up, r in got.items():
                ranks[(cls, up)][r] += 1
    print("%s: %d runs, %.1f%% cleared; runs that ended with each upgrade at rank I, II, III" % (kind, n, 100.0 * won / n))
    for cls, pool in M.UPS.items():
        for up, tag, e in pool:
            c = ranks.get((cls, up))
            if c:
                print("  %-8s %-13s %-7s I %3d  II %3d  III %3d" % (cls, up, tag, c[1], c[2], c[3]))
