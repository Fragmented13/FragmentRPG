"""Builds the battle-in-motion board from its template: packs the cut-outs into one atlas, writes the atlas rules and
the stage constants into the template, and puts in the uploaded pictures' addresses once they exist (assets/blobs.json)."""
import json
import os
import numpy as np
from PIL import Image

SRC = "/home/claude/render/out/motion/"
HERE = "/home/claude/rpg-mockups/"
meta = json.load(open(SRC + "meta.json"))
ORDER = sorted([k for k in meta["units"] if "R" in meta["units"][k]], key=lambda k: -meta["units"][k]["D"])   # far to near
sprites = []                       # (css class, file)
for k in ORDER + ["you_cast"]:
    sprites.append(("u-" + k.replace("_", ""), "u_" + k))
for k in ("boar", "wolf", "goblin"):
    sprites.append(("l-" + k, "u_" + k + "_lit"))
for k in ORDER:
    sprites.append(("s-" + k, "s_" + k))
MARKS = ["ring_boar", "ring_you", "ring_bear", "mark_kira", "mark_boar", "mark_wolf", "mark_goblin"]
for k in MARKS:
    sprites.append(("m-" + k.replace("_", ""), k))
ims = [(c, Image.open(SRC + f + ".png").convert("RGBA")) for c, f in sprites]
AW = 1024
x = y = rowh = 0
pos = {}
for c, im in sorted(ims, key=lambda t: -t[1].size[1]):
    w, h = im.size
    if x + w + 2 > AW:
        x, y, rowh = 0, y + rowh + 2, 0
    pos[c] = (x, y)
    x += w + 2
    rowh = max(rowh, h)
AH = y + rowh
atlas = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
for c, im in ims:
    atlas.paste(im, pos[c])
atlas.save(HERE + "assets/atlas.png")
css = "\n".join(".%s{background-position:-%dpx -%dpx}" % (c, pos[c][0], pos[c][1]) for c, _ in ims)
css += "\n.l-you,.l-youcast,.l-kira,.l-bear,.l-owl{background-image:none}"

# where the staff's light sits in the cast pose: the middle of the bright top of that cut-out
cast = np.asarray(Image.open(SRC + "u_you_cast.png").convert("RGBA")).astype(np.float32) / 255
cb = meta["units"]["you_cast"]["box"]
top = cast[:34]
m = (top[..., 3] > 0.5) & (top[..., 0] > 0.85) & (top[..., 1] > 0.7) & (top[..., 2] < 0.6)
ys, xs = np.where(m)
orb = [int(round(cb[0] + xs.mean())), int(round(cb[1] + ys.mean()))]

box = {k.replace("_", ""): meta["units"][k]["box"] for k in meta["units"]}
sh = {k: meta["units"][k]["shadow"] for k in ORDER}
mark = {k.replace("_", ""): meta["marks"][k] for k in MARKS}
wave = dict(box=meta["wave"]["box"], cols=meta["wave"]["cols"], n=meta["wave"]["n"])
const = "const ORDER = %s, BOX = %s, SH = %s, MARK = %s, WAVE = %s, ORB = %s;" % tuple(json.dumps(v) for v in (ORDER, box, sh, mark, wave, orb))

t = open(HERE + "BattleMotion.tpl.html", encoding="utf-8").read()
t = t.replace("/*ATLAS_CSS*/", css).replace("/*CONST*/", const)
bp = HERE + "assets/blobs.json"
blobs = json.load(open(bp)) if os.path.exists(bp) else {}
for key in ("STAGE", "LIT", "WAVE", "ATLAS"):
    if key in blobs:
        t = t.replace("@@%s@@" % key, blobs[key])
open(HERE + "project/BattleMotion.dc.html", "w", encoding="utf-8").write(t)
print("atlas", atlas.size, "orb", orb, "order", ORDER, "bytes", len(t))
