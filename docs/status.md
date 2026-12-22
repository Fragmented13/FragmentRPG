# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-21, 21:15 Central, where Angel's clock is now (his last word: 20:22 Central, "continue").

## Installed in Angel's game
- **0.6.1**, installed Dec 21 at 21:12 Central (sha256 `235754b8...79a55972`, 9,760,288 bytes; 0.1.0 to 0.6.0 are in
  `FragmentDev/old_versions/`). Code at `8d0e920`: 533 tests, both boots clean on 0.8.3.
- **New in 0.6.0**: `/rpg walk [woods | steppe | stones | oaks] [seed]` and `/rpg walk back`; every blow's clip timed to its
  hit; told and broken blows of the Brute and the Chieftain (`/rpg fight brute | chieftain`); `/rpg check 21 reel fights`.
  **Seen in his game**: the walk, three lands, by him (20:57 to 21:03). Not seen: any fight on it.
- **New in 0.6.1**: the story's ten people in the heroes' seats; `/rpg check 22 [name | class | band]`. Not seen yet.
- **What a run plays** is still the model's set `play`: 27 stages, `/rpg run [coop]`, a card every even level, an evolution
  after a mini-boss or boss.
- **Known fault in it**: the Henges (`/rpg walk stones`) has an edge one can fall off. Being mended on `lane/c-land`.
- **The game** is Hytale 0.8.3; the pom builds against it and the VM's `~/game/HytaleServer.jar` is 0.8.3's.

## Angel's word: Claude leads
Dec 21, 16:30 to 16:39: "do what you think is best. Swarm all areas"; "2-3 evolutions per spell"; cards that "make sense
and are different from each other"; "changing a rule, removing a rule go ahead your in charge now"; "do more categories
if you can think of them". Before that, the same day: the look first, large checks, no small percentages, his "+1
fireball or bigger fireball" pattern, more than "battle --> battle", heroes and enemies first, quality over the
engine's defaults, and "no need to ask me". Each call Claude makes is written as Claude's call with its date.

## What is being built
The plan is four large changes, each a build of its own. Working folder `/home/claude/swarm-2026-12-21/` (one folder a
lane, `STATE.md` first), worktrees `/home/claude/wt/`.

| Lane, branch | What it is | State, 21:15 |
|---|---|---|
| `lane/c-land` | The walked lands | First step merged (0.6.0); fourteen clearings, slices, sites, the edge in work |
| `lane/a1-clips`, `lane/d-heroes` | Clips on their hits; the ten people | Merged (0.6.0, 0.6.1) |
| `lane/c-road` | The journey's rules | Plays whole in Java, 50 seeds equal the model line for line; tests being finished |
| `lane/c-foot` | The run played on foot, `/rpg journey` | Being written on the two above |
| `lane/b-cards` | Growth 2 in the model (`GROWTH=2`) | Mage and Warrior in with checks; Tank, Healer, Ranger next; then the Java twin |
| `lane/a2-hits` | Ten landings, then ground, worn things, motes | Landings wired, being tested |
| `lane/a3-hud`, `a4-sound` | Interface, sound | Started; not mergeable |
| `lane/d-enemies` | Three lands of new enemies | Roster picked and measured (`creatures/REPORT.md`); no code |
| loot, story, home | Dice with runes, the band's people, a home | Drafts in the working folder; the story's ten and its keeper Tally are taken |
| First ten minutes, boss moments, co-op | | Not started |

**Usage**: nineteen agents at once spent a five-hour allowance in 40 minutes. About five at a time from now on.

## Next, in order
1. The journey's first slice (`/rpg journey`): gate, walk, enemies in sight, a fight, a fork, a place, a camp's night, dawn.
2. The landings and the stage's parts (`growth/STAGE.md`), growth 2 in the model, then its Java twin and the picks' screen.
3. The enemies by land. One retune to about 67% when cards, journey and enemies are in.
4. Interface and sound as the second look build; then loot, story, home, the first ten minutes.
5. A film of 0.6.1 when he gives control: `/rpg check 21 reel fights`, `22 band`, the Brute and the Chieftain.

## Measured, what is installed (Java simulator, Dec 16 evening)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes, without a healer 64.2%. A hero alone, by company: 64.0 to
67.8. On screen (`pace 200 play`, Dec 17): 27.5 minutes a run, 27.1 alone. All of it changes with growth 2 and the
journey, and is tuned again then.

## Parked, behind keys, not to be started without his word
- **The Skald**: rules and stage on main behind `SKALD=0`; her cards on `night/m7` (`/home/claude/wt/m7`), unread.
- **The old run economy** (gold, trader, doors, events as checks): on main in the model, keys off; `night/e2`. The
  journey replaces most of it.
- **Traits**, the witch's told Chant (`AURA=2`), the Zombie's harder stand (`STAND=16`).
- **Beasts as allies** get no new art, cards or picks.

## The research (outside every repository)
`/home/claude/refs-2026-12-17`, `/home/claude/skills-2026-12-21`, `/home/claude/look1-2026-12-21` (his game's clips on
film, and the tools that cut film), `/home/claude/swarm-2026-12-21`. The result of the look's research is the design
doc's tab "The art pass" (`docs/design/art-pass.md`).

## Older open items
A class twice in a party; the Healer alone is slow; Tank and Warrior with Bear and Owl clear 79%; `play` as the model's
default; a JDK 27 in the VM before Update 9. Left on his PC: five proof jars in `Hytale/_claude_scratch/swarm/walk/`.

## Waiting on Angel
Nothing: he said not to ask. He opens the game himself when a filmed session is wanted.
