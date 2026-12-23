# journey: the rules of the journey, and the new enemies in Java

Branch `lane/c-road`, worktree `/home/claude/wt/c-road`, `main` f5c73b1 merged in. In order: a84f9a5 (the enemies' rules and numbers), a6dcee9 (main),
**af22e37 (the set the game plays, one commit)**, f32f1b3 (the joins on the stage: extra, to take or leave).

## What is made, and how it was checked

| Piece | Where | Checked by |
|---|---|---|
| The enemies of three lands in Java: 30 tricks, 36 creatures, 42 rooms by land and day | package `rules.foes`; hooks marked `(FOES)` | 77 scenes of the model's checks step by step (`FoesScenesTest`), whole runs and journeys, all equal to the model |
| New in both rules: deep wounds (`WOUNDS`), one told blow at a time, no enemy at the same hero twice running (`AIM_SPREAD`), what each hero and ally adds to the journey's factors | `rules_d20.py`, `road_d20.py`; `Dice.wound`, `Next.winding`, `Journey.factor` | the same, and 65 checks of the enemies' (401 values) |
| **Two sets and a word**: `play` = growth and today's enemies at fair sizes; `foes` = the new enemies with every number of theirs (`/rpg rules foes on`) | `SETS` in `rules_d20.py`, `play.json` (`keys`, `switches`, `before`), `Rules.play/lay/before`, `world/Switches` | `SwitchesTest`, `FoesTest`; 36 runs and 36 journeys of each set, every roll (`FoesRunTest`) |
| One command that tunes | `journey tune 2000 [SET=foes] short`; `journey hits` = `rules/tools/hits_d20.py` to the letter | `FoesRunTest.theTableOfBlowsIsTheModels` |
| The answer to a told blow winds up no second Coiled Blow | `growth.free`, `omen_answer`; `Weigh.free` | `GrowthRunTest` (1 of 160 runs, 5 of 80 journeys had one) |
| Who joins a fight has a body and a plate (f32f1b3, extra) | `StagePlayer.tricked`, `Battle.arrive` | `FoesOnStageTest`: 126 fights, 86 came in |

Whole suite, `RPG_FULL=1`: a84f9a5 1,000 tests, af22e37 1,060 tests, no failure, no error. `check_d20.py` on af22e37's rules: 4,197 pass, none fail.
f32f1b3: the stage's, the world's and the foot's 471 tests by my own runner; the whole suite was not run on it.

## Measured (the simulated player)

Four different heroes, journeys cleared. A plain blow is the share it takes of the Mage's health by land (of the Healer's where no Mage walks).

| Band | `play`, 1,000 | minutes | `foes`, 2,000 | minutes | a plain blow, `foes` | full to down in one round |
|---|---|---|---|---|---|---|
| Tank, Warrior, Mage, Healer | 100.0% | 132 | 85.7% | 157 | 28/31/35% | 1.4% of fights |
| Tank, Warrior, Ranger, Healer | 100.0% | 145 | 85.4% | 160 | 26/29/33% | 1.0% |
| Tank, Ranger, Mage, Healer | 100.0% | 133 | 85.4% | 153 | 27/32/35% | 0.9% |
| Warrior, Ranger, Mage, Healer | 99.8% | 123 | 86.7% | 148 | 20/23/26% | 0.6% |
| Tank, Warrior, Ranger, Mage | 99.8% | 124 | 88.1% | 144 | 26/29/33% | 0.5% |

A hero alone with Bear, Owl and Wolf, `foes`, 200 each: Tank 98.0, Mage 96.0, Ranger 92.0, Healer 79.5, Warrior 78.5%; `play`: Tank, Mage and Healer 100%.
Noise: 1.0 to 1.1 points at 1,000, 0.8 at 2,000, up to 2.9 at 200.

- **`play` is far too easy** beside the 85 to 90% wanted: at blows of 30% of the Mage today's enemies fell nobody (0 to 0.09 falls a fight). A third harder (`RD.FOE1` to
  `FOE3` .47/.52/.56, 39 to 48% of the Mage; 100 journeys each) Tank, Warrior, Mage and Healer still clear 100%, the four without a Tank 86%. Numbers alone do not mend that: what is dangerous at small blows are told
  blows, wounds and full rooms, and those are the new enemies.
- A cleared journey takes 144 to 160 minutes with `foes` (about 108 on Dec 21): fights last 5 to 6 rounds, bosses 8 to 12.

## On the real server (tools/boot/boot_here.py)
A robot walked the first land with the new enemies (`--rules FOES=2,RD.FOE=0.4`: their blows smaller, so that it lives; code of f32f1b3): 7 fights won in 1,110 s, among them the
mini-boss (Aberrant Brute) and the Trork Chieftain (13 rounds), "0 lines that speak of a fault", no exception. The log says of the word: "foes (the new enemies of the three lands): on".
Before it, at the full numbers (code of a6dcee9): five fights won and one lost (Hedera; the band came in worn from the fight before), no fault.
Not seen there: a creature that joins (none did in these fights); the second and third land.

## Calls made (mine, to overrule)
- `rules.json` keeps a part's key alone; its numbers come from the build, so a later build's numbers hold, and a number written by hand wins.
- Seven sentences on the creatures' plates name the new numbers. A card on two evolved spells names them as the bar does (the line was too wide).
- Two who talk at the fire have one flip more in every fight. Growth 2: no evolution after the run's last boss.

## Weak
- What stands of a trick, its sounds and its words are shown by the enemies lane's data, in a beat after the action; nobody has looked at it in the game. A deep wound shows nowhere
  (`Unit.wound`, `Unit.top()`), a Stalker's leap still runs home, a plate does not say the trick's word (`Tricks.word`).
- `/rpg rules growth off` leaves the new sizes of blows and health with heroes who do not grow: not measured.
- The simulated player does not plan its cards; its rate is that of a player who takes what comes.

## What the lead must do
1. Merge `lane/c-road` up to af22e37, or to f32f1b3 with the joins.
2. Write the new rules into the design doc: deep wounds, one told blow at a time, no enemy at the same hero twice running, what each of a band adds.
3. The skill `tune-balance` still names the old commands: `SET=play070` is what `SET=play` was.

## Text addressed to agents
None found.
