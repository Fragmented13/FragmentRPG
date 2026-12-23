# Sound lane: report (Dec 22, 2026, 16:00 Central)

**Merge `lane/a4-sound` at 9c5750b** (`main` f5c73b1 is in it; the commits marked wip below it are whole with it). Whole suite on that tree: 103 classes, 1042 tests, 0 failures, 0 errors, 2 skipped (`LandOnPaperTest.nothingHangsInTheAir`), without `TablesTest`, which is the lead's.

Branch `lane/a4-sound`, worktree `/home/claude/wt/a4-sound`. Nothing here has been heard in the game: no client, no ears; the one boot was the validation boot in this workspace. What is said of a sound was measured on its file or drawn as a picture.

## What there is
| Part | What | Where |
|---|---|---|
| Sounds of ours | 160 events, 303 files, 3.1 MB, all made by script (numpy, no samples) | `tools/sfx_kit.py`, `sfx_recipes.py`, `sfx_rpg.py`; list `rpg/sounds.json` |
| A fight's sound | every blow by weapon or element, weight, what was hit and how it came out; swings, misses, casts, flights, states coming and going, shields, mending, the die (20, 1, pairs, contests, one turned, one that waits), the interface | `world/SoundBook` (what), `SoundSheet` (when), `SoundDesk` (plays), `SoundCue` (the one door to the game) |
| Evolutions | 48 of 92 say what they do: 26 words (25 new sounds, and the coin): something set down that waits, what waited going off, a hole, the hawk, the ember wolf, ice closing and bursting, a wall up and down, the giant, the great die, thunder, rope, rain of arrows, a sun, the dark ... | `sound("...")` in `tools/forms_rpg.py`; `look.json` `sounds.forms` |
| Bosses | comes, tells his great blow, is at half, falls | `moments.json` (`enters`, `told`, `half`, `falls`) |
| The way on foot | the camp's fire heard from 72 blocks, louder with every step; the night while the journey holds it; pages, cards, stations, coins, a level, the journey's die | `world/SoundWalk` |
| To listen to | `sound/fight.ogg` (a whole fight), `sound/audition.html` (each event with a play button), `/rpg check 24 [group]` in the game | `tools/sfx_mix.py` |
| To look at | `sound/contact_sheet.png` | `tools/study/sound_sheet.py out.png --waves` |

A segment's sounds are all written down before it plays, so the game, the tests and `fight.ogg` use the same list.

## The ladder (LUFS as played, the loudest 0.4 s, before the player's own sliders)
| Ours | | The game's own of that kind, measured |
|---|---|---|
| graze -28, light -26 | | battleaxe -25.8, mace -25.8, daggers -27.8, sword -26.1 |
| heavy -24, critical -22, kill -20 | | fireball -20.8, ice -24.3, spellbook -23.0, ground slam -16.5 |
| miss -31 | | -33.5 |
| states -29, going -35 | | catching fire -24.6, ice -26.6 |
| interface -31 to -42 | | the turn's sting was -26.4 and 5.7 s long; ours is -33 and 0.7 s |

## How it was checked
- `SoundTest` (14 tests), all over the real data:
  - every sound any file of the plugin or its code names (over 200) is ours or the game's, was measured, does not go round for ever, and is no longer than its use allows. This found one cry nobody could measure, `SFX_Trork_Chieftain_Hurt` in `clips.json`; the chieftain now cries `SFX_Trork_Hurt_02`.
  - whole fights of every party on seven stages: 26,461 sounds in 2,996 segments, 3.4 a second. Never more than three loud ones (from -27 LUFS up) begin within 100 ms, never more than two cries; 1,353 were turned down for it. The most at once is -17.0 LUFS, a boss falling. A blow is up to four sounds, and each of them is counted.
  - every blow sums to the loudness of its result, to 0.1 LUFS, whoever strikes whom with what.
  - each evolution whose row names a sound is heard as it in its own film (`takes.json`).
  - a kill (65 to 70% of it under 120 Hz, 0.8 s), a critical (95% over 2 kHz, loudest after 2 ms) and a miss (no hard start: loudest after 50 to 85 ms) are held apart by numbers.
  - the server's own code (0.8.3 jar) reads all 160 events: no unknown key, no value out of range.
- **The validation boot here** (`BOOT_HERE=/tmp/boot_sound python3 tools/boot/boot_here.py pack --jar target/FragmentRPG-0.7.1.jar`, on `main` f5c73b1 merged in) printed: "301 names of the game's stood in for (names.txt), 0 faults, exit 0, reasons []". All 470 files of ours were in that jar and none of our names needed a stand-in. The 6 sound events and 71 sound files of the game's it stood in for are all on the measured list. One SEVERE line in its log is the server's cosmetics module with no skins in the stand-in pack. It proves what the server reads, not what the client takes.
- `fight.ogg`: Mage, Warrior, Healer and Tank against a mini-boss, stage 5, seed 6; 114.2 s, integrated -21.4 LUFS, true peak -0.8 dBFS, no sample at full scale, no silence over 2 s (the longest, 1.8 s, is its beginning). One gain of +8.3 dB on the whole, its tallest tops brought down by up to 9.5 dB so that a phone is loud enough. **Not in it:** the game's own files, so no creature cries, and what was hit (hide, web, ice: 51 times) is a stand-in of ours.

## First boot: what only a boot or the client can show
| New | If it goes wrong | Off |
|---|---|---|
| 160 sound events and 7 mix channels of ours (`assets/Server/Audio/.../FragmentRPG`) | the server refuses one at the start | the plugin sees that one is missing, says so once in the log and plays the game's own sounds as before, by itself |
| 303 `.ogg` files (`assets/Common/Sounds/FragmentRPG`) | the client is silent or complains | `look.json`, `sounds.ours: false`: what was heard until now |
| channels under the game's (`AudioCat_Rpg_*`), the bosses' and the 20's duck the music by 9 dB | too loud, too quiet, music gone | one number a channel in `tools/sfx_rpg.py` `MIX`, then `python3 tools/sfx_rpg.py events` |
| the fire from afar, 3D for one player (`Beacon` plays its call the same way) | heard from the wrong side | as above |

To take all of it out of a build: delete the three folders `FragmentRPG` under `Common/Sounds`, `Server/Audio/SoundEvents` and `Server/Audio/AudioCategories`; it falls back by itself.
First thing to hear in the game: `/rpg check 24 hits`, then a fight.

## Open
- Nobody has heard any of it. Loudness against the game's ambience and music is reckoned, not heard. Which sounds are ugly only ears can say: `audition.html` is made for that.
- 44 evolutions have no sound of their own: their blows, states and dice say them.
- The lands' air: nothing of ours. The client picks an ambience from the land's environment by itself, and whether these lands have one was not seen. Footsteps are the game's.
- After a victory over a boss about 5 s of the scene have no sound but the last chord. No music is wired; what fits stands in `TECH.md`.
- Made, and played by nothing but check 24: `Evolution` (it belongs where an evolution is taken), `Close`, `Count`, `Card_Turn`, `Read`.

## What the lead must do
Merge `lane/a4-sound`. The jar grows by 3.1 MB. Regenerating: `python3 tools/sfx_rpg.py` (all, some minutes), `... events` (after any change of names), `python3 tools/forms_rpg.py` and then `mvn -o test -Dtest=TakesTest -Dtakes.write=true` after a row of an evolution changes. New facts: `TECH.md`, last section.
Text addressed to agents: none met.
