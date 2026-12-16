# The rules, the model and the Java port: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

## Rules

- The rules live in plain classes with no Hytale in them: nothing under `dev.fragment.rpg.rules` imports
  `com.hypixel` or leans on another package of the plugin (`DataTest` holds that). Since 0.1.34 that package is the
  d20 rules (until then `dev.fragment.rpg.d20`, beside rules v0.3's `dev.fragment.rpg.rules`, which went). World classes only play out what the rules decided, so a new skill cannot break the
  camera. The same holds for `dev.fragment.rpg.stage`. Classes that touch Hytale go under `dev.fragment.rpg.world`.
- `rules/rules_d20.py` is the reference model of the game's rules since Dec 11 (it is built on `rules_v0.py`, which
  stays in the repository for that; v0.3's Java package, its tests and its fixtures went in 0.1.34). If a port and the model
  disagree, the model is right until the design doc says otherwise. A mock or a doc that names a number takes it
  from the model, never from memory.
- A rule or a number changes in this order: the design doc (the d20 tab), `rules_d20.py`, `python3
  tools/check_d20.py` and the tables (`tools/tables_d20.py`), `python3 rules/tools/export_d20.py` (it writes
  `src/main/resources/rpg/{rules,skills,classes,creatures}.json`), the Java rules if the change is more than a
  number, then the fixtures made again (`rules/results/d20/README.md` has each command: the tables, 50 fight logs,
  the run lines, the run log) and `mvn -q test`. The Java data files are never edited by hand. `rules_v0.py` is not
  changed any more.
- The simulated player (`src/test/.../rules/sim/SimPlayer.java`) is a test helper. Game code never calls it.
- A rule test worked by hand asks `Dice.damage` for what a blow does (a hero's traits are in it) and takes a
  creature's affix off before it sets its health to 0 to win a stage (a splitting elite leaves two).

## Tests, the simulator and the model

- `mvn -q test`: 215 tests in about a minute. They hold the Java rules to the model (115 tests, `src/test/.../rules`):
  50 fight logs line for line (`rules/traces/d20`), six tables character for character (`rules/results/d20`), 1,200
  runs one by one, one whole run of each party roll by roll (`run_log.txt`), and 51 rules worked by hand on loaded
  dice (`RulesTest`, `RunTest`, `StylesTest`: `Loaded` makes the next d20s and d4s show named faces). A failure there means the
  port and the model disagree; do not "fix" the fixture. (The fixtures keep their folders' old name, `d20`.) They also
  hold every action's cue list to the Motion tab (`StagePlayerTest`, `BarTest`), the scheduler (`CueScheduleTest`) and
  the interface to the client's rules (`UiMarkupTest`: it runs the interface's own code against the game's real
  `UICommandBuilder`, some 30,000 commands, and looks up every element id in the markup and every texture in
  `kit.json` and on disk; the pom's surefire `argLine` sets the game's log manager, without which those classes will
  not load).
- The simulator has the model's commands and prints the model's output (`rules/sim/Sim`, test side): `mvn -q test-compile exec:java -Dexec.args="runs 1000"` (also `met`, `fights`, `tiers`, `tune`,
  `trace N`; party names and `KEY=value` or `BOSS.dmg=2.5` as in the model; a key the Java rules do not have is
  refused). 6,000 runs take about 8 s; the model needs over 3 minutes. Two more: `lines n` (one line a run) and
  `runlog n` (whole runs fight by fight; `python3 rules/tools/run_log_d20.py n` prints the same from the model, so
  `diff` shows the first line where the two part ways). `cues N` prints a fight as the stage will play it, cue by
  cue, and `pace n` adds up how long whole runs take to play.
- The d20 model: `rules/rules_d20.py` (from `rules/`: `python3 rules_d20.py fights |
  runs | met | tiers | tune | trace`, party names and `KEY=value` as in v0.3's model; a key is one of its own `D` or of
  `rules_v0`'s `K`; `SET=core` is step 2's model, `SET=slice1` the first slice's, `SET=slice2` the rules as taken on
  Dec 11, before his ladder and the Onrush declared first, `SET=slice3` Dec 12's before the bar's four skills, and
  `SET=slice4` Dec 13's before styles). Its Java twin is
  `dev.fragment.rpg.rules`, which plays its default path only: a switch for a draft that was left out works in the
  model alone, and `export_d20.py` fails if one changes its value (port the rule first). A number of it changes in the draft tab first, then in `D`; `python3 tools/check_d20.py` must pass
  (3,716 checks, five of them that `SET=core`, `SET=slice1`, `SET=slice2`, `SET=slice3` and `SET=slice4` still play their traces: a new rule draws nothing
  and changes no choice while its key is off; before a slice's tables move to their own folder, `runs 60` and
  `fights 200` under the new set are compared with the committed model's), and
  `python3 tools/tables_d20.py` makes the tables in `rules/results/d20/` again (about 14 minutes, in the
  background; that folder's README has each command). `tools/grid_d20.py <n> <parties> name:KEY=value,...` plays
  named changes side by side on both cores (500 runs of two parties: about 40 s a row). `tune_d20.py` finds the
  neighbourhood of the base damage and the step for more heroes by bisection, and its last digits are noise: the
  last step is by hand, a few values on 1,000 runs each with `grid_d20.py`. 1,000 runs of one party take about
  40 s; 500 runs carry about 2 points of noise, so a difference between two rows under 4 says little, and a
  number is called on 1,000. A new part of the model gets a key that turns it off, a row in `tables_d20.py`
  `PARTS`, and a check; a trick that is the enemies' gain of a later act stays off until the heroes' tools of
  that act are in (the witch's chant, `AURA`). A check that leans on how hard a blow lands builds its own blow:
  two failed when the damage was retuned. A slice is sized before it is tuned: if its first drafts take a party
  past 90% at the old numbers, the drafts are too strong, and a tool that must be cut is cut in the tab too.
- The model's fixtures need Python 3.12 or later: its `sum()` carries the rounding error along, and the Java rules add
  up the same way (`Stats.sum`). With a plain sum a choice between two options equal to the last digit can go the
  other way: rare (one cell of the tier table changes), but every run after it in that stream then differs.
