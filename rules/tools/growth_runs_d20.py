#!/usr/bin/env python3
"""Growth's second version in whole runs (GROWTH=2 over the set the game plays), written down for the Java twin (GrowthRunTest):

  rules/results/d20/growth_runs.txt      a line a run: the party, its seed, how many lines its log has (run_log_set_d20.py's), the
                                         log's sha256 (its first 16 digits), and how it ended
  rules/results/d20/growth_journeys.txt  the same of whole journeys roll by roll (run_log_journey_d20.py rolls=1), the lines of forms and trophies
                                         taken put last: the game asks for a form after the pay, the model before it, and nothing is drawn between
  rules/results/d20/growth_offers.jsonl  offers of cards to heroes of any class, level, forms and cards (made by lot): the deal, two looks
                                         again, the wait for a knot after each, and the simulated player's pick

  python3 rules/tools/growth_runs_d20.py            writes the three (about two minutes)
  python3 rules/tools/growth_runs_d20.py --check    are they what the model plays?

A run whose hash differs is read line by line: run_log_set_d20.py SET=play070 GROWTH=2 seeds=<n> parties=<party>, against "Sim runlog-set SET=play070 GROWTH=2"
(a journey: run_log_journey_d20.py SET=play070 GROWTH=2 rolls=1 ..., against "Sim journey log SET=play070 GROWTH=2 rolls=1")."""
import hashlib
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import rules_d20 as M                   # noqa: E402

G = M.G
RUNS = (("coop", 50), ("solo", 50), ("Tank+Warrior+Ranger+Healer", 10), ("Ranger/Bear+Wolf+Owl", 10), ("Healer/Bear+Wolf+Owl", 10),
        ("Tank/Bear+Wolf+Owl", 10), ("Warrior/Bear+Wolf+Owl", 10), ("Ranger+Mage+Healer+Mage", 10))       # (the last: nobody in front)
JOURNEYS = (("coop", 50), ("solo", 10), ("Tank+Warrior+Ranger+Healer", 10), ("Ranger/Bear+Wolf+Owl", 10))
OFFERS = 600
TAKEN = re.compile(r"^  [A-Z][\w ]*(: .* becomes | wears )")
CARDS = r"|  [A-Z][\w ]* at level \d+: .*, (takes .* \d|looks again)$"


OLD = ("SET=play070", "GROWTH=2")        # growth over what the game played before it, with today's enemies


def runs(tool="run_log_set_d20.py", of=RUNS, *keys, last=False):
    """keys: the set and what is laid over it, as the tool takes them. last: the lines of forms and trophies taken go to the end; "cards": those of
    the cards too (with FIRST_FORM the first mini-boss leaves cards: the game asks for them after the pay as well)."""
    late = re.compile(TAKEN.pattern + CARDS) if last == "cards" else TAKEN
    out = []
    for kind, n in of:
        log = subprocess.run([sys.executable, os.path.join(HERE, tool), "parties=" + kind,
                              "seeds=" + ",".join(str(i) for i in range(1, n + 1))] + list(keys), stdout=subprocess.PIPE, text=True, check=True).stdout
        one = []
        for line in log.splitlines():
            one.append(line)
            if line.startswith("run %s: " % kind):
                seed = int(re.search(r"seed (\d+)", one[0]).group(1))
                if last:
                    one = [x for x in one if not late.match(x)] + [x for x in one if late.match(x)]
                out.append("%s %d %d %s %s" % (kind, seed, len(one), hashlib.sha256("\n".join(one).encode()).hexdigest()[:16],
                                               line.split(": ", 1)[1]))
                one = []
        assert not one, one[0]
    return "\n".join(out) + "\n"


def offers():
    was = dict(M.D)
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    lot, out = random.Random(22), []
    try:
        for i in range(OFFERS):
            cls = lot.choice(list(G.LET_GO))
            lv = 2 * lot.randint(1, 7)
            u = M.hero(cls, lv - 1)
            forms = {}
            for _ in range(lot.randint(0, 5)):
                may = [n for n in G.carried(cls, lv - 1, None, forms)[1:] + [u.sig["name"]] if n not in forms and G.OF_SPELL.get(n)]
                if may:
                    s = lot.choice(may)
                    forms[s] = lot.choice(G.OF_SPELL[s])
            ids, cards = [c for c in G.OF_CLASS[cls]], {}
            for _ in range(lot.randint(0, 9)):
                c = lot.choice([x for x in ids if cards.get(x, 0) < (1 if "needs" in G.CARDS[x] else G.CARDS[x].get("cap", 3)) and all(
                    n in cards for n in G.CARDS[x].get("needs", ()))])
                cards[c] = cards.get(c, 0) + 1
            g = {"forms": forms, "cards": cards, "trophy": None}
            wait = lot.randint(0, 4)
            state = {"grown": {0: g}, "knotwait": {0: wait}}
            one = dict(cls=cls, lv=lv, forms=dict(forms), cards=[[k, v] for k, v in cards.items()], wait=wait, seed=1000 + i)
            G.grow(u, g)
            rng, slots, deals = M.Rng(1000 + i), [], []
            for _ in range(3):
                slots = G.deal(u, 0, lv, state, rng, slots)
                deals.append([slots, state["knotwait"][0]])
                if not slots:
                    break
            one["deals"] = deals
            if slots:
                one["takes"] = G.take(u, 0, lv, slots, state, rng)
            out.append(json.dumps(one, ensure_ascii=False, separators=(",", ":")))
    finally:
        M.D.clear()
        M.D.update(was)
        M._CH.clear()
        G.forget()
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    bad = 0
    for name, make in (("growth_runs.txt", lambda: runs("run_log_set_d20.py", RUNS, *OLD)), ("growth_journeys.txt", lambda: runs("run_log_journey_d20.py", JOURNEYS, *OLD, "rolls=1", last=True)),
                       ("growth_offers.jsonl", offers)):
        path, text = os.path.join(HERE, "..", "results", "d20", name), make()
        if "--check" in sys.argv:
            same = os.path.exists(path) and open(path, encoding="utf-8").read() == text
            print("%s: %s" % (name, "as the model plays it" if same else "NOT what the model plays: run this without --check"))
            bad += not same
        else:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            print("%s: %d lines" % (name, text.count("\n")))
    sys.exit(bad > 0)
