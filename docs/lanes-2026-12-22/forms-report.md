# The evolutions as they look in a fight: report of the lane `forms` (Dec 22)

Branch `lane/a6-forms`. The page's five points are done; what only a boot or the client can show is under **First boot**, each with the
switch that turns it off.

## What is made

1. **Nothing is silent and nothing breaks.** Every event and move of growth has its cues (`stage/Evolved.java`), 411 scenes and fights by lot.
2. **A row a form** in `rpg/forms.json`: all 92, and 11 cards with a look of their own. A row says what flies, lands, stands, is worn and is
   left, whose it is and for how long. `tools/forms_rpg.py` writes the file; nothing of a form is in Java.
3. **The missing parts.** What waits and comes later; the dice of a throw (over the heads, and as data for the ribbon); a body's own way
   (thrown, held before him, over their heads and behind them, into a pit, off the ground, away); how a body looks (five colours, a giant);
   who stands beside the band (a wolf of fire, a hawk, a firefly, a banner, a great die, a shield of light, a sun); lines between bodies; the sky.
   `stage/Extras`, `Going`, `Paths`, `Holds`, `Forms` are plain; `world/FormCue` and `MoveCue` play them.
   Art by our own script `design/render/worn4.py`: 21 looks a body wears, 6 guests, 5 things that fly whole, 4 lines, a shard, 5 colours.
4. **`/rpg check 26 <evolution | spell | class | all>`** shows them one after another, each in a short take on enemies that stand there for
   it: 509 seconds of takes for all 92 (Mage 21, Warrior 18, Tank 18, Healer 18, Ranger 17), two to three seconds between two. The chat names each and says what
   it should look like; the server log has a line for each (`[FragmentRPG check 26]`). `/rpg stop` ends it. The player's own character is the
   hero whose form it is. The takes are scenes of the rules' own checks, written down cue by cue (`rpg/takes.json`).
   `/rpg check forms` (lane b-java) stays the check with nobody looking; I wrote no second one.
5. **The sheets**: `out/final/<class>.png` in this folder (mage, warrior, tank, healer, ranger), a row a form: on its way, the hit, right after,
   what is left, later. Drawn from the cues through the fight's own camera, cropped to where something is (`design/render/forms_sheet.py`).
   Bodies are our stand-ins; the hawk, the wolf and the arrow are plain shapes in place of Hytale's models, and the game's own particles
   are not in them.

## How it was checked

- The whole suite at 851e785, `main` (3902810) merged in: **984 tests, 0 failures, 0 errors, 0 skipped** (surefire reports). The jar is built (0.7.1, 17 MB)
  and holds the new files.
- Every scene and every cast of a form is held to the bar of a hit (330 blows), and the calm version tells the same (`EvolvedTest`).
- Every scene is played on a board with no game (`world/Board`, `FormsPlayedTest`): nobody jumps more than 3.5 blocks in a tick or sinks, at most 51
  things are in the air at once, and when a fight is over every body is in its seat at its own size and nothing is left.
- Every take of check 26 is held to what its form shows now (`TakesTest`) and played on the bodies the battle makes for it.
- I looked at three rounds of sheets, form by form, and mended 34 rows for them.

Not checked: anything in a running server or a client. No boot was made in this lane.

## First boot

In this order; `/rpg check 26 <form>` shows each. The switches: `/rpg stage set forms.<name> 0`.

| What | Try | If it fails |
|---|---|---|
| The server loads 48 new model assets (a die has a clip set for each face, 22 in all) and 5 entity effects `FragmentRPG_Look_*` | any boot, then `/rpg check 26 all` | a look whose model or effect did not load is left out and noted in the log; the fight goes on |
| A display entity that carries a creature's model (`Emberwulf`, `Hawk`, a copy of an enemy's own) | `Lava Wolf`, `Fire Hawk`, `New Friend` | `forms.extras 0` |
| `Emberwulf_Default:Bite` on the Action slot of such an entity | `Lava Wolf`, the second turn | the wolf runs and does not bite: harmless |
| A body's own size (`EntityScaleComponent`) on the player, grown in 5 steps; the plugin sets it back at the next join if a server died meanwhile | `Giant` | `forms.grow 0` |
| A body coloured for as long as a state lasts, an effect put on again every 2 s, with a hit's flash over it | `Weightless`, `Ashfall`, `Not Yet` | `forms.extras 0` |
| Enemies in the air, held before him, thrown over their friends, in a pit | `Weightless`, `Body Shield`, `Battering Ram`, `Pitfall` | `forms.ways 0` |
| The player's own character on such a way: a teleport a tick | `Rodeo`, `Leap Behind`, `Whirlwind` | `forms.hero 0` |
| The sky dark for a moment, or night for a round, by the light packet every tick | `Trophy`, `Noon`, `Night Watch` | `forms.extras 0` |
| Many things at once: up to 51 display entities | `Red Harvest`, `Shared Burden` | `forms.extras 0`; tell me the number the client bears |
| A hole's sides shown in a dark block under the surface | `Sinkhole`, `Clash` | take `walls` out of `rpg/ground.json` |
| Two takes on one stage: the enemies go, new ones come, the camera stays out | `/rpg check 26 Mage` | `/rpg stop`; one form at a time still works |

## What the lead must do

- **The die's ribbon (lane hud).** The dice of a throw come as a cue `PANEL dice`: its word is `DiceShow.write()` (`stage/DiceShow` reads it
  back). Until the ribbon draws them the text above the head says them (`Cue.said()`).
- **The way a row is changed**, for the `mock-tools` or `new-hit-effect` skill: change it in `tools/forms_rpg.py` and run it; then
  `mvn -o test -Dtest=TakesTest -Dtakes.write=true` (check 26 plays what is written there; the test is red until it is written anew);
  then look at it: `mvn -o test -Dtest=FormSheetTest -Dsheet.out=/tmp/m.jsonl -Dsheet.of="Fire Hawk"` and
  `python3 design/render/forms_sheet.py /tmp/m.jsonl <folder>/`. New things to wear, stand or fly: `design/render/worn4.py`
  (`export` there or in `worn3.py` writes both files' looks).
- **`CLAUDE.md`'s list of generated files** gains `rpg/forms.json` and `rpg/takes.json`.
- `status.md`: check 26, the switches `forms.extras | ways | hero | grow`, the First boot table above.

## What is weak

- `Even Hands`: its threads are hardly seen between two heroes who stand side by side, which is all its scene has; the same threads between four are plain in `Shared Burden`.
- `Whirlwind` and `Rodeo` are drawn by where the body is; the body itself plays the clips it has (no spinning clip).
- Sounds are the base spells' own; no form has a new one.
- The rules' fault I had told you of (one fight in 1,200 by lot broke off in `rules/growth/Band.java`, Sunny Spot) does not come any more: 1,200
  fights by lot, none wrong, with `main` merged in. I did not look for what mended it.
