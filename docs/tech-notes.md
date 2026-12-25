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

No Hytale in this part. **This section is history**: it describes rules v0.3's Java package as it was until 0.1.34
(Dec 12), when it was deleted with its tests and its fixtures, and the d20 rules (the next section) took its name,
`dev.fragment.rpg.rules`. Its model, `rules/rules_v0.py`, stays: `rules_d20.py` is built on it. Then:
`dev.fragment.rpg.rules` was the model `rules/rules_v0.py` (v0.3) in plain Java.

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

## The d20 rules in Java (2026-12-11; the ladder and the Onrush declared first, 2026-12-12)

No Hytale in this part. `dev.fragment.rpg.rules` is the model `rules/rules_d20.py` in plain Java: the game's rules
since Angel took them on Dec 11 ("Go ahead"). It was written as its own package, `dev.fragment.rpg.d20`, beside
rules v0.3's `dev.fragment.rpg.rules`, with its own copies of `Rng`, `Json` and the sums, so that the old one could
be deleted whole; the stage and the world moved onto it in 0.1.32, and in 0.1.34 the old package, its tests and
v0.3's fixtures (`rules/traces/trace_*.txt`, `run_lines.txt`, the tables in `rules/results`) went and this one took
the name: the package, the test package (`dev.fragment.rpg.rules`, its `sim` with the old `Fmt` and `Fixtures`
moved in) and the data (`rpg/d20/*.json` to `rpg/*.json`, byte for byte: `export_d20.py` writes there). The
fixtures keep their folders, `rules/results/d20` and `rules/traces/d20`; a mention of "the d20 rules" or
`dev.fragment.rpg.d20` in a note older than Dec 12 is this package.

**What each class is for**

| Class | What it holds |
|---|---|
| `Rules` | Every number, read from `rpg/rules.json` (`rpg/d20/rules.json` until 0.1.34) by reflection as before: the model's `D`, what it still reads of `rules_v0`'s `K`, and the numbers the models keep in their code. An enemy kind has hp, dmg and enrage (no Resolve). It also keeps the odds' cache, emptied by `set` and `read`; a number assigned to a field directly needs a `copy()` first if it changes the die (`GRAZE`, `STAND`) |
| `Skill`, `UnitDef`, `RulesData` | The data files. New fields: a skill's `reach` (arrow), `element` (fire, light), `blunt`, `area` (front, rank, back), `leap`, and the kind `hold` (Daybreak); a unit's `armour`, `ward`, `rank`, `speed`, a hero's `power` and `reaction`, a creature's `trick` and `undead`; a move's `when` may be `late` (from stage `VOLLEY_FROM`) or `pounce` (while the creature has its trick, with the weight `POUNCE`) |
| `Unit` | A fighter. Kept from fight to fight: health, Signature charge, flips, class power uses, sidesteps. `enemy()` gives the creature its trick; `split()` is what a splitting elite leaves |
| `Dice` | The die and the ranks as plain functions: `front`, `back`, `cands`, `areas`; `rolled` (what a roll needs and how many dice: every reason each way is counted and one of each cancels), `chances` (the odds, counted face by face; since Dec 12 with the face a crit starts on, and the share of natural 20s), `damage`, `expect`, `sidesteps`, `staysDown`, `kwLands`; and Angel's ladder (way B, Dec 12): `critFrom` (the face a hero's crit starts on: one lower for every 3 Luck, 17 at the lowest; an enemy's is 20), `critMult` (a natural 20 does a quarter more), `critMean` (a crit's mean size in the odds). The interface can call these to show a move's odds before it is ordered |
| `Roll` | One roll of a move: the dice, the small dice, a reading for each target. `alt(i)` and `read(dice)` show what turning a die over would do |
| `Fight` | One fight in steps (below). `Fight.Result` carries the tallies the simulator's `met` prints |
| `Intent`, `Order`, `Player`, `Supplies` | A shown move and how enemies choose; an order (guard, skill, power); whoever decides for the party; potions and food |
| `FightLog`, `TextLog` | What happened, in order; and the same as the model's own log lines |
| `Run`, `Stage` | A run: doors, the encounter, the Dungeon's dice, what a room leaves, the rest, the checkpoint. `Run.Tally` is the simulator's |

**A fight asks three things.** `advance()` runs until the party must decide, and `asks()` says what:

1. `ORDER`: the waiting member's action. Before it, at most one quick action (`sip()` or `power()`: Grit, Draw
   Deep; `quickLeft()`, `canPower()`), then `act(order)`; `problem(order)` says why an order may not be given (out
   of reach behind the front rank, numb, no mana, no use left). An attack on a rank of one's choice (Explosion) is
   ordered by pointing at any enemy of the rank.
2. `FLIP`: a hero with a flip left has rolled. `roll()` is the roll; `flip(i)` turns die `i` over, `flip(-1)`
   leaves the dice. This can come **in an enemy's turn**: the Warrior's Payback is a Strike of his own, and its
   roll waits for his flip like any other (`waiting()` is him). A roll by someone with no flip left is carried out
   at once.
3. `ONRUSH` (since Dec 12): the Warrior's turn has come and he has a use of Onrush left. It is asked **before**
   his quick action and his first action (Angel, Dec 11: "onrush they decide before"): `onrush(true)` spends the
   use and gives his turn a second action, which has no quick action of its own; `onrush(false)` gives it one.
   If the first action wins the fight (or he falls in it), the second is lost and the use stays spent. Until Dec
   12 the rules asked after the first action (`AGAIN`, `again(boolean)`); the model keeps that as
   `ONRUSH_BEFORE=0` and Java does not. The model's player judges it by the first action it would take.

Everything else fires by itself and is only told to the log: a sidestep, Step In, Vigil, Afterglow, a Zombie
standing back up, a Ghoul's numbing, a vengeful or a splitting elite. A splitting elite **adds units to
`fight.foes` in the middle of a fight** (their slots come after everyone's; they act from the next round): the
stage will have to seat them.

**What keeps it equal to the model** (all of it found right the first time, which the fixtures then showed):
- The draws, in the model's order: the order roll of every unit as the fight is made (the fallen too); a round's
  shown moves; a move's d20, a second d20 if any target makes it two dice, the actor's Chill d4, each target's
  Buffet d4; a new shown move after an enemy acts, **even when the enemy has just died** to a Payback. In a run:
  two door draws, the encounter, an elite's affix (its kind, then the enemy), a trap's d20, the Dungeon's draws,
  the fight, and after a normal win one draw for food that today's `FOOD_DROP` of 0 never wins.
- One roll, read by each target with the terms it had when the dice were drawn (`Roll.terms`): Step In is marked
  used after the roll is read, as the model does.
- Sums through `Stats.sum` wherever the model uses Python's `sum()`, and every product in the model's order.
- `int(x + 0.5)` is `Stats.round`; `%d` of a float (Draw Deep's mana in the log) is a cast.

**What is not here**: the model's switches for drafts that were measured and left out (`STAGGER_SOFT=0`,
`SPEED_FIXED=0`, `ONE_ROLL=0`, `AIM_BACK=0`, `CHIEF_WILD`, `AURA`, `RAISE`, `LEVEL_AT`, `ON_RAISES`, and the
numbers only they read). `rules/tools/export_d20.py` fails if one of them no longer has the value Java stands
for. A rule behind such a switch is ported when it is taken (the witch's chant with act 2's tools). Keys that are
numbers work as in the model (`AGI_PER_SIDE=0`, `STEP_IN=2`, `BOSS.dmg=2.5` ...).

**The simulator and the simulated player** (`src/test/.../rules/sim`, `d20/sim` until 0.1.34): `Sim` has the model's commands and prints
the model's output (`fights`, `runs`, `met`, `tiers`, `tune`, `trace`), and two more: `lines` (one line a run) and
`runlog` (whole runs fight by fight; `rules/tools/run_log_d20.py` is its twin). `mvn -q test-compile exec:java
-Dexec.args="runs 1000"` plays the game's rules (rules v0.3's simulator, `v03`, went in 0.1.34; `cues` and `pace`
print what the stage makes of them). 6,000 runs take about 8 s (the model: over 3 minutes), and
the six tables 37 s (the model: 14 minutes). `SimPlayer` is the model's player: `choose_action`, the flips,
Onrush, the quick actions, doors, rests, drinking. Game code never calls it.

**The bar's four skills** (Angel, Dec 12: "if learning new spell you can get rid of one for that one"; the model's
`CARRY`, `LETS_GO`, `carried`; `SET=slice3` is the rules before it). A hero carries `Rules.CARRY` (4) skills beside
its Strike: `Unit.kit` is no longer final, and a hero is built with `UnitDef.carriedAt(level, CARRY)`, its class's
skills learned a level at a time with each one past the bar in the place of what `UnitDef.letGo` lets go (the first
of `classes.json` `letsGo` it carries, else the new one; `UnitDef.carry` does the swap: the new skill takes the key
of the one let go, so the other keys keep theirs). That is what a hero met outside a run carries (a `/rpg fight`, the
simulator's `fights`) and the simulated player's pick (`Player.leave`'s default). In a run, `grow` keeps each hero's
own bar: what it carried, less what an upgrade replaced (the Mage's Explosion over her Fireball), and what it learns
(`UnitDef.learned(from, to)`) onto the bar while there is room, else a `Run.Learn` (the hero, the skill) on a queue.
While `learning()` names one, `enter` and `walk` refuse; `leave(skill)` answers it with one of `Learn.options()` (the
four it carries, then the new one). A level comes as the doors are drawn (`begin`) or at a camp, so the question
comes there. The checkpoint saves each member's bar, and a loss gives back the bar it had there: a pick made since
is asked again. `Run.play` asks the player (`settle`) after `doors()` and after a rest. With today's kits it comes
once a run for each hero: the Tank, the Warrior and the Healer at level 9, the Mage at 11. **The simulator's
`letsgo [n]`** plays `rules/tools/lets_go_d20.py`'s rows (every skill, always the new one, the classes' picks, and
each other pick of each class) on the same draws: on 1,000 runs a row it printed that tool's 26 numbers to the digit
on Dec 12, and 20,000 runs a row take about 7 minutes (results/d20/README.md has the numbers).

**The tests** (99 since Dec 12, in `src/test/.../d20`): `TraceTest` (50 fight logs line for line, `rules/traces/d20`),
`TablesTest` (six tables character for character, `rules/results/d20`; 1,200 runs one by one; one whole run of
each party line for line, 4,161 lines since Dec 12; the clear rates within 3 points of the d20 tab), `RulesTest` (26 rules
worked by hand on loaded dice, the Onrush declared first and the ladder's crit faces among them: `Loaded` makes the next d20s and d4s show named faces; an enemy's move is set with
`shows`), `RunTest` (doors, food, the three rests, the feast, the checkpoint), `DataTest` (the numbers of the tab,
every class's and creature's numbers, and that the package imports neither the game nor another package of the
plugin). Beyond the fixtures, 25 runs of each party were compared line for line once (126,696 lines, every affix
and every move among them).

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
| The hotbar | the component `InventoryComponent.Hotbar`: `getInventory()` (an `ItemContainer`), `getActiveSlot()`, `setActiveSlot(byte, ref, acc)`; `SetActiveSlot(-1, slot)` tells the client. Also `Player` inherits `LivingEntity.getInventory()` (an `Inventory`, `getActiveHotbarSlot()`), which the lane engine reads; an earlier note here said 0.7.7 had no `Player.getInventory()`, wrongly (`javap` lists only a class's own methods). A number key reaches the server as `ChangeActiveSlotInteraction`, which sets the Hotbar component; `SetActiveSlot` from the client for the hotbar disconnects ("hotbarChangeWithoutInteraction") |
| The camera | `SetServerCamera(ClientCameraView.Custom, true, ServerCameraSettings)`, as the forge's camera; `false, null` gives Hytale's back |
| Clicks | `PlayerMouseButtonEvent`: `getMouseButton()` (type, state), `getTargetEntityRef()`, `getScreenPoint()` (a `Vector2fc`), `getClientUseTime()`, `setCancelled` |
| Commands | `AbstractCommandCollection` with `addSubCommand`; `AbstractPlayerCommand(name, description)`, `requireNoPermission()`, `addUsageVariant(new AbstractPlayerCommand(description))` with `withRequiredArg(name, description, ArgTypes.STRING)` for positional words |
| Later, on the world's thread | `World.execute(Runnable)`, `World.scheduleAfter(Runnable, long, TimeUnit)` (gone in 0.8's pre-releases: `Compat`) |
| A held unit's legs (0.1.1) | `MovementStatesComponent.getComponentType()`, `getMovementStates()`, `setMovementStates(MovementStates)`; `MovementStates` has public booleans (`idle`, `horizontalIdle`, `onGround`, `walking`, `running`, `falling` and more). See "What the first play session showed" |
| Clips the player sees on himself (0.1.1) | `AnimationUtils.playAnimation(ref, slot, itemAnimationsId or null, animationId, true, acc)` and `stopAnimation(ref, slot, true, acc)`: every shorter form passes false for its "send to self", which leaves the entity's own client out |
| Damage numbers (0.1.1) | `new Damage(new Damage.EntitySource(playerRef), cause, amount)`: `DamageSystems.EntityUIEvents` queues a `CombatTextUpdate` only for the source's viewer, and only when the source is an entity that is a player; its colour is `DamageCause.resolveDamageTextColor()` |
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

### What the first play session showed (2026-11-29, 0.1.0)

Angel ran every check and one fight (won in 5 rounds, 91 s) in RPGTEST; the log is
`Saves/RPGTEST/logs/2026-11-29_19-26-43_server.log`. What it showed, and what 0.1.1 does about it:

| Check | What happened | Why (read in the 0.7.7 jar) | 0.1.1 |
|---|---|---|---|
| Idle creatures | Held creatures ran on the spot, all the time | An NPC's movement state is worked out each tick by `npc.systems.MovementStatesSystem`, a `SteppableTickingSystem`, which skips Frozen NPCs (and all NPCs when `WorldConfig.isAllNPCFrozen()`) unless they have a `StepComponent`. A held unit keeps the state it had when frozen. `MotionControllerBase.updateMovementState` calls a unit idle only when its steering translation is zero, and fast (running) from the distance it moved since the last tick | `Battle.pose`: stand (idle, on the ground) when held, run while slid. `MovementStatesSystems.TickingSystem`, which sends a changed state to the viewers, does include Frozen units |
| 1, 6 | Clips: creatures' played; the hero's (Staff:CastSummon) did not show on Angel's own character | The short forms of `AnimationUtils.playAnimation` leave the player's own client out | The long forms, with true |
| 2 | Wolves floated in the air; no word yet on how each death looked | Check creatures stood at the player's height, not on the ground under them | `Arena.grounded` for check creatures |
| 3 | Moves read as jumps ("flashed forward 5 blocks"); the physics knock-back threw the wolf 71 to 148 blocks in a second (14 meant) and the return was a teleport by design | `TransformComponent.setPosition` and `teleportPosition` both only set the position: the client decides how to draw a move. A dash is 160 ms in the Motion tab (about 4.6 blocks in 5 ticks). `KnockbackComponent` with duration 0 and timer 0 on a let-go NPC keeps pushing | Check 3 shows one run at 5, 10 and 15 ticks side by side, running and turning as a fight does; no physics knock-back anywhere (the fight never used it). The fight's dash time is the Motion tab's to change |
| 4 | Nameplates followed the units; the projected HUD boxes sat well off them; a click on a unit flashed it red for an instant | The server knows neither the client's field of view nor its window size. The event is cancelled, so no damage is dealt; the flash is the client's own guess | Plates stay nameplates (as the fight already does) |
| 5 | Damage numbers did not show | Hytale shows a number only to the player who dealt the damage, and the build gave hits no source | Every hit's source is the player; tints tried at 4, 8 and 16 ticks |
| 7 | Not one slot change was logged though keys were pressed (Angel felt the slot's lag spikes now and then) | Not found: the interaction sets the same Hotbar component the check read | Check 7 logs the slot through `Player.getInventory()` (as the lane engine reads it) and through the component; the fight reads the former |
| 8 | Ticks 33 ms apart on average, 66 ms at worst; the plugin's own work 0.07 to 0.16 ms a tick | | |
| Steps | After /rpg stop, check 5's later hits struck a wolf that was gone: eight "Failed to run task" errors | Its steps were on the world's scheduler, which outlives the check | Every check step runs from the check's own clock (`Run.after`) |

The startup's "Reallocate" SEVERE lines are the game's own: they appear in sessions without the plugin.

### The second play session (2026-11-29, 0.1.1)

Angel answered in the game's chat, which the server log keeps (`[Hytale] Aos: ...`). Held units stood idle and ran
only while slid (both screenshots); clips played; the hero's seven clips all played on his own character; the numbers
showed, a colour for each damage cause; the server saw all 9 keys pressed through both `Player.getInventory()` and the
Hotbar component (so check 7 in the first session saw no presses at all, not a wrong source). His picks: a dash of 15
ticks for 4 blocks (then 10), a tint of 8 ticks; for deaths he leaned to letting the unit go a tick before it dies.

What 0.1.2 does with it, from the 0.7.7 jar and the game's files:

| What | Read from | 0.1.2 |
|---|---|---|
| A real death dropped loot | `NPCDamageSystems.DropDeathItems` drops an NPC's items only when `DeathComponent.getItemsLossMode()` is `DeathConfig.ItemsLossMode.ALL`, which the component's constructor sets; `DeathComponent.tryAddComponent(Store, ...)` adds it at once (`Store.addComponent`), and only `DeathSystems.PlayerDropItemsConfig` (players) sets the mode later | An enemy dies for real: let go, killed a tick later, its mode set to `NONE` (`Battle.die`, `Battle.kill`); its plate is cleared; the fight takes the body away after 4 s if the game has not |
| Our Death clip stood up again | A clip on the Action slot ends and gives the unit back its standing pose | An ally (Bear, Wolf, Owl: the allies in `classes.json`) plays Death, then lies in Sleep until it is revived (Revival, the Healer's Signature, is the only revive) |
| How long Death lasts, whether Sleep loops | The models in `Assets.zip` (read in place): Death is 40 frames for the wolf, 120 for the bear, 30 for the owl, at 60 fps; Sleep's Looping is unset, as Idle's is (looping); the lane engine keeps its frozen plants lying down with Sleep on the Action slot | `clips.json`: `lie` and `downMs` for the three allies |
| A dash of 0.16 s read as a jump | Check 3 | `actions.json` `dash` 500: the least time any run takes (`Actions.plan` raises a dash's travel to it, a fighter's Strike included); the enemy templates' settle 660 keeps a move at 2.5 s (proposed in the tab) |
| Tints | Check 5 | `actions.json` `tint` 267: every hit's and Burn's tint |

### The third session: two fights seen first-hand (2026-11-29, 0.1.2)

Claude played two fights in Angel's game by computer use (seeds 2365234116, won in 7 rounds; 2420966252, lost in 4)
and recorded them with the Game Bar (Win+Alt+R; `Videos\Captures\Hytale 2026-11-29 21-26-54.mp4`, 1920x1080, 495 s,
with sound). What they showed is the P3 tab (`docs/design/p3-plan.md`): the gap by area, the numbers, nine faults.

How it was looked at, for every later step's bar (`tools/study/fight_video.py`, run in the PC's VM where the clip is):

- `timeline`: the banner's words read with tesseract five times a second give each move's start and length to 0.2 s.
- `sheet`: contact sheets, 9 frames at 10 or 15 a second around a hit, cropped to the units; 24-frame strips of a
  whole move. Looked at here, never kept: they show Hytale's own art.
- `sound`: the level in 0.1 s steps around a move. A cast's release stands about 14 dB over the move's own level; a
  melee move holds one level (-33 to -38 dB) from start to end, with nothing at the hit; between moves -60 dB or less.

Two things about driving the game by computer use: with the game in exclusive full screen the captures are stale
while the keys still reach the game (Angel switched to a 1920x1080 window); and a number key, then one click on the
unit, is a whole order, so a fight can be played from zoomed captures of the window.

What the frames say about our own code, beyond the plan's list:

- The Skeleton Archer showed only its head and shoulders for two whole fights. Claude read that as a pose it was
  stuck in; Angel found the cause the same night: there was no block under its seat, so `Arena.grounded` stood it
  one block down, in a hole (the frames show such holes all over that field). Whether its clips play was therefore
  never seen. A Shot still shows no arrow: `look.json` has no travel effect for the plain element.
- The hero is the player's own character. At 0 health it stays upright; the bear, on the same cue, falls and lies in
  Sleep as 0.1.2 meant.
- A dash stops 1.3 blocks short of its target on the line from the runner's seat (`dashStop`), which from the
  overview camera puts the runner between the lens and the target.
- The travel effect is one system spawned at several points along the line at once: a row of flames that stand, not
  a thing that flies.
- `[RPG|P] the player's character is not moved: knockback` is logged once a fight: the hero takes no shove, by design.

### A third fight, on Angel's flat space (2026-11-29, 0.1.2)

Angel levelled a field (a chequer of grass and stone tiles) and Claude played a third fight on it (seed 3408501968,
five orders, ended with `/rpg stop` in round 3; clip `Videos\Captures\Hytale 2026-11-29 22-29-18.mp4`, 228 s).

- The Skeleton Archer stands on a floor: Angel's diagnosis, seen. Its Shot still shows no arrow in any frame looked at
  (ten a second through the move), only the ring under it and the mark over its target.
- The hero stood upright at 0 health for the rest of the fight (0/54 on its plate; still in the turn strip).
- At the game's lens (the client's own, 96) the five units fill a box 820 by 300 px of the 1920 by 1080 frame: about an
  eighth of the screen. The hero stands about 160 px tall, the archer 105, the trork 125 with its axe up; the wolf is
  85 px long.
- At rest the bear's head touches the hero's back, and the wolf stands in front of the trork (seats).
- The first number key after the chat closed did not take, twice (a Strike went out where Fireball was meant; a potion
  was not drunk). Not known whether that is the plugin or the way computer use sends keys: to try by hand.
- The client's `Settings.json` has `HideHud` (with `HideHotbar`, `HideCompass`, `HideNotifications`, `HideChat`,
  `HideHeldItem`): a clean plate for a proof could be had with it. Not tried: it is Angel's setting.
- A cast pushes the camera for about 0.5 s: the frame the Fireball lands in (0.67 s after the banner) is not the
  overview shot (the far trees sit 20 px off), so a hit's frame cannot be laid over an idle one.

For proofs on frames of the game (`design/render/real3.py`; the frames and what is drawn on them stay outside the
repository): a lens half as wide shows the middle half of the frame, so a crop brought up to 1920 by 1080 stands in for
a 58 degree lens; the game's nameplates are taken out stroke by stroke (a top-hat filter finds thin pale strokes; the
one that lies across another unit is put back from a frame in which its owner is dead); units are cut from the floor
with GrabCut, the wolf by the difference from that same frame, and a struck unit by the game's own orange tint.

### The game's own interface pictures (read in place 2026-11-29, 0.7.7 Assets.zip)

306 PNGs under `Common/UI`: 130 in `Custom/Common`, 72 in `Custom/Pages`, 25 in `ItemQualities`. Names and sizes are
facts and may be written down; the pictures are never copied. What a fight's interface could lean on, to try in P3.2
(our markup already takes the game's own styles, as the fishing kit's scrollbar does with `$C.@DefaultScrollbarStyle`;
whether a path to one of these pictures resolves from our pack is untried):

| What | Names (each `@2x.png` unless said), size in px |
|---|---|
| Panels | `ContainerPatch` and `ContainerFullPatch` 132x132, `RunicContainer` 440x440, `ContainerPanelPatch` and `ContainerPanelLightPatch` 24x24, `TooltipDefaultBackground` 107x107, `ContainerHeader` 1428x76, `ContainerDecorationTop`/`Bottom` 472x22 |
| Slots and tooltips by quality | `ItemQualities/Slots/Slot<Common, Uncommon, Rare, Epic, Legendary, Default, Junk, Tool, Developer>`, `ItemQualities/Tooltips/ItemTooltip<Quality>` and `...Arrow` |
| Buttons, tabs | `Buttons/Primary`, `Secondary`, `Tertiary`, `Destructive`, `Disabled` 440x88 (with `_Hovered`, `_Pressed`), `Primary_Square` 88x88, `Tab` 166x124 with `TabSelectedOverlay`, `HeaderTabBackground` 98x68 |
| Small parts | `InputBinding` 32x32 (a key cap), `ProgressBar` and `ProgressBarFill` 284x8, `ProgressBarEffect` 106x60, `RunicCheckChecked`/`Empty`/`Locked`/`Ready` 54x54, `RunicArrow` 48x48, `RunicGlow` 240x58, `IngredientSlot` 144x144 |
| Marks for kinds of creature | `Pages/Memories/categories/<Abyssal, Avian, Critter, Elemental, Feran, Fiend, ...>` and `...Complete`: pale silhouettes, the game's own precedent for a mark in place of a portrait |
| The HUD's hint panels | `Custom/Hud/ToolsLegends/HintContainerPanelPatch`, `LegendContainerPanelPatch` |

What they have in common, and what look D in the mock takes from them: navy fields, a thin double border, small round
corners, a stepped knot in a panel's corners, gold only for what is selected, pale blue-white marks, and an item slot
raked from one corner with its quality's colour.

### The game's own icons, and its densities (read in place 2026-11-29, 0.7.7 Assets.zip)

Angel, on the second pass of look A: too simple, and "like 8-16bit", when Hytale draws characters, faces, cosmetics,
tools and weapons at 64 px a unit and blocks at 32. The modding docs say the same
([hytalemodding.dev, art assets](https://hytalemodding.dev/en/docs/established-information/server/content-categories/art-assets):
blocks 32, player models and equipment 64). What the game's own files hold, by name and size (5,070 PNGs under
`Common/Icons`; never copied):

| Folder | What | Size |
|---|---|---|
| `Icons/Abilities` | Eight ability icons: `Rune_Fireball`, `Rune_ChargedShot`, `Rune_ChainHook`, `Rune_Enrage`, `Rune_GroundSlam`, `Rune_PoisonImbue`, `Rune_WindStrike`, `Debug_Rune_Tornado` | 128 by 128 |
| `Icons/ModelsGenerated` | A picture of each creature's model, three quarters on: 267, among them `Wolf_Black`, `Bear_Grizzly`, `Skeleton_Archer`, `Trork_Warrior`, `Zombie`, `Ghoul`, `Trork_Doctor_Witch`, `Trork_Chieftain`, `Owl_Brown`. `Zombie_Aberrant` is there; `Zombie_Aberrant_Big`, the Aberrant Brute's role, is not | 128 by 128 |
| `Icons/ItemsGenerated` | A picture of each item's model: 4,537 (potions, staffs, spellbooks, essences, swords, shields) | 64 by 64 |
| `UI/StatusEffects` | Flat marks: `Burn`, `Poison`, `HealthRegen`, `Health_Potion`, `Stamina`, and sized sets | 512 by 512 |

How the ability icons are made, which is the bar for ours: a dark field in the element's own hue with hard rays, one
bold subject in four or five flat tones from deep to white-hot with hard edges between the tones, a dark outline, a
glow. They are paintings, not pixel sprites. `design/render/paint3.py` paints ours in that language (13 so far, none a
copy of the game's). The creature pictures are the portraits the turn order needs, and the game's own Memories page
shows them from the server (next section).

### What the game's own markup does (read in place 2026-11-30, 0.7.7 Assets.zip and server jar)

The game ships 166 `.ui` files under `Common/UI/Custom` (131 pages, 30 HUD pieces, `Common.ui`): the same markup a
plugin writes. What they use, which is what a plugin can count on the client to parse:

| What | How the game writes it | Where |
|---|---|---|
| A picture from anywhere in the game's assets | `AssetImage #Icon { Anchor: (Width: 128, Height: 128); FallbackTexturePath: "UI/Custom/Pages/Memories/MissingIcon.png"; }`, and from Java `UICommandBuilder.set("#MemoryIcon.AssetPath", path)` (or `setNull`) | `Pages/Memories/Memory.ui`, `MemoriesPanel.ui`, `MemoriesCategory.ui`; `builtin.adventure.memories.page.MemoriesPage` |
| A creature's portrait | `NPCMemory.getIconPath()` returns `"Icons/ModelsGenerated/" + npcRole + ".png"` (the constant is in the class's bootstrap methods: `javap -p -v`) | `builtin.adventure.memories.memories.npc.NPCMemory` |
| A texture of the pack's own | `TexturePath` relative to the `.ui` file's own folder (`"../../Common/InputBinding.png"` from `Hud/ToolsLegends/`); 54 of the game's 186 `TexturePath` values climb with `../`, none names a picture under `Icons/` | everywhere |
| A sheet that plays itself | `Sprite { TexturePath: "Common/Spinner.png"; Frame: (Width: 32, Height: 32, PerRow: 8, Count: 72); FramesPerSecond: 30; }` | `Pages/UIGallery/Categories/ProgressContent.ui` |
| A bar | `ProgressBar { Background: "..."; BarTexturePath: "..."; EffectTexturePath: "..."; EffectWidth: 102; EffectHeight: 58; EffectOffset: 74; Value: 0.75; }` | `Common.ui`, `@ProgressBar` |
| A round bar | `CircularProgressBar { Anchor: (Width: 48, Height: 48); Value: 0.66; Background: #1a2030; Color: #4a7caa; MaskTexturePath: "Common/CircularProgressBarMask.png"; }` | `Common.ui` |
| A mask | `MaskTexturePath` on a `Label` (gradient text) and on the round bar; `ContentMaskTexturePath` in a tab's style. Not seen on a picture or a `Group` | `Common.ui`, `Pages/RespawnPage.ui` |
| Text | A label's style takes `FontName` (`"Default"`, `"Secondary"`), `FontSize`, `LetterSpacing`, `RenderBold`, `RenderUppercase`, `TextColor`, `OutlineColor`, `HorizontalAlignment`, `VerticalAlignment`, `Wrap`, `ShrinkTextToFit`; a label takes `TextSpans` from Java | `Common.ui` |
| A countdown the client runs | `TimerLabel #TimeLabel { Seconds: 15 * 60; }` | `Hud/TimeLeft.ui` |

28 kinds of element in all: `Group` (718 uses), `Label` (365), buttons, `Sprite`, `ProgressBar`, `ItemSlot`, `ItemIcon`,
`AssetImage`, `SceneBlur`, `TimerLabel`, `PrefabPreviewComponent` and input fields. `Pages/UIGallery` is a gallery of
constructs, each with its own markup printed beside it: the first place to look before trying a construct.

What this settles and what it leaves. Settled: a server page can show `Icons/ModelsGenerated/<Role>.png`, so no
creature art need ship in our pack. Left for P3.2's check 11: the same `AssetImage` in a HUD (the game uses it in pages
only), and whether a picture can be cut to its head (no crop was seen; a mask was seen on text and on a bar only).
The kit does not wait on either: what cuts a face to its place is a piece laid over it (below).
(Both settled on Nov 30 in the game, "The interface in the game: P3.2 as built": it shows in a HUD, and a mask set
from the code cuts it to its head.)

### The game's own effect pictures (read in place 2026-11-30, 0.7.7 Assets.zip)

`Common/Particles/Textures`: 417 pictures in folders `Rnd` (85), `Shapes` (84), `Basic` (51), `Circles` (33), `Fire`
(25), `Smoke` (23), `Impacts` (20), `Splash` (18), `UVMotion` (15), `Weather` (14), `Indicators` (13), `Nature` (10),
`Explosion` (8), `Ice` (8). Sizes: 128 by 128 (107 of them), 64 by 64 (92), 32 by 32 (52), 256 by 256 (42), and
strips. Many are flipbooks: `Fire/Fireball_Big` is eight frames of 64 px, `Fire/Fire_Impact` eight of 32,
`Fire/Fire_Staff_Impact` four of 64, `Explosion/Explosion_Medium` a four by four sheet of 128 px frames (nine used),
`Rnd/FlameFlipbook` six. Others are single shapes: rings with spikes, a ground crack, shards of ice, a circle of
runes, puffs of smoke. Greys are tinted by the particle's colour.

How they are painted, which is the bar for ours: small, cel-shaded, three to five flat tones with hard edges (a
blast is lumps with a white-hot heart, yellow, orange and a red rim, then swirls that thin into dark smoke). Painted
sprites, not squares of one colour and not smooth glows. `design/render/vfx3.py` paints ours in that manner (a blast
as a flipbook, tongues of flame, puffs, a spiked ring, a scorch) and `screen3.hit_on` lays them. Our pack's effects
(P3.3 to P3.5) are pictures like these at the same sizes; a particle system of ours may also name one of the game's
own pictures, which every client has.

### Look A as textures (2026-11-29)

`design/render/kit3.py` cuts look A (Hewn) out of `hud3.py`'s drawings into the pieces a HUD is built from, at 1x and
@2x, with `kit.json` (each piece's size and 9-slice border): frames (`Frame`, `FrameGold`, `FrameBig`, `PlateFoe`,
`PlateAim`, `Ribbon`, `Tag*`, `Rail`, `SlotOn`, `Keystone`), a cell for each of the test fight's moves (`Skill_<Key>`:
a 24 by 24 sprite at three screen pixels a texel in a 72 px cell), key caps with their digit baked (`Key_n`,
`KeyOff_n`), blank level badges, bar tracks and fills by height, pennants and a head for each kind of creature at 48
and 72 px, and the words that need the title face baked (`Word_<Move>`, `Caps_<MOVE>`, `Digit_n`; the face is Cardo,
which the workspace has installed: only pictures made with it go into the pack). Nothing of it is in `assets/` yet:
P3.2 runs it and commits what it writes with the markup that uses it. Since the third pass (the same night) a cell
holds a painting (`paint3.py`, drawn at 512 px, kept at 128) instead of a sprite, the words are in gold leaf, and the
kit ships no heads: 117 pieces, 3.9 MB with both sizes. The 24 by 24 sprites stay in `hud3.py` (`sprite`,
`sprite_cell`) unused: Angel read them as 8 or 16 bit.

Two things the third pass's kit does that the second's did not. A panel the layout always uses at one size (the
round box, a party plate, the skill bar, the card, the ribbon, the chosen slot) is written whole, as `Panel...`, with
its shadow and glow round it (`pad` in `kit.json`, 14 px): a 9-slice would stretch the field's lattice into smears,
so only what changes size (an enemy's plate, a tag, the rail) stays a 9-slice source, with a plain field. And a face
is cut to its place by a piece laid over it, since markup lays a picture as a square: a pennant is `PennantBack_*`
(the light behind the face), the face, then `Pennant_*` (the cloth with a hole and the gold ring); a party plate is
its panel, the face, then `FaceEdge` (the box's stepped corners, taken from the plate itself, and its gold edge).
`kit.json` gives each one's `face` (x, y, side). `python3 kit3.py proof <folder>` puts the turn order, two party
plates and the skill bar together from the written files alone (`out/p3/kit_proof.png`): the mock's own party plates
are laid the same way (`hud3.party_plate`).

The fourth pass (Nov 30, Angel: "maybe shadows"; `deep` in the look): one light, up and to the left, on every piece.
A plate has a thickness (its dark side shows 3 px under it) and throws a hard, flat shadow down and to the right,
over the soft one it had; the rim's shadow lies along the field's upper and left sides; a face sits in a sunk box
or ring, shaded the same way; a skill's painting lies under its cell's lip; an icon's subject throws a shadow on its
own backdrop (`paint3.cast`); a pennant is cloth painted in flat tones with firm edges, as the icons are, with the
rod's shadow along its top. For the kit this means: every 9-slice source keeps its shadows too (its `border` counts
the `pad`, then the corner), and three kinds of piece are a shadow alone, laid before what throws it:
`PennantShadow_S` and `_L`, `CellShadow` and `CellShadowUp` (the chosen cell stands higher). 121 pieces, 4.0 MB.

The fifth pass (Nov 30, Angel: beside the game's own creature pictures the mage's emblem and the skill icons miss
a lot). Why: a creature's picture is a render of its textured model, and the emblem and the icons were flat
paintings of a few shapes. Two answers.

- A hero's face is a render too. `design/render/bust3.py` builds an original mage's bust in Hytale's own model
  format (30 boxes, a 256 px texture at 64 texels a block: a face with eyes and brows, white hair in strands, a
  patched hat with a band and stars, a robe with trim, a crystal staff) with `blocky.py`, copied from
  fragment-fishing, and renders it three quarters on, as the game renders a creature. The kit ships it as
  `Face_Mage`, 128 px as the game's pictures are; `Emblem_Mage` is gone. It is a class's portrait: a player's own
  avatar would be better and nothing is known that shows one (to look for when the PC is linked: a preview element
  in the client).
- A cell shows the game's own picture where the game has one. Its item pictures (`Icons/ItemsGenerated/<Item>.png`,
  64 px: `Potion_Health`, `Weapon_Staff_Crystal_*`, `Weapon_Shield_Iron`, `Weapon_Battleaxe_Iron`,
  `Ingredient_Fire_Essence`, `Ingredient_Ice_Essence`, `Weapon_Spellbook_Fire` and `_Frost`, 4,537 in all) and its
  eight ability icons (`Icons/Abilities/Rune_*.png`, 128 px) are on every client. An `ItemIcon` shows an item's
  picture by its id (proven in the fishing plugin's HUD); an `AssetImage` shows any picture by its path (the game's
  Memories page; in a HUD untried). For these a cell is three layers: `CellBack_<Hue>` (a rayed ground of ours: Fire,
  Ice, Blood, Steel, Teal, Earth), the game's picture, then `CellLip` (the lip and its shade). The proof's map is
  `real3.GAME`: Strike the crystal staff, Fireball `Rune_Fireball`, Frost Bolt the ice essence, Guard the iron
  shield, Inferno the fire essence, Potion `Potion_Health`, a Trork's swing the battleaxe, an archer's shot
  `Rune_ChargedShot`. For the proof the pictures were cut from a sheet made on his PC on Nov 29 (outside the repo).
- What is left for us to paint is every move the game has no picture for: most spells of a full game, and creatures'
  moves (a bite, a maul, a roar). `paint3.py`'s thirteen are not at the level of the game's rune icons yet: those
  are larger in the frame and cut by it, built on one diagonal, in six or seven tones, on streaks that follow the
  move rather than even rays. That repaint is the next art job, judged beside `Rune_Fireball` in the same bar.
128 pieces, 4.2 MB.

The sixth pass (Nov 30, Angel on the bust: "still feels missing texture ... in the fragment fishing there should
help no? ... Research, practice, you can be better"). He was right twice: the first bust was flat fills with grain,
and the fishing project already knew better. What the research says, and it is one rule from three places:

- Hytale's art director ([An Introduction to Making Models for Hytale](https://live-template.vercel.app/blog/an-introduction-to-making-models-for-hytale)):
  treat each texture as an illustration; paint or bake shadows, ambient occlusion and highlights into it; avoid
  noise, grain and perfectly flat surfaces; no pure white or black; a hint of purple in shadows; 64 px a unit for
  characters and what they hold, 32 for blocks; a node's stretch between 0.7 and 1.3.
- The game's own creature pictures, looked at texel by texel: fur and cloth are clusters of strokes in five or six
  tones (tufts, strands, blotches), edges are ragged cut-outs, eyes are small and lit.
- The fishing project's creature bible, section 0.1 (Oct 26): light picks the colour (ramps of five to seven stops
  from a cool violet shadow to a warm light), light is painted from 3D (a smooth form light, a light from above, a
  shadow where parts meet), detail is made in 3D so it wraps round a block, no outlines.

So `sculpt.py`, `mat3.py` (fishing's `paint3.py`; this repo's `paint3.py` is the icon painter) and `paint.py` are
copied here unchanged beside `blocky.py`, and `bust3.py` is rebuilt on them: 35 boxes, every material a ramp
(skin from plum to warm light, hair from violet-blue to white, felt, gold, robe, trim, lining, wood, crystal), hair
as locks with a parting and a lit edge and ragged ends, cloth as folds, felt and skin in broad soft patches, the
hat's brim shading the brow, the crystal's light on the hair beside it; the face's art keeps the light under it.
Rendered flat-lit (0.97), as the game shows flat-shaded models: the texture carries the light.
A try at a move's own picture the same way (`props3.py`: the thing itself as a small model, rendered as the game
renders its items) read as blue rods, not shards, and was dropped in the seventh pass: the game's ability icons are
paintings, and ours are painted.

The seventh pass (Nov 30, Angel on the bust: "Tbh I liked just the mage cap better, no face, although it could use
some work. And also try some more on the action/Spell icons"). Two things.

*The move icons.* The game's seven ability icons were looked at again, three times their size. The first set of ours
(Nov 29) was an icon font's drawing: clean shapes, flat tones, a thin line. The game's are not flat. Each is a few
big angular shapes cut by hand that fill the frame and often leave it; a soft gradient inside every shape, from a
deep shadow in a neighbouring hue to a warm or white light; a hard band along the edge that faces the light and a
darker one along the edge that does not; a thick, uneven dark edge round the whole subject in the ground's own hue,
never black; light that spills (a glow behind, bloom off the brightest parts); and a dark ground in the same hue,
cracked into large facets. `design/render/brush3.py` is a brush that paints that way, by the fishing bible's own
rule that light picks the colour off a ramp and is worked out from form, never filled flat:

- shapes: `cut` (a polygon's edges wander as a hand's do, corners kept), `mask`, `blob` (a round thing in straight
  cuts), `arc` (a band along an arc, its ends tapered), `leaf` (a flame's tongue, a claw), `star`, `along`;
- form: `relief(mask, "pillow" | "chisel" | "soft", r)` makes a surface from a shape's own distance field and `lit`
  lights it from the upper left, as every piece of look A is; `edges` gives the rim's light and dark bands; `ramp`
  maps value to a seven-stop ramp, `band` steps it, `sweep` washes a flat face;
- `slab(dark, mid, ...)`: the ground, a slab of hewn stone in the picture's hue with a few grooves that catch the
  light on one wall (`kind="burst"` cracks out from the focus; `streak` a wake; `rays`);
- `Paint`: pieces laid in order (`form` a rounded or chiselled piece, `facet` a flat face, `fire` a piece that
  burns from a core, `glowing` one lit along its middle, `light` and `shade` for shapes drawn by hand, `under` the
  shadow a piece throws on the ones beneath, `seam` the dark line where it lies on them, `behind` for a wake),
  then `finish`: the uneven dark edge (heavier on the side away from the light), the shadow on the ground, the glow,
  bloom off what is hot, a few stars.

`paint3.py` paints the twelve moves with it (Strike, Fireball, Frost Bolt, Guard, Inferno, Potion, Maul, Roar, Bite,
Shot, Cleave, the lock), each in about a second and a half at 512 px. Rules learned: a cell's key badge covers its
upper left corner and its cost tag the middle of its foot, so a picture keeps its point clear of both (Strike was
turned round for it); bloom comes only off pieces marked hot, or a fire washes out; a height made from a distance
field has creases along its middle, so a round thing's is blurred (`soften`) and a hewn thing's is left.

*The Mage's mark.* The face is gone. Take A, in use: the cap he liked painted again with the brush (`paint3.cap`:
felt that turns from the light, folds where the point crooks over, a brim with a thickness and a row of stitches, a
band with studs and a star clasp in gold, a patch and stars sewn on, a charm at the tip) on a plum ground that sets
the blue and the gold off (amber and navy were tried). Take B, a second look for him to weigh: the hat as a model in
Hytale's format (`bust3.hat`: 14 boxes, a 256 px texture, a cone in eight pieces that leans and crooks, a brim cut
in steps like a block circle), rendered as the game renders a creature's picture (`paint3.hat3d`). One thing
learned building B: the bust's flatness was partly its light, which sat between the two faces the camera saw; the
hat's light comes from the upper left of the view it is drawn from, so the face toward us is lit and the one beside
it falls into violet shadow. A hero's picture carries its own ground (it is a square that covers the light behind
it), so the kit needs no new piece: `Face_Mage` is `paint3.painted("mage")`. The bust (`bust3.mage`) stays in the
file, unused.

Angel took it the same evening ("a lot better, works for now ... I really like the A and B models I think they can
serve different purposes, so save both. New icons look better. Should be good for now to implant in hytale"). So:

- Both takes are in the kit. A is `Face_Mage`, the mark in the fight's interface. B is `Hat_Mage` (on A's ground) and
  `Hat_Mage_Cut` (on nothing, as the game's own pictures of creatures and items are), shown nowhere yet; and
  `python3 bust3.py export <folder>` writes B as the game's own files (`MageHat.blockymodel`, `MageHat.png`) for the
  day the hat stands in the world: worn, an item, a prop. Where each goes is his to say.
- The kit is committed: `python3 kit3.py` wrote 130 textures (1x and @2x, 5.0 MB) into
  `assets/Common/UI/Custom/Hud/FragmentRPG/Kit`, and its manifest into `src/main/resources/rpg/kit.json`. The
  manifest is kept out of the pack on purpose: everything under `Common` goes to every client, and nothing has shown
  what a client or the server's asset check makes of a stray `.json` there. `kit3.py` clears the folder's old
  textures before it writes, so a piece dropped from the kit leaves no file behind. The jar carries the textures from
  now on (the pom packs `assets`), though no markup names one until P3.2.
- A cell shows our painting, always. The game's own picture in a cell (the fifth pass) is no longer the plan;
  `CellBack_<Hue>` and `CellLip` stay in the kit for the day one should. The game's own picture of a creature in the
  turn order is still the plan (P3.2's check 11; in the game since 0.1.3, its head alone since 0.1.4).

### The interface in the game: P3.2 as built (2026-11-30, 0.1.3 and 0.1.4)

Built by Fable at Angel's word ("pc on hytale open go ahead"), before P3.0 and P3.1: so the enemies' plates are
docked, and the half of the step that needs the lens (plates over the units, check 12) waits. No rule and no timing
changed; the stage player's cues are the P2 ones.

**What is where.**

| Piece | Markup (`Hud/FragmentRPG/`, all generated by `tools/hud_ui.py` from `rpg/kit.json`) | Java (`dev.fragment.rpg.world`) |
|---|---|---|
| Turn rail: the round, a pennant a unit in the order they act, the acting one large with a tag | `Rail.ui`: `#RpgRound`, `#RpgRoundD0/1`, `#RpgRailBar`, slots `#RpgR0..8` (`Shadow`, `Back`, `Face`, `Pic`, `Cloth`, `Done`), `#RpgRailTag` | `BattleHud.rail`; `Battle.drawRail`; `PanelCue` (`strip`, `corner`) |
| Party plates | `Party.ui`: `#RpgP0..3` (`Panel`, `Face`, `Pic`, `Edge`, `Name`, `Role`, `Tag`, `Hp`, `HpLoss`, `Mp`, `HpNow`, `HpMax`, `MpText`, `Sig`, `SigText`, `Lv`, `Pop`) | `BattleHud.partyRow`, `partyHp`, `partyLoss`, `partyMana`, `partyCharge`, `partyTag`, `partyPop` |
| Skill bar | `Bar.ui`: `#RpgBar`, cells `#RpgK0..8` (`Slot`, `Shadow`, `Pic`, `Veil`, `Sig`, `Key`, `Tag`, `Cost`), names `#RpgN0..8` | `BattleHud.cell`, `barAt`; what a cell says: `Deck.cell` |
| Card | `Card.ui`: `#RpgCard...`, lines `#RpgCardL0..3` | `BattleHud.card`; what it says: `Deck.card` |
| Ribbon | `Ribbon.ui`: `#RpgRibbon`, `Word` (baked), `Text` (live) | `BattleHud.ribbon`; `PanelCue.ribbon` |
| Enemy plates, docked | `Foes.ui`: `#RpgF0..4`, each with an `N` half (PlateFoe) and an `A` half (PlateAim), `Lv`, `At`, `Tag` | `BattleHud.foes`; `Battle.drawFoes`; `PlateCue` |
| Check 11 | `Check11.ui` | `Checks.ConstructHud` |

- `Kit` reads `rpg/kit.json` (a piece's size, border, pad, face); `Kit.path(name)` is the texture as the code names it.
- `Deck` is what the bar and the card say for a unit, from the rules and the look alone (no fight, no world): every
  number on the card is the rules' own, worked out for that unit (`Stats.baseDamage`, `Fight.act`): a caster's Strike
  reads "0.6 x Magic", a Guard "50% less damage", a potion "40% of your health". A locked cell names the level of the
  next skill the unit will learn (never `def.kit` by the cell's number: a later skill can take an earlier one's place).
- `look.json` has a `kit` map: `portraits` (the game's pictures or our plain marks), `heads` (below), `plates`
  ("dock"), `marks` (a kind of creature to its plain mark), `faces` (a class to its mark), `moves` (a move to its
  key in the kit; a move not named shows `Skill_Strike` and its name in the game's own font: 25 of the model's moves
  today, `UiMarkupTest` prints them).
- The rail's row keeps one length whoever acts (room for one large pennant is always counted), and the acting
  pennant stays large from its `corner` cue to the next one: a row with no large pennant between two turns only
  flickered in the proof.
- An enemy's status tag names up to two of what is on it ("Rally, Burn", then "+1"); a party member's one ("TAUNT
  +1"), since its tag sits beside its name.
- During a fight `HudComponent.InputBindings` is hidden with the others.

**Names read with `javap` in the 0.7.7 jar this session** (all in use): `UICommandBuilder` `append(String)`,
`appendInline(String, String)`, `set(String, String|boolean)`, `setObject(String, Object)`, `getCommands()`
(`CustomUICommand[]`, public `type`, `selector`, `data`, `text`; a set's `data` is `{"0": value}`); `Anchor`
`setLeft/Top/Bottom/Width/Height(Value<Integer>)`, `Value.of`; `CustomUIHud(PlayerRef, String)`, `build`, `update(boolean,
UICommandBuilder)`, `getPlayerRef`; `HudManager.addCustomHud/removeCustomHud`; `HudComponent.InputBindings`; and the
game's own commands `/time set <hour>` (a float) and `/time pause` (it toggles `WorldConfig.isGameTimePaused`, which is
saved with the world: run it again to let the clock go).

**What check 11 showed in the game** (Angel's client, a 2480 by 1440 window; `/rpg check 11 [role | mask | head]`):

| Construct | Result |
|---|---|
| A 9-slice (`Background: (TexturePath, Border)`) at 80, 160 by 60 and 300 by 120, its border counting the piece's pad | Crisp corners, shadows whole |
| A whole panel drawn at its own size, its shadow round it | As painted |
| A texture set from the code (`.Background` = a path from `Common/UI/Custom`), changed every second | Works, no flicker |
| Which file the client draws | The `@2x` one, at that window size (at 1080 px high it is not known) |
| Words baked in the title face | As painted |
| `AssetImage` in a HUD, its `AssetPath` set from the code to `Icons/ModelsGenerated/Wolf_Black.png` | **Works**: the game's own picture of any creature, nothing of it in our pack |
| A picture larger than the `Group` that holds it | **Not cut**: a `Group` does not clip what sticks out of it |
| `MaskTexturePath` on an `AssetImage`, in markup added from the code | Taken: the client draws the picture times the mask (a gold badge as the mask tinted the wolf gold) |
| The same mask **set from the code** (`cmd.set("#Id.MaskTexturePath", path)`) on a picture that is in a file | **Works**, and its alpha cuts: this is how a face shows a head alone |
| `ContentMaskTexturePath` on a `Group`, in markup added from the code | **Refused, and the refusal is a disconnect**: "Failed to apply CustomUI HUD commands (Failed to parse or resolve document for Custom UI AppendInline command. Selector: #RpgX)". The server shuts the world down cleanly; nothing is lost |

So an unknown property is never sent on a hunch: it costs the player the world. The rule the code keeps: a construct
nobody has seen the client take goes in no `.ui` file, and is tried from the code in check 11 only when asked for by
name. `UiMarkupTest` holds the code to seven properties (`Anchor`, `Visible`, `Text`, `Background`,
`Style.TextColor`, `AssetPath`, `MaskTexturePath`).

**Heads cut by a mask (0.1.4).** The game's picture of a creature is its whole body in 128 px: in a 56 px medallion a
black wolf was a smudge. `look.json` `kit.heads` names a square in that picture for a role (x, y, side: the four of
the test fight, the squares `real3.ROLES` used in the mock). For such a face the `AssetImage` is drawn larger, so
that the square lies exactly on the face's place (`zoom = side of the face / side of the square`), and its
`MaskTexturePath` is `HeadMask_x_y_side`: a 128 px texture of ours, white in the square and nothing elsewhere
(`kit3.py` makes one for each square in `look.json`, and `HeadMask_Full` for a picture shown whole, which every other
picture is given, because a slot keeps the last mask it was set). The pennant's cloth still lies over it and rounds
it. A role with no square shows its whole picture, as 0.1.3 did; an empty table sends no mask at all
(`BattleHud.Pics`: NONE, WHOLE, HEADS). A new creature needs its square found by eye in its picture.

**What it costs.** Check 8 on the new panels (the whole rail, a party plate and the bar sent again every tick, far more
than a fight sends): 912 ticks in 30 s, 33.0 ms between ticks on average (0 to 66), our work 0.28 to 0.35 ms a tick.
The fights: the server's log has one warning of ours (the old "the player's character is not moved: knockback"), the
client's none about the interface.

**Tools.**
- `UiMarkupTest` runs the interface's own code against the game's real `UICommandBuilder` (some 30,000 commands: the
  rail from nobody to eleven units, every plate, every cell, every card of every class and ally at twelve levels,
  check 11) and looks up every element id in the markup and every texture in the manifest and on disk. The builder's
  classes will not load unless the game's log manager is the JVM's: surefire's `argLine` sets
  `-Djava.util.logging.manager=com.hypixel.hytale.logger.backend.HytaleLogManager`.
- `src/test/.../world/HudScenes.java` writes moments of the fight as the commands a client would be sent (`turn`,
  `hit`, `aim`, `full`, `check11`...), and `tools/hud_proof.py <scene.json> <out.png> [backdrop] [--pics <folder
  outside the repo>]` lays them out from the generated markup and paints them at 1920 by 1080: a proof of our own
  arithmetic before the game is opened (it showed the locked cells' wrong levels and the rail's flicker), never of
  the client. With `--pics` it shows the game's art and stays out of the repository.
- A clean picture of the game: Game Bar's own recording (Win+Alt+R) writes the game's frame alone to
  `Videos\Captures`; a screenshot through Claude's computer use has a masked box over the top centre (another
  window's), and in full screen (F11) the screenshots go stale. `ffmpeg -ss <t> -frames:v 1` in the PC's VM cuts a
  frame.
- Maven keeps resources that were deleted (`Strip.ui` and its two fellows rode along in the first 0.1.3 jar): move
  `target/classes` aside before `mvn package` when a resource has been removed.

**Left of P3.2.** Plates over the units ("over") and check 12, with the lens of P3.1. The small marks at the start of
a card's lines (not in the kit). A head square for every creature beyond the four. 25 moves with no picture of their
own. Whether a 1080 px client draws the 1x or the @2x files.

### The six faults: P3.0 as built and played (2026-11-30, 0.1.5)

Built by Fable at Angel's "Go ahead". One fight was played on it in RPGTEST (seed 984934160, lost in 5 rounds, 95 s;
clip `Videos\Captures\Hytale 2026-11-30 20-49-40.mp4`, 220 s, the fight from 1:40; frames in
`UserData/FragmentDev/p3study/p30`). No rule and no timing changed.

| Fault | Its cause | What 0.1.5 does | In the game |
|---|---|---|---|
| 1 A seat over a hole | `Arena.ground` put each seat on whatever ground lay under it within a slack of 1.6 | `Arena.floor(seat)`: the block under a seat must be solid and the two above it free, at the height of the player's feet; `Battle.seated()` refuses the fight and names the unit | It refused Angel's own spot: "the seat of the Skeleton Archer has no block under it". His flat space has a one-block pit about 8 blocks ahead of where he stood; two steps back the fight started |
| 1 No arrow | `look.json` had no travel effect for the plain element | A bolt at one target flies one of the game's own projectile models, by element (`look.json` `flight`; `EffectCue.fly`) | The Shot flies `Arrow_Crude` from the archer to its target in the travel's 500 ms. At the old lens it is a thin streak |
| 2 The hero stands at 0 health | `clips.json` gave the player no `down` clip, and `ClipCue` passed the player by | The player model's own `Death`, then `Sleep` held (`ClipCue.lieDown`), let go when the fight ends (`ClipCue.release`) | It fell and lay for two rounds, **then stood up when a number key was pressed**: the client drops an Action-slot clip when the hand changes hotbar slot. 0.1.6 plays the pose again on a change of slot (`Battle.keepDown`); not yet seen |
| 4 The Trork's "Bite" | The model's own data: its moves are Bite and Heavy Swing | `look.json` `names` (unit, the rules' name, the shown name); the ribbon, an enemy's shown move, the cells and the card use `Look.shown`; the rules keep their names | "CHOP" on the ribbon; the wolf's stays "BITE" |
| 5 A turn named under Victory | The result cue left the acting unit set | The result cue clears who acts and who is aimed at and redraws the rail and the plates first | "DEFEAT" over a rail with no tag and no large pennant |
| 6 The start line, the key hints | A chat line at the start; `HudComponent.InputBindings` left on (hidden since 0.1.3) | No line at the start: the seed goes to the log, a refusal still goes to the chat | Nothing in the chat; no hints during the fight |
| 7 Frost Bolt reads green | See below | `Ice_Bolt` as the flying model; `Ability_ChargedShot_Projectile` to gather, `Ability_Ice_Impact` to land | It flies now, and still reads lime |

**Why ice read green.** Not the systems' colours: the `Arrow` trail that `Ice_Bolt` and `Arrow_Crude` carry is white at
a quarter strength with `RenderMode` `BlendAdd` (`Server/Entity/Trails/Weapons/Arrow/Arrow.json`), and `IceBall`'s two
spawners are white smoke and snowflakes, also added. White added over Angel's bright green lawn comes out lime. What
keeps its own colour on any floor is a spawner or a trail that is not additive (`Erosion` or `BlendLinear`). So 0.1.6
flies `Ability_ChargedShot_Bolt` for ice: the game's own charged ice shot (parent `Ice_Ball`, the `Icicle` model; a
snowflake trail and a blue-white core, both `Erosion`; two `Ability_ChargedShot_Ribbon` trails from pale cyan #a6f5ff
to dusk violet #483d6a). Not yet seen. `Effect_Snow_Impact` (a flash, ice spikes, snowflakes and fragments, all
`Erosion`) is the candidate if `Ability_Ice_Impact` (its fragments and mist are additive) still reads teal.

**Names read with `javap` in the 0.7.7 jar for this step.** `server.core.universe.world.ParticleUtil.spawnParticleEffect(String,
Vector3dc, float yaw, float pitch, float roll, float scale, float maxDuration, ComponentAccessor)`;
`math.vector.Rotation3f(float pitch, float yaw, float roll)`; `server.core.modules.physics.util.PhysicsMath.headingFromDirection(double,
double)` and `pitchFromDirection(double, double, double)` (what the game's own `StandardPhysicsProvider` turns a
projectile by); `asset.type.model.config.ModelAsset.getAssetMap().getAsset(id)`, `Model.createUnitScaleModel(ModelAsset)`;
`DespawnComponent.despawnInSeconds(TimeResource, float)`. A flying bolt is a bare display entity, as the fishing
plugin's float label is: a `Holder` with `TransformComponent`, `NetworkId(store.getExternalData().takeNextNetworkId())`,
`ModelComponent`, `UUIDComponent`, `Intangible`, the non-serialized marker and a despawn timer, added with
`store.addEntity(holder, AddReason.SPAWN)` and moved by `TransformComponent.setPosition` every tick. The client shows
the model asset's own trail on such an entity (the lime streak behind the ice bolt was `Ice_Bolt`'s); whether it shows
its particles too could not be told apart in the frames.

**Read in the game's files for it (0.7.7 Assets.zip, in place).** `Server/Models/Human/Player.json` has 92 animation
sets; `Death` is two clips of 40 and 30 frames at 60 fps that hold their last key, `Sleep` and `Sleep2` are 90 frames
and loop. Projectile model assets (the id is the file's name) under `Server/Models/Projectiles`: `Arrow_Crude`,
`Arrow_Iron`, `Ice_Bolt`, `Ice_Ball`, `Fireball`, `Ability_Fireball`, `Ability_ChargedShot_Bolt`,
`Invisible_Projectile` (an empty model, for a trail of our own), `Skeleton_Mage_Corruption_Orb`. 791 particle systems
and 2,439 spawners.

**New commands.** `/rpg check 9 <name> [number]`: a particle system played at a held wolf (number: its scale), or a
projectile model flown to it from where you stand (number: the flight in ms), ten times, two seconds apart; since
0.1.6 seen from the side at the fight's lens. `/rpg check 6 fall` (0.1.6): the hero's fall and lying pose on your own
character, seen from in front. `/rpg look <key> <name>` (0.1.6): any name of `look.json` (`flight.ice`,
`effects.land.ice`) changed until the server stops, to try a stand-in in a fight without a build.

### Checks 10 and 14: the lens and the light (2026-11-30, 0.1.5)

**Check 10: `ServerCameraSettings.baseFov` is the picture's vertical angle in degrees, and the client takes it at
once.** Two markers 4 blocks apart, 10 blocks from a level camera: they must stand `0.2 / tan(fov / 2)` of the
picture's height apart if the number is the vertical angle (or of its width if the horizontal). Measured in Angel's
window (1389 by 810 in the screenshot):

| Lens sent | Apart, px | Share of the height | Expected if vertical |
|---|---|---|---|
| none | 146 | 18.0% | (the client's own) |
| 96 | 146 | 18.0% | 18.0% |
| 58 | 293 | 36.2% | 36.1% |
| 44 | 400 | 49.4% | 49.5% |

No lens (a null `baseFov`) shows the client's own setting, which is 96 on Angel's PC (Settings, General, Field of
View). When the server camera is reset the client's own comes back.

**Check 14: a player's own hour works; what it does to shadows is not settled.** `/rpg check 14 <hour>` sends
`protocol.packets.world.UpdateEditorTimeOverride(new InstantData(seconds, nanos), true)` with the instant
`WorldTimeResource.dayProgressToInstant(hour / WorldTimeResource.HOURS_PER_DAY)` (the world's `WorldTimeResource` from
`store.getResource(WorldTimeResource.getResourceType())`), as `builtin.triggervolumes.effect.builtin.TimeEffect` does
in its player-only mode; `off` sends `ClearEditorTimeOverride`. A normal player's client honours it: at 0 the world
went dark with stars while the server's clock ran on. Seen: 5.75 a pink dawn; 6.5, 7.5, 17.5 and 18 plain day; 18.5
dusk; 19.5 night with the moon up. The world's day is long: there is no low golden sun at 17.5.

Shadows: Angel's video settings are Shadow Quality High, Shading Medium, Bloom High, Sun Shafts on, and units do cast
real shadows (the bear's lies a body's length to its left in the Defeat frame at 12 h). In check 10's pictures they
look like a short blot at the feet at every hour, but that camera stands at eye height 11 blocks away and sees the
floor at 8 degrees, which squashes any shadow. So the hour has to be judged from the fight's own camera: `/rpg stage`,
then `/rpg stage set light.hour <hour>` (0.1.6). `stage.json` `light.hour` is 0 (the world's own) until Angel picks.
A fight that lights itself gives the player back the hour they had asked for with check 14, or the world's (`Light`).

Weather is the same kind of lever (`UpdateEditorWeatherOverride(int weatherIndex)`, unused). It rained during the
session and rain hides effects; `/weather set Zone1_Sunny` cleared it for the pictures (106 weather ids under
`Server/Weathers`; `/weather reset` gives the world's own back and **was not run**: RPGTEST's weather is still set).

### The stage and the lens: P3.1 as built (2026-11-30 and 12-04, 0.1.6 and 0.1.7; seen in the game on Dec 4)

Built by Fable. This section is what was built, held by tests and the two boots. What the game then showed, and what
0.1.8 changed for it, is the next section but one ("P3.1 seen in the game").

**The maths has no Hytale in it** (`dev.fragment.rpg.stage.Stage`; `StageTest`, `StageDataTest`). Lane coordinates in
blocks: f along the lane from the party to the enemies with the lane's middle at 0, r toward the camera's side (the
party's right hand), u up. That frame is left-handed, so every point becomes (f, -r, u) for the camera maths; without
it the picture is mirrored (the first prototype had the party on the right).

- **A unit's box** is `clips.json` `box`: [nose, tail, half width, height] at scale 1, read from its `.blockymodel`'s
  rest pose (`~/bounds.py` in the PC's VM: 64 units a block for characters, a child hangs from its parent's shape
  centre and turns with it; a model's forward is +Z). A fight multiplies it by the scale the game gave the creature it
  spawned (`ModelComponent.getModel().getScale()`, 0.7.7), so units are spawned first, where the player stands, and
  put in their seats the same tick.

  | Unit | Role | Nose | Tail | Half width | Height | Scale (role's model asset) |
  |---|---|---|---|---|---|---|
  | (the player) | | 0.23 | 0.20 | 0.39 | 1.89 | 1 |
  | Wolf | Wolf_Black | 1.50 | 1.69 | 0.49 | 1.76 | 0.8 to 0.9 |
  | Bear | Bear_Grizzly | 1.52 | 1.08 | 0.84 | 2.17 | 0.9 to 1.25 |
  | Skeleton Archer | Skeleton_Archer | 0.41 | 0.16 | 0.40 | 1.87 | none given |
  | Trork Warrior, Doctor Witch, Chieftain | Trork_* | 0.84 | 0.21 | 0.85 | 2.31 | 1.1, 1.1, 1.15 |
  | Zombie | Zombie | 0.45 | 0.14 | 0.42 | 1.81 | 1 |
  | Ghoul | Ghoul | 0.75 | 0.39 | 0.59 | 2.49 | none given |
  | Aberrant Brute | Zombie_Aberrant_Big | 0.98 | 0.49 | 1.05 | 2.67 | 1.1 |
  | Owl | Owl_Brown | 0.27 | 0.28 | 0.48 | 0.92 | none given |

  The boxes are the whole rest pose: a wolf's is 2.7 blocks long at its scale with its tail, and 1.5 high with it
  raised. They err large on purpose.
- **The formation is an echelon** (`Stage.formation`): each side's front unit stands deepest (r -0.9) with its nose
  3.0 from the middle, so the fronts are 6 blocks apart (3.9 before); each next unit stands a step (0.7) nearer the
  camera and as far out as it must for the eye to see it clear of everyone before it, 0.3 apart, from the nearest and
  from the farthest the eye may stand. The party stands by threat, highest in front (`classes.json`); the enemies in
  the encounter's order.
- **Why an echelon and not the prompt's alternating depths.** The eye stands near the lane's middle and looks out at
  the two sides at a slant. From there a unit that stands further out and deeper is hidden behind the one before it
  (the first try, by the prompt's depths +0.9, -1.4, +2.1, -2.5, hid the mage wholly behind the bear), and a unit that
  stands further out and nearer never is. So depth runs one way only: nearer the camera the further out.
- **The shot** (`Stage.fit`, `Lineup`): lens 44, the mock's own (not 58: at the same size on screen a narrower lens
  from further away keeps the two sides nearer one size and slants the ends of the line less). It looks at the
  formation's middle on the lane's floor line (r 0.3, u 0.35) from an eye that stays near the lane's middle (f -1.2,
  r 12.3 and u 3.15 from what it looks at, the mock's line), and backs off along that line, up to 2.2 times, until
  every unit is inside the picture less 4% at each side. The picture is taken as 1.7 to 1: the client does not tell
  the server its window's shape, and what fits 1.7 fits 16 to 9 (Angel's window is 1.72). The eye turns to a lopsided
  formation, it does not slide along the lane: it must never stand further out than a unit, or the rule above turns
  round.
- **An attacker's stance** (`Stage.stance`, `MoveCue`): beside its target, never in front of it. Further in along the
  lane, at least 0.3 from the target's nose, and no nearer the camera: of the ways that leave the eye a gap between
  the two it takes the shortest (a wide attacker stands up to 2 blocks deeper instead of nose to nose; over 2,280
  stances the reach is 0.55 blocks on average and 1.63 at most). Whoever of the target's side stands there makes way:
  everyone further in than the target steps back by the same amount (`Stage.makeWay`) and comes home when the
  attacker does. The attacker turns to face its target when it arrives. P2's rule (stop 1.3 short on the line between
  them) put the attacker in front of whoever it hit.
- **A jolt** is an angle, set in the Motion tab at the client's 96: at 44 it is scaled by tan 22 / tan 48 = 0.36 to
  stay the same share of the picture (`Look.angleScale`). A push is a share of the way to the unit, so it needs none.
- **The enemies' docked plates** moved from under the rail to the top right corner (`Foes.ui`, top 8): where they
  were they lay over the head of whoever stands at the enemies' far end.

**How the named fights stand** (`StageTable`, creatures at the middle of their scale; height in a 1920 by 1080 picture).
Every unit is 100% shown in every one; before P3.1 the hero stood 160 px tall, the archer 105, the trork 125.

| Fight | Eye back | The party, front first (px tall) | The enemies (px tall) |
|---|---|---|---|
| test (`/rpg fight`) | 1.06 | Bear 224, Mage 193 | Wolf 129, Skeleton Archer 166, Trork Warrior 234 |
| coop | 1.04 | Tank 183, Warrior 194, Mage 206, Healer 220 | Zombie 160, Ghoul 229, Trork Warrior 238, Skeleton Archer 178 |
| mini | 1.20 | Bear 189, Wolf 123, Mage 163, Owl 81 | Aberrant Brute 244, Zombie 155, Skeleton Archer 167 |
| boss | 1.32 | Bear 174, Wolf 114, Mage 151, Owl 76 | Trork Chieftain 197, Trork Warrior 195, Ghoul 198 |
| solo | 1.52 | Bear 154, Wolf 102, Mage 136, Owl 68 | Wolf 94, Ghoul 161, Trork Warrior 168, Skeleton Archer 126 |
| wolves | 1.98 | Bear 119, Wolf 79, Wolf 82, Mage 109 | four Wolves, 73 to 75 |

**What that table says, plainly.** People against people fill the picture as the mock did. A line with long beasts in
it does not: a wolf and a bear are 2.7 and 2.8 blocks long, they face the enemy, and nobody may stand behind them, so
a mage with a bear, a wolf and an owl against four is seen from half again as far and the mage is 136 px tall, less
than before P3.1. The way out, if Angel wants it, is the one the prompt names: raise the eye to about 27 degrees and
stand each side in two ranks 3 blocks apart, which halves the line's length and costs the sky. Not built; his call.

**Data and commands.** `stage.json`: `seats` (front, gap, deep, step, clear), `camera` (fov, tabFov, overview: at,
from, left, right, back), `light.hour`, `standIn`, and `checks` (P2's fixed seats and shot, which checks 1 to 9
keep). `/rpg stage [test|solo|coop|boss|wolves|duel]` or `/rpg stage <party> <enemies>` (names joined by +, _ for a
space; the first hero named is you, another hero is a `Skeleton_Fighter` stand-in) stands the units at their seats
under the fight's camera without a fight and says where each stands, how much of it shows and how tall it is
(`Stage.covered`, the maths the tests hold), and which seat a fight would refuse. `/rpg stage set <key> <number>`
changes any number of `stage.json` until the server stops and stands the formation again; `/rpg stage save` prints
the file to the log. A fight logs its formation and its eye in one line.

**0.1.7** is 0.1.6 with one change: a fight, a check or the stage that throws while it starts takes away whatever it
had spawned and says so, where before the exception left the units standing.

**Not done of P3.1's prompt.** A level floor laid by
the fight (the guard refuses instead). The hour (above). A check that nothing stands between the eye and the units
(a tree 13 blocks to the party's right would hide the fight; the flat space has none).

### P3.1 seen in the game (2026-12-04, 0.1.7), and what 0.1.8 and 0.1.9 changed for it

Claude ran Angel's open RPGTEST world by computer control at his word ("go ahead take control"). Two clips are in his
`Videos\Captures` (`Hytale 2026-12-04 11-55-11.mp4`, 290 s: the stage at three hours, four formations, check 9 on four
ice candidates, a whole fight; `...12-03-38.mp4`, 36 s: one Frost Bolt with other effects). Frames cut from them are in
`UserData/FragmentDev/p3study/p31/`. They show Hytale's own art and stay out of the repository.

**What works, seen.**
- The plugin loads on the game's Java 27 (the server log has "FragmentRPG 0.1.7 ..." and "Enabled plugin Fragment:RPG").
- `/rpg stage test`, `solo`, `coop` and `boss` stand as `Stage` works them out: the party on the left, the enemies on
  the right, nobody covering anybody, trees and sky behind. The fight's own line, from the log: "formation (f r): Mage
  -6.27 -0.20 Bear -4.50 -0.90 Wolf 4.27 -0.90 Skeleton Archer 6.47 -0.20 Trork Warrior 8.26 0.50; eye -1.2 13.1 3.6,
  1.04 times back, lens 44".
- The interface sits clear of the units: the enemies' dock in the upper right corner, the rail on top, the party's
  plates and the skill bar at the foot.
- Maul at the wolf: the bear runs in and stands nose to nose with it in the gap between the fronts; the camera's push
  holds both. Maul at the Trork Warrior, a back seat: the bear stands in front of the trork past the wolf and the
  archer, hits it for 20, and a moment later everybody is back in line. The strip of that move does not show clearly
  whether the wolf and the archer stepped back as `Stage.makeWay` tells them to: look again.
- The hero falls and stays down when a number key is pressed (0.1.5's fault: `Battle.keepDown`).
- The charged shot's bolt (`Ability_ChargedShot_Bolt`) flies cyan.

**The hour** (`/rpg stage set light.hour`): 7 in the morning, half past 4 and sunset (18.3) change the colour of the
picture and nothing else. From this camera a unit's shadow is a short blot under it at every hour; there are no long
shadows to be had by the clock. Sunset is simply darker. No hour is chosen (`light.hour` 0, the world's own).

**Faults, and what 0.1.8 does about each.**

| Seen in 0.1.7 | Cause | 0.1.8 |
|---|---|---|
| Frost Bolt left the mage's hand and flew **through the bear** | A flight was the straight line from hand to chest, and a back seat's line runs through the front seat | `Stage.path`: the way round whoever stands between ("A bolt's way", below) |
| Frost Bolt's landing and the sparkle that stays on the target still read **lime** | The see-through white layer of each of the game's ice effects ("Our own particles", below) | `Rpg_Frost_Hit` and `Rpg_Chill`: systems of our own that list the game's solid layers only |
| The fallen hero lay with **his head at the picture's left edge** | A person lies behind his feet, as long as he stood; the shot was fitted to standing boxes | `Stage.lying`, `Battle.reframe`: the overview is fitted again when one of the party falls or stands |
| The whole formation stood **left of the picture's middle** (a twentieth of the width free on the left, a ninth on the right) | The eye looked at the middle of the seats; seen at a slant, with two sides of different sizes, that is not the middle of what shows | `Stage.fit` slides what the eye looks at until the margins are equal (`centre`) |

Not looked into: in `/rpg stage boss` the Ghoul was a small pale shape under its label (no closer look was taken); idle
poses are wider than the rest-pose boxes the stage reckons with (the trork's arms, a ghoul's hunch), so neighbours
touch on screen though no box covers another. And one thing that is the tooling's, not the game's: the first number
key after the chat closes is sometimes not taken when it is sent by computer control (a Strike went out where Frost
Bolt was meant); zoom on the bar before the click.

**0.1.8 and 0.1.9 in the game, the same afternoon** (his "Take control"; clips `Hytale 2026-12-04 12-59-12.mp4`, 343 s,
and `...13-15-22.mp4`, 118 s; frames in `p3study/p33`). Each of the four mends was seen to work:

- **Frost Bolt passes in front of the bear** and its trail bends round it; it lands as ice from the first frame to
  the last (`Rpg_Frost_Hit`: a cyan ring, spikes on the wolf's back, shards), with nothing lime in it.
- **The picture is centred**: a fourteenth of the width free on the left, a twelfth on the right.
- **The overview is fitted again when the hero falls**: the body lies whole in the picture, a tenth of the width from
  its left edge.
- A Maul at the Trork Warrior shows what `Stage.makeWay` does: the wolf and the archer step back behind the bear, so
  for the moment of the hit the bear covers them and stands clear in front of its target. As built.

Two more faults came out of that look, both mended in 0.1.9 and seen mended:

| Seen in 0.1.8 | Cause | 0.1.9 |
|---|---|---|
| **A number key did nothing** at a fight's start: with the third slot in hand before the fight, the bar showed Strike and key 3, pressed twice, changed nothing; a Strike went out. (The morning's "first key after the chat is not taken" was this, not the tooling.) | `Hotbars.take` made slot 1 the active one on the server and told the client so (`SetActiveSlot(-1, 0)`; -1 is `InventoryComponent.HOTBAR_SECTION_ID`), and the client kept its own slot. A client sends a slot only when it changes, so the key of the slot it was already on is dead | The server no longer sets or sends a slot: the bar raises the slot the client has (the fight opened on Frost Bolt, and a click cast it). Until a key has been pressed in the fight, a click on an inherited Guard, potion or Signature cell is refused with "Choose with a key first" (`Battle.keyed`, `Input.click`) |
| **The bolt was taken away at half its way**, in front of a wolf that was already hit | The client shows a moving entity some 60 to 130 ms behind the server (read off a 15 frames a second strip of the 160 ms flight), and the carrier was removed the tick it arrived | `EffectCue.SHOWN_LATE`: an arrived bolt is kept 180 ms. It is now seen to reach the wolf, one frame (50 ms) after the hit's flash and number. Sending it off that much before the travel cue would close the gap; that is a timing, so it waits for P3.3 and the Motion tab |

Still open from it: Chill's lingering mark (`Rpg_Chill`) is a few small flakes over the unit's back, hardly seen at the
fight's distance and a little teal; a status wants an effect of its own. Strike's landing (`Magic_Hit`, the arcane
stand-in) is the next effect that reads green on a lawn, for the same reason ice did.

### A bolt's way (0.1.8)

`Stage.path(from, to, other, margin, reach, toSide)` gives a flight its way in lane coordinates, and `Stage.Path` is
that way: a straight line, or a curve of the second degree drawn toward a third point (it passes half-way to it). The
ways are tried in this order and the first that is clear of every other unit's box by `margin` (0.15,
`EffectCue.BOLT_CLEAR`) is taken:

1. the straight line from the hand to the chest;
2. the straight line from a hand held out toward the camera by `reach` (the caster's half width and 0.1);
3. the same, to the side of the target that faces the camera (`toSide`, nine tenths of its half width): a target tucked
   behind a bigger neighbour is reached there, and from the camera a bolt that lands on that side lands on the target;
4. from the hand held out, a curve that swings toward the camera, so the bolt is seen to pass in front of the units in
   its way, and rises a little; the swing grows by 0.2 until the way is clear, and is drawn out where the units in the
   way stand, not at the path's middle;
5. a curve over their heads;
6. if none is clear, the one that passes through the least.

Clear is judged at a point every twentieth of a block (a box's corner is not stepped over), leaving out the way's
first and last twentieth: a bolt leaves a hand and lands on a chest, and either may be within the margin of a
neighbour. A bolt is moved along its way **by length** (`Path.at`), so it flies at one speed although the curve's own
parameter runs slow near the point it is drawn toward. The world side is `EffectCue.way` (lane to world through
`Arena.at`) and `EffectCue.Flight`, which turns the carrier along the curve each tick
(`TransformComponent.setRotation(Rotation3f)`, read with `javap` in 0.7.7). In the game the bolt and its trail go
round the bear; whether the model itself turns along the curve cannot be told from the frames (it is a glow a few
pixels long).

The numbers (`StageTest`, `StageDataTest`): in the six fights the rules can make, 156 ways from anyone at anyone on the
other side: 127 straight (from the hand, a hand held out or to the near side), 29 swung, none over heads, none through;
the widest swing 2.02 blocks from the line (a back seat at a back seat down two lines of beasts, 25 blocks of flight),
the sharpest start 38 degrees off the line, the longest way 1.064 of the line. In 150 random formations of up to four
against five with bears and brutes: 2,328 ways, 499 straight, 632 from a hand held out, 550 to the near side, 604
swung, 43 over heads, none through.

### The overview centred, and fitted again for a fall (0.1.8)

`Stage.fit` still backs the eye off along its line in steps of 0.02 until every corner is inside the margins, but at
each step `centre` first slides what the eye looks at along the lane until the leftmost and the rightmost column the
units reach are as far from the picture's edges (a step of a block at most, twelve passes: the first version stepped
freely and threw the aim 784 blocks off on the widest formation, which hung the cover test). It buys size as well:
the test fight is seen from 1.02 times back (1.06 before), solo 1.46 (1.52), coop 1.00 (1.04), boss 1.30 (1.32),
mini 1.20, eight wolves 1.84 (1.98) (`StageTable`).

`Stage.lying(seat)` is the room a fallen unit takes: one that stands upright (taller than it is long) lies behind its
feet, as long as it stood tall; a beast lies within its own length. `Lineup.shot(look, lying)` fits the overview with
that room, and `Battle.reframe` takes it when one of the party falls or stands up (`ClipCue`): the camera goes to the
new overview with its next cue that asks for one, and stances are worked out from the eye then in use. For the test
fight the eye goes less than 0.12 further back for a fallen mage (`StageTest`).

### Our own particles (2026-12-04, 0.1.8; `tools/fx_rpg.py`)

**The game's particle art, read in place (0.7.7 Assets.zip).** 417 textures under `Common/Particles/Textures`, small
and hard-edged: 107 are 128 by 128, 91 are 64 by 64, 51 are 32 by 32, 42 are 256 by 256; a handful reach 512, 704 and
1024. Of 2,439 spawners 1,417 draw in `Erosion`, 525 in `BlendAdd`, 409 in `BlendLinear`, 84 in `Distortion`. A
sheet is cut into frames by `Particle.FrameSize`; `InitialAnimationFrame.FrameIndex` picks one at random (the four
spikes of `Iceshard_Spikes.png`, 128 by 64 in frames of 32 by 64), and `FrameIndex` keys in `Particle.Animation`,
at whole per cents of the particle's life, play frames in time: 59 spawners play six or more that way
(`Explosion_Big_Smoke_Main`: 16 frames of 256 px from `Smoke_Tall.png`, 1024 by 1024, `UseSpriteBlending` true, keys
at 0, 3, 6, 12 ...). So **an effect drawn frame by frame and played by one particle is the game's own practice**.
`CameraOffset` is on 448 spawners and nearly always negative (-0.1 on 120, -1.0 on 51).

**Why ice read green, layer by layer.** Each of the game's ice effects has solid layers and one see-through white one
that adds itself to whatever is behind it, and behind a fight is a lawn:

| System | Solid layers (keep their colour) | The layer that turns green |
|---|---|---|
| `Effect_Snow_Impact` | `StatusSnow_IceShard` (the spikes), `StatusSnow_Flash`, `StatusSnow_Sparks`, `StatusSnow_Fragment`: all `Erosion` | `StatusSnow_Impact_Dust`: one white smoke, `BlendAdd`, from 0.6 s for a second |
| `Effect_Snow` (Chill's stand-in until 0.1.7) | `StatusSnow_Snow` | `StatusSnow_Dust`: a white gradient column, `BlendAdd`, without end |
| `Ability_Ice_Impact` (the landing until 0.1.7) | `Ability_Ice_Impact_Shockwave`, `Ability_ChargedShot_Impact_Particles`, `Ability_Ice_Impact_Hit` | `Ability_Ice_Impact_Fragments` (25), `Ability_Ice_Impact_Mist` (4, three to five seconds), `Ability_Ice_Impact_Shockwave2`: all `BlendAdd` |
| `Weapon_Frost_Mist` | all three (`Erosion`, `Erosion`, `BlendLinear`) | none, but it is a weapon's wisp: hardly seen on a wolf at the fight's distance |

**Systems of our own from the game's spawners** (names only; nothing of the game's is copied):
`Rpg_Frost_Hit` = `Ability_Ice_Impact_Shockwave` and `StatusSnow_IceShard` at once, then `StatusSnow_Flash`,
`StatusSnow_Sparks` and `StatusSnow_Fragment` at 0.55 s; `Rpg_Chill` = `StatusSnow_Snow` and `Weapon_Frost_Specks`.
`look.json` names them for `effects.land.ice` and `effects.stay-unit.chill`.

**Trial flipbooks.** Three effects rendered with pixelfx (below) and cut to the game's layout: `Rpg_Trial_FrostBurst`
(an impact in ice colours; frames of 178 by 108, laid at 64 px a block: a ring a block across), `Rpg_Trial_IceSpikes`
(spikes along the ground; 252 by 90 at 64: four blocks long and nearly one tall; it stands 0.49 above its spawn point,
so it is played at the feet) and `Rpg_Trial_Claw` (three claw marks; 60 by 54 at 40 px a block: a block and a half).
Each is 16 frames on a sheet four across, played by one particle with these keys, every one read from the game's
files or written by the fishing plugin's generator: `RenderMode` `BlendLinear`, `LightInfluence` 0, `LinearFiltering`
false, `SoftParticles` `Disable`, `ParticleRotationInfluence` `Billboard`, `CameraOffset` negative, `TotalParticles` 1
with `SpawnBurst`, `ScaleRatioConstraint` `OneToOne` with X alone, `FrameSize`, and one `FrameIndex` key a frame at
the per cent of the effect's life the frame was drawn for (the frames are not evenly spaced: more where it moves
fast). They are in no fight:
`/rpg check 9 Rpg_Trial_FrostBurst`, `/rpg check 9 Rpg_Trial_IceSpikes feet`, `/rpg check 9 Rpg_Trial_Claw`.
`python3 tools/fx_rpg.py` writes the JSON again; with `--pixelfx <checkout>` the textures too (`tools/fx_rpg.json`
keeps each cut's frame size and keys); `sheet <out.png>` draws every frame on a dark and a lawn-green ground.
`FxAssetsTest` holds what can be held without the game.

**Seen in the game (Dec 4, 0.1.8 and 0.1.9).**
- The client plays a pack's flipbook, frame by frame, crisp, and its colour holds on the lawn: nothing tints.
- **A `Scale` of 1 draws a texture at 32 px a block**, whatever the frame's size: the frost burst's 178 px frame at
  Scale 1 came out some five and a half blocks wide. So a flipbook's Scale is 32 over the density it is meant for
  (0.5 for 64 px a block), and 0.1.8's trials, written as "the frame's width in blocks", were five times too big.
  (The fishing project's 64 px marks are sized by the same number as "blocks tall"; by this they stand twice that.)
- `OneToOne` with X alone keeps the frame's shape (a ring stays round in a frame of 178 by 108).
- A negative `CameraOffset` draws the particle in front of the unit it plays on.
- **The scale given with a spawn works** (`ParticleUtil.spawnParticleEffect`'s sixth number; check 9's number): one
  system can be played at any size. The fishing notes had it as never seen working.
- At 64 px a block the trials sit in the world at the wolf's own texel size and do not read as coarser than it.
- `Rpg_Frost_Hit` reads as ice throughout. `Rpg_Chill` is faint (above).

**What a particle cannot do (read 2026-12-04 in every particle file of Assets.zip, 0.7.7: 3,354 of them).** A
particle system has five keys and a comment (`Spawners`, `LifeSpan`, `CullDistance`, `BoundingRadius`,
`IsImportant`). A spawner has 26, and none of them makes light, a glow or a bloom: `LightInfluence` only says how
much of the world's light a particle takes (0 on 1,343 spawners, 1 on 329). So a flat effect played as particles
lights nothing and has no halo, which is what check 16 showed by night beside the block spikes; the halo and the
lamp there are a fullbright model's and a model asset's `Light`. The same drawing gets both when it is laid on a
quad in a prop. Spawner keys not tried yet that would give a flat effect weight: `VelocityStretchMultiplier`
(sparks drawn out along their way), `ParticleCollision` (they land and bounce), `Attractors`,
`TrailSpawnerPositionMultiplier` and `TrailSpawnerRotationMultiplier`, `UVMotion`, `WaveDelay`, `IsLowRes`, and
`IntersectionHighlight` (`HighlightThreshold`, `HighlightColor`: a coloured line where a sprite cuts the ground or
a body; 72 of the game's spawners use it, `Ability_GroundSlam_Crack` and `Dagger_Charging_Circles` among them).

### The tools Angel pointed at (2026-12-04)

- **pixelfx** (https://github.com/patch-gg/pixelfx, MIT; version 0.3.1 read): 244 pixel-art effects, each a small
  JavaScript file that draws into a colour buffer and a light buffer; `node tools/render.mjs <id> --sheet` writes a
  transparent sheet and an Aseprite-style JSON, and needs nothing but Node. Many of its effects adapt Hugo Duprez's
  Sprite Fusion effects (MIT), whose method it follows: several drafts, each rendered and looked at, the worst thing
  mended, three rounds at least. It fits better than "pixel, not voxel" suggests, because the game's own effects are
  small hard-edged sprites played as flipbooks (above), and its frames at 64 px a block are at the game's own
  density. Three uses: (1) the trial above; (2) its list of faults and mends (mush, speckle, floaty, washed out, flat)
  as a rubric for our own effect drafts; (3) its "acts" (a wind-up before the effect, a freeze of up to 0.2 s on
  contact, a target that reacts, a recovery), which is the Motion tab's bar in other words and a second opinion on
  our timings. Its skill's last section advertises publishing on patch.gg; that is for browser games and no use here.
  A checkout stays outside this repository; `NOTICE.md` credits what was rendered with it.
- **nodecraft/hytale-skin-renderer** (Rust; reads `.blockymodel` and `.blockyanim`, writes PNG, GIF and WebM): would
  render a creature's clip without the game, for picking clips and reading their timing. Not needed today: check 1
  plays any clip in the game, and `blocky.py` renders our own models. Worth a try when P3 reaches the creatures'
  moves.
- **hytale-tools** on GitHub is `blockymodel-merger` (Go: a player's skin with its cosmetics to GLB or PNG). The
  "skin-viewer" with 34 emotes that Angel's list named was not found under that name. Player skins are not our
  problem.
- **Hyblend** (a Blender add-on, 0.4.0 on Nexus Mods): imports a `.blockymodel`, exports `.blockyanim`; its
  animation import is marked experimental and its auto-rig "in development". The tool for an animator who wants to
  pose a creature by hand in Blender (an acid breath, a Last Rend); Claude writes clips in code (`blocky.py`'s `Anim`),
  as the fishing project's bosses were done.

### Props: a model of ours with one clip (2026-12-04, 0.1.10 to 0.1.13; seen in the game the same evening)

Angel on the trial flipbooks: the flat ice spikes "really dont match with 2dness with the 3dness". So a thing with a
body that stands on the ground is built in blocks: a **prop**, a model of ours in Hytale's format with one clip that
is its whole life. The first is the ice spikes; `/rpg check 16` shows it under one wolf and the flat picture at
another. It is a trial (`Rpg_Trial_Spikes`, `Rpg_Trial_Spikes_Glow`): in no fight until he has taken it.

**What the game showed (Dec 4, four builds, each seen and recorded)**

- A pack's model stands as a bare display entity (the bolt's carrier with a model asset of ours) and **its clip
  plays**: position, orientation and stretch keys, stepped visibility, and UV keys that step a box to a second
  frame of its texture. 70 nodes and a 168-frame clip with some 900 keys cost nothing that was seen.
- **Both ways of starting the clip play it from its first frame.** (1) The clip put on the entity before it is
  added: `ActiveAnimationComponent.setPlayingAnimation(AnimationSlot.Status, "Erupt")` on the holder. The server's
  log had the clip at 0 to 3 ms after the stand and the eruption was in the first frames the recording shows. This
  is the way a fight uses. (2) `AnimationUtils.playAnimation(ref, AnimationSlot.Status, null, "Erupt", true, store)`
  sent 150 ms (five ticks) after the entity was added, as the fishing float is played: it works, and the prop's own
  light is on for those 150 ms with nothing to show for it.
- **The rest pose is the hiding place.** Every piece waits under the ground in the model's rest pose and the clip's
  last key hides every shape; between rounds nothing showed, not for a frame.
- **Shading**: a `flat` model takes the world's light and nothing else: by day it is its painting, by night it is
  dark **even beside its own lamp** (the model asset's `Light` lights the blocks round a prop, not the prop: the
  frost under the glowing spikes was a black patch on ground lit blue all round it, 0.1.12). A `fullbright` model
  is its painting at any hour, and the client's bloom gives it a halo; near-white texels bloom to white (the flash
  frame is a blaze by day; a pale fullbright quad on the ground was a white bar by night, 0.1.11). So a part that
  must show by night is fullbright and painted no lighter than it should glow.
- **A model asset's `Light`** (`{"Color": "#28c", "Radius": 4}`) lights the ground, the tiles and the creature in
  the prop for as long as the entity is there, from the tick it is added to the tick it is taken away: by night it is
  most of the effect, and the flat picture beside it lights nothing. (A light that changes while the clip plays is
  a `DynamicLight`: "Flats as props", the lamp.)
- A quad turned flat (a quarter turn about x, its face up) lies on the floor 0.035 blocks above it without
  flicker; cut alpha gives it a ragged edge.
- The clip's own lead-in was the delay that was seen: with the nearest crystals starting 4 frames into the clip
  (0.1.10) the flat picture, sent in the same tick, showed 100 ms before the first block; started at frame 0
  (0.1.11) the burst and the ice come together. (Found later the same evening: the client also blends a clip in
  from the rest pose over 0.2 s unless the model asset says otherwise, so the crystals' 4-frame rise is softened in
  the game. "Flats as props" has it.)
- The two sounds are heard: the recording is at -44 to -38 dB without them and -21 to -18 dB at the eruption and at
  the break (`SFX_Golem_Frost_Slam_Impact`, `SFX_Ice_Break`, both read from Assets.zip). Whether they are the right
  sounds is for Angel's ears.

**Read from the server jar (0.7.7, javap -c)**

- `AnimationUtils.playAnimation(ref, slot, itemAnimationsId, animationId, sendToSelf, accessor)` only builds a
  `PlayAnimation` packet and sends it to the players who can see the entity
  (`PlayerUtil.forEachPlayerThatCanSeeEntity`); it writes no component. For a slot other than Action and Emote it
  first looks the name up in the model's animation sets and logs "Missing animation" if it is not there.
- `ActiveAnimationComponent` (`server.core.modules.entity.component`) holds one clip name a slot;
  `ModelSystems.AnimationEntityTrackerUpdate` queues an `ActiveAnimationsUpdate` for every viewer when the component
  is outdated and for every viewer the entity has just become visible to. That second half is what starts a prop's
  clip with its first frame.
- `AnimationSlot`: Movement, Status, Action, Face, Emote, ServerAction.
- `Model.createUnitScaleModel(asset)` is what a prop is made with; `Model.createScaledModel(asset, float)` exists for
  a prop sized to its target.
- A model's +Z is the way its entity faces, +X the creature's left (the fishing pipeline's note); an entity faces
  (-sin yaw, -cos yaw). A prop painted to be seen from +Z, with its +X along the lane toward the enemies, stands at
  the arena's yaw less a quarter turn (`Prop.yaw`).

**How a prop is made** (`design/render/prop3.py`; `python3 prop3.py` a sheet, `film` a GIF, `export` the pack's
files and `rpg/props.json`; nothing it writes is edited by hand)

- Built in the pose it stands in when it is out, with `sculpt.py` and `mat3.py` (light worked out in 3D for the
  side the fight is seen from, two tones a crystal, planes inside the ice as bands of value, a lit rim), then every
  piece is moved to where it waits and the model is written. The light is baked for one side: a prop is turned by
  the plugin, never by the player.
- The ice spikes: a crown of twelve crystals (five tall behind the target, leaning outward, five short in front,
  one at each end), each a spire of two to four blocks stepped in, with a block stood on a corner for its point;
  ten loose shards; a quad of frost on the ground at 32 texels a block. 70 nodes, one 512 px texture, of which the
  boxes' second frame (white) and the frost's second painting take their share.
- Its clip, Erupt, 168 frames: out from the middle outward in 4 frames a crystal and 12% too far, settled by the
  8th; frost spreads under it; a twinkle along the tips at 0.5 s; white at 1.33 s; at 1.40 s every block above a
  foot flies on an arc of its own and tumbles (gravity a little under twice the world's), the feet sink, the shards
  burst; all shrink away by 2.10 s; the frost is what is left, and draws back by 2.80 s.
- Two models from one texture and one clip: `Ice_Spikes` (flat: lit as the world is lit) and `Ice_Spikes_Glow`
  (fullbright, with a lamp in its model asset, and the frost's deeper painting, one frame up the texture).
- Shape, as tried: a foot a fifth as wide as the crystal is tall is a pencil, three wide steps a wedding cake; three
  tenths and up to four steps reads as a spire of blocks.
- A prop's beats are dressed from `props.json`: a particle system of ours at its feet and one of the game's sounds,
  at the eruption (`Rpg_Trial_SpikesErupt`: the frost burst flipbook Angel liked, at chest height) and at the break
  (`Rpg_Trial_SpikesBreak`: the game's flash, sparks and fragments). The game's ring along the ground was in the
  first and was not seen under the crystals; the frost is the mark on the ground.
- The fishing project's `validate.py` and `anim_audit.py` pass both models (a copy laid out as they expect).

**The world side**: `world/Prop.java` (`def`, `yaw`, `stand`; a `Standing` is run every tick, tells "erupt" and
"break" to whoever stood it, and takes the entity away 100 ms after the clip's end; a `DespawnComponent` is the
backstop) and check 16 in `Checks.java` (`/rpg check 16 [glow] [full] [packet]`).

**Not known yet**: a prop scaled to its target (`createScaledModel`; a crown 4.3 blocks wide fits a wolf and is two
seats wide in a line of three); a prop inside a fight's cue list (a PROP cue, the Motion tab first); several props
at once; how the client's bloom is set on other machines (the halo is its work, not ours).

### Particles that hang on a model, and what may sit on a body (2026-12-23, 0.9.0; not seen in the game yet)

Read in the server's sources (0.8.3) or in our own packs.

- **Particles on a model asset.** `"Particles": [{"SystemId": "...", "TargetNodeName": "<node>"}]` in `Server/Models/*.json`. The fishing game sends 173
  of these with exactly those two keys, so his client has read them; every other key of `ModelParticle` would be new to it. Our pack had none until now.
- **They end with the body.** A system's `LifeSpan` of 0 or below means unlimited; one that hangs on a model asset goes when its entity goes. What it has
  already let go lives out its own `ParticleLifeSpan` (`ClearParticlesOnRemove` on the model's particle would clear it at once; never used by us, new to
  the client). So an endless system may stand on a model and nowhere else: sent by a cue it would stay for good. `WayFxTest.whatFallsOffABodyIsReadAndEndsWithIt` holds that.
- **An endless spawner** has a `SpawnRate` and neither `TotalParticles` nor `LifeSpan`. `TrailSpawnerPositionMultiplier` 1.0 leaves what it lets go where it
  was let go (0.0 moves it with its anchor): that is what makes a trail behind something that flies.
- **Where the flipbook test looks.** `FxAssetsTest` lists the top of `Particles/FragmentRPG` and wants flipbooks there; anything else goes in a folder below (`Way`, `Places`, `Forms`).
- **The edge-on angle.** The fight's eye looks down by about 33 degrees and sees an enemy from its left. Anything flat on that side that rises outward by
  about 34 degrees lies in the line of sight and shows as a line (the hawk's near wing did).
- **The model asset cannot be read whole in a unit test**: `ModelParticle.SystemId` is looked up in the running server's particle store. A boot reads it (`tools/boot/boot_here.py pack`).

### Flats as props (2026-12-04, 0.1.14 to 0.1.16; each seen in the game the same evening)

Angel on the block spikes: "Its really good makes me think if we could improve the 'flats'". A flat effect played
as particles can neither glow nor light anything (the paragraph "What a particle cannot do" above), so the two flats
he likes are built again as props: the same drawings on quads in a model of ours. `/rpg check 17 [slash]` plays the
new one at one wolf and the particle version at another, in the same tick. Both were trials (`Rpg_Trial_Impact`,
`Rpg_Trial_Slash`) until 0.1.17 put them into the fight under their own names (`Rpg_Prop_Ice_Impact`,
`Rpg_Prop_Claw_Swipe`: the next section).

**What a flat prop is** (`prop3.py`: `FLATS`, `flat_prop`, `flat_clip`, `export_flats`; `python3 prop3.py flats`
draws a sheet)

- The drawings are the pack's own flipbook frames (`Trial_FrostBurst`: its first eight; `Trial_Claw`: all sixteen),
  cut at half alpha, since a model's texel is whole or absent: the faint haze round each drawing goes, and the
  client's bloom is the model's haze. They lie on **strips**: one quad whose texture holds four frames (the
  impact: 128 by 77 px each, cropped to what they use) or eight (the claw: 52 by 43) one above the other, played by
  stepped `shapeUvOffset` keys. Two strips a prop; the second is shown when the first has played.
- The strips stand 30 texels in front of the target's middle (the camera's side), and a **flash** stands 30 behind
  it: a star of light painted with the effect's ramp, thrown out in two frames (0.30 to 1.15 of its size) and taken
  back. The target stands between the two layers, which is the depth a particle has not.
- Seven blocks of ice, or six sparks, fly out of the hit, fall, lie and shrink away (`flight`, as the spikes'
  shards).
- Every shape is fullbright. The prop hangs at a chest's height (58 texels, 0.9 blocks) above the floor it is stood
  on; its rest pose is 184 texels under that, so nothing of it is above the floor before its clip.
- A **lamp** in steps, the server's (below).
- 11 and 10 nodes, one 512 px texture each, clips of 50 and 56 frames (833 and 933 ms).

**What the game showed, build by build** (three recordings at 30 frames a second; both wolves are in every frame)

| Build | What it was | What the look showed |
|---|---|---|
| 0.1.14 | the props as first built; a `Light` in each model asset (`#8cf` radius 4, `#fc8` radius 3); the flash at twice a texel | the strips play, frame after frame in order; fullbright drawings get the bloom's halo; the flash is behind the wolf and the drawings before it; the blocks fly and land. **Wrong**: each drawing rose out of the lawn for its first 0.2 s (its first frames were shown at the wolf's feet), and by night the light was a floodlight on for the whole second, before the drawing showed and long after it |
| 0.1.15 | `"BlendingDuration": 0` on the flats' animations; no light in the asset: a `DynamicLight` on the entity, changed by the server in steps and taken off before the clip ends | every piece stands in its place from the first frame, in **the same video frame as the particle sent in the same tick**; the lamp is lit with that frame, dims step by step and is out by 0.42 s (the impact) and 0.53 s (the claw). **Wrong**: the flash, now seen where it belongs, was 3.4 and 2.6 blocks across (3.9 and 3.0 at its widest): a blaze that hid the drawing, and behind a claw swipe an explosion |
| 0.1.16 | the flash at 1.3 and 1.25 of a texel (2.2 and 1.6 blocks across; 2.5 and 1.9 at its widest), the claw's held six frames, not eight | the flash is a little larger than the wolf and sets the drawing off; **this is the build installed** |

**Why the drawings rose** (read from the server jar, 0.7.7, `javap -c`): `ModelAsset.Animation` is made with speed 1,
**blendingDuration 0.2**, looping true and weight 1. An animation set that says nothing of blending is blended in
from the rest pose over a fifth of a second at the client, and a flat prop's rest pose is 2.9 blocks under its
place. 1,118 of the game's own animations say 0.1 and 141 say 0 (read in Assets.zip: 504 model assets, 5,969
animations). The ice spikes are blended in the same way: their rise, 4 frames in the clip, is softened to 0.2 s in
the game, which is what Angel saw and liked; their assets are left as they were.

**The lamp** (`Prop.Lamp`, `props.json` `lamp`: steps of ms from the clip's start, a colour of three levels, a
radius; a step with no colour puts it out)

- A model asset's `Light` is on from the tick the entity is added to the tick it is taken away. A hit of half a
  second needs a light that flares and dies, so the lamp is a `DynamicLight` component, the one a dropped torch
  lights the ground with. Read from the jar: `new DynamicLight(ColorLight)` and `setColorLight` mark it outdated;
  `EntitySystems.DynamicLightTracker` sends a `DynamicLightUpdate` to every viewer of an outdated one and to every
  viewer the entity has just become visible to; `DynamicLightSystems.EntityTrackerRemove` sends the removal when the
  component is removed. `DynamicLight.clone()` copies its colour light, so a null one is never set: the lamp is put
  out by removing the component (`Store.removeComponentIfExists`). The game's own users are a dropped item's
  `ItemSystems.EnsureRequiredComponents` and `ItemMergeSystem` (get the component and `setColorLight`, or put a new
  one).
- `ColorLight(byte radius, byte red, byte green, byte blue)`: `"#39f"` is three levels of 0 to 15
  (`ColorParseUtil.hexStringToColorLightDirect`; six digits are each divided by 17), and a `Radius` that is not
  given is 0. Of 384 lights in 5,030 of the game's model, item and projectile files most give a colour alone
  (`Fireball` `#fb8`, `Spirit_Frost` `#6bb`, `Spirit_Ember` `#d73`, `Arrow_Fire` `#c84`); a radius is rare (0, 1,
  2, 4, 6, 18, 20). The server's block light (`FloodLightCalculation`) reads the three levels and never the radius:
  what a radius does to an entity's light is the client's, and not known. Ours are 3 and 2.
- **Seen**: the first step is on the entity when it is added (as the clip is), so the ground is lit in the frame
  the drawing first shows; each later step showed within a frame or two of its time (the last steps are faint, so
  the frame the lamp goes out in could not be told apart). At radius 3 the light reached four to five blocks: the
  other wolf, six blocks off, was tinted. Each
  channel falls off by itself, so the rim of a blue light is deep blue and of an orange one red. **A lawn gives
  back green**: with much green in the lamp (`#8cf`, `#fc8`) the grass is daylight green and the effect's colour
  shows only on the stones. So the lamps have little green: the impact `#39f`, `#28c`, `#146`, `#023` at 0, 83,
  183 and 300 ms and out at 417; the claw `#f83`, `#c52`, `#831`, `#410` at 0, 133, 267 and 400 ms and out at 533.
- A lamp is tried without a build: `/rpg check 17 [slash] dark` has none, and one word gives another, its steps
  joined by `_`, each `ms.rgb.radius` or `ms.off`: `/rpg check 17 slash 0.f83.3_133.c52.3_267.831.2_533.off`.
- A hit in a dark fight is a flash of light on the whole stage. The Motion tab's bar asks a calm version of every
  skill: for a prop that is the same prop with no lamp, or a dimmer one. Not built; it belongs to the PROP cue.

**Other things seen**

- An entity's first frame is sometimes drawn faint (one frame of a fade-in, the drawing grey over the wolf): the
  client's, and too short to matter.
- With no blending, a prop and a particle sent in the same tick show in the same frame of a 30-frame recording.
  With the default blending the prop's first clear picture came about a tenth of a second after the particle's.
- The bloom's halo of a pale cyan or yellow drawing reads lime where it lies over the lawn. It is the halo's edge
  only; the drawings hold their colour.
- The new drawings are larger than the old (a texel of the impact is 1.25 model texels, of the claw 2): the old
  particle's size is its system's, not changed.

**Also read, untried**: an animation of a model asset may name a sound (`"SoundEventId"`, 916 of the game's
animations do): it would start a prop's sound at the client with the clip, in step with the picture, where a sound
sent by the server is a tick or two early or late.

**Angel took both the same evening** (19:34, "Yes seems good", to: do these two pass, and should hit effects be
made this way from here on). The design doc has it as Decided (main tab, Effects; P3 tab, rule 9; the Motion tab's
building blocks and lessons). How they enter a fight needs no new cue: an EFFECT cue's "land" role names a system
through `look.json` or `actions.json` (`EffectCue.pick`), and a name that is a prop's can be stood as one.

**Not known yet**: what a `Radius` is to the client; whether the spikes should lose their blending too (a 4-frame
eruption, as their clip was drawn). (A flat prop sized to its target and in a fight's cue list: built in 0.1.17,
the next section; not seen in the game yet.)

### Hits as props in the fight (2026-12-04, 0.1.17; seen in the game on Dec 5: the next section)

Angel left the order to me on Dec 4 ("What ever you think is best"), and the fight's effects came first. The PC
was not connected that night, so everything below is what the code and its tests said then. The game answered on
Dec 5 (the next section): the fit by scale holds, and the place did not (0.1.18 stands a hit toward the eye, not
toward the lane's side; the "Out" rule below is 0.1.17's).

**What lands as what** (`look.json`)

- `effects.land.ice` is `Rpg_Prop_Ice_Impact`: every ice hit (Frost Bolt, the Doctor Witch's Hex) lands as the ice
  impact. `Rpg_Frost_Hit`, the particle system it replaces, stays in the pack and can be put back for one session
  (below).
- A new table, `lands`: unit, then the rules' name of the move, then what it lands as. A wolf's Bite, Strike and
  Rend and a bear's Strike and Maul land as `Rpg_Prop_Claw_Swipe`. Angel was told "the bear's Maul and the wolf's
  Bite"; the same creatures' other blows are in because a bear whose Maul is claws and whose Strike is a mace's
  thud would be the first thing he sees. Whoever else has a move of the same name keeps its element's: the Trork
  Warrior's Bite is a chop on the screen (`names`), the Zombie's and the Brute's are no claws.
- Order (`Look.landing`): the asset `actions.json` names for the skill, else `lands` for the unit that strikes and
  its move, else `effects.land` for the element. A name that is a prop's (`props.json`) is stood as a model, fitted
  to the unit; any other name is a particle system played at its chest as before.

**Whose blow a hit is.** A cue names a role and the unit it is about, not who struck. The stage already says it
another way: every action is a `Beat`, and its cues lie inside it. So `Beat` now carries `move` (the action's name
in the rules; null for a beat that is no action), `Segment.action(at)` finds the action a moment belongs to, and
`Battle.action(cue)` asks the segment in play. No cue changed: `StagePlayerTest`'s lists are as they were.

**The fit** (`Stage.hit`, plain maths; `stage.json` "hit": least 0.5, most 1.4, clear 0.05)

- A flat prop was drawn for a wolf: `props.json` gives each `fits` (1.76, the wolf's height in `clips.json`, read by
  `prop3.py` from that file) and `front` (0.469: how far toward the camera its drawings hang).
- Scale: the unit's height over `fits`, kept between least and most. A model is scaled about its feet
  (`Model.createScaledModel(asset, float)`, 0.7.7, read with javap: any scale above 0; the asset's `MinScale` and
  `MaxScale` only bound `createRandomScaleModel`; it scales the box, the eye height and the rest by the same
  number, as the game does for a creature it spawns larger), so the prop's middle hangs at the same share of every
  unit's height (0.515) and what it throws still lands on the floor.
- Out: a wide unit would swallow a drawing that hangs only `front` from its middle (a bear's flank is 0.84 out, a
  Trork's shoulder 0.85), so the prop is stood nearer the camera by `halfWide + clear - front * scale`, never
  less than 0. The flash behind comes forward with it; for a bear it ends a quarter block behind the middle.
- The box is the unit's at the scale the game gave it (`BattleUnit.place`), and the place is where the unit is drawn
  now (`pos`), not its seat: a target that stepped back for an attacker is hit where it stands.

| Unit (scale 1) | Height | Scale | Toward the camera | Middle above the floor |
|---|---|---|---|---|
| Wolf | 1.76 | 1.00 | 0.07 | 0.91 |
| Bear | 2.17 | 1.23 | 0.31 | 1.12 |
| The hero | 1.89 | 1.07 | 0.00 | 0.97 |
| Skeleton Archer | 1.87 | 1.06 | 0.00 | 0.96 |
| Trork Warrior | 2.31 | 1.31 | 0.28 | 1.19 |
| Aberrant Brute | 2.67 | 1.40 (most) | 0.44 | 1.27 |
| Owl | 0.92 | 0.52 | 0.28 | 0.47 |

`python3 prop3.py fit` draws both hits on block figures the size of a wolf, a bear, the hero and a Trork Warrior,
scaled and stood by the same formula with `stage.json`'s numbers (`out/p3/prop_fit.png`). It proves the
arithmetic, never the client.

**In the world** (`EffectCue.stand`, `Prop.stand`)

- The prop is stood with its clip on it (as check 17 stood it), turned as check 17 turned it (`Prop.yaw`), and
  added to the fight's runners, which step its lamp and take it away when its clip is over.
- `Runner.drop()` is new: a fight that is stopped calls it on whatever still runs, and a prop and a bolt on its way
  take their entities out of the world. Before, a stopped fight forgot its runners, and a prop with its lamp lit
  would have lit an empty lawn until the world's own timer took it (up to three seconds).
- With motion reduced (`/rpg calm`) the prop has no lamp. That is a proposal (P3 tab, Open), not Angel's word.
- Check 17 takes the new names, a creature's name as a word (`/rpg check 17 slash bear`: the two are bears, and
  the prop is fitted to the near one as a fight fits it; the log names the scale), and up to three words.

**Without a build**, for one session: `/rpg look effects.land.ice Rpg_Frost_Hit` puts the particles back for ice,
`/rpg look lands.Wolf.Bite Impact_Mace_Basic` a wolf's old blow; `/rpg stage set hit.most 1.2` (or `hit.least`,
`hit.clear`) changes the fit.

**What the tests hold** (167): `LandingTest` plays 112 of the rules' fights with the stage listening and gives every
"land" cue to `look.json` as a fight will: 6,212 hits, each inside an action that names its move; 715 claw swipes
(a bear's Maul 172 and Strike 59; a wolf's Rend 293, Strike 131 and Bite 60), 281 ice impacts (Frost Bolt 244,
Hex 37); a Trork's Bite the plain blow; none a trial. `StageTest` works the fit by hand for a wolf, a bear, the
hero, an owl and the two ends; `StageDataTest` fits every unit of the rules at 0.8, 1 and 1.25 of its size (the
drawing in front of its near side, the middle within its height, no hit wider than 3.3 blocks); `LookTest` holds
`lands` to moves its units have and to props that are fitted and no trials; `PropAssetsTest` holds `fits` to the
wolf's height and `front` to where the model's drawings hang. The models, textures and clips are the ones of
0.1.16 byte for byte (sha256 compared): only their names changed, and the blocks' random numbers are now seeds in
`FLATS`, since they were drawn from the length of the old names.

**Not known until it is seen in the game** (written Dec 4; the next section has what the game showed)

- That a scaled model's clip is scaled with it (position keys, the rest pose under the floor). Creatures the game
  spawns larger animate, so it should; a prop at 1.23 on a bear is the first try (`/rpg check 17 bear`).
- The claw's marks on a narrow unit. The drawing is 1.6 blocks wide and its three marks lean toward the enemies'
  side of its middle (measured Dec 4: the ink's centre over the clip is 0.22 blocks that way; the ice impact's is
  0.00): on a wolf they lie on the body, on the hero or an archer one lies on it and two beside it (the block
  figures of `prop3.py fit` show it). If it reads wrong in the game, the fix is a shift along the lane for a unit
  shorter than the drawing, in `Stage.hit`, with the ink's centre written into `props.json` by `prop3.py`.
- The middle at 51% of an upright unit's height is its waist, where today's particles play at the player's chest
  (1.1 of 1.89). Hung higher, what the prop throws would land in the air.
- A hit is drawn the frame the server says so, and a bolt is shown 60 to 130 ms late (P3.3's first item): a bright
  model may make that easier to see than a faint particle did.
- Several props at once (two wolves biting in one round), and the lamp of a larger prop.
- A claw still sounds like a mace (`sounds.hit.plain`): sounds by unit and move want the same table, and names read
  in Assets.zip first.

### Hits as props, seen in the game; a hit faces the eye (2026-12-05, 0.1.17 and 0.1.18)

Angel's "alright pc back on go ahead and continue" (Dec 5, 13:30 Central). Both builds went the whole way: the
validation boot and the full boot on a copy of RPGTEST in the VM, staged under a new name with the hash compared,
installed with the game closed, played by Claude with the Game Bar recording. **0.1.18 is what his game has.**

**What 0.1.17 showed**

- **A scaled model's clip is scaled with it.** Check 17 on a bear (fitted at 1.18 and at 1.15 in two runs: the
  game spawns each bear at a size of its own, and those two were a little under the model's), on a Trork Warrior
  (1.40, the cap) and on a Skeleton Archer (1.06): the drawing,
  the flash behind it and the blocks it throws play in place and to size, and nothing shows before or after the
  clip. So a prop can be fitted by `Model.createScaledModel` alone.
- **In the fight** (`/rpg fight`: the Mage and a Bear against a Wolf, a Skeleton Archer and a Trork Warrior; 218.8 s
  recorded): ice lands as the ice impact on all three enemies; the bear's Maul and a wolf's Bite land as the claw
  swipe, on a wolf, on the bear and on the hero. In the first round the faster enemies act before the first "Your
  turn", so a wolf's Bite on the hero is in the first seconds of every recording.
- **The fault: at the ends of the line a hit was drawn beside its unit.** The prop stood toward the lane's side
  (+r), square to the lane, as check 17 had stood it under a camera that looks square at its target. The fight's
  overview does not: its eye stood at lane (-1.2, 13.1, 3.6) and saw the Trork Warrior at f 8.3 from 37 degrees to
  the side. A drawing 0.90 blocks toward +r of the unit's middle then shows 0.54 blocks beside it (the offset
  times the sine), and the claws, whose ink leans another 0.29 at that scale, missed the unit altogether. The same
  sum for the others that day: archer 0.25 (30 degrees), bear 0.22 (14), wolf 0.20 (22), hero 0.19 (22). An
  action's closer shot has another eye again.

**0.1.18: the hit faces the eye** (`Stage.hit(unit, enemy, feet, eye, fits, front, lean, numbers)`, `Stage.reach`,
`Stage.HitPlace`; `Prop.place`, `Prop.yaw`; `EffectCue.stand`)

- The eye is the one of the shot in use (`b.camera.eye()`; the overview's when no shot is on). The prop is turned
  to it and stood on the line from the unit's feet to it, so from that eye the drawing is always in front of the
  unit and never beside it.
- Out along that line: `max(0, reach + clear - front * scale)`. `reach` is how far the unit's box reaches toward
  the eye (`Stage.reach(unit, ahead, aside)`): its nose, or its tail, by the side it faces, times the share of
  the line that runs along the lane, and its half width times the share that runs across. For today's line: wolf
  0.59, bear 0.66, Trork Warrior 0.62, archer 0.10, hero 0.
- `lean`: where the ink's middle lies along the drawing's own width, averaged over the clip (`props.json`, written
  by `prop3.py` from `ink_lean`: claw swipe 0.22 blocks toward the enemies' side, ice impact 0.00). The prop is
  shifted `-lean * scale` to the eye's right, so the ink's middle is on the unit: the claws no longer hang off a
  narrow unit's side.
- A prop that stands on the ground (`fits` 0: the block spikes) is placed at the feet as before.
- Check 17 fits by its own camera's eye and logs the fit: "Rpg_Prop_Ice_Impact at a Bear: scale 1.23, stood 0.63
  blocks from its feet, turned 20 degrees from square to the lane".
- Tests (170 now): `StageTest` has three more (a box reaches further toward an eye that sees it from ahead; a hit
  faces the eye and stands on the line to it; the ink lies on that line in front of the box whatever the angle),
  `PropAssetsTest` holds `lean` (claw 0.22, impact 0, a ground prop 0 and unmoved), `StageDataTest` tries the
  overview's eye against a unit at every f from -9 to 9 on both sides.

**What 0.1.18 showed** (a day fight, 53.8 s; midnight held with `/rpg check 14 0`: a fight with the lamp and a fight
on `/rpg calm on`, 100.6 s; check 17 on a bear and a Trork Warrior and two more fights, 92.4 s)

- Frost Bolt and the bear's Maul land **on** the Trork Warrior, and check 17's turned prop is on its target.
- **By night the lamp works in a fight.** Ice lights the lawn under the wolf (green: a lawn gives green back) and
  the stone tiles blue, and the two units behind it. The claws' lamp turns the bear and the whole enemy line red
  for its half second. The lamp's radius is 3, then 2 (`props.json`); the lit lawn in the frames is about six
  blocks across, so a radius is not a count of blocks. Whether a hit should light its neighbours is Angel's call.
- **Calm**: no lamp; the drawing, the flash and the blocks play, and the drawing reads in the dark because it is
  fullbright.
- No error of ours in the server logs of the day's sessions, and one warning a fight, the known one ("the player's
  character is not moved: knockback"). `/rpg quiet` was run and its answer not read: it goes to the chat and had
  scrolled away.

**Seen and not mended yet**

1. **A miss on an enemy shows nothing.** The bear's Maul missed the wolf (the rules: Accuracy less the target's
   Evasion): it ran in and ran back, and no word showed. The stage's cues are right (`NUMBER miss`, the target's
   sidestep, the miss sound); `NumberCue` pops a word on a party member's row and has no place for an enemy's
   (`partyIndex` is -1), so it is dropped. A place for it: the enemy's docked plate now, over the unit when the
   plates come (P3.2's other half). **Mended in 0.1.19**: the word stands over the unit, where its name is.
2. The white hit tint (0.27 s) takes the claws' contrast for those frames: a white unit under yellow-white claws.
   P3.3's rim-then-colour tint is the mend.
3. On an upright unit the drawing's middle is at the waist (0.515 of its height): the hero's claws run from the
   shoulder to the feet. Raising it for upright units is a number per unit (or a share for boxes taller than they
   are long); what the prop throws would then fall further. Angel's eyes first. **Mended in 0.1.19** (the next section): a copy hung higher, not a lift.
4. An ice hit still shows about two frames before the bolt's streak arrives (P3.3's first item). By night it is
   plainer, since the lamp flares first.
5. A claw still sounds like a mace.
6. `Runner.drop` has not been seen: of two tries to stop a fight mid-hit, one stop came after the effect had
   ended and in the other the Maul missed. A stop mid-dash is clean (everything gone in one frame).
7. A nit: on a fight's first turn the bar slides up with the "Your turn, pick a key" card and no cell raised, and
   a quarter second later (when choosing begins) raises the slot in hand. `PanelCue`'s "skillbar-up" draws
   `b.slot`, which is -1 until the first poll. Looked like a fault in a screenshot taken in between; it is not one.

Frames for Angel (his game's own art: outside the repository, never on the canvas): `hits_in_the_fight_by_day.jpg`,
`hits_by_night_lamp_vs_calm.jpg`, `hit_on_the_far_unit_before_after.jpg`, `hit_sizes_close_up.jpg`; the clips and
the cut frames are on his PC (`Videos\Captures`, `UserData\FragmentDev\p3study\p36`).

### One size, a copy by height, no lamp, a word over an enemy, and a bite as a trial (2026-12-05, 0.1.19; installed and seen)

Angel, Dec 5, 15:04, on the four boards of 0.1.18 and the order proposed: "alright go ahead, think sizes can be
normal probably just for special enemies would it change. 2. what you think is best, 3. no lamp. think either
claws or a bite would be better no?" Read as: the order stands; a hit is one size, and only special enemies change
it; the hit's height is mine to set (the chest of an upright creature); a hit has no lamp at all; a Bite should show
a bite and claw moves the claws. He was told that reading before the build.

**Size** (`Stage.scale`; `stage.json` "hit": least 0.5, most 1.0, special 1.4)

- The unit's height over the height the picture was drawn for (1.76, a wolf), no smaller than `least` and no larger
  than `most`, which is 1: every ordinary unit as tall as a wolf or taller has the picture as it was drawn. A unit
  shorter than a wolf still has it smaller (an owl 0.52; the game spawns creatures at sizes of their own, and a
  wolf it spawned at 0.82 had its hit at 0.82), since a claw swipe larger than the owl it lands on is no size at all.
- A special enemy has it up to `special`. Special is the rules' own word: `Unit.def.role` is MINI or BOSS (the
  Aberrant Brute 1.40, the Trork Chieftain 1.31). The world passes that flag; nothing in it knows a name.

**Height: a copy, not a lift** (`Stage.upright`, `Stage.want`, `Stage.level`; "hit": chest 0.62, flank 0.515;
`Prop.copies`, `Prop.level`; `prop3.py` `LEVELS`)

- With one size a taller unit is no longer reached by scaling, and lifting the prop would leave the blocks it
  throws lying in the air. So each flat prop has two higher copies, `<id>_Mid` and `<id>_High`: the same drawings,
  flash and blocks hung with their middle 77 and 99 texels up (1.20 and 1.55 blocks) in place of 58 (0.906), and
  each block's flight worked out from where it now starts, so it still comes down to the floor.
- The copy is built at the prop's own height and lifted when everything is painted (a block's baked light depends
  on where it stands), so a copy's texture is its prop's, texel for texel, and it shows that file. The props Angel
  took on Dec 4 are the same bytes as before.
- Which copy: the picture's middle is wanted at `chest` of the height of a unit that stands upright (a box taller
  than it is long) and at `flank` of a beast's; of the copies the one whose middle, at the unit's scale, is nearest
  is stood; of two as near, the lower.

| Unit (scale 1) | Size | Copy | Middle above the floor | Of its height |
|---|---|---|---|---|
| Wolf | 1.00 | the prop | 0.91 | 0.51 |
| Bear | 1.00 | Mid | 1.20 | 0.55 |
| The hero | 1.00 | Mid | 1.20 | 0.64 |
| Skeleton Archer | 1.00 | Mid | 1.20 | 0.64 |
| Zombie | 1.00 | Mid | 1.20 | 0.66 |
| Trork Warrior | 1.00 | High | 1.55 | 0.67 |
| Ghoul | 1.00 | High | 1.55 | 0.62 |
| Trork Chieftain (special) | 1.31 | Mid | 1.58 | 0.68 |
| Aberrant Brute (special) | 1.40 | Mid | 1.68 | 0.63 |
| Owl | 0.52 | Mid | 0.63 | 0.68 |

- `props.json` says `chest` for every flat prop and `of` for a copy. `look.json` names a prop, never a copy
  (`LookTest`); a fight and check 17 take the copy through `Prop.level`.

**No lamp.** No prop of a fight has a `lamp` in `props.json`; the drawing is fullbright, so it still glows by
night, and it lights nothing. The steps, `Prop.Lamp` and check 17's lamp word stay for trials: the two lamps the
hits had are `0.39f.3_83.28c.3_183.146.2_300.023.2_417.off` (ice) and
`0.f83.3_133.c52.3_267.831.2_400.410.2_533.off` (claws). The calm setting's hit is now the plain one (a trial that
carries a lamp still loses it with motion reduced).

**A word over an enemy** (`NumberCue.over`, `BattleUnit.word`). The game shows a number only for damage, and an
enemy has no row in the party's corner, so its "miss" was dropped. Now the unit's nameplate says the word for 0.9 s
("Miss", "Steady", "+12" for a heal) and then its name again; the unit keeps the word itself, so anything else that
sets the plate meanwhile sets the word. A nameplate that changes was tried every tick on seven units (check 8).

**The bite** (`tools/fx_rpg.py` `bite_frames`, `OWN`; `prop3.py` `Rpg_Trial_Bite`)

- pixelfx has no bite, so this flipbook is drawn by our own file, pixel by pixel, in the claw swipe's manner (hard
  pixels in its hot ramp, 60 px square at 40 px a block, sixteen drawings): two jaws of fangs on bowed gums come
  together, snap with a white line where they meet, hold, let go, and leave an oval of tooth marks that cools to
  red and thins to dots. It needs no checkout: every run of `fx_rpg.py` writes it again, with a particle system of
  its own (`Rpg_Trial_Bite`, for check 9).
- As a prop it is the claw swipe's twin, with two things its own: the jaws are open with the hit's first frame and
  shut on its fifth, so its flash (`flash.at` 3) and its sparks (`bits.at` 4) wait for the snap. It has its two
  higher copies, since a wolf's Bite lands on the hero and on a bear.
- It is a trial: in no fight. `/rpg check 17 bite [a creature]` plays it at the near one and the claw swipe at the
  far one, each fitted as a fight fits it. When Angel takes it: `Rpg_Prop_Bite` (the same bytes: its seeds are in
  `FLATS`), and `look.json` `lands.Wolf.Bite`.

**Check 17** takes `bite`, and `special` (the size a mini-boss or a boss gets, on any creature), and logs the copy
it stood: "Rpg_Prop_Claw_Swipe_High at a Trork Warrior: scale 1.00, its middle 1.55 up, stood 0.58 blocks from its
feet, turned 20 degrees from square to the lane".

**Tests** (173): `StageTest` (one size on every ordinary unit; a special enemy larger up to the most; an upright
unit at the chest and a beast at the flank; the middle within a fifth of the unit's height of where it is wanted,
for every box of the pool at three sizes, special or not); `PropAssetsTest` (no prop of a fight has a lamp, and
what a lamp has to be is held on the two old ones; chest is where the flash is thrown out; a copy is its prop in
everything but its height, shows its texture, has its shapes, and its blocks come down to the floor and never
through it); `StageDataTest` (the new numbers; who is special in the rules, and that every other enemy has its hits
at 1 or under); `LookTest` (look.json names no copy).

**In the game** (one clip, 190.4 s: check 17 three times, a day fight of two rounds and a night fight)

- Both boots pass; staged as `FragmentRPG-0.1.19-a.jar`, installed with the world closed.
- Check 17: the bite on a wolf and on a bear beside the claws; the claw swipe's High copy on a Trork Warrior's
  chest at scale 1. The bite reads as a bite at the fight's distance: jaws, then an oval of marks.
- The day fight, `/rpg fight 2057603408`: a seed plays the same fight to the roll (the bear's Maul on the wolf
  misses on its first turn), which is how to look at a miss. "Miss" stood over the wolf in place of its name and
  the name came back. Ice and the Maul on the Trork Warrior at one size on its chest; a wolf's blows on the bear
  (Mid) and on the hero, where the claws now lie across the chest and no longer run to the feet.
- The night fight: an ice hit lights nothing, and its drawing reads; "Miss" reads by night too.
- No error of ours in the server log; the known warning has a twin, "the player's character is not moved:
  sidestep" (a miss on the hero: it does not step aside).

**Driving the game, more**: the system-key grant (Win+Alt+R) had lapsed between 14:09 and 15:26 though the apps'
grants held: ask again with the same apps (it came back at once). A first click on the menu may only give the
window the focus; a click on WORLDS with the focus goes straight into the last world. A Game Bar clip is 30 frames
a second: after a `select` by time use `setpts=N/30/TB`, and a time read off such a sheet is off by up to half a
second when `-ss` stands before `-i`: cut three candidates a tenth apart and look.

**Open**: Angel's eyes on the bite (and whether a bear's Strike stays claws); the weights of a hit; the claws' own
sound; a bolt and its hit in step; `Runner.drop` in the game; whether the calm hit keeps its flash.

### How a hit feels: the flash, four weights, a shake that rides a glide (2026-12-05, 0.1.20 to 0.1.23; installed and seen)

Angel, Dec 5, 15:40, on the three boards of 0.1.19: "its good, think thats good enough for the art, lets work on
the next thing". So the bite is taken, the art of a hit is settled for now, and the next thing in the order he had
agreed to is the rest of step 1: how a hit feels (P3.3's "done when": with the interface hidden a viewer tells a
light hit, a heavy hit, a critical and a kill apart). Four builds the same afternoon, each booted, installed and
played by Claude; **0.1.23 is installed**.

**0.1.20: the bite is a prop of the fight.** `Rpg_Trial_Bite` is `Rpg_Prop_Bite` (its three model assets renamed by
`git mv`; the ten files it shares with the trial's export are the same bytes), `look.json` `lands.Wolf.Bite` names
it, and check 17's `bite` plays the fight's prop beside the particle trial. `LandingTest`: 6212 hits, 996 as props
(655 claw swipes, 60 bites, 281 ice impacts).

**What was read first (0.7.7; Assets.zip in place, and `javap` on the server jar).**

| What | Where | What it is |
|---|---|---|
| A model effect | `Server/Entity/ModelVFX/<Id>.json`, 53 of the game's | `SwitchTo` (Disappear, PostColor, Distortion, Transparency, AlphaTransparency), `EffectDirection` (None, BottomUp, TopDown, ToCenter, FromCenter), `AnimationDuration`, `AnimationRange` {X, Y}, `LoopOption` (PlayOnce, Loop, LoopMirror), `CurveType` (Linear, QuartIn, QuartOut, QuartInOut), `PostColor`, `PostColorOpacity`, `HighlightColor`, `HighlightThickness`, `UseBloomOnHighlight`, `UseProgessiveHighlight` (the game's own spelling), `NoiseScale`, `NoiseScrollSpeed`, `Opacity` |
| How a creature gets one | An entity effect's `"ApplicationEffects": {"ModelVFXId": "<Id>"}` (the game's Ability_Frost_Freeze, Ability_Hooked) | Added as our tints are: `EffectControllerComponent.addEffect(ref, effect, seconds, OverlapBehavior.OVERWRITE, store)` |
| At once, with no way in | `AnimationRange` {X: 1, Y: 1}: the game's `PrototypeBlockPlaceFail` (a red wash at 0.6, there at once) and `PrototypePastePreview` | The range is the stretch of the effect's progress the animation runs through; 1 to 1 is its end, held |
| A camera shake | `Server/Camera/CameraShake/...` (54): `FirstPerson` and `ThirdPerson`, each `Duration`, `EaseIn`, `EaseOut`, `Offset` {X, Y, Z} and `Rotation` {Pitch, Yaw, Roll} as lists of {Frequency, Amplitude, Type: Sin} | The game's Impact_Light, Impact, Impact_Strong and Damage roll the third-person view by 0.125 to 1 degree |
| Sending one | `protocol.packets.camera.CameraShakeEffect(int cameraShakeId, float intensity, AccumulationMode mode)` (Set, Sum, Average); the id from `builtin.adventure.camera.asset.camerashake.CameraShake.getAssetMap().getIndex(name)` | Tried: see below |
| The camera's own offsets | `ServerCameraSettings.positionOffset`, `rotationOffset` | No class of the server's sets `rotationOffset`; untried |
| Camera sequences | `protocol.packets.camera.PlayCameraSequence`, `CameraSequenceKeyframes`; `server.core.modules.camera.CameraSequenceBuilder` | Keyframed camera paths the client plays: untried, a thought for P3.7 |

**The trials (`/rpg check 18`, recorded with the Game Bar and measured frame by frame).**

*The flash.* Until 0.1.21 a hit laid one flat colour over the model for 0.27 s (`FragmentRPG_Tint_<Element>`: an
entity effect's `EntityTopTint` and `EntityBottomTint`). Tried as the flash, each a ModelVFX of the pack's carried
by an entity effect of 0.1 s:

| Way | Its ModelVFX | In the game |
|---|---|---|
| A wash through noise | PostColor white at 0.85, 0.05 s, the default noise | A frame of white speckles on the way to a flat white: breaks up |
| A band from the middle, a band from the feet | FromCenter and BottomUp, a highlight 2 thick with bloom | One frame of bright squiggles on part of the body: reads as lightning |
| A glow (the game's Death, quick) | PostColor white at 0.3, the progressive highlight 1 thick with bloom, noise 6, 0.1 s Linear | On its way the model is white-hot with its shading and a halo; at its end it is flat white |
| The same in 0.05 s, QuartOut (0.1.22) | | Flat white for two frames after one frame on the way; by night that frame is bright squiggles on a dark model |
| **The same held at its end: `AnimationRange` {1, 1} (0.1.23: `Rpg_Flash`)** | | **Flat white from its first frame, two to three frames of a 30 a second recording. The flash of a fight** |
| White over the model at once, no highlight (`Rpg_Trial_Flash_Hot70`, `_Hot50`: PostColor white at 0.7 and 0.5, range {1, 1}, noise 0.2) | | The coat shows through; softer at 0.7 and weak at 0.5; by night dimmer than the flat white. Trials |

What else they showed: a second ModelVFX added while another is still on (a wash of the element's colour after the
flash) did not show at all; an entity tint added in the same instant as the flash does, under it, and shows when the
flash ends, so flash and colour are added together (`TintCue.play`: no runner, and no frame between the two shows
the unit as it was; added one after the other there was one such frame). The flash shows on the player's own model
(the hero goes white as a creature does). By night the flash is a grey silhouette and the colour is nearly lost:
both are lit as the world is. A plain blow has the flash alone (`look.json` `flash.bare`), which is what mends "the
white tint takes the claws' contrast": the claws now lie on the wolf's own black.

*The shake.* On one wolf under a static battle camera, the picture's shift read off the far trees by phase
correlation:

| Sent | The picture |
|---|---|
| The jolt every hit had (one camera update at lerp 0.7, one back 60 ms later), strength 1 and 2 | 16 px and 33 px on a 1440 px picture, three frames |
| The game's `Impact_Strong` by `CameraShakeEffect`, intensity 1 and 4 (mode Set) | Nothing |
| A shake of the pack's own (pitch 0.8, roll 1.2 degrees, an offset; first and third person alike) by the same packet, 1 and 3 | Nothing |
| A shake in camera updates a tick apart (33 ms a beat, lerp 1) | 5 px, or one frame of 23: a throw of one tick is cancelled by the next |

So the forge's note holds in 0.7.7 for packets too: the game's camera shakes do not move a server camera's picture.
A shake is camera updates, and its beats are two ticks each (`BattleCamera.BEAT_MS` 66).

**The client's glide law, and a shake that rides it.** A `SetServerCamera`'s lerp speed is the share of what is
left of the way that the client covers every sixtieth of a second: at the fights' 0.12 the step from one recorded
frame (a thirtieth) to the next shrinks to 0.77 of itself, which is 0.88 squared; at 0.7 nine tenths of a throw are
done in one recorded frame. A packet's speed governs the move to its own target (the launch at speed 1 followed by
the overview at 0.12 glides). 0.1.22's first fight showed what that does to a hit that lands while a glide is on
its way: a party's bolt hits 0.16 to 0.2 s after the camera set off to follow it, the shake's first update named
the glide's end plus the dip at lerp 0.7, and the rest of the glide was done in one frame (65 px sideways at a Frost
Bolt, 58 at a Fireball), with most of the dip lost in it. Enemy moves and a party's melee were not touched: their
glide is over by the hit.

Since 0.1.23 the camera keeps where the client's picture is (`BattleCamera.shown`, brought up to date by
`glide(shown, goal, speed, ms)`: what is left of the way times (1 - speed) to the power of the sixtieths gone by; x,
y, z, yaw and pitch alike, the yaw the short way round), and a shake rides on it: every tick it sends where the glide
has got to, with the beat's dip and roll, at lerp 0.7; after the last beat one beat level at the same speed; then
the shot's own target at the shot's own speed, and the glide goes on by itself. A shot that comes during a shake
only changes where the glide is going. `/rpg check 18 glide` shakes the camera a fifth of a second into a glide of
three blocks: the sideways steps run on smoothly (75, 92, 60, 62, 42, 37, then 17, 19, 18, 15 px through a heavy
shake) while the picture dips 26 px and swings back 40. In the fight the Frost Bolt's follow glide now runs through
the hit (30, 42, 28, 23, 13, 15 px a frame, no 65) and the picture dips.

**Measuring a fight's camera.** The first two tries read the wrong thing: a band across the top of the picture holds
the turn rail and the ribbon with the move's name (they do not move, and they appear and go), and a band on the
lawn repeats, so the peak jumps by a tile. What works: the far trees at the left, clear of the interface (at 992 by
576: rows 40 to 176, columns 0 to 340), frame against the frame before: `tools/study/camera_motion.py <video>`
(run in the VM, where the recordings and ffmpeg are; `at <t> ...` prints the steps round a time). Far trees show a
camera's turning and almost nothing of its travel; near things show both. The band lies up and left of the
picture's middle, so a shake's roll adds a few px to what it reads there: the table's throws below were read off a
band across the middle of check 18's picture, which has no interface. And a strip cut with `-ss` before `-i` is up to a second off: cut by frame
number (`select='between(n,a,b)'`), the number taken from the same decode that measured.

**A hit by weight (the Motion tab; `actions.json` `weights`; 0.1.22).** `Actions.weight(mult, critical, fell)`: a
kill if the target falls, else a critical, else heavy from a multiplier of 1.3 (Fireball, Frost Bolt, Maul, Rend,
Heavy Swing, Crush, Execute), else light (a Strike, a Bite, a Shot, each hit of an area skill). In the 168 fights
`BarTest` plays: 2945 light, 2423 heavy, 322 critical, 593 kills.

| | Light | Heavy | Critical | Kill |
|---|---|---|---|---|
| `jolt`: the camera's throw | 0.6 | 1.2 | 1.8 | 2.4 |
| `shake`: how long it swings, ms (beats) | 66 (1) | 133 (2) | 200 (3) | 266 (4) |
| Measured on a 1440 px picture, static camera | 10 px | 20, back 4 to 10 | 27 to 32, back 13 to 16, 5 to 8 | 42, back 17 to 20, 8 to 12, 5 to 6 |
| Sound under the hit's own (`look.json` `sounds`, volume) | none | `hit-heavy` 0.7 | `hit-heavy`, `hit-crit` 0.85 | `hit-heavy`, `hit-kill` 0.6 |
| `shove`: share of the stage's 0.55 block | 0.6 | 1.0 | 1.3 | falls |
| `late`: the answer after the hold, ms | 0 | 0 | 40 | 80 |

The cues: `TINT <element>` for 267 ms with the flash's 100 in `to`; `CAMERA jolt` with the throw in `to` and the
swing in `lasts`; `SOUND hit` and, by weight, `hit-heavy`, `hit-crit`, `hit-kill` (an instant's: hits that land
together share them); `MOVE knockback` with the shove in `to`; the hurt clip and the shove, or the fall, at
`Actions.answer(hold, weight, room)`: the hold plus `late`, never past 200 ms after the hit (`ANSWER_BY`) nor past
the next hit. `BarTest.everyHitHasItsWeight` holds every hit of every fight to its weight; `StagePlayerTest`'s three
lists show a light hit's numbers. With motion reduced the tint and the jolt go as before; the layers, the shove and
the wait stay.

**The sounds (read and measured in Assets.zip, Dec 5: the first quarter second of each file; unheard by Claude).**

| Role | Sound | Measured |
|---|---|---|
| A claw swipe's hit (`sounds.lands.Rpg_Prop_Claw_Swipe`) | `SFX_Daggers_T1_Slash_Impact` | 0.56 s, its weight round 5 kHz, a quarter of its energy under 200 Hz. The plain blow's `SFX_Mace_T1_Impact` has 85 percent there: a thud |
| A bite's hit (`sounds.lands.Rpg_Prop_Bite`) | `SFX_Emberwulf_Attack_Bite` | 0.5 to 0.7 s, loudest a tenth of a second in |
| `hit-heavy` | `SFX_T1_Impact_Blunt` | 0.5 to 0.6 s, 80 to 90 percent under 200 Hz |
| `hit-crit` | `SFX_Ability_Charged_Shot_Crack` | Loudest in its first 20 to 50 ms, round 6 kHz, a quiet tail of 1.5 s |
| `hit-kill` | `SFX_Ability_Ground_Slam_Impact` | 1.7 to 2 s, four fifths under 200 Hz |

In the recordings a kill carries the most under 200 Hz (2 dB over the band's level against -3 to -7 for the
others) and a critical the most between 2 and 8 kHz; a light hit is 4 to 7 dB quieter than a heavy one. The game
picks one of several files a sound each time, so two hits of a weight differ by a few dB. A hit that lands as a
prop sounds as the prop (`SoundCue`: `Look.landSound(Look.landing(...))`); ice keeps its element's.

**A bolt and its hit.** A flying model is shown late by the client (0.1.8: 60 to 130 ms), and 0.1.18's fight showed
an ice hit two frames before its bolt. `look.json` `flight.lead` 80: a bolt flies its way in the travel less the
lead, never in under half of it (`EffectCue.flightMs`: a Frost Bolt's 160 ms in 80, a Fireball's 200 in 120, an
arrow's 500 in 420). Seen in 0.1.23's fight: the Frost Bolt is at the wolf one frame before the flash.

**check 18** `[flash | weights | glide] [slash | bite | ice] [a creature]`: one creature under a battle camera,
what is tried named over it. flash: the colour alone as it was, the fight's flash with the colour, the two trial
whites with it, the fight's flash and the 0.7 one alone, twice over. weights: a whole hit as a fight plays it
(prop, flash, colour, shake, the sound and its layers, then the hurt clip, its voice and the shove; a kill falls
and stands again), light, heavy, critical, kill, twice over. glide: above. Its numbers are the stage's
(`Actions.defaults()`) and the world's (`look.json`), so it shows what a fight shows. `/rpg look flash.effect
FragmentRPG_Trial_Flash_Hot70` plays a fight with the softer flash until the server stops; `/rpg look
sounds.hit-crit <name>` another layer.

**Not seen, and not known.**
- `Runner.drop` for a fight stopped in mid-hit is still unseen: a third try (a `/rpg stop` typed right after a
  Frost Bolt's click) came after the prop's clip had ended. The lawn was clear afterwards.
- The hero is not shoved (`MoveCue`: "the player's character is not moved"), so a hit on it has the flash, the
  number over its plate and the shake, and no answer of its body beyond its hurt clip.
- Whether the four weights feel right, and how the layers sound: Angel's. The volumes are guesses.
- A true hit stop. The jar has `World.setTimeDilation` and the packet `SetTimeDilation` ("Light, shadow and time"):
  whether a moment of slowed time for one player holds both units' clips on a hit is the next thing to try for the
  hold.
- The lerp law was measured on Angel's PC. If a client's frame rate changes it, a shake on a glide starts a little
  off on that client (a slip of a few pixels at the first beat); a static camera is not touched.

**Driving, Dec 5.** After a recording the Game Bar's "Game clip recorded" card can sit in front as another app
(`Microsoft.GamingApp_8wekyb3d8bbwe!Microsoft.Xbox.WidgetsApp`): every click is refused until that app is granted
too (it was, for 24 hours). A click on WORLDS sometimes opens the list of worlds instead of the last world: a
double-click on the world's tile opens it. A batch may wait 50 s at most; check 18's whole run is 40 s.

### A hit's stop, the hero's shove, and a fight stopped on a hit (2026-12-05 late, 0.1.24 and 0.1.25; installed and seen)

Step 1's tail (docs/prompts.md): a true freeze on the hit, the hero's body answering a hit, and `Runner.drop` seen
for sure. 0.1.24 tried each in the game; 0.1.25 put the first two into the fight. Both builds were booted, staged,
installed and played by Claude, recorded with the Game Bar and measured frame by frame in the VM.

**Read in the 0.7.7 server jar (javap) before anything was built:**

| What | 0.7.7 |
|---|---|
| The world's time | `World.setTimeDilation(float, ComponentAccessor<EntityStore>)`, static. It refuses 0.01 and less and more than 4 (`IllegalArgumentException: TimeDilation is out of bounds`), sets `TimeResource.setTimeDilationModifier` on the world, and writes `protocol.packets.setup.SetTimeDilation(float timeDilation)` to every player of that world. The game's own command is `/time dilation <number>` (`TimeCommand$TimeDilationCommand`, admins) |
| One player's time | The same packet, written to one player: `player.getPacketHandler().writeNoCache(new SetTimeDilation(f))`. Nothing on the server checks it |
| Moving a player | `modules.entity.teleport.Teleport`, a component: `createExact(Vector3dc, Rotation3fc body, Rotation3fc head)`, `createForPlayer(pos, rot)` (the body gets the yaw alone, the head the whole turn), `withoutVelocityReset()`. `TeleportSystems.PlayerMoveSystem` is a RefChangeSystem on it: on add and on set it moves the entity (`TransformComponent.teleportPosition`, `teleportRotation`, `HeadRotation.teleportRotation`), keeps a `PendingTeleport` until the client answers, sends `packets.player.ClientTeleport(teleportId, ignoredTransformFields, relativeTransformFields, ModelTransform, resetVelocity)` and takes the component off again. A field that is not a finite number is flagged as ignored. `store.putComponent` sets one whether or not the last is still there |
| The game's own shove | `entity.knockback.KnockbackComponent`: `setVelocity`, `setVelocityType(ChangeVelocityType.Set or Add)`, `setVelocityConfig`, `setDuration`, `setTimer`. For a player `KnockbackSystems.ApplyPlayerKnockback` adds a `Velocity` instruction (the packet `ChangeVelocity`) and, with a duration of 0, takes the component off in the same tick |
| Not tried | `ServerCameraSettings.canMoveType` (AttachedToLocalPlayer, Always), `applyMovementType` (CharacterController, Position), `skipCharacterPhysics`, `movementMultiplier` |

**The trials (0.1.24).** `/rpg check 18 stop [world] [still] [slash | bite | ice] [a creature]`: two of the creature
nose to nose; one strikes, and half a second into its clip the hit lands on the other as a fight plays a heavy hit;
then time is slowed seven ways, twice over. `/rpg check 18 hero`: a creature strikes the player's own character,
which answers six ways, twice over. `/rpg stop hit`: the fight stops itself a quarter of a second after its next
hit's picture is stood.

What the game showed of a stop (a still camera; the mean change of each creature's part of the picture from one
frame to the next, 0 to 255: a creature in its clip changes by 3 to 12, the flash going on or off by 80):

| Asked | The frames after the hit, ms: striker / struck |
|---|---|
| No stop | 33: 6.8 / 4.5, 71: 9.6 / 75 (the flash ends), 104: 10.4 / 17.7, 138: 7.7 / 14.5 ... |
| 66 ms, a tick after the hit | 34: 1.3 / 0.5, 71: 0.4 / 79 (the flash ends), 104: 11.3 / 14.0 ... two frames stand still |
| 133 ms, a tick after | 37: 3.9 / 0.8, 71: 0.4 / 79, 104: 0.9 / 0.2, 137: 0.5 / 0.2, 171: 11.2 / 15.2 ... three to four frames |
| 133 ms, 0.1 s after | 105: 7.2 / 2.5, 138: 0.9 / 0.6, 171: 0.4 / 0.1, 205: 0.5 / 0.2, 238: 5.8 / 12.8 ... |
| 200 ms, a tick after | 66 to 200: the striker 0.6 on each of five frames, the struck 0.2 once its flash has gone (79 at 66), 233: 8.9 / 8.7 ... |
| A quarter speed for 400 ms | 104 to 404: 2.8 to 5.6 / 4 to 18 a frame, then full speed |
| A kill: 133 ms, then a quarter speed for 266 ms | 34 to 138: 0.4 / 0.2 (but for the flash's end), 171 to 383: 2.3 to 5.6 / 1.5 to 4.9, then full speed |

- **The packet alone stops the one player's picture.** Both creatures' clips, the hit's picture (a prop's clip) and
  the game's own damage number stand still for the time asked, to the frame. The server runs on: the struck one's
  hurt clip and shove, sent during the stop, show as time runs again.
- **What the server times is not stopped.** The flash, an entity effect of 0.1 s, went off 70 ms after the hit
  inside every stop. With `world` (the game's own way, server and all) it went off as much later as the stop: 133
  ms after the hit for a stop of 66, 200 for one of 133, 267 for one of 200.
- **The camera's glide stops with it.** With the camera's throw on: a heavy hit's throw of 19 and 7 px and its
  swing back of 29 and 10 with no stop; with a stop of 200 ms begun a tick after the throw, the picture stayed
  dipped by 23 px for the whole stop and came back in one piece afterwards, and the throws the server sent
  meanwhile were lost. Once the stop, sent a tick after the throw, caught it before the picture had moved at all
  (the client took both in one frame), and that hit had no throw.
- **Sound is not stopped.** The hit's sound has the same shape in the recording's sound with and without a stop.
  Not known: whether a sound that starts inside a stop waits for its end (one trace suggests it does).
- A stop is whole ticks at best: the plugin's tick is 33 ms, and a step lands on the first tick after its time. A
  stop asked for 66 ms came out as 34 once, when the hit's own step had run a tick late. So a stop is timed from
  when it began, not from the hit (`HoldCue.Stop`).

What the game showed of the hero's body (the hero's dark coat in the picture, px of a 1240 px wide picture; a block
is about 142 px there):

| Asked | What moved |
|---|---|
| The hurt clip alone (until 0.1.24) | 7 px at most: the clip's own lean |
| A step a tick, 0.33 blocks out and back in 0.3 s | -15, -34, -45, -50, -50, -43, -35, -25, -9: out and back, with the hurt clip playing through. Once two frames in a row showed the same place (a tick and a frame out of step) |
| A step a tick, 0.72 blocks | -33, -62, -80, -86, -85, -75, -56, -33, -4 |
| A velocity of 3 along the lane, then 3 back | -112, -338, -495, then out of the picture: the server saw it 5.78 blocks from its place, and 1.15 from it after the push back |
| A velocity of 6, then 6 back | 11.97 blocks out, 1.88 at the end |
| A velocity of 4 with 3 upward | 14.68 blocks out, 2.55 at the end |

So a player's own character is moved by a Teleport a tick, exactly, and the game's shove is not a tool for a third
of a block: whatever its number means, 3 is some 6 blocks in a sixth of a second. The log lines are the check's own.

`/rpg stop hit`: "fight 1a2499aa9e4: stopped 268 ms after a hit's picture was stood, as asked, with 4 cues still
running" (a Frost Bolt's ice impact, its bolt, two more). The frame before the stop shows the impact on the wolf;
the next shows the player's own view of an empty lawn. `Runner.drop` is seen.

**What 0.1.25 builds on it** (the Motion tab first: "The hold is a real stop", "The hero is shoved too").

- The hold is a real stop. `actions.json` `weights.<weight>.stop`: light 0, heavy 66, critical 100, kill 133 ms,
  and `weights.stopAfter` 33: it begins a tick after the hit. `Actions.stop(weight, room)` cuts it to whole ticks
  that end a tick before the next hit of the same move, and drops one of under two ticks; the heaviest hit of an
  instant sets it. The stage's HOLD cue carries it in `to` (its `lasts` is still the wait before the unit
  answers), and the hit's TINT cue lasts as much longer, flash and colour, so the creature is white through the
  stop. Nothing else in an action moves: the stop sits inside the wait that was there. In 168 simulated fights:
  2,986 hits with no stop, 2,423 of 66 ms, 285 of 100, 589 of 133 (41 critical hits and kills are followed too
  closely by the next hit and get none). `BarTest.timeStopsOnAHitWithWeightAndNeverIntoTheNextHit`,
  `withMotionReducedTheStopStays`.
- `world/Tempo.java` is the lever (`client`: one player; `world`: the game's own way, unused by a fight; nothing
  goes under 0.02 or over 1). `world/HoldCue.Stop` is a runner: it stops time a tick after its cue, tells the
  camera and every other runner, and gives time back when the stop has lasted, or at once when the fight ends
  (`drop`). A fight's end and a player's leaving send time at 1 whatever happened.
- The camera has a clock of its own that a stop stops (`BattleCamera.pause`, `resume`, `clock`): where the
  picture is and which beat a shake is on are counted on it, so the swing comes after the stop.
  `LookTest.theCamerasClockStandsStillThroughAStop`.
- A prop's clip plays on the player's machine and stands still in a stop: `Runner.held(ms)` shifts a
  `Prop.Standing`'s clock, so its break and its end come as much later.
- The hero is shoved and steps aside. `MoveCue` moves the player's character on a knock-back and a sidestep with
  `Battle.place` (a Teleport a tick, turned as it stands, velocity left alone); a fight that ends puts a hero that
  was on its way back on its seat. A dash and its way home are still not made with the player.

**What the game showed of 0.1.25** (one fight, seed 2057603408: Frost Bolt, Maul, Fireball, a Maul that kills the
wolf, Fireball, a Maul that kills the archer; the hero shot twice and felled; no warning of ours in the log):

| Hit | The whole picture's change, frame by frame | The camera, px up (-) and down (+) |
|---|---|---|
| Fireball on the wolf (heavy) | 20.6 at the hit, then 1.2, 0.6, then 10.4, 23.3 | -12, then 0, 0, then -2, +20, +2, -4 |
| Frost Bolt on the wolf (heavy) | 20.5, then 1.4, 5.3, then 12.6, 23.0 | -12, 0, 0, -1, +20, +5, -5; the glide to the target goes on after it |
| The Maul that kills the wolf | 23.7, 13.6, then 0.8, 0.8, 0.9, then 9.6, 25.6 | -32, -10, then 0, 0, 0, then -6, +40, +28, -15, -16, +8, +10, -2, -2 |

A heavy hit holds two frames and a kill three to four, white through the stop, the bear held mid-swing; the camera
is thrown, holds, and swings afterwards, all four beats of a kill's shake. On a heavy hit the stop sometimes
catches the throw at 12 of its 20 px (a tick and a client frame out of step); the camera's clock was stopped
with it, so the throw's beat has time left after the stop and the swing still comes whole. The
archer's Shot shoved the hero a third of a block and it came back (a light hit: no stop).

**Not seen, and not known.**

- How the stop feels, and whether 66, 100 and 133 ms are the right lengths: Angel's eyes. He has the film
  `hit_stop_and_hero_shove_0_1_25.mp4` (each moment twice at full speed, once at a quarter).
- A critical hit's stop in a fight (none fell in the one played), and a stop cut short by a next hit (no such
  hit exists in the simulated fights: a stop is whole or dropped).
- A second player in the same world: by the packet's nature nobody else is slowed, and it was not tried.
- Whether the client keeps a stop it was left in when it leaves the world inside one. The fight sends time at 1 on
  every end; `/time dilation 1` is the game's own way back.
- The hero as a unit that runs to its target: a Teleport a tick over 5 blocks in half a second is untried.
- At another frame rate than Angel's the stop and the camera's law may read differently.

**Tools.** `tools/study/still_frames.py` (which frames stand still: check 18's regions round every hit, or a
fight's whole-picture series), `tools/study/frame_strip.py` (the frames round a moment as a sheet; it seeks with
`-copyts`, so it is quick and true), and `camera_motion.py` now asks ffprobe for `best_effort_timestamp_time`
(asked for `pts_time` alone, the ffprobe in the VM printed nothing for these clips).

**Driving the game, learned this session.** After a recording stops, a Game Bar piece named
`Microsoft.Edge.GameAssist_8wekyb3d8bbwe!App` can hold the foreground unseen, and every click is refused. Bringing
the launcher forward (`computer_open_application "Hytale Launcher"`, which is safe: it is the game that must never
be opened that way) and then clicking the game's window beside it gives the game the foreground. A jar goes to the
PC by `device_commit_files` with its path under `/mnt/user-data/outputs` as well as by a file id (its hash was
checked on the device). A Game Bar clip's frame times are on a 60-a-second grid with gaps: read them, never count
frames.

### Four hits with no drawing yet, as trials (2026-12-06, 0.1.26; installed and seen)

Step 2 of the order Angel took on Dec 5: the hits that still land as one of the game's own particle systems. Four
were drawn and stood as flat props, as the bite was: **trials, in no fight**, until he has seen them. Built, booted,
staged, installed and played by Claude; recorded with the Game Bar and read frame by frame in the VM.

**What still lands as the game's.** `LandingTest` prints it from the rules' own fights (6,212 hits; 996 land as
props of ours: 655 claw swipes, 60 bites, 281 ice impacts):

| The game's system (`look.json` `effects.land`) | Hits | Which |
|---|---|---|
| `Impact_Mace_Basic` (plain) | 3,508 | Every plain blow: the Warrior's Strike, Heavy Blow and Execute and the Tank's Strike (453), the Trorks' and the Brute's Heavy Swing, Sweep and Crush (1,558), the Skeleton Archer's Shot (107), three Bites that are not a wolf's (311); and 1,079 that are no blow at all (Rally, Howl, Roar, Taunt, Bulwark, Hold the Line, Sanctuary: a support move lands on its target as a plain blow does) |
| `Magic_Hit` (arcane) | 610 | The Mage's, the Healer's and the Owl's Strike (230); the other 380 are mends, wards, circles and a revival |
| `Impact_Fire` | 477 | Fireball, Explosion, Inferno, Lava Wave |
| `Impact_Battleaxe_Bash` (earth), `Ability_Windstrikes` (wind), `Effect_Heal` (light) | 342, 203, 76 | Shield Bash, Slam, Shatter, Bastion, Earth Armor; Black Hole, Gust, Sunder; Smite. Not drawn yet |

In the game, at their fullest (check 17 plays one at the far creature): `Impact_Fire` is a small yellow flame at
the belly; `Impact_Mace_Basic` a cream star with streaks under a pale green dome, over in four frames;
`Magic_Hit` a yellow burst and dome above the head, then gold sparks. None says what struck.

**The four trials.**

| Trial prop | Its flipbook (`tools/fx_rpg.py`) | Drawn as | Clip, wide by tall on a wolf (blocks), lean |
|---|---|---|---|
| `Rpg_Trial_Fire_Burst` | `Trial_FireBurst`, ours, 64 px, ramp HOT | a white point, a sun with ten rays, a ball with nine flame points, a ragged fireball that hollows into a ring of flame leaning upward, torn clumps that cool to red, sparks and embers | 1,000 ms; 1.95 by 1.81; 0.00 |
| `Rpg_Trial_Blade_Slash` | `Trial_Slash`, pixelfx's `melee/sword-slash` in steel at radius 28, 82 by 68 px | a pale crescent sweeps across, a glint at its tip, warm sparks, its arc left as dots | 867 ms; 1.64 by 1.76; 0.09 |
| `Rpg_Trial_Arrow_Hit` | `Trial_ArrowHit`, ours, 60 px, ramps BONE and HOT | a bold four-pointed star, a ring that breaks into five arcs, nine splinters and a piece of the shaft thrown off, a small red wound that stays and runs | 1,000 ms; 1.20 by 1.54; -0.03 |
| `Rpg_Trial_Arcane_Hit` | `Trial_ArcaneHit`, ours, 60 px, ramp ARCANE | an eight-pointed star, a filled star of light, a circle of two rings with twelve marks, six runes on dark tiles that hang on it and pop one after another, a diamond left in the middle, motes | 1,000 ms; 1.71 by 1.78; -0.06 |

Each has its two higher copies (`_Mid`, `_High`), no lamp, a flash behind it in its own ramp and blocks that fly
(`design/render/prop3.py` `FLATS`; new there: the ramps `STEEL`, `BONE`, `ARC` and `PAINTS`, which names what a
prop's flying blocks are painted with; "ice" and "hot" are what they were, so the three props of a fight came out
of the export the same bytes).

**How the three of ours are drawn** (`fire_frames`, `arrow_frames`, `arcane_frames`). A small helper, `Levels`,
holds a frame as a level 0 to 6 of a ramp for each pixel and has `put`, `disc`, `ring` (whole, or in arcs with a
gap), `ray` and `image`; a `keep` under 1 thins a shape by a hash of the pixel, which is how the last frames go to
dots. The fire's body is a radius that varies round the circle by three sines (`_wave`) and tears by value noise
on a ring (`_clumps`): a radius by sines alone read as a flower with petals, and a cloud of noise alone as
popcorn (both were drawn and thrown away). What made each read at this size: a silhouette that changes every
frame, one idea a hit (a ring of flame; a moon; a star and a wound; runes on a circle), and no more than seven
levels of one ramp.

**The slash was built twice.** At pixelfx's own radius (42) its crescent is 12 px thick whatever the radius, so on
a wolf it was a hair across the flank: right in shape, weak beside the claws (seen in the first build). At radius
28 the same 12 px make a fat moon for its size, and the prop shows it larger (stretch 1.65). Two things followed.
Its sparks fly far, so the box of everything it ever shows was 94 by 88 px, and hung at a wolf's chest the prop
dipped 0.24 blocks under the floor: `PropAssetsTest` refused it ("hangs above the floor"). `fx_rpg.py` has a new
key for that, `clip`: only that part of pixelfx's own frame is kept, before the box is measured (here 23, 27 to
101, 91: as far above the crescent's middle line, y 59, as below it; the last sparks and motes fly out of it). And its palest spark colour read lime over the lawn, so its
sparks start warm (`sparks` in its options). A flat prop's quad is as tall as its frame times its stretch over 64,
and must stay under twice its `chest` (0.906 for a wolf's copy): a frame of 68 px allows a stretch of 1.7.

**A model's texture is 512 px at the most**, and a strip is one quad with its frames stacked, so a 64 px drawing
goes eight to a strip at the most (two strips of eight); the slash's sixteen frames of 82 by 68 px lie four to a
strip. A
flipbook's sheet must hold exactly the frames its spawner plays (`FxAssetsTest`): taking 15 of pixelfx's frames
into a sheet of 16 cells failed it.

**The checks.** `/rpg check 17 fire | blade | arrow | arcane [a creature] [special]` stands the trial at the near
creature and plays what a fight uses for that hit today at the far one (the element's landing in `look.json`),
ten times. `/rpg check 18 weights fire | blade | arrow | arcane` plays a whole hit in four weights with the
trial as its picture: the flash, the element's colour, the camera, the sound. Both read one table,
`Checks.TRIALS` (word, prop, element, what it is called); `PropAssetsTest.theTrialsOfTheFourHitsAreFlatProps...`
holds that each is a trial with its copies and no lamp, fitted as a hit, about a second long, even about its
middle, and that its element still lands as the game's. A check will not start while another runs ("A check is
running already"): the command is in the server log and nothing else is, and the recording shows the old check's
end (the night's arcane run was lost that way once: wait a check's 31 s out, or `/rpg stop`).

**Seen in the game** (five clips, `Hytale 2026-12-05 23-48-41.mp4` to `2026-12-06 00-14-42.mp4`; strips and frames
in `FragmentDev/p3study/p40`; every prop stood, no warning of ours in the log):

| What | Seen |
|---|---|
| By day on a wolf (the prop at 0.80 to 0.89 of its size: the game gives each wolf its own scale) | Each reads as what it is from its first frame. The fire burst covers the wolf's middle for about seven frames (0.23 s) and leaves cinders on it for half a second; the slash is across in two frames and gone in eight; the arrow's star is two frames, its wound stays half a second; the arcane circle holds four frames and its runes pop over the next half second |
| On a Trork Warrior, a bear, a zombie | The `_High` copy at a Trork's chest (1.55), the `_Mid` at a bear's flank and a zombie's (1.20). On the bear the arrow's hit is small and right; on the zombie the arcane circle is wider than the body, so its runes hang in the air round it |
| By night | All four glow as the claws do. The fire is the strongest thing in the picture; the arcane circle reads best by night. No lamp, as he asked |
| As a whole hit (check 18) | The flash, the tint and the throw sit with each: the wolf goes violet under the arcane circle, and a heavy fire burst rings its whole body |
| Beside today's | Each is larger, longer, and says what struck. The fire burst is the one that could be too much for a light hit: it hides the middle of a wolf for a quarter of a second |

**Not seen, and not known.**

- Whether they are taken: Angel's eyes. He has `four_new_hits_new_vs_today.jpg`,
  `four_new_hits_tall_creatures_and_night.jpg` and the film `four_new_hits_0_1_26.mp4`.
- A trial in a real fight, at both ends of the line (the rule for a hit that enters a fight): a trial is in no
  fight, and check 17's eye looks 20 degrees off square.
- Which moves each would land on. Fire and arcane are their elements' landings; the Shot is one move; "a blade" is
  the plain blows of the units that hold one, to be named unit by unit in `look.json` `lands` when it is taken.
- Their sounds: a trial lands with its element's sound; a slash and an arrow want their own (`sounds.lands`).
- Earth, wind and light, and the support moves, which land as a blow does today: P3.4 and P3.5.

**Tools.** `tools/study/hit_times.py` finds the first frame of each hit in a clip of check 17 or 18 (the change
inside a crop, by the file's own frame times). A single frame is then grabbed with `-ss` at the time less 12 ms:
ffmpeg gives the first frame at or after the time asked, so asking for the time itself, or a little more, gives
the frame after the one meant (the first board was a frame late in every cell). The boards and the film were cut
by scratch scripts kept beside the frames (`FragmentDev/p3study/p40`: `grab.py`, `film.py`).

**Driving the game, learned this session.** The trick of Dec 5 for the Game Bar's Edge piece holding the
foreground did not work this time (the launcher did not come forward), and opening the Game Bar by name only
showed that piece as a widget in the overlay, still refusing every click and key. What ended it was a grant for
`Microsoft.Edge.GameAssist_8wekyb3d8bbwe!App` itself, which waited 14 minutes for Angel. It is on the list of
grants to ask for at the start of a session with the game. A batch whose waits add up to more than 50 s is
refused whole and nothing of it runs: the next batch must not assume it did.

### The four hits in the fight, and a hit over the middle of the body (2026-12-06, 0.1.27; installed and played)

Angel's word on the four trials was "alright next" (Dec 6, 17:02), read as: they pass for now, move on. So they
are props of a fight since 0.1.27, by `look.json` alone, and three fights were played on it.

**The rename.** `Rpg_Trial_Fire_Burst`, `_Blade_Slash`, `_Arrow_Hit` and `_Arcane_Hit` are `Rpg_Prop_` of the same
names (`prop3.py` `FLATS`; models `Fire_Burst`, `Blade_Slash`, `Arrow_Hit`, `Arcane_Hit` with their `_Mid` and
`_High` copies). The 28 model, texture and clip files are the trials' byte for byte (compared before the old ones
left the index), and the 12 model assets differ only in the names they carry. The flipbooks they are cut from keep
their names (`Trial_FireBurst`, `Trial_Slash`, `Trial_ArrowHit`, `Trial_ArcaneHit`, with their `Rpg_Trial_`
particle systems for check 9), as the claws' and the bite's do. The only trials left are the two block spikes.

**What lands as what** (`look.json`; nothing else names a hit):

| Hit | Lands on | Where it is named | Why there |
|---|---|---|---|
| Fire burst | every fire hit: Fireball, Explosion, Inferno, Lava Wave | `effects.land.fire` | fire is one thing wherever it lands |
| Arcane hit | the Strike of the Mage, the Healer and the Owl | `lands.<unit>.Strike` | arcane's own landing stays `Magic_Hit`: mends, wards and circles share it, and a blow's burst on a mend would be wrong until they have a look of their own |
| Arrow's hit | the Skeleton Archer's Shot | `lands."Skeleton Archer".Shot` | the one arrow in the rules |
| Blade's slash | the Trork Warrior's Bite (shown as Chop) and Heavy Swing; the Trork Chieftain's Heavy Swing, Sweep and Crush | `lands."Trork Warrior"`, `lands."Trork Chieftain"` | the units whose role in the game's own files puts a blade in their hand |

Who holds a blade was read in Assets.zip 0.7.7, not guessed: `Server/NPC/Roles/Intelligent/Faction/Trork/
Trork_Warrior.json` has `Weapons` `Weapon_Battleaxe_Stone_Trork` (and `Rubble_Stone_Medium`); the Chieftain's and
the melee Trorks' templates default to the same battleaxe; `Skeleton_Archer` holds `Weapon_Shortbow_Iron_Rusty`;
the Trork Doctor Witch a staff and a stone sword, and her moves in the rules are a hex and a mend. The roles of the
Zombie, the Ghoul and the Aberrant Brute name no weapon, so their blows keep the plain hit, and so do the hero's
plain blows as Warrior and Tank: those classes are not in the world yet, and the hero holds what the player holds.
`PropAssetsTest.theFourHitsOfDecemberSixAreFightPropsAndTheChecksKnowThem` holds all of this, the units without an
entry included.

**Their sounds** (`look.json` `sounds.lands`; read and measured with `tools/study/sound_event.py`, not heard). The
slash lands with `SFX_Battleaxe_T2_Impact`, the sound the Trork's own battleaxe item names (three files, a body of
0.30 s, weight low and high). The arrow lands with `SFX_Arrow_FullCharge_Hit`, the loudest of the game's three arrow
hits (its event at +2 where the no-charge one is at -6; two files with a body of 0.10 to 0.15 s and a peak at 0 dB).
The fire burst and the arcane hit keep their elements' sounds. Both names are on `LookTest.HIT_SOUNDS`.

**The numbers** (`LandingTest`, which plays the rules' fights and asks the look what each hit lands as): of 6,212
hits 3,055 land as props of ours, where 996 did before: blade 1,245, claws 655, fire 477, ice 281, arcane 230,
arrow 107, bite 60. Still the game's: `Impact_Mace_Basic` 2,156 (the Aberrant Brute's three blows 534, the hero's
plain blows as Warrior and Tank, the Zombie's Bite 90, and the support moves, which land as a blow does),
`Magic_Hit` 380, `Impact_Battleaxe_Bash` 342 (earth), `Ability_Windstrikes` 203, `Effect_Heal` 76.

**The checks.** `Checks.TRIALS` is `Checks.DRAWN`: the words `fire`, `blade`, `arrow`, `arcane` of checks 17 and 18
still show each hit alone, and check 17's far creature plays what a fight played for that hit until 0.1.26.

**Two fights on the first build** (`FragmentRPG-0.1.27-a.jar`; seed 2057603408, the Mage and the Bear against a
wolf, a Skeleton Archer and a Trork Warrior; by day `Hytale 2026-12-06 17-35-32.mp4`, lost in round 5; by night
`17-37-51.mp4`, stopped in round 3). Every prop stood, and each hit read as what it is on the unit it was meant
for. One fault showed: **the fire burst on the Trork Warrior began over its shoulder and back.**

**A hit stands over the middle of the unit's box** (the second build, `-b`, which is what is installed). A hit was
stood on the line from the unit's feet to the eye. A creature's feet are not under its middle:

| Unit | Box ahead of its feet | behind | Its middle, ahead of its feet |
|---|---|---|---|
| Trork Warrior, Chieftain, Doctor Witch | 0.84 | 0.21 | +0.315 |
| Aberrant Brute | 0.98 | 0.49 | +0.245 |
| Bear | 1.52 | 1.08 | +0.220 |
| Ghoul | 0.75 | 0.39 | +0.180 |
| Zombie | 0.45 | 0.14 | +0.155 |
| Skeleton Archer | 0.41 | 0.16 | +0.125 |
| the hero | 0.23 | 0.20 | +0.015 |
| Owl | 0.27 | 0.28 | -0.005 |
| Wolf | 1.50 | 1.69 | -0.095 |

A Trork stands hunched, a third of a block ahead of its feet. The overview's eye sees the Trork at the far end of
the line from about 36 degrees off square, so a burst over its feet lay a quarter of a block (0.315 times that
angle's cosine) toward its back as the eye sees it. Since 0.1.27 the line to the eye starts at the middle of the box (`Stage.middle`: half of nose less tail,
along the way the unit faces), and the box's reach is measured from there (`Stage.reachFromMiddle`: half its
length along, half its width across). Measured from the feet, the picture stands exactly as far toward the eye as
before (the middle's share along the line and the reach from it add up to the nose's or the tail's reach), so
nothing that was clear of a box hangs in one now; what changed is the place across the eye's line. A unit whose
box is even about its feet stands as before. With no eye a hit is stood square on to the unit, which is Stage's
rule now and no longer a made-up eye of the world side's (`Prop.place` passes null). `StageTest` holds the worked
cases and the 240 formations by the new rule; `prop3.py fit` draws its sheet the same way.

**The third fight, on the second build** (`Hytale 2026-12-06 17-56-35.mp4`, by day, lost in round 5; and
`/rpg check 17 fire warrior`, `17-58-59.mp4`; strips and frames in `FragmentDev/p3study/p42`):

| Hit | Time in the clip | Seen |
|---|---|---|
| Fireball on the Trork Warrior, far end | 27.73 | The burst's sun is over its head and chest, the ring closes round its face, the clumps burn on its body. Before, at the same frames, the ring hung over its shoulder with flames left behind its back |
| The Mage's Strike on the Trork Warrior | 60.79 | The circle and its runes sit on the body; the runes pop on it |
| The Skeleton Archer's Shot on the Mage | 46.95 | The arrow flies in round the Bear, a ring of splinters, the wound stays at her chest |
| The Trork Warrior's Chop on the Bear | 63.57 | A pale crescent across the Bear's shoulder, sparks, embers on the lawn |
| The Bear's Maul on the Trork Warrior | 116.02 | The three claws lie across its body (they missed it altogether in 0.1.17) |
| The Bear's Strike on the Skeleton Archer, its Maul on the wolf | 77.34, 98.60 | On the body, at the chest and at the flank |
| Check 17, fire, on a Trork Warrior | every 3 s | Square on, the burst is on its chest |

By night (the first build's fight) all of them glow as the earlier hits do, with no lamp; the Fireball's own
flight lights the lawn for the frames of the flash. No Shot struck the Mage in that fight: the arrow by night is
known from check 17 (Dec 5).

**Found, and not mended: they belong to the party's moves (P3.4).**

1. **A bolt lands before the camera is back.** A cast pushes the camera toward the caster for the wind-up, and at
   the release a `follow` shot glides toward the pair for the travel's 200 ms. The client's glide covers 12 in a
   hundred of what is left every sixtieth of a second, so at the hit 22 in a hundred of the push is still there:
   the picture is a little closer and looks a block further left than the overview. The overview is fitted with
   4 in a hundred to spare at each side, so the unit at the far end is then cut by the screen's edge: the
   Fireball's flash and its sun (27.73 to 27.84) and the Strike's flash (60.79) are half out of the picture, and
   in it a quarter of a second later. A bolt also crosses the whole lane in a fifth of a second and is hardly seen.
   Both ask for the same thing: a flight as long as its way, and a camera that is there before it lands.
2. **The Strike's bolt is the game's lime orb** (`effects.travel.arcane`, `Flying_Orb`): it leaves three green
   lights along the lane and by night it is the brightest thing in the picture, beside a hit that is violet now.
   Arcane wants a bolt of its own.
3. **A hit's first tenth of a second is white on white.** The creature flashes white for 100 ms, and for the stop
   after it on a heavy hit (four frames in all at the Fireball), and every hit's star is drawn white-hot: the
   first frames of each drawing are spent inside the flash. It goes with his open call on the flash (the full
   white or the softer trial); the other ways are a star with a dark rim, or a clip that starts as the flash ends.

Not done here, and for the enemies' moves (P3.5): a Zombie's and a Ghoul's Bite and a Ghoul's Rend could land as
the bite and the claws; they land as the plain blow until they have been looked at on those creatures.

**A boot that failed on the game's own file.** The first full boot of the second build ended with exit 6 and
"Asset validation FAILED with 3 reason(s)": a `ZipException: invalid LOC header (bad signature)` while the server
read `Sounds/NPC/Ocean/Shark_Hammerhead/Shark_Dive_*.ogg`, then `SFX_Shark_Dive`, the `Shark_Hammerhead` model and
its role failing for want of it. Nothing of ours was named. `~/game/Assets.zip` in the VM is a link to the
installed game's file under the mount; the 16 shark sounds read with good checksums through Python's `zipfile` a
moment later, and the same boot then passed (exit 0, the pack loaded, the plugin enabled). So: an exit 6 whose
FAIL lines name only the game's assets under a `ZipException` is the mount, not the build. Read the entry it
names, and boot again.

**Tools.** `tools/study/fight_flashes.py` finds the hits of a real fight's recording by their flash (the camera
moves, so `hit_times.py`'s fixed crop will not do) and says at which side of the picture each was;
`frame_whites.py` lists every frame round a time with how white a crop is, for the flash's first frame;
`sound_event.py` prints a sound event as it is written and measures its files. The boards and the film were cut
by scratch scripts kept beside the frames (`FragmentDev/p3study/p42`: `grab.py`, `film.py`). The source as
committed builds the installed jar's 550 files byte for byte.

**Driving the game, learned this session.** A computer-use grant is dropped after two hours without computer use
on the PC, not after a day: the session's second half began with a new request, which waited 22 minutes. The two
Game Bar widget apps can only be asked for while their windows exist (they resolve as "not installed" otherwise).
After a recording was stopped and the screen given back, the Edge piece held the foreground again at the next
screenshot, so a fight by night was not played on the second build: ask for its grant with the game's whenever its
window exists, and plan every recording before the screen is given back.

### The arcane hit, drawn again as one motion (2026-12-09, 0.1.28; installed and played)

Angel's word (Dec 9): "i like the fire burst but i dont like the arcane hit cause its only seen for like 3/4 frames
unlike the fire burst. like the arcane hit teleports through its animation". He had not opened RPGTEST since Dec 6
(the newest server log was that session's own), so he judged it from the film, which runs at 30 frames a second.

**Why it read so short.** Both props play the same clip: sixteen drawings at ticks 0, 2, 4, 6, 8, 12 and every
fourth tick to 52, gone at 56 (0.93 s). The difference was inside the drawings. `python3 tools/fx_rpg.py ink <name>`
prints how much of its frame each drawing inks:

| Flipbook | Ink by drawing, in hundredths of the frame | A tenth or more in |
|---|---|---|
| The fire burst | 2 10 15 18 28 38 40 34 21 11 7 5 3 2 1 0 | 9 of 16 |
| The first arcane hit (0.1.26, 0.1.27) | 4 5 14 15 13 12 9 8 7 5 4 3 2 1 0 0 | 4 of 16 |
| The arcane hit now | 5 15 30 31 39 44 38 29 25 20 13 7 3 2 1 0 | 10 of 16 |
| The claws, the bite, the slash | | 10, 8 and 8 of 16 |
| The arrow's hit | 5 7 6 5 5 3 2 2 2 1 1 1 0 0 0 0 | none |

The first arcane hit opened with two drawings of a thin white star, which a fight lays on a creature that is white
for that same tenth of a second. Its circle stood for four drawings (0.07 to 0.27 s), in lines one pixel thick.
After that only six dark tiles of seven pixels were left, and a white pop that stood at a different tile in each
drawing: that is the "teleport". On the enemy at the far end the camera was still on its way back for the first
quarter of a second, which is when the circle stood. The fire burst is one filled shape that grows, hollows and
tears: every drawing is the one before it, a little further on.

**The new drawing** (`arcane_frames`: the same sixteen times, the same ramp, 60 px a frame). A point in a violet
ring, which reads on a white creature. An eight-pointed star that swells inside a ring, for two drawings. A disc
of light inside a ring of six runes with six notches between them: the seal. The light opens from its middle and
thins as twenty-four rays between a small star and the ring. The ring of runes widens and turns at a steady 0.06
radians a tick: half a turn in its life, and 14 degrees between two late drawings, which is under half the runes'
spacing, so it never reads as turning backwards. Then the ring breaks at its notches into six arcs that turn on,
thin and cool, and each rune is left as a spark. The small star in the middle turns the other way and shrinks, and
twelve motes fly outward, each on its own line. Nothing appears at a new place. There are no dark tiles: a rune is
white on the ring. The late drawings keep to the ramp's violet (level 2 and up), which shows on a lawn and by night
where the deepest two levels did not.

**The prop.** `Rpg_Prop_Arcane_Hit` keeps its name, its clip's times, its flash and its motes. Its `stretch` went
from 2.0 to 1.92, so that its widest ring ends 0.006 blocks above the floor, as the fire burst's does (the old
drawing never reached its frame's edge, and `prop3.py flats` showed the new one a texel under the floor); its
`lean` went from -0.06 to 0, since the drawing is round. In the pack only the arcane hit's own files changed (its
flipbook, its texture, three models, three clips, three model assets) and `props.json`.

It is a mend and not a new hit: the rule that a new hit is a trial first is for a drawing he has not seen, and
his word here was on the drawing a fight already played.

**Seen in his game** (0.1.28; one clip, `Hytale 2026-12-09 18-52-31.mp4`, 283 s: check 17 arcane by day, a fight
by day with the Strike on the wolf at 68.84 and on the Trork Warrior at 102.44, a fight by night with the Strike
on the Trork Warrior at 158.21, check 17 arcane by night, check 18 weights arcane; frames and the scripts in
`FragmentDev/p3study/p43`):

- In the recording the hit shows for 18 to 20 frames on the wolf and on the Trork Warrior, where the old circle
  showed for 4 to 6.
- On the creature in its white flash the first two drawings read: a violet ring, then a star with a violet rim.
- By day the pale middle blooms to a pink-white disc for about three frames (the star and the seal's first
  drawing), as the fire burst's ball does; the rays, the runes and the arcs are crisp after it. By night it
  glows, with no lamp.
- On the Trork Warrior at the far end its first three or four frames are still at the screen's edge, and the
  Strike's lime bolt beside it is louder than before. Both are P3.4's bolt, not this drawing.

**What to hold a drawn hit to** (from this). A hit that is to be followed as one motion inks a tenth of its frame
or more through half its drawings; each drawing is the last one a little further on (a part moves, turns, grows,
thins: it does not appear somewhere else); its first two drawings read on a white creature; and its last ones stay
in colours that show on a lawn. `ink` prints the first and lays the drawings on a lawn, on white and on a night
ground for the rest. The arrow's hit inks no drawing to a tenth: it is a small thing by intent (a star, splinters,
a wound), and Angel has said nothing of it, but it is the next one this measure points at.

**Sent to Angel**: `arcane_hit_before_and_now.jpg` and `.mp4` (the drawings themselves, old beside new and the
fire burst, at the game's speed and at a quarter), then `arcane_hit_in_the_fight_before_and_now.jpg` and the film
`arcane_hit_in_the_fight_0_1_28.mp4` from the game.

**Driving the game.** He was there: the request for the game was answered in under two minutes, and its reason
named the install, so his approval was the go-ahead for it. A window of another program of his came up over the
game during a check; the lock hid it and the game kept the foreground. The Game Bar's Edge piece did not appear in
this session at all (one recording, stopped once, at the end).

### The arcane bolt: a flight that is seen (2026-12-09, 0.1.29 and 0.1.30; installed, not seen by Claude)

**What he had meant.** After 0.1.28 Angel said which part his word of that evening was about: "the flying part is
the one i meant ... but it is still an improvement, lets see how fast you can update the flying part now". So
"only seen for like 3/4 frames" and "teleports through its animation" were the Strike's bolt, not its landing.
"Arcane hit" and "fire burst" were the boards' names for the landings, and he used them for the whole move. The
landing's redraw (0.1.28) mended a fault that was real and that he had not named, and it cost half an hour he had
not asked for. When his word names a move, say back which of its parts is meant (the gather at the hand, the
bolt, the landing) with one picture before building.

**What the bolt was.** Read from the stage's own cue list (`cues N`), which is where this should have started:

| | A caster's Strike | Fireball | Frost Bolt | The archer's Shot |
|---|---|---|---|---|
| Template | `strike` | `bolt` | `bolt` | `charge` |
| Travel | 120 ms | 200 ms | 160 ms | 500 ms |
| What flew | nothing: `Flying_Orb` puffs | `Fireball` | `Ability_ChargedShot_Bolt` | `Arrow_Crude` |
| Flown by the server in (`flightMs`) | (60 ms) | 120 ms | 80 ms | 420 ms |

A Strike takes the `strike` template for a fighter and a caster alike, and its travel of 120 ms was a fighter's
step (a fighter has taken the dash's 500 ms since Nov 29, so nobody steps for 120 ms any more). Arcane had no
flight in `look.json`, so `EffectCue` laid the game's lime `Flying_Orb` at points along the way for those 120 ms:
three or four frames of a film at 30 a second, a light that stands in three places one after another. That is
his sentence, word for word. Two faults, then: nothing flew, and the flight was too short for anything to be seen
flying.

**0.1.29: something flies.** `look.json` `flight.arcane` is `Eye_Void_Blast`: the game's own projectile of the
Void Eye (`Server/Models/Projectiles/NPCs/Void/Eye_Void/Eye_Void_Blast.json`, read in Assets.zip 0.7.7). It is
`Items/Projectiles/Projectile.blockymodel` with the game's Fireball model as a default attachment in the texture
`Fireball_Textures/Void.png` (pink and violet: its opaque pixels average #af5db8), two ribbons of the trail
`Void` (`Server/Entity/Trails/Void.json`: a violet texture, its opaque pixels averaging #551276, tinted from
white at the head to #2f0f53 at the tail) and a spinning clip. The
flight's carrier builds the model with `Model.createUnitScaleModel`, and that carries the asset's particles,
trails, attachments, animation sets and light (`javap -c` on `Model.createScaledModel` in the server jar 0.7.7:
`getParticles`, `getTrails`, `getAttachments`, `getAnimationSetMap`, `getLight`), which is why the arrow has its
ribbon and the Fireball its flames. An element with a flight has no particle trail (a travel at one target flies
the model and returns), so the lime puffs are gone for a bolt at one target; `effects.travel.arcane` stays
`Flying_Orb` for what has no single target. Data only. It was installed five minutes after his word, and it was
not enough: at a travel of 120 ms the model is flown in 60, two of the server's ticks.

**0.1.30: it flies long enough.** The Motion tab first (rev 56: the bar's Strike row, "A Strike", its Travel
row, the mage's kit): a caster's bolt flies for 0.36 s, which makes its Strike 1.64 s (a fighter's is 1.78 s).
Then `actions.json`: the `strike` template has `"flight": 360`, and `Actions.plan` gives a move that reaches its
target as a shot its `flight` for its travel, where the template or the skill has one, as it gives a run the
dash: "a run is never a blink, nor is a bolt". Only the strike template has one, so Fireball, Frost Bolt and the
wards are as they were. The server now flies the bolt in 280 ms (`flightMs(360, 80)`), the camera's follow shot
glides for 360 ms where it had 120, and the hit lands at 0.66 s. `BarTest` holds 1,640 ms and a travel of 360
for a caster's Strike; `StagePlayerTest` holds its cue list. 184 tests. A whole run plays 0.2 minutes longer
(`pace 300`: 37.5 to 37.7 minutes of fights on screen in co-op, 33.1 to 33.3 solo).

**Not seen.** Both builds booted (validation exit 124 with no `FAIL`, a full boot exit 0) and were installed with
the world closed; Angel was at his game and looks himself. What only the game can show: how the void blast reads
at fight speed, whether its ribbons outlast it, whether 0.36 s is the right length. `/rpg check 9 Eye_Void_Blast
[ms]` flies it at a wolf ten times at a length of his choosing; `/rpg look flight.arcane <name>` tries another of
the game's 104 projectile models without a build; the length is `templates.strike.flight`.

**Still P3.4's.** The void blast is a stand-in: a bolt of our own art in the arcane ramp is still to draw (a
model asset of the pack flies as the game's do). Fireball's 120 ms and Frost Bolt's 80 ms in flight are untouched
(he likes the fire move as it is); a flight by the length of its way, and the camera on the target before a bolt
lands, are the first slice's next items.

### The game's update of 2026-12-04, and running Angel's game by hand

- **The update**: the launcher went from 2026.11.23 to 2026.12.03-bbec887 and replaced the game's Java runtime with
  `jre-27.0.1.1_4` (`install/release/package/jre/latest`; Temurin's 27.0.1.1+4 has the same name). The game is still
  0.7.7 build 39 (`install/release/env.dat`, and the launcher's "starting game process" line): the server jar and
  Assets.zip are the files of Nov 11. So the plugin was not rebuilt. Its classes are Java 25's and load on 27. The
  boots in the VM still run on Temurin 25.0.5.1: fetching a Java 27 runtime into the VM was refused without Angel's
  word, so the VM has never booted the plugin on Java 27. The game has: the world Angel opened on Dec 4 logged the
  plugin's start line and "Enabled plugin Fragment:RPG", and two fights and the stage ran on it.
- **Computer use**: a grant lasts 24 hours and a request for a new one waits for Angel (one waited 83 hours). The game
  resolves by its process name, `hytaleclient.exe`. The Game Bar's widgets are windows of their own
  (`Microsoft.GamingApp_8wekyb3d8bbwe!Microsoft.Xbox.WidgetsApp`, `Microsoft.Edge.GameAssist_8wekyb3d8bbwe!App`): when
  one is in front, every click and key is refused until it is granted too (ask for the one the refusal names). **Never
  open the game by name** to bring it forward: `computer_open_application` starts a second copy of the client, which
  stops at "Authentication credentials required. The game must be launched through the official launcher." (Dec 4;
  its OK closes it and the running game is untouched). After
  Win+Alt+R the desktop shell had the focus: a click-only grant for File Explorer let a click on the game's window give
  it back. "Quit to main menu" needs the pointer moved onto it before the click.
- **Driving a fight** (Dec 5): a number key sent as a plain key press is often lost by the game; held for 0.15 s
  (`hold_key`) it took every time. That, not the chat, is why "the first number key did not take". A `zoom` inside a
  batch is a fresh capture, so one batch can press a key, zoom on the bar and click. A batch's waits may add up to
  50 s. When the game's name resolves to nothing, its full path does
  (`...\install\release\package\game\latest\Client\HytaleClient.exe`); the Game Bar resolves as "Game Bar".
  Win+Alt+R starts and stops a recording (the grant needs system key combos); clips land in
  `C:\Users\angel\Videos\Captures` (2480 by 1440), which the VM sees as `~/mnt/Captures`, and frames are cut
  there with ffmpeg (a scene filter finds the instants; a tile filter makes a sheet). A click on WORLDS once went
  straight into the last world: look before double-clicking a tile. A screenshot taken while the bar slides up
  shows the generic card: wait a second after "Your turn" before reading the bar.

### Two ranks on the stage, and clicks on the bar (0.1.31, a trial; stood in the game on 2026-12-12, on 0.8.1)

Angel's word of Dec 11 on the board: "the 2 columns are best. so the screen doesnt stretch 100 blocks out", and a
numbered move should also be clickable. 0.1.31 stands the d20 rules' two ranks two ways behind `/rpg stage`, shows
the fight's interface on the stage, and measures clicks (check 19). A fight still stands in the echelon.

**As built.** `Stage.Ranks` is `ECHELON` (today's), `LINE` or `COLUMNS`; `stage.json` `seats.ranks` picks one (0, 1,
2) and `/rpg stage echelon | line | columns [formation]` sets it for the session. Its numbers are `twoRanks`
(`Stage.RankNumbers`): `lineGap` 1.2, `spread` 2.6, `tight` 1.0, `columnGap` 0.5, `apart` 8, `top` 248, `bottom` 790.
- **The line** is the echelon with 1.2 blocks kept free before each back rank's first unit, under today's camera.
- **The columns**: each rank is a line across the lane, the tallest unit farthest from the eye, the back rank 0.5
  blocks behind the front one's far edge. Two units' outlines (the hull of the eight corners of each box, seen from
  the nearest and the farthest eye the fit can take) stay 8 px apart (`outline`, `turn`, `meet`: a separating-axis
  test). A back rank no larger than the front one stands in the front rank's rows, by the way that ends nearest
  the lane's middle (`rowsFor` tries them all; a greedy choice put the archer behind a wolf). Each side's spread
  is tried from 2.6 down to 1.0 blocks in steps of 0.4 and the pair seen from nearest is kept (`Stage.columns`).
  `fit` then slides the eye and the aim across the lane until every unit stands between the rows 248 and 790 of a
  picture 1080 high (the move's ribbon above, the party's plates and the card below). The eye is `camera.columns`:
  33 degrees down at the echelon's distance.
- `Ranked.back` (no game code) says a unit's rank by the d20 rules; `Lineup.lay` takes the ranks and the two
  spreads; `StagePicture` shows the hero's turn on the stage as a fight would, with the game's own hotbar hidden
  under it. `RanksTest` holds the numbers, the echelon untouched, the solo formation equal to the sketch in
  `design/render/dice3.py` (its `seats` command), ten fights clear of each other and of the interface, and the
  spread search never worse than the plain rule. `UiMarkupTest` holds the stage's picture (18 formations).

**What the game showed** (Dec 12, his flat space, by day; three frames went to him,
`columns_in_your_game_0_8_1.jpg`):
- `/rpg stage columns solo`: every unit whole in the picture. The stage's lines give the eye at −1.4 along, 12.9
  out, 8.7 up, 1.16 times its nearest distance, and rows 2.6 blocks apart on the party's side and 1.0 on theirs:
  the sketch's to the first decimal. Heights in the picture: the Mage 140 px, the Bear 188, the Wolves 116 and 115,
  the Owl 73, the Ghoul 190, the Trork Warrior 181, the Skeleton Archer 128.
- `/rpg stage line solo`: the low camera stays, so the units are small and the upper half of the picture is sky.
- `/rpg stage columns coop`: fits too; the other heroes stand as the stage's stand-ins.
- The Ghoul crawls and half sinks into the ground in its own idle: it needs a standing idle when the fight stands
  on the columns.

**Check 19, what a click reports** (`/rpg check 19`: the bar under the fight's camera, each click logged):
- A click's screen point (`PlayerMouseButtonEvent.getScreenPoint()`) is the game's picture in units: x from −1 at
  the left edge to +1 at the right, **y from −1 at the top to +1 at the bottom** (it grows downward). Check 4's
  lines of Nov 29 and 30 in his logs carry the same units.
- Mapped straight onto the 1920 by 1080 layout, nine clicks on the bar read as its cells 1 to 9 (a screen y of
  0.8313 is row 989; the cells are 72 px squares with their tops at 956 and their lefts at 548, 640, 732, 824, 916,
  1008, 1116, 1208 and 1300). A click on the turn order's first face read (904, 69), one in the lower right corner
  (1908, 1071). Measured in his 1920 by 1080 window only: another size or shape is untried.
- A click with nothing under it has no target entity. The pointer's moves (`PlayerMouseMotionEvent`) come only while
  it moves: none in 5 s held still, five in 5 s of clicking. So hovering over a cell can be told too.
- So a move can be clicked: the server reads the cell from the point with the layout's own numbers. Step 3 builds
  it into the fight.

### The game's update of 2026-12-12: 0.8.1 (Update 8)

His launcher installed Hytale's Update 8 on Dec 12 (released Dec 10): the game is 0.8.1, build 41. Checked the same
morning, before anything else ran on it:
- **The plugin as built runs on it.** The server artifact `com.hypixel.hytale:Server:0.8.1` on maven.hytale.com is the
  install's `HytaleServer.jar` byte for byte (sha256 795f2dd3...), and the plugin's 195 classes compile to the same
  bytes against 0.7.7 and 0.8.1. The manifest's `ServerVersion` is `*`. So 0.1.31 was not rebuilt; the pom builds
  against 0.8.1 from today.
- **The game's names.** `tools/game_names.py` (new) reads every name of the game's that our jar's data and our Java
  carry and looks each up in Assets.zip: all 99 are in 0.8.1's (the other strings it flags are the rules' keys and
  our own names). Every clip in `clips.json` exists through each model's `Parent` (Skeleton_Archer from Skeleton from
  Player; the Trorks from Trork from Player). The Skeleton and the Zombie now have a `HurtHeavy`. The rest-pose
  boxes `~/bounds.py` reads are unchanged (the Trork 2.31 blocks tall, the Skeleton 1.87, the Wolf 1.76, the Bear
  2.17, the Zombie 1.81, the Ghoul 2.49, the Aberrant Brute 2.67, the Owl 0.92).
- **Boots in the VM on 0.8.1** with 0.1.31: a full boot on a copy of RPGTEST (exit 0: the plugin's start, "Enabled",
  "Shutdown completed"; the new warnings are the game's own world generation) and a validation boot (exit 0, no
  `FAIL`, the six deprecated notes). `~/game/HytaleServer.jar` is 0.8.1's now (`~/game/Assets.zip` links to the
  install's), and 320 leftover `zipfstmp*.tmp` files (835 MB) were cleared. In his game the plugin started, and the
  stage and check 19 ran on 0.8.1.
- **New in the server that bears on us** (`javap -public`, 0.8.1; none of it tried yet):
  - Key bindings of a mod's own: the asset `server.core.asset.type.inputaction.InputActionDefinition` (an id, a
    name, a scancode or key, Ctrl, Alt, Shift, a gamepad button, an interaction by trigger), the event
    `server.core.event.events.player.PlayerInputActionEvent` (`getActionId()`, `getTrigger()`: `InputActionTrigger`
    Started, Completed, Canceled) and the packet `ClientInputAction`. That may answer "a number key only counts
    when it changes the slot in hand": to read how an asset of it is written, then a check, before a fight leans on it.
  - The interface can talk back: the packets `ExecuteServersideUICommand` (a surface, Page or Hud, an id, a command,
    a value) and `NotifyServersideUIPropertyChanged` replace 0.7.7's `ExecuteServersideHudCommand` and
    `...PageCommand`; `HudManager` has `dev_handleWidgetPropertyChanged`; `server.core.modules.ui` has `UIHudWidget`
    and a demo command. Untried: like any construct, it goes into check 11 by name, with Angel told, before a `.ui`
    file of a fight.
  - `Nameplate` has a colour (`setColor(NameColor)`: Red, Ember, LegendaryGold, Sunlit, KweebecGreen, Teal, Sky,
    Orchid, Rose, Violet, Azure), `EntityEffect` has `getModelAttachments()` and `getCosmeticsToHide()` (an effect
    can hang a model on a unit), and there is a `Targetable` component.
  - Gone: the protocol's `ApplyKnockback`, `KnockbackPredictionSystems` and `KnockbackSimulation` (we use none).
    `CustomUIHud`, `CustomUIPage`, `UIEventBuilder`, `UICommandBuilder`, `ServerCameraSettings` and
    `PlayerMouseButtonEvent` are as they were.
- **From the update's notes** (a host's copy of the patch notes, read Dec 12): the Trorks' animations were reworked,
  Goblins, Skeletons and Zombies have more hurt and death clips, many creatures are staggered when damaged,
  particles no longer drift on creatures whose size was changed, and the health and mana bars were redone. To look
  at when the fight stands on 0.8.1: how a reworked Trork reads, whether a stagger touches the units the stage holds
  (they take no damage of the game's), and `HurtHeavy` for a heavy hit.

### The fight on the d20 rules: 0.1.32 (Dec 12, step 3 of the plan; basic looks)

The stage and the world play `dev.fragment.rpg.d20` since 0.1.32 (named `dev.fragment.rpg.rules` since 0.1.34, when
rules v0.3's package went). Everything here is a first, basic look (Art after the game): what reads is held by tests, how it looks waits
for the art pass.

**The stage player (`StagePlayer`)** listens to the d20 log:
- A move's `rolled` comes after its `action`; the action is built when the stage is taken. An attack or a Daybreak
  whose roll is not told yet (`Act.waits()`: the fight waits for a hero's flip) stays open across `take()`, and so
  does whatever is queued behind it: what came before it plays, the action itself once the answer is in.
- The die: `PANEL roll` at half the wind-up, the move's name in `text`, its dice in `word` ("7 / 15, keeps 15 ·
  needs 12"; "needs" for one target only), for the rest of the move. The world puts it on the ribbon.
- Each reading: `NUMBER` miss, graze, damage or crit with its word and the die it kept in `Cue.word` ("Crit 19",
  "Sidestep 16" when the target stepped a hit into a graze). A graze is a hit for the bar (`BarTest.isHit`).
- What answers by itself: a Payback (`payback` then its own `rolled` and readings, routed by `forRoll` and `ofRoll`)
  is an action of its own, queued after the blow it answers, with "Payback" on the ribbon and no skill bar moved; the
  Mage's Afterglow lands again 250 ms after the hit's answer as `NUMBER struck` (no roll's hit: no hold, no stop);
  the Healer's Vigil mends 200 ms after the blow, with her mana; a Zombie that stands back up plays `up` 350 ms after
  its hurt, at 1; a Ghoul's numbing is a word and the keyword `numb`; Cowers and Regenerates are words; a vengeful
  elite's blow is `NUMBER struck` on its killer 400 ms after it falls. A hit weighs as a kill only when it put its
  unit down itself (`Hit.kills()`), not when the Afterglow did after it.
- A class power: Grit, Draw Deep and an Onrush declared are a beat of the potion's length (the power's name on the
  ribbon, a clip, a word, the health or mana that came of it); a Daybreak is an act built from its roll (the HOLD
  skill), each undead's reading a word ("Cowers 15", "Stands 6") and the keyword `cowers`.
- `split` adds what a splitting elite left to the stage's picture only: the fights the world plays have no elites
  yet, and no seat is worked out for them.

**The world:**
- `Battle` builds the fight with `Unit.enemy(k, def, stage, NORMAL, false, heroes)` at `stageAt(k, 3)` (the first
  normal stage of the d20 plan at level 3) and listens with a `Tee` of every d20 event. When a segment has played it
  asks what the fight waits for (`choose`): an order or an Onrush (the bar comes back up by `PanelCue.barUp` if it was
  away: an Onrush's second action), or a flip. A flip is offered only when `Flips.worth` finds a die whose turning
  over reads better (an undead held, a kill, more damage, a better degree, the Afterglow); otherwise the dice are kept
  at once. `order` declines an asked Onrush only once the order holds (`d20.Fight.problem` judges an order while an
  Onrush is asked); `sip` and `power` likewise; `power` declares an Onrush (only as the Warrior's turn starts), casts a
  Daybreak (`Order.power()`) or spends Grit or Draw Deep; `flip(turn)` answers. Each member's last order is kept for
  the right-click (`lastOrders`).
- The formation: `stage.json` `seats.ranks` is 2 (columns), and `lay` passes each unit's rank from the rules.
- `Deck`: cells 1 to 5 the skills, 6 the class power (`POWER`; a kit piece stands in for each power's picture:
  `POWER_PIECE`), 7 Guard, 8 the Signature, 9 a potion. The card's note says what a member carries ("Flips 2 ·
  Sidesteps 1", at most 22 characters) where it said "Right-click repeats". A sixth skill (from level 9, the Mage's
  11) has no cell yet: a choice at a camp, which neither the model nor the game has.
- `Input`: `poll` watches the hotbar slot in the client's hand (`handHeld`) and raises it when it changes; a click on
  a cell (`cellAt`: the screen point as check 19 read it, x and y from -1 to +1 with y downward, laid on the 1920 by
  1080 the interface is drawn for) raises that cell, and a second click on it sends a move that needs no target. The
  key of the slot still in the client's hand after a click sends nothing: click the cell again.
- `NumberCue`: a reading's word stands over an enemy (its nameplate) beside the game's own number, and on a party
  member's row with the number ("Graze 9  -6"); a word alone (`word`) stands as itself.
- `/rpg fight coop`: the Mage (you), the Tank, the Warrior and the Healer against a Zombie, a Ghoul, a Trork Warrior
  and a Skeleton Archer, at level 3. A hero the game has no model of stands as the stage's stand-in
  (`Look.standInLook`: `stage.json` standIn with the Skeleton Archer's clips, sounds and box).

**Tests:** `stage/Plays.java` answers a d20 fight as the world does (a test helper); `d20/Loaded` is public, so the
stage's tests load their dice. `StagePlayerTest` keeps the tab's three lists with the die's ribbon and the readings
added (its mask keeps a word and drops what the rules' numbers change); `BarTest` plays every party at seven stages
on six seeds and holds the bar to grazes too, power beats being no actions, a waiting flip, and an Onrush's second
action; `cues N` and `pace n` moved to the d20 simulator. 293 tests.

**Seen in the game on Dec 12** (installed the same day): the next section.

### 0.1.32 in the game, and 0.1.33 (Dec 12, on 0.8.1)

Two fights played by Claude in his game (the Mage and Bear fight, seed 2919463156, won in 4 rounds; `/rpg fight coop`,
seed 1241200724, stopped in round 3), recorded (`d20_fight_0_1_32.mp4` went to him).

- **Works**: a cell raised by a click and an enemy clicked; the number keys (held 0.15 s); the die on the ribbon at
  half the wind-up, two dice where the target is wild; readings over the target with the damage; flips offered only
  when better (four in two fights) and right-click flipping; the four powers (Onrush shows "Onrush" on the ribbon
  before its two actions; Daybreak's "Cowers" words and chips); the Afterglow's second landing; a Zombie killed by
  a 16 stays down; the columns hold both fights.
- **Clicks**: 0.8.1's client sends clicks on units, near and far (his own at 17:39 reached the server on the right
  units). Clicks of computer use's that never reached the server, all on the right part of the picture, were lost to
  the Claude window, which lay over the game and which computer use's screenshots leave out. The server's click path
  is the same in 0.7.7 and 0.8.1 (`InteractionModule.doMouseInteraction`: a click is dropped only when its hotbar
  slot is not the server's, with a `SetActiveSlot` back). Before driving a fight, the Claude window is minimized; a
  click that does nothing is looked up in the server log (check 15 logs every click it is sent, and on what).
- **Mended in 0.1.33**:
  - The ribbon held about 22 characters at 26 px, spaced 3, and cut a long die. `StagePlayer.dice` writes
    "8/13 keeps 13 · needs 11" and "8/18 keeps 18 flipped · needs 6"; `BattleHud.ribbon(cmd, kit, move, die)` puts
    move and die on one line when they come to `RIBBON_LINE` (22) characters or fewer, else the name above (20 px,
    `#RpgRibbonName`) and the die below (16 px, `#RpgRibbonDie`).
  - `Flips.says` names the Afterglow when it would land (`Flips.glows`, which `score` uses too): a flip offered for
    it alone read the same hit on both lines.
  - `Lineup.shot` fits a fall again the way the formation was stood (`Lineup.ranks`): for columns, `Stage.fit` with
    the columns' lens and rows. It had used the echelon's overview, so a fall put the horizon in the picture.
  - `Look.standInLook` adds `lie` = Sleep and a fall of 830 ms: an enemy's look has no lying clip, so a stand-in hero
    fell and stood again at 0 health. The Skeleton model (the stand-in's parent) has Sleep and Laydown
    (`Server/Models/Undead/Skeleton.json`, 0.8.1); its Death clips run 50 to 70 frames at 60 fps, held at their end
    but ended by the Action slot, as every Death clip is.
- **Still to do** (step 3): the Ghoul crawls in its idle; what a splitting elite leaves has no seat; a sixth skill
  has no cell; 0.8.1's key bindings and an interface that sends commands back, each in a check first.
- **Seen in 0.1.33 the same evening** (coop seed 1352418088): the two-line ribbon, the camera kept high when the Mage
  and then the Tank fell, and the fallen stand-in Tank lying in Sleep. The flip card naming the Afterglow did not
  come up. Noticed: the ribbon's name shrinks from one line to two when the die lands; a fallen Tank's plate keeps
  its Taunt chip; the Ghoul stood up in round 2 after crawling.

### 0.1.34: the Ghoul stands, a split takes a seat, rules v0.3 goes, and key bindings of our own (Dec 12, on 0.8.1)

**The Ghoul's idle is a stand of ours.** Its own `Idle` (`NPC/Undead/Ghoul/Animations/Default/Idle.blockyanim`,
120 frames) is a crawl: the hips 24 px down and 29 back, the hands on the ground, 1.71 blocks tall, where the stage
reckons with its rest pose (2.49 tall, the hips at 83 px, the arms hanging). Read with a renderer of boxes in the
PC's VM (`~/tmp/ghoul/pose.py`, the bounds.py walk with a clip's keys applied: a position key is added to the node's
place, a turn key is the rest turn times the key's): its `Alerted` rises to a hunched stand and ends there (the
Ghoul seen standing in 0.1.33's fight was in it or in a flavour below), and its `IdlePassive` is three flavours (`Howl`, `Pain`, `Stand`, 240 frames,
weights 1, 1, 3, 5 to 15 s apart) that start from the crawl. A model's animation entry has no start or end frame
(`ModelAsset$Animation`, 0.8.1: Animation, Speed, BlendingDuration, Looping, Weight, FootstepIntervals,
SoundEventId, PassiveLoopCount), so no part of the game's clips can be held. So:
- `tools/stand_rpg.py` writes `assets/Common/NPC/FragmentRPG/Ghoul/Stand.blockyanim`, a pose of ours on the
  Ghoul's node names (hips 8 px down and 6 back and turned 10 degrees forward, belly 16, chest 18, the neck and the
  head back 30 and 10 so it looks ahead, the arms swung 24 back and 6 out, the forearms 30 and the hands 40 so the
  claws hang at the knees, the thighs -36, the knees 30, the feet -4), with a breath at the middle of a 150-frame
  loop (the chest 2.5 degrees further, the hips half a pixel down, the arms 3 back), and `Rpg_Ghoul.json`, a child
  of the game's `Ghoul` model whose `Idle` and `IdlePassive` are that loop. In the VM's renderer: feet flat 0.4 px
  over the floor, 2.19 blocks tall, a claw 0.8 px under the floor at the breath's deepest. Its box in `clips.json`
  is the stand's: nose 1.04 (the arms ahead), tail 0.38, half width 0.69, height 2.19.
- A child model asset keeps every animation set of its parent and replaces the ones it names: the setter of
  `AnimationSets` is `MapUtil.combineUnmodifiable(this.animationSetMap, decoded)` (the parent's, put by inheritance
  first, then the child's), read with `javap -c` in 0.8.1. So `Rpg_Ghoul` keeps the Ghoul's Alerted, Hurt, Death and
  Run.
- In 0.1.34 `Battle.wear` put it on the creature the role spawned: `store.putComponent(ref,
  ModelComponent.getComponentType(), new ModelComponent(Model.createScaledModel(asset, scale)))` at the scale the game
  gave it, which is what the game's own `/model set` does (`ModelCommand$ModelSetCommand`, 0.8.1;
  `ModelSystems$ModelChange` answers the change). Since 0.1.35 the model goes with the spawn (`Battle.spawnAs`, in the
  next section, with what the game showed). `clips.json` names it (`"model": "Rpg_Ghoul"`); a fight dresses its units
  by their look, and a check by the role it spawns (`Look.modelOf`). The full boot shows the game's own warning that
  the Ghoul's role names a `HurtHeavy` its model does not have: nothing of ours.

**What a splitting elite leaves takes a seat.** The rules put the two in the fight when the elite falls
(`Fight.theFallen`; health a share of the elite's, no affix). On the stage (`StagePlayer.split`, `arrive`): 0.6 s
after the elite's fall each comes in where it fell (`MOVE arrive`, the elite as `other`, `actions.json`
`small.arrive` 600), its plate up with its health as the elite's goes, and the enemies stand again over the regroup's
0.5 s (`small.regroup`); the blow's hand-off waits until then (its settle starts when they stand, and lasts as after
any blow). A Burn that takes the elite plays it at once and moves the cursor past it. The world
(`Battle.arrive`, `regroup`): each is spawned at the elite's place, held and dressed; a tick later the standing
enemies, in their order, are seated again by `Lineup.again` (the arena and the party's seats kept; for columns
`Stage.enemiesAgain`, the side's columns at the spread whose shot of everyone stands nearest, which with the same
enemies gives the seats `Stage.columns` gave them) and slide to their seats over 0.5 s, facing the party when there;
the overview is fitted again. The enemies' plates are now the shown enemies' in order (`BattleHud.foes`), so a fallen
one gives its place up, and an elite's plate tag says its affix first (`BattleUnit.affix`: Armoured, Swift,
Regenerating, Vengeful, Splitting). `/rpg fight [coop] [armoured | swift | regenerating | vengeful | splitting]
[seed]` makes one enemy an elite as a run's door does (`Run.affix`, from the seed). The fights before 0.1.34 had no
elites; a run's doors bring them (step 4). Held by `StagePlayerTest.whatASplittingEliteLeavesArrivesWhereItFell` and
`RanksTest.theEnemiesStandAgainWithWhatASplitLeft` (the coop fight's Zombie split: five enemies clear of each other
and of the interface).

**Rules v0.3 goes, and the d20 rules take its name** (prompts, "The d20 rules in the game", point 9): the old package,
its tests, its simulator, its data and fixtures are deleted; `dev.fragment.rpg.d20` is `dev.fragment.rpg.rules`, its
data `rpg/*.json` (`export_d20.py` writes there, the same bytes). 187 tests.

**Key bindings of our own** (0.8.1, read with `javap` in its server jar; tried by check 20):
- An asset store, `InputActionDefinition` (path `InputActions`: `Server/InputActions/<Id>.json`; registered in
  `AssetRegistryLoader`). Its keys: `Name` and `Description` (translation keys shown in the game's Controls settings),
  `Scancode` (a key by its place on the keyboard) or `Keycode` (by its letter; not both), `Ctrl`, `Alt`, `Shift`,
  `GamepadButton`, `Interactions` (a root interaction the client starts for a trigger). The keys are
  `com.hypixel.hytale.protocol.InputKey`: A to Z, `Number1` to `Number0`, F1 to F12, the arrows, the keypad (`Kp1`
  ...), Space, Return, Tab and the modifiers; no mouse button. The game ships none (0 in Assets.zip). They reach the
  client as `UpdateInputActionConfigs` with the pack's name.
- The client sends `ClientInputAction` (an action id, a trigger: Started, Completed, Canceled); the server's
  `InputActionPacketHandler` (a world packet handler, so on the world's thread) drops ids it does not know, repeated
  Starteds while held and too many Starteds in a window, and dispatches `PlayerInputActionEvent.Started`,
  `.Completed` or `.Canceled` on the event bus keyed by the action id (`getActionId()`, `getTrigger()`,
  `getPlayerRefComponent()`). We register globally for Started and Completed (`RpgPlugin.onInputAction`).
- A pack's language files: `Server/Languages/<lang>/*.lang`, `key = value` lines and `#` comments; a key's prefix is
  the file's path under the language folder with dots, without `.lang` (`I18nModule.getPrefix`), and every pack's
  entries go into one map (a key defined twice with two values is warned of). Ours is `fragmentrpg.lang`, so its
  keys are `fragmentrpg.input.cell1.name` and so on. The full boot logs "Loaded 10 entries for 'en-US'" for it and
  "InputActionDefinition: 9" among the assets.
- Ours: `FragmentRPG_Cell1` to `9` on `Number1` to `Number9` by scancode ("FragmentRPG: move N"). In a fight a
  Started raises that cell (`Input.key`), as a slot change does, and also when its slot is already in hand; a flip
  on offer still waits for a click. Check 20 logs every one of ours (Started, Completed) with the slot in hand, and
  every slot change, for 40 s. What only the game can show: whether the client still changes the hotbar slot when a
  mod binds the same key, and whether the Controls settings list them under the pack.

### 0.1.34 in the game, and 0.1.35 to 0.1.38: the Ghoul from the first look, a fallen member's words (Dec 12, on 0.8.1)

Played by Claude in RPGTEST, 20:15 to 20:50 Central (the build log's time: his minus an hour), in daylight from
`/time midday` on; the fights are `/rpg fight coop splitting 4006866036`.

**Check 20, the key bindings (0.1.34).** Every number key sent our action, `Started` at the press and `Completed` at
the release, and so did a second press of the slot already in hand (which the game reports nowhere else); a key held
for a second gave one of each. The client still changes the hotbar slot on the same key, some 5 to 35 ms after our
`Started` ("9 presses and 9 releases of our bindings, 4 slot changes seen"): a press that changes the slot reaches a
fight twice, and both raise the same cell. The game's Controls settings list the nine under our pack ("RPG") as
"FragmentRPG: move 1" to "9", each with the game's warning that its key is bound twice, our description as its
tooltip. Nothing else of the game's own controls moved.

**The split, seen (0.1.34).** The Trork Warrior, tagged "Splitting, Burn", fell to the Warrior's Heavy Blow ("6/13
keeps 13 · needs 9"); two Trork Warriors came in where it fell, their plates were added under the others, the enemies
stood again (the log: "the enemies stand again (f r): ...") and the next turns played as before. Also seen: the flip
card naming the Afterglow (0.1.33's mend: "16/3: hit, 22, Afterglow"), and a right-click flipped.

**The Ghoul at the start of a fight.** 0.1.34 dressed it after the spawn, and it lay flat or crawled until its first
move, then stood in our stand (seen by night after its Rend). `/model set Rpg_Ghoul` on the player showed the stand
plays on the client (`/model reset` after). Three builds followed:
- 0.1.35, the model with the spawn: `Battle.spawnAs` gives it to `NPCPlugin.spawnEntity(store, roleIndex, pos, rot,
  Model, TriConsumer)` (0.8.1; the role's index by `NPCPlugin.getIndex`), at a scale drawn as the role's would be
  (`ModelAsset.generateRandomScale`), so the holder has that `ModelComponent` before it is added
  (`RoleBuilderSystem` keeps a model that is there; both callbacks are null-checked). A role with no model of ours
  spawns by `spawnNPC` as before. Still flat at the start.
- 0.1.36, `Battle.settle`: `AnimationUtils.stopAnimation(ref, slot, true, store)` on the Action and Status slots as a
  unit is held. At the start the Ghoul now climbed out of the ground again and again (its model's `Spawn` set: two
  clips, `Spawn` and `Spawn2`, weights 3 and 1, BlendingDuration 0) until its first move. What plays that set: the
  predators' template (the Ghoul's role is a variant of it) plays animations only on the Status slot (day and night
  flavours, `Alerted`, a threat), and no class of the 0.8.1 server names a Spawn animation, so it is the client, as a
  creature first shows; held, it never ends. A stop sent with the spawn reached the client before the creature did.
- 0.1.37, `Battle.settleSoon`: the two slots are stopped again 0.3 s (`Battle.SETTLE_MS`) and 1 s after a spawn, for
  every unit of a fight and what a split leaves, unless a clip of the fight has been played on it by then
  (`BattleUnit.clipped`, set by `ClipCue`); a check's creatures get the same two stops (`Checks.spawn`). **Seen 20:42
  Central: the Ghoul stood in our stand at the first look, 1.2 s after the command, and through the overview, the
  Healer's and the Warrior's blows (its hurt), its own Rend on the Tank (a natural 20) and after.** The other
  creatures stand as before.

**0.1.38: a fallen unit's words go with it.** `StagePlayer.down` cleared what the stage held as shown without telling
the world, so a fallen member's row kept its words: a Taunt (seen in 0.1.33's fight) and a NUMB (20:43: the Tank,
numbed by the Ghoul's Rend and felled before its turn). Now every word that was on gets its `keyword-off` cue at the
fall. `BarTest.whatTheScreenShowsIsWhatTheRulesSay` follows the cues alone (it no longer clears a unit's words at its
fall) and holds that a fallen unit carries none; at first it failed on a Burn that went with a Trork Warrior, so its
case is met in the rules' fights. Installed 20:50 Central; a fall with a word on has not been seen in the game yet.

### A whole run in the game: 0.1.39 to 0.1.45 (Dec 12, step 4 of the plan; basic looks)

**The road** (`dev.fragment.rpg.stage.Road`, no Hytale): a run between its fights as the party meets it. It goes
through the rules' own steps (`Run.doors`, `enter`, `done`, `rest`, `drink`, `walk`) and asks one question at a time:
DOORS (two doors by their tells, or one way on, "Onward", where an act's mini-boss or boss stands), FIGHT (the world
plays what `enter` gives and hands it to `done`), REST after a win (Camp, Breather, Go on; a closed one is veiled and
says why), DRINKS (a potion for a member who stands hurt, until "Walk on"; passed by with no potion or nobody hurt),
OVER. An act's boss leaves a feast: its camp is taken at once. Every number a card shows is the rules' (`Rules`:
`FOOD_ELITE`, `TRAP_DC`, `TRAP_HURT`, `SHRINE_HEAL`, `BREATHER_HEAL`, `GETUP`, `POTION`, `POTION_BUY`, `POTIONS_MAX`,
`DICE_PER_CAMP`). It says what happened once (`news`): a level, a camp, a breather, a feast, a checkpoint, a trap, a
shrine, the Dungeon's dice spent here (stronger enemies, an ambush), a loss back at the checkpoint, the end.
`RoadTest` plays 24 whole runs (both parties, seeds 1 to 12) through the road with the simulated player's choices,
the fights answered as the world answers them, and holds each equal to `Run.play` on the same seed: won, cleared,
losses, level, minutes, food, potions, dice, the tally, doors and powers. So a run in the game is the rules' run.

**The world** (`Battle` with a `road`; `Roadside`):
- `/rpg run [coop] [seed]` (`Battle.startRun`): the model's own parties (coop: the Tank, the Warrior, you the Mage,
  the Healer; else you the Mage with a Bear, a Wolf and an Owl), two losses allowed as the simulator plays it. The
  player plays the Mage wherever it sits (`Battle.playerSeat`; until now the first seat).
- Between fights (`State.ROAD`) the party stands on the arena, the rail and the enemies' plates go, and the
  question takes the skill bar (`Roadside`): one cell a choice, centred and keyed 1 to n (the bar's own cells,
  moved, re-keyed and hidden by the seven properties; given back once the bar is down), its card beside it, the
  stage and the question on the ribbon, food, potions and the Dungeon's dice at the card's foot. A key or a click
  on a cell raises a choice; a click anywhere else or on the raised cell takes it (a key never takes one: a key
  press reaches us twice, as our binding and as the slot's change). Pictures: `look.json` `kit.road`, the kit's
  own stand-ins (a skull for an elite, the potion for a treasure and a breather, the bite's jaws for a trap, the
  shield for a shrine, the inferno for a camp, the shot's arrow for going on) until the art pass paints the road's
  own. `UiMarkupTest.theRoadsCommandsHitTheMarkup` draws every question of six whole runs.
- A fight of the run (`beginFight`): the rules draw its enemies; they spawn; the formation is laid again for
  everyone there (the player does not move: the arena is found from the hero's seat; the others walk to their new
  seats over 0.9 s); the fight plays as a fight of `/rpg fight` does, on the run's supplies. Its end
  (`afterFight`): `Road.done`, the bodies and whatever still runs go, and the party is bound again (`rebind`):
  a level-up, a camp's growth and a loss's checkpoint each give the run new units, so each member's entity, place
  and lying are handed to its new unit, whoever the rules stood up stands, whoever is down lies, and the plates
  are drawn again. A run's fight cannot be refused for a seat over a hole: it is noted and stands at the arena's
  height. The run's end (`endRun`): Victory or Defeat on the ribbon for 6 s, then everything is put back.
- `/rpg win`, a tester's tool: the fight in hand is won at once (every enemy at 0 with no affix, the waiting member
  guards). `/rpg stop` ends a run.

**Clicks** (0.1.39 to 0.1.44). In the run's first fights clicks on the two wolves went missing: the server never
got them, where clicks on the ground beside them and on the Trork did. 0.1.43 logs every click and key a fight is
sent (`RpgPlugin`: the point, what the game names, the slot in hand, the state). The cause was not found: clicks
on the same wolves at the same points arrived in 0.1.44, with the slot in hand changed or not, once a notification
of Windows (OneDrive's) that had stood at the screen's lower right from 21:50 his time was gone. What stays:
- `Input.unitAt` (0.1.41): where the game names no creature, or one of the side the move is not for (a member
  standing in front of the enemy aimed at), a click is read against the picture: the camera's picture now
  (`BattleCamera.picture`, by the glide's law) and each unit's box at its seat (lying if down), projected by
  `Stage.onScreen`; of boxes it is on, the one whose middle it is nearest in each box's size.
  `RanksTest.everyUnitStandsOnTheScreenWhereAClickFindsIt`.
- `Input.plateAt` (0.1.43): a click on an enemy's docked plate or a member's row aims at its unit, wherever it
  stands. `BattleHud.foeRects` is held to the places `foes()` draws (`UiMarkupTest.aPlatesClickPlaceIsWhereThePlateIs`).
  The card says "Click an enemy or its plate".
- A fight's units are Intangible (`Battle.spawn`, 0.1.42): meant to let the pointer pass through them; the game
  still names them under it. Kept, as for a prop and a bolt; a check's units are not.

**Seen in his game** (RPGTEST, 21:13 to 22:02 Central): the road before the first fight, doors by key and by
click, the party walking to a new fight's seats, the fight, `/rpg win`, Rest (Camp, Breather, Go on; the breather
veiled until the next camp), Potions for the hurt (drunk, and the road walking on when the last is gone), level-ups
2 to 6 on the plates, an elite door's food, a shrine, the mini-boss's Onward and its checkpoint, the Dungeon's dice
(1 spent at stage 5; 5 at act 1's boss: an Armoured Trork Chieftain, a Swift Wolf, a Regenerating Zombie and an
ambush), the feast, and act 2's first doors at level 6 (seed 3, coop). Not seen in the game yet: a loss and its
checkpoint (the rules' runs hold it), a trap, the run's end.

**0.1.46 and 0.1.47: a fifth skill is a pick** (Angel, Dec 12, 22:06 his time). Where a level brings a hero a skill
past the bar's four (`Run.learning`, the rules' side above), the road's step is LEARN: before the doors where the
level came with them, or before the potions where a camp brought it. One cell a skill the hero may let go, its four
in the bar's order and the new one last (tagged "new"), each with its own picture as the bar shows it (`Road.SKILL` +
the rules' name; `Roadside.piece` reads `look.json` `kit.moves` as `Deck.skillPiece` does, the Strike's where a
skill has no picture yet, which is every skill of the Tank, the Warrior and the Healer today), the card "Let X go" by
the hero's name with where the new one goes ("Instead: Sunder, on key 3") and its mana, the ribbon "Let one skill
go". A card's label holds about nine letters: 0.1.46's "In its place" was cut in the game, and 0.1.47 says
"Instead" (`RoadTest` holds the question's labels to eight). The road says who learns what once, and what each pick
did ("Tank lets Taunt go: Hold the Line takes key 3"); a second hero's question follows, then the doors or the
potions. `RoadTest.theRoadAsksWhichSkillToLetGo` walks a run to level 9 and answers three heroes; `byRoad` answers
LEARN as the simulated player does, so the road's runs still equal `Run.play`'s; `UiMarkupTest` draws the
question's cells and card in its six runs.
- `/rpg skip <stage>` (a tester's tool, `Battle.skipTo`): from the road's question, the stages before that one are
  won by the rules alone, with no creature in the world (the first door, the fight won by a player who guards with
  every enemy at 0, going on, an act's boss's feast, no potion), and the road shows the first question on the way to
  that stage (the rest after the stage before it), or a hero's question to let a skill go where one comes first.
- **Seen in his game** (Dec 12, 23:53 to 00:00 his time; `/rpg run coop 3`, `/rpg skip 16`, Go on): "Level 9: the
  party grows", the Tank's question (Shield Bash, Taunt, Bulwark, Slam, Hold the Line), Taunt let go by two clicks
  ("Hold the Line takes key 3"), the Warrior's Rally by the key 4 and a click on the ground ("Sunder takes key 5"),
  the Healer's new Sanctuary let go ("the bar stays as it was"), then stage 16's doors; in its fight the Warrior's
  bar read Strike, Heavy Blow, Cleave, Shatter, Sunder, the Healer's Strike, Mend, Smite, Circle, Ward, the Tank's
  Strike, Shield Bash, Hold the Line, Bulwark, Slam. 0.1.47's card was looked at the same way.

### A run that saves: 0.1.48 and 0.1.49 (Dec 13, milestone 2 of the main tab: "a run that saves after every stage")

**The rules' side** (no Hytale). `Run.toJson()` writes the run between two fights (`SAVE_VERSION` 1): the heroes and
allies by name, the losses allowed, the random stream's state (`Rng.state()`, written as a string: a long does not
fit the 53 bits of a JSON number), the level, the stage in hand, the losses and where they fell, the minutes, the
flags (over, begun, resting, rested), the doors offered and the one taken, the dice spent there, the Dungeon's
dice, the breather, the supplies, the tally, each member's health, Signature charge, flips, power uses, sidesteps
and bar, the heroes' questions still to answer (`Learn`), and the checkpoint. `Run.fromJson` makes a run that draws
on from there as the saved one would; a file of another shape is refused, not misread; a run with a fight in hand
is not written. `Road.toJson`/`fromJson` add the question (never FIGHT), the doors, the door taken, the words still
to say, the level for "Level N" and where a skill's question leads; `Road.stageNumber()` names the stage.
`RunSaveTest` plays 24 whole runs through the road, writes each to text and reads it back at every question (over
1,000 questions), and ends each as `Run.play` does on the same seed, field for field and member for member; a road
read back writes the same text again.
**The world's side.** `RunSaves`: one file a player, `runs/<uuid>.json` in the plugin's data folder
(`PluginBase.getDataDirectory()`, read in 0.8.1 with javap; `Hotbars.dir` holds it). For a world the game opens
that folder is the world's own: `UserData/Saves/RPGTEST/mods/Fragment_RPG/runs/`. A file holds the seed, the
party's kind, the stage and the road; it is written whole and then moved into place, deleted when the run ends,
and set aside as `.bad` if it cannot be read (`RunSavesTest`). `Battle` writes it at every new question (`toRoad`,
`roadStepped`) and deletes it in `endRun`; `/rpg stop` keeps it and says where. `/rpg run` goes on with a saved run
(`Battle.continueRun`: laid where the player stands, at the question it was saved at); `/rpg run new [coop]
[seed]` starts another in its place; any other words are refused while a run is saved, so a long run is not lost
to a typed command. A fight in hand is not saved: a player who leaves in one comes back to the question before it,
with the same doors and the same draws, so the same door leads to the same fight.
**Seen in his game** (Dec 13, 00:17 to 00:26 his time; 0.1.48, then 0.1.49): `/rpg run coop 3`, `/rpg skip 7`, the
file on disk at stage 7 (the rest, level 3, health 96, 66, 54 and 60, food 3); the world left and opened again;
`/rpg run coop 3` refused ("A run is saved at stage 7 ..."); `/rpg run` went on at the same question with the same
party, food, potions and dice; Go on gave level 4 and stage 7's doors, and the file followed; 0.1.49 read 0.1.48's
file and says on `/rpg stop` where the run is saved. The plates' mana between fights shows a fresh unit's after a
run goes on (mana starts fresh in every fight, so the rules are untouched).

### Styles in the Java rules and on the road: 0.1.50 (Dec 13, Angel's four calls; basic looks)

**The rules' side** (no Hytale; equal to `rules_d20.py` on the 50 fight logs, every table, the run lines and the
run log). `UnitDef.Style`: the eight styles with their shown names; a class's pair is `classes.json` `styles`
(`export_d20.py` writes it from the model's `STYLE_OF`), in the model's order. Every number is a rule of
`rules.json` (`STYLES`, `STYLE_FROM`, `FIRE_FROM`/`TO`, `ICE_LOSE`, `ICE_FROM`/`TO`, `BERSERK`, `BERSERK_AT`,
`BERSERK_BOTH`, `SMITE`, `CRUSADE_COVER`, `JUG_ARMOUR`, `JUG_MAX`, `SEER_LOW`, `SEER_HIGH`); the model's held
drafts (`JUG_DMG`, and `JUG_ARMOUR=0`'s d4s) have no twin and `export_d20.py` fails if they change.
- `Unit.style` is kept for the run (`carry` keeps it at a level-up); within a fight `smote`, `dawn`, `fate`,
  `steps`, `blows`, `jugh` and `lowest`; `opp` is the other side (the Ice Mage's chill reads it), `kept` the Seer's
  dice (`Supplies.kept`, the run's own list, given to her as a fight starts).
- `Dice.rolled`: a Crusader beside a party member raises what a blow needs by `CRUSADE_COVER`; each blow that hit
  the Juggernaut by `JUG_ARMOUR`; two dice for the Berserker's own attacks and (`wildAgainst`) against him while he
  is under `BERSERK_AT`; the Dawn Priest's Smite on two dice after a mend; a creature an Ice Mage chilled
  (`iced`) keeps the lower die and draws no Chill d4. `stepsIn`: the Warden for either rank. `damage`: the
  Berserker's `BERSERK` under `BERSERK_AT`.
- `Fight`: the Seer places a kept die of `SEER_LOW` or less as her turn starts (`place`: on the enemy whose shown
  attack `Dice.expect` puts highest, the lower seat on a tie) and a kept die of `SEER_HIGH` or more is her own next
  attack's roll (not a Daybreak's: the model's `daybreak` draws its own); a placed or kept die is the roll and
  nothing is drawn for it. `finish`: a frozen swing (`ICE_LOSE` or less on an iced creature's kept die) loses the
  action before anything lands; the Crusader's smite once a fight (a crit, a big foe, or a blow it makes a kill;
  as light, so a Zombie stays down); the Fire Mage's and the Ice Mage's set faces (a spell, the target still
  standing); a burning creature the Fire Mage kills passes its Burn on (`spread`: the first of its side in its rank
  that stands, else the first that stands). A mend of the Dawn Priest's (a heal, a revival or her Vigil) sets
  `dawn`; her Smite spends it. `Result.deeds` holds the deeds a fight saw (the Seer's is a camp's), and `frozen`,
  `smites`, `spreads`, `fates`, `placed`, `faceBurns`, `faceChills`, `dawnSmites` count what styles did.
- `Run`: after a won fight from `STYLE_FROM`, and at a camp that is the third from it, each hero with no style whose
  class has a deed in hand is offered (`offer()`: `Offer(member, styles)`, both of a pair if both deeds were done,
  in the class's order). `become(style)` answers, null for "Not now"; nothing goes on while an offer stands (the
  rest, the next door, walking on refuse), and a Healer made a Seer at a camp rolls her two dice then, as the model
  does after its `take_styles`. `startIn(member, style)` before the first stage is a style the player unlocked (the
  game's part, not built yet). The checkpoint keeps the styles, the camps counted and the kept dice. A saved run is
  shape 2 (each member's style, the camps, the kept dice, open offers, the tally's styles); shape 1 is read as a run
  with none of them.
- `Player.style` is the pick: by default the first offered, which is the simulated player's. `Run.settle` answers
  the skills to let go and then the offers; `Run.play` and the simulator settle after every fight.
- `FightLog`: `hit(..., smitten)` (its default tells the five-word `hit`), `frozen`, `placed`, `spreads`, `byFace`;
  `TextLog` writes each in the model's words.

**The world's side.** `Road.Step.STYLE`, after a win (before its rest or an act's feast) and after a camp (before
the potions): a cell for each style offered, its card the rule in the rules' numbers, and "Not now" last; the
pictures are skills' of the class until the art pass (Fireball, Frost Bolt, Heavy Blow, Smite, Mend, Ward, Taunt,
Bulwark; "Not now" the road's Go on). `/rpg skip` stops at an offer as at a skill to let go. The stage plays a
frozen swing as a miss on its target with the word "Frozen N", a smite's hit as "Smite N", the Seer's placed die as
"Seer's N" over the enemy as her turn opens, and a set face's keyword as the move's own. A hero's plate shows its
style in place of "Hero" (`Battle.role`). Not built: a record per player of the styles unlocked, a new run started
in one, and the Seer's dice and the smite as the player's own choices (they fire by the model's player's rules).
**Boots** (0.1.50, on the PC): validation exit 0, no `FAIL`; a full boot on a copy of RPGTEST exit 0, the plugin
up and down. Installed with his world closed; not seen in his game yet. A style comes from stage 10 on: `/rpg run`,
`/rpg skip 10`, then a fight whose deed is done (a Mage's fire spell that kills is the quickest).

## Engine levers for P3 (read 2026-11-29 in the 0.7.7 jar)

Read with `javap` (`-p` for fields); none is used yet, so each needs its first try in the game.

| Lever | 0.7.7's name |
|---|---|
| The lens | `ServerCameraSettings.baseFov` (a `Float`; tried Nov 30: the vertical angle in degrees, "Checks 10 and 14") and `depthOfField` (`DepthOfFieldSettings`: `nearBlurry`, `nearSharp`, `farSharp`, `farBlurry`, `nearBlurMax`, `farBlurMax`) |
| Camera shake | the packet `protocol.packets.camera.CameraShakeEffect(int cameraShakeId, float intensity, AccumulationMode mode)`; shakes are assets (`UpdateCameraShake`); the classes `Damage.CameraEffect` and `asset.type.camera.CameraEffect` exist (not read yet) |
| What an entity effect can do | `asset.type.entityeffect.config.ApplicationEffects` fields: `entityBottomTint`, `entityTopTint`, `entityAnimationId`, `particles` and `firstPersonParticles` (`ModelParticle[]`), `screenEffect` (a String), `soundEventIdLocal`, `soundEventIdWorld`, `modelVFXId`, `movementEffects`, `abilityEffects`, `horizontalSpeedMultiplier`, `knockbackMultiplier` |
| A particle system on a model | `asset.type.model.config.ModelParticle` fields: `systemId`, `targetEntityPart`, `targetNodeName`, `color`, `scale`, `rotationOffset`, `detachedFromModel`, `clearParticlesOnRemove` (so one system can be tinted and sized for each use, and tied to a node) |
| An outline or a fade on a model | `asset.type.modelvfx.config.ModelVFX` fields: `switchTo`, `effectDirection`, `animationDuration`, `loopOption`, `curveType`, `highlightColor`, `highlightThickness`, `useBloomOnHighlight`, `useProgressiveHighlight`, `postColor`, `postColorOpacity`, `opacity` |
| The game's interface parts | `HudComponent`: Hotbar, StatusIcons, Reticle, Chat, Requests, Notifications, KillFeed, InputBindings, PlayerList, EventTitle, Compass, ObjectivePanel, PortalPanel, BuilderToolsLegend, Speedometer, UtilitySlotSelector, BlockVariantSelector, BuilderToolsMaterialSlotSelector, Stamina, AmmoIndicator, Health, Mana, Oxygen, Sleep, Abilities, BossBar |
| Big titles, a boss bar | `server.core.util.EventTitleUtil.showEventTitleToWorld(Message, Message, EventTitleStyle or boolean, String, float, float, float, World)`, `showEventTitleToUniverse(...)`, `EventTitleConfig`; packets `ShowEventTitle`, `HideEventTitle`, `UpdateBossBar` (the rest not read yet) |
| Sounds | `SoundUtil.playSoundEvent2dToPlayer(PlayerRef, int, SoundCategory, float volume, float pitch)`, `playSoundEvent3d(...)`, `playSoundEventEntity(...)` |
| Music | `AmbienceFX` assets with `AmbienceFXMusic`; the fishing notes name `ForcedMusicTracker.setCurrentContainerIndex(int)` and `MusicContainer` (untried there too) |

From the fishing plugin, proven in the game (its tech plan has each): beams between entities (`BeamComponent`,
`AttachedBeam.toEntity`), our own particle systems and sounds, 9-slice backgrounds in markup
(`Background: (TexturePath: ..., Border: n)`), textures set from Java (paths relative to `Common/UI/Custom/`),
`ProgressBar.Value`, sprite sheets that run by themselves in a HUD (`Sprite { TexturePath; Frame; FramesPerSecond }`,
from frame 0 when the HUD is built), and the two fonts.

## More clips and parts for Hytale's own creatures (read 2026-11-30 in the 0.7.7 jar; untried in the game)

Angel, Nov 30: can a creature be given more animation than it has (an acid breath, a boss's Last Rend), and can we
add to Hytale's models? What the notes above already hold, and what the jar adds:

- A creature's attack clips are not in its model. They are in an item-animation set, an asset of its own
  (`Server/Item/Animations/...json`: a clip name to a `.blockyanim` path), and a clip of any set is played on any
  entity by naming the set: `AnimationUtils.playAnimation(ref, AnimationSlot, String itemAnimationsId, String
  animationId, boolean sendToSelf, accessor)`. P2 plays Hytale's sets this way (`Wolf_Black_Default:Bite`).
- One clip's entry (`protocol.ItemAnimation`) carries `thirdPerson`, `thirdPersonMoving`, `thirdPersonFace`,
  `firstPerson`, `firstPersonOverride`, `keepPreviousFirstPersonAnimation`, `speed`, `blendingDuration`, `looping`,
  `clipsGeometry`. A set (`protocol.ItemPlayerAnimations`): `id`, `animations`, `wiggleWeights`, `camera`,
  `pullbackConfig`, `useFirstPersonOverride`.
- A model asset (`asset.type.model.config.ModelAsset`) carries `model`, `texture`, `gradientSet`, `gradientId`,
  `animationSetMap`, `particles` (`ModelParticle[]`), `trails`, `light` (`ColorLight`), `defaultAttachments`
  (`ModelAttachment[]`: `model`, `texture`, `gradientSet`, `gradientId`, `weight`), `randomAttachmentSets`, `minScale`,
  `maxScale`, `icon`. An NPC action can change an attachment (`npc.corecomponents.audiovisual.ActionModelAttachment`).
- A particle system can be tied to a named part of a model: `protocol.ModelParticle` has `systemId`, `scale`, `color`,
  `targetEntityPart`, `targetNodeName`, `positionOffset`, `rotationOffset`, `detachedFromModel`.

So four ways to more animation, cheapest first, none of which ships or changes a file of Hytale's:

| Way | How | What is proven | What is not |
|---|---|---|---|
| Use what a creature has and a fight never shows | Play the model's own set by name: the wolf's Threaten, SniffAir and Greet (its Howl is its cast already), the bear's Roar, the Trorks' Enraged, Taunt, Rally, Kneel and four dashes ("The 16 creatures' models"); and the attack clips `clips.json` leaves out (the bear's SwipeRight, the Zombie's SwingDouble) | P2 does it (`clips.json`) | - |
| Re-time or borrow | A set of ours whose entries name Hytale's own clip files, with our `speed` and `blendingDuration`: a Roar held twice as long as a wind-up; a relative's clip on the same skeleton (the Skeleton Elite's DownstrikeCharging, DownstrikeLeap and FlowingSlashes for a skeleton boss: known by their names only, not yet watched) | Hytale's sets played on creatures (P2); a set of ours on a model of ours (the fishing bosses) | A set of ours on a creature of Hytale's; whether a relative's clip fits (the parts must share names) |
| Write a clip | A `.blockyanim` of ours keyed to the creature's own part names (read from its model in place), in a set of ours. The file must sit under `NPC/` or `Characters/` (the fishing notes). The fishing tools write and audit clips (`blocky.Anim`, `AbsAnim`, `anim_audit.py`: a rotation key is a change from the rest pose) | Our clips on our models (two boss fights) | Our clip on Hytale's skeleton; how well a clip of ours holds up beside Hypixel's own |
| Add parts | A model asset of ours that names Hytale's model and texture by path and adds `defaultAttachments` of our own art (a boss's blades, a crown, sacs that glow), a `light`, a scale; a role of ours as a variant of Hytale's with that appearance | Our own model assets and roles (fishing) | An attachment of ours on Hytale's skeleton |

What cannot be done without shipping a changed copy of Hytale's file, which the rules forbid: new bones in a model
of theirs. A clip moves only the parts a creature has.

A spell is more than its clip. An acid breath is a wind-up (the head back: a clip the creature has, re-timed, or one
of ours), a cone of particles tied to the head's part so it follows the head (`targetNodeName`), a tint and a sound,
the camera, and each target's own reaction. The clip is the smallest share of it.

One check settles the unknowns before any move is built on them (a prompt's stub is in `docs/prompts.md`, "check
13"): on a wolf, a set of ours with (a) Hytale's Howl at half speed, (b) one clip of ours, a short nod written
from the wolf's part names, and on a skeleton (c) the Skeleton Elite's DownstrikeCharging; then a particle system
tied to the wolf's head part.

## Light, shadow and time (read 2026-11-30 in the 0.7.7 jar; the hour was tried the same night: "Checks 10 and 14")

Angel, Nov 30, on the third pass: better, "maybe shadows". The three fights so far were played at noon (the world's
time was set to it for the recordings): every shadow lies under its unit and the floor is evenly lit. The jar has:

| Lever | 0.7.7's name |
|---|---|
| One player's own time of day | The packets `protocol.packets.world.UpdateEditorTimeOverride(InstantData gameTime, boolean paused)` and `ClearEditorTimeOverride`. The game's own trigger volumes send them to one player: `builtin.triggervolumes.effect.builtin.TimeEffect` has `targetHour`, `durationSeconds`, `pauseOnComplete`, `playerOnly` and a private `applyPlayerOnly(...)` |
| The sun | `server.core.universe.world.ClientEffectWorldSettings`: `setSunHeightPercent`, `setSunAngleRadians`, `setSunIntensity`, `createSunSettingsPacket()` (an `UpdateSunSettings(heightPercentage, angleRadians)`) |
| Bloom and sun shafts | The same class: `setBloomIntensity`, `setBloomPower`, `setSunshaftIntensity`, `setSunshaftScaleFactor`, `createPostFxSettingsPacket()` (an `UpdatePostFxSettings(globalIntensity, power, sunshaftScale, sunIntensity, sunshaftIntensity)`). `World` uses the class |
| Slow motion | `World.setTimeDilation(float, ComponentAccessor<EntityStore>)` (static); the packet `protocol.packets.setup.SetTimeDilation(float timeDilation)`. Tried Dec 5: the packet to one player stops that player's picture ("A hit's stop, the hero's shove") |
| Weather | `UpdateWeather(int weatherIndex, float transitionSeconds)`, `UpdateEditorWeatherOverride(int weatherIndex)` |

So a fight can be lit: the player in it sees an hour of our choosing, held still, with a low sun that lays every
unit's shadow long across the floor, and the world's clock is untouched. These are the game's own shadows; nothing is
drawn. `design/render/real3.py <folder> turn hewn sun` fakes the look on a frame for a proof (each unit's shape laid
on the floor from its feet). Not known: what the sun's two numbers mean, whether the client honours them outside
the editor, and what bloom does to our effects. P3.1's prompt has the check (14).

## Hytale's own sources and docs, Update 8 and what Update 9 changes (read 2026-12-16)

Gathered by research agents on Dec 15 and 16 and then checked at the source where a line says "checked". The whole
write-up is the design doc's tab "Tools and research" (`docs/design/tools-and-research.md`). No name below has been
through `javap` yet: do that before a name is used.

- **A sources jar sits beside the server jar** in maven.hytale.com from Update 8 on (Update 8 notes, 2026-12-10):
  `com.hypixel.hytale:Server:<version>:sources`. Checked: `Server-0.8.1-sources.jar` (11,572,724 bytes) and
  `Server-0.8.2-sources.jar` (11,573,157) answer 200. Read it for names and Hypixel's comments. It is Hytale's file:
  never committed, and no text out of it goes into the repository. `javap` on the jar we run stays the proof.
- **docs.hytale.com** is Hypixel's own (answers the shell): `/api/` is a Javadoc titled "Hytale Server API 0.8.2",
  `/assets/` a reference of each asset type's fields generated from the server's codecs (read by the agent: input
  actions, models, particle systems, camera effects). Read the asset's page before a ModelVFX, an entity effect or a
  particle system is written.
- **The repository lists five versions** (checked: 0.5.10, 0.6.9, 0.7.7, 0.8.1, 0.8.2; last updated 2026-12-14).
  The RPG builds against 0.8.1, the fishing plugin against 0.7.7. An agent read in Hytale's server manual that only
  the last five releases are kept; the page refuses the shell, so that is not confirmed. If so, 0.7.7 leaves three
  releases from now and 0.8.1 four.
- **Hypixel's Custom UI reference** is in the repository HytaleModding/site (MIT, checked in a clone):
  `content/docs/en/official-documentation/custom-ui/type-documentation/{elements,enums,property-types}`, 46 element
  pages (among them `sprite`, `progressbar`, `circularprogressbar`, `hotkeylabel`, `assetimage`, `sceneblur`), each
  with its properties and events; the site says the text is "provided to us by Hypixel Studios Canada, Inc." It calls
  a custom HUD "Display-only (no user interaction)" and a page the thing that takes input, which fits our clicks by
  the screen point. It does not say which properties a HUD accepts as against a page: check 11's rule stands (one
  untried construct a trial, Angel told first). A table scraped from it could let `UiMarkupTest` hold our markup to
  the documented properties of each element.
- **Update 8** (notes of 2026-12-10), what touches us: `World.scheduleAfter` and `HytaleServer.SCHEDULED_EXECUTOR`
  are gone for `getTaskRegistry()` (both plugins already go through their `Compat` class: checked by grep);
  `PluginBase.registerInputAction` and `PlayerInputActionEvent.Started/Completed/Canceled` are the documented form of
  what check 20 found; an EntityEffect has `ModelAttachments` and `CosmeticsToHide` (a model on a bone for the length
  of an effect); `UpdateBossBar` takes a Progress from 0 to 1; `Nameplate.setColor`; the Goblin and the Skeleton have
  `Hurt_Heavy`; time dilation also scales NPC cooldowns; `.ui` markup nested deeper than 256 levels now fails with a
  markup error; the server-side Noesis UI (`UIPage`, `UIHudWidget`) is "still work in progress".
- **Update 9** (pre-release notes of 2026-12-10; checked in the saved page): "The server now uses Java 27 to run", so
  the VM's boots need a Java 27 (fetching it needs Angel's word) and the build may; a manifest without a `Group`
  field is skipped (both ours have `"Group": "Fragment"`: checked); a server cannot read a player's key bindings; the
  client skips a server's one-shot particle effects when its particle limit is full (a prop is no particle); a packet
  with an EntityEffect, a ModelVFX or a ParticleSpawner without an Id fails on write.
- **A picture sent to a running game** (untried, an idea only): HyUI's `assets/DynamicImageAsset.java` (a file under
  an MIT header inside an LGPL library built for game 0.5; checked in a clone) registers fixed paths
  `UI/Custom/Pages/Elements/DynamicImageN.png` and sends new PNG bytes to one player with the setup packets
  `AssetInitialize`, `AssetPart`, `AssetFinalize` and `RequestCommonAssetsRebuild`. If it works on 0.8 a texture
  could be seen without a rebuild. A trial needs Angel's word and goes the way of check 11; no code is copied.
- **The official Blockbench plugin** (JannisX11/hytale-blockbench-plugin, GPL-3.0, v0.12.0, last commit 2026-12-04):
  `src/validation.ts` has `MAX_NODE_COUNT = 255`, and its source is the written rule for `.blockymodel` and
  `.blockyanim`. Read only: nothing of it is copied into our tools.
- **Hypixel's art rules** ("An Introduction to Making Models for Hytale", Thomas Frick, 2025-12-22): 64 px a unit for
  characters and what they hold or wear, 32 px for blocks and props, texture sides in multiples of 32; cubes and flat
  quads only, a part stretched by 0.7 to 1.3 at most; flat blocks with a pencil, volume with a soft brush inside
  them, a few hard highlights; "too flat" and "too blurry" (a large texture scaled down) are the two named faults; no
  pure black or white, shadows with a hue; shading Standard for solids, Flat for creatures, Fullbright for what
  glows. The tab has a checklist of numbers a drawing script could be held to.

## Names read in Assets.zip and the server jar on 2026-12-16 (game 0.8.1)

Read in place on the PC with Python's `zipfile` (`~/game/Assets.zip`, 64,657 entries) and with `unzip -l` on
`Server-0.8.1.jar`. Names only; no model, clip or role body was read yet for any creature we do not use.

- **Essences** (items): `Ingredient_Fire_Essence`, `Ingredient_Ice_Essence`, `Ingredient_Lightning_Essence`,
  `Ingredient_Life_Essence` (with crop variants), `Ingredient_Void_Essence`, `Ingredient_Water_Essence`. There is
  no earth and no wind essence.
- **NPC roles**: 1,149 files under `.../NPC/Roles/` (folders `_Core`, `Intelligent`, `Undead`, `Creature`, `Aquatic`,
  `Void`, `Boss`, `Avian`, `Elemental`). By faction, the plain role names:
  - Golems: `Golem_Crystal_Earth`, `Golem_Crystal_Flame`, `Golem_Crystal_Frost`, `Golem_Crystal_Sand`,
    `Golem_Crystal_Thunder`, `Golem_Firesteel`, `Golem_Guardian_Void`.
  - Scaraks: `Scarak_Broodmother`, `Scarak_Defender`, `Scarak_Fighter`, `Scarak_Fighter_Royal_Guard`, `Scarak_Louse`,
    `Scarak_Seeker` (and `Dungeon_Scarak_*` twins).
  - Outlanders: `Outlander_Berserker`, `Outlander_Brute`, `Outlander_Cultist`, `Outlander_Hunter`,
    `Outlander_Marauder`, `Outlander_Peon`, `Outlander_Priest`, `Outlander_Sorcerer`, `Outlander_Stalker`.
  - The Void: `Crawler_Void`, `Eye_Void`, `Larva_Void`, `Void_Spectre`, `Golem_Guardian_Void`, `Bear_Voidtaken`
    (with `Template_Bear_Voidtaken_Boss`).
  - Skeletons: `Skeleton_Burnt_` Alchemist, Archer, Gunner, Knight, Lancer, Praetorian, Soldier, Wizard;
    `Skeleton_Sand_` Archer, Archmage, Assassin, Guard, Mage, Ranger, Soldier.
  - Zombies: `Zombie`, `Zombie_Aberrant` (with `_Big`, `_Small`), `Zombie_Burnt`, `Zombie_Frost`, `Zombie_Sand`.
  - Others seen: `Yeti`, `Fen_Stalker`, `Ghoul`, `Emberwulf`, `Fox`, `Hawk`, `Wolf_Black`, `Wolf_White`,
    `Bear_Grizzly`, `Bear_Polar`, `Owl_Brown`, `Owl_Snow`; Goblins (`Goblin_` Burner, Glutton, Guardian, Lobber,
    Miner, Scrapper, Turret, Mace, as `Dungeon_` and `Coffer_` roles); Ferans (`Feran_` Burrower, Civilian, Cub,
    Longtooth, Sharptooth, Windwalker); Kweebecs (`Kweebec_` Elder, Merchant, Razorleaf, Rootling, Sapling,
    Seedling, Sproutling); Trorks beyond the ones we use (Hunter, Sentry, Shaman by their instruction files).
- **Server classes** (packets, by `unzip -l`): `protocol.packets.camera.PlayCameraSequence`,
  `CameraSequenceKeyframes`, `CameraSequenceComplete`, `RequestCameraSequenceKeyframes`;
  `protocol.packets.interface_.UpdateBossBar`; `protocol.packets.world.UpdateBlockDamage`, `UpdateBlockDamages`,
  `CancelParticleSystems`; `builtin.encountermanager.EncounterBossBarState`. None is used by us yet and none was
  tried in the game: the presentation lane's spec (`docs/review-2026-12-16/presentation/SPEC.md`) says what each
  would give.

## Not verified yet

- That `Battle.pose` makes held units stand idle and run while they slide (0.1.1, untried in the game).
- That clips played with "send to self" show on the player's own character, and that hits with the player as their
  source show their numbers (0.1.1, untried).
- How the client draws a move made a tick at a time, at any speed: check 3 in 0.1.1 shows three.
- Which set each of the 16 creatures plays its attacks from, for the ones with no set under their own name.

## Hardening pass, night of Dec 16 (branch night/j1; read off the 0.8.1 server jar by javap, not seen in the game)

- **Command permissions** (`com.hypixel.hytale.server.core.command.system.AbstractCommand`, 0.8.1):
  `requirePermission(String)`, `requireNoPermission()`, protected `setPermissionGroups(String...)`,
  `getPermission()`, `getPermissionGroups()`, `getSubCommands()`, `getVariantCommands()`, `hasPermission(CommandSender)`.
  From its bytecode: a command with no permission and not opened gets one generated when its owner is set
  (`<plugin base permission>.command...`); `hasPermission` is true with no permission, else asks the sender, and then the
  parent too unless the command has permission groups; `putRecursivePermissionGroups` grants each group the command's
  permission id. `PermissionQuery.of(String)`; nodes must match `^-?\w[\w-]*(\.[\w*][\w*-]*)*$`
  (`PermissionValidation`).
- **Default groups** (`HytalePermissionsProvider`, 0.8.1): the default group `hytale:Admin` is made with `Set.of("*")`;
  the provider also names `hytale:Adventurer`, `hytale:WorldEditor`, `hytale:Builder`, `hytale:ServerEditor`,
  `hytale:None`, `hytale:Whitelist` and the old names `op`, `adventure`, `adventurer`, `creative`, `default` (read as
  strings beside the groups; that `op` maps to `hytale:Admin` is read from their order, not proven). So an operator holds `fragment.rpg.admin` through `*`.
  The fishing plugin gives its admin commands `setPermissionGroups("hytale:WorldEditor")`, known to work in Angel's
  game; /rpg's testers' tools (win, skip, check, stage, look) now require `fragment.rpg.admin` and are given that group
  too. Not yet tried in his game.
- **Asset ids** (0.8.1): `EntityEffect`, `ModelVFX` and `ParticleSpawner` (under `server.core.asset.type.*.config`) are
  read by an `AssetBuilderCodec<String, ...>`; `toPacket()` copies the asset's `id`, which is the asset key, the file's
  name. Their JSON has no `Id` field. `FxIdsTest` holds our file names as plain, unique ids (Update 9 rejects a packet
  without one).
- **World name**: `World.getName()` (0.8.1), used for the arena square (`ArenaBox`).
- **Saves**: run saves are shape 3 (by id; `SaveMigrations` reads 1 and 2); profiles (`profiles/<uuid>.json`, shape 1)
  hold styles unlocked and deeds counted. Golden saves under `src/test/resources/saves`; `WriteSaveGoldens` writes a
  new version's (by hand, `WRITE_SAVES=<dir>`).
- **The Ranger's stand-in** (0.8.1, read in place from `Assets.zip` on Dec 16 evening): `Server/Models/Undead/Skeleton_Archer.json`
  and `Skeleton_Fighter.json` both have `Parent: Skeleton` and no `AnimationSets` of their own; `Skeleton.json`
  (`Parent: Player`) has 47 sets, `Sleep`, `Laydown` and `Death` among them. So a hero standing as the Skeleton
  Archer's role (`stage.json` `standInBy`, R3) has exactly the clips the `Skeleton_Fighter` stand-in has, the lying
  `Sleep` included. The role holds `Weapon_Shortbow_Iron_Rusty` (line "Skeleton_Archer holds" above). What flies for
  her shots is `Arrow_Crude` (`look.json` `flight.plain`) and what lands is our prop `Rpg_Prop_Arrow_Hit`, both the
  Skeleton Archer's Shot's, which every build since 0.1.x has played. Her own fights are not seen in his game.

## The game's update of 2026-12-17: 0.8.3 (on his disk since 20:28 his time; the plugin booted on it)

Read on Dec 17, 20:10 to 20:20 his time. Nothing here was seen in the game.

- **The launcher** (`hytale-launcher.log`, read in place): at 20:07 it found an update for the game and began
  the patch `release/41/42.pwr` (177,075,611 bytes needed); at 20:17:19 it lost its connection ("no network
  connectivity detected", mode offline) with the patch not applied. `install/release/package/sig/` still holds
  only `build-41`, and `game/latest` still has the files of Dec 12 (Assets.zip 4,021,458,469 bytes,
  `Server/HytaleServer.jar` 116,230,780 bytes): **the game on his disk is still 0.8.1**.
- **The server artifact**: `https://maven.hytale.com/release/com/hypixel/hytale/Server/maven-metadata.xml`
  lists 0.5.10, 0.6.9, 0.7.7, 0.8.2 and 0.8.3, latest 0.8.3, last updated 2026-12-17 14:58 UTC (0.8.1 is no
  longer listed; `~/.m2` keeps it). So build 42 is taken to be 0.8.3: the launcher's log names builds, not
  versions, and this pairing is by date only.
- **Our build against it**: the pom names Server 0.8.3 since 0.5.5. Main and test sources compile with no
  change, and all 511 tests pass. 0.5.4 is the same tree built against 0.8.1.
- **Not done until the patch is on his disk**: the copy of the new `HytaleServer.jar` into `~/game`,
  `game_names.py` against the new Assets.zip, and both boots of 0.5.5 on it. Until then 0.5.5 is staged, not
  installed, and 0.5.4 (booted on 0.8.1) is what is in `Mods`.
- **Patch notes read** (hytale.com/news, `2026/12/update-8-patch-notes` and `2026/12/hotfixes-update-8`; the
  hotfix page as stored on Dec 17 06:10 UTC, which ends at 0.8.2, so 0.8.3's own notes were not read):
  0.8.1 (Dec 10) is particles only, and one line of it matters to us: when nearby effects fill the particle
  system's limit, the client skips one-shot effects sent by a server instead of playing them late. A hit
  effect of ours is such an effect: in a busy place it can be dropped. 0.8.2 (Dec 14) mends dedicated servers on
  ARM64. Update 8's own notes for plugin developers are the changes the plugin has run on since Dec 12 (tasks
  through `TaskRegistry`, NPC data in `NPCComponent`, a nesting limit of 256 levels in custom UI, images sent
  by a server must be real PNG files). Update 9 is said to come in January.

- **Done at 20:28 to 20:34 his time** (he restarted the launcher at 20:22): the launcher's log ends "setting
  dependency game version=0.8.3"; `sig/` holds `build-43` (the first try's patch was named 41/42, so a
  launcher build is not a version: read the version from the log's own line or from the server's boot line).
  `game/latest`: Assets.zip 4,021,461,829 bytes, `Server/HytaleServer.jar` 127,146,902 bytes (0.8.1's was
  116,230,780). In the VM `~/game/HytaleServer.jar` is the new jar (sha256 begins `a19541c24e1fc13f`) and the
  old one is kept as `~/game/HytaleServer-0.8.1.jar`. The server's boot line: "Booting up HytaleServer -
  Version: 0.8.3, Revision: 0c94466872bb0b6b4f570054d8d13a35d69f7cc0".
- **The game's names we use** (`~/game_names.py` with the 0.5.5 jar and the Java names of today, 96 lines):
  99 found in 0.8.3's Assets.zip, the same 99 at the same paths as in 0.8.1's (`~/names_083.txt` against
  `~/names_081.txt`); nothing removed, nothing moved.
- **Both boots of 0.5.5 on 0.8.3**: validation exit 0 with no FAIL line; the full boot on a copy of RPGTEST
  exit 0 with the pack loaded, the plugin's own line, "Enabled plugin Fragment:RPG" and "Shutdown completed!"
  (six SEVERE lines, all the server's own "Reallocate"). The server still runs on the VM's JDK 25.

## The game's own effects, clips, camera, sound and interface, measured (read 2026-12-17 in Assets.zip 0.8.3)

Read in place in the VM (`~/refs_vanilla/*.py`; the fuller report and the sheets are outside the repository, in
the workspace's `refs-2026-12-17/vanilla`). Nothing here was tried in the game: a name is a candidate to be seen.

- **Particles**: 802 systems, 2,470 spawners. Render modes: `Erosion` 1,429 (the shape is eaten away by a
  threshold), `BlendAdd` 540, `BlendLinear` 409, `Distortion` 85. A spawner's key fields: `ParticleLifeSpan`,
  `TotalParticles`, `SpawnRate`, `SpawnBurst`, `Particle.Texture`, `Particle.FrameSize`, `Particle.Animation`
  (keys 0 to 100 of the life, each with `Scale`, `Opacity`, `Color`, `FrameIndex`), `UVMotion`.
- **How long a particle lives**, median and middle half, by folder: Combat 0.20 s (0.12 to 0.30; 319 spawners),
  Abilities 0.40, Explosion 0.45, Weapon 0.50, Status_Effect 0.70, Spell 1.21. Colours over a life: 3 at the
  median. Spawners in a system: Combat 3 (up to 15), Spell 6, Explosion 11.
- **Cells and textures**: flipbook cells 32 px (573 spawners), 64 (292), 128 (160). The 426 textures under
  `Common/Particles/Textures` are 128 square (109), 64 (97), 32 (51), 256 (42); nearly all are grey and are
  tinted by the spawner's colours. Most used: `Basic/Glow` (240 spawners), `Glow_Direction` (99), `Ball3`,
  `Spark`, `Smoke_Cartoon`, `Fire_Small`, `Ray`, `LightningArch`, the `Flash_Spritesheet`s, `Star`, `Ring3`.
- **The sword's impact** (`Impact_Sword_Basic_New`, nine spawners, all bursts): sparks 0.08 to 0.15 s (`#82e8ff`,
  `#ffff75`, white, `#a9a9a9`), a slash shape 0.1 s, directional sparks 0.12 to 0.3 s, a white star 0.1 s (scale
  3 to 2), a distortion 0.1 s, two spikes 0.1 and 0.2 s (scale 1 to 3), six small flashes 0.3 s, a glow 0.5 s.
  The mace's (`Impact_Mace_Basic`, five): a star 0.065 s, 5 to 7 sparks 0.15 to 0.35 s, a flash 0.12 s, a glow
  0.16 s, a ring 0.1 s. A critical (`Impact_Critical`): a red flash `#ff3636` 0.08 s, sparks white, `#ed2626`,
  `#9b0101`, `#480505`, and 20 to 30 small ones. A block (`Shield_Block`, five) and `Shield_Shatter`.
- **A threat on a creature**: `Combat_Unblockable` (four looping spawners in `#870000`, `#ff0000`, `#ff00a1`,
  `#22000f`: mist, sparks, a ring growing a quarter in 0.5 s) and `Buff_Enrage` (the same build).
- **Statuses**: `Effect_Fire` (four: 30 sparks at once, glow sparks 60 to 80 a second, flames in 32 px cells 20
  to 30 a second, smoke after 1.6 s; fire's ramp `#fffbde`, `#fff072`, `#ff9432`, `#e8411b`), `Effect_Poison`
  (a face, bubbles, a cloud; `#417930`, `#00ff22`, `#00ffbc`, `#0d6a41`), `Effect_Snow`, `Hazard_Electric_Stun`
  (arcs of 0.33 to 0.5 s), `Effect_Heal` (plus signs and rays), `Aura_Heal`, `Void_Shield`, `Effect_Death` and
  six kin. The whole catalogue by folder: 90 Combat, 25 Status_Effect, 22 Abilities, 23 Weapon, 42 Spell.
- **Camera** (`Server/Camera/CameraShake`, 54, third person): `Impact_Light` 0.125 degrees at 40 Hz, in 0.01 s,
  out 0.05; `Impact` 0.25 degrees, out 0.1; `Impact_Strong` 0.75 degrees, out 0.15; `Damage` 1 degree, out 0.1;
  swings 0.05 to 0.5 degrees at 20 Hz, in 0.05 to 0.1, out 0.15 to 0.25; a boss's roar 0.75 degrees for 2 to 3 s.
- **Clips** (60 frames a second): the wolf's `Bite` 30 frames with its reach at frame 15; sword, club and axe
  swings 25, `SwingDownStrong` 45, mace and battleaxe swings 60; `Hurt` 20 to 30 with four or five variants,
  `HurtHeavy` 30 with four (skeletons, zombie); deaths 30 to 120; idles 60 to 120 with `IdlePassive` variants.
  Sets our units do not play yet: wolf `Threaten` (30), `Howl`, `Greet`, `SniffAir`; bear `Roar` (150); Trorks
  `Taunt` (50), `Growl`, `Roar`, `Enraged` (two of 120), `Rally`, `Cheer`, `Knockedout` (90) with
  `KnockedoutLaydown` and `KnockedoutWake`, `KneelShaman`, `KneelStaff`; zombie two `Alerted`, `Search`; owl
  `Curious`, `LookAround`. The big zombie has only Alerted, Hurt, Idle, Spawn, Despawn, Death.
- **Item sets** (`Server/Item/Animations`, 160; an NPC's set names a parent, as `Skeleton_Bow` names `Bow`): Bow
  `ShootCharging` 60, `ShootCharged` 15, `Shoot` 75; Staff `CastSummonCharging` 60, `CastSummonCharged` 30,
  `CastSummon` 90; Wand `CastLeftCharging` 60, `CastLeft` 50; Spellbook `CastHurlCharging`, `CastPushCharging`;
  Sword `SwingDownStrong` 45, `Stab` 25, `CastEnrage` 60; Battleaxe `Whirlwind` 50, `Downstrike*`; Shield `Guard`
  10, `GuardBash` 35, `GuardHurt` 20; Item `Consume` 150, `Throw` 25. Zombie_Default: `SwingLeft`, `SwingRight`,
  `SwingDouble`, `Bite` (30 each). The Gobliterator's club slam: three `ClubSlamCharging` of 90, `ClubSlamSwing`
  30, `ClubSlamRecover` 60: a boss winds up 1.5 s, swings 0.5, recovers 1.
- **Sound events** (1,576): one layer 1,141, two 292, three 88; a layer has 4 files at the median and its
  pitch spans 3.5 semitones; layers start 0.1 to 0.4 s apart. A sword's impact is a shared blunt layer under the
  sword's own; its swing is the swing at 0.1 s and cloth at 0.35 s.
- **Interface** (`Common/UI`: 306 textures, 166 `.ui` files): font sizes 12, 13, 14 most (59, 49, 46 uses), 16
  to 20 for titles; nine-slice borders 16 px (27 uses), 4, 6, 8; colours `#b7cedd`, `#5e512c`, `#96a9be`,
  `#4274a5`, `#101925`, `#ff6b6b`; every piece at one size and at twice that (`@2x`). Status icons (burn, poison,
  hearts, stamina) are 512 px masters in three flat tones a hue.
- **`/rpg check 21`** (0.5.6) plays any of these clips on any role, by name or as a reel from `clips.json`'s
  `check21`; `/rpg check 9 <system>` plays any of these particle systems at a wolf.

## Read in the 0.8.3 server on 2026-12-21 (found while checking third-party skills; none of it tried in the game)

Read with `javap` on `Server-0.8.3.jar` by an agent and, where it says so, again by Claude. A name here is a
candidate: its first use in the game is a trial, with Angel told where the client parses something new.

- **A folder pack is watched and reloaded; a jar or zip is not.** `server.core.asset.AssetModule` holds the
  strings `.jar`, `.zip`, `CommonAssetsIndex.hashes` and "Not running asset watcher because --disable-file-watcher
  was set", and the methods `isAssetPathImmutable(Path)` and `registerPack(String, Path, PluginManifest,
  AssetPack.PackSource)` (Claude). The agent's reading of the code: a zip or jar pack is immutable, a folder only
  if it holds `CommonAssetsIndex.hashes`; `asset.common.CommonAssetModule` watches `Common/` of a pack that is not
  immutable and on a change sends the files and the packet `protocol.packets.setup.RequestCommonAssetsRebuild`
  (the class exists; `CommonAssetModule` holds "Failed to reload asset: %s" and the icon
  `Icons/AssetNotifications/AssetReloaded.png`: Claude). **Untried**: whether a world's built-in server runs the
  watcher, and whether the client redraws a particle, a clip or a texture at once. Our boots pass
  `--disable-file-watcher`. The first trial changes one colour of one spawner in a test world's folder pack.
- **A particle system on one entity's bone by one packet**:
  `protocol.packets.entities.SpawnModelParticles(int entityId, ModelParticle[] modelParticles)`, a to-client
  packet (Claude). The server sends it from `DamageSystems$ApplyParticles`, `npc.role.SpawnEffect` and
  `ActionSpawnParticles` (Claude: each names it twice). `protocol.ModelParticle` is the record these notes already
  have. How such a system is ended is unsettled: `CancelParticleSystems`, or a timed entity effect.
- **A clip's length on the server**: `server.core.asset.common.BlockyAnimationCache.get(String)` (a future) and
  `getNow(String)` give a `BlockyAnimation` with `getDurationFrames()`, `getDurationMillis()`,
  `getDurationSeconds()` and `FRAMES_PER_SECOND` (Claude). A test or a start-up check can hold `clips.json`'s
  timings to the real clips with it.
- **Folders `CommonAssetValidator` names** (Claude): Beams, BlockTextures, Blocks, Characters, Cosmetics,
  Equipment, Icons/EntityStats (and six more Icons folders), Items, Music, NPC, Particles, Resources,
  ScreenEffects, Sky, Sounds, Trails. Which kind may sit where is the agent's reading: item-set clips under
  Characters or NPC (as these notes say), a model's own clips also under Equipment, VFX and Items.
- **Sound**: a `SoundEventLayer`'s `Volume` is validated to -100 to +10 dB (Claude); the event's `Pitch` to -12 to
  +12 semitones and `.ogg` only (the agent).
- **Pages**: `PageManager.updateCustomPage` is `updateLegacyCustomPage` in 0.8.3, beside
  `clearLegacyCustomPageAcknowledgements` and `handleLegacyCustomPageEvent` (Claude): the old page route is
  marked legacy.
- **From Hypixel's UI reference, by the agent, untried**: `MaskTexturePath`, `OutlineColor` and `OutlineSize` are
  listed for every element, `Group` included (these notes had the mask on pictures, text and round bars only): a
  check 11 trial with Angel told before any use. A button style's `Sounds` has `Activate`, `Context` and
  `MouseHover`, each with `SoundPath`, `Volume`, `MinPitch`, `MaxPitch`.
- **Third-party Hytale skills are not sources.** Of the sets the skills search listed, `z3nlotus/hytale-agent-skills`
  names 13 Java methods of which none exists, and `mnkyarts/hytale-skills` invents asset formats (its `.ui`
  reference alone matches Hypixel's, 98 names of 98). `jasonjgardner/blockbench-mcp-project`'s Hytale page held
  9 of 9. No name is ever copied from one. Reports: the workspace's `skills-2026-12-21/`.
- **The skills CLI** (vercel-labs/skills 1.12.1, MIT, Node 22.20 or later): `npx -y skills@1.12.1 find "<words>"`
  lists skills from skills.sh with their install counts; run it in a scratch folder with `DISABLE_TELEMETRY=1`.
  It lists and installs; it does not vet.

## The game's own clips on our creatures, filmed in his game (2026-12-21, Hytale 0.8.3, build 0.5.6, check 21)

Four reels, 74 clips on 11 creatures, filmed with the Game Bar and cut into strips (the film, the strips and the
motion table are outside the repository: the workspace's `look1-2026-12-21/`, and `Captures` on his PC). "Shows"
means the strip shows the body doing it. Lengths are read off the strips, good to 0.1 s.

- **Item-set clips play on a creature spawned by its role**, whatever it holds: `Skeleton_Bow:*` on the archer,
  `Zombie_Default:*` on the zombie, `Bear_Grizzly_Default:*` on the bear, and `Sword:`, `Shield:`, `Staff:`,
  `Wand:`, `Spellbook:`, `Battleaxe:`, `Mace:` and `Item:` clips on a Skeleton Fighter that holds a sword.
- **A clip sent within a second of a spawn does not show.** The first clip of each of the 13 lines (sent 1.0 s
  after the spawn) showed nothing or nearly nothing, among them the chieftain's `Enraged`, which the warrior played
  in full as its fourth clip. Check 21 waits 3 s since 0.5.7. For a fight it means: no clip is cued on a unit in
  the second after it is spawned (a split's newcomers, a fight's first beat).
- **A short clip ends and the body snaps back to its idle**; a hold (`Shield:Guard`, `KneelStaff`, `Knockedout`,
  `Wand:CastLeftCharging`, `Spellbook:CastHurlCharging`) stays until the next clip.

| Creature | Shows, and what it reads as | Did not show, or too soon to tell |
|---|---|---|
| Skeleton Archer | `Skeleton_Bow:Shoot` raises, draws and looses in about 1.3 s; `ShootCharged` a quick bow snap, 0.25 s; `GuardBash` a swipe with the bow, 0.65 s; `HurtHeavy` a long stagger back, 0.4 s; `IdlePassive` looks about | `ShootCharging` (first clip) |
| Zombie | `Zombie_Default:SwingLeft` a lunging swipe, 0.45 s; `Bite` a head lunge, 0.35 s; `HurtHeavy` head thrown back; `Search` turns its head | `SwingDouble` (first clip) |
| Zombie_Aberrant_Big | `Hurt` a great recoil; `Spawn` digs out of the ground in about 1 s; `Despawn` sinks into it in 1.35 s | `Alerted` (first clip). It has no attack set of its own |
| Ghoul | `Spawn` an arm first, then it crawls out, 2 s; `Hurt` 0.65 s | `Alerted` (first), `IdlePassive` hardly moves. No attack set of its own |
| Wolf_Black | `Howl` head down, then up to the sky, 2.35 s; `Greet` a bark, 1 s; `SniffAir` 1.3 s; `Hurt` 0.55 s | `Threaten` (first clip), `Sit` |
| Bear_Grizzly | `Bear_Grizzly_Default:Stomp` rears and slams down, 1.2 s; `SwipeLeft` and `SwipeRight` rear and swipe, 0.9 s | `Roar` (first clip); `Eat` and `Search` are small |
| Owl_Brown | `LookAround` turns, 0.7 s | `Alerted`, `Curious` are tiny; `Eat` folds it into a block. Its `FlyIdle`, `Fly` and `HurtFly` are untried |
| Trork_Warrior | `Growl` a lean forward; `Roar` bends and roars, 2.1 s; `Enraged` both arms and the weapon overhead, shaking, 1.9 s; `Cheer` the weapon raised; `Knockedout` drops to its knees and stays | `Taunt` (first clip); `Acknowledge` a nod |
| Trork_Chieftain | `Roar` 2.15 s; `BrawlTaunt` great arm swings, 2 s; `Rally` the arm up, 1.45 s; `Knockedout` kneels and stays; `KnockedoutWake` rises from the ground, 2.2 s | `Enraged` (first clip) |
| Trork_Doctor_Witch | `KneelStaff` kneels with the staff planted and its flame lit, and stays; `DanceTribal` a wild dance, over 2.4 s; `Rally` the staff raised, mouth open, 2.4 s; `Growl` | `KneelShaman` (first clip) |
| Skeleton_Fighter (weapon clips) | `Sword:Stab`, `Sword:SpinRightCharged`; `Shield:Guard` a held guard; `Shield:GuardBash`; `Staff:CastSummonCharged` the weapon raised, 0.55 s; `Staff:CastSummon` overhead and down, 1.5 s; `Wand:CastLeftCharging` a held aim; `Wand:CastLeft` 0.9 s; `Spellbook:CastHurlCharging` a held arm; `Spellbook:CastHurlCharged` a throw, 0.4 s; by the motion table also `Battleaxe:Whirlwind`, `Battleaxe:Downstrike*`, `Mace:SwingDownCharged`, `Item:Consume`, `HurtHeavy` | `Sword:SwingDownStrong`, `Staff:CastSummonCharging`, `Battleaxe:SwingDown` (each a first clip); `Shield:GuardHurt` is small |

**In `clips.json` since 0.5.7** (not seen in a fight yet): the Trork warrior winds up with `Growl` and casts with
`Roar`; the chieftain winds up with `Enraged` and casts with `Roar`; the witch winds up with `Growl` and casts with
`Rally`; the zombie attacks with `Zombie_Default:SwingLeft`; the archer casts with `Skeleton_Bow:ShootCharging`
(unverified) and releases with `Skeleton_Bow:ShootCharged`; a dazed zombie or archer plays `HurtHeavy`.

**Open for the next large check** (`/rpg check 21 reel retest`, 0.5.7): every first clip again; the zombie's
attack set on the Ghoul and the big zombie, which have none; the owl's flying sets; the Trorks' own swings. Then
timing: a clip's contact must meet the hit (the bow's loose comes about 1 s into `Shoot`; the bear's stomp lands
about 0.9 s in), which `BlockyAnimationCache` can give a test. Pieces for boss moments: `Enraged` or `Roar` as a
told blow's wind-up, `Knockedout` and `KnockedoutWake` for a broken one, `Spawn` for a creature that comes in.

**Two lessons of the session.** The command took a role and two clips at most, and the game refused longer lines
without a word of ours in the log: a second film of 285 s shows an empty lawn. Its screenshots showed that lawn
each time and were not read as a result. And the Game Bar's first Win+Alt+R after control is taken may not start:
look for its timer before a take.

## Clips measured and timed to the hit (2026-12-21, Hytale 0.8.3, build 0.6.0)

Read in the server's sources and Assets.zip; "film" is the film of Dec 21. In 0.6.0 every blow starts at its hit less its
clip's contact time (`stage/Clips`), a body holds the pose its plate's word says (`stage/Bodies`), and no clip is cued in a
creature's first second. **Not seen in a fight yet.** Every length and contact: `src/main/resources/rpg/clip_times.json`.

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

## Places to walk in: instances, generated land, prefabs, waiting creatures (2026-12-21, Hytale 0.8.3)

Read in `Server-0.8.3-sources.jar` (maven.hytale.com, 200, 11,573,157 bytes), checked with `javap` on
`Server-0.8.3.jar`, read in place in `Assets.zip`, and proven by eight boots of a throwaway plugin in the PC's VM on a
copy of RPGTEST ("boot" below). **Nothing here was seen in the game.** VM times are the VM's (4 cores, a 2.4 GB heap),
not his PC's.

### A world of its own
- `builtin.instances.InstancesPlugin.get().spawnInstance(String name, String worldNameOrNull, World home, Transform
  returnPoint, Consumer<WorldConfig>)` makes a world from the template `Server/Instances/<name>/instance.bson` of any
  pack and gives a `CompletableFuture<World>`. The consumer changes the config before the world starts. Boot: a
  template **inside our own jar**, that one file and nothing else, was up after 39 ms (this answers the open question
  in the fishing tech plan).
- A template is a `WorldConfig` as JSON. What a run wants: `WorldGen {"Type":"Void"}`, `ChunkStorage {"Type":"Empty"}`,
  `GameMode`, `GameplayConfig`, `GameTime` with `IsGameTimePaused`, `ForcedWeather`, `ClientEffects`
  (`SunHeightPercent`, `SunAngleDegrees`), `IsFallDamageEnabled`, `IsSpawningNPC`, `IsSpawnMarkersEnabled`,
  `IsSavingChunks`, `DeleteOnRemove`, `DeleteOnUniverseStart`, `Plugin.Instance {PreventReconnection,
  RemovalConditions [{"Type":"WorldEmpty"}], Discovery {TitleKey, SubtitleKey}}`. Boot: every rule read back in force.
- `teleportPlayerToLoadingInstance(ref, store, CompletableFuture<World>, overrideReturn, arrival)` sends a player in;
  `exitInstance(ref, store)` sends them back to the return point; `safeRemoveInstance(world)` removes it when empty.
  Boot: removed after 252 ms with its folder. With a player: not tried.
- `WorldEmptyCondition` removes a world as soon as its last player has left, and after 300 s if none ever came;
  `new WorldEmptyCondition(double seconds)` sets that wait. Spectators do not count as players (read).
- A player who reconnects goes to the return point when `PreventReconnection` is on, and to it or the default world's
  spawn when the instance is gone (`onPlayerConnect`: read).
- **A player keeps their game mode across worlds** (`Player.initGameMode` asks the world's config only when the player
  has none). RPGTEST is Creative. A creative player is invulnerable, may fly, and NPC sensors skip them (the fishing
  notes). `Player.setGameMode(ref, GameMode.Adventure, store)` on arrival, the old one back on leaving.
- A gameplay config of ours (`Server/GameplayConfigs/<Id>.json`, `"Parent": "Default"`): `World {AllowBlockBreaking,
  AllowBlockGathering, AllowBlockPlacement, BlockedRootInteractionTags}`, `Death {ItemsLossMode, RespawnController
  {"Type":"WorldSpawnPoint"}}`, `Combat {DisablePlayerIncomingDamage, DisableNPCIncomingDamage}`, `Player
  {MovementConfig}`, `Plugin {"WorldEvents": {}}` (Default starts the goblin breach events). Boot: in force.

### The game's own generated lands
- 68 templates under `Server/Instances`. Generated lands: nine `Regions/*`, eight `Portals/*`, 27 `Debug/Debug_*` of
  one biome each. 49 world structures and 89 biomes under `Server/HytaleGenerator`. Their WorldGen is `{"Type":
  "HytaleGenerator", "WorldStructure": "<name>"}`; `HandleProvider.setWorldStructureName(String)` sets it from Java.
- `WorldConfig.setSeed(long)` in the consumer gives the seed (no `SeedOverride` in these templates; `Basic` has one).
  **The same seed gives the same land**: 92,160 columns in two boots, none different.
- A portal's time limit and void event come from `PortalWorldConfig` or a portal device, not from the template
  (`PortalsPlugin.initPortalWorldFromWorldConfig`): a land spawned by name has neither.
- The generator makes **one chunk at a time** (`Handle.ChunkWorkItem` gives the plugin as its serial key) and predicts
  no surface (`predictSurfaceTops` is only in the void, flat and test generators). Boot, 15 lands: up in 9 to 62 ms, 75
  to 157 ms a chunk.
- A column loads **without its sections**: `getChunkReferenceAsync(index, flags)`, then
  `getChunkSectionReferenceAsync(x, y, z, flags)` for each section wanted (0 to 9 is y 0 to 319).
- `GetChunkFlags.SET_TICKING`: creatures spawn, and a block's own state becomes an entity, only in ticking sections
  (`spawnNPC` gave null without it). Without a player the chunks unload and take unsaved creatures along:
  `WorldConfig.setCanUnloadChunks(false)`, or `WorldChunk.addKeepLoaded()` a column.
- A land's own spawn point depends on the player's id (`getSpawnPointAsync(world, uuid)`), so two players may differ.
- `IsBlockSpawnersEnabled: false` leaves `Block_Spawner_Block`, which has a model, standing in the ruins: leave it on.

### Prefabs
- Format, `<Name>.prefab.json` under `Server/Prefabs/` of any pack: `{"version": 8, "blockIdVersion": 11, "anchorX",
  "anchorY", "anchorZ", "blocks": [{"x","y","z","name","rotation"?,"filler"?,"support"?,"components"?}], "fluids"?,
  "entities"?}`. `rotation` 0 to 3 are quarter turns of the yaw. `Empty` clears a cell; an unlisted cell stays.
- `PrefabStore.get().getAssetPrefabFromAnyPack("<path>.prefab.json")` gives a `BlockSelection` out of a **shared
  cache**: `cloneSelection()` before changing it. `tryFixFiller(true)` adds the cells of blocks larger than one.
- `selection.place(null, world, new Vector3i(x, y, z), null)` puts the anchor there and **returns the undo**, itself a
  selection to place. Boot, ours of 60 x 60 x 20: 72,000 cells in 285 ms cold and 70 ms warm, undone in 122 and 24 ms;
  without its air 32,412 cells in 44 ms, undone in 20 ms; every cell read back. `PrefabUtil.paste` took 193 to 230 ms
  for the same and has no undo.
- `selection.rotate(Axis.Y, 90)` takes (x, z) from the anchor to (z, -x).
- `place` gives a block the state in the prefab **or none**: a chest without `components` has no container. Give it
  `BlockType.getBlockEntity().clone()`.
- The light is worked out later by the light thread, and only once the neighbouring sections are loaded.
- The game's prefabs: 10,083. The anchor's y is the ground block itself (a tent has six layers under it), so
  they stand on uneven land. `entities` are spawn markers (`SpawnMarkerComponent`), `Block_Spawner_Block` a random
  block or chest, `Prefab_Spawner_Block` a child by pattern (`Npc.Trork.Tent.*`), which no paste resolves.

### Creatures before a fight, followers, a first strike
- A follower: a `Generic` role whose instructions are `Sensor {"Type":"Target","TargetSlot":"Leader","Range":40}` with
  `BodyMotion {"Type":"Seek","SlowDownDistance":5,"StopDistance":3}` and `HeadMotion {"Type":"Watch"}`, and
  `MarkedEntitySupport.get(ref, store).setMarkedEntity("Leader", leaderRef)`. Boot: it kept 1.1 to 3.1 blocks from a
  walking NPC. A player as the leader: not tried.
- A patrol of its own: action `MakePath` with `Waypoints [{"Rotation","Distance"}]` once, then sensor `Path`
  (`"PathType": "TransientPath"`) with body motion `Path` (`"Shape": "Loop"`). Boot: it walked its square.
- `Frozen` put on a walking NPC holds it on the spot, taken off it walks on. Boot: no movement in the two seconds held.
- A `DamageEventSystem` in `DamageModule.get().getFilterDamageGroup()` sees a blow and `damage.setCancelled(true)`
  voids it. Boot: 12 damage cancelled, health 100 before and after. `ProjectileSource` is an `EntitySource`.
- Seats are blocks with `Seats` and `"Use": "Block_Seat"` (stools, chairs): a player sits down with F. The Player model
  has `Sit`, `Sit2`, `SitGround`, `SitGround2`, `Sleep`; a model whose parent is Player inherits them.

### Air, sound, marks, movement
- One player's weather: `WeatherTracker.setOverrideWeatherIndex(int)` with `sendWeatherIndex(PlayerRef, int, float)`,
  back with `clearOverrideWeatherIndex()`. The world's: `WeatherResource.setForcedWeather(String)`. 108 weathers; a
  weather asset holds `FogColors` by hour, `FogDistance`, `SunColors`, `SkyTopColors`, so fog is a weather of ours.
- One player's music: `ForcedMusicTracker.setCurrentContainerIndex(MusicContainer index)`. 259 tracks, 16 playlists,
  148 ambiences, among them `Track_Z1AN_By_The_Campfire` and `AmbFX_Zone1_Trork_Camp`.
- Marks on the compass and map: `world.getWorldMapManager().addMarkerProvider(key, (world, player, collector) -> ...)`,
  `MapMarkerBuilder(id, image, transform)`; pictures among others `Campfire.png`, `Portal.png`, `Home.png`.
- A light that moves: the component `DynamicLight(ColorLight)`.
- Movement, `Server/Entity/MovementConfig/Default.json`: base speed 5.5, sprint x1.273, crouch x0.55, jump force 11.8.
  One player's: `MovementManager.applyConfigAndUpdate(config, ref, store)`, back with `resetDefaultsAndUpdate`. A
  world's: the gameplay config's `Player.MovementConfig`. Boot: ours (jump 13.5, sprint 1.45) read back in force.
- Ledge climbing, crouch slide, safety roll and sprint force are built-in plugins that switch a client feature on for
  everybody (`MantlingPlugin` and its neighbours). Gliding needs an item (`Glider_Scrap`).

## People as creatures: the band's bodies (2026-12-21, Hytale 0.8.3, build 0.6.1)

Read in the 0.8.3 server sources and Assets.zip, unless a line says otherwise. "Drawn" means seen in my own renderer in the VM (the game's
models, textures and clips put together by a script), not in the game.

### A person as an NPC: two ways
- **By model asset (the way taken).** `Server/Models/Instances/Forgotten_Temple/Temple_Mithril_Guard.json` is a human in plate:
  `"Parent": "Player"`, a body texture, `"GradientSet": "Skin"` with a `GradientId` (the skin tone), and `DefaultAttachments`: face, mouth, ears,
  eyes, eyebrows, trousers and the four mithril armour models. A child's `DefaultAttachments` replace its parent's whole list; its `AnimationSets`
  are added to its parent's. Attachments may come from Characters, NPC, Items, Cosmetics, Resources; clips from Characters, NPC, Equipment, VFX, Items.
- **By skin.** `CosmeticsModule.get().createModel(PlayerSkin)` for the model and `new PlayerSkinComponent(skin)` on the entity, as the game's own
  `/npc spawn <role> --randomModel` does. `PlayerSkin` has 20 text fields written `Id.Colour[.Variant]`; face, ears and mouth are plain ids; bodyCharacteristic,
  underwear, face, ears, mouth and eyes are required. The server does not check that the player owns a part. This is the way an absent
  friend's hero could wear that friend's own face.
- A player's own look comes back as `PlayerUtil.resetPlayerModel` does it: `setNetworkOutdated()` on the skin component, then
  `new ModelComponent(createModel(skin))`. `/model set` only puts a ModelComponent on the player.
- Character creator parts with `Entitlements` lacking `game.base` are locked (editions, events). None of ours is.
- `Items/Back/` holds capes and a quiver as models of their own (Cape_Long, Cape_Borean, Cape_Raven, Cape_Short, FurCape, Quiver).

### Attachments
- A root node marked `isPiece: true` with a body node's name (Head, Chest, R-Attachment) hangs from that node and takes its shape's offset.
- An item's model has `R-Attachment` or `L-Attachment` as its root (bow and shield left; sword, axe, staff right).
- Cloth moves by joint name: 543 of 1,398 third-person clips key `Cape1`, `Cape2`, `Cape3`; skirts have `Front/Back_Cloth_1/2`, `L/R_Side_Cloth_1/2`.
- Cape_Long's texture is 96 by 96; the places its faces take texels from are `CAPE_UV` in `design/render/gear3.py`.

### Hands
- Role fields: `HotbarItems`, `OffHandItems` with `OffHandSlots: 1` and `DefaultOffHandSlot: 0`, `Armor` (as `Test_Combat_Knight` has them).
  `InventorySystems.SyncEquipmentSystem` sends what is held and worn for any visible entity.
- **An NPC that holds an item stands in that item set's Idle**, not in its model's own (drawn, and compared with the Dec 21 film of the
  Skeleton_Fighter stand-in: it is `Sword:Idle`).

### Clips a person can play
- The player model has Hurt (4 variants), HurtBurn, HurtFall, Death (two: Death falls on its face, Death2 on its back), Sleep (on its back), Sit,
  SitGround, IdlePassive (19 blinks and looks). No Alerted, no heavy hurt.
- The skeleton's `Hurt_Heavy` to `Hurt_Heavy4`, the Trork's `Kneel`, `Kneel_Staff`, `KnockedOut`, `KnockedOut_Wake`, and `NPC/Human/Animations/*` read right on the
  player's body (drawn). `Characters/Animations/Default/Wake` stands a lying person up in 120 frames.
- The battleaxe set's swings read right with a longsword in the hands too (drawn).
- A set in our own model asset can retime a clip: `Speed`, `Looping`, `BlendingDuration`, `SoundEventId` per animation.
- Lengths and moments of contact of 264 clips: `CONTACT.tsv` here (measured on the clips).

### Proven on a real server (0.8.3, in the VM, a copy of RPGTEST, a throwaway plugin beside ours; no client)
- A role of ours (`Type: Generic`, no mind, `Appearance` a model asset of ours) comes in by `NPCPlugin.spawnNPC`. Each of the ten had its own model id, scale, 10 to
  13 attachments, its skin tone, 121 animation sets (the player's 106 and our 15) and the right items in both hands
  (`InventoryUtils.createEquipmentUpdate`: `rightHandItemId`, `leftHandItemId`).
- `spawnNPC` with a role that does not exist gives null and no exception.
- An item of ours with `"Parent": "Template_Weapon_Shield"` and our own model works as an off-hand item (`Rpg_Shield_Daisy`).
- A model attachment may take the game's model with a texture of ours (`Items/Back/Cape_Long.blockymodel` with `NPC/FragmentRPG/Heroes/WatchCape.png`);
  the validation boot takes it. How it looks was only drawn.

### Pieces worth knowing
- `Weapon_Shield_Scrap` is a small door with a heart cut in it, `Weapon_Shield_Praetorian` a door as tall as a person, `Weapon_Staff_Scrap_Lightbulb` a stick with a lamp.
- The game has no leather apron, no iron brimmed hat and no round shield among what a person can wear or hold.
- Hair that stays under a hat is one of `GenericShort`, `GenericMedium`, `GenericLong`, `GenericPuffy`.
- `HeadAccessory`, tints and so on: `tools/heroes_rpg.py read <Assets.zip>` names every piece or tint that is not there, with the tints there are.

## Shown to one player only: blocks, worn models, motes (2026-12-21, Hytale 0.8.3, build 0.7.1)

From the lane `hits` (its `TECH.md`). Built as `world/GroundCue`, `WornCue`, `MoteCue` and booted; **not seen in his game**.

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

## The interface, measured (2026-12-21, Hytale 0.8.3)

From the lane `hud` (its `TECH.md`).

**Measured on frames of his game** (`/mnt/user-data/uploads/Hytale/UserData/FragmentDev/p3study/`)
- One `.ui` unit is the window's height over 1080: a plate of 392 units is 526 px in a 2480 by 1440 frame, so 1.333 px on
  his screen. This settles the art pass's open question.
- The client's text is about 2% wider than Nunito Sans Bold in `tools/hud_proof.py` (five labels of `p32/t_6.0.jpg`); its cap
  height is centred in the label's box to within 0.5 unit. So the proof is right on height and 2% short on width.
- Names on today's party plates touch the frame's gold line in the game too: not a fault of the proof.
- A texture drawn at about a third of its size crawls (the 144 px cell at 26 units is speckled): the client keeps no
  smaller copies. Each size a picture is shown at needs its own texture.
- Units stand on the screen between y 250 and 790 (of 1080) in the two-rank shot (`StageTable`).

**Read in Server-0.8.3 (javap and the sources jar), untried**
- The game's combat text is an asset: `server.core.modules.entityui.asset.CombatTextUIComponent` (assets `Entity/UI`, type
  `CombatText`; fields RandomPositionOffsetRange, ViewportMargin 0 to 200, Duration 0.1 to 10, HitAngleModifierStrength 0 to
  10, FontSize (default 68), TextColor, AnimationEvents Scale / Position / Opacity with StartAt and EndAt 0 to 1).
- Its packet is `protocol.CombatTextUpdate(float hitAngleDeg, String text, Color color)`, queued by
  `DamageSystems.EntityUIEvents` with `viewer.queueUpdate(ref, update)`: any word can be said by it at any entity.
- An entity whose `UIComponentList` has no list shows ALL components, so a second CombatText asset of ours would double every
  number in his world. Never add one without naming lists.

**Known from the fishing plugin (its tech plan and build log), seen in his game there**
- `Sprite { TexturePath; Frame: (Width, Height, PerRow, Count); FramesPerSecond }` plays in a HUD, also when appended inline
  from the code (starts at frame 0, loops); sheets up to 2,048 px a side, 1x only.
- Several custom HUDs at once under different keys work, which is how this lane means to open its pages (a HUD each).

**Sizes** (one picture, KB, at full / 256 / 128 / 64 colours)
320 px 103 / 76 / 64 / 51; 160 px 36 / 31 / 27 / 22; 72 px 10 / 9.6 / 8.9 / 7.8; 40 px 3.8 / 3.7 / 3.5 / 3.3.

## Sound, music, ambience (read 2026-12-21 in the 0.8.3 sources jar and Assets.zip)

From the lane `sound` (its `TECH.md`). Nothing here was tried in the game.

### A pack's own sounds
- Files: `Common/Sounds/...`, Ogg Vorbis, 48000 or 44100 Hz. Mono is required only for a sound on a model's animation. Music: `Common/Music/...`.
- Event: `Server/Audio/SoundEvents/**.json`, id = file name. Keys: Volume dB (-100..10), Pitch semitones (-12..12), StartAttenuationDistance (2), MaxDistance (16), SpatialBlend (0.6), MaxInstance (50), PreventSoundInterruption, AudioCategory, StateBindings, DuckingRules, BypassDucking, Parent (SFX_Attn_VeryQuiet/_Quiet/_Moderate 8..25/_Loud 15..45), Layers (1 to 8).
- Layer: Volume, StartDelay s, FadeIn s, Looping, Probability %, ProbabilityRerollDelay s, RandomSettings {MinVolume <= 0, MaxVolume 0..10, MinPitch -12..0, MaxPitch 0..12, MaxStartOffset}, Files (each `Sounds/....ogg`, one picked at random), RoundRobinHistorySize 0..32 (the same file does not come again within so many plays).
- A pack's event may name the game's own files by path, so nothing is copied. The fishing mod's own files and events work this way in the game (0.7.x).

### Playing one
- `SoundUtil.playSoundEvent2dToPlayer(PlayerRef, int, SoundCategory, float volume, float pitch)`; `playSoundEvent3d(int, SoundCategory, x, y, z, volume, pitch, [Predicate], accessor)` (players within MaxDistance); `playSoundEventEntity(int, networkId, volume, pitch, accessor)`; `playSoundEvent2dToWorld`. SoundCategory: Music, Ambient, SFX, UI, Voice.
- **No packet stops or fades a sound that was started.** What can be stopped: an entity with an `AudioComponent` (`addSound(index)`), which ends with the entity (the game's own emitter: TransformComponent, AudioComponent, NetworkId, Intangible, NonSerialized; `AmbientEmitterSystems`); or an event with a StateBinding that mutes with a fade.
- So a looping event must never be played as a one-shot. 176 of the game's events loop (`events_measured.json`, key `loop`).

### Mixing
- `AudioCategory` (`Server/Audio/AudioCategories`): roots AudioCat_Music, _Ambient, _SFX, _Voice, _UI; volumes add along Parent; DuckingRules {TargetCategory, DuckingVolumeDb, AttackMs, HoldMs, ReleaseMs, Curve, ReleaseCurve, Priority}, MaxDuckingDb. Volumes: Music_In_Game -14; Sword, Daggers, Mace, Shield, Shortbow -6; Battleaxe -4; Discovery -6; Inventory -4; NPC_Skeleton -5; Footsteps +6; Abilities, Magic_Staff, BlockSounds, UI, NPC, Ambient 0.
- `AudioState` (`Server/Audio/AudioStates`): Authority Server or Client, Values, DefaultValue, DefaultSyncTo {Point Immediate|NextBeat|NextBar|ExitMarker|NextMarker, Offset, BarMultiple}, DefaultTransition {Duration {Bars, Beats, Ms}, Curve, SyncTo, Delay, PostEvent}, Transitions. For one player: `store.getComponent(ref, AudioStateComponent.getComponentType()).setValue(AudioState.getAssetMap().getIndex(id), value, transitionOrNull)`.

### Music for one player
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

### Ambience
- `AmbienceFX` is chosen by the client from environment, weather, shelter and time; no packet sets one for a player. A place's bed is therefore an emitter entity with a looping event.
- Beds: fire `Sounds/Items/Campfire/Campfire.ogg` (event SFX_Campfire_Default_Loop); night woods `Sounds/Environments/Zone1/Environments/Forest/Night/Z1_Forest_Night_Stereo_LOOP.ogg`; crypt `Sounds/Environments/Global/Temple/Env_Temple_Stereo_LOOP.ogg` or `.../Zone1/Environments/Dungeon/Z1_Dng_Stereo_LOOP.ogg`; height `.../Zone1/Environments/Mountain/Z1_Mountain_Wind_Stereo_LOOP.ogg`.

### The game's files that start at once (good as layers under ours)
Bone_Hit_01..05, Metal_Hit_01..03, Stone_Hit_01..15 and Stone_Hit_Debris_01..04, Wood_Hit_01,02,04,05, Branch_Break_01..03, Ice_Hit_01..05, Glass_Break_01..05, Crystal_Magic_Sweetener_01..05, Mushroom_Hit_01..05, Cocoon_Hit_01..02, Coins_Hit_01..05 (all `Sounds/Blocks/...`), Shield_T1_Impact_01..03, Mace_T1_Impact_01..05, Sword_T2_Impact_01..03, Battleaxe_T2_Impact_01..03. Late, not for a hit: Arrow_Impact_03/04 (100 ms), Skeleton_Spellbook_Impact (154 ms), Staff_Flame_Fireball_Impact (top at 260 ms).

## A boot without the game, and from one land into the next (2026-12-22, Hytale 0.8.3, no PC)

`tools/boot/boot_here.py` starts the server's own jar (`~/.m2/.../Server-0.8.3.jar`, `com.hypixel.hytale.Main`, Java 25) in the workspace.

- **What the server wants before it boots at all**, found one refusal after another. Base pack: `manifest.json` with group and name `Hytale`; pictures `BlockTextures/Unknown.png`,
  `Items/Unknown.png`; the 24 lists under `Cosmetics/CharacterCreator` (empty ones do, but for `GradientSets`, whose sets our heroes' models name). Assets by name:
  environment `Env_Zone1_Plains` with a weather for each hour (an empty list throws in `WeatherSystem` at the first tick); damage causes `Physical, Projectile, Command, Drowning, Environment,
  Fall, OutOfWorld, Suffocation`; stats `Health, Oxygen, Stamina, Mana, SignatureEnergy, Ammo`; models `NPC_Spawn_Marker, NPC_Path_Marker, Objective_Location_Marker, Warp`;
  sounds `SFX_Sleep_{Success,Fail,Notification,Notification_Loop}`; particle systems `Item`, `Effect_Death`; attitude group and drop list `Empty`.
- **What its validators hold, by their own words**: a model's files lie under `Characters/`, `NPC/`, `Items/` or `VFX/`; an item quality's pictures under `UI/ItemQualities/`; a sound a block plays for as long as it stands
  has a layer that loops; `WiggleWeights` in an animation set, `Boxes` in a hitbox and `Particles` in a block's particle set are not empty.
- **A world that needs no generator**: `"WorldGen": {"Type": "Flat", "Layers": [{"From", "To", "BlockType", "Environment"}]}` in the world's `config.json`; an instance is
  `Server/Instances/<name>/instance.bson`, the same in JSON text. A default world without `WorldGen` asks for the asset `Default` of the game's generator and stops the boot.
- `--mods ./mods` loads a jar twice when the folder is the server's own `mods`: "Tried to load duplicate plugin". Another folder's name does.
- **A robot walked the first land whole** (GROWTH 2, easy numbers, Dec 22, 15:49): gate, ten stops, two forks, three nights, boss, home again, 665 s, no fault in the log.
- **From one land into the next** (`OnFoot.beyond`, `cross`): the next one is made while the band still picks after the boss. `InstancesPlugin.teleportPlayerToLoadingInstance` with no return of its own takes the
  land's return point, which `spawnInstance` was given: the player's own from the first land (`InstanceEntityConfig.getReturnPoint`: a world's uuid and a place). With a return of its own he would come "home" into the last land.
  The last land goes when he has left it (`safeRemoveInstance`).

## Engine facts met by the lanes of Dec 21 and 22 (0.8.3)

They stand in the lanes' own notes, `docs/lanes-2026-12-22/<lane>-tech.md`; each was read in the server's sources or seen on the real server here. Look there before a name or a behaviour is searched again.

| File | What it answers |
|---|---|
| `home-tech.md` | A world of our own (instance, its two layers of the way back, when it is taken away), chunks that tick, a block's rotation index, stairs and ropes, still water, what a block's Use does, models of ours as blocks, people who walk by our own hand |
| `robot-tech.md` | When a player is written down, the lock on an inventory (`PreventInventoryAccess`), slots and clicks the server refuses, quitting in the loading picture or in an instance, death in a land, tasks that throw |
| `folk-tech.md` | Clips of our own on the player's body, seats, items in hands, eyes that glow, what turns a head |
| `sites-tech.md`, `land-tech.md`, `walk-tech.md` | Laying and taking away blocks, prefabs, the game's own lands as instances, roads through them, what lies over a stop |
| `sound-tech.md` | Sound events of ours: format, loudness, distance, loops, how one is played at a place or on a body |
| `forms-tech.md`, `hits-tech.md`, `clips-tech.md` | Bodies coloured, grown, thrown; display entities; particles; clips and their contact times |
| `hud-tech.md`, `onfoot-tech.md` | What the client is known to take in a HUD, the camera on foot, marks in the world, pushes |
| `heroes-tech.md`, `foes-tech.md` | Players' wardrobe parts on a body of ours; creatures of a chosen size, lifted, wearing another role |

## Proving a build on the true files without him (2026-12-22, Hytale 0.8.3, his PC on, the game closed)
The VM on his PC has the server jar and the true `Assets.zip`. A call there lasts 180 seconds at most and takes everything it started with it, so each run is cut to 172 (`timeout 172`), with `-Xmx3000M`: without it Java takes a quarter of the VM's
4 GB, and with a view of 768 blocks the server then cleans up more than it plays. Jar in `~/val/ext/`. All of it needs no client and does not touch his worlds:

| Run | Where | What it proves |
|---|---|---|
| the validation boot, and the full boot on a copy of RPGTEST | `ship-build`, steps 7 and 8 | every asset; compare the warnings with the last build's log, there should be no new line |
| `-Dfragment.rpg.home=1,3,5` | the copy | the island block by block: "0 are something else" |
| `-Dfragment.rpg.land=woods:21:sites` (`steppe:22`, `stones:23`) | either | a true land, its road, the camp and the five places laid on it, every spot stood on. "8 wrong" at the Sleeping Camp are its twigs (`Wood_Sticks`: solid, but low rubble) |
| `-Dfragment.rpg.land=woods:21:folk` | either | everybody of the road on true bodies; needs more than 172 s, the first ten come |
| `-Dfragment.rpg.film=1` (`2`, `3`) | a flat world (`~/val/flat`: the test server's `config.json` and `universe/worlds/default/config.json`; the spawn of RPGTEST has trees) | the enemies' takes with true bodies and clips; "quiet: Nothing has failed" means no clip, body or sound is missing |
| `"-Dfragment.rpg.journey=new 7437" -Dfragment.rpg.until=1.2.2 -Dfragment.rpg.limit=122000` | the flat world | how long he waits for a land, and the first stops on true ground |

`~/val/landtime.sh <mods folder> <log> <options>` prints the times of a land; `~/val/patch.py <tgz> <jar>` puts single classes into a copy of the jar, so a try needs 13 KB over the bridge and not 21 MB.

**What a true land costs.** 196 columns (896 by 224 blocks). Our own reading is 0.5 s of the first 40; all the rest is the game's generator, about 90 ms a column on Dec 21 and 250 in the slow hour of Dec 22, on his 24 cores and on the VM's four alike.
Always measure the installed build beside the new one in the same hour: 0.7.1 took 10 s for a land on Dec 21 and 27 s on Dec 22. The game makes the columns it is asked for in any order, so what is needed first is asked for alone
(`Realm.survey`, `Realm.Beyond`). A Standing Stones land finds its road only at the fourth seed or so: each try costs its first 40 columns. `boot_here.py --slowland 90` (or 250) gives the test server a generator of that pace; without it a land is there
at once and nothing that waits for one is ever seen.

**Marks on a player that stay for ever.** Three faults of one kind were found in one evening. A task queued in a world is lost when that world closes, and a land closes as soon as its last player has gone: whatever says "he waits no more" is said as he
leaves, never by a task of the world he may leave (`OnFoot.waitsNoMore`). Whatever is sent a moment later (`Compat.after`) asks first whether he is still there (`state != DONE`). And there is always a way out of a land that is not ours: what was
taken from a player is kept by his id (`Hotbars`, `Modes`, `Screens`) and given back wherever he turns up.

**`EventTitleUtil.showEventTitleToPlayer`** says its second line may be null and fails when it is: send `Message.empty()`.

## What one play of 43 minutes showed, and where the client writes its faults down (2026-12-23, Hytale 0.8.3, build 0.8.2-f)

**The client keeps a log of its own**: `UserData/Logs/<date>_client.log`. It names what the server cannot know. After every play:
`grep -a -v SingleplayerServer <log> | grep -a "WARN\|ERROR" | cut -d'|' -f2- | sort | uniq -c | sort -rn`. On Dec 23 it said, and no test here had:

| Its line | What it was |
|---|---|
| `Could not find particle system settings: Rpg_Prop_Crit` (17 times) | A prop's name sent as a particle system (`NumberCue`). A prop is a body that is stood up; `EffectCue.particle` now refuses one |
| `Texture width/height must be a multiple of 32 and at least 32x32: Items/.../Mote_Blood_Texture.png (256x16)` | Nine textures of motes, lines and worn things 16 or 8 px high. `prop3.write_model` pads them; `PropAssetsTest.everyTextureHasASizeTheClientTakes` |
| `Missing third person animation for item: Rpg_Folk/Walk` and 100 more | An item set of ours without the movement clips; the body's own model has them, so nothing is missing on the screen |
| `Couldn't find attachment target: R-Attachment` | One for each shot of the Skeleton Archer: the game's own bow clip |
| `A Equipment packet had been received on the local player` | One for each time a hand is given something; nothing comes of it |

**A shove on a player.** `KnockbackComponent` with `ChangeVelocityType.Set` and **no `VelocityConfig`** never slows down: 6 blocks a second threw him 60 blocks in 0.43 s, 15 the first time. Every blow of the game carries one
(`Common_Melee_Damage`: air 0.97 and 0.96, ground 0.94 and 0.3, threshold 3, `Exp`). `Wander.push` carries the same now, and puts him back where he stood should it ever happen again.

**Many of the game's particle systems never end.** `Effect_Heal`, `Aura_Heal`, `Buff_Windstrikes`, `Ability_Windstrikes`, `Effect_Poison`, `Void_Shield`, `Sword_Charge` have no `LifeSpan` and spawners with `TotalParticles` -1 or none:
`ParticleUtil.spawnParticleEffect(..., duration 0, ...)` leaves them in the world for good. The crosses of every Mend stood on the road and in his eyes when he was given them back. `EffectCue.particle` gives everything an end (`MOST`, 2.5 s; `look.json` `seconds.land`, 1.1).

**F on a block** is the game's unless `UseBlockEvent.Pre` is cancelled: the camp's furnace opened the game's window with his own bag in it. On a journey only a seat, a door and a lamp are left to it (`BlockUse`: a use whose interactions
are all `ChangeStateInteraction`); anything else is taken as meant for the nearest thing of the place or station of the camp.

**The abilities' slots** Q, E and R at the lower right are `HudComponent.Abilities`; hidden with the rest now.

**A name over a head (`Nameplate`)** is as large as the world makes it: half a block away it goes across the whole screen. `world/Signs` takes it down within 4.2 blocks of his eyes and puts it back beyond 5.

**The flame staff's fire** (`Weapon_Staff_Crystal_Flame`) is a third of the picture in his own hand; his staff on the road is the same model without particles (`Rpg_Road_Staff_Flame`).

**A stance held with the wrong thing in the hand.** `Spear:Idle` is the battleaxe's (the set's parent): the shaft lies across the body, 27 px before it. With a staff it looked as if the Healer sat with it on her lap through every fight.
How a held thing's long side lies in a clip: pose the player's skeleton (`tools/clip_times.py`, `Rig`) and turn (0, 1, 0) by `R-Attachment`. Upright (up 0.9 or more, clear of the body): `Staff:Idle`, `Longsword:Idle`,
`Battleaxe:CastLeftCharging`; aslant in front of the body: `Spear:Guard`; level: `Sword:Idle`, `Bow:Idle`, `Club:Idle`, the bare `Idle`.

**The wolf's face** on the turn bar stayed empty (its mask and its picture are in order and the client says nothing): creatures have painted heads of our own since (`design/render/creatures5.py`), so the bar needs no picture of the game's.

**His PC while he played and filmed**: 99 degrees on the processor, by his own tool on the screen.

## One atlas for all of the interface's pictures (2026-12-24, Hytale 0.8.3, build 0.9.0, his game)
- **The client packs every custom interface picture into one atlas** of 16384 by 8192 px (134 M px): the game's own (17.5 M px) and every pack's, the largest first. What finds no room is drawn as a **red cross**, and the client's
  log has a line for each: `Texture atlas rejected image: Hud/FragmentRPG/Kit/...`. 0.9.0 brought 121 M px of ours, and 1,622 pictures were turned away: 1,370 of the kit's, 114 of the road's, 130 of the game's own buttons. 0.8.2 had
  38 M px and lost none. The largest are packed first, so it is the small ones (icons, keys, digits, bars) that go missing.
- Of a picture and its @2x the client takes one: count the larger.
- **We hold ours to 60 M px** (`AtlasTest`; about 45 M now). `tools/atlas.py` says how many pixels a unit each family has, and both exporters ask it (`kit3.py` `put`, `map6.py` `Pack.save`); `python3 tools/atlas.py` prints what each group
  takes, `python3 tools/atlas.py fit` brings pictures that lie there already to their size. The rule: no more pixels than a picture is shown with on 1920 by 1080, where a unit is a pixel; what is wide (over 150 units) has one file; soft
  light has half or less; an @2x only beside what is small.
- A strip's frames may have fewer pixels than the element that plays them: the wheel of light behind the evolutions was 320 px drawn at 1,120 since 0.7 (seen in his game). `kit.json`: `sheet` is in pixels, `show` in units.
- A 9-slice's `Border` counts in the 1x picture's own pixels, so a 9-slice is either a px a unit alone, or has both files.

## What his game showed of 0.9.0 (2026-12-24, Hytale 0.8.3, builds 0.9.0-a and -b, played by Claude while he was away; two recordings of 16 minutes)
- **A player whose size changes loses his hair and his clothes.** Whenever a player's `EntityScaleComponent` changes the client builds the body anew and leaves the skin's parts off ("Giant" stood there bald and bare, and stayed so).
  `PlayerSkinComponent.setNetworkOutdated()` with every change of size and again 70 and 300 ms later (`FormCue.clothes`) gives them back: seen in his game with 0.9.0-b. An NPC keeps its own (its parts are in its model).
- **An effect "travel" with nobody to go to is a wave along the ground at the whole other side** (`EffectCue`, `WaveCue`). A move on a friend that was cast on oneself had nobody either: a Ward on herself sent purple crystals up all round the
  enemies. The stage writes no travel for it now (`StagePlayerTest.whatOneCastsOnOneselfFliesNowhere`).
- **The film tool (`reel6.py`) shows what his game shows.** Moves played in the game and filmed here were laid beside each other, moment by moment: same pieces, same places, same time. What it cannot show: the world's own lamps, the client's bloom, trees
  and rocks before the lens. A move that takes the hour to midnight (`Extras.MIDNIGHT`) lets every coloured lamp of the place light the ground.
- **Smooth.** In the first 110 s of the first recording (240 pictures a second in the file) no picture stood still for 0.09 s or longer.
- **An item has a size** (`Item.Scale`, a number, inherited): `Rpg_Road_Staff_*` 0.7 and `Rpg_Road_Battleaxe_*` 0.8, because the staff stood over an eighth of the picture all the way (`tools/hands_rpg.py` `SMALLER`).
- **What is put on ground that does not live yet comes back by itself, with a mind of its own** (0.8.3, `UpdateLocationSystems.updateEntityInChunk`): an entity added in a section that is there but not ticking is taken out of the store at once, kept
  with the section, and added again when that ticks. The reference is dead, so our code took it for a refusal and tried once more, with a stand-in and then with a Warrior of ours: beside the last boss stood three Warriors, an Eye, a Spectre and two skeletons that nobody held; they fought, died and
  left their bones and scraps in his bag. `Realm.lives(store, at)` asks first, everywhere something of ours is put down (`spawnAs`, props, words, captions, bolts, worn things). `boot_here.py trial strangers` holds it: with the question left out it finds the stranger, with it none.
- **A step that is counted by the clock can be missed.** The skill bar slides in five steps of 45 ms and its card was to go "at step 1"; after a late tick the first step is the second, and the card stood there through all the enemies' turns. What is to happen once at the beginning is asked as "the first time", not as a number
  (`PanelCue.slide`).
- **The second line of the game's event title is small capitals of about 13 px on 1080 lines.** What a player must read stands on the first line (`SceneCue` "title": what to know about an enemy large, its name small over it).
- **A flip that is offered for the Afterglow alone** read "a hit for 70 ... a hit for 70". The card says what comes of it now (`Flips.tells`: ", and 35 more from Afterglow").

### Driving his game without his hand on the mouse (what worked on Dec 24)
| Wanted | What does it |
|---|---|
| A cell of the bar | `hold_key` with its number for 0.15 s; the same key again does nothing: take the raised card with a click |
| Aim at somebody | a click on them, in the left and middle of the picture. Right of about x 1000 of 1389 a click reaches nobody: the Claude window lies there and is not in the screenshot |
| Turn the view | the pointer cannot: `/tp ~ ~ ~ --yaw=90 --pitch=-5` in the chat |
| Walk | `hold_key` w, a, s, d. While he walks the pointer is caught: `left_mouse_down` and `left_mouse_up` without moving, not `left_click` |
| Be anywhere on a journey | `/rpg journey jump <land> <day> <stop>`, `/rpg journey night <land> <day>`; the last boss of a land is day 4, stop 1 |
| See evolutions, enemies, the band | `/rpg check 26 all`, `Tank` or a name; `/rpg check 21 foes [land]`; `/rpg check 22 band 1` |
| End a fight won | `/rpg win` (twice for the Void Guardian, whose heart goes on without him) |
| Stand before whatever waits next | `/rpg journey here` (0.9.0-e): some twelve blocks before it, looking at it, the band round him |
| Film it | Win+Alt+R (`super+alt+r`, the system-keys grant). The file runs about 2.8 s ahead of the clock the Game Bar shows. **Look for its widget with the running clock at the top right**: once the key did nothing and half an hour was not filmed |
| The moments round a boss | `/rpg check 25 chieftain enters half falls won`, `/rpg check 25 brute lost`, at home on flat ground |
| Another land of the same journey | `/rpg journey back`, then `/rpg journey jump 3 4 1`: a jump out of one land into another is refused |
**A journey's save is his**: `/rpg journey new`, `jump` and `night` write over it, and a journey won in a test builds on his home (`home/`). Copy all of `mods/Fragment_RPG/` of the world aside first, and put it back with the world closed.
**Full control is kept until the very end**: `computer_release_full_control` clears the approval, and only he can give it again.

## What his game showed of 0.9.0-d and -e (2026-12-24, 20:37 to 21:47 Central, Hytale 0.8.3; three recordings, 38 minutes)
- **The client's lens goes by the world's slowed time too.** A cut (a shot with lerp 1) that is sent while `TimeDilation` is on is a swing of four to five pictures. Time runs again first, then the cut (`SceneCue`, "arc": `Slow` ends, `timeRuns`, then the camera).
- **Whoever quits inside an instance world of ours comes back into a hall of portals of the game's own** (`instance-Defaults-CreativeHub-...`, "Crossroads"; chat: `Failed to find "instance-...". World has been reset to ...`). Nothing there says that his journey is saved. So a journey sets a mark on disk
  (`journeys/<id>.out`) from its first step until it is left by a way of ours; whoever has it at a login is brought home to the island 1.2 s after he sees a world (`Homes.returns`), told there that the journey is saved, and `/rpg home back` leads to his own world. The game keeps no way back for him: `InstanceEntityConfig`'s return
  point is gone or leads into the hall, so the default world's own spawn is the last resort. `boot_here.py trial quit`, `leave`, `crash` hold it.
- **How large a body stands is `scale` in `clips.json`, "units"** (Void Guardian 0.65: 3.04 blocks instead of 4.67). The films of `reel6.py` had asked a table in the tests that knew five names and said 1.0 for all others, so a boss's scene was made for a body half as large again as his game shows.
- **`PageView.hide` shows the band's plates again.** Whatever slides the bar away in the middle of a picture must keep them hidden itself (`PanelCue.slide`, `Held.Thing.PANELS`).
- **What stands at a place is not always what one goes to.** The gold light and the count of steps stood at the tall thing over a clearing, ten steps before the enemies: they looked missing. Both stand at the pack itself now (`OnFoot.aim`).
- **Three of eighteen forks hung their signs over each other's ways.** Where the next clearing lay as far to a side as ahead, the outer way had no room on its own side and ran over the others. Such a clearing costs more now (`RoadFinder.across`), and a fork whose ways do not lie left, middle, right as far as one sees is looked for again
  elsewhere (`Trail.ordered`; only on the worst ground it stays).
- **The client turned away sixteen old trial pictures** (`Particles/FragmentRPG/Trial_*.png`): their sizes are no multiples of 32. A line each in its log and nothing else; no fight uses them.
- A jar of 41 MB goes to his PC as a delta against the one that lies there: `tools/jardelta.py make <old.jar> <new.jar> <delta>` here, `apply` there, byte for byte the same jar (1.5 MB from -d to -e).
