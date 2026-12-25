#!/usr/bin/env python3
"""Growth, the second version (GROWTH=2; Claude's call of Dec 21, 2026, on Angel's words of that day: no small
percentages, "+1 fireball or bigger fireball, or fire spreads", "2-3 evolutions per spell"). The reference model's second
file: rules_d20.py plays a fight and a run, this file holds what a hero's growth changes in them. With GROWTH=0 nothing
here is called and no die is drawn.

Growth is data: rules/content/growth.json holds every form, card, knot and trophy; this file knows parts, never names. A
form is its spell with fields changed, plus rows. A card is changes of fields on named spells or of a hero's own numbers,
plus rows, with a value for each of its steps. A row is a moment (when), what must hold (if) and what it does (do).

The file, in order:
  1  the words, the loader and its validator
  2  a hero's growth turned into the moves it fights with
  3  the fight in hand: Field, Cast, Blow, Thing, what a body wears
  4  where bodies stand and how they are moved
  5  damage without a roll, shields and their traits, statuses, falls
  6  the die: dice given, dice read another way, faces that are shut, gold or blank, dice added
  7  a move's shape: its places, its rolls, later, lasting, ground
  8  rows and their verbs
  9  a blow's hooks, in rules_d20's attack
  10 turns, and what an enemy's move meets on its way
  11 a hero's moves on the band, the quick action, the class powers
  12 the simulated player
  13 the run: plain growth, the cards offered, the forms, trophies
What a hero wears and the band carries (THINGS) is said in the same words and laid over all this by rules/things.py (T).

Every draw is made with rules_d20's d20 and d4 (or die) on the fight's own generator, and each says where it stands.
"""
import json
import os

M = D = K = SK = None               # rules_d20 and its tables, bound at the end of its import (bind)
T = None                            # rules/things.py, which binds itself here; asked with THINGS=1 alone
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "growth.json")
DATA, FORMS, CARDS, BASE, TROPHIES = {}, {}, {}, {}, {}
OF_SPELL, OF_CLASS = {}, {}         # a spell's forms in the file's order; a class's cards and knots in the file's order

MISS, GRAZE, HIT, CRIT = 0, 1, 2, 3

# ---- 1. the words

# What a move may have beside rules_d20's own fields (SK's), and what it has when nothing says otherwise.
FIELDS = dict(
    # its rolls
    dice=1,             # so many rolls, each with a d20 of its own, each at "each" of the move
    each=1.0,
    spread="round",     # "round": the target, then the next enemies in ring order, round again; "one": all at the target,
                        # and once it has fallen at the next; "sides": all at the target, each with another neighbour splashed
    pairs=0,            # 1: the dice are thrown together before any is read, one each; a face two of them show is a pair
    extra=(),           # shares: the whole move again at once, once a share, at the next place, with a new die
    spin=0,             # so many times at most it comes again while a new die beats the last; from the second on both ranks,
    spin_x=1.0,         # ... at this share
    passes=1,           # 2: the way back: the hindmost first, the other side of the die (21 less it; of two, the other's)
    read=None,          # "halves": 11 and up a crit, 10 and down a miss, nothing else read; "count": the face is how many
                        # times the blow lands, no number is read
    other_side=0,       # 1: one of their ranks reads the die, the other its other side, whichever way round is worth more
    against=None,       # "die": rolled against the enemy's own die, not its Armour (contest)
    rings=0,            # so many faces lower a crit for each use in a row at one enemy, three rings at most
    swell=None,         # {"by", "x", "max"}: x more of itself for each of a count (SWELLS)
    # whom beside the target
    splash=0.0,         # a share off the same die to other bodies,
    splash_to="beside",     # ... which (SPLASHES),
    splash_n=0,         # ... so many at the most (0: one for beside and behind, all for the rest),
    splash_kw=0,        # ... 1: the move's status too; a status by name: that one, where the die alone meets the Ward
    splash_reacts=0,    # ... 1: a splash reacts as a blow does
    back=1.0,           # the share of it that reaches their back rank
    kw_on=None,         # "front": its own status is laid on their front rank alone
    # when
    later=0,            # it lands as the caster's n-th next turn starts, on the place chosen now
    early=0,            # ... or at once when the body it waits on falls
    lasts=0,            # it comes again as each of the caster's next n turns starts, on the same place, free,
    lasts_x=1.0,        # ... at this share
    shock=0.0,          # it comes again once, next turn, at this share (an aftershock),
    shock_side=0,       # ... 1: with its neighbour, 2: and again for as long as it hits
    perch=0,            # 1: it sits on its target till the caster's next turn, and dives on the next when that falls
    coil=0,             # rolled now, struck later: the die lies open and climbs so many faces as each of his turns starts
    ground=None,        # what it leaves under the rank it struck (GROUNDS), for so many of the caster's turns, how strong
    ground_t=0, ground_x=0.0,
    ground_both=0,      # ... 1: under both ranks
    then=None,          # a second move cast at once on every enemy: {"mult", "stat", "element"}
    leaves=None,        # what stays beside the band: {"what", "turns", "n", "x"} (LEAVES)
    quick=0,            # so many times a fight it may be the turn's quick action
    # a shield it puts on an ally
    burst=0.0,          # as it ends their front rank takes this share of what it soaked
    stead=0,            # 1: its bearer takes no Stagger, no Buffet and no move; 2: no status at all
    brand=None,         # its bearer's blows are of this element, and a hit Staggers
    soak=0.0,           # its bearer is mended by this share of what it soaks
    brave=0,            # 1: its bearer's own rolls are keen
    leftover=0,         # 1: what is left of it as it runs out mends its bearer
    wander=0.0,         # broken, it goes on to the most hurt ally at this share of its first size
    grow=0.0, grow_max=0.0,     # it has no end, and grows by this share of the bearer's health each turn, up to that
    share_to="beside",  # whom share_shield reaches: "beside", "band" (each other hero), "pool" (one shield before them all)
    # a mend
    pip=0.0,            # it is rolled for: this share of Magic a pip of the die
    undo=0,             # 1: it gives back what the last blow took, and stands up one that blow felled
    hold=0.0,           # no blow takes health from the ally for the turns; then what still stands lands at this share
    even=0,             # 1: the band's health is shared out evenly first
    sears=0.0,          # this share of what it mended is dealt to their side, evenly, one roll
    # the band
    stance=None, stance_t=0, stance_x=0.0,      # a word that holds till the caster's n-th next turn (STANCES), how strong
    haven=0,            # 1: and the haven beside it, as long
    shut=None,          # faces of the enemies' dice that do nothing: a number, a list (one a turn), "roll" (the caster's own
                        # die, the best of shut_dice) or "highest" (the highest rolled at him since)
    shut_dice=1, shut_who="self", shut_end="turns",     # ... for "band" or "self"; till its turns are over, or "beaten"
    crash=0.0,          # as it ends their front rank takes this share of his full health
    jeer=0,             # 1: a taunt under which whoever strikes at him alone is Clumsy
    taunts=0,           # so many of his turns every enemy blow at one comes at him, beside what else the move does
    mark=None,          # what a quarry does (MARKS)
    # filled in by the engine (weapon: (THINGS) what the Strike is struck with, by name)
    form=None, rows=(), ev=(), by=None, weapon=None,
)
SPREADS = ("round", "one", "sides")
SPLASHES = ("beside", "rank", "behind", "other", "all", "ill", "aiming")
GROUNDS = ("fire", "ice", "light", "broken")
SWELLS = ("struck", "hits")         # blows the band took since the caster's last turn; hits on the body since it was laid
STANCES = ("haven", "veil", "shared", "undying", "behind_me", "answer", "ablaze", "giant", "away")
LEAVES = ("beast", "wall", "banner", "snare", "watch", "die", "friend")
MARKS = ("low", "pack", "trail", "bounty")
KINDS = ("attack", "heal", "shield", "bulwark", "cover", "bastion", "taunt", "rally", "mark", "revive", "shut", "provoke",
         "watch", "snare")

# A hero's own numbers that only growth reads, by name, and what they are without a card.
OWN = dict(
    BURN_FLAMES=1,      # how many Burns of the hero's one body holds, all on one clock
    BURN_MORE=0,        # so many turns longer a Burn that a row lays (a move's own is changed by "turns@kw:burn")
    HELD_DIE=0,         # her Chill's spell rolls the enemy's next die at once: 1 seen, 2 she may take it, 3 any hero may
    ECHO_MORE=0, ECHO_KW=0, ECHO_LOW=0,     # Afterglow: on one enemy more; with the spell's status; on 1 to this too
    LUCKY=0,            # her first face of a fight is her number: 1 on heroes' dice, 2 enemies' too, 3 the faces beside it
    LUCKY_SPELL=0,      # 1: on her own spell's die the spell comes again in place of the bolt
    OVERDRAW=0,         # a spell paid with health: 1 once a fight, 2 always, 3 and it is keen
    STONE_BLOOD=0,      # health paid so stands round her as a shield of this many times it
    PRISM=0,            # her light answers others' marks: 1 Chill, 2 and Stagger, 3 her Strike too
    WARY=0,             # 1: whoever strikes next at one her Mend mended is Clumsy; 2: failing, dazzled; 3: Circle, Vigil too
    VIGIL_COUNT=1,      # Vigils a round
    DAWN_QUICK=0,       # 1: Daybreak is a quick action
    THROW_POTION=0,     # a potion as a quick action: 1 at an ally, 2 at an enemy too, 3 the first one each fight is free
    FLIP_FREE=0,        # flips more for this fight alone, from its start
    FLIP_FATE=0,        # 1: a low face her flip turns away is an enemy's next roll, a high one the most hurt ally's
    QUICK_SELF=0,       # 1: a shield cast as a quick action covers the caster too, at half
    MARK_COUNT=1, MARK_JUMPS=0, MARK_OPENS=0,   # quarries at once; 1: a fallen one's mark jumps; 1: each fight starts with one
    FOLLOW_COUNT=1, FOLLOW_KILLS=0, FOLLOW_CHAIN=0,     # Follow Shots a round; 1: an ally's kill calls one; 1: hers that kills does
    FOLLOW_CRIT=0,      # 1: a crit of anyone's on her quarry calls one
    NEXT_TIME=0,        # her arrow that hits nobody: 1 its mana back, 2 her next shot is keen, 3 a graze counts as well
    OPENING=0,          # 1: each fight starts with a free Strike of hers
    BOTH_DICE=0,        # the die she does not keep flies too: 1 on Steady, 2 on any two dice, 3 and Steady comes back
    LIGHT_FEET=0,       # her sidestep: 1 she shoots back, 2 nobody aims at her, 3 it may save the one beside her
    PAYBACK_BESIDE=0, PAYBACK_COUNT=1, PAYBACK_REACH=0,     # Payback for a neighbour; times a round; into either rank
    HOT_BLOOD=0,        # an Onrush that fells: 1 comes back, 2 gives a third action, 3 one more for each
    LAST_STRAW=0,       # brought under half health he acts at once: 2 half of what he deals mends him, 3 again under a fifth
    LAST_RUSH=0,        # 1: that turn is an Onrush
    BEATS=0,            # Strike and spell in turn: 1 the Strike swings twice, 2 the spell costs half, 3 the fourth beat crits
    GOLD=0, GOLD_SHARED=0,      # a missed face turns gold: 1 with those beside it, 2 a graze's too, 3 till a camp; 1: the band's
    KEEP_ILL=0,         # 1: a reaction of his does not use up the ill
    CLING=0,            # so many times a fight a blow that would fell him leaves 1
    WALL_DICE=0,        # dice more for a wall he rolls
    TAUNT_RANKS=0,      # 1: while he taunts, blows on a rank come at him alone too
    GOAD_CLUMSY=0,      # 1: a goaded enemy's blow at him is Clumsy
    STONES=0,           # loose stones at a fight's start (three at most at once)
    GUARD_PHALANX=0,    # while he guards, 1 his rank has his Armour, 2 the whole band his Armour and Ward
    STEP_SELF=0,        # 1: Step In covers him as well
    SCARS=0,            # a face that hit him never does again: 1 him, 2 his rank, 3 the band
    # (THINGS) what only a thing gives (rules/things.py)
    SPARKS=0,           # so many sparks gather each turn, those of four turns at most: his Strike throws them all
    LOADED=0,           # 1: his Strike must be loaded again after each shot: any other move does it
    LAST_ACT=0,         # what fells him leaves him so many turns first, once a fight
    SHARE_DRINK=0,      # 1: what he drinks the friend who needs it most has too; 2: all have
    ALL_CRIT=0,         # 1: his hits are crits, and hits on him; 2: his alone
    RUSH=0,             # 1: two actions in round 1, none in round 2; 2: and one in round 2
    CROWN=0,            # 1: the first blow of a fight that would take SIDE_AT of a member's health does nothing
)

# When a row is read. Of a blow of the hero's, on each body its roll reaches: any, lands (a graze or more), hit (a hit or
# a crit), crit, graze, miss, kill. Of a whole move: cast (before its first roll), whole. Of the fight: turn (the hero's
# turn starts), struck (an enemy's hit or crit at the hero), spared (its graze or miss), ally_spared, falls (an enemy falls,
# whatever felled it), combo (the hero's move set off a reaction between seats), react (its reaction fired), power (its class
# power was used), sidestep, stone, guard, bite (a Burn of the hero's bites), sprung (an enemy fell into the hero's pit); (THINGS)
# start (the fight begins, before the enemies show a move), round (each round, their moves shown), spell (a spell the hero used is
# whole), friend_falls (another of the band falls).
BLOW_WHENS = ("any", "lands", "hit", "crit", "graze", "miss", "kill")
MOVE_WHENS = BLOW_WHENS + ("cast", "whole")
WHENS = MOVE_WHENS + ("turn", "struck", "spared", "ally_spared", "falls", "combo", "react", "power", "sidestep", "stone",
                      "guard", "bite", "sprung", "start", "round", "spell", "friend_falls")
WORDS = ("pair", "even", "odd", "gold")     # faces by word beside [lo, hi]
IFS = ("skill", "reach", "tgt_status", "tgt_big", "tgt_told", "tgt_aims", "tgt_full", "alone", "lone_rank",
       "no_back", "splash", "worn", "self_under", "times", "once", "hit_before", "mine", "closed", "missed", "goaded",
       "guards", "taunts", "shield_took", "scar", "rider", "nth", "same", "felled")
ONCE = ("cast", "turn", "round", "fight")
STATUSES = ("burn", "chill", "buffet", "stagger", "dazzle", "clumsy")
ELEMENTS = ("fire", "ice", "earth", "storm", "light", "void")
WHO = ("beside", "next", "rank", "nearrank", "behind", "otherrank", "others", "another", "all", "all_hit", "burning", "self", "hurt",
       "hurt_other", "neighbour", "band", "allies", "ally", "layer", "threatened", "front", "next_ally")
VERBS = {}                          # name -> (the function, the arguments it takes)
LINE, STEP_LINE = 60, 44            # the longest a form's line and a card's step may be, for a phone


def verb(name, *args):
    def put(fn):
        VERBS[name] = (fn, set(args))
        return fn
    return put


def bind(m):
    """rules_d20 calls this at the end of its import."""
    global M, D, K, SK
    M, D, K, SK = m, m.D, m.K, m.SK
    for sides in (4, 6, 8, 10):                 # the odds of a die added to a roll (chances): code + 100 x its sides
        for code in range(-1, 5):
            M._D4[code + 100 * sides] = tuple(x + y for x in M._D4[code] for y in range(1, sides + 1))
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def load(data):
    """Takes a growth file: refuses it whole, naming every word it does not know."""
    err = errors(data)
    if err:
        raise ValueError("rules/content/growth.json names what the model does not know: " + "; ".join(err[:40]))
    for table, rows in ((FORMS, data["forms"]), (CARDS, data["cards"] + data["knots"]), (TROPHIES, data.get("trophies", ()))):
        table.clear()
        table.update((x["id"], x) for x in rows)
    DATA.clear()
    DATA.update(data)
    BASE.clear()
    BASE.update((x["spell"], x) for x in data.get("base", ()))
    OF_SPELL.clear()
    for x in data["forms"]:
        OF_SPELL.setdefault(x["base"], []).append(x["id"])
    OF_CLASS.clear()
    for x in data["cards"] + data["knots"]:
        OF_CLASS.setdefault(x["cls"], []).append(x["id"])
    forget()


def spells_of(cls):
    """Every spell a class may learn, and its Signature."""
    t = M.RANGER_T if cls == "Ranger" else M.HEROES[cls]
    return [n for lv, n in t["kit"] if n != "Strike"] + [M.SIG_OF.get(cls) or t["sig"]]


_ONE_OF = dict(spread=SPREADS, splash_to=SPLASHES, ground=GROUNDS, stance=STANCES, mark=MARKS, kind=KINDS, element=ELEMENTS,
               area=("front", "back", "rank", "line", "both"), reach=("arrow", "thrown"), kw=STATUSES + ("borrowed",),
               target=("one", "all", "ally", "allies", "self", "enemy"), read=("halves", "count"), brand=ELEMENTS,
               share_to=("beside", "band", "pool"), shut_who=("band", "self"), shut_end=("turns", "beaten"),
               against=("die",), kw_on=("front",))


def errors(data):
    """Everything in a growth file the model cannot play: an unknown field, moment, condition, verb, argument, selector,
    status, spell, class, card or number; a value by step without one entry a step; a line too long for a phone."""
    err = []
    skills = set(SK)
    form_ids = {x.get("id") for x in data["forms"]}

    def fields_ok(at, fields):
        for k, v in fields.items():
            if k in ("form", "rows", "ev", "by", "weapon") or (k not in FIELDS and k not in M.SK["Strike"]):
                err.append("%s: field %r" % (at, k))
            elif k in _ONE_OF and v is not None and v not in _ONE_OF[k] and not (k == "element" and v == "borrowed"):
                err.append("%s: %s %r" % (at, k, v))
            elif k == "swell" and v is not None and (v.get("by") not in SWELLS or set(v) != {"by", "x", "max"}):
                err.append("%s: swell %r" % (at, v))
            elif k == "leaves" and v is not None and (v.get("what") not in LEAVES or set(v) - {"what", "turns", "n", "x"}):
                err.append("%s: leaves %r" % (at, v))

    def verbs_ok(at, do, cap):
        for d in do:
            v = d.get("verb")
            if v not in VERBS:
                err.append("%s: verb %r" % (at, v))
                continue
            for a in set(d) - {"verb", "who", "big", "alone"} - VERBS[v][1]:
                err.append("%s: %s takes no %r" % (at, v, a))
            if d.get("who") is not None and d["who"] not in WHO:
                err.append("%s: who %r" % (at, d["who"]))
            for a in ("x", "turns", "n", "max"):
                if isinstance(d.get(a), list) and len(d[a]) != cap:
                    err.append("%s: %s's %s needs one value a step" % (at, v, a))
            for s in M._listed(d.get("s", ())):
                if s not in STATUSES and s not in ("all", "one", "other"):
                    err.append("%s: status %r" % (at, s))
            for alt in ("big", "alone"):
                verbs_ok("%s %s" % (at, alt), d.get(alt, ()), cap)

    def rows_ok(at, rows, cap):
        for i, r in enumerate(rows):
            a = "%s row %d" % (at, i)
            if set(r) - {"when", "faces", "if", "do", "from", "to"}:
                err.append("%s: %r" % (a, sorted(set(r) - {"when", "faces", "if", "do", "from", "to"})))
            if r.get("when") not in WHENS:
                err.append("%s: when %r" % (a, r.get("when")))
            fc = r.get("faces", [1, 20])
            if fc not in WORDS and not (len(fc) == 2 and 1 <= fc[0] <= fc[1] <= 20):
                err.append("%s: faces %r" % (a, fc))
            for k, v in r.get("if", {}).items():
                if (k not in IFS or (k == "skill" and any(x not in skills for x in v)) or (k == "once" and v not in ONCE)
                        or (k == "tgt_status" and v != "any" and any(x not in STATUSES for x in M._listed(v)))):
                    err.append("%s: if %s %r" % (a, k, v))
            verbs_ok(a, r.get("do", []), cap)

    def mods_ok(at, mods, cap):
        for m in mods:
            key = m.get("key", "")
            field, has, sel = key.partition("@")
            kind, _, val = sel.partition(":")
            good = (key in M.PARAM_KEYS or key in M.STAT_KEYS or key in OWN) if not has else (
                (field in FIELDS or field in M.SK["Strike"]) and (sel in skills or (kind in ("kw", "ground") and val in STATUSES + GROUNDS)))
            if not good:
                err.append("%s: key %r" % (at, key))
            ops = [o for o in ("add", "mul", "set") if o in m]
            if len(ops) != 1 or set(m) - {"key", ops[0]} or not isinstance(m[ops[0]], list) or len(m[ops[0]]) != cap:
                err.append("%s: %r needs one of add, mul, set with one value a step" % (at, key))
    seen = set()

    def named(x):
        if not isinstance(x.get("id"), str) or x["id"] in seen or x["id"] in skills:
            err.append("%r: an id of its own" % x.get("id"))
        seen.add(x.get("id"))
        if x.get("cls") not in M.CLASSES:
            err.append("%s: class %r" % (x.get("id"), x.get("cls")))
    for x in data.get("base", ()):
        if x.get("spell") not in skills:
            err.append("base: spell %r" % x.get("spell"))
        fields_ok("base %s" % x.get("spell"), x.get("fields", {}))
        rows_ok("base %s" % x.get("spell"), x.get("rows", []), 1)
    for x in data["forms"]:
        named(x)
        if x.get("cls") in M.CLASSES and x.get("base") not in spells_of(x["cls"]):
            err.append("%s: base %r" % (x["id"], x.get("base")))
        if not x.get("line") or len(x["line"]) > LINE:
            err.append("%s: a line of %d letters, %d at most" % (x["id"], len(x.get("line") or ""), LINE))
        fields_ok(x["id"], x.get("fields", {}))
        rows_ok(x["id"], x.get("rows", []), 1)
    names = {x.get("id") for x in data["cards"]}
    for x in data["cards"] + data["knots"]:
        named(x)
        cap = 1 if "needs" in x else x.get("cap", 3)
        if len(x.get("steps", ())) != cap or any(not s or len(s) > STEP_LINE for s in x["steps"]):
            err.append("%s: %d steps of %d letters at most: %r" % (x["id"], cap, STEP_LINE, [len(s) for s in x.get("steps", ())]))
        err.extend("%s: needs %r" % (x["id"], n) for n in x.get("needs", ()) if n not in names)
        err.extend("%s: on %r" % (x["id"], n) for n in x.get("on", ()) if n not in skills)
        if set(x.get("of", {})) - {"react", "power", "lays"}:
            err.append("%s: of %r" % (x["id"], x["of"]))
        mods_ok(x["id"], x.get("mods", ()), cap)
        rows_ok(x["id"], x.get("rows", []), cap)
        for fid, alt in x.get("as", {}).items():
            if fid not in form_ids or set(alt) - {"mods", "rows"}:
                err.append("%s: as %r" % (x["id"], fid))
            mods_ok("%s as %s" % (x["id"], fid), alt.get("mods", ()), cap)
            rows_ok("%s as %s" % (x["id"], fid), alt.get("rows", []), cap)
    for x in data.get("trophies", ()):
        if x.get("id") not in M.ENEMIES:
            err.append("trophy %r" % x.get("id"))
        mods_ok("trophy %s" % x.get("id"), x.get("mods", ()), 1)
        rows_ok("trophy %s" % x.get("id"), x.get("rows", []), 1)
    for x in data.get("things", ()):            # (THINGS) rules/things.py asks for its own: they are said in the same words, of so many steps
        mods_ok("thing %s" % x.get("id"), x.get("mods", ()), x["steps"])
        rows_ok("thing %s" % x.get("id"), x.get("rows", []), x["steps"])
        verbs_ok("thing %s" % x.get("id"), x.get("do", ()), 1)
    for cls, t in data.get("plain", {}).items():
        if cls not in M.CLASSES or set(t) - {"health", "power", "magic", "mana"} or any(
                len(v) != 2 or any(not isinstance(n, int) or n < 1 for n in v) for v in t.values()):
            err.append("plain: %s %r" % (cls, t))
    return err


# ---- 2. a hero's growth turned into the moves it fights with

class Row:
    """One row as a hero holds it: its card's or form's name, its moment, its faces, its conditions, what it does, with
    every value at the step held."""
    __slots__ = ("src", "key", "when", "faces", "cond", "do")

    def __init__(self, src, key, when, faces, cond, do):
        self.src, self.key, self.when, self.faces, self.cond, self.do = src, key, when, faces, cond, do


def at_step(d, step):
    """A verb with its values by step (a list for x, turns, n, max) read at this one."""
    out = {}
    for k, v in d.items():
        if k in ("x", "turns", "n", "max") and isinstance(v, list):
            v = v[step - 1]
        elif k in ("big", "alone"):
            v = [at_step(b, step) for b in v]
        out[k] = v
    return out


def rows_at(src, rows, step):
    """The rows a card or a form gives at this step ("from" and "to" say on which it has a row), in the file's order."""
    return [Row(src, (src, i), r["when"], r["faces"] if isinstance(r.get("faces"), str) else tuple(r.get("faces", (1, 20))),
                r.get("if", {}), [at_step(d, step) for d in r["do"]])
            for i, r in enumerate(rows) if r.get("from", 1) <= step <= r.get("to", 99)]


def picks(sel, s):
    """Does a change's selector (what stands behind the @) pick this move, as its form left it?"""
    kind, _, val = sel.partition(":")
    return sel == s["name"] or (bool(val) and s.get(kind) == val)


def folded(base, ops):
    """A value with its changes: the last set, else the base and the adds, times each mul. A list grows by an add."""
    sets = [x for op, x in ops if op == "set"]
    out = sets[-1] if sets else base
    if not sets:
        for op, x in ops:
            if op == "add":
                out = tuple(out) + tuple(x) if isinstance(out, (list, tuple)) else out + x
        for op, x in ops:
            if op == "mul":
                out = out * x
    return out


def changes(mods, step):
    """A card's changes at this step: (its key, add, mul or set, the value); a null leaves the step untouched."""
    for m in mods:
        op = next(o for o in ("add", "mul", "set") if o in m)
        if m[op][step - 1] is not None:
            yield m["key"], op, m[op][step - 1]


_MOVES = {}                         # moves already made: (spell, form, cards, class) -> the move


def forget():
    """The moves made so far are made again (a number of a spell, or the content, changed)."""
    _MOVES.clear()
    _FULL.clear()


def move(name, forms, cards, who):
    """The spell as this hero casts it: today's spell, what growth changes of the plain one (base), its form's fields, then
    the changes of the hero's cards in the order taken (a card may say something else for a form: "as"); and the rows a
    roll of it reads: the cards', in the order taken, then the form's (or the plain spell's)."""
    key = (name, forms.get(name), tuple(cards.items()), who)
    s = _MOVES.get(key)
    if s is not None:
        return s
    s = dict(FIELDS)
    s.update(SK[name])
    b, fid = BASE.get(name, {}), forms.get(name)
    s.update(b.get("fields", {}))
    s["by"] = dict.fromkeys(b.get("fields", {}), name)          # which card or form set a field, for the log and the stage
    own_ = rows_at(name, b.get("rows", ()), 1)
    if fid:
        s.update(FORMS[fid].get("fields", {}))
        s["form"] = fid
        s["by"].update(dict.fromkeys(FORMS[fid].get("fields", {}), fid))
        own_ = rows_at(fid, FORMS[fid].get("rows", ()), 1)      # a form's rows stand in place of the plain spell's
    ops, rows = {}, []
    for cid, step in cards.items():
        alt = CARDS[cid].get("as", {}).get(fid, {})
        for k, op, x in changes(alt.get("mods", CARDS[cid].get("mods", ())), step):
            field, at, sel = k.partition("@")
            if at and picks(sel, s):
                ops.setdefault(field, []).append((op, x))
                s["by"][field] = cid
        rows += rows_at(cid, alt.get("rows", CARDS[cid].get("rows", ())), step)
    for field, lst in ops.items():
        s[field] = folded(s[field], lst)
    s["rows"] = [r for r in rows + own_ if r.when in MOVE_WHENS and could(r, s, who)]
    s["ev"] = [r for r in own_ if r.when not in MOVE_WHENS]
    _MOVES[key] = s
    return s


def reach_word(who, s):
    """The word a row's "reach" reads: "spell", "arrow" or "blade" (a thrown blade is a blade)."""
    if s["stat"] == "magic" or (s["name"] == "Strike" and who in ("Mage", "Healer")):
        return "spell"
    return "arrow" if s["reach"] == "arrow" or (s["name"] == "Strike" and M.STRIKE_REACH.get(who)) else "blade"


def could(r, s, who):
    """The conditions of a row that a move settles for good."""
    c = r.cond
    return ("skill" not in c or s["name"] in c["skill"]) and ("reach" not in c or reach_word(who, s) == c["reach"])


def learns(name, style, first=None):
    """The spells a class learns, each with its level. first: (BASE) the one its player has it begin with; what it takes the place of
    comes when that one would have."""
    kit = M.template(name, style)["kit"]
    if first is None:
        return kit
    was, at = next(n for lv, n in kit if lv == 1 and n != "Strike"), next(lv for lv, n in kit if n == first)
    return [(1 if n == first else at if n == was else lv, n) for lv, n in kit]


def carried(name, level, style, forms, first=None):
    """The spells a hero carries at a level with GROWTH, its Strike first: learned a level at a time; past CARRY one goes,
    the first of LET_GO's order that has no form, the new one too. No spell takes another's place by itself (the Mage's
    Explosion stands beside her Fireball)."""
    out = []
    for lv in range(1, level + 1):
        for at, n in learns(name, style, first):
            if at != lv or n in out:
                continue
            if len(out) < 1 + D["CARRY"]:
                out.append(n)
                continue
            five = [x for x in out if x != "Strike"] + [n]
            let = next((x for x in LET_GO[name] if x in five and x not in forms), n)
            if let != n:
                out[out.index(let)] = n
    return out


# What the simulated player lets go as a fifth spell comes, first to last (an evolved one never goes)
LET_GO = {"Tank": ("Taunt", "Slam", "Hold the Line", "Bulwark", "Shield Bash"),
          "Warrior": ("Rally", "Sunder", "Shatter", "Cleave", "Heavy Blow"),
          "Mage": ("Explosion", "Earth Armor", "Frost Bolt", "Lava Wave", "Black Hole", "Fireball"),
          "Healer": ("Circle", "Sanctuary", "Ward", "Smite", "Mend"),
          "Ranger": ("Quarry", "Pinning Shot", "Arrow Rain", "Piercing Shot", "Aimed Shot")}


def regrow(u):
    """A hero's moves, Signature, numbers and event rows, made from its forms, its cards, its trophy and its things (u.grown)."""
    g = u.grown
    forms, cards = g["forms"], g["cards"]
    u.kit = [move(n, forms, cards, u.name) for n in carried(u.name, u.level, u.style, forms, g.get("first"))]
    u.sig = move(u.sig["name"], forms, cards, u.name)
    u.mods, u.ev = list(u.price), {}
    given = [(cid, step, CARDS[cid]) for cid, step in cards.items()]
    trophy = TROPHIES.get(g.get("trophy"))
    worn = ([trophy] if trophy else []) + list(g.get("band") or ())        # (BASE) and the meal everyone has eaten
    given += [(x["name"], 1, x) for x in worn]
    mine = T.worn(g) if D["THINGS"] else ()             # (THINGS) its charm, the band's relics, its weapon last
    given += [(x["id"], step, x) for x, step in mine]
    nums, u.own_by = {}, {}
    for src, step, x in given:
        for k, op, v in changes(x.get("mods", ()), step):
            if "@" not in k:
                u.own_by[k] = src
            if k in OWN:
                nums.setdefault(k, []).append((op, v))
            elif "@" not in k:
                u.mods.append({"key": k, op: v})
        for r in rows_at(src, x.get("rows", ()), step):
            if r.when not in MOVE_WHENS:
                u.ev.setdefault(r.when, []).append(r)
    u.own = {k: folded(OWN[k], ops) for k, ops in nums.items()}
    for x in worn:                          # a trophy's rows of blows are read by every move of his, its changes made last
        extra = [r for r in rows_at(x["name"], x.get("rows", ()), 1) if r.when in MOVE_WHENS]
        for i, s in enumerate(u.kit):
            s = dict(s, rows=s["rows"] + [r for r in extra if could(r, s, u.name)])
            for k, op, v in changes(x.get("mods", ()), 1):
                field, at, sel = k.partition("@")
                if at and picks(sel, s):
                    s[field] = folded(s[field], [(op, v)])
            u.kit[i] = s
    u.bare = u.kit[0]
    if mine:
        T.dress(u, mine)
    for s in u.kit + [u.sig]:
        for r in s["ev"]:
            u.ev.setdefault(r.when, []).append(r)


def own(u, key):
    """One of a hero's numbers that only growth reads."""
    return u.own.get(key, OWN[key]) if u.own else OWN[key]


def card_of(u, key):
    """Which card gave a hero one of its numbers: whose name the log line and the stage's cue carry."""
    return u.own_by.get(key, key)


def strike_of(u, free=False):
    """The free action as this unit does it: a hero's own Strike, changed by its cards; anyone else's plain one. free: as it is struck
    when a card calls it: (THINGS) a weapon that lands late, or must be loaded, does then what a plain one does."""
    return (u.bare if free else u.kit[0]) if u.hero and u.grown is not None else full(SK["Strike"])


# ---- 3. the fight in hand

class Field:
    """The fight in hand: both sides, the dice, the log and the tallies. u.f of every unit in it."""

    def __init__(self, party, foes, state=None):
        self.party, self.foes = party, foes
        self.state = state if state is not None else {"potions": 0}
        self.rng = self.log = self.res = None
        self.todo = []              # what waits until the move in hand is whole, first in first out (whole)
        self.lent = []              # the last element each hero's moves carried in this fight: (element, the hero), newest first
        self.gone = []              # the enemies that fell, in order
        self.wary = {}              # who was wary of the roll in hand, and who warned them
        self.nailed = 0             # how many have been nailed to the end of the order
        self.crowned = False        # (THINGS) the fight's first big blow has come to nothing

    def say(self, line):
        self.log and self.log(line)

    def tell(self, u, src, what):
        """A card's or a form's own line: whose, which, what happened."""
        self.log and self.log("    %s's %s: %s" % (u.name, src, what))

    def count(self, what, n=1):
        g = self.res.setdefault("g", {})
        g[what] = g.get(what, 0) + n


def in_hand(att, targets, skl, free, cast):
    """A member's roll that comes without growth's words (an ally's move, a Payback of today's, the checks): its move with
    every field growth reads, and a use of it. An enemy's passes as it is."""
    if att.side != 0 or cast is not None:
        return skl, cast
    c = Cast(att, full(skl), free)
    c.mains = {id(t) for t in targets}
    c.landed_on = list(targets)
    c.paid = 0.0 if free else float(M.cost_of(att, skl))
    return c.s, c


_FULL = {}


def full(s):
    """Any move with every field growth reads (rules_d20's own spells have only its)."""
    if "by" in s:
        return s
    got = _FULL.get(s["name"])
    if got is None or got[0] is not s:
        got = _FULL[s["name"]] = (s, dict(FIELDS, by={}, rows=[], ev=[], **s))
    return got[1]


def field(u, rng, log, res):
    """u's fight, made on the spot for a blow struck outside one (the checks)."""
    f = u.f
    if f is None:
        party, foes = (u.team, u.opp) if u.side == 0 else (u.opp, u.team)
        f = Field(party, foes)
        for x in party + foes:
            x.f = f
    f.rng, f.log, f.res = rng, log, res
    return f


def whole(f):
    """The move in hand is whole: what waited for that happens now, in the order it was asked for; what that asks for in its
    turn comes after."""
    while f.todo:
        f.todo.pop(0)()


class Cast:
    """One use of a move, whole: every roll it throws."""

    def __init__(self, u, s, free=False):
        self.u, self.s, self.free = u, s, free
        self.shares, self.mains = {}, set()     # of the roll in hand: each body's share, and which are no splash
        self.hit = []               # bodies the roll in hand landed on
        self.landed, self.struck = [], []       # bodies the cast landed on, and those it hit or crit
        self.hits = self.grazes = self.kills = self.rolls = 0
        self.glowed = self.fed = self.drawn = False     # Afterglow, the weakness's mana, Kill Draw: once a cast each
        self.pips = 0               # taken off told blows by this cast (two at the most)
        self.fired = set()          # rows with "once": "cast"
        self.again, self.strikers = [], []      # casts more and free Strikes its rows asked for
        self.place = None
        self.die = None             # the face the next roll is given: nothing is drawn for it
        self.pairs = ()             # faces that two of its dice show
        self.forced = None          # every reading is this (a contest won)
        self.first, self.last, self.other = None, 0, None       # the first roll's die as it lay, the last's, and the one that did not keep
        self.waited = 0             # hits its body took while it waited (swell "hits")
        self.unlit = set()          # bodies its own status is not laid on
        self.paid = 0.0             # the mana it cost; what comes again by itself, or is called by a card, cost none
        self.touched = []           # bodies a roll of it has been read on, and
        self.paid_for = []          # those that have paid its striker once (a lantern, a quarry)
        self.landed_on = []         # the bodies the last roll was aimed at


class Blow:
    """One reading of a roll on one body, as the rows and the verbs read it; for a moment of the fight, what it is about."""
    __slots__ = ("u", "tgt", "skl", "deg", "kept", "dmg", "before", "main", "share", "cast", "kill", "fired", "took",
                 "ally", "rider", "shut", "full", "lost", "by")

    def __init__(self, u, tgt, skl=None, deg=HIT, kept=20, dmg=0, cast=None, main=True, share=1.0, ally=None, before=None):
        self.u, self.tgt, self.skl, self.deg, self.kept, self.dmg, self.cast = u, tgt, skl, deg, kept, dmg, cast
        self.ally = ally            # the member of the band it is about (who was struck, whose ill it used)
        self.before = before if before is not None else ills(tgt) if tgt is not None else set()     # what the body wore before
        self.main, self.share, self.kill, self.fired = main, share, False, set()
        self.took = 0.0             # what a shield took of it
        self.lost = 0               # the health it cost
        self.rider = False          # the die alone met the body's Ward (a crit always; a weakness always)
        self.shut = None            # the wall, or "scar", that shut its face
        self.full = None            # the body was at full health
        self.by = None              # a fall's: who felled it


class Thing:
    """What a unit has laid and what still has turns to run: a delayed or lasting cast, ground, a stance, shut faces, a
    beast, a wall, a banner, a snare, a watch, a die, a mark that waits on a body. It counts down as its owner's turn starts
    and ends when its owner falls."""

    def __init__(self, kind, by, turns, src, **x):
        self.kind, self.by, self.turns, self.src = kind, by, turns, src
        self.rank = self.body = self.other = self.s = self.name = self.place = self.who = None
        self.n, self.x, self.amt, self.paid, self.used = 0, 0.0, 0.0, 0.0, set()
        self.__dict__.update(x)


def lay(u, th, f):
    u.things.append(th)
    f.count("laid:" + th.src)
    return th


def ends(th):
    if th in th.by.things:
        th.by.things.remove(th)


def things(team, kind, name=None):
    """What this side's living members have laid of a kind, in seat order, each one's in the order laid."""
    return [th for u in team if u.things and u.hp > 0 for th in u.things if th.kind == kind and (name is None or th.name == name)]


def stance(team, name):
    """The first stance of this name that holds for this side, or None."""
    for u in team:
        if u.things and u.hp > 0:
            for th in u.things:
                if th.kind == "stance" and th.name == name:
                    return th
    return None


def wear(t, name, turns, by, src, **x):
    """A mark on a body: how many of its own turns it lasts (99: until it is used), who laid it, what it carries."""
    t.worn[name] = dict(x, turns=turns, by=by, src=src)


def ills(t):
    """The ills a body has, by name: the five statuses, Clumsy, and what only growth lays: barbs, a cracked die."""
    out = {k for k, on in (("burn", t.burn_t > 0), ("chill", t.chill > 0), ("buffet", t.buffet > 0), ("stagger", t.stag),
                           ("dazzle", t.dazzle > 0)) if on}
    return out | {k for k in ("clumsy", "barb", "cracked") if k in t.worn} if t.worn else out


# ---- 4. where bodies stand

def standing(u):
    return u.at or u.rank


def row(u):
    """The rank a body belongs to, for what is laid under it or named after it: (FOES) one loose among the band or under the
    ground has its own still."""
    return u.rank if u.at in ("among", "under") else standing(u)


def above(u):
    """The living bodies of the other side that something of u's can land on: (FOES) nobody under the ground while another stands."""
    live = [e for e in u.opp if e.hp > 0]
    if D["THINGS"] and T.fog(u):            # (THINGS) nor anybody behind a front in the fog
        live = [e for e in live if M.in_front(e)]
    return [e for e in live if M.F.stands(e)] if D["FOES"] and u.side == 0 else live


def front_holds(u):
    """Does another living body of u's side stand in the front rank?"""
    return any(x is not u and x.hp > 0 and (x.at or x.rank) == "front" for x in u.team)


def walks(e):
    """A body moved out of its own rank spends its next action walking back, while another of its side stands in front (with
    nobody else there, back and front are one, and it fights from where it is). One that only holds a thrown body's place
    does not: it steps back for free when that one is home."""
    return e.at is not None and e.at not in ("among", "under") and "stands in" not in e.worn and front_holds(e)     # (FOES) those two: by its own will


RANK_WORD = {"back": "is thrown into the back rank", "front": "is dragged into the front rank"}


def may_move(t):
    return t.hp > 0 and not t.big and "braced" not in t.worn and t.at != "under" and not t.t.get("rooted")     # (FOES) the last two


def put(u, t, rank, f, src):
    """Moves a body into a rank: not a big one, not one that has just walked back (braced). The move it showed waits for its
    walk back. True if it moved."""
    if not may_move(t) or standing(t) == rank:
        return False
    t.at = None if rank == t.rank else rank
    f.count("moved")
    f.tell(u, src, "%s %s" % (t.name, RANK_WORD[rank]))
    return True


def home(t, f):
    """A body stands in its own rank again (or has fallen): whoever held its place steps back too."""
    t.at = None
    for x in t.team:
        if x.worn.get("stands in", {}).get("for_") is t:
            x.worn.pop("stands in")
            x.at = None
            f.say("    %s steps back to the %s rank" % (x.name, x.rank))


def ring(t, pool):
    """The bodies in the order a move goes round them, from its target: the target's rank by seat from the target on and
    round, then the other rank by seat."""
    here = sorted((x for x in pool if standing(x) == standing(t)), key=lambda x: (x.slot < t.slot, x.slot))
    return here + sorted((x for x in pool if standing(x) != standing(t)), key=lambda x: x.slot)


# ---- 5. damage without a roll, shields, statuses, falls

TRAITS = ("burst", "stead", "brand", "soak", "brave", "leftover", "wander", "grow", "grow_max")


def bite(u):
    """One bite of a Burn of u's."""
    return max(1, int(K["BURN_MULT"] * u.magic * u.out + 0.5))


def die(rng, sides):
    return 1 + int(rng.unit() * sides)


def lower(t, n, by, f):
    """n damage reaches t: its shield soaks first, then its health falls (rules_d20's deal); then what catches a fall: a
    stance in which nobody can fall, or a clinging hero's own (CLING); then a shield that mends by what it soaked, and a
    shield that is spent ends. What the shield took."""
    had, ag = t.shield, t.aegis
    M.deal(t, n, by)
    took = had - t.shield
    if t.hp == 0 and t.side == 0:
        th = stance(t.team, "undying")
        if th is not None:
            t.hp, t.killer = 1, None
            f.count("caught")
            f.tell(th.by, th.src, "%s cannot fall (1 left)" % t.name)
        elif t.hero and t.gn.get("clung", 0) < own(t, "CLING"):
            t.hp, t.killer = 1, None
            t.gn["clung"] = t.gn.get("clung", 0) + 1
            f.count("caught")
            f.say("    %s clings on (1 left)" % t.name)
        elif D["THINGS"] and T.catches(t, f):
            pass                            # (THINGS) one more turn first
    if ag is not None and took > 0:
        ag["took"] += took
        if ag["soak"] and t.hp > 0:
            was = t.hp
            M.mend(ag["by"], t, int(took * ag["soak"] + 0.5))
            f.count("soaked", t.hp - was)
            f.tell(ag["by"], ag["src"], "%s mended by what it stopped (%d)" % (t.name, t.hp))
        if t.shield <= 0.0:
            shield_ends(t, True, 0.0, f)
    return took


def harm(u, t, amt, f, src, word="takes %d", b=None):
    """Damage with no roll of its own (never under 1): off a shield first, then the health. It puts a Zombie down for good:
    only a roll leaves one standing. b: the blow it came with, for a fall's own rows."""
    if t.hp <= 0 or amt <= 0:
        return 0
    n = max(1, int(amt + 0.5))
    lower(t, n, u, f)
    f.count("harm:" + src, n)
    f.tell(u, src, ("%s " + word + " (%d left)") % (t.name, n, t.hp))
    fallen(t, u, f, b)
    return n


def natured(t, amt, el):
    """Damage with no roll but an element: less on a body that resists it, more on one that is weak to it."""
    if D["ELEMENTS"]:
        amt *= (D["RESIST_DMG"] if el in t.resist else 1.0) * (D["WEAK_DMG"] if el in t.weak else 1.0)
    return amt


BURN_LEFT = 4                       # so many bites at the most are left of a Burn that is spent at once (one may have no end)


def burn_left(t):
    return min(BURN_LEFT, t.burn_t)


def burns(u, t, n, f, src, b=None):
    """Burn that lands now: off the health, past a shield, as a Burn's own bite is; it frees one that cowers."""
    t.hp, t.cower = max(0, t.hp - n), 0
    if t.hp == 0:
        t.killer = u
    f.count("harm:" + src, n)
    f.tell(u, src, "%s burns for %d now (%d left)" % (t.name, n, t.hp))
    fallen(t, u, f, b)


def fallen(t, by, f, b=None):
    """A body that stands no more is told of once, whatever felled it. An enemy's, in this order: whoever held its place
    steps back; what waited on it goes off or dives on (when the move in hand is whole); its quarry's mark pays and jumps; the
    rows of falls, hero by hero in seat order; the Follow Shots an ally's kill calls. A member's: what it laid ends."""
    if t.hp > 0 or t.gn.get("fell"):
        return
    t.gn["fell"] = True
    had = ills(t) | ({"burn"} if t.gn.get("burn0") or ground_under(t, "fire") else set())
    if t.side == 0:
        for th in list(t.things):
            ends(th)
        if t.at == "away":
            t.at = None
        if D["THINGS"]:
            T.friend_falls(t, by, f)
        return
    f.gone.append(t)
    lit = ground_under(t, "fire")
    t.gn["lit by"] = lit.by if lit is not None else None
    home(t, f)
    for h in t.opp:
        for th in list(h.things):
            if th.body is t and h.hp > 0:
                if th.kind == "perch":
                    ends(th)
                    f.todo.append(lambda h=h, th=th: dive(h, th.s, t, f, th.src))
                elif th.kind == "cast" and th.s["early"]:
                    ends(th)
                    f.todo.append(lambda h=h, th=th: lands(h, th, f))
    mark_falls(t, by, f)
    for h in t.opp:
        if h.hp > 0 and h.ev:
            x = Blow(h, t, before=had)
            x.by = by
            event(h, "falls", x, f)
    follow_kill(t, by, f)


def up(p):
    """An ally stands again: its fall is over."""
    p.gn.pop("fell", None)


def shield(u, t, amt, turns, f, src, s=None):
    """A shield on an ally: the larger holds and the longer time; its traits are the newer one's. s: the move that gives it."""
    t.shield, t.shield_t = max(t.shield, amt), max(t.shield_t, 99 if s is not None and s["grow"] else turns)
    if s is not None:
        t.aegis = dict({k: s[k] for k in TRAITS}, by=u, src=src, took=0.0, full=t.shield, turns=turns) if any(
            s[k] for k in TRAITS) else None


def aegis(t, trait):
    """A trait of the shield a member bears now, or nothing."""
    return t.aegis[trait] if t.aegis is not None and t.shield > 0 else 0


def shield_ends(t, broken, left, f):
    """A shield with traits ends, broken or out of turns. It bursts over their front rank for its share of what it took; run
    out, what was left of it mends its bearer; broken, it goes on to the most hurt other ally at its share of what it was, for
    as long as it was given, and goes on no further."""
    ag, t.aegis = t.aegis, None
    if ag is None:
        return
    t.shield, t.shield_t = 0.0, 0
    u, src = ag["by"], ag["src"]
    if ag["burst"] and ag["took"] > 0:
        f.count("burst")
        f.tell(u, src, "%s's shield %s their front rank" % (t.name, "breaks over" if broken else "falls on"))
        for e in M.front(u.opp):
            harm(u, e, ag["took"] * ag["burst"], f, src)
    if ag["leftover"] and not broken and left >= 1.0 and t.hp > 0:
        M.mend(u, t, int(left + 0.5))
        f.count("leftover")
        f.tell(u, src, "what is left mends %s (%d)" % (t.name, t.hp))
    if ag["wander"] and broken:
        p = M.most_hurt([x for x in t.team if x is not t])
        amt = ag["full"] * ag["wander"]
        if p is not None and amt >= 1.0:
            p.shield, p.shield_t = max(p.shield, amt), max(p.shield_t, ag["turns"])
            p.aegis = dict(ag, took=0.0, full=p.shield, wander=0.0)
            f.count("wander")
            f.tell(u, src, "half of it jumps to %s" % p.name)


def give(u, t, s, turns, f, src):
    """A status of u's on a body, told as the card's or form's own line. A Stagger waits for one that is steady. A Burn
    counts its flames (burned)."""
    if t.hp <= 0:
        return
    if s == "clumsy":
        clumsy(u, t, f, src)
        return
    if s == "stagger":
        if t.steady > 0:
            return
        t.stag, t.stag_by = True, u.slot
    elif s == "dazzle":
        t.dazzle, t.dazzle_by = max(t.dazzle, turns), u.slot
    else:
        was = t.burn_t > 0
        M.lay(u, t, s, turns + (own(u, "BURN_MORE") if s == "burn" else 0))
    f.tell(u, src, "%s: %s" % (t.name, s))
    if s != "dazzle":
        laid(u, t, s, s == "burn" and was, f)


def laid(u, t, s, lit, f):
    """A status of u's has landed on an enemy: a Burn counts its flames (lit: it burned before), a Chill holds a die over it
    (HELD_DIE), a Stagger does what it does there. (A move's own Dazzle, which only a borrowed light has, is laid here.)"""
    if s == "dazzle":
        t.dazzle, t.dazzle_by = max(t.dazzle, 2), u.slot
    elif s == "burn":
        burned(u, t, lit, f)
    elif s == "chill":
        if u.hero and own(u, "HELD_DIE"):
            hold(u, t, f, card_of(u, "HELD_DIE"))
    elif s == "stagger":
        staggered(t, u, f)


def hold(u, t, f, src):
    """The enemy's next d20 is rolled now and hangs over it: its next roll is that die, one die, no second (rules_d20's fate)."""
    if t.hp > 0 and t.fate is None and t.side == 1:
        t.fate = M.d20(f.rng)
        t.gn["held"] = src
        f.count("die held")
        f.tell(u, src, "%s's next die is a %d" % (t.name, t.fate))


def its_die(t, f):
    """An enemy's d20 outside an attack: the die that is held over it, else a new one."""
    if t.fate is not None:
        n, t.fate = t.fate, None
        return n
    return M.d20(f.rng)


def burned(u, t, was, f):
    """A Burn of u's has been laid on a body: with BURN_FLAMES a burning one gets a flame more, each a full bite, all on one
    clock, so many at the most."""
    by = u.cast.s.get("lender") if u.cast is not None else None        # borrowed fire burns as its lender's would
    if by is not None:
        t.burn_d = max(t.burn_d, K["BURN_MULT"] * by.magic * by.out)
    most = own(u, "BURN_FLAMES") if u.hero else 1
    if most > 1:
        n = min(most, (t.gn.get("flames", 1) if was else 0) + 1)
        t.gn["flames"] = n
        t.burn_d = max(t.burn_d, n * K["BURN_MULT"] * u.magic * u.out)


def staggered(t, u, f):
    """A Stagger has landed: it breaks a told blow; on broken ground its bearer falls: the Stagger is spent, its next action
    lost, and it is steady (a big one keeps both, and its next move is weaker)."""
    if not t.stag:
        return
    o = M.omen_of(t) if M.omen_on() else None
    if o is not None:
        break_told(t, o, u, f)
    th = ground_under(t, "broken")
    if th is not None:
        f.count("fell on broken ground")
        if not t.big:
            t.stag, t.steady = False, K["STEADY_TURNS"]
        lose_turn(th.by, t, f, th.src, "%s falls on the broken ground")


def break_told(t, o, u, f):
    it, st = o
    st["broken"] = True
    t.buffet, t.buffet_by = max(t.buffet, 2), u.slot
    f.res["st"]["omen_broken"] = f.res["st"].get("omen_broken", 0) + 1
    f.say("    %s's %s is broken" % (t.name, it[0]["name"]))


def lose_turn(u, t, f, src, word="%s loses its next action"):
    """A body's next action is lost and the move it showed waits; a big one keeps it and its next move does TOPPLE_BOSS of its
    damage, as a Topple's."""
    if t.hp <= 0:
        return
    f.tell(u, src, word % t.name + (": its next move is weaker" if t.big else ""))
    if t.big:
        t.topcut = D["TOPPLE_BOSS"]
    else:
        t.skip = max(t.skip, 1)


def clear(t, which):
    """Ills taken off a body: "all", a list, or "one" (the one with the most turns left); the names of those it had."""
    mine = ills(t)
    have = [s for s in STATUSES + ("barb", "cracked") if s in mine]
    if which == "one":
        left = {"burn": t.burn_t, "chill": t.chill, "buffet": t.buffet, "dazzle": t.dazzle}
        have = sorted(have, key=lambda s: -left.get(s, 1))[:1]
    elif which != "all":
        have = [s for s in have if s in M._listed(which)]
    for s in have:
        if s == "burn":
            t.burn_t = 0
        elif s == "chill":
            t.chill = 0
        elif s == "buffet":
            t.buffet = 0
        elif s == "stagger":
            t.stag = False
        elif s == "dazzle":
            t.dazzle = 0
        else:
            t.worn.pop(s, None)
    return have


def clumsy(u, t, f, src):
    """Clumsy: a body's next roll keeps the lower of two dice, however long it waits for it."""
    if t.hp > 0 and "clumsy" not in t.worn:
        wear(t, "clumsy", 99, u, src)
        f.count("clumsy")
        f.tell(u, src, "%s is clumsy" % t.name)


# ---- 6. the die

def keen(att, skl):
    """Reasons for the higher of two dice that growth gives a roll: a brave shield, a trophy's two wild turns. (The state "its
    next roll is keen" is rules_d20's anthem, counted by its rolled.)"""
    return int(att.side == 0 and bool(aegis(att, "brave"))) + int("wild" in att.worn)


def clumsy_now(att, tgt, skl):
    """Reasons for the lower of two dice that growth gives an enemy's roll at a member: it is Clumsy; the one it strikes at
    alone taunts it, or goads it, so that it would be; the one it strikes at is wary."""
    n = int("clumsy" in att.worn)
    if tgt.side == 0:
        n += int(skl["target"] == "one" and tgt.taunt > 0 and "jeer" in tgt.worn)
        n += int("wary" in tgt.worn)
        n += int("goaded" in att.worn and att.goad_by is tgt and own(tgt, "GOAD_CLUMSY") > 0)
    return n


def terms(att, tgt, skl, r, number, mode):
    """What growth changes of a roll's terms (rules_d20's rolled): the number to meet (plates off its Armour, plates on his),
    the reasons for two dice."""
    if att.side == 0:
        return number - (tgt.gn.get("bared", 0) if r != "spell" else 0), mode + keen(att, skl)
    if tgt.side == 0:
        number += tgt.gn.get("plates", 0) if r != "spell" else 0
        for h in tgt.team:                      # behind one who guards: his Armour, and his Ward (GUARD_PHALANX)
            g = own(h, "GUARD_PHALANX") if h.guard and h is not tgt and h.hp > 0 else 0
            if g and (g >= 2 or M.in_front(h) == M.in_front(tgt)) and (r != "spell" or g >= 2):
                number = max(number, h.wardn if r == "spell" else h.armour)
    return number, mode - clumsy_now(att, tgt, skl) + int("wild" in tgt.worn)


def standing_die(att):
    """The sides of the die a Rally or a banner lends a member's every attack roll (the larger of the two; 0: none)."""
    if att.side != 0:
        return 0
    n = att.worn["lent"]["x"] if "lent" in att.worn else 0
    for u in att.team:
        if u.things and u.hp > 0:
            for th in u.things:
                if th.kind == "banner":
                    n = max(n, th.n)
    return n


def dice_on(att, rng):
    """The dice added to a member's roll, after a card's d4: the lent one, then each it is owed, in the order given."""
    out = 0
    sides = standing_die(att)
    if sides:
        out += die(rng, sides)
    for sides in att.gn.pop("owed", ()):
        out += die(rng, sides)
    return out


def owe(p, sides):
    """A die a member adds to its next roll; one of a size waits at a time. Was there room for it?"""
    if sides == 4:
        got, p.d4_owed = not p.d4_owed, True
        return got
    got = sides not in p.gn.get("owed", ())
    if got:
        p.gn.setdefault("owed", []).append(sides)
    return got


def gold_of(att):
    """The faces that are gold on a member's die: his own, and those another shares with the band (his last three)."""
    out = tuple(att.gold) if att.gold else ()
    for h in att.team or ():
        if h is not att and h.gold and h.hp > 0 and own(h, "GOLD_SHARED"):
            out += tuple(h.gold[-3:])
    return out


def shut_by(t, kept):
    """What shuts this face of an enemy's die for a member: a wall of faces over it (never a 20), or a scar; or None."""
    for h in t.team:
        if h.hp <= 0:
            continue
        for th in h.things:
            if th.kind == "shut" and (th.who == "band" or h is t) and kept <= th.n and kept != 20:
                return th
        w = own(h, "SCARS")
        if w and kept in h.gn.get("scars", ()) and (h is t or w >= 3 or (w == 2 and M.in_front(h) == M.in_front(t))):
            return "scar"
    return None


def reading(att, t, skl, kept, deg):
    """How a die as it lies is read where growth reads it another way: (the degree, how many times the blow lands or None).
    A member's: halves; a count; a quarry's 1 and 2, his own gold faces, a contest won and a pair
    are crits whatever they needed. An enemy's: a shut face does nothing; a cracked die's 11 to 20 do nothing (a big one's
    and a told blow graze); under a watch it can only graze."""
    times = None
    if att.side == 0:
        way, c = skl.get("read"), att.cast
        low = t.side == 1 and t.quarry > 0 and kept <= 2 and t.gn.get("mark") == "low"
        if way == "halves":
            deg = CRIT if kept >= 11 else MISS
        elif way == "count":
            deg = CRIT if kept >= M.crit_from(att, t, skl) else HIT
            times = 20 if low else kept
        if low or kept in gold_of(att) or (c is not None and (c.forced is not None or (kept in c.pairs and deg > MISS))) or (
                deg == HIT and own(att, "ALL_CRIT")):
            deg = CRIT
        return deg, times
    if "cracked" in att.worn and kept >= 11:
        deg = min(deg, GRAZE) if att.big or skl["omen"] else MISS
    if "pinned" in att.worn:
        deg = min(deg, GRAZE)
    if t.side == 0 and deg > MISS and shut_by(t, kept) is not None:
        deg = MISS
    if deg == HIT and own(t, "ALL_CRIT") == 1:
        deg = CRIT
    return deg, times


def other_way(att, targets, skl, dice, chill, bless, buffs, terms):
    """Other side: one rank reads the die, the other its other side; which way round is the caster's choice once the die lies
    there: the one that does more. The die each body reads."""
    best = None
    ts = terms if terms is not None else [M.rolled(att, t, skl) for t in targets]
    for rank in ("front", "back"):
        ks, v = [], 0.0
        for t, x, b4 in zip(targets, ts, buffs):
            k = dice[0] if x[3] == 0 or len(dice) < 2 else max(dice) if x[3] > 0 else min(dice)
            k = k if standing(t) == rank else 21 - k
            ks.append(k)
            deg = M.degree(k, k - chill + bless + b4 - x[5], x[1], x[0], M.crit_from(att, t, skl))
            v += min(t.hp + t.shield, M.damage(att, t, skl) * (0.0, D["GRAZE_DMG"], 1.0, att.critpow)[deg])
        if best is None or v > best[0]:
            best = (v, ks)
    return best[1]


def odd(att, tgt, skl):
    """Is this roll read in a way the plain odds do not know? Then the key of what is odd about it, else None."""
    if att.side == 0:
        if att.fate is None and tgt.quarry <= 0 and not skl.get("read") and not any(h.gold for h in att.team or ()) and not own(att, "ALL_CRIT"):
            return None
        k = (skl.get("read"), tgt.side == 1 and tgt.quarry > 0 and tgt.gn.get("mark") == "low", gold_of(att), own(att, "ALL_CRIT"))
    else:
        shut = tuple(k for k in range(1, 21) if shut_by(tgt, k) is not None) if tgt.side == 0 and any(
            h.things or "scars" in h.gn for h in tgt.team) else ()
        k = ("cracked" in att.worn and (1 + bool(att.big or skl["omen"])), "pinned" in att.worn, shut, own(tgt, "ALL_CRIT") == 1)
    if att.fate is None and not any(k):
        return None
    return (att.fate,) + k


def chances(att, tgt, skl, need, rneed, mode, small, spell, frm, key):
    """rules_d20's chances for a roll with something odd about it: the same eight odds, counted face by face through
    reading()."""
    key = ("odd", key, need, rneed, mode, small, spell, frm)
    got = M._CH.get(key)
    if got is None:
        fs = range(1, 21)
        kept = [att.fate] if att.fate is not None else list(fs) if mode == 0 else [
            max(a, b) if mode > 0 else min(a, b) for a in fs for b in fs]
        n, rider, hh, hg, top = [0, 0, 0, 0], 0, 0, 0, 0
        for k in kept:
            for x in M._D4[small]:
                deg = reading(att, tgt, skl, k, M.degree(k, k + x, need, spell, frm))[0]
                n[deg] += 1
                top += k == 20
                rider += deg >= HIT and rneed is not None and (deg == CRIT or k + x >= rneed)
                hh += deg == HIT and k >= D["STAND"]
                hg += deg == GRAZE and k >= D["STAND"]
        t = float(len(kept) * len(M._D4[small]))
        got = M._CH[key] = (n[CRIT] / t, n[HIT] / t, n[GRAZE] / t, n[MISS] / t, rider / t, hh / t, hg / t, top / t)
    return got


def tempting(att, t, skl, face):
    """Would the simulated player take this open die for a roll in place of its own? For a crit always; for a hit when it
    pays for the move and would hit less than seven times in ten."""
    spell, need, rneed, mode, small, off = M.rolled(att, t, skl)
    deg = reading(att, t, skl, face, M.degree(face, face - off, need, spell, M.crit_from(att, t, skl)))[0]
    if deg == CRIT:
        return True
    c = M.odds(att, t, skl)[1]
    return deg == HIT and c[0] + c[1] < 0.7 and (M.sparam(att, skl, "cost") > 0 or skl is att.sig)


def take_die(att, group, skl, c, f):
    """Before a member's roll: the face it is given, if any; then nothing is drawn for it (rules_d20's fate) and it is not
    flipped. The cast's own (a coiled blow, a thrown handful, a turned die); else, when the simulated player finds it
    tempting, the band's open die, once a hero; else a die held over an enemy (HELD_DIE), which that enemy then rolls
    afresh. Was one given?"""
    if c is None or att.side != 0 or att.fate is not None:
        return False
    if c.die is not None:
        att.fate, c.die = c.die, None
        return True
    if not att.hero or c.rolls > 1:
        return False
    for th in things(att.team, "die"):
        if att.slot not in th.used and tempting(att, group[0], skl, th.n):
            th.used.add(att.slot)
            att.fate = th.n
            f.count("die taken")
            f.tell(th.by, th.src, "%s takes the %d" % (att.name, th.n))
            return True
    may = max(own(h, "HELD_DIE") if h.hp > 0 and (h is att or own(h, "HELD_DIE") >= 3) else 0 for h in att.team)
    if may >= 2:
        held = [e for e in att.opp if e.hp > 0 and e.fate is not None and e.gn.get("held")]
        e = max(held, key=lambda e: (e.fate, -e.slot)) if held else None
        if e is not None and tempting(att, group[0], skl, e.fate):
            att.fate, e.fate = e.fate, None
            f.count("die stolen")
            f.tell(att, e.gn.pop("held"), "takes %s's %d for this roll" % (e.name, att.fate))
            return True
    return False


def flipped(att, who, face, f):
    """A hero flipped a member's die: the face it turned away. With FLIP_FATE a low one is the next roll of the enemy with the
    heaviest shown blow; then who's rows of flip."""
    if own(who, "FLIP_FATE") and face <= 10:
        e = max((e for e in who.opp if e.hp > 0 and e.fate is None), key=lambda e: (M.shown(e, who.team, True), -e.slot), default=None)
        if e is not None:
            e.fate, e.gn["held"] = face, card_of(who, "FLIP_FATE")
            f.count("die handed on")
            f.tell(who, card_of(who, "FLIP_FATE"), "%s's next die is the %d" % (e.name, face))


def turned(att, group, skl, dice, chill, bless, buffs, terms, shares, out, f):
    """An enemy's roll as it is read: a hero with FOE_FLIP and a flip left may turn its die over, once a fight (the simulated
    player: when that makes a miss of a blow that would fell, or take a fifth of a member's health). With FLIP_FATE the high
    face is the most hurt other member's next roll."""
    o0 = out[0]
    if o0[1] < HIT or o0[0].side != 0 or skl.get("omen"):
        return out
    for h in att.opp:
        if h.hp <= 0 or not h.hero or h.flips <= 0 or h.gn.get("foe flip") or not M.param(h, "FOE_FLIP"):
            continue
        k = o0[6]
        alt = [21 - k if d == k else d for d in dice]
        new = M.outcome(att, group, skl, alt, chill, bless, buffs, terms, 0, shares)
        t = o0[0]
        if new[0][1] <= GRAZE and new[0][1] < o0[1] and (o0[2] >= t.hp + t.shield or o0[2] >= 0.2 * t.max_hp):
            h.flips -= 1
            h.gn["foe flip"] = True
            f.res["flips"] += 1
            f.count("enemy die flipped")
            f.tell(h, card_of(h, "FOE_FLIP"), "%s's %d becomes a %d" % (att.name, k, 21 - k))
            if own(h, "FLIP_FATE") and k > 10:
                p = min((p for p in h.team if p.hp > 0 and p.fate is None and p is not h), key=lambda p: (p.hp / float(p.max_hp), p.slot), default=None)
                if p is not None:
                    p.fate = k
                    f.count("die handed on")
                    f.tell(h, card_of(h, "FLIP_FATE"), "%s's next die is the %d" % (p.name, k))
            dice[:] = alt
            return new
    return out


def rolled_on(att, group, out, dice, c, f):
    """A roll as it is settled, after any flip, before its blows are dealt: what the dice themselves set off. A member's: the
    cast keeps the die that lay there and the one it did not keep; a miss turns faces gold (GOLD); a face that is
    somebody's lucky number calls a bolt (LUCKY). An enemy's: a wall that counts remembers its number, a wall it beats falls,
    a cracked die has a roll less; a lucky number may be called."""
    kept = out[0][6]
    if att.side == 0:
        if c is not None:
            c.last = kept
            c.first = kept if c.first is None else c.first
            rest = list(dice)
            c.other = None
            if len(rest) > 1 and kept in rest:
                rest.remove(kept)
                c.other = rest[0]
        if att.hero:
            paint_gold(att, out, f)
            if D["THINGS"]:
                T.shows(att, c, f)
    else:
        att.gn["blank"] = "cracked" in att.worn and kept >= 11 and out[0][1] == MISS
        if "cracked" in att.worn:
            att.worn["cracked"]["x"] -= 1
            if att.worn["cracked"]["x"] <= 0:
                att.worn.pop("cracked")
        for h in att.opp:
            for th in list(h.things):
                if th.kind == "shut" and (h in group or (th.who == "band" and any(t.side == 0 for t in group))):
                    if th.name == "highest":
                        th.n = max(th.n, kept)
                    elif th.name == "beaten" and (kept > th.n or kept == 20):
                        ends(th)
                        f.count("wall beaten")
                        f.tell(h, th.src, "%s's %d beats the wall" % (att.name, kept))
    lucky(att, kept, c, f)


def paint_gold(u, out, f):
    """A missed face, and the two beside it (for a 1: 1, 2 and 3; for a 20: 18 to 20), turn gold on his die; from step 2 a
    grazed one turns its own. Six at most: the oldest fades."""
    w = own(u, "GOLD")
    if not w:
        return
    o = next((o for o in out if o[1] == MISS), None)
    if o is not None:
        k = max(2, min(19, o[6]))
        new = [k - 1, k, k + 1]
    else:
        o = next((o for o in out if o[1] == GRAZE), None) if w >= 2 else None
        new = [o[6]] if o is not None else []
    new = [k for k in new if k not in u.gold]
    if new:
        u.gold = (u.gold + new)[-6:]
        f.count("gold")
        f.say("    %s's gold faces: %s" % (u.name, ", ".join(str(k) for k in sorted(u.gold))))


LUCKY_BOLT = 0.8


def lucky(att, kept, c, f):
    """Lucky numbers: the first face a hero with one rolls in a fight is hers. Each later roll that shows it (from step 3 the
    faces beside it too) by a member (from step 2 by an enemy) calls a bolt when the move is whole: LUCKY_BOLT of her Magic,
    fire, at the enemy with the least health, reading that same face; a bolt calls none. With LUCKY_SPELL, on her own roll of
    a spell she paid for, the spell comes again in place of the bolt."""
    if c is not None and c.s["name"] == "Lucky Bolt":
        return
    for h in (att.team if att.side == 0 else att.opp):
        w = own(h, "LUCKY") if h.hero and h.hp > 0 else 0
        if not w:
            continue
        n = h.gn.get("number")
        if n is None:
            if h is att:
                h.gn["number"] = kept
                f.say("    %s's lucky number is %d" % (h.name, kept))
            continue
        if (att.side == 1 and w < 2) or abs(kept - n) > (1 if w >= 3 else 0):
            continue
        f.count("lucky")
        if h is att and own(h, "LUCKY_SPELL") and c is not None and c.paid > 0 and "jackpot" not in c.fired:
            c.fired.add("jackpot")
            c.again.append(("lucky number", c.place, 1.0, False))
        else:
            f.todo.append(lambda h=h: lucky_bolt(h, kept, f))


def lucky_bolt(h, face, f):
    live = above(h)
    if h.hp <= 0 or not live:
        return
    f.say("    %s's lucky number: a free bolt" % h.name)
    s = plain_move("Lucky Bolt", mult=LUCKY_BOLT, stat="magic", element="fire")
    c = Cast(h, s, True)
    c.die = face
    roll(h, s, [min(live, key=lambda e: (e.hp, e.slot))], 1.0, c, f)


def plain_move(name, **fields):
    """A blow that is nobody's spell: one enemy, no status, with these fields."""
    s = dict(FIELDS)
    s.update(SK["Strike"])
    s.update(name=name, rows=[], ev=[], by={})
    s.update(fields)
    return s


# ---- 7. a move's shape

def scaled(s, share):
    """The move at a share of its size, for the simulated player's sums. A count is read there as a plain blow of thirteen
    (its mean, ten and a half, comes whatever the Armour)."""
    count = s.get("read") == "count"
    if share == 1.0 and not count:
        return s
    got = s.setdefault("_at", {})
    if share not in got:
        got[share] = dict(s, mult=s["mult"] * share * (13.0 if count else 1.0), read=None if count else s["read"])
    return got[share]


def repeat_of(s, share, **x):
    """The move as it comes again by itself: at a share, and bringing nothing of its own for later."""
    return dict(s, mult=s["mult"] * share, extra=(), later=0, lasts=0, shock=0.0, ground=None, leaves=None, stance=None, then=None,
                coil=0, _at={}, **x)


def swelled(att, tgt, skl):
    """How many times its size a move is now ("swell"): x more for each of a count, max at the most: the blows that landed on
    the band since the caster's last turn ended (struck), or the hits on the body it waited on (hits)."""
    w = skl.get("swell")
    if not w:
        return 1.0
    if w["by"] == "struck":
        n = sum(p.gn.get("struck", 0) - p.gn.get("struck by", {}).get(att.slot, 0) for p in att.team)
    else:
        n = att.cast.waited if att.cast is not None else 0
    return 1.0 + w["x"] * min(w["max"], n)


def as_cast(u, s, f, quiet=False):
    """The move as it stands at this moment: a giant's blows at one are half as large again and strike the target's whole
    rank, with their status; a borrowed element and its status are the last another hero's move carried (none yet: plain arrows).
    (THINGS) A Strike that throws sparks throws those its bearer has."""
    if D["THINGS"] and s["name"] == "Strike" and not s.get("bare") and own(u, "SPARKS"):
        s = T.sparks(u, s, quiet)
    if u.things and s["kind"] == "attack" and s["target"] == "one" and any(th.kind == "stance" and th.name == "giant" for th in u.things):
        s = dict(s, mult=s["mult"] * 1.5, splash=1.0, splash_to="rank", splash_kw=1, _at={})
    if s["element"] == "borrowed":
        el, who = next((x for x in f.lent if x[1] is not u), (None, None))
        kw = {"fire": "burn", "ice": "chill", "storm": "buffet", "light": "dazzle", "earth": "stagger"}.get(el)
        s = dict(s, element=el, kw=kw, chance=0.35, turns=2, lender=who, _at={},
                 rider_off=0 if el == "earth" else -40)         # its status lands with any hit; a Stagger where the die alone meets the Ward
        if el and not quiet:
            f.tell(u, s["form"] or s["name"], "the arrows carry %s's %s" % (who.name, el))
    return s


def place_of(u, s, tgt):
    """The place a choice names: a body, the rank a set of bodies stands in, or everyone."""
    if not isinstance(tgt, list):
        return ("body", tgt)
    if s["area"] in ("front", "back", "rank") or (s["area"] is None and M.reach(u, s) == "melee"):
        return ("rank", standing(tgt[0]))
    return ("all", None)


def targets_at(u, s, place):
    """Whom a roll of this move reaches at a place now. A body that has fallen, or that the move cannot reach any more, gives
    its place to the next in ring order that it can; a rank that has emptied, to whoever is left. [] if nobody."""
    kind, x = place
    live = above(u)
    if not live:
        return live
    if kind != "body":                  # (FOES) of everyone or a rank, whom a trick lets a member's move cover
        out = live if kind == "all" else [e for e in live if standing(e) == x] or live
        return M.F.covered(u, s, [out], M.reach(u, s) == "melee")[0] if D["FOES"] else out
    pool = M.cands(u, s, u.opp)
    t = x if x in pool else (ring(x, pool) or [None])[0]
    if t is None:
        return []
    return [t] + (past(u, s, M.behind(t)) if s["area"] == "line" else [])


def past(u, s, pool):
    """Of the bodies a blow goes on to by itself, those it can reach: (FOES) a blade nobody behind a Tentacle in the way."""
    return M.F.past(u, pool) if D["FOES"] and pool and M.reach(u, s) == "melee" else pool


def splashed(u, s, tg, j=0):
    """The bodies a splash reaches beside these targets, in ring order from the first, splash_n of them at the most. j: the
    roll's number in its cast, for a move that swings to one side and then the other."""
    if not s["splash"]:
        return []
    t, to = tg[0], s["splash_to"]
    rest = ring(t, past(u, s, [e for e in above(u) if e not in tg]))
    if to in ("beside", "rank"):
        rest = [e for e in rest if standing(e) == standing(t)]
    elif to == "other":
        rest = [e for e in rest if standing(e) != standing(t)]
    elif to == "behind":
        rest = [e for e in rest if standing(e) == "back"] if standing(t) == "front" else []
    elif to == "ill":
        rest = [e for e in rest if ills(e)]
    elif to == "aiming":                # (THINGS) whose shown blow is at him alone
        rest = [e for e in rest if T.aims_at(e, u)]
    if s["spread"] == "sides" and to == "beside":
        return rest[j:j + 1]
    n = int(s["splash_n"]) or (1 if to in ("beside", "behind") else 0)
    return rest[:n] if n else rest


def next_place(u, s, place, i):
    """Where the i-th cast more of an extra goes: another body in ring order from the first (round again when there are
    fewer), the other rank (the same one when nobody stands there), or everyone again. None: nobody is left."""
    kind, x = place
    live = above(u)
    if not live:
        return None
    if kind == "body" and s["splash"] and s["splash_to"] == "rank":    # it strikes whole ranks: the other one
        rest = [e for e in live if standing(e) != standing(x)]
        if rest and i % 2:
            return ("body", rest[0])
        if rest or x.hp > 0:
            return place
    if kind == "body":
        pool = M.cands(u, s, u.opp)
        rg = [e for e in ring(x, pool if x in pool else pool + [x]) if e in pool]
        return ("body", rg[(i - 1 + (1 if rg[0] is x else 0)) % len(rg)]) if rg else None
    if kind == "rank" and i % 2 and any(standing(e) != x for e in live):
        return ("rank", "back" if x == "front" else "front")
    return place


NTH = ("", "second", "third", "fourth", "fifth", "sixth")


def moment(u, s, when, c, f):
    """The rows of a whole move: before its first roll (cast), or when it is whole."""
    b = Blow(u, c.place[1] if c.place and c.place[0] == "body" else None, s, cast=c)
    b.kept, b.kill = c.first or 20, c.kills > 0          # (its first die)
    for r in s["rows"]:
        if r.when == when and (when == "cast" or faces_ok(r, b.kept, c, u)) and holds(r, u, b, f):
            do(u, r, b, f)


def throw(u, s, place, c, f):
    """Every roll of one use of a move, in this order: the rows of its casting; a contest; its own dice at the place; for each
    share of extra the same at the next place (a move of many dice throws that share more dice instead); after each of these
    the casts its rows asked for; the way back; the spins; the rows of the whole move and the casts those asked for; the
    ground it leaves; a second move cast with it; what stays; its stance; its aftershock."""
    c.place = place
    first = targets_at(u, s, place)
    rank = row(first[0]) if first and place[0] != "all" else None
    moment(u, s, "cast", c, f)
    if s["against"] == "die":
        tg = targets_at(u, s, place)
        if not tg or not contest(u, s, tg[0], c, f):
            moment(u, s, "whole", c, f)
            return
    extra = tuple(s["extra"]) if s["dice"] <= 1 else ()
    for i, sh in enumerate((1.0,) + extra):
        pl = place if i == 0 else next_place(u, s, place, i)
        if pl is None or u.hp <= 0:
            break
        if i:
            f.count("extra")
            f.tell(u, s["by"].get("extra", s["name"]), "a %s %s" % (NTH[min(i, 5)], s["name"]))
        volley(u, s, pl, sh, c, f)
        repeats(u, s, c, f)
    if s["passes"] > 1:
        tg = [t for t in reversed(c.landed_on or targets_at(u, s, place)) if t.hp > 0]
        if tg and u.hp > 0:
            c.die = 21 - (c.other if c.other is not None else c.last)
            f.tell(u, s["form"] or s["name"], "back again, the die turned to %d" % c.die)
            roll(u, s, tg, 1.0, c, f)
    spins(u, s, c, f)
    moment(u, s, "whole", c, f)
    repeats(u, s, c, f)
    if u.hp <= 0:
        return
    if s["ground"]:
        leave_ground(u, s, rank, f)
    if s["then"]:
        f.todo.append(lambda: then(u, s, f))
    if s["leaves"]:
        leave(u, s, f)
    if s["stance"]:
        take_stance(u, s, f)
    if s["shock"] and any(e.hp > 0 for e in u.opp):
        aftershock(u, s, place, f)


def aftershock(u, s, place, f):
    """The ground strikes again as his next turn starts: this share of the move, a new die, on the same place."""
    for th in list(u.things):
        if th.kind == "cast" and th.name == "shock":
            ends(th)
    side = {"splash": 1.0, "splash_to": "beside"} if s["shock_side"] else {}
    s2 = dict(repeat_of(s, s["shock"]), **side)
    lay(u, Thing("cast", u, 1, s["by"].get("shock", s["name"]), s=s2, place=place, body=place[1] if place[0] == "body" else None,
                 name="shock", n=1, x=float(s["shock_side"] >= 2)), f)


def repeats(u, s, c, f):
    """The casts more that rows asked for, one after another: a new die, at the full size or the share the row names."""
    while c.again and u.hp > 0 and any(e.hp > 0 for e in u.opp):
        src, pl, sh, solo = c.again.pop(0)
        if solo and pl[1].hp <= 0:
            continue
        f.count("again:" + src)
        f.tell(u, src, "%s again" % (s["form"] or s["name"]))
        volley(u, dict(s, splash=0.0, _at={}) if solo else s, pl, sh, c, f)


def spins(u, s, c, f):
    """It spins again for as long as each new die (one d20, whatever the reasons for two) beats the last: from the second
    spin on it reaches both ranks. The simulated player turns a die that would stop it with a flip, if that beats the last
    and two enemies stand."""
    src = s["form"] or s["name"]
    for _ in range(int(s["spin"]) - 1):
        live = targets_at(u, s, ("all", None))
        if not live or u.hp <= 0:
            return
        n = M.d20(f.rng)
        if n <= c.last and u.flips > 0 and 21 - n > c.last and len(live) > 1:
            u.flips -= 1
            f.res["flips"] += 1
            f.tell(u, src, "the next die, %d, is flipped" % n)
            n = 21 - n
        if n <= c.last:
            f.tell(u, src, "the next die, %d, does not beat %d: he stops" % (n, c.last))
            return
        f.count("spin")
        f.tell(u, src, "%d beats %d: he spins again" % (n, c.last))
        c.die = n
        roll(u, s, live, s["spin_x"], c, f)


def volley(u, s, place, share, c, f):
    """The dice of a move at one place: one roll, or n, each a blow of its own at the share each names. Dice thrown together
    (pairs) are all drawn first, one each."""
    n = max(1, int(s["dice"]))
    rg = None
    if n > 1:
        share *= s["each"]
        n += sum(int(s["dice"] * x) for x in s["extra"])
        if place[0] == "body" and s["spread"] == "round":
            pool = M.cands(u, s, u.opp)
            rg = [e for e in ring(place[1], pool + ([] if place[1] in pool else [place[1]])) if e in pool]
    faces = [M.d20(f.rng) for _ in range(n)] if s["pairs"] else None
    if faces and u.flips > 0:               # a flip turns one of them: the simulated player's, when that makes a pair more
        def paired(ds):
            return sum(1 for k in ds if ds.count(k) > 1)
        i = max(range(n), key=lambda i: (paired(faces[:i] + [21 - faces[i]] + faces[i + 1:]), -i))
        if paired(faces[:i] + [21 - faces[i]] + faces[i + 1:]) >= paired(faces) + 2:
            u.flips -= 1
            f.res["flips"] += 1
            f.tell(u, s["form"] or s["name"], "flips a %d" % faces[i])
            faces[i] = 21 - faces[i]
    if faces:
        c.pairs = tuple(sorted({k for k in faces if faces.count(k) > 1}))
        f.tell(u, s["form"] or s["name"], ", ".join(str(k) for k in faces) + (
            "; pairs of " + ", ".join(str(k) for k in c.pairs) if c.pairs else ""))
    for j in range(n):
        if u.hp <= 0:
            return
        pl = place
        if rg:
            left = [e for e in rg[j % len(rg):] + rg[:j % len(rg)] if e.hp > 0]
            pl = ("body", left[0]) if left else place
        tg = targets_at(u, s, pl)
        if not tg:
            return
        if faces:
            c.die = faces[j]
        roll(u, s, tg, share, c, f, j)


def roll(u, s, tg, share, c, f, j=0):
    """One roll: its targets, and the bodies its splash reaches, read the same die, each against its own number. A move whose
    share differs behind reaches their back rank at "back"."""
    sp = splashed(u, s, tg, j)
    c.shares = {id(t): share * (s["back"] if standing(t) == "back" else 1.0) for t in tg}
    c.shares.update((id(t), share * s["splash"]) for t in sp)
    c.mains = {id(t) for t in tg}
    c.hit, c.landed_on = [], list(tg)
    c.rolls += 1
    M.attack(u, tg + sp, s, f.rng, f.log, f.res, free=c.free, cast=c)
    for x in c.strikers:                        # the free Strikes its rows asked for wait until the move is whole
        f.todo.append(lambda x=x: free_blow(f, *x))
    c.strikers = []


def free_blow(f, p, src, share=1.0, t=None, name="Strike", fields=None):
    """A blow that costs nothing and calls no other: p's Strike, or its spell of this name in the form it has. At t if it
    can reach it (a named t it cannot reach: nothing), else at the enemy worth most to it."""
    if p.hp <= 0:
        return
    s = strike_of(p, True) if name == "Strike" else next((k for k in p.kit if k["name"] == name), None) or move(
        name, p.grown["forms"], p.grown["cards"], p.name)
    if fields:
        s = dict(s, _at={}, **fields)
    pool = [e for e in M.cands(p, s, p.opp) if e.hp > 0]
    if not pool or (t is not None and t not in pool):
        return
    if t is None:
        t = max(((M.attack_value(p, e, s), e) for e in pool), key=lambda x: (x[0], -x[1].slot))[1]
    f.count("free:" + src)
    f.tell(p, src, "a free %s" % s["name"])
    c = Cast(p, s, True)
    if name == "Strike":
        roll(p, as_cast(p, s, f), [t], share, c, f)
    else:
        throw(p, as_cast(p, dict(s, coil=0, shock=0.0, _at={}), f), ("body", t), c, f)


def cast(u, s, tgt, f, paid=0.0):
    """A hero's attack, for so much mana. coil: it is rolled now and struck later. later: it is laid, and lands as the caster's turn starts.
    lasts: it is thrown now and laid to come again."""
    s = as_cast(u, s, f)
    c = Cast(u, s)
    c.paid = paid
    place = place_of(u, s, tgt)
    src = s["form"] or s["name"]
    if s["coil"]:
        wind(u, s, place[1], f, paid)
        return c
    if s["later"]:
        lay(u, Thing("cast", u, int(s["later"]), src, s=dict(s, later=0, _at={}), place=place, n=1, paid=paid,
                     body=place[1] if place[0] == "body" else None), f)
        f.tell(u, src, "it lands next turn")
        return c
    throw(u, s, place, c, f)
    if s["lasts"] and u.hp > 0:
        for th in list(u.things):
            if th.kind == "cast" and th.src == src and th.place == place:
                ends(th)
        lay(u, Thing("cast", u, int(s["lasts"]), src, s=dict(s, lasts=0, mult=s["mult"] * s["lasts_x"], _at={}), place=place, n=0), f)
    if s["element"]:
        f.lent = [(s["element"], u)] + [x for x in f.lent if x[1] is not u]
    return c


def lands(u, th, f):
    """A cast that waited lands: what its body suffered while it waited goes into it. One that goes off because its body has
    fallen reaches the others as it would have beside that body, at its splash."""
    f.count("lands:" + th.src)
    f.tell(u, th.src, "it lands" if th.n else "again")
    s = th.s
    if s["early"] and th.body is not None and th.body.hp <= 0 and s["splash"]:
        s = dict(s, mult=s["mult"] * s["splash"], splash=1.0, _at={})
    c = Cast(u, s, True)
    c.waited, c.paid = int(th.amt), th.paid
    throw(u, s, th.place, c, f)
    if th.name == "shock" and th.x and c.hits and u.hp > 0 and any(e.hp > 0 for e in u.opp):
        lay(u, Thing("cast", u, 1, th.src, s=th.s, place=th.place, body=th.body, name="shock", n=1, x=1.0), f)


def dive(u, s, t, f, src):
    """What sat on a body that fell dives on the next in ring order: the same blow in full, a new die, free."""
    rg = ring(t, above(u))
    if u.hp <= 0 or not rg:
        return
    f.count("dive")
    f.tell(u, src, "it dives on %s" % rg[0].name)
    s = repeat_of(s, 1.0)
    roll(u, s, [rg[0]], 1.0, Cast(u, s, True), f)


def then(u, s, f):
    """The second move cast with this one: on every enemy, one roll."""
    x = plain_move(s["form"] or s["name"], stat="magic", target="all", area="both", **{k: v for k, v in s["then"].items() if k != "stat"})
    live = targets_at(u, x, ("all", None))
    if u.hp > 0 and live:
        roll(u, x, live, 1.0, Cast(u, x, True), f)


def contest(u, s, t, c, f):
    """His die against its die: his d20 (two if his blow has a reason, the one it keeps), then the enemy's (as for the attack
    it shows); then a d4 off for a Chill on him, one for a Chill on it; a Stagger takes 5 off and is spent. A tie is his; he
    may turn his die over once he has seen both. An enemy that shows no attack has no die. Won: his blow is a crit."""
    mode = M.rolled(u, t, s)[3]
    mine = [M.d20(f.rng)] + ([M.d20(f.rng)] if mode else [])
    kept = max(mine) if mode > 0 else min(mine)
    it = next((it for it in t.intents[:1] if it[0]["kind"] == "attack"), None)
    theirs = 0
    if it is not None:
        at = it[1] if it[1] is not None and it[1].hp > 0 else u
        m2 = M.rolled(t, at, it[0])[3] if t.fate is None else 0
        ds = [its_die(t, f)] + ([M.d20(f.rng)] if m2 else [])
        theirs = max(ds) if m2 > 0 else min(ds)
    off = (M.d4(f.rng) if u.chill > 0 else 0) + (int(D["STAGGER_OFF"]) if u.stag else 0)
    theirs -= (M.d4(f.rng) if t.chill > 0 and it is not None else 0) + (int(D["STAGGER_OFF"]) if t.stag else 0)
    M.spent(u, f.res)
    M.spent(t, f.res)
    flipped = ""
    if it is not None and kept - off < theirs <= 21 - kept - off and u.flips > 0:
        u.flips -= 1
        f.res["flips"] += 1
        flipped, kept = ", flips a %d" % kept, 21 - kept
    won = it is None or kept - off >= theirs
    f.count("contest won" if won else "contest lost")
    f.tell(u, s["form"] or s["name"], "%d%s against %s: %s" % (kept - off, flipped, "no die" if it is None else theirs,
                                                               "won" if won else "lost"))
    if won:
        c.die, c.forced = kept, CRIT
    return won


def wind(u, s, t, f, paid):
    """A blow rolled now and struck later: his d20 (two for a reason, the one it keeps) lies open; the simulated player flips
    a 9 or less. One waits at a time."""
    mode = M.rolled(u, t, s)[3]
    ds = [M.d20(f.rng)] + ([M.d20(f.rng)] if mode else [])
    n = max(ds) if mode > 0 else min(ds)
    if n <= 9 and u.flips > 0:
        u.flips -= 1
        f.res["flips"] += 1
        n = 21 - n
    lay(u, Thing("coil", u, 99, s["form"] or s["name"], s=dict(s, coil=0, _at={}), n=n, x=s["coil"], amt=paid), f)
    f.tell(u, s["form"] or s["name"], "a %d lies open" % n)


def uncoil(u, th, f):
    """As his turn starts the open die climbs. The simulated player lets the blow fall as soon as it would hit somebody, but
    waits once more for a crit within reach while the one it is for has health to outlast it."""
    th.n = min(20, th.n + int(th.x))
    s = th.s
    pool = M.cands(u, s, u.opp)
    if not pool:
        return

    def deg(t, n):
        spell, need, rneed, mode, small, off = M.rolled(u, t, s)
        return M.degree(n, n - off, need, spell, M.crit_from(u, t, s))
    t = max(pool, key=lambda t: (deg(t, th.n), M.attack_value(u, t, s), -t.slot))
    if deg(t, th.n) < HIT or (deg(t, th.n) == HIT and deg(t, min(20, th.n + int(th.x))) == CRIT and t.hp > 2 * M.damage(u, t, s)):
        f.tell(u, th.src, "the die climbs to %d" % th.n)
        return
    ends(th)
    f.count("uncoiled")
    f.tell(u, th.src, "the blow falls on a %d" % th.n)
    c = Cast(u, s, True)
    c.die, c.paid = th.n, th.amt
    throw(u, s, ("body", t), c, f)


def leave_ground(u, s, rank, f):
    """Ground under the rank a move struck (under both with ground_both, or when it struck both): a second of its kind there
    starts its turns over. Broken ground fells at once whoever stands on it staggered."""
    kind, src = s["ground"], s["form"] or s["name"]
    for r in ((rank,) if rank and not s["ground_both"] else ("front", "back")):
        for th in list(u.things):
            if th.kind == "ground" and th.name == kind and th.rank == r and th.who == 1:
                ends(th)
        lay(u, Thing("ground", u, int(s["ground_t"]), src, name=kind, rank=r, x=s["ground_x"], who=1), f)
        f.tell(u, src, "%s under their %s rank" % ("broken ground" if kind == "broken" else kind, r))
    if kind == "broken":
        for e in u.opp:
            if e.hp > 0 and e.stag:
                staggered(e, u, f)


def ground_under(t, kind):
    """The ground of this kind under a body now (the first hero's in seat order), or None. Heroes lay it; on whose side it
    lies is th.who."""
    for h in (t.opp if t.side == 1 else t.team) or ():
        if h.things and h.hp > 0:
            for th in h.things:
                if th.kind == "ground" and th.name == kind and th.who == t.side and th.rank == (t.at or t.rank):
                    return th
    return None


def take_stance(u, s, f):
    """A stance of the band, or of the caster, begins; the same one laid again starts over. With haven, the haven after it, as
    long: a form of Sanctuary keeps what the plain one does."""
    out = None
    for name, x in ((s["stance"], s["stance_x"]),) + ((("haven", 0.0),) if s["haven"] else ()):
        for th in things(u.team, "stance", name):
            ends(th)
        th = lay(u, Thing("stance", u, int(s["stance_t"] or s["turns"]), s["form"] or s["name"], name=name, x=x), f)
        out = out or th
    return out


# ---- 8. rows and their verbs

def faces_ok(r, kept, c, u):
    """Does the die as it lies show one of the row's faces?"""
    fc = r.faces
    if fc == "even" or fc == "odd":
        return kept % 2 == (fc == "odd")
    if fc == "pair":
        return c is not None and kept in c.pairs
    if fc == "gold":
        return kept in gold_of(u)
    return fc[0] <= kept <= fc[1]


def happens(r, b):
    """Is this the row's moment on a blow: the die on its faces, and the reading it asks for?"""
    if not faces_ok(r, b.kept, b.cast, b.u):
        return False
    w, d = r.when, b.deg
    return (w == "any" or (w == "lands" and d >= GRAZE) or (w == "hit" and d >= HIT) or (w == "crit" and d == CRIT)
            or (w == "graze" and d == GRAZE) or (w == "miss" and d == MISS) or (w == "kill" and b.kill))


def lone_in_rank(t):
    return not any(x is not t and x.hp > 0 and standing(x) == standing(t) for x in t.team)


def held_now(c, u, t):
    """The conditions that can be read before a roll as after it: about the hero, the body, and who else stands."""
    if t is not None:
        if ("tgt_big" in c and bool(t.big) != bool(c["tgt_big"])) or (c.get("tgt_told") and M.omen_of(t) is None):
            return False
        if "tgt_aims" in c and not M.aims_back(t):
            return False
        if ("worn" in c and c["worn"] not in t.worn) or ("lone_rank" in c and lone_in_rank(t) != bool(c["lone_rank"])):
            return False
    elif any(k in c for k in ("tgt_big", "tgt_told", "tgt_aims", "worn", "lone_rank")):
        return False
    if "alone" in c and (sum(1 for e in u.opp if e.hp > 0) <= 1) != bool(c["alone"]):
        return False
    if "no_back" in c and (not any(e.hp > 0 and standing(e) == "back" for e in u.opp)) != bool(c["no_back"]):
        return False
    return not (("self_under" in c and u.hp >= c["self_under"] * u.max_hp) or (c.get("guards") and not u.guard)
                or (c.get("taunts") and u.taunt <= 0))


def holds(r, u, b, f):
    """What must hold for a row beside its moment. "nth" counts every time the rest holds; "times" and "once" are read last,
    and spent by a row that fires (rows with the same word under "same" spend one between them)."""
    c = r.cond
    if not c:
        return True
    t = b.tgt
    if not held_now(c, u, t):
        return False
    if "tgt_status" in c and not (bool(b.before) if c["tgt_status"] == "any" else set(M._listed(c["tgt_status"])) <= b.before):
        return False
    if ("tgt_full" in c and not b.full) or ("rider" in c and not b.rider) or ("missed" in c and b.deg != MISS):
        return False
    if ("closed" in c and b.shut in (None, "scar")) or ("scar" in c and b.shut != "scar") or ("shield_took" in c and b.took <= 0):
        return False
    if "goaded" in c and not (t is not None and "goaded" in t.worn and t.goad_by is u):
        return False
    if "felled" in c and b.by is not u:
        return False
    if "hit_before" in c and (b.cast is None or t not in b.cast.struck):
        return False
    if "mine" in c and (t is None or (t.burn_by != u.slot and t.gn.get("lit by") is not u)):
        return False
    if "nth" in c:
        u.gn[r.key] = u.gn.get(r.key, 0) + 1
        if u.gn[r.key] != c["nth"]:
            return False
    if "times" in c:
        if u.gn.get(("times", r.key), 0) >= c["times"]:
            return False
        u.gn[("times", r.key)] = u.gn.get(("times", r.key), 0) + 1
    if "once" in c:
        key = c.get("same", r.key)
        if c["once"] == "cast":
            if b.cast is None or key in b.cast.fired:
                return False
            b.cast.fired.add(key)
        else:
            mark = {"fight": 1, "round": M._CLOCK[0], "turn": M._CLOCK[1]}[c["once"]]
            if u.painted.get(key) == mark:
                return False
            u.painted[key] = mark
    return True


def read(u, b, phase, f):
    """The rows of a hero's move read on one body. phase "pre": those that make a hit a crit, before the damage; "post": every
    other; "kill": those of a kill. A row that says splash is a splash's alone; every other is read on a splash only if the
    splash reacts as a blow. A row fires once a body and roll. Returns whether a hit is a crit."""
    crit = False
    for r in b.skl["rows"]:
        if r.when in ("cast", "whole") or (r.when == "kill") != (phase == "kill") or r.key in b.fired:
            continue
        if (b.main and "splash" in r.cond) or (not b.main and "splash" not in r.cond and not b.skl["splash_reacts"]):
            continue
        if (r.do[0]["verb"] == "crit") != (phase == "pre") or not happens(r, b) or not holds(r, u, b, f):
            continue
        b.fired.add(r.key)
        if phase == "pre":
            crit = True
            f.count("fired:" + r.src)
            if D["THINGS"] and r.src in T.ITEMS:
                f.tell(u, r.src, "a crit")
        else:
            do(u, r, b, f)
    return crit


def event(u, when, b, f, only=None):
    """A moment of the fight (not of a roll of u's): the hero's rows of it, its cards' in the order taken, then its forms'
    (only: those that ask for this)."""
    for r in (u.ev.get(when, ()) if u.hero and u.ev else ()):
        if (only is None or only in r.cond) and faces_ok(r, b.kept, b.cast, u) and holds(r, u, b, f):
            do(u, r, b, f)


def do(u, r, b, f):
    f.count("fired:" + r.src)
    for d in r.do:
        run(u, d, b, f, r.src)


def run(u, d, b, f, src):
    """One verb on each body its "who" names. "big": what it does to a mini-boss or a boss in its place; "alone": what it does
    where it could not be done (nowhere to be thrown, too lately moved)."""
    fn = VERBS[d["verb"]][0]
    for t in whom(u, d, b, f):
        if "big" in d and t is not None and t.big:
            alt = d["big"]
        elif fn(u, t, d, b, f, src) is False:
            alt = d.get("alone", ())
        else:
            continue
        for x in alt:
            VERBS[x["verb"]][0](u, t, x, b, f, src)


ON_ALLIES = ("mend", "shield", "mana", "owe", "keen", "flip", "side", "stone", "sig", "strike", "free", "scar", "wild",
             "act", "hide", "first", "taunt", "empty", "store")
ON_WHOLE = ("again", "carry", "burst_out", "rockfall")  # verbs of the move, or that choose their own bodies: done once


def whom(u, d, b, f):
    """The bodies a verb is done to. Left out: the enemy the row is about, or the hero itself for a verb of allies. n: how
    many of the most hurt, or of the most threatened."""
    t, v, who = b.tgt, d["verb"], d.get("who")
    if v in ON_WHOLE:
        return [t]
    if who is None:
        return [u] if v in ON_ALLIES else [t] if t is not None else []
    n = int(d.get("n", 1))
    live = [p for p in u.team if p.hp > 0]
    if who == "self":
        return [u]
    if who == "band":
        return live
    if who == "allies":
        return [p for p in live if p is not u]
    if who in ("hurt", "hurt_other"):
        return sorted((p for p in live if who == "hurt" or p is not u), key=lambda p: (p.hp / float(p.max_hp), p.slot))[:n]
    if who == "neighbour":
        near = [p for p in live if p is not u and standing(p) == standing(u)] or [p for p in live if p is not u]
        return [M.most_hurt(near)] if near else []
    if who in ("ally", "layer"):
        return [b.ally] if b.ally is not None and b.ally.hp > 0 else []
    if who == "threatened":
        inc = M.incoming(u.team, u.opp, u)[0]
        return sorted((p for p in live if p is not u), key=lambda p: (-inc[id(p)] / p.max_hp, p.slot))[:n]
    if who == "next_ally":                      # (THINGS) whoever of the band comes next and has no such roll waiting
        return [p for p in M.turns_after(u, u.team) if not p.anthem][:1]
    foes = above(u)
    if who == "front":
        return [e for e in foes if M.in_front(e)]
    if who == "all":
        return foes
    if who == "burning":
        return [e for e in foes if e.burn_t > 0]
    if who == "all_hit":
        return [e for e in (b.cast.landed if b.cast is not None else [t]) if e.hp > 0]
    if t is None:
        return []
    rest = ring(t, [e for e in foes if e is not t])
    here = [e for e in rest if standing(e) == standing(t)]
    away = [e for e in rest if e not in here]
    return {"others": rest, "another": rest[:1], "next": rest[:1], "rank": here, "beside": here[:1], "nearrank": here or rest,
            "otherrank": away, "behind": away[:1] if standing(t) == "front" else []}[who]


def basis(u, t, d, b):
    """What a verb's x is a share of: the damage the blow did (blow); what a full hit of it would do (full); the hero's own
    Magic or Power, or the larger (best); one bite of its Burn; its own full health; its arrows in the body; what a power gave; what the body has
    lost since the start of the hero's last turn (round)."""
    of = d.get("of", "blow")
    if of == "blow":
        return b.dmg
    if of == "full":
        return M.damage(u, t, b.skl) * b.share if t.hp > 0 else 0.0
    if of in ("magic", "power"):
        return (u.magic if of == "magic" else u.power) * u.out
    if of == "best":
        return max(u.power, u.magic) * u.out
    if of == "bite":
        return bite(u)
    if of == "health":
        return u.max_hp
    if of == "arrows":
        return min(12, t.gn.pop("arrows", 0)) * u.power * u.out
    if of == "grit":
        return M.param(u, "GRIT") * u.max_hp
    if of == "round":
        then_ = u.gn.get("seen", ({}, {}))[0]
        return max(0, then_.get(t.slot, t.max_hp) - t.hp - b.lost)
    raise ValueError(of)


# the verbs: fn(u, t, d, b, f, src): u whose row, t the body, d the verb's words, b the blow or moment, f the fight; False: it
# could not be done, and its "alone" is

@verb("crit")
def _crit(u, t, d, b, f, src):
    pass                            # read before the damage (read, phase "pre")


@verb("harm", "x", "of", "graze")
def _harm(u, t, d, b, f, src):
    harm(u, t, d["x"] * basis(u, t, d, b) * (0.5 if d.get("graze") and b.deg == GRAZE else 1.0), f, src, b=b)


@verb("status", "s", "turns", "ward")
def _status(u, t, d, b, f, src):
    """ward: only where the die alone meets this body's Ward."""
    if d.get("ward") and b.kept < t.wardn + int(D["RIDER"]) - D["BONUS"]:
        return
    s = d["s"]
    if s == "other":                    # Burn on even, Chill on odd: this one gets the other of the two
        s = "chill" if b.kept % 2 == 0 else "burn"
    for x in M._listed(s):
        give(u, t, x, d.get("turns", 1), f, src)


@verb("end", "s")
def _end(u, t, d, b, f, src):
    gone = clear(t, d.get("s", "all"))
    if gone:
        f.tell(u, src, "%s: %s end%s" % (t.name, " and ".join(gone), "s" if len(gone) == 1 else ""))


@verb("tick")
def _tick(u, t, d, b, f, src):
    if t.hp > 0 and t.burn_t > 0:
        t.burn_t -= 1
        burns(u, t, max(1, int(t.burn_d + 0.5)), f, src, b)


@verb("detonate", "x")
def _detonate(u, t, d, b, f, src):
    """All the Burn a body has left lands at once, and x of that on each other body of its rank, with no roll; the move that
    asks for it lays no new Burn on who has just burst."""
    if t.hp <= 0 or t.burn_t <= 0:
        return
    n = burn_left(t) * max(1, int(t.burn_d + 0.5))
    near = [e for e in t.team if e is not t and e.hp > 0 and standing(e) == standing(t)]
    t.burn_t = 0
    if b.cast is not None:
        b.cast.unlit.add(id(t))
    burns(u, t, n, f, src, b)
    for e in near if d.get("x") else ():
        harm(u, e, n * d["x"], f, src, b=b)


@verb("spread", "turns")
def _spread(u, t, d, b, f, src):
    """The Burn of the body the moment is about goes on to this one: its flames and its turns, so many at the least."""
    x = b.tgt
    was = t.burn_t > 0
    t.burn_t = max(t.burn_t, x.burn_t, x.gn.get("burn0", 0), d.get("turns", 1) + own(u, "BURN_MORE"))
    t.burn_d, t.burn_by = max(t.burn_d, x.burn_d, K["BURN_MULT"] * u.magic * u.out), u.slot
    burned(u, t, was, f)
    f.count("spread:" + src)
    f.tell(u, src, "the Burn jumps to %s" % t.name)


@verb("carry")
def _carry(u, t, d, b, f, src):
    """What is left of a killing blow strikes every other body of that rank for the whole rest, with no roll; nobody there:
    every body of the rank behind. Whoever the rest fells sends nothing on."""
    left = b.dmg - b.took - b.lost
    live = above(u)
    rest = [e for e in live if standing(e) == standing(t)] or live
    if left >= 1 and rest:
        f.count("carried")
        for e in rest:
            harm(u, e, left, f, src, "takes the %d left over", b)


@verb("ills", "x")
def _ills(u, t, d, b, f, src):
    """Every ill the body had before the blow ends, and each breaks as a blow of its own: x of Power, a new die against its
    Armour, no element, no status. When it falls, the rest are lost."""
    names = [s for s in STATUSES + ("barb", "cracked") if s in b.before and s in ills(t) | b.before]
    for i, s in enumerate(names):
        if t.hp <= 0 or u.hp <= 0:
            return
        clear(t, s) if s != "stagger" or not b.rider else None     # the Stagger this blow has laid stays on
        f.count("ill broken")
        f.tell(u, src, "%s's %s breaks" % (t.name, s))
        x = plain_move(src, mult=d["x"])
        c = Cast(u, x, True)
        c.pips = b.cast.pips if b.cast is not None else 0
        roll(u, x, [t], 1.0, c, f)


@verb("again", "x", "max", "solo")
def _again(u, t, d, b, f, src):
    """The move is cast again, free, with a new die: at "who" (another: the next in ring order this cast has not touched, or
    nobody; next: the next one, or the same), with solo at this body alone, else at the same place. max: so many times a
    cast, whatever rows of this card or form ask for it."""
    c = b.cast
    if c is None:
        return
    n = sum(1 for x in c.fired if isinstance(x, tuple) and x[:2] == ("again", src))
    if n >= d.get("max", 1):
        return
    pl = c.place
    if d.get("who") and t is not None:
        near = [e for e in ring(t, M.cands(u, c.s, u.opp)) if e is not t and (d["who"] != "another" or e not in c.touched)]
        if not near and d["who"] == "another":
            return
        pl = ("body", near[0] if near else t)
    elif d.get("solo"):
        pl = ("body", t)
    c.fired.add(("again", src, n))
    c.again.append((src, pl, d.get("x", 1.0), bool(d.get("solo"))))


@verb("strike", "x", "skill", "at", "reach", "element")
def _strike(u, p, d, b, f, src):
    """A free Strike by p (or its spell of that name) when the move in hand is whole, for x of it; at "foe": the enemy the
    row is about; else where it is worth most. A free blow calls no other."""
    if b.cast is not None and b.cast.free:
        return
    x = {k: d[k] for k in ("reach", "element") if k in d}
    args = (p, src, d.get("x", 1.0), b.tgt if d.get("at") == "foe" else None, d.get("skill", "Strike"), x)
    if b.cast is not None and b.cast.u is u:
        if not any(a[0] is p and a[1] == src for a in b.cast.strikers):
            b.cast.strikers.append(args)
    else:
        f.todo.append(lambda: free_blow(f, *args))


@verb("burst_out", "x")
def _burst_out(u, t, d, b, f, src):
    """A blow on every enemy, one roll, x of Power."""
    s = plain_move(src, mult=d["x"], target="all", area="both", reach="thrown")
    f.todo.append(lambda: u.hp > 0 and any(e.hp > 0 for e in u.opp) and roll(u, s, above(u), 1.0, Cast(u, s, True), f))


@verb("rockfall", "x")
def _rockfall(u, t, d, b, f, src):
    """Every loose stone he holds flies, when the move is whole: x of Power each, earth, a die of its own, no Stagger: at the
    one he bashed, then at the others in seat order, round again. He may keep them: the simulated player throws two or
    more."""
    n = u.gn.get("stones", 0)
    if n < 2 or b.cast.free:
        return
    u.gn["stones"] = 0
    f.count("stones thrown", n)
    f.tell(u, src, "%d stones fly" % n)
    s = plain_move(src, mult=d["x"], element="earth", blunt=True, reach="thrown", dice=n)
    f.todo.append(lambda: volley(u, s, ("body", t), 1.0, Cast(u, s, True), f))


@verb("swallow", "x")
def _swallow(u, t, d, b, f, src):
    if t.hp > 0 and not t.big and t.hp < d["x"] * t.max_hp:
        t.hp, t.killer = 0, u
        f.count("swallowed")
        f.tell(u, src, "%s is swallowed" % t.name)
        fallen(t, u, f, b)


@verb("rout", "n")
def _rout(u, t, d, b, f, src):
    """The body rolls its d20 once a fight: on n or less it runs. It counts as beaten and as nobody's kill: no row of a kill
    or a fall is read, a told blow goes with it."""
    if t.hp <= 0 or t.gn.get("dared"):
        return
    t.gn["dared"] = True
    k = its_die(t, f)
    f.tell(u, src, "%s rolls %d: %s" % (t.name, k, "it runs" if k <= d["n"] else "it stays"))
    if k <= d["n"]:
        f.count("ran")
        t.hp, t.killer, t.gone, t.gn["fell"] = 0, None, True, True
        home(t, f)


@verb("skip")
def _skip(u, t, d, b, f, src):
    lose_turn(u, t, f, src)


@verb("void")
def _void(u, t, d, b, f, src):
    """The move it shows is gone: at its next turn it does nothing, then it shows a new one; a told blow is broken. A big one
    keeps it, weaker."""
    if t.hp <= 0:
        return
    if t.big:
        lose_turn(u, t, f, src)
    else:
        wear(t, "void", 99, u, src)
        f.tell(u, src, "%s's blow is broken" % t.name)
    o = M.omen_of(t)
    if o is not None:
        break_told(t, o, u, f)


@verb("freeze")
def _freeze(u, t, d, b, f, src):
    """Shut in ice: its next action is lost, or the next hit on it is a crit and frees it. A big one is not held: its next
    move is weaker, and the next hit on it is a crit all the same."""
    if t.hp > 0 and "frozen" not in t.worn:
        wear(t, "frozen", 99, u, src)
        f.tell(u, src, "%s is shut in ice" % t.name)
        if t.big:
            t.topcut = D["TOPPLE_BOSS"]


@verb("float")
def _float(u, t, d, b, f, src):
    """It floats till its next action is over: if that is a blade's, it is lost. A big one is Clumsy."""
    if t.hp > 0:
        if t.big:
            clumsy(u, t, f, src)
        else:
            wear(t, "float", 99, u, src)
            f.tell(u, src, "%s floats" % t.name)


@verb("hush")
def _hush(u, t, d, b, f, src):
    """No spell, arrow, mend or told blow at its next action; a big one's next move is weaker."""
    if t.hp > 0:
        if t.big:
            lose_turn(u, t, f, src, "%s falters")
        else:
            wear(t, "hush", 99, u, src)
            f.tell(u, src, "%s is hushed" % t.name)


@verb("crack", "turns")
def _crack(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "cracked", 99, u, src, x=d["turns"])
        f.tell(u, src, "%s's die cracks" % t.name)


@verb("turncoat", "x")
def _turncoat(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "turncoat", 99, u, src, x=d["x"])
        f.tell(u, src, "%s's next blow lands on its own side" % t.name)


@verb("lantern", "x", "turns")
def _lantern(u, t, d, b, f, src):
    """A light on the body, one at a time, till her so many-th next turn: a move of a member's that lands on it mends that
    member for x of her Magic; not the blow that lights it."""
    if t.hp > 0:
        for th in [th for th in u.things if th.kind == "lantern"]:
            ends(th)
        lay(u, Thing("lantern", u, int(d["turns"]), src, body=t, x=d["x"], place=b.cast), f)
        f.tell(u, src, "%s is lit" % t.name)


@verb("barb", "x", "max")
def _barb(u, t, d, b, f, src):
    """A barb: each time it begins an attack it loses x of her Power, for three attacks; a second renews the three, and with
    max above 1 adds its bite."""
    if t.hp > 0:
        n = t.worn["barb"]["n"] if "barb" in t.worn else 0
        wear(t, "barb", 99, u, src, x=d["x"], n=min(int(d.get("max", 1)), n + 1), left=3)
        f.tell(u, src, "a barb in %s" % t.name)


@verb("hearth")
def _hearth(u, t, d, b, f, src):
    """A Burn that warms the band while it lasts (the condition "worn": "hearth")."""
    if t.hp > 0 and t.burn_t > 0:
        wear(t, "hearth", t.burn_t + 1, u, src)


@verb("link", "x")
def _link(u, t, d, b, f, src):
    """The target and the other body the cast landed on are nailed together till the caster's next turn: what one loses to the
    band's blows, the other loses x of. A lone one keeps the shaft: the next ally's blow on it does x more, once."""
    if t is None or t.hp <= 0 or t not in b.cast.landed:
        return
    o = next((e for e in b.cast.landed if e is not t and e.hp > 0), None)
    for th in list(u.things):
        if th.kind == "link":
            ends(th)
    lay(u, Thing("link", u, 1, src, body=t, other=o, x=d["x"]), f)
    f.tell(u, src, "%s and %s are nailed together" % (t.name, o.name) if o is not None else "the shaft stays in %s" % t.name)


@verb("shaft", "x")
def _shaft(u, t, d, b, f, src):
    """The shaft stays in the target: another hero's next hit on it, or else her next turn, calls lightning on its rank."""
    if t is not None and t in b.cast.landed:
        lay(u, Thing("shaft", u, 1, src, body=t, x=d["x"], rank=row(t)), f)
        f.tell(u, src, "the shaft stays in %s" % t.name)


@verb("hold_die")
def _hold_die(u, t, d, b, f, src):
    """A die is held over it, as her Chill's would be (HELD_DIE)."""
    if own(u, "HELD_DIE"):
        hold(u, t, f, src)


@verb("goad")
def _goad(u, t, d, b, f, src):
    if t.hp <= 0:
        return
    t.goad_by, t.goad_n = u, max(t.goad_n, 1)
    wear(t, "goaded", 99, u, src)
    it = next((it for it in t.intents if it[0]["kind"] == "attack" and it[0]["target"] == "one"), None)
    if it is not None:
        it[1] = u
    f.tell(u, src, "%s is goaded" % t.name)


@verb("shove")
def _shove(u, t, d, b, f, src):
    if standing(t) == "back" or not front_holds(t):
        return False
    return put(u, t, "back", f, src)


@verb("pull")
def _pull(u, t, d, b, f, src):
    if not front_holds(t):
        return False
    return put(u, t, "front", f, src)


@verb("hurl")
def _hurl(u, t, d, b, f, src):
    """Into its other rank."""
    if standing(t) == "front" and not front_holds(t):
        return False
    return put(u, t, "back" if standing(t) == "front" else "front", f, src)


@verb("swap")
def _swap(u, t, d, b, f, src):
    """It changes places with one of the back rank, in seat order: it walks back, the other loses nothing and steps home when
    it is back. With nobody behind it is thrown back alone."""
    o = next((e for e in t.team if e.hp > 0 and standing(e) == "back" and may_move(e)), None)
    if standing(t) != "front" or not may_move(t) or (o is None and not front_holds(t)):
        return False
    put(u, t, "back", f, src)
    if o is not None:
        o.at = None if o.rank == "front" else "front"
        if o.at:
            wear(o, "stands in", 99, u, src, for_=t)
        f.tell(u, src, "%s stands in the front rank" % o.name)


@verb("hold", "x")
def _hold(u, t, d, b, f, src):
    """He holds the body before him till his next turn: the next enemy blow at him by another is read against it, for x."""
    if t.hp > 0:
        for th in list(u.things):
            if th.kind == "held":
                ends(th)
        lay(u, Thing("held", u, 1, src, body=t, x=d["x"]), f)
        f.tell(u, src, "he holds %s before him" % t.name)


@verb("pips", "n")
def _pips(u, t, d, b, f, src):
    """So many pips more off a told blow, two a cast at the most."""
    o = M.omen_of(t) if t.hp > 0 else None
    n = min(int(d["n"]), 2 - b.cast.pips) if b.cast is not None else int(d["n"])
    if o is None or o[1]["brace"] <= 0 or n <= 0:
        return
    if b.cast is not None:
        b.cast.pips += n
    o[1]["pips"] -= n
    f.tell(u, src, "%d more off %s's %s" % (n, t.name, o[0][0]["name"]))
    if o[1]["pips"] <= 0:
        break_told(t, o, u, f)


@verb("plate", "n", "max")
def _plate(u, t, d, b, f, src):
    """A plate comes off: its Armour n lower for the fight, his own 1 higher (three at most); max plates an enemy; none left:
    a Buffet."""
    if t.hp <= 0:
        return
    if t.gn.get("plates", 0) >= d["max"]:
        give(u, t, "buffet", 2, f, src)
        return
    t.gn["plates"] = t.gn.get("plates", 0) + 1
    t.gn["bared"] = t.gn.get("bared", 0) + int(d["n"])
    if u.gn.get("plates", 0) < 3:
        u.gn["plates"] = u.gn.get("plates", 0) + 1
    f.count("plate")
    f.tell(u, src, "%s's Armour is %d, his %d" % (t.name, t.armour - t.gn["bared"], u.armour + u.gn["plates"]))


@verb("reap", "x")
def _reap(u, t, d, b, f, src):
    """x of the last wound this enemy dealt goes back to who took it (fallen: the most hurt), once."""
    w = t.gn.pop("wound", None)
    if w is None or w[1] <= 0:
        return
    p = w[0] if w[0].hp > 0 else M.most_hurt(u.team)
    M.mend(u, p, int(w[1] * d["x"] + 0.5))
    f.count("reaped")
    f.tell(u, src, "%s takes %d back (%d)" % (p.name, int(w[1] * d["x"] + 0.5), p.hp))


@verb("steal", "x")
def _steal(u, t, d, b, f, src):
    """He takes the move it shows; it is left with bare hands: x of a plain blow at the same target. A big one keeps it,
    weaker. The stolen move waits for a quick action of his (loot)."""
    it = next(iter(t.intents), None)
    if it is None or t.hp <= 0 or t.gn.get("robbed") is it:
        return
    t.gn["robbed"] = it
    u.gn["loot"] = loot(it[0])
    f.count("stolen")
    f.tell(u, src, "he takes %s's %s" % (t.name, it[0]["name"]))
    o = M.omen_of(t)
    if t.big:
        lose_turn(u, t, f, src, "%s is robbed")
    elif o is not None:
        break_told(t, o, u, f)
    else:
        wear(t, "bare", 99, u, src, x=d["x"])


@verb("disarm", "x")
def _disarm(u, t, d, b, f, src):
    """Its next attack is struck with bare hands: x of a plain blow. A big one's next move is weaker."""
    if t.hp > 0:
        if t.big:
            lose_turn(u, t, f, src, "%s's claws go numb")
        else:
            wear(t, "bare", 99, u, src, x=d["x"])
            f.tell(u, src, "%s's next blow is a weak one" % t.name)


@verb("wild")
def _wild(u, p, d, b, f, src):
    """Till its next turn its rolls are keen, and so are blows at it."""
    wear(p, "wild", 1, u, src)


@verb("trophy")
def _trophy(u, t, d, b, f, src):
    """It fell to him: he wears that creature's trick from the next fight on, one at a time, for the run."""
    if t.name in TROPHIES and u.grown is not None:
        u.grown["trophy"] = t.name
        f.count("trophy")
        f.tell(u, src, "he wears %s" % TROPHIES[t.name]["name"])


@verb("cower")
def _cower(u, t, d, b, f, src):
    """It does nothing at its next turn unless it is hurt first; once a fight each."""
    if t.hp > 0 and not t.gn.get("truce"):
        t.gn["truce"] = True
        t.cower = max(t.cower, 1)
        f.count("truce")
        f.tell(u, src, "%s holds back" % t.name)


@verb("mend", "x", "of", "n", "cleanse")
def _mend(u, p, d, b, f, src):
    """x of what the blow did, or of the hero's own; cleanse: ills it ends as well."""
    if p.hp > 0:
        x = b.dmg if d.get("of", "blow") == "blow" else basis(u, p, d, b)
        restore(u, p, int(d["x"] * x * M.mend_more(u) + 0.5), f, src)
        if "cleanse" in d:
            cleanse(u, p, d["cleanse"], f, src)


def restore(u, p, amt, f, src):
    """A mend that is told: u's, on p."""
    if amt > 0 and p.hp > 0:
        was = p.hp
        M.mend(u, p, amt)
        f.count("mend:" + src, p.hp - was)
        f.tell(u, src, "%s mended (%d)" % (p.name, p.hp))


@verb("shield", "x", "of", "turns", "n")
def _shield(u, p, d, b, f, src):
    if p.hp > 0:
        shield(u, p, d["x"] * basis(u, p, d, b) * M.shield_more(u), int(d["turns"]), f, src)
        f.tell(u, src, "%s is shielded" % p.name)


@verb("mana", "x", "of")
def _mana(u, p, d, b, f, src):
    """x of what the move cost (left out), or of one of the member's own turns of Flow."""
    got = d.get("x", 1.0) * (p.flow if d.get("of") == "flow" else b.cast.paid if b.cast is not None else 0.0)
    if p.hp > 0 and got > 0:
        p.mana = min(p.max_mana, p.mana + got)
        f.tell(u, src, "%s: %d mana back" % (p.name, got))


@verb("owe", "n")
def _owe(u, p, d, b, f, src):
    """A die of n sides on its next roll."""
    if p.hp > 0 and owe(p, int(d["n"])):
        f.tell(u, src, "%s adds a d%d to its next roll" % (p.name, d["n"]))


@verb("keen")
def _keen(u, p, d, b, f, src):
    if p.hp > 0 and not p.anthem:
        p.anthem = True
        f.tell(u, src, "%s's next roll is keen" % p.name)


@verb("flip", "max")
def _flip(u, p, d, b, f, src):
    if p.flips < d.get("max", p.flips_max):
        p.flips += 1
        f.tell(u, src, "%s has a flip back" % p.name)


@verb("side")
def _side(u, p, d, b, f, src):
    if p.hp > 0 and p.sides <= p.sides_max:
        p.sides += 1
        f.tell(u, src, "%s has a sidestep more" % p.name)


@verb("stone")
def _stone(u, p, d, b, f, src):
    if p.gn.get("stones", 0) < 3:
        p.gn["stones"] = p.gn.get("stones", 0) + 1
        f.tell(u, src, "a stone circles him (%d)" % p.gn["stones"])


def cleanse(u, p, which, f, src):
    """Ills taken off a member (clear), told."""
    gone = clear(p, which)
    if gone:
        f.tell(u, src, "%s: %s end%s" % (p.name, " and ".join(gone), "s" if len(gone) == 1 else ""))


@verb("sig", "n")
def _sig(u, p, d, b, f, src):
    if b.skl is not u.sig:
        p.sigc = min(100, p.sigc + int(d["n"]))
        f.tell(u, src, "%s's Signature fills to %d" % (p.name, p.sigc))


@verb("free")
def _free(u, p, d, b, f, src):
    """Its next move that costs mana is free, if this one was paid for."""
    if b.cast is None or b.cast.paid > 0:
        p.gn["next free"] = True
        f.tell(u, src, "%s's next move is free" % p.name)


@verb("scar")
def _scar(u, p, d, b, f, src):
    """The face that hit him is cut into his shield for the fight."""
    cut = u.gn.setdefault("scars", set())
    if b.kept not in cut:
        cut.add(b.kept)
        f.count("scar")
        f.tell(u, src, "a %d is cut into his shield" % b.kept)


@verb("turn_front")
def _turn_front(u, t, d, b, f, src):
    """Its shown blow at one turns to the front-rank hero with the most health."""
    p = max((p for p in M.front(u.team)), key=lambda p: (p.hp, -p.slot), default=None)
    it = next((it for it in t.intents[:1] if it[0]["kind"] == "attack" and it[0]["target"] == "one"), None)
    if t.hp > 0 and p is not None and it is not None and it[1] is not p:
        it[1] = p
        t.goad_by, t.goad_n = p, max(t.goad_n, 1)
        f.tell(u, src, "%s turns to %s" % (t.name, p.name))


@verb("last")
def _last(u, t, d, b, f, src):
    """Its place in the order is behind everyone's for the rest of the fight (behind those nailed there before it); if it has
    not acted yet this round, it acts at the round's end."""
    if t.hp > 0 and "nailed" not in t.worn:
        wear(t, "nailed", 99, u, src)
        f.nailed += 1
        t.order = -100 - f.nailed
        t.gn["late"] = M._CLOCK[0]
        f.count("nailed last")
        f.tell(u, src, "%s acts last from now on" % t.name)


# ---- 9. a blow's hooks, in rules_d20's attack

def blow(att, t, skl, deg, kept, dmg, c, share, face):
    """The reading of a roll on one body, as the rows read it."""
    b = Blow(att, t, skl, deg, kept, dmg, c, main=c is None or id(t) in c.mains, share=share)
    b.full = t.hp >= t.max_hp
    if att.side == 0:
        b.rider = deg == CRIT or (deg == HIT and face >= t.wardn + int(D["RIDER"]) - D["BONUS"]) or (
            deg > MISS and M.weak_to(att, t, skl) > 0)
        if c is not None:
            c.touched.append(t)
            if deg > MISS:
                c.hit.append(t)
                c.landed.append(t) if t not in c.landed else None
                c.grazes += deg == GRAZE
    elif t.side == 0 and deg == MISS:
        b.shut = shut_by(t, kept)
    return b


def before(att, b, f):
    """Read before a hero's damage: (a share more, is a hit a crit). The rows of its move; the fourth beat (BEATS); ice: the
    next hit on who is shut in it is a crit and frees it; a lone shaft: the next ally's blow on its bearer does its share
    more."""
    if att.side != 0:
        return 0.0, False
    more, t = 0.0, b.tgt
    crit = read(att, b, "pre", f)
    if b.deg >= HIT and b.main and att.gn.get("beat") == 4 and not b.cast.free:
        crit = True
        f.count("fourth beat")
        att.gn["beat"] = 0
    if b.deg >= HIT and "frozen" in t.worn:
        w = t.worn.pop("frozen")
        crit = True
        f.count("ice broken")
        f.tell(w["by"], w["src"], "the ice on %s breaks" % t.name)
    for th in things(att.team, "link"):
        if th.other is None and th.body is t and th.by is not att:
            ends(th)
            more = th.x
            f.count("shaft driven in")
            f.tell(th.by, th.src, "the shaft goes deeper into %s" % t.name)
    return more, crit


def land(t, dmg, att, b, f):
    """A blow's damage meets what stands before t. An enemy's at a member: the band's one great shield takes it first; a blow
    the band shares is split into a part for each who stands and "x" the light takes; one whose wounds wait has what would
    reach its health written down instead."""
    had = t.hp
    if t.side == 1 or att.side == 0:
        b.took = lower(t, dmg, att, f)
        b.lost = had - t.hp
        if att.side == 0 and b.deg >= HIT:
            for th in things(att.team, "cast"):     # what waits on this body and is fed by hits (swell)
                if th.body is t and th.s["swell"] and th.s["swell"]["by"] == "hits" and th.amt < th.s["swell"]["max"]:
                    th.amt += 1
                    f.tell(th.by, th.src, "it grows (%d)" % th.amt)
        return
    n = float(dmg)
    for th in things(t.team, "pool"):
        k = min(th.amt, n)
        th.amt -= k
        n -= k
        if k > 0:
            b.ally = th.by
            b.took += k
            f.count("wide shield")
            f.tell(th.by, th.src, "takes %d (%d left)" % (k, th.amt))
        if th.amt <= 0:
            ends(th)
    if n <= 0:
        return
    th = stance(t.team, "shared")
    if th is not None:
        band = [p for p in t.team if p.hp > 0]
        part = n / (len(band) + th.x)
        f.count("shared")
        f.tell(th.by, th.src, "%d is split %d ways" % (n, len(band) + th.x))
        for p in band:
            if p is not t:
                into(p, part, att, b, f)
        n = part
    into(t, n, att, b, f)
    b.lost = had - t.hp


def into(p, n, att, b, f):
    """A blow's damage reaches one member: its shield, then its health, or the wounds that wait."""
    w = p.worn.get("waits")
    if w is not None:
        soak = min(p.shield, n)
        if soak > 0:
            b.took += lower(p, soak, att, f)
        if n - soak >= 0.5:
            w["wounds"].append((att, n - soak))
            f.count("wound waits")
            f.tell(w["by"], w["src"], "%d waits for %s" % (int(n - soak + 0.5), p.name))
    else:
        b.took += lower(p, n, att, f)
        fallen(p, att, f, b)


def brings(b, f):
    """May the move's own status be laid on this body: its target, or a splash that brings it (a splash with a status of its
    own lays that in after); on their front rank alone, if it says so; no second Burn on who has just burst; and nothing a
    member's shield keeps off, nor anything on the striker's own side."""
    s, t = b.skl, b.tgt
    if b.u.side == t.side:
        return False
    if t.side == 0:
        w = max(aegis(t, "stead"), t.worn["waits"]["stead"] if "waits" in t.worn else 0)
        return not (w >= 2 or (w and s["kw"] in ("stagger", "buffet")))
    if not b.main and s.get("splash_kw") != 1:
        return False
    if s.get("kw_on") and standing(t) != s["kw_on"]:
        return False
    return not (b.cast is not None and s["kw"] == "burn" and id(t) in b.cast.unlit)


def missed(att, b, f):
    """A roll that missed a body: the hero's rows of a miss; an enemy's: what the one it was at makes of it (a blank face is no
    miss: nothing answers it)."""
    if att.side == 0:
        read(att, b, "post", f)
    elif b.tgt.side == 0 and not att.gn.get("blank"):
        told_of(att, b, f)


def killed(att, b, f):
    """The body fell to this blow: the rows of a kill, then the fall itself. What sits on its prey dives on; an Onrush counts
    who fell to his own actions (HOT_BLOOD)."""
    b.kill = True
    if att.side == 0:
        b.cast.kills += 1
        att.gn["felled"] = att.gn.get("felled", 0) + (not b.cast.free)
        if D["THINGS"] and (b.deg == CRIT or b.cast.kills > 1):         # (THINGS) for a star on the chest: a crit that kills, or two with one move
            f.count("great hit")
        read(att, b, "kill", f)
        if b.skl["perch"] and b.main:
            f.todo.append(lambda: dive(att, perched(b.skl, b.share), b.tgt, f, b.skl["form"] or b.skl["name"]))
    fallen(b.tgt, att, f, b)


def perched(s, share):
    """What sits on its prey, as big as the blow that brought it there."""
    return s if share == 1.0 else repeat_of(s, share)


def after(att, b, f):
    """What follows a blow that landed, its damage done and the move's own status laid. An enemy's: what the one it struck
    makes of it. A hero's, in this order: a splash's own status; stone fists: a hit Staggers; an arrow stays in the body; the
    rows; what sits on its prey settles; then what the body wears: a lantern mends the
    striker (once a cast), the other end of a link suffers, a quarry calls or pays, a shaft calls lightning."""
    t = b.tgt
    if att.side == 1:
        if t.side == 0:
            told_of(att, b, f)
        return
    c, s = b.cast, b.skl
    first = t not in c.paid_for
    c.paid_for.append(t)
    if not b.main and isinstance(s["splash_kw"], str) and b.deg >= HIT and t.hp > 0 and (b.rider or M.reach(att, s) == "spell"):
        give(att, t, s["splash_kw"], s["turns"], f, s["by"].get("splash_kw", s["name"]))
    if b.deg >= HIT and aegis(att, "brand") and t.hp > 0:
        give(att, t, "stagger", 1, f, att.aegis["src"])
    if last_straw_heals(att) and b.lost > 0:
        restore(att, att, int(b.lost * 0.5 + 0.5), f, card_of(att, "LAST_STRAW"))
    read(att, b, "post", f)
    if M.shoots(att) and M.reach(att, s) == "arrow":
        t.gn["arrows"] = t.gn.get("arrows", 0) + (b.kept if s["read"] == "count" else 1)
    if b.deg >= HIT:
        c.hits += 1
        c.struck.append(t)
    if s["perch"] and b.main and t.hp > 0:
        lay(att, Thing("perch", att, 1, s["form"] or s["name"], body=t, s=perched(s, b.share)), f)
    for th in things(att.team, "lantern") if first and att.hp > 0 else ():
        if th.body is t and th.place is not c:
            f.count("lantern")
            restore(th.by, att, int(th.x * th.by.magic * M.mend_more(th.by) + 0.5), f, th.src)
    for th in things(att.team, "link"):
        o = th.other if th.body is t else th.body if th.other is t else None
        if o is not None and o.hp > 0 and b.lost > 0:
            f.count("link")
            harm(th.by, o, b.lost * th.x, f, th.src, "suffers %d with it", b)
    if first:
        on_quarry(att, t, b, f)
    if b.deg >= HIT:
        for th in things(att.team, "shaft"):
            if th.body is t and th.by is not att:
                ends(th)
                f.todo.append(lambda th=th: lightning(th, f))


def last_straw_heals(u):
    return u.hero and u.gn.get("straw now") and own(u, "LAST_STRAW") >= 2


def lightning(th, f):
    """Lightning on the rank a shaft stands in: x of her Power, storm, one roll read against Ward as a spell."""
    u = th.by
    live = above(u)
    if u.hp <= 0 or not live:
        return
    f.count("lightning")
    f.tell(u, th.src, "lightning on the %s rank" % (row(th.body) if th.body.hp > 0 else th.rank))
    r = standing(th.body) if th.body.hp > 0 else th.rank
    s = plain_move(th.src, mult=th.x * u.power / u.magic, stat="magic", element="storm", target="all", area="rank")
    roll(u, s, [e for e in live if standing(e) == r] or live, 1.0, Cast(u, s, True), f)


def on_quarry(att, t, b, f):
    """A blow of a member's on a quarry, once a move. The pack's: another hero's hit calls her arrow when the move is whole.
    The trail's: whoever lands on it has a turn's Flow back. A crit of anyone's calls a Follow Shot, if she has that
    (FOLLOW_CRIT); a big one's bounty is paid each time its health falls past three quarters, half and a quarter."""
    if t.quarry <= 0 or t.quarry_by is None:
        return
    r, kind = t.opp[t.quarry_by], t.gn.get("mark")
    src = t.gn.get("mark src", "Quarry")
    if kind == "pack" and b.deg >= HIT and att is not r and not b.cast.free and r.hp > 0:
        f.count("pack hunt")
        f.todo.append(lambda: free_blow(f, r, src, 1.0, t) if t.hp > 0 else None)
    elif kind == "trail":
        f.count("trail")
        att.mana = min(att.max_mana, att.mana + att.flow)
        f.tell(r, src, "%s: %d mana back" % (att.name, att.flow))
    elif kind == "bounty" and t.big and att.hero:
        for x in (0.75, 0.5, 0.25):
            if t.hp + b.lost >= x * t.max_hp > t.hp:
                pay_bounty(r, att, f, src)
    if b.deg == CRIT and own(r, "FOLLOW_CRIT") and r.hp > 0 and not (att is r and b.cast.free):
        f.todo.append(lambda: follow(r, t, f, card_of(r, "FOLLOW_CRIT")))


def pay_bounty(r, p, f, src):
    if p.flips < p.flips_max:
        p.flips += 1
        f.count("bounty")
        f.tell(r, src, "%s has a flip back" % p.name)


def mark_falls(t, by, f):
    """A quarry fell: its bounty is paid to the hero who felled it; with MARK_JUMPS its mark goes to the healthiest enemy that
    has none, for the turns it had left, one at the least."""
    if t.quarry <= 0 or t.quarry_by is None:
        return
    r = t.opp[t.quarry_by]
    if t.gn.get("mark") == "bounty" and by is not None and by.side == 0 and by.hero:
        pay_bounty(r, by, f, t.gn.get("mark src", "Quarry"))
    if own(r, "MARK_JUMPS") and r.hp > 0:
        free = [e for e in t.team if e.hp > 0 and e.quarry <= 0]
        if free:
            e = max(free, key=lambda e: (e.hp, -e.slot))
            set_mark(r, e, max(1, t.quarry), t.gn.get("mark"), t.gn.get("mark src", "Quarry"), f)
            f.count("mark jumps")


def set_mark(r, e, turns, kind, src, f):
    e.quarry, e.quarry_by = turns, r.slot
    e.gn["mark"], e.gn["mark src"] = kind, src
    f.tell(r, src, "%s is marked" % e.name)


def follow(r, t, f, src):
    """A Follow Shot called by a card, beside the round's own: a Strike of hers at that enemy, or, if it fell, at the one with
    the least health. With FOLLOW_CHAIN one that kills calls another."""
    live = [e for e in M.cands(r, strike_of(r, True), r.opp) if e.hp > 0]
    if r.hp <= 0 or not live:
        return
    e = t if t is not None and t in live else min(live, key=lambda e: (e.hp, e.slot))
    f.count("follow")
    f.say("  %s: Follow Shot" % r.name)
    free_blow(f, r, src, 1.0, e)
    if e.hp <= 0 and own(r, "FOLLOW_CHAIN"):
        f.todo.append(lambda: follow(r, None, f, src))


def follow_kill(t, by, f):
    """An enemy fell to another hero: a Ranger with FOLLOW_KILLS answers with a Follow Shot, one of the round's."""
    if by is None or by.side != 0 or not by.hero:
        return
    for r in t.opp:
        if r.hp > 0 and r is not by and r.react == "Follow Shot" and own(r, "FOLLOW_KILLS") and r.gn.get("follows", 0) < own(r, "FOLLOW_COUNT"):
            r.followed = follows(r)
            f.todo.append(lambda r=r: follow(r, None, f, card_of(r, "FOLLOW_KILLS")))
            return


def told_of(att, b, f):
    """An enemy's blow at a member of the band, as it makes itself felt there, in this order: the last blow is kept (undo,
    Red Harvest's wound); who was wary dazzles a striker that failed; whoever a shut face saved may answer (the stance), once a
    round; his rows of struck (a hit or a crit) or spared (a graze or a miss), the great shield's owner's too; of one that
    did not hit, the others' rows of ally_spared, in seat order. The enemy the rows are about is the one who struck."""
    t = b.tgt
    if b.deg >= GRAZE:
        t.gn["struck"] = t.gn.get("struck", 0) + 1
        t.gn["last"] = (M._CLOCK[1], b.lost, t.hp + b.lost)
        if b.lost > 0:
            was = att.gn.get("wound")
            if was is None or was[2] != M._CLOCK[1] or b.lost > was[1]:
                att.gn["wound"] = (t, b.lost, M._CLOCK[1])
    if t in f.wary and b.deg < HIT:
        h = f.wary[t]
        if own(h, "WARY") >= 2:
            give(h, att, "dazzle", 2, f, card_of(h, "WARY"))

    def seen(h):
        x = Blow(h, att, b.skl, b.deg, b.kept, b.dmg, ally=t)
        x.took, x.shut, x.lost = b.took, b.shut, b.lost
        return x
    if b.shut is not None and b.shut != "scar":
        th = stance(t.team, "answer")
        if th is not None and t.hero and t.hp > 0 and att.hp > 0 and t.slot not in th.used:
            th.used.add(t.slot)
            f.count("answered")
            f.todo.append(lambda: free_blow(f, t, th.src, 1.0, att))
    if t.hero and t.hp > 0:
        event(t, "struck" if b.deg >= HIT else "spared", seen(t), f)
        if b.deg == GRAZE:
            event(t, "struck", seen(t), f, "shield_took")
    if b.ally is not None and b.ally is not t and b.ally.hp > 0:
        event(b.ally, "struck", seen(b.ally), f, "shield_took")
    for h in t.team if b.deg < HIT else ():
        if h is not t and h is not b.ally and h.hero and h.hp > 0 and h.ev:
            event(h, "ally_spared", seen(h), f)


def echoed(att, t, skl, deg, kept, more, c, f):
    """An Afterglow's blow on a body: with ECHO_KW it lays the spell's status; then a fall is told."""
    b = Blow(att, t, skl, deg, kept, more, c)
    if t.hp > 0 and skl["kw"] and own(att, "ECHO_KW"):
        give(att, t, skl["kw"], skl["turns"], f, card_of(att, "ECHO_KW"))
    if t.hp == 0:
        killed(att, b, f)


def echo_more(att, skl, out, did, c, f):
    """Afterglow on one enemy more, the next in ring order that the spell did not strike (ECHO_MORE): the share of what the
    spell did to the first it struck."""
    if not own(att, "ECHO_MORE"):
        return
    o = next((o for o in out if o[1] > MISS), None)
    if o is None:
        return
    rest = [e for e in ring(o[0], above(att)) if e not in c.landed]
    if rest:
        n = max(1, int(did.get(id(o[0]), o[2]) * echo_share(att) + 0.5))
        lower(rest[0], n, att, f)
        f.count("echo more")
        f.tell(att, card_of(att, "ECHO_MORE"), "%d on %s (%d left)" % (n, rest[0].name, rest[0].hp))
        echoed(att, rest[0], skl, o[1], o[6], n, c, f)


def echo_share(att):
    """What an Afterglow does of the spell: ECHO; in full while she is ablaze."""
    return 1.0 if any(th.kind == "stance" and th.name == "ablaze" for th in att.things) else M.param(att, "ECHO")


def glows(att, skl, out):
    """Does this roll light Afterglow: its face AFTERGLOW or more; ECHO_LOW or less; any face while she is ablaze? (The
    first body's reading; of a die read on both its sides, either.)"""
    return any(k >= M.param(att, "AFTERGLOW") or k <= own(att, "ECHO_LOW") for k in ([o[6] for o in out] if skl["other_side"] else [out[0][6]])) or any(
        th.kind == "stance" and th.name == "ablaze" for th in att.things)


def answers(att, e, name):
    """Does a hero's light answer this mark (PRISM): a Chill (Icebreak) from 1, a Stagger (Topple) from 2?"""
    return e == "light" and att.hero and ((name == "Icebreak" and own(att, "PRISM") >= 1) or (name == "Topple" and own(att, "PRISM") >= 2))


def strike_reacts(att):
    """May this member's plain Strike set off a reaction: stone fists, or light with PRISM 3?"""
    return bool(aegis(att, "brand")) or (att.hero and own(att, "PRISM") >= 3)


def keeps_ill(att, t, rx, f):
    """Does this reaction of his leave the ill it answers (KEEP_ILL)? A Stagger that stays cannot be toppled again until that
    enemy has acted."""
    if not att.hero or not own(att, "KEEP_ILL"):
        return False
    if rx == "Topple":
        wear(t, "toppled", 99, att, "")
    return True


def follows(r):
    """A Follow Shot of the round's is taken: has she had them all (FOLLOW_COUNT)?"""
    r.gn["follows"] = r.gn.get("follows", 0) + 1
    return r.gn["follows"] >= own(r, "FOLLOW_COUNT")


def havened(t, f):
    """In the haven: the first blow at each member each turn that would hit or crit only grazes."""
    th = stance(t.team, "haven")
    if th is None or t.slot in th.used:
        return False
    th.used.add(t.slot)
    f.count("haven")
    return True


def combo(att, t, rx, layer, skl, c, f):
    """A reaction between seats was set off by att on t with layer's mark: his rows of combo."""
    if att.hero and att.hp > 0:
        b = Blow(att, t, skl, cast=c, ally=next((p for p in att.team if p.slot == layer), None))
        event(att, "combo", b, f)


def spent(att, group, f):
    """What weighs on one roll is spent by it: Clumsy, being goaded clumsily; who was wary is so no more (and may answer)."""
    f.wary = {}
    if att.side == 1:
        att.worn.pop("clumsy", None)
        for t in group:
            w = t.worn.pop("wary", None)
            if w is not None:
                f.wary[t] = w["by"]


def slips(att, kept, f):
    """Ice under an enemy's rank: when the die of its attack shows the ice's face or less it slips, and the attack is lost."""
    th = ground_under(att, "ice") if att.side == 1 else None
    if th is None or kept > th.x:
        return False
    f.count("slipped")
    f.tell(th.by, th.src, "%s slips on a %d: its attack is lost" % (att.name, kept))
    return True


def payer(t, att, kept):
    """Whose Payback answers this attack on t: his own, or that of one whose seat is beside his (PAYBACK_BESIDE)."""
    for h in [t] + [h for h in t.team if h is not t and abs(h.slot - t.slot) == 1]:
        if (h.react == "Payback" and h.hp > 0 and h.gn.get("paid", 0) < own(h, "PAYBACK_COUNT") and kept <= M.param(h, "PAYBACK")
                and (h is t or own(h, "PAYBACK_BESIDE"))):
            return h
    return None


def payback(h, att, f):
    """A Payback, when the attack is done: his Strike at the attacker, or his Heavy Blow in the form it has (PAYBACK_HEAVY),
    thrown into either rank with PAYBACK_REACH."""
    if h.hp <= 0 or att.hp <= 0:
        return
    s = strike_of(h, True)
    x = {"reach": "thrown"} if own(h, "PAYBACK_REACH") else None
    if att not in M.cands(h, dict(s, **(x or {})), h.opp):
        return
    h.gn["paid"] = h.gn.get("paid", 0) + 1
    f.res["re"]["payback"] += 1
    f.say("  %s: Payback" % h.name)
    f.todo.append(lambda: free_blow(f, h, "Payback", 1.0, att, "Heavy Blow" if M.param(h, "PAYBACK_HEAVY") else "Strike", x))


def vigil(h, t, att, f):
    """A Vigil has answered: so many a round (VIGIL_COUNT); with WARY 3 who it mended is wary; its rows of react."""
    h.gn["vigils"] = h.gn.get("vigils", 0) + 1
    h.vigiled = h.gn["vigils"] >= own(h, "VIGIL_COUNT")
    if own(h, "WARY") >= 3:
        warn(h, t, f)
    event(h, "react", Blow(h, att, ally=t), f)


def warn(u, p, f):
    """Whoever strikes next at this ally, till its own next turn, is Clumsy."""
    if p.hp > 0:
        wear(p, "wary", 1, u, card_of(u, "WARY"))
        f.tell(u, card_of(u, "WARY"), "%s is warned" % p.name)


def reacted(u, b, f):
    """A reaction of u's has fired (a Step In that covers a roll): its rows of react."""
    if u.hp > 0:
        event(u, "react", b, f)


def stepped(t, att, f):
    """A member stepped out of a heavy blow: its rows of sidestep; hers with LIGHT_FEET 2: nobody aims at her till her next
    turn, and shown blows at her go elsewhere."""
    if t.hero:
        event(t, "sidestep", Blow(t, att), f)
        if own(t, "LIGHT_FEET") >= 2 and t.worn.get("unseen", {}).get("turns", 0) < 99:
            wear(t, "unseen", 1, t, card_of(t, "LIGHT_FEET"))
            f.tell(t, card_of(t, "LIGHT_FEET"), "nobody aims at %s" % t.name)


def saver(t):
    """Who gives the sidestep a heavy blow at t may use: a loose stone of its own, its own sidestep, or that of one with
    LIGHT_FEET 3 whose seat is beside it. (who, what) or None."""
    if t.gn.get("stones", 0) > 0:
        return t, "stone"
    if t.sides > 0:
        return t, "side"
    for h in t.team or ():
        if h is not t and h.hero and h.hp > 0 and h.sides > 0 and abs(h.slot - t.slot) == 1 and own(h, "LIGHT_FEET") >= 3:
            return h, "side"
    return None


def saves(t, att, f):
    """A heavy blow at t grazes instead: what gave it is used up."""
    h, what = saver(t)
    if what == "stone":
        t.gn["stones"] -= 1
        f.count("stone broken")
        f.say("    a stone breaks before %s (%d left)" % (t.name, t.gn["stones"]))
        f.todo.append(lambda: event(t, "stone", Blow(t, att), f))
    else:
        h.sides -= 1
        f.todo.append(lambda: stepped(h, att, f))


# ---- 10. turns, and what an enemy's move meets on its way

def fight_starts(f):
    """Before the order is rolled: what heroes bring into a fight. Loose stones; flips for this fight; gold faces fade unless
    they last till a camp."""
    for u in f.party:
        if u.hero and u.grown is not None:
            u.gn["stones"] = min(3, own(u, "STONES"))
            u.flips = min(u.flips, u.flips_max) + own(u, "FLIP_FREE")
            if own(u, "GOLD") < 3:
                u.gold = []


def opens(f):
    """The first round is about to be played, the enemies' moves shown: the healthiest enemy is marked for whoever starts a
    fight with a quarry (MARK_OPENS); a free Strike at the healthiest for whoever opens with one (OPENING)."""
    for u in f.party:
        if u.hero and u.hp > 0 and u.grown is not None:
            live = [e for e in f.foes if e.hp > 0]
            if not live:
                return
            e = max(live, key=lambda e: (e.hp, -e.slot))
            if own(u, "MARK_OPENS"):
                s = next((k for k in u.kit if k["kind"] == "mark"), None)
                if s is not None:
                    set_mark(u, e, int(s["turns"]), s["mark"], s["form"] or s["name"], f)
            if own(u, "OPENING"):
                free_blow(f, u, card_of(u, "OPENING"), 1.0, e)
                whole(f)


def round_starts(f):
    """What counts once a round starts again."""
    for p in f.party:
        for k in ("paid", "vigils", "follows"):
            p.gn.pop(k, None)
        for th in p.things:
            if th.kind == "stance":
                th.used = set()


def late(u):
    """Has this body been nailed to the end of the order in this round, its turn still to come? Asked once."""
    return u.gn.pop("late", None) == M._CLOCK[0]


def upkeep_before(u, f):
    """Before a unit's upkeep. Its Burn and its shield are kept in mind, so that who burns to death can pass its Burn on and
    what is left of a shield can mend. Then the ground: fire burns an enemy that stands in it, light sears it, or mends an ally
    that stands in it, by ground_x of the caster's Magic, with no roll."""
    u.gn["burn0"], u.gn["shield0"] = u.burn_t, u.shield
    for kind in ("fire", "light"):
        th = ground_under(u, kind)
        if th is None or u.hp <= 0:
            continue
        f.count("ground:" + kind)
        amt = th.x * th.by.magic * (th.by.out if u.side == 1 else M.mend_more(th.by))
        if u.side == 1:
            harm(th.by, u, natured(u, amt, kind), f, th.src, "stands in the %s: takes %%d" % kind)
        else:
            restore(th.by, u, int(amt + 0.5), f, th.src)


def turn_starts(u, f):
    """A unit's turn starts, its upkeep done. In this order: its fall by a Burn is told; who laid a Burn that bit has its rows
    of bite; a shield that has run out ends; its marks count down; a shield that grows, grows; then, a hero's: what it has
    laid, each thing in the order laid; its rows of turn; what waited for these happens."""
    burnt = u.gn.get("burn0", 0) > 0
    if D["THINGS"] and u.hp <= 0 and u.hero:                    # (THINGS) a Burn that would fell him: this turn is the one more he has
        T.catches(u, f, True)
    if burnt and u.side == 1 and u.burn_by is not None:
        h = u.opp[u.burn_by] if u.burn_by < len(u.opp) else None
        if h is not None and h.hero and h.hp > 0:
            event(h, "bite", Blow(h, u, None, dmg=max(1, int(u.burn_d + 0.5))), f)
    if u.hp <= 0:
        fallen(u, u.killer or (u.opp[u.burn_by] if burnt and u.side == 1 and u.burn_by is not None and u.burn_by < len(u.opp) else None), f)
        whole(f)
        return
    u.gn.pop("burn0", None)
    if u.aegis is not None and u.shield <= 0.0:
        shield_ends(u, False, u.gn.get("shield0", 0.0), f)
    for name in list(u.worn):
        w = u.worn[name]
        if w["turns"] < 99:
            w["turns"] -= 1
            if w["turns"] <= 0:
                del u.worn[name]
    if aegis(u, "grow"):
        most = u.aegis["grow_max"] * u.max_hp
        if u.shield < most:
            u.shield = min(most, u.shield + u.aegis["grow"] * u.max_hp)
            f.tell(u.aegis["by"], u.aegis["src"], "%s's stone grows (%d)" % (u.name, u.shield))
    if u.hero:
        seen = u.gn.get("seen", ({}, {}))
        u.gn["seen"] = (seen[1], {e.slot: e.hp for e in u.opp})     # their health at the start of his last turn, and of this one
        if D["THINGS"] and own(u, "SPARKS"):
            T.spark(u, f)
        run_things(u, f)
        if u.hp > 0:
            event(u, "turn", Blow(u, None), f)
    whole(f)


def run_things(u, f):
    """What a hero has laid, as its turn starts, each in the order laid, a turn less for each: a cast that is due lands (a
    lasting one lands every turn; a mend finds the most hurt again); an open die climbs; a beast strikes; what sits on its prey
    goes; a shaft nobody struck calls its lightning; a wall that loses rows, loses them; a banner's
    die grows. What has no turns left ends."""
    for th in list(u.things):
        if th not in u.things or u.hp <= 0 or not any(e.hp > 0 for e in u.opp):
            continue
        th.turns -= 1
        k = th.kind
        if k == "cast" and (th.n == 0 or th.turns <= 0):    # n 0: every turn; 1: once, when its turns are over
            if th.turns <= 0:
                ends(th)
            if th.s["kind"] == "heal":
                visit(u, th, f)
            else:
                lands(u, th, f)
        elif k == "coil":
            uncoil(u, th, f)
        elif k == "beast":
            strikes(th, f)
        elif k == "perch":
            ends(th)
            continue
        elif k == "shaft":
            ends(th)
            lightning(th, f)
        elif k == "shut" and th.used:
            th.n = th.used.pop(0)
        elif k == "banner" and th.turns > 0:
            th.n += 2
            f.tell(u, th.src, "the banner lends a d%d" % th.n)
        if th.turns <= 0 and th in u.things:
            ends(th)
            if k == "shut" and th.x:                        # the wall falls on their front rank
                f.count("crash")
                for e in M.front(u.opp):
                    harm(u, e, th.x * u.max_hp, f, th.src)
            if k == "stance" and th.name == "away":
                u.at = None
                f.tell(u, th.src, "he runs home")
            f.tell(u, th.src, "%s over" % k)


def visit(u, th, f):
    """A mend that comes again: on whoever is most hurt now."""
    p = M.most_hurt(u.team)
    f.count("visit")
    mend_on(u, th.s, p, u.magic * th.s["mult"] * M.mend_more(u), f, th.src)


def strikes(th, f):
    """A beast beside the band strikes the enemy with the least health it reaches: a roll of its owner's."""
    u = th.by
    if th.s is None:
        befriend(th, f)
    s = th.s
    if s is None:
        return
    pool = [e for e in M.cands(u, s, u.opp) if e.hp > 0]
    if pool:
        f.count("beast")
        f.tell(u, th.src, "the %s strikes" % th.name)
        roll(u, s, [min(pool, key=lambda e: (e.hp, e.slot))], 1.0, Cast(u, s, True), f)


def turn_ends(u, f):
    """A hero's turn is over: blows the band took are counted afresh for it; wounds that wait on an ally of its choosing come
    due (waits); marks that last till now go."""
    for p in u.team:
        w = p.worn.get("waits")
        if w is not None and w["by"] is u:
            w["left"] -= 1
            if w["left"] <= 0:
                settle(u, p, f)
        p.gn.setdefault("struck by", {})[u.slot] = p.gn.get("struck", 0)
    u.gn["ended"] = M._CLOCK[1]
    whole(f)
    if D["THINGS"]:
        T.burns_down(u, f, True)


def settle(u, p, f):
    """The wounds that waited on an ally land together at their share, with no roll; those whose maker has fallen are struck
    off. With a card's layers: if none was written down it is mended by 0.8 of her Magic (leftover); if some landed, the most
    hurt other gets a plain ward of 0.8 (wander)."""
    w = p.worn.pop("waits")
    due = sum(x for e, x in w["wounds"] if e.hp > 0)
    gone = sum(1 for e, x in w["wounds"] if e.hp <= 0)
    f.count("wounds struck off", gone)
    if due > 0 and p.hp > 0:
        n = max(1, int(due * w["x"] + 0.5))
        f.count("wounds landed")
        lower(p, n, None, f)
        f.tell(u, w["src"], "%d lands on %s (%d left)" % (n, p.name, p.hp))
        fallen(p, None, f)
        o = M.most_hurt([x for x in u.team if x is not p]) if w["wander"] else None
        if o is not None:
            shield(u, o, 0.8 * u.magic * M.shield_more(u), 2, f, w["src"])
            f.tell(u, w["src"], "%s is shielded" % o.name)
    elif not w["wounds"] and w["leftover"]:
        restore(u, p, int(0.8 * u.magic * M.mend_more(u) + 0.5), f, w["src"])
    else:
        f.tell(u, w["src"], "%s's wounds are gone" % p.name)


def holds_back(e, f):
    """An enemy's action before its move. (It acts: one toppled may be toppled again.) Who keeps watch shoots it first (a hit or a crit: this move can only graze). Shut in
    ice, it loses the action and is free. Out of its rank, it walks back, and is not moved again for two of its turns. Its
    shown move waits. True if the action is spent."""
    e.worn.pop("toppled", None)
    for th in things(e.opp, "watch"):
        if e.slot not in th.used and e.hp > 0:
            th.used.add(e.slot)
            c = Cast(th.by, th.s, True)
            f.count("watch")
            f.tell(th.by, th.src, "%s moves" % e.name)
            roll(th.by, th.s, [e], 1.0, c, f)
            if c.hits and e.hp > 0:
                wear(e, "pinned", 99, th.by, th.src)
            whole(f)
    if e.hp <= 0:
        return True
    if "frozen" in e.worn and not e.big:
        w = e.worn.pop("frozen")
        f.count("frozen")
        f.res["tr"]["held"] += 1
        f.tell(w["by"], w["src"], "%s is shut in ice: its turn is lost" % e.name)
        return True
    if walks(e):
        wear(e, "braced", K["STEADY_TURNS"] + 1, e, "")
        f.count("walked")
        f.res["tr"]["held"] += 1
        f.say("  %s walks back to the %s rank" % (e.name, e.rank))
        home(e, f)
        return True
    return False


def comes_to_nothing(e, skl, gone, f):
    """Is the move an enemy is about to make lost: broken in a contest, hushed (a spell, an arrow, a mend, a told blow), or a
    blade's while it floats? The marks that last one action are spent by it, whether it still had a move to lose or not
    (gone: a told blow that was broken, or that it winds up a turn more)."""
    if not e.worn:
        return False
    void, hush, float_ = (e.worn.pop(k, None) for k in ("void", "hush", "float"))
    if gone:
        return False
    w = void or (hush if hush and (skl["omen"] or skl["kind"] in ("heal", "chant") or M.reach(e, skl) != "melee") else None) or (
        float_ if float_ and skl["kind"] == "attack" and M.reach(e, skl) == "melee" else None)
    if w is None:
        return False
    f.count("move lost")
    f.tell(w["by"], w["src"], "%s's %s comes to nothing" % (e.name, skl["name"]))
    return True


def acted(e):
    """An enemy's action is over: what weighed on this one goes."""
    if e.worn:
        e.worn.pop("pinned", None)


def hidden(p):
    """Is this member out of the enemies' sight: in a veiled rank, while somebody else can be seen?"""
    th = stance(p.team, "veil")
    return th is not None and standing(p) == th.rank and any(x.hp > 0 and standing(x) != th.rank for x in p.team)


def in_sight(party, p):
    """May an enemy aim at this member: not hidden, and not unseen while another stands?"""
    return not hidden(p) and not ("unseen" in p.worn and any(x is not p and x.hp > 0 and not hidden(x) and "unseen" not in x.worn for x in party))


def seen_only(party):
    """Those an enemy may aim at: the band without who is hidden or unseen, or all of it if that leaves nobody."""
    return [p for p in party if p.hp <= 0 or in_sight(party, p)] if any(u.things or u.worn for u in party) else party


def on_its_way(e, skl, tg, f):
    """What an enemy's attack meets before it is rolled: the move, the bodies it is rolled against, their shares (None: all
    1); or None if it comes to nothing. In this order: bare hands (a plain blow at its share); turned on its own side; a veil
    (a blow aimed at one it hides strikes at nothing; a big one's, and any at one nobody may aim at, turns to who else can be
    seen and draws most, and is Clumsy); a pit before the band, for the first blade that charges; one who takes every blow; a
    held body; a wall of stone before the front rank."""
    if "bare" in e.worn:
        w = e.worn.pop("bare")
        skl = plain_move(skl["name"], mult=w["x"], stat=skl["stat"], reach="thrown" if M.reach(e, skl) != "melee" else None)
        tg = tg[:1]
        f.count("bare hands")
        f.tell(w["by"], w["src"], "%s strikes with bare hands" % e.name)
    if "turncoat" in e.worn:
        w = e.worn.pop("turncoat")
        own_ = [x for x in e.team if x.hp > 0 and x is not e and not (D["FOES"] and x.at == "under")]
        near = [x for x in own_ if standing(x) == standing(e)] or own_ or [e]
        f.count("turned")
        t = near if skl["target"] == "all" else [min(near, key=lambda x: (x.hp / float(x.max_hp), x.slot))]
        f.tell(w["by"], w["src"], "%s turns on %s" % (e.name, " and ".join(x.name for x in t)))
        return dict(skl, omen=False), t, {id(x): w["x"] for x in t}
    band, melee = e.opp, M.reach(e, skl) == "melee"
    if skl["target"] == "one" and hidden(tg[0]) and tg[0].taunt <= 0 and not e.big:
        th = stance(band, "veil")
        f.count("lost in the mist")
        f.tell(th.by, th.src, "%s strikes at nothing" % e.name)
        return None
    if skl["target"] == "one" and not in_sight(band, tg[0]) and tg[0].taunt <= 0:
        pool = [p for p in band if p.hp > 0 and in_sight(band, p)]
        pool = [p for p in pool if not melee or M.in_front(p)] or pool
        tg = [max(pool, key=lambda p: (p.threat * (2.0 if p.guard else 1.0), -p.slot))]
        f.count("led astray")
        f.say("    %s cannot see its prey and turns to %s" % (e.name, tg[0].name))
        wear(e, "clumsy", 99, tg[0], "")
    elif skl["target"] == "all":
        tg = [p for p in tg if not hidden(p)] or [p for p in band if p.hp > 0 and not hidden(p)]
    if melee and not skl["leap"]:
        for th in things(band, "snare"):
            ends(th)
            f.count("sprung")
            f.tell(th.by, th.src, "%s falls in" % e.name)
            harm(th.by, e, th.x * th.by.power * th.by.out, f, th.src)
            event(th.by, "sprung", Blow(th.by, e), f)
            if e.big and e.hp > 0:
                e.topcut = D["TOPPLE_BOSS"]
            else:
                return None
    th = stance(band, "behind_me")
    one = th.by if th is not None else None
    if one is None and skl["target"] == "all" and not skl["omen"] and (skl["area"] or melee):
        one = next((p for p in band if p.hp > 0 and p.taunt > 0 and p.hero and own(p, "TAUNT_RANKS")), None)
    if one is not None and one.hp > 0 and tg != [one]:
        f.count("behind him")
        f.say("    %s takes %s's blow alone" % (one.name, e.name))
        tg = [one]
    shares = None
    for th in things(band, "held"):
        if th.by in tg and th.body is not e:
            ends(th)
            f.count("held body")
            f.tell(th.by, th.src, "%s stands in the way" % th.body.name)
            tg = [th.body if p is th.by else p for p in tg]
            shares = {id(th.body): th.x}
    if melee and not skl["leap"] and any(standing(p) == "front" for p in tg):
        for th in things(band, "wall"):
            n = th.n
            th.n -= th.n if e.big else 1
            f.count("walled")
            f.tell(th.by, th.src, "takes %s's %s (%d left)" % (e.name, skl["name"], th.n))
            if th.n <= 0:
                ends(th)
            if not e.big:
                return None
            shares = {id(p): 0.5 for p in tg}
    return skl, tg, shares


def enemy_blow(e, tg, skl, rng, log, res):
    """An enemy's attack: its barbs bite as it begins; what it meets on its way; its roll; then what was called by it, the
    marks that last one attack go, and who was brought low may act at once (LAST_STRAW)."""
    f = field(e, rng, log, res)
    w = e.worn.get("barb")
    if w is not None:
        for _ in range(w["n"]):
            if e.hp > 0:
                f.count("barb")
                harm(w["by"], e, w["x"] * w["by"].power * w["by"].out, f, w["src"], "bleeds for %d")
        w["left"] -= 1
        if w["left"] <= 0:
            e.worn.pop("barb", None)
        whole(f)
        if e.hp <= 0:
            return
    was = {id(p): p.hp / float(p.max_hp) for p in e.opp}
    got = on_its_way(e, skl, tg, f)
    if got is not None and e.hp > 0:
        c = None
        if got[2] is not None:
            c = Cast(e, got[0])
            c.shares, c.mains = got[2], {id(t) for t in got[1]}
        M.attack(e, got[1], got[0], rng, log, res, cast=c)
    whole(f)
    if skl["target"] == "one":
        e.worn.pop("goaded", None)
    for p in e.opp:
        if p.hero and p.hp > 0 and p.grown is not None:
            last_straw(p, was[id(p)], f)
    whole(f)


def last_straw(p, was, f):
    """Once a fight, an attack that brings him under half his health and leaves him standing: he acts at once, no mana
    flowing in (LAST_RUSH: twice); from step 3 once more, under a fifth."""
    w, now = own(p, "LAST_STRAW"), p.hp / float(p.max_hp)
    for k, x in (("straw", 0.5), ("straw2", 0.2)):
        if w >= (1 if k == "straw" else 3) and not p.gn.get(k) and now < x <= was:
            p.gn[k] = True
            f.count("last straw")
            f.tell(p, card_of(p, "LAST_STRAW"), "he acts at once")
            f.todo.append(lambda: act_now(p, 2 if own(p, "LAST_RUSH") else 1, f))
            return


def act_now(p, n, f, sip=True):
    """A member takes its action out of its turn, n times, with a quick action before the first (sip; (THINGS) or without)."""
    p.gn["straw now"] = True
    felled = p.gn.get("felled", 0)
    p.gn["rushing"] = bool(own(p, "LAST_RUSH"))
    i = 0
    while i < n and p.hp > 0 and any(e.hp > 0 for e in p.opp):
        M._CLOCK[1] += 1
        key = M.act(p, f.party, f.foes, f.rng, f.state, f.log, f.res, i > 0 or not sip)
        if D["FOES"]:
            M.F.moved(p, key[0])
        i += 1
        if p.gn["rushing"]:
            n += more_actions(p, felled)
            felled = p.gn.get("felled", 0)
    p.gn["straw now"] = p.gn["rushing"] = False


def more_actions(u, felled):
    """Hot Blood, in the turn of an Onrush: an enemy felled by his own action since the count before gives the use back (once a
    turn), from step 2 a third action (once), from step 3 one for each such action."""
    w = own(u, "HOT_BLOOD")
    if not w or u.gn.get("felled", 0) <= felled:
        return 0
    first = u.gn.get("hot") != M._CLOCK[1]
    u.gn["hot"] = M._CLOCK[1]
    if first and u.cp and u.cp_uses < u.cp_max:
        u.cp_uses += 1
        u.f.count("hot blood")
        u.f.tell(u, card_of(u, "HOT_BLOOD"), "the Onrush is not used up")
    if w >= 3 or (w == 2 and first):
        u.f.tell(u, card_of(u, "HOT_BLOOD"), "one more action")
        return 1
    return 0


def hasty(e, u, x, f, src):
    """Called out: it strikes at once at the one who called it, a hasty blow of x of its Power (a caster's of its Magic,
    against Ward), Clumsy, no status; that was its next action, and the move it showed waits."""
    if e.hp <= 0 or u.hp <= 0 or e.skip > 0 or e.cower > 0 or "frozen" in e.worn or M.omen_of(e) is not None:
        return
    magic = e.magic > e.power
    s = plain_move("Hasty Blow", mult=x, stat="magic" if magic else "power", reach=None if magic else "thrown")
    f.count("provoked")
    f.tell(u, src, "%s comes at him" % e.name)
    e.worn["clumsy"] = dict(turns=99, by=u, src=src)
    enemy_blow(e, [u], s, f.rng, f.log, f.res)
    if e.hp > 0:
        e.skip = max(e.skip, 1)


# ---- 11. a hero's moves on the band, the quick action, the class powers

def move_cost(u, s, c):
    """What a move costs a hero with growth: nothing for a stolen or a freed one; half after a Strike (BEATS 2)."""
    if s.get("free_use") or (c > 0 and u.gn.get("next free")):
        return 0
    if c > 0 and own(u, "BEATS") >= 2 and u.gn.get("did") == "Strike" and s is not u.sig:
        return c // 2
    return c


def blood_price(u, c):
    """The health a move costs with the mana she has: half a point for each point of mana missing, rounded up; None if she
    may not (OVERDRAW: once a fight, then always; never her last point)."""
    w = own(u, "OVERDRAW")
    if c <= u.mana or not w or (w < 2 and u.gn.get("overdrawn")):
        return None
    hp = int((c - u.mana) / 2.0 + 0.999)
    return hp if u.hp > hp else None


def pay(u, s, f):
    """A move is paid for: its mana, or what is missing of it in health. What it cost, in mana."""
    c = M.cost_of(u, s)
    hp = blood_price(u, c)
    if c > 0:
        u.gn.pop("next free", None)
    elif u.gn.get("next free") and M.sparam(u, s, "cost") > 0:
        u.gn.pop("next free", None)
        f.count("freed")
    if hp is None:
        u.mana -= c
        return float(c)
    u.mana, u.hp = 0.0, u.hp - hp
    u.gn["overdrawn"] = True
    f.count("overdraw")
    f.tell(u, card_of(u, "OVERDRAW"), "%d health for the mana missing (%d left)" % (hp, u.hp))
    if own(u, "OVERDRAW") >= 3:
        u.anthem = True
    if own(u, "STONE_BLOOD"):
        u.shield, u.shield_t = u.shield + own(u, "STONE_BLOOD") * hp, max(u.shield_t, 2)
        f.tell(u, card_of(u, "STONE_BLOOD"), "a shield of %d stands round her" % u.shield)
    return float(c)


def play(u, s, tgt, used, f):
    """A hero's action as growth has it: what it costs, the move, and what waited for it to be whole."""
    if s is u.sig:
        u.sigc = -K["SIG_PER_ACTION"]
    f.count("cast:" + (s["form"] or s["name"]))
    paid = pay(u, s, f)
    if s["name"] == "Strike":
        u.mana = min(u.max_mana, u.mana + K["STRIKE_FLOW"] * u.flow * M.ustat(u, "flow", 1.0) * D["STRIKE_FLOW_BY"].get(u.name, 1.0))
    beats(u, s, M.sparam(u, s, "cost") > 0, f)
    if D["THINGS"]:
        T.uses(u, s, f)
    if s["kind"] == "attack":
        t0 = tgt[0] if isinstance(tgt, list) else tgt
        if not used and u.cp == "Steady" and u.cp_uses > 0 and not s["later"] and M.steady_pays(u, s, t0):
            u.cp_uses -= 1                  # Steady: quick, this turn's shot keeps the higher of two
            u.steadied = True
            f.res["st"]["steady"] = f.res["st"].get("steady", 0) + 1
            f.say("  %s: Steady" % u.name)
        in_a_row(u, s, t0 if not isinstance(tgt, list) else None)
        c = cast(u, s, tgt, f, paid)
        both_dice(u, s, t0, c, f)
        u.steadied = False
        next_time(u, s, c, f)
        if s["name"] == "Strike" and own(u, "BEATS") and u.gn.get("before") == "spell" and any(e.hp > 0 for e in u.opp):
            f.tell(u, card_of(u, "BEATS"), "the Strike swings again")
            roll(u, s, targets_at(u, s, ("body", t0)), 0.5, Cast(u, s, True), f)
    else:
        play_support(u, s, tgt, f, paid)
    if D["THINGS"]:
        T.spell(u, s, f)
    whole(f)


def beats(u, s, paid, f):
    """The rhythm of Strike and spell (BEATS): what he did before, and from step 3 the count of actions each of another kind
    than the last; his Signature breaks it."""
    if not own(u, "BEATS"):
        return
    now = None if s is u.sig else "Strike" if s["name"] == "Strike" else "spell"
    u.gn["before"] = u.gn.get("did")
    if own(u, "BEATS") >= 3:
        u.gn["beat"] = 0 if now is None else u.gn.get("beat", 0) % 4 + 1 if now != u.gn["before"] else 1
    u.gn["did"] = now if now != "spell" or paid else None


def out_of_step(u):
    """A Guard breaks the rhythm; (THINGS) and it loads what must be loaded."""
    u.gn["did"], u.gn["before"], u.gn["beat"] = None, None, 0
    if D["THINGS"]:
        T.loads(u, u.f)


def in_a_row(u, s, t):
    """Rings on an enemy: one for each use in a row of a move that counts them at the same body, three at the most; another
    body wipes them; his other moves leave them."""
    if s["rings"]:
        if u.gn.get("ringed") is not t:
            u.gn["ringed"], u.gn["rings"] = t, 0
        u.gn["next ring"] = True


def faces(att, tgt, skl):
    """So many faces lower this move's crit starts: for its rings on this body."""
    if skl is None or att.side != 0:
        return 0
    return skl["rings"] * att.gn.get("rings", 0) if skl.get("rings") and att.gn.get("ringed") is tgt else 0


def both_dice(u, s, t, c, f):
    """The die she did not keep flies as an arrow of its own, for half, at the same enemy (BOTH_DICE: on Steady; then on any
    two dice; if both arrows hit, Steady's use comes back, once a turn). It is the shot as it was cast: with a borrowed light."""
    w = own(u, "BOTH_DICE")
    if s["rings"] and u.gn.pop("next ring", None):
        u.gn["rings"] = min(3, u.gn.get("rings", 0) + 1)
    if not w or c is None or c.other is None or c.rolls != 1 or not (u.steadied or w >= 2) or s["kind"] != "attack":
        return
    tg = targets_at(u, s, c.place) if c.place else []
    if not tg or M.reach(u, s) != "arrow":
        return
    f.count("both dice")
    f.tell(u, card_of(u, "BOTH_DICE"), "the %d flies too" % c.other)
    c2 = Cast(u, c.s, True)
    c2.die = c.other
    roll(u, dict(c.s, splash=0.0, rows=[], _at={}), tg[:1], 0.5, c2, f)
    if w >= 3 and u.steadied and c.hits and c2.hits and u.cp_uses < u.cp_max:
        u.cp_uses += 1
        f.tell(u, card_of(u, "BOTH_DICE"), "Steady is ready again")


def next_time(u, s, c, f):
    """A shot that hit nobody gives its mana back; then her next shot is keen; then a graze counts as a miss (NEXT_TIME)."""
    w = own(u, "NEXT_TIME")
    if not w or c is None or c.rolls == 0 or M.reach(u, s) != "arrow" or c.hits or (c.grazes and w < 3):
        return
    f.count("next time")
    if c.paid:
        u.mana = min(u.max_mana, u.mana + c.paid)
        f.tell(u, card_of(u, "NEXT_TIME"), "%d mana back" % c.paid)
    if w >= 2:
        u.anthem = True


def quick(u, party, foes, state, used, f):
    """A turn has one quick action, taken before the action: today's (a potion, a quick class power), or, if none of those
    was, in this order: a move he stole; Daybreak, when it is quick; a potion thrown; a move with a quick use left this fight,
    if it is worth its mana. The simulated player's. Returns whether the quick action is spent."""
    if used or u.numb > 0:
        return used
    s = u.gn.get("loot")
    if s is not None:
        v, tgt = best_attack(u, s, foes) if s["kind"] == "attack" else support_worth(u, s, party, foes)
        if v > 0:
            u.gn.pop("loot")
            f.count("loot used")
            f.say("  %s strikes with the stolen %s" % (u.name, s["name"]))
            cast(u, s, tgt, f) if s["kind"] == "attack" else play_support(u, s, tgt, f)
            whole(f)
            return True
    if own(u, "DAWN_QUICK") and u.cp == "Daybreak" and u.cp_uses > 0:
        v, tgt = dawn_worth(u, party, foes)
        if v > 0.4 * u.magic:
            u.cp_uses -= 1
            u.dawned = True
            f.res["power"]["Daybreak"] += 1
            daybreak(u, tgt, f)
            return True
    if throw_potion(u, party, foes, state, f):
        return True
    for s in u.kit:
        k = ("quick", s["name"])
        if s["quick"] and u.gn.get(k, 0) < s["quick"] and M.cost_of(u, s) <= u.mana and s["kind"] != "attack":
            v, tgt = support_worth(u, s, party, foes)
            if v >= mana_worth(u, M.cost_of(u, s), foes) * M.cost_of(u, s):
                u.gn[k] = u.gn.get(k, 0) + 1
                f.count("quick:" + (s["form"] or s["name"]))
                play_support(u, s, tgt, f, pay(u, s, f))
                if own(u, "QUICK_SELF") and s["kind"] == "shield" and tgt is not u:
                    shield(u, u, 0.5 * u.magic * s["mult"] * M.shield_more(u), int(s["turns"]), f, s["form"] or s["name"], s)
                if D["THINGS"]:
                    T.spell(u, s, f)
                whole(f)
                return True
    return False


QUICK_WORTH = 0.8                   # the least a quick use is worth to it for each point of mana


def mana_worth(u, c, foes):
    """What a point of mana is worth to the simulated player just now: QUICK_WORTH, or, when what is left would not pay for
    its best attack, what that attack does more than a Strike for each point of its cost."""
    paid = [s for s in u.kit if s["kind"] == "attack" and 0 < s["cost"] <= u.mana]
    if not paid:
        return QUICK_WORTH
    v, s = max(((best_attack(u, s, foes)[0], s) for s in paid), key=lambda x: x[0])
    if u.mana - c >= s["cost"]:
        return QUICK_WORTH
    return max(QUICK_WORTH, (v - best_attack(u, u.kit[0], foes)[0]) / s["cost"])


def throw_potion(u, party, foes, state, f):
    """A potion of the band's thrown at an ally under four tenths of its health; from step 2 at an enemy it would fell (one
    roll against Ward, light, POTION of her own full health on a hit); from step 3 the first each fight is not spent."""
    w = own(u, "THROW_POTION")
    free = w >= 3 and not u.gn.get("threw")
    if not w or (state["potions"] <= 0 and not free):
        return False
    low = [p for p in party if 0 < p.hp < K["QUICK_BELOW"] * p.max_hp and p is not u]
    s = plain_move("Potion", stat="magic", element="light", mult=K["POTION"] * u.max_hp / u.magic / u.out)
    prey = [e for e in M.cands(u, s, foes) if e.hp > 0 and w >= 2 and M.blow(u, e, s)[1] >= 0.5]
    if not low and not prey:
        return False
    u.gn["threw"] = True
    state["potions"] -= 0 if free else 1
    f.count("potion thrown")
    if low:
        p = M.most_hurt(low)
        restore(u, p, int(K["POTION"] * p.max_hp + 0.5), f, card_of(u, "THROW_POTION"))
    else:
        t = max(prey, key=lambda e: (e.power + e.magic, -e.slot))
        f.tell(u, card_of(u, "THROW_POTION"), "a potion at %s" % t.name)
        roll(u, s, [t], 1.0, Cast(u, s, True), f)
        whole(f)
    return True


def mend_on(u, s, p, amt, f, src):
    """A mend lands on an ally and, with a splash, on those in the seats beside it (the one with the smaller share of health;
    both with splash_n 2) at that share; an ill leaves each, if the move ends one; whoever it reached may be warned (WARY)."""
    got = [(p, 1.0)]
    if s["splash"]:
        near = sorted((x for x in p.team if x is not p and x.hp > 0 and abs(x.slot - p.slot) == 1),
                      key=lambda x: (x.hp / float(x.max_hp), x.slot))
        got += [(x, s["splash"]) for x in near[:int(s["splash_n"]) or 1]]
    for x, share in got:
        if x.hp > 0:
            was = x.hp
            M.mend(u, x, int(amt * share + 0.5), s["overheal"])
            f.count("mend:" + src, x.hp - was)
            f.tell(u, src, "%s mended (%d)" % (x.name, x.hp))
            if s["cleanse"]:
                cleanse(u, x, s["cleanse"], f, src)
            if s["kind"] == "heal" and own(u, "WARY") >= (1 if s["target"] == "ally" else 3):
                warn(u, x, f)


def hopeful(u, s, p, f):
    """A mend that is rolled for: a d20 of hers with every rule of one (two dice for a reason, a d4 off for a Chill, 5 for a
    Stagger, what she is owed on), which she may flip; pip of her Magic for each point, 1 to 20 at the ends; a natural 1
    mends nothing; on her crit face or more the whole band is mended as much."""
    mode = int(u.anthem) + keen(u, s) - int(u.stag)
    ds = [M.d20(f.rng)] + ([M.d20(f.rng)] if mode else [])
    kept = max(ds) if mode > 0 else min(ds)
    small = -(M.d4(f.rng) if u.chill > 0 else 0) + (M.d4(f.rng) if u.d4_owed else 0) + dice_on(u, f.rng) - (
        int(D["STAGGER_OFF"]) if u.stag else 0)
    u.anthem = u.d4_owed = False
    M.spent(u, f.res)
    amt = s["pip"] * u.magic * M.mend_more(u)
    if kept <= 6 and u.flips > 0 and M.top(p) - p.hp > amt * kept:
        u.flips -= 1
        f.res["flips"] += 1
        f.tell(u, s["form"], "flips a %d" % kept)
        kept = 21 - kept
    n = 0 if kept == 1 else max(1, min(20, kept + small))
    f.tell(u, s["form"], "a %d" % kept + (" for %d" % n if n != kept else ""))
    if n:
        if kept >= M.crit_from(u):
            for x in [x for x in u.team if x.hp > 0]:
                mend_on(u, dict(s, splash=0.0), x, amt * n, f, s["form"])
        else:
            mend_on(u, s, p, amt * n, f, s["form"])


def undo(u, s, p, f):
    """What the last blow took from the ally since her own last turn ended is given back, never less than the move's own mend;
    if that blow felled it, it stands up with the health it had."""
    amt = u.magic * s["mult"] * M.mend_more(u)
    last = p.gn.get("last")
    fresh = last is not None and last[0] >= u.gn.get("ended", 0)
    if p.hp <= 0:
        p.wound, p.hp = 0, max(1, last[2] if fresh else 1)
        up(p)
        f.count("undone")
        f.tell(u, s["form"], "%s stands up as if it never fell (%d)" % (p.name, p.hp))
        if own(u, "WARY"):
            warn(u, p, f)
        return
    if fresh and last[1] > amt:
        amt = last[1]
        f.count("undone")
    p.gn.pop("last", None)
    mend_on(u, s, p, amt, f, s["form"])


def play_support(u, s, tgt, f, paid=0.0):
    """A move on the band, or one that rolls against nobody: a mend, a shield, shut faces, a taunt, a rally, a mark, a watch, a
    snare, a call, the Revival, as today's rules play them, with what growth's fields add."""
    k, src = s["kind"], s["form"] or s["name"]
    allies = [p for p in u.team if p.hp > 0]
    c = Cast(u, s)
    c.paid, c.place = paid, ("body", tgt) if tgt is not None and not isinstance(tgt, list) else None
    if k in ("heal", "revive"):
        heals(u, s, tgt, f)
    elif k == "shield":
        if s["hold"]:
            wear(tgt, "waits", 99, u, src, wounds=[], x=s["hold"], left=int(s["turns"]), **{k: s[k] for k in ("leftover", "stead", "wander")})
        else:
            amt = u.magic * s["mult"] * M.shield_more(u)
            shield(u, tgt, amt, int(s["turns"]), f, src, s)
            for p in allies if s["share_shield"] and s["share_to"] == "band" else ():
                if p is not tgt:
                    shield(u, p, amt * s["share_shield"], int(s["turns"]), f, src, s)
        f.say("  %s %s on %s" % (u.name, src, tgt.name))
    elif k == "bulwark":
        amt = s["mult"] * u.max_hp * M.shield_more(u)
        if s["share_to"] == "pool":
            for th in things(u.team, "pool"):
                ends(th)
            lay(u, Thing("pool", u, int(s["turns"]), src, amt=amt), f)
        else:
            shield(u, u, amt, int(s["turns"]), f, src, s)
        f.say("  %s %s" % (u.name, src))
    elif k in ("rally", "provoke", "watch", "snare", "cover", "shut", "taunt"):
        f.say("  %s %s" % (u.name, src))
        for p in allies if k == "rally" and s["mult"] and not s["leaves"] else ():
            wear(p, "lent", int(s["turns"]) + (p is not u), u, src, x=int(s["mult"]))
        for e in (above(u) if k == "provoke" else ()):
            if e.big:
                goaded_by_all(u, s, f)
            else:
                hasty(e, u, s["mult"], f, src)
    elif k == "mark":
        mark_on(u, s, tgt, f)
    if s["shut"] is not None:
        shut(u, s, f)
    if k == "taunt" or s["taunts"]:
        goaded_by_all(u, s, f)
    if s["stance"]:
        take_stance(u, s, f).rank = tgt[0] and standing(tgt[0]) if isinstance(tgt, list) and s["stance"] == "veil" else None
        if s["stance"] == "away":
            u.at = "away"
    if s["leaves"]:
        leave(u, s, f)
    moment(u, s, "whole", c, f)
    for x in c.strikers:
        f.todo.append(lambda x=x: free_blow(f, *x))


def goaded_by_all(u, s, f):
    """A taunt: for the move's turns every enemy blow at one comes at him, the shown ones too; with jeer they are Clumsy."""
    n = int(s["taunts"] or s["turns"]) + int(M.ustat(u, "taunt", 0))
    u.taunt = max(u.taunt, n)
    if s["jeer"]:
        wear(u, "jeer", n, u, s["form"] or s["name"])
    for e in u.opp:
        for it in e.intents if e.hp > 0 else ():
            if it[0]["kind"] == "attack" and it[0]["target"] == "one":
                it[1] = u


def heals(u, s, tgt, f):
    """A mend, by its fields: rolled for (pip); taking the last blow back (undo); sharing the band's health out first (even);
    on one or on all, with a rank's ground lit beside it; coming again on later turns, three such at the most; and a share of what it truly
    mended dealt to their side, evenly, one roll of light against Ward (sears)."""
    src = s["form"] or s["name"]
    if s["kind"] == "revive":
        for p in u.team:
            if p.hp <= 0:
                p.wound, p.hp = 0, int(0.3 * p.max_hp + 0.5)
                up(p)
                f.say("    %s stands up (%d)" % (p.name, p.hp))
    band = [p for p in u.team if p.hp > 0]
    was = sum(p.hp for p in band)
    if u.style == "dawn":
        u.dawn = True
    if s["pip"]:
        hopeful(u, s, tgt, f)
    elif s["undo"]:
        undo(u, s, tgt, f)
    else:
        if s["ground"]:
            side = tgt[0].side
            for th in things(u.team, "ground", s["ground"]):
                ends(th)
            lay(u, Thing("ground", u, int(s["ground_t"]), src, name=s["ground"], rank=row(tgt[0]), x=s["ground_x"], who=side), f)
            f.tell(u, src, "%s on %s %s rank" % (s["ground"], "your" if side == 0 else "their", row(tgt[0])))
        if s["even"]:
            x = was / float(sum(p.max_hp for p in band))
            f.count("evened")
            for p in band:
                p.hp = max(1, min(M.top(p), int(x * p.max_hp + 0.5)))
            f.tell(u, src, "the band's health is shared out: %d%% each" % round(100 * x))
        amt = (u.magic if s["stat"] == "magic" else u.power) * s["mult"] * M.mend_more(u)
        for p in band if s["target"] == "allies" else [tgt]:
            mend_on(u, s, p, amt, f, src)
    if D["THINGS"]:
        T.rings(u, tgt if s["target"] == "ally" and not s["ground"] else None, f)
    if s["lasts"]:
        mine = [th for th in u.things if th.kind == "cast" and th.src == src]
        if len(mine) >= 3:
            ends(min(mine, key=lambda th: th.turns))
        lay(u, Thing("cast", u, int(s["lasts"]), src, s=dict(s, lasts=0, mult=s["mult"] * s["lasts_x"], _at={}), n=0), f)
    f.say("  %s %s" % (u.name, src))
    live = above(u)
    if s["then"] and live:
        then(u, s, f)
    n = (sum(p.hp for p in band) - was) * s["sears"]
    if live and n > 0:
        x = plain_move(src, mult=n / float(len(live)) / u.magic / u.out, stat="magic", element="light", target="all", area="both")
        roll(u, x, live, 1.0, Cast(u, x, True), f)


def shut(u, s, f):
    """Faces of the enemies' dice are shut (reading): a number, one for each of its turns, his own die rolled now (the best of
    shut_dice and WALL_DICE more; the simulated player flips a 9 or less), or none yet and then the highest rolled at him.
    Laid again while the like stands: a number rolled keeps the higher."""
    src, n, rows = s["form"] or s["name"], s["shut"], None
    old = next((th for th in u.things if th.kind == "shut" and th.src == src), None)
    if n == "roll":
        ds = [M.d20(f.rng) for _ in range(int(s["shut_dice"]) + own(u, "WALL_DICE"))]
        n = max(ds)
        if n <= 9 and u.flips > 0:
            u.flips -= 1
            f.res["flips"] += 1
            n = 21 - min(ds)
        if old is not None and s["shut_end"] == "beaten":
            n = max(n, old.n)
    elif n == "highest":
        n = 0
    elif isinstance(n, (list, tuple)):
        n, rows = n[0], list(n[1:])
    if old is not None:
        ends(old)
    turns = 99 if s["shut_end"] == "beaten" else int(s["turns"])
    lay(u, Thing("shut", u, turns, src, n=int(n), who=s["shut_who"], x=s["crash"], used=rows or [],
                 name="beaten" if s["shut_end"] == "beaten" else "highest" if s["shut"] == "highest" else None), f)
    f.tell(u, src, "faces 1 to %d do nothing to %s" % (n, "the band" if s["shut_who"] == "band" else "him") if n else
           "each die at him must beat the one before")


def mark_on(u, s, tgt, f):
    """A quarry is marked: one at a time (MARK_COUNT 2: the next in its rank too, else the healthiest other)."""
    for e in u.opp:
        if e.quarry_by == u.slot:
            e.quarry = 0
    set_mark(u, tgt, int(s["turns"]), s["mark"], s["form"] or s["name"], f)
    if own(u, "MARK_COUNT") >= 2:
        rest = ring(tgt, [e for e in above(u) if e is not tgt])
        near = [e for e in rest if standing(e) == standing(tgt)][:1] or sorted(rest, key=lambda e: (-e.hp, e.slot))[:1]
        for e in near:
            set_mark(u, e, int(s["turns"]), s["mark"], s["form"] or s["name"], f)


def befriend(th, f):
    """The last enemy that fell, never a big one, stands up as a friend: a plain blow with its own strength at x of it."""
    e, u = next((e for e in reversed(f.gone) if not e.big), None), th.by
    if e is not None:
        magic = e.magic > e.power
        th.s = plain_move(e.name, mult=th.x * (e.magic if magic else e.power) * e.out / ((u.magic if magic else u.power) * u.out),
                          stat="magic" if magic else "power", reach="thrown" if e.rank == "back" else None)
        th.name = e.name


def leave(u, s, f):
    """What a move leaves beside the band: a beast that strikes as its owner's turn starts, a wall of stone, a banner, a
    pit, a watch, a die for the band, a friend (the last enemy that fell). A second of the kind takes the first one's place."""
    w, src = s["leaves"], s["form"] or s["name"]
    k = {"friend": "beast"}.get(w["what"], w["what"])
    for th in list(u.things):
        if th.kind == k:
            ends(th)
    th = Thing(k, u, int(w["turns"]), src, n=int(w.get("n", 1)), x=float(w.get("x", 0.0)), name=src)
    if w["what"] == "beast":
        th.s = plain_move(src, mult=th.x, stat="magic", element="fire", kw="burn" if w.get("n") else None)
    elif w["what"] == "friend":
        befriend(th, f)
    elif w["what"] == "watch":
        th.s = dict(s, kind="attack", target="one", leaves=None, _at={})
    elif w["what"] == "die":
        th.n = max(M.d20(f.rng) for _ in range(int(w.get("n", 1))))
        if th.n <= 9 and u.flips > 0:
            u.flips -= 1
            f.res["flips"] += 1
            th.n = 21 - th.n
    lay(u, th, f)
    f.tell(u, src, {"beast": "%s stands beside the band" % th.name if th.s is not None else "the next that falls gets up", "wall": "a wall stands before your front rank", "banner":
                    "the banner lends a d%d" % th.n, "snare": "a pit opens before the band", "watch": "whoever moves is shot",
                    "die": "the band's die is a %d" % th.n}[k])


def loot(skl):
    """A creature's move in his hands: its own share of his Power, against Armour, storm; a blade's in front, what was shot,
    thrown or cast at anyone, with no lower die; a sweep on their front rank, a volley on either, a burst on all; a howl or a
    chant is a plain Rally; a mend mends the most hurt."""
    s = plain_move(skl["name"], mult=skl["mult"], element="storm", free_use=True)
    if skl["kind"] == "attack":
        far = skl["stat"] == "magic" or skl["reach"] or skl["leap"] or skl["omen"]
        s.update(target=skl["target"], reach="thrown" if far else None, kw="chill" if skl["kw"] == "chill" else None, chance=0.5)
        if skl["target"] == "all":
            s.update(area={"front": "front", "back": "rank"}.get(skl["area"], "both" if far else "front"), reach="thrown")
    elif skl["kind"] == "heal":
        s.update(kind="heal", target="ally", stat="power", element=None)
    else:
        s.update(move("Rally", {}, {}, "Warrior"), free_use=True, quick=0)
    return s


def powered(u, f):
    """After a class power (Grit, Draw Deep; Daybreak's own does it itself): its rows, then what waited."""
    if u.hp > 0:
        event(u, "power", Blow(u, None), f)
    whole(f)


def daybreak(u, targets, f):
    """The Healer's Daybreak with growth: one roll read against every enemy's Ward: an undead it hits cowers, a living one is
    dazzled till her next turn is over. Draws as today's: the d20, a second if a body makes it two, her Chill's d4, then the
    Buffet d4 of each; she flips when that holds one more."""
    skl, out = SK["Daybreak"], []
    dice = [M.d20(f.rng)]
    ts = [M.rolled(u, t, skl) for t in targets]
    if any(x[3] for x in ts):
        dice.append(M.d20(f.rng))
    small = -(M.d4(f.rng) if u.chill > 0 else 0) + (M.d4(f.rng) if u.d4_owed else 0) + dice_on(u, f.rng)
    u.d4_owed = False
    buffs = [M.d4(f.rng) if t.buffet > 0 else 0 for t in targets]

    def read_(ds):
        res = []
        for t, x, b4 in zip(targets, ts, buffs):
            kept = ds[0] if x[3] == 0 or len(ds) < 2 else max(ds) if x[3] > 0 else min(ds)
            res.append((t, M.degree(kept, kept + small + b4 - x[5], x[1], True) >= HIT, kept, x[1]))
        return res
    out, flipped = read_(dice), ""
    if u.flips > 0:
        alts = [[21 - d if i == j else d for j, d in enumerate(dice)] for i in range(len(dice))]
        best = max(alts, key=lambda a: sum(x[1] for x in read_(a)))
        if sum(x[1] for x in read_(best)) > sum(x[1] for x in out):
            u.flips -= 1
            f.res["flips"] += 1
            flipped = ", flipped"
            dice, out = best, read_(best)
    c = Cast(u, dict(FIELDS, **skl))
    if sum(1 for o in out if o[1] and o[0].undead) >= 2:
        f.res["deeds"].add("dawn")
    for t, held, kept, need in out:
        f.res["deg"][0][HIT if held else GRAZE] += 1
        if held:
            c.landed.append(t)
            if t.undead:
                t.cower = int(M.param(u, "DAYBREAK"))
                f.res["tr"]["cowed"] += 1
            else:
                t.dazzle, t.dazzle_by = max(t.dazzle, 2), u.slot
        f.say("  %s Daybreak %s: rolls %s%s, needs %d: %s" % (u.name, t.name, "/".join(str(d) for d in dice), flipped, need,
                                                             "it stands" if not held else "it cowers" if t.undead else "dazzled"))
    u.anthem = False
    M.spent(u, f.res)
    event(u, "power", Blow(u, None, c.s, cast=c), f)
    whole(f)


# ---- 12. the simulated player. A worth is counted in points of damage that counts, as rules_d20 counts it

def idle(e):
    """Will this enemy's next action do nothing (lost, shut in ice, its blow broken, walking back)?"""
    return e.skip > 0 or ("frozen" in e.worn and not e.big) or "void" in e.worn or walks(e)


def will(e):
    """The moves an enemy shows as they will come: none from its next action if that is lost."""
    its = [it for it in e.intents if not e.omen_state.get(id(it), {}).get("broken")] if e.omen_state else e.intents
    if not e.worn and e.skip <= 0 and e.at is None:
        return its
    if idle(e) or (its and "turncoat" in e.worn and its[0][0]["kind"] == "attack"):
        return its[1:]
    if its:
        s = its[0][0]
        if ("hush" in e.worn and (s["omen"] or M.reach(e, s) != "melee")) or ("float" in e.worn and s["kind"] == "attack" and M.reach(e, s) == "melee"):
            return its[1:]
    return its


def turn_worth(e):
    """What an enemy's next action is expected to do: its shown attack, or a share of its strength if it shows none."""
    if idle(e) or e.cower > 0:
        return 0.0
    v = M.shown(e, e.opp, True)
    return v if v > 0 else 0.5 * max(e.power, e.magic)


def lost_worth(e):
    return turn_worth(e) * ((1.0 - D["TOPPLE_BOSS"]) if e.big else 1.0)


def standing_later(u):
    """How much of a blow that lands a turn from now still finds somebody: near all of it while their health is twice what
    the band does in a round, less as the fight ends."""
    left = sum(e.hp for e in u.opp if e.hp > 0)
    round_ = sum(1.1 * max(p.power, p.magic) for p in u.team if p.hp > 0)
    return max(0.15, min(0.9, 0.45 * left / max(1.0, round_)))


def row_chance(r, u, e, s):
    """The chance that a row's moment and faces come up on this roll: from the plain odds, the faces as a share of twenty."""
    c = M.odds(u, e, s)[1]
    fc = r.faces
    part = 0.5 if fc in ("even", "odd") else 0.4 if fc == "pair" else 0.0 if fc == "gold" else (fc[1] - fc[0] + 1) / 20.0
    if r.when == "kill":
        return M.blow(u, e, s)[1]
    p = {"any": 1.0, "lands": c[0] + c[1] + c[2], "hit": c[0] + c[1], "crit": c[0], "graze": c[2], "miss": c[3]}.get(r.when, 1.0)
    if r.cond.get("rider"):
        p = min(p, c[0] + c[1] * max(0.0, min(1.0, (21 - e.wardn) / 14.0)))
    return min(p, part) if part < 1.0 and r.when in ("hit", "lands") and fc[1:] == (20,) else p * part


def may_hold(r, u, e, b):
    """The conditions of a row that can be read before the roll."""
    c = r.cond
    if not held_now(c, u, e):
        return False
    if "tgt_status" in c and not (bool(b) if c["tgt_status"] == "any" else set(M._listed(c["tgt_status"])) <= b):
        return False
    return not (("tgt_full" in c and e.hp < e.max_hp) or ("times" in c and u.gn.get(("times", r.key), 0) >= c["times"])
                or (c.get("once") == "fight" and u.painted.get(r.key) == 1))


def rows_worth(u, e, s):
    """What a move's rows are worth on this body: each row's chance times what its verbs are worth."""
    v, b = 0.0, ills(e)
    for r in s["rows"]:
        if may_hold(r, u, e, b):
            w = sum(verb_worth(u, d, e, s) for d in r.do)
            if w:
                v += (1.0 if r.when in ("cast", "whole") else row_chance(r, u, e, s)) * w
    return v


ENEMY_WHO = ("beside", "next", "rank", "nearrank", "behind", "otherrank", "others", "another", "all", "all_hit", "burning", "front")


def verb_worth(u, d, e, s):
    """What a verb is worth on this body (or on those its "who" names)."""
    v, who = d["verb"], d.get("who")
    if "big" in d and e.big:
        return sum(verb_worth(u, x, e, s) for x in d["big"])
    if who in ENEMY_WHO and v not in ON_WHOLE:
        b = Blow(u, e, s, before=())
        return sum(verb_worth(u, dict(d, who=None), x, s) for x in whom(u, d, b, None))
    fn = WORTH.get(v)
    if "alone" in d and fn(u, d, e, s) <= 0.0:
        return sum(verb_worth(u, x, e, s) for x in d["alone"])
    n = len(u.team) if who == "band" else len(u.team) - 1 if who == "allies" else int(d.get("n", 1)) if who == "hurt" else 1
    return fn(u, d, e, s) * n if fn else 0.0


def _w_status(u, d, e, s):
    v, t = 0.0, d.get("turns", 1)
    for st in M._listed(d["s"]):
        if st == "burn" or st == "other":
            v += max(0.0, min(e.hp, bite(u) * t) - e.burn_t * e.burn_d) + (0.4 * bite(u) if e.burn_t > 0 and own(u, "BURN_FLAMES") > 1 else 0.0)
        elif st == "chill" and e.chill == 0:
            v += t * 0.125 * max(e.power, e.magic) * e.acts()
        elif st == "buffet" and e.buffet == 0:
            v += min(e.hp, t * 2.0 * 0.125 * max(u.power, u.magic) * 1.3)
        elif st == "stagger" and e.steady == 0 and not e.stag:
            v += lost_worth(e) if ground_under(e, "broken") is not None else M.stagger_worth(e, u.team)
        elif st == "clumsy" and "clumsy" not in e.worn:
            v += 0.35 * turn_worth(e)
        elif st == "dazzle":
            v += 0.05 * max(u.power, u.magic) * t
    return v


def _w_moved(u, d, e, s):
    if e.big or not may_move(e):
        return 0.0
    if d["verb"] in ("shove", "swap") and standing(e) != "front":
        return 0.0
    if d["verb"] == "pull" and (standing(e) != "back" or not front_holds(e)):
        return 0.0
    v = turn_worth(e) if d["verb"] == "swap" or front_holds(e) else 0.0
    return v + (0.3 * max(e.power, e.magic) if standing(e) == "back" else 0.0)


def _w_harm(u, d, e, s):
    of = d.get("of", "blow")
    if of in ("blow", "full"):
        return min(e.hp, d["x"] * M.damage(u, e, s) * (0.8 if of == "blow" else 1.0))
    if of == "arrows":
        return min(e.hp, d["x"] * min(12, e.gn.get("arrows", 0)) * u.power * u.out)
    if of == "round":
        return min(e.hp, d["x"] * max(0, u.gn.get("seen", ({}, {}))[0].get(e.slot, e.max_hp) - e.hp))
    return min(e.hp, d["x"] * basis(u, e, d, Blow(u, e, s, before=())))


def mend_worth(u, amt):
    """What a mend of the most hurt member is worth."""
    p = M.most_hurt(u.team)
    return 0.0 if p is None else min(amt, M.top(p) - p.hp) * (1.2 if p.hp < 0.5 * p.max_hp else 0.5)


def _bare(d):
    return {k: v for k, v in d.items() if k != "who"}


WORTH = {
    "harm": _w_harm, "status": _w_status, "shove": _w_moved, "pull": _w_moved, "hurl": _w_moved, "swap": _w_moved,
    "crit": lambda u, d, e, s: (u.critpow - 1.0) * min(e.hp, M.damage(u, e, s)),
    "skip": lambda u, d, e, s: lost_worth(e), "freeze": lambda u, d, e, s: 0.9 * lost_worth(e) if "frozen" not in e.worn else 0.0,
    "void": lambda u, d, e, s: lost_worth(e),
    "float": lambda u, d, e, s: lost_worth(e) if e.intents and e.intents[0][0]["kind"] == "attack" and M.reach(e, e.intents[0][0]) == "melee" else 0.0,
    "hush": lambda u, d, e, s: lost_worth(e) if e.intents and M.reach(e, e.intents[0][0]) != "melee" else 0.0,
    "crack": lambda u, d, e, s: 0.55 * turn_worth(e) * d["turns"] if "cracked" not in e.worn else 0.0,
    "turncoat": lambda u, d, e, s: 1.3 * turn_worth(e) if "turncoat" not in e.worn else 0.0,
    "lantern": lambda u, d, e, s: 0.0 if any(th.kind == "lantern" and th.body is e for th in u.things) else 2.0 * mend_worth(u, d["x"] * u.magic),
    "barb": lambda u, d, e, s: min(e.hp, 2.0 * d["x"] * u.power * u.out) if "barb" not in e.worn else 0.0,
    "hold_die": lambda u, d, e, s: 0.15 * turn_worth(e) + 0.1 * u.magic if own(u, "HELD_DIE") and e.fate is None else 0.0,
    "tick": lambda u, d, e, s: 0.5 * min(e.hp, e.burn_d) if e.burn_t > 0 else 0.0,
    "detonate": lambda u, d, e, s: min(e.hp, e.burn_t * e.burn_d) * (0.4 + d.get("x", 0.0) * sum(
        1 for x in e.team if x is not e and x.hp > 0 and standing(x) == standing(e))) if e.burn_t > 0 else 0.0,
    "spread": lambda u, d, e, s: bite(u), "carry": lambda u, d, e, s: 0.4 * M.damage(u, e, s),
    "ills": lambda u, d, e, s: 0.75 * d["x"] * u.power * u.out * sum(1 for x in ills(e)),
    "again": lambda u, d, e, s: 0.6 * M.damage(u, e, s) * d.get("x", 1.0) if d.get("who") != "another" or sum(1 for x in u.opp if x.hp > 0) > 1 else 0.0,
    "strike": lambda u, d, e, s: 0.6 * max(u.power, 0.6 * u.magic) * d.get("x", 1.0),
    "swallow": lambda u, d, e, s: 0.0 if e.big else 0.25 * d["x"] * e.max_hp + 0.3 * max(e.power, e.magic),
    "rout": lambda u, d, e, s: 0.0 if e.big or e.gn.get("dared") else d["n"] / 20.0 * (e.hp + max(e.power, e.magic)),
    "plate": lambda u, d, e, s: (0.12 * min(e.hp, 5.0 * u.power) if e.gn.get("plates", 0) < d["max"] else 0.0) + 0.1 * u.power,
    "reap": lambda u, d, e, s: mend_worth(u, d["x"] * e.gn.get("wound", (0, 0))[1]) + 0.1 * d["x"] * e.gn.get("wound", (0, 0))[1],
    "steal": lambda u, d, e, s: 0.5 * lost_worth(e) + (0.8 * e.intents[0][0]["mult"] * u.power if e.intents and not u.gn.get("loot") else 0.0),
    "trophy": lambda u, d, e, s: 0.3 * u.power if not u.grown.get("trophy") and e.name in TROPHIES else 0.0,
    "hold": lambda u, d, e, s: 0.0 if e.big else 0.5 * M.incoming(u.team, u.opp, u)[0][id(u)],
    "shaft": lambda u, d, e, s: 0.75 * d["x"] * u.power * sum(1 for x in e.team if x.hp > 0 and standing(x) == standing(e)),
    "link": lambda u, d, e, s: d["x"] * 1.2 * u.power,
    "pips": lambda u, d, e, s: 0.3 * turn_worth(e), "goad": lambda u, d, e, s: 0.15 * turn_worth(e),
    "last": lambda u, d, e, s: 0.0 if "nailed" in e.worn else 0.25 * turn_worth(e),
    "cower": lambda u, d, e, s: 0.0 if e.gn.get("truce") else 0.25 * turn_worth(e),      # (whoever the band strikes is free)
    "turn_front": lambda u, d, e, s: 0.25 * turn_worth(e), "hearth": lambda u, d, e, s: 2.0 * mend_worth(u, bite(u)),
    "mend": lambda u, d, e, s: mend_worth(u, d["x"] * (0.7 * M.damage(u, e, s) if d.get("of", "blow") == "blow" else basis(u, e, _bare(d), None))),
    "shield": lambda u, d, e, s: 0.6 * d["x"] * (0.7 * M.damage(u, e, s) if d.get("of", "blow") == "blow" else basis(u, e, _bare(d), None)),
    "owe": lambda u, d, e, s: 0.03 * d["n"] * max(u.power, u.magic), "keen": lambda u, d, e, s: 0.3 * max(u.power, u.magic),
    "side": lambda u, d, e, s: 0.5 * u.power, "stone": lambda u, d, e, s: 0.6 * u.power, "flip": lambda u, d, e, s: 0.4 * max(u.power, u.magic),
    "sig": lambda u, d, e, s: 0.01 * d["n"] * u.power, "mana": lambda u, d, e, s: 0.4 * (s["cost"] if d.get("of") != "flow" else u.flow),
    "rockfall": lambda u, d, e, s: 0.7 * d["x"] * u.power * u.gn.get("stones", 0) if u.gn.get("stones", 0) > 1 else 0.0,
    "burst_out": lambda u, d, e, s: 0.7 * d["x"] * u.power * sum(1 for x in u.opp if x.hp > 0),
}


def worth_at(u, e, s, share, wake):
    """What a blow of this move on an enemy is worth at a share of its size: rules_d20's attack_value, and what growth adds: a
    contest's odds, a die of its own, ice that the hit would break."""
    x = scaled(s, share)
    if s["kw_on"] == "front" and standing(e) != "front":
        x = dict(x, kw=None)
    if s["against"]:
        v = 0.55 * (min(e.hp, M.damage(u, e, x) * u.critpow) + (0.8 * max(e.power, e.magic) if M.damage(u, e, x) * u.critpow >= e.hp else 0.0))
    else:
        v = M.attack_value(u, e, x, wake)
    if "frozen" in e.worn and not e.big:
        c = M.odds(u, e, x)[1]
        v += c[1] * M.damage(u, e, x) * (u.critpow - 1.0) - (c[0] + c[1]) * M.shown(e, e.opp, True)
    return v


def attack_worth(u, s, place, per):
    """What a whole use of an attack is worth at a place: its rolls, extras, passes, spins and splash, its rows, what it leaves
    and how late it lands. per(e, share) gives one blow's worth."""
    live = above(u)
    n = max(1, int(s["dice"]))
    v = 0.0
    for i, sh in enumerate((1.0,) + (tuple(s["extra"]) if n == 1 else ())):
        pl = place if i == 0 else next_place(u, s, place, i)
        if pl is None:
            break
        tg = targets_at(u, s, pl)
        if n > 1:
            m = n + sum(int(n * x) for x in s["extra"])
            rg = ring(tg[0], M.cands(u, s, u.opp)) if s["spread"] == "round" and tg else tg[:1]
            for j, e in enumerate(rg):
                k = m // len(rg) + (1 if j < m % len(rg) else 0)
                one = per(e, s["each"]) if k else 0.0
                v += min(k * one, max(one, e.hp + 0.8 * max(e.power, e.magic)))
            if s["splash"] and tg:
                v += s["splash"] * sum(per(x, s["each"]) for x in splashed(u, s, tg))
            continue
        for e in tg:
            v += per(e, sh * (s["back"] if standing(e) == "back" else 1.0)) * s["passes"]
        if s["splash"] and tg:
            v += sum(per(x, sh * s["splash"]) * 0.9 for x in splashed(u, s, tg))
    if s["spin"]:
        v += 0.65 * sum(per(e, s["spin_x"]) for e in live)
    if s["other_side"]:
        v *= 1.1
    if s["pairs"]:
        v *= 1.25
    late_ = standing_later(u)
    if s["rings"] and place[0] == "body":       # the next shots at it crit the more easily
        v += s["rings"] / 20.0 * (u.critpow - 1.0) * min(place[1].hp, 1.5 * M.damage(u, place[1], s)) * late_
    if s["lasts"]:
        v *= 1.0 + 0.8 * s["lasts"] * s["lasts_x"] * late_
    if s["shock"]:
        v *= 1.0 + s["shock"] * late_
    if s["perch"] and place[0] == "body":
        v += (0.6 if place[1].hp < 1.5 * M.damage(u, place[1], s) else 0.3) * 0.75 * M.damage(u, place[1], s) * (len(live) > 1)
    if s["swell"] and s["swell"]["by"] == "hits":
        v *= 1.0 + s["swell"]["x"] * min(s["swell"]["max"], 0.7 * sum(1 for p in u.team if p.hp > 0))
    if s["ground"]:
        r = row(place[1]) if place[0] == "body" else place[1]
        on = [e for e in live if r is None or s["ground_both"] or standing(e) == r]
        v += 0.8 * s["ground_t"] * sum(min(e.hp, s["ground_x"] * u.magic * u.out) if s["ground"] == "fire" else
                                       (s["ground_x"] / 20.0 if s["ground"] == "ice" else 0.1) * turn_worth(e) for e in on)
    if s["then"]:
        v += sum(0.7 * s["then"]["mult"] * u.magic * u.out for e in live)
    if s["leaves"]:
        v += leaves_worth(u, s, live)
    if s["stance"] == "ablaze":
        v += 1.5 * u.magic
    return v * (late_ if s["later"] else 0.95 if s["coil"] else 1.0)


def leaves_worth(u, s, live):
    w = s["leaves"]
    if w["what"] == "beast":
        return 0.75 * w["x"] * u.magic * u.out * w["turns"] * standing_later(u)
    if w["what"] == "friend":
        return 0.6 * w["x"] * 25.0 * w["turns"] * standing_later(u)
    if w["what"] in ("wall", "snare"):
        blades = sorted((M.shown(e, u.team, True) for e in live if not idle(e) and e.intents and e.intents[0][0]["kind"] == "attack"
                         and M.reach(e, e.intents[0][0]) == "melee"), reverse=True)
        return sum(blades[:w["n"]]) * 0.9 + (0.0 if w["what"] == "wall" or not blades else w["x"] * u.power * u.out)
    if w["what"] == "watch":
        x = dict(s, kind="attack", _at={})
        return sum(M.attack_value(u, e, x) + 0.3 * turn_worth(e) for e in live)
    heroes = [p for p in u.team if p.hp > 0]
    if w["what"] == "banner":
        return 0.0 if things(u.team, "banner") else sum(lent_worth(u, w["n"] + 2 * i, 1) for i in range(w["turns"]))
    return 0.0 if things(u.team, "die") else 0.3 * sum(1.3 * max(p.power, p.magic) for p in heroes)     # a die for the band


def lent_worth(u, sides, turns):
    """What a die on the band's rolls is worth: half its sides and half a point in twenty of what each blow does."""
    return (sides + 1) / 40.0 * turns * sum(1.4 * max(p.power, p.magic) for p in u.team if p.hp > 0)


def places(u, s, foes):
    """The places a move may be aimed at, as choices: a body each, a rank each, or everyone."""
    if s["target"] == "all":
        return [list(g) for g in M.areas(u, s, foes) if g]
    return M.cands(u, s, foes)


def best_attack(u, s, foes):
    """The best place for an attack and what it is worth there."""
    if u.f is not None and (s["element"] == "borrowed" or (D["THINGS"] and s["name"] == "Strike" and own(u, "SPARKS"))):
        s = as_cast(u, s, u.f, True)
    one = s["target"] == "one"
    wake = any(e.cower == 0 for e in M.cands(u, s, foes)) if one else True
    memo = {}

    def per(e, share):
        k = (id(e), share)
        if k not in memo:
            memo[k] = worth_at(u, e, s, share, wake) + (rows_worth(u, e, s) * min(1.0, 0.5 + 0.5 * share) if s["rows"] else 0.0)
        return memo[k]
    best = None
    for t in places(u, s, foes):
        k = (attack_worth(u, s, place_of(u, s, t), per), -(t[0].slot if isinstance(t, list) else t.slot))
        if best is None or k > best[0]:
            best = (k, t)
    return (best[0][0], best[1]) if best else (0.0, None)


def trait_worth(s):
    """How much more a shield with traits is worth than a plain one of its size."""
    return 1.0 + 1.2 * s["burst"] + 0.1 * bool(s["stead"]) + 0.35 * bool(s["brand"]) + 0.6 * s["soak"] + 0.35 * s["brave"] + (
        0.15 * s["leftover"]) + 0.25 * s["wander"] + 2.0 * s["grow"]


def heal_worth(u, s, party, foes, inc):
    """What a mend is worth, and on whom."""
    amt = u.magic * s["mult"] * M.mend_more(u)
    late_ = standing_later(u)

    def on(p, a):
        if p.hp <= 0:
            return 0.0
        v = min(a, M.top(p) - p.hp) * (2.5 if inc[id(p)] >= p.hp + p.shield else 1.2 if p.hp < 0.5 * p.max_hp else 0.5)
        return v + 0.6 * p.max_hp if D["THINGS"] and a >= 1.0 and T.dying(p) else v         # (THINGS) his last turn: a mend, and it is not
    allies = [p for p in party if p.hp > 0]
    if s["ground"]:
        now = sum(on(p, amt) for p in allies)
        best = (0.0, allies)
        for team, side in ((allies, 0), ([e for e in foes if e.hp > 0], 1)):
            for r in ("front", "back"):
                g = [x for x in team if standing(x) == r]
                a = s["ground_x"] * u.magic
                v = now + sum((on(x, a) + 0.8 * min(a, 0.4 * inc[id(x)]) if side == 0 else min(x.hp, a * u.out)) for x in g) * (
                    1.0 + 0.8 * (s["ground_t"] - 1) * late_)
                if g and v > best[0]:
                    best = (v, g)
        return best
    if s["kind"] == "revive":
        v = sum(0.6 * p.max_hp for p in party if p.hp <= 0) + sum(min(amt, M.top(p) - p.hp) * 0.8 for p in allies)
        if s["stance"] == "undying":
            v += 0.3 * s["turns"] * sum(p.max_hp for p in allies if inc[id(p)] >= p.hp + p.shield)
        if s["leaves"]:
            v += leaves_worth(u, s, [])
        if s["sears"]:
            v += 0.7 * s["sears"] * sum(min(amt, M.top(p) - p.hp) for p in allies)
        return v, None
    if s["target"] == "allies":
        v = sum(on(p, amt) for p in allies)
        if s["even"]:
            x = sum(p.hp for p in allies) / float(sum(p.max_hp for p in allies))
            for p in allies:
                d = x * p.max_hp - p.hp
                v += d * (2.5 if inc[id(p)] >= p.hp + p.shield else 1.2 if p.hp < 0.5 * p.max_hp else 0.5) if d > 0 else 0.5 * d
        if s["then"]:
            v += sum(0.7 * s["then"]["mult"] * u.magic * u.out for e in foes if e.hp > 0)
        return v, None

    def one(p):
        a = amt
        if s["pip"]:
            a = s["pip"] * u.magic * 10.5
        if s["undo"]:
            last = p.gn.get("last")
            fresh = last is not None and last[0] >= u.gn.get("ended", 0)
            if p.hp <= 0:
                return 0.6 * p.max_hp if fresh and p.gn.get("fell") else 0.0
            a = max(a, last[1]) if fresh else a
            return on(p, a) - 3.0
        v = on(p, a)
        if s["lasts"]:
            v += 0.8 * s["lasts"] * late_ * s["lasts_x"] * max(on(p, a), 0.5 * a)
        if s["splash"]:
            near = sorted((on(x, a * s["splash"]) for x in allies if x is not p and abs(x.slot - p.slot) == 1), reverse=True)
            v += sum(near[:int(s["splash_n"]) or 1])
        return v
    return max(((one(p), p) for p in (party if s["undo"] else allies)), key=lambda x: (x[0], -x[1].slot))


def support_worth(u, s, party, foes, inc=None, one=None):
    """What a move on the band is worth, and on whom: rules_d20's sums, with what growth's fields add."""
    allies = [p for p in party if p.hp > 0]
    live = [e for e in foes if e.hp > 0]
    if inc is None:
        inc, one, _ = M.incoming(party, foes, u)
    k = s["kind"]
    due = sum(inc.values())

    def doomed(p):
        return inc[id(p)] >= p.hp + p.shield
    if k in ("heal", "revive"):
        return heal_worth(u, s, party, foes, inc)
    if k == "shield":
        amt = u.magic * s["mult"] * M.shield_more(u)
        if s["hold"]:
            return max(((0.65 * inc[id(p)] * (2.0 if doomed(p) else 1.0) if "waits" not in p.worn else 0.0, p) for p in allies),
                       key=lambda x: (x[0], -x[1].slot))
        x = trait_worth(s)
        v, t = max(((min(amt, inc[id(p)]) * (2.0 if doomed(p) else 1.0) * x if p.shield == 0 else 0.0, p) for p in allies),
                   key=lambda x: (x[0], -x[1].slot))
        if s["share_shield"] and s["share_to"] == "band":
            v += sum(min(amt * s["share_shield"], inc[id(p)]) for p in allies if p is not t and p.shield == 0)
        return v, t
    if k == "bulwark":
        amt = s["mult"] * u.max_hp * M.shield_more(u)
        if s["share_to"] == "pool":
            return (min(amt, due) * (1.5 if any(doomed(p) for p in allies) else 1.0) if not things(party, "pool") else 0.0), None
        v = min(amt, inc[id(u)]) * (2.0 if doomed(u) else 1.0) * trait_worth(s) if u.shield < 0.5 * amt else 0.0
        return v * (1.4 if s["shut"] else 1.0), None
    if k in ("taunt", "shut"):
        mine = inc[id(u)]
        others = sum(one[id(p)] * (2.0 if doomed(p) else 0.6) for p in allies if p is not u)
        v = 0.0
        if k == "taunt" or s["taunts"]:
            v = others * 0.7 if u.taunt == 0 else 0.0
        if s["jeer"]:
            v += 0.3 * sum(one.values())
        p = 0.9 if isinstance(s["shut"], (int, list, tuple)) else 0.5 + 0.12 * (s["shut_dice"] + own(u, "WALL_DICE") - 1)
        if s["shut"] is not None and not any(th.kind == "shut" for th in u.things):
            if s["shut_who"] == "band":
                v += p * sum(inc[id(x)] * (1.8 if doomed(x) else 1.0) for x in allies)
            elif s["stance"] == "behind_me" or s["taunts"]:
                v += p * sum(one.values()) * (1.0 if s["taunts"] else 1.4)
            else:
                v += 0.4 * mine
        v *= 1.0 + (0.45 * (int(s["turns"]) - 1) if s["taunts"] else 0.5 if s["shut_end"] == "beaten" else 0.0) * standing_later(u)
        if s["stance"] == "answer":
            v += p * sum(0.6 * max(x.power, 0.6 * x.magic) for x in allies if inc[id(x)] > 0)
        for r in s["ev"]:                       # whoever fails at him: about four in ten of those who show a blow at one
            if r.when == "spared":
                v += 0.4 * sum(verb_worth(u, d, e, s) for e in live if turn_worth(e) > 0 for d in r.do)
        return v + (0.4 * u.power if s["stance"] in ("away", "giant") else 0.0) + (3.0 * s["crash"] * u.max_hp / 2.0), None
    if k == "provoke":
        v = 0.0
        for e in live:
            if e.big:
                v += 0.2 * turn_worth(e)
            elif not idle(e) and e.cower == 0 and M.omen_of(e) is None:
                v += turn_worth(e) - 0.35 * s["mult"] * max(e.power, e.magic)
        return (v if u.hp > 0.35 * u.max_hp else 0.0), None
    if k == "rally":
        v = leaves_worth(u, s, live) if s["leaves"] else 0.0 if "lent" in u.worn or not s["mult"] else lent_worth(u, s["mult"], s["turns"])
        for r in s["rows"]:                     # a cry: every other hero's free Strike
            if any(d["verb"] == "strike" for d in r.do):
                v += sum(0.6 * d["x"] * 1.2 * max(p.power, 0.6 * p.magic) for d in r.do for p in allies if p is not u)
        return v, None
    if k == "mark":
        if not live or any(e.quarry > 0 for e in live):
            return 0.0, live[0] if live else None
        t = max(live, key=lambda e: (e.hp + e.shield, -e.slot))
        n, blows = s["turns"] * (0.6 + 0.4 * (own(u, "MARK_COUNT") >= 2)), sum(max(p.power, p.magic) for p in allies)
        n *= max(0.4, min(1.0, t.hp / max(1.0, 2.0 * blows)))       # it must live to be worth it
        return {"low": 0.3 * n * blows, "pack": 0.6 * n * 1.4 * u.power * (len(allies) - 1) * 0.6, "trail": 0.7 * n * sum(p.flow for p in allies),
                "bounty": 1.1 * u.power * (3 if t.big else 1)}[s["mark"]], t
    if k in ("watch", "snare"):
        return leaves_worth(u, s, live) if not things(party, k) else 0.0, None
    if k == "cover":
        if any(th.by is u and th.kind == "stance" for th in u.things):
            return 0.0, None
        doom = any(doomed(p) for p in allies)
        haven = 0.4 * due * (1.5 if doom else 1.0) if s["haven"] or s["stance"] == "haven" else 0.0
        if s["stance"] == "shared":                     # what the light takes, and that no one body takes a whole blow
            x = 0.25 + s["stance_x"] / (len(allies) + s["stance_x"])
            return x * due * (1.8 if doom else 1.0) + (1.0 - x) * haven, None
        if s["stance"] == "veil":                       # the blows at one that strike at nothing this round
            best = max(("front", "back"), key=lambda r: sum(one[id(p)] * (2.0 if doomed(p) else 1.0) for p in allies if standing(p) == r))
            g = [p for p in allies if standing(p) == best]
            if len(g) == len(allies) or not g:
                return 0.0, None
            return 0.6 * sum(one[id(p)] * (2.0 if doomed(p) else 1.0) for p in g) + 0.5 * haven, g      # (next round all go at the others)
        v = haven
        for r in s["rows"]:
            for d in r.do:
                if d["verb"] == "cower":
                    v += sum(verb_worth(u, _bare(d), e, s) for e in live)
        return v, None
    return 0.0, None


def dawn_worth(u, party, foes):
    """What a Daybreak is worth: for each undead the turns it would cower, for a living one a dazzle; and its rows."""
    live = [e for e in foes if e.hp > 0]
    v = 0.0
    for e in live:
        c = M.odds(u, e, SK["Daybreak"])[1]
        v += (c[0] + c[1]) * (M.param(u, "DAYBREAK") * 0.65 * M.shown(e, party) if e.undead and e.cower == 0 else 0.1 * u.magic)
    for r in u.ev.get("power", ()):
        v += sum(mend_worth(u, d["x"] * u.magic) * 2.0 for d in r.do if d["verb"] == "mend")
    return v, live


def choose(u, party, foes, state, worth_only=False):
    """The simulated player's action for a hero with growth: every move at its best place, the Signature when it is full, the
    class power, a Guard; the one worth the most (rules_d20's choose_action, form by form). A spell it cannot pay for counts
    if it may be paid in health and is worth twice that."""
    live = [e for e in foes if e.hp > 0]
    inc, one, grd = M.incoming(party, foes, u)
    mine = inc[id(u)]
    opts = []

    def consider(v, kind, s=None, tgt=None):
        opts.append((v, -len(opts), kind, s, tgt))
    best_locked, locked_cost, strike_at = 0.0, 0.0, None
    kit = list(u.kit) + ([u.sig] if u.sig and u.sigc >= 100 else [])
    if u.numb > 0:
        kit = kit[:1]
    elif u.cp == "Daybreak" and u.cp_uses > 0 and not own(u, "DAWN_QUICK"):
        if any(e.undead and e.cower == 0 for e in live) and (not u.dawned or any(e.big for e in live)):
            v, tgt = dawn_worth(u, party, foes)
            consider(v, "power", SK["Daybreak"], tgt)
    for s in kit:
        if not free(u, s):
            continue
        v, tgt = best_attack(u, s, foes) if s["kind"] == "attack" else support_worth(u, s, party, foes, inc, one)
        c = M.cost_of(u, s)
        hp = blood_price(u, c)
        if c <= u.mana or (hp is not None and v > 2.0 * hp and mine < u.hp - hp):
            if s["name"] == "Strike":
                strike_at = len(opts)
            if v > 0 or s["kind"] == "attack":
                consider(v - (2.0 * hp if hp else 0.0), "skill", s, tgt)
        elif v > best_locked:
            best_locked, locked_cost = v, c
    short = locked_cost - u.mana - u.flow

    def gain(g):
        return 0.5 * best_locked * min(1.0, g / short) if short > 0 and g > 0 else 0.0
    if mine > 0 or not opts:
        doomed = mine >= u.hp + u.shield
        consider((mine - grd) * (2.5 if doomed and grd < u.hp + u.shield else 0.5) + gain(K["GUARD_FLOW"] * u.flow), "guard")
    if strike_at is not None:
        v, o, kind, s, tgt = opts[strike_at]
        opts[strike_at] = (v + gain(K["STRIKE_FLOW"] * u.flow * M.ustat(u, "flow", 1.0) * D["STRIKE_FLOW_BY"].get(u.name, 1.0)), o, kind, s, tgt)
    best = max(opts, key=lambda o: (o[0], o[1]))
    if not worth_only and M.omen_on() and not (best[2] == "skill" and best[3]["kind"] in ("shut", "cover", "taunt")) and not M.saves(best, inc, u):
        ans = M.omen_answer(u, party, foes, opts)
        if ans is not None:
            return ans
    return best


def free(u, s):
    """May this move be a turn's action now? Not one that is a quick action only, and no second blow wound up while the last one
    still waits to fall. (An ally's moves are today's plain ones: they have neither field.)"""
    return s.get("quick", 0) < 99 and not (s.get("coil") and any(th.kind == "coil" for th in u.things)) and not (
        s["name"] == "Strike" and u.hero and u.gn.get("empty"))          # (THINGS) nor a shot before it is loaded again


# ---- 13. the run: plain growth, the cards offered, the forms, trophies

def forced():
    """FORCE as ({spell: form or "plain"}, {card: step})."""
    forms, cards = {}, {}
    for w in filter(None, str(D["FORCE"] or "").split(",")):
        a, _, b = w.partition(":")
        if a in CARDS:
            cards[a] = int(b or len(CARDS[a]["steps"]))
        elif b == "plain" or b in FORMS:
            forms[a] = b
        else:
            raise ValueError("FORCE: no form or card %r" % w)
    return forms, cards


def grow(u, g):
    """A hero's forms, cards and trophy put on it: g from the run's state (None: none yet), and the cards FORCE gives from
    the start. Its moves, its numbers and its rows are made again; the Armour it has for standing in a front that had nobody
    (FRONT_STAND) stays."""
    stood = u.armour - M.ustat(u, "armour", u.base_armour)
    if u.grown is None:
        plain(u)
    g = g or {}
    forms, cards = dict(g.get("forms", {})), dict(g.get("cards", {}))
    for cid, step in forced()[1].items():
        if CARDS[cid]["cls"] == u.name:
            cards.setdefault(cid, step)
    u.grown = {"forms": forms, "cards": cards, "trophy": g.get("trophy"), "first": g.get("first"), "band": g.get("band")}
    for k in T.WORN if D["THINGS"] else ():
        if g.get(k):
            u.grown[k] = g[k]
    regrow(u)
    M.restat(u)
    u.armour += stood
    most = u.cp_max
    u.cp_max = int(M.param(u, "POWER_USES")) if u.cp else 0
    u.cp_uses = min(u.cp_max, u.cp_uses + max(0, u.cp_max - most))


def plain(u):
    """Plain growth: whole points of the hero's own numbers as it levels, unasked (DATA's "plain": by class and number, so
    many points every so many levels, counted from level 2)."""
    t = DATA.get("plain", {}).get(u.name)
    if not t or not D["GROW_PLAIN"]:
        return
    n = {k: t[k][0] * ((u.level - 1) // t[k][1]) if k in t else 0 for k in ("health", "power", "magic", "mana")}
    u.max_hp += n["health"]
    u.base_hp = u.hp = u.max_hp
    u.power += n["power"]
    u.magic += n["magic"]
    u.max_mana += n["mana"]
    u.base_mana = u.max_mana


def of_use(u, card, names):
    """Is a card of any use to this hero with these spells on its bar: one of the spells it is on; the reaction, the class
    power or the status it needs (of: react, power, lays); neither named: always."""
    if card.get("on") and not any(n in names or n == u.sig["name"] for n in card["on"]):
        return False
    w = card.get("of", {})
    if (w.get("react") and u.react != w["react"]) or (w.get("power") and u.cp != w["power"]):
        return False
    return not w.get("lays") or any(s["kw"] == w["lays"] for s in u.kit + [u.sig])


def offer(u, seat, lv, state, rng):
    """One hero's card at an even level: three offered (deal), one taken (take)."""
    slots = deal(u, seat, lv, state, rng)
    return take(u, seat, lv, slots, state, rng) if slots else None


def deal(u, seat, lv, state, rng, but=()):
    """The cards offered to one hero at an even level, by name. Draws as today's offer (rules_d20's offer_cards), without a
    potion or a reroll: if the hero holds a card with a step left, one unit against UP_LEAN, and under it one pick among
    those; if a knot may be taken (it holds both its cards), one unit against KNOT_START + KNOT_STEP x the offers since that
    showed none, and under it one pick among the knots; one weighted pick for each open slot (UP_TAG_W for a tag held); if
    every slot is a step more and a new card is left, one pick among the new.
    but: a look again: the cards that were on the table, turned over for others. A slot takes one of them again only when nothing else is
    left, a knot never; and the wait for a knot, which counts offers, does not grow."""
    if not D["GROW_CARDS"]:
        return []
    g = state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})
    got, given = g["cards"], forced()[1]
    names = carried(u.name, lv, u.style, g["forms"], g.get("first"))
    mine = [CARDS[c] for c in OF_CLASS.get(u.name, ()) if c not in given]
    cards = [c for c in mine if "needs" not in c and got.get(c["id"], 0) < c.get("cap", 3) and of_use(u, c, names)]
    knots = [c for c in mine if "needs" in c and c["id"] not in got and all(got.get(n, 0) for n in c["needs"])]
    knots = [c for c in knots if c["id"] not in but]
    others = [c for c in cards if c["id"] not in but]
    tags = {CARDS[c].get("tag") for c in got}
    slots, knot = [], None
    held = [c for c in others if c["id"] in got]
    if held and rng.unit() < D["UP_LEAN"]:
        slots.append(held[rng.pick([1] * len(held))])
    if knots:
        wait = state["knotwait"].get(seat, 0)
        if rng.unit() < D["KNOT_START"] + D["KNOT_STEP"] * wait:
            knot = knots[rng.pick([1] * len(knots))]
        state["knotwait"][seat] = 0 if knot else wait if but else wait + 1
    left = [c for c in others if c not in slots]
    while len(slots) < int(state.get("offer") or D["UP_OFFER"]) - (1 if knot else 0):       # (BASE) offer: so many on this journey
        left = left or [c for c in cards if c not in slots]
        if not left:
            break
        slots.append(left.pop(rng.pick([D["UP_TAG_W"] if c["tag"] in tags else 1 for c in left])))
    if D["UP_NEW_MIN"] and slots and knot is None and all(c["id"] in got for c in slots):
        new = [c for c in others if c["id"] not in got and c not in slots] or [c for c in cards if c["id"] not in got and c not in slots]
        if new:
            slots[-1] = new[rng.pick([1] * len(new))]
    if knot is not None:
        slots.append(knot)
    return [c["id"] for c in slots]


def take(u, seat, lv, slots, state, rng):
    """One of the cards offered is taken, by the simulated player's own weighted pick."""
    got = state["grown"][seat]["cards"]
    one = slots[wants(slots, got, rng)]
    got[one] = got.get(one, 0) + 1
    M.NOTE and M.NOTE("  %s at level %d: %s, takes %s %d" % (u.name, lv, " | ".join(slots), one, got[one]))
    return one


def wants(slots, got, rng):
    """Which of these the simulated player takes, holding got: one weighted pick."""
    return rng.pick([(D["PICK_KNOT"] if "needs" in CARDS[c] else 1) * (D["PICK_HELD"] if c in got else 1) * CARDS[c].get("w", 1) for c in slots])


def evolve(party, state, rng):
    """After a mini-boss and a boss: each hero in seat order takes a form for one spell it carries that has none (its
    Signature counts). Draws, a hero: one pick of the spell and one of its form, by their weights. FORCE decides without a
    draw."""
    if not D["GROW_FORMS"]:
        return
    want = forced()[0]
    for seat, u in enumerate(party):
        if not u.hero or u.grown is None:
            continue
        g = state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})
        may = [s["name"] for s in u.kit[1:] + [u.sig] if s["name"] not in g["forms"] and OF_SPELL.get(s["name"])]
        sure = [n for n in may if want.get(n, "plain") != "plain"]
        may = [n for n in may if n not in want]
        if sure:
            spell, fid = sure[0], want[sure[0]]
        elif may:
            spell = may[rng.pick([1] * len(may))]
            fs = OF_SPELL[spell]
            fid = fs[rng.pick([FORMS[x].get("w", 1) for x in fs])]
        else:
            continue
        g["forms"][spell] = fid
        hp = u.hp
        grow(u, g)
        u.hp = min(hp, u.max_hp)
        M.NOTE and M.NOTE("  %s: %s becomes %s" % (u.name, spell, fid))


class Asked:
    """What a band is asked between two fights, a question at a time, for whoever answers in another order than the seats' (Java's rules/growth/Picks
    is this; the runs here answer at once, with evolve and offer). After a mini-boss and a boss each hero takes a form for a spell (big), at an even
    level each takes a card (levels): in seat order, forms before cards, and a card is dealt when its turn comes, after the answer before it. Those
    are the draws of evolve and deal.
    first(seat): this hero's questions come before the others', its forms, then its cards, one after another; then the others', each hero's together,
    by their seats; and at any time another may be put first. Cards that lie before a hero and are not taken stay that hero's, by its seat and their
    level: who goes on to somebody else and comes back finds the same. Where nobody is ever put first, nothing is asked in another order."""

    def __init__(self, party, state, rng):
        self.party, self.state, self.rng = party, state, rng
        self.forms, self.cards = [], []         # what is due, in the order it was said: seats, and (seat, level)
        self.dealt = {}                         # (seat, level): the cards put back untaken
        self.whose = None                       # the hero put first
        self.form = self.table = None           # what is asked now: (seat, {spell: its forms}), (seat, level, the cards on the table)

    def _state(self, seat):
        return self.state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})

    def big(self):
        """A mini-boss or a boss is down."""
        if D["GROW_FORMS"]:
            self.forms += [s for s, u in enumerate(self.party) if u.hero]
        if self.form is None:
            self._next_form()

    def levels(self, *lvs):
        """These levels bring a card each."""
        if D["GROW_CARDS"]:
            self.cards += [(s, lv) for lv in lvs for s, u in enumerate(self.party) if u.hero]
        if self.table is None:
            self._next_card()

    def first(self, seat):
        """Puts a hero first (see above); whether it has anything to be asked."""
        if self.table:
            s, lv, on = self.table
            self.cards.insert(0, (s, lv))
            self.dealt[s, lv] = on
        if self.form:
            self.forms.insert(0, self.form[0])
        self.form = self.table = None
        self.whose = seat
        self._by_hero()
        return self.asks() == seat

    def asks(self):
        """Whose question is open; None: nobody's."""
        return self.form[0] if self.form else self.table[0] if self.table else None

    def waits(self, seat):
        """Has this hero something to be asked, now or when its turn comes?"""
        if self.form and self.form[0] == seat or self.table and self.table[0] == seat:
            return True
        want, given = forced()
        if seat in self.forms and any(n not in want for n in self._plain(seat)):
            return True
        u, got = self.party[seat], self._state(seat)
        for s, lv in self.cards:
            if s == seat:
                names = carried(u.name, lv, u.style, got["forms"], got.get("first"))
                if (s, lv) in self.dealt or any("needs" not in CARDS[c] and c not in given and got["cards"].get(c, 0) < CARDS[c].get("cap", 3)
                                                and of_use(u, CARDS[c], names) for c in OF_CLASS.get(u.name, ())):
                    return True
        return False

    def _plain(self, seat):
        """The spells of this hero that have no form yet and could take one, in its bar's order, its Signature last."""
        u, got = self.party[seat], self._state(seat)["forms"]
        return [s["name"] for s in u.kit[1:] + [u.sig] if s["name"] not in got and OF_SPELL.get(s["name"])]

    def _next_form(self):
        self.form = None
        if self.whose is not None:
            self._by_hero()
        while self.form is None and self.forms and self.whose is None:
            self.form = self._forms(self.forms.pop(0))

    def _next_card(self):
        self.table = None
        if self.whose is not None:
            self._by_hero()
        while self.table is None and self.cards and self.whose is None:
            self.table = self._deal(*self.cards.pop(0))

    def _by_hero(self):
        while self.form is None and self.table is None and (self.forms or self.cards):
            due = set(self.forms) | {s for s, _ in self.cards}
            seat = self.whose if self.whose in due else min(due)
            if seat in self.forms:
                self.forms.remove(seat)
                self.form = self._forms(seat)
            else:
                one = next(c for c in self.cards if c[0] == seat)
                self.cards.remove(one)
                self.table = self._deal(*one)

    def _forms(self, seat):
        """The spells of this hero that may take a form, each with its forms; None: none (FORCE answers without a question)."""
        plain_, want = self._plain(seat), forced()[0]
        sure = next((n for n in plain_ if want.get(n, "plain") != "plain"), None)
        if sure:
            self._become(seat, sure, want[sure])
            return None
        may = {n: list(OF_SPELL[n]) for n in plain_ if n not in want}
        return (seat, may) if may else None

    def _deal(self, seat, lv):
        on = self.dealt.pop((seat, lv), None) or deal(self.party[seat], seat, lv, self.state, self.rng)
        return (seat, lv, on) if on else None

    def become(self, spell, fid):
        """The answer to a form."""
        seat, may = self.form
        assert fid in may[spell]
        self._become(seat, spell, fid)
        self._next_form()

    def _become(self, seat, spell, fid):
        u, g = self.party[seat], self._state(seat)
        g["forms"][spell] = fid
        self.worn(seat)
        M.NOTE and M.NOTE("  %s: %s becomes %s" % (u.name, spell, fid))

    def take(self, slot, worn=False):
        """The answer to a card. worn: it is put on at once, before the next is dealt, as no level-up makes this hero anew."""
        seat, lv, on = self.table
        got = self._state(seat)["cards"]
        got[on[slot]] = got.get(on[slot], 0) + 1
        M.NOTE and M.NOTE("  %s at level %d: %s, takes %s %d" % (self.party[seat].name, lv, " | ".join(on), on[slot], got[on[slot]]))
        if worn:
            self.worn(seat)
        self._next_card()

    def again(self):
        """The cards on the table are turned over for others."""
        seat, lv, on = self.table
        M.NOTE and M.NOTE("  %s at level %d: %s, looks again" % (self.party[seat].name, lv, " | ".join(on)))
        on = deal(self.party[seat], seat, lv, self.state, self.rng, on)
        if on:
            self.table = (seat, lv, on)
        else:
            self._next_card()

    def worn(self, seat):
        u = self.party[seat]
        hp = u.hp
        grow(u, self._state(seat))
        u.hp = min(hp, u.max_hp)


def after_fight(party, state):
    """What a won fight leaves on a hero for the run: a trophy it took (it is worn from the next fight on)."""
    for seat, u in enumerate(party):
        if u.hero and u.grown is not None and u.grown.get("trophy"):
            g = state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})
            if g.get("trophy") != u.grown["trophy"]:
                g["trophy"] = u.grown["trophy"]
                hp = u.hp
                grow(u, g)
                u.hp = min(hp, u.max_hp)
                M.NOTE and M.NOTE("  %s wears %s" % (u.name, TROPHIES[g["trophy"]]["name"]))
