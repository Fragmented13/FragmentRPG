# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-21, 16:30 Central, where Angel's clock is now (his last word: 15:24 Central, below).

## Installed in Angel's game
- **0.5.6**, installed Dec 17 at 21:17 his time with every world closed (sha256 `c39daf74...ae8e1a9c`, 9,519,578
  bytes; staged as `FragmentDev/FragmentRPG-0.5.6-a.jar`; 0.1.0 to 0.5.5 are kept in
  `UserData/FragmentDev/old_versions/`). Main at `943dd29`: 512 tests, 0 failures; validation boot on 0.8.3 exit
  0 with no FAIL; full boot on a copy of RPGTEST exit 0. **It is 0.5.5 plus one thing: `/rpg check 21`**, which
  plays any of the game's clips on any creature (by name, or `/rpg check 21 reel beasts | undead | trorks |
  heroes`). Nothing a fight plays changed. Check 21 itself is not seen in his game. To go back: 0.5.5's jar.
- **0.5.5 he tested** (Dec 17, 20:34 to 20:54 Eastern; his log read Dec 21): a Mage run with Bear, Wolf and Owl,
  stages 1 to 8 played and won in 47 to 192 s each, then `/rpg skip 5` and `/rpg win`; three card picks, all Long
  Glow. Of 123 aimed clicks the game named nothing for 31, which were read against the picture. Eight clicks
  for Soothe in two seconds changed nothing: a refused order's reason is shown on the bar and not logged.
  RPGTEST has not been opened since, so check 21 is unseen.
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
**Dec 21, 15:20 Central**: "before we start that real quick get this https://github.com/vercel-labs/skills and do
it and see if anything pops up, a few more things i feel like we should focus less on combat and Game Balance,
Asymmetric Balance, etc. like one thing i saw while playing was like 10% fire damage; we talked about this how i
dont like that seems like its just a waste ... i really dont like really like small % increases, and that goes
for like almost upgrade i saw, and i also saw level ups but you didnt choose upgrades for your allies?. so am
kind of in the mindset of well we got something right now lets try and make it look good and then come back and
fix up all of that. what do you think?" and at 15:24: "run agents, if it helps".
Read as, and answered yes: **the look first, the rules after.** No rule and no number changes during the art
pass, only faults he finds. Upgrades that are a small percentage go, and allies get picks of their own, both in
the rules pass after the look. In the main tab's table: "Look before rules" and "No small percentages" Decided,
"Picks for allies" Proposed (it was a question). His earlier word on small increases was not found in the
table or the log. The Skald, the economy and traits stay parked. At most one question, as a reply's last
paragraph.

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
skills over 36 searches; nothing is installed. Agents of Dec 21: four on Sonnet at 165 to 187 thousand tokens,
two on Opus at 362 and 427 thousand.

## Stopped work (the usage limit ended three agents on Dec 17 at about 10:40; nothing of it is merged)
`night/m7` (`/home/claude/wt/m7`): the Skald's ten cards and two evolutions in four commits, stopped while
compiling, no report, no weights. `night/e2` (`/home/claude/wt/e2`): E3 in six commits (a check that can fail,
the fifteen events reworked, camp actions), stopped on its odds check, no report. `night/t1`: nothing. Both
are behind keys that are off and are parked with the rules pass. Before a merge: read the diff, then every
check (`mvn -o -q package`, `check_d20.py`, `export_d20.py --check`, `odds_d20.py`, 20 minutes).

## Next, in order
1. **Look 1, creatures play their own clips** (task 154). With 0.5.6 in his game: `/rpg check 21 reel undead`,
   then `beasts`, `trorks`, `heroes`; his log lists each model's sets. What shows goes into `clips.json` with a
   wind-up by weight (common 9 to 15 ticks, heavy 24 to 30, a boss 30 to 51), two hurts and a heavy one, seen in
   a fight before look 2. It needs him at the game or his word to take control.
2. **What needs no game**, from the craft report: a word over a unit stays 0.4 s plus 0.05 s a letter;
   `hud_proof.py` fails overlapping pieces; a test that no cue list starts more than three white flashes in a
   second; log a refused order's reason. Each is the interface or a check, not a rule of the game.
3. **Trials in his game, with him told**: a white flash of 0.03 to 0.05 s beside today's 0.10 (check 18); a
   told blow's wind-up of 0.9 s or more (Burst and Earthsplitter play the ordinary sweep's 0.5 s today): Motion
   tab first; the folder-pack reload (tech notes) as a way to try effects with no rebuild; a status on a bone by
   `SpawnModelParticles`.
4. **Parked, behind keys, not to be started without his word**: the Skald (her cards' branch, Tempo's Strike,
   her weights), the economy (E3's branch, the Java twin, one retune; a potion near 15), traits (T1's prompt).
5. Older open items: a class twice in a party; the Healer alone is slow; Tank and Warrior with Bear and Owl
   clear 79%; Guard's share is 2% to 7%; `play` as the model's default; a JDK 27 in the VM before Update 9.

## Waiting on Angel
Look 1 needs his game: he runs the four reels of check 21, or says to take control. The review tab's last table
("Waiting on you") lists his older calls: a played and timed run, the names, Void for a class or not, seats by
class, bounties for the nemesis, the ten looks.

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist; four reactions; Dazzle; Guard readies
a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read the party's seats; the
class question on. Since 0.4.0: the Omen and its break; Bloat and Burst; Earthsplitter; Bloodrage; the Ghoul's
sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the lone table. Since 0.5.0: the Ranger with her pool,
seat and lone weights, and her stand-in. Built and off (Dec 17): the Skald's second rule and kit; gold as the
party's, the trader, doors that promise, events as checks. Designed and not built: no flip and no stacked help
on an event's die, camp actions, traits, the roster past six classes, bounties.
