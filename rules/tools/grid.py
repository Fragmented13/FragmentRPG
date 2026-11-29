"""Whole runs for several parties under named sets of changes, one compact line a set.
   python3 grid.py <n runs> <parties, comma-separated> name:KEY=value,... ..."""
import copy, sys, multiprocessing as mp
import rules_v0 as R

BASE, SKBASE = copy.deepcopy(R.K), copy.deepcopy(R.SK)


def apply(over):
    R.K.clear()
    R.K.update(copy.deepcopy(BASE))
    for name, skl in SKBASE.items():
        R.SK[name].update(skl)
    for k, v in over.items():
        if k.startswith("SK."):
            _, name, field = k.split(".")
            R.SK[name.replace("_", " ")][field] = v
        elif "." in k:
            a, b = k.split(".")
            R.K[a][b] = v
        else:
            R.K[k] = v


def one(job):
    name, over, n, kinds, allowed = job
    apply(over)
    stages, cells = R.plan(), []
    for kind in kinds:
        rng = R.Rng(77)
        acts, mins, bought, lost = [0, 0, 0], 0.0, 0, {"normal": 0, "mini": 0, "boss": 0}
        for _ in range(n):
            r = R.run(kind, rng, allowed)
            for a in range(3):
                acts[a] += r["cleared"] >= 9 * (a + 1)
            if r["cleared"] == 27:
                mins += r["mins"]
                bought += r["bought"]
            for s in r["lost_at"]:
                lost[stages[s - 1]["kind"]] += 1
        tot = max(1, sum(lost.values()))
        cells.append("%-7s %5.1f (%3.0f %3.0f) boss %2.0f%% %3.0f min %4.1f pot" % (
            kind, 100.0 * acts[2] / n, 100.0 * acts[0] / n, 100.0 * acts[1] / n, 100.0 * lost["boss"] / tot,
            mins / max(1, acts[2]), bought / max(1, acts[2])))
    return "%-22s | %s" % (name, " | ".join(cells))


if __name__ == "__main__":
    n, kinds = int(sys.argv[1]), sys.argv[2].split(",")
    jobs = []
    for a in sys.argv[3:]:
        name, _, rest = a.partition(":")
        allowed = 2
        over = {}
        for kv in filter(None, rest.split(",")):
            k, v = kv.split("=")
            if k == "FAILS":
                allowed = int(v)
            else:
                over[k] = float(v)
        jobs.append((name, over, n, kinds, allowed))
    print("set                    | party    full (act1 act2), share of lost fights at a boss, minutes of a full run, potions bought in one")
    with mp.Pool(2) as pool:
        for line in pool.imap(one, jobs):
            print(line, flush=True)
