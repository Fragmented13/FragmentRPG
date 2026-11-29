"""Pace and feel checks on the rules model: each named set of changes is played and measured the same way.
   python3 pace.py <n fights> <n runs> name[:KEY=value,...] ...     (results as one JSON line a set)"""
import copy, json, sys, multiprocessing as mp
import rules_v0 as R

BASE = copy.deepcopy(R.K)
SKBASE = copy.deepcopy(R.SK)
PICKS = {"normal": [1, 4, 13, 22], "mini": [5, 14, 23], "boss": [9, 18, 27]}
LOG = []
_choose = R.choose_action


def choose(u, party, foes, state):
    o = _choose(u, party, foes, state)
    LOG.append((u.name, o[2] if o[2] != "skill" else o[3]["name"], any(s["cost"] > u.mana for s in u.kit)))
    return o


R.choose_action = choose


def apply(over):
    R.K.clear()
    R.K.update(copy.deepcopy(BASE))
    for name, skl in SKBASE.items():
        R.SK[name].update(skl)
    if over.get("V0"):
        R.use_v0()
    for k, v in over.items():
        if k == "V0":
            continue
        if k.startswith("SK."):
            _, name, field = k.split(".")
            R.SK[name.replace("_", " ")][field] = v
        elif "." in k:
            a, b = k.split(".")
            R.K[a][b] = v
        else:
            R.K[k] = v


def fights(n):
    stages, out = R.plan(), {}
    for kind in ("coop", "solo"):
        for label, picks in PICKS.items():
            w = rounds = left = downs = 0
            mins, acts, rep, plain, mage_plain, mage_acts, kinds, lock = [], 0, 0, 0, 0, 0, 0, 0
            for s in picks:
                st = stages[s - 1]
                rng = R.Rng(1000 + s)
                for _ in range(n):
                    party = R.make_party(kind, st["level"])
                    for p in party:
                        p.sigc = 50 if st["kind"] == "boss" else 0
                    del LOG[:]
                    res = R.fight(party, R.encounter(st, rng, R.HEROES_IN[kind]), rng, {"potions": 1})
                    w += res["win"]
                    rounds += res["rounds"]
                    mins.append(R.minutes(res))
                    downs += res["downs"]
                    if res["win"]:
                        left += sum(p.hp for p in party) / sum(p.max_hp for p in party)
                    last, seen = {}, set()
                    for name, a, lk in LOG:
                        acts += 1
                        lock += lk
                        rep += last.get(name) == a
                        last[name] = a
                        plain += a in ("Strike", "focus", "guard")
                        if name == "Mage":
                            mage_acts += 1
                            mage_plain += a in ("Strike", "focus", "guard")
                            seen.add(a)
                    kinds += len(seen)
            m = sorted(mins)
            N = n * len(picks)
            out[kind + " " + label] = dict(win=round(100.0 * w / N, 1), rounds=round(rounds / N, 1), min=round(sum(m) / N, 1),
                                           p90=round(m[int(0.9 * N)], 1), left=round(100.0 * left / max(1, w)),
                                           downs=round(downs / N, 2), repeat=round(100.0 * rep / acts),
                                           plain=round(100.0 * plain / acts), locked=round(100.0 * lock / acts), mage_plain=round(100.0 * mage_plain / max(1, mage_acts)),
                                           mage_kinds=round(kinds / N, 1))
    return out


_fight = R.fight
CUR = {}


def counted(party, foes, rng, state=None, log=None):
    res = _fight(party, foes, rng, state, log)
    for k in ("pa", "ra", "ea"):
        CUR[k] = CUR.get(k, 0) + res[k]
    CUR["fights"] = CUR.get("fights", 0) + 1
    return res


def runs(n, allowed=2):
    out = {}
    R.fight = counted
    for kind in ("coop", "solo"):
        rng = R.Rng(77)
        tot_counts = {}
        acts = [0, 0, 0]
        mins_full = mins_all = 0.0
        lost = {"normal": 0, "mini": 0, "boss": 0}
        stages = R.plan()
        for _ in range(n):
            CUR.clear()
            r = R.run(kind, rng, allowed)
            if r["cleared"] == 27:
                for k, v in CUR.items():
                    tot_counts[k] = tot_counts.get(k, 0) + v
            for a in range(3):
                acts[a] += r["cleared"] >= 9 * (a + 1)
            mins_all += r["mins"]
            if r["cleared"] == 27:
                mins_full += r["mins"]
            for s in r["lost_at"]:
                lost[stages[s - 1]["kind"]] += 1
        tot = max(1, sum(lost.values()))
        out[kind] = dict(act1=round(100.0 * acts[0] / n, 1), act2=round(100.0 * acts[1] / n, 1), full=round(100.0 * acts[2] / n, 1),
                         min_full=round(mins_full / max(1, acts[2]), 1), min_any=round(mins_all / n, 1),
                         lost_boss=round(100.0 * lost["boss"] / tot), lost_normal=round(100.0 * lost["normal"] / tot),
                         counts={k: round(v / max(1, acts[2]), 1) for k, v in tot_counts.items()})
    R.fight = _fight
    return out


def one(job):
    name, over, nf, nr = job
    apply(over)
    return dict(name=name, over=over, fights=fights(nf) if nf else None, runs=runs(nr) if nr else None)


if __name__ == "__main__":
    nf, nr = int(sys.argv[1]), int(sys.argv[2])
    jobs = []
    for a in sys.argv[3:]:
        name, _, rest = a.partition(":")
        over = {}
        for kv in filter(None, rest.split(",")):
            k, v = kv.split("=")
            over[k] = float(v)
        jobs.append((name, over, nf, nr))
    with mp.Pool(2) as pool:
        for r in pool.imap(one, jobs):
            print(json.dumps(r), flush=True)
