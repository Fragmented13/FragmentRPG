# Code review: is FragmentRPG ready to grow? (lane `code`, Dec 16)

Read in this session: `rules/rules_d20.py`, `rules/tools/export_d20.py`, every class under `dev.fragment.rpg.rules`, the
named parts of `stage` and `world`, the tests, the change-rule skill, the d20 draft's proposal. `mvn -o -q test` ran
in a copy (`code/repo`, tar copy of the working tree at 00:49): **215 tests, 0 failures, exit 0** (surefire reports).

## The five strongest findings

1. **The exporter breaks the game the next time anyone runs it.** Running `python3 rules/tools/export_d20.py` on the
   model as committed adds `"UPGRADES": 0, "TRADES": 0, "RANKS": 0` to `rules.json` (diff against the committed
   file). The Java `Rules` refuses any key it has no field for, so `DataTest` and `RulesTest` then fail with 5 errors:
   `rpg/rules.json names rules that do not exist: [UPGRADES, TRADES, RANKS]` (`code/mvn_export.log`). The plugin would
   not load. Cause: commit 2f4800f (Dec 13) added three keys to `D` and did not put them on `HELD`
   (`export_d20.py:26`). No test checks that the committed data equals what the exporter writes, so the gap went
   unnoticed. Step 6 of the change-rule skill will hit this.
2. **Every special rule is a branch on a name, written twice.** Neither side has a shared description of an effect.
   The model branches by name about 75 times: 29 `style ==`, 10 `react ==`, 8 `cp ==`, 20 `ur(u, "<upgrade>")`, 7
   tricks by creature name, and `name == "Tank"/"Mage"/"Warrior"` for deeds (`rules_d20.py:865, 893, 895, 1443,
   1518`). Java has 38 `Style.X`, 14 `Power.X`, 5 `Reaction.X` and 8 `Trick.X` references in `rules`, plus some in
   `stage` and `world` (grep counts). The styles commit (fe9fce8) changed 12 Java main files: Fight +154, Run +159,
   Road +139, Dice +43, StagePlayer +42, Battle +40 and others. The model's half (49cba0b) added 255 lines. Twelve
   classes with three subclasses and ten upgrades each would add about 330 branches in the model and about 400 in
   Java (an extrapolation at today's rate per item; table in §2).
3. **Upgrades are data in name only.** `UPS` gives each upgrade an effect dict (`dmg`, `inn`, `echo` …), but the
   rules read them by upgrade name: `UP["Thick Skin"]["inn"] * ur(tgt, "Thick Skin")` (`rules_d20.py:672`),
   `heal_mult` reads "Greater Mend", `shield_mult` reads "Bulwark" (`:1639-1648`). A new upgrade that reuses the `inn`
   key does nothing until code names it. Only `dmg` + `skills` is generic (`up_mult`, `:1629`). Java has no upgrades,
   no subclasses and no ranks.
4. **Old saves break on the first content change.** `Run.fromJson` copies the saved power and door tallies with
   `System.arraycopy(powers, 0, r.tally.powers, 0, r.tally.powers.length)` (`Run.java:782-783`). With a fifth class
   power the enum is longer than the saved array, so the copy throws. `RunSaves.read` then moves the file to `.bad`, and
   the player loses the run. Styles were read with `Math.min` (`:786`) after the same lesson; the other two were
   not. Saves also store enum words and skill names with no rename table, and no hash of the content they were made
   under.
5. **Two heroes of one class do not work, and four players share global settings.** Only the first Step In and the
   first Vigil in the party are wired (`Fight.java:137-138`: `step == null && …`), so a second Tank's reaction never
   fires. The model keys upgrades and style ranks by class name (`state["ups"][p.name]`, `state["ranks"][p.name]`,
   `rules_d20.py:1835, 1851`). There is one pool of kept dice (`Supplies.kept`). On a server with four players, any
   of them can change the shared defaults: every subcommand calls `requireNoPermission()` (`RpgCommand.java:273,
   291`). That covers `/rpg look` (look.json for everyone), `/rpg stage set`, `/rpg speed` and `/rpg calm` (the
   plugin-wide defaults, `:229, 236`), and `/rpg skip`, which wins stages and saves the result as a normal run.

## 1. What a new piece costs today

Counted from the code paths each kind of change touches, and checked against the commits.

| Addition | Model (Python) | Java rules | Stage / world | Data | Tests | Typical size |
|---|---|---|---|---|---|---|
| Skill with existing fields | `S(...)` in `rules_v0.SK` or `rules_d20.SK`; a kit row; maybe `FIRE`/`ARROWS`/`AREA` tables | none (skills.json) | `actions.json` entry (template + element), kit textures `Skill_/Word_/Caps_<name>` by script | export | fixtures regenerate (tables 14 min) | ~5 files, ~20 lines |
| Skill with a new effect | new field in `S()`, code in `attack()` (`:764-955`) | `Skill` field, `RulesData` read, `Fight.finish` branch, `FightLog` + `TextLog` line equal to the model's | `StagePlayer` case if it shows | export | check_d20 + a hand test | ~9 files, ~150 lines |
| A status | `Unit.reset` field, `upkeep`, `outcome`/`rolled`, log text | `Unit` field, `Skill.Keyword`, `Fight` apply + upkeep, `Dice` read, TextLog | `StagePlayer` 876-889 switch, HUD tag, an effect in look.json | — | as above | ~10 files, ~120 lines |
| Class power | `POWER`, `D` keys, `act()` or `daybreak()`-style function, sim choice in `choose_action` | `UnitDef.Power` enum, `Fight` 254-354, `Player` quick, result counter | `StagePlayer` 100/253/268, `Battle` 1157-1163, `Deck.POWER_PIECE` | export | hand test | ~10 files, ~200 lines |
| Reaction | `REACT`, key, branch in `attack()`, sim value in `attack_value` | `UnitDef.Reaction`, wiring in `Fight` 137 or `finish`, log | `Flips` (Afterglow pattern), StagePlayer | export | hand test | ~8 files, ~150 lines (0873cc7: model +186, check +202) |
| Subclass (style) | ~32 model lines each (255 / 8 in 49cba0b) | ~70 Java lines each (fe9fce8 changed ~560 lines of Fight/Run/Dice for 8) | Road card text (`Road.java:490-535`), StagePlayer | export + `StylesTest` | ~12 files |
| Upgrade, 3 ranks | `UPS` row; then a named read at every place it acts; `fits()` branch if it is a new kind | not built: today the whole system | an offer card, art | — | — | 2-5 places in the model per upgrade |
| Creature with a new trick | `tricks()` line, a `Unit` flag, a branch where it acts, the exporter's `TRICK` table and its assert (`export_d20.py:46, 141-146`) | `UnitDef.Trick`, `Unit.java:224-229`, branch | look.json model, clips | export | — | ~8 files |
| Boss with phases | **no phase concept**: only `BOSS.enrage` (two actions under a share of health) | none | none | — | — | a new system (L) |

The skill path is cheap because `actions.json` and `look.json` choose by template and element. Everything that is a
rule rather than a number is expensive. It must be written twice, logged twice word for word (the 50 traces compare
`TextLog` to the model's lines), and staged once.

## 2. Data and code on each side

**Data today:** every number (`D`, `K` → `rules.json`, read by reflection in `Rules.java`); skills (`kind`, `mult`,
`target`, `kw`, `chance`, `turns`, `payoff`, `aim`); classes and creatures (weights, Armour, Ward, rank, Speed, kit,
AI move list with `when`); the stage's motion (`actions.json` templates, `look.json`, `stage.json`).

**Code today:** the name tables that the exporter turns into fields (`ARROWS, FIRE, LIGHT, BLUNT, AREA, UNDEAD`,
`TRICK`, Pounce's `leap`: `export_d20.py:84-95`); every power, reaction, style, trick, upgrade, affix and deed; the
simulated player's valuation of each of them (`attack_value`, `choose_action`, `fits`).

| Family | Today | Model refs / item | Java refs / item | 12 classes × 3 subclasses × 10 upgrades |
|---|---|---|---|---|
| Styles/subclasses | 8 | ~3.6 | ~4.8 | 36 → ~130 model, ~170 Java |
| Powers | 4 | 2 | ~6 (rules + stage + world) | 12 → ~24, ~75 |
| Reactions | 4 | 2.5 | 1.5 | 12 → ~30, ~18 |
| Upgrades | 24 (model only) | ~0.9 named reads | — | 120 → ~110 model, ~130 Java if ported the same way |
| **Total** | | **~75** | **~65** | **~300 model, ~400 Java** |

The extrapolation assumes later items are as heavy as today's. A deed per subclass and a Road card per subclass
come on top.

## 3. The saved run

`Run.toJson` (`Run.java:642-737`, `SAVE_VERSION = 2`) holds the class names, allies, the RNG state, level, stage index,
fails, minutes, door offer, supplies (potions, food, bought, the Seer's kept dice), camps, a tally of counts (arrays by
enum ordinal: doors, powers, styles), each member's health, carry `[sigc, flips, uses, sides]`, kit as skill names,
style word, pending learn and style offers, and a checkpoint copy of the same. `Road.toJson` adds the step name;
`RunSaves` adds seed, coop and stage. Reading is strict: an unknown skill, class or enum word throws, and the file goes
to `.bad`. Version 1 is read; any other version is refused.

What growth does to it:
- A new class power or door: **every old save is lost** (the arraycopy above).
- Renamed skill, class or style: the save is lost. No alias table.
- Subclasses and upgrades: new per-member fields (subclass, upgrades with ranks, offers in hand). A v2 save lacks them,
  which is safe if they default to none.
- Unlocks (subclasses earned by deeds) last between runs. The run file cannot hold them, because it is deleted at
  `OVER` (`RunSaves.write`). They need a profile file of their own.
- The RNG resumes draw for draw only under the same rules. A save made before a rules change plays on differently.
  That is acceptable, but should be known.

The migration rule to adopt is in SPEC item 3.

## 4. Faults

| # | Where | Fault | Reproduce | Fix |
|---|---|---|---|---|
| F1 | `export_d20.py:26` | HELD misses UPGRADES, TRADES, RANKS: export → plugin won't load | run the exporter, then `mvn test -Dtest=DataTest` | add them to HELD, and the subclass/upgrade numbers to UNREAD; idempotence test |
| F2 | `Run.java:782-783` | arraycopy by the new enum's length | save, add a `Power`, load | copy `min(len)`; better: maps by id (SPEC 3) |
| F3 | `Fight.java:137-138` | second Step In / Vigil never fires | party of two Tanks | wire each reactor to its own; the model must agree first (`rules_d20.py:1403-1404`) |
| F4 | `rules_d20.py:1835, 1851`; `Supplies.kept` | upgrades, ranks, kept dice keyed by class or shared | two Mages with UPGRADES=1 | key by seat index |
| F5 | `RpgCommand.java:273, 291` | no permission on any subcommand | a guest runs `/rpg look flight.ice X` | permission for skip, look, stage set, check; per-player speed and calm |
| F6 | `Input.java:53-63` | `key` does not require `CHOOSING`. A key press queued before a stop can still call `showBar` → `b.hud.send` after `tearDown` removed the HUD (`Battle.java:1625`). Likely a client UI error (not verified in the game) | press a number key on the same tick as `/rpg stop` or a disconnect | `if (b.state != State.CHOOSING) return;`, plus `state == DONE` checks inside every `world.execute` lambda in `RpgPlugin` |
| F7 | `RpgPlugin.java:108-118` | a tick is queued every 33 ms whether or not the last one ran. Under lag, ticks pile up on the world thread (with four fights, four times over) | a slow world with four fights | one `AtomicBoolean queued` per battle, cleared at the start of `tick` |
| F8 | `Battle.start` (`:258-284`) | no check that two arenas overlap. Two players who start fights side by side get one arena inside the other (grep finds no overlap test) | two players, `/rpg run` a block apart | keep a registry of arena boxes; refuse, or move the new arena |
| F9 | `Battle.skipTo` (`:1219`) | a skipped run is saved like a played one | `/rpg skip 27` | mark the run `tested` in the save, and gate the command |
| F10 | `RpgPlugin.shutdown` (`:100-106`) | stop is queued after the ticker dies. If the world is gone, it never runs. Recovery depends on the hotbar file and on `PlayerGuard`, and NPCs are NonSerialized (`Battle.java:853`), so nothing leaks into the world. Low risk | stop the server mid-fight | log which battles were not stopped |
| F11 | `RpgPlugin.java:142` | every click is logged at info | four players clicking | log at fine, or only with verbose |

The guard: `DataTest.theRulesTouchNoHytale` (`DataTest.java:117-127`) scans only the `rules` folder, by text. A grep
shows `stage` is clean today (only its `package-info` comment names `com.hypixel`), but nothing guards it. An
`ArchTest.java` (ArchUnit, both packages, compiled classes) and a pom change appeared uncommitted in the repository
at 00:52 tonight, after my copy. My test run did not include them. Commit them only after a run shows the six tests
pass.

## 5. Tests: what they hold and what they miss

They hold a lot. The 50 traces line for line (`TraceTest`), 9 tables character for character, a run read back at
every question (`RunSaveTest`), 26 + 12 + 13 hand-worked rules, the cue lists, and 30,000 interface commands against
the game's own builder. Their weakness: every equality test is between two hand-written copies, so a rule that is
wrong the same way in both passes. They do not hold:
- that committed data equals the exporter's output (F1 went through);
- an old save file kept as a fixture (v1 and v2 read paths have no real file);
- any party except `coop` and `solo` (no duplicate class, no two-hero party in the fixtures);
- concurrency or lifecycle in `world` (stop, disconnect, queued input);
- the keys that are off (`HELD`) in Java, by design. Their model checks exist in `check_d20.py`;
- coverage: nothing says which branch of `Fight.finish` no test reaches.

## 6. Update 9 (Java 27)

- **Build.** The 0.8.1 server jar is class file 69 (Java 25: `od` of `World.class`). If Update 9's jar is 71, the cloud
  JDK 25's javac cannot read it, and `mvn package` fails. Install a JDK 27 in the workspace and keep
  `maven.compiler.release` at 25 until the game requires more.
- **Tests.** `UiMarkupTest` and the surefire `argLine` load the game's own classes (`HytaleLogManager`,
  `UICommandBuilder`) inside the test JVM. On JDK 25 those tests would stop with `UnsupportedClassVersionError`.
- **Runtime.** Our Java 25 classes already ran on the game's JRE 27 (tech notes, Dec 4 world). Reflection in `Compat`
  (`scheduleAfter`, task registry) must be checked again with `javap` on the new jar.
- **Notes.** EntityEffect, ModelVFX and ParticleSpawner packets without an Id now fail on write: `FxAssetsTest` should
  assert an Id on every generated one. The client skips one-shot particles when full: a hit's read must not rest on a
  particle alone. Server versions are pruned (five kept: not verified), so `0.8.1` may vanish for a fresh clone.
- Gson 2.11 (provided) and Maven 3 are not known to break on 27 (not verified).
