# y9-camp: facts another programmer needs

Read by `javap` on the 0.8.x server jar, or measured with the paper land and the boot here. Nothing here was seen in his game.

## Our blocks of the camp (`design/render/camp6.py`)

- 55 models, all of one kind the client already reads from us ("prop" block models, one texture each, `new_to_client.py 3d0eedd`: 0 new). At most 37 nodes and 512 px.
- `python3 camp6.py export` writes `assets/Common/Blocks/FragmentRPG/Camp/*`, `assets/Server/Item/Items/FragmentRPG/Camp/Fragment_Rpg_*.json`, their names in `fragmentrpg.lang` and `rpg/camp.json`. `worn4.py export` calls it. It empties both `Camp` folders first: never put a file there by hand.
- `CAMP6_OUT=<png> python3 camp6.py <word ...>` draws a sheet of the ones whose name has the word.
- A **sign** hangs: its cell is the one under the beam, the board reaches down from there. `Way_*` is 2.25 blocks wide (over a way), `Sign_*` 2 blocks (at a station). Both faces are painted. It has no body (`Material: Empty`), so nobody bumps into it.
- A **trophy** hangs in the cell before its wall. A **bunting** is three blocks wide, its cell is the middle one, and the paper land's "nothing hangs" test wants a beam or wall next to that cell.
- `Spring_Fall` is three blocks of water that does not flow (a picture, fullbright). `Den_Eyes` are eyes alone: they need a dark cell behind them.

## How a camp becomes the band's (`world/Camp.java`)

- A drawn camp (`tools/places/camp_*.py`) says where things may go: `p.corner(n, bed, own)`, `p.trophies(cells, turn)`. They are written as spots `roll:n`, `own:n`, `trophy:n` and read into `Site.rooms`, **not** `Site.things`: whatever is in `things` can be touched, walked to and is held by the paper tests.
- `Camp.furnish(site, classes, beaten)` only says which block goes where; `Sites.furnish` lays them and gives how many stand. The log says `the camp is theirs: 13 of 13 things stand, 6 creatures beaten`.
- `Journey.beaten()` is a record, no rule: the creatures of every fight won, in order. Saved as `"beaten"`; a save without it reads as none. A tester's jump fills it from the rooms he skipped.
- More beaten than there is room: the earliest go, the great ones (bosses and mini-bosses) stay and have the first places.
- `-Dfragment.rpg.camp=false` puts neither signs on the road nor beds and trophies.
- Nights: `p.nights(2)` ... `p.nights(1)` in a camp's script; what lies between is written under `"later"` with `from` and `to`. `Drawn` lays it by `Trail.CAMPS.indexOf(stop) + 1`, so it is the night **of the land**, 1 to 3.
- Block turn from a spot's yaw: `floorMod(round(yaw / (pi/2)) + 2, 4)`, 0 = front to the south, 1 east, 2 north, 3 west.

## The road

- **Steps**: the upper column of every step of a road gets a block half as high (`Trail.ramp`, `Works.ramp`, role `"step"` in `rpg/lands.json`: `Soil_Pathway_Half`, in the cold land `Rock_Basalt_Brick_Half`). The heights the road knows (`Trail.floor`) are unchanged. `Feet.floor` gives 1 where the cell is solid at .9 of its height, 0.75 where it is at .7, else 0.5: the band stands on a half block and not over it.
- The server's "is this point solid" uses a block's own boxes, top edge included (`WorldUtil.getPackedMaterialAndFluidAtPosition`, `Box.containsPosition` with <=). `Soil_Pathway_Quarter / Half / ThreeQuarter` are .25 / .5 / .75 high.
- **The ways of a fork** (`Trail.part`): `RoadFinder.Off` is now a cost, not a yes or no. Near another way it is 200 within 36 blocks of the parting and 5 beyond; within 26 blocks of the next clearing the ways are one again, on the middle one's line. Without that last rule the ways cut through the ground of what stands there, and a drawn place falls back to its small plan.
- **A kept land and seed keep their clearings, but the ways of their forks lie elsewhere now.** Anything written down by coordinates on a fork's way (films, `kept` pictures) is off.
- **The frame** (`Dresser.frame`, `crossing`, `hang`): posts look for a column that no way needs, first between the signs (5, 4, 6, 3 from the middle), then past the last sign (10 to 14); a side without room has none. `Dresser.post(sign)` is the signpost before every event, find, trader, shrine and camp. **A fight has none on purpose**: it may be hidden.

## Plans in letters (`tools/sites.py`)

- `mass(heights, caves, more)` makes a rock from the heights of its columns; `caves` are cleared cells, `more` single letters. The den, the cliff and the spring are made with it.
- A build may hold `"water"`: every cell of it must have a wall on each side and below, or it runs.
- `{"ground": ...}` now also takes away what grew low on it, two cells up. Steps that lay ground come first in a plan, or they take the plan's own flowers too.
- The speaker's cell counts as taken from the start (so that nothing is put there).

## Tools in `y9-camp/tools` (not in the repository; the game's looks are in what they draw unless said otherwise)

| Tool | For |
|---|---|
| `d.sh <land-seed> <stop,kind[,id]>...` | dress stops of a kept land with the worktree's classes into `dump/` |
| `v9.py`, `camp9.py`, `survey2.py`, `post9.py`, `home9.py` | look at them, by day and by night |
| `stand9.py`, `film9.py`, `board9.py` | the same with **nothing of the game's**: every block of the game's becomes its boxes in one colour with a grain drawn here; ours are ours. For pictures Angel sees |
| `j3.sh Fits9`, `j3.sh Ways9` | where every drawn place finds room; how far from the parting two ways come together |
| `t9.sh`, `q.sh` | tests with the whole message; compile single files |

Two runs of `stand9.py` or `v9.py` on the same dump at once write over each other's work file.
