"""A move's picture as the thing itself: a small model in Hytale's format, painted with the fishing project's craft
(sculpt.py, mat3.py) and rendered, the way the game makes its own item pictures. Where the game has no picture for a
move, this is how ours is made, so it sits beside the game's without looking thin. The same model can fly in the
fight as the move's projectile.

python3 props3.py           out/p3/props.png: each prop cut out, and as a cell's picture on its ground
"""
import math
import os

import numpy as np
from PIL import Image

import blocky as B
import mat3 as M3
import paint3
import sculpt as S
from blocky import Node, q_axis, q_mul

OUT = "/home/claude/render/out/p3/"
P = S.pal(i0="121650", i1="1b3f98", i2="2872cc", i3="3fa2ea", i4="74cdf6", i5="b6ecff", i6="f2fdff")
ICE = ("i0", "i1", "i2", "i3", "i4", "i5")          # white is kept for the glint alone: ice is blue, its light is white


def frost():
    """A Frost Bolt: a long shard of ice with a point, two lesser ones against it, chips breaking off."""
    sc = S.Sculpt(noise_seed=3, noise_amp=0.0, spot=0.16, ao=0.45, ao_range=3.0)
    ice = M3.painted(P, ICE, contrast=1.5, bias=-0.16, values=[M3.plates(size=5.0, bevel=0.30, line=0.16, seed=5)],
                     gloss="i6", gloss_size=(0.12, 0.26), rim="i5", rim_amt=0.5)

    def piece(parent, name, pivot, size, offset=(0, 0, 0), rot=B.QI, p=2.2):
        return sc.rounded(parent, name, pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=ice)

    root = Node("Root")
    lean = q_mul(q_axis("z", -42), q_axis("y", 45))
    main = piece(root, "Shard", (0, 0, 0), (9, 30, 9), offset=(0, 15, 0), rot=lean)
    neck = piece(main, "ShardNeck", (0, 30, 0), (7, 7, 7), offset=(0, 3.5, 0))
    tip = piece(neck, "ShardTip", (0, 7, 0), (5, 6, 5), offset=(0, 3, 0))
    piece(tip, "ShardPoint", (0, 6, 0), (3, 5, 3), offset=(0, 2.5, 0))
    piece(main, "ShardFoot", (0, 0, 0), (7, 6, 7), offset=(0, -3, 0))
    left = piece(root, "Left", (-3, 2, 2), (6, 17, 6), offset=(0, 8.5, 0), rot=q_mul(q_axis("z", -12), q_axis("y", 30)))
    piece(left, "LeftTip", (0, 17, 0), (4, 5, 4), offset=(0, 2.5, 0))
    right = piece(root, "Right", (7, -3, 3), (6, 14, 6), offset=(0, 7, 0), rot=q_mul(q_axis("z", -72), q_axis("y", 40)))
    piece(right, "RightTip", (0, 14, 0), (4, 5, 4), offset=(0, 2.5, 0))
    for k, (x, y, z, n) in enumerate(((-12, 20, 0, 3), (-7, 30, 2, 2), (22, 6, 0, 3), (6, 34, -2, 2), (-14, 8, 3, 2))):
        piece(root, "Chip%d" % k, (x, y, z), (n, n, n), rot=q_mul(q_axis("z", 30 + 20 * k), q_axis("y", 45)))
    sc.glow(main, (0, 16, 0), P["i3"], 8.0, 0.22)
    sc.finalize([root])
    return root


PROPS = {"frost": (frost, "Ice", dict(az=8.0, el=14.0, look=(12, 13, 0), span=52.0))}


def render(name, size=512):
    """A prop cut out on nothing."""
    build, _hue, view = PROPS[name]
    root = build()
    atlas, _w, _h = B.pack_atlas([root], width=128)
    model = B.to_json([root])
    fov = 20.0
    dist = view["span"] / 2 / math.tan(math.radians(fov) / 2)
    a, e = math.radians(view["az"]), math.radians(view["el"])
    look = view["look"]
    eye = (look[0] + dist * math.sin(a) * math.cos(e), look[1] + dist * math.sin(e), look[2] + dist * math.cos(a) * math.cos(e))
    return B.render(B.flatten(model), [atlas], eye, look, size=(size, size), fov=fov, ssaa=3, flat_light=0.97, bloom=0.35, alpha=True)


_DONE = {}


def icon(name, backs):
    """A prop as a cell's picture: on its rayed ground, its shadow under it, its light round it (512 px)."""
    if name not in _DONE:
        _build, hue, _view = PROPS[name]
        n = paint3.N
        im = paint3.backdrop(backs[hue][0], backs[hue][1], seed=7)
        layer = render(name, n)
        im = paint3.cast(im, layer)
        im = paint3.glow(im, layer, tuple(min(255, int(v * 2.0)) for v in backs[hue][1]), 38, 0.7)
        im.alpha_composite(layer)
        _DONE[name] = im
    return _DONE[name]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    import hud3
    sheet = Image.new("RGBA", (len(PROPS) * 700 + 20, 400), (44, 56, 66, 255))
    for i, name in enumerate(PROPS):
        sheet.alpha_composite(render(name, 384), (10 + i * 700, 8))
        sheet.alpha_composite(icon(name, hud3.BACKS).resize((256, 256), Image.LANCZOS), (410 + i * 700, 20))
        sheet.alpha_composite(icon(name, hud3.BACKS).resize((72, 72), Image.LANCZOS), (410 + i * 700, 300))
    sheet.convert("RGB").save(OUT + "props.png")
    print("props", list(PROPS))
