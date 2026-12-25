#!/usr/bin/env python3
"""Checks of the base of operations on the road (rules/base.py, content/base.json): the content; that a journey without a pack, and one with a
pack in which nothing is chosen, is the journey of before, roll for roll; and by hand each thing a place opens, each meal, each burden, what a
chest brings home, and home after every land (RD.HOME).

    python3 rules/tools/check_base_d20.py [journeys to compare=20]"""
import copy
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import rules_d20 as M                   # noqa: E402
import road_d20 as R                    # noqa: E402

B, G = R.B, M.G
ok = [0, 0]


def check(what, have, want=True):
    good = have == want
    ok[0 if good else 1] += 1
    if not good:
        print("  FAIL %s: %r, not %r" % (what, have, want))


class Dice(M.Rng):
    """Units laid out first, then a generator's; it counts what is drawn."""
    def __init__(self, *units, seed=1):
        super().__init__(seed)
        self.laid, self.drawn = list(units), 0

    def unit(self):
        self.drawn += 1
        return self.laid.pop(0) if self.laid else super().unit()


def pack(levels=None, **chosen):
    return dict(chosen, open=B.opened(levels or {}))


def journey(p=None, rng=None, foot=False):
    return R.Journey("coop", rng or Dice(), pack=p, foot=foot)


def refuses(f):
    try:
        f()
    except ValueError as e:
        return str(e)
    return ""


def fights(j, kind="fight", foes=("Wolf",), met="seen", hp=1, **more):
    """A fight at this stop, against these at so much health."""
    a = dict(dict(kind=kind, pay=None, find=None, foes=[M.foe(n, j.stage(), 1) for n in foes]), **more)
    for f in a["foes"]:
        f.hp = f.max_hp = hp
    j._fight(a, met)
    return a


def content():
    check("the base can be played", B.errors(B.DATA), [])

    def broken(change):
        d = copy.deepcopy(B.DATA)
        change(d)
        return " ".join(B.errors(d))
    for what, change in (
            ("places", lambda d: d["places"].pop()),
            ("switch 'roof'", lambda d: d["places"][1]["levels"][0]["opens"].update(roof=1)),
            ("letters", lambda d: d["burdens"][0].update(text="x" * 61)),
            ("price", lambda d: d["places"][1]["levels"][0]["price"].update(gold=3)),
            ("costs nothing", lambda d: d["places"][1]["levels"][0].update(price={})),
            ("finds", lambda d: d["finds"]["camp"].pop()),
            ("one thing it does", lambda d: d["meals"][0].update(works=1)),
            ("burden rain", lambda d: d["burdens"].append(dict(id="rain", name="Rain", text="It rains.", pays=1))),
            ("no fight", lambda d: d["turns"].update(stop=5))):
        check("the checker finds " + what, what in broken(change))
    everything = sum(1 for p in B.DATA["places"] for lv in p["levels"] if lv["price"])
    cost = {s["id"]: sum(lv["price"].get(s["id"], 0) for p in B.DATA["places"] for lv in p["levels"]) for s in B.DATA["stuff"]}
    check("23 levels to build", everything, 23)
    check("about 110 of each kind for all of it", all(100 <= v <= 120 for v in cost.values()))


def same(journeys):
    """The same rolls without a pack, with an empty one, and with home between the lands."""
    tool = os.path.join(HERE, "run_log_journey_d20.py")

    def log(*args):
        out = subprocess.run([sys.executable, tool, "seeds=1-%d" % journeys, "rolls=1", "foot=1"] + list(args), capture_output=True, text=True).stdout
        return [x.split(", minutes")[0] for x in out.splitlines() if not x.startswith(("run coop, seed", "brings home", "home before"))]
    plain = log("SET=foes")
    check("%d journeys have their rolls" % journeys, len(plain) > 1000 * journeys)
    check("an empty pack changes no line of %d journeys" % journeys, log("SET=foes", "base=none") == plain)
    check("home after every land changes no line of them", log("SET=foes", "base=none", "RD.HOME=1") == plain)


def places():
    """What each level opens."""
    check("nothing is opened from the start but the dummy", B.opened({}), {"dummy": 1})
    check("a higher level's switch stands over the lower's", B.opened({"forge": 2})["weapons"], 4)
    for p, word in ((dict(open={}, meals=["soup"]), "meal"), (dict(open={}, burdens=["rain"]), "burden"), (dict(open={}, bottles=["Red Bottle"]), "bottles"),
                    (dict(open={}, first={2: "Frost Bolt"}), "library"), (pack({"library": 1}, first={2: "Cleave"}), "first"), (dict(open={}, turn="trader"), "turn"),
                    (pack({"library": 2}, form=(2, "Frost Bolt", "Splinterfrost")), "form"), (pack({"kitchen": 1}, meals=["tea"]), "meal"), (pack({"kitchen": 2}, meals=["tea", "soup"]), "2 meals")):
        check("a band cannot set off with %r" % word, word in refuses(lambda: journey(p)))

    # the yard: level 2 at the gate, and what the first night would have brought
    M.setting("RD.FIRST_FORM", 1)
    for foot in (False, True):
        j = journey(pack({"yard": 3}), foot=foot)
        check("yard 3: level 2 at the gate, a spell of each evolved", (j.level, [len(j.state["grown"][s]["forms"]) for s in range(4)], j.step), (2, [1] * 4, "WALK"))
        check("... whole, and a loss wakes there so", ([p.hp == p.max_hp for p in j.party], j.mark[1]), ([True] * 4, 2))
        check("... the enemies stay the stop's", {f.level for f in j.ahead["foes"]}, {1})
        j.at = 3
        j._grow()
        check("... and the first night brings no other", (j.level, [len(j.state["grown"][s]["forms"]) for s in range(4)]), (2, [1] * 4))
    M.setting("RD.FIRST_FORM", 0)

    # the library
    j = journey(pack({"library": 3}, first={2: "Frost Bolt"}, form=(1, "Heavy Blow", "Avalanche")))
    check("library 1: the Mage begins with her Frost Bolt", [s["name"] for s in j.party[2].kit], ["Strike", "Frost Bolt"])
    check("... and her Fireball comes when that would have", (G.carried("Mage", 2, None, {}, "Frost Bolt"), G.carried("Mage", 3, None, {}, "Frost Bolt")), (["Strike", "Frost Bolt"], ["Strike", "Frost Bolt", "Fireball"]))
    check("library 2: the Warrior's Heavy Blow is evolved", (j.party[1].kit[1]["form"], j.state["grown"][1]["forms"]), ("Avalanche", {"Heavy Blow": "Avalanche"}))
    slots = G.deal(j.party[2], 2, 2, j.state, Dice())
    check("library 3: four cards on the table", len(slots), 4)
    check("... three without it", len(G.deal(j.party[2], 2, 2, dict(j.state, offer=None), Dice())), 3)

    # the kitchen's food, the stillroom's bottles
    j = journey(pack({"kitchen": 2, "still": 3}, bottles=["Red Bottle"] * 2))
    check("kitchen 2: two more food; still 1: two bottles", (j.state["food"], j.state["potions"]), (int(R.n("FOOD_START")) + 2, 2))
    j.state["potions"] = 0
    j.at = 3
    j._dusk()
    check("still 3: a bottle is filled as the fire is lit", j.state["potions"], 1)
    j.state["potions"] = 2
    j._dusk()
    check("... never more than were taken along", j.state["potions"], 2)

    # the lighthouse
    j = journey(pack({"light": 3}))
    j._deal()
    check("light 1: every fork shows all", j.shown)
    j._camp()
    check("light 3: nobody has to watch", j.can(0, "watch"), "the light keeps watch")
    dice = j.state["dice"]
    j.dawn()
    check("... and the road gains no die", j.state["dice"], dice)
    for kind, seen in (("trader", "trader"), ("shrine", "shrine"), ("place", "place"), ("elite", "elite")):
        j = journey(pack({"light": 2}, turn=kind))
        j.at = 7
        j._sight()
        check("light 2: the third day's fight is a " + kind, (j.ahead["kind"], j.step), (seen, "WALK"))
        if kind == "elite":
            check("... with its affix and its find", any(f.affix for f in j.ahead["foes"]) and j.ahead["find"] in R.FIND)
        elif kind != "place":
            j.arrive()
            check("... one can go up to", (j.step, j.place["id"]), ("PLACE", kind))
        j.at = 3
        j._sight()
        check("... and no other stop is changed", j.ahead["kind"], "fight")


def meals():
    def eats(*ids, at=0, **kw):
        j = journey(pack({"kitchen": 3}, meals=list(ids), **kw))
        j.at = at
        j.base.lays(ids)
        M.wear(j.party, j.state)
        return j
    n = {x["id"]: x.get("n") for x in B.DATA["meals"]}
    j = eats("soup")
    seen = []
    real, M.fight = M.fight, lambda party, foes, rng, state, met, struck: (seen.append(list(state["evstart"])), real(party, foes, rng, state, met=met, struck=struck))[1]
    j.party[3].hp = 0
    fights(j)
    check("soup: every fight starts with a shield for whoever stands", seen[-1], [("shield", s, n["soup"][0]) for s in range(3)])
    M.fight = real
    p = M.make_party("coop", 1)
    M.ev_start(p, [("shield", 1, 12)])
    for _ in range(9):
        p[1].hp -= 0
        M.upkeep(p[1], None)
    check("... which stands till it is used up", p[1].shield, 12.0)
    plain, j = journey(), eats("roast")
    check("roast: more health for each", [a.max_hp - b.max_hp for a, b in zip(j.party, plain.party)], [n["roast"][0]] * 4)
    j = journey(pack({"kitchen": 1}, meals=["roast"]))
    check("... and they set out whole", [p.hp - p.max_hp for p in j.party], [0] * 4)
    j = eats("cake")
    check("cake: one more die to turn over a day", [a.flips_max - b.flips_max for a, b in zip(j.party, plain.party)], [1] * 4)
    j = eats("pie")
    check("pie: mana", [(d, s, round(x * p.max_mana)) for (d, s, x), p in zip(j.base.starts(), j.party)], [("mana", s, n["pie"][0]) for s in range(4)])
    j = eats("tea")
    j._camp()
    for p in j.party:
        p.hp, p.flips = 10, 0
    j.send(0, "cook")
    j.send(1, "talk", 2)
    check("tea: whoever works, or talks, sleeps as well", [(p.hp == p.max_hp, p.flips) for p in j.party], [(True, 1)] * 3 + [(False, 0)])
    j = journey()
    j._camp()
    j.party[0].hp = 10
    j.send(0, "cook")
    check("... nobody does without it", j.party[0].hp, 10)

    # the stew: the first hit of each in a fight burns, no other
    j = eats("stew")
    lines = []
    party, foes = j.party, [M.foe("Trork Warrior", j.stage(), 1) for _ in range(2)]
    for f in foes:
        f.hp = f.max_hp = 4000
        f.power = 0.0
    M.K["MAX_ROUNDS"], was = 4, M.K["MAX_ROUNDS"]
    M.fight(party, foes, Dice(seed=5), dict(j.state), log=lines.append)
    M.K["MAX_ROUNDS"] = was
    burns = [x for x in lines if "Pepper Stew" in x]
    check("stew: each one's first hit burns, once a fight", (len(burns), len({x.split("'s Pepper")[0].strip() for x in burns})), (4, 4))

    # two meals, and how long they last
    j = eats("roast", "soup")
    check("kitchen 3: two meals at once", (j.party[0].max_hp - plain.party[0].max_hp, len(j.base.starts())), (n["roast"][0], 4))
    M.D["RD"]["HOME"] = 1
    j.at = 10
    j._feast()
    check("home again: the meals are over", (j.step, j.state["meals"], j.party[0].max_hp == M.hero("Tank", j.level).max_hp), ("HOME", [], True))
    j.sets_out()
    check("... and are eaten anew as the band sets out", (j.step, j.state["meals"], j.party[0].hp == j.party[0].max_hp == M.hero("Tank", j.level).max_hp + n["roast"][1]), ("WALK", ["soup", "roast"], True))
    j = eats("roast")
    j.at = 10
    j._feast()
    check("another pack may be taken", "not at home" in refuses(lambda: (j.sets_out(pack({"kitchen": 1, "still": 1}, meals=["soup"], bottles=["Red Bottle"])), j.sets_out())))
    check("... with what it holds", (j.state["meals"], j.state["potions"], j.party[0].max_hp == M.hero("Tank", j.level).max_hp), (["soup"], 1, True))
    M.D["RD"]["HOME"] = 0
    j = eats("roast")
    j.at = 10
    j._feast()
    check("without home between the lands a meal serves on, with the land's own number", (j.step, j.party[0].max_hp - M.hero("Tank", j.level).max_hp), ("WALK", n["roast"][1]))


def burdens():
    def under(*ids, rng=None):
        return journey(pack(burdens=list(ids)), rng)
    met = []
    real, M.fight = M.fight, lambda party, foes, rng, state, met=None, struck=None: (met_.append(met), real(party, foes, rng, state, met=met, struck=struck))[1]
    met_ = met
    fights(under("haste"), met="seen")
    fights(under("haste"), met="ambush", kind="fight")
    fights(under(), met="seen")
    M.fight = real
    j = under("haste")
    check("haste: seen is caught, unseen stays unseen", (j.base.met("seen"), j.base.met("ambush"), under().base.met("seen")), ("caught", "ambush", "seen"))
    j = under("elites")
    check("elites: the pack in sight has one", [bool(f.affix) for f in j.ahead["foes"]].count(True), 1)
    w = j._way("elite")
    check("... an elite's no second", sum(1 for f in w["foes"] if f.affix), 1)
    j._enter("camp")
    check("... and a place's", sum(1 for f in j.place["foes"] if f.affix), 1)
    j = under("night")
    j.at = 5
    j._passed()
    check("night: no camp after the second day", (j.step, j.at, j.level), ("WALK", 6, 4))
    j.at = 2
    j._passed()
    check("... the first is there", j.step, "NIGHT")
    j = under("bosses")
    j.at = 5
    j._sight()
    check("bosses: a mini-boss acts twice from the first round", [f.acts() for f in j.ahead["foes"] if f.big], [2])
    check("... nobody else", {f.acts() for f in j.ahead["foes"] if not f.big}, {1})
    j = under("dice")
    for p in j.party:
        p.flips = 0
    j.at = 3
    j._dusk()
    check("dice: none comes back at the fire", [p.flips for p in j.party], [0] * 4)
    j.send(2, "sleep")
    check("... but to who sleeps", j.party[2].flips, int(R.n("SLEEP_FLIP")))
    j = under("falls")
    j.party[1].hp = 0
    fights(j)
    check("falls: up again with 1 health", j.party[1].hp, 1)
    j = under("late")
    M.setting("FOES", 2)
    foes = [M.foe("Wolf", j.stage(), 1), M.foe("Trork Warrior", j.stage(), 1)]
    for f in foes:
        f.hp = f.max_hp = 4000
        f.power = 0.0
    lines = []
    M.K["MAX_ROUNDS"], was = 6, M.K["MAX_ROUNDS"]
    M.fight(j.party, foes, Dice(seed=5), j.state, log=lines.append)
    M.K["MAX_ROUNDS"] = was
    at = lines.index("round 5")
    check("late: two more as round 5 begins, of those that are there", (lines[at + 1:at + 3], [f.name for f in foes]), (["  Wolf brings Wolf", "  Wolf brings Trork Warrior"], ["Wolf", "Trork Warrior"] * 2))
    check("... once", sum(1 for x in lines if " brings " in x), 2)
    M.setting("FOES", 0)
    check("a burden pays more from every chest", (fights(j := under("haste", "falls")) and j.base.stuff), [B.DATA["brings"]["fight"] + 2, 0, 0])


def brings():
    b = B.DATA["brings"]
    for kind in ("fight", "elite", "mini", "boss", "place"):
        j = journey(pack())
        j.at = {"mini": 5, "boss": 9}.get(kind, 0)
        fights(j, kind)
        check("the chest of a " + kind, j.base.stuff, [b[kind], 0, 0])
    j = journey(pack())
    j.at = 13
    fights(j)
    check("the second land's is stone", j.base.stuff, [0, b["fight"], 0])
    j = journey(pack())
    j._enter("camp")
    j.touch("near", 0)
    j.touch("middle", 0)
    check("a camp's chests hold it too, the farther the more", j.base.stuff, [sum(B.DATA["finds"]["camp"][:2]), 0, 0])
    for f in j.place["foes"]:
        f.hp = f.max_hp = 1
    j._place_fight("ambush")
    check("... and what was left there is the winner's", j.base.stuff, [sum(B.DATA["finds"]["camp"]) + b["place"], 0, 0])
    j = journey(pack())
    fights(j)
    was = list(j.base.stuff)
    j._lost(j.stage())
    check("a lost fight takes none of it back", (j.step, j.base.stuff), ("WALK", was))
    j = journey(pack())
    j._lost(j.stage())
    j._lost(j.stage())
    check("the shortest journey brings something", (j.step, j.base.home()), ("OVER", [B.DATA["least"], 0, 0]))
    check("without a pack nothing is counted", (fights(j := journey()) and j.base.stuff), [0, 0, 0])


def things():
    """The treasure (THINGS) in a pack: weapons, relics, bottles, what a chest holds and pays, and the stock in the chests."""
    T = M.T
    worn = lambda j: [j.state["grown"].get(s, {}).get("weapon") for s in range(4)]
    check("no weapon in a pack while there is no treasure", "weapons" in refuses(lambda: journey(pack({"forge": 1}, weapons={0: "Heavy Mace"}))))
    M.setting("THINGS", 1)
    for p, word in ((pack(weapons={0: "Heavy Mace"}), "1 weapons"), (pack({"forge": 1}, weapons={0: "Heavy Mace", 2: "Quick Wand"}), "2 weapons"),
                    (pack({"forge": 2}, weapons={0: "Quick Wand"}), "weapon 0"), (pack({"forge": 2}, weapons={1: "Black Ribbon"}), "weapon 1"),
                    (pack({"hall": 2}, relics=["Feast Bell", "Void Eye"]), "2 relics"), (pack({"hall": 2}, relics=["Fog Bottle"]), "thing"),
                    (pack({"still": 1}, bottles=["Feast Bell"]), "thing")):
        check("a band cannot set off with %r" % word, word in refuses(lambda: journey(p)))

    # the forge's weapons and the hall's relics: on from the first step, whole for it, and off again when the pack no longer has them
    M.setting("RD.HOME", 1)
    plain = journey(pack())
    j = journey(pack({"forge": 2, "hall": 3}, weapons={0: "Heavy Mace", 2: "Quick Wand"}, relics=["Feast Bell", "Chief's Horn"]))
    check("forge 2, hall 3: in hand and on the band", (worn(j), j.state["relics"]), (["Heavy Mace", None, "Quick Wand", None], ["Feast Bell", "Chief's Horn"]))
    check("... and whole", [(p.hp, p.flips) for p in j.party], [(p.max_hp, p.flips_max) for p in j.party])
    T.put(plain.state, dict(id="Heavy Mace", seat=0), plain._band())
    M.wear(plain.party, plain.state)
    check("... the weapon does what it does in the hand of who found it", j.party[0].kit == plain.party[0].kit != journey(pack()).party[0].kit)
    T.put(j.state, dict(id="Long Spear", seat=1), j._band())
    T.put(j.state, dict(id="Crystal Staff", seat=2), j._band())
    j.at = 11
    j._feast()
    j.sets_out()
    check("home and out with the same pack: what was found stays in the hand", (worn(j), j.state["relics"]), (["Heavy Mace", "Long Spear", "Crystal Staff", None], ["Feast Bell", "Chief's Horn"]))
    T.put(j.state, dict(id="Golem's Heart", seat=None), j._band())
    j.at = 23
    j._feast()
    j.sets_out(pack({"forge": 2, "hall": 3}, weapons={3: "Bell Mace"}, relics=["Void Eye", "Golem's Heart"]))
    check("another pack: its weapon in, the last one's out, what was found stays", worn(j), [None, "Long Spear", "Crystal Staff", "Bell Mace"])
    check("... the relics too, the one that was won is no loan", (sorted(j.state["relics"]), j.base.lent), (["Golem's Heart", "Void Eye"], ["Void Eye"]))
    check("... on the heroes as well", [sorted(j.state["grown"][s].get("relics", [])) for s in range(4)],
          [sorted(x for x in ("Golem's Heart", "Void Eye") if T.ITEMS[x]["each"] or s == 0) for s in range(4)])
    j = journey(pack({"forge": 1}, weapons={0: "Heavy Mace"}))
    T.put(j.state, dict(id="Heavy Mace", seat=0, great=1), j._band())
    j.at = 11
    j._feast()
    j.sets_out(pack({"forge": 1}, weapons={3: "Bell Mace"}))
    check("a great one of the same weapon was found, and stays", worn(j), ["Heavy Mace", None, None, "Bell Mace"])
    M.setting("RD.HOME", 0)

    # the stillroom's belt
    three = ["Red Bottle", "Firepot", "Firepot"]
    j = journey(pack({"still": 2}, bottles=three[:2]))
    check("still 1: two bottles of what was found", (j.state["potions"], j.state["belt"]), (1, ["Firepot"]))
    check("still 2: a belt of four", (T.room(j.state), T.room(journey(pack({"still": 1})).state)), (2, 3))
    j = journey(pack({"still": 3}, bottles=["Firepot", "Fog Bottle"]))
    T.off(j.state, "Fog Bottle")
    j.at = 3
    j._dusk()
    check("still 3: the first that is missing is filled as the fire is lit", sorted(j.state["belt"]), ["Firepot", "Fog Bottle"])
    j._dusk()
    check("... no more than were taken along", sorted(j.state["belt"]), ["Firepot", "Fog Bottle"])
    T.off(j.state, "Firepot")
    for _ in range(3):
        T.put(j.state, dict(id="Red Bottle", seat=None), j._band())
    j._dusk()
    check("... and none on a full belt", (T.room(j.state), sorted(j.state["belt"])), (0, ["Fog Bottle"]))

    # a chest: how many lie in it, what it pays, from which stock
    def lies(kind="fight", **chosen):
        j = journey(pack(chosen.pop("levels", None), **chosen))
        j.at = {"mini": 5, "boss": 9}.get(kind, 0)
        fights(j, kind)
        return j, j.r["chest"]
    count = lambda *a, **k: len(lies(*a, **k)[1]["on"])
    check("a chest holds three, four with forge 3, two under its burden, three with both",
          (count(), count(levels={"forge": 3}), count(burdens=["chests"]), count(levels={"forge": 3}, burdens=["chests"])), (3, 4, 2, 3))
    check("... an elite's and a boss's as well", [count(k, levels={"forge": 3}) for k in ("elite", "mini", "boss")], [4] * 3)
    check("the kinds by slot: one more of the first, or the first less", [T.slots("fight", n) for n in (0, 2, 3, 4)],
          [["any", "any", "worn"], ["any", "worn"], ["any", "any", "worn"], ["any", "any", "any", "worn"]])
    j, chest = lies(burdens=["falls"])
    here = B.DATA["brings"]["fight"] + 1 + chest["stars"]
    check("it says what it holds of the land's stuff: the fight's, a burden's, one a star", (chest["stars"] > 0, chest["holds"][-1]), (True, {"do": "timber", "n": here}))
    check("... and that is what the band has", j.base.stuff, [here, 0, 0])
    j = journey()
    fights(j)
    check("... without a pack it says nothing of it", [w["do"] for w in j.r["chest"]["holds"]], ["gold"])
    first = T.stock(0)
    check("without a count everything is in the chests", journey(pack()).stock, None)
    j = journey(pack({}, lands=0))
    check("the first journey's chests hold the first ten of each", (j.stock == first, len(first)), (True, 20))
    j.at = 11
    j._feast()
    check("... and one more of each after a land", (j.stock == T.stock(1), len(j.stock)), (True, 22))
    j = journey(pack({}, lands=3))
    check("... whoever has walked three finds what is in them then", j.stock == T.stock(3))
    M.setting("THINGS", 0)


if __name__ == "__main__":
    M.lay_set(sys.argv[1:])
    M.setting("ROAD", 2)
    for part in (content, places, meals, burdens, brings, things, lambda: same(int(next((a for a in sys.argv[1:] if a.isdigit()), 20)))):
        part()
    print("%d checks pass, %d fail" % tuple(ok))
    sys.exit(1 if ok[1] else 0)
