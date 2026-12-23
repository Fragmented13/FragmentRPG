# What was read about the new enemies on his PC (Dec 22, 23:00, Hytale 0.8.3)

The answers to the lane's list `TO_READ.md` (the swarm folder), read in the VM from the game's own files with `read_rest.py` and `tools/clip_times.py`: names and numbers only. The 29 takes were played there
with the real bodies as well (`-Dfragment.rpg.film=1`, `2`, `3`): "Nothing has failed", so no body, clip, model or sound of theirs is missing. How they look is still unseen.

## Poses that can be held (their set lets the client repeat them)
| Creature | Clip | Repeats | So |
|---|---|---|---|
| Goblin Guardian | `Goblin_Shield:Guard` (167 ms) | yes, and nothing on it moves | the shield can stay up for as long as it guards (today nothing is held) |
| Goblin Miner | `Goblin_Pickaxe:DownstrikeStuck` (1,000 ms) | yes | the pick stays stuck by itself; `DownstrikeStuckEnd` (750 ms) pulls it out |
| Goblin Burner | `Goblin_Flamethrower:Burn` | yes | the flame can be held; `Overheat` (2,500 ms) plays once |
| Void Tentacle | `Void_Tentacle_Default:Guard` | yes | it can stand on guard; its model has `GuardIdle` too |
| Goblin Mace, Void Necromancer, Void Fiend, Voidtaken Bear, Mosshorn | `SwingDownCharging`, `CastPushCharging`, `SwingLeftCharging`, `ChargeRoar`, `RamPrepare` | no | played once: a told blow is held by the marks, as it is today |

Firesteel Golem and Great Void Eye have no clip of their own that repeats and fits a blow held up. Void Guardian (`Golem_Guardian_Void`) has eleven clips in all, `Alerted` the only one that is not a way of moving, falling or dying.

## Sounds
- `SFX_Spirit_Root_Hurt` (three takes), `SFX_Toad_Rhino_Magma_Hurt` (three), `SFX_Trork_Chieftain_Hurt` (three) and `SFX_Fen_Stalker_Hurt` (four) are there, and none repeats. The Root Spirit wears `SFX_Larva_Hurt` and the Magma Toad
  `SFX_Boar_Hurt` until their own are measured for loudness (`sounds.json` wants `lufs`, which is read from the files on his PC).
- No hurt sound in the model: Spider, Mosshorn, Goblin Thief, Firesteel Golem, Void Spectre, Void Tentacle, Void Guardian. The Voidtaken Bear's is its growl.

## Pictures for the turn rail (`Icons/ModelsGenerated`)
None for `Dungeon_Goblin_Mace`, `Dungeon_Feastmaster_Boss`, `Dungeon_Goblin_Food_Carrier`, `Voidtaken_Goblin` and its `_Surge`, `Eye_Void_Surge`, `Void_Spectre_Static`, `Necromancer_Void`, `Void_Spawn`, `Golem_Guardian_Void`. All others of the list have one.

## Things to throw, clouds, ground
- Projectile models: `Spear_Stone_Trork`, `Axe_Stone_Trork`, `Dagger_Stone_Trork` (Sentry); `Bomb_Fire_Goblin`, `Bomb_Large_Fire_Goblin`, `Goblin_Pot`, `Goblin_Rocket`, `Goblin_Trash` (Lobber); `Scarak_Seeker_Spitball` (the nearest to a web);
  `Dungeon_Food_Throw`, `Dungeon_Cauldron_Goo_Bomb` (Feastmaster).
- Particle systems: `Dungeon_Goblin_Spores_Green` and its colours, `Effect_Poison`, `Status_Poisoned`, `Eye_Void_Smoke_Green`, `Eye_Void_Smoke_Teal`, `Goblin_Decorative_Steam`, `Smoke_Floor`, `Smoke_Fluffy_Floor`, `Fog`.
- Blocks for the ground: `Deco_SpiderWeb_Flat` and `Deco_SpiderWeb_Full`, `Plant_Moss_Block_Green` and its colours, `Soil_Gravel_Mossy`, `Rock_Stone_Mossy`, `Soil_Roots_Poisoned`. Whether each is a whole cube was not read.

## Lengths and contacts
Every length of the 249 clips taken from the records of Dec 21 was right to 40 ms. Where both have a moment of contact, five differ by more than 80 ms: `Bear_Voidtaken_Default:Roar` 1,967 (records) or 1,133 (tool), `Crawler_Void_Default:Bite` 317 or 467,
`Goblin_Pickaxe:SwingDownLeft` 933 or 833, `Goblin_Shield:GuardBash` 617 or 333, `Golem_Firesteel_Default:Spin` 1,017 or 800. The eye decides, in `/rpg check 21 foes`. The records stay: the tool gives no contact for clips it takes for poses
(`MaceSlam`, `Blast`, `Headbutt`, `Summon`), so its table must not simply replace `clip_times.json`. What it adds and the records lack is "loops" for the four poses above.
