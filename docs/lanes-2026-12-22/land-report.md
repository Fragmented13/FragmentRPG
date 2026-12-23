# The land (lane/c-land, Dec 22)

Branch `lane/c-land` in `/home/claude/wt/c-land` at `cb703e0`, `main` (3902810) merged in, `Opens` filled with `Sites.next` and `Sites.tall`.

**The whole suite has not run on this commit.** Its Maven never got a slot (a3-hud2 and integ held both). An earlier run, stopped by me after 36 classes, had one class failing, `FxAssetsTest`; that is mended.

## Angel's two wishes

| | Before | Now |
|---|---|---|
| The path | 3 blocks | **7 blocks**, level across (the worn soil in the inner 5, a ragged edge), and one free block on either side where no trunk, rock, fence or lamp's foot may stand. Lamps stand 5 or 6 from its middle, up to 3 farther where their arms would reach over the free block. A fork's narrow fourth way is 3 |
| A stop (fight, event, place, camp) | 21 blocks, by a hill's side with steps round it | **27 blocks across, one height from edge to edge** (the gate 21, the last fight 31, the place where a fork's ways part 17) |
| The land round a stop | cut as steep as it came | rises or falls a block in two columns for the first six, then a block a column; no step over one inside eight columns |
| The road's climb | up to a block a column | a block in two columns wherever there is room; no step over one anywhere, bends and forks included |

Hilly ground is passed over: the finder looks through a land for places that rise by no more than 3 blocks first, then 4, 6 and 9, and
weighs a longer walk against the digging. In the stones, the hardest land, some stops still take a cut (up to 15 blocks of rise under the last
fight of seed 21): the land has nothing flatter within reach. It now reads 224 blocks across instead of 160 to have more choice.

## What else is made

- **The core is plain Java** (`Blocks`, `Patch`, `Works`, `Dresser`, `Standing`, `Lights`): the game and a land on paper build a stop by the same steps.
- **One language of light** (`Lights`, `Sites.next(realm, i, way)`): only what is next burns gold. Beyond it all is dark, with brambles (no body) and mist in the mouth;
  behind it dark and open. At a fork the ways not taken go dark and shut.
- **The camp** has a beacon of 14 to 30 blocks, as tall as it takes to be seen from the stop before, smoke by day, lanterns on both sides of the way every 6 blocks.
- **A line of sight runs from where one leaves a stop to the mark of the next** (at a fork the mouths say what waits instead). The mark is a war post, a tower, bones, a mast, a needle. The brow of a hill in between is taken off (5 blocks at most); behind a higher
  one a mast with a cloth stands on that hill. The test holds the line, not the angle: in the stones the marks of stops 3 and 13 are 37 degrees up, so there one has to look up. A fork's mouths have a red flag, skulls, a lamp, barrels or a cairn.
- **The fight's camera** sees every seat (trees in its wedge are felled); a fight's middle lies 2.5 west of the stop's middle, so both ranks stand on level ground.
- **Mended**: a felled tree leaves no pit and no half crown, and what hung on it goes too; `Ground.put`'s undo knows its place; our own posts are never felled as trees; no earthwork
  lets water run; bushes follow the slope; a prefab's own ground is taken off the road; signs two cells wide keep their whole body off it.

## How it was checked

No boot and no client: all of it on paper, on two lands by hand and six the game made on Dec 21 (woods 21, 7, 13752 and oaks 21, steppe 22, stones 21).
On `cb703e0`, with `tools/jr.sh` and not with Maven: the classes below and `FxAssetsTest`, `StageDataTest`, `CommandPermissionTest`, `DayTest`, `FootTest`, `MeetingTest`, `QuestionsTest`: 101 started, 0 failed, 2 skipped (`nothingHangsInTheAir` on the lands by hand, which lack the game's prefabs).

| Test | Holds |
|---|---|
| `LandOnPaperTest.everyStopIsLevelAndEveryRoadIsWide` | highest and lowest ground of every stop differ by 0; 7 columns to walk on, 9 free, along every way |
| `.everyStopStandsAndIsSeen` | with every kind of stop on every clearing: each spot has ground, is free, can be walked to; the mark shows from the stop before; the camera sees the seats of four formations |
| `.everyWayCanBeWalked` | from mouth to mouth on foot, with everything `/rpg walk` shows standing |
| `.nothingHangsInTheAir`, `.noWaterRuns` | compared with the land as it grew |
| `LightsTest` | only what is next burns; a fork's ways not taken go dark and shut; said twice nothing changes |
| `TrailTest`, `CorridorTest`, `SitesTest` | the road, as before, on the new sizes |

The lands the game made are only on this machine (`-Dfragment.lands.all=true` takes all six); elsewhere the tests run on the lands by hand.

Pictures (plain colours of ours, no game art): `/home/claude/swarm-2026-12-21/land/pics/contact-woods-21.jpg`, `contact-steppe-22.jpg`, `contact-stones-21.jpg`. One row a stop: from the hill,
from where one leaves the stop before, at its mouth, the fight's camera; the forks between; each camp by night. Drawn with `tools/draw.py` from what `tools/jr.sh run PaperDump` writes.

## First boot: what only a boot or the client can show

| New to the parsers | If it is refused |
|---|---|
| Blocks `Fragment_Rpg_Coldfire`, `Fragment_Rpg_Smoke`, `Fragment_Rpg_Mist` (same recipe as our Fire, Pot, Glow) | delete the block's file under `assets/Server/Item/Items`: a name the game does not know is left out when a stop is built |
| Particle systems `Rpg_Way_Smoke`, `Rpg_Way_Mist` in `Particles/Land`, texture `Rpg_Wisp.png` (the recipe of the fishing plugin's chimney) | delete the two systems and the two blocks that name them |

| To look at | Off switch |
|---|---|
| The lamps' `Off` states: a lamp should go dark and come back, turned the same way | a lamp without that state just stays lit; to have all lit again call nothing (the last stop dressed is next until `Sites.next` is called) |
| Reading 224 blocks across: 196 chunks instead of 140, the added ones made after the arrival | `"wide": 160` in `rpg/lands.json` |
| Bushes and young birches one block higher than before (they stood in the ground's own block) | no switch; the rule is in `Ground.tidy` |
| Taking a stop away again (`Sites.clear`, dressing it anew): prefabs and trees should come back where they were; never tried in the game | |
| The time a stop takes: on paper, warm and on this loaded machine, 16 of 522 steps took more than the 6 ms share of a tick, the longest 165 ms (a camp's) | |

## What the lead should know

- `Sites.tall` gives null where the mast stands on a hill on the way and not at the stop: the walk's own light then stands at the stop.
- `clearing.half()` is 13 now (it was 10), and a fork's `ways()` lie where the ways have really come apart, 13 blocks beyond the parting's middle.
- For `lane/c-sites`: hook `Places.dress` where `Standing` is made in `Sites.dress`. The camp's beacon stands at right -8, ahead -14, inside that lane's camp; a plan `tall.camp.<land>` in `tools/sites.py` moves it. The
  signatures it uses (`Ground.low/tree/crown/gone/solid`, both `fell`, `Sites.clear`) are kept.
- `LandCheck` still compiles but does not know the new measures yet.

## Open

The whole suite, then as polish: marks that stand high up in the stones (above); split the few long steps (`open`, `sight`, `raise`) over several ticks; gentler ways out of a stop where the next one lies much higher (stops 7 and 13 of the sheets climb a block a column at once); tall grass
in the first look at the gate.
