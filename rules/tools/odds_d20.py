"""The d20's odds, worked out a second time by another hand.

The model counts the odds of a roll face by face (rules_d20.chances), and the simulated player and every table lean
on that count. This tool works the same odds out with the icepool library (exact, by its own dice algebra) and with
the reading rule written out again here from the design doc's words, not taken from the model. If the two ever
differ, one of them reads the die wrongly.

    python3 tools/odds_d20.py           check every roll the rules can ask for, and each again as a Skald's Verse
                                        answers it (S3, again_chances), and as one answers a miss alone (S4);
                                        exit 1 on any difference
    python3 tools/odds_d20.py table     the chance to hit, by the face needed, for each way a roll is made
    python3 tools/odds_d20.py events    (E2) only the events' checks (also run by the first form, after the rolls)

Needs icepool (pip install icepool; MIT). It is a tool for the workspace and for the checks that run on a push;
the game and check_d20.py do not need it.
"""
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import icepool                                                                          # noqa: E402
import rules_d20 as M                                                                   # noqa: E402

CRIT, HIT, GRAZE, MISS = "crit", "hit", "graze", "miss"
D20 = icepool.d(20)
D4 = icepool.d(4)


def kept_die(mode):
    """The die as it lies: one d20, the higher of two, or the lower of two."""
    if mode == 0:
        return D20
    return D20.highest(2) if mode > 0 else D20.lowest(2)


def small_die(small):
    """The small dice on a roll, in the model's code: 0 none, 1 a d4 on, -1 a d4 off, 2 one of each, 3 two on,
    4 two on and one off."""
    zero = icepool.Die([0])
    return {0: zero, 1: D4, -1: -D4, 2: D4 - D4, 3: D4 + D4, 4: D4 + D4 - D4}[small]


def read(kept, face, need, spell, frm, graze):
    """The design doc's words. A natural 20 is a crit whatever it needed. A natural 1 misses, but a spell never
    misses outright. The face with its small dice meets the number: a hit, and a crit when the die as it lies shows
    the crit face or more. Short by the graze's width or less: a graze. A spell that falls short grazes."""
    if kept == 20:
        return CRIT
    if kept == 1 and not spell:
        return MISS
    if face >= need:
        return CRIT if kept >= frm else HIT
    if spell or need - face <= graze:
        return GRAZE
    return MISS


def exact(need, rneed, mode, small, spell, frm):
    """The eight odds the model keeps, as fractions."""
    graze, stand = M.D["GRAZE"], M.D["STAND"]

    def one(kept, s):
        deg = read(kept, kept + s, need, spell, frm, graze)
        rider = deg in (CRIT, HIT) and rneed is not None and (deg == CRIT or kept + s >= rneed)
        return deg, rider, kept >= stand, kept == 20

    die = icepool.map(one, kept_die(mode), small_die(small))
    den = die.denominator()
    n = {CRIT: 0, HIT: 0, GRAZE: 0, MISS: 0}
    rider = high_hit = high_graze = top = 0
    for (deg, rid, high, twenty), q in die.items():
        n[deg] += q
        rider += q * rid
        high_hit += q * (high and deg == HIT)
        high_graze += q * (high and deg == GRAZE)
        top += q * twenty
    return tuple(Fraction(x, den) for x in (n[CRIT], n[HIT], n[GRAZE], n[MISS], rider, high_hit, high_graze, top))


def exact_again(need, rneed, mode, small, spell, frm, misses_only=False):
    """(S3) The same eight odds for a roll a Skald's Verse answers (REFRAIN 2), from the doc's words: a party member's
    roll that misses or grazes is rolled again, one more d20; the better of the die that stood and the new one stands;
    the small dice stay as drawn; the roll is read once more. (S4) misses_only: "a Verse answers a miss first": a Verse
    held while her pool is not full answers a roll that misses, and a graze stands."""
    graze, stand = M.D["GRAZE"], M.D["STAND"]
    answered = (MISS,) if misses_only else (MISS, GRAZE)

    def one(kept, s, new):
        if read(kept, kept + s, need, spell, frm, graze) in answered:
            kept = max(kept, new)
        deg = read(kept, kept + s, need, spell, frm, graze)
        rider = deg in (CRIT, HIT) and rneed is not None and (deg == CRIT or kept + s >= rneed)
        return deg, rider, kept >= stand, kept == 20

    die = icepool.map(one, kept_die(mode), small_die(small), D20)
    den = die.denominator()
    n = {CRIT: 0, HIT: 0, GRAZE: 0, MISS: 0}
    rider = high_hit = high_graze = top = 0
    for (deg, rid, high, twenty), q in die.items():
        n[deg] += q
        rider += q * rid
        high_hit += q * (high and deg == HIT)
        high_graze += q * (high and deg == GRAZE)
        top += q * twenty
    return tuple(Fraction(x, den) for x in (n[CRIT], n[HIT], n[GRAZE], n[MISS], rider, high_hit, high_graze, top))


def check():
    """Every roll the rules can ask for: needs from far below the die to far above it, each way of rolling, each
    set of small dice, blades and spells, each crit face Luck can earn, with and without a rider."""
    bad = seen = 0
    for spell in (False, True):
        for frm in (17, 18, 19, 20):
            for mode in (-1, 0, 1):
                for small in (0, 1, -1, 2, 3, 4):
                    for need in range(-3, 31):
                        # an Omen is a spell whose rider is still read off the die against the Ward (the enemies
                        # lane's spec: Burst's Buffet "on the bare die meeting Ward"), so spells get riders too
                        for rneed in (None, need - 4, need, need + 3, need + 8):
                            for again in (None, M.GRAZE, M.MISS):     # (S3) and with a Verse answering it; (S4) a miss alone
                                if again is None:
                                    want = exact(need, rneed, mode, small, spell, frm)
                                    got = M.chances(need, rneed, mode, small, spell, frm)
                                else:
                                    want = exact_again(need, rneed, mode, small, spell, frm, again == M.MISS)
                                    got = M.again_chances(need, rneed, mode, small, spell, frm, again)
                                seen += 1
                                if any(abs(float(w) - g) > 1e-12 for w, g in zip(want, got)):
                                    bad += 1
                                    if bad <= 10:
                                        print("DIFFERS need=%s rider=%s mode=%s small=%s spell=%s crit from %s%s" % (
                                            need, rneed, mode, small, spell, frm, "" if again is None else
                                            ", a Verse rolls it again" + (" (a miss alone)" if again == M.MISS else "")))
                                        print("   icepool:", [str(w) for w in want])
                                        print("   model:  ", ["%.6f" % g for g in got])
    print("%d rolls worked out twice (two in three of them answered by a Verse: a miss or a graze, or a miss alone), "
          "%d differ" % (seen, bad))
    return bad


def exact_check(need, two, helped, frm, flip, help_sides):
    """(E2) An event's check, from the run lane's spec and the prompt's words: the roller's d20, or two d20 keeping the
    higher when the roller fits; a helper adds a d4 to the roll; a hero with a flip turns one of its dice over (a face f
    becomes 21 - f) when that lifts a miss or a graze, choosing the die whose flip lifts it most (the first on a tie);
    the die is read as a blade's blow (no spell: a natural 1 misses). need is the DC less the bonus. The four odds, as
    fractions."""
    graze = M.D["GRAZE"]
    rank = {MISS: 0, GRAZE: 1, HIT: 2, CRIT: 3}

    def one(a, b, s):
        dice = (a, b) if two else (a,)
        k = max(dice)
        deg = read(k, k + s, need, False, frm, graze)
        if flip and deg in (MISS, GRAZE):
            best = deg
            for i in range(len(dice)):
                alt = list(dice)
                alt[i] = 21 - alt[i]
                d2 = read(max(alt), max(alt) + s, need, False, frm, graze)
                if rank[d2] > rank[best]:
                    best = d2
            deg = best
        return deg

    help_die = icepool.d(help_sides) if helped else icepool.Die([0])
    die = icepool.map(one, D20, D20, help_die)       # the second d20 is read only when the roller fits
    den = die.denominator()
    return tuple(Fraction(die.quantity(d), den) for d in (CRIT, HIT, GRAZE, MISS))


def exact_opposed(two, helped, frm, flip, help_sides):
    """(E2) An opposed roll: the other side's d20 + bonus is the number to meet, so the roller needs the face it shows."""
    parts = [exact_check(t, two, helped, frm, flip, help_sides) for t in range(1, 21)]
    return tuple(sum(p[i] for p in parts) / 20 for i in range(4))


def check_events():
    """(E2) Every event check the rules can ask for, against the model's check_chances and opposed_chances."""
    bad = seen = 0
    hs = int(M.D["HELP_DIE"])
    for frm in (17, 18, 19, 20):
        for two in (False, True):
            for helped in (False, True):
                for flip in (False, True):
                    cases = [("need %d" % need, exact_check(need, two, helped, frm, flip, hs),
                              M.check_chances(need, two, helped, frm, flip)) for need in range(-3, 31)]
                    cases.append(("opposed", exact_opposed(two, helped, frm, flip, hs), M.opposed_chances(two, helped, frm, flip)))
                    for what, want, got in cases:
                        seen += 1
                        if any(abs(float(w) - g) > 1e-12 for w, g in zip(want, got)):
                            bad += 1
                            if bad <= 10:
                                print("DIFFERS event check %s two=%s helped=%s flip=%s crit from %s" % (what, two, helped, flip, frm))
                                print("   icepool:", [str(w) for w in want])
                                print("   model:  ", ["%.6f" % g for g in got])
    print("%d event checks worked out twice (E2: the fit's two dice, the help die, a flip, opposed rolls), %d differ" % (seen, bad))
    return bad


def table():
    """The chance of a hit or better (a graze is not counted), a blade, crit face 20."""
    ways = (("one d20", 0, 0, 0), ("the higher of two", 1, 0, 0), ("the lower of two", -1, 0, 0),
            ("a d4 on", 0, 1, 0), ("a d4 off", 0, -1, 0),
            ("Staggered (lower, %d off)" % int(M.D["STAGGER_OFF"]), -1, 0, int(M.D["STAGGER_OFF"])))
    print("| The die must show | " + " | ".join(w[0] for w in ways) + " |")
    print("|---|" + "---|" * len(ways))
    for need in range(2, 21):
        row = []
        for _, mode, small, off in ways:
            c = exact(need + off, None, mode, small, False, 20)
            row.append("%.1f%%" % (100 * float(c[0] + c[1])))
        print("| %d | " % need + " | ".join(row) + " |")
    print()
    print("A graze (short by %d or less) is on top of these. A natural 20 always lands and a natural 1 never does,"
          % int(M.D["GRAZE"]))
    print("so no blade is surer than 95% on one die or less sure than 5%.")


if __name__ == "__main__":
    if sys.argv[1:] == ["table"]:
        table()
    elif sys.argv[1:] == ["events"]:
        sys.exit(1 if check_events() else 0)
    else:
        sys.exit(1 if check() + check_events() else 0)
