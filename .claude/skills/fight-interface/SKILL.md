---
name: fight-interface
description: Use when FragmentRPG's interface changes: the HUD markup, a kit texture, the turn rail, plates, skill bar, card, ribbon or the road's questions. Covers the generators, what the client is known to accept, the tests, and how to look at a screen before the game is opened.
---

# The fight's interface

The markup and the kit are generated; neither is edited by hand. `reference.md` beside this file has the standing
text; the tech notes' "The interface in the game: P3.2 as built" has the pieces and their ids.

1. **Markup.** Edit `tools/hud_ui.py`, run it, let `UiMarkupTest` check it (it runs the interface's own code against
   the game's real `UICommandBuilder` and looks up every element id and texture).
2. **The code sets seven properties and no others**: `Anchor`, `Visible`, `Text`, `Background`, `Style.TextColor`,
   `AssetPath`, `MaskTexturePath`. Each was seen to work in his game. Anything else is untried: it goes through
   check 11 first, by name, with Angel told (the `hytale-facts` skill). A `.ui` file the client cannot parse can
   refuse a join, and the server never reads one.
3. **Kit textures.** `design/render/kit3.py` cuts the look into the game's textures and `kit.json`. A cell's picture
   is painted with `brush3.py`, never drawn in flat shapes, and keeps its point clear of the cell's upper left
   corner (the key) and the middle of its foot (the cost). Run `kit3.py` again when a piece or a head square
   changes and commit what it writes.
4. **Look before the game.** `src/test/.../world/HudScenes.java` writes moments as the commands a client would be
   sent; `python3 tools/hud_proof.py <scene.json> <out.png> [backdrop]` paints them. It proves our arithmetic,
   never the client.
5. **Controls.** A cell is keyed or clicked. A click is read by its screen point (from -1 to +1 across the picture,
   y growing downward); a HUD has no events of its own. A number key reaches us through our own input actions.
6. **Readability** (from the research of Dec 16): text of 24 px or more on a 1440 px picture, the percentage large
   beside what the die needs, nothing told by colour alone.

7. **The screen on the road** has a hand of its own: a storybook, where a fight is a war table. Its pictures are
   `design/render/map6.py export`, its markup and its measures `tools/way_ui.py` (always run after an export), what is
   said on foot `tools/speech_ui.py`. `world/WayHud` is the walk's screen, `world/MapHud` the map of the land,
   `foot/Chart` what the map knows (never more than the player was told). `RoadScenes <folder> [splits | film]`
   writes its moments for `tools/hud_proof.py`; look at them at 1920x1080 and at 2558x1496, whose window is 1847
   units wide. A whole picture is one file (no @2x); only a 9-slice has two sizes.
8. **What a scene tells** (an enemy's card, a boss's crest, Dec 24): the words are in `moments.json` (`meets`,
   `bosses.lines`), what stands between two `*` is what to do about it and is gold. Drawn by `design/render/foe6.py`,
   put into the kit by `python3 kit6.py export Foe_<Key> Name_<Key>` and `tools/hud_ui.py`, shown by `world/Title` and
   `world/Moment`. Their notes: `docs/lanes-2026-12-24/card-tech.md`.
9. **Room.** The client packs every custom picture into one atlas of 134 M px; what finds no room is a red cross.
   `AtlasTest` holds ours at 60.

Standing calls of Angel's: look A (Hewn) for the kit; a numbered move can also be clicked; fewer full-screen
menus; live text uses the game's fonts.
