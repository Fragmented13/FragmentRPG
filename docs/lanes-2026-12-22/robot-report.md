# Lane `robot`: break it before he does (Dec 22, 2026)

Branch `lane/t-robot` (worktree `/home/claude/wt/t-robot`). The lead merged it into `join/all` at e5b7aa1 and at 0a5e5e0; **what came after 0a5e5e0 is in the section "After the last join"; as of 21:17 EST it was not in `join/all` yet. The branch stands at dcd88de.**
The whole suite ran last at e5da426 (1072 tests, 0 failures, 0 errors, without TablesTest); from then on, as asked, only the trials of what was changed.

## The one command
`python3 tools/boot/boot_here.py trial` plays all trials one after another on the real server here (some two hours on a quiet machine); exit 0: nothing was found. One: `... trial island`; several on one
server: `... trial home+bag+two`; with words: `trial monkey 3 20` (seed, minutes), `trial words admin 5` (moments), `trial crash 7 4` (seed, moments), `trial old /a/folder` (saves of an older version), `trial foes unknown 6`,
`trial meet place`, `trial walk 33980 2 eating bold` (a land's seed, steps, what the first ones do, walked into). Beside other servers: `BOOT_HERE=/tmp/mine BOOT_PORT=5611 BOOT_HEAP=1000m`; `--limit 1500` for a longer one; `--slow` names what of ours takes longer than a tick. Scripts: `world/Trials.java`; what is a
player's own: `world/Own`; what his client shows: `world/Robot`. After every script it is looked at whether all his things are in their slots, his mode, body and screen his own, camera, time and sky free, nobody of ours in his
world, the land gone, the saved journey the same.

## Scenarios
| # | Scenario (trial) | What broke | What mended it | Seen on the server | Not covered |
|---|---|---|---|---|---|
| 1 | He quits: `quit`, `onway`, `home` | Quit on the way into a land: "a land is being made for you already" until the next start, the land stood half an hour. Quit in the loading picture, back within 30 s: the old connection's late end stopped the new journey. Back within a minute: nobody told him it is saved | 6426296, 436cadb | 12 kinds of moments, on the way into a land, between two lands: all his, the journey where it was | a question of an event (never reached before the limit); runs in his own world (`home`: the trial's own fault is mended, not run again) |
| 2 | The server dies (`crash`), he leaves and it stops, his own game's way (`leave`), it stops with him in it (`stop`) | Killed within ten seconds after the hotbar was given back: neither file nor save had it (off hand and game mode too) | f92b24c, efc4de7, 488e458 (`Owed`) | `crash`: gate, a fight's beginning, a turn, a place, a fight at home, right after one: 0 faults. `leave`: six moments, all his things back | `stop` not run; a crash on the island |
| 3 | He loses, he wins (`lose`, `won`) | nothing | | lost near, lost far from the fire, lost for good: page, home, no save, the next begins at the gate (before home was joined). `won` and `lose` on the joined code: the page, the island with its stone, his own world with all his things: right (the one fault of `lose` was the robot's own steps, dcd88de) |  |
| 4 | He strays, stands still, walks back, digs in his bag, dies, presses anything (`back`, `still`, `bag`, `dies`, `monkey`) | What he moved from his bag into the hotbar that is ours was gone at the end | f92b24c, 09d5bcd: the game's own lock on the bag | `bag`, `dies` (six moments, then home): 0 faults; `monkey`, five minutes at random with six quits: 0 faults | `back`, `still` not run; `bag` with the lock switched off |
| 5 | The wrong words (`words`, `pairs`, `switch`) | fight, run, walk, check could begin while a land was being made and were torn away or ran on in the journey; no way to change one's mind; `/rpg journey back` did nothing in a land without a journey | ed7d28a | `pairs`: the first seven pairs right, then the machine ran out of memory | `words` and `switch` not run; the last eight pairs of `pairs` |
| 6 | Everybody one can meet (`meet`) | nothing | | 15 events with every answer, 3 places both ways: 0 faults (before the folk came in). Picks: `PageTest` holds every form and card | the same fifteen with the folk there and as they are on the joined code |
| 7 | The new enemies (`foes`) | One that joins in the middle and is not in his game had no body: nobody could aim at it, a fight without end | e97007f | | the trial began once, reached its first fight (a Trork Chieftain) and was stopped for something more urgent: of 39 enemies none was met to the end |
| 8 | Two players at once (`two`) | | | | not run |
| 9 | A save of 0.7.1 (`old`): 21 saves written by the 0.7.1 robot, every step | nothing | | 14 of them go on on the joined code, one of every step | |
| 10 | Time (`--slow`, by the processor) | see below | 04bc5f3, 0944bd0 | | |
| 11 | Home, the island (`island`, new) | Read in the joined code: whatever began while the island was being put up was torn away; `/rpg home`, or `home back` after the gate, while a land was being made: the land pulled him out again; who quit on a journey begun at the gate was led to the island by the next one, wherever it began; a journey called off and then asked for again never came; a walk begun on the island led back to an island that was gone. Found by the trial: a walk's land that he never entered stood on | 2e224a4, a5ede40, 483d145 | there and back, quit there twice, fell off it, keys and clicks there, out through the gate and back to it, quit on that journey and while its land was made, nine pairs of words at once, called off and gone after all: all his things right; the one land left standing is 483d145 | a fight on it (by the gate it is refused in words, which is right); a crash on it; a guest; stages 2 to 5; `island` once more after 483d145 (compiled) |
| - | What nobody thought of (`broken`) | An error in a tick froze the screen; one in the rules at an order left a fight that takes no order; one in a voice, a sound or a light stopped the way on; a question lost between two steps was never asked again; a creature or a land's road that is not there ended the same journey again and again; **on a slow machine the band was refused at the gate and the journey ended as it began** | f92b24c, e3bb457, 0efa40d, 760b284, 4408f68, 6426296, 0a5e5e0 | ground that takes nobody yet, or at all; frozen ticks at three moments; a lost question: home or on, saved, told | a broken fight in the middle of an evolution |
| - | Orders by keys and clicks alone (`hands`) | nothing | | three fights, 118 orders, each taken where the picture showed the body | |

## After the last join (0a5e5e0)
| Commit | What it is | Proof |
|---|---|---|
| 28ee943 | `join/all` at 3a7c2d4 (0.8.1 with home) merged in, no conflicts | |
| 2e224a4 | the way home tears nothing away (`Journeys.away`, asked by fight, run, walk, check, journey and home; `Homes.left` as he quits; `Walk` goes back where he came home from) | `island`, `won`, `lose`: see the table; 64 small tests of home, the road's questions and the owed files |
| a5ede40 | called off and gone after all: the land under way is his (one line in `Journeys.go`) | the last step of `island` |
| 483d145 | a land made for a walk he never entered goes away (`Walk.go`) | compiled; found by `island`, not run again |
| dcd88de | the journey robot's steps (`JourneyCheck.go`): it went to and fro nine blocks before a pack on the clearing's far side; the game was right | `walk 33980 2 eating bold`: stuck 90 s before, met and fought after |
| 7a638c1, b4eae7e, 8f5b444 | trials only | |

**The five worst of time** (work of the processor on the world's thread, `hands --slow`, before the mends): a fight's formation 246 ms the first time, worked out twice (now beside the thread, once); the band's coming
in 214 ms (once, as he arrives); a land's first road 151 ms (nobody is there yet); `/rpg journey` 91 ms (reading the rules, once); a chunk read for the road 77 ms at most, 49 times (a dry cell asked the store again: mended).
On the joined code, on a machine seven times overloaded (`monkey --slow`): the band's coming in 194 ms, a chunk read for the road 155 ms at most and 14 in the middle (in a land that is being made), the first strike's first
voice 127 ms (once), the first page of a journey 126 ms (once), a journey's tick 60 ms at most and a fight's 53, both 3 to 10 in the middle.

## First boot: what only his client can show
| What | How to see it | How to switch it off |
|---|---|---|
| The bag's lock: from the beginning of a fight or a journey to its end the inventory page should not open; number keys and clicks as before | Tab on the road and in a fight; at home again it opens | `look.json` `walk` `bag` false (what he moves into the hotbar then goes back into his bag at the end) |
