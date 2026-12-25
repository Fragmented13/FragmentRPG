#!/usr/bin/env python3
"""Holds the texts a player reads (src/main/resources/rpg/words.json, written by hand) to the rules: every move, form, card
step, knot and trophy.

    python3 rules/tools/check_words.py              the errors, then one line; exit 1 if there is an error
    python3 rules/tools/check_words.py notes        and what the rule does that a text leaves out (no error)
    python3 rules/tools/check_words.py show [name]  every text (or those of one name) with a level 5 hero's numbers in it

Everything has two texts, and both are held: the short one ("say", a card's "steps"), read at a glance, 60 letters at most with a
level 5 hero's numbers in it (66 for a big move); and the long one ("more"), which a right click opens, 28 words at most (31).

An error is a number the rules do not have: each place in braces and each number in the sentence, as a digit or a word, is
read by what stands around it (turns, a face of the die, a die added, a share, a count, a multiple of a stat) and looked up
among the numbers of that kind which the move's own data holds (its fields and rows, a card's changes at the steps up to
this one) and the few the engine holds (CODE, by what they are). A text too long, one that is missing, one of something
that does not exist and a second word for a thing that has one (WRONG; docs/design/words.md) are errors too.

The places: {dmg}, {heal}, {shield} are the move's own numbers, and may be times a share of it ({dmg*0.5}): write them wherever
the number is the move's, so that it can not go stale. {powerhit*x} and {magichit*x}: a hit of x times Power or Magic that is
not the move's own, with what the hero's level adds to every hit (out). {power*x}, {magic*x}: the same without it, as mends
and shields are counted. {hp*x}, {mana*x}: of the hero's full health and mana. {burn}: one bite of the hero's Burn; {flow}: a
turn's mana."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules_d20 as M

G = M.G
WORDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "main", "resources", "rpg", "words.json")
LEVEL = 5
SHORT, SHORT_BIG = 60, 66       # the most letters of a short text, its numbers in; of a big move's
LONG, LONG_BIG = 28, 31         # the most words of a long one; of a big move's, which starts with "Your big move."
SECTIONS = ("moves", "bases", "forms", "cards", "knots", "trophies")
CLASSES = ("Tank", "Warrior", "Mage", "Healer", "Ranger")

NUM = dict(one=1, two=2, three=3, four=4, five=5, six=6)
N = r"(\d+|one|two|three|four|five|six)"
SHARES = {"half": 0.5, "a third": 1 / 3.0, "a quarter": 0.25, "a fifth": 0.2, "as much": 1.0, "as strong": 1.0, "in full": 1.0}


# ---- what a text says

def number(w):
    return NUM[w] if w in NUM else int(w)


READ = [                            # tried in this order; what one has read is gone for the next: (pattern, kind of each group)
    (r"\{(\w+)(?:\*([\d.]+))?\}", "place"),
    (r"(?:worse|better|worst|best) of two dice|two dice|through two\b|two rows\b|" + N + r" enem(?:y|ies) roll|one die|one more die|a die\b", None),
    (r"(\d+) to (\d+)", "face face"), (r"(\d+), (\d+) or (\d+)", "face face face"), (r"rolls? of (\d+) or (\d+)", "face face"),
    (r"(?:above|under|below) (\d+)", "face"), (r"(\d+) or (?:less|more|lower|higher)", "face"), (r"\ban? (\d+)\b", "face"),
    (r"counts as (\d+)", "face"),
    (r"up to \+(\d+)", "die"), (r"up to (\d+) (?:lower|higher)", "die"), (r"adds? (?:a bonus die to (?:their )?attack rolls: )?up to (\d+)(?:, then up to (\d+))?", "die die"),
    (r"for (\d+), then", "count"),
    (N + r" (?:more |extra |next |own |of your )?turns?\b", "turns"), (r"an? (?:extra |free |whole )?turn\b", None),
    (r"\b(half|a quarter|a fifth|a third(?= of| less| more))(?: as (?:much|hard))?\b", "share"), (r"\b(as much|as strong|in full)\b", "share"),
    (N + r" times as hard", "count"), (N + r" times", "count"), (r"\b(twice)\b", "count"), (r"\bdouble\b", "count2"),
    (r"\b(second|third|fourth|fifth|sixth)\b", "nth"),
    (r"\bone\b", None), (r"\b" + N + r"\b", "count"),
]
NTH = dict(second=2, third=3, fourth=4, fifth=5, sixth=6)


def claims(text):
    """Every number of a text as (kind, value, how it stands there)."""
    out, left = [], text
    for pat, kinds in READ:
        def took(m):
            if kinds == "place":
                out.append(("{" + m.group(1), float(m.group(2) or 1), m.group(0)))
            elif kinds == "share":
                out.append(("share", SHARES[m.group(1).lower()], m.group(0)))
            elif kinds == "nth":
                out.append(("count", NTH[m.group(1).lower()], m.group(0)))
            elif kinds == "count2" or m.group(0).lower() == "twice":
                out.append(("count", 2, m.group(0)))
            elif kinds:
                for g, k in zip(m.groups(), kinds.split()):
                    if g is not None:
                        out.append((k, number(g.lower()), m.group(0)))
            return " ~ "
        left = re.sub(pat, took, left, flags=re.I)
    return out


# ---- what the rules hold: by kind, each number and where it stands

class Facts(dict):
    def put(self, where, **kinds):
        for k, v in kinds.items():
            for x in v if isinstance(v, (list, tuple, range)) else (v,):
                self.setdefault(k, {}).setdefault(round(float(x), 4), where)

    def has(self, kind, x):
        return any(abs(x - v) < 0.0051 * max(1.0, abs(v)) for v in self.get(kind, ()))

    def told(self, kind):
        return ", ".join("%g (%s)" % (v, w) for v, w in sorted(self.get(kind, {}).items())) or "none"


# the numbers that stand in the engine itself, by the word of the data that brings them (engine() adds those that have a key)
CODE = {
    "low": dict(face=(1, 2)), "halves": dict(face=(10, 11)), "crack": dict(face=(10, 11), count=(1,)), "barb": dict(count=3),
    "stone": dict(count=3, share=0.5), "pairs": dict(count=2), "ablaze": dict(count=2), "ECHO_MORE": dict(count=2),
    "chill": dict(die=4), "buffet": dict(die=4), "GOLD": dict(count=(2, 3)),
    "Step In": dict(count=1), "BOTH_DICE": dict(share=0.5),
    "OVERDRAW": dict(share=0.5), "BEATS": dict(share=0.5, count=(2, 4)), "LAST_STRAW": dict(share=(0.5, 0.2), count=2),
    "LAST_RUSH": dict(count=2), "HOT_BLOOD": dict(count=3), "FLIP_FREE": dict(count=1), "QUICK_SELF": dict(share=0.5),
    "OVERHEAL_SHIELD": dict(turns=2, share=0.2), "STONE_BLOOD": dict(turns=2), "giant": dict(powerhit=1.5, count=2),
    "ground": dict(turns=1), "FLIP_FATE": dict(face=(1, 10)), "count": dict(count=(1, 20)), "pips": dict(count=2),
    "other_side": dict(face=(1, 20)), "passes": dict(face=(1, 20)), "CLING": dict(count=1), "ECHO_LOW": dict(face=(1, 2, 3)),
}
FLIP = dict(face=(3, 18))           # what a flip is, wherever a text explains it


def engine():
    """Those of the played set that have a key of their own."""
    d = M.D
    CODE.update({"Payback": dict(face=d["PAYBACK"], count=1), "Afterglow": dict(face=d["AFTERGLOW"], share=d["ECHO"]), "THROW_POTION": dict(hp=M.K["POTION"]),
                 "Follow Shot": dict(share=d["FOLLOW_AT"]), "Vigil": dict(magic=d["VIGIL"], count=d["VIGIL_MANA"]), "LUCKY": dict(magichit=G.LUCKY_BOLT)})


def code(f, word):
    if word in CODE:
        f.put("the engine: " + word, **CODE[word])


def field(f, name, v, s):
    """One field of a move: the numbers it holds. s: the move it stands on."""
    hit = s["stat"] + "hit"
    if name in ("each", "splash", "back", "lasts_x", "shock", "spin_x", "share_shield", "burst", "soak", "wander"):
        f.put(name, own=v, share=v)
        if s["kind"] == "attack":
            f.put(name, **{hit: v * s["mult"]})
    elif name == "extra":
        f.put(name, own=list(v), share=list(v), count=list(range(2, len(v) + 2)))
    elif name in ("dice", "splash_n", "passes", "quick", "coil", "shut_dice", "spin"):
        f.put(name, count=v)
        code(f, name)
    elif name == "swell":
        f.put(name, own=v["x"], share=v["x"], count=v["max"])
    elif name in ("turns", "later", "taunts", "ground_t"):
        f.put(name, turns=v)
    elif name == "lasts":
        f.put(name, turns=(v, v + 1))
    elif name == "stance_x":
        f.put(name, count=v)
    elif name == "stance_t":
        f.put(name, turns=(v, v - 1))
    elif name == "ground":
        x = s["ground_x"]
        f.put("ground_x", **(dict(face=x) if v == "ice" else dict(magichit=x, magic=x, share=x) if x else {}))
    elif name == "then":
        f.put(name, **{v.get("stat", "magic") + "hit": v["mult"]})
    elif name == "leaves":
        x, what = v.get("x", 0), v["what"]
        f.put("leaves", turns=v["turns"])
        if what in ("wall", "die"):
            f.put("leaves", count=v["n"])
        if what == "banner":
            f.put("leaves", die=[v["n"] + 2 * i for i in range(v["turns"])])
        if x:
            f.put("leaves", share=x, **{{"beast": "magichit", "snare": "powerhit"}.get(what, hit): x * (s["mult"] if what == "watch" else 1.0)})
        if what == "watch":
            f.put("a watched enemy's blow only grazes", share=0.5)
        if what == "friend":
            f.put("leaves", share=x)
    elif name == "pip":
        f.put(name, magic=(10 * v, 20 * v), face=(10, 20))
    elif name in ("hold", "sears"):
        f.put(name, share=v)
    elif name in ("grow", "grow_max", "crash"):
        f.put(name, hp=v)
    elif name == "shut" and v != "roll" and v != "highest":
        v = v if isinstance(v, (list, tuple)) else (v,)
        f.put(name, face=[x + 1 for x in v if x], count=range(1, len(v) + 1))
    elif name == "mark" and v:
        code(f, v)
    elif name == "read" and v:
        code(f, v)
    elif name in ("other_side", "pairs") and v:
        code(f, name)
    elif name == "stance" and v:
        code(f, v)
    elif name == "kw" and v:
        code(f, v)


def verb(f, d, s):
    """One verb of a row."""
    v, x, src = d["verb"], d.get("x"), d["verb"]
    if v in ("ills", "burst_out", "rockfall", "barb", "shaft"):
        f.put(src, powerhit=x)
    elif v == "lantern":
        f.put(src, magic=x)
    elif v == "mend" and d.get("of") == "magic":
        f.put(src, magic=x)
    elif v == "mend" and d.get("of", "blow") == "blow" and s is None:
        f.put(src, share=x)
    elif v == "harm" and d.get("of") == "arrows":
        f.put(src, powerhit=x)
    elif v == "shield" and d.get("of") == "health":
        f.put(src, hp=x)
    elif x is not None:
        f.put(src, own=x, share=x)
    n = d.get("n")
    if v == "rout":
        f.put(src, face=n)
    elif v == "owe":
        f.put(src, die=n)
    elif v == "sig":
        f.put(src, share=n / 100.0)
    elif n is not None:
        f.put(src, count=n)
    if v == "again":
        f.put(src, count=(d.get("max", 1),) if d.get("max", 1) > 1 else (1, 2))
    elif d.get("max") is not None:
        f.put(src, count=d["max"])
    if d.get("turns") is not None:
        f.put(src, turns=d["turns"])
    code(f, v)
    for s_ in M._listed(d.get("s", ())) if d.get("s") else ():
        code(f, s_)


def rows(f, rs, s=None):
    for r in rs:
        if isinstance(r.faces, tuple) and r.faces != (1, 20):
            f.put("faces", face=list(r.faces))
        for k, kind in (("nth", "count"), ("times", "turns"), ("self_under", "share")):
            if k in r.cond:
                f.put(k, **{kind: r.cond[k]})
        for d in r.do:
            verb(f, d, s)


def of_move(s):
    """The numbers of a move as it is made."""
    f = Facts()
    hit = s["stat"] + "hit"
    if s["kind"] == "attack":
        f.put("mult", **{hit: s["mult"]})
    if s.get("dice", 1) <= 1 or s.get("each", 1.0) == 1.0:
        f.put("mult", own=1.0)
    if s["kind"] == "mark" and s.get("mark") == "pack":
        f.put("mult", powerhit=s["mult"])
    if s["kind"] in ("heal", "shield", "revive"):
        f.put("mult", magic=s["mult"])
    if s["kind"] == "bulwark":
        f.put("mult", hp=s["mult"])
    if s["kind"] == "rally" and s["mult"] > 1:
        f.put("mult", die=s["mult"])
    if s["kind"] == "provoke":
        f.put("mult", share=s["mult"])
    for k, v in s.items():
        if k in G.FIELDS and v == G.FIELDS[k] and k != "turns":
            continue
        field(f, k, v, s)
    rows(f, s.get("rows", ()), s)
    rows(f, s.get("ev", ()), s)
    return f


def of_card(c, step):
    """The numbers of a card, a knot or a trophy at this step and those before it."""
    f = Facts()
    for w in c.get("of", {}).values():
        code(f, w)
    for st in range(1, step + 1):
        for k, op, v in G.changes(c.get("mods", ()), st):
            name, at, sel = k.partition("@")
            if at:
                spell = next((x for x in G.spells_of(c["cls"]) + ["Strike"] if x == sel), None) if "cls" in c else None
                if op != "add" or not isinstance(v, (int, float)):
                    field(f, name, v, dict(G.FIELDS, **M.SK[spell]) if spell else dict(G.FIELDS, kind="", stat="power", mult=1.0))
                else:
                    f.put(name, **{"turns" if name in ("turns", "ground_t") else "count": v})
                continue
            code(f, name)
            if name.endswith("_COUNT") or name in ("BURN_FLAMES", "STONES", "STONE_BLOOD", "MARK_COUNT", "FLIP_FREE"):
                f.put(name, count=v)
            elif name == "step_count":
                f.put(name, count=v + 1)
            elif name == "BURN_MORE":
                f.put(name, turns=v)
            elif name == "VIGIL_AT":
                f.put(name, share=v)
        rows(f, G.rows_at(c["id"], c.get("rows", ()), st))
    if "of" in c and "react" in c["of"]:
        code(f, c["of"]["react"])
    return f


def base_facts(f, text):
    """What every text may say of the rules at large: what the made-up words mean, a flip, a graze, once."""
    f.put("a Chill's or a Buffet's d4", die=4)
    if "becomes" in text or "flip" in text:
        f.put("a flip", **FLIP)
    f.put("a graze, a sidestep", share=0.5)
    f.put("a face", face=(1, 20))
    f.put("once", count=1)
    f.put("all of it", share=1)
    f.put("one turn", turns=1)
    return f


# ---- the texts against the rules

def play():
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    G.forget()
    engine()


def who(name):
    """Whose hero a move belongs to: the first class that learns it, has it as its power or its reaction; or None: an enemy's."""
    if name in ("Strike", "Guard", "Potion"):
        return "Warrior"
    return next((c for c in CLASSES if name in G.spells_of(c) or name in (M.POWER.get(c), M.REACT.get(c, ("",))[0])), None)


def great(s):
    """Is it a class's big move?"""
    return s is not None and any(s["name"] == G.spells_of(c)[-1] for c in CLASSES)


def hero(cls, level=LEVEL):
    kind = M.written_party("Tank+Warrior+Ranger+Healer") if cls != "Mage" else "coop"
    return next(p for p in M.make_party(kind, level) if p.name == cls)


def fill(text, u, s):
    """The text with this hero's numbers in it, as the interface fills it; a place nothing fills stays as it is."""
    out = lambda x: ("%d" % max(1, int(x + 0.5))) if x > 0 else "0"

    def one(m):
        k, x = m.group(1), float(m.group(2) or 1)
        if k == "dmg" and s is not None and s["kind"] == "attack":
            strike = s["name"] == "Strike" and u.name in ("Mage", "Healer")
            v = (M.K["STRIKE_MAGIC"] * u.magic if strike else u.magic if s["stat"] == "magic" else u.power) * s["mult"] * u.out
        elif k == "heal" and s is not None and s["kind"] in ("heal", "revive"):
            v = u.magic * s["mult"] * M.mend_more(u)
        elif k == "shield" and s is not None and s["kind"] in ("shield", "bulwark"):
            v = (u.magic if s["kind"] == "shield" else u.max_hp) * s["mult"] * M.shield_more(u)
        elif k in ("power", "magic"):
            v = getattr(u, k)
        elif k in ("powerhit", "magichit"):
            v = getattr(u, k[:5]) * u.out
        elif k == "hp":
            v = u.max_hp
        elif k == "mana":
            v = u.max_mana
        elif k == "burn":
            v = max(1, int(M.K["BURN_MULT"] * u.magic * u.out + 0.5))
        elif k == "flow":
            v = u.flow
        else:
            return m.group(0)
        return out(v * x)
    return re.sub(r"\{(\w+)(?:\*([\d.]+))?\}", one, text)


OWN = dict(dmg=("attack",), heal=("heal", "revive"), shield=("shield", "bulwark"))


# a second word for a thing that has one: what stands in a short text, and the game's own word for it (docs/design/words.md)
WRONG = [(r"critical", "crit"), (r"on fire|\bignite", "burns"), (r"frozen solid|\bfreez", "frozen"), (r"\bally|\ballies", "friend"), (r"\brank", "row"),
         (r"signature|ultimate", "big move"), (r"\bstun|knocked out", "staggered, or loses its turn"), (r"until your next turn", "this round"),
         (r"(?:use up|costs?) (?:your|no|a) turn", "free"), (r"%|percent", "a real number"), (r"\bhp\b", "health"),
         (r"worse of two|better of two|keeps? the (?:better|worse)", "best of two dice, worst of two dice"), (r"everybody", "everyone"), (r"\bmelee", "close"),
         (r"\bparty|\bteam", "the band")]


def look(name, text, f, s, u, says, short=False):
    """One text: its numbers looked up, its length, its places filled."""
    for kind, x, as_ in claims(text):
        if kind[0] == "{":
            k = kind[1:]
            if k in OWN:
                if s is None or s["kind"] not in OWN[k]:
                    says("%s: '%s' has no number here (the move is %s)" % (name, as_, "none" if s is None else s["kind"]))
                elif not f.has("own", x):
                    says("%s: '%s': the move has no such share of its own; it has %s" % (name, as_, f.told("own")))
            elif k in ("power", "magic", "powerhit", "magichit", "hp", "mana"):
                if not f.has(k, x):
                    other = {"power": "powerhit", "magic": "magichit", "powerhit": "power", "magichit": "magic"}.get(k)
                    more = "; it is a %s: {%s*%g}" % ("hit" if other.endswith("hit") else "mend or a shield", other, x) if other and f.has(other, x) else ""
                    says("%s: '%s' is not in the rules (%s: %s)%s" % (name, as_, k, f.told(k), more))
            elif k not in ("burn", "flow"):
                says("%s: '%s' is no place" % (name, as_))
        elif not f.has(kind, x):
            says("%s: says '%s' (%s %g); the rules have %s" % (name, as_, kind, x, f.told(kind)))
    n, most = len(text.split()), LONG_BIG if text.startswith("Your big move.") else LONG
    if short:
        read = fill(text, u, s) if u is not None else re.sub(r"\{[^}]*\}", "88", text)
        n, most = len(read), SHORT_BIG if great(s) else SHORT
        for pat, word in WRONG:
            if re.search(pat, read, re.I):
                says("%s: '%s': the game's word is %s" % (name, re.search(pat, read, re.I).group(0), word))
    if n > most:
        says("%s: %d %s, %d at the most" % (name, n, "letters" if short else "words", most))
    if u is not None and "{" in fill(text, u, s):
        says("%s: a place nothing fills: %s" % (name, fill(text, u, s)))


TELL = [                            # (what the rules do, by field, verb or status; how a text would say it)
    ("kw", "burn", r"burn|fire|flame"), ("kw", "chill", r"chill|froz|freez"), ("kw", "buffet", r"expos"), ("kw", "stagger", r"stagger"),
    ("splash_to", "rank", r"row|rest|others|beside|everyone"), ("splash_to", "beside", r"beside|next to"), ("splash_to", "all", r"every|all"),
    ("ground", None, r"ground|row|lights"), ("later", None, r"next turn"), ("lasts", None, r"turns|comes back"), ("leaves", None, r"turn|joins|wall|pit|next"),
    ("verb", "crit", r"critical"), ("verb", "tick", r"right away|once more|burn"), ("verb", "detonate", r"all (the|its) fire"), ("verb", "swallow", r"swallow"),
    ("verb", "skip", r"loses? (its|their)|falls"), ("verb", "freeze", r"freez|froz"), ("verb", "float", r"lift|float"), ("verb", "hush", r"shoot or cast"),
    ("verb", "pull", r"drag"), ("verb", "shove", r"throw|thrown"), ("verb", "swap", r"swap"), ("verb", "hurl", r"throw"), ("verb", "plate", r"plate"),
    ("verb", "steal", r"steal"), ("verb", "strike", r"attack|free|Bash|shoot|flies|Strike"), ("verb", "mana", r"mana"), ("verb", "mend", r"heal"),
    ("verb", "shield", r"shield"), ("verb", "owe", r"adds?"), ("verb", "flip", r"flip"), ("verb", "sig", r"big move"), ("verb", "barb", r"barb"),
    ("verb", "link", r"half of what"), ("verb", "shaft", r"lightning"), ("verb", "again", r"again|bounce|second|shoot|twice|hit"), ("jeer", None, r"worse"),
    ("stead", None, r"stagger|bad effect|move you"), ("payoff", "burn", r"fire"), ("payoff", "buffet", r"expos"), ("cleanse", None, r"bad effect"),
    ("taunts", None, r"have to|only you|attack you"), ("stance", "haven", r"first hit|half damage"), ("ground_both", None, r"both|whole|row"), ("splash_kw", None, r"burn|chill|expos|stagger|too"),
]


def left_out(text, s, rs):
    """What the rule does that the text does not say, as a note."""
    out = []
    for what, val, pat in TELL:
        if what == "verb":
            has = any(d["verb"] == val for r in rs for d in r.do)
        else:
            has = s is not None and bool(s.get(what)) and (val is None or s.get(what) == val) and (what != "splash_to" or bool(s["splash"]))
        if has and not re.search(pat, text, re.I):
            out.append(what if val is None else val if what == "verb" else "%s %s" % (what, val))
    said = {x for k, x, _ in claims(text) if k == "turns"}
    for what, n in ((k, s[k]) for k in ("ground_t", "lasts", "leaves") if s is not None and s.get(k)):
        n = n["turns"] if what == "leaves" else n
        if n > 1 and n not in said:
            out.append("%s: %d turns" % (what, n))
    return out


def entries(w):
    """(section, name, step, the short text, its facts, its move, its hero, its rows, the long text) of everything, in the file's order."""
    whole = lambda x: " ".join(x.get("more", ()))
    for name, x in w["moves"].items():
        s = M.SK.get(name)
        cls = who(name)
        f = of_today(name, s)
        yield "moves", name, None, x["say"], f, s, hero(cls) if cls else None, (), whole(x)
    for name, x in w["bases"].items():
        cls = who(name)
        s = G.move(name, {}, {}, cls) if name in M.SK else None
        yield "bases", name, None, x["say"], of_move(s), s, hero(cls), s["rows"], whole(x)
    for name, x in w["forms"].items():
        if name in G.FORMS:
            t = G.FORMS[name]
            s = G.move(t["base"], {t["base"]: name}, {}, t["cls"])
            yield "forms", name, None, x["say"], of_move(s), s, hero(t["cls"]), list(s["rows"]) + list(s["ev"]), whole(x)
    for sec in ("cards", "knots"):
        for name, x in w[sec].items():
            c = G.CARDS.get(name)
            if c is None:
                continue
            long = x.get("more", ())
            for i, text in enumerate(x["steps"] if sec == "cards" else [x["say"]]):
                yield sec, name, i + 1, text, of_card(c, i + 1), None, hero(c["cls"]), G.rows_at(name, c.get("rows", ()), i + 1), (
                    (long[i] if i < len(long) else "") if sec == "cards" else whole(x))
    for name, x in w["trophies"].items():
        c = G.TROPHIES.get(name)
        if c is not None:
            yield "trophies", name, None, x["say"], of_card(dict(c, cls="Warrior"), 1), None, hero("Warrior"), (), whole(x)


POWERS = {                          # what the plain moves' texts say that is not in SK: read off the rules as they play today
    "Potion": lambda: dict(hp=M.K["POTION"]), "Draw Deep": lambda: dict(mana=M.D["DRAW"]), "Grit": lambda: dict(hp=M.D["GRIT"]),
    "Guard": lambda: dict(share=M.K["GUARD_CUT"]), "Vigil": lambda: dict(magic=M.D["VIGIL"], count=(1, M.D["VIGIL_MANA"])),
    "Afterglow": lambda: dict(face=M.D["AFTERGLOW"], share=M.D["ECHO"]), "Payback": lambda: dict(face=M.D["PAYBACK"], count=1),
    "Onrush": lambda: dict(count=2), "Daybreak": lambda: dict(turns=M.D["DAYBREAK"]), "Bastion": lambda: dict(share=M.SK["Bastion"]["mult"]),
    "Hold the Line": lambda: dict(share=(1 / 3.0,)), "Sanctuary": lambda: dict(share=M.SK["Sanctuary"]["mult"]),
    "Burst": lambda: dict(count=M.SK["Burst"]["brace"]), "Earthsplitter": lambda: dict(count=M.SK["Earthsplitter"]["brace"]),
}


def of_today(name, s):
    """The numbers of a move of today's rules (GROWTH=0)."""
    f = Facts()
    if s is not None:
        f.put("mult", own=1.0)
        f.put("turns", turns=s["turns"])
        if s.get("kw"):
            code(f, s["kw"])
    if name in POWERS:
        f.put("today's rules", **POWERS[name]())
    return f


def missing(w):
    """Things without a text, and texts of nothing."""
    out = []
    want = dict(moves=None, bases=set(G.BASE), forms=set(G.FORMS), cards={n for n, c in G.CARDS.items() if "needs" not in c},
                knots={n for n, c in G.CARDS.items() if "needs" in c}, trophies=set(G.TROPHIES))
    for sec, names in want.items():
        if names is None:
            names = {n for c in CLASSES for n in G.spells_of(c)} | {"Strike", "Guard", "Potion"}
            out += ["moves: %s has no text" % n for n in sorted(names - set(w[sec]))]
            continue
        out += ["%s: %s has no text" % (sec, n) for n in sorted(names - set(w[sec])) if not (sec == "bases" and only_cost(n))]
        out += ["%s: %s is not in the content" % (sec, n) for n in sorted(set(w[sec]) - names)]
    for n, c in G.CARDS.items():
        if "needs" not in c and n in w["cards"] and len(w["cards"][n]["steps"]) != c.get("cap", 3):
            out.append("cards: %s has %d steps, its text %d" % (n, c.get("cap", 3), len(w["cards"][n]["steps"])))
    for n, c in G.TROPHIES.items():
        if n in w["trophies"] and w["trophies"][n].get("name") != c["name"]:
            out.append("trophies: %s is called %s here and %s in the content" % (n, w["trophies"][n].get("name"), c["name"]))
    return out


def only_cost(name):
    return set(G.BASE[name].get("fields", {})) <= {"cost"} and not G.BASE[name].get("rows")


def check(path=WORDS, notes=None):
    """The errors of a words file (notes: a list that takes what texts leave out)."""
    play()
    with open(path, encoding="utf-8") as fh:
        w = json.load(fh)
    err, n = missing(w), 0
    for sec, name, step, text, f, s, u, rs, long in entries(w):
        n += 1
        at = "%s %s%s" % (sec, name, " %d" % step if sec == "cards" else "")
        look(at, text, base_facts(f, text), s, u, err.append, True)
        if not long:
            err.append("%s: no long text (\"more\")" % at)
        else:
            look(at + ", long", long, base_facts(f, long), s, u, err.append)
        if notes is not None and sec in ("forms", "bases"):
            gone = left_out(long, s, rs)
            if gone:
                notes.append("%s does not say: %s" % (at, ", ".join(gone)))
    return err, n


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["show"]:
        play()
        with open(WORDS, encoding="utf-8") as fh:
            w = json.load(fh)
        for sec, name, step, text, f, s, u, rs, long in entries(w):
            if len(args) < 2 or name == " ".join(args[1:]):
                print("%-9s %-18s %s %s" % (sec, name, step or " ", fill(text, u, s) if u is not None else text))
                if len(args) > 1:
                    print("%-9s %-18s %s %s" % ("", "", " ", fill(long, u, s) if u is not None else long))
        sys.exit(0)
    told = [] if "notes" in args else None
    err, n = check(notes=told)
    for x in err + (told or []):
        print(x)
    print("words: %d things, a short and a long text each, %d errors%s" % (n, len(err), "" if told is None else ", %d notes" % len(told)))
    sys.exit(1 if err else 0)
