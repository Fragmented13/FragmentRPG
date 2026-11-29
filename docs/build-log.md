# FragmentRPG build log

Newest entry at the bottom. Each entry says what changed, the numbers, and what is open.

## 2026-11-28 and 29: design, rules model, mockups, the repository (Fable 5.2)

No code yet. Two days of design with Angel on claude.ai, then this repository.

- **Design doc** (https://claude.ai/artifact/HT4z6yHfVeFph3org1xaAr), three tabs. The copies in `docs/design` were
  taken on Nov 29: the main tab at rev 321, Rules v0 at rev 41, Motion, VFX and GUI at rev 20.
- **Rules model** `rules/rules_v0.py`, v0.3: rounds by Speed, shown enemy moves, mana that runs short on purpose, four
  keywords, a 27-stage run in three acts with camps and events, bought potions, a checkpoint and two fails. The test
  player slips on one turn in ten. With two fails allowed that player clears 66.0% of runs with four heroes and 66.9%
  with one hero and three allies (30.8% and 61.1% without a healer), in 135 to 143 minutes. Each difficulty tier adds
  3% to enemy damage. `rules/results` holds the saved tables and `rules/traces` 50 fight logs for the port's tests.
- **Mockups canvas** (https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP): one battle turn played in motion and five
  stills (battle, event, camp, level-up, hero menu). All are drawn outside the game with stand-in creatures. Sources
  are under `design/`.
- **Motion, VFX and GUI**: the bar a skill must meet, one turn timed beat by beat, camera shots, a formation with
  clear lanes, the mage's kit as effects, every interface element with how it is built, and eight in-game checks.
- **The game's files** were read for the first time on Nov 29 (`docs/tech-notes.md`): all 16 first creatures have
  Idle, Hurt and Death on their models, attacks are clips in separate item-animation sets, and the players' Staff,
  Spellbook and Shield sets have the cast and guard clips the heroes need.

Open:
- P1, the rules in Java (`docs/prompts.md`). It needs no game.
- P2, one plain fight in the world with the eight checks as commands. It needs P1 and the game.
- Waiting on Angel: the Presentation row of the decisions table (one finished fight, milestone 1b, before the game
  grows wider), Repeat on the right mouse button, the run's size, and what gear and picks allies get.
- This seed is on the branch `design/seed`, not yet on `main`.

## 2026-11-29, later: P1, the turn rules in Java (Fable 5.2)

Angel: "Go ahead, and work on whatever you think is best", with no PC for a few hours. So the seed went onto `main`
(`78fb38d`) and P1 was written here, since it needs no game.

**What was built** (`docs/prompts.md`, P1, every point)
- `dev.fragment.rpg.rules`, 17 plain classes, 1,900 lines, no Hytale: `Rng` (SplitMix64), `Stats` (the formulas),
  `Rules` (every number, read from `rpg/rules.json`), `Skill`, `UnitDef`, `RulesData` (the data files, with packs laid
  over them by name), `Unit`, `Intent` (enemy moves and targets), `Fight`, `Order`, `Player`, `FightLog` and `TextLog`,
  `Supplies`, `Stage`, `Run`.
- The data files `src/main/resources/rpg/{rules,skills,classes,creatures}.json` are written from the model by
  `rules/tools/export_data.py`: 84 numbers, 39 skills and moves, 4 classes, 3 allies, 8 creatures. Eleven of the
  numbers are ones the model keeps in its code rather than in K (the run's shape, how many enemies a fight has, the
  Revival's 30%, the 70% under which an enemy heals), named so that they too change without a new jar.
- The simulated player, the four test parties and the simulator (`RulesSim`, with the model's commands) are test
  helpers under `src/test/java/dev/fragment/rpg/sim`. The jar holds none of them.
- A fight is played in steps, which the model does not need but the game does: `Fight.advance()` runs the round until a
  party member must act, `sip()` is that member's quick potion, `act(Order)` its action, and `problem(Order)` says why
  an order is not allowed. A listener (`FightLog`) is told everything in order: a round, each enemy's shown move, a
  turn's start, who acts with what on whom before the result, a miss, a hit with its damage and what a shield soaked,
  a keyword, a fall, a revival, the end. That is what P2's stage will turn into cues.

**The numbers**
- The Java rules reproduce everything the model saved: 50 fight logs line for line (5,157 lines), six tables character
  for character (`rules/results`: 14,000 whole runs for the two run tables and the met table, 15,000 for the tier
  tables, 20,000 single fights), and the model's first 300 runs for each of the four parties one by one, to the last
  digit of the minutes. A changed number plays alike too (`tune 200 BOSS.dmg=1.6`).
- Full runs cleared with two fails, 1,000 runs: 66.0% four heroes, 66.9% one hero and three allies, 30.8% and 61.1%
  without a healer. These are the rules tab's own figures to the digit, as they must be.
- 110 tests, 16 s. The same 6,000 runs take 3.5 s in Java and 75 s in the model.
- Broken on purpose to see the tests notice: the keyword drawn before the crit fails 58 tests; Java's own rounding of
  printed numbers fails all 50 logs; a plain sum fails one table (below).

**What the port found in the model** (nothing was changed; the model is the reference)
- The model's results depend on the Python version. Its `sum()` carries the rounding error along since Python 3.12,
  and the simulated player compares sums. With a plain sum one cell of the tier table comes out as 73.4% and not 72.4%:
  one choice between two options equal to the last digit goes the other way, and every run after it in that stream
  differs. The Java rules add up as Python 3.12 does (`Stats.sum`). The fixtures were made with Python 3.13.
- Python prints a half to the even digit ("%.1f" of 2.25 is 2.2) and Java prints it up (2.3). The simulator prints as
  Python does (`Fmt`).
- A Burn's damage is kept after the Burn has run out, so a later, weaker Burn on the same target in the same fight
  would tick at the earlier, stronger number. No test party has two units that Burn, so it has never happened. To
  settle when a second caster of Burn exists.
- A creature has one "used its once-a-fight move" flag. Two such moves on one creature would share it.
- A potion can be drunk at full health. The game's interface should not offer it.

**Open**
- P2, one fight in the world with the eight checks. It needs the game on the PC.
- For Angel, unchanged: the Presentation row (milestone 1b), Repeat on the right mouse button, the run's size, and
  what gear and picks allies get.
- `docs/design/rules-v0.md` is the copy of Nov 29 morning; the doc's "For the Java build" section was updated after it.
