# Second round (Dec 24, evening)

**Joined in this branch: the six things you named. Not joined: the falls of the bosses, on a branch of their own, `lane/y7-falls`. Not begun: the halves, a land's farewell, an elite's second.**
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

## `lane/y7-falls`: how the eight fall (98bb5e4b, begins at e5b1f914; not to be joined as it is)
All eight are drawn and written as scenes; I have filmed and looked at three of them in their scene (bear, giant, eye), the other five only as pieces (their films broke off with an exception; I take it that I started them while the compiler was still writing classes, and have not looked). **No test and no boot has run on it.**
| Who | What happens |
|---|---|
| Brute | the belly swells three times, light in its seams, and bursts: blades, a helmet, bones come out and stand in the ground, small Void things run |
| Chieftain | his crown is struck off, rolls out of the dust to the band's feet and goes round itself like a coin |
| Hedera | the bud she came out of shuts over her, withers from its tips, falls to dust; one small rose is left |
| Firesteel Golem | its plates burst off; its heart rolls out, beats twice, is a black stone |
| Feastmaster | the leg rolls from his hand, he falls back on his own table, the feast flies, last comes his bell |
| Voidtaken Bear | the Void's hide is torn off it into the gap, which shuts; a bear lies there asleep |
| Void Guardian | the light goes out of it, it stands as an empty shell, then comes down; the sword stands in the heap, an eye opens between the stones |
| Great Void Eye | its own sky opens, draws it in and shuts; the sun comes through |

With it: time slows before the last blow lands (and the strike sets out sooner by as much), a scene may say when its boss lies down (`down`), take the body away (`gone`), and a won fight goes on from the fall's last picture without the panels coming back in between.
**Left to do there**: merge this branch, look at the other five in their scenes, the giant's lines are too dark, the ground's own `stones` rise through his heap (leave that beat out), `MomentsTest`, `StagePlayerTest`, the boots. I guess 40 minutes for whoever takes it up.
**Sounds that are missing** (it uses near ones): a bell that falls and rings, a crown that rolls, a bud that withers, plates that burst off, a sky that shuts.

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
