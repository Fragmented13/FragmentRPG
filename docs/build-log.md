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
