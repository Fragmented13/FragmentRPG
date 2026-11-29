"""Is the gap between a party with a healer and one without a matter of knowledge and skill?
   Two side tests on rules v0.2; the model file is not changed.
   1. Knowledge: other parties of four heroes without a healer, built from the same test kits.
   2. Skill: a player who slips. On a slip the member only Strikes a random enemy in place of its best move."""
import random, sys, multiprocessing as mp
import rules_v0 as R

EXTRA = {
    "two tanks": ("Tank", "Tank", "Mage", "Warrior"),
    "two mages": ("Tank", "Mage", "Mage", "Warrior"),
    "two tanks, two mages": ("Tank", "Tank", "Mage", "Mage"),
    "tank, three mages": ("Tank", "Mage", "Mage", "Mage"),
}
for name, heroes in EXTRA.items():
    R.PARTIES[name] = (heroes, ())
    R.HEROES_IN[name] = len(heroes)
_c = R.choose_action
SLIP, rnd = [0.0], random.Random(5)


def choose(u, party, foes, state):
    o = _c(u, party, foes, state)
    if SLIP[0] and rnd.random() < SLIP[0]:
        return (0.0, 0, "skill", R.SK["Strike"], rnd.choice([f for f in foes if f.hp > 0]))
    return o


R.choose_action = choose


BASE = {k: R.K[k]["dmg"] for k in ("NORMAL", "MINIBOSS", "BOSS")}


def one(job):
    kind, slip, n = job[:3]
    f = job[3] if len(job) > 3 else 1.0
    for k, v in BASE.items():
        R.K[k]["dmg"] = v * f           # every enemy's damage scaled alike
    SLIP[0] = slip
    rnd.seed(5)
    rng, acts = R.Rng(77), [0, 0, 0]
    for _ in range(n):
        r = R.run(kind, rng, 2)
        for a in range(3):
            acts[a] += r["cleared"] >= 9 * (a + 1)
    return kind, slip, [round(100.0 * a / n, 1) for a in acts], f


if __name__ == "__main__":
    n = int(sys.argv[1])
    if len(sys.argv) > 2:               # python3 skill.py 500 0.88 0.92: enemy damage scaled, for players who slip
        jobs = [(k, s, n, float(f)) for f in sys.argv[2:] for s in (0.0, 0.1, 0.2) for k in ("coop", "coop-nh", "solo")]
    else:
        jobs = [(k, 0.0, n) for k in ["coop", "coop-nh"] + list(EXTRA)]
        jobs += [(k, s, n) for s in (0.1, 0.2, 0.3) for k in ("coop", "coop-nh", "solo", "solo-nh")]
        jobs += [("solo", 0.0, n), ("solo-nh", 0.0, n)]
    with mp.Pool(2) as pool:
        for kind, slip, acts, f in pool.imap(one, jobs):
            print("damage x%.2f  %-22s slips %3.0f%%   act 1 %5.1f  act 2 %5.1f  full run %5.1f" % (f, kind, 100 * slip, *acts), flush=True)
