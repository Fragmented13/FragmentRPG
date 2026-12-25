# REPORT: lane q1-eyes, whole fights looked at (Dec 24, 2026)

Branch `lane/q1-eyes` at `50a626d7`, with `build/090` at `ff2c616c` (21:03, the scenes lane's second round in it) merged in. All times Eastern. **Two tests are red on it, since the scenes lane came in: see "For the join".**

## What there is now
Rules in the stage's and the world's classes, no case for one move:
1. **A scene's eye sees whom it is about.** What stands up from the ground sinks, what crowds a body and the shields fold, painted guests and lines are away; all of it comes back after the scene.
2. **The victory begins with bare bodies.** Everything worn goes as the last enemy falls, and nothing is put on after it.
3. **Room on a body.** One state at a head, two at the feet, two at the side: the newest first, then the worst. Marks, shields and what a creature carries keep their places.
4. **A painted guest stands before nobody's head**; what hangs over a side goes to 72% after 1.6 s; lines between two of one side lie down after 1.5 s; a line goes with whoever has fallen.
5. **What a move throws up** is level on the lens' side of its middle and before anybody's legs: the Meteor's rim (your point 3).
6. **Ice Coffin and tower** are a niche along the body's own box, whole behind it and open before it.
7. **No enemy's head under the plates** (your point 1): the shot moves for the plates' true places, a boss's block included.
8. **A second number on a body** stands a full line over the first, or beside it under the ribbon (your point 2). Written, seen nowhere yet.

## How it was checked
- **Films**: 14 whole fights of simulated journeys (1,209 s; 80 of the 92 evolutions) before and after, and three more boss fights (335 s). No timing moved: the same number of pictures before and after.
- **Looked at: 24 of the 113 sheets of the first films and 5 of the 19 of the later ones, and the board.** The page asked for every second. The rest was measured, not looked at.
- **Measured** (`design/render/eyes6.py`, a picture a second): bodies covered by more than 45%, in the seven fights measured last: 142 body-seconds before, 14 now. The table is in `FLAWS.md`.
- **Tests on exactly this commit** (compiled apart, in a scratch clone): 19 classes, 122 passed, 2 failed. The whole suite was not run.
- `EyesTest` in that run: 70 fights, 31,848 moments, 1,470 by a scene's own eye, nothing in the way. 167 fights framed: 51 had a head under the plates, none now. The eye goes 13% farther back in those 51, 34% at the most (the Voidtaken Bear's).
- **Boots here** (stand-ins for the game's files), on `97692bc3`, the tree before the last merge: `pack` 0 faults; a robot's `journey` of 134.6 s, 0 lines that speak of a fault. It had one whole fight in it (won, 71 s) and no boss, so no boss's scene has run in a server.
- The films and their measures are of the code before the scenes lane came in; only `lost` was filmed again after the last mending.

## Not proven
- **Nothing of this was seen in his game.** Only there: blocks sinking and rising round a scene, states folding and coming back, the two numbers, the plates' real rectangle, how large states are on small bodies.
- The films draw no interface, so the numbers were seen nowhere, and they have no test.

## Not reached: 40 models or 1,500 nodes at once
The cost is almost what it was. The caps in the test (140 models, 2,000 nodes) keep it from growing; they are not the goal.

| Fight | Most nodes | Most models | Average nodes, models | Time over 40 models or 1,500 nodes: before | now |
|---|---|---|---|---|---|
| `guard` | 1,830 | 108 | 727, 34.8 | 35.1% | 30.7% |
| `bear` | 1,633 | 83 | 520, 31.5 | 26.8% | 21.5% |
| `guard2` | 1,411 | 71 | 449, 27.5 | 17.5% | 16.5% |
| `l3b` | 1,175 | 65 | 517, 31.1 | 11.9% | 11.9% |
| `l2a` | 1,665 | 61 | 632, 22.7 | 9.8% | 9.2% |

The other twelve are over it for 6% of the time or less. Dearest: the waves (532 to 704 nodes each), then lines (an Eye's stare is up to 20 models for a whole fight), Burn, petals, pins, thorns. A wave of half as many pieces is the first thing to try; that is the look of another lane, so I left it.

## Open
- `guard`: the Voidtaken Goblin wears six states and is half covered for 12 s.
- `l1b` 39 s: the Fen Stalker at the picture's left edge. `hedera` 17 to 35 s: the spore cloud, very bright, on the back row's legs. `l2a`: Burn's flames up to the chest.
- `bear`: the eye stands a third farther back. Idea, not tried: a lone enemy of the back row takes the seat nearest the eye.
- No GIF was made.

## For the join
- **Two red tests**: `FormsPlayedTest.everySceneIsPlayedAndLeavesNothing` and `FoesPlayedTest.everybodyStandsWhereTheRulesHaveIt`, "Mage is not in its seat" after a won fight. Both passed here before the scenes lane was merged in. The band now stands at its places for the picture (`SCENE arc`), and both tests still look for its seats. I did not run them on `build/090` alone.
  Tried in the scratch clone, **not in the branch**: in `Board`, `case "arc"`, `b.laid = b.place = b.place.at(b.f, b.r);`. The first test passes then; the second falls from 422 cases to one (room 1-mini-2, seed 3: the Warrior "has not come home").
- The merge had one conflict, `Board`'s `case "overview"`: the scenes lane's `if ("last"...) return;` first, then `goesTo(...)`, then my `looks(false);`.
- **Still to come from the scenes lane** (`lane/y7-falls`, uncommitted when I read it at 21:14): a cue `SCENE clean` and `bare`, which hide everything of the fight as a boss falls. It meets my `looks(...)` in `SceneCue` and `Board`, so expect conflicts there. Read only, not tried: theirs hides all, mine folds what crowds, and I see nothing against keeping both.
- **Your point 4**: `EyesTest` holds the ground of a won scene bare from 900 ms on wherever the scene has the cue `SCENE arc`: 519 moments, all bare.
- **Your point 5** (the cards that stayed) I left alone.
- `Wear.WORST` has to name every new state worn at a head; the test says so.
- `boot_here.py` names `--speed` in its description and does not know it.
- For `docs/tech-notes.md`: the tables of `TECH.md`. For `docs/status.md`: the eight rules above, the cost that is still open, and what only his game can show.

## Files
`FLAWS.md`, `TECH.md`, `before_after.png` (the board, eight pairs) and `work/` (the film, sheet, cost and board scripts), all in `/home/claude/swarm-2026-12-21/q1-eyes/`.
