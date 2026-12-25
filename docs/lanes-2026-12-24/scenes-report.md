# Fourth round (Dec 24, night): the halves, a land's farewell, an elite's second

**Ready to join: `lane/y7-halves` at efd82ba7 (from build/090, with fe1f42e8 merged in).** Look at `board_4_1.jpg`, `board_4_2.jpg` (for a phone) and `halves.mp4`.

## First: the true sizes
- `Board.size` takes the look's own `scale` (clips.json) and only without one `StageTable.scale`: every film draws a body as large as the game does. To film one at another size: `-Dreel.scale.<name>=1.0` (in `JAVA_TOOL_OPTIONS`, in quotes).
- **`fits`** in a beat of `moments.json` (18 of them: every piece on or as a boss's body, and the sleeping bear): the piece was made for a body so tall; its size, `up`, `ahead` and `side` go with the body's height now. `SceneCue.piece`, `lies` and `Board` alike; `PiecesTest` holds the sum.
- What a boss wears from its half on goes with its box in the same way (`at: whole`, `tall` in worn.json).
- All sixteen entrances and falls looked at again at the true sizes, and the Guardian's three scenes at 0.65 and at 1.0: with `fits` everything sits as it did in the first films; no scene needed another number. The brown bear is now as large as the one it was (it would have been smaller).

## The halves: one sign on the body, from there to its fall
| Boss | In the rules from here on | What he sees | It wears | Its fall |
|---|---|---|---|---|
| Aberrant Brute | twice a turn | something in his belly kicks, left, right | light in the belly's seams | the belly bursts |
| Trork Chieftain, down | every hit critical | his crown is struck off, lies before him, a tusk broken | the crown lies there and shines | |
| ... up again | twice a turn, two dice | he jams it back on, two rings of heat | the crown, crooked | it is struck off and rolls to the band |
| Hedera | twice a turn | two arms of thorn break out at her shoulders and strike, one, two | both, over her | her bud shuts over them |
| Firesteel Golem | twice a turn | a plate flies off, the furnace beats, one, two | the open furnace | the other plates, the heart |
| Feastmaster ("enough") | throws the goblins beside him | a goblin looks out of a silver dish over his shoulder, the lid comes down, somebody knocks, twice | the dish, two ears under the lid | under his own table |
| Voidtaken Bear | twice a turn | two claws out of its back strike, one, two | both claws | they break off on the rift's edge |
| Void Guardian | **nothing new in the rules**: he is told once more what helps | the crust breaks from its chest, twice | the lines of light to the blade | the light runs along them |
| Great Void Eye | tentacles wither, twice a turn | two lids open in the air, an eye behind each | both eyes | the sky's lids |

2.6 to 2.8 s each. "Twice a turn" is shown the same way on the six whose moment it is: what comes strikes, beats or kicks twice. **A gap:** the Feastmaster strikes twice too, from a seventh of his health lost, and that has no moment; his is `enough`. Hedera, the Golem, the Bear and the Guardian had no moment there until now; the Eye had the general one.
Their lines (`moments.json`, `lines`, `half`) are mine and new for five: "She attacks twice a turn now", "It attacks twice a turn now" (two), "Pull the blade out and it helps you", "Its tentacles wither. It attacks twice now".
It is put on even where a click cuts the scene short, and where the run has shown the scene before. A freed giant loses it.

## An elite is met
A ring goes out from its feet, its word stands over it for 1.1 s, and its sign stays, small: Armoured two shoulder plates, Swift wings at its heels, Regenerating green shoots and small crosses, Vengeful a ring of red-hot thorns, Splitting a mask in two halves.
As the fight opens, 0.26 s apart; after a boss's coming in, before a stranger is shown. No picture of its own: the fight's eye stays.

## A land is behind them
When everybody has picked, the gate of the next land comes up 7 to 10 blocks before him, where he looks, stands shut for a breath, opens, and the light of that land stands in it. He walks into it and is there; at 4.2 s at the latest he is there anyway. His feet are free all the time. Where there is no level place for it he goes over at once, as before.
The strip says "Behind you: The Waking Wood. Ahead: The Golden Reach". In the lines you kept (`fought`, `looksOn`, `aim`, `over`, `Ending`) nothing is changed: it hangs on `nextLand`. In `SceneCue` I changed `piece` and `lies` (the sizes), not `shot` or `arc`.

**Checked.** 191 tests in 20 classes on the final state, 0 failed. `foe_takes.json` is written anew (the Chieftain's and the Feastmaster's takes have what they wear). `new_to_client.py 3d0eedd`: nothing new. Boots: `pack`, 0 faults, and `trial won` (the giant falls, the Eye, the journey is won), 0 faults, both on the final state; `journey jump 1 4 1 7` through the Chieftain and over into the next land (the gate comes up 9.0 blocks before him, 4 s later he is there), no fault line, one merge earlier. **No boot has shown a half**: the robots win by `/rpg win` before one comes. The logs do not say whether an elite was met. What the world does with them (`WornCue`, `whole`) is held by the films and the tests of the stage only. The whole suite was not run.

**Only his game can show.** Whether what a boss wears sits on the real body: it is drawn for the boxes in `clips.json` and looked at on stand-ins, and it does not follow a body's clip (the crown stands still while he swings his axe). How large the signs of an elite are at the fight's distance. Whether the light in the gate meets the change of the world well.

**Sounds**: the nearest there are (`half`, `iron`, `heart`, `roots`, `tear`, `snap`, `crack`; elites: Gift_Guard, Gift_Swift, Mend_Small, Gift_Fury, Frozen_Off). None is missing that I would ask for but one: somebody knocking under a silver lid (now the iron shield, low).

---

# Third round (Dec 24, night): how the eight bosses fall

**Ready to join: `lane/y7-falls` at 1bdb842f, build/090 merged in (5440a937, with q1-eyes).** Not begun, as you said: the halves, a land's farewell, an elite's second.
Look at `board_3_1.jpg`, `board_3_2.jpg` (for a phone) and `falls.mp4` (all eight; the last with its blow and the won scene after it).

| Boss | What he sees | What is left at the end | Fall |
|---|---|---|---|
| Aberrant Brute | the belly swells, light in its seams, it bursts: blades come down round him, a helmet, a boot, bones; small Void things run | the blades in the ground | 3.4 s |
| Trork Chieftain | his crown is struck off, rolls out of the dust to the band's feet, goes round itself like a coin | the crown | 3.5 s |
| Hedera | the bud she came out of shuts over her, withers from its tips, falls to dust | one small rose | 3.7 s |
| Firesteel Golem | the plates burst off, its heart rolls out and beats twice | a black stone, a thread of smoke | 3.4 s |
| Feastmaster | the leg rolls from his hand, his own table breaks under him, the feast comes down on him | his bell | 3.7 s |
| Voidtaken Bear | the Void's hide is torn off it into the gap, which shuts and breaks its claws | a brown bear, asleep, still there when he walks on | 3.5 s |
| Void Guardian (swords in it) | one flash, it stands hollow, it comes down; his plate's line then stands large | the heap, the sword, an eye that opens between the stones | 4.3 s |
| Great Void Eye | the sky's lids open, draw it in and shut, the lashes break | the sun through where the hole was | 3.9 s |

| You asked for | How it is |
|---|---|
| Known at a glance as that boss's own | each looked at in its own scene, through its own camera, five moments each, again after q1-eyes was merged |
| Nobody of the band before it, nothing of the interface | the lens (`fall`, `alone`) is moved back and up until no friend is in the picture before the boss; whoever struck it stands in their seat at the cut; ribbon, dice and numbers go. `ShotsTest` looks through that lens in the formations it lays |
| The fall begins clean | the first beat (`clean`): what burns or lies there, waves, props, chains, what is worn over a head are not seen from the cut on; if its company still stands, all that lasts comes back with the fight's own picture. q1's rule (rims down, wards folded) holds beside it |
| 3 to 5 s, a click ends it | 3.4 to 4.3 s after the 0.4 s stop of the blow; `MomentsTest` |
| Calm: no shake | none, and time does not slow; `MomentsTest` |
| The won scene from its last picture | the won scene begins in the very tick the fall ends, a cut to the band: no overview, no panels between; `MomentsTest`, and in films of five fights |

**The plates in the victory's picture** (your message of the evening). They came back with the scene's last beat, 40 ms before its end, and stood until he had his own eyes: about 0.4 s of the picture, by the times in the code. On the road a won scene leaves
them away now to its end, by its own beat, by a click and by the clock; the road shows them again when it asks him something (`Battle.parting`, `OnFoot.victory`). Not seen in his game. If they stood through the whole picture there, and not only at its end, it has another cause that I have not found.

**New besides.** Time slows for a sixth of a second before the last blow lands on a boss. The sleeping bear lies beside the way afterwards, so that he does not walk through it. A click on the fall that won goes straight on to the band (`SceneCue.cut`; read, not run: no robot clicks there).

**Two faults the boots found, mended and now held by tests** (`MomentsTest`): `/rpg win` told a Guard after the fall, so the clock gave camera, sky and panels back between fall and victory; and where a larva comes out of a voidtaken goblin
that fell with its boss, the fight goes on, but the fall had left the giving back to a won scene that never came.

**Checked.** 232 tests in 30 classes on the final state, 0 failed. `new_to_client.py 3d0eedd`: nothing new. Boots on this branch: `pack`, 0 faults; `trial won` (the giant falls, then the Eye, then the journey is won), 0 faults; `journey` through an ordinary fight and `journey jump 1 4 1 7` through the Chieftain, no fault line and nothing given back by the clock; the same for the Voidtaken Bear (`jump 3 2 3 5`) on f6c282e9, before the plates. The other four bosses were not met in a boot; they were filmed. The whole suite was not run.

**Only his game can show.** The bosses' own bodies in these falls (the films have stand-ins: whether the belly sits on the Brute's real belly, the crown on the Chieftain's real head, the plates on the golem's; the places were taken from
the heights the stage has for them); how the light of the Eye's fall looks under the game's own sun. That the brown bear has a clip `Sleep` is in our tech notes, read from the game.

**Sounds that are missing** (the nearest is used now): a bell that falls and rings out (the anvil) · a crown that rolls and settles (a coin) · a bud that withers (what goes to wood) · plates that burst off (an iron shield that breaks) ·
a sky that shuts (the great rift's strike). They are named under `sounds` in `moments.json`: another file there is all it takes.

---

# Second round (Dec 24, evening)

**The six things you named.** (The falls of the bosses, then not ready, are the third round, above.)
Look at `board_2_1.jpg`, `board_2_2.jpg` (for a phone) and `won_2.mp4` (the four ways of winning).

| You saw | What I did | What holds it |
|---|---|---|
| Two of the four hidden in every won scene | In the scene's first beat the band takes its places for the picture: side by side in one open arc before the lens, his own hero in the middle (of four, one of the two middle places). The banner stands beyond the right end, a trophy beyond the left; the great weapon behind them; the golden 20 at their feet. The four pictures are nearer than before, and hats and faces stay under the crest's dark | `ShotsTest.everyFaceOfTheBandIsSeen` (new): every mix of 1 to 4 of the five heroes, each of them his in turn, all won scenes, every trophy, as the scene begins and as near as it creeps: 371,520 points of faces, none hidden; whatever stands beside them is whole in the picture. The three sets are gone through, but `clips.json` has one box for all heroes and sets: hats and shields are not in it. In the films nothing covers a face |
| Ice, frost and statuses came along | The same beat takes everything away first: what is worn, ground, waves, props, shots, guests, whoever is still on the way home (`SceneCue.clean`) | the films; not seen in his game |
| The banner before his eyes; he looks at his band | He stands in his seat again, looks along the way out of the clearing, and the picture is cut to his own eyes, not flown to. Banner and trophy are put beside that way: 4.5 to 6.6 blocks off, 41 to 56 degrees to the side (his picture is 96 degrees wide), on free ground, nobody nearer than 1.7; with no such place they go (`OnFoot.looksOn`) | boots: eight won fights in the logs, "1 (or 2) things of the scene beside it, 0 had no room" |
| A hero walks out of the picture, an empty picture | From the moment something is shown on a hero nobody of the band moves until the lens is in his eyes again (`Band.halt`). The picture lets go when the last thing in it has closed; before, it waited for the ring of the gathering (up to 0.9 s) and 0.12 s more | "Linnet shows Firefly, 2633 ms" in a boot; the holding still is not proven by a test |
| Bar and card stay up at `/rpg win` | Whenever a scene puts the panels away, bar and card go too (`SceneCue.panels`) | read, not run |
| `PiecesTest` red (Rock) | The 92 shown as they look now: 44 more things of the pack taken in, most of them z1's (wasps, two coins, horn, cottage, maw, stakes, stone hands, ram, red cloth, snail, columns of sun ...); a thing may be turned from the eye (`turn`), so that a harpoon or a row of stones is seen from its side | `PiecesTest`; all 92 looked at on sheets, eighteen of them a second time |

**Checked.** On the merged branch (with your f0d5b04d) 179 tests in 17 classes, 0 failed (Shots, Moments, Pieces, StagePlayer, Bar, Sound, Journey, WayHud, Voice, FormSheet, Takes, FoeTakes, Between, Room, Steps, PropAssets, Evolved);
on the final state (ac7a02bd, your 17ef5f46 merged in) Shots, Moments, Pieces, Between, StagePlayer and Journey again: 83, 0 failed. `new_to_client.py`: nothing new. Boots: `journey --quick --until 1.3` on the final state, no fault line; `trial quit` and `pack` on 5ae3a2b5 (before the two merges), 0 faults each. The whole suite was not run.

**What only his game can show.** Whether the friends are seen to slide into their places in the first pictures (they are moved two ticks before the cut); whether his head has turned when his own eyes come back (the cut waits 120 ms for it).

---

# Lane y7-scenes: the moments between the blows

Branch `lane/y7-scenes`. (First round; the second is at the top.) Look at `before_after.png` (tall, for a phone), `victory.mp4`, `bosses.mp4`, `growth.mp4`.

## What there is now
| Moment | Before | Now |
|---|---|---|
| A fight is won | One word, the camera behind their backs | The band before the lens; their standard, the winner's weapon or a golden 20 comes down between them, taken in turn; light goes up; the crest falls above. 1.45 to 1.6 s, then he walks and **what was won bursts up and flies to them** |
| A mini boss, a land's boss | The same word, longer | What it leaves (tusk, bell, crown, eye, fist, rose, heart, claws) drives into the ground beside them, then the standard; 3 s and 5 s, the eye goes round them when the crest has gone |
| A level | A page | As its crest lands a ring of light in their own colour runs up each of the band, one after another; he goes on walking |
| A spell evolves | A card | As the page closes: the element gathers, breaks, and what the spell is now stands there. **All 92**, each a look of its own, from its element and its own model where it has one. 2.6 s or a click |
| A boss comes on | Six of eight walked up by the same two scenes | Eight entrances: a wall of logs he walks through; a bud of roots; plates that fly home; a table that breaks; torn air; a crust of moss and stone; an eye in the sky; the Brute's belly |
| A land begins | Its name | Its gate (three kinds) stands shut and opens as the name falls; the band's new things before it; then the map |
| Night and day at the camp | The hour | The lamps come on one after another as he comes near, the fire leaps up as he reaches it; they go out when camp is broken |
| A hero falls, stands up | The body | A cut stone of their colour turns over them, a ring of light under it; it rises and opens as they stand up |
| The band is beaten | A word | Their standard shivers, leans and goes down among them, their stones burn on, dusk (3.4 s). Then where they were carried to: the fire leaps up, the others kneel round it, and get up one after another as their stones do. It keeps him from nothing |
| The journey is won | A page | The last gate opens behind the band, their standard, ten lights round them, and **what one of them had lost, given back**: the thing that then stands on the shelf at home (eleven of them, by `lost3.py`), and a line in the chat says whose. 6 s or a click; it stands on behind the page |

## How it was checked
| Check | What it said |
|---|---|
| Films without the game: every victory, all eight entrances, the defeat, through their own camera, and with the real crest laid over them; all 92 evolutions and the five levels as sheets, each looked at | three to five rounds for the victories, two to three for the rest |
| `ShotsTest.theBandStandsUnderItsCrest` (new): in 144 formations no face of the band stands above 46 % of the picture's height and no foot below 98 %, as a won scene begins and as near as it creeps; the crest's dark ends at 43.5 % | holds |
| `t.sh`, 18 classes on the final state (BetweenTest and PiecesTest are new; MomentsTest, ShotsTest, StagePlayerTest, BarTest, SoundTest, PropAssetsTest, JourneyTest, VoiceTest, StepsTest, WayHudTest, FormSheetTest, FxAssetsTest, MotesTest, CampTest, LookTest, EvolvedTest) | 188 passed, 0 failed. After it one more commit of `join/090` came in (`FormCue` only): compiled, not tested again |
| `python3 tools/new_to_client.py 3d0eedd` | nothing new: 0 things his client has never read from us |
| `boot_here.py pack` (port 5707) | 0 faults, exit 0 |
| `boot_here.py journey --quick --until 2.2` | 0 lines that speak of a fault, exit 0: the gate stood, a level rose, the camp had nine lamps, the fire woke, "Mage shows Meteor, 2620 ms", dawn, the road on |
| `boot_here.py trial lose` | 0 faults: "carried back: 3 of them get up" |
| `boot_here.py trial won` | 0 faults: "the journey's end is shown, 6000 ms", "What Otto had lost was at the far end: his place. It goes home with you.", the page, home |
| `boot_here.py trial quit` | 0 faults, 559 s (before the mend: 2) |

**Two faults of mine that the trials found, mended**: a won fight was over the tick its scene was, and whoever quit in that instant found another save (it stays a fight for 200 ms again); and the won run was written down only after its last scene, while the save is deleted at once: quitting in those six seconds would have lost the run. It is written down first now.

The whole suite was not run (the lead does). **Nothing of this has been seen in his game.**

## What only his game can show
- Whether the pictures hold in a real clearing: trees behind the eye, a slope under the band (`Shots.band` tries places round the wanted one; where there is none the scene plays from the fight's own eye).
- How a gate of ours (4.1 blocks high, nothing solid) looks beside the game's rocks at a land's first clearing, and whether he likes to walk through it.
- Which blocks are taken for lamps in a camp: every block whose name has Lantern, Lamp, Torch, Candle or Brazier in it within 14 blocks of the fire, nine at the most (`Between.LAMP`).
- The hawk, the sun and the other guests shown again for an evolution: as large as in a fight, never yet seen beside a hero in the game.
- Sound: today's roles are used (`blow`, `crack`, `level`, `evolution`, `find`, the stone that rises for a gate). Lane y8's names go in where these are said.

## What the lead must know to merge
- **Trophies in the camps are lane y9's** (`camp6.py`: they hang on the camp's board from the night after). I built none there, so that nothing stands twice. What comes down in a won scene is the same thing, larger: for the Brute I made his fist and for the Guardian its crowned helm to match theirs. Not alike in every line: Hedera (their pink flower, my dark rose), the Bear (their paw, my claws in a stone).
- What starts together: the crest of a victory or a defeat with its scene (same cue time, `StagePlayer.ended`); a level's crest with the ring (`OnFoot.level`); a land's crest with its gate (0.9 s). If one of those times moves, the other must: they are named in `TECH.md`.
- `OnFoot`: `picks`, `note`, `tells`, `fought`, `over`, `camp`, `clearSite`, `begin` have one line or two of mine each; the rest is in classes of their own.
- **What the client is given at once** (`reel6.py cost`): a victory 7 to 13 models and 158 to 298 nodes at its worst moment, most of them what the last blow left; an entrance 1 to 4 models, 22 to 89 nodes; an evolution 71 nodes on average, 134 at the most (Every Arrow); a level for four 240; a gate 36 to 46; a camp's nine lamps and its fire 121; the journey's end 261. The models of this lane are 9.6 MB of the pack.

## If there is a second round
1. The Brute's half and his fall are as they were; he is the first boss anyone meets.
2. A won land has no farewell of its own: the road goes on with a line. The gate could close behind them.
3. "His friends come to him": they cheer after him, from where they stand; nobody walks over in a won scene. "Who carries whom": nobody carries anybody, there is no such clip; they kneel and get up.
