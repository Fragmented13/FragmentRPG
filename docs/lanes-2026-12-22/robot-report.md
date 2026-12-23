# Lane `robot`: break it before he does (Dec 22, 2026)

Branch `lane/t-robot` (worktree `/home/claude/wt/t-robot`), merged by the lead into `join/all` at e5b7aa1; what came after stands in the last section. Whole suite at e5da426: 1072 tests, 0 failures, 0 errors (without
TablesTest); the lead runs it on the join.

## The one command
`python3 tools/boot/boot_here.py trial` plays all trials one after another on the real server here (some two hours on a quiet machine); exit 0: nothing was found. One: `... trial crash`; several on one
server: `... trial home+bag+two`; with words: `trial monkey 3 20` (seed, minutes), `trial words admin 5`, `trial crash 7 4` (seed, moments), `trial old /a/folder` (saves of an older version), `trial foes unknown 6`. Beside
other servers: `BOOT_HERE=/tmp/mine BOOT_PORT=5611 BOOT_HEAP=1000m`. `--slow` names what of ours takes longer than a tick. Scripts: `world/Trials.java`; what is a player's own: `world/Own`; what his client shows:
`world/Robot`. After every script it is looked at whether all his things are in their slots, his mode, body and screen his own, camera, time and sky free, nobody of ours in his world, the land gone, the saved journey the same.

## Scenarios
| # | Scenario (trial) | What broke | What mended it | Seen on the server | Not covered |
|---|---|---|---|---|---|
| 1 | He quits: `quit`, `onway`, `home` | Quit on the way into a land: "a land is being made for you already" until the next start, the land stood half an hour. Quit in the loading picture, back within 30 s: the old connection's late end stopped the new journey. Back within a minute: nobody told him it is saved | 6426296, 436cadb | 12 kinds of moments, on the way into a land, between two lands: all his, the journey where it was | a question of an event (never reached before the limit); runs at home (`home` had its own fault, mended, not run again) |
| 2 | The server dies (`crash`), he leaves and it stops, his own game's way (`leave`), it stops with him in it (`stop`) | Killed within ten seconds after the hotbar was given back: neither file nor save had it (off hand and game mode too) | f92b24c, efc4de7, 488e458 (`Owed`) | `crash`: gate, a fight's beginning, a turn, a place, a fight at home, right after one: 0 faults. `leave`: six moments, all his things back | `stop` not run |
| 3 | He loses, he wins (`lose`, `won`) | nothing | | lost near, lost far from the fire, lost for good: page, home, no save, the next begins at the gate | `won` not run (the lead's robot won one) |
| 4 | He strays, stands still, walks back, digs in his bag, dies, presses anything (`back`, `still`, `bag`, `dies`, `monkey`) | What he moved from his bag into the hotbar that is ours was gone at the end | f92b24c, 09d5bcd: the game's own lock on the bag | `bag`, `dies` (six moments, then home): 0 faults | `back`, `still`, `--stray` not run |
| 5 | The wrong words (`words`, `pairs`, `switch`) | fight, run, walk, check could begin while a land was being made and were torn away or ran on in the journey; no way to change one's mind; `/rpg journey back` did nothing in a land without a journey | ed7d28a | `pairs`: the first seven pairs right, then the machine ran out of memory | `switch` not run |
| 6 | Everybody one can meet (`meet`) | nothing | | 15 events with every answer, 3 places both ways: 0 faults (before the folk came in). Picks: `PageTest` holds every form and card | the same with the folk there |
| 7 | The new enemies (`foes`) | One that joins in the middle and is not in his game had no body: nobody could aim at it, a fight without end | e97007f | | |
| 8 | Two players at once (`two`) | | | | not run |
| 9 | A save of 0.7.1 (`old`): 21 saves written by the 0.7.1 robot, every step | nothing | | five go on (WALK, FIGHT, FORK, PLACE) | |
| 10 | Time (`--slow`, by the processor) | see below | 04bc5f3, 0944bd0 | | |
| - | What nobody thought of (`broken`) | An error in a tick froze the screen; one in the rules at an order left a fight that takes no order; one in a voice, a sound or a light stopped the way on; a question lost between two steps was never asked again; a creature or a land's road that is not there ended the same journey again and again | f92b24c, e3bb457, 0efa40d, 760b284, 4408f68, 6426296 | frozen ticks, land without a road: home, saved, told | rules that break, lost question, unknown creatures: written, not run to the end |
| - | Orders by keys and clicks alone (`hands`) | nothing | | three fights, 118 orders, each taken where the picture showed the body | |

**The five worst of time** (work of the processor on the world's thread, `hands --slow`, before the mends): a fight's formation 246 ms the first time, worked out twice (now beside the thread, once); the band's coming
in 214 ms (once, as he arrives); a land's first road 151 ms (nobody is there yet); `/rpg journey` 91 ms (reading the rules, once); a chunk read for the road 77 ms at most, 49 times (a dry cell asked the store again: mended).

## First boot: what only his client can show
| What | How to see it | How to switch it off |
|---|---|---|
| The bag's lock: from the beginning of a fight or a journey to its end the inventory page should not open; number keys and clicks as before | Tab on the road and in a fight; at home again it opens | `look.json` `walk` `bag` false (what he moves into the hotbar then goes back into his bag at the end) |
