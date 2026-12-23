# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-22, 17:31 Central. His last word: 08:08 Central (from the plane).

## Installed in Angel's game
- **0.7.1**, installed Dec 21 at 22:22 Central (sha256 `cfcfc6e5...5fdb72a`, 10,677,020 bytes; older jars in `FragmentDev/old_versions/`).
  He has played 0.7.0: gate, one fight, the fork, a place, the first night. The game is Hytale 0.8.3.

## Held, ready for his PC
- **0.8.0** (`main`; the jar's name, size and hash stand at the end of this section). Tested here, booted here on stand-ins, **never on his PC and never seen in his game**.
  It changes what the client reads (new `.ui` files, models, sounds): boots in the VM first, then install with him there. **`docs/first-boot.md` is the page for that moment.**
- What is new over 0.7.1:

| Part | In a line | Try it |
|---|---|---|
| The journey | Three lands from the gate to the last boss, ten stops and three nights each, saved at every step | `/rpg journey new` |
| The way | A road 7 wide, level stops 27 across, a light over what is next, the band leading, a push back when he strays | the same |
| The camps and places | The Hollow Oak, the Great Wagon, the Old Stones; the Sleeping Camp, the Watch Ruin, the Old Seam | `/rpg journey night 1 1` |
| Evolutions and cards | 92 evolutions, 50 cards, 15 pairs, 8 trophies, each evolution with a look of its own | `/rpg check 26 <class>` |
| The interface | New fight screen with ten faces, pages for picks, events, the night, the end | `/rpg check 30` |
| Bosses, voices, sounds | Entrances and falls; the band talks; 160 sound events of ours | `/rpg check 25`, `/rpg voice`, `/rpg check 24` |
| Fair hits | A plain blow takes a third of the Mage or less and a sixth of the Tank or less; nobody is aimed at twice running | any fight on the journey |
| The new enemies | 36 creatures of three lands, off until they have been seen | `/rpg rules foes on` |

- **The jar**: `FragmentRPG-0.8.0-a.jar`, 20,211,309 bytes, sha256 `8f559b9fe3c5b093f923af48e0f651eef35c29192b8fb9e9b6a47c90ffbb56a3`, built from 0e72a54, in the workspace's
  `/mnt/user-data/outputs/` (gone with the workspace: then build that commit). Over 16 MB: it goes to his PC in parts (`split -b 6m`).
- **Better wait for 0.8.1**: the robot found faults that lose a hotbar or block a journey after a quit or a crash; they are mended on `lane/t-robot` and are not in 0.8.0-a.

## A real server without his PC
`python3 tools/boot/boot_here.py pack | forms | journey` (tech notes, "A boot without the game"). The jar of 0.8.0: `pack` 0 faults, `forms` 92 of 92,
`journey` to the second day with the numbers the game plays, 0 faults. A build of the same afternoon was walked from the gate to the last boss with easy numbers. It proves nothing about looks, the client, or whether a name of the game's is right.

## Angel's word: Claude leads
Dec 21, 16:30 to 16:39: "do what you think is best. Swarm all areas"; "2-3 evolutions per spell"; "changing a rule, removing a rule go ahead your in charge now". The same day: the look
first, large checks, no small percentages, more than "battle --> battle", heroes and enemies first, quality over the engine's defaults, "no need to ask me". Dec 22, 08:04: a wider path,
flatter stops, fights less hard; 08:08: use Claude Duet too (there is no way into it from here; the branch `duet/loot` waits for his paste).

## In hand (Dec 22, 17:31)
Folder `/home/claude/swarm-2026-12-21/` (`STATE.md` first), worktrees `/home/claude/wt/`, pages `prompts/dec22/`.

| Lane, branch (agent id) | What it is |
|---|---|
| `lane/c-folk` (a3e8e7c89c3577301) | Somebody stands there: Tally, the trader, the people and creatures of the fifteen events |
| `lane/t-robot` (ab2be68501f4c233c) | A robot that quits, loses, crashes, strays and presses everything, before he does |
| `lane/e-home` (af36795c6762438cc) | The Near End: the island between journeys, where lost places moor |
| `lane/g-foes` (a792c3f94ec05f990) | The new enemies' tricks finished on the stage: deep wounds and trick words on the plates, moves, twelve drawings, `/rpg check 21 foes` |
| `duet/loot` | The loot's rules, for Claude Duet |

## Next, in order
1. His PC back: the page `docs/first-boot.md`, then a film of the fights, then the new enemies by eye (`foes/TO_READ.md`) and on by default.
2. Folk, home and the robot's mended faults into 0.8.1.
3. Loot; more events; the numbers by what he says after playing.

## Measured (Dec 22, simulated journeys; the brisk rule of 17:50 in)
| Four heroes | Cleared | Minutes | A plain blow, by land | Rounds: a plain fight | Bosses |
|---|---|---|---|---|---|
| Today's enemies (`play`) | 99.9 to 100% (1,000 a band) | 124 to 144 | 29/31/33% of the Mage, 14 to 16% of the Tank | 3.2 on the first day, 3.9 to 4.3 to the end of land 1, 4.7 to 5.1 after it | 7 to 11 |
| The new enemies (`foes`) | 84.0 to 88.4% (500 a band) | 140 to 154 | 28/31/34% of the Mage | 3.5, then 4.4, then 5 to 5.6 | 8 to 12 |

The targets are Claude's call: the size of a hit first, then 85 to 90%. `play` is easy on purpose while he looks at the picture. From full health to down in one round: 1.2% of fights at most.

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
Nothing: he said not to ask. His PC, when it is back.
