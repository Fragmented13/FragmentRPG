# The fight's interface: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

- The HUD markup is generated: edit `tools/hud_ui.py`, run it, and let `UiMarkupTest` check it. A .ui file the client
  cannot parse can refuse a join, and the server never reads them. The code sets seven properties and no others
  (`Anchor`, `Visible`, `Text`, `Background`, `Style.TextColor`, `AssetPath`, `MaskTexturePath`): each was seen to
  work in the game.
- Look before the game is opened: `src/test/.../world/HudScenes.java` writes moments of the fight as the commands a
  client would be sent (the class's comment has the `java` line), and `python3 tools/hud_proof.py <scene.json>
  <out.png> [backdrop] [--pics <folder outside the repo>]` lays them out from the markup and paints them. It proves our
  arithmetic, never the client.
