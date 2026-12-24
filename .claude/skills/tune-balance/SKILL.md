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
  `SET=<name>` plays an earlier state of the rules. Since Dec 22 `play` is the set the game plays (growth, fair hits),
  `SET=foes` the same with the new enemies, `SET=play082` what `play` was until Dec 23, and `SET=play070` before growth.
- **Whole journeys, in Java** (the fast way; targets of Dec 22: 85 to 90% for each of five bands of four heroes, a plain blow
  28 to 33% of the Mage, full to down in one round under 2% of fights): `mvn -q test-compile exec:java -Dexec.args="journey
  tune 2000 [SET=foes] short"`; `journey hits` prints what a blow takes, as `rules/tools/hits_d20.py` does; `journey pace 300` how long the fights
  last, by land and kind (rounds, segments, seconds; targets of Dec 23: a mini-boss 5 to 7 rounds in the middle and at most 9 in 95 of 100, a boss 6 to
  8 and at most 11; a plain fight of the lands at `RD.FOE=0.65 SLIP=0.4` at most 34 segments in lands 1 and 2 and 40 in land 3). Read a careful player
  (`SLIP` 0.1, the default) and a hasty one (0.3 to 0.5) side by side: what suits the first can clear 17% for the last.
- **Rows side by side**: `python3 tools/grid_d20.py <n> <parties> name:KEY=value,KEY=value ...` (a row's name holds
  no second colon). 500 runs of two parties take about 40 s a row on the two cores.
- **The Java simulator** plays the default rules about 30 times faster: `mvn -q test-compile exec:java
  -Dexec.args="runs 1000"` (6,000 runs in about 8 s). It refuses a key the Java rules do not have, so a draft behind
  a key is measured in the model.
- **Any party** can be written out for the Java simulator: heroes, a slash, allies, a plus between names
  (`tune 1000 Tank+Healer/Wolf+Wolf Warrior/Bear+Wolf+Owl`). The word `study` stands for the review's 26 parties of
  Dec 16 (`tune 1000 study`, about two minutes). The target since the review: every party a player would try
  clears between 55 and 75%, not only `coop` and `solo`. Which allies fill the empty seats moves a party by up to
  40 points (Tank and Warrior with Bear and Owl 30.1%, with two Wolves 69.4%), so name them.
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
