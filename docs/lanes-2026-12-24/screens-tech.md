# y5-screens: for whoever works on the screens next

## Two hands
- **A fight is a war table**: slate and gold (`kit3.py`, `thin5.py`, `kit6.py`). **The road is a storybook**: paper, wood, ink (`map6.py`'s paper and planks, cut for the pages by `kit6.py`: `leaf`, `plank`, `leaf_row`, `pill_wood`).
- Inks on paper, the same in `tools/hud_ui.py` (WRIT, SCRIPT, RUBRIC), `tools/way_ui.py` and `world/PageView` (plus FADED, WON, BEST). No outline round a letter on paper (`shade=None`).

## One atlas (the red crosses of 0.9.0)
- The client packs every custom interface picture into one sheet of 16384 x 8192. What finds no room is a red cross.
- `tools/atlas.py`: how many pixels a unit each family of pictures may have (`KIT`, `STRIPS`), what the pack weighs (`python3 tools/atlas.py`), and `fit` to bring everything down to it. `AtlasTest` holds the sum at 60 M px. Now 46.1.
- A new family of pictures wider than 150 units needs a row in `KIT`, or it gets 1 px a unit; smaller ones get two files (1x and @2x).

## Making pictures
| What | Command (in `design/render`) |
|---|---|
| Some families of kit6 alone, in seconds | `python3 kit6.py export Crest_ Paper Plank_` |
| Pieces nothing makes any more | `python3 kit6.py drop <Name ...>` |
| An evolution's or a card's picture, all its sizes | `python3 kit3.py pictures <Key ...>` |
| Everything (a quarter of an hour) | `python3 kit3.py` |
| To look | `python3 kit6.py look crest|moment|card|turn|cells|figures|paper <out.png> [names]` |
- `own6.py` has the 31 hand-made pictures, one function each; their rows in `pictures.json` say `"how": "own"`. `alike.py` (this folder) says which two pictures look most alike at 64 px: none may be over 0.80.
- Then `python3 tools/hud_ui.py`, `tools/speech_ui.py`, `tools/way_ui.py`.

## What the client allows, as used here
- A 9-slice cannot be changed at run time: `Background` set from the Java is a plain texture. So a frame that must grow is three plain pieces, head, side, foot (`PageView.board` for cards, `PageView.leaf` for paper), the side drawn out and a unit under both; or one hidden 9-slice for each kind (`RpgE0Mage` ...).
- `Sprite` strips play by themselves: they stand in a group that is shown or hidden. Nothing in this branch is new to his client (`python3 tools/new_to_client.py 3d0eedd`).

## Where things are in the Java
| Thing | Class |
|---|---|
| Crests: victory, defeat, a land, a level | `Moment` |
| The first page and the last | `PageView.Four`, `four`, `fourth` (it comes in), `begins`, `ending`; `PageCue.opens` |
| When the first page comes | `OnFoot.first`: a new journey, after the meeting at the gate, once nobody speaks and the map is folded. Gone after 14 s, a key, or five steps (not before 4 s) |
| Who has the turn; who is hit; forecasts | `Marks` (`mine`, `aimed`, `Cast`), `Battle.aims` |
| Who speaks over what | `OnFoot.taken()`: the map or a page has the screen: `Speech.hush`, `Saying.waits` |
| The strip while a crest shows | `WayHud.quiet`, `OnFoot.crestUntil` |

## Looking
`HudScenes <folder>` writes every screen as the code sends it, `HudScenes <folder> film` the frames of what moves. In this folder: `sc.sh`, `shots.py <scenes> <out> --size 1920x1080 [names]`, `tools/film.py`, `tools/board.py`.
