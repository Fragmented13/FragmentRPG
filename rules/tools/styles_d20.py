"""Styles, the draft's step 5's first slice (proposed Dec 13, behind STYLES and START, which are off), on whole runs.

    python3 tools/styles_d20.py [n=1000]        (from rules/; about 8 minutes at 1,000 on two cores)
    python3 tools/styles_d20.py fires [n=1000]  how often each style's rule fires in a fight, each style worn from
                                                the start (about 5 minutes at 1,000)

Rows, each n runs of a party from one Rng(77), two fails allowed, as tools/grid_d20.py plays them:
  today                     the rules as taken (no styles)
  styles                    STYLES=1: from stage STYLE_FROM a hero changes into the first style of its class whose
                            deed it has done, once a run (the simulated player takes the first style offered)
  styles, the chant         and the witch's chant from act 2 (AURA=1), the enemies' act-2 gain the draft pairs
                            with the heroes' act-2 tools
  <style> from the start    START: one hero in that style from stage 1, as a later run that unlocked it would
  second drafts             for the styles the first drafts left short (a key of D, or LETS_GO.<class>: the skill
                            that class lets go in place of LETS_GO's, for a Juggernaut who keeps his Taunt)
Then, from the styles row: in how many runs each deed was done, at which stage it first was (the median), and in how
many runs the style was taken (a run that loses a fight goes back to its checkpoint, so it may take one twice: once
is counted).
"""
import copy
import multiprocessing as mp
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

BASE_D, BASE_K, BASE_LETS_GO = copy.deepcopy(M.D), copy.deepcopy(M.K), dict(M.LETS_GO)


def setup(keys):
    """The model's numbers put back whole, then the row's: a worker plays several rows one after another."""
    M.D.clear()
    M.D.update(copy.deepcopy(BASE_D))
    M.K.clear()
    M.K.update(copy.deepcopy(BASE_K))
    M.LETS_GO.clear()
    M.LETS_GO.update(BASE_LETS_GO)
    M._CH.clear()
    for k, v in keys.items():
        if k.startswith("LETS_GO."):
            M.LETS_GO[k.split(".", 1)[1]] = (v,)
        else:
            M.setting(k, v)


def one(job):
    name, kind, keys, n = job
    setup(keys)
    rng, won, at, taken = M.Rng(77), 0, {}, {}
    for _ in range(n):
        r = M.run(kind, rng, 2)
        won += r["cleared"] == 27
        for d, st in r["tally"]["deed_at"].items():
            at.setdefault(d, []).append(st)
        for st, c in r["tally"]["styles"].items():
            taken[st] = taken.get(st, 0) + (c > 0)
    return name, kind, 100.0 * won / n, at, taken


FIRES = ("frozen", "chill", "burn", "spread", "smite", "dawn", "fate", "placed", "jug")


def fires(job):
    """Each style worn from the start: per fight, how often its rule fired (res["st"]) and the Tank's Step Ins."""
    name, kind, keys, n = job
    setup(keys)
    rng, fights, sums = M.Rng(77), 0, dict.fromkeys(FIRES + ("step",), 0)
    for _ in range(n):
        seen = []
        M.run(kind, rng, 2, seen=seen)
        for st, before, res, after, drunk, door, got in seen:
            fights += 1
            for k in FIRES:
                sums[k] += res["st"].get(k, 0)
            sums["step"] += res["re"]["step"]
    return name, kind, fights, sums


def rows():
    out = [("today", {}, ("coop", "solo")),
           ("styles", {"STYLES": "1"}, ("coop", "solo")),
           ("styles, the chant", {"STYLES": "1", "AURA": "1"}, ("coop", "solo"))]
    for cls, two in M.STYLE_OF.items():
        for i, st in enumerate(two):
            out.append(("%s from the start" % M.STYLE_NAME[st], {"START.%s" % cls: str(i + 1)},
                        ("coop", "solo") if cls == "Mage" else ("coop",)))
    # second drafts, for the styles the first ones left short
    out.append(("Berserker, two dice on him when hurt", {"START.Warrior": "1", "BERSERK_BOTH": "0.5"}, ("coop",)))
    out.append(("Berserker, never two on him", {"START.Warrior": "1", "BERSERK_BOTH": "0"}, ("coop",)))
    out.append(("Ice Mage, 13 to 15 chill", {"START.Mage": "2", "ICE_FROM": "13", "ICE_TO": "15"}, ("coop", "solo")))
    out.append(("Fire Mage, 11 to 15 burn", {"START.Mage": "1", "FIRE_FROM": "11"}, ("coop", "solo")))
    out.append(("Juggernaut, keeps his Taunt", {"START.Tank": "2", "LETS_GO.Tank": "Slam"}, ("coop",)))
    out.append(("Juggernaut, a quarter more a blow", {"START.Tank": "2", "JUG_DMG": "0.25"}, ("coop",)))
    out.append(("Juggernaut, an Armour a blow", {"START.Tank": "2", "JUG_ARMOUR": "1"}, ("coop",)))
    return out


def fires_main(n):
    jobs = [(name, kind, keys, n) for name, keys, kinds in rows() if name == "today" or "from the start" in name
            for kind in kinds]
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        got = {(name, kind): (fights, sums) for name, kind, fights, sums in pool.imap_unordered(fires, jobs)}
    print("%d runs a row, two fails allowed; each count is per fight met (lost fights included)" % n)
    print("  frozen  an enemy's action lost to the Ice Mage's Chill      chill   a chill from her die's set faces")
    print("  burn    a burn from the Fire Mage's set faces               spread  her fire passed on by a kill")
    print("  smite   the Crusader's smite                                fate    a die the Seer placed on her own roll")
    print("  dawn    a Smite on the two dice a mend owed the Dawn Priest jug     a d4 on the Juggernaut's roll")
    print("  placed  a die the Seer placed on an enemy's shown attack    step    a Step In by the Tank")
    print("%-28s %-5s %6s " % ("", "", "fights") + " ".join("%7s" % k for k in FIRES + ("step",)))
    for name, keys, kinds in rows():
        for kind in kinds:
            if (name, kind) not in got:
                continue
            fights, sums = got[(name, kind)]
            print("%-28s %-5s %6d " % (name, kind, fights) + " ".join(
                "%7.3f" % (sums[k] / float(fights)) for k in FIRES + ("step",)))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "fires":
        fires_main(int(sys.argv[2]) if len(sys.argv) > 2 else 1000)
        sys.exit(0)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    only = sys.argv[2].split("=", 1)[1] if len(sys.argv) > 2 and sys.argv[2].startswith("only=") else None
    jobs = [(name, kind, keys, n) for name, keys, kinds in rows() for kind in kinds if not only or only in name]
    got = {}
    with mp.Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        for name, kind, share, at, taken in pool.imap_unordered(one, jobs):
            got[(name, kind)] = (share, at, taken)
    print("%d runs a row, two fails allowed; the share of runs cleared" % n)
    print("%-28s %6s %6s" % ("", "coop", "solo"))
    for name, keys, kinds in rows():
        if (name, "coop") not in got:
            continue
        c = got[(name, "coop")][0]
        so = got.get((name, "solo"))
        print("%-28s %6.1f %6s" % (name, c, "%.1f" % so[0] if so else ""))
    for kind in ("coop", "solo"):
        if ("styles", kind) not in got:
            continue
        share, at, taken = got[("styles", kind)]
        print("\n%s, the styles row: each deed, the runs it was done in (of %d) and the stage it first was (median), "
              "and the runs that took the style" % (kind, n))
        for cls, two in M.STYLE_OF.items():
            if kind == "solo" and cls != "Mage":
                continue
            for st in two:
                stages = at.get(st, [])
                print("  %-12s done in %4d   stage %5s   taken in %4d" % (
                    M.STYLE_NAME[st], len(stages), "%.0f" % statistics.median(stages) if stages else "-", taken.get(st, 0)))
