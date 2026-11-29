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

## Not verified yet

- No API name has been checked with `javap` for this plugin. The names in the design docs come from the other
  repositories' notes.
- Playing any clip above by name on a held creature or on a player. That is the in-game half of checks 1 and 6 in the
  Motion tab.
- Which set each of the 16 creatures plays its attacks from, for the ones with no set under their own name.
