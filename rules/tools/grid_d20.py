"""Whole runs of the d20 model for several parties under named sets of changes, one compact line a set.
   python3 tools/grid_d20.py <n runs> <parties, comma-separated> name:KEY=value,... ...      (from rules/)
   A key is a number of rules_d20's D or of rules_v0's K (KIND.key for one inside a group); FAILS=n sets the fails allowed."""
import copy, os, sys, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

BASE_D, BASE_K, BASE_NUM = copy.deepcopy(M.D), copy.deepcopy(M.K), dict(M.NUM)
SKBASE = copy.deepcopy(M.SK)


def apply(over):
    M.D.clear()
    M.D.update(copy.deepcopy(BASE_D))
    M.K.clear()
    M.K.update(copy.deepcopy(BASE_K))
    M.NUM.clear()
    M.NUM.update(BASE_NUM)
    for name, skl in SKBASE.items():
        M.SK[name].update(skl)
    for k, v in over.items():
        M.setting(k, v)
    M._CH.clear()


def one(job):
    name, over, n, kinds, allowed = job
    apply(over)
    stages, cells = M.plan(), []
    for kind in kinds:
        rng = M.Rng(77)
        acts, mins, lost = [0, 0, 0], 0.0, {"normal": 0, "mini": 0, "boss": 0}
        t = dict(camp=0, breather=0, on=0, food=0, behind=0)
        for _ in range(n):
            r = M.run(kind, rng, allowed)
            for a in range(3):
                acts[a] += r["cleared"] >= 9 * (a + 1)
            if r["cleared"] == 27:
                mins += r["mins"]
                for k in t:
                    t[k] += r["tally"][k]
            for s in r["lost_at"]:
                lost[stages[s - 1]["kind"]] += 1
        tot, full = max(1, sum(lost.values())), float(max(1, acts[2]))
        cells.append("%-7s %5.1f (%3.0f %3.0f) boss %2.0f%% %3.0f min  camp %4.1f br %4.1f on %4.1f food %4.1f behind %4.1f" % (
            kind, 100.0 * acts[2] / n, 100.0 * acts[0] / n, 100.0 * acts[1] / n, 100.0 * lost["boss"] / tot, mins / full,
            t["camp"] / full, t["breather"] / full, t["on"] / full, t["food"] / full, t["behind"] / full))
    return "%-26s | %s" % (name, " | ".join(cells))


if __name__ == "__main__":
    n, kinds = int(sys.argv[1]), sys.argv[2].split(",")
    jobs = []
    for a in sys.argv[3:]:
        name, _, rest = a.partition(":")
        allowed, over = 2, {}
        for kv in filter(None, rest.split(",")):
            k, v = kv.split("=")
            if k == "FAILS":
                allowed = int(v)
            else:
                over[k] = v
        jobs.append((name, over, n, kinds, allowed))
    print("set                        | party    full (act1 act2), share of lost fights at a boss, minutes of a full run; in a full run: camps, breathers, went on, food found, fights a level behind")
    with mp.Pool(2) as pool:
        for line in pool.imap(one, jobs):
            print(line, flush=True)
