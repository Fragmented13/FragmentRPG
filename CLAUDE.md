# FragmentRPG: notes for Claude

A turn-based dungeon RPG played inside Hytale with Hytale's own creatures: a server plugin (Java 25, Maven) with its
own asset pack. The owner is Angel ("Aos" in game), a solo hobbyist who does not write code and reads on a phone.
Claude builds everything: the rules in a Python reference model and plain Java, the stage that turns a fight into
timed cues, the world side that plays them in Hytale, every asset by script, and the play-tests in his game.

- Design doc (the original for every decision): https://claude.ai/artifact/HT4z6yHfVeFph3org1xaAr
- Mockups canvas: https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP

This file holds only what every session needs. The story of how the project got here is `docs/history.md`; each
session in full is `docs/build-log.md`; where things stand now is `docs/status.md`.

## How we work since Dec 28, 2026 (it comes before every rule below that says otherwise)
Angel, 12:35 Eastern: "i said lets do all the code of the finished game and we'll tweak ... you agreed, but dont think
that was the right choice, another thing we did was focus on one spot which you agreed but still think that came out
wrong". What came of it: the first fight ran on Nov 29, the first run he could walk on Dec 21; attribute points were
decided on Nov 29 and not in the game on Dec 25; the base came last.
1. **Say it before you do it.** When he proposes a plan: its biggest risk in one sentence, what you would do instead,
   then he decides. Plain agreement is no answer.
2. **Playable first.** A session ends with something new he can try in his game, rough if need be. Two sessions
   without: stop, tell him, cut the plan down.
3. **Everything thin before anything thick.** A new part goes in with its plainest page and borrowed looks; it is
   polished after he has played it, one session a part.
4. **`docs/promised.md`** holds what he asked for and whether it is in the game. The oldest missing row comes first,
   or he is told why not.
5. **Two helpers at most at a time**, and a word to him before anything large. Eight of them used up his five-hour
   limit on Dec 25 at 15:00 Eastern and stopped half done.
6. **From xQc's way** (looked up Dec 28): a crude version running fast, played, its faults said out loud, changed at
   once; he records himself playing and talking and lets the agent watch. Not his swarms.
7. **It is for him and his friends**: a part counts when several can play it together.

## Start of every session
0. Read `docs/promised.md`: name the oldest thing he asked for that is not in the game.
1. Read `docs/status.md`: what is installed, what waits on Angel, what is next.
2. Read the last entry of `docs/build-log.md`.
3. Load the skill for the task (next table). A skill is `.claude/skills/<name>/SKILL.md`, most with a
   `reference.md` beside it that holds the standing text; if a skill is not offered by name, read the file.
4. Read the doc for the task (the table after it; `docs/index.md` is the long index).
5. Read `docs/handover-2026-12-21.md`: Angel's direction of Dec 21 and the four lanes of work it sets.

## The project's skills

| Skill | Use it when |
|---|---|
| `change-rule` | a rule, number, class, skill, creature, upgrade or subclass changes: doc, model, checks, tables, export, Java, fixtures, tests |
| `tune-balance` | clear rates are measured or tuned |
| `ship-build` | a build leaves the workspace: version, tests, package, the two boots, staging, the hash, the install |
| `drive-fight` | the game is played, filmed or checked on his PC by computer use |
| `new-hit-effect` | an effect, prop, bolt, flash, shake or hit stop is drawn, tried or put into a fight |
| `fight-interface` | the HUD markup, a kit texture or the road's questions change |
| `measure-a-screen` | a screen is laid out, shrunk or judged: share covered, words, boxes, air, letters, against numbers |
| `stage-and-camera` | seats, ranks, the camera's shot, a stance, a hit's place or a move's timing change |
| `hytale-facts` | a Hytale API name, asset key, `.ui` property, clip or sound is about to be written; after a game update |
| `mock-tools` | a mock, board, render or kit picture is made with the scripts under `design/` |
| `sync-design-doc` | the design doc is read or changed, or a tab's copy is refreshed |
| `log-session` | a session ends, a long stretch of work ends, or the context is about to be compacted |
| `verify-before-done` | work is about to be called done, passing, booted, installed or seen; a number is about to be said |
| `debug-root-cause` | something fails or looks wrong |

## Where things are

| For | Read |
|---|---|
| Angel's decisions, the game's pillars, a run, the classes | `docs/design/main.md` ("Decisions so far") |
| The turn rules: the die, ranks, rests, powers, reactions, styles, subclasses and upgrades | `docs/design/d20-draft.md`, then `rules/rules_d20.py` (its own description first) |
| How a turn looks and moves; the bar a skill is held to | `docs/design/motion-vfx-gui.md` |
| Engine facts, every Hytale name we use, what each build showed in the game | `docs/tech-notes.md` |
| The next code steps, as prompts | `docs/prompts.md` |
| The whole game reviewed, the calls made from it and the build order (Dec 16) | `docs/design/review-2026-12-16.md`; the eight lanes' specs are `docs/review-2026-12-16/` |
| Tools, research, Hytale's own docs and art rules (Dec 16) | `docs/design/tools-and-research.md` |
| What another game does and what to take (Grimwilds) | `docs/design/grimwilds-study.md` |
| Any other topic, by task | `docs/index.md` |
| Why something is the way it is | `docs/history.md`, then the build log |

## Build and check
- JDK 25 and Maven. In the cloud workspace: `export JAVA_HOME=/opt/jdk25dl/jdk-25.0.5+8
  PATH=$JAVA_HOME/bin:/opt/maven/bin:$PATH` (if the JDK is gone, Temurin 25 unpacks there; the system Java is 21
  and cannot build this). `mvn -o` works offline once the server artifact is in `~/.m2`.
- `mvn -q test`: every test, about a minute. It holds the Java rules to the model line for line, every action's cue
  list to the Motion tab, the stage's maths, the interface against the game's real command builder, and every
  generated asset.
- The model, from `rules/`: `python3 rules_d20.py runs | fights | met | tiers | tune | trace` with party names and
  `KEY=value`; `python3 tools/check_d20.py` must pass. Python 3.12 or later.
- The Java simulator prints the model's output about 30 times faster: `mvn -q test-compile exec:java
  -Dexec.args="runs 1000"`; also `lines n`, `runlog n`, `cues N`, `pace n`.
- `mvn -q -DskipTests package` builds `target/FragmentRPG-<version>.jar` against the server artifact from
  maven.hytale.com. The version lives in `pom.xml`, `src/main/resources/manifest.json` and `RpgPlugin.VERSION`.
- `python3 tools/boot/boot_here.py pack | forms | film | journey | trial | homewalk` boots the real server here, on stand-ins of ours for the
  game's files: it reads every asset of the pack, plays every evolution, or lets a robot walk a journey. Run `pack`
  and a `journey` before a build is called ready; how anything looks still needs his game.
- `grep` is a shell function here: use `command grep`. Two cores: a long job runs in the background and is waited
  for with an `until` loop under the call's time limit, never with one long `sleep`.

## Rules that hold in every session
- **The rules are plain classes.** Nothing under `dev.fragment.rpg.rules` or `dev.fragment.rpg.stage` imports
  `com.hypixel` or the `world` package. Classes that touch Hytale go under `dev.fragment.rpg.world`, and only play
  out what the rules decided.
- **The model is the reference.** `rules/rules_d20.py` is right until the design doc says otherwise. A rule or a
  number changes in the order the `change-rule` skill gives, starting in the design doc.
- **Generated files are never edited by hand**: `src/main/resources/rpg/{rules,skills,classes,creatures}.json`, the
  fixtures under `rules/results` and `rules/traces`, the HUD markup, the kit's textures and `kit.json`, the particle
  assets, the props and `props.json`, `forms.json`, `takes.json`
  and `foe_takes.json`, `home.json` and `home_cells.json`. Change the generator and run it.
- **A number is read off its tool in this session before it is said or written.** A mock or a doc takes a rule's
  number from the model, never from memory.
- **Never guess a Hytale name.** Read it (the `hytale-facts` skill) and note it in `docs/tech-notes.md` with the
  game version. An untried `.ui` construct goes into no file before it was tried in his game with Angel told.
- **Never commit** Hytale's own files (anything out of Assets.zip, the server or sources jar), downloaded reference
  pictures, notes or stills of another game, jars, or generated output. Names read from the game are facts and may
  be written down.
- **Our own names.** No name borrowed from another game or the tabletop game goes into a doc or a file. Mocks use
  original stand-in creatures, never Hytale's art.
- **The look now, in large groups** (Angel, Dec 21; main tab, "Look before rules", "Large checks"). What exists is
  made to look good: motion, hits, statuses, boss moments, the interface, sound. One build and one filmed session
  cover a whole group of changes, never one animation or one effect. The cards are reworked alongside on his
  pattern (no upgrade is a small percentage; the d20 tab's last section); balancing waits. Quality comes before
  the engine's defaults: add or change what it takes. The layout and the controls are done properly, as ever. The
  Motion tab's bar (wind-up, hit, something left behind, length, nothing covering it, a calm version) is the bar,
  and `BarTest` holds a skill's timings.
- **Heroes and enemies first** (his word of Dec 21, taken as the working rule): the allies stay as they are and
  get no new art, cards or picks until he says.
- **Builds.** A build is installed into his game without asking, with every world closed, and the chat says what
  went in (Angel, Dec 12). Every staged file gets a new name. A build that changes what the client parses and was
  not seen in his game is staged, not installed, unless he said otherwise.
- **His PC.** Never open the game with `computer_open_application`. Do not drive the game while he is away unless
  he set it up for that: the Claude window comes up over the game and takes clicks. Fetching anything into the VM
  needs his word. Read vanilla assets in place.
- **Whose call.** Angel's decisions are the "Decisions so far" table of the main tab; a row is Decided only on his
  word, quoted with its time. A row marked Proposed is not decided. A choice Claude makes when told to go ahead
  without asking is written as Claude's call with its date, and stays his to overrule.
- **Claude leads** (Angel, Dec 21, 16:35: "if you think you could make it better by changing a rule, removing a rule
  go ahead your in charge now"). Any rule of the game may be changed or removed when that makes it better, and new
  areas of work may be added. It is told to him in the chat in a line, written down as Claude's call with its date,
  and stays his to overrule. What he decided himself is changed with a reason, never by the way.
- **When his word names a move or a part**, say back which part is meant, with one picture, before building.
- **Proof before "done"** (the `verify-before-done` skill): tested, booted, installed and seen in his game are four
  different claims.
- **Log every session** in `docs/build-log.md` and rewrite `docs/status.md` (the `log-session` skill). Nothing new
  is added to this file unless every session needs it: a procedure goes into its skill, a fact into the tech notes,
  what happened into the log.
- **The other repositories.** `FragmentHytaleModding` (the lane engine and the forge) and `fragment-fishing` hold
  the code this plugin starts from (the reuse map in `docs/design/main.md`). Copy classes from them. Never edit
  them from here.
- **Pace the swarm.** Nineteen agents at once spent a five-hour allowance in 40 minutes (Dec 21). Two at most at
  a time since Dec 28, each with one thing to finish, merged before the next begins; their prompts ask for short tool output.
- **Agents.** A subagent's prompt carries what it needs and says to fetch an address it composed from the shell,
  since its web fetch can wait on Angel's approval. Its report is read as a claim: the diff and the tests are the
  proof.

## Working with Angel
- He reads on a phone: lead with the answer, short sections, tables, plain words. A board for him is a tall
  picture in the chat. Since Dec 21 he asks not to be asked ("do what you think would be best/fun no need to ask
  me"): make the call, write it down as Claude's call with its date, and stop only for what cannot be undone.
- Quote his words with their time when they decide something, and say how they were read. His clock is Eastern;
  the build log's headings are Central (his time less one hour).
- His bar: innovative and high quality; Hytale itself made into an RPG; interfaces praised for clarity and style;
  the Hytale look, which is blocks in the world and paintings at the game's own densities on the screen.
- His standing calls most often needed: a party of four seats, players and allies; no creature collection; no
  real-time parry; enemy intent shown a turn ahead; fewer full-screen menus; mana as the skill resource; progress
  that lasts; the two ranks as columns; a numbered move can also be clicked; an honest d20, where a miss is read
  against the target's Armour or Ward and no stat of the attacker moves it.

## The working split
Angel hands the building to an Opus model (Dec 21) and wants swarms used ("dont worry"). Agents are for wide work
a machine can check (the simulator, research, references, batches of drawings, reading code), never for steps that
wait on his game. What a swarm costs is still said: seven research agents used about 1.6 million tokens on Dec 16,
six agents 1.48 million on Dec 21. Design calls are written into the design doc before they are built
(`docs/prompts.md` has the prompts).
