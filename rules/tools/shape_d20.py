"""The shape of a run under the d20 model: fights won as met, by act and kind, one line a party and a set.
   python3 tools/shape_d20.py <n runs> <parties, comma-separated> name:KEY=value,... ...      (from rules/)"""
import os, sys, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid_d20 as G
M = G.M


def one(job):
    name, over, n, kinds = job
    G.apply(over)
    out = []
    for kind in kinds:
        rng, seen, full = M.Rng(77), [], 0
        for _ in range(n):
            full += M.run(kind, rng, 2, seen)["cleared"] == 27
        cells = []
        for act in (1, 2, 3):
            row = []
            for k in ("normal", "mini", "boss"):
                fs = [f for f in seen if f[0]["act"] == act and f[0]["kind"] == k]
                row.append("%5.1f" % (100.0 * sum(f[2]["win"] for f in fs) / max(1, len(fs))))
            cells.append("/".join(row))
        rounds = [sum(f[2]["rounds"] for f in seen if f[0]["kind"] == k) / float(max(1, sum(1 for f in seen if f[0]["kind"] == k)))
                  for k in ("normal", "boss")]
        lost = [f for f in seen if not f[2]["win"]]
        out.append("%-7s %5.1f | %s | rounds %.1f %.1f | lost at a boss %2.0f%%" % (
            kind, 100.0 * full / n, "  ".join(cells), rounds[0], rounds[1],
            100.0 * sum(1 for f in lost if f[0]["kind"] == "boss") / max(1, len(lost))))
    return "\n".join("%-24s %s" % (name, o) for o in out)


if __name__ == "__main__":
    n, kinds = int(sys.argv[1]), sys.argv[2].split(",")
    jobs = []
    for a in sys.argv[3:]:
        name, _, rest = a.partition(":")
        jobs.append((name, dict(kv.split("=") for kv in filter(None, rest.split(","))), n, kinds))
    print("set                      party   full  | won, act 1: normal/mini/boss  act 2  act 3 | rounds of a normal fight, of a boss | share of lost fights")
    with mp.Pool(2) as pool:
        for line in pool.imap(one, jobs):
            print(line, flush=True)
