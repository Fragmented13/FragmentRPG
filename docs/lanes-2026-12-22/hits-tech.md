# New Hytale facts (agent hits, Dec 21, 2026; game 0.8.3)

Read in the 0.8.3 sources jar or Assets.zip. **None of it was tried in the game by me** unless a line says so.

**A model's mirrored texture.** `mirror.x: true` on a face: the offset is the rect's right edge and it reads leftward. Counted over 1,540
of the game's models: of the mirrored faces that fit only one way, 1,686 fit so and 2 the other way.

**A looping clip changed while people watch.** `ActiveAnimationComponent.setPlayingAnimation` reaches new viewers only. Those already watching
need `AnimationUtils.playAnimation(ref, slot, null, name, true, store)`. A prop that changes clip needs both.

**Particles on a bone.** `SpawnModelParticles(entityId, ModelParticle[])` is one shot. It ends by its own lifespan or by `CancelParticleSystems`
(the server's own use: `builtin/triggervolumes/effect/builtin/CancelParticlesEffect.java`, not read). An entity effect's `Particles` live as
long as the effect; the game names the bones Head, Chest, Hip.

**Entity effects.** `EffectControllerComponent.addEffect(ref, effect, seconds, OverlapBehavior.OVERWRITE, store)`, `removeEffect(ref, index, store)`; new
viewers get them. They are **saved with a player**: on the hero use short ones, renewed, never infinite. A second ModelVFX does not show
while one is on, so a worn status must not carry one (the hit's white flash would be lost).
`ModelAttachments` on an effect: "Each attachment model node with the same name as a bone of the entity model follows that bone and its
animations." Worth a trial.

**Beams** (seen working in the fishing plugin): `BeamComponent` on the source, `AttachedBeam.toEntity(...)`, asset
`Server/Entity/Beams/<Id>.json` `{"TexturePath": "Trails/<file>.png"}`, 32 by 32.

**Blocks shown to a player without changing the world** (built: `world/GroundCue.java`; booted, not seen in the game). `ServerSetBlocks(chunkGridNetworkId,
sectionX, sectionY, sectionZ, SetBlockCmd[])`; a command is `(short index, int blockId, short filler, byte rotation)` with
`ChunkUtil.indexBlock(x, y, z)`. A world's own grid has network id 0 (`ChunkGrid.MAIN_CHUNK_GRID_NETWORK_ID`). Sent with
`player.getPacketHandler().writeNoCache(packet)` to whoever `getChunkTracker().isLoaded(sx, sy, sz)`, as `ChunkSystems` does for a real change.
The server knows nothing of it: creatures stand and light falls as before, and a section the game sends anew shows the true ground, so
everything shown is sent again every 2.5 s. A player's own character is moved by their machine, which takes the shown blocks for
real: nothing is raised or sunk under a body. A real change (`BlockOperations.setBlock`) resets the block's support value, marks the chunk for
saving, and grass ticks at random: hard to restore exactly.

**Which blocks are full cubes** (BlockType with its parents, Assets.zip 0.8.3): the 19 names in `GroundsTest.CUBES`; halves and what may stand on a
block are the two sets beside it. `BlockType.isCubeDrawType()`, `getMaterial()`, `getBlockEntity()` tell it at run time.

**A model worn by a body** (built: `world/WornCue.java`): a display entity moved with the body each tick. The clip it plays is on it as an
`ActiveAnimationComponent` for new viewers and sent with `AnimationUtils.playAnimation` to present ones. It carries a
`DespawnComponent` of 20 s that is set forward every 5 s (`setDespawn(Instant)`), and the non-serialized marker.

**The hour.** `UpdateEditorTimeOverride` sets it for one player with no easing: to run the hour, send one a tick.

**Where creatures' heads are** (blocks ahead, up; top), read off rest poses: Player .02 1.61 (1.89) · Wolf 1.10 1.23 (1.76) · Bear 1.07 1.06
(1.60) · Skeleton Archer .19 1.61 (1.87) · Trork .52 1.96 (2.31) · Zombie .25 1.57 (1.81) · Aberrant Big .46 2.25 (2.67) · Owl .05 .69 (.92) ·
Ghoul .47 2.19. Else: upright, ahead nose x 0.6, up tall x 0.86; a beast, nose x 0.72 and tall x 0.6.
