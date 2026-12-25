# y10-road: the screen on foot, and the map of the journey

Branch `lane/y10-road`, worktree `/home/claude/wt/y10-road`, on `join/084` (1100cd2a). For Angel's phone: `before_after.png`, `map_dawn.gif`, `walk.gif` (our art only).

## What there is now

| Part | What he sees | Where it is made |
|---|---|---|
| **The map** | The land as a small world of blocks seen through a torn sheet of parchment: green wood, golden steppe, standing cold, each with its own water, hills and landmarks. Ten stops, three fires and the boss's gate on a road of stones. Every stop is a figure of its kind (20 kinds). Behind him: the figure, a wax seal (won, found something, passed by, lost) and what it brought, and in grey the ways he did not take. The stop in hand is larger and lit. Ahead: marker stones with a question mark, and clouds over the days to come. | `design/render/map6.py`, `foot/Chart`, `world/MapHud` |
| When it comes out | By itself as a land begins and at every dawn: 4 seconds, the day's clouds blow off, the stones light one after another to the next stop. When he asks: **key 2** on foot and at the fire, or `/rpg map`; key 2 again or a few steps fold it. | `OnFoot.unfold`, `map()` |
| **A fork** | Each way is a sheet with its figure, its name and all its words; the one he walks at lifts and lights. With key 2 the map shows the ways large, with their names. | `WayHud.fork`, `MapHud.choice` |
| **What to do now** | One strip of parchment with a small painting. It unrolls, stays 6.5 s, and goes; the mark stays: a brass compass with the figure of what waits and a needle that turns. | `WayHud.line`, `mark` |
| **The band** | Four painted heads with a thin health line. A plate comes out for whoever is under 60 % of their health, for 6 s when a number changes, and for all at a camp, with what each does tonight. | `WayHud.band` |
| **What people say** | Head nearly twice the size, in a frame of the class's colour, the name on a wooden board, the words in 30 units. Tally's frame is brass and his strip dark wood. In a fight the caption is as it was. | `tools/speech_ui.py`, `Say/Road.ui` |
| **What is found** | The thing itself (coins, bread, a flask, a page ...) hops up on a scrap with its number; the count below turns green. | `WayHud.found`, `purse` |

Both frames were tried, torn paper and carved wood (`look/try_paper.png`, `try_wood.png`): paper, since wood on a brown land was brown on brown.

## How it was checked

- Tests of the classes I touched, all green: `WayHudTest` (11; the map over 20 simulated journeys, every command against the markup, every way's words whole, no two ways of a split over one another), `ChartTest` (new, 6), `DayTest`, `SpeechTest`, `CommandPermissionTest`, `UiMarkupTest`, `UiFitTest`, `LookTest`, `LifecycleTest`: 89 tests, none failing. The whole suite was not run, as asked.
- `tools/hud_proof.py`: 29 screens at 1920x1080 and at 2558x1496, no fault; all looked at, and the map at every fork of the three lands.
- `new_to_client.py 3d0eedd`: nothing new in models, clips, particles or `.ui` (its 7 items are the road staff's, not mine).
- `boot_here.py pack`: 0 faults. `journey --quick --until 2.3`: a robot walked to the third stop of the second day on the real server (fights, two forks, the fox, the night, the dawn), 0 lines that speak of a fault; the log has the map at the land's start and at the dawn, "Behind him: fight won +10 gold, fight won +45 gold, fox found +1 potions +1 redraws".
- The pictures weigh 3.3 MB in all (177 pieces). The lands are 2.3 MB of it.

## What only his game can show

1. Whether the first unfolding of a land hitches (two pictures of 950 x 864 each), and how the rise feels at his frame rate.
2. Key 2 on foot: it reaches us by the same road as the fight's keys, and it also picks the hotbar's second slot (all slots hold the weapon).
3. Whether 4 seconds at dawn is right (`MapHud.STANDS`), and whether he wants the map at a fork without asking. I left it to key 2 there: the sheets say more, and leave him the world he liked.

## To merge

- `OnFoot`, `Journeys`, `FootSaves`, `Screens`, `RpgCommand`, `Speech`, `SpeechHud`, `Guide`, `Next` are changed; `Chart`, `MapHud`, `Sent` are new; `WayHud` is rewritten. `Guide.Mark` has a field more (`turn`), `SpeechHud.Line` too (`cls`).
- A journey's save has one key more, `chart`. An older save is read as before; its map begins at the stop in hand.
- `look.json`, `walk.map`: false turns the map off.
- `OnFoot` hides the fight's plates while he walks (`slate`). Whoever draws on `BattleHud` on foot must call it.
- Gone: `Mark*.ui` and the old small pictures of `Way/`.
- After a change in `map6.py`: `export lands|pieces|paper`, then `tools/way_ui.py`, then `tools/speech_ui.py`.
- The two skills `fight-interface` and `mock-tools` have a few lines on the road's makers.
- Scenes: `RoadScenes <folder> [splits | film]`. `tools/` in this folder has what drew the board and the GIFs (`scenes.sh`, `shots.py`, `board.py`, `film.py`; they work in `/tmp/y10-road`).

## Two faults of mine the tests found

What a day's last stop paid was not counted (it is told as night falls), and a fight lost right after a fire was not noticed. Both are held by `ChartTest` now.
