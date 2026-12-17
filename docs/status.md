# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-17, 09:55 Angel's time (his last word: 07:37, below).

## Installed in Angel's game
- **0.5.0**, installed Dec 16 at 19:57 his time with every world closed (sha256 `5a60cf7c...8a71`, 8,588,601
  bytes; 0.1.50 to 0.4.0 are kept in `UserData/FragmentDev/old_versions/`). Tested (452 tests), both boots on his
  PC, **not seen in his game**. To go back: move `Mods/FragmentRPG-0.5.0.jar` out and an old jar in (a save
  written by 0.2.x or later is read by 0.2.x and later only; a run saved as a Ranger is read by 0.5.0 only).
- **What 0.5.0 adds: the Ranger**, the fifth class cell of `/rpg run` played alone. Back rank; her Strike and shots
  fly the game's arrow, Arrow Rain and Skyfall land as an area, Quarry marks an enemy; Kill Draw, Follow Shot, her
  power Steady; ten cards, two evolutions. She stands as the Skeleton Archer's role (`stage.json` `standInBy`).
- **What 0.4.0 added: enemies that ask for an answer.** An Omen is a blow shown a whole round ahead with pips: hits
  on its maker take pips, and with the pips gone or a Stagger landed it breaks; a member who guards is only grazed.
  The Brute's Bloat and Burst, the Chieftain's Earthsplitter and Bloodrage, the Ghoul's sure Numb.
- **Told worse in his game than was said** (found Dec 17; he was told at 08:07): in 0.4.0 and 0.5.0 a broken
  Omen's word and lost turn, "Bloated", the Ranger's whole Quarry, her Follow Shot's action and the words Steady
  and Kill Draw are silent. The rules are right and nothing hangs. The held build mends it (next section).
- **What it plays** is the model's set `play` (`play031` keeps what 0.3.x played, `play021` what 0.2.1 did; with
  `RANGER=0` it plays 0.4.0's game roll for roll): the d20 tab's last three sections (`docs/design/d20-draft.md`).
- **In a run**: alone, the class, a style if one is unlocked, the company (Mixed, Wolves, Pack, Bears); `/rpg run
  coop` plays the four first classes. Every even level a card of three; after a mini-boss or boss an evolution.
  `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before.
- The game is Hytale 0.8.1 since Dec 12 (0.8.2 is out; the pom builds against 0.8.1). Last version seen in his
  game by Claude: 0.1.49 (Dec 13); seven builds since are booted and not seen.

## Measured, what is installed (Java simulator, 0.5.0's `play.json`; Dec 16 evening)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes, without a healer 64.2%. A hero alone, in the order
Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9, 65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5, 65.3,
66.3; Healer 67.3, 67.2, 67.8, 65.2; Ranger 67.0, 66.0, 66.5, 66.3. Runs take 95 to 183 minutes (the Healer's 122
to 183). At 1,000 runs: two heroes with Bear and Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer
53.1; three with a Bear 63.4 to 69.2, but Tank, Mage and Healer 78.9; the Ranger in the Mage's seat 68.1, in the
Healer's 58.4, in the Warrior's 39.6. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a Stagger,
and 1.2 land; Guard is 2% to 7% of party actions. On screen (`pace 200 play`, Dec 17): 27.5 minutes, 27.1 alone.

## Built and not installed
- **0.5.3, tested and held** (main `2c0e947`; 493 tests, 0 failures; export current; jar
  `/mnt/user-data/outputs/FragmentRPG-0.5.3-a.jar`, sha256 `a928b9d1...a7de5cc7`, 9,511,405 bytes). Over 0.5.0:
  the listener forwards every event (`TeeTest`); a card's free Strike plays on the stage; **the plates say what
  the rules say at every ask** (`PlateTruthTest`, whole runs: 3,417 disagreements in 35,417 asks before, 0 now);
  **every creature's and ally's move has its own picture** (Burst, Earthsplitter, Hex, the Owl's, six fell to the
  Mage's staff before); the Skald's twelve pictures are in the kit. Nothing new for the client to parse.
  Main has moved past it (the Skald's kit, behind her key). **When the PC is back: build main under a new
  version, stage, both boots, install**, and say so in the chat.
- **The Skald**, on main behind `SKALD=0` (model and Java; main `6842cb8`: 501 tests, `check_d20.py` 4,191, odds
  73,440 rolls 0 differ). Kit since S4: Jeer at level 1 (1.4), War Chant at 3 (let go at 9), Rousing Air, Tempo,
  Dirge (1.0); a Verse rolls a missed party roll again, a grazed one only while her pool is full. Read Dec 17:
  43.9% in the Mage's seat with no weight of hers, four heroes 69.4%. Fitted by the agent, not set: her seat
  0.426 (67.1%), alone 0.786, 0.668, 0.835, 0.734 (66% to 71%, on a steep slope). Her cards and her stage are at
  work (below). War Chant is a dead button (0.19 a run).
- **The run's economy**, on main in the model only, every key off and held from the export: gold as the party's,
  split (`GOLD`, `PAY_SPLIT`), a trader, doors that promise (`DOORS=2`), fifteen events as checks on the d20
  (`EVENTS`), `rules/tools/econ_d20.py`. Readings at 300 runs: a hero with allies loses about 12 points to the
  economy at a potion of 25 and about 5 at 15; ten of the fifteen events are false choices because a check
  almost never fails. E3 (at work) mends that and adds camp actions. No Java, no screen, no retune.
- **The witch's told Chant** (`AURA=2`) and the Zombie's harder stand (`STAND=16`): built, off.

## Angel's word
**Dec 16, 00:35 his time**: "Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that
just go with your gut dont ask me questions just keep building. ... Either keep going untill you run out of usage
or I stop you ... So after this dont ask me for perms cause I wont be awake". "Continue" at 06:13, 11:33, 17:17.

**Dec 17, 07:37**: "Alright no pc for now, would that be a problem? If so let me know if not continue". Read as:
keep building; he was told it is no problem and what waits for the PC. **Until the PC is back nothing can be
booted, staged or installed, and no Hytale file can be read**: a finished build is tested and held, and the
newest held build is booted and installed when the PC returns.

Three defaults told to him stand: (1) a build is tested here and booted in the PC's VM, installed only if its
interface uses pieces proven in his game, the old jar kept, anything riskier staged; (2) his standing calls stay,
and a call made without him is "Claude's call" in the design doc, the old rules one key away; (3) art stays
basic and our own scripts. Hytale itself is not driven while he is away (the Claude window covers the game).

## Agents (three at work since 09:50 to 09:55 on Dec 17, his time; none of these merged)
New agents with whole prompts each time: resuming one with a long transcript costs several times more. Each
commits as it goes, so a stop loses little: read its branch before starting the piece again.

| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/m7` | `/home/claude/wt/m7` | C7 and C8 (`docs/prompts.md`, "The Skald's pool"): her ten cards and two evolutions, model then Java, then her weights with the cards in, measured and not set. Agent `aca026d63067b3160` | `.../code/C7-REPORT.md` |
| `night/j11` | `/home/claude/wt/j11` | R6 (`docs/prompts.md`): the sixth class cell, her moves, "Verses 2" on her plate, a Refrain shown as a second die, Encore on the power button, whole-run tests; nothing changes with her key off. Agent `a3889f7f2c65343c5` | `.../code/R6-REPORT.md` |

| `night/e2` | `/home/claude/wt/e2` | E3 (`docs/prompts.md`, last section): no flip and no stacked help on an event's die, the fifteen events' answers reworked, then camp actions; model only, no retune. Agent `a9d01631dc291d0cb` | `.../code/E3RUN-REPORT.md` |

Written and not started: T1 (traits; model, after E3: both touch the camp). Reports are in `/home/claude/review-2026-12-16/code/`. Before any merge: read the diff,
`mvn -o -q package` from fresh reports, `check_d20.py`, `export_d20.py --check`, `odds_d20.py` (20 minutes;
skipped only when no file under `rules/` changed). A change to the played set makes its eleven fixtures again
(`rules/results/d20/README.md`), and tests that lean on `Rules.play()` may hold its old content.

## Next, in order
1. **The Skald**: the two hand-backs; then what her cards ask of the stage (a second Verse on one roll, a Verse
   kept, Last Stanza's graze), her weights set from a fresh fit, `SKALD` on in `play` with its fixtures, the d20
   tab's section first, a build (0.6.0).
2. **The run's economy**: E3, then the Java twin and the road's questions, one retune after all of them (a
   potion near 15 is where the readings point), and the d20 tab's section before anything is turned on.
3. **Traits** (T1, then Java and the plate's pips): his "New traits" of Dec 16.
4. **A class twice in a party** needs a rule, and the party question should warn of one hero in front of three.
   **The Healer alone is slow.** **Tank and Warrior with Bear and Owl** clear 79%.
5. **Guard's share** is 2% to 7%, under the review's 10% to 15% (a heavier Earthsplitter did not move it). The
   simulated player's Omen answer reads a skill's plain cost (minor). The told Chant's own tuning.
6. Housekeeping: `play` as the model's default; one fixture for the played set; a fall of arrows for Arrow Rain
   and Skyfall; the Trork Warrior's two axe moves share one painting; a JDK 27 in the VM before Update 9.

## Waiting on Angel
The review tab's last table ("Waiting on you") is the list: a played and timed run, the names, Void for a class or
not, seats by class, bounties for the nemesis, the ten looks, and the older open items. New since: everything in
0.1.51 to 0.5.3 is unseen, so the first thing to do with him is one run alone as a Tank, one as the Mage and one
as the Ranger, with a look at a Brute and a Chieftain fight (the Omen's words, "Broken", the Guard's card), her
shots, her stand-in and a fall of hers, and the held build's new tellings ("Goaded" on a tight tag, a Burn tick's
number, a card's word on a miss, the beat "vengeance <name>").

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist; four reactions; Dazzle; Guard readies
a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read the party's seats; the
class question on. Since 0.4.0: the Omen and its break; Bloat and Burst; Earthsplitter; Bloodrage; the Ghoul's
sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the lone table. Since 0.5.0: the Ranger with her pool,
seat and lone weights, and her stand-in. Built and off (Dec 17): the Skald's second rule and kit; gold as the
party's, the trader, doors that promise, events as checks. Designed and not built: no flip and no stacked help
on an event's die, camp actions, traits, the roster past six classes, bounties.
