# Tools and research

2026-12-15 · @Fragment

The largest gain for FragmentRPG is in its own setup, not in any outside tool: the project's instruction file is more than four times the length Anthropic's docs ask for, and the repository has no skills. Of everything looked at, 15 picks are worth the time: eight to adopt, five to try once, two to read and never install.

Two finds matter beyond tools. Hypixel now publishes its server's source code and an official reference, which replaces much of our trial in the game. And the next game update runs on Java 27, which the boot tests are not ready for.

Angel asked for this on Dec 15: 15 skills or repositories that would help, with research material and pictures downloaded and inspected. Seven research agents gathered it, and each pick was then checked at its source. Nothing has been installed or changed; every step waits on his word.

## The 15 picks

Eight are worth adopting now, five are worth one small trial each, and two are to be read and never installed. Each was cloned or fetched and read on Dec 16; licences and dates come from the files themselves. Nothing has been installed anywhere.

| # | Pick | What it is | What it does for FragmentRPG | Licence, last change | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | [Hytale's server sources and docs](https://docs.hytale.com) | Hypixel's own: a sources jar beside the server jar since Update 8, a Javadoc of the server API, a reference of every asset type | An API name or an asset field is read with Hypixel's comments, not guessed and tried in the game. The sources jar exists for 0.8.1 and 0.8.2 (checked). Read only, never committed. | Hypixel's; current is 0.8.2 | Adopt |
| 2 | [HytaleModding/site](https://github.com/HytaleModding/site) | The community docs' repository. It carries Hypixel's own Custom UI reference, about 46 element pages with their properties and events | A table of what each `.ui` element accepts, for `UiMarkupTest` to hold our markup to before the client sees it. New candidates for check 11: `Sprite` (a flipbook the client plays), `ProgressBar`, `CircularProgressBar` | MIT, Dec 14 | Adopt |
| 3 | [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) | Anthropic's skill for writing skills, with a test of whether a description triggers. Already enabled on the account | Writes the ten project skills listed below and tests their first lines against real requests from the build log | Anthropic's, Dec 4 | Adopt |
| 4 | [obra/superpowers](https://github.com/obra/superpowers) | A library of 15 process skills, in the app's plugin directory as "Superpowers" | Two of its skills, rewritten with our own checks: proof before "done", and the cause before a fix. Both name faults the build log records. The plugin as a whole is not taken (see the next section) | MIT, v7.1.0, Dec 11 | Adopt two ideas |
| 5 | [ArchUnit](https://github.com/TNG/ArchUnit) | Architecture rules written as JUnit tests | Holds "rules and stage import nothing of the game or of world". Today's test scans the rules folder only; the stage package is clean (checked) and unguarded | Apache-2.0, 1.5.1 | Adopt |
| 6 | [icepool](https://github.com/HighDiceRoller/icepool) | Exact dice odds in Python | The d20 tab's odds become assertions in `check_d20.py`, worked out exactly instead of sampled | MIT, 2.2.2; needs Python 3.12 | Adopt |
| 7 | [GitHub Actions](https://github.com/actions/setup-java) | Checks that run on GitHub at every push | `mvn -q test` and `check_d20.py` run by themselves, the 14-minute tables nightly. A failed run can reach the phone through GitHub's app. The free plan's allowance buys about 2,000 Linux minutes a month | setup-java: MIT, Dec 10 | Adopt |
| 8 | [game-icons](https://github.com/game-icons/icons) | 4,239 one-colour icon silhouettes | Cut shapes for `brush3.py` where we have none: campfire, door, food, ward, wind, earth. Each author is credited in a notice file | CC BY 3.0, some CC0 | Adopt |
| 9 | [spritefx](https://github.com/HoangLong256/spritefx) | A pixel-effect generator with 22 measures of craft | Its measures go into `fx_rpg.py ink`: how much of a shape jumps between drawings, flicker, specks, when the peak comes, how long a flash holds. Its drawings are flat bands and are not taken. It is packaged as a Claude skill and is not installed as one | MIT, Nov 3 | Try |
| 10 | [PIT](https://github.com/hcoles/pitest) with JaCoCo | Mutation testing and coverage | Once, on the rules package: which branch of a rule no test reaches. Not yet seen running on our Java 25 classes | Apache-2.0, 1.31.0 | Try |
| 11 | [Hypothesis](https://github.com/HypothesisWorks/hypothesis) | Generated test cases that shrink to the smallest failure | Random parties, seeds and keys played by the model and by the Java rules, then compared | MPL-2.0, 6.176.1 | Try |
| 12 | [claude-md-management](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management) | Anthropic's skill that audits a CLAUDE.md and proposes cuts | One pass while the file is slimmed. Its other command saves a session's lessons into CLAUDE.md, which is how a file grows to 106 KB | Apache-2.0, Dec 15 | Try once |
| 13 | [OBS Studio](https://obsproject.com/download) | A recorder with a hotkey and a built-in remote control | Recording without the Game Bar overlay that takes the game's focus. Needs installing on the PC | GPL-2.0, 33.0.3 | Try, at Angel's word |
| 14 | [hytale-blockbench-plugin](https://github.com/JannisX11/hytale-blockbench-plugin) | The official Blockbench plugin for Hytale's model and clip formats | Its source is the written rule for both formats (255 nodes, texture size to UV size). Once, on the PC: three of our generated models opened and saved again, to see that they come back unchanged | GPL-3.0, v0.12.0, Dec 4 | Read only |
| 15 | [HyUI](https://github.com/Elliesaur/HyUI) | A UI library for mods, built for game 0.5 | Read for which `.ui` properties and events shipped mods use, and for one technique: sending a new picture to one player while the game runs. If that works on 0.8, a texture could be seen without a rebuild | LGPL-3.0, v0.9.8, Jul 3 | Read only |

Picks 1 and 2 change the most for the code, because they replace trial in the game with reading. Picks 3 and 4 are the way to the project skills in the section on our own setup.

## Our own setup against the official docs

The largest gain is in our own files, not in anyone's repository. The project's instruction file is more than four times the length the docs ask for, and the repository has none of the folders Claude reads skills, rules or agents from. Every line below was read in Anthropic's documentation on Dec 16 and measured in the repository the same day.

| What the docs say | Where FragmentRPG is | What to do |
| --- | --- | --- |
| Keep each CLAUDE.md under 200 lines. Longer files use more context and are followed less well. A warning starts at 40,000 characters. ([memory](https://code.claude.com/docs/en/memory)) | 903 lines and about 106,000 characters: about 27,000 tokens at the start of every session. 61% of it is the dated story of the project, which the build log already holds. | Cut it to about 200 lines: what the game is, where decisions live, how to build and test, the hard rules, a list of the skills. |
| Splitting a long file into imports does not make it cheaper: imported files load with it. (same page) | Not tried. | Imports are no fix. Skills and path rules are. |
| A skill costs its name and description until it is used. Its body loads on demand and should stay under 500 lines. ([skills](https://code.claude.com/docs/en/skills)) | No `.claude/` folder. Every procedure sits in CLAUDE.md and loads whether or not the session needs it. | Move each recurring procedure into a project skill (next table). |
| A repository's `.claude/skills`, `agents`, `commands` and `rules` load in cloud sessions. ([cloud environments](https://code.claude.com/docs/en/cloud-environments)) | None exist. | Commit them. They work in the sessions started from the app. |
| A repository's hooks run only in a cloud session with one repository, and never in a Project's threads. (same page; [projects](https://code.claude.com/docs/en/claude-projects)) | The session of Dec 15 had two repositories attached, the RPG and the fishing game. | Do not build on hooks. Start RPG sessions with the RPG repository alone unless fishing code is being copied: the fishing file costs about 39,000 more characters, about 10,000 tokens. |
| The cloud image ships OpenJDK 21. Other toolchains go into the environment's setup script, whose result is cached. ([cloud environments](https://code.claude.com/docs/en/cloud-environments)) | JDK 25 is unpacked by hand whenever it is gone. | One setup script that installs JDK 25 and Maven, pasted once into the environment's settings. |
| Subagents load the same CLAUDE.md files as the main conversation, except the built-in Explore and Plan agents. ([subagents](https://code.claude.com/docs/en/sub-agents)) | By that rule, every agent that is started carries the 27,000 tokens before it does anything. | The slim file fixes this too. |

### The project skills to write

Ten procedures recur in the build log and would each become a skill in `.claude/skills/`. A skill's first line says when it applies, and that line is all a session carries until it is needed.

| Skill | Loads when | What it holds |
| --- | --- | --- |
| `ship-build` | a build is ready for the PC | the version in three files, tests, package, the two boots, staging under a new name, the hash check, the install with worlds closed |
| `change-rule` | a rule or a number of the d20 rules changes | the order: doc, model, checks, tables, export, Java, fixtures; how much noise a row of runs carries |
| `tune-balance` | win rates are measured or tuned | the commands and how long each takes, how to wait on a background job, when a number may be said |
| `drive-fight` | the game is played or filmed by computer use | grants, keys, the Game Bar, the Claude window over the game, the server log before any blame |
| `new-hit-effect` | a hit effect is drawn, tried or put into a fight | the trial, checks 16 to 18, Angel's eyes, the rename, the tests, the rules for a drawing that is one motion |
| `hytale-facts` | a Hytale name, a `.ui` property or an asset key is about to be written | javap on the server jar, Assets.zip, the seven proven properties, check 11 for anything untried |
| `sync-design-doc` | the design doc changes | the doc first, then its copy; Proposed against Decided; Angel's words with their time |
| `log-session` | a session ends | the build-log entry and a short status file: what is installed, what waits on Angel |
| `verify-before-done` | work is about to be called done | what proves each claim: the tests, the model's checks, the boots, the hash, seen in his game |
| `debug-root-cause` | something fails or looks wrong | the cause before any fix: the log, the cue list, then the code |

The saving is an estimate: about 27,000 tokens down to about 3,000 at every session start, less roughly 1,000 for the list of skills. Nothing of this is built; it waits on Angel's word.

## Looked at and left out

Most of what AI videos push speeds up work a machine can check. FragmentRPG's slow step is the game client and Angel's eyes, and no number of agents shortens a look in the game. The lever there is batching: several changes for each trip through the game.

| Left out | What it is | Why not here |
| --- | --- | --- |
| Superpowers as a whole plugin | 15 skills and a hook that runs at every session start | The hook adds a rule to use a skill at "even a 1% chance", and the process is built for branches, plans and reviews in a team. Two of its ideas are taken (pick 4). |
| claude-flow (now ruflo), claude-mem, task-master, beads | Orchestration, memory and task add-ons | Each installs hooks, background workers or a database. claude-mem has usage analytics on by default, and its README has a paragraph addressed to AI agents that tells them to run its installer on the user's computer; it was not followed. task-master needs API keys of its own for an AI provider and its last commit is from April 23. beads installs by piping a download into a shell. |
| spec-kit, OpenSpec, BMAD | Spec-driven processes: templates and agent roles that write spec, plan and task files | The design doc with its Proposed and Decided rows already is that process. These add turns to every feature. |
| Agent teams, `ultracode`, ralph-loop | Many agents at once, or one agent in a loop | They spend usage fast and need a machine-checkable "done". Most work here ends at Angel's eyes. |
| Context7 | Library docs through a connector | A research agent found community Hytale docs listed there. Pick 2 reads the same docs directly, and both of my own checks of its search were refused for rate limits. |
| Serena, jdtls-lsp | Java code navigation through a language server | Only for Claude Code run on the PC itself. About a hundred Java files do not need it. |
| Blockbench MCP, Aseprite MCP servers | Remote control of desktop art programs | They need the program open on the PC. Blockbench's headless server reads only its own `.bbmodel` files and wants a graphics card. Our models are written by Python. |
| Windows-MCP, OBS MCP | Desktop automation | The first has telemetry on by default; the second's last commit is from August 2025. Computer use already covers both. |
| z3nlotus/hytale-agent-skills, JBurlison/Hytale-Mod-Agent, mnkyarts/hytale-skills | Hytale skills written for AI agents | The first says the interface is XAML, which is false for the `.ui` markup we run. The second has no licence. The third dates from February, before game 0.8. |
| The "awesome" lists of skills | Lists of links | Nothing in them for Hytale, Java game mods or pixel effects held up when opened. |
| Java Backend Skills, Minecraft Modding, SpriteCook | Community plugins in the app's directory | Spring and Minecraft are not ours. SpriteCook generates sprites with AI and was not looked into: whether generated art belongs in the mod is Angel's call. |
| jqwik, ApprovalTests, Optuna, mypyc, Cython | Test and speed tools | Covered by what we have or by picks 10 and 11. Tuning has two numbers that can be solved one after the other, so it needs no optimiser. |
| Free effect packs (OpenGameArt's painted sets, PVFX Foundry) | CC0 sprite sheets | Soft painted art that blurs at our size, or flat pixels a few dots across. Good for structure and timing, not as finished art. |

If Claude Code also ran on the PC, the repository, the game and its files would sit on one machine and local tools such as Blockbench could be reached. It would stop whenever the PC sleeps. That is worth it only for the loop through the game, and it is Angel's choice.

## Research: subclasses and upgrades in other games

The nearest match to the subclass proposal is Darkest Dungeon II: paths that trade one thing for another, bought once and kept, with skill upgrades bought during a run. A research agent read the sources linked here on Dec 16. Fan wikis are marked, and their numbers can lag a patch.

### Subclasses with a price

| Game | How it works | What to take |
| --- | --- | --- |
| Darkest Dungeon II, paths | Most heroes have four paths: a default and three that improve some stats and skills at the cost of others. A path edits single skills and leaves many alone. The default path pays extra meta currency at the second inn. ([fan wiki](https://darkestdungeon.wiki.gg/wiki/Paths)) | A price that changes how the class plays, and a small reward for staying plain. |
| Darkest Dungeon II, the 2022 rework | The first unlock system was a bar that filled by itself. The makers replaced it because it gave no real choice. The new currency is earned on lost runs too. ([Epic Games news](https://store.epicgames.com/news/darkest-dungeon-2s-metagame-reboot-was-expected-and-necessary)) | Count a deed in a lost run. |
| Monster Train | Each champion has three paths of three tiers. Its makers say the paths that keep growing all run win least: they are weak early, and most runs end early. ([PC Gamer](https://www.pcgamer.com/games/monster-train-2-lost-arsenal-update/)) | A subclass that is weak early and strong late looks fine to a simulated player who usually reaches act 3. Check act 1 by itself. |
| Across the Obelisk | Heroes are unlocked by quest chains inside a run, across two acts. ([guide](https://www.touchtapplay.com/how-to-unlock-all-characters-in-across-the-obelisk/), a weak source) | A deed can be a small visible mission, not a hidden counter. |
| Forward: Escape the Fold | Its developer tried achievements, saw players unlock them by accident, and moved to one visible mission a character. ([devlog](https://twotinydice.itch.io/forward/devlog/312836/thoughts-on-a-game-design-decision)) | A deed that happens by itself is no choice. |
| Gloomhaven | Finishing a personal quest retires the character and usually unlocks a class. Each later character of that player gets one more perk. ([rules](https://lehi-innovation.github.io/boardgame-rules/rules/gloomhaven/)) | A small permanent perk is a cheaper reward than a whole subclass. |

### Upgrades offered during a run

| Game | How it works | What to take |
| --- | --- | --- |
| Hades | Three choices an offer. The strongest boons need two named boons first and cannot be levelled. ([fan wiki](https://hades.wiki.gg/wiki/Hades:Boons)) | Rare upgrades with two prerequisites and no ranks. |
| Slay the Spire | The chance of a rare card starts 5 points low, rises 1 point for each common offered and resets when a rare appears. A rest site gives a heal or an upgrade, never both. ([fan wiki](https://slaythespire.wiki.gg/wiki/Cards)) | A pity timer for the rare tier. Rest or upgrade as a real choice at a camp. |
| Vampire Survivors | Three or four options a level. Items already held are checked first, and maxed items leave the pool. ([fan wiki](https://vampire.survivors.wiki/w/Level_up)) | One of the three slots leans toward what the hero holds. No dead offers. |
| Brotato | A reroll costs more each time; locking an offer is free. ([fan wiki](https://brotato.wiki.spellsandguns.com/Shop)) | Steering at a rising price. |
| Wildfrost | A charm cannot be attached where it would do nothing. ([fan wiki](https://wildfrostwiki.com/Charms)) | Filter out offers that cannot be used. |
| Darkest Dungeon II, mastery | Each skill can be upgraded once a run, at inns. ([PC Gamer](https://pcgamer.com/darkest-dungeon-2-tips)) | About one upgrade a skill a run is a tested count. |

### What it says about the three questions open with Angel

1. **The prices.** The evidence favours prices that change how a class plays, and a small reward for the plain class. The 78.9% of a party of four subclasses should be measured pair by pair: the party's clear rate less the sum of each member's own lift. If the excess sits in one or two pairs, change those pairs. If it is spread evenly, add an enemy step for each subclass in the party.
2. **The deeds.** A deed that happens by itself is no choice, and one that forces an odd run becomes a chore. The middle has the best evidence: a visible mission for each subclass that a player chooses to chase, counted even in a lost run. A first target of ours, not a sourced number: done in 30 to 60% of runs when tried, under 15% when not.
3. **The upgrades.** Six a class with ranks will run short: by the fifth pick most offers are rank-ups of what is held. Keep about seven picks a hero. Grow the pool to nine or ten a class, with one or two rare upgrades that need two held ones and have no ranks. Lower the size of a rank before the number of picks.

### What 67% means beside other games

Slay the Spire's makers report an average win rate of 9% at base difficulty, and 16% for its sequel ([MegaCrit, May 2026](https://megacrit.com/news/2026-5-22-neowsletter-issue-22/)). Our 67% is generous on purpose: a lost two-hour co-op run costs more than a lost 45-minute solo run. A 2024 study found that scripted players rank difficulty well and miss the absolute rate ([paper](https://www.arxiv.org/pdf/2410.02829)). A few of Angel's own runs would show how near 67% a person lands.

### Tests for the simulator

- The plain class's pick share when a simulated player may choose the best of plain and two subclasses. Under a quarter means the prices are too low.
- The stage at which each deed first fires, as a spread and not a mean, and the share that fire in lost runs.
- The pair-by-pair excess described under the prices.
- For each upgrade: how often it is picked when offered, and the win rate when picked. Above 60% picked means the pool is too small or the upgrade too strong.
- Restricted players: one who never flips, one who picks upgrades at random. If 67% rests on one tool, these rows show it.

One caution on the nemesis proposal: the Nemesis System of the Middle-earth games is patented in the US (10,926,179, granted in 2021), and an enemy that returns remembering a lost run comes close to its first claim as [one article](https://www.patentarcade.com/2021/02/warner-brothers-granted-patent-for-nemesis-system-from-middle-earth-video-games.html) reads it. That needs a proper look before it is built as written. This is not legal advice.

## Research: showing a d20 and its odds

Our die is honest, and the sources say an honest die needs help on the screen: players expect more than the odds give. The odds below are exact arithmetic, checked by hand, not samples.

### The exact odds of each way to roll

The chance, in percent, to reach the face a roll needs after its bonus. With +5 against Armour 14 the face needed is 9.

| Face needed | One d20 | Higher of two | Lower of two | With a d4 added | With a d4 taken off | Staggered (lower of two, 5 off) |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 80 | 96 | 64 | 92.5 | 67.5 | 30.25 |
| 9 | 60 | 84 | 36 | 72.5 | 47.5 | 12.25 |
| 11 | 50 | 75 | 25 | 62.5 | 37.5 | 6.25 |
| 13 | 40 | 64 | 16 | 52.5 | 27.5 | 2.25 |
| 15 | 30 | 51 | 9 | 42.5 | 17.5 | 0.25 |
| 17 | 20 | 36 | 4 | 32.5 | 7.5 | 0 |

- Two dice help most in the middle: 25 points at face 11, under 5 at faces 2 and 20.
- A d4 is worth 12.5 points at every face in this range, and it can reach a total above 20.
- A crit from 17 on the higher of two dice comes 36% of the time.
- The Stagger is harsh: a unit that needs an 11 lands it one time in sixteen.
- The average of the kept die is 13.825 for the higher of two and 7.175 for the lower.

Pick 6 (icepool) would put these into `check_d20.py` as assertions, so the model's sampled tables are held to exact values.

### What is known about players and odds

| Finding | Source |
| --- | --- |
| Testers given 3-to-1 odds expected to win every time. They accepted a loss at 2-to-1. | Sid Meier at GDC 2010, as reported by [Shacknews](https://shacknews.com/article/62807/sid-meier-and-rob-pardo) |
| Players come to feel the computer rolls against them. | [Game Developer](https://www.gamedeveloper.com/game-platforms/gdc-sid-meier-s-lessons-on-gamer-psychology), on the same talk |
| Many games bend the odds toward the player. In several Fire Emblem games a shown 90 lands 98% of the time. | [Fire Emblem Wiki](https://fireemblemwiki.org/wiki/True_hit), a fan wiki |
| Baldur's Gate 3 weights its dice against streaks by default and lets the player switch that off. How it works is not published. | [The Escapist](https://www.escapistmagazine.com/how-do-karmic-rolls-work-in-baldurs-gate-3/) |
| Disco Elysium and Baldur's Gate 3 show the dice themselves. In Slice & Dice the dice are the interface. | Pictures looked at (see the section on downloads) |

No study was found that compares showing the number needed with showing a percentage.

### What it means for our card and ribbon

1. Keep the die honest and say so. A streak should be seen, never hidden.
2. Show the percentage large and "needs 12" beside it. XCOM 2 sets one big hit number with its parts small; Baldur's Gate 3 puts the percentage at the target.
3. The flip is our tool against streaks, and it is one the player sees and chooses. Its count belongs next to the odds.
4. A graze softens a near miss. On the screen it must look clearly unlike a miss.
5. If bent odds are ever wanted, the open way is a named setting the player can switch, as Baldur's Gate 3 does.

## Research: turn-based interfaces and hit feel

Our hit ladder holds up against the sources; the two things they would change are the length of the white flash and the shape of the shake. One limit: no source gives hit-stop or shake numbers for a turn-based game, so the numbers come from action and fighting games. Several talks are videos and were read through written summaries.

### Our hit numbers against the sources

| Ours | What the sources say | Keep or change |
| --- | --- | --- |
| Hit stop: none on a light hit, 66 ms heavy, 100 ms critical, 133 ms kill | It should grow with the damage and have a cap. Smash Ultimate's smallest is about 100 ms and its cap 500 ms. ([Sakurai, translated](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/); [SmashWiki](https://www.ssbwiki.com/Hitlag), a fan wiki) | Keep the ladder. To try in check 18: 33 ms on a light hit, and a kill nearer 150 to 200 ms. |
| The target during the stop | Shake the one who is hit more than the attacker, and let the attacker keep moving a little. ([Nintendo Wire on Sakurai](https://nintendowire.com/news/2022/12/12/this-week-in-sakurai-12-5-12-11-fine-tuning-hit-stop-and-cheating-the-system/)) | Add if cheap: a small sideways jitter of the target while time is stopped. |
| Screen shake of 10, 20, 30 and 42 px on a 1440 px picture | Square the hit so that small hits stay small, use smooth noise, fade evenly. Shake along the blow. ([Bevy's example after Eiserloh's talk](https://bevy.org/examples/camera/2d-screen-shake/)) | Keep the sizes. Change the shape: first along the line from attacker to target, then a smooth fade. |
| White flash of 0.1 s, then the element's colour | "A frame or two" of white. ([Designing Game Feel, a survey](https://arxiv.org/pdf/2011.09201)) Flashing faster than about 3 a second over about a fifth of the screen fails Xbox's guideline. ([guideline 118](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118)) | Shorten the full white to 2 or 3 frames, about 33 to 50 ms. Check moves that hit four times on a large creature. |
| The shove of the target | Do not move what is hit while time is stopped. (the same summary of Sakurai) | Keep. Start the shove after the stop ends. |
| Four weights | Size follows importance, and medium beats extreme. (the survey; [Riot's style guide, summarised](https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips)) | Keep. A light hit stays plain. |

No source with numbers was found for sound layers or for the flight of a bolt.

### Interface patterns, and who uses them

| Pattern | Seen in | What we could take | Cost |
| --- | --- | --- | --- |
| A turn order that marks "acts now" and "next" | Chained Echoes (the words Act and Next), Octopath Traveler (a row for this round and one for the next) | Labels on our turn rail, and the next three or four heads made to stand out | Low |
| Enemy intent on the enemy itself | Into the Breach (numbers on the board in the order enemies act), Slice & Dice (the die face on each enemy's plate) | An intent chip on each enemy plate. Already planned a turn ahead | Medium: the rules must choose a move early |
| The odds at the target, one number large | XCOM 2 (hit and crit large, the parts small), Baldur's Gate 3 (a percentage at the cursor) | The card's layout: the percentage large, the parts small | Low |
| Who can use a move, and whom it reaches, as pips | Darkest Dungeon II | Four pips on a skill cell for our two ranks: usable from front or back, reaches front or back | Low |
| A word stamped on the target | Persona 5 (WEAK), Octopath Traveler (BREAK), Disco Elysium (CHECK SUCCESS) | Our readings already do this. Make crit and kill larger and slanted, graze and miss small | Low |
| Commands beside the one who acts | Expedition 33, Sea of Stars, Metaphor | Angel likes this. Our camera stands still while a move is picked, so the bar could sit near the acting hero's seat | Medium to high |
| Counts of rerolls and undos, large | Slice & Dice ("Reroll 2/2") | Flips and sidesteps as chips with large digits | Low |
| A close-up for the biggest moments only | Darkest Dungeon I and II | A close shot for a kill on a boss, nothing more | Medium |

### Readability

- Text: at least 18 px at 1080p on a PC, which is 24 px on our 1440 px picture, and able to scale to 200%. ([Xbox guideline 101](https://learn.microsoft.com/da-dk/gaming/accessibility/xbox-accessibility-guidelines/101))
- Contrast: 4.5 to 1 for text, measured against the busiest ground. Nothing carried by colour alone; red health on a green lawn is the risky pair. ([Xbox guideline 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102))
- A person holds about three to five things in mind at once. ([Cowan, 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2864034)) A rail of eight heads is a list to scan; the next few must stand out.
- A setting that turns the shake off is our own suggestion. No guideline with numbers for shake was found.

## Research: Hytale's docs, the updates and the art style

Hypixel now documents most of what we learned by trial: an official docs site, its own source code beside the server jar, and a reference of its interface markup. The next update also changes what our boot tests need.

### Facts that change our own notes

| Fact | Where it is from | What it means for us |
| --- | --- | --- |
| A sources jar is published beside the server jar from Update 8 on. | [Update 8 notes](https://hytale.com/news/2026/12/update-8-patch-notes), Dec 10 | Checked: it exists for 0.8.1 and 0.8.2, 11.6 MB each. Hytale's names can be read with their comments. `javap` stays the proof of what is in the jar we run. Never committed. |
| An official docs site carries a Javadoc of the server API, marked 0.8.2, and a reference of each asset type's fields: input actions, models, particle spawners and systems, camera effects. | [docs.hytale.com](https://docs.hytale.com) | To be read before a ModelVFX, an entity effect or a particle system is written. |
| The server repository lists five versions: 0.5.10, 0.6.9, 0.7.7, 0.8.1 and 0.8.2. | maven.hytale.com, checked Dec 16 | The RPG builds against 0.8.1 and the fishing plugin against 0.7.7. A research agent read in Hytale's server manual that only the last five releases are kept; that page could not be opened to confirm. If so, 0.7.7 leaves three releases from now. |
| Hypixel's interface reference lists about 46 elements with their properties and events. It calls a HUD "display-only"; a page takes input and sends events back. | [HytaleModding/site](https://github.com/HytaleModding/site), checked in a clone | Our clicks read by screen point fit this. Candidates for check 11, one at a time: `Sprite`, `ProgressBar`, `CircularProgressBar`. The reference does not say which properties a HUD accepts as against a page. |
| Update 8 replaced the scheduler and moved NPC data to a component. | Update 8 notes | Checked: both plugins already reach the scheduler through their `Compat` class, and the RPG runs on 0.8.1. |
| Update 8 added models attached to a bone for the length of an entity effect, a boss bar with a progress value, coloured nameplates, and `Hurt_Heavy` clips for the Goblin and the Skeleton. | Update 8 notes | For later steps: a weapon in a class's hand with no model swap, a boss bar we drive, heavier hurt clips for the hit weights. |
| The `.ui` system will be replaced by one built on Noesis. Hypixel says not in the near future, and that the old one gets no more documentation. | Hypixel's Q&A of May 26, as kept on hytalemodding.dev; Update 8 notes | Our HUD stays on `.ui`. Nothing new should lean on its undocumented corners. |

### What the next update brings

From the [pre-release notes of Update 9](https://hytale.com/news/2026/12/pre-release-patch-notes-update-9), posted Dec 10:

- The server runs on Java 27. Our boot tests in the VM use Java 25, so the VM needs a Java 27 before that update, and the cloud build may too. Fetching it into the VM needs Angel's word.
- A manifest without a `Group` field is skipped. Checked: both plugins' manifests have `Group`.
- A server cannot read a player's key bindings. A hint such as "press 3" has to show the default key or use the client's own key label.
- The client skips one-shot particle effects from the server when its particle limit is full. Hits drawn as props are not particles and are unaffected.

### Hypixel's own art rules

From Hytale's art director, Thomas Frick: [An Introduction to Making Models for Hytale](https://hytale.com/news/2025/12/an-introduction-to-making-models-for-hytale), Dec 22, 2025. All 18 of its pictures were looked at.

- **Where the style sits.** Between pixel art and hand painting, about a third of the way from the pixel-art end.
- **Density.** 64 px a unit for characters and what they hold or wear, 32 px for blocks and props. Texture sides are multiples of 32.
- **Shapes.** Cubes and flat quads only. A part is stretched by no more than 0.7 to 1.3.
- **Paint.** Flat blocks with a pencil, then volume inside them with a soft brush, then a few hard highlights. The two named faults are "too flat" and "too blurry", the second being a large texture scaled down.
- **Colour.** No pure black or white. Shadows carry a hue, often purple. Light comes from above.
- **Shading.** Standard for solid things, Flat for creatures, Fullbright for what glows.

This gives two things to test against Angel's past notes. Flat-band effects sit at the pixel-art end of that scale, which may be his "8-16 bit". Our icons are painted at 512 px and reduced to 128, which is the "too blurry" fault unless a pencil pass follows at the final size.

### A checklist our drawing scripts could be held to

Each line is a number a script can test. H is Hypixel's post, S is the audit file of spritefx (pick 9), and the rest are our own measures.

| Rule | From |
| --- | --- |
| No pixel at pure black or pure white on a textured surface; a hit's flash is the exception | H |
| Shadow steps shift hue, by 10 degrees or more from the middle step to the darkest | H, ours |
| No flat fill larger than about 6 by 6 px at the final size | H, ours |
| Lone specks make up less than 10% of the inked area | S |
| After a reduction, a pencil pass at the final size | H, ours |
| Between two drawings of an effect, no more than a quarter of the shape jumps | S |
| At its peak, the largest connected shape holds 60% of the ink | S |
| The peak comes within the first 35% of the clip, and the fade lasts 1.5 times the rise | S |
| A flash holds for 33 to 100 ms | S |
| Lines in an effect are at least 2 px wide in a 64 px frame | ours |
| An effect reads on two of three grounds: night, lawn, pale stone | S |

## What was downloaded and looked at

Seven research agents and Claude cloned about 50 repositories, saved 437 pages of docs and patch notes, and downloaded 104 pictures and archives. Every picture was looked at, most as contact sheets. All of it sits in a scratch folder outside every repository. Nothing was run, installed or committed.

| What | How many | Whose | What it showed |
| --- | --- | --- | --- |
| Pictures from Hypixel's art post | 18 | Hypixel's; study only | The scale from pixel art to hand painting with Hytale marked on it, the allowed shapes, the two densities, one cake painted three ways (too flat, too blurry, right), the three shading modes |
| Steam store screenshots of 18 turn-based games | 36 | Each publisher's; study only | Where the turn order sits and how large, how odds, intent, ranks and commands are shown: the patterns table above |
| Icon silhouettes from game-icons | 12 of 4,239 | CC BY 3.0 | Bold one-colour shapes: a campfire, a wooden door, a roast chicken, a fire shield, a wind slash, cracked earth, a heart with a cross |
| The gallery of spritefx | 4 effects of 8 drawings | MIT | Clean crescents and bursts in three or four flat tones. Each is one motion. Flatter than Hytale's paint |
| Effect sets from OpenGameArt: earth impact, slash, arcane, a winged shield, heal, 2D spells | 5 archives, 2 sheets | CC0 | Soft painted art that turns muddy on a lawn at our size. The earth impact's order is worth keeping: flash, star, rune circle, spikes, shards, dust |
| Previews of PVFX Foundry | 5 | CC0 by its page | 453 small pixel effects, among them the ward, heal and buff families we lack. Many are a few pixels across. Its archive could not be downloaded, so its contents are unverified |

The copyrighted pictures were studied for layout and rules only. They are not in the repository and not on the canvas.

Two READMEs carried text addressed to AI agents: claude-mem's tells an agent to run its installer on the user's computer, and spritefx's gives the steps to install it as a Claude skill. Neither was followed.

## Next steps and open questions

Nothing here is started. The first three steps need no game and no PC.

| Step | What | Uses | Needs from Angel |
| --- | --- | --- | --- |
| 1 | Slim CLAUDE.md to about 200 lines and write the ten project skills, with a short status file for what is installed and what waits | Picks 3, 4, 12 | His word: it changes how every session starts |
| 2 | Read from Hytale's sources jar and docs as a rule; build the table of `.ui` elements and let `UiMarkupTest` hold our markup to it | Picks 1, 2 | Nothing |
| 3 | Three small additions to the code: the package rules, exact dice odds in the model's checks, checks on every push | Picks 5, 6, 7 | The GitHub app on his phone, if failed runs should reach him |
| 4 | A setup script for the cloud environment, so Java 25 and Maven are there at every start | The docs' advice | He pastes it once into the environment's settings |
| 5 | Before Update 9 lands: a Java 27 in the VM for the boot tests | Update 9's notes | His word for the download |
| 6 | The five simulator tests on subclasses and upgrades | The research above | His answers to the three questions in the d20 tab |
| 7 | With the game open: a 33 ms stop on a light hit, a shorter white flash and a shake along the blow in check 18; `Sprite` and `ProgressBar` in check 11; the picture sent to a running game | Picks 2, 15 | His word, and his eyes |
| 8 | At the art pass: silhouettes for the missing icons, the checklist in `fx_rpg.py ink`, a pencil pass at the final size | Picks 8, 9 | His eyes |

Open questions:

- Should step 1 go ahead as the next session's work?
- May a Java 27 be fetched into the VM when Update 9 is near?
- SpriteCook, an AI sprite generator in the app's plugin directory, was not looked into. Should it be, or is generated art out for this mod?

## Sources

Read or fetched on Dec 16, 2026. Sources for single facts are linked where the fact stands.

- Claude Code docs: [memory and CLAUDE.md](https://code.claude.com/docs/en/memory), [skills](https://code.claude.com/docs/en/skills), [cloud environments](https://code.claude.com/docs/en/cloud-environments), [projects](https://code.claude.com/docs/en/claude-projects), [subagents](https://code.claude.com/docs/en/sub-agents), [settings](https://code.claude.com/docs/en/settings), [best practices](https://code.claude.com/docs/en/best-practices)
- Hytale: [docs.hytale.com](https://docs.hytale.com), the [Update 8 notes](https://hytale.com/news/2026/12/update-8-patch-notes), the [Update 9 pre-release notes](https://hytale.com/news/2026/12/pre-release-patch-notes-update-9), the [art post](https://hytale.com/news/2025/12/an-introduction-to-making-models-for-hytale), and the [server repository's list of versions](https://maven.hytale.com/release/com/hypixel/hytale/Server/maven-metadata.xml)
- Versions and licences: each pick's own repository, Maven Central for ArchUnit, PIT and JaCoCo, PyPI for icepool and Hypothesis, the [OBS download page](https://obsproject.com/download)
- GitHub Actions' allowance: [GitHub's billing docs](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- The seven research reports, with about 180 further links, are kept with the downloads outside the repository. Any of them can be turned into a tab on request.

## Finding the way, and short texts (Dec 22)

What waits for a player must be said by several things at once, and a prompt on the screen is read up to about eight words. Both answer faults of the game as played on Dec 21: the night’s camp was walked past, and the descriptions said too little or too much.

| What was found | What it changes here |
| --- | --- |
| In a [tested forest level](https://press-start.gla.ac.uk/press-start/article/download/129/92/846) nobody reached the goal while each cue stood there once. With chimney smoke, lit windows, an open door and every other house dark, nine of ten did. | What comes next has at least four cues: something tall over the trees, a lit path, the band walking there, a sound that grows, and a line on the screen. |
| In the same test a fire meant to keep people away drew them in. | A warm, golden, tall light means “this is next” and stands nowhere else in a land. Danger is lit cold. |
| A tall [landmark](https://www.slideshare.net/slideshow/dshaverinvisibleintuitiondirectorscutpptx/258716962) seen from many places is a goal; the wrong way must look closed and say why. | A clearing that is not open yet is dark, with mist in its mouth. Past a waiting step the road is shut. |
| The maker of a loved strategy game puts [at most eight words](https://gamedeveloper.com/design/gdc-2012-10-tutorial-tips-from-i-plants-vs-zombies-i-creator-george-fan) on the screen at a time; the maker of two loved card games [repeats it](https://mobilegamer.biz/second-dinners-ben-brode-reveals-marvel-snaps-recipe-for-success-literally/), with averages of 9 and 11 words. | Prompts have eight words at most. A move’s first sentence says what it does with its number, in about twelve; the whole text stays under 28. |
| The same maker renamed a retreat from a loss to an escape. | A lost fight reads “Carried back to the fire”, not “Defeat”. |
