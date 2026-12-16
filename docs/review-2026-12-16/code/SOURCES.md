# Sources (lane `code`)

No web page was used: the brief asked for no web research, and the facts about tools come from the repository's own
research tab. Everything below is a file or a command in this session.

- `/home/claude/fragmentrpg/rules/rules_d20.py`: the model. Its D keys, the name tables, UPS/TRADE, and the named branches (grep counts in REPORT §2).
- `/home/claude/fragmentrpg/rules/tools/export_d20.py`: HELD, UNREAD, IN_CODE, the name tables it turns into fields.
- `/home/claude/fragmentrpg/src/main/java/dev/fragment/rpg/rules/*.java`: Fight (finish, roll, wiring at 137-138), Dice, Run (save 629-850), UnitDef enums, Rules (refuses unknown keys), RulesData, FightLog.
- `/home/claude/fragmentrpg/src/main/java/dev/fragment/rpg/stage/{StagePlayer,Road}.java`: per-power and per-style cases, the card text.
- `/home/claude/fragmentrpg/src/main/java/dev/fragment/rpg/world/{RpgPlugin,Battle,Battles,Input,RpgCommand,RunSaves,PlayerGuard}.java`: threading, lifecycle, commands, saves.
- `/home/claude/fragmentrpg/src/test/java/...`: what the 215 tests hold (DataTest 117-127 guard; RunSaveTest).
- `/home/claude/fragmentrpg/.claude/skills/change-rule/{SKILL,reference}.md`: the change order.
- `/home/claude/fragmentrpg/docs/design/d20-draft.md` lines 845-916: the subclass and upgrade proposal.
- `/home/claude/fragmentrpg/docs/tech-notes.md` lines 960-965, 2310-2318, 2899-2945: Java 27 seen in the game, Update 8 and 9 notes.
- `/home/claude/fragmentrpg/docs/design/tools-and-research.md` lines 15-35: ArchUnit, PIT, Hypothesis picks (their pages not opened by this lane).
- `git -C /home/claude/fragmentrpg log --stat` for fe9fce8 (styles, Java), 49cba0b (styles, model), 69a9d27 (bar's four skills), 0873cc7 (reactions), 31f1554 (powers, tricks), 2f4800f (UPGRADES/TRADES/RANKS added).
- `mvn -o -q test` in `/home/claude/review-2026-12-16/code/repo` (a tar copy at 00:49): 215 tests, 0 failures (`code/mvn_test.log`, surefire reports).
- `python3 rules/tools/export_d20.py` then `mvn -o -q test -Dtest=DataTest,RulesTest` in the copy: 5 errors, "rules.json names rules that do not exist: [UPGRADES, TRADES, RANKS]" (`code/mvn_export.log`); the copy's rules.json was put back afterwards.
- `od` of `World.class` in `~/.m2/.../Server-0.8.1.jar`: class major version 69 (Java 25).
- Noted, not acted on: `src/test/java/dev/fragment/rpg/arch/ArchTest.java` and a modified `pom.xml` appeared uncommitted in the repository at 00:51-00:52, after the copy; not run by this lane.
