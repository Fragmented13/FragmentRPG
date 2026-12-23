# Somebody stands there (lane/c-folk, Dec 22)

Branch `lane/c-folk` at **469cdfa**, worktree clean, `main` f9834cd merged in. **The whole suite has not run on it**: see "How it was checked". Nothing of it was seen or heard in the game.

## What stands
Ten people made as the band's ten are, seven bodies of the game's creatures, and three things of ours that move (a hand of bone, a pair of dice, a rope). Pictures here: `people.jpg` (`people-tall.jpg` for a phone), `scenes.jpg` (them at their stops), `toll.jpg` (the rope hangs, falls, lies). They hold the game's textures and stay out of the repository.

| Stop | Who is there | How they wait | He comes near | How they take the answer |
|---|---|---|---|---|
| The camps | **Tally** in his chair, a stick with a lantern, eyes like lamps | sits by the fire | a nod | holds a hand out when he speaks; thumps his stick at dawn |
| The camps, the trader's cart | **Pockets**, a grown woman in a plum hat, a pack of lost things on her back | behind her crates | waves | hands it over |
| The carter | the carter at his sunken cart | shoves at it | waves | cheers; sighs and shoves on; sits down with the bread |
| The Rope Toll | the bridge keeper with a boat hook, and **her rope across the road** | leans on the hook | thumps it, and the rope shakes | nods or scolds, steps aside, and **the rope falls** |
| The dicers | three Trorks and their dice | rounds of their own: one throws, one cheers, one growls | one looks up | the dice roll; they cheer, growl or taunt by who won |
| The caged owl | an owl on its perch | flutters, looks about | flutters | flies up and away, or is only alarmed |
| The Cold Forge | the old smith on a stool | asleep | wakes with a start | goes to the anvil and hammers, or nods off again |
| The bone heap | a hand out of the ground | drums its fingers | listens | thumb up, or a snatch; then under the ground |
| The hermit | the hermit, cross-legged, a mushroom in his beard | sits | nods | tells with a finger up, nods, or shoos him off |
| The tunnel | the miner, a lamp on her helmet | swings her pick at the fall | waves | cheers, nods or sighs, and digs on |
| The den | the shepherd with a crook, three wolves asleep | leans on the crook | waves | nods and hands something over, or sighs; one wolf wakes and runs, or all |
| The spring | the water seller, a yoke with two pails | nods, watches the road | waves | hands water over, claps, or scolds |
| The runaway | a Trork who fled | kneels, searches the ground | starts | hands it over and runs off; or growls and runs |
| The pot | a frog beside the pot | croaks | is curious | greets him, puts its tongue out, or is off |
| The keeper's game | Tally on his feet | leans on his stick | thumps it | nods and pays out, sighs and pays, or thumps when he wins |
| The fallen climber | the climber, dead under his hat, and his raven | the raven on its stone | alarmed | the raven flies or scolds; when he buries the climber, the climber sinks into the earth |
| The saint, the shrine | nobody: a statue, and candles | | | |

While the question about them is open they look at him. They stand from the dressing of the stop until he is 70 blocks off. Nine clips are heard from where they are (hammer, pick, cart, sticks, dice, rope, the snatching hand), with the sound lane's events.

Data: `rpg/folk.json` (people, stops, sounds). Assets from it: `tools/folk_rpg.py` (76 files), clips `tools/folk_clips.py`, drawings `design/render/folk3.py`. Code: `foot/Folks` (plain), `world/Folk` (plays it), `world/FolkCheck` (boot check).

**A number to put right:** I wrote 27 clips for the player's body. It is **23**, and beside them 6 for the hand, 2 for the dice, 4 for the rope.

## How it was checked
| What | Result | On which state |
|---|---|---|
| Whole suite | **not finished.** The first run I stopped myself for want of memory; the second was killed by the kernel after 5 classes (36 tests, 0 failures) | 469cdfa |
| `FolkTest` 14, `SoundTest` 14 | 0 failures | 0f29535 (after it only a comment in `Look.java` went back to main's) |
| `HeroesTest` 8, `SitesTest` 4, `LandOnPaperTest` 25 (2 skipped), `DrawnTest` 20, `LightsTest` 2 | 0 failures | 59f915c; **the toll's scene in `sites.json` changed after that**, and of these only `SitesTest` ran again |
| `boot_here.py pack` | 0 faults, exit 0 | facd851, **before the rope**, the hermit's new clothes and the sounds. Three whole boots since (snow, steppe, a journey) show none of the faults `pack` counts |
| Every stop on the server, every answer (`-Dfragment.rpg.land=<land>:folk`) | 18 stops, no fault, in each of woods:21, stones:21, steppe:22 | woods before the rope, the others with it; all before the sounds |
| The robot, as the page asks (until 3.1.1) | **did not get there**: killed for want of memory in land 2, stop 18 of 30. No fault in its log. It met five camps and no event: its choice at the forks leads past them | 0f29535 |
| The robot with a liking for events (a changed `JourneyCheck`, kept out of the repository), until 2.2.1 | exit 0, no fault: **one event** asked and answered (the Witch's Pot), the trader's cart twice, three camps, three dawns | 0f29535 |

So fourteen of the fifteen events were never walked into by a journey, only stood and answered by the check. That sounds are really sent was not checked: only that the data fits the clips. The game's own creature clips cannot play on the stand-ins.

Old reports lie among the new in `target/surefire-reports` of this worktree: count only fresh ones.
Around 19:34 my suite and my server ran together, and the kernel killed a java process that was not mine (pid 31405): some lane's boot or test run may have died through me.

## First boot: what only the game can show
| To look at | If it is wrong |
|---|---|
| **The 23 clips on a real body**: Tally sits in his chair and does not float or sink, sticks stand upright, feet stand flat | the poses in `tools/folk_clips.py`; how a row stands: its `"up"` and `"back"` |
| Heads that turn after him by themselves | `"turns": "none"` in the row |
| The owl, raven, frog and wolves: here only grey boxes | their rows |
| The lamps of Tally, Pockets and the miner give light | `"light"` in `folk.json` |
| The rope stays when its middle is out of the picture (its box is 5.8 wide) | `"box"` of `Rope` |
| Hammer, pick and stick: from the right place, in time, not too loud | `"heard"`: when is the second number, how loud the third |

## How each part is switched off
| Part | Switch |
|---|---|
| Everybody | `-Dfragment.rpg.folk=false`, or `look.json` `"walk": {"folk": false}`: the stops are as empty as before |
| What is heard of them | empty `"heard"` in `folk.json`; `look.json` `sounds.ours: false` silences all sounds of ours |
| One person, or the rope | their row in `folk.json` |

No test holds the first switch; it is read in one place (`Folk`'s constructor).

## Changed outside my own files
- `tools/sites.py`, `sites.json`: eight event scenes rearranged so that somebody has room and is seen (cart, toll, dicers, forge, hermit, tunnel, pot, climber); also the den's speaker spot. `event.shrine` is now `event.saint`: the event's id is `saint`, and its scene was never found.
- `rules/Journey.java`: `Answered(event, answer, degree)` and `answered()`, read only; no rule changed.
- `world/OnFoot` (stands, ticks, tells them the answer, the stick at dawn), `Voices` (Tally's gesture), `SoundWalk.at`, `LandCheck`, `look.json`, `SitesTest`.
- `tools/heroes_rpg.py`: run without arguments it would have deleted the props' items in `Item/Items/FragmentRPG`. It now leaves alone what is not the band's.

## Merging (tried on paper with `git merge-tree`, Dec 22, 19:45)
Clean with `join/all` 3b7b9a9, `lane/e-voice` and `lane/g-foes`. Three lanes stop on a few lines where both sides are kept:
- `lane/e-home`: `look.json` (`"walk"` keeps `"folk": true`) and the end of `fragmentrpg.lang` (both blocks).
- `lane/t-robot`: `look.json`; `OnFoot` in three places, where theirs wraps every part of the tick. Ours in their manner: `piece("taking the road's people away", () -> folk.remove(store));` in `clear`, `folk.stand(site, clearing);` before their `carefully(...)` in `dress`, `piece("the road's people", () -> folk.tick(...));` in the tick.
- `lane/h-places`: `OnFoot`'s `clear` (both lines).

## Left
- The whole suite, `pack` once more, a journey through more events.
- Faces are the game's plain ones; no voices. The rope's bell is the coin's ring.
- Tally's plate stays "Tally"; he is not at the gate. The saint and the shrine have nobody, by choice.
- Docs should gain: `docs/index.md` a row for `folk.json` and its tools, `docs/tech-notes.md` the facts of `TECH.md`, `docs/status.md` the switch and the first-boot table.
