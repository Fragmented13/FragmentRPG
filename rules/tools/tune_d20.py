"""Tunes the d20 model's enemy damage to a clear rate, by bisection: first the base damage on the party of one hero
(the step for more heroes does not touch it), then the step for each hero after the first on the party of four.
   python3 tools/tune_d20.py <n runs> <target %> name:KEY=value,...[,RATIO=boss damage over normal damage] ...   (from rules/)"""
import os, sys, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_d20 as G
M = G.M


def cleared(kind, n, over):
    G.apply(over)
    rng = M.Rng(77)
    return 100.0 * sum(M.run(kind, rng, 2)["cleared"] == 27 for _ in range(n)) / n


def bisect(f, lo, hi, target, steps):
    """f falls as its argument rises."""
    for _ in range(steps):
        mid = (lo + hi) / 2.0
        if f(mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def one(job):
    name, over, n, target = job
    over = dict(over)
    ratio = float(over.pop("RATIO", 1.44 / 1.40))

    def with_base(d):
        o = dict(over)
        o.update({"NORMAL.dmg": d, "MINIBOSS.dmg": d, "BOSS.dmg": d * ratio})
        return o
    d = round(bisect(lambda d: cleared("solo", n, with_base(d)), 1.0, 2.0, target, 7), 2)
    base = with_base(d)

    def with_step(s):
        o = dict(base)
        o["COOP_DMG"] = s
        return o
    s = round(bisect(lambda s: cleared("coop", n, with_step(s)), 0.0, 0.5, target, 7), 3)
    final = with_step(s)
    return "%-22s base damage %.2f (boss %.2f), step %.3f: solo %.1f%%, coop %.1f%%   %s" % (
        name, d, d * ratio, s, cleared("solo", n, final), cleared("coop", n, final),
        ",".join("%s=%s" % kv for kv in final.items()))


if __name__ == "__main__":
    n, target = int(sys.argv[1]), float(sys.argv[2])
    jobs = []
    for a in sys.argv[3:]:
        name, _, rest = a.partition(":")
        jobs.append((name, dict(kv.split("=") for kv in filter(None, rest.split(","))), n, target))
    with mp.Pool(2) as pool:
        for line in pool.imap(one, jobs):
            print(line, flush=True)
