"""Makes local copies of the canvas boards that a plain browser can draw: the web font from a local file, the
uploaded pictures from the render folder. For looking at the boards only; nothing here is published."""
import re
import sys

SRC = "/home/claude/rpg-mockups/project/"
BLOBS = {
    "d26f7c34b259ddda9ecdac828c858162": "/home/claude/render/out/battle.png",
    "0e33dd8d40cabfabecdd119350856d82": "/home/claude/render/out/camp.png",
    "0e3d84316a48d2c489950780902f4881": "/home/claude/render/out/levelup.png",
    "4678f299f3d325ca5888745d0f5d4a91": "/home/claude/render/out/camp_lit.png",
    "ab8ec8a64ea97f31ece936e333585bd6": "/home/claude/render/out/levelup2.png",
    "1acc0fa58a23f7dc14138586ee554318": "/home/claude/render/out/hero.png",
    "071adfad3d3ef2cfd73210834fb9cf8e": "/home/claude/render/out/event.png",
    "af1f7fc19446a99d6a61db671b6824b0": "/home/claude/render/out/motion/stage.jpg",
    "77f2fe9778328399cf69fa1781c7417b": "/home/claude/render/out/motion/stage_lit.jpg",
    "b4bc04b9a1facef232fc3c327c135303": "/home/claude/render/out/motion/wave_sheet.png",
    "419851daa6e715e135dc037b641848c9": "/home/claude/rpg-mockups/assets/atlas.png",
}
FONT = "".join(
    "@font-face{font-family:'Rubik';font-weight:%d;src:url('file:///home/claude/rpg-preview/node_modules/@fontsource/rubik/files/rubik-latin-%d-normal.woff2') format('woff2')}" % (w, w)
    for w in (400, 500, 700))
for name in sys.argv[1:]:
    s = open(SRC + name + ".dc.html", encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>', "<style>" + FONT + "</style>", s)
    for k, v in BLOBS.items():
        s = s.replace("/_blob/" + k, "file://" + v)
    s = s.replace('<script src="./support.js"></script>', "")
    open(name + ".html", "w", encoding="utf-8").write(s)
