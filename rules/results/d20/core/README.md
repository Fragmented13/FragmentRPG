# The d20 draft's core, as the simulator played it at step 2 (2026-12-10)

The record of step 2 of the draft's order of work: the core alone (the die, ranks, the rolled order, camps with a
price, a breather, doors, the Dungeon's dice), before Angel's three calls on what it found and before the first
slice. The model has moved on (one folder up); `SET=core` puts these numbers and rules back, and the model still
plays these files roll for roll (`tools/check_d20.py` holds the trace; `fights` and `runs` were compared by hand on
the day). Each file is what `rules_d20.py` printed for one command, run from `rules/` with Python 3.13, with
`SET=core` added today. `rules/results/*.txt` two folders up are v0.3's tables, for comparison.

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000 SET=core` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh SET=core` |
| `met.txt` | `python3 rules_d20.py met 1000 SET=core` |
| `fights.txt` | `python3 rules_d20.py fights 1000 SET=core` |
| `tiers_coop.txt`, `tiers_solo.txt`, `tiers_nh.txt` | `python3 rules_d20.py tiers 500 coop SET=core` (and `solo`, `coop-nh`) |
| `trace_001.txt` | `python3 rules_d20.py trace 1 SET=core` |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:SET=core" "no flips:SET=core,FLIP_PER_LUCK=0" ...` (each row's keys are below, after `SET=core`) |
| `parts_nh.txt` | the same tool for `coop-nh,solo-nh` |
| `stagger.txt` | `python3 tools/stagger_d20.py 500` as the tool stood on Dec 10: its soft rows weakened the Staggered unit's next action, where the model now weakens its next roll, so those two rows are a record and are not made again |

The rows of `parts.txt`, each one change to the tuned model: no flips `FLIP_PER_LUCK=0`; the rider as first drafted
`RIDER=0`; Guard also halves `GUARD_CUT=0.5`; a roll for each target `ONE_ROLL=0`; no cover `COVER=0`; range aims at
anyone `AIM_BACK=0`; no Volley `VOLLEY_FROM=99`; no doors `DOORS=0`; no dice for the Dungeon `DICE_PER_CAMP=0`; no
breather `BREATHER=0`; level-up at a camp `LEVEL_AT=1`; going on raises the fallen `ON_RAISES=1`; an elite leaves no
food `FOOD_ELITE=0`; food from every fight too `FOOD_DROP=0.3`; a free camp every stage
`FOOD_START=99,FOOD_MAX=99,P_CAMP=2,DICE_PER_CAMP=0,BREATHER=0`. `parts_nh.txt` adds five potions a camp
`POTION_BUY=5`.

## How the numbers were found

1. The first numbers were v0.3's own multipliers on the new rules: four heroes cleared 97% of runs and one hero with
   three allies 70% (200 runs).
2. Enemy health got a step of 20% an act (`ACT_HP`), which keeps a normal fight at 4 to 5 rounds and a boss at 10 to
   12 in every act; without it act 3's fights fell to 3.4 and 6.6 rounds. Enemy damage lost its step by act
   (`ACT_DMG` 0, v0.3: 0.06).
3. `tools/tune_d20.py` then found the base damage on the party of one hero and the step for each further hero on the
   party of four, by bisection to 66% of runs cleared with two fails, for a player who slips on one turn in ten.
   With a boss at 1.15 times a normal enemy's damage: normal and mini-boss x 1.39, boss x 1.60, and 18.5% more damage
   for each hero after the first (v0.3: x 1.48, x 1.48, x 1.52 and 12%).
4. 1,000 runs with those: 65.9% and 66.1%.

`tools/check_d20.py` holds the model's own arithmetic: the odds its simulated player reads against the design doc's
table and against 200,000 rolls of its own dice, the ranks, and what a roll lands (775 checks).

## What is the model's own and not the draft's

First numbers set here so that there was something to play: Armour and Ward for the units the paper games did not
have (the Bear, the Wolf's Ward, the Owl, the Zombie's Ward, the Aberrant Brute, the Trork Chieftain); the Volley
(Power x 0.7 on the back rank, from act 2); what the five elite affixes do in turns; the door table and what a
treasure, a trap and a shrine give; food (two at the start, one from each mini-boss, boss and elite); a breather
(30% of health, the fallen up at 25%, once between two camps); the chance that the Dungeon spends a die in a room
(34%); a feast after an act's boss (a camp that costs no food); and the simulated player's rules for doors and rests.
