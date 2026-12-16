# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-16, 11:45 Angel's time.

## Installed in Angel's game
- **0.2.1, the cards with evolutions that can be reached**, installed Dec 16 at 11:37 his time with every world
  closed (sha256 `3e3ca007...719d0`; 0.1.50, 0.1.51 and 0.2.0 are kept in `UserData/FragmentDev/old_versions/`).
  Tested (343 tests), both boots on his PC, **not seen in his game**. To go back: move `Mods/FragmentRPG-0.2.1.jar`
  out and an old jar in (0.1.51 reads the saves of 0.1.50; a save written by 0.2.x is read by 0.2.x only).
- **What it plays** is the model's set `play`: `CARDS=1`, enemies at 1.832 and the bosses at 2.098, `COOP_DMG`
  0.227. In a run: at every even level each hero is offered three cards and takes one ("PICK A CARD": keys 1 to 3
  or a click; an upgrade has ranks I to III, a knot needs two others); after a mini-boss or boss a skill may evolve
  ("Evolve" or "Not now") once its card is at rank II; a card that fires says its name over its holder ("Mage's
  Scorch"); no style is offered mid-run any more; as a run starts, a hero whose player unlocked a style is asked
  "START AS?" (the plain class or the style, which then costs its price). A style is unlocked by doing its deed
  once in any run; a first profile is filled from the saved run.
- `/rpg run [coop] [seed]`, `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`,
  `/rpg stop` as before; the testers' tools need `fragment.rpg.admin`, which his user holds in RPGTEST.
  `/rpg stage set firstQuestion 2` (until the server stops) also asks the class and the companions as a run starts:
  built and tested, never seen, and the classes other than the Mage are not balanced alone yet.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- Last version seen in his game by Claude: 0.1.49 (Dec 13).

## Built and not installed
Nothing.

## Angel's word (Dec 16, 00:35 his time), and "Continue" at 06:13 and at 11:33
"Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that just go with your gut dont ask
me questions just keep building. Get more references. Either keep going untill you run out of usage or I stop you ...
Can't gointo hytale cause of that overlay you pop up with I wont be there to minimize it. So after this dont ask me
for perms cause I wont be awake". The usage limit stopped the work at about 02:00 and again at about 09:55; he wrote "Continue" at 06:13 and at 11:33.

Three defaults were told to him and stand unless he says otherwise:
1. A build is tested here and booted in the PC's VM. It is installed only if its interface uses pieces already
   proven in his game, and the old jar is kept. Anything riskier is staged.
2. His standing calls stay unless the review shows a strong reason. A call made without him is written as
   "Claude's call, Dec 16" in the design doc and the old rules stay one key away in the model.
3. Art stays basic and our own scripts. No generated art.

## Done since his word
1. `CLAUDE.md` cut to what every session needs; thirteen project skills; `docs/history.md`, `docs/index.md`.
2. Safety nets: `ArchTest` (packages, read off the compiled classes), `rules/tools/odds_d20.py` (the d20's odds a
   second time with icepool: 14,688 rolls, 0 differ), `.github/workflows/checks.yml` (ran green on GitHub),
   `export_d20.py --check` and the three proposal keys held.
3. The review: eight lanes (`docs/review-2026-12-16/`), and the calls made from them in the design doc's new tab
   "The review (Dec 16)", placed second (`docs/design/review-2026-12-16.md`).

## Running now (one agent in its own worktree; not merged)
| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/j5` | `/home/claude/wt/j5` | The elements and the balance keys in Java: every key read with the model's neutral default, fixtures `run_log_elements.txt` and `run_lines_elements.txt` held line for line, Weak and Resists on an enemy's tip card, the element on a move's card, a reaction's name over the striker (text only, proven pieces), every key in the simulator. It holds all of `night/m1`. Agent id `aa90b0374fc01cfac`, resumed at 11:34 after the stop | `/home/claude/review-2026-12-16/code/EJ-REPORT.md` |

`night/m1` (`/home/claude/wt/m1`, head `af3c314`) is the model's side of the elements and is finished for now:
`E1-REPORT.md` with "After the follow-up". It reaches main through `night/j5`.

Everything else is merged: `main` holds the model's refactor and cards (C1), Java's twin (J2, J3, C2), the set the
game plays and the road's questions. Reports of each piece: `/home/claude/review-2026-12-16/code/` (`M1`, `J1`, `J2`,
`J3`, `C1`, `C2`). Before the next merge: read the diff, `mvn -o -q test`, `check_d20.py`, `export_d20.py --check`,
`odds_d20.py`.

**The set the game plays.** The model's defaults are still the rules of Dec 13 (so every older check, table and
fixture stands). The game plays the named set `play` (`SETS["play"]` in the model, exported as `rpg/play.json`,
`Rules.play()` in Java, the word `play` in the simulator). Its fixtures are `rules/traces/d20/run_log_cards.txt` and
`run_lines_cards.txt`. Making `play` the model's default (a named set for the rules of Dec 13, all tables made
again, the tests' seeds moved) is left for a calm session; the C2 report says what it takes.

**Measured in the Java simulator on main, the set `play` as 0.2.1 has it, 3,000 runs:** four heroes 67.8%, the
Mage with Bear, Wolf and Owl 66.0%, four heroes without a healer 68.8%, the Mage with Bear and two Wolves 61.7%.
Evolutions a run 1.77 and 0.26 (`cards_d20.py 300 coop solo SET=play`). One class alone is not balanced, which is
why `firstQuestion` ships at 1; read at 0.2.0's numbers, 1,000 runs: the Warrior with Bear, Wolf, Owl 58.8%, the
Healer with Bear and two Wolves 41.8%, the Tank with two Wolves and the Owl 36.3%; the Mage with two Bears and the
Owl 71.8%.

## Next, in order
1. **Merge the elements, then the balance pass.** When `EJ-REPORT.md` is written: read the diff, merge `night/j5`
   (it brings `night/m1`), run every check, then tune in the Java simulator with `tune 1000 play study` (26
   parties; any party can be written out): first the Mage with allies under `ELEMENTS=1 REACT=1` (the model agent
   read 49.0% against 66.6% without, 500 runs: resists cost her most), then seats, the acts, Guard, the Warrior's
   mana; every party a player would try between 55 and 75%; then the element and balance keys into `SETS["play"]`,
   the fixtures remade, `firstQuestion` to 2, a build.
   Then the elements' look on the plates (shapes for weak and resist, a word for a reaction), basic first.
2. **The rest of the pools**: the twelve cards and eight evolutions the review lists that are not built, most of
   which need a new verb (a flip spent on an ally, a covered attack that lands on the Tank).
3. **The Ranger and the Skald** (`docs/review-2026-12-16/classes/SPEC.md`). 4. **The Omen, Bloat, Bloodrage**
   (`.../enemies/SPEC.md`). 5. Traits, events as checks, gold and camp actions (`.../growth`, `.../run`).
6. Housekeeping: `play` as the model's default; pictures for the Warrior's, Tank's and Healer's skills and for the
   cards (every card shows the Strike's picture today); a JDK 27 in the VM before Hytale's Update 9.

## Waiting on Angel
The review tab's last table ("Waiting on you") is the list: a played and timed run, the names, Void for a class or
not, seats by class, bounties for the nemesis, the ten looks, and the older open items (the Grimwilds tab's three
questions, four shared names, 0.1.50's styles in the game, hit feel and sounds, a Java 27 in the VM, SpriteCook).

## Calls made without him (all in the review tab's table "The calls")
Paint, never push. Subclasses at the start of a run and no style mid-run. Pools of ten with knots; evolutions.
Seven element tags (Storm for Wind; Dazzle and Hollow new; Void for enemies only). Four reactions. Weak and resist
that never move the hit. Enemies read the party's seats. The acts turned round. Guard readies a sidestep. The
Warrior's Strike brings more mana. A roster of fifteen classes, the next four named. The Omen and tricks for the
two bosses. Bounties in place of the nemesis. Doors that promise, events as checks. Traits as marks and scars.
Growth as data. Built into the game so far (0.2.1): paint never push, the cards, evolutions, subclasses at a run's start with their
prices, growth as data. The rest is designed, and each part will sit behind a key.
