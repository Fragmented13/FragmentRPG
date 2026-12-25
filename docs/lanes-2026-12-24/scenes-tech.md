# y7-scenes: facts another programmer needs

## Where things are
| What | File |
|---|---|
| Every model of these moments (91 of ours; those of other lanes that are shown again are in `AGAIN`) | `design/render/moments6.py`; `export()` runs last in `worn4.py export` (it reads the other lanes' models) |
| Their names, the length of their clips, and what each level and each of the 92 evolutions shows | `src/main/resources/rpg/pieces.json` (generated) |
| The scenes (hand-written) | `src/main/resources/rpg/moments.json`: verb `piece`, `wins`, shots `band ...`, `gate`, `giant`; `trophy` per boss |
| Plain | `stage/Pieces` (which clip shows at an age, where a thing stands on a body, beside the band, in the picture), `stage/Spoils` (flights of what was won), `Moments.won`, `Shots.band` |
| World | `PieceCue` (stands one piece), `SpoilsCue`, `Grows` (levels, evolutions), `Between` (a land's gate, a camp's lamps and fire, a beaten band at the fire, the journey's end), `Fallen` (the stone over whoever lies there) |

## Rules of a piece
- What **stays** has the clips `On`, `Loop`, `Off`; what **happens once** has `Play`. `pieces.json` holds their ms; `PiecesTest` holds them to the pack's files. Change a clip's length: run `python3 moments6.py export <Word>`.
- A piece is stood by its own feet, its +Z turned to the eye. `where`: `it` (who it is about; `ahead` is toward the other side), `band`, `before`, `picture` (from the band's middle as the scene's eye sees it: ahead toward the eye, side to the right), `hero`, `each`, `down`, `foe`.
- For something between a boss and the lens, `side = ahead x (side / ahead of the shot)` puts it on the line of sight.
- `keep`: it outlives the scene and the fight (`Battle.letGo` gives it to the journey's runners). A piece goes by itself after 20 s when nobody runs it any more (a despawn clock, renewed every 5 s).
- `else` names the piece for a hero without one (`Great_{cls}` for a friend: the standard).

## Beside the crests of lane y5 (`world/Moment`)
- Its band of dark covers 14 % to 43.5 % of the picture's height, the crest hangs at 8.5 % to 39 %. **The scenes' shots keep every head and everything that matters below 44 %** for the 2.5 s it stands; the eye goes round a won boss's band only after that. `tools/crested.py` lays the real crest over a film: use it when a shot of `band ...` changes.
- Both begin together: PANEL `result` and the scene's first cue have the same `at` (`StagePlayer.ended`).
- An ordinary won scene (1.45 s) is shorter than the crest. `Battle.crest`/`crestAt` hand it to `OnFoot.crest`, which plays it to its end over his walking.
- A level's crest waits for the one before it (`crestUntil`); the ring of light starts `Moment.LANDS` later, with it; his own page does not open under it (`Learners.tick`, `crested()`).
- At a gate: 0 s the gate stands shut; 0.9 s name and leaves together (the clip has 54 frames of waiting in it: `OnFoot.ARRIVES`), the band's new things at 1.1 s before it (`Arms`, 4.6 to 5.8 blocks off; the gate at 10.5), then the map.

## Timing
- `Options.walks` (set for a fight on the road): a won segment ends with its scene; the ease cues that would let go of a cheer later are dropped, and `Band.cheersOn` lets go of it on the road (1.1 s, or as they set out).
- `Battle` still waits 200 ms after a won fight's last scene before the road takes it over (`endAt`): the trial `quit` leaves in just that moment.
- `Options.won`: how many the run has won: which of the scenes of a size is next.
- A boss that comes out of something: `"hidden": true` on `comes`. `Battle.hides` puts it under the floor until then; MOVE `comes` carries `from` and the word `hidden`.

## The journey's end
`OnFoot.over` asks `Homes.brings` (whose lost thing is next: `HomeBook.brings`), **writes the run down (`Homes.over`)**, then shows the scene (`Between.ends`), then the page (`lastPage`). In that order: at step OVER the save is deleted at once, so whoever quits in the middle of the scene has the run in the home's book already.

## A fault found and mended
`SceneCue.Comes`, its `arrive` and `Battle.stands` set a body without its `lift` (clips.json): the Great Void Eye (lift 1.18) sank into the ground as it came in and stayed there. They use `BattleUnit.origin` now.

## Films without the game
`Reel out.jsonl victory <seed> <land> - <nth>` (with what is won, in his own eyes), `scene "<boss>" enters|won|lost - <nth>`; the board (`Board`) now plays SCENE cues: shots, creep, orbit, light, pieces, and the stone over the fallen. `tools/strip.py`, `crested.py`, `films.py`, `board.py` in this folder draw them.

## Second round
- **`arc`** (moments.json, a won scene's first beat, `shot`: the picture it is for) cleans and places. `Shots.arc` is plain and by seat; the world (`SceneCue.arc`) moves `pos`, `place` and `yaw`, never `seat`: `Battle.letGo` puts everybody back into the seats. The shot comes two ticks later, so that nobody is seen sliding from near.
- `where` **`end`** and **`other end`** (`Pieces.place`): beyond the last of the band on the picture's right or left, however many they are.
- The fight's lens is **44 degrees** high, not 62 (62 is the look of his own eyes in the films): work a picture out with `LOOK.fov()`.
- `OnFoot.looksOn` cuts to his eyes 120 ms after his turn is sent (`easeAt`); `HeadRotation` still says the old direction in that tick, so nothing may fly the lens there by `headYaw`.
- `Band.halt` ends by itself when `OnFoot.away()` is false, or when somebody is sent, waits or is gathered.
- A growth's `turn` (pieces.json `grows`): degrees its painted side is turned from the eye. A shot of the pack has one clip, `Fly`: `AGAIN` takes it as its loop.
- Films: `tools/won.py out.png a.jsonl,... ms ...` (won scenes with the crest over them), `tools/board2.py`, `tools/film2.py [v0 ...]` (segments).
