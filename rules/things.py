#!/usr/bin/env python3
"""What a won fight leaves (THINGS=1 over GROWTH=2; Claude's call of Dec 25, 2026, on Angel's words of that morning: "still feel like the
rewards are to empty like 25 gold and one bread doesnt feel like enough"). The reference model's fourth file: rules_d20.py plays a fight,
growth.py what a hero has learned, foes.py the enemies, road_d20.py the journey; this file holds the things a hero wears and the band carries,
and the chest they come out of. With THINGS=0 nothing here is called and no die is drawn.

A thing is data (rules/content/things.json); this file knows parts, never names. It is said as a card is, in growth.py's words: mods (changes of the
hero's own numbers or of a move's fields) and rows (when, if, do). A hero wears a weapon and a charm beside its trophy, the band carries relics and a
belt of bottles. A weapon and a charm have two steps: found once, and great, once the same is found again (from the second land on). A potion is the
belt's red bottle: state["potions"] counts those as ever, state["belt"] names the others.

The file, in order:
  1  the content and its checks
  2  what a hero wears, turned into the moves it fights with
  3  the verbs only a thing has
  4  the moments of a fight
  5  bottles
  6  the chest, and the trader's stall
  7  the simulated player's bottles
  8  the numbers in the texts

The draws. A die held over an enemy is growth's (hold). A chest, thing by thing: its kind, when the chest asks for one of several (one pick by "kinds");
whose it is, if one wears it (one pick among those not yet named in this chest, and of them among those who wear nothing of the kind, while there are
such); which it is (one pick: a charm that suits its hero weighs SUITS, a bottle its "often"). A boss's own relic comes without a draw. From the second
land on the last thing of any other chest may be the great version of one a hero wears: while there is such a one, first of all one unit against
RD.GREAT (none drawn when nobody has an empty place left for what this chest may hold: then it comes), and one pick among them.
A stall: two that are worn and two bottles, each as a chest's.
"""
import json
import os

M = G = D = K = SK = None               # rules_d20, growth and their tables, bound at the end of rules_d20's import (bind)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "things.json")
DATA, ITEMS = {}, {}
RED = None                              # the belt's red bottle, which is a potion

KINDS = ("weapon", "charm", "bottle", "relic")
WORN = ("weapon", "charm", "relics", "great")   # what a hero's growth holds of them, beside its trophy; great: the kinds whose thing is a great one
STEPS = {"weapon": 2, "charm": 2, "bottle": 1, "relic": 1}      # found, and found again
SLOTS = KINDS + ("any", "worn")         # what a chest asks for: a kind, any of three, or one of the two that are worn
BOXES = ("wood", "iron", "gold")
AIMS = ("self", "row", "all", "fallen")
SAY, MORE = 45, 28                      # the longest a text may be with its number in it: letters; and its second look: words
SUITS = 3                               # how much more often a charm comes for a class it suits
AT_START = ("status", "ignite", "shield", "sig", "hide", "first", "taunt", "empty")     # a fight begins with nobody's fall
FIELDS = {"id", "kind", "cls", "item", "who", "say", "more", "great", "mods", "rows", "free", "each", "boss", "road", "aim", "often", "do", "potion", "w"}


# ---- 1. the content and its checks

def bind(m):
    """rules_d20 calls this at the end of its import."""
    global M, G, D, K, SK
    M, G, D, K, SK = m, m.G, m.D, m.K, m.SK
    G.T = _me()
    for name, args, fn in _VERBS:
        G.VERBS[name] = (fn, set(args))
    G.WORTH.update(WORTH)
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def _me():
    import sys
    return sys.modules[__name__]


def load(data):
    """Takes the content: refuses it whole, naming everything it cannot play."""
    global RED
    err = errors(data)
    if err:
        raise ValueError("rules/content/things.json: " + "; ".join(err[:40]))
    DATA.clear()
    DATA.update(data)
    ITEMS.clear()
    ITEMS.update((x["id"], x) for x in data["things"])
    RED = next(x["id"] for x in data["things"] if x.get("potion"))


def errors(data):
    err, seen = [], set()
    for k, plan in data["chests"].items():
        if plan["box"] not in BOXES or not plan["things"] or any(x not in SLOTS for x in plan["things"]) or not 1 <= plan["take"] <= len(plan["things"]):
            err.append("chest %s: %r" % (k, plan))
    if set(data["kinds"]) != {"bottle", "charm", "weapon"} or any(w <= 0 for w in data["kinds"].values()) or data["belt"] < 1:
        err.append("kinds or belt")
    for x in data["things"]:
        at, kind = "thing %s" % x.get("id"), x.get("kind")
        if not isinstance(x.get("id"), str) or x["id"] in seen or x["id"] in SK or x["id"] in G.CARDS or x["id"] in G.FORMS:
            err.append("%s: an id of its own" % at)
        seen.add(x.get("id"))
        if kind not in KINDS or set(x) - FIELDS:
            err.append("%s: kind %r, fields %r" % (at, kind, sorted(set(x) - FIELDS)))
            continue
        for y, of in ((x, at), (x.get("great"), at + " great")):
            if y is None:
                continue
            if not y.get("say") or len(y["say"].replace("{n}", "88")) > SAY:
                err.append("%s: say is %d letters, %d at most" % (of, len(y.get("say") or ""), SAY))
            if len(" ".join(y.get("more", ())).split()) > MORE or not y.get("more"):
                err.append("%s: more is %d words, %d at most" % (of, len(" ".join(y.get("more", ())).split()), MORE))
            if any(w in " ".join([y["say"]] + list(y["more"])) for w in ("%", " percent")):
                err.append("%s: a percentage" % of)
        if (STEPS[kind] == 2) != ("great" in x):
            err.append("%s: a %s's steps" % (at, kind))
        if (kind == "weapon") != ("cls" in x) or (kind == "weapon") != ("item" in x) or (kind == "charm") != ("who" in x) or (
                kind == "relic") != ("boss" in x) or (kind == "relic") != ("each" in x) or (kind == "bottle") != ("aim" in x and "often" in x):
            err.append("%s: a %s's own fields" % (at, kind))
        if x.get("cls", "Tank") not in M.CLASSES or any(c not in M.CLASSES for c in x.get("who", ())) or x.get("boss", "Hedera") not in M.F.T:
            err.append("%s: cls, who or boss" % at)
        if x.get("aim", "self") not in AIMS or x.get("free", "plain") != "plain" or set(x.get("road", ())) - {"meals"}:
            err.append("%s: aim, free or road" % at)
        if (kind == "bottle") != ("do" in x) or (kind == "bottle" and ("rows" in x or "mods" in x)) or not (
                x.get("do") or x.get("rows") or x.get("mods") or x.get("road")):
            err.append("%s: it does nothing, or what it does is said in the wrong place" % at)
        for r in x.get("rows", ()):
            if r.get("when") == "start" and any(d.get("verb") not in AT_START for d in r.get("do", ())):
                err.append("%s: a fight cannot start so" % at)
    if sum(1 for x in data["things"] if x.get("potion")) != 1:
        err.append("one bottle is the potion")
    for kind in ("weapon", "charm"):
        if sorted(data["stock"][kind]) != sorted(x["id"] for x in data["things"] if x.get("kind") == kind):
            err.append("stock: every %s once" % kind)
    return err + G.errors({"forms": (), "cards": (), "knots": (), "things": [dict(x, steps=STEPS.get(x.get("kind"), 1)) for x in data["things"]]})


def stock(lands):
    """The weapons and charms in the chests of a player who has walked so many lands, won or lost: the first of each at the start, one of each more
    after every land, until all are in."""
    n = int(DATA["stock"]["first"]) + lands
    return set(DATA["stock"]["weapon"][:n]) | set(DATA["stock"]["charm"][:n])


def of_kind(kind, cls=None):
    return [x for x in DATA["things"] if x["kind"] == kind and (cls is None or x.get("cls") == cls)]


# ---- 2. what a hero wears, turned into the moves it fights with

def worn(g):
    """What a hero has on (g: its growth) and at which step, in the order its rows are read: its charm, the band's relics as they were won, its weapon
    last. (A relic that is done once for the band lies with its first hero alone: put.)"""
    def one(kind):
        return [(ITEMS[g[kind]], 2 if kind in (g.get("great") or ()) else 1)] if g.get(kind) else []
    return one("charm") + [(ITEMS[i], 1) for i in g.get("relics") or ()] + one("weapon")


def dress(u, mine):
    """The rows of blows and the changes of moves that things bring, laid on every move of the bar and on the Signature, after everything a hero has
    learned (regrow has read their numbers and their rows of the fight's moments). The Strike knows its weapon, the free ones too (u.bare); one that
    lands late or must be loaded ("free": "plain") does nothing to a free Strike."""
    moves = u.kit + [u.sig]
    for x, step in mine:
        weapon = x["kind"] == "weapon"
        u.bare = moves[0]
        rows = [r for r in G.rows_at(x["id"], x.get("rows", ()), step) if r.when in G.MOVE_WHENS]
        ch = [(k.partition("@")[0], k.partition("@")[2], op, v) for k, op, v in G.changes(x.get("mods", ()), step) if "@" in k]
        for i, s in enumerate(moves):
            got = [r for r in rows if G.could(r, s, u.name)]
            mods = [(field, op, v) for field, sel, op, v in ch if G.picks(sel, s)]
            if got or mods:
                s = dict(s, rows=s["rows"] + got, by=dict(s["by"]), _at={})
                for field, op, v in mods:
                    s[field] = G.folded(s[field], [(op, v)])
                    s["by"][field] = x["id"]
                moves[i] = s
        if weapon:
            moves[0] = dict(moves[0], weapon=x["id"], _at={})
            if x.get("free") == "plain":
                u.bare = dict(u.bare, weapon=x["id"], bare=True, _at={})
                continue
        u.bare = moves[0]
    u.kit, u.sig = moves[:-1], moves[-1]


# ---- 3. the verbs only a thing has: fn(u, t, d, b, f, src), as growth's

_VERBS = []


def _verb(name, *args):
    def put_(fn):
        _VERBS.append((name, args, fn))
        return fn
    return put_


@_verb("act", "quick", "n")
def _act(u, p, d, b, f, src):
    """It acts when the move in hand is whole, beside its own turn, n times; quick: with a quick action of its own before the first."""
    n = int(d.get("n", 1))
    if p.hp > 0 and any(e.hp > 0 for e in u.opp):
        f.tell(u, src, "%s acts at once%s" % (p.name, ", twice" if n == 2 else ""))
        f.todo.append(lambda: G.act_now(p, n, f, bool(d.get("quick"))))


@_verb("hide", "n")
def _hide(u, p, d, b, f, src):
    """Nobody aims at it until its n-th move that rolls at an enemy (shows)."""
    G.wear(p, "unseen", 99, u, src, n=int(d.get("n", 1)))
    f.tell(u, src, "nobody aims at %s" % p.name)


@_verb("first")
def _first(u, p, d, b, f, src):
    """Its place in the order is before everyone's, in round 1 too when the enemies open it."""
    p.order = max(x.order for x in f.party + f.foes) + 1
    p.gn["first"] = True
    f.tell(u, src, "%s goes first" % p.name)


@_verb("taunt", "turns")
def _taunt(u, p, d, b, f, src):
    """Every blow at one goes at it, for so many of its turns."""
    p.taunt = max(p.taunt, int(d["turns"]))
    f.tell(u, src, "they all aim at %s" % p.name)


@_verb("empty")
def _empty(u, p, d, b, f, src):
    p.mana = 0.0
    f.tell(u, src, "%s has no mana" % p.name)


@_verb("ignite", "x", "turns")
def _ignite(u, t, d, b, f, src):
    """A Burn as large as its bearer hits, whatever its class: x of the larger of its Power and its Magic a turn."""
    if t.hp > 0:
        was = t.burn_t > 0
        t.burn_t = max(t.burn_t, int(d["turns"]) + G.own(u, "BURN_MORE"))
        t.burn_d, t.burn_by = max(t.burn_d, d["x"] * best(u)), u.slot
        f.tell(u, src, "%s: burn" % t.name)
        G.laid(u, t, "burn", was, f)


@_verb("foresee")
def _foresee(u, t, d, b, f, src):
    """Its next die is rolled now and lies open over it."""
    G.hold(u, t, f, src)


@_verb("store", "x", "max", "n")
def _store(u, p, d, b, f, src):
    """x of what the blow did waits for the next mend (rings), the last few blows alone; it will go to so many of the band."""
    kept = u.gn.setdefault("bell", [])
    kept.append(d["x"] * b.dmg)
    del kept[:-int(d["max"])]
    u.gn["bell src"], u.gn["bell n"] = src, int(d.get("n", 1))
    f.tell(u, src, "%d waits for the next heal" % sum(kept))


@_verb("gulp")
def _gulp(u, p, d, b, f, src):
    """What a potion mends (POTION), of whoever drinks."""
    M.mend(u, p, int(K["POTION"] * p.max_hp + 0.5))


@_verb("fill")
def _fill(u, p, d, b, f, src):
    p.mana = float(p.max_mana)
    f.tell(u, src, "%s: %d mana" % (p.name, p.mana))


@_verb("fog", "turns")
def _fog(u, p, d, b, f, src):
    """Until its owner's next turn nobody of either side reaches a back rank that has a front."""
    G.lay(u, G.Thing("fog", u, int(d["turns"]), src), f)
    f.tell(u, src, "fog before both back rows")


@_verb("rouse", "x")
def _rouse(u, p, d, b, f, src):
    """One of the fallen stands again."""
    if p.hp <= 0:
        p.wound, p.hp = 0, max(1, int(d["x"] * p.max_hp + 0.5))
        G.up(p)
        f.tell(u, src, "%s stands up (%d)" % (p.name, p.hp))


def best(u):
    return max(u.power, u.magic) * u.out


# ---- 4. the moments of a fight

def starts(f):
    """The fight begins, the order rolled, before the enemies show their first moves: the heroes' rows of start, in seat order."""
    for u in f.party:
        if u.hero and u.ev:
            G.event(u, "start", G.Blow(u, None), f)


def rounds(f):
    """A round begins, the enemies' moves shown: the rows of round. (What the band carries works whether its bearer stands or not.)"""
    for u in f.party:
        if u.hero and u.ev:
            G.event(u, "round", G.Blow(u, None), f)


def ahead(u, rnd):
    """How far before everyone a unit's place in this round's order is, beside its number."""
    return 2000 if rnd == 1 and u.gn.get("first") else 0


def rushes(u, rnd, f):
    """(RUSH) How many actions more this turn has: one in the first round."""
    if rnd != 1 or not u.hero or not G.own(u, "RUSH"):
        return 0
    src = G.card_of(u, "RUSH")
    f.count("thing:" + src)
    f.tell(u, src, "two actions")
    return 1


def rests(u, rnd, f):
    """(RUSH 1) Does it sit out this turn: that of the second round?"""
    if rnd != 2 or not u.hero or G.own(u, "RUSH") != 1:
        return False
    f.tell(u, G.card_of(u, "RUSH"), "no turn this round")
    return True


def shows(u, c, f):
    """A member rolls at an enemy (c: the use of a move): a cloak that hides it from sight for so many moves counts it, once, and falls with the last."""
    w = u.worn.get("unseen")
    if w is None or w["turns"] < 99 or w.get("cast") is c:
        return
    w["n"], w["cast"] = w["n"] - 1, c
    if w["n"] <= 0:
        u.worn.pop("unseen")
        f.tell(u, w["src"], "%s can be seen" % u.name)


def aims_at(e, u):
    """Is a move this enemy shows aimed at this member alone?"""
    return any(s["kind"] == "attack" and s["target"] == "one" and t is u for s, t in e.intents)


def uses(u, s, f):
    """A Strike as his action: what it is struck with is counted; a shot must be loaded again."""
    if s["name"] == "Strike":
        if s["weapon"]:
            f.count("thing:" + s["weapon"])
        if G.own(u, "LOADED"):
            u.gn["empty"] = True


def loads(u, f):
    """Any other move loads it."""
    if u.gn.pop("empty", None):
        f.tell(u, G.card_of(u, "LOADED"), "loaded again")


def spell(u, s, f):
    """A move that is no Strike has been used, by the turn's action or its quick one: it loads a shot, and the rows of spell are read."""
    if s["name"] != "Strike" and u.hp > 0:
        loads(u, f)
        G.event(u, "spell", G.Blow(u, None, s), f)


def spark(u, f):
    """(SPARKS) His turn starts: so many sparks more, those of four turns at most."""
    n = min(4 * G.own(u, "SPARKS"), u.gn.get("sparks", 0) + G.own(u, "SPARKS"))
    if n > u.gn.get("sparks", 0):
        u.gn["sparks"] = n
        f.tell(u, G.card_of(u, "SPARKS"), "%d spark%s" % (n, "" if n == 1 else "s"))


def sparks(u, s, quiet):
    """The Strike as it throws the sparks he has: so many dice (one at the least), each at the share the thing names. quiet: it is only weighed."""
    n = max(1, u.gn.get("sparks", 0))
    if not quiet:
        u.gn["sparks"] = 0
    return dict(s, dice=n, mult=s["mult"] * (s["each"] if n == 1 else 1.0), _at={})


def rings(u, p, f):
    """A mend of hers is done: what her Strikes have stored goes with it, to the one it was for; of a mend for several (p None) to the most hurt. With a
    great bell the others have as much, the most hurt first."""
    kept = u.gn.pop("bell", None)
    if not kept:
        return
    p = p if p is not None and p.hp > 0 else M.most_hurt(u.team)
    rest = sorted((x for x in u.team if x.hp > 0 and x is not p), key=lambda x: (x.hp / float(x.max_hp), x.slot))
    for x in [p] + rest[:u.gn["bell n"] - 1]:
        G.restore(u, x, int(sum(kept) * M.mend_more(u) + 0.5), f, u.gn["bell src"])


def friend_falls(t, by, f):
    """A member has fallen: the others' rows of it, in seat order."""
    for h in t.team:
        if h is not t and h.hero and h.hp > 0 and h.ev:
            x = G.Blow(h, None, ally=t)
            x.by = by
            G.event(h, "friend_falls", x, f)


def catches(t, f, now=False):
    """(LAST_ACT) What would fell him leaves him one turn first, once a fight: he stands at 1, and nothing fells him until that turn is over. It comes when
    the move in hand is whole; now: a Burn brought him down as his own turn began, and that is the one."""
    w = t.gn.get("candle")
    if not t.hero or w == "out" or (w is None and not G.own(t, "LAST_ACT")):
        return False
    t.hp, t.killer = 1, None
    if w is None:
        src = G.card_of(t, "LAST_ACT")
        t.gn["candle"] = "now" if now else "lit"
        f.count("thing:" + src)
        f.tell(t, src, "%s first (1 left)" % ("one more turn" if G.own(t, "LAST_ACT") == 1 else "two more turns"))
        if not now:
            f.todo.append(lambda: last_turn(t, f))
    return True


def dying(p):
    """Is this the turn he was left, not mended yet?"""
    return p.hp == 1 and p.gn.get("candle") in ("lit", "now")


def last_turn(p, f):
    G.act_now(p, G.own(p, "LAST_ACT"), f)
    burns_down(p, f)


def burns_down(p, f, own=False):
    """The turn he was left is over (own: it was the one of the order). Who was not mended in it falls now, unless the fight is won."""
    if p.gn.get("candle") != ("now" if own else "lit"):
        return
    if own and G.own(p, "LAST_ACT") > 1:
        G.act_now(p, G.own(p, "LAST_ACT") - 1, f)
    p.gn["candle"] = "out"
    if p.hp == 1 and any(e.hp > 0 for e in p.opp):
        p.hp = 0
        f.tell(p, G.card_of(p, "LAST_ACT"), "it goes out")
        G.fallen(p, None, f)
        G.whole(f)


def glass(att, skl, out, f):
    """(ALL_CRIT) The roll is settled: were hits of it read as crits for a ring's sake? Told once a roll for whoever wears it."""
    told = []
    for tgt, deg, dmg, face, rneed, spell_, kept, need, kill in out:
        h = att if att.side == 0 else tgt
        if deg == G.CRIT and h not in told and (G.own(h, "ALL_CRIT") if h is att else G.own(h, "ALL_CRIT") == 1) and M.degree(kept, face, need, spell_, M.crit_from(att, tgt, skl)) == G.HIT:
            told.append(h)
            src = G.card_of(h, "ALL_CRIT")
            f.count("thing:" + src)
            f.tell(h, src, "a crit" if h is att else "a crit at %s" % h.name)


def crowned(t, dmg, f):
    """(CROWN) The first blow of a fight that would take SIDE_AT of a member's health or more, past its shield, does nothing."""
    if f.crowned or dmg - t.shield < D["SIDE_AT"] * t.max_hp:
        return False
    h = next((h for h in t.team if h.hero and G.own(h, "CROWN")), None)
    if h is None:
        return False
    f.crowned = True
    src = G.card_of(h, "CROWN")
    f.count("thing:" + src)
    f.tell(h, src, "%d at %s does nothing" % (dmg, t.name))
    return True


def fog(u):
    """Does fog stand before the back ranks of the fight this unit is in?"""
    for h in (u.team if u.side == 0 else u.opp) or ():
        if h.things and h.hp > 0:
            for th in h.things:
                if th.kind == "fog":
                    return True
    return False


# ---- 5. bottles

def size(state):
    """How many bottles the belt holds. holds: (BASE) so many on this journey."""
    return int(state.get("holds") or DATA["belt"])


def belt(state):
    """The bottles on the belt, by name: the red ones, then the others in the order they came."""
    return [RED] * state["potions"] + list(state.get("belt", ()))


def most(state):
    """How many red ones there may be, beside the others."""
    return max(0, size(state) - len(state.get("belt", ())))


def room(state):
    return max(0, most(state) - state["potions"])


def off(state, name):
    """One bottle less."""
    if name == RED:
        state["potions"] -= 1
    else:
        state["belt"].remove(name)


def sip(u, f):
    """A red one, drunk (rules_d20's act has taken it off the belt): today's potion, told as it always was."""
    x = ITEMS[RED]
    f.count("thing:" + RED)
    for d in x["do"]:
        G.VERBS[d["verb"]][0](u, u, d, G.Blow(u, None), f, RED)
    f.say("  %s drinks a potion (%d)" % (u.name, u.hp))
    share(u, x, f)


def use(u, name, at, f):
    """Any other bottle, as the turn's quick action. at: the rank it is thrown at ("front", "back"), the fallen it is for, or None."""
    x = ITEMS[name]
    off(f.state, name)
    f.count("thing:" + name)
    f.say("  %s %s" % (u.name, name))
    on = [e for e in G.above(u) if G.standing(e) == at] if x["aim"] == "row" else [at] if x["aim"] == "fallen" else [u]
    b = G.Blow(u, None)
    for d in x["do"]:
        for t in on:
            G.VERBS[d["verb"]][0](u, t, d, b, f, name)
    if x["aim"] == "self":
        share(u, x, f)
    G.whole(f)


def share(u, x, f):
    """(SHARE_DRINK) What he drinks, the friend who needs it most has too: health for the most hurt, mana for whoever has least of its own; 2: every friend."""
    w = G.own(u, "SHARE_DRINK")
    if not w:
        return
    src, near = G.card_of(u, "SHARE_DRINK"), [p for p in u.team if p is not u and p.hp > 0]
    for d in x["do"]:
        if d["verb"] == "gulp" and near:
            for p in near if w > 1 else [M.most_hurt(near)]:
                _gulp(u, p, d, None, f, src)
                f.tell(u, src, "%s drinks too (%d)" % (p.name, p.hp))
            f.count("thing:" + src)
        elif d["verb"] == "fill":
            dry = [p for p in near if p.max_mana > 0]
            for p in dry if w > 1 else sorted(dry, key=lambda p: (p.mana / float(p.max_mana), p.slot))[:1]:
                _fill(u, p, d, None, f, src)
            f.count("thing:" + src)


# ---- 6. the chest, and the trader's stall

def has(state, heroes):
    """The names of what the band has, but for red bottles: those may always come again."""
    out = set(state.get("belt", ())) | set(state.get("relics", ()))
    for seat, _ in heroes:
        g = state["grown"].get(seat, {})
        out |= {g[k] for k in ("weapon", "charm") if g.get(k)}
    return out


def one_worn(kind, heroes, state, on, not_, rng, stock_=None):
    """A weapon or a charm and whose it is. on: what lies there already; not_: what does not come; stock_: what is in the chests (None: everything)."""
    named = {o["seat"] for o in on}
    who = [h for h in heroes if h[0] not in named] or list(heroes)
    who = [h for h in who if not state["grown"].get(h[0], {}).get(kind)] or who
    seat, cls = who[rng.pick([1] * len(who))]
    had = has(state, heroes) | {o["id"] for o in on}
    pool = [x for x in of_kind(kind, cls if kind == "weapon" else None) if x["id"] not in had and (stock_ is None or x["id"] in stock_)]
    pool = [x for x in pool if x["id"] not in not_] or pool
    if not pool:                        # its class has them all: a charm in its place
        return one_worn("charm", heroes, state, on, not_, rng, stock_) if kind == "weapon" else None
    return dict(id=pool[rng.pick([SUITS if cls in x.get("who", ()) else 1 for x in pool])]["id"], seat=seat)


def one_bottle(state, on, not_, rng, red=True):
    """A bottle for the belt: no second of a kind but the red one, and no red one for a belt that is full."""
    had = set(state.get("belt", ())) | {o["id"] for o in on} | (set() if red and room(state) > 0 else {RED})
    pool = [x for x in of_kind("bottle") if x["id"] not in had]
    pool = [x for x in pool if x["id"] not in not_] or pool
    return dict(id=pool[rng.pick([x["often"] for x in pool])]["id"], seat=None)


def one_great(kinds, heroes, state, on, rng):
    """The great version of one a hero wears, or None: nobody has such a one, or it does not come this time. Of heroes not yet named in this chest first."""
    worn_ = [(seat, k) for seat, _ in heroes for k in kinds if state["grown"].get(seat, {}).get(k) and k not in (state["grown"][seat].get("great") or ())]
    if not worn_:
        return None
    places = any(not state["grown"].get(seat, {}).get(k) for seat, _ in heroes for k in kinds)
    if places and rng.unit() >= D["RD"]["GREAT"]:
        return None
    named = {o["seat"] for o in on}
    worn_ = [w for w in worn_ if w[0] not in named] or worn_
    seat, k = worn_[rng.pick([1] * len(worn_))]
    return dict(id=state["grown"][seat][k], seat=seat, great=1)


def slots(kind, n):
    """What a chest of this kind holds, by its slots. n: (BASE) so many things in place of the file's: one more of the first slot's kind each, or
    the first ones less."""
    out = list(DATA["chests"][kind]["things"])
    return out if not n else out[:1] * (n - len(out)) + out if n >= len(out) else out[len(out) - n:]


def chest(kind, foes, heroes, state, left, rng, land=1, stock_=None, n=0):
    """What rises out of a chest: [{"id", "seat"}], seat None for the band's; great: 1, the great version of what that hero wears. kind: fight, elite,
    mini, boss. foes: the names of who was beaten there. heroes: (seat, class) in seat order. left: what the last two chests kept."""
    on, lies = [], slots(kind, n)
    for i, slot in enumerate(lies):
        one = None
        if slot == "relic":
            had = has(state, heroes) | {o["id"] for o in on}
            pool = [x for x in of_kind("relic") if x["id"] not in had]
            mine = next((x for x in pool if x["boss"] in foes), None)
            if mine is None:
                pool = [x for x in pool if x["id"] not in left] or pool
                mine = pool[rng.pick([1] * len(pool))] if pool else None
            one = dict(id=mine["id"], seat=None) if mine else None
        elif i == len(lies) - 1 and land > 1:
            one = one_great(("weapon",) if slot == "weapon" else ("weapon", "charm"), heroes, state, on, rng)
        if one is None and slot != "relic":
            if slot in ("any", "worn"):
                may = [k for k in ("bottle", "charm", "weapon") if slot == "any" or k != "bottle"]
                slot = may[rng.pick([DATA["kinds"][k] for k in may])]
            one = one_bottle(state, on, left, rng) if slot == "bottle" else one_worn(slot, heroes, state, on, left, rng, stock_)
        if one:
            on.append(one)
    return on


def stall(heroes, state, rng, stock_=None):
    """What a trader has beside his own wares: two that are worn, two bottles (his potions are the red ones)."""
    on = []
    for slot in ("worn", "worn", "bottle", "bottle"):
        if slot == "worn":
            slot = ("charm", "weapon")[rng.pick([DATA["kinds"][k] for k in ("charm", "weapon")])]
        one = one_bottle(state, on, (), rng, False) if slot == "bottle" else one_worn(slot, heroes, state, on, (), rng, stock_)
        if one:
            on.append(one)
    return on


def instead(state, one):
    """The thing this one would take the place of, or None: what its hero wears there; of a full belt a red bottle, else the oldest. (A great one is the
    thing its hero has, grown.)"""
    kind = ITEMS[one["id"]]["kind"]
    if kind in ("weapon", "charm"):
        old = state["grown"].get(one["seat"], {}).get(kind)
        return None if old == one["id"] else old
    if kind == "bottle" and room(state) <= 0:
        return RED if state["potions"] > 0 else state["belt"][0]
    return None


def put(state, one, heroes):
    """The thing is the band's from now on. What it takes the place of goes: its name, or None."""
    x, old = ITEMS[one["id"]], instead(state, one)
    kind = x["kind"]
    if kind in ("weapon", "charm"):
        g = _grown(state, one["seat"])
        great = [k for k in g.get("great") or () if k != kind] + ([kind] if one.get("great") else [])
        g[kind] = x["id"]
        g["great"] = great
    elif kind == "relic":
        state["relics"].append(x["id"])
        for seat, _ in heroes if x["each"] else heroes[:1]:
            _grown(state, seat).setdefault("relics", []).append(x["id"])
    else:
        if old:
            off(state, old)
        if x["id"] == RED:
            state["potions"] += 1
        else:
            state["belt"].append(x["id"])
    return old


def called(one):
    """The name of a thing as it lies there: with "Great" before it for the second step."""
    return ("Great " if one.get("great") else "") + one["id"]


def _grown(state, seat):
    return state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})


def road(state, key):
    """How much of this the band's relics bring on the road ("meals": a cooked meal feeds it so many times more)."""
    return sum(ITEMS[i].get("road", {}).get(key, 0) for i in state.get("relics", ()))


# ---- 7. the simulated player's bottles

def reaches_for(u, party, foes, state, f):
    """Does it open a bottle that is no potion now, as its turn's quick action? In the belt's order, the first it finds worth it: whoever has fallen stands
    up while the fight is not nearly won; its mana when it can pay for nothing; a rank that would burn for twice what it does itself, or whose shown
    blows a Stagger would weaken by as much as it does itself; fog when what is shown at their back rank would take a third of somebody there."""
    live = [e for e in foes if e.hp > 0]
    left, own_ = sum(e.hp + e.shield for e in live), best(u)
    for name in list(dict.fromkeys(state.get("belt", ()))):
        x = ITEMS[name]
        for d in x["do"][:1]:
            v, at = d["verb"], None
            if v == "rouse":
                down = [p for p in party if p.hp <= 0 and p.at != "away"]
                at = max(down, key=lambda p: (p.hero, p.max_hp, -p.slot)) if down and left > 3.0 * own_ else None
                go = at is not None
            elif v == "fill":
                paid = [M.cost_of(u, s) for s in u.kit if M.cost_of(u, s) > 0]
                go = bool(paid) and u.mana < min(paid) and left > 4.0 * own_
            elif v == "fog":
                inc = M.incoming(party, foes, u)[1]
                go = any(not M.in_front(p) and p.hp > 0 and inc[id(p)] >= p.max_hp / 3.0 for p in party) and any(M.in_front(e) for e in live)
            else:
                rows = []
                for r in ("front", "back"):
                    on = [e for e in G.above(u) if G.standing(e) == r]
                    if v == "ignite":
                        w = sum(max(0.0, min(e.hp, d["turns"] * d["x"] * own_) - e.burn_t * e.burn_d) for e in on)
                    else:
                        w = sum(M.stagger_worth(e, party) for e in on if e.steady == 0 and not e.stag)
                    rows.append((w, -len(rows), r))
                w, _, at = max(rows)
                go = w >= (2.0 if v == "ignite" else 1.0) * own_
            if go:
                use(u, name, at, f)
                return True
    return False


WORTH = {
    "ignite": lambda u, d, e, s: max(0.0, min(e.hp, d["x"] * best(u) * d["turns"]) - e.burn_t * e.burn_d),
    "store": lambda u, d, e, s: G.mend_worth(u, 0.7 * d["x"] * M.damage(u, e, s)),
}


# ---- 8. the numbers in the texts

def number(x, u, step=1):
    """The number a thing's text gives ({n}) for this hero; None: it has none. A Strike's: what one full blow of it does."""
    strike = (K["STRIKE_MAGIC"] * u.magic if M.bolt(u) else u.power) * SK["Strike"]["mult"] * u.out
    v, any_ = strike, False
    for m in x.get("mods", ()):
        if m["key"] in ("mult@Strike", "each@Strike"):
            v, any_ = v * (m["mul"] if "mul" in m else m["set"])[step - 1], True
    if any_:
        return int(v + 0.5)
    for d in [d for r in G.rows_at(x["id"], x.get("rows", ()), step) for d in r.do] + list(x.get("do", ())):
        if d["verb"] == "gulp":
            return int(K["POTION"] * u.max_hp + 0.5)
        if "x" in d:
            of = {"strike": strike, "ignite": best(u), "rouse": None, "store": None}.get(d["verb"], "of")
            if of == "of":
                of = {"best": best(u), "health": u.max_hp, "flow": u.flow}.get(d.get("of"))
            if of is not None:
                return int(d["x"] * of + 0.5)
    return None


def says(x, u, what="say", step=1):
    """A thing's text for this hero: "say", or "more", its second look."""
    n, y = number(x, u, step), x["great"] if step > 1 else x
    t = y["say"] if what == "say" else " ".join(y["more"])
    return t.replace("{n}", str(n)) if n is not None else t
