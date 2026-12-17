# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-16, 19:35 Angel's time (he wrote "Continue" at 17:17).

## Installed in Angel's game
- **0.4.0**, installed Dec 16 at 19:17 his time with every world closed (sha256 `38a4c3f8...10fb`, 8,586,156
  bytes; 0.1.50 to 0.3.1 are kept in `UserData/FragmentDev/old_versions/`). Tested (444 tests), both boots on his
  PC, **not seen in his game**. To go back: move `Mods/FragmentRPG-0.4.0.jar` out and an old jar in (a save
  written by 0.2.x or later is read by 0.2.x and later only).
- **What 0.4.0 adds: enemies that ask for an answer.** An Omen is a blow shown a whole round ahead with pips: each
  hit on its maker takes a pip (a crit two), and with the pips gone or a Stagger landed it breaks, costing the
  maker its turn. A member who guards is only grazed by it. The Aberrant Brute's Bloat (three blade hits) makes
  Burst his next shown move; the Trork Chieftain has Earthsplitter on the front rank and Bloodrage under half his
  health; the Ghoul's Rend numbs on any hit. The player is told by plate words ("Winds up 3", "Broken", "Bloat
  2/3", "Bloated", "Bloodrage"), a word over the creature and a line on the enemy's and the Guard's card.
- **What it plays** is the model's set `play` (`play031` keeps what 0.3.x played, `play021` what 0.2.1 did): the
  cards (forty, eight evolutions), the elements with weak and resist, four reactions, Dazzle, a Guard that readies
  a sidestep, the Warrior's stronger Strike, a softer first boss, enemies that read the party (`SEATS`), and since
  0.4.0 `OMEN 1, BLOAT 3, EARTHSPLIT 1, CHIEF_WILD 2, NUMB_ANY 1` with `BOSS.dmg` 1.95, the Healer's seat 0.90 and
  a lone table measured again. Every part and number: the d20 tab's last two sections
  (`docs/design/d20-draft.md`).
- **In a run**: `/rpg run` played alone asks the class (Tank, Warrior, Mage, Healer), a style if one is unlocked,
  and the company (Mixed, Wolves, Pack, Bears); `/rpg run coop` asks only the style. At every even level each hero
  picks one of three cards; after a mini-boss or boss a skill may evolve. `stage.json`'s `firstQuestion` is 2;
  `/rpg stage set firstQuestion 1` (until the server stops) asks only the style.
- `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before; the
  testers' tools need `fragment.rpg.admin`, which his user holds in RPGTEST.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- Last version seen in his game by Claude: 0.1.49 (Dec 13). Six builds since are booted and not seen.

## Measured, what is installed (Java simulator, main's rules with 0.4.0's `play.json`)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes (65.2 and 66.8 at the Healer seats either side of
0.90, so near 67), without a healer 64.2%. A hero alone, in the order Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9,
65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5, 65.3, 66.3; Healer 67.3, 67.2, 67.8, 65.2. Their runs
take 95 to 183 minutes (the Healer's 122 to 183, the Tank's 132 to 141). At 1,000 runs: two heroes with Bear and
Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer 53.1 (203 minutes); three with a Bear 63.4 to
69.2, but Tank, Mage and Healer 78.9. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a Stagger,
and 1.2 land; Guard is 2% to 7% of party actions. The readings are in `/tmp/tune/` only while the workspace
lasts; the d20 tab and the build log hold them.

## Built and not installed
- **The Ranger**, on main behind `RANGER=0`, in the model and in Java: her six skills, Kill Draw, Follow Shot,
  Steady, her ten cards and two evolutions (C5, C5b, C6), her nine pictures. She is not offered: `Road.CLASSES`
  keeps four and `RulesData.heroes()` skips her. With her cards she read 55.3% alone with Bear, Wolf and Owl in
  the model at 300 runs (67.7% with Aimed Shot at 2.0), before 0.4.0's set.
- **The witch's told Chant** (`AURA=2`) and the Zombie's harder stand (`STAND=16`): built, off. Parties clear 6 to
  12 points more with the Chant, so it needs a tuning of its own.

## Angel's word (Dec 16, 00:35 his time), and "Continue" at 06:13, 11:33 and 17:17
"Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that just go with your gut dont ask
me questions just keep building. Get more references. Either keep going untill you run out of usage or I stop you ...
Can't gointo hytale cause of that overlay you pop up with I wont be there to minimize it. So after this dont ask me
for perms cause I wont be awake". At 14:11: "Can you get to a good stopping point, usage limit is avout to be
reached. I will let you know when to continue"; at 17:17 he wrote "Continue".

Three defaults were told to him and stand unless he says otherwise:
1. A build is tested here and booted in the PC's VM. It is installed only if its interface uses pieces already
   proven in his game, and the old jar is kept. Anything riskier is staged.
2. His standing calls stay unless the review shows a strong reason. A call made without him is written as
   "Claude's call, Dec 16" in the design doc and the old rules stay one key away in the model.
3. Art stays basic and our own scripts. No generated art.

## Agents (two running since 19:27 his time; neither merged)
| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/j10` | `/home/claude/wt/j10` | R3: the Ranger on the stage, the road and the bar with `RANGER` on (her class cell, each move a shot, Quarry's word, Kill Draw and Follow Shot told, her skills' cards), tests that play whole runs with her; no rule, no fixture, nothing new for the client. Agent `a256901df89bd4ccc` | `.../code/R3-REPORT.md` |
| `night/m6` | `/home/claude/wt/m6` | S1 then S2: the Skald's core (the classes lane's spec, section 3: Verses, Refrain, War Chant, Tempo, Anthem, Encore) in the model behind `SKALD=0`, then in Java; no cards, nothing on the stage. Agent `a780823181a0a2093` | `.../code/S1-REPORT.md` |

Mine while they run: when R3 is merged, `RANGER` 1 in `play` with her lone weights (measured at 2,000 runs: Mixed
0.95 read 68.5%, Wolves 0.84 67.4%, Pack 1.0 64.2%, Bears 0.92 66.3%; to set 0.96, 0.845, 0.99, 0.92) and a seat of
1.0 (in the Mage's place among four she read 68.1% at 1,000 runs), the fixtures, the d20 tab's Ranger section's last
block, 0.5.0. Aimed Shot stays 1.7: her weights level her alone, and in a party she already clears what the Mage does.

A finished agent can be given more work by a message to its id while its saved transcript
lasts (B: `a256901df89bd4ccc`, worktree `/home/claude/wt/j10`; the Ranger's: `a780823181a0a2093`,
`/home/claude/wt/m6`); after a long pause a new task is a new agent with a whole prompt. Reports:
`/home/claude/review-2026-12-16/code/` (`B2-REPORT.md` holds B1 to B4, `C5-REPORT.md` C5 to C6).

Before any merge: read the diff, `mvn -o -q package` from fresh reports, `check_d20.py`, `export_d20.py --check`,
`odds_d20.py`. A change to the played set makes its eleven fixtures again (`/tmp/slim/fx_040.sh` is the eleven
commands; `rules/results/d20/README.md` has them), and tests that lean on `Rules.play()` may hold its old content.

## Next, in order
1. **The Ranger playable**: her numbers in the Java simulator (Aimed Shot 2.0 at 1,000 runs; Piercing Shot 1.8
   showed nothing at 300), her four lone weights and a seat weight, `RANGER` on in `play`, a fifth cell in the
   class question (if that needs markup the client has not parsed, the build is staged, not installed), her look
   in the world (the stand-in until she has one). Then the Skald.
2. **A class twice in a party** needs a rule (a second hero of a class weighs less), and the party question should
   warn of one hero in front of three. **The Healer alone is slow** (122 to 183 minutes): a second attack or her
   cards. **Tank and Warrior with Bear and Owl** clear 79%: the seat weights were not fitted again for 0.4.0.
3. **Guard's share** is 2% to 7%, under the review's 10% to 15%. An Omen's blow is about as heavy as the boss's
   ordinary turn, so a Guard pays only when a member would fall. Heavier, rarer Omens would change that; not tried.
4. The simulated player's Omen answer reads a skill's plain cost, so the Ranger's free shot is never the answer
   (model and Java alike; minor). The told Chant's own tuning.
5. Traits, events as checks, gold and camp actions (`docs/review-2026-12-16/growth`, `.../run`).
6. Housekeeping: `play` as the model's default (a named set for the rules of Dec 13, all tables made again); the
   fixtures named "elements", "balance" and "bosses" (lines) now play the same set as "cards" and can be one;
   pictures for the Owl's moves, Hex, Burst and Earthsplitter; a JDK 27 in the VM before Hytale's Update 9.

## Waiting on Angel
The review tab's last table ("Waiting on you") is the list: a played and timed run, the names, Void for a class or
not, seats by class, bounties for the nemesis, the ten looks, and the older open items (the Grimwilds tab's three
questions, four shared names, hit feel and sounds, a Java 27 in the VM, SpriteCook). New since: everything in
0.1.51 to 0.4.0 is unseen, so the first thing to do with him is one run alone as a Tank and one as the Mage, with
a look at a Brute and a Chieftain fight (the Omen's words on the plate, "Broken", the Guard's card).

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist in their second draft; four reactions;
Dazzle; Guard readies a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read
the party's seats, with a table for a hero alone and less health under a weight of 1; the class question on.
Since 0.4.0: the Omen, with a whole round's notice, the break by pips or a Stagger and a graze on a Guard; Bloat
and Burst; Earthsplitter; Bloodrage; the Ghoul's sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the
lone table of Dec 16 evening. Designed and not built: the roster past four classes (the Ranger is built and not
offered), bounties, doors that promise, events as checks, traits.
