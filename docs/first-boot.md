# The first boot of 0.8.2: what is new to his game, and in what order to look

Written Dec 22, 2026, while his PC was off. 0.7.1 is what he has; nothing merged since has run in his client. This page is for whoever sits at
the PC first. The story of each part is its lane's report in `docs/lanes-2026-12-22/`.

## 1. What needs no PC any more
`python3 tools/boot/boot_here.py` starts the real server jar in the workspace on stand-ins of ours (its own description says how).

| Run | What it proves | What it cannot |
|---|---|---|
| `pack` | The server's own stores and the NPC builder read every asset, role and item of ours | That a name of the game's is right: a wrong one gets a stand-in. The list is `names.txt` in its folder |
| `forms` | Every evolution plays a whole fight in the running plugin | How any of it looks |
| `journey` | A robot walks a journey: gate, fights, places, events, forks, camps, nights, from land to land, the last boss, home | Prefabs, the lands' true ground, the client |
| `trial` | He quits, the server dies, he loses, strays, presses everything, types the wrong word, comes back with an old save: all his things are his again | The same |
| `home 1,2,3,4,5`, `homewalk` | The island is put up block by block and grows; a robot visits it, loses a journey, comes back | How it looks |

## 2. At the PC, before he plays
**1 to 3 are done** with 0.8.2-e (Dec 22, 23:00 to 23:43; the commands are in the tech notes, "Proving a build on the true files without him"). The jar to install is **-f**: the same game, but a land lets him in after its first 40 columns and
not after nearly all 196 (`Realm`, one class; tried there as a patch, 12 to 24 s where -e took 35 to 51 and 0.7.1 took 27 in the same slow hour). Left: take -f over, one land timed again, then 4.

1. Done. The validation boot: no FAIL, and not one warning that 0.7.1 did not have. A full boot on a copy of RPGTEST: exit 0.
2. Done. `tools/game_names.py`: 980 names found; all 318 names a boot here had to stand in for are in the game. The enemies' list is read: `docs/lanes-2026-12-22/foes3-read.md`.
3. Done as far as 172 seconds a run allow: the robot's journey begins on true ground (gate, greetings, the first enemies in sight); `-Dfragment.rpg.land=<land>:<seed>:sites` lays the camp and every place on all three lands; `home=1,3,5`; `film=1`, `2`, `3`.
   Not walked on true ground: the road past the first clearing (the PC's own robot run of Dec 21 did, with 0.7.0).
4. Install only with him there: his client reads the `.ui` files, models, clips and sounds by itself, and one word it refuses in a `.ui` file drops him from the world.
   `python3 tools/new_to_client.py` holds this build beside the one he has seen and beside the fishing game, which runs in the same client. On 0.8.2-e it says: **the interface has
   no word his client has not read before**, nor has what is set in it at run time, nor the models, clips, particles or sounds' format. New to it are three things, all of them read by
   the server first and sent on: our sound groups (one of them quiets the others: `AudioCat_Rpg_Big`), the weather and the world `Fragment_Rpg_Home`, and blocks and items with keys we
   never used (a block with an on and an off state and a sound of its own; a hand's `Utility`). If he is thrown out, look there first, in this order: sounds off (`look.json` `sounds.ours`
   false takes our events out of play; to take the files out, the three folders the sound report names), then `/rpg home off`.

## 3. What only his client can show, in this order
A wrong part is switched off by a word or a line, never by a new build. `/rpg calm on` takes away shake, slow time, orbits and the changing sky at once.

| # | Look at | How | Right is | Off |
|---|---|---|---|---|
| 1 | He gets in at all, a fight's screen stands | `/rpg fight` | Faces in the plates, the card on the right, nothing red in the log | `look.json` `kit.pages` false for the pages; the bar itself is part of the build |
| 2 | The pages between fights | `/rpg check 30` in a throwaway world | Picks as large cards, a die, the night, the end; a key lifts, the same key takes | `kit.pages` false: every question is on the bar again |
| 3 | The way on foot | `/rpg journey new`, walk past the camp on purpose | A light over the trees at 40 to 60 blocks, the mark over it, a soft push at 10 blocks | `look.json` `walk` `screen` or `light` false |
| 4 | Three strangers at the gate, their lines | the same | The caption stands clear of the bar; read at his pace | `/rpg voice off` |
| 5 | The road and the stops | the same | Seven blocks wide, level stops, lamps behind go dark | `rpg/lands.json` `"wide": 160`; a block's file deleted leaves it out |
| 5b | The camps and the three places | walk to the first camp; `/rpg journey night 1 1`, `night 2 1`, `night 3 1` | A fire with the four round it, beds, a stair to the lookout; still water a block deep; chests that open; the leap from the tail to the spine can be made | `-Dfragment.rpg.plainsites=true`, or one file of `rpg/sites/` deleted |
| 5c | The people of the road | walk a journey; without a player: `-Dfragment.rpg.land=woods:21:folk` | Tally sits in his chair and does not float or sink; the smith hammers in time; heads turn after him; the rope hangs across the bridge | `look.json` `walk` `folk` false |
| 5d | Home | a journey ends there, or `/rpg home`; then `/rpg home stage 5`, `/rpg home found`, `/rpg home night` | No cube with a question mark; the ship rises in eight seconds; a frame rate he can bear with every lamp lit; `/rpg home back` brings his own world, hotbar and mode | `/rpg home off` |
| 5f | The two new places | `/rpg journey jump 1 1 3 16` (the Singing Stones), `1 1 3 10` (the Lantern Fox) | The marks light up for as long as their note, told apart at dusk; the fox runs without gliding, its lantern hangs at the tail, a person can keep up | `RD.PLACES=1` (`-Dfragment.rpg.rules=`) |
| 5e | His bag is shut | Tab on the road and in a fight | the inventory page does not open; at home again it does | `look.json` `walk` `bag` false |
| 6 | A boss's moments | `/rpg check 25`, then `25 chieftain` | Own weapon in the hand, the name in the game's style, the hotbar back afterwards | `heroes.json` hands `"on": 0`; a line of `moments.json` taken out |
| 7 | The evolutions | `/rpg check 26 Mage` (then the others, or `all`: twelve minutes) | Bodies coloured, lifted, thrown and set back; nobody sinks | `/rpg stage set forms.extras 0`, `forms.ways 0`, `forms.hero 0`, `forms.grow 0` |
| 7b | The sounds | `/rpg check 24 hits`, then a fight | A light hit, a heavy one, a crit, a miss and a kill are told apart with closed eyes; nothing loops on | `look.json` `sounds.ours` false |
| 7c | The new enemies | in the VM first: `foes/TO_READ.md`; then `/rpg check 21 foes 1`, `2`, `3` (each trick in a short take, 1.5 minutes a land) and `/rpg check 21 reel foes1` for the moves | Each stands on the floor at its size and moves like itself; colours sit on the body, the sword in the chest, the door before the goblin | they are off until `/rpg rules foes on`; `docs/lanes-2026-12-22/foes3-report.md` has a switch for each part |
| 7d | Does the wind throw him? | `/rpg check 27` | four pushes straight up, each higher; then the Kite Field can be built | nothing uses it yet |
| 8 | A whole journey with evolutions | `/rpg journey new` | Picks read easily, a fight takes 4 to 6 rounds | `/rpg rules growth off` |

What to ask of each while looking: does the light show by day and by night; does the mark lag on a fast turn; does the band outrun him; do the
small lights read as "this way"; do the names over the heads cover a head; does the camera find trees behind its eye in a clearing; how many
display entities the client bears (`Red Harvest` and `Shared Burden` put up to 51 in the air).

## 4. Numbers of an evolution, a look, a line: where they are changed
`tools/forms_rpg.py` (then `mvn -o test -Dtest=TakesTest -Dtakes.write=true`), `rpg/moments.json`, `rpg/look.json`, `design/story/people.json`,
`rpg/words.json`. The generated files are never edited by hand.
