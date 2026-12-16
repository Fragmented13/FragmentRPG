# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-16, 13:55 Angel's time.

## Installed in Angel's game
- **0.3.0**, installed Dec 16 at 13:36 his time with every world closed (sha256 `08457e7d...4eb61`; 0.1.50, 0.1.51,
  0.2.0 and 0.2.1 are kept in `UserData/FragmentDev/old_versions/`). Tested (386 tests), both boots on his PC,
  **not seen in his game**. To go back: move `Mods/FragmentRPG-0.3.0.jar` out and an old jar in (a save written by
  0.2.x or later is read by 0.2.x and later only).
- **What it plays** is the model's set `play` (`play021` keeps what 0.2.1 played): the cards (forty, and eight
  evolutions), the elements with weak and resist, four reactions, Dazzle, a Guard that readies a sidestep, the
  Warrior's stronger Strike, a softer first boss, and enemies that read the party (`SEATS`: weights for several
  heroes, a table for a hero alone). Every part and number: the d20 tab's last section, "Elements, a chosen
  defence and enemies that read the party" (`docs/design/d20-draft.md`).
- **In a run**: `/rpg run` played alone asks the class (Tank, Warrior, Mage, Healer), a style if one is unlocked,
  and the company (Mixed, Wolves, Pack, Bears); `/rpg run coop` asks only the style. At every even level each hero
  picks one of three cards; after a mini-boss or boss a skill may evolve. With a move raised, enemy plates say Weak
  or Resists; a reaction's name is said over the striker; the Healer's Second Sight and Thread Turner ask with the
  flip's card. `stage.json`'s `firstQuestion` is 2; `/rpg stage set firstQuestion 1` (until the server stops) asks
  only the style, as 0.2.x did.
- `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before; the
  testers' tools need `fragment.rpg.admin`, which his user holds in RPGTEST.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- Last version seen in his game by Claude: 0.1.49 (Dec 13). Four builds since are booted and not seen.

## Measured, what is installed (Java simulator on main `ebf54c9`)
`tune 2000 play`: four heroes 65.8% (106 simulated minutes a full run), without a healer 62.5%. A hero alone, in
the order Mixed, Wolves, Pack, Bears: Tank 67.2, 68.9, 66.8, 70.8; Warrior 66.2, 66.5, 66.5, 66.8; Mage 66.8, 68.6,
65.3, 67.1; Healer 67.8, 65.7, 66.3, 66.8. Their runs take 96 to 187 minutes (the Healer's 129 to 187). At 1,000
runs: two heroes with Bear and Owl 63.7 to 73.2 but Tank and Healer 47.9; three with a Bear 59.6 to 79.2; four with
a class twice from 1.9 (a Mage, a Warrior, a Mage, a Healer) to 71.2. The readings are in `/tmp/tune/` only while
the workspace lasts; the d20 tab and the build log hold them.

## Built and not installed
Nothing is waiting to be installed. Two branches hold work that is not merged (below).

## Angel's word (Dec 16, 00:35 his time), and "Continue" at 06:13 and at 11:33
"Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that just go with your gut dont ask
me questions just keep building. Get more references. Either keep going untill you run out of usage or I stop you ...
Can't gointo hytale cause of that overlay you pop up with I wont be there to minimize it. So after this dont ask me
for perms cause I wont be awake". The usage limit stopped the work at about 02:00 and at about 09:55.

Three defaults were told to him and stand unless he says otherwise:
1. A build is tested here and booted in the PC's VM. It is installed only if its interface uses pieces already
   proven in his game, and the old jar is kept. Anything riskier is staged.
2. His standing calls stay unless the review shows a strong reason. A call made without him is written as
   "Claude's call, Dec 16" in the design doc and the old rules stay one key away in the model.
3. Art stays basic and our own scripts. No generated art.

## Running now (three Opus agents, each in its own worktree; none merged)
| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/m5` | `/home/claude/wt/m5` | B1, the model: the Omen (a told wind-up with pips), the simulated player's answer to it, the Brute's Bloat, the Chieftain's Bloodrage and Earthsplitter, and the small tricks (`STAND`, `NUMB_ANY`, the witch's Chant), each behind a key, measured and not tuned. Agent id `a094f635f4d8c1406` | `/home/claude/review-2026-12-16/code/B1-REPORT.md` |
| `night/j9` | `/home/claude/wt/j9` | R2: a fixture for a hero alone (`run_lines_lone.txt`: no fixture holds Java to the model under a weight of 1 yet), then the Ranger's core in Java behind `RANGER`, rules and simulator only (it merges `night/m4`). Agent id `aa90b0374fc01cfac` | `.../R2-REPORT.md` |
| `night/k1` | `/home/claude/wt/k1` | K1: pictures by the kit's own generator for the four classes, a melee Strike, every hero skill that shows the Mage's staff today, and one a card tag (a card shows its skill's picture or its tag's; an evolution its base skill's). No rules, no new `.ui` construct. Agent id `a806b73bdb1baae27` | `.../K1-REPORT.md`, pictures in `.../k1-proofs/` (read `sheet.png` before merging: the pieces must read at the bar's size) |

`night/m4` (`/home/claude/wt/m4`): the Ranger in the model behind `RANGER=0` (`R1-REPORT.md`). On the review's
numbers she clears 40.3% alone with Bear, Wolf and Owl against the Mage's 65.3% (300 runs, the agent's reading):
weak. Her ten cards and two evolutions are the main session's to write (the spec's upgrade table predates "paint,
never push"); then her numbers, her four lone weights, her look in the world.

Before any merge: read the diff, `mvn -o -q package` from fresh reports, `check_d20.py`, `export_d20.py --check`,
`odds_d20.py`. A branch that changes the played set's play makes its six fixtures again (`/tmp/slim/fx_all.sh` is
the six commands; `rules/results/d20/README.md` has them).

## Next, in order
1. **Bosses that ask for an answer**: merge B1 when it reports, port it to Java, tune in the Java simulator (Guard's
   share of turns should reach 10 to 15%), add its keys to `play`, a build.
2. **The Ranger**: her cards (`docs/prompts.md`, a new section in the cards' format), her numbers until she clears
   what the others do alone, a fifth cell in the class question, a basic look. Then the Skald.
3. **A class twice in a party** needs a rule (a second hero of a class weighs less), and the party question should
   warn of one hero in front of three. **The Healer alone is slow**: a second attack or her cards.
4. Traits, events as checks, gold and camp actions (`docs/review-2026-12-16/growth`, `.../run`).
5. Housekeeping: `play` as the model's default (a named set for the rules of Dec 13, all tables made again);
   the fixtures named "elements" and "balance" now play the same set as "cards" and can be one; pictures for the
   Warrior's, Tank's and Healer's skills and for the cards; a JDK 27 in the VM before Hytale's Update 9.

## Waiting on Angel
The review tab's last table ("Waiting on you") is the list: a played and timed run, the names, Void for a class or
not, seats by class, bounties for the nemesis, the ten looks, and the older open items (the Grimwilds tab's three
questions, four shared names, hit feel and sounds, a Java 27 in the VM, SpriteCook). New since: everything in
0.1.51 to 0.3.0 is unseen, so the first thing to do with him is one run alone as a Tank and one as the Mage.

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist in their second draft (a weakness does a
quarter more, a resist leaves the status); four reactions; Dazzle; Guard readies a sidestep; the Warrior's Strike
brings more mana; the first boss 12% softer; enemies read the party's seats, with a table for a hero alone and less
health under a weight of 1; the class question on. Designed and not built: the Omen and the bosses' tricks (being
built), the roster past four classes (the Ranger's rules exist), bounties, doors that promise, events as checks,
traits.
