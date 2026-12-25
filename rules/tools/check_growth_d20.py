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
    "Meteor, Twin Flame:2" (a form, or a card at a step) for whoever it belongs to. (THINGS) "Battleaxe:2, Long Candle@1, Void Eye": a weapon
    for its class (2: the great one), a charm for the hero of that seat (left out: 0), a relic for the band."""
    def __init__(self, heroes, foes, grow="", dice=(), vigil=True):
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
                    if x is None and self.wears(g, name, w[0], w[1:] == ["2"]):
                        continue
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
                had = [k["name"] for k in u.kit]
                u.kit = [G.move(n, g["forms"], g["cards"], name) if not g["trophy"] or n not in [k["name"] for k in u.kit] else
                         next(k for k in u.kit if k["name"] == n) for n in ["Strike"] + G.spells_of(name)[:-1]]
                if M.D["THINGS"]:                                           # and its things on every one of them
                    u.sig = G.move(u.sig["name"], g["forms"], g["cards"], name)
                    M.T.dress(u, M.T.worn(g))
                for n in (k for k in u.kit if k["name"] not in had):       # every spell of the class is in hand here
                    for r in n["ev"]:
                        u.ev.setdefault(r.when, []).append(r)
            self.p.append(u)
        for w in foes.split():
            u = M.Unit("Trork Warrior", M.ENEMIES["Trork Warrior"], 10, 1, 40)
            u.power = u.magic = 50.0
            u.out, u.inn, u.critpow, u.max_hp, u.hp, u.armour, u.wardn = 1.0, 1.0, 1.5, 1000, 1000, 12, 12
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
            u.keepers = [p for p in self.p if p.react == "Vigil"] if vigil else []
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

    def wears(self, g, name, word, great):
        """(THINGS) Is this word a thing? Then whoever is being made has it on, if it is this hero's."""
        thing, _, seat = word.partition("@")
        x = M.T.ITEMS.get(thing) if M.D["THINGS"] else None
        if x is None:
            return False
        if x["kind"] == "relic":
            if x["each"] or not self.p:
                g.setdefault("relics", []).append(thing)
        elif x["cls"] == name if x["kind"] == "weapon" else int(seat or 0) == len(self.p):
            g[x["kind"]] = thing
            g["great"] = g.get("great", []) + [x["kind"]] * great
        return True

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
    eq("1.6 on the one, half on its rank", s.lost(), [160, 80, 0])
    eq("it lays no Burn", [e.burn_t for e in s.e], [0, 0, 0])
    s.turn(0).turn(2)
    eq("the ground burns under their front rank, 0.5", s.lost(), [210, 80, 0])
    s.turn("p0").turn(1)
    eq("for two of her turns", s.lost(), [210, 130, 0])
    s.turn("p0").turn(1)
    eq("and is out", s.lost(), [210, 130, 0])
    s = Scene("Mage", "f b", "Meteor").cast(0, "Fireball", 0)
    s.e[0].hp = 0
    s.turn("p0", 4)
    eq("its rank is empty: it falls on the other, a graze", s.lost(1), [80])
    eq("and burns there", G.ground_under(s.e[1], "fire") is not None, True)
    s = Scene("Mage Tank", "f f", "Meteor").cast(0, "Fireball", 0)
    s.p[0].hp = 0
    G.fallen(s.p[0], None, s.f)
    eq("lost if she falls first", s.p[0].things, [])


@check
def ember_swarm():
    s = Scene("Mage", "f f", "Ember Swarm").cast(0, "Fireball", 0, 10, 10, 3, 7, 12)
    eq("a pair crits, a 3 grazes, two hit", s.lost(), [48 + 48 + 16 + 32 + 32, 0])
    eq("the pair burns", (s.e[0].burn_t, s.e[0].burn_d), (2, 40.0))
    s = Scene("Mage", "f f", "Ember Swarm").cast(0, "Fireball", 0, 8, 9, 10, 11, 12)
    eq("no pair: no crit, no Burn, a Fireball's 1.6 in all", (s.lost(), s.e[0].burn_t), ([160, 0], 0))
    s = Scene("Mage", "f f", "Ember Swarm")
    s.e[0].hp = s.e[0].max_hp = 60
    s.cast(0, "Fireball", 0, 8, 9, 10, 11, 12)
    eq("it falls: the rest fly at the next", s.lost(), [60, 96])
    s = Scene("Mage", "f", "Ember Swarm")
    s.p[0].flips = 1
    s.cast(0, "Fireball", 0, 8, 9, 10, 13, 2)
    eq("a flip makes a pair (13 to 8)", (s.lost(), s.p[0].flips), ([48 + 32 + 32 + 48 + 16], 0))


@check
def fire_hawk():
    s = Scene("Mage", "f f", "Fire Hawk").cast(0, "Fireball", 0, 10)
    eq("a whole Fireball, and it sits", (s.lost(), s.e[0].burn_t, len(s.p[0].things)), ([160, 0], 2, 1))
    s.turn("p0")
    eq("till her next turn", (s.lost(), s.p[0].things), ([160, 0], []))
    s = Scene("Mage", "f f b", "Fire Hawk")
    s.e[0].hp = 100
    s.e[1].hp = 50
    s.cast(0, "Fireball", 0, 10, 11, 4)
    eq("each fall sends it on, with a new die", [e.hp for e in s.e], [0, 0, 1000 - 80])
    s = Scene("Mage Tank", "f f", "Fire Hawk").cast(0, "Fireball", 0, 10)
    s.e[0].hp = 10
    s.cast(1, "Strike", 0, 10, 10)
    eq("another's kill does too", s.lost(1), [160])
    eq("and it sits on the next", s.p[0].things[0].body is s.e[1], True)


@check
def ice_coffin():
    s = Scene("Mage Tank", "f f", "Ice Coffin").cast(0, "Frost Bolt", 0, 10).foe(0, "Bite", 1)
    eq("a whole Frost Bolt, and its action is lost", (s.lost(), s.e[0].chill, s.hurt()), ([140, 0], 2, [0, 0]))
    s.foe(0, "Bite", 1, 10, (4, 1))
    eq("the next one is not", s.hurt(), [0, 50])
    s = Scene("Mage Tank", "f f", "Ice Coffin").cast(0, "Frost Bolt", 0, 10).cast(1, "Strike", 0, 5)
    eq("a graze leaves the ice whole", (s.lost(0), "frozen" in s.e[0].worn), ([190], True))
    s.cast(1, "Strike", 0, 10)
    eq("the next hit crits and frees it", (s.lost(0), "frozen" in s.e[0].worn), ([340], False))
    s = Scene("Mage", "f", "Ice Coffin").cast(0, "Frost Bolt", 0, 4)
    eq("a graze does neither", (s.lost(), s.e[0].chill, "frozen" in s.e[0].worn), ([70], 0, False))
    s = Scene("Mage Tank", "F", "Ice Coffin").cast(0, "Frost Bolt", 0, 10).foe(0, "Bite", 1, 10, (4, 1))
    eq("a big one acts, at 0.7", s.hurt(), [0, 35])
    s.cast(1, "Strike", 0, 10)
    eq("and the next hit crits all the same", s.lost(), [290])


@check
def black_ice():
    s = Scene("Mage Tank", "f f b", "Black Ice").cast(0, "Frost Bolt", 0, 10).foe(1, "Bite", 1, 5)
    eq("a 5 slips: that attack is lost", (s.lost(), s.e[0].chill, s.hurt(), s.e[1].skip), ([140, 0, 0], 2, [0, 0], 0))
    s.foe(1, "Bite", 1, 6)
    eq("a 6 does not", s.hurt(), [0, 25])
    s.foe(2, "Shot", 1, 9)
    eq("no ice under the other rank (9 against 12: a hit)", s.hurt(), [0, 85])
    s = Scene("Mage Tank", "F", "Black Ice").cast(0, "Frost Bolt", 0, 10).foe(0, "Bite", 1, 5, (4, 1))
    eq("a big one slips too", s.hurt(), [0, 0])


@check
def splinterfrost():
    s = Scene("Mage", "f f b", "Splinterfrost").cast(0, "Frost Bolt", 0, 4)
    eq("a graze chills", (s.lost(), s.e[0].chill), ([85, 0, 0], 2))
    s.cast(0, "Frost Bolt", 0, 10)
    eq("a chilled one shatters over its rank", s.lost(), [255, 170, 0])
    eq("its Chill ends, theirs begins", [e.chill for e in s.e], [0, 2, 0])
    s = Scene("Mage", "f b", "Splinterfrost")
    M.lay(s.p[0], s.e[0], "chill", 2)
    s.cast(0, "Frost Bolt", 0, 10)
    eq("alone in its rank: half again on it", s.lost(), [255, 0])


@check
def slow_fuse():
    s = Scene("Mage Tank", "f f", "Slow Fuse").cast(0, "Explosion", 0).cast(1, "Strike", 0, 10).cast(1, "Strike", 0, 3).cast(1, "Strike", 0, 10)
    s.turn("p0", 10)
    eq("two hits make it 1.4; an Explosion's 0.8 of that beside it", s.lost(), [250 + 140, 112])
    eq("a Burn on both", [e.burn_t for e in s.e], [2, 2])
    s = Scene("Mage Tank", "f f", "Slow Fuse").cast(0, "Explosion", 0)
    s.e[0].hp = 50
    s.cast(1, "Strike", 0, 10, 10)
    eq("its bearer falls: it goes off at once, the 0.8 on the rest (one hit: 1.2)", s.lost(1), [96])
    s = Scene("Mage Tank", "f", "Slow Fuse").cast(0, "Explosion", 0)
    for _ in range(5):
        s.cast(1, "Strike", 0, 10)
    s.turn("p0", 10)
    eq("four at the most", s.lost(), [500 + 180])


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
    eq("an 18 in front, its other side, 3, behind; and an Afterglow of half on each", s.lost(), [80 + 40, 80 + 40, 40 + 20])
    s = Scene("Mage", "f f b", "Heads or Tails").cast(0, "Explosion", None, 1)
    eq("a 1 is a 20 in front: crits", s.lost(), [150 + 75, 150 + 75, 40 + 20])
    s = Scene("Mage", "b", "Heads or Tails").cast(0, "Explosion", None, 5)
    eq("one rank left takes the better side, a 16", (s.lost(), s.e[0].burn_t), ([80 + 40], 2))


@check
def obsidian_wall():
    s = Scene("Mage Tank", "f f b", "Obsidian Wall").cast(0, "Lava Wave", None, 10)
    eq("a whole Lava Wave", (s.lost(), [e.burn_t for e in s.e]), ([70, 70, 70], [3, 3, 3]))
    s.foe(0, "Bite", 1)
    eq("a blade does nothing", (s.hurt(), G.things(s.p, "wall")[0].n), ([0, 0], 1))
    s.foe(2, "Shot", 1, 10)
    eq("an arrow flies over it", s.hurt(), [0, 60])
    s.foe(1, "Sweep", 1)
    eq("the second breaks it, and does nothing", (s.hurt(), G.things(s.p, "wall")), ([0, 60], []))
    s = Scene("Mage Tank", "F", "Obsidian Wall").cast(0, "Lava Wave", None, 10).foe(0, "Heavy Swing", 1, 10)
    eq("a big one breaks it whole and comes through for half", (s.hurt(), G.things(s.p, "wall")), ([0, 40], []))


@check
def ashfall():
    s = Scene("Mage Tank", "f", "Ashfall").cast(0, "Lava Wave", None, 4)
    eq("0.7 grazed, Burn 3", (s.lost(), s.e[0].burn_t), ([35], 3))
    s.foe(0, "Bite", 1, 15, 3)
    eq("its next roll keeps the lower of two", s.hurt(), [0, 25])
    s.foe(0, "Bite", 1, 15)
    eq("only the next", s.hurt(), [0, 75])


@check
def lava_wolf():
    s = Scene("Mage", "f b", "Lava Wolf").cast(0, "Lava Wave", None, 10)
    s.e[1].hp = 500
    s.turn("p0", 10).turn("p0", 3).turn("p0", 10).turn("p0")
    eq("three bites of 0.7 at the least health", (s.lost(0), s.e[1].hp), ([70], 500 - 70 - 35 - 70))


@check
def landslide():
    s = Scene("Mage Tank", "f f b", "Landslide").cast(0, "Earth Armor", "p1")
    eq("a shield of 2", s.p[1].shield, 200.0)
    s.foe(0, "Bite", 1, 10).foe(1, "Bite", 1, 10).turn("p1").turn("p1")
    eq("it stands", (s.p[1].shield, s.lost()), (100.0, [0, 0, 0]))
    s.turn("p1")
    eq("run out: 0.3 of the 100 it took on each in front", (s.lost(), s.p[1].shield), ([30, 30, 0], 0.0))
    s = Scene("Mage Tank", "f f", "Landslide").cast(0, "Earth Armor", "p1")
    s.p[1].shield = 40.0
    s.foe(0, "Bite", 1, 10)
    eq("broken: 0.3 of the 40", (s.lost(), s.hurt()), ([12, 12], [0, 10]))


@check
def standing_stones():
    s = Scene("Mage Tank Healer", "f", "Standing Stones").cast(0, "Earth Armor", "p1")
    eq("a stone for each, 0.3 of it for the others", [p.shield for p in s.p], [60.0, 200.0, 60.0])
    old = SK["Bite"]
    SK["Bite"] = dict(old, kw="stagger", chance=1.0)
    try:
        s.foe(0, "Bite", 1, 19)
        eq("no Stagger while it holds", (s.p[1].stag, s.p[1].shield), (False, 150.0))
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
    eq("a whole Black Hole, and the back one stands in front", (s.lost(), s.e[1].buffet, G.standing(s.e[1])), ([120, 120], 2, "front"))
    s.foe(1, "Shot", 1)
    eq("its next action is the walk back", (s.hurt(), G.standing(s.e[1])), ([0, 0], "back"))
    s.cast(0, "Black Hole", None, 10, (4, 1), (4, 1))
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
    s.e[0].hp, s.e[1].hp, s.e[2].hp = 310, 330, 300
    s.cast(0, "Black Hole", None, 10)
    eq("under a fifth after the blow: gone; a big one never", [e.hp for e in s.e], [0, 210, 180])
    eq("its next move is weaker", s.e[2].topcut, 0.7)


@check
def weightless():
    s = Scene("Mage Tank", "f b F", "Weightless").cast(0, "Black Hole", None, 10).foe(0, "Bite", 1)
    eq("1.3; a blade's move is lost", (s.lost(), s.hurt()), ([130, 130, 130], [0, 0]))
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
    eq("1.7 and a bite each turn, without end", (s.lost(), s.e[0].burn_t), ([170 + 120], 96))
    s.cast(1, "Smite", 0, 10)
    eq("light spends it: four bites", (s.lost(), s.e[0].burn_t), ([290 + int(130 * (1.25 if SK["Smite"]["payoff"] == "burn" else 1.0) + 0.5) + 160], 0))


@check
def home_fire():
    s = Scene("Mage Tank", "f", "Home Fire").cast(0, "Inferno", None, 10)
    s.p[1].hp = 100
    s.turn(0)
    eq("each bite mends the most hurt by as much", (s.lost(), s.p[1].hp), ([200], 140))


@check
def ablaze():
    s = Scene("Mage", "f f", "Ablaze").cast(0, "Inferno", None, 10)
    eq("a whole Inferno", s.lost(), [160, 160])
    s.turn("p0").cast(0, "Fireball", 0, 5)
    eq("a spell lands twice, whatever the die", s.lost(0), [160 + 80 + 80])
    s.turn("p0").cast(0, "Fireball", 0, 5)
    eq("on her second turn still", s.lost(0), [480])
    s.turn("p0").cast(0, "Fireball", 0, 5)
    eq("then no more", s.lost(0), [560])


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
    eq("the second meteor falls on the other rank", s.lost(), [160, 80, 80, 40])
    s = Scene("Mage", "f", "Twin Flame:1, Ember Swarm").cast(0, "Fireball", 0, 8, 9, 10, 11, 12, 13, 14)
    eq("seven bolts in one throw", s.lost(), [7 * 32])
    s = Scene("Mage", "f", "Twin Flame:3, Ember Swarm").cast(0, "Fireball", 0, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18)
    eq("twelve at step 3, and one Afterglow (the 15: half of 32)", s.lost(), [12 * 32 + 16])
    s = Scene("Mage", "f f", "Twin Flame:2, Fire Hawk").cast(0, "Fireball", 0, 10, 10)
    eq("two hawks sit", ([th.kind for th in s.p[0].things], s.lost()), (["perch", "perch"], [160, 160]))


@check
def blast():
    s = Scene("Mage", "f f f", "Blast:1").cast(0, "Fireball", 1, 10)
    eq("half on the one beside, off the same die", s.lost(), [0, 160, 80])
    s = Scene("Mage", "f f f b", "Blast:2").cast(0, "Fireball", 1, 10)
    eq("half on its whole rank", (s.lost(), [e.burn_t for e in s.e]), ([80, 160, 80, 0], [0, 2, 0, 0]))
    s = Scene("Mage", "f f f", "Blast:3").cast(0, "Frost Bolt", 1, 10)
    eq("and its status", (s.lost(), [e.chill for e in s.e]), ([70, 140, 70], [2, 2, 2]))
    s = Scene("Mage", "f f b", "Blast:3, Meteor").cast(0, "Fireball", 0).turn("p0", 10)
    eq("a Meteor takes the other rank too, and burns whom it hits", (s.lost(), [e.burn_t for e in s.e]), ([160, 80, 80], [2, 2, 2]))
    eq("the ground burns under both", G.ground_under(s.e[2], "fire") is not None and G.ground_under(s.e[0], "fire") is not None, True)
    s = Scene("Mage", "f f b", "Blast:2, Meteor").cast(0, "Fireball", 0).turn("p0", 10)
    eq("before step 3 it burns nobody", [e.burn_t for e in s.e], [0, 0, 0])
    s = Scene("Mage", "f f", "Blast:3, Ember Swarm").cast(0, "Fireball", 0, 9, 9, 10, 11, 12)
    eq("a pair burns whom it splashes", (s.lost(), s.e[1].burn_t), ([48 * 2 + 32 * 3, 24 * 2 + 16 * 3], 2))
    s = Scene("Mage", "f f", "Blast:2, Ember Swarm").cast(0, "Fireball", 0, 9, 9, 10, 11, 12)
    eq("only from step 3", s.e[1].burn_t, 0)
    s = Scene("Mage", "f f", "Blast:3, Ice Coffin").cast(0, "Frost Bolt", 0, 10)
    eq("a coffin's cold chills beside it", (s.lost(), s.e[1].chill, "frozen" in s.e[1].worn), ([140, 70], 2, False))
    s = Scene("Mage", "f b", "Blast:2, Black Ice").cast(0, "Frost Bolt", 0, 10)
    eq("the ice reaches the other rank", G.ground_under(s.e[1], "ice") is not None, True)
    s = Scene("Mage", "f f", "Blast:1, Fire Hawk")
    s.e[0].hp = 100
    s.cast(0, "Fireball", 0, 10, 10)
    eq("each dive singes the one beside", s.lost(1), [80 + 160])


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
    eq("her ground burns a turn longer", s.lost(0), [210])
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
    eq("the 100 left over strikes the rest of its rank", [e.hp for e in s.e], [0, 900, 1000])
    s = Scene("Warrior", "f b b", "Avalanche")
    s.e[0].hp, s.e[0].shield, s.e[0].shield_t = 100, 20.0, 2
    s.cast(0, "Heavy Blow", 0, 10)
    eq("nobody there: the whole rank behind; a shield counts against it", [e.hp for e in s.e], [0, 920, 920])
    s = Scene("Warrior", "f f", "Avalanche").cast(0, "Heavy Blow", 0, 10)
    eq("no kill: one heavier blow", s.lost(), [200, 0])


@check
def coiled_blow():
    s = Scene("Warrior", "f", "Coiled Blow").cast(0, "Heavy Blow", 0, 10)
    eq("rolled now, nothing dealt", (s.lost(), s.p[0].things[0].n), ([0], 10))
    s.turn("p0")
    eq("it climbs to 13 and falls", (s.lost(), s.p[0].things), ([220], []))
    s = Scene("Warrior", "f", "Coiled Blow").cast(0, "Heavy Blow", 0, 2).turn("p0")
    eq("a 5 would graze: he waits", (s.lost(), s.p[0].things[0].n), ([0], 5))
    s.turn("p0")
    eq("an 8 hits", s.lost(), [220])
    s = Scene("Warrior", "f", "Coiled Blow").cast(0, "Heavy Blow", 0, 18).turn("p0")
    eq("20 at the most, and that is a natural 20", s.lost(), [413])


@check
def rodeo():
    s = Scene("Warrior Tank", "f b", "Rodeo").cast(0, "Heavy Blow", 1, 10).foe(1, "Shot", 1, 15, 5)
    eq("into either rank; its next roll keeps the lower of two", (s.lost(), s.hurt()), ([0, 180], [0, 30]))
    s = Scene("Warrior", "f", "Rodeo").cast(0, "Heavy Blow", 0, 2)
    eq("a miss rides nobody", "clumsy" in s.e[0].worn, False)


@check
def whirlwind():
    s = Scene("Warrior", "f f b", "Whirlwind").cast(0, "Cleave", None, 7, 9, 8)
    eq("a whole Cleave; 9 beats 7: again, 0.4 of it on both ranks; 8 does not beat 9", s.lost(), [126, 126, 36])
    s = Scene("Warrior", "f", "Whirlwind").cast(0, "Cleave", None, 7, 8, 9, 10, 11, 12)
    eq("six at the most", s.lost(), [90 + 36 * 5])
    s = Scene("Warrior", "f f", "Whirlwind")
    s.p[0].flips = 1
    s.cast(0, "Cleave", None, 8, 5, 3)
    eq("a flip turns the 5 that would stop him into a 16", (s.lost(), s.p[0].flips), ([126, 126], 0))


@check
def red_harvest():
    s = Scene("Warrior Tank", "f f", "Red Harvest").foe(0, "Bite", 1, 10).foe(1, "Bite", 0, 10, 10).cast(0, "Cleave", None, 10)
    eq("each gives half its wound back to whom it hurt", (s.hurt(), s.lost()), ([25, 25], [90, 90]))
    s.p[1].hp = 100
    s.cast(0, "Cleave", None, 10)
    eq("once", s.hurt(), [25, 100])
    s = Scene("Warrior Tank", "f", "Red Harvest").foe(0, "Bite", 1, 10).cast(0, "Cleave", None, 4)
    eq("a graze takes nothing", s.hurt(), [0, 50])


@check
def cross_cut():
    s = Scene("Warrior", "f f f", "Cross Cut").cast(0, "Cleave", 1, 10, 10)
    eq("both hit: the second is a crit; a neighbour each", s.lost(), [50, 125, 50])
    s = Scene("Warrior", "f", "Cross Cut").cast(0, "Cleave", 0, 4, 10)
    eq("a graze is no hit for this", s.lost(), [75])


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
    eq("the next is read as ever", s.hurt(), [100])
    s = Scene("Warrior", "F", "Broken Die").cast(0, "Shatter", 0, 10).foe(0, "Bite", 0, 20)
    eq("a big one's grazes", s.hurt(), [25])


@check
def breaking_point():
    s = Scene("Warrior Tank", "f", "Breaking Point")
    M.lay(s.p[1], s.e[0], "burn", 2)
    M.lay(s.p[1], s.e[0], "buffet", 2)
    s.cast(0, "Shatter", 0, 10, (4, 1), 7, (4, 1), 7)
    eq("two ills break, 0.8 each; what they were is over", (s.lost(), G.ills(s.e[0])), ([135 + 80 + 80], set()))
    s = Scene("Warrior", "f", "Breaking Point").cast(0, "Shatter", 0, 12)
    eq("none: its own Stagger stays", (s.lost(), s.e[0].stag), ([135], True))


@check
def war_banner():
    s = Scene("Warrior Tank", "f", "War Banner").cast(0, "Rally").cast(1, "Strike", 0, 5, (6, 2)).turn("p0").cast(1, "Strike", 0, 5, (8, 2))
    s.turn("p0").cast(1, "Strike", 0, 5)
    eq("a d6, a d8, and it is over", (s.lost(), s.p[0].things), ([250], []))


@check
def battle_cry():
    s = Scene("Warrior Tank Mage", "f", "Battle Cry").cast(0, "Rally", None, 10, 10)
    eq("every other one strikes", s.lost(), [100 + 60])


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
    eq("it leaps to the burning one", s.lost(), [150, 0, 90, 0])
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
    eq("a whole Sunder, and it is left with bare hands", (s.lost(), s.hurt()), ([150], [0, 25]))
    s.dice(10)
    eq("its move is his quick action, free", (G.quick(s.p[0], s.p, s.e, {"potions": 0}, False, s.f), s.p[0].mana, s.done().lost()), (True, 90.0, [310]))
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
    eq("3.2 and a quarter of what it lost since his last turn began", s.lost(), [100 + 320 + 25])
    s.turn("p0").turn("p0").cast(0, "Execute", 0, 4)
    eq("nothing since: nothing opens", s.lost(), [445 + 160])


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
    eq("Cross Cut: half of each swing (50, and a crit's 75)", s.lost(), [125, 25 + 38, 0])
    s = Scene("Warrior", "f b b", "Torn Ground:3, Cross Cut").cast(0, "Cleave", 0, 10, 12)
    eq("... on the rank, and it staggers", (s.lost(), [e.stag for e in s.e]), ([125, 63, 63], [False, True, True]))


@check
def aftershock():
    s = Scene("Warrior", "f f", "Aftershock:1").cast(0, "Shatter", 0, 10).turn("p0", 10).turn("p0")
    eq("again next turn, for half", s.lost(), [195, 0])
    s = Scene("Warrior", "f f", "Aftershock:2").cast(0, "Shatter", 0, 10).turn("p0", 10)
    eq("its neighbour as well", s.lost(), [195, 65])
    s = Scene("Warrior", "f f", "Aftershock:3").cast(0, "Shatter", 0, 10).turn("p0", 10).turn("p0", 10).turn("p0", 4).turn("p0")
    eq("for as long as it hits", s.lost(), [130 + 65 + 65 + 33, 65 + 65 + 33])
    s = Scene("Warrior", "f", "Aftershock:1, Broken Die").cast(0, "Shatter", 0, 10).foe(0, "Bite", 0, 15).turn("p0", 10)
    eq("it cracks the die again", s.e[0].worn["cracked"]["x"], 1)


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
    eq("Payback is his Heavy Blow, in its form", [e.hp for e in s.e], [0, 900])
    s = Scene("Warrior Tank", "f", "Pass It On, Never Twice:1").cast(0, "Strike", 0, 1).cast(1, "Strike", 0, 2)
    eq("his gold faces crit for the band", s.lost(), [150])


# ---- the Tank

@check
def tank_base():
    s = Scene("Tank Mage", "b f", "").cast(0, "Taunt").foe(0, "Shot", 1, 15, 5)
    eq("Taunt: a blow at one comes at him, the lower die", s.hurt(), [30, 0])
    s.turn("p0").foe(0, "Shot", 1, 10)
    eq("till his next turn", s.hurt(), [30, 60])
    s = Scene("Tank Mage", "f b", "").cast(0, "Hold the Line", None, 9).foe(0, "Bite", 0, 9).foe(1, "Shot", 1, 9)
    eq("Hold the Line: a 9 shuts 1 to 9 for the band", s.hurt(), [0, 0])
    s.foe(0, "Bite", 0, 10)
    eq("a 10 beats it", s.hurt(), [50, 0])
    s.turn("p0").foe(0, "Bite", 0, 9)
    eq("till his next turn", s.hurt(), [100, 0])
    s = Scene("Tank", "f", "")
    s.p[0].flips = 1
    s.cast(0, "Hold the Line", None, 5)
    eq("he turns a 5 to a 16", s.p[0].things[0].n, 16)
    s = Scene("Tank Mage Warrior", "f b", "").cast(0, "Bastion").foe(1, "Shot", 1, 19).foe(0, "Sweep", 0, 10, 10)
    eq("Bastion: only a 20 gets through to him; a rank's others are struck", s.hurt(), [0, 0, 45])
    s.foe(1, "Shot", 1, 20)
    eq("a 20 does", s.hurt(), [113, 0, 45])


@check
def battering_ram():
    s = Scene("Tank", "f f", "Battering Ram").cast(0, "Shield Bash", 0, 12)
    eq("thrown into the back rank", (s.lost(), G.standing(s.e[0]), s.e[0].stag), ([130, 0], "back", False))
    s.foe(0, "Bite", 0)
    eq("it walks back", (s.hurt(), G.standing(s.e[0])), ([0], "front"))
    s.cast(0, "Shield Bash", 0, 12)
    eq("moved too lately: staggered", (G.standing(s.e[0]), s.e[0].stag), ("front", True))
    s = Scene("Tank", "f b", "Battering Ram").cast(0, "Shield Bash", 0, 12)
    eq("the last one in front: staggered", (G.standing(s.e[0]), s.e[0].stag), ("front", True))
    s = Scene("Tank", "f f", "Battering Ram").cast(0, "Shield Bash", 0, 11)
    eq("an 11 hits but does not meet the Ward", (s.lost(), G.standing(s.e[0])), ([130, 0], "front"))
    s = Scene("Tank", "F f", "Battering Ram").cast(0, "Shield Bash", 0, 12)
    eq("a big one: staggered", (G.standing(s.e[0]), s.e[0].stag), ("front", True))


@check
def body_shield():
    s = Scene("Tank", "f f", "Body Shield").cast(0, "Shield Bash", 0, 12).foe(1, "Bite", 0, 10)
    eq("the next blow at him strikes the held one, for half", (s.lost(), s.hurt()), ([125, 0], [0]))
    s.foe(1, "Bite", 0, 10)
    eq("then he has let go", s.hurt(), [50])
    s = Scene("Tank", "F f", "Body Shield").cast(0, "Shield Bash", 0, 12)
    eq("a big one is not held", s.p[0].things, [])


@check
def shield_throw():
    s = Scene("Tank Mage", "f b", "Shield Throw").cast(0, "Shield Bash", 0, 10, 10)
    eq("two in any rank; 0.06 of his health round a friend", (s.lost(), [p.shield for p in s.p]), ([60, 60], [0.0, 12.0]))
    s = Scene("Tank", "f", "Shield Throw").cast(0, "Shield Bash", 0, 10, 12)
    eq("a lone one twice, and staggered", (s.lost(), s.e[0].stag), ([120], True))


@check
def red_rag():
    s = Scene("Tank Mage", "f b F", "Red Rag").cast(0, "Taunt", None, 15, 10, 15, 4)
    eq("they strike at once, half a blow, the lower die", s.hurt(), [25 + 13, 0])
    eq("that was their next action; a big one is taunted", ([e.skip for e in s.e], s.p[0].taunt), ([1, 1, 0], 1))
    s.cast(0, "Taunt")
    eq("nobody comes twice", s.hurt(), [38, 0])


@check
def laughing_stock():
    s = Scene("Tank", "f f", "Laughing Stock").cast(0, "Taunt").foe(0, "Bite", 0, 15, 2).foe(1, "Bite", 0, 15, 4)
    eq("a miss at him staggers, a graze does not", [e.stag for e in s.e], [True, False])


@check
def leap_behind():
    s = Scene("Tank Warrior Mage", "f f", "Leap Behind").cast(0, "Taunt")
    eq("a d4 for the others", [p.d4_owed for p in s.p], [False, True, True])
    s.foe(0, "Sweep", 0, 10)
    eq("a sweep passes him, and he steps in for nobody", s.hurt(), [0, 45, 0])
    s.foe(1, "Bite", 1, 10, 8)
    eq("a blow at one turns to him", s.hurt(), [50, 45, 0])
    s.turn("p0")
    eq("he runs home", G.standing(s.p[0]), "front")


@check
def beat_that():
    s = Scene("Tank", "f", "Beat That").cast(0, "Bulwark").foe(0, "Bite", 0, 8)
    eq("0.4 of his health; the first die is read as usual", s.p[0].shield, 30.0)
    s.foe(0, "Bite", 0, 8)
    eq("the next must beat it", s.p[0].shield, 30.0)
    s.foe(0, "Bite", 0, 9)
    eq("a 9 does", s.hurt(), [20])


@check
def living_stone():
    s = Scene("Tank", "f", "Living Stone").cast(0, "Bulwark")
    got = [s.p[0].shield]
    for _ in range(4):
        got.append(s.turn("p0").p[0].shield)
    eq("it grows by 0.15, to 0.7", got, [80.0, 110.0, 140.0, 140.0, 140.0])
    s.p[0].shield = 10.0
    s.cast(0, "Bulwark")
    eq("cast again: back at 0.4", s.p[0].shield, 80.0)


@check
def wide_shield():
    s = Scene("Tank Mage", "b f", "Wide Shield").cast(0, "Bulwark").foe(0, "Shot", 1, 10).foe(0, "Shot", 0, 10)
    eq("80 before the whole band", s.hurt(), [40, 0])
    s = Scene("Tank Mage", "b f", "Wide Shield").cast(0, "Bulwark").turn("p0").foe(0, "Shot", 1, 10)
    eq("till his next turn", s.hurt(), [0, 60])


@check
def tremor():
    s = Scene("Tank", "f b", "Tremor").cast(0, "Slam", None, 12)
    eq("both ranks, 0.4 of it behind, no Stagger there", (s.lost(), [e.stag for e in s.e]), ([60, 24], [True, False]))
    s = Scene("Tank", "F", "Tremor")
    it = [SK["Earthsplitter"], None]
    s.e[0].intents, s.e[0].omen_state = [it], {id(it): dict(pips=5, brace=5, wind=1, broken=False)}
    s.cast(0, "Slam", None, 10)
    eq("a told blow loses two", s.e[0].omen_state[id(it)]["pips"], 3)


@check
def upheaval():
    s = Scene("Tank", "f b", "Upheaval").cast(0, "Slam", None, 12)
    eq("they change places", (s.lost(), [G.standing(e) for e in s.e]), ([90, 0], ["back", "front"]))
    s.foe(1, "Shot", 0, 10, 4)
    eq("the one from behind acts, at the lower die", s.hurt(), [30])
    s.foe(0, "Bite", 0)
    eq("the thrown one walks home, the other steps back", (s.hurt(), [G.standing(e) for e in s.e]), ([30], ["front", "back"]))
    s = Scene("Tank", "f", "Upheaval").cast(0, "Slam", None, 12)
    eq("nobody behind, nobody beside: staggered", s.e[0].stag, True)


@check
def broken_ground():
    s = Scene("Tank", "f F", "Broken Ground").cast(0, "Slam", None, 12)
    eq("who staggers there falls: its action is lost, it is steady", (s.e[0].skip, s.e[0].stag, s.e[0].steady), (1, False, 2))
    eq("a big one keeps both, weaker", (s.e[1].skip, s.e[1].stag, s.e[1].topcut), (0, True, 0.7))
    s = Scene("Tank", "f f", "Broken Ground").cast(0, "Slam", None, 10).turn("p0").turn("p0").cast(0, "Shield Bash", 1, 12)
    eq("a later Stagger too", s.e[1].skip, 1)
    s = Scene("Tank", "f f", "Broken Ground").cast(0, "Slam", None, 10).turn("p0").turn("p0").turn("p0").cast(0, "Shield Bash", 1, 12)
    eq("for three turns", (s.e[1].skip, s.e[1].stag), (0, True))


@check
def unbroken_line():
    s = Scene("Tank", "f", "Unbroken Line").cast(0, "Hold the Line", None, 9).turn("p0").turn("p0").foe(0, "Bite", 0, 9)
    eq("it stands", (s.hurt(), len(s.p[0].things)), ([0], 1))
    s.cast(0, "Hold the Line", None, 4)
    eq("the higher number stays", s.p[0].things[0].n, 9)
    s.foe(0, "Bite", 0, 10)
    eq("until a die beats it", (s.hurt(), s.p[0].things), ([50], []))


@check
def answer_in_kind():
    s = Scene("Tank Warrior", "f f", "Answer in Kind").cast(0, "Hold the Line", None, 12).foe(0, "Bite", 1, 8, 8, 10)
    eq("who is saved strikes back", (s.hurt(), s.lost()), ([0, 0], [100, 0]))
    s.foe(1, "Bite", 1, 8)
    eq("once a round", s.lost(), [100, 0])


@check
def through_me():
    s = Scene("Tank Mage Warrior", "f b", "Through Me").cast(0, "Hold the Line", None, 5, 12, 9).foe(0, "Sweep", 0, 13).foe(1, "Shot", 1, 12)
    eq("the best of three; every blow is his alone", (s.p[0].mana, s.hurt()), (88.0, [45, 0, 0]))


@check
def fortress():
    s = Scene("Tank", "f", "Fortress").cast(0, "Bastion")
    got = []
    for _ in range(4):
        got.append((G.things(s.p, "shut")[0].n if s.p[0].things else 0, s.p[0].taunt))
        s.turn("p0")
    eq("19, 14, 9 rows; three turns of taunting", got, [(19, 3), (14, 2), (9, 1), (0, 0)])


@check
def falling_wall():
    s = Scene("Tank", "f f b", "Falling Wall").cast(0, "Bastion").turn("p0")
    eq("0.12 of his health on their front rank", s.lost(), [24, 24, 0])


@check
def giant():
    s = Scene("Tank", "f f b", "Giant").cast(0, "Bastion").foe(0, "Bite", 0, 19).turn("p0").cast(0, "Shield Bash", 0, 12)
    eq("his Bash is half as large again, on the whole rank, and staggers each", (s.lost(), [e.stag for e in s.e]), ([150, 150, 0], [True, True, False]))
    s.foe(2, "Shot", 0, 10)
    eq("the wall is one turn's", s.hurt(), [60])
    s.turn("p0").turn("p0").cast(0, "Strike", 0, 10)
    eq("three turns", s.lost(), [250, 150, 0])


@check
def ringing_blow():
    def bash(step, die=12, grow=""):
        s = Scene("Tank", "f f f", "Ringing Blow:%d%s" % (step, grow)).cast(0, "Shield Bash", 0, die)
        return s.lost(), [e.stag for e in s.e], [e.buffet for e in s.e]
    eq("the one beside it staggers, unhurt", bash(1), ([100, 0, 0], [True, True, False], [0, 0, 0]))
    eq("the whole rank", bash(2), ([100, 0, 0], [True, True, True], [0, 0, 0]))
    eq("and is buffeted", bash(3)[2], [0, 2, 2])
    eq("where the die meets each one's Ward", bash(2, 11)[1], [False, False, False])


@check
def loud_voice():
    s = Scene("Tank Mage", "f b", "Loud Voice:1").cast(0, "Taunt").turn("p0").foe(1, "Shot", 1, 15, 10)
    eq("a turn longer", s.hurt(), [60, 0])
    s = Scene("Tank Warrior", "f b", "Loud Voice:1").cast(0, "Taunt").foe(0, "Sweep", 0, 10, 10)
    eq("a sweep takes both, yet", s.hurt(), [45, 45])
    s = Scene("Tank Warrior", "f b", "Loud Voice:2").cast(0, "Taunt").foe(0, "Sweep", 0, 10)
    eq("then him alone", s.hurt(), [45, 0])
    s = Scene("Tank", "f f", "Loud Voice:3").cast(0, "Taunt").foe(0, "Bite", 0, 15, 10).foe(1, "Bite", 0, 15, 2)
    eq("whoever strikes at him is buffeted, hit or miss", [e.buffet for e in s.e], [2, 2])
    s = Scene("Tank Mage", "b", "Loud Voice:1, Red Rag").cast(0, "Taunt", None, 15, 10)
    eq("after the charge he taunts", s.p[0].taunt, 1)


@check
def spiked_shield():
    s = Scene("Tank", "f b", "Spiked Shield:1").cast(0, "Bulwark").foe(0, "Bite", 0, 10, 10).foe(0, "Bite", 0, 5)
    eq("a Bash for who hits his shield, once a round", (s.lost(), s.p[0].shield), ([100, 0], 5.0))
    s = Scene("Tank", "f b", "Spiked Shield:2").cast(0, "Bulwark").foe(0, "Bite", 0, 5, 10).foe(0, "Bite", 0, 5, 10).foe(1, "Shot", 0, 5)
    eq("every time, a graze too; not an archer", s.lost(), [200, 0])
    s = Scene("Tank", "f b", "Spiked Shield:3").cast(0, "Bulwark").foe(1, "Shot", 0, 10, 10)
    eq("an archer too", s.lost(), [0, 100])
    s = Scene("Tank Mage", "f b", "Spiked Shield:3, Wide Shield").cast(0, "Bulwark").foe(1, "Shot", 1, 10, 10)
    eq("a Wide Shield answers for the band", (s.lost(), s.hurt()), ([0, 100], [0, 0]))


@check
def loose_stones():
    s = Scene("Tank", "f f b", "Loose Stones:1").cast(0, "Slam", None, 10)
    eq("a Slam that hits leaves one", s.p[0].gn["stones"], 1)
    s.e[0].power = 100.0
    s.foe(0, "Bite", 0, 10)
    eq("a heavy blow grazes, the stone breaks", (s.hurt(), s.p[0].gn["stones"]), ([50], 0))
    s.foe(0, "Bite", 0, 10)
    eq("the next does not", s.hurt(), [150])
    eq("one from the start", Scene("Tank", "f", "Loose Stones:2").p[0].gn["stones"], 1)
    s = Scene("Tank", "f b", "Loose Stones:3")
    s.e[1].power = 100.0
    s.foe(1, "Shot", 0, 10, 10)
    eq("it flies at its sender, in any rank", (s.hurt(), s.lost()), ([60], [0, 100]))


@check
def close_ranks():
    s = Scene("Tank Mage", "f f", "Close Ranks:1").cast(0, "Hold the Line", None, 5, 12)
    eq("the better of two", (s.p[0].things[0].n, s.p[1].mana), (12, 100))
    s = Scene("Tank Mage", "f f", "Close Ranks:2")
    s.p[1].mana = 50
    s.cast(0, "Hold the Line", None, 5, 12)
    eq("a turn's Flow for each", s.p[1].mana, 60.0)
    s = Scene("Tank Mage", "f f b", "Close Ranks:3").cast(0, "Hold the Line", None, 5, 12).foe(0, "Bite", 0, 12).foe(1, "Bite", 0, 12)
    eq("the first to break on it is thrown back", [G.standing(e) for e in s.e], ["back", "front", "back"])
    s = Scene("Tank Mage", "f f b", "Close Ranks:3").cast(0, "Hold the Line", None, 5, 12).foe(2, "Shot", 1, 12)
    eq("an archer staggers, whoever it shot at", s.e[2].stag, True)


@check
def goad():
    s = Scene("Tank Mage", "b f f", "Goad:1").cast(0, "Strike", 1, 10)
    eq("the one he hits must strike him", (s.e[1].goad_by is s.p[0], s.e[2].goad_by), (True, None))
    s.foe(1, "Pounce", 1, 10)
    eq("... if it can reach him", s.hurt(), [0, 50])
    s = Scene("Tank Warrior", "f f", "Goad:2").cast(0, "Strike", 0, 10).foe(1, "Bite", 1, 10)
    eq("the one beside it too", s.hurt(), [50, 0])
    s.foe(1, "Bite", 1, 10, 10)
    eq("once", s.hurt(), [50, 50])
    s = Scene("Tank Warrior", "f f", "Goad:3").cast(0, "Strike", 0, 10).foe(0, "Bite", 1, 15, 4)
    eq("with the lower die", s.hurt(), [25, 0])


@check
def watchman():
    s = Scene("Tank Warrior", "f", "Watchman:1").foe(0, "Bite", 1, 15, 8).foe(0, "Bite", 1, 15, 8).foe(0, "Bite", 1, 10)
    eq("two attacks a round", s.hurt(), [0, 150])
    s = Scene("Tank Warrior", "f", "Watchman:2").foe(0, "Bite", 0, 15, 4)
    eq("at him as well", s.hurt(), [25, 0])
    s = Scene("Tank Warrior", "f", "Watchman:3").foe(0, "Bite", 0, 15, 2, 10).foe(0, "Bite", 0, 15, 2)
    eq("a covered blow that misses gets a Bash, once a round", (s.hurt(), s.lost()), ([0, 0], [100]))


@check
def anchor():
    def guard(step, tgt, *dice, name="Bite"):
        s = Scene("Tank Warrior Mage", "f b", "Anchor:%d" % step)
        s.p[0].armour, s.p[0].wardn, s.p[0].guard = 16, 14, True
        return s.foe(0 if name == "Bite" else 1, name, tgt, *dice).hurt()
    eq("his rank has his Armour: a 10 grazes", guard(1, 1, 10, 10), [0, 25, 0])
    eq("not the rank behind", guard(1, 2, 10, name="Shot"), [0, 0, 60])
    eq("then that too", guard(2, 2, 10, name="Shot"), [0, 0, 30])
    eq("and his Ward: an 8 grazes", guard(2, 2, 8, name="Hex"), [0, 0, 30])
    s = Scene("Tank", "f", "Anchor:3")
    G.event(s.p[0], "guard", G.Blow(s.p[0], None), s.f)
    s.cast(0, "Strike", 0, 3, 10)
    eq("after a Guard the next blow has two dice", s.lost(), [100])


@check
def shared_grit():
    def grit(step):
        s = Scene("Tank Warrior Mage", "f", "Shared Grit:%d" % step)
        for p in s.p:
            p.hp = 100
        s.p[1].burn_t, s.p[1].burn_d = 2, 5.0
        G.powered(s.p[0], s.f)
        return [p.hp for p in s.p], s.p[1].burn_t
    half = int(0.5 * M.param(None, "GRIT") * 200 + 0.5)
    eq("half of it for the one beside him", grit(1), ([100, 100 + half, 100], 2))
    eq("an ill ends", grit(2), ([100, 100 + half, 100], 0))
    eq("the whole band", grit(3), ([100, 100 + half, 100 + half], 0))


@check
def scarred_shield():
    s = Scene("Tank Warrior Mage", "f b", "Scarred Shield:1").foe(0, "Bite", 0, 10).foe(0, "Bite", 0, 10)
    eq("a 10 that hit him never does again", s.hurt(), [50, 0, 0])
    s.foe(0, "Bite", 1, 10, 10)
    eq("another it hits", s.hurt(), [50, 50, 0])
    s = Scene("Tank Warrior Mage", "f b", "Scarred Shield:2").foe(0, "Bite", 0, 10).foe(0, "Bite", 1, 10, 10).foe(1, "Shot", 2, 10)
    eq("his rank, then", s.hurt(), [50, 0, 60])
    s = Scene("Tank Warrior Mage", "f b", "Scarred Shield:3").foe(0, "Bite", 0, 20).foe(1, "Shot", 2, 20)
    eq("then the band, a 20 too", s.hurt()[2], 0)
    s = Scene("Tank", "f", "Scarred Shield:1").foe(0, "Bite", 0, 5).foe(0, "Bite", 0, 5)
    eq("a graze leaves no mark", s.hurt(), [50])


@check
def tank_knots():
    s = Scene("Tank Mage", "f b", "Old Scars, Scarred Shield:3").foe(0, "Bite", 0, 10).foe(0, "Bite", 0, 10, 10)
    eq("a scarred number gets a Bash", (s.hurt(), s.lost()), ([50, 0], [100, 0]))
    s = Scene("Tank", "f", "Goad:1, Anchor:1")          # (a comma in its name: put on by hand)
    s.p[0].grown["cards"]["Come On, Then"] = 1
    SEEN.add("Come On, Then:1")
    G.regrow(s.p[0])
    s.cast(0, "Strike", 0, 10)
    s.p[0].guard = True
    s.foe(0, "Bite", 0, 15, 2)
    eq("a goaded one that misses his Guard falls", s.e[0].skip, 1)
    s = Scene("Tank", "f b", "Rockfall")
    s.p[0].gn["stones"] = 3
    s.cast(0, "Shield Bash", 0, 10, 10, 10, 10)
    eq("a Bash throws three stones", (s.lost(), s.p[0].gn["stones"]), ([200, 50], 0))


# ---- the Healer

@check
def healer_base():
    s = Scene("Healer Tank", "f f", "", vigil=False).cast(0, "Sanctuary").foe(0, "Bite", 1, 10).foe(1, "Bite", 1, 10)
    eq("Sanctuary: the first blow at each only grazes", s.hurt(), [0, 25 + 50])
    s.round().foe(0, "Bite", 1, 10)
    eq("each round", s.hurt(), [0, 100])
    s.round().turn("p0").turn("p0").foe(0, "Bite", 1, 10)
    eq("for two turns", s.hurt(), [0, 150])
    s = Scene("Healer Tank", "f", "").cast(0, "Circle")
    eq("Circle costs 14", s.p[0].mana, 86.0)
    s = Scene("Healer Tank", "f f", "").dice(10)
    G.daybreak(s.p[0], s.e, s.f)
    eq("Daybreak dazzles the living", [e.dazzle for e in s.done().e], [2, 2])


@check
def firefly():
    s = Scene("Healer Tank Mage", "f", "Firefly")
    s.p[1].hp = 10
    s.p[2].hp = 100
    s.cast(0, "Mend", "p1").turn("p0").turn("p0")
    eq("a whole Mend, then a quarter of one at the most hurt each turn", s.hurt(), [0, 70 - 30, 100 - 30])
    s.turn("p0").turn("p0")
    eq("three visits", s.hurt(), [0, 40, 40])
    for _ in range(4):
        s.cast(0, "Mend", "p1")
    eq("three at once", len(s.p[0].things), 3)


@check
def high_hopes():
    def hope(*dice, hp=20):
        s = Scene("Healer Tank", "f", "High Hopes")
        s.p[0].hp = s.p[1].hp = hp
        return [p.hp for p in s.cast(0, "Mend", "p1", *dice).p]
    eq("0.15 a pip", hope(10), [20, 170])
    eq("a 1 mends nothing", hope(1), [20, 20])
    eq("a 20 mends the band", hope(20), [200, 200])


@check
def undo():
    s = Scene("Healer Tank", "f", "Undo", vigil=False)
    s.e[0].power, s.p[1].hp = 100.0, 180
    s.foe(0, "Heavy Swing", 1, 10).cast(0, "Mend", "p1")
    eq("the last blow never was; 16 mana", (s.p[1].hp, s.p[0].mana), (180, 84.0))
    s.p[1].hp = 20
    s.cast(0, "Mend", "p1")
    eq("nobody struck it since: a plain Mend", s.p[1].hp, 140)
    s.foe(0, "Heavy Swing", 1, 10)
    eq("(it falls)", s.p[1].hp, 0)
    s.cast(0, "Mend", "p1")
    eq("it stands up as if it never fell", s.p[1].hp, 140)


@check
def change_of_heart():
    s = Scene("Healer Tank", "f f", "Change of Heart").cast(0, "Smite", 0, 12).foe(0, "Heavy Swing", 1, 10)
    eq("its next blow lands beside it, at half", (s.hurt(), s.lost()), ([0, 0], [130, 40]))
    s.foe(0, "Heavy Swing", 1, 10)
    eq("one blow", s.hurt(), [0, 80])
    s = Scene("Healer Tank", "f", "Change of Heart").cast(0, "Smite", 0, 12).foe(0, "Bite", 1, 10)
    eq("alone it strikes itself", s.lost(), [130 + 25])
    s = Scene("Healer Tank", "f", "Change of Heart").cast(0, "Smite", 0, 11)
    eq("not on an 11: the die alone must meet its Ward", "turncoat" in s.e[0].worn, False)
    s = Scene("Healer Tank", "F", "Change of Heart").cast(0, "Smite", 0, 12)
    eq("a big one staggers", (s.e[0].stag, "turncoat" in s.e[0].worn), (True, False))


@check
def lantern():
    s = Scene("Healer Tank", "f f", "Lantern")
    s.p[0].hp = s.p[1].hp = 100
    s.cast(0, "Smite", 0, 10)
    eq("a whole Smite; the blow that lights it mends nobody", (s.lost(), s.p[0].hp), ([130, 0], 100))
    s.cast(1, "Strike", 0, 10).cast(1, "Strike", 1, 10)
    eq("whoever strikes it is mended", s.p[1].hp, 150)
    s.turn("p0").turn("p0").cast(1, "Strike", 0, 10)
    eq("till her turn after next", s.p[1].hp, 150)


@check
def reckoning():
    s = Scene("Healer Tank Warrior", "f f", "Reckoning").foe(0, "Sweep", 1, 10, 10).foe(1, "Bite", 1, 4).cast(0, "Smite", 0, 10)
    eq("three blows landed: 1.3 x 1.75", s.lost(), [228, 0])
    s.ends(0).cast(0, "Smite", 0, 10)
    eq("the lights are out", s.lost(), [358, 0])


@check
def even_hands():
    s = Scene("Healer Tank", "f", "Even Hands")
    s.p[1].hp = 50
    s.cast(0, "Circle")
    eq("shared out, then a whole Circle", [p.hp for p in s.p], [185, 185])


@check
def ripple():
    s = Scene("Healer Tank Mage", "f b", "Ripple")
    s.p[1].hp = 100
    M.lay(s.p[2], s.e[1], "burn", 2)
    s.cast(0, "Circle", None, 10)
    eq("a whole Circle, 0.35 on them; a Burn bursts", (s.p[1].hp, s.lost()), (160, [35, 35 + 80]))


@check
def sunny_spot():
    s = Scene("Healer Tank", "f b", "Sunny Spot").cast(0, "Circle", "front").turn(0).turn(1)
    eq("their front rank burns in it, 0.15 a turn", s.lost(), [15, 0])
    s = Scene("Healer Tank", "f", "Sunny Spot")
    s.p[0].hp = s.p[1].hp = 100
    s.cast(0, "Circle", [s.p[1]]).turn("p1").turn("p0")
    eq("a whole Circle, and on yours it goes on mending", [p.hp for p in s.p], [160, 175])
    s.turn("p0").turn("p0").turn("p1")
    eq("three turns of hers", s.p[1].hp, 175)
    s = Scene("Healer Tank Mage", "f", "Sunny Spot, Leap Behind").cast(1, "Taunt")
    s.p[0].hp = s.p[1].hp = 100
    s.cast(0, "Circle", [s.p[1]])
    eq("laid under one who is behind them, it lies where he is, on neither rank", ([t.rank for t in s.p[0].things], s.p[1].hp), (["away"], 160))
    s.turn("p1")
    eq("it mends him there as his turn starts, then he runs home", (G.standing(s.p[1]), s.p[1].hp), ("front", 175))
    s.turn("p1")
    eq("and is out of it", s.p[1].hp, 175)


@check
def not_yet():
    s = Scene("Healer Tank", "f f", "Not Yet").cast(0, "Ward", "p1").foe(0, "Bite", 1, 10).foe(1, "Heavy Swing", 1, 10)
    eq("the wounds wait", s.hurt(), [0, 0])
    s.ends(0)
    s.e[1].hp = 0
    s.turn("p0").ends(0)
    eq("at the end of her next turn: half of those whose maker stands", s.hurt(), [0, 25])


@check
def soak():
    s = Scene("Healer Tank", "f", "Soak").cast(0, "Ward", "p1")
    s.p[1].hp = 100
    s.foe(0, "Bite", 1, 10)
    eq("half of what it stops mends", (s.p[1].hp, s.p[1].shield), (125, 110.0))
    s.e[0].power = 140.0
    s.foe(0, "Bite", 1, 10)
    eq("broken: the rest goes through, half of the ward's part mends", s.p[1].hp, 125 - 30 + 55)


@check
def brave_face():
    s = Scene("Healer Tank", "f", "Brave Face").cast(0, "Ward", "p1").cast(1, "Strike", 0, 3, 10)
    eq("its bearer keeps the higher of two", (s.p[1].shield, s.lost()), (160.0, [100]))
    s.p[1].shield = 0.0
    s.cast(1, "Strike", 0, 3)
    eq("while it holds", s.lost(), [150])


@check
def truce():
    s = Scene("Healer Tank", "f F", "Truce").cast(0, "Sanctuary")
    eq("each holds back", [e.cower for e in s.e], [1, 1])
    s.cast(1, "Strike", 0, 10)
    eq("free the moment it is hurt", [e.cower for e in s.e], [0, 1])
    s.foe(0, "Bite", 1, 10)
    eq("and the haven stands beside it", s.hurt(), [0, 25])
    s.e[1].cower = 0
    s.cast(0, "Sanctuary")
    eq("once a fight each", [e.cower for e in s.e], [0, 0])


@check
def veil():
    s = Scene("Healer Tank Mage", "f b", "Veil")
    s.cast(0, "Sanctuary", [s.p[0], s.p[2]]).foe(1, "Shot", 2)
    eq("a shown blow at a hidden one strikes at nothing", s.hurt(), [0, 0, 0])
    eq("nobody aims there", [p.name for p in G.seen_only(s.p)], ["Tank"])
    s.foe(1, "Volley", 0, 10)
    eq("a volley finds the visible, in the haven: a graze", s.hurt(), [0, 18, 0])
    s.turn("p0").turn("p0").foe(1, "Shot", 2, 10)
    eq("till her turn after next", s.hurt(), [0, 18, 60])
    s = Scene("Healer Tank Mage", "F", "Veil")
    s.cast(0, "Sanctuary", [s.p[0], s.p[2]]).foe(0, "Shot", 2, 15, 4)
    eq("a big one's turns to the other rank, the lower die", s.hurt(), [0, 30, 0])


@check
def shared_burden():
    s = Scene("Healer Tank Warrior Mage", "f", "Shared Burden").cast(0, "Sanctuary").foe(0, "Bite", 1, 10)
    eq("the first grazes in the haven; a fifth each, one the light's", s.hurt(), [5, 5, 5, 5])
    s.foe(0, "Bite", 1, 10)
    eq("the second is whole, and split as well", s.hurt(), [15, 15, 15, 15])


@check
def undying_light():
    s = Scene("Healer Tank", "f", "Undying Light", vigil=False)
    s.p[1].hp = 0
    s.cast(0, "Revival")
    eq("30% and a whole Revival", s.p[1].hp, 200)
    s.e[0].power = 900.0
    s.foe(0, "Bite", 1, 10)
    eq("nobody falls", s.p[1].hp, 1)
    s.turn("p0").turn("p0").foe(0, "Bite", 1, 10)
    eq("nor two turns later", s.p[1].hp, 1)
    s.turn("p0").foe(0, "Bite", 1, 10)
    eq("for three turns", s.p[1].hp, 0)


@check
def new_friend():
    s = Scene("Healer Tank", "f f", "New Friend")
    s.e[0].hp = 10
    s.cast(1, "Strike", 0, 10).cast(0, "Revival").turn("p0", 10)
    eq("the fallen one strikes for you, at half", s.lost(1), [25])
    s = Scene("Healer Tank", "f f", "New Friend").cast(0, "Revival").turn("p0")
    s.e[0].hp = 10
    s.cast(1, "Strike", 0, 10).turn("p0", 10)
    eq("or the next that falls", s.lost(1), [25])


@check
def noon():
    s = Scene("Healer Tank", "f b", "Noon")
    s.p[0].hp = s.p[1].hp = 20
    s.cast(0, "Revival", None, 10)
    eq("half of what it mended, split over them", ([p.hp for p in s.p], s.lost()), ([180, 180], [80, 80]))


@check
def twin_mend():
    def mend(step, grow="", *dice):
        s = Scene("Healer Tank Mage Warrior", "f", "Twin Mend:%d%s" % (step, grow))
        for p in s.p:
            p.hp, p.burn_t, p.burn_d = 20, 1, 5.0
        s.p[2].chill = 3
        s.cast(0, "Mend", "p2", *dice)
        return [p.hp for p in s.p], [p.burn_t for p in s.p], s.p[2].chill
    eq("one beside it, for half", mend(1), ([20, 80, 140, 20], [1, 1, 1, 1], 3))
    eq("the longest ill leaves each", mend(2), ([20, 80, 140, 20], [1, 0, 1, 1], 0))
    eq("both, in full", mend(3)[0], [20, 140, 140, 140])
    eq("one die for all of them", mend(1, ", High Hopes", 10)[0], [20, 95, 170, 20])


@check
def heads_up():
    s = Scene("Healer Tank", "f f", "Heads Up:1").cast(0, "Mend", "p1").foe(0, "Bite", 1, 15, 4).foe(1, "Bite", 1, 10)
    eq("the next blow at it is clumsy", (s.hurt(), s.e[0].dazzle), ([0, 75], 0))
    s = Scene("Healer Tank", "f", "Heads Up:2").cast(0, "Mend", "p1").foe(0, "Bite", 1, 15, 4)
    eq("failing, it is dazzled", s.e[0].dazzle, 2)
    s = Scene("Healer Tank", "f", "Heads Up:2").cast(0, "Circle")
    eq("a Circle warns nobody, yet", "wary" in s.p[1].worn, False)
    s = Scene("Healer Tank", "f", "Heads Up:3").cast(0, "Circle")
    eq("then all", ["wary" in p.worn for p in s.p], [True, True])
    s = Scene("Healer Tank", "f", "Heads Up:3")
    s.p[1].hp = 100
    s.foe(0, "Bite", 1, 10)
    eq("and a Vigil", ("wary" in s.p[1].worn, s.p[1].hp), (True, 50 + 60))


@check
def radiance():
    def smite(step, die):
        s = Scene("Healer Tank Mage", "f", "Radiance:%d" % step)
        for p, hp in zip(s.p, (150, 20, 60)):
            p.hp = hp
        return [p.hp for p in s.cast(0, "Smite", 0, die).p]
    eq("half of it for the most hurt", smite(1, 10), [150, 85, 60])
    eq("for two", smite(2, 10), [150, 85, 125])
    eq("a crit for all (244 x 0.5)", smite(3, 20), [200, 142, 182])
    eq("a graze for nobody", smite(3, 4), [150, 20, 60])


@check
def prism():
    def light(step, name, kw, die=10):
        s = Scene("Healer Tank Mage", "f", "Prism:%d" % step)
        if kw == "stagger":
            s.e[0].stag, s.e[0].stag_by = True, 1
        else:
            M.lay(s.p[2], s.e[0], kw, 2)
        s.cast(0, name, 0, die)
        return s.lost()[0], s.e[0].chill, s.e[0].skip
    eq("a Smite crits a chilled one", light(1, "Smite", "chill"), (195, 0, 0))
    eq("topples nothing, yet", light(1, "Smite", "stagger", 12), (130, 0, 0))
    eq("then it does", light(2, "Smite", "stagger", 12), (130, 0, 1))
    eq("her Strike does neither", light(2, "Strike", "chill"), (60, 2, 0))
    eq("until step 3", light(3, "Strike", "chill"), (90, 0, 0))
    eq("a Sunburst too", light(3, "Strike", "burn"), (60 + 80, 0, 0))


@check
def layered_ward():
    old = SK["Bite"]
    SK["Bite"] = dict(old, kw="buffet", chance=1.0)
    try:
        s = Scene("Healer Tank", "f", "Layered Ward:1").cast(0, "Ward", "p1").foe(0, "Bite", 1, 19)
        eq("no ill lands", (s.p[1].buffet, s.p[1].shield), (0, 110.0))
        s = Scene("Healer Tank", "f", "Layered Ward:1, Not Yet").cast(0, "Ward", "p1").foe(0, "Bite", 1, 19)
        eq("nor while the wounds wait", s.p[1].buffet, 0)
    finally:
        SK["Bite"] = old
    s = Scene("Healer Tank", "f", "Layered Ward:2").cast(0, "Ward", "p1")
    s.p[1].hp = 20
    s.turn("p1").turn("p1").turn("p1")
    eq("what is left mends", (s.p[1].hp, s.p[1].shield), (180, 0.0))
    s = Scene("Healer Tank Mage", "f", "Layered Ward:3").cast(0, "Ward", "p1")
    s.p[2].hp, s.e[0].power = 100, 170.0
    s.foe(0, "Bite", 1, 10)
    eq("broken: half of it jumps to the most hurt", (s.hurt(), [p.shield for p in s.p]), ([0, 10, 100], [0.0, 0.0, 80.0]))
    s = Scene("Healer Tank Mage", "f", "Layered Ward:3, Not Yet").cast(0, "Ward", "p1")
    s.p[1].hp = 100
    s.ends(0).turn("p0").ends(0)
    eq("no wound came: 0.8", s.p[1].hp, 180)
    s.cast(0, "Ward", "p1").foe(0, "Bite", 1, 10).ends(0).turn("p0").ends(0)
    eq("wounds landed: a ward for the most hurt other", s.p[0].shield + s.p[2].shield, 80.0)


@check
def long_vigil():
    s = Scene("Healer Tank", "f", "Long Vigil:1")
    for _ in range(3):
        s.p[1].hp = 100
        s.foe(0, "Bite", 1, 10)
    eq("twice a round", (s.p[0].mana, s.p[1].hp, s.p[1].sides), (90, 50, 0))
    s = Scene("Healer Tank", "f", "Long Vigil:2")
    s.p[1].hp = 100
    s.foe(0, "Bite", 1, 10)
    eq("a sidestep with it", s.p[1].sides, 1)
    s = Scene("Healer Tank", "f", "Long Vigil:2")
    s.p[1].hp = 140
    s.foe(0, "Bite", 1, 10)
    eq("under a third only, yet", s.p[1].hp, 90)
    s = Scene("Healer Tank", "f", "Long Vigil:3")
    s.p[1].hp = 140
    s.foe(0, "Bite", 1, 10)
    eq("under half", s.p[1].hp, 150)


@check
def no_bad_roll():
    s = Scene("Healer Tank", "f", "No Bad Roll:1")
    s.p[1].hp = 100
    s.cast(0, "Strike", 0, 4)
    eq("a graze mends the most hurt", (s.p[1].hp, s.p[1].d4_owed), (150, False))
    s = Scene("Healer Tank", "f", "No Bad Roll:2").cast(0, "Strike", 0, 10)
    eq("a hit: a d4 for the most hurt other", (s.p[1].d4_owed, s.p[0].d4_owed), (True, False))
    s = Scene("Healer Tank", "f", "No Bad Roll:3").cast(0, "Strike", 0, 20)
    eq("a crit: a flip", s.p[0].flips, 1)


@check
def long_dawn():
    def dawn(step):
        s = Scene("Healer Tank", "f b", "Long Dawn:%d" % step).dice(10)
        for p in s.p:
            p.hp = 100
        G.daybreak(s.p[0], s.e, s.f)
        return s.done()
    s = dawn(1)
    eq("Daybreak is quick", (G.own(s.p[0], "DAWN_QUICK"), s.hurt()), (1, [100, 100]))
    s.p[0].cp_uses, s.p[0].numb = 1, 0
    for e in s.e:
        e.intents, e.t = [[SK["Bite"], s.p[1]]], dict(e.t)
        e.undead = True
    s.dice(10)
    eq("taken as the quick action", (G.quick(s.p[0], s.p, s.e, {"potions": 0}, False, s.f), s.done().p[0].cp_uses), (True, 0))
    eq("it mends the band", dawn(2).hurt(), [40, 40])
    s = dawn(3).foe(1, "Shot", 1).foe(0, "Bite", 1, 10)
    eq("no arrow next turn; a blade comes", s.hurt(), [40, 90])


@check
def fortune():
    s = Scene("Healer Tank", "f", "Fortune:1")
    eq("a flip for the fight", s.p[0].flips, 1)
    G.fight_starts(s.f)
    eq("it does not pile up", s.p[0].flips, 1)
    s.e[0].hp = 90
    s.cast(1, "Shield Bash", 0, 4)
    eq("her flips are hers", s.e[0].hp, 40)
    s = Scene("Healer Tank", "f", "Fortune:2")
    s.e[0].hp = 90
    s.cast(1, "Shield Bash", 0, 4)
    eq("then an ally's die too", (s.e[0].hp, s.p[0].flips), (0, 0))
    s = Scene("Healer Tank", "f", "Fortune:3").foe(0, "Bite", 1, 18)
    eq("and an enemy's, once a fight", (s.hurt(), s.p[0].flips), ([0, 25], 0))


@check
def herbalist():
    def throw(step, potions, hp, foe=1000, *dice):
        s = Scene("Healer Tank", "f", "Herbalist:%d" % step).dice(*dice)
        s.p[1].hp, s.e[0].hp = hp, foe
        pack = {"potions": potions}
        got = G.quick(s.p[0], s.p, s.e, pack, False, s.f)
        return got, pack["potions"], s.done().p[1].hp, s.e[0].hp
    heal = int(M.K["POTION"] * 200 + 0.5)
    eq("a potion at an ally", throw(1, 1, 50), (True, 0, 50 + heal, 1000))
    eq("not at an enemy, yet", throw(1, 1, 200, 50), (False, 1, 200, 50))
    eq("then it is", throw(2, 1, 200, 70, 10), (True, 0, 200, 0))
    eq("not with an empty pack", throw(2, 0, 50), (False, 0, 50, 1000))
    eq("the first of a fight costs none", throw(3, 0, 50), (True, 0, 50 + heal, 1000))
    s = Scene("Healer Tank", "f f", "Herbalist:2").dice(10)
    s.e[0].hp = s.e[1].hp = 70
    s.e[1].name, s.e[1].power = "Zombie", 60.0
    G.quick(s.p[0], s.p, s.e, {"potions": 1}, False, s.f)
    eq("at the strongest it would fell, and the log says whom", ([e.hp for e in s.done().e], [x for x in s.log if "a potion at" in x]),
       ([70, 0], ["    Healer's Herbalist: a potion at Zombie"]))


@check
def healer_knots():
    s = Scene("Healer Tank", "f", "Spillover")
    s.p[1].hp = 180
    s.cast(0, "Mend", "p1")
    eq("past full: a shield, a fifth at the most", s.p[1].shield, 40.0)
    s = Scene("Healer Tank Mage", "f", "Rainbow, Prism:1")
    s.p[1].hp = 100
    M.lay(s.p[2], s.e[0], "chill", 2)
    s.cast(0, "Smite", 0, 10)
    eq("a reaction of hers mends the band", s.p[1].hp, 140)
    s = Scene("Healer Tank", "f", "Keep the Change, Fortune:3")
    s.e[0].intents = [[SK["Bite"], s.p[1]]]
    s.e[0].hp = 60
    s.cast(0, "Strike", 0, 4)
    eq("she turns a 4 up: it is (or would be) an enemy's next roll", (s.p[0].flips, s.e[0].hp), (0, 0))
    s = Scene("Healer Tank", "f f", "Keep the Change, Fortune:3")
    s.e[1].intents = [[SK["Bite"], s.p[1]]]
    s.e[0].hp = 60
    s.cast(0, "Strike", 0, 4)
    eq("the enemy with the heaviest shown blow", s.e[1].fate, 4)
    s = Scene("Healer Tank", "f", "Keep the Change, Fortune:3").foe(0, "Bite", 1, 18)
    eq("an 18 she turns down is the most hurt one's next roll", s.p[1].fate, 18)


# ---- the Ranger

@check
def ranger_base():
    s = Scene("Ranger Tank", "f f", "").cast(0, "Quarry", 0).cast(1, "Strike", 0, 1).cast(1, "Strike", 0, 2).cast(1, "Strike", 0, 3)
    eq("Quarry: a 1 and a 2 are crits, a 3 grazes", s.lost(), [150 + 150 + 50, 0])
    s.cast(1, "Strike", 1, 1)
    eq("at the marked one alone", s.lost(1), [0])
    s.turn(0).turn(0).turn(0).cast(1, "Strike", 0, 1)
    eq("for three of its turns", s.lost(0), [350])
    s = Scene("Ranger Tank", "f b b", "").cast(0, "Arrow Rain", "back", 10)
    eq("Arrow Rain: 0.9 on the rank she picks", s.lost(), [0, 90, 90])


@check
def bullseye():
    s = Scene("Ranger", "f f", "Bullseye")
    s.e[0].hp = s.e[0].max_hp = 2000
    s.cast(0, "Aimed Shot", 0, 16).cast(0, "Aimed Shot", 0, 16).cast(0, "Strike", 1, 10).cast(0, "Aimed Shot", 0, 12)
    eq("4 faces lower for each in a row", s.lost(), [170 + 255 + 255, 100])
    s.cast(0, "Aimed Shot", 1, 16).cast(0, "Aimed Shot", 0, 16)
    eq("another enemy wipes the rings", s.lost(), [680 + 170, 100 + 170])


@check
def long_shot():
    s = Scene("Ranger", "f", "Long Shot").cast(0, "Aimed Shot", 0, 10)
    eq("a 10 misses", s.lost(), [0])
    s.cast(0, "Aimed Shot", 0, 11)
    eq("an 11 crits", s.lost(), [255])


@check
def ricochet():
    s = Scene("Ranger", "f f b", "Ricochet").cast(0, "Aimed Shot", 0, 2, 4, 10)
    eq("a miss and a graze fly on", s.lost(), [0, 85, 170])
    s = Scene("Ranger", "f", "Ricochet").cast(0, "Aimed Shot", 0, 2, 10)
    eq("alone: once more, for half", s.lost(), [85])


@check
def harpoon():
    s = Scene("Ranger", "f b", "Harpoon").cast(0, "Pinning Shot", 1, 10)
    eq("dragged into the front rank", (s.lost(), G.standing(s.e[1])), ([0, 110], "front"))
    s = Scene("Ranger", "f b", "Harpoon").cast(0, "Pinning Shot", 0, 11)
    eq("one in front is not staggered by an 11", s.e[0].stag, False)
    s.cast(0, "Pinning Shot", 0, 12)
    eq("by a 12 it is", s.e[0].stag, True)
    s = Scene("Ranger", "f B", "Harpoon").cast(0, "Pinning Shot", 1, 10)
    eq("a big one is staggered whatever its Ward", (s.e[1].stag, G.standing(s.e[1])), (True, "back"))


@check
def pitfall():
    s = Scene("Ranger Tank", "f f b", "Pitfall").cast(0, "Pinning Shot").foe(2, "Shot", 1, 10).foe(0, "Bite", 1)
    eq("an arrow passes, the first blade falls in", (s.hurt(), s.lost()), ([0, 60], [90, 0, 0]))
    s.foe(1, "Bite", 1, 10)
    eq("one", s.hurt(), [0, 110])
    s = Scene("Ranger Tank", "F", "Pitfall").cast(0, "Pinning Shot").foe(0, "Bite", 1, 10)
    eq("a big one strikes at 0.7", (s.hurt(), s.lost()), ([0, 35], [90]))


@check
def dead_last():
    s = Scene("Ranger", "f f", "Dead Last").cast(0, "Pinning Shot", 1, 4).cast(0, "Pinning Shot", 0, 10)
    eq("behind everyone, in the order they were nailed", s.e[1].order > s.e[0].order and s.p[1].order > s.e[1].order, True)
    eq("asked once for this round", (G.late(s.e[0]), G.late(s.e[0])), (True, False))


@check
def long_rain():
    s = Scene("Ranger", "f f b", "Long Rain").cast(0, "Arrow Rain", "front", 10).turn("p0", 4).turn("p0", 10).turn("p0")
    eq("a whole Arrow Rain, then a third of it twice, a new die each", s.lost(), [90 + 15 + 30, 135, 0])


@check
def borrowed_fire():
    s = Scene("Ranger Tank Mage", "f f", "Borrowed Fire").cast(0, "Arrow Rain", "front", 10)
    eq("nothing to borrow: plain arrows", s.lost(), [90, 90])
    s.cast(2, "Fireball", 0, 4).cast(0, "Arrow Rain", "front", 7)
    eq("fire: its Burn too, as large as the lender's", (s.lost(), [(e.burn_t, e.burn_d) for e in s.e]), ([90 + 80 + 90, 180], [(2, 40.0), (2, 40.0)]))
    s.cast(1, "Slam", None, 4).cast(0, "Arrow Rain", "front", 11).cast(0, "Arrow Rain", "front", 12)
    eq("earth: a Stagger where the die meets the Ward", [e.stag for e in s.e], [True, True])


@check
def pincushion():
    s = Scene("Ranger", "f b", "Pincushion").cast(0, "Arrow Rain", 1, 13).cast(0, "Arrow Rain", 1, 1)
    eq("as many arrows as the die shows, 0.145 each", s.lost(), [0, 188 + 14])
    s = Scene("Ranger", "f", "Pincushion").cast(0, "Arrow Rain", 0, 20)
    eq("no crit on top", s.lost(), [290])


@check
def pack_hunt():
    s = Scene("Ranger Tank", "f", "Pack Hunt").cast(0, "Quarry", 0).cast(1, "Strike", 0, 10, 10).cast(1, "Strike", 0, 4)
    eq("she shoots with an ally's hit, not with a graze", s.lost(), [100 + 100 + 50])
    s.cast(1, "Strike", 0, 1)
    eq("no crit on a 1", s.lost(), [250])


@check
def blood_trail():
    s = Scene("Ranger Tank", "f", "Blood Trail").cast(0, "Quarry", 0)
    s.p[1].mana = 50
    s.cast(1, "Shield Bash", 0, 4)
    eq("a turn's Flow for whoever lands on it", s.p[1].mana, 54.0)


@check
def bounty():
    s = Scene("Ranger Tank", "f F", "Bounty").cast(0, "Quarry", 0)
    s.p[1].flips_max, s.e[0].hp = 3, 50
    s.cast(1, "Strike", 0, 10)
    eq("who fells it has a flip back", s.p[1].flips, 1)
    s.cast(0, "Quarry", 1)
    s.e[1].hp = 760
    s.cast(1, "Strike", 1, 10).cast(1, "Strike", 1, 10)
    eq("a big one pays at three quarters", s.p[1].flips, 2)


@check
def there_and_back():
    s = Scene("Ranger", "f b", "There and Back").cast(0, "Piercing Shot", 0, 15)
    eq("out on a 15, back on a 6", s.lost(), [90 + 45, 90 + 45])
    s = Scene("Ranger", "f", "There and Back").cast(0, "Piercing Shot", 0, 1)
    eq("a 1 out is a natural 20 back", s.lost(), [169])


@check
def skewer():
    s = Scene("Ranger Tank", "f b", "Skewer").cast(0, "Piercing Shot", 0, 10).cast(1, "Strike", 0, 10)
    eq("half of what one loses the other loses", s.lost(), [250, 150 + 50])
    s.turn("p0").cast(1, "Strike", 0, 10)
    eq("till her next turn", s.lost(), [350, 200])
    s = Scene("Ranger Tank", "f", "Skewer").cast(0, "Piercing Shot", 0, 10).cast(1, "Strike", 0, 10).cast(1, "Strike", 0, 10)
    eq("a lone one: the next ally's blow does half again, once", s.lost(), [150 + 150 + 100])


@check
def stormshaft():
    s = Scene("Ranger Tank", "f f b", "Stormshaft").cast(0, "Piercing Shot", 0, 10).cast(1, "Strike", 0, 10, 8)
    eq("an ally's hit calls lightning on its rank, 0.5", s.lost(), [150 + 100 + 50, 50, 150])
    s = Scene("Ranger Tank", "f f", "Stormshaft").cast(0, "Piercing Shot", 0, 10).turn("p0", 3)
    eq("nobody's: at her next turn, a graze at worst", s.lost(), [150 + 25, 25])


@check
def night_watch():
    s = Scene("Ranger Tank", "f f", "Night Watch").cast(0, "Skyfall").foe(0, "Bite", 1, 10, 20).foe(1, "Bite", 1, 4, 10).foe(0, "Bite", 1, 10)
    eq("each is shot as it moves, once, for 1.2", s.lost(), [120, 60])
    eq("a hit: it can only graze", s.hurt(), [0, 25 + 50 + 50])


@check
def every_arrow():
    s = Scene("Ranger", "f f", "Every Arrow").cast(0, "Strike", 0, 10).cast(0, "Strike", 0, 4).cast(0, "Skyfall", None, 10).cast(0, "Skyfall", None, 10)
    eq("0.15 for each arrow in it; then those are gone", s.lost(), [150 + 130 + 30 + 130 + 15, 130 + 130 + 15])


@check
def even_odds():
    s = Scene("Ranger", "f f", "Even Odds:1").cast(0, "Aimed Shot", 0, 10, 10)
    eq("an even die: one more, for half", s.lost(), [170, 85])
    eq("an odd one: none", Scene("Ranger", "f f", "Even Odds:1").cast(0, "Aimed Shot", 0, 11).lost(), [170, 0])
    s = Scene("Ranger", "f f", "Even Odds:2").cast(0, "Aimed Shot", 0, 10, 10, 10, 11)
    eq("for as long as they are even", s.lost(), [170 + 85, 85 + 85])
    s = Scene("Ranger", "f f", "Even Odds:3").cast(0, "Aimed Shot", 0, 10, 8, 8, 8, 8)
    eq("in full, four at the most", s.lost(), [170 * 3, 170 * 2])
    s = Scene("Ranger", "f f", "Even Odds:1, Bullseye").cast(0, "Aimed Shot", 0, 10, 10)
    eq("a Bullseye's at the same enemy", s.lost(), [255, 0])


@check
def barbed_heads():
    s = Scene("Ranger Tank", "f", "Barbed Heads:1").cast(0, "Pinning Shot", 0, 10)
    for _ in range(4):
        s.foe(0, "Bite", 1, 10)
        s.p[1].hp = 200
    eq("0.3 as it attacks, three times", s.lost(), [110 + 90])
    s = Scene("Ranger Tank", "f", "Barbed Heads:1").cast(0, "Piercing Shot", 0, 10)
    eq("Pinning Shot alone, yet", "barb" in s.e[0].worn, False)
    s = Scene("Ranger Tank", "f", "Barbed Heads:2").cast(0, "Piercing Shot", 0, 10).cast(0, "Pinning Shot", 0, 10).foe(0, "Bite", 1, 10)
    eq("Piercing Shot too; they do not add up", s.lost(), [150 + 110 + 30])
    s = Scene("Ranger Tank", "f", "Barbed Heads:3").cast(0, "Pinning Shot", 0, 10).cast(0, "Pinning Shot", 0, 10).foe(0, "Bite", 1, 10)
    eq("until step 3", s.lost(), [220 + 60])
    s = Scene("Ranger Tank", "f", "Barbed Heads:1, Pitfall").cast(0, "Pinning Shot").foe(0, "Bite", 1)
    eq("what falls in is barbed", "barb" in s.e[0].worn, True)


@check
def cloudburst():
    s = Scene("Ranger", "f f b", "Cloudburst:1").cast(0, "Arrow Rain", "front", 10)
    eq("half on the other rank", s.lost(), [90, 90, 45])
    s = Scene("Ranger", "f b b", "Cloudburst:2").cast(0, "Arrow Rain", "front", 10, 10)
    eq("one alone in its rank is hit twice", s.lost(), [180, 45, 45])
    s = Scene("Ranger", "f f b", "Cloudburst:3").cast(0, "Arrow Rain", "front", 10).cast(0, "Arrow Rain", "front", 10).cast(0, "Arrow Rain", "front", 10)
    eq("the next is free, and frees none itself", s.p[0].mana, 76.0)
    s = Scene("Ranger", "f b b", "Cloudburst:1, Pincushion").cast(0, "Arrow Rain", 0, 10)
    eq("a Pincushion's: half as many in a second", s.lost(), [145, 72, 0])


@check
def open_season():
    s = Scene("Ranger", "f f b", "Open Season:1").cast(0, "Quarry", 0)
    eq("the one beside it too", [e.quarry for e in s.e], [3, 3, 0])
    s.e[0].hp = 10
    s.cast(0, "Strike", 0, 10)
    eq("a mark does not jump, yet", [e.quarry for e in s.e[1:]], [3, 0])
    s = Scene("Ranger", "f f b", "Open Season:2").cast(0, "Quarry", 0)
    s.e[0].hp = 10
    s.cast(0, "Strike", 0, 10)
    eq("then it does", [e.quarry for e in s.e[1:]], [3, 3])
    s = Scene("Ranger", "f f", "Open Season:3")
    s.e[0].hp = 900
    G.opens(s.f)
    eq("the healthiest is marked as a fight starts", [e.quarry for e in s.e], [0, 3])


@check
def warning_shot():
    def warn(step, die, name="Shot", tgt=0):
        s = Scene("Ranger Tank", "f b", "Warning Shot:%d" % step)
        s.e[1].intents = [[SK[name], s.p[tgt]]]
        s.cast(0, "Strike", 1, die)
        return s.e[1].stag, s.e[1].intents[0][1].name
    eq("a hit on one that aims at your back staggers it", warn(1, 10), (True, "Ranger"))
    eq("a graze does not, yet", warn(1, 4), (False, "Ranger"))
    eq("then it does", warn(2, 4), (True, "Ranger"))
    eq("and turns its blow to the front", warn(3, 4), (True, "Tank"))
    eq("not one that aims at your front", warn(3, 10, "Bite", 1), (False, "Tank"))


@check
def swift_nock():
    def felled(step, n, *dice):
        s = Scene("Ranger Tank", "f f f f", "Swift Nock:%d" % step)
        for i, d in enumerate(dice):
            s.e[i].hp = 10
            if i == 0 and step == 3:
                s.e[2].hp = 50
            s.cast(1, "Strike", i, 10, *d)
        return s.lost()[2:] if step < 3 else [e.hp for e in s.e]
    eq("a kill of an ally's calls a Follow Shot, once a round", felled(1, 2, (10,), ()), [0, 0])
    s = Scene("Ranger Tank", "f f", "Swift Nock:1")
    s.e[0].hp = 10
    s.cast(1, "Strike", 0, 10, 10)
    eq("... at the least health", s.lost(1), [100])
    s = Scene("Ranger Tank", "f f f", "Swift Nock:2")
    s.e[0].hp = s.e[1].hp = 10
    s.e[2].hp = 900
    s.p[0].gn["follows"] = 1
    s.cast(1, "Strike", 0, 10, 4)
    eq("twice a round", (s.e[1].hp, s.p[0].gn["follows"]), (0, 2))
    s = Scene("Ranger Tank", "f f f", "Swift Nock:3")
    s.e[0].hp = s.e[1].hp = 10
    s.cast(1, "Strike", 0, 10, 10, 10, 5)
    eq("one that kills calls another (Kill Draw: the higher of two)", [e.hp for e in s.e], [0, 0, 900])


@check
def both_dice():
    s = Scene("Ranger", "f", "Both Dice:1")
    s.p[0].cp_max = s.p[0].cp_uses = 1
    s.cast(0, "Aimed Shot", 0, 10, 5, used=False)
    eq("on Steady the 5 flies too, for half", s.lost(), [170 + 43])
    s.p[0].killdraw = True
    s.cast(0, "Aimed Shot", 0, 10, 5)
    eq("on Kill Draw it does not, yet", s.lost(), [213 + 170])
    s = Scene("Ranger", "f", "Both Dice:2")
    s.p[0].killdraw = True
    s.cast(0, "Aimed Shot", 0, 10, 5)
    eq("then it does", s.lost(), [213])
    s = Scene("Ranger", "f", "Both Dice:3")
    s.p[0].cp_max = s.p[0].cp_uses = 1
    s.cast(0, "Aimed Shot", 0, 10, 9, used=False)
    eq("both hit: Steady is back", (s.lost(), s.p[0].cp_uses), ([170 + 85], 1))
    s = Scene("Ranger Tank Mage", "f f", "Borrowed Fire, Both Dice:2").cast(2, "Fireball", 1, 4)
    s.p[0].killdraw = True
    s.cast(0, "Arrow Rain", "front", 10, 9)
    eq("with a borrowed fire both arrows carry it, and it burns as its lender's", (
        [x.split(": ")[1] for x in s.log if x.endswith((": burn", ": borrowed"))], s.lost(), [e.burn_d for e in s.e]),
       (["burn"] * 3, [90 + 45, 80 + 90], [40.0, 40.0]))


@check
def next_time():
    s = Scene("Ranger", "f", "Next Time:1").cast(0, "Aimed Shot", 0, 2)
    eq("a miss costs no mana", (s.p[0].mana, s.p[0].anthem), (100.0, False))
    s.cast(0, "Aimed Shot", 0, 4)
    eq("a graze does", s.p[0].mana, 94.0)
    s = Scene("Ranger", "f", "Next Time:2").cast(0, "Aimed Shot", 0, 2).cast(0, "Aimed Shot", 0, 2, 10)
    eq("after a miss two dice", s.lost(), [170])
    s = Scene("Ranger", "f", "Next Time:3").cast(0, "Aimed Shot", 0, 4)
    eq("a graze counts", (s.p[0].mana, s.p[0].anthem, s.lost()), (100.0, True, [85]))


@check
def light_feet():
    def step_out(step):
        s = Scene("Ranger Mage Tank", "b f", "Light Feet:%d" % step)
        s.p[0].sides, s.e[0].power = 1, 100.0
        return s
    s = step_out(1).foe(0, "Shot", 0, 10, 10)
    eq("she steps aside and shoots back", (s.hurt(), s.lost()), ([60, 0, 0], [100, 0]))
    eq("they may still aim at her", len(G.seen_only(s.p)), 3)
    s = step_out(2).foe(0, "Shot", 0, 10, 10)
    eq("then nobody does", [p.name for p in G.seen_only(s.p)], ["Mage", "Tank"])
    s = step_out(2).foe(0, "Shot", 1, 10)
    eq("her neighbour has no sidestep", s.hurt(), [0, 120, 0])
    s = step_out(3).foe(0, "Shot", 1, 10, 10)
    eq("until step 3", (s.hurt(), s.p[0].sides), ([0, 60, 0], 0))


@check
def opening_shot():
    s = Scene("Ranger", "f f", "Opening Shot:1").cast(0, "Strike", 0, 10).cast(0, "Strike", 0, 10).cast(0, "Aimed Shot", 1, 10)
    eq("her Strike crits an unhurt one", s.lost(), [150 + 100, 170])
    s = Scene("Ranger", "f", "Opening Shot:2").cast(0, "Aimed Shot", 0, 10)
    eq("then any shot", s.lost(), [255])
    s = Scene("Ranger", "f", "Opening Shot:3").dice(10)
    G.opens(s.f)
    eq("a fight opens with a free Strike", s.done().lost(), [150])


@check
def ranger_knots():
    s = Scene("Ranger", "f f", "Odd and Even, Even Odds:1").cast(0, "Aimed Shot", 0, 11)
    eq("an odd die costs nothing", s.p[0].mana, 100.0)
    s.cast(0, "Aimed Shot", 0, 10, 11)
    eq("an even first die does, whatever the second shows", s.p[0].mana, 94.0)
    s = Scene("Ranger Tank", "f", "Marked Prey, Open Season:1").cast(0, "Quarry", 0).cast(1, "Strike", 0, 1, 10)
    eq("a crit on her quarry calls a Follow Shot", s.lost(), [150 + 100])
    s = Scene("Ranger", "f f", "Thorn Rain").cast(0, "Arrow Rain", "front", 10)
    eq("every arrow of the rain is barbed", ["barb" in e.worn for e in s.e], [True, True])


# ---- the run: plain growth, the bar, the offers, the forms

@check
def the_run():
    t = G.DATA["plain"]
    for cls in M.CLASSES:
        if cls not in t:
            continue
        M.D["GROW_PLAIN"] = 0
        a = M.hero(cls, 15)
        M.D["GROW_PLAIN"] = 1
        b = M.hero(cls, 15)
        want = tuple(t[cls][k][0] * (14 // t[cls][k][1]) if k in t[cls] else 0 for k in ("health", "power", "magic", "mana"))
        eq("%s's plain growth at 15, in whole points" % cls, tuple(int(x + 0.5) for x in (
            b.max_hp - a.max_hp, b.power - a.power, b.magic - a.magic, b.max_mana - a.max_mana)), want)
    eq("nobody grows at level 1", M.hero("Tank", 1).max_hp, M.R0.Unit("Tank", M.class_t("Tank"), 1, 0, M.K["HERO_BASE"], gear=M.R0.gear(1)).max_hp)
    kit = G.carried("Mage", 5, None, {})
    eq("Explosion no longer takes Fireball's place", ("Fireball" in kit, "Explosion" in kit), (True, True))
    full = [n for lv, n in M.template("Mage")["kit"]]
    late = G.carried("Mage", 15, None, {})
    held = G.carried("Mage", 15, None, {"Explosion": "Slow Fuse"})
    eq("four spells; one with a form is never let go", (len(late), "Explosion" in late, "Explosion" in held, len(held)), (5, False, True, 5))
    eq("(she learns six)", len(full) - 1, 6)

    class Rolls:                            # the units as laid out, and how many picks were made
        def __init__(self, *u):
            self.u, self.n = list(u), 0

        def unit(self):
            return self.u.pop(0)

        def pick(self, w):
            self.n += 1
            return 0
    u = M.hero("Mage", 15)
    state = {"grown": {}, "knotwait": {}}
    r = Rolls()
    eq("an offer with nothing held: three picks and the taker's", (G.offer(u, 0, 2, state, r), r.n), ("Twin Flame", 4))
    r = Rolls(0.0)
    eq("a card held: the first slot leans to its next step", (G.offer(u, 0, 4, state, r), state["grown"][0]["cards"]), ("Twin Flame", {"Twin Flame": 2}))
    state["grown"][0]["cards"] = {"Overdraw": 1, "Quickstone": 1}
    r = Rolls(0.99, 0.0)
    G.offer(u, 0, 6, state, r)
    eq("both of a knot's cards held: it may be shown (the first pick of the knots', two more, the taker's)", (r.n, state["knotwait"][0]), (4, 0))
    party = [u]
    state = {"grown": {}, "knotwait": {}}
    G.evolve(party, state, Rolls())
    eq("a form after a boss: the first spell on the bar that has none", state["grown"][0]["forms"], {u.kit[1]["name"]: G.OF_SPELL[u.kit[1]["name"]][0]})
    G.evolve(party, state, Rolls())
    eq("then another", len(state["grown"][0]["forms"]), 2)
    u.grown["trophy"] = None
    w = M.hero("Warrior", 9)
    w.grown["trophy"] = "Wolf"
    G.after_fight([w], state)
    eq("a trophy is kept for the run", (state["grown"][0]["trophy"], "turn" in w.ev), ("Wolf", True))
    band = M.make_party(M.written_party("Mage+Mage+Healer+Healer"), 5, None, dict(grown={}, styles=()))
    s = next(p for p in band if p.rank == "front")
    was = s.armour
    G.evolve(band, {"grown": {}, "knotwait": {}}, Rolls())
    eq("whoever stands in for a front that has nobody keeps that Armour after an evolution", (s.armour, was - s.base_armour), (was, M.D["FRONT_ARMOUR"]))


@check
def one_after_another():
    """The questions asked hero by hero (Asked.first). Nobody holds anything, so a deal is three picks; whoever holds one card with a step left: a unit, and a
    pick for each slot whichever way it falls, four. PicksTest plays the same with the same number of draws."""
    class Counts:                           # every draw is counted; a unit is high (no lean to the card held), a pick the first
        n = 0

        def unit(self):
            self.n += 1
            return 0.99

        def pick(self, w):
            self.n += 1
            return 0
    r = Counts()
    a = G.Asked([M.hero(c, 3) for c in ("Tank", "Warrior", "Mage", "Healer")], {"grown": {}, "knotwait": {}}, r)
    a.levels(3)
    tank = a.table
    eq("a card for each: the first in seat order is dealt his", (a.asks(), tank[1], len(tank[2]), r.n), (0, 3, 3, 3))
    eq("the Mage is put first: hers are dealt", (a.first(2), a.asks(), r.n), (True, 2, 6))
    a.levels(4)
    eq("another level is due now: nobody's turn, nothing drawn", (a.asks(), a.table[1], r.n), (2, 3, 6))
    a.take(0, worn=True)
    eq("all of hers in a row: the next level's is dealt when the last is taken", (a.asks(), a.table[1], r.n), (2, 4, 10))
    a.take(0, worn=True)
    eq("then by seats again: the Tank finds the cards that lay before him, and nothing is drawn", (a.table, r.n), (tank, 10))
    a.first(3)
    healer = a.table
    eq("he walks on to the Healer", (healer[:2], r.n), ((3, 3), 13))
    a.first(0)
    eq("and back: the same cards", (a.table, r.n), (tank, 13))
    a.take(1, worn=True)
    eq("the Tank's next", (a.asks(), a.table[1], r.n), (0, 4, 17))
    late = a.table
    a.first(3)
    eq("the Healer's have waited too", (a.table, r.n), (healer, 17))
    eq("who has nothing left cannot be put first: the first by the seats is asked", (a.first(2), a.table, r.n), (False, late, 17))
    r = Counts()
    b = G.Asked([M.hero(c, 5) for c in ("Tank", "Warrior", "Mage", "Healer")], {"grown": {}, "knotwait": {}}, r)
    b.big()
    b.levels(6)
    eq("in seat order both kinds are open at once, as ever", (b.form[0], b.table[:2], r.n), (0, (0, 6), 3))
    tank = b.table
    b.first(1)
    eq("hero by hero one question is open: the Warrior's form comes before his card", (b.form[0], b.table, r.n), (1, None, 3))
    spell = b.party[1].kit[1]["name"]
    b.become(spell, G.OF_SPELL[spell][0])
    eq("then his card", (b.form, b.table[:2], r.n), (None, (1, 6), 6))
    b.take(0)
    eq("then the Tank's form", (b.form[0], b.table), (0, None))
    spell = b.party[0].kit[1]["name"]
    b.become(spell, G.OF_SPELL[spell][0])
    eq("and the cards that lay before him", (b.table, r.n), (tank, 6))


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


def whole_runs(n=20):
    """Whole runs with growth on, each offer, form, card and fight as it falls: nothing a hero comes by stops the rules."""
    for kind in ("coop", "solo", "Tank+Warrior+Ranger+Healer"):
        rng, ends = M.Rng(5), []
        name = M.written_party(kind) if "+" in kind else kind
        for i in range(n):
            try:
                ends.append(M.run(name, rng, 2)["cleared"] >= 0)
            except Exception as e:                      # noqa: BLE001
                import traceback
                at = traceback.extract_tb(e.__traceback__)[-1]
                ends.append("run %d: %r in %s, line %d" % (i + 1, e, at.name, at.lineno))
                break
        eq("%d whole runs of %s are played to their end" % (n, kind), ends, [True] * n)


def run(word=None):
    """Plays every check whose name has the word; (how many held, the lines of those that did not)."""
    was = dict(M.D)
    M.setting("SET", M.BEFORE)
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
        if word is None or word in "whole_runs":
            whole_runs()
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
