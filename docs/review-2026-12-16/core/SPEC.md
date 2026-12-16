# Core lane: what to build, in order

Every item gets the same checks:
- **Order of work.** The design doc comes first, then the model (`rules/rules_d20.py`, with a key in `D`), then
  `tools/check_d20.py`, then the Java rules (the `change-rule` skill).
- **Measurements.** Numbers are measured at 1,000 runs for coop and solo and for the 26 parties in numbers.md D. The
  Java Sim's `Parties.java` in my copy already holds them: copy them into the repository's test file.
- **Rule of thumb.** A difference under 3 points is noise at 1,000 runs.
- **Sizes.** S = a key and a retune (an evening). M = a new rule in the model and in Java, with tests (a day or two).
  L = new content or a new screen.

---

## 1. Seats, not heroes, set the enemies' strength (M)

**Why.** Finding 1:
- 14 of 26 parties clear under 45%.
- Three heroes with the Bear clear 59.8 to 75.2, and two of them beat coop's 66.9. So a fourth friend lowers the odds.
- The Tank alone with three allies clears 18.2.

Enemies grow by `COOP_HP` and `COOP_DMG` for each *hero* after the first (`rules_v0.foe`). An ally adds nothing to them, and
a hero's class is not counted.

**The rule as it would read.** "Enemies grow with the party's seats. Each seat adds its own step: a hero its class's
step, an ally the ally step. A party of four allies' worth is the base."

**Keys.**

| Key | Meaning | Start |
|---|---|---|
| `SEAT_STEP` | the step for each seat's weight after the first | 0.223, today's `COOP_DMG` for styles, so coop moves least |
| `SEAT_W.Tank` | the Tank's weight | 0.7 |
| `SEAT_W.Warrior` | the Warrior's weight | 1.0 |
| `SEAT_W.Mage` | the Mage's weight | 1.3 |
| `SEAT_W.Healer` | the Healer's weight | 1.0 |
| `SEAT_W.ally` | each ally's weight | 0.5 |

The class weights follow each class's lift in numbers.md D. Then fit them in one pass: least squares of
(clear − 67)² over the 26 parties, with the change in coop and solo held as a second objective. This is the
Hearthstone study's "minimal change" result, quoted in the design lane's REPORT.

**The front rank.** Two parties need more than numbers: two Mages, or two Healers, with no Tank clear 4.8 and 5.8. A
second rule: `FRONT_STAND=1`. A party with no front-rank member puts its sturdiest member in the front rank at the run's
start, and that member gets `FRONT_ARMOUR` (+2) while it stands there.

**Measure.**
- Clear rate for all 26 parties. The target is all within 50 to 80, with coop and solo at 67 ± 2.
- How much a fourth player adds: three heroes with the Bear against four heroes. It should be about zero or slightly
  negative, never +5.

**Screen.** None in fights. The road's party screen could show the enemies' step ("the Dungeon reads a party of 3.6").

**Risks.**
- The weights encode one simulated player's play of each class.
- A human Healer may be worth more than the simulated player makes her.
- Re-fit the weights after every class change. A seat weight is a number the player never sees, so it is safe to move.

---

## 2. Turn the difficulty the right way round (S)

**Why.** Finding 2:
- The act 1 boss is won 81.4% (coop) and 72.5% (solo) as met.
- Act 3's boss is won 98.2 and 94.1%, and its normal fights about 98%.
- Of 1,000 coop runs, 6 end at the last boss.

**The rule as it would read.** Unchanged in kind: enemies gain more each act, and the first boss is gentler.

**Keys.**

| Key | Now | Start |
|---|---|---|
| `ACT_HP` | 0.2 | 0.3 |
| `ACT_DMG` | 0.0 | 0.04 |
| `BOSS1` (new: a factor on the act 1 boss's damage) | | 0.88 |

ACT_HP 0.35 with ACT_DMG 0.08 together overshoot: coop 38.2, solo 27.3, act 2 clears about 54 (Java `tune 1000 coop solo
"ACT_HP=0.35" "ACT_DMG=0.08"`). So step in quarters from there.

**Measure.** Won-as-met by act and kind (`study.py`, its first table).

| Fight | Target |
|---|---|
| act 1 boss | about 88 |
| act 2 boss | about 88 |
| act 3 boss | about 82 to 85 |
| normal fights | 94 to 97 in every act |

Also the stage where runs end: no single stage above 6% of runs, where solo's stage 9 is at 9.6% today.

**Screen.** None.

**Risks.**
- Losses move later, so a lost run costs more minutes. Its median length rises. Measure "minutes played in lost runs".
- Pair this item with item 8 (shorter runs).

---

## 3. A defence the player chooses, beside the sidestep (M)

**Why.** Finding 3:
- With no sidestep, coop clears 42.8 and solo 25.6, a cost of 24 and 41 points. It is the most valuable rule in the game,
  and it fires by itself.
- The decided powers Grit, Draw Deep and Daybreak are worth 1 to 3 points each.
- Guard falls to 0 to 4% of turns after act 1.

**The rule as it would read.** "Sidesteps come more slowly (one a rest for every 8 points of Agility). Guard now also
keeps a sidestep ready: the first blow on a guarding member that would take a third of its health grazes, as a sidestep
does, and costs no sidestep."

**Keys.**

| Key | Now | Start |
|---|---|---|
| `AGI_PER_SIDE` | 5 | 8 |
| `GUARD_SIDE` (new) | | 1 |

Retune the enemies' damage back to 67 for coop and solo (Java `tune`).

**Measure.**
- Guard's share of turns by act. The target is 8 to 15% in every act, not 17% falling to 2%.
- What turning each off costs. The target is that no automatic rule is worth more than twice the best decided one.
- Clear rates, and the 26 parties.

**Screen.** Guard's icon shows the ready sidestep, a small mark that exists already for sidesteps. The tooltip changes.

**Risks.**
- A Guard worth too much makes fights slow. Watch the rounds per fight. A boss at the 90th percentile should not pass
  13 rounds.
- The simulated player's Guard sum (`choose_action`, its `consider(..., "guard")`) must learn the new worth.
  Otherwise the measure understates it.

---

## 4. Keep the die tense in act 3 (M)

**Why.** Finding 4:
- In act 3 the Warrior's readings are 92% hit or crit, with 34% crits.
- The back rank never misses.
- The party rolls with advantage on 27 to 40% of its moves and with disadvantage on under 1%.

The honest d20 stays: no attacker's stat raises a hit. The change is to the defenders' numbers and to how reasons for
two dice stack.

**The rule as it would read.**
- "Each act after the first, every enemy has one more Armour and one more Ward."
- "Luck lowers the crit face by at most two."
- "A creature that shows a Brace in its intent removes one reason for advantage against it this round": an enemy's
  counter to the pack and the wild swings. It also reads a turn ahead, which keeps Angel's call.

**Keys.**

| Key | Now | Start |
|---|---|---|
| `ACT_ARMOUR` (new) | | 1 |
| `ACT_WARD` (new) | | 1 |
| `CRIT_FACES` | 3 | 2 |
| `BRACE` (new: an enemy intent, one in six of a front-rank enemy's moves from act 2) | | |

**Measure.** The die table by class and act.

| | Target |
|---|---|
| a hero's hit + crit in act 3 | 70 to 80% |
| crit share | at most 20% |
| the back rank's graze share | 20 to 30% in every act |

Also: the longest fail streak a run, keeping today's median 3 and 90th percentile 4 or at most 5. Then the clear rates.

**Screen.**
- The enemy's Armour and Ward plate shows the new number (it is already shown).
- Brace needs an intent icon: one picture.

**Risks.**
- Turning the Luck crit face off cost 7.7 and 10.5 points. Taking one face away will cost about 3 to 4, so retune.
- Longer fights in act 3 offset item 2's gentler start. Measure both together.

---

## 5. Make every move earn its place each act (M)

**Why.** Finding 5:
- The Healer's Mend is 0% of her turns in act 3, with Smite at 52%.
- Heavy Blow is 41 to 49% of the Warrior's turns.
- The Wolf's Rend is 83% and the Owl's Gust 71% in act 3.
- A turn offers 4.24 options with value, yet one move dominates.

**The rule as it would read (proposals, each behind its own key).**
- **Healer.** "Smite costs more each time she casts it in a fight": `SMITE_RAMP`, +2 mana a cast. Her Mend also reads
  the die: on 15 or more it cleanses a status (`MEND_RIDER=15`). This gives the heal a reason in act 3, where her allies
  are rarely low.
- **Act 3 enemies.** Each shows at least one move a turn ahead that is worth guarding or healing against: a charged blow
  (`CHARGE=1`, an intent that does `CHARGE_DMG` 1.8×). This uses the shown-intent rule already in the game.
- **Warrior.** Heavy Blow's cost +1 for each use in a row (`HEAVY_RAMP=1`).

**Measure.**
- For each class and act, the share of its top move. The target is at most 40%.
- The entropy of its action shares.
- Decisions: the share of turns whose second-best is within 75% of the best. Today 43.4%; target 45 to 55%.
- Clear rates.

**Screen.**
- A ramping cost shows on the skill's key as a small "+2".
- A charged intent needs a stronger intent icon.

**Risks.**
- Ramps punish a player who found a good move. Keep each small, and reset it each fight.
- The model's player may adapt better than a human. Look at the shares, not only the clear rate.

---

## 6. The Warrior must not starve (S)

**Why.** The Warrior could pay for no skill on 15.1% of his turns in act 1 and 12.6% in act 2. The Mage: 0.1 to 0.9%.
Angel's call: no class may feel starved.

**Keys.** Either:
- a class's Strike Flow (`STRIKE_FLOW.Warrior`, start 1.5, against 1.0 for all today), or
- Heavy Blow's cost −1.

Try both, one at a time.

**Measure.**
- The Warrior's starved share. The target is under 5% in every act.
- His Strike share should fall from 19 to 23% toward 12%.
- Clear rates: the step's worth will need a small enemy retune.

**Screen.** None. **Risks.** Small. It may push Heavy Blow's dominance higher, so pair it with item 5.

---

## 7. Upgrades the player chooses, and an honest pick in the simulator (M)

**Why.**
- The simulated player picks by a fixed order. Two runs of the Tank share 92% of their upgrade ranks, in 5 builds out of 80.
- A random picker clears 56.7 against 66.7, so the pick matters.
- Moving Frostbite first costs 11.7 points (55.0). Arcane Bolt and Iron Will first give 59.2. Warrior's Thick Skin first
  gives 76.7. All at 120 runs: confirm at 1,000.

**The rule as it would read.** Unchanged for the player: three offered, take one. In the model, the simulated player
picks by worth. A table of each upgrade's measured lift (`UP_WORTH`, written by a tool), with noise: take the best of the
three by `UP_WORTH` plus a normal draw of sd `UP_NOISE` (start 3 points). This copies a human who mostly picks well.

**Keys and retune.**

| Upgrade | Now | Start |
|---|---|---|
| Frostbite | +15% a rank | +20% a rank, and its Chill +1 turn from rank II |
| Arcane Bolt | Strike +20% | Strike +25%, and its mana at rank II, not III |
| Thick Skin (Warrior) | 5% a rank | 4% a rank |
| Shield Slam | +15% | +20%, with blunt riders (taken 1%) |

**Measure.** For each upgrade:
- pick rate when offered;
- win rate in runs that took it (the design lane's B.1 metrics);
- final-build overlap between two runs: today 0.71 to 0.92, target 0.5 to 0.6;
- clear rate with the value picker at 67.

Also re-run `tools/subclasses_d20.py upgrades 1000` with whole parties of subclasses. Price the Crusader and the Warden
up: the Crusader's cover +1 Armour only while he stands, and the Warden gives up Grit and one Step In a round. Price the
Ice Mage down: she keeps Fireball and gives up Frost Bolt's level 1 only.

**Screen.** The upgrade offer at even levels is already planned in the draft.

**Risks.**
- A value-picker shows the ceiling, not a human's play. Keep the random picker's row in every table as the floor.

---

## 8. Measure and cut the run's real minutes (S)

**Why.**
- The model counts 111 minutes for a cleared run, at 10 s for every party action (`SEC_PARTY_ACTION`).
- The stage plays 31 minutes of fights (Java `pace 200`).
- Other games: a Slay the Spire win takes 31 to 43 min, and a Darkest Dungeon II expedition about an hour.

**What to do.**
1. Time one of Angel's real runs, or a fight, from the plugin's trace. Set `SEC_PARTY_ACTION` and `MIN_CAMP` from it.
2. If the measured run is over 90 minutes, add `RUN_SHORT=1`: 7 stages an act, by dropping the 3rd and 7th normal
   fights and their events (21 stages). Retune to 67.

**Measure.**
- Minutes of a cleared run, and of a lost run.
- Fights a run. Today: 28.5 with retries, cleared.
- The share of time in fights. Today: 72 to 75% by the model's clock.

**Screen.** None. **Risks.** Fewer fights mean fewer levels: check that the level curve (`plan()`) still reaches the
act 3 skills.

---

## 9. Keep the fails allowed visible as the difficulty (S)

**Why.**
- One fail allowed: 34.4. Two: 66.9. Three: 85.0.
- 49% of cleared coop runs used their retry.
- Each difficulty tier costs 7 to 10 points.

The retry is the biggest single number in the game, and the player should see it.

**The rule as it would read.** The run's checkpoints are shown on the road as "2 retries left". The tiers trade a
retry for a reward before they add enemy damage.

**Keys.** `FAILS` per tier: tier 0 = 3, tier 1 = 2, tier 2 = 2 with +3% enemy damage, and so on.

**Measure.** Clear rate by tier. Target a ladder near 85 / 67 / 55 / 45 / 35.

**Screen.** A count of retries on the road. **Risks.** None in the rules.

---

## Order

1. Items 1 and 2 together (S/M): they set every later measurement.
2. Item 6 (S).
3. Item 3 (M).
4. Item 4 (M).
5. Item 5 (M).
6. Item 7 (M), with the subclass prices.
7. Item 8, once a real run is timed.
8. Item 9 whenever the road screen is touched.

After each, re-run in a background job:
- Java `tune 1000` for the 28 parties;
- `study.py` coop and solo;
- `decisions.py coop 200 best`.
