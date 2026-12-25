# r1-card: what an enemy does, on a card of its own

Branch `lane/r1-card` (worktree `/home/claude/wt/y5-screens`), commit 152b03bd, `build/090` of 23:13 merged in. For Angel's phone: `before_after.png`, `crest.gif`, `card.gif` (also as mp4; our own films and stand-ins only). Tools and notes: `TECH.md`, `tools/`.

## What there is now
| Before | Now |
|---|---|
| **An ordinary enemy, met for the first time**: the game's event title; its sentence ran off a strip that was too short, gold on snow, the name about 13 px | A card of our own at the picture's foot, where the skill bar stands: its head breaking out of a ring before the red pennant it has in the turn rail, its name, one line for what it does and, a moment later, one for what to do about it, that part in gold. 36 px on a screen of 1080 |
| **A boss comes in**: the same strip | A crest as great as a victory's, in the enemies' red: it slams down, a burst, a ring, turning light, embers; his head before a sun of iron, his name on a ribbon, his sentence on a strip as wide as its words. Bronze for a land's boss, steel for a mini boss. All eight |
| **A boss's half, his knees, the giant's fall** | The smaller card with his own ring, without the slam |
| The body stood low in the picture, its feet at the edge | The two shots `whole` and `belly` look lower on it: an ordinary enemy stands whole over its card, a boss's face is always over his crest |
| The band's captions stand in the same place | Nobody speaks while a card stands: the keeper's word and a talk wait, a shout in passing is lost |

It comes with exactly the beats `"do": "title"` of `moments.json` and stands 250 ms longer than its beat says, because the game's title did too (its fading). A click that cuts a scene takes it along (`Held.Thing.TITLE`). With motion reduced it is there and goes. `look.json` `kit.titles: false` brings the game's own title back; so does an enemy the kit has no head for.

## The sentences I changed, and why
All 36 were read against what their cards say in `foes.json`, the tricks I doubted also in `rules/foes.py`. Every one now ends as a sentence does. What stands between two stars in the file is gold.

| Enemy | Was | Is | Why |
|---|---|---|---|
| Wolf | with a friend ... Kill the friend | with a **partner** ... Kill the partner | "friend" is one of the band everywhere else |
| Trork Warrior | leaves itself open | hits often. It's just as easy to hit | says what it means: both roll two dice |
| Ghoul | Rend numbs a hero | leaves a hero only Strike and Guard | "numbs" was explained nowhere |
| Skeleton Archer | breaks its bones | does double damage to it | plain |
| Trork Sentry | walks to the front to fetch it | fetches it from the front. Hit it there | it did not say what to do |
| Mosshorn | If you guard | Guard in front | only the front hero's guard counts |
| Goblin Scrapper | when a friend dies | when another enemy dies | as with the Wolf |
| Goblin Lobber | it drops it on its friends | the bomb hits its own row | two times "it" |
| Goblin Miner | its pick gets stuck | its pick sticks: hit it then | what to do |
| Goblin Guardian | before the others | in front of the others | "before" reads as time |
| Goblin Mace | (nothing to do) | 5 hits stop it | the number is its card's, a test holds it |
| Void Crawler | Guard | Let that one guard | who |
| Voidtaken Goblin | A critical hit stops that | Finish it with a critical hit | only the last blow counts |
| Void Spectre | Swords only graze it | Swords and arrows | untrue for a Ranger |
| Void Eye | Stares at whoever hit it last | Whoever hits it last gets hit more often | a stare says nothing |
| Void Guardian | strike the blade in it | every hit pulls the sword out | nobody can aim at a blade |
| Great Void Eye | It sat in the giant's chest | Its tentacles stop your swords. Use spells and arrows | it taught nothing |

Left as they were but for the full stop: the other thirteen ordinary ones, the Brute, the Chieftain, Hedera, the Golem, the Feastmaster, the Bear.

## How it was checked
| What | By | Result |
|---|---|---|
| Every sentence whole on its card or strip, by the letters' own widths and 4.5 % more for the client | `TitleTest` (new), 49 titles on the joined tree | the longest line 847 units, the plate takes 908; the longest strip 962; nobody has a third line |
| Whom a title is about is seen over it | `ShotsTest.itsTitleNeverLiesOnItsFace` (new): every room of the lands, every scene with a title | as he comes in, a boss's chin ends at 0.43 of the picture's height at the lowest, his crest begins at 0.58; in his other moments his chin ends at 0.58 at the lowest, a card begins at 0.80; an ordinary enemy's feet end at 0.73 |
| How long all the words stand | `TitleTest` | an ordinary enemy 2.5 s; a boss's crest 1.5 to 1.8 s; his other lines 1.3 to 2.3 s |
| Commit d352feaf (`build/090` of 23:13, with r3's sounds and y7's halves in it) | TitleTest, MomentTest, MomentsTest, ShotsTest, AtlasTest, UiMarkupTest | 62, none failing; after the last mend (152b03bd) TitleTest, MomentTest, UiMarkupTest again: 34, none failing |
| The joined tree two merges earlier | the same and PiecesTest, UiFitTest, SpeechTest, VoiceTest, StarTest, TurnTest, StagePlayerTest, BarTest, LookTest | 119 and 48, none failing. **The whole suite was not run** |
| `boot_here.py pack` on that tree | | 0 faults, exit 0 |
| `new_to_client.py 3d0eedd` | | nothing new |
| All pictures of the interface | `tools/atlas.py` | 52.5 M px of the 60 allowed (they were 46.2) |
| Looked at | all 49 titles, spread over grass, earth, snow and night; four of them over the stills of his game (for my eyes only, before the card grew); the entrances over our films; two films step by step | |

## What only his game can show
1. **Whether 1.5 s is enough for a boss's sentence.** I kept the beats as they were, as asked. If it is short: `ms` of the `title` beat, and `length` and `panels` of its scene in `moments.json`.
2. The seam of the plate's two pictures at his window's odd scale (1.35 px a unit). They are cut from one painting and lie over one another by 60 units at the least.
3. The new look of `whole` and `belly` in a real place: with a slope before the enemy its feet may be behind the card.
4. That nobody speaks under a card: the hush is one line in `Voices.tick`; no test plays it on a server.
5. The entrances were made for the old framing of `belly`: what stands high in the air there (the Golem's plates, Hedera's petals) is cut by the picture's upper edge for a moment.

## To merge
- **`build/090` still lacks two commits of mine**: 152b03bd (`Title.SHORTEST`: on the three shortest cards, the Brute's belly, the Eye's half and the Guardian's fall, the plate's notched end was filled in) and 4d0f4ce0 (tests only). They merge without a conflict.
- The kit was written with `kit6.py export` for the new pieces alone; a full `kit3.py` run makes them too (`kit6.pieces` calls `foe6.pieces`), which I did not run.
- The skills `fight-interface` and `mock-tools` and the tech notes should gain what `TECH.md` says.
