# New engine facts from the lane `forms` (Dec 22), for the tech notes

Read in the server's sources of 0.8.3 (`walk/hysrc/src/...`) or in `creatures/creatures.json`; none of it tried in a game yet, unless it says so.

**A body's size** (`server.core.modules.entity.component.EntityScaleComponent`, id `EntityScale`, codec key `Scale`, a float)
- Any entity may have it: an NPC, a display entity, a player. `getScale / setScale`; `setScale` marks it for the clients.
- `EntityTrackerSystems` sends it as `ModelUpdate(model, scale)`: the whole model goes with every change of size, to everybody who sees the
  body. With no component the packet says 0. So a body is made to grow in a few steps (ours: 5), not one a tick.
- `EntityScaleBoundingBoxSystem` keeps the bounding box in step with it.
- It is **saved** with the entity, a player's too. A server that dies while a player is a giant would leave him one: our plugin sets it back
  when he is ready (`FormCue.mend`, called in `RpgPlugin.onPlayerReady`).
- Vanilla's own uses: the entity spawner's page, block entities, items on the ground, the builder tools.

**An effect that lasts** (`EffectControllerComponent.addEffect(ref, effect, seconds, OverlapBehavior.OVERWRITE, store)`): what our flashes
use already. A colour that is to stay is put on again before it runs out (ours: every 2 s, for 3 s); two of our effects on one body are
two entries, and which tint the client shows on top is for the first boot to say.

**The hour a player sees** (`UpdateEditorTimeOverride(InstantData, paused)` and `ClearEditorTimeOverride`, `world/Light.java`, seen in the
game since check 14): a new one may be sent every tick, which is how the sky goes dark and comes back in a moment
(`FormCue`, 250 to 650 ms, 50 ms a step). Whether the client moves the sun or jumps is for the first boot.

**Creatures used as guests** (`creatures.json`, read from the game's models)
| Model | Its clips we use | How long |
|---|---|---|
| `Emberwulf` | `Spawn` as it comes, `Idle`, `Run`, `Emberwulf_Default:Bite` (an item animation set) on the Action slot, `Laydown` as it goes | 1.0, 2.0, a loop, 0.667 with its contact at 0.383, 1.0 s; the model brings its own fire (`Fire_Crest`, `Fire_Mouth_Spawner`) |
| `Hawk` | `Fly` on its way, `Alerted` as it settles, `Idle`, `Death` as it goes | a loop, 1.0, 1.0, 0.667 s |
Neither has a role here: each is a display entity with the model on it.

**The ground** (`Soil_Leaves` is in the game's own prefabs, `walk/lands/pf.tsv`; whether it is a full block was not read, so it is not used).
A look of the ground can now show the sides of a hole in a block of its own (`walls` in `rpg/ground.json`): blocks under the surface, in the
player's client alone like the rest of the ground.
