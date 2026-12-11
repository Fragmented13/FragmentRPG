"""Makes the tables of results/d20 again, two jobs at a time: each file is what rules_d20.py prints for one command
(the parties run side by side and are joined in order), and parts.txt is tools/grid_d20.py's rows.
   python3 tools/tables_d20.py [a file's name ...]      (from rules/; no name: all of them, about 14 minutes)"""
import os, subprocess, sys, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "results", "d20")

# file: the calls whose output it is, in order (a later call's header line is dropped where the first has one)
TABLES = {
    "runs.txt": [["runs", "1000", "coop"], ["runs", "1000", "solo"]],
    "runs_nh.txt": [["runs", "1000", "coop-nh"], ["runs", "1000", "solo-nh"]],
    "met.txt": [["met", "1000", "coop"], ["met", "1000", "solo"]],
    "fights.txt": [["fights", "1000", "coop"], ["fights", "1000", "solo"]],
    "tiers_coop.txt": [["tiers", "500", "coop"]],
    "tiers_solo.txt": [["tiers", "500", "solo"]],
    "trace_001.txt": [["trace", "1"]],
}
HEADED = ("fights.txt",)
# parts.txt: one change to the tuned model a row, 500 runs of each party
PARTS = [
    ("tuned", ""),
    ("no class powers", "POWERS=0"),
    ("no Grit", "GRIT=0"),
    ("no Onrush", "ONRUSH=0"),
    ("no Draw Deep", "DRAW=0"),
    ("no Daybreak", "DAYBREAK=0"),
    ("one use a camp", "POWER_USES=1"),
    ("three uses a camp", "POWER_USES=3"),
    ("no tricks", "TRICKS=0"),
    ("no wild swings", "WILD=0"),
    ("no pack", "PACK=0"),
    ("no pack for the party's Wolf", "ALLY_PACK=0"),
    ("no Pounce", "POUNCE=0"),
    ("Zombies fall", "STAND=0"),
    ("no numbing Rend", "NUMB=0"),
    ("a witch chants from act 2", "AURA=1"),
    ("the Chieftain swings wild", "CHIEF_WILD=1"),
    ("a Stagger takes the action", "STAGGER_SOFT=0"),
    ("a Stagger with nothing off", "STAGGER_OFF=0"),
    ("Guard: the lower die alone", "GUARD_CUT=1.0"),
    ("Speed from Agility", "SPEED_FIXED=0"),
    ("no flips", "FLIP_PER_LUCK=0"),
]
GRID_HEAD = ("set                        | party    full (act1 act2), share of lost fights at a boss, minutes of a full run; "
             "in a full run: camps, breathers, went on, food found, fights a level behind")


def call(job):
    kind, what = job
    if kind == "cmd":
        return subprocess.run([sys.executable, "rules_d20.py"] + what, cwd=HERE, capture_output=True, text=True).stdout
    import grid_d20
    name, rest = what
    over = dict(kv.split("=") for kv in filter(None, rest.split(",")))
    return grid_d20.one((name, over, 500, ["coop", "solo"], 2)) + "\n"


if __name__ == "__main__":
    want = sys.argv[1:] or list(TABLES) + ["parts.txt"]
    jobs, where = [], []
    for name in want:
        if name == "parts.txt":
            for i, row in enumerate(PARTS):
                jobs.append(("grid", row))
                where.append((name, i))
        else:
            for i, args in enumerate(TABLES[name]):
                jobs.append(("cmd", args))
                where.append((name, i))
    # the long ones first, so that the two workers end together
    order = sorted(range(len(jobs)), key=lambda i: -{"tiers": 9, "runs": 4, "grid": 2}.get(
        jobs[i][1][0] if jobs[i][0] == "cmd" else "grid", 1))
    done = {}
    with mp.Pool(2) as pool:
        for i, text in zip(order, pool.imap(call, [jobs[i] for i in order])):
            done[i] = text
            name, part = where[i]
            print("done: %s part %d" % (name, part), flush=True)
    for name in want:
        parts = [done[i] for i in range(len(jobs)) if where[i][0] == name]
        if name in HEADED:
            parts = parts[:1] + [p.split("\n", 1)[1] for p in parts[1:]]
        if name == "parts.txt":
            parts = [GRID_HEAD + "\n"] + parts
        open(os.path.join(OUT, name), "w").write("".join(parts))
        print("wrote", name)
