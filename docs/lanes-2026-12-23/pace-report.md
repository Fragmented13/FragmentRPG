# Lane x1-pace: the big ones are over sooner (Dec 23)

Branch `lane/x1-pace`, worktree `/home/claude/wt/x1-pace`. Three steps: `play`, the lands' own enemies (both merged by the lead), and **step 3, to merge: `501bb4ae` to `15c60843`**, on
`4a68b3a0`. Nothing of it has been seen in the game.

**Step 3 wants `Switches.GENTLE` at 0.65, not 0.7.** I left the switch alone. With it go its comment and the words "30% softer" (`Switches.java` 35, 44 to 48), `SwitchesTest` 96
and `docs/status.md`. Left at 0.7 the new numbers just miss: see step 3.

# Step 3: plain fights of lands 2 and 3

## What was changed
Numbers alone, the lead's draft for the health and new blows for it:

| number | was | is |
|---|---|---|
| `RD.FOEHP2`, `FOEHP3` | 2.5, 2.4 | 1.6, 1.5 |
| the days' factors, land 2 | 0.97, 0.92, 0.92 | 0.834, 0.79, 0.79 |
| the days' factors, land 3 | 0.955, 0.955, 1.01 | 0.84, 0.84, 0.889 |
| `hp` in `foes.json`: Firesteel Golem, Feastmaster, Voidtaken Bear, Void Guardian, Great Void Eye | 0.8, 0.64, 0.66, 0.6, 0.5 | 1.06, 0.8, 0.9, 0.72, 0.6 |
| `RD.FOE1`, `FOE2`, `FOE3` (full strength) | 0.42, 0.5375, 0.568 | 0.452, 0.715, 0.76 |
| ... as the game plays by default (times 0.7, now 0.65) | 0.294, 0.376, 0.398 | 0.294, 0.465, 0.494 |
| the classes' factors on the blows: Tank, Warrior, Mage, Healer, Ranger | 0.275, 0.005, -0.235, -0.01, -0.04 | 0.255, 0.015, -0.225, -0.01, -0.03 |

Land 1 plays by default as it did. With 0.7 the careful player needs blows so large at full strength that the default is too hard, or the default is right and full strength is too easy
(97 to 100%). At 0.65 both wishes hold.

## His band, before and after
Segments: the middle of a fight, lands 1 / 2 / 3. "By default" is 0.7 before and 0.65 after.

| | cleared | a plain fight | mini-boss | boss |
|---|---|---|---|---|
| by default, slips 4 in 10 (like him) | 91 → **98%** | 33 / 52 / 66 → **31 / 34 / 39** | 34 / 48 / 58 → 35 / 39 / 45 | 62 / 71 / 91 → 64 / 57 / 77 |
| by default, careful (1 in 10) | 100 → 100% | 28 / 42 / 49 → 28 / 28 / 31 | 29 / 37 / 44 → 29 / 31 / 32 | 50 / 56 / 75 → 50 / 47 / 62 |
| full strength, slips 4 in 10 | 32 → 44% | 33 / 52 / 62 → 33 / 34 / 40 | 35 / 42 / 54 → 35 / 38 / 43 | 66 / 68 / 88 → 67 / 53 / 74 |
| full strength, careful | 93.5 → 95.5% | 28 / 42 / 51 → 28 / 29 / 32 | 27 / 39 / 46 → 29 / 34 / 35 | 54 / 57 / 77 → 54 / 48 / 63 |

(100 journeys a cell; 200 for the first line after, on fresh seeds, and for the last line.)

## The wishes
| wish | reading |
|---|---|
| by default, 3 slips in 10: at least 95% | 100% of 200 fresh journeys (98% of the first 100) |
| by default, 5 slips in 10: at least 80% | 93% of 200 fresh journeys; 83% of the first 100, so the truth is likely near 90 |
| by default, from full to down in one round: at most 2% of fights | 1.0, 0.9 and 1.2% for 3, 4 and 5 slips (the first 100: 1.3, 0.6, 1.6) |
| a plain fight, 4 slips in 10: at most 34 segments in land 2, 40 in land 3, land 1 as it was | 34 and 39; 31 (33 on the seeds of before) |
| full strength, careful: his band 90 to 95%, the others 88 to 97% | 95.5% (91% of the first 100: together 94) and 93.0, 88.5, 97.0, 94.5% |
| **the same numbers with the share left at 0.7** | 99% at 3 slips, **79%** at 5; from full to down in **2.0%** of fights |

The five bands, careful, by default: 100, 100, 99, 99, 100% before; 100% each after.

**The price**: a plain blow takes 23 / 31 / 36% of the Mage by default (it was 23 / 25 / 28), and 36 / 48 / 54% at full strength, where somebody of his band goes from full to down in one round in
3.4% of fights. Whoever says `/rpg rules hard on` should be told so.

No trick has gone missing with the shorter fights (50 journeys of two bands counted at his slip, with the new health and the old blows): fewer Larvae live to hatch (184, now 62) and the last one standing is rarer (20, now 6).

## The line for the d20 tab
| Fights in the second and third land | Claude's call of Dec 23, yours to overrule. For a player like you a plain fight took half as long again in the second land as in the first, and twice as long in the third. The enemies there have a little over half the health now, so a fight is about as long as in the first land, and they hit harder for it. | Proposed |

## How it was checked
`check_d20.py`: 4,200 checks pass, 0 fail, after the last change to a number. Java through my own runner: 253 tests in the classes that read these numbers, 0 failed at the end (one test said the lands'
enemies are sturdier than the first eight in every land; it says now what is meant). Not run: the whole suite, the boots, the game. Fixtures, `foe_takes.json` (health on five plates), the two
generated pages, `enemies.md`, the README's readings and the `tune-balance` skill are brought up. `journey pace` prints with each band what a plain blow takes and how often somebody goes from full to down
in one round.

# Step 1: `play`

## What was changed, and why
A plain cut in health (mini-boss 1.3, boss 2.4) meets the targets for rounds, but his party then loses 27 / 21 / 18% of its health to the mini-boss of
lands 1 / 2 / 3 where it was 35 / 25 / 20, and 23 / 21 / 18% to the boss where it was 31 / 29 / 23. To give some of that back, three things the big ones
already do come sooner: 30 / 22 / 17% and 28 / 25 / 19%. Five numbers of the set the game plays (`play`); no new rule in the
code, no new clip, asset or HUD piece.

| number | was | is | what he sees |
|---|---|---|---|
| `MINIBOSS.hp` | 2.25 | 1.1 | half the health (land 1, his party: 457, now 223) |
| `MINIBOSS.enrage` | none | 0.667 | once a third of its health is gone the Brute attacks twice a turn, as the Chieftain already did |
| `BLOAT` | 3 | 2 | the Brute bursts after two sword hits, not three (told bursts a fight in land 1: 1.8 before; in the shorter fight 0.9 without this, 1.1 with it) |
| `BOSS.hp` | 3.6 | 2.65 | three quarters of the health (land 1: 733, now 540) |
| `BOSS.enrage` | 0.5 | 0.667 | the Chieftain goes wild (two attacks a turn, both sides hit more often) once a third of his health is gone, not half |

A blow is as large as it was: `NORMAL.dmg`, `MINIBOSS.dmg`, `BOSS.dmg` and the lands' factors did not move.

On the screen: the Brute has a scene of 2.3 s at that moment, "He attacks twice a turn now", cut from clips and sounds he has (`brute-rages` in
`moments.json`). It is played where the rules make one act twice (`StagePlayer.half` read half the health before, whatever the rules said). The two
cards say it in plain words, before and after.

**Not taken.** "Left alone it rages": in the simulator the shorter Brute falls before his friends in most fights, so it would seldom be seen; for a player
who takes the small ones first, as Angel did, it would mean two attacks for the whole of the lonely part. "Its friends run when it falls": needs a flight
on the stage.

## Before and after
`journey pace 300`: 300 whole journeys a band, the same seeds, simulated player. Rounds: the middle / the 80th / the 95th of a hundred.

| | Tank, Warrior, Mage, Healer | Tank, Warrior, Ranger, Healer | Tank, Ranger, Mage, Healer | Warrior, Ranger, Mage, Healer | Tank, Warrior, Ranger, Mage |
|---|---|---|---|---|---|
| journeys cleared | 100.0 → 100.0% | 100.0 → 100.0% | 100.0 → 100.0% | 100.0 → 99.7% | 100.0 → 100.0% |
| mini-boss, land 1 | 8/9/10 → **6/6/7** | 10/11/13 → **7/8/9** | 9/10/11 → **6/7/8** | 7/8/10 → **5/6/7** | 8/9/10 → **5/6/7** |
| mini-boss, land 2 | 9/10/11 → **5/6/7** | 11/12/13 → **7/8/9** | 10/11/12 → **6/7/8** | 7/8/9 → **5/6/6** | 8/9/10 → **5/6/7** |
| mini-boss, land 3 | 9/10/11 → **6/6/7** | 11/12/14 → **7/8/9** | 10/11/13 → **6/7/8** | 7/8/9 → **4/5/6** | 8/9/10 → **5/6/6** |
| boss, land 1 | 9/9/11 → **6/7/8** | 9/10/12 → **7/8/9** | 10/11/12 → **8/9/10** | 7/8/10 → **5/6/7** | 7/8/9 → **6/6/7** |
| boss, land 2 | 9/10/11 → **7/8/8** | 10/11/13 → **8/9/10** | 11/12/14 → **8/9/10** | 8/9/10 → **6/6/7** | 8/9/9 → **6/7/7** |
| boss, land 3 | 9/10/11 → **7/7/8** | 10/11/12 → **7/8/9** | 11/13/14 → **8/9/11** | 7/9/10 → **6/6/7** | 8/9/10 → **6/7/8** |
| fight, land 1 | 4/5/6 → **4/5/6** | 4/5/6 → **4/5/6** | 4/5/6 → **4/5/6** | 3/4/5 → **3/4/5** | 3/4/5 → **3/4/5** |
| fight, land 2 | 4/5/6 → **5/5/6** | 6/7/8 → **6/7/8** | 5/5/6 → **5/6/6** | 4/5/5 → **4/5/5** | 4/5/5 → **4/5/5** |
| fight, land 3 | 5/5/6 → **5/5/6** | 6/7/8 → **6/7/8** | 5/5/6 → **5/6/6** | 4/5/5 → **4/5/5** | 4/5/5 → **4/5/5** |
| elite, land 1 | 5/6/7 → **5/6/7** | 5/7/8 → **5/7/8** | 5/6/7 → **5/6/7** | 4/5/6 → **4/5/6** | 4/5/6 → **4/5/6** |

- **Targets.** Mini-boss (5 to 7 in the middle, at most 9 in 95 of 100): 14 of 15 cells; Warrior, Ranger, Mage, Healer need 4 in land 3. Boss (6 to 8, at most
  11): 14 of 15; the same band needs 5 in land 1. Both misses are too short, not too long.
- Fights and elites are what they were, to a round.

The party he plays, in more detail:

| Tank, Warrior, Mage, Healer | segments in the middle | seconds (5.6 a segment), middle / 95th | the band loses | someone falls in | the big one: health, left when it stands alone (middle), rounds alone (middle / 95th), told blows landed + broken a fight |
|---|---|---|---|---|---|
| mini-boss, land 1 | 42 → 29 | 235/308 → **162/224** | 35 → 30% | 0 → 1% | 457, 43%, 3/6 → 223, 0%, 0/3, 0.2+0.9 |
| mini-boss, land 2 | 52 → 35 | 291/398 → **196/263** | 25 → 22% | 0 → 0% | 1023, 51%, 3/6 → 499, 0%, 0/2, 0.1+1.4 |
| mini-boss, land 3 | 59 → 39 | 330/442 → **218/302** | 20 → 17% | 0 → 0% | 1735, 64%, 4/6 → 847, 11%, 0/2, 0.2+1.6 |
| boss, land 1 | 56 → 44 | 314/381 → **246/302** | 31 → 28% | 1 → 2% | 733, 76%, 5/7 → 540, 62%, 3/5, 0.2+1.1 |
| boss, land 2 | 71 → 60 | 398/510 → **336/420** | 29 → 25% | 0 → 1% | 1562, 77%, 6/7 → 1150, 73%, 3/5, 0.1+1.3 |
| boss, land 3 | 80 → 64 | 448/577 → **358/465** | 23 → 19% | 0 → 0% | 2489, 80%, 6/8 → 1831, 72%, 4/5, 0.2+1.3 |

- **Seconds are the lead's 5.6 a segment**, the rate of his land 1. The game's log counts every die left as it lies as a segment, and heroes have more of
  those later, so lands 2 and 3 are probably shorter than this says (unchecked). By that rate a mini-boss is over in 2:42, 3:16 and
  3:38 minutes in lands 1 to 3 and a boss in 4:06, 5:36 and 5:58: the four and a half minutes of the title hold for a boss in land 1 alone.
- **He is slower than the simulator**: his mini-boss took 14 rounds where 95 of 100 simulated ones were over in 10, with one enemy more than usual and a Wolf in armour. A
  simulated player who strikes at random on half of its turns (`SLIP=0.5`) went from 11 / 12 / 14 rounds to 7 / 8 / 9 on that fight.

**Not harder.** His party loses less in every row above, and no other band loses more in any; somebody falls in at most 2% of these fights, before in at most 1%. The hasty player clears 100.0% before and after (300 journeys) and loses 58% of the band's
health to the first mini-boss before, 51% now; to the first boss 56% and 52%. Nobody falls faster: from full health to down in one round in 0.1% of his party's fights (before: 0.0), at most 1.3% for any band (before: 1.3).
A hero alone with a Bear, a Wolf and an Owl (150 journeys each): Mage 100.0, now 99.3%; Tank 100.0, 100.0; Warrior 100.0, 98.0; Healer 100.0, 100.0;
Ranger 97.3, 98.0; their mini-bosses take 6 to 10 rounds (before 9 to 16), their bosses 8 to 14 (before 10 to 17).

# Step 2: the lands' own enemies (`foes`)

## What was changed, and why
- **`play`'s five numbers**; their Chieftain keeps his half by an `enrage` of 0.5 of his own in `foes.json` (Java read that for every creature, the model not for
  today's eight: `foe()` does now). The Brute's and Hedera's texts say what is new.
- **What nobody could end.** Nearly every fight that ran to 30 rounds had one hero left, the Tank, who shields himself every second turn and hits for 17 (one had the Mage).
  It was neither a heal nor a guard of the boss's. Two causes, both mended:
  - *Land 3's boss*: the Great Void Eye called new Tentacles for ever, and swords reach nothing else while one stands. Now they wither once a third of its health is
    gone, and it calls no more. That alone took the 95th of four bands from 22 to 29 rounds to 11 to 14 (100 journeys).
  - *Everywhere else*: `LAST` 2.0, a new key (1.0 everywhere but here): the last of the band still standing does twice the damage and takes twice the damage, from the
    next action on. A word stands over the hero ("Last one standing"), the plate's card explains it, the move cards show the doubled numbers.
- **A big one's helpers** had up to 18% more health than the same creatures in the land's plain fights. Now it is 9% at most: `RD.FOEHP2` 2.7 to 2.5 and `FOEHP3` 2.7 to 2.4,
  the days' factors up by as much, so plain fights keep their length.
- **The Feastmaster's bell** rang once in 50 journeys (4 times this morning): his room was full, and he had "had enough" before a place came free. He rings first now, and
  one Scrapper stays away. 75 bells in the next 50 journeys. (`FoesPlayedTest` found it: no dish was ever seen.)
- **Blows**: `RD.FOE1` 0.38 to 0.42, `FOE2` 0.48 to 0.5375, `FOE3` 0.5 to 0.568, and the classes' factors set again so that the five bands lie together.

## Before and after
200 journeys a band on the same seeds. The final set on other seeds (6000 on, before the bell was mended): 93.0, 95.5, 96.0, 94.5, 94.5%.

| | Tank, Warrior, Mage, Healer | Tank, Warrior, Ranger, Healer | Tank, Ranger, Mage, Healer | Warrior, Ranger, Mage, Healer | Tank, Warrior, Ranger, Mage |
|---|---|---|---|---|---|
| journeys cleared | 86.5 → 93.5% | 83.0 → 96.5% | 85.5 → 94.5% | 90.0 → 96.0% | 90.0 → 94.0% |
| mini-boss, land 1 | 8/10/11 → **5/6/7** | 9/12/14 → **6/7/8** | 9/10/12 → **6/7/8** | 8/9/11 → **5/6/7** | 8/9/10 → **5/6/8** |
| mini-boss, land 2 | 9/11/18 → **7/8/10** | 10/12/22 → **7/9/11** | 11/12/15 → **6/7/9** | 9/10/13 → **6/7/8** | 9/11/14 → **6/7/9** |
| mini-boss, land 3 | 10/12/14 → **7/8/11** | 11/13/17 → **8/10/13** | 11/13/16 → **7/8/11** | 9/11/12 → **6/7/10** | 8/11/18 → **5/7/9** |
| boss, land 1 | 10/11/12 → **8/9/10** | 9/10/11 → **7/8/9** | 10/12/13 → **8/9/10** | 9/10/11 → **7/8/8** | 8/9/10 → **7/8/9** |
| boss, land 2 | 9/10/21 → **7/8/10** | 9/11/23 → **6/8/9** | 11/19/30 → **8/10/13** | 8/9/10 → **6/7/8** | 8/9/13 → **6/7/9** |
| boss, land 3 | 11/15/30 → **8/10/12** | 11/17/30 → **8/10/12** | 10/14/30 → **8/9/11** | 8/10/12 → **6/8/9** | 9/12/30 → **7/9/11** |
| fight, land 1 | 4/5/6 → **4/5/6** | 4/5/6 → **4/5/6** | 4/5/6 → **4/5/6** | 4/4/5 → **4/5/5** | 4/4/5 → **4/4/5** |
| fight, land 2 | 5/6/7 → **5/6/7** | 6/7/8 → **6/7/8** | 5/6/7 → **6/6/7** | 5/5/6 → **5/6/7** | 5/5/6 → **5/6/7** |
| fight, land 3 | 5/7/8 → **5/7/8** | 6/7/9 → **6/7/9** | 5/7/8 → **5/7/8** | 5/5/7 → **4/5/7** | 5/6/7 → **5/6/7** |
| elite, land 1 | 5/6/7 → **5/6/8** | 5/6/7 → **5/6/8** | 5/6/8 → **6/7/8** | 4/5/6 → **4/6/7** | 4/5/6 → **5/6/7** |

- **Targets**: mini-boss 5 to 8 and boss 6 to 9 in the middle: all 30 cells. To the limit of 30: none in either run. Rate: his party 93.5%; two bands are a little over 95 (96.5, 96.0; noise 1.3).

| Tank, Warrior, Mage, Healer | segments in the middle | seconds (5.6 a segment), middle / 95th | the band loses | someone falls in | the big one: health, left when it stands alone (middle), rounds alone (middle / 95th), told blows landed + broken a fight |
|---|---|---|---|---|---|
| mini-boss, land 1 | 42 → 27 | 235/319 → **151/224** | 39 → 34% | 5 → 8% | 391, 57%, 2/6 → 220, 6%, 0/3, 0.4+0.6 |
| mini-boss, land 2 | 54 → 39 | 302/431 → **218/308** | 96 → 78% | 49 → 39% | 942, 21%, 1/5 → 426, 0%, 0/1, 2.6+1.7 |
| mini-boss, land 3 | 65 → 46 | 364/538 → **258/409** | 84 → 74% | 30 → 35% | 1175, 0%, 0/3 → 510, 0%, 0/1, 2.4+0.6 |
| boss, land 1 | 62 → 54 | 347/409 → **302/364** | 36 → 37% | 0 → 3% | 758, 68%, 4/7 → 559, 52%, 2/5, 0.9+1.8 |
| boss, land 2 | 72 → 57 | 403/521 → **319/414** | 71 → 56% | 39 → 32% | 1315, 60%, 4/17 → 897, 52%, 3/5, 3.4+2.0 |
| boss, land 3 | 98 → 77 | 549/756 → **431/599** | 84 → 67% | 43 → 31% | 2027, 0%, 0/12 → 1327, 0%, 0/7, 3.2+0.7 |

- **The price is in the blows.** A plain blow takes 33 / 36 / 42% of the Mage in lands 1 / 2 / 3 (this morning 29 / 31 / 34; the wish of Dec 22 was 28 to 33), a told one 60 / 67 / 65%, and
  a hero goes from full to down in one round in 2.7% of his party's fights (1.0; the wish: at most 2; 150 journeys). With blows 5% softer: 31 / 34 / 38%, 2.0%, and 98.0, 99.5, 94.0, 97.0, 97.0% cleared.
- A hero alone with three allies does better than before (100 journeys each): Mage 100, Tank 100, Warrior 95, Healer 98, Ranger 100% (this morning 96, 98, 77, 73, 94).

# For steps 1 and 2

## The rows for the design doc (d20 tab): step 1's, then two of step 2
| The big ones are over sooner | Claude's call of Dec 23, yours to overrule. Your first mini-boss took 14 rounds and six and a half minutes, ten of the rounds on the Brute alone. A mini-boss now has half the health it had, and a boss three quarters. Once a third of it is gone they attack twice a turn; before, only the boss did, at half. The Brute bursts after two sword hits, not three. In the simulator your four heroes need 5 or 6 rounds for a mini-boss (before: 8 or 9) and 6 or 7 for a boss (before: 9), and lose a little less health than before. | Proposed |
| The last one standing | Claude's call of Dec 23, yours to overrule. In the lands, when the others of your band are down, the one who is left hits twice as hard and is hit twice as hard, until somebody stands beside them again. Before, a Tank left alone could shield himself for twenty rounds and nobody could end the fight. | Proposed |
| The lands' big ones | Claude's call of Dec 23, yours to overrule. The new mini-bosses and bosses are over as soon as the others now. The Feastmaster rings for his dinner at once, so you meet the goblin that carries it. Once the Great Void Eye has lost a third of its health its Tentacles wither, and swords reach it. | Proposed |

## How it was checked
- `python3 tools/check_d20.py`, whole, after the last change to a rule or a fixture: 4,200 checks pass, 0 fail. It compares every fixture on file, the lands' 403 checks among them, with two worked by hand for
  the withering and the last one standing, and two for `play`'s and `play082`'s big ones.
- `SET=play082` plays fourteen of the old fixtures of `play` line for line, and its table of blows to the letter. `before` and the older sets did not move.
- Java, through my own runner and not Maven: the classes step 2 could touch, as far as I saw (300 tests over three calls, 0 failed), the regenerated logs of whole runs and journeys among them. After step 1 I ran
  nearly the whole suite: 1,071 passed and `ArchTest` failed once, because my runner's folders do not look like Maven's test folder; I stopped it when the lead took the suite over.
- Fixtures made again: `play_*`, `foes_*` (runs, journeys, hits, scenes), `run_log_foes.txt`, `run_lines_foes.txt`, `foe_takes.json` (one shown move changed: the bell).

## What the lead must know
- Files: `rules/rules_d20.py` (the set; the old one is `SET=play082`), `rules/tools/{check_d20,foes_runs_d20}.py`, `play.json` (exported), the three `play_*` fixtures and
  `rules/results/d20/play082/`, `moments.json`, `StagePlayer.half`, `Deck.told` and `foeCard`, tests, and a new measuring command: `journey pace 300 [bands] [KEY=value] [short]`.
- No table of `tables_d20.py` changes and `PARTS` has no new row: they are made on the defaults, which did not move but for the new key `LAST` at 1.0. Step 1 changed no Java rule; step 2 did (next line but one).
- `lane/x2-camera` may touch `moments.json` or `StagePlayer` too: my hunks are one new scene, the Brute's `half` lines, and `half()`.
- Step 2 adds to them: `foes.json` (model and jar), `rules/foes.py`, `Between`, `Next`, `Reach`, `Ring`, `Tricked`, `Rules.LAST`, `tricks.json`, `enemies.md` and the two generated pages beside it.
  `FoesOnStageTest` plays longer big fights than the game's, so that somebody still comes in and leaves.
- For the build log and status: the five numbers, `play082`, `journey pace` (and its `moves`), `LAST`, the withering, the bell. His journey under way takes the new numbers at its next big fight.
- **Unchecked**: everything on the screen (the Brute's scene, how his `Alerted` clip looks from the near shot, two moves over him; the word and the gesture of the last one standing, the
  Tentacles' fall, the bell as his fight opens), the seconds, and the boots (`boot_here.py`), which this lane did not run.
