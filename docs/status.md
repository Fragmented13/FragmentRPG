# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-17, 09:25 Angel's time (his last word: 07:37, below).

## Installed in Angel's game
- **0.5.0**, installed Dec 16 at 19:57 his time with every world closed (sha256 `5a60cf7c...8a71`, 8,588,601
  bytes; 0.1.50 to 0.4.0 are kept in `UserData/FragmentDev/old_versions/`). Tested (452 tests), both boots on his
  PC, **not seen in his game**. To go back: move `Mods/FragmentRPG-0.5.0.jar` out and an old jar in (a save
  written by 0.2.x or later is read by 0.2.x and later only; a run saved as a Ranger is read by 0.5.0 only).
- **What 0.5.0 adds: the Ranger.** `/rpg run` played alone asks five classes; she is the last cell. Back rank; her
  Strike and shots fly the game's arrow, Arrow Rain and Skyfall land as an area, Quarry marks an enemy (the party
  crits 2 faces lower on it for 3 turns); Kill Draw, Follow Shot, her power Steady; ten cards, two evolutions.
  She stands as the Skeleton Archer's role (`stage.json` `standInBy`).
- **What 0.4.0 added: enemies that ask for an answer.** An Omen is a blow shown a whole round ahead with pips: hits
  on its maker take pips, and with the pips gone or a Stagger landed it breaks; a member who guards is only grazed.
  The Brute's Bloat and Burst, the Chieftain's Earthsplitter and Bloodrage, the Ghoul's sure Numb.
- **Told worse in his game than was said** (found Dec 17; he was told at 08:07): the game's listener dropped eleven
  events, so in 0.4.0 and 0.5.0 a broken Omen's word and lost turn, "Bloated", the Ranger's whole Quarry, her
  Follow Shot's action and the words Steady and Kill Draw are silent. The rules are right and nothing hangs. The
  held build mends it (next section).
- **What it plays** is the model's set `play` (`play031` keeps what 0.3.x played, `play021` what 0.2.1 did; with
  `RANGER=0` it plays 0.4.0's game roll for roll). Every part and number: the d20 tab's last three sections
  (`docs/design/d20-draft.md`).
- **In a run**: alone, the class (Tank, Warrior, Mage, Healer, Ranger), a style if one is unlocked, the company
  (Mixed, Wolves, Pack, Bears); `/rpg run coop` asks only the style and plays the four first classes. At every even
  level each hero picks one of three cards; after a mini-boss or boss a skill may evolve.
- `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before; the
  testers' tools need `fragment.rpg.admin`, which his user holds in RPGTEST.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- Last version seen in his game by Claude: 0.1.49 (Dec 13). Seven builds since are booted and not seen.

## Measured, what is installed (Java simulator, 0.5.0's `play.json`; Dec 16 evening)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes, without a healer 64.2%. A hero alone, in the order
Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9, 65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5, 65.3,
66.3; Healer 67.3, 67.2, 67.8, 65.2; Ranger 67.0, 66.0, 66.5, 66.3. Runs take 95 to 183 minutes (the Healer's 122
to 183). At 1,000 runs: two heroes with Bear and Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer
53.1; three with a Bear 63.4 to 69.2, but Tank, Mage and Healer 78.9; the Ranger in the Mage's seat 68.1, in the
Healer's 58.4, in the Warrior's 39.6. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a Stagger,
and 1.2 land; Guard is 2% to 7% of party actions. On screen (`pace 200 play`, read Dec 17 on 0.5.2): 27.5 minutes
of fights for four heroes, 27.1 alone.

## Built and not installed
- **0.5.2, tested and held** (main `9cce41e`; 493 tests, 0 failures; `check_d20.py` 4,045; export current; jar
  `/mnt/user-data/outputs/FragmentRPG-0.5.2-a.jar`, sha256 `84533db9...2833025`, 9,173,399 bytes). Over 0.5.0:
  the listener forwards every event (`TeeTest`); a card's free Strike plays on the stage; **the plates say what
  the rules say at every ask** (`PlateTruthTest`, whole runs: 3,417 disagreements in 35,417 asks before, 0 now; a
  card's status, a spread Burn, a mark, a goad with the new word "goaded", a Burn tick's number, a fall that
  clears its words); the Skald's twelve pictures are in the kit. Nothing new for the client to parse.
  **When the PC is back: stage, both boots, install the newest held build**, and say so in the chat.
- **The Skald**, on main behind `SKALD=0` (model and Java). With her second rule (a Verse rolls a missed or
  grazed party roll again) she reads 35.9% in the Mage's seat against 69.4% for four heroes (1,000 runs). S4
  (at work) changes her kit and how a Verse is spent and measures her weights. Her cards (C7, C8; the draft in
  `docs/prompts.md` changes with her rule) and her moves on the stage wait on it.
- **The run's economy**, on main in the model only, every key off and held from the export (E1): gold per hero
  (`GOLD`), a trader, doors that promise (`DOORS=2`), `rules/tools/econ_d20.py`. Readings at 300 runs: four
  heroes 70.0 → 72.7, a hero with allies about 15 points down (66.7 → 51.3, 64.7 → 50.7), and four heroes end
  with 1,471 gold unspent: pay was per hero, the wares are the party's. E2 (at work) makes pay the party's
  (`PAY_SPLIT`) and adds events as checks. No Java, no screen, no retune yet.
- **The witch's told Chant** (`AURA=2`) and the Zombie's harder stand (`STAND=16`): built, off.

## Angel's word
**Dec 16, 00:35 his time**: "Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that
just go with your gut dont ask me questions just keep building. Get more references. Either keep going untill you
run out of usage or I stop you ... Can't gointo hytale cause of that overlay you pop up with I wont be there to
minimize it. So after this dont ask me for perms cause I wont be awake". "Continue" at 06:13, 11:33 and 17:17.

**Dec 17, 07:37**: "Alright no pc for now, would that be a problem? If so let me know if not continue". Read as:
keep building; he was told it is no problem and what waits for the PC. **Until the PC is back nothing can be
booted, staged or installed, and no Hytale file can be read**: a finished build is tested and held, and the
newest held build is booted and installed when the PC returns.

Three defaults were told to him and stand: (1) a build is tested here and booted in the PC's VM, installed only
if its interface uses pieces already proven in his game, the old jar kept, anything riskier staged; (2) his standing
calls stay unless the review shows a strong reason, and a call made without him is written as "Claude's call" in
the design doc with the old rules one key away in the model; (3) art stays basic and our own scripts.

## Agents (three at work on Dec 17; none of these merged)
New agents with whole prompts each time: resuming one with a long transcript costs several times more.

| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/m6` | `/home/claude/wt/m6` | S4 (`docs/prompts.md`): Jeer at level 1 and 1.4, Dirge 1.0, War Chant the skill let go, a Verse answers a miss first (`REFRAIN_GRAZE`), then her seat and lone weights measured and fitted, not set. Agent `abf10e0a6ec9241a7` | a section "S4" in `.../code/S1-REPORT.md` |
| `night/e1` | `/home/claude/wt/e1` | E2 (`docs/prompts.md`, last section): `PAY_SPLIT`, then fifteen events as checks, model only, held from the export, no retune. Agent `adb8cd43393d85e5b` | `.../code/E2RUN-REPORT.md` |
| `night/k3` | `/home/claude/wt/k3` | K4: pictures for every creature's and ally's move that shows the Mage's staff by fallback (Burst and Earthsplitter first), wired in `look.json`, the fallback test widened. Agent `a8059a52833e5e122` | `.../code/K4-REPORT.md` |

Reports of the earlier work are in `/home/claude/review-2026-12-16/code/`. Before any merge: read the diff,
`mvn -o -q package` from fresh reports, `check_d20.py`, `export_d20.py --check`, `odds_d20.py` (15 minutes or
more under load; skip it only when no file under `rules/` changed). A change to the played set makes its eleven
fixtures again (`rules/results/d20/README.md` has the commands), and tests that lean on `Rules.play()` may hold
its old content.

## Next, in order
1. **The Skald**: S4's hand-back, then her numbers decided, her cards (C7, C8), her moves on the stage (a class
   cell, Verse pips on her plate, cues for her events; `TeeTest` will ask for the forwards), her weights, `SKALD`
   on in `play` with its fixtures, the d20 tab's section first.
2. **The run's economy**: E2's hand-back, then camp actions, the Java twin and the road's questions, one retune
   after all of them, and the d20 tab's section before anything is turned on.
3. **The design doc** should say what 0.4.0 and 0.5.0 leave untold in the game and what the held build mends.
4. **A class twice in a party** needs a rule, and the party question should warn of one hero in front of three.
   **The Healer alone is slow.** **Tank and Warrior with Bear and Owl** clear 79%.
5. **Guard's share** is 2% to 7%, under the review's 10% to 15% (a heavier Earthsplitter did not move it).
6. The simulated player's Omen answer reads a skill's plain cost (minor). The told Chant's own tuning. Traits.
7. Housekeeping: `play` as the model's default; one fixture for the played set; a fall of arrows for Arrow Rain
   and Skyfall; a JDK 27 in the VM before Update 9.

## Waiting on Angel
The review tab's last table ("Waiting on you") is the list: a played and timed run, the names, Void for a class or
not, seats by class, bounties for the nemesis, the ten looks, and the older open items. New since: everything in
0.1.51 to 0.5.2 is unseen, so the first thing to do with him is one run alone as a Tank, one as the Mage and one
as the Ranger, with a look at a Brute and a Chieftain fight (the Omen's words, "Broken", the Guard's card), her
shots, her stand-in and a fall of hers, and the held build's new tellings ("Goaded" on a tight tag, a Burn tick's
number, a card's word on a miss, the beat "vengeance <name>").

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist; four reactions; Dazzle; Guard readies
a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read the party's seats; the
class question on. Since 0.4.0: the Omen and its break; Bloat and Burst; Earthsplitter; Bloodrage; the Ghoul's
sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the lone table. Since 0.5.0: the Ranger with her pool,
seat and lone weights, and her stand-in. Built and off (Dec 17): the Skald's second rule; gold, the trader and
doors that promise; a fight's pay as the party's (`PAY_SPLIT`, being built). Designed and not built: the roster
past six classes, bounties, events as checks, camp actions, traits.
