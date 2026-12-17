# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-17, 08:32 Angel's time (his last word: 07:37, below).

## Installed in Angel's game
- **0.5.0**, installed Dec 16 at 19:57 his time with every world closed (sha256 `5a60cf7c...8a71`, 8,588,601
  bytes; 0.1.50 to 0.4.0 are kept in `UserData/FragmentDev/old_versions/`). Tested (452 tests), both boots on his
  PC, **not seen in his game**. To go back: move `Mods/FragmentRPG-0.5.0.jar` out and an old jar in (a save
  written by 0.2.x or later is read by 0.2.x and later only; a run saved as a Ranger is read by 0.5.0 only).
- **What 0.5.0 adds: the Ranger.** `/rpg run` played alone asks five classes; she is the last cell. Back rank; her
  Strike and her shots fly the game's arrow from where she stands (Aimed Shot, Pinning Shot, Piercing Shot through
  two), Arrow Rain and Skyfall land as an area, Quarry marks an enemy (the party crits 2 faces lower on it for 3
  turns); Kill Draw, Follow Shot and her power Steady; ten cards and two evolutions. She stands as the Skeleton
  Archer's role (`stage.json` `standInBy`), the other classes as the stand-in.
- **What 0.4.0 added: enemies that ask for an answer.** An Omen is a blow shown a whole round ahead with pips: hits
  on its maker take pips, and with the pips gone or a Stagger landed it breaks; a member who guards is only grazed.
  The Brute's Bloat and Burst, the Chieftain's Earthsplitter and Bloodrage, the Ghoul's sure Numb.
- **Told worse in his game than was said** (found Dec 17 by R4; he was told at 08:07): the game's listener dropped
  eleven events, so in 0.4.0 and 0.5.0 a broken Omen's word and lost turn, "Bloated", the Ranger's whole Quarry,
  her Follow Shot's action and the words Steady and Kill Draw are silent. Tags that come with a sync show; the rules
  are right; nothing hangs. **0.5.1 mends it and is held** (next section).
- **What it plays** is the model's set `play` (`play031` keeps what 0.3.x played, `play021` what 0.2.1 did; with
  `RANGER=0` it plays 0.4.0's game roll for roll): the cards, the elements with weak and resist, four reactions,
  Dazzle, a Guard that readies a sidestep, the Warrior's stronger Strike, a softer first boss, enemies that read
  the party (`SEATS`), the Omen's keys with `BOSS.dmg` 1.95, and the Ranger with her seat and her four lone
  weights. Every part and number: the d20 tab's last three sections (`docs/design/d20-draft.md`).
- **In a run**: alone, the class (Tank, Warrior, Mage, Healer, Ranger), a style if one is unlocked, the company
  (Mixed, Wolves, Pack, Bears); `/rpg run coop` asks only the style and plays the four first classes. At every even
  level each hero picks one of three cards; after a mini-boss or boss a skill may evolve. `stage.json`'s
  `firstQuestion` is 2; `/rpg stage set firstQuestion 1` (until the server stops) asks only the style.
- `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before; the
  testers' tools need `fragment.rpg.admin`, which his user holds in RPGTEST.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- Last version seen in his game by Claude: 0.1.49 (Dec 13). Seven builds since are booted and not seen.

## Measured, what is installed (Java simulator, main's rules with 0.5.0's `play.json`)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes (65.2 and 66.8 at the Healer seats either side of
0.90, so near 67), without a healer 64.2%. A hero alone, in the order Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9,
65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5, 65.3, 66.3; Healer 67.3, 67.2, 67.8, 65.2; Ranger
67.0, 66.0, 66.5, 66.3. Their runs take 95 to 183 minutes (the Healer's 122 to 183, the Tank's 132 to 141). At
1,000 runs: two heroes with Bear and Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer 53.1; three
with a Bear 63.4 to 69.2, but Tank, Mage and Healer 78.9; the Ranger in the Mage's seat 68.1, in the Healer's
58.4, in the Warrior's 39.6. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a Stagger, and 1.2
land; Guard is 2% to 7% of party actions. The readings are in `/tmp/tune/` only while the workspace lasts; the
d20 tab and the build log hold them.

## Built and not installed
- **0.5.1, tested and held** (main `6cd7f8a`; 474 tests; jar `/mnt/user-data/outputs/FragmentRPG-0.5.1-a.jar`, sha256
  `50849037...4122ba7`): the listener forwards the eleven events (`TeeTest` holds every event the stage player
  handles), the Warrior's free Strike from Reaping Arc plays on the stage, the Skald's twelve pictures are in the
  kit. **When the PC is back: stage, both boots, install the newest held build**, and say so in the chat.
- **The Skald**, on main behind `SKALD=0` (model and Java; main `6972b7a`: 490 tests, `check_d20.py` 3,994, odds
  48,960 rolls 0 differ). As the spec had her (a d4 on a near miss) she read 30.4% in the Mage's seat; with her
  second rule (S3: a Verse rolls a missed or grazed party roll again, her hits feed the pool) 35.9% at 1,000 runs,
  against 69.4% for four heroes. 27 of 34 readings a Verse turns are a graze made a hit, and her own blows are
  small, so S4 changes her kit and how a Verse is spent, then measures her weights. Her twelve pictures are in the
  kit. Her cards (C7, C8) and her moves on the stage wait on S4.
- **The witch's told Chant** (`AURA=2`) and the Zombie's harder stand (`STAND=16`): built, off.

## Angel's word (Dec 16, 00:35 his time), and "Continue" at 06:13, 11:33 and 17:17
"Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that just go with your gut dont ask
me questions just keep building. Get more references. Either keep going untill you run out of usage or I stop you ...
Can't gointo hytale cause of that overlay you pop up with I wont be there to minimize it. So after this dont ask me
for perms cause I wont be awake". At 14:11: "Can you get to a good stopping point, usage limit is avout to be
reached. I will let you know when to continue"; at 17:17 he wrote "Continue".

**Dec 17, 07:37**: "Alright no pc for now, would that be a problem? If so let me know if not continue". Read as:
keep building; he was told it is no problem and what waits for the PC. **Until the PC is back nothing can be
booted, staged or installed, and no Hytale file can be read**: a finished build is tested and held (its jar in
`/mnt/user-data/outputs/`), and everything held is booted and installed in one go when the PC returns.

Three defaults were told to him and stand: (1) a build is tested here and booted in the PC's VM, installed only
if its interface uses pieces already proven in his game, the old jar kept, anything riskier staged; (2) his standing
calls stay unless the review shows a strong reason, and a call made without him is written as "Claude's call" in
the design doc with the old rules one key away in the model; (3) art stays basic and our own scripts.

## Agents (three at work since 08:00 to 08:15 on Dec 17, his time; none merged)
New agents with whole prompts each time: resuming one with a long transcript costs several times more.

| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/m6` | `/home/claude/wt/m6` | S4 (`docs/prompts.md`, last section): Jeer at level 1 and 1.4, Dirge 1.0, War Chant the skill let go, a Verse answers a miss first (`REFRAIN_GRAZE`), then her seat and lone weights measured and fitted, not set. Agent `abf10e0a6ec9241a7` | a section "S4" in `.../code/S1-REPORT.md` |
| `night/j10` | `/home/claude/wt/j10` | R5: a test of the plates against the rules at every order ask over whole runs, then the mends (a card's status, a spread Burn, a mark, a goad, a Burn tick's number, Afterglow's card) and a net. Agent `ad9d270a89729013e` | `.../code/R5-REPORT.md` |
| `night/e1` | `/home/claude/wt/e1` | E1: gold, the trader's prices and doors that promise (the run lane's items 1 and 3) in the model only, behind `GOLD` and `DOORS=2`, held from the export, with readings and no retune. Agent `a29744c4d0f36021f` | `.../code/E1RUN-REPORT.md` |

None is merged until its diff is read and every check run here. Reports of the earlier work:
`/home/claude/review-2026-12-16/code/` (`B2-REPORT.md` B1 to B4, `C5-REPORT.md` C5 to C6, `R3-REPORT.md`,
`S1-REPORT.md`).

Before any merge: read the diff, `mvn -o -q package` from fresh reports, `check_d20.py`, `export_d20.py --check`,
`odds_d20.py`. A change to the played set makes its eleven fixtures again (`/tmp/slim/fx_040.sh` is the eleven
commands; `rules/results/d20/README.md` has them), and tests that lean on `Rules.play()` may hold its old content.

## Next, in order
1. **The Skald**: S3 (her second rule, model and Java), then her numbers until she is worth the Mage's seat, her
   cards (C7, C8; the draft in `docs/prompts.md` changes with her rule), her moves on the stage (Verse pips on her
   plate), her weights, a sixth cell. Her pictures are in.
2. **The plates tell the truth** (R5), then **the run's economy**: E1 (gold, trader, doors; model), then events as
   checks, camp actions, the Java twin and the road's questions, and one retune after all of them.
3. **A class twice in a party** needs a rule, and the party question should warn of one hero in front of three
   (the Ranger in the Warrior's seat: 39.6%). **The Healer alone is slow** (122 to 183 minutes). **Tank and
   Warrior with Bear and Owl** clear 79%: the seat weights were not fitted again for 0.4.0.
4. **Guard's share** is 2% to 7%, under the review's 10% to 15%. A heavier Earthsplitter (2.2) did not move it
   (probe, 1,000 runs): the simulated player guards when a member would fall, whatever the blow weighs.
5. The simulated player's Omen answer reads a skill's plain cost, so the Ranger's free shot is never the answer
   (model and Java alike; minor). The told Chant's own tuning.
6. Traits, events as checks, gold and camp actions (`docs/review-2026-12-16/growth`, `.../run`).
7. Housekeeping: `play` as the model's default; one fixture for the played set; pictures for the Owl's moves,
   Hex, Burst and Earthsplitter; a fall of arrows for Arrow Rain and Skyfall; a JDK 27 in the VM before Update 9.

## Waiting on Angel
The review tab's last table ("Waiting on you") is the list: a played and timed run, the names, Void for a class or
not, seats by class, bounties for the nemesis, the ten looks, and the older open items (the Grimwilds tab's three
questions, four shared names, hit feel and sounds, a Java 27 in the VM, SpriteCook). New since: everything in
0.1.51 to 0.5.0 is unseen, so the first thing to do with him is one run alone as a Tank, one as the Mage and one
as the Ranger, with a look at a Brute and a Chieftain fight (the Omen's words on the plate, "Broken", the Guard's
card) and at her shots, her stand-in and a fall of hers.

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist in their second draft; four reactions;
Dazzle; Guard readies a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read
the party's seats, with a table for a hero alone and less health under a weight of 1; the class question on.
Since 0.4.0: the Omen, with a whole round's notice, the break by pips or a Stagger and a graze on a Guard; Bloat
and Burst; Earthsplitter; Bloodrage; the Ghoul's sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the
lone table of Dec 16 evening. Since 0.5.0: the Ranger as the review has her with her pool as built, her seat and
her lone weights, the Skeleton Archer's role as her stand-in. Designed and not built: the Skald's second rule,
the roster past six classes, bounties, doors that promise, events as checks, traits.
