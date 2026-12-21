# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-21, 16:35 Central, where Angel's clock is now (his last word: 16:06 Central, below).

## Installed in Angel's game
- **0.5.7**, installed Dec 21 at 16:15 Central with every world closed (sha256 `eb5cf889...2c38384f42`, 9,520,012
  bytes; staged as `FragmentDev/FragmentRPG-0.5.7-a.jar`; 0.1.0 to 0.5.6 are in `FragmentDev/old_versions/`).
  Main at `00f4c87` for the code: 512 tests, 0 failures; validation boot on 0.8.3 exit 0, no FAIL; full boot on a
  copy of RPGTEST exit 0. Over 0.5.5 it has `/rpg check 21` (any of the game's clips on any creature: a role and up
  to nine clips, or `reel beasts | undead | trorks | heroes | retest`), and **the game's own clips in fights**: the
  Trork warrior winds up with Growl and casts with Roar, the chieftain winds up with Enraged, the witch casts with
  Rally, the zombie swings, the archer's bow snaps as the arrow leaves, a dazed zombie or archer takes its heavy
  hurt. **None of that is seen in a fight yet.** To go back: 0.5.6's or 0.5.5's jar.
- **Seen in his game by Claude on Dec 21** (0.5.6): the four reels of check 21, 74 clips on 11 creatures, filmed
  and cut into strips (tech notes, last section). He played 0.5.5 on Dec 17: a Mage run through stage 8.
- **Over 0.5.0 it adds**: the game's listener forwards every event (a broken Omen's word and lost turn,
  "Bloated", the Ranger's Quarry, Follow Shot, Steady and Kill Draw are told now); a card's free Strike plays;
  the plates say what the rules say at every ask (`PlateTruthTest`); every creature's and ally's move has its
  own picture. The Skald's rules and stage are inside, behind `SKALD=0`: nothing of her shows.
- **0.5.0 added the Ranger; 0.4.0 enemies that ask for an answer** (the Omen, Bloat and Burst, Earthsplitter,
  Bloodrage, the Ghoul's sure Numb). What it plays is the model's set `play`: the d20 tab's last three sections.
- **In a run**: alone, the class, a style if one is unlocked, the company (Mixed, Wolves, Pack, Bears); `/rpg run
  coop` plays the four first classes. Every even level a card of three; after a mini-boss or boss an evolution.
  `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before.
- **The game** is Hytale 0.8.3 since Dec 17, 20:28 his time (tech notes, last section); the pom builds against
  0.8.3 and the VM's `~/game/HytaleServer.jar` is 0.8.3's. Last version seen in his game by Claude: 0.1.49.

## Measured, what is installed (Java simulator, 0.5.0's `play.json`; Dec 16 evening)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes, without a healer 64.2%. A hero alone, in the order
Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9, 65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5, 65.3,
66.3; Healer 67.3, 67.2, 67.8, 65.2; Ranger 67.0, 66.0, 66.5, 66.3. Runs take 95 to 183 minutes (the Healer's 122
to 183). At 1,000 runs: two heroes with Bear and Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer
53.1; three with a Bear 63.4 to 69.2, but Tank, Mage and Healer 78.9; the Ranger in the Mage's seat 68.1, in the
Healer's 58.4, in the Warrior's 39.6. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a Stagger,
and 1.2 land; Guard is 2% to 7% of party actions. On screen (`pace 200 play`, Dec 17): 27.5 minutes, 27.1 alone.

## Built and not installed
- **The Skald**, on main behind `SKALD=0`: rules (model and Java) and her way through the stage, the road and
  the HUD. 43.9% in the Mage's seat with no weight of hers, four heroes 69.4%. Not offered: of 854 moves in ten
  runs 544 are Jeer, 1 is Tempo, 1 War Chant. Her cards are on `night/m7` (below), unread.
- **The run's economy**, on main in the model only, every key off: gold as the party's, a trader, doors that
  promise, fifteen events as checks (ten of them false choices). E3's mends are on `night/e2` (below), unread.
- **The witch's told Chant** (`AURA=2`) and the Zombie's harder stand (`STAND=16`): built, off.

## Angel's word
**Dec 21, 16:02 and 16:06 Central** (whole in `docs/handover-2026-12-21.md`): he plans to hand the project to an
Opus model and asked for a brief. Read as seven standing instructions: **swarm; test in large groups, never one
animation; keep gathering references; his PC is open; do not ask, do what is best and most fun; quality over the
engine's defaults; heroes and enemies first, the allies set aside.** He wants free movement at camp and in areas
as Grimwilds has it, "and more and better", and more than "battle --> battle". His pattern for upgrades: "+1
fireball or bigger fireball, or fire spreads, more aoe damage, longer lasting fire tick damage", evolutions a step
further. Earlier the same day (15:20): the look first; no small percentages; allies got no picks (a question).
In the main tab's table: seven rows of Dec 21, five Decided and two Proposed. He gave control of the game at
15:42 ("go ahead"). The Skald, the events branch and traits stay parked.

Standing defaults: a build is tested here and booted in the PC's VM, the old jar kept; one that changes what the
client parses and was not seen in his game is staged, not installed; a call made without him is "Claude's call";
art stays our own scripts; Hytale is not driven while he is away.

## The research (workspace, outside every repository: `/home/claude/refs-2026-12-17`, `/home/claude/skills-2026-12-21`)
All of it is written up, and the design doc's new tab **"The art pass"** (`docs/design/art-pass.md`) holds the
result: six looks in order, the numbers each is held to with what the game plays today beside them, the tools,
the library and what it lacks. Each lane has a `REPORT.md`.

| Lane | Saved | State |
|---|---|---|
| `hud`, `hits`, `sound`, `motion` | 209, 110, 76 and 64 reference lines | Written up Dec 21 by four agents that reopened 67 pictures and corrected 38 lines |
| `vanilla` | Hytale 0.8.3's own effects, clips, shakes, sounds, interface | Claude, Dec 17; in the tech notes |
| `tools` | 50 candidates, 16 picks | Dec 17; licences checked in the clones; nothing installed |
| `skills-2026-12-21/craft` | 21 skill sets read | Ten additions proposed to our own skills; conflicts with the Motion tab listed |
| `skills-2026-12-21/hytale` | 6 Hytale skill sets | Mostly invented; four server facts found, in the tech notes |

The skills tool he pointed at (`npx skills find`, run in a scratch folder with telemetry off) listed 2,830
skills over 36 searches; nothing is installed. The six agents of Dec 21 used 1.48 million tokens.

## Stopped work (the usage limit ended three agents on Dec 17 at about 10:40; nothing of it is merged)
`night/m7` (`/home/claude/wt/m7`): the Skald's ten cards and two evolutions in four commits, stopped while
compiling, no report, no weights. `night/e2` (`/home/claude/wt/e2`): E3 in six commits (a check that can fail,
the fifteen events reworked, camp actions), stopped on its odds check, no report. `night/t1`: nothing. Both
are behind keys that are off and are parked with the rules pass. Before a merge: read the diff, then every
check (`mvn -o -q package`, `check_d20.py`, `export_d20.py --check`, `odds_d20.py`, 20 minutes).

## Next, in order: `docs/handover-2026-12-21.md` is the plan
1. **Lane A, the look, group 1** as one build and one filmed session: every unit's clips from the game's own
   (timed to the hit), the flash, stop and shake by weight, a told blow's wind-up and its breaking, a newcomer's
   Spawn. In his game: `/rpg check 21 reel retest`, three coop fights, a Brute and a Chieftain fight.
2. **Lane B, the cards** (prompt U1): the d20 tab's last section into the model behind a key, measured, then Java.
3. **Lane C, more than fights**: study Grimwilds (a Roblox game; play it on his PC) and others, propose a camp
   and areas walked freely with mocks, then build. **Lane D**: what a lone player has beside him without allies.
4. **Parked, behind keys, not to be started without his word**: the Skald (her cards' branch, Tempo's Strike,
   her weights), the economy (E3's branch, the Java twin, one retune; a potion near 15), traits (T1's prompt).
5. Older open items: a class twice in a party; the Healer alone is slow; Tank and Warrior with Bear and Owl
   clear 79%; Guard's share is 2% to 7%; `play` as the model's default; a JDK 27 in the VM before Update 9.

## Waiting on Angel
Nothing: he said not to ask. He opens the game himself when a filmed session is wanted. Older open calls are in
the review tab's last table.

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist; four reactions; Dazzle; Guard readies
a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read the party's seats; the
class question on. Since 0.4.0: the Omen and its break; Bloat and Burst; Earthsplitter; Bloodrage; the Ghoul's
sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the lone table. Since 0.5.0: the Ranger with her pool,
seat and lone weights, and her stand-in. Built and off (Dec 17): the Skald's second rule and kit; gold as the
party's, the trader, doors that promise, events as checks. Designed and not built: no flip and no stacked help
on an event's die, camp actions, traits, the roster past six classes, bounties.
