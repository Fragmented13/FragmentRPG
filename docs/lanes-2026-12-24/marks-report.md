# y3-marks: what sits on a body, what the ground does

Branch `lane/y3-marks`, `join/084` merged in (nothing newer there at 02:06). Everything of my page is in; what I would do in a second round is at the end.

## What there is now

**Statuses (item 1).** Drawn again in blocks and light, on persons and beasts: burn, deep burn, chill, **frozen** (new: the plate's word "frozen" had no picture), numb, stagger, dizzy, dazzled, buffet; quarry (`marked`), target, charge, thorns, wounds, ash, mist, cloud (spores), petals, bared, turned, coin, trail. Each has its own shape: flames on coals; ice grown up the legs; a wall of ice to the chest; a chain and ball; stars and stones; a sun behind the head; ribbons of wind; a paw print; brambles; banks of mist; spores as fine dust.

**Waves (item 2).** Twelve looks, each with its own way of going: fire, ice and earth roll row by row; storm jumps from side to side; wind walks in whirls; light runs in a file to each body; void closes in from outside; arcane draws a ring round them; spores and arrows come here and there; a blast and a hole for what drops. The wave sets out low between the band's feet in the wind-up and surges as the blow is let go, so **`actions.json` is as it was**: no timing of the Motion tab moved.

**The ground (item 3).** Low flames over burnt cells, needles and glints over ice, motes over blessed ground, puffballs over spores, flakes over ash, violet threads in a shadow; they come and go with the ground. `Soil_Grass_Burnt` and `Soil_Grass_Cold` are gone from `ground.json` (in his film of Dec 23 they showed bright green).

**A told blow (item 4).** A rim of red gold, teeth inward, under everyone it will reach. It tightens with each turn that begins and goes white in the last half second. Its maker stands in a crown of red-gold fangs; a broken blow leaves him dizzy. The interface's badge is untouched.

**Turn, aim, death (item 5).** A thin gold ring goes round whoever acts. A cut gem hangs over the one aimed at until the blow lands: red gold on a foe, blue-white on one of ours. The fallen lie 1.5 s (until now 4 s; one of the great ones still 4 s, for its scene), then break into dust, bone, wood, black glass or coals, and a small light leaves them, 1.2 s.

No system of the game's is left for `ring`, `target`, `down`, `ground`, `stay-unit`, `stay-ground` or the auras; the entries are out of `look.json`.

## How it was checked
- Tests, last run on the committed state: 19 classes, **107 ok, 0 failed**: WavesTest, WaveAssetsTest, WornAssetsTest, PropAssetsTest, WearTest, MarkedTest, GlowsTest, StagePlayerTest, BarTest, ClipsTest, GroundsTest, LookTest, TricksTest, FormsTest, FormSheetTest, FoesPlayedTest, FormsPlayedTest, PlateTruthTest, EvolvedTest. **The whole suite was not run** (your word of 01:40).
- `StagePlayerTest`: four expected lists changed on purpose: the gem's cue (`MARK target`) is new for a band member's move at one body, and the wave's cue now starts in the wind-up. Say if the Motion tab should be told.
- `new_to_client.py 3d0eedd`: nothing new for models, clips, particles, `.ui`. It names 7 keys of `Rpg_Road_Staff_Flame.json`, which came with `join/084`, not from here.
- `boot_here.py pack`: 0 faults (run before the last redraw of the spores' haze and the light's size; neither adds a file).
- `boot_here.py forms`: 92 of 92 evolutions played through a whole fight, no fight left open. `boot_here.py film 1`: 8 takes of the first land's creatures shown to a robot on the real server, 0 lines that speak of a fault, no model of ours missing. I did not check whether a wave or a death was among those takes, so those two are proven by tests and films only.
- Films with `reel6`, all looked at: `s_*.png`, `w_all.png`, `f_all.png`, `moments.png` in this folder.

## What it costs (whole scene at its worst moment, `reel6 cost`)
| Lava Wave with | models | nodes | of them the wave's |
|---|---|---|---|
| ice | 30 | 870 | 672 |
| arrows | 27 | 810 | 612 |
| light | 29 | 758 | 560 |
| earth | 29 | 738 | 540 |
| spores | 25 | 614 | 416 |
| fire | 32 | 612 | 414 |
| arcane | 23 | 562 | 364 |
| void | 26 | 419 | 221 |
| storm | 21 | 378 | 180 |
| wind | 13 | 282 | 84 |

All are under 900 nodes. **Seven of the ten are over 24 models** (25 to 32), because the burns and hits stand at the same time; a wave alone never has more than 24 cells. If his machine still runs hot, lower `most` in `ROWS` of `marks6.py`.

The ten dearest evolutions (nodes / models): Obsidian Wall 564/31, Ablaze 469/26, Splinterfrost 418/19, Night Watch 340/10, Red Harvest 329/53, Hungry Dark 290/28, Lava Wolf 246/13, Weightless 238/11, Ashfall 225/13, Shared Burden 199/33. Red Harvest's 53 and Shared Burden's 33 are threads and motes, not mine. Others: Inferno 527/28, Explosion 199/9, the Chieftain's Crush 236/10, a plain Strike 190/8, a whole fight at its worst 730/30.

## What only his game can show
- How bright the fullbright pieces bloom: the white rim, the gems, the light's pillars.
- Whether 1.5 s is long enough for the game's own fall to end before the body breaks (`Waves.LIES`), and where a corpse lies beside its feet: the pieces start at the feet.
- Whether a rim or a ring sinks into uneven ground: they lie at the height of the feet, 2 to 3 texels up.
- The frame rate in a wave with burns on four bodies.

## To merge
- **y2**: `worn4.export()` has a line `W.WORN.update(marks6.WORN)`; theirs will be beside it, keep both. I left ward, stone, stoneskin, plates, slabs, fists and face to them.
- **y1**: `EffectCue`, case `travel`: at nobody in particular it asks `WaveCue.send` first and falls back to nothing. Long Rain, Every Arrow and Borrowed Fire still fly their own shots.
- **y4**: `marks6.OF` gives waves to Dirge, Burst, Shriek, Rift Roar, Great Stare and Black Hole; take a name out where you have a scene for it. Any form can ask for a wave by its word: `plan.effects.travel` in `forms_rpg.py`.
- After a merge run `python3 worn3.py export` in `design/render` (13 s): it writes `worn.json`, `waves.json` and all models.
- `world/AuraCue` is gone; `stage/Marked`, `stage/Glows`, `stage/Waves` and `world/WaveCue` are new. `Board`, `FormSheetTest.frame` and `Reel` know them. `-Dwave=ice` films any move with another's wave.
- `Rpg_Threat` and `Rpg_Chill` (`tools/fx_rpg.py`) are played by nobody now; I left them in the pack.
- `/rpg check 21 reel fights` no longer shows what stands round a body; `/rpg check 23 worn winding` (or `warned`, `dizzy`, `turn`, `aimed`) does.

## A second round, if you want one
- Not redrawn: pins, lantern, ribbon, nail, copper, hearth, bomb, blue drop, bump, die, cracked die, sword, sword lit, door, spear, dish, flask. They are things of single evolutions, and flatter than the rest.
- Tremor, Upheaval and Ripple lift the ground's blocks but throw nothing up; the earth wave would suit the first two.
- Two lights leave a dead body: the kill's own at the blow, mine 1.5 s later. One of them may be enough.

## For Angel
`before_after.png` (tall, for a phone); `waves.gif`, `waves2.gif`, `told.gif`. Our own stand-ins and drawings only.
