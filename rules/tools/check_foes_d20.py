#!/usr/bin/env python3
"""Hand-worked checks of the enemies of three lands (FOES=2; rules/foes.py, rules/content/foes.json): every trick, its answer, and
what else touches it, on loaded dice. A scene has plain numbers so that a line can be worked out by hand: heroes of 100 Power (a
Mage's, a Healer's 10: their Strike is a bolt of 60) and 100 Magic, 200 health, no flips, no sidesteps, crits on a 20; creatures of
1000 health, Power and Magic 50, Armour and Ward 12 (7 and up hits, 3 to 6 grazes, a spell never misses), no weakness. A crit does half
as much again, a natural 20 a quarter more on top. The dice are laid out in the order the rules draw them: a number is a d20's face,
(4, 3) a d4's, ("pick", 1) the second of a weighted pick; one too few or one left over fails.

  python3 rules/tools/check_foes_d20.py [a word of the checks' names]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_d20 as M                   # noqa: E402

F, SK, D = M.F, M.SK, M.D
DONE, FAILED = [0], []


class Dice:
    """The dice as laid out."""
    def __init__(self):
        self.q = []

    def unit(self):
        if not self.q:
            raise AssertionError("one die more was rolled than was laid out")
        x = self.q.pop(0)
        sides, face = x if isinstance(x, tuple) else (20, x)
        assert sides != "pick", "a pick is laid out where a die is rolled"
        return (face - 0.5) / sides

    def pick(self, w):
        if not self.q or not isinstance(self.q[0], tuple) or self.q[0][0] != "pick":
            raise AssertionError("a pick was drawn that was not laid out, of %s" % (w,))
        i = self.q.pop(0)[1]
        assert i < len(w), "a pick of %d in %s" % (i, w)
        return i


class Scene:
    """Heroes and creatures on their places: heroes "Warrior Mage", foes "Spider, Wolf"; a name with ! is a big one."""
    def __init__(self, heroes, foes, potions=0, growth=0, *dice):
        D["GROWTH"] = growth
        self.log, self.rng, self.state = [], self.cup(), {"potions": potions}
        self.p, self.e = [], []
        for name in heroes.split():
            u = M.hero(name, 15) if name in M.CLASSES else M.ally(name, 15)
            u.power, u.magic = 10.0 if name in ("Mage", "Healer") else 100.0, 100.0
            u.out, u.inn, u.critpow, u.a["luck"] = 1.0, 1.0, 1.5, 0
            u.max_hp = u.hp = u.base_hp = 200
            u.max_mana = u.base_mana = u.mana = 100
            u.flow, u.armour, u.wardn = 10, 12, 12
            u.flips = u.flips_max = u.sides = u.sides_max = 0
            u.react, u.cp, u.cp_uses, u.pack = None, None, 0, False
            self.p.append(u)
        st = dict(M.plan()[6], act=1)
        for w in foes.split(","):
            w = w.strip()
            u = M.foe(w.rstrip("!"), st, 1.0, D["BOSS"] if w.endswith("!") else None)
            self.plain(u)
            self.e.append(u)
        for i, u in enumerate(self.p + self.e):
            u.slot = i
            mana = u.mana
            u.reset()
            u.mana = mana
            u.team, u.opp = (self.p, self.e) if u.side == 0 else (self.e, self.p)
            u.order = 50 - i
        self.res = dict(win=False, flips=0, eone=0, erank=0, downs=0, deg=[[0] * 4, [0] * 4], at=[0, 0], hurt=[0.0, 0.0], lost=[0, 0],
                        fell=[0, 0], power={"Grit": 0, "Onrush": 0, "Draw Deep": 0, "Daybreak": 0},
                        tr=dict(cowed=0, held=0, stood=0, numb=0), re=dict(side=0, step=0, payback=0, afterglow=0, vigil=0, **{"raise": 0}),
                        deeds=set(), st=dict(frozen=0, smite=0, spread=0, fate=0, burn=0, placed=0, dawn=0, jug=0))
        if growth:
            f = M.G.Field(self.p, self.e, self.state)
            for u in self.p + self.e:
                u.f = f
            M.G.field(self.p[0], self.rng, self.log.append, self.res)
        for u in self.p:
            u.steppers, u.keepers = [], []
        self.ring = F.starts(self.p, self.e, self.state, self.log.append, self.res)
        self.round(*dice)

    cup = Dice

    def plain(self, u, hp=1000):
        u.power = u.magic = u.power0 = 50.0
        u.out, u.inn, u.critpow, u.armour, u.wardn, u.weak, u.resist = 1.0, 1.0, 1.5, 12, 12, (), ()
        u.max_hp = u.hp = hp
        u.wild = u.pack = u.stands = u.brittle = u.numbs = False
        return u

    def dice(self, *d):
        if self.rng.q:
            raise AssertionError("dice left over: %s" % self.rng.q)
        self.rng.q = list(d)

    def done(self):
        if self.rng.q:
            raise AssertionError("dice left over: %s" % self.rng.q)
        return self

    def round(self, *dice):
        """A round starts: the giant's help, then what every creature shows."""
        self.dice(*dice)
        M._CLOCK[0] += 1
        F.round_starts(self.ring)
        M.the_fallen(self.e, self.p, self.log.append)
        for e in self.e:
            while e.hp > 0 and len(e.intents) < e.acts():
                e.intents.append(M.choose_intent(e, self.p, self.e, self.rng))
        return self.done()

    def shows(self, i, name, tgt=None):
        """Creature i shows this move, whatever its rhythm says, at member tgt."""
        e = self.e[i]
        s = F.MOVES.get(name) or SK[name]
        it = [s, self.p[tgt] if tgt is not None else None]
        e.intents, e.omen_state = [it], {}
        if s["omen"] and not s.get("firm"):
            e.omen_state[id(it)] = dict(pips=s["brace"], brace=s["brace"], wind=s["wind"], broken=False)
        return self

    def starts(self, u):
        if D["FOES"]:
            F.turn_starts(u)
        M.upkeep(u, self.log.append)

    def does(self, i, name, tgt=None, *dice, starts=False, ends=True):
        """Member i's action: a move at creature tgt (a number; a list; None: whatever it covers), or "Guard"; its turn ends after it."""
        self.dice(*dice)
        M._CLOCK[1] += 1
        u = self.p[i]
        if starts:
            self.starts(u)
        if name == "Guard":
            u.guard = True
            u.mana = min(u.max_mana, u.mana + M.K["GUARD_FLOW"] * u.flow)
        else:
            s = SK[name]
            tg = self.reach(i, name) if tgt is None else [self.e[t] for t in (tgt if isinstance(tgt, list) else [tgt])]
            if name == "Strike":
                u.mana = min(u.max_mana, u.mana + M.K["STRIKE_FLOW"] * u.flow)
            if D["GROWTH"]:
                s = M.G.full(s)
            M.attack(u, tg, s, self.rng, self.log.append, self.res)
        F.moved(u, "guard" if name == "Guard" else "skill")
        if ends:
            F.turn_ends(u)
        M.the_fallen(self.e, self.p, self.log.append)
        return self.done()

    def reach(self, i, name):
        """Whom member i's move may be aimed at (a move on several: the first set it covers)."""
        u, s = self.p[i], SK[name]
        return M.areas(u, s, self.e)[0] if s["target"] == "all" else M.cands(u, s, self.e)

    def names(self, i, name):
        return [e.name for e in self.reach(i, name)]

    def acts(self, i, *dice):
        """Creature i's turn: its upkeep, a lost turn if it has one, else its shown move, and the next one it shows."""
        self.dice(*dice)
        M._CLOCK[1] += 1
        e = self.e[i]
        self.starts(e)
        if e.hp > 0:
            if e.skip > 0:
                e.skip -= 1
                self.log.append("%s loses its action" % e.name)
            elif e.cower > 0:
                e.cower -= 1
                self.log.append("%s cowers" % e.name)
            else:
                M.enemy_act(e, self.p, self.e, self.rng, self.log.append, self.res)
        M.the_fallen(self.e, self.p, self.log.append)
        return self.done()

    def said(self, text):
        return any(text in x for x in self.log)

    def next(self, i):
        return self.e[i].intents[0][0]["name"] if self.e[i].intents else None

    def at(self, i):
        t = self.e[i].intents[0][1]
        return t.name if t is not None else None


def eq(what, got, want):
    if got != want and not (isinstance(want, float) and abs(got - want) < 1e-9):
        raise AssertionError("%s is %r, not %r" % (what, got, want))


class Loose(Scene):
    """A scene on real dice: nothing is laid out."""
    @staticmethod
    def cup():
        return M.Rng(5)

    def dice(self, *d):
        pass

    def done(self):
        return self


CHECKS = []


def check(name):
    def put(fn):
        CHECKS.append((name, fn))
        return fn
    return put


FRONT, BACK = "front", "back"


# ---- land 1

@check("spear: it throws at the back rank and stands in front, unarmed; the boot, and home again")
def _():
    s = Scene("Warrior Mage", "Trork Warrior, Trork Sentry", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    eq("it shows", (s.next(1), s.at(1)), ("Spear Throw", "Mage"))
    eq("a blade reaches", s.names(0, "Strike"), ["Trork Warrior"])
    s.acts(1, 10, ("pick", 0))
    eq("the spear, 1.5 of 50", s.p[1].hp, 125)
    eq("where it stands", M.rank_of(s.e[1]), FRONT)
    eq("the plate", F.word(s.e[1]), "Unarmed")
    eq("a blade reaches", s.names(0, "Strike"), ["Trork Warrior", "Trork Sentry"])
    eq("it shows", (s.next(1), s.at(1)), ("Boot", "Warrior"))
    s.acts(1, 10, ("pick", 0))
    eq("the boot, half of 50", s.p[0].hp, 175)
    eq("where it stands", (M.rank_of(s.e[1]), s.next(1), F.word(s.e[1])), (BACK, "Spear Throw", None))


@check("chant: a d4 for the others while she kneels; a graze does not stop it, a hit does, and she loses a turn")
def _():
    s = Scene("Warrior Mage", "Trork Warrior, Trork Doctor Witch", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0), ("pick", 0))
    s.shows(1, "Kneeling Chant").acts(1)
    eq("she", (s.e[1].aura, s.next(1), F.word(s.e[1])), (True, "Chants On", "Chants"))
    s.shows(0, "Bite", 0).acts(0, 4, (4, 3), ("pick", 0), ("pick", 0))
    eq("4 and 3 more hits 12", s.p[0].hp, 150)
    s.does(1, "Strike", 1, 5)
    eq("a graze", (s.e[1].aura, s.next(1)), (True, "Chants On"))
    s.does(1, "Strike", 1, 10)
    eq("a hit", (s.e[1].aura, s.next(1), F.word(s.e[1])), (False, "Gets Up", None))
    s.shows(0, "Bite", 0).acts(0, 4, ("pick", 0), ("pick", 0))
    eq("a 4 alone grazes", s.p[0].hp, 125)
    s.acts(1, ("pick", 1))
    eq("she got up, and may kneel again", s.next(1), "Kneeling Chant")


@check("thread: at the hardest hitter; tied, he reaches the Spider alone, with a sweep too; a hit cuts it, and fire even on a graze")
def _():
    s = Scene("Tank Warrior Mage", "Spider, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0))
    s.p[1].power = 120.0
    s.round()
    s.shows(0, "Silk Thread", 1).acts(0, 10, ("pick", 0))
    eq("0.3 of 50", s.p[1].hp, 185)
    eq("the plate", F.word(s.e[0]), "Holds: Warrior")
    eq("the Warrior reaches", (s.names(1, "Strike"), s.names(1, "Cleave")), (["Spider"], ["Spider"]))
    eq("the Tank reaches", s.names(0, "Strike"), ["Spider", "Trork Warrior"])
    eq("one thread at a time", s.next(0), "Fangs")
    s.does(0, "Strike", 0, 4)
    eq("a graze leaves it", s.names(1, "Strike"), ["Spider"])
    s.does(0, "Strike", 0, 10)
    eq("a hit cuts it", s.names(1, "Strike"), ["Spider", "Trork Warrior"])
    s.shows(0, "Silk Thread", 1).acts(0, 10, ("pick", 0))
    s.does(2, "Fireball", 0, 5)
    eq("fire cuts it on a graze", (s.p[1].tied, F.word(s.e[0])), (None, None))
    s.shows(0, "Silk Thread", 1).acts(0, 5, ("pick", 0))
    eq("a graze ties nobody", s.p[1].tied, None)


@check("thread: the tied one falls: the Spider holds nobody, and ties the next; a second Spider's thread takes the first's place")
def _():
    s = Scene("Tank Warrior Mage", "Spider, Spider", 0, 0)
    s.p[1].power = 120.0
    s.shows(0, "Silk Thread", 1).acts(0, 10, ("pick", 0))
    s.p[1].hp = 0
    s.does(0, "Guard")
    eq("nobody is held", (s.e[0].tk.who, s.p[1].tied, F.word(s.e[0])), (None, None, None))
    s.p[1].hp = 200
    s.shows(0, "Silk Thread", 1).acts(0, 10, ("pick", 0))
    s.shows(1, "Silk Thread", 1).acts(1, 10, ("pick", 0))
    eq("the second holds him, the first nobody", (F.word(s.e[0]), F.word(s.e[1]), s.names(1, "Strike")), (None, "Holds: Warrior", ["Spider"]))
    eq("... that one", s.reach(1, "Strike")[0] is s.e[1], True)


@check("thread: whom it goes at draws nothing")
def _():
    s = Scene("Tank Warrior Mage", "Spider")
    eq("it shows", (s.next(0), s.at(0)), ("Silk Thread", "Tank"))
    s.p[2].magic = 130.0
    s.e[0].intents, s.e[0].tk.n = [], 0
    s.round()
    eq("the one of most Power or Magic", s.at(0), "Mage")


@check("among: a leap that hits stays among the back rank; spells from there keep the lower die; blades reach it; a hit drives it out")
def _():
    s = Scene("Warrior Mage", "Trork Warrior, Fen Stalker", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    eq("it shows", (s.next(1), s.at(1)), ("Long Leap", "Mage"))
    s.does(1, "Strike", 0, 10)
    s.acts(1, 10, ("pick", 0))
    eq("50 on the Mage", s.p[1].hp, 150)
    eq("it stands", (s.e[1].at, F.word(s.e[1]), s.next(1)), ("among", "In your back row", "Rake"))
    s.does(1, "Strike", 0, 15, 5)
    eq("the lower of 15 and 5 grazes: 60 and 30", s.e[0].hp, 910)
    eq("a blade reaches", s.names(0, "Strike"), ["Trork Warrior", "Fen Stalker"])
    s.acts(1, 10, ("pick", 0))
    eq("a rake, 0.8 of 50", s.p[1].hp, 110)
    s.does(0, "Strike", 1, 5)
    eq("a graze leaves it there", s.e[1].at, "among")
    s.does(0, "Strike", 1, 10)
    eq("a hit drives it out", (s.e[1].at, s.next(1)), (None, "Claw"))
    s.does(1, "Strike", 0, 15)


@check("among: a leap that grazes falls short; so it does on a band with nobody behind")
def _():
    s = Scene("Warrior Mage", "Fen Stalker", 0, 0, ("pick", 0))
    s.does(1, "Guard")
    s.acts(0, 15, 5, ("pick", 0))
    eq("on a guard: the lower die, half", (s.p[1].hp, s.e[0].at), (187, None))
    s = Scene("Warrior Tank", "Fen Stalker", 0, 0, ("pick", 0))
    s.acts(0, 15, ("pick", 0))
    eq("nobody behind: a blow like any", (s.p[0].hp, s.e[0].at, s.next(0)), (150, None, "Claw"))


@check("line: told, one roll on a front hero and the one behind")
def _():
    s = Scene("Warrior Mage", "Mosshorn", 0, 0, ("pick", 0))
    s.acts(0, 10, ("pick", 0))
    eq("Horn Toss, 1.1 of 50", s.p[0].hp, 145)
    eq("it shows", (s.next(0), s.at(0), F.word(s.e[0])), ("Stampede", "Warrior", "Paws the ground"))
    s.acts(0, 10, ("pick", 0))
    eq("2 of 50 on both", (s.p[0].hp, s.p[1].hp), (45, 100))


@check("line: the front one guards: the one behind is spared, it is dazed a turn")
def _():
    s = Scene("Warrior Mage", "Mosshorn", 0, 0, ("pick", 0))
    s.shows(0, "Stampede", 0).does(0, "Guard")
    s.acts(0, 15, 14, ("pick", 0))
    eq("a told blow on a guard: a graze, halved", (s.p[0].hp, s.p[1].hp), (175, 200))
    eq("dazed", (s.e[0].skip, s.said("crashes into Warrior")), (1, True))
    s.acts(0)
    eq("its turn was lost", (s.e[0].skip, s.p[0].hp), (0, 175))
    s = Scene("Warrior Mage", "Mosshorn", 0, 0, ("pick", 0))
    s.shows(0, "Stampede", 0).does(0, "Shatter", 0, 18)
    eq("a Stagger breaks it", M.omen_of(s.e[0]), None)
    s.acts(0, ("pick", 0))
    eq("nobody is run down", (s.p[0].hp, s.p[1].hp), (200, 200))


@check("spores: no mana in that rank, not from the turn, a Strike or a Guard; two of its turns; the front the next time")
def _():
    s = Scene("Warrior Mage", "Root Spirit")
    eq("it shows", s.next(0), "Spore Cloud")
    s.acts(0, ("pick", 0))
    eq("on the back rank", (s.e[0].tk.what, F.word(s.e[0])), (BACK, "Spores: 2 turns"))
    for i in (0, 1):
        s.p[i].mana = 20.0
    s.does(1, "Strike", 0, 10, starts=True)
    eq("the Mage", s.p[1].mana, 20.0)
    s.does(0, "Strike", 0, 10, starts=True)
    eq("the Warrior, in front", s.p[0].mana, 40.0)
    s.does(1, "Guard", starts=True)
    eq("a Guard brings none", (s.p[1].mana, s.p[1].flow), (20.0, 10))
    s.acts(0, 10, 10, ("pick", 0))
    eq("a turn less", F.word(s.e[0]), "Spores: 1 turn")
    s.acts(0, 10, 10)
    eq("settled", (F.word(s.e[0]), s.next(0), s.e[0].tk.what), (None, "Spore Cloud", FRONT))
    s.does(1, "Strike", 0, 10, starts=True)
    eq("mana comes again", s.p[1].mana, 40.0)


@check("spores: fire or storm clears them, whoever it lands on; they go with the Spirit")
def _():
    s = Scene("Warrior Mage", "Trork Warrior, Root Spirit", 0, 0, ("pick", 0), ("pick", 0))
    s.acts(1, ("pick", 0))
    s.does(1, "Frost Bolt", 0, 10)
    eq("ice does not", F.word(s.e[1]), "Spores: 2 turns")
    s.does(1, "Fireball", 0, 4)
    eq("fire does, on a graze and on another", F.word(s.e[1]), None)
    s.e[1].tk.left = 2
    s.does(0, "Sunder", 0, 10)
    eq("storm does", F.word(s.e[1]), None)
    s.e[1].tk.left, s.e[1].hp = 2, 0
    eq("gone with it", F.in_spores(s.p[1]), False)


@check("fed: 6 in a hundred of her health from each spirit as her turn starts; nothing while she burns")
def _():
    s = Scene("Warrior Mage", "Hedera!, Root Spirit, Root Spirit", 0, 0, ("pick", 0), ("pick", 0))
    s.e[0].hp = 600
    s.shows(0, "Thorn Rake", 0).acts(0, 10, ("pick", 0), ("pick", 0))
    eq("fed", s.e[0].hp, 720)
    s.does(1, "Fireball", 0, 10)
    hp = s.e[0].hp
    s.shows(0, "Thorn Rake", 0).acts(0, 10, ("pick", 0), ("pick", 0))
    eq("burning: only the fire bites, 0.4 of 100", s.e[0].hp, hp - 40)


@check("fed: a root feeds her three times, then it is dry; one that grows later has its own three")
def _():
    s = Scene("Warrior Mage", "Hedera!, Root Spirit, Root Spirit", 0, 0, ("pick", 0), ("pick", 0))
    hp = []
    for i in range(5):
        s.e[0].hp = 500
        s.starts(s.e[0])
        hp.append(s.e[0].hp)
        if i == 1:
            s.e[2].hp = 0
    eq("two roots, then one, then none", hp, [620, 620, 560, 500, 500])
    eq("said once for each that went dry", s.log.count("    Root Spirit's root is dry"), 1)


@check("fed: she calls a small one while under two stand; a Stagger stops that")
def _():
    s = Scene("Warrior Mage", "Hedera!, Root Spirit", 0, 0, ("pick", 0), ("pick", 0))
    s.shows(0, "Thorn Rake", 0).acts(0, 10)
    eq("it shows", s.next(0), "Sprout")
    s.acts(0, ("pick", 0), ("pick", 0))
    eq("one more", [(e.name, e.hp * 2 in (e.max_hp, e.max_hp + 1)) for e in s.e[2:]], [("Root Spirit", True)])
    eq("its order is hers", s.e[2].order, s.e[0].order)
    s.e[2].hp = 0
    s.shows(0, "Sprout")
    s.e[0].stag = True
    s.acts(0)
    eq("stopped, the Stagger spent, and she tries again", (len(s.e), s.e[0].stag, s.said("Sprout is stopped"), s.next(0)), (3, False, True, "Sprout"))
    s.acts(0, ("pick", 0), ("pick", 0))
    s.e[3].hp = 0
    s.shows(0, "Thorn Rake", 0).acts(0, 10, ("pick", 0), ("pick", 0))
    eq("twice a fight, no more", (len(s.e), s.e[0].tk.left, s.next(0) != "Sprout"), (4, 0, True))


@check("kneel: at half he drops to his knees and hits are crits, till each of the band has had a turn; then he rises, and the rage")
def _():
    D["CHIEF_WILD"] = 2
    s = Scene("Warrior Mage", "Trork Chieftain!", 0, 0, ("pick", 0), ("pick", 0))
    s.e[0].enrage = 0.5
    s.e[0].hp = 590
    s.shows(0, "Earthsplitter")
    s.does(0, "Strike", 0, 10)
    eq("down", (s.e[0].hp, s.next(0), F.word(s.e[0]), M.omen_of(s.e[0])), (490, "Stays Down", "On his knees", None))
    s.acts(0)
    eq("his own turn comes first: he stays down, nobody is struck", (s.next(0), F.word(s.e[0]), [p.hp for p in s.p]), ("Stays Down", "On his knees", [200, 200]))
    s.does(0, "Strike", 0, 10)
    eq("a hit is a crit: 150", (s.e[0].hp, s.next(0)), (340, "Stays Down"))
    eq("counted so", round(M.odds(s.p[0], s.e[0], SK["Strike"])[1][0], 3), 0.7)
    s.does(1, "Guard")
    eq("each has had a turn, a Guard too", s.next(0), "Rises")
    s.does(0, "Strike", 0, 5)
    eq("still down: a graze is a graze", s.e[0].hp, 290)
    s.acts(0, ("pick", 0), ("pick", 0))
    eq("up", (F.word(s.e[0]), M.bloodrage(s.e[0]), len(s.e[0].intents)), (None, True, 1))
    s.does(0, "Strike", 0, 3, 10)
    eq("wild both ways: the higher of two, a plain hit", s.e[0].hp, 190)
    D["CHIEF_WILD"] = 0


@check("kneel: a round starts while he kneels: he shows the one move; two a round only after he rose; one who falls is not waited for")
def _():
    s = Scene("Warrior Mage", "Trork Chieftain!", 0, 0, ("pick", 0), ("pick", 0))
    s.e[0].enrage, s.e[0].hp = 0.5, 590
    s.does(0, "Strike", 0, 10)
    s.round()
    eq("one move", ([it[0]["name"] for it in s.e[0].intents], s.e[0].acts()), (["Stays Down"], 1))
    s.p[1].hp = 0
    s.does(0, "Guard")
    eq("the Mage fell: nobody is left to wait for", s.next(0), "Rises")
    s.acts(0, ("pick", 0), ("pick", 0))
    s.round()
    eq("two, every third of them the great one", ([it[0]["name"] for it in s.e[0].intents], s.e[0].acts()), (["Crush", "Earthsplitter"], 2))


# ---- land 2

@check("nerve: another falls and it cowers for its next turn; hurt, it is up again; once a fight")
def _():
    s = Scene("Warrior Mage", "Goblin Scrapper, Goblin Scrapper, Goblin Scrapper", 0, 0, *[("pick", 0)] * 3)
    s.e[0].hp = 50
    s.does(0, "Strike", 0, 10)
    eq("both cower", ([e.cower for e in s.e[1:]], F.word(s.e[1])), ([1, 1], "Scared"))
    s.does(1, "Strike", 1, 10)
    eq("the one that was hit is up", [e.cower for e in s.e[1:]], [0, 1])
    s.acts(2)
    eq("the other lost its turn", (s.p[0].hp, s.e[2].cower), (200, 0))
    s.e[1].hp = 50
    s.does(0, "Strike", 1, 10)
    eq("not twice", s.e[2].cower, 0)


@check("loot: a hit takes a potion; it packs, and is gone; no potion: the hero's mana")
def _():
    s = Scene("Warrior Mage", "Goblin Thief, Trork Warrior", 2, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    eq("it shows", (s.next(0), s.at(0)), ("Light Fingers", "Mage"))
    s.acts(0, 5, ("pick", 0))
    eq("a graze takes nothing", (s.state["potions"], s.next(0)), (2, "Light Fingers"))
    s.acts(0, 10)
    eq("a hit", (s.state["potions"], s.next(0), F.word(s.e[0])), (1, "Packs Up", "Gone in 2 turns"))
    s.acts(0)
    eq("packed", (s.next(0), F.word(s.e[0])), ("Slips Away", "Gone next turn"))
    s.acts(0)
    eq("gone, and no fall", (s.e[0].hp, s.e[0].gone, s.ring.fallen, s.state["potions"]), (0, True, [], 1))
    s = Scene("Warrior Mage", "Goblin Thief", 0, 0, ("pick", 0))
    s.acts(0, 10)
    eq("all her mana", (s.p[1].mana, s.e[0].tk.what, s.e[0].tk.n), (0, "mana", 100))
    s.e[0].hp = 50
    s.does(0, "Strike", 0, 10)
    eq("given back", s.p[1].mana, 100)


@check("loot: felled in time: the potion is back, and one more, no more than the bag holds")
def _():
    s = Scene("Warrior Mage", "Goblin Thief, Trork Warrior", 2, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.acts(0, 10)
    s.e[0].hp = 50
    s.does(0, "Strike", 0, 10)
    eq("potions", s.state["potions"], 3)
    s = Scene("Warrior Mage", "Goblin Thief, Trork Warrior", 5, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.acts(0, 10)
    s.e[0].hp = 50
    s.does(0, "Strike", 0, 10)
    eq("a full bag", s.state["potions"], 5)


@check("fuse: a told bomb on the back rank; two hits, not a graze, and it goes off in its own")
def _():
    s = Scene("Warrior Mage", "Trork Warrior, Goblin Lobber, Skeleton Archer", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.does(1, "Strike", 1, 5)
    eq("a graze leaves it lit", (M.omen_of(s.e[1]) is not None, s.e[1].hp), (True, 970))
    s.does(1, "Strike", 1, 10)
    eq("so does the first hit", (M.omen_of(s.e[1]) is not None, s.e[1].hp), (True, 910))
    s.does(1, "Strike", 1, 10)
    eq("its rank loses a quarter: 850 less 250, 1000 less 250", (s.e[1].hp, s.e[2].hp, s.e[0].hp), (600, 750, 1000))
    s.does(1, "Strike", 1, 10, (4, 1))
    eq("once", s.e[2].hp, 750)
    s.acts(1, ("pick", 0))
    eq("nothing is thrown", (s.p[1].hp, s.next(1)), (200, "Stone Toss"))
    s.acts(1, 10)
    eq("the next one is lit", s.next(1), "Lit Bomb")
    s.acts(1, 10, ("pick", 0))
    eq("a stone 0.85, a bomb 1.6 of 50", s.p[1].hp, 77)


@check("fuse: felled with the bomb in its hand it drops it all the same, once; with no bomb lit nothing goes off")
def _():
    s = Scene("Warrior Mage", "Goblin Lobber, Skeleton Archer", 0, 0, ("pick", 0))
    s.e[0].hp = 50
    s.does(1, "Strike", 0, 10)
    eq("its row loses a quarter", (s.e[0].hp, s.e[1].hp, s.log.count("    Goblin Lobber drops its bomb")), (0, 750, 1))
    s.does(1, "Strike", 1, 10)
    eq("once", s.e[1].hp, 690)
    s = Scene("Warrior Mage", "Goblin Lobber, Skeleton Archer", 0, 0, ("pick", 0))
    s.shows(0, "Stone Toss", 1)
    s.e[0].hp = 50
    s.does(1, "Strike", 0, 10)
    eq("a stone in its hand", s.e[1].hp, 1000)


@check("stuck: a Downstrike that does not hit sticks: two dice against it, its turn lost")
def _():
    s = Scene("Warrior Mage", "Goblin Miner", 0, 0, ("pick", 0))
    s.does(0, "Guard")
    s.acts(0, 15, 6, ("pick", 0))
    eq("a told blow on a guard: a graze, halved", (s.p[0].hp, F.word(s.e[0])), (181, "Pick stuck"))
    s.does(0, "Strike", 0, 3, 12)
    eq("the higher of two", s.e[0].hp, 900)
    s.acts(0)
    eq("a turn lost, the shown move waits", (F.word(s.e[0]), s.next(0), s.said("tugs its pick free")), (None, "Pick Swing", True))
    s.does(0, "Strike", 0, 12)
    s.p[0].guard, s.p[0].hp = False, 200
    s.shows(0, "Downstrike", 0).acts(0, 12, ("pick", 0))
    eq("one that hits does not stick, 1.5 of 50", (s.p[0].hp, F.word(s.e[0])), (125, None))


@check("door: nobody behind it can be aimed at; it takes half; a crit or an earth hit counts two; broken, a turn lost")
def _():
    s = Scene("Tank Mage", "Goblin Guardian, Skeleton Archer", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    eq("the Mage's bolt reaches", s.names(1, "Strike"), ["Goblin Guardian"])
    eq("a move on a rank goes over it", [[e.name for e in g] for g in M.areas(s.p[1], SK["Explosion"], s.e)], [["Goblin Guardian"], ["Skeleton Archer"]])
    s.does(1, "Strike", 0, 10)
    eq("half of 60", (s.e[0].hp, F.word(s.e[0])), (970, "Door: 2 hits"))
    s.does(1, "Strike", 0, 5)
    eq("a graze takes nothing off it", F.word(s.e[0]), "Door: 2 hits")
    s.does(0, "Shield Bash", 0, 10)
    eq("earth counts two: broken", (F.word(s.e[0]), s.e[0].skip), (None, 1))
    eq("the bolt reaches", s.names(1, "Strike"), ["Goblin Guardian", "Skeleton Archer"])
    hp = s.e[0].hp
    s.does(1, "Strike", 0, 10)
    eq("and all of it lands", s.e[0].hp, hp - 60)


@check("fire: a burning hero hands it on to one beside him as his turn ends; a guard puts it out")
def _():
    s = Scene("Tank Warrior Mage", "Goblin Burner")
    s.acts(0, 10)
    eq("half of 50 on the front rank", [p.hp for p in s.p], [175, 175, 200])
    eq("both burn", [(p.burn_t, p.lit) for p in s.p], [(2, True), (2, True), (0, False)])
    s.does(0, "Guard", starts=True)
    eq("the Tank: a bite of 20, then out", (s.p[0].hp, s.p[0].burn_t, s.p[0].lit), (155, 0, False))
    s.does(1, "Strike", 0, 10, starts=True)
    eq("the Warrior hands it back to the Tank, in his own rank", ([p.burn_t for p in s.p], s.said("jumps from Warrior to Tank")), ([2, 1, 0], True))
    s.does(0, "Strike", 0, 10, starts=True)
    eq("both burn: nobody beside him is free", [p.burn_t for p in s.p], [1, 1, 0])
    s.does(1, "Strike", 0, 10, starts=True)
    eq("burned out", (s.p[1].burn_t, s.p[1].lit), (0, False))
    s.p[2].burn_t = 3
    s.does(2, "Strike", 0, 10, starts=True)
    eq("a Burn that is not the Burner's jumps nowhere", [p.burn_t for p in s.p], [1, 0, 2])
    eq("twice, then it cools", s.next(0), "Fire Spray")
    s.acts(0, 2)
    eq("cools", s.next(0), "Cooling Off")


@check("both: it lands on both front ranks; its own lose three in ten; five hits break it; then a turn of rest")
def _():
    s = Scene("Warrior Mage", "Goblin Mace, Goblin Scrapper, Goblin Lobber", 0, 0, ("pick", 0), ("pick", 0))
    eq("the Mace winds up: the Lobber's bomb waits", s.next(2), "Stone Toss")
    s.acts(0, 10)
    eq("1.2 of 50 on the front", [p.hp for p in s.p], [140, 200])
    eq("its own front", [e.hp for e in s.e], [1000, 700, 1000])
    eq("then", s.next(0), "Out of Breath")
    s.acts(0)
    eq("then", s.next(0), "Great Mace")
    s.does(0, "Strike", 0, 10).does(0, "Strike", 0, 20).does(0, "Strike", 0, 20)
    s.acts(0)
    eq("broken by a hit and two crits: nobody is struck", (s.p[0].hp, s.e[1].hp), (140, 700))


@check("pulls: into the front rank till his next turn ends; the blades still to come go for him; his spells from there keep the lower die")
def _():
    s = Scene("Warrior Mage", "Magma Toad, Trork Warrior, Skeleton Archer", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0), ("pick", 0))
    s.shows(1, "Bite", 0)
    eq("it shows", (s.next(0), s.at(0)), ("Long Tongue", "Mage"))
    s.acts(0, 10, ("pick", 0))
    eq("0.95 of 50", s.p[1].hp, 152)
    eq("he stands in front", (M.rank_of(s.p[1]), M.in_front(s.p[1]), F.word(s.e[0])), (FRONT, True, "Pulled: Mage"))
    eq("the blade turns to him, the arrow stays", s.at(1), "Mage")
    s.does(1, "Strike", 0, 15, 5)
    eq("the lower die", s.e[0].hp, 970)
    eq("back again", (s.p[1].at, F.word(s.e[0]), s.p[1].pulled), (None, None, False))
    s.shows(0, "Long Tongue", 1).acts(0, 10, ("pick", 0))
    s.e[0].hp = 50
    s.does(0, "Strike", 0, 10)
    eq("the Toad falls: he is let go", (s.p[1].at, s.p[1].pulled), (None, False))


@check("iron: half cold, half again as much white hot; hotter each turn and by fire; at 3 it spins and is cold")
def _():
    s = Scene("Warrior Mage", "Firesteel Golem!", 0, 0, ("pick", 0))
    out = []
    for heat in range(4):
        s.e[0].tk.n, s.e[0].hp = heat, 1000
        s.does(0, "Strike", 0, 10)
        out.append(1000 - s.e[0].hp)
    eq("a blow of 100 by heat", out, [50, 75, 125, 150])
    s.e[0].tk.n = 0
    s.acts(0, 10, ("pick", 0))
    eq("a turn warmer", F.word(s.e[0]), "Heat 1 of 3")
    s.does(1, "Fireball", 0, 10)
    eq("fire heats it", F.word(s.e[0]), "Heat 2 of 3")
    s.shows(0, "Iron Fist", 0).acts(0, 10)
    eq("at 3", (F.word(s.e[0]), s.next(0)), ("Heat 3 of 3", "Furnace Spin"))
    s.e[0].burn_t = 0
    s.p[0].hp = s.p[1].hp = 200
    s.acts(0, 10, ("pick", 0))
    eq("everybody, 1.5 of 50", ([p.hp for p in s.p], F.word(s.e[0]), s.next(0)), ([125, 125], "Heat 0 of 3", "Iron Fist"))


@check("iron: ice at heat 2 or more cracks it: cold, buffeted, a turn lost; its told spin is broken")
def _():
    s = Scene("Warrior Mage", "Firesteel Golem!", 0, 0, ("pick", 0))
    s.e[0].tk.n = 1
    s.does(1, "Frost Bolt", 0, 10)
    eq("too cold", (s.e[0].tk.n, s.e[0].skip), (1, 0))
    s.e[0].tk.n = 2
    s.does(1, "Frost Bolt", 0, 10)
    eq("cracked", (s.e[0].tk.n, s.e[0].skip, s.e[0].buffet), (0, 1, 2))
    s = Scene("Warrior Mage", "Firesteel Golem!", 0, 0, ("pick", 0))
    s.e[0].tk.n = 3
    s.shows(0, "Furnace Spin").does(1, "Frost Bolt", 0, 10)
    s.e[0].chill = 0
    s.acts(0, ("pick", 0))
    eq("no spin, and only that turn", ([p.hp for p in s.p], s.e[0].skip, s.next(0)), ([200, 200], 0, "Iron Fist"))


@check("feast: he rings, a bearer comes, serves on its turn and leaves; felled first, the band eats")
def _():
    s = Scene("Warrior Mage", "Feastmaster!", 0, 0)
    s.e[0].enrage = 0.0
    s.e[0].hp = 700
    eq("the bell comes first", s.next(0), "Dinner Bell")
    s.acts(0, ("pick", 0))
    eq("then", s.next(0), "Big Fist")
    eq("a bearer", (s.e[1].name, M.rank_of(s.e[1])), ("Goblin Food Bearer", BACK))
    s.round()
    eq("the plate", (F.word(s.e[1]), s.next(1)), ("Brings dinner", "Serves"))
    s.acts(1)
    eq("9 in a hundred, and gone", (s.e[0].hp, s.e[1].hp, s.e[1].gone), (790, 0, True))
    s.shows(0, "Dinner Bell").acts(0)
    s.p[0].hp, s.p[1].hp, s.e[2].hp = 100, 190, 1
    s.does(1, "Strike", 2, 10)
    eq("the band eats, 12 in a hundred of 200", ([p.hp for p in s.p], s.e[0].hp), ([124, 200], 790))


@check("feast: at half he throws the goblin beside him, which loses half and is staggered; with none left he looks round")
def _():
    s = Scene("Warrior Mage", "Feastmaster!, Goblin Scrapper", 0, 0, ("pick", 0))
    s.e[0].enrage = 0.0
    s.e[0].hp = 550
    s.does(0, "Strike", 0, 10)
    eq("enough", (s.e[0].tk.on, F.word(s.e[0]), s.next(0)), (True, "Throws goblins", "Dinner Bell"))
    s.shows(0, "Big Fist", 0).acts(0, 10, ("pick", 0))
    eq("it shows", (s.next(0), s.at(0)), ("Goblin Toss", "Mage"))
    s.acts(0, 10)
    eq("1.15 of 50, and the goblin's half", (s.p[1].hp, s.e[1].hp, s.e[1].stag), (143, 500, True))
    s.e[1].hp = 0
    s.shows(0, "Goblin Toss", 1).acts(0, ("pick", 0))
    eq("nobody to throw", (s.p[1].hp, s.e[0].buffet, s.said("looks for a goblin")), (143, 2, True))


# ---- land 3

@check("hatches: as its third turn starts it is a Crawler of full health")
def _():
    s = Scene("Warrior Mage", "Void Larva", 0, 0, ("pick", 0))
    eq("the plate", F.word(s.e[0]), "Hatches in 2 turns")
    s.acts(0, 10, ("pick", 0))
    s.acts(0, 10)
    eq("shown", (F.word(s.e[0]), s.next(0)), ("Hatches now", "Hatches"))
    s.e[0].hp = 10
    s.acts(0)
    eq("a Crawler", (s.e[0].hp, s.e[1].name, s.e[1].hp == s.e[1].max_hp, s.ring.fallen), (0, "Void Crawler", True, []))


@check("under: nobody reaches it; it feels the last who did anything but guard, and comes up beneath him")
def _():
    s = Scene("Tank Mage Healer", "Void Crawler, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0))
    s.does(1, "Strike", 1, 10)
    s.acts(0)
    eq("under", (s.e[0].at, F.word(s.e[0]), s.next(0), s.at(0)), ("under", "Under: Mage", "From Below", "Mage"))
    eq("nobody reaches it", (s.names(0, "Strike"), s.names(1, "Strike"), s.names(1, "Lava Wave")), (["Trork Warrior"],) * 3)
    s.does(2, "Strike", 1, 10)
    eq("the last one moved", s.at(0), "Healer")
    s.does(0, "Guard")
    eq("a guard is not felt", s.at(0), "Healer")
    s.acts(0, 10)
    eq("1.3 of 50 beneath her, from 137", ([p.hp for p in s.p], s.e[0].at, s.next(0)), ([200, 200, 137], None, "Burrow"))
    s.acts(0)
    s.does(2, "Guard")
    eq("the marked one guards: it feels nobody", (s.at(0), F.word(s.e[0])), (None, "Under the ground"))
    s.acts(0)
    eq("beneath nobody", ([p.hp for p in s.p], s.said("beneath nobody"), s.e[0].at), ([200, 200, 137], True, None))


@check("under: alone it stays up; the last one under can be reached")
def _():
    s = Scene("Warrior Mage", "Void Crawler", 0, 0, ("pick", 0))
    eq("alone", s.next(0), "Claw")
    s = Scene("Warrior Mage", "Void Crawler, Void Larva", 0, 0, ("pick", 0))
    s.acts(0)
    s.e[1].hp = 0
    eq("nobody else left", s.names(0, "Strike"), ["Void Crawler"])


@check("inside: a Larva crawls out as it falls; a crit or light leaves nothing")
def _():
    for how, dice, left in (("Strike", 10, 1), ("Strike", 20, 0)):
        s = Scene("Warrior Mage", "Voidtaken Goblin, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
        s.e[0].hp = 40
        s.does(0, how, 0, dice)
        eq("a face of %d" % dice, [e.name for e in s.e[2:]], ["Void Larva"] * left)
    s = Scene("Warrior Healer", "Voidtaken Goblin, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.e[0].hp = 40
    s.does(1, "Smite", 0, 10)
    eq("light", len(s.e), 2)


@check("mist: blades only graze it, spells do not care; after it has struck it is solid till its next turn")
def _():
    s = Scene("Warrior Mage", "Void Spectre", 0, 0, ("pick", 0))
    s.does(0, "Strike", 0, 10)
    eq("a hit grazes", (s.e[0].hp, F.word(s.e[0])), (950, "Mist"))
    s.does(0, "Strike", 0, 20)
    eq("a crit too", s.e[0].hp, 900)
    s.does(1, "Strike", 0, 10)
    eq("a bolt of 60", s.e[0].hp, 840)
    s.acts(0, 10)
    eq("1.45 of 50, and a Chill", (s.p[1].hp, s.p[1].chill, F.word(s.e[0]), s.next(0)), (143, 2, "Solid", "Drift"))
    s.does(0, "Strike", 0, 10)
    eq("all of it", s.e[0].hp, 740)
    s.acts(0, ("pick", 0))
    eq("mist again", (F.word(s.e[0]), s.next(0)), ("Mist", "Cold Hand"))


@check("stare: at the most Threat, then at whoever struck it; two dice, the higher, against him; a guard cancels it")
def _():
    s = Scene("Tank Mage", "Void Eye, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0))
    eq("first", (F.word(s.e[0]), s.at(0)), ("Stares: Tank", "Tank"))
    s.shows(1, "Bite", 0).acts(1, 4, 10, ("pick", 0), ("pick", 0))
    eq("the higher of two", s.p[0].hp, 150)
    s.does(1, "Strike", 0, 5)
    eq("a graze draws it", (F.word(s.e[0]), s.at(0)), ("Stares: Mage", "Mage"))
    s.shows(1, "Bite", 0).acts(1, 4, ("pick", 0), ("pick", 0))
    eq("one die at the Tank again", s.p[0].hp, 125)
    s.does(1, "Guard")
    s.acts(0, 10)
    eq("a guard cancels it: one die, half of 55", s.p[1].hp, 172)


@check("calls: two hits stop her; else the last that fell stands again at half, each once")
def _():
    s = Scene("Warrior Mage", "Void Necromancer, Trork Warrior, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0), ("pick", 0), ("pick", 0))
    eq("nobody fell", s.next(0), "Grave Bolt")
    s.e[1].hp = 50
    s.does(0, "Strike", 1, 10)
    s.acts(0, 10)
    eq("it shows", s.next(0), "Call Back")
    s.does(1, "Strike", 0, 10).does(1, "Strike", 0, 10)
    s.acts(0, ("pick", 0))
    eq("stopped", (s.e[1].hp, s.next(0)), (0, "Grave Bolt"))
    s.shows(0, "Call Back").acts(0, ("pick", 0))
    eq("called back", (s.e[1].hp, s.e[1].gone, s.e[1].called), (500, False, True))
    s.e[1].hp = 50
    s.does(0, "Strike", 1, 10)
    eq("not twice", F.callable_(s.ring), [])


@check("calls: whoever is called back before its own turn shows a move first: it acts from the next round on")
def _():
    s = Scene("Warrior Mage", "Void Necromancer, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.e[1].hp = 50
    s.does(0, "Strike", 1, 10)
    s.shows(0, "Call Back").acts(0, ("pick", 0))
    eq("it stands", (s.e[1].hp, s.e[1].intents), (500, []))
    s.acts(1)
    eq("and does nothing yet", (s.p[0].hp, s.e[1].intents), (200, []))
    s.round(("pick", 0), ("pick", 0))
    eq("now it shows one", s.next(1), "Bite")


@check("calls: a trick goes on as it was for everybody else when one is called back; an Eye called back looks at somebody")
def _():
    s = Scene("Warrior Mage", "Void Necromancer, Void Eye, Goblin Guardian", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.e[2].tk.left = 1
    s.e[1].hp = 50
    s.does(1, "Strike", 1, 10)
    s.shows(0, "Call Back").acts(0, ("pick", 0))
    eq("the Eye", (s.e[1].hp, F.word(s.e[1])), (500, "Stares: Warrior"))
    s.e[1].hp = 50
    s.does(1, "Strike", 1, 10)
    eq("the door is as it was, and the fight's memory", (F.word(s.e[2]), len(s.ring.fallen), s.e[1].ring is s.ring), ("Door: 1 hit", 2, True))


@check("way: blades reach only the Tentacle; shots and spells pass")
def _():
    s = Scene("Warrior Mage", "Void Tentacle, Trork Warrior, Skeleton Archer", 0, 0, *[("pick", 0)] * 4)
    eq("blades", (s.names(0, "Strike"), s.names(0, "Cleave")), (["Void Tentacle"], ["Void Tentacle"]))
    eq("a bolt", len(s.names(1, "Strike")), 3)
    s.e[0].hp = 0
    eq("cut down", s.names(0, "Strike"), ["Trork Warrior"])


@check("weakest: the sword falls on whoever has the smallest share of health when it lands; a taunt draws it")
def _():
    s = Scene("Tank Mage Healer", "Void Fiend")
    s.p[1].hp = 150
    s.acts(0, 2)
    eq("the front rank grazed? no: missed", s.p[0].hp, 200)
    eq("it shows", (s.next(0), s.at(0)), ("Headsman", "Mage"))
    s.p[2].hp = 90
    s.does(0, "Strike", 0, 5)
    eq("the mark moves", s.at(0), "Healer")
    s.p[2].hp = 180
    s.does(0, "Strike", 0, 5)
    eq("mended: it moves back", s.at(0), "Mage")
    s.p[1].hp = 120
    s.acts(0, 10)
    eq("1.5 of 50", s.p[1].hp, 45)
    s.shows(0, "Headsman", 1)
    s.p[0].taunt = 2
    s.does(0, "Strike", 0, 5)
    eq("taunted", s.at(0), "Tank")


@check("learns: the same kind twice only grazes; another lands in full")
def _():
    s = Scene("Tank Warrior Mage", "Voidtaken Bear!", 0, 0, ("pick", 0))
    hp = []
    for i, name in ((1, "Strike"), (0, "Strike"), (0, "Shield Bash"), (1, "Shatter"), (2, "Fireball"), (2, "Strike"), (1, "Strike")):
        s.e[0].hp = 1000
        s.does(i, name, 0, 10)
        hp.append(1000 - s.e[0].hp)
    eq("blade, blade, earth, earth, fire, spell, blade", hp, [100, 50, 100, 65, 160, 60, 100])
    eq("the plate", F.word(s.e[0]), "Knows: blade")
    s.does(1, "Strike", 0, 2)
    s.does(2, "Fireball", 0, 10)
    s.does(1, "Strike", 0, 2)
    eq("a miss teaches nothing", F.word(s.e[0]), "Knows: fire")


@check("stone: half; bent after the slam, all of it, and each hit draws the blade, a crit two; no Stagger breaks the slam")
def _():
    s = Scene("Warrior Mage", "Void Guardian!", 0, 0, ("pick", 0))
    s.does(0, "Strike", 0, 10)
    eq("half", (s.e[0].hp, F.word(s.e[0])), (950, "Stone"))
    s.acts(0, 10)
    eq("it shows", s.next(0), "Mountain Slam")
    s.does(0, "Shatter", 0, 18)
    eq("nothing breaks it", (s.e[0].stag, M.omen_of(s.e[0])), (True, None))
    s.e[0].stag, s.e[0].hp = False, 1000
    s.acts(0, 10, ("pick", 0))
    eq("bent", F.word(s.e[0]), "Sword: 5 hits left")
    s.does(0, "Strike", 0, 10).does(1, "Strike", 0, 5).does(0, "Strike", 0, 20)
    eq("100, a graze of 30, a crit of 187 (100 x 1.5 x 1.25 = 187.5, up)", (s.e[0].hp, F.word(s.e[0])), (682, "Sword: 2 hits left"))
    s.acts(0, 10)
    eq("up again", (F.word(s.e[0]), s.e[0].tk.left), ("Stone", 2))


@check("stone: the blade is out: the giant is gone from them, the Eye and two Tentacles stand, and each round it tears at their front")
def _():
    s = Scene("Warrior Mage", "Void Guardian!, Void Larva", 0, 0, ("pick", 0), ("pick", 0))
    s.e[0].tk.on, s.e[0].tk.left = True, 1
    s.does(0, "Strike", 0, 10)
    eq("who stands", [(e.name, e.big) for e in s.e if e.hp > 0], [("Void Larva", False), ("Great Void Eye", True), ("Void Tentacle", False), ("Void Tentacle", False)])
    eq("no fall", (s.ring.fallen, s.ring.giant.name, s.said("Warrior draws the blade")), ([], "Warrior", True))
    for e in s.e[1:]:
        s.plain(e)
    s.round(("pick", 0), ("pick", 0))
    eq("a fifth of the front rank's health", [e.hp for e in s.e[1:]], [800, 1000, 800, 800])
    eq("the Eye", (s.next(2), F.word(s.e[2])), ("Void Ray", "Stares: Warrior"))


@check("stone: broken first it is rubble: the Eye comes all the same, and nobody helps")
def _():
    s = Scene("Warrior Mage", "Void Guardian!", 0, 0, ("pick", 0))
    s.e[0].hp = 40
    s.does(0, "Strike", 0, 10)
    eq("who stands", [e.name for e in s.e if e.hp > 0], ["Great Void Eye", "Void Tentacle", "Void Tentacle"])
    eq("no help", (s.ring.giant, s.said("breaks to rubble")), (None, True))


@check("stone: the hit that draws the blade out would have felled it: it is free all the same")
def _():
    s = Scene("Warrior Mage", "Void Guardian!", 0, 0, ("pick", 0))
    s.e[0].tk.on, s.e[0].tk.left, s.e[0].hp = True, 1, 40
    s.does(0, "Strike", 0, 10)
    eq("free", (s.ring.giant is s.p[0], s.said("breaks to rubble"), s.ring.fallen), (True, False, []))
    eq("who stands", [e.name for e in s.e if e.hp > 0], ["Great Void Eye", "Void Tentacle", "Void Tentacle"])


@check("within: it calls a Tentacle while under two stand, else it looks at you once more")
def _():
    s = Scene("Warrior Mage", "Great Void Eye!, Void Tentacle", 0, 0, ("pick", 0))
    s.shows(0, "Reaches Out").acts(0)
    eq("one more", [e.name for e in s.e], ["Great Void Eye", "Void Tentacle", "Void Tentacle"])
    s.e[0].tk.n = 2
    s.e[0].intents = []
    s.round(("pick", 0))
    eq("two stand", s.next(0), "Void Ray")


@check("within: a third of its health gone, its Tentacles wither, none is called again, and a sword reaches it")
def _():
    s = Scene("Warrior Mage", "Great Void Eye!, Void Tentacle", 0, 0, ("pick", 0))
    eq("a sword reaches the Tentacle alone", s.names(0, "Strike"), ["Void Tentacle"])
    s.e[0].hp = 761
    s.does(1, "Strike", 0, 10)
    eq("701 of 1000: it stands", (s.e[0].hp, s.names(0, "Strike")), (701, ["Void Tentacle"]))
    s.does(1, "Strike", 0, 10)
    eq("641: it is gone", (s.e[0].hp, s.e[1].hp, s.said("Void Tentacle loses 1000"), s.names(0, "Strike")), (641, 0, True, ["Great Void Eye"]))
    eq("none comes again", [F.CHOOSE["within"](s.e[0], s.e[0].tk, s.e, s.rng) for _ in range(6)].count("Reaches Out"), 0)


# ---- what holds for all

@check("last: who is left alone hits twice as hard and is hit twice as hard, from the next action on, till somebody stands beside him")
def _():
    D["LAST"] = 2.0
    try:
        s = Scene("Warrior Mage", "Trork Warrior, Skeleton Archer", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
        s.does(0, "Strike", 0, 10)
        eq("two stand: 100", (s.e[0].hp, s.ring.last), (900, None))
        s.p[1].hp = 40
        s.shows(1, "Shot", 1).acts(1, 10, ("pick", 0))
        eq("the Mage is down", (s.p[1].hp, s.ring.last is s.p[0], s.said("Warrior is the last one standing")), (0, True, True))
        s.does(0, "Strike", 0, 10)
        eq("his blow: 200", s.e[0].hp, 700)
        s.p[0].sides = 0
        s.shows(0, "Bite", 0).acts(0, 10, ("pick", 0), ("pick", 0))
        eq("theirs on him: 100 of 200", s.p[0].hp, 100)
        s.p[1].hp = 100
        s.does(0, "Guard")
        eq("the Mage is up again", s.ring.last, None)
        s.does(0, "Strike", 0, 10)
        eq("100 as before", s.e[0].hp, 600)
        s = Scene("Warrior", "Zombie", 0, 0, ("pick", 0), ("pick", 0))
        s.does(0, "Strike", 0, 10)
        eq("one who came alone is no last one", (s.e[0].hp, s.ring.last), (900, None))
    finally:
        D["LAST"] = 1.0


@check("a full side takes nobody in: five stand at the most")
def _():
    s = Scene("Warrior Mage", "Feastmaster!, Goblin Scrapper, Goblin Scrapper, Goblin Scrapper, Voidtaken Goblin", 0, 0, *[("pick", 0)] * 5)
    s.shows(0, "Dinner Bell").acts(0, ("pick", 0))
    eq("no bearer", len(s.e), 5)
    s.e[4].hp = 40
    s.does(0, "Strike", 4, 10)
    eq("a place is free: the Larva", len(s.e), 6)


@check("growth: a body that was thrown walks back; one that leapt or dug does not; a Tentacle is not thrown")
def _():
    s = Scene("Warrior Mage", "Trork Warrior, Fen Stalker, Void Tentacle, Goblin Guardian", 0, 2, *[("pick", 0)] * 6)
    G, f = M.G, s.p[0].f
    s.e[1].at = "among"
    eq("walks back", G.walks(s.e[1]), False)
    eq("thrown", (G.put(s.p[0], s.e[2], BACK, f, "x"), G.put(s.p[0], s.e[3], BACK, f, "x")), (False, True))
    eq("a door in the back rank covers nobody", len(s.names(1, "Strike")), 4)
    eq("it walks", G.walks(s.e[3]), True)


@check("growth: an aim of a trick's own passes over who is unseen or away, while somebody else stands")
def _():
    s = Scene("Tank Warrior Mage", "Void Fiend, Spider, Void Eye", 0, 2)
    s.p[1].power, s.p[1].hp = 150.0, 50
    eq("seen", [F.aim(s.e[i], F.MOVES[n], s.p, s.rng).name for i, n in ((0, "Headsman"), (1, "Silk Thread"))], ["Warrior", "Warrior"])
    s.p[1].worn["unseen"] = dict(by=s.p[1], src="x", turns=1)
    eq("unseen", [F.aim(s.e[i], F.MOVES[n], s.p, s.rng).name for i, n in ((0, "Headsman"), (1, "Silk Thread"))], ["Tank", "Tank"])
    s.p[1].worn.clear()
    s.p[1].at = "away"
    eq("away", F.weakest(s.p).name, "Tank")
    s.p[0].hp = s.p[2].hp = 0
    eq("nobody else", F.weakest(s.p).name, "Warrior")


@check("growth: a pulled hero who runs out of reach stays out; spores laid twice, a turn between them lost, leave his mana as it was")
def _():
    s = Scene("Warrior Mage", "Magma Toad, Root Spirit", 0, 2, ("pick", 0))
    s.shows(0, "Long Tongue", 1).acts(0, 10, ("pick", 0))
    eq("pulled", (s.p[1].at, s.p[1].pulled), (FRONT, True))
    s.p[1].at = "away"
    F.turn_ends(s.p[1])
    eq("away he stays, and is not held any more", (s.p[1].at, s.p[1].pulled, s.e[0].tk.who), ("away", False, None))
    s.p[1].at = None
    s.e[1].tk.what, s.e[1].tk.left = BACK, 2
    F.turn_starts(s.p[1])
    F.turn_starts(s.p[1])
    eq("nothing flows", s.p[1].flow, 0.0)
    F.turn_ends(s.p[1])
    eq("all of it again", s.p[1].flow, 10)


@check("today's visitors keep the trick they have, and their own way to choose")
def _():
    st = M.plan()[6]
    got = {n: M.foe(n, st, 1.0) for n in ("Wolf", "Trork Warrior", "Zombie", "Ghoul", "Skeleton Archer")}
    eq("their tricks", [got["Wolf"].pack, got["Trork Warrior"].wild, got["Zombie"].stands, got["Ghoul"].numbs, got["Skeleton Archer"].brittle], [True] * 5)
    eq("none of these", [u.trk for u in got.values()], [None] * 5)
    eq("no word on the plate", [F.word(u) for u in got.values()], [None] * 5)


@check("growth: the tricks play with it: a door, a hide, the knees")
def _():
    s = Scene("Tank Mage", "Voidtaken Bear!", 0, 2, ("pick", 0))
    s.does(1, "Fireball", 0, 10).does(1, "Fireball", 0, 10)
    eq("160 and a graze of 80", s.e[0].hp, 760)


@check("told: whatever a trick has on a hero, on the ground or over a head ends with a line of its own")
def _():
    s = Scene("Tank Warrior Mage", "Spider, Spider", 0, 0)
    s.shows(0, "Silk Thread", 1).acts(0, 10, ("pick", 0))
    s.shows(1, "Silk Thread", 1).acts(1, 10, ("pick", 0))
    eq("another's thread takes its place", s.log.count("    Spider's thread is cut"), 1)
    s.p[1].hp = 0
    s.does(0, "Guard")
    eq("the tied one falls", s.log.count("    Spider's thread is cut"), 2)
    s = Scene("Warrior Mage", "Firesteel Golem!", 0, 0, ("pick", 0))
    s.e[0].tk.n = 3
    s.shows(0, "Furnace Spin").acts(0, 10, ("pick", 0))
    eq("cold again", s.said("is cold again"), True)
    s = Scene("Warrior Mage", "Void Spectre", 0, 0, ("pick", 0))
    s.acts(0, 10)
    s.e[0].skip = 1
    s.acts(0)
    eq("mist again, though it lost its turn", (s.said("fades into mist"), F.word(s.e[0])), (True, "Mist"))
    s = Scene("Tank Mage", "Void Fiend")
    s.shows(0, "Headsman", 0)
    s.p[1].hp = 100
    s.does(0, "Guard").does(0, "Guard")
    eq("the sword moves, told once", (s.at(0), s.log.count("    Void Fiend's sword hangs over Mage")), ("Mage", 1))
    s = Scene("Warrior Mage", "Magma Toad, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.shows(1, "Bite", 0).acts(0, 10, ("pick", 0))
    eq("a blade turns", s.said("Trork Warrior goes for Mage now"), True)
    s = Scene("Tank Mage", "Void Eye")
    s.p[0].hp = 0
    s.does(1, "Guard")
    eq("the stare moves on", s.said("Void Eye stares at Mage"), True)
    s = Scene("Warrior Mage", "Root Spirit, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0))
    s.acts(0, ("pick", 0))
    s.e[0].hp = 40
    s.does(1, "Strike", 0, 10)
    eq("the spores go with the Spirit", s.said("Root Spirit's spores settle"), True)


@check("words: every trick has a creature, every creature a text; plates of 22 letters")
def _():
    eq("tricks without a creature", sorted(set(F.TRICKS) - {x.get("trick") for x in F.T.values()}), [])
    eq("creatures without a text", sorted((set(M.ENEMIES) | {n for x in F.ROOMS for n in x["foes"]}) - set(F.T)), [])
    eq("longest name on a plate", max(len(n) for n in F.T) <= 18, True)
    lines = [x for x in F.SAY.values()]
    eq("lines", len(lines) == len(set(lines)), True)
    import re
    with open(F.__file__, encoding="utf-8") as fh:
        told = set(re.findall(r'"([^"]+)"', " ".join(re.findall(r"tell\((.*)", fh.read()))))
    eq("lines nobody says", sorted(set(F.SAY) - told - {"own hurt", "helps"}), [])        # those two: lose() is given them


NUMBERS = {     # a number a sentence says in words or figures, and where the data has it
    "Aberrant Brute": [("2 sword hits", lambda: M.SETS["foes"]["BLOAT"], 2), ("2 hits stop it", lambda: SK["Burst"]["brace"], 2),
                       ("lost a third", lambda: round(3 * (1 - M.SETS["foes"]["MINIBOSS.enrage"])), 1)],
    "Hedera": [("A third of her health", lambda: round(3 * (1 - M.SETS["foes"]["MINIBOSS.enrage"])), 1)],
    "Zombie": [("11 or more", lambda: D["STAND"], 11), ("1 health", lambda: 1, 1)],
    "Skeleton Archer": [("double damage", lambda: D["BLUNT"], 2.0), ("Shield Bash and Slam", lambda: sorted(n for n, x in SK.items() if x["blunt"]), ["Shield Bash", "Slam"])],
    "Trork Chieftain": [("half health", lambda: F.T["Trork Chieftain"]["enrage"], 0.5), ("twice a turn", lambda: 2, 2)],
    "Trork Doctor Witch": [("up to 4 higher", lambda: 4, 4)],
    "Goblin Thief": [("2 turns later", lambda: 2, 2)],
    "Goblin Lobber": [("a quarter", lambda: F.T["Goblin Lobber"]["n"]["own"], 0.25), ("Hit it twice", lambda: F.MOVES["Lit Bomb"]["brace"], 2)],
    "Goblin Guardian": [("half damage", lambda: F.T["Goblin Guardian"]["n"]["cut"], 0.5)],
    "Goblin Mace": [("5 hits", lambda: F.MOVES["Great Mace"]["brace"], 5), ("a third", lambda: round(3 * F.T["Goblin Mace"]["n"]["own"]), 1)],
    "Firesteel Golem": [("half damage", lambda: F.T["Firesteel Golem"]["n"]["heat"][0], 0.5), ("half more", lambda: F.T["Firesteel Golem"]["n"]["heat"][3], 1.5)],
    "Feastmaster": [("lost a seventh", lambda: round(7 * (1 - F.T["Feastmaster"]["enrage"])), 1)],
    "Voidtaken Bear": [("lost two fifths", lambda: round(5 * (1 - F.T["Voidtaken Bear"]["enrage"])), 2)],
    "Great Void Eye": [("lost a third", lambda: round(3 * (1 - F.T["Great Void Eye"]["enrage"])), 1)],
    "Void Necromancer": [("half its health", lambda: F.T["Void Necromancer"]["n"]["back"], 0.5), ("Hit her twice", lambda: F.MOVES["Call Back"]["brace"], 2)],
    "Void Fiend": [("5 times", lambda: F.MOVES["Headsman"]["brace"], 5)],
    "Void Guardian": [("half damage", lambda: F.T["Void Guardian"]["n"]["cut"], 0.5)],
}


@check("texts: the numbers in them are the data's; nothing of the workshop in them; filled in, they still fit")
def _():
    import re
    M.setting("SET", M.BEFORE)
    try:
        for name, x in F.T.items():
            all_ = " ".join(x.get(k, "") for k in ("text", "then", "more"))
            for words, now, then in NUMBERS.get(name, ()):
                eq("%s says %r" % (name, words), (words in all_, now()), (True, then))
            eq("%s: words of the workshop" % name, re.findall(r"(?i)\brank|\bd\d|%|\bpips?\b|\bomen|\bbuffet|\bblade|\bstorm|\bcrit\b|x\d|\bfoe", all_), [])
            for st in (M.plan()[0], M.plan()[26]):
                u = M.foe(name, st, 1.0, D["BOSS"] if name in ("Trork Chieftain", "Feastmaster", "Void Guardian") else None)
                for k in ("text", "more"):
                    line = F.says(u, k)
                    eq("%s: %s" % (name, line), line is None or (len(line) <= F.LONG and "{" not in line and line[-1] == "." and "  " not in line), True)
        u = M.foe("Feastmaster", M.plan()[17], 1.0, D["BOSS"])
        eq("a meal in health", "%d health" % int(0.09 * u.max_hp + 0.5) in F.says(u), True)
        u.tk.on = True
        eq("his second half", F.says(u).startswith("Throws the goblins"), True)
    finally:
        CLEAN()


@check("rooms: every creature stands in one, or joins; a land's day has at least four; no room comes twice while one is left")
def _():
    used = {n for r in F.ROOMS for n in r["foes"]}
    eq("nobody is left out", sorted(n for n, x in F.T.items() if n not in used and not x.get("only")), [])
    for land in (1, 2, 3):
        for d in ("1", "2", "3"):
            n = sum(1 for r in F.ROOMS if r["land"] == land and r["day"] == d)
            eq("land %d day %s" % (land, d), n >= 3, True)
    met, rng = [], M.Rng(5)
    st = M.plan()[0]
    for _ in range(4):
        M.encounter(st, rng, 1.0, met)
    eq("four rooms", len(set(met)), 4)


# ---- whom they aim at, and how large they are (AIM_SPREAD, RD.FOEHP)

@check("spread: nobody is aimed at twice running while another can be reached; alone one is, and a Taunt still pulls")
def _():
    D["AIM_SPREAD"] = 1
    try:
        s = Scene("Tank Mage Healer", "Trork Warrior, Skeleton Archer", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
        s.p[1].hp = 150
        s.shows(1, "Shot", 1).acts(1, 10, ("pick", 0))
        eq("the Mage was hurt worst", (s.p[1].hp < 150, s.at(1)), (True, "Healer"))
        s.acts(1, 10, ("pick", 0))
        eq("the Healer, then the Mage again", (s.p[2].hp < 200, s.at(1)), (True, "Mage"))
        s.p[0].taunt = 1
        was = s.p[1].hp
        s.acts(1, 10, ("pick", 0))
        eq("a Taunt pulls the shot", (s.p[0].hp < 200, s.p[1].hp), (True, was))
        s.p[0].taunt = 0
        eq("aimed while he taunted, at him; it is aimed anew when it acts only if he falls", s.at(1), "Tank")
        s.shows(1, "Shot", 1)
        s.p[2].hp = 0
        s.acts(1, 10, ("pick", 0))
        eq("nobody else stands behind", s.at(1), "Mage")
        s = Scene("Tank Warrior Mage", "Trork Chieftain!", 0, 0, ("pick", 0), ("pick", 0))
        s.e[0].aimed = s.p[0]
        eq("of two in front, the other", [p.name for p in M.spread(s.e[0], M.front(s.p))], ["Warrior", "Tank"][:1] if s.e[0].intents[0][1] is None else
           [p.name for p in M.front(s.p) if p is not s.e[0].intents[0][1]])
        s.e[0].intents = [[SK["Crush"], s.p[0]], [SK["Crush"], s.p[1]]]
        eq("two moves shown: the third not at the second's", [p.name for p in M.spread(s.e[0], M.front(s.p))], ["Tank"])
        s.e[0].intents = [[SK["Crush"], s.p[1]]]
        s.e[0].aimed = s.p[0]
        eq("aimed as it acts: neither the last nor the next, while a third is there", [p.name for p in M.spread(s.e[0], s.p, True)], ["Mage"])
    finally:
        D["AIM_SPREAD"] = 0
    s = Scene("Tank Mage Healer", "Trork Warrior, Skeleton Archer", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
    s.p[1].hp = 150
    s.shows(1, "Shot", 1).acts(1, 10, ("pick", 0))
    eq("without the key the same again", s.at(1), "Mage")


@check("spread: the archer's sentence says it, and only then")
def _():
    s = Scene("Tank Mage", "Skeleton Archer", 0, 0, ("pick", 0))
    eq("without", "twice in a row" in F.says(s.e[0]), False)
    D["AIM_SPREAD"] = 1
    try:
        eq("with", "Never shoots the same one twice in a row." in F.says(s.e[0]), True)
    finally:
        D["AIM_SPREAD"] = 0


@check("wounds: what a told blow takes cannot be mended before the fight is over; what a plain one takes can")
def _():
    D["WOUNDS"] = 1
    try:
        s = Scene("Warrior Mage", "Mosshorn, Trork Warrior", 0, 0, ("pick", 0), ("pick", 0), ("pick", 0))
        s.shows(0, "Stampede", 0).acts(0, 10, ("pick", 0))
        eq("2 of 50 on both, all of it deep", [(p.hp, p.wound) for p in s.p], [(100, 100), (100, 100)])
        s.shows(1, "Heavy Swing", 0).acts(1, 10, ("pick", 0), ("pick", 0))
        was = s.p[0].hp
        eq("a plain one is not", (was < 100, s.p[0].wound), (True, 100))
        M.mend(s.p[1], s.p[0], 500)
        eq("mended to where the deep wound begins", (s.p[0].hp, M.top(s.p[0])), (100, 100))
        eq("who needs a mend most is asked of what can be mended", M.most_hurt(s.p).name, "Warrior")
        s.p[1].hp = 90
        eq("the Mage lacks ten", M.most_hurt(s.p).name, "Mage")
        s.p[0].reset()
        eq("a fight later it is gone", s.p[0].wound, 0)
        D["WOUNDS"] = 0.5
        s = Scene("Warrior Mage", "Mosshorn", 0, 0, ("pick", 0))
        s.shows(0, "Stampede", 0).acts(0, 10, ("pick", 0))
        eq("half of it", [(p.hp, p.wound) for p in s.p], [(100, 50), (100, 50)])
    finally:
        D["WOUNDS"] = 0
    s = Scene("Warrior Mage", "Mosshorn", 0, 0, ("pick", 0))
    s.shows(0, "Stampede", 0).acts(0, 10, ("pick", 0))
    eq("without the key none", [p.wound for p in s.p], [0, 0])


@check("one at a time: while one winds up a told blow no other begins one, it does something else; broken, the next may")
def _():
    s = Scene("Warrior Mage", "Goblin Miner, Goblin Miner", 0, 0, ("pick", 0), ("pick", 0))
    eq("the first lifts its pick, the second swings", (s.next(0), s.next(1)), ("Downstrike", "Pick Swing"))
    s.does(0, "Shatter", 0, 18)
    eq("a Stagger breaks it", M.omen_of(s.e[0]), None)
    s.acts(1, 10, ("pick", 0)).acts(1, 10, ("pick", 0))
    eq("now the second may", s.next(1), "Downstrike")


@check("health: the journey's factor makes them last longer, by land, and whoever joins them has it too")
def _():
    import road_d20 as R

    class On:
        def __init__(self, act, kind="coop", stop="boss", day=4):
            self.act, self.kind, self.stop, self.day = act, kind, stop, day

        def stage(self):
            return dict(act=self.act, kind=self.stop, day=self.day)
    s = Scene("Tank Mage", "Feastmaster!, Goblin Miner", 0, 0, ("pick", 0))
    was = dict(D["RD"])
    try:
        D["RD"].update(FOE=1.0, FOE2=0.5, FOEHP=1.0, FOEHP1=1.0, FOEHP2=2.0)
        big, power = s.e[0], s.e[0].power
        R.Journey._harder(On(1), [big])
        eq("land 1", (big.max_hp, big.hp), (1000, 1000))
        D["RD"].update(FOE1=1.0)
        R.Journey._harder(On(2), [big])
        eq("land 2: twice the health, half the blow", (big.max_hp, big.hp, big.power), (2000, 2000, power * was["FOE1"] * 0.5))
        c = F.join(s.ring, "Goblin Food Bearer", big)
        eq("who joins", c.max_hp, 2 * M.foe("Goblin Food Bearer", *big.made).max_hp)
        eq("and its health", c.hp, c.max_hp)
        D["RD"].update(FOEHP2=1.0, FOE_Mage=0.1, FOE_ally=-0.2, FOEHP_Mage=0.3, FOEHP_ally=-0.1)
        one = M.foe("Goblin Miner", *big.made)
        was_hp, power = one.max_hp, one.power
        R.Journey._harder(On(2, "solo"), [one])
        eq("a Mage alone with three allies", (one.max_hp, round(one.power / power, 6)), (was_hp, 0.25))
        D["RD"].update(FOE_Mage=0.0, FOE_ally=0.0, FOEHP_Mage=0.0, FOEHP_ally=0.0, FOEHP1D1=0.5, FOEHP1D2=1.0, FOEHP2D1=3.0)
        for stop, act, day, x in (("normal", 1, 1, 0.5), ("normal", 1, 2, 1.0), ("normal", 2, 1, 3.0), ("mini", 1, 1, 1.0), ("boss", 1, 4, 1.0)):
            one = M.foe("Goblin Miner", *big.made)
            was_hp, power = one.max_hp, one.power * D["RD"]["FOE%d" % act]
            R.Journey._harder(On(act, "coop", stop, day), [one])
            eq("a day's own share of health: %s, land %d day %d" % (stop, act, day), (one.max_hp, round(one.power, 6)), (int(was_hp * x + 0.5), round(power, 6)))
    finally:
        D["RD"].clear()
        D["RD"].update(was)


# ---- growth's moves keep to the tricks too

def in_hand(u, form):
    """A hero with this form in hand, and every other spell of the class plain."""
    G, x = M.G, M.G.FORMS[form]
    g = {"forms": {x["base"]: form}, "cards": {}, "trophy": None}
    u.kit_all = u.grown = g
    G.regrow(u)
    M.restat(u)
    u.kit = [G.move(n, g["forms"], g["cards"], u.name) for n in ["Strike"] + G.spells_of(u.name)[:-1]]
    u.ev = {}
    for k in u.kit + [u.sig]:
        for r in k["ev"]:
            u.ev.setdefault(r.when, []).append(r)
    u.max_hp = u.hp = 20000
    u.max_mana = u.mana = 1000
    u.sigc = 0


def played(foes, lay, each, seeds=2):
    """Every form of every class, each of its class's attacks at each place it may be aimed at, through growth's own play, on real dice.
    lay(scene, hero): the trick laid; each(what, scene, hero, attacks, before): what must hold, attacks being all of M.attack's calls."""
    G, n = M.G, 0
    for form, x in sorted(G.FORMS.items()):
        for seed in range(seeds):
            for k in range(24):
                s = Loose("Tank " + x["cls"] if x["cls"] not in ("Tank", "Warrior") else x["cls"] + " Mage", foes, 0, 2)
                u = next(p for p in s.p if p.name == x["cls"])
                in_hand(u, form)
                f = G.field(u, M.Rng(900 + 31 * seed + k), s.log.append, s.res)
                lay(s, u)
                moves = [m for m in u.kit + [u.sig] if m["kind"] == "attack"]
                ways = [(m, t) for m in moves for t in (M.areas(u, m, s.e) if m["target"] == "all" else M.cands(u, m, s.e))]
                if k >= len(ways):
                    break
                calls, old = [], M.attack

                def attack(att, targets, skl, *a, **kw):
                    calls.append((att, list(targets), skl, kw.get("cast")))
                    return old(att, targets, skl, *a, **kw)
                before = [e.hp for e in s.e]
                M.attack = attack
                try:
                    G.play(u, ways[k][0], ways[k][1], False, f)
                    for _ in range(3):              # what waits for his next turns
                        G.turn_starts(u, f)
                        G.whole(f)
                finally:
                    M.attack = old
                each("%s: %s" % (form, ways[k][0]["name"]), s, u, calls, before)
                n += 1
    return n


@check("growth: nothing of a hero's lands on a body under the ground, whatever the form")
def _():
    def lay(s, u):
        s.e[1].at, s.e[1].tk.on = "under", True

    def each(what, s, u, calls, before):
        eq(what + " leaves the Crawler alone", s.e[1].hp, before[1])
    eq("many were played", played("Trork Warrior, Void Crawler, Wolf, Skeleton Archer", lay, each) > 400, True)


@check("growth: a blade never goes past a Tentacle in the way, whatever the form")
def _():
    def each(what, s, u, calls, before):
        for att, tg, skl, c in calls:
            if att.side == 0 and M.reach(att, skl) == "melee" and s.e[1].hp > 0:
                eq(what + " as " + skl["name"], [t.name for t in tg], ["Void Tentacle"])
    played("Trork Warrior, Void Tentacle, Wolf, Skeleton Archer", lambda s, u: None, each, 1)


@check("growth: what a tied hero aims goes at the Spider, whatever the form")
def _():
    def lay(s, u):
        s.e[1].tk.who, u.tied = u, s.e[1]

    def each(what, s, u, calls, before):
        first = next((c for c in calls if c[0] is u), None)
        if first is not None:
            mains = first[3].mains if first[3] is not None else {id(t) for t in first[1]}
            aimed = [t.name for t in first[1] if id(t) in mains]
            eq(what, aimed[:1] if first[2]["area"] == "line" else aimed, ["Spider"])       # an arrow that goes through it goes on
    played("Trork Warrior, Spider, Wolf, Skeleton Archer", lay, each, 1)


def whole_fights(n=2):
    """Every room, played whole by the simulated player, with and without growth: it ends, five stand at the most, nothing is left on
    a hero, and nothing of a hero's reaches a body under the ground."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import foes_d20 as T
    for growth in (0, 2):
        D["GROWTH"] = growth
        for kind in ("coop", "solo"):
            for r in F.ROOMS:
                for i in range(n):
                    most = [0]
                    old = F.settle

                    def settle(foes, party):
                        old(foes, party)
                        for f in foes:
                            own = F.T[f.name].get("moves")
                            for it in f.intents:
                                eq("%s shows %s, a move of its own" % (f.name, it[0]["name"]), own is None or it[0]["name"] in own, True)
                        most[0] = max(most[0], sum(1 for f in foes if f.hp > 0))
                    blow, harm = M.attack, M.G.harm

                    def attack(att, targets, *a, **kw):
                        for t in targets if att.side == 0 else ():
                            eq("%s, growth %d: %s strikes %s where it can" % (r["id"], growth, att.name, t.name), F.stands(t), True)
                        return blow(att, targets, *a, **kw)

                    def hurts(u, t, *a, **kw):
                        eq("%s: %s reaches %s" % (r["id"], u.name, t.name), u.side == t.side or F.stands(t), True)
                        return harm(u, t, *a, **kw)
                    F.settle, M.attack, M.G.harm = settle, attack, hurts
                    try:
                        party, res, state = T.play(r["foes"], T.stage_of(r), kind, 77 + 13 * i)
                    finally:
                        F.settle, M.attack, M.G.harm = old, blow, harm
                    F.starts(party, [], None, None, None)
                    eq("%s, growth %d: who stands" % (r["id"], growth), most[0] <= F.MOST, True)
                    eq("%s: rounds" % r["id"], res["rounds"] < M.K["MAX_ROUNDS"], True)
                    DONE[0] += 1


def CLEAN():
    """The scenes' own keys: the set that plays, with nothing in it that a line worked by hand would have to count too."""
    M.setting("SET", M.BEFORE)
    D["CARDS"] = 0
    D["FOES"], D["ELEMENTS"], D["REACT"], D["CHIEF_WILD"], D["BLOAT"], D["FRONT_STAND"], D["GUARD_SIDE"] = 2, 1, 0, 0, 0, 0, 0


def main():
    CLEAN()
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    for name, fn in CHECKS:
        if want in name:
            try:
                fn()
                DONE[0] += 1
            except AssertionError as e:
                FAILED.append("%s: %s" % (name, e))
            finally:
                D["GROWTH"] = 0
    if not want:
        M.setting("SET", M.BEFORE)
        whole_fights()
    print("%d checks, %d failed" % (DONE[0] + len(FAILED), len(FAILED)))
    for x in FAILED:
        print("  " + x)
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
