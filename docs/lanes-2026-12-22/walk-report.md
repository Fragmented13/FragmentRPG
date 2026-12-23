# walk: a run you walk through (facts and build plan, Dec 21, 2026, Hytale 0.8.3)

**Both of the lead's ideas hold, so they are the plan.** Act 1 can be a forest made by the game's own generator, new
for every run and the same again from the same seed. Our plugin reads a road of clearings out of it, levels them,
and sets a camp there from the game's own tents and fires, called by name.

**How it was checked.** A throwaway plugin (`proof/`) booted eight times in the PC's VM on a copy of RPGTEST; names read
in the 0.8.3 sources jar and checked with `javap`; assets read in place. **Nothing here was seen in the game**, and no
player ever entered one of these worlds. Times are the VM's (4 cores, 2.4 GB heap), not his PC's.

## 1. The lead's two ideas

### Walking through generated land: yes
| Question | Answer |
|---|---|
| By name, with our seed | `InstancesPlugin.get().spawnInstance("Regions/Zone1_Seedling_Woods", null, home, returnPoint, cfg -> cfg.setSeed(s))`. The same seed gave the same land in two boots: 0 of 92,160 columns differ |
| How long | The world is up in 9 to 62 ms. Then the generator makes one chunk at a time, 75 to 157 ms each. 40 chunks (256 x 160 blocks) took 3.3 to 7.2 s and already held 6 to 11 clearings; the whole stretch (80 or 90 chunks) 6.0 to 12.6 s |
| Its creatures, timers, rules | All off by settings (section 4). The portals' clock and void event are not in the template: a land spawned by name has neither |
| Our fight code there | It is an ordinary `World`. Proven there: spawning, `Frozen` on and off, blocks, light, a chest. Camera, HUD and props are sent to a player and are unproven until seen |
| Can the ground be read | Yes: height, fluid and trunks of a chunk in 0.9 to 2.7 ms on average |
| Is there a road | 15 lands tried: 14 gave eleven clearings of 19 x 19 blocks, 40 to 70 apart, one gave seven |
| Making it walkable | One land's whole road and floors were built in the world: 8,063 cells in 44 ms |
| Without a hitch | Ask for chunks ahead, never wait on them. The world's thread then waited 42 to 81 ms at worst. **The road search must run off that thread**: on it, it cost up to 0.5 s |

The final road code (`proof/src/.../land/`) leaves no step over one block in 14 of the 15 lands, replayed from their
saved ground. The gorges keep two, where the road crosses itself. So a land is taken only if its road has all its
clearings and no such step; otherwise the next seed. That last version was replayed here, not booted.

Pictures: **`lands/lands.png`**, all 15 from above with their roads (our colours; blue is any fluid, so probably lava
in the volcanic land).

| Land (seed 21, plains 22) | Biomes or ground | Nearly level spots | Cut + fill, blocks | Fit |
|---|---|---|---|---|
| `Debug/Debug_Oak` | one biome, oak plains | 1,525 | 535 + 814 | **act 1, the easiest** |
| `Regions/Zone1_Seedling_Woods` | Kweebec, Deeproot, Runic Glade, Verdant and more; lakes | 318 | 1,084 + 1,000 | **act 1, the richest** |
| `Regions/Zone2_Golden_Steppes` | prairie, baobab, savannah | 1,192 | 384 + 655 | **act 2** |
| `Regions/Zone2_Desolate_Basin` | white sand, cactus springs | 308 | 1,073 + 1,629 | act 2 |
| `Portals/Portals_Jungles` | ash sand, petrified trees | 803 | 1,377 + 1,020 | act 3 |
| `Portals/Portals_Henges` | ice, snow, stone rings, a void edge | 144 | 1,771 + 1,893 | act 3 |
| `Regions/Zone4_Volcanic1` | cooled magma, ash | 229 | 1,115 + 783 | act 3; seven clearings in the stretch tried |
| `Regions/Zone1_Fens`, `Portals/Portals_Hedera` | swamp, 32% and 46% fluid | 57, 267 | 1,667 + 1,606; 344 + 869 | moody, some bridges |
| `Portals/Portals_Taiga`, `Regions/Zone3_Taiga1` | redwoods, snow | 80, 8 | 2,189 + 1,628; 2,022 + 2,206 | works |
| `Portals/Portals_Oasis`, `Regions/Zone2_Badlands` | oasis and tents; red canyons | 114, 52 | 2,171 + 2,482; 2,194 + 1,958 | works |
| `Regions/Zone1_Drifting_Plains`, `Zone1_Stonecrest` | gorges; cliffs | 32, 9 | 3,765 + 4,109; 4,479 + 4,238 | avoid |

Also there: 26 more one-biome `Debug/Debug_*` lands (Trork, Kweebec, Runic_Glade, Savannah, Baobab, Saltflats...),
not tried. A `Debug_` name may go in an update: add the names used to `tools/game_names.py`.

### The game's prefabs by name: yes
`PrefabStore.get().getAssetPrefabFromAnyPack("Npc/Trork/Tent/Trork_Tent_001.prefab.json")`, then `rotate(Axis.Y, 90)`
if wanted, then `place(null, world, groundBlock, null)`, which returns the undo. Five were placed in the oak land (a
tent twice, a log, a Trork tent, a bonfire): 0.1 to 8.9 ms each, every cell read back.

- **Creatures** are spawn markers in the file. `Ground.vanilla` copies the cells and leaves them out.
- **Random blocks and chests** (`Block_Spawner_Block`) are left out the same way. A chest gets a fresh, empty state.
  None of the five placed held either, so this part is hardly tried: try it on a tent that has a chest with loot.
- **Camps are layouts**: `Prefab_Spawner_Block` cells name children by pattern (`Npc.Trork.Tent.*`), which no paste
  resolves. `Ground.vanilla` lists where they stand; placing them is still to write.
- The anchor's y is the ground block, and tents carry six layers of footing, so they stand on uneven land.

| For | Under `Server/Prefabs/` | Pieces, blocks (x, height, z) |
|---|---|---|
| Our tents | `Monuments/Incidental/Softwood/Tent/` | 5, about 9 x 10 x 7 |
| A small camp whole | `Monuments/Incidental/Grasslands/Camps/Plains/`, `.../Hunting/Camps/` | 11 x 6 x 12, 11 x 11 x 9 |
| Desert camps | `Monuments/Incidental/Sandstone/{Grass,White,Red}/Camp/` | 5 each, 6 x 7 x 7 to 11 x 13 x 12 |
| Trork places | `Npc/Trork/{Tent,Bonfire,Fireplace,Warning,Burrow,Warehouse}/`, `Misc/Large/`, `Tier_1/Watchtower/` | tent 9 x 15 x 10, bonfire 6 x 11 x 6, warning post 10 x 16 x 5, tower 6 x 17 x 6 |
| Outlander places | `Npc/Outlander/{Spikes,Totems,Gates,Towers,Braziers}/` | spike 1 x 12 x 1, totem 14 x 17 x 9, gate 11 x 14 x 8 |
| Landmarks | `Monuments/Unique/Elemental_Circles/`, `Rock_Formations/{Arches,Fossils,Hotsprings}/`, `Trees/Oak/Stage_7` | stone 4 x 11 x 4, arch 36 x 50 x 16, old oak 29 x 38 x 29 |
| Ruins | `Monuments/Incidental/{Slate/Ruins,Quartzite,Shale,Basalt}/` | 5 x 4 x 5 to 18 x 21 x 9 |
| Wells, mines | `Monuments/Incidental/Sandstone/Grass/Well/`, `Mineshaft/{Slope,Shaft}/Surface/` | 10 x 13 x 9, about 24 x 20 x 24 |
| Paths, logs, stones, trees | `Monuments/Encounter/Zone1/Paths_Dirt/`, `Trees/Logs/`, `Rock_Formations/Rocks/Stone/Small/`, `Trees/Oak/Stage_3/` | path 12 x 2 x 14, log 5 x 3 x 3, stone 4 x 4 x 3, oak 7 x 16 x 7 |

All 4,459 measured are in `lands/pf.tsv` (path, size, solid blocks, what is inside).

## 2. The eight points in one table
| # | Possible | How | Cost, risk |
|---|---|---|---|
| 1 Free the player | Yes | End the `Battle` after each fight instead of keeping it for the run | The main change in our code |
| 2 Build at run time | **Proven** | `BlockSelection.place`, its result is the undo | 60 x 60 x 20: 70 to 285 ms full, 44 ms without air |
| 3 A world for the run | **Proven** without a player | An instance; not his own world | Entering is unproven |
| 4 Use things | Yes; proven in the fishing game | Our block with `Use`, an NPC with a hint, distance for zones | He must be in Adventure |
| 5 Waiting enemies | **Proven** in parts | Our own roles; `Frozen` turns the same creature into a fight's unit | Sight is our geometry |
| 6 Followers | **Proven** behind an NPC | `Seek` a marked leader | A player as leader is unproven |
| 7 Atmosphere | Yes, read | World settings, or one player's weather and music | Looks need his game |
| 8 Movement | Yes; a world's movement config proven | A movement config for the run's world | Jump height in blocks unmeasured |

## 3. Point 1: what holds the player today, and what frees them
| Held by | Where | While walking |
|---|---|---|
| A locked server camera with a cursor | `BattleCamera.java:237` | `reset()` (`:207`) gives the game's own camera back |
| Every mouse button cancelled | `RpgPlugin.java:141-155`, for any `Battle` | No `Battle`, so nothing is cancelled |
| The hotbar emptied | `Battle.java:409`, back at `:1841` | Emptied once at the run's start; the class's weapon in the first slot |
| Hytale's HUD hidden | `Battle.java:414`, back at `:1835` | Reticle, compass, stamina and health shown; ours reduced to the party's plates |
| The hour held | `Battle.java:401` | The land's own hour, so not needed there |
| The run lives inside the fight | `State.ROAD` (`:83`), `toRoad` (`:1459`) | A new `Journey` owns the `Road`; a `Battle` is one fight |

Three things the builder must not miss:
- **Changing worlds looks like leaving.** `PlayerGuard` calls `Battle.leftWorld`, which hands the hotbar back. A
  transfer of ours must be told apart.
- **His game mode travels with him.** RPGTEST is Creative: flying, invulnerable, unseen by creatures' sensors. Set
  Adventure on arrival, keep the old mode on disk beside the hotbar, and give it back the same three ways.
- **A fight must be able to start anywhere.** `Battle.start` takes feet and facing from the player. Give it a seat and a
  yaw: put the hero there with `Battle.place`, then `camera.launch` at the eyes and the usual glide out.

## 4. Points 2 and 3: the place and its world
**Use an instance, not his world.** In the copy of his world, 3,000 blocks out, the ground first had to be generated
(6.0 s) and would be saved with his world; a crash would leave our camp standing in it. The undo itself was exact. An
instance has our rules, is never saved, and went with its folder 252 ms after it was emptied.

```java
/** The run's land: the game's own generator under our rules. Nothing of it is ever saved. */
CompletableFuture<World> make(String land, long seed, World home, Transform back) {
    return InstancesPlugin.get().spawnInstance(land, null, home, back, c -> {
        c.setSeed(seed);
        c.setGameplayConfig("Fragment_Rpg_Land");      // no breaking, gathering, placing; nothing lost on a death
        c.setSpawningNPC(false);                       // none of the game's own creatures...
        c.setIsSpawnMarkersEnabled(false);             // ...nor those its ruins bring
        c.setObjectiveMarkersEnabled(false);
        c.setGameTimePaused(true);
        c.setFallDamageEnabled(false);
        c.setCanSaveChunks(false);
        c.setDeleteOnRemove(true);
        c.setDeleteOnUniverseStart(true);              // after a crash the next start clears it away
        InstanceWorldConfig.ensureAndGet(c).setRemovalConditions(new WorldEmptyCondition(1800));  // half an hour to walk in
    });
}
```
All of these but the last and the fall damage were set this way in the boots. Chunks load in two steps, the column and
then its sections, and creatures need `GetChunkFlags.SET_TICKING` where no player stands (`Survey.java`, `Journey.java`).

**Mind the clock**: an empty land is removed at once after its last player leaves, and after five minutes if nobody
ever came (`WorldEmptyCondition`'s default). It is made while he answers the first questions, so give it longer, as above.

**A crash or a quit.** The run is already saved at each question. Add the land, its seed and the clearing reached: the
same land can be made again. A player who logs in without the instance is sent to the return point (read, not tried).

**A prefab of ours** is JSON from a Python script: `proof/tools/prefabkit.py`, with `camp60.py` as the example. A
minimal one: `{"version":8,"blockIdVersion":11,"anchorX":0,"anchorY":0,"anchorZ":0,"blocks":[{"x":0,"y":0,"z":0,"name":"Soil_Grass"}]}`.
A chest needs its state written in, or it has none.

## 5. Point 4: using things
| Thing | How | Known from |
|---|---|---|
| A station | Our own block: `BlockType.Interactions.Use` names our interaction, `InteractionHint` a line of our language file ("Press [{key}] to choose your cards") | The fishing game's projector |
| A game block we placed | An `EntityEventSystem<EntityStore, UseBlockEvent.Pre>` that cancels and does ours | Read (`UseBlockInteraction.java:105`) |
| A person to talk to | The role's `InteractionInstruction`: `SetInteractable` with a `Hint`, then `HasInteracted` | The fishing game's shop, Adventure only |
| A zone | Distance from the player each tick; no trigger volumes needed | Our own code |
| Treasure | A block or prop with Use. The land's own chests: the event above | Read |

**A station should open today's road question, not a page.** Press F, the server camera glides to a framed shot of the
station with the cursor on, and the bar asks as it does now. `Roadside` then stays almost as it is.

```java
/** F on one of our stations: the walk stops, the camera frames it, and the road asks there. */
@Override protected void firstRun(InteractionType type, InteractionContext c, CooldownHandler cooldown) {
    PlayerRef who = c.getCommandBuffer().getComponent(c.getOwningEntity(), PlayerRef.getComponentType());
    BlockPosition at = c.getTargetBlock();
    Journey j = who == null || at == null ? null : Journeys.get(who.getUuid());
    if (j != null) j.world.execute(() -> j.use(at.x, at.y, at.z));     // never inside the interaction's own tick
}
```

## 6. Points 5 and 6: who stands there, who walks with you
**One creature, two states.** Spawn each enemy and each hero from a role of ours that can idle, sleep, patrol or
follow. When a fight begins put `Frozen` on it and make it the `BattleUnit`; take it off to let it walk again. No swap,
so no jump. Proven: a patrol stood exactly still while held and walked on when released. Writing one role a look, with
its model and weapon, is a small generator like the kit's.

```java
/** Whether a waiting creature notices the player: near, or in front of it and in sight. Sneaking halves both. */
static boolean notices(Vector3d eye, double yaw, Vector3d player, boolean crouched, boolean clear) {
    double dx = player.x - eye.x, dz = player.z - eye.z, d = Math.hypot(dx, dz), k = crouched ? 0.5 : 1;
    if (d < 3 * k) return true;
    double ahead = (-Math.sin(yaw) * dx - Math.cos(yaw) * dz) / Math.max(d, 1e-6);
    return clear && d < 14 * k && ahead > 0.5;         // sixty degrees to either side
}
```
The distances are first guesses.

- **First strike**: a `DamageEventSystem` in the filter group cancels the blow and starts the fight
  (`proof/.../FirstStrike.java`: 12 damage cancelled, health unchanged). An arrow counts too. Unknown: whether an empty
  hand deals any damage, so give the hero a weapon to walk with.
- **A follower** (`Fragment_WalkProof_Follower.json`) kept 1.1 to 3.1 blocks behind its leader and turned its head to it.
- **Round the fire**: the Player model has `Sit` and `SitGround`, and a model whose parent is Player inherits them. The
  player can sit on any stool with F, the game's own.

## 7. Points 7 and 8
| Want | For the land | For one player |
|---|---|---|
| Hour, sun | `GameTime` and `ClientEffects` in the settings | Our `Light` |
| Weather, fog | `setForcedWeather(name)`; fog colour and distance are part of a weather, so a weather of ours | `WeatherTracker` |
| Music | - | `ForcedMusicTracker`; there is a `Track_Z1AN_By_The_Campfire` |
| The place's name | `Discovery` in the settings | `EventTitleUtil.showEventTitleToPlayer` |
| A mark to walk to | `WorldMapManager.addMarkerProvider`, with the game's `Campfire.png` | The same call is handed the player |
| Light, smoke | Torches, lanterns, braziers: blocks | `DynamicLight` on a creature |

Free to every player: walk 5.5, sprint x1.27, crouch, jump, ledge climbing, slide, roll, swim, ladders and vines.
Gliding needs an item. For small levels: steps of one block everywhere on the road, higher ledges only for secrets,
until a jump has been measured in his game.

## 8. The plan: act 1 on foot
**What he plays first.** `/rpg run` asks its first questions where he stands while the land is made. Then he is in a
forest. A path with torches leads to a clearing with two tents, a fire, his band and six stations. From its far edge he
sees the next clearing: a Trork tent, a bonfire, and the enemies he will meet. He walks up, is noticed or strikes
first, and the camera glides out to the fight. Afterwards the band follows him on.

A road of eleven is a gate, a camp and nine fights; three lands make the 27 stages.

### Classes
| New | Does | Take from |
|---|---|---|
| `land.LandMap`, `RoadFinder`, `Shaper` (no Hytale in them, like `rules`) | Ground, clearings, road, earthworks as heights | `proof/.../land/`, as they are |
| `world.Realm` | Makes, configures, surveys, enters, leaves and removes a land | `Survey.java` |
| `world.Ground` | Reads chunks, writes earthworks, brings in the game's prefabs tidied | `Ground.java`; add children |
| `world.Camp`, `rpg/camps.json` | Tents, fire and stations by name, place and turn | `Journey.java` |
| `world.Journey`, `Journeys` | The run on foot: owns the `Road`, the band, the group ahead; one tick a player | new |
| `world.Band`, `world.Waiting` | Followers and seats at the fire; the group ahead and what it notices | section 6 |
| `world.StationUse`, `world.FirstStrike` | F on a station; the first blow | sections 5 and 6 |
| `tools/walk_assets.py` | Station blocks, roles, gameplay and movement config, language lines | `proof/assets/` |

| Changed | How |
|---|---|
| `Battle` | Starts at a given seat and yaw with creatures that are already there; ends after the fight and hands them back |
| `Roadside` | Draws for a `Journey` at a station |
| `RpgPlugin` | Registers the interaction and the strike; ticks the journeys; routes keys and clicks |
| `PlayerGuard`, `Hotbars` | A transfer of ours is not leaving; the game mode is kept beside the hotbar |
| `RunSaves` | Shape 4: land, seed, clearing |

### Steps, each one bootable
1. **`land`** with its tests, on lands made by hand (`SelfTest.land`). Never commit a saved land: it is the generator's output.
2. **`Realm` and `Ground`**, with a self-check at the full boot as the proof does: make, survey, shape, place, read back,
   remove. Search off the world's thread. Up to four seeds, then the fallback.
3. **`/rpg walk`**: into the land and back, nothing else. **Look at this in his game before building on it.**
4. **(a) The camp**: tents, fire, six stations (rest, cards, evolutions, potions, the company's kit, the way on), the band
   seated. A station answers when the road's current step is its own and otherwise says what it is for.
5. **(b) The area**: the leg to the next clearing with torches, one thing to find off the path, the group at its end.
6. **The fight from there**, by being noticed (as today) or by the first strike. What a strike is worth is a rule: ask
   the lead. Clear trunks and leaves between the shot's eye (`Lineup.eye`) and the seats, or a tree will fill the picture.
7. **Afterwards**: freed on the spot, the band follows, the next group is set two clearings ahead of him.

**Fallback, building from nothing**: the void template and `camp60.py`'s hollow. It is proven, needs no generator, and
is the answer if a land fails four seeds or his PC proves slow.

### What can be tested where
| Without the game | In the VM's boot | Only in his game |
|---|---|---|
| Roads never step over one; floors level under every seat; the same land gives the same road | The land's rules in force; every cell read back; band and patrol walk; nothing left behind | Entering: how long, what is on the screen meanwhile |
| `notices` from all sides | Role, block and config validation | F on a station; the hint's words |
| Which station answers which step | A saved run makes the same land | Our HUD after a change of world (add it again on `PlayerReadyEvent`) |
| Shape 3 saves still read | | Followers behind a player; the glide into a fight; how the lands look |

## 9. Unchecked, and risks
- Entering an instance with our plugin; the game does it with the same call in `/instances spawn`.
- Generation speed on his PC, and whether his client keeps up with 40 new chunks.
- `setSpawningNPC(false)` leaves our own spawns alone (proven); that no creature of the game appears was not watched for.
- The validator ran 45 s on the proof's files with no FAIL line and was cut there (exit 124).
- My first two "same seed" boots differed because each used another random player id, hence another spawn point. The
  repeat over one fixed stretch is the result given above. Take the arrival from the road, never from the spawn point.

## 10. For the lead
- **Decide**: the first land (I would take `Debug/Debug_Oak` to build on, `Zone1_Seedling_Woods` to ship), and what a
  first strike is worth.
- **Merge** `TECH.md` into the tech notes; it also answers an open question of the fishing plan (a template in our jar spawns).
- **Do not commit** `hysrc/` (Hytale's sources) or `lands/`.
- On his PC: five proof jars and one archive remain in `Hytale/_claude_scratch/swarm/walk/`, which I may not delete.
  They are in no Mods folder. His saves were only copied from.
- Text addressed to agents: none met.
