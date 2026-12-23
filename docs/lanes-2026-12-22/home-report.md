# Home, the Near End (lane/e-home, Dec 22, 2026)

Branch `lane/e-home` in `/home/claude/wt/e-home`, head **7f57c97**. `main` (f9834cd) and `join/all` (9d10b05, 0.8.1, which holds this lane up to 6bd8b35) are merged in: `join/all` can be moved to this head without a conflict. New on it: f6b3010 (the mend) and bced9c1 (open by default).

**Tests.** The whole suite ran once, on 6bd8b35: 1,077 tests in 104 classes, **1 failure**, 0 errors, 2 skipped; then the kernel killed its JVM for lack of memory with three classes still to go. The failure was `CommandPermissionTest` (home was missing from its list of open commands): mended. After the mend `CommandPermissionTest`, `FirstQuestionTest`, `TakesTest`, `HomeTest`, `HeroesTest`, `LifecycleTest` are green, and on the head, with the join in it, `CommandPermissionTest`, `HomeTest`, `HeroesTest`, `SwitchesTest`, `LifecycleTest` again (31 tests). **`TablesTest` never ran in this lane.**

Pictures, one sheet a stage, in `home/pics/` (the game's textures are in them: not for the repository): `sheet-home-1.jpg` the gate and the fire, `-2` the ship, `-3` the lighthouse, `-4` the street, `-5` the village, **`-6` what a won run brings home** (new since the five you saw). For Angel first: 1, 5, 6.

## How a journey ends there
1. The journey is over, won or lost for the second time. While its end page stands, the run is written into the player's book (`<data>/home/<player>.json`) and the island is put up from it (0.1 to 0.9 s of blocks, 0.4 to 3 s of world here).
2. The player reads the page away and comes in through home's gate: late afternoon after a won run, night after a lost one. In the chat: "Out through the gate begins a journey. /rpg home back goes to your own world."
3. After six seconds the run is laid down in front of them: its stone in the path (slate, marble; gold is ready for burdens), the next lost place one or two steps nearer, or moored in eight seconds if its steps are full, and after a won run a lost thing on the shelf.
4. A journey that is only stopped (`/rpg journey back`) and had begun at home's gate leads home too, saved; one begun with `/rpg journey` leads to the player's own world as ever.
5. If the island cannot be put up, the player lands in their own world as before, with a note in the log.

## How a journey begins there
The player walks out through the gate. A saved journey goes on; else a new one begins, with whoever was asked along (F before them) and the rest of the band drawn by the road. The land is made while one walks the road behind the gate. The way back of that land is where the player once came home from, never the island.

## The key: open by default (bced9c1, a commit of its own)
`look.json` `home.on`. On a server `/rpg home off` and `/rpg home on` write the same into `<data>/home/open.txt`, which comes first. `/rpg home` works either way.

I know no reason against ON in the join. Three things to know:
- **The key does not keep the client from reading home's files.** Eleven block models with their pictures, Tally's hood and cape and one weather are sent at login, on or off. If a client refuses one, only taking the file out helps: `Common/Blocks/FragmentRPG/Lost`, `Item/Items/FragmentRPG/Lost`, `KeeperHood`, `Weathers/Fragment/Fragment_Rpg_Home.json`.
- `boot_here.py journey` now ends at the Near End. `JourneyCheck` asks `/rpg home back` from there (f6b3010). **That line was not booted.**
- At the PC type `/rpg home` before the first journey: then the place is seen before a run ends in it.

## What home is for, in the order a player meets it
1. **A journey ends and you are home**, with all of it in front of you: the fire, the tree, the people.
2. **Something has come in.** A lost run brings the next lost place one step nearer in the haze, a won one two: a ship (step 2), a lighthouse (5), a street of three houses (10), a bell tower with a market (16). The tree grows with each. A lost run counts too.
3. **You walk where you like**: down into the ship's hold, over the rope bridge, up the lighthouse, to the bell. Whoever walked with you sits at the fire (the fourth blanket is yours), everybody else is at a place of their own and says a line when you come near, first about what has just happened.
4. **Your runs lie in the path.** Stand on a stone and it says which run it was, who walked and where it ended.
5. **A won run brings somebody's lost thing.** Eleven, modelled for this shelf after the story's words: Otto's flagstone, Cobb's hourglass, Barnaby's temper in a jar. Whose it is walks to the shelf with Tally and they have their scene (`scenes.txt`, "what is on the shelf": written before, now played). From then on they live differently: Otto on his stone, Yarrow asleep, Nell on the edge, Tally's plate says Ned.
6. **F before somebody asks them along.** They walk to the fire, sit down, and are on the next journey for sure; F again and they stay.
7. **You walk out through the gate.** Nothing here makes anybody stronger, nothing runs down, nothing has to be collected.

## How it was checked
| What | How | Result |
|---|---|---|
| Everybody and everything can be reached, nothing overlaps or hangs, every block and prefab name is known | on paper with the game's own boxes (data read Dec 21): `home/look/check_home.py 1 2 3 4 5`, and with everything found (`FOUND=1`) | 0 faults at all five stages |
| Record, stages, seats, shelf, words, who comes along | `HomeTest`, 16 tests | green |
| The real server puts every stage up and grows it into the next | `boot_here.py home 1,2,3,4,5`, `home 4,5` | 20,884 to 35,127 cells, 0 something else, 0 lying another way; 11 of 11 people; none of 16 places out of reach; a stage grows in 8.1 to 8.6 s |
| A whole visit | `homewalk 1`: goes home, walks to everybody, asks two along, falls off the edge, out through the gate, loses a journey, home, own world | on 3bfba0f: done in 185 s, both asked had walked, one stone, one step to go, own hotbar and mode back, 0 homes and lands left, 0 faults |
| The server started again, a journey won | `homewalk 2 --keep` | on the tree just before 3bfba0f: done in 234 s; the first run remembered, Otto asked and seated in 12 s, the ship moored, Otto's stone on the shelf, their six lines, 0 faults. On 3bfba0f itself the kernel killed that server for lack of memory halfway |
| How it looks | rendered by day, late light and night | the six sheets |

**Not booted since:** three sit at the fire instead of four (3c9a127), the chat line on arrival, the journey robot's way back, the default of ON, and all of it together with the robot's lane. **Read in the server's sources, not tried:** who quits the game at home stands in their own world at the next login, their mode given back as after a land.

## What only the game can show
| # | Look at | How | Right is | Off |
|---|---|---|---|---|
| 1 | He gets in at all; the sky and haze of home | join, then `/rpg home` | late light, clouds, haze all round | the files named above |
| 2 | Names never placed by us before: cloth roofs, sails, ropes, vines, the amber trees and the fir | `/rpg home stage 5`, walk round | no cube with a question mark, no gap in a roof | the name in `tools/home*.py` |
| 3 | The lost things | `/rpg home found` (the whole shelf, nothing is written) | eleven small things that look at you, two of them glow | a frame stays empty if one is missing |
| 4 | The ship mooring | `/rpg home stage 1`, there `/rpg home stage 2` | she rises from the keel in eight seconds without a long stutter | `stage 2 now` puts her up at once |
| 5 | Tally | the table by the gate | the hood covers the head, two eyes shine | `heroes.json` "others" emptied |
| 6 | People walking, sitting, lying | F before somebody who stands; `found`, then up the lighthouse | nobody slides, Yarrow lies in her bedroll | |
| 7 | The lamp that turns (its light moves about once a second), many lamps at night | `/rpg home stage 5`, `/rpg home night` | no flicker over the island, a frame rate he can bear | `"lamp"` out of `home.json`; `STAGES` in `tools/home.py` shortened |
| 8 | Seats and doors by F, chests and beds shut | F on a bench, on a chest | he sits; the chest stays shut and Tally says whose it is | |
| 9 | Words over the gate, the shelf, a stone, a person | walk up to them | they cover no face and no plate | |

`/rpg home forget` begins again, `/rpg home won` and `lost` lay a run down without playing it.

## What the lead must do
1. Move `join/all` to this head. `CommandPermissionTest` must be red on 9d10b05 (its list has no `home`; read, not run there) and is green here.
2. On the join: the suite (with `TablesTest`), then `homewalk 1`, `homewalk 2 --keep` and one `journey` to its end.
3. `docs/first-boot.md`: the table above, or one row that points here. Tech notes: `home/TECH.md`. The camps can stand Tally at their `keeper` spot now (role `Rpg_Hero_Tally`).

## What is left
- Of the design, not built: burdens at Tally's table, choosing whose thing one goes for, the lighthouse's look at the next road, a yard to train in (its dummies stand), the book of beasts, chests with what the band brought, friends by the bell, a run counted at everybody's home when several walk. Water off the edge was left out: it would never be still.
- Sheets 1 to 5 were drawn before the last words and seats; the island is the same.

## Claude's calls, Angel's to overrule
Every ended run counts, also one that saw no camp. A won run brings the thing of somebody who walked, in the shelf's order. Kit, Amos, Quince and Yarrow cannot be asked along yet: the band has no ranger's seat and the player is its mage; they say so. Chests, beds and benches at home stay shut.
