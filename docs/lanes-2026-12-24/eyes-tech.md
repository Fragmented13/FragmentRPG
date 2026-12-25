# TECH: what lane q1-eyes added and learned (Dec 24, 2026)

## Rules, and who owns them
| Rule | Where | Numbers |
|---|---|---|
| **Room on a body**: of the states at one place so many are shown, the newest first for a moment, then the worst; the others fold (their `Off` clip) and come back in their `Loop` | `stage/Wear`: `WORST` (the order, by place), `ROOM`, `FRESH`, `crowd()` | head 1, feet 2, side 2; 1.5 s |
| Marks (turn, aimed, warned, winding), what a creature carries (door, spear), glows and shields never make room for others | what is not in `Wear.WORST` | |
| **A scene looks**: what crowds a body and every shield fold; painted guests and lines are not there; what stands up from the ground is down | `Wear.scene`, `Extras.scene`, `Grounds.low/high`; world: `SceneCue.looks`, called by `shot`, `overview` and by giving the camera back | a row of blocks in 50 ms down, 70 ms up |
| **The fight is over**: cue `WORN over` (no unit) at the moment the last enemy falls, or as a lost fight ends: nothing is worn and nothing is put on after it, raised ground stays down | `StagePlayer.ended`, `Wear.over`, `Grounds.over`; guests and lines go at the same moment (`Holds.over`); the forms' flat ground still goes as the scene begins | |
| **A guest hides nobody**: `box` in `forms.json` guests (half width, half depth, foot, top, at the model's own size); of the places round the one it asks for, the nearest from which it stands before no head | `Extras.clear`, `hides`; data in `tools/forms_rpg.py`, `ROOM` | what hangs over a side goes to 72% after 1.6 s |
| A painted guest stays where it came (also `near`: it slid along when its body ran) | `Extras.seat` | |
| A line between two of one side lies down; a line whose end has fallen goes | `Extras.Rope.show` | after 1.5 s |
| **What a move throws up** is not raised on the lens' side of its middle, nor where it would stand before somebody's legs; a `niche` is lowered row by row until whoever stands behind it is seen over it. Of the band the fallen count too (`GroundCue.feet`): they may be raised | `Grounds.hides` | a block hides 1.54 blocks of ground behind it |
| Shape `niche` (coffin, tower): a wall one cell from the body's own box | `Grounds.plan`, `niche`, `rows(look, box)` | 3 to 5 rows by its height, 2 for a larva |
| **No head under the plates** | `BattleHud.corner` (a boss's block with a wound-up blow and its rows, or a column of rows, each with its trick's word), `Stage.clear`, `Stage.covers`; `Lineup` keeps the corner for `shot` and `again` | the head: the top 34% |
| Numbers on one body | `Pops.high`, `low`, `GAP`, `TOP` | beside it (150 px) when it would reach over row 250 |

A new state worn at a head has to be put into `Wear.WORST`: `EyesTest.whatHangsAtAHeadHasItsPlace` says so.

**What `EyesTest` holds** (70 whole fights of simulated journeys, every fifth of a second; about 13 s): room on a body; a painted guest before nobody's head; 350 ms into a scene nothing between its eye and the head and chest of the one it shows; nothing worn into a won scene; 900 ms into a won scene no ground of the fight (only where the scene has the cue `SCENE arc`, so it begins to hold by itself once the scenes' lane is joined; the test prints how many moments it held); no head under the plates in 167 framed fights; at most 140 models and 2,000 nodes at once.

## Facts
- `Lineup.ASPECT` is 1.7 and not 16:9 (room for narrower screens). What is compared with the interface's own places has to be projected at 1920 by 1080: `Stage.clear` returned shots that still covered a head until it did.
- `Board` does not use `Look.nearest()`: a film of few enemies is a little farther away than his game.
- `Extras.Where.eye()` is new, null by default: nothing is moved then.

## Tools
- `reel.sh <worktree> x.jsonl road 7 5 [band]`: the fifth fight of a simulated journey, whole, with what its band has grown by then; `road 7 Feastmaster`; `roads 1 20 [band]` lists every fight of those journeys in a line each. `-Dreel.every=4` keeps five pictures a second. A frame says `act` (whose move) and `about` (whom a scene's eye looks at).
- `python3 design/render/eyes6.py x.jsonl [step=5] [least=0.45] [long=1.5]`: how much of every body lies behind something of ours, by what, for how long; and for each scene how much of the one it is about.
- In `q1-eyes/work`: `films.sh` (the fourteen fights of `picks.json`), `sheets.py` (contact sheets with second and move), `one.py` (one moment, large), `cost.py` (worst, average, share of the time over 40 models or 1,500 nodes), `board.py`.
