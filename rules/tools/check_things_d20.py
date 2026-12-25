#!/usr/bin/env python3
"""Hand-worked checks of what a won fight leaves (THINGS=1; rules/things.py, rules/content/things.json): what each thing does is what its text
says, on laid-out dice, in the scenes of check_growth_d20.py (heroes of 100 Power, a Mage's and a Healer's 10, 100 Magic, 200 health; enemies of 1000 health and
50 Power, whom a 7 hits and a 3 grazes); then the chest, the belt, the trader's stall and what a lost fight does to them.

  python3 rules/tools/check_things_d20.py [a word of the checks' names]
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_growth_d20 as C            # noqa: E402

M, G, SK, eq = C.M, C.G, C.SK, C.eq
T = M.T
CHECKS = []


def Scene(*a, **k):
    return C.Scene(*a, **k)             # (asked by name: the recorder puts its own there)


def check(fn):
    CHECKS.append(fn)
    return fn


NO_SLIP = (1000, 999)                   # whoever acts by itself is asked first whether it slips


def aim(s, i, name, p):
    """Enemy i shows this move, at member p."""
    s.e[i].intents = [[SK[name], s.p[p] if p is not None else None]]


# ---- weapons

@check
def heavy_mace():
    s = Scene("Tank", "f f", "Heavy Mace").cast(0, "Strike", 0)
    eq("nothing on the turn it is swung", s.lost(), [0, 0])
    s.turn("p0", 10)
    eq("twice a Strike as his next turn starts", s.lost(), [200, 0])
    s.cast(0, "Strike", 0)
    s.e[0].hp = 0
    G.fallen(s.e[0], None, s.f)
    s.turn("p0", 4)
    eq("the one is gone: it hits the next, a graze", s.lost(1), [100])
    G.free_blow(s.dice(10).f, s.p[0], "a card", 1.0, s.e[1])
    eq("a free one is a plain Strike, at once", s.done().lost(1), [200])
    eq("great: three times", Scene("Tank", "f", "Heavy Mace:2").cast(0, "Strike", 0).turn("p0", 10).lost(), [300])


@check
def wall_shield():
    s = Scene("Tank", "f", "Wall Shield").cast(0, "Strike", 0, 10)
    eq("a shield of what it did, for 2 turns", (s.lost(), s.p[0].shield, s.p[0].shield_t), ([100], 100.0, 2))
    s = Scene("Tank", "f", "Wall Shield").cast(0, "Strike", 0, 4)
    eq("a graze's is a graze's", (s.lost(), s.p[0].shield), ([50], 50.0))
    eq("a miss brings none", Scene("Tank", "f", "Wall Shield").cast(0, "Strike", 0, 1).p[0].shield, 0.0)
    s = Scene("Tank Mage", "f b", "Wall Shield:2")
    aim(s, 1, "Shot", 1)
    s.cast(0, "Strike", 0, 10)
    eq("great: and whoever they threaten most", [p.shield for p in s.p], [100.0, 100.0])


@check
def grudge_club():
    s = Scene("Tank Mage", "f f b f", "Grudge Club")
    aim(s, 1, "Bite", 0), aim(s, 2, "Shot", 0), aim(s, 3, "Bite", 1)
    s.cast(0, "Strike", 0, 10)
    eq("the one, and whoever aims at him, in either row; not who aims at another", s.lost(), [100, 100, 100, 0])
    eq("nobody aims at him: the one", Scene("Tank", "f f", "Grudge Club").cast(0, "Strike", 0, 10).lost(), [100, 0])
    s = Scene("Tank", "f f b", "Grudge Club:2")
    aim(s, 1, "Bite", 0)
    s.cast(0, "Strike", 0, 10)
    eq("great: and chills all it hits", (s.lost(), [e.chill for e in s.e]), ([100, 100, 0], [2, 2, 0]))


@check
def battleaxe():
    eq("the one and the one beside, one roll", Scene("Warrior", "f f f b", "Battleaxe").cast(0, "Strike", 0, 10).lost(), [100, 100, 0, 0])
    eq("nobody beside it: a plain Strike", Scene("Warrior", "f b", "Battleaxe").cast(0, "Strike", 0, 10).lost(), [100, 0])
    eq("great: the whole row", Scene("Warrior", "f f f b", "Battleaxe:2").cast(0, "Strike", 1, 10).lost(), [100, 100, 100, 0])


@check
def twin_daggers():
    eq("two stabs, a die each, 0.7 each", Scene("Warrior", "f f", "Twin Daggers").cast(0, "Strike", 0, 10, 4).lost(), [70 + 35, 0])
    s = Scene("Warrior", "f f", "Twin Daggers")
    s.e[0].hp = 50
    s.cast(0, "Strike", 0, 10, 10)
    eq("the first one kills: the second goes at the next", (s.e[0].hp, s.lost(1)), (0, [70]))
    eq("great: three", Scene("Warrior", "f", "Twin Daggers:2").cast(0, "Strike", 0, 10, 10, 10).lost(), [210])


@check
def long_spear():
    eq("the one and the one behind, one roll", Scene("Warrior", "f f b", "Long Spear").cast(0, "Strike", 0, 10).lost(), [100, 0, 100])
    eq("nobody behind: a plain Strike", Scene("Warrior", "f f", "Long Spear").cast(0, "Strike", 0, 10).lost(), [100, 0])
    eq("great: the whole back row", Scene("Warrior", "f f b b", "Long Spear:2").cast(0, "Strike", 0, 10).lost(), [100, 0, 100, 100])


@check
def quick_wand():
    s = Scene("Mage Tank", "f", "Quick Wand").cast(0, "Fireball", 0, 10, 10)
    eq("a Fireball, and half a Strike with a die of its own", s.lost(), [160 + 30])
    s = Scene("Mage Tank", "f", "Quick Wand").cast(0, "Earth Armor", "p1", 10)
    eq("every spell: a shield too", (s.lost(), s.p[1].shield > 0), ([30], True))
    eq("a Strike shoots none", Scene("Mage", "f", "Quick Wand").cast(0, "Strike", 0, 10).lost(), [60])
    eq("great: two bolts", Scene("Mage", "f", "Quick Wand:2").cast(0, "Fireball", 0, 10, 10, 4).lost(), [160 + 30 + 15])


@check
def spellbook():
    s = Scene("Mage", "f", "Spellbook").cast(0, "Strike", 0, 7)
    eq("1 to 9 burns", (s.lost(), s.e[0].burn_t, s.e[0].chill, s.e[0].stag), ([60], 2, 0, False))
    s = Scene("Mage", "f", "Spellbook").cast(0, "Strike", 0, 12)
    eq("10 to 15 chills", (s.e[0].burn_t, s.e[0].chill, s.e[0].stag), (0, 2, False))
    s = Scene("Mage", "f", "Spellbook").cast(0, "Strike", 0, 16)
    eq("16 and up staggers", (s.e[0].burn_t, s.e[0].chill, s.e[0].stag), (0, 0, True))
    s = Scene("Mage", "f f f", "Spellbook:2").cast(0, "Strike", 0, 12)
    eq("great: the one beside too, with no damage", (s.lost(), [e.chill for e in s.e]), ([60, 0, 0], [2, 2, 0]))


@check
def crystal_staff():
    s = Scene("Mage", "f f", "Crystal Staff").turn("p0").cast(0, "Strike", 0, 10)
    eq("one spark, 0.6 of a Strike", s.lost(), [36, 0])
    s.turn("p0").turn("p0").cast(0, "Strike", 0, 10, 10)
    eq("they wait: two more", s.lost(), [36 + 72, 0])
    for _ in range(6):
        s.turn("p0")
    s.cast(0, "Strike", 0, 10, 10, 10, 10)
    eq("four at the most", s.lost(), [108 + 144, 0])
    G.free_blow(s.dice(10).f, s.p[0], "a card", 1.0, s.e[0])
    eq("a free Strike is a plain bolt and leaves them", s.done().lost(0), [252 + 60])
    s = Scene("Mage", "f", "Crystal Staff:2").turn("p0").cast(0, "Strike", 0, 10, 10)
    eq("great: two every turn", s.lost(), [72])
    for _ in range(6):
        s.turn("p0")
    eq("eight at the most", s.cast(0, "Strike", 0, *[10] * 8).lost(), [72 + 288])


@check
def hymn_book():
    s = Scene("Healer Tank", "f", "Hymn Book")
    s.p[1].hp = 100
    s.cast(0, "Strike", 0, 10)
    eq("the most hurt is healed for as much", (s.lost(), s.p[1].hp), ([60], 160))
    s.p[0].hp = 20
    s.cast(0, "Strike", 0, 4)
    eq("herself too", s.p[0].hp, 50)
    s = Scene("Healer Tank Mage", "f", "Hymn Book:2")
    s.p[0].hp, s.p[1].hp, s.p[2].hp = 120, 100, 80
    eq("great: the two most hurt", [p.hp for p in s.cast(0, "Strike", 0, 10).p], [120, 160, 140])


@check
def bell_mace():
    s = Scene("Healer Tank", "f", "Bell Mace")
    s.p[1].hp = 10
    s.cast(0, "Strike", 0, 4)
    for _ in range(3):
        s.cast(0, "Strike", 0, 10)
    eq("nothing heals yet", s.p[1].hp, 10)
    s.p[1].max_hp = 900
    plain_ = int(G.move("Mend", {}, {}, "Healer")["mult"] * 100 + 0.5)
    s.cast(0, "Mend", "p1")
    eq("the last three go with the mend", s.p[1].hp, 10 + plain_ + 180)
    s.cast(0, "Mend", "p1")
    eq("once", s.p[1].hp, 10 + 2 * plain_ + 180)
    s = Scene("Healer Tank Mage", "f", "Bell Mace:2")
    s.p[0].hp, s.p[1].hp, s.p[2].hp = 100, 20, 60
    eq("great: everyone has all of it", [p.hp for p in s.cast(0, "Strike", 0, 10).cast(0, "Mend", "p1").p], [160, min(200, 20 + plain_ + 60), 120])


@check
def lamp_staff():
    s = Scene("Healer", "f", "Lamp Staff").cast(0, "Strike", 0, 10)
    eq("exposed for 2 turns", (s.lost(), s.e[0].buffet), ([60], 2))
    eq("a graze lands too", Scene("Healer", "f", "Lamp Staff").cast(0, "Strike", 0, 4).e[0].buffet, 2)
    eq("great: its whole row", [e.buffet for e in Scene("Healer", "f f b", "Lamp Staff:2").cast(0, "Strike", 0, 10).e], [2, 2, 0])


@check
def crossbow():
    s = Scene("Ranger", "f f b", "Crossbow").cast(0, "Strike", 0, 10)
    eq("twice the damage, through to the one behind", s.lost(), [200, 0, 200])
    strike = s.move(s.p[0], "Strike")
    eq("not again before it is loaded", G.free(s.p[0], strike), False)
    s.cast(0, "Aimed Shot", 1, 10)
    eq("any other move loads it", G.free(s.p[0], strike), True)
    G.free_blow(s.dice(10).f, s.p[0], "a card", 1.0, s.e[0])
    eq("a free Strike is a plain arrow", s.done().lost(0), [300])
    s = Scene("Ranger", "f b", "Crossbow:2").cast(0, "Strike", 0, 10).cast(0, "Strike", 0, 10)
    eq("great: it loads itself", s.lost(), [400, 400])


@check
def throwing_knives():
    eq("three, a die each, at one after another", Scene("Ranger", "f f", "Throwing Knives").cast(0, "Strike", 0, 10, 4, 10).lost(), [100, 25])
    eq("great: five", Scene("Ranger", "f f", "Throwing Knives:2").cast(0, "Strike", 0, 10, 10, 10, 10, 10).lost(), [150, 100])


@check
def old_rifle():
    s = Scene("Ranger Tank", "f b", "Old Rifle")
    aim(s, 0, "Bite", 1), aim(s, 1, "Shot", 1)
    s.cast(0, "Strike", 0, 10)
    eq("twice the damage", s.lost(), [200, 0])
    eq("and their next blows are at her", [e.intents[0][1] is s.p[0] for e in s.e], [True, True])
    eq("great: three times", Scene("Ranger", "f", "Old Rifle:2").cast(0, "Strike", 0, 10).lost(), [300])


# ---- charms

@check
def long_candle():
    s = Scene("Warrior", "f", "Long Candle")
    s.p[0].hp, s.p[0].mana = 30, 0
    s.foe(0, "Bite", 0, 12, NO_SLIP, 10)
    eq("he would fall: one more turn first, then he does", (s.lost(), s.p[0].hp), ([100], 0))
    s = Scene("Warrior", "f", "Long Candle")
    s.p[0].hp, s.p[0].mana, s.e[0].hp = 30, 0, 50
    s.foe(0, "Bite", 0, 12, NO_SLIP, 10)
    eq("it wins the fight: he stays up", (s.e[0].hp, s.p[0].hp), (0, 1))
    s = Scene("Healer", "f b", "Long Candle")
    s.p[0].hp = 30
    s.foe(1, "Shot", 0, 12, NO_SLIP)
    eq("a Healer mends herself in it, and stays up", s.p[0].hp > 1, True)
    s.p[0].hp = 30
    s.foe(1, "Shot", 0, 12)
    eq("once a fight", s.p[0].hp, 0)
    s = Scene("Warrior", "f", "Long Candle")
    s.p[0].hp, s.p[0].burn_t, s.p[0].burn_d = 40, 1, 60.0
    s.turn("p0")
    eq("a Burn as his turn starts: this is the turn", s.p[0].hp, 1)
    s.ends(0)
    eq("over, he falls", s.p[0].hp, 0)
    s = Scene("Warrior", "f", "Long Candle:2")
    s.p[0].hp, s.p[0].mana, s.p[0].max_mana = 30, 0, 0
    s.foe(0, "Bite", 0, 12, NO_SLIP, 10, NO_SLIP, 10)
    eq("great: two turns", (s.lost(), s.p[0].hp), ([200], 0))


@check
def black_ribbon():
    s = Scene("Tank Mage", "f b", "Black Ribbon")
    s.p[0].mana, s.p[1].hp = 0, 30
    s.foe(1, "Shot", 1, 12, NO_SLIP, 10)
    eq("a friend falls: he acts at once", (s.p[1].hp, sum(s.lost())), (0, 100))
    s = Scene("Tank Mage", "f b", "Black Ribbon:2")
    s.p[0].mana, s.p[0].max_mana, s.p[1].hp = 0, 0, 30
    s.foe(1, "Shot", 1, 12, NO_SLIP, 10, NO_SLIP, 10)
    eq("great: twice", sum(s.lost()), 200)


@check
def red_cord():
    s = Scene("Warrior Mage Tank", "f", "Red Cord")
    s.p[0].hp, s.p[1].hp, s.p[2].hp = 50, 90, 60
    T.sip(s.p[0], s.f)
    eq("what he drinks the most hurt friend has too", [p.hp for p in s.p], [130, 90, 140])
    s.f.state["belt"] = ["Blue Bottle"]
    s.p[0].mana, s.p[1].mana, s.p[2].mana = 5, 50, 20
    T.use(s.p[0], "Blue Bottle", None, s.f)
    eq("mana for whoever has least", [p.mana for p in s.p], [100, 50, 100])
    s = Scene("Warrior Mage Tank", "f", "Red Cord:2")
    s.p[0].hp, s.p[1].hp, s.p[2].hp = 50, 90, 60
    T.sip(s.p[0], s.f)
    eq("great: everyone", [p.hp for p in s.p], [130, 170, 140])


@check
def dancing_shoes():
    s = Scene("Warrior", "f f", "Dancing Shoes")
    s.e[0].hp, s.p[0].mana = 50, 0
    s.cast(0, "Strike", 0, 10, NO_SLIP, 10)
    eq("a kill, and he acts again (the Strike's mana pays for a Sunder)", (s.e[0].hp, s.lost(1)), (0, [150]))
    s = Scene("Warrior Tank", "f f", "Dancing Shoes")
    s.e[0].hp = 50
    s.cast(1, "Strike", 0, 10)
    eq("not at a friend's kill", s.lost(1), [0])
    for step, dice, left in ((1, (NO_SLIP, 10), [0, 0, 50]), (2, (NO_SLIP, 10, NO_SLIP, 10), [0, 0, 0])):
        s = Scene("Warrior", "f f f", "Dancing Shoes:%d" % step)
        s.p[0].mana = s.p[0].max_mana = 0
        for e in s.e:
            e.hp = 50
        s.cast(0, "Strike", 0, 10, *dice)
        eq("once a round; great: at every kill", [e.hp for e in s.e], left)


@check
def grey_cloak():
    s = Scene("Mage Tank", "f b", "Grey Cloak")
    T.starts(s.f)
    eq("nobody may aim at her", [p.name for p in G.seen_only(s.p)], ["Tank"])
    s.cast(0, "Earth Armor", "p1")
    eq("a shield is no attack", [p.name for p in G.seen_only(s.p)], ["Tank"])
    s.cast(0, "Strike", 0, 10)
    eq("until she attacks", [p.name for p in G.seen_only(s.p)], ["Mage", "Tank"])
    s = Scene("Mage Tank", "f b", "Grey Cloak:2")
    T.starts(s.f)
    got = []
    for _ in range(3):
        s.cast(0, "Strike", 0, 10)
        got.append(len(G.seen_only(s.p)))
    eq("great: until her third attack", got, [1, 1, 2])


@check
def glass_ring():
    s = Scene("Tank", "f", "Glass Ring").cast(0, "Strike", 0, 10)
    eq("a hit crits", s.lost(), [150])
    s.cast(0, "Strike", 0, 4)
    eq("a graze stays one", s.lost(), [200])
    s.foe(0, "Bite", 0, 10)
    eq("so do hits on him", s.hurt(), [75])
    s.foe(0, "Bite", 0, 4)
    eq("and grazes stay grazes", s.hurt(), [100])
    s = Scene("Tank", "f", "Glass Ring:2").cast(0, "Strike", 0, 10).foe(0, "Bite", 0, 10)
    eq("great: hits on him are hits", (s.lost(), s.hurt()), ([150], [50]))


@check
def short_wick():
    s = Scene("Mage", "f", "Short Wick")
    u = s.p[0]
    eq("one action more in round 1, and only there", [T.rushes(u, r, s.f) for r in (1, 2, 3)], [1, 0, 0])
    eq("no turn in round 2, and only there", [T.rests(u, r, s.f) for r in (1, 2, 3)], [False, True, False])
    s = Scene("Mage", "f", "Short Wick:2")
    eq("great: the second round is hers again", (T.rushes(s.p[0], 1, s.f), T.rests(s.p[0], 2, s.f)), (1, False))


@check
def war_horn():
    s = Scene("Mage Tank", "f f", "War Horn@1")
    s.p[1].order = 3
    T.starts(s.f)
    eq("he goes before everyone", s.p[1].order > max(u.order for u in s.p[:1] + s.e), True)
    eq("in round 1 even if they caught the band", T.ahead(s.p[1], 1) > 1000, True)
    eq("they all aim at him", [M.pick_target(e, SK["Bite"], s.p, s.rng).name for e in s.e], ["Tank", "Tank"])
    s.turn("p1")
    eq("till his second turn", s.p[1].taunt, 1)
    s.turn("p1")
    eq("and no longer", s.p[1].taunt, 0)
    s = Scene("Tank", "f", "War Horn:2")
    T.starts(s.f)
    eq("great: with a shield", (s.p[0].shield, s.p[0].shield_t, s.p[0].taunt), (70.0, 3, 2))


@check
def empty_cup():
    s = Scene("Warrior", "f", "Empty Cup")
    T.starts(s.f)
    eq("the big move is ready, and no mana", (s.p[0].sigc, s.p[0].mana), (100, 0.0))
    s = Scene("Warrior", "f", "Empty Cup:2")
    T.starts(s.f)
    eq("great: the mana stays", (s.p[0].sigc, s.p[0].mana), (100, 100))


@check
def red_tooth():
    s = Scene("Warrior", "f f", "Red Tooth")
    s.p[0].hp, s.e[0].hp = 100, 50
    s.cast(0, "Strike", 0, 10)
    eq("a kill heals him 0.2 of his health", s.p[0].hp, 140)
    s.e[1].hp, s.e[1].burn_t, s.e[1].burn_d, s.e[1].burn_by = 10, 1, 30.0, 0
    s.turn(1)
    eq("his fire's too", (s.e[1].hp, s.p[0].hp), (0, 180))
    s = Scene("Warrior", "f", "Red Tooth:2")
    s.p[0].hp, s.e[0].hp = 100, 50
    eq("great: twice as much", s.cast(0, "Strike", 0, 10).p[0].hp, 180)


@check
def ember_ring():
    s = Scene("Warrior", "f", "Ember Ring").cast(0, "Strike", 0, 20)
    eq("a crit burns: half of his Power a turn, for 3", (s.e[0].burn_t, s.e[0].burn_d), (3, 50.0))
    s.turn(0)
    eq("it bites", s.lost(), [188 + 50])
    eq("a hit does not", Scene("Warrior", "f", "Ember Ring").cast(0, "Strike", 0, 10).e[0].burn_t, 0)
    eq("great: its whole row", [e.burn_t for e in Scene("Warrior", "f f b", "Ember Ring:2").cast(0, "Strike", 0, 20).e], [3, 3, 0])


@check
def thorn_collar():
    s = Scene("Tank", "f", "Thorn Collar").foe(0, "Bite", 0, 10)
    eq("whoever hits him takes 0.6 of his Power", (s.lost(), s.hurt()), ([60], [50]))
    s.foe(0, "Bite", 0, 4)
    eq("not for a graze", s.lost(), [60])
    s = Scene("Tank", "f", "Thorn Collar:2").foe(0, "Bite", 0, 4).foe(0, "Bite", 0, 1)
    eq("great: for a graze and a miss too", s.lost(), [120])


@check
def lucky_coin():
    eq("a flip more for each fight", Scene("Warrior", "f", "Lucky Coin").p[0].flips, 1)
    eq("great: two", Scene("Warrior", "f", "Lucky Coin:2").p[0].flips, 2)


@check
def iron_boots():
    s = Scene("Mage", "f", "Iron Boots")
    T.starts(s.f)
    eq("a shield of a quarter of her health", (s.p[0].shield, s.p[0].shield_t), (50.0, 99))
    s = Scene("Mage", "f", "Iron Boots:2")
    T.starts(s.f)
    eq("great: of half", s.p[0].shield, 100.0)


@check
def mirror_shard():
    s = Scene("Tank", "f b", "Mirror Shard").foe(0, "Bite", 0, 1, 10)
    eq("it misses him: a free Strike back", (s.lost(), s.hurt()), ([100, 0], [0]))
    s.foe(1, "Shot", 0, 1, 10)
    eq("into the back row too", s.lost(), [100, 100])
    s.foe(0, "Bite", 0, 4)
    eq("a graze is no miss", s.lost(), [100, 100])
    eq("great: at a graze too", Scene("Tank", "f", "Mirror Shard:2").foe(0, "Bite", 0, 4, 10).lost(), [100])


@check
def rice_bowl():
    s = Scene("Warrior", "f", "Rice Bowl")
    s.p[0].mana = 10
    G.event(s.p[0], "guard", G.Blow(s.p[0], None), s.f)
    eq("two turns' Flow more", s.p[0].mana, 30)
    s = Scene("Warrior Mage", "f", "Rice Bowl:2")
    s.p[0].mana = s.p[1].mana = 10
    G.event(s.p[0], "guard", G.Blow(s.p[0], None), s.f)
    eq("great: for everyone", [p.mana for p in s.p], [30, 30])


# ---- bottles

@check
def red_bottle():
    s = Scene("Warrior", "f")
    s.p[0].hp = 20
    T.sip(s.p[0], s.f)
    eq("a potion's four tenths", s.p[0].hp, 100)


@check
def blue_bottle():
    s = Scene("Mage", "f")
    s.f.state["belt"], s.p[0].mana = ["Firepot", "Blue Bottle"], 3
    T.use(s.p[0], "Blue Bottle", None, s.f)
    eq("full of mana, and one bottle less", (s.p[0].mana, s.f.state["belt"]), (100, ["Firepot"]))


@check
def firepot():
    s = Scene("Warrior", "f f b")
    s.f.state["belt"] = ["Firepot"]
    T.use(s.p[0], "Firepot", "front", s.f)
    eq("the whole row burns, 0.6 of his Power for 3 turns", [(e.burn_t, e.burn_d) for e in s.e], [(3, 60.0), (3, 60.0), (0, 0.0)])


@check
def thunder_jar():
    s = Scene("Warrior", "f b b")
    s.f.state["belt"] = ["Thunder Jar"]
    T.use(s.p[0], "Thunder Jar", "back", s.f)
    eq("the whole row staggers", [e.stag for e in s.e], [False, True, True])


@check
def fog_bottle():
    s = Scene("Ranger Tank", "f b")
    s.f.state["belt"] = ["Fog Bottle"]
    aim(s, 1, "Shot", 0)
    T.use(s.p[0], "Fog Bottle", None, s.f)
    eq("an arrow finds the front alone, theirs and hers", ([p.name for p in M.cands(s.e[1], SK["Shot"], s.p)], [e.slot for e in M.cands(s.p[0], SK["Aimed Shot"], s.e)]),
       (["Tank"], [s.e[0].slot]))
    eq("a volley on the back row finds nobody", M.areas(s.e[1], dict(SK["Shot"], target="all", area="back"), s.p)[0], [])
    s.cast(0, "Skyfall", None, 10)
    eq("her rain falls on their front", s.lost()[1], 0)
    s.turn("p0")
    eq("till her next turn", [p.name for p in M.cands(s.e[1], SK["Shot"], s.p)], ["Ranger", "Tank"])


@check
def smelling_salts():
    s = Scene("Warrior Mage", "f")
    s.f.state["belt"], s.p[1].hp = ["Smelling Salts"], 0
    G.fallen(s.p[1], s.e[0], s.f)
    T.use(s.p[0], "Smelling Salts", s.p[1], s.f)
    eq("she stands up with a third", s.p[1].hp, 66)
    s.p[1].hp = 0
    eq("and may fall again", (G.fallen(s.p[1], s.e[0], s.f), s.p[1].gn.get("fell")), (None, True))


# ---- relics

@check
def chiefs_horn():
    s = Scene("Warrior Mage", "f f b", "Chief's Horn")
    T.starts(s.f)
    eq("their front row starts staggered", [e.stag for e in s.e], [True, True, False])


@check
def golems_heart():
    s = Scene("Warrior Mage", "f f b", "Golem's Heart")
    T.starts(s.f)
    eq("their front row starts burning", [(e.burn_t, e.burn_d) for e in s.e], [(3, 60.0), (3, 60.0), (0, 0.0)])


@check
def brutes_fist():
    s = Scene("Warrior Tank", "f", "Brute's Fist").cast(0, "Strike", 0, 4)
    eq("a graze is no hit", s.lost(), [50])
    s.cast(0, "Strike", 0, 10).cast(1, "Strike", 0, 10)
    eq("everyone's first hit crits", s.lost(), [50 + 150 + 150])
    s.cast(0, "Strike", 0, 10)
    eq("the second does not", s.lost(), [350 + 100])


@check
def thorn_rose():
    s = Scene("Healer Tank", "f", "Thorn Rose")
    s.p[1].hp = 190
    s.cast(0, "Mend", "p1")
    eq("what heals too much stands before him, a third of his health at most", (s.p[1].hp, s.p[1].shield, s.p[1].shield_t), (200, 66.0, 2))


@check
def bear_claw():
    s = Scene("Warrior Mage Tank", "f", "Bear Claw").cast(0, "Strike", 0, 20)
    eq("whoever comes next rolls two dice", [p.anthem for p in s.p], [False, True, False])
    s.cast(1, "Strike", 0, 3, 12)
    eq("and keeps the better", s.lost()[0] - 188, 60)


@check
def stone_crown():
    s = Scene("Mage Tank", "f f", "Stone Crown").foe(0, "Bite", 1, 10)
    eq("a small blow is none of its business", s.hurt(), [0, 50])
    s.e[0].power = 80.0
    s.foe(0, "Bite", 1, 10)
    eq("the first that takes a third does nothing", s.hurt(), [0, 50])
    s.foe(0, "Bite", 1, 10)
    eq("the second does", s.hurt(), [0, 130])


@check
def void_eye():
    s = Scene("Tank", "f f", "Void Eye")
    s.dice(17, 4)
    T.rounds(s.f)
    eq("their next dice lie open", [e.fate for e in s.done().e], [17, 4])
    s.foe(0, "Bite", 0).foe(1, "Bite", 0)
    eq("and are the ones they use", s.hurt(), [50 + 25])


# ---- the chest, the belt, the trader (played on the model's own dice: no scene)

BAND = [(0, "Tank"), (1, "Warrior"), (2, "Mage"), (3, "Healer")]


def empty(**x):
    return dict(dict(potions=0, belt=[], relics=[], grown={}), **x)


def rules_of_the_chest():
    rng, kinds, whose = M.Rng(7), {}, {}
    for i in range(3000):
        st = empty(potions=i % 3)
        on = T.chest("fight", [], BAND, st, [], rng)
        eq("three things", len({x["id"] for x in on}), 3)
        ks = [T.ITEMS[x["id"]]["kind"] for x in on]
        eq("one of them is surely no bottle", ks[2] != "bottle", True)
        for x, k in zip(on, ks):
            kinds[k] = kinds.get(k, 0) + 1
            eq("a weapon names its class, a bottle nobody", (x["seat"] is None, k != "weapon" or BAND[x["seat"]][1] == T.ITEMS[x["id"]]["cls"]), (k == "bottle", True))
    n = float(sum(kinds.values()))
    eq("about 30 bottles in 100, and more charms than weapons", (0.27 < kinds["bottle"] / n < 0.33, kinds["charm"] > kinds["weapon"]), (True, True))
    for i in range(1500):
        for kind in ("elite", "mini"):
            on = T.chest(kind, [], BAND, empty(), [], rng)
            eq("three different heroes", len({x["seat"] for x in on}), 3)
            eq("nothing for the belt", {T.ITEMS[x["id"]]["kind"] for x in on} <= ({"weapon"} if kind == "mini" else {"weapon", "charm"}), True)
    # nobody who has a charm is offered one while another has none
    st = empty(grown={s: {"charm": c} for s, c in ((0, "Red Cord"), (1, "Long Candle"), (3, "Rice Bowl"))})
    for i in range(500):
        for x in T.chest("fight", [], BAND, st, ["Lucky Coin", "Firepot"], rng):
            k = T.ITEMS[x["id"]]["kind"]
            if k == "charm":
                whose[x["seat"]] = whose.get(x["seat"], 0) + 1
            eq("nothing the band has, nothing left behind lately", x["id"] in ("Red Cord", "Long Candle", "Rice Bowl", "Lucky Coin", "Firepot"), False)
    eq("the charm is for whoever has none", whose[2] > 10 * sum(v for s, v in whose.items() if s != 2) or len(whose) == 1 or whose[2] == max(whose.values()), True)
    # a class that has all of its own: a charm in place of a weapon
    st = empty(grown={0: {"weapon": "Heavy Mace"}})
    eq("a class's weapons, but the one it has", {x["id"] for i in range(200) for x in T.chest("mini", [], [(0, "Tank")], st, [], rng)} & {
        "Heavy Mace", "Wall Shield", "Grudge Club"}, {"Wall Shield", "Grudge Club"})
    eq("and then a charm", {T.ITEMS[T.chest("mini", [], [(0, "Tank")], st, [], rng)[2]["id"]]["kind"] for i in range(50)}, {"charm"})
    for boss, own in (("Trork Chieftain", "Chief's Horn"), ("Feastmaster", "Feast Bell")):
        for i in range(100):
            on = T.chest("boss", ["Goblin Scrapper", boss], BAND, empty(relics=["Bear Claw"]), [], rng)
            eq("a boss's own is the first of three relics, none twice", (on[0]["id"], len({x["id"] for x in on}), "Bear Claw" in [x["id"] for x in on]), (own, 3, False))
    eq("suits: a charm comes more often for whoever it suits", sum(T.chest("elite", [], [(0, "Tank")], empty(), [], rng)[0]["id"] == "War Horn" for i in range(2000)) > sum(
        T.chest("elite", [], [(0, "Mage")], empty(), [], rng)[0]["id"] == "War Horn" for i in range(2000)), True)


def great_ones():
    rng = M.Rng(11)
    full = {s: {"weapon": w, "charm": c} for (s, _), w, c in zip(BAND, ("Heavy Mace", "Battleaxe", "Quick Wand", "Hymn Book"), ("Iron Boots", "Red Tooth", "Lucky Coin", "Rice Bowl"))}
    for i in range(300):
        for land in (1, 2, 3):
            on = T.chest(("fight", "elite", "mini")[i % 3], [], BAND, empty(grown=copy.deepcopy(full)), [], rng, land)
            great = [x for x in on if x.get("great")]
            eq("nobody has an empty place: from the second land on the last of the three is a great one", (len(great), land == 1 or on[-1] in great), (int(land > 1), True))
            if great:
                eq("of what that hero wears", great[0]["id"] in full[great[0]["seat"]].values(), True)
                eq("a mini-boss's are weapons", i % 3 != 2 or T.ITEMS[great[0]["id"]]["kind"] == "weapon", True)
    n = sum(any(x.get("great") for x in T.chest("fight", [], BAND, empty(grown={0: {"weapon": "Heavy Mace"}}), [], rng, 2)) for _ in range(2000)) / 2000.0
    eq("while there are empty places, about half of the time", abs(n - M.D["RD"]["GREAT"]) < 0.04, True)
    st = empty(grown={0: {"weapon": "Heavy Mace"}})
    eq("taken, it takes nothing's place", (T.put(st, {"id": "Heavy Mace", "seat": 0, "great": 1}, BAND), st["grown"][0]["great"]), (None, ["weapon"]))
    eq("and does not come again", any(x["id"] == "Heavy Mace" for _ in range(300) for x in T.chest("mini", [], [(0, "Tank")], st, [], rng, 3)), False)
    T.put(st, {"id": "Red Tooth", "seat": 0}, BAND)
    eq("a charm beside it leaves it great", st["grown"][0]["great"], ["weapon"])
    eq("another weapon in its place is a plain one", (T.put(st, {"id": "Wall Shield", "seat": 0}, BAND), st["grown"][0]["great"]), ("Heavy Mace", []))


def the_stock():
    rng, new = M.Rng(12), T.stock(0)
    kinds = [T.ITEMS[i]["kind"] for i in new]
    eq("a new player's chests hold ten weapons and ten charms", (kinds.count("weapon"), kinds.count("charm")), (10, 10))
    eq("two weapons for each class", all(sum(T.ITEMS[i].get("cls") == c for i in new) == 2 for c in ("Tank", "Warrior", "Mage", "Healer", "Ranger")), True)
    eq("one more of each after every land, until all are in", ([len(T.stock(n)) for n in (1, 5, 6, 30)]), [22, 30, 31, 31])
    seen = {x["id"] for i in range(1500) for x in T.chest(("fight", "elite", "mini")[i % 3], [], BAND, empty(), [], rng, 1, new) if x["seat"] is not None}
    eq("nothing else lies there", seen <= new, True)
    eq("nor at a trader's", {x["id"] for _ in range(500) for x in T.stall(BAND, empty(), rng, new) if x["seat"] is not None} <= new, True)


def rules_of_the_belt():
    st = empty(potions=2)
    eq("room for one more", (T.room(st), T.instead(st, {"id": "Firepot", "seat": None})), (1, None))
    T.put(st, {"id": "Firepot", "seat": None}, BAND)
    eq("three hang there", (T.belt(st), T.room(st)), (["Red Bottle", "Red Bottle", "Firepot"], 0))
    eq("a fourth takes the place of a red one", (T.put(st, {"id": "Blue Bottle", "seat": None}, BAND), T.belt(st)), ("Red Bottle", ["Red Bottle", "Firepot", "Blue Bottle"]))
    T.put(st, {"id": "Fog Bottle", "seat": None}, BAND)
    eq("and with none left, of the oldest", (T.put(st, {"id": "Thunder Jar", "seat": None}, BAND), T.belt(st)), ("Firepot", ["Blue Bottle", "Fog Bottle", "Thunder Jar"]))
    eq("a charm takes the place of a charm", (T.put(st, {"id": "Red Tooth", "seat": 1}, BAND), T.put(st, {"id": "Glass Ring", "seat": 1}, BAND), st["grown"][1]["charm"]),
       (None, "Red Tooth", "Glass Ring"))
    T.put(st, {"id": "Bear Claw", "seat": None}, BAND), T.put(st, {"id": "Void Eye", "seat": None}, BAND)
    eq("a relic is everybody's; one that is done once lies with the first", ([st["grown"].get(s, {}).get("relics") for s, _ in BAND], st["relics"]),
       ([["Bear Claw", "Void Eye"], ["Bear Claw"], ["Bear Claw"], ["Bear Claw"]], ["Bear Claw", "Void Eye"]))


def journeys():
    import road_d20 as R
    kind = M.written_party("Tank+Warrior+Mage+Healer")

    def won(j):
        """The pack in sight is beaten without a blow (its fight is not what is asked here)."""
        real = M.fight
        M.fight = lambda party, foes, rng, state=None, log=None, ambush=False, met=None, struck=None: dict(
            dict(win=WIN[0], rounds=3, pa=1, ra=0, ea=1, downs=0, rep=0, flips=0, g={}), **HOW)
        try:
            j.arrive(j.may()[0])
        finally:
            M.fight = real
        return j
    WIN, HOW = [True], {}
    j = won(R.Journey(kind, M.Rng(4)))
    c = j.r["chest"]
    eq("a won fight leaves a chest, and the band walks on when it likes", (c["box"], len(c["on"]), j.step), ("wood", 3, "WALK"))
    eq("what else it holds is told", c["holds"], [{"do": "gold", "n": 10}])
    eq("two stars: nobody fell, three rounds", c["stars"], 2)
    gold = j.r["gold"]
    kept = [x["id"] for x in c["on"]]
    while j.stop()["stop"] != "fight":
        j.at += 1
    j._sight()
    won(j)
    eq("it walks on without: ten gold, and a new one", (j.r["gold"] - gold, j.r["left"], j.r["chest"] is not None), (10 + 10, [kept], True))
    eq("nothing of what was left is there again", set(kept) & {x["id"] for x in j.r["chest"]["on"]}, set())
    # stars, and an elite's two
    HOW.update(rounds=4, downs=1, g={"great hit": 2})
    j.ahead = j._pack("elite", find=j._find())
    eq("an iron box stands behind it", j.box(), "iron")
    won(j)
    c = j.r["chest"]
    eq("one star: a great hit alone", (c["stars"], c["take"], len(c["on"])), (1, 2, 3))
    names = [x["id"] for x in c["on"]]
    j.take_thing(1)
    eq("one is taken, and the others still lie there", ([x["id"] for x in j.r["chest"]["on"]], j.r["chest"]["take"]), ([names[0], names[2]], 1))
    gold = j.r["gold"]
    j.go_without()
    eq("ten gold for the one it could still have had", (j.r["gold"] - gold, j.r["left"][-1]), (10, [names[0], names[2]]))
    HOW.clear()
    # a thing taken by the fire lasts through a loss
    j = R.Journey(kind, M.Rng(5))
    j.at = next(i for i, s in enumerate(R.LAND) if s["stop"] == "fight" and R.LAND[i + 1]["day"] != s["day"]) if any(
        s["stop"] == "fight" and R.LAND[i + 1]["day"] != s["day"] for i, s in enumerate(R.LAND[:-1])) else next(i for i, s in enumerate(R.LAND) if s["stop"] == "mini")
    j._sight()
    won(j)
    eq("the fire is lit, the chest lies open", (j.step, j.r["chest"] is not None), ("NIGHT", True))
    i = next(i for i, x in enumerate(j.r["chest"]["on"]) if x["seat"] is not None)
    name, seat = j.r["chest"]["on"][i]["id"], j.r["chest"]["on"][i]["seat"]
    j.take_thing(i)
    kind_ = T.ITEMS[name]["kind"]
    eq("it is worn at once", (j.state["grown"][seat][kind_], j.party[seat].grown[kind_], j.offered()), (name, name, []))
    j.dawn()
    WIN[0] = False
    while j.stop()["stop"] not in ("fight", "boss", "mini"):
        j.at += 1
    j._sight()
    won(j)
    eq("and after a lost fight, at that fire", (j.step, j.fails, j.state["grown"][seat][kind_], j.party[seat].grown.get(kind_), j.r["chest"]), ("NIGHT", 1, name, name, None))
    # the trader
    j.r["gold"] = 200
    eq("two things and two bottles beside his wares", [T.ITEMS[x["id"]]["kind"] in ("weapon", "charm") for x in j.r["stall"]], [True, True, False, False])
    eq("what they cost", [j.cost(i) for i in range(4)], [60, 60, 25, 25])
    one = dict(j.r["stall"][0])
    j.buy_thing(0)
    eq("bought", (j.r["gold"], j.state["grown"][one["seat"]][T.ITEMS[one["id"]]["kind"]], len(j.r["stall"])), (140 + (10 if one["seat"] == seat and T.ITEMS[one["id"]]["kind"] == kind_ else 0),
                                                                                                         one["id"], 3))
    j.r["gold"] = 24
    eq("not without the gold", (j.sells_thing(1), j.sells_thing(2)), ("not enough gold", "not enough gold"))
    # a belt that is full
    j.state.update(potions=1, belt=["Firepot", "Fog Bottle"])
    gold = j.r["gold"]
    j.word({"do": "potion", "n": 2})
    eq("a potion too many comes as gold", (j.state["potions"], j.r["gold"] - gold), (1, 20))
    eq("and he sells none", j.sells("potion"), "the pack is full" if j.r["gold"] >= 30 else "not enough gold")
    # the bell
    j.state["relics"], j.state["food"] = ["Feast Bell"], 1
    j.send(0, "cook")
    WIN[0] = True
    j.dawn()
    ate = []
    for _ in range(3):
        while j.stop()["stop"] != "fight":
            j.at += 1
        j._sight()
        for p in j.party:
            p.hp = 1
        won(j)
        ate.append(j.party[0].hp > 1)
        j.r["today"] = dict(j.r["today"])
    eq("a cooked meal feeds the band after two won fights", ate[:2], [True, True])
    # no chest after the last boss
    j = R.Journey(kind, M.Rng(6))
    j.at = 3 * len(R.LAND) - 1
    j._sight()
    won(j)
    eq("the last boss leaves none", (j.won, j.r["chest"]), (True, None))


def every_thing_has_its_scene():
    names = {fn.__name__ for fn in CHECKS}
    own = {x["id"]: x["id"].lower().replace("'", "").replace(" ", "_") for x in T.DATA["things"]}
    eq("a check for each", sorted(n for i, n in own.items() if n not in names and i != "Feast Bell"), [])
    for cls in M.CLASSES:
        if any(x.get("cls") == cls for x in T.DATA["things"]):
            eq("three weapons for the %s" % cls, len(T.of_kind("weapon", cls)), 3)
    for lv in (1, 15):                  # no text is too long with its number in, for whoever may have it
        for cls in ("Tank", "Warrior", "Mage", "Healer", "Ranger"):
            u = M.hero(cls, lv)
            G.grow(u, {})
            for x in T.DATA["things"]:
                if x.get("cls", cls) == cls:
                    t = T.says(x, u)
                    eq("%s is %d letters long" % (x["id"], len(t)), len(t) <= T.SAY and "{" not in t + T.says(x, u, "more"), True)
                    if "great" in x:
                        t = T.says(x, u, "say", 2)
                        eq("the great %s is %d letters long" % (x["id"], len(t)), len(t) <= T.SAY and "{" not in t + T.says(x, u, "more", 2), True)


PLAIN = [rules_of_the_chest, great_ones, the_stock, rules_of_the_belt, journeys, every_thing_has_its_scene]


def rules():
    """The rules these checks are played by."""
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    M.setting("THINGS", "1")


def run(word=None):
    """Plays every check whose name has the word; (how many held, the lines of those that did not)."""
    import traceback
    was = dict(M.D)
    rules()
    C.DONE[0] = 0
    del C.FAILED[:]
    try:
        for fn in CHECKS + PLAIN:
            if word is None or word in fn.__name__:
                n = len(C.FAILED)
                try:
                    fn()
                except Exception as e:                  # noqa: BLE001 (a check that breaks is a check that fails)
                    line = [t for t in traceback.extract_tb(e.__traceback__) if t.filename.endswith("check_things_d20.py")]
                    C.FAILED.append("broke: %r (line %d)" % (e, line[-1].lineno if line else 0))
                for i in range(n, len(C.FAILED)):
                    C.FAILED[i] = fn.__name__ + ": " + C.FAILED[i]
    finally:
        M.D.clear()
        M.D.update(was)
        M._CH.clear()
        G.forget()
    return C.DONE[0] - len(C.FAILED), list(C.FAILED)


if __name__ == "__main__":
    good, bad = run(sys.argv[1] if len(sys.argv) > 1 else None)
    for line in bad[:60]:
        print("  FAIL", line)
    print("things: %d checks pass, %d fail" % (good, len(bad)))
    sys.exit(bool(bad))
