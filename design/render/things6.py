"""What a won fight leaves (Dec 25, 2026): fifteen weapons, sixteen charms, six bottles and eight relics as things one wants to pick up, the three chests
they come out of, the lights they stand in, what a chest holds for the base, and the picture of each thing for the interface.

    python3 things6.py look [id,... | weapon | charm | bottle | relic] [out.png]       each large, from its other side, and small as it is shown
    python3 things6.py pictures [id,... | kind | all] [out.png] [great]                the interface's pictures, side by side
    python3 things6.py film Chest_Iron,Thing_Light_Relic out.png                       a chest or a light in its moments
    python3 things6.py band [out.png]                                                  the band with each of the fifteen weapons in hand, a charm beside them
    python3 things6.py export                                                          the pack's files, the kit's pictures (Got_), rpg/treasure.json; then tools/hands_rpg.py for the items

A thing is drawn once and used three times: it floats over the chest (Rpg_Thing_<Name>, turning about its own middle), it is worn or held (a charm hangs beside its
hero, a weapon is an item in the hand), and its picture is drawn from the model itself. A weapon stands as gear6's do: the hand at the origin, up the shaft +y, its
broad side in the y-z plane, so that the clips of its kind (Mace, Spear, Daggers ...) move it right. Anything else looks toward +z and has its middle at the origin.
Found again, a weapon or a charm becomes its great version: the same model in a richer paint (gilded), a rim of gold round its picture.
64 texels to a block, as the bodies have. Nothing here is the game's: names, shapes and paints are ours.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import blocky as B
import blowkit6 as W6
import gear6 as E6
import prop3 as P3
import moments6 as M                                                             # (it brings its paints: horn, obs, bile, brute, helm, rose, brass)
import sculpt as S
import fx_draw as D
from blocky import Node, Shape, q_axis, q_mul
from gear6 import P, cloth, cracks, edged, feathered, fuller, glows, heart, inlay, keys, leather, mat, metal, mid, mottle, notched, rgb, rusty, six, studs, wood, wound
from moments6 import eyeball, hexes

TAU = 2 * math.pi
VOID, HOT, SUN = W6.VOID, W6.HOT, M.SUN
P.update(S.pal(**{
    **six("glas", "12405e", "2a7ba6", "62b8dc", "a6e0f2", "dcf6fc", "ffffff"),   # glass
    **six("mirr", "1c2a4a", "44628e", "86a6cc", "c0d8ee", "ecf6ff", "ffffff"),   # a mirror
    **six("porc", "34436e", "6f86b8", "aebedb", "dfe8f2", "f8fafa", "ffffff"),   # porcelain
    **six("wax", "6e4a34", "ae8658", "dcbc88", "f4e2b6", "fdf6dc", "ffffff"),    # a candle
    **six("clay", "2e120e", "64281a", "a04a28", "cc7242", "e8a06c", "fcd6a6"),   # fired clay
    **six("stone", "171c22", "343d46", "59656c", "838f92", "b0b9b4", "dde2d6"),  # the giant's stone
    **six("fogg", "33424a", "5e747c", "93a8ac", "c4d2d2", "e6eeec", "ffffff"),   # fog in a bottle
    **six("lila", "2c1a4a", "5a3a86", "9470be", "c4a6e2", "e8d8f6", "ffffff"),   # lilac crystal
    **six("vine", "141a10", "2a3a1a", "47602a", "6d8a3a", "9cb85a", "d2e29a"),   # a thorn's green wood
    **six("wool", "14181e", "2a313a", "454f5a", "66727c", "8f9ba2", "c0cacc"),   # grey wool
    **six("bste", "0c1830", "223e64", "426a94", "7aa2c2", "bcd6e6", "ffffff"),   # blued steel
    **six("jade", "06241e", "0f4c3c", "1f7e5c", "48b482", "96e0b0", "e4ffe8"),   # jade
    **six("page", "6a5238", "a08660", "cdb68a", "eadcb4", "faf2d8", "ffffff"),   # a book's leaves
    **six("noir", "040309", "0d0a16", "1b1628", "352c4c", "63558c", "b4a6dc"),  # black silk, violet where it shines
    **six("basalt", "0a080c", "18141a", "2a252c", "443c44", "675c62", "9a8e90"),  # a stone that lay in fire
    **six("skin", "10261a", "24502c", "427a3c", "6fa24e", "a4c874", "daeab0"),   # a goblin's
}))


# ------------------------------------------------------------------------------------------------ building
def kit(seed, root="Root"):
    """A thing being built; everything of it hangs from the joint Turn, at its middle (a weapon: at the hand)."""
    k = E6.Kit(root, seed)
    k.t = k.joint(k.root, (0, 0, 0), name="Turn")
    return k


def upright(k, at, size, m, rot=B.QI, p=4.0, on=None, off=(0, 0, 0)):
    """The same block twice, the second turned by 45 degrees about y: what is round from above."""
    a = k.add(on or k.t, at, size, m(0) if callable(m) and getattr(m, "many", False) else m, off, rot, p, False)
    s = 1.0 if size[0] == size[2] else 0.92
    b = k.add(on or k.t, (at[0], at[1] - 0.35, at[2]), (int(round(size[0] * 0.93 * s)), max(1, size[1] - 1), int(round(size[2] * 0.93))), m, off, q_mul(rot, q_axis("y", 45)), p, False)
    return a, b


def torus(k, r, n, wide, deep, m, at=(0, 0, 0), on=None, a0=0.0, a1=360.0, flat=False, tilt=B.QI, lit=False, ends=0.0):
    """A ring of straight pieces: standing in the x-y plane (it is looked through along z), or lying (flat). m(i): each one's paint."""
    j = k.joint(on or k.t, at, tilt)
    step = (a1 - a0) / n
    long_ = int(round(2 * (r + wide / 2.0) * math.tan(math.radians(abs(step)) / 2))) + 1
    for i in range(n):
        a = a0 + (i + 0.5) * step
        w = max(2, int(round(wide * (1 - ends * (abs(i - (n - 1) / 2.0) / max(1, (n - 1) / 2.0)) ** 2))))
        size = (w, long_, deep - i % 2) if not flat else (w, deep - i % 2, long_)
        rot = q_axis("z", a) if not flat else q_axis("y", -a)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = (r * c, r * s, 0) if not flat else (r * c, 0, r * s)
        (k.lit if lit else k.add)(j, p, size, m(i), rot=rot)
    return j


def curve(k, pts, sizes, m, on=None, deep=None, more=3):
    """Blocks along a bent line in the x-y plane: pts, the corners of it; sizes, how thick each piece is."""
    out = []
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        w = sizes[i]
        d = deep[i] if deep else w
        n = math.hypot(x1 - x0, y1 - y0)
        a = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90
        out.append(k.add(on or k.t, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0), (w, int(round(n)) + more, d - i % 2), m(i), rot=q_axis("z", a), p=5.0, cast=False))
    return out


def bent(k, pts, sizes, m, on=None, more=3):
    """The same with corners anywhere in space: pts (x, y, z)."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = float(np.linalg.norm(d))
        yaw = math.degrees(math.atan2(d[0], d[2]))
        pitch = math.degrees(math.acos(max(-1, min(1, d[1] / n))))
        k.add(on or k.t, tuple((a + b) / 2), (sizes[i], int(round(n)) + more, sizes[i] - i % 2), m(i), rot=q_mul(q_axis("y", yaw), q_axis("x", pitch)), p=5.0, cast=False)


def gem(k, at, w, h, ramp, on=None, lo=0.34, hi=0.92, rot=B.QI, name=None):
    """A cut stone that shines: two blocks, one on its corner."""
    j = k.joint(on or k.t, at, rot, name=name)
    f = glows(ramp, heart(lo, hi, 0.62 * max(w, h)))
    k.lit(j, (0, 0, 0), (w, h, w), f, rot=q_axis("y", 45))
    k.lit(j, (0, 0, 0), (int(w * 0.72), h + max(4, int(w * 0.55)), int(w * 0.72)), f, rot=q_axis("y", 45))
    return j


def fire(k, at, w, h, ramp=None, on=None, name=None):
    """A flame in blocks, seen from every side: a body, a heart, a tip that leans."""
    ramp = ramp or D.HOT
    j = k.joint(on or k.t, at, name=name)
    k.lit(j, (0, h * 0.30, 0), (w, int(h * 0.56), w), glows(ramp, lambda p: 0.62 - 0.30 * p[..., 1] / h), rot=q_axis("y", 45))
    k.lit(j, (0, h * 0.24, 0), (int(w * 0.62), int(h * 0.44), int(w * 1.28)), glows(ramp, lambda p: 0.82 - 0.40 * p[..., 1] / h), rot=q_axis("y", 12))
    k.lit(j, (w * 0.10, h * 0.66, 0), (max(2, int(w * 0.56)), int(h * 0.36), max(2, int(w * 0.56))), glows(ramp, lambda p: 0.40 - 0.35 * p[..., 1] / h), rot=q_mul(q_axis("z", -9), q_axis("y", 45)))
    k.lit(j, (w * 0.20, h * 0.88, 0), (max(2, int(w * 0.28)), int(h * 0.22), max(2, int(w * 0.28))), glows(ramp, lambda p: 0.24), rot=q_axis("z", -14))
    return j


def spark(k, at, r, ramp=None, on=None, rays=4, wide=3, rot=0.0):
    """A star of light: rays across its middle in the x-y plane, one through it, a pale heart."""
    ramp = ramp or D.LIGHT
    j = k.joint(on or k.t, at, q_axis("z", rot))
    for i in range(rays):
        n = r * 2 if i % 2 == 0 else int(r * 1.15)
        k.lit(j, (0, 0, 0.3 * i), (wide - i % 2, n, wide), glows(ramp, lambda p, n=n: 0.98 - 0.95 * np.abs(p[..., 1]) / n), rot=q_axis("z", 180.0 * i / rays))
    k.lit(j, (0, 0, 0), (wide + 3, wide + 3, wide + 3), glows(ramp, lambda p: 0.96), rot=q_axis("z", 45))
    k.lit(j, (0, 0, 0), (wide - 1, wide - 1, r * 2 - 2), glows(ramp, lambda p: 0.98 - 0.045 * np.abs(p[..., 2])))
    return j


def on_front(sign, key, faces=("front",)):
    """A small drawing on a block's front, texel for texel: sign, rows of letters; key, what each letter is (a colour of the palette, or an rgb)."""
    h, w = len(sign), len(sign[0])

    def f(ctx, c):
        if ctx.face not in faces:
            return c
        y0, x0 = (ctx.h - h) // 2, (ctx.w - w) // 2
        for i, row in enumerate(sign):
            for j, ch in enumerate(row):
                if ch != "." and 0 <= y0 + i < ctx.h and 0 <= x0 + j < ctx.w:
                    v = key[ch]
                    c[y0 + i, x0 + j] = P[v] if isinstance(v, str) else v
        return c
    return f


def glassy(ramp, level=0.72, seed=1, dark=0.0, over=None):
    """A bottle's side: what is in it shines, darker toward its foot and its edges, a pale line where it ends, air over it, and a long light down its left. over(img, side): more on it."""
    ramp = [np.array(c, float) for c in rgb(ramp)] if isinstance(ramp[0], str) else [np.array(c, float) for c in ramp]

    def make(size, _seed=1, **_how):
        def paint(side, w, h, frame=None):
            i, j = np.mgrid[0:h, 0:w].astype(float)
            u, v = (j + 0.5) / w, (i + 0.5) / h                                  # v: 0 at its upper edge
            edge = np.minimum(u, 1 - u)
            n = W6.noise(j, i, 3.4, seed + len(side))
            t = 0.60 - 0.26 * v - 0.42 * np.clip(0.20 - edge, 0, 1) / 0.20 * 0.5 + 0.14 * (n - 0.5) - dark
            t = t + {"front": 0.04, "right": -0.08, "left": 0.02, "back": -0.10, "top": 0.16, "bottom": -0.25}[side]
            air = v < 1 - level
            img = np.zeros((h, w, 4), float)
            k_ = np.clip(np.round(t * 12) / 12, 0.02, 0.98) * (len(ramp) - 1)
            lo = np.minimum(k_.astype(int), len(ramp) - 2)
            R = np.array(ramp)
            img[..., :3] = R[lo] + (R[lo + 1] - R[lo]) * (k_ - lo)[..., None]
            if side not in ("top", "bottom"):
                pale = img[..., :3] * 0.40 + (R[3] * 0.55 + np.array((190, 208, 216.0)) * 0.45) * 0.52
                img[..., :3] = np.where(air[..., None], pale, img[..., :3])
                line = np.abs(i - (1 - level) * h) < 0.9
                img[..., :3] = np.where((line & (level < 0.99))[..., None], R[-2], img[..., :3])
                shine = (np.abs(u - 0.20) < max(0.05, 1.0 / w)) & (v > 0.10) & (v < 0.74)
                img[..., :3] = np.where(shine[..., None], img[..., :3] * 0.25 + 255 * 0.75, img[..., :3])
                dot = (np.abs(u - 0.33) < 0.9 / w) & (np.abs(v - 0.80) < 1.2 / h)
                img[..., :3] = np.where(dot[..., None], 250.0, img[..., :3])
                bub = W6.noise(j * 1.7, i * 1.7, 2.0, seed + 40) > 0.80
                img[..., :3] = np.where((bub & ~air)[..., None], img[..., :3] * 0.6 + R[-2] * 0.4, img[..., :3])
            img[0, :, :3] = img[0, :, :3] * 0.6 + 255 * 0.4
            img[-1, :, :3] *= 0.62
            if over is not None:
                img = over(img, side)
            img[..., 3] = 255
            return np.clip(np.round(img), 0, 255).astype(np.uint8)
        return paint
    return make


def cork(b=0.0, s=3):
    return mat("oak", 1.2, 0.10 + b, [mottle(2.4, 0.16, s)])


def gilded(model, atlas):
    """The great version's paint for the same model: every larger block edged in gold, its colours deeper, what shines in it brighter."""
    pic = atlas.copy().astype(np.float32)
    done = np.zeros(pic.shape[:2], bool)
    gold = [P["gold%d" % i] for i in range(6)]

    def walk(n):
        q = n["shape"]
        if q["type"] == "box":
            z = q["settings"]["size"]
            side = {"front": (z["x"], z["y"]), "back": (z["x"], z["y"]), "left": (z["z"], z["y"]), "right": (z["z"], z["y"]), "top": (z["x"], z["z"]), "bottom": (z["x"], z["z"])}
            for f, lay in q["textureLayout"].items():
                w, h = (int(v) for v in side[f])
                x, y = int(lay["offset"]["x"]), int(lay["offset"]["y"])
                if done[y:y + h, x:x + w].all():
                    continue
                done[y:y + h, x:x + w] = True
                c = pic[y:y + h, x:x + w, :3]
                if q.get("shadingMode") == "fullbright":
                    c[:] = np.clip(c * 1.10 + 10, 0, 255)
                    continue
                g = c.mean(-1, keepdims=True)
                c[:] = np.clip(g + (c - g) * 1.22, 0, 255)
                if min(w, h) < 7:
                    continue
                lum = float(c.mean()) / 255
                up, low = (gold[4], gold[2]) if lum > 0.36 else (gold[3], gold[1])                 # a lit side has a lit edge
                c[0], c[:, 0], c[-1], c[:, -1] = up, up * 0.92, low, low
                if min(w, h) >= 12:                                                                # and a thin line inside it
                    c[2, 2:-2] = c[2, 2:-2] * 0.45 + up * 0.55
                    c[2:-2, 2] = c[2:-2, 2] * 0.45 + up * 0.50
                    c[-3, 2:-2] = c[-3, 2:-2] * 0.45 + low * 0.55
                    c[2:-2, -3] = c[2:-2, -3] * 0.45 + low * 0.55
        for k in n.get("children", []):
            walk(k)
    for r in model["nodes"]:
        walk(r)
    pic[..., 3] = atlas[..., 3]
    return np.clip(np.round(pic), 0, 255).astype(np.uint8)


def corners_of(model):
    """Where the corners of all its blocks lie, in texels, as it rests."""
    got = []

    def walk(n, at, rot):
        p = np.array([n["position"][c] for c in "xyz"], float)
        at = at + M.q_rot_(rot, p)
        rot = q_mul(rot, tuple(n["orientation"][c] for c in ("w", "x", "y", "z")))
        s = n["shape"]
        o = np.array([s["offset"][c] for c in "xyz"], float)
        if s["type"] != "none":
            z = s["settings"]["size"]
            h = np.array([z["x"], z["y"], z.get("z", 0)], float) / 2 * np.array([abs(s["stretch"][c]) for c in "xyz"])
            for c in np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).T.reshape(-1, 3):
                got.append(at + M.q_rot_(rot, o + c * h))
        for k in n.get("children", []):
            walk(k, at + M.q_rot_(rot, o), rot)
    for r in model["nodes"]:
        walk(r, np.zeros(3), (1.0, 0.0, 0.0, 0.0))
    return np.array(got)


def box_of(model):
    c = corners_of(model)
    return c.min(0), c.max(0)


# ------------------------------------------------------------------------------------------------ the charms
def long_candle():
    """Long Candle: a crooked white candle longer than an arm, wax down its sides, in a brass dish with a ring to hold it by. It has not gone out yet."""
    k = kit(3)
    br = lambda b=0.0, s=4: metal("brass", -0.12 + b, s)
    upright(k, (0, -35, 0), (34, 5, 34), br(0.0, 3))
    upright(k, (0, -31, 0), (25, 5, 25), br(-0.10, 4))
    torus(k, 7, 7, 5, 6, lambda i: br(0.06, i), at=(22, -31, 0), a0=-150, a1=150)
    upright(k, (0, -26, 0), (18, 8, 18), br(0.05, 5))

    def warm(ctx, c):                                                              # its own light in the wax under the flame
        t = np.clip((ctx.P[..., 1] - 2) / 24.0, 0, 1)[..., None] ** 1.4
        return c * (1 - 0.62 * t) + np.array((255, 176, 74.0)) * 0.62 * t
    wx = lambda b, s: mat("wax", 1.45, -0.14 + b, [mottle(5.0, 0.12, s)], [warm])
    for i, (x, y, h, w, lean) in enumerate(((0, -17, 16, 16, 4), (-1.4, -4, 16, 14, -8), (0.9, 9, 15, 14, 9), (0.2, 20, 11, 12, -5))):
        k.add(k.t, (x, y, 0), (w, h, w), wx(0.04 * i, 3 + i), rot=q_mul(q_axis("z", lean), q_axis("y", 11 * i)), p=5.0)
    for i, (x, y, z, h) in enumerate(((7, 13, 3, 20), (-7, 6, 4, 25), (2, 16, 7.4, 14), (-3, 10, -7.4, 20))):
        k.add(k.t, (x, y, z), (5, h, 5), wx(0.18, 9 + i), p=3.0)
        k.add(k.t, (x, y - h / 2.0, z), (7, 7, 7), wx(0.12, 14 + i), p=3.0)
    k.add(k.t, (0, 27, 0), (3, 6, 3), mat("black", 1.2, 0.0))
    fire(k, (0, 26, 0), 13, 29, name="Flame")
    return k


def black_ribbon():
    """Black Ribbon: a great bow of black silk, full and soft, a small violet stone where it is tied; its two tails hang and are cut like a swallow's."""
    k = kit(5)

    def silk(b, part, hems=()):
        """Its folds run on from piece to piece: out of the knot in a loop, down its length in a tail. No block shows an edge of its own."""
        def fold(ctx, v):
            x, y, z = ctx.P[..., 0], ctx.P[..., 1], ctx.P[..., 2]
            if part == "loop":
                r, a = np.hypot(x, y - 1), np.arctan2(y - 1, np.abs(x) + 4)
                w = np.sin(a * 11 + 0.5 * np.sin(r * 0.16)) * np.clip(r / 16.0, 0.3, 1)
                sheen = np.exp(-((r - 27 - 3 * np.sin(a * 5)) / 6.0) ** 2)
                return v + 0.13 * w + 0.27 * sheen - 0.16 * np.clip((13 - r) / 9.0, 0, 1) - 0.10 * (np.abs(z) < 2)
            if part == "tail":
                q = mid(ctx)[..., 0]
                return v + 0.17 * np.sin(q * 1.05 + 0.10 * y) + 0.16 * np.sin(y * 0.22 + x * 0.1)
            return v + 0.12 * np.sin(y * 0.9 + 0.4 * np.sin(x * 0.5))

        def hem(ctx, c):
            q = mid(ctx)
            for axis, side in hems:
                c = np.where((np.abs(q[..., axis] - side * (ctx.mass.half[axis] - 1.4)) < 0.8)[..., None] & (ctx.face in ("front", "back")), P["silver2"] * 0.5 + P["noir5"] * 0.5, c)
            return c
        return E6.M3.painted(P, keys("noir"), contrast=1.50, bias=b - 0.30, values=[fold, mottle(7.0, 0.05, 3)], decorate=[hem])
    for s in (-1, 1):
        for i, (x, y, w, h, d) in enumerate(((8, 1.5, 8, 12, 14), (14, 3, 8, 19, 18), (21, 4.4, 9, 26, 21), (29, 5, 9, 30, 21), (36, 4.4, 7, 28, 17), (41, 3.4, 5, 21, 11))):       # a loop: gathered at the knot, full further out, round at its end
            k.add(k.t, (s * x, y, 0), (w, h, d - i % 2), silk(0.02, "loop", [(0, s)] if i == 5 else ()), rot=q_axis("z", s * (10 - 4 * i)), p=6.0, cast=False)
        for i, (x, y, w, h, a) in enumerate(((6, -13, 11, 15, 16), (10.5, -25, 13, 15, 24), (14.5, -37, 14, 14, 12))):                                                       # a tail
            k.add(k.t, (s * x, y, 3 + 1.2 * i), (w, h, 4), silk(0.06 - 0.03 * i, "tail", [(0, 1), (0, -1)]), rot=q_axis("z", s * a), p=6.0, cast=False)
        for q in (-1, 1):
            k.add(k.t, (s * 16 + q * 4.0, -47 + (q * s) * 0.8, 6.2), (7, 9 - 2 * (q * s > 0), 4), silk(0.02, "tail", [(0, q)]), rot=q_axis("z", s * 8 + q * 10), p=6.0, cast=False)
    k.add(k.t, (0, 1.5, 0), (13, 17, 23), silk(0.10, "knot"), p=4.0)
    k.add(k.t, (0, 1.5, 0), (10, 20, 20), silk(0.02, "knot"), p=4.0)
    k.add(k.t, (0, 1.5, 12), (9, 9, 3), metal("silver", 0.0, 5), rot=q_axis("z", 45), p=3.0)
    k.lit(k.t, (0, 1.5, 13.4), (6, 6, 3), glows(hexes(VOID), heart(0.44, 0.90, 5)), rot=q_axis("z", 45))
    return k


def red_cord():
    """Red Cord: a ring of thick red cord, long enough for two wrists, tied with a golden bead; its two ends hang and end in a tassel each."""
    k = kit(7)
    c = lambda i: wound("crim", 3, 0.02 + 0.03 * (i % 2), 3 + i)
    g = lambda b, s: metal("gold", b, s)
    torus(k, 23, 16, 9, 10, c, at=(0, 13, 0))
    torus(k, 23, 16, 4, 12, lambda i: mat("crim", 1.5, -0.24, [mottle(3.0, 0.1, i)]), at=(0, 13, 0))
    for s in (-1, 1):
        for y in (13 + 21 * 0.5,):
            k.add(k.t, (s * 19.8, y, 0), (13, 8, 14), g(0.02, 5 + s), rot=q_axis("z", s * -60), p=4.0)
        curve(k, [(s * 3, -13), (s * 7, -22)], (8,), lambda i: c(i + 4))
        k.add(k.t, (s * 7.6, -24, 0), (13, 7, 13), g(0.02, 4 + s), p=3.0)
        for i, (x, z) in enumerate(((-4, 3), (0, -4), (4, 3), (0, 1))):
            k.add(k.t, (s * 9 + x, -37 + i % 2, z), (6, 21, 6), mat("crim", 1.5, -0.04 + 0.05 * (i % 2), [E6.grain(1.2, 0.20, i)]), rot=q_axis("z", s * 5 + x), p=5.0)
    k.add(k.t, (0, -10, 0), (17, 17, 17), g(0.0, 9), rot=q_axis("z", 45), p=3.0)
    k.add(k.t, (0, -10, 8), (11, 11, 6), g(0.16, 8), rot=q_axis("z", 45), p=3.0)
    gem(k, (0, -10, 11), 7, 7, ["#3a0412", "#7a0c22", "#c01c34", "#f2545c", "#ffa8a0", "#ffe6e0"], rot=q_axis("x", 90))
    return k


def dancing_shoes():
    """Dancing Shoes: a pair of red shoes with golden heels, a bell at each curled toe; one stands on its point and the other is already in the air."""
    k = kit(9)
    g = lambda b, s: metal("gold", -0.04 + b, s)
    for n, (at, rot) in enumerate((((-6, -16, 9), q_mul(q_axis("z", 0), q_axis("y", 78))), ((4, 13, -6), q_mul(q_axis("z", 24), q_axis("y", 84))))):
        j = k.joint(k.t, at, rot, name="Shoe%d" % n)
        r = lambda b, s, dec=(): mat("crim", 1.6, -0.02 + b, [mottle(6.0, 0.08, s)], dec)
        k.add(j, (0, -8, 6), (15, 3, 34), mat("hide", 1.3, -0.20), p=6.0)
        k.add(j, (0, -2, 10), (15, 10, 26), r(0.04, 3 + n), p=4.0)
        k.add(j, (0, 1, -11), (14, 17, 17), r(-0.04, 5 + n), p=4.0)
        k.add(j, (0, 9.4, -10), (10, 2, 13), mat("coal", 1.2, -0.30), p=5.0)
        k.add(j, (0, 10, -19), (14, 7, 3), r(0.14, 6), p=4.0)
        k.add(j, (0, -13, -13), (9, 10, 9), g(0.02, 6 + n), p=4.0)
        k.add(j, (0, -18, -13), (7, 3, 7), g(-0.10, 7 + n), p=4.0)
        k.add(j, (0, 2, 24), (10, 10, 9), r(0.08, 7), rot=q_axis("x", -34), p=4.0)
        k.add(j, (0, 10, 27), (8, 11, 7), r(0.12, 8), rot=q_axis("x", 18), p=4.0)
        k.add(j, (0, 17, 23), (6, 8, 6), r(0.14, 9), rot=q_axis("x", 58), p=4.0)
        k.add(j, (0, 18, 17), (9, 9, 9), g(0.10, 9), rot=q_axis("x", 45), p=3.0)
        k.add(j, (0, 5, 2), (17, 9, 6), g(0.0, 10), rot=q_axis("x", 14), p=4.0)
        k.add(j, (0, 6, 3), (18, 5, 3), g(0.20, 11), rot=q_axis("x", 14), p=4.0)
    for x, y, r in ((-26, 10, 6), (31, -12, 5)):
        spark(k, (x, y, 4), r, rays=2, wide=2)
    return k


def grey_cloak():
    """Grey Cloak: a cloak of grey wool with its hood up, and nobody in it but two eyes. A green leaf holds it shut."""
    k = kit(11)

    def hems(ctx, c):                                                              # a woven border along the lower edge
        if ctx.face in ("top", "bottom"):
            return c
        y = mid(ctx)[..., 1] + ctx.mass.half[1]
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        c = np.where(((y > 2) & (y < 9))[..., None], P["leaf1"] * E6.shade_of(ctx) if hasattr(E6, "shade_of") else c * np.array((0.62, 0.84, 0.70)), c)
        return np.where((((y > 4) & (y < 7)) & ((j + i) % 6 < 3))[..., None], P["silver3"], c)
    c = lambda b, s, dec=(): mat("wool", 1.55, 0.02 + b, [E6.folds(4.2, 0.24, s), mottle(4.0, 0.14, s), mottle(1.6, 0.08, s + 5)], dec)
    dk = mat("black", 1.2, -0.44)
    k.add(k.t, (0, 33, -3), (26, 8, 24), c(0.10, 3), rot=q_axis("x", 6), p=4.0)
    k.add(k.t, (0, 39, -10), (15, 7, 13), c(0.08, 4), rot=q_axis("x", 24), p=4.0)
    for s in (-1, 1):
        k.add(k.t, (s * 13, 21, 0), (6, 25, 25), c(0.06, 5 + s), rot=q_mul(q_axis("z", s * -5), q_axis("y", s * 6)), p=5.0)
        k.add(k.t, (s * 16, 5, 1), (22, 12, 25), c(0.05, 7 + s), rot=q_axis("z", s * -20), p=4.0)
        k.add(k.t, (s * 14, -20, 10), (19, 44, 4), c(-0.02, 9 + s, [hems]), rot=q_mul(q_axis("z", s * 6), q_axis("y", s * 22)), p=5.0)
        k.add(k.t, (s * 25, -20, -3), (4, 44, 24), c(-0.08, 11 + s, [hems]), rot=q_axis("z", s * 7), p=5.0)
    k.add(k.t, (0, 20, -13), (26, 28, 5), c(-0.08, 15), p=5.0)
    k.add(k.t, (0, -17, -14), (48, 48, 5), c(-0.10, 16), rot=q_axis("x", 4), p=5.0)
    k.add(k.t, (0, 21, 1), (21, 22, 12), dk, p=5.0)
    k.add(k.t, (0, -12, 3), (26, 40, 8), dk, p=5.0)
    for s in (-1, 1):
        k.lit(k.t, (s * 4.6, 20, 7.4), (5, 3, 1), glows(D.MINT, lambda p: 0.74), rot=q_axis("z", s * 10))
    for a in (-56, 0, 56):
        j = k.joint(k.t, (0, 3, 15), q_axis("z", a + 180))
        k.add(j, (0, 7, 0), (8, 14, 3), mat("leaf", 1.6, 0.06, [mottle(3.0, 0.10, a)]), p=3.0)
    k.add(k.t, (0, 4, 16), (8, 8, 5), metal("gold", 0.08, 4), rot=q_axis("z", 45), p=3.0)
    return k


def glass_ring():
    """Glass Ring: a ring of blue glass, and on it a stone cut so sharp that it hurts to look at. A crack goes through it."""
    k = kit(13)
    def crack(ctx, c):
        q = mid(ctx)
        m = np.abs(q[..., 0] * 0.6 + q[..., 1] - 2 * np.sin(q[..., 0])) < 0.7
        return np.where(m[..., None], P["glas0"], c)
    gl = lambda i: mat("glas", 1.6, 0.10 + 0.06 * (i % 2), [mottle(3.0, 0.16, i)], [crack] if i in (2, 8) else ())
    torus(k, 18, 14, 8, 10, gl, at=(0, -9, 0))
    torus(k, 18, 14, 3, 12, lambda i: mat("glas", 1.4, 0.34, [mottle(3.0, 0.10, i)]), at=(0, -9, 0))
    sv = lambda b, s: metal("silver", b, s)
    k.add(k.t, (0, 10, 0), (20, 6, 14), sv(0.05, 4), p=4.0)
    for s in (-1, 1):
        k.add(k.t, (s * 11, 15, 0), (4, 13, 8), sv(0.10, 5 + s), rot=q_axis("z", s * -14), p=3.0)
    ic = D.ICE if hasattr(D, "ICE") else ["#0f2a6a", "#1c5ab4", "#3a9ae8", "#7cd2fa", "#c4f0ff", "#ffffff", "#ffffff"]
    j = k.joint(k.t, (0, 24, 0), name="Stone")
    k.lit(j, (0, 0, 0), (20, 14, 14), glows(ic, lambda p: 0.62 + 0.02 * p[..., 1] - 0.022 * np.abs(p[..., 0])), rot=q_axis("z", 45))
    k.lit(j, (0, 1, 0), (14, 16, 18), glows(ic, lambda p: 0.80 + 0.012 * p[..., 1] - 0.03 * np.abs(p[..., 0])), rot=q_axis("z", 45))
    k.lit(j, (0, 1, 0), (8, 8, 21), glows(ic, lambda p: 0.98), rot=q_axis("z", 45))
    spark(k, (11, 33, 6), 8, ["#1c5ab4", "#3a9ae8", "#7cd2fa", "#c4f0ff", "#ffffff"], rays=2, wide=2)
    return k


def short_wick():
    """Short Wick: three red sticks tied together, and hardly any wick left. It burns."""
    k = kit(15)
    band = lambda ctx, c: np.where(((np.abs(np.abs(mid(ctx)[..., 1]) - 11) < 2.2))[..., None], P["gold3"] * E6.shade_of(ctx), c)
    for i, (x, z, a) in enumerate(((-9, 0, 4), (9, 0, -4), (0, 6, 0))):
        j = k.joint(k.t, (x, -9, z), q_axis("z", a))
        k.add(j, (0, 0, 0), (15, 38, 15), mat("crim", 1.6, 0.06, [mottle(5.0, 0.07, 3 + i)], [band]), p=4.0)
        k.add(j, (0, 0, 0), (14, 37, 14), mat("crim", 1.6, 0.0, [mottle(5.0, 0.07, 6 + i)], [band]), rot=q_axis("y", 45), p=4.0)
        k.add(j, (0, 19.5, 0), (11, 3, 11), mat("cord", 1.3, 0.12), p=4.0)
        k.add(j, (0, 23, 0), (3, 9, 3), wound("cord", 2, 0.0), p=4.0)
    for y in (-14, -5):
        k.add(k.t, (0, y, 1), (38, 5, 25), wound("cord", 3, 0.06, y + 30), p=5.0)
    k.add(k.t, (0, -10, 14), (10, 10, 6), wound("cord", 2, 0.14, 5), rot=q_axis("z", 45), p=3.0)
    curve(k, [(-8, 14), (0, 20), (8, 14)], (4, 4), lambda i: wound("cord", 2, 0.05, i))
    k.add(k.t, (1, 23, 0), (4, 8, 4), wound("cord", 2, 0.08), rot=q_axis("z", -12), p=4.0)
    spark(k, (2, 31, 1), 15, D.HOT, rays=4, wide=4, rot=8)
    return k


def horn_of(k, pts, sizes, m, rim=None, dark=True, on=None, deep=None):
    """A horn along a bent line, from its mouthpiece to its mouth: the last corner is where it is open."""
    curve(k, pts, sizes, m, on=on, deep=deep, more=5)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90
    j = k.joint(on or k.t, (x1, y1, 0), q_axis("z", a))
    w = sizes[-1]
    if rim is not None:
        k.add(j, (0, 0, 0), (w + 7, 7, w + 7), rim(4), p=4.0)
        k.add(j, (0, -0.4, 0), (w + 5, 6, w + 5), rim(5), rot=q_axis("y", 45), p=4.0)
    if dark:
        k.add(j, (0, 4, 0), (w - 1, 1, w - 1), mat("coal", 1.2, -0.36), p=4.0)
    return j


def war_horn():
    """War Horn: a white horn as long as a forearm, bound with brass, on a red strap. Whoever blows it is seen by everybody."""
    k = kit(17)
    pts = [(-34, 16), (-27, 3), (-16, -8), (-2, -13), (12, -9), (22, 3), (27, 17)]
    m = lambda i: mat("horn", 1.45, 0.22 - 0.05 * i if i < 3 else 0.10 + 0.02 * i, [mottle(6.0, 0.08, i), E6.grain(2.6, 0.07, i)])
    br = lambda s: metal("gold", 0.08, s)
    horn_of(k, pts, (7, 10, 13, 17, 21, 25), m, br)
    k.add(k.t, (-35.4, 19, 0), (10, 6, 10), br(3), rot=q_axis("z", 24), p=3.0)
    for i in (2, 4):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        w = (7, 10, 13, 17, 21, 25)[i] + 4
        k.add(k.t, (x0, y0, 0), (w, 6, w), br(5 + i), rot=q_axis("z", math.degrees(math.atan2(y1 - pts[i - 1][1], x1 - pts[i - 1][0])) - 90), p=4.0)
    st = lambda i: mat("crim", 1.5, 0.04, [E6.grain(1.6, 0.10, i)])
    curve(k, [(-16, -6), (-12, 12), (0, 23), (11, 14), (13, -4)], (5, 5, 5, 5), st, deep=(3, 3, 3, 3))
    for i, (x, h) in enumerate(((-18, 15), (-14, 12))):
        k.add(k.t, (x, -20 - h / 3.0, 3 - 5 * i), (6, h, 2), st(i), rot=q_axis("z", -8 + 14 * i), p=4.0)
    return k


def empty_cup():
    """Empty Cup: a goblet of gold with four red stones and nothing in it at all. A star stands over it, waiting."""
    k = kit(19)
    g = lambda b, s, dec=(): metal("gold", b, s, dec)
    t = k.joint(k.t, (0, -4, 0), q_axis("z", -9))
    upright(k, (0, -32, 0), (26, 5, 26), g(0.0, 3), on=t)
    upright(k, (0, -28, 0), (17, 5, 17), g(0.08, 4), on=t)
    k.add(t, (0, -20, 0), (7, 14, 7), g(-0.04, 5), p=4.0)
    upright(k, (0, -17, 0), (13, 7, 13), g(0.12, 6), on=t)
    upright(k, (0, -8, 0), (20, 7, 20), g(-0.02, 7), on=t)
    upright(k, (0, 5, 0), (30, 21, 30), g(0.02, 8), on=t)
    upright(k, (0, 17, 0), (35, 5, 35), g(0.12, 9), on=t)
    k.add(t, (0, 20, 0), (27, 1, 27), mat("coal", 1.2, -0.36), p=5.0)
    k.add(t, (0, 20.2, 0), (25, 1, 25), mat("coal", 1.2, -0.38), rot=q_axis("y", 45), p=5.0)
    for i in range(4):
        j = k.joint(t, (0, 5, 0), q_axis("y", 90 * i))
        k.add(j, (0, 0, 15), (13, 13, 3), g(0.18, 10 + i), rot=q_axis("z", 45), p=3.0)
        k.lit(j, (0, 0, 16.5), (8, 8, 4), glows(["#3a0412", "#7a0c22", "#c01c34", "#f2545c", "#ffa8a0", "#ffe6e0"], heart(0.40, 0.92, 7)), rot=q_axis("z", 45))
    spark(k, (4, 32, 0), 12, D.LIGHT, rays=4, wide=3)
    return k


def red_tooth():
    """Red Tooth: a fang as long as a hand, red from its point upward, in a cap of silver on a cord with two beads."""
    k = kit(21)

    def blood(i):
        def f(ctx, c):
            y = ctx.P[..., 1] + 2.6 * np.sin(ctx.P[..., 0] * 1.1) + 2.0 * np.sin(ctx.P[..., 2] * 1.7 + 1)
            t = np.clip((6 - y) / 13.0, 0, 1)[..., None]
            red = np.where((y < -24)[..., None], P["crim1"], P["crim2"])
            c = c * (1 - 0.92 * t) + red * 1.12 * 0.92 * t * (0.72 + 0.28 * c.mean(-1, keepdims=True) / 200.0)
            return np.where(((np.abs(y - 7) < 0.9) & (t[..., 0] < 0.02))[..., None], c * 0.7, c)
        return f
    pts = [(-8, 20), (-9, 6), (-6, -8), (1, -21), (11, -31), (21, -36)]
    curve(k, pts, (24, 23, 20, 14, 8), lambda i: mat("horn", 1.45, 0.06, [mottle(6.0, 0.09, i), E6.grain(2.4, 0.08, i)], [blood(i)]), deep=(20, 19, 16, 12, 7), more=5)
    sv = lambda b, s: metal("silver", -0.08 + b, s)
    k.add(k.t, (-8, 20, 0), (29, 10, 25), sv(0.02, 4), p=4.0)
    k.add(k.t, (-8, 26, 0), (21, 5, 18), sv(0.10, 5), p=4.0)
    for x in (-18, -8, 2):
        k.add(k.t, (x, 14, 12), (7, 10, 4), sv(0.12, 7 + x), rot=q_axis("z", 45), p=3.0)
    torus(k, 5, 6, 4, 5, lambda i: sv(0.10, i), at=(-8, 31, 0))
    le = lambda i: mat("hide", 1.5, -0.10, [E6.grain(1.6, 0.12, i)])
    curve(k, [(-10, 33), (-22, 38), (-31, 48)], (5, 5), le)
    curve(k, [(-6, 33), (8, 38), (16, 48)], (5, 5), le)
    for x, y, m in ((-20, 37, mat("crim", 1.5, -0.10)), (5, 37, mat("crim", 1.5, -0.10))):
        k.add(k.t, (x, y, 0), (9, 9, 9), m, rot=q_axis("z", 45), p=3.0)
    return k


def ember_ring():
    """Ember Ring: a broad ring of black iron with a coal in its claws. It is still alight."""
    k = kit(23)
    bk = lambda i: metal("black", 0.10 + 0.05 * (i % 2), i, [cracks("ember", 3 + i, 6.0, 0.10)])
    torus(k, 18, 10, 11, 14, bk, at=(0, -9, 0))
    for s in (-1, 1):
        for z in (-6, 6):
            k.add(k.t, (s * 11, 15, z), (6, 17, 6), metal("black", 0.22, 5 + z), rot=q_mul(q_axis("z", s * -16), q_axis("x", z)), p=3.0)
    k.add(k.t, (0, 10, 0), (24, 6, 19), metal("black", 0.16, 6), p=4.0)
    f = glows(D.HOT, heart(0.34, 0.96, 13))
    j = k.joint(k.t, (0, 21, 0), name="Coal")
    k.lit(j, (0, 0, 0), (17, 15, 15), f, rot=q_axis("y", 20))
    k.lit(j, (0, 1, 0), (13, 17, 18), f, rot=q_axis("y", 62))
    fire(k, (-1, 27, 0), 9, 20)
    fire(k, (7, 25, 2), 6, 12)
    fire(k, (-8, 25, -2), 6, 13)
    return k


def thorn_collar():
    """Thorn Collar: a broad collar of thorn wood, long spikes all round its outside with red points, shut in front with an old iron lock."""
    k = kit(25)
    tilt = q_axis("x", 30)

    def weave(ctx, c):                                                             # three withies plaited
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        a = (i + j) % 8 < 1.5
        b_ = (i - j) % 8 < 1.5
        c = np.where((a | b_)[..., None], c * 0.55, c)
        return np.where((((i + j) % 8 >= 6.5) & ~b_)[..., None], c + (255 - c) * 0.18, c)
    v = lambda i: mat("vine", 1.5, -0.04 + 0.06 * (i % 2), [mottle(4.0, 0.12, i)], [weave])
    j = k.joint(k.t, (0, 4, 0), tilt, name="Ring")
    torus(k, 25, 12, 8, 18, v, on=j, flat=True)
    torus(k, 26, 12, 10, 5, lambda i: mat("bark", 1.5, 0.02, [mottle(3.0, 0.12, i)]), at=(0, 9, 0), on=j, flat=True)
    for i in range(9):
        a = -90 + (i - 4) * 36.0
        if i == 4:
            continue
        q = k.joint(j, (0, (4, -4)[i % 2], 0), q_mul(q_axis("y", a), q_axis("z", 8 - 16 * (i % 2))))
        for r, n, w, m in ((34, 14, 10, mat("horn", 1.4, -0.10, [mottle(3.0, 0.1, i)])), (44, 11, 6, mat("crim", 1.5, 0.00))):
            k.add(q, (r, 0, 0), (n, w, w), m, rot=q_axis("x", 45), p=4.0, cast=False)
    ir = lambda b, s: metal("iron", b, s, [rusty(s, 0.30)])
    k.add(j, (0, -4, 32), (19, 17, 9), ir(0.10, 4), p=4.0)
    torus(k, 6, 5, 4, 5, lambda i: ir(0.18, i), at=(0, 6, 32), on=j, a0=0, a1=180)
    k.add(j, (0, -4, 36.8), (4, 8, 1), mat("coal", 1.2, -0.36), p=4.0)
    return k


CLOVER = [".....gg.gg.....", "....gGGgGGg....", "....gGGGGGg....", ".ggg.gGGGg.ggg.", "gGGGg.gGg.gGGGg", "gGGGGg.g.gGGGGg", ".gGGGGgGgGGGGg.", "..ggGGGGGGGgg..", ".gGGGGgGgGGGGg.", "gGGGGg.g.gGGGGg", "gGGGg.gGg.gGGGg", ".ggg.gGGGgsggg.",
          "....gGGGGGgss..", "....gGGgGGg.ss.", ".....gg.gg...s."]


def lucky_coin():
    """Lucky Coin: an old coin as broad as a hand with a clover of green enamel on it. It always comes back."""
    k = kit(27)
    g = lambda b, s, dec=(): metal("gold", b, s, dec)
    for i in range(4):
        k.add(k.t, (0, 0, 0), (54, 22, 8 + 0.0 + (i % 2)), g(-0.10, 3), rot=q_axis("z", 45 * i), p=8.0, cast=False)
    torus(k, 27, 16, 7, 12, lambda i: g(0.12 + 0.05 * (i % 2), i))
    c = {"g": "leaf1", "G": "leaf3", "s": "leaf2"}
    face = np.zeros((30, 30, 4), np.uint8)
    for y, row in enumerate(CLOVER):
        for x, ch in enumerate(row):
            if ch != ".":
                face[2 * y:2 * y + 2, 2 * x:2 * x + 2, :3] = P[c[ch]] if not (ch == "G" and (x + y) % 5 == 0) else P["leaf4"]
                face[2 * y:2 * y + 2, 2 * x:2 * x + 2, 3] = 255
    for z, turn in ((6.4, 0), (-6.4, 180)):
        n = Node("", pivot=(0, 0, z), rot=q_axis("y", turn), shape=Shape("quad", (30, 30), shading="fullbright", double_sided=False, transparent=True, painter=lambda f, w, h, frame=None: face))
        k.t.add(n)
        k.keep(n, None)
    spark(k, (17, 19, 8), 9, rays=2, wide=2)
    return k


def iron_boots():
    """Iron Boots: a pair of boots of plate, as heavy as they look: a cap over the toes, rivets, a spike at the heel."""
    k = kit(29)
    ir = lambda b, s, dec=(): metal("iron", 0.04 + b, s, dec)
    bolt = lambda ctx, c: np.where(((np.abs(np.abs(mid(ctx)[..., 0]) - 5) < 1.1) & (np.abs(np.abs(mid(ctx)[..., 1]) - 6) < 1.1))[..., None] & (ctx.face in ("front", "back")), P["gold4"], c)
    for n, (at, a) in enumerate((((-13, 0, 3), 8), ((13, 0, -5), -14))):
        j = k.joint(k.t, at, q_axis("y", a))
        k.add(j, (0, -27, 5), (18, 5, 35), metal("black", 0.10, 3), p=5.0)
        k.add(j, (0, -20, 4), (17, 12, 30), ir(-0.06, 4 + n), p=4.0)
        k.add(j, (0, -19, 16), (19, 13, 13), ir(0.14, 5 + n), p=3.4)
        k.add(j, (0, -13, 9), (17, 6, 8), ir(0.06, 6 + n), rot=q_axis("x", 20), p=4.0)
        k.add(j, (0, 2, -4), (18, 30, 18), ir(0.0, 7 + n, [bolt]), p=4.0)
        k.add(j, (0, 1, -4), (16, 29, 20), ir(-0.04, 8 + n), p=4.0)
        k.add(j, (0, 17, -4), (22, 7, 22), ir(0.12, 9 + n), p=4.0)
        k.add(j, (0, 21, -4), (14, 1, 14), mat("coal", 1.2, -0.36), p=4.0)
        k.add(j, (0, 14, 7), (13, 15, 5), ir(0.20, 10 + n), rot=q_mul(q_axis("x", -10), q_axis("z", 45)), p=3.0)
        for y in (-9, 4):
            k.add(j, (0, y, -4), (20, 4, 21), leather(0.02, 5 + y), p=5.0)
            k.add(j, (0, y, 7), (7, 6, 3), metal("gold", 0.10, 6), p=3.0)
        k.add(j, (0, -22, -16), (6, 6, 10), ir(0.10, 12), rot=q_axis("x", 45), p=3.0)
    return k


def mirror_shard():
    """Mirror Shard: a long splinter of a mirror, its foot wrapped in a strip of leather. What it shows is a little behind."""
    k = kit(31)
    ice = [np.array(c, float) for c in rgb(["#0c1634", "#1a3468", "#2f5f9e", "#5e96c8", "#a2cce2", "#e4f4fa"])]

    def glass(x0, y0, edge=1):                                                      # a painted sky, and the light across it, going on from piece to piece
        def make(size, _seed=1, **_how):
            def paint(side, w, h, frame=None):
                i, j = np.mgrid[0:h, 0:w].astype(float)
                x, y = x0 + (j + 0.5 - w / 2) * (1 if side == "front" else -1), y0 - (i + 0.5 - h / 2)
                t = 0.22 + 0.007 * (y + 20) + 0.14 * (W6.noise(x + 60, y + 60, 9.0, 4) - 0.5)
                d = (x * 0.9 + y * 0.52) % 31
                t = np.where((np.abs(d - 9) < 4.0), t + 0.34, np.where(np.abs(d - 17) < 1.4, t + 0.28, t))
                rim = np.minimum(np.minimum(j, w - 1 - j), np.minimum(i, h - 1 - i))
                t = np.where(rim < edge, 0.92, t)
                if side not in ("front", "back"):
                    t = {"left": 0.72, "right": 0.38, "top": 0.95, "bottom": 0.25}[side] * np.ones_like(t)
                q = np.clip(np.round(t * 11) / 11, 0, 0.98) * 5
                lo = q.astype(int)
                R = np.array(ice)
                img = np.zeros((h, w, 4), np.uint8)
                img[..., :3] = np.round(R[lo] + (R[np.minimum(lo + 1, 5)] - R[lo]) * (q - lo)[..., None])
                img[..., 3] = 255
                return img
            return paint
        return make
    for i, (x, y, w, h, a, z) in enumerate(((0, -7, 26, 30, 0, 0), (2, 12, 22, 26, 7, 0.4), (5, 28, 15, 22, 13, 0.2), (9, 41, 8, 16, 19, 0), (-11, 5, 12, 28, -13, -0.4), (12, -8, 10, 24, 16, -0.6))):
        k.lit(k.t, (x, y, z), (w, h, 5 - i % 2), glass(x, y), rot=q_axis("z", -a))
    for i, y in enumerate((-22, -29, -36)):
        k.add(k.t, (0.6 * (i - 1), y, 0), (25 - 4 * i, 9, 12 - i), leather(0.06 * (i % 2), 4 + i), rot=q_axis("z", 6 - 5 * i), p=4.0)
    k.add(k.t, (-12, -36, 5), (6, 21, 2), leather(0.08, 9), rot=q_axis("z", -16), p=4.0)
    for x, y, w, h, a in ((-23, 25, 9, 14, 24), (25, 20, 8, 12, -30), (-21, -6, 7, 9, -12)):
        k.lit(k.t, (x, y, 4), (w, h, 4), glass(x, y), rot=q_axis("z", a))
    spark(k, (10, 32, 5), 9, ["#44628e", "#86a6cc", "#c0d8ee", "#ffffff"], rays=2, wide=2)
    return k


def rice_bowl():
    """Rice Bowl: a bowl of white porcelain with blue waves round it, heaped with rice, two red sticks in it. It is still warm."""
    k = kit(33)

    def waves_(ctx, c):
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        y = ctx.h * 0.52 + 2.4 * np.sin(j * TAU / 9.0)
        c = np.where((np.abs(i - y) < 1.1)[..., None], P["navy3"], c)
        return np.where((np.abs(i - y - 4) < 0.8)[..., None], P["navy4"], c)
    po = lambda b, s, dec=(): mat("porc", 1.40, -0.12 + b, [mottle(7.0, 0.04, s)], dec)
    upright(k, (0, -22, 0), (20, 5, 20), po(-0.08, 3))
    upright(k, (0, -16, 0), (30, 8, 30), po(-0.02, 4))
    upright(k, (0, -5, 0), (42, 16, 42), po(0.04, 5, [waves_]))
    upright(k, (0, 4, 0), (47, 4, 47), mat("navy", 1.4, 0.06))
    grain_ = lambda s: mat("page", 1.35, 0.06, [mottle(1.9, 0.40, s), mottle(5.0, 0.08, s + 4)])
    upright(k, (0, 7, 0), (40, 7, 40), grain_(3))
    upright(k, (0, 12, 0), (31, 8, 31), grain_(4))
    upright(k, (0, 17, 0), (20, 6, 20), grain_(5))
    for s in (-1, 1):
        k.add(k.t, (s * 4 + 5, 25, 2 * s), (4, 44, 4), mat("crim", 1.5, 0.10), rot=q_mul(q_axis("z", -24 - 7 * s), q_axis("x", 6 * s)), p=5.0)
        k.add(k.t, (s * 4 + 5 + (0.41 + 0.10 * s) * 20, 25 + 18, 2 * s + 2 * s), (5, 6, 5), metal("gold", 0.10, 4), rot=q_mul(q_axis("z", -24 - 7 * s), q_axis("x", 6 * s)), p=4.0)
    return k


CHARMS = {"Long Candle": long_candle, "Black Ribbon": black_ribbon, "Red Cord": red_cord, "Dancing Shoes": dancing_shoes, "Grey Cloak": grey_cloak, "Glass Ring": glass_ring, "Short Wick": short_wick,
          "War Horn": war_horn, "Empty Cup": empty_cup, "Red Tooth": red_tooth, "Ember Ring": ember_ring, "Thorn Collar": thorn_collar, "Lucky Coin": lucky_coin, "Iron Boots": iron_boots,
          "Mirror Shard": mirror_shard, "Rice Bowl": rice_bowl}


# ------------------------------------------------------------------------------------------------ the bottles
def sign_over(sign, col, y=0.5, big=1, edge=None, sides=("front", "back")):
    """A sign painted on a bottle, texel for texel: over for glassy()."""
    n, m = len(sign), len(sign[0])

    def over(img, side):
        if side not in sides:
            return img
        h, w = img.shape[:2]
        y0, x0 = int(round(h * y - n * big / 2.0)), int(round((w - m * big) / 2.0))
        for ring in (1, 0) if edge is not None else (0,):
            for i in range(n):
                for j in range(m):
                    if sign[i][j] == ".":
                        continue
                    a, b, c, d = y0 + i * big - ring, y0 + (i + 1) * big + ring, x0 + j * big - ring, x0 + (j + 1) * big + ring
                    img[max(0, a):max(0, b), max(0, c):max(0, d), :3] = edge if ring else (col if sign[i][j] == "x" else [min(255, v * 0.72) for v in col])
        return img
    return over


HEART = [".xx.xx.", "xxxxxxx", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xxx..", "...x..."]
STAR = ["...x...", "...x...", ".xxxxx.", "xxxxxxx", ".xxxxx.", "...x...", "...x..."]
RED_GLASS = ["#30040f", "#74091f", "#bf1a2e", "#ee4a40", "#ff9c80", "#ffe6d4"]
BLUE_GLASS = ["#0a1440", "#1a3694", "#2c6ce0", "#4cb0fa", "#a4e4ff", "#ecfcff"]


def red_bottle():
    """Red Bottle: a round flask with a neck of clear glass, a white heart on its belly, gold at its throat; what is in it is as red as a rose."""
    k = kit(41)
    g = glassy(RED_GLASS, 0.78, 3, over=sign_over(HEART, (255, 236, 226), 0.56, 2, (120, 8, 30)))
    p = glassy(RED_GLASS, 0.78, 5)
    k.lit(k.t, (0, -10, 0), (32, 34, 40), g)
    k.lit(k.t, (0, -10, 0), (40, 34, 32), p)
    k.lit(k.t, (0, -10.4, 0), (33, 40, 33), p)
    k.lit(k.t, (0, -30, 0), (24, 4, 24), glassy(RED_GLASS, 1.0, 6, dark=0.2))
    clear = glassy(["#4a1426", "#8a4450", "#b87a80", "#d8a8a8", "#ecd0cc", "#fff4f0"], 0.0, 7)
    k.lit(k.t, (0, 13, 0), (18, 8, 18), clear)
    k.lit(k.t, (0, 21, 0), (13, 12, 13), clear)
    gd = lambda b, s: metal("gold", b, s)
    k.add(k.t, (0, 17, 0), (18, 4, 18), gd(0.0, 4), p=4.0)
    k.add(k.t, (0, 17.2, 0), (17, 3, 17), gd(0.06, 5), rot=q_axis("y", 45), p=4.0)
    k.add(k.t, (0, 27, 0), (17, 4, 17), gd(0.08, 6), p=4.0)
    k.add(k.t, (0, 32, 0), (11, 9, 11), cork(0.0), rot=q_axis("y", 8), p=4.0)
    for s, (x, y) in enumerate(((13, 16), (17, 9))):
        k.add(k.t, (x, y, 5), (5, 12, 3), mat("crim", 1.5, 0.08), rot=q_axis("z", 30 + 10 * s), p=4.0)
    return k


def blue_bottle():
    """Blue Bottle: a tall narrow flask with silver at its foot and its shoulders, a white star in what is in it; a cut blue stone shuts it."""
    k = kit(43)
    sv = lambda b, s: metal("silver", -0.10 + b, s)
    upright(k, (0, -38, 0), (32, 6, 32), sv(-0.04, 3))
    g = glassy(BLUE_GLASS, 0.86, 3, over=sign_over(STAR, (255, 255, 255), 0.55, 2, (20, 62, 180)))
    k.lit(k.t, (0, -15, 0), (26, 42, 30), g)
    k.lit(k.t, (0, -15, 0), (30, 42, 26), glassy(BLUE_GLASS, 0.86, 5))
    k.lit(k.t, (0, -15.4, 0), (20, 41, 20), glassy(BLUE_GLASS, 0.86, 6), rot=q_axis("y", 45))
    for a in range(4):                                                                     # four ribs of silver from its foot to its shoulders
        q = k.joint(k.t, (0, 0, 0), q_axis("y", 45 + 90 * a))
        k.add(q, (0, -16, 20.4), (5, 44, 4), sv(0.06, 5 + a), p=4.0)
        k.add(q, (0, 8, 16), (5, 5, 12), sv(0.12, 9 + a), rot=q_axis("x", 38), p=4.0)
    clear = glassy(["#1c2e66", "#40649e", "#7098c4", "#a0c4de", "#cce4f0", "#f4fcff"], 0.0, 9)
    k.lit(k.t, (0, 11, 0), (21, 9, 21), clear)
    k.lit(k.t, (0, 11, 0), (20, 8, 20), clear, rot=q_axis("y", 45))
    k.lit(k.t, (0, 22, 0), (12, 15, 12), clear)
    k.add(k.t, (0, 17, 0), (17, 4, 17), sv(0.06, 7), p=4.0)
    k.add(k.t, (0, 29, 0), (17, 4, 17), sv(0.10, 8), p=4.0)
    gem(k, (0, 39, 0), 15, 15, BLUE_GLASS, lo=0.40, hi=0.86)
    return k


def firepot():
    """Firepot: a clay pot stuffed with pitch, a rag burning in its mouth; fire shows through its cracks already."""
    k = kit(45)
    c = lambda b, s: mat("clay", 1.55, -0.06 + b, [mottle(5.0, 0.12, s), mottle(2.0, 0.07, s + 6)], [cracks("ember", s, 11.0, 0.05)])
    upright(k, (0, -29, 0), (26, 6, 26), c(-0.10, 3))
    upright(k, (0, -13, 0), (44, 28, 44), c(0.0, 4))
    k.add(k.t, (0, -13, 0), (48, 16, 48), c(0.05, 5), p=5.0)
    upright(k, (0, 4, 0), (32, 8, 32), c(0.06, 6))
    k.add(k.t, (0, 9, 0), (25, 7, 25), wound("cord", 3, 0.02), p=5.0)
    k.add(k.t, (0, 9, 0), (24, 6, 24), wound("cord", 3, -0.06), rot=q_axis("y", 45), p=5.0)
    k.add(k.t, (4, 9, 14), (9, 9, 6), wound("cord", 2, 0.10, 5), rot=q_axis("z", 45), p=3.0)
    k.add(k.t, (7, 1, 16), (4, 14, 3), wound("cord", 2, 0.08, 6), rot=q_axis("z", 16), p=4.0)
    upright(k, (0, 15, 0), (31, 6, 31), c(0.10, 7))
    for x, z, a, h in ((-8, 4, 14, 14), (7, -3, -16, 16), (0, 8, 4, 12)):
        k.add(k.t, (x, 22, z), (11, h, 6), mat("page", 1.5, -0.16, [E6.folds(2.6, 0.2, x + 9)]), rot=q_axis("z", a), p=5.0)
    fire(k, (0, 22, 0), 20, 40)
    fire(k, (11, 20, 4), 11, 23)
    fire(k, (-11, 20, -3), 12, 26)
    return k


def thunder_jar():
    """Thunder Jar: a storm somebody caught in a jar: a yellow bolt in it from its brass lid down to its brass foot, and it does not hold still."""
    k = kit(47)
    storm = ["#0c1030", "#1c2a62", "#34509c", "#6a8cd8", "#b8d0fa", "#ffffff"]
    zig = [(4, 0), (1, 9), (5, 10), (1, 20), (6, 18), (3, 30)]

    def bolt(img, side):
        if side in ("top", "bottom"):
            return img
        h, w = img.shape[:2]
        i, j = np.mgrid[0:h, 0:w].astype(float)
        n = W6.noise(j + 3, i, 5.0, 8)
        img[..., :3] = np.where((n > 0.62)[..., None], img[..., :3] * 0.6 + np.array((120, 140, 200.0)) * 0.4, img[..., :3])
        big = Image.new("L", (w * 4, h * 4), 0)
        q = [(w * u * 4, h * v * 4) for u, v in ((0.62, 0.0), (0.26, 0.48), (0.50, 0.48), (0.34, 1.0), (0.80, 0.36), (0.55, 0.36), (0.82, 0.0))]
        ImageDraw.Draw(big).polygon(q, fill=255)
        m = np.asarray(big.resize((w, h), Image.BOX), float) / 255
        out = np.maximum.reduce([np.roll(np.roll(m, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)])
        img[..., :3] = np.where((out > 0.4)[..., None], np.array((255, 176, 30.0)), img[..., :3])
        img[..., :3] = np.where((m > 0.45)[..., None], np.array((255, 246, 150.0)), img[..., :3])
        return img
    del zig
    k.lit(k.t, (0, -4, 0), (36, 40, 36), glassy(storm, 1.0, 3, over=bolt))
    for s in range(4):
        q = k.joint(k.t, (0, 0, 0), q_axis("y", 90 * s + 45))
        k.add(q, (0, -4, 25.4), (5, 42, 5), metal("brass", 0.02, 4 + s), rot=q_axis("y", 45), p=4.0)
    br = lambda b, s: metal("brass", b, s)
    k.add(k.t, (0, -28, 0), (44, 8, 44), br(-0.06, 3), p=4.0)
    k.add(k.t, (0, -24, 0), (39, 5, 39), br(0.08, 4), p=4.0)
    k.add(k.t, (0, 19, 0), (44, 8, 44), br(0.0, 5), p=4.0)
    k.add(k.t, (0, 25, 0), (32, 5, 32), br(0.10, 6), p=4.0)
    k.add(k.t, (0, 29, 0), (12, 6, 12), br(0.14, 7), rot=q_axis("y", 45), p=4.0)
    torus(k, 7, 6, 4, 4, lambda i: br(0.12, i), at=(0, 34, 0), a0=0, a1=180)
    for x, y, a in ((-26, 34, 30), (27, 30, -24), (30, -22, 20)):                       # sparks that got out
        j = k.joint(k.t, (x, y, 8), q_axis("z", a))
        y_ = glows(["#ffb01e", "#ffe860", "#fff8b8", "#ffffff"], lambda p: 0.45)
        k.lit(j, (-2, 4, 0), (4, 10, 4), y_, rot=q_axis("z", -24))
        k.lit(j, (2, -4, 0), (4, 10, 4), y_, rot=q_axis("z", -24))
    return k


def fog_bottle():
    """Fog Bottle: a squat bottle of green glass whose cork is out; fog comes over its lip and down its side."""
    k = kit(49)
    gl = ["#0c2626", "#1f5450", "#3e8a7e", "#7cc0ae", "#c4ecdc", "#ffffff"]
    fg = lambda b, s: mat("fogg", 1.35, b, [mottle(5.0, 0.14, s)])
    k.lit(k.t, (0, -16, 0), (46, 26, 36), glassy(gl, 0.7, 3))
    k.lit(k.t, (0, -16, 0), (36, 26, 46), glassy(gl, 0.7, 4))
    k.lit(k.t, (0, -16.4, 0), (38, 30, 38), glassy(gl, 0.7, 5))
    k.lit(k.t, (0, 2, 0), (26, 10, 26), glassy(gl, 0.0, 6))
    k.lit(k.t, (0, 11, 0), (17, 12, 17), glassy(gl, 0.0, 7))
    k.add(k.t, (0, 8, 0), (21, 4, 21), leather(0.06, 4), p=4.0)
    k.add(k.t, (0, 18, 0), (24, 5, 24), mat("jade", 1.5, 0.12), p=4.0)
    for i, (x, y, z, w, h, d) in enumerate(((0, 25, 0, 24, 13, 22), (10, 33, -2, 17, 13, 15), (-9, 32, 3, 16, 12, 14), (3, 41, 1, 13, 10, 11), (17, 22, 5, 17, 14, 16), (21, 10, 7, 13, 16, 13), (24, -3, 8, 11, 14, 11),
                                           (-17, 21, 4, 14, 12, 13), (29, -15, 7, 15, 10, 14), (-20, 11, 6, 9, 13, 9), (-12, 45, 0, 8, 8, 8))):
        k.add(k.t, (x, y, z), (w, h, d), fg(-0.10 + 0.04 * (i % 3), 3 + i), rot=q_mul(q_axis("y", 24 * i), q_axis("z", (i % 3 - 1) * 9)), p=3.0)
    k.add(k.t, (-27, -24, 14), (11, 12, 11), cork(0.0), rot=q_axis("z", 66), p=4.0)
    return k


def smelling_salts():
    """Smelling Salts: a small square bottle of cut crystal, half full of lilac salt; its silver cap hangs on a chain, and what rises from it opens anybody's eyes."""
    k = kit(51)
    li = ["#2a1850", "#4c2f86", "#7c50ba", "#a67cd6", "#cba8ea", "#ecdcf8"]

    def cuts(img, side):
        if side in ("top", "bottom"):
            return img
        h, w = img.shape[:2]
        i, j = np.mgrid[0:h, 0:w].astype(float)
        a = (i + j) % 11
        b = (i - j) % 11
        up = i < h * 0.50
        img[..., :3] = np.where((((a < 1) | (b < 1)) & up)[..., None], np.array((226, 210, 244.0)), img[..., :3])
        n = W6.noise(j * 2.0, i * 2.0, 2.0, 5)
        img[..., :3] = np.where(((n > 0.70) & ~up)[..., None], np.array((244, 226, 250.0)), img[..., :3])
        return img
    sv = lambda b, s: metal("silver", b, s)
    k.lit(k.t, (0, -12, 0), (36, 38, 26), glassy(li, 0.52, 3, over=cuts))
    k.add(k.t, (0, -33, 0), (40, 5, 30), sv(-0.04, 3), p=4.0)
    for s in (-1, 1):
        for z in (-1, 1):
            k.lit(k.t, (s * 18, -12, z * 13), (6, 36, 6), glassy(li, 0.0, 7), rot=q_axis("y", 45))
    k.lit(k.t, (0, 10, 0), (26, 6, 19), glassy(li, 0.0, 8))
    k.add(k.t, (0, 16, 0), (18, 8, 16), sv(0.02, 5), p=4.0)
    k.add(k.t, (0, 21, 0), (21, 4, 18), sv(0.12, 6), p=4.0)
    for i in range(4):                                                                     # the chain, the cap
        k.add(k.t, (13 + 4.2 * i, 14 - 3.6 * i - 0.9 * i * i, 6), (5, 5, 3), sv(0.10, 7 + i), rot=q_axis("z", 45 + 20 * i), p=3.0)
    k.add(k.t, (30, -14, 6), (15, 17, 13), sv(0.04, 11), rot=q_axis("z", -10), p=4.0)
    k.add(k.t, (31.5, -5, 6), (9, 5, 8), sv(0.14, 12), rot=q_axis("z", -10), p=4.0)
    w_ = ["#2f9a80", "#5cd0ac", "#a4f0d4", "#e0fff2"]
    for s, pts in ((0, ((-5, 26), (-11, 33), (-5, 41), (-11, 49))), (1, ((6, 26), (1, 34), (8, 42), (3, 51), (9, 58)))):        # what rises
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            n = math.hypot(b[0] - a[0], b[1] - a[1])
            k.lit(k.t, ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, 0), (6 - i, int(n) + 3, 6 - i), glows(w_, lambda p, i=i: 0.66 - 0.12 * i), rot=q_axis("z", math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90))
    return k


BOTTLES = {"Red Bottle": red_bottle, "Blue Bottle": blue_bottle, "Firepot": firepot, "Thunder Jar": thunder_jar, "Fog Bottle": fog_bottle, "Smelling Salts": smelling_salts}


# ------------------------------------------------------------------------------------------------ the relics: what the eight rulers left, small, and set in gold
def chiefs_horn():
    """Chief's Horn: the one the Chieftain called his own with: a great black horn, taller than an arm, its mouth and its two bands of gold, a broad red strap across it."""
    k = kit(61)
    pts = [(-41, 33), (-45, 13), (-40, -8), (-26, -25), (-6, -31), (13, -24), (24, -7), (27, 13), (25, 27)]
    sizes = (6, 9, 13, 18, 23, 28, 33, 36)

    def rings_(ctx, c):                                                              # it grew ring by ring, paler where it was handled
        if ctx.face in ("top", "bottom"):
            return c
        y = mid(ctx)[..., 1] + 60
        c = np.where((y % 7.0 < 1.3)[..., None], c * 0.52, c)
        return np.where(((y % 7.0 >= 1.3) & (y % 7.0 < 2.4))[..., None], c + (255 - c) * 0.16, c)
    m = lambda i: mat("coal", 1.75, -0.10 + 0.03 * (i < 2), [mottle(3.6, 0.12, i), E6.grain(1.5, 0.14, i)], [rings_])
    curve(k, pts, sizes, m, more=7)
    g = lambda b, s, dec=(): metal("gold", b, s, dec)
    k.add(k.t, (-40, 37, 0), (12, 7, 12), g(0.06, 3), rot=q_axis("z", -12), p=3.0)
    k.add(k.t, (-39, 42.5, 0), (8, 5, 8), g(0.14, 4), rot=q_axis("z", -12), p=3.0)
    for i in (2, 5):
        (xa, ya), (xb, yb) = pts[i - 1], pts[i + 1]
        w = sizes[i - 1] + 7
        a = math.degrees(math.atan2(yb - ya, xb - xa)) - 90
        k.add(k.t, (pts[i][0], pts[i][1], 0), (w, 9, w), g(0.0, 6 + i, [rivets("gold", 8, 4.0, 1.2)]), rot=q_axis("z", a), p=4.0)
    j = k.joint(k.t, (25, 30, 0), q_axis("z", 5), name="Mouth")
    k.add(j, (0, 0, 0), (45, 11, 45), g(-0.02, 4, [rivets("crim", 9, 5.0, 1.8)]), p=5.0)
    k.add(j, (0, -0.4, 0), (42, 10, 42), g(0.04, 5), rot=q_axis("y", 45), p=5.0)
    k.add(j, (0, 7.4, 0), (49, 4, 49), g(0.12, 7), p=5.0)
    k.add(j, (0, 7.2, 0), (46, 4, 46), g(0.08, 8), rot=q_axis("y", 45), p=5.0)
    k.add(j, (0, 9.2, 0), (36, 1, 36), mat("coal", 1.2, -0.40), p=5.0)
    st = lambda i: mat("crim", 1.6, 0.02, [E6.grain(1.8, 0.12, i)], [lambda ctx, c: np.where((np.abs(np.abs(mid(ctx)[..., 0]) - ctx.mass.half[0] + 1.6) < 0.8)[..., None], P["gold4"], c)])
    curve(k, [(-41, -4), (-28, 11), (-12, 16), (2, 6), (13, -16)], (11, 11, 11, 11), st, deep=(4, 4, 4, 4), more=5)      # the strap, slack between its two bands
    k.add(k.t, (-20, 14, 3), (9, 9, 4), g(0.12, 9), rot=q_axis("z", 62), p=3.0)
    return k


def golems_heart():
    """Golem's Heart: a lump of black stone that lay in the Firesteel Golem, cracked all through, fire in every crack; two claws of iron hold it, and it still beats."""
    k = kit(63)
    f = glows(D.HOT, lambda p: 0.60 + 0.12 * (W6.noise(p[..., 1] * 1.2 + 40, p[..., 0] + p[..., 2] + 40, 4.0, 5) - 0.5) - 0.004 * np.abs(p[..., 1]))
    c = k.joint(k.t, (0, 5, 0), name="Core")
    k.lit(c, (0, 0, 0), (42, 38, 34), f)
    k.lit(c, (0, 0, 0), (34, 46, 30), f)

    def chip(ctx, c_):                                                               # broken faces: a pale edge above, a hot one where it borders the fire
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        e = np.minimum(np.minimum(i, ctx.h - 1 - i), np.minimum(j, ctx.w - 1 - j))
        c_ = np.where(((e < 1) & (ctx.face in ("front", "back", "left", "right")))[..., None], c_ * 0.4 + np.array((236, 96, 26), np.float32) * 0.6, c_)
        n = W6.noise(j * 1.0 + 7, i * 1.0 + 3, 5.0, 11)
        return np.where(((np.abs(n - 0.5) < 0.035) & (e > 1))[..., None], np.array((255, 138, 40), np.float32), c_)
    s_ = lambda b, s: mat("basalt", 1.7, -0.14 + b, [mottle(5.0, 0.16, s), mottle(2.0, 0.08, s + 5)], [chip])
    front = ((-12, 13, 25, 26, -6), (13, 17, 21, 19, 9), (16, -4, 17, 20, -5), (-15, -13, 19, 21, 7), (5, -17, 19, 19, -8), (2, 1, 9, 13, 14))      # its pieces, no two alike, a gap between each and the next
    for z in (1, -1):
        for i, (x, y, w, h, a) in enumerate(front):
            k.add(c, (x * z, y, z * (13 + (i % 3))), (w, h, 14 - i % 2), s_(0.05 * (i % 3) - 0.05, 3 + i + 9 * (z < 0)), rot=q_mul(q_axis("z", a * z), q_axis("y", (i % 3 - 1) * 8)), p=4.0, cast=False)
    for s in (-1, 1):
        k.add(c, (s * 22, 3 * s, 0), (9, 34, 19), s_(0.02, 28 + s), rot=q_axis("z", s * 8), p=4.0)
    k.add(c, (-3, 26, 0), (25, 8, 24), s_(0.08, 30), rot=q_axis("z", 6), p=4.0)
    ir = lambda b, s, dec=(): metal("helm", -0.26 + b, s, dec)
    for s in (-1, 1):                                                                # the two claws: thick at the root, a point at the end
        curve(k, [(s * 5, -34), (s * 25, -33), (s * 38, -18), (s * 42, 2), (s * 37, 21), (s * 26, 34)], (12, 11, 9, 7, 5), lambda i: ir(0.03 * i, 5 + i + s), deep=(16, 14, 12, 9, 6), more=6)
        k.add(k.t, (s * 22, 38, 0), (3, 9, 4), ir(0.24, 12 + s), rot=q_axis("z", s * 52), p=3.0)
        k.add(k.t, (s * 32, -26.5, 0), (15, 6, 17), metal("gold", 0.02, 14 + s), rot=q_axis("z", s * -43 + 90), p=4.0)
    k.add(k.t, (0, -35, 0), (20, 14, 22), ir(-0.04, 9), p=4.0)
    k.add(k.t, (0, -44, 0), (14, 7, 16), metal("gold", 0.04, 10), p=4.0)
    k.add(k.t, (0, -35, 11.5), (9, 9, 3), metal("gold", 0.12, 11), rot=q_axis("z", 45), p=3.0)
    fire(k, (-2, 30, 0), 9, 18)
    return k


def brutes_fist():
    """Brute's Fist: the Brute's hand, still shut, a red seam round its wrist, set in a cuff of gold."""
    k = kit(65)

    def seam(ctx, c):
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        y = 0.70 * ctx.h + 1.4 * np.sin(j * 0.33)
        c = np.where(((np.abs(i - y) < 3.6) & (j % 6 < 1.7))[..., None], np.array((206, 44, 44), np.float32), c)
        return np.where((np.abs(i - y) < 0.9)[..., None], np.array((96, 14, 28), np.float32), c)
    skin = lambda b=0.0, n=3, deco=(): mat("brute", 1.55, b - 0.26, [mottle(5.0, 0.14, n), mottle(2.0, 0.08, n + 7)], list(deco))
    g = lambda b, s, dec=(): metal("gold", b, s, dec)
    k.add(k.t, (0, -30, 0), (32, 15, 29), g(-0.04, 5), p=5.0)
    k.add(k.t, (0, -22, 0), (36, 5, 33), g(0.10, 6), p=4.0)
    k.add(k.t, (0, -38, 0), (35, 5, 32), g(0.06, 7), p=4.0)
    for x in (-11, 0, 11):
        k.lit(k.t, (x, -30, 14.5), (6, 6, 3), glows(["#3a0412", "#7a0c22", "#c01c34", "#f2545c", "#ffa8a0", "#ffe6e0"], heart(0.44, 0.92, 5)), rot=q_axis("z", 45))
    h = k.joint(k.t, (0, -20, 0), q_axis("z", -4), name="Hand")
    k.add(h, (0, 16, -2), (43, 34, 30), skin(0.0, 3, [seam]), p=6.0)
    for i, x in enumerate((-16.2, -5.4, 5.4, 16.2)):
        k.add(h, (x, 35 - (i in (0, 3)) * 2, 2), (10, 13, 26), skin(0.24 - 0.05 * (i % 2), 5 + i), p=5.0)
        k.add(h, (x, 26 - (i in (0, 3)) * 2, 16), (9, 19, 9), skin(0.10 - 0.03 * (i % 2), 9 + i), p=5.0)
    k.add(h, (-10, 15, 19), (27, 10, 10), skin(0.14, 14), rot=q_axis("z", 20), p=5.0)
    for a in (-1, 0, 1):                                                                # it struck something just now
        k.lit(k.t, (a * 24, 34 - abs(a) * 7, 0), (5, 15, 5), glows(D.GOLD, lambda p: 0.70 - 0.02 * p[..., 1]), rot=q_axis("z", -a * 48))
    return k


def thorn_rose():
    """Thorn Rose: Hedera's rose, dark as wine and wide open, in a ring of her thorns; its stem ends in gold."""
    k = kit(67)
    red = lambda b, s: mat("rose", 1.55, -0.40 + b, [mottle(4.0, 0.08, s)], [lambda ctx, c: np.where((mid(ctx)[..., 1] > ctx.mass.half[1] - 2.2)[..., None] & (ctx.face in ("front", "back")), c * 0.72 + P["rose3"] * 0.28, c)])
    vine = lambda i: mat("vine", 1.5, 0.0 + 0.05 * (i % 2), [mottle(4.0, 0.12, i), E6.grain(1.6, 0.10, i)])
    torus(k, 32, 12, 7, 8, vine, at=(0, 6, -5))
    torus(k, 32, 5, 4, 5, lambda i: mat("bark", 1.5, 0.04, [mottle(3.0, 0.1, i)]), at=(0, 6, -3), tilt=q_mul(q_axis("x", 8), q_axis("y", -9)))
    for i in range(5):
        a = 72 * i + 20
        q = k.joint(k.t, (0, 6, -5), q_axis("z", a))
        k.add(q, (38, 0, 0), (12, 5, 5), mat("horn", 1.4, 0.0), rot=q_axis("z", 24), p=3.0)
    h = k.joint(k.t, (0, 7, 2), q_axis("x", -10), name="Bloom")
    for ring, (n, r, w, l, z, tip) in enumerate(((5, 15, 20, 17, 0, 26), (5, 9.5, 16, 14, 5, 40), (3, 4.4, 11, 10, 9, 58))):       # petals lie open, the inner ones stand
        for i in range(n):
            q = k.joint(h, (0, 0, z), q_axis("z", 360.0 * i / n + 36 * ring + 18))
            k.add(q, (0, r, 0), (w, l, 4), red((-0.06, 0.05, 0.16)[ring] + 0.03 * (i % 2), 4 + i + 5 * ring), rot=q_axis("x", tip), p=5.0)
    k.add(h, (0, 0, 12), (8, 8, 8), red(0.24, 20), rot=q_axis("z", 45), p=4.0)
    lf = lambda b, s: mat("leaf", 1.5, -0.10 + b, [mottle(3.0, 0.10, s)])
    for s in (-1, 1):
        k.add(k.t, (s * 15, -30, 2), (22, 11, 3), lf(0.08, 5 + s), rot=q_mul(q_axis("z", s * 28), q_axis("x", 14)), p=5.0)
    k.add(k.t, (0, -28, -2), (6, 26, 6), lf(0.0, 8), p=5.0)
    k.add(k.t, (0, -43, -2), (13, 8, 13), metal("gold", 0.04, 5), p=4.0)
    k.add(k.t, (0, -49, -2), (8, 7, 8), metal("gold", 0.10, 6), rot=q_axis("y", 45), p=4.0)
    return k


def feast_bell():
    """Feast Bell: the bell the Feastmaster called his table with, as wide as a plate, a red bow on it; it still smells of roast."""
    k = kit(69)
    b = k.joint(k.t, (0, 30, 0), q_axis("z", 8), name="Swing")
    y = 0
    for i, (w, h) in enumerate(((19, 7), (30, 8), (36, 22), (42, 9), (53, 6))):
        m = lambda s, i=i: mat("brass", 1.75, -0.16 + 0.02 * i, [mottle(6.0, 0.08, s), E6.brushed(s)], [inlay_ring] if i == 2 else ())
        k.add(b, (0, y - h / 2.0, 0), (w, h, int(w * 0.76)), m(3 + i), p=4.0)
        k.add(b, (0, y - h / 2.0 - 0.4, 0), (int(w * 0.76), h - 1, w), m(8 + i), p=4.0)
        k.add(b, (0, y - h / 2.0 - 0.2, 0), (int(w * 0.80), h - 1, int(w * 0.80)), m(12 + i), rot=q_axis("y", 45), p=4.0)
        y -= h
    k.add(b, (0, y - 0.2, 0), (40, 1, 40), mat("coal", 1.2, -0.34), p=4.0)
    c = k.joint(b, (0, y + 6, 0), name="Clapper")
    k.add(c, (0, -9, 0), (12, 12, 12), metal("iron", 0.10, 8), rot=q_axis("y", 45), p=3.0)
    torus(k, 7, 7, 5, 5, lambda i: metal("gold", 0.08, i), at=(0, 6, 0), on=b)
    r = lambda b_, s: cloth("crim", 0.12 + b_, s)
    for s in (-1, 1):
        k.add(b, (s * 11, 5, 10), (15, 13, 7), r(0.0, 4 + s), rot=q_axis("z", s * 14), p=5.0)
        k.add(b, (s * 20, 7.6, 10), (6, 18, 9), r(0.08, 6 + s), rot=q_axis("z", s * 14), p=5.0)
        k.add(b, (s * 9, -11, 15), (8, 21, 3), r(-0.02, 8 + s), rot=q_axis("z", s * 20), p=5.0)
    k.add(b, (0, 4, 12), (9, 10, 9), r(0.14, 12), p=4.0)
    return k


def inlay_ring(ctx, c):
    """A band of leaves cut into a bell."""
    if ctx.face in ("top", "bottom"):
        return c
    i, j = np.mgrid[0:ctx.h, 0:ctx.w]
    y = i - ctx.h / 2.0
    c = np.where(((np.abs(np.abs(y) - 4.4) < 0.7))[..., None], P["brass1"], c)
    return np.where(((np.abs(y) < 3) & (((j + y.astype(int)) % 6) < 2))[..., None], P["crim2"], c)


def bear_claw():
    """Bear Claw: five of the Voidtaken Bear's claws, black glass, hung on a golden collar; where they were torn out they still shine."""
    k = kit(71)
    g = lambda b, s: metal("gold", b, s)
    torus(k, 27, 13, 8, 9, lambda i: g(0.0 + 0.05 * (i % 2), i), at=(0, 12, 0), a0=-232, a1=52, ends=-0.2)
    for s in (-1, 1):
        a = math.radians(52 if s > 0 else 128)
        k.add(k.t, (27 * math.cos(a), 12 + 27 * math.sin(a), 0), (12, 12, 12), g(0.12, 5 + s), rot=q_axis("z", 45), p=3.0)
    ob = lambda b, s: mat("obs", 1.75, -0.30 + b, [mottle(5.0, 0.10, s)], [lambda ctx, c: np.where((mid(ctx)[..., 0] > ctx.mass.half[0] - 2.0)[..., None], P["obs4"], c)])
    glow = glows(hexes(VOID), lambda p: 0.62)
    for i, (a, big) in enumerate(((-150, 0.80), (-120, 0.95), (-90, 1.10), (-60, 0.95), (-30, 0.80))):
        q = k.joint(k.t, (27 * math.cos(math.radians(a)), 12 + 27 * math.sin(math.radians(a)), 2), q_axis("z", (a + 90) * 0.62), name="Claw%d" % i)
        k.lit(q, (0, -5, 1), (int(16 * big), 7, 13), glow)
        for j, (y, z, w, h, tip) in enumerate(((-14, 3, 13, 18, 8), (-27, 6, 10, 15, -8), (-38, 6.6, 6, 12, -22))):
            k.add(q, (0, y * big, z), (max(4, int(w * big)), int(h * big), max(4, int(w * big))), ob(0.03 * j, 3 + i + j), rot=q_axis("x", tip), p=4.0)
    return k


def stone_crown():
    """Stone Crown: the Void Guardian's, cut from one grey stone: a broad band and four tall points, a violet stone in its front and a spark on each point; moss has begun at its foot."""
    k = kit(73)

    def moss(ctx, c):                                                                # only at its foot
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        n = W6.noise(j + 11, i, 4.0, 5)
        return np.where(((ctx.h - i) < 3 + 7 * n)[..., None], c * 0.35 + np.array((92, 138, 50), np.float32) * 0.65, c)
    st = lambda b, s, dec=(): mat("stone", 1.55, 0.04 + b, [mottle(5.0, 0.10, s), mottle(1.8, 0.05, s + 9)], list(dec))
    j = k.joint(k.t, (0, -14, 0), q_axis("x", 8))
    torus(k, 28, 12, 9, 20, lambda i: st(0.03 * (i % 2), 3 + i, [moss]), on=j, flat=True)
    torus(k, 29, 12, 11, 4, lambda i: metal("gold", 0.02 + 0.04 * (i % 2), i), at=(0, 10, 0), on=j, flat=True)
    for i in range(4):
        q = k.joint(j, (0, 0, 0), q_axis("y", -(90 * i - 90)))
        for n, (y, h, w, d) in enumerate(((17, 13, 25, 10), (28, 13, 18, 9), (39, 12, 11, 8), (48, 9, 6, 6))):                  # a point, step by step
            k.add(q, (28 - 0.6 * n, y, 0), (d, h, w), st(0.06 + 0.03 * n, 12 + i + 4 * n), p=5.0)
        k.lit(q, (26, 55, 0), (7, 7, 7), glows(hexes(VOID), heart(0.50, 0.94, 6)), rot=q_mul(q_axis("y", 45), q_axis("z", 45)))
        k.add(q, (33.2, 0, 0), (3, 17, 17), metal("gold", 0.06, 20 + i), rot=q_axis("x", 45), p=4.0)
        k.lit(q, (34.6, 0, 0), (4, 11, 11), glows(hexes(VOID), heart(0.44, 0.94, 9)), rot=q_axis("x", 45))
    return k


def void_eye():
    """Void Eye: one of the Great Eye's own, no larger than an apple, in a golden ring with twelve rays; it looks at whoever is next."""
    k = kit(75)
    g = lambda b, s: metal("gold", b, s)
    torus(k, 27, 16, 7, 12, lambda i: g(0.02 + 0.05 * (i % 2), i), at=(0, 0, -3))
    for i in range(8):
        q = k.joint(k.t, (0, 0, -3), q_axis("z", 45 * i))
        n = 14 if i % 2 == 0 else 9
        k.add(q, (30 + n / 2.0, 0, 0), (n, 9, 7), g(0.08, 5 + i), rot=q_axis("x", 45), p=3.0)
        if i % 2 == 0:
            k.lit(q, (30 + n + 2, 0, 0), (6, 6, 6), glows(hexes(VOID), lambda p: 0.70), rot=q_axis("z", 45))
    e = k.joint(k.t, (0, 0, 0), name="Eye")
    n = Node("", pivot=(0, 0, 2), shape=Shape("box", (36, 36, 26), shading="fullbright", painter=eyeball((36, 36, 26))))
    e.add(n)
    k.keep(n, None)
    lid = lambda b, s: mat("obs", 1.7, 0.02 + b, [mottle(4.0, 0.12, s)])
    for s in (-1, 1):                                                                     # its lids, half open
        for i, (x, y, w, a) in enumerate(((0, 17, 26, 0), (-15, 11, 18, 40), (15, 11, 18, -40))):
            k.add(k.t, (x, s * y, 13), (w, 9, 9), lid(0.06 * (s > 0), 4 + i + 3 * s), rot=q_axis("z", s * a), p=4.0)
    return k


RELICS = {"Chief's Horn": chiefs_horn, "Golem's Heart": golems_heart, "Brute's Fist": brutes_fist, "Thorn Rose": thorn_rose, "Feast Bell": feast_bell, "Bear Claw": bear_claw, "Stone Crown": stone_crown, "Void Eye": void_eye}


# ------------------------------------------------------------------------------------------------ the weapons
# The hand is at the origin, the shaft goes up +y, the broad side lies in the y-z plane and +z is the way its bearer looks: so the clips of its kind move it right.
def _st(b=0.0, s=4, dec=()):
    return metal("steel", b, s, dec)


def _g(b=0.0, s=4, dec=()):
    return metal("gold", b, s, dec)


def grips(k, ys, size, key="hide", b=0.02):
    for i, y in enumerate(ys):
        k.add(k.t, (0, y, 0), size, leather(b + 0.04 * (i % 2), i + 3, key=key), p=5.0)


def rings(k, rows, m, p=4.0):
    for y, h, w in rows:
        k.add(k.t, (0, y, 0), (w, h, w), m(0.02, int(abs(y)) + 5), p=p)


def heavy_mace(k):
    """Heavy Mace: a head of black iron as large as a man's chest, eight blunt steel teeth round it, on a haft of oak: it takes one to swing it."""
    t = k.t
    bk = lambda b, s, dec=(): metal("black", b, s, dec)
    k.shaft(-42, 40, wood("oak", -0.06, 2), 7, parent=t)
    grips(k, range(-30, 6, 9), (9, 7, 9), "crim")
    rings(k, ((-43, 8, 13), (10, 4, 10), (26, 4, 10), (39, 8, 17)), _g)
    k.add(t, (0, -50, 0), (8, 8, 8), bk(0.10, 3), rot=q_axis("y", 45), p=3.0)
    h = k.joint(t, (0, 68, 0), name="Head")
    for i, (y, w, n) in enumerate(((-21, 30, 10), (0, 44, 34), (21, 32, 10))):
        k.add(h, (0, y, 0), (w, n, w), bk(0.04 + 0.03 * i, 4 + i), p=4.0)
        k.add(h, (0, y - 0.4, 0), (int(w * 0.92), n - 1, int(w * 0.92)), bk(0.0 + 0.03 * i, 7 + i), rot=q_axis("y", 45), p=4.0)
    for y in (-14, 14):
        k.add(h, (0, y, 0), (47, 5, 47), _g(-0.02, 5 + y), p=5.0)
        k.add(h, (0, y, 0), (44, 4, 44), _g(-0.06, 6 + y), rot=q_axis("y", 45), p=5.0)
    for i in range(8):
        q = k.joint(h, (0, 0, 0), q_axis("y", 45 * i))
        k.add(q, (0, 0, 25 + (i % 2)), (13, 18, 14), _st(0.0, 5 + i), rot=q_axis("z", 0), p=3.4)
        k.add(q, (0, 0, 35 + (i % 2)), (8, 11, 9), _st(0.12, 9 + i), p=3.0)
    k.add(h, (0, 31, 0), (15, 13, 15), _st(0.04, 14), rot=q_axis("y", 45), p=3.4)
    k.add(h, (0, 41, 0), (8, 11, 8), _st(0.16, 15), rot=q_axis("y", 45), p=3.0)


def brick(cy, cz, seed=5, banner=True):
    """A wall's courses on a shield's broad side, each stone its own tone; and a red cloth with a tower on it, hung over the middle."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q = mid(ctx)
        y, z = q[..., 1] + cy, q[..., 2] + cz
        row = np.floor((y + 80) / 9.0)
        off = (row % 2) * 7.0
        col = np.floor((z + 84 + off) / 14.0)
        c = c * (0.76 + 0.44 * bust3.cell_rand(row * 31 + col, seed))[..., None]
        u, v = (z + 84 + off) % 14.0, (y + 80) % 9.0
        c = np.where(((v < 1.4) | (u < 1.4))[..., None], P["stone0"] * 1.2, c)
        c = np.where((((v > 7.6) & (u >= 1.4)))[..., None], c + (255 - c) * 0.22, c)
        green = (W6.noise(z + 50, y + 90, 8.0, 7) - 0.010 * (y + 30)) > 0.72
        c = np.where((green & (v >= 1.4))[..., None], c * 0.45 + P["moss3"] * 0.55, c)
        return c
    return f


from gear6 import bust3                                          # noqa: E402

TOWER = ["x.x.x", "xxxxx", ".xxx.", ".xxx.", ".x.x.", "xx.xx"]


def wall_shield(k):
    """Wall Shield: a piece of a castle wall with three battlements, framed in iron, a red cloth with a tower on it: a shield to stand behind."""
    t = k.t
    cx = 4
    face = lambda cy, cz, s: mat("stone", 1.35, 0.06, [mottle(3.0, 0.10, s)], [brick(cy, cz)])
    ir = lambda b, s, dec=(): metal("iron", b, s, dec)
    for y, z, h, w in ((14, 0, 34, 56), (-19, 0, 34, 52), (-41, 0, 12, 40)):
        k.add(t, (cx, y, z), (9, h, w), face(y, z, 4 + h), p=9.0)
    for i, z in enumerate((-21, 0, 21)):                                                  # three battlements
        k.add(t, (cx, 39, z), (11, 17, 15), face(39, z, 9 + i), p=7.0)
        k.add(t, (cx, 48, z), (13, 3, 17), ir(0.14, 12 + i), p=5.0)
    k.add(t, (cx, 29.5, 0), (12, 5, 60), ir(0.06, 5, [studs("gold", [(0, z) for z in (-24, -12, 0, 12, 24)], 1.0)]), p=5.0)
    for s in (-1, 1):
        k.add(t, (cx, 13, s * 28.5), (12, 35, 6), ir(0.02, 6 + s), p=5.0)
        k.add(t, (cx, -20, s * 26.5), (11, 36, 6), ir(0.0, 8 + s), rot=q_axis("x", s * 4), p=5.0)
        k.add(t, (cx, -42, s * 17), (12, 8, 24), ir(-0.02, 10 + s), rot=q_axis("x", s * 18), p=5.0)
        k.add(t, (cx + 1, 29.5, s * 28.5), (14, 10, 10), _g(0.04, 11 + s), rot=q_axis("x", 45), p=3.4)
    k.add(t, (cx, -49, 0), (12, 9, 14), _g(0.02, 13), rot=q_axis("x", 45), p=3.4)

    def cloth_(ctx, c):
        if ctx.face != "left" and ctx.face != "right":
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        c = np.where(((j < 2) | (j >= ctx.w - 2))[..., None], P["gold3"], c)
        for a, row in enumerate(TOWER):
            for b, ch in enumerate(row):
                if ch == "x":
                    y0, x0 = 10 + 2 * a, (ctx.w - 10) // 2 + 2 * b
                    c[y0:y0 + 2, x0:x0 + 2] = P["gold4"]
        return c
    k.add(t, (cx + 5.6, 4, 0), (3, 38, 22), mat("crim", 1.5, -0.02, [E6.folds(4.0, 0.16, 5)], [cloth_]), p=6.0)
    k.add(t, (cx + 5.9, 24, 0), (4, 4, 27), wood("oak", 0.10, 3), p=5.0)
    for s in (-1, 1):
        k.add(t, (cx + 5.6, -18, s * 6), (3, 8, 8), mat("crim", 1.5, -0.06), rot=q_axis("x", 45), p=5.0)
    k.add(t, (cx - 6, 0, -10), (3, 5, 11), leather(0.0, 3), p=6.0)


def grudge_club(k):
    """Grudge Club: the root of a tree that was struck once too often. It has a face, nails for teeth, and it remembers every one of you."""
    t = k.t
    b_ = lambda b, s: mat("bark", 1.55, 0.02 + b, [mottle(4.0, 0.14, s), E6.grain(1.7, 0.16, s)])
    k.shaft(-36, 4, b_(-0.04, 2), 8, parent=t, z=-0.6, lean=2.0)
    grips(k, range(-26, 6, 8), (10, 6, 10), "hide", -0.04)
    for i, (y, z, h, w, d, a) in enumerate(((14, 0.6, 22, 11, 12, -4), (32, -1.0, 20, 15, 17, 5), (50, 1.5, 24, 24, 27, -3), (70, 0.0, 26, 28, 32, 3), (85, -3, 10, 20, 22, -6))):
        k.add(t, (0, y, z), (w, h, d), b_(0.02 * i, 4 + i), rot=q_axis("x", a), p=4.0)
        if i > 1:
            k.add(t, (0, y - 0.5, z), (int(w * 0.92), h - 2, int(d * 0.86)), b_(-0.02 + 0.02 * i, 9 + i), rot=q_mul(q_axis("x", a), q_axis("y", 45)), p=4.0)
    ir = lambda b, s: metal("iron", b, s, [rusty(s, 0.34)])
    k.add(t, (0, 39, 0), (20, 6, 22), ir(0.10, 4), rot=q_axis("x", 4), p=4.0)
    eye = glows(["#5a0a06", "#a81c0c", "#f04a18", "#ffa03a", "#ffe68a"], lambda p: 0.70 - 0.05 * np.abs(p[..., 2]))
    dark = mat("coal", 1.2, -0.36)
    for s in (-1, 1):                                                                     # the face, on both its sides
        for q in (-1, 1):
            k.add(t, (s * 14.6, 74.5, 8 * q), (2, 9, 13), dark, rot=q_axis("x", q * -20), p=5.0)
            k.lit(t, (s * 15.4, 73, 8 * q), (2, 4, 8), eye, rot=q_axis("x", q * -20))
            k.add(t, (s * 15.4, 80, 8 * q), (5, 5, 15), b_(0.16, 12 + q), rot=q_axis("x", q * -26), p=4.0)
        k.add(t, (s * 14.0, 60, 0), (2, 9, 22), dark, p=5.0)
        for i, z in enumerate((-8, -3, 3, 8)):
            k.add(t, (s * 15.2, 60 + (2.6 if i % 2 else -2.6), z), (3, 7, 3), mat("horn", 1.4, 0.16), p=4.0)
    for i, (y, z, a) in enumerate(((66, 19, 90), (50, 17, 100), (78, -19, -84), (56, -18, -98), (92, 6, 24), (93, -8, -20))):    # nails right through it
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        k.add(t, (2.0 * (i % 3 - 1), y + 3 * d[0], z + 3 * d[1]), (4, 14, 4), ir(0.18, 5 + i), rot=q_axis("x", a), p=4.0)


def battleaxe(k):
    """Battleaxe: one great crescent of blued steel, a golden line let into it, wide enough to reach the one beside; a hook behind, a blue ribbon on the haft."""
    t = k.t
    bl = lambda b, s, dec=(): metal("bste", -0.10 + b, s, dec)
    k.shaft(-48, 66, wood("black", 0.06, 2), 6, parent=t)
    grips(k, range(-34, 8, 9), (7, 7, 7), "navy", 0.06)
    rings(k, ((-49, 7, 10), (13, 4, 8), (33, 4, 8), (67, 6, 9)), _g)
    k.add(t, (0, -56, 0), (5, 9, 5), _g(0.06, 3), rot=q_axis("y", 45), p=3.0)
    k.add(t, (0, 75, 0), (5, 12, 5), bl(0.12, 3), rot=q_axis("y", 45), p=3.0)
    k.add(t, (0, 50, 0), (11, 27, 13), bl(-0.02, 4, [inlay("gold", 0, 1.0)]), p=4.0)
    c = (0, 50, -10)
    for i, a in enumerate((74, 56, 37, 18.5, 0, -18.5, -37, -56, -74)):                       # the crescent: its middle narrow, its two horns long
        far = abs(a) / 74.0
        k.spoke(t, c, a, 12 + 21 * far ** 1.5, 45 + 3 * far, 17 - 3 * far, 5 + i % 2, bl(0.02, 5 + i, [edged("bste", 3.4), inlay("gold", 1.5 - 1.0 * far, 1.0)]), p=6.0, cast=False)
    for r0, r1, tg, a in ((6, 16, 13, 180), (14, 24, 9, 172), (22, 31, 6, 160)):
        k.spoke(t, (0, 50, 0), a, r0, r1, tg, 6, bl(0.0, int(r0)), p=4.0, cast=False)
    k.lit(t, (0, 50, 1), (13, 8, 8), glows(BLUE_GLASS, heart(0.36, 0.88, 6)), rot=q_axis("x", 45), name="Stone")
    for s, (x, a) in enumerate(((2, 14), (-2, 4))):
        k.add(t, (x, 22, -5 - s), (2, 24, 7), cloth("navy", 0.14, 6 + s), rot=q_axis("x", a), p=6.0)
        k.add(t, (x, 8, -8 - 2 * s), (2, 9, 7), cloth("navy", 0.20, 8 + s), rot=q_axis("x", a + 10), p=6.0)


def one_dagger(k, seed=3):
    """One of the two: a blade that bends forward like a claw, green stone in its guard."""
    t = k.t
    bl = lambda b, s, dec=(): metal("steel", b, s, dec)
    gl = lambda b, s: metal("jade", 0.02 + b, s)
    k.add(t, (0, -15, -1), (8, 8, 8), gl(0.06, 4), rot=q_axis("x", 45), p=3.0)
    k.add(t, (0, -3, 0), (6, 19, 7), leather(0.0, 3, key="black"), p=5.0)
    for y in (-8, 0, 7):
        k.add(t, (0, y, 0), (7, 2, 8), _g(-0.02, y + 20), p=5.0)
    k.add(t, (0, 10, 0), (8, 6, 22), _g(0.02, 6), rot=q_axis("x", 6), p=4.0)
    k.add(t, (0, 14, 11), (7, 9, 6), _g(0.10, 7), rot=q_axis("x", 24), p=3.4)
    k.add(t, (0, 6, -11), (7, 8, 6), _g(0.08, 8), rot=q_axis("x", 24), p=3.4)
    k.lit(t, (0, 11, 0), (10, 6, 6), glows(D.MINT, heart(0.36, 0.86, 5)), rot=q_axis("x", 45))
    y, z, a = 13.0, 0.0, -9.0
    for i, (h, w) in enumerate(((15, 12), (14, 13), (12, 12), (10, 9), (8, 5))):                 # the claw
        r = math.radians(a)
        dy, dz = math.cos(r), math.sin(r)
        k.add(t, (0.3 * (i % 2), y + dy * h / 2.0, z + dz * h / 2.0), (4 - i // 3, h + 3, w), bl(0.03 * i, seed + i, [edged("steel", 2.4), inlay("jade", -2.0, 0.9)] if i < 3 else [edged("steel", 2.0)]), rot=q_axis("x", a), p=6.0, cast=False)
        y, z, a = y + dy * h, z + dz * h, a + 17


def long_spear(k):
    """Long Spear: a leaf of steel on a pole half again as long as a man, two wings under it and a red horse's tail: it goes through the first and reaches the second."""
    t = k.t
    k.shaft(-78, 74, wood("oak", -0.10, 2), 5, parent=t)
    grips(k, (-10, -1, 8), (7, 8, 7), "crim")
    rings(k, ((-80, 7, 8), (-16, 3, 8), (14, 3, 8), (40, 3, 7), (62, 5, 9), (74, 7, 9)), _g)
    k.add(t, (0, -88, 0), (5, 11, 5), _st(0.06, 3), rot=q_axis("y", 45), p=3.0)
    bl = lambda b, s: _st(b, s, [fuller("steel", "gold", 0.8)])
    for i, (y, h, w) in enumerate(((82, 10, 10), (92, 13, 17), (104, 13, 19), (115, 11, 14), (123, 7, 9), (129, 6, 5))):
        k.add(t, (0, y, 0), (5 - i // 2, h, w), bl(0.02 * i, 5 + i), p=6.0)
    for s in (-1, 1):                                                                     # its two wings
        k.spoke(t, (0, 78, s * 3), 90 - s * 62, 2, 17, 7, 5, _g(0.04, 6 + s), p=4.0, cast=False)
        k.spoke(t, (0, 84, s * 16), 90 - s * 14, 0, 10, 5, 4, _g(0.12, 8 + s), p=3.4, cast=False)
    for i in range(7):                                                                    # the tail
        a = 360.0 / 7 * i
        q = k.joint(t, (0, 60, 0), q_mul(q_axis("y", a), q_axis("x", 14 + 5 * (i % 2))))
        k.add(q, (0, -12, 3), (6, 25 - 3 * (i % 3), 5), mat("crim", 1.5, 0.02 + 0.05 * (i % 2), [E6.grain(1.3, 0.22, i)]), p=5.0)


def quick_wand(k):
    """Quick Wand: a twig that grew in a screw, a star caught at its end, and a smaller one that never leaves it."""
    t = k.t
    w = lambda b, s: wood("birch", 0.0 + b, s)
    k.add(t, (0, -15, 0), (8, 6, 8), _g(0.04, 3), rot=q_axis("y", 45), p=3.0)
    k.add(t, (0, -2, 0), (6, 22, 6), wound("vio", 3, 0.04), p=5.0)
    rings(k, ((-11, 3, 8), (10, 4, 9)), _g)
    pts = [(0, 11, 0)]
    for i in range(7):
        a = 100 * i
        r = 5.2 - 0.3 * i
        pts.append((r * math.sin(math.radians(a)), 17 + 5.2 * i, r * math.cos(math.radians(a))))
    bent(k, pts, [6, 6, 5, 5, 5, 4, 4], lambda i: w(0.03 * i, 4 + i), more=3)
    lf = mat("leaf", 1.5, 0.02, [mottle(3.0, 0.1, 3)])
    k.add(t, (0, 22, 9), (3, 6, 10), lf, rot=q_axis("x", -34), p=4.0)
    j = k.joint(t, (0, 60, 0), name="Star")                                                # five rays in the broad side's plane
    f = glows(D.GOLD, lambda p: 0.92 - 0.052 * np.abs(p[..., 1] - 0))
    for i in range(5):
        q = k.joint(j, (0, 0, 0), q_axis("x", 72 * i))
        k.lit(q, (0, 8, 0), (6, 14, 10), f)
        k.lit(q, (0, 16, 0), (5, 9, 5), glows(D.GOLD, lambda p: 0.44))
    k.lit(j, (0, 0, 0), (9, 11, 11), glows(D.LIGHT, lambda p: 0.94), rot=q_axis("x", 45))
    s = k.joint(t, (0, 60, 0), q_axis("x", 32), name="Small")
    k.lit(s, (0, 0, 27), (6, 9, 9), glows(D.LIGHT, lambda p: 0.80), rot=q_axis("x", 45))
    k.lit(s, (0, 0, 27), (4, 16, 4), glows(D.GOLD, lambda p: 0.66))
    k.lit(s, (0, 0, 27), (4, 4, 16), glows(D.GOLD, lambda p: 0.66))


def tome(ctx, c, key="gold"):
    """A book's cover, tooled: a line of gold inside its edge, a ring in the middle."""
    if ctx.face not in ("left", "right"):
        return c
    q, h = mid(ctx), ctx.mass.half
    y, z = np.abs(q[..., 1]), np.abs(q[..., 2])
    e = np.minimum(h[1] - y, h[2] - z)
    c = np.where(((e > 3) & (e < 4.4))[..., None], P[key + "3"], c)
    r = np.hypot(q[..., 1], q[..., 2])
    return np.where((np.abs(r - 12.5) < 0.9)[..., None], P[key + "3"], c)


def spellbook(k):
    """Spellbook: a thick book in violet leather, golden corners, a clasp; on its cover three stones that shine: fire, ice and earth."""
    t = k.t
    cy, cz = 21, 9
    cv = lambda b, s: leather(0.02 + b, s, [tome], key="vio")
    for s in (-1, 1):
        k.add(t, (s * 8, cy, cz), (4, 54, 42), cv(0.0, 4 + s), p=8.0)
    k.add(t, (0, cy, cz - 21), (19, 54, 6), leather(-0.06, 6, key="vio"), p=5.0)
    for y in (-18, -6, 6, 18):
        k.add(t, (0, cy + y, cz - 22), (21, 4, 7), _g(0.0, y + 30), p=5.0)

    def leaves(ctx, c):
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        across = j if ctx.face in ("front", "back", "top", "bottom") else i * 0
        return np.where((across % 3 == 0)[..., None] & (ctx.face in ("front", "top", "bottom")), c * 0.74, c)
    k.add(t, (0, cy, cz - 0.5), (13, 50, 39), mat("page", 1.3, 0.02, [mottle(4.0, 0.08, 3)], [leaves]), p=8.0)
    for s in (-1, 1):
        for y in (-1, 1):
            k.add(t, (s * 8.6, cy + y * 22, cz + 16), (6, 12, 12), _g(0.06, 5 + y + s), p=4.0)
            k.add(t, (s * 8.6, cy + y * 24, cz - 14), (6, 8, 8), _g(0.02, 9 + y + s), p=4.0)
        for (y, z), ramp, r in zip(((9, 0), (-6, -8), (-6, 8)), (["#4a0806", "#a0160c", "#e8341a", "#ff7a40", "#ffc89a"], BLUE_GLASS, ["#4a2c08", "#a8700e", "#f0b428", "#ffe06a", "#fff6c4"]), (11, 10, 10)):
            k.add(t, (s * 10.4, cy + y, cz + z), (3, r + 4, r + 4), _g(0.04, 12 + int(y)), rot=q_axis("x", 45), p=4.0)
            k.lit(t, (s * 12, cy + y, cz + z), (4, r, r), glows(ramp, heart(0.40, 0.90, 7)), rot=q_axis("x", 45))
    k.add(t, (0, cy, cz + 21), (22, 9, 5), _g(0.10, 14), p=4.0)
    k.add(t, (0, cy, cz + 24), (8, 8, 4), _g(0.16, 15), rot=q_axis("z", 45), p=3.0)
    for i, x in enumerate((-3, 3)):
        k.add(t, (x, cy - 32, cz + 4 - 6 * i), (2, 14, 6), cloth(("crim", "leaf")[i], 0.10, 4 + i), rot=q_axis("x", 6 - 14 * i), p=5.0)


def crystal_staff(k):
    """Crystal Staff: three great crystals in a crown of silver, violet, blue and gold; every turn another spark comes to them."""
    t = k.t
    dk = lambda b, s: mat("obs", 1.6, -0.10 + b, [mottle(5.0, 0.10, s)])
    sv = lambda b, s: metal("silver", -0.08 + b, s)
    k.shaft(-60, 56, dk(0.0, 2), 6, parent=t)
    grips(k, (-9, 0, 9), (8, 8, 8), "vio", 0.06)
    rings(k, ((-60, 7, 10), (-15, 3, 9), (15, 3, 9), (34, 4, 9), (54, 7, 13)), sv)
    k.add(t, (0, -68, 0), (6, 10, 6), sv(0.10, 3), rot=q_axis("y", 45), p=3.0)
    c = k.joint(t, (0, 60, 0), name="Crown")
    vi = hexes(VOID)
    for z, y, w, h, a, ramp in ((0, 35, 19, 54, 0, vi), (19, 20, 15, 38, 27, BLUE_GLASS), (-19, 20, 15, 38, -27, ["#4a2c08", "#a8640e", "#f0a828", "#ffdc6a", "#fff6c4"])):
        q = k.joint(c, (0, y, z), q_axis("x", a))
        f = glows(ramp, lambda p, h=h: 0.50 + 0.36 * p[..., 1] / h - 0.018 * np.abs(p[..., 2]) + 0.10 * (np.abs(p[..., 2] - 2) < 1.2))
        k.lit(q, (0, 0, 0), (w, h, w), f, rot=q_axis("y", 45))
        k.lit(q, (0, h / 2.0, 0), (int(w * 0.72), int(w * 0.72), int(w * 0.72)), f, rot=q_mul(q_axis("y", 45), q_mul(q_axis("z", 35.3), q_axis("x", 45))))
        k.lit(q, (0, -2, 0), (int(w * 0.7), h + 7, int(w * 0.7)), f, rot=q_axis("y", 0))
    for s in (-1, 1):                                                                     # four fingers of silver hold them
        k.spoke(c, (0, -3, 0), 90 - s * 58, 4, 24, 7, 7, sv(0.04, 6 + s), p=4.0, cast=False)
        k.spoke(c, (0, 9, s * 20), 90 - s * 4, 0, 16, 5, 6, sv(0.12, 8 + s), p=3.4, cast=False)
        k.add(c, (s * 8, 6, 0), (5, 20, 7), sv(0.08, 10 + s), rot=q_axis("z", -s * 14), p=4.0)
    p = k.joint(c, (0, 20, 0), name="Sparks")
    for i, (y, a, ramp) in enumerate(((14, 20, vi), (-4, 140, BLUE_GLASS), (22, 260, D.GOLD))):
        q = k.joint(p, (0, y, 0), q_axis("y", a))
        k.lit(q, (0, 0, 27), (6, 6, 6), glows(ramp, lambda p: 0.80), rot=q_mul(q_axis("x", 45), q_axis("z", 35)))


NOTE = ["..xxxxx", "..x...x", "..x...x", "..x...x", "xxx.xxx", "xxx.xxx"]


def hymn_book(k):
    """Hymn Book: an old book of songs, open at the one everybody knows, bound in white and gold, a green ribbon in it; its notes rise from the page."""
    t = k.t
    base = k.joint(t, (0, 8, 4), q_axis("x", 0), name="Open")

    def sheet_(side):
        def f(ctx, c):
            if ctx.face != "front":
                return c
            i, j = np.mgrid[0:ctx.h, 0:ctx.w]
            c = np.where((((i - 6) % 9 < 1) & (j > 3) & (j < ctx.w - 4))[..., None], np.array((150, 96, 60.0)), c)
            c = np.where((((i - 9) % 9 < 1) & (j > 3) & (j < ctx.w - 4))[..., None], np.array((190, 150, 104.0)), c)
            if side > 0:
                for a, row in enumerate(NOTE):
                    for b, ch in enumerate(row):
                        if ch == "x":
                            y0, x0 = ctx.h // 2 - 9 + 3 * a, ctx.w // 2 - 10 + 3 * b
                            c[y0:y0 + 3, x0:x0 + 3] = P["leaf1"]
            else:
                for a, b in ((10, 7), (13, 13), (19, 9), (22, 17), (28, 12), (31, 20), (37, 8), (40, 16)):
                    c[a:a + 3, b:b + 3] = np.array((44, 30, 40.0))
                    c[max(0, a - 5):a + 1, b + 2] = np.array((44, 30, 40.0))
            return c
        return f
    for s in (-1, 1):                                                                    # two halves, open toward him who reads (+z), its back away
        h = k.joint(base, (0, 22, 0), q_axis("y", s * -24), name="Half%d" % (s + 1))
        k.add(h, (s * 17, 0, -3), (35, 50, 3), mat("white", 1.45, -0.10, [mottle(5.0, 0.06, s)], [hem_gold]), p=8.0)
        k.add(h, (s * 16, 0, 1.5), (31, 46, 7), mat("page", 1.25, 0.06, [mottle(5.0, 0.06, s + 3)], [sheet_(s)]), p=8.0)
        for y in (-1, 1):
            k.add(h, (s * 31, y * 21, -3.4), (9, 9, 5), _g(0.06, 5 + s + y), p=4.0)
    k.add(base, (0, 22, -4), (7, 52, 6), mat("white", 1.45, -0.20), p=5.0)
    for y in (4, 22, 40):
        k.add(base, (0, y, -4.6), (9, 4, 7), _g(0.0, y), p=5.0)
    k.add(base, (3, -8, 6), (6, 18, 2), cloth("leaf", 0.14, 4), rot=q_axis("z", 8), p=5.0)
    k.add(base, (2, 24, 7.5), (4, 48, 2), cloth("leaf", 0.10, 5), rot=q_axis("z", 1), p=5.0)
    f = glows(["#1c5a34", "#3a9a54", "#7cd884", "#c8f8b8", "#ffffff"], lambda p: 0.62)
    n = k.joint(base, (0, 56, 6), name="Notes")                                             # the song
    for x, y, a in ((-12, 2, 8), (13, 12, -10)):
        j = k.joint(n, (x, y, 0), q_axis("z", a))
        k.lit(j, (0, 0, 0), (9, 7, 5), f, rot=q_axis("z", 20))
        k.lit(j, (4, 9, 0), (3, 18, 3), f)
        k.lit(j, (8, 16, 0), (8, 4, 3), f, rot=q_axis("z", -28))


def hem_gold(ctx, c):
    if ctx.face not in ("front", "back"):
        return c
    i, j = np.mgrid[0:ctx.h, 0:ctx.w]
    e = np.minimum(np.minimum(i, ctx.h - 1 - i), np.minimum(j, ctx.w - 1 - j))
    return np.where(((e > 1) & (e < 4))[..., None], P["gold3"], c)


def bell_mace(k):
    """Bell Mace: a golden bell on a white haft; it strikes the enemy and rings for the friends."""
    t = k.t
    k.shaft(-42, 44, wood("birch", 0.02, 2), 6, parent=t)
    grips(k, range(-26, 8, 9), (8, 7, 8), "leaf", 0.04)
    rings(k, ((-43, 7, 11), (13, 4, 9), (28, 3, 9)), _g)
    k.add(t, (0, -50, 0), (6, 8, 6), _g(0.10, 3), rot=q_axis("y", 45), p=3.0)
    b = k.joint(t, (0, 84, 0), name="Bell")
    y = 0
    for i, (w, h) in enumerate(((16, 7), (28, 8), (34, 20), (40, 9), (50, 6))):
        m = lambda s, i=i: metal("gold", 0.0 + 0.02 * i, s, [gold_leaves] if i == 2 else ())
        k.add(b, (0, y - h / 2.0, 0), (w, h, int(w * 0.76)), m(3 + i), p=4.0)
        k.add(b, (0, y - h / 2.0 - 0.4, 0), (int(w * 0.76), h - 1, w), m(8 + i), p=4.0)
        k.add(b, (0, y - h / 2.0 - 0.2, 0), (int(w * 0.80), h - 1, int(w * 0.80)), m(12 + i), rot=q_axis("y", 45), p=4.0)
        y -= h
    k.add(b, (0, y - 0.2, 0), (38, 1, 38), mat("coal", 1.2, -0.34), p=4.0)
    k.add(b, (0, 5, 0), (9, 12, 9), _g(0.08, 5), rot=q_axis("y", 45), p=4.0)
    k.lit(b, (0, 15, 0), (9, 11, 9), glows(D.MINT, heart(0.40, 0.92, 7)), rot=q_axis("y", 45))
    c = k.joint(b, (0, -44, 9), name="Clapper")
    k.add(c, (0, -10, 0), (3, 12, 3), metal("iron", 0.10, 4), p=4.0)
    k.add(c, (0, -19, 0), (9, 9, 9), metal("iron", 0.16, 5), rot=q_axis("y", 45), p=3.0)
    for s in (-1, 1):
        k.add(t, (s * 4, 22, -4), (2, 22, 7), cloth("leaf", 0.12, 5 + s), rot=q_mul(q_axis("x", 10), q_axis("z", s * 10)), p=5.0)


def gold_leaves(ctx, c):
    if ctx.face in ("top", "bottom"):
        return c
    i, j = np.mgrid[0:ctx.h, 0:ctx.w]
    y = i - ctx.h / 2.0
    c = np.where((np.abs(np.abs(y) - 6.2) < 0.7)[..., None], P["gold1"], c)
    d = np.abs((j % 9) - 4) + np.abs(y)
    return np.where((d < 4)[..., None], P["leaf2"], np.where((d < 5)[..., None], P["gold1"], c))


def lamp_staff(k):
    """Lamp Staff: a street lamp on a long green pole, all brass and glass; whoever it shines on cannot hide."""
    t = k.t
    br = lambda b, s, dec=(): metal("brass", b, s, dec)
    gr = lambda b, s: mat("leaf", 1.55, -0.34 + b, [mottle(5.0, 0.08, s)])
    k.shaft(-70, 52, gr(0.0, 2), 6, parent=t)
    grips(k, (-9, 0, 9), (8, 8, 8), "hide", 0.04)
    rings(k, ((-71, 8, 11), (-15, 4, 9), (15, 4, 9), (32, 3, 9), (50, 6, 13), (55, 5, 20)), br)
    j = k.joint(t, (0, 58, 0), name="House")
    k.add(j, (0, 1, 0), (28, 5, 28), br(0.0, 3), p=4.0)
    lo, hi = 4, 38
    lamp_ = glows(["#a85a10", "#f0a020", "#ffd45a", "#fff0a8", "#ffffff"], lambda p: 0.80 - 0.020 * np.abs(p[..., 1]))
    k.lit(j, (0, 20, 0), (13, 26, 13), glows(D.LIGHT, heart(0.52, 0.98, 12)), rot=q_axis("y", 45), name="Light")
    del lamp_

    def pane(size, _seed=1, **_how):                                                       # glass: a pale frame of light, open in its middle
        def paint(side, w, h, frame=None):
            img = np.zeros((h, w, 4), np.uint8)
            i, j_ = np.mgrid[0:h, 0:w]
            e = np.minimum(np.minimum(i, h - 1 - i), np.minimum(j_, w - 1 - j_))
            d = (i + j_) % 17
            on = (e < 1) | ((d < 4) & (i < h * 0.75)) | (d == 6)
            img[on] = (255, 232, 150, 255)
            img[(e < 1)] = (255, 250, 214, 255)
            return img
        return paint
    for a in range(4):
        q = k.joint(j, (0, 0, 0), q_axis("y", 90 * a))
        k.add(q, (12.5, 21, 12.5), (5, hi - lo + 2, 5), br(0.04, 5 + a), rot=q_axis("y", 45), p=4.0)
        k.lit(q, (0, 21, 12.5), (22, 32, 1), pane, cut=True)
    k.add(j, (0, 39, 0), (34, 6, 34), br(0.06, 9), p=4.0)
    k.add(j, (0, 45, 0), (25, 7, 25), gr(0.06, 4), p=4.0)
    k.add(j, (0, 51, 0), (15, 7, 15), gr(0.14, 5), rot=q_axis("y", 45), p=4.0)
    k.add(j, (0, 58, 0), (6, 11, 6), br(0.14, 10), rot=q_axis("y", 45), p=3.0)


def crossbow(k):
    """Crossbow: a stock of dark wood, arms of steel as wide as a door, a bolt on it as thick as a thumb: it goes through two."""
    t = k.t
    dw = lambda b, s: wood("hide", -0.02 + b, s)
    k.add(t, (0, 24, 0), (9, 84, 10), dw(0.0, 3), p=6.0)                                       # the stock, along +y
    k.add(t, (0, -26, 4), (10, 26, 14), dw(0.05, 4), rot=q_axis("x", -16), p=4.0)
    k.add(t, (0, -39, 8), (11, 6, 19), _g(-0.02, 5), rot=q_axis("x", -16), p=4.0)
    k.add(t, (0, 2, 10), (6, 8, 16), dw(0.08, 5), rot=q_axis("x", 20), p=4.0)                   # the handle (down, when it is aimed), the trigger
    k.add(t, (0, 12, 9), (3, 9, 7), metal("iron", 0.12, 4), rot=q_axis("x", -20), p=4.0)
    for y in (18, 42):
        k.add(t, (0, y, 0), (12, 5, 13), _g(0.04, y), p=5.0)
    k.add(t, (0, 58, 0), (16, 15, 14), metal("iron", 0.10, 6, [studs("gold", [(0, 0)], 1.4)]), p=4.0)
    for s in (-1, 1):                                                                      # its arms: three lengths that bend back
        x, y, a = s * 7.0, 60.0, 12.0
        for i, (n, w) in enumerate(((18, 9), (17, 7), (13, 6))):
            r = math.radians(a)
            dx, dy = s * math.cos(r), -math.sin(r) if i else math.sin(r) * 0.4
            k.add(t, (x + dx * n / 2, y + dy * n / 2, 0), (n + 3, w, 7 - i), _st(-0.02 + 0.05 * i, 5 + i + s), rot=q_axis("z", math.degrees(math.atan2(dy, dx))), p=4.0, cast=False)
            x, y, a = x + dx * n, y + dy * n, a + 15
        k.add(t, (x, y, 0), (7, 7, 8), _g(0.10, 9 + s), rot=q_axis("z", 45), p=3.0)
        ex, ey = x, y
        n = math.hypot(ex, ey - 24)                                                        # the string, drawn
        k.add(t, (ex / 2.0, (ey + 24) / 2.0, 6.5), (2, int(n), 2), mat("page", 1.2, 0.10), rot=q_axis("z", math.degrees(math.atan2(ey - 24, ex)) - 90), p=5.0, cast=False)
    k.add(t, (0, 24, 7), (6, 7, 6), metal("iron", 0.18, 7), p=4.0)
    k.add(t, (0, 51, 7.4), (4, 56, 4), wood("birch", 0.04, 6), p=5.0)                            # the bolt
    for i, (y, h, w) in enumerate(((81, 9, 12), (89, 8, 8), (95, 6, 4))):
        k.add(t, (0, y, 7.4), (w, h, 5 - i), _st(0.06 + 0.05 * i, 8 + i), p=4.0)
    for s in (-1, 1):
        k.add(t, (s * 4, 32, 8), (7, 13, 2), mat("orng", 1.5, 0.0), rot=q_axis("z", s * -14), p=4.0)
    torus(k, 7, 6, 4, 4, lambda i: metal("iron", 0.12, i), at=(0, 72, 0), on=t, a0=-10, a1=190)


def one_knife(k, on, i=0):
    """A knife made to be thrown: no guard, a ring behind, an orange tail."""
    st = lambda b, s, dec=(): _st(b, s, dec)
    k.add(on, (0, 2, 0), (4, 15, 5), wound("black", 2, 0.14, i + 3), p=5.0)
    q = k.joint(on, (0, -10, 0), q_axis("y", 90))
    torus(k, 4.0, 4, 3, 4, lambda n: st(0.06, n + i), at=(0, 0, 0), on=q)
    k.add(on, (0, 11, 0), (6, 4, 8), _g(0.04, 5 + i), p=4.0)
    for n, (y, h, w) in enumerate(((19, 13, 9), (30, 12, 11), (39, 8, 8), (45, 6, 4))):
        k.add(on, (0, y, 0), (4 - n // 2, h, w), st(0.02 + 0.03 * n, 6 + n + i, [fuller("steel", None, 0.8)]), p=6.0)
    k.add(on, (0.5, -20, -1.5), (2, 14, 5), cloth("orng", 0.10, 4 + i), rot=q_axis("x", 8 + 5 * i), p=5.0)


def throwing_knives(k):
    """Throwing Knives: three of them in one hand, spread like cards, an orange tail on each."""
    for i, a in enumerate((-30, 0, 30)):
        one_knife(k, k.joint(k.t, (1.6 * (i - 1), -4, 0), q_axis("x", a)), i)


def lone_knife(k):
    one_knife(k, k.joint(k.t, (0, -2, 0)), 1)


def old_rifle(k):
    """Old Rifle: longer than whoever shoots it, its barrel bound in brass and wide at the mouth; everybody hears where it is."""
    t = k.t
    dw = lambda b, s: wood("oak", 0.0 + b, s)
    k.add(t, (0, 22, 2), (11, 66, 13), dw(0.0, 3), p=5.0)                                         # its bed
    k.add(t, (0, -16, 6), (11, 20, 16), dw(0.05, 4), rot=q_axis("x", -22), p=4.0)                  # its stock bends down (+z, when it is aimed)
    k.add(t, (0, -36, 14), (12, 28, 24), dw(0.02, 5), rot=q_axis("x", -20), p=4.0)
    k.add(t, (0, -50, 19), (14, 6, 27), metal("brass", 0.02, 6), rot=q_axis("x", -20), p=4.0)
    ir = lambda b, s: metal("black", 0.12 + b, s)
    k.add(t, (0, 50, -4), (10, 90, 10), ir(0.0, 3), p=5.0)                                       # the barrel
    k.add(t, (0, 50, -4), (9, 89, 9), ir(0.06, 4), rot=q_axis("y", 45), p=5.0)
    for y in (22, 44, 62, 80):
        k.add(t, (0, y, -3.0 if y < 60 else -4), (14, 5, 19 if y < 60 else 14), metal("brass", 0.04, y), p=4.0)
    for i, (y, h, w) in enumerate(((92, 8, 15), (100, 9, 20), (107, 6, 25))):                        # its mouth
        k.add(t, (0, y, -4), (w, h, w), metal("brass", 0.02 + 0.04 * i, 7 + i), p=4.0)
        k.add(t, (0, y - 0.3, -4), (int(w * 0.92), h - 1, int(w * 0.92)), metal("brass", 0.0 + 0.04 * i, 9 + i), rot=q_axis("y", 45), p=4.0)
    k.add(t, (0, 110.2, -4), (17, 1, 17), mat("coal", 1.2, -0.36), p=4.0)
    k.add(t, (-6, 6, -3), (5, 14, 9), metal("steel", 0.04, 5), p=4.0)                             # the lock on the side the fight sees, its cock drawn, a flint
    k.add(t, (-7, 0, -9), (4, 12, 5), metal("steel", 0.12, 6), rot=q_axis("x", 32), p=4.0)
    k.add(t, (-7, 7, -13), (5, 6, 6), mat("stone", 1.4, 0.06), rot=q_axis("x", 45), p=3.0)
    k.lit(t, (-7, 14, -9), (4, 5, 5), glows(D.HOT, lambda p: 0.72), rot=q_axis("x", 45))
    torus_yz = k.joint(t, (0, 2, 9), q_axis("y", 90))
    torus(k, 7, 6, 3, 3, lambda i: metal("brass", 0.08, i), at=(0, 0, 0), on=torus_yz, a0=170, a1=380)
    k.add(t, (0, 2, 9), (3, 8, 3), metal("iron", 0.14, 6), rot=q_axis("x", -12), p=4.0)
    k.add(t, (0, 86, -11), (3, 5, 5), metal("gold", 0.10, 4), rot=q_axis("x", 45), p=3.0)


FACES = q_axis("y", 90)                                          # turns a weapon's broad side (the one the fight sees, -x) to who stands before it
# name: whose it is, the clips it is held by, what each hand has (a builder and the bone), how it stands when it floats: (builder, where, turned)
WEAPONS = {
    "Heavy Mace": ("Tank", "Mace", [(heavy_mace, "R-Attachment")], None), "Wall Shield": ("Tank", "Shield", [(wall_shield, "L-Attachment")], [(wall_shield, (0, 0, 0), q_axis("y", -90))]),
    "Grudge Club": ("Tank", "Club", [(grudge_club, "R-Attachment")], None), "Battleaxe": ("Warrior", "Battleaxe", [(battleaxe, "R-Attachment")], None),
    "Twin Daggers": ("Warrior", "Daggers", [(one_dagger, "R-Attachment"), (one_dagger, "L-Attachment")], [(one_dagger, (-9, 0, 3), q_mul(q_axis("z", -34), q_mul(q_axis("y", 180), FACES))), (one_dagger, (9, 0, -3), q_mul(q_axis("z", 34), FACES))]),
    "Long Spear": ("Warrior", "Spear", [(long_spear, "R-Attachment")], None), "Quick Wand": ("Mage", "Wand", [(quick_wand, "R-Attachment")], None),
    "Spellbook": ("Mage", "Spellbook", [(spellbook, "R-Attachment")], None), "Crystal Staff": ("Mage", "Staff", [(crystal_staff, "R-Attachment")], None),
    "Hymn Book": ("Healer", "Spellbook", [(hymn_book, "R-Attachment")], [(hymn_book, (0, 0, 0), B.QI)]), "Bell Mace": ("Healer", "Mace", [(bell_mace, "R-Attachment")], None),
    "Lamp Staff": ("Healer", "Staff", [(lamp_staff, "R-Attachment")], None), "Crossbow": ("Ranger", "Longsword", [(crossbow, "R-Attachment")], [(crossbow, (0, 0, 0), B.QI)]),
    "Throwing Knives": ("Ranger", "Daggers", [(throwing_knives, "R-Attachment"), (lone_knife, "L-Attachment")], [(throwing_knives, (0, 0, 0), FACES)]),
    "Old Rifle": ("Ranger", "Longsword", [(old_rifle, "R-Attachment")], None),
}


def floating(name):
    """A weapon as it stands over the chest: its middle at the origin, its broad side to the front."""
    def build(off=(0.0, 0.0, 0.0)):
        k = kit(11 + sorted(WEAPONS).index(name))
        turn = k.t
        for b, at, rot in WEAPONS[name][3] or [(WEAPONS[name][2][0][0], (0, 0, 0), FACES)]:
            k.t = k.joint(turn, tuple(a + o for a, o in zip(at, off)), rot)
            b(k)
        k.t = turn
        return k
    model = E6.finish(build().done(), 512)[0]
    lo, hi = box_of(model)
    return build(tuple(-(a + b) / 2.0 for a, b in zip(lo, hi)))


def held(name):
    """The same as an item in the hands: a root for each hand, named for the bone it hangs from."""
    k = E6.Kit(WEAPONS[name][2][0][1], 11 + sorted(WEAPONS).index(name))
    for i, (b, bone) in enumerate(WEAPONS[name][2]):
        if i:
            k.roots.append(Node(bone))
        k.t = k.joint(k.roots[i], (0, 0, 0))
        b(k)
    return k


# ------------------------------------------------------------------------------------------------ the three chests
def hoard(seed=3, hot=0.0):
    """Coins heaped to the brim, seen from above and from the side: rounds of gold one over the other, each with its own light."""
    gold = [np.array(c, float) for c in rgb(["#7a3a08", "#b8640e", "#e89a1e", "#ffc83c", "#ffe884", "#fffbe0"])]

    def make(size, _seed=1, **_how):
        def paint(side, w, h, frame=None):
            rnd = np.random.RandomState(seed + len(side) * 7 + w)
            i, j = np.mgrid[0:h, 0:w].astype(float)
            t = np.full((h, w), 0.24 + hot)
            for _ in range(max(6, w * h // 14)):
                x, y, r = rnd.uniform(-1, w + 1), rnd.uniform(-1, h + 1), rnd.uniform(2.4, 3.8)
                d = np.hypot(j - x, (i - y) * (1.0 if side in ("top", "bottom") else 1.5))
                v = rnd.uniform(0.44, 0.74) + hot
                t = np.where(d < r, v + 0.16 * ((x - j) + (y - i)) / r * 0.5, t)
                t = np.where(np.abs(d - r) < 0.55, v - 0.26, t)
                t = np.where((d < r * 0.45) & (d > r * 0.2), v + 0.14, t)
            q = np.clip(np.round(t * 12) / 12, 0.02, 0.98) * 5
            lo = np.minimum(q.astype(int), 4)
            R = np.array(gold)
            img = np.zeros((h, w, 4), np.uint8)
            img[..., :3] = np.round(R[lo] + (R[lo + 1] - R[lo]) * (q - lo)[..., None])
            img[..., 3] = 255
            return img
        return paint
    return make


RUBY = ["#3a0412", "#7a0c22", "#c01c34", "#f2545c", "#ffa8a0", "#ffe6e0"]
EMERALD = ["#04281c", "#0c5a3a", "#1e9a5a", "#5cdc8a", "#b8ffd0", "#f0fff4"]


JOLT = 9                                                                             # ticks (1/30 s) of a chest's one jolt


class Chest_:
    """A chest that stands shut behind those who guard it, jolts once and bursts open. w, d, h: its box; lid: how high its lid is."""

    def __init__(self, word, w, d, h, lid, seed):
        self.word, self.w, self.d, self.h, self.lid = word, w, d, h, lid
        self.k = k = E6.Kit("Root", seed)
        self.lift = k.joint(k.root, (0, 0, 0), name="Lift")
        self.top = k.joint(self.lift, (0, h, -d / 2.0), name="Lid")

    def inside(self, rim, more=()):
        """The heap in it and the light over it, seen as it opens."""
        k, w, d, h = self.k, self.w, self.d, self.h
        k.lit(self.lift, (0, h - 4.0, 0), (w - 8, 7, d - 8), hoard(3), name="Hoard")
        for i, (x, z, a, b_, c) in enumerate(((-w * 0.20, -2, 18, 9, 16), (w * 0.17, 3, 22, 12, 15), (0, -d * 0.14, 16, 8, 12)) + tuple(more)):
            k.lit(self.lift, (x, h + b_ / 2.0 - 3, z), (a, b_, c), hoard(5 + i, 0.04), rot=q_axis("y", 20 * i - 14), name="Heap%d" % i)
        for s in (-1, 1):
            k.add(self.lift, (s * (w / 2.0 - 2), h - 2, 0), (4, 6, d), rim(6 + s), p=5.0)
            k.add(self.lift, (0, h - 2, s * (d / 2.0 - 2)), (w - 8, 6, 4), rim(8 + s), p=5.0)
        self.rays, self.long = [], {}
        for i, (x, a, n, wd) in enumerate(((-0.30, 24, 66, 7), (-0.12, 9, 92, 9), (0.05, -3, 108, 10), (0.20, -14, 84, 8), (0.34, -29, 60, 6))):
            q = k.joint(self.lift, (x * w, h - 4, -2), q_axis("z", a), name="Ray%d" % i)
            k.lit(q, (0, 0, 0), (wd, n, 5), beam(D.GOLD), offset=(0, n / 2.0, 0), name="Beam%d" % i, cut=True)
            self.rays.append("Beam%d" % i)
            self.long["Beam%d" % i] = n
        return self

    def ray(self, name, wide, tall, seen=True):
        """A ray so much of its width and its length: a block is stretched about its middle, so it is moved down to keep its foot where it was."""
        tall = max(0.03, tall)
        return {"seen": seen, "big": (wide, tall, 1), "pos": (0, -0.5 * self.long[name] * (1 - tall), 0)}

    # Its clips. On: it drops out of the light (only where a giant left it no room to stand from the first). Loop: it stands shut, a faint light in its gap. Jolt_<Kind>: one jolt, and
    # the gap shines in the colour of the best thing in it. Opens: the lid flies up. Open: it stands open. Off: it shuts and sinks away.
    def _is(self, y=0.0, tilt=0.0, lid=0.0, gap=None, glow=0.0, rays=None):
        d = {"Lift": {"pos": (0, y, 0), "rot": q_axis("z", tilt)}, "Lid": {"rot": q_axis("x", lid)}}
        for kind in ("Faint",) + tuple(k.capitalize() for k in KINDS):
            d["Gap" + kind] = {"seen": gap == kind, "big": (1 + 0.02 * glow, max(0.05, glow), 1 + 0.03 * glow)}
        for i, n in enumerate(self.rays):
            wide, tall, seen_ = rays[i] if rays else (1.0, 0.03, False)
            d[n] = self.ray(n, wide, tall, seen_)
        return d

    def on(self, f, lands=13):
        return self._is(slams_(f, lands), M.quivers(f, lands, 4.0, 0.9, 6), gap="Faint", glow=0.5 * min(1.0, max(0.0, (f - lands) / 14.0)))

    def loop(self, f, n=150):
        return self._is(gap="Faint", glow=0.5 + 0.22 * math.sin(TAU * f / n))

    def jolt(self, f, kind, n=JOLT * 2):
        t = f / float(n)
        s = math.sin(math.pi * min(1.0, t * 1.25))
        return self._is(7.0 * abs(math.sin(TAU * t * 1.0)) * (0.55 + 0.45 * t), 6.0 * math.sin(TAU * t * 2.0) * s, -7.0 * abs(math.sin(TAU * t * 1.0 + 0.3)) * s, kind.capitalize(), 0.6 + 1.3 * t)

    def opens(self, f):
        a = -118 * min(1.0, 1 - math.exp(-f / 3.0)) + 17 * math.exp(-f / 7.0) * math.sin(f * 0.62) * (f > 3)          # up in four or five ticks, then it swings on its hinge
        rays = []
        for i in range(len(self.rays)):
            q = max(0.0, f - i % 3)
            up = 1 - math.exp(-q / 3.5)
            rays.append((0.4 + 0.6 * up, up * (1.12 if q < 16 else 1.12 - 0.42 * min(1.0, (q - 16) / 18.0)), f > 0))
        return self._is(-3.5 * math.exp(-f / 5.0), 0.0, a, rays=rays)

    def open(self, f, n=120):
        return self._is(lid=-118 + 1.4 * math.sin(TAU * f / n), rays=[(1.0, 0.70 + 0.10 * math.sin(TAU * f / n + 1.7 * i), True) for i in range(len(self.rays))])

    def off(self, f, shut=12, gone=36):
        t = min(1.0, f / float(shut))
        a = -118 * (1 - t * t) if f < shut else -7 * math.exp(-(f - shut) / 3.0) * abs(math.sin((f - shut) * 0.8))
        g = max(0.0, (f - shut - 5) / float(gone - shut - 5))
        return self._is(-(self.h + self.lid + 30) * g * g, M.quivers(f, shut, 2.0, 1.0, 5), a, rays=[(1.0, 0.70 * (1 - t), t < 0.8)] * len(self.rays))

    def thing(self, what, tall, wide):
        k, w, d, h = self.k, self.w, self.d, self.h
        for kind, ramp, t in [("Faint", D.GOLD, 0.52)] + [(n.capitalize(), KINDS[n], 0.66) for n in KINDS]:                 # the light in its gap
            g = k.lit(self.lift, (0, h + 0.5, 0), (w + 5, 5, d + 5), glows(ramp, lambda p, t=t: t + 0.10 * (np.abs(p[..., 1]) < 1)), name="Gap" + kind)
            g.shape.faces = ["front", "back", "left", "right"]                              # (its top and its bottom are inside: they need no paint)
        k.done()
        t = M.Thing(self.word, k, (36, self.on), (150, self.loop), (38, self.off), what, tall=tall, wide=wide)
        t.more = {"Jolt_" + n.capitalize(): (JOLT * 2, lambda f, n=n: self.jolt(f, n), False) for n in KINDS}
        t.more.update(Opens=(44, self.opens, False), Open=(120, self.open, True))
        return t


def slams_(f, lands, high=330.0, sinks=5.0):
    if f < lands:
        return high * (1 - (f / float(lands)) ** 1.8)
    g = f - lands
    return -sinks * math.exp(-g / 3.5) * math.cos(0.9 * g) + (9.0 * math.sin(math.pi * (g - 4) / 9.0) if 4 < g < 13 else 0.0)


def beam(ramp):
    """A blade of light: white at its foot, thinning into single texels toward its end."""
    R = np.array([np.array(c, float) for c in rgb(ramp)])

    def make(size, _seed=1, **_how):
        def paint(side, w, h, frame=None):
            i, j = np.mgrid[0:h, 0:w]
            v = 1 - (i + 0.5) / h                                                   # 0 at its foot, 1 at its end
            img = np.zeros((h, w, 4), np.uint8)
            if side in ("top", "bottom"):
                return img
            q = np.clip(np.round((0.94 - 0.62 * v) * 10) / 10, 0, 0.98) * (len(R) - 1)
            lo = np.minimum(q.astype(int), len(R) - 2)
            img[..., :3] = np.round(R[lo] + (R[lo + 1] - R[lo]) * (q - lo)[..., None])
            bayer = np.array(((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5)))[i % 4, j % 4] / 16.0
            e = np.minimum(j + 0.5, w - j - 0.5) / (w / 2.0)
            on = bayer < np.clip(1.55 * (1 - v) + 0.35 * e - 0.10, 0, 1.01)
            img[..., 3] = np.where(on, 255, 0)
            return img
        return paint
    return make


def rivets(key, step=9, inset=2.6, r=1.0):
    """A row of nails along the edges of a block's front and sides."""
    def f(ctx, c):
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w].astype(float)
        a = np.minimum(np.abs(i - inset), np.abs(i - (ctx.h - 1 - inset)))
        b = np.abs((j - ctx.w / 2.0 + step / 2.0) % step - step / 2.0)
        d = np.maximum(a, b)
        c = np.where((d < r + 0.8)[..., None], c * 0.5, c)
        return np.where((d < r)[..., None], P[key + "4"], c)
    return f


def planks(wide=9, seed=3):
    """Boards that lie one over the other, each its own tone, a dark line between."""
    def f(ctx, c):
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        row = i // wide
        c = c * (0.84 + 0.30 * bust3.cell_rand(row * 3 + 1, seed))[..., None]
        c = np.where((i % wide == 0)[..., None], c * 0.45, c)
        c = np.where((i % wide == 1)[..., None], c + (255 - c) * 0.14, c)
        knot = np.hypot((j - ctx.w * 0.27) * 0.6, i - wide * 1.5)
        return np.where(((knot < 2.4) & (knot > 1.2))[..., None], c * 0.6, c)
    return f


def wooden_chest():
    """The wooden chest, after a plain fight: oak boards, two straps of iron, a rope to carry it by; a sprig grows on its lid."""
    c = Chest_("Chest_Wood", 78, 50, 34, 22, 81)
    k = c.k
    wd = lambda b, s: mat("oak", 1.45, -0.06 + b, [E6.grain(2.2, 0.12, s), mottle(6.0, 0.10, s)], [planks(9, s)])
    ir = lambda b, s, dec=(): metal("iron", b, s, [rusty(s, 0.24)] + list(dec))
    k.add(c.lift, (0, 16, 0), (78, 32, 50), wd(0.0, 3), p=8.0, name="Box")
    k.add(c.lift, (0, 2, 0), (82, 5, 54), wood("bark", 0.08, 4), p=5.0)
    c.inside(lambda s: wood("oak", 0.08, s))
    for s in (-1, 1):
        k.add(c.lift, (s * 25, 17, 0), (9, 34, 54), ir(0.04, 5 + s, [rivets("iron", 9)]), p=5.0)
        k.add(c.lift, (s * 41, 21, 0), (4, 5, 22), wound("cord", 3, 0.04, s + 4), p=5.0)
        for z in (-1, 1):
            k.add(c.lift, (s * 41, 25, z * 10), (5, 9, 5), wound("cord", 2, 0.10, s + z), p=4.0)
    lid = c.top
    k.add(lid, (0, 6, 25), (80, 12, 52), wd(0.04, 6), p=7.0)
    k.add(lid, (0, 15, 25), (80, 8, 38), wd(0.10, 7), p=6.0)
    k.add(lid, (0, 20, 25), (80, 5, 22), wd(0.14, 8), p=5.0)
    for s in (-1, 1):
        for y, z, h, d in ((6, 25, 14, 56), (15, 25, 10, 42), (20.5, 25, 6, 26)):
            k.add(lid, (s * 25, y, z), (9, h, d), ir(0.08, 9 + s + int(y), [rivets("iron", 9)] if y == 6 else ()), p=5.0)
    k.add(lid, (0, 0, 52), (15, 15, 5), ir(0.12, 12), p=4.0)
    k.add(lid, (0, -1, 55), (5, 7, 1), mat("coal", 1.2, -0.36), p=4.0)
    for i, (a, n) in enumerate(((24, 12), (-30, 10))):
        k.add(lid, (-34 + 3 * i, 25 + 3 * i, 18), (7, n, 3), mat("leaf", 1.5, 0.06, [mottle(3.0, 0.10, i)]), rot=q_axis("z", a), p=4.0)
    return c.thing(wooden_chest.__doc__, 1.0, 1.4)


def iron_chest():
    """The iron chest, after an elite and after a small boss: plates riveted one over the other, brass at its corners, teeth along its lid, a red stone for a lock."""
    c = Chest_("Chest_Iron", 86, 54, 38, 25, 83)
    k = c.k
    st = lambda b, s, dec=(): metal("black", 0.16 + b, s, dec)
    br = lambda b, s: metal("brass", b, s)

    def cross_plates(ctx, col):
        if ctx.face not in ("front", "back"):
            return col
        q = mid(ctx)
        for x in (-22, 22):
            d = np.abs(np.abs(q[..., 0] - x) + np.abs(q[..., 1]) - 11)
            col = np.where((d < 1.1)[..., None], P["steel4"], col)
            col = np.where(((np.abs(q[..., 0] - x) + np.abs(q[..., 1])) < 3)[..., None], P["brass3"], col)
        return col
    k.add(c.lift, (0, 20, 0), (86, 34, 54), st(0.0, 3, [rivets("steel", 10), cross_plates]), p=8.0, name="Box")
    c.inside(lambda s: metal("steel", 0.0, s))
    k.add(c.lift, (0, 5, 0), (91, 7, 59), metal("steel", -0.04, 4), p=5.0)
    for s in (-1, 1):
        for z in (-1, 1):
            k.add(c.lift, (s * 42, 20, z * 26), (10, 38, 10), br(0.0, 5 + s + z), p=4.0)
            k.add(c.lift, (s * 43, 3, z * 27), (15, 9, 15), br(0.08, 8 + s + z), p=3.6)
        k.add(c.lift, (s * 45, 22, 0), (5, 5, 24), metal("steel", 0.06, 6 + s), p=4.0)
        for z in (-10, 10):
            k.add(c.lift, (s * 45, 27, z), (6, 10, 5), metal("steel", 0.10, 7 + s), p=4.0)
    lid = c.top
    k.add(lid, (0, 6, 27), (88, 13, 56), st(0.04, 9, [rivets("steel", 10)]), p=7.0)
    k.add(lid, (0, 16, 27), (84, 9, 44), st(0.10, 10), p=6.0)
    k.add(lid, (0, 22, 27), (72, 6, 28), st(0.16, 11), p=5.0)
    for x in (-42, 42):
        for y, h, d in ((6, 16, 60), (16, 12, 48)):
            k.add(lid, (x, y, 27), (8, h, d), br(0.04, 12 + y), p=5.0)
    k.add(lid, (0, 13, 27), (12, 25, 60), metal("steel", 0.04, 13, [rivets("brass", 8)]), p=5.0)
    for i in range(6):                                                                     # its teeth
        x = (-33, -22, -12, 12, 22, 33)[i]
        k.add(lid, (x, -3, 55), (7, 7, 4), metal("steel", 0.18, 14 + i), rot=q_axis("z", 45), p=3.4)
    k.add(lid, (0, -2, 56), (21, 21, 6), br(0.10, 15), rot=q_axis("z", 45), p=4.0)
    k.lit(lid, (0, -2, 59), (11, 11, 5), glows(RUBY, heart(0.40, 0.92, 9)), rot=q_axis("z", 45), name="Stone")
    return c.thing(iron_chest.__doc__, 1.1, 1.5)


def golden_chest():
    """The golden chest, after the ruler of a land: red lacquer in frames of gold, lion's feet, a crown on its lid with three stones in it."""
    c = Chest_("Chest_Gold", 100, 60, 44, 30, 85)
    k = c.k
    g = lambda b, s, dec=(): metal("gold", b, s, dec)

    def scroll(ctx, col):                                                                  # gold thread in the lacquer
        q = mid(ctx)
        u = q[..., 0] if ctx.face in ("front", "back", "top", "bottom") else q[..., 2]
        v = q[..., 1] if ctx.face not in ("top", "bottom") else q[..., 2]
        a = np.abs(np.hypot((np.abs(u) % 22) - 11, v) - 6.5) < 0.9
        b = (np.hypot((np.abs(u) % 22) - 11, v) < 2.0)
        return np.where((a | b)[..., None], P["gold4"], col)
    red = lambda b, s: mat("crim", 1.5, -0.10 + b, [mottle(6.0, 0.08, s)], [scroll])
    k.add(c.lift, (0, 25, 0), (96, 34, 56), red(0.0, 3), p=8.0, name="Box")
    c.inside(lambda s: g(0.08, s), more=((-6, 6, 26, 15, 18),))
    for y, h in ((8, 9), (40, 7)):
        k.add(c.lift, (0, y, 0), (102, h, 62), g(0.0, y), p=5.0) if y == 8 else None
    for s in (-1, 1):
        k.add(c.lift, (0, 39, s * 29), (98, 6, 5), g(0.08, 4 + s), p=5.0)
        k.add(c.lift, (s * 49, 39, 0), (5, 6, 58), g(0.06, 6 + s), p=5.0)
        for z in (-1, 1):
            k.add(c.lift, (s * 48, 25, z * 28), (12, 34, 12), g(0.04, 5 + s + z), p=4.0)
            k.add(c.lift, (s * 49, 5, z * 30), (17, 11, 19), g(0.10, 8 + s + z), rot=q_axis("y", s * z * 45), p=3.4)
    k.add(c.lift, (0, 24, 29), (16, 34, 5), g(0.06, 9), p=5.0)
    k.lit(c.lift, (0, 22, 32), (10, 10, 4), glows(EMERALD, heart(0.40, 0.92, 8)), rot=q_axis("z", 45))
    lid = c.top
    k.add(lid, (0, 5, 30), (102, 9, 62), g(0.04, 10), p=5.0)
    k.add(lid, (0, 14, 30), (96, 12, 52), red(0.06, 11), p=6.0)
    k.add(lid, (0, 22, 30), (92, 7, 36), red(0.12, 12), p=6.0)
    for x in (-46, -24, 24, 46):
        for y, h, d in ((14, 14, 56), (22.5, 9, 40)):
            k.add(lid, (x, y, 30), (8, h, d), g(0.06, 13 + abs(x) // 9 + int(y)), p=5.0)
    k.add(lid, (0, 27, 30), (38, 6, 26), g(0.06, 15), p=5.0)                                 # the crown
    for i, (x, h) in enumerate(((-15, 14), (0, 21), (15, 14))):
        k.add(lid, (x, 29 + h / 2.0, 41), (9, h, 5), g(0.12, 16 + i), p=4.0)
        k.lit(lid, (x, 31 + h, 41), (7, 7, 7), glows((RUBY, BLUE_GLASS, RUBY)[i], heart(0.42, 0.92, 6)), rot=q_axis("z", 45))
    k.add(lid, (0, 1, 61), (24, 22, 6), g(0.12, 20), p=4.0)
    k.lit(lid, (0, 1, 64), (13, 13, 5), glows(RUBY, heart(0.40, 0.92, 10)), rot=q_axis("z", 45), name="Stone")
    return c.thing(golden_chest.__doc__, 1.5, 1.7)


KINDS = {"bottle": ["#06301e", "#0e6a3a", "#22b05a", "#6ef08c", "#d8ffd8"], "charm": ["#0a1c5a", "#1a48b8", "#3a8cf4", "#8cd0ff", "#eefaff"],
         "weapon": ["#200a4a", "#4c1a9a", "#8a40e4", "#c890ff", "#f8ecff"], "relic": ["#5a2404", "#b05c0a", "#f0a01e", "#ffd860", "#fffbe0"]}


def star():
    """A star for a fight well fought: it stands on the chest's lid till that opens, and flies to him."""
    k = E6.Kit("Root", 97)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    g = lambda b, s: metal("gold", 0.08 + b, s)
    for i in range(5):
        q = k.joint(lift, (0, 0, 0), q_axis("z", 72 * i))
        k.add(q, (0, 5.4, 0), (8, 9, 5), g(0.03 * (i % 2), 3 + i), p=4.0)
        k.add(q, (0, 11.4, 0), (4, 6, 4), g(0.12, 8 + i), p=4.0)
    k.lit(lift, (0, 0, 0), (9, 9, 7), glows(D.LIGHT, lambda p: 0.80), rot=q_axis("z", 45), name="Heart")
    k.done()
    pop = lambda f: 1 - math.exp(-f / 3.0) * math.cos(0.55 * f)
    parts = [n for n, x in k.by.items() if x.shape.kind != "none"]
    return M.Thing("Chest_Star", k, (24, lambda f: {"Lift": {"rot": q_axis("y", 540.0 * (1 - M.out(min(1.0, f / 20.0), 2))), "pos": (0, 10 * math.exp(-f / 5.0) * abs(math.cos(0.42 * f)), 0)}, **{n: {"big": max(0.03, pop(f))} for n in parts}}),
                   (120, lambda f: {"Lift": {"rot": q_axis("y", 24 * math.sin(TAU * f / 120.0)), "pos": (0, 1.2 * math.sin(TAU * f / 60.0), 0)}}),
                   (12, lambda f: {"Lift": {"rot": q_axis("y", 220.0 * f / 12.0)}, **{n: {"big": max(0.03, 1 - f / 12.0), "seen": f < 12} for n in parts}}), star.__doc__, tall=0.5, wide=0.5)


def dimmed(ramp, by):
    return ["#%02x%02x%02x" % tuple(int(round(v * by)) for v in c) for c in rgb(ramp)]


HIGH = {"bottle": 3, "charm": 5, "weapon": 8, "relic": 24}                                # how high a thing's light goes up, blocks: from afar he sees what there is


def shaft_of_light(ramp, h, foot=0.94, top=0.30):
    """A thin pillar's side: bright at its foot, single texels toward its end."""
    R = np.array([np.array(c, float) for c in rgb(ramp)])

    def paint(side, w, h_, frame=None):
        i, j = np.mgrid[0:h_, 0:w]
        v = 1 - (i + 0.5) / h_
        img = np.zeros((h_, w, 4), np.uint8)
        q = np.clip(np.round((foot - (foot - top) * v ** 0.6) * 12) / 12, 0, 0.98) * (len(R) - 1)
        lo = np.minimum(q.astype(int), len(R) - 2)
        img[..., :3] = np.round(R[lo] + (R[lo + 1] - R[lo]) * (q - lo)[..., None])
        bayer = np.array(((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5)))[i % 4, j % 4] / 16.0
        e = np.minimum(j + 0.5, w - j - 0.5) / (w / 2.0)
        img[..., 3] = np.where(bayer < np.clip(1.05 * (1 - v) ** 0.8 + 0.40 * e - 0.22, 0, 1.01), 255, 0)
        return img
    return paint


def pillar(kind, night=False):
    """The light of a thing: a ring on the ground and light out of it to the thing's feet, in the colour of its kind; behind it a thin pillar as high as its kind is dear. By night, when nothing else is lit, all of it is quieter."""
    k = E6.Kit("Root", 90)
    ramp = KINDS[kind] if not night else dimmed(KINDS[kind], 0.62)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    for r, n, w, h, t in ((21, 12, 4, 3, 0.62), (14, 8, 3, 2, 0.86)):
        j = k.joint(lift, (0, 1.6, 0), name="Ring%d" % r)
        torus(k, r, n, w, h, lambda i, t=t: glows(ramp, lambda p: t), on=j, flat=True, lit=True)
    for i in range(3):
        k.lit(lift, (0, 2, 0), (22 - 5 * (i == 2), 46, 2), beam(ramp), offset=(0, 23, 0), rot=q_axis("y", 60 * i), name="Beam%d" % i, cut=True)
    k.lit(lift, (0, 2, 0), (7, 50, 7), beam(ramp[1:] + ["#ffffff"] if not night else ramp), offset=(0, 25, 0), rot=q_axis("y", 45), name="Core", cut=True)
    high = HIGH[kind] * (0.7 if night else 1.0) * 64
    back = k.joint(lift, (0, 0, -26), name="Tall")                                         # behind the thing, so that it never stands before it
    px = int(min(high, 480))
    for i in range(2):
        n = Node("Shaft%d" % i, pivot=(0, 0, 0), rot=q_axis("y", 90 * i), shape=Shape("quad", (12, px, 0), offset=(0, high / 2.0, 0), stretch=(1, high / px, 1), shading="fullbright", double_sided=True, transparent=True,
                                                                                    painter=shaft_of_light(ramp, px, 0.94 if not night else 0.80)))
        back.add(n)
        k.keep(n, "Shaft%d" % i)
    motes = []
    for i in range(4):
        q = k.joint(lift, (0, 0, 0), q_axis("y", 90 * i + 20), name="Orbit%d" % i)
        k.lit(q, (0, 6 + 11 * i, 13), (3, 3, 3), glows(ramp, lambda p: 0.92), rot=q_axis("y", 45), name="Mote%d" % i)
        motes.append("Mote%d" % i)
    k.done()
    N = 120

    def look_(f, up=1.0, tall=1.0):
        d = {"Ring21": {"rot": q_axis("y", 90.0 * f / N)}, "Ring14": {"rot": q_axis("y", -45.0 * 2 * f / N)}}
        for i in range(3):
            q = max(0.02, up * (0.94 + 0.06 * math.sin(TAU * 2 * f / N + 1.3 * i)))
            d["Beam%d" % i] = {"big": (0.90 + 0.10 * math.sin(TAU * f / N + 2.1 * i), q, 1), "pos": (0, -23 * (1 - q), 0)}
        d["Core"] = {"big": (1, max(0.02, up), 1), "pos": (0, -25 * (1 - up), 0)}
        t_ = max(0.02, tall)
        for i in range(2):
            d["Shaft%d" % i] = {"big": (0.80 + 0.20 * math.sin(TAU * f / N + 1.6 * i) if tall > 0.9 else 1.0, t_, 1), "pos": (0, -high / 2.0 * (1 - t_), 0), "seen": tall > 0.02}
        for i, m in enumerate(motes):
            t = (f / float(N) + 0.25 * i) % 1.0
            d[m] = {"pos": (0, 38 * t * up - 11 * i, 0), "seen": up > 0.5 and t < 0.92}
        return d
    return M.Thing("Thing_Light_" + kind.capitalize() + "_Night" * night, k, (24, lambda f: look_(f, M.out(min(1.0, f / 16.0), 2.4), M.out(min(1.0, f / 11.0), 2.0))), (N, lambda f: look_(f)),
                   (16, lambda f: look_(f, 1 - M.ease(0, 15, f), 1 - M.ease(0, 11, f))), pillar.__doc__, tall=1.0, wide=0.6)


# ------------------------------------------------------------------------------------------------ what a chest holds for the base: one kind a land
def loot_timber():
    """Timber: three squared beams tied with a rope, pale where they were sawn."""
    k = E6.Kit("Root", 94)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")

    def ends(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q = mid(ctx)
        r = np.maximum(np.abs(q[..., 1]), np.abs(q[..., 2]))
        return np.where(((r % 2.6) < 1.0)[..., None], P["oak3"], P["oak5"])
    m = lambda b, s: mat("bark", 1.5, 0.02 + b, [E6.grain(1.7, 0.18, s), mottle(5.0, 0.10, s)], [ends])
    for i, (x, y, z, n) in enumerate(((0, -6, 6.5, 38), (2, -6, -6.5, 36), (-1, 6, 0, 38))):
        k.add(lift, (x, y, z), (n, 12, 12), m(0.05 * i, 3 + i), rot=q_axis("x", (0, 2, -3)[i]), p=6.0)
    for x in (-10, 10):
        k.add(lift, (x, -6, 0), (5, 15, 28), wound("cord", 2, 0.06, 5 + x), p=5.0)
        k.add(lift, (x, 6, 0), (5, 15, 15), wound("cord", 2, 0.10, 6 + x), p=5.0)
    k.done()
    return M.small("Loot_Timber", k, loot_timber.__doc__, 72)


def loot_stone():
    """Stone: a cut block with a corner off it, moss on its back, a smaller one leaning on it."""
    k = E6.Kit("Root", 95)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")

    def cut(ctx, c):
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        e = np.minimum(np.minimum(i, ctx.h - 1 - i), np.minimum(j, ctx.w - 1 - j))
        c = np.where((e == 2)[..., None], c * 0.70, c)
        c = np.where((((i * 2 + j * 3) % 13 == 0) & (e > 3))[..., None], c * 0.78, c)
        if ctx.face == "top":
            c = np.where((W6.noise(j, i, 4.0, 3) > 0.55)[..., None], c * 0.4 + P["moss4"] * 0.6, c)
        return c
    m = lambda b, s: mat("stone", 1.45, 0.06 + b, [mottle(3.4, 0.14, s), mottle(1.6, 0.08, s + 4)], [cut])
    k.add(lift, (-2, -2, 0), (28, 22, 25), m(0.0, 3), rot=q_axis("y", 8), p=8.0)
    k.add(lift, (-2, -2.5, 0), (24, 20, 29), m(-0.06, 4), rot=q_axis("y", 8), p=8.0)
    k.add(lift, (11, 11, 3), (15, 11, 14), m(0.10, 5), rot=q_mul(q_axis("y", 34), q_axis("z", -12)), p=6.0)
    k.done()
    return M.small("Loot_Stone", k, loot_stone.__doc__, 72)


def loot_crystal():
    """Crystal: five blue points out of one root, light in them."""
    k = E6.Kit("Root", 96)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    ice = ["#123a6a", "#1f74b4", "#38b6e6", "#86ecfa", "#d8fffc", "#ffffff"]
    k.add(lift, (0, -14, 0), (20, 8, 17), mat("obs", 1.6, 0.0, [mottle(4.0, 0.12, 3)]), rot=q_axis("y", 20), p=4.0)
    for i, (x, z, w, h, a, b) in enumerate(((0, 0, 10, 36, 0, 0), (7, 2, 8, 25, -28, 6), (-7, -1, 8, 27, 26, -5), (2, -7, 7, 20, -8, -34), (-2, 7, 7, 19, 10, 36))):
        j = k.joint(lift, (x * 0.6, -13, z * 0.6), q_mul(q_axis("z", a), q_axis("x", b)))
        f = glows(ice, lambda p, h=h: 0.46 + 0.42 * p[..., 1] / h + 0.12 * (np.abs(p[..., 0] - 1.5) < 1.0))
        k.lit(j, (0, h / 2.0, 0), (w, h, w), f, rot=q_axis("y", 45))
        k.lit(j, (0, h, 0), (int(w * 0.72),) * 3, f, rot=q_mul(q_axis("y", 45), q_mul(q_axis("z", 35.3), q_axis("x", 45))))
    k.done()
    return M.small("Loot_Crystal", k, loot_crystal.__doc__, 72)


STUFF = {"Loot_Timber": loot_timber, "Loot_Stone": loot_stone, "Loot_Crystal": loot_crystal}
LIDS = {"Chest_Wood": 0.88, "Chest_Iron": 0.98, "Chest_Gold": 1.24}                        # how high the lid is where its stars stand, blocks (before the gold one's crown), and how wide it is
WIDE = {"Chest_Wood": 1.28, "Chest_Iron": 1.42, "Chest_Gold": 1.6}
CHESTS = {"Chest_Wood": wooden_chest, "Chest_Iron": iron_chest, "Chest_Gold": golden_chest}
PILLARS = {"Thing_Light_" + n.capitalize() + "_Night" * night: (lambda n=n, night=night: pillar(n, night)) for n in KINDS for night in (False, True)}
# what glimmers in an open chest falls on the ground before it, no further than a man's length: a colour's three levels (0 to 15) are how far it reaches (tech notes, ColorLight)
LIGHTS = {"Chest_Wood": {"Color": "#320", "Radius": 2}, "Chest_Iron": {"Color": "#430", "Radius": 2}, "Chest_Gold": {"Color": "#541", "Radius": 2}}


# ------------------------------------------------------------------------------------------------ to look at
import fast3 as F3                                              # noqa: E402  (the fast renderer, for looking)

OUT = os.environ.get("THINGS_OUT", "/home/claude/swarm-2026-12-21/s4-chest/out/")
KIND = {**{n: "weapon" for n in WEAPONS}, **{n: "charm" for n in CHARMS}, **{n: "bottle" for n in BOTTLES}, **{n: "relic" for n in RELICS}}
MAKES = {**{n: (lambda n=n: floating(n)) for n in WEAPONS}, **CHARMS, **BOTTLES, **RELICS}
_MADE = {}


def made(name):
    """(model, atlas, clip, how many nodes) of a thing, as it floats."""
    if name not in _MADE:
        for width in (128, 256, 512):
            try:
                out = E6.finish(MAKES[name]().done(), width)
            except AssertionError:
                continue
            if out[1].shape[0] <= width:
                break
        _MADE[name] = out
    return _MADE[name]


def seen(name, size, az=28, el=14, high=None, bg=((92, 122, 84), (66, 92, 62)), look=None, ssaa=3):
    m, atlas, _clip, _n = made(name)
    s = F3.Scene()
    s.add(F3.Model(m, atlas))
    lo, hi = extent(name)
    mid_ = look or tuple((a + b) / 2 / 64 for a, b in zip(lo, hi))
    a, e, d = math.radians(az), math.radians(el), 9.0
    high = high or fits(name, a, e) / 64 * 1.10
    eye = (mid_[0] + d * math.sin(a) * math.cos(e), mid_[1] + d * math.sin(e), mid_[2] + d * math.cos(a) * math.cos(e))
    return Image.fromarray(s.picture(eye, mid_, 2 * math.degrees(math.atan(high / 2 / d)), (size, size), day=dict(F3.DAY, top=bg[0], low=bg[1]), shadows=False, ssaa=ssaa))


_CORNERS = {}


def corners(name):
    """Where the corners of all a thing's blocks lie, in texels."""
    if name not in _CORNERS:
        _CORNERS[name] = corners_of(made(name)[0])
    return _CORNERS[name]


def extent(name):
    """The box a thing lies in, in texels: (least, most)."""
    c = corners(name)
    return c.min(0), c.max(0)


def fits(name, a, e):
    """How many texels a square picture must hold, seen from that side."""
    c = corners(name)
    c = c - (c.min(0) + c.max(0)) / 2
    right = c @ np.array((math.cos(a), 0, -math.sin(a)))
    up = c @ np.array((-math.sin(a) * math.sin(e), math.cos(e), -math.cos(a) * math.sin(e)))
    return 2 * max(np.abs(right).max(), np.abs(up).max())


def sheet(names, path, cell=250, cols=4):
    """Each large and turned, from its other side, and at 72 and 48 pixels on a dark ground as the road at night has it."""
    rows = -(-len(names) // cols)
    w, h = cell + 90, cell + 26
    board = Image.new("RGB", (cols * w, rows * h), (18, 20, 28))
    for i, n in enumerate(names):
        x, y = (i % cols) * w, (i // cols) * h
        board.paste(seen(n, cell), (x + 2, y + 24))
        board.paste(seen(n, 84, az=-118, el=10, bg=((60, 70, 92), (44, 52, 70))), (x + cell + 4, y + 24))
        board.paste(seen(n, 72, az=0, el=8, bg=((40, 46, 60), (28, 32, 44))), (x + cell + 4, y + 112))
        board.paste(seen(n, 48, az=20, el=8, bg=((40, 46, 60), (28, 32, 44))), (x + cell + 4, y + 188))
        m = made(n)
        E6.text(board, (x + 4, y + 4), "%s  %d, %dx%d" % (n, m[3], m[1].shape[1], m[1].shape[0]), 13)
    board.save(path)
    print(path, board.size)


# ------------------------------------------------------------------------------------------------ the pictures of the interface: drawn from the models
GROUNDS = {"bottle": ((4, 26, 18), (18, 104, 62)), "charm": ((6, 14, 52), (24, 74, 158)), "weapon": ((24, 8, 54), (92, 40, 158)), "relic": ((46, 20, 4), (176, 98, 16))}
RIMS = {"bottle": ((168, 255, 190), (52, 190, 100), (8, 60, 36)), "charm": ((184, 226, 255), (62, 138, 246), (10, 34, 104)), "weapon": ((234, 206, 255), (158, 86, 240), (44, 14, 98)),
        "relic": ((255, 246, 190), (246, 178, 44), (112, 56, 8))}
GLOWS = {"bottle": (120, 255, 160), "charm": (110, 190, 255), "weapon": (190, 120, 255), "relic": (255, 206, 96)}
# how each is looked at: turned (degrees), from above, leaned over (minus: its head to the right), how large (1: it just fits), what of its height is in the middle
LOOKED = {"weapon": (24, 8, -38, 1.0, 0.5), "charm": (24, 14, -6, 1.02, 0.5), "bottle": (26, 14, -10, 1.0, 0.5), "relic": (22, 12, -5, 1.02, 0.5),
          "Heavy Mace": (24, 8, -38, 1.42, 0.67), "Wall Shield": (-26, 8, -8, 1.02, 0.5), "Grudge Club": (28, 8, -24, 1.42, 0.68), "Battleaxe": (18, 8, -32, 1.42, 0.70), "Twin Daggers": (12, 8, 0, 1.06, 0.5),
          "Long Spear": (24, 8, -42, 2.25, 0.84), "Quick Wand": (24, 8, -34, 1.12, 0.60), "Spellbook": (30, 14, -10, 1.0, 0.5), "Crystal Staff": (24, 8, -32, 1.72, 0.78), "Hymn Book": (20, 12, -7, 1.03, 0.5),
          "Bell Mace": (24, 6, -30, 1.60, 0.74), "Lamp Staff": (24, 10, -28, 1.72, 0.80), "Crossbow": (22, 14, -40, 1.08, 0.52), "Throwing Knives": (16, 8, 8, 1.06, 0.52), "Old Rifle": (26, 8, -46, 1.42, 0.58),
          "Long Candle": (24, 12, -9, 1.02, 0.5), "War Horn": (18, 10, 4, 1.06, 0.5), "Lucky Coin": (24, 6, -10, 1.02, 0.5), "Thorn Collar": (14, 10, -8, 1.06, 0.5), "Mirror Shard": (16, 8, -16, 1.06, 0.5),
          "Red Tooth": (18, 8, 4, 1.06, 0.48), "Iron Boots": (32, 14, 0, 1.02, 0.5), "Black Ribbon": (12, 8, -7, 1.08, 0.5), "Chief's Horn": (10, 14, -4, 1.10, 0.5), "Golem's Heart": (22, 10, -5, 1.06, 0.5), "Void Eye": (16, 6, -10, 1.02, 0.5), "Bear Claw": (14, 6, -8, 1.04, 0.5),
          "Stone Crown": (22, 16, -6, 1.06, 0.5), "Glass Ring": (22, 10, -14, 1.04, 0.5), "Ember Ring": (22, 10, 10, 1.04, 0.5), "Dancing Shoes": (8, 10, -4, 1.03, 0.5)}


def alone(name, px, seen=None, turn=0.0, great=False):
    """A thing by itself on nothing, leaned as its picture has it: (RGBA, its own light)."""
    yaw, el, roll, zoom, at = LOOKED.get(name) or LOOKED[KIND[name]] if seen is None else seen
    m, atlas, _clip, _n = made(name)
    turn_ = F3.about("z", roll) @ F3.about("x", el) @ F3.about("y", yaw + turn)
    c = corners(name)
    lo, hi = c.min(0), c.max(0)
    mid_ = (lo + hi) / 2
    mid_ = np.array((mid_[0], lo[1] + (hi[1] - lo[1]) * at, mid_[2]))
    q = (c - mid_) @ turn_.T
    if at == 0.5:                                                                  # what is seen of it lies in the middle, not its box
        off = (q[:, :2].min(0) + q[:, :2].max(0)) / 2
        q[:, :2] -= off
        mid_ = mid_ + turn_.T @ np.array((off[0], off[1], 0))
    span = 2 * np.abs((c - (lo + hi) / 2) @ turn_.T)[:, :2].max() / zoom * 1.12
    far = 30.0
    fov = 2 * math.degrees(math.atan(span / 64.0 / 2 / far))
    fm = F3.Model(m, gilded(m, atlas) if great else atlas)
    got = []
    for bg, bloom in ((0, 0), (255, 0), (0, 1.0)):
        s = F3.Scene()
        s.add(fm, None, turn_, 1.0, tuple(-(turn_ @ (mid_ / 64.0))))
        got.append(s.picture((0, 0, far), (0, 0, 0), fov, (px, px), ssaa=3, day=dict(F3.DAY, top=(bg,) * 3, low=(bg,) * 3), bloom=bloom, shadows=False).astype(np.float32))
    a = np.clip(1 - (got[1] - got[0]).mean(-1) / 255.0, 0, 1)
    rgb = np.where(a[..., None] > 0.02, got[0] / np.maximum(a, 0.02)[..., None], 0)
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA"), np.clip(got[2] - got[0], 0, 255)


def toned(rgb_, deep=1.16, rich=1.18):
    """A picture's tones drawn a little further apart, its colours a little stronger: it is seen at sixty units."""
    x = rgb_.astype(np.float32) / 255
    g = x.mean(-1, keepdims=True)
    x = g + (x - g) * rich
    x = np.clip(x, 0, 1)
    return np.clip((x ** 1.10 - 0.5) * deep + 0.5, 0, 1) * 255


def sparkle(d, x, y, r, col):
    for a, b in ((r, r * 0.16), (r * 0.16, r)):
        d.polygon([(x - a, y), (x, y - b), (x + a, y), (x, y + b)], fill=col)
    d.rectangle((x - r * 0.18, y - r * 0.18, x + r * 0.18, y + r * 0.18), fill=(255, 255, 255, 255))


def painting(name, great=False):
    """A thing's picture, square, 512 px: on a hewn ground in the colour of its kind, light behind it, a dark line round it."""
    import brush3
    import paint3
    N, kind = brush3.N, KIND[name]
    seed = 5 + sorted(MAKES).index(name)
    lo, hi = GROUNDS[kind]
    base = paint3.backdrop(lo, hi, 0.46, 0.44, seed=seed)
    b = np.asarray(base).astype(np.float32)
    i, j = np.mgrid[0:N, 0:N] / float(N)
    r = np.hypot(j - 0.48, i - 0.46)
    b[..., :3] += np.array(GLOWS[kind], np.float32) * (0.42 * np.clip(1 - r / 0.52, 0, 1) ** 1.6)[..., None]        # light behind it
    ang = np.arctan2(i - 0.46, j - 0.48)
    ray = np.clip(np.sin(ang * 7 + seed) * 0.5 + 0.5, 0, 1) ** 3 * np.clip(1 - r / 0.72, 0, 1)
    b[..., :3] += np.array(GLOWS[kind], np.float32) * (0.20 * ray)[..., None]
    b[..., :3] *= (1 - 0.50 * np.clip((r - 0.42) / 0.34, 0, 1))[..., None]
    base = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), "RGBA")
    rnd = np.random.RandomState(seed)
    d = ImageDraw.Draw(base)
    for _ in range(9):                                                                # sparks behind it
        x, y = rnd.uniform(0.08, 0.92, 2) * N
        sparkle(d, x, y, rnd.uniform(7, 15), RIMS[kind][0] + (255,))
    thing, light = alone(name, N, great=great)
    t = np.asarray(thing).copy()
    t[..., :3] = toned(t[..., :3])
    thing = Image.fromarray(t, "RGBA")
    base = paint3.glow(base, thing, GLOWS[kind], radius=26, strength=0.55)
    base = paint3.cast(base, thing, dx=0.030, dy=0.040, soft=5.0, dark=0.62)
    a = thing.split()[3]
    import cv2
    m = np.asarray(a)
    ring = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    line = Image.fromarray(np.dstack([np.full((N, N), v, np.uint8) for v in tuple(int(c * 0.35) for c in lo)] + [ring]), "RGBA")
    base.alpha_composite(line)
    base.alpha_composite(thing)
    b = np.asarray(base).astype(np.float32)
    b[..., :3] = 255 - (255 - b[..., :3]) * (1 - np.clip(light * 0.55, 0, 235) / 255.0)
    base = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(base)
    for x, y, r_ in ((0.80, 0.17, 24), (0.17, 0.74, 17)) + (((0.84, 0.66, 26), (0.24, 0.20, 20)) if great else ()):
        sparkle(d, x * N, y * N, r_, (255, 255, 255, 255))
    return base


def cell(name, great=False):
    """Its cell in the kit: 72 units at the kit's scale, a rim in the colour of its kind inside the iron lip; its great version's rim is gold, and broader."""
    import hud3
    import kit3
    pic = painting(name, great)
    n, pts, m = hud3.cell_shape(72, kit3.ST)
    im = pic.resize((n, n), Image.LANCZOS)
    hi, mid_, lo = RIMS["relic" if great else KIND[name]]
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    d = ImageDraw.Draw(out)
    c = n * 0.14
    for k, (w, light, dark) in enumerate(((2, (8, 8, 16), (8, 8, 16)), (4, hi, mid_), (2, mid_, lo), (2, lo, lo)) + (((3, hi, mid_), (2, lo, lo)) if great else ())):   # a dark line, the rim's lit edge, its side, a dark line
        o = (0, 2, 6, 8, 11, 14)[k]
        q = hud3.shape((o, o, n - 1 - o, n - 1 - o), max(2, c - o * 0.6), kit3.ST["corner"])
        hud3.edges(d, q, light + (255,), dark + (255,), w)
    for x, y in ((0, 0), (1, 0), (0, 1), (1, 1)):                                        # a stud at each corner
        p = (13 if x == 0 else n - 14, 13 if y == 0 else n - 14)
        d.rectangle((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=lo + (255,))
        d.rectangle((p[0] - 3, p[1] - 3, p[0] + 2, p[1] + 2), fill=hi + (255,))
    a = np.asarray(out).copy()
    a[..., 3] = np.minimum(a[..., 3], np.asarray(m))
    return Image.fromarray(a, "RGBA")


def pictures(names, path, cols=8, great=False):
    """All of them as the kit has them (96 px), as they are shown (80 px on his screen), and at 40."""
    w, h = 250, 220
    board = Image.new("RGB", (cols * w, -(-len(names) // cols) * h), (26, 30, 42))
    for i, n in enumerate(names):
        x, y = i % cols * w, i // cols * h
        c = cell(n, great)
        big = c.resize((160, 160), Image.LANCZOS)
        board.paste(big, (x + 6, y + 28), big)
        for px, (dx, dy) in ((60, (176, 28)), (40, (176, 100))):
            q = c.resize((px, px), Image.LANCZOS)
            board.paste(q, (x + dx, y + dy), q)
        E6.text(board, (x + 6, y + 6), n, 15)
    board.save(path)
    print(path, board.size)


# ------------------------------------------------------------------------------------------------ the pack's files
# The forty-five things move alike: one set of clips on their joint Turn serves them all.
def risen(f, n=40):
    """It has just come up out of the chest: it spins fast, slower, and stands with its face to the front."""
    t = min(1.0, f / float(n))
    return {"Turn": {"rot": q_axis("y", -720.0 * (1 - t) ** 3.4), "pos": (0, 5.0 * math.sin(math.pi * t) * (1 - t), 0)}}


def turning(f, n=300):
    """It turns slowly to one side and to the other, its face always to him: a flat thing seen on its edge is nothing."""
    return {"Turn": {"rot": q_mul(q_axis("y", 28 * math.sin(TAU * f / n)), q_axis("z", 2.5 * math.sin(TAU * 2 * f / n + 0.6))), "pos": (0, 2.6 * math.sin(TAU * 2 * f / n), 0)}}


def carried(f, n=240):
    """It hangs in the air beside whoever has it."""
    return {"Turn": {"rot": q_mul(q_axis("y", 15 * math.sin(TAU * f / n)), q_axis("z", 3.5 * math.sin(TAU * 2 * f / n + 0.8))), "pos": (0, 2.4 * math.sin(TAU * 2 * f / n), 0)}}


def fires(f, n=50):
    """It does what it is there for: up with a whirl, a moment high, down again."""
    t = min(1.0, f / float(n))
    up = math.sin(math.pi * min(1.0, t * 1.15)) if t * 1.15 < 1 else 0.0
    return {"Turn": {"rot": q_axis("y", 720.0 * M.out(t, 2.6)), "pos": (0, 26.0 * up, 0)}}


def leaving(f, n=16):
    t = min(1.0, f / float(n))
    return {"Turn": {"rot": q_axis("y", 300.0 * t * t), "pos": (0, 6.0 * t, 0)}}


CLIPS = {"On": (40, risen, False), "Loop": (300, turning, True), "Worn": (240, carried, True), "Fires": (50, fires, False), "Off": (16, leaving, False)}
PIECES = {**CHESTS, **PILLARS, **STUFF, "Chest_Star": star}                                             # what moments6 exports with its own (its words)
NO_ROAD = ("Wall Shield",)                                                            # what is held beside his own weapon has no item for the road (the others: tools/hands_rpg.py found)
FOUND = os.path.join(P3.REPO, "assets", "Common", "Items", "FragmentRPG", "Found")
ABOUT = ("What a won fight leaves, as it is seen (rules: rpg/things.json, by the same names). Written by design/render/things6.py; never by hand. things: word, its piece in rpg/pieces.json as it floats over the chest (its middle is what is placed; clips "
         "On, Loop, Off, and Worn and Fires as a hero carries it); model; kit, its picture in the interface's kit; kind; tall, wide, blocks; for a weapon whose it is, its item for a fight (hand) and for the road (road), and whether it goes in the off hand (off); great: found again it becomes its great version, whose word, model, picture and items have _Great behind their names. "
         "chests, by what was won; lights, by kind; stuff, what a chest holds for the base.")


def key(name):
    """A thing's name as its files have it: Chief's Horn is ChiefsHorn."""
    return "".join(c for c in name if c.isalnum())


GREAT = ("weapon", "charm")                                                        # what may be found again and becomes its great version: the same model in a richer paint, a light of its own


def words():
    """Every thing's word among the pieces, its great version's too."""
    return ["Thing_" + key(n) + "_Great" * g for n in MAKES for g in ((False, True) if KIND[n] in GREAT else (False,))]


def item_of(name):
    """What follows Rpg_Hand_ in a found weapon's item: the first word is the set of clips it is held by (world/Hands)."""
    return "%s_%s" % (WEAPONS[name][1], key(name))


def shared_clips():
    k = kit(1)
    return {n: M.clip_of(k.roots, frames, how, loops) for n, (frames, how, loops) in CLIPS.items()}


def kit_pieces():
    """Every thing's picture for the interface's kit (kit3.pieces), painted once for as long as its model stays as it is."""
    import hashlib
    import kit6
    src = hashlib.sha1(b"".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), "rb").read() for f in ("things6.py", "gear6.py"))).hexdigest()[:16]
    out = {}
    for n in MAKES:
        for great in (False, True) if KIND[n] in GREAT else (False,):
            own = key(n) + "_Great" * great
            path = os.path.join(kit6.CACHE, "got-%s-%s.png" % (src, own))
            if not os.path.exists(path):
                os.makedirs(kit6.CACHE, exist_ok=True)
                cell(n, great).save(path)
            out["Got_" + own] = (Image.open(path).convert("RGBA"), 0)
    return out


def export():
    """The things' models with their clips, the weapons as they are held, what moments6 writes for us, the pictures, and rpg/treasure.json."""
    import kit3
    common = os.path.join(P3.REPO, "assets", "Common", "Items", "FragmentRPG", "Props")
    models = os.path.join(P3.REPO, "assets", "Server", "Models")
    for folder, begins in ((common, "Thing_"), (models, "Rpg_Thing_")):                 # what is made no more goes
        for f in os.listdir(folder):
            if f.startswith(begins):
                os.remove(os.path.join(folder, f))
    where = os.path.join(common, "Animations", "Thing")
    os.makedirs(where, exist_ok=True)
    clips = shared_clips()
    for n, c in clips.items():
        with open(os.path.join(where, n + ".blockyanim"), "w") as f:
            json.dump(c, f)
            f.write("\n")
    sets = {n: {"Animations": [{"Animation": "Items/FragmentRPG/Props/Animations/Thing/%s.blockyanim" % n, "Looping": CLIPS[n][2], "BlendingDuration": 0}]} for n in CLIPS}
    rows, held_ = {}, set()
    for n in MAKES:
        model, atlas, _c, nodes = made(n)
        assert nodes <= 64 and max(atlas.shape[:2]) <= 512 and not atlas.shape[0] % 32 and not atlas.shape[1] % 32, (n, nodes, atlas.shape)
        lo, hi = extent(n)
        name = "Thing_" + key(n)
        with open(os.path.join(common, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
            f.write("\n")
        Image.fromarray(atlas, "RGBA").save(os.path.join(common, name + "_Texture.png"), optimize=True)
        great = KIND[n] in GREAT
        if great:
            Image.fromarray(gilded(model, atlas), "RGBA").save(os.path.join(common, name + "_Great_Texture.png"), optimize=True)
        reach = max(abs(float(v)) for v in (lo[0], hi[0], lo[2], hi[2])) / 64
        w, d, u = round(min(1.5, reach) + 0.05, 2), round(float(lo[1]) / 64 - 0.05, 2), round(float(hi[1]) / 64 + 0.05, 2)
        asset = {"Model": "Items/FragmentRPG/Props/%s.blockymodel" % name, "Texture": "Items/FragmentRPG/Props/%s_Texture.png" % name, "EyeHeight": 0.9, "MinScale": 1.0, "MaxScale": 1.0,
                 "HitBox": {"Min": {"X": -w, "Y": d, "Z": -w}, "Max": {"X": w, "Y": u, "Z": w}}, "AnimationSets": sets}
        for own in (name, name + "_Great") if great else (name,):
            with open(os.path.join(models, "Rpg_%s.json" % own), "w") as f:
                json.dump(asset if own == name else {**asset, "Texture": "Items/FragmentRPG/Props/%s_Texture.png" % own, "Light": {"Color": "#320", "Radius": 2}}, f, indent=2)
                f.write("\n")
        row = {"word": name, "model": "Rpg_" + name, "kit": "Got_" + key(n), "kind": KIND[n], "tall": round(float(hi[1] - lo[1]) / 64, 2), "wide": round(2 * reach, 2), **({"great": True} if great else {})}
        line = "%-16s %2d nodes, %dx%d" % (n, nodes, atlas.shape[1], atlas.shape[0])
        if n in WEAPONS:
            for width in (128, 256, 512):
                try:
                    m, at, _c, count = E6.finish(held(n).done(), width)
                except AssertionError:
                    continue
                if at.shape[0] <= width:
                    break
            assert count <= 64 and max(at.shape[:2]) <= 512, (n, count, at.shape)
            held_ |= E6.write(FOUND, key(n), json.loads(json.dumps(m)), at)
            Image.fromarray(gilded(m, at), "RGBA").save(os.path.join(FOUND, key(n) + "_Great.png"), optimize=True)
            held_.add(key(n) + "_Great.png")
            row.update(cls=WEAPONS[n][0], hand="Rpg_Hand_" + item_of(n))
            if n not in NO_ROAD:
                row["road"] = "Rpg_Road_" + item_of(n)
            if WEAPONS[n][2][0][1] == "L-Attachment":
                row["off"] = True
            line += ", held %d nodes, %dx%d" % (count, at.shape[1], at.shape[0])
        rows[n] = row
        print(line)
    for f in set(os.listdir(FOUND)) - held_:
        os.remove(os.path.join(FOUND, f))
    with open(os.path.join(M.RPG, "treasure.json"), "w") as f:
        f.write('{\n "about": %s,\n "things": {\n' % json.dumps(ABOUT))
        f.write(",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in rows.items()))
        f.write("\n },\n")
        f.write(' "chests": %s,\n' % json.dumps({k.split("_")[1].lower(): {"word": k, "lid": LIDS[k], "wide": WIDE[k]} for k in CHESTS}))
        f.write(' "lights": %s,\n' % json.dumps({k: "Thing_Light_" + k.capitalize() for k in KINDS}))
        f.write(' "stuff": {"timber": "Loot_Timber", "stone": "Loot_Stone", "crystal": "Loot_Crystal"}\n}\n')
    M.export(tuple(PIECES))
    man = json.load(open(kit3.MANIFEST))
    for old in [k for k in man if k.startswith("Got_")]:
        del man[old]
    for f in os.listdir(kit3.PACK):
        if f.startswith("Got_"):
            os.remove(os.path.join(kit3.PACK, f))
    size = sum(kit3.put(n, im, border, kit3.PACK, man) for n, (im, border) in kit_pieces().items())
    json.dump(man, open(kit3.MANIFEST, "w"), indent=1, sort_keys=True)
    print(len(rows), "things,", len(PIECES), "pieces,", size // 1024, "KB of pictures")


def in_hands(name):
    """A found weapon as band6 stands somebody with it: (a model, which hand) for each of its roots."""
    m, atlas, _c, _n = E6.finish(held(name).done(), 512)
    return [(F3.Model({**m, "nodes": [n]}, atlas), "left" if n["name"].startswith("L") else "right") for n in m["nodes"]]


CARRIED = (-0.50, 1.58, 0.26, 0.42)                              # where a charm hangs beside its hero, seen by the fight's eye: behind, up, toward the eye, blocks; how large


def the_band(path, block=120.0, cell_=(250, 300), kinds=("meadow", "earth", "sand"), charms=True):
    """Each class with each of its three weapons, a charm beside them, as the fight's eye sees them."""
    import band6
    by = {}
    for n in WEAPONS:
        by.setdefault(WEAPONS[n][0], []).append(n)
    ch = list(CHARMS)
    board = Image.new("RGB", (cell_[0] * 5, cell_[1] * 3), (18, 20, 28))
    i = 0
    for x, (cls, names) in enumerate(by.items()):
        for y, n in enumerate(names):
            s = F3.Scene()
            s.add(E6.ground_model(kinds[y]))
            gear = in_hands(n)
            if n == "Wall Shield":
                gear = [("sword", "right")] + gear
            band6.stand(s, band6.FIRST[cls], y + 1, gear=gear)
            if charms:
                c = ch[i % len(ch)]
                m, atlas, _c, _k = made(c)
                s.add(F3.Model(m, atlas), None, F3.turned(24), CARRIED[3], CARRIED[:3])
                i += 1
            board.paste(E6.view(s, (0.10, 1.18, 0), None, block, (cell_[0] - 2, cell_[1] - 2)), (x * cell_[0], y * cell_[1]))
            E6.text(board, (x * cell_[0] + 6, y * cell_[1] + 5), "%s%s" % (n, " + " + c if charms else ""), 13)
    board.save(path)
    print(path, board.size)


def film(words, path, shots=(("On", 5), ("On", 13), ("On", 30), ("On", 46), ("On", 60), ("On", 66), ("On", 78), ("Loop", 40), ("Off", 8), ("Off", 24)), size=(300, 300), eye=(1.5, 2.3, 5.4), at=(0, 0.75, 0), fov=30, hour=12, cols=5):
    """A thing that comes and goes, at moments of its clips, on a lawn."""
    rows = []
    for w in words:
        t = {**PIECES, "Loot_Coin": M.loot_coin, "Loot_Bread": M.loot_bread}[w]()
        m, atlas, clips, n = t.build()
        print(w, n, "nodes,", atlas.shape[1::-1], {c: v["duration"] for c, v in clips.items()})
        fm = F3.Model(m, atlas, clips)
        for clip, f in shots:
            s = F3.Scene()
            M.lawn("meadow").put(s, [], (-5, 5, -7, 3))
            s.add(fm, fm.pose(clip, f * 1000 / 60.0, loops=False), F3.turned(0), 1.0, (0, 0.02, 0))
            rows.append(("%s %s %d" % (w, clip, f), s.picture(eye, at, fov, size, 2, F3.light(hour))))
    board = Image.new("RGB", (size[0] * cols, size[1] * -(-len(rows) // cols)), (17, 19, 26))
    for i, (word, im) in enumerate(rows):
        board.paste(Image.fromarray(im), (i % cols * size[0], i // cols * size[1]))
        E6.text(board, (i % cols * size[0] + 6, i // cols * size[1] + 4), word, 13)
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[1:]
    if a[:1] == ["band"]:
        the_band(a[1] if len(a) > 1 else OUT + "band.png")
    if a[:1] == ["export"]:
        export()
    if a[:1] == ["pictures"]:
        which = [n for n in MAKES if len(a) < 2 or a[1] in (KIND[n], "all") or n in a[1].split(",")]
        pictures(which, a[2] if len(a) > 2 else OUT + "pictures.png", great=a[3:4] == ["great"])
    if a[:1] == ["film"]:                                         # a chest or a pillar in its moments
        film(a[1].split(","), a[2])
    if a[:1] == ["look"]:
        kinds = set(KIND.values())
        which = [n for n in MAKES if len(a) < 2 or a[1] == KIND[n] or n in a[1].split(",")]
        sheet(which, a[2] if len(a) > 2 else OUT + "look.png")
