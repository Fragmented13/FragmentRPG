"""Skill icons, painted. Angel, Nov 29: the 24 by 24 sprites read as 8 or 16 bit, and Hytale is denser than that (64 px
a unit for characters, tools and weapons, 32 for blocks). The game's own ability icons (Common/Icons/Abilities, read
in place) are 128 px paintings: a dark field in the element's hue with hard rays, a bold subject in four or five flat
tones from deep to white-hot with hard edges between them, a dark outline, a glow. These are our own pictures in that
language: none copies one of the game's.

python3 paint3.py          (out/p3/painted.png: every icon at 128 px and at the 72 px it is shown at)
"""
import math
import os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

N = 512                                   # drawn at this size, kept at 128
OUT = "/home/claude/render/out/p3/"

FIRE = [(92, 16, 10), (190, 48, 16), (245, 120, 24), (255, 196, 64), (255, 246, 200)]
ICE = [(14, 44, 110), (36, 108, 200), (96, 184, 246), (180, 232, 255), (250, 254, 255)]
STEEL = [(40, 48, 70), (96, 110, 140), (160, 174, 200), (220, 228, 242), (255, 255, 255)]
GOLD = [(110, 62, 10), (190, 124, 28), (240, 184, 64), (255, 226, 130), (255, 250, 214)]
TEAL = [(8, 56, 60), (20, 116, 110), (60, 180, 150), (150, 232, 200), (236, 255, 244)]
BLOOD = [(80, 8, 24), (160, 24, 48), (226, 60, 80), (255, 140, 150), (255, 230, 232)]
BONE = [(96, 80, 60), (170, 150, 120), (226, 212, 184), (250, 244, 226), (255, 255, 255)]
WOOD = [(52, 30, 14), (104, 64, 30), (156, 104, 54), (206, 156, 96), (240, 206, 150)]
AMBER = [(70, 36, 8), (150, 84, 20), (220, 140, 40), (250, 200, 96), (255, 240, 190)]
CLOTH = [(18, 26, 86), (38, 60, 150), (72, 108, 210), (140, 176, 246), (226, 236, 255)]


def L():
    return Image.new("RGBA", (N, N), (0, 0, 0, 0))


def P(pts):
    return [(x * N, y * N) for x, y in pts]


def poly(im, pts, col):
    ImageDraw.Draw(im).polygon(P(pts), fill=tuple(col) + (255,) if len(col) == 3 else tuple(col))


def disc(im, cx, cy, r, col, ry=None):
    ry = ry or r
    ImageDraw.Draw(im).ellipse([(cx - r) * N, (cy - ry) * N, (cx + r) * N, (cy + ry) * N], fill=tuple(col) + (255,) if len(col) == 3 else tuple(col))


def ring(im, cx, cy, r, col, w, ry=None):
    ry = ry or r
    ImageDraw.Draw(im).ellipse([(cx - r) * N, (cy - ry) * N, (cx + r) * N, (cy + ry) * N], outline=tuple(col) + (255,), width=int(w * N))


def turn(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def grow(pts, cx, cy, k):
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts]


def crescent(cx, cy, r, a0, a1, w, p=1.0, skew=1.0, n=48):
    """A swoosh along an arc from a0 to a1 degrees: nothing at its ends, w thick at its fullest."""
    o, i_ = [], []
    for k in range(n + 1):
        t = k / n
        a = math.radians(a0 + (a1 - a0) * t)
        th = w * (math.sin(math.pi * t ** skew) ** p) / 2
        o.append((cx + (r + th) * math.cos(a), cy + (r + th) * math.sin(a)))
        i_.append((cx + (r - th) * math.cos(a), cy + (r - th) * math.sin(a)))
    return o + i_[::-1]


_PEAK = {}


def drop(cx, cy, w, h, lean=0.0, curl=0.0, m=1.5, n=64):
    """A tongue of flame or a drop: round at its base (cx, cy), pointed h above it; lean moves the tip, curl bends it."""
    if m not in _PEAK:
        _PEAK[m] = max(math.sin(a) * math.sin(a / 2) ** m for a in np.linspace(0.01, math.pi, 200))
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        up = (math.cos(a) + 1) / 2
        x = (w / 2) * math.sin(a) * abs(math.sin(a / 2)) ** m / _PEAK[m]
        pts.append((cx + x + lean * up ** 1.5 + curl * math.sin(math.pi * up), cy - h * up))
    return pts


def star(cx, cy, r, r2=None, k=4, rot=0.0):
    r2 = r * 0.26 if r2 is None else r2
    return [(cx + (r if i % 2 == 0 else r2) * math.cos(rot + math.pi * i / k),
             cy + (r if i % 2 == 0 else r2) * math.sin(rot + math.pi * i / k)) for i in range(2 * k)]


def backdrop(dark, mid, cx=0.5, cy=0.5, rays=13, seed=1, lit=None):
    """The field: dark in the element's hue, lighter round (cx, cy), with hard rays out from there and dark corners."""
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    t = (np.clip(1 - r / 0.72, 0, 1) ** 1.3)[..., None]
    base = np.array(dark, np.float32) * (1 - t) + np.array(mid, np.float32) * t
    im = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
    rng = np.random.default_rng(seed)
    rl = L()
    d = ImageDraw.Draw(rl)
    tone = lit or tuple(min(255, int(v * 1.45 + 14)) for v in mid)
    for i in range(rays):
        a = 2 * math.pi * (i + rng.uniform(-0.32, 0.32)) / rays
        w = rng.uniform(0.025, 0.085)
        d.polygon(P([(cx, cy), (cx + 1.3 * math.cos(a - w), cy + 1.3 * math.sin(a - w)),
                     (cx + 1.3 * math.cos(a + w), cy + 1.3 * math.sin(a + w))]), fill=tone + (int(rng.uniform(46, 120)),))
    im.alpha_composite(rl)
    v = np.clip((np.maximum(np.abs(xx - 0.5), np.abs(yy - 0.5)) - 0.27) / 0.25, 0, 1) ** 1.4
    shade = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    shade.putalpha(Image.fromarray((v * 165).astype(np.uint8)))
    im.alpha_composite(shade)
    return im


def outlined(layer, colour, px=8):
    """The layer with a dark edge all round it."""
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(px * 0.55)).point(lambda v: 255 if v > 24 else 0)
    a = a.filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", (N, N), tuple(colour) + (0,))
    out.putalpha(a)
    out.alpha_composite(layer)
    return out


CAST = True                                 # a subject throws a shadow on what is behind it (the fourth pass)


def cast(base, layer, dx=0.032, dy=0.046, soft=4.0, dark=0.60):
    """A layer's shadow on the picture under it: down and to the right, flat, its edge firm."""
    if not CAST:
        return base
    ox, oy = int(dx * N), int(dy * N)
    a = ImageChops.offset(layer.split()[3].filter(ImageFilter.GaussianBlur(soft)), ox, oy)
    a.paste(0, (0, 0, ox, N))
    a.paste(0, (0, 0, N, oy))
    k = np.asarray(a, np.float32) / 255.0 * dark
    b = np.asarray(base).astype(np.float32)
    b[..., :3] *= (1 - k[..., None])
    return Image.fromarray(b.astype(np.uint8), "RGBA")


def glow(base, layer, colour, radius=30, strength=0.9):
    """Light from a layer laid on the picture under it: never past white."""
    a = np.asarray(layer.split()[3].filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255.0 * strength
    b = np.asarray(base).astype(np.float32)
    c = np.array(colour, np.float32) / 255.0
    b[..., :3] = 255 - (255 - b[..., :3]) * (1 - np.clip(a, 0, 1)[..., None] * c[None, None, :])
    return Image.fromarray(b.astype(np.uint8), "RGBA")


def sparks(im, spots, col=(255, 255, 255), rot=0.0):
    for x, y, r in spots:
        poly(im, star(x, y, r, rot=rot), col)


def strip(p0, p1, w0, w1):
    """A straight bar from p0 to p1, w0 wide at its start and w1 at its end, with the unit vectors along and across."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    pts = [(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
           (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)]
    return pts, (ux, uy), (nx, ny)


def at(p0, p1, t, off=0.0):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy)
    return (p0[0] + dx * t - dy / ln * off, p0[1] + dy * t + dx / ln * off)


# ------------------------------------------------------------------------------------------------ the pictures
def strike():
    im = backdrop((14, 20, 40), (46, 64, 112), 0.44, 0.56, seed=1)
    sw = L()
    poly(sw, crescent(0.66, 0.74, 0.50, 172, 292, 0.20, p=0.8, skew=0.8), ICE[2])
    poly(sw, crescent(0.66, 0.74, 0.52, 180, 288, 0.10, p=0.8, skew=0.8), ICE[3])
    poly(sw, crescent(0.66, 0.74, 0.54, 190, 282, 0.035, p=0.8, skew=0.8), ICE[4])
    im = glow(im, sw, ICE[2], 26, 0.8)
    im = cast(im, sw)
    im.alpha_composite(outlined(sw, (10, 22, 60), 7))
    a, b = (0.17, 0.85), (0.83, 0.17)
    o = L()
    poly(o, [at(a, b, 0.30, -0.045), at(a, b, 0.90, -0.045), at(a, b, 1.0), at(a, b, 0.90, 0.045), at(a, b, 0.30, 0.045)], STEEL[2])
    poly(o, [at(a, b, 0.30, -0.045), at(a, b, 0.90, -0.045), at(a, b, 1.0), at(a, b, 0.30, 0.0)], STEEL[4])
    poly(o, [at(a, b, 0.30, 0.012), at(a, b, 0.95, 0.012), at(a, b, 0.90, 0.045), at(a, b, 0.30, 0.045)], STEEL[1])
    poly(o, [at(a, b, 0.22, -0.13), at(a, b, 0.30, -0.13), at(a, b, 0.30, 0.13), at(a, b, 0.22, 0.13)], GOLD[2])
    poly(o, [at(a, b, 0.22, -0.13), at(a, b, 0.30, -0.13), at(a, b, 0.30, -0.02), at(a, b, 0.22, -0.02)], GOLD[3])
    poly(o, [at(a, b, 0.04, -0.028), at(a, b, 0.22, -0.028), at(a, b, 0.22, 0.028), at(a, b, 0.04, 0.028)], WOOD[2])
    poly(o, [at(a, b, 0.04, 0.0), at(a, b, 0.22, 0.0), at(a, b, 0.22, 0.028), at(a, b, 0.04, 0.028)], WOOD[1])
    cx, cy = at(a, b, 0.03)
    disc(o, cx, cy, 0.05, GOLD[2])
    disc(o, cx - 0.012, cy - 0.012, 0.022, GOLD[4])
    im = cast(im, o)
    im.alpha_composite(outlined(o, (10, 12, 26), 8))
    sparks(im, [(0.80, 0.20, 0.085), (0.30, 0.30, 0.04), (0.62, 0.80, 0.03)])
    return im


def fireball():
    im = backdrop((38, 6, 6), (124, 26, 10), 0.60, 0.60, seed=2)
    cx, cy = 0.60, 0.60
    f = L()
    for w, h, ang, curl, c in [(0.40, 0.66, -52, 0.03, FIRE[1]), (0.24, 0.50, -86, -0.04, FIRE[1]), (0.24, 0.46, -18, 0.04, FIRE[1])]:
        poly(f, turn(drop(cx, cy + 0.10, w, h, curl=curl), cx, cy, ang), c)
    disc(f, cx, cy, 0.235, FIRE[1])
    for w, h, ang, curl in [(0.30, 0.50, -52, 0.02), (0.15, 0.36, -84, -0.03), (0.15, 0.33, -20, 0.03)]:
        poly(f, turn(drop(cx, cy + 0.08, w, h, curl=curl), cx, cy, ang), FIRE[2])
    disc(f, cx, cy, 0.19, FIRE[2])
    poly(f, turn(drop(cx, cy + 0.06, 0.20, 0.34, curl=0.02), cx, cy, -52), FIRE[3])
    disc(f, cx + 0.01, cy + 0.01, 0.145, FIRE[3])
    disc(f, cx + 0.03, cy + 0.03, 0.085, FIRE[4])
    im = glow(im, f, FIRE[2], 34, 1.0)
    im = cast(im, f)
    im.alpha_composite(outlined(f, (48, 4, 4), 7))
    sparks(im, [(0.20, 0.50, 0.035), (0.44, 0.14, 0.03), (0.84, 0.30, 0.045), (0.30, 0.84, 0.03)], FIRE[4], rot=0.6)
    return im


def frost():
    im = backdrop((6, 16, 52), (22, 76, 160), 0.5, 0.5, seed=3)
    a, b = (0.16, 0.86), (0.86, 0.14)
    s = L()
    for (o0, o1, sc) in ((0.0, 1.0, 1.0),):
        body = [at(a, b, 0.0), at(a, b, 0.30, -0.10), at(a, b, 0.70, -0.105), at(a, b, 1.0), at(a, b, 0.70, 0.105), at(a, b, 0.30, 0.10)]
        poly(s, body, ICE[2])
        poly(s, [at(a, b, 0.0), at(a, b, 0.30, -0.10), at(a, b, 0.70, -0.105), at(a, b, 1.0), at(a, b, 0.66, -0.02), at(a, b, 0.30, -0.02)], ICE[3])
        poly(s, [at(a, b, 0.30, -0.10), at(a, b, 0.70, -0.105), at(a, b, 0.62, -0.06), at(a, b, 0.34, -0.06)], ICE[4])
        poly(s, [at(a, b, 0.0), at(a, b, 0.30, 0.03), at(a, b, 0.70, 0.03), at(a, b, 1.0), at(a, b, 0.70, 0.105), at(a, b, 0.30, 0.10)], ICE[1])
    for (t0, off, ln, w) in ((0.18, -0.22, 0.34, 0.05), (0.42, 0.21, 0.30, 0.045), (0.02, 0.17, 0.20, 0.035)):
        p0, p1 = at(a, b, t0, off), at(a, b, t0 + ln, off)
        poly(s, [p0, at(p0, p1, 0.35, -w), p1, at(p0, p1, 0.35, w)], ICE[3])
        poly(s, [p0, at(p0, p1, 0.35, 0.0), p1, at(p0, p1, 0.35, w)], ICE[1])
    im = glow(im, s, ICE[2], 30, 0.9)
    im = cast(im, s)
    im.alpha_composite(outlined(s, (4, 14, 56), 8))
    sparks(im, [(0.24, 0.26, 0.07), (0.80, 0.74, 0.055), (0.56, 0.86, 0.03), (0.86, 0.40, 0.03)], ICE[4])
    return im


def guard():
    im = backdrop((4, 32, 38), (18, 104, 100), 0.5, 0.5, seed=4)
    halo = L()
    ring(halo, 0.5, 0.5, 0.44, TEAL[2], 0.022)
    ring(halo, 0.5, 0.5, 0.36, TEAL[3], 0.012)
    im = glow(im, halo, TEAL[3], 16, 0.7)
    im.alpha_composite(halo)
    sh = [(0.23, 0.20), (0.50, 0.13), (0.77, 0.20), (0.77, 0.52), (0.72, 0.66), (0.62, 0.79), (0.50, 0.90), (0.38, 0.79), (0.28, 0.66), (0.23, 0.52)]
    o = L()
    poly(o, sh, GOLD[2])
    poly(o, [p for p in sh if p[0] <= 0.5] + [(0.5, 0.13)], GOLD[3])
    face = grow(sh, 0.5, 0.48, 0.80)
    poly(o, face, STEEL[1])
    poly(o, [(x, y) for x, y in face if x <= 0.5] + [(0.5, 0.48 + (0.13 - 0.48) * 0.80)], STEEL[3])
    poly(o, [(0.47, 0.20), (0.53, 0.20), (0.53, 0.78), (0.50, 0.82), (0.47, 0.78)], GOLD[2])
    poly(o, [(0.29, 0.40), (0.71, 0.40), (0.71, 0.46), (0.29, 0.46)], GOLD[2])
    disc(o, 0.5, 0.43, 0.085, GOLD[1])
    disc(o, 0.5, 0.43, 0.065, GOLD[3])
    disc(o, 0.485, 0.415, 0.026, GOLD[4])
    poly(o, [(0.30, 0.25), (0.36, 0.235), (0.33, 0.52), (0.30, 0.52)], STEEL[4])
    im = cast(im, o)
    im.alpha_composite(outlined(o, (6, 22, 30), 8))
    sparks(im, [(0.78, 0.18, 0.06), (0.20, 0.74, 0.035)], TEAL[4])
    return im


def inferno():
    im = backdrop((30, 4, 2), (150, 44, 6), 0.5, 0.72, seed=5, lit=(255, 170, 40))
    base = L()
    ring(base, 0.5, 0.80, 0.40, FIRE[3], 0.035, ry=0.11)
    ring(base, 0.5, 0.80, 0.29, FIRE[4], 0.016, ry=0.07)
    im = glow(im, base, FIRE[3], 18, 0.9)
    im = cast(im, base)
    im.alpha_composite(outlined(base, (60, 8, 2), 5))
    f = L()
    tongues = [(0.50, 0.84, 0.40, 0.76, 0.0, 0.05), (0.27, 0.84, 0.24, 0.50, -0.05, -0.05), (0.73, 0.84, 0.24, 0.54, 0.05, 0.05)]
    for k, c in ((1.0, FIRE[1]), (0.74, FIRE[2]), (0.50, FIRE[3]), (0.27, FIRE[4])):
        for (x, y, w, h, lean, curl) in tongues:
            poly(f, drop(x, y - 0.02 * (1 - k), w * k, h * k, lean=lean * k, curl=curl * k), c)
    im = glow(im, f, FIRE[2], 30, 1.0)
    im = cast(im, f)
    im.alpha_composite(outlined(f, (50, 4, 2), 7))
    sparks(im, [(0.14, 0.22, 0.06), (0.86, 0.16, 0.075), (0.50, 0.07, 0.04), (0.10, 0.60, 0.03), (0.90, 0.56, 0.03)], GOLD[4])
    return im


def potion():
    im = backdrop((40, 6, 30), (124, 24, 84), 0.5, 0.6, seed=6)
    o = L()
    poly(o, [(0.445, 0.14), (0.555, 0.14), (0.565, 0.25), (0.435, 0.25)], WOOD[2])
    poly(o, [(0.445, 0.14), (0.50, 0.14), (0.50, 0.25), (0.435, 0.25)], WOOD[3])
    poly(o, [(0.40, 0.24), (0.60, 0.24), (0.60, 0.30), (0.40, 0.30)], (206, 232, 242))
    poly(o, [(0.435, 0.30), (0.565, 0.30), (0.565, 0.44), (0.435, 0.44)], (150, 190, 214))
    poly(o, [(0.435, 0.30), (0.47, 0.30), (0.47, 0.44), (0.435, 0.44)], (226, 244, 250))
    disc(o, 0.5, 0.64, 0.255, (176, 212, 232))
    disc(o, 0.5, 0.64, 0.215, (70, 30, 60))
    liq = L()
    disc(liq, 0.5, 0.64, 0.215, BLOOD[2])
    disc(liq, 0.56, 0.70, 0.13, BLOOD[1])
    disc(liq, 0.44, 0.62, 0.10, BLOOD[3])
    cut = np.asarray(liq).copy()
    cut[: int(0.565 * N)] = 0
    liq = Image.fromarray(cut, "RGBA")
    o.alpha_composite(liq)
    poly(o, [(0.30, 0.555), (0.70, 0.555), (0.70, 0.578), (0.30, 0.578)], BLOOD[3] + (0,))
    m = np.asarray(o).copy()
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    top = (np.abs(yy - 0.568) < 0.012) & ((xx - 0.5) ** 2 + (yy - 0.64) ** 2 < 0.215 ** 2)
    m[top] = BLOOD[4] + (255,)
    o = Image.fromarray(m, "RGBA")
    poly(o, crescent(0.5, 0.64, 0.19, 190, 262, 0.05), (255, 255, 255))
    disc(o, 0.60, 0.76, 0.022, BLOOD[4])
    disc(o, 0.52, 0.72, 0.014, BLOOD[4])
    im = glow(im, o, BLOOD[2], 30, 0.7)
    im = cast(im, o)
    im.alpha_composite(outlined(o, (40, 6, 30), 8))
    sparks(im, [(0.80, 0.22, 0.07), (0.20, 0.40, 0.035)])
    return im


def maul():
    im = backdrop((36, 12, 4), (128, 52, 12), 0.46, 0.5, seed=7)
    cuts = L()
    for i, r in enumerate((0.78, 0.96, 1.14)):
        poly(cuts, crescent(1.22, -0.06, r, 110, 166, 0.20, p=0.7), BLOOD[1])
    im = glow(im, cuts, FIRE[2], 26, 0.9)
    c2 = L()
    for i, r in enumerate((0.78, 0.96, 1.14)):
        poly(c2, crescent(1.22, -0.06, r, 110, 166, 0.20, p=0.7), BLOOD[2])
        poly(c2, crescent(1.22, -0.06, r + 0.01, 113, 163, 0.13, p=0.7), BONE[2])
        poly(c2, crescent(1.22, -0.06, r + 0.03, 118, 158, 0.055, p=0.7), BONE[4])
    im = cast(im, c2)
    im.alpha_composite(outlined(c2, (44, 6, 6), 8))
    sparks(im, [(0.16, 0.20, 0.05), (0.84, 0.82, 0.06), (0.74, 0.18, 0.03)], BONE[3], rot=0.5)
    return im


def jaws(im, cx, cy, rx, ry, fur, inner=BLOOD[0]):
    """An open mouth from the front: a ring of fur, the dark inside, fangs from above and below."""
    o = L()
    disc(o, cx, cy, rx + 0.055, fur[1], ry + 0.055)
    disc(o, cx - 0.015, cy - 0.02, rx + 0.03, fur[2], ry + 0.03)
    disc(o, cx, cy, rx, inner, ry)
    disc(o, cx, cy + ry * 0.42, rx * 0.62, BLOOD[2], ry * 0.40)
    for sx, big in ((-0.62, 1.0), (0.62, 1.0), (-0.2, 0.55), (0.2, 0.55)):
        x = cx + sx * rx
        h = ry * 0.86 * big
        w = rx * 0.34 * (0.7 + 0.3 * big)
        top = cy - ry * math.sqrt(max(0.0, 1 - sx * sx)) + 0.01
        poly(o, [(x - w / 2, top), (x + w / 2, top), (x, top + h)], BONE[3])
        poly(o, [(x - w / 2, top), (x, top), (x, top + h)], BONE[4])
    for sx, big in ((-0.42, 0.7), (0.42, 0.7)):
        x = cx + sx * rx
        h = ry * 0.62 * big
        w = rx * 0.30
        bot = cy + ry * math.sqrt(max(0.0, 1 - sx * sx)) - 0.01
        poly(o, [(x - w / 2, bot), (x + w / 2, bot), (x, bot - h)], BONE[2])
    im = cast(im, o)
    im.alpha_composite(outlined(o, (30, 10, 4), 8))
    return im


def roar():
    im = backdrop((40, 20, 4), (156, 92, 16), 0.34, 0.5, seed=8)
    waves = L()
    for r, w, c in ((0.36, 0.085, AMBER[3]), (0.50, 0.075, AMBER[3]), (0.64, 0.06, AMBER[2])):
        poly(waves, crescent(0.30, 0.5, r, -40, 40, w, p=0.6), c)
        poly(waves, crescent(0.30, 0.5, r + 0.012, -30, 30, w * 0.36, p=0.6), AMBER[4])
    im = glow(im, waves, AMBER[3], 22, 0.9)
    im = cast(im, waves)
    im.alpha_composite(outlined(waves, (56, 26, 4), 7))
    return jaws(im, 0.30, 0.5, 0.155, 0.25, WOOD)


def bite():
    im = backdrop((40, 4, 8), (140, 20, 28), 0.5, 0.5, seed=9)
    flash = L()
    poly(flash, star(0.5, 0.5, 0.46, 0.20, k=6, rot=0.3), BLOOD[2])
    im = glow(im, flash, BLOOD[3], 20, 0.8)
    im.alpha_composite(flash)
    return jaws(im, 0.5, 0.5, 0.27, 0.30, STEEL, inner=(50, 4, 14))


def shot():
    im = backdrop((12, 28, 12), (62, 116, 40), 0.42, 0.56, seed=10)
    bow = L()
    poly(bow, crescent(0.20, 0.80, 0.52, -92, 2, 0.085, p=0.5), WOOD[2])
    poly(bow, crescent(0.20, 0.80, 0.535, -84, -6, 0.03, p=0.5), WOOD[4])
    ImageDraw.Draw(bow).line(P([(0.20 + 0.52 * math.cos(math.radians(-92)), 0.80 + 0.52 * math.sin(math.radians(-92))),
                               (0.20 + 0.52, 0.80)]), fill=(236, 232, 214, 255), width=int(0.012 * N))
    im = cast(im, bow)
    im.alpha_composite(outlined(bow, (20, 16, 6), 7))
    a, b = (0.14, 0.86), (0.90, 0.10)
    o = L()
    pts, _u, _n = strip(at(a, b, 0.10), at(a, b, 0.84), 0.034, 0.034)
    poly(o, pts, WOOD[3])
    pts, _u, _n = strip(at(a, b, 0.10, 0.009), at(a, b, 0.84, 0.009), 0.016, 0.016)
    poly(o, pts, WOOD[1])
    poly(o, [at(a, b, 0.80, -0.075), at(a, b, 1.0), at(a, b, 0.80, 0.075), at(a, b, 0.86)], STEEL[3])
    poly(o, [at(a, b, 0.80, -0.075), at(a, b, 1.0), at(a, b, 0.86)], STEEL[4])
    for side, c in ((-1, BLOOD[3]), (1, BLOOD[1])):
        poly(o, [at(a, b, 0.02, side * 0.085), at(a, b, 0.16, side * 0.085), at(a, b, 0.24, side * 0.012), at(a, b, 0.10, side * 0.012)], c)
    im = glow(im, o, (220, 255, 180), 20, 0.5)
    im = cast(im, o)
    im.alpha_composite(outlined(o, (14, 20, 8), 8))
    sparks(im, [(0.90, 0.10, 0.07), (0.70, 0.74, 0.03)])
    return im


def swing():
    im = backdrop((24, 20, 30), (92, 76, 104), 0.56, 0.44, seed=11)
    arc = L()
    poly(arc, crescent(0.40, 0.66, 0.50, 196, 338, 0.17, p=0.8, skew=1.3), (236, 200, 150))
    poly(arc, crescent(0.40, 0.66, 0.53, 214, 332, 0.06, p=0.8, skew=1.3), (255, 244, 220))
    im = glow(im, arc, FIRE[3], 24, 0.7)
    im = cast(im, arc)
    im.alpha_composite(outlined(arc, (40, 22, 10), 7))
    a, b = (0.20, 0.90), (0.66, 0.20)
    o = L()
    pts, _u, _n = strip(a, b, 0.05, 0.045)
    poly(o, pts, WOOD[2])
    pts, _u, _n = strip(at(a, b, 0.0, 0.012), at(a, b, 1.0, 0.012), 0.022, 0.02)
    poly(o, pts, WOOD[1])
    head = [at(a, b, 0.70, -0.02), at(a, b, 0.74, 0.20), at(a, b, 0.80, 0.30), at(a, b, 0.92, 0.33), at(a, b, 1.04, 0.28),
            at(a, b, 1.08, 0.16), at(a, b, 1.00, -0.02)]
    poly(o, head, STEEL[2])
    poly(o, [at(a, b, 0.74, 0.20), at(a, b, 0.80, 0.30), at(a, b, 0.92, 0.33), at(a, b, 1.04, 0.28), at(a, b, 1.08, 0.16),
             at(a, b, 1.00, 0.14), at(a, b, 0.90, 0.22), at(a, b, 0.80, 0.18)], STEEL[4])
    poly(o, [at(a, b, 0.70, -0.02), at(a, b, 0.74, 0.20), at(a, b, 0.80, 0.18), at(a, b, 0.80, -0.02)], STEEL[1])
    poly(o, [at(a, b, 0.76, -0.02), at(a, b, 0.86, -0.13), at(a, b, 0.96, -0.02)], STEEL[1])
    poly(o, [at(a, b, 0.70, -0.035), at(a, b, 1.0, -0.035), at(a, b, 1.0, 0.035), at(a, b, 0.70, 0.035)], GOLD[2])
    im = cast(im, o)
    im.alpha_composite(outlined(o, (14, 12, 22), 8))
    sparks(im, [(0.88, 0.30, 0.06), (0.16, 0.28, 0.035), (0.80, 0.80, 0.03)], FIRE[4], rot=0.4)
    return im


def lock():
    im = backdrop((16, 17, 24), (52, 56, 72), 0.5, 0.5, seed=12, lit=(70, 74, 92))
    o = L()
    ring(o, 0.5, 0.40, 0.20, STEEL[1], 0.07, ry=0.22)
    ring(o, 0.5, 0.40, 0.20, STEEL[2], 0.03, ry=0.22)
    body = [(0.24, 0.46), (0.76, 0.46), (0.76, 0.86), (0.24, 0.86)]
    poly(o, body, STEEL[1])
    poly(o, [(0.24, 0.46), (0.76, 0.46), (0.76, 0.52), (0.24, 0.52)], STEEL[2])
    poly(o, [(0.24, 0.46), (0.30, 0.46), (0.30, 0.86), (0.24, 0.86)], STEEL[2])
    poly(o, [(0.24, 0.80), (0.76, 0.80), (0.76, 0.86), (0.24, 0.86)], STEEL[0])
    disc(o, 0.5, 0.62, 0.05, (16, 17, 24))
    poly(o, [(0.48, 0.64), (0.52, 0.64), (0.535, 0.76), (0.465, 0.76)], (16, 17, 24))
    im = cast(im, o)
    im.alpha_composite(outlined(o, (8, 9, 14), 8))
    return im


def mage():
    """The hero's own mark where a creature has a portrait: a class's emblem. A mage: the pointed hat and a star."""
    im = backdrop((14, 14, 54), (54, 56, 150), 0.5, 0.56, seed=13)
    o = L()
    cone = [(0.56, 0.10), (0.64, 0.30), (0.74, 0.62), (0.26, 0.62), (0.38, 0.36), (0.47, 0.20)]
    poly(o, cone, CLOTH[2])
    poly(o, [(0.56, 0.10), (0.47, 0.20), (0.38, 0.36), (0.26, 0.62), (0.44, 0.62), (0.52, 0.34)], CLOTH[3])
    poly(o, [(0.64, 0.30), (0.74, 0.62), (0.62, 0.62), (0.58, 0.36)], CLOTH[1])
    poly(o, [(0.56, 0.10), (0.66, 0.13), (0.70, 0.21), (0.63, 0.19)], CLOTH[1])
    poly(o, [(0.30, 0.53), (0.71, 0.53), (0.74, 0.62), (0.26, 0.62)], GOLD[2])
    poly(o, [(0.30, 0.53), (0.50, 0.53), (0.50, 0.62), (0.26, 0.62)], GOLD[3])
    disc(o, 0.5, 0.68, 0.40, CLOTH[1], 0.085)
    disc(o, 0.48, 0.665, 0.37, CLOTH[2], 0.06)
    poly(o, star(0.50, 0.575, 0.05, 0.022, k=4), GOLD[4])
    im = glow(im, o, CLOTH[3], 30, 0.6)
    im = cast(im, o)
    im.alpha_composite(outlined(o, (8, 8, 40), 8))
    sparks(im, [(0.20, 0.22, 0.07), (0.84, 0.36, 0.05), (0.78, 0.86, 0.035), (0.16, 0.84, 0.03)], GOLD[4])
    return im


ICONS = {"strike": strike, "fireball": fireball, "frost": frost, "guard": guard, "inferno": inferno, "potion": potion,
         "claw": maul, "roar": roar, "bite": bite, "arrow": shot, "axe": swing, "lock": lock, "mage": mage}
_DONE = {}


def painted(name, size=128):
    """An icon by name, size px across (painted once, then kept)."""
    if name not in _DONE:
        _DONE[name] = ICONS[name]().convert("RGBA")
    return _DONE[name].resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = list(ICONS)
    cols = 7
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 216 + 8, rows * 216 + 8), (26, 28, 38))
    for i, n in enumerate(names):
        x, y = 8 + (i % cols) * 216, 8 + (i // cols) * 216
        sheet.paste(painted(n, 128).convert("RGB"), (x, y))
        sheet.paste(painted(n, 72).convert("RGB"), (x + 136, y + 56))
    sheet.save(OUT + "painted.png")
    print("painted", len(names))
