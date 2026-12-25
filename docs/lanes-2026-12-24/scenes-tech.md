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

## Third round: the falls
- A fall is a scene `<boss>-falls` of moments.json with three numbers more: `length` (with the way back to the fight), **`on`** (its own length: where the won scene takes over) and **`down`** (when the boss's own clip `down` is played, ms after the scene began). Beats marked **`last`** (light-back, overview, panels) are played only if somebody of theirs still stands.
- `StagePlayer.down` -> `fallOf` -> `write(..., more = wins(unit))`. The scene begins when the stop of the blow is over (`stopEnds`). `wins`: nobody else alive, it does not turn to stone, does not split, is not knocked back to its feet (`reeling`). `ended` leaves out CAMERA overview then, and the won scene begins at `fall.end()` in the same segment.
- **If the fight goes on after all** (a larva comes out of a voidtaken one that fell in the same moment), `goesOn` writes the `last` beats after the fact: called by `arrive`, by the next act, and by `take` when nobody has said the fight is over. **If something is told between the fall and the won scene**, `lasts` stretches the fall's beat to it, so that the clock (`Held`, 66 ms) gives nothing back in between. `/rpg win` ends in a Guard: with `wins` that Guard is not shown. Tests: `MomentsTest.theWonSceneFollowsTheFallHoweverItFell` (36 ways by /rpg win and 42 fights played by lot), `aFallThatDidNotWinAfterAllGivesThePictureBack`.
- The scene's first 500 ms run at 0.4: a beat that belongs to frame f of a piece stands at `f x 16.67 / 0.4` for f <= 12, else at `f x 16.67 + 300`. With motion reduced nothing slows, so pieces and clips begin later by what the slow would have taken (`late`), and every beat keeps its time.
- Before the blow: HOLD `slows` (0.4 for 160 ms); a blow by hand sets out 96 ms sooner, one that is cast or shot has left the hand by then and keeps its moment. Not in calm. Whoever looks for the first HOLD of a beat as its hit must leave out `slows`.
- Verbs: **`clean`** (`SceneCue.clean` for good if the fall wins; else `bare`: `WornCue.hidden`, `FormCue.hidden`, `GroundCue.hides` until nobody holds the CAMERA any more, `SceneCue.due`; then `seated`: whoever is out among them stands in their seat), **`gone`** (the body is not seen from here on), **`lies`** (`model`, `idle`, `size`, `ms`: a creature of the game's stands there in its place, by name, kept; without that name in his game nothing stands and the body stays), `clip` with `as` (a clip told under another name, so that nothing lights up for it).
- A shot with **`alone`**: `Shots.body` goes further round and up until nobody of the other side is in the picture before the star (margin 0.7 to the side, 0.9 over the head).
- `OnFoot.looksOn` moves only things of ours (`PieceCue.ours`); the sleeping bear is put 3.4 blocks beside his way (`sleeps`).
- MOVE `home` for one who is home already does nothing (the fall sent them there).
- `Battle.parting` (a won scene has begun and the fight is on the road): `SceneCue.panels(b, true)` does nothing from there on. `OnFoot.fought` shows the parents of the panels again with the rows empty, and `victory` keeps `slate` off until he walks or is asked. `SceneCue.cut(b, true)`: a click on the fall that won leaves camera, sky and panels to the won scene.
- Drawings: `design/render/falls6.py` (33 to 64 nodes, textures 512 at most), exported by `moments6.py export <Word>`; stand-ins of four bosses for the films in the same file (`stand_in`).
- Films: `reel.sh <wt> f.jsonl scene "<boss>" falls`; last blow, fall and victory in one: `JAVA_TOOL_OPTIONS=-Dreel.tail=230 reel.sh <wt> f.jsonl victory 5 3 "Great Void Eye" 0`. Sheets: `tools/falls.py`, `tools/seq.py`; film `tools/film3.py`, board `tools/board3.py`.

## Fourth round
- **`halves6.py`**: `boss ...` (eight bosses, nine things) and `elite ...` (five). `look "boss belly,elite swift" out.png`; `export` writes the models and puts their rows into `worn.json` **after** worn3 has written it (worn4.py's export calls it).
- **`at: whole`** in worn.json: drawn in blocks for one body, `tall` blocks high; stands at its feet, turned as the body looks (not to the eye), and is as many times larger as the body's box is taller than `tall` (`Wear.anchor`, `WornCue.place`). A boss drawn larger needs nothing here.
- A stretch in a clip is a shape's own and goes to nobody it carries: `halves6.sized` scales everything under a joint, `unseen`/`shapes` give the blocks under it.
- Verb **`wears`** (`what`): WORN `on` under the key `boss half`, no cue of the scene's, so a cut scene still puts it on. Same key, next thing: it takes the other's place. `down` tells WORN `off` for a boss as its fall begins.
- `StagePlayer.moment`: a scene the run has shown (`opt.seen`) is not shown again, its `wears` is told all the same.
- `half()` holds for the Guardian too now (at half its health); the Chieftain and the Feastmaster have their moments from their tricks (`kneels`, `rises`, `enough`).
- Shots `half`, `half near` (the giant), `half back` (the bear), all `alone`; the head stays under the upper quarter (ShotsTest).
- `elites(at)` in `open()`: once for each enemy with an affix; its sound is `elite <affix>` in `moments.json`.
- `Between.farewell(land, through)`: `nextLand` waits for `through` before it crosses. The gate is `Way_Reach`/`Way_Cold` (`moments6.way`): a gate with another beginning and the light kept in it.
- Films: `reel.sh <wt> f.jsonl scene "<boss>" half | kneels+rises | enough | half+falls`; elites `scene "Swift Wolf" opens "Armoured Trork Warrior"`. `tools/rows.py`, `tools/film4.py`, `tools/board4.py`.
- **Sizes.** A new boss scene: write the piece for the body as the film shows it and put that body's height into the beat as `fits`. `Shots` are in shares of the body's height already. `Shots.body` with `alone` tries the fight's own side at every height and distance before it crosses to the other.
- What the stage puts on somebody itself (`puts`: boss half, elite) it takes off itself (`takesOff`: as one falls, and at the end), so that no WORN `on` stays without its `off` (FoesOnStageTest).
