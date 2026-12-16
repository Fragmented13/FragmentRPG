---
name: debug-root-cause
description: Use when something in FragmentRPG fails or looks wrong: a failing test or fixture, a boot error, a move that shows badly in the game, a click that does nothing, a number that surprises. Finds the cause before any fix. Adapted from the debugging skill of obra/superpowers (MIT) for this project.
---

# The cause before the fix

No fix before the cause is known. A guess that happens to work hides the next fault.

1. **Read what the thing itself says, whole.** The test's message and first differing line. The server log
   (`UserData/Saves/<world>/logs/*_server.log`: every line of ours). The boot log's first FAIL. The simulator's line.
2. **Make it happen again**, the same way, and say how: the seed, the command, the click.
3. **Find where it first goes wrong**, not where it shows:
   - Port against model: `python3 rules/tools/run_log_d20.py n` and the simulator's `runlog n`, then `diff`: the
     first line where the two part ways.
   - How a move shows: the stage's cue list (`cues N`) for its beats, before the code.
   - A click or a key: the server log (check 15 logs each click). The Claude window may lie over the game.
   - A drawing: `fx_rpg.py ink <name>` for the ink by drawing; frames of a recording by `tools/study/`.
   - A boot: exit 6 on FAIL lines that name only the game's assets under a `ZipException` is a bad read through the
     mount, not ours.
4. **Say the cause in one sentence** and what would show it false. Test that.
5. **Fix the cause in one place.** A failing fixture means the port and the model disagree: never edit the fixture.
   A check that fails after a retune leaned on how hard a blow lands: give it its own blow.
6. **Prove it** (the `verify-before-done` skill): the thing that failed passes, and the rest still does.
7. **Write the lesson down** where the next session will meet it: the skill it belongs to, or the tech notes.

Things that were blamed wrongly before: the game, for clicks the Claude window took (Dec 12); a drawing, when the
bolt's flight was what Angel meant (Dec 9); a reaction's worth, when it was marked used before its roll was read.
