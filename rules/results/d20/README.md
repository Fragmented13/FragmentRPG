# The d20 rules in the simulator: the core, Angel's calls, class powers, tricks, sidesteps and reactions (2026-12-11)

Each file is what `rules_d20.py` printed for one command, run from `rules/` with Python 3.13. Angel took what the
model plays as the game's rules on Dec 11, and the Java rules (`dev.fragment.rpg.d20`) are held to these files:
its `TablesTest` plays `runs.txt`, `runs_nh.txt`, `met.txt`, `fights.txt` and the two tier tables and must print
the same characters, and its `TraceTest` the 50 fight logs below. So a file here changes only together with the
model, and the Java tests then say whether the port still follows. `parts.txt` and the folders `core/` and
`slice1/` are the model's alone: their switches have no twin in Java.
`rules/results/*.txt` one folder up are v0.3's tables, which the old Java rules (`dev.fragment.rpg.rules`) are
still held to until the fight in the game has moved. Two earlier states keep their tables and
their own README, and the model still plays both roll for roll: `core/` (step 2, the core alone: `SET=core`) and
`slice1/` (Angel's three calls, class powers and creature tricks: `SET=slice1`).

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

New in the model since `slice1/` (Dec 11): the sidestep that Agility gives every party member, and a first
reaction for each class (the Tank's Step In, the Warrior's Payback, the Mage's Afterglow, the Healer's Vigil).

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh` |
| `met.txt` | `python3 rules_d20.py met 1000` |
| `fights.txt` | `python3 rules_d20.py fights 1000` |
| `tiers_coop.txt`, `tiers_solo.txt` | `python3 rules_d20.py tiers 500 coop` (and `solo`) |
| `trace_001.txt` | `python3 rules_d20.py trace 1` |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:" "no sidesteps:AGI_PER_SIDE=0" ...` (each row's keys are in `tools/tables_d20.py`, `PARTS`) |

`python3 tools/tables_d20.py` makes all of them again, two jobs at a time (about 14 minutes on two cores): the two
parties of a command run side by side and are joined in order, which prints what the one command does.

## How the numbers were found

1. The first drafts, at the first slice's numbers (300 runs; four heroes, one hero with three allies): the first
   slice 65.3% and 65.7%; a sidestep for every 3 Agility for heroes alone 87.7% and 77.3%; the four reactions as
   first drafted 89.7% and 66.3%; both 98.7% and 76.7%. Far too much for one slice, and with allies sidestepping
   too both parties stood at 98% or more.
2. So four drafts changed (each is still in the model behind its key, and `parts.txt` has a row for it):
   - the sidestep is one for every 5 Agility (`AGI_PER_SIDE`), and allies have it too (`ALLY_SIDES`), whose
     Agility would feed nothing otherwise;
   - Afterglow lands the spell again at half of what it did (`ECHO`), where the first draft gave its mana back
     and was worth nothing that showed;
   - Vigil is a small mend (`VIGIL`), where the first draft stood a fallen ally back up (`RAISE`): once every
     fight that was worth 28.5 points to four heroes at one setting on the way, once a camp 22.8, more than the
     other three reactions together, and a party without a healer has nothing like it;
   - Step In stays with the Tank's own rank (`STEP_IN=1`); for either rank (`STEP_IN=2`, the Warden style's
     width) it was worth twice as much.
3. On the way (base x 1.65, a sidestep for every 5 Agility, 30% more a hero; 400 runs, four heroes at 61.8%):
   without sidesteps 37.8%, without Step In for either rank 43.8%, with it for his own rank 53.0%, without
   Payback 53.8%, without Afterglow 52.2%.
4. The base damage was found on the party of one hero and the step for each further hero on the party of four,
   on 1,000 runs a point, with a boss at 1.15 times a normal enemy's damage as before. Base: 1.74 gave 70.6%,
   1.75 68.8%, 1.76 67.5%, 1.77 62.6%, 1.80 60.0%, 1.83 57.8%. The step at base 1.76: 0.195 gave 70.0%, 0.20
   66.9%. So: normal and mini-boss x 1.76, boss x 2.02, and 20% more damage for each hero after the first
   (the first slice: x 1.50, x 1.73 and 19%; step 2: x 1.39, x 1.60 and 18.5%; v0.3: x 1.48, x 1.52 and 12%).
5. 1,000 runs with those: 66.9% and 67.5%.

A row of 500 runs is good to about 2 points (one standard deviation), so a difference between two rows under 4
says little. `tools/check_d20.py` holds the model's own arithmetic, Angel's calls, each power, trick and reaction,
the sidestep, and that `SET=core` and `SET=slice1` still play their traces (3,642 checks).

## What is the model's own and not the draft's

Beside the lists in `core/README.md` and `slice1/README.md`, first numbers set here so that there was something
to play:

- The sidestep: one a rest for every 5 points of Agility, for heroes and allies; it fires by itself on the first
  blow (a hit or a crit) that would take a third of one's health or more, past any shield, and that blow grazes;
  a camp gives sidesteps back, a breather and going on do not. Enemies have none.
- Step In: the round's first attack on an ally in the Tank's rank keeps the lower of two dice. Payback: an attack
  on the Warrior whose die shows 5 or less is answered, when the attack is done, with a Strike at the attacker if
  he can reach it, once a round. Afterglow: a spell the Mage pays for whose die (as it lies after any flip) shows
  15 or more lands again on whom it struck at half of what it did. Vigil: a blow that leaves an ally under a
  third of its health is answered with a mend of 0.6 of the Healer's Magic for 5 mana, once a round.
- The simulated player reads a blow that will be sidestepped as a graze, counts an echo's share in what a spell
  is worth, and does not flip for an echo.

Not played: the bar's limit of five skills; a trick for the mini-boss and the boss; anything an enemy's Agility
would feed.

## Angel's ladder of Dec 11: a proposal, measured and off

"rolling a 1-4 misses 5-8 halfs 9-16 hits 17-19 crits and 20 is a better crit". The model has it behind keys whose
defaults play the rules as taken (`check_d20.py` holds that; the Java rules have no twin, and `export_d20.py` fails
if one of them moves): `CRIT_FROM` and `CRIT_FROM_FOE` (the lowest die of the party's and of an enemy's that is a
crit when it hits; a 20 is a crit whatever it needed), `CRIT_TOP` (what a natural 20 does, as a multiple of a
crit), `LUCK_PER_FACE` and `CRIT_FACES` (the earned way: a party member's crit starts one face lower for every so
many points of Luck, by so many faces at the most). The simulated player's sums take a crit's mean size.

`ladder.txt` holds the rows, each 1,000 runs of both parties:
`python3 tools/grid_d20.py 1000 coop,solo base: "A:CRIT_FROM=17,CRIT_FROM_FOE=17,CRIT_TOP=1.25" ...` (every row's
keys are in its name's line of the file: all17 is both sides from 17, party17 and foes17 one side, luck3 and luck4
`LUCK_PER_FACE`, top125 `CRIT_TOP=1.25`, dmg90 and dmg85 the enemies' three damage numbers times 0.9 and 0.85, dmg103
1.80, 1.80 and 2.07).

| | four heroes | a hero with three allies |
| --- | --- | --- |
| as taken | 66.9 | 67.5 |
| everyone from 17, a 20 a quarter more | 50.2 | 52.8 |
| everyone from 17 | 51.5 | 51.3 |
| the party alone from 17 | 81.3 | 87.4 |
| the enemies alone from 17 | 31.2 | 29.2 |
| everyone from 17, a 20 a quarter more, enemy damage x 0.90 | 74.0 | 76.0 |
| ... x 0.85 | 82.6 | 88.3 |
| by Luck, a face for every 3 | 71.3 | 73.5 |
| by Luck, a face for every 4 | 72.0 | 71.8 |
| by Luck, a face for every 3, a 20 a quarter more | 67.6 | 69.7 |
| ... and enemy damage 1.80, 1.80, 2.07 | 65.8 | 68.8 |
| a 20 a quarter more, nothing else | 65.4 | 66.9 |

By Luck at a face for every 3: the Warrior crits from 19 at level 1, 18 at level 8, 17 at level 15; the Tank from
19 at level 3 and 18 at 15; the Mage from 19 at level 4 and 18 at 14; the Healer from 19 at level 13; the Bear and
the Wolf from 19 at levels 4 and 3 and from 18 at 13; the Owl from 19 at level 11.

