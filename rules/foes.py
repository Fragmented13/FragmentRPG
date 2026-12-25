#!/usr/bin/env python3
"""The enemies of three lands (FOES=2; Claude's call of Dec 21, 2026, on Angel's word of that day: enemies first, beside the
heroes). The reference model's third file: rules_d20.py plays a fight, this file holds what each new enemy does in it, and
which of them stand together. With FOES=0 nothing here is called, no die is drawn and no choice changes.

Data: rules/content/foes.json holds the creatures (numbers, words), their moves, the rooms and the log's lines. This file holds
the tricks, one a creature, by the id its creature names. A trick is seen before it matters and has an answer the party can give:

  spear      Trork Sentry: throws its spear at the back rank, then stands unarmed in its front rank till its next turn
  chant      Trork Doctor Witch: kneels; the others add a d4 to every roll until she is hit; she loses a turn getting up
  thread     Spider: ties the hardest hitter to it; his blows reach only the Spider till it is hit, or touched by fire
  among      Fen Stalker: leaps among the back rank and stays; shots and spells from there keep the lower die; a hit drives it out
  line       Mosshorn: a told run down a front hero and the one behind; if the front one guards it crashes and loses a turn
  spores     Root Spirit: a cloud on one rank for two of its turns; no mana comes in there; fire or storm clears it
  fed        Hedera: each Root Spirit gives her health as her turn starts, three times, unless she burns; she calls more
  kneel      Trork Chieftain: at half health on his knees till each of the band has had a turn, every hit a crit; then Bloodrage
  nerve      Goblin Scrapper: when another falls it cowers for its next turn, once a fight; hurt, it is up again
  loot       Goblin Thief: takes a potion (or a hero's mana) and is gone two turns later; felled in time it gives it back, and more
  fuse       Goblin Lobber: a told bomb; one hit and it goes off in its own rank
  stuck      Goblin Miner: a Downstrike that does not hit sticks: a turn lost, two dice against it
  door       Goblin Guardian: nobody in its back rank can be aimed at and it takes half, till three hits break the door
  fire       Goblin Burner: a hero it set on fire passes the fire to one beside him, unless he guards, which puts it out
  both       Goblin Mace: a told swing on both front ranks, its own too, then a turn of rest
  pulls      Magma Toad: pulls a back-rank hero to the front till his next turn ends; every blade still to come goes for him
  iron       Firesteel Golem: hotter each turn; takes little cold and much hot; white hot it spins; ice cracks it while it glows
  feast      Feastmaster: bearers bring him food; at half health he throws his own goblins, and is lost without one
  dish       Goblin Food Bearer: serves on its next turn and leaves; felled first, the band eats
  hatches    Void Larva: a Void Crawler as its third turn starts
  under      Void Crawler: out of reach under the ground; comes up beneath the last member who did anything but guard
  inside     Voidtaken Goblin: a Larva crawls out as it falls, unless a crit or light felled it
  mist       Void Spectre: blades and arrows only graze it, but for the turn after it has struck
  stare      Void Eye: stares at whoever struck it last; its side rolls two dice, the higher, against that member
  calls      Void Necromancer: a told call brings the last of them to fall back at half health, each once
  way        Void Tentacle: blades reach nobody else in its front rank while it stands
  weakest    Void Fiend: a told blow that lands on whoever has the smallest share of health when it lands
  learns     Voidtaken Bear: a blow of the same kind as the last one that landed only grazes it
  stone      Void Guardian: takes half; bent for a turn after its slam, each hit draws the blade out of its chest; drawn, it stands
             with the band, and the Great Void Eye climbs out of the wound
  within     Great Void Eye: the stare, and Tentacles in the way, until a third of its health is gone: then they wither, and none comes

A unit's trick is u.trk, its state u.tk (State): n counts the moves it has shown, or its heat; on: its state holds; who: whom it is
about; left: a count that runs down; what: a word. A member carries u.tied (the Spider that holds him), u.pulled and u.lit.
Where a body stands is u.at, growth's word: "among" (in the band's back rank: everybody reaches it) and "under" (nobody does) are
this file's. What the fight has in common is a Ring, u.ring.

Dice: a move that a trick picks by its own rhythm draws nothing; one picked by weight draws one pick, a target by Threat one pick
(rules_d20's pick_target). What joins, leaves, hatches, is called or loses health to its own side draws nothing. A room is one
weighted pick. Everything else is drawn by rules_d20's attack as ever.
"""
import json
import os
import re

M = D = K = None                    # rules_d20 and its tables, bound at the end of its import (bind)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "foes.json")
DATA, T, MOVES, ROOMS, SAY = {}, {}, {}, [], {}
MISS, GRAZE, HIT, CRIT = 0, 1, 2, 3
LONG = 150                          # the letters of a text at the most
MOST = 5                            # so many enemies stand at once: what would join a full side does not come
KINDS = ("attack", "kneel", "chants", "rest", "spores", "sprout", "rise", "pack", "flee", "bell", "serve", "hatch", "burrow",
         "drift", "call", "reach")
MOVE_FIELDS = ("id", "kind", "stat", "mult", "target", "reach", "element", "area", "leap", "omen", "wind", "brace", "kw", "turns",
               "firm", "close")
OWN = ("name", "land", "trick", "moves", "else", "text", "then", "more", "spread", "old", "only", "w", "resolve", "armour", "ward", "rank", "speed", "hp", "dmg", "weak",
       "resist", "undead", "rooted", "enrage", "n")
DAYS = ("1", "2", "3", "mini", "boss")


class State:
    """A trick's state on its creature."""
    __slots__ = ("n", "on", "who", "left", "what", "read", "fed")

    def __init__(self):
        self.n, self.on, self.who, self.left, self.what = 0, False, None, 0, None
        self.fed = 0                # a Root Spirit: how often its root has fed Hedera
        self.read = {}              # what its last roll read, by the member's slot: a degree, after every sidestep


class Ring:
    """What a fight has in common for the tricks: both sides, the log, who fell in order, who moved last, the giant's help."""

    def __init__(self, party, foes, state=None):
        self.party, self.foes = party, foes
        self.state = state if state is not None else {"potions": 0}
        self.log = self.res = None
        self.fallen, self.mover, self.giant = [], None, None
        self.last = None                # (LAST) the only one of the band still standing, once the others have fallen
        self.began = len(foes)          # (BASE) how many of them there were at the start

    def tell(self, what, u=None, v=None, n=None, k=None, m=None):
        """One event: counted, and one line of the log."""
        if self.res is not None:
            c = self.res.setdefault("fo", {})
            c[what] = c.get(what, 0) + 1
        self.log and self.log(SAY[what].format(u=u.name if u else "", v=v.name if v else "", n=n, k=k, m=m))


# ---- the data

def bind(m):
    """rules_d20 calls this at the end of its import."""
    global M, D, K
    M, D, K = m, m.D, m.K
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def load(data):
    err = errors(data)
    if err:
        raise ValueError("rules/content/foes.json is not what the model can play: " + "; ".join(err[:40]))
    DATA.clear()
    DATA.update(data)
    T.clear()
    MOVES.clear()
    for x in data["moves"]:
        s = M.S(x["id"], kind=x.get("kind", "attack"), stat=x.get("stat", "power"), mult=x.get("mult", 1.0), target=x.get("target", "one"),
                kw=x.get("kw"), turns=x.get("turns", 2))
        # firm: a told blow nothing breaks; close: a spell that is no shot, so its maker casts it from the front rank as well
        s.update(M.FIELDS, firm=False, close=False)
        s.update({k: v for k, v in x.items() if k in ("reach", "element", "area", "leap", "omen", "wind", "brace", "firm", "close")})
        MOVES[x["id"]] = s
    for x in data["creatures"]:
        T[x["name"]] = x
        if not x.get("old"):        # nobody else has this name: it changes nothing while FOES is off
            M.NUM[x["name"]] = (x["armour"], x["ward"], x["rank"], x["speed"])
    ROOMS[:] = data["rooms"]
    SAY.clear()
    SAY.update(data["say"])


def errors(data):
    """Everything in the file the model does not know: a trick, a field, a move's kind, a room's creature or day."""
    err, names, ids = [], set(M.ENEMIES), set()
    for x in data["creatures"]:
        at = x.get("name")
        if set(x) - set(OWN):
            err.append("%s: %r" % (at, sorted(set(x) - set(OWN))))
        if x.get("trick") not in TRICKS and (x.get("trick") or not x.get("old")):     # some of today's keep the trick rules_d20 gives them
            err.append("%s: trick %r" % (at, x.get("trick")))
        if bool(x.get("old")) != (at in M.ENEMIES):
            err.append("%s: old is for today's creatures alone" % at)
        if not x.get("old") and any(k not in x for k in ("w", "resolve", "armour", "ward", "rank", "speed", "hp", "dmg")):
            err.append("%s: numbers missing" % at)
        for k in ("text", "then", "more", "spread"):
            line = x.get(k, "" if k == "text" else "-")
            if not 0 < len(line) <= LONG:
                err.append("%s: %s has %d letters, 1 to %d can be read" % (at, k, len(line), LONG))
            err.extend("%s: %s asks for %r" % (at, k, w) for w in re.findall(r"{(.*?)}", line) if w not in x.get("n", {}) and w != "dish")
        for e in list(x.get("weak", ())) + list(x.get("resist", ())):
            if e not in ("fire", "ice", "earth", "storm", "light"):
                err.append("%s: element %r" % (at, e))
        names.add(at)
    whose = {m for x in data["creatures"] for m in x.get("moves", ())}
    err.extend("nobody has the move %s" % x["id"] for x in data["moves"] if x["id"] not in whose)
    err.extend("no move %s" % m for m in whose if m not in M.SK and all(m != x["id"] for x in data["moves"]))
    for x in data["moves"]:
        if set(x) - set(MOVE_FIELDS) or x.get("kind", "attack") not in KINDS or x["id"] in ids or x["id"] in M.SK:
            err.append("move %r" % x)
        ids.add(x.get("id"))
    seen = set()
    for r in data["rooms"]:
        if r["id"] in seen or r["day"] not in DAYS or r["land"] not in (1, 2, 3) or not r.get("q"):
            err.append("room %r" % r)
        seen.add(r["id"])
        err.extend("room %s: %r" % (r["id"], n) for n in r["foes"] if n not in names)
        if len(r["foes"]) > MOST:
            err.append("room %s: %d stand at most" % (r["id"], MOST))
    fields = re.compile(r"{(.*?)}")
    for k, line in data["say"].items():
        err.extend("say %s: %r" % (k, w) for w in fields.findall(line + data["over"].get(k, "")) if w not in ("u", "v", "n", "k", "m"))
    if set(data["say"]) != set(data["over"]) or any(len(x) > 22 for x in data["over"].values()):
        err.append("say and over: %r, or a word of more than 22 letters" % sorted(set(data["say"]) ^ set(data["over"])))
    for land in (1, 2, 3):
        err.extend("land %d has no room for day %s" % (land, d) for d in DAYS if not any(
            r["land"] == land and r["day"] == d for r in data["rooms"]))
    return err


def template(name):
    """A creature's template: rules_v0's, or one of this file's."""
    x = T.get(name)
    return x if x is not None and not x.get("old") else M.ENEMIES[name]


def nums(u):
    """The trick's own numbers (n), as its creature has them."""
    return T[u.name].get("n", {})


# ---- rooms

def day_of(st):
    """Which of its land's rooms a stage has: the boss's, the mini-boss's, or those of its day (the journey says it; else by its place)."""
    if st["kind"] in ("mini", "boss"):
        return st["kind"]
    return str(st.get("day") or (1 if st["pos"] <= 3 else 2 if st["pos"] <= 6 else 3))


def encounter(st, rng, heroes, met=None):
    """The room of a stage: one of its land's and day's, by weight, not one already met (met, a list of ids it adds to) while
    another is left. One pick."""
    pool = [r for r in ROOMS if r["land"] == st["act"] and r["day"] == day_of(st)]
    left = [r for r in pool if met is None or r["id"] not in met] or pool
    r = left[rng.pick([x.get("w", 1) for x in left])]
    if met is not None:
        met.append(r["id"])
    big = {"mini": D["MINIBOSS"], "boss": D["BOSS"]}.get(st["kind"])
    return [M.foe(n, st, heroes, big if i == 0 else None) for i, n in enumerate(r["foes"])]


# ---- a creature gets its trick; a fight starts

def give(u):
    """Its trick and a fresh state (rules_d20's tricks calls this for every enemy it makes)."""
    x = T.get(u.name)
    u.trk = x.get("trick") if x is not None and D["TRICKS"] and u.stage >= D["TRICKS_FROM"] else None
    u.tk = fresh(u)
    return u


def fresh(u):
    s = State()
    if u.trk == "door":
        s.left = int(nums(u)["door"])
    elif u.trk == "hatches":
        s.left = int(nums(u)["turns"])
    elif u.trk == "stone":
        s.left = int(nums(u)["notches"])
    elif u.trk == "fed":
        s.left = int(nums(u)["grows"])
    return s


def starts(party, foes, state, log, res):
    """A fight starts, every unit reset. The Eye looks at whoever has most Threat."""
    ring = Ring(party, foes, state)
    ring.log, ring.res = log, res
    for u in party + foes:
        u.ring = ring
        flows_again(u)
    for e in foes:
        e.tk = fresh(e)
        look(e, False)
    return ring


def ring_of(u):
    """u's fight, made on the spot for a blow struck outside one (the checks)."""
    if u.ring is None:
        party, foes = (u.team, u.opp) if u.side == 0 else (u.opp, u.team)
        starts(party, foes, None, None, None)
    return u.ring


def look(e, told=True):
    """An Eye that stares at nobody, or at one who fell, looks at whoever has most Threat."""
    if e.trk in ("stare", "within") and (e.tk.who is None or e.tk.who.hp <= 0):
        live = seen(e.ring.party)
        e.tk.who = max(live, key=lambda p: (p.threat, -p.slot)) if live else None
        if told and live:
            e.ring.tell("stares", e, e.tk.who)


# ---- who joins and who leaves

def room_left(ring):
    return sum(1 for f in ring.foes if f.hp > 0) < MOST


def join(ring, name, like, share=1.0, big=None, by=True):
    """A creature joins like's side, made as that stage makes it, at a share of its health; it acts from the next round on. None if
    the side is full."""
    if not room_left(ring):
        return None
    st, heroes = like.made
    c = M.foe(name, st, heroes, big)
    harder = like.power / like.power0 if like.power0 > 0 else 1.0     # the journey's own factor on its enemies' blows
    c.power, c.magic = c.power * harder, c.magic * harder
    if like.hpx != 1.0:                 # ... and on their health
        M.sturdier(c, like.hpx)
    if share != 1.0:
        c.hp = max(1, int(share * c.max_hp + 0.5))
    c.team, c.opp, c.ring, c.f = ring.foes, ring.party, ring, like.f
    c.order, c.slot = like.order, len(ring.party) + len(ring.foes)
    ring.foes.append(c)
    look(c)
    if by:
        ring.tell("joins", c, like)
    return c


def reinforce(ring, n):
    """(BASE) A burden of the band's: so many more come as a round begins, of those it began with that are no big ones, in turn; from the
    first that stands. Nobody comes into a fight that is won."""
    like = next((f for f in ring.foes if f.hp > 0), None)
    names = [f.name for f in ring.foes if not f.big and f.slot < len(ring.party) + ring.began] or [f.name for f in ring.foes[:1]]
    for i in range(n if like is not None else 0):
        join(ring, names[i % len(names)], like)


def leave(e, ring):
    """It is gone without having fallen: nobody felled it, and nothing that waits for a fall happens."""
    e.hp, e.gone, e.killer, e.left_us = 0, True, None, True
    e.intents = []
    if D["GROWTH"] and e.f is not None:
        M.G.home(e, e.f)
        e.gn["fell"] = True


def own_harm(ring, e, share, by=None):
    """A share of a creature's full health, lost to its own side: no roll."""
    lose(ring, e, max(1, int(share * e.max_hp + 0.5)), by, "own hurt")


def lose(ring, e, n, by, what):
    e.hp, e.cower, e.unhurt = max(0, e.hp - n), 0, False
    if e.hp == 0:
        e.killer = by
    ring.tell(what, e, n=n, k=e.hp)
    if e.hp == 0 and D["GROWTH"] and e.f is not None:
        M.G.fallen(e, by, e.f)


def step(e, rank):
    """It walks into a rank of its own side by itself: that is its place now."""
    e.rank, e.at = rank, None


# ---- what a creature shows next

def second(e, *names):
    """The moves of a fixed rhythm, in turn."""
    x = names[e.tk.n % len(names)]
    e.tk.n += 1
    return x


def others(e):
    return [x for x in e.team if x.hp > 0 and x is not e]


def picks(rng, opts):
    return opts[rng.pick([w for _, w in opts])][0]


def standing(foes, trk):
    return sum(1 for f in foes if f.hp > 0 and f.trk == trk)


def _witch(e, s, foes, rng):
    if s.on:
        return "Chants On"
    opts = [("Hex", 2)]
    if any(0 < f.hp < 0.7 * f.max_hp for f in foes):
        opts.append(("Dark Mend", 3))
    if s.n > 0 and others(e):
        opts.append(("Kneeling Chant", 2))
    s.n += 1
    return picks(rng, opts)


def _spider(e, s, foes, rng):
    s.n += 1
    return "Silk Thread" if s.n % 2 == 1 and s.who is None else "Fangs"


def _stalker(e, s, foes, rng):
    return "Rake" if e.at == "among" else second(e, "Long Leap", "Claw")


def _spirit(e, s, foes, rng):
    x = second(e, "Spore Cloud", "Root Lash", "Root Lash")
    if x == "Spore Cloud":          # the rank it will be laid on is shown with it: the back first, then the front, and so on
        want = "front" if s.what == "back" else "back"
        s.what = want if any(p.hp > 0 and M.in_front(p) == (want == "front") for p in e.opp) else "front"
    return x


def _hedera(e, s, foes, rng):
    s.n += 1
    if s.n > 1 and s.left > 0 and s.what != "Sprout" and standing(foes, "spores") < nums(e)["least"] and room_left(e.ring):
        s.what = "Sprout"
    else:
        s.what = picks(rng, [("Thorn Rake", 2)] + ([("Shriek", 1)] if s.what != "Shriek" else []))
    return s.what


def _toad(e, s, foes, rng):
    x = second(e, "Long Tongue", "Headbutt")
    return x if x == "Headbutt" or M.back(e.opp) else "Headbutt"


def _feastmaster(e, s, foes, rng):
    if s.on:
        return second(e, "Goblin Toss", "Belly Quake", "Big Fist", "Belly Quake")
    x = second(e, "Dinner Bell", "Big Fist", "Belly Quake")         # the bell first (Dec 23): he has had enough before a second move
    return x if x != "Dinner Bell" or room_left(e.ring) else "Big Fist"


def _crawler(e, s, foes, rng):
    if s.on:
        return "From Below"
    return "Burrow" if any(x.at != "under" for x in others(e)) else "Claw"


def callable_(ring):
    """The enemies that fell and can be called back, in the order they fell: no big one, none that left, none called before."""
    return [f for f in ring.fallen if f.hp <= 0 and not f.big and not f.called]


def _necromancer(e, s, foes, rng):
    s.n = s.n + 1 if callable_(e.ring) else 0
    return "Call Back" if s.n % 2 == 1 else "Grave Bolt"


def _great_eye(e, s, foes, rng):
    if s.on:
        return second(e, "Void Ray", "Great Stare")
    x = second(e, "Void Ray", "Great Stare", "Reaches Out", "Great Stare")
    return x if x != "Reaches Out" or (standing(foes, "way") < 2 and room_left(e.ring)) else "Void Ray"


def _chief(e, s):
    """On his knees he waits; else every third move of his splits the earth, and between them he does as today."""
    if s.n == 1:
        return down(e)[0]["name"]
    s.left += 1
    return "Earthsplitter" if s.left % 3 == 0 and D["EARTHSPLIT"] else None


CHOOSE = {
    "spear": lambda e, s, foes, rng: "Boot" if s.on else "Spear Throw",
    "chant": _witch, "thread": _spider, "among": _stalker,
    "line": lambda e, s, foes, rng: second(e, "Horn Toss", "Stampede"),
    "spores": _spirit, "fed": _hedera,
    "kneel": lambda e, s, foes, rng: _chief(e, s),
    "nerve": lambda e, s, foes, rng: "Club",
    "loot": lambda e, s, foes, rng: "Light Fingers" if s.what is None else "Packs Up" if s.left >= 2 else "Slips Away",
    "fuse": lambda e, s, foes, rng: second(e, "Lit Bomb", "Stone Toss"),
    "stuck": lambda e, s, foes, rng: second(e, "Downstrike", "Pick Swing"),
    "door": lambda e, s, foes, rng: picks(rng, [("Door Shove", 2), ("Door Slam", 1)]),
    "fire": lambda e, s, foes, rng: second(e, "Fire Spray", "Fire Spray", "Cooling Off"),
    "both": lambda e, s, foes, rng: second(e, "Great Mace", "Out of Breath"),
    "pulls": _toad,
    "iron": lambda e, s, foes, rng: "Furnace Spin" if s.n >= 3 else "Iron Fist",
    "feast": _feastmaster,
    "dish": lambda e, s, foes, rng: "Serves",
    "hatches": lambda e, s, foes, rng: "Nip" if s.left > 0 else "Hatches",
    "under": _crawler,
    "inside": lambda e, s, foes, rng: "Club",
    "mist": lambda e, s, foes, rng: second(e, "Cold Hand", "Drift"),
    "stare": lambda e, s, foes, rng: second(e, "Void Ray", "Void Ray", "Great Stare"),
    "calls": _necromancer,
    "way": lambda e, s, foes, rng: "Lash",
    "weakest": lambda e, s, foes, rng: second(e, "Green Blade", "Headsman"),
    "learns": lambda e, s, foes, rng: second(e, "Swipe", "Rift Roar", "Stomp"),
    "stone": lambda e, s, foes, rng: second(e, "Stone Fist", "Mountain Slam"),
    "within": _great_eye,
}
TRICKS = tuple(CHOOSE)


def intent(e, party, foes, rng):
    """The move a creature with a trick shows next, and at whom; None: it chooses as today's do (rules_d20's choose_intent)."""
    if e.trk is None:
        return None
    ring_of(e)
    name = CHOOSE[e.trk](e, e.tk, foes, rng)
    if name is None:
        return None
    if (name == "Burrow" or (MOVES.get(name) or M.SK[name])["omen"]) and winding(e):      # one at a time: till then it does something else
        name = T[e.name]["else"]
    s = MOVES.get(name) or M.SK[name]
    it = [s, aim(e, s, party, rng) if s["kind"] == "attack" and s["target"] == "one" else None]
    if s["omen"] and not s.get("firm"):     # a firm one cannot be broken: it is told, and nothing is counted down
        e.omen_state[id(it)] = dict(pips=s["brace"], brace=s["brace"], wind=s["wind"], broken=False)
    return it


def winding(e):
    """Does another of e's side wind up a told blow now, or wait under the ground? Only one of them does at a time (Dec 22): each told
    blow can be read, and answered, by itself."""
    return any(x is not e and x.hp > 0 and (x.at == "under" or any(it[0]["omen"] and not x.omen_state.get(id(it), {}).get("broken") for it in x.intents))
               for x in e.team)


def seen(party):
    """Whom an enemy may aim at: who stands, but nobody growth has veiled, unseen or away while there is somebody else."""
    live = [p for p in (M.G.seen_only(party) if D["GROWTH"] else party) if p.hp > 0]
    return [p for p in live if p.at != "away"] or live


def weakest(party):
    """Who has the smallest share of health, the lower seat of two."""
    live = seen(party)
    return min(live, key=lambda p: (p.hp / float(p.max_hp), p.slot)) if live else None


def taunter(party):
    return next((p for p in party if p.hp > 0 and p.taunt > 0), None)


def aim(e, s, party, rng, acting=False):
    """At whom a move on one member goes. Taunt pulls every one; else some have an aim of their own, which draws nothing. acting: it
    is aimed as it acts, not as it is shown (rules_d20's spread)."""
    if taunter(party) is not None:
        return taunter(party)
    live, n = seen(party), s["name"]
    if not live:
        return None
    if n == "Silk Thread":              # the one who hits hardest
        return max(live, key=lambda p: (strength(p), -p.slot))
    if n == "Headsman":
        return weakest(party)
    if n == "From Below":
        return e.tk.who if e.tk.who is not None and e.tk.who.hp > 0 else None
    if n == "Void Ray":
        look(e)
        return e.tk.who
    if n in ("Stampede", "Downstrike"):     # a told blow is read as a spell, but these run up or swing: at the front rank
        pool = M.spread(e, M.front(party), acting)
        return pool[rng.pick([p.threat * (2.0 if p.guard else 1.0) for p in pool])]
    return M.pick_target(e, s, party, rng, acting)


def down(e):
    """What the Chieftain shows on his knees (his State's what: the seats that have had a turn since): he rises once nobody of the band
    who stands is left out."""
    return [MOVES["Rises" if all(p.slot in e.tk.what for p in e.opp if p.hp > 0) else "Stays Down"], None]


# ---- a creature's action

def held(e, res):
    """Is this action lost to the creature's own trick? (Its shown move waits.) One that was called back this round has shown none:
    it acts from the next round on."""
    if not e.intents:
        return True
    if e.trk == "stuck" and e.tk.on:
        e.tk.on = False
        res["tr"]["held"] += 1
        e.ring.tell("pulls free", e)
        return True
    return False


def begins(e, s, tgt, k, party, foes, rng, res):
    """What a trick makes of the move in hand: (the move, at whom, the kind rules_d20 goes on with; None: done, or come to nothing)."""
    ring, t, n = ring_of(e), e.tk, s["name"]
    if k == "attack":
        t.read = {}
        if n == "Headsman" or (n == "Stampede" and (tgt is None or tgt.hp <= 0 or not M.in_front(tgt))) or (
                n == "Void Ray" and (tgt is None or tgt.hp <= 0)):
            tgt = aim(e, s, party, rng, True)
        elif n == "From Below":
            e.at, t.on = None, False
            if (tgt is None or tgt.hp <= 0) and taunter(party) is None:
                ring.tell("finds nobody", e)
                return s, None, None
        elif n == "Goblin Toss":
            near = [x for x in others(e) if not x.big]
            near = [x for x in near if M.rank_of(x) == "front"] or near
            if not near:                # nobody left to throw: he looks round, and the turn is gone
                e.buffet = max(e.buffet, 2)
                ring.tell("looks round", e)
                return s, None, None
            t.who = near[0]
            ring.tell("tosses", e, t.who)
        elif n == "Rake" and e.at != "among":       # it was thrown out of there by something else than a hit
            return MOVES["Claw"], None, k
        return s, tgt, k
    if k == "kneel":
        t.on = e.aura = True
        ring.tell("kneels", e)
    elif k == "chants":
        ring.tell("chants", e)
    elif k in ("rest", "drift"):
        ring.tell("rests", e, m=n)
    elif k == "spores":
        t.left = int(nums(e)["turns"])
        ring.tell("spores", e, m=t.what)
    elif k == "sprout":
        if e.stag:                      # a Stagger stops it, and is spent
            e.stag, e.steady = False, K["STEADY_TURNS"]
            ring.tell("sprout lost", e)
        else:
            t.left -= 1
            join(ring, "Root Spirit", e, nums(e)["small"])
    elif k == "rise":
        t.n = 2
        ring.tell("rises", e)
    elif k == "pack":
        t.left = 1
        ring.tell("packs", e)
    elif k == "flee":
        leave(e, ring)
        ring.tell("leaves", e)
    elif k == "bell":
        ring.tell("rings", e)
        join(ring, "Goblin Food Bearer", e)
    elif k == "serve":
        m = next((x for x in foes if x.trk == "feast" and x.hp > 0), None)
        if m is not None:
            x = int(nums(m)["dish"] * m.max_hp + 0.5)
            m.hp = min(m.max_hp, m.hp + x)
            ring.tell("serves", e, m, n=x, k=m.hp)
        leave(e, ring)
        ring.tell("leaves", e)
    elif k == "hatch":
        leave(e, ring)
        ring.tell("hatches", e, join(ring, "Void Crawler", e, by=False))
    elif k == "burrow":
        e.at, t.on = "under", True
        ring.tell("goes under", e)
        t.who = ring.mover if ring.mover is not None and ring.mover.hp > 0 else None
        ring.tell("feels" if t.who is not None else "feels nobody", e, t.who)
    elif k == "reach":
        join(ring, "Void Tentacle", e)
    elif k == "call":
        back = callable_(ring)
        if back and room_left(ring):
            revive(ring, back[-1], nums(e)["back"])
            ring.tell("calls back", e, back[-1], n=back[-1].hp)
        else:
            ring.tell("nobody to call", e)
    else:
        return s, tgt, k                # Dark Mend, Howl and the like: today's
    return s, None, None


def revive(ring, f, share):
    """A fallen enemy stands again where it stood, at a share of its health, with nothing on it."""
    order, slot, made = f.order, f.slot, f.f
    f.reset()
    f.order, f.slot, f.f, f.ring, f.called = order, slot, made, ring, True
    f.hp = max(1, int(share * f.max_hp + 0.5))
    if f.affix == "splitting":
        f.affix = None
    f.tk = fresh(f)
    look(f)


def along(e, s, tgt):
    """The bodies a move on one member reaches: that one, and down a line the one behind. A Mosshorn that runs into a guard stops there."""
    if s["area"] != "line":
        return [tgt]
    if e.trk == "line" and tgt.guard:
        e.tk.on = True
        return [tgt]
    return [tgt] + M.behind(tgt)


def ends(e, s, party, foes):
    """A creature's attack is whole: what its trick does with how it was read (State.read)."""
    if e.trk is None:
        return
    ring, t, n = ring_of(e), e.tk, s["name"]
    p = next((p for p in party if t.read.get(p.slot, MISS) >= HIT and p.hp > 0), None)      # the first it hit, who still stands
    if e.hp <= 0:
        return
    if n == "Spear Throw":
        t.on = True
        step(e, "front")
        ring.tell("arms", e)
    elif n == "Boot":
        t.on = False
        step(e, "back")
        ring.tell("armed", e)
    elif n == "Silk Thread" and p is not None:
        if tied(p) not in (None, e):    # another Spider's thread gives way
            cut(p.tied, ring)
        t.who, p.tied = p, e
        ring.tell("ties", e, p)
    elif n == "Long Leap" and p is not None and not M.in_front(p):
        e.at = "among"
        ring.tell("lands among", e)
    elif n == "Stampede" and t.on:
        t.on = False
        e.skip = max(e.skip, 1)
        ring.tell("crashes", e, next((p for p in party if p.slot in t.read), None))
    elif n == "Light Fingers" and p is not None:
        if ring.state.get("potions", 0) > 0:
            ring.state["potions"] -= 1
            t.what, t.n = "potion", 1
        elif p.mana >= 1:
            t.what, t.n, p.mana = "mana", int(p.mana), 0
        else:
            return
        t.left, t.who = 2, p
        ring.tell("steals", e, p, m="a potion" if t.what == "potion" else "%d mana" % t.n)
    elif n == "Downstrike" and p is None and not any(v >= HIT for v in t.read.values()):
        t.on = True
        ring.tell("sticks", e)
    elif n == "Great Mace":
        for x in list(foes):
            if x is not e and x.hp > 0 and M.rank_of(x) == M.rank_of(e):
                own_harm(ring, x, nums(e)["own"])
    elif n == "Long Tongue" and p is not None and not M.in_front(p):
        p.at, p.pulled, t.who = "front", True, p
        ring.tell("pulled", e, p)
        for x in others(e):             # every blade still to come goes for him
            for it in x.intents[:1]:
                if it[0]["kind"] == "attack" and it[0]["target"] == "one" and it[1] not in (None, p) and M.reach(x, it[0]) == "melee":
                    it[1] = p
                    ring.tell("turns to", x, p)
    elif n == "Goblin Toss" and t.who is not None:
        x, t.who = t.who, None
        if x.hp > 0:
            own_harm(ring, x, nums(e)["tossed"])
            if x.hp > 0 and x.steady == 0:
                x.stag = True
    elif n == "Cold Hand":
        t.on = True
        ring.tell("solid", e)
    elif n == "Mountain Slam":
        t.on = True
        ring.tell("bends", e)


def acted(e, s):
    """A creature's action is over, whatever became of it."""
    if e.hp <= 0 or e.trk not in ("iron", "hatches"):
        return
    t = e.tk
    if e.trk == "hatches":
        t.left = max(0, t.left - 1)
    elif s["name"] == "Furnace Spin":
        if t.n > 0:                     # broken or not, it is cold again (ice may have been before)
            t.n = 0
            e.ring.tell("cools", e)
    elif t.n < 3:
        t.n += 1
        e.ring.tell("heats", e, n=t.n)


# ---- where bodies stand

def stands(u):
    """Can this body be reached at all? Not under the ground, while another of its side can."""
    return u.at != "under" or not any(x.hp > 0 and x.at != "under" for x in u.team)


def tied(u):
    """The Spider whose thread holds this member, if it still does."""
    if u.tied is not None and (u.tied.hp <= 0 or u.tied.tk.who is not u):
        u.tied = None
    return u.tied


def in_the_way(team):
    return [x for x in team if x.hp > 0 and x.trk == "way" and M.rank_of(x) == "front"]


def reached(u, s, pool, melee):
    """Whom a member's move on one may be aimed at, from rules_d20's own pool: a tied member the Spider alone; blades the Tentacle in
    the way, else also whoever stands among the band; nobody under the ground; nobody in a back rank behind a door."""
    if u.side != 0 or not pool:
        return pool
    if tied(u) is not None:
        return [u.tied]
    if melee:
        way = in_the_way(pool)
        return way or pool + [x for x in pool[0].team if x.hp > 0 and x.at == "among" and x not in pool]
    pool = [x for x in pool if stands(x)]
    if not s["leap"] and any(x.trk == "door" and x.tk.left > 0 and M.rank_of(x) == "front" for x in pool):
        pool = [x for x in pool if M.in_front(x) or x.at == "among"]
    return pool


def covered(u, s, sets, melee):
    """The sets of bodies a member's move on several may cover: a tied one's the Spider alone, blades' the Tentacle alone; nobody
    under the ground."""
    if u.side != 0:
        return sets
    if tied(u) is not None:
        return [[u.tied]]
    if melee and in_the_way(u.opp):
        return [in_the_way(u.opp)]
    out = [[x for x in g if stands(x)] for g in sets]
    return [g for g in out if g] or sets


def past(u, pool):
    """Of the bodies a member's blade goes on to by itself (a splash, a swing through), whom it reaches: the Tentacle in the way stops
    it. A thread binds whom a hero aims at, not what his blow does then."""
    way = in_the_way(u.opp) if u.side == 0 else []
    return [x for x in pool if x in way] if way else pool


# ---- the die

def crowded(u):
    """Is an enemy loose in the back rank this member stands in?"""
    return any(x.at == "among" and x.hp > 0 for x in u.opp)


def stared(u, p):
    """Does an Eye on u's side stare at this member?"""
    return any(x.trk in ("stare", "within") and x.hp > 0 and x.tk.who is p for x in u.team)


def terms(att, tgt, s, r, mode):
    """The reasons for two dice a trick adds (rules_d20's rolled)."""
    if att.side == 0:
        if r in ("arrow", "spell") and not s["omen"] and not M.in_front(att) and crowded(att):
            mode -= 1
        if tgt.trk == "stuck" and tgt.tk.on:
            mode += 1
    elif tgt.side == 0:
        if stared(att, tgt):
            mode += 1
        if s.get("close") and M.in_front(att):      # rules_d20 took one off for a spell from the front rank
            mode += 1
    return mode


def kind_of(att, s):
    """What a hide learns of a blow: its element, or else whether it was a blade, an arrow or a spell."""
    r = M.reach(att, s)
    return M.elem(att, s) or ("blade" if r in ("melee", "thrown") else r)


def grazed(att, tgt, s):
    """Can this blow only graze it: a blade or an arrow into mist, or a kind its hide knows?"""
    if tgt.trk == "mist":
        return not tgt.tk.on and M.reach(att, s) != "spell"
    return tgt.trk == "learns" and tgt.tk.what is not None and tgt.tk.what == kind_of(att, s)


def reading(att, tgt, s, deg):
    """A roll as the creature's trick has it read."""
    if att.side != 0 or tgt.trk is None:
        return deg
    if tgt.trk == "kneel" and tgt.tk.n == 1 and deg == HIT:
        return CRIT
    if deg > GRAZE and grazed(att, tgt, s):
        return GRAZE
    return deg


def odds(att, tgt, s, c):
    """The same for the odds of a roll (rules_d20's chances: crit, hit, graze, miss, rider, high hit, high graze, a natural 20)."""
    if att.side != 0 or tgt.trk is None:
        return c
    if tgt.trk == "kneel" and tgt.tk.n == 1:
        return (c[0] + c[1], 0.0, c[2], c[3], c[4], c[5], c[6], c[7])
    if grazed(att, tgt, s):
        return (0.0, 0.0, c[0] + c[1] + c[2], c[3], 0.0, 0.0, c[5] + c[6], 0.0)
    return c


def factor(att, tgt):
    """What a trick does to a blow's damage (rules_d20's damage); and what being the last of the band does."""
    p = att if att.side == 0 else tgt
    x = D["LAST"] if D["LAST"] != 1 and p.side == 0 and p.ring is not None and p.ring.last is p else 1.0
    if att.side != 0 or tgt.trk is None:
        return x
    if tgt.trk == "door" and tgt.tk.left > 0:
        return x * nums(tgt)["cut"]
    if tgt.trk == "iron":
        return x * nums(tgt)["heat"][tgt.tk.n]
    if tgt.trk == "stone" and not tgt.tk.on:
        return x * nums(tgt)["cut"]
    return x


# ---- a blow has been read on a body

def landed(att, tgt, s, deg, main=True):
    """One reading of a roll on one body, final (after a sidestep, a guard, a haven), its damage done. main: no splash."""
    if att.side == 1:
        att.tk.read[tgt.slot] = deg
        if s["name"] == "Fire Spray" and deg >= HIT and tgt.hp > 0:
            tgt.lit = True
        return
    if not main or deg == MISS or tgt.side != 1:
        return
    ring = ring_of(att)
    e = M.elem(att, s)
    if e in ("fire", "storm"):          # whatever it lands on, it blows the spores off the band's ground
        for x in tgt.team:
            if x.trk == "spores" and x.tk.left > 0:
                x.tk.left = 0
                ring.tell("cleared", x)
    t, k = tgt.tk, tgt.trk
    if k is None:
        return
    if k == "chant" and t.on and deg >= HIT:
        t.on = tgt.aura = False
        if tgt.hp > 0:
            tgt.intents = [[MOVES["Gets Up"], None]]
            ring.tell("hushed", tgt)
    elif k == "thread" and t.who is not None and (deg >= HIT or e == "fire"):
        cut(tgt, ring)
    elif k == "among" and tgt.at == "among" and deg >= HIT and tgt.hp > 0:
        tgt.at = None
        tgt.intents = [[MOVES["Claw"], None]]
        ring.tell("driven out", tgt)
    elif k == "door" and t.left > 0 and deg >= HIT:
        t.left = max(0, t.left - (2 if deg == CRIT or s["blunt"] or e == "earth" else 1))
        if t.left > 0:
            ring.tell("door", tgt, n=t.left)
        else:
            tgt.skip = max(tgt.skip, 1)
            ring.tell("door breaks", tgt)
    elif k == "iron" and deg >= HIT and tgt.hp > 0:
        if e == "fire" and t.n < 3:
            t.n += 1
            ring.tell("heats", tgt, n=t.n)
        elif e == "ice" and t.n >= 2:
            t.n = 0
            tgt.buffet, tgt.buffet_by = max(tgt.buffet, 2), att.slot
            st = next((x for x in tgt.omen_state.values() if not x["broken"]), None)
            if st is not None:
                st["broken"] = True
            else:
                tgt.skip = max(tgt.skip, 1)
            ring.tell("cracks", tgt)
    elif k == "inside" and tgt.hp <= 0:
        t.on = deg == CRIT or e == "light"
    elif k in ("stare", "within") and t.who is not att and tgt.hp > 0:
        t.who = att
        for it in tgt.intents:
            if it[0]["name"] == "Void Ray":
                it[1] = att
        ring.tell("stares", tgt, att)
    elif k == "learns" and t.what != kind_of(att, s):
        t.what = kind_of(att, s)
        ring.tell("learns", tgt, m=t.what)
    elif k == "stone" and t.on and deg >= HIT and t.left > 0:
        t.left = max(0, t.left - (2 if deg == CRIT else 1))
        t.who = att
        ring.tell("notch", tgt, n=t.left)


def cut(e, ring):
    p, e.tk.who = e.tk.who, None
    if p.tied is e:
        p.tied = None
    ring.tell("cut", e)


# ---- between actions

def moved(u, kind):
    """A member's action is whole. The ground carries every step but a guard's: whoever is under it feels the last one. (kind: guard,
    or anything else.)"""
    ring = ring_of(u)
    if kind == "guard":
        if ring.mover is u:
            ring.mover = None
    else:
        ring.mover = u
    for e in ring.foes:
        if e.trk == "kneel" and e.tk.n == 1:        # one more of the band has had a turn while he kneels
            e.tk.what.add(u.slot)
        if e.hp > 0 and e.at == "under" and (e.tk.who is u) == (kind == "guard"):
            e.tk.who = None if kind == "guard" else u
            for it in e.intents:
                if it[0]["name"] == "From Below":
                    it[1] = e.tk.who
            ring.tell("feels" if e.tk.who is not None else "feels nobody", e, e.tk.who)


def settle(foes, party):
    """After every action, before the falls are told: a creature brought low changes, a dropped bomb goes off, a mark moves on."""
    ring = foes[0].ring if foes else None
    if ring is None:
        return
    for e in list(foes):
        t = e.tk
        if e.trk is None or e.gone or (e.hp <= 0 and e.trk != "fuse" and not (e.trk == "stone" and t.left <= 0)):
            continue        # felled: but a lit bomb is dropped all the same, and a blade that is out sets it free
        if e.trk == "kneel" and t.n == 0 and e.enrage > 0 and e.hp <= e.enrage * e.max_hp:
            t.n, t.what = 1, set()
            e.intents, e.omen_state = [down(e)], {}
            ring.tell("falls to his knees", e)
        elif e.trk == "kneel" and t.n == 1:
            e.intents = [down(e)] if e.intents else []
        elif e.trk == "feast" and not t.on and e.hp <= (e.enrage or 0.5) * e.max_hp:
            t.on, t.n = True, 0
            ring.tell("enough", e)
        elif e.trk == "fuse":
            lit = next((it for it in e.intents if it[0]["name"] == "Lit Bomb"), None)
            broken = lit is not None and (e.hp <= 0 or e.omen_state.get(id(lit), {}).get("broken", False))
            if broken and not t.on:
                by = party[e.buffet_by] if e.buffet_by is not None and e.buffet_by < len(party) else None
                ring.tell("drops it", e)
                for x in list(foes):
                    if x.hp > 0 and M.rank_of(x) == M.rank_of(e):
                        own_harm(ring, x, nums(e)["own"], by)
            t.on = broken
        elif e.trk == "stone" and t.left <= 0:
            leave(e, ring)
            ring.giant = t.who
            ring.tell("freed", e, t.who)
            out_of_the_wound(e, ring)
        elif e.trk == "weakest":
            for it in e.intents:
                if it[0]["name"] == "Headsman" and it[1] is not (taunter(party) or weakest(party)):
                    it[1] = taunter(party) or weakest(party)
                    if it[1] is not None:
                        ring.tell("hangs over", e, it[1])
        elif e.trk in ("stare", "within"):
            look(e)
            if e.trk == "within" and not t.on and e.hp <= e.enrage * e.max_hp:      # from here on nothing stands before it: whoever
                t.on = True                                                         # is left with a sword alone can end it (Dec 23)
                for x in list(foes):
                    if x.trk == "way" and x.hp > 0:
                        lose(ring, x, x.hp, None, "own hurt")
        elif e.trk == "thread" and t.who is not None and t.who.hp <= 0:
            cut(e, ring)
    if D["LAST"] != 1:                  # who is left alone hits harder and is hit harder: from the next action on, never within the blow that felled the other
        up = [p for p in party if p.hp > 0]
        one = up[0] if len(up) == 1 and len(party) > 1 and any(e.hp > 0 for e in foes) else None
        if one is not ring.last:
            ring.last = one
            if one is not None:
                ring.tell("last", one)


def out_of_the_wound(e, ring):
    """The second half of the last fight: what sat in the giant's chest climbs out, with two Tentacles in the way."""
    eye = join(ring, "Great Void Eye", e, big=D["BOSS"])
    for _ in range(2):
        join(ring, "Void Tentacle", eye or e)


def fell(f, foes, party):
    """One enemy has fallen (rules_d20's the_fallen, once for each): what its fall does."""
    ring, t = ring_of(f), f.tk
    ring.fallen.append(f)
    if f.trk == "thread" and t.who is not None:
        cut(f, ring)
    elif f.trk == "spores" and t.left > 0:
        t.left = 0
        ring.tell("settled", f)
    elif f.trk == "pulls" and t.who is not None and t.who.pulled:
        let_go(t.who, ring)
    elif f.trk == "loot" and t.what is not None:
        n = t.n
        if t.what == "potion":
            had = ring.state.get("potions", 0)
            n = min(K["POTIONS_MAX"], had + 1 + int(nums(f)["bonus"])) - had
            ring.state["potions"] = had + n
        elif t.who.hp > 0:
            t.who.mana = min(t.who.max_mana, t.who.mana + n)
        ring.tell("loot back", f, m=many(n, "potion") if t.what == "potion" else "%d mana" % n)
    elif f.trk == "dish":
        m = next((x for x in foes if x.trk == "feast"), None)
        share = nums(m)["share"] if m is not None else 0.0
        for p in party:
            if p.hp > 0:
                p.hp = min(M.top(p), p.hp + int(share * p.max_hp + 0.5))
        ring.tell("the band eats", f)
    elif f.trk == "inside" and not t.on:
        join(ring, "Void Larva", f)
    elif f.trk == "stone":
        ring.tell("rubble", f)
        out_of_the_wound(f, ring)
    for x in foes:
        if x.trk == "nerve" and x.hp > 0 and not x.tk.on:
            x.tk.on = True
            x.cower = max(x.cower, 1)
            ring.tell("scared", x)


def let_go(p, ring):
    p.at, p.pulled = None if p.at == "front" else p.at, False       # one who ran out of reach meanwhile stays out
    ring.tell("steps back", p)


# ---- turns

def in_spores(p):
    return any(e.trk == "spores" and e.tk.left > 0 and e.hp > 0 and (e.tk.what == "front") == M.in_front(p) for e in p.opp)


def turn_starts(u):
    """Before a unit's upkeep. A member in spores gets no mana this turn. A creature's: spores settle, its spirits feed Hedera, the
    giant straightens up, the Spectre is mist again."""
    if u.side == 0:
        flows_again(u)
        if in_spores(u):
            u.flow_was, u.flow = u.flow, 0.0
        return
    if u.trk is None:
        return
    t = u.tk
    if u.trk == "spores" and t.left > 0:
        t.left -= 1
        if t.left == 0:
            u.ring.tell("settled", u)
    elif u.trk == "fed" and u.burn_t == 0:
        n = int(nums(u)["feed"] * u.max_hp + 0.5)
        for x in u.team:
            if x.hp > 0 and x.trk == "spores" and u.hp < u.max_hp and x.tk.fed < nums(u)["times"]:
                u.hp = min(u.max_hp, u.hp + n)
                x.tk.fed += 1
                u.ring.tell("fed", u, x, n=n, k=u.hp)
                if x.tk.fed >= nums(u)["times"]:
                    u.ring.tell("dry", x)
    elif u.trk == "stone" and t.on:
        t.on = False
        u.ring.tell("straightens", u)
    elif u.trk == "mist" and t.on:
        t.on = False
        u.ring.tell("fades", u)


def flows_again(u):
    if u.flow_was is not None:
        u.flow, u.flow_was = u.flow_was, None


def turn_ends(u):
    """A member's turn is over: mana flows again; one the Toad pulled steps back; the Burner's fire on him goes out if he guarded, and
    else jumps to one beside him who does not burn."""
    flows_again(u)
    if u.hp <= 0:
        return
    if u.pulled:
        for e in u.opp:
            if e.trk == "pulls" and e.tk.who is u:
                e.tk.who = None
        let_go(u, ring_of(u))
    if u.lit and u.burn_t <= 0:
        u.lit = False
    elif u.lit and u.guard:
        u.lit, u.burn_t = False, 0
        u.ring.tell("out", u)
    elif u.lit:
        i = u.team.index(u)
        near = [p for j, p in enumerate(u.team) if abs(j - i) == 1 and p.hp > 0 and p.burn_t <= 0]
        near = [p for p in near if M.in_front(p) == M.in_front(u)] or near
        if near:
            p = near[0]
            p.burn_t, p.burn_d, p.burn_by, p.lit = 2, u.burn_d, u.burn_by, True
            u.ring.tell("jumps", u, p)


def round_starts(ring):
    """The giant that stands with the band tears at whoever stands in their front rank."""
    if ring.giant is not None:
        for e in M.front(ring.foes):
            if e.hp > 0:
                lose(ring, e, max(1, int(T["Void Guardian"]["n"]["help"] * e.max_hp + 0.5)), ring.giant, "helps")


# ---- the simulated player

def strength(u):
    return max(u.power, u.magic)


def more(u, f, s, c):
    """What hitting this body does beside its damage, in points of damage (rules_d20's attack_value adds it). c: the odds."""
    hit = c[0] + c[1]
    lands = hit + c[2]
    kill = hit if f.hp + f.shield <= M.damage(u, f, s) else 0.0
    v = 0.0
    e = M.elem(u, s)
    if e in ("fire", "storm"):
        for x in f.team:
            if x.trk == "spores" and x.tk.left > 0 and x.hp > 0:
                v += lands * 1.2 * x.tk.left * sum(p.flow_was or p.flow for p in u.team if p.hp > 0 and M.in_front(p) == (x.tk.what == "front"))
    t, k = f.tk, f.trk
    if k is None:
        return v
    if k == "thread" and t.who is not None:
        v += (lands if e == "fire" else hit) * 0.3 * strength(t.who)
    elif k == "among" and f.at == "among":
        v += hit * 0.3 * sum(strength(p) for p in u.team if p.hp > 0 and not M.in_front(p))
    elif k == "loot" and t.what is not None:
        v += kill * 0.5 * max(p.max_hp for p in u.team if p.hp > 0)
    elif k == "dish":
        m = next((x for x in f.team if x.trk == "feast" and x.hp > 0), None)
        if m is not None:
            v += kill * (nums(m)["dish"] * m.max_hp + 0.3 * nums(m)["share"] * sum(p.max_hp for p in u.team if p.hp > 0))
    elif k == "hatches":
        v += kill * 0.8 * strength(f)
    elif k == "door" and t.left > 0:
        heavy = s["blunt"] or e == "earth"
        v += hit * (0.35 if heavy else 0.2) * strength(u) * (1.0 if any(x.hp > 0 and M.rank_of(x) == "back" for x in f.team) else 0.4)
    elif k == "iron" and e == "ice" and t.n >= 2:
        v += hit * M.shown(f, u.team, True)
    elif k == "spores":
        h = next((x for x in f.team if x.trk == "fed" and x.hp > 0), None)
        if h is not None:
            v += kill * (nums(h)["times"] - t.fed) * nums(h)["feed"] * h.max_hp
    elif k == "fed" and s["kw"] == "burn":
        v += lands * 0.5 * nums(f)["feed"] * f.max_hp * sum(x.hp > 0 and x.trk == "spores" and x.tk.fed < nums(f)["times"] for x in f.team)
    elif k == "stone":
        if t.on:
            v += hit * 0.8 * strength(u)
        elif f.hp < 0.35 * f.max_hp and others(f):      # it knows to hold back
            v -= lands * 0.6 * strength(u)
    return v


def guarding(me, foes, inc, grd):
    """What a guard of me's is worth beside the blows it halves, taken off what it would still take: a charge that crashes into it,
    fire that goes out."""
    for e in foes:
        if e.hp > 0 and e.trk == "line" and e.intents and e.intents[0][0]["name"] == "Stampede" and e.intents[0][1] is me and M.omen_of(e) is not None:
            grd -= sum(inc[id(p)] for p in M.behind(me)) * 0.5 + 0.8 * strength(e)
    if me.lit and me.burn_t > 0:
        grd -= me.burn_t * me.burn_d * 1.5
    return grd


# ---- what a player reads

HEALTH = ("feed", "dish")           # numbers of n that a text gives as health


def says(u, what="text"):
    """The sentences for this creature as it stands: what its trick does and what to do about it ("text"; a boss's second half has its
    own), or the small print for the second look ("more"). None: there is none."""
    x = T.get(u.name, {})
    if what == "text" and "then" in x and ((u.trk == "kneel" and u.tk.n == 2) or (u.trk == "feast" and u.tk.on)):
        what = "then"
    elif what == "text" and "spread" in x and D["AIM_SPREAD"]:
        what = "spread"
    if what not in x:
        return None
    of, n = u, dict(x.get("n", {}))
    if u.trk == "dish":                 # the dinner is the Feastmaster's: the one it brings it to, or outside a fight one of its stage
        of = next((f for f in u.team or () if f.trk == "feast"), None) or M.foe("Feastmaster", *u.made, D["BOSS"])
        n["dish"] = T["Feastmaster"]["n"]["dish"]
    return x[what].format(**{k: int(v * of.max_hp + 0.5) if k in HEALTH else "%d" % v if v == int(v) else v
                             for k, v in n.items() if not isinstance(v, list)})



def many(n, what):
    return "%d %s%s" % (n, what, "" if n == 1 else "s")


def word(e):
    """The trick's word on its creature's plate now, or None: 22 letters at the most. (A told blow's own words are rules_d20's.)"""
    t, k = e.tk, e.trk
    if k is None or e.hp <= 0:
        return None
    at = t.who.name if t.who is not None else None
    if k == "spear":
        return "Unarmed" if t.on else None
    if k == "chant":
        return "Chants" if t.on else None
    if k == "thread":
        return "Holds: " + at if at else None
    if k == "among":
        return "In your back row" if e.at == "among" else None
    if k == "line":
        return "Paws the ground" if e.intents and e.intents[0][0]["name"] == "Stampede" else None
    if k == "spores":
        return "Spores: " + many(t.left, "turn") if t.left > 0 else None
    if k == "kneel":
        return "On his knees" if t.n == 1 else None
    if k == "nerve":
        return "Scared" if e.cower > 0 else None
    if k == "loot":
        return None if t.what is None else "Gone in " + many(t.left, "turn") if t.left > 1 else "Gone next turn"
    if k == "stuck":
        return "Pick stuck" if t.on else None
    if k == "door":
        return "Door: " + many(t.left, "hit") if t.left > 0 else None
    if k == "pulls":
        return "Pulled: " + at if at else None
    if k == "iron":
        return "Heat %d of 3" % t.n
    if k == "feast":
        return "Throws goblins" if t.on else None
    if k == "dish":
        return "Brings dinner"
    if k == "hatches":
        return "Hatches in " + many(t.left, "turn") if t.left > 0 else "Hatches now"
    if k == "under":
        return ("Under: " + at if at else "Under the ground") if t.on else None
    if k == "inside":
        return "Carries a Larva"
    if k == "mist":
        return "Solid" if t.on else "Mist"
    if k in ("stare", "within"):
        return "Stares: " + at if at else None
    if k == "way":
        return "In the way"
    if k == "learns":
        return "Knows: " + t.what if t.what is not None else None
    if k == "stone":
        return "Sword: %s left" % many(t.left, "hit") if t.on else "Stone"
    return None
