# y4-blows: how a blow lands, and the great moves of the big ones

Branch `lane/y4-blows` at `a1cb2a87`, with `join/090` merged as it was at 02:18 (it has moved on by 7 commits since; tried at the end: one conflict, in `foe_takes.json` alone, which is generated: take either side and write it anew). Boards for Angel: `great_moves.png`, `before_after.png` (12 blows), `before_after_2.png` (6 more); films: `great_stare.gif`, `furnace_spin.gif`, `five_blows.gif`. All of it is our art on our stand-ins.

## What there is
- **46 landings** (`design/render/blows6.py`), each opening in a shape of its own, so that the first tenth of a second says what hit. Seven of them replace old ones (blunt, earth, blade, claw, bite, ice, light), and the critical is new too: it was a white star over everything, now it is one long cut that leaves the blow in sight.
- **10 second beats** on the ground under a heavy blow, a critical and the blow that ends a life (`look.json` `under`): cracks with slabs, a furrow, a ring of flames, ferns of rime with crystals, a black pool, a sour one, a sun's petals, signs, lightning, a ring of dust.
- **24 pieces for eight great moves** (`design/render/scenes6.py`, `tricks.json` `great`): it gathers at the creature while it winds up, it strikes one after another, something is left among the band for one to two seconds. What gathers round a mini-boss or a boss is 1.3 times as large. The Goblin Toss has a landing of its own (stars, a boot, a spoon) and no scene: the goblin that flies is its scene.
- **The band by what they hold**: Warrior's great sword level (Strike, Cleave) or down (Heavy Blow, Execute); Tank's sword, and his shield for the Shield Bash (his plain Strike swings a sword, so it lands as one: the page asked for the shield, the clip decides); Ranger's arrow; Mage's arcane bolt; Healer's small sun.
- With motion reduced: no second beat and no scene, the plain landings alone.

## How it was checked
- Looked at: all 80 pieces on the figure or the grass; 62 of them also in 44 films of real fights at their true time (`reel6.py`). In no film yet: Fiend_Slash, Grave_Hand, Void_Lash, Root_Lash, Big_Fist, Stone_Fist, Web_Snare, Void_Nip, Void_Claw, Void_Club, Spore_Pop, Boot, Fire_Spray, Sand_Burst, Signs, Bile_Gathers, Bile_Splash, Bile_Pool.
- Tests on the merged tree, by class as asked, not the whole suite: `PropAssetsTest`, `StageDataTest`, `LookTest`, `TricksTest`, `LandingTest`, `LandsTest`, `BarTest`, `SoundTest`, `TakesTest` and, after the takes were written anew, `FoeTakesTest`: all green.
- New test `PropAssetsTest.everyBlowOfAnEnemyHasItsLanding`: every blow of the 36 creatures is named and in the pack.
- `new_to_client.py 3d0eedd`: nothing new from this lane (the seven it names are `Rpg_Road_Staff_Flame`'s, not mine).
- Validation boot here (`boot_here.py pack`): exit 0, 0 faults, on the merged tree.
- **Not seen in his game.** Only that can show: how bright the client's own bloom makes the whites; whether two pictures at one depth flicker where a landing, a critical and the Kill lie over each other (they hang at 30, 40 and 34 texels); whether 30 to 60 nodes a piece cost him frames.

## The red test you named (`Rift_Row`, 3.17 against 3.564)
The row was wrong, not the clip. My kit took the last key at or before the frame, as the test did when I began; lane y2 has since taught the test to measure between the keys. The kit now measures the same true pose (`blowkit6.reach`). Ten rows of `props.json` changed their `tall`; no clip and no picture did. `Furnace_Wheel` passes. The export itself now refuses a piece that hangs too low or is too wide, and `tools/props_check.py <repo>` in this folder checks the shape rules for every prop at once in two seconds.

## What to know when you merge
- `props.json` and `foe_takes.json` are generated: after a merge run `prop3.py export`, then `FoeTakesTest -Dtakes.write=true`.
- `prop3.py`: its table lost eight entries (they are in `blows6.py`), and `export()` calls `blows6.export` and `scenes6.export`.
- Java: `Look.under`, `EffectCue` (`land`, new role `scene`), `Tricks.great`, one call in `StagePlayer` beside `tricks.shoots`, `Cue`'s page. Everything else is data.
- Taught to the film tools: `Board` (what lies under, scenes, their size), `Reel` and `FormSheetTest.frame` (ground props at the feet, a twin for the band), `reel6.hit`, `forms_sheet.hit` (draws any `Rpg_Prop_` from the pack).
- `docs/design/enemies-stage.md` now lists every landing and every great move; `rules/tools/foes_stage_d20.py` writes it.
- For `docs/status.md` and the log: 46 landings, 10 second beats, 8 great moves; `Look.lands` covers every blow of all 36 creatures.

## What I need from others, or leave open
- **y3 (waves on the ground)**: Shriek, Rift Roar, Mountain Slam and Great Stare still send the *game's* wave of their element from the creature to the band, under my scenes. The Shriek's is ice, because its element comes from its Chill. A wave of ours in leaf, void, stone and void would join the first beat to the second.
- **y8 (sounds)**: a landing sounds by who strikes and with what, so nothing went silent; the scenes have no sound of their own yet. Moments to give one: `scene` cues, at 1.45 to 1.8 s before the first blow and with it.
- **The Great Stare's beams**: 1,194 nodes stand at its worst moment, over your 900. 711 of them are the beads of `Rpg_Line_Void` (worn5, there before me), 163 are mine. Longer beads would mend it, for the Void Ray as well.
- **The Brute's Burst was not seen in a fight**: the film tool found none in 400 fights with the lands' rules (alone with a Wolf, with a Trork, with a Witch and a Zombie), so I looked at its three pieces by themselves. Its cues go the same way as the other seven's. Worth a look by whoever keeps the rules: does he still burst there?
- **In the pack, but nothing plays it yet:** `Spore_Pop` (the Root Spirit's Spore Cloud is no blow; its moment in `tricks.json` could `show` it over each hero of the row).
- Small things I still see: the bomb's second picture is very white; the Shriek's roots are dense on the heroes for half a second.
- No new Hytale facts, so no `TECH.md`.
- The group is whole. A second round would only be for what his own eye picks out.

## The dearest moves (models and nodes at once, everything on the stage counted; `reel6.py cost`)
| Move | Models | Nodes | Of these mine |
|---|---|---|---|
| Great Stare | 109 | 1,194 | 163 |
| Shriek | 9 | 471 | 342 |
| Mountain Slam | 10 | 393 | 245 |
| Cleave, a critical | 17 | 389 | 238 |
| Downstrike | 12 | 336 | 114 |
| Void Ray | 37 | 333 | 25 |
| Rift Roar | 9 | 308 | 179 |
| Belly Quake | 8 | 286 | 212 |
| Shatter, a critical | 11 | 274 | 123 |
| Heavy Blow, a critical | 11 | 265 | 114 |

## Every move and its landing
Read from the files themselves. "Under a heavy one": what the ground does when it is heavy, a critical or a kill.

| Creature | Move | Its clip | It lands as | Under a heavy one | Its scene besides |
|---|---|---|---|---|---|
| Wolf | Bite | Bite | Bite | Dust_Ring |  |
|  | Pounce | Bite | Claw_Swipe | Furrow |  |
|  | Howl |  | no blow |  |  |
| Trork Warrior | Bite | SwingDown | Axe_Chop | Furrow |  |
|  | Heavy Swing | SwingDown | Axe_Chop | Furrow |  |
| Aberrant Brute | Heavy Swing | SwingDouble | Rot_Fist | Bog |  |
|  | Sweep | SwingRight | Rot_Fist | Bog |  |
|  | Bite | Bite | Rot_Bite | Bog |  |
|  | Burst | Burst | Bile_Splash |  | Bile_Gathers, Bile_Pool |
| Zombie | Bite | Bite | Rot_Bite | Bog |  |
| Ghoul | Bite | Bite | Rot_Bite | Bog |  |
|  | Rend | SwingDouble | Numb_Claw | Rime_Ring |  |
| Skeleton Archer | Shot | GuardBash | Arrow_Hit | Dust_Ring |  |
|  | Volley | GuardBash | Arrow_Hit | Dust_Ring |  |
| Trork Doctor Witch | Hex | CastLeftCharged | Ice_Impact (its element) | Rime_Ring |  |
|  | Dark Mend |  | no blow |  |  |
|  | Kneeling Chant |  | no blow |  |  |
|  | Chants On |  | no blow |  |  |
|  | Gets Up |  | no blow |  |  |
| Trork Chieftain | Crush | SwingDown | Axe_Chop | Furrow |  |
|  | Sweep | Whirlwind | Blade_Slash | Furrow |  |
|  | Heavy Swing | SwingDownLeft | Axe_Chop | Furrow |  |
|  | Howl |  | no blow |  |  |
|  | Earthsplitter | SwingDown | Rift_Hit |  | Rift_Rises, Rift |
|  | Stays Down |  | no blow |  |  |
|  | Rises |  | no blow |  |  |
| Trork Sentry | Spear Throw | Stab | Spear_Hit | Dust_Ring |  |
|  | Boot | GuardBash | Boot | Dust_Ring |  |
| Spider | Fangs | Bite | Venom_Bite | Bog |  |
|  | Silk Thread | Bite | Web_Snare | Dust_Ring |  |
| Fen Stalker | Claw | ScratchLeft | Claw_Swipe | Furrow |  |
|  | Long Leap | ScratchLeft | Claw_Swipe | Furrow |  |
|  | Rake | ScratchLeft | Claw_Swipe | Furrow |  |
| Mosshorn | Horn Toss | RamImpact | Ram | Quake |  |
|  | Stampede | RamImpact | Ram | Quake |  |
| Root Spirit | Root Lash | SporeGas | Root_Lash | Bog |  |
|  | Spore Cloud |  | no blow |  |  |
| Hedera | Thorn Rake | ScratchLeft | Thorn_Rake | Dust_Ring |  |
|  | Shriek | Scream | Root_Grip |  | Roots_Gather, Root_Tangle |
|  | Sprout |  | no blow |  |  |
| Goblin Scrapper | Club | SwingLeft | Blunt_Blow | Quake |  |
| Goblin Thief | Light Fingers | SwingUpLeft | Sand_Burst | Dust_Ring |  |
|  | Packs Up |  | no blow |  |  |
|  | Slips Away |  | no blow |  |  |
| Goblin Lobber | Lit Bomb | Throw | Bomb_Blast | Blaze |  |
|  | Stone Toss | Throw | Stone_Hit | Quake |  |
| Goblin Miner | Pick Swing | SwingDown | Pick_Point | Quake |  |
|  | Downstrike | DownstrikeCharged | Pick_Point | Quake |  |
| Goblin Guardian | Door Shove | GuardBash | Door_Slam | Quake |  |
|  | Door Slam | SwingDownHeavy | Door_Slam | Quake |  |
| Goblin Burner | Fire Spray | GuardBash | Fire_Spray | Blaze |  |
|  | Cooling Off |  | no blow |  |  |
| Goblin Mace | Great Mace | MaceSlam | Iron_Blow | Quake |  |
|  | Out of Breath |  | no blow |  |  |
| Magma Toad | Headbutt | Headbutt | Ram | Quake |  |
|  | Long Tongue | Tongue | Tongue_Lash | Dust_Ring |  |
| Firesteel Golem | Iron Fist | SwingLeft | Iron_Fist | Quake |  |
|  | Furnace Spin | Spin | Fire_Burst | Blaze | Furnace_Gathers, Furnace_Wheel |
| Feastmaster | Big Fist | PunchLeft | Big_Fist | Quake |  |
|  | Belly Quake | Slam | Quake_Hit |  | Belly_Gathers, Quake_Row |
|  | Dinner Bell |  | no blow |  |  |
|  | Goblin Toss | GrabMinionThrow | Splat |  |  |
| Goblin Food Bearer | Serves |  | no blow |  |  |
| Void Larva | Nip | Bite | Void_Nip | Void_Ring |  |
|  | Hatches |  | no blow |  |  |
| Void Crawler | Claw | ScratchLeft | Void_Claw | Void_Ring |  |
|  | Burrow |  | no blow |  |  |
|  | From Below | Bite | Eruption | Void_Ring |  |
| Voidtaken Goblin | Club | SwingLeft | Void_Club | Void_Ring |  |
| Void Spectre | Cold Hand | ScratchLeft | Cold_Hand | Rime_Ring |  |
|  | Drift |  | no blow |  |  |
| Void Eye | Void Ray | Blast | Void_Tear | Void_Ring |  |
|  | Great Stare | Blast | Stare_Opens |  | Stare_Gathers, Stare_Row |
| Void Necromancer | Grave Bolt | CastPushCharged | Grave_Hand | Void_Ring |  |
|  | Call Back |  | no blow |  |  |
| Void Tentacle | Lash | BiteLeft | Void_Lash | Void_Ring |  |
| Void Fiend | Green Blade | SwingLeftHeavy | Fiend_Slash | Void_Ring |  |
|  | Headsman | SwingDownHeavy | Green_Blade | Void_Ring |  |
| Voidtaken Bear | Swipe | SwipeLeft | Void_Claw | Void_Ring |  |
|  | Stomp | ConeSlam | Void_Stomp | Void_Ring |  |
|  | Rift Roar | Roar | Rift_Rip |  | Rift_Gathers, Rift_Row |
| Void Guardian | Stone Fist | SwingLeft | Stone_Fist | Quake |  |
|  | Mountain Slam | GroundSlam | Boulder_Falls |  | Slam_Rises, Rubble_Row |
| Great Void Eye | Void Ray | Blast | Void_Tear | Void_Ring |  |
|  | Great Stare | Blast | Stare_Opens |  | Stare_Gathers, Stare_Row |
|  | Reaches Out |  | no blow |  |  |
