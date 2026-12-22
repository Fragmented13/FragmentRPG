# The enemies of three lands on the stage: each trick, with what it is shown, and what is still to be drawn

Made by `rules/tools/foes_stage_d20.py` from `src/main/resources/rpg/tricks.json`, which `stage/Tricks.java` turns into the stage's cues. Change the file and run it again. What the
tricks do is `enemies.md`; what the rules tell is `enemies-events.md`. The creatures' bodies (clips, contact times, sizes, voices, landings, pictures) are in `clips.json`, `clip_times.json`,
`look.json` and `actions.json`, held by `LandsTest`; `/rpg check 21 reel foes1`, `foes2`, `foes3` plays a land's creatures one after another.

**Nothing here was seen in the game.** The parts are those of Dec 21 (`worn`, `ground`, `motes`); every name is held to them by `TricksTest`, every sound was measured.

## 1. What stands while a trick holds

`Tricks.holds(creature, state, party, foes, at)` reads it off the state and gives only what has changed. So a mark that passes to another hero, a creature that falls and a fight
taken up in its middle come out right by themselves.

| Creature | When | Part and look | To be drawn |
|---|---|---|---|
| Trork Doctor Witch | while she chants | worn: `lantern` on each of the others | - |
| Trork Chieftain | - | the pose `broken`, by the word on his plate | - |
| Trork Sentry | - | it stands in its front row | spear |
| Spider | while it has somebody | worn: `marked` on the hero it has | line between two bodies |
| Fen Stalker | - | it stands in the band's back row | - |
| Mosshorn | while it shows Stampede | ground: `track` from it to whom it aims at | - |
| Root Spirit | while the cloud lies | ground: `spores` under that row | cloud |
| Hedera | - | motes, each time she is fed | line between two bodies |
| Goblin Scrapper | - | it cowers (today's word and pose) | - |
| Goblin Thief | while it has it | worn: `coin` on itself | loot |
| Goblin Lobber | while it shows Lit Bomb | worn: `charge` on itself | - |
| Goblin Miner | while the pick is stuck | ground: `cracked` under itself | - |
| Goblin Guardian | while the door holds | worn: `target` on itself, as many as are left | door |
| Goblin Burner | - | today's Burn | - |
| Goblin Mace | - | the marks under both front rows (`threaten`), its own too | - |
| Magma Toad | - | the hero stands in front | line between two bodies |
| Firesteel Golem | while it is hot | worn: `charge` on itself, as many as its step | heat |
| Feastmaster | - | its word on the plate | goblin that flies |
| Goblin Food Bearer | always | worn: `coin` on itself | dish |
| Void Larva | - | its word on the plate | larva inside |
| Void Crawler | while it is under the ground | it is under the floor | - |
|  | while it is under the ground | ground: `mound` under the hero it has, else under itself |  |
| Voidtaken Goblin | - | its word on the plate | larva inside |
| Void Spectre | while it is mist | worn: `buffet` on itself | mist |
| Void Eye | while it has somebody | worn: `marked` on the hero it has | line between two bodies |
| Void Necromancer | - | nothing stands | - |
| Void Tentacle | - | its word on the plate, and who can be aimed at | - |
| Void Fiend | while it shows Headsman | worn: `marked` on whom it aims at | - |
| Voidtaken Bear | - | its word on the plate | hide |
| Void Guardian | while the blade is in it | worn: `pins` on itself, as many as are left | sword |
| Great Void Eye | while it has somebody | worn: `marked` on the hero it has | line between two bodies |

## 2. What happens once

`Tricks.moment(told, party, foes, at)`: from the moment of the blow or the turn that brought it. The word over the body is the rules' (`over` in `foes.json`); *over* says over whom
it stands where that is not the creature itself. Times are ms after the moment. *What stands*: something of section 1 comes, goes or counts with it.

| Event | To be seen | Parts | Sound (SFX_) | Word |
|---|---|---|---|---|
| `JOINS` | it comes in | move `arrive`; ground `blown` under itself at 700; Void Tentacle: camera 0.6; Great Void Eye: camera 1.2 | `Root Spirit: Spirit_Root_Spawn`, `Void Tentacle: Tentacle_Void_Spawn`, `Void Larva: Larva_Spawn`, `Goblin Food Bearer: Goblin_Scrapper_VO_Startled`, `Great Void Eye: Eye_Void_Attack_Summon` | - |
| `LEAVES` | it runs off, or dissolves | move `leave` | `Goblin Thief: Goblin_Scrapper_VO_Cackle`, `Goblin Food Bearer: Goblin_Scrapper_VO_Flee` | Gone |
| `HATCHES` | the shell splits | clip `down`; move `arrive`: the other at 300 | `Cocoon_Break`, `Crawler_Void_Alerted at 400` | Hatches |
| `CALLS_BACK` | the body rises where it lies | motes 5 `mana` from itself to the other | `Skeleton_Spawn_1 at 300` | Called back (over the other) |
| `NOBODY_TO_CALL` | her staff sinks | clip `dazed` | `Fireball_Miss` | Nobody comes |
| `FREED` | the last boss's moment: it straightens, turns round, walks over | at the body `Rpg_Prop_Light_Hit`; camera 1.6; *what stands* | `Golem_Earth_Wake` | Free |
| `RUBBLE` | it falls to pieces | ground `stones` under itself; camera 1.2; *what stands* | `Golem_Earth_Death` | Broken |
| `HELPS` | the giant's blow, once a round, over the whole front row | at the body `Rpg_Prop_Earth_Hit`; clip `hurt`; camera 0.6; number `damage` | `Golem_Earth_Swing_Impact` | -{n} |
| `ARMS` | it runs forward; the spear sticks in the ground | move `regroup` | `Trork_Exertion` | Unarmed |
| `ARMED` | it runs back | move `regroup` | `Drag_Weapons_Stone_Small` | Armed again |
| `LANDS_AMONG` | it crouches beside whoever it hit | - | - | In your back row |
| `DRIVEN_OUT` | it leaps back | move `home` | - | Driven out |
| `PULLED` | he is dragged forward by the tongue | - | `Toad_Rhino_Magma_Tongue_Impact` | Pulled out (over the other) |
| `TURNS_TO` | its mark moves | - | - | - |
| `STEPS_BACK` | he runs back | move `home` | - | - |
| `GOES_UNDER` | it digs in; the body is gone, a mound of earth stays | *what stands* | `Crawler_Void_Despawn`, `Dirt_Break at 150` | Digs in |
| `FEELS` | the mound moves under him | *what stands* | `Dirt_Hit` | - |
| `FEELS_NOBODY` | the mound lies still | *what stands* | - | - |
| `FINDS_NOBODY` | it breaks out in front of the band | ground `blown` under itself; camera 0.5; *what stands* | `Crawler_Void_Alerted` | Nobody there |
| `TIES` | a thread from its body to his | motes 4 `light` from itself to the other; *what stands* | `Spider_Alerted_Web` | Tied (over the other) |
| `CUT` | the thread snaps | *what stands* | `Rope_Break` | Thread cut |
| `STEALS` | the flask on its back | motes 4 `mana` from the other to itself (mana); motes 1 `coin` from the other to itself (potion); *what stands* | `Drag_Items_Potion at 300` | Takes {m} |
| `LOOT_BACK` | the flasks roll out | motes 3 `mana` from itself to each hero (mana); motes 1 `coin` from itself to each hero (potion); *what stands* | `Coins_Break`, `Potion_Drink_Success at 500` | {m} back (over the first of the band) |
| `STARES` | a beam on him | motes 2 `mana` from itself to the other; *what stands* | `Eye_Void_Alerted` | Stared at (over the other) |
| `HANGS_OVER` | the mark jumps | *what stands* | `Metal_Hit` | Under the sword (over the other) |
| `SPORES` | a green cloud over that row | particles `spores` on that row's heroes; *what stands* | `Explosion_Boomshroom` | Spores (over the first of that row) |
| `CLEARED` | it burns away | *what stands* | `Flame_Break` | Blown away (over the first of that row) |
| `SETTLED` | it sinks | *what stands* | - | - |
| `JUMPS` | a flame leaps across | motes 3 `fire` from itself to the other | `Flame_Ignite at 500` | Fire jumps (over the other) |
| `OUT` | smoke | - | `Goblin_Flamethrower_Extinguish` | Fire out |
| `FED` | a green root from it to her | motes 5 `leaf` from the other to itself; number `heal` at 520 | `Bramble_Break` | +{n} |
| `DRY` | the root turns brown and falls | clip `hurt` | `Branch_Break` | Dry |
| `OWN_HURT` | a number like any other | clip `hurt`; number `damage` | - | -{n} |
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

## 3. Still to be drawn, what changes most first

| Drawing | What it is | For | Until then |
|---|---|---|---|
| line between two bodies | A long thin thing from one body to another that follows both: silk, a beam of the Void, a green root, a tongue. A part of its own, and the one that says most: today nothing joins two bodies. | Spider, Void Eye, Great Void Eye, Hedera, Magma Toad | motes that fly over once, and the mark on the hero |
| sword | A blade's hilt in a stone chest, in five steps: the more hits, the further out; it glows while the giant is bent over. | Void Guardian | pins: one arrow for each hit still to go |
| door | A plank door held before the body, in three steps, a plank fewer each. | Goblin Guardian | target: a ring for each hit it still takes |
| heat | The iron itself: red, orange, white over the whole body, in three steps (a tint, or a second texture of the model). | Firesteel Golem | charge: a dark thing that swells and reddens |
| mist | A veil the body is seen through, and none when it is solid. | Void Spectre | buffet: the bands of wind |
| cloud | A low green cloud that lies on a whole row and drifts. | Root Spirit | the ground turns to wet moss, and the game's Effect_Poison stands on each hero for a moment |
| spear | A spear that stands in the ground at a seat. | Trork Sentry | nothing: the Sentry stands in front without it |
| goblin that flies | The goblin beside him, over his head and then through the air. | Feastmaster | the plain bolt of a thrown blow, and the scream |
| dish | A roast on a dish, held over the head. | Goblin Food Bearer | coin |
| loot | A flask, or a blue drop, that hangs on the thief's back. | Goblin Thief | coin |
| hide | Fur in the colour of the last kind it learnt: fire, ice, earth, storm, light, steel, violet. | Voidtaken Bear | the round guard once, and the word on the plate |
| larva inside | A bump that moves under the back; the Larva itself swells as its turns run out. | Voidtaken Goblin, Void Larva | the word on the plate |

## 4. What the stage cannot do yet

| Event | It needs |
|---|---|
| `JOINS` | to come in at its own seat, not at the place of whoever brought it (a Tentacle would slide there) |
| `CALLS_BACK` | a body that fell to come in again (Battle.arrive passes over one it knows) |
| `FREED` | the last boss's moment: it straightens, turns round and walks over to the band's side |
| `LANDS_AMONG` | not to run home after the leap (the act's own home cue left out) |
| `PULLED` | a hero to slide to the front row and stand there, the player's own character too |
| `TOSSES` | a body to fly in an arc to a hero and run back |
| `ENOUGH` | the second boss's moment: he looks down at the goblin beside him |

*To slide to another row, to fly in an arc, to walk over* are the Body path that the evolutions need as well (`growth/STAGE.md`, part 5; lane `forms`): one part for both.

New with this lane, in `world/MoveCue`: **regroup** (the enemies stand again as their rows are now: the Sentry), **under** and **up** (a body goes into the floor and comes out: the
Crawler), **leave** (it runs off behind its side and is gone: the Thief, the Food Bearer). They compile and are tested nowhere: only a fight in the game can show them.

## 5. Where the stage is to call it, once the rules play these creatures

1. **As the fight is stood up**, and after every segment where a plate's words are read (`StagePlayer.tells`): `holds(...)` for each enemy. A door, a blade, mist and a dish are there from the start.
2. **As the rules tell of a trick**: `moment(...)`. With an action in hand it belongs to that action's last blow, as `omenBroken` does (`lastHit`); without one it is a beat of its own, as `lost` is.
3. **The plate's word** (`foes.word`) goes into `StagePlayer.words`. `Bodies` knows three of them already: *On his knees* holds the pose `broken`, *Chants* `chant`, *Pick stuck* `stuck`.
4. **JOINS and HATCHES** give MOVE `arrive`: the plate's `show` and `hp` go with it, and the hand-off waits, as `StagePlayer.arrive` does for a split elite.
5. **A leap that lands among the band** (`LANDS_AMONG`): the act's own `home` is left out; `DRIVEN_OUT` brings it home.
6. **Whom a told blow reaches** is the rules' `areas`. Great Mace reaches its own front row as well: that row is to be marked too.
7. **Three boss moments** belong to the bosses' lane (`moments.json`): `FALLS_TO_HIS_KNEES` and `ENOUGH` (the second wind), `FREED` or `RUBBLE` (the last fall).
