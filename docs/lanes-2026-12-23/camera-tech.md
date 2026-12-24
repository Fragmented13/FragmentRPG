# Facts for the tech notes (lane x2-camera, Dec 23)

Nothing here is new from his game. It is what was already seen, put where the camera's code can point at it.

| What | Where it was seen |
|---|---|
| A server camera switched on from first person starts its glide inside the player's head, and the third-person camera draws the head from within. A camera set in front of the eyes first (lerp 1), then gliding, avoids it only if the glide goes forward | The forge, `fhm-forge/docs/design-session.md` (rows 31, 40 and the line under them); Angel's film of Dec 23, `s6.jpg` last row: our shot lies behind him, so the glide out of his eyes goes back through his head |
| A glide back into the eyes shows the player's own body and what they hold; "the return stays a cut": `SetServerCamera(Custom, false, null)` and nothing before it | The forge, the same line; `ForgeCamera.reset` |
| A far jump at lerp 1 is how every still camera of our checks was set (checks 4, 6, 9, 10, 14, 16 to 19: `BattleCamera.shot(eye, at, 1f)` from first person); `baseFov` is taken at once | Tech notes, "Checks 10 and 14" and "The client's glide law" |
| `BlockSection.getFiller(x, y, z)`: which cell of a block larger than one this is, five bits an axis with a sign: `FillerBlockUtil.unpackX/Y/Z` give how far it lies from the block's own cell (`TargetUtil` takes them off the place it hit to find that cell) | Read with `javap -c` in the 0.8.3 server jar |
| `BlockBoundingBoxes.get(0..3).getBoundingBox().max.y`: how high a block's body stands; with the filler's Y taken off, how high it stands in that cell | The same (as `Cells.wide` uses it) |
| `Interaction` types `"Simple"` and `"ChangeStat"` are registered by `InteractionModule` | The same. The boot's stand-in for an interaction must have a type: see REPORT.md, "For the lead" |
