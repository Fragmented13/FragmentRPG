"""What the people of the base hold (Dec 25, 2026): an open book, a ladle, a bowl, a loaf, a flask, a rod with its line, and the straw dummy of the yard, which is a body.

The held things are made as the road people's are (folk3.py: the node they hang from is R-Attachment, a hand's own axes: y up along what stands upright in it, z ahead), 64
units to a block. The dummy is a body of its own, 64 units to a block, its front toward +z.

  python3 base7_hands.py            a sheet to look at: out/p3/base7_hands.png
  python3 base7_hands.py export     Common/Items/FragmentRPG/Base; the dummy's model too
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
from blocky import q_axis, q_mul
from folk3 import Kit, cloth, leather, mat, metal, wood

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
HELD = os.path.join(REPO, "assets", "Common", "Items", "FragmentRPG", "Base")


def ruled(ctx, rgb):
    """Lines of writing on a page."""
    if ctx.face in ("front", "back") and ctx.h > 10:
        for y in range(3, ctx.h - 2, 3):
            n = int(ctx.w * (0.55 + 0.35 * ((y * 7) % 5) / 4))
            rgb[y, 2:max(3, min(ctx.w - 2, n))] = rgb[y, 2:max(3, min(ctx.w - 2, n))] * 0.62
    return rgb


def book():
    """Open, its pages to whoever reads: two boards of red leather, two blocks of pages, one leaf standing up."""
    k = Kit("R-Attachment", 5)
    base = k.add(k.root, (11, 5, 6), (3, 23, 2), leather(-0.05, 3), rot=q_axis("x", -36), p=6.0)
    for s in (-1, 1):
        k.add(base, (s * 1, 0, -0.6), (17, 24, 2), cloth("red", -0.02, 4 + s), offset=(s * 8.6, 0, -0.4), rot=q_axis("y", s * 14), p=5.0)
        k.add(base, (s * 1, 0, -2.4), (15, 21, 3), mat("linen", 1.2, 0.14, dec=[ruled]), offset=(s * 8.0, 0, -0.6), rot=q_axis("y", s * 11), p=6.0)
    k.add(base, (0, 0, -4.2), (13, 20, 1), mat("linen", 1.2, 0.20, dec=[ruled]), offset=(6.5, 0, 0), rot=q_axis("y", 52), p=6.0)
    return k.done()


def ladle():
    k = Kit("R-Attachment", 5)
    k.add(k.root, (0, -10, 0), (3, 42, 3), wood("oak", 0.02, 3), offset=(0, 0, 0), p=6.0)
    k.add(k.root, (0, -32, 3), (10, 6, 11), wood("oak", 0.06, 4), p=5.0)
    k.add(k.root, (0, -28.6, 3), (7, 1, 8), wood("oak", -0.20, 5), p=5.0)
    return k.done()


def bowl():
    """A bowl of soup on the flat of the hand."""
    k = Kit("R-Attachment", 5)
    b = k.add(k.root, (10, 5, 6), (12, 4, 12), wood("oak", -0.02, 3), p=5.0)
    k.add(b, (0, 4, 0), (17, 6, 17), wood("oak", 0.05, 4), p=5.0)
    k.add(b, (0, 7.2, 0), (14, 1, 14), mat("red", 1.2, 0.10), p=4.0)
    k.add(b, (3, 7.8, -2), (4, 1, 3), mat("linen", 1.2, 0.1), p=4.0)
    k.add(b, (-3, 7.8, 3), (3, 1, 3), mat("straw", 1.2, 0.0), p=4.0)
    return k.done()


def bread():
    """A heel of bread."""
    k = Kit("R-Attachment", 5)
    k.add(k.root, (0, 5, 2), (9, 14, 9), mat("straw", 1.2, -0.10), p=4.0)
    k.add(k.root, (0, 12, 2), (7, 2, 7), mat("linen", 1.2, 0.05), p=4.0)
    return k.done()


def flask():
    """A round flask, green in it."""
    k = Kit("R-Attachment", 5)
    g = lambda b, s: mat("moss", 1.5, 0.14 + b, seed=s) if "seed" in mat.__code__.co_varnames else mat("moss", 1.5, 0.14 + b)
    k.add(k.root, (0, 8, 0), (13, 12, 13), g(0.0, 3), p=4.0, glow=True)
    k.add(k.root, (0, 15, 0), (9, 3, 9), g(0.08, 4), p=4.0, glow=True)
    k.add(k.root, (0, 20, 0), (5, 8, 5), mat("linen", 1.2, 0.18), p=4.0)
    k.add(k.root, (0, 25, 0), (6, 3, 6), wood("oak", 0.0, 5), p=5.0)
    return k.done()


def rod():
    """A long rod, its line down from the tip, a red float at its end. It leans as the hand does; the line hangs as if it leant by a little over forty degrees (base_clips.ROD)."""
    k = Kit("R-Attachment", 5)
    k.add(k.root, (0, -6, 0), (4, 22, 4), leather(0.0, 3), p=6.0)
    k.add(k.root, (0, 44, 0), (3, 80, 3), wood("oak", 0.02, 3), p=6.0)
    tip = k.add(k.root, (0, 84, 0), (2, 44, 2), wood("oak", 0.08, 4), offset=(0, 21, 0), rot=q_axis("x", 8), p=6.0)
    line = k.add(tip, (0, 42, 0), (1, 92, 1), mat("linen", 1.0, 0.16), offset=(0, -46, 0), rot=q_axis("x", -54), p=8.0)
    k.add(line, (0, -92, 0), (5, 6, 5), mat("red", 1.3, 0.12), p=4.0)
    k.add(line, (0, -95, 0), (5, 3, 5), mat("linen", 1.2, 0.16), p=4.0)
    return k.done()


def straw(ctx, rgb):
    """Stalks, and a few that stick out."""
    rng = np.random.default_rng(ctx.w * 31 + ctx.h)
    f = 0.86 + 0.26 * rng.random((1, ctx.w))
    return np.clip(rgb * f[..., None], 0, 255)


def face(ctx, rgb):
    """Two crosses for eyes and a stitched mouth."""
    if ctx.face != "front" or ctx.w < 16:
        return rgb
    dark = np.array([58, 34, 30])
    for cx in (int(ctx.w * .28), int(ctx.w * .70)):
        for d in range(-2, 3):
            rgb[int(ctx.h * .42) + d, cx + d] = dark
            rgb[int(ctx.h * .42) + d, cx - d] = dark
    y = int(ctx.h * .72)
    rgb[y, int(ctx.w * .24):int(ctx.w * .78)] = dark
    for x in range(int(ctx.w * .28), int(ctx.w * .78), 4):
        rgb[y - 1:y + 2, x] = dark
    return rgb


def dummy():
    """Straw on a post, tied with rope, a sack for a head, a pot for a helmet, a shield of boards on one arm: as high as a man."""
    k = Kit("Dummy", 7)
    k.add(k.root, (0, 2, 0), (34, 5, 8), wood("oak", -0.05, 3), p=5.0)
    k.add(k.root, (0, 2, 0), (8, 5, 34), wood("oak", -0.02, 4), p=5.0)
    post = k.add(k.root, (0, 4, 0), (7, 40, 7), wood("oak", 0.0, 5), offset=(0, 18, 0), p=5.0, name="Post")
    body_ = k.add(post, (0, 34, 0), (30, 36, 20), mat("straw", 1.2, 0.0, dec=[straw]), offset=(0, 18, 0), p=4.0, name="Body")
    k.add(body_, (0, 6, 0), (32, 4, 22), mat("rope", 1.4, -0.06), p=4.0)
    k.add(body_, (0, 24, 0), (32, 4, 22), mat("rope", 1.4, -0.06), p=4.0)
    k.add(body_, (0, 1, 0), (26, 6, 24), mat("straw", 1.2, 0.10, dec=[straw]), p=4.0)
    k.add(body_, (0, 15, 10.6), (13, 13, 2), mat("red", 1.3, 0.06), p=4.0)
    k.add(body_, (0, 15, 11.4), (5, 5, 2), mat("linen", 1.2, 0.16), p=4.0)
    arm = k.add(body_, (0, 30, 0), (74, 7, 7), wood("oak", 0.02, 6), p=5.0, name="Arms")
    for s in (-1, 1):
        k.add(arm, (s * 36, 0, 0), (12, 12, 12), mat("straw", 1.2, 0.06, dec=[straw]), p=4.0)
    k.add(arm, (28, -2, 8), (24, 28, 3), wood("oak", 0.05, 8), p=4.0)
    k.add(arm, (28, -2, 10), (7, 7, 3), metal("iron", 0.10), p=4.0)
    head = k.add(body_, (0, 37, 0), (24, 23, 23), mat("linen", 1.2, -0.02, dec=[face]), offset=(0, 11, 0), p=4.0, name="Head")
    k.add(head, (0, -1, 0), (20, 4, 19), mat("rope", 1.4, -0.06), p=4.0)
    k.add(head, (0, 22, 0), (27, 7, 26), metal("iron", -0.04), p=3.4)
    k.add(head, (0, 26, 0), (21, 5, 20), metal("iron", 0.04), p=3.4)
    return k.done()


def bark(ctx, rgb):
    """Bark: long furrows."""
    rng = np.random.default_rng(ctx.w * 17 + ctx.h)
    f = 0.80 + 0.34 * rng.random((ctx.h, 1)) if ctx.w > ctx.h else 0.80 + 0.34 * rng.random((1, ctx.w))
    return np.clip(rgb * f[..., None], 0, 255)


def rings(ctx, rgb):
    """The cut end of a trunk."""
    y, x = np.mgrid[0:ctx.h, 0:ctx.w]
    d = np.maximum(abs(x - (ctx.w - 1) / 2), abs(y - (ctx.h - 1) / 2)).astype(int)
    return np.clip(rgb * np.where(d % 3 == 0, 0.80, 1.06)[..., None], 0, 255)


def timber(long, thick, seed):
    """A felled trunk for carrying: it lies along z, its middle where it is held, bark round it and its two ends pale."""
    k = Kit("Trunk", seed)
    k.add(k.root, (0, thick / 2, -(long / 2 - 24) if long > 60 else 0), (thick, thick, long), wood("oak", -0.24, seed, dec=bark), p=5.0)
    for s in (-1, 1):
        z = (-(long / 2 - 24) if long > 60 else 0) + s * (long / 2 + 0.5)
        k.add(k.root, (0, thick / 2, z), (thick - 3, thick - 3, 1), mat("straw", 1.2, 0.02, dec=rings), p=5.0)
    return k.done()


PAGES = 9


def papers():
    """Nine sheets that fly up out of somebody's hands and come down round them."""
    k = Kit("Papers", 9)
    for i in range(PAGES):
        k.add(k.root, (0, 58, 0), (13, 17, 1), mat("linen", 1.2, 0.16, dec=ruled), p=6.0, name="Page%d" % i)
    return k.done()


def flutter():
    """Their clip: up in a burst, then each down its own way, turning over; flat on the ground at the end, and gone."""
    n = 156
    a = B.Anim(n, hold_last=True)
    rng = np.random.default_rng(4)
    for i in range(PAGES):
        an, far, high, w = rng.uniform(0, 6.28), rng.uniform(34, 92), rng.uniform(46, 104), rng.uniform(2.2, 3.6)
        for f in range(0, n + 1, 6):
            u = f / 140.0
            up = min(1, u / 0.16)
            y = high * (1 - (1 - up) ** 2) if u < 0.16 else max(-57, high - (high + 57) * ((u - 0.16) / (0.70 + 0.03 * i)))
            down = y <= -57
            s = min(1, u * 1.5)
            a.pos("Page%d" % i, f, (math.cos(an) * far * s + (0 if down else 9 * math.sin(w * u * 6.28)), y, math.sin(an) * far * s), smooth=True)
            a.rot("Page%d" % i, f, q_mul(q_axis("y", 57 * an), q_axis("x", 90 if down else 70 * math.sin(w * u * 6.28 + i))), smooth=True)
        a.stretch("Page%d" % i, 0, (1, 1, 1), smooth=False)
        a.stretch("Page%d" % i, 146, (1, 1, 1), smooth=False)
        a.stretch("Page%d" % i, n, (0.02, 0.02, 0.02), smooth=False)
    return a.to_json()


ITEMS = {"Book": book, "Ladle": ladle, "Bowl": bowl, "Bread": bread, "Flask": flask, "Rod": rod}


def build(make, piece):
    roots = make()
    atlas, _w, _h = B.pack_atlas(roots, width=128 if piece else 256)
    model = B.to_json(roots)
    if piece:
        for n in model["nodes"]:
            n["shape"]["settings"] = {"isPiece": True}
    a = np.pad(atlas, ((0, -atlas.shape[0] % 32), (0, -atlas.shape[1] % 32), (0, 0)))
    return model, a


def wobble(turns, ms):
    """The dummy's body leans about its foot and swings back: degrees at so many ms."""
    a = B.Anim(int(ms * 60 / 1000), hold_last=True)
    for t, x, z in turns:
        a.rot("Post", int(t * 60 / 1000), q_mul(q_axis("x", x), q_axis("z", z)), smooth=True)
        a.rot("Head", int(t * 60 / 1000), q_axis("x", x * 0.8), smooth=True)
    return a.to_json()


CLIPS = {"Idle": ([(0, 0, 0), (2000, 0, 0)], 2000), "Hurt": ([(0, 0, 0), (70, -20, 3), (260, 13, -2), (450, -8, 1), (640, 4, 0), (820, 0, 0)], 820),
         "HurtHeavy": ([(0, 0, 0), (90, -44, 8), (330, 26, -6), (560, -15, 3), (800, 8, -1), (1040, -3, 0), (1240, 0, 0)], 1240), "Death": ([(0, 0, 0), (160, -60, 6), (420, -88, 4), (560, -80, 4), (700, -88, 4), (1600, -88, 4)], 1600)}


def export():
    os.makedirs(HELD, exist_ok=True)
    for name, make in ITEMS.items():
        model, atlas = build(make, True)
        with open(os.path.join(HELD, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(os.path.join(HELD, name + ".png"), optimize=True)
        print(name, atlas.shape[1], "x", atlas.shape[0])
    import prop3 as P
    model, atlas = build(dummy, False)
    P.write_model("Base_Dummy", "Rpg_Base_Dummy", model, atlas, {k: wobble(*v) for k, v in CLIPS.items()}, "Base_Dummy", {"Min": {"X": -0.35, "Y": 0.0, "Z": -0.35}, "Max": {"X": 0.35, "Y": 1.9, "Z": 0.35}}, loops=("Idle",))
    print("Base_Dummy", atlas.shape[1], "x", atlas.shape[0])
    still = B.Anim(60)
    still.rot("Trunk", 0, B.QI)
    still.rot("Trunk", 60, B.QI)
    for name, make, clips, loops, wide, tall in (("Log", lambda: timber(52, 15, 3), {"Idle": still.to_json()}, ("Idle",), 0.6, 0.4), ("Trunk", lambda: timber(176, 21, 4), {"Idle": still.to_json()}, ("Idle",), 1.6, 0.5), ("Papers", papers, {"Play": flutter()}, (), 1.6, 2.6)):
        model, atlas = build(make, False)
        P.write_model("Base_" + name, "Rpg_Base_" + name, model, atlas, clips, "Base_" + name, {"Min": {"X": -wide, "Y": 0.0, "Z": -wide}, "Max": {"X": wide, "Y": tall, "Z": wide}}, loops=loops)
        print("Base_" + name, atlas.shape[1], "x", atlas.shape[0])


def look(size=300):
    from PIL import ImageDraw
    all_ = dict(ITEMS, Dummy=dummy, Log=lambda: timber(52, 15, 3), Trunk=lambda: timber(176, 21, 4), Papers=papers)
    sheet = Image.new("RGBA", (size * len(all_), size + 18), (96, 134, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, (name, make) in enumerate(all_.items()):
        model, atlas = build(make, False)
        faces = B.flatten(model)
        v = np.concatenate([f["verts"] for f in faces])
        lo, hi = v.min(0), v.max(0)
        at, far = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) * 2.5
        a, e = math.radians(200 if name == "Book" else 24), math.radians(18)
        eye = (at[0] + far * math.sin(a) * math.cos(e), at[1] + far * math.sin(e), at[2] + far * math.cos(a) * math.cos(e))
        im = B.render(faces, [atlas], eye, tuple(at), size=(size, size), fov=25, ssaa=2, flat_light=0.97, alpha=True)
        sheet.alpha_composite(im.convert("RGBA"), (i * size, 0))
        d.text((i * size + 6, size + 2), "%s %dx%d" % (name, atlas.shape[1], atlas.shape[0]), fill=(255, 255, 255, 255))
    out = os.environ.get("BASE7_OUT") or os.path.join(REPO, "out", "p3", "base7_hands.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    export() if sys.argv[1:] == ["export"] else look()
