# y5-screens: the interface

Branch `lane/y5-screens`, worktree `/home/claude/wt/y5-screens`, `join/090` (b3cd6ea7) merged in. For Angel's phone: `page_1.jpg` to `page_7.jpg` (cut from `before_after.png`), `first_page.gif`, `evolution.gif`, `die_twenty.gif` (our art only).

## What there is now

| Part | What he sees |
|---|---|
| **Great moments** | Victory, defeat, carried back, each land's name, a level: a crest that falls into place, light behind it, sparks. A calm version without motion. |
| **The die** | A stone that tumbles into a dish. Its ring shows what each number does. A 20 bursts gold, a 1 breaks. |
| **Whose turn, what a move does** | An arrow over the head, a tab on the bar. Under each enemy a raised move can hit: what the die needs, what the blow takes, a skull if it falls. Who is out of reach goes dark. |
| **The bar** | A cell says why it is shut: a lock with its level, the mana that is missing, a full charge in fire, an evolved spell in its own frame. |
| **Told blows, statuses** | A burning plate with a fuse and a shield for each hit that breaks it. Larger statuses with their counts. The boss has a plate with his head. |
| **Cards** | A frame for each class, the picture standing out of it, the metal says the step. A spell cracks open into its new form. |
| **Pictures** | 31 new ones by hand, one for each evolution and card that looked like another; the black hole painted anew. |
| **The road's pages** | Events, stations, the trader, the shrine, the night, the die's sheet: paper under a board, blue at night. |
| **New: the first page** | "Your band", when all are together at the gate: who he plays, who walks with him, what each has lost (the story's own lines, which nothing showed until now), three moves each, 3 lands, 30 stops, how many fights may be lost. |
| **The last page** | The same paper: how it ended, what each became, numbers that count up. |
| **New: a fifth spell** | "Learn Black Hole": the new one large, his four as they are now on keys 1 to 4, "Keep all four" on 5, a line that says what takes whose place. In the old run and on a journey. |

## Seen in his game and mended

| Flaw | Now |
|---|---|
| Red crosses (1,622 pictures) | All pictures together 46.2 M pixels of the 60 the test allows (they were 122.4) |
| The strip lay over a crest | It is away while a crest shows and says its word after it |
| Speech over the map and the turn's tab | Nobody speaks over the map or a page: the keeper's word and a talk wait and begin anew, a shout in passing is lost. In a fight the caption stands 6 units over the tab |
| Strip and speaker said the same | What a voice says does not stand on the strip |
| "Good against" someone out of reach | Only whom the move can reach now |
| "Let one skill go" was the old bar | The page "Learn Black Hole" (above) |
| A card's line ended in dots (Sanctuary, the die's question) | Lines are broken by the width the client draws; a fourth bold line where it is needed |
| "into a 18" | "into an 18" (8, 11 and 18), in every question about a die |
| "Hits one enemy" over "Two enemies" (Frost Bolt with Blast) | The words take the card's step in: "The one beside it takes half." The same for Torn Ground, Twin Mend and Cloudburst; the foot counts the same everywhere |
| The wrong cell was lit while Coiled Blow asked | The cell of the move that asks |
| "You win 10 gold." on the navy plate | It is the die's sheet: paper now, like every page of the road |

## How it was checked

- On the final tree, 27 test classes that touch what I changed: 201 tests, none failing (PageTest, UiMarkupTest, UiFitTest, AtlasTest, MomentTest, SpeechTest, WayHudTest, FoesHudTest, TurnTest, RoadTest, VoiceTest, MeetingTest, QuestionsTest, StarTest, DiceTest, ShotTest and others). **The whole suite was not run.**
- New tests: every new spell's page for five classes, plain and in every form; every move and evolution on its fight card with and without mana, no line cut; every die pair's question; foot and words over every spell, form and card; the first page for everyone of the story and in every way it comes in; nobody speaks over a page.
- `boot_here.py pack`: 0 faults. `journey --quick --until 2.1.2`: a robot walked the whole first land on the real server and into the second (538 s); the first page came after the meeting at the gate; the only line named as a fault is a sentence of the game's ("It could not go better"). It never reached a fifth spell, so that page has been seen by tests and pictures only.
- `new_to_client.py 3d0eedd`: nothing new.
- All 134 screens painted at 1920 x 1080. The only faults named are the flash over the text while a spell breaks, which is meant. About 40 looked at side by side, most of them before the last changes to the words.

## What only his game can show

1. The first page: whether 0.7 s after the last word at the gate is the right moment, and whether he reads it before he walks on (it stays 4 s at least, 14 s at most; a key, or five blocks after that, closes it).
2. How smooth the entrances run (a step every 45 ms), and whether a page hitches the first time.
3. Whether any line still ends in dots: I allow 4.5 % over our measure of the letters.
4. The lit cell while a blow asks, and "Learn ..." on a journey: no test plays those moments on a server.

## To merge

- Changed beyond the interface: `OnFoot`, `Voices`, `Speech`, `Saying`, `JourneyEar` (`calls` answers whether it was said, `speaks` is new), `Road.page()` (LEARN has a page), `Pages`, `Page.Learn`, `Deck.reaches`, `Lines` (the client's width), `Words.also`, `Flips`, `Input`.
- One commit changes 988 files because the whole kit was written anew by its own run. Nothing in it is meant to look different but the black hole and the shade over an enemy out of reach. The three things I made after that run (the titles, the shade, the black hole) were written by the kit's quick commands.
- Gone: `SashWide_*`, `Row`, `RowOn`, the tablet's stud.
- I left alone what you mend in `WayHud` and `OnFoot`: the strip as it closes, the map that does not fold, the card that stays. My edits there are `quiet`, `first`, `taken`, `crestUntil` and the call in `led`.
- The status, the build log and the skills `fight-interface` and `mock-tools` should gain what `TECH.md` says.

## Left out

- The events' names on their boards are in the game's letters, not in the title face.
- What a card adds by a second throw (Twin Flame, Odds and Evens) is on neither the foot nor in the words of the spell; the card itself says it.

A second round is not needed for the group as a whole.
