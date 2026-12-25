# y8-sounds: what another programmer needs

**No new fact about Hytale was needed.** One thing is used more than before: a layer's `StartDelay` (seconds). 44 events have it, to give back the silent front that is cut off a file; the server's codec
reads it (SoundTest.theServersOwnCodeReadsEveryEvent), the client has read the key from us before, nobody has heard it yet.

## Where a sound comes from

`stage` cues -> `world/SoundSheet.write(segment)` (what, when, how loud; no game class in it, tests and the page use the same) -> `world/SoundDesk` plays it by the segment's clock -> `SoundCue.sound`.
On foot: `world/SoundWalk` (`role(name, key)`, `map(up, stones, runners, now)`, `told`).

| A new look | Its row in `look.json` sounds |
|---|---|
| a body in the hand, or that flies (a cast's model) | `casts`: gather, long, fly, flyHeavy |
| a picture a blow lands as | `landings`: light, heavy |
| what a heavy blow does to the ground | `ground` |
| a picture round one who is mended or given something, or who gives | `pictures` |
| a look a form or a trick puts on a body (worn.json's word) | `worn`: on, off; a plate's word: `words` |
| what a shield is made of | `shields`: up, hit, cracks, broken, off |
| a wave | `waves`: row (one row), steps (semitones by row), once (the whole) |
| a great move's scene | `great` |
| a thing a scene stands (SCENE cue `piece`) | `pieces`; `=word` : a way of winning, under `won` |
| says the same as another | `mix.beside`: left out within 100 ms of those |

A name in no table says nothing and breaks nothing. `SoundTest.whatIsSeenHasItsSound` holds look.json's own pictures, tricks.json's scenes, waves.json and worn.json's shields to these tables.

## Making one

- Recipe in `tools/sfx_recipes6.py`, family with `timed(stem, recipe, args, takes)` and event with `event(...)` in `tools/sfx_rpg.py`, then `python3 tools/sfx_rpg.py only <Family ...>`.
- **The tool keeps every file that is there.** A recipe that changed under the same name must be named after `only`, or the old file stays, and nothing says so (nine sounds of tonight kept their old files until I compared hashes).
- `timed` families: a front below hearing is cut off the file, its length is stored (`cut`, sounds.json) and comes back as `StartDelay`, so a recipe may be written from the picture's first frame.
- Gatherings are made to a length: `go` seconds (.40 and 1.07) is when it is let go of. `SoundBook.gathers(body, ms)` takes the short or the long one at -2, 0, +3 or +5 semitones, whichever is longest and still fits, and says how long before the flight to start it.
- Notes: only D F G A C (sfx_kit.note).

## Listening and looking

- `t.sh <worktree> SoundTest -Dsounds.fight=/tmp/f.json`, `python3 tools/sfx_mix.py /tmp/f.json f.ogg`: a whole fight.
- `python3 tools/sfx_page.py out.html /tmp/f.json`: the page of the forty (`tools/sfx_forty.json`: moments as the sheet writes them).
- My work tools are in `work/` here: `Listen.java` (any room or film to notes), `Dump.java` + `pick.py` (every action, and the forty out of them), `piles.py` (the loudest moments of a mix and what is in them), `timeline.py`, `sheet40.py`, `look.py` (pictures), `Twice.java` (what begins together).

## Numbers that hold the mix (`SoundSheet`)

RUNS 1, .71, .56 (the first, second, third struck by one blow within 250 ms), UNDER_GREAT .63 (a hit under a great move's strike), ECHO .56 (the same sound again within 300 ms; a common picture under an evolution's own word),
APIECE 240 ms (rows of a wave closer than that are softer each), HOP 130 ms (a die with less air than that only lands), ROWS 11.
