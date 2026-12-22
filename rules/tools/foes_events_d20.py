#!/usr/bin/env python3
"""Writes docs/design/enemies-events.md from the model's data and code (rules/content/foes.json, rules/foes.py): what a fight with the enemies
of three lands tells and what can be asked of it, for the Java twin, the stage and the interface.

  python3 rules/tools/foes_events_d20.py [another file to write]

What stands here by hand (when an event comes, what is seen) is held to the data: an event, a move or a creature without its row fails."""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "..", "docs", "design", "enemies-events.md")
sys.path.insert(0, ROOT)
import rules_d20 as M  # noqa: E402

F = M.F
for a in ("SET=play", "FOES=2"):
    M.setting(*a.split("=", 1))

# what happened: (group, when it comes and its fields, what is seen)
E = {
    # who stands on their side
    "joins": ("who", "A creature joins their side; it shows a move when the next round starts. on: it; other: who brought it", "it comes in (section 4)"),
    "leaves": ("who", "It leaves; nobody felled it and nothing that waits for a fall happens. on", "it runs off, or dissolves"),
    "hatches": ("who", "The Larva is gone and a Crawler of full health stands in its place. on: the Larva; other: the Crawler", "the shell splits"),
    "calls back": ("who", "A fallen enemy stands again, with nothing on it; it shows a move when the next round starts. on: the Necromancer; other: it; n: its health", "the body rises where it lies"),
    "nobody to call": ("who", "She called and nobody can come (or their side is full). on", "her staff sinks"),
    "freed": ("who", "The sword is out: the Guardian leaves their side and stands with the band from now on. on: it; other: the hero who drew it", "the last boss's moment: it straightens, turns round, walks over"),
    "rubble": ("who", "The Guardian was broken before the sword was out: nobody will help. on", "it falls to pieces"),
    "helps": ("who", "A round starts and the freed giant strikes one of their front row. on: whom; n; left", "the giant's blow, once a round, over the whole front row"),
    # where bodies stand
    "arms": ("where", "The Sentry has thrown and stands in its front row, without its spear. on", "it runs forward; the spear sticks in the ground"),
    "armed": ("where", "It has the spear again and stands in its back row. on", "it runs back"),
    "lands among": ("where", "The Stalker stays in the band's back row. on", "it crouches beside whoever it hit"),
    "driven out": ("where", "A hit throws it back to its own place; what it showed is gone, it shows Claw. on", "it leaps back"),
    "goes under": ("where", "The Crawler is under the ground: nobody can aim at it. on", "it digs in; the body is gone, a mound of earth stays"),
    "feels": ("where", "The one it will come up under is another now. on; other: that hero", "the mound moves under him"),
    "feels nobody": ("where", "The one it felt guards: it feels nobody. on", "the mound lies still"),
    "finds nobody": ("where", "It comes up beneath nobody, and stands again. on", "it breaks out in front of the band"),
    "pulled": ("where", "The Toad's tongue has a hero of the back row; he stands in the front row till his next turn ends. on: the Toad; other: he", "he is dragged forward by the tongue"),
    "steps back": ("where", "He is let go and stands in his own row again. on: the hero", "he runs back"),
    # what one has on another
    "ties": ("on", "A thread ties a hero to the Spider: he can aim at nobody else. on: the Spider; other: he", "a thread from its body to his"),
    "cut": ("on", "The thread is gone (a hit on the Spider, fire, its fall, his fall, another Spider's thread). on: the Spider", "the thread snaps"),
    "stares": ("on", "The Eye looks at another hero now. on: the Eye; other: he", "a beam on him"),
    "turns to": ("on", "An enemy's shown blow goes for the hero who was pulled forward. on; other: he", "its mark moves"),
    "hangs over": ("on", "The Headsman's mark is over another hero now. on: the Fiend; other: he", "the mark jumps"),
    "steals": ("on", "The Thief has a potion, or all the mana of the hero it hit. on; other: he; word: what", "the flask on its back"),
    "loot back": ("on", "It fell with it: the band has it back, and more. on; word: what", "the flasks roll out"),
    # on the ground and in the flames
    "spores": ("ground", "A cloud lies on one of the band's rows for two of the Spirit's turns: no mana comes in there. on; word: front or back", "a green cloud over that row"),
    "cleared": ("ground", "Fire or lightning blew it off. on: the Spirit", "it burns away"),
    "settled": ("ground", "Its time is over, or the Spirit fell. on", "it sinks"),
    "jumps": ("ground", "The Burner's fire goes from one hero to the one beside him. on: from whom; other: to whom", "a flame leaps across"),
    "out": ("ground", "A burning hero guarded: the fire is out. on: he", "smoke"),
    # health without a roll
    "fed": ("health", "A Root Spirit gives Hedera health as her turn starts. on: she; other: the Spirit; n; left: her health now", "a green root from it to her"),
    "dry": ("health", "Its root has fed Hedera as often as it can: nothing more comes from this one. on: the Spirit", "the root turns brown and falls"),
    "serves": ("health", "The dinner arrives; the bearer leaves after it. on: the bearer; other: the Feastmaster; n; left", "he eats"),
    "the band eats": ("health", "The bearer fell first: every hero who stands heals. on: the bearer", "the dish rolls to the band"),
    "own hurt": ("health", "Its own side hurt it: the bomb, the mace, a throw. on; n; left", "a number like any other"),
    # a creature's own state
    "kneels": ("state", "The Witch kneels: the others roll up to 4 higher until she is hit. on", "a ring round her, a light on each of the others"),
    "chants": ("state", "She chants on. on", "the ring beats once"),
    "hushed": ("state", "A hit has stopped her; she shows Gets Up and loses that turn. on", "the ring breaks"),
    "rests": ("state", "A turn in which it does nothing. on; word: the move", "it breathes, cools, gets up"),
    "crashes": ("state", "The Mosshorn ran into a guard: it loses its next turn. on; other: who stood there", "it staggers back, stars"),
    "sprout lost": ("state", "Hedera was staggered: nothing grows, and the Stagger is used up. on", "the shoot withers"),
    "falls to his knees": ("state", "The Chieftain is at half health: what he showed is gone, every hit on him is critical. He shows Stays Down till each of the band who stands has had a turn (a Guard is one), then Rises. on", "the first boss's moment: everything goes quiet"),
    "rises": ("state", "He stands up: Bloodrage from now on. on", "a roar"),
    "scared": ("state", "A Scrapper lost its nerve: it cowers on its next turn unless it is hurt. on", "it shakes"),
    "packs": ("state", "The Thief packs up; it is gone on its next turn. on", "it ties its sack"),
    "drops it": ("state", "The Lobber was hit: the bomb goes off at its feet; an `own hurt` follows for each of its row. on", "a blast in its own row"),
    "sticks": ("state", "The Miner's pick is stuck: it loses its next turn, and attacks on it keep the better of two dice. on", "it tugs at the handle"),
    "pulls free": ("state", "It lost the turn and has its pick again; the move it showed waits. on", "the pick comes out"),
    "door": ("state", "A hit on the door. on; n: how many it still takes", "a plank flies off"),
    "door breaks": ("state", "The door is gone; the Guardian loses its next turn. on", "the door falls in two"),
    "heats": ("state", "The Golem is one step hotter. on; n: 1 to 3", "black, red, orange, white"),
    "cools": ("state", "It has spun, or its spin was broken: it is cold. on", "steam, black iron"),
    "cracks": ("state", "Ice on hot iron: cold, easier to hit, its next turn lost. on", "a crack over the whole body"),
    "rings": ("state", "The Feastmaster rings; a `joins` follows. on", "the bell"),
    "enough": ("state", "He is at half health: from now on he throws his goblins. on", "the second boss's moment: he looks down at the goblin beside him"),
    "tosses": ("state", "He picks up the goblin beside him; the roll follows, then `own hurt` on the goblin. on; other: the goblin", "it flies in an arc at the band"),
    "looks round": ("state", "There is nobody left to throw: the turn is lost and he is easier to hit. on", "he looks left, he looks right"),
    "fades": ("state", "The Spectre is mist again as its turn starts. on", "it turns see-through"),
    "solid": ("state", "It has struck and is solid till its next turn starts. on", "it has a body"),
    "learns": ("state", "The Bear's hide knows another kind now. on; word: fire, ice, earth, storm, light, blade, arrow, spell", "its fur takes the colour"),
    "bends": ("state", "The Guardian stays bent over after its slam: all blows land in full, hits draw the sword. on", "the sword glows"),
    "straightens": ("state", "Its turn starts and it is stone again. on", "it stands up"),
    "notch": ("state", "The sword came a bit further out. on; n: hits still to go", "the sword slides, a spark"),
}
GROUPS = [("who", "Who stands on their side"), ("where", "Where bodies stand"), ("on", "What one has on another"), ("ground", "On the ground, and fire"),
          ("health", "Health without a roll"), ("state", "A creature's own state")]
assert set(E) == set(F.SAY), sorted(set(E) ^ set(F.SAY))

# what holds and is seen as long as it holds: trick: (state, how to see it)
SEEN = {
    "spear": "unarmed: it stands in front, the spear sticks in the ground at its place behind",
    "chant": "chanting: she kneels, a ring round her, a light on each of the others",
    "thread": "a thread from the Spider to the hero it holds",
    "among": "it crouches in the band's back row",
    "line": "paws the ground; a line on the ground under both it will run down",
    "spores": "a green cloud over one of the band's rows",
    "fed": "a green root from each Spirit to her; none while she burns, brown when it is dry",
    "kneel": "on his knees while he shows Stays Down or Rises; after it red eyes, as Bloodrage has them today",
    "nerve": "scared: it shakes, head down",
    "loot": "what it took hangs on its back",
    "fuse": "the lit fuse in its hand, the band's back row marked",
    "stuck": "the pick stands in the ground, both hands on it",
    "door": "the door before it, with as many planks as hits are left",
    "fire": "flames on every hero its fire has",
    "both": "the mace held up; both front rows marked, its own too",
    "pulls": "the hero stands in the front row",
    "iron": "the iron's colour: black, red, orange, white",
    "feast": "the bell in his hand; from half health on a goblin over his head when he shows Goblin Toss",
    "dish": "the dish over its head",
    "hatches": "it swells with each turn",
    "under": "a mound of earth under the hero it feels",
    "inside": "something moves in its back",
    "mist": "see-through; solid after it has struck",
    "stare": "a thin beam on the hero",
    "calls": "a rune over the body she calls",
    "way": "it thrashes before the others",
    "weakest": "the sword held up, the mark over the hero it would fall on",
    "learns": "its fur has the colour of the last kind; a word",
    "stone": "grey stone; bent over: the sword in its chest glows",
    "within": "the beam, and its Tentacles",
}
assert set(SEEN) == set(F.TRICKS), sorted(set(SEEN) ^ set(F.TRICKS))

ENTER = [("Root Spirit (Sprout)", "grows out of the ground beside Hedera"), ("Goblin Food Bearer", "walks in from behind their back row with the dish"),
         ("Void Larva (from a Voidtaken Goblin)", "crawls out of the body that fell"), ("Void Crawler (from a Larva)", "in the Larva's place"),
         ("Great Void Eye", "climbs out of the hole in the giant's chest, or out of the rubble"), ("Void Tentacle", "breaks through the ground in their front row")]


def const(k):
    return re.sub(r"\W+", "_", k.upper().replace("'", ""))


def owner():
    """Whose each move is: read off the rhythms in foes.py and today's lists."""
    src = open(F.__file__, encoding="utf-8").read()
    out = {}
    named = {"_witch": "chant", "_spider": "thread", "_stalker": "among", "_spirit": "spores", "_hedera": "fed", "_toad": "pulls", "_feastmaster": "feast",
             "_crawler": "under", "_necromancer": "calls", "_great_eye": "within"}
    parts = {}
    for fn, trick in named.items():
        m = re.search(r"def %s\(.*?(?=\n\n\n)" % fn, src, re.S)
        parts[trick] = m[0]
    table = re.sub(r"\s+#.*", "", src[src.index("CHOOSE = {"):src.index("TRICKS = tuple")])
    for m in re.finditer(r'"(\w+)": (lambda.*?)(?=,\n\s+"|,\n\})', table, re.S):
        parts[m[1]] = m[2]
    parts["chant"] += ' "Gets Up"'
    parts["kneel"] = '"Stays Down" "Rises"'
    who = {x["trick"]: n for n, x in F.T.items() if x.get("trick")}
    for trick, text in parts.items():
        for n in re.findall(r'"([^"]+)"', text):
            if n in F.MOVES and who[trick] not in out.setdefault(n, []):
                out[n].append(who[trick])
    return out


AIM = {"Silk Thread": "the hero who hits hardest", "Headsman": "whoever has the least health when it lands", "From Below": "the hero it feels", "Void Ray": "the hero it stares at",
       "Stampede": "one hero of the front row and the one behind", "Long Leap": "one hero of the back row"}


def moves():
    own, rows = owner(), []
    missing = [n for n in F.MOVES if n not in own]
    assert not missing, missing
    for n, s in F.MOVES.items():
        if s["kind"] == "attack":
            r = M.reach(M.foe(own[n][0], M.plan()[4], 1.0), s) if not s["omen"] else "spell" if s["stat"] == "magic" else "told"
            at = AIM.get(n) or ("one hero of the front row" if r == "melee" else "one hero, the back row first") if s["target"] == "one" else {
                "front": "the front row", "back": "the back row"}.get(s["area"], "everybody")
            how = {"melee": "a blow", "thrown": "thrown", "arrow": "an arrow", "spell": "a spell", "told": "a blow"}[r]
            what = "%s, x%s%s%s" % (how, s["mult"], ", " + s["element"] if s["element"] else "", ", " + s["kw"] if s["kw"] else "")
        else:
            at, what = "-", {"kneel": "kneels and chants", "chants": "chants on", "rest": "does nothing", "spores": "lays spores", "sprout": "a small Root Spirit joins",
                             "rise": "rises", "pack": "packs up", "flee": "is gone", "bell": "a Food Bearer joins", "serve": "feeds the Feastmaster and leaves",
                             "hatch": "becomes a Crawler", "burrow": "goes under the ground", "drift": "does nothing", "call": "calls back the last that fell",
                             "reach": "a Tentacle joins"}[s["kind"]]
        told = "nothing breaks it" if s["firm"] else "a Stagger" if s["omen"] and not s["brace"] else "%s, or a Stagger" % F.many(s["brace"], "hit") if s["omen"] else ""
        rows.append("| %s | %s | %s | %s | %s |" % (n, ", ".join(own[n]), at, what, told))
    return "\n".join(rows)


HEAD = """# The enemies of three lands: what a fight tells and what can be asked (for the Java twin, the stage, the interface)

The rules are `docs/design/enemies.md`, the model `rules/foes.py`, the data `rules/content/foes.json`. This page is written by
`rules/tools/foes_events_d20.py` from that code and data: change them and run it. Everything here exists only with `FOES` 2; with 0 (the default) none of it is told and nothing changes.
Growth's events (`FightLog.grew`) are told beside these.

## 1. How it is told

The model tells through one call, `Ring.tell(what, u, v, n, k, m)`: it counts the event and writes one line of the log. In Java the same, one new method on
`FightLog` with nothing to do by default:

```java
default void tricked(Tricked e) { }          // dev.fragment.rpg.rules.foes.Tricked
record Tricked(What what, Unit on, Unit other, int n, int left, String word, String line) { }
```

- `on` is the model's u, `other` its v, `n` its n, `left` its k (health left), `word` its m; what an event does not fill is null or 0.
- `line` is the text log's line, the model's to the letter (`say` in the data). It is not for the player.
- **For the player** the data has `over`: the word that stands over the body for a moment (22 letters at the most, empty where the picture says it).
- It comes at the moment it happens: health, places and marks are already changed when you hear it.
- What today's rules tell is told as today, in the same order: `action`, `rolled`, `hit`, `miss`, `omenBroken`, `windsUp`, `skips`, `cowers`, `fell` ...

**The order inside an enemy's turn**: what its turn's start changes (SETTLED, FED, STRAIGHTENS, FADES), its Burn, then PULLS_FREE if its pick was stuck, else what
its trick makes of the move (GOES_UNDER, TOSSES, LOOKS_ROUND ...), `action`, `rolled`, body by body `hit` or `miss`, then what its trick does with how that was read
(TIES, ARMS, STICKS, BENDS ...), HEATS. **Inside a hero's**: each `hit` or `miss` on a body, at once what it did to that body's trick (CUT, DOOR, NOTCH, LEARNS,
STARES, HUSHED ...); the action being whole, FEELS; then what being low changes (FALLS_TO_HIS_KNEES, ENOUGH, DROPS_IT, FREED, HANGS_OVER), then the falls with what each
does (LOOT_BACK, THE_BAND_EATS, JOINS, SCARED); as his turn ends STEPS_BACK, OUT, JUMPS.

## 2. What happens
"""

TAIL_BODIES = """
## 4. Bodies that come, go and change places

- **Five stand at the most.** What would join a full side does not come (no event but `NOBODY_TO_CALL`). A new body gets the next free number (`slot`), never a used
  one; the plate is any plate whose body has fallen or left.
- A body that joins or is called back acts from the next round on; until then it shows no move.
- Its row is its creature's (`rank`), but for the Sentry, which changes its own row for good each time (`rank` itself changes; growth's `at` stays free for being thrown).
- `at` has two new values beside growth's front, back and away: **among** (a Stalker in the band's back row: every hero can aim at it, swords too) and **under** (a
  Crawler: nobody can, unless nothing else of theirs is left). Neither walks back as a thrown body does.
- A hero the Toad pulled has `at` front and `pulled`.
- The freed giant is no unit: the band's side has nobody more to aim at or to heal. `HELPS` says when it strikes.

| Who joins | How it comes |
|---|---|
"""

TAIL = """
## 5. The moves

| Move | Whose | At | What | Told a turn ahead: what breaks it |
|---|---|---|---|---|
%s

"x" is times the maker's Power (a spell: Magic). A told blow reads as today's Omen does: a hit takes one pip, a critical hit two; a hero who guards is only grazed.
`Mountain Slam` is told and nothing breaks it (`firm`). `Fire Spray` and `Cold Hand` are spells struck from the front row without the worse die (`close`).
`Stampede` runs down a line: the front hero and the one behind him, one roll for both.

## 6. What can be asked at any time

| Ask | The model | For |
|---|---|---|
| The word on its plate | `foes.word(e)` | the plate, 22 letters at the most; null: none |
| Its sentences | `foes.says(e)`, `foes.says(e, "more")` | the plate's second look and the scout's page; real numbers filled in, 150 letters at the most; the small print apart |
| Whom may this move be aimed at | `cands(u, skill, team)`, `areas(u, skill, team)` as today | greying out who cannot be reached: a thread, a Tentacle, a door, the ground are already in it |
| Who holds this hero | `foes.tied(p)` | the thread |
| Does an enemy crowd his row | `foes.crowded(p)` | "worse of two dice" on his shots and spells |
| Is he in spores | `foes.in_spores(p)` | "no mana" on his plate |
| Is he stared at | `foes.stared(e, p)` | "better of two dice" against him |
| Will this blow only graze it | `foes.grazed(u, e, skill)` | the odds line says so already |
| The state itself | `u.tk`: n, on, who, left, what; `u.trk`: the trick | a reload, a second player joining: no history is needed |

`odds(...)` counts every trick, so the hit chance on the card is true: on his knees every hit is critical, mist and a hide that knows the blow turn hits to grazes.

## 7. Rooms

`encounter(stage, rng, scale, met)` gives a room; `met` is the run's list of room ids, which it reads and adds to: no room comes twice in a run while another of its
land and day is left. A room is `{id, land, day, foes, q}`; `q` is the question it asks, for us and not for the player. The journey keeps the list as `rooms` beside its
state (a loss does not give a room back) and tells its day (`stage()["day"]`); without one the stage's place decides: 1 to 3, 4 to 6, 7 and 8. %d rooms: %s.

One weighted pick a room. A trick that follows a rhythm draws nothing for its move; one by weight draws one pick; an aim of its own (Silk Thread, Headsman, From Below, Void
Ray) draws nothing, any other aim one pick, as today. Joining, leaving, hatching, calling back and what a side does to itself draw nothing.

## 8. What each creature shows while its trick holds

| Creature | Plate | Seen |
|---|---|---|
%s

## 9. The creatures' numbers

Health and blows are beside a plain enemy's of that stage (1.0 is today's); Armour, Ward and Speed as today's have them. Today's eight keep theirs but for what is written.

| Creature | Row | Health | Blows | Armour | Ward | Speed | Weak to | Resists |
|---|---|---|---|---|---|---|---|---|
%s

## 10. What the twin keeps to

- Hooks in `Fight` and `Dice` where the model has them: `grep -n FOES rules/rules_d20.py` (%d places) and `rules/growth.py` (2).
- Saved in the middle of a fight: `State` of each enemy, `rank`, `at`, `called`, `left_us`; of each hero `tied`, `pulled`, `lit`, `flow_was`; of the fight `fallen` (in order),
  `mover`, `giant`. Saved in a run: `rooms`.
- Fixtures: `python3 rules/tools/foes_d20.py trace ROOM SEED PARTY` prints a fight's log line for line; whole runs with `FOES=2` on any of the run tools.
"""


def main():
    out = [HEAD]
    for g, title in GROUPS:
        out.append("\n### %s\n\n| Kind | When, and its fields | Seen | Over the body |\n|---|---|---|---|" % title)
        for k in F.SAY:
            if E[k][0] == g:
                w = F.DATA["over"][k]
                out.append("| `%s` | %s. | %s | %s |" % (const(k), E[k][1], E[k][2], w.replace("{m}", "(word)").replace("{n}", "(n)") if w else "-"))
    out.append("\n## 3. Lines of the log\n\n| Kind | The model's line (u: on, v: other, k: left, m: word) |\n|---|---|")
    out += ["| `%s` | `%s` |" % (const(k), v) for k, v in F.SAY.items()]
    out.append(TAIL_BODIES + "\n".join("| %s | %s |" % x for x in ENTER))
    n = [sum(1 for r in F.ROOMS if r["land"] == land) for land in (1, 2, 3)]
    src = open(os.path.join(ROOT, "rules_d20.py"), encoding="utf-8").read()
    hooks = len(re.findall(r'if D\["FOES"\]|ring is not None|if e\.left_us|\(FOES\) on his knees|\(FOES\) not while he kneels|\(FOES\) a charge', src))
    plates = {"spear": "Unarmed", "chant": "Chants", "thread": "Holds: Warrior", "among": "In your back row", "line": "Paws the ground", "spores": "Spores: 2 turns",
              "kneel": "On his knees", "nerve": "Scared", "loot": "Gone in 2 turns", "stuck": "Pick stuck", "door": "Door: 3 hits", "pulls": "Pulled: Mage", "iron": "Heat 2 of 3",
              "feast": "Throws goblins", "dish": "Brings dinner", "hatches": "Hatches in 2 turns", "under": "Under: Tank", "inside": "Carries a Larva", "mist": "Mist / Solid",
              "stare": "Stares: Mage", "within": "Stares: Mage", "way": "In the way", "learns": "Knows: fire", "stone": "Stone / Sword: 5 hits left"}
    word = open(F.__file__, encoding="utf-8").read()
    word = word[word.index("def word(e):"):]
    for t, w in plates.items():
        assert '"%s"' % t in word or t == "within", t
    rows = "\n".join("| %s | %s | %s |" % (n_, plates.get(x["trick"], "-"), SEEN[x["trick"]]) for n_, x in F.T.items() if x.get("trick"))
    numbers = "\n".join("| %s | %s | %s | %s | %d | %d | %d | %s | %s |" % (n_, M.NUM[n_][2], x.get("hp", 1.0), x.get("dmg", 1.0), M.NUM[n_][0], M.NUM[n_][1], M.NUM[n_][3], ", ".join(
        F.template(n_).get("weak", ())) or "-", ", ".join(F.template(n_).get("resist", ())) or "-") for n_, x in F.T.items())
    out.append(TAIL % (moves(), len(F.ROOMS), "%d in land 1, %d in land 2, %d in land 3" % tuple(n), rows, numbers, hooks))
    for path in [OUT] + sys.argv[1:]:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))
    print("%d events, %d moves, %d creatures" % (len(E), len(F.MOVES), len(F.T)))


if __name__ == "__main__":
    main()
