# FragmentRPG: notes for Claude

A turn-based dungeon RPG played inside Hytale with Hytale's own creatures: a server plugin (Java 25, Maven) that will
carry its own asset pack. The owner is Angel ("Aos" in game). No code exists yet. The design is far enough to start,
and the first code step is the rules port (`docs/prompts.md`, P1).

- Design doc (three tabs): https://claude.ai/artifact/HT4z6yHfVeFph3org1xaAr
- Mockups canvas: https://claude.ai/artifact/LTePTHeQssoDujg7nDznRP

## Start of every session
1. Read `docs/build-log.md` (newest entry at the bottom) to see where things stand.
2. Then read the doc for the task:

| Task | Doc |
|---|---|
| The game: pillars, Angel's decisions, a run, combat, units, progression, camp, reuse map, engine limits, build order | `docs/design/main.md` |
| The turn rules, their numbers, what the simulator found | `docs/design/rules-v0.md`, then `rules/rules_v0.py` |
| How a turn looks and moves: the bar for a skill, timings, camera, clips, effects, interface, the eight in-game checks | `docs/design/motion-vfx-gui.md` |
| The next code steps | `docs/prompts.md` |
| Engine facts read from the game's files or the server jar | `docs/tech-notes.md` |

`docs/design/*.md` are copies of the claude.ai doc, taken on the date the build log gives. The doc is the original:
when it changes, copy it again (`docs/tools/xml2md.py` turns a saved read of a tab into Markdown).

## Rules
- The rules live in plain classes with no Hytale in them: nothing under `dev.fragment.rpg.rules` imports `com.hypixel`.
  World classes only play out what the rules decided, so a new skill cannot break the camera.
- `rules/rules_v0.py` is the reference model. If a port and the model disagree, the model is right until the design
  doc says otherwise. A mock or a doc that names a number takes it from the model, never from memory.
- Never guess a Hytale API name. Check it with `javap` on the server jar and note it in `docs/tech-notes.md` with the
  version it was read from.
- Never commit Hytale's own files (anything out of Assets.zip, the server jar), downloaded reference pictures, jars or
  generated output. Clip and file names read from the game are facts and may be written down.
- Drawings and mocks use original stand-in creatures, never Hytale's own art.
- A skill counts as built only when it meets the bar in the Motion tab (wind-up, hit, something left behind, length,
  nothing covering it, a calm version). Content does not run ahead of its look.
- Ask Angel before installing a build into his game unless he said to go ahead. Every staged build gets a new file name.
- Log every session in `docs/build-log.md`: what changed, the numbers, what is open.
- Angel's calls are the "Decisions so far" table in `docs/design/main.md`. A row marked Proposed is not decided.

## Angel's PC, when it is linked
- Hytale is at `C:\Users\angel\AppData\Roaming\Hytale`, which `device_bash` sees as `~/mnt/Hytale`.
  The game's files: `install/release/package/game/latest/` (`Assets.zip`, `Server`, `Client`). Mods, saves and logs:
  `UserData`.
- Read vanilla assets in place with Python's `zipfile`. Never copy them into this repository.

## The other repositories
`FragmentHytaleModding` (the lane engine and the forge) and `fragment-fishing` hold the code this plugin starts from
(the reuse map in `docs/design/main.md`). Copy classes from them. Never edit them from here.

## The mockup tools
The scripts under `design/` use absolute paths. Link them into place before running one:
`ln -sfn "$PWD/design/render" /home/claude/render && ln -sfn "$PWD/design/mockups" /home/claude/rpg-mockups`.
`design/render/motion.py all` renders the battle stage in layers, `design/mockups/build_board.py` builds the motion
board from its template, and `design/mockups/preview/` plays a board outside the canvas with a local Chrome.

## The working split so far
As on the fishing project: Fable designs and polishes, Opus implements. Prompts for Opus are in `docs/prompts.md`.
