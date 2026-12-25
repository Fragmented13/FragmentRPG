#!/usr/bin/env python3
"""The journey: a run on foot through three lands (ROAD=2), the reference model of its rules and its simulated player.

The lead's design of Dec 21 (the road, second version). It takes the place of rules_d20's 27 stages with their doors
and rests; a fight, a hero, a card and an evolution are rules_d20's own and are only called. Its content (the shape of a
land, places, finds, words) is content/road.json, its events are the "road" list of content/events.json, its numbers are
rules_d20's D["RD"] (RD.KEY=value on a command line). The Java twin is dev.fragment.rpg.rules.Journey: the class here has
its steps and its calls under the same names, so that a run plays draw for draw the same.

    python3 tools/runs_journey_d20.py 400 coop solo GROWTH=2    one line a party: won, fights, nights, minutes, where the others end
    python3 tools/run_log_journey_d20.py seeds=1-50             whole journeys in words, a line a step (rolls=1: every roll)
    ... | python3 tools/journey_d20.py                          the tables: health at each stop, fights, forks, places, nights
    mvn -o -q test-compile exec:java -Dexec.args="journey runs 1000"            the Java's, the same draws about 100 times faster

The shape   A land is ten stops: three days of three, and the boss at the fourth dawn (road.json "stops"). Every stop comes
            into sight first (WALK), then the band arrives. A fight stands on the road; a fork shows two ways (three from
            land 2), never two of a kind; a place is walked freely; day 3 opens with a place or an event. The mini-boss
            ends day 2. The level of a stop is in the table: it comes at the fire, or by day where the table steps up.
Enemies     rules_d20's own, their blows times FOE and times their land's own (FOE1, FOE2, FOE3): a journey's band is mended by
            its nights and grows by its training, so each land asks more than the 27 stages' acts do.
Meeting     A pack is met seen (everyone rolls for order), unseen (ambush: the band acts first in round 1 and the one
            struck starts Staggered) or caught (they act first). A mini-boss and a boss stand in sight and see the band come, always:
            a word that says unseen or caught waits for the road's next pack. SCATTER: a pack that weighs less than this for the band (weight()) and is met unseen runs: won at
            once for SCATTER_PAY of a fight's gold, with no fight.
The day     Health, flips, sidesteps and class powers last from dawn to the fire. After a won fight the fallen stand up at
            GETUP; nothing else mends. Mana starts each fight at START_MANA, as in every fight. Potions are drunk when wanted.
Pay         Gold is the band's. A fight PAY_FIGHT, an elite PAY_ELITE and a find, a mini-boss PAY_MINI and a food, a boss
            PAY_BOSS and a food. A fork's fight pays one thing more, shown at its mouth: N_GOLD gold, N_FOOD food, N_POTION
            potions, or a lesson (one hero takes the next step of a card it holds); an elite pays a lesson (E_LESSON) with its find.
Places      The Sleeping Camp: three chests; each opening is a d20 (a light-footed hero keeps the higher of two): under QUIET
            it is heard, and so is every careless step; the third noise wakes them: they act first. Whoever wins there
            takes the chests that are left. The Old Seam: five swings; each is a d20: ROOF or less and the roof answers (the
            first time stones take STONES of the digger's health, the second time the dead wake: they act first), else
            the seam gives one (a strong hero two), and one more from RICH; a seam pays when it is freed. The Watch Ruin:
            the short way up (each climb a fall at SHORT) or the long one (LONG, and the band is late at its fire); a fall
            takes FALL of the climber's health and is heard; the third noise brings the patrol. From the top the next
            fork shows all, the next pack is met unseen, and the patrol below can be struck first. In these three the
            band may go, or strike first: they start as an unseen pack does. A won fight there opens what is left (box).
            PLACES=2 deals two more, whose things come one after the other, each step with its own odds of a slip (the thing's "slip").
            The Singing Stones: a tune of three notes, then four, five and six, sung by five stones and walked back on their plates; the
            second wrong note wakes the dead under the ring: they act first. The Lantern Fox: it runs ahead in four legs and digs something
            up at the end of three; who falls behind once has lost it ("gone": nobody wakes, nothing more is shown); the fourth ends at a den
            of wolves who are awake: who goes in rolls for order with them, and what lies there is the winner's ("den"). In both the band may go
            after every step, and has nobody to strike first ("strike": false).
Events      One of fifteen, never twice a run. An answer is sure, or a check: d20 + BONUS against its DC, or against the other
            side's roll. A roller who fits keeps the higher of two dice; a roller who does not may be helped (a d4 more,
            the cost shared). No flip on an event's die. Crit, hit, graze and miss each have their words (word()).
The night   At dusk everyone mends DUSK of what it lacks (LATE of it when late), flips, sidesteps and powers are back, the
            level comes. Then each hero does one thing: it sleeps (mends SLEEP of what it still lacks, SLEEP_FLIP flips more
            for tomorrow) or takes one task, each open to one hero a night: cook (a food: after tomorrow's first won fight
            everyone mends COOK of its whole health; a boss's feast leaves the meal for the day after), train (its next step of
            a card it holds), sharpen (every hero's first roll of each of tomorrow's fights keeps the higher of two), scout
            (tomorrow's forks show all, the road's next pack is met unseen), watch (the
            road gains no die); and two heroes may talk (their bond grows; each has TALK flips more in every fight tomorrow:
            the other turns the die). At dawn the heroes left over and the allies have slept, and the road gains DIE dice, which it
            spends as the Dungeon did (rules_d20.dungeon). Tomorrow lasts until the next dusk, so a last fire's tasks serve
            the boss and the next land's first day. A boss leaves a feast: FEAST of what each lacks, and all the rest back.
Growth      Each hero is offered three cards of its class at every even level and takes one; training and a lesson give the next step
            of a card it holds. Today's rules (GROWTH=0): rules_d20's cards and evolutions; a redraw (a torn page) deals an offer
            again. With GROWTH=2 (growth.py): a form for a spell of each hero after every mini-boss and boss but the last, trophies worn from the
            fight after they were taken, and the look again: an offer turned over for three others, LOOKS times a land for nothing
            (one that was not used is gone as the next land begins), then for a torn page each. The offers of a level come one after
            the other, a look again right after the offer it turns over.
            On foot (Journey.foot; Java's Journey.first, look.json walk.picks): whoever has something to pick waits for the player, who
            goes from one to the next as he likes. What a stop left and what the next level brings are due together then, and each hero
            is asked for all of it in a row: the stop's form or card, the level's card, the skill to let go. Nothing else is another.
The base    A journey may set off from home with a pack (base.py: what the places have opened, a meal, burdens ...) and brings home what
            the chests held of each land's stuff. Each place where that matters asks self.base; without a pack it answers what the road does.
The chest   (THINGS=1; things.py, content/things.json) A won fight leaves a chest where the last enemy fell: three things lie over it, each for a hero
            of the band, for its belt or for everybody (offered). It is no step of its own: the band takes one, of an elite's two (take_thing), whenever
            it likes, before, after or between the picks of a level and through the night, until it walks on (arrive); for each it could have taken and
            did not it has UNTOUCHED gold (go_without). What a thing takes the place of brings OLD gold. A thing taken by the fire lasts through a
            lost fight, a chest left open then does not. Nothing the band has comes again, nor what the last two chests kept; but from the second
            land on the last of the three may be a weapon or a charm somebody wears: who takes it has the great version of it, its rule a step
            further. A pack that ran leaves none, nor does the last boss. Stars, 0 to 3, say how well the fight was fought (_stars).
            Potions are the belt's red bottles: three hang there with the others at the most (things.size), one too many comes as gold. A trader has two
            things that are worn and two bottles beside his wares (_stall, buy_thing), new ones at every fire and every cart. stock: which weapons
            and charms there are in all of these, for a player who has not found them all yet.
Losing      The band wakes at its last fire (as the night began, its tasks to choose again), or at the land's gate if none
            was lit since; that day is walked again, with new draws. The second loss ends the run.

The order of the draws. A stop in sight: day 3's first, one unit for place or event; a place, one pick among those met
least; an event, one weighted pick among those not met. A pack: rules_d20.encounter; each elite word's affix; the road's
dice (rules_d20.dungeon); what they are doing, one weighted pick (no mini-boss, no boss). A pack behind a way has had its
encounter, an elite its affix and its find, and its doing at the deal. A fork's deal, way by way: its kind (weighted, with
PITY); then for a fight its pay, its encounter, its doing; for an elite its encounter, its affix, its find, its doing;
for a place or an event which one; a trader and a shrine nothing. A place, as it is entered: each find, thing by thing,
the box's, then its enemies, one pick each. A chest: a d20, a second if the hero is light-footed. A swing: a d20. A tune, a leg of
the fox's: nothing (the player's own ears and feet). An event: the other side's d20 if opposed, the roller's, a second if it fits, the helper's d4. A dusk: two d20 for each
Seer; then the level's card offers. A redraw: the offer's draws again, after all the level's offers. With GROWTH, hero by hero: the
deal (growth.deal), each look again (its draws again), the taker's pick (growth.take); after a mini-boss and a boss is beaten, before its
pay: growth.evolve. A fight: rules_d20.fight. (THINGS) Once a fight is won, the fallen up and the meal eaten: the chest (things.chest), before
any form or card is dealt. A camp, on waking too, and a trader's cart as it is reached: his stall (things.stall).
The simulated player's own draws (its hands, no rule): before a pack it creeps up on, one unit for unseen, and if it was
not, one for caught; before each chest one unit for a careless step; at each climb one unit for a fall; at each tune and each leg one
unit for a wrong note, or for falling behind.
"""
import copy
import json
import os
import sys


def _model():
    """rules_d20 as it is running: the main program's own copy when it is that file, else the module."""
    main = sys.modules.get("__main__")
    if getattr(main, "SETS", None) is not None and str(getattr(main, "VERSION", "")).startswith("d20 rules"):
        return main
    import rules_d20
    return rules_d20


M = _model()
HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "content", "road.json"), encoding="utf-8") as _f:
    BOOK = json.load(_f)
LAND = BOOK["stops"]
PLACE = {p["id"]: p for p in BOOK["places"]}
FIND = {f["id"]: f for f in BOOK["finds"]}
EVENTS = {e["id"]: e for e in M.EVENT_DATA["road"]}
KINDS = ("fight", "elite", "place", "event", "trader", "shrine")        # what stands behind a way, in the deal's order
PAYS = ("gold", "food", "potion", "lesson")
PACKS = ("fight", "elite", "mini", "boss")
TASKS = ("cook", "train", "sharpen", "scout", "watch", "talk")
LANDS = 3
FIRST = 2       # (GROWTH) the level the band reaches at the first night's fire: with FIRST_FORM a spell evolves there, and the first mini-boss leaves its card


def n(key):
    return M.D["RD"][key]


def say(fmt, *a):
    if M.NOTE:
        M.NOTE(fmt % a if a else fmt)


# ---- the content's checker

WORDS = {"gold": ("n",), "food": ("n",), "potion": ("n",), "find": ("n",), "view": (), "heal": ("share", "who"),
         "hurt": ("share", "who"), "mana": ("share", "who"), "flip": ("n", "who"), "dice": ("n",), "ways": ("n",),
         "caught": (), "unseen": (), "elite": (), "join": ("name",), "edge": ("who",), "status": ("s", "who"),
         "redraw": ("n",), "lesson": ("n",), "price": ("share",), "late": (), "pay_or": ("n", "else")}
LINE = 48                               # the longest line of an event's or a place's text, for a phone
PLACE_KEYS = {"id", "set", "name", "look", "line", "ask", "meter", "at", "slips", "gone", "strike", "swings", "foes", "light", "strong", "things", "box"}
THING_KEYS = {"id", "name", "where", "slip", "notes", "need", "den", "holds"}


def word_errors(at, ws):
    """What is wrong with a list of words: each a known word with exactly its fields, each field of its kind."""
    err = []
    if not isinstance(ws, list):
        return ["%s: not a list" % at]
    for w in ws:
        d = w.get("do")
        if d not in WORDS:
            err.append("%s: word %r" % (at, d))
            continue
        if set(w) - {"do"} != set(WORDS[d]):
            err.append("%s: %s takes %s" % (at, d, ", ".join(WORDS[d]) or "nothing"))
            continue
        if "who" in w and w["who"] not in ("each", "roller"):
            err.append("%s: who %r" % (at, w["who"]))
        if "n" in w and (not isinstance(w["n"], int) or isinstance(w["n"], bool) or w["n"] == 0):
            err.append("%s: %s n %r" % (at, d, w["n"]))
        elif d in ("find", "potion", "flip", "ways", "redraw", "lesson", "pay_or") and w["n"] < 0:
            err.append("%s: %s n below 0" % (at, d))
        if "share" in w and not (isinstance(w["share"], (int, float)) and 0 < abs(w["share"]) <= 1):
            err.append("%s: %s share %r" % (at, d, w["share"]))
        elif d in ("heal", "hurt", "price") and w["share"] < 0:
            err.append("%s: %s share below 0" % (at, d))
        if d == "status" and w["s"] not in ("chill", "stagger"):
            err.append("%s: status %r" % (at, w["s"]))
        if d == "join" and w["name"] not in M.ENEMIES:
            err.append("%s: creature %r" % (at, w["name"]))
        if d == "pay_or":
            err += word_errors(at + " else", w["else"])
    return err


def event_errors(events):
    """Everything in the road's events the journey cannot play: rules_d20.event_errors' rules, in the journey's words."""
    err, ids = [], set()
    classes = tuple(M.HEROES) + ("Ranger", "Skald")
    known = set(classes) | set(M.ALLIES) | set(M.STYLE_NAME) | {"any"}
    fit = {c: 0 for c in classes + tuple(M.ALLIES)}
    for e in events:
        at = e.get("id")
        if not isinstance(at, str) or at in ids:
            err.append("event %r: id" % at)
        ids.add(at)
        for k in ("name", "speaker"):
            if not isinstance(e.get(k), str) or not e[k]:
                err.append("%s: %s" % (at, k))
        text = e.get("text")
        if not isinstance(text, list) or not 1 <= len(text) <= 2 or any(not isinstance(t, str) or not t or len(t) > LINE for t in text):
            err.append("%s: text is one or two lines of at most %d characters" % (at, LINE))
        ans = e.get("answers", [])
        if not 2 <= len(ans) <= 3:
            err.append("%s: two or three answers" % at)
        if len({a.get("id") for a in ans}) != len(ans):
            err.append("%s: answer ids" % at)
        if not any("check" not in a for a in ans):
            err.append("%s: no answer without a roll" % at)
        fits = set()
        for a in ans:
            aa = "%s/%s" % (at, a.get("id"))
            if not isinstance(a.get("text"), str) or not a["text"]:
                err.append("%s: text" % aa)
            for k in ("pay", "hold"):
                for x, v in a.get(k, {}).items():
                    if x not in ("gold", "food") or not isinstance(v, int) or v <= 0:
                        err.append("%s: %s %r" % (aa, k, x))
            if set(a) - {"id", "text", "pay", "hold", "do", "check"} - set(M.DEG):
                err.append("%s: fields" % aa)
            if "check" in a:
                c = a["check"]
                if c.get("opposed") is True:
                    if "dc" in c:
                        err.append("%s: an opposed roll has no DC" % aa)
                elif not isinstance(c.get("dc"), int) or not 5 <= c["dc"] <= 30:
                    err.append("%s: dc" % aa)
                if set(c) - {"dc", "opposed", "fits"}:
                    err.append("%s: check's fields" % aa)
                for f in c.get("fits", []):
                    if f not in known:
                        err.append("%s: fits %r" % (aa, f))
                fits |= set(c.get("fits", []))
                if "do" in a:
                    err.append("%s: a check has outcomes, not do" % aa)
                for g in M.DEG:
                    if g not in a:
                        err.append("%s: no %s" % (aa, g))
                    else:
                        err += word_errors("%s %s" % (aa, g), a[g])
                if not a.get("miss"):
                    err.append("%s: a miss must cost something" % aa)
            elif any(g in a for g in M.DEG) or "do" not in a:
                err.append("%s: an answer with no roll has do and no outcomes" % aa)
            else:
                err += word_errors(aa, a["do"])
        for c in fit:
            fit[c] += c in fits
    for c, k in fit.items():
        if c in classes and k < 3 and events:
            err.append("%s fits %d events (three at least)" % (c, k))
    return err


def road_errors(book):
    """Everything in road.json the journey cannot play: a land's stops, a place's things, a creature, a word."""
    err = []
    if len(book["lands"]) != LANDS:
        err.append("lands: %d" % len(book["lands"]))
    day = 0
    for i, s in enumerate(book["stops"]):
        if s["stop"] not in ("fight", "fork", "place", "event", "scene", "mini", "boss"):
            err.append("stop %d: %r" % (i, s["stop"]))
        if s["day"] < day:
            err.append("stop %d: day %d after day %d" % (i, s["day"], day))
        day = s["day"]
    if [s["stop"] for s in book["stops"]].index("boss") != len(book["stops"]) - 1:
        err.append("stops: a land ends at its boss")
    for d in book["doings"]:
        if not (d["w"] > 0 and 0 <= d["creep"] <= 1 and d["line"]):
            err.append("doing %s" % d["id"])
    if set(book["ways"]) != set(KINDS):
        err.append("ways: %s" % sorted(book["ways"]))
    if [p["id"] for p in book["pays"]] != list(PAYS):
        err.append("pays: %s" % [p["id"] for p in book["pays"]])
    for f in book["finds"]:
        err += word_errors("find %s" % f["id"], f["do"])
        if f["w"] <= 0 or any(w.get("do") == "find" for w in f["do"]):
            err.append("find %s" % f["id"])
    for p in book["places"]:
        at = "place %s" % p["id"]
        for k, most in (("line", 125), ("ask", LINE)):          # line: what a place does, in one or two plain sentences
            if len(p[k]) > most:
                err.append("%s: %s is longer than %d" % (at, k, most))
        for x in p["foes"]:
            if x not in M.ENEMIES:
                err.append("%s: creature %r" % (at, x))
        if set(p) - PLACE_KEYS or any(set(t) - THING_KEYS for t in p["things"]):
            err.append("%s: fields" % at)
        if not 2 <= len(p["things"]) <= 4 or p["at"] < 1:
            err.append("%s: things or meter" % at)
        for t in p["things"]:
            err += word_errors("%s %s" % (at, t["id"]), [dict(w, n=1) if w == {"do": "find"} else w for w in t["holds"]])
        err += word_errors("%s box" % at, [dict(w, n=1) if w == {"do": "find"} else w for w in p["box"]])
    return err


def weight(foes, party):
    """How heavy a pack is for this band: the pack's health times its blows over the band's full health times its own."""
    a = b = c = d = 0.0
    for f in foes:
        a += f.max_hp
        b += max(f.power, f.magic)
    for p in party:
        c += p.max_hp
        d += max(p.power, p.magic) * p.out
    return (a * b) / (c * d)


class Journey:
    """One run. step: WALK (the next stop is in sight), FORK, PLACE, EVENT, NIGHT, HOME (between two lands, RD.HOME), OVER. Each call is one answer of the
    player's. player (this module by default) answers what the Java asks as a PICK: the lesson, the redraw."""

    def __init__(self, kind, rng, fails_allowed=2, recent=None, player=None, seen=None, pack=None, foot=False, stock=None):
        self.kind, self.rng, self.allowed, self.recent = kind, rng, fails_allowed, tuple(recent or ())
        self.stock = stock                      # (THINGS) the weapons and charms in the chests and at the traders' (things.stock); None: all of them
        self.player = player or sys.modules[__name__]
        self.seen = seen                        # collects every fight as rules_d20.run's seen has it
        self.scale = M.party_scale(kind)
        self.at, self.fails, self.lost_at, self.mins, self.won = 0, 0, [], 0.0, False
        self.level = self.stage()["level"]
        self.party = M.make_party(kind, self.level)
        self.state = dict(potions=M.K["POTIONS_START"], food=int(n("FOOD_START")), dice=0, breathed=False, bought=0,
                          styles=tuple((i, p.style) for i, p in enumerate(self.party) if p.hero and p.style),
                          portent={}, camps2=0, ranks={}, ups={}, cards={}, knotwait={}, evos={}, cdeeds={}, grown={})
        # what the road keeps: gold and redraws (the band's), the deal's pity, places and events met, bonds by pair,
        # what lasts until dusk (today), and what waits for the next pack, fork, fire or trader
        self.r = dict(gold=0, redraws=0, looks=int(n("LOOKS")), pity={k: 0 for k in KINDS}, places=[], events=[], bonds={},
                      today=dict(fed=False, sharp=False, pair=None, shown=False),
                      unseen=False, caught=False, elite=0, join=[], start=[], ways=0, shown=0, late=False, price=0.0)
        if M.D["THINGS"]:                       # the belt's bottles beside the red ones (its potions), what the band carries; the chest that lies open,
            self.state.update(belt=[], relics=[])       # what the last two kept, what the trader here has beside his wares
            self.r.update(chest=None, left=[], stall=None)
        self.night = self.place = self.event = self.ways = None
        self.rooms = []                         # (FOES) the rooms seen, by id: a loss does not give one back
        self.foot, self.asked, self.left = foot, 0, None        # (GROWTH) the band on foot is asked hero by hero (_hero_by_hero)
        self.step = "WALK"
        self.base = B.Carried(self, pack)       # (BASE) what it sets off with from home
        self.base.begins()
        self._grow()                            # ... the level it begins at among it
        self.mark = self._snap()
        self._sight()

    # ---- where the band is

    def stop(self):
        return LAND[self.at % len(LAND)]

    def land(self):
        return self.at // len(LAND) + 1

    def stage(self):
        """The stop as rules_d20's fights know a stage: its number on the old scale of 27, its act, kind and level."""
        s = self.stop()
        land = self.land()
        return dict(stage=9 * (land - 1) + s["stage"], act=land, pos=s["stage"], day=s["day"],
                    kind=s["stop"] if s["stop"] in ("mini", "boss") else "normal", level=5 * (land - 1) + s["level"])

    def where(self):
        s = self.stop()
        return "land %d day %d stop %d" % (self.land(), s["day"], [x["day"] for x in LAND[:self.at % len(LAND)]].count(s["day"]) + 1)

    def heroes(self):
        return [s for s, p in enumerate(self.party) if p.hero]

    def health(self):
        return " ".join("%s %d/%d" % (p.name, p.hp, p.max_hp) for p in self.party)

    def purse(self):
        return "gold %d food %d potions %d dice %d redraws %d%s" % (
            self.r["gold"], self.state["food"], self.state["potions"], self.state["dice"], self.r["redraws"], " looks %d" % self.r["looks"] if M.D["GROWTH"] else "")

    # ---- the fire: a copy to wake at

    def _snap(self):
        return (self.at, self.level, self.step,
                [(p.hp / float(p.max_hp), p.sigc, p.flips, p.cp_uses, p.sides, p.vigils) for p in self.party],
                copy.deepcopy(self.state), copy.deepcopy(self.r))

    def _wake(self):
        """A lost fight with a loss left: the band is back at its last fire, its night to spend again; or, with none lit
        since the run or the land began, at that beginning."""
        self.at, self.level, step, shares, state, r = self.mark
        self.state, self.r = copy.deepcopy(state), copy.deepcopy(r)
        self.party = M.make_party(self.kind, self.level, None, self.state)
        for p, (frac, sig, flips, uses, sides, vigils) in zip(self.party, shares):
            p.hp = max(1, int(p.max_hp * frac + 0.5)) if frac > 0 else 0
            p.sigc, p.flips, p.cp_uses, p.sides, p.vigils = sig, flips, uses, sides, vigils
        self.ahead = self.place = self.event = self.ways = None
        if M.D["THINGS"]:                       # what lay open that evening is gone, for this waking and the next
            self._shuts(r)
            self._shuts(self.r)
        if step == "NIGHT":
            say("  they wake at their last fire: %s", self.where())
            self._camp()
        else:
            say("  they wake where the land begins")
            self._sight()

    # ---- what comes into sight

    def _sight(self):
        """The stop the band walks to comes into sight."""
        kind = self.base.stop(self.at, self.stop()["stop"])         # (BASE) the lighthouse turns one fight of a land into something else
        if kind == "scene":                     # day 3's first: a place, or an event while one is left
            place = self.rng.unit() < n("SCENE_PLACE")
            kind = "place" if place or not self._events_left() else "event"
        if kind == "elite":                     # (BASE) met on the road as behind a way
            w = self._way(kind)
            self.ahead = self._pack(kind, w["foes"], w["doing"], w["pay"], w["find"])
        elif kind in PACKS:
            self.ahead = self._pack(kind)
        elif kind == "place":
            self.ahead = dict(kind="place", id=self._which_place())
        elif kind == "event":
            self.ahead = dict(kind="event", id=self._which_event())
        elif kind in ("trader", "shrine"):      # (BASE)
            self.ahead = dict(kind=kind, id=None)
        else:
            self.ahead = dict(kind="fork")
        self.step = "WALK"
        if M.NOTE:
            say("%s, level %d: %s | %s | %s", self.where(), self.level, self.told(self.ahead), self.health(), self.purse())

    def told(self, a):
        """What a stop is, for the log."""
        k = a["kind"]
        if k in PACKS:
            return "%s: %s%s%s%s%s, weight %.2f" % (
                k, ", ".join("%s%s %d" % (f.name, " (%s)" % f.affix if f.affix else "", f.max_hp) for f in a["foes"]),
                ", " + a["doing"] if a["doing"] else "", ", hidden" if a["caught"] else "", ", unseen" if a["unseen"] else "",
                ", weak" if a["weak"] else "", weight(a["foes"], self.party))
        return k + (" " + a["id"] if a.get("id") else "")

    def _doing(self):
        return BOOK["doings"][self.rng.pick([d["w"] for d in BOOK["doings"]])]["id"]

    def _harder(self, foes):
        """The journey's own factors on its enemies, as each is made: on their blows FOE for all and their land's own (FOE1, FOE2,
        FOE3), on their health FOEHP and FOEHP1 to FOEHP3; and on both what each of the band adds: a hero by its class (FOE_Tank,
        FOEHP_Tank ...), an ally of any kind the same (FOE_ally, FOEHP_ally). In a plain stop's fight their health has the day's own factor
        besides (FOEHP1D1 to FOEHP3D3)."""
        st, (heroes, allies) = self.stage(), M.PARTIES[self.kind]
        land = st["act"]
        f, h = (n(k) * n("%s%d" % (k, land)) * (1.0 + sum(n("%s_%s" % (k, c)) for c in heroes) + len(allies) * n(k + "_ally")) for k in ("FOE", "FOEHP"))
        if st["kind"] == "normal":
            h *= n("FOEHP%dD%d" % (land, st["day"]))
        for u in foes:
            u.power *= f
            u.magic *= f
            if h != 1.0:
                M.sturdier(u, h)
            self.base.angers(u)
        return foes

    def _pack(self, kind, foes=None, doing=None, pay=None, find=None):
        """A pack on the road: its enemies and what the words that waited and the road's dice do to it. A word that says
        unseen wins over any that says caught; both wait for the road's next pack, since a mini-boss and a boss always stand in
        sight and see the band come (the ambush face of a die they spend is lost)."""
        st, r, big = self.stage(), self.r, kind in ("mini", "boss")
        if foes is None:
            foes = self._harder(M.encounter(st, self.rng, self.scale, self.rooms))
        for name in r["join"]:
            foes += self._harder([M.foe(name, st, self.scale)])
        for _ in range(r["elite"]):
            M.affix(foes, self.rng)
        self.base.pack_made(foes)
        die, got = M.dungeon(st, foes, self.state, self.rng)
        if doing is None and kind in ("fight", "elite"):
            doing = self._doing()
        unseen = r["unseen"] and not big
        caught = (r["caught"] or die) and not unseen and not big
        r["join"], r["elite"] = [], 0
        if not big:
            r["unseen"] = r["caught"] = False
        weak = kind == "fight" and not any(f.affix for f in foes) and weight(foes, self.party) < n("SCATTER")
        return dict(kind=kind, foes=foes, doing=doing, pay=pay, find=find, unseen=unseen, caught=caught, weak=weak, spent=len(got))

    def _which_place(self):
        """One pick among the places met least often in this run (of those PLACES deals); it counts as met once the band goes there."""
        met = {p: self.r["places"].count(p) for p in PLACE if PLACE[p].get("set", 1) <= n("PLACES")}
        low = min(met.values())
        pool = [p for p in met if met[p] == low]
        return pool[self.rng.pick([1] * len(pool))]

    def _events_left(self):
        return [e for e in EVENTS if e not in self.r["events"]]

    def _which_event(self):
        left = self._events_left()
        return left[self.rng.pick([n("RECENT") if e in self.recent else 1.0 for e in left])]

    def _find(self):
        return BOOK["finds"][self.rng.pick([f["w"] for f in BOOK["finds"]])]["id"]

    # ---- arriving

    def may(self):
        """How the pack in sight may be met: caught alone when it lies in wait; never caught when it knows nothing of the
        band; a mini-boss or a boss is seen, and sees."""
        a = self.ahead
        if a["caught"]:
            return ("caught",)
        if a["unseen"]:
            return ("seen", "ambush")
        return ("seen",) if a["kind"] in ("mini", "boss") else ("seen", "ambush", "caught")

    def arrive(self, met="seen", struck=None):
        """The band reaches the stop. A pack: how it was met (may()), and for an ambush whom the first blow struck and whose
        it was, (enemy, seat)."""
        if self.step != "WALK":
            raise ValueError("the band is not walking")
        a = self.ahead
        k = a["kind"]
        self.mins += n("T_WALK")
        if k in PACKS and met not in self.may():
            raise ValueError("%s cannot be met %s" % (k, met))
        if M.D["THINGS"] and self.r["chest"]:
            self.go_without()
        if k in PACKS:
            if met == "ambush" and a["weak"]:
                self._scatter()
            else:
                self._fight(a, self.base.met(met), struck)
        elif k == "fork":
            self._deal()
        elif k == "place":
            self._enter(a["id"])
        elif k == "event":
            self.event = a["id"]
            self.r["events"].append(self.event)
            self.mins += n("T_EVENT")
            self.step = "EVENT"
        else:                                   # a trader's cart, a shrine: a stop with things to touch and no danger
            self.place = dict(id=k, done=[], over=False)
            self.mins += n("T_CART") if k == "trader" else n("T_SHRINE")
            if k == "trader" and M.D["THINGS"]:
                self._stall()
            self.step = "PLACE"

    # ---- a fight

    def _scatter(self):
        """A weak pack met unseen runs: half pay, no fight. What was promised at the fork is still paid."""
        pay = int(n("SCATTER_PAY") * n("PAY_FIGHT") + 0.5)
        self.r["gold"] += pay
        say("  they scatter: gold +%d", pay)
        self._pay_more(self.ahead)
        self._passed()

    def _fight(self, a, met, struck=None):
        st, r, today = self.stage(), self.r, self.r["today"]
        start = list(r["start"])
        r["start"] = []
        if today["sharp"]:
            start += [("edge", s, None) for s in self.heroes() if self.party[s].hp > 0]
        self.state["evstart"] = start + self.base.starts()
        pair = [s for s in (today["pair"] or ()) if self.party[s].hp > 0]
        had = [p.flips for p in self.party]
        for s in pair:                          # the friend turns one of its dice: a flip that lasts this fight
            self.party[s].flips += int(n("TALK"))
        before, pots = M.share(self.party), self.state["potions"]
        res = M.fight(self.party, a["foes"], self.rng, self.state, met=met, struck=struck)
        self.state.pop("evstart", None)
        for s in pair:
            self.party[s].flips = min(self.party[s].flips, had[s])
        self.mins += M.minutes(res)
        after = M.share(self.party)
        if M.NOTE:
            say("  %s -> %s in %d rounds, turns %d and %d, repeats %d, flips %d, downs %d | %s", met, "won" if res["win"] else "lost",
                res["rounds"], res["pa"], res["ea"], res["rep"], res["flips"], res["downs"], self.health())
        if self.seen is not None:
            self.seen.append((st, (before, pots), res, after, pots - self.state["potions"], a["kind"], a.get("spent", 0)))
        if not res["win"]:
            self._lost(st)
            return
        for p in self.party:                    # the fallen are helped up, and that is all
            if p.hp <= 0:
                p.hp = self.base.gets_up(p)
        if today["fed"] and a["kind"] != "boss":        # a boss leaves a feast: the meal keeps for the day after
            today["fed"] = today.get("again", 0) > 0     # (THINGS) a bell calls to the table once more
            if today["fed"]:
                today["again"] -= 1
            for p in self.party:
                p.hp = min(p.max_hp, p.hp + int(n("COOK") * p.max_hp + 0.5))
            if M.NOTE:
                say("  the meal: %s", self.health())
        if M.D["THINGS"] and self.at < LANDS * len(LAND) - 1:      # (the last boss leaves nothing: the run is won)
            self._chest(a, res)
        if M.D["CARDS"]:
            for seat, got in res.get("cdeeds", {}).items():
                mine = self.state["cdeeds"].setdefault(seat, {})
                for k, v in got.items():
                    mine[k] = mine.get(k, 0) + v
            if a["kind"] in ("mini", "boss") and M.D["EVOLVE"] and not M.D["GROWTH"]:
                M.evolve(self.party, self.state)
                self.mins += n("T_EVOLVE")
        if M.D["GROWTH"]:
            stood = self._stood()
            M.G.after_fight(self.party, self.state)
            first = a["kind"] == "mini" and self.at < len(LAND) and n("FIRST_FORM")
            if self.foot and (first or a["kind"] in ("mini", "boss") and self.at < LANDS * len(LAND) - 1):      # asked once the stop is behind the band
                self.left = "card" if first else "form"
                self.mins += 0 if first else n("T_EVOLVE")
            elif first:                         # its evolution came at the first night's fire: here is that level's card
                self._cards(self.level)
                M.wear(self.party, self.state)
                for p in self.party:
                    p.hp = min(p.hp, p.max_hp)
            elif a["kind"] in ("mini", "boss") and self.at < LANDS * len(LAND) - 1:     # not after the last boss: the run is won
                M.G.evolve(self.party, self.state, self.rng)
                self.mins += n("T_EVOLVE")
            self._stand(stood)
        pay = {"elite": n("PAY_ELITE"), "mini": n("PAY_MINI"), "boss": n("PAY_BOSS")}.get(a["kind"], n("PAY_FIGHT"))
        r["gold"] += int(pay)
        say("  gold +%d", pay)
        lid = r.get("chest")                    # (THINGS, BASE) each star of a well fought fight is one piece of the land's stuff more
        self.base.brings(a["kind"], a.get("stuff", 0) + (lid["stars"] if lid and lid["at"] == self.at else 0))
        self._pay_more(a)
        if a["kind"] in ("mini", "boss"):
            self.word({"do": "food", "n": int(n("FOOD_MINI") if a["kind"] == "mini" else n("FOOD_BOSS"))})
        for w in a.get("spoils", ()):
            self.word(w)
        self._passed()

    # ---- (THINGS) the chest

    def _pays(self, a, stars=0):
        """What a won fight's chest holds beside its things, as words, for whoever shows it: its gold, what a fork promised, a big one's food, its land's
        stuff for home (BASE). (They are paid where they always were, _fight.)"""
        k = a["kind"]
        out = [{"do": "gold", "n": int({"elite": n("PAY_ELITE"), "mini": n("PAY_MINI"), "boss": n("PAY_BOSS")}.get(k, n("PAY_FIGHT")))}]
        if a["pay"] and a["pay"] != "lesson":
            out.append({"do": a["pay"], "n": int(n("N_" + a["pay"].upper()))})
        if k in ("mini", "boss"):
            out.append({"do": "food", "n": int(n("FOOD_MINI") if k == "mini" else n("FOOD_BOSS"))})
        if self.base.on:
            out.append({"do": B.DATA["stuff"][self.land() - 1]["id"], "n": self.base.worth(k, a.get("stuff", 0) + stars)})
        return out

    def _band(self):
        return [(s, self.party[s].name) for s in self.heroes()]

    def _plan(self, a):
        """What chest a pack guards (things.json "chests")."""
        return a["kind"] if a["kind"] in ("elite", "mini", "boss") else "fight"

    def box(self):
        """The box that stands behind the pack in sight, for whoever shows it before it is won: wood, iron, gold; None: there is none."""
        a = self.ahead
        return M.T.DATA["chests"][self._plan(a)]["box"] if M.D["THINGS"] and a["kind"] in PACKS and self.at < LANDS * len(LAND) - 1 else None

    def _stars(self, a, res):
        """How well a fight was fought, 0 to 3: nobody fell; it was done in STAR_ROUNDS rounds (against a mini-boss or a boss STAR_BIG); one great hit, a
        crit that killed or two felled with one move."""
        quick = n("STAR_BIG" if a["kind"] in ("mini", "boss") else "STAR_ROUNDS")
        return int(res["downs"] == 0) + int(res["rounds"] <= quick) + int(res.get("g", {}).get("great hit", 0) > 0)

    def _chest(self, a, res):
        """A chest where the last enemy fell: things.chest's three, open until the band walks on or has taken what it may."""
        plan = self._plan(a)
        left = [x for kept in self.r["left"] for x in kept]
        on = M.T.chest(plan, [f.name for f in a["foes"]], self._band(), self.state, left, self.rng, self.land(), self.stock, self.base.chest())
        stars = self._stars(a, res)
        self.r["chest"] = dict(box=M.T.DATA["chests"][plan]["box"], at=self.at, take=M.T.DATA["chests"][plan]["take"], stars=stars, holds=self._pays(a, stars), on=on)
        if M.NOTE:
            say("  a chest (%s, stars %d): %s", self.r["chest"]["box"], self.r["chest"]["stars"], " | ".join(self.told_of(x) for x in on))

    def told_of(self, one):
        return (self.party[one["seat"]].name + ": " if one["seat"] is not None else "") + M.T.called(one)

    def offered(self):
        """What lies over the chest that is open: (the thing: its id, its seat or None, great or not; what it would take the place of or None) each; none: []."""
        c = self.r.get("chest")
        return [(x, M.T.instead(self.state, x)) for x in c["on"]] if c else []

    def _in_both(self, do):
        """What is done with a chest is done in the night's copy too, while it lies open there: a loss wakes the band with what it took."""
        if self.mark[5].get("chest"):
            do(self.mark[4], self.mark[5])
        do(self.state, self.r)

    def take_thing(self, i):
        """One of them is the band's. What it takes the place of becomes OLD gold. An elite's chest gives two; then, or once nothing is left, it shuts."""
        c = self.r.get("chest")
        if not c or not 0 <= i < len(c["on"]):
            raise ValueError("no such thing here")
        one = c["on"][i]
        old = M.T.instead(self.state, one)

        def do(state, r):
            if M.T.put(state, one, self._band()):
                r["gold"] += int(n("OLD"))
            c = r["chest"]
            c["on"].pop(i)
            c["take"] -= 1
            if c["take"] <= 0 or not c["on"]:
                self._shuts(r)
        self._in_both(do)
        self._worn_all()
        say("  takes %s%s", self.told_of(one), " for %s, gold +%d" % (old, n("OLD")) if old else "")

    def _shuts(self, r):
        """The chest shuts over what nobody took: nothing of it comes in the next two."""
        c = r.get("chest")
        if c:
            r["left"] = (r["left"] + [[x["id"] for x in c["on"]]])[-2:]
            r["chest"] = None

    def go_without(self):
        """The band leaves the rest: UNTOUCHED gold for each thing it could still have taken."""
        c = self.r.get("chest")
        if not c:
            raise ValueError("no chest here")
        gold = int(n("UNTOUCHED")) * min(c["take"], len(c["on"]))

        def do(state, r):
            self._shuts(r)
            r["gold"] += gold
        self._in_both(do)
        say("  leaves the chest: gold +%d", gold)

    def _worn_all(self):
        """Everyone's things read again: health within its most, the Armour of who stands in a front that had nobody kept."""
        stood = self._stood()
        M.wear(self.party, self.state)
        self._stand(stood)
        for p in self.party:
            p.hp = min(p.hp, p.max_hp)

    def _stall(self):
        """What a trader has here beside his wares."""
        self.r["stall"] = M.T.stall(self._band(), self.state, self.rng, self.stock)
        if M.NOTE:
            say("  the trader has %s", " | ".join(self.told_of(x) for x in self.r["stall"]))

    def cost(self, i):
        """What the i-th thing of the stall costs here and now."""
        return self._cut(n("P_BOTTLE" if M.T.ITEMS[self.r["stall"][i]["id"]]["kind"] == "bottle" else "P_THING"))

    def sells_thing(self, i):
        """Can the band buy it now? None, or why not."""
        if self.step != "NIGHT" and not (self.step == "PLACE" and self.place["id"] == "trader") or not self.r.get("stall") or not 0 <= i < len(self.r["stall"]):
            return "no trader here"
        return "not enough gold" if self.r["gold"] < self.cost(i) else None

    def buy_thing(self, i):
        """A thing of the stall is the band's; what it takes the place of goes for OLD gold."""
        why = self.sells_thing(i)
        if why:
            raise ValueError(why)
        cost, one = self.cost(i), self.r["stall"].pop(i)
        self.r["gold"] -= cost
        old = M.T.put(self.state, one, self._band())
        if old:
            self.r["gold"] += int(n("OLD"))
        self._worn_all()
        say("  buys %s for %d%s", self.told_of(one), cost, ", %s goes for %d" % (old, n("OLD")) if old else "")

    def _pay_more(self, a):
        """What was shown at the mouth: a fork's fight's one thing more, an elite's find and its lesson."""
        if a["pay"]:
            self.word({"do": a["pay"], "n": int(n("N_" + a["pay"].upper()))})
        if a["find"]:
            self.word({"do": "find", "id": a["find"]})
        if a["kind"] == "elite" and n("E_LESSON"):
            self.word({"do": "lesson", "n": int(n("E_LESSON"))})

    def _lost(self, st):
        self.fails += 1
        self.lost_at.append(st["stage"])
        if self.fails >= self.allowed:
            self.step = "OVER"
            return
        self._wake()

    # ---- after a stop

    def _passed(self):
        """The stop is behind the band: the next one, a dusk, a feast and the next land, or the end."""
        was = self.stop()
        self.at += 1
        self.place = self.event = self.ways = None
        if self.at >= LANDS * len(LAND):
            self.step, self.won = "OVER", True
        elif was["stop"] == "boss":
            self._feast()
        elif was["day"] != self.stop()["day"] and not self.base.camp_gone(was["day"]):
            self._dusk()
        else:
            self._grow()
            self._sight()

    def _back(self, share):
        """Everyone mends this share of what it lacks (the fallen stand up by it); flips, sidesteps and powers are back;
        a Seer rolls the two dice she keeps."""
        for p in self.party:
            p.hp = min(p.max_hp, p.hp + int(share * (p.max_hp - p.hp) + 0.5))
            p.flips, p.cp_uses, p.sides, p.vigils = p.flips if self.base.keeps_flips() else p.flips_max, p.cp_max, p.sides_max, p.vigils_max
            p.gold = []                         # (GROWTH) gold faces last from fire to fire at the most
        for seat, p in enumerate(self.party):
            if p.style == "seer":
                self.state["portent"][seat] = [M.d20(self.rng) for _ in range(2)]

    def _grow(self):
        """The level of the stop ahead: rules_d20's offers and its party a level up, each member's share of health, its flips
        (those over its most too), powers and sidesteps kept; then the redraws the player wants."""
        level = self.base.level(self.stage()["level"])
        if level == self.level:
            return
        if self.foot and M.D["GROWTH"]:
            self._hero_by_hero(level)
            return
        cards = self.state["cards"]
        had = {s: dict(cards.get(s, {})) for s in self.heroes()}
        first = len(self.state.get("offers", ()))
        if M.D["GROWTH"]:
            self._offers(level)
        else:
            M.pick_ups(self.party, self.state, self.level, level, self.rng)
        self._risen(level)
        self.mins += M.K["MIN_LEVELUP"]
        if M.D["GROWTH"] and n("FIRST_FORM") and level == FIRST:        # the first night's fire: a spell of each evolves
            stood = self._stood()
            M.G.evolve(self.party, self.state, self.rng)
            self.mins += n("T_EVOLVE")
            self._stand(stood)
        for seat, name, lv, slots, dead in list(self.state.get("offers", ()))[first:]:
            took = next((c for c in slots if cards[seat].get(c, 0) > had[seat].get(c, 0)), None)
            if took and self.r["redraws"] > 0 and self.player.redraws(self, seat, slots, took):
                self._redraw(seat, lv, took)

    def _risen(self, level):
        flips = [p.flips for p in self.party]
        self.level = level
        self.party = M.make_party(self.kind, level, self.party, self.state)
        for p, f in zip(self.party, flips):
            p.flips = f

    def _hero_by_hero(self, level):
        """(GROWTH) The band on foot (Java's Journey.first; look.json walk.picks): the stop is behind it and the level ahead is reached before the first
        answer, so that a hero is asked for all of it in a row, what the stop left and what the level brings, and the player goes from one to the next as he
        likes. The simulated one goes to whoever sits farthest on from the last he asked, counted down round the seats."""
        lvs = [lv for lv in range(self.level + 1, level + 1) if lv % 2 == 0 and not (n("FIRST_FORM") and lv == FIRST)]
        a, left, was, self.left = M.G.Asked(self.party, self.state, self.rng), self.left, self.level, None

        def goes():
            self.asked = next(s for s in ((self.asked - i) % len(self.party) for i in range(1, len(self.party) + 1)) if a.waits(s))
            a.first(self.asked)
        if left:
            a.big() if left == "form" else a.levels(was)
            goes()
        a.levels(*lvs)
        late = lvs or left                      # (a form of the stop's is for a spell the hero had there: what the level teaches comes after it)
        if not late:                            # nobody has anything to be asked before it: the band is a level up at once
            self._risen(level)
            a.party = self.party
        self.mins += M.K["MIN_LEVELUP"]
        if n("FIRST_FORM") and level == FIRST:
            a.big()
            self.mins += n("T_EVOLVE")
        if left:
            a.first(self.asked)
        elif a.asks() is not None:
            goes()
        while a.asks() is not None:
            if not a.waits(self.asked):
                goes()
            if a.form:
                may = a.form[1]
                spell = list(may)[self.rng.pick([1] * len(may))]
                a.become(spell, may[spell][self.rng.pick([M.G.FORMS[x].get("w", 1) for x in may[spell]])])
            elif self.looks() and self.player.looks_again(self, a.asks(), a.table[2]):
                self.r["looks" if self.r["looks"] > 0 else "redraws"] -= 1
                a.again()
            else:
                a.take(M.G.wants(a.table[2], self.state["grown"][a.asks()]["cards"], self.rng), worn=a.table[1] <= was)
        if late:
            self._risen(level)

    def _offers(self, level):
        """(GROWTH) A card for each hero at each even level on the way to this one, but for the first with FIRST_FORM: a spell evolves there."""
        for lv in range(self.level + 1, level + 1):
            if lv % 2 == 0 and not (n("FIRST_FORM") and lv == FIRST):
                self._cards(lv)

    def _cards(self, lv):
        """(GROWTH) A card of this level for each hero: three are dealt, the band may look again, one is taken."""
        for seat in self.heroes():
            u = self.party[seat]
            slots = M.G.deal(u, seat, lv, self.state, self.rng)
            while slots and self.looks() and self.player.looks_again(self, seat, slots):
                self.r["looks" if self.r["looks"] > 0 else "redraws"] -= 1
                say("  %s at level %d: %s, looks again", u.name, lv, " | ".join(slots))
                slots = M.G.deal(u, seat, lv, self.state, self.rng, slots)
            if slots:
                M.G.take(u, seat, lv, slots, self.state, self.rng)

    def looks(self):
        """(GROWTH) How often the band may still turn an offer over: this land's own looks, then its torn pages."""
        return self.r["looks"] + self.r["redraws"]

    def _redraw(self, seat, lv, took):
        """A card offer again: the card taken is given back, and the offer is dealt anew, its pick with it."""
        self.r["redraws"] -= 1
        got = self.state["cards"][seat]
        got[took] -= 1
        if not got[took]:
            del got[took]
        say("  %s draws again", self.party[seat].name)
        M.offer_cards(self.party[seat], seat, lv, self.state, self.rng)
        self._worn(seat)

    def _worn(self, seat):
        """The heroes' cards read again (this one has one more, or another): its numbers follow, its health within its most,
        and what it has for standing in a front that had nobody (FRONT_STAND) stays."""
        stood = self._stood()
        M.wear(self.party, self.state)
        self._stand(stood)
        p = self.party[seat]
        p.hp = min(p.hp, p.max_hp)

    def _stood(self):
        """The Armour each member has beside its own numbers' (FRONT_STAND); _stand gives it back after they were read again."""
        return [p.armour - M.ustat(p, "armour", p.base_armour) for p in self.party]

    def _stand(self, stood):
        for p, x in zip(self.party, stood):
            p.armour = M.ustat(p, "armour", p.base_armour) + x

    def _feast(self):
        """A boss leaves its hall to the band: a rest that costs nothing, then the next land's gate, where a loss wakes."""
        self.base.land(bool(n("HOME")))
        self._back(n("FEAST"))
        self.state["dice"] = 0
        self.r["looks"] = int(n("LOOKS"))
        if M.NOTE:
            say("  a feast: %s", self.health())
        self._grow()
        if n("HOME"):                           # (BASE) the gate that comes up leads home: the next land begins as the band walks out again
            self.step = "HOME"
            self.mins += n("T_HOME")
            if M.NOTE:
                say("home before %s, level %d | %s | %s", self.where(), self.level, self.health(), self.purse())
            return
        self._gate()

    def _gate(self):
        """A land's gate, where a loss wakes; its first stop comes into sight."""
        self.step = "WALK"
        self.mark = self._snap()
        self._sight()

    def sets_out(self, pack=None):
        """(BASE) HOME: out through its gate into the next land, the pack filled anew, or another one."""
        if self.step != "HOME":
            raise ValueError("the band is not at home")
        self.base.again(pack)
        self._gate()

    # ---- the night

    def _dusk(self):
        """The fire is lit: DUSK of what each lacks, all the rest back, the level of tomorrow; then the night, to which a lost
        fight comes back."""
        self._back(n("LATE") if self.r["late"] else n("DUSK"))
        self.base.refills()
        self.r["late"] = False
        self.r["today"] = dict(fed=False, sharp=False, pair=None, shown=False)
        self._grow()
        self.step = "NIGHT"
        self.mark = self._snap()
        self._camp()

    def _camp(self):
        self.step = "NIGHT"
        self.night = dict(free=[s for s in self.heroes()], open=list(TASKS), did=[], watched=False)
        self.mins += n("T_NIGHT")
        if M.NOTE:
            say("night before %s, level %d | %s | %s", self.where(), self.level, self.health(), self.purse())
        if M.D["THINGS"]:
            self._stall()

    def held(self, seat):
        """The cards this hero holds, each with its step, in the order it took them."""
        if M.D["GROWTH"]:
            return self.state["grown"].get(seat, {}).get("cards", {})
        return self.state["cards"].get(seat, {})

    def learnable(self, seat):
        """The cards this hero holds that have a next step, in the order it took them. (GROWTH) Not one whose spell it has let go."""
        if M.D["GROWTH"]:
            u = self.party[seat]
            names = [s["name"] for s in u.kit]
            return [c for c, r in self.held(seat).items() if "needs" not in M.G.CARDS[c] and 0 < r < M.G.CARDS[c].get("cap", 3)     # a knot has one step
                    and M.G.of_use(u, M.G.CARDS[c], names)]
        return [c for c, r in self.held(seat).items() if 0 < r < M.CARDS[c]["cap"]]

    def can(self, seat, task, arg=None):
        """May this hero take this task now? None, or why not."""
        nt = self.night
        if self.step != "NIGHT" or seat not in nt["free"]:
            return "not free"
        if task == "sleep":
            return None
        if task == "watch" and self.base.watches():
            return "the light keeps watch"
        if task not in nt["open"]:
            return "taken"
        if task == "cook" and self.state["food"] < 1:
            return "no food"
        if task == "train" and (arg not in self.learnable(seat) if arg else not self.learnable(seat)):
            return "no card with a next step"
        if task == "talk" and (arg not in nt["free"] or arg == seat if arg is not None else len(nt["free"]) < 2):
            return "nobody to talk with"
        return None

    def send(self, seat, task, arg=None):
        """One hero to one thing until dawn: sleep, or a task (train: arg the card; talk: arg the other hero's seat)."""
        why = self.can(seat, task, arg)
        if why:
            raise ValueError("%s %s: %s" % (self.party[seat].name, task, why))
        nt, today, p = self.night, self.r["today"], self.party[seat]
        nt["free"].remove(seat)
        if task != "sleep":
            nt["open"].remove(task)
        more = ""
        if task == "sleep" or self.base.works():        # (BASE) with Night Tea whoever works sleeps as well
            for q in (p, self.party[arg]) if task == "talk" else (p,):
                q.hp = min(q.max_hp, q.hp + int(n("SLEEP") * (q.max_hp - q.hp) + 0.5))
                q.flips += int(n("SLEEP_FLIP"))
        if task == "sleep":
            more = " (%d/%d, flips %d)" % (p.hp, p.max_hp, p.flips)
        elif task == "cook":
            self.state["food"] -= 1
            today["fed"] = True
            if M.D["THINGS"]:
                today["again"] = M.T.road(self.state, "meals")
        elif task == "train":
            self._learn(seat, arg)
        elif task == "sharpen":
            today["sharp"] = True
        elif task == "scout":
            today["shown"] = True
            self.r["unseen"] = True
        elif task == "watch":
            nt["watched"] = True
        else:
            nt["free"].remove(arg)
            today["pair"] = [min(seat, arg), max(seat, arg)]
            key = "%d-%d" % tuple(today["pair"])
            self.r["bonds"][key] = self.r["bonds"].get(key, 0) + 1
            more = " with %s (bond %d)" % (self.party[arg].name, self.r["bonds"][key])
        nt["did"].append((seat, task, arg))
        say("  %s: %s%s", p.name, task, more)

    def _learn(self, seat, card):
        """The next step of a card this hero holds."""
        self.held(seat)[card] += 1
        self._worn(seat)
        say("  %s learns %s %s", self.party[seat].name, card, "I II III".split()[self.held(seat)[card] - 1])

    def dawn(self):
        """The night is over: the heroes left over and the allies have slept; the road gains its dice unless it was
        watched; the next stop comes into sight."""
        for seat in list(self.night["free"]):
            self.send(seat, "sleep")
        for p in self.party:
            if not p.hero:
                p.hp = min(p.max_hp, p.hp + int(n("SLEEP") * (p.max_hp - p.hp) + 0.5))
        if not self.night["watched"] and not self.base.watches():
            self.state["dice"] += int(n("DIE"))
        self.night = None
        if M.D["THINGS"]:
            self.r["stall"] = None
        self._sight()

    # ---- the trader (at every camp and at his cart) and the potions

    def price(self, ware):
        """What a ware costs here and now: the cart's are CART_CUT cheaper, and an event's word cuts one visit's prices."""
        return self._cut(n({"potion": "P_POTION", "food": "P_FOOD", "redraw": "P_REDRAW"}[ware]))

    def _cut(self, cost):
        cut = self.r["price"]
        if self.step == "PLACE":
            cut = 1.0 - (1.0 - cut) * (1.0 - n("CART_CUT"))
        return int(cost * (1.0 - cut) + 0.5)

    def room(self):
        """How many potions more the band can carry: (THINGS) as many red bottles as the belt has room for."""
        return M.T.room(self.state) if M.D["THINGS"] else max(0, M.K["POTIONS_MAX"] - self.state["potions"])

    def sells(self, ware):
        """Can the band buy this now? None, or why not."""
        if self.step != "NIGHT" and not (self.step == "PLACE" and self.place["id"] == "trader"):
            return "no trader here"
        if self.r["gold"] < self.price(ware):
            return "not enough gold"
        if ware == "potion" and self.room() <= 0 or ware == "food" and self.state["food"] >= M.D["FOOD_MAX"]:
            return "the pack is full"
        return None

    def buy(self, ware):
        why = self.sells(ware)
        if why:
            raise ValueError("%s: %s" % (ware, why))
        cost = self.price(ware)
        self.r["gold"] -= cost
        if ware == "redraw":
            self.r["redraws"] += 1
        else:
            self.state[{"potion": "potions", "food": "food"}[ware]] += 1
        say("  buys a %s for %d", ware, cost)

    def drink(self, seat):
        """A potion between fights: POTION of the member's health, if it stands."""
        p = self.party[seat]
        if self.state["potions"] <= 0 or p.hp <= 0:
            raise ValueError("nothing to drink")
        self.state["potions"] -= 1
        p.hp = min(p.max_hp, p.hp + int(M.K["POTION"] * p.max_hp + 0.5))
        say("  %s drinks (%d/%d)", p.name, p.hp, p.max_hp)

    # ---- a fork

    def _deal(self):
        """The ways of a fork: two or three (one more for a word), never two of a kind. Everything behind each is drawn now; what
        is shown of it is shown()'s."""
        r = self.r
        count = int(n("WAYS%d" % self.land()))
        if r["ways"] > 0:
            r["ways"] -= 1
            count += 1
        kinds = [k for k in KINDS if k != "event" or self._events_left()]
        self.ways = []
        for _ in range(min(count, len(kinds))):
            left = [k for k in kinds if k not in [w["kind"] for w in self.ways]]
            k = left[self.rng.pick([n("D_" + x.upper()) + n("PITY") * (r["pity"][x] or 0) for x in left])]
            self.ways.append(self._way(k))
        on = [w["kind"] for w in self.ways]
        for k in KINDS:
            if k in on:
                r["pity"][k] = None
            elif r["pity"][k] is not None:
                r["pity"][k] += 1
        self.shown = r["today"]["shown"] or r["shown"] > 0 or self.base.shown()     # a scout's or a tower's word: all that stands behind them
        if r["shown"] > 0:
            r["shown"] -= 1
        self.mins += n("T_FORK")
        self.step = "FORK"
        if M.NOTE:
            say("  fork%s: %s", " (all shown)" if self.shown else "", " | ".join(self.way_told(w) for w in self.ways))

    def _way(self, kind):
        w = dict(kind=kind, pay=None, find=None, foes=None, doing=None, id=None)
        if kind == "fight":
            pays = [p for p in PAYS if p != "lesson" or any(self.learnable(s) for s in self.heroes())]
            w["pay"] = pays[self.rng.pick([n("X_" + p.upper()) for p in pays])]
        if kind in ("fight", "elite"):
            w["foes"] = self._harder(M.encounter(self.stage(), self.rng, self.scale, self.rooms))
            if kind == "elite":
                M.affix(w["foes"], self.rng)
                w["find"] = self._find()
            self.base.pack_made(w["foes"])
            w["doing"] = self._doing()
        elif kind == "place":
            w["id"] = self._which_place()
        elif kind == "event":
            w["id"] = self._which_event()
        return w

    def way_told(self, w):
        if w["foes"] is None:
            return w["kind"] + (" " + w["id"] if w["id"] else "")
        return "%s (%s): %s, %s" % (w["kind"], w["pay"] or w["find"], ", ".join(
            "%s%s" % (f.name, " (%s)" % f.affix if f.affix else "") for f in w["foes"]), w["doing"])

    def take(self, i):
        """One of the ways: what stands behind it comes into sight."""
        if self.step != "FORK":
            raise ValueError("no fork here")
        w = self.ways[i]
        if w["kind"] in ("fight", "elite"):
            self.ahead = self._pack(w["kind"], w["foes"], w["doing"], w["pay"], w["find"])
        else:
            self.ahead = dict(kind=w["kind"], id=w["id"])
        self.ways = None
        self.step = "WALK"
        if M.NOTE:
            say("  takes way %d: %s", i + 1, self.told(self.ahead))

    # ---- a place

    def _filled(self, words):
        """A thing's words, each find drawn."""
        return [dict(w, id=self._find()) if w["do"] == "find" else w for w in words]

    def _enter(self, pid):
        p = PLACE[pid]
        self.r["places"].append(pid)
        things = [dict(id=t["id"], open=False, dug=0, holds=self._filled(t["holds"])) for t in p["things"]]
        box = self._filled(p["box"])
        st = self.stage()
        foes = self._harder([M.foe(p["foes"][self.rng.pick([1] * len(p["foes"]))], st, self.scale) for _ in range(3 if st["act"] == 1 else 4)])
        self.base.pack_made(foes)
        self.place = dict(id=pid, meter=0, swings=p.get("swings", 0), long=None, things=things, box=box, foes=foes)
        self.mins += n("T_PLACE")
        self.step = "PLACE"
        if M.NOTE:
            say("  %s: %s | %s", pid, ", ".join("%s %s" % (t["id"], self.words_told(t["holds"])) for t in things),
                ", ".join("%s %d" % (f.name, f.max_hp) for f in foes))

    def words_told(self, words):
        """Words, for the log: "gold 30+hurt 10% roller"."""
        out = []
        for w in words:
            t = w["do"]
            for key in ("id", "n", "name", "s"):
                t += " %s" % w[key] if key in w else ""
            t += " %d%%" % int(100 * w["share"] + (0.5 if w["share"] > 0 else -0.5)) if "share" in w else ""
            out.append(t + (" " + w["who"] if "who" in w else ""))
        return "+".join(out) or "nothing"

    def thing(self, tid):
        return next(t for t in self.place["things"] if t["id"] == tid)

    def _heard(self, why):
        """One noise more (the roof's answer, in the mine; a wrong note). True when it was the last one: they are up, and act first; or
        what was followed is gone, and the band may only go."""
        pl, book = self.place, PLACE[self.place["id"]]
        pl["meter"] += 1
        say("    %s: %s %d of %d", why, book["meter"], pl["meter"], book["at"])
        if pl["meter"] < book["at"]:
            return False
        if not book.get("gone"):
            self._place_fight("caught")
        return True

    def way_up(self, long):
        """The ruin's two ways: the short one, or the long one, which makes the band late at its fire."""
        self.place["long"] = bool(long)
        if long:
            self.r["late"] = True
        say("    the %s way up", "long" if long else "short")

    def slip(self, seat):
        """A careless step in the camp; a fall from the ruin (FALL of the climber's health); a wrong note; the fox lost. It is heard."""
        if self.place["id"] == "ruin":
            p = self.party[seat]
            p.hp = max(1, p.hp - int(n("FALL") * p.max_hp + 0.5))
            say("    %s falls (%d/%d)", p.name, p.hp, p.max_hp)
        return self._heard(PLACE[self.place["id"]].get("slips", "a fall" if self.place["id"] == "ruin" else "a careless step"))

    def touch(self, tid, seat):
        """A hero puts a hand on a thing: a chest is opened, a seam is struck once, a ledge is reached, a tune is sung back, a hole of the
        fox's is come to, a den is gone into, a ware is bought, a shrine is knelt at or robbed."""
        pl = self.place
        if self.step != "PLACE":
            raise ValueError("no place here")
        if pl["id"] == "trader":
            self.buy(tid)
            return
        if pl["id"] == "shrine":
            self._shrine(tid)
            return
        t, book = self.thing(tid), PLACE[pl["id"]]
        if t["open"]:
            raise ValueError("%s is empty" % tid)
        name = self.party[seat].name
        if pl["id"] == "camp":
            dice = [M.d20(self.rng)] + ([M.d20(self.rng)] if name in book["light"] else [])
            die = max(dice)
            say("    %s opens %s: rolls %s", name, tid, "/".join(str(x) for x in dice))
            self._opened(t)
            if die < n("QUIET"):
                self._heard("the lid")
        elif pl["id"] == "seam":
            if pl["swings"] <= 0:
                raise ValueError("no swing is left")
            pl["swings"] -= 1
            die = M.d20(self.rng)
            if die <= n("ROOF"):
                say("    %s strikes %s: rolls %d", name, tid, die)
                p = self.party[seat]
                if not self._heard("the roof"):
                    p.hp = max(1, p.hp - int(n("STONES") * p.max_hp + 0.5))
                    say("    stones on %s (%d/%d)", name, p.hp, p.max_hp)
                return
            t["dug"] += (2 if name in book["strong"] else 1) + (1 if die >= n("RICH") else 0)
            need = next(x["need"] for x in book["things"] if x["id"] == tid)
            say("    %s strikes %s: rolls %d, %d of %d", name, tid, die, min(t["dug"], need), need)
            if t["dug"] >= need:
                self._opened(t)
        else:
            if pl["id"] == "ruin" and pl["long"] is None:
                raise ValueError("no way up was chosen")
            if pl["meter"] >= book["at"]:
                raise ValueError("there is nobody left to follow")
            below = [x for x in pl["things"][:pl["things"].index(t)] if not x["open"]]
            if below:
                raise ValueError("%s is higher than %s" % (tid, below[0]["id"]))
            if next(x for x in book["things"] if x["id"] == tid).get("den"):        # somebody lives there, and is awake
                say("    %s goes into %s", name, tid)
                self._place_fight("seen", None, t["holds"], [pl["things"].index(t)])
                return
            self._opened(t)

    def _opened(self, t):
        t["open"] = True
        say("    %s: %s", t["id"], self.words_told(t["holds"]))
        self.base.finds(self.place["id"], self.place["things"].index(t))
        for w in t["holds"]:
            self.word(w)

    def _shrine(self, tid):
        """One of two: kneel (SHRINE of each member's health) or take the bowl's gold (and the road gains BOWL_DIE dice)."""
        if self.place["over"]:
            raise ValueError("the shrine is silent")
        self.place["over"] = True
        self.place["done"].append(tid)
        if tid == "kneel":
            self.word({"do": "heal", "share": n("SHRINE"), "who": "each"})
        else:
            self.word({"do": "gold", "n": int(n("BOWL"))})
            self.word({"do": "dice", "n": int(n("BOWL_DIE"))})
        if M.NOTE:
            say("  shrine: %s | %s", tid, self.health())

    def leave(self):
        """Out, with what was taken."""
        if self.step != "PLACE":
            raise ValueError("no place here")
        if self.place["id"] == "trader":
            self.r["price"] = 0.0
            if M.D["THINGS"]:
                self.r["stall"] = None
        say("  leaves")
        self._passed()

    def strikes(self):
        """May the band strike first here? In a place with enemies one can come up to; in the ruin only from the top."""
        pl = self.place
        return self.step == "PLACE" and pl.get("foes") is not None and PLACE[pl["id"]].get("strike", True) and (pl["id"] != "ruin" or self.thing("top")["open"])

    def strike(self, struck=None):
        """The band strikes the place's enemies first: they start as an unseen pack does."""
        if not self.strikes():
            raise ValueError("nobody to strike here")
        self._place_fight("ambush", struck)

    def _place_fight(self, met, struck=None, den=(), stuff=()):
        """A place's enemies, up or struck: a fight that pays as any, and what is left there besides: the chests of a camp that
        nobody guards any more, the box of a mine or a ruin, what lies in a den."""
        pl = self.place
        left = [w for t in pl["things"] if not t["open"] for w in t["holds"]] if pl["id"] == "camp" else []
        if pl["id"] == "camp":
            stuff = [i for i, t in enumerate(pl["things"]) if not t["open"]]
        self._fight(dict(kind="place", foes=pl["foes"], doing=None, pay=None, find=None, unseen=False, caught=False, weak=False,
                         spoils=left + list(den) + pl["box"], stuff=self.base.find(pl["id"], stuff)), self.base.met(met), struck)

    # ---- an event

    def open_answers(self):
        """The answers the band can take: what each pays and what it must hold, it holds."""
        return [i for i, a in enumerate(EVENTS[self.event]["answers"]) if all(
            (self.r["gold"] if x == "gold" else self.state["food"]) >= v for k in ("pay", "hold") for x, v in a.get(k, {}).items())]

    def helped(self, a, roller):
        """May another hero help this roller? Only one who does not fit: two dice and the d4 never stack."""
        return not M.ev_fits(self.party[roller], a["check"].get("fits", []))

    def answer(self, i, roller=None, helper=None):
        """An answer: what it pays; then its words, or its check: the die read as a blow is, and that degree's words."""
        if self.step != "EVENT" or i not in self.open_answers():
            raise ValueError("no such answer here")
        e = EVENTS[self.event]
        a = e["answers"][i]
        for x, v in a.get("pay", {}).items():
            self.word({"do": x, "n": -v})
        if "check" not in a:
            say("  %s: %s -> %s", e["id"], a["id"], self.words_told(a["do"]))
            words, deg = a["do"], None
        else:
            c = a["check"]
            if helper is not None and (not self.helped(a, roller) or helper == roller or self.party[helper].hp <= 0):
                raise ValueError("no help here")
            two = M.ev_fits(self.party[roller], c.get("fits", []))
            their = M.d20(self.rng) if c.get("opposed") else None
            dice = [M.d20(self.rng)] + ([M.d20(self.rng)] if two else [])
            small = 1 + int(self.rng.unit() * n("HELP")) if helper is not None else 0
            need = their if their is not None else c["dc"] - M.D["BONUS"]
            deg = M.check_degree(dice, small, need, M.crit_from(self.party[roller]), False)[0]
            words = a[M.DEG[deg]]
            say("  %s: %s, %s rolls %s%s, needs %d: %s -> %s", e["id"], a["id"], self.party[roller].name, "/".join(str(x) for x in dice),
                " +%d (%s)" % (small, self.party[helper].name) if helper is not None else "", need, M.DEG[deg], self.words_told(words))
        for w in words:
            self.word(w, roller, helper if deg is not None and deg <= M.GRAZE else None)
        self._passed()

    # ---- the words of finds, chests and events

    def word(self, w, seat=None, helper=None):
        """One word, done. who: each (every standing member) or roller (and the helper, for a cost)."""
        d, r, state = w["do"], self.r, self.state
        cost = d in ("hurt", "status") or d == "mana" and w["share"] < 0
        if w.get("who") == "each":
            seats = [s for s, p in enumerate(self.party) if p.hp > 0]
        else:
            seats = [s for s in (seat, helper if cost else None) if s is not None and self.party[s].hp > 0]
        if d == "gold":
            r["gold"] = max(0, r["gold"] + w["n"])
        elif d == "food":
            state["food"] = max(0, min(int(M.D["FOOD_MAX"]), state["food"] + w["n"]))
        elif d == "potion":
            room = self.room()
            state["potions"] += min(room, w["n"])
            if M.D["THINGS"] and w["n"] > room:     # a belt that is full: the bottle is worth what any old thing is
                r["gold"] += int(n("OLD")) * (w["n"] - room)
                say("    the belt is full: gold +%d", int(n("OLD")) * (w["n"] - room))
        elif d == "find":
            fid = w.get("id") or self._find()
            say("    a find: %s", fid)
            for x in FIND[fid]["do"]:
                self.word(x)
        elif d == "view":
            r["unseen"] = True
            r["shown"] += 1
        elif d == "heal":
            for s in seats:
                p = self.party[s]
                p.hp = min(p.max_hp, p.hp + int(w["share"] * p.max_hp + 0.5))
        elif d == "hurt":
            for s in seats:
                p = self.party[s]
                p.hp = max(1, p.hp - int(w["share"] * p.max_hp + 0.5))
        elif d == "flip":
            for s in seats:
                if self.party[s].hero:
                    self.party[s].flips += w["n"]
        elif d == "dice":
            state["dice"] = max(0, state["dice"] + w["n"])
        elif d == "ways":
            r["ways"] += w["n"]
        elif d == "elite":
            r["elite"] += 1
        elif d in ("caught", "unseen", "late"):
            r[d] = True
        elif d == "join":
            r["join"].append(w["name"])
        elif d in ("mana", "edge", "status"):
            for s in seats:
                r["start"].append((d, s, w["share"] if d == "mana" else w.get("s")))
        elif d == "redraw":
            r["redraws"] += w["n"]
        elif d == "lesson":
            for _ in range(w["n"]):
                got = self.player.lesson(self)
                if got is None:                 # nobody holds a card with a next step: a potion instead
                    self.word({"do": "potion", "n": 1})
                else:
                    self._learn(*got)
        elif d == "price":
            r["price"] = max(r["price"], w["share"])
        elif d == "pay_or":
            if r["gold"] >= w["n"]:
                r["gold"] -= w["n"]
            else:
                for x in w["else"]:
                    self.word(x, seat, helper)


# ---- the simulated player
#
# It weighs everything in one unit: 1 is the band's whole health. The worths (W_), costs (C_) and habits (S_) are RD's. They
# began as guesses; some were changed on Dec 21 (c2ab8e7) with JourneySim's gift= and today's cards, and no table of it is left. Sums are
# plain running sums in the order written, and the first of equals wins, so that the Java's test player chooses alike.

def left_today(j):
    """Stops still to come after this one before the next dusk."""
    here, k = j.at % len(LAND), 0
    day = LAND[here]["day"]
    if LAND[here]["stop"] == "boss":        # a feast mends everyone, and the next land's first day is still tomorrow's
        return 0
    while here + k + 1 < len(LAND) and LAND[here + k + 1]["day"] == day:
        k += 1
    return k


def day_worth(j):
    """How much of a share of health lost or mended now is still felt: a dusk mends half of what is lost before it."""
    return n("DAY%d" % min(2, left_today(j)))


def part(j, seat):
    """A member's share of the band's whole health."""
    whole = 0
    for p in j.party:
        whole += p.max_hp
    return j.party[seat].max_hp / float(whole)


def lacks(p):
    return 1.0 - p.hp / float(p.max_hp)


def wants(j):
    """The gold its shopping list costs at a camp now: potions up to S_POTIONS, a food under S_FOOD, a redraw if it has none."""
    g = 0.0
    g += max(0, min(int(n("S_POTIONS")) - j.state["potions"], j.room() if M.D["THINGS"] else 99)) * n("P_POTION")
    g += n("P_FOOD") if j.state["food"] < n("S_FOOD") else 0.0
    g += n("P_REDRAW") if j.r["redraws"] < 1 else 0.0
    return g


def gold_worth(j, amount):
    """Gold is worth what it can still buy (W_GOLD each up to wants()), and little beyond (W_IDLE)."""
    if amount >= 0:
        used = min(amount, max(0.0, wants(j) - j.r["gold"]))
        return n("W_GOLD") * used + n("W_IDLE") * (amount - used)
    lost = min(-amount, j.r["gold"])
    idle = min(lost, max(0.0, j.r["gold"] - wants(j)))
    return -(n("W_IDLE") * idle + n("W_GOLD") * (lost - idle))


def step_worth(j):
    """A card's next step: worth more the longer the run still is."""
    return n("W_STEP") * (1.0 - j.at / float(LANDS * len(LAND)))


def find_worth(j, fid=None):
    if fid:
        return words_worth(j, FIND[fid]["do"])
    v = tot = 0.0
    for f in BOOK["finds"]:
        v += f["w"] * words_worth(j, f["do"])
        tot += f["w"]
    return v / tot


def words_worth(j, words, seat=None, helper=None):
    """What a list of words is worth to it now."""
    v = 0.0
    food, pots = j.state["food"], j.state["potions"]
    up = [s for s, p in enumerate(j.party) if p.hp > 0]
    for w in words:
        d = w["do"]
        cost = d in ("hurt", "status") or d == "mana" and w["share"] < 0
        to = up if w.get("who") == "each" else [s for s in (seat, helper if cost else None) if s is not None and j.party[s].hp > 0]
        if d == "gold":
            v += gold_worth(j, w["n"])
        elif d == "food":
            if w["n"] > 0:
                v += n("W_FOOD") if food < n("S_FOOD") else n("W_SPARE") if food < M.D["FOOD_MAX"] else 0.0
                food += 1
            elif food > 0:
                food -= 1
                v -= n("W_FOOD") if food < n("S_FOOD") else n("W_SPARE")
        elif d == "potion":
            for _ in range(w["n"]):
                if M.D["THINGS"] and pots >= M.T.most(j.state):         # a full belt: it comes as gold
                    v += gold_worth(j, n("OLD"))
                    continue
                v += n("W_POTION") if pots < n("S_POTIONS") else n("W_SPARE") if pots < M.K["POTIONS_MAX"] else 0.0
                pots += 1
        elif d == "find":
            v += find_worth(j, w.get("id"))
        elif d == "view":
            v += n("W_UNSEEN") + n("W_SHOWN")
        elif d == "heal":
            for s in to:
                v += day_worth(j) * min(w["share"], lacks(j.party[s])) * part(j, s)
        elif d == "hurt":
            for s in to:
                v -= day_worth(j) * w["share"] * part(j, s)
        elif d == "mana":
            for s in to:
                v += n("W_MANA") * (w["share"] / 0.25) / len(j.party)
        elif d == "flip":
            for s in to:
                v += n("W_FLIP") * w["n"] if j.party[s].hero else 0.0
        elif d == "dice":
            v -= n("W_DIE") * (w["n"] if w["n"] > 0 else -min(-w["n"], j.state["dice"]))
        elif d == "ways":
            v += n("W_WAY") * w["n"]
        elif d == "caught":
            v -= n("W_CAUGHT")
        elif d == "unseen":
            v += n("W_UNSEEN")
        elif d == "elite":
            v -= n("W_ELITE")
        elif d == "join":
            v -= n("W_JOIN")
        elif d == "edge":
            for s in to:
                v += n("W_EDGE")
        elif d == "status":
            for s in to:
                v -= n("W_STATUS")
        elif d == "redraw":
            v += n("W_REDRAW") * w["n"]
        elif d == "lesson":
            v += step_worth(j) if any(j.learnable(s) for s in j.heroes()) else n("W_POTION")
        elif d == "price":
            v += w["share"] * n("W_GOLD") * min(j.r["gold"], wants(j))
        elif d == "late":
            v -= late_cost(j)
        elif d == "pay_or":
            v += gold_worth(j, -w["n"]) if j.r["gold"] >= w["n"] else words_worth(j, w["else"], seat, helper)
    return v


def late_cost(j):
    """What a late fire costs: the part of the health lost by then that dusk will not mend."""
    lack = 0.0
    for s, p in enumerate(j.party):
        lack += lacks(p) * part(j, s)
    return (n("DUSK") - n("LATE")) * min(1.0, lack + 0.15 * left_today(j))


# ---- what a fight costs it

def risk(j, cost):
    """What going into a fight of this cost risks: nothing while the band would keep R_FROM of its health, more and more under it."""
    return n("R_LOSS") * max(0.0, n("R_FROM") - (M.share(j.party) - cost))


def fight_cost(j, kind, met):
    """The health a fight takes, as a share of the band's whole: its kind's mean, by how it is met (measured, Dec 21; within a kind the
    pack's weight says nothing about it); what it is worth to keep that health today; and the risk of losing."""
    c = n("C_ELITE") if kind == "elite" else n("C_FIGHT")
    met = j.base.met(met)
    c *= n("M_AMBUSH") if met == "ambush" else n("M_CAUGHT") if met == "caught" else 1.0
    return c * day_worth(j) + risk(j, c)


def creep_odds(doing):
    for d in BOOK["doings"]:
        if d["id"] == doing:
            return d["creep"]
    v = tot = 0.0                           # not seen yet: the mean of what they may be doing
    for d in BOOK["doings"]:
        v += d["w"] * d["creep"]
        tot += d["w"]
    return v / tot


def met_cost(j, kind, doing=None, scatter=None):
    """(what a pack costs it if it creeps up, if it walks up). scatter: what a weak pack that runs pays."""
    p = creep_odds(doing)
    seen, caught = fight_cost(j, kind, "seen"), fight_cost(j, kind, "caught")
    unseen = fight_cost(j, kind, "ambush") if scatter is None else -scatter
    return p * unseen + (1.0 - p) * (n("S_SPOT") * caught + (1.0 - n("S_SPOT")) * seen), seen


# ---- its hands: potions, a pack in sight, a fork

def drinks(j):
    """By day, before it walks on: the weakest under DRINK_BELOW drinks while more than DRINK_KEEP potions are left."""
    while j.state["potions"] > M.K["DRINK_KEEP"]:
        up = [s for s, p in enumerate(j.party) if p.hp > 0]
        s = min(up, key=lambda s: (j.party[s].hp / float(j.party[s].max_hp), s))
        if j.party[s].hp >= M.K["DRINK_BELOW"] * j.party[s].max_hp:
            break
        j.drink(s)


def first_blow(j, foes):
    """Whom an unseen band strikes: the enemy whose blows are hardest, the first of equals; the blow is the first standing hero's."""
    best = 0
    for i, f in enumerate(foes):
        if max(f.power, f.magic) > max(foes[best].power, foes[best].magic):
            best = i
    return best, next(s for s, p in enumerate(j.party) if p.hp > 0)


def meet(j):
    """How it meets what is in sight. It creeps up when that is worth more than walking up, and its feet decide: one unit for
    unseen (the doing's creep), then one for caught (S_SPOT)."""
    a = j.ahead
    if a["kind"] not in PACKS:
        return ("seen", None)
    may = j.may()
    if may == ("caught",):
        return ("caught", None)
    if a["unseen"]:
        return ("ambush", first_blow(j, a["foes"]))
    if "ambush" not in may:
        return ("seen", None)
    creep, walk = met_cost(j, a["kind"], a["doing"],
                           gold_worth(j, n("SCATTER_PAY") * n("PAY_FIGHT")) - gold_worth(j, n("PAY_FIGHT")) if a["weak"] else None)
    if creep >= walk:
        return ("seen", None)
    if j.rng.unit() < creep_odds(a["doing"]):
        return ("ambush", first_blow(j, a["foes"]))
    return ("caught" if j.rng.unit() < n("S_SPOT") else "seen", None)


def way_worth(j, w):
    """What a way is worth to it: what it pays less what it costs. Without a scout it knows the kind, a fight's pay and a place's
    name; with one also who stands there, an elite's find and which event."""
    k = w["kind"]
    if k in ("fight", "elite"):
        if k == "fight":
            v = gold_worth(j, n("PAY_FIGHT")) + words_worth(j, [{"do": w["pay"], "n": int(n("N_" + w["pay"].upper()))}])
        else:
            v = gold_worth(j, n("PAY_ELITE")) + find_worth(j, w["find"] if j.shown else None)
            if n("E_LESSON"):
                v += words_worth(j, [{"do": "lesson", "n": int(n("E_LESSON"))}])
        creep, walk = met_cost(j, k, w["doing"] if j.shown else None)
        return v - min(creep, walk)
    if k == "place":
        return place_worth(j, w["id"])
    if k == "event":
        return event_worth(j, w["id"]) if j.shown else mean_event(j)
    if k == "trader":
        return cart_worth(j)
    return max(shrine_worth(j, "kneel"), shrine_worth(j, "bowl"))


def pick_way(j):
    ws = [way_worth(j, w) for w in j.ways]
    if M.NOTE:
        say("    worth %s", " ".join("%.3f" % (round(x, 3) + 0.0) for x in ws))
    return ws.index(max(ws))


# ---- in a place

def cart_worth(j):
    """What the cart saves on what it would buy, with the gold at hand."""
    cut = 1.0 - (1.0 - j.r["price"]) * (1.0 - n("CART_CUT"))
    gold, v = float(j.r["gold"]), 0.0
    for ware, key, many in (("potion", "P_POTION", max(0, min(int(n("S_POTIONS")) - j.state["potions"], j.room() if M.D["THINGS"] else 99))),
                            ("food", "P_FOOD", 1 if j.state["food"] < n("S_FOOD") else 0), ("redraw", "P_REDRAW", 1 if j.r["redraws"] < 1 else 0)):
        for _ in range(many):
            cost = int(n(key) * (1.0 - cut) + 0.5)
            if gold >= cost:
                gold -= cost
                v += (n(key) - cost) * n("W_GOLD")
    return v


def shrine_worth(j, tid):
    if tid == "kneel":
        return words_worth(j, [{"do": "heal", "share": n("SHRINE"), "who": "each"}])
    return words_worth(j, [{"do": "gold", "n": int(n("BOWL"))}, {"do": "dice", "n": int(n("BOWL_DIE"))}])


def digger(j):
    """Who swings the pick: a strong hero (the healthiest of them), else the healthiest."""
    best = None
    for s in j.heroes():
        p = j.party[s]
        if p.hp <= 0:
            continue
        key = (1 if p.name in PLACE["seam"]["strong"] else 0, p.hp / float(p.max_hp))
        if best is None or key > best[0]:
            best = (key, s)
    return best[1]


def climber(j, pid):
    """Who goes in front: a light-footed hero if one stands, else the healthiest."""
    best = None
    for s in j.heroes():
        p = j.party[s]
        if p.hp <= 0:
            continue
        key = (1 if p.name in PLACE[pid]["light"] else 0, p.hp / float(p.max_hp))
        if best is None or key > best[0]:
            best = (key, s)
    return best[1]


class Plan:
    """What a place is worth to it from any point on, worked out once: at each point the best of going, striking first and
    one thing more. It knows what the book says each thing holds, never which find lies in it, and sees the enemies inside."""

    def __init__(self, j, pid, place=None):
        self.j, self.pid, self.book = j, pid, PLACE[pid]
        self.things = self.book["things"]
        self.gains = [words_worth(j, t["holds"]) for t in self.things]
        self.memo = {}
        base = gold_worth(j, n("PAY_FIGHT")) + words_worth(j, self.book["box"])
        self.first = base - fight_cost(j, "fight", "ambush")
        self.seen = base - fight_cost(j, "fight", "seen")
        self.caught = base - fight_cost(j, "fight", "caught")
        self.hand = climber(j, pid) if pid != "seam" else digger(j)
        self.name = j.party[self.hand].name

    def rest(self, i):
        v = 0.0                             # the chests from the i-th on
        for g in self.gains[i:]:
            v += g
        return v

    # the camp: i chests opened (in their order), m noises heard
    def camp(self, i, m):
        if (i, m) not in self.memo:
            self.memo[(i, m)] = max([x for x in self.camp_ways(i, m)])
        return self.memo[(i, m)]

    def camp_ways(self, i, m):
        """(go, strike first, open the next)."""
        strike = self.first + self.rest(i)
        if i >= len(self.things):
            return 0.0, strike, -9.0
        lid = (n("QUIET") - 1.0) / 20.0
        if self.name in self.book["light"]:
            lid = lid * lid
        slip = self.book["things"][i]["slip"]

        def opened(m):
            up = self.caught + self.rest(i + 1) if m + 1 >= self.book["at"] else self.camp(i + 1, m + 1)
            return self.gains[i] + lid * up + (1.0 - lid) * self.camp(i + 1, m)
        slipped = self.caught + self.rest(i) if m + 1 >= self.book["at"] else opened(m + 1)
        return 0.0, strike, slip * slipped + (1.0 - slip) * opened(m)

    # the seam: swings left, the roof's answers, what each seam has given (a freed one stands at its need)
    def seam(self, k, m, dug):
        if (k, m, dug) not in self.memo:
            self.memo[(k, m, dug)] = max(self.seam_ways(k, m, dug))
        return self.memo[(k, m, dug)]

    def seam_ways(self, k, m, dug):
        """(go, strike first, one swing at each seam)."""
        out = [0.0, self.first]
        gives = 2 if self.name in self.book["strong"] else 1
        roof, rich = n("ROOF") / 20.0, (21.0 - n("RICH")) / 20.0
        for i, t in enumerate(self.book["things"]):
            if k <= 0 or dug[i] >= t["need"]:
                out.append(-9.0)
                continue

            def struck(more):
                d = min(t["need"], dug[i] + more)
                got = self.gains[i] if d >= t["need"] else 0.0
                return got + self.seam(k - 1, m, dug[:i] + (d,) + dug[i + 1:])
            stones = n("STONES") * part(self.j, self.hand) * day_worth(self.j)
            bad = self.caught if m + 1 >= self.book["at"] else self.seam(k - 1, m + 1, dug) - stones
            out.append(roof * bad + (1.0 - roof - rich) * struck(gives) + rich * struck(gives + 1))
        return out

    # the ruin: i things reached, m noises, the way's odds of a fall
    def ruin(self, i, m, fall):
        if (i, m, fall) not in self.memo:
            self.memo[(i, m, fall)] = max(self.ruin_ways(i, m, fall))
        return self.memo[(i, m, fall)]

    def ruin_ways(self, i, m, fall):
        """(go, strike first, climb on)."""
        if i >= len(self.things):
            return 0.0, self.first, -9.0
        hurt = n("FALL") * part(self.j, self.hand) * day_worth(self.j)
        fell = self.caught if m + 1 >= self.book["at"] else self.ruin(i, m + 1, fall)
        return 0.0, -9.0, fall * (fell - hurt) + (1.0 - fall) * (self.gains[i] + self.ruin(i + 1, m, fall))

    # the stones, the fox: i tunes sung back (legs run), m slips
    def on(self, i, m):
        if (i, m) not in self.memo:
            self.memo[(i, m)] = max(self.on_ways(i, m))
        return self.memo[(i, m)]

    def on_ways(self, i, m):
        """(go, nobody to strike, one more)."""
        if i >= len(self.things) or m >= self.book["at"]:
            return 0.0, -9.0, -9.0
        t = self.things[i]
        well = self.seen + self.gains[i] if t.get("den") else self.gains[i] + self.on(i + 1, m)
        badly = self.on(i, m + 1) if m + 1 < self.book["at"] or self.book.get("gone") else self.caught
        return 0.0, -9.0, t["slip"] * badly + (1.0 - t["slip"]) * well

    def start(self):
        """What the whole place is worth as it is entered."""
        if self.pid == "camp":
            return self.camp(0, 0)
        if self.pid == "seam":
            return self.seam(self.book["swings"], 0, (0,) * len(self.things))
        if self.pid != "ruin":
            return self.on(0, 0)
        return max(self.ruin(0, 0, n("SHORT")), self.ruin(0, 0, n("LONG")) - late_cost(self.j))


def place_worth(j, pid):
    return Plan(j, pid).start()


def in_place(j):
    """One stay in a place, thing by thing, by its plan; a slip is its feet's (one unit before each chest, each climb, each tune, each leg)."""
    pl = j.place
    if pl["id"] == "trader":
        shop(j)
        j.leave()
        return
    if pl["id"] == "shrine":
        j.touch("kneel" if shrine_worth(j, "kneel") >= shrine_worth(j, "bowl") else "bowl", 0)
        j.leave()
        return
    plan = Plan(j, pl["id"], pl)
    book, hand = plan.book, plan.hand
    if pl["id"] == "ruin":
        short, long = plan.ruin(0, 0, n("SHORT")), plan.ruin(0, 0, n("LONG")) - late_cost(j)
        j.way_up(long > short)
        fall = n("LONG") if long > short else n("SHORT")
    while j.step == "PLACE" and j.place is pl:
        if pl["id"] == "camp":
            i = [t["open"] for t in pl["things"]].count(True)
            ways = plan.camp_ways(i, pl["meter"])
        elif pl["id"] == "seam":
            ways = plan.seam_ways(pl["swings"], pl["meter"], tuple(min(t["dug"], b["need"]) for t, b in zip(pl["things"], book["things"])))
        else:
            i = [t["open"] for t in pl["things"]].count(True)
            ways = plan.ruin_ways(i, pl["meter"], fall) if pl["id"] == "ruin" else plan.on_ways(i, pl["meter"])
        k = list(ways).index(max(ways))
        if k == 0:
            j.leave()
        elif k == 1:
            j.strike(first_blow(j, pl["foes"]))
        elif pl["id"] == "camp":
            if j.rng.unit() < book["things"][i]["slip"] and j.slip(hand):
                continue
            j.touch(pl["things"][i]["id"], hand)
        elif pl["id"] == "seam":
            j.touch(pl["things"][k - 2]["id"], hand)
        elif j.rng.unit() < (fall if pl["id"] == "ruin" else book["things"][i]["slip"]):
            j.slip(hand)
        else:
            j.touch(pl["things"][i]["id"], hand)


# ---- an event

def answer_plan(j, a):
    """(worth, roller, helper) of an answer: with a check, the sum over the four degrees of each one's chance times its words'
    worth, rolled by whom rules_d20.ev_roller names, helped when the rules allow it and it is worth more."""
    pay = 0.0
    for x, v in a.get("pay", {}).items():
        pay += words_worth(j, [{"do": x, "n": -v}])
    if "check" not in a:
        return pay + words_worth(j, a["do"]), None, None
    c = a["check"]
    r = M.ev_roller(j.party, c.get("fits", []))
    two = M.ev_fits(j.party[r], c.get("fits", []))
    h = M.ev_helper(j.party, r) if j.helped(a, r) else None
    frm, best = M.crit_from(j.party[r]), None
    for helper in ((None, h) if h is not None else (None,)):
        ch = chances(c, two, helper is not None, frm)
        v = 0.0
        for p, g in zip(ch, ("crit", "hit", "graze", "miss")):
            v += p * words_worth(j, a[g], r, helper if g in ("graze", "miss") else None)
        if best is None or v > best[0]:
            best = (v, r, helper)
    return (pay + best[0],) + best[1:]


def chances(c, two, helped, frm):
    """The odds of a check: a crit, a hit, a graze, a miss, no flip. Opposed: the mean over the twenty faces of the other side."""
    if not c.get("opposed"):
        return M.check_chances(c["dc"] - M.D["BONUS"], two, helped, frm, False)
    out = [0.0, 0.0, 0.0, 0.0]
    for t in range(1, 21):
        ch = M.check_chances(t, two, helped, frm, False)
        for i in range(4):
            out[i] += ch[i]
    return tuple(x / 20.0 for x in out)


def can_pay(j, a):
    return all((j.r["gold"] if x == "gold" else j.state["food"]) >= v for k in ("pay", "hold") for x, v in a.get(k, {}).items())


def event_worth(j, eid):
    best = None
    for a in EVENTS[eid]["answers"]:
        if can_pay(j, a):
            v = answer_plan(j, a)[0]
            if best is None or v > best:
                best = v
    return best


def mean_event(j):
    left, v = j._events_left(), 0.0
    for e in left:
        v += event_worth(j, e)
    return v / len(left)


def pick_answer(j):
    """The answer worth the most among those it can take, the first of equals: (answer, roller, helper)."""
    best = None
    for i in j.open_answers():
        v, r, h = answer_plan(j, EVENTS[j.event]["answers"][i])
        if best is None or v > best[0]:
            best = (v, i, r, h)
    return best[1:]


# ---- the cards: a lesson, a redraw

def next_card(j, seat):
    """The card this hero would take a step of: the one it holds with the greatest weight in its pick, the first of equals."""
    best = None
    for c in j.learnable(seat):
        w = (M.G.CARDS if M.D["GROWTH"] else M.CARDS)[c].get("w", 1)
        if best is None or w > best[0]:
            best = (w, c)
    return best


def lesson(j):
    """Who takes a step, and of which card: the greatest weight, the first seat of equals. None when nobody can."""
    best = None
    for s in j.heroes():
        c = next_card(j, s)
        if c is not None and (best is None or c[0] > best[0]):
            best = (c[0], s, c[1])
    return best and (best[1], best[2])


def redraws(j, seat, slots, took):
    """It draws again when the offer builds on nothing the hero held (rules_d20.builds_on_nothing)."""
    got = {c: r - (1 if c == took else 0) for c, r in j.state["cards"][seat].items()}
    p = j.party[seat]
    tags = {M.CARDS[c]["tag"] for c, r in got.items() if r} | ({M.SUB_TAG[p.style]} if p.style in M.SUB_TAG else set())
    return M.builds_on_nothing([M.CARDS[c] for c in slots], got, tags)


def looks_again(j, seat, slots):
    """(GROWTH) It turns an offer over when that builds on nothing: the hero holds a card, and none of these is a step more of one it
    holds, a knot, or of a tag it holds."""
    got = j.held(seat)
    tags = {M.G.CARDS[c].get("tag") for c in got}
    return bool(got) and not any(c in got or "needs" in M.G.CARDS[c] or M.G.CARDS[c].get("tag") in tags for c in slots)


# ---- the night

def shop(j):
    """At a trader: a food if it has none, potions up to S_POTIONS, a food under S_FOOD, a redraw if it has none; the rest is kept."""
    if j.state["food"] < 1 and j.sells("food") is None:
        j.buy("food")
    while j.state["potions"] < n("S_POTIONS") and j.sells("potion") is None:
        j.buy("potion")
    if j.state["food"] < n("S_FOOD") and j.sells("food") is None:
        j.buy("food")
    if j.r["redraws"] < 1 and j.at < LANDS * len(LAND) - len(LAND) // 2 and j.sells("redraw") is None:
        j.buy("redraw")
    while M.D["THINGS"] and j.r["stall"]:       # and of what else he has the one that is worth most beside what it costs, while one is worth its price
        best, v = None, 0.0
        for i, one in enumerate(j.r["stall"]):
            if j.sells_thing(i) is None:
                x = offer_worth(j, one, M.T.instead(j.state, one)) - j.cost(i) * n("W_GOLD")
                if x > v:
                    best, v = i, x
        if best is None:
            break
        j.buy_thing(best)


def thing_worth(j, name, seat, great=False):
    """(THINGS) What a thing is worth to it from here on, for whoever has it: its "w", measured from a journey's start (tools/things_d20.py; a charm's by the
    class that wears it), as much of it as the journey is still long; a bottle's, that of one use."""
    x = M.T.ITEMS[name]
    w = (x["great"] if great else x)["w"]
    w = w if not isinstance(w, dict) else w.get(j.party[seat].name, 0.0)
    return w if x["kind"] == "bottle" else w * (1.0 - j.at / float(LANDS * len(LAND)))


def offer_worth(j, one, old):
    """... beside what it takes the place of, which leaves a little gold; of a great one, beside the plain one its hero has."""
    v = thing_worth(j, one["id"], one["seat"], bool(one.get("great")))
    if one.get("great"):
        return v - thing_worth(j, one["id"], one["seat"])
    if old is None:
        return v
    kind = M.T.ITEMS[old]["kind"]
    return v - thing_worth(j, old, one["seat"], kind in (j.state["grown"].get(one["seat"], {}).get("great") or ())) + gold_worth(j, n("OLD"))


def pick_thing(j):
    """(THINGS) A chest is open: it takes the one worth most to it, the first of equals, or the gold for leaving it."""
    best, v = None, gold_worth(j, n("UNTOUCHED"))
    for i, (one, old) in enumerate(j.offered()):
        x = offer_worth(j, one, old)
        if x > v:
            best, v = i, x
    if best is None:
        j.go_without()
    else:
        j.take_thing(best)


def tomorrow(j):
    """(fights, forks) it reckons with until the next dusk: the table's, a fork a fight half the time, a place or an event a
    fight now and then."""
    fights, forks, at = 0.0, 0, j.at
    while at < LANDS * len(LAND):
        s = LAND[at % len(LAND)]
        fights += {"fight": 1.0, "mini": 1.0, "boss": 1.0, "fork": n("S_FORK"), "place": n("S_PLACE"), "scene": n("S_PLACE") / 2}[s["stop"]]
        forks += s["stop"] == "fork"
        at += 1
        if at < LANDS * len(LAND) and s["stop"] != "boss" and LAND[at % len(LAND)]["day"] != s["day"]:
            break
    return fights, forks


def task_worths(j):
    """What each thing is worth for each hero: {task: [one a seat]}, sleep first."""
    fights, forks = tomorrow(j)
    big = j.stop()["stop"] == "boss"
    out = {t: {} for t in ("sleep",) + TASKS}
    for s in j.heroes():
        p = j.party[s]
        mend = n("SLEEP") * lacks(p) * part(j, s)
        out["sleep"][s] = mend * (1.0 + n("W_LOW") * lacks(p)) + n("W_FLIP") * n("SLEEP_FLIP")
        out["cook"][s] = n("W_MEAL") - (n("W_FOOD") if j.state["food"] <= n("S_FOOD") else n("W_SPARE"))
        c = next_card(j, s)
        out["train"][s] = step_worth(j) * c[0] if c else -9.0
        out["sharpen"][s] = n("W_EDGE") * fights * len(j.heroes())
        out["scout"][s] = n("W_UNSEEN") + n("W_SHOWN") * forks
        out["watch"][s] = n("W_DIE") * (n("S_BOSS") if big else 1.0)
        out["talk"][s] = n("W_FLIP") * n("TALK") * fights + n("W_BOND")
    return out


def night_plan(j):
    """One thing for each hero so that the worths add up to the most: every way to send them is tried, in seat order, sleep
    first, then the tasks in their order, talk with each later hero in turn; the first of equals stands."""
    seats, w = list(j.night["free"]), task_worths(j)
    best = [None, None]

    def go(i, used, total, did):
        while i < len(seats) and any(a is not None and t == "talk" and a == seats[i] for _, t, a in did):
            i += 1                          # already spoken for
        if i == len(seats):
            if best[0] is None or total > best[0] + 1e-12:
                best[0], best[1] = total, list(did)
            return
        s = seats[i]
        go(i + 1, used, total + w["sleep"][s], did + [(s, "sleep", None)])
        for t in TASKS:
            if t in used:
                continue
            if t == "talk":
                for o in seats[i + 1:]:
                    go(i + 1, used | {t}, total + w[t][s] + w[t][o], did + [(s, t, o)])
            elif j.can(s, t) is None:
                go(i + 1, used | {t}, total + w[t][s], did + [(s, t, None)])
    go(0, frozenset(), 0.0, [])
    return best[1]


def spend_night(j):
    """The trader first, then each hero to its one thing, then dawn."""
    shop(j)
    for s, t, a in night_plan(j):
        j.send(s, t, next_card(j, s)[1] if t == "train" else a)
    j.dawn()


def play(j):
    """The simulated player from where the journey stands to its end."""
    while j.step != "OVER":
        while M.D["THINGS"] and j.r["chest"]:
            pick_thing(j)
        if j.step == "WALK":
            drinks(j)
            j.arrive(*meet(j))
        elif j.step == "FORK":
            j.take(pick_way(j))
        elif j.step == "PLACE":
            in_place(j)
        elif j.step == "EVENT":
            j.answer(*pick_answer(j))
        elif j.step == "HOME":
            j.sets_out()
        else:
            spend_night(j)
    return j


def run(kind, rng, fails_allowed=2, seen=None, recent=None, pack=None, stock=None):
    """rules_d20.run with ROAD=2: the same answer in the same shape. cleared and lost_at are on the old scale of 27 stages, so
    that its tables read them; stops is how far the band came of the journey's thirty."""
    j = play(Journey(kind, rng, fails_allowed, recent, seen=seen, pack=pack, stock=stock))
    st = j.stage() if j.at < LANDS * len(LAND) else None
    return dict(cleared=27 if j.won else st["stage"] - 1, stops=j.at, mins=j.mins, lost_at=j.lost_at, bought=j.state["bought"],
                tally=dict(events=[dict(id=e) for e in j.r["events"]]), state=j.state, journey=j)


import base as B                        # noqa: E402  (the base of operations; it reads the road's book and this class)
B.bind(M, sys.modules[__name__])
