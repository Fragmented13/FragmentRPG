# REPORT: lane r2-stage, great fights as close as small ones (Dec 24-25, 2026)

Branch `lane/r2-stage` at `fa3c41ce`, `build/090` at `75c90f80` merged in. Times Eastern. Facts and rules: `TECH.md`. Pictures: `before_after.png` (board), `guardian.gif`, `goblins.gif`. Whole tables: `table_before.txt`, `table_now.txt`.

## The table, worst first (604 packs: every room of the lands, both ways a band stands, eight journeys by lot; `Packs 8`)
| Before: who | lens back | hero px | boss | Now: who | lens back | hero px | boss |
|---|---|---|---|---|---|---|---|
| Void Eye, Great Void Eye, 2 Tentacles | 1.86 | 90-99 | 1.62x | the same | 1.12 | 142-163 | 1.99x |
| Void Spectre, Great Void Eye, 2 Tentacles | 1.76 | 96-105 | 1.69x | Void Guardian, Spectre, 2 Larvae | 1.12 | 143-163 | 2.41x |
| Firesteel Golem and 3 goblins | 1.64 | 97-112 | 1.54x | Trork Chieftain, Warrior, Sentry, Witch | 1.14 | 143-159 | 1.88x |
| Goblin Mace and 4 Scrappers | 1.60 | 98-116 | none | Void Guardian and all four | 1.14 | 144-161 | 2.37x |

| All 604 packs | Before | Now |
|---|---|---|
| Lens more than 1.15 times back | 248 (1.86 at most) | 0 (1.14 at most) |
| A hero under 130 px of 1080 | 153 (90 at least) | 0 (142 at least) |
| Somebody under a plate or an edge | 433 | 0 |
| A land's boss beside a hero, at least | 1.16 times | 1.73 times |
| A mini boss beside a hero, at least | 1.27 times | 1.55 times |
| Bodies' share of the picture between the plates | 12 to 14% | 14 to 18% |

The last row grew little: what is between the plates is mostly ground, and stays so.

## What there is now
1. **Close ranks** (`stage/Crowd`): a rank is a zigzag of short lines instead of one long row. Two ranks a side, the eye 33 degrees down, the band's places and who stands behind are as Angel picked them.
2. **Giants**: the Guardian at 0.9, Chieftain 1.5, Feastmaster 1.15, Great Void Eye 1.1, and the three mini bosses up. Seats, hits and worn things read the size off the creature itself.
3. **Whoever runs to strike** finds a free place before its target; somebody steps aside in 4 of 6,944 runs.
4. **Whoever is left** closes up when one falls, 1.4 blocks on the average, and the eye glides nearer.
5. **Marks** hang off faces and stay off everybody's.
6. **A boss's picture is without the band** (six shots of `moments.json` are `alone` now): taller bosses had put the eye among the heroes.
7. Small ones, found by the tests: the ash cloud drifts out of a head's way; a throw goes higher over a crowd; the Old Seam's torch stands beside the mine, not among the enemies; the road's places get the bosses' real size.

## How it was checked
- **Tests**: 31 classes, 272 passed, 1 failed, on `82181c44` (the torch, `LandOnPaperTest`). Mended in `fa3c41ce`; there only `LandOnPaperTest`, `SitesTest` and `DrawnTest` ran again: 55 passed. The whole suite was not run. **`FightIsPlayedWholeTest` does not exist in this tree**; `FoesPlayedTest` and `FightsReelTest` ran, the latter on the merge before the last changes only.
- **New test `CrowdTest`**: part 2's numbers, nobody hidden, ranks, marks, runners, bolts (6,944, none through anybody), who walks when one falls.
- **Films** of six whole fights before and now (Chieftain, Feastmaster, Guardian, Golem, Bear, Goblin Mace; 155 to 449 s each): recorded whole, drawn a picture every 1 to 3 s. **I looked at 12 moments of each, not at every picture**, and at five openings closer. Before and now are the same fight, number for number (275 numbers in the six); five are 2 to 16 s longer, as `build/090`'s scenes are.
- **Stills** of the eight bosses at 1920 by 1080 with the plates drawn over them: looked at, on one sheet at half size.
- **Server** (`tools/boot`, stand-ins for the game's files): `pack` 0 faults; a robot's `journey` to the first evening, 247 s, 0 lines that speak of a fault, its fights laid and closed up by the new way. Both before the torch moved.
- `python3 tools/new_to_client.py 3d0eedd`: 0 things his client has never read.

## Tests whose numbers I changed, and why
- `RanksTest` runs with `close.on` 0: it holds the old way, which is still there.
- `CloserTest` 1.2 to 1.08: a fight opens near already, so less is gained as it empties.
- `ShotsTest`: a stranger at least 0.36 of the picture high (0.4): the Void Crawler is long and low, 0.37 high and 0.59 wide. The width limit is 0.82 (0.8).
- `LandsTest`: bodies instead of boxes, 4.6 high and 4.8 wide at the most, for the giants.
- `EyesTest`: whole bodies, not heads, are kept off the plates now (stricter); the lens 1.16 at most.
- `CastsTest`: a bolt may land on the near side of a target that somebody stands before, as `Stage.path` always did.
- `LookTest`: the Ghoul's box compared without its trunk.
- My own `CrowdTest` allows: a runner's head 70% seen at the least (4 of 6,944 under 85%); 3 marks of 868 on the brow of their own owner; the farthest mark 352 px from its head.

## Not proven
- **Nothing of this was seen in his game.** Only there: how the giants look, whether their swings reach, how closing up and the nearer eye feel.
- **The trunks (37 creatures) are my estimate by eye** from side views. One that is too small lets a limb hide a neighbour; it is one line in `clips.json`.
- Clips that lean or jump far out of a body were not measured.
- Uneven ground: the maths is flat; only the four test lands' places were checked for things in the way.

## Not good yet
- In the Feastmaster's and the Golem's coming, a corner of the Warrior's axe stands in the upper left for the first 1 to 2 seconds.
- In one formation (four Scrappers and a Miner) a mark hangs nearer to a neighbour than to its owner.
- An effect on whoever stands farthest right can run over the picture's edge.

## For the lead
- To compare in his game: `/rpg stage set close.on 0` (the old way until the server stops), then 1.
- Files others touch too: `clips.json` (only `trunk`, `scale`, `wears`, `lift`), `moments.json` (`alone` on six shots), `Extras`, `Shots`, `Marks`, `Battle` (corner, regroup), `MoveCue` (stance, dash), `OnFoot` (two places: `foresee`, `dress`), `EyesTest`, `ShotsTest`, `Board`.
- For `docs/status.md` and the build log: the table above, the seven sizes, "not seen in his game". Not written by me, nor any version number.
- `design/render/dice3.py` still draws the old columns.
