#!/usr/bin/env python3
"""Attribute points (POINTS=1; Claude's call of Dec 25, 2026, on Angel's words of that day: "Didn't we talk about having the people level
up their natural stats? Like giving plus 1 strength to the warrior/ attribute points?"). The reference model's file for them: what a point
is worth, what a hero learns at 3, 6 and 10 points of one attribute, who places what. With POINTS=0 nothing here is called.

One point a level for each hero, placed by the player in one of six attributes. A point is worth what one can feel (D["PT"]): a blow of a
weapon, a spell, health, mana, a sidestep, a die to turn over. The three hidden points a level that rules_d20's heroes share out by their
class's weights are gone in its place, but for PT.AUTO of them, with which a class stays what it is.

At 3, 6 and 10 points of one attribute the hero learns something (content/points.json, "steps"): a number of its own that growth's engine
reads (growth.OWN) or a change of one of its numbers, as a card has them, some of them so much for every point placed ("each").

Strength is the arm: whoever fights with a weapon hits harder with every move of it; whoever fights with spells, with the Strike alone.
Magic is the spells, heals and shields; whoever has none is hurt less by the spells of others.

What a hero has placed is kept with its forms and cards (state["grown"][seat]["placed"], and "last": the attribute it placed last). A hero
met outside a run has placed one a level by its class's plan. state["since"]: the level a journey began to have points at (a journey saved
before there were any goes on: its heroes keep the hidden points of the levels behind them).

Nothing here draws a die, but for the free Strike of a kill (growth.free_blow).
"""
import json
import os

M = D = K = G = None                # rules_d20, its tables and growth, bound at the end of rules_d20's import (bind)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "points.json")
ATTRS = ("might", "mind", "vitality", "spirit", "agility", "luck")       # in the order they are shown
AT = (3, 6, 10)                     # the points of an attribute that bring a step
DATA, NAME, STEPS = {}, {}, {}      # the file; an attribute's name on the screen; its three steps

# A hero's own numbers that a step gives (put among growth.OWN's), and what they are without it.
OWN = dict(
    FINISH=0,           # whoever a hit of its leaves with this much health or less falls
    NEXT=0,             # 1: a kill of its own move gives a free Strike when the move is whole
    STREAK=0,           # every enemy it kills makes its hits so much stronger until the fight is over
    SKIN=0,             # a spell it pays for puts a shield of so much round it, till its next turn
    FRESH=0,            # another spell than its last does so much more: damage to each body, health, shield
    HOUSE=0,            # 1: every second spell of a fight is free
    BREATH=0,           # so much health back when a fight is won
    DUG_IN=0,           # ... and when it guards
    STUBBORN=0,         # 1: under half its health a blow does half to it
    EARLY=0.0,          # a fight starts with this share of its mana (0: as everybody's, START_MANA)
    WELL=0,             # everyone of the band gets so much more mana as its turn starts, while this hero stands
    HALF_CUP=0,         # 1: half the charge is still there after its Signature
    CLEAN=0,            # 1: its sidestep dodges the whole blow
    MOVING=0,           # 1: after its Strike the next blow at it keeps the lower of two dice
    THIRD=0,            # every so many rounds it acts twice
    TURNS_OVER=0,       # a die of its that shows this or less turns itself over
    HOT_HAND=0,         # 1: an action in which it crits gives one more, once a turn
)


def bind(m):
    """rules_d20 calls this at the end of its import, before growth reads its own file."""
    global M, D, K, G
    M, D, K, G = m, m.D, m.K, m.G
    G.OWN.update(OWN)
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def load(data):
    err = errors(data)
    if err:
        raise ValueError("rules/content/points.json names what the model does not know: " + "; ".join(err[:40]))
    DATA.clear()
    DATA.update(data)
    for a in data["attributes"]:
        NAME[a["id"]], STEPS[a["id"]] = a["name"], a["steps"]


def errors(data):
    """Everything in points.json the model cannot play."""
    err, seen = [], set()
    if tuple(a["id"] for a in data["attributes"]) != ATTRS:
        err.append("attributes: %s" % [a["id"] for a in data["attributes"]])
    for a in data["attributes"]:
        if tuple(s["at"] for s in a["steps"]) != AT:
            err.append("%s: steps at %s" % (a["id"], [s["at"] for s in a["steps"]]))
        for s in a["steps"]:
            at = "%s %s" % (a["id"], s.get("id"))
            if s.get("id") in seen or set(s) - {"at", "id", "say", "more", "mods", "shows"}:
                err.append("%s: id or fields" % at)
            seen.add(s.get("id"))
            if len(s["say"].replace("{n}", "00")) > 60:
                err.append("%s: %d letters" % (at, len(s["say"])))
            keys = set()
            for m in s["mods"]:
                ops = [o for o in ("add", "set", "each") if o in m]
                if m["key"] not in OWN and m["key"] not in M.STAT_KEYS or len(ops) != 1 or set(m) - {"key", ops[0]}:
                    err.append("%s: %r" % (at, m))
                keys.add(m["key"])
            if ("{n}" in s["say"]) != ("shows" in s) or s.get("shows", m["key"]) not in keys:
                err.append("%s: shows" % at)
    pairs = {" ".join(x) for x in [(a,) for a in ATTRS] + [(a, b) for i, a in enumerate(ATTRS) for b in ATTRS[i + 1:]]}
    if set(data["titles"]) != pairs or len(set(data["titles"].values())) != 21 or any(len(t) > 20 for t in data["titles"].values()):
        err.append("titles: %s" % sorted(set(data["titles"]) ^ pairs))
    lv = data["mastery"]["levels"]
    if len(lv) != 10 or lv != sorted(set(lv)) or lv[0] < 1:
        err.append("mastery: levels %s" % lv)
    for cls, a in data["first"].items():
        if cls not in M.CLASSES or a not in ATTRS:
            err.append("first: %s %s" % (cls, a))
    for cls, plan in data["plan"].items():
        if cls not in M.CLASSES or any(a not in ATTRS or n < 1 for a, n in plan) or sum(n for _, n in plan) < 24:
            err.append("plan: %s" % cls)
    return err


# ---- what a hero has placed

def fights_with(u):
    """Does this hero fight with a weapon (its Strike is a blow of one), or with spells?"""
    return u.name not in ("Mage", "Healer", "Skald")


def total(placed):
    return sum((placed or {}).values())


def hidden(level, since=1):
    """The points a hero of this level shares out by its class's weights: as ever up to the level points began at, PT.AUTO a level from there."""
    old = min(level, since)
    return K["HERO_BASE"] + K["PER_LEVEL"] * (old - 1) + M.R0.gear(old) + int(D["PT"]["AUTO"] * (level - old))


def of(state, seat):
    """What the hero in this seat has placed, by the run's state."""
    return state.get("grown", {}).get(seat, {}).get("placed") or {}


def steps(placed):
    """The steps these points have brought, as (its name, the changes of a card's kind with one value), an attribute after the other."""
    out = []
    for a in ATTRS:
        n = (placed or {}).get(a, 0)
        for s in STEPS[a]:
            if n >= s["at"]:
                out.append((s["id"], {"mods": [{"key": m["key"], "add" if "add" in m else "set": [m["each"] * n if "each" in m else m.get("add", m.get("set"))]}
                                               for m in s["mods"]]}))
    return out


def put(u, placed):
    """A hero's own numbers with what it has placed (its cards' and its trophy's changes come on top: growth.regrow, rules_d20.restat)."""
    if u.raw is None:
        u.raw = (u.power, u.magic, u.base_hp, u.base_mana, u.flow, u.base_flips, u.base_sides)
    n, one = (lambda a: (placed or {}).get(a, 0)), D["PT"]
    power, magic, hp, mana, flow, flips, sides = u.raw
    arm = fights_with(u)
    u.power = power + (one["MIGHT"] * n("might") if arm else 0)
    u.magic = magic + (0 if arm else one["MIND"] * n("mind"))
    u.arm = 0 if arm else one["ARM"] * n("might")            # a caster's Strike alone
    u.mail = one["MAIL"] * n("mind") if arm else 0           # whoever has no spells: so much less from a spell
    u.base_hp, u.base_mana, u.flow = hp + int(one["HEALTH"]) * n("vitality"), mana + one["MANA"] * n("spirit"), flow + one["FLOW"] * n("spirit")
    u.base_flips, u.base_sides = flips + int(one["FLIP"]) * n("luck"), sides + int(one["SIDE"]) * n("agility")


def place(u, seat, attr, state):
    """One point of the hero in this seat: its numbers follow at once, and what it can use up now is there now (health, a die, a sidestep)."""
    g = state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})
    placed = g.setdefault("placed", {})
    placed[attr] = placed.get(attr, 0) + 1
    g["last"] = attr
    hp, most, flips, sides = u.hp, u.max_hp, u.flips, u.sides
    G.grow(u, g)
    u.hp = min(u.max_hp, hp + max(0, u.max_hp - most)) if hp > 0 else 0
    u.flips = flips + (int(D["PT"]["FLIP"]) if attr == "luck" else 0)
    u.sides = sides + (int(D["PT"]["SIDE"]) if attr == "agility" else 0)
    step = next((s for s in STEPS[attr] if s["at"] == placed[attr]), None)
    M.NOTE and M.NOTE("  %s places a point: %s %d%s" % (u.name, NAME[attr], placed[attr], " (%s)" % step["id"] if step else ""))


def cards_first(frm, to, first=False):
    """Does the way from one level to another bring a card (first: a journey whose first night evolves a spell in its place)? Then the points are
    placed before it, on the heroes as they stand; where there is none the band is a level up at once and they are placed on what it is now."""
    return bool(D["GROW_CARDS"]) and any(lv % 2 == 0 and not (first and lv == 2) for lv in range(frm + 1, to + 1))


def level_up(party, state, frm, to):
    """A level is reached: each hero places a point for each level past frm, by the simulated player's way (chosen), seat by seat."""
    if not D["POINTS"]:
        return
    for seat, u in enumerate(party):
        if u.hero and u.grown is not None:
            for _ in range(due(state, frm, to)):
                place(u, seat, chosen(u.name, state["grown"].get(seat, {})), state)


def due(state, frm, to):
    """The points each hero gets on the way from one level to another: one a level, none for a level from before there were any."""
    return max(0, to - max(frm, state.get("since", 1)))


def begin(party, state):
    """A run begins: PT.START points a hero brings with it (what is kept between runs), placed by the simulated player."""
    if D["POINTS"]:
        for seat, u in enumerate(party):
            if u.hero and u.grown is not None:
                for _ in range(int(D["PT"]["START"])):
                    place(u, seat, chosen(u.name, state["grown"].get(seat, {})), state)


def title(placed):
    """What a hero with these points is called: by the two attributes it has the most in, the earlier shown first of equals; by one while it has
    put them all into that one; None before the first."""
    top = sorted((a for a in ATTRS if (placed or {}).get(a)), key=lambda a: (-placed[a], ATTRS.index(a)))[:2]
    return DATA["titles"][" ".join(sorted(top, key=ATTRS.index))] if top else None


# ---- the simulated player's way

def chosen(name, g):
    """Where the simulated player puts a hero's next point. PLACE, a word: nothing or "plan", its class's plan (points.json); "first", the tile
    that stands ready: the attribute it placed last, at first its class's own; an attribute: that one alone; "even": the one it has least of
    among those that suit it, in the order shown; or a list as "might3,vitality3,luck": that order, the last for ever. "Tank:luck;Mage:even": those
    two so, everybody else by the plan."""
    way, placed = str(D["PLACE"] or "plan"), g.get("placed") or {}
    if ":" in way:
        way = dict(w.split(":") for w in way.split(";")).get(name, "plan")
    if way == "first":
        return g.get("last") or DATA["first"][name]
    if way == "even":
        return min((a for a in ATTRS if a != ("mind" if name not in ("Mage", "Healer", "Skald") else "might")), key=lambda a: (placed.get(a, 0), ATTRS.index(a)))
    if way != "plan":
        rows = []
        for w in way.split(","):
            a = w.rstrip("0123456789")
            rows.append((a, int(w[len(a):] or 99)))
    else:
        rows = DATA["plan"][name]
    k = total(placed)
    for a, n in rows:
        if k < n:
            return a
        k -= n
    return rows[-1][0]


def planned(name, level):
    """What a hero of this level has placed by its class's plan: one met outside a run."""
    g = {}
    for _ in range(max(0, level - 1) + int(D["PT"]["START"])):
        a = chosen(name, g)
        g.setdefault("placed", {})
        g["placed"][a] = g["placed"].get(a, 0) + 1
        g["last"] = a
    return g.get("placed", {})


# ---- in a fight: the hooks rules_d20 and growth call, each in its place

def felt(att, tgt, skl, raw):
    """The last word on what a full hit does (rules_d20.damage): what a move brings on top (plus), a streak; what a member who has no spells
    keeps off of a spell; half to who is too stubborn."""
    if att.side == 0:
        return raw + skl.get("plus", 0) + att.gn.get("streak", 0)
    if tgt.mail and M.reach(att, skl) == "spell":
        raw = max(0.25 * raw, raw - tgt.mail)
    if tgt.hp < 0.5 * tgt.max_hp and G.own(tgt, "STUBBORN"):
        raw *= 0.5
    return raw


def turns_over(att, dice):
    """A die as it falls: a low one of a hero with TURNS_OVER lies on its other side (a 1 is a 20). What of it is told."""
    n = G.own(att, "TURNS_OVER") if att.hero and att.grown is not None else 0
    out = ""
    for i, d in enumerate(dice):
        if d <= n:
            dice[i] = 21 - d
            out += ", a %d turns itself over" % d
            att.f.count("turned over")
    return out


def dodges(tgt, att, skl, dmg, f):
    """Does a blow at a member miss it whole: one it would sidestep, by a sidestep of its own with CLEAN? It is used up."""
    if tgt.side != 0 or not tgt.hero or not G.own(tgt, "CLEAN") or dmg - tgt.shield < D["SIDE_AT"] * tgt.max_hp or M.guard_steps(tgt, dmg):
        return False
    s = G.saver(tgt)
    if s is None or s[1] != "side" or (skl["omen"] and D["OMEN_GUARD"] and tgt.guard):
        return False
    G.saves(tgt, att, f)
    f.count("dodged")
    f.tell(s[0], G.card_of(tgt, "CLEAN"), "%s is not there any more" % tgt.name)
    return True


def finish(att, t, deg, f):
    """A hit that leaves an enemy with FINISH health or less fells it."""
    n = G.own(att, "FINISH") if att.hero else 0
    if n and deg >= 2 and t.side == 1 and 0 < t.hp <= n:
        t.hp, t.killer = 0, att
        f.count("finished")
        f.tell(att, G.card_of(att, "FINISH"), "%s falls" % t.name)


def killed(att, b, f):
    """An enemy fell to a hero's blow: a streak grows; the move, when it is whole, is followed by a free Strike."""
    if not att.hero or b.tgt.side != 1:
        return
    n = G.own(att, "STREAK")
    if n:
        att.gn["streak"] = att.gn.get("streak", 0) + n
        f.count("streak")
        f.tell(att, G.card_of(att, "STREAK"), "his hits do %d more" % att.gn["streak"])
    if G.own(att, "NEXT") and not b.cast.free:
        src = G.card_of(att, "NEXT")
        if not any(a[1] == src for a in b.cast.strikers):
            b.cast.strikers.append((att, src, 1.0, None, "Strike", {}))


def crit(att):
    """A hero's own action has a crit in it."""
    att.gn["crit now"] = True


def more_actions(u, rnd, first):
    """The actions a hero's turn has on top: with THIRD one in every third round (first: asked before its first action); with HOT_HAND
    one after an action with a crit, once a turn."""
    if not u.hero or u.grown is None or u.hp <= 0:
        return 0
    if first:
        n = G.own(u, "THIRD")
        u.gn.pop("crit now", None)
        if n and rnd % n == 0:
            u.f.count("third wind")
            u.f.tell(u, G.card_of(u, "THIRD"), "two actions this round")
            return 1
        return 0
    if u.gn.pop("crit now", None) and G.own(u, "HOT_HAND") and u.gn.get("hot hand") != M._CLOCK[1]:
        u.gn["hot hand"] = M._CLOCK[1]
        u.f.count("hot hand")
        u.f.tell(u, G.card_of(u, "HOT_HAND"), "one more action")
        return 1
    return 0


def fight_starts(u):
    """A fight starts: with EARLY that share of the mana at the least."""
    x = G.own(u, "EARLY")
    if x:
        u.mana = max(u.mana, x * u.max_mana)


def turn_starts(u):
    """A member's turn starts, its flow in: what the wells of the band give (every hero's with WELL who stands)."""
    n = sum(G.own(h, "WELL") for h in u.team if h.hero and h.hp > 0 and h.own)
    if n:
        u.mana = min(u.max_mana, u.mana + n)


def is_spell(u, s):
    """A move that costs mana by itself (whatever makes it free now), and no stolen one."""
    return not s.get("free_use") and s is not u.sig and M.sparam(u, s, "cost") > 0


def on_the_house(u, s):
    """Is this spell free, being the second, the fourth ... of the fight (HOUSE)?"""
    return bool(G.own(u, "HOUSE")) and u.gn.get("spells", 0) % 2 == 1 and is_spell(u, s)


def fresh(u, s):
    """The spell as he casts it: with FRESH and another one before it, so much more in it (plus)."""
    n = G.own(u, "FRESH")
    return dict(s, plus=s["plus"] + n, _at={}) if n and is_spell(u, s) and u.gn.get("last spell") != s["name"] else s


def spell_cast(u, s, f):
    """A spell is paid for: it counts, and with SKIN a shield stands round him. The move as it is cast now (fresh)."""
    if not is_spell(u, s):
        return s
    if on_the_house(u, s):
        f.count("on the house")
        f.tell(u, G.card_of(u, "HOUSE"), "this one is free")
    s2 = fresh(u, s)
    if s2 is not s:
        f.count("fresh")
    u.gn["spells"], u.gn["last spell"] = u.gn.get("spells", 0) + 1, s["name"]
    n = G.own(u, "SKIN")
    if n:
        f.count("skin")
        if u.shield < n:
            G.shield(u, u, float(n), 1, f, G.card_of(u, "SKIN"))
            f.tell(u, G.card_of(u, "SKIN"), "a shield of %d" % n)
    return s2


def struck_out(u, s, f):
    """His Strike is done: with MOVING the next blow at him keeps the lower of two dice."""
    if s["name"] == "Strike" and G.own(u, "MOVING") and u.hp > 0:
        G.wear(u, "wary", 1, u, G.card_of(u, "MOVING"))
        f.count("moving")
        f.tell(u, G.card_of(u, "MOVING"), "he is hard to hit")


def guards(u, f):
    n = G.own(u, "DUG_IN")
    if n and u.hp > 0:
        G.restore(u, u, n, f, G.card_of(u, "DUG_IN"))


def after_fight(party):
    """A fight is won: whoever has BREATH and stands gets so much health back."""
    for u in party:
        n = G.own(u, "BREATH") if u.hero and u.grown is not None and u.hp > 0 else 0
        if n and u.hp < u.max_hp:
            u.hp = min(u.max_hp, u.hp + n)
            M.NOTE and M.NOTE("  %s takes a deep breath (%d/%d)" % (u.name, u.hp, u.max_hp))


# ---- what the simulated player makes of it

def guard_worth(u):
    n = G.own(u, "DUG_IN")
    return min(n, M.top(u) - u.hp) * (1.2 if u.hp < 0.5 * u.max_hp else 0.5) if n else 0.0


def strike_worth(u, mine):
    """A Strike that makes the next blow at him roll low: a quarter of what comes at him."""
    return 0.25 * mine if G.own(u, "MOVING") and "wary" not in u.worn else 0.0


def spell_worth(u, s, mine):
    """The shield a spell puts round him: what it would stop of what comes at him."""
    n = G.own(u, "SKIN")
    return 0.8 * min(n, mine) if n and u.shield < n and is_spell(u, s) else 0.0
