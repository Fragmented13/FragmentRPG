# FragmentRPG

A turn-based dungeon RPG played inside Hytale with Hytale's own creatures. It will be a server plugin (Java 25, Maven)
with its own asset pack. Nothing is built yet: this repository holds the design, the rules model and the first prompts.

| Where | What |
|---|---|
| `docs/design/` | Copies of the design doc's three tabs: the game, the rules, and how a turn looks and moves |
| `rules/rules_v0.py` | The rules reference model (v0.3), a simulator with no game in it |
| `rules/results/`, `rules/traces/` | Its saved tables, and 50 fight logs for the Java port's tests |
| `docs/prompts.md` | The next code steps: P1 (the rules in Java), P2 (one fight in the world and eight in-game checks) |
| `docs/tech-notes.md` | Engine facts read from the game itself, with the date |
| `design/` | Sources of the screen mockups and of the picture renderer behind them |
| `docs/build-log.md`, `CLAUDE.md` | Session log and notes for Claude |

The design doc and the mockups canvas live on claude.ai; their links are in `CLAUDE.md`.
