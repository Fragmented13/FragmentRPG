# New engine facts (lane `home`, Dec 22, 2026; server 0.8.3)

Each was read in the server's own sources or seen in a boot of the real server here (`tools/boot/boot_here.py home`, `homewalk`). What only the client shows is in REPORT.md, First boot.

## A world of our own
- `InstancesPlugin.spawnInstance(name, world, returnPoint)` makes it from `Server/Instances/<name>/instance.bson`; `teleportPlayerToLoadingInstance` sends a player, `exitInstance` brings them back.
- **The way back has two layers**: the player's `InstanceEntityConfig` holds an override; without one the world's own `InstanceWorldConfig` return point counts. A land entered from home must not get an override of its own, or leaving home later leads into the closed land. `Homes.outside` gives the point outside both.
- `WorldEmptyCondition` takes an empty instance away on its own clock, **also when a player is on the way in**: they are disconnected with "stoppingWorld". So homes are taken away by us (`Homes.sweep`, `expect()`/`spent()`), and the condition is only a net at one hour.
- World generator `Void` (with the game's environment `Default`) and chunk storage `Empty` (nothing is saved) make a cheap world: it is up in 0.35 to 0.7 s, 20,000 to 35,000 cells are laid in 0.1 to 0.65 s before anybody is in it.
- **A body needs chunks that tick.** An NPC stood in a chunk that is only loaded is refused or never moves. With nobody near, ask for the chunk and its sections with `GetChunkFlags.SET_TICKING` first (`Home.live`, as `Realm.live` does).
- Growing in front of the player: at most 50 layers in 8,000 ms, lowest first; a layer's cells in one go. 8.1 to 8.6 s on the real server.

## Blocks
- **Rotation index** = roll * 16 + pitch * 4 + yaw. Yaw: where the front looks: 0 south, 1 east, 2 north, 3 west; a stair's low side looks there. A trunk or a rope lying along z = 4, along x = 5; upside down = 8 (read off the game's own prefabs).
- `Deco_Rope_Diagonal` at 0 rises toward the north, at 1 toward the west, at 2 toward the south, at 3 toward the east.
- `Ground.tidy` moves a prefab by its anchor: the "at" of a prefab is the height of the **ground block**, what begins at its anchor stands one higher.
- What a block's Use does is named in its item asset: `Block_Seat`, `Door`, `Door_Horizontal`, `Open_Container`, `Block_Bed`, `Open_Processing_Bench`. `UseBlockEvent.Pre` can be cancelled by that id: at home seats and doors work, chests, beds and benches do not.
- Still water: the fluid `Water_Source` on every cell of a pond, with a rim as high as the water. Nothing flows then.
- Changing a lamp's block twice a second in eight columns costs nothing one can measure on the server; whether the client's light flickers is First boot 7.

## Models of ours as blocks
- A block's `CustomModel` may lie under `Blocks/`, `Items/`, `Resources/`, `NPC/`, `VFX/` or `Consumable/`, its texture under `Blocks/`, `BlockTextures/`, `Items/`, `NPC/`, `Resources/` or `VFX/` (CommonAssetValidator, 0.8.3). Ours lie in `Common/Blocks/FragmentRPG/Lost/`.
- The model's `"format"` is `"prop"`: 32 units to a block (a character's is 64), the origin in the middle of the cell's floor, the front toward +z at rotation 0.

## People who walk by our own hand
- As the band on the road (`Band`): the body stays Frozen; each tick its transform is set, `Battle.turn` turns it, `Band.gait` sets its MovementStates (walks, runs, stands). A way is found once, on the world's thread (`HomeCheck.way`, a flood of at most 60,000 columns).
- A band is drawn by its journey's seed (`Heroes.pick`), so to have somebody along one looks for a seed that draws them (`Journeys.seedWith`): no new field in a save.
