# Facts for the tech notes (hud lane, Dec 21, 2026)

Read or measured in this lane's session. Nothing here was tried in the game by this lane.

**Measured on frames of his game** (`/mnt/user-data/uploads/Hytale/UserData/FragmentDev/p3study/`)
- One `.ui` unit is the window's height over 1080: a plate of 392 units is 526 px in a 2480 by 1440 frame, so 1.333 px on
  his screen. This settles the art pass's open question.
- The client's text is about 2% wider than Nunito Sans Bold in `tools/hud_proof.py` (five labels of `p32/t_6.0.jpg`); its cap
  height is centred in the label's box to within 0.5 unit. So the proof is right on height and 2% short on width.
- Names on today's party plates touch the frame's gold line in the game too: not a fault of the proof.
- A texture drawn at about a third of its size crawls (the 144 px cell at 26 units is speckled): the client keeps no
  smaller copies. Each size a picture is shown at needs its own texture.
- Units stand on the screen between y 250 and 790 (of 1080) in the two-rank shot (`StageTable`).

**Read in Server-0.8.3 (javap and the sources jar), untried**
- The game's combat text is an asset: `server.core.modules.entityui.asset.CombatTextUIComponent` (assets `Entity/UI`, type
  `CombatText`; fields RandomPositionOffsetRange, ViewportMargin 0 to 200, Duration 0.1 to 10, HitAngleModifierStrength 0 to
  10, FontSize (default 68), TextColor, AnimationEvents Scale / Position / Opacity with StartAt and EndAt 0 to 1).
- Its packet is `protocol.CombatTextUpdate(float hitAngleDeg, String text, Color color)`, queued by
  `DamageSystems.EntityUIEvents` with `viewer.queueUpdate(ref, update)`: any word can be said by it at any entity.
- An entity whose `UIComponentList` has no list shows ALL components, so a second CombatText asset of ours would double every
  number in his world. Never add one without naming lists.

**Known from the fishing plugin (its tech plan and build log), seen in his game there**
- `Sprite { TexturePath; Frame: (Width, Height, PerRow, Count); FramesPerSecond }` plays in a HUD, also when appended inline
  from the code (starts at frame 0, loops); sheets up to 2,048 px a side, 1x only.
- Several custom HUDs at once under different keys work, which is how this lane means to open its pages (a HUD each).

**Sizes** (one picture, KB, at full / 256 / 128 / 64 colours)
320 px 103 / 76 / 64 / 51; 160 px 36 / 31 / 27 / 22; 72 px 10 / 9.6 / 8.9 / 7.8; 40 px 3.8 / 3.7 / 3.5 / 3.3.

# Added Dec 22, 2026

**Measured on his screenshot of Dec 21 (2559 by 1461)**
- A label without `RenderBold` is Nunito Sans Regular (400): "Damage" at 15 is 56.2 units wide, the font's own 56.6. Bold is 2% wider than the font's, regular up to 4% (three labels).
- In the game's 128 px pictures the Zombie's head is in the square 31, 6, side 44, the Ghoul's in 28, 0, side 44.
- A window of 2559 by 1461 is 1,891.6 units wide, not 1,920: what hangs on an edge stands 14 units nearer the middle.

**How a line may have words of two colours with what is proven**
- A label has one colour. A `Group` with `LayoutMode: Left` holds a label for each run of words, `Group { Anchor: (Width: 5, Height: 27); }` between them (the fishing plugin's `ui/Glyphs.java` sends the same shape for its prices); labels with no Anchor take their own width (a plate's `HpRow`). Trailing empty labels stand after the words and take nothing.
- `TextSpans` with a coloured `Message` is how the game's own pages do it (`CommandListPage`, `ItemRepairElement`, `RespawnPage`); never tried by us in a HUD. For check 11.

**Known, untested**
- Whether a hidden element of a `Left` row closes up is still only read from vanilla's markup (fishing tech plan, line 315). Nothing here depends on it.

# Added Dec 22, 2026, part 2

**Read with `javap` in Server-0.8.3, untried**
- `CustomUIHud(PlayerRef, String key, int zOrder)`, `getZOrder()`, `setZOrder(int)`: which of two custom HUDs lies over the other can be said.
  Our pages do not use it: they are files of the one battle HUD, appended after the fight's, so that they lie over it without it.
- `HudManager.getCustomHud(String key)` and `getCustomHuds()`: the HUD the server holds under a key.

**How our own HUD lives (read in the code)**
- A fight on foot has no HUD of its own: `Battle.onFoot` takes the journey's (`b.hud = o.hud`). Only `/rpg fight` and an old run make
  one. So what a journey's HUD appended is there during its fights too.
- What is sent to an element that no appended file has: nobody has written down what the client does with it. Our tests hold every
  command to the files appended (`UiCommands.check`), and a file is never switched off by leaving it out.

**Pictures**
- A 256-colour picture whose colours are shared out over colour and clearness together (PIL `FASTOCTREE` on RGBA) is a quarter of the bytes
  of a word or a number with soft edges, a shade in 255 off (measured on five pieces: 16.1 to 4.7 KB, 19.3 to 5.7, 5.9 to 2.4).
- A square painting fills a wide place with one more texture over it: its own ground goes on at both sides and there is nothing in the
  middle (`kit3.mat`, 14 of them, 130 KB together).

**Keys (read in our code, 0.8.1's input actions)**
- One press of a number that changes the hotbar's slot is told to us twice: by the input action, and by the slot a tick later. A page where
  the same number raises and then takes must count the two as one: `Roadside.does` hears nothing for 300 ms after a press that did something.
- A click with no point (the boot's robot) hits no element. On a page that is a click beside everything.
