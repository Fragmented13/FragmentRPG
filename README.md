# FragmentRPG

A turn-based dungeon RPG played inside Hytale with Hytale's own creatures. It will be a server plugin (Java 25, Maven)
with its own asset pack. So far the turn rules and the stage player are built and checked; nothing runs in the game yet.

| Where | What |
|---|---|
| `docs/design/` | Copies of the design doc's three tabs: the game, the rules, and how a turn looks and moves |
| `rules/rules_v0.py` | The rules reference model (v0.3), a simulator with no game in it |
| `src/main/java/dev/fragment/rpg/rules/` | The same rules in plain Java, with no Hytale in them: a fight played step by step, a run, and what a listener is told |
| `src/main/java/dev/fragment/rpg/stage/` | The stage player: it turns a fight into timed cues (camera, clips, effects, numbers, panels), also with no Hytale in it |
| `src/main/resources/rpg/` | The numbers, skills, classes and creatures as data files, written from the model, and `actions.json`, the timings of every action |
| `src/test/` | The simulated player and the simulator, and the tests that hold the Java rules to the model and every action's cue list to the design doc's bar |
| `rules/results/`, `rules/traces/` | The model's saved tables, 50 fight logs and 1,200 runs, which the Java rules must reproduce |
| `docs/prompts.md` | The code steps: P1 (the rules in Java, done), P2 (one fight in the world and eight in-game checks) |
| `docs/tech-notes.md` | Engine facts read from the game itself, with the date, and how the rules port is kept exact |
| `design/` | Sources of the screen mockups and of the picture renderer behind them |
| `docs/build-log.md`, `CLAUDE.md` | Session log and notes for Claude |

Build and check: JDK 25 and Maven, then `mvn -q test`. `CLAUDE.md` has the details.

The design doc and the mockups canvas live on claude.ai; their links are in `CLAUDE.md`.
