#!/usr/bin/env python3
"""Loot (LOOT=1, with GROWTH=2; Claude's call of Dec 21, 2026, on Angel's words of that day: the die is everything, no small
percentages, and things found on the road that change how a hero plays). The reference model's third file: rules_d20.py plays
a fight and a run, growth.py what a hero grows into, this file what a band finds. With LOOT=0 nothing here is called and no
die is drawn.

Loot is data: rules/content/loot.json holds every rune, charm, weapon, potion, food and road thing; this file knows parts,
never names.

The die. Each hero owns a d20 of ten places, two numbers each (place 1 is 1 and 2, place 10 is 19 and 20), and one rune may be
cut into a place. A rune has a home: low (places 2 to 4), any (2 to 9), high (7 to 9); a boss's heart sits on the ends: the
fool's end (1) or the crown's (10). A rune goes off on the number as it lies at the end (after a flip, the kept one of two
dice), whether the move hit or not, when the move is whole, and once a turn each. Every move throws the die: one that needs no
number (a mend, a shield, a taunt, a Guard) throws it for the runes alone. "The enemy" of a rune is the one its roll struck, or,
if there is none or it has fallen, the next one to act.

The file, in order:
  1  the words, the loader and its validator
  2  what a hero holds, put on it
  3  a number lies there: which runes go off
  4  what runes do (their verbs, beside growth's)
  5  charms and weapons in a fight
  6  bottles
  7  the simulated player in a fight
  8  the run: what is found, who gets it, the anvil, the day's food
  9  the texts a player reads

Every draw is made on the fight's own generator, or the run's, and each says where it stands.
"""
import json
import os
import re
import sys

import growth as G

M = D = K = SK = None               # rules_d20 and its tables, bound at the end of its import (bind)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "loot.json")
DATA, RUNES, CHARMS, WEAPONS, BOTTLES, FOODS, THINGS = {}, {}, {}, {}, {}, {}, {}
TABLES = (("runes", RUNES), ("charms", CHARMS), ("weapons", WEAPONS), ("potions", BOTTLES), ("foods", FOODS), ("things", THINGS))

MISS, GRAZE, HIT, CRIT = 0, 1, 2, 3

# ---- 1. the words

HOMES = {"low": (2, 3, 4), "any": (2, 3, 4, 5, 6, 7, 8, 9), "high": (7, 8, 9), "fool": (1,), "crown": (10,)}
HEARTS = ("fool", "crown")
# what a charm or a weapon gives its hero in a fight, by name; how strong is its number
HAS = dict(
    BOTH_WAKE=0,        # 1: of two dice the one not kept sets off its rune too
    LOW_WAKES=0,        # 1: on a 1 or a 2 any one rune of its die goes off, its choice
    FIRST_WAKES=0,      # 1: the first number of a fight sets off the rune closest to it
    LAST_ACT=0,         # 1: a blow that fells it leaves it one turn more, once a fight
    FRIEND_FALLS=0,     # 1: when another member falls it acts at once, once a round
    SHARE_DRINK=0,      # 1: what it drinks the most hurt other member of its row has too
    STEP=0,             # 1: it may change rows for free as its turn starts and ends
    UNSEEN=0,           # 1: nobody aims at it until its first roll at an enemy
    GUARD_THROWS=0,     # so many throws more when it guards
    BOTH_ROWS=0,        # 1: what it throws reaches both rows of enemies; its fog lasts a round more
    ALL_CRIT=0,         # 1: its hits are crits, and hits on it
    LOWER=0,            # 1: every roll of its own keeps the lower of two dice, whatever else is said
    RUSH=0,             # 1: two actions in round 1, none in round 2
    HORN=0,             # 1: first in the order; until its second turn it taunts
    FULL=0,             # 1: it starts a fight with its Signature full and no mana
    WHOLE_NIGHT=0,      # 1: a camp's fire mends it whole: it need not sleep (the journey's)
    NO_POTION=0,        # 1: no draught works on it
    AFTER_SPELL=0,      # a spell it paid for is followed by a free Strike of this share at the same enemy
    LEFT_BEHIND=0,      # every so many Strikes is a spell it knows and does not carry, free
    SPARKS=0, SPARK=0,  # a spark a turn, so many at most: its Strike looses them all, each a roll of this share
    TO_FRIEND=0,        # its Strike may go to a member: that one's next hit does this share of it more, and is light
    STORE=0,            # 1: what its rows stored goes into its next mend
    LOADED=0,           # 1: its Strike must be loaded again after each shot; a kill loads it
    LOUD=0,             # 1: after its Strike every enemy blow at one comes at it until its next turn
)
AIMS = ("aiming",)      # a splash's bodies beside growth's: every enemy whose shown blow is at the striker
OF_ROAD = ("steps", "passes", "lure", "a_day", "buried", "seen", "apart", "shows", "passes_by", "climbs", "digs", "locks", "bites",
           "best", "nerves", "hammer", "day_fire")      # what a road thing gives: the journey reads them
OF_DAY = ("mana", "side", "rise", "dream", "short")
ALIKE = ("beside", "parrot", "bells", "lend")       # runes about other runes: never "the last rune to go off"
TEXT = 140                          # the longest a first text may be, its numbers worked out


def bind(m):
    """rules_d20 calls this at the end of its import, after growth's."""
    global M, D, K, SK
    M, D, K, SK = m, m.D, m.K, m.SK
    G.L = sys.modules[__name__]
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def load(data):
    """Takes a loot file: refuses it whole, naming every word it does not know."""
    err = errors(data)
    if err:
        raise ValueError("rules/content/loot.json names what the model does not know: " + "; ".join(err[:40]))
    DATA.clear()
    DATA.update(data)
    for key, table in TABLES:
        table.clear()
        table.update((x["id"], x) for x in data[key])


def errors(data):
    """What is wrong with a loot file, line by line."""
    err, names = [], set()

    def verbs(what, dos):
        for d in dos:
            if d.get("verb") not in G.VERBS:
                err.append("%s: no verb %r" % (what, d.get("verb")))
                continue
            for k in d:
                if k not in G.VERBS[d["verb"]][1] and k not in ("verb", "who", "of"):
                    err.append("%s: %s takes no %r" % (what, d["verb"], k))
            if "who" in d and d["who"] not in G.WHO:
                err.append("%s: nobody is %r" % (what, d["who"]))
    for key, _ in TABLES:
        for x in data.get(key, ()):
            if x["id"] in names:
                err.append("%s twice" % x["id"])
            names.add(x["id"])
            if not x.get("text"):
                err.append("%s has no text" % x["id"])
    for r in data.get("runes", ()):
        if r["home"] not in HOMES:
            err.append("%s: no home %r" % (r["id"], r["home"]))
        elif not set(r["at"]) <= set(HOMES[r["home"]]) or not r["at"]:
            err.append("%s: a place outside its home" % r["id"])
        verbs(r["id"], r["do"])
    for x in list(data.get("charms", ())) + list(data.get("weapons", ())):
        for k in x["has"]:
            if k not in HAS:
                err.append("%s: no part %r" % (x["id"], k))
    for x in list(data.get("runes", ())) + list(data.get("charms", ())):
        err += ["%s: no class %r" % (x["id"], c) for c in x.get("who", ()) if c not in M.CLASSES]
    for w in data.get("weapons", ()):
        if w["cls"] not in M.CLASSES:
            err.append("%s: no class %r" % (w["id"], w["cls"]))
        for m in w["mods"]:
            if m["key"] not in G.FIELDS and m["key"] not in ("mult", "area", "reach", "element"):
                err.append("%s: no field %r" % (w["id"], m["key"]))
            if m["key"] == "splash_to" and m["set"] not in G.SPLASHES + AIMS:
                err.append("%s: no splash %r" % (w["id"], m["set"]))
        for r in w["rows"]:
            if r["when"] not in G.MOVE_WHENS:
                err.append("%s: no moment %r" % (w["id"], r["when"]))
            verbs(w["id"], r["do"])
    for b in data.get("potions", ()):
        verbs(b["id"], b["do"])
    for x in data.get("foods", ()):
        err += ["%s: no day of %r" % (x["id"], k) for k in x["day"] if k not in OF_DAY]
    for x in data.get("things", ()):
        err += ["%s: the road reads no %r" % (x["id"], k) for k in x["has"] if k not in OF_ROAD]
    ids = {r["id"]: r for r in data.get("runes", ())}
    for cls, (p, rid) in data.get("birth", {}).items():
        if rid not in ids or p not in HOMES[ids[rid]["home"]]:
            err.append("%s is born with %r on place %r" % (cls, rid, p))
    return err


# ---- 2. what a hero holds, put on it

def fresh():
    """A run's loot before anything is found: each seat's die (place to rune), charm and weapon; what lies in the pack: stones,
    hearts, spare charms and weapons, bottles by name (red ones are the state's potions), food; what hangs on the belt; the food
    eaten last night and what was dreamt; the gold runes found in fights; everything found, in order."""
    return dict(seats={}, stones=[], hearts=[], charms=[], weapons=[], belt=[], bag={}, supper=[], day={}, dreams={}, gold=0, met=[])


def copied(lt):
    """The same, copied for a checkpoint."""
    return dict(seats={s: dict(g, die=dict(g["die"])) for s, g in lt["seats"].items()}, stones=list(lt["stones"]),
                hearts=list(lt["hearts"]), charms=list(lt["charms"]), weapons=list(lt["weapons"]), belt=list(lt["belt"]),
                bag=dict(lt["bag"]), supper=list(lt["supper"]), day=dict(lt["day"]), dreams=dict(lt["dreams"]), gold=lt["gold"],
                met=list(lt["met"]))


def begin(party, state):
    """A run starts: each hero's die with the rune it is born with (LOOT_BIRTH), and what a measurement asks for (LOOT_GEAR)."""
    lt = state["loot"] = fresh()
    for seat, p in enumerate(party):
        if p.hero:
            g = lt["seats"][seat] = dict(die={}, charm=None, weapon=None)
            if D["LOOT_BIRTH"] and p.name in DATA["birth"]:
                place_, rid = DATA["birth"][p.name]
                g["die"][int(place_)] = rid
            for what, x in asked(p.name):
                if what == "charm" or what == "weapon":
                    g[what] = x
                else:
                    g["die"][int(what)] = x
    put_on(party, state)
    return lt


def asked(cls):
    """LOOT_GEAR for this class: "Mage 3:Cheer, all charm:Glass Ring, Tank weapon:Great Mace", for measuring."""
    out = []
    for w in filter(None, (x.strip() for x in str(D["LOOT_GEAR"] or "").split(","))):
        who, _, rest = w.partition(" ")
        what, _, x = rest.partition(":")
        if x not in RUNES and x not in CHARMS and x not in WEAPONS:
            raise ValueError("LOOT_GEAR: nothing is called %r" % x)
        if (who == "all" or who == cls) and (what != "weapon" or WEAPONS[x]["cls"] == cls):
            out.append((what, x))
    return out


def put_on(party, state):
    """What the run's loot says each seat holds, put on the party as it stands (health and all else kept)."""
    for seat, p in enumerate(party):
        if p.hero and p.grown is not None:
            hold(p, seat, state["loot"])
            G.regrow(p)


def hold(u, seat, lt):
    """A seat's die (with what it dreamt for the day), charm and weapon on this hero; its Strike and its parts are made by arm
    when growth has made its moves."""
    g = lt["seats"].get(seat)
    if g is None:
        return
    u.die = dict(g["die"])
    if seat in lt["dreams"]:
        p, rid = lt["dreams"][seat]
        u.die.setdefault(p, rid)
    u.charm, u.weapon = g["charm"], g["weapon"]


def arm(u):
    """The parts of a hero's charm and weapon, and its Strike as that weapon has it. u.quick_strike: what a free Strike is (a
    card's, a Payback, a Follow Shot): the weapon's, or the plain one for a weapon that is slow (free: "plain")."""
    u.gear, u.quick_strike, u.own_strike = {}, None, None
    for x in (CHARMS.get(u.charm), WEAPONS.get(u.weapon)):
        u.gear.update(x["has"] if x else {})
    w = WEAPONS.get(u.weapon)
    if w is None or w["plain"] or w["cls"] != u.name:
        return
    s = dict(u.kit[0], _at={})
    s["by"] = dict(s["by"])
    for m in w["mods"]:
        op = next(o for o in ("add", "mul", "set") if o in m)
        s[m["key"]] = G.folded(s[m["key"]], [(op, m[op])])
        s["by"][m["key"]] = w["id"]
    s["rows"] = list(s["rows"]) + G.rows_at(w["id"], w["rows"], 1)
    u.quick_strike = u.kit[0] if w["free"] == "plain" else s
    u.own_strike = u.kit[0] = s


def shape(u):
    """The Strike as it stands this moment, on the bar's first place: a crossbow that must be loaded, so many sparks."""
    s = u.own_strike
    if s is None:
        return
    if u.gear.get("LOADED") and not u.gn.get("loaded"):
        s = dict(s, kind="load", target="self", rows=[], _at={})
    elif u.gear.get("SPARKS"):
        s = dict(s, mult=s["mult"] * u.gear["SPARK"], dice=max(1, u.gn.get("sparks", 0)), spread="one", _at={})
    u.kit[0] = s


def best(u):
    """The larger of a hero's Power and Magic, as it strikes with it: what a rune's x is a share of."""
    return max(u.power, u.magic) * u.out


def land_of(u):
    """1, 2 or 3: the land the fight is in, by the enemies' stage."""
    return min(3, 1 + (max([1] + [e.stage for e in u.opp]) - 1) // 9)


# ---- 3. a number lies there

class Wake(G.Blow):
    """A rune goes off, as its verbs read it: the number (kept), whose die and which place, the body the roll struck (standing
    or not; tgt is the enemy the rune is about), how it was read there and what it did."""
    __slots__ = ("owner", "place", "struck")

    def __init__(self, u, tgt, struck=None, skl=None, deg=MISS, kept=1, dmg=0, cast=None, owner=None, place=0):
        G.Blow.__init__(self, u, tgt, skl, deg, kept, dmg, cast)
        self.struck, self.owner, self.place = struck, owner, place


def table():
    """What a fight keeps of its runes: how many went off, the last one and its number, whose die is lent, the turn each last
    went off in."""
    return dict(woken=0, last=None, loan=None, at={})


def place_of(n):
    return (n + 1) // 2


def rolled(u, out, dice, did, c, f):
    """A hero's roll has been read and dealt: its number lies there. With BOTH_WAKE the die it did not keep lies there too."""
    t, deg, kept = out[0][0], out[0][1], out[0][6]
    u.gn.pop("call", None)
    if t.side == 1 and u.worn and u.gear.get("UNSEEN") and "unseen" in u.worn and u.worn["unseen"]["src"] == u.charm:
        u.worn.pop("unseen")
        f.tell(u, u.charm, "the enemies see it now")
    ns = [kept]
    if u.gear.get("BOTH_WAKE") and len(dice) > 1:
        rest = list(dice)
        if kept in rest:
            rest.remove(kept)
            ns.append(rest[0])
    shows(u, ns, f, t, c.s if c is not None else None, deg, did.get(id(t), 0), c)


def shows(u, ns, f, struck=None, skl=None, deg=MISS, dmg=0, c=None):
    """Numbers lie before a hero (the first is the one that counts). What goes off when the move in hand is whole, in this
    order: the rune under each number; with LOW_WAKES any one rune, on a 1 or a 2; with FIRST_WAKES, on the first number of
    a fight, the rune closest to it; then the runes of a die lent to whoever rolls next."""
    u.gn["shown"] = True
    due = [(u, place_of(n), n) for n in ns if place_of(n) in u.die]
    n = ns[0]
    if u.gear.get("LOW_WAKES") and n <= 2:
        rest = [p for p in u.die if (u, p, n) not in due]
        if rest:
            due.append((u, max(rest, key=lambda p: (rune_worth(u, u, p, n, f), -p)), n))
    if u.gear.get("FIRST_WAKES") and not u.gn.get("rang"):
        u.gn["rang"] = True
        rest = [p for p in u.die if (u, p, n) not in due]
        if rest:
            due.append((u, min(rest, key=lambda p: (min(abs(2 * p - n), abs(2 * p - 1 - n)), p)), n))
    h = f.lt["loan"]
    if h is not None and h is not u:
        f.lt["loan"] = None
        due += [(h, place_of(k), k) for k in ns if place_of(k) in h.die and not lends(h.die[place_of(k)])]
    for h, p, k in due:
        f.todo.append(lambda h=h, p=p, k=k: wake(u, h, p, k, f, struck, skl, deg, dmg, c))


def alone(u, n, s, f):
    """A die a hero rolled for something else than an attack (a wall's, a hopeful mend's, a contest lost): it lies there too."""
    shows(u, [n], f, None, s)


def threw(u, s, f, times=1):
    """A move that needed no number is done: the die is thrown all the same, for its runes alone. Draws: a d20; a second one with
    LOWER. The simulated player turns it over when that sets off something worth a blow."""
    if u.gn.get("shown") or u.hp <= 0:
        return
    for _ in range(times):
        ns = [M.d20(f.rng)] + ([M.d20(f.rng)] if u.gear.get("LOWER") else [])
        ns.sort()
        k = ns[0]
        if u.flips > 0 and len(ns) == 1 and number_worth(u, 21 - k, f) - number_worth(u, k, f) >= best(u):
            u.flips -= 1
            f.res["flips"] += 1
            ns = [21 - k]
        f.count("thrown")
        f.say("  %s's die: %s" % (u.name, "/".join(str(x) for x in ns)))
        shows(u, ns, f, None, s)


def wake(u, h, p, n, f, struck=None, skl=None, deg=MISS, dmg=0, c=None):
    """The rune on place p of h's die goes off for u on the number n: once a turn each."""
    rid = h.die.get(p)
    if rid is None or u.hp <= 0 or f.lt["at"].get((h.slot, p)) == M._CLOCK[1]:
        return False
    f.lt["at"][(h.slot, p)] = M._CLOCK[1]
    f.lt["woken"] += 1
    f.count("runes")
    f.count("rune:" + rid)
    f.say("    %s goes off (%d)" % (rid, n))
    fire(u, rid, Wake(u, aim(u, struck, f), struck, skl, deg, n, dmg, c, h, p), f)
    return True


def fire(u, rid, w, f):
    """A rune does what it does; unless it is about other runes, it is now the last that went off."""
    for d in RUNES[rid]["do"]:
        fn = G.VERBS[d["verb"]][0]
        if fn in OWN:
            fn(u, w.tgt, d, w, f, rid)
        else:
            G.run(u, d, w, f, rid)
    if RUNES[rid]["do"][0]["verb"] not in ALIKE:
        f.lt["last"] = (rid, w.kept)


def lends(rid):
    return RUNES[rid]["do"][0]["verb"] == "lend"


def named(what):
    """The rune that does this, by its verb."""
    return next(r["id"] for r in DATA["runes"] if r["do"][0]["verb"] == what)


def aim(u, struck, f):
    """The enemy a rune is about: the one its roll struck, or, if there is none or it has fallen, the next to act."""
    if struck is not None and struck.side == 1 and struck.hp > 0:
        return struck
    for x, first in f.turns:
        if x.side == 1 and x.hp > 0:
            return x
    live = [e for e in u.opp if e.hp > 0]
    return max(live, key=lambda e: (e.order, -e.slot)) if live else None


# ---- 4. what runes do: fn(u, t, d, w, f, src), as growth's verbs; t may be None (nobody is left)

OWN = set()                         # the verbs of this file: called with the rune's own enemy, whoever it is


def verb(name, *args):
    def put(fn):
        OWN.add(fn)
        return G.verb(name, *args)(fn)
    return put


@verb("act")
def _act(u, t, d, w, f, src):
    """A whole action more, at once: no quick action, the same turn (so no rune goes off twice in it)."""
    if u.hp > 0 and any(e.hp > 0 for e in u.opp):
        f.res["pa"] += 1
        f.tell(u, src, "another turn")
        M.act(u, f.party, f.foes, f.rng, f.state, f.log, f.res, True)


@verb("hand")
def _hand(u, t, d, w, f, src):
    """The other side of the number is the next attack roll of the next member in the order who has none waiting."""
    ps = [x for x, first in f.turns if first and x.side == 0]
    ps += sorted((x for x in u.team if x not in ps), key=lambda x: (-x.order, x.slot))
    p = next((x for x in ps if x is not u and x.hp > 0 and x.fate is None), None)
    if p is not None:
        p.fate = 21 - w.kept
        f.tell(u, src, "%s's next die is the %d" % (p.name, p.fate))


@verb("cheer", "n")
def _cheer(u, t, d, w, f, src):
    for p in u.team:
        if p.hp > 0 and p.sig is not None:
            p.sigc = min(100, p.sigc + int(d["n"]))
    f.tell(u, src, "every Signature fills by %d" % d["n"])


@verb("call")
def _call(u, t, d, w, f, src):
    """Before its next roll it says high or low (calls); if it is right that roll is a crit whatever it needed (growth's
    reading)."""
    u.gn["calls"] = src
    f.tell(u, src, "the next roll is called")


@verb("dip")
def _dip(u, t, d, w, f, src):
    """A bottle out of nowhere, used at once. Draw: one pick among those that would do something."""
    pool = [b for b in DATA["potions"] if b["dip"] and (b["do"][0]["verb"] != "rouse" or any(p.hp <= 0 for p in u.team))]
    b = pool[f.rng.pick([1] * len(pool))]
    f.tell(u, src, b["id"])
    pour(u, b["id"], f)


@verb("level")
def _level(u, t, d, w, f, src):
    """Both end at the mean of their shares of health, if the enemy has the larger; a big one loses only the points gained."""
    if t is None or u.hp / float(u.max_hp) >= t.hp / float(t.max_hp):
        return
    x = (u.hp / float(u.max_hp) + t.hp / float(t.max_hp)) / 2.0
    got = int(x * u.max_hp + 0.5) - u.hp
    lost = got if t.big else t.hp - int(x * t.max_hp + 0.5)
    G.restore(u, u, got, f, src)
    G.harm(u, t, lost, f, src)


@verb("gold", "n")
def _gold(u, t, d, w, f, src):
    f.count("gold found", int(d["n"]))
    f.tell(u, src, "%d gold" % d["n"])


@verb("torch", "x", "turns")
def _torch(u, t, d, w, f, src):
    """A Burn of x of its best on the enemy's whole row; a stronger one that burns there stays."""
    for e in row_of(t):
        burn(u, e, d["x"] * best(u), int(d["turns"]), f, src)


def row_of(t):
    return [] if t is None else [e for e in t.team if e.hp > 0 and G.standing(e) == G.standing(t)]


def burn(u, e, bite, turns, f, src):
    was = e.burn_t > 0
    e.burn_t, e.burn_d, e.burn_by = max(e.burn_t, turns), max(e.burn_d, bite), u.slot
    f.tell(u, src, "%s: burn" % e.name)
    G.burned(u, e, was, f)


@verb("straw")
def _straw(u, t, d, w, f, src):
    """Draw: one pick among the living enemies."""
    live = [e for e in u.opp if e.hp > 0]
    if live:
        G.lose_turn(u, live[f.rng.pick([1] * len(live))], f, src, "%s draws the short straw")


@verb("beside")
def _beside(u, t, d, w, f, src):
    for p in (w.place - 1, w.place + 1):
        wake(u, w.owner, p, w.kept, f, w.struck, w.skl, w.deg, w.dmg, w.cast)


@verb("bells")
def _bells(u, t, d, w, f, src):
    for p in sorted(w.owner.die):
        if p != w.place:
            wake(u, w.owner, p, w.kept, f, w.struck, w.skl, w.deg, w.dmg, w.cast)


@verb("parrot")
def _parrot(u, t, d, w, f, src):
    """The last rune's own words again, on the number it went off with, at the enemy this roll is about."""
    if f.lt["last"] is not None:
        rid, n = f.lt["last"]
        f.tell(u, src, "%s once more (%d)" % (rid, n))
        fire(u, rid, Wake(u, w.tgt, w.struck, w.skl, w.deg, n, w.dmg, w.cast, w.owner, w.place), f)


@verb("pocket")
def _pocket(u, t, d, w, f, src):
    """The number is kept, one at a time, from fight to fight until a camp. A number out of a pocket goes into none."""
    if u.gn.get("from pocket") == M._CLOCK[1]:
        return
    u.pocket = w.kept
    f.tell(u, src, "keeps the %d" % w.kept)


@verb("hurry")
def _hurry(u, t, d, w, f, src):
    """The next other member whose turn is still to come this round has it now."""
    i = next((i for i, (x, first) in enumerate(f.turns) if first and x.side == 0 and x is not u and x.hp > 0), None)
    if i is not None:
        x = f.turns.pop(i)
        f.turns.insert(0, x)
        f.tell(u, src, "%s is next" % x[0].name)


@verb("lend")
def _lend(u, t, d, w, f, src):
    """The die it is cut into is read as well by the next number another hero shows."""
    f.lt["loan"] = w.owner
    f.tell(u, src, "the next number wakes the runes of %s's die too" % w.owner.name)


@verb("catching")
def _catching(u, t, d, w, f, src):
    """Every ill of the enemy's on the next in ring order as well; alone, each with turns has one more."""
    if t is None or not G.ills(t):
        return
    rest = G.ring(t, [e for e in u.opp if e.hp > 0 and e is not t])
    if not rest:
        for k in ("burn_t", "chill", "buffet", "dazzle"):
            if getattr(t, k) > 0:
                setattr(t, k, getattr(t, k) + 1)
        f.tell(u, src, "%s's troubles last longer" % t.name)
        return
    e = rest[0]
    f.tell(u, src, "it jumps to %s" % e.name)
    if t.burn_t > 0:
        was = e.burn_t > 0
        e.burn_t, e.burn_d, e.burn_by = max(e.burn_t, t.burn_t), max(e.burn_d, t.burn_d), t.burn_by
        G.burned(u, e, was, f)
    for k in ("chill", "buffet", "dazzle"):
        if getattr(t, k) > 0:
            setattr(e, k, max(getattr(e, k), getattr(t, k)))
            setattr(e, k + "_by", getattr(t, k + "_by"))
    if t.stag and not e.stag and e.steady == 0:
        e.stag, e.stag_by = True, t.stag_by
        G.staggered(e, u, f)
    for k in ("clumsy", "barb", "cracked"):
        if k in t.worn and k not in e.worn:
            e.worn[k] = dict(t.worn[k])


@verb("snowball", "x", "less")
def _snowball(u, t, d, w, f, src):
    """Through every enemy in ring order from this one, the last for x of its best, each before for less, ice, no roll."""
    if t is None:
        return
    line = G.ring(t, [e for e in u.opp if e.hp > 0])
    for i, e in enumerate(line):
        x = max(d["less"], d["x"] - d["less"] * (len(line) - 1 - i))
        G.harm(u, e, G.natured(e, x * best(u), "ice"), f, src)


@verb("rockets", "x", "max")
def _rockets(u, t, d, w, f, src):
    """One for each rune that went off this fight, this one too. Draw: a pick each among those who still stand."""
    for _ in range(min(int(d["max"]), f.lt["woken"])):
        live = [e for e in u.opp if e.hp > 0]
        if not live:
            return
        G.harm(u, live[f.rng.pick([1] * len(live))], d["x"] * best(u), f, src)


@verb("kin", "x")
def _kin(u, t, d, w, f, src):
    """A hit's share on every other enemy of the struck one's name; on itself when it is the only one."""
    s = w.struck
    if s is None or s.side != 1 or w.deg < HIT or w.dmg <= 0:
        return
    kin = [e for e in s.team if e.hp > 0 and e is not s and e.name == s.name] or [s]
    for e in kin:
        G.harm(u, e, d["x"] * w.dmg, f, src)


@verb("forget")
def _forget(u, t, d, w, f, src):
    """The move it shows is struck out for this fight and another shown in its place (rules_d20's choose_intent). Draws: its."""
    if t is None or not t.intents:
        return
    it = t.intents.pop(0)
    t.omen_state.pop(id(it), None)
    t.gn.setdefault("forgot", set()).add(it[0]["name"])
    new = M.choose_intent(t, f.party, f.foes, f.rng)
    t.intents.insert(0, new)
    f.tell(u, src, "%s forgets its %s: %s instead" % (t.name, it[0]["name"], new[0]["name"]))


@verb("number", "x")
def _number(u, t, d, w, f, src):
    """The number itself, times the land."""
    if t is not None:
        G.harm(u, t, d["x"] * w.kept * land_of(u), f, src)


@verb("bar")
def _bar(u, t, d, w, f, src):
    """Until its next turn another member's hit whose die shows more than the number is a crit (rules_d20's crit_from)."""
    lay_one(u, "bar", 1, src, f, n=w.kept)
    f.tell(u, src, "%d to beat" % w.kept)


@verb("gap")
def _gap(u, t, d, w, f, src):
    """Until its next turn every blade of the band reaches both rows (rules_d20's cands and areas)."""
    lay_one(u, "gap", 1, src, f)
    f.tell(u, src, "their front row stands apart")


def lay_one(u, kind, turns, src, f, **x):
    for th in list(u.things):
        if th.kind == kind:
            G.ends(th)
    return G.lay(u, G.Thing(kind, u, turns, src, **x), f)


@verb("fresh")
def _fresh(u, t, d, w, f, src):
    u.flips, u.sides, u.cp_uses = max(u.flips, u.flips_max), max(u.sides, u.sides_max), max(u.cp_uses, u.cp_max)
    f.tell(u, src, "fresh again (%d flips, %d sidesteps, %d uses)" % (u.flips, u.sides, u.cp_uses))


@verb("doorstop", "x", "turns")
def _doorstop(u, t, d, w, f, src):
    """The number, times the land, as a shield on the member whose shown blows would take the largest share of its health (with
    none shown, the most hurt)."""
    inc = M.incoming(u.team, u.opp, u)[0]
    p = max((p for p in u.team if p.hp > 0), key=lambda p: (max(0.0, inc[id(p)] - p.shield) / p.hp, -p.hp / float(p.max_hp), -p.slot))
    n = d["x"] * w.kept * land_of(u)
    p.shield, p.shield_t = max(p.shield, n), max(p.shield_t, int(d["turns"]))
    f.tell(u, src, "%s is behind a %d" % (p.name, n))


@verb("wish")
def _wish(u, t, d, w, f, src):
    """Its Signature, free, its charge as it was."""
    live = [e for e in u.opp if e.hp > 0]
    if u.sig is None or not live:
        return
    f.tell(u, src, u.sig["form"] or u.sig["name"])
    if u.sig["kind"] == "attack":
        G.cast(u, u.sig, G.best_attack(u, u.sig, u.opp)[1], f)
    else:
        G.play_support(u, u.sig, G.support_worth(u, u.sig, u.team, u.opp)[1], f)


@verb("chicken", "turns")
def _chicken(u, t, d, w, f, src):
    """It does nothing for its next turns or until it is hurt; a big one's next move is weaker."""
    if t is None:
        return
    if t.big:
        G.lose_turn(u, t, f, src, "%s clucks")
    else:
        t.cower = max(t.cower, int(d["turns"]))
        f.tell(u, src, "%s is a chicken" % t.name)


@verb("breath")
def _breath(u, t, d, w, f, src):
    """Every enemy action still to come this round is lost, a big one's too."""
    for e in u.opp:
        n = sum(1 for x, first in f.turns if x is e)
        if e.hp > 0 and n:
            e.skip = max(e.skip, n)
            f.tell(u, src, "%s stands still" % e.name)


# ---- 5. charms and weapons in a fight

def day_of(f):
    lt = f.state.get("loot")
    return lt["day"] if lt else {}


def fight_starts(f):
    """After growth's: the day's food, and what a charm or a weapon does before the first round."""
    day = day_of(f)
    for u in f.party:
        if u.hp <= 0:
            continue
        if day.get("mana"):
            u.mana = max(u.mana, day["mana"] * u.max_mana)
        h = u.gear
        if h.get("FULL"):
            u.sigc, u.mana = 100, 0.0
        if h.get("HORN"):
            u.taunt = max(u.taunt, 2)
        if h.get("UNSEEN"):
            G.wear(u, "unseen", 99, u, u.charm)
        if h.get("LOADED"):
            u.gn["loaded"] = True
        if u.hero:
            shape(u)


def orders(party):
    """After the order is rolled: whoever blows the horn is first in it."""
    for u in party:
        if u.gear.get("HORN"):
            u.order = 5000


def more(u, rnd):
    """Actions more in this turn, once the first is done (RUSH)."""
    return 1 if rnd == 1 and u.gear.get("RUSH") else 0


def sits_out(u, rnd):
    return rnd == 2 and bool(u.gear.get("RUSH"))


def turn_starts(u, f):
    """A hero's turn starts: it is back in its own row (STEP); a spark more; its Strike as it stands."""
    if u.gear.get("STEP") and u.at == "back":
        u.at = None
    if u.gear.get("SPARKS"):
        u.gn["sparks"] = min(u.gear["SPARKS"], u.gn.get("sparks", 0) + 1)
    shape(u)


def turn_ends(u, f):
    """A hero's turn is over: with STEP it goes to the back row while another member holds the front one (the simulated player's:
    a blade that leaves somebody sturdy there)."""
    if u.gear.get("STEP") and u.rank == "front" and u.at is None and u.hp > 0:
        rest = [p for p in u.team if p is not u and p.hp > 0 and G.standing(p) == "front"]
        if rest and (max(p.hp / float(p.max_hp) for p in rest) >= min(0.5, u.hp / float(u.max_hp)) or u.hp < 0.4 * u.max_hp):
            u.at = "back"
            f.tell(u, u.charm, "steps back")


def calls(u, mode, f):
    """Before a hero's roll: what it says the number will be. The simulated player says low (a high one mostly hits anyway), high
    when it keeps the higher of two, and what a die laid before it shows."""
    src = u.gn.pop("calls", None)
    if src:
        u.gn["call"] = ("high" if u.fate > 10 else "low") if u.fate is not None else "high" if mode > 0 else "low"
        f.count("called")
        f.tell(u, src, "calls it %s" % u.gn["call"])


def called(u, kept):
    """Is this number what the hero called (or would call, for the simulated player's odds)?"""
    way = u.gn.get("call") or ("low" if u.gn.get("calls") else None)
    return way is not None and (kept <= 10) == (way == "low")


def odd(att, t):
    """What loot makes odd about a reading, for the odds; None: nothing."""
    k = ()
    if att.side == 0:
        if att.gn.get("call") or att.gn.get("calls"):
            k += ("call", att.gn.get("call") or "low")
        if att.gear.get("ALL_CRIT"):
            k += ("all crit",)
    elif t.gear.get("ALL_CRIT"):
        k += ("all crit",)
    return k or None


def bar(att, frm):
    """The crit face of a member's roll while another's bar stands: one more than the lowest of them."""
    for h in att.team or ():
        if h is not att and h.things and h.hp > 0:
            for th in h.things:
                if th.kind == "bar":
                    frm = min(frm, th.n + 1)
    return frm


def moved_reach(u, skl):
    """Does something between the rows change whom this move reaches: a gap, for a blade of the band's; fog, for an arrow or a
    spell of either side's?"""
    r = M.reach(u, skl)
    if r == "melee":
        return u.side == 0 and gap(u.team)
    return r != "thrown" and fogged(u)


def gap(team):
    return any(th.kind == "gap" for h in team or () if h.things and h.hp > 0 for th in h.things)


def fog(party):
    """Does fog lie over the fight (whoever of the band broke the bottle)?"""
    return next((th for h in party or () if h.things and h.hp > 0 for th in h.things if th.kind == "fog"), None)


def fogged(u):
    return fog(u.team if u.side == 0 else u.opp) is not None


def aiming(u, rest):
    """Of these enemies, those whose next shown blow is at this member alone."""
    return [e for e in rest if e.hp > 0 and not G.idle(e) and any(
        it[0]["kind"] == "attack" and it[0]["target"] == "one" and (it[1] is u or u.taunt > 0) for it in G.will(e)[:1])]


def strikes(u, s, tgt, paid, f):
    """A hero's Strike with a weapon that does something else than strike: True if it is done with it. A crossbow is loaded; a
    book reads out a spell every so many Strikes; a wand is held out to a friend."""
    if s["kind"] == "load":
        u.gn["loaded"] = True
        f.tell(u, u.weapon, "loaded")
        return True
    if s["kind"] == "wand":
        x = u.gear["TO_FRIEND"] * strike_size(u)
        tgt.gn["wand"] = (x, u)
        f.tell(u, u.weapon, "%s's next hit does %d more" % (tgt.name, x))
        return True
    n = u.gear.get("LEFT_BEHIND")
    if n:
        u.gn["read"] = u.gn.get("read", 0) + 1
        if u.gn["read"] % n == 0:
            reads(u, tgt, f)
            return True
    return False


def reads(u, tgt, f):
    """A spell the hero knows at its level and does not carry (it carries them all: one of those), free, in the form it has. Draw:
    one pick."""
    here = [k["name"] for k in u.kit]
    known = [n for lv, n in M.template(u.name, u.style)["kit"] if lv <= u.level and n != "Strike"]
    pool = [n for n in known if n not in here] or known
    name = pool[f.rng.pick([1] * len(pool))]
    s = G.move(name, u.grown["forms"], u.grown["cards"], u.name)
    f.count("read out")
    f.tell(u, u.weapon, "reads out %s" % (s["form"] or s["name"]))
    if s["kind"] == "attack":
        one = tgt[0] if isinstance(tgt, list) else tgt
        place = one if s["target"] == "one" and one in M.cands(u, s, u.opp) else G.best_attack(u, s, u.opp)[1]
        G.cast(u, s, place, f)
    else:
        G.play_support(u, s, G.support_worth(u, s, u.team, u.opp)[1], f)


def struck(u, s, tgt, c, paid, f):
    """After a hero's attack, its casts done: a crossbow is empty; the sparks are gone; a loud shot turns every blow at one to
    whoever fired it; a spell that was paid for is followed by the wand's own bolt."""
    if s["name"] == "Strike":
        if u.gear.get("LOADED"):
            u.gn["loaded"] = c is not None and c.kills > 0
        if u.gear.get("SPARKS"):
            u.gn["sparks"] = 0
        if u.gear.get("LOUD") and u.hp > 0:
            u.taunt = max(u.taunt, 1)
            for e in u.opp:
                for it in e.intents if e.hp > 0 else ():
                    if it[0]["kind"] == "attack" and it[0]["target"] == "one":
                        it[1] = u
            f.tell(u, u.weapon, "everyone heard that")
        shape(u)
    elif paid > 0 and u.gear.get("AFTER_SPELL"):
        one = tgt[0] if isinstance(tgt, list) else tgt
        f.todo.append(lambda: G.free_blow(f, u, u.weapon, u.gear["AFTER_SPELL"], one if one is not None and one.side == 1 and one.hp > 0 else None))


def strike_size(u):
    """What a full hit of the hero's plain Strike does."""
    s = SK["Strike"]
    return (K["STRIKE_MAGIC"] * u.magic if M.bolt(u) else u.power) * s["mult"] * u.out


def after(att, b, f):
    """After a member's hit: what a friend's wand put on it goes with the first: so much more, light, and all the fire on a body
    that burns, at once."""
    w = att.gn.get("wand")
    if w is None or b.deg < HIT or not b.main:
        return
    att.gn.pop("wand")
    x, h = w
    f.count("wand")
    if b.tgt.hp > 0:
        G.harm(h, b.tgt, G.natured(b.tgt, x, "light"), f, h.weapon or "wand", b=b)
    if b.tgt.hp > 0 and b.tgt.burn_t > 0:
        n = G.burn_left(b.tgt) * max(1, int(b.tgt.burn_d + 0.5))
        b.tgt.burn_t = 0
        G.burns(h, b.tgt, n, f, h.weapon or "wand", b)


@G.verb("mend_aimed", "x")
def _mend_aimed(u, t, d, b, f, src):
    """The member that enemy's next blow is at is mended by x of what this one did; if it is at none or at several, the most hurt."""
    it = next((it for it in G.will(t)[:1] if it[0]["kind"] == "attack" and it[0]["target"] == "one"), None) if t.hp > 0 else None
    p = it[1] if it is not None and it[1] is not None and it[1].hp > 0 else M.most_hurt(u.team)
    if p is not None:
        G.restore(u, p, int(d["x"] * b.dmg * M.mend_more(u) + 0.5), f, src)


@G.verb("store", "x", "max")
def _store(u, t, d, b, f, src):
    """x of what the blow did is kept for the next mend, so many plain Strikes at the most."""
    u.gn["stored"] = min(d["max"] * strike_size(u), u.gn.get("stored", 0.0) + d["x"] * b.dmg)
    f.tell(u, src, "%d saved up" % u.gn["stored"])


@G.verb("behind_it", "x", "turns")
def _behind_it(u, t, d, b, f, src):
    """x of what the blow did stands before the hero as a shield."""
    G.shield(u, u, d["x"] * b.dmg * M.shield_more(u), int(d["turns"]), f, src)
    f.tell(u, src, "a shield of %d" % u.shield)


G.WORTH.update(         # what these are worth to the simulated player, in growth's table
    mend_aimed=lambda u, d, e, s: G.mend_worth(u, 0.7 * d["x"] * M.damage(u, e, s)),
    store=lambda u, d, e, s: 0.35 * d["x"] * M.damage(u, e, s) if u.gn.get("stored", 0.0) < d["max"] * strike_size(u) else 0.0,
    behind_it=lambda u, d, e, s: 0.6 * min(0.7 * d["x"] * M.damage(u, e, s), M.incoming(u.team, u.opp, u)[0][id(u)]) if u.shield <= 0 else 0.0)


def gives_back(u, s, tgt, f):
    """After a mend of a hero's: what was stored goes to whom it mended (to the most hurt, if it mended several)."""
    x = u.gn.get("stored", 0.0)
    if u.gear.get("STORE") and x >= 1.0 and s["kind"] in ("heal", "revive"):
        p = tgt if tgt is not None and not isinstance(tgt, list) and s["target"] != "allies" else M.most_hurt(u.team)
        if p is not None and p.hp > 0:
            u.gn["stored"] = 0.0
            G.restore(u, p, int(x * M.mend_more(u) + 0.5), f, u.weapon)


def catches(t, f):
    """A blow has brought a hero to 0: with LAST_ACT it stands at 1 for one action more, taken when the move in hand is whole; then
    it falls, unless that won the fight. Once a fight."""
    if not t.hero or not t.gear.get("LAST_ACT") or t.gn.get("candle"):
        return False
    t.hp, t.killer, t.gn["candle"] = 1, None, True
    f.count("last act")
    f.tell(t, t.charm, "one more turn")
    f.todo.append(lambda: last_act(t, f))
    return True


def last_act(t, f):
    if t.hp <= 0:
        return
    G.act_now(t, 1, f)
    if t.hp > 0 and any(e.hp > 0 for e in t.opp):
        t.hp, t.killer = 0, None
        f.tell(t, t.charm, "burnt down")
        G.fallen(t, None, f)


def member_fell(t, f):
    """A member has fallen: the day's pie stands the first one up again; then whoever wears the ribbon acts at once, once a
    round."""
    day = day_of(f)
    if day.get("rise"):
        t.hp = max(1, int(day.pop("rise") * t.max_hp + 0.5))
        G.up(t)
        f.count("rose")
        f.say("    %s gets straight back up (%d)" % (t.name, t.hp))
        return
    for h in t.team:
        if h is not t and h.hero and h.hp > 0 and h.gear.get("FRIEND_FALLS") and h.gn.get("ribbon") != M._CLOCK[0]:
            h.gn["ribbon"] = M._CLOCK[0]
            f.count("ribbon")
            f.tell(h, h.charm, "acts at once")
            f.todo.append(lambda h=h: G.act_now(h, 1, f))


def cured(f):
    """After an enemy's action, on a day nothing sticks: no ill on a member has more than one turn."""
    if day_of(f).get("short"):
        for p in f.party:
            p.burn_t, p.chill, p.buffet, p.dazzle = min(p.burn_t, 1), min(p.chill, 1), min(p.buffet, 1), min(p.dazzle, 1)


# ---- 6. bottles

def stock(state, name):
    """How many the band has: the red ones are the state's potions, as they always were."""
    if BOTTLES[name]["do"][0]["verb"] == "gulp":
        return state["potions"]
    lt = state.get("loot")
    return lt["bag"].get(name, 0) if lt else 0


def uncork(state, name):
    if BOTTLES[name]["do"][0]["verb"] == "gulp":
        state["potions"] -= 1
    else:
        state["loot"]["bag"][name] -= 1


def bottle(what):
    """The bottle that does this, by its verb."""
    return next(b["id"] for b in DATA["potions"] if b["do"][0]["verb"] == what)


def pour(u, name, f):
    """A bottle is used by u, wherever it came from."""
    f.count("bottle:" + name)
    for d in BOTTLES[name]["do"]:
        G.VERBS[d["verb"]][0](u, None, d, None, f, name)


def drinkers(u):
    """Who has of what u drinks: itself, and with SHARE_DRINK the most hurt other member of its row; nobody whom no draught
    helps."""
    out = [u]
    if u.gear.get("SHARE_DRINK"):
        near = [p for p in u.team if p is not u and p.hp > 0 and G.standing(p) == G.standing(u)]
        out += [M.most_hurt(near)] if near else []
    return [p for p in out if not p.gear.get("NO_POTION")]


@verb("gulp", "x")
def _gulp(u, t, d, w, f, src):
    for p in drinkers(u):
        G.restore(u, p, int(d["x"] * p.max_hp + 0.5), f, src)


@verb("fill")
def _fill(u, t, d, w, f, src):
    for p in drinkers(u):
        p.mana = float(p.max_mana)
        f.tell(u, src, "%s's mana is full" % p.name)


@verb("scorch", "x", "turns")
def _scorch(u, t, d, w, f, src):
    """Fire on the ground under a row of enemies (both with BOTH_ROWS): x of its best to whoever starts a turn there, for so many
    rounds. The simulated player's row: where the most health burns."""
    live = [e for e in u.opp if e.hp > 0]
    if not live:
        return
    rows = scorched(u, d, live)
    for r in rows:
        for th in list(u.things):
            if th.kind == "ground" and th.name == "fire" and th.rank == r and th.who == 1:
                G.ends(th)
        G.lay(u, G.Thing("ground", u, int(d["turns"]), src, name="fire", rank=r, x=d["x"] * best(u) / (u.magic * u.out), who=1), f)
        f.tell(u, src, "fire under their %s row" % r)


def scorched(u, d, live):
    if u.gear.get("BOTH_ROWS"):
        return ["front", "back"]
    x = d["x"] * best(u) * d["turns"]
    return [max(("front", "back"), key=lambda r: (sum(min(e.hp, x) for e in live if G.standing(e) == r), r))]


@verb("fog", "turns")
def _fog(u, t, d, w, f, src):
    """Until its next turn (a round more with BOTH_ROWS) no arrow and no spell of either side reaches a back row that has a front
    one before it."""
    lay_one(u, "fog", int(d["turns"]) + int(bool(u.gear.get("BOTH_ROWS"))), src, f)
    f.tell(u, src, "fog lies between the rows")


@verb("rouse", "x")
def _rouse(u, t, d, w, f, src):
    p = next((p for p in sorted(u.team, key=lambda p: (not p.hero, -max(p.power, p.magic), p.slot)) if p.hp <= 0), None)
    if p is not None:
        p.hp = max(1, int(d["x"] * p.max_hp + 0.5))
        G.up(p)
        f.tell(u, src, "%s stands up again (%d)" % (p.name, p.hp))


@verb("turn_die")
def _turn_die(u, t, d, w, f, src):
    pass                            # read in the middle of a roll (dropped)


def dropped(att, group, skl, dice, chill, bless, buffs, terms, shares, out, f):
    """A die that was just rolled is turned over by a drop out of the pack, anyone's, before the blow lands. The simulated player:
    an enemy's hit that would fell a member, or take four tenths of its health, if the other side only grazes; a hero's miss or
    graze with its Signature, or with a move it paid for whose other side fells the target."""
    name = bottle("turn_die")
    if stock(f.state, name) <= 0 or skl.get("omen") or len(out) == 0 or out[0][6] not in dice:
        return out
    o0 = out[0]
    k = o0[6]
    alt = [21 - x if x == k else x for x in dice]
    if att.side == 1:
        t = o0[0]
        if t.side != 0 or o0[1] < HIT or not (o0[2] >= t.hp + t.shield or o0[2] - t.shield >= 0.4 * t.max_hp):
            return out
        new = M.outcome(att, group, skl, alt, chill, bless, buffs, terms, 0, shares)
        if new[0][1] > GRAZE:
            return out
    else:
        if not att.hero or skl.get("other_side") or skl.get("passes", 1) > 1:
            return out
        new = M.outcome(att, group, skl, alt, chill, bless, buffs, terms, 0, shares)
        up, was = M.worth(new), M.worth(out)
        if not (up - was >= 1000.0 and M.sparam(att, skl, "cost") > 0) and not (skl is att.sig and up - was >= 0.9 * M.damage(att, group[0], skl)):
            return out
    uncork(f.state, name)
    f.count("bottle:" + name)
    f.say("    a drop out of the pack turns %s's %d into a %d" % (att.name, k, 21 - k))
    dice[:] = alt
    return new


# ---- 7. the simulated player in a fight. Worths are points of damage that count, as growth counts them

def number_worth(u, n, f):
    """What the rune under this number is worth to a hero now (0: none, or it has gone off this turn)."""
    p = place_of(n)
    return rune_worth(u, u, p, n, f) if p in u.die else 0.0


def rune_worth(u, h, p, n, f, deep=0):
    if f.lt["at"].get((h.slot, p)) == M._CLOCK[1]:
        return 0.0
    return sum(do_worth(u, h, p, n, d, f, deep) for d in RUNES[h.die[p]]["do"])


def do_worth(u, h, p, n, d, f, deep=0):
    """What one verb of a rune is worth to it, roughly: enough to choose which to set off and whether to flip for it."""
    v, x, b = d["verb"], d.get("x", 1.0), best(u)
    live = [e for e in u.opp if e.hp > 0]
    if not live:
        return 0.0
    t = aim(u, None, f)
    if v in ("beside", "bells") and not deep:
        ps = (p - 1, p + 1) if v == "beside" else [q for q in h.die if q != p]
        return sum(rune_worth(u, h, q, n, f, 1) for q in ps if q in h.die)
    if v == "parrot" and not deep:
        last = f.lt["last"]
        return sum(do_worth(u, h, p, last[1], e, f, 1) for e in RUNES[last[0]]["do"]) if last else 0.0
    if v == "level":
        a, c = u.hp / float(u.max_hp), t.hp / float(t.max_hp)
        return 0.0 if a >= c else (c - a) / 2.0 * (u.max_hp + (0 if t.big else t.max_hp))
    if v == "torch":
        return sum(min(e.hp, 0.8 * x * b * d["turns"]) for e in row_of(t))
    if v == "status":
        return M.stagger_worth(t, u.team) if t.steady == 0 and not t.stag else 0.0
    if v == "straw":
        return sum(G.lost_worth(e) for e in live) / len(live)
    if v == "mend":
        return G.mend_worth(u, x * u.max_hp)
    if v == "snowball":
        return sum(min(e.hp, max(d["less"], x - d["less"] * i) * b) for i, e in enumerate(live))
    if v == "rockets":
        return min(sum(e.hp for e in live), 0.9 * x * b * min(d["max"], f.lt["woken"] + 1))
    if v == "number":
        return min(t.hp, x * n * land_of(u))
    if v == "forget":
        return 0.4 * G.turn_worth(t)
    if v == "fresh":
        return 0.4 * b * (u.flips_max - u.flips) + 0.7 * b * (u.cp_max - u.cp_uses) + 0.3 * b * (u.sides_max - u.sides)
    if v == "doorstop":
        inc = M.incoming(u.team, u.opp, u)[0]
        return min(x * n * land_of(u), max(inc[id(q)] for q in u.team if q.hp > 0))
    if v == "chicken":
        return 0.6 * G.lost_worth(t)
    if v == "breath":
        return sum(G.turn_worth(e) for e in {id(y): y for y, first in f.turns if y.side == 1 and y.hp > 0}.values())
    return b * {"act": 1.3, "hand": 0.4, "cheer": 0.9, "call": 0.5, "dip": 0.5, "gold": 0.3, "pocket": 0.3, "hurry": 0.2, "lend": 0.4,
                "catching": 0.5 if G.ills(t) else 0.0, "kin": 0.6, "bar": 0.4, "gap": 0.3, "wish": 3.0}.get(v, 0.0)


def flip_gain(u, was, now, f):
    """What a flip changes under the number: the rune it would set off less the one it turns away."""
    return number_worth(u, now, f) - number_worth(u, was, f) if u.die else 0.0


def pockets(u, f):
    """As a hero's turn starts: a low number out of a pocket (seven or less) is laid before the enemy with the heaviest shown
    blow, if that would cost a member a fifth of its health."""
    n = u.pocket
    if n is None or n > 7:
        return
    es = [e for e in u.opp if e.hp > 0 and e.fate is None and not G.idle(e) and e.cower == 0]
    e = max(es, key=lambda e: (M.shown(e, u.team, True), -e.slot), default=None)
    if e is not None and M.shown(e, u.team, True) >= 0.2 * min(p.max_hp for p in u.team if p.hp > 0):
        e.fate, u.pocket = n, None
        f.count("pocket spent")
        f.tell(u, named("pocket"), "%s's next die is the %d" % (e.name, n))


def from_pocket(att, t, skl, f):
    """Before a hero's roll: a number out of a pocket of the band's that it finds tempting (growth's tempting) is the roll."""
    for h in att.team:
        if h.pocket is not None and h.hp > 0 and h.pocket > 10 and G.tempting(att, t, skl, h.pocket):
            att.fate, h.pocket = h.pocket, None
            att.gn["from pocket"] = M._CLOCK[1]
            f.count("pocket spent")
            f.tell(h, named("pocket"), "%s rolls the %d" % (att.name, att.fate))
            return True
    return False


def quick(u, party, foes, state, used, f):
    """A bottle as the turn's quick action, when the red one was not needed. In this order: salts for the fallen; a blue one when
    a paid move is out of reach; fire where it burns enough; fog against shots at the back row. Is the quick action spent?"""
    if used or u.numb > 0 or not state.get("loot"):
        return used
    live = [e for e in foes if e.hp > 0]
    left = sum(e.hp for e in live)
    b = best(u)

    def take(name):
        uncork(state, name)
        f.say("  %s uses a %s" % (u.name, name))
        pour(u, name, f)
        G.whole(f)
        return True
    name = bottle("rouse")
    if stock(state, name) > 0 and any(p.hp <= 0 for p in party) and left > 3.0 * b:
        return take(name)
    name = bottle("fill")
    paid = [s for s in u.kit if s["cost"] > 0]
    if stock(state, name) > 0 and not u.gear.get("NO_POTION") and paid and u.mana < min(M.cost_of(u, s) for s in paid) and left > 5.0 * b:
        return take(name)
    name = bottle("scorch")
    if stock(state, name) > 0:
        d = BOTTLES[name]["do"][0]
        rows = scorched(u, d, live)
        if sum(min(e.hp, d["x"] * b * d["turns"]) for e in live if G.standing(e) in rows) >= 1.9 * b * len(rows):
            return take(name)
    name = bottle("fog")
    if stock(state, name) > 0 and not fogged(u):
        back = [p for p in party if p.hp > 0 and not M.in_front(p)]
        due = {id(p): 0.0 for p in back}
        for e in live:
            for s, t in M.live_intents(e)[:1]:
                if s["kind"] == "attack" and M.reach(e, s) != "melee":
                    for p in (back if s["target"] == "all" else [t]):
                        if id(p) in due:
                            due[id(p)] += M.expect(e, p, s)
        if any(due[id(p)] >= 0.35 * p.max_hp or due[id(p)] >= p.hp for p in back):
            return take(name)
    return False


def load_worth(u, foes):
    """What loading the crossbow is worth: the shot it makes ready, a turn later."""
    s = dict(u.own_strike, _at={})
    return 0.55 * G.standing_later(u) * G.best_attack(u, s, foes)[0]


def friend_strike(u, foes):
    """A Strike held out to a friend (TO_FRIEND) as a choice: (what it is worth, the move, who)."""
    best_ = (0.0, None, None)
    x = u.gear["TO_FRIEND"] * strike_size(u)
    burning = max([G.burn_left(e) * e.burn_d for e in u.opp if e.hp > 0 and e.burn_t > 0] or [0.0])
    for p in u.team:
        if p is not u and p.hp > 0 and "wand" not in p.gn:
            v = 0.62 * x + 0.35 * burning + 0.01 * max(p.power, p.magic)
            if v > best_[0]:
                best_ = (v, dict(u.kit[0], kind="wand", target="ally", rows=[], _at={}), p)
    return best_


# ---- 8. the run: what is found, who gets it, the anvil, the day's food

def draw(what, state, rng, party=None):
    """One thing of a kind that the band has not: a stone any of the runes (hearts never), a heart, a charm, a weapon of a class in
    the band, a road thing, a bottle, a food. Draw: one pick. None: there is none left."""
    lt = state["loot"]
    if what == "stone":
        pool = [r["id"] for r in DATA["runes"] if r["home"] not in HEARTS]
    elif what == "heart":
        pool = [r["id"] for r in DATA["runes"] if r["home"] in HEARTS]
    elif what == "charm":
        has = set(lt["charms"]) | {g["charm"] for g in lt["seats"].values()}
        pool = [c for c in CHARMS if c not in has]
    elif what == "weapon":
        has = set(lt["weapons"]) | {g["weapon"] for g in lt["seats"].values()}
        cls = {p.name for p in party if p.hero}
        pool = [w["id"] for w in DATA["weapons"] if not w["plain"] and w["cls"] in cls and w["id"] not in has]
    elif what == "thing":
        pool = [t for t in THINGS if t not in lt["belt"]]
    elif what == "bottle":
        pool = [b["id"] for b in DATA["potions"]]
    else:
        pool = [x["id"] for x in DATA["foods"]]
    return pool[rng.pick([1] * len(pool))] if pool else None


def several(kinds, state, rng, party):
    """What lies side by side for the band to choose from: one draw a kind, none twice."""
    out = []
    for k in kinds:
        x = draw(k, state, rng, party)
        if x is not None and (k, x) not in out:
            out.append((k, x))
    return out


def take(what, x, party, state):
    """A find goes into the pack, or to use at once where nothing is lost by it: a stone and a heart wait for the anvil; a charm
    goes to whom it suits among those with none; a weapon to its class; a bottle and a food into the pack while there is room.
    Was there any use for it?"""
    lt = state["loot"]
    if what in ("stone", "heart"):
        lt["stones" if what == "stone" else "hearts"].append(x)
    elif what == "charm":
        seat = wants_charm(x, party, lt)
        if seat is None:
            lt["charms"].append(x)
            return False
        lt["seats"][seat]["charm"] = x
        put_on(party, state)
    elif what == "weapon":
        seat = next((s for s, p in enumerate(party) if p.hero and p.name == WEAPONS[x]["cls"] and lt["seats"][s]["weapon"] is None), None)
        if seat is None:
            lt["weapons"].append(x)
            return False
        lt["seats"][seat]["weapon"] = x
        put_on(party, state)
    elif what == "thing":
        if len(lt["belt"]) >= DATA["finds"]["belt"]:
            return False
        lt["belt"].append(x)
    elif what == "bottle":
        if BOTTLES[x]["do"][0]["verb"] == "gulp":
            if state["potions"] >= K["POTIONS_MAX"]:
                return False
            state["potions"] += 1
        else:
            if lt["bag"].get(x, 0) >= DATA["finds"]["bottles"]:
                return False
            lt["bag"][x] = lt["bag"].get(x, 0) + 1
    return True


def wants_charm(x, party, lt):
    """Which seat the simulated player gives a charm: the first class of its "who" with none, else the first hero with none."""
    free = [s for s, p in enumerate(party) if p.hero and lt["seats"][s]["charm"] is None]
    who = CHARMS[x].get("who", ())
    order = sorted(free, key=lambda s: (who.index(party[s].name) if party[s].name in who else 9, s))
    return order[0] if order else None


RATE = {"Warrior": 1.5, "Ranger": 1.5}      # how often a class throws beside the others (three throws a fight; these near five)


def pull(u, rid, die):
    """How much a hero's die pulls a stone: who it suits, how often that hero throws, how full its die is; and the place it would
    have (None: no room). A stone about its neighbours goes where it has most of them."""
    r = RUNES[rid]
    free = [p for p in r["at"] if p not in die]
    if not free:
        return 0.0, None
    v = r["do"][0]["verb"]
    near = max(free, key=lambda p: (((p - 1) in die) + ((p + 1) in die), -free.index(p))) if v == "beside" else free[0]
    fit = 1.3 - 0.1 * r["who"].index(u.name) if u.name in r["who"] else 1.0
    if v == "beside":
        fit = 0.4 + 0.5 * (((near - 1) in die) + ((near + 1) in die))
    if v == "bells":
        fit = 0.3 + 0.25 * len(die)
    return fit * RATE.get(u.name, 1.0) / (1.0 + 0.2 * len(die)), near


def anvil(party, state, rng, strokes=None):
    """A night at the anvil: so many strokes. The simulated player's: hearts first, then the stone some die pulls most; with no
    room for any, two stones melt into one of three (three draws, the one pulled most). What was cut: (seat, place, rune)."""
    lt, done = state["loot"], []
    left = DATA["finds"]["strokes"] if strokes is None else strokes
    seats = [(s, p) for s, p in enumerate(party) if p.hero]
    while left > 0:
        best_ = None
        for pile in ("hearts", "stones"):
            for rid in lt[pile]:
                for s, u in seats:
                    v, p = pull(u, rid, lt["seats"][s]["die"])
                    if p is not None and (best_ is None or v > best_[0]):
                        best_ = (v, pile, rid, s, p)
            if best_ is not None:
                break
        if best_ is not None:
            v, pile, rid, s, p = best_
            lt[pile].remove(rid)
            lt["seats"][s]["die"][p] = rid
            done.append((s, p, rid))
            M.NOTE and M.NOTE("  the anvil: %s's die gets %s on %d and %d" % (party[s].name, rid, 2 * p - 1, 2 * p))
        elif len(lt["stones"]) >= 2:
            lt["stones"] = lt["stones"][2:] + [max((draw("stone", state, rng) for _ in range(3)), key=lambda rid: max(
                pull(u, rid, lt["seats"][s]["die"])[0] for s, u in seats))]
            M.NOTE and M.NOTE("  the anvil: two stones melt into %s" % lt["stones"][-1])
        else:
            break
        left -= 1
    if done:
        put_on(party, state)
    return done


def boss_falls(party, state):
    """After a boss: moss grows on every die that has it, onto the next two empty places, upwards and then down."""
    for g in state["loot"]["seats"].values():
        for p, rid in sorted(g["die"].items()):
            if RUNES[rid]["do"][0]["verb"] == "mend" and RUNES[rid]["home"] == "any":
                free = [q for q in list(range(p + 1, 10)) + list(range(p - 1, 1, -1)) if q not in g["die"]]
                for q in free[:2]:
                    g["die"][q] = rid
                break
    put_on(party, state)


def eat(name, party, state, rng):
    """The band's supper: what it does tomorrow. Strange dreams: one rune more on each die for the day, on an empty place of
    its home. Draws then: for each hero in seat order a pick of a rune and a pick of its place."""
    lt = state["loot"]
    lt["day"], lt["dreams"] = dict(FOODS[name]["day"]) if name else {}, {}
    if lt["day"].get("dream"):
        for s, p in enumerate(party):
            if p.hero:
                pool = [r["id"] for r in DATA["runes"] if r["home"] not in HEARTS]
                rid = pool[rng.pick([1] * len(pool))]
                free = [q for q in HOMES[RUNES[rid]["home"]] if q not in lt["seats"][s]["die"]]
                if free:
                    lt["dreams"][s] = (free[rng.pick([1] * len(free))], rid)
    put_on(party, state)
    if lt["day"].get("side"):
        for p in party:
            if p.sides_max or p.hero:
                p.sides = p.sides_max + int(lt["day"]["side"])


def camped(party):
    """A camp: what was kept in a pocket is gone."""
    for p in party:
        p.pocket = None


# Today's run of 27 stages (rules_d20's run), a stand-in until the journey plays: what a stage leaves, when the anvil is
# struck, what is eaten. LOOT_FINDS=0: nothing is found.

def after_stage(st, door, res, party, state, rng):
    """After a won fight: the gold found in it; then what it leaves. Draws: a fight, one pick of a kind and one of the thing; an
    elite, one of three (stone, charm, stone); a mini-boss, one of three weapons; a boss, two of its hearts."""
    lt = state["loot"]
    n = res.get("g", {}).get("gold found", 0)
    if n:
        lt["gold"] += n
        if D["GOLD"]:
            M.give(state, n)
    if not D["LOOT_FINDS"]:
        return
    fd = DATA["finds"]
    if st["kind"] == "boss":
        boss_falls(party, state)
        for k, x in several(["heart", "heart", "heart", "heart"], state, rng, party)[:fd["hearts"]]:
            found(k, x, party, state)
    elif st["kind"] == "mini":
        choose_one(several(fd["mini"], state, rng, party), party, state)
    elif door == "elite":
        choose_one(several(fd["elite"], state, rng, party), party, state)
    else:
        kinds = [k for k in fd["fight"]]
        k = kinds[rng.pick([fd["fight"][k] for k in kinds])]
        if k != "nothing":
            x = draw(k, state, rng, party)
            if x is not None:
                found(k, x, party, state)


def found(k, x, party, state):
    lt = state["loot"]
    if k == "food":
        state["food"] = min(D["FOOD_MAX"], state["food"] + 1)
        lt["met"].append((k, x))
        lt["supper"].append(x)
        return
    used = take(k, x, party, state)
    lt["met"].append((k, x))
    M.NOTE and M.NOTE("  found: %s%s" % (x, "" if used else " (no use for it)"))


def choose_one(lot, party, state):
    """The simulated player's pick of what lies side by side: a weapon or a charm somebody has no other of, else the stone some
    die pulls most."""
    lt = state["loot"]

    def value(kx):
        k, x = kx
        if k == "weapon":
            s = next((s for s, p in enumerate(party) if p.hero and p.name == WEAPONS[x]["cls"]), None)
            return 2.0 if s is not None and lt["seats"][s]["weapon"] is None else 0.0
        if k == "charm":
            return 1.6 if wants_charm(x, party, lt) is not None else 0.0
        return max(pull(p, x, lt["seats"][s]["die"])[0] for s, p in enumerate(party) if p.hero)
    if lot:
        found(*max(lot, key=lambda kx: (value(kx), -lot.index(kx))), party, state)


def camp(party, state, rng):
    """A camp of today's run: pockets are emptied, three strokes at the anvil, and what was found to eat is eaten."""
    lt = state["loot"]
    camped(party)
    anvil(party, state, rng)
    eat(lt["supper"].pop(0) if lt["supper"] else None, party, state, rng)


# ---- 9. the texts a player reads

HOLE = re.compile(r"\{([a-z]+)(?:\*([0-9.]+))?\}")


def text(x, u=None, land=1):
    """An item's first text with this hero's own numbers in it (None: with the words left in)."""
    def fill(m):
        k, n = m.group(1), float(m.group(2) or 1.0)
        base = {"best": lambda: best(u), "hp": lambda: u.max_hp, "strike": lambda: strike_size(u), "land": lambda: land}[k]()
        return str(int(base * n + 0.5))
    return x["text"] if u is None else HOLE.sub(fill, x["text"])
