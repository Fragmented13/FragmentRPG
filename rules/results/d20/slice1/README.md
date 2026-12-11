# The d20 draft in the simulator at the first slice: the core, Angel's three calls, class powers and tricks (2026-12-10)

The record of the first slice. The model has moved on (one folder up: sidesteps and reactions); `SET=slice1` puts
these numbers and rules back, and the model still plays these files roll for roll (`tools/check_d20.py` holds the
trace; `runs 60` and `fights 200` were compared with the committed model on Dec 11). Each file is what
`rules_d20.py` printed for one command, run from `rules/` with Python 3.13, with `SET=slice1` added today.
`rules/results/*.txt` two folders up are v0.3's tables; `../core/` holds step 2's.

What was in the model at this slice: the core of the design doc's tab "The d20 draft" (the die, ranks, the rolled order, camps
with a price, a breather, doors, the Dungeon's dice); Angel's three calls of Dec 10 on what step 2 found (a Stagger
that weakens the next roll, the lower of two dice with 5 off, in place of taking the action; Guard that halves the
damage beside the lower die; a Speed set by the class or the creature, which no level changes); and the first slice
(a class power for each hero, a trick for each creature).

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000 SET=slice1` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh SET=slice1` |
| `met.txt` | `python3 rules_d20.py met 1000 SET=slice1` |
| `fights.txt` | `python3 rules_d20.py fights 1000 SET=slice1` |
| `tiers_coop.txt`, `tiers_solo.txt` | `python3 rules_d20.py tiers 500 coop SET=slice1` (and `solo`) |
| `trace_001.txt` | `python3 rules_d20.py trace 1 SET=slice1` |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:SET=slice1" "no class powers:SET=slice1,POWERS=0" ...`: each row is one key after `SET=slice1` (POWERS=0, GRIT=0, ONRUSH=0, DRAW=0, DAYBREAK=0, POWER_USES=1, POWER_USES=3, TRICKS=0, WILD=0, PACK=0, ALLY_PACK=0, POUNCE=0, STAND=0, NUMB=0, AURA=1, CHIEF_WILD=1, STAGGER_SOFT=0, STAGGER_OFF=0, GUARD_CUT=1.0, SPEED_FIXED=0, FLIP_PER_LUCK=0), in the file's order |
| `calls.txt` | `python3 tools/grid_d20.py 500 coop,solo "step 2:SET=core" "soft Stagger, 5 off:SET=core,STAGGER_SOFT=1" "soft Stagger, nothing off:SET=core,STAGGER_SOFT=1,STAGGER_OFF=0" "Guard halves:SET=core,GUARD_CUT=0.5" "Speed by class:SET=core,SPEED_FIXED=1" "all three calls:SET=core,STAGGER_SOFT=1,GUARD_CUT=0.5,SPEED_FIXED=1"` |

`tools/tables_d20.py` made them on Dec 10, two jobs at a time (it makes the newest state's tables now): the two
parties of a command run side by side and are joined in order, which prints what the one command does. No tier table was made for the party without a healer this time: Angel's call is that it waits for the slices
that bring mending and reactions.

## How the numbers were found

1. `calls.txt`: each of the three calls alone, and all three, at step 2's numbers. A soft Stagger with 5 off clears
   as many runs as the Stagger that took a turn (64.6% for four heroes; the party of one hero has no move that
   Staggers); with nothing off, 57.8%. Guard that halves: 83.4% and 78.4%. Speed by class: 74.2% and 65.2%. All
   three: 82.0% and 79.0%.
2. With the slice on at those numbers (300 runs): 88.0% and 86.7% once two parts were left out, each measured in
   `parts.txt`: the Trork Chieftain's wild swings (with them, boss fights are 65% and 76% of the lost fights) and
   the witch's chant (an act-2 trick, which by the draft's rule waits for the heroes' act-2 tools; with it and
   without the Chieftain's swings: 78.3% and 79.7%).
3. The base damage was then found on the party of one hero and the step for each further hero on the party of
   four, on 1,000 runs a point, with a boss at 1.15 times a normal enemy's damage as at step 2: normal and
   mini-boss x 1.50, boss x 1.73, and 19% more damage for each hero after the first (step 2: x 1.39, x 1.60 and
   18.5%; v0.3: x 1.48, x 1.52 and 12%). A pass of `tools/tune_d20.py` on 400 runs a step, made while the chant
   was still on, had shown that its last digits are noise (two boss ratios gave 61% to 74% on their own answers),
   so this step was by hand: 1.46, 1.49, 1.52 and 1.55 for the base, then 0.16 to 0.22 for the step.
4. 1,000 runs with those: 65.9% and 66.8%.

A row of 500 runs is good to about 2 points (one standard deviation), so a difference between two rows under 4
says little. `tools/check_d20.py` holds the model's own arithmetic, the three calls, each power and each trick, and
that `SET=core` still plays step 2's trace (1,721 checks).

## What is the model's own and not the draft's

Beside the list in `core/README.md`, first numbers set here so that there was something to play:

- Speed by class or creature: what 2 + Agility gives each at level 1 (Tank, Bear, Zombie and Aberrant Brute 4;
  Mage, Healer, Trork Warrior, Trork Doctor Witch and Trork Chieftain 5; Warrior, Owl and Skeleton Archer 6;
  Ghoul 8 and the enemies' Wolf 8; the party's Wolf 9).
- A Stagger waits for the unit's next roll (a mend or a howl does not use it up), then the unit is steady as in
  v0.3.
- Class powers: two uses until the next camp; Grit a fifth of the Tank's health, quick; Draw Deep a quarter of
  the Mage's mana, quick (both shares are the paper games': 20 of 96 and 16 of 64 at level 3); Onrush a second
  action; Daybreak the Healer's action, one roll against each undead's Ward, a hit or a crit holding it for 2 turns
  until it is hurt, a graze doing nothing. A turn has one quick action: a potion or a quick power.
- Tricks: a Wolf's Pounce (Power x 1.0 at the back rank, weight 1 beside a Bite's 3); a Zombie's fall read off
  the killing blow's own die (it stays down on fire, light, a crit, or a die of 11 or more; on paper the Zombie
  rolled for itself); blunt means the Tank's Shield Bash and Slam until a class holds a weapon; a numbed member's
  next turn is a Strike or a Guard (on paper: paralysed); the party's Wolf has the pack as its passive.
- The simulated player's rules for each power (Grit under 55% of health, Draw Deep under a quarter of mana, an
  Onrush once a fight on a paid skill or a likely kill and every use at a mini-boss or a boss, Daybreak once a
  fight when it is worth more than her other moves), for cowering creatures (left alone while anyone else is in
  reach) and for a chanting witch (her blows count half again).

Not played: the bar's limit of five skills (a hero uses every skill of its level, and its power besides); a
trick for the mini-boss and the boss; anything Agility would feed, now that Speed is set by the class.
