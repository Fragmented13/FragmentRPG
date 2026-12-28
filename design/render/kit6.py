"""The interface's third layer of paint (Dec 24, 2026; the art pass, look 5): what moves, and what a moment deserves.

kit3.py takes pieces() from here into the kit beside thin5's frames and forms5's paintings:

    the die        a d20 in three dimensions, cut like a stone: it tumbles (Tumble_, a strip a Sprite plays), it lands (Die_), a ring of
                   twenty notches round it says what it needed (Ring_), a 20 bursts (Gold_), a 1 breaks (Crack_)
    the boss       ...

python3 kit6.py look <name> <out.png>      one of the sheets below, to look at
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import brush3 as B
import paint3 as P
import paint4 as Q
from brush3 import N

S = 2
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("RPG_PAINT_CACHE", "/home/claude/.cache/fragment-rpg/paint")
_SRC = {}


def kept(make):
    """A picture or a list of them, kept on disk by the code that paints it (this file's functions it names, and the brush) and what it was asked for."""
    import functools
    import hashlib
    import inspect
    import json
    import re

    def code(fn, seen):
        """The source of a function and of every function of this file it names."""
        src = inspect.getsource(fn)
        seen[fn.__name__] = src
        for w in set(re.findall(r"[A-Za-z_]\w+", src)):
            o = globals().get(w)
            f = getattr(o, "__wrapped__", o)
            if w in seen or f is None:
                continue
            if inspect.isfunction(f) and f.__module__ == fn.__module__:
                code(f, seen)
            elif inspect.isclass(f) and f.__module__ == fn.__module__:
                seen[w] = inspect.getsource(f)
            elif isinstance(o, (int, float, tuple, list, dict, str)) and w.isupper() and w not in ("CACHE",):
                seen[w] = repr(o)
        return seen

    @functools.wraps(make)
    def asked(*a, **k):
        if make.__name__ not in _SRC:
            brush = hashlib.sha1(open(os.path.join(HERE, "brush3.py"), "rb").read()).hexdigest()
            _SRC[make.__name__] = hashlib.sha1((brush + json.dumps(code(make, {}), sort_keys=True)).encode()).hexdigest()
        name = "k6-%s-%s" % (make.__name__, hashlib.sha1((_SRC[make.__name__] + repr(a) + repr(sorted(k.items()))).encode()).hexdigest()[:18])
        many = os.path.join(CACHE, name + ".n")
        if os.path.exists(many):
            n = int(open(many).read())
            return [Image.open(os.path.join(CACHE, "%s-%d.png" % (name, i))).convert("RGBA") for i in range(n)]
        one = os.path.join(CACHE, name + ".png")
        if os.path.exists(one):
            return Image.open(one).convert("RGBA")
        got = make(*a, **k)
        os.makedirs(CACHE, exist_ok=True)
        if isinstance(got, list):
            for i, im in enumerate(got):
                im.save(os.path.join(CACHE, "%s-%d.png" % (name, i)))
            open(many, "w").write(str(len(got)))
        else:
            got.save(one)
        return got
    return asked

NUNITO = "/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-ExtraBold.ttf"

# ------------------------------------------------------------------------------------------------------------------ the die
G = (1 + 5 ** 0.5) / 2
VERTS = np.array([(s * a, t * b, 0) for a, b in ((1, G),) for s in (-1, 1) for t in (-1, 1)] + [(0, s * 1, t * G) for s in (-1, 1) for t in (-1, 1)] + [(t * G, 0, s * 1) for s in (-1, 1) for t in (-1, 1)], np.float64)
VERTS /= np.linalg.norm(VERTS[0])


def faces():
    d = np.linalg.norm(VERTS[:, None] - VERTS[None], axis=2)
    e = d[d > 0.01].min()
    near = lambda i, j: abs(d[i, j] - e) < 1e-6
    out = []
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if near(i, j) and near(j, k) and near(i, k):
                    a, b, c = VERTS[[i, j, k]]
                    out.append((i, j, k) if np.dot(np.cross(b - a, c - a), a) > 0 else (i, k, j))
    return out


FACES = faces()
# the numbers of a d20: a face and the one across from it make 21
NUMBER = {}
for _i, _f in enumerate(FACES):
    if _i in NUMBER:
        continue
    _c = VERTS[list(_f)].mean(0)
    _o = next(j for j, g in enumerate(FACES) if np.allclose(VERTS[list(g)].mean(0), -_c, atol=1e-6))
    _n = [20, 14, 8, 17, 5, 11, 3, 18, 12, 9][len(NUMBER) // 2]
    NUMBER[_i], NUMBER[_o] = _n, 21 - _n


def rot(axis, deg):
    a = np.asarray(axis, np.float64)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def front(face=0, spin=0.0):
    """The turn that brings a face square to the eye, a point of it up. The picture's y grows downward; z comes at the eye."""
    f = FACES[face]
    n = VERTS[list(f)].mean(0)
    n /= np.linalg.norm(n)
    up = VERTS[f[0]] - n * np.dot(VERTS[f[0]], n)
    up /= np.linalg.norm(up)
    right = np.cross(up, n)
    M = np.stack([right, -up, n])                      # rows: the picture's x, y (down), toward the eye
    return rot((0, 0, 1), spin) @ M


def number_mask(text, tri, k=0.40, px=300):
    """A number cut into a facet: written on a triangle that stands square, then laid on the facet as it lies."""
    f = ImageFont.truetype(NUNITO, px)
    im = Image.new("L", (1024, 1024), 0)
    d = ImageDraw.Draw(im)
    d.text((512, 512 + 60), text, font=f, fill=255, anchor="mm")
    if text in ("6", "9"):
        d.rectangle([512 - 70, 512 + 60 + 150, 512 + 70, 512 + 60 + 176], fill=255)
    src = np.float32([(512, 512 - 512), (512 + 443.4, 512 + 256), (512 - 443.4, 512 + 256)])
    (ax, ay), (bx, by), (cx, cy) = tri
    if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) < 0:                       # its points run the other way round here: else it would stand in a mirror
        tri = [tri[0], tri[2], tri[1]]
    dst = np.float32([(x * N, y * N) for x, y in tri])
    M = cv2.getAffineTransform(src, dst)
    return cv2.warpAffine(np.asarray(im), M, (N, N), flags=cv2.INTER_AREA).astype(np.float32) / 255.0


def stone(p, M, stops, R=0.44, c=(0.5, 0.5), glow=None, numbers=0.0, lit=1.0, metal=None, wire=0.0085, blank=None, ink=None):
    """A d20 turned by M: its facets cut and lit one by one, a light in its middle, its numbers cut in. blank: the facet that is left plain."""
    W = VERTS @ M.T
    todo = []
    for i, f in enumerate(FACES):
        q = W[list(f)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= np.linalg.norm(n)
        if np.dot(n, q.mean(0)) < 0:
            n = -n
        if n[2] > 0.03:
            todo.append((n[2], i, q, n))
    todo.sort(key=lambda t: t[0])
    whole = B.masks([[(c[0] + R * x, c[1] + R * y) for x, y, _z in q] for _z, _i, q, _n in todo], 0.0)
    whole = np.clip(cv2.dilate(whole, np.ones((3, 3))), 0, 1)
    p.lay(whole, np.broadcast_to(np.asarray(stops[1], np.float32) / 255.0, (N, N, 3)))
    for nz, i, q, n in todo:
        pts = [(c[0] + R * x, c[1] + R * y) for x, y, _z in q]
        # the light from the upper left, a second soft one from below on the right, and the depth of the facet
        v = 0.30 + 0.46 * max(0.0, float(np.dot(n, B.LIGHT / np.linalg.norm(B.LIGHT)))) + 0.10 * max(0.0, float(np.dot(n, (0.55, 0.62, 0.35)))) - 0.12 * (1 - nz)
        v = (v + (0.05 if (i * 7) % 3 == 0 else -0.03)) * lit
        m = B.mask(pts, 0.0)
        cx, cy = sum(x for x, _ in pts) / 3, sum(y for _, y in pts) / 3
        # a wash across it, from the side the light comes from; its rim cut on a slant
        wash = B.sweep(m, 0.11, -0.13, 48 + (i * 53) % 40 - 20)
        r = B.relief(m, "chisel", 0.020, 1.2)
        e = (r @ (B.LIGHT / np.linalg.norm(B.LIGHT))) - float(B.LIGHT[2] / np.linalg.norm(B.LIGHT))
        val = v + wash + np.clip(e, -0.5, 0.6) * 0.62
        inner = B.smooth(2.0, 7.0, B.din(m))
        val = B.band(np.clip(val, 0, 1), 11, 0.55) * 0.6 + val * 0.4
        p.lay(m, B.ramp(np.clip(val, 0.02, 1), stops), 0.0)
        if numbers and i != blank and nz > 0.18:
            nm = number_mask(str(NUMBER[i]), [pts[k] for k in range(3)])
            deep = np.clip(B.shift(nm, 0.004, 0.005) - nm, 0, 1)
            if ink:                                     # inlaid with metal
                p.shade(np.clip(cv2.dilate(nm, np.ones((5, 5))), 0, 1), 0.6 * numbers, clip=m, tint=(0.10, 0.06, 0.2))
                p.light(nm, ink[4 if nz > 0.6 else 3], 0.95 * numbers, clip=m, hot=0.0)
            else:
                p.shade(nm, 0.62 * numbers, clip=m, tint=(0.10, 0.06, 0.2))
                p.light(deep, stops[5], 0.65 * numbers, clip=m, hot=0.1)
    if glow:                                            # a heart of light: strongest at its middle, seen through every facet
        col, k = glow
        r = np.sqrt((B.UX - c[0]) ** 2 + (B.UY - c[1]) ** 2) / R
        h = np.clip(1 - r / 0.86, 0, 1) ** 1.5
        p.light(h, col, k, clip=whole, hot=0.35)
    if metal:                                           # a wire of metal laid along its edges, brighter where the light meets it
        done = set()
        for nz, i, q, n in todo:
            f = FACES[i]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                key = (min(f[a], f[b]), max(f[a], f[b]))
                if key in done:
                    continue
                done.add(key)
                (x0, y0, z0), (x1, y1, z1) = q[a], q[b]
                near_ = (z0 + z1) / 2
                w = wire * (0.62 + 0.55 * max(0.0, near_))
                P0, P1 = (c[0] + R * x0, c[1] + R * y0), (c[0] + R * x1, c[1] + R * y1)
                ln = math.hypot(P1[0] - P0[0], P1[1] - P0[1])
                if ln < 1e-4:
                    continue
                m = B.mask([B.along(P0, P1, -w / ln * 0.3, w), B.along(P0, P1, 1 + w / ln * 0.3, w), B.along(P0, P1, 1 + w / ln * 0.3, -w), B.along(P0, P1, -w / ln * 0.3, -w)], 0.0) * whole
                p.seam(m, 1.6, (6, 3, 14), 0.75)
                t = 0.42 + 0.34 * max(0.0, near_) - 0.34 * ((P0[0] + P1[0]) / 2 - c[0] + (P0[1] + P1[1]) / 2 - c[1]) / R
                p.form(m, metal, "pillow", r=w, lo=max(0.05, t - 0.24), hi=min(1.0, t + 0.30), soften=0.8)
        for j, (x, y, z) in enumerate(W):
            if z > 0.02:
                r = wire * (1.2 + 0.7 * z)
                m = B.mask(B.blob(c[0] + R * x, c[1] + R * y, r, 8, 0.02, j), 0.0) * whole
                p.form(m, metal, "pillow", r=r, lo=0.25, hi=1.0, soften=0.8)
    return whole


def paint_die(M, stops, px, edge_col=(8, 5, 20), seed=3, **o):
    """A die on nothing, px units square, its dark rim round it."""
    p = B.Paint(np.zeros((N, N, 3), np.float32), seed=seed)
    stone(p, M, stops, **o)
    return cut_out(p, px, edge_col, tex=0.05, bloom=0.28)


def cut_out(p, px, edge_col=(8, 5, 20), edge=0.018, tex=0.04, bloom=0.3):
    """A painted subject on nothing: the brush's own rim round it, and nothing outside."""
    solid = (np.clip(p.a, 0, 1) > 0.5).astype(np.float32)
    out = np.asarray(p.finish(edge=edge, edge_col=edge_col, wob=0.0, shadow=None, bloom=bloom, tex=tex).convert("RGB"))
    w = edge * N
    alpha = np.maximum(solid, 1 - np.clip((B.dout(solid) - (w - 1.2)) / 2.4, 0, 1))
    return Image.fromarray(np.dstack([out, (alpha * 255).round().astype(np.uint8)]), "RGBA").resize((px * S, px * S), Image.LANCZOS)


# ours: a violet stone; theirs: blood; at its best gold; broken: ash
VIOLET = [(16, 6, 44), (42, 16, 92), (78, 34, 150), (122, 62, 206), (170, 112, 244), (214, 176, 255), (250, 240, 255)]
BLOOD = [(34, 4, 16), (78, 10, 24), (134, 20, 32), (190, 38, 42), (236, 84, 66), (255, 158, 122), (255, 232, 214)]
GOLD = [(62, 24, 8), (124, 58, 10), (188, 104, 16), (236, 160, 38), (255, 208, 92), (255, 236, 164), (255, 253, 232)]
ASH = [(16, 13, 22), (36, 30, 44), (60, 52, 70), (90, 80, 98), (126, 114, 130), (168, 156, 168), (222, 214, 220)]
STONES = {"Ours": (VIOLET, (236, 196, 255)), "Foe": (BLOOD, (255, 190, 130)), "Best": (GOLD, (255, 250, 214)), "Worst": (ASH, (190, 60, 70)),
          "OursDim": ([tuple(int(v * 0.62 + 10) for v in c) for c in VIOLET], None), "FoeDim": ([tuple(int(v * 0.58 + 12) for v in c) for c in BLOOD], None)}




DIE, SMALL, DISH = 114, 52, 156                         # units: a die as it lies in the dish, one beside it, the dish
WIRES = {"Ours": (P.GOLD, P.GOLD), "Foe": (P.STEEL, P.BONE), "Best": ([(96, 40, 10), (150, 78, 14), (206, 128, 30), (246, 190, 76), (255, 232, 150), (255, 248, 214), (255, 255, 250)], [(96, 30, 8)] * 7),
         "Worst": ([(20, 14, 20), (44, 34, 40), (76, 62, 68), (112, 96, 100), (146, 130, 132), (184, 170, 170), (226, 216, 214)], [(150, 132, 136)] * 7),
         "OursDim": ([tuple(int(v * 0.6) for v in c) for c in P.GOLD], P.GOLD), "FoeDim": ([tuple(int(v * 0.6) for v in c) for c in P.STEEL], P.BONE)}


@kept
def lying(kind, px=DIE, numbers=0.42):
    """A die that lies: its front face is plain, for the number that came up."""
    stops, heart = STONES[kind]
    metal, ink = WIRES[kind]
    return paint_die(front(0), stops, px, glow=(heart, 0.44 if kind != "Worst" else 0.10) if heart else None, numbers=numbers, blank=0, metal=metal, ink=ink, wire=0.0085 if px > 80 else 0.012)


@kept
def cracks(px=DIE):
    """What a 1 does to the stone: a break across it from edge to edge, red heat in it. Lies over a die."""
    p = B.Paint(np.zeros((N, N, 3), np.float32), seed=9)
    whole = B.mask([(0.5 + 0.44 * 0.934 / 0.951 * math.cos(math.radians(a)), 0.5 + 0.44 * 0.934 / 0.951 * math.sin(math.radians(a))) for a in range(-90, 270, 60)], 0)
    runs = [[(0.30, 0.10), (0.36, 0.22), (0.33, 0.33), (0.43, 0.44), (0.40, 0.55), (0.52, 0.66), (0.50, 0.78), (0.58, 0.93)], [(0.43, 0.44), (0.56, 0.40), (0.62, 0.30), (0.74, 0.27), (0.90, 0.20)],
            [(0.40, 0.55), (0.27, 0.59), (0.22, 0.68), (0.10, 0.70)], [(0.52, 0.66), (0.64, 0.63), (0.72, 0.70), (0.86, 0.72)], [(0.62, 0.30), (0.60, 0.20), (0.66, 0.12)]]
    m = np.zeros((N, N), np.float32)
    for k, r in enumerate(runs):
        w = 0.024 if k == 0 else 0.017
        up = [(x + w * math.sin(1.7 * i + k), y - w * (0.4 + 0.6 * math.sin(math.pi * i / (len(r) - 1)))) for i, (x, y) in enumerate(r)]
        dn = [(x - w * math.sin(1.3 * i + k), y + w * (0.4 + 0.6 * math.sin(math.pi * i / (len(r) - 1)))) for i, (x, y) in enumerate(r)]
        m = np.maximum(m, B.mask(up + dn[::-1], 0.0))
    m *= whole
    dark = np.clip(cv2.dilate(m, np.ones((11, 11))), 0, 1) * whole
    core = np.clip(cv2.erode(m, np.ones((5, 5))), 0, 1)
    lip = np.clip(B.shift(dark, 0.008, 0.009) - dark, 0, 1) * whole
    rgb = np.zeros((N, N, 3), np.float32) + np.array((14, 4, 10), np.float32)
    rgb = rgb * (1 - m[..., None]) + np.array((238, 48, 34), np.float32) * m[..., None]
    rgb = rgb * (1 - core[..., None]) + np.array((255, 186, 104), np.float32) * core[..., None]
    a = np.maximum(dark, lip * 0.55)
    rgb = np.where(((lip > 0.05) & (dark < 0.5))[..., None], np.array((236, 220, 226), np.float32), rgb)
    glow = np.clip(B.blur(m, 15.0) * 1.9, 0, 1) * whole
    a2 = np.clip(a + glow * (1 - a) * 0.72, 0, 1)
    rgb = np.where((a2 > 0)[..., None], (rgb * a[..., None] + np.array((222, 30, 34), np.float32) * (glow * (1 - a) * 0.72)[..., None]) / np.maximum(a2, 1e-4)[..., None], rgb)
    return Image.fromarray(np.dstack([rgb, a2 * 255]).round().clip(0, 255).astype(np.uint8), "RGBA").resize((px * S, px * S), Image.LANCZOS)


# ------------------------------------------------------------------------------------------------- the ring of twenty round it
RING_R, NOTCH = 66.0, (8.6, 10.4)                       # the middle of the notches from the die's middle, and a notch: how wide, how long (units)
SWEEP = (126.0, 288.0)                                  # the first notch's angle and how far the twenty reach: a gap at the foot (degrees, 0 right, 90 down)
SLATE = [(9, 12, 20), (18, 25, 38), (30, 42, 60), (46, 62, 86), (72, 92, 124), (118, 142, 178), (190, 208, 232)]


def angle(face_):
    """Where a face's notch lies on the ring, degrees."""
    return SWEEP[0] + SWEEP[1] * (face_ - 1) / 19.0


@kept
def dish(foe=False, px=DISH):
    """What the die lies in: a dish hewn of slate in twenty cuts, its rim lit from above, its well dark, the die's own light in it."""
    p = B.Paint(np.zeros((N, N, 3), np.float32), seed=21)
    u = 1.0 / px
    poly = lambda r, n=20, o=9: [(0.5 + r * u * math.cos(math.radians(o + 360 / n * i)), 0.5 + r * u * math.sin(math.radians(o + 360 / n * i))) for i in range(n)]
    outer, well = B.mask(poly(75), 0.0015, 1), B.mask(poly(56.5), 0.0015, 2)
    iron = SLATE if not foe else [(16, 6, 12), (34, 12, 20), (58, 20, 28), (86, 32, 38), (126, 54, 54), (178, 96, 88), (238, 188, 172)]
    p.form(outer, iron, "chisel", r=0.018, lo=0.10, hi=0.74, edge=(0.010, 0.30, -0.18), soften=1.2)
    # the rim is laid of blocks: a joint between every two notches
    for i in range(20):
        a = math.radians(angle(i + 1) - SWEEP[1] / 38)
        a0, a1 = (0.5 + 57 * u * math.cos(a), 0.5 + 57 * u * math.sin(a)), (0.5 + 75 * u * math.cos(a), 0.5 + 75 * u * math.sin(a))
        m = B.mask([B.along(a0, a1, 0, 0.0016), B.along(a0, a1, 1, 0.0016), B.along(a0, a1, 1, -0.0016), B.along(a0, a1, 0, -0.0016)], 0)
        p.shade(m, 0.55)
    p.seam(well, 3.0, (4, 4, 10), 0.9)
    r = np.sqrt((B.UX - 0.5) ** 2 + (B.UY - 0.5) ** 2) / (56.5 * u)
    dark, mid = (np.array((10, 8, 24), np.float32), np.array((64, 34, 122), np.float32)) if not foe else (np.array((18, 4, 10), np.float32), np.array((122, 22, 28), np.float32))
    t = np.clip(1.12 - r, 0, 1)[..., None] ** 1.2
    p.lay(well, (dark + (mid - dark) * t) / 255.0)
    # the shade the rim throws into the well
    sh = np.clip(well - B.shift(well, 0.016, 0.024), 0, 1)
    p.shade(B.blur(sh, 4.0), 0.85, clip=well, tint=(0.05, 0.04, 0.12))
    im = cut_out(p, px, (5, 5, 12), edge=0.010, tex=0.10, bloom=0.0)
    return im


STATES = ("Shut", "Half", "Lit", "Gold")               # what a face does: nothing, half, a hit, a critical hit
SEG = 28                                                # units: the box one notch is cut out in, its middle on the ring


def _band(d, c, u, a0, a1, r0, r1, col):
    m = max(2, int(abs(a1 - a0) / 2) + 1)
    P_ = lambda r, a: (c + r * u * math.cos(math.radians(a)), c + r * u * math.sin(math.radians(a)))
    d.polygon([P_(r1, a0 + (a1 - a0) * i / m) for i in range(m + 1)] + [P_(r0, a1 - (a1 - a0) * i / m) for i in range(m + 1)], fill=tuple(int(v) for v in col) + (255,))


@kept
def ring_all(state, foe=False, px=DISH):
    """The ring of twenty, every face of it doing the same: the lit ones are one arc, cut only by hair lines, so that it reads at 90 px. (The notches are cut
    out of it one by one: segments.)"""
    k = 4
    n = px * S * k
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u, c, step = S * k, n / 2, SWEEP[1] / 19.0
    R0, R1 = RING_R - 6.6, RING_R + 6.6
    _band(d, c, u, angle(1) - step / 2 - 1.6, angle(20) + step / 2 + 1.6, R0 - 1.6, R1 + 1.6, (4, 4, 10))       # the groove they lie in
    tones = {"Shut": ((34, 46, 68), (20, 28, 44)), "Half": ((186, 138, 74), (126, 84, 44)), "Lit": ((255, 238, 160), (250, 178, 52)), "Gold": ((255, 255, 240), (255, 208, 84))} if not foe else \
        {"Shut": ((62, 28, 36), (36, 14, 22)), "Half": ((168, 78, 64), (116, 40, 42)), "Lit": ((255, 158, 116), (232, 52, 40)), "Gold": ((255, 240, 190), (252, 132, 42))}
    r0, r1, gap = {"Shut": (R0 + 2.0, R1 - 2.0, 1.7), "Half": (R0 + 2.2, R1 - 2.2, 0.9), "Lit": (R0, R1, 0.7), "Gold": (R0 - 0.6, R1 + 1.4, 0.7)}[state]
    if state in ("Lit", "Gold"):
        _band(d, c, u, angle(1) - step / 2, angle(20) + step / 2, R0, R1, [v * 0.86 for v in tones[state][1]])   # their own ground: at a small size the hair lines are bright too
    for f in range(1, 21):
        hi, lo = tones[state]
        if f == 1 and state == "Shut":
            hi, lo = ((255, 122, 104), (190, 26, 40)) if not foe else ((168, 164, 178), (100, 96, 112))
        a0, a1 = angle(f) - step / 2 + gap, angle(f) + step / 2 - gap
        q0, q1 = (R0, R1) if f == 1 and state == "Shut" else (r0, r1)
        _band(d, c, u, a0, a1, q0, q1, lo)
        _band(d, c, u, a0, a1, q0 + (q1 - q0) * 0.44, q1, hi)
        _band(d, c, u, a0, a1, q1 - 1.3, q1, [min(255, v + 46) for v in hi])
    out = im.resize((px * S, px * S), Image.LANCZOS)
    if state in ("Lit", "Gold"):                                                 # the lit ones give light
        a = np.asarray(out).astype(np.float32)
        lum = np.clip((a[..., :3].max(-1) - 176) / 60, 0, 1) * a[..., 3] / 255
        g = np.clip(cv2.GaussianBlur(lum, (0, 0), (2.6 if state == "Lit" else 3.6) * S) * 0.85, 0, 1)
        col = np.array((255, 190, 70) if not foe else (255, 84, 44), np.float32)
        al = np.maximum(a[..., 3] / 255, g)
        rgb = np.where((a[..., 3:4] > 250), a[..., :3], (a[..., :3] * a[..., 3:4] / 255 + col * (g * (1 - a[..., 3] / 255))[..., None]) / np.maximum(al, 1e-3)[..., None])
        out = Image.fromarray(np.dstack([rgb.clip(0, 255), al * 255]).round().astype(np.uint8), "RGBA")
    return out


def middle(f):
    """Where a face's notch lies in the dish, units from its upper left corner."""
    a = math.radians(angle(f))
    return DISH / 2 + RING_R * math.cos(a), DISH / 2 + RING_R * math.sin(a)


def segment(state, f, foe=False):
    """One notch of the ring, cut out by its two joints, in a box round its own middle."""
    full = ring_all(state, foe)
    n, step = full.width, SWEEP[1] / 19.0
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    deg = (np.degrees(np.arctan2(yy + 0.5 - n / 2, xx + 0.5 - n / 2)) - angle(f) + 540) % 360 - 180
    r = np.sqrt((yy + 0.5 - n / 2) ** 2 + (xx + 0.5 - n / 2) ** 2)
    lo, hi = -step / 2 - (1.7 if f == 1 else 0), step / 2 + (1.7 if f == 20 else 0)
    px_ = np.radians(1.0) * r                                                    # a degree in px here: a soft joint of one px
    m = np.clip((deg - lo) * px_ + 0.5, 0, 1) * np.clip((hi - deg) * px_ + 0.5, 0, 1)
    a = np.asarray(full).copy()
    a[..., 3] = (a[..., 3] * m).round().astype(np.uint8)
    x, y = middle(f)
    x0, y0 = int(round(x - SEG / 2)) * S, int(round(y - SEG / 2)) * S
    return Image.fromarray(a, "RGBA").crop((x0, y0, x0 + SEG * S, y0 + SEG * S))


def gate(need):
    """Where "needed" begins: a white post across the rim, taller than all of it, in the box of that face's notch."""
    k, n = 4, DISH * S * 4
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u, c, step = S * k, n / 2, SWEEP[1] / 19.0
    R0, R1, a, t = RING_R - 6.6, RING_R + 6.6, angle(need) - step / 2, math.degrees(2.4 / RING_R)
    _band(d, c, u, a - t * 1.75, a + t * 1.75, R0 - 4.6, R1 + 6.4, (4, 4, 10))
    _band(d, c, u, a - t, a + t, R0 - 3.0, R1 + 4.8, (255, 255, 255))
    _band(d, c, u, a, a + t, R0 - 3.0, R1 + 4.8, (206, 214, 232))
    out = im.resize((DISH * S, DISH * S), Image.LANCZOS)
    x, y = middle(need)
    x0, y0 = int(round(x - GATE / 2)) * S, int(round(y - GATE / 2)) * S
    return out.crop((x0, y0, x0 + GATE * S, y0 + GATE * S))


GATE = 44


def whole_ring(letters, foe=False):
    """The ring as the screen puts it together, for a look at it: a letter a face (stage.Throw)."""
    out = Image.new("RGBA", (DISH * S, DISH * S), (0, 0, 0, 0))
    of = {".": "Shut", "x": "Shut", "h": "Half", "l": "Lit", "g": "Gold"}
    for f in range(1, 21):
        x, y = middle(f)
        out.alpha_composite(segment(of[letters[f - 1]], f, foe), (int(round(x - SEG / 2)) * S, int(round(y - SEG / 2)) * S))
    need = next((f for f in range(1, 21) if letters[f - 1] in "lg"), 0)
    if need > 1:
        x, y = middle(need)
        g = gate(need)
        big = Image.new("RGBA", (DISH * S + 40 * S, DISH * S + 40 * S), (0, 0, 0, 0))
        big.alpha_composite(g, (int(round(x - GATE / 2)) * S + 20 * S, int(round(y - GATE / 2)) * S + 20 * S))
        out.alpha_composite(big.crop((20 * S, 20 * S, 20 * S + DISH * S, 20 * S + DISH * S)))
    return out


def sheet_of(frames, per):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * per, h * (-(-len(frames) // per))), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(f, ((i % per) * w, (i // per) * h))
    return out


@kept
def tumble(kind, count=12, px=DIE):
    """A die in the air, its frames: one whole turn about an axis that leans, streaks of light round it."""
    stops, heart = STONES[kind]
    metal, ink = WIRES[kind]
    out = []
    for i in range(count):
        t = 360.0 * i / count
        M = rot((0.86, 0.42, 0.30), t) @ rot((0, 0, 1), 20) @ front(3)
        out.append(paint_die(M, stops, px, glow=(heart, 0.40), numbers=0.9, metal=metal, ink=ink, wire=0.0085))
    return out


# ------------------------------------------------------------------------------------------------- light: drawn, in one ramp, with a dark rim
HOTGOLD = [(58, 20, 6), (142, 62, 10), (222, 128, 22), (255, 190, 60), (255, 228, 128), (255, 248, 206), (255, 255, 255)]
EMBER = [(38, 4, 10), (104, 10, 16), (190, 30, 22), (246, 86, 32), (255, 150, 66), (255, 214, 140), (255, 252, 232)]
LILAC = [(24, 8, 56), (66, 26, 128), (118, 62, 208), (166, 116, 250), (208, 174, 255), (236, 220, 255), (255, 255, 255)]
MINT = [(6, 40, 26), (14, 84, 48), (34, 142, 76), (86, 200, 104), (156, 236, 140), (216, 255, 196), (255, 255, 244)]


class Light:
    """A drawing of light on nothing, w by h units: polygons laid one over another in a ramp's tones, their dark rim and the glow round them made at the end."""

    def __init__(self, w, h=None, ss=2):
        self.w, self.h, self.k = w, h or w, S * ss
        self.ss = ss
        self.c = np.zeros((self.h * self.k, self.w * self.k, 3), np.float32)
        self.a = np.zeros((self.h * self.k, self.w * self.k), np.float32)

    def mask(self, pts):
        m = np.zeros(self.a.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.asarray(pts, np.float32) * self.k * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return m.astype(np.float32) / 255.0

    def lay(self, pts, col, a=1.0):
        m = self.mask(pts) * a
        self.c = self.c * (1 - m[..., None]) + np.asarray(col, np.float32) * m[..., None]
        self.a = self.a * (1 - m) + m

    def cut(self, pts, a=1.0):
        m = 1 - self.mask(pts) * a
        self.c *= m[..., None]
        self.a *= m

    def kite(self, x, y, deg, r0, r1, w, ramp, v=1.0, at=0.35):
        """A ray: a long thin kite from r0 to r1 of a middle, in three skins."""
        a = math.radians(deg)
        ux, uy = math.cos(a), math.sin(a)
        P_ = lambda r, s_: (x + ux * r - uy * s_, y + uy * r + ux * s_)
        for k, (sk, tone) in enumerate(((1.0, 2), (0.66, 4), (0.32, 6))):
            m = r0 + (r1 - r0) * at
            e0, e1 = r0 + (r1 - r0) * 0.06 * k, r1 - (r1 - r0) * 0.16 * k
            self.lay([P_(e0, 0), P_(m, w * sk / 2), P_(e1, 0), P_(m, -w * sk / 2)], ramp[max(0, min(6, int(round(tone * v))))])

    def gem(self, x, y, r, ramp, v=1.0):
        """A chip: a square on its corner, its upper half lit."""
        for k, tone in ((1.0, 2), (0.62, 5)):
            self.lay([(x, y - r * k), (x + r * k, y), (x, y + r * k), (x - r * k, y)], ramp[int(round(tone * v))])
        self.lay([(x, y - r * 0.62), (x + r * 0.62, y), (x - r * 0.62, y)], ramp[6 if v > 0.8 else 5])

    def hoop(self, x, y, r, w, ramp, v=1.0, n=40, gaps=(), ry=1.0):
        """A ring of light, thinner to its inside."""
        for sk, tone in ((1.0, 2), (0.6, 4), (0.26, 6)):
            out = [(x + (r + w * sk / 2) * math.cos(2 * math.pi * i / n), y + ry * (r + w * sk / 2) * math.sin(2 * math.pi * i / n)) for i in range(n)]
            inn = [(x + max(0, r - w * sk / 2) * math.cos(2 * math.pi * i / n), y + ry * max(0, r - w * sk / 2) * math.sin(2 * math.pi * i / n)) for i in range(n)]
            m = np.clip(self.mask(out) - self.mask(inn), 0, 1)
            col = np.asarray(ramp[int(round(tone * v))], np.float32)
            self.c = self.c * (1 - m[..., None]) + col * m[..., None]
            self.a = self.a * (1 - m) + m

    def crescent(self, x, y, r, w, a0, a1, ramp, v=1.0, n=18, tones=(2, 4, 6), skins=(1.0, 0.62, 0.28)):
        """A piece of a ring: thick in its middle, run out to a point at both ends."""
        for sk, tone in zip(skins, tones):
            pts = []
            for side in (1, -1):
                for i in range(n + 1):
                    t = i / n if side > 0 else 1 - i / n
                    a = math.radians(a0 + (a1 - a0) * t)
                    q = r + side * w * sk / 2 * math.sin(math.pi * t) ** 0.7 + (1 - sk) * w * 0.18
                    pts.append((x + q * math.cos(a), y + q * math.sin(a)))
            self.lay(pts, ramp[max(0, min(6, int(round(tone * v))))])

    def sun(self, x, y, spikes, r0, ramp, tones=(2, 4, 6), skins=(1.0, 0.80, 0.56)):
        """A star of many points of unlike lengths, cut as one shape. spikes: (degrees, reach); r0: the valleys between them."""
        spikes = sorted(spikes)
        for sk, tone in zip(skins, tones):
            pts = []
            for i, (a, r) in enumerate(spikes):
                b = spikes[(i + 1) % len(spikes)][0] + (360 if i == len(spikes) - 1 else 0)
                m = (a + b) / 2
                q = r0 + (r - r0) * sk
                pts.append((x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a))))
                pts.append((x + r0 * (0.7 + 0.3 * sk) * math.cos(math.radians(m)), y + r0 * (0.7 + 0.3 * sk) * math.sin(math.radians(m))))
            self.lay(pts, ramp[tone])

    def star(self, x, y, r, ramp, v=1.0, n=4, thin=0.17, rot_=0.0):
        """A twinkle."""
        pts = lambda R, k: [(x + (R if i % 2 == 0 else R * k) * math.sin(rot_ + math.pi * i / n), y - (R if i % 2 == 0 else R * k) * math.cos(rot_ + math.pi * i / n)) for i in range(2 * n)]
        self.lay(pts(r, thin * 1.5), ramp[int(round(3 * v))])
        self.lay(pts(r * 0.86, thin), ramp[6])

    def done(self, rim=1.6, rim_col=None, glow=None, gk=0.8, gr=9.0, fade=1.0):
        """The picture at S px a unit. rim: the dark edge's width (units); glow: a colour of light round it."""
        H, W = self.h * S, self.w * S
        a = cv2.resize(self.a, (W, H), interpolation=cv2.INTER_AREA)
        c = cv2.resize(self.c, (W, H), interpolation=cv2.INTER_AREA)
        out_c, out_a = np.zeros_like(c), np.zeros_like(a)
        if glow is not None:
            g = np.clip(cv2.GaussianBlur(a, (0, 0), gr * S) * 1.5, 0, 1) * gk
            out_c, out_a = np.asarray(glow, np.float32) * g[..., None], g
        if rim:
            r = max(1, int(round(rim * S)))
            fat = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
            fat = cv2.GaussianBlur(fat, (0, 0), 0.6)
            fat = fat * 0.86
            out_c = out_c * (1 - fat[..., None]) + np.asarray(rim_col, np.float32) * fat[..., None]
            out_a = out_a * (1 - fat) + fat
        out_c = out_c * (1 - a[..., None]) + c
        out_a = out_a * (1 - a) + a
        rgb = np.where(out_a[..., None] > 0.002, out_c / np.maximum(out_a[..., None], 1e-3), 0)
        return Image.fromarray(np.dstack([rgb.clip(0, 255), out_a * 255 * fade]).round().clip(0, 255).astype(np.uint8), "RGBA")


def ease_out(t, p=3):
    return 1 - (1 - t) ** p


LANDS = 230                                             # units: the landing's picture, the dish in its middle


@kept
def land(foe=False, frames=4, size=LANDS):
    """The die meets the dish: the rim throws light off in short wedges and broken arcs, chips jump out of it."""
    ramp, c = (LILAC if not foe else EMBER), size / 2
    rng = np.random.default_rng(5)
    wedge = [(360 / 11 * i + rng.uniform(-9, 9), rng.uniform(0.7, 1.15), rng.uniform(9, 15)) for i in range(11)]
    chips_ = [(rng.uniform(0, 360), rng.uniform(0.6, 1.1), rng.uniform(3.4, 6.4)) for i in range(13)]
    out = []
    for i in range(frames):
        t = (i + 0.35) / frames
        L = Light(size)
        e = ease_out(t)
        for k, (a0, ln) in enumerate(((-150, 88), (-40, 74), (52, 96), (150, 58))):
            L.crescent(c, c, 74 + 22 * e, 17 * (1 - t) ** 0.8 + 1.5, a0 + 10 * t, a0 + ln * (1 - 0.45 * t), ramp)
        for a, k, w in wedge:
            r1 = 80 + 33 * e * k
            r0 = 76 + (r1 - 76) * max(0.0, (t - 0.2) / 0.8)
            if r1 - r0 > 4:
                L.kite(c, c, a, r0, r1, w * (1.05 - 0.7 * t), ramp, at=0.25)
        for a, k, z in chips_:
            q = 76 + 38 * e * k
            L.gem(c + q * math.cos(math.radians(a)), c + q * math.sin(math.radians(a)) + 14 * t * t, z * (1.1 - 0.75 * t), ramp)
        out.append(L.done(1.8, ramp[0], ramp[3], 0.8 * (1 - 0.8 * t), 8.0))
    return out


BURST = 420                                             # units: a 20's burst, the dish in its middle


@kept
def twenty(foe=False, frames=8, size=BURST):
    """A 20: the dish blazes up as one star, the star breaks into rays that run out, thick arcs after them, and sparks fly and fall."""
    ramp, c = (HOTGOLD if not foe else EMBER), size / 2
    rng = np.random.default_rng(12)
    spikes = [(360 / 18 * i + rng.uniform(-5, 5), (rng.uniform(0.60, 0.78) if i % 2 else rng.uniform(0.86, 1.0))) for i in range(18)]
    sparks = [(rng.uniform(0, 360), rng.uniform(0.45, 1.05), rng.uniform(6, 12.5), rng.uniform(0.0, 0.22), i % 4 == 0) for i in range(30)]
    arcs = [(-168, 92), (-66, 70), (18, 86), (112, 66)]
    reach = c - 10
    out = []
    for i in range(frames):
        t = (i + 0.3) / frames
        L = Light(size)
        e = ease_out(min(1.0, t * 1.35), 2.4)
        if i < 3:                                       # one star, white in its middle
            L.sun(c, c, [(a, 78 + (reach * k - 78) * (0.42 + 0.58 * e)) for a, k in spikes], 84 + 26 * e, ramp, skins=(1.0, 0.76, 0.46), tones=(2, 4, 6))
            if i > 0:                                   # it opens from its middle
                hole = 70 + 30 * (i - 1)
                L.cut([(c + hole * math.cos(2 * math.pi * q / 18 + 0.2) * (1 + 0.10 * (q % 2)), c + hole * math.sin(2 * math.pi * q / 18 + 0.2) * (1 + 0.10 * (q % 2))) for q in range(18)])
        else:
            for a, k in spikes:
                r1 = 78 + (reach - 78) * k * min(1.0, 0.86 + 0.2 * e)
                r0 = 96 + (r1 - 96) * ((t - 0.3) / 0.7) ** 0.8
                if r1 - r0 > 6:
                    L.kite(c, c, a + 3 * t, r0, r1, 36 * (1.10 - t) * (0.6 + 0.5 * k), ramp, at=0.30)
        if 0 < i < frames - 3:
            for a0, ln in arcs:
                u = (t - 0.1) / 0.66
                L.crescent(c, c, 92 + (reach - 112) * ease_out(u, 2.0), 24 * (1 - u) ** 0.9 + 2.0, a0 + 24 * u, a0 + ln * (1 - 0.35 * u) + 24 * u, ramp)
        for a, k, z, d, tw in sparks:
            u = (t - d) / (1 - d)
            if u <= 0:
                continue
            q = 74 + (reach - 80) * ease_out(u, 2.2) * k
            x, y = c + q * math.cos(math.radians(a)), min(size - 9, c + q * math.sin(math.radians(a)) + 40 * u * u)
            z1 = z * (1.12 - 0.85 * u)
            (L.star(x, y, z1 * 1.7, ramp) if tw else L.gem(x, y, z1, ramp))
        out.append(L.done(2.2, ramp[0], ramp[3], 0.62 * (1 - 0.8 * t), 13.0))
    return out


@kept
def shine(foe=False, frames=12, size=300, n=12):
    """What stays behind the dish after a 20: a wheel of rays that turns, twinkles among them. It comes round to its start after one ray's step."""
    ramp, c = (HOTGOLD if not foe else EMBER), size / 2
    rng = np.random.default_rng(3)
    tw = [(rng.uniform(0, 360), rng.uniform(92, 138), rng.uniform(5, 9), rng.uniform(0, 1)) for _ in range(9)]
    out = []
    for i in range(frames):
        t = i / frames
        L = Light(size)
        for j in range(n):
            a = 360 / n * (j + t)
            breathe = 0.5 + 0.5 * math.sin(2 * math.pi * (t + (0.5 if j % 2 else 0)))
            r1 = (c - 8) * (0.80 if j % 2 else 0.97) * (0.94 + 0.06 * breathe)
            L.kite(c, c, a if n % 2 == 0 else a, 40, r1, 27 if j % 2 == 0 else 17, ramp, 0.86, at=0.46)
        for a, r, z, d in tw:
            u = (t + d) % 1.0
            z1 = z * math.sin(math.pi * min(1, u * 1.6)) if u < 0.62 else 0
            if z1 > 1.5:
                L.star(c + r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a)), z1, ramp)
        im = L.done(1.5, ramp[0], ramp[3], 0.55, 12.0)
        # the wheel fades to its rim, so that no ray has a cut foot
        yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
        rr = np.sqrt((xx - im.width / 2) ** 2 + (yy - im.height / 2) ** 2) / (im.width / 2)
        al = np.asarray(im.getchannel("A"), np.float32) * np.clip((1.0 - rr) / 0.34, 0, 1) ** 0.8
        im.putalpha(Image.fromarray(al.round().astype(np.uint8)))
        out.append(im)
    # n rays of two kinds: after one step of a ray the two have changed places, so the turn runs over two
    return out


@kept
def shatter(frames=6, size=260):
    """A 1: pieces of the stone break off and fall, a dull red light goes out."""
    c = size / 2
    rng = np.random.default_rng(8)
    st = WIRES["Worst"][0]
    bits = [(rng.uniform(-170, -10) if i % 3 else rng.uniform(0, 360), rng.uniform(40, 104), rng.uniform(7, 14), rng.uniform(0, 6.3), rng.uniform(-3, 3)) for i in range(17)]
    out = []
    for i in range(frames):
        t = (i + 0.4) / frames
        L = Light(size)
        if t < 0.6:
            for a0, ln in ((-160, 80), (-50, 60), (40, 92), (150, 44)):
                L.crescent(c, c, 72 + 26 * ease_out(t / 0.6), 15 * (1 - t / 0.6) + 1.2, a0, a0 + ln * (1 - 0.5 * t), EMBER, 0.8)
        for a, v, z, r0, w in bits:
            x = c + math.cos(math.radians(a)) * (30 + v * ease_out(t, 2))
            y = c + math.sin(math.radians(a)) * (30 + v * ease_out(t, 2)) + 130 * t * t
            z1 = z * (1 - 0.35 * t)
            if y > size - 8:
                continue
            q = [(x + z1 * k * math.cos(r0 + w * t + b), y + z1 * k * math.sin(r0 + w * t + b)) for b, k in ((0.2, 1.0), (1.9, 0.8), (3.4, 1.05), (4.9, 0.6))]
            L.lay(q, (74, 62, 84))
            L.lay([(x, y)] + q[2:4] + [q[0]], (138, 124, 146))
            L.lay([q[2], q[3], (x + (q[3][0] - x) * 0.5, y + (q[3][1] - y) * 0.5)], (206, 194, 208))
        out.append(L.done(1.7, (12, 8, 16), (170, 30, 36), 0.5 * max(0.0, 1 - 1.6 * t), 9.0))
    return out


@kept
def notch(f, foe=False, px=40):
    """The notch a throw came to: larger than its fellows, white-hot, a light round it."""
    ramp = HOTGOLD if not foe else EMBER
    if f == 1:
        ramp = [(40, 4, 12), (110, 12, 24), (190, 30, 40), (240, 80, 76), (255, 140, 126), (255, 206, 194), (255, 250, 246)]
    L = Light(px)
    c, a = px / 2, math.radians(angle(f))
    ux, uy = math.cos(a), math.sin(a)
    P_ = lambda r, s_: (c + ux * r - uy * s_, c + uy * r + ux * s_)
    for k, tone in ((1.0, 3), (0.74, 5), (0.46, 6)):
        w, h = 13.0 * k, 17.0 * k
        L.lay([P_(-h / 2, -w * 0.40), P_(h / 2, -w * 0.54), P_(h / 2, w * 0.54), P_(-h / 2, w * 0.40)], ramp[tone])
    L.lay([P_(-8.2, -4.4), P_(-14.4, 0), P_(-8.2, 4.4)], ramp[5])                  # and a point toward the die
    return L.done(1.8, (6, 4, 10), ramp[3], 0.95, 4.2)


def numerals(kind, px=56, pad=4):
    """0 to 9 for a die's front face: large, white, with a dark edge (it is what he looks for); the stone's own hue only at the letters' feet."""
    import thin5
    tone = {"Ours": ((255, 255, 255), (236, 226, 255), (22, 6, 48)), "Foe": ((255, 255, 255), (255, 226, 208), (48, 4, 10)), "Best": ((255, 255, 255), (255, 246, 206), (104, 36, 4)),
            "Worst": ((255, 236, 232), (242, 176, 168), (40, 4, 8)), "OursDim": ((214, 204, 232), (168, 152, 200), (16, 6, 34)), "FoeDim": ((230, 206, 200), (190, 146, 140), (34, 4, 8))}[kind]
    thin5.NUM["_die"] = tone
    keep, thin5.DIGIT_OUT = thin5.DIGIT_OUT, pad
    try:
        return {k: v for k, v in thin5.digits(px, "_die").items() if k.isdigit()}
    finally:
        thin5.DIGIT_OUT = keep
        del thin5.NUM["_die"]


def with_number(im, text, kind, cx, cy, pad=4):
    """A number laid on a die, its middle at cx, cy (units): what the screen does with the same pieces."""
    ds = numerals(kind)
    w = sum(ds[ch].width - 2 * pad * S for ch in text) + 2 * pad * S
    x = cx * S - w / 2
    for ch in text:
        g = ds[ch]
        im.alpha_composite(g, (int(round(x)), int(round(cy * S - g.height / 2))))
        x += g.width - 2 * pad * S
    return im


# --------------------------------------------------------------------------------------------- what a frame is hewn of: stone, iron, wood
IRON = [(8, 6, 11), (20, 16, 24), (36, 30, 41), (56, 48, 60), (82, 73, 86), (122, 112, 124), (196, 188, 200)]
BLOODIRON = [(12, 4, 8), (30, 9, 16), (52, 15, 25), (80, 26, 35), (112, 44, 50), (158, 78, 76), (228, 164, 150)]
BRONZE = [(26, 12, 8), (62, 32, 14), (110, 62, 24), (160, 100, 38), (208, 148, 66), (242, 200, 116), (255, 242, 196)]
LIGHT2 = np.array([-0.50, -0.66, 0.56], np.float32) / np.linalg.norm([-0.50, -0.66, 0.56])


def noise2(h, w, cell, seed, ay=1.0):
    """Smooth noise -1..1 of any size, its lumps cell px across."""
    rng = np.random.default_rng(seed)
    g = rng.random((max(2, int(h / (cell * ay)) + 3), max(2, int(w / cell) + 3))).astype(np.float32)
    big = cv2.resize(g, (int(g.shape[1] * cell), int(g.shape[0] * cell * ay)), interpolation=cv2.INTER_CUBIC)[:h, :w]
    return np.clip((big - 0.5) * 2.4, -1, 1)


def poly2(size, pts, k=4):
    """A polygon (units) as a soft mask at S px a unit."""
    w, h = size
    m = np.zeros((h * S * k // 2, w * S * k // 2), np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(pts, np.float32) * S * k / 2 * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.resize(m, (w * S, h * S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0


def hewn(size, mask, ramp, seed=1, bevel=3.0, lo=0.10, hi=0.72, facets=26, rough=0.10, tilt=0.16, wash=0.18, edge=0.30, light=None):
    """A shape cut out of something solid: the slope at its edge, broad facets left by the chisel, a grain; lit from the upper left, in a ramp. Returns colour and alpha."""
    h, w = mask.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    solid = (mask > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(cv2.copyMakeBorder(solid, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0), cv2.DIST_L2, 5)[1:-1, 1:-1]
    hb = np.clip(d / (bevel * S), 0, 1) * bevel * S
    hb = cv2.GaussianBlur(hb, (0, 0), 0.9)
    gx, gy = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3) / 8
    slope = -(gx * LIGHT2[0] + gy * LIGHT2[1])
    v = np.full((h, w), 0.5, np.float32) + slope * edge * 2.2
    if facets:
        rng = np.random.default_rng(seed)
        n = max(4, int(w * h / (facets * S) ** 2))
        px, py = rng.uniform(0, w, n), rng.uniform(0, h, n)
        best = np.full((h, w), 1e9, np.float32)
        nxt = best.copy()
        val, off = np.zeros((h, w), np.float32), rng.uniform(-1, 1, (n, 3))
        for q in range(n):
            dd = np.abs(xx - px[q]) * 0.9 + np.abs(yy - py[q]) * 1.1
            t = tilt * (off[q, 0] * 0.55 + ((xx - px[q]) * off[q, 1] + (yy - py[q]) * off[q, 2]) / (facets * S) * 0.8)
            near = dd < best
            nxt = np.where(near, best, np.minimum(nxt, dd))
            val = np.where(near, t, val)
            best = np.where(near, dd, best)
        joint = np.clip(1 - (nxt - best) / (1.7 * S), 0, 1)
        v += val - joint * tilt * 0.75
    v += noise2(h, w, 9 * S, seed + 3) * rough * 0.5 + noise2(h, w, 2.2 * S, seed + 4, 0.6) * rough * 0.5
    ys = np.where(solid.any(1))[0]
    if len(ys):
        v += wash * (0.5 - (yy - ys[0]) / max(1, ys[-1] - ys[0]))
    if light is not None:
        v += light
    val = np.clip(lo + (hi - lo) * v, 0.0, 1.0)
    val = B_band(val, 13, 0.6) * 0.55 + val * 0.45
    return B.ramp(val, ramp) * 255.0, mask


def B_band(v, k, soft):
    x = np.clip(v, 0, 1) * k
    i = np.floor(x)
    f = np.clip((x - i - 0.5) / soft + 0.5, 0, 1)
    return (i + f * f * (3 - 2 * f)) / k


class Sheet:
    """A picture put together of layers, w by h units at S px: colours laid with a mask, shadows, glows, other pictures."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.c, self.a = np.zeros((h * S, w * S, 3), np.float32), np.zeros((h * S, w * S), np.float32)

    def lay(self, rgb, m):
        m3 = m[..., None]
        rgb = np.asarray(rgb, np.float32)
        self.c = self.c * (1 - m3) + rgb * m3
        self.a = self.a * (1 - m) + m

    def poly(self, pts):
        return poly2((self.w, self.h), pts)

    def shadow(self, m, dx=2.0, dy=3.0, soft=2.0, k=0.55):
        M = np.float32([[1, 0, dx * S], [0, 1, dy * S]])
        s = cv2.GaussianBlur(cv2.warpAffine(m, M, (m.shape[1], m.shape[0])), (0, 0), soft * S) * k
        under = s * (1 - self.a)                        # behind what is there already
        self.c = np.where((self.a + under)[..., None] > 1e-4, (self.c * 1.0), self.c)
        self.a = self.a + under

    def glow(self, m, col, r, k=0.8, over=False):
        g = np.clip(cv2.GaussianBlur(m, (0, 0), r * S) * 1.4, 0, 1) * k
        if over:
            self.c = 255 - (255 - self.c) * (1 - g[..., None] * np.asarray(col, np.float32) / 255.0)
        else:
            self.lay(col, g)

    def picture(self, im, x, y, m=None):
        """Another picture laid at x, y (units), through a mask of this sheet's if given."""
        a = np.zeros((self.h * S, self.w * S, 4), np.float32)
        p = np.asarray(im.convert("RGBA")).astype(np.float32)
        x0, y0 = int(round(x * S)), int(round(y * S))
        sx, sy = max(0, -x0), max(0, -y0)
        ph, pw = min(p.shape[0] - sy, a.shape[0] - max(0, y0)), min(p.shape[1] - sx, a.shape[1] - max(0, x0))
        if ph <= 0 or pw <= 0:
            return np.zeros(a.shape[:2], np.float32)
        a[max(0, y0):max(0, y0) + ph, max(0, x0):max(0, x0) + pw] = p[sy:sy + ph, sx:sx + pw]
        al = a[..., 3] / 255.0 * (1 if m is None else m)
        self.lay(a[..., :3], al)
        return al

    def rim(self, m, w=1.5, col=(5, 4, 9)):
        """A dark line all round a shape, under it."""
        r = max(1, int(round(w * S)))
        fat = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        self.lay(col, cv2.GaussianBlur(fat, (0, 0), 0.6))

    def done(self, pad=0, true=False):
        """The picture. Its soft edges go dark by themselves, which is what a thing's rim wants; a wash that is to be seen through (true) keeps its colour."""
        rgb = np.where(self.a[..., None] > 0.003, self.c / (np.maximum(self.a, 0.003)[..., None] if true else 1.0), 0)
        im = Image.fromarray(np.dstack([rgb.clip(0, 255), self.a * 255]).round().clip(0, 255).astype(np.uint8), "RGBA")
        if pad:
            im.info["pad"] = pad
        return im


def ring_pts(cx, cy, r, n, off=0.0, r2=None):
    out = []
    for i in range(n):
        a = math.radians(off + 360 / n * i)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        if r2 is not None:
            b = math.radians(off + 360 / n * (i + 0.5))
            out.append((cx + r2 * math.cos(b), cy + r2 * math.sin(b)))
    return out


# ------------------------------------------------------------------------------------------------------------------ the bosses
BOSSES = {"Aberrant Brute": False, "Trork Chieftain": True, "Hedera": False, "Firesteel Golem": False, "Feastmaster": True, "Voidtaken Bear": False, "Void Guardian": True, "Great Void Eye": True}
HEAD = 150                                              # units: a boss's head in its ring


@kept
def boss_head(name, great, size=HEAD):
    """A boss's own head breaking out of a ring of iron: the ring's upper half behind it, its lower half over its shoulders. The boss of a land has horns on his."""
    import creatures5
    q = Sheet(size, size)
    cx, cy, R = size / 2, size * 0.565, 53.0
    metal = BRONZE if great else P.STEEL
    outer, inner = q.poly(ring_pts(cx, cy, R, 24, 7.5)), q.poly(ring_pts(cx, cy, R - 8.5, 24, 7.5))
    spikes = np.zeros_like(outer)
    if great:                                           # two horns to the sides, thorns below
        for sx in (-1, 1):
            horn = [(cx + sx * (R - 8), cy - 24), (cx + sx * (R + 8), cy - 22), (cx + sx * (R + 17), cy - 40), (cx + sx * (R + 14), cy - 62), (cx + sx * (R + 5), cy - 44), (cx + sx * (R - 10), cy - 38)]
            spikes = np.maximum(spikes, q.poly(horn))
        thorns = (28, 60, 90, 120, 152)
    else:
        thorns = (20, 55, 90, 125, 160, -28, 208)
    for a in thorns:
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        L_ = 13 if great else 9
        spikes = np.maximum(spikes, q.poly([(cx + ux * (R - 4) - uy * 7, cy + uy * (R - 4) + ux * 7), (cx + ux * (R + L_), cy + uy * (R + L_)), (cx + ux * (R - 4) + uy * 7, cy + uy * (R - 4) - ux * 7)]))
    allm = np.maximum(outer, spikes)
    q.shadow(allm, 2, 4, 2.4, 0.6)
    q.rim(allm, 1.8)
    q.lay(*hewn((size, size), spikes, metal if great else IRON, 5, 4.0, 0.12, 0.92, 0, 0.10, edge=0.5))
    # the well: dark, a burst of light behind the head
    yy, xx = np.mgrid[0:size * S, 0:size * S].astype(np.float32) / S
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R
    ang = np.arctan2(yy - cy, xx - cx)
    rays = 0.5 + 0.5 * np.sign(np.cos(ang * 9 + 0.4))
    dark, mid, hot = (np.array(c, np.float32) for c in ((22, 4, 10), (150, 26, 24), (255, 150, 70)))
    t = np.clip(1.05 - r, 0, 1) ** 1.1
    well = dark + (mid - dark) * (t * (0.72 + 0.28 * rays))[..., None] + (hot - mid) * (np.clip(t - 0.55, 0, 1) * 0.9)[..., None]
    q.lay(well, outer)
    ringm = np.clip(outer - inner, 0, 1)

    def band(m):
        q.lay(*hewn((size, size), m, metal, 9, 2.6, 0.14, 0.95, 14, 0.10, 0.12, 0.30, 0.55))

    q.rim(ringm, 0.0)
    band(ringm)
    im = creatures5.cut_out(name, 640)                    # the head: larger than the ring, its crown above it
    box = im.getbbox()
    im = im.crop(box)
    k = min(1.0, 1.04 * size * S / im.width, 1.12 * size * S / im.height)
    k = max(1.02 * 2 * R * S / im.width, min(k, 1.30 * 2 * R * S / im.width))
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    hw, hh = im.width / S, im.height / S
    x, y = cx - hw / 2, max(3.0, cy + R * 0.98 - hh)
    low = q.poly([(0, 0), (size, 0), (size, cy + 6)] + [(cx + (R - 5) * math.cos(math.radians(a)), cy + (R - 5) * math.sin(math.radians(a))) for a in range(4, 178, 6)] + [(0, cy + 6)])      # nothing of it hangs out under the ring
    a = np.zeros((size * S, size * S), np.float32)
    lay = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    lay.paste(im, (int(x * S), int(y * S)))
    la = np.asarray(lay.getchannel("A")).astype(np.float32) / 255 * low
    sh = cv2.GaussianBlur(cv2.warpAffine(la, np.float32([[1, 0, 3 * S], [0, 1, 5 * S]]), (size * S, size * S)), (0, 0), 2.5 * S) * 0.6
    q.c *= (1 - sh * np.minimum(1, q.a))[..., None]
    q.rim(la, 1.7)
    q.lay(np.asarray(lay.convert("RGB")).astype(np.float32), la)
    # the ring's lower half, over his shoulders
    lower = ringm * np.clip((yy - (cy + 10)) / 3.0, 0, 1)
    dk = np.clip(cv2.dilate(lower, np.ones((5, 5))) - lower, 0, 1) * inner
    q.lay((5, 4, 9), dk)
    band(lower)
    for a in ((30, 62, 90, 118, 150) if great else (40, 90, 140)):       # rivets
        px, py = cx + (R - 4.2) * math.cos(math.radians(a)), cy + (R - 4.2) * math.sin(math.radians(a))
        q.lay((8, 5, 8), q.poly(ring_pts(px, py, 3.4, 10)))
        q.lay(metal[5], q.poly(ring_pts(px - 0.3, py - 0.4, 2.2, 10)))
        q.lay(metal[6], q.poly(ring_pts(px - 0.8, py - 0.9, 1.0, 8)))
    return q.done()


BOSS_W, BOSS_H = 392, 104


@kept
def boss_plate(great, rage=False, w=BOSS_W, h=BOSS_H):
    """The plate behind a boss's name and bar: blood iron hewn in broad facets, a rim of bronze (steel for a mini boss), its far end cut like a banner's.
    rage: its cracks burn."""
    pad = 10
    q = Sheet(w + 2 * pad, h + 2 * pad)
    o = pad
    W, H = w, h
    out = [(o, o + 14), (o + 8, o + 14), (o + 8, o + 6), (o + 16, o + 6), (o + 16, o), (o + W - 22, o), (o + W - 22, o + 6), (o + W - 12, o + 6), (o + W - 12, o + 14), (o + W, o + 14),
           (o + W - 10, o + H * 0.5), (o + W, o + H - 14), (o + W - 12, o + H - 14), (o + W - 12, o + H - 6), (o + W - 22, o + H - 6), (o + W - 22, o + H), (o + 16, o + H), (o + 16, o + H - 6), (o + 8, o + H - 6), (o + 8, o + H - 14), (o, o + H - 14)]
    m = q.poly(out)
    q.shadow(m, 2, 4, 2.6, 0.6)
    q.rim(m, 1.6)
    metal = BRONZE if great else P.STEEL
    q.lay(*hewn((q.w, q.h), m, metal, 3, 2.4, 0.10, 0.92, 18, 0.12, 0.10, 0.34, 0.5))
    solid = (m > 0.5).astype(np.uint8)
    inner = (cv2.distanceTransform(solid, cv2.DIST_L2, 5) > 4.2 * S).astype(np.float32)
    inner = cv2.GaussianBlur(inner, (0, 0), 0.7)
    q.lay((6, 4, 8), (cv2.dilate(inner, np.ones((5, 5))) * m))
    q.lay(*hewn((q.w, q.h), inner, BLOODIRON, 11, 3.0, 0.06, 0.60, 34, 0.12, 0.20, 0.40, 0.34))
    if rage:                                            # veins of fire in it
        rng = np.random.default_rng(4)
        v = np.zeros((q.h * S * 2, q.w * S * 2), np.uint8)
        for _ in range(11):
            x, y, a = rng.uniform(80, q.w - 20), rng.uniform(12, q.h - 12), rng.uniform(0, 6.28)
            for _s in range(rng.integers(4, 9)):
                nx, ny = x + rng.uniform(8, 18) * math.cos(a), y + rng.uniform(6, 13) * math.sin(a)
                cv2.line(v, (int(x * S * 2), int(y * S * 2)), (int(nx * S * 2), int(ny * S * 2)), 255, int(rng.uniform(3, 7)), cv2.LINE_AA)
                x, y, a = nx, ny, a + rng.uniform(-0.9, 0.9)
        v = cv2.resize(v, (q.w * S, q.h * S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * inner
        q.lay((10, 2, 4), np.clip(cv2.dilate(v, np.ones((5, 5))), 0, 1) * inner * 0.9)
        q.lay((232, 62, 24), v)
        q.lay((255, 196, 104), np.clip(cv2.erode(v, np.ones((3, 3))), 0, 1))
        q.glow(v, (200, 40, 16), 5, 0.75, over=True)
    im = q.done()
    im.info["pad"] = pad
    return im


@kept
def boss_track(w=48, h=24):
    """The groove a boss's health lies in: cut deep into the plate, its lower lip lit."""
    q = Sheet(w, h)
    m = q.poly([(0, 3), (3, 3), (3, 0), (w - 3, 0), (w - 3, 3), (w, 3), (w, h - 3), (w - 3, h - 3), (w - 3, h), (3, h), (3, h - 3), (0, h - 3)])
    yy = np.mgrid[0:h * S, 0:w * S][0].astype(np.float32) / (h * S)
    q.lay(np.array((8, 4, 8), np.float32), m)
    lip = np.clip(m - cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, -1.2 * S]]), (w * S, h * S)), 0, 1)
    q.lay(np.array((150, 92, 84), np.float32), lip * 0.9)
    inner = q.poly([(2, 4), (4, 4), (4, 2), (w - 4, 2), (w - 4, 4), (w - 2, 4), (w - 2, h - 4), (w - 4, h - 4), (w - 4, h - 2), (4, h - 2), (4, h - 4), (2, h - 4)])
    q.lay((np.array((12, 5, 9), np.float32) + np.array((26, 10, 14), np.float32) * yy[..., None]), inner)
    return q.done()


@kept
def boss_fill(lost=False, w=48, h=20):
    """What fills it: blood behind glass, a light along its upper third, darker at its foot; or what was just lost, pale."""
    yy = (np.mgrid[0:h * S, 0:w * S][0].astype(np.float32) + 0.5) / (h * S)
    ramp = [(70, 6, 20), (126, 12, 26), (186, 26, 34), (228, 52, 46), (250, 104, 78), (255, 176, 140), (255, 236, 214)] if not lost else [(120, 70, 40), (170, 112, 62), (214, 160, 96), (240, 204, 140), (252, 230, 180), (255, 244, 214), (255, 255, 244)]
    v = np.where(yy < 0.10, 0.82, np.where(yy < 0.34, 0.66, np.where(yy < 0.66, 0.50, np.where(yy < 0.88, 0.34, 0.18))))
    rgb = B.ramp(v.astype(np.float32), ramp) * 255
    return Image.fromarray(np.dstack([rgb, np.full(yy.shape, 255, np.float32)]).round().astype(np.uint8), "RGBA")


@kept
def boss_notch(gone=False, w=20, h=38):
    """Where on his health he changes: a tooth of metal from above and one from below, a gem between them; once he has, it is dead."""
    q = Sheet(w, h)
    c = w / 2
    teeth = np.maximum(q.poly([(c - 7, 1), (c + 7, 1), (c + 5, 7), (c, 14), (c - 5, 7)]), q.poly([(c - 7, h - 1), (c + 7, h - 1), (c + 5, h - 7), (c, h - 14), (c - 5, h - 7)]))
    line = q.poly([(c - 1.2, 8), (c + 1.2, 8), (c + 1.2, h - 8), (c - 1.2, h - 8)])
    q.rim(np.maximum(teeth, line), 1.6)
    q.lay((14, 6, 8), line)
    q.lay(*hewn((w, h), teeth, BRONZE if not gone else IRON, 2, 3.0, 0.2, 0.98, 0, 0.05, edge=0.5))
    if not gone:
        for y in (7, h - 7):
            q.lay((120, 20, 10), q.poly(ring_pts(c, y, 3.4, 4)))
            q.lay((255, 120, 60), q.poly(ring_pts(c, y, 2.2, 4)))
            q.lay((255, 236, 190), q.poly(ring_pts(c - 0.5, y - 0.6, 1.0, 4)))
    return q.done()


@kept
def boss_pip(kind, on, n=26):
    """What builds up in him, one by one: the Brute's belly, the Golem's heat, the hits a sword still needs."""
    q = Sheet(n, n)
    c = n / 2
    if kind == "Bloat":
        m = q.poly(ring_pts(c, c + 0.5, 9.6, 18))
        ramp = [(28, 14, 34), (64, 26, 52), (124, 46, 66), (190, 84, 78), (232, 140, 98), (252, 204, 142), (255, 246, 214)] if on else IRON
    elif kind == "Heat":
        m = q.poly([(c - 9, c - 3), (c - 6, c - 8), (c + 6, c - 8), (c + 9, c - 3), (c + 9, c + 8), (c - 9, c + 8)])
        ramp = [(60, 8, 8), (132, 24, 10), (214, 74, 16), (252, 138, 32), (255, 198, 82), (255, 238, 168), (255, 255, 240)] if on else IRON
    else:
        m = q.poly([(c - 2.6, 3), (c, 0.8), (c + 2.6, 3), (c + 2.6, c + 3), (c + 6.4, c + 3), (c + 6.4, c + 5.6), (c + 1.8, c + 5.6), (c + 1.8, n - 2), (c - 1.8, n - 2), (c - 1.8, c + 5.6), (c - 6.4, c + 5.6), (c - 6.4, c + 3), (c - 2.6, c + 3)])
        ramp = P.STEEL if on else IRON
    if on and kind != "Blade":
        q.glow(m, (255, 120, 50) if kind == "Heat" else (220, 110, 90), 2.6, 0.8)
    q.rim(m, 1.6)
    q.lay(*hewn((n, n), m, ramp, 6, 5.5 if kind == "Bloat" else 2.6, 0.18 if on else 0.10, 0.96 if on else 0.55, 0, 0.10, edge=0.62 if kind == "Bloat" else 0.42))
    if on and kind == "Bloat":
        for x0, y0, x1, y1 in ((c - 7, c + 2, c - 2, c + 4), (c - 2, c + 4, c + 1, c + 8), (c + 3, c - 6, c + 5, c - 1), (c + 5, c - 1, c + 8, c + 1)):
            q.lay((110, 24, 54), q.poly([(x0, y0 - 0.7), (x1, y1 - 0.5), (x1, y1 + 0.5), (x0, y0 + 0.7)]) * m)
        q.lay((255, 250, 232), q.poly(ring_pts(c - 3.6, c - 4.0, 1.8, 8)) * m)
    return q.done()


@kept
def boss_fire(frames=10, w=400, h=58):
    """What stands along his plate once he rages: flames that lick up over its edge, a strip that comes round to its start."""
    rng = np.random.default_rng(9)
    n = 23
    base = [((i + 0.5) / n * w + rng.uniform(-5, 5), rng.uniform(0.55, 1.0), rng.uniform(13, 21), rng.uniform(0, 1), rng.choice([1, 2]), rng.uniform(-1, 1)) for i in range(n)]
    ramp = [(58, 6, 8), (130, 16, 10), (212, 52, 14), (250, 118, 26), (255, 188, 64), (255, 236, 150), (255, 255, 236)]
    out = []
    for f in range(frames):
        t = f / frames
        L = Light(w, h)
        for skin, (kw, kh, tone) in enumerate(((1.0, 1.0, 1), (0.80, 0.80, 2), (0.60, 0.60, 3), (0.38, 0.40, 5))):
            for x, tall, wide, ph, sp, lean in base:
                u = (t * sp + ph) % 1.0
                lick = 0.62 + 0.38 * math.sin(2 * math.pi * u) ** 2 if True else 1
                H = (h - 7) * tall * lick * kh
                W2 = wide * kw * (0.9 + 0.1 * math.cos(2 * math.pi * u))
                sway = 6.5 * math.sin(2 * math.pi * (u + 0.2)) + 3 * lean
                y0 = h + 3
                pts = [(x - W2 / 2, y0), (x - W2 * 0.52, y0 - H * 0.28), (x - W2 * 0.26 + sway * 0.4, y0 - H * 0.62), (x + sway, y0 - H), (x + W2 * 0.20 + sway * 0.45, y0 - H * 0.60), (x + W2 * 0.50, y0 - H * 0.30), (x + W2 / 2, y0)]
                L.lay(pts, ramp[tone])
        for x, tall, wide, ph, sp, lean in base[::3]:                        # sparks that leave them
            u = (t + ph) % 1.0
            y = h - 16 - (h - 22) * u
            if u < 0.86:
                L.gem(x + 9 * lean + 8 * math.sin(6 * u + ph * 6), y, 2.6 * (1 - u) + 1.0, ramp)
        out.append(L.done(1.6, ramp[0], (240, 90, 24), 0.45, 5.0))
    return out


# ------------------------------------------------------------------------------------------------- the great moments: a crest for each
CARDO = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
ROYAL = [(8, 10, 40), (16, 26, 84), (28, 50, 142), (44, 82, 196), (82, 130, 234), (148, 188, 252), (226, 240, 255)]
WINE = [(26, 4, 16), (64, 10, 26), (112, 20, 34), (164, 36, 44), (208, 72, 64), (242, 142, 118), (255, 226, 204)]
PLUMS = [(20, 8, 44), (46, 18, 90), (82, 36, 146), (124, 64, 196), (170, 110, 234), (216, 172, 255), (248, 234, 255)]
PINE = [(4, 24, 18), (10, 54, 36), (22, 92, 54), (44, 136, 72), (92, 184, 98), (164, 226, 146), (236, 255, 220)]
OCHRE = [(40, 18, 8), (92, 46, 14), (150, 82, 22), (204, 126, 36), (240, 176, 72), (255, 222, 140), (255, 248, 220)]
FROST = [(8, 20, 48), (18, 48, 92), (40, 92, 144), (80, 144, 194), (142, 200, 232), (206, 238, 252), (255, 255, 255)]
DUSK = [(14, 12, 20), (34, 30, 44), (60, 52, 70), (92, 80, 98), (132, 116, 132), (180, 164, 172), (232, 222, 224)]
CREST_W, CREST_H = 760, 330


def letters(text, px, ramp=P.GOLD, spacing=2.0, ttf=CARDO, edge=3.0, depth=3.4):
    """A word cut out of metal: its letters rounded to a ridge and lit, a dark edge round them, a hard shadow. Returns the picture at S px a unit."""
    f = ImageFont.truetype(ttf, int(round(px * S)))
    d0 = ImageDraw.Draw(Image.new("L", (4, 4)))
    gap = spacing * S
    w = int(sum(d0.textlength(ch, font=f) for ch in text) + gap * (len(text) - 1))
    pad = int((edge + 6) * S)
    W, H = w + 2 * pad, int(px * S * 1.5) + 2 * pad
    m = Image.new("L", (W, H), 0)
    d, x = ImageDraw.Draw(m), pad
    for ch in text:
        d.text((x, pad), ch, font=f, fill=255)
        x += d0.textlength(ch, font=f) + gap
    m = np.asarray(m, np.float32) / 255.0
    ys = np.where(m.max(1) > 0.1)[0]
    y0, y1 = max(0, ys[0] - pad), min(H, ys[-1] + pad)
    m = m[y0:y1 - (y1 - y0) % 2]
    m = m[:, :W - W % 2]
    h, w = m.shape
    solid = (m > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    hb = cv2.GaussianBlur(np.minimum(dist, depth * S), (0, 0), 1.1)
    gx, gy = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3) / 8
    slope = -(gx * LIGHT2[0] + gy * LIGHT2[1])
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    t = (yy - pad) / max(1, h - 2 * pad)
    v = 0.66 - 0.30 * t + slope * 0.95 + np.where(np.abs(t - 0.47) < 0.02, 0.0, 0) + noise2(h, w, 5 * S, 3) * 0.03
    v = np.where(t < 0.46, v + 0.06, v - 0.03)
    rgb = B.ramp(np.clip(v, 0.10, 1.0), ramp) * 255
    r = int(round(edge * S))
    fat = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (0, 0), 0.7)
    sh = cv2.warpAffine(fat, np.float32([[1, 0, 1.5 * S], [0, 1, 4 * S]]), (w, h)) * 0.55
    c, a = np.zeros((h, w, 3), np.float32), sh.copy()
    c = c * (1 - fat[..., None]) + np.array([int(q * 0.35) for q in ramp[0]], np.float32) * fat[..., None]
    a = a * (1 - fat) + fat
    c = c * (1 - m[..., None]) + rgb * m[..., None]
    return Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).round().astype(np.uint8), "RGBA")


def cloth(q, x0, x1, y0, y1, ramp, seed=1, folds=5, trim=True, torn=False):
    """A ribbon laid flat on a sheet: folds across it, a gold thread along each edge, a dark rim. Returns its mask."""
    h, w = q.a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / S
    if torn:
        rng = np.random.default_rng(seed)
        top = [(x, y0 + rng.uniform(0, 5)) for x in np.arange(x0, x1, 9)]
        low = [(x, y1 - rng.uniform(0, 9) * (1.6 if rng.random() > 0.8 else 1)) for x in np.arange(x0, x1, 7)][::-1]
        m = q.poly(top + [(x1, y0), (x1, y1)] + low)
    else:
        m = q.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    u = (xx - x0) / (x1 - x0)
    v = 0.50 + 0.13 * np.cos(u * math.pi * 2 * folds + seed) + 0.07 * np.cos(u * math.pi * 2 * folds * 2.3 + 1.7 * seed) - 0.10 * np.abs((yy - (y0 + y1) / 2) / (y1 - y0)) * 2
    v += noise2(h, w, 3 * S, seed, 0.35) * 0.035 - 0.05 * (np.mod((xx + yy) * 0.75, 2.0) < 1.0)          # a weave
    q.rim(m, 2.0)
    q.lay(B.ramp(np.clip(v, 0, 1), ramp) * 255, m)
    if trim:
        for a, b in ((y0 + 4.5, y0 + 8.0), (y1 - 8.0, y1 - 4.5)):
            t = np.clip((yy - a) * S + 0.5, 0, 1) * np.clip((b - yy) * S + 0.5, 0, 1) * m
            q.lay((40, 18, 8), np.clip((yy - a + 1) * S + 0.5, 0, 1) * np.clip((b + 1 - yy) * S + 0.5, 0, 1) * m * 0.8)
            q.lay(B.ramp(np.clip(v + 0.16, 0, 1), P.GOLD) * 255, t)
    return m


def bent(im, sag):
    """A picture laid along an arc: its middle stands sag units higher than its two ends."""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    a[..., :3] *= a[..., 3:4] / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    off = ((xx / (w - 1) - 0.5) * 2) ** 2 * sag * S
    b = cv2.remap(a, xx, yy - off, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    b[..., :3] = b[..., :3] / np.maximum(b[..., 3:4] / 255, 1e-3)
    return Image.fromarray(b.clip(0, 255).round().astype(np.uint8), "RGBA")


def scroll(text, ramp, px=62, w=None, h=74, torn=False, metal=P.GOLD, spacing=2.4, width=CREST_W):
    """A ribbon with a word cut in gold on it, its ends folded back, the whole laid along an arc."""
    word = letters(text, px, metal, spacing)
    ww = word.width / S
    w = w or max(300, ww + 70)
    H = h + 78
    q = Sheet(width, H)
    c, y = width / 2, 16
    dark = [tuple(int(v * 0.62) for v in t) for t in ramp]
    for sx in (-1, 1):                                  # the ends behind it, a fork cut in each
        x = c + sx * (w / 2)
        e0, e1 = sorted((x - sx * 26, x + sx * 70))
        m = cloth(q, e0, e1, y + 17, y + h + 17, dark, 3 + sx, 1.2, True, torn)
        notch = q.poly([(x + sx * 90, y - 16), (x + sx * 60, y + 13), (x + sx * 36, y + 17 + h / 2), (x + sx * 60, y + h + 21), (x + sx * 90, y + h + 50)])
        k = 1 - notch
        q.c *= k[..., None]
        q.a *= k
        q.lay((6, 4, 12), q.poly([(x - sx * 26, y + h), (x, y + h), (x - sx * 26, y + h + 17)]))        # the fold's own shade
    m = cloth(q, c - w / 2, c + w / 2, y, y + h, ramp, 2, 4, True, torn)
    im = q.done()
    im.alpha_composite(word, (int(c * S - word.width / 2), int((y + h / 2) * S - word.height / 2 + 1 * S)))
    return bent(im, 15)


def laurel(p, ramp, seed=3, k=1.0, bare=0):
    """Two branches that rise round a thing and nearly close over it. bare: how many leaves are gone from each."""
    for sx in (-1, 1):
        pts = [(0.5 + sx * 0.44 * k * math.sin(math.radians(a)), 0.52 + 0.43 * k * math.cos(math.radians(a))) for a in range(14, 160, 12)]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            p.form(B.mask([B.along(a, b, -0.1, 0.008), B.along(a, b, 1.1, 0.008), B.along(a, b, 1.1, -0.008), B.along(a, b, -0.1, -0.008)], 0), P.WOOD, "pillow", r=0.008, lo=0.2, hi=0.9, seam=2.4)
        for i in range(len(pts) - 1):
            if bare and (i * 5 + (sx > 0)) % 7 < bare:
                continue
            a, b = pts[i], pts[i + 1]
            d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for side in (-1, 1):
                t = math.radians(d + side * 46)
                ln = 0.115 * (1 - 0.035 * i)
                m = B.mask(B.leaf(a, (a[0] + ln * math.cos(t), a[1] + ln * math.sin(t)), 0.030, 0.012 * side, fat=0.45, n=6), 0.0015, seed + i * 3 + side)
                p.form(m, ramp, "soft", r=0.026, lo=0.20, hi=0.96, edge=(0.008, 0.26, -0.16), seam=2.6, under=0.4)


def emblem(kind, n=300):
    """What stands behind a crest's word."""
    p = B.Paint(np.zeros((N, N, 3), np.float32), seed=4)
    if kind in ("Victory", "Won"):
        laurel(p, P.GOLD if kind == "Won" else Q.LEAF, k=0.86)
        for a, b, sd in (((0.13, 0.95), (0.80, 0.03), 11), ((0.87, 0.95), (0.20, 0.03), 31)):
            Q.sword(p, a, b, 0.040, sd, blade=P.STEEL, hilt=P.GOLD)
    elif kind == "Band":                                 # one shield, quartered: the four who walk; a blade and a staff crossed behind it
        Q.sword(p, (0.13, 0.93), (0.86, 0.05), 0.044, 11, blade=P.STEEL, hilt=P.GOLD)
        p.form(B.mask(B.leaf((0.87, 0.97), (0.22, 0.17), 0.026, 0.0, fat=0.5, n=8), 0.002, 21), P.WOOD, "pillow", r=0.02, lo=0.16, hi=0.92, seam=3.5, edge=(0.010, 0.22, -0.16))
        for sx, sy in ((-0.07, 0.03), (0.055, -0.075)):  # (the staff's two horns hold its stone)
            p.form(B.mask(B.leaf((0.235, 0.185), (0.16 + sx, 0.085 + sy), 0.030, 0.03 if sx > 0 else -0.03, fat=0.6, n=6), 0.002, 24), P.GOLD, "chisel", r=0.02, lo=0.2, hi=0.98, seam=3.5, edge=(0.010, 0.22, -0.16))
        p.glowing(B.mask(B.blob(0.155, 0.085, 0.066, 9, 0.06, 25), 0.002, 25), Q.VIOLET, r=0.040, lo=0.42, hi=1.0, seam=3.5, hot=0.8)
        S_ = [(-0.80, -0.90), (-0.38, -1.00), (0.0, -0.86), (0.38, -1.00), (0.80, -0.90), (0.84, 0.02), (0.58, 0.64), (0.0, 1.08), (-0.58, 0.64), (-0.84, 0.02)]
        at_ = lambda pts, k=1.0, ox=0.0, oy=0.0: [(0.5 + 0.315 * (x * k + ox), 0.53 + 0.335 * (y * k + oy)) for x, y in pts]
        p.under(B.mask(at_(S_, 1.03), 0, 3), 0.6)
        p.form(B.mask(at_(S_), 0.002, 3), P.GOLD, "chisel", r=0.040, lo=0.10, hi=0.98, edge=(0.012, 0.22, -0.16), seam=4.0)
        field = B.mask(at_(S_, 0.80, 0.0, 0.01), 0.001, 4)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
        for a, (left, high, ramp) in enumerate(((True, True, Q.NAVY), (False, True, Q.VIOLET), (True, False, P.FIRE), (False, False, Q.LEAF))):
            cut = ((xx < 0.5) if left else (xx >= 0.5)) & ((yy < 0.50) if high else (yy >= 0.50))
            p.form(field * cut, ramp, "soft", r=0.10, lo=0.22 + 0.04 * a, hi=0.86, seam=3.0, grad=(70, -0.16))
        for pts in ([(0.484, 0.27), (0.516, 0.27), (0.516, 0.82), (0.484, 0.82)], [(0.292, 0.485), (0.708, 0.485), (0.708, 0.517), (0.292, 0.517)]):
            p.form(B.mask(pts, 0.0, 5) * field, P.GOLD, "chisel", r=0.012, lo=0.24, hi=1.0, seam=3.0, under=0.4)
        star = [(0.5 + (0.120 if i % 2 == 0 else 0.052) * math.sin(math.pi * i / 4), 0.501 - (0.120 if i % 2 == 0 else 0.052) * math.cos(math.pi * i / 4)) for i in range(8)]
        p.under(B.mask(star, 0, 6), 0.5)
        p.form(B.mask(star, 0.001, 6), P.GOLD, "chisel", r=0.030, lo=0.34, hi=1.0, seam=3.5, edge=(0.010, 0.24, -0.16), gloss=(0.985, P.GOLD[6]))
    elif kind == "Level":
        for sx in (-1, 1):                               # wings: five feathers a side
            for i in range(5):
                t = math.radians(-14 - 19 * i)
                a = (0.5 + sx * 0.13, 0.60 - 0.02 * i)
                ln = 0.42 - 0.035 * abs(i - 1.4)
                m = B.mask(B.leaf(a, (a[0] + sx * ln * math.cos(t), a[1] + ln * math.sin(t)), 0.058, -0.05 * sx, fat=0.60, n=7), 0.0015, 40 + i + 10 * (sx > 0))
                p.form(m, P.GOLD, "soft", r=0.05, lo=0.16 + 0.05 * i, hi=0.98, edge=(0.009, 0.28, -0.18), seam=3.2, under=0.5)
    elif kind in ("Defeat", "Home"):
        laurel(p, [tuple(int(v * 0.55 + 14) for v in c) for c in Q.LEAF] if kind == "Defeat" else [tuple(int(v * 0.8 + 10) for v in c) for c in P.GOLD], bare=4, k=0.86)
        if kind == "Defeat":                             # one sword whole, one broken
            Q.sword(p, (0.87, 0.95), (0.20, 0.03), 0.040, 31, blade=DUSK, hilt=P.BONE)
            keep = p.c.copy(), p.a.copy(), p.hot.copy()
            Q.sword(p, (0.13, 0.95), (0.80, 0.03), 0.040, 11, blade=DUSK, hilt=P.BONE)
            gone = B.mask([(0.52, 0.0), (1.0, 0.0), (1.0, 0.62), (0.66, 0.40), (0.58, 0.46), (0.57, 0.34), (0.50, 0.36)], 0)
            p.c, p.a, p.hot = p.c * (1 - gone[..., None]) + keep[0] * gone[..., None], p.a * (1 - gone) + keep[1] * gone, p.hot * (1 - gone) + keep[2] * gone
    out = cut_out(p, n, (8, 5, 14), edge=0.012, tex=0.05, bloom=0.2)
    return out


def scene(kind, n=210):
    """A land, seen through a round window of its own stone: the road runs into it."""
    q = Sheet(n, n)
    c, R = n / 2, n / 2 - 9
    yy, xx = np.mgrid[0:n * S, 0:n * S].astype(np.float32) / S
    ring, hole = q.poly(ring_pts(c, c, R, 26, 4)), q.poly(ring_pts(c, c, R - 12, 26, 4))
    sky, far, mid, near, road, stone = {
        "Woods": (((24, 70, 92), (214, 226, 150)), (52, 118, 92), (28, 88, 58), (14, 54, 38), (206, 168, 104), PINE),
        "Steppe": (((52, 78, 134), (255, 196, 110)), (196, 132, 66), (222, 160, 62), (150, 92, 32), (246, 214, 144), OCHRE),
        "Stones": (((22, 34, 78), (170, 214, 240)), (104, 142, 184), (196, 222, 240), (92, 122, 164), (238, 248, 255), FROST)}[kind]
    q.shadow(ring, 2, 5, 3, 0.55)
    q.rim(ring, 2.0)
    t = np.clip((yy - 12) / (n * 0.62), 0, 1)[..., None]
    q.lay(np.array(sky[0], np.float32) * (1 - t) + np.array(sky[1], np.float32) * t, hole)
    sun = {"Woods": (c + 30, 78, 17), "Steppe": (c - 26, 92, 25), "Stones": (c + 34, 60, 13)}[kind]
    q.glow(q.poly(ring_pts(sun[0], sun[1], sun[2], 20)) * hole, (255, 236, 180), 11, 0.8, over=True)
    q.lay((255, 246, 206), q.poly(ring_pts(sun[0], sun[1], sun[2], 20)) * hole)
    rng = np.random.default_rng({"Woods": 5, "Steppe": 7, "Stones": 11}[kind])
    Y = n * 0.60

    def ridge(y, amp, col, seed, step=11):
        r_ = np.random.default_rng(seed)
        pts, x = [(0, n)], 0.0
        while x < n:
            yy_ = y - r_.uniform(0, amp)
            pts += [(x, yy_), (x + step, yy_)]           # in steps, as the land's own blocks are
            x += step
        q.lay(col, q.poly(pts + [(n, n)]) * hole)

    ridge(Y - 8, 22, far, 3, 15)
    ridge(Y + 4, 12, tuple((a + b) // 2 for a, b in zip(far, mid)), 4)
    ground = q.poly([(0, Y + 6), (n, Y + 6), (n, n), (0, n)]) * hole
    g = np.clip((yy - Y) / (n * 0.40), 0, 1)[..., None]
    q.lay((np.array(mid, np.float32) * (1 - g) + np.array(near, np.float32) * g) * (1 + 0.10 * noise2(n * S, n * S, 5 * S, 9, 0.4)[..., None]), ground)
    q.lay(road, q.poly([(c - 4, Y + 6), (c + 7, Y + 6), (c + 14, Y + 26), (c - 2, Y + 44), (c + 40, n), (c - 54, n), (c - 30, Y + 44), (c - 10, Y + 24)]) * hole)
    q.lay(tuple(int(v * 0.8) for v in road), q.poly([(c + 7, Y + 6), (c + 14, Y + 26), (c - 2, Y + 44), (c + 40, n), (c + 26, n), (c - 10, Y + 44), (c + 8, Y + 26)]) * hole * 0.7)

    def block_tree(x, y, h, lit_, dk, trunk):
        q.lay(trunk, q.poly([(x - h * 0.05, y - h * 0.3), (x + h * 0.05, y - h * 0.3), (x + h * 0.05, y), (x - h * 0.05, y)]) * hole)
        for j, (wd, yo) in enumerate(((0.30, 0.28), (0.24, 0.50), (0.17, 0.70), (0.09, 0.86))):
            a = [(x - h * wd, y - h * yo), (x + h * wd, y - h * yo), (x + h * wd, y - h * (yo + 0.2)), (x - h * wd, y - h * (yo + 0.2))]
            m = q.poly(a) * hole
            q.lay((8, 10, 12), np.clip(cv2.dilate(m, np.ones((3, 3))), 0, 1) * 0.5)
            q.lay(dk, m)
            q.lay(lit_, q.poly([a[0], (x + h * wd * 0.2, y - h * yo), (x + h * wd * 0.2, y - h * (yo + 0.2)), a[3]]) * hole)
            q.lay(tuple(min(255, v + 34) for v in lit_), q.poly([(x - h * wd, y - h * (yo + 0.2)), (x + h * wd * 0.2, y - h * (yo + 0.2)), (x + h * wd * 0.2, y - h * (yo + 0.16)), (x - h * wd, y - h * (yo + 0.16))]) * hole)

    if kind == "Woods":
        for x, y, h in ((26, Y + 14, 62), (58, Y + 8, 50), (150, Y + 6, 48), (182, Y + 14, 66), (40, Y + 40, 88), (176, Y + 46, 96), (14, Y + 66, 104)):
            block_tree(x * n / 210, y, h, (66, 158, 92), (24, 92, 62), (84, 54, 34))
    elif kind == "Steppe":
        for i in range(64):
            x, y = rng.uniform(8, n - 8), rng.uniform(Y + 8, n - 14)
            if abs(x - c) < 16 + (y - Y) * 0.5:
                continue
            h = 7 + (y - Y) * 0.20
            q.lay((112, 66, 22), q.poly([(x - 3, y), (x - 6, y - h), (x, y - h * 0.5), (x + 2, y - h * 1.2), (x + 4, y - h * 0.4), (x + 8, y - h * 0.9), (x + 4, y)]) * hole)
            q.lay((255, 210, 104), q.poly([(x - 1, y), (x - 4, y - h * 0.9), (x + 1, y - h * 0.5), (x + 2, y - h), (x + 3, y)]) * hole)
        for x, h in ((44, 46), (168, 60)):               # a lone flat tree a side
            y = Y + 16 + (h - 46)
            q.lay((70, 40, 24), q.poly([(x - 3, y), (x + 3, y), (x + 5, y - h * 0.7), (x - 2, y - h * 0.7)]) * hole)
            for wd, yo, col in ((28, 0.66, (112, 88, 30)), (20, 0.84, (158, 126, 44))):
                q.lay((26, 16, 8), q.poly([(x - wd - 1.5, y - h * yo + 1.5), (x + wd + 1.5, y - h * yo + 1.5), (x + wd + 1.5, y - h * yo - 9.5), (x - wd - 1.5, y - h * yo - 9.5)]) * hole)
                q.lay(col, q.poly([(x - wd, y - h * yo), (x + wd, y - h * yo), (x + wd, y - h * yo - 8), (x - wd, y - h * yo - 8)]) * hole)
                q.lay(tuple(min(255, v + 50) for v in col), q.poly([(x - wd, y - h * yo - 5), (x + wd * 0.4, y - h * yo - 5), (x + wd * 0.4, y - h * yo - 8), (x - wd, y - h * yo - 8)]) * hole)
    else:
        for x, y, w, h in ((30, Y + 12, 15, 50), (62, Y + 4, 11, 36), (150, Y + 4, 12, 40), (180, Y + 14, 17, 62), (46, Y + 44, 24, 84), (168, Y + 50, 26, 92)):
            x = x * n / 210
            q.lay((14, 20, 40), q.poly([(x - w / 2 - 1.6, y + 1), (x + w / 2 + 1.6, y + 1), (x + w / 2 + 1.6, y - h - 1.6), (x - w / 2 - 1.6, y - h - 1.6)]) * hole)
            q.lay((92, 108, 142), q.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)]) * hole)
            q.lay((150, 168, 196), q.poly([(x - w / 2, y), (x - w * 0.1, y), (x - w * 0.1, y - h), (x - w / 2, y - h)]) * hole)
            q.lay((244, 250, 255), q.poly([(x - w / 2 - 1, y - h + 7), (x + w * 0.1, y - h + 9), (x + w / 2 + 1, y - h + 5), (x + w / 2 + 1, y - h - 1), (x - w / 2 - 1, y - h - 1)]) * hole)
        for i in range(70):
            x, y, r = rng.uniform(10, n - 10), rng.uniform(14, n - 14), rng.uniform(0.8, 2.0)
            q.lay((255, 255, 255), q.poly([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]) * hole * 0.85)
    shade = np.clip(hole - cv2.warpAffine(hole, np.float32([[1, 0, 4 * S], [0, 1, 6 * S]]), (n * S, n * S)), 0, 1)
    q.lay((6, 6, 16), cv2.GaussianBlur(shade, (0, 0), 2 * S) * hole * 0.6)
    rm = np.clip(ring - hole, 0, 1)
    q.lay((6, 5, 10), np.clip(cv2.dilate(rm, np.ones((5, 5))), 0, 1) * ring)
    q.lay(*hewn((n, n), rm, stone, 8, 3.0, 0.12, 0.92, 16, 0.12, 0.14, 0.30, 0.5))
    return q.done()


CRESTS = {"Victory": ("Victory", ROYAL), "Defeat": ("Defeat", WINE), "CarriedBack": ("Carried back", WINE), "TheRoadEndsHere": ("The road ends here", WINE), "Level": (None, PLUMS), "RoadIsYours": ("The road is yours", ROYAL), "CarriedHome": ("Carried home", WINE),
          "YourBand": ("Your band", ROYAL), "TheWakingWood": ("The Waking Wood", PINE), "TheGoldenReach": ("The Golden Reach", OCHRE), "TheStandingCold": ("The Standing Cold", FROST)}


@kept
def crest(key):
    """A moment's heading: its emblem, and before that its word in gold on a ribbon. In the middle of a fight's stands the die: gold after a victory, broken after
    a defeat; a level's own number is written on the stone by the screen."""
    text, ramp = CRESTS[key]
    q = Image.new("RGBA", (CREST_W * S, CREST_H * S), (0, 0, 0, 0))
    c = CREST_W * S // 2
    lands = {"TheWakingWood": "Woods", "TheGoldenReach": "Steppe", "TheStandingCold": "Stones"}
    if key in lands or key == "YourBand":
        im = scene(lands[key]) if key in lands else emblem("Band", 224)
        q.alpha_composite(im, (c - im.width // 2, 4 * S if key in lands else 0))
    else:
        kind = {"Victory": "Victory", "RoadIsYours": "Won", "Level": "Level", "CarriedHome": "Home", "CarriedBack": "Defeat", "TheRoadEndsHere": "Defeat"}.get(key, key)
        im = emblem(kind)
        q.alpha_composite(im, (c - im.width // 2, -6 * S if -6 >= 0 else 0))
        d = lying({"Victory": "Best", "Won": "Best", "Level": "Ours", "Defeat": "Worst", "Home": "Worst"}[kind], 124)
        y = 74 * S
        q.alpha_composite(d, (c - d.width // 2, y))
        if kind in ("Defeat", "Home"):
            k = cracks(124)
            q.alpha_composite(k, (c - k.width // 2, y))
        elif kind != "Level":
            with_number(q, "20", "Best", CREST_W / 2, 74 + 62)
    if text:
        im = scroll(text, ramp, 62 if len(text) < 14 else 50, torn=ramp is WINE, metal=P.GOLD if ramp is not WINE else P.BONE)
        q.alpha_composite(im, (0, CREST_H * S - im.height))
    else:
        im = scroll("Level", ramp, 58)
        q.alpha_composite(im, (0, CREST_H * S - im.height))
    return q


# --------------------------------------------------------------------------------------------------------------- into the kit
VEILS = {"Gold": ((7, 9, 26), (255, 196, 92)), "Wine": ((30, 3, 10), (255, 104, 72)), "Night": ((5, 9, 20), (206, 226, 255))}
VEIL_W, VEIL_H, VEIL_AT = 240, 135, (0.135, 0.435)


@kept
def veil(kind, stage, stages=3):
    """What a great moment puts over the world: its corners darker, and across its upper third a band in the moment's own dark with a thread of light along each
    edge. It opens from its middle line in three steps. Stretched over the whole screen: nothing in it is finer than a soft line."""
    dark, lit = (np.array(c, np.float32) for c in VEILS[kind])
    w, h = VEIL_W * S, VEIL_H * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    k = (stage + 1) / stages
    y0, y1 = VEIL_AT
    mid, half = (y0 + y1) / 2, (y1 - y0) / 2 * (0.10 + 0.90 * ease_out((stage) / max(1, stages - 1), 2))
    ends = np.clip((0.5 - np.abs(u - 0.5)) / 0.42, 0, 1)                    # it thins toward the sides
    ends = ends * ends * (3 - 2 * ends)
    d = np.abs(v - mid) / half
    band = np.clip((1.0 - d) / 0.05, 0, 1) * (0.34 + 0.48 * ends) * (0.88 + 0.12 * np.clip(1 - d, 0, 1))
    r = np.sqrt(((u - 0.5) / 0.62) ** 2 + ((v - 0.52) / 0.66) ** 2)
    corner = np.clip((r - 0.62) / 0.55, 0, 1) ** 1.4 * 0.72 * k
    a = np.maximum(band, corner)
    warm = np.exp(-((u - 0.5) / 0.32) ** 2) * np.exp(-((v - mid) / (half * 0.9)) ** 2) * band
    c = dark[None, None] * (1 - 0.34 * warm[..., None]) + lit[None, None] * 0.34 * warm[..., None]
    line = np.exp(-((v - (mid - half)) * 270 / 0.75) ** 2) + np.exp(-((v - (mid + half)) * 270 / 0.75) ** 2)
    line = np.clip(line, 0, 1) * np.clip(ends * 1.2, 0, 1) ** 1.6
    haze = (np.exp(-((v - (mid - half)) * 270 / 5) ** 2) + np.exp(-((v - (mid + half)) * 270 / 5) ** 2)) * ends * 0.28
    for m, col in ((np.clip(haze, 0, 1), lit), (line * 0.95, lit * 0.75 + 255 * 0.25)):
        a2 = a * (1 - m) + m
        c = (c * (a * (1 - m))[..., None] + col[None, None] * m[..., None]) / np.maximum(a2, 1e-3)[..., None]
        a = a2
    return Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).round().astype(np.uint8), "RGBA")


RAYS = {"Gold": ((255, 252, 224), (255, 206, 92), (244, 132, 34)), "Plum": ((252, 236, 255), (212, 144, 255), (124, 62, 226)), "Pale": ((255, 255, 255), (190, 224, 255), (84, 140, 220)), "Blood": ((255, 214, 132), (240, 50, 28), (112, 6, 20))}


@kept
def rays(kind, frames=24, size=320, n=12):
    """A wheel of light that turns by one spoke in its frames: broad blades with a cut edge, a thin one between each two, white at the hub and gone at the rim."""
    hot, mid, low = (np.array(c, np.float32) for c in RAYS[kind])
    k = 2
    yy, xx = np.mgrid[0:size * k, 0:size * k].astype(np.float32)
    c0 = size * k / 2 - 0.5
    r, th = np.hypot(xx - c0, yy - c0) / (size * k / 2), np.degrees(np.arctan2(yy - c0, xx - c0))
    out, pitch = [], 360.0 / n
    for f in range(frames):
        t = f / frames
        a, c = np.zeros_like(r), np.zeros(r.shape + (3,), np.float32) + mid
        for i in range(n):
            for wide, ln, off, amp in ((7.6, 0.98, 0.0, 0.62), (2.3, 0.78, 0.5, 0.42)):
                at_ = (i + off + t) * pitch
                d = np.abs((th - at_ + 180) % 360 - 180)
                rr = np.radians(d) * r * size * k / 2                            # how far from the blade's middle, px
                half = np.radians(wide) * r * size * k / 2
                m = np.clip(half - rr + 0.5, 0, 1)
                long_ = ln * (1 + 0.05 * math.sin(2 * math.pi * (t + 0.31 * i)))
                fade = np.clip((long_ - r) / 0.46, 0, 1) ** 1.15
                core = np.clip(half * 0.42 - rr + 0.5, 0, 1)
                q = m * fade * amp * (1 + 0.45 * core)
                q = np.clip(q, 0, 1)
                col = hot * np.clip(1 - r * 1.5, 0, 1)[..., None] + mid * np.clip(np.minimum(r * 1.5, 2 - r * 1.7), 0, 1)[..., None] + low * np.clip(r * 1.7 - 1, 0, 1)[..., None]
                a2 = 1 - (1 - a) * (1 - q)
                c = (c * (a * (1 - q))[..., None] + col * q[..., None]) / np.maximum(a2, 1e-3)[..., None]
                a = a2
        glow = np.exp(-(r / 0.42) ** 2) * 0.62 * np.clip((1 - r) * 6, 0, 1)
        a2 = 1 - (1 - a) * (1 - glow)
        c = (c * (a * (1 - glow))[..., None] + (hot * 0.4 + mid * 0.6) * glow[..., None]) / np.maximum(a2, 1e-3)[..., None]
        im = Image.fromarray(np.dstack([c.clip(0, 255), a2 * 255]).round().astype(np.uint8), "RGBA")
        out.append(im.resize((size, size), Image.LANCZOS))
    return out


@kept
def motes(kind, frames=16, w=240, h=320, n=22):
    """What drifts beside a great moment: sparks of gold that rise and turn, or grey flakes with a last ember among them that fall."""
    ash = kind == "Ash"
    rng = np.random.default_rng(12 if ash else 7)
    ps = [(rng.uniform(16, w - 16), rng.uniform(0, 1), rng.uniform(4, 10) if not ash else rng.uniform(3.4, 7.5), rng.uniform(0, 6.28), rng.uniform(70, 170), rng.random()) for _ in range(n)]
    ps = [(x, i / n + 0.02 * p, s, a, d, q) for i, (x, p, s, a, d, q) in enumerate(ps)]
    out = []
    for f in range(frames):
        L = Light(w, h)
        for x, ph, s, a, dist, q in ps:
            t = (f / frames + ph) % 1.0
            y0 = h - 14 - q * (h - dist - 28) if not ash else 14 + q * (h - dist - 28)
            y = y0 - dist * t if not ash else y0 + dist * t
            xx = x + 9 * math.sin(a + 2 * math.pi * t)
            k = math.sin(math.pi * t) ** 0.7
            if k < 0.12:
                continue
            turn = math.degrees(a) + 180 * t
            if ash:
                ra, col = math.radians(turn), DUSK if q > 0.24 else EMBER
                pts = [(xx + s * k * math.cos(ra + math.pi / 2 * j) * (1.0 if j % 2 else 0.62), y + s * k * math.sin(ra + math.pi / 2 * j) * (1.0 if j % 2 else 0.62)) for j in range(4)]
                L.lay(pts, col[3 if q > 0.24 else 4])
                L.lay([pts[0], pts[1], ((pts[1][0] + pts[3][0]) / 2, (pts[1][1] + pts[3][1]) / 2)], col[5 if q > 0.24 else 6])
            elif s > 7.4:
                L.star(xx, y, s * 1.35 * k, HOTGOLD)
            else:
                L.gem(xx, y, s * 0.72 * k, HOTGOLD)
        out.append(L.done(1.3, (24, 18, 30) if ash else (96, 36, 8), None if ash else (255, 170, 60), 0.55, 4.0, 1.0))
    return out


# ------------------------------------------------------------------------------------------------------- the cards of the pages
FIG = 180                                               # units: a card's figure (its file is twice that; it is shown larger)


BASES = ("AimedShot", "ArrowRain", "Bastion", "BlackHole", "Bulwark", "Circle", "Cleave", "EarthArmor", "Execute", "Explosion", "Fireball", "FrostBolt", "HeavyBlow", "HoldTheLine", "Inferno", "LavaWave",
         "Mend", "PiercingShot", "PinningShot", "Quarry", "Rally", "Revival", "Sanctuary", "Shatter", "ShieldBash", "Skyfall", "Slam", "Smite", "Sunder", "Taunt", "Ward")      # what evolves


TONES = {"Fireball": "fire", "Explosion": "fire", "Inferno": "fire", "LavaWave": "fire", "FrostBolt": "ice", "BlackHole": "arcane", "EarthArmor": "earth", "Slam": "earth", "Taunt": "gold", "Rally": "gold",
         "Revival": "gold", "Execute": "blood", "Mend": "nature", "Smite": "light", "Circle": "light", "Sanctuary": "light", "Ward": "mana", "Skyfall": "storm", "AimedShot": "nature", "PinningShot": "nature",
         "ArrowRain": "nature", "Quarry": "nature", "PiercingShot": "nature"}                                      # (the others: steel)


def _keep(self, **kw):
    """In place of a painting's finish: the painting itself, so that its figure can be cut out."""
    raise Painted(self, kw)


class Painted(Exception):
    def __init__(self, paint, kw):
        self.paint, self.kw = paint, kw


def cut(p, kw, px=FIG, wide=0.96):
    """A painting's figure on nothing: its rim, a breath of its own light round it; as large as its place allows."""
    edge = kw.get("edge", 0.022)
    solid = (np.clip(p.a, 0, 1) > 0.5).astype(np.float32)
    n, _l, st, _c = cv2.connectedComponentsWithStats((solid > 0).astype(np.uint8))
    big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.004 * N * N]          # (a spark at the sheet's edge does not make the figure small)
    if not big:
        big = list(range(1, n))
    x0, y0 = min(st[i, 0] for i in big), min(st[i, 1] for i in big)
    x1, y1 = max(st[i, 0] + st[i, 2] for i in big), max(st[i, 1] + st[i, 3] for i in big)
    out = np.asarray(p.finish(edge=edge, edge_col=(10, 6, 12), wob=0.0, shadow=None, bloom=kw.get("bloom", 0.4), tex=kw.get("tex", 0.04)).convert("RGB")).astype(np.float32)
    w = edge * N
    al = np.maximum(solid, 1 - np.clip((B.dout(solid) - (w - 1.2)) / 2.4, 0, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for near, d in ((x0 <= 2, xx), (y0 <= 2, yy), (x1 >= N - 2, N - 1 - xx), (y1 >= N - 2, N - 1 - yy)):       # what ran out of its picture runs out into the light
        if near:
            t = np.clip((d - 3) / (0.13 * N), 0, 1)
            al = al * t * t * (3 - 2 * t)
    k = min(1.55, wide * (N - 4 * w) / max(x1 - x0, y1 - y0))                          # how much larger it may be shown than it was painted
    top = y0 <= 2                                       # one that runs out of its picture upward does not stand out of its window: it begins under the window's upper edge
    if top:
        k = min(k, 0.84 * N / max(1, y1 - y0))
    side = N / k
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 if not top else side / 2 - 0.13 * side
    M = np.float32([[px * S / side, 0, px * S / 2 - cx * px * S / side], [0, px * S / side, px * S / 2 - cy * px * S / side]])
    pre = np.dstack([out * al[..., None], al * 255])
    if px * S / side < 1:
        pre = cv2.GaussianBlur(pre, (0, 0), 0.42 * side / (px * S))
    q = cv2.warpAffine(pre, M, (px * S, px * S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    a = np.clip(q[..., 3], 0, 255)
    rgb = np.where(a[..., None] > 1, q[..., :3] / np.maximum(a[..., None] / 255, 1e-3), 0)
    return Image.fromarray(np.dstack([rgb.clip(0, 255), a]).round().astype(np.uint8), "RGBA")


@kept
def figure(kind, what, code, px=FIG):
    """The figure of a painting alone. kind: "row" (forms5's pictures.json, what: its row) or "icon" (a skill's own painting, what: its name). code: what paints it, so
    that a painting bettered is cut anew."""
    import forms5
    old = B.Paint.finish
    dots_ = forms5.dots
    try:
        if kind == "icon":
            import kit3                                 # (it brings every painter's icons)
            B.Paint.finish = _keep
            P.ICONS[what]()
        else:
            import json
            d = json.loads(what)
            w = forms5.row(d)
            seen = [0]
            B.Paint.finish = _keep
            forms5.dots = lambda p_, *a, **k: None if len(a) and isinstance(a[0], list) and len(a[0]) <= 5 and (a[-1] if a else 0) == w["seed"] + 500 else dots_(p_, *a, **k)
            forms5.picture(d)
    except Painted as e:
        B.Paint.finish = old
        return cut(e.paint, e.kw, px)
    finally:
        B.Paint.finish, forms5.dots = old, dots_
    raise ValueError("no painting: " + what)


def figures(only=()):
    """name: figure, for every picture of the pages: the cards, the forms, the powers, and the spells they come from."""
    import json
    import forms5
    import kit3
    o = {}
    for d in forms5.rows():
        o["Art_" + d["key"]] = lambda d=d: figure("row", json.dumps({k: v for k, v in d.items() if k not in ("name", "text", "cls", "of", "kind")}, sort_keys=True), hashed(forms5.code_for(d)))
    src = "".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f)).read() for f in ("brush3.py", "paint3.py", "paint4.py"))
    for name in BASES:
        o["Art_" + name] = lambda name=name: figure("icon", kit3.SKILLS[name], hashed(src))
    return {n: f for n, f in o.items() if not only or n.startswith(tuple(only))}


def mats():
    """The ground each figure stands before: Art_<key> on Mat_<tone>."""
    import forms5
    o = {d["key"]: "Mat_" + (d.get("ground") or d["ramp"]).capitalize() for d in forms5.rows()}
    o.update({b: "Mat_" + TONES.get(b, "steel").capitalize() for b in BASES})
    return o


def hashed(text):
    import hashlib
    return hashlib.sha1(text.encode()).hexdigest()[:16]


COPPER = [(28, 10, 8), (70, 28, 16), (122, 54, 26), (174, 88, 42), (218, 134, 72), (246, 188, 126), (255, 236, 206)]
SILVER = [(16, 20, 32), (44, 52, 72), (84, 96, 122), (128, 144, 172), (176, 192, 214), (218, 230, 244), (255, 255, 255)]
RARE = [(30, 10, 54), (84, 26, 110), (170, 60, 150), (244, 120, 130), (255, 184, 104), (255, 230, 150), (255, 255, 236)]
METALS = {"Copper": COPPER, "Silver": SILVER, "Gold": GOLD, "Rare": RARE}
# a class's own cloth, and the dark its cards are cut from (top, foot)
BANDS = {"Tank": (ROYAL, (24, 36, 66), (9, 13, 28)), "Warrior": (WINE, (56, 24, 30), (22, 9, 14)), "Mage": (PLUMS, (42, 28, 74), (15, 10, 30)), "Healer": (OCHRE, (60, 42, 26), (22, 15, 12)),
         "Ranger": (PINE, (24, 50, 40), (8, 20, 18)), "Skald": (P.TEAL, (20, 52, 58), (7, 20, 26)), "Band": (FROST, (32, 44, 66), (11, 16, 28))}
BOARD, BOARD_EDGE, BOARD_PAD = 124, 52, 10


def eight(x0, y0, x1, y1, c):
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


@kept
def board(cls, metal):
    """A card: a band of metal that says how far it has come, a band of enamel in the class's own colour, a slab of dark in it; corners of chiselled metal with a stone.
    A 9-slice: along its sides nothing changes."""
    ramp, top, foot = BANDS[cls]
    met = METALS[metal]
    n, p = BOARD + 2 * BOARD_PAD, BOARD_PAD
    q = Sheet(n, n)
    e = lambda i, c: q.poly(eight(p + i, p + i, n - p - i, n - p - i, c))
    outer = e(0, 13)
    q.shadow(outer, 2, 5, 4, 0.6)
    q.lay((7, 5, 11), outer)
    ring = np.clip(e(2.2, 12) - e(9.6, 9), 0, 1)
    q.lay(*hewn((n, n), ring, met, 3, 3.4, 0.10, 0.98, 0, 0.05, 0.0, 0.26, 0.42))
    band = np.clip(e(11.2, 8.4) - e(18.4, 6), 0, 1)
    q.lay(*hewn((n, n), band, ramp, 5, 3.4, 0.24, 0.94, 0, 0.03, 0.0, 0.20, 0.34))
    q.lay(*hewn((n, n), np.clip(e(20.0, 5.6) - e(21.8, 5), 0, 1), met, 5, 1.0, 0.30, 0.90, 0, 0.02, 0.0, 0.20, 0.30))
    yy = np.mgrid[0:n * S, 0:n * S][0].astype(np.float32) / S
    t = np.clip((yy - p - BOARD_EDGE) / (BOARD - 2 * BOARD_EDGE), 0, 1)[..., None]
    body = e(23, 4.4)
    q.lay(np.array(top, np.float32) * (1 - t) + np.array(foot, np.float32) * t, body)
    # what runs along the sides is the same everywhere, so that it can be drawn out
    a, b = (p + BOARD_EDGE) * S, (n - p - BOARD_EDGE) * S
    for arr in (q.c, q.a):
        arr[:, a:b] = arr[:, a:b].mean(1, keepdims=True)
        side = arr[a:b].mean(0, keepdims=True)
        keep_ = np.zeros(arr.shape[1], bool)
        keep_[(p + 23) * S:(n - p - 23) * S] = True
        arr[a:b][:, ~keep_] = side[:, ~keep_]
    # the corners
    pl = [(-3, 9), (9, -3), (47, -3), (50, 4), (43, 13), (31, 16), (25, 25), (16, 31), (13, 43), (4, 50), (-3, 47)]
    for sx in (0, 1):
        for sy in (0, 1):
            f = lambda pts: [((p + x) if not sx else (n - p - x), (p + y) if not sy else (n - p - y)) for x, y in pts]
            m = q.poly(f(pl))
            q.shadow(m, 1, 2, 1.4, 0.5)
            q.rim(m, 1.7)
            q.lay(*hewn((n, n), m, met, 11 + sx + 2 * sy, 3.2, 0.14, 0.98, 13, 0.10, 0.16, 0.22, 0.42))
            for sc, col in ((9.6, (8, 5, 12)), (7.8, None)):
                g = q.poly(f([(16 - sc, 16), (16, 16 - sc), (16 + sc, 16), (16, 16 + sc)]))
                q.lay(col, g) if col else q.lay(*hewn((n, n), g, ramp, 4, 6.0, 0.42, 1.0, 0, 0.0, 0.0, 0.3, 0.62))
            q.lay((255, 255, 255), q.poly([((p + 13) if not sx else (n - p - 17), (p + 13) if not sy else (n - p - 17)) and (x + ((p + 14) if not sx else (n - p - 18)), y + ((p + 13) if not sy else (n - p - 17))) for x, y in ((0, 1.6), (1.6, 0), (3.2, 1.6), (1.6, 3.2))]) * 0.9)
    return q.done(p)


def nine(im, w, h, b):
    """A 9-slice drawn w by h (units), its border b."""
    b, w, h = b * S, w * S, h * S
    o = Image.new("RGBA", (w, h))
    sx, sy, dx, dy = (0, b, im.width - b, im.width), (0, b, im.height - b, im.height), (0, b, w - b, w), (0, b, h - b, h)
    for r in range(3):
        for c in range(3):
            o.paste(im.crop((sx[c], sy[r], sx[c + 1], sy[r + 1])).resize((dx[c + 1] - dx[c], dy[r + 1] - dy[r]), Image.BILINEAR), (dx[c], dy[r]))
    return o


CARD_WIDE = 476                                         # (tools/hud_ui.py BIG_W)


def board_parts(cls, metal):
    """The same as a card needs it: its head, a piece of its middle to be drawn out downward, its foot, each as wide as the card. (The screen can change a picture while
    it plays, not a 9-slice; and which frame a card has is known only then.)"""
    e = BOARD_EDGE + BOARD_PAD
    im = nine(board(cls, metal), CARD_WIDE + 2 * BOARD_PAD, BOARD + 2 * BOARD_PAD, e)
    return im.crop((0, 0, im.width, e * S)), im.crop((0, e * S, im.width, im.height - e * S)), im.crop((0, im.height - e * S, im.width, im.height))


SASH_W, SASH_H = 504, 74


@kept
def sash(cls, wide=SASH_W):
    """The cloth a card's name is on: laid round the card, its ends folded back behind it."""
    ramp = BANDS[cls][0]
    SASH_W = wide
    q = Sheet(SASH_W, SASH_H + 8)
    dark = [tuple(int(v * 0.42) for v in c) for c in ramp]
    for x, sx in ((14, -1), (SASH_W - 14, 1)):
        m = q.poly([(x, 58), (x + sx * 13, 58), (x, 72)])
        q.rim(m, 1.4)
        q.lay(dark[3], m)
    m = q.poly([(1, 4), (SASH_W - 1, 4), (SASH_W - 1, 60), (1, 60)])
    q.shadow(m, 0, 4, 3, 0.55)
    cloth(q, 2, SASH_W - 2, 4, 60, ramp, 2, 5, True)
    yy, xx = np.mgrid[0:(SASH_H + 8) * S, 0:SASH_W * S].astype(np.float32) / S
    shade = np.clip(1 - np.minimum(xx - 2, SASH_W - 2 - xx) / 26, 0, 1) ** 1.5 * m * 0.6
    q.lay((8, 5, 14), shade)
    return q.done()


@kept
def flag(kind, w=104, h=44):
    """A small pennant over a card's edge: new, a step further, a pair."""
    ramp = {"New": PINE, "Step": OCHRE, "Pair": PLUMS}[kind]
    q = Sheet(w, h)
    m = q.poly([(4, 3), (w - 4, 3), (w - 4, h - 5), (w - 16, h - 13), (16, h - 13), (4, h - 5)])
    q.shadow(m, 1, 3, 2, 0.6)
    q.rim(m, 1.8)
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    v = 0.60 + 0.07 * np.cos(xx / w * 12) - 0.25 * (yy / h) - 0.05 * (np.mod((xx + yy) * 0.75, 2.0) < 1.0)
    q.lay(B.ramp(np.clip(v, 0, 1), ramp) * 255, m)
    q.lay(B.ramp(np.clip(v + 0.2, 0, 1), P.GOLD) * 255, m * np.clip((yy - 5.2) * S + 0.5, 0, 1) * np.clip((8.0 - yy) * S + 0.5, 0, 1))
    return q.done()


@kept
def step(state, n=34):
    """How far a card has come: a stone in a setting for each step. Has: it is his; Now: this card would set it; None: still to come."""
    q = Sheet(n, n)
    c = n / 2
    dia = lambda r, dy=0: q.poly([(c - r, c + dy), (c, c - r + dy), (c + r, c + dy), (c, c + r + dy)])
    if state == "Now":
        q.glow(dia(13), (255, 196, 84), 3.0, 0.8)
    q.rim(dia(13.2), 1.2)
    q.lay(*hewn((n, n), dia(13.2), GOLD if state != "None" else IRON, 3, 2.4, 0.16, 0.95, 0, 0.04, 0.0, 0.3, 0.42))
    q.lay((8, 5, 12), dia(9.6))
    if state != "None":
        q.lay(*hewn((n, n), dia(8.2), HOTGOLD if state == "Now" else AMBERS, 4, 6.4, 0.42, 1.0, 0, 0.0, 0.0, 0.25, 0.62))
        q.lay((255, 255, 255), q.poly([(c - 3.4, c - 2.2), (c - 1.2, c - 4.6), (c - 0.2, c - 3.4), (c - 2.4, c - 1.2)]) * 0.9)
    else:
        q.lay((26, 28, 40), dia(7.6))
    return q.done()


AMBERS = [(40, 14, 4), (104, 40, 8), (172, 76, 12), (228, 122, 26), (252, 172, 64), (255, 220, 140), (255, 250, 226)]
SIGHT_W, SIGHT_H = 430, 286                             # a card's window


@kept
def ground(tone):
    """What a figure stands before in a card's window: the painting's own hue, hewn, light breaking out from behind the figure; dark to the window's edge, and the window's
    sunk frame."""
    import forms5
    _ramp, (lo, hi), edge, glow = forms5.RAMPS[tone]
    g = np.clip(B.slab(lo, hi, seed=9, focus=(0.5, 0.5), cells=9, kind="burst", reach=0.92, rays=11, lift=1.25), 0, 1)
    W_, H_ = SIGHT_W * S, SIGHT_H * S
    k = W_ / N
    g = cv2.resize(g.astype(np.float32), (W_, W_), interpolation=cv2.INTER_CUBIC)[(W_ - H_) // 2:(W_ - H_) // 2 + H_] * 255
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    dx, dy = (xx - W_ / 2) / W_, (yy - H_ * 0.50) / H_
    r = np.sqrt((dx * 1.25) ** 2 + (dy * 1.05) ** 2)
    glow = np.asarray(glow, np.float32)
    th = np.arctan2(dy * H_, dx * W_)
    beam = np.clip(np.cos(th * 9 + 0.6) * 1.6 - 0.5, 0, 1) * np.clip(1 - r / 0.58, 0, 1) * np.clip(r / 0.10, 0, 1)
    light = np.exp(-(r / 0.26) ** 2) * 0.72 + beam * 0.26
    g = 255 - (255 - g) * (1 - light[..., None] * glow / 255.0)
    d = np.minimum(np.minimum(xx, W_ - 1 - xx), np.minimum(yy, H_ - 1 - yy)) / S
    dark = 1 - 0.80 * np.clip(1 - d / 34, 0, 1) ** 1.6
    dark *= 1 - 0.55 * np.clip(1 - yy / S / 22, 0, 1) ** 1.4                                                     # the window's upper edge throws its shadow in
    g = g * dark[..., None]
    q = Sheet(SIGHT_W, SIGHT_H)
    m = q.poly(eight(0, 0, SIGHT_W, SIGHT_H, 7))
    q.lay(g, m)
    for i, (col, a) in enumerate((((6, 4, 10), 1.0), ((6, 4, 10), 1.0), (tuple(int(v * 0.5 + 20) for v in glow), 0.55))):
        o_, n_ = q.poly(eight(i * 1.1, i * 1.1, SIGHT_W - i * 1.1, SIGHT_H - i * 1.1, 7 - i * 0.5)), q.poly(eight((i + 1) * 1.1, (i + 1) * 1.1, SIGHT_W - (i + 1) * 1.1, SIGHT_H - (i + 1) * 1.1, 6.5 - i * 0.5))
        q.lay(col, np.clip(o_ - n_, 0, 1) * a)
    return q.done()


@kept
def rift(stage, n=160):
    """Light that breaks out of a picture: cracks from its middle, longer and more of them with each stage, white in their heart."""
    rng = np.random.default_rng(23)
    L = Light(n, n)
    c = n / 2
    reach = (0.40, 0.72, 1.0)[stage]
    lines = []
    for i in range(9):
        a = 2 * math.pi * (i + rng.uniform(-0.22, 0.22)) / 9
        ln = rng.uniform(0.62, 0.98) * c * 0.94
        pts, x, y, b = [(c, c)], c, c, a
        for q in range(6):
            b = a + rng.uniform(-0.62, 0.62)
            x, y = x + math.cos(b) * ln / 6, y + math.sin(b) * ln / 6
            pts.append((x, y))
        side = None
        if i % 2 == 0:
            k = 3
            sx, sy = pts[k]
            sb = a + (0.9 if i % 4 else -0.9)
            side = [(sx, sy)]
            for q in range(3):
                sx, sy = sx + math.cos(sb + rng.uniform(-0.4, 0.4)) * ln * 0.14, sy + math.sin(sb + rng.uniform(-0.4, 0.4)) * ln * 0.14
                side.append((sx, sy))
        lines.append((i, pts, side))

    def thick(pts, w0, w1, upto):
        """A jagged line as a blade: broad at the middle of the picture, a point at its end."""
        m = max(2, int(round((len(pts) - 1) * upto)) + 1)
        pts = pts[:m]
        l_, r_ = [], []
        for j, (x, y) in enumerate(pts):
            p0, p1 = pts[max(0, j - 1)], pts[min(len(pts) - 1, j + 1)]
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            d = math.hypot(dx, dy) or 1
            w = w0 + (w1 - w0) * j / (len(pts) - 1)
            l_.append((x - dy / d * w, y + dx / d * w))
            r_.append((x + dy / d * w, y - dx / d * w))
        return l_ + r_[::-1]

    fat = (2.6, 3.8, 5.6)[stage]
    for tone, k in ((3, 1.0), (5, 0.62), (6, 0.30)):
        for i, pts, side in lines:
            if stage == 0 and i % 3:
                continue
            L.lay(thick(pts, fat * k, 0.3, reach), HOTGOLD[tone])
            if side and stage:
                L.lay(thick(side, fat * 0.6 * k, 0.2, 1.0 if stage == 2 else 0.6), HOTGOLD[tone])
    r = (5, 9, 17)[stage]
    L.sun(c, c, [(360 / 9 * i + 8, r * (1.0 if i % 2 else 0.7)) for i in range(9)], r * 0.42, HOTGOLD)
    return L.done(1.2, (120, 44, 6), (255, 176, 60), (0.8, 1.0, 1.3)[stage], 5.0 + 2 * stage)


@kept
def halo_edge(n=176, pad=46):
    """The light round the card that is raised: gold, strongest at its edge. A 9-slice laid under the card."""
    q = Sheet(n, n)
    m = q.poly(eight(pad, pad, n - pad, n - pad, 12))
    big = lambda u: cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * u * S + 1, 2 * u * S + 1)))
    q.glow(big(14), (255, 138, 30), 11, 0.80)
    q.glow(big(7), (255, 196, 84), 5, 0.90)
    r = max(1, 4 * S)
    fat = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    q.lay((255, 246, 206), cv2.GaussianBlur(fat, (0, 0), 1.2))
    a, b = (pad + 32) * S, (n - pad - 32) * S
    for arr in (q.c, q.a):
        arr[:, a:b] = arr[:, a:b].mean(1, keepdims=True)
        arr[a:b] = arr[a:b].mean(0, keepdims=True)
    return q.done(pad)


@kept
def dusk(w=240, h=135):
    """What a page puts over the world: a warm dark, lighter in the middle where the cards stand, near black in the corners."""
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32)
    u, v = xx / (w * S) - 0.5, yy / (h * S) - 0.48
    r = np.sqrt((u / 0.70) ** 2 + (v / 0.74) ** 2)
    a = 0.54 + 0.38 * np.clip((r - 0.25) / 0.65, 0, 1) ** 1.3
    t = np.clip(1 - r / 0.62, 0, 1)[..., None] ** 1.5
    c = np.array((13, 9, 18), np.float32) * (1 - t) + np.array((44, 26, 40), np.float32) * t
    return Image.fromarray(np.dstack([c, a * 255]).round().astype(np.uint8), "RGBA")


# ----------------------------------------------------------------------------------------------- whose turn it is, and what is aimed at
@kept
def pointer(frames=10, w=64, h=74):
    """What hangs over whoever has the turn: a broad arrow of gold that points down at them, bobbing, a gleam running over it. (The gem over whoever is aimed at is the world's.)"""
    out = []
    for f in range(frames):
        t = f / frames
        dy = 6 + 5.0 * math.sin(2 * math.pi * t)
        q = Sheet(w, h)
        c = w / 2
        P_ = lambda pts: [(c + x, y + dy) for x, y in pts]
        body = q.poly(P_([(-9, 2), (0, 7), (9, 2), (9, 21), (25, 21), (0, 53), (-25, 21), (-9, 21)]))
        q.glow(body, (255, 170, 50), 5.0, 0.75)
        q.rim(body, 2.6, (60, 22, 4))
        q.lay(*hewn((w, h), body, HOTGOLD, 5, 6.0, 0.22, 1.0, 0, 0.03, 0.0, 0.16, 0.44))
        g = -36 + 92 * t
        q.lay((255, 255, 255), q.poly(P_([(g - 5, -2), (g + 4, -2), (g - 14, 56), (g - 23, 56)])) * body * 0.5)
        out.append(q.done().resize((w, h), Image.LANCZOS))
    return out


TAB_WIDE, TAB_TALL = 330, 60


@kept
def tab(cls):
    """Whose skills these are: a cloth in the class's colour that stands up from the bar's left end, a ring for the face at its head, a point at its tail."""
    ramp = BANDS[cls][0]
    w, h = TAB_WIDE, TAB_TALL
    q = Sheet(w, h)
    m = q.poly([(20, 9), (w - 22, 9), (w - 4, 31), (w - 22, 53), (20, 53)])
    q.shadow(m, 0, 3, 3, 0.6)
    q.rim(m, 2.0)
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    u = (xx - 20) / (w - 24)
    v = 0.44 + 0.08 * np.cos(u * 19 + 1) - 0.16 * np.abs(yy - 31) / 22 + noise2(h * S, w * S, 3 * S, 4, 0.35) * 0.03 - 0.05 * (np.mod((xx + yy) * 0.75, 2.0) < 1.0) - 0.10 * u
    q.lay(B.ramp(np.clip(v, 0, 1), ramp) * 255, m)
    inner = q.poly([(20, 13), (w - 24, 13), (w - 9.5, 31), (w - 24, 49), (20, 49)])
    line = np.clip(inner - q.poly([(20, 15.4), (w - 25, 15.4), (w - 12.6, 31), (w - 25, 46.6), (20, 46.6)]), 0, 1)
    q.lay(B.ramp(np.clip(v + 0.30, 0, 1), P.GOLD) * 255, line)
    ring = q.poly(ring_pts(31, 31, 27, 28))
    q.shadow(ring, 1, 2, 2, 0.6)
    q.rim(ring, 1.8)
    hole = q.poly(ring_pts(31, 31, 21.5, 28))
    q.lay(*hewn((w, h), np.clip(ring - hole, 0, 1), GOLD, 5, 2.8, 0.14, 0.98, 9, 0.08, 0.14, 0.24, 0.42))
    q.lay((10, 8, 16), hole)
    return q.done()


@kept
def gain(w=22, h=10):
    """The end a mend would add to a member's bar: fresh green, a light along its head. A 9-slice."""
    yy = np.mgrid[0:h * S, 0:w * S][0].astype(np.float32) / (h * S)
    v = np.where(yy < 0.22, 0.86, 0.66 - 0.22 * yy)
    rgb = B.ramp(v, MINT) * 255
    return Image.fromarray(np.dstack([rgb, np.full(v.shape, 255.0)]).round().astype(np.uint8), "RGBA")


@kept
def bracket(w=168, h=64):
    """Round the mark of an enemy the raised move can hit: four gold corners."""
    q = Sheet(w, h)
    ms = []
    for sx in (0, 1):
        for sy in (0, 1):
            f = lambda pts: [(x if not sx else w - x, y if not sy else h - y) for x, y in pts]
            ms.append(q.poly(f([(4, 9), (9, 4), (34, 4), (28, 9.5), (13, 9.5), (9.5, 13), (9.5, 26), (4, 32)])))
    m = np.clip(sum(ms), 0, 1)
    q.glow(m, (255, 176, 60), 3.0, 0.8)
    q.rim(m, 1.6)
    q.lay(*hewn((w, h), m, HOTGOLD, 5, 2.4, 0.30, 1.0, 0, 0.04, 0.0, 0.2, 0.36))
    return q.done()


# -------------------------------------------------------------------------------------------- what a cell of the bar says of its move
@kept
def cell_evolved(n=96, pad=10):
    """Round the picture of a spell that has evolved: corners of its own metal, and a stone at its head."""
    q = Sheet(n, n)
    pl = [(-3, 7), (7, -3), (27, -3), (29, 1), (22, 6), (12, 8), (8, 12), (6, 22), (1, 29), (-3, 27)]
    for sx in (0, 1):
        for sy in (0, 1):
            f = lambda pts: [((pad + x) if not sx else (n - pad - x), (pad + y) if not sy else (n - pad - y)) for x, y in pts]
            m = q.poly(f(pl))
            q.shadow(m, 1, 2, 1.4, 0.5)
            q.rim(m, 1.6)
            q.lay(*hewn((n, n), m, RARE, 11 + sx + 2 * sy, 2.8, 0.20, 1.0, 11, 0.08, 0.14, 0.20, 0.42))
    c, y = n / 2, pad - 1
    for r, col in ((9.4, None), (7.0, 0)):
        d = q.poly([(c - r * 1.15, y), (c, y - r * 0.92), (c + r * 1.15, y), (c, y + r * 0.92)])
        if col is None:
            q.rim(d, 1.6)
            q.lay(*hewn((n, n), d, RARE, 5, 2.4, 0.2, 1.0, 0, 0.0, 0.0, 0.3, 0.42))
        else:
            q.lay(*hewn((n, n), d, LILAC, 6, 5.0, 0.42, 1.0, 0, 0.0, 0.0, 0.3, 0.62))
    q.lay((255, 255, 255), q.poly([(c - 4.4, y - 1.0), (c - 2.2, y - 3.6), (c - 0.8, y - 2.6), (c - 3.0, y)]) * 0.95)
    return q.done()


@kept
def cell_blaze(frames=12, n=112, side=76):
    """Round the Signature's cell once it is charged: tongues of gold light that run up its sides, a gleam that goes round."""
    out = []
    rng = np.random.default_rng(5)
    tongues = [(rng.uniform(0, 1), rng.uniform(8, 16), rng.uniform(0, 1), rng.uniform(5.5, 9)) for _ in range(26)]
    a0, a1 = (n - side) / 2, (n + side) / 2

    def edge(u):
        """A place on the cell's edge, u from 0 to 1 round it from the upper left, and which way is out."""
        u = u % 1 * 4
        k, t = int(u), u - int(u)
        return [((a0 + t * side, a0), (0, -1)), ((a1, a0 + t * side), (1, 0)), ((a1 - t * side, a1), (0, 1)), ((a0, a1 - t * side), (-1, 0))][k]

    for f in range(frames):
        t = f / frames
        L = Light(n, n)
        for u, ln, ph, w in tongues:
            (x, y), (ox, oy) = edge(u)
            k = 0.55 + 0.45 * math.sin(2 * math.pi * (t + ph))
            lx, ly = ox * 0.55, oy * 0.55 - 0.85                       # out, and up
            d = math.hypot(lx, ly)
            lx, ly = lx / d, ly / d
            px, py = -ly, lx
            for sk, tone in ((1.0, 2), (0.64, 4), (0.3, 6)):
                r = ln * k * (0.55 + 0.45 * sk)
                L.lay([(x - ox * 3 - px * w * sk / 2, y - oy * 3 - py * w * sk / 2), (x + lx * r * 0.5 - px * w * sk * 0.42, y + ly * r * 0.5 - py * w * sk * 0.42), (x + lx * r, y + ly * r),
                       (x + lx * r * 0.5 + px * w * sk * 0.42, y + ly * r * 0.5 + py * w * sk * 0.42), (x - ox * 3 + px * w * sk / 2, y - oy * 3 + py * w * sk / 2)], HOTGOLD[tone])
        for q in range(4):                                             # the edge itself
            p0, p1 = edge(q / 4 + 1e-6)[0], edge((q + 1) / 4 - 1e-6)[0]
            ox, oy = edge(q / 4 + 0.1)[1]
            L.lay([(p0[0] + ox * 1.6, p0[1] + oy * 1.6), (p1[0] + ox * 1.6, p1[1] + oy * 1.6), (p1[0] - ox * 1.6, p1[1] - oy * 1.6), (p0[0] - ox * 1.6, p0[1] - oy * 1.6)], HOTGOLD[5])
        for s_ in (0, 0.5):
            (x, y), _o = edge(t + s_)
            L.star(x, y, 13, HOTGOLD)
        L.cut([(a0 + 4, a0 + 4), (a1 - 4, a0 + 4), (a1 - 4, a1 - 4), (a0 + 4, a1 - 4)])
        out.append(L.done(1.3, (110, 40, 6), (255, 160, 50), 0.8, 5.0))
    return out


@kept
def cell_poor(n=76):
    """Over a move that cannot be paid: a drop of glass, all but empty; what is missing is written in it."""
    q = Sheet(n, n)
    c = n / 2
    pts = [(c + x * 22.5, 47 + y * 22.5) for x, y in [(math.sin(a) * (1.0 if math.cos(a) < 0.2 else 1.0 - 0.55 * (math.cos(a) - 0.2) ** 1.2), -math.cos(a) * (1.0 if math.cos(a) < 0 else 1.0 + 0.72 * math.cos(a) ** 2.2)) for a in [2 * math.pi * i / 40 for i in range(40)]]]
    m = q.poly(pts)
    q.glow(m, (40, 110, 230), 4.0, 0.5)
    q.rim(m, 2.6)
    q.lay((14, 26, 60), m)
    yy, xx = np.mgrid[0:n * S, 0:n * S].astype(np.float32) / S
    low = m * np.clip((yy - (58 + 1.6 * np.sin(xx * 0.32))) * S, 0, 1)
    import forms5
    q.lay(B.ramp(np.clip(0.44 + 0.22 * (yy - 58) / 12, 0, 1), forms5.MANA) * 255, low)
    r = max(1, int(2.6 * S))
    inner = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    q.lay(*hewn((n, n), np.clip(m - inner, 0, 1), forms5.MANA, 3, 2.2, 0.30, 1.0, 0, 0.0, 0.0, 0.3, 0.5))
    q.lay((235, 248, 255), q.poly([(c - 13, 44), (c - 10, 38), (c - 7.6, 39.5), (c - 10.4, 46), (c - 10.0, 52), (c - 12.6, 51)]) * 0.75)
    return q.done()


@kept
def cell_shut(n=76):
    """Over a move that is learnt later: a small lock of iron, its level under it."""
    q = Sheet(n, n)
    c = n / 2
    for r0, r1 in ((12.5, 7.2),):
        ring = np.clip(q.poly(ring_pts(c, 21, r0, 28)) - q.poly(ring_pts(c, 21, r1, 24)), 0, 1)
        legs = np.clip(q.poly([(c - r0, 21), (c - r1, 21), (c - r1, 32), (c - r0, 32)]) + q.poly([(c + r1, 21), (c + r0, 21), (c + r0, 32), (c + r1, 32)]), 0, 1)
        cutm = q.poly([(c - r0 - 3, 21.2), (c + r0 + 3, 21.2), (c + r0 + 3, 60), (c - r0 - 3, 60)])
        bow = np.clip(ring * (1 - cutm) + legs, 0, 1)
        q.rim(bow, 1.8)
        q.lay(*hewn((n, n), bow, STEELY, 3, 2.6, 0.14, 0.96, 0, 0.05, 0.0, 0.2, 0.42))
    body = q.poly(eight(c - 19, 27, c + 19, 51, 4))
    q.shadow(body, 1, 2.5, 1.6, 0.6)
    q.rim(body, 1.9)
    q.lay(*hewn((n, n), body, STEELY, 8, 3.4, 0.10, 0.86, 12, 0.10, 0.12, 0.34, 0.36))
    q.lay((8, 6, 12), np.clip(q.poly(ring_pts(c, 36.5, 3.6, 16)) + q.poly([(c - 1.6, 37), (c + 1.6, 37), (c + 2.8, 45), (c - 2.8, 45)]), 0, 1))
    return q.done()


STEELY = [(14, 15, 26), (38, 42, 60), (66, 74, 98), (98, 110, 138), (140, 154, 180), (190, 204, 224), (246, 250, 255)]


# ------------------------------------------------------------------------------------------------- what an enemy is about to do
@kept
def told_plate(w=196, h=64):
    """The mark of a told blow: iron that glows at its edges, a hearth in it."""
    q = Sheet(w, h)
    m = q.poly([(10, 4), (w - 10, 4), (w - 4, 11), (w - 4, h - 13), (w - 10, h - 7), (10, h - 7), (4, h - 13), (4, 11)])
    q.glow(m, (255, 84, 20), 4.0, 0.75)
    q.rim(m, 1.4)
    inner = q.poly([(13, 8.4), (w - 13, 8.4), (w - 8.4, 13), (w - 8.4, h - 15.4), (w - 13, h - 11.4), (13, h - 11.4), (8.4, h - 15.4), (8.4, 13)])
    q.lay(*hewn((w, h), np.clip(m - inner, 0, 1), EMBER, 7, 2.6, 0.26, 0.92, 0, 0.10, 0.0, 0.10, 0.36))
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    v = 0.05 + 0.20 * np.clip((yy - 8) / (h - 20), 0, 1) ** 1.6 + noise2(h * S, w * S, 7 * S, 3) * 0.03
    q.lay(B.ramp(np.clip(v, 0, 1), EMBER) * 255, inner)
    return q.done()


@kept
def told_fire(frames=10, w=196, h=38):
    """The tongues along the upper edge of a told blow's mark."""
    out = []
    rng = np.random.default_rng(9)
    ts = [(x + rng.uniform(-3, 3), rng.uniform(13, 27), rng.uniform(0, 1), rng.uniform(9, 14)) for x in np.arange(12, w - 10, 8.2)]
    for f in range(frames):
        t = f / frames
        L = Light(w, h)
        for x, ln, ph, wd in ts:
            k = 0.62 + 0.38 * math.sin(2 * math.pi * (t + ph))
            lean = 3.4 * math.sin(2 * math.pi * (t + ph * 2.3))
            for sk, tone in ((1.0, 2), (0.68, 3), (0.36, 5)):
                r = ln * k * (0.5 + 0.5 * sk)
                L.lay([(x - wd * sk / 2, h - 3), (x - wd * sk * 0.46 + lean * 0.3, h - 3 - r * 0.45), (x + lean, h - 3 - r), (x + wd * sk * 0.42 + lean * 0.3, h - 3 - r * 0.40), (x + wd * sk / 2, h - 3)], EMBER[tone])
        out.append(L.done(1.3, (52, 6, 6), (255, 90, 20), 0.6, 3.6))
    return out


@kept
def fuse(n_, n=62):
    """How many turns until it falls: a disc of iron that burns, its number, a notch for each turn that is left."""
    q = Sheet(n, n)
    c = n / 2
    disc = q.poly(ring_pts(c, c, 27, 36))
    q.glow(disc, (255, 90, 20), 3.0, 0.7)
    q.rim(disc, 1.8)
    q.lay(*hewn((n, n), disc, BLOODIRON, 4, 3.6, 0.14, 0.92, 11, 0.10, 0.12, 0.26, 0.42))
    hole = q.poly(ring_pts(c, c, 19.5, 32))
    q.lay((26, 5, 8), hole)
    yy, xx = np.mgrid[0:n * S, 0:n * S].astype(np.float32) / S
    r = np.hypot(xx - c, yy - c)
    q.lay(B.ramp(np.clip(0.46 - r / 19.5 * 0.40, 0, 1), EMBER) * 255, hole)
    for k in range(4):
        a = -90 + 360 / 4 * (k + 0.5)
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        on = k < n_
        g = q.poly([(c + ux * d - uy * s_, c + uy * d + ux * s_) for d, s_ in ((20.6, 0), (23.6, 3.6), (26.4, 0), (23.6, -3.6))])
        q.rim(g, 1.0)
        q.lay(EMBER[5] if on else (30, 16, 22), g)
    im = q.done()
    with_number(im, str(n_), "Best", c, c, 4)
    return im


@kept
def ward_pip(on, n=26):
    """A blow that must still land on it to break what it winds up: a small shield; broken once it has."""
    q = Sheet(n, n)
    c = n / 2
    m = q.poly([(c - 9, 4.4), (c, 2.4), (c + 9, 4.4), (c + 8.4, 13), (c + 4.6, 19.4), (c, 23.2), (c - 4.6, 19.4), (c - 8.4, 13)])
    q.rim(m, 1.8)
    q.lay(*hewn((n, n), m, STEELY if on else IRON, 3, 3.2, 0.20 if on else 0.06, 1.0 if on else 0.5, 8, 0.06, 0.12, 0.26, 0.46))
    if not on:
        for pts in ([(c - 2, 2.6), (c + 1.6, 9), (c - 2.6, 13), (c + 1, 23), (c - 1, 23), (c - 5, 13.4), (c - 0.8, 9.4), (c - 4, 3.4)],):
            q.lay((6, 4, 9), q.poly(pts))
    return q.done()


@kept
def forecast(w=164, h=40):
    """Under the mark of an enemy the raised move can hit: what the die has to show, and what the blow takes."""
    q = Sheet(w, h)
    m = q.poly([(8, 3), (w - 8, 3), (w - 3, 8), (w - 3, h - 12), (w - 9, h - 6), (9, h - 6), (3, h - 12), (3, 8)])
    q.shadow(m, 0, 2.4, 2, 0.5)
    q.rim(m, 1.6)
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    q.lay(np.array((34, 26, 60), np.float32) * (1 - (yy / h * 0.55))[..., None], m)
    r = max(1, int(1.5 * S))
    inner = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    q.lay(B.ramp(np.clip(0.86 - yy / h * 0.42, 0, 1), P.GOLD) * 255, np.clip(m - inner, 0, 1))
    q.lay((255, 214, 130), q.poly([(w / 2 - 0.6, 9), (w / 2 + 0.6, 9), (w / 2 + 0.6, h - 12), (w / 2 - 0.6, h - 12)]) * 0.35)
    return q.done()


# ------------------------------------------------------------------------------------------- the road's pages: a storybook (paper and wood, map6.py's own)
PAGES = {"Page": (648, 96, 420, 84), "Tell": (860, 64, 120, 62), "Wide": (1360, 120, 380, 92)}         # a page's width, and how high its head, its side (drawn out as far as the page is long) and its foot are
PAPER_PAD = 8


@kept
def leaf(kind):
    """A torn sheet in three pieces: its head, its side, its foot, cut out of one picture so that they meet."""
    import map6
    w, head, side, foot = PAGES[kind]
    a = map6.sheet_card(w, head + side + foot - 2 * PAPER_PAD, {"Page": 61, "Tell": 67, "Wide": 71}[kind])
    im = Image.fromarray(a, "RGBA")
    y = lambda v: int(round(im.height * v / float(head + side + foot)))
    im = im.resize(((w + 2 * PAPER_PAD) * S, (head + side + foot) * S), Image.LANCZOS)
    return [im.crop((0, a_ * S, im.width, b_ * S)) for a_, b_ in ((0, head), (head, head + side), (head + side, head + side + foot))]


@kept
def plank(night=False, w=680, h=80):
    """A board of old wood for a page's title: by day as it was sawn, at the fire in the night's own blue."""
    import map6
    a = map6.plank_board(" " * 52, px=46, side=34, tall=58, seed=5)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8) if a.dtype != np.uint8 else a, "RGBA")
    im = im.crop(im.getbbox()).resize((w * S, h * S), Image.LANCZOS)
    if night:
        c = np.asarray(im).astype(np.float32)
        g = c[..., :3] @ np.array([0.30, 0.55, 0.15], np.float32)
        cold = g[..., None] * np.array((0.74, 0.78, 1.34), np.float32) + c[..., :3] * 0.16
        gold = np.clip((c[..., 0] - c[..., 2] - 110) / 50.0, 0, 1)[..., None]                   # (the studs stay brass)
        c[..., :3] = cold * (1 - gold) + c[..., :3] * gold
        im = Image.fromarray(c.clip(0, 255).round().astype(np.uint8), "RGBA")
    return im


@kept
def leaf_row(on=False, n=40):
    """A thing to do, written on the page: a warm wash in an inked line; the one that is raised in gold with a red one. A 9-slice."""
    q = Sheet(n, n)
    ink = (160, 36, 24) if on else (122, 74, 44)
    out, inn = q.poly(eight(1, 1, n - 1, n - 1, 5)), q.poly(eight(1 + (2.6 if on else 1.5), 1 + (2.6 if on else 1.5), n - 1 - (2.6 if on else 1.5), n - 1 - (2.6 if on else 1.5), 4.4))
    q.lay((255, 206, 96) if on else (206, 150, 88), out * (0.86 if on else 0.34))
    if on:
        yy = np.mgrid[0:n * S, 0:n * S][0].astype(np.float32) / (n * S)
        q.lay((255, 238, 176), inn * np.clip(0.75 - yy, 0, 1) * 0.8)
    q.lay(ink, np.clip(out - inn, 0, 1) * (1.0 if on else 0.62))
    return q.done(true=True)


@kept
def shade(n=28):
    """The shade over an enemy's plate that a raised move cannot reach: the plate's own shape, corners and all. A 9-slice."""
    q = Sheet(n, n)
    q.lay((5, 7, 12), q.poly(eight(0.5, 0.5, n - 0.5, n - 0.5, 6)) * 0.66)
    return q.done(true=True)


@kept
def pill_wood(n=30):
    """A small tag of wood for a price or a number. A 9-slice."""
    q = Sheet(n, n)
    m = q.poly(eight(1.5, 1.5, n - 1.5, n - 2.5, 5))
    q.shadow(m, 0, 1.6, 1.2, 0.5)
    q.rim(m, 1.2, (40, 16, 12))
    yy = np.mgrid[0:n * S, 0:n * S][0].astype(np.float32) / (n * S)
    q.lay(np.array((116, 62, 38), np.float32) * (1.12 - 0.42 * yy)[..., None], m)
    inn = q.poly(eight(3.1, 3.1, n - 3.1, n - 4.1, 4))
    q.lay((176, 108, 62), np.clip(m - inn, 0, 1) * np.clip(1.1 - yy * 1.5, 0, 1))
    return q.done()


def indexed(im, n=256):
    """An RGBA picture in n colours, chosen by their clusters in colour times clearness: a glow keeps its many shades of see-through, which PIL's octree
    breaks into steps."""
    from scipy.spatial import cKDTree
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    flat = a.reshape(-1, 4)
    seen, back = np.unique(flat.astype(np.uint8).view(np.uint32).ravel(), return_inverse=True)
    table = seen.view(np.uint8).reshape(-1, 4).astype(np.float32)
    table[table[:, 3] < 0.5] = 0
    if len(table) > n:
        count = np.bincount(back, minlength=len(table)).astype(np.float32)
        al = table[:, 3:4] / 255.0
        f = np.hstack([table[:, :3] * al, table[:, 3:4] * 1.3]).astype(np.float32)
        rng = np.random.default_rng(1)
        w = np.sqrt(count) + 0.4
        pick = rng.choice(len(f), size=min(24000, 6 * len(f)), p=w / w.sum())
        cv2.setRNGSeed(3)
        _c, _l, mid = cv2.kmeans(f[pick], n - 1, None, (cv2.TERM_CRITERIA_MAX_ITER, 9, 0), 1, cv2.KMEANS_RANDOM_CENTERS)
        mid = np.vstack([np.zeros((1, 4), np.float32), mid])
        near = cKDTree(mid).query(f)[1]
        # a cluster's colour is its members' own mean
        out = np.zeros((n, 4), np.float32)
        tot = np.bincount(near, weights=count, minlength=n)
        for c in range(4):
            out[:, c] = np.bincount(near, weights=count * f[:, c], minlength=n) / np.maximum(tot, 1e-6)
        out[:, 3] /= 1.3
        out[:, :3] = out[:, :3] / np.maximum(out[:, 3:4] / 255.0, 1e-3)
        out[near[(table[:, 3] < 0.5)]] = 0 if (table[:, 3] < 0.5).any() else out[near[(table[:, 3] < 0.5)]]
        table, back = out, near[back]
    table = table.round().clip(0, 255).astype(np.uint8)
    p = Image.fromarray(back.reshape(im.height, im.width).astype(np.uint8), "P")
    p.putpalette(table[:, :3].tobytes())
    p.info["transparency"] = table[:, 3].tobytes()
    return p


SOFT = ("Die", "DieS", "DieNoOurs", "DieNoFoe", "DieNoBest", "DieNoWorst", "DieNoOursDim", "DieNoFoeDim", "DieCrack", "SegOurs", "SegFoe", "Gate", "NotchOurs", "NotchFoe", "Tumble", "Shine",
        "LandOurs", "LandFoe", "TwentyOurs", "TwentyFoe", "Shatter", "Boss", "BossPlate", "BossNotch", "BossNotchOff", "BossBloat", "BossHeat", "BossBlade", "BossFire", "Crest", "Rays", "Motes", "Art", "Sash", "Flag", "Step", "HaloEdge", "Rift", "Turn", "Tab", "MarkAim", "MarkAimTold", "CellEvolved", "CellBlaze", "CellPoor", "CellShut", "ToldPlate", "ToldFire", "Fuse", "WardPip", "Forecast", "PaperHead", "PaperSide", "PaperFoot", "Plank", "LeafRow", "LeafOn", "PillWood") + ("Board", "BoardHead", "BoardFoot", "Foe", "FoeCardL", "FoeCardR", "FoeShade", "Name")      # soft edges: the 256 colours are shared over colour and clearness


def pieces(only=()):
    """name: (image at S, its border or 0). A strip carries its frames in info["sheet"]: a frame's width and height, how many in a row, how many.
    only: the beginnings of the names that are wanted; the rest is not painted."""
    o = {}
    want = lambda *heads: not only or any(h.startswith(q) or q.startswith(h) for h in heads for q in only)
    small = lambda fr_: [f_.resize((f_.width // S, f_.height // S), Image.LANCZOS) for f_ in fr_]
    if want("Die", "Gate_"):
        for kind in STONES:
            o["Die_" + kind] = (lying(kind), 0)
            if kind.endswith("Dim"):
                o["DieS_" + kind] = (lying(kind, SMALL, 0.0), 0)
            for ch, im in numerals(kind).items():
                o["DieNo%s_%s" % (kind, ch)] = (im, 0)
        o["DieCrack"] = (cracks(), 0)
        for f in range(2, 21):
            o["Gate_%d" % f] = (gate(f), 0)
    for side, foe in (("Ours", False), ("Foe", True)):
        if want("Dish_"):
            o["Dish_" + side] = (dish(foe), 0)
        if want("Seg"):
            for state in STATES:
                for f in range(1, 21):
                    o["Seg%s_%s%d" % (side, state, f)] = (segment(state, f, foe), 0)
        if want("Notch"):
            for f in range(1, 21):
                o["Notch%s_%d" % (side, f)] = (notch(f, foe), 0)
        if want("Tumble_"):
            o["Tumble_" + side] = (strip(tumble(side), 4, (DIE, DIE)), 0)
        if want("Shine_"):
            o["Shine_" + side] = (strip(small(shine(foe)), 4), 0)
        if want("Land"):
            for i, f in enumerate(land(foe)):
                o["Land%s_%d" % (side, i)] = (f, 0)
        if want("Twenty"):
            for i, f in enumerate(twenty(foe)):
                o["Twenty%s_%d" % (side, i)] = (f, 0)
    if want("Shatter_"):
        for i, f in enumerate(shatter()):
            o["Shatter_%d" % i] = (f, 0)
    if want("Boss", "TrackBoss", "FillBoss", "Word_"):
        import kit3
        for name, great in BOSSES.items():
            o["Boss_" + kit3.key(name)] = (boss_head(name, great), 0)
            o["Word_" + kit3.key(name)] = (kit3.word(name, 32, kit3.ST["num"]), 0)
        for name, great, rage in (("Mini", False, False), ("Great", True, False), ("MiniRage", False, True), ("GreatRage", True, True)):
            im = boss_plate(great, rage)
            im.info["pad"] = 10
            o["BossPlate_" + name] = (im, 0)
        o["TrackBoss"], o["FillBoss"], o["FillBossLost"] = (boss_track(), 5), (boss_fill(), 3), (boss_fill(True), 3)
        o["BossNotch"], o["BossNotchOff"] = (boss_notch(), 0), (boss_notch(True), 0)
        for kind in ("Bloat", "Heat", "Blade"):
            o["Boss%s_On" % kind], o["Boss%s_Off" % kind] = (boss_pip(kind, True), 0), (boss_pip(kind, False), 0)
        o["BossFire"] = (strip(small(boss_fire()), 2), 0)
    if want("Art_", "Mat_", "Board", "Sash_", "Flag_", "Step_", "HaloEdge", "Dusk", "Rift_"):
        import forms5
        if want("Art_"):
            for n, f in figures(tuple(q for q in only if q.startswith("Art_"))).items():
                o[n] = (f(), 0)
        if want("Mat_"):
            for tone in sorted({d.get("ground") or d["ramp"] for d in forms5.rows()} | set(TONES.values()) | {"steel"}):
                o["Mat_" + tone.capitalize()] = (ground(tone), 0)
        if want("Board"):
            for c in BANDS:
                o["Board_" + c] = (board(c, "Gold"), BOARD_EDGE)
                for m in METALS:
                    for part, im in zip(("Head", "Side", "Foot"), board_parts(c, m)):
                        o["Board%s_%s%s" % (part, c, m)] = (im, 0)
        if want("Sash_"):
            for c in BANDS:
                o["Sash_" + c] = (sash(c), 0)
        if want("Flag_"):
            for c in ("New", "Step", "Pair"):
                o["Flag_" + c] = (flag(c), 0)
        if want("Step_"):
            for c in ("Has", "Now", "None"):
                o["Step_" + c] = (step(c), 0)
        if want("Rift_"):
            for i in range(3):
                o["Rift_%d" % i] = (rift(i), 0)
        if want("HaloEdge"):
            o["HaloEdge"] = (halo_edge(), 32)
        if want("Dusk"):
            o["Dusk"] = (dusk(), 0)
    if want("Turn_", "Tab_", "MarkAim", "FillGain"):
        o["Turn_Ours"] = (strip(pointer(), 5), 0)
        for c in BANDS:
            o["Tab_" + c] = (tab(c), 0)
        o["MarkAim"], o["MarkAimTold"], o["FillGain"] = (bracket(), 0), (bracket(210, 78), 0), (gain(), 2)
    if want("CellEvolved", "CellBlaze", "CellPoor", "CellShut", "ToldPlate", "ToldFire", "Fuse_", "WardPip_", "Forecast", "El_Steel"):
        o["CellEvolved"], o["CellPoor"], o["CellShut"] = (cell_evolved(), 0), (cell_poor(), 0), (cell_shut(), 0)
        o["CellBlaze"] = (strip(small(cell_blaze()), 6), 0)
        o["ToldPlate"], o["ToldFire"], o["Forecast"] = (told_plate(), 0), (strip(small(told_fire()), 5), 0), (forecast(), 0)
        for i in range(1, 10):
            o["Fuse_%d" % i] = (fuse(i), 0)
        src = "".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f_)).read() for f_ in ("brush3.py", "paint3.py", "paint4.py"))
        o["El_Steel"] = (figure("icon", "blade", hashed(src)).resize((24 * S, 24 * S), Image.LANCZOS), 0)          # a blow of no element (in the client's own units, as the others: kit3.tiles)
        o["El_Steel"][0].info["true"] = True
        o["WardPip_On"], o["WardPip_Off"] = (ward_pip(True), 0), (ward_pip(False), 0)
    if want("Shade"):
        o["Shade"] = (shade(), 10)
    if want("PaperHead", "PaperSide", "PaperFoot", "Plank_", "LeafRow", "LeafOn", "PillWood"):
        for k in PAGES:
            for part, im in zip(("Head", "Side", "Foot"), leaf(k)):
                o["Paper%s_%s" % (part, k)] = (im, 0)
        o["Plank_Road"], o["Plank_Night"] = (plank(), 0), (plank(True), 0)
        o["LeafRow"], o["LeafOn"], o["PillWood"] = (leaf_row(), 12), (leaf_row(True), 12), (pill_wood(), 11)
    if want("Crest_"):
        for k in CRESTS:
            im = crest(k)
            o["Crest_" + k] = (im.resize((506 * S, 220 * S), Image.LANCZOS) if k == "Level" else im, 0)
    if want(*["Veil" + k for k in VEILS]):
        for k in VEILS:
            for i in range(3):
                o["Veil%s_%d" % (k, i)] = (veil(k, i), 0)
    if want("Rays_"):
        for k in RAYS:
            o["Rays_" + k] = (strip(rays(k), 6), 0)
    if want("Motes_"):
        for k in ("Gold", "Ash"):
            o["Motes_" + k] = (strip(small(motes(k)), 8), 0)
    if want("Foe", "Name_", "Crest_", "VeilFoe", "Motes_"):          # what the enemies are introduced with
        import foe6
        o.update(foe6.pieces(want, small))
    return o


def strip(frames, per, show=None):
    """The frames in one picture. show: the units a frame is drawn at, if it is not a px a unit."""
    im = sheet_of(frames, per)
    im.info["sheet"], im.info["show"] = [frames[0].width, frames[0].height, per, len(frames)], list(show or frames[0].size)
    return im


def export(only=()):
    """These pieces alone into the pack's kit and its manifest, the rest left as they are: what kit3.py does with all of it, in seconds."""
    import json
    import kit3
    ps = {n: p for n, p in pieces(tuple(only)).items() if not only or n.startswith(tuple(only))}
    rows = json.load(open(kit3.MANIFEST))
    total, under = 0, mats()
    for name, (im, border) in ps.items():
        total += kit3.put(name, im, border, kit3.PACK, rows)
        if name.startswith("Art_"):
            rows[name]["mat"] = under[name[4:]]
    json.dump(rows, open(kit3.MANIFEST, "w"), indent=1, sort_keys=True)
    print(len(ps), "pieces,", total // 1024, "KB; the kit has", len(rows))


def drop(names):
    """Pieces that nothing makes any more go out of the pack and its manifest."""
    import json
    import kit3
    rows = json.load(open(kit3.MANIFEST))
    for n in names:
        for f in (n + ".png", n + "@2x.png"):
            if os.path.exists(os.path.join(kit3.PACK, f)):
                os.remove(os.path.join(kit3.PACK, f))
        rows.pop(n, None)
    json.dump(rows, open(kit3.MANIFEST, "w"), indent=1, sort_keys=True)
    print("the kit has", len(rows))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["drop"]:
        drop(a[1:])
        sys.exit()
    if a[:1] == ["export"]:
        export(a[1:])
        sys.exit()
    if a[:2] == ["look", "paper"]:
        im = Image.new("RGBA", (1400, 1100), (84, 118, 72, 255))
        y = 6
        for f in leaf("Page"):
            im.alpha_composite(f.resize((f.width // S, f.height // S), Image.LANCZOS), (10, y))
            y += f.height // S
        for k, n in enumerate((False, True)):
            b = plank(n)
            im.alpha_composite(b.resize((b.width // S, b.height // S), Image.LANCZOS), (690, 20 + 90 * k))
        for i, (r, b) in enumerate(((leaf_row(), 12), (leaf_row(True), 12), (pill_wood(), 11))):
            im.alpha_composite(nine(r, (560, 560, 110)[i], (76, 76, 30)[i], b).resize(((560, 560, 110)[i], (76, 76, 30)[i]), Image.LANCZOS), (50, 120 + 90 * i))
        y = 560
        for f in leaf("Tell"):
            im.alpha_composite(f.resize((f.width // S, f.height // S), Image.LANCZOS), (500, y))
            y += f.height // S
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "cells"]:
        im = Image.new("RGBA", (1500, 620), (84, 118, 72, 255))
        ImageDraw.Draw(im).rectangle([750, 0, 1500, 620], fill=(148, 128, 92, 255))
        kd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Kit")
        def cell(name, veil=False):
            c = Image.open(os.path.join(kd, name + "@2x.png")).convert("RGBA").resize((152, 152), Image.LANCZOS)
            if veil:
                c.alpha_composite(Image.open(os.path.join(kd, "CellVeil@2x.png")).convert("RGBA").resize((152, 152)))
            return c
        for i, (nm, v, over, off) in enumerate((("Skill_Meteor", 0, cell_evolved(), -20), ("Skill_Inferno", 0, cell_blaze()[3], -36), ("Skill_LavaWave", 1, cell_poor(), 0), ("Skill_EarthArmor", 1, cell_shut(), 0))):
            im.alpha_composite(cell(nm, v), (40 + i * 230, 40))
            im.alpha_composite(over, (40 + i * 230 + off, 40 + off))
        im.alpha_composite(told_plate(), (40, 300))
        f = told_fire()[2]
        im.alpha_composite(f, (40, 300 - f.height + 14))
        for i in range(1, 4):
            im.alpha_composite(fuse(i), (480 + (i - 1) * 140, 280))
        for i in range(4):
            im.alpha_composite(ward_pip(i < 2), (940 + i * 60, 300))
        im.alpha_composite(forecast(), (940, 400))
        for i, f in enumerate(cell_blaze()[::3]):
            im.alpha_composite(f.resize((112, 112), Image.LANCZOS), (40 + i * 130, 470))
        for i, f in enumerate(told_fire()[::3]):
            im.alpha_composite(f.resize((196, 38), Image.LANCZOS), (600 + i * 210, 540))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "turn"]:
        im = Image.new("RGBA", (1400, 560), (104, 150, 60, 255))
        ImageDraw.Draw(im).rectangle([700, 0, 1400, 560], fill=(148, 128, 92, 255))
        for i, f in enumerate(pointer()[::2]):
            im.alpha_composite(f, (10 + i * 76, 10))
            im.alpha_composite(f, (710 + i * 76, 10))
        for i, c in enumerate(BANDS):
            im.alpha_composite(tab(c).resize((TAB_WIDE, TAB_TALL), Image.LANCZOS), (10 + (i % 4) * 345, 400 + (i // 4) * 70))
        im.alpha_composite(bracket(), (1100, 465))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "card"]:
        import kit3
        im = Image.new("RGBA", (1960, 1500), (84, 118, 72, 255))
        im.alpha_composite(dusk().resize(im.size, Image.BICUBIC))
        for i, (cls, met, tone, fig, name, tag) in enumerate((("Mage", "Rare", "fire", "FireHawk", "Fire Hawk", None), ("Mage", "Silver", "fire", "TwinFlame", "Twin Flame", "Step"), ("Warrior", "Copper", "steel", "CrossCut", "Cross Cut", "New"),
                                                              ("Tank", "Gold", "navy", "Rodeo", "Rodeo", "Pair"))):
            card = Image.new("RGBA", (560 * S, 740 * S), (0, 0, 0, 0))
            bw, bh = 440, 620
            def nine(im_, w, h, b):
                b *= S
                W2, H2 = w * S, h * S
                o = Image.new("RGBA", (W2, H2))
                sx, sy = (0, b, im_.width - b, im_.width), (0, b, im_.height - b, im_.height)
                dx, dy = (0, b, W2 - b, W2), (0, b, H2 - b, H2)
                for r_ in range(3):
                    for c_ in range(3):
                        o.paste(im_.crop((sx[c_], sy[r_], sx[c_ + 1], sy[r_ + 1])).resize((dx[c_ + 1] - dx[c_], dy[r_ + 1] - dy[r_]), Image.BILINEAR), (dx[c_], dy[r_]))
                return o
            ox, oy = 60, 80
            if i == 0:
                card.alpha_composite(nine(halo_edge(), bw + 92, bh + 92, 78), ((ox - 46) * S, (oy - 46) * S))
            card.alpha_composite(nine(board(cls, met), bw + 20, bh + 20, 62), ((ox - 10) * S, (oy - 10) * S))
            gr = ground(tone if tone in __import__("forms5").RAMPS else "steel")
            card.alpha_composite(gr, ((ox + 24) * S, (oy + 24) * S))
            f = list(figures(("Art_" + fig,)).values())[0]()
            card.alpha_composite(f.resize((320 * S, 320 * S), Image.LANCZOS), ((ox + 60) * S, (oy - 38) * S))
            card.alpha_composite(sash(cls), ((ox - 14) * S, (oy + 236) * S))
            wd = kit3.word(name, 34, kit3.ST["num"])
            card.alpha_composite(wd, ((ox + 220) * S - wd.width // 2, (oy + 268) * S - wd.height // 2))
            for k, st in enumerate(("Has", "Now", "None")):
                card.alpha_composite(step(st), ((ox + 220 - 51 + 34 * k) * S, (oy + 290) * S))
            if tag:
                card.alpha_composite(flag(tag), ((ox + 320) * S, (oy - 6) * S))
            im.alpha_composite(card.resize((560, 740), Image.LANCZOS), (10 + (i % 4) * 480, 0) if i < 4 else (0, 0))
            if i < 3:
                im.alpha_composite(card.crop((0, 0, 560 * S, 380 * S)).resize((560 * 23 // 20, 380 * 23 // 20), Image.LANCZOS), (10 + i * 640, 780))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "figures"]:
        fs = figures(tuple("Art_" + n for n in a[3:]))
        cols = 6
        im = Image.new("RGBA", (cols * 260, ((len(fs) + cols - 1) // cols) * 260), (52, 30, 60, 255))
        for i, (n, f) in enumerate(fs.items()):
            if (i + i // cols) % 2:
                ImageDraw.Draw(im).rectangle([(i % cols) * 260, (i // cols) * 260, (i % cols) * 260 + 259, (i // cols) * 260 + 259], fill=(150, 96, 40, 255))
            im.alpha_composite(f().resize((256, 256), Image.LANCZOS), ((i % cols) * 260 + 2, (i // cols) * 260 + 2))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "moment"]:
        im = Image.new("RGBA", (1920, 1700), (84, 118, 72, 255))
        for i, k in enumerate(VEILS):
            v = Image.new("RGBA", (960, 540), ((84, 118, 72, 255), (148, 128, 92, 255), (60, 70, 90, 255), (176, 196, 210, 255))[i])
            v.alpha_composite(veil(k, 2).resize((960, 540), Image.BICUBIC))
            im.paste(v.resize((640, 360)), ((i % 3) * 640, 0 if i < 3 else 360))
        for i, k in enumerate(RAYS):
            im.alpha_composite(rays(k)[3], (660 + i * 330, 380))
        for i, k in enumerate(("Gold", "Ash")):
            for j in range(4):
                f = motes(k)[j * 4]
                im.alpha_composite(f.resize((f.width // S, f.height // S), Image.LANCZOS), (10 + j * 240 + i * 960, 740))
        v = Image.new("RGBA", (1600, 900), (84, 118, 72, 255))
        v.alpha_composite(veil("Gold", 2).resize((1600, 900), Image.BICUBIC))
        v.alpha_composite(rays("Gold")[0].resize((700, 700), Image.BICUBIC), (450, 215 - 350 + 0) if False else (450, 0))
        im.paste(v.crop((350, 0, 1250, 620)), (500, 1075))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "crest"]:
        ks = a[3:] or list(CRESTS)
        im = Image.new("RGBA", (2 * 780, ((len(ks) + 1) // 2) * 350), (84, 118, 72, 255))
        for i, k in enumerate(ks):
            p_ = crest(k).resize((CREST_W, CREST_H), Image.LANCZOS)
            ImageDraw.Draw(im).rectangle([(i % 2) * 780, (i // 2) * 350, (i % 2) * 780 + 779, (i // 2) * 350 + 349], fill=((84, 118, 72, 255), (148, 128, 92, 255), (40, 44, 60, 255))[i % 3])
            im.alpha_composite(p_, ((i % 2) * 780 + 10, (i // 2) * 350 + 10))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "boss"]:
        im = Image.new("RGBA", (1700, 1500), (84, 118, 72, 255))
        ImageDraw.Draw(im).rectangle([850, 0, 1700, 1500], fill=(148, 128, 92, 255))
        for i, (n, great) in enumerate(BOSSES.items()):
            x, y = 20 + (i % 2) * 850, 10 + (i // 2) * 330
            pl = boss_plate(great, i % 3 == 1)
            im.alpha_composite(pl, (x + 150, y + 60))
            im.alpha_composite(boss_head(n, great), (x, y))
        x = 20
        for p_ in (boss_track(), boss_fill(), boss_fill(True), boss_notch(), boss_notch(True), *[boss_pip(k, o_) for k in ("Bloat", "Heat", "Blade") for o_ in (True, False)]):
            im.alpha_composite(p_, (x, 1330))
            x += p_.width + 14
        for i, f in enumerate(boss_fire()[:4]):
            im.alpha_composite(f.resize((f.width // 2, f.height // 2), Image.LANCZOS), (20 + i * 420, 1420))
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "light"]:
        im = Image.new("RGBA", (2500, 1900), (84, 118, 72, 255))
        ImageDraw.Draw(im).rectangle([0, 950, 2500, 1900], fill=(196, 186, 160, 255))
        for h, foe in ((0, False), (950, True)):
            for i, f in enumerate(land(foe)):
                im.alpha_composite(f.resize((160, 160), Image.LANCZOS), (10 + i * 176, 4 + h))
            for i in range(1, 21):
                im.alpha_composite(notch(i, foe), (720 + (i - 1) * 84, 10 + h))
            for i, f in enumerate(twenty(foe)):
                q = Image.new("RGBA", (BURST, BURST), (0, 0, 0, 0))
                q.alpha_composite(f.resize((BURST, BURST), Image.LANCZOS))
                q.alpha_composite(dish(foe).resize((DISH, DISH), Image.LANCZOS), ((BURST - DISH) // 2,) * 2)
                im.alpha_composite(q.resize((340, 340), Image.LANCZOS), (i * 310, 170 + h))
            for i, f in enumerate(shine(foe)[:6]):
                im.alpha_composite(f.resize((300, 300), Image.LANCZOS), (10 + i * 300, 560 + h))
            if not foe:
                for i, f in enumerate(shatter()):
                    im.alpha_composite(f.resize((220, 220), Image.LANCZOS), (1820 + (i % 3) * 225, 500 + (i // 3) * 225))
            else:
                x = 1800
                for k in STONES:
                    for q, g in numerals(k).items():
                        im.alpha_composite(g, (x, 560 + h + list(STONES).index(k) * 90))
                        x += g.width - 10
                    x = 1800
        im.convert("RGB").save(a[2])
        sys.exit()
    if a[:2] == ["look", "die"]:
        im = Image.new("RGBA", (1500, 1000), (84, 118, 72, 255))
        ImageDraw.Draw(im).rectangle([750, 0, 1500, 1000], fill=(148, 128, 92, 255))
        for i, (n, need, foe, said) in enumerate((("Ours", 11, 0, "13"), ("Foe", 8, 1, "17"), ("Best", 5, 0, "20"), ("Worst", 14, 0, "1"))):
            q = Image.new("RGBA", (DISH * S, DISH * S), (0, 0, 0, 0))
            q.alpha_composite(dish(bool(foe)))
            q.alpha_composite(whole_ring("x" + "".join("g" if f == 20 else "l" if f >= need else "h" if f >= need - 4 else "." for f in range(2, 21)), bool(foe)))
            o = (DISH - DIE) // 2 * S
            q.alpha_composite(lying(n), (o, o - 2))
            if n == "Worst":
                q.alpha_composite(cracks(), (o, o - 2))
            g = notch(int(said), bool(foe))
            q.alpha_composite(g, (int((DISH / 2 + RING_R * math.cos(math.radians(angle(int(said))))) * S - g.width / 2), int((DISH / 2 + RING_R * math.sin(math.radians(angle(int(said))))) * S - g.height / 2)))
            with_number(q, said, n, DISH / 2, DISH / 2 + 1)
            im.alpha_composite(q, (20 + i * 370, 20))
            im.alpha_composite(q.resize((DISH, DISH), Image.LANCZOS), (20 + i * 370, 380))
            im.alpha_composite(q.resize((90, 90), Image.LANCZOS), (280 + i * 370, 460))
            im.alpha_composite(lying(n, SMALL), (220 + i * 370, 400))
        for k, f in enumerate(tumble("Ours", 6) + tumble("Foe", 6)):
            im.alpha_composite(f.resize((DIE, DIE), Image.LANCZOS), (10 + (k % 12) * 122, 600))
        im.convert("RGB").save(a[2])
