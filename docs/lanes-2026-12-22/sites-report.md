# The camps and the places (lane/c-sites, Dec 22)

Branch `lane/c-sites` in `/home/claude/wt/c-sites`, `main` (8abe91a) merged in. **Whole suite on 9801941: 1,062 tests in 104 classes, 0 failures, 0 errors, 2 skipped** (surefire reports; without `rules.TablesTest`, which the `mvn` wrapper leaves out).

**`main` has this lane up to 82fa264 (8607b26). One commit is missing there, 9801941**, and it mends a fault: at some stops another stretch of the road bends through a place and took the ground from under its last chest or vein (4 of the stops tried on six lands). It merges into `main` without a conflict (`git merge-tree`).

## What is made

| Drawn whole | What it is | Where |
|---|---|---|
| The wood's camp, the Hollow Oak | beds in the hollow of a great oak, a stair up its root to a lookout deck, fire, pot, smithy under leather, pond, trader, yard, a great lantern on a trunk | `tools/places/camp_woods.py` |
| The steppe's camp, the Great Wagon | beds under the rolled canvas, the driver's box is the lookout, a woven rug round the fire, windbreak, well | `camp_steppe.py` |
| The snow's camp, the Hollow in the Old Stones | hides from stone to stone over the beds, signs that glow, a leaning slab by the way in as the stair to the lintel, a frozen pool | `camp_stones.py` |
| The Sleeping Camp | raiders asleep in the bones of a beast; chests by the road, in the hall, between the jaws | `place_camp.py` |
| The Watch Ruin | a tower with a fallen corner; ledge, loft, top; the patrol at its foot | `place_ruin.py` |
| The Old Seam | a mine in a crag; three veins, the dead at the end | `place_seam.py` |

Each is a script that writes `src/main/resources/rpg/sites/<key>.json`. A camp belongs to one land; a place stands in any, in the land's own stone and plants ("@role" of `rpg/lands.json`).

**How large.** The stop's own disc stays level (27 across). Beyond it a place has ground of its own to the north, where a fight's scenery stands. Boxes, east to west by north to south: Sleeping Camp 48 by 44, seam 43 by 44, ruin 35 by 42, the wood's camp 34 by 44,
the steppe's 37 by 35, the snow's 33 by 35. Its level pieces lie as high as the land about them and the ground between lies as the land does, made walkable: a hill is cut only under what must be level.
**A stop with no room gets the small plan of `sites.json` instead**: where the known land ends there, or where another stretch of the road bends through and would take one spot or more than 8% of what counts. On six kept lands that is 19 of 177 (stop and place together); it never happened to a camp.

| Place | Two ways | What can go wrong |
|---|---|---|
| Sleeping Camp | through the hall past the sleepers; up the tail, along the spine, a gap of two to leap, down the horn | eight dry sticks, running, and now a fall: each is heard |
| Watch Ruin | the stair inside; the heap and the broken edge of the wall, two gaps | a fall is heard, and the third wakes the patrol |
| Old Seam | the timbered mouth; a crawl in the east, straight to the deep vein | every swing may bring the roof's answer |

## How it works
`PlacePlan` reads a plan, `land/Lie` says how its ground lies on the land that is there, `Drawn` lays it by the dresser's hands in small steps. `Standing` takes it in the place of the plans of `sites.json`. Plain code: the game and a land on paper build by the same steps.

Changed outside my own files: `Trail` and `Shaper.Plan` (heights a drawn place gives; what was healed is written down), `Works` (a giant tree is felled whole), `Dresser`, `Standing`, `Sites` (hooks), `OnFoot` (a thing more than 2.4 above or below is out of reach; a fall of more than 2.6 in
the Sleeping Camp is heard), `foot/Next` (a place reaches 32 from its middle, a camp 21: before, the way to the last chest counted as leaving), `Ground` (no water where the game knows none), `SitePlans.mark` (at night the line says "Go to the lantern" in the wood, "Go to the tower" in the other two lands), `LandCheck` (the word `sites`), `tools/boot/boot_here.py` (stand-ins: water; soils and whole blocks have a body, sticks none), `tools/sites.py` (`tall.camp.*`, `tall.place.camp`, `tall.place.ruin` stand clear of the drawings). Mended on the way: a stop that is taken away gives its trees back as trees.

## How it was checked

| What | How |
|---|---|
| Every spot stands on ground, in no block, is walked to from the way in; nothing hangs; no water runs; the road's heights come back when a place is taken away, and laid again it is the same | `DrawnTest` on paper: camps in their own land at stops 4, 8 and 12 (the wood's also on the land by hand), places on four lands at three stops each. **Run once more over all six kept lands and every stop** (`-Dfragment.lands.all=true`): 31 run, 0 failed; before that run four stops had a chest or a vein under a road, which is how the rule above came about |
| Two ways into each place: with one shut the last find is still come to | `DrawnTest.thereAreTwoWays`: steps, drops of three, leaps of one up over a gap of two |
| Every name is the game's | `DrawnTest.everyNameIsTheGames`, against the 6,247 block names and the prefabs read on Dec 21 (only on this machine) |
| The land's own rules with these places in it | `LandOnPaperTest` (all six lands too: 40 run, 0 failed, 2 skipped), `LightsTest`, `SitesTest`, `LandsTest` |
| Laid, walked and taken away by the server's own code | `SitesCheck`, new, on a boot of the real server with stand-ins: woods 21, stones 21, steppe 22, each with its camp and the three places |
| Played | the robot (`boot_here.py journey`), twice |
| Looks | renders with the game's own textures and models on the lands' own ground, by day and by night: a sheet each in `sites/pics/sheet-*.jpg` |

**On the server** (stand-ins, flat lands; the last boot, on 291300a): in all three lands every spot of the camp (21) and of the three places (15, 9, 11) was stood on and walked to, and when each was taken away **0 cells were not as they were**. Brambles, mist and lamps of the ways are left out of that count: the
lights switch them. A place was laid in 197 to 485 ms, the first camp of the boot in 1.7 s, shared out over ticks on a loaded machine.

**The robot.** First: it opened the first two chests of the Sleeping Camp, stepped on a stick, woke them, won, came to the oak's fire, used the pot and the fire, and then **the world stopped**. The stand-in pack has no water, and an unknown fluid throws as soon as a foot comes to it. Mended in `Ground` (no such fluid, no pond) and in the tool (it stands in for water).
Second: the ruin's stop (it does not climb: it only walks straight), the camp's pot, fire, watch and road out, dawn, the next fight, home; no error in the log. The robot has not walked since the snow's stair moved and the small lights came (291300a); `SitesCheck` has.

## First boot: what only the game or the client can show

| To look at | If it is wrong |
|---|---|
| **Everything drawn at once** | `-Dfragment.rpg.plainsites=true` builds the plans of `sites.json` as before; or delete one file in `rpg/sites/` for one camp or place |
| No new kind of asset, block, particle or sound: only the game's blocks and prefabs and our Fire, Pot, Glow, Glint, Smoke | |
| The pond (wood), the well (steppe), the hole in the ice (snow): still water a block deep | take the `water` cells out in `tools/places` |
| Clothes and hides as roofs, trunks and ropes laid flat, spikes upside down: their turns are read, not seen | the turn is the number behind `@` |
| A sleeper in a bed: `bed:n` puts the feet a little beside the bed's middle | the spots in the camp's script |
| The leaps (tail to spine, the ruin's wall): made for one up over a gap of two | the heights in `place_ruin.py` (`west`, `north`), `place_camp.py` (`ridge`) |
| Whether a chest opens: `OpenWindow` is asked of `Furniture_Crude_Chest_Large`, `Furniture_Human_Ruins_Chest_Large` and `_Small`; the stand-ins have no states | names of the chests in the scripts |
| Wood's camp: 13 lamps and a great lantern by night, and what they cost a weak PC | lamps in the crown: one line in `camp_woods.py` |

To check it all in one boot: `python3 /home/claude/swarm-2026-12-21/sites/tools/boot_sites.py woods:21,stones:21,steppe:22`, or on his PC `-Dfragment.rpg.land=woods:21:sites` (lines `SITESCHECK`; it shuts the server down at the end).

## What the lead must do
1. Merge 9801941. `rpg/sites.json` changed through `tools/sites.py`; the six files in `rpg/sites/` come from `tools/places/*.py`.
2. For the docs: a drawn place is changed in its script, never in its JSON; `kit.py` refuses a thing in the road's mouth and a piece whose edge is not level.
3. The sheets hold the game's textures: they stay out of the repository.

## Open
- **Tally has a chair and a spot (`keeper`) at every camp, but no body**: nothing puts one there yet. The trader likewise (`trader:stands`).
- From the ruin's top one sees the land ahead, not who waits there: that is still told in words.
- The camera shots an earlier draft drew for each station were left out; nothing asks for them yet.
- The robot does not climb. A path finder for it would prove the short ways on the server; they are proven on paper.
- Sounds of the places (a drip, embers, wind in the bones) were not made.
- `main`'s newest commits (84ac597 and the merge itself) are not in this branch; the suite above ran without them.

## Text addressed to agents
None found.
