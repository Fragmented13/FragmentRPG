# Where FragmentRPG stands

Rewritten whole at the end of every session and at each big step of a long one (the `log-session` skill).
Last written: 2026-12-17, 21:25 Angel's time (his last word: 21:17, below).

## Installed in Angel's game
- **0.5.6**, installed Dec 17 at 21:17 his time with every world closed (sha256 `c39daf74...ae8e1a9c`, 9,519,578
  bytes; staged as `FragmentDev/FragmentRPG-0.5.6-a.jar`; 0.1.0 to 0.5.5 are kept in
  `UserData/FragmentDev/old_versions/`). Main at `943dd29`: 512 tests, 0 failures; validation boot on 0.8.3 exit
  0 with no FAIL; full boot on a copy of RPGTEST exit 0. **It is 0.5.5 plus one thing: `/rpg check 21`**, which
  plays any of the game's clips on any creature (by name, or `/rpg check 21 reel beasts | undead | trorks |
  heroes`). Nothing a fight plays changed. Check 21 itself is not seen in his game. To go back: 0.5.5's jar.
- **0.5.5 he tested** (Dec 17, 20:34 to 20:54 on Hytale 0.8.3): "it seems decent enough". His log of that
  session is not read yet.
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
**Dec 17, 20:54 his time**: "alright it seems decent enough, go before doing the art.animation/etc look for more
skills/ repos/ githubs. like atleast 5 you think would help and get lots of references lots and lots, not just
20, a lot alright", and "then start". Read as: 0.5.5 passed his look; first the research (five or more new tools,
references by the hundred), **then the art and animation pass starts with no further word**.

**Dec 17, 21:17**: "Get to a good string point usage is almost out". Read as a stop: the four research agents
still running were stopped, what they saved was counted, this file and the log written. **Nothing runs now.**
He is here, so at most one question, as a reply's last paragraph. The Skald, the economy and traits stay parked.

## The research of Dec 17 night (in the workspace at `/home/claude/refs-2026-12-17`, outside every repository)
| Lane | Saved | State |
|---|---|---|
| `tools` | 50 candidates judged, **16 picks**, `REPORT.md` | Done. Licences and dates checked against the clones |
| `vanilla` | Hytale 0.8.3's own effects, clips, shakes, sounds, interface; `REPORT.md` | Done, by Claude; in the tech notes |
| `hud` | 209 references, 103 sheets | **Stopped, no report**: each line of `refs.jsonl` has its lesson |
| `hits` | 110 references, 15 sheets | Stopped, no report |
| `sound` | 76 references, 179 sheets | Stopped, no report |
| `motion` | 64 references, 46 sheets | Stopped, no report |

509 reference lines, each marked as looked at by its agent; none of the four stopped lanes is read by Claude
yet. `BRIEF.md` there is the brief every lane had. Other people's pictures are study only: never committed,
never shown. The picks to adopt first (report, table): OKLCh ramps (ColorAide), cellular noise
(PyFastNoiseLite), a small fluid solver for puffs, our own page that plays a `.blockyanim`, Bfxr2's synths
ported for sound, a damper and easings table, the ffmpeg GIF recipe.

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
1. **Write the four stopped lanes up** from their `refs.jsonl` (read the lines, look at a sample of sheets, check
   counts), then the research into the design doc's "Tools and research" tab and a short report to him: the
   picks table and the strongest lessons with numbers. A new agent is not needed for this.
2. **The art pass's first look: creatures play their own clips** (task 154). Today most roles play `Alerted` for
   wind-up, attack and cast. With 0.5.6 in his game: `/rpg check 21 reel undead` (the archer's draw and loose,
   the zombie's double swing and bite), then `beasts`, `trorks`, `heroes`; his log lists each model's sets. What
   shows goes into `clips.json`, seen in a fight before the next look. It needs him at the game or his word to
   take control. Then, his to change: a hit's beats on the eight most used moves, statuses on bodies, the boss
   moments, the HUD's density, sound. Since 0.8.1 the client drops a server's one-shot effects when the
   particle limit is full.
3. **Parked, behind keys, not to be started without his word**: the Skald (her cards' branch, Tempo's Strike,
   her weights), the economy (E3's branch, the Java twin, one retune; a potion near 15), traits (T1's prompt).
4. Older open items: a class twice in a party; the Healer alone is slow; Tank and Warrior with Bear and Owl
   clear 79%; Guard's share is 2% to 7%; `play` as the model's default; a JDK 27 in the VM before Update 9.

## Waiting on Angel
Nothing blocks the next step but usage. When he is at the game: the reels of check 21 (above). The review tab's
last table ("Waiting on you") lists his older calls: a played and timed run, the names, Void for a class or not,
seats by class, bounties for the nemesis, the ten looks.

## Calls made without him (the review tab's table "The calls"; each is his to overrule)
In the game since 0.2.0: paint never push, the cards, evolutions, subclasses at a run's start with their prices,
growth as data. Since 0.3.0: the full pools; elements with weak and resist; four reactions; Dazzle; Guard readies
a sidestep; the Warrior's Strike brings more mana; the first boss 12% softer; enemies read the party's seats; the
class question on. Since 0.4.0: the Omen and its break; Bloat and Burst; Earthsplitter; Bloodrage; the Ghoul's
sure Numb; the boss's damage 1.95; the Healer's seat 0.90; the lone table. Since 0.5.0: the Ranger with her pool,
seat and lone weights, and her stand-in. Built and off (Dec 17): the Skald's second rule and kit; gold as the
party's, the trader, doors that promise, events as checks. Designed and not built: no flip and no stacked help
on an event's die, camp actions, traits, the roster past six classes, bounties.
