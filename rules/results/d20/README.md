# The d20 rules in the simulator: the rules as taken, with the bar's four skills and styles (2026-12-13)

Each file is what `rules_d20.py` printed for one command, run from `rules/` with Python 3.13. Angel took what the
model plays as the game's rules on Dec 11; on Dec 12 he picked way B of his ladder for the die, and that night made a
fifth skill a pick (a hero carries four beside its Strike); on Dec 13 he took styles with four calls; the Java rules
(`dev.fragment.rpg.rules`, `dev.fragment.rpg.d20` until 0.1.34) are held to these files: its `TablesTest` plays `runs.txt`, `runs_nh.txt`, `met.txt`,
`fights.txt` and the two tier tables and must print the same characters, and its `TraceTest` the 50 fight logs
below. So a file here changes only together with the model, and the Java tests then say whether the port still
follows. `parts.txt` and the folders `core/`, `slice1/`, `slice2/`, `slice3/` and `slice4/` are the model's alone: their
switches have no twin in Java. `lets_go.txt` is the Java simulator's (below).
v0.3's tables, one folder up, went with the old Java rules in 0.1.34 (the git history before it has them). Four earlier states keep their tables and their own README,
and the model still plays each roll for roll: `core/` (step 2, the core alone: `SET=core`), `slice1/` (Angel's three
calls, class powers and creature tricks: `SET=slice1`) and `slice2/` (the rules as he took them on Dec 11, with
sidesteps and the first reactions, which the Java rules were first ported to: `SET=slice2`; his ladder as it was
measured that evening is there, `slice2/ladder.txt`) and `slice3/` (Dec 12 with his ladder, way B, and the Onrush
declared first, before the bar's four skills: `SET=slice3`; it has the tuning of Dec 12) and `slice4/` (Dec 13 with the
bar's four skills, before styles: `SET=slice4`).

New in the model since `slice4/` (Dec 13, evening): **styles, taken** with Angel's four calls (the d20 tab, "Your calls
on styles, as taken"): `STYLES=1`; two dice against the Berserker only while he is under half his health
(`BERSERK_BOTH=0.5`); the Ice Mage's 13 to 15 also chill (`ICE_FROM=13`, `ICE_TO=15`); each hit on the Juggernaut is
an Armour for the fight, three at the most (`JUG_ARMOUR=1`). Styles lift heroes and not allies, so the step for each
hero after the first is retuned from 20% to 22.3% (`COOP_DMG=0.223`, on 1,000 runs a value). The Java rules play
them since 0.1.50, equal to the model on every file here, the 50 fight logs, the run lines and the run log (which
changed: every party of four heroes meets enemies that hit harder). `SET=slice4` plays the rules before
(`runs 60`, `fights 200` and `trace 1` were compared with the committed model, character for character).

| Two fails allowed, 1,000 runs | four heroes | a hero with three allies | four heroes, no healer | a hero, no healer |
| --- | --- | --- | --- | --- |
| before styles (`slice4/`) | 65.1 | 65.4 | 56.3 | 61.6 |
| styles, as taken, retuned | 66.9 | 66.6 | 66.1 | 62.5 |

What moved (`met.txt` against `slice4/met.txt`): for four heroes act 1 is harder, since the step is raised for the
whole run and styles come only in act 2 (act 1's boss won 81.4% of the times it is met, 84.2% before; its normal
fights 97.0, 97.4), and acts 2 and 3 are easier (act 2's boss 95.2, 92.7; act 3's normal fights 98.4, 98.0). A full
run takes 111.2 minutes (113.9). Four heroes without a healer, a second Warrior in her place, gain most (66.1, from
56.3): each Warrior takes a style, and two Crusaders cover each other in the front rank. So a healer is worth under a
point to four heroes now (66.9 against 66.1; 8.8 before). `parts.txt`, 500 runs a row: no styles at the new step, 60.0 and 66.8;
the rules before styles, 64.8 and 66.8; the three first drafts in place of the calls, 69.2 and 67.2 (inside a row's
noise of the tuned row's 67.8 and 66.2: a style taken late in a run weighs less than one worn from the start, where
the drafts were measured).

The fixtures beside the tables, in `rules/traces/d20/` (made from the repository's root):

| File | Command |
|---|---|
| `trace_NNN.txt`, N from 1 to 50 | `python3 rules/rules_d20.py trace N` (from `rules/`: `for i in $(seq 1 50); do python3 rules_d20.py trace $i > traces/d20/trace_$(printf %03d $i).txt; done`) |
| `run_lines.txt` | `python3 rules/tools/run_lines_d20.py 300`: one line a run for each of the four parties |
| `run_lines_cards.txt` | `python3 rules/tools/run_lines_d20.py 300 SET=play070`: the same under the set the game plays (the cards, enemies 2% harder) |
| `run_lines_lone.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 parties=Tank/Bear+Wolf+Owl,Tank/Bear+Bear+Owl,Warrior/Wolf+Wolf+Owl,Healer/Bear+Wolf+Owl,Healer/Bear+Bear+Owl`: a hero alone under the set that plays, where its weight is under 1 (SEAT_LONE, SEAT_HP_LOW); `parties=` names parties written out as the Java simulator writes them |
| `run_log_elements.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 ELEMENTS=1 REACT=1 seeds=1,2,3`: the set that plays with the elements, a coop and a solo run on each seed, roll by roll (Java: `Sim runlog-set play ELEMENTS=1 REACT=1 seeds=1,2,3`) |
| `run_lines_elements.txt` | `python3 rules/tools/run_lines_d20.py 300 SET=play070 ELEMENTS=1 REACT=1` |
| `run_log_balance.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 SEATS=1 FRONT_STAND=1 BOSS1=0.88 GUARD_SIDE=1 STRIKE_FLOW_BY.Warrior=1.5 seeds=1`: the balance keys at their starting values, before any tuning |
| `run_lines_balance.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070` with the same keys |
| `run_log_ranger.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 RANGER=1 seeds=1,2 parties=Ranger/Bear+Wolf+Owl,Tank+Warrior+Ranger+Healer`: the Ranger behind her key, roll by roll, with every Steady, Kill Draw, Follow Shot and Quarry, and since C5 (Dec 17) her own cards' offers, paints and evolutions (until C6 Java does not deal her cards, and `TablesTest` fails on this and the next) (Java: `Sim runlog-set play RANGER=1 seeds=1,2 Ranger/Bear+Wolf+Owl Tank+Warrior+Ranger+Healer`) |
| `run_lines_ranger.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 RANGER=1 parties=Ranger/Bear+Wolf+Owl,Tank+Warrior+Ranger+Healer` |
| `run_log_bosses.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 OMEN=1 BLOAT=3 EARTHSPLIT=1 CHIEF_WILD=2 NUMB_ANY=1 AURA=2 seeds=1,2`: enemies that ask for an answer (B1, B3), roll by roll, the keys that are to ship and the witch's told Chant (its only line-for-line hold): Omens that land and break (pips and a Stagger), Bursts broken by hits, Earthsplitters, Chants (Java: `Sim runlog-set play OMEN=1 BLOAT=3 EARTHSPLIT=1 CHIEF_WILD=2 NUMB_ANY=1 AURA=2 seeds=1,2`) |
| `run_lines_bosses.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 OMEN=1 BLOAT=3 EARTHSPLIT=1 CHIEF_WILD=2 NUMB_ANY=1` |
| `run_log_skald.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 SKALD=1 seeds=1,2 parties=Skald/Bear+Wolf+Owl,Tank+Warrior+Skald+Healer`: the Skald behind her key, roll by roll, with every Refrain, War Chant, Tempo, Anthem and Encore; since S3 (Dec 17) her second rule: a Verse rolls a failed roll again, her hits feed the pool, War Chant's 3, her Strike a spell, and S3's simulated player; since S4 (Dec 17) Jeer at level 1 and War Chant at 3 (War Chant let go at 9), Jeer 1.4, Dirge 1.0, a Verse answers a miss first (`REFRAIN_GRAZE` 1: a roll that only grazes only while her pool is full) and the player's price under that rule (`SET=skald1` added to the same command plays S1's file roll for roll) (Java: `Sim runlog-set play SKALD=1 seeds=1,2 Skald/Bear+Wolf+Owl Tank+Warrior+Skald+Healer`) |
| `run_lines_skald.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 SKALD=1 parties=Skald/Bear+Wolf+Owl,Tank+Warrior+Skald+Healer` (S3's rules since Dec 17; S4's since the same day) |
| `run_log_econ.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 GOLD=1 DOORS=2 seeds=1,2`: the run's economy behind its keys (E1, Dec 17; made again at E2's Step 0, Dec 17: a pay is the party's, split among its heroes, PAY_SPLIT 1 and pays 12, 24, 36, 48; `PAY_SPLIT=0 PAY_ELITE=25 PAY_MINI=30 PAY_BOSS=50` plays E1's file roll for roll), roll by roll: each deal of doors and the door taken, each room with no fight (a trap's check, a shrine, a trader on the road), each room's pay, each visit to the trader and each card reroll. The model's alone until a Java step ports gold and the doors |
| `run_lines_econ.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 GOLD=1 DOORS=2 parties=coop,solo` (the potions column counts potions bought, free or paid; made again at E2's Step 0, as the row above) |
| `run_log_events.txt` | `python3 rules/tools/run_log_set_d20.py SET=play070 GOLD=1 DOORS=2 EVENTS=1 seeds=1,2`: events on the road behind their key (E2, Dec 17), roll by roll: each event met, the answer taken, the roller, the helper and the help die, a flip, the degree and what it did (one line, `the road:`), and the next fight's words played there (a creature that joins, an elite, an ambush, `starts with` lines). The model's alone until a Java step ports the events (`rules/content/events.json`) |
| `run_lines_events.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 GOLD=1 DOORS=2 EVENTS=1 parties=coop,solo` |
| `run_log_foes.txt` | `python3 rules/tools/run_log_foes_d20.py`: every room of the enemies of three lands (`FOES=2`, Dec 22) played whole from full health, four heroes and one with allies, roll by roll, and what each trick did, counted (Java: `Sim foes play seeds=1`) |
| `run_lines_foes.txt` | `python3 rules/tools/run_lines_d20.py 100 SET=play070 FOES=2 parties=coop,solo` |
| `run_log.txt` | `python3 rules/tools/run_log_d20.py 1`: one whole run of each party, fight by fight and roll by roll |
| `run_log_journey.txt` | `python3 rules/tools/run_log_journey_d20.py SET=play070 seeds=1-50`: fifty whole journeys on foot (`ROAD=2`, the set the game plays), four heroes, a line a step: what is in sight, how it was met, each fight's outcome, forks, places, events, each hero's night, picks and pay (Java: `Sim journey log seeds=1-50`; its `JourneyTest` holds it line for line). Written again on Dec 22: the numbers of Dec 21's last evening (pays, the pot, the anvil, the weight of a pack), and two who talk turn one die for each other in every fight, as the design has it (`RD.TALK=1`) |
| `run_log_journey_rolls.txt` | `python3 rules/tools/run_log_journey_d20.py SET=play070 seeds=1,2 rolls=1`: two of them roll by roll (Java: `Sim journey log seeds=1,2 rolls=1`) |

The Java simulator prints each of them too (`Sim`: `trace`, `lines`, `runlog`), so `diff` shows the first line
where a port and the model part ways; `runlog 3` against `run_log_d20.py 3` is the quickest wide check (about
15,700 lines). After a change to the model: `python3 tools/check_d20.py`, the tables (`tools/tables_d20.py`),
these three, `python3 rules/tools/export_d20.py` for the Java data, then `mvn -q test`.

New in the model since `slice3/` (Dec 12, late): **the bar's four skills** (his call: "if learning new spell you can
get rid of one for that one"; `CARRY=4`). A hero carries four skills beside its Strike, and its class power besides.
A level that brings a fifth lets one of the five go, the new one too, and the new one takes the key of the one let
go. Which one is `LETS_GO`'s, by class: the Tank's Taunt, the Warrior's Rally, the Healer's Circle, the Mage's
Explosion, each the skill the simulated player used least from level 9 when it carried every skill (600 runs of
both parties: 10.1%, 0.1%, 0.8% and 2.6% of that hero's actions). That is the simulated player's pick and what a
hero met at a level outside a run carries; a run in the model keeps no record of picks, since they follow from
the level. With today's kits a hero meets it once a run: the Tank, the Warrior and the Healer at level 9 (Hold the
Line, Sunder, Sanctuary), the Mage at 11 (Black Hole). `CARRY=0` plays the rules before it (`SET=slice3`), and the
model still plays `slice3/` roll for roll (`runs 60`, `fights 200` and `trace 1` were compared with the committed
model before its tables moved there, character for character). The 50 fight logs did not change: each is a fight at
level 5.

| File | Command |
|---|---|
| `runs.txt` | `python3 rules_d20.py runs 1000` |
| `runs_nh.txt` | `python3 rules_d20.py runs 1000 coop-nh solo-nh` |
| `met.txt` | `python3 rules_d20.py met 1000` |
| `fights.txt` | `python3 rules_d20.py fights 1000` |
| `tiers_coop.txt`, `tiers_solo.txt` | `python3 rules_d20.py tiers 500 coop` (and `solo`) |
| `trace_001.txt` | `python3 rules_d20.py trace 1` |
| `parts.txt` | `python3 tools/grid_d20.py 500 coop,solo "tuned:" "crits on a 20 alone (no ladder):LUCK_PER_FACE=0,CRIT_TOP=1.0" ...` (each row's keys are in `tools/tables_d20.py`, `PARTS`) |
| `lets_go.txt` | the Java simulator, from the repository's root: `mvn -q test-compile exec:java -Dexec.args="letsgo 20000"` (about 7 minutes). Its twin in the model is `python3 tools/lets_go_d20.py 1000` (about 8 minutes on two cores), whose 26 numbers `letsgo 1000` printed to the digit on Dec 12 |
| `styles.txt` | `python3 tools/styles_d20.py 4000` (about 35 minutes on two cores): styles, a proposal, below |
| `subclasses*.txt`, `upgrades*.txt` | `tools/subclasses_d20.py`, `tools/grid_d20.py`, `tools/upgrades_d20.py`: subclasses and spell upgrades, a proposal (below) |
| `ranks.txt` | `python3 tools/ranks_d20.py 150` (about a minute and a half): how far each style climbs with `RANKS=1` |
| `styles_fires.txt` | `python3 tools/styles_d20.py fires 1000` (about 5 minutes): how often each style's rule fires in a fight |

`python3 tools/tables_d20.py` makes all but `lets_go.txt` again, two jobs at a time (about 14 minutes on two cores):
the two parties of a command run side by side and are joined in order, which prints what the one command does.

## What the bar's limit costs, and which skill goes (Dec 12)

Whole runs with two fails allowed, 20,000 a party in the Java rules (which play the model's runs draw for draw; on
1,000 runs a row a row is good to about 1.5 points, on 20,000 to about a third of a point):

| | four heroes | a hero with three allies | four heroes, no healer | a hero, no healer |
| --- | --- | --- | --- | --- |
| every skill (`CARRY=0`) | 67.8 | 66.9 | 59.4 | 62.9 |
| the bar's four, `LETS_GO`'s picks | 67.0 | 67.0 | 58.4 | 63.4 |

So the limit costs four heroes under a point and the others nothing that shows, and no number was tuned again: the
enemies stay at x 1.79, x 2.05 for a boss and 20% for each hero after the first. On 1,000 runs (`runs.txt`) the
same rules show 65.1 and 65.4: a 1,000-run row is that far from the 20,000-run one about one time in ten.

Which skill goes (`lets_go.txt`): every other pick of each class against `LETS_GO`'s (67.0 and 67.0), the other
classes keeping theirs. The least used is the best or within a point of it for every class: the Tank's other picks
65.1 to 66.6; the Warrior's 65.1 to 68.0 (Shatter 68.0, Sunder 67.3); the Healer's 66.3 to 67.2 (Mend 67.2); the
Mage's, four heroes and a hero with allies, Frost Bolt 67.1 and 67.0, Lava Wave 68.0 and 64.9, Earth Armor 67.7 and
66.8, Black Hole 65.5 and 64.6. Letting the new skill go every time, which is what the game's bar showed until
0.1.46 (it had room for four skills, so the fifth never showed), clears 62.6 and 64.6.

What it did in the runs (`met.txt` against `slice3/met.txt`, 1,000 runs each, so a row moves by its noise too):
fights last as long as before (every kind of fight within 0.2 rounds). The one row that moves past a few points is
act 2's boss (level 10), the first boss after the Tank, the Warrior and the Healer have each let a skill go: four heroes win it 92.7%
of the times they meet it (96.9% before). Their lost fights fall 71% in normal fights, 5% at a mini-boss and 24% at
a boss (71, 7 and 22 before).
`parts.txt` has the limit as a row ("every skill on the bar (no limit)": 68.8 and 64.2 against the tuned row's 64.8
and 66.8 on 500 runs, inside a row's noise of about 2 points there).

The tuning of Dec 12 (how the multipliers were found with the ladder and the Onrush declared first, and what those
two changes did) is in `slice3/README.md`.

## Subclasses and spell upgrades, a proposal (Dec 13, late)

Angel's idea of 21:04 his time: no style during a run; a style's deed unlocks it as a subclass, picked in place of its
class as a later run starts; spell upgrades during the run. In the model behind keys that are off: `TRADES=1` (a
subclass from stage 1, `START`, gives up `TRADE`'s part) and `UPGRADES=1` (every even level three of the class's
`UPS` are offered and the simulated player takes the first of `UP_PICK`'s order among them; `pick_ups`, `fits`).

- `subclasses.txt` (`python3 tools/subclasses_d20.py 1000`, about 15 minutes): the plain classes with no style during a
  run (four heroes 59.8, the Mage with allies 65.4), then each subclass from stage 1 with the rest plain, its rule
  alone and with its first draft's price. Alone, against the plain classes: Crusader +10.4, Berserker +8.9, Warden
  +6.1, Juggernaut +4.6, Seer +1.2, Ice Mage +0.3 (+7.2 with allies), Fire Mage -1.5 (+3.6), Dawn Priest -2.4.
- `subclasses_second.txt` (`... second 1000`): second drafts for the three first prices that were far off (the Fire
  Mage's Frost Bolt, -5.3 and -5.7; the Crusader's Payback alone, +4.4; the Warden's Taunt, +6.8). Taken: the Fire
  Mage gives up Earth Armor (-1.3, +3.2), the Crusader Payback with his cover at +1 (-0.7), the Warden Grit (+1.7).
- `subclasses_upgraded.txt` (`... upgrades 1000`): each subclass with its price beside the upgrades at the retune
  below: Crusader +4.9, Juggernaut +3.1, Warden +2.5, Seer +0.7, Berserker 0.0, Fire Mage -0.5 (+4.0), Dawn Priest
  -0.5, Ice Mage -2.5 (-2.3).
- `subclasses_veterans.txt` (`grid_d20.py`, the retune and the upgrades): every hero in a subclass. The Fire Mage,
  the Crusader, the Dawn Priest and the Warden clear 78.9 and 71.0; the Ice Mage, the Berserker, the Seer and the
  Juggernaut 66.9 and 64.7. So subclasses add up past their parts (the Crusader's cover and the Warden's Step In).
- `upgrades.txt` (`grid_d20.py 1000`): the upgrades at today's numbers with no style during a run lift four heroes
  from 59.8 to 80.9 and the Mage with allies from 65.4 to 74.1.
- `upgrades_tune.txt`: the retune, enemies x 1.04 (`NORMAL.dmg` and `MINIBOSS.dmg` 1.86, `BOSS.dmg` 2.13) with the
  step for each hero after the first at 0.24 (68.4 and 67.0) and 0.25 (67.2 and 67.0), and x 1.06 (66.2 and 60.0
  with 63.1). Taken: x 1.04 and 0.25.
- `upgrades_picks.txt` (`python3 tools/upgrades_d20.py 120`): the upgrades the simulated player ends a run with.

`parts.txt` has two rows for it, at today's numbers (500 runs): the upgrades with no style during a run, and four
heroes in the first subclass of each class with their prices.

## Styles that grow, a draft (Dec 13, late)

For Angel's note "keep these things malleable, if you put a system to expand these/upgrade": ranks I to III, a style
climbing a rank each time its deed is done again in a later fight (the Seer's: a later camp), behind `RANKS=1`
(off). Rank II and III: the Fire Mage's and the Ice Mage's set faces start one and two lower, and at III a chilled
foe is frozen on a 5 or less; the Berserker's blows under half his health do 35% and 45% more; the Crusader's smite
does 75% more from II and comes twice a fight at III; the Dawn Priest's owed Smite gets a d4 from II and her Strike
is owed two dice too at III; the Seer keeps three and four dice; the Warden's Step In adds an Armour from II and
comes twice a round at III; the Juggernaut hardens up to four and five times.

1,000 runs a row, two fails allowed (`grid_d20.py`): today 66.9 and 66.6, with ranks 69.5 and 66.1. `parts.txt`
has the row at 500 runs (71.2 and 68.8 against the tuned row's 67.8 and 66.2). How far each climbs
(`ranks.txt`: `python3 tools/ranks_d20.py 150`, the rank each style ended a run at, where it was taken): most reach
III within a few fights (four heroes: the Fire Mage 76 of 90 runs, the Crusader 86 of 94, the Warden 79 of 86, the
Dawn Priest 102 of 126), while the Juggernaut, whose deed is five hits in one fight, stays at I in 26 of 33. So the
climb needs a count of its own for each style before ranks are worth tuning.

## Styles, the proposal as measured (Dec 13, afternoon)

The draft's first slice of step 5: each class's two styles, a deed for each, one change a run from stage 10
(`STYLE_FROM`), and a run that starts in a style as one unlocked would (`START`). This section is the proposal as it
was measured before Angel's calls that evening (then `STYLES=0`, and every other file was made without them); his
calls, the retune and the tables made since are above. `tools/styles_d20.py` plays
each row from one `Rng(77)` with the model's numbers put back whole first (a worker plays several rows one after
another: the first study on Dec 13 left `STYLES` and `AURA` on in a worker, and its rows after "styles, the chant"
were thrown away). The d20 tab's section "Styles in the simulator" has the rules, the deeds and what was found;
`parts.txt` has the styles as one row.

4,000 runs a row, two fails allowed (`styles.txt`); a row is good to under a point:

| | four heroes | the Mage with three allies |
| --- | --- | --- |
| today, no styles | 65.6 | 67.2 |
| styles, the first whose deed is done | 72.5 | 67.3 |
| styles, and the witch's chant from act 2 (`AURA=1`) | 64.3 | 58.9 |

Worn from the start (`START.<class>=1` or `2`), against today: the Fire Mage +3.7 (+1.8), the Ice Mage +0.8 (+2.1),
the Berserker -3.6, the Crusader +11.3, the Dawn Priest +3.6, the Seer +3.9, the Warden +6.5, the Juggernaut +2.0.
Second drafts: two dice against the Berserker only while he is under half his health (`BERSERK_BOTH=0.5`) +9.2,
never (`0`) +12.8; the Ice Mage's 13 to 15 also chilling (`ICE_FROM=13,ICE_TO=15`) +5.0 (+4.7); the Fire Mage's 11
to 15 burning (`FIRE_FROM=11`) +2.0 (+2.3); the Juggernaut keeping his Taunt (`LETS_GO.Tank=Slam`, the tool's own key)
+1.3, a hit on him a quarter more on his next blow (`JUG_DMG=0.25`) +1.9, an Armour for the fight
(`JUG_ARMOUR=1`) +5.6.

## What is the model's own and not the draft's

Beside the lists in `core/README.md`, `slice1/README.md`, `slice2/README.md` and `slice3/README.md`:

- Which skill a hero lets go (`LETS_GO`): the simulated player's, by class, measured as above. A player in the
  game picks for itself; a hero met at a level outside a run (a fight of `/rpg fight`, the `fights` table) carries
  the class's pick.

- A crit face is counted from the member's own Luck at its level, allies included, and three faces is the most.
  A die of 17 to 19 is a crit only when the roll hits as well (the die with its small dice meets what it needed):
  a crit is a hit first. A natural 20 is a crit whatever it needed.
- The simulated player's sums take a crit's mean size (a natural 20's share of the crits at a quarter more).
- The simulated player declares the Onrush when the first action it would take is an attack it pays for, the
  Signature, or a blow likely to kill; once a fight, and at a mini-boss or a boss as often as it has a use. It
  judges the first action, where the first slice judged the second.

- Styles: the simulated player takes the first style of the class's two whose deed a won fight saw, the
  first of the pair when both were; it seeks no deed. (The game's event asks, with "Not now"; the Java rules' default
  player takes the first offered, as this one does.) It places the Seer's kept dice by thresholds: a 6 or less
  on the shown attack that would hurt most (`SEER_LOW`), a 15 or more on her own next roll (`SEER_HIGH`). The
  Crusader smites a crit, a big creature or a blow his smite makes a kill. A style unlocked is a style worn from
  stage 1 (`START`); the model keeps nothing across runs.

Not played: a trick for the mini-boss and the boss; anything an enemy's Agility would feed.

**Subclasses with their prices (`TRADES=1`, Dec 16).** `../../traces/d20/run_log_trades.txt` is
`python3 rules/tools/run_log_trades_d20.py > rules/traces/d20/run_log_trades.txt` (from the repository's root): a coop
and a solo run, seed 77, of two sets of styles worn from the run's start with their prices (set A: Fire Mage, Crusader,
Dawn Priest, Warden; set B: Ice Mage, Berserker, Seer, Juggernaut), every roll printed. The Java rules start each hero
in its style with `Run.startIn` under `TRADES=1` and print the same, character for character (`TablesTest`,
`Sim runlog-trades`). The prices come from the model's `TRADE`, exported as each class's `trades` in `classes.json`.

**The cards that paint, under the set the game played before growth (`SET=play070`, Dec 16).** `../../traces/d20/run_log_cards.txt` is
`python3 rules/tools/run_log_cards_d20.py > rules/traces/d20/run_log_cards.txt`: a coop and a solo run on seeds 77 and
78, a coop run of four subclasses with their prices (Fire Mage, Crusader, Dawn Priest, Warden; seed 77) and coop runs
on seeds 4, 12, 14 and 51 (a lost action, a painted crit, free Strikes and a share more fire there), every roll, every
offer and every evolution printed. The Java rules print the same, character for character (`TablesTest`,
`Sim runlog-cards`, given `Rules.before()`); the cards are `rules/content/cards.json`, copied by the exporter to
`rpg/cards.json`, and the set is the model's `SETS[BEFORE]` (`play070`: what 0.5.0 to 0.7.0 played), written by the exporter to `rpg/play.json`
beside what the game plays since 0.8.0 (`SETS[PLAY]`: the same with growth, the enemies of three lands and their numbers).

**Growth's second version, for the Java twin (`GROWTH=2`, Dec 22).** Four files, each written by a tool that also compares (`--check`);
the Java rules (`rules.growth`) play them to the same result:

| File | Written by | Holds | Java |
|---|---|---|---|
| `growth_scenes.jsonl` | `python3 rules/tools/growth_scenes_d20.py` | 412 scenes of the model's own checks (`check_growth_d20.py`), step by step: what was set by hand, the step, its dice, the log's lines, how every body stands after it | `GrowthScenesTest` |
| `growth_runs.txt` | `python3 rules/tools/growth_runs_d20.py` | 160 whole runs, a line each: the party, the seed, how many lines the log has, the log's sha256 (16 digits), how it ended | `GrowthRunTest` |
| `growth_journeys.txt` | the same | 80 whole journeys, roll by roll, in the same way (the lines of forms and trophies taken put last) | `GrowthRunTest` |
| `growth_offers.jsonl` | the same | 600 offers of cards to heroes made by lot: the deal, two looks again, the wait for a knot, the simulated player's pick | `GrowthRunTest` |
| `growth_asked.jsonl` | the same | 100 bands made by lot, asked hero by hero in any order (`growth.py`, `Asked.first`): every question after every answer, how many draws it all took | `PicksTest` |
| `growth_on_foot.txt` | the same | 21 whole journeys of a band on foot (`road_d20.py`, `_hero_by_hero`; `RD.FIRST_FORM=1 foot=1`): each hero is asked for all of it in a row; everything picked put last | `GrowthRunTest` |

A run whose sum differs is read line by line: `python3 rules/tools/run_log_set_d20.py SET=play070 GROWTH=2 seeds=<n> parties=<party>` against
`Sim runlog-set SET=play070 GROWTH=2`; a journey with `run_log_journey_d20.py SET=play070 GROWTH=2 rolls=1` against `Sim journey log SET=play070 GROWTH=2 rolls=1`.

**The enemies of three lands, scene by scene (`FOES=2`, Dec 22).** `foes_scenes.jsonl` is `python3 rules/tools/foes_scenes_d20.py`
(`--check` compares): every scene of the model's own checks (`rules/tools/check_foes_d20.py`) written down step by step, on laid-out
dice: what was set by hand, the step, its dice, the lines of the log, how every body stands after it with the state of its trick and the
word on its plate, and whom each member reaches at what odds; its last lines are every creature's sentences at the first stage and the
last. The Java rules play the same steps to the same lines and bodies (`rules.foes`, `FoesScenesTest`).

**The game as it is played (Dec 22), in whole runs and journeys**: growth against today's enemies (`SET=play`) and against the new enemies of
the three lands (`SET=foes`, `/rpg rules foes on`). `play_runs.txt`, `play_journeys.txt`, `foes_runs.txt` and `foes_journeys.txt` are
`python3 rules/tools/foes_runs_d20.py` (`--check` compares): 36 whole runs and 36 whole journeys each, of every four of the five classes, of a
Mage alone and of a Ranger alone, every roll, each kept as its number of lines and its hash (`FoesRunTest`). A run whose hash differs is read
line by line with the two commands that tool names. `play_hits.txt` and `foes_hits.txt`, from the same command, are `rules/tools/hits_d20.py`'s
table on six journeys (what a plain and a told blow takes of each class, rounds, falls, from full to down in one round), move by move: the Java
table the enemies' numbers are set by is held to them. That table, for the five bands of four different classes, with the clear rate, the
minutes and where journeys end:
`mvn -o -q test-compile exec:java -Dexec.args="journey tune 2000 SET=foes short"` (without `short`: land by land; `moves`: each move;
`from=6000`: other journeys). Both sets deal five places since the evening of Dec 22 (`RD.PLACES` 2: the Singing Stones and the Lantern Fox
beside the three of 0.7.0); every older set deals the three, and its fixtures stand as they were.

**The big ones over sooner (Dec 23).** `SET=play` has new numbers for the mini-boss and the boss (`MINIBOSS.hp`, `MINIBOSS.enrage`, `BOSS.hp`,
`BOSS.enrage`, `BLOAT`), and `play_runs.txt`, `play_journeys.txt` and `play_hits.txt` were made again. What 0.8.0 to 0.8.2 played is `SET=play082`:
`play082/` holds a run and a journey of each party and the old table of blows, from the same command. How long the fights last, by land and kind
(rounds, segments and seconds as the game's log counts them, what the big one has left when it stands alone, what the band loses):
`mvn -o -q test-compile exec:java -Dexec.args="journey pace 300"` (the five bands; party names and `KEY=value` as ever; `short`: all bands in one
table; `moves`: the fights of 20 rounds or more, with the seed and who still stood; `SLIP=0.5`: a hasty player, who only strikes at random on half of its turns).
`SET=foes` has the five numbers too since the same evening (its Chieftain keeps his half: `enrage` in `foes.json`), and three more changes: the last boss's
Tentacles wither once a third of its health is gone, the last of the band still standing counts double (`LAST` 2.0, both ways; 1.0 in every other set), and a big
one's helpers are at most 9% sturdier than in the land's plain fights, not 18 (`RD.FOEHP2`, `FOEHP3` lower, their days' factors higher by as much). The Feastmaster rings
first, and one Scrapper less stands with him. The blows were set again for 90
to 95% of journeys. `foes_scenes.jsonl`, `foes_runs.txt`, `foes_journeys.txt` and `foes_hits.txt` were made again.
The same night the plain fights of lands 2 and 3 were cut: a player who slips on 4 turns in 10 took 52 and 66 segments for one, 33 in the first land; it is 34 and 39 now (200 fresh
journeys, `RD.FOE=0.65 SLIP=0.4 from=6000`). Whoever is no big one has 0.55 of the health it had there, the big ones about 0.85, the blows are larger for it, and the fixtures were made once
more. The readings: at full strength (`RD.FOE` 1, a careful player) 95.5, 93.0, 88.5, 97.0 and 94.5% of 200 journeys for the five bands in `journey pace`'s order; as the game should
play them by default (0.65), his party 100, 98 and 93% for slips of 3, 4 and 5 turns in 10. `journey pace` prints with each band what a plain blow takes and how often somebody goes from full
to down in one round.
