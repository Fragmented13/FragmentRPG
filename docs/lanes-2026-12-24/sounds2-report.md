# Lane r3-sounds: what still had a borrowed sound (Dec 24, 2026, night)

Branch `lane/r3-sounds`, build/090 (cba20030) merged in. Everything is synthesised by our own scripts (`tools/sfx_recipes7.py`, numpy alone). **I cannot hear.** Every sound was measured,
looked at as a wave and a spectrum, and the falls were laid beside their picture; nobody has listened to one yet, and none was heard in his game.

| Look at | What |
|---|---|
| `falls_with_sound.mp4` (4.4 MB, 37 s) | the eight falls with their sound, the last with its won scene. The pictures are lane y7's own (`falls.mp4`; its frames and those of today's code are the same); only the sound is new. The creatures' cries are Hytale's and are not in it |
| `listen.html` (1.24 MB, one file) | 20 moments, Before and Now side by side, numbered. Opened in a phone's size here and one button pressed; not on his phone |

## 1. The falls
All eight had the same sound under them: a boom of 3.6 s with a bell in it, and in four of them the game's intro impact on top. It lay over everything small that came after (the crown at -31 to -37 LUFS under a boom at -20).
Now each has three to five sounds of its own, 26 in all, begun by the scene at its own beats, so a click ends what has not begun. The times inside them were read off the pictures' blocks: when each comes down (`work/beats.py`).

| Boss | What one should hear | It was |
|---|---|---|
| Aberrant Brute | the belly swells three times, tighter each time; bursts; four blades stand and shiver, bones, a boot, a helmet; five small things squeak and run | a great move's burst, an iron shield, a body that turns to black glass |
| Trork Chieftain | the crown is struck off, turns over, lands (467 ms later), rolls plate by plate, goes round itself, from 19 knocks a second to 63, lies; his body comes down between | an iron shield, coins |
| Hedera | her cry is shut in as the roots close; three rows wither (0, 217, 434 ms); dust; three soft notes for the rose | the Shriek's roots, "goes to wood", "goes to dust", a small mend |
| Firesteel Golem | plates rattle three times, steam, a boiler that rises; they burst off and come down; the heart falls, hops, beats at 550 and 700 ms, again at 917 and 1183, slower and weaker; a hiss, cracks | an iron shield, a hit's weight |
| Feastmaster | the leg rolls; the table breaks; roast, pies, two plates that spin, cups; the bell strikes the ground, again after 267 and 417 ms, and rings out for three seconds | the anvil |
| Voidtaken Bear | sixteen strips come off, eight of them loud, faster and faster; the gap snaps; three claws stand; one long breath of a sleeping bear | the great rift, twice; the Void's roar once more **as the bear already slept** |
| Void Guardian | light runs, one flash, then nothing but wind through the hole in it and a pebble; head, arms, the rest; the sword sings; an eye opens | the great rift's rumble filled the silence |
| Great Void Eye | drawn in round and round; it shuts; twelve lashes break; then the one bright chord (F) | the great rift, a row of ice, a form's sun |

Two faults mended on the way: a body thudded to the ground 0.1 s into every fall while the boss still stood there; and Hedera died with a Trork's death cry. A great one's own scene now says its last cry (`dies`).

## 2. What else was borrowed or silent
Counted over the 103 fights of six simulated journeys (`work/Silent.java`), the rest read in the code. Most heard first; made: the first ten.

| | Seen or done | It was | Now |
|---|---|---|---|
| 1 | One of the band is hurt | the same cry for all ten people | one recording of the game's, ten heights (-4 to +5 semitones; `look.json` tones) |
| 2 | What waits calls, every 3 to 7 s of the way; it opens | a potion's sound; "memories unlock" | Way_Calls (4 takes), Way_Opens |
| 3 | A small light, flame or drop flies from one to another (320 silent of 623) | silent | Mote_Light, _Fire, _Mana |
| 4 | Somebody speaks | silent | a small note, and each has their own |
| 5 | They have seen him | a blow that misses | Noticed |
| 6 | What a won fight gave flies to them | silent, then "found" and a coin now and then | it bursts up; coin, loaf, flask, die, find each as itself |
| 7 | A Root Spirit, a Magma Toad, Hedera is hurt | a larva's, a boar's, a Trork's cry | three voices of ours, three takes each |
| 8 | Boulders, wasps, two coins of fire, a boomerang fly; the ground blooms, burns | silent | Fly_Wasp; the rest take sounds there were |
| 9 | One of ours lies there, a stone of their colour over them | silent | Spark_On |
| 10 | The Feastmaster rings for a dish | he claps | the bell he falls under in the end |

**Left**, by weight: evolutions without a word of their own (44 of 92; the plainest gap is Battle Cry, where a great horn is blown and not heard; then Battering Ram, Not Yet, Even Hands, New Friend); a boss's bar whose tooth breaks (`tooth` is made; it falls
together with the sting of his change); still somebody else's voice: Spider (a larva), Mosshorn (a cow), Void Tentacle (a crawler), the Voidtaken Bear's hurt (a grizzly); at home the anvil stands for a stone set down; the entrances' horn, step, blow and
crack are the game's. The creatures' tricks name some fifty of the game's own recordings: those fit, and I left them.

## 3. The two without a hurt voice
They are not of the band: `docs/status.md` names the **Root Spirit** and the **Magma Toad** (their own cries exist in the game but were never measured, so they wore the larva's and the boar's). Both have one of ours now, and Hedera too.
The five heroes all name the same `SFX_Player_Hurt`; a human cry of ours by synthesis would sound like a machine beside the game's recordings, so theirs is that recording at ten heights.

## 4. How it was checked
| | |
|---|---|
| Tests | 168 ok, 0 failed on the merged state: SoundTest (21, three new: each falls in its own way; everybody is told apart by ear; what is small is heard), MomentsTest, LookTest, FxAssetsTest, TricksTest, VoiceTest, StagePlayerTest, BetweenTest, JourneyTest, WearTest, FormsPlayedTest, ShotsTest, PopsTest. The whole suite was not run |
| Not mine | `FoesPlayedTest.everybodyStandsWhereTheRulesHaveIt` fails on f1adc287 itself ("Warrior jumps 7.8 on its way run", rooms 3-boss-1 and 3-mini-1); not run again after the merge |
| `new_to_client.py 3d0eedd` | 0 things his client has never read from us |
| `boot_here.py pack` (port 5723), merged state | 0 faults, exit 0 |
| `boot_here.py journey --quick --until 1.2.1` | merged state: the robot fought, spoke, dug, reached level 2 and went home; 0 lines of a fault, exit 0 (PlaySoundEvent2D=65, PlaySoundEvent3D=5 packets sent) |
| Heard beside each other | in each fall every sound of ours stands over the rest in at least one third of an octave for 76 to 100 % of its time (`work/heard.py`); the great blow at -19 to -22 LUFS, what leads up to it between -23 and -43 |
| Picture and sound | 24 beats of the film: the frame at each and the track's level round it (`work/sync.py`); the great blow of every fall and the jump of the level are in the same picture |
| The files | 651, 8.10 MB, from 588 and 7.2 MB: SoundTest's limit went from 8 to 9 MB, the jar grows by 0.9 MB. `sfx_rpg.py events` leaves the tree clean |

**Not proven**: how any of it sounds; whether the note before each line is a pleasure or a nuisance after an hour (`says` in look.json: take the row out and it is silent); the game's own layer under ten of the falls (stone, metal, wood, glass) was never heard with ours;
the band's cry at ten heights was not heard at all. In his game the server begins a sound on its own tick, so a scene's sound can stand up to a tick from its picture.

## 5. For the lead
- Merging: `Reel` rows now carry `sounds` (what is heard, by the frames' clock); nothing else in the films changed. In `OnFoot` three places have a line of mine (the beacon's making, the step that opens, `spoils`), none in the ones you named.
- A scene's word that is not in `mix.scenes` and names a sound of ours is as loud as that was made (`SoundBook.moment`); a word there keeps its level.
- The log should say: 0.9.0's falls have their own sounds, 44 new events, page to listen on. status.md: the two hurt voices are done.
