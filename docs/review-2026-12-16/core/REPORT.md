# Core lane: the core loop measured (Dec 16, 2026)

Every number comes from the model or the Java simulator in `core/repo`, a copy of the repository. The command
is given beside each number, and every table is in `numbers.md`, section A to J. All runs use two fails allowed and Rng(77). The
simulated player slips on 1 turn in 10 unless a row says otherwise. My study scripts (`study.py`, `decisions.py`, `ups.py`)
wrap the model and draw nothing of their own. Their 1,000-run clear rates are 66.9 for coop and 66.6 for solo, the same as the
Java `runs 1000` to the tenth.

## The five strongest findings

1. **The 67% holds for two parties only.** I measured 26 other parties a player would try (Java `tune 1000`,
   numbers.md D). 14 of them clear under 45%:
   - the Tank with three allies: 18.2
   - the Tank and the Healer with Bear and Owl: 3.7
   - two Mages with no Tank: 4.8
   - two Healers with no Tank: 5.8

   None clears over 85%. The other 12 clear between 52.1 and 75.2.

   **The Mage carries.** Every party without her clears 42.2 or less, except the Mage-less party with two Warriors (57.8).

   **The Tank is carried.** Alone he clears 18.2. Taking him out of coop and putting the Bear in his seat *raises* the
   clear rate to 71.5.

   **A fourth friend makes the run harder.** Three heroes with the Bear clear 59.8 to 75.2, and two of those four parties
   beat coop's 66.9. The cause is that enemies grow with each *hero* (COOP_HP, COOP_DMG), while an ally adds nothing to
   them.

2. **The difficulty runs backwards.** The run's hardest fight comes first, and its last act is nearly safe.

   | | act 1 boss | act 3 boss | act 3 normal fights |
   |---|---|---|---|
   | coop, won as met | 81.4% | 98.2% | 98.4% |
   | solo, won as met | 72.5% | 94.1% | 98.0% |

   Where coop's lost fights happen:
   - act 1 or act 2 normal fights: 60%
   - the act 1 boss: 20%
   - the final boss: 1.2%

   Of 1,000 coop runs, 6 ended at stage 27. Solo's single most common end is a loss at stage 9 (9.6% of runs).

   Source: study.py, numbers.md E.

3. **The decisive defence is automatic.** The sidestep fires 0.1 to 2.2 times a fight in coop and 0.5 to 4.1 in solo, and
   nobody chooses it. Turning it off costs more than anything else I switched off (numbers.md G):

   | Switched off | coop | solo |
   |---|---|---|
   | sidesteps (AGI_PER_SIDE=0) | 42.8 (−24.1) | 25.6 (−41.0) |
   | all class powers (POWER_USES=0) | 51.1 (−15.8) | 64.3 (−2.3) |
   | Step In | 57.1 (−9.8) | |
   | Vigil | 59.6 (−7.3) | |
   | the Luck crit face | 59.2 (−7.7) | 56.1 (−10.5) |
   | Afterglow | 61.1 (−5.8) | 56.2 (−10.4) |
   | Payback | 61.7 (−5.2) | |
   | Daybreak | 64.0 (−2.9) | |
   | Grit | 64.4 (−2.5) | |
   | Draw Deep | 65.9 (−1.0) | 64.3 (−2.3) |

   The two parts that carry the run, the sidestep and the reactions, are the ones the player never decides. The three
   powers the player does decide (Grit, Draw Deep, Daybreak) are each worth 1 to 3 points.

4. **By act 3, the party's die has almost no bad faces left** (study.py, numbers.md E):
   - **Back rank.** The Mage and the Healer never miss, because a spell grazes at worst. The Mage's grazes fall from
     23% of her readings in act 1 to 13% in act 3.
   - **Front rank.** The Warrior misses 8.4% in act 1 and 2.3% in act 3. His crits climb from 15.6% to 34.2%, so 92% of
     his readings in act 3 are a hit or a crit.
   - **Two dice for the party.** It rolls with advantage on 12% of its moves in act 1 and 27% in act 3 (solo, with the
     Wolf's pack: 39 to 40%). It almost never rolls with disadvantage (0.1 to 1%).
   - **Two dice for the enemies.** They roll with disadvantage on 34 to 39% of their moves in coop: Guard, Step In,
     and arrows loosed from the front rank.

   The longest run of failed attacks one hero meets in a whole run is 3 at the median and 4 at the 90th percentile. A failed
   attack here is a miss or a graze. The honest d20 holds, since no attacker's stat moves a hit, but the stacked reasons
   for two dice and the Luck crit faces have taken most of the tension out of the die by act 3.

5. **A turn narrows to one move per class per act.** Shares of each class's actions (numbers.md E):
   - **Healer, act 3:** Smite 52%, Mend 0%. In act 2 she Mends on 3% of her turns.
   - **Mage, act 3:** Black Hole 36%.
   - **Warrior:** Heavy Blow 41 to 49% in every act.
   - **Tank, act 1:** Shield Bash 43%.
   - **Allies, act 3:** Wolf's Rend 83%, Owl's Gust 71%.

   Guard falls from 17% of the Tank's turns in act 1 to 4% in act 3, and is 0 to 2% for everyone else by act 3. A Strike is
   10 to 23% of turns, but the simulated player *chooses* a Strike on only 5.2% of turns (decisions.py). The rest are its
   slips.

   **Mana starvation is not a problem.** The Mage could pay for no skill on 0.1 to 0.9% of her turns and the Healer on 0 to
   1.1%. The one exception is the Warrior: 15.1% of his turns in act 1 and 12.6% in act 2. Angel's warning about a
   starved class therefore applies to the Warrior, not the Mage.

## Answers to the seven questions

**1. Length.**

Fight length as met, coop / solo, from study.py:

| Kind of stage | Rounds (mean) | Rounds (median / 90th pct) | Minutes |
|---|---|---|---|
| Normal | 3.4 to 4.1 / 3.3 to 3.8 | 4 / 6 (coop), 3 / 5 (solo) | 2.2 to 2.8 |
| Mini-boss | 4.8 to 6.1 / 5.3 to 6.3 | 5 / 7 | 3.2 to 4.0 |
| Boss | 6.2 to 8.9 / 7.6 to 10.6 | 7 / 11 (coop), 9 / 13 (solo) | 4.2 to 6.2 |

Fights get **shorter** from act 1 to act 3. The act 1 boss is the longest fight of the run.

Whole runs:
- **A cleared run** is 28.5 fights, retries included, and 111 minutes in the model's clock. Fights are 75% of that in
  coop and 72% in solo. The rest is camps (11.6 a run in coop), breathers, doors and level-ups.
- **Any run** is 24.3 fights in coop and 25.1 in solo.
- **The model's clock is assumed.** It counts 10 s for every party action, choosing included. Java `pace 200` counts
  only what plays on screen: a normal fight is 57 s, a boss 113 s, and a whole run's fights add up to 31 min. So
  between 79 and 81 minutes of the model's 111 are the assumed time for choosing, camps and doors.

**2. A turn.** The shares are in finding 5. Mana starvation by act, for the Warrior: 15.1, 12.6 and 2.8%; for everyone
else 0 to 1.1%. The Signature is ready on 18 to 35% of turns and taken on 14 to 16% of actions. Potions are drunk on 0.03 to 0.11
of turns.

**3. The die.** Miss, graze, hit and crit by class and act are in numbers.md E. Enemies hitting coop:
- The Trork Warrior and the Wolf hit or crit 57 to 64% of the time.
- The undead and the Chieftain hit or crit 33 to 45%.
- Against solo, the same enemies hit far more often (49 to 84%; the witch lowest, the Trork Warrior highest), because the Bear and the allies have less Armour and the
  party Guards less.

The longest streak of failed rolls is in finding 4.

How often the rest fires:
- **Flips.** A flip is taken on 0.06 to 0.24 of a hero's attacks, and 0.8 to 4.3 a fight in coop. By the model's own rule
  a flip is taken only when it changes the result (FLIP_GAIN or a kill), so every flip taken changes an outcome.
- **Reactions, a fight in coop:**
  - Step In: 0.8 to 4.0
  - Payback: 0.4 to 2.1
  - Afterglow: 0.9 to 2.2
  - Vigil: 0.3 to 2.4
- **Powers, a fight:**
  - Onrush: 0.5 to 1.8
  - Grit: 0.4 to 1.4
  - Draw Deep: 0.2 to 0.9
  - Daybreak: 0.1 to 0.5

Advantage and disadvantage are in finding 4.

**4. Where runs are lost.**
- **By stage.** The tallies by stage, kind and act are in finding 2 and numbers.md E. Runs ending at each boss, out of
  1,000:

  | | stage 9 | stage 18 | stage 27 |
  |---|---|---|---|
  | coop | 59 | 16 | 6 |
  | solo | 96 | 39 | 21 |

- **What felled the last hero.** In coop: the Skeleton Archer 23.5%, the Trork Chieftain 20.6%, the Trork Warrior 16.2%.
  In solo: the Chieftain 42.8%. The archer is present in more lost fights than any other enemy (19.1%).
- **How fights are lost.** 99.7% of losses are wipes; 0.3% hit the round cap.
- **The fails allowed are the difficulty dial** (Java `runs 1000`):

  | Fails allowed | coop clears | solo clears |
  |---|---|---|
  | 1 | 34.4 | 34.8 |
  | 2 | 66.9 | 66.6 |
  | 3 | 85.0 | 85.4 |

  49% of coop's cleared runs used their one retry.
- **Play quality and enemy damage also move it.** Java `tiers`:
  - No slips: 84.2. A slip on 1 turn in 5: 44.8.
  - Each tier adds 3% to enemy damage and costs 7 to 10 points.

**5. Parties.** In finding 1. The Tank's three-ally party sits at 18.2, and the two-hero parties span 3.7 to 66.6.

**6. Upgrades** (ups.py at 120 runs a row, standard error about 4.3 points; numbers.md I).
- **Which get picked.** The simulated player takes the first in a fixed order, so it picks the same few:
  - Thick Skin (Tank) 46% of his ranks, Greater Mend 45%, Kindle 41%, Wide Swing 40%.
  - Shield Slam 1%. Keen Edge, Holy Bolt, Frostbite, Arcane Bolt, Long Dawn and Challenge 0%.
- **Builds hardly differ.** Two cleared runs of one class share 71 to 92% of their upgrade ranks. The Tank ends a run in
  only 5 distinct builds out of 80. A player who picks at random gets about 60 distinct builds in 68 per class, with an
  overlap of 0.39 to 0.43, and clears 56.7 against the fixed order's 66.7. So the pick is worth about 10 points: a real choice.
- **Never worth a pick.** Moving one upgrade to the front changed the clear rate by about 10 points only for:
  - Frostbite: 55.0 (−11.7)
  - Arcane Bolt: 59.2
  - Iron Will: 59.2
  - Thick Skin for the Warrior: 76.7 (+10.0)
  - Second Wind: 70.8

  The rest is within noise. All need 1,000 runs.
- **Subclass prices.** Not re-measured tonight; the draft's 1,000-run table is in numbers.md J. Every single subclass
  lands within ±5. Together, the four guarding or burning subclasses clear 78.9 against 66.9 for the other four. So the
  **Crusader (+4.9) and the Warden (+2.5)** are priced too cheap once beside each other and the upgrades. The **Ice Mage
  (−2.5, −2.3)** is the one priced too dear.

**7. Decisions** (decisions.py, coop, 200 runs).
- **Options.** A turn offers 4.46 distinct actions, and 4.24 of them have some value.
- **Close calls.** On 20.5% of turns the second-best action is worth 90% or more of the best, and on 43.4% it is worth 75%
  or more. On 21.6% it is under half: the choice is obvious.
- **Playing the second-best matters.** Every turn: 2.7% cleared. On 30% of turns: 45.7%.
- **An estimate of real choices.** Count the turns where the second-best is within 75% of the best. A normal fight then
  holds about 1.5 real choices for each player of four (13.6 party actions × 0.434 / 4). A boss holds about 3.
- **What the simulator cannot tell:**
  - whether a human sees those close calls as choices;
  - target choice, since my count groups options by action, not by target;
  - the weight of reading the enemies' shown moves;
  - how long a human takes to choose. The 10 s an action is a guess, and the on-screen time is a third of the model's clock.

## Beside other games

| Measure | FragmentRPG | Other games | Source |
|---|---|---|---|
| Run length | about 111 min in the model's clock; 31 min of fights on screen | Slay the Spire: 31 to 43 min a winning run, by character (20 wins each); Darkest Dungeon II: "about an hour" an expedition; Slay the Spire and Into the Breach: about an hour a session | slaythespire.info; gamepressure.com; medium.com (SOURCES.md) |
| Fight length | 4 rounds median (normal), 7 to 9 (boss) | 5e: a Medium encounter is about 3 rounds (Easy 2.1, Deadly 4.5); a big multi-phase fight 6 to 9 rounds | tomedunn.github.io; slyflourish.com |
| Hit chance | heroes hit or crit 66 to 92% of readings; the back rank never misses | 5e assumes 65% at things a character is good at | rpgbot.net |
| Win rate | 66.9 / 66.6 at base | Slay the Spire: 9% average at A0 in StS1, 16% in StS2 | design REPORT.md (megacrit.com) |

## The weakest points, strongest evidence first (fixes in SPEC.md)

1. **Party scaling counts heroes, not seats.** 14 of 26 parties clear under 45%, and a fourth player lowers the odds.
2. **The difficulty is backwards.** The act 1 boss is hardest, and act 3 clears 94 to 99%.
3. **The automatic sidestep carries the run.** It is worth 24 to 41 points, while the decided powers are worth 1 to 3 each.
4. **The die is spent by act 3.** The back rank never misses, the Warrior lands 92%, the party rolls advantage 27 to 40%
   and almost never disadvantage.
5. **Turns narrow to one move per class.** The Healer stops mending (0% in act 3), and Guard dies out after act 1.
6. **The Warrior starves for mana** in acts 1 and 2 (12.6 to 15.1% of his turns). The Mage does not.
7. **Upgrade picks are a fixed order.** Builds repeat (the Tank: 5 builds in 80 runs). Frostbite and Arcane Bolt look
   like dead picks, and Thick Skin like a must-pick.
8. **The run's minutes rest on a guess.** 10 s a party action gives 111 min, while what plays on screen is 31 min.

## Assumptions I made with nobody to ask
- **The parties for question 5.**
  - One hero: Bear, Wolf and Owl.
  - Two heroes: Bear and Owl.
  - Three heroes: Bear.
  - "Doubled": one class twice in place of another.
- **"A failed roll":** an attack whose best reading over its targets was a miss or a graze. A frozen action counts as
  neither.
- **"Second best":** the best option that is a different action, not the same skill on another target.
- **Test code edited.** I edited the copy's test file `Parties.java` only; the original is kept as `core/Parties.java.orig`.
  The model was not edited.
