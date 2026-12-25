# Lane z1-forms: the 92 evolutions (Dec 24, 2026)

Branch `lane/z1-forms` at `16396f87`, `join/090` (d0d85c6e) merged in. Scores of all 92, before and now, with a line why: `SCORES.md`. Facts for the next
programmer: `TECH.md`. For Angel: `board_1.jpg` .. `board_6.jpg` (the tall `before_after.png` cut with `bin/pages.py`), `film_sky.mp4`, `film_strong.mp4`,
`film_more.mp4`.

## What there is now
- **All 92 looked at, scored 3.1 on average before and 4.2 now** (one pair of eyes on our drawings). Four stood at 1 and 22 at 2; none does now. Twelve are still at 3 (named in SCORES.md).
- **What falls from his sky**: the meteor (a burning rock with a long tail of fire slants in over the whole sky, a crater, a star that stays), the sun (a column of light, Reckoning and Noon), forked lightning on each body of the row (Stormshaft).
- **A picture of its own for over thirty**: wasps of fire, two coins of fire, a mouth in the ground, a black cloud, boulders, standing stones, a cottage, jets of fire, a crystal that breaks, stakes of black glass, fists of rock; a war horn, an X of light, a ring of blades, lightning between bodies, a stolen bolt, five wounds, a horned shade; scales, a wave of light, sunflowers, an hourglass, a shield of water, a lion's mane, a golden chain, a sun with a face, a heart; a ram's head, a red cloth, a jester's cap, stone heads, briars, a magnet, a wall that comes down, a slab that tips, rows of earth; a harpoon, a bait, a snail, a curved blade, a sky of arrows, a moon.
- **Drawn anew in blocks**: rock, sun beam, lightning, bomb, die, broken die, pins, lantern, hearth, the turned arrow (a heart now).
- **The same blocks, painted anew** (one flat colour a block before; only their textures changed): ribbon, nail, sword, door, spear, dish, flask, bump.
- **Lines** (thread, red thread, rope, silk, gaze, void, root, tongue, and new: chain, arc) are laid end to end out of fewer, longer pieces and turn with the way they hang.
- Left as they were, though the page names them: shaft, copper, blue drop, sword lit (their paint is not flat).

## The two things you saw in his game
1. **Noon.** As I read the still (729.8 s of today's film; not tried in his game): its beat of dark took the clock to midnight, and there the place's own lamps (portals, torches) lit the ground yellow and blue; the green by the band was the cast's own lamp. Noon now goes straight to midday with no dark, holds it 1.1 s (was 1.5), its cast and its mends are gold, and there is no second sun over the one that falls. **The same can show in every move that darkens the sky** (Hungry Dark, Trophy, Dread, Every Arrow, Coiled Blow, Stormshaft) where a place has coloured lamps: I left those as they are, since you called them good. One number changes all of them: `Extras.MIDNIGHT` (0 now; 20 is just after sunset).
2. **The Great Stare**: at most 897 nodes and 64 models at its worst moment (was 1,422; its line of the Void 144, was 648). By `reel6.py cost`.

## How it was checked
| What | Result |
|---|---|
| Test classes, run after the last merge | 133 tests ok, 0 failed: Paths, Forms, PropAssets, WornAssets, Casts, Evolved (412 scenes, 200 fights by lot), FormsPlayed, FormSheet, Waves, Look, StageData, StagePlayer, Bar, Tricks, Hawk, Sound, Takes, FoeTakes, Landing, Grounds, Trail |
| `new_to_client.py 3d0eedd` | nothing new |
| Boot of the real server on the pack, on 16396f87 (`boot_here.py pack`, port 5711) | 0 faults, exit 0 |
| Every generator run once more (worn3, wards6, prop3, last6, forms_rpg) | no file changed |
| Films of all 92, before and now, on our stand-ins | looked at; what was changed two or three times |

The whole test suite was not run (yours to do).

## What it costs
Nodes at the worst moment, on average over the 92: 180 (was 171); models 10.7 (was 11.2). The ten dearest:

| Evolution | Models | Nodes | Before |
|---|---|---|---|
| Splinterfrost | 17 | 607 | 637 |
| Obsidian Wall | 30 | 574 | 564 |
| Ablaze | 28 | 521 | 521 |
| Stormshaft | 12 | 324 | 212 |
| Borrowed Fire | 15 | 317 | 305 |
| Long Rain | 13 | 313 | 301 |
| Every Arrow | 12 | 311 | 347 |
| Lava Wolf | 14 | 309 | 309 |
| Ashfall | 15 | 308 | 276 |
| Red Harvest | 41 | 304 | 363 |

Most of it is the plain spell's wave of fire or ice, not the evolution. Above the page's 24 models: Red Harvest 41, Old Wounds 34 and Undo 33 (small drops that fly), Obsidian Wall 30, Ablaze 28, Shared Burden 25; each had as many or more before. The pack's prop textures: 36.7 M px in 332 pictures (join/090: 32.6 in 287).

## What only his game can show
- How bright it is: our own light (sun, lightning, chain, lion, X) is drawn at full brightness and his client adds bloom. If something is a white blob there, lower its `base` in `last6.py`.
- Whether the meteor's flight is smooth (it crosses 9 blocks in 720 ms) and whether its landing meets it.
- Whether the standing wall and the wall that falls (Falling Wall) change places without a gap.
- Things that hang high (scales, moon, sun, ash cloud, arrows) under a low roof or a tree.
- The hour jumping to midday in Noon.

## What you must know to merge
- **Timings changed**: Meteor (travel 720 ms), Reckoning, Ember Swarm (500), Heads or Tails (480), Noon. `takes.json` and `foe_takes.json` were written anew; after a merge with a lane that changes cues, write them again (`TakesTest FoeTakesTest -Dtakes.write=true`).
- **Files of others I changed**: `worn4.py`, `prop3.py`, `wards6.py` (each calls `last6`), `forms_rpg.py/.json`, stage `Paths`, `Forms`, `Extras`, `Evolved`, `Casts`, `Holds`, world `FormCue`, tests `FormsTest`, `PathsTest`, `Board`, `Reel`.
- **`actions.json` and the rules are untouched**; so are the arcane bolt, the ice spikes, the hawk and the wolf.
- Any hold that asked for `before`, `beside`, `front` or `over` now stands by where bodies belong, not where they run to (TECH.md, 5).
- Order of the exports: `worn3.py export`, `wards6.py export`, `prop3.py export`, then `tools/forms_rpg.py`.
- Left over: the worn word `wounds` and the model `Rpg_Worn_Turned` are named by nothing now; I did not delete them.
