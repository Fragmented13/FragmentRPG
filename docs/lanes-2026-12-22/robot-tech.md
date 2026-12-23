# Engine facts read or seen by the lane `robot` (Hytale 0.8.3, Dec 22, 2026; sources in walk/hysrc, seen on the server booted here)

- **When a player is written down**: every 10 s if anything of his changed (`PlayerSavingSystems.TickingSystem`, `PLAYER_SAVE_INTERVAL_SECONDS`), and as he leaves a world (`EntityRemovedSystem`, after our
  `PlayerGuard`). `Player.saveConfig(world, holder, true)` does it at once and returns a future; the holder must be a shallow one (`EntityStore.REGISTRY.newHolder(archetype, components)`): a `Player` cannot be copied,
  `Store.copySerializableEntity(ref)` throws a NullPointerException (`"codec" is null`).
- **The game's lock on an inventory**: the component `PreventInventoryAccess` (`server.core.modules.entity.component`). The server drops every packet that moves, drops, gives or sorts an item and every window
  the client opens; its own words: "the client suppresses the inventory page". Never saved. It does not hold the hotbar's slot: that is changed by an interaction, not by a packet of the inventory's.
- `SetActiveSlot` from a client for the **hotbar** gets it disconnected (`hotbarChangeWithoutInteraction`): only the other sections' slots are changed by it.
- **A click is dropped** where the slot in the packet is not the server's active slot (`InteractionModule.doMouseInteraction`); the client is then told the server's slot.
- **Quitting in the loading picture**: the old connection is let go of only 30 s later (`World.addPlayer` times out, "Exception when adding player to world!"), with a `PlayerDisconnectEvent` of the old `PlayerRef`. The same
  player may be back by then under a new one: compare the `PlayerRef`, not the uuid.
- **Quitting in an instance**: the return point is saved with him (`InstanceEntityConfig`); the instance goes as its last player leaves (`WorldEmptyCondition`), and his next login puts him at the return point, also after a
  crash or a stop. The game says `server.universe.failedToFindWorld` in his chat then.
- **An instance left by a crash** is read again at the next start before it is deleted (`DeleteOnUniverseStart`): a config that does not decode (an unknown weather) is not loaded, and its folder stays.
- **A task that throws** on a world's thread is logged ("Failed to run task!") and passed over; the next one runs. An `Error` stops the world.
- **Death in a land**: `DisablePlayerIncomingDamage` keeps him from harm; killed all the same (`DeathComponent.tryAddComponent`), he stands up at the land's spawn point after `DeathComponent.respawn`, and the journey goes on.
- The point of a click (`MouseInteraction.screenPoint`) runs from -1 to 1 on both axes, 0 0 the middle.
- **A body on ground that does not live yet**: `store.addEntity` refuses it (the log: "Unable to handle non-spawned entity: <role>!") and `NPCPlugin.spawnEntity` gives null, with no exception. He can stand at a land's gate
  before its chunks tick. `ChunkStore.getChunkReferenceAsync(index, GetChunkFlags.SET_TICKING)` makes them live, at once where the chunk is loaded (`Realm.live`); after that the same spawn is taken.
- **Coming back while the world he quit in is still being shut** (within the same second): the game lets him in, takes him out again with that world and sends him away ("server.general.disconnect.playerRemovedFromWorld").
  The next try is right. A real client is slower than that; a trial waits until the instance is gone.
- **An instance with `WorldEmptyCondition`** goes the moment its last player has left it, whatever its number of seconds (that is how long it waits for the first one).
