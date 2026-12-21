#!/usr/bin/env python3
"""Growth, the second version (GROWTH=2; Claude's call of Dec 21, 2026, on Angel's words of that day: no small
percentages, "+1 fireball or bigger fireball, or fire spreads", "2-3 evolutions per spell"). The reference model's second
file: rules_d20.py plays a fight and a run, this file holds what a hero's growth changes in them. With GROWTH=0 nothing
here is called and no die is drawn.

Growth is data: rules/content/growth.json holds every form, card and knot; this file knows parts, never names. A form is
its spell with fields changed, plus rows. A card is field changes on named spells or numbers of the hero, plus rows, with
a value for each of its steps. A row is a moment (when), what must hold (if) and what it does (do).

The file, in order:
  1  the words: fields of a move, moments, conditions, verbs, selectors (FIELDS, WHENS, IFS, VERBS, WHO), and the loader
     with its validator (errors)
  2  a hero's growth turned into the moves it fights with (regrow, move)
  3  the fight in hand (Field), one use of a move (Cast), one reading of a roll on one body (Blow), what a hero lays
     (Thing), what a body wears (u.worn)
  4  where bodies stand and how they are moved
  5  damage that needs no roll, what stands between a blow and a body, falls
  6  a move's shape: the places it goes to, its rolls, later, lasting, ground
  7  rows: when, if, do
  8  the turns: what happens as a unit's turn starts, what an enemy's move meets on its way
  9  the simulated player
  10 the run: plain growth, the cards offered, the forms

Every draw is made by rules_d20's d20 and d4 on the fight's own generator. Growth adds no draw to the order inside one
roll; it adds rolls (each drawn as any move is) and, in the run, picks, and each says where it stands.
"""
import json
import os

M = D = K = SK = None               # rules_d20 and its tables, bound at the end of its import (bind)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "growth.json")
DATA, FORMS, CARDS, BASE = {}, {}, {}, {}
OF_SPELL, OF_CLASS = {}, {}         # a spell's forms in the file's order; a class's cards and knots in the file's order

MISS, GRAZE, HIT, CRIT = 0, 1, 2, 3

# ---- 1. the words

# What a move may have beside rules_d20's own fields (SK's), and what it has when nothing says otherwise.
FIELDS = dict(
    dice=1,             # so many rolls, each a blow of its own with its own d20
    each=1.0,           # ... each at this share of the move
    spread="round",     # ... "round": the target, then the next enemies in ring order, round again; "one": all at the
                        # target, and once it has fallen at the next
    extra=(),           # shares: the whole move comes again at once, once a share, at the next place, with a new die
    splash=0.0,         # a share off the same die to bodies beside the target,
    splash_to="beside",     # ... which: "beside", "rank", "behind", "other" (the other rank), "all",
    splash_n=0,         # ... so many of them at the most (0: one for beside and behind, all for the rest),
    splash_kw=0,        # ... and 1: the splash brings the move's status too
    later=0,            # it lands at the start of the caster's n-th next turn, on the place chosen now
    lasts=0,            # it comes again at the start of each of the caster's next n turns, on the same place, free
    ground=None,        # "fire", "ice", "light", "broken": what it leaves under the rank it struck,
    ground_t=0,         # ... for so many of the caster's next turns,
    ground_x=0,         # ... how strong (each kind says what this is)
    crit_face=0,        # this move crits so many faces lower (never below 16)
    edge=0,             # 1: this move's roll keeps the higher of two; -1: the lower
    sure=0,             # 1: it cannot miss: a miss is a graze
    quick=0,            # so many times a fight it may be the turn's quick action
    swell=None,         # a share more by a count: {"by", "x", "max"} (SWELLS)
    # a shield it puts on an ally
    thorns=0.0,         # each blow that lands on its bearer hurts the sender for this share of it
    burst=0.0,          # as it ends it hurts their front rank for this share of what it took
    mirror=0,           # so many blows are thrown back whole
    catch=0.0,          # a blow that would fell its bearer leaves 1 health, mended by this share of the caster's Magic
    wander=0.0,         # as it ends it goes on to the most hurt ally at this share of itself
    grow=0.0,           # each time its bearer's turn starts it grows by this share of itself
    stead=0,            # its bearer takes no Stagger and no Buffet and is not moved
    store=0.0,          # this share of what it soaks waits and is added to its bearer's next blow
    # a mend
    regen=0.0,          # this share of the mend again at the start of each of the ally's next turns,
    regen_t=0,          # ... so many
    raises=0.0,         # it also stands a fallen ally up, at this share of its health
    overflow=0,         # what one does not need flows on to the next most hurt
    even=0,             # the band's health is shared out evenly first
    # the whole band
    stance=None,        # a word that holds for the band until the caster's turns-th next turn (STANCES)
    stance_x=0.0,       # ... how strong
    stance_t=0,         # ... its turns, for an attack that leaves one (0: the move's turns)
    leaves=None,        # what stays beside the band: {"what", "turns", "n", "x", ...} (LEAVES)
    rows=(),            # the form's own rows
    form=None,          # the form's id
)
SPREADS = ("round", "one")
SPLASHES = ("beside", "rank", "behind", "other", "all")
GROUNDS = ("fire", "ice", "light", "broken")
SWELLS = ("wounds", "struck", "row", "foes", "burning")
STANCES = ("phalanx", "answer", "behind_me", "shared", "undying", "guarded", "bent", "hallowed")
LEAVES = ("beast", "wall", "banner", "snare")
AREAS = ("front", "back", "rank", "line", "both")
REACHES = (None, "arrow", "thrown")

# When a row is read. Of a blow of the hero's, on each body its roll reaches: any, lands (a graze or more), hit (a hit or a
# crit), crit, graze, miss, kill. Of a whole move: whole. Of the fight: turn (the hero's turn starts), struck (a blow lands
# on the hero), spared (a blow at the hero misses or grazes), falls (an enemy falls, whatever felled it), ally_struck,
# ally_falls, shield_ends (a shield the hero laid ends), power (its class power is used), react (its reaction fired),
# sidestep, flip, potion, guard, dawn (Daybreak held somebody).
BLOW_WHENS = ("any", "lands", "hit", "crit", "graze", "miss", "kill")
WHENS = BLOW_WHENS + ("whole", "turn", "struck", "spared", "falls", "ally_struck", "ally_falls", "shield_ends", "power",
                      "react", "sidestep", "flip", "potion", "guard", "dawn")
IFS = ("skill", "reach", "element", "target", "tgt_status", "tgt_not", "att_status", "tgt_kind", "tgt_aims", "tgt_marked",
       "tgt_quarry", "tgt_big", "tgt_told", "tgt_under", "tgt_over", "alone", "self_under", "afterglow", "follow", "once",
       "times", "hits", "splash", "worn", "fallen")
STATIC_IFS = ("skill", "reach", "element", "target")      # read once, as the hero's moves are made
ONCE = ("cast", "turn", "round", "fight")
STATUSES = ("burn", "chill", "buffet", "stagger", "dazzle")
WHO = ("beside", "rank", "behind", "others", "all_hit", "another", "all", "self", "hurt", "neighbour", "band", "allies",
       "ally")
VERBS = {}                          # name -> (the function, the arguments it takes)
ARGS = ("verb", "who", "x", "of", "turns", "n", "s", "big", "max", "kind", "to", "src")


def verb(name, *args):
    def put(fn):
        VERBS[name] = (fn, set(args))
        return fn
    return put


def bind(m):
    """rules_d20 calls this at the end of its import."""
    global M, D, K, SK
    M, D, K, SK = m, m.D, m.K, m.SK
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def load(data):
    """Takes a growth file: refuses it whole, naming every word it does not know."""
    err = errors(data)
    if err:
        raise ValueError("rules/content/growth.json names what the model does not know: " + "; ".join(err[:40]))
    DATA.clear()
    DATA.update(data)
    FORMS.clear()
    FORMS.update((x["id"], x) for x in data["forms"])
    CARDS.clear()
    CARDS.update((x["id"], x) for x in data["cards"] + data["knots"])
    BASE.clear()
    BASE.update((x["spell"], x) for x in data.get("base", ()))
    OF_SPELL.clear()
    for x in data["forms"]:
        OF_SPELL.setdefault(x["base"], []).append(x["id"])
    OF_CLASS.clear()
    for x in data["cards"] + data["knots"]:
        OF_CLASS.setdefault(x["cls"], []).append(x["id"])


def spells_of(cls):
    """Every spell a class may learn, and its Signature."""
    t = M.RANGER_T if cls == "Ranger" else M.HEROES[cls]
    return [n for lv, n in t["kit"] if n != "Strike"] + [M.SIG_OF.get(cls) or t["sig"]]


LINE, STEP_LINE = 60, 44            # the longest a form's line and a card's step may be, for a phone


def errors(data):
    """Everything in a growth file the model cannot play: an unknown field, moment, condition, verb, argument, selector,
    status, spell, class, card or number; a value by step that does not have one entry a step; a line too long."""
    err = []
    known = set(SK)
    ids = set()

    def value_ok(at, name, v):
        good = {"spread": SPREADS, "splash_to": SPLASHES, "ground": GROUNDS + (None,), "stance": STANCES + (None,),
                "area": AREAS + (None,), "reach": REACHES, "kw": STATUSES + (None,), "element": ELEMENTS + (None,),
                "target": ("one", "all", "ally", "allies", "self", "enemy")}.get(name)
        if good is not None and v not in good:
            err.append("%s: %s %r" % (at, name, v))
        if name == "swell" and v is not None and (v.get("by") not in SWELLS or set(v) - {"by", "x", "max"}):
            err.append("%s: swell %r" % (at, v))
        if name == "leaves" and v is not None and (v.get("what") not in LEAVES or set(v) - LEAVE_ARGS):
            err.append("%s: leaves %r" % (at, v))

    def fields_ok(at, fields):
        for k, v in fields.items():
            if k not in FIELDS and k not in M.SK["Strike"]:
                err.append("%s: field %r" % (at, k))
            else:
                value_ok(at, k, v)

    def verbs_ok(at, do, cap):
        for d in do:
            v = d.get("verb")
            if v not in VERBS:
                err.append("%s: verb %r" % (at, v))
                continue
            for a in set(d) - {"verb", "who", "big"} - VERBS[v][1]:
                err.append("%s: %s takes no %r" % (at, v, a))
            w = d.get("who")
            if w is not None and w not in WHO and not (w.startswith("with:") and w[5:] in STATUSES):
                err.append("%s: who %r" % (at, w))
            for a in ("x", "turns", "n", "max"):
                if isinstance(d.get(a), list) and len(d[a]) != cap:
                    err.append("%s: %s's %s needs one value a step" % (at, v, a))
            if "s" in d:
                for s in ([d["s"]] if isinstance(d["s"], str) else d["s"]):
                    if s not in STATUSES and s != "all":
                        err.append("%s: status %r" % (at, s))
            if "big" in d:
                verbs_ok(at + " big", d["big"], cap)

    def rows_ok(at, rows, cap):
        for i, r in enumerate(rows):
            a = "%s row %d" % (at, i)
            if set(r) - {"when", "faces", "if", "do", "from", "to"}:
                err.append("%s: %r" % (a, sorted(set(r) - {"when", "faces", "if", "do", "from", "to"})))
            if r.get("when") not in WHENS:
                err.append("%s: when %r" % (a, r.get("when")))
            fc = r.get("faces", [1, 20])
            if isinstance(fc[0], list) and len(fc) != cap:
                err.append("%s: faces need one pair a step" % a)
            for k, v in r.get("if", {}).items():
                if k not in IFS:
                    err.append("%s: if %r" % (a, k))
                elif k == "skill" and any(x not in known for x in v):
                    err.append("%s: skill %r" % (a, v))
                elif k in ("tgt_status", "tgt_not", "att_status") and any(x not in STATUSES for x in M._listed(v)):
                    err.append("%s: status %r" % (a, v))
                elif k == "once" and v not in ONCE:
                    err.append("%s: once %r" % (a, v))
            verbs_ok(a, r.get("do", []), cap)

    def key_ok(key):
        if key in M.PARAM_KEYS or key in M.STAT_KEYS or key in PLAIN_KEYS:
            return True
        field, at, sel = key.partition("@")
        if not at or (field not in FIELDS and field not in M.SK["Strike"]):
            return False
        if sel == "all" or sel in known:
            return True
        kind, _, val = sel.partition(":")
        return (kind == "element" and val in ELEMENTS) or (kind == "kw" and val in STATUSES) or (
            kind == "target" and val in ("one", "all")) or (kind == "kind" and val in {x["kind"] for x in SK.values()})

    for x in data.get("base", ()):
        if x.get("spell") not in known:
            err.append("base: spell %r" % x.get("spell"))
        fields_ok("base %s" % x.get("spell"), x.get("fields", {}))
        rows_ok("base %s" % x.get("spell"), x.get("rows", []), 1)
    for x in data["forms"]:
        at = x.get("id")
        if at in ids:
            err.append("%s: twice" % at)
        ids.add(at)
        if x.get("cls") not in M.CLASSES or x.get("base") not in spells_of(x["cls"]):
            err.append("%s: class %r, base %r" % (at, x.get("cls"), x.get("base")))
        if not x.get("line") or len(x["line"]) > LINE:
            err.append("%s: line of %d (%d at most)" % (at, len(x.get("line") or ""), LINE))
        fields_ok(at, x.get("fields", {}))
        rows_ok(at, x.get("rows", []), 1)
    names = {x.get("id") for x in data["cards"]}
    for x in data["cards"] + data["knots"]:
        at, cap = x.get("id"), x.get("cap", 1 if "needs" in x else 3)
        if at in ids:
            err.append("%s: twice" % at)
        ids.add(at)
        if x.get("cls") not in M.CLASSES:
            err.append("%s: class %r" % (at, x.get("cls")))
        if len(x.get("steps", ())) != cap or any(not s or len(s) > STEP_LINE for s in x.get("steps", ())):
            err.append("%s: %d steps of at most %d letters: %r" % (at, cap, STEP_LINE, [len(s) for s in x.get("steps", ())]))
        for n in x.get("needs", ()):
            if n not in names:
                err.append("%s: needs %r" % (at, n))
        for n in x.get("on", ()):
            if n not in known:
                err.append("%s: on %r" % (at, n))
        for m in x.get("mods", ()):
            if not key_ok(m.get("key", "")):
                err.append("%s: key %r" % (at, m.get("key")))
            ops = [o for o in ("add", "mul", "set") if o in m]
            if len(ops) != 1 or not isinstance(m[ops[0]], list) or len(m[ops[0]]) != cap:
                err.append("%s: %r needs one of add, mul, set with one value a step" % (at, m.get("key")))
        rows_ok(at, x.get("rows", []), cap)
    for cls, t in data.get("plain", {}).items():
        if cls not in M.CLASSES or set(t) - {"health", "power", "magic", "mana"}:
            err.append("plain: %s %r" % (cls, t))
    return err


ELEMENTS = ("fire", "ice", "earth", "storm", "light", "void")
LEAVE_ARGS = {"what", "turns", "n", "x", "name", "kw", "kw_turns", "element", "stat"}
PLAIN_KEYS = ()                     # numbers of a hero that only growth reads, by name (filled as the parts need them)


# ---- 2. a hero's growth turned into the moves it fights with

class Row:
    """One row as a hero holds it: its card's or form's name, its moment, its faces, its conditions, what it does, with
    every value at the step held."""
    __slots__ = ("src", "key", "when", "lo", "hi", "cond", "do")

    def __init__(self, src, key, when, lo, hi, cond, do):
        self.src, self.key, self.when, self.lo, self.hi, self.cond, self.do = src, key, when, lo, hi, cond, do


def at_step(d, step):
    """A verb with its values by step read at this one."""
    out = {}
    for k, v in d.items():
        if k in ("x", "turns", "n", "max") and isinstance(v, list):
            v = v[step - 1]
        elif k == "big":
            v = [at_step(b, step) for b in v]
        out[k] = v
    return out


def rows_at(src, rows, step):
    """The rows a card or a form gives at this step, in the file's order."""
    out = []
    for i, r in enumerate(rows):
        if not r.get("from", 1) <= step <= r.get("to", 99):
            continue
        fc = r.get("faces", (1, 20))
        lo, hi = fc[step - 1] if isinstance(fc[0], (list, tuple)) else fc
        out.append(Row(src, (src, i), r["when"], lo, hi, r.get("if", {}), [at_step(d, step) for d in r["do"]]))
    return out


def picks(sel, s):
    """Does a mod's selector (what stands behind the @) pick this move, as its form left it?"""
    if sel == "all" or sel == s["name"]:
        return True
    kind, _, val = sel.partition(":")
    return bool(val) and s.get(kind) == val and (kind != "target" or s["kind"] == "attack")


def folded(base, ops):
    """A value with its changes: the last set, else the base and the adds, times each mul (rules_d20's combine; a list
    grows by an add)."""
    sets = [x for op, x in ops if op == "set"]
    if sets:
        return sets[-1]
    out = base
    for op, x in ops:
        if op == "add":
            out = tuple(out) + tuple(x) if isinstance(out, (list, tuple)) else out + x
    for op, x in ops:
        if op == "mul":
            out = out * x
    return out


_MOVES = {}                         # moves already made: (spell, form, cards) -> the move


def forget():
    """The moves made so far are made again (a number of a spell, or the content, changed)."""
    _MOVES.clear()


def move(name, forms, cards, who=None):
    """The spell as this hero casts it: today's spell, what growth changes of the plain one (base), its form's fields, then
    the changes of the hero's cards in the order taken; and the rows a roll of it reads: the cards', then the form's."""
    key = (name, forms.get(name), tuple(cards.items()), who)
    s = _MOVES.get(key)
    if s is not None:
        return s
    s = dict(FIELDS)
    s.update(SK[name])
    s["by"] = {}                    # which card or form set a field, for the log and the stage
    own = []
    b = BASE.get(name)
    if b:
        s.update(b.get("fields", {}))
        own += rows_at(name, b.get("rows", ()), 1)
    fid = forms.get(name)
    if fid:
        s.update(FORMS[fid].get("fields", {}))
        s["form"] = fid
        s["by"] = {k: fid for k in FORMS[fid].get("fields", {})}
        own += rows_at(fid, FORMS[fid].get("rows", ()), 1)
    ops, by = {}, {}
    for cid, step in cards.items():
        for m in CARDS[cid].get("mods", ()):
            field, at, sel = m["key"].partition("@")
            if at and picks(sel, s):
                op = next(o for o in ("add", "mul", "set") if o in m)
                if m[op][step - 1] is None:         # a step that does not touch it yet
                    continue
                ops.setdefault(field, []).append((op, m[op][step - 1]))
                by[field] = cid
    for field, lst in ops.items():
        s[field] = folded(s[field], lst)
    s["by"].update(by)
    rows = []
    for cid, step in cards.items():
        rows += rows_at(cid, CARDS[cid].get("rows", ()), step)
    s["rows"] = [r for r in rows + own if (r.when in BLOW_WHENS or r.when == "whole") and could(r, s, who)]
    s["ev"] = [r for r in own if r.when not in BLOW_WHENS and r.when != "whole"]
    _MOVES[key] = s
    return s


def reach_word(name, s, bolt):
    r = "spell" if s["stat"] == "magic" or (s["name"] == "Strike" and bolt) else s["reach"]
    if s["name"] == "Strike" and M.STRIKE_REACH.get(name):
        r = M.STRIKE_REACH[name]
    return {None: "blade", "thrown": "blade"}.get(r, r)


def could(r, s, who):
    """The conditions of a row that a move settles for good: the spell, its reach, its element, its target."""
    c = r.cond
    if "skill" in c and s["name"] not in c["skill"]:
        return False
    if "reach" in c and reach_word(who, s, who in ("Mage", "Healer")) != c["reach"]:
        return False
    if "element" in c and (s["element"] or ("light" if who == "Healer" and s["name"] == "Strike" else None)) != c["element"]:
        return False
    return "target" not in c or s["target"] == c["target"]


def carried(name, level, style, forms):
    """The spells a hero carries at a level with GROWTH, its Strike first: learned a level at a time; past CARRY one goes,
    the first of LET_GO's order that has no form, the new one too. No spell takes another's place by itself (the Mage's
    Explosion stands beside her Fireball)."""
    kit = M.template(name, style)["kit"]
    out = []
    for lv in range(1, level + 1):
        for at, n in kit:
            if at != lv or n in out:
                continue
            if len(out) < 1 + D["CARRY"]:
                out.append(n)
                continue
            five = [x for x in out if x != "Strike"] + [n]
            let = next((x for x in LET_GO[name] if x in five and x not in forms), None)
            if let is not None and let != n:
                out[out.index(let)] = n
    return out


# What the simulated player lets go as a fifth spell comes, first to last: those it used least (an evolved one never goes)
LET_GO = {"Tank": ("Taunt", "Slam", "Hold the Line", "Bulwark", "Shield Bash"),
          "Warrior": ("Rally", "Sunder", "Shatter", "Cleave", "Heavy Blow"),
          "Mage": ("Explosion", "Earth Armor", "Frost Bolt", "Lava Wave", "Black Hole", "Fireball"),
          "Healer": ("Circle", "Sanctuary", "Ward", "Smite", "Mend"),
          "Ranger": ("Quarry", "Pinning Shot", "Arrow Rain", "Piercing Shot", "Aimed Shot")}


def regrow(u):
    """A hero's moves, Signature, numbers and event rows, made from its forms and cards (u.grown)."""
    g = u.grown
    forms, cards = g["forms"], g["cards"]
    u.kit = [move(n, forms, cards, u.name) for n in carried(u.name, u.level, u.style, forms)]
    u.sig = move(u.sig["name"], forms, cards, u.name)
    mods = list(u.price)
    ev = {}
    for cid, step in cards.items():
        for m in CARDS[cid].get("mods", ()):
            if "@" not in m["key"]:
                op = next(o for o in ("add", "mul", "set") if o in m)
                if m[op][step - 1] is not None:
                    mods.append({"key": m["key"], op: m[op][step - 1]})
        for r in rows_at(cid, CARDS[cid].get("rows", ()), step):
            if r.when not in BLOW_WHENS and r.when != "whole":
                ev.setdefault(r.when, []).append(r)
    for s in u.kit + [u.sig]:
        for r in s["ev"]:
            ev.setdefault(r.when, []).append(r)
    u.ev, u.mods = ev, mods


def strike_of(u):
    """The free action as this unit does it: a hero's own Strike, changed by its cards; anyone else's plain one."""
    if u.hero and u.kit and u.kit[0]["name"] == "Strike":
        return u.kit[0]
    return SK["Strike"]


# ---- 3. the fight in hand

class Field:
    """The fight in hand: both sides, the dice, the log and the tallies. u.f of every unit in it."""

    def __init__(self, party, foes, state=None):
        self.party, self.foes = party, foes
        self.state = state if state is not None else {"potions": 0}
        self.rng = self.log = self.res = None

    def say(self, line):
        self.log and self.log(line)

    def tell(self, u, src, what):
        """A card's or a form's own line: whose, which, what happened."""
        self.log and self.log("    %s's %s: %s" % (u.name, src, what))

    def count(self, what, n=1):
        g = self.res.setdefault("g", {})
        g[what] = g.get(what, 0) + n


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


class Cast:
    """One use of a move, whole: every roll it throws."""

    def __init__(self, u, s, free=False):
        self.u, self.s, self.free = u, s, free
        self.shares, self.mains = {}, set()     # of the roll in hand: each body's share, and which are no splash
        self.hit, self.hits, self.kills, self.rolls = [], 0, 0, 0     # bodies a blow landed on; hits and crits; falls
        self.glowed = self.fed = self.drawn = False     # Afterglow, the weakness's mana, Kill Draw: once a cast each
        self.pips = 0               # taken off told blows by this cast (two at the most)
        self.fired = set()          # rows with "once": "cast"
        self.again = []             # casts more its rows asked for: (the row's name, where)
        self.strikers = []          # free Strikes its rows asked for: (who, the row's name)
        self.place = None


class Blow:
    """One reading of a roll on one body, as the rows and the verbs read it; for an event of the fight, what it is about."""
    __slots__ = ("u", "tgt", "skl", "deg", "kept", "dmg", "before", "main", "share", "cast", "kill", "fired", "follow",
                 "echo", "took", "paid", "ally", "back")

    def __init__(self, u, tgt, skl=None, deg=HIT, kept=20, dmg=0, cast=None, before=None, main=True, share=1.0, ally=None):
        self.u, self.tgt, self.skl, self.deg, self.kept, self.dmg, self.cast = u, tgt, skl, deg, kept, dmg, cast
        self.ally = ally            # the member of the band an event is about (who was struck, who fell); None: nobody
        self.before = M.statuses(tgt) if before is None and tgt is not None else before or set()
        self.main, self.share, self.kill, self.fired = main, share, False, set()
        self.follow = self.echo = False
        self.took, self.paid, self.back = 0.0, 0.0, 0


class Thing:
    """What a hero has laid and what still has turns to run: a delayed or lasting cast, ground under a rank, a stance of the
    band, a beast, a wall, a banner, a snare. It counts down as its owner's turn starts and ends when its owner falls."""

    def __init__(self, kind, by, turns, src, **x):
        self.kind, self.by, self.turns, self.src = kind, by, turns, src
        self.rank = self.body = self.s = self.name = None
        self.n, self.x, self.amt = 0, 0.0, 0.0
        self.__dict__.update(x)


def lay(u, th, f):
    u.things.append(th)
    f.count("laid:" + th.src)
    return th


def ends(th, f):
    if th in th.by.things:
        th.by.things.remove(th)


def things(team, kind, name=None):
    """What this side's living heroes have laid of a kind, in seat order, each hero's in the order laid."""
    return [th for u in team if u.hp > 0 for th in u.things if th.kind == kind and (name is None or th.name == name)]


def stance(team, name):
    """The first stance of this name that holds for this side, or None."""
    for u in team:
        if u.things and u.hp > 0:
            for th in u.things:
                if th.kind == "stance" and th.name == name:
                    return th
    return None


def wear(t, name, turns, by, src, **x):
    """A mark on a body: how many of its own turns it lasts, who laid it, what it carries. A second of the same name takes
    the longer time and the newer rest."""
    was = t.worn.get(name)
    t.worn[name] = dict(x, turns=max(turns, was["turns"]) if was else turns, by=by, src=src)


# ---- 4. where bodies stand

def standing(u):
    return u.at or u.rank


def front_holds(u):
    """Does another living body of u's side stand in the front rank?"""
    return any(x is not u and x.hp > 0 and (x.at or x.rank) == "front" for x in u.team)


def walks(e):
    """A body moved out of its own rank spends its next action walking back, while another of its side stands in front
    (with nobody else there, back and front are one, and it fights from where it is)."""
    return e.at is not None and e.at != e.rank and front_holds(e)


RANK_WORD = {"back": "is thrown into the back rank", "front": "is dragged into the front rank"}


def put(u, t, rank, f, src):
    """Moves a body into a rank. Not a big one, not one that has just walked back (braced), not one held steadfast. The
    move it showed waits for its walk back. True if it moved."""
    if t.hp <= 0 or standing(t) == rank or t.big or "braced" in t.worn or stead(t):
        return False
    t.at = None if rank == t.rank else rank
    f.count("moved")
    f.tell(u, src, "%s %s" % (t.name, RANK_WORD[rank]))
    return True


def stead(t):
    """Is this ally held steadfast by its shield (no Stagger, no Buffet, no move)?"""
    return t.aegis is not None and t.shield > 0 and bool(t.aegis["stead"])


def ring(t, pool):
    """The enemies in the order a move goes round them, from its target: the target's rank by seat from the target on and
    round, then the other rank by seat."""
    here = [x for x in pool if standing(x) == standing(t)]
    there = [x for x in pool if standing(x) != standing(t)]
    here.sort(key=lambda x: (x.slot < t.slot, x.slot))
    there.sort(key=lambda x: x.slot)
    return here + there


def beside(t):
    """The body beside t in its rank: the next living one by seat, round again; or None."""
    for x in ring(t, [x for x in t.team if x.hp > 0 and x is not t]):
        return x if standing(x) == standing(t) else None
    return None


# ---- 5. damage that needs no roll, what stands between a blow and a body, falls

def cut(t, f):
    """What a big enemy suffers in place of a lost turn: its next move does TOPPLE_BOSS of its damage, as a Topple's."""
    t.topcut = D["TOPPLE_BOSS"]


def bite(u):
    """One bite of a Burn of u's."""
    return max(1, int(K["BURN_MULT"] * u.magic * u.out + 0.5))


def lower(t, n, by, f):
    """n damage reaches t: its shield soaks first, then its health falls (rules_d20's deal), then what catches a fall is
    read, and a shield that is spent ends. What the shield took."""
    had = t.shield
    M.deal(t, n, by)
    took = had - t.shield
    if t.aegis is not None:
        t.aegis["took"] += took
    if took > 0 and t.side == 0:
        stored(t, took, f)
    if t.hp == 0 and t.side == 0:
        caught(t, had > 0, f)
    if t.aegis is not None and had > 0 and t.shield <= 0.0:
        shield_ends(t, f)
    return took


def stored(t, took, f):
    """What a shield of this kind soaks waits for its bearer's next blow (Thing "store" is the count)."""
    if t.aegis is not None and t.aegis.get("store"):
        t.gn["store"] = t.gn.get("store", 0.0) + took * t.aegis["store"]


def caught(t, shielded, f):
    """A blow that would fell an ally leaves it at 1 while nobody can fall (the stance), or once while its shield catches
    a fall: that shield ends, and the ally is mended by its share of the caster's Magic."""
    th = stance(t.team, "undying")
    if th is not None:
        t.hp, t.killer = 1, None
        f.count("caught")
        f.tell(th.by, th.src, "%s cannot fall (1 left)" % t.name)
        return
    ag = t.aegis
    if ag is not None and ag["catch"] and shielded:
        t.hp, t.killer = 1, None
        f.count("caught")
        by, x, src = ag["by"], ag["catch"], ag["src"]
        t.aegis, t.shield, t.shield_t = None, 0.0, 0
        amt = int(x * by.magic * M.mend_more(by) + 0.5)
        M.mend(by, t, amt)
        f.tell(by, src, "%s is caught and mended (%d)" % (t.name, t.hp))


def harm(u, t, amt, f, src, b=None, word="takes %d"):
    """Damage with no roll of its own (never under 1): off a shield first, then the health. It puts a Zombie down for
    good: only a roll leaves one standing."""
    if t.hp <= 0 or amt <= 0:
        return 0
    n = max(1, int(amt + 0.5))
    lower(t, n, u, f)
    f.count("harm:" + src, n)
    f.tell(u, src, ("%s " + word + " (%d left)") % (t.name, n, t.hp))
    fallen(t, u, b, f)
    return n


def fallen(t, by, b, f):
    """A body that stands no more is told of once, whatever felled it. An enemy's: the rows of falls, hero by hero in seat
    order. A hero's: what it laid ends with it, then the other heroes' rows of ally_falls."""
    if t.hp > 0 or t.gn.get("fell"):
        return
    t.gn["fell"] = True
    if t.side == 1:
        for h in t.opp:
            if h.hp > 0:
                event(h, "falls", Blow(h, t, b.skl if b else None, cast=b.cast if b else None), f)
    else:
        for th in list(t.things):
            ends(th, f)
        for h in t.team:
            if h.hp > 0 and h is not t:
                event(h, "ally_falls", Blow(h, None, ally=t), f)


def up(p):
    """An ally stands again: its fall is over."""
    p.gn.pop("fell", None)


def shield(u, t, amt, turns, f, src, s=None):
    """A shield on an ally: the larger holds, for these turns; its traits (thorns, a burst, a mirror, ...) are the newer
    one's. s: the move that gives it, whose fields say the traits."""
    t.shield, t.shield_t = max(t.shield, amt), max(t.shield_t, turns)
    if s is not None and any(s[k] for k in TRAITS):
        t.aegis = dict({k: s[k] for k in TRAITS}, by=u, src=src, took=0.0, full=t.shield, turns=turns)
    elif s is not None:
        t.aegis = None


TRAITS = ("thorns", "burst", "mirror", "catch", "wander", "grow", "stead", "store")


def shield_ends(t, f):
    """A shield with traits ends, broken or out of turns: it bursts over their front rank for its share of what it took;
    it goes on to the most hurt ally at its share of what it was; then the rows of shield_ends of who laid it."""
    ag, t.aegis = t.aegis, None
    if ag is None:
        return
    t.shield, t.shield_t = 0.0, 0
    u, src = ag["by"], ag["src"]
    if ag["burst"] and ag["took"] > 0:
        f.count("burst")
        f.tell(u, src, "%s's shield bursts" % t.name)
        for e in M.front(u.opp):
            harm(u, e, ag["took"] * ag["burst"], f, src)
    if ag["wander"] and u.hp > 0:
        p = M.most_hurt([x for x in t.team if x is not t])
        amt = ag["full"] * ag["wander"]
        if p is not None and amt >= 1.0:
            p.shield, p.shield_t = max(p.shield, amt), max(p.shield_t, ag["turns"])
            p.aegis = dict(ag, took=0.0, full=p.shield)
            f.count("wander")
            f.tell(u, src, "the shield goes on to %s" % p.name)
    if u.hp > 0:
        event(u, "shield_ends", Blow(u, None, ally=t), f)


# ---- 6. a move's shape

def scaled(s, share):
    """The move at a share of its size, for the simulated player's sums."""
    if share == 1.0:
        return s
    got = s.setdefault("_at", {})
    if share not in got:
        got[share] = dict(s, mult=s["mult"] * share)
    return got[share]


def place_of(s, tgt):
    """The place a choice names: a body, the rank a set of bodies stands in, or everyone."""
    if not isinstance(tgt, list):
        return ("body", tgt)
    if s["area"] in ("front", "back", "rank"):
        return ("rank", standing(tgt[0]))
    return ("all", None)


def targets_at(u, s, place):
    """Whom a roll of this move reaches at a place now. A body that has fallen, or that the move cannot reach any more,
    gives its place to the next in ring order that it can; a rank that has emptied, to whoever is left. [] if nobody."""
    kind, x = place
    live = [e for e in u.opp if e.hp > 0]
    if not live:
        return []
    if kind == "all":
        return live
    if kind == "rank":
        return [e for e in live if standing(e) == x] or live
    pool = M.cands(u, s, u.opp)
    t = x if x in pool else (ring(x, pool) or [None])[0]
    if t is None:
        return []
    return [t] + (M.behind(t) if s["area"] == "line" else [])


def splashed(u, s, tg):
    """The bodies a splash reaches beside these targets, in ring order from the first; splash_n of them at the most."""
    if not s["splash"]:
        return []
    t, to = tg[0], s["splash_to"]
    rest = ring(t, [e for e in u.opp if e.hp > 0 and e not in tg])
    if to in ("beside", "rank"):
        rest = [e for e in rest if standing(e) == standing(t)]
    elif to == "other":
        rest = [e for e in rest if standing(e) != standing(t)]
    elif to == "behind":
        rest = [e for e in M.behind(t) if e not in tg]
    n = int(s["splash_n"]) or (1 if to in ("beside", "behind") else 0)
    return rest[:n] if n else rest


def next_place(u, s, place, i):
    """Where the i-th cast more of an extra goes: another body in ring order from the first (round again when there are
    fewer), the other rank (the same one when nobody stands there), or everyone again. None: nobody is left."""
    kind, x = place
    live = [e for e in u.opp if e.hp > 0]
    if not live:
        return None
    if kind == "body":
        pool = M.cands(u, s, u.opp)
        rg = ring(x, pool if x in pool else pool + [x])
        rg = [e for e in rg if e in pool]
        if not rg:
            return None
        first = 1 if rg[0] is x else 0          # the first target fallen: the next in the ring is already another
        return ("body", rg[(i - 1 + first) % len(rg)])
    if kind == "rank":
        other = "back" if x == "front" else "front"
        if i % 2 and any(standing(e) == other for e in live):
            return ("rank", other)
    return place


NTH = ("", "second", "third", "fourth", "fifth", "sixth")


def throw(u, s, place, c, f):
    """Every roll of one use of a move, in this order: its own dice at the place; then for each share of extra the same at
    the next place; after each of these the casts its rows asked for (again); then the rows of the whole move, and the casts
    those asked for; then the ground it leaves; then the free Strikes its rows asked for."""
    c.place = place
    rank = standing(place[1]) if place[0] == "body" else place[1]
    for i, sh in enumerate((1.0,) + tuple(s["extra"])):
        pl = place if i == 0 else next_place(u, s, place, i)
        if pl is None or u.hp <= 0:
            break
        if i:
            f.count("extra")
            f.tell(u, s["by"].get("extra", s["name"]), "a %s %s" % (NTH[min(i, 5)], s["name"]))
        volley(u, s, pl, sh, c, f)
        repeats(u, s, c, f)
    b = Blow(u, place[1] if place[0] == "body" else None, s, cast=c)
    b.kill = c.kills > 0
    for r in s["rows"]:
        if r.when == "whole" and r.lo <= 1 and holds(r, u, b, f):
            do(u, r, b, f)
    repeats(u, s, c, f)
    if s["ground"] and u.hp > 0:
        leave_ground(u, s["ground"], rank, s["ground_t"], s["ground_x"], f, s["by"].get("ground", s["name"]))
    if s["leaves"] and u.hp > 0:
        leave(u, s, f)
    if s["stance"] and u.hp > 0:
        lay(u, Thing("stance", u, int(s["stance_t"] or s["turns"]), s["by"].get("stance", s["name"]), name=s["stance"], x=s["stance_x"]), f)
    strikers(c, f)


def repeats(u, s, c, f):
    """The casts more that rows asked for, one after another: a new die, at the full size or the share the row names."""
    while c.again and u.hp > 0 and any(e.hp > 0 for e in u.opp):
        src, pl, sh = c.again.pop(0)
        f.count("again:" + src)
        f.tell(u, src, "%s again" % s["name"])
        volley(u, s, pl, sh, c, f)


def volley(u, s, place, share, c, f):
    """The dice of a move at one place: one roll, or n, each a blow of its own at the share each names."""
    n = max(1, int(s["dice"]))
    rg = None
    if n > 1:
        share *= s["each"]
        if place[0] == "body" and s["spread"] == "round":
            pool = M.cands(u, s, u.opp)
            rg = [e for e in ring(place[1], pool + ([] if place[1] in pool else [place[1]])) if e in pool]
    for j in range(n):
        if u.hp <= 0:
            return
        pl = place
        if rg:
            left = [e for e in rg[j % len(rg):] + rg[:j % len(rg)] if e.hp > 0]
            if not left:
                rg, left = None, None
            else:
                pl = ("body", left[0])
        tg = targets_at(u, s, pl)
        if not tg:
            return
        roll(u, s, tg, share, c, f)


def roll(u, s, tg, share, c, f):
    """One roll: its targets, and the bodies its splash reaches, read the same die, each against its own number."""
    sp = splashed(u, s, tg)
    c.shares = {id(t): share for t in tg}
    c.shares.update((id(t), share * s["splash"]) for t in sp)
    c.mains = {id(t) for t in tg}
    c.hit = []
    c.rolls += 1
    M.attack(u, tg + sp, s, f.rng, f.log, f.res, free=c.free, cast=c)


def strikers(c, f):
    """The free Strikes a move's rows asked for, once it is whole: each a Strike with its own die at the enemy worth most
    to it, for the share the row names."""
    todo, c.strikers = c.strikers, []
    for p, src, sh, t in todo:
        s = strike_of(p)
        pool = [e for e in M.cands(p, s, p.opp) if e.hp > 0] if p.hp > 0 else []
        if not pool:
            continue
        if t not in pool:
            t = max(((M.attack_value(p, e, s), e) for e in pool), key=lambda x: (x[0], -x[1].slot))[1]
        f.count("strike:" + src)
        f.tell(p, src, "a free Strike")
        c2 = Cast(p, s, free=True)
        roll(p, s, [t], sh, c2, f)


def cast(u, s, tgt, f, free=False):
    """A hero's move on their side. later: it is laid, and lands as the caster's turn starts; lasts: it is thrown now and
    laid to come again."""
    c = Cast(u, s, free)
    place = place_of(s, tgt)
    if s["later"]:
        lay(u, Thing("cast", u, int(s["later"]), s["by"].get("later", s["name"]), s=s, rank=place, n=1), f)
        f.tell(u, s["by"].get("later", s["name"]), "%s lands %s" % (s["name"], when_word(int(s["later"]))))
        return c
    throw(u, s, place, c, f)
    if s["lasts"] and u.hp > 0:
        lay(u, Thing("cast", u, int(s["lasts"]), s["by"].get("lasts", s["name"]), s=s, rank=place, n=0), f)
    return c


def when_word(n):
    return "next turn" if n == 1 else "in %d turns" % n


def leave_ground(u, kind, rank, turns, x, f, src):
    """Ground under one of their ranks (None: both): a second of its kind there starts its turns over."""
    for r in ((rank,) if rank else ("front", "back")):
        for th in list(u.things):
            if th.kind == "ground" and th.name == kind and th.rank == r:
                ends(th, f)
        lay(u, Thing("ground", u, int(turns), src, name=kind, rank=r, x=x), f)
        f.tell(u, src, "%s under the %s rank, %d turn%s" % (GROUND_WORD[kind], r, turns, "" if turns == 1 else "s"))


GROUND_WORD = {"fire": "fire", "ice": "ice", "light": "light", "broken": "broken ground"}


def ground_under(e, kind):
    """The ground of this kind that lies under an enemy now (the first hero's in seat order), or None."""
    for h in e.opp:
        if h.things and h.hp > 0:
            for th in h.things:
                if th.kind == "ground" and th.name == kind and th.rank == (e.at or e.rank):
                    return th
    return None


# ---- 7. rows: when, if, do

PRE = ("more", "crit")              # verbs read before a blow's damage is dealt


def happens(r, b):
    """Is this the row's moment: the die as it lies on its faces, and the reading it asks for?"""
    if not r.lo <= b.kept <= r.hi:
        return False
    w, d = r.when, b.deg
    return (w == "any" or (w == "lands" and d >= GRAZE) or (w == "hit" and d >= HIT) or (w == "crit" and d == CRIT)
            or (w == "graze" and d == GRAZE) or (w == "miss" and d == MISS) or (w == "kill" and b.kill))


def holds(r, u, b, f):
    """What must hold for a row, beside its moment; "once" and "times" are read last, and spent by a row that fires."""
    c = r.cond
    if not c:
        return True
    t = b.tgt
    if "tgt_status" in c and not set(M._listed(c["tgt_status"])) <= b.before:
        return False
    if "tgt_not" in c and set(M._listed(c["tgt_not"])) & b.before:
        return False
    if "att_status" in c and not set(M._listed(c["att_status"])) <= M.statuses(u):
        return False
    if c.get("tgt_kind") == "undead" and not (t is not None and t.undead):
        return False
    if "tgt_big" in c and (t is None or bool(t.big) != bool(c["tgt_big"])):
        return False
    if c.get("tgt_told") and (t is None or M.omen_of(t) is None):
        return False
    if "tgt_under" in c and (t is None or t.hp >= c["tgt_under"] * t.max_hp):
        return False
    if "tgt_over" in c and (t is None or t.hp < c["tgt_over"] * t.max_hp):
        return False
    if c.get("tgt_marked") and (t is None or u.slot not in t.marks):
        return False
    if c.get("tgt_quarry") and not (t is not None and t.quarry > 0 and t.quarry_by == u.slot):
        return False
    if "tgt_aims" in c and (t is None or not M.aims_back(t)):
        return False
    if "worn" in c and (t is None or c["worn"] not in t.worn):
        return False
    if "alone" in c and (sum(1 for e in u.opp if e.hp > 0) <= 1) != bool(c["alone"]):
        return False
    if "fallen" in c and any(p.hp <= 0 for p in u.team) != bool(c["fallen"]):
        return False
    if "self_under" in c and u.hp >= c["self_under"] * u.max_hp:
        return False
    if "follow" in c and bool(c["follow"]) != bool(b.follow):
        return False
    if "afterglow" in c and bool(c["afterglow"]) != bool(b.echo):
        return False
    if "hits" in c and (b.cast is None or b.cast.hits < c["hits"]):
        return False
    if "once" in c:
        o = c["once"]
        if o == "cast":
            if b.cast is None or r.key in b.cast.fired:
                return False
            b.cast.fired.add(r.key)
        else:
            mark = {"fight": 1, "round": M._CLOCK[0], "turn": M._CLOCK[1]}[o]
            if u.painted.get(r.key) == mark:
                return False
            u.painted[r.key] = mark
    if "times" in c:
        k = ("times", r.key)
        if u.gn.get(k, 0) >= c["times"]:
            return False
        u.gn[k] = u.gn.get(k, 0) + 1
    return True


def read(u, b, phase, f):
    """The rows of a hero's move read on one body. phase "pre": rows with more or crit fire (their other verbs wait for
    "post"); "post": every other row, and the waiting verbs; "kill": rows of a kill; "echo": an Afterglow's blow, which reads
    only the rows that ask for one. A splash reads only the rows that say so. A row fires once a body and roll.
    Returns (the largest share more, a crit)."""
    more, crit = 0.0, False
    for r in b.skl["rows"]:
        if r.when == "whole" or (not b.main and not r.cond.get("splash")):
            continue
        if phase == "kill":
            if r.when == "kill" and r.key not in b.fired and happens(r, b) and holds(r, u, b, f):
                b.fired.add(r.key)
                do(u, r, b, f)
            continue
        if r.when == "kill":
            continue
        if phase == "echo":
            if r.cond.get("afterglow") and r.key not in b.fired and happens(r, b) and holds(r, u, b, f):
                b.fired.add(r.key)
                do(u, r, b, f)
            continue
        pre = any(d["verb"] in PRE for d in r.do)
        if phase == "pre":
            if pre and happens(r, b) and holds(r, u, b, f):
                b.fired.add(r.key)
                for d in r.do:
                    if d["verb"] == "more":
                        more = max(more, d["x"])
                    elif d["verb"] == "crit":
                        crit = True
                f.count("fired:" + r.src)
        elif pre:
            if r.key in b.fired:
                do(u, r, b, f, skip=PRE)
        elif r.key not in b.fired and happens(r, b) and holds(r, u, b, f):
            b.fired.add(r.key)
            do(u, r, b, f)
    return more, crit


def event(u, when, b, f):
    """A moment of the fight (not of a roll of u's): the hero's rows of it, its cards' in the order taken, then its forms'."""
    if not u.hero or not u.ev:
        return
    for r in u.ev.get(when, ()):
        if holds(r, u, b, f):
            do(u, r, b, f)


def do(u, r, b, f, skip=()):
    """What a row does, verb by verb. A verb with "big" does that to a mini-boss or a boss in its place."""
    f.count("fired:" + r.src)
    for d in r.do:
        if d["verb"] not in skip:
            run(u, d, b, f, r.src)


def run(u, d, b, f, src):
    """One verb on each body its "who" names."""
    fn = VERBS[d["verb"]][0]
    big = d.get("big")
    for t in whom(u, d.get("who"), b, f, d["verb"]):
        if big is not None and t is not None and t.big:
            for x in big:
                VERBS[x["verb"]][0](u, t, x, b, f, src)
        else:
            fn(u, t, d, b, f, src)


ON_ALLIES = ("mend", "shield", "regen", "mana", "d4", "edge", "flip", "side", "cleanse", "raise", "sig", "power", "act",
             "strike")
ON_WHOLE = ("again", "ground", "even", "carry")     # verbs of the move, or that choose their own bodies: done once


def whom(u, who, b, f, v):
    """The bodies a verb is done to. Left out: the enemy the row is about, or the hero itself for a verb of allies."""
    t = b.tgt
    if v in ON_WHOLE:
        return [t]
    if who is None:
        if v in ON_ALLIES:
            return [u]
        return [t] if t is not None else []
    if who == "self":
        return [u]
    if who == "band":
        return [p for p in u.team if p.hp > 0]
    if who == "allies":
        return [p for p in u.team if p.hp > 0 and p is not u]
    if who == "hurt":
        p = M.most_hurt(u.team)
        return [p] if p is not None else []
    if who == "neighbour":
        p = M.beside(u)
        return [p] if p is not None else []
    if who == "ally":                       # the member of the band the event is about
        return [b.ally] if b.ally is not None else []
    live = [e for e in u.opp if e.hp > 0]
    if who == "all":
        return live
    if who == "all_hit":
        return [e for e in (b.cast.hit if b.cast is not None else [t]) if e.hp > 0]
    if who.startswith("with:"):
        return [e for e in live if who[5:] in M.statuses(e)]
    if t is None:
        return []
    rest = ring(t, [e for e in live if e is not t])
    if who == "others":
        return rest
    if who == "another":
        return rest[:1]
    if who == "rank":
        return [e for e in rest if standing(e) == standing(t)]
    if who == "beside":
        return [e for e in rest if standing(e) == standing(t)][:1]
    if who == "behind":
        return [e for e in M.behind(t) if e is not t]
    raise ValueError(who)


def basis(u, t, d, b):
    """What a verb's x is a share of."""
    of = d.get("of", "blow")
    if of == "blow":
        return b.dmg
    if of == "magic":
        return u.magic * u.out
    if of == "power":
        return u.power * u.out
    if of == "bite":
        return bite(u)
    if of == "burn":
        return t.burn_t * max(1, int(t.burn_d + 0.5)) if t is not None else 0
    if of == "health":
        return t.max_hp
    if of == "took":
        return b.took
    raise ValueError(of)


# the verbs: fn(u, t, d, b, f, src): u whose row, t the body, d the verb's words, b the blow or event, f the fight

@verb("more", "x")
def _more(u, t, d, b, f, src):
    pass                            # read before the damage (read, phase "pre")


@verb("crit")
def _crit(u, t, d, b, f, src):
    pass


@verb("harm", "x", "of")
def _harm(u, t, d, b, f, src):
    harm(u, t, d["x"] * basis(u, t, d, b), f, src, b)


@verb("status", "s", "turns")
def _status(u, t, d, b, f, src):
    if t.hp <= 0:
        return
    for s in M._listed(d["s"]):
        give(u, t, s, d.get("turns", 1), f, src)


def give(u, t, s, turns, f, src):
    """A status of u's on a body. A Stagger waits for one that is steady."""
    if s == "stagger" and t.steady > 0:
        f.tell(u, src, "%s stands steady" % t.name)
        return
    if s == "dazzle":
        t.dazzle, t.dazzle_by = max(t.dazzle, turns), u.slot
    else:
        M.lay(u, t, s, turns)
    f.tell(u, src, "%s: %s" % (t.name, s))
    if s == "stagger":
        broken(t, u, f)


def broken(t, u, f):
    """A Stagger breaks the told blow its bearer winds up, as the model's own rider does (B1)."""
    o = M.omen_of(t) if M.omen_on() else None
    if o is not None and t.stag:
        break_told(t, o, u, f)


def break_told(t, o, u, f):
    it, st = o
    st["broken"] = True
    t.buffet, t.buffet_by = max(t.buffet, 2), u.slot
    f.res["st"]["omen_broken"] = f.res["st"].get("omen_broken", 0) + 1
    f.say("    %s's %s is broken" % (t.name, it[0]["name"]))


@verb("end", "s")
def _end(u, t, d, b, f, src):
    gone = clear(t, d.get("s", "all"))
    if gone:
        f.tell(u, src, "%s: %s end%s" % (t.name, " and ".join(gone), "s" if len(gone) == 1 else ""))


def clear(t, which):
    """Statuses taken off a body; the names of those it had."""
    gone = []
    for s in STATUSES if which == "all" else M._listed(which):
        if s == "burn" and t.burn_t > 0:
            t.burn_t = 0
        elif s == "chill" and t.chill > 0:
            t.chill = 0
        elif s == "buffet" and t.buffet > 0:
            t.buffet = 0
        elif s == "stagger" and t.stag:
            t.stag = False
        elif s == "dazzle" and t.dazzle > 0:
            t.dazzle = 0
        else:
            continue
        gone.append(s)
    return gone


@verb("tick")
def _tick(u, t, d, b, f, src):
    if t.hp > 0 and t.burn_t > 0:
        t.burn_t -= 1
        burns(u, t, max(1, int(t.burn_d + 0.5)), f, src)


@verb("detonate", "x")
def _detonate(u, t, d, b, f, src):
    if t.hp > 0 and t.burn_t > 0:
        n = int(t.burn_t * max(1, int(t.burn_d + 0.5)) * d.get("x", 1.0) + 0.5)
        t.burn_t = 0
        burns(u, t, n, f, src)


def burns(u, t, n, f, src):
    """Burn that lands now: off the health, as a Burn's own bite is; it frees one that cowers."""
    t.hp, t.cower = max(0, t.hp - n), 0
    if t.hp == 0:
        t.killer = u
    f.count("harm:" + src, n)
    f.tell(u, src, "%s burns for %d now (%d left)" % (t.name, n, t.hp))
    fallen(t, u, None, f)


@verb("spread", "s", "to")
def _spread(u, t, d, b, f, src):
    """The body's status goes on to those "to" names (beside, rank, others): each takes the longer time of the two."""
    for x in whom(u, d.get("to", "beside"), b, f, "spread"):
        pass_on(u, b.tgt, x, M._listed(d.get("s", "burn")), f, src)


def pass_on(u, t, x, which, f, src):
    for s in which:
        if s == "burn" and t.gn.get("burn0", t.burn_t) > 0:
            turns = t.gn.get("burn0", t.burn_t)
            x.burn_t, x.burn_d, x.burn_by = max(x.burn_t, turns), max(x.burn_d, t.burn_d), t.burn_by
        elif s == "chill" and t.chill > 0:
            x.chill, x.chill_by = max(x.chill, t.chill), t.chill_by
        elif s == "buffet" and t.buffet > 0:
            x.buffet, x.buffet_by = max(x.buffet, t.buffet), t.buffet_by
        elif s == "stagger" and t.stag and x.steady == 0:
            x.stag, x.stag_by = True, t.stag_by
        else:
            continue
        f.count("spread:" + src)
        f.tell(u, src, "%s's %s passes to %s" % (t.name, s, x.name))


@verb("shred", "n")
def _shred(u, t, d, b, f, src):
    if t.hp > 0 and t.armour > SHRED_LEAST:
        t.armour = max(SHRED_LEAST, t.armour - int(d["n"]))
        f.tell(u, src, "%s's Armour breaks to %d" % (t.name, t.armour))


SHRED_LEAST = 6


@verb("bleed", "x", "turns")
def _bleed(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "bleed", d.get("turns", 2), u, src, x=d["x"])
        f.tell(u, src, "%s bleeds" % t.name)


@verb("carry", "x")
def _carry(u, t, d, b, f, src):
    """What is left of a killing blow goes on into the next body it can reach, and from one it fells to the next."""
    left = (b.dmg - b.took) * d.get("x", 1.0)
    seen = [b.tgt]
    while left >= 1.0:
        pool = [e for e in M.cands(u, b.skl, u.opp) if e not in seen]
        nxt = (ring(b.tgt, pool) or [None])[0]
        if nxt is None:
            return
        seen.append(nxt)
        had = nxt.hp + nxt.shield
        f.count("carry")
        harm(u, nxt, left, f, src, b, "takes the %d left over")
        left = left - had if nxt.hp <= 0 else 0.0


@verb("again", "who", "x", "max")
def _again(u, t, d, b, f, src):
    c = b.cast
    if c is None or c.free and c.s["name"] == "Strike":
        return
    k = ("again", src)
    done = sum(1 for x in c.fired if isinstance(x, tuple) and x[:2] == k)
    if done >= d.get("max", 9):
        return
    c.fired.add(k + (done,))
    pl = c.place
    if d.get("who") in ("another", "beside") and pl[0] == "body" and t is not None:
        near = whom(u, d["who"], b, f, "")
        near = [e for e in near if e in M.cands(u, c.s, u.opp)] or [e for e in ring(t, M.cands(u, c.s, u.opp)) if e is not t]
        if not near:
            return
        pl = ("body", near[0])
    c.again.append((src, pl, d.get("x", 1.0)))


@verb("strike", "x")
def _strike(u, t, d, b, f, src):
    c = b.cast
    if c is not None and c.free:
        return
    holder = c if c is not None else Cast(u, strike_of(u))
    if any(x[0] is t for x in holder.strikers):
        return
    holder.strikers.append((t, src, d.get("x", 1.0), b.tgt if b.tgt is not None and b.tgt.side != t.side else None))
    if c is None:
        strikers(holder, f)


@verb("swallow", "x")
def _swallow(u, t, d, b, f, src):
    if t.hp > 0 and not t.big and t.hp <= d["x"] * t.max_hp:
        t.hp, t.killer = 0, u
        f.count("swallowed")
        f.tell(u, src, "%s is swallowed" % t.name)
        fallen(t, u, b, f)


@verb("skip")
def _skip(u, t, d, b, f, src):
    lose_turn(u, t, f, src)


def lose_turn(u, t, f, src):
    """The body's next action is lost; a big one's next move does TOPPLE_BOSS of its damage instead."""
    if t.hp <= 0:
        return
    if t.big:
        cut(t, f)
        f.tell(u, src, "%s reels: its next move is weaker" % t.name)
    else:
        t.skip = max(t.skip, 1)
        f.tell(u, src, "%s loses its next action" % t.name)


@verb("freeze")
def _freeze(u, t, d, b, f, src):
    if t.hp <= 0 or "frozen" in t.worn:
        return
    if t.big:
        lose_turn(u, t, f, src)
        return
    wear(t, "frozen", 99, u, src)
    f.tell(u, src, "%s is shut in ice" % t.name)


@verb("slow")
def _slow(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "slow", 99, u, src)
        f.tell(u, src, "%s acts last next round" % t.name)


@verb("ash")
def _ash(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "ash", 99, u, src)
        f.tell(u, src, "%s's next roll keeps the lower die" % t.name)


@verb("disarm", "x")
def _disarm(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "disarm", 99, u, src, x=d.get("x", 0.5))
        f.tell(u, src, "%s's next blow is a weak one" % t.name)


@verb("hush", "turns")
def _hush(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "hush", d.get("turns", 1), u, src)
        f.tell(u, src, "%s is hushed" % t.name)


@verb("turncoat", "x")
def _turncoat(u, t, d, b, f, src):
    if t.hp <= 0:
        return
    if t.big:
        lose_turn(u, t, f, src)
        return
    wear(t, "turncoat", 99, u, src, x=d.get("x", 1.0))
    f.tell(u, src, "%s's next blow lands on its own side" % t.name)


@verb("goad", "n")
def _goad(u, t, d, b, f, src):
    if t.hp <= 0 or t.side == u.side:
        return
    t.goad_by, t.goad_n = u, max(t.goad_n, int(d.get("n", 1)))
    it = next((it for it in t.intents if it[0]["kind"] == "attack" and it[0]["target"] == "one"), None)
    if it is not None:
        it[1] = u
    f.tell(u, src, "%s is goaded" % t.name)


@verb("shove")
def _shove(u, t, d, b, f, src):
    moved_or(u, t, "back", f, src)


@verb("pull")
def _pull(u, t, d, b, f, src):
    moved_or(u, t, "front", f, src)


def moved_or(u, t, rank, f, src):
    """A move into a rank; a big body is Staggered in its place."""
    if t.big and t.hp > 0:
        give(u, t, "stagger", 1, f, src)
    else:
        put(u, t, rank, f, src)


@verb("provoke")
def _provoke(u, t, d, b, f, src):
    provoked(t, u, f, src)


@verb("fuse", "x", "of", "turns")
def _fuse(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "fuse", d.get("turns", 1), u, src, x=d["x"], of=d.get("of", "magic"))
        f.tell(u, src, "a charge on %s" % t.name)


@verb("link", "x", "turns", "to")
def _link(u, t, d, b, f, src):
    """The body and the one "to" names share what either suffers from the band's blows."""
    for o in whom(u, d.get("to", "beside"), b, f, ""):
        if t.hp > 0 and o.hp > 0 and o is not t:
            wear(t, "link", d.get("turns", 2), u, src, x=d["x"], other=o)
            wear(o, "link", d.get("turns", 2), u, src, x=d["x"], other=t)
            f.tell(u, src, "%s and %s are nailed together" % (t.name, o.name))
            return


@verb("lantern", "x", "turns")
def _lantern(u, t, d, b, f, src):
    if t.hp > 0:
        wear(t, "lantern", d.get("turns", 2), u, src, x=d["x"])
        f.tell(u, src, "%s is lit" % t.name)


@verb("pips", "n")
def _pips(u, t, d, b, f, src):
    o = M.omen_of(t) if t.hp > 0 else None
    if o is None or o[1]["brace"] <= 0:
        return
    o[1]["pips"] -= int(d["n"])
    f.tell(u, src, "%d off %s's %s" % (d["n"], t.name, o[0][0]["name"]))
    if o[1]["pips"] <= 0:
        break_told(t, o, u, f)


@verb("break")
def _break(u, t, d, b, f, src):
    o = M.omen_of(t) if t.hp > 0 else None
    if o is not None:
        break_told(t, o, u, f)


@verb("mend", "x", "of")
def _mend(u, p, d, b, f, src):
    if p.hp > 0:
        amt = int(d["x"] * basis(u, p, d, b) * M.mend_more(u) + 0.5)
        if amt > 0:
            was = p.hp
            M.mend(u, p, amt)
            f.count("mend:" + src, p.hp - was)
            f.tell(u, src, "%s mended (%d)" % (p.name, p.hp))


@verb("shield", "x", "of", "turns")
def _shield(u, p, d, b, f, src):
    if p.hp > 0:
        shield(u, p, d["x"] * basis(u, p, d, b) * M.shield_more(u), d.get("turns", 1), f, src)
        f.tell(u, src, "%s is shielded" % p.name)


@verb("regen", "x", "of", "turns")
def _regen(u, p, d, b, f, src):
    if p.hp > 0:
        wear(p, "regen", d.get("turns", 1), u, src, x=d["x"] * basis(u, p, d, b))
        f.tell(u, src, "%s mends each turn" % p.name)


@verb("mana", "x", "of")
def _mana(u, p, d, b, f, src):
    if p.hp > 0:
        got = d["x"] * (b.paid if d.get("of", "cost") == "cost" else p.max_mana if d["of"] == "max" else 1.0)
        if got > 0:
            p.mana = min(p.max_mana, p.mana + got)
            f.tell(u, src, "%s: %d mana back" % (p.name, got))


@verb("d4")
def _d4(u, p, d, b, f, src):
    if p.hp > 0 and not p.d4_owed:
        p.d4_owed = True
        f.tell(u, src, "%s has a d4 on its next roll" % p.name)


@verb("edge")
def _edge(u, p, d, b, f, src):
    if p.hp > 0 and not p.anthem:
        p.anthem = True
        f.tell(u, src, "%s's next roll keeps the higher die" % p.name)


@verb("flip", "n")
def _flip(u, p, d, b, f, src):
    p.flips += int(d.get("n", 1))
    f.tell(u, src, "%s has a flip back" % p.name)


@verb("side", "n")
def _side(u, p, d, b, f, src):
    if p.sides < p.sides_max:
        p.sides = min(p.sides_max, p.sides + int(d.get("n", 1)))
        f.tell(u, src, "%s has a sidestep back" % p.name)


@verb("cleanse", "s")
def _cleanse(u, p, d, b, f, src):
    gone = clear(p, d.get("s", "all"))
    if gone:
        f.tell(u, src, "%s: %s end%s" % (p.name, " and ".join(gone), "s" if len(gone) == 1 else ""))


@verb("sig", "n")
def _sig(u, p, d, b, f, src):
    p.sigc = min(100, p.sigc + int(d["n"]))
    f.tell(u, src, "%s's Signature fills to %d" % (p.name, p.sigc))


@verb("power", "n")
def _power(u, p, d, b, f, src):
    if p.cp and p.cp_uses < p.cp_max:
        p.cp_uses = min(p.cp_max, p.cp_uses + int(d.get("n", 1)))
        f.tell(u, src, "%s's %s is ready again" % (p.name, p.cp))


@verb("ground", "kind", "turns", "x")
def _ground(u, t, d, b, f, src):
    if t is not None:
        leave_ground(u, d["kind"], standing(t), d.get("turns", 1), d.get("x", 0), f, src)


# ---- 8. a blow, a turn, an enemy's move on its way

def blow(att, t, skl, deg, kept, dmg, cast_, share, paid):
    """The reading of a roll on one body, made as rules_d20's attack reads it."""
    b = Blow(att, t, skl, deg, kept, dmg, cast_, main=cast_ is None or id(t) in cast_.mains, share=share)
    b.paid = paid
    return b


def before(att, b, f):
    """Read before a blow's damage: (the largest share more, is a hit a crit). The hero's own rows, then what the body
    wears: shut in ice, the next hit on it is a crit and frees it."""
    if att.side != 0 or b.cast is None:
        return 0.0, False
    more, crit = read(att, b, "pre", f)
    if b.deg >= HIT and "frozen" in b.tgt.worn:
        th = b.tgt.worn.pop("frozen")
        crit = True
        f.count("ice broken")
        f.tell(th["by"], th["src"], "the ice on %s breaks" % b.tgt.name)
    return more, crit


def land(t, dmg, att, b, f):
    """A blow's damage meets what stands before t. False if the blow was thrown back."""
    ag = t.aegis
    if t.side == 0 and att.side == 1:
        if ag is not None and t.shield > 0 and ag["mirror"] > 0:
            ag["mirror"] -= 1
            b.took = float(dmg)
            b.back = dmg
            return False
        th = stance(t.team, "shared")
        if th is not None:                      # the band takes the blow together, each its part
            up_ = [p for p in t.team if p.hp > 0]
            if len(up_) > 1:
                part = dmg / float(len(up_))
                f.count("shared")
                f.tell(th.by, th.src, "%d is split %d ways" % (dmg, len(up_)))
                for p in up_:
                    x = lower(p, part, att, f)
                    if p is t:
                        b.took = x
                for p in up_:
                    if p is not t:
                        fallen(p, att, b, f)
                return True
    b.took = lower(t, dmg, att, f)
    return True


def missed(att, b, f):
    """A roll that missed a body: the hero's rows of a miss; an enemy's: the moment "spared" of the hero it was at."""
    if att.side == 0 and b.cast is not None:
        read(att, b, "post", f)
    elif att.side == 1:
        told_of(att, b, f)


def killed(att, b, f):
    """The body fell to this blow: the rows of a kill, then the fall itself."""
    b.kill = True
    if att.side == 0 and b.cast is not None:
        b.cast.kills += 1
        read(att, b, "kill", f)
    fallen(b.tgt, att, b, f)


def after(att, b, f):
    """What follows a blow that landed, its damage done and the move's own status laid. A hero's: its other rows; then
    what the body wears (a lantern mends who struck it; nailed to another, that one suffers a share). An enemy's: its
    bearer's shield's thorns, then the bearer's rows (struck on a hit or a crit, spared on a graze), then the other heroes'
    of ally_struck, in seat order."""
    t = b.tgt
    if att.side == 0:
        if b.cast is not None:
            read(att, b, "post", f)
        worn = t.worn
        if "lantern" in worn and att.hp > 0:
            w = worn["lantern"]
            if w["by"].hp > 0:
                amt = int(w["x"] * w["by"].magic * M.mend_more(w["by"]) + 0.5)
                M.mend(w["by"], att, amt)
                f.count("lantern")
                f.tell(w["by"], w["src"], "%s mended (%d)" % (att.name, att.hp))
        if "link" in worn and b.dmg > 0:
            w = worn["link"]
            o = w["other"]
            if o.hp > 0 and "link" in o.worn:
                f.count("link")
                harm(w["by"], o, b.dmg * w["x"], f, w["src"], b, "suffers %d with it")
        return
    ag = t.aegis
    if b.back and ag is not None:               # thrown back whole: its sender takes what it did
        f.count("mirrored")
        harm(ag["by"], att, b.back, f, ag["src"], b)
    if ag is not None and ag["thorns"] and att.hp > 0 and b.deg >= GRAZE:
        f.count("thorns")
        harm(ag["by"], att, b.dmg * ag["thorns"], f, ag["src"], b)
    told_of(att, b, f)


def told_of(att, b, f):
    """See seen()."""
    t = b.tgt
    if b.deg >= GRAZE:
        t.gn["hit now"] = True      # the stance "answer" is read when the attack is whole
    seen_by_band(att, b, f)


def seen_by_band(att, b, f):
    """An enemy's blow at a member of the band, as the heroes' rows read it: struck (a hit or a crit) or spared (a graze or a
    miss) for the one it was at, then, for a blow that landed, ally_struck for the others, in seat order. The enemy the row is
    about is the one who struck."""
    t = b.tgt

    def seen(h):
        x = Blow(h, att, b.skl, b.deg, b.kept, b.dmg, ally=t)
        x.took = b.took
        return x
    if b.deg >= HIT:
        t.gn["struck"] = t.gn.get("struck", 0) + 1
    if t.hero and t.hp > 0:
        event(t, "struck" if b.deg >= HIT else "spared", seen(t), f)
    if b.deg >= GRAZE:
        for h in t.team:
            if h is not t and h.hero and h.hp > 0:
                event(h, "ally_struck", seen(h), f)


def upkeep_before(u):
    """Before a unit's upkeep: the Burn it carries is kept in mind, so that a body that burns to death can still pass it
    on; fire under an enemy's feet burns it before its Burn bites."""
    u.gn["burn0"] = u.burn_t
    if u.side == 1 and u.hp > 0:
        th = ground_under(u, "fire")
        if th is not None:
            M.lay(th.by, u, "burn", int(th.x or 1))
            u.gn["burn0"] = u.burn_t
            u.f.count("ground:fire")
            u.f.tell(th.by, th.src, "%s stands in fire" % u.name)


def turn_starts(u, f):
    """A unit's turn starts, its upkeep done. In this order: a fall by its Burn is told; a shield that has run out ends; its
    marks count down; a charge on it goes off; its regen mends; a shield that grows, grows; then, a hero's, what it has laid,
    each thing in the order laid; then its rows of "turn"."""
    if u.hp <= 0:
        fallen(u, u.killer or None, None, f)
        return
    u.gn.pop("burn0", None)
    if u.aegis is not None and u.shield <= 0.0:
        shield_ends(u, f)
    for name in list(u.worn):
        w = u.worn[name]
        if w["turns"] < 99:
            w["turns"] -= 1
        if name == "regen" and u.hp > 0:
            M.mend(w["by"], u, int(w["x"] + 0.5))
            f.count("regen")
            f.tell(w["by"], w["src"], "%s mended (%d)" % (u.name, u.hp))
        if w["turns"] <= 0:
            del u.worn[name]
            if name == "fuse":
                goes_off(u, w, f)
                if u.hp <= 0:
                    return
    if u.aegis is not None and u.aegis["grow"] and u.shield > 0:
        u.shield += u.aegis["grow"] * u.aegis["full"]
        f.tell(u.aegis["by"], u.aegis["src"], "%s's shield grows" % u.name)
    if u.hero:
        run_things(u, f)
        if u.hp > 0:
            event(u, "turn", Blow(u, None), f)


def goes_off(t, w, f):
    """A charge on a body goes off: its share of who laid it, in full on the bearer, to the rest of its rank as well."""
    u = w["by"]
    amt = w["x"] * (bite(u) if w["of"] == "bite" else u.magic * u.out if w["of"] == "magic" else u.power * u.out)
    f.count("fuse")
    f.tell(u, w["src"], "the charge on %s goes off" % t.name)
    for e in [t] + [x for x in t.team if x is not t and x.hp > 0 and standing(x) == standing(t)]:
        harm(u, e, amt, f, w["src"])


def run_things(u, f):
    """What a hero has laid, as its turn starts, each in the order laid: a turn less; a cast that is due lands (a lasting one
    lands every turn); a beast strikes; what has no turns left ends."""
    for th in list(u.things):
        if th not in u.things or u.hp <= 0 or not any(e.hp > 0 for e in u.opp):
            continue
        th.turns -= 1
        if th.kind == "cast":
            if th.n == 0 or th.turns <= 0:          # n 0: every turn; 1: once, when its turns are over
                f.count("lands:" + th.src)
                f.tell(u, th.src, "%s lands" % th.s["name"] if th.n else "%s again" % th.s["name"])
                throw(u, th.s, th.rank, Cast(u, th.s), f)
        elif th.kind == "beast":
            beast_strikes(th, f)
        if th.turns <= 0:
            ends(th, f)
            if th.kind in ("ground", "stance", "beast", "wall", "banner", "snare"):
                f.say("    %s's %s ends" % (u.name, th.src))


def beast_strikes(th, f):
    """The beast beside the band strikes: a roll of its owner's at the enemy worth most to it, at its share."""
    u = th.by
    s = th.s
    pool = [e for e in M.cands(u, s, u.opp) if e.hp > 0]
    if not pool:
        return
    t = max(((M.attack_value(u, e, s), e) for e in pool), key=lambda x: (x[0], -x[1].slot))[1]
    f.count("beast")
    f.tell(u, th.src, "the %s strikes" % (th.name or "beast"))
    roll(u, s, [t], 1.0, Cast(u, s, free=True), f)


def idle(e):
    """Will this enemy's next action do nothing (it is shut in ice, loses it, or walks back)? The simulated player's."""
    return e.skip > 0 or "frozen" in e.worn or walks(e)


def will(e):
    """The moves an enemy shows as they will come, for the simulated player: none from its next action if that is lost."""
    its = [it for it in e.intents if not e.omen_state.get(id(it), {}).get("broken")] if e.omen_state else e.intents
    if not e.worn and e.skip <= 0 and e.at is None:
        return its
    if idle(e):
        return its[1:]
    if its and "hush" in e.worn and hushed(e, its[0][0]):
        return its[1:]
    if its and "turncoat" in e.worn:
        return its[1:]
    return its


def hushed(e, skl):
    """Is this move one a hushed enemy cannot make: a spell, an arrow or a told blow?"""
    return skl["omen"] or skl["kind"] in ("heal", "chant") or M.reach(e, skl) != "melee"


def holds_back(e, f):
    """An enemy's turn before its move: shut in ice, it loses the turn and is free; out of its rank, it walks back, and for
    two of its turns it is not moved again. Its shown move waits. True if the turn is spent."""
    if "frozen" in e.worn:
        w = e.worn.pop("frozen")
        f.count("frozen")
        f.res["tr"]["held"] += 1
        f.tell(w["by"], w["src"], "%s is shut in ice: its turn is lost" % e.name)
        return True
    if walks(e):
        e.at = None
        wear(e, "braced", K["STEADY_TURNS"], e, "")
        f.count("walked")
        f.res["tr"]["held"] += 1
        f.say("  %s walks back to the %s rank" % (e.name, e.rank))
        return True
    return False


def on_its_way(e, skl, tg, f):
    """What an enemy's attack meets before it is rolled. Returns the move, the bodies it is rolled against and, when they
    are not all 1, their shares; or None if it comes to nothing. In this order: hushed; disarmed (a weak plain blow); turned
    on its own side; bent back (the stance: an arrow or a spell lands on its sender); a snare before the band (the first
    blade that comes); a wall before the front rank; one who takes every blow meant for the others (the stance)."""
    if "hush" in e.worn and hushed(e, skl):
        f.count("hushed")
        w = e.worn["hush"]
        f.tell(w["by"], w["src"], "%s's %s comes to nothing" % (e.name, skl["name"]))
        return None
    if "disarm" in e.worn:
        w = e.worn.pop("disarm")
        skl = dict(skl, mult=skl["mult"] * w["x"], kw=None)
        f.count("disarmed")
        f.tell(w["by"], w["src"], "%s's %s is a weak one" % (e.name, skl["name"]))
    if "turncoat" in e.worn:
        w = e.worn.pop("turncoat")
        own = [x for x in e.team if x.hp > 0 and x is not e]
        if own:
            f.count("turned")
            t = ring(own[0], own)[0]
            f.tell(w["by"], w["src"], "%s turns on %s" % (e.name, t.name))
            return dict(skl, mult=skl["mult"] * w["x"], omen=False), [t], None
    r = M.reach(e, skl)
    band = e.opp
    if r != "melee" and not skl["omen"]:
        th = stance(band, "bent")
        if th is not None:
            f.count("bent")
            f.tell(th.by, th.src, "%s's %s bends back" % (e.name, skl["name"]))
            return skl, [e], None
    if r == "melee" and not skl["omen"]:
        for th in things(band, "snare"):
            sprung(th, e, f)
            return None
    if any(standing(p) == "front" for p in tg):
        for th in things(band, "wall"):
            th.n -= th.n if skl["omen"] else 1      # a told blow breaks it whole
            f.count("walled")
            f.tell(th.by, th.src, "takes %s's %s (%d left)" % (e.name, skl["name"], th.n))
            if th.n <= 0:
                ends(th, f)
                f.say("    %s's %s ends" % (th.by.name, th.src))
            return None
    th = stance(band, "behind_me")
    if th is not None and th.by.hp > 0 and any(p is not th.by for p in tg):
        sh = sum(1.0 if p is th.by else th.x for p in tg)
        f.count("behind")
        f.tell(th.by, th.src, "%s takes it" % th.by.name)
        return skl, [th.by], {id(th.by): sh}
    return skl, tg, None


def sprung(th, e, f):
    """A snare catches the first enemy that comes with a blade: hurt for its share of the owner's Power, its turn lost (a
    big one's next move is weaker), Staggered. Then the snare is gone."""
    ends(th, f)
    f.count("sprung")
    f.tell(th.by, th.src, "%s is caught" % e.name)
    if th.x:
        harm(th.by, e, th.x * th.by.power * th.by.out, f, th.src)
    if e.hp > 0 and e.steady == 0:
        give(th.by, e, "stagger", 1, f, th.src)


def bled(e, f):
    """A bleeding enemy is hurt each time it has attacked."""
    w = e.worn.get("bleed")
    if w is not None and e.hp > 0:
        f.count("bleed")
        harm(w["by"], e, w["x"] * w["by"].power * w["by"].out, f, w["src"], None, "bleeds for %d")


def order_key(u):
    """How much later a slowed body acts this round, and the mark is spent."""
    return 1000 if u.worn.pop("slow", None) is not None else 0


def terms(att, tgt, skl, r, number, mode):
    """What growth changes of a roll's terms (rules_d20's rolled): the number to meet, the reasons for two dice."""
    if att.side == 0:
        mode += skl.get("edge", 0)
    else:
        if "ash" in att.worn:
            mode -= 1
        if r == "melee" and ground_under(att, "broken") is not None:
            mode -= 1
        th = stance(tgt.team, "phalanx") if tgt.side == 0 else None
        if th is not None:                      # the whole band behind one shield: his Armour and Ward, where they are more
            number = max(number, th.by.wardn if r == "spell" else th.by.armour)
    return number, mode


def slips(att, kept, f):
    """Ice under an enemy's rank: when the die of its attack shows the ice's face or less, it slips and the attack is lost."""
    th = ground_under(att, "ice") if att.side == 1 else None
    if th is None or kept > th.x:
        return False
    f.count("slipped")
    f.tell(th.by, th.src, "%s slips on a %d: its attack is lost" % (att.name, kept))
    return True


def spent(att):
    """Marks that weigh on one roll are spent by it."""
    att.worn.pop("ash", None)


def faces(att, tgt, skl):
    """So many faces lower this move's crit starts."""
    return int(skl.get("crit_face", 0)) if skl is not None else 0


def swelled(att, tgt, skl):
    """The share more a move that swells does now (1.0: none)."""
    w = skl.get("swell")
    if not w:
        return 1.0
    by, x = w["by"], w["x"]
    if by == "wounds":
        n = 1.0 - att.hp / float(att.max_hp)
    elif by == "struck":
        n = att.gn.get("struck", 0)
    elif by == "row":
        n = att.gn.get("row", (None, 0))[1] if att.gn.get("row", (None, 0))[0] is tgt else 0
    elif by == "foes":
        n = sum(1 for e in att.opp if e.hp > 0)
    else:
        n = sum(1 for e in att.opp if e.hp > 0 and e.burn_t > 0)
    return 1.0 + x * min(n, w.get("max", n))


def brings(b, f):
    """May the move's own status be laid on this body: its target, or a splash that brings it; never a Stagger or a Buffet
    on an ally held steadfast."""
    if not b.main and not b.skl.get("splash_kw"):
        return False
    return not (b.tgt.side == 0 and b.skl["kw"] in ("stagger", "buffet") and stead(b.tgt))


def echoed(att, t, skl, deg, kept, more, cast_, f):
    """An Afterglow's blow: the rows that ask for one, then a kill's and the fall."""
    if cast_ is None:
        return
    b = Blow(att, t, skl, deg, kept, more, cast_)
    b.echo = True
    read(att, b, "echo", f)
    if t.hp == 0:
        killed(att, b, f)


def reacted(u, t, f):
    """A reaction of u's has fired at t (Payback, a Follow Shot): its rows of "react"."""
    if u.hp > 0:
        event(u, "react", Blow(u, t), f)


def powered(u, f):
    """A class power of u's was used."""
    if u.hp > 0:
        event(u, "power", Blow(u, None), f)


def ordered(order):
    """A round's order with the slowed bodies at its end, in their own order; each mark is spent."""
    late = [u for u in order if "slow" in u.worn]
    for u in late:
        del u.worn["slow"]
    return [u for u in order if u not in late] + late


def enemy_blow(e, tg, skl, rng, log, res):
    """An enemy's attack: what it meets on its way, its roll, and what it costs one that bleeds."""
    f = field(e, rng, log, res)
    got = on_its_way(e, skl, tg, f)
    if got is not None:
        c = None
        if got[2] is not None:
            c = Cast(e, got[0])
            c.shares, c.mains = got[2], {id(t) for t in got[1]}
        M.attack(e, got[1], got[0], rng, log, res, cast=c)
        th = stance(e.opp, "hallowed")
        if th is not None and e.hp > 0:         # whoever strikes at a band on hallowed ground is burned by its light
            f.count("hallowed")
            harm(th.by, e, th.x * th.by.magic * th.by.out, f, th.src)
        answers(e, f)
    bled(e, f)


def answers(e, f):
    """The stance "answer": each member of the band this attack landed on strikes back, in seat order, if it can reach."""
    th = stance(e.opp, "answer")
    todo = [p for p in e.opp if p.gn.pop("hit now", None)]
    for p in todo:
        if th is not None and p.hp > 0 and e.hp > 0 and e in M.cands(p, strike_of(p), p.opp):
            f.count("answered")
            f.tell(p, th.src, "strikes back")
            s = strike_of(p)
            roll(p, s, [e], th.x or 1.0, Cast(p, s, free=True), f)


def provoked(e, u, f, src):
    """An enemy strikes at once at the one who called it, keeping the lower die, and that was its turn: its shown blow if that
    is one (a told blow, a mend or a cry is not hurried: its plain first move comes instead); then it loses its next
    action. A big one strikes too, and only its next move is weaker."""
    if e.hp <= 0 or u.hp <= 0 or idle(e):
        return
    it = next((it for it in e.intents[:1] if it[0]["kind"] == "attack" and not it[0]["omen"]), None)
    skl = it[0] if it else SK[M.AI[e.name][0][0]]
    if it is not None:
        e.intents.remove(it)
    if skl["kind"] != "attack":
        skl = SK["Bite"]
    e.worn["ash"] = dict(turns=99, by=u, src=src)
    f.count("provoked")
    f.tell(u, src, "%s comes at %s" % (e.name, u.name))
    enemy_blow(e, [u], skl, f.rng, f.log, f.res)
    if e.hp > 0:
        lose_turn(u, e, f, src)


def quick(u, party, foes, state, used, f):
    """A turn has one quick action, taken before the action: today's (a potion, a quick class power), or, if none of those
    was, a move with a quick use left this fight, when the simulated player finds it worth its mana. Returns whether the
    quick action is spent."""
    if used:
        powered_by_quick = True
        return powered_by_quick
    for s in u.kit:
        if s["quick"] and u.gn.get(("quick", s["name"]), 0) < s["quick"] and M.cost_of(u, s) <= u.mana and u.numb == 0:
            v, tgt = support_worth(u, s, party, foes)
            if v >= QUICK_WORTH * M.cost_of(u, s):
                u.gn[("quick", s["name"])] = u.gn.get(("quick", s["name"]), 0) + 1
                f.count("quick:" + s["by"].get("quick", s["name"]))
                f.tell(u, s["by"].get("quick", s["name"]), "%s, quick" % s["name"])
                u.mana -= M.cost_of(u, s)
                play_support(u, s, tgt, f)
                return True
    return False


QUICK_WORTH = 0.8                   # the least a quick use is worth for each point of mana it costs


def play(u, s, tgt, used, f):
    """A hero's action as growth has it: what it costs, then the move."""
    if s is u.sig:
        u.sigc = -K["SIG_PER_ACTION"]
    f.count("cast:" + (s["form"] or s["name"]))
    u.mana -= M.cost_of(u, s)
    if s["name"] == "Strike":
        u.mana = min(u.max_mana, u.mana + K["STRIKE_FLOW"] * u.flow * M.ustat(u, "flow", 1.0) * D["STRIKE_FLOW_BY"].get(u.name, 1.0))
    if s["kind"] == "attack":
        t0 = tgt[0] if isinstance(tgt, list) else tgt
        if not used and u.cp == "Steady" and u.cp_uses > 0 and not s["later"] and M.steady_pays(u, s, t0):
            u.cp_uses -= 1                  # Steady: quick, this turn's shot keeps the higher of two
            u.steadied = True
            f.res["st"]["steady"] = f.res["st"].get("steady", 0) + 1
            f.say("  %s: Steady" % u.name)
            powered(u, f)
        cast(u, s, tgt, f)
        u.steadied = False
        in_a_row(u, t0 if not isinstance(tgt, list) else None)
    else:
        play_support(u, s, tgt, f)


def leave(u, s, f):
    """What a move leaves beside the band: a beast that strikes as its owner's turn starts, a wall, a banner, a snare. A
    second of the kind from the same hero takes the first one's place."""
    w = s["leaves"]
    src = s["by"].get("leaves", s["name"])
    for th in list(u.things):
        if th.kind == w["what"]:
            ends(th, f)
    th = Thing(w["what"], u, int(w.get("turns", 3)), src, n=int(w.get("n", 1)), x=w.get("x", 0.0), name=w.get("name"))
    if w["what"] == "beast":
        th.s = dict(FIELDS, **SK["Strike"])
        th.s.update(name=w.get("name", "Beast"), mult=w.get("x", 0.5), stat=w.get("stat", "magic"), element=w.get("element"),
                    kw=w.get("kw"), chance=1.0 if w.get("kw") else 0.0, turns=w.get("kw_turns", 1), rows=[], ev=[], by={}, form=None)
    lay(u, th, f)
    f.tell(u, src, "%s, %d turns" % (LEFT_WORD[w["what"]], th.turns))


LEFT_WORD = {"beast": "a beast stands beside the band", "wall": "a wall stands before the front rank",
             "banner": "a banner is planted", "snare": "a snare lies before the band"}


def in_a_row(u, t):
    """How many of u's moves in a row were aimed at one enemy (swell "row", and what counts the shots on one body)."""
    was, n = u.gn.get("row", (None, 0))
    u.gn["row"] = (t, n + 1 if t is was and t is not None else 1)


def play_support(u, s, tgt, f):
    """A move on the band: a mend, a shield, a cover, a taunt, a rally, a mark, the Revival, as today's rules play them, with
    what growth's fields add."""
    k, src = s["kind"], s["form"] or s["name"]
    allies = [p for p in u.team if p.hp > 0]
    if k in ("heal", "revive"):
        amt = u.magic * s["mult"] * M.mend_more(u)
        if k == "revive":
            for p in u.team:
                if p.hp <= 0:
                    p.hp = int(0.3 * p.max_hp + 0.5)
                    up(p)
        whole = [p for p in u.team if p.hp > 0] if s["target"] == "allies" else [tgt]
        n = int(amt + 0.5)
        for p in whole:
            if s["raises"] and p.hp <= 0:
                p.hp = max(1, int(s["raises"] * p.max_hp + 0.5))
                up(p)
                f.count("raised")
                f.tell(u, src, "%s stands up (%d)" % (p.name, p.hp))
            M.mend(u, p, n, s["overheal"])
            if s["cleanse"]:
                gone = clear(p, s["cleanse"])
                if gone:
                    f.tell(u, src, "%s: %s end%s" % (p.name, " and ".join(gone), "s" if len(gone) == 1 else ""))
            if s["regen"]:
                wear(p, "regen", int(s["regen_t"]), u, src, x=s["regen"] * amt)
        if u.style == "dawn":
            u.dawn = True
        f.say("  %s %s (%d each)" % (u.name, s["name"], n))
    elif k == "shield":
        shield(u, tgt, u.magic * s["mult"] * M.shield_more(u), int(s["turns"]), f, src, s)
        f.say("  %s %s on %s" % (u.name, s["name"], tgt.name))
    elif k == "bulwark":
        amt = s["mult"] * u.max_hp * M.shield_more(u)
        shield(u, u, amt, int(s["turns"]), f, src, s)
        nb = M.beside(u) if s["share_shield"] else None
        if nb is not None:
            nb.shield, nb.shield_t = max(nb.shield, s["share_shield"] * amt), max(nb.shield_t, int(s["turns"]))
        f.say("  %s %s" % (u.name, s["name"]))
    elif k in ("cover", "bastion"):
        if s["mult"]:
            for p in allies:
                p.cover, p.cover_t = s["mult"], int(s["turns"])
        f.say("  %s %s" % (u.name, s["name"]))
    elif k == "rally":
        for p in allies:
            p.rally = int(s["turns"])
        f.say("  %s %s" % (u.name, s["name"]))
    elif k == "mark":
        tgt.quarry, tgt.quarry_by = max(tgt.quarry, int(s["turns"])), u.slot
        f.say("  %s %s on %s" % (u.name, s["name"], tgt.name))
    elif k == "taunt":
        f.say("  %s %s" % (u.name, s["name"]))
    if k in ("taunt", "bastion"):
        u.taunt = max(u.taunt, int(s["turns"]) + M.ustat(u, "taunt", 0))
        for e in u.opp:
            if e.hp > 0:
                for it in e.intents:
                    if it[0]["kind"] == "attack" and it[0]["target"] == "one":
                        it[1] = u
    if s["stance"]:
        for th in things(u.team, "stance", s["stance"]):
            ends(th, f)
        lay(u, Thing("stance", u, int(s["turns"]), src, name=s["stance"], x=s["stance_x"]), f)
        if s["stance"] == "guarded":
            for p in allies:
                p.guard, p.guard_sided = True, False
    if s["leaves"]:
        leave(u, s, f)
    b = Blow(u, tgt if tgt is not None else u, s, cast=Cast(u, s))
    b.paid = M.cost_of(u, s)
    for r in s["rows"]:
        if r.when == "whole" and holds(r, u, b, f):
            do(u, r, b, f)
    strikers(b.cast, f)


# ---- 9. the simulated player

def worth_at(u, e, s, share=1.0, wake=True):
    """What a blow of this move on an enemy is worth, at a share of its size: rules_d20's attack_value and what growth's rows
    and marks add."""
    v = M.attack_value(u, e, scaled(s, share), wake)
    if "frozen" in e.worn:                      # the hit would crit, and give back the turn the ice takes
        spell, c = M.odds(u, e, s)
        v += (c[0] + c[1]) * (c[1] / max(1e-9, c[0] + c[1]) * M.damage(u, e, s) * share * (u.critpow - 1.0) - turn_worth(e))
    return v


def turn_worth(e):
    """What an enemy's next action is expected to do: its shown attack, or a share of its strength if it shows none."""
    if e.skip > 0 or "frozen" in e.worn:
        return 0.0
    v = M.shown(e, e.opp, True)
    return v if v > 0 else 0.5 * max(e.power, e.magic)


def faced(u, e, s):
    """The chance of each reading of a roll of u's on e by its kept face: {(face, degree): chance}, cached with the odds."""
    spell, need, rneed, mode, small, off = M.rolled(u, e, s)
    frm = M.crit_from(u, e, s)
    key = ("faced", need + off, mode, small, spell, frm)
    got = M._CH.get(key)
    if got is None:
        got = {}
        fs = range(1, 21)
        kept = list(fs) if mode == 0 else [max(a, b) if mode > 0 else min(a, b) for a in fs for b in fs]
        w = 1.0 / (len(kept) * len(M._D4[small]))
        for k in kept:
            for x in M._D4[small]:
                deg = M.degree(k, k + x, need + off, spell, frm)
                got[(k, deg)] = got.get((k, deg), 0.0) + w
        M._CH[key] = got
    return got


def chance_of(r, u, e, s):
    """The chance that a row's moment and faces come up on this roll."""
    key = ("row", r.when, r.lo, r.hi)
    fc = faced(u, e, s)
    lo, hi, w = r.lo, r.hi, r.when
    if w == "kill":
        return M.blow(u, e, s)[1]
    if w == "whole":
        return 1.0
    want = {"any": (0, 1, 2, 3), "lands": (1, 2, 3), "hit": (2, 3), "crit": (3,), "graze": (1,), "miss": (0,)}[w]
    return sum(p for (k, d), p in fc.items() if lo <= k <= hi and d in want)


def could_hold(r, u, e, s):
    """The conditions of a row the simulated player can read before the roll."""
    c = r.cond
    if not c:
        return True
    st = M.statuses(e) if e is not None else set()
    if "tgt_status" in c and not set(M._listed(c["tgt_status"])) <= st:
        return False
    if "tgt_not" in c and set(M._listed(c["tgt_not"])) & st:
        return False
    if e is not None:
        if c.get("tgt_kind") == "undead" and not e.undead:
            return False
        if "tgt_big" in c and bool(e.big) != bool(c["tgt_big"]):
            return False
        if c.get("tgt_told") and M.omen_of(e) is None:
            return False
        if "tgt_under" in c and e.hp >= c["tgt_under"] * e.max_hp:
            return False
        if "tgt_aims" in c and not M.aims_back(e):
            return False
        if "worn" in c and c["worn"] not in e.worn:
            return False
    if "alone" in c and (sum(1 for x in u.opp if x.hp > 0) <= 1) != bool(c["alone"]):
        return False
    if "fallen" in c and any(p.hp <= 0 for p in u.team) != bool(c["fallen"]):
        return False
    if c.get("afterglow") or c.get("follow"):
        return False
    if "times" in c and u.gn.get(("times", r.key), 0) >= c["times"]:
        return False
    if c.get("once") == "fight" and u.painted.get(r.key) == 1:
        return False
    return True


def rows_worth(u, e, s):
    """What a move's rows are worth on this body: each row's chance times what its verbs are worth."""
    v = 0.0
    for r in s["rows"]:
        if r.when != "whole" and could_hold(r, u, e, s):
            w = sum(verb_worth(u, d, e, s) for d in r.do)
            if w:
                v += chance_of(r, u, e, s) * w
    return v


def verb_worth(u, d, e, s):
    """What a verb is worth to the simulated player on this body, in points of damage that counts."""
    v, who = d["verb"], d.get("who")
    if e is not None and e.big and "big" in d:
        return sum(verb_worth(u, x, e, s) for x in d["big"])
    if who in ("beside", "rank", "behind", "others", "another", "all") and v not in ON_WHOLE:
        b = Blow(u, e, s, before=set())
        return sum(verb_worth(u, dict(d, who=None), x, s) for x in whom(u, who, b, None, v))
    fn = WORTH.get(v)
    return fn(u, d, e, s) if fn else 0.0


def _w_status(u, d, e, s):
    v, t = 0.0, d.get("turns", 1)
    for st in M._listed(d["s"]):
        if st == "burn":
            v += max(0.0, min(e.hp, bite(u) * t) - e.burn_t * e.burn_d)
        elif st == "chill" and e.chill == 0:
            v += t * 0.125 * max(e.power, e.magic) * e.acts()
        elif st == "buffet" and e.buffet == 0:
            v += min(e.hp, t * 2.0 * 0.125 * max(u.power, u.magic) * 1.3)
        elif st == "stagger" and e.steady == 0 and not e.stag:
            v += M.stagger_worth(e, u.team)
    return v


def _w_lost(u, d, e, s):
    return turn_worth(e) * ((1.0 - D["TOPPLE_BOSS"]) if e.big else 1.0)


def _w_moved(u, d, e, s):
    if e.big:
        return M.stagger_worth(e, u.team) if e.steady == 0 and not e.stag else 0.0
    to = "back" if d["verb"] == "shove" else "front"
    if standing(e) == to or "braced" in e.worn:
        return 0.0
    if to == e.rank:
        return 0.0
    v = turn_worth(e) if front_holds(e) else 0.0
    if to == "front":                   # an archer or a caster in reach of the blades
        v += 0.3 * max(e.power, e.magic)
    return v


WORTH = {
    "harm": lambda u, d, e, s: min(e.hp, d["x"] * (M.damage(u, e, s) if d.get("of", "blow") == "blow" else basis(u, e, d, None))),
    "more": lambda u, d, e, s: d["x"] * min(e.hp, M.damage(u, e, s)),
    "crit": lambda u, d, e, s: (u.critpow - 1.0) * min(e.hp, M.damage(u, e, s)),
    "status": _w_status, "skip": _w_lost, "freeze": _w_lost, "turncoat": _w_lost,
    "ash": lambda u, d, e, s: 0.35 * turn_worth(e), "slow": lambda u, d, e, s: 0.25 * turn_worth(e),
    "disarm": lambda u, d, e, s: (1.0 - d.get("x", 0.5)) * turn_worth(e),
    "hush": lambda u, d, e, s: turn_worth(e) if e.intents and hushed(e, e.intents[0][0]) else 0.0,
    "shove": _w_moved, "pull": _w_moved,
    "tick": lambda u, d, e, s: min(e.hp, e.burn_d) * 0.5 if e.burn_t > 0 else 0.0,
    "detonate": lambda u, d, e, s: min(e.hp, e.burn_t * e.burn_d) * 0.6 if e.burn_t > 0 else 0.0,
    "spread": lambda u, d, e, s: bite(u),
    "shred": lambda u, d, e, s: 0.05 * d["n"] * min(e.hp, 4.0 * u.power),
    "bleed": lambda u, d, e, s: d["x"] * u.power * min(d.get("turns", 2), 2) if "bleed" not in e.worn else 0.0,
    "carry": lambda u, d, e, s: 0.3 * M.damage(u, e, s),
    "again": lambda u, d, e, s: 0.6 * M.damage(u, e, s) * d.get("x", 1.0),
    "strike": lambda u, d, e, s: 0.5 * max(u.power, 0.6 * u.magic) * d.get("x", 1.0),
    "swallow": lambda u, d, e, s: 0.0 if e.big else 0.3 * d["x"] * e.max_hp + 0.2 * max(e.power, e.magic),
    "fuse": lambda u, d, e, s: 0.8 * d["x"] * (bite(u) if d.get("of") == "bite" else u.magic),
    "link": lambda u, d, e, s: 0.5 * d["x"] * max(u.power, u.magic) * 2.0,
    "lantern": lambda u, d, e, s: 0.6 * d["x"] * u.magic * 2.0,
    "mend": lambda u, d, e, s: mend_worth(u, d["x"] * (0.7 * M.damage(u, e, s) if d.get("of", "blow") == "blow" else basis(u, e, d, None))),
    "d4": lambda u, d, e, s: 0.12 * max(u.power, u.magic), "edge": lambda u, d, e, s: 0.3 * max(u.power, u.magic),
    "mana": lambda u, d, e, s: 0.5 * d["x"] * (s["cost"] if d.get("of", "cost") == "cost" else u.max_mana if d.get("of") == "max" else 1.0),
}


def mend_worth(u, amt):
    """What a mend of the most hurt ally is worth."""
    p = M.most_hurt(u.team)
    return 0.0 if p is None else min(amt, p.max_hp - p.hp) * (1.2 if p.hp < 0.5 * p.max_hp else 0.5)


def standing_later(u):
    """How much of a blow that lands a turn from now still finds somebody: near all of it while their health is twice what
    the band does in a round, less as the fight ends."""
    left = sum(e.hp for e in u.opp if e.hp > 0)
    round_ = sum(1.1 * max(p.power, p.magic) for p in u.team if p.hp > 0)
    return max(0.15, min(0.9, 0.45 * left / max(1.0, round_)))


def attack_worth(u, s, place, per, wake):
    """What a whole use of an attack is worth at a place: its rolls, extras and splash, its rows, its ground, and how late it
    lands. per(e, share) gives one blow's worth."""
    live = [e for e in u.opp if e.hp > 0]
    v = 0.0
    n = max(1, int(s["dice"]))
    for i, sh in enumerate((1.0,) + tuple(s["extra"])):
        pl = place if i == 0 else next_place(u, s, place, i)
        if pl is None:
            break
        if n > 1 and pl[0] == "body":
            pool = M.cands(u, s, u.opp)
            rg = [e for e in ring(pl[1], pool) if e in pool] if s["spread"] == "round" else [pl[1]]
            share = sh * s["each"]
            for j, e in enumerate(rg):
                k = n // len(rg) + (1 if j < n % len(rg) else 0)
                if k:
                    one = per(e, share)
                    v += min(k * one, max(one, e.hp + 0.8 * max(e.power, e.magic)))
                    if s["splash"]:
                        v += k * sum(per(x, share * s["splash"]) for x in splashed(u, s, [e]))
            continue
        for e in targets_at(u, s, pl):
            v += per(e, sh * (s["each"] if n > 1 else 1.0)) * (n if n > 1 else 1)
        if s["splash"]:
            v += sum(per(x, sh * s["splash"]) for x in splashed(u, s, targets_at(u, s, pl)))
    if s["lasts"]:
        v *= 1.0 + 0.8 * s["lasts"] * standing_later(u)
    if s["ground"] == "fire":
        r = standing(place[1]) if place[0] == "body" else place[1]
        v += sum(min(e.hp, 0.7 * bite(u) * s["ground_t"]) for e in live if r is None or standing(e) == r) * 0.8
    elif s["ground"] == "ice":
        r = standing(place[1]) if place[0] == "body" else place[1]
        v += sum(0.3 * turn_worth(e) * s["ground_t"] for e in live if r is None or standing(e) == r) * 0.8
    elif s["ground"]:
        r = standing(place[1]) if place[0] == "body" else place[1]
        v += sum(0.3 * turn_worth(e) * s["ground_t"] for e in live if r is None or standing(e) == r) * 0.7
    if s["later"]:
        v *= standing_later(u)
    return v


def places(u, s, foes):
    """The places a move may be aimed at, as choices: a body each, a rank each, or everyone."""
    if s["target"] == "all":
        return [list(g) for g in M.areas(u, s, foes) if g]
    return M.cands(u, s, foes)


def best_attack(u, s, foes):
    """The best place for an attack and what it is worth there."""
    wake = any(e.cower == 0 for e in M.cands(u, s, foes)) if s["target"] == "one" else True
    memo = {}

    def per(e, share):
        k = (id(e), share)
        if k not in memo:
            memo[k] = worth_at(u, e, s, share, wake) + (rows_worth(u, e, s) * (share if share < 1.0 else 1.0) if s["rows"] else 0.0)
        return memo[k]
    best = None
    for t in places(u, s, foes):
        v = attack_worth(u, s, place_of(s, t), per, wake)
        k = (v, -(t[0].slot if isinstance(t, list) else t.slot))
        if best is None or k > best[0]:
            best = (k, t)
    return (best[0][0], best[1]) if best else (0.0, None)


def support_worth(u, s, party, foes, inc=None, one=None):
    """What a move on the band is worth, and on whom (rules_d20's sums, with what growth's fields add)."""
    allies = [p for p in party if p.hp > 0]
    if inc is None:
        inc, one, _ = M.incoming(party, foes, u)
    k = s["kind"]

    def doomed(p):
        return inc[id(p)] >= p.hp + p.shield
    if k in ("heal", "revive"):
        amt = u.magic * s["mult"] * M.mend_more(u)

        def heal_worth(p):
            if p.hp <= 0:
                return 0.6 * p.max_hp * s["raises"] / 0.3 if s["raises"] else 0.0
            miss = p.max_hp - p.hp
            w = min(amt, miss) * (2.5 if doomed(p) else 1.2 if p.hp < 0.5 * p.max_hp else 0.5)
            if s["regen"] and "regen" not in p.worn:
                w += min(s["regen"] * amt * s["regen_t"], max(0.0, miss - amt) + 0.5 * inc[id(p)]) * (1.0 if p.hp < 0.5 * p.max_hp else 0.5)
            return w
        if k == "revive":
            return sum(0.6 * p.max_hp for p in party if p.hp <= 0) + sum(min(amt, p.max_hp - p.hp) * 0.8 for p in allies), None
        if s["target"] == "allies":
            return sum(heal_worth(p) for p in allies), None
        pool = party if s["raises"] else allies
        return max(((heal_worth(p), p) for p in pool), key=lambda x: (x[0], -x[1].slot))
    if k == "shield":
        amt = u.magic * s["mult"] * M.shield_more(u)
        return max(((min(amt, inc[id(p)]) * (2.0 if doomed(p) else 1.0) * trait_worth(s) if p.shield == 0 else 0.0, p) for p in allies),
                   key=lambda x: (x[0], -x[1].slot))
    if k == "bulwark":
        amt = s["mult"] * u.max_hp * M.shield_more(u)
        return (min(amt, inc[id(u)]) * (2.0 if doomed(u) else 1.0) * trait_worth(s) if u.shield == 0 else 0.0), None
    if k == "taunt":
        return (sum(one[id(p)] * (2.0 if doomed(p) else 0.6) for p in allies if p is not u) * 0.7 if u.taunt == 0 else 0.0), None
    if k == "cover":
        return (sum(inc.values()) * s["mult"] * 1.5 if not any(p.cover_t > 0 for p in allies) else 0.0), None
    if k == "bastion":
        return sum(inc.values()) * s["mult"] * 1.5, None
    if k == "rally":
        live = [e for e in foes if e.hp > 0]
        return (0.2 * s["turns"] * sum(1.2 * max(p.power, p.magic) for p in allies)
                if not any(p.rally > 0 for p in allies) and sum(e.hp for e in live) > 40 else 0.0), None
    if k == "mark":
        live = [e for e in foes if e.hp > 0]
        if live and not any(e.quarry > 0 for e in live):
            t = max(live, key=lambda e: (e.hp + e.shield, -e.slot))
            return (D["QUARRY_FACES"] / 20.0) * s["turns"] * 0.5 * sum(max(p.power, p.magic) * (p.critpow - 1.0) for p in allies), t
        return 0.0, live[0] if live else None
    return 0.0, None


def trait_worth(s):
    """How much more a shield with traits is worth than a plain one of its size."""
    return 1.0 + 0.5 * s["thorns"] + 0.4 * s["burst"] + 0.3 * s["mirror"] + 0.5 * s["catch"] + 0.3 * s["wander"]


def choose(u, party, foes, state, worth_only=False):
    """The simulated player's action for a hero with growth: every move at its best place, the Signature when it is full, the
    class power, a Guard; the one worth the most (rules_d20's choose_action, form by form)."""
    allies = [p for p in party if p.hp > 0]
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
    elif u.cp == "Daybreak" and u.cp_uses > 0 and D["DAYBREAK"] > 0:
        und = [e for e in live if e.undead and e.cower == 0]
        if und and (not u.dawned or any(e.big for e in live)):
            v = 0.0
            for e in und:
                spell, c = M.odds(u, e, SK["Daybreak"])
                v += (c[0] + c[1]) * M.param(u, "DAYBREAK") * 0.65 * M.shown(e, party)
            consider(v, "power", SK["Daybreak"], und)
    for s in kit:
        v, tgt = best_attack(u, s, foes) if s["kind"] == "attack" else support_worth(u, s, party, foes, inc, one)
        cost = M.cost_of(u, s)
        if cost <= u.mana:
            if s["name"] == "Strike":
                strike_at = len(opts)
            consider(v, "skill", s, tgt)
        elif v > best_locked:
            best_locked, locked_cost = v, cost
    short = locked_cost - u.mana - u.flow

    def gain(g):
        return 0.5 * best_locked * min(1.0, g / short) if short > 0 and g > 0 else 0.0
    if mine > 0:
        doomed = mine >= u.hp + u.shield
        consider((mine - grd) * (2.5 if doomed and grd < u.hp + u.shield else 0.5) + gain(K["GUARD_FLOW"] * u.flow), "guard")
    if strike_at is not None:
        v, o, kind, s, tgt = opts[strike_at]
        opts[strike_at] = (v + gain(K["STRIKE_FLOW"] * u.flow * M.ustat(u, "flow", 1.0) * D["STRIKE_FLOW_BY"].get(u.name, 1.0)), o, kind, s, tgt)
    if worth_only:
        return max(opts, key=lambda o: (o[0], o[1]))
    if M.omen_on() and not M.saves(max(opts, key=lambda o: (o[0], o[1])), inc, u):
        ans = M.omen_answer(u, party, foes, opts)
        if ans is not None:
            return ans
    return max(opts, key=lambda o: (o[0], o[1]))


# ---- 10. the run: plain growth, the cards offered, the forms

def forced():
    """FORCE as ({spell: form or "plain"}, {card: step})."""
    forms, cards = {}, {}
    for w in filter(None, str(D["FORCE"] or "").split(",")):
        a, _, b = w.partition(":")
        if a in CARDS:
            cards[a] = int(b or 3)
        else:
            forms[a] = b
            if b != "plain" and b not in FORMS:
                raise ValueError("FORCE: no form %r" % b)
    return forms, cards


def grow(u, g):
    """A hero's forms and cards put on it: g from the run's state (None: none yet), and the cards FORCE gives from the
    start. Its moves, its numbers and its rows are made again."""
    if u.grown is None:
        plain(u)
    forms, cards = dict((g or {}).get("forms", {})), dict((g or {}).get("cards", {}))
    ff, fc = forced()
    for cid, step in fc.items():
        if CARDS[cid]["cls"] == u.name:
            cards.setdefault(cid, step)
    u.grown = {"forms": forms, "cards": cards}
    regrow(u)
    M.restat(u)
    u.cp_max = int(M.param(u, "POWER_USES")) if u.cp else 0
    if g is None:
        u.flips, u.sides, u.cp_uses = u.flips_max, u.sides_max, u.cp_max


def plain(u):
    """Plain growth: whole points of the hero's own numbers for each level past the first (DATA's "plain", by class),
    unasked."""
    t = DATA.get("plain", {}).get(u.name)
    if not t or not D["GROW_PLAIN"]:
        return
    n = u.level - 1
    u.max_hp += int(t.get("health", 0) * n + 0.5)
    u.base_hp = u.hp = u.max_hp
    u.power += t.get("power", 0) * n
    u.magic += t.get("magic", 0) * n
    u.max_mana += int(t.get("mana", 0) * n + 0.5)
    u.base_mana = u.max_mana


def of_use(u, card, names):
    """Is a card of any use to this hero with these spells on its bar: one of the spells it is on, or, naming none, always;
    its reaction or its class power, if it needs one."""
    if card.get("on") and not any(n in names or n == u.sig["name"] for n in card["on"]):
        return False
    need = card.get("needs_of", {})
    if need.get("react") and u.react != need["react"]:
        return False
    return not (need.get("power") and u.cp != need["power"])


def offer(u, seat, lv, state, rng):
    """One hero's card at an even level: three offered, one taken. Draws as today's offer (rules_d20's offer_cards), without
    a potion or a reroll: if the hero holds a card with a step left, one unit against UP_LEAN, and under it one pick among
    those; if a knot may be taken, one unit against KNOT_START + KNOT_STEP x the offers since that showed none, and under it
    one pick among the knots; one weighted pick for each open slot (UP_TAG_W for a tag held); if every slot is a step more
    and a new card is left, one pick among the new; then the simulated player's own weighted pick."""
    if not D["GROW_CARDS"]:
        return None
    g = state["grown"].setdefault(seat, {"forms": {}, "cards": {}})
    got = g["cards"]
    ff, fc = forced()
    names = carried(u.name, lv, u.style, g["forms"])
    mine = [CARDS[c] for c in OF_CLASS.get(u.name, ()) if c not in fc]
    cards = [c for c in mine if "needs" not in c and got.get(c["id"], 0) < c.get("cap", 3) and of_use(u, c, names)]
    knots = [c for c in mine if "needs" in c and c["id"] not in got and all(got.get(n, 0) for n in c["needs"]) and of_use(u, c, names)]
    tags = {CARDS[c]["tag"] for c in got}
    slots, knot = [], None
    held = [c for c in cards if c["id"] in got]
    if held and rng.unit() < D["UP_LEAN"]:
        slots.append(held[rng.pick([1] * len(held))])
    if knots:
        wait = state["knotwait"].get(seat, 0)
        if rng.unit() < D["KNOT_START"] + D["KNOT_STEP"] * wait:
            knot = knots[rng.pick([1] * len(knots))]
        state["knotwait"][seat] = 0 if knot else wait + 1
    left = [c for c in cards if c not in slots]
    while left and len(slots) < int(D["UP_OFFER"]) - (1 if knot else 0):
        slots.append(left.pop(rng.pick([D["UP_TAG_W"] if c["tag"] in tags else 1 for c in left])))
    if D["UP_NEW_MIN"] and slots and knot is None and all(c["id"] in got for c in slots):
        new = [c for c in cards if c["id"] not in got and c not in slots]
        if new:
            slots[-1] = new[rng.pick([1] * len(new))]
    if knot is not None:
        slots.append(knot)
    if not slots:
        return None
    w = [(D["PICK_KNOT"] if "needs" in c else 1) * (D["PICK_HELD"] if c["id"] in got else 1) * c.get("w", 1) for c in slots]
    take = slots[rng.pick(w)]["id"]
    got[take] = got.get(take, 0) + 1
    M.NOTE and M.NOTE("  %s at level %d: %s, takes %s %d" % (u.name, lv, " | ".join(c["id"] for c in slots), take, got[take]))
    return take


def evolve(party, state, rng):
    """After a mini-boss and a boss: each hero in seat order takes a form for one spell it carries that has none (its
    Signature counts). Draws, a hero: one pick of the spell and one of its form, by their weights. FORCE decides without a
    draw."""
    if not D["GROW_FORMS"]:
        return
    ff, fc = forced()
    for seat, u in enumerate(party):
        if not u.hero or u.grown is None:
            continue
        g = state["grown"].setdefault(seat, {"forms": {}, "cards": {}})
        forms = g["forms"]
        may = [s["name"] for s in u.kit[1:] + [u.sig] if s["name"] not in forms and OF_SPELL.get(s["name"])]
        set_ = [n for n in may if ff.get(n) and ff[n] != "plain"]
        may = [n for n in may if n not in ff]
        if set_:
            spell = set_[0]
            fid = ff[spell]
        elif may:
            spell = may[rng.pick([1] * len(may))]
            fs = OF_SPELL[spell]
            fid = fs[rng.pick([FORMS[x].get("w", 1) for x in fs])]
        else:
            continue
        forms[spell] = fid
        frac = u.hp
        grow(u, g)
        u.hp = min(frac, u.max_hp)
        M.NOTE and M.NOTE("  %s: %s becomes %s" % (u.name, spell, fid))
