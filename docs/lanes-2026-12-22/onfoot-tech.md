# onfoot: engine facts (Hytale 0.8.3), for the tech notes

Read Dec 22, 2026 in the server's sources (`walk/hysrc`) and with `javap` on `Server-0.8.3.jar`. "Read" is not "seen in the game".

## Things seen from afar
- **A particle system's own keys decide how far it is drawn** (the server's documentation of `ParticleSystem`): `CullDistance` "how far away the system still renders", 40 by default, a value under 1 is
  the default; `BoundingRadius` "the radius of the sphere used for the visibility checks", 10 by default; `IsImportant` "the system still renders when it is outside the player's field of vision,
  beyond the CullDistance or occluded". So a landmark is `IsImportant` with a wide radius. (The fishing notes had this as unknown.)
- `ParticleUtil.spawnParticleEffect(String, Vector3dc, List<Ref<EntityStore>> to, accessor)` sends to the listed players however far; the forms without a list reach 75 blocks.
- No packet takes a system away. A light that must go when a step is done is a short system sent again: ours lives 2.4 s, up for half of it and down for the other, sent every 1.2 s; two of them add up
  to one steady light, and it is gone two seconds after the last.
- An entity is sent within the client's view radius (chunks x 32) and only while its thickness is at least `0.000035 x distance²` (`EntityTrackerSystems.ENTITY_LOD_RATIO_DEFAULT`): 0.13 blocks
  at 60 blocks, 0.35 at 100. A model that marks something far off needs a hit box to match.

## Where a thing stands on his screen
- The player's own lens is the picture's height in degrees, 96 on Angel's PC (check 10): the picture is 126 degrees wide at 16 to 9.
- `HeadRotation.getRotation()`: yaw 0 looks along -z, a quarter turn more along -x; **pitch above 0 looks up** (`PhysicsMath.vectorFromAngles`: y is the pitch's sine).
- A tall light at bearing b, seen with pitch p, crosses the row of the screen that lies k above the middle (k = its angle) at `tan b x cos(p + k) / cos k` half-units from the middle
  (`foot/Guide.across`; held by a test that projects the light point by point).

## Sound
- `SoundUtil.playSoundEvent3dToPlayer(ref, index, category, x, y, z, volume, pitch, accessor)` sends nothing when the place is farther than the event's own `MaxDistance` (16 by default). What calls
  from sixty blocks is played from a point five blocks from his ears on its side, as loud as we want it.

## The interface
- `CustomUIHud(PlayerRef, String key, int zOrder)` and `setZOrder`: which of several panels lies on top can be said. Not used yet, not tried.
- `HudComponent.Compass` is hidden while a journey is walked (a fight hides it already).

## Checking assets without a boot (new, works in a unit test)
- The server's own readers run in a test: `ParticleSpawner.CODEC.decodeJsonAsset(new RawJsonReader(chars), new AssetExtraInfo<>(path, new AssetExtraInfo.Data(ParticleSpawner.class, id, null)))`, then
  `info.getUnknownKeys()` must be empty and `info.getValidationResults().logOrThrowValidatorExceptions(HytaleLogger.getLogger(), id)` throws exactly where a boot would refuse the file.
- They also ask whether a picture exists: `CommonAssetRegistry.addCommonAsset(pack, new FileCommonAsset(file, "Particles/...", bytes))` tells them first (`WayFxTest`).
- What names another asset (a system its spawners, a model its sounds) is looked up in the running server's store and cannot be read this way.
