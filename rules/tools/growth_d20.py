#!/usr/bin/env python3
"""What growth's forms and cards are worth (GROWTH=2), measured on the model. Everything runs under SET=play GROWTH=2.

    python3 tools/growth_d20.py rate <n> <parties> name:KEY=value;KEY=value ...    whole runs, one line a row: the clear
                                    rate, its noise, minutes of a full run, how it was lost
    python3 tools/growth_d20.py forms <n> <parties> [cls=Mage] [spell=Fireball]    whole runs with each form forced, beside
                                    the plain spell: clear rate, how often it is cast a run, how often it does its thing
    python3 tools/growth_d20.py cards <n> <parties> [cls=Mage] [card=Twin Flame]   the same for each card at each step
    python3 tools/growth_d20.py fights <n> <parties> [cls=] [spell=]               the same by single fights (quicker, and
                                    coarser): health kept and rounds, at five stages, on the same seeds for every row

A party is a name of the model's or heroes joined by + (Tank+Warrior+Ranger+Healer). PROCS=2 uses both cores (1 if left
out). Noise: a clear rate near 65% on n runs is off by about 48 / sqrt(n) points, one standard error; the difference of two
rows by 1.4 times that. A difference under twice its noise says nothing."""
import copy
import math
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

G = M.G
BASE_D, BASE_K, BASE_NUM, SKBASE = copy.deepcopy(M.D), copy.deepcopy(M.K), dict(M.NUM), copy.deepcopy(M.SK)


def apply(over):
    """The model's numbers as they stand in the file, then the set that plays, growth, and this row's own."""
    M.D.clear()
    M.D.update(copy.deepcopy(BASE_D))
    M.K.clear()
    M.K.update(copy.deepcopy(BASE_K))
    M.NUM.clear()
    M.NUM.update(BASE_NUM)
    for name, skl in SKBASE.items():
        M.SK[name].clear()
        M.SK[name].update(copy.deepcopy(skl))
    M.setting("SET", "play")
    M.setting("GROWTH", "2")
    for k, v in over:
        M.setting(k, v)
    M._CH.clear()
    G.forget()


def play(job):
    """n runs of a party under a row's changes: what the tables need, summed."""
    name, over, n, kind, seed = job
    apply(over)
    M.written_party(kind)
    rng, stages = M.Rng(seed), M.plan()
    out = dict(name=name, kind=kind, n=n, full=0, act1=0, act2=0, mins=0.0, lost={"normal": 0, "mini": 0, "boss": 0}, g={},
               fights=0, rounds=0)
    for _ in range(n):
        seen = []
        r = M.run(kind, rng, 2, seen)
        out["full"] += r["cleared"] == 27
        out["act1"] += r["cleared"] >= 9
        out["act2"] += r["cleared"] >= 18
        out["mins"] += r["mins"] if r["cleared"] == 27 else 0.0
        for s in r["lost_at"]:
            out["lost"][stages[s - 1]["kind"]] += 1
        out["fights"] += len(seen)
        for f in seen:
            out["rounds"] += f[2]["rounds"]
            for k, v in f[2].get("g", {}).items():
                out["g"][k] = out["g"].get(k, 0) + v
    return out


def se(p, n):
    return 100.0 * math.sqrt(max(1e-9, p * (1.0 - p)) / n)


def pool_of(procs, jobs, fn):
    if procs <= 1:
        for j in jobs:
            yield fn(j)
        return
    with mp.Pool(procs) as pool:
        for x in pool.imap(fn, jobs):
            yield x


def cmd_rate(n, kinds, rows, procs):
    jobs = [(name, over, n, kind, 77) for name, over in rows for kind in kinds]
    print("%-28s %-30s %6s %5s  %5s %5s  %5s  %s" % ("row", "party", "full", "+-", "act1", "act2", "min", "lost at"))
    for o in pool_of(procs, jobs, play):
        p = o["full"] / float(o["n"])
        tot = max(1, sum(o["lost"].values()))
        print("%-28s %-30s %6.1f %5.1f  %5.1f %5.1f  %5.0f  normal %2.0f%% mini %2.0f%% boss %2.0f%%, %.1f rounds a fight" % (
            o["name"], o["kind"], 100 * p, se(p, o["n"]), 100.0 * o["act1"] / o["n"], 100.0 * o["act2"] / o["n"],
            o["mins"] / max(1, o["full"]), 100.0 * o["lost"]["normal"] / tot, 100.0 * o["lost"]["mini"] / tot,
            100.0 * o["lost"]["boss"] / tot, o["rounds"] / float(max(1, o["fights"]))), flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("PROCS=")]
    procs = next((int(a[6:]) for a in sys.argv[1:] if a.startswith("PROCS=")), 1)
    cmd, n, kinds = args[0], int(args[1]), args[2].split(",")
    if cmd == "rate":
        rows = []
        for a in args[3:]:
            name, _, rest = a.partition(":")
            rows.append((name, [tuple(kv.split("=", 1)) for kv in filter(None, rest.split(";"))]))
        cmd_rate(n, kinds, rows or [("as it stands", [])], procs)
