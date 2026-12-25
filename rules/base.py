#!/usr/bin/env python3
"""The base of operations on the road (Claude's call of Dec 25, 2026, on Angel's word of that day, 11:52 Central: "maybe building
a base of operations and their we could have everything"; docs/design/base.md). The reference model's fourth file: road_d20.py plays
a journey, this file holds what it sets off with from home and what it brings back. Its content (places, prices, meals, burdens) is
content/base.json. The Java twin is dev.fragment.rpg.rules.Pack; the book of what stands at home is Java's alone
(dev.fragment.rpg.home), since no journey reads it.

A journey is given a pack, or none. With none, and with one in which nothing is chosen and nothing opened, it plays line for line as
it did before there was a base (tools/check_base_d20.py holds that). With RD.HOME (the lead's call of Dec 25, 12:40) the gate a land's
boss leaves behind leads home and not into the next land: the journey stands at the step HOME, everybody whole and rested as after a
feast, until the band walks out again, with the same pack filled anew or with another. A pack is a dict:

  open      what the places have opened: opened(levels) makes it. Its switches:
    level     the band reaches this level at the journey's first gate, what the first night would bring with it
    offer     so many cards on the table at a level-up
    food      so much more food than FOOD_START there is whenever the band sets out
    bottles   so many bottles taken along; belt: so many the belt holds; refill: so many filled again at every camp
    meals     1: the first three meals, 2: all six; eats: so many of them eaten before setting out
    first     each hero's first spell may be another of its class's; form: so many spells start evolved
    weapons, relics, chest      the treasure's (rules/things.py): how many heroes start with a weapon, the band with a relic; things in a chest
    shown     every fork shows all that stands behind its ways
    turn      one fight of each land is the kind of stop the pack names
    watch     the road gains no die at night, and nobody has to watch for it
    dummy, spar, book, boats, sent      the base's own: no journey reads them
  first     {seat: spell}: this spell is learned at level 1, and what it takes the place of when it would have come (a journey's start alone)
  form      (seat, spell, form) (a journey's start alone)
  meals     ids. A meal lasts until the band is home again
  turn      a kind of stop: trader, shrine, place, elite
  bottles   ids, one for each. Without THINGS each is a potion. The belt is filled up to them whenever the band sets out
  weapons   {seat: id}, relics: ids (THINGS): put on as the band sets out; at home the relics of the last pack are laid down for the new one's
  lands     so many lands were walked, won or lost, when the pack was made: the chests' stock (things.stock), which grows with every land that falls
            on the way; without it everything is in them
  burdens   ids. Each pays "pays" more of a land's stuff from every chest

What it brings back ("stuff"): from the chest of a won fight, by its kind, a piece more for each of its stars (THINGS), and from the last
things of a place (finds). Nothing of it is lost by a lost fight, and no die is drawn for it: it is told at the end, not step by step.

Draws: none of its own, but for a burden: with "elites" each pack without an elite gets one as it is made (rules_d20's affix: a unit
for which, a pick for whom), after what waited for it and before the road's dice; "late" brings two more with no draw.
"""
import json
import os

M = R = G = None                    # rules_d20, road_d20 and growth, bound by road_d20 (bind)
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "base.json")
DATA, PLACES, MEALS, BURDENS = {}, {}, {}, {}
PLACE_IDS = ("yard", "forge", "library", "kitchen", "still", "hall", "ship", "light")       # Java's Base.PLACES
SWITCHES = ("level", "offer", "food", "bottles", "belt", "refill", "meals", "eats", "first", "form", "weapons", "relics", "chest", "shown", "turn", "watch",
            "dummy", "spar", "book", "boats", "sent")
TOP, TEXT = 3, 60                   # a place's levels; the letters of a text a player reads
CHEST = 3                           # the things a chest holds (rules/things.py)
FIRST_LAND_CAMP = 2                 # the day whose camp a cold night takes


def bind(m, r):
    """road_d20 calls this at the end of its import."""
    global M, R, G
    M, R, G = m, r, m.G
    with open(FILE, encoding="utf-8") as fh:
        load(json.load(fh))


def load(data):
    err = errors(data)
    if err:
        raise ValueError("rules/content/base.json is not what the model can play: " + "; ".join(err[:40]))
    DATA.clear()
    DATA.update(data)
    for table, rows in ((PLACES, data["places"]), (MEALS, data["meals"]), (BURDENS, data["burdens"])):
        table.clear()
        table.update((x["id"], x) for x in rows)


def errors(data):
    """Everything in the file the model or the base does not know: a place, a switch, a kind of stuff, a text too long for a phone."""
    err, stuff = [], [s["id"] for s in data["stuff"]]

    def text(at, s):
        if not s or len(s) > TEXT:
            err.append("%s: a text of %d letters, 1 to %d" % (at, len(s or ""), TEXT))
    if [s["land"] for s in data["stuff"]] != [1, 2, 3]:
        err.append("stuff: one kind a land")
    if tuple(p["id"] for p in data["places"]) != PLACE_IDS:
        err.append("places: %s" % [p["id"] for p in data["places"]])
    seen = set()
    for p in data["places"]:
        if len(p["levels"]) != TOP or set(p) - {"id", "name", "keeper", "stands", "moors", "levels"}:
            err.append("%s: %d levels, or a field" % (p["id"], len(p["levels"])))
        for i, lv in enumerate(p["levels"]):
            at = "%s %d" % (p["id"], i + 1)
            text(at, lv["text"])
            if set(lv["price"]) - set(stuff) or any(not isinstance(v, int) or v <= 0 for v in lv["price"].values()):
                err.append("%s: price %r" % (at, lv["price"]))
            if bool(lv["price"]) == (i + 1 <= p.get("stands", 0)):
                err.append("%s: what stands from the start costs nothing, everything else something" % at)
            err.extend("%s: switch %r" % (at, k) for k in lv["opens"] if k not in SWITCHES)
            seen |= set(lv["opens"])
    err.extend("no place opens %r" % k for k in SWITCHES if k not in seen)
    if set(data["brings"]) != set(R.PACKS) | {"place"}:
        err.append("brings: %r" % sorted(data["brings"]))
    if {k: len(v) for k, v in data["finds"].items()} != {p["id"]: len(p["things"]) for p in R.BOOK["places"]}:
        err.append("finds: one number for each thing of each of the road's places")
    turns = data["turns"]
    if not (0 <= turns["stop"] < len(R.LAND)) or R.LAND[turns["stop"]]["stop"] != "fight":
        err.append("turns: stop %r is no fight" % turns["stop"])
    err.extend("turns: %r" % k["id"] for k in turns["kinds"] if k["id"] not in ("trader", "shrine", "place", "elite"))
    for x in data["meals"]:
        at = "meal %s" % x["id"]
        text(at, x["text"])
        if set(x) - {"id", "name", "of", "text", "n", "start", "mods", "rows", "works"} or x["of"] not in (1, 2):
            err.append("%s: fields" % at)
        if x.get("start") not in (None, "shield", "mana") or sum(k in x for k in ("start", "mods", "rows", "works")) != 1:
            err.append("%s: one thing it does" % at)
        if "n" in x and (len(x["n"]) != 3 or any(not isinstance(v, int) or v <= 0 for v in x["n"])):
            err.append("%s: n is a number a land" % at)
        for m in x.get("mods", ()):
            if m["key"] not in M.STAT_KEYS or not (m.get("add") == "n" and "n" in x or isinstance(m.get("add"), int)):
                err.append("%s: mod %r" % (at, m))
        for r in x.get("rows", ()):
            if r["when"] not in G.WHENS or any(d["verb"] not in G.VERBS for d in r["do"]) or set(r.get("if", {})) - set(G.IFS):
                err.append("%s: row %r" % (at, r))
    if [x["of"] for x in data["meals"]] != [1, 1, 1, 2, 2, 2]:
        err.append("meals: three of the kitchen's first level, three of its second")
    for x in data["burdens"]:
        text("burden %s" % x["id"], x["text"])
        if x["id"] not in KNOWN or set(x) - {"id", "name", "text", "pays"} - set(KNOWN.get(x["id"], ())) or not x["pays"] > 0:
            err.append("burden %s: not one the model plays, or a field" % x["id"])
    # what no journey reads: Amos's board, the hall's gifts, what the ship brings (dev.fragment.rpg.home)
    if len(data["deeds"]) != 36 or len({x["id"] for x in data["deeds"]}) != 36:
        err.append("deeds: six rows of six")
    for x in data["deeds"]:
        text("deed %s" % x["id"], x["text"])
        if set(x) != {"id", "text", "what", "n", "in", "pays"} or x["in"] not in ("fight", "won", "all", "most") or set(x["pays"]) - set(stuff) or not x["n"] > 0:
            err.append("deed %s: fields" % x["id"])
    if len({g["name"] for g in data["gifts"]}) != len(data["gifts"]) or any(g["kind"] not in ("cloak", "hat", "dye", "drink", "tune", "picture") for g in data["gifts"]):
        err.append("gifts: a kind, or a name twice")
    if [b["id"] for b in data["boats"]] != stuff or any(b["n"] <= 0 for b in data["boats"]):
        err.append("boats: one line for each kind of stuff")
    return err


# what each burden does is written where it happens (Carried); beside its words only "late" has numbers
KNOWN = dict(haste=(), elites=(), night=(), chests=(), bosses=(), dice=(), falls=(), late=("round", "come"))


def opened(levels):
    """What places at these levels ({id: 0 to 3}) have opened: a level's switches, the higher over the lower."""
    out = {}
    for pid in PLACE_IDS:
        for lv in PLACES[pid]["levels"][:levels.get(pid, PLACES[pid].get("stands", 0))]:
            out.update(lv["opens"])
    return out


def pack_errors(pack, party):
    """Why this band cannot set off with this pack: what is not opened, not known, or no spell of the hero's."""
    err, o = [], pack.get("open", {})
    err += ["open %r" % k for k in o if k not in SWITCHES] + ["pack %r" % k for k in pack if k not in FIELDS]
    heroes = {s: p for s, p in enumerate(party) if p.hero}
    first = {int(s): n for s, n in (pack.get("first") or {}).items()}
    if first and not o.get("first"):
        err.append("no library: nobody chooses a first spell")
    err += ["first %s %r" % (s, n) for s, n in first.items() if s not in heroes or n not in G.spells_of(heroes[s].name)[:-1]]
    if pack.get("form"):
        seat, spell, fid = pack["form"]
        if not o.get("form"):
            err.append("no spell starts evolved yet")
        if seat not in heroes or fid not in G.FORMS or G.FORMS[fid]["base"] != spell or spell not in starts_with(heroes[seat], first.get(seat)):
            err.append("form %r" % (pack["form"],))
    eaten = list(pack.get("meals") or ())
    err += ["meal %r" % x for x in eaten if x not in MEALS or MEALS[x]["of"] > o.get("meals", 0)]
    if len(eaten) > o.get("eats", 0) or len(set(eaten)) < len(eaten):
        err.append("%d meals" % len(eaten))
    if pack.get("turn") and (not o.get("turn") or pack["turn"] not in [k["id"] for k in DATA["turns"]["kinds"]]):
        err.append("turn %r" % pack["turn"])
    if len(pack.get("bottles") or ()) > o.get("bottles", 0):
        err.append("%d bottles" % len(pack["bottles"]))
    arms, relics = {int(s): w for s, w in (pack.get("weapons") or {}).items()}, list(pack.get("relics") or ())
    if len(arms) > o.get("weapons", 0) or len(relics) > o.get("relics", 0) or (arms or relics) and not M.D["THINGS"]:
        err.append("%d weapons, %d relics" % (len(arms), len(relics)))
    err += ["weapon %s %r" % (s, w) for s, w in arms.items() if s not in heroes or M.T.ITEMS.get(w, {}).get("cls") != heroes[s].name]
    err += ["thing %r" % x for kind in ("relic", "bottle") for x in pack.get(kind + "s") or () if M.D["THINGS"] and M.T.ITEMS.get(x, {}).get("kind") != kind]
    err += ["burden %r" % b for b in pack.get("burdens") or () if b not in BURDENS]
    return err


FIELDS = ("open", "first", "form", "meals", "turn", "bottles", "weapons", "relics", "lands", "burdens")


def starts_with(u, first=None):
    """The moves a hero can start evolved: its first spell and its Signature."""
    return (first or [n for lv, n in M.template(u.name, u.style)["kit"] if lv == 1 and n != "Strike"][0], u.sig["name"])


class Carried:
    """What one journey carries from home, asked by road_d20 at every place where it matters. Without a pack each answer is what
    the road does by itself."""

    def __init__(self, j, pack):
        self.j, self.on = j, pack is not None
        self.stuff = [0, 0, 0]              # timber, stone, crystal, as they were picked up: a lost fight takes none back
        self.lent, self.given = [], {}      # (THINGS) the relics on the band and the weapons in its hands that came out of the pack
        self._take(pack or {})

    def _take(self, pack):
        self.pack, self.open = pack, dict(pack.get("open") or {})
        self.burdens = tuple(b for b in BURDENS if b in (pack.get("burdens") or ()))
        self.first = {int(s): n for s, n in (pack.get("first") or {}).items()}
        self.form, self.meals, self.kind = pack.get("form"), tuple(x for x in MEALS if x in (pack.get("meals") or ())), pack.get("turn")
        self.bottles = list(pack.get("bottles") or ())
        self.weapons = {int(s): w for s, w in sorted((pack.get("weapons") or {}).items())}
        self.relics, self.since = list(pack.get("relics") or ()), 0

    # ---- setting out

    def begins(self):
        """The band is made and stands at the journey's gate: what it takes along is on it before the first level is asked for."""
        if not self.on:
            return
        err = pack_errors(self.pack, self.j.party)
        if err:
            raise ValueError("this band cannot set off so: " + "; ".join(err))
        for seat, name in self.first.items():
            self.grown(seat)["first"] = name
        if self.form:
            self.grown(self.form[0])["forms"][self.form[1]] = self.form[2]
        self._fills()
        if self.first or self.form or self.meals or self.weapons or self.relics:
            M.wear(self.j.party, self.j.state)
            for p in self.j.party:                  # it was made a moment ago: whole, whatever its numbers are now
                p.hp, p.flips = p.max_hp, p.flips_max

    def again(self, pack=None):
        """At home, on the way out (HOME): the pack is filled anew, or another is taken. A first spell and a form are a journey's start's."""
        if pack is not None:
            pack = dict(pack, first=self.first, form=self.form)
            err = [e for e in pack_errors(pack, self.j.party) if not e.startswith(("first", "form", "no library", "no spell"))]
            if err:
                raise ValueError("this band cannot set out so: " + "; ".join(err))
            self.on = True
            self._take(pack)
        if not self.on:
            return
        self._fills()
        self._wears()
        for p in self.j.party:                      # everybody has slept at home
            p.hp = p.max_hp

    def _fills(self):
        """Food and bottles up to what the pack holds, the cards and the burdens the road reads from the run's state, the meals."""
        j, o = self.j, self.open
        if o.get("food"):
            j.state["food"] = max(j.state["food"], min(int(M.D["FOOD_MAX"]), int(R.n("FOOD_START")) + o["food"]))
        if M.D["THINGS"]:
            self._puts()
        else:
            j.state["potions"] = max(j.state["potions"], min(int(M.K["POTIONS_MAX"]), len(self.bottles)))
        self._stocks()
        j.state["offer"] = o.get("offer")
        j.state["late"] = (BURDENS["late"]["round"], BURDENS["late"]["come"]) if self.burden("late") else None
        self.lays(self.meals)

    def _stocks(self):
        """(THINGS) The chests hold what a player finds in them who has walked so many lands: those the pack was made after, and those that fell since."""
        if "lands" in self.pack:
            self.j.stock = M.T.stock(self.pack["lands"] + self.since)

    def _puts(self):
        """(THINGS) What is packed is on the band: the belt filled up to it, as far as there is room; each weapon in its hero's hand, but for one the
        same pack gave before (what was found since stays in the hand); the relics. What the last pack gave and this one does not is laid down."""
        st, band = self.j.state, self.j._band()
        st["holds"] = self.open.get("belt")
        self._bottles(len(self.bottles))
        for seat, w in self.given.items():
            g = self.grown(seat)
            if self.weapons.get(seat) != w and g.get("weapon") == w and "weapon" not in (g.get("great") or ()):
                del g["weapon"]
        for seat, w in self.weapons.items():
            if self.given.get(seat) != w and self.grown(seat).get("weapon") != w:
                M.T.put(st, dict(id=w, seat=seat), band)
        self.given = dict(self.weapons)
        for x in [x for x in self.lent if x not in self.relics]:
            st["relics"].remove(x)
            for seat, _ in band:
                if x in self.grown(seat).get("relics", ()):
                    self.grown(seat)["relics"].remove(x)
        self.lent = [x for x in self.relics if x in self.lent or x not in st["relics"]]
        for x in [x for x in self.lent if x not in st["relics"]]:
            M.T.put(st, dict(id=x, seat=None), band)

    def _bottles(self, most):
        """So many at the most of the pack's bottles that are not on the belt are hung there, in the pack's order, while there is room."""
        st = self.j.state
        for i, b in enumerate(self.bottles):
            if most > 0 and M.T.room(st) > 0 and M.T.belt(st).count(b) < self.bottles[:i + 1].count(b):
                M.T.put(st, dict(id=b, seat=None), self.j._band())
                most -= 1

    def grown(self, seat):
        return self.j.state["grown"].setdefault(seat, {"forms": {}, "cards": {}, "trophy": None})

    def level(self, lv):
        """The level of a stop, for the band: never under the one it began at."""
        return max(lv, self.open.get("level", 1))

    # ---- the meals

    def lays(self, meals):
        """What these meals give in the land the band stands in is put on every hero, in place of what it had eaten."""
        land = self.j.land()
        self.j.state["meals"] = list(meals)
        worn = [dish(x, land) for x in meals if "mods" in MEALS[x] or "rows" in MEALS[x]]
        for seat in self.j.heroes():
            if worn:
                self.grown(seat)["band"] = worn
            elif seat in self.j.state["grown"]:
                self.grown(seat).pop("band", None)

    def _wears(self):
        """The heroes' numbers read again, each one's health within its most."""
        had = [p.hp for p in self.j.party]
        M.wear(self.j.party, self.j.state)
        for p, hp in zip(self.j.party, had):
            p.hp = min(hp, p.max_hp)

    def land(self, home):
        """A land's boss is down: the chests hold more from now on. home: the band goes home, and its meals are over; else they serve in the next
        land too, with its numbers."""
        self.since += 1
        self._stocks()
        if not self.j.state.get("meals"):
            return
        self.lays([] if home else self.meals)
        self._wears()

    def eaten(self):
        return [MEALS[x] for x in self.j.state.get("meals") or ()]

    def starts(self):
        """What every fight starts with for whoever stands: a shield, mana."""
        out, party = [], self.j.party
        for x in self.eaten():
            if "start" in x:
                n = x["n"][self.j.land() - 1]
                out += [(x["start"], s, n if x["start"] == "shield" else n / float(p.max_mana)) for s, p in enumerate(party) if p.hp > 0 and p.max_mana > 0]
        return out

    def works(self):
        """Does whoever has a task at night sleep as well?"""
        return any(x.get("works") for x in self.eaten())

    # ---- the road

    def stop(self, at, kind):
        """What stands at a stop: the fight the lighthouse turns is what the pack says."""
        return self.kind if self.kind and at % len(R.LAND) == DATA["turns"]["stop"] else kind

    def shown(self):
        return bool(self.open.get("shown"))

    def watches(self):
        return bool(self.open.get("watch"))

    def refills(self):
        """A bottle is filled again as the fire is lit: the first of those taken along that is not on the belt."""
        if self.open.get("refill") and M.D["THINGS"]:
            self._bottles(int(self.open["refill"]))
        elif self.open.get("refill") and self.j.state["potions"] < min(M.K["POTIONS_MAX"], len(self.bottles)):
            self.j.state["potions"] += 1

    # ---- the burdens

    def burden(self, b):
        return b in self.burdens

    def pack_made(self, foes):
        """A pack as it is made, before the road's dice are spent on it."""
        if self.burden("elites") and not any(f.affix for f in foes):
            M.affix(foes, self.j.rng)

    def angers(self, u):
        """An enemy as it is made: a mini-boss or a boss acts twice a round from the first on."""
        if u.big and self.burden("bosses"):
            u.enrage = 1.0

    def met(self, how):
        return "caught" if how == "seen" and self.burden("haste") else how

    def gets_up(self, p):
        """The health of one who fell, after a won fight."""
        return 1 if self.burden("falls") else int(M.K["GETUP"] * p.max_hp + 0.5)

    def camp_gone(self, day):
        return self.burden("night") and day == FIRST_LAND_CAMP

    def keeps_flips(self):
        """Do dice to turn over come back to everybody at a fire?"""
        return self.burden("dice")

    def chest(self):
        """How many things a chest holds; 0: as many as the file says."""
        return self.open.get("chest", CHEST) - (1 if self.burden("chests") else 0) if self.on else 0

    # ---- what it brings home

    def worth(self, kind, more=0):
        """What a won fight's chest holds of its land's stuff, by the fight's kind; more: what the winner finds there besides."""
        return DATA["brings"][kind] + sum(BURDENS[b]["pays"] for b in self.burdens) + more

    def brings(self, kind, more=0):
        if self.on:
            self.stuff[self.j.land() - 1] += self.worth(kind, more)

    def find(self, place, things):
        """How much of the land's stuff lies in these things of a place (their numbers in its order)."""
        return sum(DATA["finds"][place][i] for i in things) if self.on else 0

    def finds(self, place, i):
        self.stuff[self.j.land() - 1] += self.find(place, [i])

    def home(self):
        """What the whole journey has brought: at the least "least" of the first land's."""
        return [max(DATA["least"], self.stuff[0])] + self.stuff[1:]


def dish(meal, land):
    """A meal as growth reads a card: its mods with the land's number, its rows, each of one step."""
    x = MEALS[meal]
    out = dict(name=x["name"])
    if "mods" in x:
        out["mods"] = [{"key": m["key"], "add": [x["n"][land - 1] if m["add"] == "n" else m["add"]]} for m in x["mods"]]
    if "rows" in x:
        out["rows"] = x["rows"]
    return out


# ---- a pack in words, for the tools and Java's simulator (sim/Packs)

LEVELS = dict(none={}, half=dict(yard=1, forge=2, library=2, kitchen=2, still=1, hall=1, ship=2, light=1), all={p: TOP for p in PLACE_IDS})


def words(args, kind):
    """The pack these words of a command line name, and the other words. base=none | half | all | yard:3,forge:1 ...; meals=soup+tea; turn=shrine;
    burdens=haste+dice; bottles=2 (red ones) or Red_Bottle+Firepot; weapons=Tank:Heavy_Mace,Mage:Quick_Wand; relics=Feast_Bell; lands=4;
    first=Mage:Frost_Bolt (a class of the band's); form=Mage:Fireball:Fire_Hawk. No such word: None."""
    pack, rest = {}, []
    heroes = list(M.PARTIES[kind][0])
    for a in args:
        k, _, v = a.partition("=")
        if k == "base":
            pack["open"] = opened(LEVELS[v] if v in LEVELS else {x.partition(":")[0]: int(x.partition(":")[2]) for x in v.split(",")})
        elif k in ("burdens", "meals"):
            pack[k] = [b for b in v.split("+") if b]
        elif k == "turn":
            pack[k] = v
        elif k == "bottles":
            pack["bottles"] = ["Red Bottle"] * int(v) if v.isdigit() else v.replace("_", " ").split("+")
        elif k == "relics":
            pack["relics"] = v.replace("_", " ").split("+")
        elif k == "lands":
            pack["lands"] = int(v)
        elif k in ("first", "weapons"):
            pack[k] = {heroes.index(x.partition(":")[0]): x.partition(":")[2].replace("_", " ") for x in v.split(",")}
        elif k == "form":
            who, spell, fid = v.replace("_", " ").split(":")
            pack["form"] = (heroes.index(who), spell, fid)
        else:
            rest.append(a)
    if pack:
        pack.setdefault("open", {})
    return pack or None, rest
