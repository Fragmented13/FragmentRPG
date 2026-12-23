# Engine facts of lane folk (Hytale 0.8.3, Dec 22)

Read off the server's own code or run on the server here (stand-ins); nothing of it was seen in the game. "Dec 21" means read then out of Assets.zip by the band lane.

| Fact | How it is known |
|---|---|
| `NPCPlugin.spawnNPC` gives nothing in a chunk that does not tick: a WARN "Unable to handle non-spawned entity", no body. `Realm.live(middle)` first, then try once a second | FOLKCHECK's first run: "0 of 1 could be stood" at every stop; after `live` all stood |
| A role of ours can wear a model of the game's by `Appearance` alone, with no items and `Instructions: [{}]` | `pack` boot: 0 faults |
| A model asset of ours may name clips of ours in `AnimationSets`; `ClipCue.worn` finds them, and what is not worn is noted, not thrown | the hand, the dice and the rope on the server |
| An item animation set of ours (`Rpg_Folk`, Parent `Default`) plays on a body that holds nothing, by the set's name and the clip's | the plugin's own clip cue; on screen unproven for a body with an empty hand |
| `Battle.settle` stops the clip, and the model's own `Idle` goes on: a creature of ours needs an `Idle` that is its rest | the rope waits so before it falls |
| `PhysicsMath.pitchFromDirection`: up is positive (0, 1, -1 gives +0.785); `headingFromDirection(1, 0)` is -1.571, so east is yaw -90 degrees | run |
| `Deco_Rope` is a "Pipe" variant: rotation 4 lays it north to south, rotation 1 leaves it standing. One block long only: two of them in the air look cut off, so the toll's rope is a model of ours | the block's own variant table, renders |
| Seats, height of the board over the ground: Crude Stool 0.5, Ancient Chair 0.5, Desert Chair 0.48, Lumberjack Chair 0.57. `Deco_Trork_Cage`: 1.88 wide, 2.08 tall, floor at 0.12, its sides closed to about 1.5 | the models (Dec 21) measured |

## The player's body, for clips of our own
Nodes: Origin > Pelvis > Belly > Chest > Head and Neck; Chest > Shoulder > Arm > Forearm > Hand > Attachment; Pelvis > Thigh > Calf > Foot. Worked out from the posed people of Dec 21 (`folk/tools/body.py`, `fk.py`), in 1/64 block: a joint is given in its own box and in its parent's.

| Joint | own box | parent's box | box size |
|---|---|---|---|
| Belly | 0, -8, 0 | 0, 4, 0 | 26 x 16 x 18 |
| Chest | 0, -11, -3 | 0, 5, -3 | 27.4 x 21.6 x 19 |
| Head | 0, -20, -2 | 0, 8, -1 | 30 x 28 x 28 |
| R-Arm (left mirrored) | 2, 8, 0 | -14, 7, 0 | 7.8 x 20 x 12 |
| Forearm | 0, 8, -1 | 0, -10, -1 | 8 x 16 x 12 |
| Hand | 0, 5, 0 | 0, -8, 0 | 10 x 12 x 14 |
| Thigh | 0, 11, 0 | -7.5 or 7.5, -1, 1 | 10 x 20 x 12 |
| Calf | 0, 12, 2 | 0, -10, 2 | 10 x 24 x 12 |
| Foot | 0, 3, -6 | 0, -10, -4 | 13.3 x 7.6 x 19 |

- The Pelvis box is 25.5 x 11.8 x 17.6; its middle is 50.8 over the ground when he stands. Sitting on the ground is the Pelvis 44 lower; on a stool of half a block 15 lower.
- The arms rest about 5 degrees out from the body.
- A held item: its origin lies at 0, -1, 0 in the hand's box, its +Y runs along the hand's +z, its z is the hand's -y. A stick stands upright when the hand undoes every turn above it and then pitches -90 (`UP` in `tools/folk_clips.py`, worked out key by key).
- A sitting pose with a long dress (`Dress.blockymodel`) hangs the skirt straight down through the ground: who sits on the ground wears trousers.
- Thighs 74 degrees out and the calves folded 140 read as crossed legs from the front; at 50 the knees hide behind the hands and he looks cut off at the waist.
