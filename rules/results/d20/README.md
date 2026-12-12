# The d20 rules in the simulator: the rules as taken, with Angel's ladder and the Onrush declared first (2026-12-12)

Each file is what `rules_d20.py` printed for one command, run from `rules/` with Python 3.13. Angel took what the
model plays as the game's rules on Dec 11, and on Dec 12 he picked way B of his ladder for the die; the Java rules
(`dev.fragment.rpg.d20`) are held to these files: its `TablesTest` plays `runs.txt`, `runs_nh.txt`, `met.txt`,
`fights.txt` and the two tier tables and must print the same characters, and its `TraceTest` the 50 fight logs
below. So a file here changes only together with the model, and the Java tests then say whether the port still
follows. `parts.txt` and the folders `core/`, `slice1/` and `slice2/` are the model's alone: their switches have no
twin in Java.
`rules/results/*.txt` one folder up are v0.3's tables, which the old Java rules (`dev.fragment.rpg.rules`) are
still held to until the fight in the game has moved. Three earlier states keep their tables and their own README,
and the model still plays each roll for roll: `core/` (step 2, the core alone: `SET=core`), `slice1/` (Angel's three
calls, class powers and creature tricks: `SET=slice1`) and `slice2/` (the rules as he took them on Dec 11, with
sidesteps and the first reactions, which the Java rules were first ported to: `SET=slice2`; his ladder as it was
measured that evening is there, `slice2/ladder.txt`).

The fixtures beside the tables, in `rules/traces/d20/` (made from the repository's root):

| File | Command |
|---|---|
| `trace_NNN.txt`, N from 1 to 50 | `python3 rules/rules_d20.py trace N` (from `rules/`: `for i in $(seq 1 50); do python3 rules_d20.py trace $i > traces/d20/trace_$(printf %03d $i).txt; done`) |
| `run_lines.txt` | `python3 rules/tools/run_lines_d20.py 300`: one line a run for each of the four parties |
| `run_log.txt` | `python3 rules/tools/run_log_d20.py 1`: one whole run of each party, fight by fight and roll by roll |

The Java simulator prints each of them too (`Sim`: `trace`, `lines`, `runlog`), so `diff` shows the first line
where a port and the model part ways; `runlog 3` against `run_log_d20.py 3` is the quickest wide check (about
15,700 lines). After a change to the model: `python3 tools/check_d20.py`, the tables (`tools/tables_d20.py`),
these three, `python3 rules/tools/export_d20.py` for the Java data, then `mvn -q test`.

New in the model since `slice2/` (Dec 12):
- **Angel's ladder, way B** ("Think B is best"): a party member's crit starts one face lower for every 3 points of
  its Luck, three faces at the most (17); an enemy's is a 20 alone; a natural 20 does a quarter more than a crit,
  whoever rolls it (`LUCK_PER_FACE=3`, `CRIT_FACES=3`, `CRIT_TOP=1.25`; `CRIT_FROM` and `CRIT_FROM_FOE` stay 20).
  The Warrior crits from 19 at level 1, 18 at 8, 17 at 15; the Tank from 19 at level 3 and 18 at 15; the Mage from
  19 at level 4 and 18 at 14; the Healer from 19 at level 13; the Bear and the Wolf from 19 at levels 4 and 3 and
  from 18 at 13; the Owl from 19 at level 11.
- **The Onrush declared first** (his call of Dec 11: "onrush they decide before"; `ONRUSH_BEFORE=1`): the Warrior
  says at the start of his turn, before his quick action, whether he spends a use on a second action; if his first
  action wins the fight (or he falls in it) the second is lost and the use is spent. `ONRUSH_BEFORE=0` plays it as
  the first slice did, taken after the first action.

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh` |
| `met.txt` | `python3 rules_d20.py met 1000` |
| `fights.txt` | `python3 rules_d20.py fights 1000` |
| `tiers_coop.txt`, `tiers_solo.txt` | `python3 rules_d20.py tiers 500 coop` (and `solo`) |
| `trace_001.txt` | `python3 rules_d20.py trace 1` |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:" "crits on a 20 alone (no ladder):LUCK_PER_FACE=0,CRIT_TOP=1.0" ...` (each row's keys are in `tools/tables_d20.py`, `PARTS`) |

`python3 tools/tables_d20.py` makes all of them again, two jobs at a time (about 14 minutes on two cores): the two
parties of a command run side by side and are joined in order, which prints what the one command does.

## How the numbers were found (Dec 12)

Full runs cleared with two fails allowed, 1,000 runs of each party (four heroes; one hero with three allies). The
enemies' damage is a multiple of the base for a normal enemy and a mini-boss, and another for a boss; the step for
each hero after the first stayed at 20%.

| | four heroes | a hero with three allies |
| --- | --- | --- |
| Dec 11 as taken (x 1.76, boss x 2.02; `slice2/runs.txt`) | 66.9 | 67.5 |
| way B, a 20 a quarter more, the Onrush still after (`slice2/ladder.txt`) | 67.6 | 69.7 |
| way B and the Onrush first, x 1.76 and 2.02 | 69.8 | 69.7 |
| x 1.78 and 2.04 | 71.0 | 67.4 |
| **x 1.79 and 2.05** | **68.2** | **66.3** |
| x 1.80 and 2.06 | 64.4 | 65.3 |
| x 1.80 and 2.07 | 63.3 | 68.8 |
| x 1.81 and 2.08 | 66.7 | 65.3 |
| x 1.85 and 2.12 | 57.3 | 58.3 |

So: normal enemies and mini-bosses x 1.79, bosses x 2.05, 20% more for each hero after the first (Dec 11: x 1.76,
x 2.02 and 20%; the first slice: x 1.50, x 1.73 and 19%; step 2: x 1.39, x 1.60 and 18.5%; v0.3: x 1.48, x 1.52
and 12%). The rows between 1.78 and 1.81 do not fall in order: on 1,000 runs a row is good to about 1.5 points,
and the step from 1.76 to 1.79 is the size of the gain from the ladder, which is all this tuning had to give back.
1,000 runs with those: 68.2% and 66.3% (`runs.txt`).

**What the two changes did** (`met.txt` against `slice2/met.txt`, and `parts.txt`, 500 runs a row):
- The party crits on 16.5% of its rolls where it critted on 8.0% (four heroes), and on 14.9% where 7.9% (a hero
  with allies). The enemies' crits are as they were (3.8% and 5.2%). Fights are a little shorter: the party rolls
  17.6 times a fight where it rolled 18.9 (four heroes), 15.3 where 16.0.
- Without the ladder (a crit on a 20 alone, as on Dec 11) both parties clear about 5 points fewer runs at today's
  numbers (64.2 and 59.4 against the tuned row's 68.8 and 64.2); with a face for every 4 Luck in place of every 3,
  63.6 and 63.8.
- A 20 as a plain crit: 65.6 and 71.2. A natural 20 is the enemies' crit too, so the quarter more is theirs as
  well; on Dec 11's numbers and 1,000 runs it cost the party about 4 points (`slice2/ladder.txt`). It is Angel's
  "20 is a better crit", and the damage was tuned around it.
- The Onrush taken after the first action: 67.6 against 68.8 for four heroes, inside the noise; the Warrior
  declares it as often as he took it (0.81 a fight, 0.80 on Dec 11). The party with allies has no Warrior, and its
  row is the tuned row to the digit: the key touches nothing else.

What each other part is worth at today's numbers (`parts.txt`; the tuned row 68.8 and 64.2): without sidesteps
43.4 and 26.8; without reactions 36.8 and 59.2; without class powers 51.2 and 60.8; without flips 51.0 and 57.0;
Guard as the lower die alone 43.8 and 52.0; the witch's chant from act 2 54.6 and 62.0; the Trork Chieftain
swinging wild 48.4 and 49.8. A row of 500 runs is good to about 2 points (one standard deviation), so a difference
between two rows under 4 says little. `tools/check_d20.py` holds the model's own arithmetic, Angel's calls, each
power, trick and reaction, the sidestep, the ladder by level, the Onrush declared first, and that `SET=core`,
`SET=slice1` and `SET=slice2` still play their traces.

## What is the model's own and not the draft's

Beside the lists in `core/README.md`, `slice1/README.md` and `slice2/README.md`:

- A crit face is counted from the member's own Luck at its level, allies included, and three faces is the most.
  A die of 17 to 19 is a crit only when the roll hits as well (the die with its small dice meets what it needed):
  a crit is a hit first. A natural 20 is a crit whatever it needed.
- The simulated player's sums take a crit's mean size (a natural 20's share of the crits at a quarter more).
- The simulated player declares the Onrush when the first action it would take is an attack it pays for, the
  Signature, or a blow likely to kill; once a fight, and at a mini-boss or a boss as often as it has a use. It
  judges the first action, where the first slice judged the second.

Not played: the bar's limit of five skills; a trick for the mini-boss and the boss; anything an enemy's Agility
would feed.
