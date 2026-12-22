# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-21, 20:38 Central, where Angel's clock is now (his last word: 20:22 Central, "continue").

## Installed in Angel's game
- **0.5.7**, installed Dec 21 at 16:15 Central (sha256 `eb5cf889...2c38384f42`, 9,520,012 bytes; 0.1.0 to 0.5.6 are in
  `FragmentDev/old_versions/`). Code at `00f4c87`: 512 tests, both boots clean on 0.8.3. Over 0.5.5 it has `/rpg check
  21` (any of the game's clips on any creature) and the game's own clips in fights; **none of that is seen in a fight
  yet.** He played 0.5.5 on Dec 17.
- **What it plays**: the model's set `play`: a run of 27 stages; alone with the company you pick (Mixed, Wolves, Pack,
  Bears) or `/rpg run coop`; every even level a card of three; after a mini-boss or boss an evolution. `/rpg fight
  [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop`.
- **Known fault in it**: the Skeleton Archer's wind-up sound loops to the end of the fight. Mended on `lane/a1-clips`.
- **The game** is Hytale 0.8.3; the pom builds against it and the VM's `~/game/HytaleServer.jar` is 0.8.3's.

## Angel's word: Claude leads
Dec 21, 16:30 to 16:39: "do what you think is best. Swarm all areas"; "2-3 evolutions per spell"; cards that "make sense
and are different from each other"; "changing a rule, removing a rule go ahead your in charge now"; "do more categories
if you can think of them". Before that, the same day: the look first, large checks, no small percentages, his "+1
fireball or bigger fireball" pattern, more than "battle --> battle", heroes and enemies first, quality over the
engine's defaults, and "no need to ask me". Each call Claude makes is written as Claude's call with its date.

## What is being built (nothing of it is on main or in his game yet)
The plan is four large changes, each a build of its own. Working folder `/home/claude/swarm-2026-12-21/` (one folder a
lane, `STATE.md` first), worktrees `/home/claude/wt/`.

| Lane, branch | What it is | State, 20:38 |
|---|---|---|
| `lane/c-land` | Hytale's generated lands walked on foot; `/rpg walk` | Being written, from `walk`'s proven classes |
| `lane/a1-clips` | Every clip timed to its hit, poses, boss moments | Being brought to a mergeable state |
| `lane/b-cards` | Growth 2 in the model (`GROWTH=2`): evolutions, cards | Engine runs with the Mage; all five class lists written (92 evolutions, 50 cards, 15 pairs); being taken in |
| `lane/c-road` | The journey in the model (`ROAD=2`) | Model plays whole journeys; Java has only how a fight opens |
| `lane/d-heroes` | Fifteen heroes as bodies beside you | Data, models and roles; no Java, no tests |
| `lane/a2-hits`, `a3-hud`, `a4-sound` | Hits, interface, sound | Started; not mergeable |
| `lane/d-enemies` | Three lands of new enemies | Roster picked and measured (`creatures/REPORT.md`); no code |
| loot, story, home | Dice with runes, the band's people, a home | Drafts in the working folder |
| First ten minutes, boss moments, co-op | | Not started |

**Usage**: nineteen agents at once spent a five-hour allowance in 40 minutes. About five at a time from now on.

## Next, in order
1. `/rpg walk` into a build and into his game: he walks a land.
2. Clips merged (one group build), with the filmed session of `/rpg check 21 reel retest` and three fights.
3. Growth 2: the five classes in the model with a check each, SPEC, the Java twin, the picks' screen.
4. Heroes in the seats, then the journey on foot (`onfoot`), then the enemies by land. One retune to about 67%.
5. Hits, interface and sound as the second look build; then loot, story, home, the first ten minutes.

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
