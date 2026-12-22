#!/usr/bin/env python3
"""Hand-worked checks of growth's second version (GROWTH=2; rules/growth.py, rules/content/growth.json): every part, every
form, every step of every card, on loaded dice. A scene has plain numbers so that a line can be worked out by hand: heroes
of 100 Power (a Mage's and a Healer's 10: their Strike is a bolt of 60) and 100 Magic, 200 health, no flips and no
sidesteps, crits on a 20, and somebody always stands in front (a Tank, if none of them does); enemies of 1000 health, Armour and Ward 12
(so 7 and up hits, 3 to 6 grazes, a spell never misses), Power 50, no weakness. A crit does half as much again (a natural 20
a quarter more on top). The dice are laid out in the order the rules draw them: one too few or one left over fails.

  python3 rules/tools/check_growth_d20.py [a word of the checks' names]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M                   # noqa: E402

G, SK = M.G, M.SK
DONE, FAILED, SEEN = [0], [], set()


class Dice:
    """The dice as laid out: a number is a d20's face, (sides, face) another die's."""
    def __init__(self):
        self.q = []

    def unit(self):
        if not self.q:
            raise AssertionError("one die more was rolled than was laid out")
        x = self.q.pop(0)
        sides, face = x if isinstance(x, tuple) else (20, x)
        return (face - 0.5) / sides

    def pick(self, w):
        raise AssertionError("a pick was drawn")


class Scene:
    """Heroes and enemies on their places. heroes: "Mage Tank"; foes: "f f b F" (front, back, a capital a big one); grow:
    "Meteor, Twin Flame:2" (a form, or a card at a step) for whoever it belongs to."""
    def __init__(self, heroes, foes, grow="", dice=(), **set_):
        SEEN.update(w.split(":")[0].strip() + ":" + (w.split(":") + ["0"])[1] for w in grow.split(",") if w.strip())
        self.log, self.rng = [], Dice()
        self.p, self.e = [], []
        want = [w.strip().split(":") for w in grow.split(",") if w.strip()]
        names = heroes.split()
        self.named = len(names)
        for name in names + ([] if any(M.NUM[n][2] == "front" for n in names) else ["Tank"]):
            u = M.hero(name, 15) if name in M.CLASSES else M.ally(name, 15)
            u.power, u.magic = 10.0 if name in ("Mage", "Healer") else 100.0, 100.0
            u.out, u.inn, u.critpow, u.a["luck"] = 1.0, 1.0, 1.5, 0
            u.max_hp = u.hp = u.base_hp = 200
            u.max_mana = u.base_mana = u.mana = 100
            u.flow, u.armour, u.wardn, u.base_armour, u.base_ward = 10, 12, 12, 12, 12
            u.flips = u.flips_max = u.base_flips = u.sides = u.sides_max = u.base_sides = 0
            if u.hero:
                g = {"forms": {}, "cards": {}, "trophy": None}
                for w in want:
                    x = G.FORMS.get(w[0]) or G.CARDS.get(w[0])
                    if x is None and w[0] not in G.TROPHIES:
                        raise KeyError(w[0])
                    if x is None and name == "Warrior":
                        g["trophy"] = w[0]
                    elif x is not None and x["cls"] == name and "base" in x:
                        g["forms"][x["base"]] = w[0]
                    elif x is not None and x["cls"] == name:
                        g["cards"][w[0]] = int(w[1]) if len(w) > 1 else 1
                u.kit_all = g
                u.grown = g
                G.regrow(u)
                M.restat(u)
                u.kit = [G.move(n, g["forms"], g["cards"], name) if not g["trophy"] or n not in [k["name"] for k in u.kit] else
                         next(k for k in u.kit if k["name"] == n) for n in ["Strike"] + G.spells_of(name)[:-1]]
            self.p.append(u)
        for w in foes.split():
            u = M.Unit("Trork Warrior", M.ENEMIES["Trork Warrior"], 10, 1, 40)
            u.power = u.magic = 50.0
            u.out, u.inn, u.max_hp, u.hp, u.armour, u.wardn = 1.0, 1.0, 1000, 1000, 12, 12
            u.weak = u.resist = ()
            u.rank, u.big, u.t = "front" if w in "fF" else "back", w.isupper(), dict(u.t, undead=False)
            self.e.append(u)
        for i, u in enumerate(self.p + self.e):
            u.slot = i
            mana = u.mana
            u.reset()
            u.mana = mana
            u.team, u.opp = (self.p, self.e) if u.side == 0 else (self.e, self.p)
            u.order = 50 - i
        for u in self.p:
            u.steppers = [p for p in self.p if p.react == "Step In"]
            u.keepers = [p for p in self.p if p.react == "Vigil"]
        self.f = G.Field(self.p, self.e)
        self.res = dict(flips=0, eone=0, erank=0, deg=[[0] * 4, [0] * 4], at=[0, 0], hurt=[0.0, 0.0], lost=[0, 0],
                        power={"Grit": 0, "Onrush": 0, "Draw Deep": 0, "Daybreak": 0}, tr=dict(cowed=0, held=0, stood=0, numb=0),
                        re=dict(side=0, step=0, payback=0, afterglow=0, vigil=0), deeds=set(),
                        st=dict(frozen=0, smite=0, spread=0, fate=0, burn=0, placed=0, dawn=0, jug=0))
        self.res["re"]["raise"] = 0
        for u in self.p + self.e:
            u.f = self.f
        G.field(self.p[0], self.rng, self.log.append, self.res)
        G.fight_starts(self.f)
        G.round_starts(self.f)
        self.rng.q = list(dice)

    def dice(self, *d):
        if self.rng.q:
            raise AssertionError("dice left over: %s" % self.rng.q)
        self.rng.q = list(d)
        return self

    def move(self, u, name):
        return u.sig if u.sig and u.sig["name"] == name else next(k for k in u.kit if k["name"] == name)

    def cast(self, i, name, tgt=None, *dice, used=True):
        """Member i uses a move at an enemy (a number), at some ("all", "front", "back"), or at a member ("p1")."""
        self.dice(*dice)
        M._CLOCK[1] += 1
        u = self.p[i]
        s = self.move(u, name)
        if isinstance(tgt, int):
            tgt = self.e[tgt]
        elif isinstance(tgt, str) and tgt.startswith("p"):
            tgt = self.p[int(tgt[1:])]
        elif tgt in ("all", "front", "back"):
            tgt = [e for e in self.e if e.hp > 0 and (tgt == "all" or G.standing(e) == tgt)]
        elif tgt is None and s["kind"] == "attack":
            tgt = [e for e in self.e if e.hp > 0]
        G.play(u, s, tgt, used, self.f)
        return self.done()

    def foe(self, i, name="Bite", tgt=0, *dice):
        """Enemy i makes this move at member tgt (or at the band: a move on several)."""
        self.dice(*dice)
        M._CLOCK[1] += 1
        e = self.e[i]
        e.intents = [[SK[name], self.p[tgt] if SK[name]["target"] == "one" else None], [SK["Howl"], None]]
        M.enemy_act(e, self.p, self.e, self.rng, self.log.append, self.res)
        G.whole(self.f)
        return self.done()

    def turn(self, u, *dice):
        """A unit's turn starts: its upkeep, and what waits for that."""
        self.dice(*dice)
        M._CLOCK[1] += 1
        u = self.p[int(u[1:])] if isinstance(u, str) else self.e[u]
        mana = u.mana
        M.upkeep(u, self.log.append)
        u.mana = mana
        G.turn_starts(u, self.f)
        return self.done()

    def ends(self, i):
        G.turn_ends(self.p[i], self.f)
        return self.done()

    def round(self):
        M._CLOCK[0] += 1
        G.round_starts(self.f)
        for p in self.p:
            p.stepped = p.paid = p.vigiled = p.stepped2 = p.followed = False
            p.steps_round = 0
        return self

    def done(self):
        if self.rng.q:
            raise AssertionError("dice left over: %s" % self.rng.q)
        return self

    def lost(self, *who):
        """The health each enemy has lost (all of them, or these)."""
        return [e.max_hp - e.hp for e in (self.e if not who else [self.e[i] for i in who])]

    def hurt(self):
        return [p.max_hp - p.hp for p in self.p[:self.named]]


CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


def eq(what, got, want):
    DONE[0] += 1
    if isinstance(want, float) or isinstance(got, float):
        ok = abs(got - want) < 1e-6
    else:
        ok = got == want
    if not ok:
        FAILED.append("%s: %r, not %r" % (what, got, want))


# ---- the Mage

@check
def meteor():
    s = Scene("Mage", "f f b", "Meteor").cast(0, "Fireball", 0)
    eq("nothing on the turn it is cast", s.lost(), [0, 0, 0])
    s.turn("p0", 10)
    eq("1.4 on the one, half on its rank", s.lost(), [140, 70, 0])
    eq("it lays no Burn", [e.burn_t for e in s.e], [0, 0, 0])
    s.turn(0).turn(2)
    eq("the ground burns under their front rank", s.lost(), [180, 70, 0])
    s.turn("p0").turn(1)
    eq("for two of her turns", s.lost(), [180, 110, 0])
    s.turn("p0").turn(1)
    eq("and is out", s.lost(), [180, 110, 0])
    s = Scene("Mage", "f b", "Meteor").cast(0, "Fireball", 0)
    s.e[0].hp = 0
    s.turn("p0", 4)
    eq("its rank is empty: it falls on the other, a graze", s.lost(1), [70])
    eq("and burns there", G.ground_under(s.e[1], "fire") is not None, True)
    s = Scene("Mage Tank", "f f", "Meteor").cast(0, "Fireball", 0)
    s.p[0].hp = 0
    G.fallen(s.p[0], None, s.f)
    eq("lost if she falls first", s.p[0].things, [])


@check
def ember_swarm():
    s = Scene("Mage", "f f", "Ember Swarm").cast(0, "Fireball", 0, 10, 10, 3, 7, 12)
    eq("a pair crits, a 3 grazes, two hit", s.lost(), [60 + 60 + 20 + 40 + 40, 0])
    eq("the pair burns", (s.e[0].burn_t, s.e[0].burn_d), (2, 40.0))
    s = Scene("Mage", "f f", "Ember Swarm").cast(0, "Fireball", 0, 8, 9, 10, 11, 12)
    eq("no pair: no crit, no Burn", (s.lost(), s.e[0].burn_t), ([200, 0], 0))
    s = Scene("Mage", "f f", "Ember Swarm")
    s.e[0].hp = s.e[0].max_hp = 80
    s.cast(0, "Fireball", 0, 8, 9, 10, 11, 12)
    eq("it falls: the rest fly at the next", s.lost(), [80, 120])
    s = Scene("Mage", "f", "Ember Swarm")
    s.p[0].flips = 1
    s.cast(0, "Fireball", 0, 8, 9, 10, 13, 2)
    eq("a flip makes a pair (13 to 8)", (s.lost(), s.p[0].flips), ([60 + 40 + 40 + 60 + 20], 0))


@check
def fire_hawk():
    s = Scene("Mage", "f f", "Fire Hawk").cast(0, "Fireball", 0, 10)
    eq("1.15 and a Burn", (s.lost(), s.e[0].burn_t), ([115, 0], 2))
    s.turn("p0")
    eq("it pecks for half of that and is gone", (s.lost(), s.p[0].things), ([115 + 58, 0], []))
    s = Scene("Mage", "f f b", "Fire Hawk")
    s.e[0].hp = 100
    s.e[1].hp = 50
    s.cast(0, "Fireball", 0, 10, 11, 4)
    eq("each fall sends it on, with a new die", [e.hp for e in s.e], [0, 0, 1000 - 57])
    s = Scene("Mage Tank", "f f", "Fire Hawk").cast(0, "Fireball", 0, 10)
    s.e[0].hp = 10
    s.cast(1, "Strike", 0, 10, 10)
    eq("another's kill does too", s.lost(1), [115])
    eq("and it sits on the next", s.p[0].things[0].body is s.e[1], True)


@check
def ice_coffin():
    s = Scene("Mage Tank", "f f", "Ice Coffin").cast(0, "Frost Bolt", 0, 10).foe(0, "Bite", 1)
    eq("1.1, and its action is lost", (s.lost(), s.hurt()), ([110, 0], [0, 0]))
    s.foe(0, "Bite", 1, 10)
    eq("the next one is not", s.hurt(), [0, 50])
    s = Scene("Mage Tank", "f f", "Ice Coffin").cast(0, "Frost Bolt", 0, 10).cast(1, "Strike", 0, 5)
    eq("a graze leaves the ice whole", (s.lost(0), "frozen" in s.e[0].worn), ([160], True))
    s.cast(1, "Strike", 0, 10)
    eq("the next hit crits and frees it", (s.lost(0), "frozen" in s.e[0].worn), ([310], False))
    s = Scene("Mage", "f", "Ice Coffin").cast(0, "Frost Bolt", 0, 4)
    eq("a graze chills", (s.lost(), s.e[0].chill, "frozen" in s.e[0].worn), ([55], 2, False))
    s = Scene("Mage Tank", "F", "Ice Coffin").cast(0, "Frost Bolt", 0, 10).foe(0, "Bite", 1, 10)
    eq("a big one acts, at 0.7", s.hurt(), [0, 35])
    s.cast(1, "Strike", 0, 10)
    eq("and the next hit crits all the same", s.lost(), [260])


@check
def black_ice():
    s = Scene("Mage Tank", "f f b", "Black Ice").cast(0, "Frost Bolt", 0, 10).foe(1, "Bite", 1, 7)
    eq("a 7 slips", (s.lost(), s.hurt(), s.e[1].skip), ([120, 0, 0], [0, 0], 1))
    s.foe(0, "Bite", 1, 8)
    eq("an 8 does not", s.hurt(), [0, 50])
    s.foe(2, "Shot", 1, 9)
    eq("no ice under the other rank (9 against 12: a hit)", s.hurt(), [0, 110])
    s = Scene("Mage Tank", "F", "Black Ice").cast(0, "Frost Bolt", 0, 10).foe(0, "Bite", 1, 2)
    eq("a big one loses that move alone", (s.hurt(), s.e[0].skip), ([0, 0], 0))


@check
def splinterfrost():
    s = Scene("Mage", "f f b", "Splinterfrost").cast(0, "Frost Bolt", 0, 4)
    eq("a graze chills", (s.lost(), s.e[0].chill), ([75, 0, 0], 2))
    s.cast(0, "Frost Bolt", 0, 10)
    eq("a chilled one shatters over its rank", s.lost(), [225, 150, 0])
    eq("its Chill ends, theirs begins", [e.chill for e in s.e], [0, 2, 0])
    s = Scene("Mage", "f b", "Splinterfrost")
    M.lay(s.p[0], s.e[0], "chill", 2)
    s.cast(0, "Frost Bolt", 0, 10)
    eq("alone in its rank: half again on it", s.lost(), [225, 0])


@check
def slow_fuse():
    s = Scene("Mage Tank", "f f", "Slow Fuse").cast(0, "Explosion", 0).cast(1, "Strike", 0, 10).cast(1, "Strike", 0, 3).cast(1, "Strike", 0, 10)
    s.turn("p0", 10)
    eq("two hits make it 1.6; half beside it", s.lost(), [250 + 160, 80])
    eq("a Burn on both", [e.burn_t for e in s.e], [2, 2])
    s = Scene("Mage Tank", "f f", "Slow Fuse").cast(0, "Explosion", 0)
    s.e[0].hp = 50
    s.cast(1, "Strike", 0, 10, 10)
    eq("its bearer falls: it goes off at once, the half on the rest (one hit: 1.3)", s.lost(1), [65])
    s = Scene("Mage Tank", "f", "Slow Fuse").cast(0, "Explosion", 0)
    for _ in range(5):
        s.cast(1, "Strike", 0, 10)
    s.turn("p0", 10)
    eq("four at the most", s.lost(), [500 + 220])


@check
def up_in_flames():
    s = Scene("Mage", "f f b", "Up in Flames")
    M.lay(s.p[0], s.e[0], "burn", 2)
    s.cast(0, "Explosion", "front", 10)
    eq("two bites at once, half beside it, then the blast", s.lost(), [80 + 80, 40 + 80, 0])
    eq("no new Burn on who burst", [e.burn_t for e in s.e], [0, 2, 0])
    s = Scene("Mage", "f f", "Up in Flames").cast(0, "Explosion", "front", 10)
    eq("nobody burning: a plain Explosion", s.lost(), [80, 80])


@check
def heads_or_tails():
    s = Scene("Mage", "f f b", "Heads or Tails").cast(0, "Explosion", None, 18)
    eq("an 18 in front, its other side, 3, behind; and an Afterglow of half on each", s.lost(), [55 + 28, 55 + 28, 28 + 14])
    s = Scene("Mage", "f f b", "Heads or Tails").cast(0, "Explosion", None, 1)
    eq("a 1 is a 20 in front: crits", s.lost(), [103 + 52, 103 + 52, 28 + 14])
    s = Scene("Mage", "b", "Heads or Tails").cast(0, "Explosion", None, 5)
    eq("one rank left takes the better side, a 16", (s.lost(), s.e[0].burn_t), ([55 + 28], 2))


@check
def obsidian_wall():
    s = Scene("Mage Tank", "f f b", "Obsidian Wall").cast(0, "Lava Wave", None, 10)
    eq("0.4 and a Burn of one turn", (s.lost(), [e.burn_t for e in s.e]), ([40, 40, 40], [1, 1, 1]))
    s.foe(0, "Bite", 1).foe(1, "Sweep", 1)
    eq("two blades do nothing", (s.hurt(), G.things(s.p, "wall")[0].n), ([0, 0], 1))
    s.foe(2, "Shot", 1, 10)
    eq("an arrow flies over it", s.hurt(), [0, 60])
    s.foe(0, "Bite", 1)
    eq("the third breaks it", G.things(s.p, "wall"), [])
    s = Scene("Mage Tank", "F", "Obsidian Wall").cast(0, "Lava Wave", None, 10).foe(0, "Heavy Swing", 1, 10)
    eq("a big one breaks it whole and comes through for half", (s.hurt(), G.things(s.p, "wall")), ([0, 40], []))


@check
def ashfall():
    s = Scene("Mage Tank", "f", "Ashfall").cast(0, "Lava Wave", None, 4)
    eq("0.6 grazed, Burn 3", (s.lost(), s.e[0].burn_t), ([30], 3))
    s.foe(0, "Bite", 1, 15, 3)
    eq("its next roll keeps the lower of two", s.hurt(), [0, 25])
    s.foe(0, "Bite", 1, 15)
    eq("only the next", s.hurt(), [0, 75])


@check
def lava_wolf():
    s = Scene("Mage", "f b", "Lava Wolf").cast(0, "Lava Wave", None, 10)
    s.e[1].hp = 500
    s.turn("p0", 10).turn("p0", 3).turn("p0", 10).turn("p0")
    eq("three bites of 0.8 at the least health", (s.lost(0), s.e[1].hp), ([50], 500 - 80 - 40 - 80))


@check
def landslide():
    s = Scene("Mage Tank", "f f b", "Landslide").cast(0, "Earth Armor", "p1")
    eq("a shield of 1.6", s.p[1].shield, 160.0)
    s.foe(0, "Bite", 1, 10).foe(1, "Bite", 1, 10).turn("p1").turn("p1")
    eq("it stands", (s.p[1].shield, s.lost()), (60.0, [0, 0, 0]))
    s.turn("p1")
    eq("run out: 0.3 of the 100 it took on each in front", (s.lost(), s.p[1].shield), ([30, 30, 0], 0.0))
    s = Scene("Mage Tank", "f f", "Landslide").cast(0, "Earth Armor", "p1")
    s.p[1].shield = 40.0
    s.foe(0, "Bite", 1, 10)
    eq("broken: 0.3 of the 40", (s.lost(), s.hurt()), ([12, 12], [0, 10]))


@check
def standing_stones():
    s = Scene("Mage Tank Healer", "f", "Standing Stones").cast(0, "Earth Armor", "p1")
    eq("a stone for each", [p.shield for p in s.p], [60.0, 120.0, 60.0])
    old = SK["Bite"]
    SK["Bite"] = dict(old, kw="stagger", chance=1.0)
    try:
        s.foe(0, "Bite", 1, 19)
        eq("no Stagger while it holds", (s.p[1].stag, s.p[1].shield), (False, 70.0))
        s.p[1].shield, s.p[1].aegis = 0.0, None
        s.foe(0, "Bite", 1, 19)
        eq("one without it is", s.p[1].stag, True)
    finally:
        SK["Bite"] = old


@check
def stone_fists():
    s = Scene("Mage Tank", "f", "Stone Fists").cast(0, "Earth Armor", "p1").cast(1, "Strike", 0, 7)
    eq("the ally's Strike staggers", (s.lost(), s.e[0].stag), ([100], True))
    s = Scene("Mage Tank", "f", "Stone Fists").cast(0, "Earth Armor", "p1")
    M.lay(s.p[0], s.e[0], "chill", 2)
    s.cast(1, "Strike", 0, 7)
    eq("on another's Chill it crits and ends it", (s.lost(), s.e[0].chill), ([150], 0))


@check
def sinkhole():
    s = Scene("Mage Tank", "f b", "Sinkhole").cast(0, "Black Hole", None, 10)
    eq("1.2, no Buffet, the back one stands in front", (s.lost(), s.e[1].buffet, G.standing(s.e[1])), ([120, 120], 0, "front"))
    s.foe(1, "Shot", 1)
    eq("its next action is the walk back", (s.hurt(), G.standing(s.e[1])), ([0, 0], "back"))
    s.cast(0, "Black Hole", None, 10)
    eq("not moved again so soon", G.standing(s.e[1]), "back")
    s = Scene("Mage Tank", "F", "Sinkhole").cast(0, "Black Hole", None, 10)
    eq("a big one is staggered", s.e[0].stag, True)
    s = Scene("Mage", "f", "")
    M.lay(s.p[0], s.e[0], "burn", 2)
    s.cast(0, "Black Hole", None, 10)
    eq("the plain Black Hole: a Burn bites once at once, no quarter more", (s.lost(), s.e[0].burn_t), ([160], 1))


@check
def hungry_dark():
    s = Scene("Mage", "f f F", "Hungry Dark")
    s.e[0].hp, s.e[1].hp, s.e[2].hp = 360, 380, 300
    s.cast(0, "Black Hole", None, 10)
    eq("under a quarter after the blow: gone; a big one never", [e.hp for e in s.e], [0, 260, 180])
    eq("its next move is weaker", s.e[2].topcut, 0.7)


@check
def weightless():
    s = Scene("Mage Tank", "f b F", "Weightless").cast(0, "Black Hole", None, 10).foe(0, "Bite", 1)
    eq("0.9; a blade's move is lost", (s.lost(), s.hurt()), ([90, 90, 90], [0, 0]))
    s.foe(1, "Shot", 1, 10)
    eq("an arrow is not", s.hurt(), [0, 60])
    s.foe(2, "Bite", 1, 15, 3)
    eq("a big one is clumsy", s.hurt(), [0, 85])
    s.foe(0, "Bite", 1, 10)
    eq("then it stands again", s.hurt(), [0, 135])


@check
def endless_fire():
    s = Scene("Mage Healer", "f", "Endless Fire").cast(0, "Inferno", None, 10)
    s.turn(0).turn(0).turn(0)
    eq("1.3 and a bite each turn, without end", (s.lost(), s.e[0].burn_t), ([130 + 120], 96))
    s.cast(1, "Smite", 0, 10)
    eq("light spends it: four bites", (s.lost(), s.e[0].burn_t), ([250 + int(130 * (1.25 if SK["Smite"]["payoff"] == "burn" else 1.0) + 0.5) + 160], 0))


@check
def home_fire():
    s = Scene("Mage Tank", "f", "Home Fire").cast(0, "Inferno", None, 10)
    s.p[1].hp = 100
    s.turn(0)
    eq("each bite mends the most hurt by as much", (s.lost(), s.p[1].hp), ([140], 140))


@check
def ablaze():
    s = Scene("Mage", "f f", "Ablaze").cast(0, "Inferno", None, 10)
    eq("0.8", s.lost(), [80, 80])
    s.turn("p0").cast(0, "Fireball", 0, 5)
    eq("a spell lands twice, whatever the die", s.lost(0), [80 + 80 + 80])
    s.turn("p0").turn("p0").cast(0, "Fireball", 0, 5)
    eq("on her third turn still", s.lost(0), [400])
    s.turn("p0").cast(0, "Fireball", 0, 5)
    eq("then no more", s.lost(0), [480])


@check
def twin_flame():
    s = Scene("Mage", "f f", "Twin Flame:1").cast(0, "Fireball", 0, 10, 4)
    eq("a second bolt for half at the next, its own die", s.lost(), [160, 40])
    s = Scene("Mage", "f f", "Twin Flame:2").cast(0, "Fireball", 0, 10, 10)
    eq("in full", s.lost(), [160, 160])
    s = Scene("Mage", "f f b", "Twin Flame:3").cast(0, "Fireball", 1, 10, 10, 10)
    eq("a third, for half", s.lost(), [160, 160, 80])
    s = Scene("Mage", "f", "Twin Flame:3").cast(0, "Fireball", 0, 10, 10, 10)
    eq("alone, all at it", s.lost(), [400])
    s = Scene("Mage", "f f b b", "Twin Flame:1, Meteor").cast(0, "Fireball", 0).turn("p0", 10, 10)
    eq("the second meteor falls on the other rank", s.lost(), [140, 70, 70, 35])
    s = Scene("Mage", "f", "Twin Flame:1, Ember Swarm").cast(0, "Fireball", 0, 8, 9, 10, 11, 12, 13, 14)
    eq("seven bolts in one throw", s.lost(), [280])
    s = Scene("Mage", "f", "Twin Flame:3, Ember Swarm").cast(0, "Fireball", 0, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18)
    eq("twelve at step 3, and one Afterglow (the 15: half of 40)", s.lost(), [500])
    s = Scene("Mage", "f f", "Twin Flame:2, Fire Hawk").cast(0, "Fireball", 0, 10, 10)
    eq("two hawks sit", ([th.kind for th in s.p[0].things], s.lost()), (["perch", "perch"], [115, 115]))


@check
def blast():
    s = Scene("Mage", "f f f", "Blast:1").cast(0, "Fireball", 1, 10)
    eq("half on the one beside, off the same die", s.lost(), [0, 160, 80])
    s = Scene("Mage", "f f f b", "Blast:2").cast(0, "Fireball", 1, 10)
    eq("half on its whole rank", (s.lost(), [e.burn_t for e in s.e]), ([80, 160, 80, 0], [0, 2, 0, 0]))
    s = Scene("Mage", "f f f", "Blast:3").cast(0, "Frost Bolt", 1, 10)
    eq("and its status", (s.lost(), [e.chill for e in s.e]), ([70, 140, 70], [2, 2, 2]))
    s = Scene("Mage", "f f b", "Blast:3, Meteor").cast(0, "Fireball", 0).turn("p0", 10)
    eq("a Meteor takes the other rank too, and burns whom it hits", (s.lost(), [e.burn_t for e in s.e]), ([140, 70, 70], [2, 2, 2]))
    eq("the ground burns under both", G.ground_under(s.e[2], "fire") is not None and G.ground_under(s.e[0], "fire") is not None, True)
    s = Scene("Mage", "f f b", "Blast:2, Meteor").cast(0, "Fireball", 0).turn("p0", 10)
    eq("before step 3 it burns nobody", [e.burn_t for e in s.e], [0, 0, 0])
    s = Scene("Mage", "f f", "Blast:3, Ember Swarm").cast(0, "Fireball", 0, 9, 9, 10, 11, 12)
    eq("a pair burns whom it splashes", (s.lost(), s.e[1].burn_t), ([60 * 2 + 120, 30 * 2 + 60], 2))
    s = Scene("Mage", "f f", "Blast:2, Ember Swarm").cast(0, "Fireball", 0, 9, 9, 10, 11, 12)
    eq("only from step 3", s.e[1].burn_t, 0)
    s = Scene("Mage", "f f", "Blast:3, Ice Coffin").cast(0, "Frost Bolt", 0, 10)
    eq("a coffin's cold chills beside it", (s.lost(), s.e[1].chill, "frozen" in s.e[1].worn), ([110, 55], 2, False))
    s = Scene("Mage", "f b", "Blast:2, Black Ice").cast(0, "Frost Bolt", 0, 10)
    eq("the ice reaches the other rank", G.ground_under(s.e[1], "ice") is not None, True)
    s = Scene("Mage", "f f", "Blast:1, Fire Hawk")
    s.e[0].hp = 100
    s.cast(0, "Fireball", 0, 10, 10)
    eq("each dive singes the one beside", s.lost(1), [57 + 115])


@check
def spreading_fire():
    def fall(step, foes="f f f b"):
        s = Scene("Mage Tank", foes, "Spreading Fire:%d" % step)
        M.lay(s.p[0], s.e[0], "burn", 3)
        s.e[0].hp = 10
        s.cast(1, "Strike", 0, 10)
        return [e.burn_t for e in s.e[1:]], s.lost()[1:]
    eq("the next one burns, for as long", fall(1), ([3, 0, 0], [0, 0, 0]))
    eq("its whole rank", fall(2), ([3, 3, 0], [0, 0, 0]))
    eq("and is bitten at once", fall(3), ([2, 2, 0], [40, 40, 0]))
    eq("an empty rank: the other", fall(2, "f b b"), ([3, 3], [0, 0]))
    s = Scene("Mage", "f f", "Spreading Fire:1")
    M.lay(s.p[0], s.e[0], "burn", 1)
    s.e[0].hp = 10
    s.turn(0)
    eq("one that burns to death passes on two turns", (s.e[0].hp, s.e[1].burn_t), (0, 2))
    s = Scene("Mage Tank", "f f", "Spreading Fire:1, Meteor").cast(0, "Fireball", 0).turn("p0", 10)
    s.e[0].hp = 10
    s.cast(1, "Strike", 0, 10)
    eq("burning ground counts as a Burn", s.e[1].burn_t, 2)


@check
def long_burn():
    s = Scene("Mage", "f", "Long Burn:1").cast(0, "Fireball", 0, 10).cast(0, "Fireball", 0, 10)
    eq("a turn longer, one flame", (s.e[0].burn_t, s.e[0].burn_d), (3, 40.0))
    s = Scene("Mage", "f", "Long Burn:2").cast(0, "Fireball", 0, 10).cast(0, "Fireball", 0, 10).cast(0, "Fireball", 0, 10)
    eq("two flames at the most", (s.e[0].burn_t, s.e[0].burn_d), (3, 80.0))
    s = Scene("Mage", "f", "Long Burn:3")
    for _ in range(4):
        s.cast(0, "Fireball", 0, 10)
    eq("three", s.e[0].burn_d, 120.0)
    s = Scene("Mage", "f f", "Long Burn:1, Meteor").cast(0, "Fireball", 0).turn("p0", 10).turn("p0").turn("p0").turn(0)
    eq("her ground burns a turn longer", s.lost(0), [180])
    s = Scene("Mage", "f", "Long Burn:2, Ember Swarm").cast(0, "Fireball", 0, 9, 9, 9, 1, 2)
    eq("each bolt of a pair adds a flame, a turn longer", (s.e[0].burn_t, s.e[0].burn_d), (3, 80.0))


@check
def frozen_die():
    s = Scene("Mage Tank", "f", "Frozen Die:1").cast(0, "Frost Bolt", 0, 10, 3)
    eq("its next die is rolled and seen", s.e[0].fate, 3)
    s.foe(0, "Bite", 1, (4, 1))
    eq("and is its next roll (3, 1 off for the Chill: a miss)", (s.hurt(), s.e[0].fate), ([0, 0], None))
    s = Scene("Mage Tank", "f", "Frozen Die:2").cast(0, "Frost Bolt", 0, 10, 20).cast(0, "Frost Bolt", 0, 3)
    eq("she takes a 20 for her own roll (and its Afterglow); the Chill holds a new one", (s.lost(), s.e[0].fate), ([140 + 263 + 132], 3))
    s = Scene("Mage Tank", "f", "Frozen Die:2").cast(0, "Frost Bolt", 0, 10, 20).cast(1, "Strike", 0, 10)
    eq("an ally may not, yet", (s.lost(), s.e[0].fate), ([240], 20))
    s = Scene("Mage Tank", "f", "Frozen Die:3").cast(0, "Frost Bolt", 0, 10, 20).cast(1, "Strike", 0)
    eq("at step 3 any hero may", (s.lost(), s.e[0].fate), ([140 + 188], None))
    s = Scene("Mage", "f", "Frozen Die:1, Ice Coffin").cast(0, "Frost Bolt", 0, 10, 5)
    eq("a coffin shows its die too", s.e[0].fate, 5)
    s = Scene("Mage", "f f b", "Frozen Die:1, Black Ice").cast(0, "Frost Bolt", 0, 10, 5, 6)
    eq("everyone on the ice shows theirs", [e.fate for e in s.e], [5, 6, None])


@check
def quickstone():
    for step, times, own_ in ((1, 1, 0.0), (2, 2, 0.0), (3, 2, 100.0)):
        s = Scene("Mage Tank", "f", "Quickstone:%d" % step)
        s.p[1].hp = 20
        got = []
        for _ in range(3):
            s.e[0].intents = [[SK["Bite"], s.p[1]]]
            s.p[1].shield, s.p[0].mana = 0.0, 100
            got.append(G.quick(s.p[0], s.p, s.e, {"potions": 0}, False, s.f))
        eq("Earth Armor as the quick action, step %d" % step, (sum(got), s.p[0].shield), (times, own_))
    s = Scene("Mage Tank", "f", "Quickstone:1")
    eq("not when the quick action is spent", G.quick(s.p[0], s.p, s.e, {"potions": 0}, True, s.f), True)


@check
def echo():
    s = Scene("Mage", "f f", "").cast(0, "Fireball", 0, 15)
    eq("Afterglow today: half again on the one it struck", s.lost(), [240, 0])
    s = Scene("Mage", "f f", "Echo:1").cast(0, "Fireball", 0, 15)
    eq("and as much on one it did not", (s.lost(), s.e[1].burn_t), ([240, 80], 0))
    s = Scene("Mage", "f f", "Echo:2").cast(0, "Fireball", 0, 15)
    eq("with its status", s.e[1].burn_t, 2)
    s = Scene("Mage", "f f", "Echo:3").cast(0, "Fireball", 0, 3)
    eq("on a 1, 2 or 3 as well", s.lost(), [80 + 40, 40])
    s = Scene("Mage", "f f", "Echo:2").cast(0, "Fireball", 0, 3)
    eq("not before step 3", s.lost(), [80, 0])


@check
def odds_and_evens():
    s = Scene("Mage", "f f", "Odds and Evens:1").cast(0, "Strike", 0, 10).cast(0, "Strike", 1, 11)
    eq("even burns, odd chills", (s.lost(), [(e.burn_t, e.chill) for e in s.e]), ([60, 60], [(2, 0), (0, 2)]))
    s = Scene("Mage", "f f", "Odds and Evens:1").cast(0, "Strike", 0, 4)
    eq("a graze does neither", s.e[0].burn_t, 0)
    s = Scene("Mage", "f f", "Odds and Evens:2").cast(0, "Strike", 0, 10)
    eq("the one beside gets the other", [(e.burn_t, e.chill) for e in s.e], [(2, 0), (0, 2)])
    s = Scene("Mage", "f f", "Odds and Evens:3").cast(0, "Strike", 0, 10, 10)
    eq("two bolts, the second for half", s.lost(), [60, 30])


@check
def lucky_number():
    s = Scene("Mage Tank", "f f", "Lucky Number:1").cast(0, "Fireball", 0, 9).cast(1, "Strike", 0, 9)
    s.e[1].hp = 100
    eq("the first face is her number; a 9 again calls a bolt that reads it", s.lost(0), [160 + 100 + 80])
    s.foe(0, "Bite", 1, 9)
    eq("an enemy's does not, yet", s.e[1].hp, 100)
    s = Scene("Mage Tank", "f f", "Lucky Number:2").cast(0, "Fireball", 0, 9)
    s.e[1].hp = 100
    s.foe(0, "Bite", 1, 9)
    eq("from step 2 it does, at the least health", s.e[1].hp, 20)
    s.cast(1, "Strike", 0, 10)
    eq("the face beside it does not", s.e[1].hp, 20)
    s = Scene("Mage Tank", "f", "Lucky Number:3").cast(0, "Fireball", 0, 9).cast(1, "Strike", 0, 10)
    eq("from step 3 it does", s.lost(), [160 + 100 + 80])


@check
def overdraw():
    def cast(step, times=1, die=(10,)):
        s = Scene("Mage", "f", "Overdraw:%d" % step)
        for _ in range(times):
            s.p[0].mana = 4
            s.cast(0, "Fireball", 0, *die)
        return s
    s = cast(1)
    eq("6 mana short: 3 health", (s.hurt(), s.p[0].mana, s.lost()), ([3], 0.0, [160]))
    s.p[0].mana = 4
    eq("once a fight", G.blood_price(s.p[0], 10), None)
    eq("then always", cast(2, 2).hurt(), [6])
    s = Scene("Mage", "f", "Overdraw:3")
    s.p[0].mana = 4
    s.cast(0, "Fireball", 0, 4, 12)
    eq("from step 3 it keeps the higher of two", s.lost(), [160])
    s = Scene("Mage", "f", "Overdraw:2")
    s.p[0].mana, s.p[0].hp = 0, 5
    eq("never her last point", G.blood_price(s.p[0], 10), None)


@check
def mage_knots():
    s = Scene("Mage", "f f", "Steam Burst")
    M.lay(s.p[0], s.e[0], "burn", 2)
    M.lay(s.p[0], s.e[0], "chill", 2)
    s.cast(0, "Strike", 0, 10)
    eq("both end, it is hurled behind", (s.e[0].burn_t, s.e[0].chill, G.standing(s.e[0])), (0, 0, "back"))
    s = Scene("Mage", "F", "Steam Burst")
    M.lay(s.p[0], s.e[0], "burn", 2)
    M.lay(s.p[0], s.e[0], "chill", 2)
    s.cast(0, "Strike", 0, 10)
    eq("a big one is staggered", s.e[0].stag, True)
    s = Scene("Mage", "f", "Jackpot, Lucky Number:1").cast(0, "Strike", 0, 9).cast(0, "Fireball", 0, 9, 9)
    eq("her number on her own spell: cast again whole; that brings a bolt, not a third", s.lost(), [60 + 160 + 160 + 80])
    s = Scene("Mage", "f", "Stone Blood, Overdraw:1")
    s.p[0].mana = 0
    s.cast(0, "Fireball", 0, 10)
    eq("5 health paid: a shield of 10", (s.hurt(), s.p[0].shield), ([5], 10.0))


# ---- the Warrior

@check
def rally():
    s = Scene("Warrior Tank", "f").cast(0, "Rally").cast(1, "Strike", 0, 5, (6, 2)).cast(0, "Strike", 0, 5, (6, 1))
    eq("a d6 on each one's rolls (5 and 2 hits, 5 and 1 grazes)", s.lost(), [150])
    s.turn("p0").cast(0, "Strike", 0, 6, (6, 1)).turn("p0").cast(0, "Strike", 0, 6)
    eq("his two turns: this one and the next", s.lost(), [150 + 100 + 50])
    s.turn("p1").turn("p1").cast(1, "Strike", 0, 6, (6, 1)).turn("p1").cast(1, "Strike", 0, 6)
    eq("two of its own for another", s.lost(), [300 + 100 + 50])
    s = Scene("Warrior Tank", "f")
    s.e[0].intents = [[SK["Bite"], s.p[1]]]
    eq("taken as the quick action", (G.quick(s.p[0], s.p, s.e, {"potions": 0}, False, s.f), s.p[0].mana), (True, 92.0))


@check
def avalanche():
    s = Scene("Warrior", "f f b", "Avalanche")
    s.e[0].hp = 100
    s.cast(0, "Heavy Blow", 0, 10)
    eq("the 90 left over strikes the rest of its rank", [e.hp for e in s.e], [0, 910, 1000])
    s = Scene("Warrior", "f b b", "Avalanche")
    s.e[0].hp, s.e[0].shield, s.e[0].shield_t = 100, 20.0, 2
    s.cast(0, "Heavy Blow", 0, 10)
    eq("nobody there: the whole rank behind; a shield counts against it", [e.hp for e in s.e], [0, 930, 930])
    s = Scene("Warrior", "f f", "Avalanche").cast(0, "Heavy Blow", 0, 10)
    eq("no kill: one heavier blow", s.lost(), [190, 0])


@check
def coiled_blow():
    s = Scene("Warrior", "f", "Coiled Blow").cast(0, "Heavy Blow", 0, 10)
    eq("rolled now, nothing dealt", (s.lost(), s.p[0].things[0].n), ([0], 10))
    s.turn("p0")
    eq("it climbs to 13 and falls", (s.lost(), s.p[0].things), ([210], []))
    s = Scene("Warrior", "f", "Coiled Blow").cast(0, "Heavy Blow", 0, 2).turn("p0")
    eq("a 5 would graze: he waits", (s.lost(), s.p[0].things[0].n), ([0], 5))
    s.turn("p0")
    eq("an 8 hits", s.lost(), [210])
    s = Scene("Warrior", "f", "Coiled Blow").cast(0, "Heavy Blow", 0, 18).turn("p0")
    eq("20 at the most, and that is a natural 20", s.lost(), [394])


@check
def rodeo():
    s = Scene("Warrior Tank", "f b", "Rodeo").cast(0, "Heavy Blow", 1, 10).foe(1, "Shot", 1, 15, 5)
    eq("into either rank; its next roll keeps the lower of two", (s.lost(), s.hurt()), ([0, 190], [0, 30]))
    s = Scene("Warrior", "f", "Rodeo").cast(0, "Heavy Blow", 0, 2)
    eq("a miss rides nobody", "clumsy" in s.e[0].worn, False)


@check
def whirlwind():
    s = Scene("Warrior", "f f b", "Whirlwind").cast(0, "Cleave", None, 7, 9, 8)
    eq("9 beats 7: again, on both ranks; 8 does not beat 9", s.lost(), [108, 108, 54])
    s = Scene("Warrior", "f", "Whirlwind").cast(0, "Cleave", None, 7, 8, 9, 10, 11, 12)
    eq("six at the most", s.lost(), [54 * 6])
    s = Scene("Warrior", "f f", "Whirlwind")
    s.p[0].flips = 1
    s.cast(0, "Cleave", None, 8, 5, 3)
    eq("a flip turns the 5 that would stop him into a 16", (s.lost(), s.p[0].flips), ([108, 108], 0))


@check
def red_harvest():
    s = Scene("Warrior Tank", "f f", "Red Harvest").foe(0, "Bite", 1, 10).foe(1, "Bite", 0, 10, 10).cast(0, "Cleave", None, 10)
    eq("each gives half its wound back to whom it hurt", (s.hurt(), s.lost()), ([25, 25], [90, 90]))
    s.cast(0, "Cleave", None, 10)
    eq("once", s.hurt(), [25, 25])
    s = Scene("Warrior Tank", "f", "Red Harvest").foe(0, "Bite", 1, 10).cast(0, "Cleave", None, 4)
    eq("a graze takes nothing", s.hurt(), [0, 50])


@check
def cross_cut():
    s = Scene("Warrior", "f f f", "Cross Cut").cast(0, "Cleave", 1, 10, 10)
    eq("both hit: the second is a crit; a neighbour each", s.lost(), [60, 150, 60])
    s = Scene("Warrior", "f", "Cross Cut").cast(0, "Cleave", 0, 4, 10)
    eq("a graze is no hit for this", s.lost(), [90])


@check
def clash():
    def meet(*dice, foes="f", name="Bite"):
        s = Scene("Warrior Tank", foes, "Clash")
        s.e[0].intents = [[SK[name], s.p[1] if SK[name]["kind"] == "attack" else None]]
        return s.cast(0, "Shatter", 0, *dice)
    s = meet(10, 10)
    eq("a tie is his: a crit", (s.lost(), "void" in s.e[0].worn), ([210], True))
    s.foe(0, "Bite", 1)
    eq("its move comes to nothing", s.hurt(), [0, 0])
    s = meet(9, 10)
    eq("lost: nothing", (s.lost(), "void" in s.e[0].worn), ([0], False))
    eq("an enemy that shows no attack throws no die", meet(3, name="Howl").lost(), [210])
    s = meet(12, 10, foes="F")
    eq("a big one is only weaker", (s.e[0].topcut, "void" in s.e[0].worn), (0.7, False))
    s = Scene("Warrior", "f", "Clash")
    s.e[0].intents, s.p[0].flips = [[SK["Bite"], s.p[0]]], 1
    s.cast(0, "Shatter", 0, 5, 14)
    eq("he may turn his 5 to a 16 once he has seen its 14", (s.lost(), s.p[0].flips), ([210], 0))


@check
def broken_die():
    s = Scene("Warrior", "f", "Broken Die").cast(0, "Shatter", 0, 10).foe(0, "Bite", 0, 20)
    eq("1.3; a 20 on a cracked die is lost", (s.lost(), s.hurt()), ([130], [0]))
    s.foe(0, "Bite", 0, 10).foe(0, "Bite", 0, 11)
    eq("10 is read as ever; the third roll too", s.hurt(), [100])
    s = Scene("Warrior", "F", "Broken Die").cast(0, "Shatter", 0, 10).foe(0, "Bite", 0, 20)
    eq("a big one's grazes", s.hurt(), [25])


@check
def breaking_point():
    s = Scene("Warrior Tank", "f", "Breaking Point")
    M.lay(s.p[1], s.e[0], "burn", 2)
    M.lay(s.p[1], s.e[0], "buffet", 2)
    s.cast(0, "Shatter", 0, 10, (4, 1), 7, (4, 1), 7)
    eq("two ills break, 0.65 each; what they were is over", (s.lost(), G.ills(s.e[0])), ([135 + 65 + 65], set()))
    s = Scene("Warrior", "f", "Breaking Point").cast(0, "Shatter", 0, 12)
    eq("none: its own Stagger stays", (s.lost(), s.e[0].stag), ([135], True))


@check
def war_banner():
    s = Scene("Warrior Tank", "f", "War Banner").cast(0, "Rally").cast(1, "Strike", 0, 5, (6, 2)).turn("p0").cast(1, "Strike", 0, 5, (8, 2))
    s.turn("p0").cast(1, "Strike", 0, 5, (10, 2)).turn("p0").cast(1, "Strike", 0, 5)
    eq("a d6, a d8, a d10, and it is over", (s.lost(), s.p[0].things), ([350], []))


@check
def battle_cry():
    s = Scene("Warrior Tank Mage", "f", "Battle Cry").cast(0, "Rally", None, 10, 10)
    eq("every other one strikes, for 0.6", s.lost(), [60 + 36])


@check
def one_die():
    s = Scene("Warrior Tank", "f", "One Die").cast(0, "Rally", None, 4, 20)
    eq("the better of two lies open", G.things(s.p, "die")[0].n, 20)
    s.cast(1, "Strike", 0).cast(1, "Strike", 0, 10)
    eq("each may take it once", s.lost(), [188 + 100])
    s.turn("p0").turn("p0")
    eq("till his next turn is over", G.things(s.p, "die"), [])


@check
def thunderclap():
    s = Scene("Warrior Mage", "f f b b", "Thunderclap")
    M.lay(s.p[1], s.e[2], "burn", 2)
    s.cast(0, "Sunder", 0, 12)
    eq("it leaps to the burning one", s.lost(), [150, 0, 80, 0])
    eq("the rider on both; the leap reacts: the Burn runs over its rank", ([e.buffet for e in s.e], [e.burn_t for e in s.e]), ([2, 0, 2, 0], [0, 0, 2, 2]))
    s = Scene("Warrior Mage", "f f", "Thunderclap")
    M.lay(s.p[1], s.e[1], "chill", 2)
    s.cast(0, "Sunder", 0, 2)
    eq("a miss leaps all the same (and misses there)", s.lost(), [0, 0])


@check
def stolen_thunder():
    s = Scene("Warrior Tank", "f", "Stolen Thunder")
    s.e[0].intents = [[SK["Heavy Swing"], s.p[1]]]
    s.cast(0, "Sunder", 0, 10).foe(0, "Heavy Swing", 1, 10)
    eq("1.1, and it is left with bare hands", (s.lost(), s.hurt()), ([110], [0, 25]))
    s.dice(10)
    eq("its move is his quick action, free", (G.quick(s.p[0], s.p, s.e, {"potions": 0}, False, s.f), s.p[0].mana, s.done().lost()), (True, 90.0, [270]))
    s = Scene("Warrior Tank", "f b", "Stolen Thunder")
    for name, want in (("Shot", (1.2, "thrown", "one", None)), ("Sweep", (0.9, "thrown", "all", "front")), ("Volley", (0.7, "thrown", "all", "rank")),
                       ("Burst", (0.8, "thrown", "all", "both")), ("Bite", (1.0, None, "one", None))):
        x = G.loot(SK[name])
        eq("a stolen %s" % name, (x["mult"], x["reach"], x["target"], x["area"]), want)
    s.p[1].hp = 20
    s.p[0].gn["loot"] = G.loot(SK["Dark Mend"])
    G.quick(s.p[0], s.p, s.e, {"potions": 0}, False, s.f)
    eq("a Dark Mend mends the most hurt by 1.6 x Power", s.p[1].hp, 180)
    s = Scene("Warrior Tank", "F", "Stolen Thunder")
    s.e[0].intents = [[SK["Crush"], s.p[1]]]
    s.cast(0, "Sunder", 0, 10).foe(0, "Crush", 1, 10)
    eq("a big one keeps it, at 0.7", s.hurt(), [0, 70])


@check
def crackplate():
    s = Scene("Warrior", "f", "Crackplate").cast(0, "Sunder", 0, 10).cast(0, "Strike", 0, 4)
    eq("its Armour is 3 lower: a 4 hits", s.lost(), [260])
    s.foe(0, "Bite", 0, 7)
    eq("his is 1 higher: a 7 grazes", s.hurt(), [25])
    s.cast(0, "Sunder", 0, 10).cast(0, "Sunder", 0, 10)
    eq("two plates; then a Buffet", (s.e[0].gn["bared"], s.e[0].buffet), (6, 2))


@check
def trophy():
    s = Scene("Warrior", "f f", "Trophy")
    s.e[0].hp = 10
    s.cast(0, "Execute", 0, 10)
    eq("he takes its trick", (s.p[0].grown["trophy"], s.lost(1)), ("Trork Warrior", [0]))
    s = Scene("Warrior", "f", "Zombie")
    s.p[0].hp = 30
    s.foe(0, "Bite", 0, 10)
    eq("the Zombie's: once left at 1", s.p[0].hp, 1)
    s.foe(0, "Bite", 0, 10)
    eq("once", s.p[0].hp, 0)
    s = Scene("Warrior", "f f", "Ghoul").cast(0, "Strike", 0, 10).cast(0, "Strike", 1, 10).foe(0, "Heavy Swing", 0, 10)
    eq("the Ghoul's: the first he hits strikes with bare hands", (s.hurt(), "bare" in s.e[1].worn), ([25], False))
    s = Scene("Warrior", "f", "Wolf").turn("p0").cast(0, "Strike", 0, 3, 10).turn("p0").cast(0, "Strike", 0, 3, 10).turn("p0").cast(0, "Strike", 0, 3)
    eq("the Wolf's: two turns of the higher die", s.lost(), [250])
    s = Scene("Warrior", "f", "Trork Warrior").turn("p0").cast(0, "Strike", 0, 3, 10).foe(0, "Bite", 0, 3, 10)
    eq("the Trork Warrior's: his rolls and blows at him", (s.lost(), s.hurt()), ([100], [50]))
    s.turn("p0").turn("p0").foe(0, "Bite", 0, 3, 10)
    eq("for two turns (a 3, and his Payback)", s.hurt(), [75])
    s = Scene("Warrior", "f b", "Skeleton Archer").cast(0, "Strike", 1, 10)
    eq("the Archer's: his Strike reaches any rank", s.lost(), [0, 100])
    s = Scene("Warrior Tank", "f", "Trork Doctor Witch").turn("p0")
    eq("the Witch's: a d4 for the band", [p.d4_owed for p in s.p], [True, True])
    s = Scene("Warrior", "f b", "Aberrant Brute").foe(0, "Bite", 0, 10).foe(0, "Bite", 0, 10).foe(0, "Bite", 0, 10, 10)
    eq("the Brute's: the third hit bursts", s.lost(), [80, 80])
    s = Scene("Warrior", "f", "Trork Chieftain").turn("p0")
    s.cast(0, "Strike", 0, 3)
    s.p[0].hp = 99
    s.turn("p0").cast(0, "Strike", 0, 3, 10)
    eq("the Chieftain's: under half his health", s.lost(), [150])


@check
def old_wounds():
    s = Scene("Warrior Tank", "f", "Old Wounds").turn("p0").cast(1, "Strike", 0, 10).turn("p0").cast(0, "Execute", 0, 10)
    eq("2.8 and 0.4 of what it lost since his last turn began", s.lost(), [100 + 280 + 40])
    s.turn("p0").turn("p0").cast(0, "Execute", 0, 4)
    eq("nothing since: nothing opens", s.lost(), [420 + 140])


@check
def dread():
    s = Scene("Warrior", "f f b F", "Dread")
    s.e[0].hp = 10
    s.cast(0, "Execute", 0, 10, 5, 6)
    eq("a 5 runs, a 6 stays, a big one staggers", ([e.hp for e in s.e], s.e[1].gone, s.e[3].stag), ([0, 0, 1000, 1000], True, True))


@check
def painted_die():
    s = Scene("Warrior", "f f b", "Painted Die:1").cast(0, "Heavy Blow", 0, 5)
    eq("a 5 bursts the ground, a quarter of a full hit", s.lost(), [90 + 45, 45, 0])
    s = Scene("Warrior", "f f", "Painted Die:1").cast(0, "Heavy Blow", 0, 1)
    eq("a miss too", s.lost(), [45, 45])
    s = Scene("Warrior", "f", "Painted Die:1").cast(0, "Heavy Blow", 0, 15)
    eq("a high die does nothing, yet", s.e[0].stag, False)
    s = Scene("Warrior", "f", "Painted Die:2").cast(0, "Heavy Blow", 0, 15)
    eq("from step 2 it staggers", s.e[0].stag, True)
    s = Scene("Warrior", "f", "Painted Die:3").cast(0, "Heavy Blow", 0, 10)
    eq("from step 3 one between gives its mana back", s.p[0].mana, 100.0)


@check
def torn_ground():
    s = Scene("Warrior", "f f b b", "Torn Ground:1").cast(0, "Cleave", None, 10)
    eq("a stone at one behind", s.lost(), [90, 90, 45, 0])
    s = Scene("Warrior", "f f b b", "Torn Ground:2").cast(0, "Cleave", None, 12)
    eq("at the whole rank", (s.lost(), s.e[2].stag), ([90, 90, 45, 45], False))
    s = Scene("Warrior", "f b b", "Torn Ground:3").cast(0, "Cleave", None, 12)
    eq("they stagger where the die alone meets the Ward", [e.stag for e in s.e], [False, True, True])
    s = Scene("Warrior", "f f", "Torn Ground:1").cast(0, "Cleave", None, 10)
    eq("nobody behind: one more on the first", s.lost(), [135, 90])
    s = Scene("Warrior Tank", "f b", "Torn Ground:1, Red Harvest").foe(1, "Shot", 1, 10).cast(0, "Cleave", None, 10)
    eq("a stone harvests too", (s.hurt(), s.lost()), ([0, 30], [90, 45]))
    s = Scene("Warrior", "f b b", "Torn Ground:1, Cross Cut").cast(0, "Cleave", 0, 10, 10)
    eq("Cross Cut: half of each swing", s.lost(), [150, 30 + 45, 0])
    s = Scene("Warrior", "f b b", "Torn Ground:3, Cross Cut").cast(0, "Cleave", 0, 10, 12)
    eq("... on the rank, and it staggers", (s.lost(), [e.stag for e in s.e]), ([150, 75, 75], [False, True, True]))


@check
def aftershock():
    s = Scene("Warrior", "f f", "Aftershock:1").cast(0, "Shatter", 0, 10).turn("p0", 10).turn("p0")
    eq("again next turn, for half", s.lost(), [195, 0])
    s = Scene("Warrior", "f f", "Aftershock:2").cast(0, "Shatter", 0, 10).turn("p0", 10)
    eq("its neighbour as well", s.lost(), [195, 65])
    s = Scene("Warrior", "f f", "Aftershock:3").cast(0, "Shatter", 0, 10).turn("p0", 10).turn("p0", 10).turn("p0", 4).turn("p0")
    eq("for as long as it hits", s.lost(), [130 + 65 + 65 + 33, 65 + 65 + 33])
    s = Scene("Warrior", "f", "Aftershock:1, Broken Die").cast(0, "Shatter", 0, 10).foe(0, "Bite", 0, 15).turn("p0", 10)
    eq("it cracks the die again", s.e[0].worn["cracked"]["x"], 2)


@check
def tag_team():
    def chilled(step):
        s = Scene("Warrior Mage", "f", "Tag Team:%d" % step)
        M.lay(s.p[1], s.e[0], "chill", 2)
        return s.cast(0, "Shatter", 0, 10)
    s = chilled(1)
    eq("an Icebreak costs nothing", (s.lost(), s.p[0].mana, s.e[0].chill, s.p[1].gn.get("owed")), ([195], 100.0, 0, None))
    eq("who chilled it has a d6", chilled(2).p[1].gn.get("owed"), [6])
    eq("the Chill stays", chilled(3).e[0].chill, 2)
    s = Scene("Warrior Tank", "f", "Tag Team:3")
    s.e[0].stag, s.e[0].stag_by = True, 1
    s.cast(0, "Sunder", 0, 12)
    eq("a Topple that keeps the Stagger", (s.e[0].skip, s.e[0].stag), (1, True))
    s.e[0].skip = 0
    s.cast(0, "Sunder", 0, 12, (4, 1))
    eq("not twice before it has acted", s.e[0].skip, 0)


@check
def never_twice():
    s = Scene("Warrior", "f", "Never Twice:1").cast(0, "Strike", 0, 1).cast(0, "Strike", 0, 3)
    eq("a missed 1 turns 1, 2 and 3 to gold: a 3 crits", (s.p[0].gold, s.lost()), ([1, 2, 3], [150]))
    s.cast(0, "Strike", 0, 5)
    eq("a graze turns nothing, yet", s.p[0].gold, [1, 2, 3])
    s = Scene("Warrior", "f", "Never Twice:2").cast(0, "Strike", 0, 5).cast(0, "Strike", 0, 2)
    eq("from step 2 its own face", (s.p[0].gold), [5, 1, 2, 3])
    s.p[0].gold = [1, 2, 3, 4, 5, 6]
    s.e[0].armour = 20
    s.cast(0, "Strike", 0, 9)
    eq("six at the most", s.p[0].gold, [4, 5, 6, 8, 9, 10])
    G.fight_starts(s.f)
    eq("gone with the fight", s.p[0].gold, [])
    s = Scene("Warrior", "f", "Never Twice:3")
    s.p[0].gold = [7]
    G.fight_starts(s.f)
    eq("from step 3 it stays till a camp", s.p[0].gold, [7])


@check
def crowd_pleaser():
    s = Scene("Warrior Tank", "f", "Crowd Pleaser:1").cast(0, "Strike", 0, 20)
    eq("each ally adds a d4", (s.p[0].d4_owed, s.p[1].d4_owed, s.p[0].sigc), (False, True, 0))
    s = Scene("Warrior Tank", "f", "Crowd Pleaser:2").cast(0, "Strike", 0, 20)
    eq("a quarter of a Signature", s.p[0].sigc, 25)
    s = Scene("Warrior Tank", "f f", "Crowd Pleaser:3")
    s.e[0].hp = 10
    s.cast(0, "Strike", 0, 10)
    eq("a kill counts", (s.p[0].sigc, s.p[1].d4_owed), (25, True))
    s = Scene("Warrior Tank", "f f", "Crowd Pleaser:3")
    s.e[0].hp = 10
    s.cast(0, "Strike", 0, 20)
    eq("a crit that kills counts once", s.p[0].sigc, 25)


@check
def riposte():
    s = Scene("Warrior Tank", "f", "").foe(0, "Bite", 1, 4)
    eq("today nobody answers for a neighbour", s.lost(), [0])
    s = Scene("Warrior Tank", "f", "Riposte:1").foe(0, "Bite", 1, 4, 10).foe(0, "Bite", 0, 4, 4)
    eq("Payback for a neighbour, once a round", s.lost(), [100])
    s = Scene("Warrior Tank", "f b", "Riposte:2").foe(0, "Bite", 1, 4, 10).foe(0, "Bite", 0, 4, 4, 10).foe(0, "Bite", 0, 4)
    eq("twice a round", s.lost(), [200, 0])
    s.round().foe(1, "Shot", 0, 4, 4)
    eq("not into the back rank", s.lost(), [200, 0])
    s = Scene("Warrior Tank", "f b", "Riposte:3").foe(1, "Shot", 0, 4, 4, 10)
    eq("until step 3", s.lost(), [0, 100])


@check
def hot_blood():
    for step, kills, more in ((1, 1, 0), (2, 1, 1), (3, 2, 2)):
        s = Scene("Warrior", "f f f", "Hot Blood:%d" % step)
        u = s.p[0]
        u.cp_max, u.cp_uses, got = 1, 0, 0
        for i in range(2):
            felled = u.gn.get("felled", 0)
            if i < kills:
                s.e[i].hp = 10
            M._CLOCK[1] -= 1
            s.cast(0, "Strike", i, 10)
            got += G.more_actions(u, felled)
        eq("an Onrush that fells, step %d: the use is back, so many actions more" % step, (u.cp_uses, got), (1, more))


@check
def last_straw():
    no_slip = (1000, 999)

    def low(step, hp, *dice, grow=""):
        s = Scene("Warrior", "f", "Last Straw:%d%s" % (step, grow))
        s.p[0].hp, s.p[0].mana = hp, 0
        return s.foe(0, "Bite", 0, 10, *dice)
    s = low(1, 120, no_slip, 10)
    eq("brought under half he acts at once", (s.lost(), s.p[0].hp), ([100], 70))
    s.p[0].hp, s.p[0].mana = 120, 0
    s.foe(0, "Bite", 0, 10)
    eq("once a fight", s.lost(), [100])
    eq("not from under half", low(1, 90).lost(), [0])
    s = low(2, 120, no_slip, 10)
    eq("half of what it takes mends him", s.p[0].hp, 120)
    s = low(3, 120, no_slip, 10)
    s.p[0].hp, s.p[0].mana = 60, 0
    s.foe(0, "Bite", 0, 10, no_slip, 10)
    eq("once more under a fifth", (s.lost(), s.p[0].hp), ([200], 60))
    s = low(1, 120, no_slip, 10, no_slip, 10, grow=", Unbroken")
    eq("Unbroken: two actions (the Strike's mana pays for a Sunder)", s.lost(), [250])


@check
def one_two():
    s = Scene("Warrior", "f", "One-Two:1").cast(0, "Heavy Blow", 0, 10).cast(0, "Strike", 0, 10, 10).cast(0, "Strike", 0, 10)
    eq("a Strike after a spell swings twice", s.lost(), [180 + 100 + 50 + 100])
    s = Scene("Warrior", "f", "One-Two:2").cast(0, "Strike", 0, 10).cast(0, "Cleave", None, 10)
    eq("a spell after a Strike costs half", s.p[0].mana, 96.0)
    s = Scene("Warrior", "f", "One-Two:3").cast(0, "Strike", 0, 10).cast(0, "Heavy Blow", 0, 10).cast(0, "Strike", 0, 10, 10)
    s.cast(0, "Heavy Blow", 0, 10)
    eq("the fourth beat crits", s.lost(), [100 + 180 + 150 + 270])


@check
def warrior_knots():
    s = Scene("Warrior", "f f", "Counterweight, Avalanche")
    s.e[0].hp = 100
    s.foe(0, "Bite", 0, 4, 10)
    eq("Payback is his Heavy Blow, in its form", [e.hp for e in s.e], [0, 910])
    s = Scene("Warrior Tank", "f", "Pass It On, Never Twice:1").cast(0, "Strike", 0, 1).cast(1, "Strike", 0, 2)
    eq("his gold faces crit for the band", s.lost(), [150])


# ---- the content, and today's play

def content_checks(classes):
    """Every form and card's step has been in a scene; a growth file with a wrong word is refused; every form is one a hero
    can come by."""
    import copy
    for fid, x in G.FORMS.items():
        if x["cls"] in classes:
            eq("a check for the form %s" % fid, fid + ":0" in SEEN or fid + ":1" in SEEN, True)
    for cid, x in G.CARDS.items():
        if x["cls"] in classes:
            for step in range(1, (1 if "needs" in x else x["cap"]) + 1):
                eq("a check for %s at step %d" % (cid, step), "%s:%d" % (cid, step) in SEEN or ("needs" in x and cid + ":0" in SEEN), True)
    base = {k: v for k, v in G.DATA.items()}

    def refused(what, change):
        d = copy.deepcopy(base)
        change(d)
        eq("refused: " + what, bool(G.errors(d)), True)
    eq("the content itself is accepted", G.errors(base), [])
    refused("an unknown field", lambda d: d["forms"][0]["fields"].update(size=2))
    refused("an unknown verb", lambda d: d["forms"][0].update(rows=[{"when": "hit", "do": [{"verb": "explode"}]}]))
    refused("an argument the verb does not take", lambda d: d["forms"][0].update(rows=[{"when": "hit", "do": [{"verb": "freeze", "x": 2}]}]))
    refused("an unknown status", lambda d: d["forms"][0].update(rows=[{"when": "hit", "do": [{"verb": "status", "s": "sleep"}]}]))
    refused("an unknown moment", lambda d: d["forms"][0].update(rows=[{"when": "never", "do": []}]))
    refused("an unknown condition", lambda d: d["forms"][0].update(rows=[{"when": "hit", "if": {"moon": 1}, "do": []}]))
    refused("an unknown base spell", lambda d: d["forms"][0].update(base="Icicle"))
    refused("an unknown class", lambda d: d["forms"][0].update(cls="Bard"))
    refused("a line too long for a phone", lambda d: d["forms"][0].update(line="x" * (G.LINE + 1)))
    refused("two of one name", lambda d: d["forms"].append(d["forms"][0]))
    refused("a card's step without its words", lambda d: d["cards"][0].update(steps=d["cards"][0]["steps"][:2]))
    refused("a change without a value a step", lambda d: d["cards"][0].update(mods=[{"key": "HELD_DIE", "set": [1]}]))
    refused("a change of nothing known", lambda d: d["cards"][0].update(mods=[{"key": "LUCK", "set": [1, 2, 3]}]))
    refused("a knot of a card there is not", lambda d: d["knots"][0].update(needs=["Nothing"]))


def run(word=None):
    """Plays every check whose name has the word; (how many held, the lines of those that did not)."""
    was = dict(M.D)
    M.setting("SET", "play")
    M.setting("GROWTH", "2")
    DONE[0] = 0
    del FAILED[:]
    try:
        for fn in CHECKS:
            if word is None or word in fn.__name__:
                n = len(FAILED)
                try:
                    fn()
                except Exception as e:                  # noqa: BLE001 (a check that breaks is a check that fails)
                    import traceback
                    FAILED.append("%s broke: %r at %s" % (fn.__name__, e, traceback.extract_tb(e.__traceback__)[-1][:3]))
                    line = [t for t in traceback.extract_tb(e.__traceback__) if t.filename.endswith("check_growth_d20.py")]
                    FAILED[-1] += " (line %d)" % line[1 if len(line) > 1 and line[0].name == "run" else 0].lineno
                for i in range(n, len(FAILED)):
                    FAILED[i] = fn.__name__ + ": " + FAILED[i]
        if word is None:
            content_checks({x["cls"] for x in G.DATA["forms"]})
    finally:
        M.D.clear()
        M.D.update(was)
        M._CH.clear()
        G.forget()
    return DONE[0] - len(FAILED), list(FAILED)


if __name__ == "__main__":
    good, bad = run(sys.argv[1] if len(sys.argv) > 1 else None)
    for line in bad:
        print("  FAIL", line)
    print("growth: %d checks pass, %d fail" % (good, len(bad)))
    sys.exit(bool(bad))
