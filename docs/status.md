# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-24, @@TIME@@ Central. His last word: Dec 24, 17:42 Central ("I wont be here anymore when you take control ... Do whatever maybe it wont"). Until then he had set the PC up so that Claude can play his game while he is away, and it worked all evening.

## Installed in Angel's game
- **0.9.0** (@@LETTER@@), installed Dec 24 at @@AT@@ Central (sha256 `@@SHA@@`, @@BYTES@@ bytes, built from @@COMMIT@@). Hytale 0.8.3. Earlier letters lie in `FragmentDev/old_versions/`; his world as it was before in `FragmentDev/world_backup_before_0.9.0-d`.
- **His own save** is as he left it on Dec 23: the second land, saved with 0.8.2. Every test of the evening wrote over it and it was put back with the world closed. `/rpg journey` goes on with it.
- Seen by his client: @@SEEN@@. `tools/new_to_client.py` reads this line and says what in a build is new to it.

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
1. What he says after playing 0.9.0: too hard or too easy (`/rpg rules hard on`, `Switches.GENTLE`), which trick is not understood, which evolution looks wrong or boring, which sound annoys.
2. Dear moments: the waves that run over the ground are 532 to 704 nodes each (`reel6.py cost`), and his PC runs hot.
3. Loot (Duet's, or ours if he says so). The Kite Field, if `/rpg check 27` shows that wind can throw a player.
4. A second player on the same journey: never tried on foot (two on journeys of their own: `trial two`).
5. A tester's jump writes over the saved journey: it should keep the old one aside.
6. Sixteen old trial pictures the client turns away (`Particles/FragmentRPG/Trial_*.png`, sizes that are no multiples of 32): a line each in its log, nothing else.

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
