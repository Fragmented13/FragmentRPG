"""How much a Stagger takes under the d20 core as step 2 tuned it, for four heroes: runs cleared and the share of the
enemies' turns it took (or, with a soft Stagger, of their turns whose roll it weakened), under each way of taming it.
results/d20/core/stagger.txt is this tool's table of Dec 10, when a soft Stagger weakened the next action; it weakens
the next roll now, so the soft rows come out differently.   python3 tools/stagger_d20.py [n=500]   (from rules/)"""
import os, sys, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_d20 as G
M = G.M
N = int(sys.argv[1]) if len(sys.argv) > 1 else 500
# every row starts from step 2's core (SET=core), where a Stagger took the unit's next action
JOBS = [("step 2: the die alone meets the Ward", {}), ("as first drafted: the whole roll", {"RIDER": "0"}),
        ("steady for 4 turns", {"STEADY_TURNS": "4"}), ("steady for 4, the whole roll", {"STEADY_TURNS": "4", "RIDER": "0"}),
        ("soft Stagger, nothing off", {"STAGGER_SOFT": "1", "STAGGER_OFF": "0"}),
        ("soft Stagger, 5 off (Angel, Dec 10)", {"STAGGER_SOFT": "1"})]


def one(job):
    name, over = job
    G.apply(dict({"SET": "core"}, **over))
    rng, seen, full = M.Rng(77), [], 0
    for _ in range(N):
        full += M.run("coop", rng, 2, seen)["cleared"] == 27
    lost, ea = sum(f[2]["lost"][1] for f in seen), sum(f[2]["ea"] for f in seen)
    soft = over.get("STAGGER_SOFT") == "1"
    return "%-38s coop %5.1f%%   enemy turns a Stagger %s: %4.1f%%" % (
        name, 100.0 * full / N, "weakened" if soft else "took", 100.0 * lost / (ea if soft else ea + lost))


if __name__ == "__main__":
    with mp.Pool(2) as pool:
        for line in pool.imap(one, JOBS):
            print(line, flush=True)
