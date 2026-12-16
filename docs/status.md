# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-16, 07:55 Angel's time.

## Installed in Angel's game
- **0.1.51**, installed Dec 16 at 06:45 his time with every world closed (sha256 `4a4695f3...93ce2`; 0.1.50 kept in
  `UserData/FragmentDev/old_versions/`). Tested (261 tests), both boots on his PC, **not seen in his game**.
- What 0.1.51 changes: nothing a player sees. A run is saved in a new shape (v3, everything by id; saves of 0.1.49
  and 0.1.50 are read and carried over, and 0.1.50 cannot read a v3 save). A file per player for what lasts between
  runs (`profiles/<uuid>.json`: styles unlocked by their deed, deeds counted). `/rpg win`, `skip`, `check`, `stage`
  and `look` need the permission `fragment.rpg.admin`, which his own user holds in RPGTEST (group `hytale:Admin`,
  read in the world's `permissions.json`). `/rpg speed` and `calm` are each player's own. A key pressed after a
  fight stopped does nothing; a second fight within about 40 blocks of a running one is refused.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- What it plays: as 0.1.50. `/rpg run [coop] [seed]`, a whole run on the d20 rules, saved at every question on the
  road; a fifth skill is a pick; from stage 10 a style is offered after its deed. Also `/rpg fight [coop]`,
  `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop`.
- Last version seen in his game by Claude: 0.1.49 (Dec 13). 0.1.50's styles on the road are still unseen.

## Built and not installed
Nothing.

## Angel's word (Dec 16, 00:35 his time), and "Continue" at 06:13
"Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that just go with your gut dont ask
me questions just keep building. Get more references. Either keep going untill you run out of usage or I stop you ...
Can't gointo hytale cause of that overlay you pop up with I wont be there to minimize it. So after this dont ask me
for perms cause I wont be awake". The usage limit stopped the work at about 02:00; he wrote "Continue" at 06:13.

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

## Running now (two agents, each in its own worktree; neither is merged)
| Branch | Worktree | Work | Report when done |
|---|---|---|---|
| `night/m1` | `/home/claude/wt/m1` | **C1**: cards that paint, in the model (`docs/prompts.md`, "Growth as data"; `rules/content/cards.json`): the loader, `paint` and its verbs, the offer and the pick, evolutions, the key `CARDS` (0 by default), the exporter's copy, checks, `tools/cards_d20.py`, first measurements | `/home/claude/review-2026-12-16/code/C1-REPORT.md` |
| `night/j3` | `/home/claude/wt/j3` | **J3**: Java follows the model's `c5aecfc`; subclass prices (`TRADES`) with a run log held to the model's; the run's first question (class, subclass from the profile, allies), behind a switch that is off | `/home/claude/review-2026-12-16/code/J3-REPORT.md` |

Merged into `main` since 0.1.51 and not in a build yet: Java's state per seat and `Param` (`night/j2`, 280 tests
green on main; the save shape is 4 with a migration from 3), and the model's refactor (`night/m1` at `a253a00`:
fields, state per seat, `param`/`ustat`/`sparam` over `u.mods`, upgrades and prices as data; `check_d20.py` 3,737
pass; every fixture byte for byte). Reports: `M1-REPORT.md`, `J2-REPORT.md` in `/home/claude/review-2026-12-16/code/`.
Before any merge: read the diff, run `mvn -o -q test`, `check_d20.py`, `export_d20.py --check`, `odds_d20.py`.

## Next, in order (the review tab's table "What is being built tonight")
3. **Cards that paint** (`docs/prompts.md`, "Growth as data"; the pool is `rules/content/cards.json`: 28 cards and
   four evolutions). Changed plan, Claude's call: the Dec 13 pool of 24 number upgrades is not shipped on its own,
   since the review found it weak; subclasses at a run's start (`TRADES=1`, `STYLES=0`) come with the cards.
   Order: C1 the model (running); then the main session's part: merge, the retune of `CARDS=1` to 67 for `coop`
   and `solo` (plain classes), `CARDS=1` as the default with a named set for the rules of Dec 13, tables, fixtures,
   the d20 tab's numbers; then C2, the Java port of the cards (the J3 agent goes on with it) and the road's two
   questions (three cards at an even level, an evolution at a camp); then 0.2.0: tests, both boots, and installed
   only if its questions use the pieces the learn and style questions use.
4. **Elements and balance** (`docs/prompts.md`, the two sections after the cards): tags, four reactions, weak and
   resist, Dazzle; seats, the acts, Guard, the Warrior's mana; ported to Java before tuning, since the fit needs
   `tune 1000 study` (26 parties; any party can be written out, as `Tank+Healer/Wolf+Wolf`).
5. The Ranger and the Skald. 6. The Omen, Bloat, Bloodrage.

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
Growth as data. None is built into the game yet; each will sit behind a key.
