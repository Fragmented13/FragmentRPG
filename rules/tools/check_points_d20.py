#!/usr/bin/env python3
"""Hand-worked checks of the attribute points (POINTS=1; rules/points.py, rules/content/points.json): what a point is, every step on laid-out
dice, who gets how many. A scene is check_growth_d20's (heroes of 100 Power, a Mage's and a Healer's 10; 100 Magic, 200 health, 100 mana;
enemies of 1000 health, 7 and up hits), its first hero with the points named: they teach it their steps, its numbers stay a scene's.

  python3 rules/tools/check_points_d20.py [a word of the checks' names]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_growth_d20 as C            # noqa: E402

M, G, SK, P, eq = C.M, C.G, C.SK, C.M.P, C.eq
CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


def scene(hero, foes, grow="", vigil=True, **placed):
    return C.Scene(hero, foes, grow, (), vigil, placed)


# ---- Strength

def again(s, i, e):
    """This hero's Strike once more in the turn in hand, at this enemy, its dice laid out before."""
    G.play(s.p[i], s.p[i].kit[0], s.e[e], True, s.f)


@check
def last_word():
    s = scene("Warrior", "f f f", might=3)
    s.e[0].hp, s.e[1].hp, s.e[2].hp = 109, 110, 55
    s.cast(0, "Strike", 0, 10).cast(0, "Strike", 1, 10)
    eq("a hit that leaves 9 kills, one that leaves 10 does not", [e.hp for e in s.e[:2]], [0, 10])
    s.cast(0, "Strike", 2, 4)
    eq("a graze never does (50 of 55)", s.e[2].hp, 5)
    s = scene("Mage", "f F", might=5)
    s.e[0].hp, s.e[1].hp = 175, 175
    s.cast(0, "Fireball", 0, 10).cast(0, "Fireball", 1, 10)
    eq("3 for every point; any move of hers; a big one too", [e.hp for e in s.e], [0, 0])


@check
def next_please():
    s = scene("Warrior", "f f f", might=6)
    s.e[0].hp = 60
    s.cast(0, "Strike", 0, 10, 10)
    eq("a kill: a free Strike at the next", s.lost(1, 2), [100, 0])
    s = scene("Warrior", "f f f", might=6)
    s.e[0].hp = s.e[1].hp = s.e[2].hp = 60
    s.cast(0, "Strike", 0, 10, 10)
    eq("the free one kills, and gives no other", sorted(e.hp for e in s.e), [0, 0, 60])
    s = scene("Warrior", "f f f", might=6)
    s.e[0].hp = s.e[1].hp = 60
    s.cast(0, "Cleave", "front", 10, 10)
    eq("two kills with one move: one free Strike", s.lost(2), [90 + 100])
    s = scene("Warrior", "f f", might=5)
    s.e[0].hp = 60
    s.cast(0, "Strike", 0, 10)
    eq("not with five points", s.lost(1), [0])


@check
def red_streak():
    s = scene("Warrior", "f f f f", might=10)
    n = 8
    s.e[0].hp = 60
    s.cast(0, "Strike", 0, 10, 10)
    eq("a kill makes the free Strike after it stronger already", s.lost(1), [100 + n])
    s.cast(0, "Heavy Blow", 1, 10)
    eq("so much more on any hit", s.lost(1), [100 + n + 180 + n])
    s.e[2].hp = 60
    s.cast(0, "Strike", 2, 10, 4)
    eq("it adds up; a graze does half of it", s.lost(1), [100 + n + 180 + n + 50 + n])
    s = scene("Warrior", "f", might=10).cast(0, "Strike", 0, 10)
    eq("nothing before a kill", s.lost(), [100])


@check
def arm_and_mail():
    s = scene("Mage", "f")
    s.p[0].arm = 9
    s.cast(0, "Strike", 0, 10).cast(0, "Fireball", 0, 10)
    eq("a caster's Strength is in the Strike alone", s.lost(), [60 + 9 + 160])
    s = scene("Warrior", "b f")
    s.p[0].mail = 6
    s.foe(0, "Hex", 0, 10).foe(1, "Bite", 0, 10)
    eq("a spell at who has no spells does so much less, a blade does not", s.hurt(), [60 - 6 + 50])
    s = scene("Warrior", "b f")
    s.p[0].mail = 90
    s.foe(0, "Hex", 0, 10)
    eq("never under a quarter", s.hurt(), [15])


# ---- Magic

@check
def second_skin():
    s = scene("Mage", "f", mind=3).cast(0, "Fireball", 0, 10)
    eq("a spell: a shield of 6 till her next turn", (s.p[0].shield, s.p[0].shield_t), (6.0, 1))
    s.turn("p0")
    eq("then it is gone", s.p[0].shield, 0.0)
    s.cast(0, "Strike", 0, 10)
    eq("a Strike gives none", s.p[0].shield, 0.0)
    s = scene("Warrior", "f", mind=4).cast(0, "Heavy Blow", 0, 10).foe(0, "Bite", 0, 10)
    eq("anyone's move that costs mana; 2 for every point", s.hurt(), [50 - 8])
    s = scene("Mage", "f", mind=3)
    s.p[0].shield, s.p[0].shield_t = 40.0, 3
    s.cast(0, "Fireball", 0, 10)
    eq("a larger one stays as it is", (s.p[0].shield, s.p[0].shield_t), (40.0, 3))


@check
def never_the_same():
    s = scene("Mage", "f f", mind=6).cast(0, "Fireball", 0, 10)
    eq("the first of a fight counts: 6 more", s.lost(), [166, 0])
    s.cast(0, "Fireball", 0, 10)
    eq("the same again: nothing more", s.lost(), [166 + 160, 0])
    s.cast(0, "Strike", 0, 10).cast(0, "Fireball", 0, 10)
    eq("a Strike between does not count", s.lost(), [166 + 160 + 60 + 160, 0])
    s.cast(0, "Frost Bolt", 0, 4)
    eq("another one; a graze does half of it", s.lost(), [166 + 160 + 60 + 160 + 73, 0])
    s = scene("Mage", "f f", mind=6).cast(0, "Explosion", "front", 10)
    eq("on each it hits", s.lost(), [86, 86])
    s = scene("Healer Mage", "f", mind=6)
    s.p[1].hp = 20
    s.cast(0, "Mend", "p1").cast(0, "Mend", "p1")
    eq("a mend", s.p[1].hp, min(200, 20 + 126 + 120))
    s.cast(0, "Ward", "p1")
    eq("a shield", s.p[1].shield, 166.0)
    s = scene("Mage", "f f b", "Meteor", mind=6).cast(0, "Fireball", 0).cast(0, "Strike", 0, 10).turn("p0", 10)
    eq("a spell that lands later has it all the same", s.lost(), [60 + 166, 83, 0])


@check
def on_the_house():
    s = scene("Mage", "f", mind=10)
    left = []
    for name in ("Fireball", "Frost Bolt", "Fireball", "Strike", "Frost Bolt"):
        s.cast(0, name, 0, 10)
        left.append(int(s.p[0].mana))
    eq("the second, the fourth: free (a Strike does not count, and brings its ten back)", left, [90, 90, 80, 90, 90])
    s = scene("Warrior", "f", mind=10)
    s.p[0].mana = 6
    s.cast(0, "Heavy Blow", 0, 10).cast(0, "Heavy Blow", 0, 10)
    eq("with no mana left the free one goes", (s.p[0].mana, s.lost()), (0, [190 + 180]))
    s = scene("Warrior", "f", mind=9)
    s.p[0].mana = 12
    s.cast(0, "Heavy Blow", 0, 10).cast(0, "Heavy Blow", 0, 10)
    eq("not with nine points", s.p[0].mana, 0)


# ---- Vitality

@check
def deep_breath():
    s = scene("Tank Mage", "f", vitality=4)
    s.p[0].hp, s.p[1].hp = 50, 50
    P.after_fight(s.p)
    eq("5 for every point, for himself alone", [p.hp for p in s.p], [70, 50])
    s.p[0].hp = 190
    P.after_fight(s.p)
    eq("never past full", s.p[0].hp, 200)
    s.p[0].hp = 0
    P.after_fight(s.p)
    eq("nobody who lies there", s.p[0].hp, 0)


@check
def dug_in():
    s = scene("Tank", "f", vitality=6)
    s.p[0].hp = 100
    P.guards(s.p[0], s.f)
    eq("3 for every point as he guards", s.p[0].hp, 118)


@check
def too_stubborn():
    s = scene("Tank", "f f f", vitality=10)
    s.p[0].hp = 100
    s.foe(0, "Bite", 0, 10)
    eq("at half his health a blow does all of it", s.p[0].hp, 50)
    s.foe(1, "Bite", 0, 10)
    eq("under half, half", s.p[0].hp, 25)


# ---- Spirit

@check
def early_start():
    s = scene("Mage", "f", spirit=3)
    s.p[0].mana = 25
    G.fight_starts(s.f)
    eq("half her mana as a fight starts", s.p[0].mana, 50.0)


@check
def open_well():
    s = scene("Healer Mage", "f", spirit=6)
    for p in s.p:
        p.mana = 10
    s.turn("p1").turn("p0")
    eq("3 more for each as its turn starts, herself too", [p.mana for p in s.p[:2]], [13, 13])
    s.p[0].hp = 0
    s.turn("p1")
    eq("while she stands", s.p[1].mana, 13)
    s = scene("Healer Mage", "f", spirit=5)
    s.p[1].mana = 10
    s.turn("p1")
    eq("not with five points", s.p[1].mana, 10)


@check
def half_the_cup():
    s = scene("Warrior", "f", spirit=10)
    s.p[0].sigc = 100
    s.cast(0, "Execute", 0, 10)
    eq("half the charge is there again once his action has filled it", s.p[0].sigc + M.K["SIG_PER_ACTION"], 50)


# ---- Agility

@check
def clean_miss():
    s = scene("Warrior", "f f", agility=3)
    s.p[0].sides = s.p[0].sides_max = 2
    s.foe(0, "Crush", 0, 10)
    eq("a sidestep out of the whole blow", (s.hurt(), s.p[0].sides), ([0], 1))
    s.foe(1, "Bite", 0, 10)
    eq("a small blow is none for it", (s.hurt(), s.p[0].sides), ([50], 1))
    s = scene("Warrior", "f", agility=2)
    s.p[0].sides = s.p[0].sides_max = 1
    s.foe(0, "Crush", 0, 10)
    eq("without it a sidestepped blow grazes", (s.hurt(), s.p[0].sides), ([50], 0))
    s = scene("Warrior", "f", "Riposte", agility=3)
    s.p[0].sides = s.p[0].sides_max = 1
    s.foe(0, "Crush", 0, 7)
    eq("(a blow dodged is a miss)", s.hurt(), [0])


@check
def moving_target():
    s = scene("Warrior Tank", "f f f", agility=6).cast(0, "Strike", 0, 10).foe(1, "Bite", 0, 15, 6)
    eq("the next blow at him keeps the lower die", s.hurt()[0], 25)
    s.foe(2, "Bite", 0, 15)
    eq("that one alone", s.hurt()[0], 75)
    s = scene("Warrior", "f f", agility=6).cast(0, "Strike", 0, 10).turn("p0").foe(1, "Bite", 0, 15)
    eq("till his next turn", s.hurt(), [50])


@check
def third_wind():
    s = scene("Ranger", "f", agility=10)
    M._CLOCK[1] += 1
    eq("two actions in every third round", [P.more_actions(s.p[0], n, True) for n in range(1, 8)], [0, 0, 1, 0, 0, 1, 0])


# ---- Luck

@check
def sharp_eye():
    s = scene("Warrior", "f", luck=3).cast(0, "Strike", 0, 19)
    eq("a 19 crits", s.lost(), [150])
    s = scene("Warrior", "f", luck=2).cast(0, "Strike", 0, 19)
    eq("not with two points", s.lost(), [100])


@check
def wrong_side_up():
    s = scene("Warrior", "f", luck=6).cast(0, "Strike", 0, 1)
    eq("a 1 is a 20", s.lost(), [188])
    s.cast(0, "Strike", 0, 2).cast(0, "Strike", 0, 3)
    eq("a 2 a 19, a crit with a sharp eye; a 3 stays", s.lost(), [188 + 150 + 50])
    s = scene("Warrior", "f", luck=6)
    s.p[0].stag = True
    s.cast(0, "Strike", 0, 15, 2)
    eq("each of two dice turns itself; the lower counts (a 19 and a 15, 5 off: a 10)", s.lost(), [100])
    s = scene("Tank", "f f", luck=6).foe(0, "Bite", 0, 1).foe(1, "Bite", 0, 2)
    eq("an enemy's die lies as it fell", s.hurt(), [0])


@check
def hot_hand():
    s = scene("Warrior", "f f", luck=10)
    s.cast(0, "Strike", 0, 19)
    eq("a crit: one action more", P.more_actions(s.p[0], 1, False), 1)
    s.dice(19)
    again(s, 0, 0)
    eq("once a turn", P.more_actions(s.p[0], 1, False), 0)
    s.cast(0, "Strike", 0, 18)
    eq("a hit gives none", P.more_actions(s.p[0], 1, False), 0)
    s.cast(0, "Strike", 0, 20)
    eq("the next turn again", P.more_actions(s.p[0], 1, False), 1)


# ---- what a point is, who has how many

@check
def what_he_is_called():
    eq("nobody yet", P.title({}), None)
    eq("one alone", P.title({"vitality": 2}), "the Mountain")
    eq("the two highest", P.title({"luck": 4, "might": 5, "spirit": 3}), "the Gambler")
    eq("of equals the first shown", P.title({"luck": 2, "agility": 2, "vitality": 2}), "the Dancing Bear")


@check
def what_a_point_is():
    one = M.D["PT"]
    for name in ("Tank", "Warrior", "Mage", "Healer", "Ranger"):
        a, b = M.hero(name, 6, {}), M.hero(name, 6, dict.fromkeys(P.ATTRS, 1))
        arm = P.fights_with(a)
        eq("%s: health, mana, flow" % name, (b.max_hp - a.max_hp, b.max_mana - a.max_mana, b.flow - a.flow), (one["HEALTH"], one["MANA"], one["FLOW"]))
        eq("%s: a flip, a sidestep, there at once" % name, (b.flips_max - a.flips_max, b.sides_max - a.sides_max, b.flips - a.flips, b.sides - a.sides), (1, 1, 1, 1))
        eq("%s: Power, Magic, arm, mail" % name, (b.power - a.power, b.magic - a.magic, b.arm, b.mail),
           (one["MIGHT"], 0, 0, one["MAIL"]) if arm else (0, one["MIND"], one["ARM"], 0))
        eq("%s: full of health" % name, b.hp, b.max_hp)
        old = M.D["POINTS"]
        M.D["POINTS"] = 0
        try:
            was = M.hero(name, 1)
        finally:
            M.D["POINTS"] = old
        new = M.hero(name, 1)
        eq("%s: level 1 is as it was" % name, (new.max_hp, new.power, new.magic, new.max_mana, new.flow, new.flips_max, new.sides_max),
           (was.max_hp, was.power, was.magic, was.max_mana, was.flow, was.flips_max, was.sides_max))


@check
def steps_come_at_three_six_and_ten():
    for a in P.ATTRS:
        eq("%s: steps by points" % P.NAME[a], [len(P.steps({a: n})) for n in range(12)], [0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3])
    names = [s["id"] for a in P.ATTRS for s in P.STEPS[a]]
    eq("eighteen names of their own", (len(set(names)), [n for n in names if n in G.CARDS or n in G.FORMS or n in SK]), (18, []))


@check
def points_by_level():
    eq("one a level", [P.due({}, 1, 2), P.due({}, 1, 15), P.due({"since": 7}, 1, 7), P.due({"since": 7}, 6, 8), P.due({"since": 7}, 7, 8)], [1, 14, 0, 1, 1])
    old = 3 * 6
    eq("a journey from before keeps its hidden points up to there", P.hidden(7, 7), 22 + old)
    eq("and has PT.AUTO a level from there", P.hidden(15, 7), 22 + old + int(8 * M.D["PT"]["AUTO"]))
    for name in ("Tank", "Warrior", "Mage", "Healer", "Ranger"):
        was = dict(M.D)
        M.D["POINTS"] = 0
        a = M.hero(name, 7)
        M.D.update(was)
        b = M.hero(name, 7, {}, 7)
        eq("%s as it was" % name, (a.max_hp, a.power, a.magic, a.max_mana, a.flips_max), (b.max_hp, b.power, b.magic, b.max_mana, b.flips_max))


@check
def placing():
    state = {"grown": {}}
    party = M.make_party("coop", 3, None, state)
    w = party[1]
    w.hp, w.flips = w.max_hp - 20, 0
    most = w.max_hp
    P.place(w, 1, "vitality", state)
    eq("a point of Vitality is there at once, in hand too", (w.max_hp - most, w.max_hp - w.hp), (M.D["PT"]["HEALTH"], 20))
    P.place(w, 1, "luck", state)
    eq("a die to turn over", w.flips, 1)
    eq("kept", state["grown"][1]["placed"], {"vitality": 1, "luck": 1})
    eq("the last one stands ready", (state["grown"][1]["last"], P.chosen("Warrior", {})), ("luck", "might"))
    M.D["PLACE"] = "first"
    try:
        eq("(the careless take it)", (P.chosen("Warrior", state["grown"][1]), P.chosen("Tank", {})), ("luck", "vitality"))
    finally:
        M.D["PLACE"] = ""
    again = M.make_party("coop", 4, party, state)[1]
    eq("a level up: what he placed is his", again.grown["placed"], {"vitality": 1, "luck": 1})


def run(word=""):
    was = dict(M.D)
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    M.setting("POINTS", "1")
    try:
        for fn in CHECKS:
            if word in fn.__name__:
                try:
                    fn()
                except Exception as e:
                    C.FAILED.append("%s: %s %s" % (fn.__name__, type(e).__name__, e))
    finally:
        M.D.clear()
        M.D.update(was)
        M._CH.clear()
        G.forget()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "")
    for x in C.FAILED:
        print("FAILED " + x)
    print("%d checks, %d failed" % (C.DONE[0], len(C.FAILED)))
    sys.exit(bool(C.FAILED))
