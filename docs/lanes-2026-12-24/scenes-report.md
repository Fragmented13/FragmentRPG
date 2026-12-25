# Lane y7-scenes: the moments between the blows

Branch `lane/y7-scenes`, `join/090` (e305420a, with the camp's lane) merged in. Look at `before_after.png` (tall, for a phone), `victory.mp4`, `bosses.mp4`, `growth.mp4`.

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
| `boot_here.py trial quit` | QUIT |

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
