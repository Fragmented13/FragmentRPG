# Lane x5-hawk: the Fire Hawk is a bird of fire

Branch `lane/x5-hawk` (from join/084, worktree `/home/claude/wt/x3-heads`), four commits, last `7ac403db`. Nothing pushed, no version changed.
**Not seen in his game yet.** The pictures here are our own renderer; the client's particles, lamp and bloom are in none of them.

## What there is now
- **One model of ours, `Rpg_Guest_Fire_Hawk`** (`design/render/hawk5.py`), for the flight and for the one that sits there: blocks for body, head and arms, a tongue of
  fire on every flight feather (six a wing, three in the tail, two on the head; four drawings each), beak, eyes and claws of coal. All of the fire is fullbright.
  53 nodes, texture 256 x 256. Clips: Fly 0.45 s, On 1.0 s, Loop 2.4 s, Off 0.6 s (36, 66, 82, 84 KB).
- **Size at 1:** wings 2.5 blocks, 1.6 long with its flames (asked: 2.4 and 1.3). At 90 px a block the fight's eye sees it 133 px wide in flight (from its side), 214 to 250 px
  as it spreads itself before it lands, 122 to 141 px as it sits. The brown one was 80. Larger is one number, `size`, on both rows of `tools/forms_rpg.py`; at 1.5 it would hide a goblin.
- **A lamp** (`#c52`, radius 3) and **embers** that fall from both wings and the tail (`Particles/FragmentRPG/Forms/Rpg_Hawk_Embers`), which end with the body they hang on.
- **It sits on the body.** `forms.json` has a new table `perches`: for each of the 38 creatures where something sits on it, in parts of its height (a beast's back, a near shoulder, a goblin's
  hat). Before, it hung over the top of the body's box: 0.7 blocks over a Wolf's back. 34 of the 38 were looked at on the line-ups; Ghoul, Owl, Food Bearer and Great Void Eye are by their box or their twin.
- **It is one bird.** Its flight now ends where its landing begins (`shots.hawk.sits`), it pulls up before that, and when its body falls the one that sat there is the one that leaps, from
  where it sat. Before, one stayed there and died while a second flew off. It goes to sparks (Off) only when its time is up. (`Extras.java`, `Forms.java`.)
- Its sound is our own cry of a bird of fire already: left as it is. No take changed (`TakesTest` compares them all).

## Calls I made (Claude's, Dec 23), his to overrule
Wings raised as it sits (half folded, the near one lay in the eye's own line and was a plank); on a goblin it sits on the hat, since its shoulder is smaller than the bird; no sparks at a leap.

## Checks
| What | Result |
|---|---|
| Whole suite, `mvn -o test`, on the final commit | 1,172 tests, 0 failures, 0 errors, 2 skipped (`LandOnPaperTest`) |
| New `HawkTest`: one bird, no gap, no jump, lands level, sits on all 38 bodies and in none; the numbers of `forms.json` are the model's | 3 pass |
| `WayFxTest` reads the embers with the server's codec and holds that a system without an end stands on a model and nowhere else | pass |
| `tools/boot/boot_here.py pack` (the real server, stand-ins for the game's files) | exit 0, 0 faults |
| `tools/new_to_client.py 3d0eedd` | nothing new for models, clips, particles (its 7 NEW are the staff's item file, there before) |

`WornAssetsTest` was changed: a guest that is not a painting may rest sitting on its floor; the others still wait under it.

## Pictures (this folder)
`sheet.png` its poses · `ground.png` on meadow, earth, sand, snow, large and at half, beside a brown stand-in of ours · `hawk.gif` Fly and Loop, may be shown · `hawk_scene.gif` the whole
move through the stage's own cues with our stand-ins, may be shown · `perched_LOOKING_ONLY.jpg` on each creature: **Hytale's art, for looking only**.

## To look at in his next film
Do the embers trail behind it and stop with it; is the lamp too red on the grass; does the bloom eat the drawing of the breast; does it stay on the shoulder while its bearer runs and strikes.

## What else promises more than it shows (read off all 92 rows and the models they name; nothing built)
| Evolution | Says | Shows |
|---|---|---|
| Stormshaft | a shaft of copper | flies as the game's plain wooden arrow; copper only once it is in the body |
| Borrowed Fire | the arrows leave the bow in the colour of the last spell | plain arrows; only the motes that fly to her have the colour |
| Night Watch | one arrow out of the dark lights whoever steps up | a plain arrow with no light of its own; the light is the hit's picture |
| Skewer | one long shaft goes through two | the plain arrow at 1.6 on its way, our shaft once it has stopped |
| Rodeo | lands on the shoulders of one of them | he lands on the ground before it (the `perches` table could seat him now) |
| Coiled Blow | goes down on one knee | glows, with his die over him; no clip makes him kneel |
| Trophy | something of the one he felled flies into his hand | always the same coin |
| Lava Wolf | a wolf of fire | the game's Emberwulf: nearly half of it is near-black, with the game's own flames at crest and mouth. Worth a look on film before anything is made |

The first three would be mended by one arrow model of ours in a few colours. The remaining rows of `shots` and `guests` are ours, or the game's Fireball and arrow where those are what is promised.

## What the docs should gain
- `docs/tech-notes.md`, "Props": `TECH.md` of this folder (particles on a model, endless spawners, the edge-on angle).
- The `mock-tools` skill: `hawk5.py` (poses, `grounds`, `gif`, `export`; `worn3.py export` writes it with the others).
- `docs/status.md` and the build log: the paragraph "What there is now", and that it waits on his game.
