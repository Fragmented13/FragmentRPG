# New Hytale facts (lane `enemies`, Dec 21-22, 2026; game 0.8.3)

Read in the 0.8.3 sources jar or measured from Assets.zip on Dec 21. **None of it was seen in the game.**

- **A model at a size of our choosing**: `Model.createScaledModel(asset, scale)` (Model.java 555) draws the asset's random and conditional attachments itself, as `createRandomScaleModel` does, which is the
  same call with `asset.generateRandomScale()`. A scale of 0 or less throws. `createStaticScaledModel` is the same with `staticModel` true.
- **Bodies that hang below their own origin**: the lowest point of the whole idle, at scale 1, is under the floor for Spirit_Root (.61), Eye_Void (1.18), Void_Spectre (.13), Hedera (.18) and Spawn_Void (.17).
  `clips.json` has a `lift` for the first three: the entity stands that much higher than its feet.
- **Roles that cannot be used as they are**: Golem_Guardian_Void's cannot be spawned; Necromancer_Void has none of its own. Both are worn over another role's body (`wears`).
- **Silent and very quiet sounds**: `SFX_Crawler_Void_Spawn_02` measures nothing at all (-116 dB), `SFX_Plant_MoveIn` -50, `SFX_Emit_Void_Static` -54, `SFX_Tentacle_Void_Attack` and `SFX_Coins_Land` -42.
- **The game's own voices for what our tricks do**: `SFX_Goblin_Miner_VO_Downstrike_Land` and `_Free` (the pick stuck, and out), `SFX_Goblin_Guardian_VO_Shield_Break`, `SFX_Goblin_Scrapper_VO_Grabbed`, `_VO_Thrown_Scream`,
  `_VO_Scared`, `_VO_Flee`, `SFX_Goblin_Feastmaster_Minion_PickUp`, `_VO_Throw`, `_Clap` (there is no bell), `SFX_Goblin_Flamethrower_Overheat` and `_Reload`, `SFX_Toad_Rhino_Magma_Tongue_Impact`,
  `SFX_Tentacle_Void_Spawn`, `SFX_Spirit_Root_Spawn`.
