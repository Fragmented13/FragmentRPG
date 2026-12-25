# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-25, 12:15 Central. His last words: Dec 25, 11:43 and 11:52 Central (the build log has them whole). His PC was to be off for about an hour; the game stood at its main menu, nothing of ours runs there.

## In work: 0.10.0, "smaller, quieter, richer" (branch `build/0100`, worktree `/home/claude/wt/ship090`)
| Lane | Makes | State |
|---|---|---|
| s1-small, s2-words | the interface at 70%, no clutter over enemies; texts of 60 letters at most, nobody talks unasked | running |
| s3-things, s4-chest | the chest after a fight: its rules; the chest and the things in the world | running |
| s5-points | attribute points and the hero's page | running |
| s6-paint | the card pictures anew | running |
| s7-refs | references: interface, bases, rewards | running |
| s8-base, s9-pack | the base in blocks; what it does | s8 running, s9 not started |
The decisions are rows of the main tab (Dec 25); the designs are the doc's tabs "The base" and "Treasure and points". The lanes' pages: `/home/claude/swarm-2026-12-21/prompts/dec25/`.

## Installed in Angel's game
- **0.9.0** (0.9.0-f), installed Dec 24 at 23:39 Central (sha256 `631857f514760eb5374985ce8266e79386c68046f020a118ae3254447fb1eca2`, 44,214,584 bytes, built from b0c7732d). Hytale 0.8.3. Earlier letters lie in `FragmentDev/old_versions/`; his world as it was before in `FragmentDev/world_backup_before_0.9.0-d`.
- **His own save** is as he left it on Dec 23: the second land, saved with 0.8.2 (compared with the copy again on Dec 25, 00:53). `/rpg journey` goes on with it.
- Seen by his client: `b0c7732d` (0.9.0-f: a quarter of an hour of it was played and filmed on Dec 25, 11:30 Central). `tools/new_to_client.py` reads this line and says what in a build is new to it.
- What proves 0.9.0-f so far: the whole suite (1,301 tests, and the tables' 25), the pack boot, the validation boot and a full boot on the game's true files, the trials `quit`, `leave` (10 starts), `won`, `lose` and `strangers` with 0 faults.

| What is new over 0.8.2, which he played | Try it |
|---|---|
| The art pass for everything: every move, every evolution, every status, shields, heals, deaths, the ground, the whole interface, 271 sounds | `/rpg check 26 Mage` (or another class, or `all`) |
| Each land has its own enemies, 36 with a trick each; whoever he meets for the first time has a card that says what it does and what to do about it | `/rpg journey` |
| Eight bosses: a crest as they come in, what they wear once they are hurt, a fall of their own; larger on the screen | `/rpg check 25 chieftain enters half falls won` |
| Won: the band before the lens, then the road again. A won land: the next land's gate comes up before him. A won journey: straight to the last gate | any fight |
| Whoever has learned something waits before him: walk up to them, or press F | after any day |
| The band in better clothes and weapons with each land; camps, places, forks and a map of their own | the road, key 2 |
| Who quits in the middle of a journey comes home to the island at the next login | quit, and come back |

## A real server without his PC
`python3 tools/boot/boot_here.py pack | forms | journey | trial <word>` (tech notes, "A boot without the game"). It proves nothing about looks, the client, or whether a name of the game's is right.

## Angel's word: Claude leads
Dec 21, 16:30 to 16:39: "do what you think is best. Swarm all areas"; "2-3 evolutions per spell"; "changing a rule, removing a rule go ahead your in charge now". The same day: the look
first, large checks, no small percentages, more than "battle --> battle", heroes and enemies first, quality over the engine's defaults, "no need to ask me". Dec 22, 08:04: a wider path,
flatter stops, fights less hard; 08:08: use Claude Duet too (there is no way into it from here; the branch `duet/loot` waits for his paste). Dec 23, 21:12 and 22:57: the art pass for everything, the interface too. Dec 24, 16:31: "swarm/run agents, go ahead and run hytale your self to test".

## Next, in order
1. **Finish and join 0.10.0**: s1's 70%, s2's texts, s3, s1's fight and screens, s4, s5, s6, then s8 and s9; the whole suite, the boots, the trials; install with every world closed; one filmed session. Never seen in his game yet: the third land's bosses, Hedera, elites and their signs, a fork, coming home after quitting, the last gate's row, `/rpg check 26 all`.
   After a session in RPGTEST his save goes back from `FragmentDev/world_backup_before_0.9.0-d` (four folders of `Fragment_RPG`, and `journeys/<id>.out` goes). Done last on Dec 25 at 11:44.
2. What he says after playing 0.9.0: too hard or too easy (`/rpg rules hard on`, `Switches.GENTLE`), which trick is not understood, which evolution looks wrong or boring, which sound annoys.
3. Still thin: 44 of the 92 evolutions have no sound of their own (plainest: Battle Cry, Battering Ram, Not Yet, Even Hands, New Friend); the Spider, the Mosshorn and the Void Tentacle still borrow a voice; the Feastmaster's double attack has no moment; a first fight that teaches the interface.
4. Dear moments: the waves that run over the ground are 532 to 704 nodes each (`reel6.py cost`), and his PC runs hot.
5. The Kite Field, if `/rpg check 27` shows that wind can throw a player.
6. A second player on the same journey: never tried on foot (two on journeys of their own: `trial two`).
7. A tester's jump writes over the saved journey: it should keep the old one aside.
8. Sixteen old trial pictures the client turns away (`Particles/FragmentRPG/Trial_*.png`, sizes that are no multiples of 32): a line each in its log, nothing else.

## Measured (Dec 23, simulated journeys of the four heroes he plays, `RD.FOE` 0.7; since Dec 24 it is 0.65)
| | Cleared by a careful player | ... by one who wastes 3 turns in 10 | ... 5 in 10 | Rounds: mini-boss, boss |
|---|---|---|---|---|
| The lands' own enemies as they play | 100% | 98% | 82% | 6, 7 |
| ... at full strength (`/rpg rules hard on`) | 93.5% | 67% | 17% | 5 to 7, 7 to 8 |

## Parked, behind keys, not to be started without his word
- **The Skald**: rules and stage on main behind `SKALD=0`; her cards on `night/m7` (`/home/claude/wt/m7`), unread.
- **Traits**, the witch's told Chant (`AURA=2`), the Zombie's harder stand (`STAND=16`). **Beasts as allies** get no new art, cards or picks.
- `/rpg run [coop]` still plays the old 27 stages; with the evolutions on it is easier than it was tuned for.

## The research and the films (outside every repository)
`/home/claude/refs-2026-12-17`, `/home/claude/skills-2026-12-21`, `/home/claude/look1-2026-12-21`, `/home/claude/swarm-2026-12-21` (the lanes' folders, their pages under `prompts/`). His game on film: `Videos/Captures` on his PC, Dec 24.

## Older open items
A class twice in a party; the Healer alone is slow; a JDK 27 in the VM before Update 9.

## Waiting on Angel
Nothing.
