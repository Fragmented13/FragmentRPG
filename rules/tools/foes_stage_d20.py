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
PART = {"worn": "worn", "ground": "ground", "body": "body", "fly": "motes", "show": "at the body", "stay": "particles", "clip": "clip", "move": "move", "jolt": "camera", "number": "number"}
WHO = {"it": "itself", "other": "the other", "who": "the hero it has", "aim": "whom it aims at", "mates": "each of the others", "party": "each hero", "row": "that row's heroes"}
WHEN = {None: "always", "on": "while it holds", "off": "while it does not hold", "who": "while it has somebody", "left": "while there is some left", "n": "from the first step on",
        "what": "while it has something"}
SPECIAL = {("mist", "off"): "while it is mist", ("chant", "on"): "while she chants", ("stuck", "on"): "while the pick is stuck", ("under", "on"): "while it is under the ground",
           ("door", "left"): "while the door holds", ("stone", "left"): "while the blade is in it", ("spores", "left"): "while the cloud lies", ("iron", "n"): "while it is hot",
           ("loot", "what"): "while it has it", ("dish", None): "always"}

OVER = {"other": "the other", "party": "the first of the band", "row": "the first of that row"}
# the events after which something of section 1 comes, goes or counts
STANDS = set("kneels|hushed|ties|cut|stares|hangs over|steals|loot back|spores|cleared|settled|door|door breaks|heats|cools|cracks|sticks|pulls free|goes under|feels|feels nobody|"
             "finds nobody|fades|solid|notch|freed|rubble|serves|the band eats".split("|"))


def creatures(trick):
    return [c["name"] for c in F["creatures"] if c.get("trick") == trick]


def does(x):
    return next(k for k in ("worn", "ground", "body", "fly", "show", "stay", "sound", "clip", "move", "jolt", "number") if k in x)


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
    drawn = {}
    for n, d in T["draw"].items():
        for t in d["for"]:
            drawn.setdefault(t, []).append(n)
    o = ["# The enemies of three lands on the stage: each trick, with what it is shown, and what is still to be drawn", "",
         "Made by `rules/tools/foes_stage_d20.py` from `src/main/resources/rpg/tricks.json`, which `stage/Tricks.java` turns into the stage's cues. Change the file and run it again. What the",
         "tricks do is `enemies.md`; what the rules tell is `enemies-events.md`. The creatures' bodies (clips, contact times, sizes, voices, landings, pictures) are in `clips.json`, `clip_times.json`,",
         "`look.json` and `actions.json`, held by `LandsTest`; `/rpg check 21 reel foes1`, `foes2`, `foes3` plays a land's creatures one after another.", "",
         "**Nothing here was seen in the game.** The parts are those of Dec 21 (`worn`, `ground`, `motes`); every name is held to them by `TricksTest`, every sound was measured.", "",
         "## 1. What stands while a trick holds", "",
         "`Tricks.holds(creature, state, party, foes, at)` reads it off the state and gives only what has changed. So a mark that passes to another hero, a creature that falls and a fight",
         "taken up in its middle come out right by themselves.", ""]
    rows = []
    for t in dict.fromkeys(tricks):
        new = ", ".join(drawn.get(t, [])) or "-"
        who = ", ".join(creatures(t))
        if not T["holds"][t]:
            why = {"both": "the marks under both front rows (`threaten`), its own too", "way": "its word on the plate, and who can be aimed at", "nerve": "it cowers (today's word and pose)",
                   "kneel": "the pose `broken`, by the word on his plate", "among": "it stands in the band's back row", "spear": "it stands in its front row", "learns": "its word on the plate",
                   "fire": "today's Burn", "fed": "motes, each time she is fed", "pulls": "the hero stands in front", "feast": "its word on the plate", "hatches": "its word on the plate",
                   "inside": "its word on the plate", "calls": "nothing stands"}[t]
            rows.append([who, "-", why, new])
        for i, x in enumerate(T["holds"][t]):
            w = x.get("when")
            when = SPECIAL.get((t, w)) or (WHEN[w] if w in WHEN else "while it shows " + w[6:])
            rows.append([who if i == 0 else "", when, PART[does(x)] + ": " + look(x) if does(x) != "body" else look(x), new if i == 0 else ""])
    o += table(("Creature", "When", "Part and look", "To be drawn"), rows)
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
    o += ["## 3. Still to be drawn, what changes most first", ""]
    o += table(("Drawing", "What it is", "For", "Until then"), [[n, d["what"], ", ".join(sum((creatures(t) for t in d["for"]), [])), d["now"]] for n, d in T["draw"].items()])
    o += ["## 4. What the stage cannot do yet", ""]
    o += table(("Event", "It needs"), [["`%s`" % e.upper().replace(" ", "_"), m["needs"]] for e, m in T["moments"].items() if "needs" in m])
    o += ["*To slide to another row, to fly in an arc, to walk over* are the Body path that the evolutions need as well (`growth/STAGE.md`, part 5; lane `forms`): one part for both.", "",
          "New with this lane, in `world/MoveCue`: **regroup** (the enemies stand again as their rows are now: the Sentry), **under** and **up** (a body goes into the floor and comes out: the",
          "Crawler), **leave** (it runs off behind its side and is gone: the Thief, the Food Bearer). They compile and are tested nowhere: only a fight in the game can show them.", "",
          "## 5. Where the stage is to call it, once the rules play these creatures", "",
          "1. **As the fight is stood up**, and after every segment where a plate's words are read (`StagePlayer.tells`): `holds(...)` for each enemy. A door, a blade, mist and a dish are there from the start.",
          "2. **As the rules tell of a trick**: `moment(...)`. With an action in hand it belongs to that action's last blow, as `omenBroken` does (`lastHit`); without one it is a beat of its own, as `lost` is.",
          "3. **The plate's word** (`foes.word`) goes into `StagePlayer.words`. `Bodies` knows three of them already: *On his knees* holds the pose `broken`, *Chants* `chant`, *Pick stuck* `stuck`.",
          "4. **JOINS and HATCHES** give MOVE `arrive`: the plate's `show` and `hp` go with it, and the hand-off waits, as `StagePlayer.arrive` does for a split elite.",
          "5. **A leap that lands among the band** (`LANDS_AMONG`): the act's own `home` is left out; `DRIVEN_OUT` brings it home.",
          "6. **Whom a told blow reaches** is the rules' `areas`. Great Mace reaches its own front row as well: that row is to be marked too.",
          "7. **Three boss moments** belong to the bosses' lane (`moments.json`): `FALLS_TO_HIS_KNEES` and `ENOUGH` (the second wind), `FREED` or `RUBBLE` (the last fall).", ""]
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print(os.path.relpath(out), len(T["holds"]), "tricks,", len(T["moments"]), "events,", len(T["draw"]), "drawings,", sum(1 for m in T["moments"].values() if "needs" in m), "needs")


if __name__ == "__main__":
    main()
