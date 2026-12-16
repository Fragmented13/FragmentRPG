# numbers.md: every table the core lane measured (Dec 16, 2026)

All runs: two fails allowed, Rng(77), the model's simulated player (slips 1 turn in 10) unless a row says otherwise. Work copy: `core/repo` (a copy of /home/claude/fragmentrpg without .git and target). Java = `mvn -o -q test-compile exec:java -Dexec.args=...` from `core/repo`. The study script's 1,000-run clear rates (66.9 coop, 66.6 solo) equal the Java simulator's to the tenth, so the wrappers changed no draw.

## A. Whole runs and fails allowed

Command: Java `runs 1000` (out/java_runs.txt)

```
coop    fails allowed 1: act 1  61.0%  act 2  38.3%  full run  34.4%   a full run takes 106.1 min, any run  61.2   losses: normal 65% mini  9% boss 26%
coop    fails allowed 2: act 1  87.1%  act 2  71.6%  full run  66.9%   a full run takes 111.2 min, any run  94.3   losses: normal 68% mini  7% boss 25%
coop    fails allowed 3: act 1  96.6%  act 2  86.6%  full run  85.0%   a full run takes 114.7 min, any run 109.0   losses: normal 70% mini  4% boss 26%
solo    fails allowed 1: act 1  63.8%  act 2  43.4%  full run  34.8%   a full run takes 105.5 min, any run  67.8   losses: normal 43% mini  6% boss 51%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
solo    fails allowed 3: act 1  96.7%  act 2  89.4%  full run  85.4%   a full run takes 115.5 min, any run 111.9   losses: normal 50% mini  4% boss 46%
```

## B. Difficulty tiers by how often the player slips

Command: Java `tiers 1000 coop solo` (out/java_tiers.txt)

```
tier  enemy damage   coop                       solo                       (never slips / 1 turn in 10 / 1 turn in 5)
   0  x 1.00          84.2% /  66.9% /  44.8%    84.5% /  66.6% /  41.1%
   1  x 1.03          77.1% /  57.2% /  38.7%    78.8% /  58.5% /  34.7%
   2  x 1.06          74.5% /  55.0% /  32.6%    72.1% /  53.7% /  28.2%
   3  x 1.09          69.8% /  48.2% /  25.0%    63.8% /  42.3% /  23.5%
   4  x 1.12          61.0% /  38.8% /  18.8%    58.5% /  38.6% /  15.0%
```

## C. Time as the stage plays it

Command: Java `pace 200 coop solo` (out/java_pace.txt)

```
coop: 200 runs with two fails allowed, as the stage player times them (no choosing counted)
  a fight plays in 57 s (normal), 79 s (mini-boss), 113 s (boss)
  a party action plays in 2.27 s and an enemy's in 2.49 s; rounds, turn openings, Burn ticks, potions and powers add 0.33 s an action
  a full run: 31.0 min of fights on screen, where the model counts 112.3 min with choosing, camps and doors (136 full runs)
solo: 200 runs with two fails allowed, as the stage player times them (no choosing counted)
  a fight plays in 51 s (normal), 73 s (mini-boss), 116 s (boss)
  a party action plays in 2.01 s and an enemy's in 2.49 s; rounds, turn openings, Burn ticks, potions and powers add 0.30 s an action
  a full run: 28.4 min of fights on screen, where the model counts 110.9 min with choosing, camps and doors (132 full runs)
```

## D. Every party (Q5)

Command: Java `tune 1000 coop solo <26 parties>` after adding the parties to the copy's test file `src/test/java/dev/fragment/rpg/rules/sim/Parties.java` (original kept as core/Parties.java.orig). x1 = one hero with Bear, Wolf, Owl; x2 = two heroes with Bear and Owl; x3 = three heroes with Bear; x4-2A-noB = the four heroes with B replaced by a second A. Enemies scale by the number of heroes (COOP_HP, COOP_DMG), not by allies. (out/java_parties.txt)

```
coop    fails allowed 2: act 1  87.1%  act 2  71.6%  full run  66.9%   a full run takes 111.2 min, any run  94.3   losses: normal 68% mini  7% boss 25%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
x1-Tank fails allowed 2: act 1  50.1%  act 2  25.4%  full run  18.2%   a full run takes 179.0 min, any run 106.8   losses: normal 23% mini 10% boss 67%
x1-Warrior fails allowed 2: act 1  77.2%  act 2  63.6%  full run  56.2%   a full run takes 119.6 min, any run  99.2   losses: normal 19% mini  2% boss 78%
x1-Mage fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
x1-Healer fails allowed 2: act 1  77.7%  act 2  52.0%  full run  40.4%   a full run takes 179.6 min, any run 135.6   losses: normal 48% mini  6% boss 46%
x2-Tank-Warrior fails allowed 2: act 1  52.4%  act 2  35.5%  full run  30.1%   a full run takes 144.6 min, any run  97.1   losses: normal 19% mini 10% boss 71%
x2-Tank-Mage fails allowed 2: act 1  81.8%  act 2  59.3%  full run  53.1%   a full run takes 130.3 min, any run 103.3   losses: normal 64% mini  8% boss 29%
x2-Tank-Healer fails allowed 2: act 1  29.8%  act 2   7.4%  full run   3.7%   a full run takes 252.3 min, any run 105.4   losses: normal 53% mini 11% boss 36%
x2-Warrior-Mage fails allowed 2: act 1  84.6%  act 2  70.1%  full run  66.6%   a full run takes 103.9 min, any run  89.2   losses: normal 44% mini  8% boss 48%
x2-Warrior-Healer fails allowed 2: act 1  66.7%  act 2  47.7%  full run  41.6%   a full run takes 148.9 min, any run 109.0   losses: normal 41% mini  7% boss 52%
x2-Mage-Healer fails allowed 2: act 1  83.8%  act 2  60.7%  full run  52.6%   a full run takes 128.5 min, any run 101.8   losses: normal 73% mini  3% boss 24%
x3-noTank fails allowed 2: act 1  89.7%  act 2  75.8%  full run  71.5%   a full run takes 107.7 min, any run  94.7   losses: normal 59% mini  7% boss 34%
x3-noWarrior fails allowed 2: act 1  94.0%  act 2  78.6%  full run  75.2%   a full run takes 132.4 min, any run 117.7   losses: normal 80% mini  4% boss 15%
x3-noMage fails allowed 2: act 1  66.1%  act 2  45.0%  full run  40.3%   a full run takes 155.7 min, any run 112.3   losses: normal 32% mini 12% boss 56%
x3-noHealer fails allowed 2: act 1  81.0%  act 2  64.7%  full run  59.8%   a full run takes 108.7 min, any run  91.1   losses: normal 31% mini 11% boss 59%
x4-2Tank-noWarrior fails allowed 2: act 1  85.1%  act 2  60.9%  full run  53.7%   a full run takes 148.2 min, any run 115.1   losses: normal 79% mini  5% boss 16%
x4-2Tank-noMage fails allowed 2: act 1  53.6%  act 2  28.2%  full run  21.5%   a full run takes 175.2 min, any run 105.6   losses: normal 39% mini 14% boss 47%
x4-2Tank-noHealer fails allowed 2: act 1  66.8%  act 2  45.7%  full run  38.6%   a full run takes 119.6 min, any run  85.6   losses: normal 36% mini 13% boss 51%
x4-2Warrior-noTank fails allowed 2: act 1  74.2%  act 2  50.3%  full run  42.7%   a full run takes  97.0 min, any run  71.6   losses: normal 58% mini  6% boss 36%
x4-2Warrior-noMage fails allowed 2: act 1  77.4%  act 2  63.0%  full run  57.8%   a full run takes 117.9 min, any run  96.0   losses: normal 38% mini 10% boss 53%
x4-2Warrior-noHealer fails allowed 2: act 1  80.6%  act 2  69.3%  full run  66.1%   a full run takes  97.5 min, any run  83.0   losses: normal 28% mini 11% boss 61%
x4-2Mage-noTank fails allowed 2: act 1  37.0%  act 2   8.4%  full run   4.8%   a full run takes  99.4 min, any run  39.8   losses: normal 70% mini  9% boss 21%
x4-2Mage-noWarrior fails allowed 2: act 1  65.4%  act 2  33.8%  full run  29.8%   a full run takes 106.8 min, any run  65.8   losses: normal 73% mini  6% boss 21%
x4-2Mage-noHealer fails allowed 2: act 1  79.1%  act 2  56.4%  full run  52.1%   a full run takes  93.3 min, any run  73.8   losses: normal 46% mini 12% boss 42%
x4-2Healer-noTank fails allowed 2: act 1  41.0%  act 2  11.0%  full run   5.8%   a full run takes 119.6 min, any run  50.1   losses: normal 73% mini  7% boss 21%
x4-2Healer-noWarrior fails allowed 2: act 1  70.7%  act 2  42.2%  full run  36.9%   a full run takes 139.7 min, any run  90.6   losses: normal 78% mini  6% boss 16%
x4-2Healer-noMage fails allowed 2: act 1  73.9%  act 2  48.6%  full run  42.2%   a full run takes 168.9 min, any run 120.5   losses: normal 61% mini 11% boss 27%
```

## E. Fights as runs meet them, turns, the die, streaks, losses (Q1-Q4)

Command: `python3 -I study.py coop 1000 out/study_coop.json`, the same for solo, then `python3 -I tables.py out/study_coop.json out/study_solo.json`. "starved": every paid skill on the bar costs more than the mana it has. "streak_fail": attacks in a row whose best reading was a miss or a graze; "streak_miss": a miss. "loss_killer": who dealt the blow that felled the last party member. "end stopped_at_N": the run ended losing stage N.

## coop (out/study_coop.json)

Runs 1000, cleared 66.9%. Fights a run (any run) 24.3; a cleared run: 28.5 fights (with retries), 111.2 min, of which fights 83.5 min (75.1%), the rest (doors, camps, breathers, level-ups) 27.7 min; camps 11.6, breathers 3.1, retries 0.49

| act | stage | fights | won | rounds | min | party actions | enemy actions | flips | sidesteps | Step In | Payback | Afterglow | Vigil | Grit | Onrush | Draw Deep | Daybreak | downs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | normal | 7904 | 97.0% | 4.0 | 2.5 | 13.6 | 6.5 | 0.83 | 0.09 | 0.82 | 0.39 | 0.87 | 1.02 | 0.47 | 0.57 | 0.24 | 0.54 | 0.58 |
| 1 | mini | 1026 | 94.1% | 6.1 | 4.0 | 22.6 | 9.9 | 1.92 | 0.58 | 1.86 | 1.03 | 1.40 | 1.61 | 1.23 | 1.73 | 0.42 | 0.52 | 0.85 |
| 1 | boss | 1070 | 81.4% | 8.9 | 5.7 | 32.1 | 16.6 | 2.46 | 1.50 | 3.56 | 2.07 | 2.21 | 2.43 | 1.39 | 1.79 | 0.95 | 0.48 | 1.79 |
| 2 | normal | 6310 | 94.4% | 4.1 | 2.8 | 13.8 | 9.4 | 1.28 | 0.90 | 0.99 | 0.43 | 0.93 | 0.99 | 0.54 | 0.58 | 0.44 | 0.45 | 0.69 |
| 2 | mini | 780 | 99.2% | 5.0 | 3.5 | 19.6 | 7.9 | 3.31 | 0.95 | 1.91 | 0.82 | 1.85 | 0.61 | 0.69 | 1.82 | 0.74 | 0.24 | 0.25 |
| 2 | boss | 752 | 95.2% | 7.4 | 5.1 | 28.5 | 13.7 | 3.89 | 1.96 | 4.00 | 1.65 | 1.99 | 1.42 | 0.99 | 1.83 | 0.81 | 0.20 | 0.74 |
| 3 | normal | 5045 | 98.4% | 3.4 | 2.3 | 11.8 | 7.8 | 1.61 | 1.00 | 1.64 | 0.38 | 0.85 | 0.59 | 0.40 | 0.50 | 0.40 | 0.32 | 0.34 |
| 3 | mini | 696 | 99.9% | 4.8 | 3.3 | 19.2 | 7.5 | 3.23 | 1.44 | 2.44 | 0.86 | 1.70 | 0.31 | 0.36 | 1.82 | 0.79 | 0.17 | 0.08 |
| 3 | boss | 681 | 98.2% | 6.2 | 4.2 | 24.0 | 11.0 | 4.31 | 2.18 | 3.49 | 1.30 | 2.16 | 0.91 | 0.68 | 1.78 | 0.88 | 0.12 | 0.40 |

Rounds by kind (median / 90th pct): normal 4 / 6; mini 5 / 7; boss 7 / 11

### What a turn is made of (share of that member's actions)

- **Healer, act 1** (40424): Mend 26%, Smite 26%, Strike 18%, Signature 14%, Daybreak 13%, Guard 3%, Circle 0% | starved 1.1%, Strike 17.6%, Signature ready 22.1%, potions 0.030 a turn, numbed 0.0%
- **Healer, act 2** (29929): Smite 47%, Signature 14%, Strike 12%, Daybreak 11%, Ward 9%, Mend 3%, Guard 2%, Sanctuary 2%, Circle 1% | starved 0.0%, Strike 11.7%, Signature ready 28.3%, potions 0.054 a turn, numbed 0.0%
- **Healer, act 3** (20818): Smite 52%, Signature 14%, Strike 12%, Daybreak 9%, Ward 6%, Sanctuary 4%, Guard 2%, Mend 0% | starved 0.0%, Strike 11.9%, Signature ready 31.2%, potions 0.051 a turn, numbed 0.0%
- **Healer, act all** (91171): Smite 39%, Strike 14%, Signature 14%, Mend 13%, Daybreak 11%, Ward 4%, Guard 3%, Sanctuary 2%, Circle 0%
- **Mage, act 1** (38799): Fireball 48%, Frost Bolt 19%, Signature 15%, Strike 10%, Guard 6%, Explosion 3% | starved 0.1%, Strike 9.9%, Signature ready 19.7%, potions 0.046 a turn, numbed 0.0%
- **Mage, act 2** (28361): Frost Bolt 35%, Lava Wave 23%, Signature 16%, Explosion 12%, Strike 10%, Guard 2%, Earth Armor 2% | starved 0.7%, Strike 10.1%, Signature ready 22.4%, potions 0.055 a turn, numbed 0.0%
- **Mage, act 3** (19870): Black Hole 36%, Lava Wave 19%, Frost Bolt 18%, Signature 15%, Strike 11%, Earth Armor 1%, Guard 0% | starved 0.1%, Strike 10.6%, Signature ready 25.7%, potions 0.065 a turn, numbed 0.0%
- **Mage, act all** (87030): Frost Bolt 24%, Fireball 21%, Signature 15%, Lava Wave 12%, Strike 10%, Black Hole 8%, Explosion 5%, Guard 4%, Earth Armor 1%
- **Tank, act 1** (36435): Shield Bash 43%, Guard 17%, Strike 14%, Signature 14%, Taunt 7%, Bulwark 5% | starved 0.0%, Strike 14.1%, Signature ready 28.1%, potions 0.056 a turn, numbed 1.3%
- **Tank, act 2** (28048): Bulwark 19%, Shield Bash 18%, Signature 15%, Strike 14%, Guard 9%, Slam 9%, Taunt 8%, Hold the Line 7% | starved 0.0%, Strike 14.5%, Signature ready 34.6%, potions 0.067 a turn, numbed 1.6%
- **Tank, act 3** (21366): Shield Bash 20%, Slam 16%, Strike 15%, Signature 15%, Hold the Line 15%, Bulwark 14%, Guard 4% | starved 0.0%, Strike 15.3%, Signature ready 32.6%, potions 0.030 a turn, numbed 1.1%
- **Tank, act all** (85849): Shield Bash 29%, Signature 15%, Strike 15%, Bulwark 12%, Guard 11%, Slam 7%, Hold the Line 6%, Taunt 5%
- **Warrior, act 1** (48976): Heavy Blow 49%, Strike 23%, Signature 15%, Guard 5%, Shatter 4%, Cleave 4% | starved 15.1%, Strike 23.0%, Signature ready 19.3%, potions 0.035 a turn, numbed 0.2%
- **Warrior, act 2** (37586): Heavy Blow 31%, Strike 20%, Signature 16%, Cleave 14%, Shatter 13%, Guard 4%, Sunder 2%, Rally 0% | starved 12.6%, Strike 19.7%, Signature ready 21.3%, potions 0.049 a turn, numbed 0.1%
- **Warrior, act 3** (27147): Heavy Blow 41%, Cleave 16%, Signature 16%, Strike 13%, Sunder 7%, Shatter 5%, Guard 2% | starved 2.8%, Strike 12.5%, Signature ready 20.8%, potions 0.043 a turn, numbed 0.1%
- **Warrior, act all** (113709): Heavy Blow 41%, Strike 19%, Signature 16%, Cleave 10%, Shatter 7%, Guard 4%, Sunder 2%, Rally 0%

### The die by roller and act (each target read)

| roller | act | n | miss | graze | hit | crit | flips per attack |
|---|---|---|---|---|---|---|---|
| Healer | 1 | 17450 | 0.0% | 34.3% | 60.0% | 5.7% | 0.000 |
| Healer | 2 | 17454 | 0.0% | 23.8% | 68.0% | 8.2% | 0.058 |
| Healer | 3 | 13336 | 0.0% | 18.4% | 66.0% | 15.6% | 0.081 |
| Mage | 1 | 43819 | 0.0% | 23.2% | 66.0% | 10.8% | 0.087 |
| Mage | 2 | 55305 | 0.0% | 18.4% | 64.7% | 16.9% | 0.151 |
| Mage | 3 | 44508 | 0.0% | 13.4% | 66.4% | 20.2% | 0.222 |
| Tank | 1 | 20749 | 7.5% | 11.9% | 68.7% | 11.9% | 0.117 |
| Tank | 2 | 15675 | 4.4% | 7.6% | 70.1% | 17.9% | 0.175 |
| Tank | 3 | 17248 | 2.7% | 6.4% | 70.3% | 20.5% | 0.174 |
| Warrior | 1 | 56165 | 8.4% | 12.2% | 63.9% | 15.6% | 0.106 |
| Warrior | 2 | 52072 | 4.0% | 8.2% | 62.1% | 25.6% | 0.149 |
| Warrior | 3 | 39253 | 2.3% | 5.7% | 57.8% | 34.2% | 0.185 |
| foe:Aberrant Brute | 1 | 6759 | 39.3% | 21.8% | 36.2% | 2.7% |  |
| foe:Aberrant Brute | 2 | 4016 | 45.8% | 20.4% | 31.0% | 2.8% |  |
| foe:Aberrant Brute | 3 | 3476 | 44.7% | 21.6% | 30.7% | 2.9% |  |
| foe:Ghoul | 1 | 10608 | 36.2% | 22.7% | 37.9% | 3.2% |  |
| foe:Ghoul | 2 | 9210 | 39.8% | 21.2% | 35.9% | 3.1% |  |
| foe:Ghoul | 3 | 6080 | 40.5% | 21.8% | 34.5% | 3.2% |  |
| foe:Skeleton Archer | 1 | 15321 | 31.4% | 23.8% | 42.2% | 2.6% |  |
| foe:Skeleton Archer | 2 | 16409 | 32.1% | 22.0% | 42.9% | 3.0% |  |
| foe:Skeleton Archer | 3 | 11228 | 31.3% | 24.1% | 42.4% | 2.2% |  |
| foe:Trork Chieftain | 1 | 14815 | 42.2% | 21.4% | 34.3% | 2.1% |  |
| foe:Trork Chieftain | 2 | 8282 | 40.8% | 22.6% | 33.7% | 2.8% |  |
| foe:Trork Chieftain | 3 | 6006 | 42.5% | 22.3% | 32.7% | 2.5% |  |
| foe:Trork Doctor Witch | 1 | 7676 | 0.0% | 58.5% | 38.4% | 3.0% |  |
| foe:Trork Doctor Witch | 2 | 11833 | 0.0% | 56.9% | 40.3% | 2.8% |  |
| foe:Trork Doctor Witch | 3 | 7873 | 0.0% | 61.2% | 36.3% | 2.6% |  |
| foe:Trork Warrior | 1 | 7125 | 18.9% | 18.6% | 54.7% | 7.7% |  |
| foe:Trork Warrior | 2 | 8268 | 22.0% | 19.4% | 51.4% | 7.3% |  |
| foe:Trork Warrior | 3 | 5846 | 23.1% | 18.5% | 49.8% | 8.5% |  |
| foe:Wolf | 1 | 7858 | 18.9% | 17.3% | 56.8% | 7.0% |  |
| foe:Wolf | 2 | 6053 | 18.7% | 17.2% | 56.4% | 7.7% |  |
| foe:Wolf | 3 | 4083 | 21.2% | 18.4% | 53.0% | 7.4% |  |
| foe:Zombie | 1 | 9202 | 36.5% | 22.1% | 38.4% | 3.0% |  |
| foe:Zombie | 2 | 10235 | 42.2% | 21.1% | 33.7% | 3.1% |  |
| foe:Zombie | 3 | 6951 | 46.7% | 20.0% | 30.5% | 2.8% |  |

### Two dice (moves rolled, by side and act)

- mode|foes|1: advantage 9.7%, disadvantage 39.4%, one die 50.8%; a small die in play 5.5%
- mode|foes|2: advantage 11.9%, disadvantage 34.3%, one die 53.9%; a small die in play 3.5%
- mode|foes|3: advantage 11.8%, disadvantage 37.7%, one die 50.5%; a small die in play 2.8%
- mode|party|1: advantage 12.4%, disadvantage 0.8%, one die 86.8%; a small die in play 0.9%
- mode|party|2: advantage 24.8%, disadvantage 0.4%, one die 74.9%; a small die in play 1.2%
- mode|party|3: advantage 27.0%, disadvantage 0.1%, one die 73.0%; a small die in play 27.4%

### Longest streak in a run (per hero; an attack counts by its best reading)

- streak_fail|Healer: median 3, 90th pct 4, max 10
- streak_fail|Mage: median 3, 90th pct 4, max 9
- streak_fail|Tank: median 2, 90th pct 3, max 7
- streak_fail|Warrior: median 3, 90th pct 4, max 9
- streak_miss|Healer: median 0, 90th pct 0, max 0
- streak_miss|Mage: median 0, 90th pct 0, max 0
- streak_miss|Tank: median 1, 90th pct 2, max 4
- streak_miss|Warrior: median 1, 90th pct 2, max 7

### Where runs are lost

- loss_kind (989): 2|normal 353 (35.7%), 1|normal 239 (24.2%), 1|boss 199 (20.1%), 3|normal 82 (8.3%), 1|mini 61 (6.2%), 2|boss 36 (3.6%), 3|boss 12 (1.2%), 2|mini 6 (0.6%), 3|mini 1 (0.1%)
- loss_killer (989): Skeleton Archer 232 (23.5%), Trork Chieftain 204 (20.6%), Trork Warrior 160 (16.2%), Trork Doctor Witch 137 (13.9%), Wolf 80 (8.1%), Zombie 73 (7.4%), Ghoul 61 (6.2%), Aberrant Brute 38 (3.8%), none 4 (0.4%)
- loss_with_enemy (2818): Skeleton Archer 538 (19.1%), Trork Warrior 483 (17.1%), Trork Doctor Witch 458 (16.3%), Wolf 374 (13.3%), Zombie 349 (12.4%), Ghoul 301 (10.7%), Trork Chieftain 247 (8.8%), Aberrant Brute 68 (2.4%)
- loss_cap (989): wiped 986 (99.7%), maxrounds 3 (0.3%)
- end (1000): cleared27 669 (66.9%), stopped_at_9 59 (5.9%), stopped_at_12 36 (3.6%), stopped_at_13 35 (3.5%), stopped_at_15 20 (2.0%), stopped_at_18 16 (1.6%), stopped_at_6 12 (1.2%), stopped_at_7 12 (1.2%), stopped_at_16 12 (1.2%), stopped_at_8 11 (1.1%), stopped_at_11 11 (1.1%), stopped_at_3 11 (1.1%), stopped_at_10 11 (1.1%), stopped_at_21 10 (1.0%), stopped_at_17 10 (1.0%), stopped_at_24 9 (0.9%), stopped_at_5 9 (0.9%), stopped_at_4 9 (0.9%), stopped_at_22 8 (0.8%), stopped_at_27 6 (0.6%), stopped_at_26 6 (0.6%), stopped_at_25 5 (0.5%), stopped_at_14 4 (0.4%), stopped_at_1 4 (0.4%), stopped_at_20 2 (0.2%), stopped_at_2 2 (0.2%), stopped_at_23 1 (0.1%)
- fails_used (1000): 0 342 (34.2%), 2 331 (33.1%), 1 327 (32.7%)
- fails_used_cleared (669): 0 342 (51.1%), 1 327 (48.9%)
- fails_used_lost (331): 2 331 (100.0%)
- losses by stage: 1:25, 2:12, 3:63, 4:37, 5:61, 6:37, 7:28, 8:37, 9:199, 10:20, 11:40, 12:102, 13:80, 14:6, 15:44, 16:37, 17:30, 18:36, 19:1, 20:6, 21:19, 22:17, 23:1, 24:11, 25:15, 26:13, 27:12

## solo (out/study_solo.json)

Runs 1000, cleared 66.6%. Fights a run (any run) 25.1; a cleared run: 28.5 fights (with retries), 111.0 min, of which fights 79.7 min (71.7%), the rest (doors, camps, breathers, level-ups) 31.4 min; camps 13.7, breathers 4.7, retries 0.45

| act | stage | fights | won | rounds | min | party actions | enemy actions | flips | sidesteps | Step In | Payback | Afterglow | Vigil | Grit | Onrush | Draw Deep | Daybreak | downs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | normal | 8053 | 98.5% | 3.7 | 2.3 | 12.4 | 6.5 | 0.27 | 0.47 | 0.00 | 0.00 | 0.94 | 0.00 | 0.00 | 0.00 | 0.25 | 0.00 | 0.28 |
| 1 | mini | 1022 | 97.0% | 6.3 | 3.7 | 22.0 | 10.1 | 0.43 | 1.13 | 0.00 | 0.00 | 1.55 | 0.00 | 0.00 | 0.00 | 0.43 | 0.00 | 0.34 |
| 1 | boss | 1218 | 72.5% | 10.6 | 6.2 | 35.6 | 19.4 | 0.86 | 2.63 | 0.00 | 0.00 | 2.44 | 0.00 | 0.00 | 0.00 | 1.12 | 0.00 | 1.45 |
| 2 | normal | 6508 | 96.3% | 3.8 | 2.5 | 12.6 | 9.4 | 0.45 | 1.37 | 0.00 | 0.00 | 0.95 | 0.00 | 0.00 | 0.00 | 0.49 | 0.00 | 0.38 |
| 2 | mini | 846 | 98.5% | 5.5 | 3.4 | 20.0 | 8.8 | 1.31 | 2.30 | 0.00 | 0.00 | 1.92 | 0.00 | 0.00 | 0.00 | 0.84 | 0.00 | 0.16 |
| 2 | boss | 825 | 89.9% | 8.8 | 5.4 | 31.4 | 15.3 | 1.20 | 3.98 | 0.00 | 0.00 | 2.13 | 0.00 | 0.00 | 0.00 | 0.99 | 0.00 | 0.75 |
| 3 | normal | 5256 | 98.0% | 3.3 | 2.2 | 10.9 | 8.3 | 0.55 | 1.73 | 0.00 | 0.00 | 0.95 | 0.00 | 0.00 | 0.00 | 0.46 | 0.00 | 0.25 |
| 3 | mini | 712 | 99.6% | 5.3 | 3.2 | 19.5 | 8.3 | 1.32 | 2.57 | 0.00 | 0.00 | 1.92 | 0.00 | 0.00 | 0.00 | 0.87 | 0.00 | 0.06 |
| 3 | boss | 708 | 94.1% | 7.6 | 4.6 | 27.3 | 13.3 | 1.75 | 4.07 | 0.00 | 0.00 | 2.48 | 0.00 | 0.00 | 0.00 | 1.13 | 0.00 | 0.50 |

Rounds by kind (median / 90th pct): normal 3 / 5; mini 5 / 7; boss 9 / 13

### What a turn is made of (share of that member's actions)

- **Mage, act 1** (41127): Fireball 48%, Frost Bolt 20%, Signature 15%, Strike 10%, Explosion 4%, Guard 3% | starved 0.1%, Strike 10.2%, Signature ready 18.2%, potions 0.056 a turn, numbed 0.0%
- **Mage, act 2** (30578): Lava Wave 28%, Frost Bolt 25%, Explosion 16%, Signature 16%, Strike 11%, Earth Armor 3%, Guard 1% | starved 0.9%, Strike 10.5%, Signature ready 22.0%, potions 0.078 a turn, numbed 0.0%
- **Mage, act 3** (21999): Black Hole 37%, Lava Wave 23%, Signature 15%, Frost Bolt 12%, Strike 10%, Earth Armor 2%, Guard 0% | starved 0.0%, Strike 10.4%, Signature ready 26.2%, potions 0.065 a turn, numbed 0.0%
- **Mage, act all** (93704): Fireball 21%, Frost Bolt 20%, Signature 15%, Lava Wave 14%, Strike 10%, Black Hole 9%, Explosion 7%, Guard 2%, Earth Armor 1%
- **ally:Bear, act 1** (39485): Maul 48%, Strike 22%, Bulwark 14%, Guard 9%, Roar 8% | starved 9.2%, Strike 21.5%, Signature ready 0.0%, potions 0.111 a turn, numbed 2.6%
- **ally:Bear, act 2** (30350): Maul 40%, Bulwark 30%, Strike 16%, Roar 9%, Guard 5% | starved 1.0%, Strike 15.8%, Signature ready 0.0%, potions 0.109 a turn, numbed 3.1%
- **ally:Bear, act 3** (22220): Maul 47%, Bulwark 28%, Strike 15%, Roar 7%, Guard 2% | starved 0.0%, Strike 15.3%, Signature ready 0.0%, potions 0.090 a turn, numbed 2.9%
- **ally:Bear, act all** (92055): Maul 45%, Bulwark 23%, Strike 18%, Roar 8%, Guard 6%
- **ally:Owl, act 1** (43156): Strike 51%, Soothe 33%, Circle 13%, Guard 2% | starved 0.9%, Strike 51.3%, Signature ready 0.0%, potions 0.022 a turn, numbed 0.0%
- **ally:Owl, act 2** (31767): Gust 68%, Soothe 11%, Strike 11%, Circle 8%, Guard 2% | starved 0.0%, Strike 10.7%, Signature ready 0.0%, potions 0.050 a turn, numbed 0.0%
- **ally:Owl, act 3** (22697): Gust 71%, Strike 12%, Soothe 8%, Circle 7%, Guard 1% | starved 0.0%, Strike 11.9%, Signature ready 0.0%, potions 0.049 a turn, numbed 0.0%
- **ally:Owl, act all** (97620): Gust 39%, Strike 29%, Soothe 20%, Circle 10%, Guard 2%
- **ally:Wolf, act 1** (42088): Rend 55%, Strike 33%, Rally 6%, Guard 6% | starved 22.5%, Strike 33.3%, Signature ready 0.0%, potions 0.060 a turn, numbed 0.5%
- **ally:Wolf, act 2** (32286): Rend 75%, Strike 19%, Guard 4%, Rally 2% | starved 5.0%, Strike 19.1%, Signature ready 0.0%, potions 0.082 a turn, numbed 0.3%
- **ally:Wolf, act 3** (23535): Rend 83%, Strike 14%, Guard 2%, Rally 1% | starved 0.3%, Strike 14.0%, Signature ready 0.0%, potions 0.087 a turn, numbed 0.1%
- **ally:Wolf, act all** (97909): Rend 68%, Strike 24%, Guard 4%, Rally 3%

### The die by roller and act (each target read)

| roller | act | n | miss | graze | hit | crit | flips per attack |
|---|---|---|---|---|---|---|---|
| Mage | 1 | 49006 | 0.0% | 23.2% | 64.9% | 11.9% | 0.092 |
| Mage | 2 | 65754 | 0.0% | 15.2% | 66.9% | 17.9% | 0.172 |
| Mage | 3 | 54416 | 0.0% | 10.3% | 68.0% | 21.7% | 0.236 |
| ally:Bear | 1 | 27276 | 12.8% | 17.0% | 62.9% | 7.4% | 0.000 |
| ally:Bear | 2 | 17072 | 11.3% | 16.5% | 60.7% | 11.6% | 0.000 |
| ally:Bear | 3 | 13793 | 8.6% | 14.4% | 61.6% | 15.4% | 0.000 |
| ally:Owl | 1 | 22133 | 0.0% | 30.9% | 63.5% | 5.6% | 0.000 |
| ally:Owl | 2 | 25012 | 0.0% | 30.7% | 63.3% | 5.9% | 0.000 |
| ally:Owl | 3 | 18916 | 0.0% | 27.0% | 61.0% | 11.9% | 0.000 |
| ally:Wolf | 1 | 37249 | 3.1% | 9.5% | 72.2% | 15.1% | 0.000 |
| ally:Wolf | 2 | 30273 | 2.3% | 8.4% | 70.6% | 18.8% | 0.000 |
| ally:Wolf | 3 | 22839 | 2.0% | 6.9% | 66.8% | 24.3% | 0.000 |
| foe:Aberrant Brute | 1 | 6937 | 20.4% | 21.1% | 53.8% | 4.6% |  |
| foe:Aberrant Brute | 2 | 5047 | 19.1% | 19.9% | 56.3% | 4.7% |  |
| foe:Aberrant Brute | 3 | 4060 | 19.2% | 20.1% | 55.0% | 5.6% |  |
| foe:Ghoul | 1 | 11654 | 19.8% | 21.2% | 54.4% | 4.6% |  |
| foe:Ghoul | 2 | 10560 | 19.2% | 20.3% | 55.9% | 4.6% |  |
| foe:Ghoul | 3 | 7526 | 19.3% | 20.0% | 55.5% | 5.1% |  |
| foe:Skeleton Archer | 1 | 16287 | 22.9% | 24.0% | 50.2% | 3.0% |  |
| foe:Skeleton Archer | 2 | 17607 | 21.2% | 23.3% | 52.1% | 3.3% |  |
| foe:Skeleton Archer | 3 | 11973 | 21.3% | 22.4% | 52.7% | 3.6% |  |
| foe:Trork Chieftain | 1 | 20117 | 24.7% | 22.2% | 49.6% | 3.5% |  |
| foe:Trork Chieftain | 2 | 11100 | 21.7% | 21.1% | 53.3% | 3.9% |  |
| foe:Trork Chieftain | 3 | 7957 | 21.2% | 21.9% | 52.5% | 4.4% |  |
| foe:Trork Doctor Witch | 1 | 7574 | 0.0% | 51.0% | 45.1% | 3.9% |  |
| foe:Trork Doctor Witch | 2 | 10469 | 0.0% | 49.6% | 46.6% | 3.9% |  |
| foe:Trork Doctor Witch | 3 | 7173 | 0.0% | 48.3% | 47.6% | 4.1% |  |
| foe:Trork Warrior | 1 | 8637 | 6.6% | 12.8% | 72.2% | 8.4% |  |
| foe:Trork Warrior | 2 | 9969 | 5.0% | 12.8% | 72.9% | 9.3% |  |
| foe:Trork Warrior | 3 | 7672 | 4.1% | 11.8% | 74.5% | 9.6% |  |
| foe:Wolf | 1 | 6442 | 6.7% | 12.7% | 71.5% | 9.2% |  |
| foe:Wolf | 2 | 6160 | 5.2% | 12.1% | 73.8% | 8.9% |  |
| foe:Wolf | 3 | 4709 | 4.2% | 11.5% | 74.9% | 9.4% |  |
| foe:Zombie | 1 | 10126 | 20.0% | 20.8% | 54.6% | 4.6% |  |
| foe:Zombie | 2 | 10808 | 19.3% | 21.6% | 54.7% | 4.4% |  |
| foe:Zombie | 3 | 8692 | 18.2% | 20.8% | 56.2% | 4.8% |  |

### Two dice (moves rolled, by side and act)

- mode|foes|1: advantage 14.4%, disadvantage 20.6%, one die 65.0%; a small die in play 5.9%
- mode|foes|2: advantage 18.3%, disadvantage 15.4%, one die 66.3%; a small die in play 3.5%
- mode|foes|3: advantage 20.5%, disadvantage 10.8%, one die 68.7%; a small die in play 3.5%
- mode|party|1: advantage 38.8%, disadvantage 1.0%, one die 60.2%; a small die in play 1.1%
- mode|party|2: advantage 39.2%, disadvantage 0.6%, one die 60.2%; a small die in play 19.1%
- mode|party|3: advantage 40.4%, disadvantage 0.3%, one die 59.4%; a small die in play 41.8%

### Longest streak in a run (per hero; an attack counts by its best reading)

- streak_fail|Mage: median 3, 90th pct 4, max 11
- streak_fail|ally:Bear: median 3, 90th pct 4, max 9
- streak_fail|ally:Owl: median 3, 90th pct 5, max 9
- streak_fail|ally:Wolf: median 2, 90th pct 3, max 5
- streak_miss|Mage: median 0, 90th pct 0, max 0
- streak_miss|ally:Bear: median 2, 90th pct 3, max 5
- streak_miss|ally:Owl: median 0, 90th pct 0, max 0
- streak_miss|ally:Wolf: median 1, 90th pct 1, max 4

### Where runs are lost

- loss_kind (971): 1|boss 335 (34.5%), 2|normal 243 (25.0%), 1|normal 117 (12.0%), 3|normal 104 (10.7%), 2|boss 83 (8.5%), 3|boss 42 (4.3%), 1|mini 31 (3.2%), 2|mini 13 (1.3%), 3|mini 3 (0.3%)
- loss_killer (971): Trork Chieftain 416 (42.8%), Skeleton Archer 171 (17.6%), Trork Doctor Witch 118 (12.2%), Trork Warrior 107 (11.0%), Zombie 57 (5.9%), Ghoul 39 (4.0%), Aberrant Brute 34 (3.5%), Wolf 29 (3.0%)
- loss_with_enemy (2800): Skeleton Archer 511 (18.2%), Trork Chieftain 460 (16.4%), Trork Warrior 429 (15.3%), Trork Doctor Witch 395 (14.1%), Zombie 351 (12.5%), Wolf 307 (11.0%), Ghoul 300 (10.7%), Aberrant Brute 47 (1.7%)
- loss_cap (971): wiped 968 (99.7%), maxrounds 3 (0.3%)
- end (1000): cleared27 666 (66.6%), stopped_at_9 96 (9.6%), stopped_at_18 39 (3.9%), stopped_at_27 21 (2.1%), stopped_at_17 21 (2.1%), stopped_at_16 19 (1.9%), stopped_at_13 18 (1.8%), stopped_at_12 17 (1.7%), stopped_at_26 16 (1.6%), stopped_at_22 15 (1.5%), stopped_at_15 12 (1.2%), stopped_at_11 10 (1.0%), stopped_at_20 9 (0.9%), stopped_at_8 6 (0.6%), stopped_at_14 5 (0.5%), stopped_at_21 5 (0.5%), stopped_at_4 4 (0.4%), stopped_at_25 3 (0.3%), stopped_at_19 3 (0.3%), stopped_at_7 3 (0.3%), stopped_at_6 3 (0.3%), stopped_at_24 3 (0.3%), stopped_at_2 2 (0.2%), stopped_at_5 2 (0.2%), stopped_at_23 1 (0.1%), stopped_at_3 1 (0.1%)
- fails_used (1000): 0 363 (36.3%), 2 334 (33.4%), 1 303 (30.3%)
- fails_used_cleared (666): 0 363 (54.5%), 1 303 (45.5%)
- fails_used_lost (334): 2 334 (100.0%)
- losses by stage: 1:3, 2:21, 3:25, 4:23, 5:31, 6:11, 7:14, 8:20, 9:335, 10:2, 11:33, 12:51, 13:51, 14:13, 15:27, 16:40, 17:39, 18:83, 19:4, 20:15, 21:13, 22:24, 23:3, 24:10, 25:9, 26:29, 27:42

## F. Decisions (Q7)

Command: `python3 -I decisions.py coop 200 best | coop 300 second | coop 300 p30 | solo 300 second | solo 200 best` (out/decisions.txt). "second": each turn takes the best option that is a different action (another skill, Guard or the power). p30: that on 30% of turns.

```
coop best n=200 cleared 68.0%
turns 80258; distinct actions on offer 4.46 a turn; with value > 0 4.24; one or none worth anything 1.6%
second-best action worth >= 90% of the best 20.5%, >= 75% 43.4%, < 50% 21.6%; best is a Strike 5.2%
ratio second/best by tenths: 0:0.4% 1:1.7% 2:4.4% 3:6.3% 4:9.2% 5:16.7% 6:10.2% 7:14.2% 8:16.1% 9:20.8%
coop second n=300 cleared 2.7%
turns swapped 60437
coop p30 n=300 cleared 45.7%
turns swapped 33370
solo second n=300 cleared 8.3%
turns swapped 86549
```

## G. What each part is worth: one key off at a time

Command: Java `tune 1000 coop solo KEY=value` (out/java_ablate.txt). Base: coop 66.9, solo 66.6. AGI_PER_SIDE is 5 in D today.

```
== AGI_PER_SIDE=0
coop    fails allowed 2: act 1  81.8%  act 2  53.1%  full run  42.8%   a full run takes 115.4 min, any run  86.3   losses: normal 64% mini  7% boss 29%
solo    fails allowed 2: act 1  77.6%  act 2  43.8%  full run  25.6%   a full run takes 117.8 min, any run  86.2   losses: normal 44% mini  6% boss 50%
== GRIT=0
coop    fails allowed 2: act 1  86.4%  act 2  68.3%  full run  64.4%   a full run takes 111.6 min, any run  93.0   losses: normal 69% mini  6% boss 25%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
== DRAW=0
coop    fails allowed 2: act 1  87.3%  act 2  70.0%  full run  65.9%   a full run takes 113.6 min, any run  95.8   losses: normal 67% mini  6% boss 27%
solo    fails allowed 2: act 1  87.1%  act 2  71.2%  full run  64.3%   a full run takes 114.4 min, any run  98.7   losses: normal 46% mini  6% boss 48%
== DAYBREAK=0
coop    fails allowed 2: act 1  87.9%  act 2  68.3%  full run  64.0%   a full run takes 110.9 min, any run  92.8   losses: normal 72% mini  6% boss 22%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
== POWER_USES=0
coop    fails allowed 2: act 1  81.5%  act 2  57.5%  full run  51.1%   a full run takes 115.6 min, any run  87.8   losses: normal 70% mini  7% boss 22%
solo    fails allowed 2: act 1  87.1%  act 2  71.2%  full run  64.3%   a full run takes 114.4 min, any run  98.7   losses: normal 46% mini  6% boss 48%
== STEP_IN=0
coop    fails allowed 2: act 1  83.3%  act 2  62.7%  full run  57.1%   a full run takes 113.4 min, any run  90.6   losses: normal 67% mini  7% boss 26%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
== PAYBACK=0
coop    fails allowed 2: act 1  87.4%  act 2  66.7%  full run  61.7%   a full run takes 113.8 min, any run  94.4   losses: normal 69% mini  5% boss 25%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
== AFTERGLOW=21
coop    fails allowed 2: act 1  86.0%  act 2  66.1%  full run  61.1%   a full run takes 116.6 min, any run  95.7   losses: normal 70% mini  7% boss 23%
solo    fails allowed 2: act 1  83.9%  act 2  66.5%  full run  56.2%   a full run takes 118.2 min, any run  98.9   losses: normal 47% mini  4% boss 49%
== VIGIL=0
coop    fails allowed 2: act 1  84.5%  act 2  63.4%  full run  59.6%   a full run takes 112.1 min, any run  90.9   losses: normal 66% mini  7% boss 27%
solo    fails allowed 2: act 1  88.3%  act 2  74.2%  full run  66.6%   a full run takes 111.0 min, any run  98.2   losses: normal 48% mini  5% boss 47%
== LUCK_PER_FACE=0
coop    fails allowed 2: act 1  86.7%  act 2  65.3%  full run  59.2%   a full run takes 118.0 min, any run  95.8   losses: normal 70% mini  6% boss 24%
solo    fails allowed 2: act 1  85.8%  act 2  66.8%  full run  56.1%   a full run takes 116.2 min, any run  98.0   losses: normal 49% mini  4% boss 47%
== ACT_HP=0.35 ACT_DMG=0.08
coop    fails allowed 2: act 1  87.8%  act 2  54.0%  full run  38.2%   a full run takes 124.8 min, any run  92.3   losses: normal 75% mini  5% boss 20%
solo    fails allowed 2: act 1  90.2%  act 2  53.6%  full run  27.3%   a full run takes 123.8 min, any run  95.9   losses: normal 57% mini  5% boss 38%
```

## H. No slips

Command: Java `tune 1000 coop solo coop-nh solo-nh SLIP=0` (out/java_noslip.txt)

```
coop    fails allowed 2: act 1  95.5%  act 2  86.4%  full run  84.2%   a full run takes 104.3 min, any run  97.6   losses: normal 71% mini  6% boss 23%
solo    fails allowed 2: act 1  95.1%  act 2  86.8%  full run  84.5%   a full run takes 104.9 min, any run  99.2   losses: normal 49% mini  5% boss 46%
coop-nh fails allowed 2: act 1  86.8%  act 2  76.7%  full run  73.8%   a full run takes  92.1 min, any run  82.3   losses: normal 29% mini 11% boss 60%
solo-nh fails allowed 2: act 1  94.0%  act 2  85.5%  full run  80.5%   a full run takes  98.4 min, any run  92.4   losses: normal 35% mini  6% boss 59%
```

## I. Spell upgrades at the proposal's numbers (Q6)

Command: `python3 -I ups.py coop 120 <rows>` (two processes, out/ups_a.txt and out/ups_b.txt). STYLES=0 UPGRADES=1 COOP_DMG=0.25, NORMAL and MINIBOSS dmg 1.86, BOSS dmg 2.13 (tools/upgrades_d20.py TUNED). A row "Class:Upgrade" moves that upgrade to the front of the class's UP_PICK. Every row uses Rng(77) (paired), 120 runs: one run is 0.83 points, and the standard error of one row is about 4.3 points, so only gaps near 10 points stand out. "overlap": the mean share of upgrade ranks two cleared runs of that class have in common.

```
base                         coop n=120 cleared 66.7%
    Tank: overlap of two cleared runs' upgrades 0.92, 5 distinct builds in 80
    Warrior: overlap of two cleared runs' upgrades 0.74, 12 distinct builds in 80
    Mage: overlap of two cleared runs' upgrades 0.71, 14 distinct builds in 80
    Healer: overlap of two cleared runs' upgrades 0.76, 13 distinct builds in 80
    ranks taken: Healer Fortune 6%; Healer Greater Mend 45%; Healer Radiance 12%; Healer Watchful 37%; Mage Afterglow 34%; Mage Deep Well 20%; Mage Draw Deeper 4%; Mage Kindle 41%; Tank Bulwark 13%; Tank Iron Will 40%; Tank Shield Slam 1%; Tank Thick Skin 46%; Warrior Heavy Hand 37%; Warrior Riposte 6%; Warrior Second Wind 17%; Warrior Wide Swing 40%
random                       coop n=120 cleared 56.7%
    Tank: overlap of two cleared runs' upgrades 0.43, 60 distinct builds in 68
    Warrior: overlap of two cleared runs' upgrades 0.39, 63 distinct builds in 68
    Mage: overlap of two cleared runs' upgrades 0.41, 58 distinct builds in 68
    Healer: overlap of two cleared runs' upgrades 0.39, 60 distinct builds in 68
    ranks taken: Healer Fortune 14%; Healer Greater Mend 19%; Healer Holy Bolt 18%; Healer Long Dawn 18%; Healer Radiance 13%; Healer Watchful 19%; Mage Afterglow 20%; Mage Arcane Bolt 18%; Mage Deep Well 19%; Mage Draw Deeper 19%; Mage Frostbite 9%; Mage Kindle 14%; Tank Bulwark 8%; Tank Challenge 8%; Tank Iron Will 23%; Tank Keen Edge 17%; Tank Shield Slam 21%; Tank Thick Skin 22%; Warrior Heavy Hand 17%; Warrior Keen Edge 19%; Warrior Riposte 19%; Warrior Second Wind 12%; Warrior Thick Skin 20%; Warrior Wide Swing 13%
Mage:Kindle                  coop n=120 cleared 66.7%
Mage:Frostbite               coop n=120 cleared 55.0%
Mage:Arcane_Bolt             coop n=120 cleared 59.2%
Mage:Afterglow               coop n=120 cleared 60.0%
Mage:Deep_Well               coop n=120 cleared 64.2%
Mage:Draw_Deeper             coop n=120 cleared 61.7%
Warrior:Heavy_Hand           coop n=120 cleared 64.2%
Warrior:Wide_Swing           coop n=120 cleared 66.7%
Warrior:Keen_Edge            coop n=120 cleared 64.2%
Warrior:Riposte              coop n=120 cleared 66.7%
Warrior:Second_Wind          coop n=120 cleared 70.8%
Warrior:Thick_Skin           coop n=120 cleared 76.7%
Healer:Greater_Mend          coop n=120 cleared 66.7%
Healer:Radiance              coop n=120 cleared 63.3%
Healer:Holy_Bolt             coop n=120 cleared 61.7%
Healer:Watchful              coop n=120 cleared 63.3%
Healer:Long_Dawn             coop n=120 cleared 65.8%
Healer:Fortune               coop n=120 cleared 61.7%
Tank:Shield_Slam             coop n=120 cleared 60.8%
Tank:Bulwark                 coop n=120 cleared 66.7%
Tank:Iron_Will               coop n=120 cleared 59.2%
Tank:Challenge               coop n=120 cleared 60.8%
Tank:Thick_Skin              coop n=120 cleared 66.7%
Tank:Keen_Edge               coop n=120 cleared 62.5%
```

## J. Subclass prices (not re-measured tonight)

Read from `repo/docs/design/d20-draft.md`, section "Subclasses and spell upgrades: a proposal" (1,000 runs a row, made Dec 13 with `tools/subclasses_d20.py` and `tools/subclasses_d20.py upgrades`). Points against the plain class: Fire Mage -1.3 (+3.2 with allies) / -0.5 (+4.0) beside the upgrades; Ice Mage 0.0 (+4.0) / -2.5 (-2.3); Berserker +0.3 / 0.0; Crusader -0.7 / +4.9; Dawn Priest +1.3 / -0.5; Seer +0.4 / +0.7; Warden +1.7 / +2.5; Juggernaut -0.1 / +3.1. Whole parties of subclasses: 78.9 for Fire, Crusader, Dawn, Warden against 66.9 for the other four.
