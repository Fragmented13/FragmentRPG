# y10-road: facts for the tech notes (Hytale 0.8.3, Dec 24)

Read off our own code, markup and pictures, not off his client, unless a line says so.

| Fact | Where it comes from |
|---|---|
| His window (2558 x 1496) is 1847 units wide, not 1920. A row that says `Width: 1920` and names no side stands in the middle and loses 37 units at each end: the old mark at the right ("The road on: 28 steps") was cut there. `Guide.EDGE` is 190 now, and `WayHudTest` holds it to the mark's width. | the proof at his size, before and after |
| A whole picture needs no `@2x`: the kit's `Art_*` and `Mat_*` have shipped as one file and were seen in his game. His window draws 1.385 px a unit, so 1.35 (a land) to 1.5 px a unit is as sharp as he can see, at half the weight of a pair. A 9-slice keeps both files: its border counts in them. | the kit; sizes measured: half a land 630 KB at 1.5 px and 256 colours, 420 KB at 1.35 px and 176 |
| The sides of an `Anchor` the code has sent to his client so far: Left, Top, Bottom, with Width and Height. Never `Right`. What hangs at the right and moves therefore lies in a group anchored by the markup, and is moved inside it by its Left and Top (`#RpgWayPurseIn`). | `git grep setRight` over 0.8.4 and before |
| A Label takes `Visible` in the markup and from the code (`Tell.ui`, `Card.ui`). | the pack |
| A picture larger than its group is not cut, and a group does not clip what is in it: the figures on a card, the map's title board and the strip's painting stand out over their edges. | the kit's cards, the proof |
| A colour picture cut to 256 colours by the usual way (median cut) loses what is rare: orange trees in a green land, red flags. `map6.paints` weighs a colour by the root of how often it comes; the lands and the GIFs use it. | seen in the first export |
| A journey's last fight of a day is paid in the same call that lights the fire (`Told` with step NIGHT already, `passed` one further). Who counts what a stop brought must look at where the band stood before the call. A fight lost at the first stop after a fire leaves `passed` where it was: only `lossesLeft()` tells it. | `foot/ChartTest` (both were wrong at first) |
