"""Cards that paint (Dec 16, prompt C1): what the pool does in whole runs. For each party, n runs from one Rng(77) with
two fails allowed and the keys given: for each card how often it was offered (offers that showed it) and taken (runs
that ended holding it), the clear rate of runs that took it against those that did not; knots and evolutions a run;
offers with a card of no use to its hero ("dead": must be 0) and offers with nothing to show (a potion).

    python3 tools/cards_d20.py <n> [party ...] [KEY=value ...]      from rules/; CARDS=1 is set if not given
    (parties run side by side on two cores; 300 runs of coop and solo take a few minutes)
    python3 tools/cards_d20.py 300 Ranger/Bear+Wolf+Owl Tank+Warrior+Ranger+Healer SET=play070 RANGER=1
    (a party written out, as rules_d20.py takes it; registered after the keys, so RANGER=1 lets the Ranger in)

Each party's line also gives the mean minutes of a cleared run (the model's own estimate, rules_v0's minutes)."""
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M


def one(job):
    kind, n, keys = job
    for k, v in keys:
        M.setting(k, v)
    M.written_party(kind)
    rng = M.Rng(77)
    runs = []
    for _ in range(n):
        r = M.run(kind, rng, 2)
        st = r["state"]
        dead = 0
        offered = {}
        for seat, cls, lv, ids, dead_ in st.get("offers", []):
            dead += dead_
            for i in ids:
                offered[i] = offered.get(i, 0) + 1
        runs.append(dict(win=r["cleared"] == 27, mins=r["mins"], offered=offered,
                         held={i for got in st["cards"].values() for i, rk in got.items() if rk},
                         knots=sum(1 for got in st["cards"].values() for i in got if M.CARDS[i]["kind"] == "knot"),
                         evos=sum(len(v) for v in st["evos"].values()), dead=dead,
                         evo_ids=[e for v in st["evos"].values() for e in v],
                         offers=len(st.get("offers", [])), empty=sum(1 for o in st.get("offers", []) if not o[3])))
    return kind, runs


if __name__ == "__main__":
    args = sys.argv[1:]
    n = int(next((a for a in args if a.isdigit()), 300))
    kinds = [a for a in args if "=" not in a and (a in M.PARTIES or "/" in a or "+" in a)] or ["coop", "solo"]
    keys = [tuple(a.split("=", 1)) for a in args if "=" in a]
    if not any(k == "CARDS" for k, v in keys):
        keys.insert(0, ("CARDS", "1"))
    with mp.Pool(2) as pool:
        got = dict(pool.imap(one, [(k, n, keys) for k in kinds]))
    for k, v in keys:
        M.setting(k, v)
    for kind in kinds:
        M.written_party(kind)
    print("%d runs a party, two fails allowed; keys: %s" % (n, " ".join("%s=%s" % kv for kv in keys)))
    for kind in kinds:
        runs = got[kind]
        won = sum(r["win"] for r in runs)
        offers = sum(r["offers"] for r in runs)
        print("%s: cleared %.1f%%, a cleared run %.1f min; knots a run %.2f, evolutions a run %.2f; offers %d, dead offers %d, "
              "empty (a potion) %d" % (
                  kind, 100.0 * won / n, sum(r["mins"] for r in runs if r["win"]) / max(1, won),
                  sum(r["knots"] for r in runs) / float(n), sum(r["evos"] for r in runs) / float(n),
                  offers, sum(r["dead"] for r in runs), sum(r["empty"] for r in runs)))
        heroes = set(M.PARTIES[kind][0])
        print("  evolutions a run: " + ", ".join("%s %.2f" % (e["id"], sum(r["evo_ids"].count(e["id"]) for r in runs) / float(n))
                                                 for e in M.CARD_DATA["evolutions"] if e["cls"] in heroes))
        print("  %-14s %-8s %-5s %8s %6s %10s %10s" % ("card", "class", "kind", "offered", "taken", "clear with", "without"))
        for c in M.CARD_DATA["cards"]:
            if c["cls"] not in heroes:
                continue
            took = [r for r in runs if c["id"] in r["held"]]
            not_ = [r for r in runs if c["id"] not in r["held"]]
            print("  %-14s %-8s %-5s %8d %6d %9.1f%% %9.1f%%" % (
                c["id"], c["cls"], c["kind"], sum(r["offered"].get(c["id"], 0) for r in runs), len(took),
                100.0 * sum(r["win"] for r in took) / max(1, len(took)), 100.0 * sum(r["win"] for r in not_) / max(1, len(not_))))
