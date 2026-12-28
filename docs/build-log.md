# FragmentRPG build log

Newest entry at the bottom. Each entry says what changed, the numbers, and what is open.

## 2026-11-28 and 29: design, rules model, mockups, the repository (Fable 5.2)

No code yet. Two days of design with Angel on claude.ai, then this repository.

- **Design doc** (https://claude.ai/artifact/HT4z6yHfVeFph3org1xaAr), three tabs. The copies in `docs/design` were
  taken on Nov 29: the main tab at rev 321, Rules v0 at rev 41, Motion, VFX and GUI at rev 20.
- **Rules model** `rules/rules_v0.py`, v0.3: rounds by Speed, shown enemy moves, mana that runs short on purpose, four
  keywords, a 27-stage run in three acts with camps and events, bought potions, a checkpoint and two fails. The test
  player slips on one turn in ten. With two fails allowed that player clears 66.0% of runs with four heroes and 66.9%
  with one hero and three allies (30.8% and 61.1% without a healer), in 135 to 143 minutes. Each difficulty tier adds
  3% to enemy damage. `rules/results` holds the saved tables and `rules/traces` 50 fight logs for the port's tests.
- **Mockups canvas** (https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP): one battle turn played in motion and five
  stills (battle, event, camp, level-up, hero menu). All are drawn outside the game with stand-in creatures. Sources
  are under `design/`.
- **Motion, VFX and GUI**: the bar a skill must meet, one turn timed beat by beat, camera shots, a formation with
  clear lanes, the mage's kit as effects, every interface element with how it is built, and eight in-game checks.
- **The game's files** were read for the first time on Nov 29 (`docs/tech-notes.md`): all 16 first creatures have
  Idle, Hurt and Death on their models, attacks are clips in separate item-animation sets, and the players' Staff,
  Spellbook and Shield sets have the cast and guard clips the heroes need.

Open:
- P1, the rules in Java (`docs/prompts.md`). It needs no game.
- P2, one plain fight in the world with the eight checks as commands. It needs P1 and the game.
- Waiting on Angel: the Presentation row of the decisions table (one finished fight, milestone 1b, before the game
  grows wider), Repeat on the right mouse button, the run's size, and what gear and picks allies get.
- This seed is on the branch `design/seed`, not yet on `main`.

## 2026-11-29, later: P1, the turn rules in Java (Fable 5.2)

Angel: "Go ahead, and work on whatever you think is best", with no PC for a few hours. So the seed went onto `main`
(`78fb38d`) and P1 was written here, since it needs no game.

**What was built** (`docs/prompts.md`, P1, every point)
- `dev.fragment.rpg.rules`, 17 plain classes, 1,900 lines, no Hytale: `Rng` (SplitMix64), `Stats` (the formulas),
  `Rules` (every number, read from `rpg/rules.json`), `Skill`, `UnitDef`, `RulesData` (the data files, with packs laid
  over them by name), `Unit`, `Intent` (enemy moves and targets), `Fight`, `Order`, `Player`, `FightLog` and `TextLog`,
  `Supplies`, `Stage`, `Run`.
- The data files `src/main/resources/rpg/{rules,skills,classes,creatures}.json` are written from the model by
  `rules/tools/export_data.py`: 84 numbers, 39 skills and moves, 4 classes, 3 allies, 8 creatures. Eleven of the
  numbers are ones the model keeps in its code rather than in K (the run's shape, how many enemies a fight has, the
  Revival's 30%, the 70% under which an enemy heals), named so that they too change without a new jar.
- The simulated player, the four test parties and the simulator (`RulesSim`, with the model's commands) are test
  helpers under `src/test/java/dev/fragment/rpg/sim`. The jar holds none of them.
- A fight is played in steps, which the model does not need but the game does: `Fight.advance()` runs the round until a
  party member must act, `sip()` is that member's quick potion, `act(Order)` its action, and `problem(Order)` says why
  an order is not allowed. A listener (`FightLog`) is told everything in order: a round, each enemy's shown move, a
  turn's start, who acts with what on whom before the result, a miss, a hit with its damage and what a shield soaked,
  a keyword, a fall, a revival, the end. That is what P2's stage will turn into cues.

**The numbers**
- The Java rules reproduce everything the model saved: 50 fight logs line for line (5,157 lines), six tables character
  for character (`rules/results`: 14,000 whole runs for the two run tables and the met table, 15,000 for the tier
  tables, 20,000 single fights), and the model's first 300 runs for each of the four parties one by one, to the last
  digit of the minutes. A changed number plays alike too (`tune 200 BOSS.dmg=1.6`).
- Full runs cleared with two fails, 1,000 runs: 66.0% four heroes, 66.9% one hero and three allies, 30.8% and 61.1%
  without a healer. These are the rules tab's own figures to the digit, as they must be.
- 110 tests, 16 s. The same 6,000 runs take 3.5 s in Java and 75 s in the model.
- Broken on purpose to see the tests notice: the keyword drawn before the crit fails 58 tests; Java's own rounding of
  printed numbers fails all 50 logs; a plain sum fails one table (below).

**What the port found in the model** (nothing was changed; the model is the reference)
- The model's results depend on the Python version. Its `sum()` carries the rounding error along since Python 3.12,
  and the simulated player compares sums. With a plain sum one cell of the tier table comes out as 73.4% and not 72.4%:
  one choice between two options equal to the last digit goes the other way, and every run after it in that stream
  differs. The Java rules add up as Python 3.12 does (`Stats.sum`). The fixtures were made with Python 3.13.
- Python prints a half to the even digit ("%.1f" of 2.25 is 2.2) and Java prints it up (2.3). The simulator prints as
  Python does (`Fmt`).
- A Burn's damage is kept after the Burn has run out, so a later, weaker Burn on the same target in the same fight
  would tick at the earlier, stronger number. No test party has two units that Burn, so it has never happened. To
  settle when a second caster of Burn exists.
- A creature has one "used its once-a-fight move" flag. Two such moves on one creature would share it.
- A potion can be drunk at full health. The game's interface should not offer it.

**Open**
- P2, one fight in the world with the eight checks. It needs the game on the PC.
- For Angel, unchanged: the Presentation row (milestone 1b), Repeat on the right mouse button, the run's size, and
  what gear and picks allies get.

## 2026-11-29, later still: the stage player, P2's game-free half (Fable 5.2)

Still no PC. Angel's first priority is animation, effects and interface, so the part of P2 that needs no game came
next: the class that turns each action into timed cues.

**What was built**
- `dev.fragment.rpg.stage`, plain Java with no Hytale: `StagePlayer` (a `FightLog`), `Segment`, `Beat`, `Cue`,
  `Actions`. For each stretch between two orders it writes every camera move, clip, move, effect, tint, sound,
  number, hold, ground mark, plate change and panel change at its millisecond (`docs/tech-notes.md`, "The stage
  player"). Cues name roles, not Hytale's files; the world side will map them.
- `src/main/resources/rpg/actions.json`: ten timing templates, and 14 skills with an entry of their own. The enemy's single-target
  move and Lava Wave are the Motion tab's two beat tables to the millisecond, and every length the tab gives is kept
  (Strike 1.4 s, the mage's kit, a Signature's 5.5 s and then 3 s). The rest are proposals inside those lengths.
- The fight tells its listener more than the model's log has lines for: a turn's start, each shown move, who acts on
  whom before the result, what a shield soaked, a fall, a revival, the end. The text log is unchanged.
- Two simulator commands with no twin in the model: `cues N` prints a fight as the stage will play it, and `pace n`
  adds up how long whole runs take to play.
- `docs/prompts.md`: P2 rewritten for what now exists. Its world side goes to `dev.fragment.rpg.world`; point 4 is
  the scheduler and one small class per kind of cue.
- The design doc says all of this now: the Rules v0 tab's "For the Java build" (what matches, what the port found),
  and the Motion tab (the bar as a test, a Strike's beats, the stage player with its numbers and its proposals, the
  steps into the game, the new P2). The copies in `docs/design` were taken again: the main tab at rev 322, Rules v0
  at rev 44, Motion at rev 28.

**The Motion tab's bar as tests** (`BarTest`): 168 whole fights (four parties, seven stages, six seeds) are played
with the stage player listening, and every action's cue list must have: a wind-up of at least 0.3 s with its effect,
also at speed 1.5 and 2; each hit with its tint, jolt, sound, effect and bar drop in the same instant, then a
knock-back or a fall; holds on the first and last hit and nothing landing inside a hold; a keyword on the unit and on
the ground; a length inside the tab's budget for every skill of every class and creature; plates of the uninvolved
hidden and returned for a party action; with motion reduced no jolt and no tint and the same holds. One more test
holds what the screen shows (health, mana, Signature, keywords) to the rules' state at every point where a player
chooses. Broken on purpose four ways (a 0.25 s wind-up, a hit inside a hold, a Signature that does not charge on
screen, a keyword without its ground effect): each fails at least two tests.

**The numbers**
- 123 tests, 19 s.
- By the cue lists, 1,000 runs for each party: a party action plays in 2.04 s (four heroes) or 1.82 s (one hero and
  three allies), an enemy's in 2.49 s, and turn openings, Burn ticks and potions add 0.3 s an action. A normal fight
  plays in 57 to 64 s, a mini-boss in 82 to 96 s, a boss in 126 to 132 s.
- A full run is 32 to 36 minutes of fights on screen. The model's 135 to 143 minutes also count 31.5 minutes of camps
  and events, 4.6 of level-ups and 67 to 71 of choosing: 7.6 to 7.8 s for each party action. So the run's length
  hangs mostly on how fast people choose, which only play can tell.
- The first boss fight for four heroes plays in 109 to 147 s over 11 to 13 rounds (seeds 1, 2, 3, 7, 19, 33).

**Found while building it**
- The tests found two faults in my first timings before any picture existed: Explosion's hits landed inside each
  other's holds, and a keyword applied again showed as a second keyword.
- With a fourth and fifth enemy the tab's wave has no times. They land with the back row for now.

**Open**
- P2's world side needs the game: the arena, the camera, input, the scheduler and the cue classes, panels, the eight
  checks. Nothing in the stage package has been seen in the game.
- For Angel, new: the proposals listed in the tech notes (the beats inside a Strike, the other shapes' timings, no
  linger without a keyword, fast mode's 0.3 s floor). They are easiest to judge in the game, not on paper.
- For Angel, unchanged: the Presentation row (milestone 1b), Repeat on the right mouse button, the run's size, and
  what gear and picks allies get.
- In co-op one fight plays once for everyone, so its speed is one setting. Whose is not decided.

## 2026-11-29, evening: P2's world side, built and booted on the real server (Opus 5.5)

Angel: "alright lets continue", with the PC linked again. The working split gives the code to Opus, so P2 went ahead.

**What was built** (`dev.fragment.rpg.world`, 28 classes, about 3,100 lines; the rules and the stage player unchanged
in what they decide)
- The plugin: `RpgPlugin` (manifest `Fragment:RPG` 0.1.0, an asset pack), a 33 ms ticker that runs every fight and
  check on its world's thread, `/rpg fight [seed]`, `stop`, `check 1-8`, `speed 1|1.5|2`, `calm on|off`, `quiet`.
- A fight in the world (`Battle`): laid out from where the player stands and faces (`Arena`, seats and camera spots in
  `rpg/stage.json`); refused, with the reason, on ground too uneven or crowded. The player is the mage in the first
  seat; the bear and the three enemies are NPCs spawned for the fight, held still, never saved and removed after. The
  hotbar is emptied for the fight and kept on disk (`Hotbars`), Hytale's own HUD is hidden, and both come back at the
  end, on /rpg stop, when the player leaves (`PlayerGuard`), when the server stops, and at the next login after a
  crash.
- The cues played (`CuePlayer` and one small class a kind): the camera's shots (`BattleCamera`, the forge's camera
  aimed from a point at a point; a jolt is two updates a tick apart), clips by role (`rpg/clips.json`: a model's sets,
  or an item-animation set's clips for attacks), moves done a little every tick, Hytale's own particle systems and
  sounds by role and element (`rpg/look.json`), tints through our own entity effects (eight, one an element), damage
  numbers as real damage on NPCs whose health is set far too high to matter, nameplates as plates, and the panels.
- The panels (`BattleHud`): flat boxes from markup that `tools/hud_ui.py` writes: the turn strip, the corner panel, a
  banner, the party panel (health with a draining lost part, mana, Signature) and the skill bar with its card. Bars
  fill and the bar slides in five steps.
- Input (`Input`): keys 1-6 the member's skills, 7 Guard, 8 the Signature, 9 a potion; a left-click on a unit aims and
  confirms; a right-click repeats the last order. The player commands the bear too.
- The eight checks (`Checks`), each logging lines starting `[FragmentRPG check N]`, as P2 lists them. Check 4 also
  places HUD boxes where the camera should show the seats and logs each click's screen point, to fit the scale.
- Two things in the plain parts: sound cues now carry the action's element (or the keyword), so the world picks a
  fitting sound; and `CueSchedule`, the scheduler's plain core, which hands over a segment's due cues once a tick.

**The checks run here**
- 128 tests. New: `CueScheduleTest` (every cue of whole fights fires once, in order, on the first tick at or after its
  time, at 33 and 50 ms ticks and with a clock that stutters) and `UiMarkupTest` (the markup's rules, and every id the
  Java sets is in it). `StagePlayerTest`'s sound lines gained their element.
- Every game name in the data files is in the 0.7.7 `Assets.zip` list (32 particle systems, 43 sounds, 17 roles, 7
  item-animation sets, 6 damage causes, the four creatures' clips).
- On the PC: a validation boot with the jar (exit 124 by the timeout, no FAIL) and a full boot on a copy of the
  RPGTEST world: the plugin is found, its pack loaded, it sets up, is enabled and shuts down cleanly (exit 0), with no
  warning of ours. The copy's universe was removed after.
- The jar is staged as `UserData/FragmentDev/FragmentRPG-0.1.0-a.jar` (sha256 `7e093689...8b3c37`). Not installed:
  that waits for Angel's word.

**Open**
- Everything a player sees: nothing of this has run with the game open. The eight checks are what to run first; their
  log lines go into the Motion tab's table.
- Proposals to try in the game: the seats and the camera spots (`stage.json`), the stand-in effects and sounds
  (`look.json`), which clip plays each role (`clips.json`; the skeleton archer has no attack clip of its own yet), the
  glide speed, and holding the player still during a fight.
- The client parses the HUD's markup; the server cannot. If joining or starting a fight fails, the markup is the first
  suspect (`UiMarkupTest` holds every rule known so far).
- The hero's numbers show on the party panel, not over the character: the player never takes real damage.

## 2026-11-29, night: the first play session, and 0.1.1 (Opus 5.5)

Angel said to install 0.1.0 (19:23 his time). He had already ticked FragmentRPG in RPGTEST's mod list himself: a world
the game opens loads only the mods ticked there, while the boot from the server jar turns every mod on (tech notes).
The jar went into `UserData/Mods/FragmentRPG-0.1.0.jar` (sha256 `7e093689...8b3c37`), and he ran every check, most of
them several times, and `/rpg fight` once: won in 5 rounds, 10 segments, 91 s. The mod logged no error of its own,
apart from eight from check 5's hits after a stop (below).

**What he saw** (his words in quotes; the log and three screenshots for the rest)
- "Everything worked a bit, but it needs a lot of improvement."
- Held creatures "are always running when idle".
- Check 3: "running in place", and a move "flashed forward or backwards like 5 blocks"; the third (physics knock-back)
  "flashed backwards like 30 blocks" (the log: 71, 148 and 84 blocks in a second, for 14 meant).
- Check 4: a click on a unit "only flashed red for like a half frame, nothing else happens". The screenshot: nameplates
  over every unit; the projected HUD boxes in a row well above and beside them.
- Check 6: "I don't see anything".
- Check 7: "lag spikes every once in a while, not bad though". The log has not one slot change.
- Check 8: the panels and the plates updated (screenshot); ticks 33.0 ms apart on average, 66 at worst; the plugin's
  work 0.07 to 0.16 ms a tick.
- Check 2's screenshot: the three wolves floating a block up, legs out.

**Why, and 0.1.1** (the tech notes have the classes each was read from)
- Idle running: Hytale skips Frozen NPCs when it works out movement states, so a held unit keeps the state it was
  frozen with. `Battle.pose` now sets it: standing when held, running while slid. A dash turns to its target; the walk
  home turns to the seat, then back to the enemy.
- The hero's clips: AnimationUtils' short forms leave the player's own client out. The long forms are used, with "send
  to self".
- Damage numbers: shown only to the player who dealt the damage. Every hit now has the player as its source.
- Check creatures stand on the ground under them; every check step runs from the check's own clock, so /rpg stop drops
  it (the eight errors); each check's instructions and questions also go to chat (the first build only logged them).
- Check 3 shows one run at 5, 10 and 15 ticks side by side; no physics knock-back. Check 5 tries tints of 4, 8 and 16
  ticks. Check 6 plays each of the hero's clips in turn. Check 7 logs the slot through `Player.getInventory()` (the lane
  engine's way, which works in the same game) and through the Hotbar component; the fight's input reads the former.
- 128 tests; a validation boot (exit 124, no FAIL) and a full boot on a copy of RPGTEST (exit 0, no error). Staged as
  `UserData/FragmentDev/FragmentRPG-0.1.1-a.jar` (sha256 `4d73359c...32144e1`). Installed at Angel's word (20:09 his
  time) as `UserData/Mods/FragmentRPG-0.1.1.jar`, the world closed; 0.1.0 moved to `UserData/FragmentDev/old_versions/`.

**Open**
- The dash: 160 ms in the Motion tab is about 4.6 blocks in 5 ticks, which reads as a blink. Angel picks a speed from
  check 3; the Motion tab changes first, then `actions.json`, `BarTest` and the stage fixtures.
- Plates: nameplates follow the units; HUD boxes cannot, since the server knows neither the client's field of view nor
  its window. A proposal to settle in the Motion tab (its "plate method" check).
- Still to hear: how each death in check 2 looked, which clips played in check 1, the tints' and numbers' colours in
  check 5, and how the fight looked as a whole.
- The eight checks' lines go into the Motion tab's table once 0.1.1 has run.

## 2026-11-29, late: the second play session, and 0.1.2 (Opus 5.5)

Angel ran the checks again with 0.1.1 (20:14 to 20:27 his time) and answered each in the game's chat: "everything worked
a lot better". The log is `Saves/RPGTEST/logs/2026-11-29_20-14-39_server.log`; he ran no fight this time.

**What he saw**
- Check 1: the wolf stood still, every clip played; "death animation but stood back up then disappeared".
- Check 2: "loot drop on 1 and 2"; 3 (our Death clip) "got back up and then disappeared after 8 sec"; "think I liked
  number 2 more but kinda hard to tell the difference from 1".
- Check 3: "15 tick was best then 10, yes they ran and stood still between".
- Check 5: "the colors worked ... 8 tick burned was the best, every hit was a different number and color".
- Check 6: "all of them played" (the hero's seven clips, on his own character).
- Check 7: the second run saw all 9 keys pressed, both ways of reading the slot agreeing; the first run saw none.
- Checks 4 and 8 (screenshots): units standing idle; plates and panels updating; ticks as before.

**0.1.2**
- Deaths: an enemy dies Hytale's own death, let go a tick first (his lean), with its loot off and its plate cleared;
  an ally plays Death, then lies in Sleep until a Revival stands it up, and is never taken away while down (0.1.1 took
  any fallen NPC away after 1.4 s, so a revived ally had no body). Check 2 now shows both.
- His picks went into the design doc first: the Motion tab's Charge has the dash at 0.50 s and the tint at 0.27 s,
  the hand-off at 0.66 s (proposed, so an enemy move stays 2.5 s), the bar a runner's Strike at 1.78 s (proposed; a
  caster's stays 1.4 s), the checks table a column of what each check showed, the pace table the new figures (a party
  action 2.2 s and 1.9 s, an enemy's 2.5 s, fights 66/98/135 s and 59/86/129 s, a run's fights 37 and 33 minutes); the
  main tab's Decisions three rows Decided (Dash, Hit tint, Enemy deaths) and two Proposed (Plates, Hand-off). Motion
  tab rev 34, main tab rev 325; the copies here follow (the main tab's by hand: `xml2md.py` loses ticked boxes and
  pictures in that tab).
- Then the data: `actions.json` `dash` 500 (the least time any run takes; `Actions.plan` applies it, Strikes and
  Execute included) and `tint` 267; the dash templates' travel 500; the enemy templates' settle 660. `StagePlayerTest`
  and `BarTest` follow the tab (the Charge, Lava Wave's tints, the Warrior's Strike). The rules tests are untouched.
- Check 1 lists the creatures' sets once a server run; a check's facing is logged between -180 and 180 degrees.
- 128 tests; a validation boot (exit 124, no FAIL) and a full boot on a copy of RPGTEST (exit 0). Staged as
  `UserData/FragmentDev/FragmentRPG-0.1.2-a.jar` (sha256 `95374fa3...e2448806`). Installed at Angel's word (20:52 his
  time) as `UserData/Mods/FragmentRPG-0.1.2.jar`, the world closed; 0.1.1 moved to `UserData/FragmentDev/old_versions/`.

**Open**
- A fight with 0.1.2: the slower dashes, an enemy's real death, the bear lying down if it falls.
- Proposed, for Angel: a runner's Strike at 1.78 s (a fight with many Strikes grows), the enemy hand-off at 0.66 s,
  plates as nameplates.
- Check 8 with two players; whether a pack can add an item-animation set (check 6's other half).

## 2026-11-29, end of the evening: a fight with 0.1.2, and P2 closed (Opus 5.5)

Angel installed 0.1.2 (20:52 his time) and played two fights: lost in 4 rounds (7 segments, 71 s), then won in 6 (13
segments, 91 s). P2 asked for a fight that can be won and lost. Check 2 again: "no yes yes" (the enemy dropped no loot;
the ally stayed down after its fall; it stood at 6 s). No error of the plugin's in the log
(`Saves/RPGTEST/logs/2026-11-29_20-53-27_server.log`).

P2 is done: built, booted, and played in three sessions. The Motion tab's "Getting into the game" says so (steps 1 to
4 done, step 5's results in the tab; rev 37, copied here). Step 5 is next: the prompt for 1b (P3, the same fight
finished) is written from the results and the first effect assets are made, by the working split a design step.

Open, for Angel: the proposals in the Decisions table (a runner's Strike at 1.78 s, the enemy hand-off at 0.66 s,
plates as nameplates); check 8 with two players; whether a pack can add an item-animation set.

## 2026-11-29, night: the fight seen first-hand, and the P3 plan (Fable 5.2)

Angel's word: take control and really see it; the bar is his Grimwilds pictures and the turn-based games praised most
for their interface and effects; P3 may take longer than a normal step; mind the effects, sound, interface, frames,
art and texture amount, animation, the stage's size, and the abilities of both sides.

**What was done**
- Two fights played in his game by computer use on 0.1.2 and recorded (won in 7 rounds, 15 segments, 310 s, most of
  it time taken to look; lost in 4 rounds, 5 segments, 82 s). No error of the plugin's in
  `Saves/RPGTEST/logs/2026-11-29_21-19-43_server.log`.
- The 495 s clip studied in the PC's VM: a timeline of every move from the banner's words, 27 contact sheets, the
  sound's level around each move. The tool is `tools/study/fight_video.py`; the method is in the tech notes.
- The design doc has a fourth tab, "P3: the gap and the plan" (copy: `docs/design/p3-plan.md`): the gap in seven
  areas, the numbers measured, nine faults, the engine's levers, seven rules of the bar, P3 in eight steps with a
  "done when" each, and four open choices for Angel. The main tab's Presentation row is Decided (rev 326).
- Engine levers read with javap in the 0.7.7 jar and written into the tech notes: the camera's field of view and
  depth of field, real camera shake, ModelVFX (outline, glow, fade) and model particles and a screen overlay through
  an entity effect, every HudComponent, event titles.
- `docs/prompts.md`: the P3 step table and the prompt for P3.0 (six faults, 0.1.3).

**The numbers**
- On screen: Fireball 1.4 s, Frost Bolt 1.6 s, Maul 1.8 s, Roar 1.4 s, Guard 0.6 s, an enemy's move 2.2 s, Inferno
  5.2 s (1.4 s before anything shows, 2 s of nothing at the end), Victory and Defeat 2.4 s.
- A hit: the whole model flat white for 0.27 s and a number; no impact effect on any melee hit.
- Seats: 3.9 blocks between the fronts, 11 deep, 4.7 wide.
- Interface at 1080p: strip boxes about 90 by 30 px, party panel 300 px wide, skill text about 12 px.
- Sound: no music; -60 dB or less between moves; a cast's release about 14 dB over its move; melee flat.

**In his game after the session**: the world's time was set to noon (`/time set noon`); the clip (646 MB) is in
`Videos\Captures`; the sheets and a copy of the tool are in `UserData/FragmentDev/p3study/` (about 10 MB). While the
captures were stale (the game in exclusive full screen) a few inputs went in blind: the world was opened, the pause
menu and the Game Bar overlay were opened and closed, and one click may have landed in the world.

**Open**
- P3.0 to build (prompt written). The stage mock (P3.1) and two looks for the interface (P3.2) come next from Fable.
- For Angel: the four choices at the end of the P3 tab; the older proposals (a runner's Strike at 1.78 s, the enemy
  hand-off at 0.66 s); check 8 with two players.
- Grimwilds itself was not found by search (the results are a tabletop game of a near name): the bar there is his
  five pictures, which stay out of the repo.

## 2026-11-29, late night: Angel's second set of pictures, and the first mock of the bar (Fable 5.2)

Angel, while the plan was being written: the archer "bug" was a missing block (it stood one block down; he made a flat
space), and eleven more pictures: a Grimwilds boss fight, a results tally, a skill ring, a Minecraft server's tooltip and
its effects. Learn from Path of Exile 1 and 2, Diablo and Minecraft servers, and keep the Hytale style: blocks.

**What was done**
- Fault 1 corrected everywhere (P3 tab rev 3 and its copy, the P3.0 prompt, the tech notes): a seat over a hole, not a
  pose. P3.0 gets a guard (a fight does not start with a seat off the floor) and the Shot's arrow; the floor is P3.1.
- The P3 tab gained rule 8 (everything is cut in blocks: an effect is squares of flat colour, a panel steps at its
  corners), a results tally in P3.7 after his picture, and two open choices (the look, an effect's grain).
- The first mock, 1920 by 1080, stand-in creatures, sent in the chat (not on the canvas yet):
  `design/render/stage3.py` (P3.1's stage: seats in two arcs, 6.5 blocks between the fronts, a side-on 44 degree lens,
  a dirt floor; it prints each unit's share shown and the size of a unit at an enemy seat against the mirrored ally
  seat), `hud3.py` (the kit drawn from shapes in three looks: Hewn, Forged, Carved; frames, bars, icons, tokens,
  badges) and `screen3.py` (today's interface at its measured sizes; your turn in each look; a Fireball landing with
  the effect cut in blocks; the three looks' lower thirds).

**The numbers**
- The mock stage: every unit 98.5% shown or more; a unit at an enemy seat stands 89 to 94% as tall as at the mirrored
  ally seat; humanoids about 250 px tall at 1080p (the recorded fight: enemies 60 to 110 px, the hero about 190).
- The mock's party is the test fight's level 3 from `rules_v0.py` (Mage 54 health and 64 mana, Tank 96 and 40, Bear
  102 and 24, Owl 54 and 64); the boar carries the Trork Warrior's 62, the goblin the Skeleton Archer's 48, the wolf
  the Wolf's 43. Skill costs and Fireball's numbers are `skills.json`'s.

**Open**
- Angel's pick of a look (A, B or C, or parts) and of the effect's grain; then the kit as real textures and markup.
- The mock on the Mockups canvas; the second set of pictures stays out of the repo, like the first.

## 2026-11-29, past midnight UTC: a third fight on the flat space, and the proof on the real game (Fable 5.2)

Angel on the first mock: screens 1 to 3 "look great better than before"; of the three looks side by side he liked
none, and "its hard to say, because it isn't hytale". He offered another battle on his new flat space "to build off".

**What was done**
- A third fight played by computer use on his flat space (seed 3408501968; five orders, `/rpg stop` in round 3) and
  recorded (228 s). The archer stands; no arrow; the hero stands at 0 health; the tech notes have the rest.
- The game's own interface pictures read in place (306 PNGs under `Common/UI`): names and sizes in the tech notes, and
  what they share. From that a fourth look for the kit, D Native (`hud3.NATIVE`): navy fields, a thin double border,
  small round corners, gold only for the chosen thing, key caps, slots raked with their element's colour, titles in
  the game's own sans. Marks for kinds of creature (wolf, bear, skull, trork, mage) stand in for portraits.
- `design/render/real3.py`: the kit, the rims and a hit laid over frames of that fight, zoomed 2x. Three pictures went
  to Angel in the chat: your turn in D, your turn in A, the Fireball landing in D. The frames and the pictures are in
  `/tmp/real` and on his PC (`UserData/FragmentDev/p3study`), not in the repo and not on the canvas: they show
  Hytale's own art. This is the one place a mock is not stand-in art, at his word that stand-ins are hard to judge.
- `screen3.py`: `hit_on()` lays the hit over any stage (the stand-in picture is unchanged, 27 px apart); the rail,
  the party plates and an enemy's plate take any fight's units; chosen things take a look's accent colour.
- The P3 tab (rev 4) and its copy: the faults by fight, and the open choices (the look, portraits, the floor).

**The numbers**
- At the game's lens (96) the five units fill a box 820 by 300 px of 1920 by 1080, an eighth of the screen; the hero
  about 160 px tall, the archer 105, the wolf 85 px long. Zoomed 2x (a 58 degree lens) the hero stands about 320 px.
- The fight: Mage 54, 37, 3, 0; Bear 102, 93, 73, 52; wolf 43, 36, 22, 1, dead (Strike 7, Maul 14, Fireball 21,
  Maul); a Fireball's banner 1.6 s, an enemy's move 2.2 s.

**In his game after the session**: world time set to noon again; a second clip (298 MB) in `Videos\Captures`; frames
and sheets in `UserData/FragmentDev/p3study` (31 MB in all).

**Open**
- Angel's word on the look (D, A, or what to change), the marks for portraits and the effect's grain.
- P3.0 to build (prompt written; fault 1's guard and the arrow, fault 2 confirmed twice).
- To try by hand: whether the first number key after the chat closes takes.

## 2026-11-29, 23:00 his time: Angel picks look A, and its second pass (Fable 5.2)

Angel on the proofs laid over his game: "Think A is better still could use some work but it works".

**What was done**
- The main tab's Decisions has a new row, Interface look: A, Hewn, Decided (rev 329; its opening line now counts 28
  calls and two proposals; the copy follows). The P3 tab's open choices say so (rev 5).
- A second pass on A, sent to him on the same two frames: each skill's icon is a 24 by 24 pixel picture
  (`hud3.sprite`: sword, fireball, ice shard, shield, flame, flask, roar, claws, axe, arrow, lock) in a dark iron cell
  lit by its element; a pixel head for each kind of creature (wolf, bear, hooded skull, trork, mage) in the turn order
  and on the plates; gold brackets on the frames' corners, rivets and a keystone on the big panels; the cost on a tag
  under its cell; a waiting Signature keeps its colour, darker; nothing under 12 px.
- `design/render/kit3.py` cuts the look into the game's textures (110 pieces, `kit.json`); tried into `/tmp`, not yet
  in `assets/`.
- `docs/prompts.md`: P3.1 (the lens, seats by footprint, a server-side measure of who covers whom with
  `/rpg stage` to tune by, an attacker beside its target) and P3.2 (the kit in the game, piece by piece at 1080p,
  both ways of placing enemy plates behind a switch). P3.2's bar for text is now 12 px at least, 14 for names and
  health: the 18 px first written was stricter than the mock Angel picked.

**Open**
- What in A still needs work, in Angel's words.
- P3.0, P3.1 and P3.2 are written and wait to be built (by the split, Opus; or Fable at his word).
- The 16 px marks on the skill card's lines are not in the kit. Of the 39 moves in `skills.json` nine have an icon (the
  test fight's, with Guard and the potion beside them); the other 30 get theirs before they enter a fight.

## 2026-11-30, 01:10 his time: "too simple ... like 8-16bit", and look A's third pass (Fable 5.2)

Angel on the second pass: "the problem is still to simple art and colors and textures and also its like 8-16bit when
hytale ... uses 64px per unit ... for player avatars, faces, cosmetics, tools, and weapons, and 32px per unit ... for
standard world blocks and furniture."

**What was found** (tech notes: "The game's own icons", "What the game's own markup does", "The game's own effect
pictures"; all read in place on his PC and nothing of it in the repo: two contact sheets of the particle pictures
were made there, in `UserData/FragmentDev/p3study/vfx`, to look at)
- He is right about the densities (hytalemodding.dev's art page: blocks 32, player models and equipment 64), and the
  24 by 24 sprites were a misreading of "blocks" as chunky pixels.
- The game's own icons are paintings: eight ability icons at 128 px, a 128 px picture of each of 267 creatures,
  4,537 item pictures at 64 px.
- The game's own Memories page shows those creature pictures from the server: an `AssetImage` whose `AssetPath` is
  set to `Icons/ModelsGenerated/<Role>.png` (`MemoriesPage`, `NPCMemory.getIconPath`, 0.7.7 jar). So the portraits
  need none of Hytale's art in our pack. Untried: the same element in a HUD, and cutting a picture to its head.
- The game's 166 `.ui` files are a reference for what the client parses (a sheet that plays itself, a round bar,
  a bar with an effect texture, masks on text, two fonts, a gallery page with code beside each construct).
- The game's effects are painted sprites: 417 particle pictures, most 32, 64 or 128 px a frame, many flipbooks of
  four to nine frames, cel-shaded in three to five flat tones. Not squares.

**What was done**
- `design/render/paint3.py`: thirteen icons painted in the language of the game's ability icons (a dark rayed field,
  a bold subject in flat tones with hard edges, an outline, a glow): Strike, Fireball, Frost Bolt, Guard, Inferno,
  Potion, Maul, Roar, Bite, Shot, Heavy Swing, the lock, and a mage's emblem for the hero. Drawn at 512, kept at 128.
- `design/render/vfx3.py`: effect sprites painted in the game's manner: a blast as a flipbook (lumps with a white-hot
  heart that swell, cool from the outside in, open into crescents and leave as smoke), tongues of flame, puffs of
  smoke, a spiked ring and a scorch for the floor. `screen3.hit_on` lays them: the burst stands behind the target,
  which keeps its own colours and a white rim, so nothing covers it; the squares are gone (`blocky`, `squares`).
- `hud3.py`, look A: hammered iron, an embossed gold inlay with heavier brackets, a latticed field darker at its
  edges and tinted by whose plate it is, bars cut into segments, titles in gold leaf (`gilt`), a cloth pennant with an
  embroidered hem and a gold medallion that holds the unit's face (`face`: a given portrait, a class's emblem, or a
  stand-in's rendered head).
- The proofs on his frames (`real3.py`) show the game's own portraits of the wolf, the bear, the trork and the
  skeleton archer in the medallions and on the bear's plate (read from his Assets.zip into `/tmp/real/portraits`:
  outside the repo, as the frames are). The hit's frame carries today's flat orange tint on the wolf: the proof takes
  it out again (`undo_tint`), or the wolf is one orange shape in an orange blast. Sent: your turn, the icons, the
  hit with the painted effect, the effect's sprites.
- `kit3.py`: 117 pieces. Panels the layout uses at one size are written whole with their shadow (`Panel...`, `pad`);
  only what changes size is a 9-slice source. A face is cut to its place by a piece laid over it (`Pennant_*` over
  `PennantBack_*` and the face; `FaceEdge` over a party plate's face). `kit3.py proof <folder>` puts a part of the
  interface together from the written files alone. The P3.2 prompt follows all of it.
- Rule 8 of the P3 tab, rewritten twice (tab rev 8): Hytale's own densities, never 8 or 16 bit; an effect is painted
  sprites; an icon is a painting at 128 px; a portrait is the game's own picture. Open choices: Portraits and An
  effect's art rewritten.

**Numbers**
- No Java changed; `mvn -q -o test` passes as before (128).
- Kit: 117 textures, 3.9 MB with both sizes (was 110 and 1.6 MB). Blast: nine frames of 96 px.

**Open**
- His word on the third pass, and on painted sprites as the direction for every effect.
- In the game (P3.2, check 11): an `AssetImage` in a HUD; a picture cut to its head.
- The Aberrant Brute's role (`Zombie_Aberrant_Big`) has no picture of its own (`Zombie_Aberrant` has).
- Nothing of P3.0, P3.1 or P3.2 is built.

## 2026-11-30, 14:40 Central: more clips for creatures, and a shadow pass (Fable 5.2)

Angel, away from his PC: "what do you think of giving the creatures more animation? ... some creatures only have a
limited amount ... and none that are 'spells' like what if we wanted to give a creature acid breath, or a boss last
rend ... can we add to the hytale models?" And on the third pass: "the art is a lot better, still think it could be a
bit better though mmm maybe shadows".

(Earlier headings here say "his time" by the workspace's clock, which runs an hour ahead of his.)

**More animation** (tech notes, "More clips and parts for Hytale's own creatures"; nothing built)
- Read in the 0.7.7 jar: a clip is played by naming its set (`AnimationUtils.playAnimation(ref, slot, setId, clip,
  true, acc)`); a set's entry has its own `speed` and `blendingDuration`; a model asset takes `defaultAttachments`,
  `particles`, a `light`; a particle system can be tied to a named part (`targetNodeName`).
- So four ways, none of which ships or changes a file of Hytale's: use the clips a creature has and a fight never
  shows; re-time one or borrow a relative's through a set of ours; write a clip for a creature's own parts; add
  parts of our own art as attachments. New bones in their models: no.
- Proven so far: Hytale's sets on creatures (P2), our sets and clips on our own models (the fishing bosses). Not
  proven: a set of ours on a creature of Hytale's. `docs/prompts.md` has check 13 as a stub; the P3 tab has the row,
  Proposed.

**Shadows** (tech notes, "Light, shadow and time" and "Look A as textures")
- The fourth pass of look A (`deep` in `hud3.HEWN`): one light, up and to the left. A plate has a thickness and
  throws a hard shadow down and to the right; the rim shades the field, a ring or a box shades the face in it, a
  cell's lip shades its painting; an icon's subject throws a shadow on its backdrop (`paint3.cast`, 17 places); the
  pennants are cloth in flat tones with firm edges; the blast's lumps have a wider dark side.
- The fight's light. The three fights were recorded at noon, with every shadow under its unit. Read in the jar: one
  player can be given an hour of his own, held still (`UpdateEditorTimeOverride`, as the game's trigger volumes
  send it), a sun (`ClientEffectWorldSettings`), bloom, and the world slow motion (`World.setTimeDilation`). All
  untried. P3.1's prompt has check 14; the P3 tab has the row, Proposed.
- `real3.py <folder> turn|hit hewn sun` fakes a low sun on his frames (each unit's shape laid on the floor from its
  feet, the light a little warmer), and says so on the picture. Sent: a before and after, your turn, the hit.
- `kit3.py`: 121 pieces, 4.0 MB. Every 9-slice source keeps its shadows (its border counts the pad); four pieces
  are a shadow alone (`PennantShadow_S`, `_L`, `CellShadow`, `CellShadowUp`); the proof lays them. The P3.2 prompt
  follows.

**Numbers**
- No Java changed. P3 tab rev 11 (13 after the fifth pass, below).

**Open**
- His word on the fourth pass, and which shadows he meant: on the interface, in the icons, or in the world.
- Checks 13 (clips) and 14 (light) in the game.
- Nothing of P3.0, P3.1 or P3.2 is built.

## 2026-11-30, 15:10 Central: a hero's face as a render, the game's own pictures in the cells (Fable 5.2)

Angel, on the fourth pass: "seems better maybe. Another thing would be the art still like looking up top for who goes
next ... just looking at mage portrait compared to the hytale mobs ones it does seem like a lot is missing, also all
the other spells/actions/potion".

**Why** A creature's picture in the game is a render of its textured model. The mage's emblem and the skill icons
were flat paintings of a few shapes. Looked at again beside the game's own (a sheet from Nov 29): its rune icons are
larger in the frame, built on one diagonal, in six or seven tones; ours are centred, even, five tones.

**What was done**
- `design/render/blocky.py`, copied from fragment-fishing (its model and clip toolkit and its renderer; one change,
  a cut-out render). `bust3.py`: an original mage's bust in Hytale's model format (30 boxes, a 256 px texture),
  rendered three quarters on. It is the hero's face in the turn order and on its plate; the kit ships `Face_Mage`.
- A cell can show a picture given to it (`hud3.GAME_ICONS`), and is cut in layers for that (`cell_back`, `cell_lip`;
  kit: `CellBack_<Hue>` in six hues, `CellLip`). The proofs on his frames show the game's own pictures where it has
  one (`real3.GAME`): the crystal staff, `Rune_Fireball`, the ice and fire essences, the iron shield, `Potion_Health`,
  the battleaxe, `Rune_ChargedShot`. The wolf's claw and the locks are still ours.
- Kit: 128 pieces, 4.2 MB. The P3.2 prompt follows (a cell's picture is the game's where `look.json` names one).
- Sent: your turn, the hit, the bust from three sides with its texture.

**Open**
- His word. Whether a class's bust or the player's own avatar should stand for a hero (nothing known shows an
  avatar in a HUD; to look for with the PC).
- The repaint of our own move icons to the rune icons' level: not started.
- `ItemIcon` in our HUD and `AssetImage` in a HUD: P3.2's check 11.

## 2026-11-30, 16:00 Central: the bust again, with the fishing project's craft (Fable 5.2)

Angel on the fifth pass: "I dont like it, still feels missing texture, in the fragment fishing there should help no?
When we modeled the fish/creatures some are really good? So your saying your not at that level? Research, practice,
you can be better no?"

**Research** (tech notes, "Look A as textures", the sixth pass): Hytale's art director's own guide (bake light,
shadow and occlusion into the texture; no noise, no grain, no flat surfaces; purple in shadows), the game's creature
pictures texel by texel (clusters of strokes, ragged edges), and the fishing bible's section 0.1, which says the same
and has the tools. The first bust broke all three: flat fills with grain.

**Practice**
- Copied unchanged from fragment-fishing: `sculpt.py`, `paint.py`, and `paint3.py` as `mat3.py`.
- `bust3.py` rebuilt on them: 35 boxes, hue-shifted ramps, light baked from 3D, hair in locks with ragged ends,
  folds, soft patches, the brim's shadow on the brow, the crystal's light on the hair. Before and after sent, and
  your turn with it in the turn order.
- `props3.py`: a move's picture as a small model of the thing itself, started with a Frost Bolt's shards. Three
  tries; it reads as blue rods more than shards. Kept as work in progress, not shown.

**Open**
- His word on the bust.
- Our own move icons: by the same craft (models rendered, as the game's item pictures are) or painted like its
  rune icons; neither is good enough yet.
- The interface's own surfaces (plates, pennants) have not had this treatment.


## 2026-11-30, 17:50 Central: the cap alone, and every move icon painted again (Fable 5.2)

Angel on the sixth pass: "Tbh I liked just the mage cap better, no face, although it could use some work. And also
try some more on the action/Spell icons".

**Research.** The game's seven ability icons, three times their size (tech notes, "Look A as textures", the seventh
pass). The first set of ours was an icon font's drawing: clean shapes, flat tones, a thin line. Theirs are big cut
shapes that leave the frame, each with a wash of light inside it, hard light and dark bands along its edges, a thick
uneven dark edge in the ground's hue, a glow and bloom, on a dark cracked ground.

**Practice**
- `brush3.py` (new, 470 lines): a brush that paints that way. Shapes cut as a hand cuts them; a relief made from a
  shape's own distance field and lit from the upper left; rim bands; seven-stop ramps from a deep neighbouring hue to
  a warm light; a hewn slab for a ground; pieces laid in order with the shadows and seams between them; an uneven
  dark edge heavier on the side away from the light; glow, bloom, a few stars.
- `paint3.py` rewritten on it: Strike, Fireball, Frost Bolt, Guard, Inferno, Potion, Maul, Roar, Bite, Shot, Cleave
  and the lock, each about a second and a half at 512 px. Strike was turned round: a cell's key badge covers its
  upper left corner (and its cost the middle of its foot), and the first version's flash sat under the badge.
- The Mage's mark, two takes. A, in use: the cap he liked, painted again with the brush (`paint3.cap`), on a plum
  ground (amber and navy were tried in place; plum sets the blue and the gold off). B: the hat as a block model
  (`bust3.hat`, 14 boxes, a 256 px texture; `paint3.hat3d`). The bust with a face stays in `bust3.py`, unused.
  Learned on B: light a model for the view its picture is drawn from (upper left of that view), or its two visible
  faces come out alike and it looks flat, as the bust did.
- `props3.py` (move icons as rendered models) removed: the game's ability icons are paintings, and so are ours now.
- A hero's picture carries its own ground, so the kit takes it as it is: `Face_Mage` is `paint3.painted("mage")`.
  The stand-in mock's hero shows the cap too (`hud3.KINDS`). The proofs on his frames show our paintings in every
  cell; `real3.py <folder> turn hewn sun game` brings the game's own pictures back.
- Kit: 128 pieces, 4.8 MB (was 4.2), built to a scratch folder and put together again from the files alone. Still
  nothing in `assets/`. No Java touched; `mvn -q -o test` passes as before.
- The design doc: the P3 tab's row for the interface's look and the main tab's Interface look row say the seventh
  pass (revs 15 and 331); `docs/design/p3-plan.md` and `main.md` copied to match.
- Sent: `2_mage_cap.png` (the flat cap, A, B, and both in the turn order and on the plate over his game),
  `1_move_icons_before_after.png` (twelve pairs, and the game's seven to compare), `3_your_turn_v7.jpg`.

**Open**
- His word: A or B for the Mage's mark, and whether the move icons are there. Beside the game's own they are close
  in richness and not the same in manner: its icons are bolder and looser, ours more worked objects.
- The interface's own surfaces (plates, pennants, the cells' rims) have not been painted with the brush, and the
  hit's effect sprites (`vfx3.py`) are still the third pass's.
- The game's own pictures in a cell (`ItemIcon`, `AssetImage` in a HUD) are still untried: P3.2's check 11.
- Nothing of P3.0, P3.1 or P3.2 is built.

### The same session, 18:00 Central: his answer, and the kit goes into the pack

Angel, 17:48: "Okay a lot better, works for now, I really like the A and B models I think they can serve different
purposes, so save both. New icons look better. Should be good for now to implant in hytale".

- Both takes saved. A: `Face_Mage`. B: `Hat_Mage` (on A's ground) and `Hat_Mage_Cut` (on nothing) in the kit, and
  `python3 bust3.py export <folder>` writes it as the game's own files (`MageHat.blockymodel`, 13 KB, and its 256 px
  texture) for the day the hat stands in the world. Where each goes is his to say.
- The kit is committed: `python3 design/render/kit3.py` wrote 130 textures at 1x and @2x (260 files, 5.0 MB, the
  largest 0.7 MB) into `assets/Common/UI/Custom/Hud/FragmentRPG/Kit`. Its manifest goes to
  `src/main/resources/rpg/kit.json` (8 KB), out of the pack on purpose: everything under `Common` goes to every
  client, and what a client or the asset check makes of a stray `.json` there is not known. `kit3.py proof` put the
  turn order, the plates and the bar together again from the committed files.
- P3.2's prompt follows: the kit is there to use (not to make); a cell always shows our painting; the step may be
  built before P3.1 with its plates docked. The Decisions row, the P3 tab's row (revs 332 and 16) and their copies
  say he took the look.
- `mvn -q -o test`: 128 pass with the manifest among the data files. No Java touched; the plugin is still 0.1.2 and
  nothing is staged or installed. A jar built from here carries the kit's textures, though no markup names one yet.

**Open**
- The build itself: P3.2 (0.1.5 by the plan, or the next free number if it goes first), then P3.0 and P3.1. By the
  working split that is Opus's, from `docs/prompts.md`; it needs the PC linked for the boots and for check 11.
- Which purposes he has in mind for A and for B.
- Still unpainted with the brush: plates, pennants, cell rims, the hit's effect sprites. Parked until the interface
  stands in the game, at his "works for now".

## 2026-11-30, 19:50 Central: the interface stands in the game (P3.2, 0.1.3 and 0.1.4)

Angel, 18:36: "pc on hytale open go ahead". Built here by Fable at his word, before P3.0 and P3.1 (the prompt allows
it: plates docked). He was told at the start and again when the game dropped to the world list.

**Built**
- `tools/hud_ui.py` rewritten on the kit's manifest: `Rail.ui`, `Party.ui`, `Bar.ui`, `Card.ui`, `Ribbon.ui`,
  `Foes.ui`, `Check11.ui` (and check 4's `Plates.ui` kept); P2's `Strip.ui`, `Turn.ui` and `Banner.ui` are gone.
- `world/Kit` (the manifest), `world/Deck` (what a cell and the card say, from the rules alone), `world/BattleHud`
  rewritten, `PanelCue` and `PlateCue` for the new panels, `Input`, `Battle` (the rail, the docked plates, who is
  acting and who is aimed at), `BattleUnit` (a nameplate is the name alone now), `Look` and `look.json` (the `kit`
  map), `Checks` (check 8 on the new panels, check 11 new), `RpgCommand`, `RpgPlugin`.
- The kit: `CellVeil`, `Probe` and five head masks added (137 pieces); the Signature's thin bar and its fill given a
  border that leaves a middle band (2 and 1, were 3 and 2 of 6 and 4 px).
- No rule, no number, no timing: the 50 fight logs, six tables and 1,200 runs are as they were.

**Numbers**
- `mvn -q -o test`: 132 pass (128, and four more in `UiMarkupTest`, which now runs about 30,000 of the interface's
  own commands against the game's `UICommandBuilder`).
- Jar 4.9 MB (was 0.22: the kit). 0.1.3-a `49026cc7...`, 0.1.4-a `028a85f5...`, both checked on the PC.
- Boots on the PC's VM, each build: validation boot exit 124 with no FAIL (468 and 483 lines), full boot on a copy of
  RPGTEST exit 0 with the plugin's line ("137 kit pieces, portraits the game's own, cut to the head").
- Check 8 on the new panels: 912 ticks in 30 s, 33.0 ms between ticks, our work 0.28 to 0.35 ms a tick.
- Two fights played by me in his game (0.1.3: seed 2729898972, lost in 5 rounds; 0.1.4: stopped in round 3). The
  server's log: one old warning of ours. The client's log: nothing about the interface.

**What check 11 showed** (tech notes, "The interface in the game", has the table): 9-slices, whole panels, a texture
set from the code, baked words and the game's own picture of a creature in a HUD all work; the client drew the @2x
files (his window is 2480 by 1440); a Group does not cut what sticks out of it; a mask on a picture works, set from
the code too, and that is how a pennant shows a head alone since 0.1.4. `ContentMaskTexturePath` on a Group the
client refuses, and its refusal dropped the game to the world list ("Failed to apply CustomUI HUD commands"): I ran
that probe last and on purpose, and told him.

**Found on the way**
- The proof (`tools/hud_proof.py`, from `HudScenes`) before the game was opened: a locked cell took its level from
  `def.kit` by the cell's number (wrong once a skill replaces another), and the rail slid 11 px whenever nobody was
  acting.
- In the game: the ribbon sat 4 px under the acting pennant's tag (now 10); "Rally +1" hid the Burn (an enemy's tag
  names two now); a black wolf whole in a 56 px medallion was a smudge (heads).
- The first 0.1.3 jar still carried the three deleted `.ui` files: Maven keeps removed resources in `target/classes`.
- "Bite" on the Trork Warrior's ribbon is the model's own data (its moves are Bite and Heavy Swing), and "Rally" on
  all three enemies was the Wolf's Howl: neither is the interface's.

**In his game and on his PC**
- Installed: `UserData/Mods/FragmentRPG-0.1.4.jar`. 0.1.2 and 0.1.3 are in `FragmentDev/old_versions`; the staged
  copies are `FragmentDev/FragmentRPG-0.1.3-a.jar` and `-0.1.4-a.jar`.
- RPGTEST: I set its time to 10:00 twice and paused its clock for the first fight (`/time pause` is saved with the
  world); the clock runs again ("Time cycle resumed"). Its hour is not what it was. Nothing else was changed; both
  fights and every check were ended with `/rpg stop` or ended themselves.
- Two clips of mine are in `Videos\Captures` (19-22-56, 359 MB; 19-42-37, 156 MB) and frames cut from them in
  `UserData/FragmentDev/p3study/p32`. His to delete; deleting is off for me.
- Sent to him: `1_your_turn_in_game.jpg`, `2_fireball_hit_in_game.jpg`, `3_enemy_turn_in_game.jpg` (frames of his own
  game from the second clip: Hytale's art, so they are in the chat only).

**Open**
- His eyes on it in the game.
- P3.2's other half waits for the lens: plates over the units, check 12.
- A head square for each creature beyond the four; 25 moves show the Strike's picture; the card's small marks.
- P3.0 (six faults) and P3.1 (lens, seats, light) are not built; their prompts stand. P3.2's prompt is marked built.

## 2026-11-30, 20:00 to 2026-12-04, 11:45 Central: the six faults played (0.1.5), the stage and the lens built (0.1.6, 0.1.7)

Angel, Nov 30 19:58, to "the six faults and the new camera, or wait for your look first?": "Go ahead". Fable built
both steps. P3.0 was played in his game the same night. P3.1 is built and installed and **has not been seen in the
game**: computer access lasts a day and ran out before the world could be opened on it; the request for a new one
waited 83 hours. On Dec 4 he wrote "also an update for hytale happened".

**0.1.5: P3.0, the six faults** (tech notes, "The six faults: P3.0 as built and played")
- A seat over a hole is refused and its unit named; a bolt at one target flies one of the game's own projectile
  models (`look.json` `flight`); the hero falls with the player model's `Death` and lies in `Sleep`; a move's shown
  name by unit (`look.json` `names`: the Trork Warrior's Bite shows as Chop); the result clears the acting tag; no
  chat line at the start. `/rpg check 9 <name> [number]`.
- Played: one fight (seed 984934160, lost in 5 rounds, 95 s). Seen: the guard refused Angel's own spot and named the
  Skeleton Archer's seat (a one-block pit about 8 blocks ahead of where he stood); the arrow flies; "CHOP"; "DEFEAT"
  with no turn named; no start line. Two things were still wrong: the hero lay for two rounds and **stood up when a
  number key was pressed** (the client drops the lying pose when the hand changes slot), and Frost Bolt flew but
  **still read lime** (white added over a green lawn: the `Arrow` trail and the `IceBall` smoke are additive).
- Checks 10 and 14 went in with it (tech notes, "Checks 10 and 14"). **The lens number is the picture's vertical
  angle**: the markers stood 18.0, 36.2 and 49.4% of the height apart at 96, 58 and 44 (18.0, 36.1, 49.5 expected);
  the client's own is 96. **A player's own hour works** (midnight went dark for him alone); what it does to the
  units' shadows could not be judged from check 10's low camera, and no hour is chosen.

**0.1.6 and 0.1.7: P3.1, the stage and the lens** (tech notes, "The stage and the lens: P3.1 as built")
- `dev.fragment.rpg.stage.Stage`, plain maths: a unit's box from its model (`clips.json` `box`, at the scale the game
  gave the creature); the formation, an echelon with the front unit deepest; the overview fitted to it at lens 44;
  how much of each unit shows; an attacker's stance beside its target, with the target's line stepping back for it.
  `Lineup` lays a fight and `/rpg stage` by it. The fronts stand 6 blocks apart (3.9 before).
- Two things differ from the prompt, each because its own rule failed when it was worked out: depths that alternate
  hid the mage wholly behind the bear, so depth runs one way (nearer the camera the further out); and the lens is the
  mock's 44, not 58.
- In the test fight every unit is whole and the hero stands 193 px tall at 1080p (160 before), the archer 166 (105),
  the trork 234 (125). **A line with long beasts in it is seen from further away**: a mage with a bear, a wolf and an
  owl against four is 1.52 times as far and the mage is 136 px, less than before. Two ranks under a higher eye would
  mend that at the cost of the sky; not built, Angel's call.
- Also in 0.1.6: the fallen hero's pose is played again when the slot changes (`Battle.keepDown`); ice flies the
  game's charged ice shot (`Ability_ChargedShot_Bolt`); `/rpg stage`, `/rpg stage set`, `/rpg stage save`,
  `/rpg look <key> <name>`, `/rpg check 6 fall`; check 9 seen from the side at the fight's lens; the enemies' docked
  plates moved to the top right corner; a jolt scaled to the lens (0.36 at 44).
- 0.1.7: a fight, a check or the stage that throws while it starts leaves nothing behind.
- Not done of the prompt: the pictures from the game; a floor laid by the fight (the guard refuses instead); the
  hour; a check of the eye's line of sight.

**Numbers**
- `mvn -q test`: 148 tests (132 before): `LookTest` 4, `StageTest` 8 (three cases of cover worked by hand; 240
  formations of one to four against one to five in which nobody stands in or covers anybody from the nearest, the
  fitted and the farthest eye; 2,280 stances in which neither the target nor the attacker is covered), `StageDataTest`
  4 (the file ships the tests' numbers; every unit of the rules has a box; six fights the rules can make stand clear).
- Boots on the PC's VM, each a validation boot (exit 124, no FAIL) and a full boot on a copy of RPGTEST (exit 0):
  0.1.5-b, 0.1.6-a, 0.1.7-a. `FragmentRPG-0.1.5-a.jar` is an earlier package that was sent again under the same name
  by mistake of mine (a staged file overwritten in place goes out stale): not installed, his to delete.
- The game's update: launcher 2026.12.03-bbec887 and Java runtime 27.0.1.1_4; the game is still 0.7.7 build 39, so
  nothing was rebuilt. The boots ran on Java 25: fetching a Java 27 runtime into the VM was refused without his word.

**In his game and on his PC**
- Installed: `UserData/Mods/FragmentRPG-0.1.7.jar` (put in on Dec 4 with the world closed and the game at its menu).
  0.1.4, 0.1.5 and 0.1.6 are in `FragmentDev/old_versions`; 0.1.5 is the last build seen working in the game.
- RPGTEST: its weather was set to `Zone1_Sunny` on Nov 30 (it rained) and `/weather reset` was not run. His character
  stands two blocks back from where it was. The hour he sees is the world's own again (`/rpg check 14 off`).
- One clip of mine in `Videos\Captures` (2026-11-30 20-49-40, 476 MB) and frames in `UserData/FragmentDev/p3study/p30`.
  His to delete.
- His settings were looked at and not changed (Field of View 96; Shadow Quality High, Shading Medium, Bloom High).

**Open**
- **His eyes, or mine, on 0.1.7 in the game**: `/rpg stage`, then a fight. Everything of P3.1 rests on tests until then.
- In that look: does the hero stay down when a key is pressed; does the new ice bolt read as ice; does a melee
  attacker stand as the maths says and the line make way; the plates' new corner; a hero's fall by `/rpg check 6 fall`.
- The hour for the fight, picked on the stage. Beast lines: one echelon as built, or two ranks under a higher eye.
- A boot on Java 27, if he allows the runtime to be fetched into the VM.
- P3.2's other half (plates over the units, check 12) now has its lens.

## 2026-12-04, 11:50 to 13:30 Central: 0.1.7 seen in the game, 0.1.8 and 0.1.9 built on what it showed and seen, pixelfx (Fable 5.2)

Angel: "go ahead take control", "World already opened"; later, with a link and two screenshots of tool lists: "Would
these help? If you think so research them and do whatever with them they seem good ... https://github.com/patch-gg/pixelfx".

**What happened**
- **0.1.7 was looked at in his game** by computer control: the stage (`/rpg stage test`, `solo`, `coop`, `boss`), the
  same stage at three hours, check 9 on four ice candidates, and a whole fight (seed 4159369784, lost in 4 rounds,
  133 s), then one more Frost Bolt with other effects. Tech notes, "P3.1 seen in the game", has all of it. In short:
  the side-on stage, the fitted camera, the interface's places, the melee stance and the hero staying down all work
  as built; the plugin runs on the game's Java 27; the hour changes the picture's colour and gives no long shadows.
- **Four faults found, all mended in 0.1.8**: a bolt flew through the bear; ice still landed lime; the fallen hero's
  head lay at the picture's edge; the formation stood left of the picture's middle.
- **0.1.8** (by Fable): `Stage.path` and `Stage.Path` (a bolt's way round whoever stands between, flown at one speed
  and turned along its curve); `Stage.fit` centres what shows (`centre`); `Stage.lying`, `Lineup.shot`,
  `Battle.reframe` (the overview fitted again when one of the party falls or stands); the pack's first particle
  assets (`tools/fx_rpg.py`): `Rpg_Frost_Hit` and `Rpg_Chill`, systems of our own that list only the solid layers of
  the game's ice effects, named by `look.json`; `/rpg check 9 <name> feet` plays an effect at the wolf's feet.
- **Why ice read green is now known layer by layer** (tech notes, "Our own particles"): each of the game's ice
  effects carries one see-through white layer (`BlendAdd`) that adds itself to the lawn behind it. The game's own
  particle art was read too: small hard-edged sprites, most of them 64 to 128 px, and 59 spawners that play a sheet
  frame by frame with one particle.
- **pixelfx** (MIT) was read, run and tried: three of its effects were rendered and cut to the game's flipbook layout
  as trials (`Rpg_Trial_FrostBurst`, `Rpg_Trial_IceSpikes`, `Rpg_Trial_Claw`; in no fight, check 9 shows them;
  `NOTICE.md` credits them). The other tools on his list (a skin renderer, a skin merger, a Blender add-on) are
  written up in the tech notes, "The tools Angel pointed at"; none is needed now.
- His stop: at 12:15 he pressed Esc by accident ("keep going, pressed esc on accident"), which stopped a test run and
  this chat's use of his computer; he closed the world at 12:24. So 0.1.8 was built and booted without the game open.
- **At 12:57: "Take control".** 0.1.8 was installed and looked at: the client plays the pack's flipbooks; Frost Bolt
  goes round the bear and lands as ice; the picture is centred; the overview makes room for the fallen hero. A Scale
  of 1 turned out to be 32 px of texture to a block, and the scale given with a spawn works. Two more faults showed:
  a number key was dead at a fight's start when that slot was already in hand (the server set slot 1 and the client
  kept its own), and the bolt was taken away at half its way (the client shows an entity 60 to 130 ms late).
- **0.1.9** mends both (`Hotbars.take` leaves the slot alone and the bar raises the client's; `Input` asks for a key
  before a click on an inherited Guard, potion or Signature; `EffectCue.SHOWN_LATE` keeps an arrived bolt 180 ms) and
  sizes the trial flipbooks by what was seen (Scale = 32 over the px a block; the measuring system is gone). Installed
  and seen: the fight opened on Frost Bolt (slot 3 was in hand), a click cast it, and the bolt reached the wolf; the
  three trials play at the right size (`/rpg check 9 Rpg_Trial_IceSpikes feet` stands on the ground).

**Numbers**
- `mvn -q test`: 155 tests (148 before). New: `StageTest` a bolt passes whoever stands between (2,328 ways in 150
  random formations, none through anybody), a bolt flies at one speed along a curve, the overview makes room for a
  fallen hero, and the fitted shot stands the units in the picture's middle (240 formations, within 3 px);
  `StageDataTest` in the six fights the rules can make every bolt has a clear way (156 ways: 127 straight, 29 swung,
  widest 2.02 blocks, sharpest start 38 degrees, none over heads); `FxAssetsTest` 3 (systems name spawners that
  exist, a flipbook plays its frames in order from a sheet that holds them, `look.json` names no system the pack
  lacks and no trial).
- The eye stands nearer now that the picture is centred: test fight 1.02 times back (1.06), solo 1.46 (1.52), coop
  1.00 (1.04), boss 1.30 (1.32), eight wolves 1.84 (1.98).
- Boots of `FragmentRPG-0.1.8-a.jar` (sha256 5426e645...) in the PC's VM: validation exit 124, no FAIL, no "Unused
  key(s)" for any `Rpg_` file; full boot on a copy of RPGTEST exit 0, the plugin enabled and shut down cleanly.
  The same two boots for `FragmentRPG-0.1.9-a.jar` (sha256 15bfb2d5...), with the same results. 0.1.9 has 155 tests
  as well (the pack has five systems now, not six).
- A mistake of mine on the way: the first centring stepped freely and, on the widest formation, threw the aim 784
  blocks off; the cover test then ran for five minutes on pictures a hundred thousand pixels wide. A step is now a
  block at the most.

**In his game and on his PC**
- Installed: **`UserData/Mods/FragmentRPG-0.1.9.jar`** (13:12, with the world closed and the game at its menu), and
  a fight and the trials were played on it. 0.1.7 and 0.1.8 are in `FragmentDev/old_versions`.
- RPGTEST: left open, nothing running. `/weather reset` was run at 13:17 ("Reset forced weather to default"), so the
  sunny weather forced on Nov 30 is gone. For the look I held noon for myself with `/rpg check 14 12`; that ended
  with the session it was set in.
- Four clips of mine of today in `Videos\Captures` (2026-12-04 11-55-11, 641 MB; 12-03-38, 79 MB; 12-59-12, 666 MB;
  13-15-22, 257 MB); with those of Nov 29 and 30 there are nine, 3.6 GB in all. Frames in
  `UserData/FragmentDev/p3study/p31` and `p33` (two more in `p32`). All his to delete. `FragmentDev` also has the
  0.1.5 to 0.1.9 jars.
- Computer control: granted again at 12:57 for a day (the game, its launcher, the Game Bar and its widgets, File
  Explorer for clicks); released at 13:18.

**Angel on the trials (13:25, from the frames)**: "i kind of only like the ice impact and claw swipe, the ice spikes
really dont match with 2dness with the 3dness, I do really like the effects though the particles are better more
clear not dull ... only thing would be maybe changing it to 3D? What do you think". Claude's answer: his eye is
right, and the rule it gives is by what a thing is, not 2D or 3D for all. Light and motion (an impact, a slash, a
flash, sparks) stay flipbooks that face the camera; a thing with a body that stands on the ground (spikes, a pillar,
a wall) is built in blocks as a model of ours that rises and breaks, with 2D shards over it; a mark on the ground
lies flat on it. The game's own spikes pass because they are eight to ten small sprites set at different depths,
not one card. Offered: the ice spikes again as a block model, beside the flat one in check 9. An animated model of
ours as a prop is untried in this plugin (the bolt's carrier is a model that is only moved), so it is a check first.

**Open**
- **His word on the 3D spikes trial**, and then his call on the effects as a whole: flipbooks for light and motion
  (he likes the impact and the claw), block models for what stands on the ground.
- The hit shows one frame before the bolt is seen to arrive: closing that is a timing (P3.3, the Motion tab first).
- Chill's lingering mark is faint; Strike's landing (`Magic_Hit`) reads green as ice did.
- The hour: none chosen; long shadows are not to be had by the clock. Beast lines: one echelon, or two ranks.
- The Ghoul's look on the boss stage; idle poses wider than the boxes.
- P3.2's other half (plates over the units, check 12).

## 2026-12-04, 13:30 to 18:15 Central: the ice spikes in blocks (0.1.10 to 0.1.13, each seen in the game)

Angel's "Alright" (13:30, and again at 16:34) to the offer above. Built by Fable.

**The prop, as first built for 0.1.10** (`design/render/prop3.py`, on `blocky.py`, `sculpt.py` and `mat3.py`): a crown of twelve crystals round
the target, five tall ones behind it (1.2 to 2.0 blocks, leaning outward), five short ones in front (0.4 to 0.8),
one at each end; each a stepped spire of two to four blocks with a block stood on a corner for its point; 69 nodes,
one 512 px texture. Three tries on the shape: a foot a fifth as wide as the crystal is tall read as a row of
pencils, three wide steps as a wedding cake; three tenths and up to four steps is the one kept. Painted in two
tones a crystal (faces toward the light pale cyan going white at the tip, faces away a full blue), planes inside the
ice as bands of value, a lit rim; the ramp is the one the ice flipbooks were cut in. Its rest pose is under the
ground, every crystal sunk by its own height, so a prop that has just been stood shows nothing.

**Its one clip, Erupt** (126 frames, 2.1 s, in 0.1.10; the table below has what changed): the crystals punch up from the middle outward, each out in 4 frames
and 12% too far, settled by the 8th; a twinkle runs along the tips at 0.5 s (a second, white frame of each box's
texture, by UV keys); all white at 1.30 s; at 1.40 s it breaks: every block above a crystal's foot flies off on its
own arc and tumbles (gravity a little under twice the world's), the feet sink, ten shards burst out of the middle,
all of it shrinks away as it falls; the last key hides every box and the clip holds it.

**In the pack** (written by `prop3.py export`, never by hand): `assets/Common/Items/FragmentRPG/Props/`
(`Ice_Spikes.blockymodel`, `Ice_Spikes_Glow.blockymodel`: the same with every box fullbright, its texture, and
`Animations/Ice_Spikes/Erupt.blockyanim`), two model assets in `assets/Server/Models` (`Rpg_Trial_Spikes`,
`Rpg_Trial_Spikes_Glow`: that one with a light of its own), and `src/main/resources/rpg/props.json` (clip, 2100 ms,
breaks at 1400 ms, 4.28 by 1.64 by 2.03 blocks, and each beat's dress). Two systems for its beats in
`tools/fx_rpg.py`: `Rpg_Trial_SpikesErupt` (the frost burst flipbook over the target and the game's ring on the
ground) and `Rpg_Trial_SpikesBreak` (the game's flash, sparks and fragments). The fishing project's `validate.py`
and `anim_audit.py` pass it (a copy laid out as they expect).

**The world side**: `world/Prop.java` (props.json read once; `stand` puts a bare display entity of the model on
the floor, turned so its painted side looks at the camera's side of the lane, runs its clip, tells its two beats
and takes it away 250 ms after the clip's end) and **check 16** (`/rpg check 16 [glow] [spawn] [full]`): two held
wolves six blocks apart seen from the side at the fight's lens; under "blocks" the prop, at "flat" the trial
flipbook `Rpg_Trial_IceSpikes` at the same moment; eight times, four seconds apart. `glow` the fullbright prop,
`spawn` the clip put on the entity before it is added (an `ActiveAnimationComponent`), `full` the prop dressed with
its beats' particles and sounds.

**Read from the server jar (0.7.7, javap)**: `AnimationUtils.playAnimation` only sends a `PlayAnimation` packet to
the players who can see the entity, so one sent in the tick an entity is added reaches nobody (hence 150 ms);
`ActiveAnimationComponent` holds a clip name a slot, and `ModelSystems.AnimationEntityTrackerUpdate` sends it to
every client the entity becomes visible to; the slots are Movement, Status, Action, Face, Emote, ServerAction (the
fishing float is played on Status, and so is the prop); `Model.createScaledModel(asset, scale)` exists for a prop
sized to its target later. Read from Assets.zip: 1,569 sound events, among them `SFX_Golem_Frost_Slam_Impact` and
`SFX_Ice_Break` (the two beats' sounds), `SFX_Crystal_Break`, `SFX_Ice_Item_Impact`, `SFX_Golem_Frost_Stomp`.

**Numbers, 0.1.10**: 159 tests (four new in `PropAssetsTest`: every file a prop names is there and its numbers are its
clip's; at rest no box reaches above the ground, half way to its break it stands as tall as props.json says, and
the clip's end hides every box; 255 nodes, 512 px and whole-or-absent texels, every face and its flash frame on the
texture; no data file of a fight names a trial). Validation boot exit 124 with no FAIL and no line of ours; full
boot on a copy of RPGTEST exit 0 ("FragmentRPG 0.1.10"). Staged as `FragmentDev/FragmentRPG-0.1.10-a.jar`
(sha256 c335ed3b...) and **installed** as `Mods/FragmentRPG-0.1.10.jar` at 16:46 with the world closed (its log
ended "Shutdown completed!" at 14:05); 0.1.9 is in `old_versions`.

**Seen in the game the same evening** (control asked for again at 16:50 and given at 17:28; the game stood at
its menu; four recordings, 2480 by 1440; tech notes, "Props"):

| Build | What it changed | What the look showed |
|---|---|---|
| 0.1.10 | the prop as above | the model stands, its clip plays from its first frame by both routes, the break flies; the flat picture showed 100 ms before the first block (the clip's own lead-in); by night the prop's lamp lit the ground 150 ms before anything rose and 250 ms after everything was gone |
| 0.1.11 | the nearest crystals start with the clip; the clip is on the prop when it is added (the default; `packet` for the other way); a shorter flash (1.33 s); taken away 100 ms after the clip; **frost on the ground** that stays 0.7 s after the blocks are gone (clip 168 frames, 2.8 s) | burst and ice come together; the frost grounds the crown and is what is left; fullbright and pale it is a white bar on the ground by night |
| 0.1.12 | the frost flat-shaded in the glowing model; the game's ring dropped from the eruption (not seen under the crystals) | by night the frost is a black patch on ground the lamp lights all round it: a model takes the world's light, not its own lamp's |
| 0.1.13 | two paintings of the frost: the pale one for the prop the world lights, a deeper one, fullbright, for the prop that makes its own light | by day and by night the frost glows softly under the glowing crown and after it; **this is the build installed** |

What the look says for the question he asked: in blocks the spikes stand in the world (they are in front of and
behind the wolf, they hide its legs and it hides them, and by night they light it and the ground), where the flat
picture is a card at its feet that lights nothing. The glowing prop is the stronger of the two by night and the
louder by day (the client's bloom gives it a halo; its white flash is a blaze); the plain one is the calmer by day
and dark by night. Fable's pick for a spell: the glowing one. His to say.

**Numbers, all four**: 159 tests at every build. Each build had its validation boot (exit 124, no FAIL, no line of ours) and
its full boot on a copy of RPGTEST (exit 0) before it was installed. Installed: **`Mods/FragmentRPG-0.1.13.jar`**
(sha256 54352f08...), 0.1.9 to 0.1.12 in `FragmentDev/old_versions`; staged jars `FragmentRPG-0.1.10-a` to
`0.1.13-a` in `FragmentDev`.

**His PC, as left**: the game at its menu with the world closed, as it was found (RPGTEST's log ends "Shutdown
completed!" at 17:58). The world's weather was set to `Zone1_Sunny` for two recordings and reset each time ("Reset
forced weather to default"); the hour was held for me alone and given back. Four clips of mine of this evening in
`Videos\Captures` (17-26-35, 348 MB; 17-40-44, 168 MB; 17-46-57, 290 MB; 17-56-45, 171 MB): with the earlier ones,
thirteen and 4.6 GB, his to delete. Frames in `FragmentDev/p3study/p34`. A OneDrive notice ("storage limit
exceeded") stood on his desktop when control came back; it is his and was not touched (the clips are in his local
Videos folder, not in OneDrive). Computer control released at 17:58.

**Sent to Angel**: `ice_spikes_blocks_vs_flat.jpg` (the two side by side by day, and the block one's six beats) and
`ice_spikes_own_light.jpg` (the glowing one by day and by night).

**Open**
- **His word on the block spikes**, and which of the two: lit as the world is lit, or making its own light.
- Then his call on the effects as a whole: flipbooks for light and motion (he likes the impact and the claw), a
  model in blocks for what stands on the ground, a mark that lies flat for the ground. If he takes it, it goes into
  the P3 tab as a rule and the Motion tab gets a PROP cue; the P3 tab is not changed until then.
- A prop sized to its target, and a prop in a fight's cue list (tech notes, "Props", not known yet).
- The glowing prop's flash is a blaze by day: a softer second frame for it if he finds it too much.
- The sounds of the two beats are picked by name, not by ear.
- From before: the hit shows one frame before the bolt is seen to arrive (P3.3); Chill's lingering mark is faint and
  Strike's landing reads green; the hour and the beast lines; the Ghoul's look; idle poses wider than the boxes;
  P3.2's other half (plates over the units, check 12).

**Angel on the block spikes (18:08)**: "Its really good makes me think if we could improve the 'flats'". Fable's
answer: yes, and the frames say where. The blocks beat the flat effects in four things: they glow, they light the
ground and the creature, they stand in front of and behind it, and they leave something. A flat effect played as
particles can have none of the first two (read the same evening in all 3,354 particle files of the game: a spawner
has no key for light, glow or bloom; tech notes, "What a particle cannot do"). Proposed: the two flats he likes
(the ice impact, the claw swipe) again with the same drawings laid on quads in a prop, so they get the halo and a
lamp; in two layers, one in front of the target and one behind; with a few block shards and sparks that fly and
land; and a mark left for half a second. Then both ways side by side in a check, as the spikes were. Not started:
it needs a build in his game and control of it again, so it waits on his go-ahead.


## 2026-12-04, 18:15 to 19:45 Central: the ice impact and the claw swipe as props (0.1.14 to 0.1.16, each seen in the game)

Angel's "Yea go ahead" (18:14) to the offer above. Built by Fable.

**What was built** (`design/render/prop3.py`, its second half; tech notes, "Flats as props"): the two flats he
likes, again, as props. The same drawings (the pack's flipbook frames, cut at half alpha) on quads in a model of
ours: two strips of frames in front of the target, a star of light behind it, seven blocks of ice or six sparks
that fly and land, every shape fullbright, and a lamp. `Rpg_Trial_Impact` (11 nodes, a 50-frame clip, 833 ms) and
`Rpg_Trial_Slash` (10 nodes, 56 frames, 933 ms), one 512 px texture each; both trials, in no fight. **Check 17**
(`/rpg check 17 [slash] [packet | dark | a lamp]`): the two wolves of check 16; at "new" the prop, at "old" the
same drawings as the trial particles (`Rpg_Trial_FrostBurst`, `Rpg_Trial_Claw`), started in the same tick; ten
times, three seconds apart.

**Three builds, each seen and recorded** (by day and by night; 2480 by 1440, 30 frames a second)

| Build | What it changed | What the look showed |
|---|---|---|
| 0.1.14 | the two props as first built: a light in each model asset (`#8cf` radius 4, `#fc8` radius 3), the flash at twice a texel | the strips play in order, the drawings glow (the bloom's halo), the flash is behind the wolf, the blocks fly and land. Wrong: each drawing rose out of the lawn for its first 0.2 s, and by night the light was a floodlight on for the prop's whole second |
| 0.1.15 | `"BlendingDuration": 0` on the flats' animations; the lamp the server's: a `DynamicLight` on the prop, set in steps (`props.json` `lamp`) and taken off before the clip ends; a lamp can be tried as one word of check 17 | every piece in its place from its first frame, in the same video frame as the particle beside it; the lamp flares with the hit and is out in under half a second. Wrong: the flash, now where it belongs, was 3.4 and 2.6 blocks across, a blaze |
| 0.1.16 | the flash at 1.3 and 1.25 of a texel (2.2 and 1.6 blocks across); the claw's held six frames | the flash is a little larger than the wolf; **this is the build installed** |

**Why** (read the same evening; tech notes have the classes): an animation of a model asset is blended in from the
rest pose over 0.2 s unless it says otherwise (`ModelAsset.Animation`, 0.7.7), and a flat prop's rest pose is under
the floor. A light in a model asset is on for as long as the entity is there; a `DynamicLight` (a dropped torch's
component) is the server's to change every tick. A light's colour is three levels of 0 to 15; with much green in it
a lawn is daylight green, so the lamps have little: the impact `#39f` to `#023` in four steps and out at 417 ms,
the claw `#f83` to `#410` and out at 533 ms, radius 3 and 2. The ice spikes are blended the same way (their 4-frame
rise is 0.2 s in the game); their assets are as Angel saw them.

**What the look says**: beside today's particles the new versions are larger, glow, have a flash behind the target
and the target between two layers, throw blocks that land, and by night light the wolf and the ground for the
length of the hit, where the particles light nothing. The drawings' crispness is kept (they are the same frames).
What is his to judge: whether the lamp is too strong (by night a hit lights the stage for a fifth of a second),
the star behind a claw swipe, and whether the larger size is right.

**Numbers**: 161 tests (two new in `PropAssetsTest`: a lamp is lit with the clip's first frame, only dies down,
has little green, a radius of 1 to 6, is out before the drawing ends, and its prop has no light in its model asset;
a flat prop's animation has no blending; a lamp reads from one word of a command). Each build had its validation
boot (exit 124, no FAIL, no line of ours) and its full boot on a copy of RPGTEST (exit 0, "FragmentRPG 0.1.1x")
before it was installed. The fishing project's `validate.py` and `anim_audit.py` pass both models. Installed:
**`Mods/FragmentRPG-0.1.16.jar`** (sha256 a1ecc368b1be5170...); 0.1.13 to 0.1.15 in `FragmentDev/old_versions`
(sixteen of ours there); staged `FragmentRPG-0.1.14-a` (d9ff54be...), `0.1.15-a` (a847921d...) and `0.1.16-a` in
`FragmentDev`.

**His PC, as left**: the game at its menu with the world closed (RPGTEST's log ends "Shutdown completed!" at
19:23). The weather was set to `Zone1_Sunny` for each recording and reset each time, the hour held for me alone
and given back. Three clips of this task in `Videos\Captures` (18-24-55, 255 MB; 19-13-47, 175 MB; 19-21-45,
181 MB): with the earlier ones sixteen and 4.9 GB, his to delete. Frames in `FragmentDev/p3study/p34` (92 MB).
Control had lapsed between the first look and the second: asked for again at 18:40, given at 19:06; a Game Bar
widget then stood in front of the game and needed a grant of its own (19:12). **A mistake of mine in between**: to
bring the game forward I opened it by name, which started a second copy of the client; it stopped at
"Authentication credentials required. The game must be launched through the official launcher." I closed that
message; the running game was untouched. Never again: tech notes and CLAUDE.md say so. Control released at 19:25.

**Sent to Angel**: `ice_impact_new_vs_old.jpg` and `claw_swipe_new_vs_old.jpg` (each: both wolves in one frame at
three moments by day and three by night, and the new one close by day and by night).

**Open**
- **His word on the two**, and with it the question from before: are P3's effects made this way (flats as props
  where they should glow and light, particles where they should not; a model in blocks for what stands on the
  ground; a mark that lies flat). If he takes it, the P3 tab gets the rule and the Motion tab a PROP cue; neither is
  changed until then.
- The lamp's strength and the calm version: a prop with no lamp (`dark`) or a dimmer one, part of the PROP cue.
- A prop sized to its target: a hit on a bear needs a larger drawing than a hit on a wolf.
- The spikes without blending (a 4-frame eruption, as their clip was drawn): a look in check 16 before it is changed.
- A sound named in the model asset's animation (`SoundEventId`), so that it starts with the clip at the client: read,
  untried.
- What a light's `Radius` does at the client.
- From before: which of the two spikes; the glowing spikes' flash by day; sounds picked by name; the hit one frame
  before the bolt (P3.3); Chill's mark and Strike's green; the hour and the beast lines; the Ghoul's look; idle
  poses wider than the boxes; P3.2's other half (plates over the units, check 12).

## 2026-12-04, 19:34 to 19:45 Central: Angel takes the two flats as props; hit effects are made this way

**His word** (19:34), to "Do these two pass, and should hit effects be made this way from here on?": "Yes seems
good". With his "really good" on the block spikes (18:08) that settles the row the P3 tab kept open since Nov 30
(an effect's art).

**In the design doc** (the original; the three copies in `docs/design` patched to match, nothing else in them
touched):
- Main tab, Decisions (rev 336): a new row, **Effects, Decided**: what has a body and stands on the ground is built
  in blocks, and a hit's effect is a model too (its drawings on quads so that they glow and light the target and
  the ground, a flash behind the target, blocks that fly and land). The opening line counts 29 calls.
- P3 tab (rev 31): **rule 9**, "A hit glows and lights, and what has a body stands in blocks"; the open row "An
  effect's art" now says Decided, with what is still open (which of the two block spikes) and one proposal (the
  calm version of a hit has no light).
- Motion tab (rev 38): one more building block (drawings on quads in a prop, with a light the server sets in
  steps) and three lessons (a particle neither glows nor lights; a light in a model's file is on for the model's
  whole life; a clip is blended in over 0.2 s unless its file says 0).

**No code changed.** 161 tests. `Mods/FragmentRPG-0.1.16.jar` is what his game has.

**What follows from it** (not started; it needs a build in his game, so it waits on his go-ahead):
- The two props leave their trial names and enter the real fight: Frost Bolt's landing is the ice impact, the
  bear's Maul and the wolf's Bite land as the claw swipe. No new cue is needed: an EFFECT cue's "land" role already
  names a system through `look.json` or `actions.json`, and `EffectCue` can stand a prop where that name is one.
  The claw belongs to a creature's move, not to an element (the Trork's plain attack is Bite in the rules and Chop
  on the screen), so it is named by unit and move, as `look.json` `names` is.
- A prop sized to what it hits (`Model.createScaledModel`, untried; a unit's chest is 0.62 of its box, as the
  0.9 and 1.1 blocks `EffectCue.chest` uses today), a prop taken away when a fight is stopped, and the calm
  setting's prop with no lamp.
- Then the hits that have no drawing yet: a fire burst (Fireball), a blade's slash (Chop), an arrow's hit (Shot), an
  arcane hit (Strike). pixelfx has the kinds; each is drawn, cut and looked at in check 17 before a move names it.

**Open**
- His go-ahead for that build, and his pick between the two block spikes.
- From before: the calm version (proposed: no light); a sound named in a model asset's animation; what a light's
  `Radius` does; the spikes without blending; the glowing spikes' flash by day; sounds picked by name; the hit one
  frame before the bolt (P3.3); Chill's mark and Strike's green; the hour and the beast lines; the Ghoul's look;
  idle poses wider than the boxes; P3.2's other half (plates over the units, check 12).

## 2026-12-04, 21:03 to 21:20 Central: four more Grimwilds pictures, and whether its classes and boons fit ours

Angel, to the question whether to go ahead with the two props in the real fight: "Before that; Here's some more
pictures from grimwilds, let me what you think and if I would be a nice system we can do like it that works with
ours". So the go-ahead for that build is **not given yet**.

**The pictures** (his, in the chat; never in the repository): three "Choose your class" cards (Mistwalker, Warrior,
Soulwarden) and "The Reliquary". A class card shows a role, a weapon and one or two attributes; two lines that
state how the class wins; a class level with an experience bar ("Next level: +1 skill tree point"); six or seven
skills, numbered as keys, with a mana cost on each (the first free); passives, the first of them the class's own
loop (a Mist built by dodging and spent each turn, Grit from damage taken, chains laid by bound dead), others opening
at class level 1 and 3; the class as a figure on a pedestal in its own colour. The Reliquary is a book of cards:
"Boons" and "Dread Relics", a filter by class (Rogue 17 of 25), 93 of 424 found, each card with a rarity, three
ranks (+10, +20, +30%), a tag (Bleed), what it leads to (hidden until class level 20), what unlocks it, and a
record (times taken, best rank). Three searches found nothing on the game itself: what is said of it is read from
these screens.

**What I told him** (the reply; nothing of it is in the design doc):
- It lines up with what the main tab already decides: a run's level-up picks (skill, evolution, trait; three
  offered, fourteen a run) are its boons, mastery is its class level, an evolution unlocked by mastery is its
  "leads to". It is milestone 4 (your hero), and it would fill "Spending mastery" of Still to design.
- To take: picks with ranks and tags (a pick that changes a number needs no new animation, so the pool can grow
  without content running ahead of its look); one loop a class, said in a line and shown as a meter; the book
  (the fishing project's Fishdex is the pattern); the class card as the mastery screen at the camp's banner.
- Not to take: every skill from the start (ours grows from one skill to a kit in a run: his decision), 424 cards
  (about 12 a class to begin, each through the simulator), a bonus for smaller parties (our four seats are always
  filled), its names, numbers and line-art look.
- Further than it: the party is his to command, so a pick can tie the hero to a creature, and creatures get pages.
- Cautions: with three offers and fourteen picks a third rank is rare unless offers lean to the tags held (the
  simulator's question); it is after the finished fight, though the paper side needs no game.

**Open**: his word on which comes first, a proposal in the design doc or the fight's effects (which is also the
go-ahead for that build). No code, no doc and no file of his PC changed. 161 tests; 0.1.16 installed.

## 2026-12-04, 22:00 Central: the order is mine, and what I think of a workflow

Angel: "What ever you think is best. Question for me is what do you think about using a workflow?"

- **The order**: the fight's effects first (the two props in the real fight; his "whatever you think is best"
  answers a question that named it as a new build in his game, so it is his go-ahead for that build), then the
  proposal for classes and picks in the design doc. Reason: his own decision that one fight is finished before the
  game grows wider, and the proposal needs no PC, so it can be written while his PC is off.
- **A workflow**: he means Claude Code's dynamic workflows (read that evening in its docs: a script, written by
  Claude, that runs many subagents in the background; nothing can be asked of the user mid-run; a run uses much
  more usage than a session; it is started in Claude Code's terminal, desktop app or an IDE, and a run that worked
  can be saved as a command in `.claude/workflows/`). What I told him: not for P3's fight, which is one game, one
  screen and a step at a time, each waiting on a look and on his word; yes for wide work that a machine can check:
  the pick pool against the simulator (milestone 4), the creature catalog (milestone 5), research (its bundled
  `/deep-research`); perhaps several independent drafts of a design with a critic. This chat has no workflow tool.
  Offered: when the pick pool comes, a brief for such a workflow, tried on one class first for its cost.

No code changed. 161 tests; 0.1.16 installed.

## 2026-12-04, 22:05 to 22:30 Central: the two hits in the real fight (0.1.17: built and tested, not booted, not in the game)

At his "What ever you think is best" the fight's effects came first. **His PC was not connected** (the bridge said
so at 22:20), so this entry is code and tests only: no validation boot, no full boot, nothing staged, nothing
installed, nothing seen. `Mods/FragmentRPG-0.1.16.jar` is still what his game has.

**What changed**
- The two flat props have their own names: `Rpg_Prop_Ice_Impact` (model `Ice_Impact`) and `Rpg_Prop_Claw_Swipe`
  (`Claw_Swipe`). Their models, textures and clips are the bytes of 0.1.16 (sha256 compared, six files). The
  blocks' random numbers had been drawn from the length of the old names; they are seeds in `FLATS` now.
- `look.json`: `effects.land.ice` is the ice impact; a new table `lands` (unit, the rules' name of the move, what it
  lands as) gives a wolf's Bite, Strike and Rend and a bear's Strike and Maul the claw swipe. He was told "the
  bear's Maul and the wolf's Bite"; the same two creatures' other blows went in with them, and that is said to him.
- A hit knows whose blow it is: `Beat.move` (the action's name in the rules), `Segment.action(at)`,
  `Battle.action(cue)`, `Look.landing(asset, action, element)`. No cue changed.
- A prop is fitted to what it hits: `Stage.hit` (scale: the unit's height over the 1.76 of the wolf the prop was
  drawn for, between 0.5 and 1.4; out: nearer the camera by what a wide unit would swallow), `stage.json` "hit",
  `props.json` `fits` and `front`, `Prop.stand(..., scale, ...)` with `Model.createScaledModel` (0.7.7, javap: any
  scale above 0, no clamp to the asset's MinScale and MaxScale).
- `Runner.drop()`: a stopped fight takes its props and a bolt on its way out of the world.
- With motion reduced a hit's prop has no lamp (a proposal; P3 tab, Open).
- Check 17: the new names, a creature's name as a word (`/rpg check 17 slash bear` fits the prop to a bear), up to
  three words after the number.
- `python3 prop3.py fit`: both hits on block figures the size of a wolf, a bear, the hero and a Trork Warrior, by
  the same formula (`out/p3/prop_fit.png`): a proof of the arithmetic.

**Numbers**
- 167 tests (161 before): `LandingTest` (112 fights of the rules: 6,212 hits, every one inside an action that names
  its move; 715 claw swipes: a bear's Maul 172 and Strike 59, a wolf's Rend 293, Strike 131 and Bite 60; 281 ice
  impacts: Frost Bolt 244, Hex 37), two in `StageTest` (the fit by hand; every size of unit), one each in
  `LookTest`, `PropAssetsTest` and `StageDataTest`; `StagePlayerTest` and `FxAssetsTest` hold more than before.
- The fit at scale 1: wolf 1.00 (0.07 toward the camera), bear 1.23 (0.31), the hero 1.07 (0), archer 1.06 (0),
  Trork Warrior 1.31 (0.28), brute 1.40 (0.44), owl 0.52 (0.28). The prop's middle is at 51% of each unit's height.
- `target/FragmentRPG-0.1.17.jar`: 5,548,673 bytes, sha256 779abeb41b3594b2...; a copy waits as
  `/mnt/user-data/outputs/build/FragmentRPG-0.1.17-a.jar` to be staged. A later build of 0.1.17 has another hash:
  compare before staging, and stage under a new name.

**Open**
- Everything the game has to show: the boots; a scaled prop's clip (`/rpg check 17 bear` first); the claw's marks
  on a narrow unit; the middle at an upright unit's waist; a bright hit a frame before its bolt; several props at
  once; a claw that sounds like a mace. Tech notes, "Hits as props in the fight", has the list.
- Angel's: the calm version (no lamp, proposed); whether a wolf's and a bear's every blow should be claws.

## 2026-12-04, 22:30 to 22:50 Central: the classes-and-picks proposal is in the design doc

The second half of what he left to me at 22:00; it needs no PC. Nothing of it is decided and nothing is built.

**In the design doc** (the original; `docs/design/main.md` and `p3-plan.md` are patched to match, copied Dec 4)
- Main tab, a new section after Progression: "Classes and picks: a proposal". What his four Grimwilds pictures
  show beside what we have and what would change (eight rows); one small meter a class (first drafts under working
  names: the mage's Weave, the warrior's Momentum; mana stays the only resource); a trait in three ranks, a tag on
  every pick, offers that lean toward the tags held, a pick that leads to another; mastery counted in levels, with
  a point a level to spend and a class card at the class's banner; a book at the campfire with a record of each
  pick; what is not taken (every skill from the start, its size, a bonus for a small party, its names, numbers,
  words and look); and what has to be true before any of it is built (the rules model first; a pick never or
  always taken is cut; a meter read in one glance; no pick without its picture).
- Decisions so far: three rows marked Proposed (Class mechanics, Pick ranks and tags, Class card and book); the
  intro counts five proposals now.
- Still to design: Spending mastery and Harder tiers point at the proposal. Open questions: four new ones.
- P3 tab: P3.3's row says the impact burst came first (0.1.17, not yet seen); Open, for Angel has two new rows: a
  hit on the calm setting (no lamp, proposed) and whose blows are claws (every blow of a wolf and a bear).

**Numbers the proposal uses**: fourteen picks a run and a bar of Strike and five skills (both the main tab's), so
nine picks are left for traits: three at their third rank or nine at their first. Everything else is left to the
simulator; no new number is written down.

**Open**: his word on each of the three rows; the book's name. When he takes any of it, the order is the rules
model (`rules_v0.py`: the pool, ranks, tags, the offer rule, both meters, the simulated player's picks), its
runs, then the Java port. That pool against the simulator is the work a Claude Code workflow would suit, one class
first (the view given to him the same evening).

**Told to him at 22:55** (he was away; the PC did not answer in six tries between 22:20 and 22:55): that 0.1.17 is
built and has not met his game, what lands as what, the two calls that are his to overrule (claws on every blow of
a wolf and a bear; a calm hit lights nothing), what only the game can show, and that the proposal is in the doc with
four questions. One picture went with it, `hit_sizes_block_figures.jpg` (`prop3.py fit`: block figures, a proof of
the sizes and not of the look). Next: his PC on with the game closed, then the prompt in `docs/prompts.md`, "Hits as
props".

## 2026-12-05, 13:30 to 14:20 Central: 0.1.17 in his game, a fault it showed, 0.1.18 installed and seen by day and by night

Angel at 13:30: "alright pc back on go ahead and continue". By Fable, in his game under computer control, with the
Game Bar recording (four clips in `Videos\Captures`; frames cut in the VM into `FragmentDev/p3study/p36`).

**0.1.17** (the jar of Dec 4: 5,548,673 bytes, sha256 779abeb41b3594b2...)
- Validation boot: exit 124, no `FAIL`, no line of ours. Full boot on a copy of RPGTEST: exit 0, the pack loaded,
  the plugin's start line, "Enabled plugin", "Shutdown completed!". Staged as `FragmentRPG-0.1.17-a.jar`, hash
  compared, installed with the world closed (0.1.16 moved to `old_versions`).
- Check 17 on a bear, a Trork Warrior and a Skeleton Archer: a scaled prop's clip is scaled with it (1.18 and 1.15,
  1.40, 1.06).
- A day fight (218.8 s recorded): both hits land in the real fight, on enemies, on the bear and on the hero.
- **The fault**: at the ends of the line a hit was drawn beside its unit. The overview's eye sees the Trork Warrior
  from 37 degrees to the side; a drawing hung 0.90 blocks toward the lane's side then shows 0.54 beside it, and the
  claws missed it altogether.

**0.1.18** (5,552,334 bytes, sha256 9f184cbcbc3f7e0e...): a hit faces the eye
- `Stage.hit(..., feet, eye, ..., lean, ...)`, `Stage.reach`, `Stage.HitPlace`; `Prop.place` and `Prop.yaw`;
  `EffectCue.stand` takes the eye of the shot in use. The prop is turned to the eye, stood on the line from the
  unit's feet to it by the box's reach that way, and shifted by its ink's lean (`props.json` `lean`: claw swipe
  0.22, ice impact 0; `prop3.py ink_lean`). Check 17 fits by its own camera and logs scale, distance and turn.
- 170 tests (three new in `StageTest`, more held in `PropAssetsTest` and `StageDataTest`), run again before the
  commit: none failing.
- Both boots pass. Staged as `FragmentRPG-0.1.18-a.jar`, hash compared, installed as `Mods/FragmentRPG-0.1.18.jar`
  with the world closed (0.1.17 moved to `old_versions`). **His game has 0.1.18.**
- Seen: Frost Bolt and the bear's Maul land on the Trork Warrior (day, 53.8 s). By night (`/rpg check 14 0`) the
  lamp lights the lawn and every unit near the hit; on `/rpg calm on` there is no lamp and the drawing still
  reads (100.6 s). Check 17 on 0.1.18: "at a Bear: scale 1.23, stood 0.63 blocks from its feet, turned 20 degrees";
  "at a Trork Warrior: scale 1.40, stood 0.47 blocks, turned 20 degrees"; both on their targets (92.4 s, with two
  more fights).
- Put back after each session: `/rpg calm off`, `/rpg check 14 off`, `/weather reset`, the game at its main menu,
  the lock released.

**Seen and not mended** (tech notes, "Hits as props, seen in the game", has each)
- A miss on an enemy shows no word (`NumberCue` has a place only for the party's rows).
- The white tint takes the claws' contrast; on an upright unit the hit sits at the waist; an ice hit shows two
  frames before its bolt; a claw sounds like a mace.
- `Runner.drop` is still unseen (two tries: one stop too late, one Maul missed).
- Driving the game: a number key must be held 0.15 s (`hold_key`); a plain press is often lost.

**Sent to Angel** (14:05): `hits_in_the_fight_by_day.jpg`, `hits_by_night_lamp_vs_calm.jpg`,
`hit_on_the_far_unit_before_after.jpg`, `hit_sizes_close_up.jpg` (frames of his game: outside the repository).

**In the design doc** (the original; `docs/design/p3-plan.md` is patched to match): P3 tab, rev 37. P3.3's row says
the two hits were seen on Dec 5, that 0.1.18 turns a hit to the camera, and what is still to mend; the two open rows
of Dec 4 (a hit on the calm setting, whose blows are claws) say what the game showed; two new open rows, both
proposals: a hit's size and height (1.4 at most; raise it to the chest on upright units), and a hit's lamp by night
(the full lamp for a heavy hit and a critical, a smaller one for a light hit).

**His next message, 14:11**: "alight let go over the plans, and get an idea whats next and next". Answered in the
chat with the P3 steps' state and an order: (1) finish one hit on the two we have: a light hit, a heavy hit, a
critical and a kill told apart, with the small faults above; (2) the four hits with no drawing (fire burst, blade
slash, arrow hit, arcane hit), each a trial first; (3) the party's moves, P3.4; (4) the enemies' moves and plates
over the units, P3.5 and P3.2's other half; (5) sound and music, then flow, P3.6 and P3.7. After that two players
in the one fight as a test, then milestone 2. A second lane that needs no PC: classes and picks in the rules model,
once he answers its four questions. One thing in that message was wrong and was taken back in the same turn: the
bar's "Pick a key" on a first turn is the bar sliding up, not a fault (the clip shows the slot raised a quarter
second later).

**Open**
- His: the order above; the size on big units (1.4 at most); the hit at an upright unit's waist; whether a hit's
  lamp should light its neighbours by night; the calm version (no lamp, proposed); claws on every blow of a wolf
  and a bear; his pick between the two block spikes; the proposal's three rows and the book's name.
- Next build, if the order stands: a "miss" for enemies; the weights of a hit (rim then colour, shake, hold,
  layered sound) on the ice impact and the claw swipe; the claws' own sound; the bolt and its hit in step.

## 2026-12-05, 15:04 to 15:40 Central: his four calls, and 0.1.19 (one size, the chest, no lamp, "Miss", a bite as a trial), installed and seen

Angel at 15:04, on the boards of 0.1.18 and the order proposed at 14:15: "alright go ahead, think sizes can be normal
probably just for special enemies would it change. 2. what you think is best, 3. no lamp. think either claws or a
bite would be better no?" By Fable. He was told how each was read before the build (one size, larger only on special
enemies; the hit raised to the chest of upright creatures; no lamp by day or night; a bite for Bite, as a trial).

**Decided** (design doc: main tab rev 342, Effects; P3 tab rev 44, rule 9 and four open rows; Motion tab rev 39; the
copies in `docs/design` patched to match)
- The order of work stands (the entry before this one).
- A hit is one size on every ordinary creature; only special enemies change it.
- A hit has no lamp. Rule 9 now reads "A hit glows, and what has a body stands in blocks".
- A Bite shows a bite, claw moves the claws. The bite waits on his eyes as a trial.
- Left to me: the hit's height. Set at the chest of a creature that stands upright, the flank of a beast.

**0.1.19** (5,609,347 bytes, sha256 99997b0fcb2223db...)
- Size: `Stage.scale` (least 0.5, most 1.0, special 1.4 in `stage.json`); special is the rules' role (MINI, BOSS).
- Height: each flat prop has two higher copies, `_Mid` (1.20 blocks) and `_High` (1.55), with the prop's texture
  and blocks that still fall to the floor; `Stage.level` takes the one nearest the unit's chest or flank
  (`Prop.level`). Six new models and clips for the two hits; the two props of Dec 4 are the same bytes.
- No lamp in `props.json` for a prop of a fight. The lamp code stays for trials and check 17's lamp word.
- "Miss" over an enemy: its nameplate says the word for 0.9 s (`NumberCue.over`).
- The bite: `tools/fx_rpg.py` draws its sixteen drawings itself (`bite_frames`; pixelfx has none);
  `Rpg_Trial_Bite` and its two copies in `prop3.py`; `/rpg check 17 bite [creature]` plays it beside the claws.
- 173 tests, none failing. Validation boot: exit 124, no `FAIL`, no line of ours. Full boot on a copy of RPGTEST:
  exit 0, the pack loaded, "FragmentRPG 0.1.19", "Enabled plugin", "Shutdown completed!". Staged as
  `FragmentRPG-0.1.19-a.jar`, hash compared, installed as `Mods/FragmentRPG-0.1.19.jar` with the world closed
  (0.1.18 moved to `old_versions`). **His game has 0.1.19.**

**Seen in his game** (one clip, 190.4 s; frames in `FragmentDev/p3study/p37`)
- Check 17: "Rpg_Trial_Bite at a Wolf: scale 0.82, its middle 0.74 up" (the game spawned that wolf small);
  "Rpg_Trial_Bite_Mid at a Bear: scale 1.00, its middle 1.20 up"; "Rpg_Prop_Claw_Swipe_High at a Trork Warrior:
  scale 1.00, its middle 1.55 up". The bite reads as a bite; the claws sit on the Trork's chest.
- `/rpg fight 2057603408` (the seed of the fight in which the Maul missed: it missed again, so a seed replays a
  fight to the roll): "Miss" over the wolf; ice and the Maul on the Trork Warrior at one size on its chest; a
  wolf's blows on the bear and across the hero's chest. By night an ice hit lights nothing.
- Put back: `/rpg check 14 off`, the game at its main menu, the lock released. The system-key grant had lapsed and
  was asked for again (granted at once).

**Sent to Angel**: `hits_0_1_19_one_size_at_the_chest.jpg`, `bite_trial_beside_the_claws.jpg`,
`night_hit_lamp_before_and_after.jpg`, and the jar as a file card.

**Open**
- His: the bite (take it for a wolf's Bite, change it, or keep the claws); whether the calm hit keeps its flash; the
  pick between the two block spikes; the proposal's three rows and the book's name.
- Next, the rest of step 1: the weights of a hit (a light hit, a heavy hit, a critical and a kill told apart: rim
  then colour, shake, a hold, layered sound), the claws' own sound, a bolt and its hit in step. Then the four hits
  with no drawing yet.
- Still unseen in the game: `Runner.drop` for a fight stopped mid-hit.

## 2026-12-05, 15:40 to 17:40 Central: the bite taken (0.1.20), and how a hit feels (0.1.21 to 0.1.23: the flash, four weights, a shake that rides a glide), installed and seen

Angel at 15:40, on the boards of 0.1.19: "its good, think thats good enough for the art, lets work on  the next
thing". By Fable. Read as: the bite is taken for a wolf's Bite; the art of a hit is settled for now; next in the
agreed order is the rest of step 1, how a hit feels. His earlier "go ahead" covers the installs of the day.

**Decided** (design doc: main tab rev 343, Effects; P3 tab rev 50, the P3.3 row, two levers and two open rows;
Motion tab rev 47, a new section "A hit by weight" under The bar, the Camera table's jolt; the three copies in
`docs/design` patched to match)
- His: a wolf's Bite is a bite. The art of a hit is good enough for now.
- Proposed and built, waiting on his eyes and ears: a hit in four weights (the Motion tab's table).

**The four builds** (each: tests, a validation boot with exit 124 and no `FAIL`, a full boot on a copy of RPGTEST
with exit 0, staged under a new name, the hash compared, installed with the world closed)

| Build | What | Bytes, sha256 |
|---|---|---|
| 0.1.20 | `Rpg_Trial_Bite` is `Rpg_Prop_Bite`; `look.json` `lands.Wolf.Bite` | 5,609,330, bedcde19f8e7ebcc... |
| 0.1.21 | Trials only: check 18 with four flashes (ModelVFX) and eight shakes (the old jolt, the game's and our own camera shake by packet, a shake in camera updates) | 5,616,382, 6d145b07e1d41c09... |
| 0.1.22 | A hit by weight: `actions.json` `flash` and `weights`, `Actions.Weight`, `StagePlayer.land`; the flash then the colour; `BattleCamera.shake` in beats; `sounds.lands`, `hit-heavy`, `hit-crit`, `hit-kill`; the shove by weight; `flight.lead`; check 18 as the flash's ways and the four weights | 5,621,331, 40560605f810b86b... |
| 0.1.23 | The flash white from its first frame (`AnimationRange` 1 to 1), added with the colour at once; two trial whites; **a shake rides on a glide** (`BattleCamera.shown`, `glide`); check 18 `glide` | 5,622,431, cdf9a902fce43c3d... |

178 tests, none failing (173 before): `BarTest.everyHitHasItsWeight` (every hit of 168 fights: 2945 light, 2423
heavy, 322 critical, 593 kills), `LookTest` (the flash's files, the sound layers, the bolt's lead and a shake's
beats, the client's glide law). **His game has 0.1.23**; 0.1.19 to 0.1.22 are in `old_versions`.

**Seen in his game** (five clips of 16:00 to 17:10; frames in `FragmentDev/p3study/p38`; the tech notes' new
section has the tables)
- The flash: the whole model white for two to three frames, then the colour with no frame of the creature as it
  was between them; on the hero too; a grey silhouette by night. Noise ways break up; a second ModelVFX after the
  first does not show.
- The game's camera shakes by packet (its own at 1 and 4, ours at 1 and 3): the picture does not move.
- The weights under a static camera: thrown 10, 20, 30 and 42 px on a 1440 px picture, with one to four swings.
  The sounds are layered as written: a kill has the most under 200 Hz, a critical the most at 2 to 8 kHz.
- 0.1.22's fight (`/rpg fight 2057603408`, won in 8 rounds): the bolt is at the wolf a frame before the flash; a
  wolf's Bite on the bear is a bite; **and a fault**: at a party's bolt the shake snapped the rest of the camera's
  follow glide in one frame (65 px sideways) and lost its dip. Found by measuring; the first two measurements read
  the interface instead of the world and were wrong (tech notes, "Measuring a fight's camera").
- 0.1.23: check 18 `glide` and the same fight: the glide runs on through the shake and the picture dips.
- Put back each time: `/rpg check 14 off`, the game at its main menu, the lock released. A Game Bar card sat in
  front as an app of its own and had to be granted (Angel approved it within five minutes).

**New in the repository**: `tools/study/camera_motion.py` (the picture's steps frame by frame, off a band clear of
the interface); `assets/Server/Entity/ModelVFX/FragmentRPG` (`Rpg_Flash`, two trials) and their entity effects.

**Sent to Angel**: a progress note at 16:00; the four jars as file cards; `a_hit_in_four_weights.jpg`,
`hit_flash_before_and_after.jpg`, `frost_bolt_in_the_fight.jpg`.

**Open**
- His: whether the four weights feel right (shake too much or too little; the sounds, which Claude cannot hear);
  the full white or the softer one for the flash; whether the calm hit keeps its flash; the pick between the two
  block spikes; the proposal's three rows and the book's name.
- Next: his word on the feel; then a true hit stop to try (`SetTimeDilation` for one player), the hero's answer to
  a hit (it is not shoved), and step 2, the four hits with no drawing yet (a fire burst, a blade's slash, an
  arrow's hit, an arcane hit), each a trial first.
- Still unseen in the game: `Runner.drop` for a fight stopped mid-hit (a third try came too late again).

## 2026-12-05, 22:03 to 23:15 Central: step 1's tail tried (0.1.24) and built (0.1.25): a real stop on a hit, the hero shoved, a fight stopped on a hit, installed and seen

Angel at 22:03, after the report on the four weights: "alright next". By Fable. Read as: the weights are taken for
now, and next is what that report named next ("A real freeze-frame on the hit is untried; that is next, before the
four hits that have no drawing yet"): step 1's tail, then step 2. He was told that reading before anything was
done, and approved the PC's screen again (the afternoon's grants had lapsed: the launcher and the Game Bar, then the
game and the Game Bar's card).

**Decided** (design doc: Motion tab rev 49, "The hold is a real stop" and "The hero is shoved too" under A hit by
weight, and the engine note that said a mod cannot slow the player's game; P3 tab rev 52, the P3.3 row, the levers
and a new open row, "The stop on a hit"; the two copies in `docs/design` patched to match)
- Nothing of his. Proposed and built, waiting on his eyes: the stop's lengths (none, 0.07, 0.10 and 0.13 s by
  weight), and the hero's shove.

**The two builds** (each: tests, a validation boot with exit 124 and no `FAIL`, a full boot on a copy of RPGTEST
with exit 0, staged under a new name, the hash compared, installed with the world closed)

| Build | What | Bytes, sha256 |
|---|---|---|
| 0.1.24 | Trials only: `world/Tempo.java` (time for one player, or for the world); check 18 `stop [world] [still]` (seven ways of stopping or slowing time on a heavy hit, two creatures nose to nose) and `hero` (six ways the player's own character answers a hit); `/rpg stop hit` (the fight stops itself 250 ms after its next hit's picture is stood); a check gives back time and the player's place however it ends | 5,635,985, 79b64023876d1a9b... |
| 0.1.25 | The hold is a real stop: `actions.json` `weights.<weight>.stop` (0, 66, 100, 133 ms) and `stopAfter` 33, `Actions.stop`, the HOLD cue carries it, the TINT lasts as much longer; `HoldCue.Stop`; `BattleCamera`'s own clock (`pause`, `resume`); `Runner.held` and a prop's clip; the hero's knock-back and sidestep by `Battle.place` (a Teleport a tick); a fight's end puts the hero home and time at 1 | 5,638,808, 10cc10938ab96351... |

183 tests, none failing (178 before): `TempoTest`, `BarTest.timeStopsOnAHitWithWeightAndNeverIntoTheNextHit`
(every hit of 168 fights: 2,986 with no stop, 2,423 of 66 ms, 285 of 100, 589 of 133) and
`withMotionReducedTheStopStays`, `LookTest.theCamerasClockStandsStillThroughAStop` and `aStopBeginsATickAfterItsHit`.
**His game has 0.1.25**; 0.1.23 and 0.1.24 are in `old_versions`.

**Seen in his game** (two clips: `Hytale 2026-12-05 22-22-47.mp4`, the trials; `22-56-57.mp4`, a fight on 0.1.25;
frames in `FragmentDev/p3study/p39`; the tech notes' new section has the tables)
- A stop: the packet to the one player holds both creatures, the hit's picture and the camera's glide still for the
  time asked, to the frame (66 ms: two frames; 133: four; 200: five to six); the struck one answers when time runs
  again; the hit's sound plays through; what the server times (the flash) is not stopped. With `world` the server
  stops too and the flash lasts as much longer.
- The hero: a Teleport a tick moves it out and back exactly (0.33 and 0.70 blocks, the hurt clip playing through).
  The game's shove threw it 5.8 to 14.7 blocks where a third of one was meant.
- `/rpg stop hit`: stopped 268 ms after a Frost Bolt's impact was stood, with 4 cues running; the next frame is an
  empty lawn. **`Runner.drop` is seen.**
- 0.1.25's fight (`/rpg fight 2057603408`: Frost Bolt, Maul, Fireball, a Maul that kills the wolf, Fireball, a Maul
  that kills the archer; the hero shot twice and felled): a heavy hit holds two frames, a kill three to four, the
  creature white through it and the bear held mid-swing; the camera is thrown, holds, and swings after the stop
  (a kill: -32, -10, three frames still, then -6, +40, +28, -15, -16, +8, +10); the archer's Shot shoves the hero
  a third of a block and it comes back. No warning of ours in the log.
- Put back each time: `/rpg check 14 off`, the game at its main menu, the lock released.

**New in the repository**: `tools/study/still_frames.py` and `frame_strip.py`; `camera_motion.py` asks ffprobe for
`best_effort_timestamp_time`. Each was run on the two clips in the VM as committed.

**Sent to Angel**: the reading of "alright next" at 22:05; first results at 22:50; the 0.1.24 jar as a file card
(0.1.25 went to the PC by its path, with no card); the film `hit_stop_and_hero_shove_0_1_25.mp4` (22 s: a heavy
hit, a kill and the hero's shove, each twice at full speed and once at a quarter).

**Open**
- His: how the stop feels and whether its lengths are right; whether the blow that wins a fight should fall slowly
  (a quarter speed works: tried); and, still, the full white or the softer flash, the calm hit's flash, the two
  block spikes, the proposal's three rows and the book's name.
- Not seen: a critical's stop in a fight (none fell); a second player in the world; a hero that runs to its target.
- Next: step 2, the four hits with no drawing yet (a fire burst, a blade's slash, an arrow's hit, an arcane hit),
  each a trial first.

(The heading above first gave its end as "2026-12-06, 00:30": that was the cloud workspace's clock, which runs an
hour ahead of Central. The commit was made at 23:13 Central.)

## 2026-12-05, 23:15 to 2026-12-06, 00:35 Central: step 2, the four hits with no drawing yet, as trials (0.1.26), installed and seen

The same "alright next" of 22:03 (the order of Dec 5: step 2 after step 1's tail). By Fable. No new word from
Angel in this stretch but one approval: the Game Bar's Edge piece held the foreground over the game, and a grant
for it waited 14 minutes for him (23:34 to 23:48).

**Decided**: nothing. Four trials wait on his eyes.

**What was made** (tech notes, "Four hits with no drawing yet, as trials")

| Trial | Prop | What it would replace | Hits of the rules' 6,212 |
|---|---|---|---|
| A fire burst | `Rpg_Trial_Fire_Burst` (drawn here) | `Impact_Fire`: a small flame | 477 |
| A blade's slash | `Rpg_Trial_Blade_Slash` (pixelfx's sword slash, in steel) | `Impact_Mace_Basic` on the blows of units that hold a blade | up to 2,011 of its 3,508 |
| An arrow's hit | `Rpg_Trial_Arrow_Hit` (drawn here) | `Impact_Mace_Basic` on the Shot | 107 |
| An arcane hit | `Rpg_Trial_Arcane_Hit` (drawn here) | `Magic_Hit` on the three arcane Strikes | 230 |

- `tools/fx_rpg.py`: `Levels` (a frame as ramp levels: put, disc, ring, ray), `fire_frames`, `arrow_frames`,
  `arcane_frames`, the ramps `BONE` and `ARCANE`, `Trial_Slash` from pixelfx (steel palette, radius 28, warm
  sparks), and a new key, `clip`. Four textures and eight particle files written; the flipbooks of Dec 4 and 5
  came out the same bytes.
- `design/render/prop3.py`: four `FLATS` entries, the ramps `STEEL`, `BONE`, `ARC`, and `PAINTS` (a prop's flying
  blocks by a name). Twelve models with their clips, four textures, twelve model assets; `props.json` only gained
  entries.
- `world/Checks.java`: `TRIALS` (word, prop, element, name); check 17 and check 18 take `fire`, `blade`, `arrow`,
  `arcane`; a trial's check 17 plays what a fight uses today at the far creature.
- `LandingTest` prints what still lands as the game's, by system and move.
  `PropAssetsTest.theTrialsOfTheFourHitsAreFlatPropsReadyToBeTaken` (new). 184 tests, none failing (183 before).
- `tools/study/hit_times.py` (new; run in the VM as committed).

**The build, twice** (each: tests, a validation boot with exit 124 and no `FAIL`, a full boot on a copy of RPGTEST
with exit 0, staged under a new name, the hash compared, installed with the world closed)

| File | What | Bytes, sha256 |
|---|---|---|
| `FragmentRPG-0.1.26-a.jar` | The four trials and their checks | 5,815,638, e3ce3d926a3f8613... |
| `FragmentRPG-0.1.26-b.jar` | The slash again (below), "an arrow's hit" in the check's words | 5,800,546, 7e2d1d0fc2338873... |

**His game has 0.1.26 (the b file)**; 0.1.25 and the a file are in `old_versions`.

**Seen in his game** (five clips, `Hytale 2026-12-05 23-48-41.mp4` to `2026-12-06 00-14-42.mp4`; strips, frames,
the boards' and the film's scripts in `FragmentDev/p3study/p40`)
- Check 17 for each trial on a wolf by day, on a Trork Warrior, a Skeleton Archer, a bear or a zombie, and by
  night; check 18 `weights` with each. 190 props stood, none refused; no warning of ours in the log.
- All four read as what they are from the first frame, by day and by night, at a wolf's flank and at a Trork's
  chest (the `_High` copy at 1.55, the `_Mid` at 1.20). Beside each, what a fight plays today is smaller,
  shorter and says nothing of what struck.
- **The slash was weak in the first build and was built again**: at pixelfx's own radius its crescent was a hair
  across a wolf. At radius 28 the same 12 px of thickness make a fat moon, shown larger. The second build's
  slash is as strong as the claws. On the way `PropAssetsTest` refused a prop that dipped 0.24 blocks under the
  floor (its sparks made its frame too tall), which is what `clip` is for.
- The fire burst hides the middle of a wolf for a quarter of a second: right for a Fireball, perhaps too much
  for a light fire hit. His call.
- Lost once: the night's arcane run, typed while the arrow's check still ran ("A check is running already").
  Played again in the second session.
- Put back each time: `/rpg check 14 off`, the game at its main menu, the world closed, the lock released.

**Sent to Angel**: `four_new_hits_new_vs_today.jpg` (five moments of each by day, beside today's at its fullest),
`four_new_hits_tall_creatures_and_night.jpg`, and the film `four_new_hits_0_1_26.mp4` (67 s: each beside today's,
on a tall creature, by night, and the fire and the slash as whole hits in four weights).

**Docs**: tech notes (the new section); CLAUDE.md (status, the doc table, build and check, computer use);
`docs/prompts.md` (the P3.3 row, and the prompt for what follows his word); `NOTICE.md` (the slash is the fourth
flipbook rendered with pixelfx; which textures a fight plays); the P3 tab (rev 53: the P3.3 row and an open row,
"The four new hits") and its copy. The Motion tab is as it was: no timing changed.

**Open**
- His: whether each of the four is taken, and for the slash which units' blows are a blade's. Still his from
  before: how the stop feels and its lengths, the full white or the softer flash, the calm hit's flash, the two
  block spikes, the proposal's three rows and the book's name.
- Not seen: a trial in a real fight at both ends of the line (it is in no fight); their own sounds.
- Not drawn: earth, wind and light hits (621 of the 6,212), and the support moves, which land as a plain blow
  does (1,079 on `Impact_Mace_Basic`, 380 on `Magic_Hit`).
- Next, once he has answered: the taken ones renamed `Rpg_Prop_` and named in `look.json` (`effects.land.fire`,
  `effects.land.arcane`, `lands` for the Shot and the blades), each seen at both ends of a real fight; then
  P3.4, the party's moves.

## 2026-12-06, 17:02 to 18:30 Central: the four hits in the fight (0.1.27), a hit over the middle of the body, installed and played

His word (17:02): "alright next". Read as: the four trials pass for now, move on; he was told that reading, and
the calls made without him, before anything was built. By Fable. One approval from him in this stretch: computer
use had lapsed (a grant is dropped after two hours without computer use), and the new request waited from 17:12
to 17:34.

**Decided** (his "alright next", as read): the four hits of Dec 6 are props of a fight. Calls made without him,
each his to overrule: the fire burst on every fire hit; the arcane hit on the three arcane Strikes only (mends,
wards and circles keep `Magic_Hit` until they have a look of their own); the arrow's hit on the Shot; the blade's
slash only where the game's own files put a blade in a unit's hand, which is the Trork Warrior and the Trork
Chieftain; one size for every weight, as before.

**What changed** (tech notes, "The four hits in the fight, and a hit over the middle of the body")

- `design/render/prop3.py`: the four `FLATS` entries are `Rpg_Prop_Fire_Burst`, `_Blade_Slash`, `_Arrow_Hit` and
  `_Arcane_Hit`. Their 28 model, texture and clip files are the trials' byte for byte; the old files are gone.
- `look.json`: `effects.land.fire`; `lands` for the Mage, the Healer and the Owl (Strike), the Skeleton Archer
  (Shot), the Trork Warrior (Bite, Heavy Swing) and the Trork Chieftain (Heavy Swing, Sweep, Crush);
  `sounds.lands` for the slash (`SFX_Battleaxe_T2_Impact`) and the arrow (`SFX_Arrow_FullCharge_Hit`), both read
  in Assets.zip 0.7.7 and measured, neither heard.
- `stage/Stage.java`: a hit's line to the eye starts at the middle of the unit's box, not at its feet
  (`middle`, `reachFromMiddle`); with no eye a hit is stood square on to the unit. `world/Prop.java` passes no eye
  of its own making. `prop3.py fit` draws its sheet the same way.
- `world/Checks.java`: `TRIALS` is `DRAWN`; the checks' words are as they were.
- Tests: `PropAssetsTest.theFourHitsOfDecemberSixAreFightPropsAndTheChecksKnowThem` (in place of the trials'
  test), `LandingTest` and `LookTest` for the new landings and sounds, `StageTest` for the new rule (its worked
  cases, the 240 formations, a box even about its feet, no eye). 184 tests, none failing.
- `LandingTest`'s count: 3,055 of the rules' 6,212 hits land as props of ours (996 before): blade 1,245, claws
  655, fire 477, ice 281, arcane 230, arrow 107, bite 60.
- `tools/study/fight_flashes.py`, `frame_whites.py`, `sound_event.py` (new; run in the VM as committed).

**The build, twice** (each: tests, a validation boot with exit 124 and no `FAIL`, a full boot on a copy of RPGTEST
with exit 0, staged under a new name, the hash compared, installed with the world closed)

| File | What | Bytes, sha256 |
|---|---|---|
| `FragmentRPG-0.1.27-a.jar` | The four hits in the fight | 5,800,512, dd54463477e344a4... |
| `FragmentRPG-0.1.27-b.jar` | A hit over the middle of the unit's box | 5,800,647, 0722f123d7eedad6... |

The b file's first full boot ended with exit 6 on the game's own file (a `ZipException` reading a shark's sound
through the mount, and three vanilla assets failing after it). The sounds read with good checksums a moment
later and the same boot passed: the mount, not the build (tech notes).

**His game has 0.1.27 (the b file)**; 0.1.26 and the a file (`FragmentRPG-0.1.27-a-installed.jar`) are in
`old_versions`. The source as committed builds the b file's 550 entries byte for byte.

**Played in his game** (seed 2057603408: the Mage and the Bear against a wolf, a Skeleton Archer and a Trork
Warrior; strips, frames and the scripts in `FragmentDev/p3study/p41` and `p42`)

| Clip | Build | What |
|---|---|---|
| `Hytale 2026-12-06 17-35-32.mp4` | a | A fight by day, lost in round 5 |
| `Hytale 2026-12-06 17-37-51.mp4` | a | A fight by night, stopped in round 3 |
| `Hytale 2026-12-06 17-56-35.mp4` | b | A fight by day, lost in round 5 |
| `Hytale 2026-12-06 17-58-59.mp4` | b | `/rpg check 17 fire warrior` |

- Every prop stood; no warning of ours in the log. Each of the four reads as what it is on the unit it was meant
  for: the fire burst on the Trork Warrior and on the wolf, the arcane circle on the Trork Warrior and the wolf,
  the arrow's splinters and wound on the Mage, the slash across the Bear.
- **The fault the first build showed**: seen from the far end's angle, the fire burst on the Trork Warrior began
  over its shoulder and back. A Trork's body is a third of a block ahead of its feet. The second build stands a
  hit over the middle of the unit's box, and the burst, the arcane circle and the Bear's claws are on its body.
- Not played: a fight by night on the second build (the Game Bar's Edge piece held the foreground again once the
  screen had been given back; its grant was not asked for a second time).
- Put back each time: `/rpg check 14 off`, the game at its main menu, the world closed, the lock released.

**Found, for the party's moves** (P3.4; none is new in 0.1.27)
- A bolt lands before the camera is back from the cast: the unit at the far end is cut by the screen's edge for
  the flash and the first frames of its hit. A bolt also crosses the lane in a fifth of a second.
- The Strike's bolt is the game's lime orb, beside a hit that is violet now.
- A hit's first tenth of a second is white on a white creature: the star of every drawing is inside the flash.

**Sent to Angel**: `four_hits_in_the_fight_0_1_27.jpg` (each of the four in the fight, by day and by night),
`hit_on_the_body_before_and_after.jpg`, `found_for_the_partys_moves.jpg`, and the film
`four_hits_in_the_fight_0_1_27.mp4` (30 s, with the game's sound).

**Docs**: tech notes (the new section); CLAUDE.md (status, the doc table, build and check, computer use);
`docs/prompts.md` (the P3.3 row, the trials' prompt done, P3.4's first slice); `NOTICE.md` (the slash's texture
is a fight's); the P3 tab (rev 58: the P3.3 row, the P3.4 row with what was found for it, the open row of the
four hits, a line in the open row of the hit tint) and its copy. The Motion tab is as it was: no timing changed.

**Open**
- His to overrule: which blows are a blade's, the arcane hit on Strikes only, the fire burst on a light fire hit.
  The two new sounds, which nobody has heard. Still his from before: how the stop feels and its lengths, the full
  white or the softer flash (the white-on-white first frames go with it), the calm hit's flash, the two block
  spikes, the proposal's three rows and the book's name.
- Not seen: the slash on the Trork Chieftain's blows, the arcane hit of the Healer and the Owl (neither is in the
  test fight), the second build by night.
- Not drawn: earth, wind and light hits, and the support moves, which land as a plain blow does. A Zombie's and
  a Ghoul's Bite and a Ghoul's Rend could take the bite and the claws: for P3.5, on those creatures.
- Next: P3.4, the party's moves. Its first slice is the bolt: a flight as long as its way, a camera that is on
  the target before it lands, and an arcane bolt of our own.

## 2026-12-09, 17:38 to 18:30 Central: the arcane hit drawn again (0.1.28), installed and played

His word (17:38 Central; his device showed 18:38, Eastern, that day): "i like the fire burst but i dont like the
arcane hit cause its only seen for like 3/4 frames unlike the fire burst. like the arcane hit teleports through
its animation". By Fable. He had not opened RPGTEST since Dec 6, so this was his word on the film of 0.1.27.

**Decided** (his word): the fire burst is liked and stays. The arcane hit as drawn is turned down. Nothing said
of the arrow's hit or the blade's slash.

**What was wrong** (tech notes, "The arcane hit, drawn again as one motion"): both hits play the same 0.93 s clip
of sixteen drawings, but the arcane one held a readable picture for four of them (a circle in one-pixel lines,
0.07 to 0.27 s), opened with a white star on a creature that is white for that tenth of a second, and ended in
small dark tiles and a pop that stood somewhere else in every drawing. A tenth of the frame or more was inked in
4 of its 16 drawings; the fire burst does that in 9.

**What changed**
- `tools/fx_rpg.py` `arcane_frames`: drawn again as one motion (a point in a ring, a star that swells, a disc of
  light in a ring of six runes, the light opening into rays, the ring widening, turning and breaking into arcs, a
  small star turning the other way in the middle, motes). A tenth of the frame or more in 10 of 16 drawings.
  New command `ink <name> [out.png]`: one flipbook's drawings on a lawn, on white and by night, with each
  drawing's time and its ink.
- `design/render/prop3.py`: `Rpg_Prop_Arcane_Hit` `stretch` 2.0 to 1.92 (its widest ring ends above the floor, at
  the fire burst's size); its `what`. Export: only the arcane hit's files changed (flipbook, texture, three
  models, three clips, three model assets) and `props.json` (`tall` 1.81, `lean` 0).
- Version 0.1.28. 184 tests, none failing.

**The build**: `FragmentRPG-0.1.28-a.jar`, 5,813,497 bytes, sha256 0c0a8651b12f9bb8...; validation boot exit 124
with no `FAIL`, full boot on a copy of RPGTEST exit 0; staged, the hash compared. **Installed** at his approval of
the request for the game, whose reason named the install (answered in under two minutes), with the world closed.
0.1.27 (the b file) is in `old_versions` as `FragmentRPG-0.1.27.jar`.

**Played in his game** (one clip, `Hytale 2026-12-09 18-52-31.mp4`, 283 s): check 17 arcane by day; a fight by day
(seed 2057603408) with the Mage's Strike on the wolf and on the Trork Warrior at the far end; a fight by night
with the Strike on the Trork Warrior; check 17 arcane by night; check 18 weights arcane.
- The hit shows for 18 to 20 recorded frames where the old circle showed for 4 to 6; it reads on the white
  creature from its first drawing; by night it glows.
- By day its pale middle blooms to a pink-white disc for about three frames, as the fire burst's ball does.
- Unchanged and still P3.4's: on the far Trork Warrior its first three or four frames are at the screen's edge,
  and the Strike's lime bolt is beside it.
- Put back: `/rpg check 14 off`, the game at its main menu, the world closed, the lock released.

**Sent to Angel**: `arcane_hit_before_and_now.jpg` and `arcane_hit_before_and_now.mp4` (the drawings, before the
game was opened), `arcane_hit_in_the_fight_before_and_now.jpg`, `arcane_hit_in_the_fight_0_1_28.mp4`.

**Docs**: tech notes (the new section, with what a drawn hit is held to); CLAUDE.md (status, the doc table, the
flipbook rule and its `ink` command); `docs/prompts.md` (the P3.3 row); the P3 tab (rev 60: the P3.3 row and the
open row of the four hits) and its copy.

**Open**
- His eyes on the new arcane hit in his game.
- The arrow's hit inks no drawing to a tenth of its frame. It is small by intent and he has said nothing of it:
  left as it is, and named to him.
- As before: the two new sounds, the stop's feel, the full white or the softer flash, the two block spikes, the
  proposal's rows. Next is still P3.4's first slice, the bolt (the camera on the target before it lands, a flight
  as long as its way, an arcane bolt of our own in place of the lime orb).

## 2026-12-09, 18:32 to 18:55 Central: the arcane bolt flies, and for long enough to be seen (0.1.29, 0.1.30), installed

His words (18:13 to 18:32 Central; 19:13 to 19:32 on his clock): "what do you think about that taking like
30mins?", then "i said the arcane bolt looked bad you agreed and then took 30min to change it right?", then, asked
which part he had meant: "the flying part is the one i meant........ but it is still an immprovment, lets see how
fast you can update the flying part now". By Fable. He had opened RPGTEST himself on 0.1.28 in between (18:28 to
18:32 Central) and played check 17, check 18 and a fight.

**What this corrects**: his word of the evening ("only seen for like 3/4 frames", "teleports through its
animation") was about the Strike's bolt, and not about the landing that 0.1.28 drew again. The landing's redraw
stays ("still an improvement"). Told to him: half an hour was about twice what that change needed, and from here
a new drawing goes to him as a board first.

**0.1.29, installed 18:37** (five minutes after his word): `look.json` `flight.arcane` = `Eye_Void_Blast`, the
game's own void projectile (its Fireball model in the void texture, two violet ribbons; read in Assets.zip 0.7.7),
so an arcane bolt at one target flies as fire's and ice's do, and the three lime puffs of `Flying_Orb` are gone.
Data only. `FragmentRPG-0.1.29-a.jar`, 5,813,680 bytes, sha256 cafc3f9b167e43fa...

**It was not enough, and I had said "Done"**: the stage's cue list, read after the install, has a caster's Strike
travelling for 120 ms (the `strike` template, a fighter's step), where the Fireball travels 200 and the archer's
arrow 500. The server flies a model in its travel less 80 ms and never under half of it: 60 ms, two ticks. That
length is his "3/4 frames", whatever flies. Told to him three minutes after the first message, with a word to
keep the world closed.

**0.1.30, installed 18:45** (thirteen minutes after his word):
- The Motion tab first (rev 56): a caster's bolt flies for 0.36 s and its Strike lasts 1.64 s (it was 0.12 s and
  1.40 s; a fighter's Strike is 1.78 s). The bar's row, "A Strike", its Travel row and the mage's kit say so.
- `actions.json`: `templates.strike.flight` = 360. `Actions.plan`: a move that reaches its target as a shot takes
  its `flight` for its travel where it has one. Only the strike template has one: Fireball (200), Frost Bolt (160)
  and the wards (300) are untouched.
- `BarTest`: a caster's Strike is 1,640 ms with a travel of 360, a fighter's 1,780 with 500. `StagePlayerTest`:
  the Mage's Strike, cue by cue (the hit at 660 ms). `LookTest`: the flight's name. 184 tests, none failing.
- The server flies the bolt in 280 ms; the camera's follow shot glides for 360 ms where it had 120.
- A whole run plays 0.2 minutes longer (`pace 300`: 37.5 to 37.7 minutes of fights on screen in co-op, 33.1 to
  33.3 solo; a party action 2.16 to 2.17 s and 1.94 to 1.96 s).
- `FragmentRPG-0.1.30-a.jar`, 5,813,876 bytes, sha256 8620ccff38cdc720...; validation boot exit 124 with no
  `FAIL`, full boot exit 0; staged, the hash compared, installed with the world closed. 0.1.28 and 0.1.29 are in
  `old_versions`.

**Not seen by Claude**: he was at his game and looks himself (`/rpg fight`, key 1, the far enemy; or `/rpg check
9 Eye_Void_Blast 800`). No computer use after about 17:57 Central.

**Docs**: the Motion tab (rev 56) and its copy; the P3 tab (rev 65: the P3.3 and P3.4 rows and the open row of
the four hits, each with what he had meant) and its copy; tech notes ("The arcane bolt: a flight that is seen");
CLAUDE.md; `docs/prompts.md` (P3.4's first slice, items 2 and 4).

**Open**
- His eyes on the bolt: whether the void blast reads, and whether 0.36 s should be longer or shorter (one number).
- A bolt of our own art for arcane, in place of the stand-in.
- Fireball's and Frost Bolt's flights (120 and 80 ms flown) by the length of their way; the camera on the target
  before a bolt lands.
- Two lessons: say back which part of a move is meant before building; and read the cue list for a move's beats
  before deciding what is wrong with how it shows.

## 2026-12-09, 18:56 Central: his word on the arcane bolt

He opened RPGTEST on 0.1.30 (18:55:41 to 18:56:33 Central), played a fight (seed 985538812) and wrote "100x
better" (19:56 on his clock). The server's log of that session has no line about the flight: the model was found
and flown. Recorded in the Motion tab (rev 57), the P3 tab (rev 67) and their copies, CLAUDE.md and the bolt
prompt. Asked of him: whether Fireball and Frost Bolt should fly as long (0.20 and 0.16 s today against the
Strike's 0.36). Still not seen by Claude.

His answer (18:59 Central) to whether Fireball and Frost Bolt should fly as long: "think its good, look alright",
read as: they stay as they are, and told to him as that reading. The P3 tab (rev 69) and its copy, CLAUDE.md and
the bolt prompt say so. Left of the bolt's slice: the camera on the target before a bolt lands, and a bolt of our
own art for arcane.

## 2026-12-10, 13:22 Central: a step back to the core gameplay (ideas offered in the chat, nothing decided)

His word (14:22 on his clock): "Alright since we got this far and did all this i want to take a step back and look
at the game mechanics and core gamplay and that stuff in general, I'm thinking of changing things, before doing it I
want to see what ideas you can come up with and whatnot see if we can make thos better more fun, etc. I was
thinking making it more DND however you want to interpret that." By Fable, in the chat. No code and no change to
the design doc.

**Read first**: the main tab's and the rules tab's copies. What the rules' own numbers say of today's loop (rules
v0.3, a player who slips on one turn in ten):
- 24 of a run's 27 fights are won 97.5% of the time or more (21 normal fights at 97.5 to 99.8%, three mini-bosses
  at 99 to 100%), and a camp heals everyone in full after six stages of nine. Of the fights a party loses, 70 to
  78% are boss fights. So most fights carry little risk, and what they cost is given back.
- A turn has five verbs (Strike, a skill, Guard, the Signature, a potion), and the answers to an enemy's shown move
  are few: Guard, a shield, a Taunt, a Stagger. The simulator repeats its last order on the same target on 11 to
  12% of party actions (`runs 400`). (A share of four in ten, worked back from `pace`'s 7.5 s an action, was wrong
  and was not sent: the count is the simulator's own line.)
- Between fights the game decides: a full heal, three picks at a level-up, and an event that pays or costs.

**Offered**, with "more D&D" read as four things (dice you can see, a dungeon you make choices in, classes with a
verb of their own, monsters with tricks):
1. Rests that cost something (a breather or a camp is the player's call; camping has a price).
2. Doors with tells in place of a fixed ladder (an elite, a treasure, a trap, a shrine; a scout sees more).
3. Events as checks on a visible d20, by the six attributes (who tries, who helps).
4. The d20 in the fight: rolled initiative, saves against keywords, natural 20s, advantage and disadvantage in
   place of today's hidden multipliers; the die as a block prop.
5. Class features on a rest clock (in place of the meters proposed on Dec 4): a few uses until the next camp.
6. Monsters with tricks: family traits, weaknesses, bosses that act between turns.
7. Reactions armed in advance against a shown move (intercept, riposte, counterspell).
8. A front and a back rank.
Named as smaller: death saves for a downed hero, unidentified loot and scrolls, a narrator's line, a bestiary in
the book. Advised against: an attack roll that misses a third of the time, a grid, spell slots and bookkeeping,
rests that are free. Said of earlier calls: 2 changes "a ladder of stages" and 8 changes "no rows".
Where to start, as advised: 1 to 3 together (the dungeon and the camp are not built yet), then 4 through the
simulator; 5 and 6 with milestones 4 and 5.

**Standing**: nothing is decided, and nothing of this is in the design doc. P3.4 (the party's moves) waits, since
the list of moves may change; all of P3's look (hits, bolts, camera, interface) plays whatever the rules decide.
What he takes goes the rules' way: the design doc as a proposal, `rules_v0.py`, the simulator, then the Java
rules. The clear rates stand on a narrow edge (a tier of 3% more enemy damage costs about 15 points), so dice
mean a retune before anything is built.

**Open**: which ideas he takes, and what he himself has in mind to change.

## 2026-12-10, 13:37 Central: his answer, and one room played on paper with dice

His word (14:37 on his clock): "I pretty much agree with all that, the die is a huge change and back/front rank
aswell but i dont think I dislike it, think it can really elevate everything. 4 party members right. I want you to
do like a quick 'game' just in your self and see what you think. You know what I mean?" Read as: play the ideas
through once myself and say what I think. By Fable; no code, no change to the design doc or the rules model.

**Played**: one room by hand, with dice from a fixed tape (`random.Random(20261210)`), under a napkin draft of the
ideas on today's numbers at level 3: a Tank and a Warrior in front of a Mage and a Healer, against a Trork Warrior,
a Zombie and a Wolf in front of a Skeleton Archer. The rules as played, the game round by round and what it showed
are in `rules/playtests/2026-12-10-d20-on-paper.md`.

**The numbers**: won in 6 rounds; 56 d20s (6 before the door, 8 for initiative, 42 in the fight); the party ended
at 69% of its health with the Tank at 27 of 96 and the two in the back untouched; one potion, four of six
once-a-rest uses. The party's attack rolls: 9 hits and a miss in 10. Saves against its spells: 6 of 9 succeeded.

**What I told him**: it holds up, and it was a better fight than today's rules would make of the same room,
because the decisions came from the once-a-rest powers, the monsters' tricks and the choice between a swing that
can miss and a spell that cannot fail wholly. Four things to change: the back rank was too safe (Taunt with ranks
put every hit on the Tank); whoever acts should roll (a target's save made the caster's turn passive); a roll must
ride the wind-up (42 rolls a fight); a failed check has to cost something. Said with it: one fight by the rules'
own author shows feel, not balance.

**Standing**: he agrees with the ideas in outline, the die and the ranks included; party size stays four. Nothing
is in the design doc yet. Asked of him: whether to write it up as a rules draft there and put it through the
simulator.

## 2026-12-10, 13:57 Central: his calls on the paper game, and a second round of ideas

His word (14:57 on his clock): "Mmm think, enemies that are ranged/ can attack from range could hit backline,
backline is really squishy so. Taunt I feel like is kind of a specialized skill so its fine, no damage no nothing.
Resists is interesting maybe another stat? Maybe like quick roll is something we can do. I was thinking of getting
rid of that no sneak, just that support role/hunter can see what enemies are on the other side passive? Item/Gear?.
Ok now that you did that fight I wanted you to figure out any more innovative ideas, what more to do character
passives, gear/item specs and that, items? Crafting? Evolution? You know more ideas before we really lock in. What
do you think?" By Fable, in the chat; no code, no change to the design doc.

**His five calls on the paper game, as read** (each answers one of its findings):
1. The back rank: an enemy that attacks from range may hit it, and that is its danger, since it is squishy.
2. Taunt stays as it is: a specialised skill that costs the turn and does no damage.
3. Resisting is interesting, perhaps as a stat of its own. Answered: the rules have it already (Ward, and Resolve
   for keywords): a spell rolls against Ward as a blade rolls against armour, so the actor still rolls.
4. A quick roll: the die may be fast. Answered: it tumbles in the wind-up and lands with the hit.
5. No sneak check. What is behind a door is seen by a passive of a support or hunter role, or by an item.

**Offered, the second round** (his list: passives, gear and item specs, items, crafting, evolution):
- The d20 is gear: a block found, crafted and upgraded (a material that changes its odds, a face etched with a
  keyword). It shows in every roll.
- A flip in place of a reroll: opposite faces add to 21. Luck becomes flips a rest.
- Buffs as small dice that ride on the roll (a d4 added by a blessing, taken by Chill).
- The monster's trick as a trophy: each family's trick drops and is worn, three to a hero.
- A property for each of Hytale's weapon types (a spear reaches the back rank, a mace staggers, a battleaxe
  cleaves a rank, a sword sets up advantage).
- A passive in front and another behind, on every unit's card.
- Reactions that are equipped and fire by themselves off a roll: no button.
- Camp actions, one a member (cook, keep watch, track, sharpen, study), with food as the price of a rest and its
  buff; tracking is where his scouting passive lives.
- The dungeon rolls too: it gains a die when the party camps and spends it in view on one of the five elite
  affixes; the enemy that beats the party returns named on the second try.
- Evolution as forks: a skill evolves one of two ways, an ally grows into the game's own stronger variant by
  mastery, one heirloom weapon a class awakens across runs; class branches bend the die each in its own way, in
  place of the meters of Dec 4.
Said with it: my three are the die as gear with the flip, the trophies, and the camp actions; crafting should
serve the die, the trophies and the cooking pot and be no tree of its own; and the cost is scope, so three or four
for the first draft and the rest on a list.

**Standing**: the core he agrees with (the d20 rolled by whoever acts, ranks, rests with a price, doors, a party
of four) with his five calls on it. Nothing is in the design doc yet: he wants the ideas in before it is locked.
Asked of him: which of the second round go into the first draft.

## 2026-12-10, 14:09 Central: the same room with every new idea in play

His word (15:09 on his clock): "Just one thing, i was thinking about evolveing the characters amd skills you did
skills which i think id goodjust want to see what you think about characters evolving. Think these all work, think
these are all good, before actually doing that. I want you to run that same test with all these new thing amd let
me know what you think." By Fable; no code of the plugin, no change to the design doc.

**Played**: the first paper game's room again (the same party and numbers), with his five calls and all ten ideas
of the second round switched on and one evolved power a hero. Dice from `rules/playtests/dicebox.py` (new: it
rolls blind, keeps health and mana and applies a roll's degree), seed 2026121002. The rules as played, the game
and what it showed: `rules/playtests/2026-12-10-d20-on-paper-2.md`.

**The numbers**, the first game against this one: 6 rounds and 4; 151 damage taken and 47; the Tank at 27 of 96
and at 69 of 106; one potion and none; 10 enemy attack rolls and 5. Twelve of the party's fifteen rolls had
advantage and two more were fixed by a kept die: one plain d20 in the fight.

**What I told him**: each idea works, and all of them at once take the risk out of the fight. Earned their place:
the flip, the Seer's kept dice, reactions that fire by themselves, one roll with two readings, the axe's sweep,
the camp with its meal, the nemesis. Went wrong: advantage from too many places; more tools than a fight has
turns for (a dozen never came up, and nobody changed rank); every new thing a gift to the party. To change before
a draft: one tool on the die a hero, advantage earned and never worn, rank passives later, a Dungeon die with no
blank and monsters that keep pace, a blessing worth its turn.

**Characters evolving**, the view given: at each act's boss, one of two forms offered from what the hero did in
the act; a form is one rule-changing power, a visible change and a better die; allies grow then too; a form
reached is in the book and opens as a starting class. Two branches a class to start.

**Standing**: he holds every idea of the second round to be good; the test says they cannot all go in at once.
Asked of him: whether the first draft is written with the trimmed set.

## 2026-12-10, 14:23 Central: his objection to the second game, a third game at scale, and styles

His word (15:23 on his clock): "Well I feel like you kind of didnt of scale, you said all these things but did
you change the enemies at all? This was like a starting fight mire a less probably a bit harder, but you said
things that that are most likey late game. Also instead of evolution of character I was maybe thinking just
changing style in a semse like mage can go to fire/ice mage, warrior can go to breasker/ crusader something like
that..." By Fable; no code of the plugin, no change to the design doc.

**He was right.** The second game set a mid-run loadout against a level-3 room that got nothing, so its
comparison measured the setup. Told to him at once, and the game was played again fairly:
`rules/playtests/2026-12-10-d20-on-paper-3.md`. Party and enemies at level 9 in act 2 by rules v0.3's own
scaling (enemy health x 1.0006 and damage x 2.1336 for four heroes: a Bite of 41, a Shot and a Hex of 49 against
heroes of 73 to 158 health); a Trork Warrior and a Ghoul in front of a Skeleton Archer and a Trork Doctor Witch
whose presence gives the others a d4; the Dungeon's die with no blank. The earlier two games had also left out
the step for four heroes.

**The numbers**: won at the top of round 4; the party took 199 damage, 47% of its health (15% in the second
game, 55% in the first); the Tank went from 158 to 68 in the first two enemy blows; one potion, Bulwark, Second
Wind and a Taunt to stand. Advantage on 12 of the party's 15 rolls, as in the second game. No flip used of eight.
The enemies attacked on 6 of their 11 turns (Turn Undead took four, a Stagger one).

**What I told him**: the second game's verdict is withdrawn in part: at scale the full loadout makes a tense
fight. What held in both games and so is the rules: advantage from too many places, which also leaves the flip
with nothing to do; more tools than a short fight has turns for. New: Turn Undead on two undead halves the
enemy's turns and should break on damage; kept dice have no bad roll; small dice read at a glance; the back rank
has taken one graze in three games.

**Styles**: read as one choice that bends a class (Mage to Fire or Ice, Warrior to Berserker or Crusader) in
place of evolving forms. The view given: better than the forms I proposed; it is his own call of Nov 29 made the
centre; a style is one rule on the die, the keyword it leans on, and a look.

**Standing**: nothing decided, nothing in the design doc. Asked of him: when a style is picked.

## 2026-12-10, 14:44 Central: his two calls on styles and passives, and one more check of the whole

His word (15:44 on his clock): "I was thinking maybe you can change into it then once you unlock it you can start
with it forever. The passives are passives right so they can stay can they do for now I think. Alright I just want
you to do one more check, just go over anything one more time and see if theres anything you'd change or add".
By Fable, in the chat; no code, no change to the design doc.

**His calls**: a style is changed into during a run, and once unlocked it can be started with forever. The
passives stay for now (they ask nothing of the player).

**The check**: the whole of Dec 10's design read once more against the Decisions table and the rules tab, the
three paper games, and the engine's limits (the nine hotbar keys, the HUD's seven properties, co-op's timer).
Nothing in it breaks an earlier call beyond the two he has already accepted (ranks; doors on the ladder).

**I would change**
1. Advantage is earned in the moment and never worn: on 12 of 15 party rolls in both tooled games, and it left
   the flip unused. A trophy gives it once a fight; radiant against undead becomes more damage.
2. Turning and stunning break when the creature is hurt (Turn Undead took four of eleven enemy turns).
3. A hero never loses a whole turn: a paralysed hero keeps a Strike or a Guard. Enemies can still be staggered.
4. Dice kept from camp are placed on the Seer's own turn, so no roll of another unit asks "now?" and nothing
   interrupts another player in co-op.

**I would add**
1. Rank attacks that Taunt cannot pull (a volley on the whole back rank): the back line is in danger and Taunt
   stays as he wants it.
2. The keeper at the camp's gate holds the Dungeon's dice, and most are spent at the act's boss: a rest has a face
   and a price that can be read.
3. Tools arrive by stage, and the enemies' tricks at the same pace: his point about scale, as a rule.
4. Nine keys are the budget (Strike, five skills, Guard, Signature, potion): what is new is a passive, a click in
   the world (the die is clicked to flip it) or takes a skill's place. It is why keeping the passives works.
5. The numbers on the die never grow: AC, Ward and bonuses stay in one band, and a level raises health and damage.
6. One die: the d20 says how well a blow lands, and the damage follows from that. No damage dice.
Smaller: our own names for every power and trick; allies stay simple (no die of their own, the family's trick is
the passive); acts of seven stages for nine, since a fight holds more (27 to 21 stages takes about a fifth off a
run, and deeper turns put about that back: an estimate from `pace`, not a simulation).

**Said of size**: it replaces the rules model and its Java twin and remakes every fixture, and the fight's look
waits on it; core first (dice, ranks, rests, doors) through the simulator, then styles, trophies and dice gear in
slices.

**Standing**: asked of him whether the draft is written into the design doc with these in. Nothing is there yet.

## 2026-12-10, 15:00 to 15:25 Central: the d20 draft is in the design doc (a new tab; proposed, nothing simulated)

His word (16:00 on his clock): "Go ahead", to the question whether the draft should be written into the design doc
with the last check's changes in. By Fable. No code, no change to the rules model, nothing in the game.

**Written**: a fifth tab in the design doc, "The d20 draft", placed second (between the main tab and Rules v0; tab
`bd2dcdb8-4613`, body `bd264ae6-27be`, rev 43). Twelve sections: his calls of Dec 10 with his own words; why change
(the rules tab's numbers); the die; a fight; enemies; the run; what a hero carries; what changes in the other tabs;
the three paper games; what is not taken from the tabletop game; the order of work; six open questions. Two
drawings, each looked at as the page renders it: two ranks a side and what melee and range reach, and one stage of
a run (door, stage, "Camp?", the camp and the Dungeon's die). Every rule row names where it comes from: his call,
the first or second round of ideas he took, a paper game, or "my check" (the last check's four changes and six
additions).

**The numbers in it**, each read off a file or worked out:
- Why change: 24 of a run's 27 fights are won 97.5% of the time or more (the 21 normal fights and the three
  mini-bosses), 70 to 78% of lost fights are boss fights, a camp heals in full for nothing after six stages of
  nine, 11 to 12% of party actions repeat the last order (the simulator's own line).
- The die's odds, by arithmetic on the draft's own table (a script counted the faces; not a simulation): with the
  +5 everyone rolled on paper, a blow against Armour 11, 14 and 16 is a crit 5%, a hit 70, 55 and 45%, a graze 20%
  and an outright miss 5, 20 and 30%; against 14 with two dice and the higher kept, 10, 74, 12 and 4%; with the
  lower kept, under 1, 36, 28 and 36%; a spell against Ward 14 is a crit 5%, a hit 55%, a graze 40% and never a
  miss. So the first idea round's warning (no attack roll that misses a third of the time) holds at Armour 14 and
  is at its edge against the Tank's 16; the tab says so under "Not taken".
- As played on paper: Armour 9 to 16, Ward 12 to 17, flips a rest 0 to 2 at level 3 and 1 to 3 at level 9, the
  meal 10 health at level 3 and a tenth at level 9, the three games' table as in the third game's file.

**New in the draft, and so not yet seen by him in the chat** (each is marked as mine or as a first draft there):
- "Armour" as the word for the number a blade rolls against (Ward stays the spells' number).
- Working names of our own for the four class powers: Grit (Tank), Onrush (Warrior), Draw Deep (Mage), Daybreak
  (Healer). The creatures' tricks are described and not named. No borrowed name is in the tab.
- Styles for the Healer (Dawn Priest, Seer) and the Tank (Warden, Anvil), and one rule for each of the eight
  styles. The Mage's and the Warrior's pairs are his; the kept dice of the paper games became the Seer's mark.
- Which tool arrives in which act, and which trick the enemies gain beside it: a first guess for the simulator.
- A level-up is earned at the stages it is today and chosen at a camp, so a party that goes on carries its pick.
- How today's stats carry over: the six attributes stay; Accuracy and Evasion, the flat Guard and Ward, Crit
  Chance, Potency and Resolve and the Speed order merge into the die and its two numbers. That touches his Stats
  row. With Shape (doors on the ladder) and Between fights (a camp chosen and paid for), three decided rows are
  touched; the tab's "What changes in the other tabs" and the new Decisions row name all three.
- A blessing never costs a whole turn (the second game's note), and the first round's smaller ideas (loot to
  identify, scrolls, a narrator's line, a bestiary) are listed as named and not drafted.

**The other tabs**: the main tab (rev 343 to 348) has a Proposed row "Core rules" at the foot of Decisions so far
(its intro now counts six proposals), a pointer under the title, one under Combat rules, one in Classes and picks
(a style takes the meter's place; parts 2 to 4 untouched), the open questions' lead, and a note on the meter
question. The P3 tab (rev 69 to 71): P3.4 is on hold since Dec 10, and the echelon-or-two-ranks row says the draft
would settle it for two ranks. The Rules v0 and Motion tabs are unchanged: v0.3 stands until the draft has been
simulated and taken.

**Copies**: `docs/design/d20-draft.md` (new; `xml2md.py` of the tab at rev 43, with each drawing told in a line of
words), and `docs/design/main.md` and `p3-plan.md` patched with the same sentences.

**Two things caught on the read-back and mended in the tab**: its "From" column had called the two rounds of
ideas "your first round" and "your second round" (they were offered by me and taken by him: now "first round",
"second round", explained once at the top); and "one trick a family" where the paper games gave each creature its
own (now "a trick for each creature").

**Open**: his read of the draft and its six questions (acts of seven stages; styles for the Healer and the Tank;
where a style is changed and whether twice in a run; a fallen hero; a breather between camps; the words). Step 2
of its order of work (the core in the rules model beside v0.3, through the simulator) is not begun: asked of him.

## 2026-12-10, 15:28 to 16:35 Central: his six answers, and the core of the d20 draft in a rules model beside v0.3

His word (16:28 on his clock): "Go ahead, and i answered". Read as: start step 2 of the draft's order of work (the
core into the rules model beside v0.3, through the simulator), with the answers he typed into the draft tab's six
open questions. By Fable. No Java, nothing in the game, rules v0.3 untouched (`rules_v0.py trace 7` still equals its
fixture; nothing under `src/` reads the new model).

**His answers, as he typed them in the tab, and how each was read**
1. Acts of seven stages: "Keep 9 for now". Nine stay.
2. Styles for the Healer and the Tank: "Good dont like anvil". Dawn Priest, Seer and Warden are taken; Anvil is out.
   A draft in its place (Juggernaut: each blow that lands on him puts a d4 on his next roll) is in the tab as an
   open question.
3. Changing style: 'As a "event" I think is fine, its changed where it happens no?' A style is changed as an event,
   played where its deed happens. Whether twice in one run is still open.
4. A fallen hero: "Down until revived/ passive/item says so". No roll to hold on. In the model a breather and a camp
   raise the fallen and going on does not: my reading, said to him.
5. A breather: "Breather is good". In: once between two camps is the model's rule.
6. The words: "What do you mean?" He did not follow the question. Asked again in the tab in plain words, and
   answered in the chat.

**Built**: `rules/rules_d20.py` (1,147 lines; it takes the kits, the creatures, the stats, mana, the Signature, the
potion, the 27 stages and the Rng from `rules_v0.py`, and adds the die, ranks, the rolled order, the flip, rests,
food, the Dungeon's dice and doors), with the same commands as v0.3's model (`fights`, `runs`, `met`, `tiers`,
`tune`, `trace`). Tools: `tools/check_d20.py` (775 checks of its arithmetic: the odds against the doc's table and
against 200,000 rolls of its own dice, the ranks, what a roll lands), `grid_d20.py` (runs under named changes),
`shape_d20.py` (fights won by act and kind), `tune_d20.py` (bisection to a clear rate), `stagger_d20.py`. Saved
tables and how each was made: `rules/results/d20/` and its README.

**In the model**: one d20 by whoever acts against Armour or Ward, crit, hit, graze and miss, a spell that never
misses outright, a rider and a keyword on the same roll, two dice (a target that Guards; an arrow or a spell from
the front rank), small dice for Chill and Buffet, the flip (Luck // 2 a rest, heroes only), one roll for a move on
several targets, d20 + Speed once a fight, a front and a back rank with cover, enemies with range aiming at the back
rank, the Volley, going on, a breather and a camp, food, the Dungeon's dice with the five affixes and the ambush,
two doors before a normal stage. **Not in it** (the later slices): class powers, reactions, trophies, dice as gear,
weapon properties, rank passives, styles, each creature's trick, camp actions, events as checks, the nemesis.

**How it was tuned**
- First numbers (v0.3's multipliers, a generous first door table): four heroes cleared 97% of 200 runs and one hero
  with three allies 70%.
- Enemy health gets a further 20% an act (`ACT_HP`): without it act 3's fights lasted 3.4 rounds and its boss 6.6,
  because nothing is taken off a hero's hit for Guard or Ward any more. Enemy damage lost its step by act.
- `tune_d20.py` (400 runs a step): with a boss at 1.15 times a normal enemy's damage, base damage x 1.39 (boss
  x 1.60) and a step of 0.186 for each further hero. Set: 1.39, 1.39, 1.60 and 0.185.
- 1,000 runs: four heroes 65.9% (act 1 88.4%, act 2 73.2%), one hero and three allies 66.1% (92.5%, 76.9%).

**The numbers** (1,000 runs unless said; v0.3 in brackets)
- One and three fails: 34.0% and 85.9%, 33.5% and 83.7% (31.7 and 84.7, 35.6 and 87.3). Without a healer: 19.9%
  and 21.5% (30.8 and 61.1). A full run: 132 and 133 minutes (143, 135). Lost fights that are boss fights: 43% and
  65% (78, 70).
- Fights as met, four heroes, acts 1 to 3: normal fights won 98.5, 95.6, 98.0% (99.4, 98.3, 99.2); bosses 73.6,
  90.3, 94.7% (70.7, 73.7, 81.2); a normal fight 4.4, 5.0, 4.3 rounds, a boss 10.8, 11.3, 10.4; health left when a
  boss is beaten 67 to 71% (41 to 45).
- The dice, four heroes: the party's rolls crit 7.4, hit 72.2, graze 17.5, miss 3.0%; the enemies' 4.6, 47.0, 24.4,
  24.1%; 20 and 10 read a fight; 1.8 flips a fight; 22% of enemy attacks read against the back rank, 43% of the
  fallen stood there; party turns a skill 69%, a Strike 15%, the Signature 15%, Guard 0.9% (v0.3, 300 runs: Guard
  3.1%); a Stagger takes 13.5% of the enemies' turns (v0.3: 3.0%).
- A full run: 12.0 camps (two of them feasts), 3.4 breathers, went on after 11.7 stages; one hero and three allies
  14.0, 5.0, 8.2 (v0.3: 17 camps, 9 events). Potions bought 31 and 35 (43 to 48). The Dungeon gains 10 and 12 dice.
- Tiers, four heroes, 500 runs a cell (never slips, one turn in ten, one in five): 85, 65, 44% at the base (89, 68,
  24); 74, 61, 32 at tier 1; 65, 45, 26 at tier 2; 55, 34, 17 at tier 3; 49, 26, 12 at tier 4. A tier costs about
  10 points (15), and a newcomer clears 44% (24).
- What each part is worth (500 runs; tuned 64.6% and 67.0%): no flips 41.0 and 54.8; Guard also halving 83.4 and
  78.4; the rider on the whole roll 74.6 and 67.0; a roll for each target 61.0 and 61.0; no cover 64.4 and 62.6;
  range aiming at anyone 76.0 and 68.4; no doors 39.4 and 11.8; an elite leaving no food 42.4 and 20.4; food from
  normal fights too 68.4 and 71.0; no dice for the Dungeon 72.2 and 81.0; no breather 58.2 and 45.0; a level-up at
  a camp 65.2 and 49.2; the fallen up when going on 68.0 and 64.8; a free camp after every stage 93.8 and 93.2.
  Without a healer: tuned 20.6 and 22.0; range aiming at anyone 40.6 and 30.0; free camps 67.8 and 73.4.
- A Stagger (500 runs, four heroes): the die alone 64.6% cleared and 13.4% of enemy turns taken; the whole roll
  74.6% and 18.5%; steady for 4 turns 67.4% and 12.4%; a soft Stagger (the action kept at the lower die) 50%.
- The order: the Tank acts before a Wolf 34% of the time at level 1, 20% at 5, 11% at 10, 4% at 15.

**Changed in the draft by these runs** (each named in the tab's new section, "The core in the simulator")
1. A blade's rider lands when the die alone, without the bonus, meets the Ward (the whole roll made a Stagger take
   18.5% of the enemies' turns from four heroes).
2. An enemy with range aims at the back rank and, within it, by its move's own aim (all of them at the weakest was
   the first version: it cost the party of one hero 10 points).
3. A level-up comes where it is earned. My row of the afternoon (chosen at a camp) cost the party of one hero 18
   points and three fights a run fought a level behind.
4. Armour and Ward are set by the class or the creature, not worked out from attributes.
5. Enemy health rises a further 20% an act.

**Found and left to him** (seven open questions in the tab): a Stagger (keep, or soft); Guard (the lower die alone
is pressed on 0.9% of turns: also halve?); the order (a Speed that does not grow?); a party without a healer (one
run in five: wait for the slices, or change the aim at a lone back-rank unit); the Tank's second style; a second
change of style in a run; the names, asked again.

**The design doc**: the draft tab (rev 43 to 178; his answers are revs 44 to 154): his five new calls in its first
table, the styles table (Anvil out, Juggernaut as a draft), rows for a fallen hero and a breather, the run's
drawing redrawn with three ways on (go on, a breather, a camp), the new section with its ten tables, the order of
work (steps 1 and 2 done), the open questions. Main tab rev 348 to 350 (the Proposed row and one pointer say the
core is simulated). Rules v0 tab rev 44 to 45 (a pointer). Copies refreshed: `d20-draft.md` whole, `main.md` and
`rules-v0.md` by the same sentences. `docs/tools/xml2md.py` now writes a ticked checklist item as `[x]`.

**Three things that went wrong on the way**: a tuner run of six minutes in the foreground where a coarser scan
would have done; the first door table and food made the party's run far easier than v0.3's events did, so the first
clear rates said little; and my own row "a level-up chosen at a camp" did not survive its first measurement.

**Open**: his calls on the seven questions. Then, by the tab's order: those calls settled in the model, and only
when he takes the core, the Java rules and their fixtures (step 3). Nothing of P3 moved.

## 2026-12-10, 17:40 to 18:05 and 20:22 to 21:00 Central: his seven answers settled in the d20 model, and the first slice (class powers, creature tricks)

His word (Dec 10, 18:37 his time): "alright answered and whatever you think is best is to start from", with the
tab's seven open questions answered in the doc. Read as: settle the answers, then start where I had said I would
(class powers and creature tricks in the model before any Java port). The session stalled for two hours in the
middle with nothing running (a wait written as one long `sleep` was refused, and the turn stopped there); he sent
the same message again at 21:22 his time and it went on from the scratch files.

**His answers** (verbatim in the tab's checklist and now in its first table)
- A Stagger: "yes i think so do that but i also think include a debuff of like minus 5 of roll". Read as both:
  the Staggered unit keeps its action, and its next roll is the lower of two dice with 5 taken off.
- Guard also halving: "yea i think so". The order with a Speed that does not grow: "yes i think thats fine maybe
  affected by like gear?". Without a healer: "i think wait for 2ndry thing like you say mending/reactions". The
  Tank's Juggernaut: "thats fine for now". A second change of style: "if the opportunity is there i think or maybe
  not for now, maybe add it later after game is complete". The names: "am only confused on armour cause thats
  like 'deffense'... so i would need to roll a 12 armour to hit?? that doesnt make sense the others seem fine".
- Armour was my sentence's fault ("the number a blade must roll to hit"). Answered in the chat and in the tab with
  a worked roll: it is the target's defence; the attacker's d20 + 5 must reach it; a Trork Warrior's 14 is a 9 or
  more on the die, the Tank's 16 an 11 or more.

**In the model** (`rules/rules_d20.py`; nothing under `src/`, and rules v0.3 untouched)
- The three calls: `STAGGER_SOFT=1` with `STAGGER_OFF=5` (the Stagger waits for the unit's next roll, so a mend
  does not use it up; then steady as in v0.3), `GUARD_CUT=0.5`, `SPEED_FIXED=1` with a Speed in `NUM` (what
  2 + Agility gave each at level 1: 4 to 9). Every reason for two dice is now counted both ways (`rolled`), small
  dice can be two on and one off, and `chances` also gives the odds of a hit and of a graze with a high die.
- Class powers (`POWERS`, two uses until the next camp, one quick action a turn): Grit (quick, a fifth of the
  Tank's health), Onrush (a second action), Draw Deep (quick, a quarter of the Mage's mana), Daybreak (the
  Healer's action: one roll against each undead's Ward, a hit or a crit holds it for 2 turns until it is hurt).
- Tricks (`TRICKS`, from stage 1): the Trork Warrior's wild swings, the Wolf's pack and Pounce (the party's Wolf
  has the pack), the Zombie that stands at 1 unless the killing blow was fire, light, a crit or its die showed 11
  or more, the Archer that blunt blows hurt double, the Ghoul's Rend that numbs (a Strike or a Guard next turn).
- `SET=core` puts step 2's model back. A new rule draws nothing and changes no choice of the simulated player
  while its key is off: `trace 1`, `fights 200` and `tune 60` under `SET=core` came out the same as from the
  committed file, byte for byte. Step 2's tables moved to `rules/results/d20/core/` with their README.
- `tools/check_d20.py`: 1,721 checks (the three calls, each power and trick, the new odds against 200,000 rolls,
  Speed against 2 + Agility at level 1, and step 2's trace under `SET=core`). `tools/tables_d20.py` is new: it
  makes every table again, two jobs at a time (13.5 minutes). `tools/stagger_d20.py` now starts from `SET=core`.

**The numbers**
- The calls alone at step 2's numbers (500 runs; four heroes, one hero and three allies): step 2 64.6 and 67.0;
  a soft Stagger with 5 off 64.6 and 67.0; with nothing off 57.8 and 67.0; Guard halving 83.4 and 78.4; Speed by
  class 74.2 and 65.2; all three 82.0 and 79.0.
- The slice on top at those numbers (300 runs): 78.3 and 79.7 with the chant on and the Chieftain plain; 88.0 and
  86.7 with the chant off too. With the Chieftain wild as well (200 runs): 52.5 and 54.5.
- Tuned by hand on 1,000 runs a point (base 1.46, 1.49, 1.52, 1.55 on the party of one hero: 74.5, 69.5, 61.2,
  54.6; step 0.16 to 0.22 on the party of four at base 1.50: 79.1, 71.8, 58.4, 46.9; 0.187: 66.9; 0.19: 65.9):
  normal and mini-boss x 1.50, boss x 1.73, 19% for each further hero. 1,000 runs: 65.9% and 66.8% (one fail 33.1
  and 34.1, three 86.0 and 83.7); a full run 131 and 125 minutes; lost fights that are boss fights 33% and 57%.
- Fights as met, acts 1 to 3: four heroes win 98.5, 94.1, 97.8% of normal fights, 97.4, 99.4, 100% of mini-bosses,
  80.9, 91.2, 94.3% of bosses; one hero and three allies 99.5, 96.7, 97.9; 99.3, 98.3, 98.8; 78.2, 80.5, 86.5.
- In play, four heroes: Guard 4.6% of turns (0.9 at step 2), Daybreak 2.4%; a Stagger weakens the roll of 7.0% of
  enemy turns; 5.0% of enemy turns are spent cowering; powers in a full run: Grit 19.8, Onrush 23.5, Draw Deep
  15.4, Daybreak 12.7; a Zombie stands back up 0.06 times a fight, a Rend numbs 0.12 times.
- What each part is worth (500 runs; tuned 67.6 and 65.4): no powers 46.4 and 64.6; no Grit 57.2; no Onrush 61.2;
  no Draw Deep 63.4 and 64.6; no Daybreak 63.2; one use a camp 57.6; three 72.6; no tricks 74.0 and 64.4; no wild
  swings 67.0 and 71.2; no pack 72.4 and 58.8 (the party's Wolf alone: 58.8); no Pounce 69.2 and 69.2; Zombies
  falling 66.4 and 66.4; no numbing 64.2 and 70.0; the chant on 54.0 and 58.4; the Chieftain wild 42.4 and 42.0;
  a Stagger that takes the action 70.6; with nothing off 63.4; Guard as the lower die alone 45.4 and 44.8; Speed
  from Agility 62.8 and 63.8; no flips 49.0 and 61.2.
- Without a healer: 32.8% and 30.0% (19.9 and 21.5 at step 2; v0.3 30.8 and 61.1). Tiers, four heroes, 500 a
  cell (never slips, one turn in ten, one in five): 85.6, 67.6, 40.4 at the base; 60.0, 30.4, 9.8 at tier 4.

**Calls made without him, his to overrule** (each named in the tab)
1. The Trork Chieftain has no wild swings (`CHIEF_WILD=0`): with them both parties clear 42%.
2. The witch's chant is off until the heroes' act-2 tools are in (`AURA=0`): it costs 14 and 7 points, and the
   draft's own rule is that a trick arrives at the stage the heroes' tools do.
3. A Zombie's fall is read off the killing blow's own die, where on paper the Zombie rolled: whoever acts rolls.
4. A numbed member's next turn is a Strike or a Guard, where on paper it was paralysed: a hero never loses a
   whole turn.
5. Two uses of a power until the next camp (on paper: one); a quick power and a potion share a turn's one quick
   action; the two quick mends at the paper games' shares.
6. The party's Wolf has the pack as its passive. Blunt means the Tank's Shield Bash and Slam until weapons.

**The design doc**: the draft tab, rev 360 (his answers) to 389: seven rows in his calls; a worked roll and the
two numbers reworded under The die; the Order, Guard and A turn rows and a new row for a Stagger under A fight; a
paragraph on the model's tricks under Enemies; Juggernaut and one change of style under styles; step 2's section
marked as the record of that step; the new section "Your calls and the first slice in the simulator" (seven
tables, ten findings, what is left out, limits); the order of work; three open questions (Agility, the Chieftain,
taking the rules). Main tab rev 350 to 352 (the Proposed row and the count of open questions). Copies refreshed:
`d20-draft.md` whole, `main.md` by the same sentences.

**Three things that went wrong on the way**: the stall (above); the first tuner pass was made with the chant
still on and its answers were noise in the last digit (two boss ratios gave 61% to 74% on their own answers), so
the numbers were found by hand on 1,000 runs; and the first README draft gave the 300-run figure with the chant
on as the one with it off.

**Open**: his three answers. Next by my pick: the first reactions in the model (one a class; with them act 1's set
is whole), then, when he takes the rules, the Java rules and their fixtures (step 3). Nothing of P3 moved.

## 2026-12-11, 08:16 to 08:30 Central: his word on the Chieftain, three jobs for Agility, and "What are reactions again?"

His message (Dec 11, 09:16 his time), with a screenshot of a search answer on what agility usually does in RPGs
(turn order and action speed; evasion and dodge; accuracy and crits): "Amy pf these work? Chieftain for that so
whatever you want. What are reactions again?" Read as: do any of these three fit as Agility's job; the Chieftain
question is mine to call; and an explanation of reactions. No build: answers, and the tab kept in step.

- **The Chieftain**: his to me. My call: plain for now (`CHIEF_WILD=0`, as modelled); when bosses get their own
  pass, the simulator tries him wild only while he is enraged, under half his health. Not built or measured.
- **Agility**, answered in the chat and proposed in the tab in place of my earlier proposal (how often a reaction
  fires): of his three, evasion and dodge fits, as a count and not as a number on the die: Agility gives
  sidesteps a rest, as Luck gives flips (half of Luck, rounded down, in the model); a sidestep fires by itself
  and turns a hit on the hero into a graze. Turn order does not fit as a growing number: it is what Agility did
  until his call of Dec 10 that Speed does not grow. Accuracy and crits do not fit: the bonus on the die never
  grows, a crit is the die's 20, and crit damage is Might's. The model's Agility, for scale: Tank 2 at level 1
  and 6 at 15, Warrior 4 and 12, Mage and Healer 3 and 9. When a sidestep fires, and how many, is for the
  simulator, with the reactions. Asked of him: yes, or another job.
- **Reactions**, as the draft has them (the slots table): one equipped, it fires by itself off a roll, with no
  key; on paper they were "the round's first attack on an ally rolls at a disadvantage", "a strike back when an
  attack on you rolls 5 or less" and "a narrow hit on you becomes a graze, for 3 mana". Not in the model yet.
- **The design doc**: the draft tab, rev 389 to 393: a row in his calls (the Chieftain, dated Dec 11), the
  Chieftain question ticked with his words and my call under it, the Agility question with the new proposal, two
  open questions named in the lead, one sentence under "Left out". `d20-draft.md` refreshed from the tab.

**Open**: his yes or no on Agility as sidesteps; whether he takes the rules once the first reactions are in. Next
by my pick, at his word on Agility: the first reactions and the sidestep in `rules_d20.py`, through the simulator.

## 2026-12-11, 08:51 to 09:50 Central: sidesteps and the first reactions in the d20 model, tuned again

His word (Dec 11, 09:51 his time), to "Do you want Agility as sidesteps? If yes, I'll build them together with
each class's first reaction": "Sure what you think is best". Read as: yes to both. A message went to him at the
start with the four reactions as first drafted; two of them and the sidestep's count changed in the simulator, and
the reply says so.

**The rules, in the draft tab first** ("What a hero carries", a table of five; working names)
- The sidestep, every party member: a blow (a hit or a crit) that would take a third of one's health or more,
  past any shield, grazes instead; one a rest for every 5 Agility; a camp gives them back.
- Step In (Tank): the round's first attack on an ally in his rank keeps the lower of two dice. Payback (Warrior):
  an attack on him that shows 5 or less is answered with a Strike, once a round. Afterglow (Mage): a spell she pays
  for that shows 15 or more lands again at half of what it did. Vigil (Healer): a blow that leaves an ally under
  a third of its health is answered with a mend of 0.6 of her Magic for 5 mana, once a round.

**In the model** (`rules/rules_d20.py`; nothing under `src/`): keys `AGI_PER_SIDE`, `ALLY_SIDES`, `SIDE_AT`,
`REACTIONS`, `STEP_IN`, `PAYBACK`, `AFTERGLOW`, `ECHO`, `VIGIL`, `VIGIL_AT`, `VIGIL_MANA`, and `RAISE`,
`RAISE_USES` for the draft left out; `sidesteps`, `steps_in`, `raise_up`; `expect` reads a blow that will be
sidestepped as a graze. `SET=slice1` puts the first slice back (its tables moved to `results/d20/slice1/`), and
`trace 1`, `runs 60` and `fights 200` under it came out byte for byte as from the committed model; `SET=core`
likewise. `tools/check_d20.py`: 3,642 checks. `tools/tables_d20.py` has this slice's rows.

**Four first drafts changed by the simulator**
1. A sidestep for every 3 Agility, heroes alone: at the first slice's numbers four heroes went from 65.3% to 87.7%
   on that alone (300 runs), and with reactions to 98.7%. Now one for every 5, and allies have them (their Agility
   would feed nothing otherwise; the party's Wolf has 1, 2, 3 and 4 at levels 1, 5, 10 and 15).
2. Afterglow as mana back was worth nothing that showed (59.2% against 60.2% without it): now an echo, half of
   what the spell did.
3. Vigil as a fallen ally stood back up: 28.5 points once every fight and 22.8 once a camp at settings on the
   way, 15.6 in the tuned model, against 4 to 7 for each other reaction, and nothing like it for a party without a
   healer. Now a small mend (7.4 points).
4. Step In for either rank: 10.8 points; kept to his own rank (5.0), and the wide one stays the Warden's rule.

**The numbers** (`rules/results/d20/`; four heroes, one hero and three allies)
- Tuned by hand on 1,000 runs a point: normal and mini-boss x 1.76, boss x 2.02, 20% for each further hero (the
  first slice: 1.50, 1.73, 19%). 1,000 runs: 66.9% and 67.5% (one fail 33.4 and 33.4; three 87.3 and 86.3); a full
  run 122 and 118 minutes; lost fights that are boss fights 23% and 44%.
- Without a healer: 48.1% and 53.8% (32.8 and 30.0 at the first slice).
- Fights as met, acts 1 to 3: four heroes win 98.1, 93.3, 97.8% of normal fights and 84.6, 94.8, 97.4% of bosses;
  one hero and three allies 98.7, 95.5, 97.9 and 76.7, 87.0, 94.1.
- A fight, four heroes: sidesteps 0.82, Step In 1.39, Payback 0.69, Afterglow 1.22, Vigil 1.16; the hero with
  allies: sidesteps 1.50, Afterglow 1.26.
- One change, 500 runs (tuned 66.4 and 67.8): no sidesteps 43.2 and 27.2; one for every 3 Agility 83.4 and 88.8;
  for every 4 75.0 and 73.8; heroes alone 66.4 and 36.8; no reactions 38.2 and 56.6; no Step In 61.4; either
  rank 72.2; no Payback 62.2; no Afterglow 60.2 and 56.6; as mana back 59.2 and 57.2; no Vigil 59.0; a fallen
  ally raised once a camp in its place 74.6; no class powers 50.0 and 62.8; no tricks 74.0 and 64.6; no flips 54.2
  and 56.8; Guard as the lower die alone 47.2 and 44.6; the chant 51.2 and 57.2; the Chieftain wild 44.2 and 44.6.
- Tiers, four heroes (never slips, one turn in ten, one in five): 80.4, 66.4, 43.6 at the base; 59.2, 35.6, 16.6
  at tier 4.

**Found**: the retune is the largest so far (17% more enemy damage); the sidestep is the biggest single tool
(23 and 41 points) and the party with allies lives on its allies' (31 points); the four reactions are close in
worth to four heroes (7, 6, 5, 4; 28 together) and Afterglow is worth 11 to the hero with allies; without a
healer a party clears about one run in two; four heroes lose 73% of their lost fights in normal fights and beat
85, 95 and 97% of bosses, so the boss needs its own pass; runs are 9 and 7 minutes shorter.

**Three things that went wrong on the way**
1. Step In was marked used before its roll was read, so it drew a second die and changed nothing. A grid row
   that priced it at 1.5 points while it fired 2.24 times a fight gave it away; mended, and a check now holds
   that the attack it stands by is read off the lower die (200 seeds).
2. Two sidestep checks were written against a blow's size at the old damage numbers and failed after the
   retune; they now build their own light and heavy blow.
3. The message at the start named Afterglow as mana back, Vigil as a raise and a sidestep for every 3 Agility;
   all three changed within the hour.

**The design doc**: the draft tab, rev 393 to 408: his word in the calls table, the Agility question ticked, a
row for Agility in the stats table, "The sidestep and the first reactions" under What a hero carries, the new
section "Sidesteps and the first reactions in the simulator" (seven tables, ten findings, limits), the order of
work, and one open question (taking the rules). Main tab rev 352 to 354. Copies refreshed.

**Open**: whether he takes these rules as the game's, so that step 3 (the Java rules and fixtures) can start.
Mine to do when bosses get their pass: the Chieftain wild only while enraged, a trick for the mini-boss, a boss
that is the act's hardest fight for four heroes too.

## 2026-12-11, 10:37 to 11:40 Central: Angel takes the d20 rules, and they are in Java, equal to the model

**His word** (11:37 his time), to "Do you take these rules as the game's rules, so I can start porting them to
Java and get the die into the fight?": "Go ahead". So what `rules/rules_d20.py` plays is the game's rules: the
die, ranks, the rolled order, rests and doors, class powers, creature tricks, sidesteps and reactions. The rest
of the draft (styles, trophies, dice as gear, weapon properties, rank passives, camp actions, events as checks,
the nemesis) stays proposed.

**The design doc**: the draft tab rev 408 to 413 (its lead, a row in the calls table with his words, the open
question ticked with his word under it, the order of work, Agility's row); the main tab rev 354 to 358 (Core
rules is Decided for what the model plays; thirty calls, five proposals).

**Step 3 of the draft's order, done: the Java rules** (`src/main/java/dev/fragment/rpg/d20`, 19 classes, no
Hytale, no other package of the plugin). Written as a package of its own beside `dev.fragment.rpg.rules`, which
the stage and the world still play, so `main` still builds the game as installed (0.1.30) and the old tests still
hold v0.3. The old package goes, and this one takes its name, when the fight in the game has moved (step 4;
`docs/prompts.md` has the plan).
- A fight in steps that asks three things: an order (with one quick action before it: a potion, Grit, Draw
  Deep), a flip (a hero with a flip left has rolled; also in an enemy's turn, for a Payback's Strike), and
  "again" (the Warrior's Onrush). Everything else fires by itself and is told to the log.
- A run: two doors before a normal stage, the encounter, an elite's affix, a trap's check, a shrine, the
  Dungeon's dice (an ambush or an affix), what a room leaves, camp / breather / on, the feast after an act's
  boss, the checkpoint.
- The data: `rules/tools/export_d20.py` writes `src/main/resources/rpg/d20/{rules,skills,classes,creatures}.json`
  from the model (129 numbers; a skill's reach, element, blunt, area, leap; a unit's armour, ward, rank, speed,
  power, reaction, trick, undead). It fails if a switch the Java has no twin for changes its value in the model.
- The simulated player and the simulator's commands are test code (`src/test/.../d20/sim`).

**Held to the model** (all equal on the first run; nothing had to be mended in the rules):
- 50 fight logs line for line (`rules/traces/d20/trace_NNN.txt`, new).
- The six saved tables character for character (`rules/results/d20`: runs, runs without a healer, fights as
  met, fights from full health, tiers for both parties): 1,000 runs of four parties with three fail limits,
  2,000 more for `met`, 15,000 for the tiers.
- 1,200 runs one by one: stages cleared, where each lost, potions bought, minutes to the last digit
  (`rules/traces/d20/run_lines.txt`, `rules/tools/run_lines_d20.py`, new).
- One whole run of each party fight by fight, 5,914 lines (`run_log.txt`, `rules/tools/run_log_d20.py`, new).
  Once, beyond the fixture: 25 runs of each party, 126,696 lines, every affix and move among them.
- By hand, on loaded dice: 24 rule tests and 9 run tests (the four degrees, the odds of the d20 tab, ranks and
  reach, what makes two dice, Guard, the Stagger, the rider, the order and an ambush, each class power, each
  trick, the sidestep, each reaction, the five affixes, doors, food, the three rests, the feast, the
  checkpoint).
- `mvn test`: 281 tests (184 before), about 60 s. `python3 rules/tools/check_d20.py`: 3,642 pass (the model's
  code is unchanged; its description says it is the reference now).
- Speed: the six tables take the Java simulator 37 s; the model needs about 14 minutes.

**The simulator's entry point** (`pom.xml`): `mvn -q test-compile exec:java -Dexec.args="runs 1000"` plays the d20
rules now. `v03` before a command plays rules v0.3's simulator, and `cues` and `pace` go to it by themselves
while the stage plays v0.3.

**Not in Java**: the model's switches for drafts that were measured and left out (the hard Stagger, a Speed from
Agility, a roll a target, the Chieftain's wild swings, the witch's chant, the Healer's raise, a level-up at a
camp). A rule behind one is ported when it is taken.

**Three test mistakes of mine on the way** (the rules were right): hand-worked damage left a hero's traits out
(a level-5 Warrior deals 12% more), so the tests now ask `Dice.damage`; a test that set every enemy's health
to 0 to win a stage lost it when the Dungeon had made one of them a splitting elite, which left two standing;
and the check that the package imports nothing of the game read comments too, and tripped on the package's own
description naming `com.hypixel`: it reads code only now.

**Open**: step 4, the die and two ranks in the fight in the game, which is a design step with a board for Angel
first (`docs/prompts.md`, "The d20 rules in the game"). Mine when bosses get their pass, in the model: the
Chieftain wild only while enraged, a trick for the mini-boss, a boss that is the act's hardest fight for four
heroes too. P3's open items wait as before.

## 2026-12-11, 13:37 to 14:30 Central: the first board of the d20 fight

**Angel, 13:37 Central (14:37 his time): "Next"**, to "Say "next" and I'll make the board." So the d20 tab's step 4
began as it was planned to: a board before any build (`docs/prompts.md`, "The d20 rules in the game"). Nothing of
it is decided, and nothing in the game or in the rules has changed.

**Three boards went to him in the chat** (tall and narrow, to read on a phone; `design/render/dice3.py`, new):
`d20_board_1_the_roll.jpg`, `d20_board_2_the_flip_and_keys.jpg`, `d20_board_3_two_ranks.jpg`. The first two are
drawn over frames of his own game with look A's kit, so they live outside the repository and are not on the
canvas; the third is block figures of ours. Every rule number on them is worked out from `rules_d20.py` by the
script (the example is the frames' fight as the d20 rules have it: a level 3 Mage and a Bear against stage 6's
Wolf, Trork Warrior and Skeleton Archer).

- **The roll**: the die lands in the move's ribbon with what it needed (her Fireball needs a 6 on the Wolf: Ward
  11, less the 5 everyone adds; a 14 is a hit for 22), the result is a word over the number, the four results on
  a blade against Armour 14 (5%, 55%, 20%, 20%), two dice with the reason as a tag, and the card with the need
  and the odds before the order (hit 70%, graze 25%, crit 5%; Burn on a hit).
- **The flip**: offered in the bar's place, only when the other face reads better (a 3 grazes for 11; flipped it
  is an 18, a hit for 22, and Afterglow lands 11 more). Left-click keeps, right-click flips: a number key cannot
  answer, since the game reports a key only when it changes the slot in hand.
- **The keys**: the class power on the sixth cell for every class (the d20 tab's own row: it takes a skill's
  place), marked quick as the potion is; Onrush armed before the Warrior's first blow, so that he is not asked
  after every action; chips over a hero's plate for flips, sidesteps and the power's uses. Said on the board:
  from level 9 (the Mage: 11) a hero knows five skills and the bar holds four beside the power, a choice at a camp that is
  neither built nor in the model; and the power's picture is the Mage's cap as a stand-in.
- **What fires by itself**: a tag over the unit (the sidestep and the four reactions).
- **The ranks**, two ways, with how tall each unit stands at 1080.

**The ranks were measured, and the measurement changed what I would have said.** `dice3.py` carries a port of
`Stage.side`, `Stage.fit` and `Stage.View` in Python. For today's numbers it prints StageTable's "solo" block
exactly (eye f -1.75 r 18.26 u 4.95, 1.46 times back, looks at f -0.35; Bear 159, Wolf 106, Mage 140, Owl 70,
Wolf 98, Ghoul 169, Trork Warrior 177, Skeleton Archer 133 px), once the shot was fitted to `Lineup.ASPECT`
(1.7) as the game fits it: at 16 to 9 it stood 1.40 times back.

| px tall at 1080 | today | the line (a gap of 1.2 before each back rank) | the columns (an eye 33 degrees down) |
| --- | --- | --- | --- |
| Mage | 140 | 132 | 131 |
| Bear | 159 | 151 | 163 |
| Wolf (ally) | 106 | 100 | 114 |
| Owl | 70 | 66 | 68 |
| Wolf (enemy) | 98 | 93 | 118 |
| Ghoul | 169 | 161 | 185 |
| Trork Warrior | 177 | 168 | 167 |
| Skeleton Archer | 133 | 126 | 133 |
| the eye | 1.46 times back | 1.54 | 1.26 |
| end to end | 21.6 blocks | 22.7 | 15.5 |

The columns are a sketch of mine, not a rule of Stage's: each rank a line across the lane with 2.4 blocks between
its units, the tallest farthest from the eye, every unit as near the middle as its box is clear of the others in
the picture from the nearest eye and the farthest, the eye as far from what it looks at as today's but 33 degrees
down, and every unit between rows 260 and 860 (the move's ribbon above, the bar below). Two mistakes of mine on
the way: the first try fitted the rows against a picture 1129 high (the fit's own) and said the columns were
smaller than today, and I was about to tell Angel that a higher eye does not pay; and a table that compared the
layouts unit by unit zipped two lists in different orders. As measured: the columns are about today's size (from
6% smaller to 20% larger, 3% larger on average), the line 5 to 6% smaller. With the rows 235 to 885 the columns
are about 8% larger again; between 28 and 33 degrees the sizes hardly change, and from 38 on they shrink, because
depth then takes the picture's height. What the columns cost is a new overview for everything built on today's:
the cuts, the stance, and hits drawn for a level eye, which a 33 degree eye sees about 13% shorter.

**Where the flip's tray stands** was changed by looking: under the ribbon it covered the caster's head on the
frame, and in the real picture the units begin 130 px under the ribbon, so it stands where the bar is, which is
dimmed during a roll anyway. A frame of the hit carries the game's own tint on the wolf, so the flip is drawn on
the frame of her turn.

**Asked of him**: whether both rank layouts go into a trial build to be stood in his game, since block figures
cannot show how his creatures look from above.

**The second picture went to him twice.** Its first copy said that from level 9 a hero knows five skills; that is
the Tank, the Warrior and the Healer, and the Mage reaches five at level 11 (Explosion takes Fireball's place at
5). I had typed the level; the script now reads it from the model's kits, and the copy to use is
`d20_board_2b_the_flip_and_keys.jpg`. Step In's line also says "a round's first attack" now.

**The design doc**: the draft tab rev 416 to 417 (the order of work's step 4 says that the first board went to
him and waits on his word; no change by him since rev 416). Nothing else in it changed: a board is a proposal.

**Open**: his word on the three boards. Then step 4's build (`docs/prompts.md` has what the board proposes,
point by point). Not on the board yet: the tricks and the elites as words and effects, a roll in an enemy's
turn, a splitting elite's two seats, an ambush.

## 2026-12-11, 20:00 Central on: his word on the board, and his ladder in the simulator

**Angel, 20:00 Central (21:00 his time)**, to "Want me to build both rank layouts into a trial build and stand them
in your game the next time your PC is on, so you can pick there?":

> yes thats fine just for moves that are numbered i would like to be able to have the option to also click on them
> i dont like only having the option that i have to press a number. yes onrush they decide before. also i think the
> 2 columns are best. so the screen doesnt stretch 100 blocks out. also i was thinking of having a bit more results
> like 17-19 is a crit. 20 is a better crit. well this might be better but i was thinking more no stats just base
> everything for this example. rolling a 1-4 misses 5-8 halfs 9-16 hits 17-19 crits and 20 is a better crit. mmm
> where does stats come into play though.... would having more strengh not increase the better chances for dice? it
> would only effect the potential damage i guess right. soo... if you have a 1000 strength and you roll a 4 you
> still miss. does that make sense? is that right is that how it should be?

Read as four calls and one question:

| His word | Taken as |
| --- | --- |
| "yes thats fine" | The trial build goes ahead: both layouts stood in his game when his PC is on |
| A numbered move can also be clicked | A call. The game sends the screen point of every click (`PlayerMouseButtonEvent.getScreenPoint()`, and of every move of the mouse: `PlayerMouseMotionEvent`, since the fight's camera sets `sendMouseMotion`); a HUD has no events of its own (`CustomUIHud` has `show`, `update`, a key and a z-order; a page has a `UIEventBuilder`, and a page takes the keys). So a cell is clicked by the point. Not known: the point's units, and how the bar lies in his window. Measured in the trial build |
| "onrush they decide before" | A call. The Warrior's Onrush is declared before his first action. The model's player decides after it (`onrush()`), so the model and the Java rules (`Fight.Ask.AGAIN`) follow with the next change to the rules |
| "the 2 columns are best" | His pick of the two layouts, so that a fight is not a hundred blocks long. The trial build stands the columns, and the line beside them |
| 17 to 19 a crit, a 20 a better crit; and should 1,000 Strength still miss on a 4? | A proposal and a question. Answered in the chat, measured, written into the design doc, not decided |

**The answer given** (in the chat, in two messages, and in the d20 tab's new section "More results on the die: your
ladder"). The die is read against the target's Armour or Ward, which are the class's or the creature's and never
grow, with the same 5 for everyone: so yes, a 4 misses a Trork Warrior at any Might, and it hits a Zombie. His
table is today's die against Armour 14 with one change at the top. Stats today: Might is a blade's damage and a
crit's size (1.5 and 0.02 a point: the Warrior's 1.64 at level 1, 1.90 at 15), Mind a spell's damage, Vitality
health, Spirit mana, Luck flips, Agility sidesteps. My view: a miss should stay off the stats (a die that Might
moves stops mattering late in a run, or Armour grows with it and nothing changes), and his instinct is right at
the top end: nothing a hero grows makes a good roll more likely. So his ladder two ways: A, for everyone from the
start; B, earned, the party's crit starting one face lower for every 3 Luck, three faces at the most, enemies at
20.

**The ladder is in the model behind keys that are off** (`rules_d20.py`: `CRIT_FROM`, `CRIT_FROM_FOE`, `CRIT_TOP`,
`LUCK_PER_FACE`, `CRIT_FACES`; `crit_from`, `crit_mult`, `crit_mean`; the odds carry a natural 20's share). With the
keys at their defaults the model plays what it played: trace 1, the 1,200 run lines and `check_d20.py` (3,662
checks now, 20 of them the ladder's). The Java rules have no twin: `export_d20.py` holds four of the keys at their
defaults and writes the same data files as before.

Full runs cleared, 1,000 for each party (`rules/results/d20/ladder.txt`, and that folder's README):

| | four heroes | a hero with three allies |
| --- | --- | --- |
| as taken | 66.9 | 67.5 |
| A: everyone from 17, a 20 a quarter more | 50.2 | 52.8 |
| everyone from 17, a 20 as a crit | 51.5 | 51.3 |
| the party alone from 17 | 81.3 | 87.4 |
| the enemies alone from 17 | 31.2 | 29.2 |
| A, enemy damage x 0.90 | 74.0 | 76.0 |
| A, enemy damage x 0.85 | 82.6 | 88.3 |
| B: by Luck, a face for every 3 | 71.3 | 73.5 |
| by Luck, a face for every 4 | 72.0 | 71.8 |
| B, a 20 a quarter more | 67.6 | 69.7 |
| ... and enemy damage 1.80, 1.80, 2.07 | 65.8 | 68.8 |
| a 20 a quarter more, nothing else | 65.4 | 66.9 |

What it says: for everyone, the ladder costs about 15 points, because an enemy's crit is health lost and a hero's
crit on a creature about to fall is wasted; it would need enemy damage about 7% lower (between the two rows), and
then one blow in five is a crit and a plain hit is softer. Earned, it is worth 4 to 6 points and needs next to no
tuning. A stronger 20 alone is inside the noise; inside B it costs the party about 4. Ten per cent of enemy damage
is about 24 points here: the game stands on a narrow ledge, as every tuning so far has shown.

**The design doc**: the d20 tab rev 417 to 421 (four rows in his calls, the order of work's step 4, the new
section, one open question: the ladder for everyone, earned, or the die left as it is; my proposal is B with a 20
that does a quarter more). The P3 tab rev 71 to 72 (where a fight stands: he took the rules and chose the columns).
The copies are patched to match.

**His PC was not connected** (the bridge said so at 21:05 his time), so nothing was read from his game. The units
of a click's screen point would be in check 4's lines of Nov 29 in his server logs: read them first when it is on.

**Asked of him**: A, B, or the die left as it is.

## 2026-12-12, 09:34 to 10:45 Central: 0.1.31 stood in his game on Hytale 0.8.1, clicks measured, his ladder (B) and the Onrush declared first in the rules

His messages (his time):
- 10:34: "Yea I agree with you with that; Think B is best, alright whats next and pc is on. And also i think am
  looking for less art and more just trying to have the game done then we can fill in the design/art. What do you
  think?"
- 10:36: "installing the new update for hytale, also i mean art later in a sense that i just kind of want basic
  models for now just done quickly you know."
- 10:41: "alright update done, games in the main menu. did you check what the update added anything relevant for
  our game? yea i was thinking maybe once we got the game done and we add characters/ allies and enemies we can
  add lots of abilities and all of that, then we could probably run "sub agents/swarm" to run the art so we dont
  have to wait 30min for one drawing right?"
- 10:57, with a photo of his screen (the chat over the right side of the game): "Can you minimize the claude
  chat"; 10:58: "Go ahead".

| His word | Taken as |
| --- | --- |
| "Think B is best" | Decided: way B as proposed, with a 20 that does a quarter more (the d20 tab). Into the rules today |
| Less art, the game done first; "basic models for now just done quickly" | Decided, a row of its own in the main tab ("Art after the game"): anything new gets a basic model or drawing in one quick pass that still reads in the game; what is built stays; the layout (the columns) and the controls (clickable moves, keys) are not art and are done properly; the Motion tab's bar becomes the art pass's bar; the art pass may be drawn by agents in batches later |
| "whats next" | The plan given: (1) stand the columns in his game and measure clicks (today); (2) his ladder and the Onrush declared first into the rules, the model then Java (today); (3) the d20 fight in the game: the die, the columns, flips, powers, reactions, clickable moves; (4) a whole run: doors, stages, camps, food, the boss, level-ups; then the rest of the draft; then the art |
| What the update added | Checked before anything ran on it (below, and the tech notes' "The game's update of 2026-12-12") |
| Agents for the art | Answered: yes, once the list is long, in batches (many drawings, one build, one look in his game). The 30 minutes were mostly the round trip through his game, not the drawing; an agent starts cold and costs more usage; one small batch first to see the cost |
| "Can you minimize the claude chat" | It cannot be done from here: computer use cannot reach the Claude app's own window. Said so; he moved it |

**0.1.31, the trial build** (written while his PC was off, after his word of Dec 11; booted in the VM on 0.7.7,
staged as `FragmentRPG-0.1.31-a.jar` and installed with the game closed, before the update; commit `c1b79cc`): the two ranks
stood as a line and as columns behind `/rpg stage` (`Stage.Ranks`, `RankNumbers`, `stage.json` `twoRanks` and
`camera.columns`), the hero's turn shown on the stage as a fight would (`StagePicture`, the game's hotbar hidden
under it), and check 19 for clicks on the bar (each click's screen point logged, the pointer's moves counted by
`PlayerMouseMotionEvent`). `Ranked` says a unit's rank by the d20 rules. `RanksTest` (new) and `UiMarkupTest` hold
it; 291 tests then. The tech notes have it whole ("Two ranks on the stage, and clicks on the bar").

**Hytale 0.8.1** (Update 8, released Dec 10; his launcher installed it at 10:36): build 41. The server artifact
`Server:0.8.1` on maven.hytale.com is the install's jar byte for byte; the plugin's 195 classes compile to the same
bytes against it; all 99 of the game's names we use are in its Assets.zip (`tools/game_names.py`, new), every clip
in `clips.json` exists through the models' parents, the Skeleton and the Zombie gained `HurtHeavy`, and the rest
boxes are unchanged. Both boots in the VM on 0.8.1 with 0.1.31: exit 0, no `FAIL`. `~/game/HytaleServer.jar` is
0.8.1's now; 320 boot temp files (835 MB) cleared. The pom builds against 0.8.1. New in the API that bears on us,
untried: key bindings of a mod's own (input actions), an interface that can send commands back, nameplate colours,
model attachments on an entity effect. So 0.1.31 was not rebuilt: it ran on 0.8.1 as installed.

**In his game** (computer use, after the update; the lock released at the end):
- `/rpg stage columns solo`: every unit whole in the picture, the eye and the rows as the sketch has them (−1.4,
  12.9, 8.7; 1.16 times its nearest; rows 2.6 and 1.0 blocks apart), the units 73 px (the Owl) to 190 (the Ghoul)
  tall. `/rpg stage line solo`: the low camera stays, the units small, the upper half sky. `/rpg stage columns
  coop`: fits too. The Ghoul crawls half under the ground in its own idle. The three frames went to him in the
  chat as one picture (`columns_in_your_game_0_8_1.jpg`).
- Check 19: a click's screen point runs from −1 to +1 across the picture, and **y grows downward**; mapped onto the
  1920 by 1080 layout, nine clicks read as the bar's cells 1 to 9. The pointer's moves come only while it moves.
  So a numbered move can be clicked as he asked, from its point on the screen. Measured in his 1920 by 1080 window.
- Mishaps: an interrupted batch left the game's chat open (closed with Esc); a batch was refused while the Claude
  window held the keyboard, and a key that went astray opened the map (closed with Esc); a stage will not start
  while one runs (`/rpg stop` first).

**Step 2: his ladder and the Onrush declared first, in the rules' order.**
- The design doc: the d20 tab rev 421 to 424 (his call in the calls table; "Decided on Dec 12: B, with a 20 that
  does a quarter more" with the tuned numbers and what they changed; the open question ticked and answered; the
  Onrush row: in the model and the Java rules). The main tab rev 359 to 362 ("Art after the game", Decided; the
  count of his calls). The P3 tab rev 72 to 73 (the game first, its art after).
- The model (`rules_d20.py`): `LUCK_PER_FACE=3`, `CRIT_TOP=1.25` (with `CRIT_FROM`, `CRIT_FROM_FOE` 20 and
  `CRIT_FACES` 3), `ONRUSH_BEFORE=1` (new: the Warrior declares before his turn's first action; the second is lost
  if the first wins the fight), enemy damage retuned. `SET=slice2` puts Dec 11's rules back, and plays Dec 11's
  files to the character (trace 1, `runs 60` of both parties, `fights 200`): `rules/results/d20/slice2/` keeps
  them, with `ladder.txt` moved there. `SET=core` and `SET=slice1` pin the ladder off and the Onrush after.
  `check_d20.py`: 3,678 checks pass (the ladder as taken by level, an enemy's crit, the mean of a crit, the Onrush
  first in trace 1, and the three earlier sets' traces). `tables_d20.py` has four new rows in `PARTS`.
- The Java rules: `Rules` (the five ladder numbers), `Dice` (`degree` with the crit's face, `critFrom`,
  `critMult`, `critMean`, `chances` with the face and the share of 20s), `Roll` (reads a crit by the face and
  multiplies a 20), `Fight` (`Ask.ONRUSH` in place of `AGAIN`, asked when the Warrior's turn comes, before his quick
  action; `onrush(boolean)`), `Player.onrush`, the simulator's player and `Sim`. `export_d20.py` holds
  `ONRUSH_BEFORE=1` and writes the ladder's numbers. Tests: `RulesTest` 26 (new: the Onrush declared first and a
  second action with no quick action of its own; the second action lost when the first wins; the crit faces by
  Luck, a 20 a quarter more, the odds with a face of 17), `DataTest` (the tab's ladder and damage numbers),
  `TablesTest` (the new clear rates). The tables, the 50 fight logs, the run lines and the run log made again:
  **293 tests pass**, the port equal to the model on every fixture the first time.

Full runs cleared, 1,000 runs, two fails allowed (four heroes; a hero with three allies):

| | four heroes | a hero with three allies |
| --- | --- | --- |
| Dec 11 as taken (x 1.76, boss x 2.02) | 66.9 | 67.5 |
| B, a 20 a quarter more, the Onrush still after | 67.6 | 69.7 |
| B and the Onrush first, x 1.76 and 2.02 | 69.8 | 69.7 |
| x 1.78 and 2.04 | 71.0 | 67.4 |
| **x 1.79 and 2.05 (taken)** | **68.2** | **66.3** |
| x 1.80 and 2.06 | 64.4 | 65.3 |
| x 1.80 and 2.07 | 63.3 | 68.8 |
| x 1.81 and 2.08 | 66.7 | 65.3 |
| x 1.85 and 2.12 | 57.3 | 58.3 |

What it found (`rules/results/d20/`, its README):
- The party crits on 16.5% of its rolls with four heroes (8.0% on Dec 11) and 14.9% with allies (7.9%); the
  enemies' crits are unchanged. Fights are a little shorter (17.6 party rolls a fight where 18.9).
- Without the ladder both parties clear about 5 points fewer runs at the new numbers (500 runs: 64.2 and 59.4
  against 68.8 and 64.2). A face for every 4 Luck: 63.6 and 63.8. A 20 as a plain crit: 65.6 and 71.2, inside the
  noise one way and outside it the other; on Dec 11's numbers it cost the party about 4 points on 1,000 runs, since
  a natural 20 is the enemies' too.
- The Onrush declared first is worth what it was taken after (67.6 against 68.8, the noise), and the Warrior uses
  it as often (0.81 a fight). The party with allies has no Warrior, and its row is the tuned row to the digit.
- **Parties without a healer gain most**: 60.2% and 63.6% (Dec 11: 48.1 and 53.8). A healer is worth about 8 and 3
  points now, where it was worth 19 and 14. His call of Dec 10 was that a party without a healer waits for the
  slices; this moves it a long way without them. Not asked of him yet: it bears on the classes when they grow.
- The rest at the new numbers (500 runs): without sidesteps 43.4 and 26.8; without reactions 36.8 and 59.2;
  without class powers 51.2 and 60.8; without flips 51.0 and 57.0; Guard as the lower die alone 43.8 and 52.0;
  the witch's chant 54.6 and 62.0; the Chieftain wild 48.4 and 49.8.

**Open**: step 3, the d20 fight in the game on the columns, with a cell clicked from its point on the screen and
the Onrush asked as the Warrior's turn comes (the rules ask there now). Before a fight leans on them, two things
of 0.8.1 go into a check first, with Angel told: a mod's own key bindings (they may end "a number key only counts
when it changes the slot in hand") and an interface that sends commands back. The Ghoul needs a standing idle on
the stage; `HurtHeavy` can play for a heavy hit; a reworked Trork to look at. Then delete `dev.fragment.rpg.rules`
and give the d20 package its name, when the fight has moved.

## 2026-12-12, 15:09 Central on: 0.1.32, the fight in the game on the d20 rules (step 3, basic looks)

His word (16:09 his time): "Yes", to "Want me to start step 3, the d20 fight in your game, now?".

**What 0.1.32 is** (commit `d8da788`; tech notes, "The fight on the d20 rules: 0.1.32"): the stage player and the
world play `dev.fragment.rpg.d20`; nothing outside the old package and its tests reads rules v0.3. In the fight:
- the two ranks stand as columns (`stage.json` `seats.ranks` 2, each unit's rank from the rules);
- a move's dice land on the ribbon at half its wind-up ("Fireball 14", "7 / 15, keeps 15 · needs 12"), and each
  reading lands over its target with its hit, as a word and the die it kept (Crit 19, Hit 14, Graze 9, Miss 3,
  Sidestep 16);
- a flip is offered only when turning a die over reads better (`Flips.worth`): the card shows both faces, left keeps,
  right flips; otherwise the dice are kept at once;
- cells 1 to 5 the skills, 6 the class power (Grit and Draw Deep quick, Daybreak an action, an Onrush declared as the
  Warrior's turn starts; any other order declines it), 7 Guard, 8 the Signature, 9 a potion; a cell is keyed or
  clicked (the screen point, as check 19 read it), and a second click on it sends a move that needs no target;
- what answers by itself is played: a Payback as an action of its own after the blow, Vigil, Afterglow (a second
  landing), a Zombie standing back up, a Ghoul's numbing, Cowers, Regenerates, a vengeful elite's last blow;
- the card's note says what a member carries ("Flips 2 · Sidesteps 1");
- `/rpg fight coop`: the Mage (you), the Tank, the Warrior and the Healer (the stage's stand-ins: a skeleton with the
  Skeleton Archer's clips) against a Zombie, a Ghoul, a Trork Warrior and a Skeleton Archer, at level 3.
Small changes beside: `d20.Fight.problem` judges an order while an Onrush is asked (the interface declines it only
once the order holds); `look.json` lands a wolf's Pounce as claws and an archer's Volley as an arrow's hit; the Motion
tab has a section "The d20 rules on the stage" (rev 58; copy patched).

**Tests**, all on the d20 rules now: `StagePlayerTest` keeps the tab's three lists with loaded dice (the die's ribbon
and the readings are the only additions: no timing moved); `BarTest` holds the bar on every party at seven stages
and six seeds, grazes counted as hits, power beats no actions, a waiting flip and an Onrush's second action allowed
for; `LandingTest` (19 bites where v0.3's fights had over 20: its floor is 10 now), `CueScheduleTest`; `cues` and
`pace` moved to the d20 simulator; `stage/Plays` and a public `d20/Loaded` for the tests. Found by the tests and
mended on the way: a graze was not a hit for the bar; an Afterglow kill made its first hit a kill (no shove); the
Vigil's mana did not show; the Vigil's mend borrowed the enemy's hit picture. 293 tests pass.

**Boots in the VM on 0.8.1**: the validation boot exit 0 (723 lines, no `FAIL`); a full boot on a copy of RPGTEST exit
0 ("FragmentRPG 0.1.32 ...", "Enabled plugin Fragment:RPG", "Shutdown completed!"; its six SEVERE lines are the game's
own "[SERR] Reallocate"); the copy's universe removed. Staged as `FragmentDev/FragmentRPG-0.1.32-a.jar`, sha256
1f97f9c9... checked on the PC. His world was closed (its log ends "Shutdown completed!" at 16:13 his time).

**Asked of him**: whether to install 0.1.32 into his game.

**Open**: his word on the install, then a fight on it (his or mine); 0.8.1's key bindings and an interface that sends
commands back, each in a check first with him told; the Ghoul's standing idle; seats for what a splitting elite
leaves; a sixth skill's cell (a camp choice); then the old rules package goes and the d20 package takes its name.

## 2026-12-12, 16:11 to 17:15 Central: 0.1.32 installed and played in his game; four faults found, mended in 0.1.33

His messages (his time): 17:11 "Yed its ready" (taken as yes to installing 0.1.32, the game at its main menu); 17:37 "Was
there a clicking error? Mightive been from that claude chat being open and taking up that space I minimized it
already"; 17:40 and 17:41, with a photo of his screen (the Claude window over the middle of the game): "Are you sure?
This is how is was ... it pop up again and you couldnt click vause it was in the way and I know it blocks you because
it happened before"; 17:43 "sure" (to: take control again and play the fight).

**Installed**: `FragmentDev/FragmentRPG-0.1.32-a.jar` into `Mods/` as `FragmentRPG-0.1.32.jar` (sha256 1f97f9c9...,
checked), 0.1.31 moved to `FragmentDev/old_versions/`, his world closed (its log ended "Shutdown completed!").

**A wrong diagnosis, withdrawn.** In the first try my clicks on the Wolf, the Ghoul and the Skeleton Archer never
reached the server while clicks on the ground, the bar, the Bear and the Trork Warrior did, and the server's click code
is the same in 0.7.7 and 0.8.1 (`InteractionModule.doMouseInteraction`, `GamePacketHandler.handleMouseInteraction`,
compared with `javap -c`). I told him the 0.8.1 client drops clicks on far creatures and began a fix (the camera aiming
the pointer at nothing, the server finding the unit by its box). He was right that it was the Claude window: at 17:39
he stood the stage himself and his clicks on those three reached the server on the right units (check 15's log), and
with the window minimized mine did too. The fix was dropped unbuilt. Every failed click of mine was on the right part
of the picture; the window does not show in computer use's screenshots (they name it among the hidden ones). A click
that does nothing is read in the server log before the game is blamed.

**Seen in his game on 0.8.1** (computer use, 17:45 to 17:56 his time; a Game Bar clip of 10 min 35 s): the Mage and
Bear fight (seed 2919463156, won in 4 rounds) and `/rpg fight coop` (seed 1241200724, stopped in round 3). Works:
a cell raised by a click and a target clicked; the number keys (held 0.15 s); the die on the ribbon at half the
wind-up ("Fireball 7 · needs 6"; the wild Trork's two dice, "8 / 13, keeps 13"); readings over the target (Hit 18, Graze
3, Crit 20) with the damage; four flips offered (a 3 to an 18, a 1 to a 20, a 6 to a 15, a 7 to a 14), right-click
flips; Draw Deep, Onrush ("Onrush" on the ribbon, then two actions), Daybreak (Cowers 13 on the undead, a chip on their
plates), Grit (39 to 58); the Afterglow's second landing; a Zombie killed by a 16 stays down; Mend from the Healer; the
columns hold both fights. Sent to him: `d20_fight_0_1_32.mp4` (89 s, 16 moments with captions).

**Four faults, mended in 0.1.33** (tech notes, "0.1.32 in the game, and 0.1.33"):
1. The ribbon cut a long die ("Heavy Blow 12 · nee", "Fireball 8 / 18 (flippe"): the die's text is shorter ("8/18 keeps
   18 flipped · needs 6") and, when name and die are longer than 22 characters, the ribbon shows the name over the die
   on two lines (`BattleHud.ribbon(cmd, kit, move, die)`, two labels of `Ribbon.ui`).
2. A flip offered for the Afterglow alone read the same hit on both lines ("6/10: hit, 22", "15/10: hit, 22"): the
   card names it ("15/10: hit, 22, Afterglow"; `Flips.glows`).
3. When a hero fell the camera went to the echelon's low overview, the horizon in the picture: `Lineup.shot` fits a
   columns formation again by the columns' eye and rows.
4. A fallen stand-in hero (the Tank, a skeleton) fell and stood again at 0 health: the stand-in lies in the Skeleton
   model's own Sleep (read in 0.8.1's Assets.zip: `Server/Models/Undead/Skeleton.json` has Sleep and Laydown; its four
   Death clips run 50 to 70 frames), from 830 ms after its fall.
Tests: 293 pass (a Lava Wave cue's die reads "14/3" now; UiMarkupTest checks the ribbon with a die on one and two
lines). Boots in the VM: validation exit 0 (723 lines, no FAIL), full boot on a copy of RPGTEST exit 0 (0.1.33 starts,
enables, shuts down). Staged as `FragmentDev/FragmentRPG-0.1.33-a.jar`, sha256 cfd48aee..., checked on the PC.

Also seen: the Tank went from 58 to 0 in one enemy round, on a Trork's Chop that rolled 20 (level 3, the first normal
stage); the Ghoul crawls; the stand-ins look alike and the Warrior's moves wear the Mage's staff (basic looks).

**Asked of him**: whether to install 0.1.33. **His word (19:34 his time): "yea go ahead".** Installed the same minute
with his world closed (its log ended "Shutdown completed!" at 17:58): `Mods/FragmentRPG-0.1.33.jar`, sha256
cfd48aee..., checked; 0.1.32 moved to `FragmentDev/old_versions/`.

**Open**: a look at the four mends in a fight; the rest of step 3 (0.8.1's key bindings and an
interface that sends commands back, each in a check first with him told; the Ghoul's standing idle; seats for what a
splitting elite leaves; a sixth skill's cell); then the old rules package goes.

## 2026-12-12, 18:35 to 18:50 Central: 0.1.33 seen in his game

His word (19:35 his time): "go ahead and do all that also you can open exit the game aswell, no need to ask me
everytime". Read as: play the fight, and open and leave his worlds without asking each time (installing a build is
still asked unless he says go ahead). Claude opened RPGTEST from the worlds screen, played `/rpg fight coop` (seed
1352418088; 0.1.33 named in the log's start line), recorded it (3 min 12 s) and quit to the main menu (the log ends
"Shutdown completed!" at 19:43 his time). The Game Bar's key needed the system-keys grant again: it had dropped.

Seen, three of the four mends:
- **The ribbon**: "Strike" over "13/12 keeps 13 · needs 9", "Heavy Blow" over "11/16 keeps 16 · needs 9", "Shield
  Bash" over "7 · needs 4", "Chop" over "12/1 keeps 12 · needs 11"; a short one stays on one line ("Shot 9 · needs 8").
  Nothing cut. The name shows alone on one line until the die lands, then moves up and shrinks to make room: a jump at
  the die's moment, left as it is (it draws the eye to the die) and named to him.
- **A fall keeps the columns' camera**: the Mage fell in round 2 and the Tank in round 4; the eye stayed high.
- **A fallen stand-in lies down**: the Tank (a skeleton), taunting with the others guarding, fell and lay in Sleep.
- Not seen: the flip card naming the Afterglow (no such flip came up; the Mage fell in round 2).

Also seen: a fallen Tank's plate keeps its Taunt chip; the Ghoul stood up in round 2 after crawling.
Sent: `fixes_0_1_33_before_and_now.jpg` (frames of tonight's two recordings, so outside the repository).

## 2026-12-12, 19:00 Central on: 0.1.34, the rest of step 3 (the Ghoul stands, a split takes a seat, rules v0.3 goes, key bindings of our own)

His word (20:00 his time): "Yes, start that, and yes skip asking me asking for perms to install a build." So the rest
of step 3, and **a build is installed without asking** from now on (CLAUDE.md, Rules), with his world closed.

Built (tech notes, "0.1.34: the Ghoul stands, a split takes a seat, rules v0.3 goes, and key bindings of our own"):
- **The Ghoul stands.** Its own idle is a crawl (1.71 blocks tall) where the stage reckons with its rest pose (2.49).
  `tools/stand_rpg.py` writes a standing idle of ours (a hunched stand that breathes, 150 frames) and `Rpg_Ghoul`, a
  child of the game's Ghoul model whose Idle and IdlePassive are ours; `Battle.wear` puts it on the spawned creature
  as the game's `/model set` does. Fitted in the PC's VM against the rest pose with a renderer of boxes: feet flat,
  2.19 tall. Its box in `clips.json` is the stand's (1.04, 0.38, 0.69, 2.19), which moved the solo fight's sketch
  numbers in `RanksTest` (dice3.py `seats` printed the new ones; StageTable's solo equals them).
- **A split takes a seat.** The two a splitting elite leaves arrive where it fell 0.6 s after its fall, their plates
  up, and the enemies stand again over 0.5 s (`Stage.enemiesAgain`, `Lineup.again`, `Battle.regroup`); the blow's
  hand-off waits for them. The enemies' plates are the shown ones in order; an elite's tag names its affix;
  `/rpg fight [coop] <affix> [seed]` makes one enemy an elite. The Motion tab has the two timings (doc and copy).
- **Rules v0.3 goes**: its package, tests, simulator, data and fixtures; the d20 package is `dev.fragment.rpg.rules`
  and its data `rpg/*.json` (the same bytes). 187 tests, all green.
- **Key bindings of our own** (0.8.1's input actions): `FragmentRPG_Cell1` to `9` on the number row, named in a
  language file of ours; a press raises that cell in a fight even when its slot is already in hand. Check 20 logs
  every press and every slot change for 40 s.

Boots in the VM: validation exit 0 (no FAIL); full boot on a copy of RPGTEST exit 0 (the plugin started and
enabled; "Loaded 10 entries for 'en-US'" for our language file; "InputActionDefinition: 9"). Staged as
`FragmentDev/FragmentRPG-0.1.34-a.jar` (sha256 48eaa0b8...), installed as `Mods/FragmentRPG-0.1.34.jar` with his
world closed; 0.1.33 moved to `old_versions`. Told him what went in, and that check 20 would try the key bindings.

Getting into his game: a OneDrive popup in front refused every click (he closed it), then clicks did not reach the
worlds screen (no hover on a tile): I asked him to minimize the Claude window, and was wrong. The clicks went to half
their place: I had read their coordinates off screenshots taken at half scale, where a click takes the full frame's.
Told him so. A click on a scaled screenshot is the image's pixel over the scale (x2 at 0.5, x2.5 at 0.4).

### 20:15 to 20:51 Central: 0.1.34 in his game; 0.1.35 to 0.1.38

What the game showed and what each build did are in the tech notes ("0.1.34 in the game, and 0.1.35 to 0.1.38").
In short:
- **Check 20**: every number key reaches us (`Started`, `Completed`), also a second press of the slot in hand; the
  hotbar still changes slot on the same key; the Controls settings list the nine under "RPG" with the game's
  warning that each key is bound twice.
- **The split** works in the game, and so does the flip card naming the Afterglow.
- **The Ghoul from the first look**: 0.1.35 gives the model to the spawn (`Battle.spawnAs`; still flat), 0.1.36 stops
  the Action and Status slots as a unit is held (it climbed out of the ground again and again: the client plays a
  creature's Spawn set as it first shows it, and held it never ends), **0.1.37 stops them again 0.3 s and 1 s after
  the spawn: the Ghoul stood in our stand from the first look, through its hurt, its own Rend and after** (20:42).
- **0.1.38**: a fallen member's row kept its words (NUMB on the fallen Tank at 20:43; a Taunt in 0.1.33's fight).
  Each word now goes off at the fall; `BarTest` holds it.
- `/time midday` set RPGTEST's hour to noon (his test world), for daylight.

Each build: validation boot exit 0 with no FAIL, full boot on a copy of RPGTEST exit 0; staged under a new name
(`FragmentDev/FragmentRPG-0.1.3x-a.jar`), installed with his world closed, the one before moved to `old_versions`.
0.1.38 is installed (sha256 285a6b3a...), RPGTEST left open at his flat space; 187 tests green.

Open in step 3: an interface that sends commands back (0.8.1), a check first with him told; a sixth skill's cell
(from level 9 a hero knows five skills: a camp's choice, which the model does not have yet). Then step 4, a whole run.

## 2026-12-12, 20:55 to 22:05 Central: step 4, a whole run in the game (0.1.39 to 0.1.45)

After step 3's report (20:55: what works, and the question of a hero's fifth skill), step 4 began at once: the plan
he took on Dec 12 (a whole run: doors, stages, camps, food, the boss, level-ups), basic looks. Read as: `/rpg run`
on his flat space, doors, rests and potions as cards on the bar (keys or clicks), the party carried from fight to
fight; real doors and a camp to walk up to come with the art.

His answer on the fifth skill (22:06 his time): "we can do replacing mechanic if learning new spell you can get rid of
one for that one no? That would be a lot better i would think, cause what if we add more and more skills and
whatnot". Answered: yes; the bar keeps four, and a hero who learns one more picks which of the five to leave behind,
the new one included; it goes the rules' way (the d20 tab, the model and the simulator, Java, the game), after the
run, since it first matters at level 9.

Built (tech notes, "A whole run in the game: 0.1.39 to 0.1.45"):
- `stage/Road`: the run between fights (doors, rest, potions, the way on), its choices with the rules' numbers, and
  what it says. `RoadTest`: 24 whole runs through it equal `Run.play` on the same seed, field for field.
- `world/Roadside` and `Battle`'s run: `/rpg run [coop] [seed]`, the question on the bar, card and ribbon; each
  stage's fight laid again on the same arena with the party walking to its seats; the party bound again after a
  level, a camp, a checkpoint; the run's end. `look.json` `kit.road` (stand-in pictures). `/rpg win` for testing.
- Clicks: 0.1.39 to 0.1.42 lost clicks on two wolves (never reached the server) while a Windows notification stood
  on his screen; with it gone (0.1.44) every click arrived. Kept: a click read against the picture when the game
  names no creature or the wrong side's (`Input.unitAt`, `Stage.onScreen`), a click on a plate aims at its unit
  (`Input.plateAt`), every click and key logged in a fight, a fight's units Intangible (the game names them anyway).
- 0.1.38's fix stands; 191 tests.

Seen in his game (seed 3, coop, 21:57 to 22:02 Central, with `/rpg win`): stages 1 to 10: the doors, an elite's
food, a shrine, camps, a breather, potions, levels 2 to 6, the mini-boss's Onward and checkpoint, five dice spent at
act 1's boss (three affixes and an ambush), the feast, act 2's doors. Earlier fights of seeds 1 (played by hand)
showed the road's first question, the party walking, and two losses' worth of a hard first fight.

Each build: validation boot exit 0 (no FAIL), full boot on a copy of RPGTEST exit 0; staged under a new name,
installed with his world closed. **0.1.45 is installed**; RPGTEST is open at his flat space, no run on.

Open: the replacing of a skill (next, the rules' way); a loss's checkpoint, a trap and a run's end are not seen in
the game yet; the road's pictures are stand-ins; a run is not saved between sessions (`Run` has no save yet).


## 2026-12-12, 22:10 Central to 23:05: a fifth skill is a pick (0.1.46, 0.1.47)

His call (22:06 his time): "we can do replacing mechanic if learning new spell you can get rid of one for that one".
Done the rules' way, in the order the notes ask:
- **The d20 tab** (rev 426 to 428): a row in his calls, and "Four skills on the bar" under What a hero carries: the
  bar holds the Strike, four skills and the class power on keys 1 to 6; a level that brings a fifth asks which of
  the five to let go, the new one included; the new one takes the key of the one let go; gone for the run, and a
  loss back to a checkpoint takes the pick back with the level. Then "Four skills in the simulator" with the
  numbers below. `docs/design/d20-draft.md` refreshed from the tab (rev 428).
- **The model** (`rules_d20.py`): `CARRY=4`, `LETS_GO` (each class's pick), `known()` and `carried()`; a hero's kit is
  a function of its level, since the simulated player's pick is fixed. `SET=slice3` (`CARRY=0`) is the rules as they
  stood before; `results/d20/slice3/` holds their tables (`runs 60`, `fights 200` and `trace 1` under `SET=slice3`
  were compared with the committed model first, character for character). 3,690 checks (12 new, and slice3's trace).
  `tables_d20.py` has a parts row for the limit; the tables, the run lines and the run log are made again; the 50
  fight logs did not change (level 5).
- **Which skill the simulated player lets go**: counted first (600 runs, the skill each hero used least from level 9
  with every skill: the Tank's Taunt 10.1% of his actions, the Warrior's Rally 0.1%, the Healer's Circle 0.8%, the
  Mage's Explosion 2.6%), then measured: `tools/lets_go_d20.py` (1,000 runs a row, 26 rows) and its Java twin, the
  simulator's `letsgo`, which printed the same 26 numbers to the digit and then 20,000 runs a row in 7 minutes
  (`results/d20/lets_go.txt`). Every skill 67.8 and 66.9; the least used let go 67.0 and 67.0; the new one let go
  every time (what the bar showed before 0.1.46) 62.6 and 64.6; the least used is the best pick of each class or
  within a point of it (the Warrior's Shatter 68.0). Without a healer 58.4 and 63.4 (every skill 59.4 and 62.9).
  **No retune.** The 1,000-run tables show 65.1 and 65.4 for the same rules (`TablesTest` now holds them within 3
  points of the tab's 67.0, 67.0, 58.4 and 63.4).
- **The Java rules**: `Rules.CARRY`, `UnitDef.letsGo` (classes.json, from the model), `learned`, `letGo`,
  `carriedAt`, `carry`; `Unit.kit` settable; `Run.learning()`, `leave(skill)`, `settle(player)`; `enter` and `walk`
  refuse while a hero has a skill to let go; the checkpoint keeps each member's bar; `Player.leave` (default: the
  class's pick). `RunTest`: three new tests worked by hand (the question at level 9, a camp's question at 11, a hero
  met outside a run). The simulator's own run loops settle after the doors and after a rest.
- **The road**: step LEARN (one cell a skill, the new one last; its card and the ribbon "Let one skill go"; what each
  pick did, said once), before the doors or the potions. `RoadTest.theRoadAsksWhichSkillToLetGo`; `byRoad` and
  `UiMarkupTest` answer it. `/rpg skip <stage>` for testing: stages won by the rules alone up to that stage.
- 199 tests. 0.1.46: validation boot exit 0 (no FAIL), full boot on a copy of RPGTEST exit 0, installed with his world
  closed, and **seen in his game** (seed 3, coop, skipped to stage 16): the three heroes' questions, answered by
  clicks and by a key, and each hero's bar in stage 16's fight with the new skill on the key of the one let go. One
  fault: the card's "In its place" was cut to "In its pla..."; **0.1.47** says "Instead" (both boots exit 0,
  installed, looked at in the game). RPGTEST is open at his flat space, no run on, the hotbar on its first slot.

Open: the road's question has stand-in pictures for most skills (the Strike's), as the bar has; a run is not saved
between sessions; a loss's checkpoint, a trap and a run's end are still not seen in the game.

## 2026-12-12, 23:06 Central to Dec 13, 00:30: the plan, and a run that saves (0.1.48, 0.1.49)

His ask (00:06 his time): "whats next, need a plan, am going to sleep". The plan went to him in the chat (CLAUDE.md
has it, seven steps), with tonight's two items that need neither his screen nor his calls: (1) a run that saves, (2)
styles in the model. At 00:10 he offered control ("I could give you control right now you just wouldn't be able to
quit controlling then do it again"): the Claude app's window comes up over the game whenever control is taken. So
control was taken once: his world closed first (installs need no screen then), held while the save was built, used
to test it, and given back with the world closed at the main menu.

Built (tech notes, "A run that saves: 0.1.48 and 0.1.49"):
- `Rng.state()`; `Run.toJson`/`fromJson` (every field of a run between fights, `SAVE_VERSION` 1, refused in a fight);
  `Road.toJson`/`fromJson`, `stageNumber`. `RunSaveTest`: 24 whole runs read back at every question end as
  `Run.play`'s, field for field; `RunSavesTest`: the file written, read, set aside when unreadable, deleted.
- `world/RunSaves` (`runs/<uuid>.json` in the plugin's data folder, the world's `mods/Fragment_RPG`), written at every
  new question, deleted at the run's end; `/rpg run` goes on with it, `/rpg run new` replaces it, other words are
  refused while a run is saved; `/rpg stop` keeps it and (0.1.49) says where.
- 202 tests. Each build: validation boot exit 0, no FAIL; full boot on a copy of RPGTEST exit 0; installed with the
  world closed. **Seen in his game**: a run skipped to stage 7, the world left and opened again, a new run refused,
  the saved run going on at the same question with the same party and supplies, then level 4 and stage 7's doors.
  **0.1.49 is installed**; RPGTEST is closed (the game at its main menu), and a run is saved there at stage 7 (seed 3,
  coop) for him to try: `/rpg run`.

Open: a fight in hand is not saved (leaving in one goes back to the question before it); the plates' mana between
fights after a run goes on shows a fresh unit's (cosmetic).

## 2026-12-13, 00:30 to 02:15 Central: styles in the model, a proposal

The plan's step 2, its first half, which needs neither his screen nor his calls: styles in the model and the
simulator, nothing in Java or the game. Measured on 4,000 runs a row and written into the d20 tab (rev 436) as
"Styles in the simulator", with four questions for him at the end of the tab.

- **The model** (`rules_d20.py`): `STYLES` (0) and `START` (all 0); `STYLE_OF`, `STYLE_NAME`; a hero's style
  (`hero`, `started`, `wear`); each style's rule in `rolled`, `damage`, `attack`, `fight` and the Daybreak; deeds
  in a fight's result, counted from `STYLE_FROM` (10); `take_styles` after a won fight (the first of the pair whose
  deed was done, once a run; a loss's checkpoint takes it back); the Seer's two d20 rolled at a camp; counters of
  each rule (`res["st"]`). Second drafts behind keys, off: `BERSERK_BOTH`, `ICE_FROM`/`ICE_TO`, `FIRE_FROM`,
  `JUG_DMG`, `JUG_ARMOUR`. The default path is unchanged: 3,703 checks pass (13 new), the four named sets still
  play their traces, and `export_d20.py` writes the same Java data (`STYLES` held at 0, the rest unread).
- **The study** (`tools/styles_d20.py`; `results/d20/styles.txt`, `styles_fires.txt`): today 65.6 and 67.2; styles
  as the simulated player takes them 72.5 and 67.3; with the witch's chant too 64.3 and 58.9. Worn from the start,
  points against today: Crusader +11.3, Warden +6.5, Seer +3.9, Fire Mage +3.7 (+1.8 for the Mage with allies),
  Dawn Priest +3.6, Juggernaut +2.0, Ice Mage +0.8 (+2.1), Berserker -3.6. Second drafts: the Berserker with two
  dice against him only while under half his health +9.2 (never: +12.8); the Ice Mage's 13 to 15 also chill +5.0
  (+4.7); the Fire Mage's 11 to 15 burn +2.0 (+2.3); the Juggernaut keeping Taunt +1.3, a quarter more on his next
  blow for each hit +1.9, an Armour for the fight for each hit (three at most) +5.6. Deeds: five in 86 to 90% of
  runs at a median stage of 10 to 12, the Seer's and the Warden's at 17 (78%), the Juggernaut's in 51%. Taken: the
  Fire Mage in 60% of runs and the Ice Mage 35%, the Crusader 66% and the Berserker 30%, the Dawn Priest 85% and the
  Seer 4%, the Warden 52% and the Juggernaut 31%.
- **A fault in the first study, found and mended**: a pool worker plays several rows, and the rows after "styles,
  the chant" kept `STYLES` and `AURA` from the row before (the Fire Mage from the start showed 60.8 for the Mage
  with allies). The tool puts `D`, `K` and `LETS_GO` back whole before each row; the rows are now each the same
  whichever worker plays them (the rerun printed the first clean run's numbers to the digit). Nothing of the first
  study was reported.
- **The d20 tab** (rev 436): the section, the four questions (the Berserker, the Ice Mage, the Juggernaut, a style
  offered with "Not now"), and the lead and the order of work brought up to date (the d20 fight in the game since Dec
  12; a run that saves). `docs/design/d20-draft.md` follows by hand with the same text.
- **`parts.txt`** has a styles row ("styles, first deed taken": 70.8 and 67.2 on 500 runs, against the tuned row's
  64.8 and 66.8); every other row came out the same characters.

Open: his four calls; then styles in the Java rules and on the road (the event where the deed happens, the style on
the plate and the card, a record per player of the styles unlocked, a new run's choice), and a retune of the step
for each hero after the first, since styles lift heroes alone.

## 2026-12-13, 17:10 to 18:45 Central: Grimwilds, played and studied

Grimwilds came out on Dec 12. At 18:16 his time Angel said: "You go ahead and try to learn everything, ill let you
take as long as you want, am playing mage ... you learn the menus and all that even the movement. And we can apply
that learning to ours". I played on his PC (Roblox Player and the Game Bar granted), as his Wizard (level 9, race
Revenant), alone, with no vows. No code changed.

- **What was played**:
  - every hub menu;
  - one run on the Hallowed Road omen: five fights, an event, three camps, a gathering stop;
  - death at stop 7 of 13 to the Rootmaw, a mini-boss woken by the stop's noise meter, after 43 minutes;
  - the run's summary, the vows, and the Proving Grounds, where I cast all six Wizard spells at level 8.
- **Recordings**: two Game Bar clips in his Captures folder ("Roblox 2026-12-13 18-30-04.mp4", 4.3 GB, about 43
  min; "... 19-13-27.mp4", 2.1 GB, about 21 min). They are not measured frame by frame yet. The round timings in
  the write-up (a foe's action 1 to 1.5 s, a round of three actors 3 to 7 s) come from the recording's timer in my
  stills, ± 1 s.
- **Notes and stills** stay outside the repository, because they show another game's art and text:
  `/home/claude/grimwilds-study/notes.md` (49 sections) and `shots/` (199 stills) in the cloud workspace.
- **The write-up** is a new tab in the design doc, "Grimwilds study" (`0c7ed522-8688`, order a4), copied to
  `docs/design/grimwilds-study.md`. It covers:
  - the run's shape against ours: 13 roads a zone, camps after every night, 9.5 to 13.5 min for the daily road's
    best clears against our two hours a run;
  - the fight on the screen: telegraphs answered by Guard, objectives with a clock, weather, elites by affix, a
    guard link, the mini-boss's phases, words for every move and trait;
  - between fights: picks that say what they pair with, the camp on a bar of keys, crafting from drops, bounties,
    staged events, the gathering stop and its noise meter;
  - outside the run: the run's summary, vows as difficulty, the Proving Grounds, the bestiary, the tree's changes
    shown on the skill's card;
  - the Mage's mana in numbers (10 at every fight's start, 12 to 14 back a turn, 214 damage in 27 turns);
  - a proposed order (the run's summary first, then telegraphs, then objectives with a clock);
  - four names we share: Grit, Afterglow, Momentum, Daybreak.

  A check against the notes mended four figures before it was sent: foe health 6 to 34, the bolt 7.7 to 12.6 and
  the lance 13.7 plain and 12 to 24 overcharged, the elites' affixes as seen, and the daily road's speed (1.5x).
- **Driving Roblox on his PC** (for the next time):
  - **Clicks**: a click lands only after the game has seen the pointer arrive, so move in two or three steps, wait
    about a second, then click.
  - **Keys**: hold a key for 0.15 to 0.2 s. They are surer than clicks: 1 to 6, G, F, Q, E in a fight; Tab, K, H,
    T, R, L at camp; P, K, B, N, J, M, V, T, O in the hub.
  - **One key at a time**: the tools hold only one key, so a running jump cannot be done.
  - **Tooltips** stay where the pointer last arrived when it jumps (Angel's read); move in steps.
  - **Dropped connections**: his hotspot dropped the connection three times (error 277). Reconnect, then Play, P,
    "Your runs" and Continue resumes the fight where it was.
  - **A key that does nothing** may be a cooldown frozen by a status: read the cell.

Open: his three questions in the tab (which items go into the d20 draft and in what order; whether our run's length
is right; who renames Grit, Afterglow, Momentum and Daybreak); the clips measured frame by frame if the timings are
wanted; the game was left in the Proving Grounds, where nothing saves.

## 2026-12-13, 18:50 to 19:45 Central: styles taken, in the Java rules and on the road (0.1.50)

At 19:49 his time Angel said "Alright answered also thats only the first section after that final boss it takes
you to a new area sam skills and everything is kept just a lot harder mobs so its not only 10-13mins also in a party
everything takes longer aswell it was just you playing". In the d20 tab he had answered the four questions on
styles: the Berserker "Whatever you think best", the Ice Mage "Whatever you think", the Juggernaut "Whay you think is
best", taking a style "Sounds good"; and he added "One thing I wanted to say is keep these things malleable, if you
put a system to expand these/upgrade you know?". Read as: all four proposals taken; his note answered in the tab,
with a draft of styles that grow and one question.

- **Grimwilds tab** (rev 7) and its copy: a run is longer than the first zone (after its boss the run goes on with
  much harder foes, and a party takes longer); its open question on our run's length is answered.
- **The model** (`rules_d20.py`): `STYLES=1`, `BERSERK_BOTH=0.5`, `ICE_FROM=13`, `ICE_TO=15`, `JUG_ARMOUR=1`.
  Styles lift heroes and not allies, so the step for each hero after the first was retuned on 1,000 runs a value
  (`grid_d20.py`): without the retune four heroes clear 74.9 and the Mage with allies 66.6; `COOP_DMG` 0.22 gave
  68.5, 0.222 68.0, 0.223 66.9, 0.224 68.2, 0.225 65.2, 0.228 62.5, 0.24 59.6, 0.26 52.3 (the Mage alone is
  untouched by it). 0.223 is taken. `SET=slice4` plays the rules before styles; its tables are
  `results/d20/slice4/` (the committed ones, moved), and `runs 60`, `fights 200` and `trace 1` under it were the
  committed model's, character for character. `check_d20.py`: 3,707 checks pass (the Berserker's two dice only
  while hurt, the Juggernaut's Armour, the Ice Mage's 13 to 15 on a seeded Fireball, `SET=slice4`'s trace).
  `tables_d20.py` made every table again (about 25 minutes with the fixtures beside it); its parts have "no styles",
  "before styles" and "the styles' first drafts" in place of "styles, first deed taken".
- **The tables** (1,000 runs, two fails allowed; before styles in brackets): four heroes 66.9 (65.1), the Mage with
  three allies 66.6 (65.4), four heroes without a healer 66.1 (56.3), the Mage without one 62.5 (61.6). For four
  heroes act 1 is harder (its boss won 81.4% of the times it is met, 84.2) and acts 2 and 3 easier (act 2's boss
  95.2, 92.7): the step counts from stage 1, styles from stage 10. The party without a healer, a second Warrior in
  her place, gains most: two Crusaders cover each other. A full run takes 111.2 minutes (113.9).
- **The Java rules** (`dev.fragment.rpg.rules`): styles ported on the default path (tech notes, "Styles in the Java
  rules and on the road: 0.1.50"): `UnitDef.Style`, the numbers in `rules.json` and each class's pair in
  `classes.json` (`export_d20.py`); the dice, the reading, the deeds and the counts in `Dice` and `Fight`; the offer,
  "Not now", the Seer's camp and her two dice, `startIn` and the checkpoint in `Run`; a saved run's shape 2 (shape
  1 still read). The fixtures were made again from the model (50 fight logs, `run_lines.txt`, `run_log.txt`), and
  the Java rules equal it on all of them and on every table. The Seer's dice and the Crusader's smite fire by the
  model's player's rules for now. `StylesTest` (13 tests on loaded dice: each style's rule, the frozen swing, the
  spread, the offer and "Not now", the Seer's third camp, a style lost with the checkpoint, a starting style kept).
  `mvn -q test`: 215 tests pass.
- **The road and the stage**: a STYLE step after a win and after a camp (a cell for each style offered, its card
  in the rules' numbers, "Not now" last; skills' pictures until the art pass); `/rpg skip` stops at it; the stage
  says "Frozen N", "Smite N" and "Seer's N"; a hero's plate shows its style in place of "Hero".
- **0.1.50**: built, both boots on the PC exit 0 with no `FAIL`, staged as `FragmentRPG-0.1.50-a.jar` (sha256
  db785847...a17dd, checked on the device), installed with every world closed (0.1.49 to `FragmentDev/old_versions`).
  Not seen in his game yet.
- **The design doc**: the d20 tab (rev 537) has "Your calls on styles, as taken" (the three rules as taken, the
  retune and its table, what moved, what is in the game, his note answered with a draft of styles that grow), his
  answers marked as taken, the lead and the order of work brought up to date, and one open question; the main tab's
  Core rules row (rev 365) says styles are in the Java rules and the game. Both copies follow by hand.

Open: his question (styles that grow, measured or not); a record per player of the styles unlocked and a run
started in one; the Seer's dice and the smite as choices, if he wants them; 0.1.50 seen in his game (from stage 10:
`/rpg skip 10`, then a deed); the step for more heroes by act, for the bosses' pass.

**Later the same evening (19:45 to 20:05 Central): styles that grow, measured.** For his note, the d20 tab's draft
(ranks I to III, a rank each time the style's deed is done again in a later fight; the Seer's, a later camp) is in
the model behind `RANKS=1`, off (`widen`, `ice_rank`, `climb`; three checks, 3,710 in all; a parts row, appended to
`parts.txt` at 500 runs: 71.2 and 68.8). On 1,000 runs: four heroes 69.5 (66.9 without), the Mage with allies 66.1
(66.6). `tools/ranks_d20.py 150` (`results/d20/ranks.txt`): most styles end a run at III (with four heroes the Fire
Mage in 76 of 90 runs, the Crusader 86 of 94, the Warden 79 of 86), the Juggernaut at I in 26 of 33. So the climb
needs a count for each style. Nothing of it is in Java; the tab's question asks whether to go on with it.

## 2026-12-13, 20:05 to 20:45 Central: subclasses and spell upgrades, a proposal, measured

At 21:04 his time Angel proposed: "am thinking of taking that away and just having it like grimwilds, lets say you
do that them after the match is done you unlock that "style" "subclass" for future runes so instead of running mage
you run fire mage/ ice mage/ etc. After unlocking the specific requirement ... and just have in game run like spell
evolution/ Spell upgrade instead." My view went to him (a better design; a subclass should give something up; the
unlock deeds can be harder; upgrades at level-ups, the shape of his Dec 4 picks), and at 21:08 he said "Yes" to
writing it into the d20 tab as a proposal and measuring it. Nothing of it is in Java or the game; 0.1.50's styles
stand.

- **The model** (`rules_d20.py`), behind keys that are off: `TRADES=1` (a subclass from stage 1, `START`, gives up
  `TRADE`'s part; `template` drops a skill or moves one to level 1; `crusade_cover` for the Crusader's own cover) and
  `UPGRADES=1` (24 upgrades, six a class, in `UPS`: tags, ranks to III, effects through `ur`, `up_mult`,
  `heal_mult`, `shield_mult`, `flow_mult` and the rules' own numbers; every even level `pick_ups` offers three of
  use (`fits`), twice as likely for a tag held or the subclass's, and the simulated player takes the first of
  `UP_PICK`'s order). `make_party` wears a run's styles and upgrades before carrying what a member had (the same
  bytes on the default path: every trace and set check passes). `check_d20.py`: 3,716 checks pass (the prices, three
  upgrades). Two parts rows appended at 500 runs (upgrades 81.6; four subclasses with prices 65.8).
- **Subclasses** (`tools/subclasses_d20.py`; `results/d20/subclasses*.txt`): measured against the plain classes with
  no style during a run, the rest of the party plain, 1,000 runs a row. Alone, without a price, up to +10.4 (the
  Crusader). First prices: three were far off and got second drafts. Taken: the Fire Mage gives up Earth Armor, the
  Ice Mage Fireball (Frost Bolt from level 1), the Berserker 2 Armour, the Crusader Payback with his cover at +1, the
  Dawn Priest Circle, the Seer her flips, the Warden and the Juggernaut Grit: all within 2 points alone; beside the
  upgrades the Crusader +4.9, the Juggernaut +3.1, the Warden +2.5. Whole parties of subclasses: 78.9 (Fire Mage,
  Crusader, Dawn Priest, Warden) and 66.9 (Ice Mage, Berserker, Seer, Juggernaut), so they add up past their parts.
- **Spell upgrades** (`grid_d20.py`, `tools/upgrades_d20.py`; `results/d20/upgrades*.txt`): at today's numbers with no
  style during a run, 59.8 to 80.9 for four heroes and 65.4 to 74.1 for the Mage with allies. Retuned: enemies x
  1.04 (1.86, 2.13 for a boss) and 25% for each hero after the first: 67.2 and 67.0, a full run about 105 minutes.
  The simulated player picks by a fixed order, so six upgrades it never takes.
- **The d20 tab** (rev 543): "Subclasses and spell upgrades: a proposal" (his words, the subclasses with their
  prices and numbers, the 24 upgrades, what was measured, what it changes), his ranks question marked answered by his
  word, three questions (the prices, the deeds, the upgrades), the lead and the order of work. The copy follows.

Open: his three questions; a second pass on the prices with whole parties of subclasses; a stronger rule for the
Fire Mage, if he wants one; then, if he takes it, the model switched over and the Java rules, a record per player of
subclasses unlocked, the pick as a run starts, the upgrade pick on the road.

## 2026-12-15, 22:48 to 23:40 Central: tools and research by a swarm (nothing installed, no code changed)

Angel, 23:48 his time: "Been watching YouTube, and scrolling seen a few ai videos and made me realize I wasent doing
the best, so I want you to find 15 skills/ repos that you think would really help for this. And also research
material, download images inspect all of that, swarm if you can. Alright?" Read as: FragmentRPG and the way it is
built; a list he can act on; nothing installed without his word.

- **The swarm**: seven research agents on Opus, one a lane (Claude skills and setup; the Hytale modding ecosystem;
  art, effects and open asset packs; turn-based interfaces and hit feel; game-systems references for the open
  decisions; testing, speed, CI and the loop through the game; MCP servers and workflow tools). Each read its
  candidates without running them, wrote a report and kept a manifest of what it downloaded. 44 to 114 tool calls and
  6 to 9 minutes each; about 1.64 million tokens between them. One agent waited some minutes on a permission prompt
  for a web page it had composed the address of; the others were then told to fetch such addresses from the shell.
- **Checked by me before anything was written down**: Anthropic's docs pages for every setup claim (CLAUDE.md under
  200 lines, the 40,000-character warning, imports, skills' limits, what cloud sessions and Project threads load,
  hooks only with one repository, OpenJDK 21 in the image, subagents loading CLAUDE.md); the sources jar on
  maven.hytale.com for 0.8.1 and 0.8.2 (200, 11.6 MB each) and the repository's five versions; Update 8's and Update
  9's notes in the saved pages (the scheduler, the sources jar, Java 27, the `Group` field, key bindings, particles);
  both plugins' manifests (`Group: Fragment`) and their `Compat` classes; `DataTest` (it scans the rules folder only;
  the stage package is clean today and unguarded); a clone of every pick for its licence file, last commit and the
  files that matter; the red flags of four left-out tools in their READMEs; registry versions (ArchUnit 1.5.1, PIT
  1.31.0, JaCoCo 0.8.16, Hypothesis 6.176.1, icepool 2.2.2, OBS 33.0.3); the exact dice table by arithmetic; the art
  post's date and author; every link of the tab (56: 40 answer the shell, 13 GitHub pages proven by clone, 3 by fetch).
  Not confirmed by me and said so in the tab: Context7's Hytale entries (its search refused both checks for rate
  limits) and the server manual's "last five releases" (the page refuses the shell).
- **Looked at**: all 104 downloaded pictures and archives, most as contact sheets: 18 pictures of Hypixel's art post,
  36 Steam store screenshots of 18 turn-based games, 12 icon silhouettes, the galleries and sheets of the effect
  tools and packs. Copyrighted ones were studied for layout and rules only.
- **The doc**: a seventh tab, "Tools and research" (file 5081fd9e-c578, body e1d0d08e-57d7, rev 19): the 15 picks
  (adopt: Hytale's sources and docs, HytaleModding/site for the `.ui` reference, skill-creator, two skills of
  superpowers rewritten as ours, ArchUnit, icepool, GitHub Actions, game-icons; try: spritefx's measures, PIT with
  JaCoCo, Hypothesis, claude-md-management once, OBS; read only: the official Blockbench plugin, HyUI), our own setup
  against the docs with ten project skills proposed, what was left out and why, four research sections, what was
  downloaded, the next steps with what each needs from him, three open questions. Copy:
  `docs/design/tools-and-research.md`.
- **The repo**: the copy; tech notes, "Hytale's own sources and docs, Update 8 and what Update 9 changes"; one
  paragraph, one table row and the tab count in CLAUDE.md. No source, test, asset or build changed. The downloads
  (2.0 GB: about 50 shallow clones, 437 saved pages, the pictures) are in `/home/claude/research-2026-12-15`, outside
  every repository.

Two things for the next session that uses agents: an agent's WebFetch on an address that did not come from a search
can wait on the owner's approval, so the prompt should say to fetch those from the shell; and the GitHub API answers
only for the session's own repositories, while `git clone` of a public repository works.

Open, all his: whether the next session slims CLAUDE.md into project skills (step 1 of the tab's table); a Java 27 in
the VM before Update 9; whether to look into SpriteCook or leave generated art out; and, as before, the three
questions on subclasses and spell upgrades in the d20 tab.

## 2026-12-15, 23:35 to 23:50 Central: CLAUDE.md cut to what every session needs; thirteen project skills

Angel (Dec 16, 00:35 his time): "Yes do that, then reevaluate everything. ... Swarm if you can. After you do all that
just go with your gut dont ask me questions just keep building. Get more references. Either keep going untill you run
out of usage or I stop you ... Can't gointo hytale cause of that overlay you pop up with I wont be there to minimize
it. So after this dont ask me for perms cause I wont be awake". "Do that" was the last reply's question: slim
CLAUDE.md to about 200 lines and write the project skills. His whole message, how it was read and the three defaults
told to him are in `docs/status.md`. This entry is the first piece; the review and the building get entries of their
own.

- **CLAUDE.md**: from about 106,000 characters (940 lines) to about 10,300 (130 lines). It keeps what the game is,
  the two links, how a session starts (the status file, the log's last entry, the skill, the doc), the skills' table,
  a short doc table, the build and check commands, the rules that hold in every session, how to work with Angel, and
  the working split. Anthropic's docs ask for under 200 lines a file; every agent started from this repository
  carries the file, so the cut is paid back at each one.
- **Nothing was thrown away.** A script moved the old text word for word: the dated story to `docs/history.md`
  (about 67,000 characters), the whole "where to read" table to `docs/index.md`, and the standing procedures to a
  `reference.md` beside the skill each belongs to (eight files, about 28,000 characters). A second script then looked
  for every line of the old file of 40 characters or more in the new files: 12 were not found word for word, all of
  them lines the new CLAUDE.md says again in its own words (two were put back in full: the rule on art after the
  game, and the other repositories).
- **Thirteen skills** under `.claude/skills/`, each a `SKILL.md` with a description that says when it applies:
  `change-rule`, `tune-balance`, `ship-build`, `drive-fight`, `new-hit-effect`, `fight-interface`,
  `stage-and-camera`, `hytale-facts`, `mock-tools`, `sync-design-doc`, `log-session`, `verify-before-done`,
  `debug-root-cause`. The last two are our own rewrites of two skills of obra/superpowers (MIT), with this project's
  proofs: tested, booted, installed and seen in his game are four claims. Every file a skill names was looked up in
  the repository by script.
- **`docs/status.md`**, new: what is installed, what is built and not installed, what waits on Angel, what Claude
  decided without him, what is next. Rewritten whole each session (the `log-session` skill). A session now starts
  there.

No source, test, asset or build changed. Not done and noted: no hooks and no `.claude/rules` (a repository's hooks do
not run in a session with several repositories, which this one is); the skills' descriptions were not measured with
skill-creator's trigger tests.

## 2026-12-15, 23:50 Central to 2026-12-16, 05:40 Central: the review by eight lanes, safety nets, two build agents (nothing installed)

The same word of Angel's as the entry above ("then reevaluate everything ... Swarm if you can ... go with your gut
dont ask me questions just keep building. Get more references."). The usage limit stopped all work at about 01:00
Central, mid-build; he wrote "Continue" at 05:13 Central (06:13 his time) and the work went on.

- **Safety nets** (commits `fc8e57e`, `81ec470`). `ArchTest` (ArchUnit 1.5.1, test scope) reads the compiled classes:
  rules and stage touch no Hytale and no world class, with a control that the reader does see the world side's lean
  on Hytale. `rules/tools/odds_d20.py` works every roll's odds out with icepool 2.2.2 and its own reading rule:
  14,688 rolls, 0 differ from `rules_d20.chances`; `table` prints the chance to hit by the face needed.
  `.github/workflows/checks.yml` runs `mvn test`, `check_d20.py`, the export check and the odds on a push that
  changes code, rules or assets; its first run on GitHub was green. `export_d20.py` holds `RANKS`, `TRADES` and
  `UPGRADES` at 0 (a fresh export had written them into `rules.json`, which the Java rules refuse) and has `--check`.
  Read in this session: `mvn -o -q test` exit 0, 221 tests, 0 failures; `check_d20.py` 3,716 pass, 0 fail.
- **The review.** Eight Opus agents, one lane each: the core loop measured (26 parties at 1,000 runs, the acts,
  one key off at a time, the die by act, where runs are lost), classes, growth, elements, enemies, how a turn looks,
  the run and co-op, the code. One lane stalled on a WebFetch approval nobody could give; it was stopped and started
  again with WebFetch forbidden, and every other lane was told the same. Their files are in
  `docs/review-2026-12-16/` (reports, specs, sources, the core lane's `numbers.md`, 40 subclasses as a csv).
- **The calls**, made from the lanes' specs and marked as Claude's of Dec 16: the design doc's new tab "The review
  (Dec 16)" (file `7b41f8c2-3a38`, body `a421a696-b515`, order a01, rev 15), copied to
  `docs/design/review-2026-12-16.md`. Its numbers were read in the core lane's own tables, each beside its command.
  The findings that change the plan: only the two test parties are balanced (a Tank with three allies clears 18.2%,
  Tank and Healer with two allies 3.7%); the first boss is the wall (81.4% won as met, 98.2% in act 3); the
  sidestep, which fires by itself, is worth 24 and 41 points while each chosen power is worth 1 to 3; the Warrior is
  the starved class (15.1% of his act 1 turns), not the Mage; 16 of the 24 proposed upgrades are a percentage only.
- **Read in the game's files** (0.8.1, in place): six essences (fire, ice, lightning, life, void, water), the crystal
  golems, the role names of each faction, and five server packets for camera sequences, the boss bar, floor cracks
  and stopping particles. Tech notes, "Names read in Assets.zip and the server jar on 2026-12-16".
- **Two build agents**, each in its own git worktree, cut off by the usage limit and resumed at 05:15 Central:
  `night/j1` (Java hardening; two commits so far) and `night/m1` (the model's refactor to parameters with
  modifiers; nothing committed yet). Neither is merged; `docs/status.md` says what each does and how to check it.

Nothing is installed and no rule of the game changed. Open: everything under "Next" in `docs/status.md`.
A lesson: a swarm plus two builders used a whole five-hour window; the next window goes to building first.

## 2026-12-16, 05:15 to 05:50 Central: 0.1.51, the hardening, installed (booted, not seen)

Angel's "Continue" (06:13 his time) restarted the work after the usage limit.

- **Merged `night/j1`** (nine commits by an Opus agent in its own worktree; its report is
  `/home/claude/review-2026-12-16/code/J1-REPORT.md`): `ExportIsCurrentTest`; saves that survive growth (the tally read
  takes a shorter list; golden v1 and v2 saves made by the code of their day; a save shape v3 that names everything by
  id, read through a chain of migrations; `SaveGrowthTest`); `stage/Profile` and `world/Profiles`, a file per player
  for styles unlocked and deeds counted; `/rpg win`, `skip`, `check`, `stage`, `look` behind `fragment.rpg.admin`
  with the group `hytale:WorldEditor`, as the fishing plugin's admin commands are; `speed` and `calm` per player; no
  input after a fight stopped and one tick waiting at most; a fight refused within about 40 blocks of a running one;
  `FxIdsTest` (the review's claim that an effect needs an `Id` field was wrong: the id is the file's name).
- **Checked before the merge and the install**: the diff read for anything out of place (none); in RPGTEST's
  `permissions.json` on the PC, Angel's user is in `hytale:Admin`, so the testers' tools stay his.
- **0.1.51**: `mvn -o -q package` exit 0 with 261 tests, 0 failures (221 before the merge); jar 5,976,340 bytes,
  sha256 `4a4695f35a081abd92ed5452d1ace2f11f3a5807b84b11caf8e2add9e3a93ce2`, the same on the PC. Validation boot:
  exit 0, no FAIL. Full boot on a copy of RPGTEST: exit 0, `Loaded pack: Fragment:RPG`, the plugin's own line
  `FragmentRPG 0.1.51: ...`, `Enabled plugin Fragment:RPG`, `Shutdown completed!` (the one warning that names us,
  "Skipping pack at Fragment_RPG", is the plugin's data folder and was there in 0.1.50's boot too). Every world's
  newest log ended with "Shutdown completed!". Installed as `UserData/Mods/FragmentRPG-0.1.51.jar`; 0.1.50 moved to
  `UserData/FragmentDev/old_versions/`. **Not seen in his game.**
- Also since the last entry: the simulator takes any party written out and `study` plays the review's 26
  (`25b78ed`); which allies fill the seats moves a party by up to 40 points (Tank and Warrior with Bear and Owl
  30.1%, with two Wolves 69.4%; Tank and Healer with Bear and Owl 3.7%, with two Wolves 41.2%: 1,000 runs each).
  The first card pool is written as data with the meaning of every field (`rules/content/cards.json`,
  `docs/prompts.md`); nothing reads it yet. Prompts for the elements and the balance pass are in `docs/prompts.md`.

Open: `night/m1` (the model's refactor) is still running; then the cards. `docs/status.md` has the order.

## 2026-12-16, 05:50 to 08:25 Central: 0.2.0, the cards, installed (booted, not seen)

The same night's word of Angel's. Two Opus agents built from written prompts, each in its own worktree, one on the
model and one on Java; the main session wrote the pool and its spec, measured, merged, and shipped.

- **The model's refactor** (`night/m1`, five commits, `M1-REPORT.md`): name tables became fields of skills and
  creatures; the run's state is kept per seat (each member's own Step In and Vigil; two of a class now play right);
  `param(u, key)`, `ustat`, `sparam` over `u.mods`; the Dec 13 upgrades and the subclass prices as data. Every fixture
  byte for byte, and the proposal keys printing the same characters as before, except `coop-nh` (two Warriors had
  shared one upgrade entry).
- **Java's twin** (`night/j2`, `night/j3`; `J2-REPORT.md`, `J3-REPORT.md`): state per seat, `Param`, subclass prices
  (`TRADES`) held to the model by `run_log_trades.txt`, and the run's first question in three levels (`firstQuestion`:
  0 never, 1 only "start as", 2 also the class and the companions). Two Tanks with a Mage and a Healer went from
  56.5% to 66.0% once the second Step In worked (200 runs, the agent's reading).
- **The cards** (`rules/content/cards.json`: 28 cards, five upgrades and two knots a class, and four evolutions;
  `docs/prompts.md`, "Growth as data", has every field). C1 in the model (`C1-REPORT.md`): the loader, `paint` with
  twelve verbs, the offer and the pick with their draws in a fixed order, evolutions and their deeds, `CARDS`.
  C2 in Java (`night/j4`, `C2-REPORT.md`): `Cards`, `CardRun`, `Paint`, the road's CARDS and EVOLVE questions from
  the pieces the learn and style questions use, a painted card said over its holder, save shape 6 with migrations
  from every older shape. One fix of the pool after C1's notes: Quake Blow's rider is read 3 lower (its `chance` had
  made it sure).
- **Measured** in the model, 1,000 runs: with the cards at the enemies' numbers of Dec 13, four heroes clear 70.2%
  and the Mage with allies 71.8%; with enemies 2% harder (`NORMAL.dmg` and `MINIBOSS.dmg` 1.826, `BOSS.dmg` 2.091)
  67.7% and 66.4%. That is the set `play`, which the game plays; the model's defaults are unchanged for now. Read
  again in the Java simulator on main, `tune 1000 play`: 67.7, 66.4, without a healer 65.1 and 63.2. One class alone
  is not balanced: the Warrior with Bear, Wolf, Owl 58.8, the Healer with Bear and two Wolves 41.8, the Tank with
  two Wolves and the Owl 36.3. So `firstQuestion` ships at 1 and the class question waits for the balance pass.
- **0.2.0**: on main after the merge, `mvn -o -q package` exit 0 with 343 tests, 0 failures; `check_d20.py` 3,773
  pass, 0 fail; `export_d20.py --check` current for six files; `odds_d20.py` 0 differ. Jar 6,054,388 bytes, sha256
  `9a80061d06048b49faea4676867cdb5b5efe9f01299c41c0a6d1b17b30b12ef0`, the same on the PC. Validation boot exit 0, no
  FAIL. Full boot on a copy of RPGTEST exit 0 with `Loaded pack: Fragment:RPG`, `FragmentRPG 0.2.0: ...`, `Enabled
  plugin Fragment:RPG`, `Shutdown completed!`. Every world's newest log ended closed. Installed as
  `UserData/Mods/FragmentRPG-0.2.0.jar`; 0.1.51 moved beside 0.1.50 in `FragmentDev/old_versions/`. **Not seen in
  his game**: the two questions, the card's word over its holder and a painted crit are proven on our own layout
  arithmetic and against the game's command builder only.
- **Not done, on purpose**: `play` as the model's default (it moves every default fixture); pictures for the cards
  (each shows the Strike's picture); the twelve other cards and eight other evolutions of the review's pools.

Open: `night/m1` goes on with the elements and the balance keys in the model. `docs/status.md` has the order.

## 2026-12-16, 08:25 to 10:40 Central: 0.2.1, evolutions that can be reached, installed (booted, not seen)

The same word of Angel's. The usage limit stopped the session a second time at about 08:55 Central, with the build
made and not yet staged; he wrote "Continue" at 11:33 his time (10:33 Central), read as: go on, still no questions.

- **What was wrong.** Under the set `play`, four heroes reached 0.28 evolutions a run and the Mage with allies 0.01.
  An evolution asked for a card at rank III and a deed, and Quake Blow's deed (Buffets laid by the Warrior) almost
  never happens.
- **The fix is data** (`rules/content/cards.json`): each of the four asks for its card at rank II; Glacier Lance
  also for one chilled enemy killed, Noon Smite for two undead smitten, Quake Blow and Bell Ringer for no deed; the
  four gating cards (Frostbite, Heavy Hand, Radiance, Shield Slam) weigh 2.0 in the simulated pick. Read after the
  retune with `cards_d20.py 300 coop solo SET=play`: 1.77 and 0.26 evolutions a run, knots 1.18 and 0.31, no dead
  offer, no empty offer.
- **The set `play` retuned** in the Java simulator, 3,000 runs a row (four heroes, the Mage with allies): enemies at
  1.826 / 2.091 gave 70.9 and 68.7; at 1.844 / 2.112, 67.4 and 65.7; chosen `NORMAL.dmg` and `MINIBOSS.dmg` 1.832,
  `BOSS.dmg` 2.098 with `COOP_DMG` 0.227: 67.8 and 66.0, without a healer 68.8 and 61.7. The model's defaults are
  untouched.
- **Fixtures and tests.** `run_log_cards.txt` (9,756 lines, 13 evolutions in it) and `run_lines_cards.txt` remade by
  their tools. Two tests had been bound to a seed or a length and failed on the new fixtures: `TablesTest`'s guard
  on the cards' run log (`> 10000` lines, now `> 5000`) and `PaintCueTest` (it asked for seed 4's "Mage's
  Frostbite"; it now plays seeds 1 to 40 until three different cards were said). Neither was a rule fault: Java
  prints the remade fixtures line for line.
- **0.2.1** (commit `3d551a5`): `mvn -o -q package` exit 0 with 343 tests, 0 failures; `check_d20.py` 3,773 pass,
  0 fail; `export_d20.py --check` current for six files; `odds_d20.py` 14,688 rolls, 0 differ. Jar 6,054,409 bytes,
  sha256 `3e3ca0073dacbc851ba00fee5b9b659aa3f071c0cbcc8c52f6d6bfc0864719d0`, the same on the PC. Validation boot
  exit 0, no FAIL line (that log names no mod, in this build or the two before it: the full boot is what shows ours
  loading). Full boot on a copy of RPGTEST exit 0 with `Loaded pack: Fragment:RPG from FragmentRPG-0.2.1-a.jar`,
  `FragmentRPG 0.2.1: ...`, `Enabled plugin Fragment:RPG`, `Shutdown completed!`; its six SEVERE lines are the
  server's own "Reallocate" notes, the same six as 0.2.0's. Every world's newest log ended closed. Installed at
  10:37 Central as `UserData/Mods/FragmentRPG-0.2.1.jar`; 0.2.0 moved to `FragmentDev/old_versions/` beside 0.1.50
  and 0.1.51. **Not seen in his game.**
- **The elements in the model, second pass** (`night/m1`, head `af3c314`, not merged; `E1-REPORT.md`, "After the
  follow-up"): second picks for weak and resist, `REACT_STRIKE` (0: a plain Strike sets nothing off), `ALLY_ANSWER`
  0 by default, a deed counter `kills:<skill name>` for evolutions. The agent's reading at 500 runs, four heroes
  and the Mage with allies: base 68.8 and 66.6; `ELEMENTS=1` 67.8 and 53.2; with `REACT=1` 69.2 and 49.0. The Mage
  alone loses 17 points to resists, which is the first thing the balance pass has to mend.

Open: the Java port of the elements (`night/j5`) was cut by the same stop and resumed at 10:34 Central.

Lesson: a test that names what one seed does breaks at the next retune. Bind it to the rule: search seeds, with a
bound, until the thing happens.

## 2026-12-16, 10:40 to 12:45 Central: 0.3.0, the elements, enemies that read the party, the full pools, the class question (installed; booted, not seen)

The same word of Angel's ("Continue", 11:33 his time), read as before: keep building, no questions.

- **Who built what.** Two Opus agents, each in its own worktree, from written prompts; the main session wrote the
  specs, measured, changed the elements' rules, tuned, merged and shipped. Reports in
  `/home/claude/review-2026-12-16/code/`: EJ (the elements and the balance keys in Java, `night/j5`), EU (weak and
  resist where the player chooses, `night/j6`), C3 (the rest of the pools in the model, `night/m2`; spec in
  `docs/prompts.md`, last section), C4 (the same in Java, `night/j7`), TT (Thread Turner on a covered attack,
  `night/m3` and `night/j8`). Each merge: the diff read, then every check on main.
- **The elements, second draft.** As first built (a weakness: status sure and half the mana back; a resist: half
  damage and no status) they cost the Mage with allies 16 points and four heroes 3 (1,000 runs, Java, the set of
  0.2.1: 64.8% to 48.7%, 68.8% to 66.0%). Four of the six resists fall on her fire and ice. A panel of ten variants
  showed the stopped status was the larger part, the halved damage the smaller, and that an Icebreak keeping the
  Chill changes nothing. Now: `WEAK_DMG` 1.25 (a weakness does a quarter more) and `RESIST_RIDER` 0 (a resist
  leaves the status alone); the first draft is those two keys at 1.0 and 1.
- **Enemies read the party.** Measured: 63 parties at seven to nine enemy strengths, 500 runs each, and for each
  the strength at which it clears 66%. Under the old rule (enemies grow by the number of heroes) a Tank alone with
  Bear, Wolf and Owl cleared 14.9%, a Healer 38.6%, the Warrior 58.5%, the Mage 64.8%. Findings: the number of
  heroes is right to first order; what an ally is worth depends on the hero (two Wolves and an Owl are the Tank's
  best company and the Mage's worst), so no sum of weights fits a hero alone; a party short of damage needs enemies
  with less health more than enemies that hit softer (at the old health step the Tank's and the Healer's runs
  alone took 142 to 207 simulated minutes against the Mage's 100 to 117). So: `SEAT_W` for several heroes (Tank
  0.68, Warrior 1.08, Mage 1.30, Healer 0.94, an ally -0.20, fitted to the eleven parties with no class twice),
  `SEAT_STEP` 0.267, `SEAT_LONE` (a number for each of the sixteen parties the companions question offers, by
  measuring and two rounds of correction), `SEAT_HP_LOW` 1.0 (under a weight of 1 the enemies lose health in step,
  never under a quarter). With them `GUARD_SIDE`, `STRIKE_FLOW_BY.Warrior` 1.5, `BOSS1` 0.88 and `FRONT_STAND`, each
  measured alone first (Guard's sidestep +5 to +8 points for every party, the Warrior's flow +4.5 for him alone,
  the first boss +5 for a hero alone, the stand nothing for these parties).
- **The readings of what is installed** (Java simulator on main `ebf54c9`, `tune 2000 play`): four heroes 65.8% in
  106 minutes, without a healer 62.5%; the sixteen parties of a hero alone between 65.3% and 70.8% (Tank 67.2, 68.9,
  66.8, 70.8; Warrior 66.2, 66.5, 66.5, 66.8; Mage 66.8, 68.6, 65.3, 67.1; Healer 67.8, 65.7, 66.3, 66.8, in the
  order Mixed, Wolves, Pack, Bears), their runs 96 to 187 minutes (the Healer's 129 to 187). At 1,000 runs: two
  heroes with Bear and Owl 63.7% to 73.2% but Tank and Healer 47.9%; three with a Bear 59.6% to 79.2%; of the
  twelve four-hero parties with a class twice, six between 59% and 71% and six under 45% (two Mages with a Tank and
  a Healer 21.7%; a Mage, a Warrior, a Mage and a Healer 1.9%). Of the review's 26 other parties 18 are now between
  55% and 75%; under 0.2.1's numbers 11 were.
- **Two faults the work found.** A fight can be won with nobody standing (the last enemy burns down after the last
  member fell); the simulated player's drinking then asked for the weakest of nobody, an exception in Java's
  simulator and the model's `min()` of nothing. Both drink nothing now; the game's own road already passed the
  potions by. And Thread Turner on a covered attack read the turned roll without the cover (in the model the turn
  then never happened; the Java agent saw it while porting): a turned roll now keeps the terms it was made with.
- **The pools are whole**: forty cards and eight evolutions; Second Sight and Thread Turner ask with the flip's
  card and ribbon. **The class question is on** (`firstQuestion` 2 in `stage.json`).
- **0.3.0** (commit `ebf54c9`): 386 tests, 0 failures from fresh reports; `check_d20.py` 3,843 pass, 0 fail;
  `export_d20.py --check` current; `odds_d20.py` 14,688 rolls, 0 differ; the six fixtures of the played set made
  again by their tools and printed by Java line for line. Jar 6,080,320 bytes, sha256
  `08457e7d97fbd40ecfbb01fa16fe1405a9f061557623c895df780c162db4eb61`, the same on the PC. Validation boot exit 0, no
  FAIL line. Full boot on a copy of RPGTEST exit 0 with `Loaded pack: Fragment:RPG from FragmentRPG-0.3.0-a.jar`,
  `FragmentRPG 0.3.0: ...`, `Enabled plugin Fragment:RPG`, `Shutdown completed!`. Every world's newest log ended
  closed. Installed at 12:36 Central as `UserData/Mods/FragmentRPG-0.3.0.jar`; 0.2.1 moved to
  `FragmentDev/old_versions/`. **Not seen in his game**: the class and company questions, Weak and Resists on the
  plates, the reactions' names, the two new asks.

Open: no fixture yet holds Java to the model for a hero alone under a weight of 1 (asked of the Java agent with
the Ranger's port, `night/j9`); a class twice in a party; the Healer alone is slow; `play` is still not the model's
default; the cards and three classes' skills still show the Strike's picture.

Lessons: two halves that look alike on paper need not cost alike, so measure each half before mending (the
resist's status against its damage). And look at what a fit leaves over before believing it: the first weights
failed because an ally's worth depends on the hero beside it, which the leftovers showed at once.

## 2026-12-16, 12:45 to 13:15 Central: 0.3.1 tested and not staged; stopped at Angel's word

Angel, 14:11 his time: "Can you get to a good stopping point, usage limit is avout to be reached. I will let you
know when to continue". Read as: finish what is in hand, start nothing, stop the agents, write down where it stands.

- **Merged into main**: `night/j9` (a fixture for a hero alone, `run_lines_lone.txt`, 500 lines, where Java and the
  model agreed at the first run; the Ranger's core in Java behind `RANGER=0`, rules and simulator only, with her two
  fixtures) and `night/k1` (46 kit pictures by `design/render/paint4.py`: the four classes, two Strikes, every hero
  skill that showed the Mage's staff, thirteen card-tag marks; a card shows its skill's picture or its tag's).
- **A fault her first reading showed**: a lone party the table does not name fell back on the weights' sum (fitted
  to several heroes, an ally -0.20), so a Ranger alone weighed 0.4 and cleared 1,000 of 1,000 runs. Such a party now
  weighs a plain 1 while the table is in use. No party the game offers was touched.
- **A small one from looking at the pictures**: with the elements on, Mend's card said "Arcane", which is a look
  and no element. A move's card now names the element the rules give it, or none.
- **0.3.1** (commit `da2d27f`): 401 tests, 0 failures from fresh reports; `export_d20.py --check` current;
  `check_d20.py` 3,859 pass before the pictures' merge (which touches no rule). Jar sha256
  `263abc13e4009b5e14b16c2669791224ee5baf6c92a8c554473d1dd2ff7154ad`. **Not staged, not booted, not installed**:
  0.3.0 is what is in his game.
- **Stopped**: the model agent on B1 (the Omen and the bosses' tricks, `night/m5`, two commits, no report yet).

Open: stage, boot and install 0.3.1; finish and merge B1; the Ranger's cards (C5, C6). `docs/status.md` has it all.

## 2026-12-16, 16:17 to 16:30 Central: 0.3.1 installed (booted, not seen); two new agents

Angel, 17:17 his time: "Continue". Read as: the same mandate, no questions.

- The state after the pause was as written: main clean at `ea88a6e`, the jar's sha256 unchanged, `check_d20.py`
  3,859 pass, `odds_d20.py` 0 differ, `export_d20.py --check` current; no new session in his game's logs.
- **0.3.1 shipped**: sha256 `263abc13e4009b5e14b16c2669791224ee5baf6c92a8c554473d1dd2ff7154ad` the same on the PC;
  validation boot exit 0, no FAIL line; full boot on a copy of RPGTEST exit 0 with `Loaded pack: Fragment:RPG from
  FragmentRPG-0.3.1-a.jar`, `FragmentRPG 0.3.1: ...`, `Enabled plugin Fragment:RPG`, `Shutdown completed!` (its one
  warning, "Skipping pack at Fragment_RPG: missing or invalid manifest.json", is the save's own data folder and is
  in 0.3.0's and 0.2.1's boot logs too); every world's newest log ended closed. Installed at 16:21 Central as
  `UserData/Mods/FragmentRPG-0.3.1.jar`; 0.3.0 moved to `FragmentDev/old_versions/`. **Not seen in his game.**
- The agents of the earlier windows could not be resumed ("no saved settings"), so two new ones were started with
  whole prompts: B2 (the bosses' tricks into Java, `night/j10`) and C5 (the Ranger's cards in the model, `night/m6`).

## 2026-12-16, 16:30 to 18:20 Central: 0.4.0, enemies that ask for an answer, installed (booted, not seen); the Ranger's cards merged

No new word from Angel: the mandate of 00:35 and his "Continue" at 17:17 (his time) stand, read as before.

- **Merged into main** (each read as a diff, then every check run here): the Ranger's nine pictures (K2, `682ef1e`);
  the enemies that ask for an answer, B1 to B3 (`c84ff41`) and B4 (`871b3d3`); the Ranger's ten cards and two
  evolutions, C5, C5b and C6 (`5294f74`). The reports are `/home/claude/review-2026-12-16/code/B2-REPORT.md`
  (B1 to B4) and `C5-REPORT.md`.
- **What B1 to B3 built** (behind keys): the Omen (a move shown with a wind-up and Brace pips, one roll against
  Ward, broken by pips or a Stagger), the Brute's Bloat and Burst, the Chieftain's Earthsplitter and Bloodrage, the
  Ghoul's sure Numb, the witch's told Chant, with text-only cues through the shipped HUD's pieces. B3 mended three
  faults B2 found: an Omen rolled the lower of two dice from the front rank, Burst could not be broken by hits, and
  the simulated player answered an Omen before saving a dying member.
- **What measuring then showed** (Java simulator, the four keys on, six parties, 1,000 to 2,000 runs a party):
  as built the six averaged 53.7% (the played set without the keys 66.2%). A player never made to Guard: 55.1%.
  Guarding more readily was worse still (the Tank's company 45.0% when it guarded every Omen). Only a third of an
  Omen's blows could meet a Guard at all, because Bloat put Burst over a move already shown and it landed before
  anybody acted. That also broke Angel's standing call (intent shown a turn ahead). Tried with trial switches in
  the exploration tree before anything was built: Burst told a whole round ahead 59.4%; and an Omen only grazing a
  Guard 62.2%.
- **B4** (Claude's call, Dec 16): Burst is the Brute's next showing, with no draw; `OMEN_GUARD` 1, an Omen's hit or
  crit on a guarding member is a graze; the simulated player's forced Guard is gone. The agent's row on its branch
  read exactly what the trial read (63.7, 62.4, 64.3, 50.0), so the draws are the same.
- **Two small changes of mine on the world side**: the enemy card's Omen line is a whole sentence ("3 hits or a
  Stagger break Earthsplitter"), and an Omen's words lead a plate's tag so the pips are never what "+1" hides.
- **The retune**: keys `OMEN=1 BLOAT=3 EARTHSPLIT=1 CHIEF_WILD=2 NUMB_ANY=1` (not `AURA=2`: parties clear 6 to 12
  points more with the told Chant; not `STAND=16`). With the keys alone four heroes 61.5% at 3,000 runs (65.8%
  before), the Healer alone 17 to 20 points less (Bloodrage alone costs her 11 to 12), the Tank with two Wolves 14
  less. `BOSS.dmg` 2.098 to 1.95 (four heroes 65.3% at 3,000 runs); `SEAT_W.Healer` 0.94 to 0.90; the sixteen
  `SEAT_LONE` weights measured again at four weights each, twelve moved (the Healer's by 0.04 to 0.05; the Tank's
  two Bears 0.52 to 0.57). `play031` keeps what 0.3.x played.
- **Read with the new set** (Java simulator; the exploration tree at main with the new `play.json`): four heroes
  69.4% at 2,000 runs (65.2 and 66.8 at Healer seats 0.94 and 0.88, so near 67), without a healer 64.2. A hero
  alone, Mixed, Wolves, Pack, Bears: Tank 64.0, 64.9, 65.3, 65.5; Warrior 67.2, 66.2, 66.0, 65.8; Mage 65.1, 64.5,
  65.3, 66.3; Healer 67.3, 67.2, 67.8, 65.2; their runs 95 to 183 minutes. At 1,000 runs: two heroes with Bear and
  Owl 63.5 to 67.8, but Tank and Warrior 79.1 and Tank and Healer 53.1 (203 minutes a run); three with a Bear 63.4
  to 69.2, but Tank, Mage and Healer 78.9. Four heroes meet 6.3 Omens a run, break 2.4 by pips and 2.0 by a
  Stagger, and 1.2 land. Guard is 2% to 7% of party actions (the review hoped for 10% to 15%).
- **0.4.0** (commit `2fff941`): the eleven fixtures that play the set made again by their tools; two tests that held
  "every B1 key is off in the played set" now hold the model's defaults off and the played set's five on. 444 tests,
  0 failures from fresh reports; `check_d20.py` 3,928 pass; `export_d20.py --check` current; `odds_d20.py` 24,480
  rolls, 0 differ. Jar sha256 `38a4c3f87b843e32a198b42e4820310afccf5e7b5dd8023b3bac6ab4219810fb` (8,586,156
  bytes), the same on the PC. Validation boot exit 0, no FAIL line. Full boot on a copy of RPGTEST exit 0 with
  `Loaded pack: Fragment:RPG from FragmentRPG-0.4.0-a.jar`, `FragmentRPG 0.4.0: ...`, `Enabled plugin Fragment:RPG`,
  `Shutdown completed!` (the same six "Reallocate" lines and the one old warning as every boot today). Every
  world's newest log ended closed. **Installed at 18:17 Central** as `UserData/Mods/FragmentRPG-0.4.0.jar`; 0.3.1
  moved to `FragmentDev/old_versions/`. **Not seen in his game.** It parses nothing new: plate words, a word over
  a creature and card lines are live text in pieces 0.1.x proved; the Ranger's nine pictures are kit textures like
  the 46 of 0.3.1 and are shown nowhere yet.
- **The d20 tab** has a new last section, "Enemies that ask for an answer", with the rules, why B4 changed them,
  the keys, the numbers that changed and the readings; the older section points to it. The review tab's build
  table says rows 6 and 7 as they stand. Copies: `docs/design/d20-draft.md`, `docs/design/review-2026-12-16.md`.
- **The Ranger's cards** (not played by anybody yet): the pool of `docs/prompts.md`'s last section, with Barbed
  Heads III landing its Stagger on a graze (the model's Stagger has no length), Second Shaft's refund once a turn,
  Marked Prey's Follow Shot also a crit on a staggered enemy and Heartseeker's second row reading an enemy that
  aims at the back rank (Quarry is let go at level 9, so both rows did nothing as first written). With her cards
  she read 55.3% alone with Bear, Wolf and Owl in the model at 300 runs, and 67.7% with Aimed Shot at 2.0.

Open: the Ranger's numbers and lone weights, `RANGER` on, a fifth cell in the class question; the simulated
player's Omen answer reads a skill's plain cost (a free shot is never the answer; minor); Guard's share; the
Healer alone is still slow (122 to 183 minutes); a class twice and one hero in front. `docs/status.md` has it.

A lesson: a rule that asks the player for an answer has to leave a whole round to give it, and what the
simulated player is made to do has to be measured against letting it choose. Both were cheap to try with a
trial switch before anything was built, and the built version then matched the trial to the decimal.

## 2026-12-16, 18:20 to 19:00 Central: 0.5.0, the Ranger offered, installed (booted, not seen); the Skald's core built and far too weak

No new word from Angel: the mandate of 00:35 and his "Continue" at 17:17 (his time) stand.

- **R3 merged** (`967bc2b`; the agent's report is `/home/claude/review-2026-12-16/code/R3-REPORT.md`): with `RANGER`
  on, the class question has a fifth cell (`Road.classes(k)`), and whole runs play as the Ranger through the road,
  the stage and the HUD's command builder. Her Strike is a shot because the rules give it an arrow's reach (the
  class's name is never tested); Aimed Shot, Pinning Shot and Piercing Shot take the bolt template and fly
  `Arrow_Crude` as the Skeleton Archer's Shot does, landing as `Rpg_Prop_Arrow_Hit`; Piercing Shot is one flight
  that hits two; Arrow Rain and Skyfall take the wave template; Quarry is thrown at an enemy with the ward's timing
  and puts "quarry" on that plate. "Steady", "Kill Draw" and the Follow Shot (played as Payback's Strike is) are
  told. `Input` aims Quarry as an attack; the Steady cell arms it for the turn's shot; `Deck` says what each of her
  moves does. `stage.json` `standInBy` gives her the Skeleton Archer's role; every other class keeps the stand-in.
  No rule, fixture or markup changed in R3.
- **Read in place for it** (0.8.1's `Assets.zip`, this session): `Skeleton_Archer.json` and `Skeleton_Fighter.json`
  both have `Parent: Skeleton` and no animation sets of their own; `Skeleton.json` has `Sleep`, `Laydown` and
  `Death`. So her stand-in lies as the others' does. In `docs/tech-notes.md`.
- **Her weights** (Java simulator, 0.4.0's set with `RANGER=1` and her cards): at a plain 1 she read 54.4, 20.9,
  65.3 and 43.8% (Mixed, Wolves, Pack, Bears; 1,000 runs). Each company was measured at 0.7, 0.8, 0.9, 0.95 and 1.0;
  set 0.96, 0.845, 0.99, 0.92. Her seat among several heroes stays a plain 1: in the Mage's seat she read 68.1% at
  1,000 runs. Aimed Shot stays 1.7 (2.0 read 12 to 17 points better alone in the model at 300 runs, but the weights
  level her alone and in a party she already clears what the Mage does).
- **0.5.0** (commit `0af8743`): `RANGER` 1, `SEAT_W.Ranger` 1.0 and the four `SEAT_LONE.Ranger/...` in `play`. Of
  the eleven fixtures made again only her two differ; with `RANGER` at 0 the set plays 0.4.0's game. Read with the
  set: alone 67.0, 66.0, 66.5, 66.3% at 2,000 runs (116, 98, 107 and 130 minutes a run); Tank, Warrior, Ranger,
  Healer 68.1%; Tank, Warrior, Mage, Ranger 58.4%; Tank, Ranger, Mage, Healer 39.6% (one hero in front of three);
  with Bear and Owl beside the Warrior 75.2, the Tank 71.1, the Healer 61.1, the Mage 50.8; four heroes without her
  69.4% as before. 452 tests, 0 failures from fresh reports; `check_d20.py` 3,928 pass; `export_d20.py --check`
  current; `odds_d20.py` 24,480 rolls, 0 differ. Jar sha256
  `5a60cf7c0091b24770e04c02f38bc235ab9e52d9bdc28033d0a62bda452c8a71` (8,588,601 bytes), the same on the PC.
  Validation boot exit 0, no FAIL line. Full boot on a copy of RPGTEST exit 0 with `Loaded pack: Fragment:RPG from
  FragmentRPG-0.5.0-a.jar`, `FragmentRPG 0.5.0: ...`, `Enabled plugin Fragment:RPG`, `Shutdown completed!`. Every
  world's newest log ended closed. **Installed at 18:57 Central** as `UserData/Mods/FragmentRPG-0.5.0.jar`; 0.4.0
  moved to `FragmentDev/old_versions/`. **Not seen in his game.** The client parses nothing new: five of the bar's
  nine cells, kit textures of 0.3.1's kind, a template, a prop and a role every build has played.
- **Found by R3, not mended**: a card's free Strike is not told on the stage at all, for any class (the damage shows
  at the next sync); Payback's pattern, which the Follow Shot now uses, would carry it.
- **The Skald's core** (S1 and S2 on `night/m6`, not merged: `e37b1fa`, `bc7092b`, `88c40b0`, `7db0df7`; report
  `S1-REPORT.md`): the class behind `SKALD=0` in the model and in Java as the classes lane's spec has her, with War
  Chant's kind named `verse` (the witch's told Chant holds `chant`). 463 tests on that branch, `check_d20.py` 3,955.
  **She is far too weak**: alone 0.8, 0.0, 6.6 and 0.1% (Java, 1,000 runs); Tank, Warrior, Skald, Healer 30.4%;
  the Verses themselves are worth 0 to 8 points to a party (about 2 in 3 spent make a hit). Her own damage is low,
  and the simulated player never picks War Chant or Tempo. A graze lifted to a hit is worth half a blow on a fifth
  of the party's rolls, so the d4 as designed has a low ceiling whatever her numbers.
- **The Skald's pool** is written as a prompt (`docs/prompts.md`, last section, C7 and C8), a draft that waits on
  her rule.

Open: the Skald's rule (see `docs/status.md`); the cards' free Strikes on the stage; the rest of the status's list.

A lesson: a support's worth has a ceiling set by how often its tool can fire and what one firing changes. Work
that out on paper before a class is built: a d4 on a near miss could never be worth a seat.

## 2026-12-17, 06:40 to 07:20 Central: no PC; the game's listener dropped eleven events (0.4.0 and 0.5.0 told less than the tests); 0.5.1 tested and held

- **Angel, 07:37 his time**: "Alright no pc for now, would that be a problem? If so let me know if not continue".
  Read as: keep building. He was told it is no problem, and that booting, installing and reading Hytale's files
  wait for the PC, so a finished build is tested and held.
- The two agents given work at 20:05 on Dec 16 had stopped at once (the five-hour usage limit; their worktrees were
  clean). The same pieces went to new agents with whole prompts: a new agent reads what it needs, and resuming one
  with a transcript of half a million tokens costs several times more.
- **K3 merged** (`668736f`): the Skald's twelve pictures (class cell and face a lyre; War Chant, Jeer, Rousing
  Air, Tempo, Dirge, Anthem, Encore; the tags verse, jeer, tempo), cut into the kit and wired in `look.json`; she
  stays unoffered. Sheet: `/home/claude/review-2026-12-16/code/k3-proofs/sheet.png`, looked at here. Jeer's face
  reads close to a smiley at 72 px and a Verse is drawn as a cube die: both for the art pass.
- **R4 merged** (`951090a`; report `R4-REPORT.md`): the Warrior's Reaping Arc is the one card that queues a free
  Strike; it now plays as an action of its own after the move ("Free Strike: Warrior", the die, the number,
  "Warrior's Reaping Arc"). The log event carries its card: arguments only, the text log and every fixture
  unchanged. A fight's minutes on screen do not move (27.5 for four heroes before and after, `pace 200 play`).
- **Found by R4, and the important part**: `Battle.Tee`, the game's listener, never forwarded `followShot`,
  `quarry`, `steady`, `killDraw`, `omenBroken`, `bloats`, `omenFizzles`, `windsUp`, `chants` or `chantCut` to the
  stage player. The tests listen with the stage player itself, so R3's and B2's "told" held only in tests. **In
  the installed 0.4.0 and 0.5.0** a broken Omen's word and lost turn, "Bloated", the Ranger's whole Quarry (no
  move plays, no mark shows), her Follow Shot's action, and the words Steady and Kill Draw are silent. The plate
  tags that come with a sync still show, the rules are right, and nothing hangs: with no cue the segment is empty
  and `Battle.afterSegment` plays on (read in the code here). The Tee forwards all eleven now, and `TeeTest` holds
  by reflection that every event `StagePlayer` handles is forwarded. Angel was told at 08:07 his time, with what
  is silent and that the mend waits for the PC.
- **0.5.1** (`6cd7f8a`): 474 tests, 0 failures from fresh reports; `check_d20.py` 3,955 pass; `export_d20.py --check`
  current; `odds_d20.py` 24,480 rolls, 0 differ. **Tested and held**: not booted, not staged, not installed. The
  jar is `/mnt/user-data/outputs/FragmentRPG-0.5.1-a.jar`, sha256 `50849037...4122ba7` (9,164,068 bytes).
- **Also measured by R4** over 20,021 order asks of whole runs: a plate's burn, chill or stagger word disagrees
  with the rules 322 times with the cards on and 268 with them off; a card's Burn tick shows no number; a goaded
  enemy's shown move keeps its old target; the Fire Mage's spread Burn is not told. Older than 0.4.0.
- **Three agents at work** (none merged): S3, the Skald's second rule (`night/m6`); R5, the plates against the
  rules at every order ask, a test first, then the mends (`night/j10`); E1, gold, the trader and doors that
  promise in the model behind keys, with readings and no retune (`night/e1`, the run lane's items 1 and 3).

A lesson: a test that listens the way the game does not proves less than it says. The stage's tests attach the
stage player to the fight; the game goes through a forwarder nobody tested. One test of the forwarder by
reflection closes it. Before saying "the player is told", check the path the game takes, not the nearest one.

## 2026-12-17, 07:20 to 08:20 Central: the Skald's second rule and the run's economy merged (both off); the plates tell the truth; 0.5.2 tested and held

- No new word from Angel: his 07:37 (his time) "no pc for now ... continue" stands. Nothing below was booted,
  staged or installed, and no Hytale file was read.
- **S3 merged** (`6972b7a`; report `S1-REPORT.md`, section "S3"): the Skald's second rule in the model and in Java
  behind `SKALD=0`. With `REFRAIN` 2 a party attack roll that misses or grazes spends a Verse and rolls one more
  d20, the better die standing; her hits feed the pool (`VERSE_ON_HIT` 1), her spell rolls with her
  (`SKALD_SPELL` 1); `SETS["skald1"]` pins S1's d4. On main after the merge: 490 tests, 0 failures;
  `check_d20.py` 3,994; export current; `odds_d20.py` 48,960 rolls (half answered by a Verse), 0 differ.
  **She is still far too weak**: in the Mage's seat (Tank, Warrior, Skald, Healer) 35.9% where four heroes read
  69.4% (Java, `tune 1000 play SKALD=1`; the agent's run); alone 1.7, 0.0, 9.7 and 0.2%. Jeer at 1.4 reads 42.3%,
  Dirge at 1.0 39.7%. My paper estimate of the second rule (a seat's worth) was wrong by half.
- **S4 written and given to a new agent** (`docs/prompts.md`, "The Skald's numbers and how a Verse is spent";
  Claude's call, Dec 17): Jeer at level 1 and 1.4, Dirge 1.0, War Chant the skill she lets go, a Verse answers a
  miss before a graze (`REFRAIN_GRAZE`), then her seat and lone weights measured and fitted, not set.
- **E1 merged** (`beafbdc`; report `E1RUN-REPORT.md`): the run's economy in the model only, every key off and held
  from the export: gold per hero paid by won rooms (`GOLD`), a trader (potion 25, food 40, a reroll of a card
  offer 30), doors that promise (`DOORS=2`: fight, elite, road, trader, shrine, trap, with a fight door's pay
  shown), `rules/tools/econ_d20.py` for readings. After the merge: `check_d20.py` 4,045 pass; export current;
  `git diff` of `src` against `6972b7a` empty, so the Java tests were not run again; odds 48,960 rolls, 0 differ.
  The agent's readings (model, 300 runs a party, about 3 points of noise each): four heroes 70.0 → 72.7, solo
  66.7 → 51.3, Tank with Bear, Wolf and Owl 64.7 → 50.7, Healer with the same 60.7 → 67.7; four heroes end a run
  with 1,471 gold unspent where a lone hero ends with about 80.
- **A flaw in E1's design, and the call** (Claude's, Dec 17; his to overrule): pay was per hero and the wares are
  priced for the party, so four heroes earn four times what one does for the same shelf. `PAY_SPLIT`: a fight's
  pay is the party's and is split among its heroes. It is E2's first step.
- **E2 given to a new agent** (`docs/prompts.md`, last section): `PAY_SPLIT`, then fifteen events as checks in the
  model, held from the export; no retune (one retune comes after camp actions, mine).
- **R5 merged** (`bce7b31`; report `R5-REPORT.md`): `PlateTruthTest` plays whole runs of the played set (eleven
  parties, seeds 1 to 6, with the cards and without) through the road and the stage, rebuilds every plate from
  the cues alone, and compares it with the rules at every ask. **Read here on the tree before the mends**
  (`a9ef793` with the final test file): 3,417 disagreements in 35,417 asks with the cards on, 1,579 in 34,693
  with them off. **On main now: 0 and 0**, and the safety net wrote nothing (the test holds that). The largest
  kinds before: words left on a fallen unit 1,074, a goad never told 552, cowers 383, stagger 297, an enemy
  showing a move it had made 203, burn 189, a bar that did not match 155, a bar falling with no number 148.
  What tells them now: one set of plate words in the stage player; a snapshot at each blow, so a card's status,
  a spread Burn, a mark laid or lifted and a goad go on at the blow; a card's Burn tick with its number (and its
  fall, if it fells); Afterglow says its card; a fall clears a plate's words. Three older faults went with it: a
  blow that Watchman turned was lost on the stage; a vengeful elite's kill was shown early or not at all (it has
  a beat of its own now, "vengeance <name>"); an enemy with two moves kept showing the one it had made. Rules
  side: three log events gained arguments or were added (`ticked`, `unmarked`, `afterglow`'s card); no rule, draw
  or fixture moves, and the Tee forwards them (`TeeTest`). One new plate word, "goaded" (the agent's choice of
  word). Pace as before: `pace 200 play` reads 27.5 minutes of fights on screen for four heroes and 27.1 alone.
- **0.5.2** (`9cce41e`): the version in its three places. From fresh reports 493 tests, 0 failures;
  `check_d20.py` 4,045 pass; export current; odds not run again (no file under `rules/` changed since it read
  48,960 rolls, 0 differ). **Tested and held**: `/mnt/user-data/outputs/FragmentRPG-0.5.2-a.jar`, sha256
  `84533db98cebf7130119c6da026b96afe3e012c17e91ad1022bb9ccdd2833025`, 9,173,399 bytes. It takes 0.5.1's place as
  the build to boot and install when the PC is back.
- **K4 given to a new agent** (`night/k3`): pictures for the moves that still show the Mage's staff by fallback
  (the Owl's, the witch's Hex, Burst, Earthsplitter), found from the data, with the test widened to creatures
  and allies.
- **My Omen words still lead a plate's tag**: the stage sends words one at a time and `BattleUnit.status` orders
  them, which R5 did not touch (`UiMarkupTest`: "Winds up 3, Quarry +1" fits under 16 of 16 plates).

To look at in his game when it can be opened: "Goaded" on a tight tag, a Burn tick's number, a card's word on a
miss, the beat "vengeance <name>", and everything 0.5.1 was to show (a broken Omen's word, "Bloated", Quarry).

Open: S4, E2 and K4 are at work and unmerged. The design doc does not yet have the Skald's rules or the economy
(both are off), nor a line on what 0.4.0 and 0.5.0 leave untold in the game.

A lesson: count before mending. R4 counted three words at order asks and found 322 disagreements (268 with the
cards off); a test of every word, bar and shown move at every ask found 3,417 (1,579), most of them kinds nobody
had looked for (words on the fallen, a goad, an enemy's stale move). A whole-run comparison of what is shown with
what is so finds what a list of known gaps cannot.

## 2026-12-17, 08:20 to 08:55 Central: pictures for every creature's move (0.5.3 held); the party's pay and events in the model; the Skald's kit settled; her cards and her stage given out

- No new word from Angel. Nothing below was booted, staged or installed, and no Hytale file was read.
- **K4 merged** (`501d24d`; report `K4-REPORT.md`, sheet `k4-proofs/sheet.png`, looked at here): eight paintings
  (`design/render/paint5.py`) cut into the kit: Burst, Earthsplitter, Hex, Chant, the Owl's talons and Gust, the
  Ghoul's Rend, the Wolf's Pounce; the Skeleton Archer's Volley shows the fall of arrows. Six moves fell to the
  Mage's staff before and none does now; `LookTest` holds that no creature's or ally's move resolves to the staff
  or shares a picture with another move of the same unit. Left for the art pass: the Trork Warrior's Chop and
  Heavy Swing are one painting under two keys; Pounce reads like a fox at 72 px.
- **0.5.3** (`2c0e947`): the version in its three places on the K4 merge. 493 tests, 0 failures; export current.
  **Tested and held**: `/mnt/user-data/outputs/FragmentRPG-0.5.3-a.jar`, sha256
  `a928b9d16ddad4e09b2d41504c4c1b78a1d4f8874d3d5402c6b7cdc5a7de5cc7`, 9,511,405 bytes. Main has moved past it
  (the Skald's kit below, behind her key), so the build to boot when the PC is back is made from main then.
- **E2 merged** (`306d02f`; report `E2RUN-REPORT.md`), model only, every key off and held from the export:
  - `PAY_SPLIT` 1 under `GOLD`: a room's gold is the party's, split among its heroes; pays 12, 24, 36, 48. One
    hero and four now earn about the same (500 to 540 gold a run), and nobody ends with 1,471 unspent.
  - Events behind `EVENTS` 1: fifteen as data (`rules/content/events.json`), a check on a visible d20 read as a
    blow is, two dice for a member who fits, a helper's d4 who shares the cost, no event twice in a run.
  - The agent's readings (300 runs a party; coop, solo, Tank and Healer each with Bear, Wolf and Owl): without
    the economy 70.0, 66.7, 64.7, 60.7; with gold and doors at a potion of 25: 69.3, 54.7, 51.3, 63.7; at 15:
    67.0, 62.3, 55.3, 68.3; with events too, at 25: 73.3, 46.7, 57.0, 64.7. Events met a run: 4.72, 2.81, 3.53,
    3.47. **Ten of the fifteen events are false choices** (one answer over 85% in every party): a check almost
    never fails (misses 1% to 4%), because two dice, the help die and a flip stack, and nine sure answers are
    "nothing".
- **The call on events** (Claude's, Dec 17; his to overrule), written as prompt E3: no flip on an event's die;
  the helper's d4 only when the roller does not fit; then each event's answers reworked so the sure one pays a
  little in another coin and a miss costs what a hit pays; then camp actions, one a member, none twice a camp.
- **S4 merged** (`6842cb8`; `S1-REPORT.md`, section S4), the Skald behind `SKALD=0`, model and Java: Jeer at
  level 1 and 1.4, War Chant at 3 and let go at 9 (`JEER_FIRST`), Dirge 1.0, and a Verse answers a miss, a graze
  only while her pool is full (`REFRAIN_GRAZE` 1). **Read here** (Java, `tune 1000 play SKALD=1`): Tank, Warrior,
  Skald, Healer 43.9% with no weight of hers, four heroes 69.4%; a run spends 32.1 Verses, 14.2 of them still on
  a graze made a hit (Encore fills the pool 15.4 times a run), and War Chant is sung 0.19 times a run. The
  agent's fitted weights, not set: her seat 0.426 reads 67.1% (2,000 runs) in the Mage's seat, but 39.1% in the
  Warrior's and 55.2% in the Healer's, as the Ranger's spread is; alone 0.786, 0.668, 0.835, 0.734 read 70.7,
  69.3, 68.8, 66.0, on a slope of 2 to 3 points a hundredth.
- **On main after the three merges** (`6842cb8`): 501 tests, 0 failures; `check_d20.py` 4,191 pass; export
  current; `odds_d20.py` 73,440 rolls, 0 differ, and 1,120 event checks, 0 differ (it now runs 20 minutes).
- **Prompts written** (`docs/prompts.md`): the Skald's pool rewritten for the kit she ended with (C7, C8); her
  way through the stage, the road and the HUD (R6); traits in the model (T1); the economy's third step (E3).
- **Two agents at work**: C7 and C8 on `night/m7` (her ten cards and two evolutions, then her weights with the
  cards in, measured and not set); R6 on `night/j11` (the sixth class cell, her moves, "Verses 2" on her plate,
  a Refrain shown as a second die, Encore on the power button, whole-run tests). Each commits as it goes.

Open: War Chant is a dead button from level 3 to 9 (a power that fills the pool leaves it nothing to do); one
seat weight cannot fit her in every seat; the economy needs E3, its Java twin and one retune before it is turned
on; the design doc has no section yet for the Skald's rules or the economy (both off).

A lesson: an optional roll needs a real chance to fail and a sure answer worth taking, or it is a button, not a
choice. Three small helps (two dice, a d4, a flip) each looked fair alone and together made a check that fails
one time in thirty. Count the stacked odds before writing the content that hangs on them.

## 2026-12-17, 08:55 to 09:40 Central: the Skald plays through the stage (off); a checklist tab for his first runs back; traits started

- No new word from Angel. Nothing below was booted, staged or installed, and no Hytale file was read.
- **R6 merged** (`3196283`; report `R6-REPORT.md`): with `SKALD` on in a copy of the played rules a whole run
  plays as her through the road, the stage and the HUD's command builder: the sixth class cell; her moves on
  templates the game already plays (Strike and Jeer as bolts, Dirge a wave, War Chant, Rousing Air and Anthem the
  party's, Tempo thrown to an ally); her pool as the first word of her tag ("Verses 2"; "VERSES 3+1" where the
  row is short); a Refrain as a second die on the ribbon ("Refrain 14 · needs 11") after a beat of 400 ms with
  "Refrain" said over her; "tempo" and "anthem" on their holders; Encore on the power button; Deck's lines; the
  Tee's four forwards. No rule changed. **Read here on the merged tree**: 511 tests, 0 failures; export current;
  `PlateTruthTest` reads 0 disagreements and 0 net syncs for the eleven played parties (35,417 and 34,693 asks,
  the counts of before) and for her two companies (6,037 and 4,911 asks); `SkaldPlayTest`: 10 runs, 188 fights,
  854 of her moves, 304 Refrains told with two dice (the second stood in 232). The agent read the pace and the
  cues of five seeds byte for byte against main with her key off.
- **What the whole runs say of her kit**: of her 854 moves 544 are Jeer, 157 Dirge, 95 Strike, 17 Anthem, 5
  Rousing Air, 1 Tempo and 1 War Chant. The simulated player has no use for Tempo (its turn is worth more than
  the mana it saves an ally) or War Chant (Encore fills the pool for nothing). **Next for her, Claude's call**:
  Tempo also makes the ally Strike at once, so the turn is not lost; then her cards' tellings on the stage and
  her weights. She is not offered until every button of hers is worth pressing.
- **A new tab in the design doc, "What to try first"** (file `5a8e0c32-d9f1`, body `d717362b-c0fd`, rev 10, placed
  third; copy `docs/design/what-to-try-first.md`): three runs of about ten minutes for his first time back on
  0.5.3 or later, each line a box to tick. Each line was checked here against the rules or the code: `/rpg skip`
  takes a stage from 2 to 27; level 3 is at stage 5, 5 at 9, 7 at 12, 9 at 16; Follow Shot answers a blow that
  leaves a foe alive under a fifth of its health; an enemy's card opens by a click on its plate before a move is
  picked.
- **Four agents at work**: C7 and C8 (her cards, `night/m7`), E3 (events that can fail, camp actions,
  `night/e2`), T1 (traits in the model, `night/t1`, started 10:37 his time; it touches the camp and the trader
  with one line each, because E3 is rewriting them).

Open: as the entry before, and her Tempo.

## 2026-12-17, 19:08 to 19:30 Central: he is back with the PC; 0.5.4 installed; the game's update not yet on his disk, 0.5.5 staged for it

- **Angel, 20:08 his time**: "alright pc back on, continue and apply the updates, i want to test it out, and 2
  mroe things hytale had an update so chatch up on that, and also do you think thats enough for now and we should
  work on the art/animation/etc now?" Read as: install the newest build now; catch up with the game's update;
  and my view on turning to the art. The night's rule of no questions ends with his return.
- **What stopped at about 10:40**: the usage limit ended three agents. `night/m7` holds C7 and C8 in four commits
  (the Skald's cards: model, export, Java port, tests) and `night/e2` holds E3 in six (events that can fail,
  the fifteen reworked, camp actions, readings, fixtures); `night/t1` has nothing. None is read or merged.
- **0.5.4 installed at 20:15 his time.** Main at `e99c512` with the version in its three places, built against
  Server 0.8.1: 511 tests, 0 failures; export current; no file under `rules/` changed since the full checks of
  the morning. Staged as `FragmentDev/FragmentRPG-0.5.4-a.jar` (sha256
  `c1b813b89125fa154cb2bbd1bc00a45fedc4260b3cb221b1bd1369867fa9c3bd`, 9,517,313 bytes, the same on the PC).
  Validation boot: exit 0, 0 FAIL lines. Full boot on a copy of RPGTEST: exit 0, "Loaded pack: Fragment:RPG from
  FragmentRPG-0.5.4-a.jar", "FragmentRPG 0.5.4: ... 212 kit pieces", "Enabled plugin Fragment:RPG", "Shutdown
  completed!", six SEVERE lines that are all the server's own "Reallocate". Every world's newest log ended
  "Shutdown completed!"; `Mods/FragmentRPG-0.5.0.jar` went to `old_versions`, the new jar in as
  `Mods/FragmentRPG-0.5.4.jar`. **Tested, booted and installed; not seen in his game.** Over 0.5.0 it carries
  R4, R5, K3, K4 and the Skald's rules and stage behind her key.
- **The game's update** (tech notes, new last section): his launcher began the patch from build 41 to 42 at
  20:07 and went offline at 20:17 with it unapplied, so the game on his disk is still 0.8.1. Hypixel's Maven
  repository lists Server 0.8.3 since today, which build 42 is taken to be. The pom is on 0.8.3: the sources
  compile unchanged and 511 tests pass. **0.5.5** (`688b9f6`) is that build: staged as
  `FragmentDev/FragmentRPG-0.5.5-a.jar` (sha256
  `e39d7a9a84287f3799b73cd883cf3dfebe22fe805400292d6aba642e164bf568`, 9,517,312 bytes), **not booted and not
  installed**: the boots need the patched game. He was told to say so before opening a world on the new version.
- **Patch notes read**: Update 8's and its hotfixes' (0.8.1 and 0.8.2; 0.8.3's own were not in the copy read).
  One line matters to the art pass: since 0.8.1 the client drops a server's one-shot effects when the particle
  limit is full.
- **My answer to his question** (given in the chat, his to decide): yes, turn to the art and animation after his
  three test runs; start no new system; the Skald, the economy and traits stay parked behind their keys.

Open: his test of 0.5.4; the boots of 0.5.5 when the patch lands; his decision on the art pass; the two
branches unread.

## 2026-12-17, 19:30 to 19:40 Central: the game is on 0.8.3; 0.5.5 booted on it and installed; the art pass is a yes that waits for his word

- **Angel, 20:30 his time**: "yes but wait, just update the file the update is done and after ill see and let you
  know when to start". Read as: yes to the art and animation pass with the Skald, the economy and traits parked,
  but it does not start until he says so; first put the mod in for the updated game.
- **The game's update landed at 20:28** (he restarted the launcher at 20:22): the launcher's log says "setting
  dependency game version=0.8.3", `sig/` holds `build-43`. The VM's `~/game/HytaleServer.jar` is the new jar
  (127,146,902 bytes), the old kept beside it as `HytaleServer-0.8.1.jar` (tech notes, last section).
- **0.5.5 on 0.8.3**: `~/game_names.py` finds the same 99 game names at the same paths as on 0.8.1. Validation
  boot: exit 0, 0 FAIL lines. Full boot on a copy of RPGTEST: exit 0, "Booting up HytaleServer - Version:
  0.8.3", "Loaded pack: Fragment:RPG from FragmentRPG-0.5.5-a.jar", "FragmentRPG 0.5.5: ...", "Enabled plugin
  Fragment:RPG", "Shutdown completed!", six SEVERE lines that are all the server's own "Reallocate".
- **Installed at 20:33 his time**, every world closed (RPGTEST's newest log still Dec 13):
  `Mods/FragmentRPG-0.5.4.jar` went to `old_versions`, the new jar in as `Mods/FragmentRPG-0.5.5.jar` (sha256
  `e39d7a9a84287f3799b73cd883cf3dfebe22fe805400292d6aba642e164bf568`). **Tested, booted on the updated game and
  installed; not seen in his game.** 0.5.4 was installed for eighteen minutes and never played.
- The check-in I had set for 20:53 was removed, as the work was done at once.

Open: his look at 0.5.5; his word to start the art pass; the two branches of the morning, unread and parked.

A lesson: a launcher's build number is not the game's version. The first patch was named 41/42 and the disk ended
at build 43 and version 0.8.3; the version is read from the launcher's own "version=" line or the server's boot
line, never counted from the patch's name.

## 2026-12-17, 19:54 to 20:25 Central: his word to start; references by the hundred; check 21; 0.5.6 installed

**His words** (his time): 20:54 "alright it seems decent enough, go before doing the art.animation/etc look for
more skills/ repos/ githubs. like atleast 5 you think would help and get lots of references lots and lots, not
just 20, a lot alright", then "then start"; 21:17 "Get to a good string point usage is almost out". Read as: 0.5.5
passed his look; research first, then the art pass with no further word; and at 21:17, stop.

**The research** is in the workspace at `/home/claude/refs-2026-12-17`, outside every repository (`BRIEF.md` is
what each lane was told). Five Opus agents (he asked for swarms for this kind of work on Dec 15 and 16) and one
lane of Claude's own:
- `tools`: finished. 50 candidates judged, 16 picks, none of Dec 16's. Claude checked every pick's licence file
  and last commit date in the clones: they match the report's table. To adopt first: ColorAide (OKLCh ramps),
  PyFastNoiseLite, GregTJ's stable-fluids, our own page that plays a `.blockyanim` (three.js, loader after
  blockymodel-web; the clip rules rewritten, since the skin viewer is GPL), Bfxr2's synths ported to numpy, a
  damper and easings table, the ffmpeg GIF recipe. Read only: a way to push an asset into a running server
  (`CommonAssetModule.addCommonAsset`, untried in his game), an example mod's squash and stretch timings.
- `vanilla` (Claude): Hytale 0.8.3's own particles (802 systems), clips, 54 camera shakes, 1,576 sound events
  and its interface, measured in place; in the tech notes' new section.
- `hud` 209 reference lines, `hits` 110, `sound` 76, `motion` 64: **stopped at 21:18 on his word, before their
  reports**. Every line is marked as looked at by its agent and carries its lesson; Claude has read none of
  them yet. 509 lines in all with the tools lane's 50.

**Check 21** (`943dd29`): `/rpg check 21 <role> <clip> [clip ...]` stands a creature 4 blocks ahead and plays
each clip named, 2.5 s apart, the clip's name over it; `/rpg check 21 reel <beasts | undead | trorks | heroes>`
plays the lines of `clips.json`'s new `check21`, one creature after another. The log lists each model's
animation sets. It is the art pass's first tool: today most roles play `Alerted` for wind-up, attack and cast,
and the game has a bow's draw and loose, a double swing, a bite, taunts, roars and knock-outs that nobody plays.
Whether a role can play each item clip is untried; that is what the check is for.

**0.5.6**: 512 tests, 0 failures (55 suites; `LookTest` holds the reels well formed). sha256
`c39daf74dc141c98e22d4e5cc152b3d4d0c607235f3efff683f4a015ae8e1a9c`, 9,519,578 bytes, the same on the PC.
Validation boot on 0.8.3: exit 0, no FAIL. Full boot on a copy of RPGTEST: exit 0, the pack loaded, the plugin's
line naming checks "16 to 21", enabled, "Shutdown completed!", six SEVERE lines all the server's own
"Reallocate". Every world's newest log ended "Shutdown completed!" (RPGTEST's at 20:54:17 his time), so it was
**installed at 21:17 his time** as `Mods/FragmentRPG-0.5.6.jar`; 0.5.5's jar is in `FragmentDev/old_versions/`.
Tested, booted, installed: yes. Seen in his game: no.

Open: the four stopped lanes to write up from their lines; the research into the doc's "Tools and research"
tab; check 21's reels in his game, then the clips that show into `clips.json` (the art pass's first look); his
log of the 20:34 session is unread. The doc's tab "What to try first" still says the build is not installed.

## 2026-12-21, 15:20 to 15:41 Central: the look before the rules; the skills search; the references written up

**His words** (Central, where his clock now is): 15:20 "before we start that real quick get this
https://github.com/vercel-labs/skills and do it and see if anything pops up, a few more things i feel like we
should focus less on combat and Game Balance, Asymmetric Balance, etc. like one thing i saw while playing was
like 10% fire damage; we talked about this how i dont like that seems like its just a waste, you know, or course
the evolutions are the grand design but i really dont like really like small % increases, and that goes for like
almost upgrade i saw, and i also saw level ups but you didnt choose upgrades for your allies?. so am kind of in
the mindset of well we got something right now lets try and make it look good and then come back and fix up all
of that. what do you think?"; 15:24 "run agents, if it helps".

**Answered: yes.** The game plays end to end, the upgrades are to be redone anyway, so balancing now would be
thrown away. What he saw was checked in the rules: the card is Kindle ("Fire spells do 10% more"); of the 50
cards in `rules/content/cards.json` 18 open with a percentage and 14 of those are a plain always-on bump of 4% to
20% with three ranks each; `pick_ups` offers cards only to a unit that is a hero, so an ally grows with its
level and nothing is chosen for it. The main tab's table has three new rows: "Look before rules" and "No small
percentages" Decided on his words, "Picks for allies" Proposed (his was a question). His earlier word on small
increases was not found in the table, the log or a search of past chats. Nothing of the rules changes during
the art pass.

**His log of Dec 17** (RPGTEST, 0.5.5, 20:34 to 20:54 Eastern), read now: a Mage run with Bear, Wolf and Owl;
stages 1 to 8 won in 47 to 192 s each; `/rpg skip 5` and `/rpg win` from 20:51; three picks, all Long Glow. Of
123 aimed clicks the game named nothing for 31, read against the picture instead. Eight clicks for Soothe within
two seconds changed nothing: an order was refused and its reason is shown on the bar with a miss sound, but
not logged. RPGTEST was not opened again, so 0.5.6's check 21 is unseen.

**The skills tool** (vercel-labs/skills 1.12.1, MIT): `npx -y skills@1.12.1 find` run in a scratch folder with
telemetry off, 36 searches, 2,830 distinct skills listed. Nothing installed. Two Opus agents read what bears
on the art pass (`/home/claude/skills-2026-12-21`):
- `craft`: 21 sets. Best: abagames' screen audit, opengame's measured faults, bindaksu's feel and HUD tables.
  Conflicts with ours, each checked in `actions.json` by Claude: our white flash is 0.10 s against 0.03 to 0.05;
  Burst and Earthsplitter have no timing of their own and play the ordinary sweep (announce 0.3 s, wind-up 0.5 s)
  against 0.9 s or more for a told blow. Ten additions to our own skills proposed; two need no game (a word stays
  0.4 s plus 0.05 s a letter; `hud_proof.py` fails overlapping pieces).
- `hytale`: 6 sets, most of it invented (one set names 13 Java methods of which none exists). Checking the wrong
  claims in the 0.8.3 server found what matters: a folder pack is watched and reloaded while the server runs; a
  particle system can be sent onto one entity's bone (`SpawnModelParticles`); the server can tell a clip's
  length (`BlockyAnimationCache`). Claude read each name again with `javap`; all are in the tech notes, untried.

**The four stopped lanes are written up** by four Sonnet agents from their saved lines (no network): `hud` 209,
`hits` 110, `sound` 76, `motion` 64. They reopened 67 pictures and sheets and corrected 38 lines (sizes, frame
counts; one sound lesson thrown out). Each lane has a `REPORT.md` with its strongest lessons, a table for our
game, its best sources and what it lacks.

**The design doc has a new tab, "The art pass"** (file 47448c15-cab6, body e64843e6-df6a, placed fourth; copy
`docs/design/art-pass.md`): the six looks in order, the numbers each is held to beside what the game plays
today, the sixteen tools of Dec 17, the skills search, the library, what the references lack, sources. Every
rule in it is a proposal until it is in the Motion tab or a test.

Cost: the six agents used 1.48 million tokens (four Sonnet write-ups 165 to 187 thousand each, the two Opus
readers 362 and 427 thousand).

Open: look 1 (the reels of check 21) needs him at the game or his word to take control; the additions that
need no game; the trials that need him told (the flash's length, a told blow's wind-up, the folder-pack reload,
a status on a bone). The doc's tab "What to try first" now says 0.5.6 is in his game.

## 2026-12-21, 15:42 to 16:25 Central: the clips filmed in his game; 0.5.7 installed; his new direction; the handover

**His words.** 15:42 "go ahead" (to "Do you want me to take control for it"). 16:02 and 16:06: he plans to hand
the project to an Opus model, wants a brief for it that tells it to swarm, to test in large groups ("we shouldn't
test one animation or something and instead test a whole group"), to gather references, with full access to his
PC; more on Grimwilds; "eventually" free movement at camp and in areas as Grimwilds has it, "and more and
better"; upgrades on his pattern ("+1 fireball or bigger fireball, or fire spreads, more aoe damage, longer
lasting fire tick damage", evolutions a step further); "You do what you think would be best/fun no need to ask
me"; "we have battle --> battle but nothing else"; perhaps "forgetting the 'allies' for now"; and quality over the
engine's defaults. Both messages are whole in `docs/handover-2026-12-21.md`.

**In his game** (control from 15:43; RPGTEST opened and left twice; the Claude window was to be minimized by him).
- Take 1, 15:46 to 15:51: `/time midday`, then the four reels of check 21 under one Game Bar recording (281.9 s,
  2,480 by 1,440). All 74 clips logged as sent. Cut into one strip a clip (13 frames, 0.2 s apart) with a motion
  number each; every sheet but one was looked at. What each clip showed is the tech notes' last section. The first
  Win+Alt+R had started nothing, so the undead reel ran once unfilmed and again filmed.
- **Found**: item-set clips play on creatures spawned by role; the first clip of all 13 lines, sent 1.0 s after
  the spawn, did not show.
- Take 2, 16:02 to 16:07: eleven single-line checks to try those first clips again. **Nothing ran**: the command
  took a role and two clips at most and the game refused the longer lines with no line of ours in the log. The
  film (285 s) shows an empty lawn. My screenshots showed that lawn and I filmed on: a result not read.
- Left at the main menu, control released, both times.

**0.5.7** (`00f4c87`): check 21 waits 3 s before a line's first clip, takes a role and up to nine clips, and has
a reel `retest`; `clips.json` gives the Trork warrior Growl and Roar, the chieftain Enraged and Roar, the witch
Growl and Rally, the zombie its swing, the archer the bow's ShootCharging (unverified) and ShootCharged, and a
dazed zombie or archer HurtHeavy. 512 tests, 0 failures. sha256
`eb5cf8899fe92095d63f9766bca9ef504671a6b544575a7d3d7e4d2c38384f42`, 9,520,012 bytes, the same on the PC.
Validation boot exit 0, no FAIL; full boot on a copy of RPGTEST exit 0 (pack loaded, the plugin's line, enabled,
"Shutdown completed!", six SEVERE all "Reallocate"). Every world closed, so **installed at 16:15 Central**.
Tested, booted, installed: yes. Seen in a fight: no.

**Grimwilds** is a Roblox game (Goated Industries, out Dec 12): read from its page and two guides, noted in the
handover. The earlier searches for it on Steam found other games. How it is doing, from pages opened: 913,851
visits and 4,397 playing on Dec 15 (grimwilds.org); 5 million visits and 14,400 playing on Dec 21 at 19:00 UTC,
19th of the 60 on BLOXG's trending list, 96% liked. Its Roblox page shows no counts when fetched. No guide read
describes the camp or the areas on foot. In the Grimwilds study tab as "How it is doing (read Dec 21)".

**Design, in the doc.** Main tab: four more rows of Dec 21 (More than fights, Large checks and Quality over the
engine's defaults Decided; Heroes and enemies first Proposed, since he said "could be", and taken as the working
rule), and the two rows of 15:20 brought up to his 16:02 words. d20 tab: a last section, "Cards that change what
a move does": five rules, 20 cards across the five classes in place of the flat bumps and the reworked ones, five
new evolutions, what building it takes; Claude's call at his word, not built. Art pass tab: the looks are grouped
into large checks, and what look 1's film showed.

**The handover**: `docs/handover-2026-12-21.md` (his words, seven standing instructions, where things stand, four
lanes each delivered as one large group, how to work, the day's lessons, the first session), with prompts H1 and
U1 in `docs/prompts.md`.

**Also**: `CLAUDE.md` carries his direction of Dec 21 (the look in large groups, heroes and enemies first, not to
be asked, swarms) and names the handover in the session's start; the try-first tab says 0.5.7. Times here are read
off the clock tool (Central); the PC stamped the installed jar 16:14:58.

Open: everything in the handover's "first session". 0.5.7's clips are unseen in a fight. The retest reel is unrun.

## 2026-12-21, 16:30 to 20:35 Central: Opus takes over in the same chat; the swarm on every area; a stop and a restart

**His words**, in order. 16:30: "Alright read what fable left you, and do what you think is best. Swarm all areas.
For cards just make sure they make sense and are different from each other and also i was thinking maybe 2-3
evolutions per spell. and or course be different be innovated in all areas." 16:35: "if you think you could make
it better by changing a rule, removing a rule go ahead your in charge now. you can change things even now if you
think you could come up with a better idea dont worry". 16:39: "i mean do more if you want, i could only think of
those right now, but you go ahead and do more categories if you can think of them". 17:12: "Get to a good stopping
point then we'll continue in a bit". 20:22: "continue". Read as: Claude leads, may change any rule, and adds areas
of work of its own; each such call is written down as Claude's call and is his to overrule. Three rows of the main
tab's table hold it (Evolutions for every spell, Claude leads, More areas of work), all Decided.

**The swarm.** Nineteen agents at once from 16:38, on ten areas: the four of the handover (cards; more than
fights; enemies and heroes; the look) and six more (loot and dice; the band's story; home; sound and music; the
first ten minutes; boss moments). At about 17:19 it hit the five-hour usage limit; the window opened again at
20:20. Nine of the agents reported 4.39 million tokens between them. The lesson: about five agents at once, one
thing finished and merged at a time. Everything they made is on branches (`lane/*`, worktrees `/home/claude/wt/*`)
and in `/home/claude/swarm-2026-12-21/`, one folder a lane, each with its `REPORT.md`. **Nothing of it is on main or
in his game yet.** Eleven agents were cut off before their work was read over: their files were searched for text
that gives orders (none found) and are read before use.

**What the lanes found or made**
| Lane | State at the pause |
|---|---|
| `walk` | Done, as a proof plugin of its own: Hytale's generated lands start as worlds of their own by name and seed (the same seed gives the same land), the first 40 chunks in 3 to 7 s; a road of eleven clearings was found in 14 of 15 lands; the game's own prefabs paste by name in under 10 ms, a camp of ours of 60 by 60 in 70 to 285 ms; followers, patrols, freezing and the first strike work. Eight boots on a copy of RPGTEST; no player has stood in one |
| `creatures` | 357 of the game's models read and measured; three lands' worth of enemies proposed, each with a trick and its answer: the green woods (Trorks and beasts; the Brute and Hedera; the Chieftain), the goblin works (the Firesteel Golem; the Feastmaster), the void (the Voidtaken Bear; the Void Guardian) |
| `growth` (`lane/b-cards`) | The model's second growth engine behind `GROWTH=2`; plays whole runs with the Mage's forms |
| `journey` (`lane/c-road`) | `rules/road_d20.py` plays whole journeys behind `ROAD=2`; in Java only how a fight opens |
| `heroes` (`lane/d-heroes`) | Fifteen heroes named with models and roles as data; no Java |
| `clips`, `hits`, `hud`, `sound` (`lane/a1` to `a4`) | Each part way; none mergeable at the pause |
| cards, by class | 92 evolutions, 50 cards of three steps and 15 pairs over the five classes: 257 lines, none over 60 letters, none with a percentage, no name used twice |
| `loot`, `story`, `home` | Drafts |

**Calls made (Claude's, Dec 21; each his to overrule).**
- **Growth.** Plain growth comes with the level. Every even level a card; after every mini-boss and boss each hero
  picks one evolution: a spell it carries, then one of three ways it can become something else. A card stays on
  its spell whatever the spell has become. No card is only a bigger number.
- **The journey.** The string of 27 fights, the rest question and the two doors go. Three lands of three days, ten
  stops a land, about 20 fights and 8 other things a run; enemies stand in sight on the road and can be struck
  first; the night at camp is spent hero by hero (sleep, cook, train, sharpen, scout, keep watch, talk).
- **The band.** Alone, you lead up to three more heroes. Beasts as allies get no more work.
- **The lands.** Zone 1's Seedling Woods, Zone 2's Golden Steppes, the Henges.
- **Moved enemies.** One that is moved spends its next action walking back and cannot be moved again for two of
  its turns; a big enemy is never moved. What a hero laid ends when that hero falls.

**A fault found in 0.5.7 (and since 0.5.0)**: the Skeleton Archer's wind-up sound, `SFX_Skeleton_Alerted`, is a
looping event; sent once, it plays to the end of the fight. It goes with the next build.

**After the restart** (20:22): `land` (the walkable land, `/rpg walk`, first), `clips` (to a state that can be
merged), `growth`, and the Warrior's and Tank's lists, which were written by 20:31.

## 2026-12-21, 20:35 to 20:56 Central: 0.6.0, a land to walk and blows that land when the weapon does

**In the doc**: a new tab, "Cards and evolutions" (all five classes, one line each, and the eight plain spells that
change), copied to `docs/design/cards-and-evolutions.md`. Calls on the lists (Claude's): the changed plain spells stand;
the Warrior's Dread makes enemies run (its first draft was the Tank's Upheaval again); "keeps the lower of two dice" is
one status, Clumsy, for all classes; the Healer's "Tally" is "Reckoning". The story is taken as the agent wrote it: the
road is the Last Mile, where lost things go, its keeper is Tally, and the band is ten people who each lost something
that cannot be bought; the heroes lane draws those ten in place of its own fifteen (sent to Angel as a picture).

**Merged**: `lane/a1-clips` (contact on the hit for 66 moves, told and broken blows of the Brute and the Chieftain, a
flash of 50 ms and at most three a second, the endless skeleton sound out, `/rpg check 21 reel fights`, `/rpg fight
brute | chieftain`) and the first step of `lane/c-land` (`/rpg walk [woods | steppe | stones | oaks] [seed]`, `/rpg walk
back`: the game's own generated land as a world of its own, a gate, a road of eleven clearings with lanterns, scenes
beside it, Adventure mode there and his own mode back at home).

**0.6.0** (`cbcf48d`): 525 tests, 0 failures. sha256
`54e68d0aa736e7be291df675a754b07b71804006f7be415d61f8676a8614cb1b`, 9,637,155 bytes, the same on the PC. Validation boot
exit 0, no FAIL; full boot on a copy of RPGTEST exit 0, no SEVERE but "Reallocate". Every world closed, so **installed at
20:55 Central**, 0.5.7 moved to `old_versions/`. Tested, booted, installed: yes. Seen in his game: no; no player has
entered a land yet.

## 2026-12-21, 20:57 to 21:12 Central: he walks three lands; 0.6.1, the band in the fights

**Angel played 0.6.0** (20:57 to 21:03 on his PC; `Saves/RPGTEST/logs/2026-12-21_20-57-01_server.log`), on foot only: `/rpg walk`
(the Waking Wood, seed 13752, made in 9.4 s, 2.5 minutes in it), `steppe` (the Golden Reach, seed 45676, 7.7 s, 1.3 minutes), `stones`
(the Standing Cold, the third seed had a road, 11.3 s, 1.8 minutes). **Seen working for the first time with a player**: the transfer in, the
arrival, the way home, three times each, no error of ours. **A fault**: in the Henges the land has an edge; he fell to y -42 at x -518, z -7,
the game put him back 278 blocks away, and forty seconds later he typed `/gamemode c`. The `land` lane builds an edge that turns a walker
round. He did not start a fight. His own words on it: none yet.

**Merged**: `lane/d-heroes`. Every hero's seat no player fills is one of the story's ten (Quince, Yarrow, Barnaby, Hester, Linnet, Cobb, Nell,
Otto, Kit, Amos), two a class, picked by the run's seed, under their own name, in their own clothes, with a cheer at a won fight; the skeleton
stand-in is the fall-back. `/rpg check 22 [name | class | band]`. Six pieces of our own (two hats, a quiver, a shield, two capes).

**0.6.1** (`8d0e920`): 533 tests, 0 failures. sha256 `235754b84a055c38a7f871481761c5c24c33b52a6913ddef292f530979a55972`,
9,760,288 bytes, the same on the PC. Validation boot exit 0, no FAIL (one SEVERE of the server's own chunk storage as it closed); full boot on a
copy of RPGTEST exit 0. Every world closed, so **installed at 21:12 Central**, 0.6.0 moved to `old_versions/`. Tested, booted, installed: yes. The
band in a fight: not seen by anyone yet.

## 2026-12-21, 21:12 to 22:20 Central: he plays the first run on foot; a stop at the usage limit

**His words.** 21:17, with six screenshots of 0.6.1 (the ten in check 22, Otto's swing, a coop fight), and 21:20: "if you could also work on
updating the ui and all that, also a thing i would like to note is i dont like how you wrote the descriptions, for me it seems to little or too
much. not enough explain or over complicating". 21:26: "could you swarm i dont mind the usage it actually lets me do other things". 21:41: "i
think something i would like is that the characters are on the younger side, and the females more "attractive" the the guys also on the younger
side maybe some in 30s. i was thinking more of the heros kind of just meeting each other for the first time hense they start lvl 1 maybe meet up a
few times but i was thinking more they that the opportunity was right and fate led them together. sense this is like more fantasy i was thinking
older times where people didnt live as long you know. i left world you can now". 22:10: "usage almost out if you want to get to a good stopping
point".

**Installed in his game.** 0.6.2 at 21:44 (`4cff0c5`, sha256 `161c337b...`, 535 tests: ten landings of our own, the lands' edge). **0.7.0 at 21:57**
(`783ef2b`, sha256 `4b0f1087...1a744f0322`, 565 tests, both boots clean): `/rpg journey [new | back]`, the first slice of a run on foot, with the
journey's rules in Java held to the model on 50 seeds.

**He played it at once** (21:58 to 22:05, `Saves/RPGTEST/logs/2026-12-21_21-58-25_server.log`), and it worked for a real player on the first try:
gate, three sleepers ahead, an ambush (the Ghoul staggered), a fight won in 4 rounds and 92 s, the fork, the Cold Forge event, the Watch Ruin with
two finds, level 2, four cards, the night. **There it lost him**: he walked past the camp and through five more clearings, then left. A step that
waits must show where: a goal line that names it, a mark seen from afar, the road closed ahead, the band walking to the fire. That is the first
thing to mend (the message to `onfoot` is in its lane; the work had just begun). Before that he lost a coop fight in 3 rounds (106 s).

**Calls made (Claude's, Dec 21).** Every description says in one or two plain sentences what happens, with the real number (`rpg/words.json`,
332 texts, written by hand; the rule stands in the swarm's BRIEF.md); the status `buffet` is called Exposed, ranks are front row and back row. An
evolution keeps its spell's full strength and adds something. The band is ten grown people of 22 to 34 who meet as strangers at the gate; all looks
and all texts redone. No skipping a card, one "look again" a land. Growth's Java runs a fight on a thread that hands over. The last boss is
freed, not killed.

**The machine went down once** (21:43, too many Mavens at once on 8 GB): `mvn` in this workspace is a wrapper now that lets two run at a time.

**Stopped at 22:11**, thirteen agents at once, everything they had committed as it stood (commits "wip: saved as it stood", not compiled or tested).

**0.7.1, installed at 22:22 Central**: over 0.7.0 the young band (`lane/d-heroes` 29d3cff) and the stage's ground, worn things and motes
(`lane/a2-hits` 217f311, `/rpg check 23 ground | worn | mote`). 586 tests, 0 failures; sha256
`cfcfc6e50ed7a53f82e81eff8b51b93db5f5dda189a3e3b25148d59cd5fdb72a`, 10,677,020 bytes, the same on the PC; validation boot exit 0, no FAIL; full
boot exit 0. Not seen in his game.

**A mistake of mine**: `lane/c-road` was merged at a commit marked wip (c2ab8e7), whose texts had changed and whose fixtures had not: five tests
failed. The merge is taken back out (`e9ef14a`, a revert). When that lane is finished, its merge needs the revert reverted first
(`git revert e9ef14a`), or git will think its work is already in.

## 2026-12-22, 06:12 to 09:08 Central: the lanes come home while he flies; his words on the first run on foot

**His words.** 06:12: "Alright continue, but no pc so do what you can, how do you feel, think its going good? Need to do more research more references?
Anything you need go ahead and do that. You can swarm am abou too take off in airplane so I wont be available". 08:04, after 0.7.0: "the map was great
visualy and all that the path I think could be a few blocks wider and the areas that have events/fights could be more flat I've seen some where they are
on a kind of hily area. The flights are also pretty hard like I did taunt and my guy was killed in 3 hits, the enemy archer also seemed kind if io
always targeting my mage and healer and in like 2 shots they would die." 08:08: Claude Duet should help too (his tab "hytale rpg"): there is no way
from here into Duet; he was given a text to paste, and the branch `duet/loot` holds a page for it (`docs/duet/README.md`): the loot's rules, Python only.

**He is right about the fights, and it was measured**: on the journey as he played it one plain arrow took 77% of a Mage's full health in the first
land, a Heavy Swing 90% of a Warrior's; the archer aimed at the Mage or the Healer three times out of four (`AIM_BACK`: the weakest of the back row).
The clear rate (86% simulated) had hidden it, since the simulated player guards perfectly. **The target is new** (Claude's call): sizes first (a plain
blow 28 to 33% of the Mage, 13 to 16% of the Tank; from full to down in one round in under 2% of fights; 4.5 to 6 rounds), then 85 to 90% of
whole journeys for four heroes in the simulator. No enemy aims at the same hero twice running (`AIM_SPREAD`).

**Research** (his question; two topics, one page in the design doc's "Tools and research"): what waits must be said by several cues at once, warm tall
light means "this is next" and nothing else, a prompt has eight words at most.

**Merged into `main`** (`ef6e4d1`, whole suite with TablesTest: 898 tests, 0 failures):

| Lane | What came |
|---|---|
| `lane/c-road` | The journey's texts, a line that says what to do at every step (`Journey.todo()`); growth 2 on the journey in the model; **the enemies of three lands in Java** (`rules.foes`, `FOES=2`, off): 36 creatures, 30 tricks, 42 rooms, equal to the model on 68 scenes and 194,513 log lines |
| `lane/b-cards` | Growth 2 closed: 92 evolutions, 50 cards, 15 pairs, 8 trophies; every sentence of `words.json` held to the data (`check_words.py`); 47 sentences shortened by the lead |
| `lane/b-java` | **Growth 2 in Java**: all five classes in fights (410 scenes), whole runs (50 seeds) and journeys, equal to the model line for line; off (`GROWTH`) |
| `lane/d-enemies` | The enemies' model (36 creatures, two sentences each, `docs/design/enemies.md`) |
| `lane/e-voice` | Three strangers at the gate, first talks at the fire, a caption with a face in fights and on foot (`/rpg voice`) |
| `lane/a3-hud` | **The new fight interface**: thinned kit, the ten faces drawn by us, the move card in plain sentences, marks over the enemies (what, how hard, at whom); 40 scenes at three sizes, 0 faults |

Not merged yet: `lane/c-foot` (230f08b, done: a light, a mark with the steps to go, a line, the road held shut, the band leading; waits for the land),
`lane/c-land` (wider road and flat stops in hand), `lane/a5-bosses`, `lane/a6-forms` (new: the evolutions' own looks), `lane/a3-hud-part2` (the picks).

**The machine**: two cores for nine agents (load 17). `mvn` here serves first come, first served since 08:05, and leaves `TablesTest` (60% of the suite) to the
lead (`RPG_FULL=1`). The old agents could not be resumed after the night; new ones were started from written prompts (`prompts/dec22/`). The usage window
closed at 09:08; everything in hand was saved as wip commits; a check-in woke the session at 11:20 and the agents went on.

## 2026-12-22, 11:20 Central onward: everything joined, and a real server that boots here

He is still travelling; no new word. No PC.

**Joined into `main`**, each time with the whole suite green: the way on foot, the bosses' moments, growth on the journey and in the battle (`/rpg rules growth on|off`), the evolutions' cues (3902810,
997 tests with TablesTest); then the land, the interface's second part and the evolutions' own looks (f658ce5, 1028 tests without it).

| Lane | What came |
|---|---|
| `lane/c-land` cb703e0 | His two wishes of 08:04: the path 7 blocks instead of 3 with a free block on either side; every stop 27 blocks across instead of 21 and one height from edge to edge; the camp's beacon seen from the stop before; only what is next burns |
| `lane/a3-hud-part2` 9878557 | The pages between fights: picks as large cards with a painting each (157), events with their die, the night, finds, the end; `/rpg check 30`; `kit.pages` switches them off |
| `lane/a6-forms` 851e785 | All 92 evolutions seen on the stage: what flies, lands, stands, is worn and left; six guests, the sky, bodies lifted, thrown, grown; `/rpg check 26 <evolution, spell, class or all>` |
| `lane/a5-bosses` 9b4df2a | A boss comes, tells, breaks at half, falls; the hero's own weapon in his hand; `/rpg check 25` |

**A boot of the real server without his PC** (`tools/boot/boot_here.py`; tech notes, "A boot without the game"). The server's jar, which we build against, starts here on a base pack of stand-ins of ours: a flat world,
flat lands, and a body for each name of the game's that our data uses. So the server's own code reads our whole pack (`pack`: 230 names stood in for, 0 faults, exit 0), plays every evolution in a fight
(`forms`: 92 of 92, none left open), and lets the robot walk a journey (`journey`). At 15:49 the robot had walked the first land whole, with the evolutions on and easy numbers: gate, ten stops, two forks, three nights,
the boss, home, 665 s, 0 faults in the log. It cannot show how anything looks, what the client takes, or that a name of the game's is right.

**What the robot found, and what was mended**: it could not leave a stop (it walked 13 blocks out of one that is 13.5 from its middle now: the robot's fault); a journey taken up at a later stop ended at once with "The band could not
be brought in" (the ground there did not live yet, so the world did not take the bodies: `Realm.live`); after the first land's boss the journey stopped with "The next one is still being made".

**The journey goes on into the second and third land** (Claude's call: a run is three lands by the rules since Dec 21, and only the world's side was missing). The next land is made while the band picks after the boss, then they walk out of
the one into the other.

**How hard the enemies hit** (Dec 22, simulated journeys of 200 to 250 a band): with today's enemies and FOE .35/.38/.41, FOEHP 1.8/2.3/2.4 by land and AIM_SPREAD a plain blow takes 29 to 33% of the Mage and 14 to 16% of the Tank, nobody goes
from full to down in one round, and every band clears; with the new enemies (`FOES=2`) the five bands clear 85 to 89%.

**0.8.0 is made** (17:18 Central; `FragmentRPG-0.8.0-a.jar`, 20,211,309 bytes, sha256 `8f559b9f...bb56a3`, built from 0e72a54). Joined for it since 8607b26: the sites' last commit (9801941: 19 of 177 stops on six lands, where another road
or the land's end would cut a place, get the small plan) and the journey lane whole (af22e37 the set the game plays and the new enemies one word away; f32f1b3 with them on, who joins a fight has a body and a plate, which nobody had seen
missing: 75 in 252 fights stood there unseen).

| Checked | What came out |
|---|---|
| Whole suite with `TablesTest` on ed00e10 | 1,094 tests, 0 failures |
| Whole suite without it on 0e72a54 (no rule changed between the two) | 1,070 tests, 0 failures |
| The jar's own boots here | `pack` 301 names of the game's stood in for, 0 faults, exit 0; `forms` 92 of 92, 0 fights left open; `journey --until 2.2` with the numbers the game plays: gate, a place, three fights of three won (8, 9 and 6 rounds, by a robot that casts its moves in turn without thinking), the first night, home with its own hotbar, 419 s, 0 lines that speak of a fault |

`target/classes` still held 190 files of older builds (Evolve.ui, 75 pictures of the first pick screen); the jar is made from a clean folder, and the 141 interface and asset tests pass without them. The skill `ship-build` says "always" now.

**What a whole journey is like by the numbers** (simulated player, four heroes): today's enemies 99.8 to 100% of 1,000 journeys for each of five bands; the new ones 85.4 to 88.1% of 2,000. The easy side is Claude's call for as long as he looks at the
picture; the first lever if he finds it dull is `RD.FOE1` to `FOE3`, the real one is `/rpg rules foes on`.

**Lanes begun at 16:45 and 17:14, for 0.8.1**: `lane/c-folk` (bodies for the people of the road), `lane/t-robot` (a robot that quits, crashes, loses and presses everything), `lane/e-home` (the island between journeys), `lane/g-foes` (the new enemies'
tricks finished on the stage). The robot's first faults, mended on its branch and **not in 0.8.0-a**: a game killed within ten seconds after a fight lost his hotbar; quitting on the way into a land blocked the next one until a restart; a creature
the game does not know ended the journey for good. So 0.8.1 with these is what should go into his game, not 0.8.0.

**A journey begins brisk** (17:50; Claude's call, a rule of both sets). The robot's first two fights took 8 and 9 rounds, and a table by day showed why: the first day had the longest plain fights of the whole journey (5.3 rounds, 21 orders of the
simulated player, 13 before the retune), while the heroes know the least, and the third day the shortest (3.1). Each day now has its own share of the enemies' health (`RD.FOEHP1D1` to `RD.FOEHP3D3`, 0.6 on the first day; mini-bosses and bosses keep
their land's): 3.2, 3.9, 4.3 rounds in the first land, 4.7 to 5.1 after it; the new enemies 3.5, 4.4, 4.5, then 5 to 5.6. The minutes and the clear rates stay (`play` 99.9 to 100%, `foes` 84.0 to 88.4%).

**The first night evolves a spell** (18:55; Claude's call, in both sets). He called the evolutions "the grand design", and a journey showed the first one after 26 minutes (21 to 35 in 60 simulated journeys), behind the first mini-boss. Now it comes at
the first fire, after 11 (7 to 15): each hero has two moves that can change by then, the first spell and the big one. The mini-boss leaves the card that level would have brought, so a hero still ends with five evolutions and seven cards or more
(`RD.FIRST_FORM`; model, Java, `check_road_d20.py`, both sets' 36 journeys; a journey saved without growth is owed them in the same rhythm).

**0.8.1 is made** (19:47; `FragmentRPG-0.8.1-a.jar`, 21,036,560 bytes, sha256 `517dd309...c25195`, built from e828c9d, `main` since 20:02). Over 0.8.0: the first day's short fights, the first night's evolution, and three lanes:

| Lane | What came |
|---|---|
| `lane/c-folk` 469cdfa | Somebody stands there: Tally in his chair at every camp, the trader Pockets, eight people and seven kinds of creature at the fifteen events. They look up as he comes, listen, and do something about the answer. 23 clips of our own for the player's body |
| `lane/e-home` bced9c1 | **Home**: a journey ends, won or lost, on an island, and the next one begins at its gate. It grows in five stages (gate and fire, a ship, a lighthouse, a street, a village), keeps a stone for every run and a shelf of eleven lost things. Open by default (`/rpg home off`) |
| `lane/t-robot` 0a5e5e0 | A robot that quits, is killed, loses, strays and presses everything (`boot_here.py trial`). Mended: a hotbar lost when the game died within ten seconds after a fight; a quit on the way into a land that blocked the next journey until a restart; a creature the game does not know that ended a journey for good; a voice or a light that broke and stopped the way on; what he moved into a hotbar that is ours (his bag is locked now, by the game's own lock) |

Checked: 1,095 tests, 0 failures (every class but `TablesTest`, in eight small batches: Maven's one large JVM was killed for lack of memory with three servers beside it); the jar's boots: `pack` 318 names stood in for, 0 faults, `forms` 92 of 92, `homewalk 1` (a
visit, a lost journey, home again, his own world and hotbar back) and `homewalk 2 --keep` (the server started again, a journey won), 0 faults each. The architecture test is red in my own runner alone (it takes the simulator's test classes for the plugin's); the sources of `rules` name
nothing of the stage or the world.

**One Tally**: two lanes had drawn him; the one with the lantern on his stick stands on the road and at home.

**A wrong number of mine**: "What to try first" said 25 minutes for the first land. The model's own clock says 46 (40 to 54 in 40 journeys), 13 to the first camp and 28 to the first mini-boss. Corrected in the tab.

**0.8.2** joins `lane/g-foes` 71179a0 (the new enemies finished on the stage: deep wounds as a hatched end of the bar, each trick's word on the plate and a sentence on the card, moves in among the band and out again, fourteen drawn things, four boss scenes, `/rpg check 21 foes` as a
film of 29 takes) and the robot's last mends (nothing else begins while the island is put up).

`lane/h-places` f01535a came in as well: **five places to walk into**. The Singing Stones sing a tune of 3, 4, 5, then 6 notes, each stone with its colour, light and note, and it is walked back over five plates; the second wrong note wakes the dead. The
Lantern Fox runs a hollow in four legs and digs up a gift at the end of each for whoever keeps up; the last lies in a den of wolves, by choice. Dealt behind `RD.PLACES` (2 in both sets); a journey shows each of the five once before any comes again. `/rpg check 27` throws the
player straight up four times: what it shows decides whether the Kite Field can be built.

**0.8.2 is made** (21:01, `-c`, from d11ba8b; mended once more at 21:58, `-d`, see below). `-a` and `-b` were the same game with a test robot that stood to and fro on a line in every clearing (its own last mend, dcd88de, and my first
try at mending that); the walks and trials that hung on it showed that the robot, and not the place, was at fault. Now the road that led into a clearing lies behind it once it is in: it walked from the gate into the second land (stop 2.1.2) in 16.5 minutes of its own time, seven fights, 0 faults, and at the first
fire each of the four evolved a spell.

**The machine.** The session's environment was restarted at 20:21 with everything on disk; nothing was lost. Between 18:30 and 20:00 five lanes with their own servers and suites drove two cores to a load of 28 and ran the memory full twice (the kernel killed a test run each time). What
helped: one suite for all at the join, the tests in small batches (`all.sh`: eight JVMs one after another instead of one large one), and telling the lanes to stop theirs.

**What the last trials found** (21:00 to 22:30: the robot lane's list, the part it never finished). Three faults of the game, all of them about leaving:

| What | How it showed | What was wrong | Mended |
|---|---|---|---|
| He quits while the next land is still being made: no journey ever again, until the server starts anew | `onway`: "a land is being made for him for ever" | The old land closes behind him before the answer comes, and the task that would have said "he waits no more" was queued in it | fbf9aa9: said as he leaves (`OnFoot.waitsNoMore`) |
| `/rpg walk back` typed on a journey: home, with our screens up, the game's own parts hidden, at a pick the camera held | `words`: 70 lines, all of this one cause and the next (`/rpg home` on the road even told him to type it) | It went past the journey, straight out of the land | ec9f136: through the journey's own door (`Walk.go`); and whoever is taken out by a door that is not ours gets his screen, camera and light back where he turns up (`Screens`) |
| He goes home in the tenth of a second after a question opens: the camera stays out | `words`, at a pick | The second half of the camera's way out was sent after it had been given back | ec9f136: not to whoever is gone (`OnFoot.frame`) |

And one wish that was lost: `/rpg journey back` typed in the second in which the next land takes him in is remembered now, and done there (`switch` found it, `Journeys.turnsBack`).

Results, each on the build of its hour: `two`, `stop` (nine starts), `still`, `home`, `walk`, `meet` (41 answers at 18 places and events) and the first `back` and `switch` on d11ba8b; `words` (every command at home and at five moments of a journey: 70 lines before, 0 after), `foes` (six fights, five won), `pairs`
(30 pairs of commands, one typed on the heels of the other) and `elsewhere` (new: taken out of the land at five moments) on ec9f136; `onway`, `switch` and `quit` on the jar of it; `back` and `quit` again on 2825360. All at 0 faults at the end. `back` had found a small one: a title without a second line fails in the game's
own code, so "You find the road again." and "The land ends here." had never been shown (2825360). `quit` ran out of memory at its thirteenth land: a picture of the memory (`jcmd GC.heap_dump`, read with a small program of ours) showed the game's list of open connections holding on to every land the robot had quit in,
because the robot, unlike a client, never closed its line. It does now, and 13 lands leave one behind: the present one.

**What is new to his client.** `tools/new_to_client.py` (new) holds a build beside the one his game has read (0.7.1) and beside the fishing game's pack, construct by construct. The interface: 57 constructs, one of them new (hiding a sprite, on the pick page); the sprite stands in a group now, so none is. Run time: the same seven
properties as ever. Models, clips, particles, the sounds' format: nothing new. New are our sound groups, a weather and a world of ours, and blocks and items with 20 keys we never used; all of these the server reads first. It is a step of the `ship-build` skill now, and `docs/first-boot.md` 2.4 says what to switch off first.

**The clear rates with every rule in** (Java simulator, 21:07 to 21:15): `play` 99.9 to 100% (1,000 a band, 122 to 143 minutes), `foes` 84.0 to 90.4% (500 a band, 139 to 152 minutes; Tank, Ranger, Mage and Healer the lowest, the four without a healer the highest). The first night's evolution and the two places move nothing that would ask for new numbers.

**His PC was there** (22:28 to 23:43; he closed the game at 22:28 and wrote nothing). 0.8.2-e went over in four parts, its hash right, and was proven in the VM on the game's true files, for the first time since 0.7.1: no FAIL and no new warning in the validation boot, exit 0 on a copy of RPGTEST, all 318 names there, the three lands
with camps and places, home in five stages (0 of 38,079 cells wrong), the 29 takes of the new enemies with their real bodies ("Nothing has failed"). How: the tech notes, "Proving a build on the true files without him". What was read about the enemies: `docs/lanes-2026-12-22/foes3-read.md`. He was asked at 23:05 whether to install.

**What only the true files could show: the wait at the gate.** The robot's first land took 84 s, where Dec 21's log said 10. Two things were in it. The machine was slow that hour (the installed 0.7.1 took 27 s for the same land). And we had made it worse: since the road was made longer, all 196 columns of a land were asked for at once,
the beginning first, in the belief that the game makes them in that order. It makes them in any order, so the 40 he waits for came nearly last: 35 to 51 s until he could go in; and a Standing Stones land without a road, of which there are three or so before one is found, was made whole each time (99 s). Now the beginning is asked for alone and the
rest once there is a road, eight at a time while he looks round and all of it after 15 s, or at once when a stop waits for it: 12 to 24 s for the first land, 34 s for the third, in the same slow hour (`Realm.Beyond`, 3d0eedd). Whoever is quicker than the game is told that the road ahead is still being laid.
The stand-ins could not show it, because their generator has nothing to make; `boot_here.py --slowland 90 | 250 | 1200` gives them its pace: in after 4, 10 and 48 s, the rest done in the first fight at 90 and 250, and at 1,200 he waits at the end of the finished land and walks on when it stands.

**0.8.2-f** (00:00; 21,459,306 bytes, sha256 `0e5b3794...8ba11c`, built from 3d0eedd): 1,126 tests, 0 failures; `pack` 0 faults; `two` (four minutes, two journeys) and `quit` (thirteen moments) with lands made at 90 ms a column, and `onway` at 100: 0 faults each. It is not on his PC yet: that had dropped off the line at 23:43.

## 2026-12-23, 16:26 to 17:29 Central: he plays the whole first land; 0.8.2 is in his game

His words, 16:26: "go ahead and update it, ill play and you can watch, and see what you think and what needs fixing/improvments"; 17:14: "alright think thats good enough video if yo want too look at it"; 17:28: "can i just exit and itll save?" (yes: he left at 17:29).

**0.8.2-f was installed** at 16:27 and read by his client without a fault: every new `.ui` file, model, sound, the weather and the worlds of ours. Looked at in three ways: the server's log line by line while he played, the client's own log, and his recording (44 minutes, on his PC), cut into stills.

| When | What happened |
|---|---|
| 16:29:40 | `/rpg journey new`; the land let him in after 6.6 s |
| 16:30 to 16:46 | Three fights won (3, 4 and 6 rounds; 114, 119, 147 s), a shrine, the Singing Stones (two wrong notes, the dead woke), the first night: 8 minutes, 4:47 of them on four evolution pages in a row |
| 16:49 to 17:01 | The Wolf Den (missed, a Wolf joined), the mini-boss: **14 rounds, 6 min 35 s**, Tank and Warrior down once each; then eight cards in a row, 4 minutes |
| 17:02 to 17:07 | The Lantern Fox (three gifts), an ambush, the Fallen Tunnel, two short nights |
| 17:07 to 17:13 | The Trork Chieftain: 9 rounds, 5 min 29 s. No fight lost. The first land took 43 minutes; he walked on into the second |

**What it showed, and what was done** (0.8.3, the next entry). The list went to him after he had left the world; at 18:35 he was told what of it was mended, with a picture of the painted heads.

| He met | The cause | Now |
|---|---|---|
| Thrown 15 to 60 blocks by an invisible hand, twelve times, in places and at every camp | Our shove had no `VelocityConfig`, so nothing slowed it; and the road's guide took a place's and a camp's own ground for "off the road" | The game's own shove, a guard behind it, and a camp and a place are his to walk about in (`Guide`, `Wander`) |
| Flames over a third of the picture, all the way | The staff's own fire, seen from the hand that holds it | His staff on the road burns only in a fight |
| A fork he could not read, "No way through there" twice | Two ways, no sign over either; the straight one is shut by brambles | A mark over the mouth of each way, seen from the fork's start |
| Clicks that did nothing, some thirty | "Click a friend" on a fallen friend; clicks beside a plate; a second press that passed the turn; Body Shield at the back rank | Every refused click says why, in its own words; a click on a plate's signs shows the card; a fallen friend is put to the rules; the last enemy need not be aimed at |
| "Linnet" across the whole screen | A name over a head half a block away | Names are down within 4.2 blocks |
| News late, cut in two, over each other | One line under the bar for everything | One voice for the road, whole sentences, in turn |
| Hytale's Q, E and R slots; the camp's furnace opening his real bag | The abilities' part of the HUD was not hidden; F on a block was the game's | Hidden; F at a camp means the camp's thing |
| The camera through his own head and into a wall (shrine, Wolf Den) | One fixed eye for every question | An eye chosen for each (`Shot`, `Motif`) and a cut there and back |
| The mini-boss 14 rounds long, ten of them on the Brute alone | Its health was set for the 8 or 9 rounds of a simulated band, and two Wolves had joined it | Half the health, and it is angry sooner (the numbers: the next entry) |
| A wolf without a face on the turn bar | The game's picture would not show; nobody knows why | A painted head of our own for all 38 creatures |
| The same sentence four times at the fire | Each row told the task, not the hero | A row says what that hero gives up |
| Linnet on her knees in every fight | The axe's stance with a staff in it | She stands, the staff upright |

## 2026-12-23, 17:29 to 21:30 Central: 0.8.3, what his play asked for

He was away from 17:29 on and his PC dropped off the line at 18:36, so everything here was made and checked in the workspace. By hand: the mends of the table above. By three lanes: the big ones' numbers, the picture of a question, the
painted heads (their reports: `docs/lanes-2026-12-23/`). Joined on `join/next`.

**Shorter fights against the big ones** (lane pace). A plain cut in health would have made them duller as well as shorter, so three things they already do come sooner. `play`: `MINIBOSS.hp` 2.25 to 1.1, `BOSS.hp` 3.6 to 2.65, both angry at two thirds of their
health (`enrage` .667; the mini-boss had none), the Brute bursts after two sword hits (`BLOAT` 2). His band needs 6 rounds for a mini-boss (8 or 9 before) and 6 or 7 for a boss (9 before), 300 simulated journeys a band. What 0.8.0 to 0.8.2 played is the set `play082`.

**Each land has its own enemies from now on** (Claude's call: `Switches.PLAYS`; `/rpg rules foes off` brings the first eight back). He came into the second land and would have met the first one's eight again. A journey saved among the old ones goes on among the new
(`FoesUnderWayTest`). For them the lane mended what nobody could end: the last boss's Tentacles wither once a third of its health is gone, and **the last of the band still standing hits twice as hard and is hit twice as hard** (`LAST` 2, the lands' set alone); nearly
every fight that had run to the limit of 30 rounds was a Tank left alone. The Feastmaster rings for his dinner at once (the bell had rung once in 50 journeys).

**How hard they hit** (Claude's call): 30% softer than the lane tuned them (`RD.FOE` 0.7 wherever they play), until `/rpg rules hard on` is said. The reason is a row of the lane's, played again here with `RD.FOE` (his band, 100 journeys a cell):

| The simulated player strikes at random on | 1 turn in 10 | 3 in 10 | 5 in 10 |
|---|---|---|---|
| The first eight, as he played them | 100% | not measured since the change | 100% |
| The lands' own at full strength (200 journeys for the first, all the lane's) | 93.5% | 67% | 17% |
| ... 30% softer, as they play | 100% | 98% | 82% |

His first mini-boss took as many rounds as the slowest of the last kind, and he meets 36 creatures whose tricks he does not know.

**Whoever he has never met is shown to him** (Claude's call). 28 ordinary creatures with a trick each: as a fight opens, the camera goes to the first two kinds he does not know, its name comes up, and one line that says what it does and what to do about it. A click cuts it short;
the profile remembers it for good. The scene and its lines: `moments.json` (`meets`), `docs/design/moments.md`. The Goblin Guardian now holds its door up for as long as it stands, and the Miner stays bent over his stuck pick: two poses the client repeats.

**The pictures of a question** (lane camera): for each, an eye is chosen out of a ring round what is asked about; of 1,290 questions on seven lands 47 had no good one, all at camp stations. The way there and back is a cut, since every glide out of his eyes leads through his own head.

**The heads** (lane heads): all 38 creatures have a painted head of ours on the turn bar and the plates (`creatures5.py`, `Faces`), so the wolf that would not show is a matter of the past.

**A wrong tool of ours**: `boot_here.py` had stopped with exit 6 since the staff of the road got a parent interaction; its stand-in for an interaction had no type. Mended (f4d8dfe7).


## 2026-12-23, 21:30 to 2026-12-24, 02:05 Central: the art pass for everything, eleven lanes

**His word.** Dec 23, 21:12: "If you want instead of going to the pc, try to do the art pass for everything, seems like you are a bit already"; 22:57: "? The entire art pass for everything? Including ai is done? Like I said to do?" (read as "including the UI"). So every part of the game got
its look, in lanes that each had one kind of thing, the elements' colours and matter fixed for all of them on one page. The five-hour limit of his plan stopped every agent a little after 2:00; nothing was lost.

| Lane | What it made |
|---|---|
| casts | What gathers in the hand is what flies: a body of blocks for each element, ten kinds of arrow, stones and bombs that are lobbed |
| wards | Shields of iron, light and rock that crack and burst, eight mends, nineteen gifts |
| marks | What a status looks like on a body, waves that run over the ground row by row, what is left on the ground, how a body goes when it dies |
| blows | Every blow lands as its own (34 pictures), the big ones' great moves as scenes |
| screens | The whole interface: the die in its dish, the plates, cards with a painting each, pages, the crests of the great moments |
| heroes | The band's clothes and weapons in three steps, one a land |
| scenes | The moments between the blows: five ways of winning, a level, 92 evolutions shown as they are taken, eight bosses' entrances, the gates of the lands, the journey's end |
| sounds | 271 new sounds, made to what is seen |
| camp | The camp as the band's own: signs, corners, trophies of what was beaten, five places rebuilt, forks with painted signs |
| road | The map of the journey, the ways' sheets, what the strip shows, footsteps, what is found |
| forms | All 92 evolutions looked at twice; over thirty drawn again |

Their reports: `docs/lanes-2026-12-24/`. The tool that made it possible without his PC is `design/render/reel6.py`: it plays any move, any evolution or a whole fight through the stage's own cues and films it, 0.15 s a picture (with `world/Reel` in the tests). Joined on `join/090` as each was done.
**Claude's calls in it, his to overrule**: the band's gear grows a step with each land; whoever has something to learn waits on foot for him (row mode is the old way); blows of the lands' own enemies 35% softer (`Switches.GENTLE` .65, it was 30%); at a land's gate its name comes first, then the map;
the gem over whom a blow is meant for is red gold, whoever aims, and blue-white only for a friend's help.

## 2026-12-24, 16:29 Central onward: Claude plays his game while he is away

**His words.** 16:29 "Continue"; 16:31 "yea so do all that, swarm/run agents, go ahead and run hytale your self to test, ill be away for a few moments"; 17:42 "I wont be here anymore when you take control, so that section might block you. Do whatever maybe it wont". It did not.

**0.9.0-a went in, and half of its interface was red crosses.** The client packs all custom interface pictures into one atlas of 134 M px and draws a red cross for whatever finds no room; ours had grown from 38 to 121 M px and 1,622 pictures were turned away. No test here could have known. The interface's
lane cut them to 44 M px with nothing lost on a 1920 by 1080 screen, and `AtlasTest` holds the sum at 60. **0.9.0-b** (32,070,484 bytes, sha256 `69890234...`) was installed at about 18:08 and shows every picture; the client's log has no new line about it.

**Seen in his game** (two recordings of 16 minutes in `Videos/Captures`, 17:22 and 18:11): 18 of the Mage's evolutions, all of the Tank's and the Healer's; a land's crest and the map; a camp at night; the whole fight against the Feastmaster (his entrance, his anger, Dinner Bell, Belly Quake); a won fight; the page
"Evolve a spell"; the band in its second set of clothes. It ran smoothly (no picture stood still for 0.09 s in the 110 s measured) and it is what the film tool had shown.

**What only his game could show, and what was done about it**

| Seen | Done |
|---|---|
| Red crosses in place of the small pictures | The atlas, above; proven in his game |
| His own hair and clothes gone from the moment he turned Giant | Sent again with every change of size (`FormCue.clothes`); proven in his game |
| A Ward she cast on herself sent purple crystals up round the enemies | What one casts on oneself flies nowhere (`StagePlayerTest`) |
| "Turn the 6 into a 15?": a hit for 70, and a hit for 70 | The card says what Afterglow adds |
| "Stands" over every enemy that Daybreak had dazzled | "Dazzled", and "Resists" where it failed |
| "Deep wound" and "Sidestep" four times over one another when all four are struck | One word for neighbours who are struck by the same blow; everybody's number stays |
| The stone of the turn hung over the number on a die that is held (Coiled Blow) | It hangs over the die |
| The staff in his hand over an eighth of the picture | 0.7 of its size on the road, the axe 0.8 |
| The strip at the top over a land's name; a speech over the map; the same sentence said twice; a card that names an enemy out of reach | The interface's lane |
| Noon lit the ground green and blue: midnight, and the place's own lamps | The evolutions' lane: straight to midday, one gold |
| "Let one skill go" is still the old bar with a stiff text; Sanctuary's card cut its line short | The interface's lane |
| A crater's rim before the lens as the boss fell; a mage's stones still round him in the won scene; four things at once on one enemy | A new lane, `eyes`, looks at whole fights |

**A test that had failed since the camp's lane** (`DayTest.onRoadsFoundInLandsToo`) was right: since a fork's ways are made to part, a quarter of them ran round behind the next clearing and some over the road that leaves it. They come from its west again (`Trail` `BEHIND`, `TrailTest`, twelve lands).

**19:00 to 21:47: three more builds, three more films.** Every world was closed at each install, and his own save was put back afterwards each time from the copy beside it.

| Build | In his game from | Size, sha256 | What was new in it |
|---|---|---|---|
| 0.9.0-c | 19:03 | 40,661,532, `33342275...` | What the first two films had asked for |
| 0.9.0-d | 20:36 | 40,826,527, `6a00c77a...` | No strangers beside the last boss; won scenes that begin clean and show four faces; a page for a fifth spell; what hides what in a whole fight (lanes `scenes`, `screens`, `eyes`, second rounds) |
| 0.9.0-e | 21:14 | 41,449,404, `91ff4981...` | How each of the eight bosses falls (lane `falls`), and the mends below |

**Three Warriors, an Eye and a Spectre too many stood beside the last boss.** What the game is given on ground that does not live yet it refuses, keeps, and brings back later by itself, as a creature nobody holds. Nothing of ours is put down now before the ground is asked (`Realm.lives`); `trial strangers` counts them.

**Seen with -d and mended in -e**

| Seen | Done |
|---|---|
| "3 enemies: 7 steps", and nobody there | Light and steps stood at a tall totem ten steps before them; they stand at the enemies themselves |
| After the last boss the parchment with the gold, then the band at his elbow, then the trophy before everybody's face | It goes straight on to the last gate |
| Nell walked into him and stood in his picture for four seconds | Whoever comes up to him while he stands stops 2.8 blocks off, beside the others |
| Three numbers on one another (Ember Swarm) | Numbers over one body stand in columns (`Pops`) |
| The cut to the band was a swing | It was sent while time was slowed (tech notes) |
| The third to be met at the gate stood behind its post | In the open gate |
| Night Watch at 19:12 by the clock of the sky was still too dark | 18:36 |

**Seen with -e** (`/rpg journey here`, new, brings a tester before whatever waits): the last boss's fall, the won picture, the last gate, the page, home; a fight against five goblins of the second land from the first sight of them to the victory; two forks; the Witch's Pot; a card for each of the four; the crest and the map of the Golden Reach; its camp.
Twenty stills of it went to him (`in_your_game_4.jpg`, `in_your_game_5.jpg`). What it showed, and what was done about it (0.9.0-f):

| Seen | Done |
|---|---|
| The sign on the right hung over a road that led to the left | Three of eighteen forks in true lands: an outer way ran over the others. Such a fork is looked for again elsewhere; now 0 of 18, and 0 of 75 by hand (`TrailTest`) |
| "Barnaby's turn" under a goblin's flag | It was Last Straw's extra turn: "Barnaby acts again!" on the bar and on the rail |
| At the last gate the four stood one behind the other | A row before the eye, each looking into it (`foot/Row`) |
| In a road cut into the ground two of the band filled half the picture | Where neither side has room they go behind him (`Room`) |
| Whoever quits in the middle of a journey comes back into a hall of portals of the game's own | He is brought home to the island and told that his journey is saved; `trial quit`: 0 faults |
| The Goblin Guardian is introduced as a door, seen flat | He is shown from the side |
| Bosses look small, their fights are seen from far off; what an enemy does runs off the strip it is written on | Two lanes, `stage` and `card` |

**21:47 to 23:39: 0.9.0-f.** While Claude mended what the third film had shown, four lanes worked beside it; the stage's came in last (23:16).

| Lane | What it brought | Its own numbers |
|---|---|---|
| card | A card of our own for each of 28 enemies (what it does in white, what to do about it in gold), a crest for each of the eight bosses, 17 sentences said again | the atlas 52.5 of our 60 M px |
| scenes, fourth round | What a boss wears from its half on (nine things), an elite's sign and its word (five), the next land's gate coming up before him | - |
| sounds, second round | 44 sounds: the eight falls, the halves, the elites, what was still silent | the Spider, the Mosshorn and the Void Tentacle (and the Voidtaken Bear's hurt) still borrow a voice; 44 of the 92 evolutions have no sound of their own |
| stage | A rank is a zigzag of short lines (`stage/Crowd`), bodies are looked at as they are seen, seven bosses are giants | of 604 packs: the lens at most 1.14 times back (it was 1.86), a hero at least 142 px high (90), a land's boss at least 1.73 times a hero (1.16), nobody under a plate (433) |

Claude's own part: the sentence of a boss's coming-in stands 0.7 s longer; whatever a boss or an elite wears waits deep under the floor until its clip begins (it had shown in its rest pose); a fork whose ways cross is looked for again; the tests that the new forks moved.

**What proves it**: the whole suite, 1,301 tests and none failing, and the 25 of the tables; every generator writes what is committed; the pack boot, 0 faults; the validation boot and a full boot on a copy of his world with the game's true files, both exit 0; `new_to_client.py`: nothing his client has not read before; the trials on this very build: `quit`, `leave` (10 starts), `won`, `lose`, `strangers`, 0 faults each.

| Build | In his game from | Size, sha256 | Built from |
|---|---|---|---|
| 0.9.0-f | 23:39 | 44,214,584, `631857f5...` | b0c7732d |

**Not seen in his game.** His client loaded all of it (RPGTEST stood open from 23:39 to 00:51 while the leave to record was waited for; nothing new in the client's log). At 00:51 on Dec 25 he wrote: "Can you get to a good stopping point, and quit the game". The world was left by its menu, the game closed, the screen given back.
No fight and no step of a journey was played with this build, so his save is byte for byte the copy. What was to be looked at stands first in `docs/status.md`.

**How a leave behaves**: asking for the system keys (Win+Alt+R) by a new request clears the leave for the whole screen, which then has to be asked for again; and each question waits until he looks at his phone (24 and 71 minutes this night). Ask for both at the very beginning of a session, the keys first.

## 2026-12-25, 11:28 Central onward: he watches it played; smaller, quieter, richer
11:28: "go ahead and continue". He had opened RPGTEST himself. Claude played 0.9.0-f in his game until 11:44, filmed whole (`Captures/Hytale 2026-12-25 11-30-03.mp4` on his PC, 849.5 s).

**Seen of 0.9.0-f, and right**: the Chieftain's and the Brute's moments (`/rpg check 25`), a real fight with the Chieftain (close ranks; he is a giant now, his swings reach; told blows, Smite, Explosion), his fall with the crown, the won picture with the trophy, a card for each of the four, the next land's gate coming up, the map, the better weapons, the Golden Reach, a fight against goblins with their cards and Ember Swarm, the Golem's coming-in, the Feastmaster's fight, Black Hole learned.
**Seen, and to be mended**: tall grass stands between the lens and the feet; the trophy's light paints the night red, and it vanishes when a card is chosen; "The Signature is not charged"; chat lines that say what is on the screen; `/rpg check 25` knew two bosses of eight.
**Not seen**: the third land (Voidtaken Bear, Void Guardian, Great Void Eye), Hedera, elites, a fork, coming home after quitting, the last gate's row, `/rpg check 26 all`.

**His words, 11:43**, while he watched, with two photos of his screen (a fight; the purse line): "Something I dont like is there still feels like theres to much words, like for one; on a good roll stagger.... dont stink it needs to say all of that, and thats just one example and I dont really like the allies talking, think the ui is too big maybe like 30% smaller anither thing i dont like is the enemies have all this clutter above their names. Still feel like the rewards are to empty like 25 gold and one bread doesnt feel like enough maybe other things?"
**11:52**: "Didn't we talk about having the people level up their natural stats? Like giving plus 1 strength to the warrior/ attribute points? Another thing would be the art for the spell cards think they are not good enough like too little texture in a way. I was thinking maybe building a base of operations and their we could have everything; stats, upgrades, heros ability/stats/ and more, and lot more you can think of. Like other games. Also get more references more and more, think about ui, spacing, and more get more skills if you think they'd help. Pc will be off for like an hour"

| He said | Made of it (rows in the main tab; Claude's calls marked there) |
|---|---|
| Too many words | At most 60 letters, the number first; the long sentence behind a right click |
| The allies talking | Nobody talks unasked |
| The interface too big | All of it at 70% |
| Clutter over the enemies | A small picture with its number and a thin line for health; the chance to hit only for the enemy under the pointer |
| Empty rewards | A chest after a won fight: three things float over it, the band takes one (weapons, charms, bottles, relics); timber, stone and crystal for the base |
| Attribute points | One a level for each hero, placed by the player; steps at 3, 6 and 10; a page for each hero. Decided at the start of the project, never built until now |
| The cards' art | Every picture made anew, as a lit scene of blocks painted over |
| A base of operations | The island a journey ends on, with places raised from what comes home (the doc's new tab "The base") |

His save went back at 11:44, the world closed. Eight lanes run since then from d790f287 and `build/0100`: s1-small, s2-words, s3-things, s4-chest, s5-points, s6-paint, s7-refs, s8-base (their pages: `prompts/dec25/` in the swarm's folder).
Claude's own on `build/0100`: where a fight stands the grass is cut short (`Dresser.mown`; the test fails without it), and `/rpg check 25 <a word of its name>` shows any of the eight bosses with its own company.

**15:00 Eastern: the limit.** All eight helpers stopped at once, none finished; he was not told until Dec 28.

## 2026-12-28, 11:20 Central onward: he asks about Terraria; how we work changes; the RPG waits
12:20 Eastern he asked how good Claude is at modding Terraria. 12:35: "no just wait, usage real low right now, also could you give me a prompt too tell it cause i think we had a problem; example i said lets do all the code of the finished game and we'll tweak start to start you agreed, but dont think that was the right choice, another thing we did was focus on one spot which you agreed but still think that came out wrong and the we decided to make the starting base camp which i think wouldve been better early on, like the stat points for the heros werent even in the game yet when i said that like 10 prompts ago. ive also seen XQC videos and he gets a lot done ... so whatever he doing good if you could add that for both and last thing the skills aswell git and everything".
Made of it: the section "How we work since Dec 28" in `CLAUDE.md`; `docs/promised.md`, a list of what he asked for and whether it is in the game; the lanes' work in hand committed and pushed as it was; `docs/status.md` with a thin order for the next build. For Terraria (a mod of its own, not in this repository): a prompt, rules, three skills, a plan and ideas as `terraria_starter.zip`.
Nothing was built, tested or installed.
