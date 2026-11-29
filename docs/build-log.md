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

## 2026-11-29, later still: the stage player, P2's game-free half (Fable 5.2)

Still no PC. Angel's first priority is animation, effects and interface, so the part of P2 that needs no game came
next: the class that turns each action into timed cues.

**What was built**
- `dev.fragment.rpg.stage`, plain Java with no Hytale: `StagePlayer` (a `FightLog`), `Segment`, `Beat`, `Cue`,
  `Actions`. For each stretch between two orders it writes every camera move, clip, move, effect, tint, sound,
  number, hold, ground mark, plate change and panel change at its millisecond (`docs/tech-notes.md`, "The stage
  player"). Cues name roles, not Hytale's files; the world side will map them.
- `src/main/resources/rpg/actions.json`: ten timing templates, and 14 skills with an entry of their own. The enemy's single-target
  move and Lava Wave are the Motion tab's two beat tables to the millisecond, and every length the tab gives is kept
  (Strike 1.4 s, the mage's kit, a Signature's 5.5 s and then 3 s). The rest are proposals inside those lengths.
- The fight tells its listener more than the model's log has lines for: a turn's start, each shown move, who acts on
  whom before the result, what a shield soaked, a fall, a revival, the end. The text log is unchanged.
- Two simulator commands with no twin in the model: `cues N` prints a fight as the stage will play it, and `pace n`
  adds up how long whole runs take to play.
- `docs/prompts.md`: P2 rewritten for what now exists. Its world side goes to `dev.fragment.rpg.world`; point 4 is
  the scheduler and one small class per kind of cue.
- The design doc says all of this now: the Rules v0 tab's "For the Java build" (what matches, what the port found),
  and the Motion tab (the bar as a test, a Strike's beats, the stage player with its numbers and its proposals, the
  steps into the game, the new P2). The copies in `docs/design` were taken again: the main tab at rev 322, Rules v0
  at rev 44, Motion at rev 28.

**The Motion tab's bar as tests** (`BarTest`): 168 whole fights (four parties, seven stages, six seeds) are played
with the stage player listening, and every action's cue list must have: a wind-up of at least 0.3 s with its effect,
also at speed 1.5 and 2; each hit with its tint, jolt, sound, effect and bar drop in the same instant, then a
knock-back or a fall; holds on the first and last hit and nothing landing inside a hold; a keyword on the unit and on
the ground; a length inside the tab's budget for every skill of every class and creature; plates of the uninvolved
hidden and returned for a party action; with motion reduced no jolt and no tint and the same holds. One more test
holds what the screen shows (health, mana, Signature, keywords) to the rules' state at every point where a player
chooses. Broken on purpose four ways (a 0.25 s wind-up, a hit inside a hold, a Signature that does not charge on
screen, a keyword without its ground effect): each fails at least two tests.

**The numbers**
- 123 tests, 19 s.
- By the cue lists, 1,000 runs for each party: a party action plays in 2.04 s (four heroes) or 1.82 s (one hero and
  three allies), an enemy's in 2.49 s, and turn openings, Burn ticks and potions add 0.3 s an action. A normal fight
  plays in 57 to 64 s, a mini-boss in 82 to 96 s, a boss in 126 to 132 s.
- A full run is 32 to 36 minutes of fights on screen. The model's 135 to 143 minutes also count 31.5 minutes of camps
  and events, 4.6 of level-ups and 67 to 71 of choosing: 7.6 to 7.8 s for each party action. So the run's length
  hangs mostly on how fast people choose, which only play can tell.
- The first boss fight for four heroes plays in 109 to 147 s over 11 to 13 rounds (seeds 1, 2, 3, 7, 19, 33).

**Found while building it**
- The tests found two faults in my first timings before any picture existed: Explosion's hits landed inside each
  other's holds, and a keyword applied again showed as a second keyword.
- With a fourth and fifth enemy the tab's wave has no times. They land with the back row for now.

**Open**
- P2's world side needs the game: the arena, the camera, input, the scheduler and the cue classes, panels, the eight
  checks. Nothing in the stage package has been seen in the game.
- For Angel, new: the proposals listed in the tech notes (the beats inside a Strike, the other shapes' timings, no
  linger without a keyword, fast mode's 0.3 s floor). They are easiest to judge in the game, not on paper.
- For Angel, unchanged: the Presentation row (milestone 1b), Repeat on the right mouse button, the run's size, and
  what gear and picks allies get.
- In co-op one fight plays once for everyone, so its speed is one setting. Whose is not decided.
