"""Which actions each unit takes, by kind of fight: python3 hist.py <n> KEY=value,..."""
import collections, sys
import pace, rules_v0 as R

n = int(sys.argv[1])
over = {}
for kv in filter(None, (sys.argv[2] if len(sys.argv) > 2 else "").split(",")):
    k, v = kv.split("=")
    over[k] = float(v)
pace.apply(over)
stages = R.plan()
for kind in ("coop", "solo"):
    for label, picks in pace.PICKS.items():
        hist = collections.defaultdict(collections.Counter)
        locked = collections.Counter()

        def choose(u, party, foes, state):
            o = pace._choose(u, party, foes, state)
            hist[u.name][o[2] if o[2] != "skill" else o[3]["name"]] += 1
            locked[u.name] += any(s["cost"] > u.mana for s in u.kit)
            return o
        R.choose_action = choose
        for s in picks:
            st = stages[s - 1]
            rng = R.Rng(1000 + s)
            for _ in range(n):
                party = R.make_party(kind, st["level"])
                for p in party:
                    p.sigc = 50 if st["kind"] == "boss" else 0
                R.fight(party, R.encounter(st, rng, R.HEROES_IN[kind]), rng, {"potions": 1})
        print("==", kind, label)
        for name, c in hist.items():
            tot = sum(c.values())
            print("  %-8s locked %3.0f%%  " % (name, 100.0 * locked[name] / tot) +
                  "  ".join("%s %.0f" % (a, 100.0 * k / tot) for a, k in c.most_common()))
