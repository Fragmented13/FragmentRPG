#!/usr/bin/env python3
"""How hard the enemies hit and how long a fight lasts, on whole runs of the set the game plays: by land and class, what one full hit takes of a hero's full health (a hit
that is no graze and no crit, on a hero who does not guard), of a plain blow and of a told one.

  python3 rules/tools/hits_d20.py [runs=60] [coop solo Tank+Warrior ...] [moves] [KEY=value ...]        (ROAD=2 GROWTH=2 FOES=2 RD.FOE1=0.4 ...)

moves: each move besides, the hardest first. A number is the middle of all such blows, the one behind it the 95th of 100. "In one round": the fights in
which a hero fell within one round of having 90 of 100 or more of its health. "The same again": how many of an enemy's blows at one hero go at the
one its last went at (AIM_SPREAD=1 lets it only where nobody else can be reached, or a Taunt or a trick says so)."""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M  # noqa: E402

CLASSES = ("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald")
HIGH = 0.9


class Fight:
    """What is written down of one fight: the blows, and how fast heroes fell."""

    def __init__(self, party):
        self.party, self.blows, self.aims, self.quick, self.fell = party, [], [], 0, Counter()
        self.t, self.high, self.up, self.last = 0.0, {}, {id(p): p.hp > 0 for p in party}, {}

    def look(self):
        for p in self.party:
            if p.hp >= HIGH * p.max_hp:
                self.high[id(p)] = self.t
            now = p.hp > 0
            if self.up[id(p)] and not now:
                self.fell[p.name] += 1
                self.quick += self.t - self.high.get(id(p), -9.0) <= 1.0
            self.up[id(p)] = now


class Watch:
    """Stands between the rules and their fights: nothing is changed, no die is drawn."""

    def __init__(self):
        self.fights, self.now = [], None
        self.fight, self.attack, self.upkeep = M.fight, M.attack, M.upkeep

    def __enter__(self):
        M.fight, M.attack, M.upkeep = self._fight, self._attack, self._upkeep
        return self

    def __exit__(self, *a):
        M.fight, M.attack, M.upkeep = self.fight, self.attack, self.upkeep

    def _fight(self, party, *a, **k):
        self.now = Fight(party)
        self.fights.append(self.now)
        try:
            return self.fight(party, *a, **k)
        finally:
            self.now.look()
            self.now = None

    def _upkeep(self, u, log):
        f = self.now
        if f is not None:
            f.look()
            f.t += 1.0 / max(1, sum(x.hp > 0 for x in u.team) + sum(x.hp > 0 for x in u.opp))
        self.upkeep(u, log)
        if f is not None:
            f.look()

    def _attack(self, att, targets, skl, *a, **k):
        f = self.now
        if f is not None and att.side == 1:
            f.look()
            for t in targets:
                if t.side == 0 and t.name in CLASSES:
                    was = t.guard, t.cover_t
                    t.guard, t.cover_t = False, 0
                    f.blows.append((att.name, skl["name"], bool(skl["omen"]), t.name, M.damage(att, t, skl) / float(t.max_hp)))
                    t.guard, t.cover_t = was
            if skl["target"] == "one" and targets and targets[0].side == 0:
                t = targets[0]
                others = [p for p in f.party if p.hp > 0 and p is not t]
                f.aims.append((att.name, M.reach(att, skl) != "melee", t.name, bool(others) and f.last.get(id(att)) is t))
                f.last[id(att)] = t
        out = self.attack(att, targets, skl, *a, **k)
        if f is not None:
            f.look()
        return out


def ends_in(fights):
    """The land of each lost fight, for the runs' ends."""
    return Counter(st["act"] for st, r, _ in fights if not r["win"])


def at(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] if v else 0.0


def measure(kind, runs, seed=4000):
    """(the runs' ends, [(stage, result, Fight), ...]) of so many whole runs."""
    seen, ends = [], []
    with Watch() as w:
        for i in range(runs):
            ends.append(M.run(kind, M.Rng(seed + i), 2, seen))
    assert len(seen) == len(w.fights), "a fight that no run counts: %d, %d" % (len(seen), len(w.fights))
    return ends, [(s[0], s[2], f) for s, f in zip(seen, w.fights)]


def show(kind, runs, ends, fights, moves=False):
    out = []
    lost = sum(not r["win"] for _, r, _ in fights)
    out.append("%s, %d runs: %.1f%% cleared, %.2f fights lost a run" % (kind, runs, 100.0 * sum(r["cleared"] == 27 for r in ends) / runs, lost / float(runs)))
    names = [c for c in CLASSES if any(b[3] == c for _, _, f in fights for b in f.blows)]
    for land in (1, 2, 3):
        here = [x for x in fights if x[0]["act"] == land]
        if not here:
            continue
        out.append("  land %d   %d fights" % (land, len(here)))
        for told, word in ((False, "a plain blow takes"), (True, "a told blow takes")):
            row = []
            for c in names:
                v = [b[4] for _, _, f in here for b in f.blows if b[3] == c and b[2] == told]
                row.append("%s %2.0f%% (%2.0f)" % (c, 100 * at(v, 0.5), 100 * at(v, 0.95)) if len(v) > 4 else "%s -" % c)
            most = max([b[4] for _, _, f in here for b in f.blows if b[2] == told] or [0.0])
            out.append("    %-20s %s   the most %.0f%%" % (word, "  ".join(row), 100 * most))
        row = []
        for k, word in (("normal", "day"), ("mini", "mini-boss"), ("boss", "boss")):
            v = [x for x in here if x[0]["kind"] == k]
            if v:
                m = float(len(v))
                row.append("%s %.1f rounds, %.2f down, %.0f%% won" % (word, sum(r["rounds"] for _, r, _ in v) / m, sum(sum(f.fell.values()) for _, _, f in v) / m,
                                                                         100 * sum(r["win"] for _, r, _ in v) / m))
        out.append("    a fight              " + ";  ".join(row))
        aims = [a for _, _, f in here for a in f.aims]
        far = Counter(a[2] for a in aims if a[1])
        n = float(max(1, sum(far.values())))
        out.append("    from full to down    in one round: %.1f%% of fights;   the same again: %.0f%% of blows at one hero;   from range at %s" % (
            100.0 * sum(f.quick > 0 for _, _, f in here) / len(here), 100.0 * sum(a[3] for a in aims) / max(1, len(aims)),
            ", ".join("%s %.0f%%" % (c, 100 * far[c] / n) for c in names if far[c])))
        if moves:
            by = defaultdict(lambda: defaultdict(list))
            for _, _, f in here:
                for e, m, told, c, x in f.blows:
                    by[(e, m, told)][c].append(x)
            for (e, m, told), v in sorted(by.items(), key=lambda x: -max(at(y, 0.5) for y in x[1].values())):
                out.append("      %-20s %-16s %-5s %s" % (e, m, "told" if told else "", "  ".join("%s %2.0f%%" % (c, 100 * at(v[c], 0.5)) for c in names if v.get(c))))
    return "\n".join(out)


def main():
    runs, kinds, moves = 60, [], False
    M.lay_set(sys.argv[1:])
    M.setting("ROAD", "2")
    for a in sys.argv[1:]:
        if a.isdigit():
            runs = int(a)
        elif a == "moves":
            moves = True
        elif "=" in a and not a.startswith("SET="):
            M.setting(*a.split("=", 1))
    for a in sys.argv[1:]:              # parties last: a class behind a key needs its key first
        if not a.isdigit() and a != "moves" and "=" not in a:
            kinds.append(M.written_party(a))
    for kind in kinds or ["coop"]:
        M.written_party(kind)
        ends, fights = measure(kind, runs)
        print(show(kind, runs, ends, fights, moves), flush=True)


if __name__ == "__main__":
    main()
