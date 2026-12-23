# Sound, music, ambience: Hytale facts (0.8.3)

Read Dec 21, 2026 in `Server-0.8.3-sources.jar` and `Assets.zip` 0.8.3. Nothing here was tried in the game by this lane. "Unproven" says so.

## A pack's own sounds
- Files: `Common/Sounds/...`, Ogg Vorbis, 48000 or 44100 Hz. Mono is required only for a sound on a model's animation. Music: `Common/Music/...`.
- Event: `Server/Audio/SoundEvents/**.json`, id = file name. Keys: Volume dB (-100..10), Pitch semitones (-12..12), StartAttenuationDistance (2), MaxDistance (16), SpatialBlend (0.6), MaxInstance (50), PreventSoundInterruption, AudioCategory, StateBindings, DuckingRules, BypassDucking, Parent (SFX_Attn_VeryQuiet/_Quiet/_Moderate 8..25/_Loud 15..45), Layers (1 to 8).
- Layer: Volume, StartDelay s, FadeIn s, Looping, Probability %, ProbabilityRerollDelay s, RandomSettings {MinVolume <= 0, MaxVolume 0..10, MinPitch -12..0, MaxPitch 0..12, MaxStartOffset}, Files (each `Sounds/....ogg`, one picked at random), RoundRobinHistorySize 0..32 (the same file does not come again within so many plays).
- A pack's event may name the game's own files by path, so nothing is copied. The fishing mod's own files and events work this way in the game (0.7.x).

## Playing one
- `SoundUtil.playSoundEvent2dToPlayer(PlayerRef, int, SoundCategory, float volume, float pitch)`; `playSoundEvent3d(int, SoundCategory, x, y, z, volume, pitch, [Predicate], accessor)` (players within MaxDistance); `playSoundEventEntity(int, networkId, volume, pitch, accessor)`; `playSoundEvent2dToWorld`. SoundCategory: Music, Ambient, SFX, UI, Voice.
- **No packet stops or fades a sound that was started.** What can be stopped: an entity with an `AudioComponent` (`addSound(index)`), which ends with the entity (the game's own emitter: TransformComponent, AudioComponent, NetworkId, Intangible, NonSerialized; `AmbientEmitterSystems`); or an event with a StateBinding that mutes with a fade.
- So a looping event must never be played as a one-shot. 176 of the game's events loop (`events_measured.json`, key `loop`).

## Mixing
- `AudioCategory` (`Server/Audio/AudioCategories`): roots AudioCat_Music, _Ambient, _SFX, _Voice, _UI; volumes add along Parent; DuckingRules {TargetCategory, DuckingVolumeDb, AttackMs, HoldMs, ReleaseMs, Curve, ReleaseCurve, Priority}, MaxDuckingDb. Volumes: Music_In_Game -14; Sword, Daggers, Mace, Shield, Shortbow -6; Battleaxe -4; Discovery -6; Inventory -4; NPC_Skeleton -5; Footsteps +6; Abilities, Magic_Staff, BlockSounds, UI, NPC, Ambient 0.
- `AudioState` (`Server/Audio/AudioStates`): Authority Server or Client, Values, DefaultValue, DefaultSyncTo {Point Immediate|NextBeat|NextBar|ExitMarker|NextMarker, Offset, BarMultiple}, DefaultTransition {Duration {Bars, Beats, Ms}, Curve, SyncTo, Delay, PostEvent}, Transitions. For one player: `store.getComponent(ref, AudioStateComponent.getComponentType()).setValue(AudioState.getAssetMap().getIndex(id), value, transitionOrNull)`.

## Music for one player
- `ForcedMusicTracker` component: `setCurrentContainerIndex(MusicContainer.getAssetMap().getIndex(id))`; 0 gives the world's own music back. The game's encounters do exactly this. By hand: `/audio music force <id>`, `/audio music clear`, `/audio state set`.
- `MusicContainer` (`Server/Audio/MusicContainers`): SingleTrack, Random, Sequence, Horizontal (phases on an AudioState), Segment (tempo, layers that a state fades in and out, entry and exit markers).
- What fits, LUFS as on the disk (the category takes 14 dB off):

| Use | The game's | Length, start |
|---|---|---|
| Fight, two layers made for it | `Z1D_The_Deepworks_Explore/Combat_Loop_120_4-4` (-18.2 / -15.8, A minor) | 180 s |
| Fight | `Z1C_Guttering_Hollows_Explore/Combat_74_4-4_S1_E65` (-21.6 / -18.8, G minor; exit at bar 64, clip start -1 bar) | 218 s |
| Fight | `Event_The_Veil_Draws_In_Explore/Combat_75_6-4_E40` (-30.6 / -26.9, G minor; exit at bar 40) | 192 s |
| Boss | container `Track_Z1D_Goblin_Boss`: Phase1, Interlude, Phase2, Phase3, Ending on `AudioState_Goblin_Boss_Phase` (168 bpm, 3/4) | 118, 17, 126, 73, 14 s |
| Mini-boss | `Z1D_Goblin_Ogre` | 68 s |
| Camp | `Track_Z3AN_Stars_Above_The_Campfire`, `Track_Z2AN_Embers_Of_The_Campfire` (not `Track_Z1AN_By_The_Campfire`: in B, it clashes with our notes) | 325, 226 s |
| Road | `Track_Z1AD_Journeymans_Quest` | 279 s, at once |
| Crypt | `Track_Z2D_Ancient_Tombs` | 291 s, 0.4 s in |
| Victory | the boss's Ending; `Music/zUnused/` has a 10.9 s sting (used by nothing, may vanish) | |
| Loss | none in the game | |

## Ambience
- `AmbienceFX` is chosen by the client from environment, weather, shelter and time; no packet sets one for a player. A place's bed is therefore an emitter entity with a looping event.
- Beds: fire `Sounds/Items/Campfire/Campfire.ogg` (event SFX_Campfire_Default_Loop); night woods `Sounds/Environments/Zone1/Environments/Forest/Night/Z1_Forest_Night_Stereo_LOOP.ogg`; crypt `Sounds/Environments/Global/Temple/Env_Temple_Stereo_LOOP.ogg` or `.../Zone1/Environments/Dungeon/Z1_Dng_Stereo_LOOP.ogg`; height `.../Zone1/Environments/Mountain/Z1_Mountain_Wind_Stereo_LOOP.ogg`.

## The game's files that start at once (good as layers under ours)
Bone_Hit_01..05, Metal_Hit_01..03, Stone_Hit_01..15 and Stone_Hit_Debris_01..04, Wood_Hit_01,02,04,05, Branch_Break_01..03, Ice_Hit_01..05, Glass_Break_01..05, Crystal_Magic_Sweetener_01..05, Mushroom_Hit_01..05, Cocoon_Hit_01..02, Coins_Hit_01..05 (all `Sounds/Blocks/...`), Shield_T1_Impact_01..03, Mace_T1_Impact_01..05, Sword_T2_Impact_01..03, Battleaxe_T2_Impact_01..03. Late, not for a hit: Arrow_Impact_03/04 (100 ms), Skeleton_Spellbook_Impact (154 ms), Staff_Flame_Fireball_Impact (top at 260 ms).

## Added Dec 22, 2026 (read, not tried in the game)
- `SoundUtil.playSoundEvent3dToPlayer(Ref<EntityStore> player, int event, SoundCategory, x, y, z, float volume, float pitch, accessor)` plays for one player alone (0.8.3 sources, SoundUtil lines 612 to 671; `Beacon` has used it since 0.7.0).
- A block's own loop: `BlockType.AmbientSoundEventId` (our `Fragment_Rpg_Fire` names `SFX_Campfire_Default_Loop`): the client plays it at the block and ends it with the block. The one kind of loop a pack may use without a way to stop it.
- `SFX_Trork_Chieftain_Hurt` is on the game's list of events and could not be measured (no loudness, no length read). Nothing of ours names it any more.
- A channel of ours under `AudioCat_Ambient` (`AudioCat_Rpg_Place`) and five under `AudioCat_SFX`/`_UI`: the parents were read in 0.8.3; that a pack may add children is proven only for the fishing mod's SFX.
