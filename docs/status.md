# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-16, 06:35 Angel's time.

## Installed in Angel's game
- **0.1.50**, installed Dec 13 with every world closed. Booted in the VM; not yet seen in his game.
- The game is Hytale 0.8.1 since Dec 12. 0.8.2 is out; the pom builds against 0.8.1.
- What it plays: `/rpg run [coop] [seed]`, a whole run on the d20 rules (doors by their tells, fights in two ranks
  as columns, rests and camps, potions, a mini-boss and a boss, the checkpoint), saved at every question on the
  road. A fifth skill is a pick. From stage 10 a style is offered after its deed, with "Not now". Also
  `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop`.
- Last version seen in his game by Claude: 0.1.49 (Dec 13).

## Built and not installed
Nothing yet. No source of the game changed on `main` since 0.1.50 except tests and tools.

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
| `night/j1` | `/home/claude/wt/j1` | Java hardening: export test (done), saves that survive growth (golden saves done; by id in progress), a profile file for what lasts, permissions, lifecycle guards, arena overlap, effect ids | `/home/claude/review-2026-12-16/code/J1-REPORT.md` |
| `night/m1` | `/home/claude/wt/m1` | The model, with nothing it plays changed: name tables to fields, state per seat, `param(u, key)` with modifiers, upgrades and prices as data | `/home/claude/review-2026-12-16/code/M1-REPORT.md` |

Before a merge: read the diff, run `mvn -o -q test`, `check_d20.py`, `export_d20.py --check`, `odds_d20.py`.

## Next, in order (the review tab's table "What is being built tonight")
3. **Subclasses and upgrades in the game**: the Dec 13 proposal with its measured numbers (`STYLES=0 TRADES=1
   UPGRADES=1`, enemies 1.86 / boss 2.13, `COOP_DMG=0.25`): a subclass picked as a run starts (from the profile),
   three cards at even levels. Model keys on, tables, fixtures, the Java port, the road's two new questions.
4. **The new pools**: ten cards a class that paint faces, knots, the first evolutions (rows of data, one `paint`
   function in the model and in Java).
5. **Elements and balance**: tags, four reactions, weak and resist; seats, the acts, Guard, the Warrior's mana; one
   retune; a party table as a standing check (the core lane's 26 parties).
6. The Ranger and the Skald. 7. The Omen, Bloat, Bloodrage.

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
