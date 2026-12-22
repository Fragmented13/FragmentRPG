#!/usr/bin/env python3
"""The journey's tables (ROAD=2), read off run logs in words: clear rate, health at each stop, what each kind of fight costs,
which ways of a fork are taken and at what worth, how a place ends, who does what at night. The log comes from either twin:

    python3 rules/tools/run_log_journey_d20.py seeds=1-200 | python3 rules/tools/journey_d20.py
    mvn -o -q exec:java -Dexec.args="journey stream 2000" | python3 rules/tools/journey_d20.py          (about 100 times faster)

A line that begins with "run" and holds a comma opens a journey; "run <party>: won|lost, ..." closes it. Minutes are the model's
estimate (rules_v0.minutes, RD.T_...)."""
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M

HEAD = re.compile(r"^land (\d) day (\d) stop (\d), level (\d+): (.*?) \| (.*?) \| gold (\d+)")
END = re.compile(r"^run (.*): (won|lost), (\d+) stops, lost at (\S+), minutes (\S+)$")
FIGHT = re.compile(r"^  (\w+) -> (won|lost) in (\d+) rounds, turns (\d+) and (\d+), repeats (\d+), flips (\d+), downs (\d+) \| (.*)$")
TASK = re.compile(r"^  (\w+): (sleep|cook|train|sharpen|scout|watch|talk)(?: with (\w+))?")
KINDS = ("fight", "elite", "place", "event", "trader", "shrine")
BANDS = ((.999, "whole"), (.8, "80% and up"), (.6, "60 to 80%"), (.4, "40 to 60%"), (0, "under 40%"))


def health(s):
    return {n: int(a) / int(b) for n, a, b in re.findall(r"([A-Za-z][\w ]*?) (\d+)/(\d+)", s)}


def share(s):
    hp = [(int(a), int(b)) for a, b in re.findall(r"(\d+)/(\d+)", s)]
    return sum(a for a, _ in hp) / sum(b for _, b in hp)


class Tables:
    def __init__(self):
        self.runs = self.won = 0
        self.mins, self.lost = [], Counter()
        self.stop, self.fights = defaultdict(list), defaultdict(list)
        self.offered, self.taken, self.worth, self.taken_by_land = Counter(), Counter(), defaultdict(list), Counter()
        self.forks = self.notfirst = self.nights = 0
        self.paid, self.paid_taken, self.weights = Counter(), Counter(), defaultdict(list)
        self.place, self.acts, self.hurt, self.slept = Counter(), Counter(), Counter(), Counter()
        self.buys, self.answers, self.gold = Counter(), Counter(), []
        self.time = Counter()

    def read(self, lines):
        what, before, ways, here = None, 1.0, [], None
        for x in lines:
            x = x.rstrip("\n")
            m = HEAD.match(x)
            if m:
                land, day, no, _, rest, hp, gold = m.groups()
                here = (int(land), int(day), int(no))
                self.time["walking"] += M.D["RD"]["T_WALK"]
                what, before = rest.split(":")[0].split(" ")[0], share(hp)
                name = rest.split(" ")[1] if what == "place" else None
                self.stop[(int(land), int(day), int(no))].append(before)
                w = re.search(r"weight ([\d.]+)", rest)
                if w:
                    self.weights[what].append(float(w.group(1)))
                self.stay(what)
                if what == "place":
                    what = name
                purse = int(gold)
                continue
            m = FIGHT.match(x)
            if m:
                how, end, rounds, turns, theirs, again, flips, downs, hp = m.groups()
                self.time["fights: " + ("in a place" if what in ("camp", "seam", "ruin") else what)] += M.minutes(dict(pa=int(turns), ea=int(theirs), rep=int(again)))
                self.fights[(what, how)].append((end == "won", int(rounds), before - share(hp), int(downs), int(flips), before))
                if what in ("camp", "seam", "ruin"):
                    self.place[(what, "struck" if how == "ambush" else "woken")] += 1
                before = share(hp)
                continue
            if x.startswith("  fork"):
                ways = [w.strip() for w in x.split(": ", 1)[1].split(" | ")]
                kinds = [w.split(" ")[0].rstrip(":") for w in ways]
                continue
            if x.startswith("    worth"):
                for k, v in zip(kinds, x.split()[1:]):
                    self.worth[k].append(float(v))
                continue
            if x.startswith("  takes way"):
                i = int(re.search(r"way (\d)", x).group(1)) - 1
                self.forks += 1
                self.notfirst += i != 0
                for j, k in enumerate(kinds):
                    self.offered[k] += 1
                    pay = re.match(r"fight \((\w+)\)", ways[j])
                    if pay:
                        self.paid[pay.group(1)] += 1
                        self.paid_taken[pay.group(1)] += i == j
                self.taken[kinds[i]] += 1
                self.time["walking"] += M.D["RD"]["T_WALK"]
                self.time["forks"] += M.D["RD"]["T_FORK"]
                self.stay(kinds[i])
                what = ways[i].split(" ")[1] if kinds[i] == "place" else kinds[i]
                w = re.search(r"weight ([\d.]+)", x)
                if w:
                    self.weights[what].append(float(w.group(1)))
                self.taken_by_land[(here[1], kinds[i])] += 1
                continue
            if x == "  leaves" and what in ("camp", "seam", "ruin"):
                self.place[(what, "left")] += 1
                continue
            if x.startswith("night before"):
                self.nights += 1
                self.time["nights"] += M.D["RD"]["T_NIGHT"]
                tired = health(x.split(" | ")[1])
                continue
            m = TASK.match(x)
            if m:
                who, task, other = m.groups()
                for h in filter(None, (who, other)):
                    self.acts[task] += 1
                    band = next(name for low, name in BANDS if tired[h] >= low)
                    self.hurt[band] += 1
                    self.slept[band] += task == "sleep"
                continue
            m = re.match(r"^  buys an? (\w+)", x)
            if m:
                self.buys[m.group(1) if m.group(1) != "new" else "redraw"] += 1
                continue
            m = re.match(r"^  (\w+): (\w+), .*: (crit|hit|graze|miss) ->", x)
            if m:
                self.answers[m.group(3)] += 1
                continue
            m = END.match(x)
            if m:
                self.runs += 1
                self.won += m.group(2) == "won"
                if m.group(2) == "won":
                    self.mins.append(float(m.group(5)))
                    self.gold.append(purse)
                for s in m.group(4).split(","):
                    if s != "-":
                        self.lost[(int(s) - 1) // 9 + 1, {5: "mini", 9: "boss"}.get((int(s) - 1) % 9 + 1, "fight")] += 1

    def stay(self, what):
        t = {"place": "T_PLACE", "event": "T_EVENT", "trader": "T_CART", "shrine": "T_SHRINE"}.get(what)
        if t:
            self.time["places" if what == "place" else "events" if what == "event" else "carts and shrines"] += M.D["RD"][t]

    def out(self):
        n, mean = max(1, self.runs), lambda v: sum(v) / max(1, len(v))
        print("%d journeys: %.1f%% cleared (one row's noise %.1f points); a full one %.1f minutes, %d gold left" % (
            self.runs, 100 * self.won / n, 100 * (self.won / n * (1 - self.won / n) / n) ** .5, mean(self.mins), mean(self.gold)))
        print("losses a journey, by land: " + "; ".join("%d: fight %.2f mini %.2f boss %.2f" % (
            (a,) + tuple(self.lost[(a, k)] / n for k in ("fight", "mini", "boss"))) for a in (1, 2, 3)))
        print("\nthe band's health on the way to each stop (share of the whole)")
        stops = sorted({(d, s) for _, d, s in self.stop})
        print("  day.stop  " + " ".join("%5s" % ("%d.%d" % ds) for ds in stops))
        for a in (1, 2, 3):
            print("  land %d    " % a + " ".join("%5.2f" % mean(self.stop[(a,) + ds]) for ds in stops))
        print("\nfights       met        a journey   won  rounds  health lost  downs  flips   (health at its start)")
        for k in ("fight", "elite", "mini", "boss", "camp", "seam", "ruin"):
            for how in ("seen", "ambush", "caught"):
                v = self.fights.get((k, how))
                if v:
                    print("  %-10s %-8s %8.2f %8.1f%% %6.1f %10.2f %8.2f %6.2f   %.2f" % (k, how, len(v) / n, 100 * mean([x[0] for x in v]), mean([x[1] for x in v]),
                                                                              mean([x[2] for x in v]), mean([x[3] for x in v]), mean([x[4] for x in v]), mean([x[5] for x in v])))
        print("  weight of a pack, mean: " + ", ".join("%s %.2f" % (k, mean(v)) for k, v in self.weights.items()))
        tot = sum(self.time.values())
        print("minutes a journey, by the model's estimate (without levels and evolutions): " + ", ".join("%s %.1f" % (k, v / n) for k, v in self.time.most_common()))
        print("  a third not fighting is the aim: fights are %.0f%% of it, and there are %.1f of them" % (
            100 * sum(v for k, v in self.time.items() if k.startswith("fights")) / max(1, tot), sum(len(v) for v in self.fights.values()) / n))
        print("\nforks: %.1f a journey, the first way not taken %.0f%%" % (self.forks / n, 100 * self.notfirst / max(1, self.forks)))
        print("  way       offered  taken when offered   of all ways taken   worth to the player: mean, a tenth under, a tenth over   day 1, 2, 3")
        for k in KINDS:
            v = sorted(self.worth[k]) or [0]
            print("  %-8s %7.2f %14.0f%% %18.0f%% %18.2f %12.2f %12.2f %23s" % (k, self.offered[k] / n, 100 * self.taken[k] / max(1, self.offered[k]), 100 * self.taken[k] / max(1, self.forks),
                                                                  mean(v), v[len(v) // 10], v[-1 - len(v) // 10], " ".join("%.2f" % (self.taken_by_land[(d, k)] / n) for d in (1, 2, 3))))
        print("  a fight's pay, taken when offered: " + ", ".join("%s %.0f%%" % (k, 100 * self.paid_taken[k] / max(1, v)) for k, v in sorted(self.paid.items())))
        print("\nplaces      a journey    left   struck first   woken")
        for p in ("camp", "seam", "ruin"):
            c = [self.place[(p, e)] for e in ("left", "struck", "woken")]
            print("  %-8s %8.2f " % (p, sum(c) / n) + " ".join("%10.0f%%" % (100 * x / max(1, sum(c))) for x in c))
        acts = sum(self.acts.values())
        print("\nnights: %.1f a journey; what a hero does with one, of all acts" % (self.nights / n))
        print("  " + "  ".join("%s %.1f%%" % (t, 100 * self.acts[t] / max(1, acts)) for t in ("sleep", "cook", "train", "sharpen", "scout", "watch", "talk")))
        print("  a hero sleeps, by its health at the fire: " + ", ".join("%s %.0f%% (of %.0f%%)" % (b, 100 * self.slept[b] / max(1, self.hurt[b]), 100 * self.hurt[b] / max(1, acts)) for _, b in BANDS))
        print("bought a journey: " + ", ".join("%s %.1f" % (k, v / n) for k, v in self.buys.most_common()))
        print("event checks: " + ", ".join("%s %.0f%%" % (k, 100 * self.answers[k] / max(1, sum(self.answers.values()))) for k in ("crit", "hit", "graze", "miss")))


if __name__ == "__main__":
    t = Tables()
    if len(sys.argv) > 1:
        for f in sys.argv[1:]:
            with open(f, encoding="utf-8") as h:
                t.read(h)
    else:
        t.read(sys.stdin)
    t.out()
