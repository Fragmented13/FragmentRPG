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

Standing calls of Angel's: look A (Hewn) for the kit; a numbered move can also be clicked; fewer full-screen
menus; live text uses the game's fonts.
