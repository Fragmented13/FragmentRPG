#!/usr/bin/env python3
"""Checks of the journey (ROAD=2; rules/road_d20.py): its content, its run logs on file, and growth's second version on it (GROWTH=2: the card
at every even level, the look again, the form after a mini-boss and a boss, trophies, the training post, a lesson, what a lost fight takes
back), then whole journeys of five parties that must end by themselves.

    python3 rules/tools/check_road_d20.py [journeys a party=6]

Where each hand on a place, each task of a night and each way to meet a pack is checked on loaded dice: the Java's JourneyTest, which is
held to this model line for line."""
import copy
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import rules_d20 as M                   # noqa: E402
import road_d20 as R                    # noqa: E402

G = M.G
ok = [0, 0]


def check(what, have, want):
    good = have == want
    ok[0 if good else 1] += 1
    if not good:
        print("  FAIL %s: %r, not %r" % (what, have, want))


class Dice(M.Rng):
    """Units laid out first, then a generator's; it counts what is drawn, and may refuse to draw."""
    def __init__(self, *units, seed=1):
        super().__init__(seed)
        self.laid, self.drawn = list(units), 0

    def unit(self):
        self.drawn += 1
        return self.laid.pop(0) if self.laid else super().unit()


class Hand:
    """A player whose word on a look again is given: how many times it says yes. All else as the simulated player."""
    def __init__(self, yes=0):
        self.yes, self.asked = yes, []

    def looks_again(self, j, seat, slots):
        self.asked.append((seat, tuple(slots)))
        self.yes -= 1
        return self.yes >= 0

    def __getattr__(self, name):
        return getattr(R, name)


def journey(kind="coop", rng=None, hand=None):
    return R.Journey(kind, rng or Dice(), player=hand)


def broken(change):
    book = copy.deepcopy(R.BOOK)
    change(book)
    return " ".join(R.road_errors(book))


# ================================================================================= the content, and what is on file

def content():
    check("the road's book can be played", R.road_errors(R.BOOK), [])
    check("the road's events can be played", R.event_errors(M.EVENT_DATA["road"]), [])
    for what, change in (
            ("creature 'Dragon'", lambda b: b["places"][0]["foes"].append("Dragon")),
            ("line is longer", lambda b: b["places"][0].update(line="x" * 126)),
            ("stops: a land ends at its boss", lambda b: b["stops"].append(dict(b["stops"][0], day=4))),
            ("pays", lambda b: b["pays"].pop()),
            ("word 'treasure'", lambda b: b["places"][1]["things"][0]["holds"].append({"do": "treasure"})),
            ("place stones: fields", lambda b: b["places"][3].update(slip="a wrong note"))):
        check("the checker finds " + what, what in broken(change), True)
    for name, args in (("run_log_journey.txt", ["seeds=1-50"]), ("run_log_journey_rolls.txt", ["seeds=1,2", "rolls=1"])):
        out = subprocess.run([sys.executable, os.path.join(HERE, "run_log_journey_d20.py"), "SET=play070"] + args, capture_output=True, text=True).stdout
        with open(os.path.join(HERE, "..", "traces", "d20", name), encoding="utf-8") as f:
            check("%s is what the model writes (python3 rules/tools/run_log_journey_d20.py SET=play070 %s)" % (name, " ".join(args)), out == f.read(), True)


# ================================================================================= the places of Dec 22 (RD.PLACES=2)

def places():
    """The Singing Stones and the Lantern Fox, by hand: who is dealt when, one thing after another, what a slip does, whose the den's find is."""
    def dealt(key, visits=5):
        M.D["RD"]["PLACES"] = key
        j, out = journey(rng=Dice(seed=4)), []
        for _ in range(visits):
            out.append(j._which_place())
            j.r["places"].append(out[-1])
        return out
    check("PLACES=1 deals the three of 0.7.0", sorted(set(dealt(1, 40))), ["camp", "ruin", "seam"])
    five = dealt(2, 10)
    check("PLACES=2 deals five, each once before any comes again", (sorted(five[:5]), sorted(five[5:])), (["camp", "fox", "ruin", "seam", "stones"],) * 2)

    def inside(pid):
        j = journey(rng=Dice(seed=9))
        j.at = 2                                # land 1, day 1's last stop
        j._enter(pid)
        j._fight = lambda a, met, struck=None: met_.append((met, [f.name for f in a["foes"]], [w["do"] for w in a["spoils"]]))
        met_ = []
        return j, met_

    def refuses(f):
        try:
            f()
        except ValueError:
            return True
        return False

    j, met = inside("stones")
    check("the stones: nobody to strike first", j.strikes(), False)
    check("... and no tune before the one before it", refuses(lambda: j.touch("four", 0)), True)
    gold = j.r["gold"]
    j.touch("three", 0)
    check("the first tune sung back pays its gold", j.r["gold"] - gold, 8)
    hp = [p.hp for p in j.party]
    check("one wrong note wakes nobody and costs nothing", (j.slip(0), j.place["meter"], met, [p.hp for p in j.party]), (False, 1, [], hp))
    j.touch("four", 0)
    check("the second wakes the dead, who act first; what was not sung stays silent", (j.slip(0), met[0][0], set(met[0][1]) <= {"Zombie", "Skeleton Archer"}, met[0][2]), (True, "caught", True, ["gold"]))

    j, met = inside("fox")
    check("the fox: nobody to strike first", j.strikes(), False)
    for tid in ("root", "log", "bush"):
        j.touch(tid, 0)
    j.touch("den", 0)
    check("who goes into the den rolls for order with wolves, and what lies there is the winner's", met, [("seen", ["Wolf"] * 3, ["gold", "find"])])
    j, met = inside("fox")
    j.touch("root", 0)
    check("who falls behind has lost it: no fight", (j.slip(0), met, j.step), (True, [], "PLACE"))
    check("... nothing more is shown, and what was shown stays his", (refuses(lambda: j.touch("log", 0)), j.r["gold"]), (True, 8))
    j.leave()
    check("... and he may walk on", j.step != "PLACE", True)

    # the simulated player's plan, worked by hand
    M.D["RD"]["PLACES"] = 2
    j = journey(rng=Dice(seed=9))
    p = R.Plan(j, "stones")
    six = 0.35 * p.caught + 0.65 * p.gains[3]
    check("the last tune with one wrong note behind it", abs(p.on_ways(3, 1)[2] - six) < 1e-12, True)
    check("... and with none", abs(p.on_ways(3, 0)[2] - (0.35 * max(0.0, six) + 0.65 * p.gains[3])) < 1e-12, True)
    p = R.Plan(j, "fox")
    check("a leg of the fox's: lost, it is worth nothing more", abs(p.on_ways(3, 0)[2] - 0.8 * (p.seen + p.gains[3])) < 1e-12, True)
    M.D["RD"]["PLACES"] = 1


# ================================================================================= growth on the road

def offers():
    """A card at an even level: dealt, turned over, taken, hero by hero."""
    hand = Hand(0)
    j = journey(hand=hand)
    check("a land has one look again", (j.r["looks"], j.looks()), (1, 1))
    j._offers(2)
    check("level 2: each hero is offered three and takes one", ([s for s, _ in hand.asked], [len(x) for _, x in hand.asked], [sum(j.held(s).values()) for s in range(4)]),
          ([0, 1, 2, 3], [3] * 4, [1] * 4))
    j._offers(3)
    check("no card at an odd level: nothing was asked again", len(hand.asked), 4 if j.level == 2 else 8)

    hand = Hand(9)                              # always yes: the land's look goes to the first hero's offer, and nobody else is asked
    j = journey(hand=hand)
    j._offers(2)
    first = hand.asked[0][1]
    check("one look a land: the first hero's offer, asked once", (len(hand.asked), j.looks()), (1, 0))
    held = list(j.held(0))[0]
    check("three others came: the card taken is none of the first three", held in first, False)

    hand = Hand(9)
    j = journey(hand=hand)
    j.r["redraws"] = 2
    j._offers(2)
    shown = [set(x) for _, x in hand.asked]
    check("a torn page turns an offer over once more, after the land's own look", (len(shown), j.r["looks"], j.r["redraws"]), (3, 0, 0))
    check("the three that were on the table are not dealt again", [len(shown[0] & shown[1]), len(shown[1] & shown[2])], [0, 0])

    hand = Hand(1)
    j = journey(hand=hand)
    j.r["redraws"] = 1
    j._offers(2)
    check("the land's own look goes before a torn page", (j.r["looks"], j.r["redraws"]), (0, 1))

    # few cards left: every other card comes first, then what was on the table; the offer is never empty
    j = journey(hand=Hand(0))
    u = j.party[2]
    names = G.carried(u.name, 2, u.style, {})
    use = [c for c in G.OF_CLASS["Mage"] if "needs" not in G.CARDS[c] and G.of_use(u, G.CARDS[c], names)]
    j.state["grown"][2] = {"forms": {}, "cards": {c: 3 for c in use[:-4]}, "trophy": None}
    j._worn(2)
    slots = G.deal(u, 2, 2, j.state, Dice())
    again = G.deal(u, 2, 2, j.state, Dice(seed=2), slots)
    check("four cards left: the look again shows the fourth, and two of the three", (len(slots), len(again), len(set(again) - set(slots))), (3, 3, 1))

    # a knot: the wait counts offers, so a look again does not make it grow; a knot that was on the table does not come again
    knot = next(c for c in G.OF_CLASS["Mage"] if "needs" in G.CARDS[c])
    for unit, comes in ((0.0, True), (0.999, False)):
        j = journey(hand=Hand(0))
        j.state["grown"][2] = {"forms": {}, "cards": {c: 1 for c in G.CARDS[knot]["needs"]}, "trophy": None}
        j.state["knotwait"][2] = 0
        u = j.party[2]
        slots = G.deal(u, 2, 4, j.state, Dice(0.99, unit))
        check("a knot %s at its first chance" % ("comes" if comes else "waits"), (knot in slots, j.state["knotwait"][2]), (comes, 0 if comes else 1))
        again = G.deal(u, 2, 4, j.state, Dice(0.99, 0.0 if comes else 0.999), slots)       # 0.0: it would come, were it not on the table
        check("... and after a look again", (knot in again, j.state["knotwait"][2]), (False, 0 if comes else 1))


def forms():
    """A form after a mini-boss and a boss, a trophy, and what stays with a hero."""
    j = R.play(journey("coop", Dice(seed=3)))
    while not j.won:
        j = R.play(journey("coop", Dice(seed=j.rng.drawn)))
    n = [len(j.state["grown"][s]["forms"]) for s in range(4)]
    check("a won journey: a form after each mini-boss and boss but the last, five a hero", n, [5] * 4)
    check("... and seven cards or more", all(sum(j.held(s).values()) >= 7 for s in range(4)), True)

    j = journey()
    j.at = 5                                    # land 1's mini-boss
    a = dict(kind="mini", pay=None, find=None, foes=[M.foe("Wolf", j.stage(), 1)])
    a["foes"][0].hp = a["foes"][0].max_hp = 1
    j.party[1].grown["trophy"] = "Wolf"         # as his Execute left it in this fight
    j._fight(a, "seen")
    check("a mini-boss beaten: a form each", [len(j.state["grown"].get(s, {}).get("forms", {})) for s in range(4)], [1] * 4)
    check("a trophy is worn from the next fight on, and kept", (j.state["grown"][1]["trophy"], j.party[1].grown["trophy"]), ("Wolf", "Wolf"))
    check("the forms are in hand", all(any(s.get("form") or s.get("shown") or s["name"] in j.state["grown"][i]["forms"] for s in p.kit + [p.sig]) for i, p in enumerate(j.party)), True)

    j = journey()                               # after the last boss nobody is asked: the run is won
    j.at = R.LANDS * len(R.LAND) - 1
    a = dict(kind="boss", pay=None, find=None, foes=[M.foe("Wolf", j.stage(), 1)])
    a["foes"][0].hp = a["foes"][0].max_hp = 1
    j._fight(a, "seen")
    check("after the last boss no form is offered", (j.step, j.won, sum(len(g["forms"]) for g in j.state["grown"].values())), ("OVER", True, 0))


def steps():
    """The training post and a lesson: the next step of a card."""
    j = journey()
    j.state["grown"][2] = {"forms": {}, "cards": {"Twin Flame": 1}, "trophy": None}
    j._worn(2)
    was = [s for s in j.party[2].kit if s["name"] == "Fireball"][0]
    check("a card with a next step can be learned", j.learnable(2), ["Twin Flame"])
    j._camp()
    j.send(2, "train", "Twin Flame")
    now = [s for s in j.party[2].kit if s["name"] == "Fireball"][0]
    check("the training post gives the next step, and the move changes at once", (j.held(2)["Twin Flame"], was != now), (2, True))
    j.held(2)["Twin Flame"] = 3
    check("not past its last step", (j.learnable(2), j.can(2, "train") if 2 in j.night["free"] else "asleep"), ([], "asleep"))
    knot = next(c for c in G.OF_CLASS["Mage"] if "needs" in G.CARDS[c])
    j.held(2)[knot] = 1
    check("a knot has one step", j.learnable(2), [])
    gone = next(c for c in G.OF_CLASS["Tank"] if G.CARDS[c].get("on") and "needs" not in G.CARDS[c]
                and not any(n in [s["name"] for s in j.party[0].kit] + [j.party[0].sig["name"]] for n in G.CARDS[c]["on"]))
    j.state["grown"][0] = {"forms": {}, "cards": {gone: 1}, "trophy": None}
    j._worn(0)
    check("nor a card whose spell is not on the bar (%s)" % gone, j.learnable(0), [])
    j.state["grown"][1] = {"forms": {}, "cards": {"Riposte": 1}, "trophy": None}
    j._worn(1)
    j.word({"do": "lesson", "n": 1})
    check("a lesson gives it too", j.held(1), {"Riposte": 2})
    whole = j.party[1].hp == j.party[1].max_hp
    check("whoever was whole stays whole", whole, True)


def rests():
    """What a fire, a feast and a loss do with it."""
    j = journey()
    j.party[2].gold = [7]
    j.r["looks"] = 0
    j._back(0.5)
    check("gold faces go at the fire", j.party[2].gold, [])
    check("a night gives no look back", j.looks(), 0)
    j.at = 10
    j._feast()
    check("the next land has a look of its own", j.r["looks"], 1)
    j.r["looks"] = 1
    j._feast()
    check("... and one that was not used is not kept", j.r["looks"], 1)

    j = journey(hand=Hand(0))
    j._offers(2)
    j.level = 2
    j.at = 3
    j.step = "NIGHT"
    j.mark = j._snap()
    was = json.dumps(j.state["grown"], sort_keys=True)
    j._learn(0, j.learnable(0)[0]) if j.learnable(0) else None
    G.evolve(j.party, j.state, j.rng)
    j.state["grown"][1]["trophy"] = "Wolf"
    j.r["looks"] = 0
    j._wake()
    check("a lost fight takes back what the band learned since its fire", (json.dumps(j.state["grown"], sort_keys=True), j.r["looks"]), (was, 1))
    check("... on the heroes too", [p.grown["cards"] for p in j.party], [j.held(s) for s in range(4)])

    M.written_party("Healer/Owl+Owl+Owl")       # nobody of this band stands in front by nature: the sturdiest does, with more Armour
    j = journey("Healer/Owl+Owl+Owl")
    front = [i for i, p in enumerate(j.party) if p.rank == "front"]
    more = j._stood()[front[0]]
    j.state["grown"][0] = {"forms": {}, "cards": {"Twin Mend": 1}, "trophy": None}
    j._worn(0)
    check("the Armour of whoever had to stand in front stays", (len(front), more, j._stood()[front[0]]), (1, int(M.D["FRONT_ARMOUR"]), more))


def first_night():
    """FIRST_FORM: a spell of each evolves at the first night's fire, and the first mini-boss leaves the card of that level."""
    def grown(j):
        g = j.state["grown"]
        return [len(g.get(s, {}).get("forms", {})) for s in range(4)], [sum(g.get(s, {}).get("cards", {}).values()) for s in range(4)]

    def beats(j, at, kind):
        j.at = at
        a = dict(kind=kind, pay=None, find=None, foes=[M.foe("Wolf", j.stage(), 1)])
        a["foes"][0].hp = a["foes"][0].max_hp = 1
        j._fight(a, "seen")

    M.setting("RD.FIRST_FORM", 1)
    try:
        j = journey()
        j.at = 3                                # the stop after the first night
        j._grow()
        check("the first night: a form each and no card", (j.level, grown(j)), (R.FIRST, ([1] * 4, [0] * 4)))
        check("... one of the two spells each hero has by then", all(len(j.party[s].kit) == 2 and set(j.state["grown"][s]["forms"]) <= {j.party[s].kit[1]["name"], j.party[s].sig["name"]} for s in range(4)), True)
        check("... and it is in hand", all(any(x.get("form") or x.get("shown") or x["name"] in j.state["grown"][i]["forms"] for x in p.kit + [p.sig]) for i, p in enumerate(j.party)), True)
        hurt = [p.hp for p in j.party]
        j.at = 5
        j._grow()
        check("level 3 brings neither", (j.level, grown(j)), (3, ([1] * 4, [0] * 4)))
        beats(j, 5, "mini")                     # (the band goes on to the second night, where level 4 brings its card as before)
        check("the first mini-boss: a card each and no form, then level 4's card", (j.level, grown(j)), (4, ([1] * 4, [2] * 4)))
        check("... in play at once: the hero's rows know them", all(p.grown["cards"] == j.state["grown"][i]["cards"] for i, p in enumerate(j.party)), True)
        check("nobody is over its most", all(p.hp <= p.max_hp for p in j.party) and len(hurt) == 4, True)
        beats(j, 9, "boss")
        check("the land's boss: a form", grown(j)[0], [2] * 4)
        j.level = 7
        beats(j, 15, "mini")
        check("the second land's mini-boss: a form", grown(j)[0], [3] * 4)
        j = R.play(journey("coop", Dice(seed=3)))
        while not j.won:
            j = R.play(journey("coop", Dice(seed=j.rng.drawn)))
        check("a won journey: five forms a hero all the same, and seven cards or more", ([len(j.state["grown"][s]["forms"]) for s in range(4)], all(sum(j.held(s).values()) >= 7 for s in range(4))), ([5] * 4, True))
    finally:
        M.setting("RD.FIRST_FORM", 0)


def on_foot():
    """The band on foot (Journey.foot): whoever has something to pick is asked for all of it in a row, what the stop left and what the level brings, after dusk
    has fallen; the simulated player goes round the seats backwards."""
    import re
    said, note = [], M.NOTE

    def beats(j, at, kind):
        j.at = at
        a = dict(kind=kind, pay=None, find=None, foes=[M.foe("Wolf", j.stage(), 1)])
        a["foes"][0].hp = a["foes"][0].max_hp = 1
        del said[:]
        j._fight(a, "seen")
        out = [re.match(r"  (\w+)(?: at level (\d+): .*takes|: .* becomes|)", x) for x in said if re.match(r"  \w+( at level \d+: .*takes|: .* becomes)", x)]
        return " ".join(m[1][0] + (m[2] or "f") for m in out)

    M.setting("RD.FIRST_FORM", 1)
    M.NOTE = lambda s, *a: said.append(str(s))
    try:
        j = journey()
        j.foot = True
        j.at = 3
        j._grow()
        check("the first night: whoever sits farthest on first, a form each", [re.sub(r":.*", "", x).strip() for x in said if " becomes " in x], ["Healer", "Mage", "Warrior", "Tank"])
        j.at = 5
        j._grow()
        check("the first mini-boss: both cards of each in a row", (beats(j, 5, "mini"), j.level), ("H3 H4 M3 M4 W3 W4 T3 T4", 4))
        dusk = next(i for i, x in enumerate(said) if x.startswith("night before"))
        check("... in the evening, before the night's tasks", (all(i < dusk for i, x in enumerate(said) if "takes" in x), said.index(next(x for x in said if "gold +" in x)) < said.index(next(x for x in said if "takes" in x))), (True, True))
        j.level = 5
        check("the land's boss: a form and a card each", beats(j, 9, "boss"), "Hf H6 Mf M6 Wf W6 Tf T6")
        check("level 6 is reached when the last has picked", (j.level, j.party[0].level), (6, 6))
        j.level = 8
        check("a mini-boss before an odd level: a form each, of the spells they had there", beats(j, 15, "mini"), "Hf Mf Wf Tf")
        seats, foot = ([], [])
        for way, into in ((False, seats), (True, foot)):
            for seed in range(3, 9):
                j = journey("coop", Dice(seed=seed))
                j.foot = way
                R.play(j)
                if j.won:
                    into.append(([len(j.state["grown"][s]["forms"]) for s in range(4)], len(j.lost_at)))
        check("a won journey gives as many forms either way", ({str(x[0]) for x in seats}, {str(x[0]) for x in foot}, bool(seats and foot)), ({"[5, 5, 5, 5]"}, {"[5, 5, 5, 5]"}, True))
    finally:
        M.setting("RD.FIRST_FORM", 0)
        M.NOTE = note


def whole(count):
    """Whole journeys: they end by themselves, and nobody holds what the rules do not give."""
    for kind in ("coop", "solo", "Tank+Warrior+Ranger+Healer", "Ranger/Bear+Wolf+Owl", "Healer/Bear+Wolf+Owl"):
        M.written_party(kind)
        rng, looks, over, forms, steps_ = M.Rng(5), 0, 0, 0, 0
        for _ in range(count):
            hand = Hand(0)
            hand.looks_again = lambda j, seat, slots: R.looks_again(j, seat, slots)
            j = R.play(R.Journey(kind, rng, player=hand))
            over += j.step == "OVER"
            for s in j.heroes():
                g = j.state["grown"].get(s, {"forms": {}, "cards": {}})
                names = [x["name"] for x in j.party[s].kit + [j.party[s].sig]]
                forms += sum(1 for x in g["forms"] if x not in names)
                steps_ += sum(1 for c, r in g["cards"].items() if r > (1 if "needs" in G.CARDS[c] else G.CARDS[c].get("cap", 3)))
        check("%d journeys of %s end; every form on the bar, no card past its last step" % (count, kind), (over, forms, steps_), (count, 0, 0))


if __name__ == "__main__":
    M.setting("SET", M.BEFORE)
    M.setting("ROAD", 2)
    content()
    places()
    M.setting("GROWTH", 2)
    M.setting("RANGER", 1)
    offers()
    forms()
    steps()
    rests()
    first_night()
    on_foot()
    whole(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
    print("road: %d checks pass, %d fail" % tuple(ok))
    sys.exit(bool(ok[1]))
