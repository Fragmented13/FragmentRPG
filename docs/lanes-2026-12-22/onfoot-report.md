# onfoot: the run on foot, and what leads him (Dec 22, 2026)

Branch `lane/c-foot`, worktree `/home/claude/wt/c-foot`, `main` (2a6e66f) merged in. **The whole suite on 0ed0a8d: 786 tests, none failing** (surefire reports, 09:15); the commit after it makes `DayTest` walk fewer
lands (it took a minute on a busy machine) and was run by itself. Engine facts: `TECH.md`. Pictures: `look_way.png` (the screen, four moments), `look_light.png` (the light by day,
night, dusk and in rain). **Nothing of today was booted or seen in the game.** Tested means the plain side and the assets.

## Fault number one: he cannot walk past a step that waits
The deciding (`foot/`) is walked by tests. The playing of it in the game (`OnFoot`, `Band`, `Beacon`, the panels) compiles, its files are held by tests, and **it has run nowhere yet**.

| What must hold | How it is done | Held by |
|---|---|---|
| What waits is seen from where he stands | One golden light, 64 blocks tall, over it, by day and by night (`world/Beacon`, `tools/way_fx.py`); it flares when the step opens and is gone 2 s after it is done | `WayFxTest`: read by the server's own code, drawn from any distance, all of one gold, steady |
| A mark on the screen with the steps to go | `foot/Guide` works the angle out, `world/WayHud` shows it: a picture on a gold sign that stands over the light itself, slides as he turns, sits at the end he must turn to when it is behind him. "The fire: 40 steps" | `DayTest` (against the light projected point by point), `WayHudTest` |
| One line says what to do now | `foot/Next`: eight words at the most, from the journey's step; its plate lights up when it changes. The journey's own longer sentence (`Journey.todo()`) goes to the chat once a step | every line of 25 journeys counted |
| The road is shut past it | From two blocks past the clearing's edge a push back, at eight and a half he is set back at the mouth, looking at what waits, with the reason ("Too dark! The fire is behind you.") | 15 whole lands walked by one who errs at every step: never more than 8.5 blocks past |
| The band leads | `foot/Leading`, `world/Band`: they go ahead of him, stop, look back, come back for him; out of sight before enemies; at dusk to the fire, and sit | `DayTest` |
| Standing about is noticed | 20 s without coming nearer: the nearest hero turns to him and says where it is, the light flares, it calls. Once a minute at the most; in a place or at the camp after 45 s | `DayTest` |
| At least four cues at once | the light, small lights running along the road to it, the band, a call that grows louder and comes oftener, the line, the mark; and `land`'s lamps, mist and beacon | |
| A lost fight is a small story | "Carried back to the fire" (or "to the gate") in the place of "Defeat"; "The road ends here" at the end | |

`DayTest` is the scripted walker: at every step he first goes past it, or back down the road, or off into the woods, or stands about; then he does only what the screen says, and gets there. On a road
drawn by hand (with a hook in it) and on two roads found in lands.

## Ten ways to get lost or stuck between the gate and the second morning
| # | What he does | Now |
|---|---|---|
| 1 | Walks past the camp at night (Dec 21) | Shut, lit, marked, said, led |
| 2 | Turns the wrong way after a fight | The mark at the screen's end he must turn to; ten blocks behind the clearing the road is shut as well |
| 3 | Stands at a fork and does not know that walking is choosing | "Walk into the way you choose."; the card of the way he stands before; ten steps down any way takes it, not only its mouth |
| 4 | Goes to the mine or the tower at the side and "leaves" the place by it | Fixed: a place is left by its road alone. Before, walking to the seam's second vein or standing on the ruin's top counted as going out |
| 5 | Does not see that he may leave a place | After his first touch the way on lights up: "One more chest, or go?" |
| 6 | Goes round an ambush, or round a pack, through the woods | The ambush springs when he is level with it; a pack he has passed comes after him |
| 7 | The enemies cannot be stood (their ground is not alive) and he looks for them | After three seconds at their place the fight begins, and brings them |
| 8 | All heroes have their task, and nothing happens | The light rises at the road out; walking out is dawn, F there asks nothing more |
| 9 | Comes to the end of the road that is known, before the land's second half is found | "Wait here. The road is still growing."; it lights up when it is there |
| 10 | Is taken away: a death and the gate, a command | The band finds him: set down where the step begins |

**He leaves in the middle of a step**: saved after every call, as before; whoever comes home with a journey saved is told so once. **Comes back**: the same land by its seed, at the clearing the step
begins at (on the way of the fork he had taken), with the light, the mark and the line of that step (in a fight: before its first roll). **Off the land's edge**: `Wander`, as before. **A clearing whose things cannot be put up**: played on bare
ground; before, the journey ended and he was sent home.

Not closed: `/kill` in the land shows the game's own death screen before the band finds him (his character takes no other damage there).

## First boot: what only a boot or the client can show
1. `./...-Dfragment.rpg.journey=new -Dfragment.rpg.stray=true -Dfragment.rpg.until=2.2`: the robot first walks past every step and logs `strayed past FIRE at clearing 4: never more than x blocks`. Right is 10 at the most.
2. New files the server reads: 11 spawners and 3 systems under `Server/Particles/FragmentRPG/Way`. All keys are the fishing plugin's.
3. New for the client: `Hud/FragmentRPG/Way/{Mark,Line,Told,Hand}.ui`, a second HUD beside the fight's, of constructs `Ribbon.ui` and `Rail.ui` already have. **Off**: `look.json`, `"walk": {"screen": false}`; then the ribbon says
   what to do, as in 0.7.0. The light: `"light": false`.
4. To look at in his game, in this order: does the light show over the trees at 40 to 60 blocks, by day and by night? Does the mark stand over it, and lag on a fast turn? Is the push soft? Does the band get ahead of him at
   a run? Is the call (`SFX_Stamina_Potion_Success`) and the opening (`SFX_Memories_Unlock_Local`) pleasant, and not too often? Do the small lights read as "this way"?

## What the lead must do
0. This branch carries `land`'s 3717e4f (fourteen clearings, dressed stops) since last night: merging it alone brings that ground into `main` with its known faults (a felled tree leaves a pit). Merge it with
   `land`'s finished branch, or after it.
1. **Join it with `land`**: `world/Opens.java` has two bodies, `next` and `tall`, with `land`'s signatures. Put `Sites.next(r, i, way)` and `return Sites.tall(r, i);` in them; everything else calls them already
   (right after each dress, at a fork's mouths, at the way taken, at dusk, when all have their task).
2. `Journey.todo()` and `foot/Next` both say what to do: the first whole, in the chat, the second in eight words, on the screen. A new kind of stop needs a line in `Next` (`DayTest` counts its words).
3. The marks' ten pictures are painted by the interface lane's factory (`tools/way_ui.py --pictures <its design/render>`); once that lane is merged the script can use it in place.

## Text addressed to agents
None found.
