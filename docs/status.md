# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-17, 20:30 Angel's time (his last word: 20:08, below).

## Installed in Angel's game
- **0.5.4**, installed Dec 17 at 20:15 his time with every world closed (sha256 `c1b813b8...67fa9c3bd`, 9,517,313
  bytes; staged as `FragmentDev/FragmentRPG-0.5.4-a.jar`; 0.1.0 to 0.5.0 are kept in
  `UserData/FragmentDev/old_versions/`). Main at `e99c512` built against Server 0.8.1: 511 tests, 0 failures;
  validation boot exit 0 with no FAIL; full boot on a copy of RPGTEST exit 0. **Not seen in his game yet: he is
  about to test it.** To go back: move `Mods/FragmentRPG-0.5.4.jar` out and an old jar in.
- **Over 0.5.0 it adds**: the game's listener forwards every event (a broken Omen's word and lost turn,
  "Bloated", the Ranger's Quarry, Follow Shot, Steady and Kill Draw are told now); a card's free Strike plays;
  the plates say what the rules say at every ask (`PlateTruthTest`); every creature's and ally's move has its
  own picture. The Skald's rules and stage are inside, behind `SKALD=0`: nothing of her shows.
- **0.5.0 added the Ranger; 0.4.0 enemies that ask for an answer** (the Omen, Bloat and Burst, Earthsplitter,
  Bloodrage, the Ghoul's sure Numb). What it plays is the model's set `play`: the d20 tab's last three sections.
- **In a run**: alone, the class, a style if one is unlocked, the company (Mixed, Wolves, Pack, Bears); `/rpg run
  coop` plays the four first classes. Every even level a card of three; after a mini-boss or boss an evolution.
  `/rpg fight [coop]`, `/rpg stage`, `/rpg check <n>`, `/rpg skip <stage>`, `/rpg win`, `/rpg stop` as before.
- **The game** on his disk is Hytale 0.8.1 (launcher build 41). **An update to build 42 (taken to be 0.8.3) is
  waiting**: his launcher began it at 20:07 and went offline at 20:17 with it unapplied (tech notes, last
  section). Last version seen in his game by Claude: 0.1.49 (Dec 13).

## Measured, what is installed (Java simulator, 0.5.0's `play.json`; Dec 16 evening)
`tune 2000 play`: four heroes 69.4% in 104 simulated minutes, without a healer 64.2%. A hero alone, in the order
Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9, 65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5, 65.3,
66.3; Healer 67.3, 67.2, 67.8, 65.2; Ranger 67.0, 66.0, 66.5, 66.3. Runs take 95 to 183 minutes (the Healer's 122
to 183). At 1,000 runs: two heroes with Bear and Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer
53.1; three with a Bear 63.4 to 69.2, but Tank, Mage and Healer 78.9; the Ranger in the Mage's seat 68.1, in the
Healer's 58.4, in the Warrior's 39.6. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a Stagger,
and 1.2 land; Guard is 2% to 7% of party actions. On screen (`pace 200 play`, Dec 17): 27.5 minutes, 27.1 alone.

## Built and not installed
- **0.5.5, staged for the game's update** (main `688b9f6`: the same tree with the pom on Server 0.8.3; 511
  tests, 0 failures; `FragmentDev/FragmentRPG-0.5.5-a.jar`, sha256 `e39d7a9a...164bf568`, 9,517,312 bytes). **When
  build 42 is on his disk**: copy the new `HytaleServer.jar` into `~/game`, run `~/game_names.py`, both boots
  of 0.5.5, install it with every world closed, and say so. 0.5.4 on the new game is untried.
- **The Skald**, on main behind `SKALD=0`: rules (model and Java) and her way through the stage, the road and
  the HUD. 43.9% in the Mage's seat with no weight of hers, four heroes 69.4%. Not offered: of 854 moves in ten
  runs 544 are Jeer, 1 is Tempo, 1 War Chant. Her cards are on `night/m7` (below), unread.
- **The run's economy**, on main in the model only, every key off: gold as the party's, a trader, doors that
  promise, fifteen events as checks (ten of them false choices). E3's mends are on `night/e2` (below), unread.
- **The witch's told Chant** (`AURA=2`) and the Zombie's harder stand (`STAND=16`): built, off.

## Angel's word
**Dec 17, 20:08 his time**: "alright pc back on, continue and apply the updates, i want to test it out, and 2 mroe
things hytale had an update so chatch up on that, and also do you think thats enough for now and we should work
on the art/animation/etc now?" Read as: install the newest build now (done, 0.5.4); catch up with the game's
update (begun: the build is on 0.8.3, the boots wait for the patch on his disk); and my view on turning to the
art. **My answer, given in the chat**: yes, after his three test runs; no new system is started; what is
half-built stays behind its keys. **His decision on it is awaited.** He is back, so the night's rule of no
questions is over: at most one question, as a reply's last paragraph.

Standing defaults: a build is tested here and booted in the PC's VM, the old jar kept; a build that changes what
the client parses and was not seen in his game is staged, not installed, unless he asks; a call made without
him is "Claude's call" in the design doc with the old rules one key away; art stays our own scripts. Hytale is
not driven while he is away (the Claude window covers the game).

## Stopped work (the usage limit ended three agents at about 10:40 on Dec 17; nothing of these is merged)
| Branch | Worktree | What is there | State |
|---|---|---|---|
| `night/m7` | `/home/claude/wt/m7` | C7 and C8, the Skald's ten cards and two evolutions: four commits (model, export, Java port, tests) | Stopped as it compiled; no report, no weights; unread |
| `night/e2` | `/home/claude/wt/e2` | E3: six commits (a check that can fail, the fifteen events reworked, camp actions, readings, fixtures) | Stopped waiting for its odds check; no report; unread |
| `night/t1` | `/home/claude/wt/t1` | T1, traits in the model | Nothing committed |

Before either is merged: read the diff, then every check (`mvn -o -q package`, `check_d20.py`,
`export_d20.py --check`, `odds_d20.py`, 20 minutes). Both are behind keys that are off. Reports of the work
before them are in `/home/claude/review-2026-12-16/code/`. A new agent gets a whole prompt; resuming a long one
costs more.

## Next, in order
1. **His test of 0.5.4** (the doc's tab "What to try first"): read RPGTEST's newest server log after it, mend
   what he reports before anything else.
2. **The game's update**: when build 42 is on his disk, the steps under 0.5.5 above; then the tech notes.
3. **His call on art and animation.** If yes: one look at a time, each seen in his game before the next. The
   order proposed in the chat: a hit's four beats on the eight most used moves, creatures' stances and clips,
   statuses on bodies, the boss moments (an Omen's wind-up, Burst, Earthsplitter), the HUD's density, sound.
   Note for it: since 0.8.1 the client drops one-shot effects sent by a server when the particle limit is full.
4. **Parked, behind keys**: the Skald (her cards' branch, Tempo's Strike, her weights), the economy (E3's
   branch, the Java twin, one retune; a potion near 15), traits (T1's prompt is written). None is started again
   without his word.
5. Older open items: a class twice in a party; the Healer alone is slow; Tank and Warrior with Bear and Owl
   clear 79%; Guard's share is 2% to 7%; `play` as the model's default; a JDK 27 in the VM before Update 9.

## Waiting on Angel
The doc's tab "What to try first" (Dec 17) is his checklist for the first runs back: everything in 0.1.51 to
0.5.4 is unseen (a Tank, a Mage and a Ranger run; a Brute and a Chieftain fight; the plates' new tellings). The
review tab's last table ("Waiting on you") lists his calls: a played and timed run, the names, Void for a class
or not, seats by class, bounties for the nemesis, the ten looks, and the older open items.

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist; four reactions; Dazzle; Guard readies
a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read the party's seats; the
class question on. Since 0.4.0: the Omen and its break; Bloat and Burst; Earthsplitter; Bloodrage; the Ghoul's
sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the lone table. Since 0.5.0: the Ranger with her pool,
seat and lone weights, and her stand-in. Built and off (Dec 17): the Skald's second rule and kit; gold as the
party's, the trader, doors that promise, events as checks. Designed and not built: no flip and no stacked help
on an event's die, camp actions, traits, the roster past six classes, bounties.
