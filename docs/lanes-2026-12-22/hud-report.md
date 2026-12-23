# hud: the interface (lane A3)

Part 1 (the fight) is on main since 0a86da6. Part 2 (what stands between the fights) is `lane/a3-hud-part2`, worktree
`/home/claude/wt/a3-hud2`. Facts for the tech notes: `TECH.md`. Boards: `boards/part1_fight.png`, `boards/part2_pages.png`.

## Part 2: made
| Piece | What it does now |
|---|---|
| A page for a question | A pick is large cards over the dimmed world; an event, a station, a trader is rows at the right, so that the place stays in sight. `Asks.page()` gives plain data (`stage.Page`), `world.PageView` draws it. The choices and their order are the question's own |
| Evolutions | One question where there were two: the hero's spells on top, the 2 or 3 forms of the picked one below. The road's keys follow: spells first, then forms |
| A press that has nothing to do | The number of the spell that is open does not move the page on. It sends a wave through the forms (each lifted into its gold frame, its number lit) and the line under them now reads "Now pick what it becomes: 5 to 7". A click beside everything sends the same wave; on a page of rows the numbers light one after the other. One rule for the journey and the run: `Roadside.does` |
| Card picks | The step it gives now is large. Small under it: the steps the hero has ("Has") and those to come. The button looks again: free once in a land, then for a torn page |
| Paintings | 157, each its own: 92 evolutions, 50 cards, 15 pairs. They show on the picks, and an evolved spell's on the bar, its card and the ribbon too |
| Events | A row an answer: what it does, whose die it is, and the number the die has to show (the same number its text says) |
| The die in sight | It turns, lands, and says how it went and what came of it. A click or a number key says it is read |
| What was found | The same tablet. Only for a die or something won: a first blow or a night's task stays on the walk's own line |
| The night | What each does stands beside their plate. The road out opens one page: who does what, and what a free hero could still do |
| The end of a run | Who walked it, every spell that changed, three numbers. Won: "The road is yours". Lost: "Carried home" |
| Names | The rules say "The Mage loses 6 health", the screen says Quince |

## What the lead has to know
1. **The board shows GROWTH=2. The played set (`Rules.play()`) still has GROWTH 0**, so in the game these pages show the first
   cards ("Your shields hold 10% more"), with a small cell picture and no painting, until `/rpg rules growth on`.
2. Nothing of this has been booted or seen in the game. First thing to do there: `/rpg check 30` in a world that may be lost. It
   shows every page in turn, about a minute, without a run.
3. **Boot nothing with a15f47f's pages and the old robot.** `JourneyCheck` pressed a choice's number and then clicked at nothing. On a page
   that click puts the card back, so it would have raised and lowered one card until the time was up; an evolution it would have
   turned for ever. Found by reading, mended in 9878557: it presses the number twice, takes a form and not a spell, and clicks away what it was
   told. It now needs about half a second more a question and a second and a half more a card, so give it a longer
   `-Dfragment.rpg.limit` than the 140 s it has by itself.
4. `WayHud` cuts a long line with the letter U+2026. Our markup test allows only ASCII, a middle dot and a double angle quote,
   because nobody has written down that the client takes more. The questions now end in plain dots.

## How it was checked
- The whole suite on 9878557, with main 3902810 in it: 988 tests in 97 classes, 0 failures, 0 errors, 0 skipped (15:52 min; without `TablesTest`,
  which Maven's wrapper leaves to the lead).
- The suite first ran without an end: two simulated players answered an evolution as the two questions it was, and only turned its page
  (`SimTraveller.pickByRoad`, `UiMarkupTest.play`). Both take the form now. `UiMarkupTest` also still asked for "Which spell changes?" and
  "Another spell", which are gone: take that line from this branch when you join.
- `PageTest` (16 tests): all 92 evolutions, every card at every step, every question of ten whole journeys and every die of twelve,
  a night, the ends of played runs. Nothing cut, nothing on a frame, at 1280x720, 1920x1080 and 2559x1461; the parts of a page are the
  question's choices in their order; a click finds what is drawn; a row's number is its text's; no two paintings are the same file.
- `UiCommands`: every command a page sends names an element that is there, a texture the kit has, and one of the seven properties
  the code has ever set in his game.
- `tools/hud_proof.py`: 63 scenes written from the code of 9878557 at the three sizes, 0 faults each.
- By eye: the pages, all 157 paintings (eight done again), the board at phone width.
- Not tested: `Tablet`, `Asking` and the hooks in `OnFoot` and `Battle` against a running server. They compile and were read.

## First boot: what only the client can show, and how to switch it off
**`look.json` kit.pages `false`** switches all of part 2 off: every question is on the bar again and nothing is sent to a page's element
(tested over a whole run and a whole journey). Never take a file out of `BattleHud.FILES` or `PAGES` instead: the code would still send to it.

| New | Built from | If it goes wrong |
|---|---|---|
| Four more files in the HUD (`Panel`, `Tell`, `Pick`, `End`): 871 elements beside the fight's 959 | constructs his client has shown | kit.pages false |
| The wheel of light behind an evolution, a `Sprite` | seen only in the fishing plugin's reel bar | kit.pages false |
| `Art_` and `Mat_`: one file, no @2x beside it | the fishing plugin's kit has 38 such | kit.pages false |
| Words, numbers and dice as indexed pictures with soft edges, the fight's among them | as Hytale's own icons are; ours never seen | `kit3.py`: empty `SOFT`, export again |
| Cards rise in, a taken card goes to the middle: anchors moved in six steps | as the bar slides | `PageCue.IN`, `GO`, `STAND` |
| On a page a choice is taken by its own key again or a click on it; a click beside it lowers it | keys and clicks as they are read today | kit.pages false |
| The wave: anchors, a frame shown and hidden, a number's picture, in 16 steps over 640 ms (in check 30 after the forms of Frost Bolt) | as a raised card is drawn | `PageCue.POINT`, `WAVE` |

From part 1, still open: marks over the heads (kit.intents `"list"`), our own blow numbers (kit.numbers `"game"`), lines with words of two
colours (`Lines.RUNS` 1), heads cut by a mask (kit.heads). Not known: the head squares of Trork Chieftain, Trork Doctor Witch and
Zombie_Aberrant_Big; their whole picture shows.

## For whoever goes on
- A picture is a row in `design/render/pictures.json`, then `python3 design/render/kit3.py only Art_<Key> Mini_<Key> Skill_<Key>`. A new
  form or card without one fails `PageTest`.
- The pack grew by 3.3 MB of pictures. The jar of 9878557 is 16,285,975 bytes (0.7.1 was 10.68 MB):
  over 16 MB one has not gone through to his PC in one piece before, so split it as the fishing plugin's notes say.
- Not done: the band's own page (its old draft is gone from the pack, it was never shown), and pages for the first question of a run, doors and
  rests, which stay on the bar.
