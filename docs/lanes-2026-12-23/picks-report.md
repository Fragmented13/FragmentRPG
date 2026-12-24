# Lane x4-picks: the band learns one by one, on foot (Dec 23, 2026)

Branch `lane/x4-picks`, worktree `/home/claude/wt/x4-picks`, 12 commits from `f0715a20`. Everything the page asks for is built.
**Nothing of it was seen in the game.** `main` had not moved when this was written; `git merge-tree` finds no conflict with
`main`, `lane/x1-pace`, `lane/x2-camera`, `lane/x3-heads` or `lane/x5-hawk`.

## What he meets
1. A level brings something. About a second after the picture is his again (a line being told is told to its end first, 4 s at
   most) his own hero's page opens, with **all** that hero has due, one page after the other.
2. The page closes and he is free. On the road the others come round before his eyes, about 5 blocks off and side by side; at a
   camp they sit in their seats. Over each who still has something stands `!` in the name's place, and the fork's pin with the
   name. Within 7.5 blocks they turn to him (a seated one turns the head). They do not trail him.
3. Under the bar: "Your band has something to show you." / "Nell and Otto have something to show you." / "Nell has learned
   something. Talk to her." The hand's plate: "Nell. Pick a card." (or "Pick what a spell becomes, then two cards."), or from
   farther off "Walk up to her, or press F from here."
4. F opens the page of the one he stands before (3.4 blocks), else the nearest one's. The picture is of that hero, in the strip
   right of the three cards. When all is picked the `!` goes, they cheer for 1.9 s and say one line, and come along again (at a camp they keep their seat).
5. Walking on (more than 16 blocks ahead on the road, or out past the clearing's edge by the road) opens what is left, one after another.
6. Before a night all of it waits at the fire: "Night falls. Go to the fire.", his own page when he is there, the stations after the last pick.

## The switch
`look.json` `walk.picks`: `"foot"` (default) or `"row"` (as until today); `-Dfragment.rpg.walk.picks=row` at the start.
Row differs from before in one thing: a journey saved at a pick puts him back at the stop he stood at, not one stop off.
The old upgrades (growth off) and a lesson for the whole band are asked at once, as ever: only growth's picks have a hero each.

## How it is made
- **Rules.** `Picks.first(seat)`, `Run.first`, `Journey.first/waiting/due/asked/after`; `Road.picks(journey, seat)`. The model:
  `growth.Asked`, `road_d20` `foot`. Without a call of `first` nothing changes, draw for draw; **no old fixture was made again**.
  Two are new: `growth_asked.jsonl` (100 bands), `growth_on_foot.txt` (21 journeys). Dealt cards are kept by seat and level, in the save too.
- **Foot.** `Next.Kind.LEARN`, `Guide.people`, new `foot/Fan.java` (where the others come to stand).
- **World.** New `world/Learners.java` holds the whole behaviour. `Motif.one` and `Shot.Frame.aside` are the picture; `Band` has
  `heeds`, `rejoices`, `sits`, `yaw`.
- **Voices.** One new kind, `learn`, two lines for each of the ten (`design/story/barks.txt`, then `tools/story_rpg.py`).
- **The robot** goes round to them, presses F from where it is, or walks on, in turn; `boot_here.py journey ... --learns
  talks|hurry|walks` holds it to one. `Trials` has two new moments: `DUSK` (sent to the fire, picks due) and `FREE` (among those who wait).

## Calls I made (Claude's, Dec 23; Angel's to overrule)
- **The stop is put behind the band before the first answer** (dusk falls, a feast is eaten), so that the next level's cards are
  due as well and a hero is asked for all in a row. This is what makes four visits out of eight pages. It changes no draw in seat
  order; on foot the numbers of a journey can differ from the row's, and the model plays them the same way.
- The mark is the name's own place with `!`, and the fork's pin: no new asset, no new `.ui` construct.
- The others come round before him (`Fan`). After a fight they stood 2 to 3 blocks beside him, so there was nobody to walk up to.
- At the end of a land they wait where the boss fell; the way into the next land opens after the last pick.

## One fault found and mended beside the task
- `Band.lies()`: whoever sat at a camp lost the sitting clip each time the plates were bound (after every station). They stay seated now.
- `Trials`: a trial took the second between two lands for "he is at home" and called it a fault. It waits for him there now.

## How it was checked
| Check | Result |
|---|---|
| `mvn -o test`, whole suite, at the last commit `6a8c1c68` | 1,176 tests, 0 failures, 0 errors, 2 skipped (`LandOnPaperTest`, not mine) |
| The pages of one hero on paper, all seven lands | 36 a land, none had to take a bad place |
| New: `PicksTest`, `FanTest`, and tests in `GrowthRunTest`, `JourneyTest`, `DayTest`, `LookTest` | in the suite: 1,711 questions of 100 bands draw for draw; 21 journeys line for line; a save after every call goes on the same |
| The model: `check_growth_d20`, `check_road_d20`, `check_d20`, `growth_runs_d20 --check` | 865, 80 and 4,200 pass, 0 fail; all five files as the model plays them |
| Boots here, 0 lines that speak of a fault each | a new journey through night 1; night 2 (two cards each); cards on the road at level 8, then night 2 of land 2 with a spell to let go; the same with a robot that walks on; the end of land 1 into land 2; row mode through night 1 |
| Trials here: `quit` (15 moments, `DUSK` and `FREE` among them), `dies`, `two`, `elsewhere`, `switch` | 0 faults each. `quit` ran before the others came round before him (`Fan`), the rest after |
| Trial `broken` | 1 fault, **and the same one at the base commit `f0715a20`**, so it is older than this lane and was left alone: see Open |

## What only his game can show
- Whether `!` over a head is seen at 5 blocks, by day and at the fire, and whether the pin beside it is too much.
- The hero in the strip beside the cards: on paper the face is clear of them in every land; his window may crop otherwise.
- The seated heads turning to him, and the cheer from a seat (the `victory` clip over a sitting one).
- Whether a second is right before his own page, and how the walk among them feels. The numbers stand at the top of `Learners` and `Fan`.

## What the lead must know to merge
- **OnFoot** is touched in few places: the field `learners`; `startAt`, `stepOn` (`begins()` first, `case PICK`), `follow`,
  `came` (LEARN); `picks(int seat)`; `night` split into `camp` and `night`, `settle(store, done)`; the WALK branch of the tick;
  `fire`, `use`, `used`; `ask`, `picture`, `subject`; `signs`; three small methods (`tells`, `tablet`, `telling`). `save`, `shut` and `hint` lost their `private`.
- `story.json` is generated: if another lane changed `barks.txt`, run `tools/story_rpg.py` after merging.
- For the status and the log: "Whoever has something to learn waits for him and he walks up to them (`walk.picks`; Learners, Fan);
  the rules can put one hero first (`Picks.first`)." The road's and growth's design text should gain "hero by hero", the
  decisions table a row as Claude's call, the `ship-build` skill the word `--learns`.

## Open
- **An older fault, not of this lane**: in `trial broken`, a fight whose rules throw at his order (the trial empties every hero's
  kit) stands in PLAYING for ever instead of sending him home. `Battle` was not touched here; I ran the same trial on the base commit and it says the same.
- Coop: nothing was done, as the page says.
- `/tmp/x4picks` (logs) and `/tmp/boot_x4` are leftovers and may go.
