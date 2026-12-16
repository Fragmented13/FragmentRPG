# Presentation lane: how far animation can go inside Hytale (Dec 16, 2026)

Read tonight: the repository (read only); last night's `ui-feel`, `art` and `hytale` reports (not repeated); Hypixel's
`Server-0.8.1-sources.jar` in `ref/` (names quoted, nothing copied); `javap` on the 0.8.1 jar; Hypixel's Custom UI
type docs; pages on how other games stage a blow. No simulation was run. "Boot" means a boot in the PC's VM can
prove it; "eyes" means only Angel looking in his game can.

## The strongest findings

### 1. The server can send the client a smooth, eased camera move, and we do not use it

**What exists.** `server.core.modules.camera.CameraSequenceBuilder` is in the 0.8.1 jar (`javap`). It builds a
list of keyframes. Each keyframe has:
- a world position;
- a look (`Rotation3f`) or a point to look at;
- an optional `fov` and `depthOfField`;
- a length in seconds and an `EasingType`.

`sendTo(PlayerRef)` starts the sequence, and `onComplete(Consumer<PlayerRef>)` is called when it ends. The flags
(`protocol.CameraSequenceFlags`) are `LockInput`, `HideLocalPlayer` and `ReturnToGameplayCameraOnEnd`. The
packet is `PlayCameraSequence` (id 284). The client asks for keyframes in batches
(`RequestCameraSequenceKeyframes`) and says when it has finished (`CameraSequenceComplete`). `EasingType` has 31
curves, among them `BackOut`, `ElasticOut`, `ExpoOut`, `CubicInOut` and `QuintOut`.

**Why it matters.** `BattleCamera` sends a new `ServerCameraSettings` 30 times a second, and the tech notes record
the cost: a one-tick shake is undone by the next tick, a shake during a glide once snapped it 65 px in one frame,
and each swing takes two ticks. An eased track runs at the screen's own frame rate: a push-in that overshoots
(`BackOut`), a move alongside the bolt, a Signature's cut and hold, an FOV punch on a crit, each one call.

**What only his eyes can settle:**
- whether a sequence plays while the battle camera from `SetServerCamera` is on, and hands back to it after;
- whether the one-player time stop (`SetTimeDilation`) freezes the sequence, as it freezes the glide;
- whether the cursor stays on screen.

Nothing in the 0.8.1 sources calls the builder, so no vanilla feature shows it working. It is new, and nobody we
can read has tried it.

### 2. Most of the HUD's motion can run on the client, and the die should be the first to move

**What the docs list.** Hypixel's type docs give `Sprite` a frame rate, `RepeatCount`, `AutoPlay`, `IsPlaying`
and `Angle`; `ProgressBar` its own bar and effect textures; and every element an outline and a mask (full names in
the table at the end). The fishing plugin has run a `Sprite` and `ProgressBar.Value` in a HUD in Angel's game. Our
HUD uses neither (`tools/hud_ui.py`).

**What the die is today.** It is text:
- From half the wind-up, the move's dice show on the ribbon: "7 / 15, keeps 15 · needs 12".
- When the hit lands, a word shows over the target: "Hit 14" (motion tab, "The d20 rules on the stage").

Angel's answer on Nov 29 was "it tumbles in the wind-up and lands with the hit" (build log, line 1823). That is
not built. A tumble played as a client `Sprite` has no 30 Hz steps, uses no server ticks, and its frames can be
painted by script at the kit's density. It is the cheapest way to give the d20, the heart of the rules, a body.

### 3. The hit itself is well built; a turn lacks anticipation and an ending

The moment of the hit has everything:
- four weights;
- a real time stop for one player, of 0, 66, 100 or 133 ms;
- the flash;
- a shake that rides the camera's glide;
- a shove that comes after the stop (`actions.json`, `weights`).

What is thin is before and after the hit.

**The wind-up** is a clip at its authored speed. The floor is 300 ms (`minWindup`). A caster's Strike is 300 ms of
wind-up and 360 ms of flight. In Dark Souls 3, the attack signal plus the attack must last "at least 340ms", and
longer for a move the player has not seen (Game Developer, "Anatomy of an Enemy Attack"). Our 300 ms floor is at
the edge for a shown enemy move, and no move holds a pose at the top of its wind-up.

**Clip speed and blend.** An item-animation set of our own can set `speed` and `blendingDuration` for each clip
(`protocol.ItemAnimation`). That would let a wind-up slow into a held pose and a release snap out of it. The tech
notes proposed this on Nov 30 ("re-time or borrow", check 13). It is still untried.

**The ending.** The last blow of a fight plays like any other kill. Time at a quarter speed for 0.4 s was tried in
his game and works (motion tab, "Also tried and not built"). Expedition 33's team uses "time dilation, focal
length, camera shakes and camera movement" for key moments, and gives victory "a juicy freeze frame"
(MobileSyrup, 27 Nov 2025). We have every one of those pieces and use only the shake.

**Hurt by weight.** Hytale 0.8 added heavy hurt clips. Our notes have `HurtHeavy` on the Skeleton and the Zombie;
Hypixel's notes have `Hurt_Heavy` on the Goblin and the Skeleton. Read the exact spelling in Assets.zip before
using it. `clips.json` uses only `Hurt` and `HurtBurn`, so a crit gets the same reaction as a light blow.

### 4. Hytale has its own pieces for things the fight draws by hand

None of these appears in our Java (checked by grep). The table at the end gives each one's exact names. The ones
that matter most:
- **A boss bar** (`UpdateBossBar`, with a `Progress` from 0 to 1) for the Chieftain and the Brute.
- **Nameplate colours** (`Nameplate.setColor`, 11 colours). Our plates are nameplates, so a plate can turn Ember
  while its unit Burns.
- **An outline** from a ModelVFX (`highlightColor`, `highlightThickness`) around the picked target, or around the
  enemy whose shown move is firing.
- **A status that carries a model**: an entity effect's `ModelAttachments` (Update 8). A frost crust, stone plates
  or a Taunt banner sit on the bones and leave when the effect ends, with no prop entity.
- **Floor cracks for one player** (`UpdateBlockDamage`), and a way to stop the particle systems the server
  started (`CancelParticleSystems`). The second lifts the old rule "a loop started by the server cannot be
  stopped".
- **Smears**: the `Trail` asset, drawn by the client behind a claw, a blade or a bolt.
- **Weather, sun, bloom and music states for one player**, for a boss's room.
- **A camera shake asset of our own with a `thirdPerson` config.** Check 18 tried only vanilla shakes by packet.
  This is worth one check, though item 2's camera sequence may make it moot.

### 5. Limits that stand

- The server runs 30 ticks a second. Anything finer has to run on the client: a clip, a sprite, a particle
  system, a camera sequence.
- A model has at most 255 nodes. Texture sides are multiples of 32. Creatures are drawn at 64 px a unit and props
  at 32 (Hypixel's art article, in last night's `art` report).
- A particle can neither glow nor light anything; only a model can. From Update 9, the client drops one-shot
  particle effects when its particle limit is full (pre-release notes). So a hit that must be seen stays a prop.
- We cannot add bones to Hytale's creatures, and there are no shaders or post-processing of our own (Hypixel's
  Q&A, May 26).
- A HUD takes no input; only a page does. Reading clicks by their screen point (check 19) is still right.

## What is weak today (presentation only)

| Weak | Evidence | Fix (SPEC item) |
|---|---|---|
| The die has no body; it is text | Motion tab, "The d20 rules on the stage"; Angel's Nov 29 answer is not built | 1 |
| The camera steps at 30 Hz, and the shake has to ride it with care | Tech notes, "How a hit feels" (0.1.20 to 0.1.23) | 2 |
| No held pose at the top of a wind-up; clips play at their authored speed | `actions.json` templates; check 13 never run | 4 |
| A fight ends like any kill | Motion tab, "Also tried and not built" | 3 |
| One hurt clip for every weight | `clips.json` | 4 |
| Statuses read as words and tints; "on the ground" is particles only | Motion tab, "The bar", point 3 | 7, 9 |
| A boss looks like an elite with a bigger number | No boss bar and no phase beat in the code | 6 |
| Nothing in the world marks the picked target except a ring on the ground | `MarkCue` | 5 |
| The four Signatures share the skill templates; only the Mage's kit has a table of layers | Motion tab, "The mage's kit" | SPEC §4 |

## What other games do, with numbers where they exist

| Game or source | What it does | Lesson for us |
|---|---|---|
| Expedition 33 (MobileSyrup, MIGS 2025) | Time dilation, focal length, shakes and camera moves mark key moments; enemy clips exaggerated to be read; "a juicy freeze frame" on victory. No numbers | Use our time stop and camera for the ending, not only for hits |
| Dark Souls 3 (Game Developer, "Anatomy of an Enemy Attack") | Signal plus attack at least 340 ms, longer for a new move; hitbox live 2 to 4 frames; bait pose at least 240 ms; end pose at least 170 ms; perception about 100 ms | Enemy wind-up floor of 400 ms; hold the end pose 240 ms |
| Animation principles (Game Developer, "The 12 principles...") | Longer anticipation for telegraphs, but "too long ... unresponsive"; exaggerate with "plusing"; hold poses longer than real | A held pose at the top of a wind-up |
| Baldur's Gate 3 (Game Developer) | Dialogue checks "called up on a big screen"; combat rolls "thankfully near-invisible"; the dice sound can be "distracting" | Small, quick die on an ordinary blow; large only when it decides something |
| Honkai: Star Rail (GamesRadar) | An ultimate's flashes "hurts my eyes"; a setting was promised | Calm mode, and a shorter Signature on its second play |
| Sea of Stars (Nintendo Life) | A big enemy move shows "locks" that say what breaks it | A shown move should also show what answers it |
| Persona 5 (Game Developer; `ui-feel` screenshots) | "One More", the All-Out Attack, a stamped word and a slanted number | The stamp for a crit and a nat 20 |

**Not found tonight:** frame timings for any turn-based game's attack. The Persona 5 All-Out Attack video's
transcript was refused (403). So the SPEC's timings rest on the numbers above and on what Angel already picked in
his game: a 500 ms dash, a 267 ms tint, a 360 ms bolt.

## Capabilities we do not use (hand-in 1)

Everything here was read in 0.8.1: `Server-0.8.1-sources.jar`, and `javap` on the 0.8.1 jar for the camera and
particle classes. In the Proof column:
- **Boot** means a boot can prove it: an asset loads, a class resolves, or a packet is built and sent without an
  exception.
- **Eyes** means only seeing it in the client proves it.

| Capability | Exact names (0.8.1) | What it gives a fight | Proof |
|---|---|---|---|
| Eased camera tracks | `CameraSequenceBuilder` (`keyframe`, `keyframeLookingAt`, `baseFov`, `addFlag`, `onComplete`, `sendTo`), `CameraKeyframeBuilder` (`position`, `look`, `lookAt`, `fov`, `depthOfField`), `EasingType`, `CameraSequenceFlags`, packet `PlayCameraSequence` | Smooth push, follow, dolly, FOV punch and Signature cuts at the client's frame rate | Boot: it builds and sends. Eyes: it plays over the battle camera, hands back, and stops with time |
| Client-run HUD animation | `.ui` `Sprite` (`FramesPerSecond`, `RepeatCount`, `AutoPlay`, `IsPlaying`, `Angle`), `ProgressBar` (`BarTexturePath`, `EffectTexturePath`, `Direction`), `CircularProgressBar` (`Value`, `Color`), `TimerLabel`, `OutlineColor`/`OutlineSize` | Tumbling die, mana and Signature fills, a ring timer, outlined plates | Sprite and ProgressBar.Value proven in the fishing HUD. Each new property: eyes (check 11 rule) |
| Clip timing in our own set | `protocol.ItemAnimation` `speed`, `blendingDuration`, `looping`; `AnimationUtils.playAnimation(ref, slot, setId, clip, sendToSelf, accessor)`; `AnimationSlot` Movement, Status, Action, Face, Emote, ServerAction | Held wind-up poses, snapped releases, slower deaths, re-timed Roars | Boot: the set loads. Eyes: how it looks |
| Heavy hurt clips | `HurtHeavy` or `Hurt_Heavy` (spelling to read in Assets.zip 0.8.1) | A crit and a kill read differently from a light blow | Boot (the name exists, `game_names.py`). Eyes |
| Boss bar | `UpdateBossBar(entityNetworkId, name, hide, hardMode, progress)`, `HudComponent.BossBar` | The boss's own bar, its phase, a hard-mode look | Eyes |
| Titles | `EventTitleUtil.showEventTitleToPlayer`, `ShowEventTitle` (primary, secondary, icon, fade in, fade out, duration), `EventTitleStyle` Default, Major, GoblinBreach, VoidEviction | A Signature's name, a phase change, "Victory" | Proven in the forge and fishing plugins; not used in the RPG. Eyes for the styles |
| Nameplate colour | `Nameplate.setColor(NameColor)`: Red, Ember, LegendaryGold, Sunlit, KweebecGreen, Teal, Sky, Orchid, Rose, Violet, Azure | Plates coloured by status, elite or intent | Eyes |
| Outline highlight | `ModelVFX` `highlightColor`, `highlightThickness`, `useBloomOnHighlight`, `useProgessiveHighlight` (Hypixel's spelling), `noiseScale`, `noiseScrollSpeed`, `animationRange` | The picked target and the enemy whose shown move fires are outlined | Boot: the asset loads. Eyes |
| Models carried by a status | `EntityEffect.getModelAttachments`, `getCosmeticsToHide`, `getModelChange`, `getModelOverride`, `getStatusEffectIcon`; `ApplicationEffects` `entityAnimationId`, `screenEffect`, `particles` | Frost crust, stone plates, a Taunt banner; a status's own idle | Boot: the asset loads. Eyes |
| Camera shake asset | `CameraShake` (`firstPerson`, `thirdPerson`), `CameraShakeConfig` (`duration`, `startTime`, `continuous`, ease in and out, offset, rotation), packet `CameraShakeEffect(cameraShakeId, intensity, mode)` | A client-smooth shake, if it moves the battle camera at all | Eyes (check 18 saw nothing for vanilla shakes) |
| Floor cracks | `UpdateBlockDamage(chunkGridNetworkId, blockPosition, damage, delta)` | A heavy slam or a kill cracks the floor for one player; nothing changes in the world | Eyes |
| Stopping effects | `CancelParticleSystems` (system ids, region min and max, `instant`) | A lingering Burn or frost ends when its status ends | Eyes |
| Per-player particles with colour and scale | `ParticleUtil.spawnParticleEffect(id, pos, …, scale, Color, viewers, accessor)`, `SpawnParticleSystem.maxDuration` | One system tinted per element and sized per unit, sent only to the fight's players | Boot. Eyes |
| Weather, sun, bloom | `UpdateWeather(weatherIndex, transitionSeconds)`, `WeatherTracker.setOverrideWeatherIndex`, `UpdateSunSettings`, `UpdatePostFxSettings` | A boss fight's storm, a low sun, a bloom swell on a Signature | Eyes |
| Music and audio states | `SetAudioState(audioStateIndex, valueIndex, transitionOverride)`, `UpdateForcedMusic(containerIndex)`, `PostMusicEvent` | A boss theme, a calm camp | Eyes |
| Smears and trails | `Trail` asset (`Edge`), a `ModelAsset`'s `trails` | Arcs behind claws, blades and bolts | Boot: the asset loads. Eyes |
| Beams | `BeamComponent`, `AttachedBeam` | A Healer's tether, a Mend line | Proven in fishing. Eyes in the RPG |
| Per-viewer hiding | `EntityVisibilityFilter` | Hide a seat's prop from one co-op player | Boot |
| Notifications | `NotificationUtil.sendNotification`, `NotificationStyle` Default, Danger, Warning, Success | Loot and level-up toasts outside the fight | Eyes |
