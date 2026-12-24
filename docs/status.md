# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-23, @@TIME@@ Central. His last word: Dec 23, 17:28 Central ("can i just exit and itll save?"). His PC has been off the line since 18:36.

## Installed in Angel's game
- **0.8.2** (-f), installed Dec 23 at 16:27 Central (sha256 `0e5b3794...38ba11c`, 21,459,306 bytes, built from 3d0eedd). He played it from 16:28 to 17:29: the whole first land (43 minutes, no fight lost) and the beginning of the second. The game is Hytale 0.8.3.
- 0.7.1 and older lie in `FragmentDev/old_versions/`; his world as it was before 0.8.2 in `FragmentDev/world_backup_before_0.8.2`.
- Seen by his client: `3d0eedd` (0.8.2-f). `tools/new_to_client.py` reads this line and says what in a build is new to it.

## Held: waits for his PC
- **0.8.3**, jar **-b**: @@JAR@@ It mends everything his play showed (the list: `docs/build-log.md`, Dec 23) and gives each land its own enemies. **It goes in as soon as his PC is there and the world is closed** (he said "go ahead and update it" on Dec 23 at 16:26, and was told the mended build goes
  in once he is out); then he is told that it is ready. In `/mnt/user-data/outputs/` (gone with the workspace: then build `main`). Over 16 MB: in parts (`split -b 6m`). First the two boots in the VM on the game's true files and a robot's journey in the steppe (tech notes, "Proving a build on the true files without him").
- New to his client in it: the staff of the road is an item with a weapon's fields (`InteractionVars`, `Weapon`), as the game's own staffs are. No new `.ui` construct.

| What is new over 0.8.2 | Try it |
|---|---|
| The big ones are over sooner: 6 rounds for a mini-boss, 6 or 7 for a boss | any mini-boss |
| Each land has its own enemies, 36 with a trick each, 30% softer until `/rpg rules hard on`; `/rpg rules foes off` brings the first eight back | his saved journey goes on in the second land: `/rpg journey` |
| An enemy he has never met is shown to him as the fight opens, with what to do about it | the same |
| A camp and a place are his to walk about in; a shove is the game's own | any camp |
| Marks over a fork's ways; news in whole sentences, one voice; names only from afar | the road |
| Every click in a fight is answered; a fallen friend is put to the rules | `Undo` on somebody who is down |
| The picture of a question is chosen for the spot, cut to and back | any event, shrine, station |
| A painted head for all 38 creatures | the turn bar |
| His staff without flames, the Healer upright, no effect that stays for good | the road, any fight |

## A real server without his PC
`python3 tools/boot/boot_here.py pack | forms | journey` (tech notes, "A boot without the game"). 0.8.1: `forms` 92 of 92,
`homewalk` twice (a journey lost, a journey won, the server started again between them), 0 faults. A build of the afternoon was walked from the gate to the last boss with easy numbers. It proves nothing about looks, the client, or whether a name of the game's is right.

## Angel's word: Claude leads
Dec 21, 16:30 to 16:39: "do what you think is best. Swarm all areas"; "2-3 evolutions per spell"; "changing a rule, removing a rule go ahead your in charge now". The same day: the look
first, large checks, no small percentages, more than "battle --> battle", heroes and enemies first, quality over the engine's defaults, "no need to ask me". Dec 22, 08:04: a wider path,
flatter stops, fights less hard; 08:08: use Claude Duet too (there is no way into it from here; the branch `duet/loot` waits for his paste).

## In hand (Dec 23, evening)
- Lane `x4-picks` (`/home/claude/wt/x4-picks`; its page `/home/claude/swarm-2026-12-21/prompts/dec23/picks.md`): whoever of the band has something to learn stands with a mark over the head and he walks up to them, in place of four to eight pages in a row (4:47 and 3:58 minutes of his 43). For the build after 0.8.3.
- The lanes of the day are merged (`docs/lanes-2026-12-23/`). `duet/loot` waits for Claude Duet: the loot's rules (page `docs/duet/README.md` on that branch). Nobody else has begun them.

## Next, in order
1. His PC back: 0.8.3 proven in the VM, installed, `main` pushed, and he is told.
2. The rest of his film frame by frame (on his PC, `Videos/Screen Recordings/`): the fights' looks and the sounds. Two hurt voices for the Root Spirit and the Magma Toad want their loudness read there (`docs/lanes-2026-12-22/foes3-read.md`).
3. What he says after playing on: hard or easy (`/rpg rules hard on`, `RD.FOE`), which trick is not understood, which line is on the screen too short.
4. Lane `x4-picks` joined, for 0.8.4.
5. Three stations of two camps stand so that no picture of them is good (`camp.stones` sharpen and pack, `camp.steppe` pack: `docs/lanes-2026-12-23/camera-report.md`): move the spot a step (`tools/places`).
6. Loot (Duet's). The Kite Field, if `/rpg check 27` shows that wind can throw a player. Home's open ends (`home-report.md`, "Of the design, not built").
7. A second player on the same journey: never tried on foot (two on journeys of their own: `trial two`).

## Measured (Dec 23, simulated journeys of the four heroes he plays)
| | Cleared by a careful player | ... by one who wastes 3 turns in 10 | ... 5 in 10 | Rounds: mini-boss, boss |
|---|---|---|---|---|
| The lands' own enemies as they play (`foes`, `RD.FOE` 0.7) | 100% | 98% | 82% | 6, 7 |
| ... at full strength (`/rpg rules hard on`) | 93.5% | 67% | 17% | 5 to 7, 7 to 8 |
| The first eight (`play`) | 100% | not measured | 100% | 5 to 6, 6 to 7 |

A plain blow takes 23, 25 and 28% of the Mage in lands 1 to 3 as they play, 33, 36 and 42% at full strength. `journey pace 300` says how long the fights last. A whole journey among them: 133 minutes for the careful player, 168 for the last, by the model's clock.

## Parked, behind keys, not to be started without his word
- **The Skald**: rules and stage on main behind `SKALD=0`; her cards on `night/m7` (`/home/claude/wt/m7`), unread.
- **Traits**, the witch's told Chant (`AURA=2`), the Zombie's harder stand (`STAND=16`). **Beasts as allies** get no new art, cards or picks.
- `/rpg run [coop]` still plays the old 27 stages; with the evolutions on it is easier than it was tuned for.

## The research (outside every repository)
`/home/claude/refs-2026-12-17`, `/home/claude/skills-2026-12-21`, `/home/claude/look1-2026-12-21` (his game's clips on film, and the tools that cut film), `/home/claude/swarm-2026-12-21`.
The result is in the design doc's tabs "The art pass" and "Tools and research".

## Older open items
A class twice in a party; the Healer alone is slow; a JDK 27 in the VM before Update 9. Left on his PC: five proof jars in `Hytale/_claude_scratch/swarm/walk/`.

## Waiting on Angel
Nothing. His PC has to be on, with the Claude app open, for 0.8.3 to go in.
