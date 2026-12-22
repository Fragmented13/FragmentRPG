# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-21, 22:20 Central, where Angel's clock is now (his last word: 22:10 Central, "usage almost out if you want to get to a good stopping point").

## Installed in Angel's game
- **0.7.1**, installed Dec 21 at 22:22 Central (sha256 `cfcfc6e5...5fdb72a`, 10,677,020 bytes; older jars in `FragmentDev/old_versions/`).
  586 tests, both boots clean on 0.8.3. Over 0.7.0, which he played: the young band, and the ground, statuses and motes on the stage.
- **What is in it since 0.5.7**: blows timed to the hit, told and broken blows, ten landings of our own, the story's ten people in the seats,
  `/rpg walk [woods | steppe | stones | oaks] [seed]`, and **`/rpg journey [new | back]`**, the first slice of a run on foot (land 1 only).
- **Seen in his game by him**: three lands walked; the ten in check 22; a coop fight; the journey from the gate to the first night.
- **Known faults**: the night's camp does not say where it is (he walked past it); clearings are bare; the heads of the interface's plates ride on
  their frames.
- `/rpg run [coop]` still plays the old 27 stages (the model's set `play`).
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

| Lane, branch (agent id) | What it is | State at the stop, 22:11 |
|---|---|---|
| `lane/c-foot` (af116dfc0136f21c1) | The run on foot | Slice merged (0.7.0). In hand, uncompiled: the camp shown from afar, the road closed while a step waits, `land`'s real sites |
| `lane/c-land` (a3ecd97b882ca7285) | The lands | Edge merged. On the branch: fourteen clearings in two halves, forks that meet again, every kind of stop dressed (3717e4f, booted, not looked at; a felled tree leaves a pit) |
| `lane/c-sites` (af4df73a21ad40d79) | Camps, the three places | Begun on c-land's machinery |
| `lane/c-road` (ae332a51473358ef4) | The journey's rules | Merged up to 922c86c. Its texts (c2ab8e7, de2ff12) are half done: merged by mistake and reverted; **run `git revert e9ef14a` before merging it again** |
| `lane/b-cards` (a7eab8de148ad86cb) | Growth 2 in the model | Done: 92 forms, 50 cards, 15 knots, 838 checks (d79d694); measuring in fights in hand |
| `lane/b-java` (ac494b702fd306529) | Growth 2 in Java | `growth/EVENTS.md` stands; data and fixtures begun |
| `lane/a3-hud` (a84b1355f391bb389) | The new interface, asked for by him | Kit and markup generated, Java begun, not run |
| `lane/a4-sound` (a602bdabec7a60c7d) | Our own sounds | 115 files and 53 events; wiring in hand |
| `lane/a5-bosses` (a240b7e5a1e3d5513) | Boss entrances, the player's own weapon, idles, camera | In hand, uncompiled |
| `lane/d-enemies` (af1ee22fec3de9c21) | Enemies of three lands | `foes/SPEC.md` whole (24 kinds, 6 bosses, 41 rooms); model begun |
| `lane/e-voice` (a226144bc7ea7a536) | The band and Tally speak | All texts redone for a young band of strangers (9e32db3); the game side begun |
| `lane/e-home` (a8e22fb5900369ca9) | Home between runs | Spec and generator; not booted |
| `lane/b-loot` (a647101956da5f7fc) | Dice with runes, charms | Rules in the model (`LOOT=1`); checks next |
| `lane/a1-clips`, `d-heroes`, `a2-hits` | | Merged |

An agent goes on when it is sent a message to its id. Where each stopped is its last commit and its folder's `REPORT.md`. The files of
agents that were cut off are read before they are used.

**Usage**: nineteen agents at once spent a five-hour allowance in 40 minutes. About five at a time from now on.

## Next, in order
1. `onfoot`: the camp and every waiting step shown from afar, the road closed ahead, the band leading to the fire; then `land`'s dressed clearings.
2. `hud`: the new interface with faces and `words.json` (he asked for it on Dec 21, 21:20).
3. `growth-java`, then the picks' screens: the evolutions in the game. `sound`, `bosses`, `voice` as each becomes mergeable.
4. `enemies`, `sites`, `home`, `loot`. One retune to about 67% when cards, journey and enemies are in.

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
