# Lane x2-camera: the picture of a question

Branch `lane/x2-camera` (from 0e4b2af), worktree `/home/claude/wt/x2-camera`. Nothing here was seen in his game.

## What was made

| What | Where |
|---|---|
| **The chooser**: tries a ring of eyes round what is asked about (every 10 or 20 degrees, near and far, low and high, seven ways to look each) and takes the best one | `world/Shot`, plain: it asks `Shot.Land` what fills a cell |
| **What a question is about**: whoever asks (the folk's own places, and the pot a frog sits by), the statue and bowl of a shrine, a station's thing, the trader and the wares, the nearest bed, the fire with everyone round it, the band itself on a page of cards | `world/Motif`, plain |
| **A look-out** (the lookout, the edge of the light, the road out) has a ring of its own: over him or beside him, the way that is open and has the land in it | `Shot.out` |
| OnFoot uses it: 57 lines more, 4 fewer; `picture(store, q)` in `ask`, a cut in `cameraIn`, and which station he used | `world/OnFoot` |
| Small things for it | `BattleCamera.cut`, `Cells.high` and `seen`, `Band.goes`, `Folk.there`, sizes of the folk in `folk.json` ("size") and `Folks.Body` |

**What a good picture is, as it is held** (the prompt's list; two readings are mine: what stands no higher than 1.1 blocks over the floor, a crate or a counter, is no wall, and he is "at the edge" too when more than half of him is behind the tablet): what is asked about is whole between the picture's left edge and the
tablet; free lines to its middle, its head and both its sides, past the land and past everybody; nothing solid within 1.5 blocks of the lens
(the ground too); no wall over more than a tenth of the picture; nobody's head within 2.5 blocks of the lens, counting the way each of
the band is about to walk when it falls in behind him; his own body out of the picture, at its left edge, or more than half behind the tablet.
Among the good ones: from the front and a little aside, about two thirds of the height, not steep, not far round from the way he looked.
Where none is good the least bad one is taken, and the log says what is wrong with it.

**The way there is a cut, the way back is a cut.** The next frame is the picture, lens and all; then the camera glides its last 0.7 block at
the fights' speed (0.12), so that it settles instead of standing dead: 100 ms and about half a second, under 0.6 s in all. Why a cut: our eye lies behind him,
so every glide out of his eyes and back into them leads through his own head. The forge tried both and wrote it down (TECH.md): "the return
stays a cut". A far jump at speed 1 is how checks 4, 6, 9, 10, 14 and 16 to 19 set their still cameras. With `/rpg calm`, and behind a page of cards, there is no glide at all.
The way back from a **fight** to his eyes is the same method, so it is a cut now too.

## How it was checked

- `ShotTest` (10 tests, small lands by hand) and `ShotOnPaperTest`: every event, cart, shrine and page of cards where the guide lets the question
  open, every station of every camp from the station and from four places round it, with the folk, the band's way behind him and its seats, laid by the
  game's own steps, and **looked through again ray by ray on the blocks' own bodies**, whatever the chooser said. No picture it calls good has a fault.
- **Questions that had to take a bad eye** (`-Dfragment.lands.all`, seven lands, 1,290 questions): 47, or 3.6 of 100. **No event, cart, shrine, fire, look-out or page of
  cards among them.** In woods-21, steppe-22 and stones-21: 29 of 543.

| Drawn place that leaves no good eye | Where he stands then | Why |
|---|---|---|
| `camp.stones`, **sharpen** | at the spot itself, and two steps east of it | the bench stands between two of the great stones: a wall over 15 of 100 |
| `camp.stones`, **pack** | at the spot itself, and two steps north of it | table, chair, seat 1 and the stones leave one side open, and he stands in it |
| `camp.steppe`, **pack** | at the spot itself | the chest stands between a post and the keeper's chair, and its spot is straight before it |
| pack (woods, by hand), cook and sleep (stones), train (all three) | only close before the thing, never at the spot itself | he stands in the picture |

The first three are worth a small change in `tools/places` (the spot a step to the side of its thing). In the other cases the picture still shows the
thing; he is only more in it than he should be.

- What it costs: 4 to 9 ms of a core a question on average, 47 at the most (on this machine, with two others at work on it). On the robot's server, by the clock and with the code still cold: 1 to 44 ms, and 137 and 183 for the first pot and the first watch.
- Four journeys of a robot on the real server (`boot_here.py journey`, on our stand-ins): 0 lines that speak of a fault, exit 0. It was asked by a runaway, at a shrine, at a cart, by three
  stations of a camp and for four picks, and each had its picture (the fire: 4 of 4 with it). A second question about the same keeps the picture.
- The whole suite without Maven: 1,142 ok, 0 failed. `TablesTest` was left out (as `/tmp/slim/all.sh` does), and one line of OnFoot changed after it (a pick is always about the band); the six test classes round it ran again: 39 ok.
- Pictures in colours of ours, so they may be shown: `before-after.png` (left as it was, right now); all of them in `paper/`. The drawn "before" shows what his film shows (the
  shrine's wall at the left, his back at the fire), so the paper can be trusted that far.

## What only his game can show
1. Whether the first frame after the cut is clean, and whether the cut feels right: if it is too hard, `Shot.STEP` (0.7) is the length of the last glide.
2. How large somebody looks with their hat on, at night, by the fire's light.
3. The die's tablet stands in the middle of the picture (his film, `b15.jpg`, third picture): it covers the face of whoever asked. Not touched.

**The old way back:** `look.json` `walk` `"shot": false`, or `-Dfragment.rpg.walk.shot=false` at the start (the same now works for every `walk` switch).

## For the lead
- The log says it at every question: `a picture of A carter from x y z, 3.6 off, 2.1 up, 20 round, 0 of 0 with it, in 4 ms`, and `; no good place: ...` where there is none.
- **`tools/boot/boot_here.py` stops with exit 6 at 0e4b2af** (seen with `journey` in a fresh `$BOOT_HERE`; it is the asset validation that fails): `Rpg_Road_Staff_Flame` has `Staff_Cast_Cost` as a parent, and the stand-in for an `Interaction` is `{}`, which has no type. Mended in a copy of mine only:
  in `stand_in`, `elif kind == "Interaction": body = {"Type": "ChangeStat", "StatModifiers": {}} if name.endswith("_Cost") else {"Type": "Simple"}`.
- A fight that begins out of a question still glides from the question's eye to the fight's (as before).
- `Folks.Body` has three new parts (half, tall, body); `Trailing.SET_OUT` is public.
- Text addressed to agents in anything read: none.
