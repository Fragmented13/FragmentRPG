# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-23, 00:10 Central. His last word: Dec 22, 08:08 Central (from the plane). His PC was on from about 22:28 to 23:43 without a word of his.

## Installed in Angel's game
- **0.7.1**, installed Dec 21 at 22:22 Central (sha256 `cfcfc6e5...5fdb72a`, 10,677,020 bytes; older jars in `FragmentDev/old_versions/`).
  He has played 0.7.0: gate, one fight, the fork, a place, the first night. The game is Hytale 0.8.3.
- Seen by his client: `c4034aa` (0.7.1). `tools/new_to_client.py` reads this line and says what in a build is new to it.

## Held: waits for his PC and his "go"
- **0.8.2** (`main`), jar **-f**. Tested here, booted here on stand-ins; its sister -e was **proven in the VM on the game's true files** (below), and that is where the wait for a land was found and mended (-f). **Never installed, never seen in
  his game.** It changes what the client reads (new `.ui` files, models, sounds, a world instance and a weather of ours), so it is installed with him there; he was asked at 23:05. **`docs/first-boot.md` is the page for that moment.**
  In `UserData/FragmentDev/` lies -e: **take -f over first** (in parts, then the hash). -a to -e, 0.8.0-a and 0.8.1-a are older; do not install them.
- **The jar**: `FragmentRPG-0.8.2-f.jar`, 21,459,306 bytes, sha256 `0e5b37942fcf83b76f0afeec3a83f2b7f60af128896ab96839c1a16fe38ba11c`, built from 3d0eedd, in the workspace's
  `/mnt/user-data/outputs/` (gone with the workspace: then build `main`). Over 16 MB: it goes to his PC in parts (`split -b 6m`).
- What is new over 0.7.1:

| Part | In a line | Try it |
|---|---|---|
| The journey | Three lands from the gate to the last boss, ten stops and three nights each, saved at every step | `/rpg journey new` |
| The way | A road 7 wide, level stops 27 across, a light over what is next, the band leading, a push back when he strays | the same |
| The first evening | Short fights on the first day; at the first fire (about 11 minutes in) a spell of each hero evolves | the same |
| Camps and five places | The Hollow Oak, the Great Wagon, the Old Stones; the Sleeping Camp, the Watch Ruin, the Old Seam, the Singing Stones, the Lantern Fox | `/rpg journey night 1 1`; `/rpg journey jump 1 1 3 16` (stones), `10` (fox) |
| Somebody stands there | Tally at every camp, the trader Pockets, ten people and seven kinds of creature at the events | walk a journey |
| Home | An island where journeys end and begin, in five stages, a shelf of eleven lost things | `/rpg home`, `/rpg home stage 5` |
| Evolutions and cards | 92 evolutions, 50 cards, 15 pairs, 8 trophies, each evolution with a look of its own | `/rpg check 26 <class>` |
| The interface | New fight screen with ten faces, pages for picks, events, the night, the end | `/rpg check 30` |
| Bosses, voices, sounds | Entrances and falls; the band talks; 170 sound events of ours | `/rpg check 25`, `/rpg voice`, `/rpg check 24` |
| Fair hits | A plain blow takes a third of the Mage or less and a sixth of the Tank or less; nobody is aimed at twice running | any fight on the journey |
| The new enemies | 36 creatures of three lands, each trick seen and told; off until they have been seen | `/rpg check 21 foes 1`, then `/rpg rules foes on` |
| What a robot broke | Quits, crashes, losses, wrong words, old saves, a door that is not ours: his hotbar, bag, mode, screen, camera and journey come back every time | `boot_here.py trial` |

- **Proof, here**: 1,126 tests, 0 failures on 3d0eedd (`TablesTest` 25 of 25 on 649f142, no rule changed since); `pack` 318 names stood in for, 0 faults; `film` 29 takes; every one of the robot's trials at 0 faults (the log's last entry has
  the list), `two`, `quit` and `onway` once more with lands that take their time; a robot's journey from the gate into the second land (stop 2.1.2) at 0 faults on d11ba8b.
- **Proof, on his PC's true files** (23:00 to 23:17, in the VM, no client): the validation boot with no FAIL and not one warning that 0.7.1 did not have; a full boot on a copy of RPGTEST, exit 0; all 318 names of the game's are there; the robot's journey begins on
  true ground; every camp and place laid on a true Waking Wood, Golden Reach and Standing Stones; home in five stages, 0 of 38,079 cells wrong; the 29 takes of the new enemies with their real bodies and clips: "Nothing has failed".
- **In the interface there is no word his client has not read before**; what is new to it is listed in `docs/first-boot.md`, 2.4.

## A real server without his PC
`python3 tools/boot/boot_here.py pack | forms | journey` (tech notes, "A boot without the game"). 0.8.1: `forms` 92 of 92,
`homewalk` twice (a journey lost, a journey won, the server started again between them), 0 faults. A build of the afternoon was walked from the gate to the last boss with easy numbers. It proves nothing about looks, the client, or whether a name of the game's is right.

## Angel's word: Claude leads
Dec 21, 16:30 to 16:39: "do what you think is best. Swarm all areas"; "2-3 evolutions per spell"; "changing a rule, removing a rule go ahead your in charge now". The same day: the look
first, large checks, no small percentages, more than "battle --> battle", heroes and enemies first, quality over the engine's defaults, "no need to ask me". Dec 22, 08:04: a wider path,
flatter stops, fights less hard; 08:08: use Claude Duet too (there is no way into it from here; the branch `duet/loot` waits for his paste).

## In hand (Dec 22, 23:20)
Nothing runs. The lanes of the day are merged (their reports: `docs/lanes-2026-12-22/`); their worktrees are under `/home/claude/wt/`, the pages they were given under `/home/claude/swarm-2026-12-21/prompts/dec22/`.
`duet/loot` waits for Claude Duet: the loot's rules (page `docs/duet/README.md` on that branch). Nobody else has begun them.

## Next, in order
1. His PC on and his "go": take 0.8.2-f over, one land timed in the VM (`~/val/landtime.sh`, beside 0.7.1), install it (every world closed; 0.7.1 goes to `old_versions/`), then `docs/first-boot.md` part 3 with him, then a film of the fights, then the new enemies by eye and on by default.
2. The enemies' open questions are answered (`docs/lanes-2026-12-22/foes3-read.md`): two hurt voices of their own, four poses that can be held. Small changes to `clips.json`, for the next build.
3. What he says after playing: hard or easy (`RD.FOE1` to `FOE3`, or `foes on`), too long or too short, which evolution looks wrong, which sound annoys.
4. Loot. The Kite Field, if `/rpg check 27` shows that wind can throw a player (its rules are written: `docs/lanes-2026-12-22/places2-report.md`). Home's open ends (`home-report.md`, "Of the design, not built").
5. A second player on the same journey: never tried on foot (two on journeys of their own: `trial two`).

## Measured (Dec 22, 21:15, simulated journeys; every rule of 0.8.2 in: the brisk first day, the first night's evolution, five places)
| Four heroes | Cleared | Minutes | A plain blow, by land | Rounds: a plain fight | Bosses |
|---|---|---|---|---|---|
| Today's enemies (`play`) | 99.9 to 100% (1,000 a band) | 122 to 143 | 31/31/33% of the Mage, 14 to 16% of the Tank | 3.2 on the first day, 3.9 to 4.3 to the end of land 1, 4.7 to 5.1 after it | 7 to 11 |
| The new enemies (`foes`) | 84.0 to 90.4% (500 a band) | 139 to 152 | 28/31/36% of the Mage | 3.5, then 4.4, then 5 to 5.6 | 8 to 12 |

The targets are Claude's call: the size of a hit first, then 85 to 90%. `play` is easy on purpose while he looks at the picture. From full health to down in one round: 1.5% of fights at most. (The Tank's share and the rounds by day are from before the last two rules.)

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
His "go" for the install (asked Dec 22, 23:05): the build changes what his client reads, so he should be there.
