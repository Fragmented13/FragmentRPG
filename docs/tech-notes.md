# Engine notes

Facts read from the game itself, each with where and when it was read. Facts taken from the other repositories' notes
are listed under "Sources" in `docs/design/motion-vfx-gui.md` and are not repeated here.

## From the installed game's Assets.zip (read 2026-11-29)

The install is `AppData\Roaming\Hytale\install\release\package\game\latest` on Angel's PC. Its files are dated Nov 11,
and the fishing notes give that install as 0.7.7. The zip has 68,844 entries. It was read in place with Python's
`zipfile`. Nothing was copied out.

### Where things are

- Models: `Server/Models/<group>/<Model>.json`, 504 files. Keys on Wolf_Black: Model, Texture, EyeHeight, HitBox,
  MinScale, MaxScale, AnimationSets, Icon.
- One animation set holds one or more clips, which are variants:
  `"Hurt": {"Animations": [{"Animation": "NPC/Beast/Wolf/Animations/Damage/Hurt.blockyanim", "BlendingDuration": 0.1,
  "Looping": false, "SoundEventId": "SFX_Wolf_Hurt"}, ...]}`.
- Item-animation sets: `Server/Item/Animations/`, 160 files. The players' sets sit at the top level, one per weapon
  kind. The creatures' sets sit under `NPC/<family>/`. Top keys: Animations, Camera, WiggleWeights, PullbackConfig.
  One entry: `"Bite": {"Speed": 1, "Looping": false, "ThirdPerson": "NPC/Beast/Wolf/Animations/Attacks/Bite.blockyanim"}`.
- Roles: `Server/NPC/Roles/`, 1,148 files. A role is a Variant of a template:
  - Wolf_Black: Template_Predator, MaxHealth 70.
  - Bear_Grizzly: Template_Predator, MaxHealth 100, Attack `Root_NPC_Bear_Grizzly_Attack`.
  - Trork_Warrior: Template_Trork_Melee, Weapons `Weapon_Battleaxe_Stone_Trork`, MaxHealth 61, melee BaseDamage
    Physical 23.
  - Skeleton_Archer: Template_Intelligent.
- Present and not read yet: `Server/Camera` (120 files), `Server/EncounterManager` (67), `Server/Abilities` (19),
  `Server/Particles` (3,356), `Server/Entity` (430).

### The 16 creatures' models

`Beast/Bear_Grizzly`, `Beast/Wolf_Black`, `Intelligent/Trork/Trork_` Brawler, Chieftain, Doctor_Witch, Guard, Hunter,
Mauler and Warrior, and `Undead/` Ghoul, Skeleton_Archer, Skeleton_Fighter, Zombie, Zombie_Aberrant,
Zombie_Aberrant_Big and Zombie_Aberrant_Small.

All 16 have these sets: Alerted, Death, Fall, Hurt, Idle, Jump, JumpRun, JumpWalk, Laydown, Run, Sleep, Wake, Walk,
WalkBackward, and the Fluid, Fly and Swim sets. No model has a set named Attack. (The lane engine's default clip for
an enemy move is "Attack", and it skips a model that lacks it without a word.)

Sets beyond moving about:

| Model | Sets |
|---|---|
| Bear_Grizzly | Alerted Death Eat Hurt Idle Roar Search Spawn |
| Wolf_Black | Alerted Death Greet Howl Hurt Idle SniffAir Spawn Threaten Track |
| The seven Trorks, all alike | Acknowledge Alerted BrawlCheer BrawlTaunt BrawlVictory Cheer DanceTribal DashBackward DashForward DashLeft DashRight Death Eat Enraged Greet Growl Hurt HurtBurn Idle IdlePassive IdleYawn Kneel KneelFeed KneelStaff Knockedout KnockedoutLaydown KnockedoutWake Pet Rally Roar ScratchBack ScratchButt Search Taunt Yawn |
| Ghoul | Alerted Death Despawn Hurt Idle IdlePassive Spawn |
| Skeleton_Archer, Skeleton_Fighter, Zombie, Zombie_Aberrant_Small | Alerted DashBackward DashForward DashLeft DashRight Death Despawn Hurt HurtBurn Idle IdlePassive Search Spawn |
| Zombie_Aberrant, Zombie_Aberrant_Big | Alerted Death Despawn Hurt Idle Spawn |

### Creatures' attack clips

Only each set's own entries were read. A set with none probably inherits them: no Parent key was looked for yet.

| Set under `Server/Item/Animations/NPC/` | Clips |
|---|---|
| Beast/Bear_Grizzly/Bear_Grizzly_Default | Stomp SwipeLeft SwipeRight |
| Beast/Wolf_Black/Wolf_Black_Default | Bite |
| Undead/Zombie/Zombie_Default | Bite SwingDouble SwingLeft SwingRight |
| Intelligent/Trork/Trork_Axe | SwingDown SwingDownLeft SwingDownRight |
| Intelligent/Trork/Trork_Battleaxe, Trork_Sword | SwingDown SwingLeft SwingRight, and the moving sets |
| Intelligent/Trork/Trork_Sword_Dual | The moving sets only |
| Intelligent/Trork/Trork_Club, Trork_Mace, Trork_Spear | None of their own |
| Undead/Skeleton/Skeleton_ Axe, Battleaxe, Bow, Club, Crossbow, Daggers, Item, Rifle, Shield, Spear, Spellbook, Staff, Sword, Wand | None of their own |
| Undead/Skeleton_Elite/Skeleton_Elite_Shield | Guard GuardBash GuardBroken GuardEnd GuardHurt GuardPrepare Idle |
| Undead/Skeleton_Elite/Skeleton_Elite_Sword | DownstrikeCharged DownstrikeCharging DownstrikeLeap DownstrikeStuck DownstrikeStuckEnd SwingLeft SwingRight |
| Undead/Skeleton_Elite/Skeleton_Elite_Sword_Dual | Equip EquipKneel FlowingSlashes SwingDown SwingLeft SwingRight |

No set was found under the names Ghoul or Aberrant.

### Players' sets, for heroes (action clips only)

| Set | Clips |
|---|---|
| Staff | CastSummon CastSummonCharged CastSummonCharging SwingLeft SwingRight |
| Wand | CastLeft CastLeftCharged CastLeftCharging |
| Spellbook | CastHurlCharged CastHurlCharging CastPushCharged CastPushCharging |
| Shield | Guard GuardBash GuardHurt SwingLeft |
| Sword | CastEnchant CastEnrage CastLeft CastLeftCharged CastLeftCharging Guard GuardBash Stab StabDashCharged StabDashCharging SwingDown SwingDownStrong SwingLeft SwingLeftCharged SwingLeftCharging SwingRight, and charged pairs for SpinLeftStab, SpinRight, SpinRightStabDash and SwingLeftSpinJump |
| Default, the empty hand | Guard SwingLeft SwingRight SwingUpLeft |
| Block | Build HeavyThrow SwingDown SwingLeft SwingRight |

## The rules in Java (2026-11-29)

No Hytale in this part. `dev.fragment.rpg.rules` is the model `rules/rules_v0.py` (v0.3) in plain Java.

### What the world side calls

```java
Rules k = Rules.defaults();                 // rpg/rules.json; a pack's own file changes single numbers: k.read(reader)
RulesData data = RulesData.defaults();      // or RulesData.source().skills(r).creatures(r).build() with packs laid over
Fight f = new Fight(k, party, foes, new Rng(seed), supplies, listener);
for (Unit u = f.advance(); u != null; u = f.advance()) {    // null: the fight is over, f.result says how
    // u must act. f.sip() is its quick potion. f.problem(order) is null if the order is allowed
    f.act(Order.skill(skill, target));      // or Order.guard()
}
```

- `advance()` plays the enemies' turns, upkeep and Stagger on its own and returns at each party member's action. The
  listener (`FightLog`) is called during it, at the moment of each event. A stage that plays things later copies what
  it needs during the call (health left, the shown move).
- `Unit.hero(k, data.hero("Mage"), level)`, `Unit.ally(...)`, `Unit.enemy(k, def, level, k.NORMAL, act, heroes)`.
  An enemy's shown moves are `unit.intents`, the next one first.
- `Stats.expect`, `hitChance`, `baseDamage`, `kwChance` are plain functions for the number a skill's card shows.
- `Run` strings the fights together: `next(listener)` gives the stage's fight (after a level-up if one is due),
  `done(fight, player)` does the camp or the event, the checkpoint, or the way back after a loss.
- One fight belongs to one thread. `Rules` has public fields that anyone can change: copy it (`copy()`) before
  changing a number for one run, as a difficulty tier does.

### What keeps the port equal to the model

| Trap | Python | Java | What the port does |
|---|---|---|---|
| Adding a list of numbers | `sum()` carries the rounding error (3.12 and later) | a loop adds plainly | `Stats.sum`, Neumaier's sum, checked against Python on 200,000 random lists |
| Printing a half | to the even digit: 2.25 prints 2.2 | up: 2.3 | `Fmt.f` rounds the exact value half-even (test helper) |
| `int(x + 0.5)` | cuts toward 0 | `(int)` does too | `Stats.round` is floor(x + 0.5); the same for every value the rules round, which are never negative |
| `max()` and `min()` with a key | the first of equals | n/a | loops that only replace on strictly better, in the model's order |
| Sorting the round | stable, key (speed, side, slot) | stable | the same key; the slot makes every key different |
| Order of the draws | hit, spread, crit, keyword; a slip's two draws first | n/a | the same calls in the same order; `a * (b + c * draw)` evaluates left to right in both |
| A product's order | left to right | left to right | every product written in the model's order, since (a * b) * c is not a * (b * c) in the last digit |

The model's module-level numbers that are not in K were given names in `rules.json` (ACTS, ACT_STAGES, MINI_AT,
BOSS_AT, ACT_LEVELS, LEVEL_EVERY, NORMAL_COUNT, ESCORTS, REVIVE_HP, HURT_BELOW, EVENT_AFTER). The switches only the
older presets read (RHYTHM, SMART, FOCUS, POTION_QUICK and their numbers) are left out, as P1 says.

## The stage player (2026-11-29)

No Hytale in this part either. `dev.fragment.rpg.stage` turns what a fight reports into what the stage plays: for
every action a list of timed cues. It decides nothing about the fight, and a test checks that attaching it changes
no outcome.

### How the world side will use it

```java
StagePlayer stage = new StagePlayer(k, Actions.defaults(), options);    // options: speed 1, 1.5 or 2; reduced motion
Fight f = new Fight(k, party, foes, rng, supplies, stage);              // the stage player is the fight's listener
stage.watch(f.party, f.foes);
Unit u = f.advance();
Segment seg = stage.take();     // play seg.cues from 0 to seg.length ms; then open u's input, or end if u is null
```

- A `Segment` is everything between two moments at which the fight waits for a player: the enemy turns in between,
  each unit's turn opening, Burn ticks, and at its end the ring and the skill bar of the member who must choose.
- A `Cue` has a time in milliseconds, a kind, a role (`what`), up to two units, a length, a value or a from-to pair, a
  label, and the asset `actions.json` names for it, if any. It names roles, never files. `Cue`'s own comment lists
  every role.
- A `Beat` names a stretch of a segment (an action, a turn's opening, a Burn tick). The next turn opens 0.5 s before
  an action ends, inside its settle, which is how the Motion tab's hand-off has "your ring appears" in it.
- The stage player keeps its own picture of what is on screen, so a bar always moves from the number last shown. A test
  holds that picture to the rules' state at every point where a player is asked to choose.
- One fight plays once for everyone in it. Speed is one setting for the fight. Reduced motion can differ by player:
  `Cue.motion()` is true for the two cues such a player does not get (the tint and the jolt).

| Kind | It says | The route the Motion tab names |
|---|---|---|
| CAMERA | overview, push, pull, follow, return, jolt | The forge's server camera: a spot and glide speeds; a jolt is two updates a tick apart |
| CLIP | windup, attack, cast, release, hurt, hurt-burn, guard, drink, dazed, down, up | A clip on the Action slot, by name (the lane engine); for heroes an item-animation set |
| MOVE | dash, home, knockback, sidestep | The plugin moves the held unit tick by tick (check 3) |
| EFFECT | gather, travel, land, shield, stay-unit, stay-ground | Our own particle systems; ground ones with soft particles off |
| TINT | the element | An entity effect with a tint (check 5) |
| SOUND | the beat it belongs to, and a pitch step on a run of hits | A sound event, pitched each time |
| NUMBER | damage, crit, burn, heal, miss, steady | Hytale's damage number in the element's colour |
| HOLD | hit | Drawn into the clips; the plugin waits the same time |
| MARK | ring, target, clear | Ground particles or a flat prop |
| PLATE | show, hide, hp, drain, shield, intent, intent-fire, keyword-on, keyword-again, keyword-off | Not settled: check 4 |
| PANEL | skillbar-up, skillbar-away, skill-name, title, strip, corner, mana, signature, potions, result | HUD boxes moved in five steps 45 ms apart |

### What is the Motion tab's, and what is a proposal

`src/main/resources/rpg/actions.json` holds the timings. From the tab, to the millisecond: an enemy's single-target
move (the tab's Charge, template `charge`), Lava Wave (`wave`), and every length the tab gives (Strike 1.4 s, the
mage's kit, the Signature's 5.5 s and then 3 s). `StagePlayerTest` types those two beat tables out as cue lists.

Proposals of mine, inside the tab's lengths, for Angel to see in the game before they count:
- the beats inside a Strike (0.30 wind-up, 0.12 travel, 0.08 hold, 0.30 recoil, 0.60 settle);
- the templates for the other shapes: `bolt`, `melee`, `cleave`, `sweep`, `ward`, `self`, `rite`, and the Signatures;
- an attack lingers only if a keyword landed, so a Fireball that does not Burn is 0.26 s shorter;
- the first and the last hit that land hold, and a hold ends before the next hit lands;
- fast mode never cuts a wind-up under 0.3 s (the tab says both "halves the wind-up" and "at least 0.3 s");
- hits past the third of a wave land with the back row (0.34 s after the first).

### Tools

- `mvn -q test-compile exec:java -Dexec.args="cues 1"` prints the model's boss fight (seed 1) as the stage will play
  it: every segment, its beats, each cue at its time.
- `... -Dexec.args="pace 1000"` plays whole runs with the stage player listening and adds up the time on screen. With
  rules v0.3 and these timings (1,000 runs each): a party action plays in 2.0 s (1.8 s with allies), an enemy's in
  2.5 s; a normal fight plays in about a minute, a boss in a little over two; a full run is 32 to 36 minutes of fights
  on screen. The model's 135 to 143 minutes also count 31.5 minutes of camps and events and about 70 of choosing,
  which is 7.6 to 7.8 s for each party action.

## The world side, as built for P2 (2026-11-29)

Every Hytale name below was read with `javap -public` on `com.hypixel.hytale:Server:0.7.7` from maven.hytale.com, whose
jar is byte for byte the installed game's `Server/HytaleServer.jar` (sha256 `6f87420b...932d4d`), or copied from a
class of the lane engine, the forge or the fishing plugin that already runs on 0.7.7. `dev.fragment.rpg.world` compiled
against it on the first try.

| What | 0.7.7's name |
|---|---|
| Spawn an NPC | `NPCPlugin.get().spawnNPC(store, role, null, Vector3dc, Rotation3fc)` returns `Pair<Ref, INonPlayerCharacter>` |
| Hold it | `Frozen.get()`, `ProjectilePassthrough.INSTANCE`, `EntityStore.REGISTRY.getNonSerializedComponentType()` with `NonSerialized.get()`. Not `Intangible`: the cursor never lands on an intangible entity (the lane engine's note), and units are clicked |
| Its health | `EntityStatMap.putModifier(DefaultEntityStatTypes.getHealth(), key, new StaticModifier(ModifierTarget.MAX, CalculationType.ADDITIVE, d))`, `maximizeStatValue` |
| Move and face it | `TransformComponent.setPosition(Vector3dc)`, `setRotation(Rotation3f)`, `HeadRotation.setRotation`; `Rotation3f(pitch, yaw, roll)`, `yaw()`; forward is (-sin yaw, -cos yaw) for NPCs as for players |
| A clip | `AnimationUtils.playAnimation(ref, AnimationSlot.Action, name, acc)` for a model's set; `playAnimation(ref, slot, ItemPlayerAnimations, clip, acc)` for an item-animation set (the asset from `ItemPlayerAnimations.getAssetMap()`); `stopAnimation(ref, slot, acc)` |
| A model's sets | `ModelComponent.getModel().getAnimationSetMap()` |
| A tint | `EffectControllerComponent.addEffect(ref, EntityEffect, seconds, OverlapBehavior.OVERWRITE, acc)`; our effects are `Server/Entity/Effects/FragmentRPG/FragmentRPG_Tint_<Element>.json`, written like vanilla's `Damage/Red_Flash.json` (EntityTopTint, EntityBottomTint, RemovalBehavior Duration) |
| A damage number | `DamageSystems.executeDamage(ref, acc, new Damage(Damage.NULL_SOURCE, DamageCause, amount))`; causes from `DamageCause.getAssetMap()`: vanilla has Physical, Fire, Ice, Earth, Wind, Lightning, Poison, Elemental, Bludgeoning, Slashing and more (`Server/Entity/Damage/`) |
| A death | `DeathComponent.tryAddComponent(store, ref, Damage)` |
| A shove | `KnockbackComponent`: `setVelocity`, `setVelocityType(ChangeVelocityType.Set)`, `setVelocityConfig(null)`, `setDuration(0)`, `setTimer(0)` (the fishing boss fight) |
| Particles | `ParticleUtil.spawnParticleEffect(id, pos, yaw, pitch, roll, scale, maxDuration, acc)` |
| Sounds | `SoundEvent.getAssetMap().getIndex(id)`, `SoundUtil.playSoundEvent2dToPlayer(PlayerRef, index, SoundCategory.SFX, volume, pitch)` |
| A nameplate | `store.ensureAndGetComponent(ref, Nameplate.getComponentType()).setText(...)` |
| The HUD | `CustomUIHud(PlayerRef, key)` with `build(UICommandBuilder)`, `update(false, cmd)`; `cmd.append(path)`, `set("#Id.Text", s)`, `set("#Id.Visible", b)`, `setObject("#Id.Anchor", Anchor)` with `Anchor.setLeft/Top/Bottom/Width/Height(Value.of(int))`; `HudManager.addCustomHud`, `removeCustomHud`, `getVisibleHudComponents`, `hideHudComponents`, `setVisibleHudComponents`; `HudComponent` has Hotbar, Health, Mana, Stamina, Reticle, Compass, StatusIcons, UtilitySlotSelector, AmmoIndicator, Oxygen and more |
| The hotbar | the component `InventoryComponent.Hotbar` (0.7.7 has no `Player.getInventory()`): `getInventory()` (an `ItemContainer`), `getActiveSlot()`, `setActiveSlot(byte, ref, acc)`; `SetActiveSlot(-1, slot)` tells the client |
| The camera | `SetServerCamera(ClientCameraView.Custom, true, ServerCameraSettings)`, as the forge's camera; `false, null` gives Hytale's back |
| Clicks | `PlayerMouseButtonEvent`: `getMouseButton()` (type, state), `getTargetEntityRef()`, `getScreenPoint()` (a `Vector2fc`), `getClientUseTime()`, `setCancelled` |
| Commands | `AbstractCommandCollection` with `addSubCommand`; `AbstractPlayerCommand(name, description)`, `requireNoPermission()`, `addUsageVariant(new AbstractPlayerCommand(description))` with `withRequiredArg(name, description, ArgTypes.STRING)` for positional words |
| Later, on the world's thread | `World.execute(Runnable)`, `World.scheduleAfter(Runnable, long, TimeUnit)` (gone in 0.8's pre-releases: `Compat`) |
| Ground | `WorldUtil.getPackedMaterialAndFluidAtPosition(chunkStore, x, y, z)`, `MathUtil.unpackLeft(...) == BlockMaterial.Solid.ordinal()` |

The game's own names the data files use were checked against the 0.7.7 `Assets.zip` list: all 32 particle systems,
43 sounds, 17 NPC roles, 7 item-animation sets and 6 damage causes are there, and every model clip named for the four
fight creatures is in their models' sets.

The HUD's markup keeps to what the fishing plugin learned from a refused join (ids of letters and digits only, ASCII
files): `UiMarkupTest` checks that, the brackets, and that every id the Java sets is in the markup. The server never
reads a .ui file, so only the client can say more.

### On the PC (this session's VM home)

The VM's home is new for each Claude session, so these are made again when needed: a JDK 25
(`~/jdk/jdk-25.0.5.1+2`, Temurin from api.adoptium.net), `~/game/HytaleServer.jar` (a copy) and `~/game/Assets.zip`
(a link to the install's), `~/val/ext` for the jar under test. A validation boot (`--bare ... --validate-assets
--shutdown-after-validate`) ends by the timeout (exit 124) with no FAIL; a full boot on a copy of `Saves/RPGTEST`
(`--auth-mode offline --bind localhost:5599 --boot-command stop`) logs `Fragment:RPG from path`, `Loaded pack:
Fragment:RPG`, the plugin's own start line, `Enabled plugin Fragment:RPG`, then `Shut down plugin Fragment:RPG` and
`Shutdown completed!` (exit 0). Each boot leaves `zipfstmp*.tmp` files in `~/game`.

Which mods a world loads (read from `PluginManager.canLoadOnBoot` and `HytaleServerConfig` in 0.7.7): a mod named in
the world's `config.json` under `"Mods": {"Fragment:RPG": {"Enabled": true}}` follows that entry; a mod not named is
on only if `getDefaultModsEnabled()` is true, which is the config's `DefaultModsEnabled` when set and otherwise
`!Constants.SINGLEPLAYER`. So a world the game itself opens loads only the mods ticked in its mod list (which writes
that entry), while a boot from the server jar, as above, is not singleplayer and turns every unnamed mod on: it cannot
show that a world will skip the mod. On Nov 29 RPGTEST named none at first; Angel ticked FragmentRPG in its settings.

## Not verified yet

- What the client does with any of it: nothing of the world side has run with a player in the game yet.
- Playing any clip above by name on a held creature or on a player. That is the in-game half of checks 1 and 6 in the
  Motion tab.
- Which set each of the 16 creatures plays its attacks from, for the ones with no set under their own name.
