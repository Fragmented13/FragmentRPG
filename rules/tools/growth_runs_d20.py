#!/usr/bin/env python3
"""Growth's second version in whole runs (GROWTH=2 over the set the game plays), written down for the Java twin (GrowthRunTest):

  rules/results/d20/growth_runs.txt      a line a run: the party, its seed, how many lines its log has (run_log_set_d20.py's), the
                                         log's sha256 (its first 16 digits), and how it ended
  rules/results/d20/growth_journeys.txt  the same of whole journeys roll by roll (run_log_journey_d20.py rolls=1), the lines of forms and trophies
                                         taken put last: the game asks for a form after the pay, the model before it, and nothing is drawn between
  rules/results/d20/growth_offers.jsonl  offers of cards to heroes of any class, level, forms and cards (made by lot): the deal, two looks
                                         again, the wait for a knot after each, and the simulated player's pick
  rules/results/d20/growth_asked.jsonl   bands made by lot, asked hero by hero in any order (growth.Asked.first): every question after every answer,
                                         and how many draws it all took

  rules/results/d20/growth_on_foot.txt   whole journeys of a band that is asked so (run_log_journey_d20.py foot=1, with the first night's form), the lines of
                                         everything picked put last

  python3 rules/tools/growth_runs_d20.py            writes the five (about two minutes); a file's name after it: that one alone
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
ON_FOOT = (("coop", 12), ("Tank+Warrior+Ranger+Healer", 4), ("Ranger+Mage+Healer+Mage", 3), ("Ranger/Bear+Wolf+Owl", 2))
OFFERS, ASKED = 600, 100
TAKEN = re.compile(r"^  [A-Z][\w ]*(: .* becomes | wears | places a point: | takes a deep breath )")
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


def asked():
    """Bands asked one question at a time, whoever is put first: what is due comes in any order, somebody goes to and fro between them, cards are turned
    over. worn: a card is put on at once (no level-up to wait for)."""
    was = dict(M.D)
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    lot, out = random.Random(23), []
    try:
        for i in range(ASKED):
            band, lv, worn = lot.sample(list(G.LET_GO), 4), lot.randint(1, 12), lot.random() < 0.5
            party, state = [M.hero(c, lv) for c in band], {"grown": {}, "knotwait": {}}
            one = dict(band=band, lv=lv, worn=worn, seed=7000 + i, forms=[], cards=[], ops=[])
            for seat, u in enumerate(party):
                forms, cards = {}, {}
                for _ in range(lot.randint(0, 3)):
                    may = [n for n in [s["name"] for s in u.kit[1:]] + [u.sig["name"]] if n not in forms and G.OF_SPELL.get(n)]
                    if may:
                        s = lot.choice(may)
                        forms[s] = lot.choice(G.OF_SPELL[s])
                for _ in range(lot.randint(0, 5)):
                    c = lot.choice([x for x in G.OF_CLASS[u.name] if cards.get(x, 0) < (1 if "needs" in G.CARDS[x] else G.CARDS[x].get("cap", 3)) and all(
                        n in cards for n in G.CARDS[x].get("needs", ()))])
                    cards[c] = cards.get(c, 0) + 1
                state["grown"][seat] = g = {"forms": forms, "cards": cards, "trophy": None}
                one["forms"].append(dict(forms))
                one["cards"].append([[k, v] for k, v in cards.items()])
                G.grow(u, g)
            rng = M.Rng(7000 + i)
            a = G.Asked(party, state, rng)

            def did(*op):
                q = ["form", a.form[0], list(a.form[1])] if a.form else ["card", a.table[0], a.table[1], a.table[2]] if a.table else None
                one["ops"].append([list(op), q])
            due = [("big",)] * lot.randint(0, 2) + [("level", lv + k) for k in range(lot.randint(0 if lot.random() < 0.8 else 1, 3))]
            lot.shuffle(due)
            while due or a.asks() is not None:
                if due and (a.asks() is None or lot.random() < 0.3):
                    op = due.pop(0)
                    a.big() if op[0] == "big" else a.levels(op[1])
                elif lot.random() < 0.3:
                    op = ("first", lot.randrange(4))
                    a.first(op[1])
                elif a.form:
                    spell = lot.choice(list(a.form[1]))
                    op = ("become", spell, lot.choice(a.form[1][spell]))
                    a.become(*op[1:])
                elif lot.random() < 0.15:
                    op = ("again",)
                    a.again()
                else:
                    op = ("take", lot.randrange(len(a.table[2])))
                    a.take(op[1], worn)
                did(*op)
            one["draws"] = ((rng.s - (7000 + i)) * pow(0x9E3779B97F4A7C15, -1, 1 << 64)) % (1 << 64)      # (every draw moves the stream by the same step)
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
                       ("growth_offers.jsonl", offers), ("growth_asked.jsonl", asked),
                       ("growth_on_foot.txt", lambda: runs("run_log_journey_d20.py", ON_FOOT, *OLD, "RD.FIRST_FORM=1", "rolls=1", "foot=1", last="cards"))):
        if name not in sys.argv and any(a.endswith((".txt", ".jsonl")) for a in sys.argv):
            continue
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
