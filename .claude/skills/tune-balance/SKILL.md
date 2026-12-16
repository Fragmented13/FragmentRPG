---
name: tune-balance
description: Use when clear rates are measured or tuned for FragmentRPG with rules_d20.py, grid_d20.py, tune_d20.py or the Java simulator. Gives the commands, how long each takes, how much noise a row carries, how to wait on a background job, and when a number may be said.
---

# Measure and tune

The target is a clear rate of about 67% for both test parties: `coop` (Tank, Warrior, Mage, Healer) and `solo`
(the Mage with a Bear, a Wolf and an Owl). `coop-nh` and `solo-nh` are the same without a healer. The two tuned
numbers are the enemies' damage (`NORMAL.dmg`, `MINIBOSS.dmg`, `BOSS.dmg`) and the step for each hero after the
first (`COOP_DMG`). The standing text is in `../change-rule/reference.md`.

- **The solo party has one hero**, so the base damage alone sets its rate. Tune the base on `solo`, then the step
  on `coop`: two problems of one number each.
- **The model** (from `rules/`): `python3 rules_d20.py runs 1000 coop KEY=value ...` takes about 40 s a party.
  `SET=<name>` plays an earlier state of the rules.
- **Rows side by side**: `python3 tools/grid_d20.py <n> <parties> name:KEY=value,KEY=value ...` (a row's name holds
  no second colon). 500 runs of two parties take about 40 s a row on the two cores.
- **The Java simulator** plays the default rules about 30 times faster: `mvn -q test-compile exec:java
  -Dexec.args="runs 1000"` (6,000 runs in about 8 s). It refuses a key the Java rules do not have, so a draft behind
  a key is measured in the model.
- **`tune_d20.py`** finds the neighbourhood by bisection. Its last digits are noise: the last step is by hand, a few
  values on 1,000 runs each with `grid_d20.py`.
- **Noise.** One rate near 67% on 500 runs is off by about 2 points, on 1,000 by about 1.5. Two rows of 500 differ
  by up to about 6 points by chance alone. A difference is called on 1,000 runs, and a row that wins a grid is
  played once more on a fresh count before it is believed.
- **What each part is worth** is its row in `tools/tables_d20.py` `PARTS` (the part switched off, 500 runs).
  A part whose row says it is worth nothing while it fires often is a bug until shown otherwise.
- **A study tool that plays several rows in one worker** puts the model's numbers back whole before each row
  (`copy.deepcopy` of `D`, `K` and any table a row changes).
- **Background jobs** are started with `nohup ... &` inside a subshell and waited for with an `until` loop under the
  call's time limit. Never one long `sleep`: a session can stall with nothing running.
- **Saying a number.** Read it off the tool's own output line in this session, then write it. Never from memory,
  never worked back from another number.
