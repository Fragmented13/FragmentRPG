#!/usr/bin/env python3
"""Writes docs/design/enemies-stage.md from src/main/resources/rpg/tricks.json (what each trick of the lands' creatures looks like), the enemies'
data (rules/content/foes.json) and the events page's own words: the table trick, part, look, and what is still to be drawn or built.

  python3 rules/tools/foes_stage_d20.py [another file to write]

A trick or an event without its line fails here, as it does in TricksTest."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
OUT = os.path.join(ROOT, "docs", "design", "enemies-stage.md")
sys.path.insert(0, HERE)
import foes_events_d20 as P  # noqa: E402  (its E: when an event comes and what is to be seen)

T = json.load(open(os.path.join(ROOT, "src", "main", "resources", "rpg", "tricks.json"), encoding="utf-8"))
F = json.load(open(os.path.join(ROOT, "rules", "content", "foes.json"), encoding="utf-8"))
PART = {"worn": "worn", "ground": "ground", "body": "body", "line": "line", "tint": "colour", "grow": "size", "fly": "motes", "show": "at the body", "stay": "particles", "clip": "clip", "move": "move", "jolt": "camera", "number": "number"}
WHO = {"it": "itself", "other": "the other", "who": "the hero it has", "aim": "whom it aims at", "mates": "each of the others", "party": "each hero", "row": "that row's heroes"}
WHEN = {None: "always", "on": "while it holds", "off": "while it does not hold", "who": "while it has somebody", "left": "while there is some left", "n": "from the first step on",
        "what": "while it has something", "what potion": "while it has your potion", "what mana": "while it has your mana"}
SPECIAL = {("mist", "off"): "while it is mist", ("chant", "on"): "while she chants", ("stuck", "on"): "while the pick is stuck", ("under", "on"): "while it is under the ground",
           ("door", "left"): "while the door holds", ("stone", "left"): "while the blade is in it", ("spores", "left"): "while the cloud lies", ("iron", "n"): "while it is hot",
           ("loot", "what"): "while it has it", ("dish", None): "always", ("spear", "on"): "while it is without it", ("stone", "on"): "while it is bent over", ("learns", "what"): "once it has learnt",
           ("hatches", "left"): "as its turns run out"}

OVER = {"other": "the other", "party": "the first of the band", "row": "the first of that row"}
# the events after which something of section 1 comes, goes or counts
STANDS = set("kneels|hushed|ties|cut|stares|hangs over|steals|loot back|spores|cleared|settled|door|door breaks|heats|cools|cracks|sticks|pulls free|goes under|feels|feels nobody|"
             "finds nobody|fades|solid|notch|freed|rubble|serves|the band eats".split("|"))


def creatures(trick):
    return [c["name"] for c in F["creatures"] if c.get("trick") == trick]


def does(x):
    return next(k for k in ("worn", "ground", "body", "line", "tint", "grow", "fly", "show", "stay", "sound", "clip", "move", "jolt", "number") if k in x)


def look(x):
    """One line of the file in words: (part, what of it)."""
    d = does(x)
    if d == "worn":
        c = x.get("count", 1)
        return "`%s` on %s%s" % (x[d], WHO[x.get("on", "it")], "" if c == 1 else ", as many as %s" % {"n": "its step", "left": "are left"}[c])
    if d == "ground":
        w = x["where"]
        u = WHO[x.get("on", "it")]
        return "`%s` %s" % (x[d], {"spot": "under " + u, "rank": "under " + u.replace("'s heroes", ""), "line": "from it to " + WHO[x.get("to", "other")]}.get(w, w + " " + u)
                            ) + (", else under " + WHO[x["else"]] if "else" in x else "")
    if d == "body":
        return "it is under the floor"
    if d == "line":
        return "`%s` from %s to %s%s" % (x[d], WHO[x.get("from", "it")], WHO[x["to"]], ", for %d ms" % x["ms"] if "ms" in x else "")
    if d in ("tint", "grow"):
        return "%s: %s" % (x[d], ", ".join("%s `%s`" % kv for kv in T["steps"][x[d]].items()))
    if d == "fly":
        return "%s `%s` from %s to %s%s" % (x.get("n", 1), x[d], WHO[x.get("from", "it")], WHO[x["to"]], " (%s)" % x["if"] if "if" in x else "")
    if d in ("show", "stay", "clip", "number"):
        return "`%s`%s" % (x[d], "" if x.get("on", "it") == "it" else " on " + WHO[x["on"]])
    if d == "move":
        return "`%s`%s" % (x[d], "" if x.get("on", "it") == "it" else ": " + WHO[x["on"]])
    return "%s" % x[d]


def table(head, rows):
    return ["| %s |" % " | ".join(head), "|" + "---|" * len(head)] + ["| %s |" % " | ".join(r) for r in rows] + [""]


def main():
    tricks = [c["trick"] for c in F["creatures"] if "trick" in c]
    assert set(tricks) == set(T["holds"]), sorted(set(tricks) ^ set(T["holds"]))
    assert set(F["say"]) == set(T["moments"]) == set(P.E), "events differ"
    assert STANDS <= set(T["moments"]), STANDS - set(T["moments"])
    o = ["# The enemies of three lands on the stage: each trick, with what it is shown", "",
         "Made by `rules/tools/foes_stage_d20.py` from `src/main/resources/rpg/tricks.json`, which `stage/Tricks.java` turns into the stage's cues. Change the file and run it again. What the",
         "tricks do is `enemies.md`; what the rules tell is `enemies-events.md`. The creatures' bodies (clips, contact times, sizes, voices, landings, pictures) are in `clips.json`, `clip_times.json`,",
         "`look.json` and `actions.json`, held by `LandsTest`; `/rpg check 21 reel foes1`, `foes2`, `foes3` plays a land's creatures one after another.", "",
         "**To look at all of it: `/rpg check 21 foes`** (a land: `foes 1`; one creature: `foes Spider`): a short take of each trick on bodies that stand there for it (section 5).", "",
         "**Nothing here was seen in the game yet.** Every name is held to its part by `TricksTest`, every sound was measured, and 126 fights are played on a board without the game (`FoesPlayedTest`):",
         "whenever an order is asked for, everybody stands where the rules have them.", "",
         "## 1. What stands while a trick holds", "",
         "`Tricks.holds(creature, state, party, foes, at)` reads it off the state and gives only what has changed. So a mark that passes to another hero, a creature that falls and a fight",
         "taken up in its middle come out right by themselves.", ""]
    rows = []
    for t in dict.fromkeys(tricks):
        who = ", ".join(creatures(t))
        if not T["holds"][t]:
            why = {"both": "the marks under both front rows (`threaten`), its own too", "way": "its word on the plate, and who can be aimed at", "nerve": "it cowers (today's word and pose)",
                   "kneel": "the pose `broken`, by the word on his plate", "among": "it stands at the band's backs (MOVE `among`)",
                   "fire": "today's Burn", "fed": "a root each time she is fed", "pulls": "the hero stands in front (MOVE `pulled`)", "feast": "its word on the plate", "calls": "nothing stands"}[t]
            rows.append([who, "-", why])
        for i, x in enumerate(T["holds"][t]):
            w = x.get("when")
            when = SPECIAL.get((t, w)) or (WHEN[w] if w in WHEN else "while it shows " + w[6:])
            rows.append([who if i == 0 else "", when, PART[does(x)] + ": " + look(x) if does(x) != "body" else look(x)])
    o += table(("Creature", "When", "Part and look"), rows)
    o += ["Besides: the word of the trick stands under its creature's bar (`rules/foes` `Plates.word`; a hero in it by the name on his plate), and what a creature does and what to do about it on its card.", "",
          "Moves that are a line from whoever makes them to whom they hit, as they land: %s." % ", ".join("%s `%s`" % (m, x["line"]) for m, x in T["shoots"].items()), ""]
    lands, props = (json.load(open(os.path.join(ROOT, "src", "main", "resources", "rpg", x), encoding="utf-8")) for x in ("look.json", "props.json"))
    lands = lands["lands"]
    said = lambda pid: props[pid]["what"]
    o += ["### What each blow lands as", "",
          "`look.json` `lands`; the drawings are `design/render/blows6.py` and `scenes6.py`. A heavy one, a critical and the blow that ends a life also do something to the ground under whom they strike "
          "(`look.json` `under`). Whatever is not named lands as its element.", ""]
    rows = []
    for c in F["creatures"]:
        for i, (m, pid) in enumerate(lands.get(c["name"], {}).items()):
            if m != "Strike":
                rows.append([c["name"] if i == 0 else "", m, said(pid)])
    o += table(("Creature", "Move", "It lands as"), rows)
    o += ["### The great moves", "",
          "Each is a scene (`tricks.json` `great`): it gathers at whoever makes it while it winds up, it strikes one after another, and something is left on the ground among them. Times are ms from the first blow.", ""]
    o += table(("Move", "Piece", "Where", "At"), [[m if i == 0 else "", said(x["prop"]), {"it": "at its feet", "rank": "the struck rank's middle", "side": "the band's middle"}[x["where"]], str(x["at"])] for m, xs in T["great"].items() for i, x in enumerate(xs)])
    o += ["## 2. What happens once", "",
          "`Tricks.moment(told, party, foes, at)`: from the moment of the blow or the turn that brought it. The word over the body is the rules' (`over` in `foes.json`); *over* says over whom",
          "it stands where that is not the creature itself. Times are ms after the moment. *What stands*: something of section 1 comes, goes or counts with it.", ""]
    rows = []
    for e, m in T["moments"].items():
        every = list(m["do"])
        parts = [(PART[does(x)] + " " if does(x) != "body" else "") + look(x) + (" at %d" % x["at"] if x.get("at") else "") for x in every if does(x) != "sound"]
        sounds = [x["sound"][4:] + (" at %d" % x["at"] if x.get("at") else "") for x in every if does(x) == "sound"]
        for n, xs in m.get("by", {}).items():
            sounds += ["%s: %s" % (n, x["sound"][4:]) for x in xs if "sound" in x]
            parts += ["%s: %s %s" % (n, PART[does(x)], look(x)) for x in xs if "sound" not in x]
        if e in STANDS:
            parts.append("*what stands*")
        over = F["over"][e]
        rows.append(["`%s`" % e.upper().replace(" ", "_"), P.E[e][2].replace(" (section 4)", ""), "; ".join(parts) or "-", ", ".join("`%s`" % s for s in sounds) or "-",
                     (over + (" (over %s)" % OVER[m["over"]] if m.get("over", "it") != "it" else "")) if over else "-"])
    o += table(("Event", "To be seen", "Parts", "Sound (SFX_)", "Word"), rows)
    o += ["## 3. The drawings (Dec 22; design/render/worn5.py)", "",
          "By our own script, as blocks at 64 pixels a block, with those of worn3 and worn4 written into the pack by `python3 worn3.py export`; `python3 worn5.py [names]` draws each on a stand-in of its own",
          "creature's box at the size it has in the fight's picture.", ""]
    o += table(("Drawing", "What it is"), [["silk, gaze, void, root, tongue", "lines between two bodies (`forms.json` links; LINK cues): the Spider's thread, an Eye's stare (dashes) and its ray, what feeds Hedera, the Toad's tongue"],
                                           ["sword, sword lit", "a hilt in the giant's chest in five steps, the count being the hits still to go; it burns with light while he is bent over"],
                                           ["door", "three planks and two bars of iron before the Guardian, a plank fewer each hit"],
                                           ["spear", "it stands in the ground before the Sentry"], ["dish", "a roast held over the Bearer's head"], ["flask, blue drop", "what the Thief took, on its back"],
                                           ["bump", "it moves under the Voidtaken Goblin's skin, with two small lights"], ["cloud", "green spores low round the feet of everybody in the row"],
                                           ["Heat1 to 3, Cold; Ice, Storm, Steel, Arrow, Spell", "colours a body wears (`FragmentRPG_Look_...`): the iron's heat, what a hide has learnt"]])
    o += ["## 4. How a body goes", "",
          "In `stage/Paths` beside the evolutions' ways, played by `world/MoveCue`: **among** (a hop over the band's heads to their backs; it stays there and is struck from our side of it) until **thrown** out;",
          "**pulled** (a hero is dragged before the front line and stands there; the player's own character too, a step a tick) until he **steps** back; **aloft** (up over another's head) and **tossed** (from there",
          "in an arc at a hero, turning), then it walks home; **crosses** (the freed giant walks over behind the band, turns round and stays). In `MoveCue` alone: **regroup** (the Sentry), **under** and **up** (the",
          "Crawler), **leave** (the Thief, the Bearer). Who joins comes in as `comes` says: %s; anybody else out of whoever brought it; one that is called back rises where it lies." % ", ".join("%s: %s" % kv for kv in T["comes"].items()), "",
          "## 5. How the stage plays it", "",
          "1. **As a fight begins and after every action** `holds(...)` for each enemy: a door, a sword, mist and a dish are there from the start.",
          "2. **What a trick does is told with the blow it answers**, 100 ms after it (`StagePlayer.tricksOf`); what no action brought has a beat of its own (`tricksTold`). A creature's turn that strikes nobody (a chant,",
          "   spores, a bell) is an action like any other (`deed`): its move is named, it gathers, and what came of it is seen as that lands. Health a trick takes or gives is told on the plates.",
          "3. **Whom a told blow reaches** is marked under all of them (`StagePlayer.reached`): the one behind in a line while the first does not guard, the Mace's own row too.",
          "4. **The lands' bosses have their moments** (`moments.json`; `as` says who is a mini-boss and who a boss): they come in and fall by their rank's scenes, and by their tricks: the Chieftain on his knees and",
          "   as he rises, the Feastmaster's *enough*, the giant *freed* (he walks over, then the Eye climbs out) or fallen to *rubble*.",
          "5. **The film**: `rpg/foe_takes.json`, written by `FoeTakesTest` (`-Dtakes.write=true`) from scripts the rules play with the dice laid out; the test is red when a trick shows something else than the file.",
          "   Sheets of it as the fight's camera sees it: `world/FoeSheet` (its comment has the line), then `design/render/forms_sheet.py`.",
          "6. **With `FOES=0`** none of this is made: no cue, no command and no word is another than before.", ""]
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print(os.path.relpath(out), len(T["holds"]), "tricks,", len(T["moments"]), "events")


if __name__ == "__main__":
    main()
