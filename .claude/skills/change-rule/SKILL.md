---
name: change-rule
description: Use when any rule or number of FragmentRPG's turn rules changes, or a class, skill, creature, upgrade or subclass is added. Gives the fixed order (design doc, the Python model, its checks and tables, the export, the Java port, the fixtures, the tests) and what keeps the port equal to the model.
---

# Change a rule

`rules/rules_d20.py` is the reference model. The Java rules (`dev.fragment.rpg.rules`) must equal it roll for
roll, and the fixtures hold them to it. A change goes through every step below, in this order. `reference.md`
beside this file has the standing text: what the tests hold, the simulator's commands, the model's sets and keys.

1. **The design doc first** (the d20 tab; the `sync-design-doc` skill). A row says whose call it is: Angel's, with
   his words and their time, or Claude's, marked as his to overrule. A row marked Proposed is not decided.
2. **The model.** A new part gets a key in `D` that turns it off, and with the key off it draws nothing from the
   dice and changes no choice. Add a named set to `SETS` that plays the rules as they were before the change.
3. **Size it before tuning.** Run the new part at the old numbers (`tools/grid_d20.py`). If a party passes 90%, the
   draft is too strong: cut it in the doc too. Then tune (the `tune-balance` skill).
4. **Checks.** From `rules/`: `python3 tools/check_d20.py` must pass, with a new check for the new part and a check
   that each named set still plays its traces. A check that leans on how hard a blow lands builds its own blow.
   If how a roll is read changed (a new way to roll, a small die, the graze, the crit face), also
   `python3 tools/odds_d20.py`: it works every roll's odds out a second time with icepool and its own reading
   rule, and must report 0 differ. Teach it the new reading from the doc's words, not from the model's code.
5. **Tables.** `python3 tools/tables_d20.py` (about 14 minutes; run it in the background and wait with an `until`
   loop, never one long `sleep`). Add a row to `PARTS` for the new part. Before a slice's tables move to their own
   folder, compare `runs 60` and `fights 200` under the new set with the committed model's.
6. **Export.** `python3 rules/tools/export_d20.py` writes `src/main/resources/rpg/{rules,skills,classes,creatures}.json`.
   Those files are never edited by hand. A key with no twin in Java goes onto the script's `HELD` list with the
   value it must keep; the export fails if such a key changes. `python3 rules/tools/export_d20.py --check` writes
   nothing and fails when the committed files are not what the model writes (the checks on a push run it).
7. **The Java rules**, if the change is more than a number. Plain classes: nothing under `rules` or `stage` imports
   `com.hypixel` or the `world` package. The log's lines must equal the model's.
8. **Fixtures.** `rules/results/d20/README.md` has each command: the tables, the 50 fight logs, the run lines, the
   run log. Python 3.12 or later. A failing fixture means the port and the model disagree: mend the port (or the
   model, if the doc says so). Never edit a fixture.
9. **Tests.** `mvn -q test`, all of it. A rule worked by hand goes into `RulesTest`, `RunTest` or a class of its
   own, on loaded dice.
10. **The doc again**: the tuned numbers and what the simulator found, each read off its own output. Then the
    build log (the `log-session` skill).

A number about how the game plays is read off the simulator's own line before it is said or written. 500 runs
carry about 2 points of noise on a clear rate; a number is called on 1,000.
