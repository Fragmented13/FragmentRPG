"""The road's keeper as a portrait (Dec 22, 2026), for the lines he says (world/Speech): a grey hood, a grey beard, and two
eyes like lamps. He is made by the craft of the band's ten (faces5.py: a bust of boxes, built and painted here; nothing of
Hytale's), so that he belongs to the same world, on a ground of his own: dusk, with a lamp somewhere to the side.

    python3 tally5.py              writes Keeper.png and Keeper@2x.png into the captions' folder (tools/speech_ui.py places them)
    python3 tally5.py look <out>   large, and at the sizes the screen shows him
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

import faces5 as F
import mat3 as M3
import sculpt as S
from blocky import q_axis, q_mul
from bust3 import folds, mottle, ragged

HERE = os.path.dirname(os.path.abspath(__file__))
SAY = os.path.join(HERE, "..", "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Say", "Art")
N = F.N

F.P.update(S.pal(**{
    **F.ramp("ash", "0a0b14", "171a28", "2a3044", "434c64", "667189", "97a2b4"),
    **F.ramp("frost", "20222f", "3c4050", "666b7a", "959aa6", "bfc3ca", "e6e7e8"),
    **F.ramp("dusk", "0a0710", "150e1a", "281a24", "402a32", "5c3c40", "7c5450"),
    **F.ramp("lamp", "b4560a", "f2a21e", "ffd75a"),
    **dict(lampcore="fff6c8", lamprim="ffb52e"),
}))


def tally(w):
    b = F.Bust(w)
    coat = b.cloth("ash", None, -0.10)
    b.body(coat, b.cloth("ash", None, -0.16), wide=42)
    b.beard(drop=13, high=9, rag=6)
    hood = lambda bias, seed: b.mat("ash", 1.75, bias - 0.24, [folds(4.2, 0.15, seed), mottle(6.0, 0.05, seed)])
    # the hood: a roof, two walls and a back, and before them a thick lip that throws its shade over the brow
    b.add(b.head, (0, 32, -2), (43, 9, 40), hood(-0.22, 3), offset=(0, 4, 0), rot=q_axis("x", 3), p=3.0)
    b.add(b.head, (0, 40, -6), (32, 8, 30), hood(-0.26, 6), offset=(0, 3, 0), rot=q_axis("x", 9), p=2.8)
    b.add(b.head, (0, 45, -15), (17, 9, 19), hood(-0.24, 7), offset=(0, 1, -3), rot=q_axis("x", 38), p=2.8)
    for sx in (1, -1):
        b.add(b.head, (sx * 20.5, 36, -3), (6, 46, 36), hood(-0.02, 4 + sx), offset=(0, -21, 0), rot=q_axis("z", sx * 3), p=3.4)
        b.add(b.head, (sx * 19.8, 34, 17), (8, 44, 7), hood(0.05, 9 + sx), offset=(0, -20, 0), rot=q_axis("z", sx * 5), p=2.8)
    b.add(b.head, (0, 34, 18), (41, 7.5, 9), hood(-0.04, 12), offset=(0, 1, 0), rot=q_axis("x", 12), p=2.8)
    b.add(b.head, (0, 34, -20), (40, 44, 5), hood(-0.05, 14), offset=(0, -20, 0), p=3.4)
    for sx in (1, -1):                                                          # brows like a shelf, the eyes lit under them
        b.add(b.head, (sx * 7.4, 22.4, 16.2), (11.5, 3.8, 3.2), ragged(b.mat("frost", 1.4, 0.0), depth=2, seed=40 + sx, width=(2, 3)), offset=(0, 0, 0.6), rot=q_axis("z", sx * -11), p=2.8, cast=True)
        b.add(b.head, (sx * 7.0, 15.4, 15.9), (8.8, 8.2, 1.6), M3.painted(F.P, ("lamp0", "lamp1", "lamp1", "lamp2"), contrast=1.1), p=2.6, cast=False, glow=True)
        b.add(b.head, (sx * 7.0, 15.8, 16.9), (4.0, 3.8, 1.0), M3.painted(F.P, ("lamp2", "lampcore", "lampcore", "lampcore"), contrast=1.0, bias=0.2), p=2.6, cast=False, glow=True)
    clasp = b.add(b.chest, (0, 17, 12), (8, 8, 3), b.mat("gold", 1.45, 0.0), offset=(0, 1, 1), rot=q_axis("z", 45), p=6.0)
    b.add(clasp, (0, 0, 1.6), (3.4, 3.4, 1.2), M3.painted(F.P, ("lamp1", "lamp2", "lampcore", "lampcore"), contrast=1.2), p=2.6, cast=False, glow=True)
    return b


F.PEOPLE["Tally"] = dict(make=tally, cls="Healer", skin="dusk", hair="frost", eyes="nut", mouth="calm", blush=False, hairlight=-0.05, span=58, up=42.5, aside=1.0, brows=1)


DUSK = ((34, 30, 52), (112, 92, 104))                          # the ground: the last light behind a hill


def picture():
    import brush3
    import paint3
    g = brush3.slab(DUSK[0], DUSK[1], seed=21, focus=(0.30, 0.40), cells=8, kind="burst", reach=0.80, rays=7, lift=1.10)
    im = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA").resize((N, N), Image.LANCZOS)
    layer = F.cut_out("Tally")
    im = paint3.glow(im, layer, (255, 196, 96), 40, 0.42)
    im = paint3.cast(im, layer, dark=0.5)
    edge = Image.new("RGBA", (N, N), (12, 9, 12, 0))
    edge.putalpha(layer.getchannel("A").filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(edge)
    im.alpha_composite(layer)
    # the eyes light the brow and the beard a little
    a = np.asarray(layer).astype(float)
    hot = (a[..., 0] > 225) & (a[..., 1] > 140) & (a[..., 2] < 215) & (a[..., 3] > 200)
    hot[int(N * 0.72):] = False
    m = Image.fromarray((hot * 255).astype(np.uint8), "L")
    for r, k in ((7, 0.40), (24, 0.42)):
        lay = Image.new("RGBA", (N, N), (255, 190, 70, 0))
        lay.putalpha(m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * 1.6) * k)))
        im = Image.alpha_composite(im, lay)
    im.paste(layer.convert("RGB"), (0, 0), m)
    return im


if __name__ == "__main__":
    im = picture()
    if sys.argv[1:2] == ["look"]:
        out = Image.new("RGB", (N + 330, N + 20), (54, 70, 58))
        out.paste(im.convert("RGB"), (10, 10))
        y = 10
        for s in (256, 128, 84):
            out.paste(im.resize((s, s), Image.LANCZOS).convert("RGB"), (N + 24, y))
            y += s + 12
        out.save(sys.argv[2])
    else:
        os.makedirs(SAY, exist_ok=True)
        for s, n in ((128, "Keeper.png"), (256, "Keeper@2x.png")):
            im.resize((s, s), Image.LANCZOS).convert("RGB").save(os.path.join(SAY, n), optimize=True)
        print("wrote", os.path.normpath(SAY))
