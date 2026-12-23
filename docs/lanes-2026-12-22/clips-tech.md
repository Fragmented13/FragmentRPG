# New Hytale facts (agent clips; read in Server-0.8.3 sources and Assets.zip 0.8.3, Dec 21; "film" is the film of Dec 21)

- `AnimationUtils.playAnimation` checks a clip against the model's sets for every slot but Action and Emote. Slots: Movement, Status, Action, Face, Emote, ServerAction.
- Item animation sets (`Server/Item/Animations`): a child's `Animations` are combined over its `Parent`'s; camera and `WiggleWeights` come from the parent (they must not be null, so a set of ours needs a `Parent`). Entry keys: ThirdPerson, ThirdPersonMoving, ThirdPersonFace, FirstPerson, FirstPersonOverride, KeepPreviousFirstPersonAnimation, Speed, BlendingDuration (default 0.2), Looping (default false). Clip files must lie under `Characters/` or `NPC/`.
- Model `AnimationSets`: Looping defaults to true, BlendingDuration 0.2 (hurts use 0.1, spawns 0); several entries are variants the client picks from: Wolf Hurt 5, Skeleton and Zombie Hurt 4 + HurtHeavy 4, Trork Hurt 2 + HurtFall 2, Brute Hurt 3, Player Hurt 4 + HurtFall 2; Bear, Ghoul, Owl Hurt 1. SniffAir of the wolf is its Howl at speed 2. The zombie's Wake is its Idle for 2 s (it does not rise). The big zombie has Laydown, Sleep and Wake (2 s each).
- `holdLastKeyframe` does not hold a one-shot on the Action slot (film: `Battleaxe:DownstrikeCharging` went back to idle). A held pose needs `Looping: true`.
- `ThirdPersonMoving` (legs left out) exists on 301 of the 500 measured clips: the Trorks', the zombie's, the archer's and the heroes'; not on the wolf's Bite or the bear's three.
- The Ghoul's `Spawn` set loops: it has to be stopped when it ends. `Default:Guard` on the player lasts 167 ms and does not hold; `Shield:Guard` loops and holds.
- `Model.createScaledModel` draws random and conditional attachments, so a child model of ours keeps a Trork's armour.
- The Brute has a left arm only (the right arm's nodes are empty).
- Particle systems usable for told and broken blows: `Combat_Unblockable` (one red pulse on a body), `Stunned` (stars round a head, 5 s), `Buff_Enrage` (endless), the spawner `Feastmaster_Slam_Indicator_Edge` (a red rim alone, 1.5 s).
- Every length and contact: `src/main/resources/rpg/clip_times.json` (tool `tools/clip_times.py`).
- `Feastmaster_Slam_Indicator_Edge` is one flat ring (its particle turned 90 on X, scale 0.55), red, orange in its last quarter, 1.51 s; the game's `Feastmaster_Slam_Warning` lays it with two filled circles and says to scale the system to the radius.
- The rules' `Fight` clears `burstDue` as it is made: set it after, before `advance()`.

# The moments (agent bosses, Dec 22; read in the 0.8.3 server jar and sources, nothing booted)

- **The game's title**: `EventTitleUtil.showEventTitleToPlayer(PlayerRef, primary, secondary, EventTitleStyle, icon, duration, fadeIn, fadeOut)` in seconds; the styles are `Default`, `Major`, `GoblinBreach`, `VoidEviction` (0.8.3). The overloads with a `boolean isMajor` are the older ones. `hideEventTitleFromPlayer(PlayerRef, fadeOut)` takes it away at any time: a packet, so it also works for a player whose entity is gone.
- **Clips out of an item set** (`Set:Clip`) play on the Action and Emote slots only: `AnimationUtils` checks every other slot against the model's own sets, so a stance (a held idle of another weapon) has to live on Action and has to be played again after every hurt.
- **Idles that are the same file under another weapon's name**: Spear and Mace stand as the Battleaxe does, Wand and Axe as the Sword. Four people with those in hand look like two (`stage/Idles.look`).
- **The hours of the light** (`WorldTimeResource`, a day of 24): sunrise 4.8, sunset 19.2; a scene's dusk has to be chosen from where the clock stands (`stage/Moments.hour`), or the sky runs backwards through a noon.
- `Fragment_Rpg_Land.json` has `DisablePlayerIncomingDamage` true: in our lands the player's own body cannot die by a hit; `/kill` and the void can, so a fight still listens for `DeathComponent`.
- A packet to the player (time's speed, camera, title, sky) needs no entity: what a player's machine holds can be given back after he left the world, as long as his `PlayerRef` is there.
