# TECH: what the voice lane found (Dec 22, 2026; nothing here was tried in the game by this lane)

**Our own engine's facts**
- `CueSchedule.done` is true only when every cue has been handed over: a cue placed after a segment's `length` makes the fight wait for it. So
  whatever may come late (a line, a caption) must not be a cue; it goes on the wall clock (`stage/Saying`).
- A segment's times are the wall clock's: `/rpg speed` is worked into the cues when they are written (`Actions.Plan`), `Battle.tick` plays them by
  `now - segmentStart`.
- `Journey`: the road's dice are spent when what waits is drawn, at the end of `dawn()`: at a boss's fight `purse().dice()` is already 0. What he
  had is the count at the last night step plus one if nobody took `WATCH`.
- `Journey.meeting()` may be read while a fight is in hand; `ahead()`, `night()` and the others that call `at(Step)` may not.

**Tests outside Maven** (the machine's two Maven slots are shared): `story/q.sh all | c | junit <Class ...>` compiles with `javac` into the
worktree's `target` and runs JUnit by a launcher of 30 lines (`story/tools/ju/J.java`). Two things it needs that Maven gives by itself: the
arch tests' jars on the class path, and `-Djava.util.logging.manager=com.hypixel.hytale.logger.backend.HytaleLogManager`, without which
`UICommandBuilder` cannot be loaded ("Log manager wasn't set!"). `target/classes/rpg/*.json` must be copied by hand after a generator ran.

**The interface**
- A `.ui` file in a folder below `Hud/FragmentRPG` is not read by `UiMarkupTest` (it lists that folder alone): a HUD of its own keeps its ids off
  "#Rpg..." (that test reads those in the sources) and has its own test.
- Several custom HUDs under different keys at once: the fishing plugin shows three (its catch card, its coins, its reel bar) in the same client.
- The caption's place in units: a fight leaves x 440 to 1420 free between the party's plates and the card, and y 790 to 925 between the units and a
  raised cell; on foot the hand's words (`way_ui.py`) begin at y 892.
