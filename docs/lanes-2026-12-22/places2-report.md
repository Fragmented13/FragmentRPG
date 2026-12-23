# Two more places you can walk into (lane/h-places, Dec 22)

A journey has five walk-in places now, and meets each once before any comes again. Both new ones are dealt behind `RD.PLACES` (1: the three as before, 2: with these), on in the sets `play` and `foes`. The Kite Field was not begun (your word, 19:25).

## What is made

| | The Singing Stones | The Lantern Fox |
|---|---|---|
| Its one sentence | The stones sing a tune. Step on their plates in the same order. The second wrong note wakes the dead, and they strike first. | A fox with a lantern digs up gifts for whoever keeps up. Fall behind and it is gone. The last gift lies in a den of wolves. |
| Verb | listen, walk the tune back | keep up |
| How it goes | Step on the round plate: five stones sing, one after another, each with its own colour, light, column and note. Walk over their plates in that order. Four tunes of 3, 4, 5, 6 notes, each the last one with a note more. Right: all five sing and a chest rises in the middle. Back on the round plate he hears the tune again, as often as he likes | It sits, looks at him and runs; it waits at the end of a leg while he is near, and digs. Three legs through a hollow of roots, up a stair of bark, over a bridge, under a trunk, each faster. If he falls behind it looks for him, and a line counts down from five or so |
| What it holds | 8 gold, 10 gold, a find, 15 gold and a find; 8 gold more in the box for who wins the fight | 8 gold, 10 gold, a find; in the den 20 gold and a find |
| What goes wrong | A wrong note is a low hum and is counted; the second wakes three of the dead (four in the later lands), Zombies and Skeleton Archers, who act first | Lose it once and it is gone with its light; what it dug up stays his. No fight |
| The dare | The next tune is longer. He may go after each | The den, by F: three wolves (four in the later lands), awake, so both sides roll for who acts first |
| Leave | Walk out, whenever he likes | Walk out, whenever he likes |

Nobody can be crept up on in either, so the band has no first strike there (`"strike": false`).

**Drawn** in the game's own blocks: `tools/places/place_stones.py`, `place_fox.py` (sheets of six views: `pics/sheet-place-stones.jpg`, `pics/sheet-place-fox.jpg`; they hold the game's textures, so they stay in this folder). A stop without the room gets a small plan of the same place (`tools/sites.py`; `pics/small1.jpg`, `small2.jpg`): the drawing fits 47 (stones) and 45 (fox) of the 54 stops of the kept lands; the camp and the seam fit 45 each.
**Ours**: 15 particle systems (`tools/place_fx.py`), 10 sounds (`sfx_rpg.py`, group `places`): five notes that sound well in any order, the answer, the hum, the chest rising, the fox's digging, its light going out.
**Code**: `foot/Song` and `foot/Chase` hold the two games without a word of Hytale; `world/PlaceGame` is what a place with a game must be able to do (a third one is one class of it), `world/Ring` and `world/FoxRun` play them.
**A command for later**: `/rpg check 27` throws him straight up four times (8, 12, 16, 22 blocks a second) and says how high each went and whether landing hurt.

## How it was checked

On the branch with join/all merged in (ee9f3b5), but where a row says otherwise. e828c9d, merged after that, touches Band, Battle, OnFoot, HomePeople and Trials: the branch compiles from nothing with it, and the model's whole check and the last two robot rows ran on it. Of the test classes nine ran again on the final commit f01535a, 66 ok, 0 failed: UiFitTest, SpeechTest, FootTest, LookTest, SongTest, ChaseTest, LifecycleTest, CommandPermissionTest, SoundTest.

| What | Result |
|---|---|
| The model's whole check (`check_d20.py`), after the merge; the road's part of it has 73 | 4,197 pass, 0 fail |
| Java against the model, roll for roll, whole journeys (`JourneyTest`); fixtures of `play` and `foes` made anew after the merge, the older ones untouched | 40 ok |
| The two games by themselves (`SongTest`, `ChaseTest`) | 5 ok, 5 ok |
| Everything on the way can be reached, nothing traps him (`DrawnTest`, `LandOnPaperTest`, `SitesTest`) | 28 ok, 23 ok, 4 ok |
| Both drawings at every stop with room in the six kept lands, by `DrawnTest`'s rule (before the merge) | all right |
| Sounds, particles, lights (`SoundTest`, `WayFxTest`, `FxAssetsTest`, `FxIdsTest`, `LightsTest`) | 14, 3, 3, 1, 2 ok. `SoundTest` was red once: my ten sounds stood in the group of those that go round; they have a group of their own now |
| The rest of what the branch touches: `DayTest`, `QuestionsTest`, `MeetingTest`, `WayHudTest`, `CommandPermissionTest`, `LifecycleTest`, `SwitchesTest`, `WornAssetsTest`, `ExportIsCurrentTest`, `EventsTest`, `DataTest`, `WordsNumbersTest`, `SaveGrowthTest`, `ParamTest`, `BalanceKeysTest`, `OldSavesTest`, `RoadTest`, `FolkTest`, `LandsTest`, `HomeTest`, `RunSavesTest`, `PageTest`, `InputActionsTest` | all ok, none failed |
| `ArchTest` | 6 ok on the plugin's own classes. (`t.sh` shows it red: it reads the test classes too, which Maven keeps apart) |
| The real server here (0.8.3, on stand-ins for the game's files) reads the pack | 0 faults, exit 0 |
| Laid and taken away in three lands (woods 21, stones 21, steppe 22) | every spot stood on and walked to (14 and 67); the 20 marks sing, the chest stands; 0 cells not as they were |
| A robot in all five places, the new ones played well, played badly, and left at once (`boot_here.py trial meet place`) | 0 faults, 528 s |
| The same robot on the small plans of the two (`-Dfragment.rpg.plainsites=true`) | 0 faults, twice |
| He quits, and goes home by the command, in the middle of a tune and of the fox's way, and comes back to it (`trial games`, new) | 0 faults, 457 s: he finds his own things, the same place with the first thing open, and plays on |
| **The whole suite** | **not run** (your word, 19:25). Its copy had come through 5 classes when I stopped it |
| **In the game** | **nothing seen** |

What they are worth, by the simulated player (60 journeys in each of three bands, `measure.py`; before the merge):

| Place | worth to him on entering | gold | finds |
|---|---|---|---|
| Sleeping Camp | .049 | 26.4 | 1.08 |
| Old Seam | .018 | 14.1 | .46 |
| Watch Ruin | .125 | 20.4 | 1.29 |
| **Singing Stones** | **.056** | 30.6 | 1.21 |
| **Lantern Fox** | **.038** | 23.9 | .84 |

Both lie between the seam and the ruin in worth. In gold the stones pay the most of the five; that is with the odds of a slip I gave the simulated player (.05, .12, .22, .35 a tune; .05, .1, .15, .2 a leg), which are a guess until people have played them.

## First boot: what only the game can show

None of this was seen on a client. In the order I would look:

1. **The fox** (`/rpg journey jump 1 1 3 10`): the game's own `Fox`, carried along by our steps. Does it run without gliding, does it face the way it goes, and does the lantern (`Rpg_Worn_Lantern` at .8, behind the tail) hang where a tail holds it? The numbers are `TAIL`, `HANGS`, `SIZE` in `world/FoxRun`. If the server cannot stand it up, the light runs alone.
2. **Its pace**: 4.7, 5.2, 5.7, 6.2 blocks a second, slower when he is 7 to 13 behind, and it waits 6.0 to 4.4 seconds. A robot keeps up; a person who looks round may not. `foot/Chase`: `FAST`, `PATIENCE`.
3. **The stones** (`/rpg journey jump 1 1 3 16`): marks change from clay to crystal of the same colour for as long as a note. Does the swap flicker or lag? Are red and pink, blue and white told apart at dusk and in snow?
4. **The plates**: a step counts after .13 s on a plate, so that crossing a corner is none. `Song.DWELL`.
5. **The sounds**: loud enough beside the walk's own, and in time with the light.
6. **The chest**: it rises with its plinth and opens by itself (block state `OpenWindow`).
7. **The particles** in `Particles/FragmentRPG/Places/`: 41 new spawners, read by the server's own code, never by a client.

**To switch off**: `RD.PLACES` to 1 in `SETS["play"]` (and `foes`, if it is set apart) of `rules/rules_d20.py`, then the export and `foes_runs_d20.py`; or on a server `-Dfragment.rpg.rules=RD.PLACES=1`, or a line `"RD.PLACES": 1` in the server's own `rules.json`. The drawings alone: `-Dfragment.rpg.plainsites=true` lays the small plans.

**Seeds**: stones `jump 1 1 3` with 16, 19, 23; the fox with 10, 12, 13 (read again after the merge). In the second land `jump 2 1 3 21` (stones) and `2 1 3 4` (fox), in the third `3 1 3 3` and `3 1 3 10`. `/rpg walk` shows both standing still.

## For the design doc (Claude's call, Dec 22, his to overrule)

> **Five places to walk into.** Besides the camp, the ruin and the seam: *The Singing Stones* (a tune is walked back over five plates; 3, 4, 5, then 6 notes; the second wrong note wakes the dead, who act first) and *The Lantern Fox* (keep up with it through a hollow; three gifts, and a last one in a den of wolves who are awake, by choice). A journey meets each of the five once before any comes again. In both the band may leave after every step, and nobody can be crept up on. They pay between the seam and the ruin. `RD.PLACES`.

## What the lead must do

- Merge `lane/h-places` (join/all is merged into it; nothing pushed) and run the whole suite: I ran only the classes this touches.
- `docs/status.md`: two new places, unseen in the game, the seeds above, `/rpg check 27`. `docs/build-log.md`: this report's first two parts. The version is untouched.
- The clear rates with `RD.PLACES` 1 against 2 were **not measured** (I stopped the job, load 28): `Sim journey tune <n> SET=play RD.PLACES=1` and `=2`.

## Left open

- **The Kite Field.** Whether a push upwards throws a player is not known; `/rpg check 27` tells. If it does: the task page's spouts of wind. If not, a verb that needs none: *walk a kite down by its rope, and stand still when the wind blows; the second torn rope brings the raiders who fly it*. Its rules are written and passed the model's own checks (`kites-rules.patch`, against commit 4703b40); no drawing, no world side.
- The fox's pace and the length of the tunes are the same in all three lands.

## Text addressed to agents

None found in the files I read, beyond the lane's own pages.
