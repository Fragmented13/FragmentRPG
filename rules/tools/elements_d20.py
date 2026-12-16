"""The elements (Dec 16, prompt E): clear rates and what the reactions do in whole runs. Rows of n runs of each party
from one Rng(77), two fails allowed, each row's keys on top of the base keys given; for each: the clear rate, the share
of fights with at least one reaction, each reaction's share of all of them, enemy turns lost to Topple, and the share
of the party's rolls (one a target) on a weakness and into a resist.

    python3 tools/elements_d20.py <n> [party ...] [KEY=value ...]     from rules/ (the keys are the base of every row)"""
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

ROWS = [("base", []), ("ELEMENTS=1 (tags, weak and resist, Dazzle)", [("ELEMENTS", "1")]),
        ("ELEMENTS=1 REACT=1", [("ELEMENTS", "1"), ("REACT", "1")])]


def one(job):
    name, kind, n, keys = job
    for k, v in keys:
        M.setting(k, v)
    rng, seen, won = M.Rng(77), [], 0
    for _ in range(n):
        won += M.run(kind, rng, 2, seen)["cleared"] == 27
    fights = [f[2] for f in seen]
    rx = {}
    for r in fights:
        for k, v in r.get("rx", {}).items():
            rx[k] = rx.get(k, 0) + v
    st = lambda key: sum(r["st"].get(key, 0) for r in fights)
    return name, kind, dict(clear=100.0 * won / n, fights=len(fights), with_rx=sum(1 for r in fights if r.get("rx")),
                            rx=rx, toppled=st("toppled"), ea=sum(r["ea"] for r in fights), rolls=st("rolls"),
                            weak=st("weak"), resisted=st("resisted"), dazzle=st("dazzle"))


if __name__ == "__main__":
    args = sys.argv[1:]
    n = int(next((a for a in args if a.isdigit()), 500))
    kinds = [a for a in args if a in M.PARTIES] or ["coop", "solo"]
    base = [tuple(a.split("=", 1)) for a in args if "=" in a]
    jobs = [(name, kind, n, base + keys) for name, keys in ROWS for kind in kinds]
    with mp.Pool(2) as pool:
        got = {(name, kind): out for name, kind, out in pool.imap(one, jobs)}
    print("%d runs a party, two fails allowed; base keys: %s" % (n, " ".join("%s=%s" % kv for kv in base) or "none"))
    for name, keys in ROWS:
        for kind in kinds:
            g = got[(name, kind)]
            tot = float(sum(g["rx"].values())) or 1.0
            print("%-44s %-5s cleared %5.1f%% | fights with a reaction %5.1f%% | %s | enemy turns lost to Topple %.1f%% | "
                  "party rolls on a weakness %.1f%%, into a resist %.1f%% | Dazzles a fight %.2f" % (
                      name, kind, g["clear"], 100.0 * g["with_rx"] / max(1, g["fights"]),
                      ", ".join("%s %.0f%%" % (r, 100.0 * g["rx"].get(r, 0) / tot) for r, _, _ in M.REACTIONS),
                      100.0 * g["toppled"] / max(1, g["ea"] + g["toppled"]), 100.0 * g["weak"] / max(1, g["rolls"]),
                      100.0 * g["resisted"] / max(1, g["rolls"]), g["dazzle"] / float(max(1, g["fights"]))))
