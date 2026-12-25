---
name: stage-and-camera
description: Use when where a FragmentRPG fight stands or how it is seen changes: seats, ranks, the fitted camera shot, an attacker's stance, where a hit is placed, or a timing of a move. Says which class owns each number and which tests hold it.
---

# Seats, shots, stances and timings

Plain maths with no Hytale in it. `reference.md` beside this file has the standing text; the tech notes' "The stage
and the lens" and "Two ranks on the stage" have what the game showed.

- **`dev.fragment.rpg.stage.Stage` works out every seat, shot and stance** from each unit's box. `Lineup` lays them
  in the world for a fight and for `/rpg stage` alike. Nothing in the world side places a unit by a number of its
  own. The two ranks stand as columns under an eye 33 degrees down (Angel's pick, Dec 11).
- **The ranks stand close since Dec 24** (`dev.fragment.rpg.stage.Crowd`, `stage.json` `close`): a rank is a zigzag of
  short lines, a body is looked at as it is seen (the hull of its trunk, `clips.json` `trunk`, not its box), and the
  picture is used up to the plates. Seats, the overview, whoever has fallen, an attacker's stance and who steps aside
  all come from there. `close.on` 0 is the way they stood before (`Stage`'s own columns; `RanksTest` holds those).
- **What a fight must keep**: a hero 130 px of 1080 high (150 against three or fewer), the lens 1.15 times back at the
  most, a land's boss 1.7 times a hero and nobody before him, no head hidden, nobody under a plate. `CrowdTest` holds it
  for every room of the lands and for journeys by lot; `Packs` (a test-side main; `Packs 8`: with eight journeys) prints
  the table, the worst first. Read it before and after a change of a size, a box, a plate or a number of `close`.
- **A number of the stage** changes in `stage.json` and in the constants of `StageTest` and `StageDataTest`
  together. `StageTable` (a test-side main) prints how the named fights stand, away from the game.
- **A hit is placed for the eye of the shot in use**, over the middle of the unit's box: `Stage.hit`, `Stage.scale`,
  `Stage.level`. The world passes the box and whether the rules call the unit special, and no number of its own.
- **A camera move during a fight goes through `BattleCamera`** (`shot`, `shake`), which keeps where the client's
  picture is. An update sent past it snaps a glide.
- **A timing** changes in the Motion tab first, then in `actions.json`. `BarTest` is the tab's bar for a skill: a
  skill whose cue list fails it is not built. `cues N` prints a fight as the stage will play it.
- **A new creature** needs a true box in `clips.json`, ahead of and behind its feet, and a `trunk` (the same four numbers
  without tentacles, claws, poles and horns) where it is much smaller than the box.
