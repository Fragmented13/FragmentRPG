# The enemies of three lands on the stage: each trick, with what it is shown

Made by `rules/tools/foes_stage_d20.py` from `src/main/resources/rpg/tricks.json`, which `stage/Tricks.java` turns into the stage's cues. Change the file and run it again. What the
tricks do is `enemies.md`; what the rules tell is `enemies-events.md`. The creatures' bodies (clips, contact times, sizes, voices, landings, pictures) are in `clips.json`, `clip_times.json`,
`look.json` and `actions.json`, held by `LandsTest`; `/rpg check 21 reel foes1`, `foes2`, `foes3` plays a land's creatures one after another.

**To look at all of it: `/rpg check 21 foes`** (a land: `foes 1`; one creature: `foes Spider`): a short take of each trick on bodies that stand there for it (section 5).

**Nothing here was seen in the game yet.** Every name is held to its part by `TricksTest`, every sound was measured, and 126 fights are played on a board without the game (`FoesPlayedTest`):
whenever an order is asked for, everybody stands where the rules have them.

## 1. What stands while a trick holds

`Tricks.holds(creature, state, party, foes, at)` reads it off the state and gives only what has changed. So a mark that passes to another hero, a creature that falls and a fight
taken up in its middle come out right by themselves.

| Creature | When | Part and look |
|---|---|---|
| Trork Doctor Witch | while she chants | worn: `lantern` on each of the others |
| Trork Chieftain | - | the pose `broken`, by the word on his plate |
| Trork Sentry | while it is without it | worn: `spear` on itself |
| Spider | while it has somebody | line: `silk` from itself to the hero it has |
| Fen Stalker | - | it stands at the band's backs (MOVE `among`) |
| Mosshorn | while it shows Stampede | ground: `track` from it to whom it aims at |
| Root Spirit | while the cloud lies | ground: `spores` under that row |
|  | while the cloud lies | worn: `cloud` on that row's heroes |
| Hedera | - | a root each time she is fed |
| Goblin Scrapper | - | it cowers (today's word and pose) |
| Goblin Thief | while it has your potion | worn: `flask` on itself |
|  | while it has your mana | worn: `blue drop` on itself |
| Goblin Lobber | while it shows Lit Bomb | worn: `charge` on itself |
| Goblin Miner | while the pick is stuck | ground: `cracked` under itself |
| Goblin Guardian | while the door holds | worn: `door` on itself, as many as are left |
| Goblin Burner | - | today's Burn |
| Goblin Mace | - | the marks under both front rows (`threaten`), its own too |
| Magma Toad | - | the hero stands in front (MOVE `pulled`) |
| Firesteel Golem | always | colour: heat: 0 `cold`, 1 `heat1`, 2 `heat2`, 3 `heat3` |
| Feastmaster | - | its word on the plate |
| Goblin Food Bearer | always | worn: `dish` on itself |
| Void Larva | as its turns run out | size: swell: 2 `1.2`, 1 `1.45` |
| Void Crawler | while it is under the ground | it is under the floor |
|  | while it is under the ground | ground: `mound` under the hero it has, else under itself |
| Voidtaken Goblin | always | worn: `bump` on itself |
| Void Spectre | while it is mist | worn: `mist` on itself |
| Void Eye | while it has somebody | line: `gaze` from itself to the hero it has |
| Void Necromancer | - | nothing stands |
| Void Tentacle | - | its word on the plate, and who can be aimed at |
| Void Fiend | while it shows Headsman | worn: `marked` on whom it aims at |
| Voidtaken Bear | once it has learnt | colour: hide: fire `fire`, ice `ice`, earth `earth`, storm `storm`, light `light`, blade `steel`, arrow `arrow`, spell `spell` |
| Void Guardian | while the blade is in it | worn: `sword` on itself, as many as are left |
|  | while it is bent over | worn: `sword lit` on itself |
| Great Void Eye | while it has somebody | line: `gaze` from itself to the hero it has |

Besides: the word of the trick stands under its creature's bar (`rules/foes` `Plates.word`; a hero in it by the name on his plate), and what a creature does and what to do about it on its card.

Moves that are a line from whoever makes them to whom they hit, as they land: Long Tongue `tongue`, Void Ray `void`, Great Stare `void`, Silk Thread `silk`.

## 2. What happens once

`Tricks.moment(told, party, foes, at)`: from the moment of the blow or the turn that brought it. The word over the body is the rules' (`over` in `foes.json`); *over* says over whom
it stands where that is not the creature itself. Times are ms after the moment. *What stands*: something of section 1 comes, goes or counts with it.

| Event | To be seen | Parts | Sound (SFX_) | Word |
|---|---|---|---|---|
| `JOINS` | it comes in | ground `blown` under itself at 100; Void Tentacle: camera 0.6; Great Void Eye: camera 1.2 | `Root Spirit: Spirit_Root_Spawn`, `Void Tentacle: Tentacle_Void_Spawn`, `Void Larva: Larva_Spawn`, `Goblin Food Bearer: Goblin_Scrapper_VO_Startled`, `Great Void Eye: Eye_Void_Attack_Summon` | - |
| `LEAVES` | it runs off, or dissolves | move `leave` | `Goblin Thief: Goblin_Scrapper_VO_Cackle`, `Goblin Food Bearer: Goblin_Scrapper_VO_Flee` | Gone |
| `HATCHES` | the shell splits | clip `down` | `Cocoon_Break`, `Crawler_Void_Alerted at 400` | Hatches |
| `CALLS_BACK` | the body rises where it lies | motes 5 `mana` from itself to the other | `Skeleton_Spawn_1 at 300` | Called back (over the other) |
| `NOBODY_TO_CALL` | her staff sinks | clip `dazed` | `Fireball_Miss` | Nobody comes |
| `FREED` | the last boss's moment: it straightens, turns round, walks over | at the body `Rpg_Prop_Light_Hit`; camera 1.6; *what stands* | `Golem_Earth_Wake` | Free |
| `RUBBLE` | it falls to pieces | ground `stones` under itself; camera 1.2; *what stands* | `Golem_Earth_Death` | Broken |
| `HELPS` | the giant's blow, once a round, over the whole front row | at the body `Rpg_Prop_Earth_Hit`; clip `hurt`; camera 0.6; number `damage` | `Golem_Earth_Swing_Impact` | -{n} |
| `LAST` | the hero readies himself, the word over him; his cards show the doubled numbers | clip `ready`; camera 0.8 | - | Last one standing |
| `ARMS` | it runs forward; the spear sticks in the ground | move `regroup` | `Trork_Exertion` | Unarmed |
| `ARMED` | it runs back | move `regroup` | `Drag_Weapons_Stone_Small` | Armed again |
| `LANDS_AMONG` | it crouches beside whoever it hit | - | - | In your back row |
| `DRIVEN_OUT` | it leaps back | move `thrown` at 120 | - | Driven out |
| `PULLED` | he is dragged forward by the tongue | move `pulled`: the other | `Toad_Rhino_Magma_Tongue_Impact` | Pulled out (over the other) |
| `TURNS_TO` | its mark moves | - | - | - |
| `STEPS_BACK` | he runs back | move `steps` | - | - |
| `GOES_UNDER` | it digs in; the body is gone, a mound of earth stays | *what stands* | `Crawler_Void_Despawn`, `Dirt_Break at 150` | Digs in |
| `FEELS` | the mound moves under him | *what stands* | `Dirt_Hit` | - |
| `FEELS_NOBODY` | the mound lies still | *what stands* | - | - |
| `FINDS_NOBODY` | it breaks out in front of the band | ground `blown` under itself; camera 0.5; *what stands* | `Crawler_Void_Alerted` | Nobody there |
| `TIES` | a thread from its body to his | *what stands* | `Spider_Alerted_Web` | Tied (over the other) |
| `CUT` | the thread snaps | *what stands* | `Rope_Break` | Thread cut |
| `STEALS` | the flask on its back | motes 4 `mana` from the other to itself (mana); motes 1 `coin` from the other to itself (potion); *what stands* | `Drag_Items_Potion at 300` | Takes {m} |
| `LOOT_BACK` | the flasks roll out | motes 3 `mana` from itself to each hero (mana); motes 1 `coin` from itself to each hero (potion); *what stands* | `Coins_Break`, `Potion_Drink_Success at 500` | {m} back (over the first of the band) |
| `STARES` | a beam on him | *what stands* | `Eye_Void_Alerted` | Stared at (over the other) |
| `HANGS_OVER` | the mark jumps | *what stands* | `Metal_Hit` | Under the sword (over the other) |
| `SPORES` | a green cloud over that row | particles `spores` on that row's heroes; *what stands* | `Explosion_Boomshroom` | Spores (over the first of that row) |
| `CLEARED` | it burns away | *what stands* | `Flame_Break` | Blown away (over the first of that row) |
| `SETTLED` | it sinks | *what stands* | - | - |
| `JUMPS` | a flame leaps across | motes 3 `fire` from itself to the other | `Flame_Ignite at 500` | Fire jumps (over the other) |
| `OUT` | smoke | - | `Goblin_Flamethrower_Extinguish` | Fire out |
| `FED` | a green root from it to her | line `root` from the other to itself, for 1000 ms; motes 5 `leaf` from the other to itself; number `heal` at 520 | `Bramble_Break` | +{n} |
| `DRY` | the root turns brown and falls | clip `hurt` | `Branch_Break` | Dry |
| `OWN_HURT` | a number like any other | at the body `Rpg_Prop_Blunt_Blow`; clip `hurt`; number `damage` | - | -{n} |
| `SERVES` | he eats | motes 3 `light` from itself to the other; number `heal` on the other at 520; *what stands* | `Health_Potion_Drink_Gulps at 400` | +{n} (over the other) |
| `THE_BAND_EATS` | the dish rolls to the band | motes 3 `light` from itself to each hero; *what stands* | `Health_Potion_Drink_Gulps at 400` | You eat it (over the first of the band) |
| `KNEELS` | a ring round her, a light on each of the others | motes 1 `light` from itself to each of the others; *what stands* | `Skeleton_Mage_Spellbook_Charge` | Chants |
| `CHANTS` | the ring beats once | motes 1 `light` from itself to each of the others | `Skeleton_Mage_Spellbook_Charge` | Chants on |
| `HUSHED` | the ring breaks | clip `dazed`; *what stands* | `Glass_Break` | Silenced |
| `RESTS` | it breathes, cools, gets up | - | `Goblin Burner: Goblin_Flamethrower_Reload` | {m} |
| `CRASHES` | it staggers back, stars | clip `dazed`; move `knockback`; camera 1.3 | `Shield_T1_Break` | Crashes |
| `SPROUT_LOST` | the shoot withers | clip `dazed` | `Bush_Hit` | Stopped |
| `FALLS_TO_HIS_KNEES` | the first boss's moment: everything goes quiet | clip `break`; camera 1.2 | `Trork_Chieftain_Alerted` | On his knees |
| `RISES` | a roar | clip `rise`; camera 1.4 at 600 | `Trork_Chieftain_Alerted at 300` | Raging |
| `SCARED` | it shakes | - | `Goblin_Scrapper_VO_Scared` | Scared |
| `PACKS` | it ties its sack | - | `Goblin_Scrapper_VO_Dig_Find` | Packs up |
| `DROPS_IT` | a blast in its own row | at the body `Rpg_Prop_Fire_Burst`; ground `scorch` under itself; camera 1.2 | `Goblin_Lobber_Bomb_Death` | Drops the bomb |
| `STICKS` | it tugs at the handle | clip `stuck`; *what stands* | `Goblin_Miner_VO_Downstrike_Land` | Stuck |
| `PULLS_FREE` | the pick comes out | clip `free`; *what stands* | `Goblin_Miner_VO_Downstrike_Free` | Free again |
| `DOOR` | a plank flies off | *what stands* | `Wood_Hit` | Door: {n} left |
| `DOOR_BREAKS` | the door falls in two | clip `door-broken`; camera 1.0; *what stands* | `Wood_Break`, `Goblin_Guardian_VO_Shield_Break at 200` | Door broken |
| `HEATS` | black, red, orange, white | *what stands* | `Gobliterator_Furnace_Burst` | Hotter |
| `COOLS` | steam, black iron | *what stands* | `Emit_Goblin_Steam_B` | Cold |
| `CRACKS` | a crack over the whole body | at the body `Rpg_Prop_Ice_Impact`; clip `dazed`; camera 0.8; *what stands* | `Ice_Break` | Cracked |
| `RINGS` | the bell | - | `Goblin_Feastmaster_Clap`, `Goblin_Feastmaster_VO_Clap at 200` | Dinner! |
| `LOOKS_ROUND` | he looks left, he looks right | clip `dazed` | `Goblin_Feastmaster_VO_Scold` | Nobody left to throw |
| `TOSSES` | it flies in an arc at the band | clip `hurt` on the other | `Goblin_Feastmaster_Minion_PickUp`, `Goblin_Scrapper_VO_Thrown_Scream at 400` | - |
| `ENOUGH` | the second boss's moment: he looks down at the goblin beside him | camera 1.0 | `Goblin_Feastmaster_VO_Angry` | Enough! |
| `FADES` | it turns see-through | *what stands* | - | Mist |
| `SOLID` | it has a body | *what stands* | - | Solid |
| `LEARNS` | its fur takes the colour | at the body `Rpg_Prop_Guard_Round` | `Bear_Voidtaken_Growl` | Learns {m} |
| `BENDS` | the sword glows | at the body `Rpg_Prop_Light_Hit` at 400 | `Stone_Break` | Bent over |
| `STRAIGHTENS` | it stands up | - | `Stone_Hit` | Upright |
| `NOTCH` | the sword slides, a spark | camera 0.5; *what stands* | `Metal_Hit` | {n} to go |

## 3. The drawings (Dec 22; design/render/worn5.py)

By our own script, as blocks at 64 pixels a block, with those of worn3 and worn4 written into the pack by `python3 worn3.py export`; `python3 worn5.py [names]` draws each on a stand-in of its own
creature's box at the size it has in the fight's picture.

| Drawing | What it is |
|---|---|
| silk, gaze, void, root, tongue | lines between two bodies (`forms.json` links; LINK cues): the Spider's thread, an Eye's stare (dashes) and its ray, what feeds Hedera, the Toad's tongue |
| sword, sword lit | a hilt in the giant's chest in five steps, the count being the hits still to go; it burns with light while he is bent over |
| door | three planks and two bars of iron before the Guardian, a plank fewer each hit |
| spear | it stands in the ground before the Sentry |
| dish | a roast held over the Bearer's head |
| flask, blue drop | what the Thief took, on its back |
| bump | it moves under the Voidtaken Goblin's skin, with two small lights |
| cloud | green spores low round the feet of everybody in the row |
| Heat1 to 3, Cold; Ice, Storm, Steel, Arrow, Spell | colours a body wears (`FragmentRPG_Look_...`): the iron's heat, what a hide has learnt |

## 4. How a body goes

In `stage/Paths` beside the evolutions' ways, played by `world/MoveCue`: **among** (a hop over the band's heads to their backs; it stays there and is struck from our side of it) until **thrown** out;
**pulled** (a hero is dragged before the front line and stands there; the player's own character too, a step a tick) until he **steps** back; **aloft** (up over another's head) and **tossed** (from there
in an arc at a hero, turning), then it walks home; **crosses** (the freed giant walks over behind the band, turns round and stays). In `MoveCue` alone: **regroup** (the Sentry), **under** and **up** (the
Crawler), **leave** (the Thief, the Bearer). Who joins comes in as `comes` says: Void Tentacle: seat, Root Spirit: seat, Goblin Food Bearer: runs; anybody else out of whoever brought it; one that is called back rises where it lies.

## 5. How the stage plays it

1. **As a fight begins and after every action** `holds(...)` for each enemy: a door, a sword, mist and a dish are there from the start.
2. **What a trick does is told with the blow it answers**, 100 ms after it (`StagePlayer.tricksOf`); what no action brought has a beat of its own (`tricksTold`). A creature's turn that strikes nobody (a chant,
   spores, a bell) is an action like any other (`deed`): its move is named, it gathers, and what came of it is seen as that lands. Health a trick takes or gives is told on the plates.
3. **Whom a told blow reaches** is marked under all of them (`StagePlayer.reached`): the one behind in a line while the first does not guard, the Mace's own row too.
4. **The lands' bosses have their moments** (`moments.json`; `as` says who is a mini-boss and who a boss): they come in and fall by their rank's scenes, and by their tricks: the Chieftain on his knees and
   as he rises, the Feastmaster's *enough*, the giant *freed* (he walks over, then the Eye climbs out) or fallen to *rubble*.
5. **The film**: `rpg/foe_takes.json`, written by `FoeTakesTest` (`-Dtakes.write=true`) from scripts the rules play with the dice laid out; the test is red when a trick shows something else than the file.
   Sheets of it as the fight's camera sees it: `world/FoeSheet` (its comment has the line), then `design/render/forms_sheet.py`.
6. **With `FOES=0`** none of this is made: no cue, no command and no word is another than before.
