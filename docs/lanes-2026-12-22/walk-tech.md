## Places to walk in: instances, generated land, prefabs, waiting creatures (2026-12-21, Hytale 0.8.3)

Read in `Server-0.8.3-sources.jar` (maven.hytale.com, 200, 11,573,157 bytes), checked with `javap` on
`Server-0.8.3.jar`, read in place in `Assets.zip`, and proven by eight boots of a throwaway plugin in the PC's VM on a
copy of RPGTEST ("boot" below). **Nothing here was seen in the game.** VM times are the VM's (4 cores, a 2.4 GB heap),
not his PC's.

### A world of its own
- `builtin.instances.InstancesPlugin.get().spawnInstance(String name, String worldNameOrNull, World home, Transform
  returnPoint, Consumer<WorldConfig>)` makes a world from the template `Server/Instances/<name>/instance.bson` of any
  pack and gives a `CompletableFuture<World>`. The consumer changes the config before the world starts. Boot: a
  template **inside our own jar**, that one file and nothing else, was up after 39 ms (this answers the open question
  in the fishing tech plan).
- A template is a `WorldConfig` as JSON. What a run wants: `WorldGen {"Type":"Void"}`, `ChunkStorage {"Type":"Empty"}`,
  `GameMode`, `GameplayConfig`, `GameTime` with `IsGameTimePaused`, `ForcedWeather`, `ClientEffects`
  (`SunHeightPercent`, `SunAngleDegrees`), `IsFallDamageEnabled`, `IsSpawningNPC`, `IsSpawnMarkersEnabled`,
  `IsSavingChunks`, `DeleteOnRemove`, `DeleteOnUniverseStart`, `Plugin.Instance {PreventReconnection,
  RemovalConditions [{"Type":"WorldEmpty"}], Discovery {TitleKey, SubtitleKey}}`. Boot: every rule read back in force.
- `teleportPlayerToLoadingInstance(ref, store, CompletableFuture<World>, overrideReturn, arrival)` sends a player in;
  `exitInstance(ref, store)` sends them back to the return point; `safeRemoveInstance(world)` removes it when empty.
  Boot: removed after 252 ms with its folder. With a player: not tried.
- `WorldEmptyCondition` removes a world as soon as its last player has left, and after 300 s if none ever came;
  `new WorldEmptyCondition(double seconds)` sets that wait. Spectators do not count as players (read).
- A player who reconnects goes to the return point when `PreventReconnection` is on, and to it or the default world's
  spawn when the instance is gone (`onPlayerConnect`: read).
- **A player keeps their game mode across worlds** (`Player.initGameMode` asks the world's config only when the player
  has none). RPGTEST is Creative. A creative player is invulnerable, may fly, and NPC sensors skip them (the fishing
  notes). `Player.setGameMode(ref, GameMode.Adventure, store)` on arrival, the old one back on leaving.
- A gameplay config of ours (`Server/GameplayConfigs/<Id>.json`, `"Parent": "Default"`): `World {AllowBlockBreaking,
  AllowBlockGathering, AllowBlockPlacement, BlockedRootInteractionTags}`, `Death {ItemsLossMode, RespawnController
  {"Type":"WorldSpawnPoint"}}`, `Combat {DisablePlayerIncomingDamage, DisableNPCIncomingDamage}`, `Player
  {MovementConfig}`, `Plugin {"WorldEvents": {}}` (Default starts the goblin breach events). Boot: in force.

### The game's own generated lands
- 68 templates under `Server/Instances`. Generated lands: nine `Regions/*`, eight `Portals/*`, 27 `Debug/Debug_*` of
  one biome each. 49 world structures and 89 biomes under `Server/HytaleGenerator`. Their WorldGen is `{"Type":
  "HytaleGenerator", "WorldStructure": "<name>"}`; `HandleProvider.setWorldStructureName(String)` sets it from Java.
- `WorldConfig.setSeed(long)` in the consumer gives the seed (no `SeedOverride` in these templates; `Basic` has one).
  **The same seed gives the same land**: 92,160 columns in two boots, none different.
- A portal's time limit and void event come from `PortalWorldConfig` or a portal device, not from the template
  (`PortalsPlugin.initPortalWorldFromWorldConfig`): a land spawned by name has neither.
- The generator makes **one chunk at a time** (`Handle.ChunkWorkItem` gives the plugin as its serial key) and predicts
  no surface (`predictSurfaceTops` is only in the void, flat and test generators). Boot, 15 lands: up in 9 to 62 ms, 75
  to 157 ms a chunk.
- A column loads **without its sections**: `getChunkReferenceAsync(index, flags)`, then
  `getChunkSectionReferenceAsync(x, y, z, flags)` for each section wanted (0 to 9 is y 0 to 319).
- `GetChunkFlags.SET_TICKING`: creatures spawn, and a block's own state becomes an entity, only in ticking sections
  (`spawnNPC` gave null without it). Without a player the chunks unload and take unsaved creatures along:
  `WorldConfig.setCanUnloadChunks(false)`, or `WorldChunk.addKeepLoaded()` a column.
- A land's own spawn point depends on the player's id (`getSpawnPointAsync(world, uuid)`), so two players may differ.
- `IsBlockSpawnersEnabled: false` leaves `Block_Spawner_Block`, which has a model, standing in the ruins: leave it on.

### Prefabs
- Format, `<Name>.prefab.json` under `Server/Prefabs/` of any pack: `{"version": 8, "blockIdVersion": 11, "anchorX",
  "anchorY", "anchorZ", "blocks": [{"x","y","z","name","rotation"?,"filler"?,"support"?,"components"?}], "fluids"?,
  "entities"?}`. `rotation` 0 to 3 are quarter turns of the yaw. `Empty` clears a cell; an unlisted cell stays.
- `PrefabStore.get().getAssetPrefabFromAnyPack("<path>.prefab.json")` gives a `BlockSelection` out of a **shared
  cache**: `cloneSelection()` before changing it. `tryFixFiller(true)` adds the cells of blocks larger than one.
- `selection.place(null, world, new Vector3i(x, y, z), null)` puts the anchor there and **returns the undo**, itself a
  selection to place. Boot, ours of 60 x 60 x 20: 72,000 cells in 285 ms cold and 70 ms warm, undone in 122 and 24 ms;
  without its air 32,412 cells in 44 ms, undone in 20 ms; every cell read back. `PrefabUtil.paste` took 193 to 230 ms
  for the same and has no undo.
- `selection.rotate(Axis.Y, 90)` takes (x, z) from the anchor to (z, -x).
- `place` gives a block the state in the prefab **or none**: a chest without `components` has no container. Give it
  `BlockType.getBlockEntity().clone()`.
- The light is worked out later by the light thread, and only once the neighbouring sections are loaded.
- The game's prefabs: 10,083. The anchor's y is the ground block itself (a tent has six layers under it), so
  they stand on uneven land. `entities` are spawn markers (`SpawnMarkerComponent`), `Block_Spawner_Block` a random
  block or chest, `Prefab_Spawner_Block` a child by pattern (`Npc.Trork.Tent.*`), which no paste resolves.

### Creatures before a fight, followers, a first strike
- A follower: a `Generic` role whose instructions are `Sensor {"Type":"Target","TargetSlot":"Leader","Range":40}` with
  `BodyMotion {"Type":"Seek","SlowDownDistance":5,"StopDistance":3}` and `HeadMotion {"Type":"Watch"}`, and
  `MarkedEntitySupport.get(ref, store).setMarkedEntity("Leader", leaderRef)`. Boot: it kept 1.1 to 3.1 blocks from a
  walking NPC. A player as the leader: not tried.
- A patrol of its own: action `MakePath` with `Waypoints [{"Rotation","Distance"}]` once, then sensor `Path`
  (`"PathType": "TransientPath"`) with body motion `Path` (`"Shape": "Loop"`). Boot: it walked its square.
- `Frozen` put on a walking NPC holds it on the spot, taken off it walks on. Boot: no movement in the two seconds held.
- A `DamageEventSystem` in `DamageModule.get().getFilterDamageGroup()` sees a blow and `damage.setCancelled(true)`
  voids it. Boot: 12 damage cancelled, health 100 before and after. `ProjectileSource` is an `EntitySource`.
- Seats are blocks with `Seats` and `"Use": "Block_Seat"` (stools, chairs): a player sits down with F. The Player model
  has `Sit`, `Sit2`, `SitGround`, `SitGround2`, `Sleep`; a model whose parent is Player inherits them.

### Air, sound, marks, movement
- One player's weather: `WeatherTracker.setOverrideWeatherIndex(int)` with `sendWeatherIndex(PlayerRef, int, float)`,
  back with `clearOverrideWeatherIndex()`. The world's: `WeatherResource.setForcedWeather(String)`. 108 weathers; a
  weather asset holds `FogColors` by hour, `FogDistance`, `SunColors`, `SkyTopColors`, so fog is a weather of ours.
- One player's music: `ForcedMusicTracker.setCurrentContainerIndex(MusicContainer index)`. 259 tracks, 16 playlists,
  148 ambiences, among them `Track_Z1AN_By_The_Campfire` and `AmbFX_Zone1_Trork_Camp`.
- Marks on the compass and map: `world.getWorldMapManager().addMarkerProvider(key, (world, player, collector) -> ...)`,
  `MapMarkerBuilder(id, image, transform)`; pictures among others `Campfire.png`, `Portal.png`, `Home.png`.
- A light that moves: the component `DynamicLight(ColorLight)`.
- Movement, `Server/Entity/MovementConfig/Default.json`: base speed 5.5, sprint x1.273, crouch x0.55, jump force 11.8.
  One player's: `MovementManager.applyConfigAndUpdate(config, ref, store)`, back with `resetDefaultsAndUpdate`. A
  world's: the gameplay config's `Player.MovementConfig`. Boot: ours (jump 13.5, sprint 1.45) read back in force.
- Ledge climbing, crouch slide, safety roll and sprint force are built-in plugins that switch a client feature on for
  everybody (`MantlingPlugin` and its neighbours). Gliding needs an item (`Glider_Scrap`).
