"""Subclasses (Angel, Dec 13, late; a proposal): a style unlocked by its deed is picked as a run starts, in place of its
class (START), and gives something up (TRADES=1, TRADE). No style is taken during a run (STYLES=0).

    python3 tools/subclasses_d20.py [n=1000]        (from rules/; about 15 minutes at 1,000 on two cores)
    python3 tools/subclasses_d20.py second [n]      second drafts for those far from the plain class (about 6 minutes)
    python3 tools/subclasses_d20.py upgrades [n]    each subclass with its price beside the spell upgrades, at the
                                                    proposal's numbers (about 8 minutes)

Rows, each n runs of a party from one Rng(77), two fails allowed: the plain classes; then each subclass from stage 1,
the rest of the party plain, first as it is (its rule alone) and then with its trade. Four heroes for every
subclass; the Mage with three allies for the Mage's two.
"""
import copy
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

BASE_D, BASE_K, BASE_TRADE = copy.deepcopy(M.D), copy.deepcopy(M.K), copy.deepcopy(M.TRADE)


def setup(keys):
    """The model's numbers put back whole, then the row's: a worker plays several rows one after another."""
    M.D.clear()
    M.D.update(copy.deepcopy(BASE_D))
    M.K.clear()
    M.K.update(copy.deepcopy(BASE_K))
    M.TRADE.clear()
    M.TRADE.update(copy.deepcopy(BASE_TRADE))
    M._CH.clear()
    for k, v in keys.items():
        if k.startswith("TRADE."):          # a second draft of what a subclass gives up: TRADE.<style> = its entry
            M.TRADE[k.split(".", 1)[1]] = v
        else:
            M.setting(k, v)


def one(job):
    name, kind, keys, n = job
    setup(keys)
    rng, won = M.Rng(77), 0
    for _ in range(n):
        won += M.run(kind, rng, 2)["cleared"] == 27
    return name, kind, 100.0 * won / n


SECOND = [   # second drafts, for the subclasses whose first draft is far from the plain class
    ("Fire Mage, gives up Earth Armor", "Mage", 1, {"TRADE.fire": {"lose": "Earth Armor"}}),
    ("Fire Mage, 11 to 15, gives up Earth Armor", "Mage", 1, {"TRADE.fire": {"lose": "Earth Armor"}, "FIRE_FROM": "11"}),
    ("Crusader, no Payback, his cover +1", "Warrior", 2, {"CRUSADE_COVER": "1"}),
    ("Crusader, gives up Onrush", "Warrior", 2, {"TRADE.crusader": {"power": None}}),
    ("Warden, gives up Grit", "Tank", 1, {"TRADE.warden": {"power": None}}),
    ("Warden, 2 Armour less", "Tank", 1, {"TRADE.warden": {"mods": [{"key": "armour", "add": -2}]}}),
]


# the proposal's numbers with spell upgrades (Dec 13, late): no style during a run, the upgrades on, enemies x 1.04 and
# the step for each hero after the first 25%
UPGRADED = {"UPGRADES": "1", "NORMAL.dmg": "1.86", "MINIBOSS.dmg": "1.86", "BOSS.dmg": "2.13", "COOP_DMG": "0.25"}


def rows():
    if "upgrades" in sys.argv:          # each subclass with its price, beside the spell upgrades, the rest plain
        out = [("the plain classes, upgraded", dict({"STYLES": "0"}, **UPGRADED), ("coop", "solo"))]
        for cls, pair in M.STYLE_OF.items():
            for i, st in enumerate(pair):
                kinds = ("coop", "solo") if cls == "Mage" else ("coop",)
                keys = dict({"STYLES": "0", "TRADES": "1", "START.%s" % cls: str(i + 1)}, **UPGRADED)
                out.append(("%s, with its price" % M.STYLE_NAME[st], keys, kinds))
        return out
    if "second" in sys.argv:
        out = [("the plain classes", {"STYLES": "0"}, ("coop", "solo"))]
        for name, cls, i, keys in SECOND:
            kinds = ("coop", "solo") if cls == "Mage" else ("coop",)
            out.append((name, dict({"STYLES": "0", "TRADES": "1", "START.%s" % cls: str(i)}, **keys), kinds))
        return out
    out = [("the plain classes", {"STYLES": "0"}, ("coop", "solo"))]
    for cls, pair in M.STYLE_OF.items():
        for i, st in enumerate(pair):
            kinds = ("coop", "solo") if cls == "Mage" else ("coop",)
            start = {"STYLES": "0", "START.%s" % cls: str(i + 1)}
            out.append(("%s from stage 1" % M.STYLE_NAME[st], start, kinds))
            out.append(("%s, with its trade" % M.STYLE_NAME[st], dict(start, TRADES="1"), kinds))
    return out


if __name__ == "__main__":
    n = int(next((a for a in sys.argv[1:] if a.isdigit()), 1000))
    jobs = [(name, kind, keys, n) for name, keys, kinds in rows() for kind in kinds]
    with mp.Pool(2) as pool:
        got = {(name, kind): pct for name, kind, pct in pool.imap(one, jobs)}
    plain = {k: got[(rows()[0][0], k)] for k in ("coop", "solo")}
    print("%d runs a row, two fails allowed; the rest of the party plain; against the plain classes" % n)
    for name, keys, kinds in rows():
        cells = []
        for kind in ("coop", "solo"):
            if kind in kinds:
                pct = got[(name, kind)]
                cells.append("%-5s %5.1f (%+5.1f)" % (kind, pct, pct - plain[kind]))
            else:
                cells.append(" " * 19)
        print("%-34s | %s | %s" % (name, cells[0], cells[1]))
