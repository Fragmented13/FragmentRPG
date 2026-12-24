"""The map of the journey and everything on the road that is of its hand (Dec 24, 2026): three lands as small worlds of blocks seen
through a torn sheet, their stops as pieces standing on them, and the paper, wood and brass of the walk's own screen.

On the road the interface is a storybook, in a fight it is a war table (the kit's slate). What has a body is built in blocks here too: a land
is a grid of some 300 by 190 blocks, a stop's piece one of about 14 a side, both lit by the same sun (map6.c walks every pixel's ray through the
grid), so that a piece belongs to the land it stands on. Paper, ribbons and seals are painted flat over it.

    python3 map6.py land wood|reach|cold [out.png]      one land as it lies under the sheet, with its road and its plazas
    python3 map6.py pieces [out.png]                    every stop's piece, at the sizes it is shown at, on the three lands' grounds
    python3 map6.py sheet [out.png]                     the three sheets as the screen has them
    python3 map6.py export                              every texture and rpg/map.json (tools/way_ui.py writes the markup from it)

Everything is our own; nothing here is read from the game's files.
"""
import ctypes
import hashlib
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.expanduser("~/.cache/fragment/map6")
_f, _u8, _i = np.ctypeslib.ndpointer(np.float32, flags="C"), np.ctypeslib.ndpointer(np.uint8, flags="C"), np.ctypeslib.ndpointer(np.int32, flags="C")
_lib = None


def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, "map6.c")
        tag = hashlib.sha1(open(src, "rb").read()).hexdigest()[:12]
        so = os.path.join(CACHE, "map6-%s.so" % tag)
        if not os.path.exists(so):
            os.makedirs(CACHE, exist_ok=True)
            tmp = "%s.%d" % (so, os.getpid())
            subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", tmp, src, "-lm"], check=True)
            os.replace(tmp, so)
        _lib = ctypes.CDLL(so)
        c, fl = ctypes.c_int, ctypes.c_float
        _lib.cast.argtypes = [_u8, c, c, c, _f, _f, _f, _f, c, c, _f, _f, _f, c, _f, c, fl, fl, fl, _f, c, c, _f, _f, _f, _i]
        _lib.cast.restype = None
    return _lib


# ---------------------------------------------------------------------------------------------------------------- blocks
def hx(*s):
    return [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) for x in s]


# a kind of block: its ramp from its deepest shadow to its light (the shadows change their hue), how much its texels and its blocks differ,
# its pattern (map6.c), its own light, and the kind its sides are
BLOCKS = {
    "earth": (hx("2a1420", "4a2422", "713a26", "99592f", "c0813f", "e0ae63"), 0.10, 0.10, 0, 0, None),
    "path": (hx("4b2a30", "7a4a36", "ad7644", "d8a75f", "f2cf8a", "fff0c4"), 0.10, 0.07, 0, 0, "earth"),
    "rim": (hx("33202a", "573530", "80563a", "a87f4c", "cda768", "ecd097"), 0.12, 0.10, 0, 0, "earth"),
    "stone": (hx("1f1c36", "39365a", "5d5f82", "8a90a8", "bcc4cc", "eef2ea"), 0.09, 0.10, 0, 0, None),
    "slab": (hx("2a2440", "4a4560", "77748a", "a9a7ae", "d8d4c8", "fbf6e2"), 0.07, 0.07, 5, 0, None),
    "dark": (hx("0b0814", "171222", "261f33", "3b3148", "574a62", "7c6d84"), 0.09, 0.08, 0, 0, None),
    "wood": (hx("240f1c", "46201f", "6f3a26", "9a5b31", "c58645", "ecbb74"), 0.10, 0.08, 2, 0, None),
    "plank": (hx("33172a", "5e2f2a", "8f5230", "bd7f40", "e2b062", "fbdf9c"), 0.08, 0.08, 2, 0, None),
    "bark": (hx("1c1020", "37212a", "573733", "7c523d", "a5774f", "cda26c"), 0.14, 0.08, 0, 0, None),
    "birch": (hx("2c2840", "57526a", "8f8c98", "c5c3bd", "eeeadb", "ffffff"), 0.14, 0.05, 0, 0, None),
    "water": (hx("0a1c4c", "0d3a7c", "1464ac", "2495d2", "5cc8ec", "d4f8ff"), 0.05, 0.03, 4, 0, None),
    "ice": (hx("16245e", "2a4c9a", "4a86cc", "82bfe8", "bfe8f8", "ffffff"), 0.06, 0.06, 0, 0, None),
    "snow": (hx("2c3470", "5668a8", "8ca4d4", "c2d6f0", "ecf4fc", "ffffff"), 0.04, 0.05, 0, 0, None),
    "bone": (hx("332436", "675060", "a08a84", "d2c2a4", "f4e8c8", "fffdf0"), 0.06, 0.05, 0, 0, None),
    "iron": (hx("10142c", "262e4e", "485576", "77869f", "aebccb", "eef6fa"), 0.06, 0.05, 0, 0, None),
    "gold": (hx("431624", "7c3418", "b8641a", "ec9f28", "ffd458", "fff8c0"), 0.07, 0.05, 0, 0, None),
    "red": (hx("300818", "5c1020", "951c28", "cc3630", "f4664a", "ffb088"), 0.06, 0.05, 0, 0, None),
    "blue": (hx("0c0f3a", "17266c", "2447a0", "3a74cc", "68a8ee", "bce4ff"), 0.06, 0.05, 0, 0, None),
    "violet": (hx("1a0a3a", "36176c", "5a2ca4", "8350d4", "b48af4", "ecd8ff"), 0.06, 0.05, 0, 0, None),
    "cloth": (hx("3a2a48", "71607c", "ae9fa6", "dcd0c0", "f8f0dc", "ffffff"), 0.05, 0.04, 0, 0, None),
    "straw": (hx("40201c", "734420", "ab752a", "dcaa42", "f8d674", "fff4c0"), 0.14, 0.08, 0, 0, None),
    "fur": (hx("3a1018", "702416", "b04a18", "ea7c24", "ffac4a", "ffe0a0"), 0.09, 0.05, 0, 0, None),
    "black": (hx("040308", "09070f", "100c19", "191325", "241c33", "332944"), 0.05, 0.04, 0, 0, None),
    "fire": (hx("7c1408", "d23a08", "ff7a10", "ffb92c", "ffe870", "fffff0"), 0.22, 0, 0, 0.60, None),
    "ember": (hx("4c0c10", "a42408", "f25c0c", "ffa020", "ffd860", "fff8d0"), 0.34, 0, 0, 0.42, None),
    "lamp": (hx("a04808", "e8841c", "ffb83c", "ffdc70", "fff2b4", "ffffff"), 0.16, 0, 0, 0.56, None),
    "rune": (hx("084c5c", "0c94a0", "24d8d0", "7cf8e4", "d0fff4", "ffffff"), 0.14, 0, 0, 0.62, None),
    "void": (hx("2c0a5c", "5a18a8", "9440ec", "c884ff", "ecd0ff", "ffffff"), 0.18, 0, 0, 0.52, None),
    "eye": (hx("7c0810", "d81818", "ff5030", "ff9860", "ffd8a0", "ffffff"), 0.10, 0, 0, 0.56, None),
    # the green woods
    "grass": (hx("0f3040", "14503c", "2a7a34", "55a832", "93d244", "d6f27a"), 0.09, 0.10, 1, 0, "earth"),
    "glade": (hx("174438", "267038", "4fa238", "8bcc48", "c4ea6c", "f0ffac"), 0.08, 0.08, 1, 0, "earth"),
    "moss": (hx("0c2838", "123f36", "1f5c34", "3a7e34", "68a63c", "a4cc5c"), 0.11, 0.11, 1, 0, "earth"),
    "leaf": (hx("0a2440", "0e4440", "176c3a", "3a9a34", "7ccc3c", "d2f270"), 0.09, 0.11, 3, 0, None),
    "leaf2": (hx("08203a", "0c3a40", "10583a", "247e38", "54aa3c", "a0d858"), 0.09, 0.11, 3, 0, None),
    "leaf3": (hx("341430", "6c2424", "ae4a1c", "e88420", "ffbc40", "fff094"), 0.09, 0.11, 3, 0, None),
    "cap": (hx("3a0820", "74102a", "b81e30", "ea4838", "ff8860", "ffd0a8"), 0.07, 0.05, 0, 0, None),
    "bloom": (hx("400c40", "801c64", "c43c84", "f470a4", "ffaccc", "ffe8f4"), 0.08, 0.10, 0, 0, None),
    # the golden steppe
    "gold1": (hx("4a1c34", "7c3a2c", "b06c28", "dca032", "f8cc54", "fff0a0"), 0.09, 0.10, 1, 0, "clay"),
    "gold2": (hx("562438", "8c4a30", "c4822e", "ecb842", "ffdf74", "fff9c4"), 0.08, 0.08, 1, 0, "clay"),
    "gold3": (hx("3c1834", "642c30", "8e502a", "b8782c", "dca63e", "f8d470"), 0.11, 0.11, 1, 0, "clay"),
    "clay": (hx("38102c", "661e2c", "9a3a2c", "cc6438", "ec9454", "ffc88c"), 0.09, 0.12, 0, 0, None),
    "leaf4": (hx("1c2434", "2c4434", "4c6a30", "7c9234", "b4bc48", "ecec88"), 0.09, 0.11, 3, 0, None),
    # the standing cold
    "tundra": (hx("152c50", "244c64", "3c706c", "66947a", "9cb890", "d8e0b8"), 0.09, 0.10, 1, 0, "stone"),
    "pine": (hx("081c40", "0c3450", "12505a", "207068", "48987c", "94c89c"), 0.09, 0.10, 3, 0, None),
    "rock": (hx("16143a", "2c2c60", "4c528a", "7880ac", "aab4cc", "e4ecf0"), 0.10, 0.13, 0, 0, None),
}
NAMES = [None] + list(BLOCKS)
ID = {n: i for i, n in enumerate(NAMES) if n}


def tables():
    mats, ramps = np.zeros((len(NAMES), 8), np.float32), []
    for n, (ramp, grain, each, pat, own, sides) in BLOCKS.items():
        mats[ID[n]] = (len(ramps), len(ramp), grain, each, pat, own, ID[sides] if sides else 0, 0)
        ramps += ramp
    return mats, (np.array(ramps, np.float32) / 255.0) ** 1.0


MATS, RAMPS = tables()


# ------------------------------------------------------------------------------------------------------------------ the eye
class Eye:
    """A straight eye: turned about the upright, looking down. a runs along the picture's width, b toward who looks, both on the ground."""

    def __init__(self, turn=38, down=50):
        t, d = math.radians(turn), math.radians(down)
        self.r = np.array([math.cos(t), 0, -math.sin(t)], np.float32)
        self.g = np.array([math.sin(t), 0, math.cos(t)], np.float32)
        self.dir = (-self.g * math.cos(d) - np.array([0, math.sin(d), 0], np.float32)).astype(np.float32)
        self.up = (np.array([0, math.cos(d), 0], np.float32) - self.g * math.sin(d)).astype(np.float32)
        self.sin, self.cos = math.sin(d), math.cos(d)

    def seen(self, p, mid, px, size):
        """Where a point of the world is in a picture whose middle looks at mid, so many px a block."""
        q = np.asarray(p, np.float32) - np.asarray(mid, np.float32)
        return size[0] / 2 + px * float(q @ self.r), size[1] / 2 - px * float(q @ self.up)


EYE = Eye()


def around(n, spread, mid):
    """So many looks round a way: a sun with an edge to its shadow."""
    mid = np.asarray(mid, np.float32) / np.linalg.norm(mid)
    a = np.cross(mid, [0, 1, 0.1])
    a /= np.linalg.norm(a)
    b = np.cross(mid, a)
    out = [mid]
    for i in range(n - 1):
        t = 2 * math.pi * i / (n - 1)
        v = mid + spread * (a * math.cos(t) + b * math.sin(t))
        out.append(v / np.linalg.norm(v))
    return np.array(out[:n], np.float32)


def skies(n=11):
    """The sky's looks: even over the half ball."""
    out = []
    for i in range(n):
        y = 1 - (i + 0.5) / n
        a = i * 2.399963
        r = math.sqrt(1 - y * y)
        out.append((r * math.cos(a), y, r * math.sin(a)))
    for i in range(6):                                      # a few level ones for the walls
        a = 2 * math.pi * i / 6 + 0.3
        out.append((0.98 * math.cos(a), 0.2, 0.98 * math.sin(a)))
    return np.array(out, np.float32)


def sun_of(eye, left=0.62, high=0.95, front=0.42):
    """The sun stands at the picture's upper left, a little before what is looked at, whichever way the eye is turned."""
    v = -eye.r * left + np.array([0, high, 0], np.float32) + eye.g * front
    return v / np.linalg.norm(v)


def shoot(grid, mid, px, size, eye=EYE, over=2, amb=0.47, key=0.54, reach=14.0, lamps=(), texels=4, spread=0.05, suns=5, rim=0.55, looks=11):
    """A grid (x, y, z; y up) seen by the eye: an RGBA float picture and its glow. mid: the point in the picture's middle; px a block."""
    W, H = size[0] * over, size[1] * over
    s = px * over
    g = np.ascontiguousarray(np.transpose(grid, (2, 1, 0)), np.uint8)
    far = 4.0 * max(grid.shape)
    org = (np.asarray(mid, np.float32) - eye.r * (W / 2 - 0.5) / s + eye.up * (H / 2 - 0.5) / s - eye.dir * far).astype(np.float32)
    du, dv = (eye.r / s).astype(np.float32), (-eye.up / s).astype(np.float32)
    rgba, depth, glow, who = np.empty((H, W, 4), np.float32), np.empty((H, W), np.float32), np.empty((H, W, 3), np.float32), np.empty((H, W), np.int32)
    sun, sky = around(suns, spread, sun_of(eye)), skies(looks)
    L = np.array(lamps, np.float32).reshape(-1, 7) if len(lamps) else np.zeros((1, 7), np.float32)
    lib().cast(g, grid.shape[0], grid.shape[1], grid.shape[2], org, du, dv, eye.dir.copy(), W, H, MATS.copy(), RAMPS.copy(), sun, len(sun), sky, len(sky),
               reach, amb, key, L, len(lamps), texels, rgba, depth, glow, who)
    if rim:
        # where one thing stands before another, the one behind is dark along its edge: the pieces come apart
        step = max(1, int(round(over * px / 9)))
        near = cv2.erode(depth, np.ones((2 * step + 1, 2 * step + 1), np.uint8))
        gap = np.clip((depth - near - 2.2) / 5.0, 0, 1) * (depth < 1e8)
        rgba[..., :3] *= (1 - rim * gap)[..., None]
    if over > 1:
        rgba[..., :3] *= rgba[..., 3:]
        rgba, glow = cv2.resize(rgba, size, interpolation=cv2.INTER_AREA), cv2.resize(glow, size, interpolation=cv2.INTER_AREA)
        rgba[..., :3] /= np.maximum(rgba[..., 3:], 1e-4)
    return rgba, glow


def bloom(rgba, glow, px, k=0.8):
    """What gives light spills over."""
    b = cv2.GaussianBlur(glow, (0, 0), px) + 0.7 * cv2.GaussianBlur(glow, (0, 0), px * 2.6)
    out = rgba.copy()
    out[..., :3] = 1 - (1 - np.clip(out[..., :3], 0, 1)) * (1 - np.clip(b * k, 0, 1))
    return out


# ----------------------------------------------------------------------------------------------------------------- noise
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def lumps(shape, scale, seed, octaves=3):
    """Smooth noise 0..1 over a field."""
    rng = np.random.default_rng(seed)
    out, amp, total = np.zeros(shape, np.float32), 1.0, 0.0
    for o in range(octaves):
        s = scale / 2 ** o
        g = rng.random((int(shape[0] / s) + 3, int(shape[1] / s) + 3)).astype(np.float32)
        big = cv2.resize(g, (int(g.shape[1] * s) + 1, int(g.shape[0] * s) + 1), interpolation=cv2.INTER_CUBIC)
        out += amp * big[:shape[0], :shape[1]]
        total += amp
        amp *= 0.5
    return np.clip((out / total - 0.5) * 1.5 + 0.5, 0, 1)


def curve(points, n=24):
    """A line through all its points, rounded (Catmull-Rom), with the number of the point each piece begins at."""
    p = [np.array(q, np.float32) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out, of = [], []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            of.append(i - 1 + t)
    out.append(p[-2])
    of.append(len(p) - 3)
    return np.array(out, np.float32), np.array(of, np.float32)


# ------------------------------------------------------------------------------------------------------------------ a land
U = 5.0                                                     # the map's units a block, on the ground across the picture
PXU = 1.5                                                   # px a unit in the larger of a texture's two files (his window draws 1.385)
LW, LH = 1400, 640                                          # the land's picture under the sheet, in units
H0 = 8                                                      # the road's height, in blocks over the floor of the grid
TOPS = 46                                                   # how high a grid is


class Land:
    """One land: the ground's heights and tops, then what stands on it. Everything is asked for by where it is on the picture (units)."""

    def __init__(self, key, nodes, seed):
        self.key, self.nodes, self.seed = key, nodes, seed
        e = EYE
        wide, deep = LW / U + 26, LH / U / e.sin + 60       # a little more than the picture shows, and what is tall beyond its foot
        n = int(math.ceil((wide * abs(e.r[0]) + deep * abs(e.g[0])))), int(math.ceil((wide * abs(e.r[2]) + deep * abs(e.g[2]))))
        self.X, self.Z = n
        x, z = np.meshgrid(np.arange(self.X) + 0.5, np.arange(self.Z) + 0.5, indexing="ij")
        self.mid = np.array([self.X / 2, H0 + 1, self.Z / 2], np.float32)
        dx, dz = x - self.mid[0], z - self.mid[2]
        self.a, self.b = (dx * e.r[0] + dz * e.r[2]).astype(np.float32), (dx * e.g[0] + dz * e.g[2]).astype(np.float32)
        self.px, self.py = LW / 2 + self.a * U, LH / 2 + self.b * U * e.sin           # where a cell of the road's height is on the picture
        self.grid = np.zeros((self.X, TOPS, self.Z), np.uint8)
        self.line, self.of = curve(nodes, 40)
        from scipy.spatial import cKDTree
        t = cKDTree(np.column_stack([self.line[:, 0], self.line[:, 1] / e.sin]))
        d, i = t.query(np.column_stack([self.px.ravel(), self.py.ravel() / e.sin]))
        self.road, self.along = d.reshape(self.px.shape).astype(np.float32), self.of[i].reshape(self.px.shape)      # units from the road's middle, and which leg
        d, i = cKDTree(np.array([(x_, y_ / e.sin) for x_, y_ in nodes])).query(np.column_stack([self.px.ravel(), self.py.ravel() / e.sin]))
        self.stop, self.which = d.reshape(self.px.shape).astype(np.float32), i.reshape(self.px.shape)
        self.lamps = []
        self.rng = np.random.default_rng(seed)

    def field(self, scale, seed, octaves=3):
        """Lumps that lie as the picture does, whichever way the blocks are turned."""
        f = lumps((int(LH * 2.6 / 4), int(LW * 1.6 / 4)), scale / 4, self.seed * 100 + seed, octaves)
        u, v = (self.px + LW * 0.3) / 4, (self.py / EYE.sin + LH * 0.5) / 4
        return cv2.remap(f, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def ground(self, height, top, under):
        """Fills the ground: height (blocks), the kind on top of each cell and the kind under it."""
        h = np.clip(np.round(height), 1, TOPS - 14).astype(np.int32)
        ys = np.arange(TOPS)[None, :, None]
        self.grid[:] = np.where(ys < h[:, None, :], under[:, None, :], 0).astype(np.uint8)
        xi, zi = np.meshgrid(np.arange(self.X), np.arange(self.Z), indexing="ij")
        self.grid[xi, h - 1, zi] = top
        self.h = h

    def cell(self, x, y):
        """The cell a place on the picture stands on (the road's height)."""
        e = EYE
        p = self.mid + e.r * ((x - LW / 2) / U) + e.g * ((y - LH / 2) / U / e.sin)
        return int(np.clip(p[0], 0, self.X - 1)), int(np.clip(p[2], 0, self.Z - 1))

    def put(self, x, y, z, kind):
        if 0 <= x < self.X and 0 <= y < TOPS and 0 <= z < self.Z:
            self.grid[x, y, z] = ID[kind]

    def box(self, x0, y0, z0, x1, y1, z1, kind):
        x0, x1, y0, y1, z0, z1 = max(0, x0), min(self.X, x1), max(0, y0), min(TOPS, y1), max(0, z0), min(self.Z, z1)
        if x1 > x0 and y1 > y0 and z1 > z0:
            self.grid[x0:x1, y0:y1, z0:z1] = ID[kind] if kind else 0

    def stamp(self, x, z, y, model, turn=0):
        """A piece of blocks (x, y, z; its foot's middle at its own middle) onto the ground."""
        m = np.rot90(model, turn, (0, 2)) if turn else model
        x0, z0 = x - m.shape[0] // 2, z - m.shape[2] // 2
        a, b = max(0, -x0), max(0, -z0)
        c, d = min(m.shape[0], self.X - x0), min(m.shape[2], self.Z - z0)
        t = min(m.shape[1], TOPS - y)
        if c <= a or d <= b or t <= 0:
            return
        part, there = m[a:c, :t, b:d], self.grid[x0 + a:x0 + c, y:y + t, z0 + b:z0 + d]
        there[part > 0] = part[part > 0]

    def places(self, want, apart, seed, most=4000):
        """Places for trees and stones, no two nearer than apart (a field of units), as often as want (0..1) says; far ones first."""
        rng = np.random.default_rng(self.seed * 1000 + seed)
        xs, zs = rng.integers(2, self.X - 2, most * 6), rng.integers(2, self.Z - 2, most * 6)
        ok = rng.random(len(xs)) < want[xs, zs]
        xs, zs = xs[ok], zs[ok]
        out, cells = [], {}
        for x, z in zip(xs.tolist(), zs.tolist()):
            r = float(apart[x, z]) / U
            k = (x // 8, z // 8)
            n = int(r // 8) + 1
            if any((x - q[0]) ** 2 + (z - q[1]) ** 2 < r * r for i in range(k[0] - n, k[0] + n + 1) for j in range(k[1] - n, k[1] + n + 1) for q in cells.get((i, j), ())):
                continue
            cells.setdefault(k, []).append((x, z))
            out.append((x, z))
            if len(out) >= most:
                break
        return out

    def shot(self, over=2, **k):
        rgba, glow = shoot(self.grid, self.mid, U * PXU, (int(LW * PXU), int(LH * PXU)), over=over, lamps=self.lamps, **k)
        return rgba, glow


# ------------------------------------------------------------------------------------------------------ what grows and stands
def ball(rx, ry, rz, kind, seed=0, rough=0.16, flat=0.0):
    """A lump of blocks: a crown, a boulder."""
    rng = np.random.default_rng(seed)
    nx, ny, nz = int(rx * 2 + 1) | 1, int(ry * 2 + 1) | 1, int(rz * 2 + 1) | 1
    x, y, z = np.meshgrid(np.arange(nx) - nx // 2, np.arange(ny) - ny // 2, np.arange(nz) - nz // 2, indexing="ij")
    d = np.sqrt((x / rx) ** 2 + (y / ry) ** 2 + (z / rz) ** 2) + rng.normal(0, rough, (nx, ny, nz)) * 0.6
    m = np.where(d <= 1.0, ID[kind], 0).astype(np.uint8)
    if flat:
        m[:, :int(ny * flat)] = 0
    return m


def pile(*parts):
    """Parts, each (model, dx, y, dz), in one piece whose foot's middle is 0, 0, 0."""
    r = max(max(abs(dx) + m.shape[0] // 2 + 1, abs(dz) + m.shape[2] // 2 + 1) for m, dx, y, dz in parts)
    h = max(y + m.shape[1] for m, dx, y, dz in parts)
    out = np.zeros((2 * r + 1, h, 2 * r + 1), np.uint8)
    for m, dx, y, dz in parts:
        x0, z0 = r + dx - m.shape[0] // 2, r + dz - m.shape[2] // 2
        t = out[x0:x0 + m.shape[0], y:y + m.shape[1], z0:z0 + m.shape[2]]
        t[m > 0] = m[m > 0]
    return out


def rod(w, h, kind, d=None):
    return np.full((w, h, d or w), ID[kind], np.uint8)


def oak(seed, size=1.0, leaf="leaf", bark="bark"):
    """A round broad tree: a trunk, a great crown and two smaller lumps on it."""
    r = np.random.default_rng(seed)
    R = 2.7 * size + r.random() * 0.7
    t = max(2, int(round(2.4 * size)))
    parts = [(rod(1 if size < 1.3 else 2, t + 2, bark), 0, 0, 0), (ball(R, R * 0.82, R, leaf, seed), 0, t, 0)]
    for k in range(2):
        a = r.random() * 6.28
        parts.append((ball(R * 0.62, R * 0.56, R * 0.62, leaf, seed + 9 + k), int(round(math.cos(a) * R * 0.62)), t + int(R * (0.2 + 0.7 * k)), int(round(math.sin(a) * R * 0.62))))
    return pile(*parts)


def pine(seed, size=1.0, leaf="pine", snow="snow"):
    """A fir in steps, snow on every one."""
    r = np.random.default_rng(seed)
    n = int(round(3 + size * 1.6 + r.random()))
    w = int(round(2 + size * 1.5))
    parts, y = [(rod(1, 3, "bark"), 0, 0, 0)], 2
    for i in range(n):
        k = max(0, int(round(w * (1 - i / n))))
        g = np.zeros((2 * k + 1, 2, 2 * k + 1), np.uint8)
        a, b = np.meshgrid(np.arange(2 * k + 1) - k, np.arange(2 * k + 1) - k, indexing="ij")
        m = np.abs(a) + np.abs(b) <= k * 1.45 + 0.2
        g[:, 0][m] = ID[leaf]
        g[:, 1][m & (np.abs(a) + np.abs(b) <= max(0, k - 1) * 1.45 + 0.2)] = ID[leaf]
        if snow:
            lie = m & (r.random(m.shape) < 0.62)
            g[:, 1][lie & (g[:, 1] > 0)] = ID[snow]
            g[:, 0][m & (g[:, 1] == 0) & (r.random(m.shape) < 0.42)] = ID[snow]
        parts.append((g, 0, y, 0))
        y += 2 if i % 2 == 0 or size > 1.2 else 1
    parts.append((rod(1, 1, snow or leaf), 0, y, 0))
    return pile(*parts)


def flat_tree(seed, size=1.0, leaf="leaf4"):
    """The steppe's: a bent stem and a wide flat crown."""
    r = np.random.default_rng(seed)
    t = int(round(3 + 2 * size))
    parts = [(rod(1, t, "bark"), 0, 0, 0), (rod(1, 2, "bark"), 1, t - 1, 0)]
    R = 3.0 * size + r.random()
    parts.append((ball(R, 1.3, R, leaf, seed), 1, t, 0))
    parts.append((ball(R * 0.6, 1.2, R * 0.6, leaf, seed + 3), 0, t + 2, 1))
    return pile(*parts)


def boulder(seed, size=1.0, kind="stone", top=None):
    r = np.random.default_rng(seed)
    m = ball(1.5 * size + r.random(), 1.2 * size + r.random() * 0.7, 1.5 * size + r.random(), kind, seed, rough=0.10, flat=0.35)
    m = m[:, int(m.shape[1] * 0.35):]
    if top:
        up = np.zeros_like(m)
        up[:, :-1] = m[:, 1:]
        m = np.where((m > 0) & (up == 0) & (np.random.default_rng(seed + 1).random(m.shape) < 0.7), ID[top], m).astype(np.uint8)
    return m


def menhir(seed, h=9, kind="rock", rune=None, snow=None):
    """A standing stone, broad at its foot, a mark on it that may glow."""
    r = np.random.default_rng(seed)
    out = np.zeros((3, h, 3), np.uint8)
    for y in range(h):
        out[:, y] = ID[kind]
        if y > h * 0.62:
            out[0 if r.random() < 0.5 else 2, y, :] = 0
        if y == h - 1:
            out[:, y, 0] = 0
    if rune:
        out[1, h // 2:h // 2 + 3, 2] = ID[rune]
        out[2, h // 2:h // 2 + 3, 1] = ID[rune]
    if snow:
        for x in range(3):
            for z in range(3):
                c = np.nonzero(out[x, :, z])[0]
                if len(c):
                    out[x, c[-1], z] = ID[snow]
    return out


def ribs(n=4, h=8, kind="bone"):
    """What is left of something great: ribs that stand in the grass."""
    w = 9
    out = np.zeros((w, h + 1, n * 3), np.uint8)
    for i in range(n):
        z, k = i * 3, h - abs(i - 1)
        for y in range(k):
            t = y / (k - 1)
            o = int(round((1 - math.sin(t * math.pi * 0.62 + 0.55)) * 3.4)) if t > 0.4 else 0
            for s in (0, 1):
                x = min(w // 2, o) if s == 0 else max(w // 2, w - 1 - o)
                out[x, y, z] = ID[kind]
                if y + 1 < h:
                    out[x, y + 1, z] = ID[kind]
    return out


# ------------------------------------------------------------------------------------------------------------------ the three
# where the road runs on each sheet: the gate, three stops and a fire, three times, and the end (units on the picture)
NODES = {
    "wood": [(52, 560), (158, 476), (128, 338), (236, 232), (366, 148), (500, 206), (532, 340), (620, 452), (752, 520), (876, 446), (892, 312), (984, 200), (1112, 142), (1286, 236)],
    "reach": [(52, 96), (164, 160), (140, 300), (254, 398), (372, 496), (506, 446), (524, 308), (634, 214), (764, 128), (884, 196), (908, 330), (1010, 432), (1122, 508), (1290, 400)],
    "cold": [(52, 350), (170, 280), (270, 376), (196, 494), (366, 532), (496, 470), (452, 334), (520, 200), (668, 142), (790, 218), (776, 356), (894, 456), (1044, 498), (1282, 300)],
}
GATE, FIRES, END = 0, (4, 8, 12), 13                         # which of the nodes are no stops


def wood():
    """The Waking Wood: green hills, a river with two bridges, old broad trees, here and there one that has turned."""
    L = Land("wood", NODES["wood"], 11)
    n1, n2 = L.field(300, 1), L.field(90, 2)
    near = smooth(26, 120, L.road)
    river, _ = curve([(470, -120), (436, 40), (432, 150), (392, 262), (352, 380), (366, 500), (300, 620), (270, 760)], 40)
    from scipy.spatial import cKDTree
    d, _i = cKDTree(np.column_stack([river[:, 0], river[:, 1] / EYE.sin])).query(np.column_stack([L.px.ravel(), L.py.ravel() / EYE.sin]))
    wet = d.reshape(L.px.shape).astype(np.float32) + 10 * (L.field(40, 7) - 0.5)
    lake = np.hypot((L.px - 1010) / 1.6, (L.py - 420) / EYE.sin * 1.05) + 60 * (L.field(120, 8) - 0.5)
    wet = np.minimum(wet, lake - 62 + 20)
    far = smooth(200, -40, L.py)                            # the hills rise away from who looks
    h = H0 + near * (9.0 * smooth(0.42, 0.95, n1) + 5 * smooth(0.5, 1.0, n2) - 1.0 + 7 * far)
    h = np.where(wet < 46, np.minimum(h, H0 + (h - H0) * smooth(20, 46, wet)), h)
    water = wet < 20
    h = np.where(water, H0 - 2, h)
    pathw = L.road + 7 * (L.field(26, 3) - 0.5)
    k = lambda c, a, b: np.where(c, a, b)
    top = np.full(L.px.shape, ID["grass"])
    top = k(n2 > 0.60, ID["moss"], top)
    top = k((L.stop < 58) | (L.road < 34), ID["glade"], top)
    top = k(pathw < 17, ID["rim"], top)
    top = k(pathw < 12.5, ID["path"], top)
    top = k(water, ID["water"], top)
    under = k(water, ID["earth"], np.full(L.px.shape, ID["earth"]))
    L.ground(h, top, under)
    bridges(L, water & (L.road < 15))
    plazas(L, "slab", "rim")
    # the wood itself: thick where nobody walks
    room = (L.road > 34) & (L.stop > 56) & (wet > 30)
    want = np.where(room, 0.25 + 0.75 * smooth(0.30, 0.62, L.field(150, 5)), 0) * smooth(30, 62, L.road)
    apart = 26 + 22 * L.field(200, 6)
    for i, (x, z) in enumerate(L.places(want, apart, 1)):
        big = apart[x, z] / 30.0 * (0.8 + 0.5 * L.rng.random())
        leaf = "leaf3" if L.rng.random() < 0.07 else "leaf2" if L.rng.random() < 0.45 else "leaf"
        L.stamp(x, z, L.h[x, z], oak(i, big, leaf, "birch" if L.rng.random() < 0.10 else "bark"), i % 4)
    free = np.where((L.road > 24) & (L.stop > 50) & (wet > 26), 1.0, 0)
    for i, (x, z) in enumerate(L.places(free, np.full(L.px.shape, 85.0), 2)):
        if L.grid[x, L.h[x, z], z] == 0:
            L.stamp(x, z, L.h[x, z], boulder(i, 0.7 + L.rng.random() * 0.8, "stone", "moss"), i % 4)
    dots(L, free, ("bloom", "straw", "cap", "cloth"), 24, 3)
    lamps(L)
    return L


def bridges(L, over):
    """Planks where the road crosses water, a rail at each side."""
    xs, zs = np.nonzero(over)
    for x, z in zip(xs, zs):
        L.grid[x, H0 - 1, z] = ID["plank"]
        L.grid[x, H0 - 2, z] = 0 if L.road[x, z] < 11 else ID["wood"]
        if L.road[x, z] > 11 and (x + z) % 3 == 0:
            L.box(x, H0, z, x + 1, H0 + 2, z + 1, "wood")
        L.h[x, z] = H0


def plazas(L, stones, rim):
    """A round of laid stone at every stop and every fire, and a wide one at the road's end."""
    d, w = L.stop + 2.5 * (L.field(16, 9) - 0.5), L.which
    for i in range(1, len(L.nodes)):
        r = 44 if i == END else 30 if i in FIRES else 31
        m = (w == i) & (d < r)
        xs, zs = np.nonzero(m)
        for x, z in zip(xs, zs):
            q = L.stop[x, z]
            L.box(x, H0 - 1, z, x + 1, TOPS, z + 1, None)
            L.grid[x, H0 - 1, z] = ID[rim if q > r - 6 else stones if (q > r - 12 or i == END) else "path" if i not in FIRES else "earth"]
            L.h[x, z] = H0


def dots(L, free, kinds, apart, seed):
    """Small bright things in the grass."""
    for i, (x, z) in enumerate(L.places(free, np.full(L.px.shape, float(apart)), 30 + seed)):
        y = L.h[x, z]
        if L.grid[x, y, z] == 0:
            L.grid[x, y, z] = ID[kinds[int(L.rng.integers(len(kinds)))]]


def lamps(L):
    """The land's own lamps stand by the road, two to a leg."""
    e = EYE
    for i in range(len(L.nodes) - 1):
        for t in (0.36, 0.68):
            k = int(np.argmin(np.abs(L.of - (i + t))))
            p, q = L.line[k], L.line[min(k + 3, len(L.line) - 1)]
            dx, dy = q[0] - p[0], (q[1] - p[1]) / e.sin
            n = math.hypot(dx, dy) + 1e-6
            s = 1 if (i + int(t * 10)) % 2 else -1
            x, z = L.cell(p[0] - dy / n * 24 * s, p[1] + dx / n * 24 * s * e.sin)
            y = L.h[x, z]
            if L.grid[x, y - 1, z] == ID["water"]:
                continue
            L.box(x - 1, y, z - 1, x + 2, y + 6, z + 2, None)
            L.box(x, y, z, x + 1, y + 3, z + 1, "wood")
            L.put(x, y + 3, z, "lamp")
            L.put(x, y + 4, z, "wood")
            L.lamps.append((x + 0.5, y + 3.0, z + 0.5, 0.9, 0.55, 0.18, 7.0))


LANDS = {"wood": wood}


def view(rgba, glow, sat=1.10, k=0.55):
    out = bloom(rgba, glow, 7.0, k)[..., :3]
    m = out.mean(axis=2, keepdims=True)
    out = np.clip(m + (out - m) * sat, 0, 1)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8))



# ------------------------------------------------------------------------------------------------------- the pieces that stand on it
class Vox:
    """A piece of blocks: x to the right, y up, z toward who looks; 0, 0, 0 is the middle of its foot."""
    R, T = 15, 34

    def __init__(self):
        self.g = np.zeros((2 * self.R + 1, self.T, 2 * self.R + 1), np.uint8)
        self.lamps = []

    def set(self, x, y, z, kind):
        x, y, z = int(round(x)) + self.R, int(round(y)), int(round(z)) + self.R
        if 0 <= x < self.g.shape[0] and 0 <= y < self.T and 0 <= z < self.g.shape[2]:
            self.g[x, y, z] = ID[kind] if kind else 0

    def box(self, x0, y0, z0, x1, y1, z1, kind):
        """From one corner to the other, both in it."""
        a, b = sorted((int(x0), int(x1))), sorted((int(z0), int(z1)))
        y0, y1 = sorted((int(y0), int(y1)))
        self.g[max(0, a[0] + self.R):max(0, a[1] + self.R + 1), max(0, y0):max(0, y1 + 1), max(0, b[0] + self.R):max(0, b[1] + self.R + 1)] = ID[kind] if kind else 0

    def disc(self, r, y, kind, x=0, z=0, inner=-1.0, k=1.0):
        for i in range(-self.R, self.R + 1):
            for j in range(-self.R, self.R + 1):
                d = math.hypot(i - x, (j - z) / k)
                if inner < d <= r:
                    self.set(i, y, j, kind)

    def ball(self, x, y, z, rx, ry, rz, kind, seed=0, rough=0.0):
        rng = np.random.default_rng(seed)
        for i in range(int(-rx) - 1, int(rx) + 2):
            for j in range(int(-ry) - 1, int(ry) + 2):
                for k in range(int(-rz) - 1, int(rz) + 2):
                    if math.sqrt((i / rx) ** 2 + (j / ry) ** 2 + (k / rz) ** 2) + rough * (rng.random() - 0.5) <= 1.0:
                        self.set(x + i, y + j, z + k, kind)

    def rod(self, a, b, kind, w=0):
        """A straight run of blocks from a to b."""
        n = int(max(abs(p - q) for p, q in zip(a, b))) * 2 + 1
        for i in range(n + 1):
            t = i / n
            p = [q + (s - q) * t for q, s in zip(a, b)]
            if w:
                self.box(round(p[0]), round(p[1]), round(p[2]), round(p[0]) + w, round(p[1]) + w, round(p[2]) + w, kind)
            else:
                self.set(*p, kind)

    def lamp(self, x, y, z, colour=(1.0, 0.55, 0.18), reach=11.0, k=1.0):
        self.lamps.append((x + self.R + 0.5, y + 0.5, z + self.R + 0.5, colour[0] * k, colour[1] * k, colour[2] * k, reach))

    def fire(self, x, y, z, s=1.0):
        """A small fire: coals, a tongue, a white heart."""
        for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            self.set(x + i, y, z + j, "ember")
        h = int(round(4 * s))
        for q in range(h):
            r = 1 if q < h * 0.45 else 0
            for i in range(-r, r + 1):
                for j in range(-r, r + 1):
                    if abs(i) + abs(j) <= r:
                        self.set(x + i, y + 1 + q, z + j, "fire")
        self.set(x + 1, y + h, z, "fire")
        self.lamp(x, y + 2, z, k=1.0, reach=12 * s)


BASE = 2                                                    # a piece stands on a round of two blocks: what is on it begins here


def base(v, ring, top="slab", r=11.4):
    """The round it stands on: laid stone, and a ring that says what kind of place it is before the thing itself is made out."""
    v.disc(r, 0, "dark")
    v.disc(r, 1, ring, inner=r - 2.2)
    v.disc(r - 2.2, 1, top)
    return v


def banner(v, x, y, z, h, w, drop, cloth, mark=None):
    """A pole with a cloth that hangs from a bar."""
    v.box(x, y, z, x, y + h, z, "wood")
    v.set(x, y + h + 1, z, "gold")
    v.box(x, y + h - 1, z, x + w, y + h - 1, z + 0, "wood")
    for i in range(1, w + 1):
        long = drop - (2 if i in (1, w) else 0) + (0 if i != (w + 1) // 2 else 1)
        v.box(x + i, y + h - 1 - long, z, x + i, y + h - 2, z, cloth)
    if mark:
        for i, j in mark:
            v.set(x + 1 + i, y + h - 3 - j, z, "cloth")


SKULL = [(1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (0, 2), (2, 2), (4, 2), (0, 3), (1, 3), (2, 3), (3, 3), (4, 3), (1, 4), (3, 4)]


def skull(v, x, y, z, s=1, eyes="eye", horns=None, jaw=True, kind="bone"):
    """A block skull that looks this way: brow, sockets with a light in them, teeth. s: 1 is nine blocks wide."""
    w, h, d = 4 * s, 5 * s, 3 * s
    v.box(x - w, y + 3, z - d, x + w, y + 3 + h, z + d, kind)
    v.box(x - w + 1, y + 3 + h + 1, z - d + 1, x + w - 1, y + 3 + h + 1, z + d - 1, kind)
    for i in (-1, 1):
        v.box(x + i * (w - 2) - 1, y + 5, z + d, x + i * (w - 2) + 1, y + 7, z + d, "black")
        v.box(x + i * (w - 2) - 1, y + 5, z + d - 1, x + i * (w - 2) + 1, y + 7, z + d - 1, "black")
        v.set(x + i * (w - 2), y + 6, z + d, eyes)
        v.set(x + i * (w - 2) - i, y + 6, z + d, eyes)
        v.set(x + i * w, y + 3, z + d, None)
    v.set(x, y + 4, z + d, "black")
    if jaw:
        v.box(x - w + 1, y, z - d + 2, x + w - 1, y + 2, z + d - 1, kind)
        for i in range(-w + 1, w):
            v.set(x + i, y + 2, z + d - 1, "black" if i % 2 else kind)
            v.set(x + i, y + 1, z + d - 1, kind if i % 2 == 0 else "black")
    v.lamp(x, y + 6, z + d + 2, (1.0, 0.25, 0.12), 7, 0.7)
    if horns:
        for i in (-1, 1):
            a = [(w + 1, 7), (w + 2, 8), (w + 3, 9), (w + 3, 10), (w + 3, 11), (w + 2, 12)] if horns == "up" else [(w + 1, 7), (w + 2, 7), (w + 3, 6), (w + 3, 5), (w + 3, 4), (w + 2, 3)]
            for k, (p, q) in enumerate(a):
                v.box(x + i * p, y + q, z - 1, x + i * p, y + q + (1 if k < 3 else 0), z + (1 if k < 3 else 0), "gold" if k > 3 else kind)


def p_fight():
    v = base(Vox(), "red", "path")
    banner(v, -6, BASE, -4, 21, 8, 13, "red", SKULL)
    # a sword in the ground and a round shield against it
    v.box(6, BASE, 3, 7, BASE + 9, 3, "iron")
    v.box(3, BASE + 10, 3, 10, BASE + 10, 3, "gold")
    v.box(6, BASE + 11, 3, 7, BASE + 13, 3, "wood")
    v.box(6, BASE + 14, 3, 7, BASE + 14, 3, "gold")
    for i in range(-4, 5):
        for j in range(0, 9):
            d = math.hypot(i, j - 4)
            if d <= 4.4:
                v.set(-2 + i, BASE + j, 6, "gold" if d > 3.4 or d < 1.2 else "blue" if (i * (j - 4) > 0) else "cloth")
                v.set(-2 + i, BASE + j, 5, "wood")
    return v


def p_elite():
    v = base(Vox(), "red", "dark")
    v.box(0, BASE, -1, 0, BASE + 9, -1, "wood")
    skull(v, 0, BASE + 9, 0, 1, "eye", "up")
    for a, b in (((-8, 2, 6), (-3, 3, 8)), ((4, 2, 8), (8, 2, 4)), ((-8, 2, -1), (-6, 6, 1))):
        v.rod(a, b, "bone")
    v.box(-2, BASE + 6, 1, 2, BASE + 8, 1, "red")
    return v


def p_mini():
    v = base(Vox(), "red", "dark")
    v.ball(0, BASE, 0, 8, 3, 7, "dark", 3, 0.3)
    skull(v, 0, BASE + 2, 1, 1, "eye", "up")
    for i in range(-4, 5):                                  # a crown of iron and gold
        v.set(i, BASE + 12, 4, "gold")
        if i % 2 == 0:
            v.box(i, BASE + 13, 4, i, BASE + (15 if i % 4 == 0 else 14), 4, "gold")
    for z in range(-2, 4):
        for i in (-4, 4):
            v.set(i, BASE + 12, z, "gold")
    v.fire(-9, BASE, 5, 0.9)
    v.fire(9, BASE, 5, 0.9)
    return v


def p_boss():
    """The road's end: a gate of dark stone shaped to a skull's mouth, fire on both sides, banners."""
    v = base(Vox(), "violet", "dark", 14.4)
    v.box(-10, BASE, -5, 10, BASE + 13, 1, "dark")
    v.box(-12, BASE, -6, -9, BASE + 18, 2, "dark")
    v.box(9, BASE, -6, 12, BASE + 18, 2, "dark")
    for x in (-12, -9, 9, 12):
        v.box(x, BASE + 19, -6, x, BASE + 20, 2, "dark")
    skull(v, 0, BASE + 12, 0, 1, "void", "up", jaw=False)
    v.box(-4, BASE, 1, 4, BASE + 9, 1, "black")
    v.box(-4, BASE, 0, 4, BASE + 9, 0, "void")
    v.box(-3, BASE + 10, 1, 3, BASE + 10, 1, "black")
    v.box(-3, BASE + 10, 0, 3, BASE + 10, 0, "void")
    v.box(-4, BASE, 1, 4, BASE + 9, 1, None)
    v.box(-3, BASE + 10, 1, 3, BASE + 10, 1, None)
    for i in range(-4, 5, 2):
        v.box(i, BASE + 8, 1, i, BASE + 10, 1, "bone")
    v.lamp(0, BASE + 5, 5, (0.7, 0.3, 1.0), 14, 1.2)
    for x in (-10, 10):
        v.box(x - 1, BASE + 6, 3, x + 1, BASE + 15, 3, "red")
        v.box(x, BASE + 5, 3, x, BASE + 5, 3, "red")
        v.set(x, BASE + 11, 3, "gold")
        v.set(x, BASE + 12, 3, "gold")
        v.fire(x, BASE, 8, 1.1)
    return v


def p_fork():
    v = base(Vox(), "gold", "path")
    v.box(0, BASE, 0, 1, BASE + 22, 1, "bark")
    v.box(-1, BASE, -1, 2, BASE + 1, 2, "stone")

    def board(y, way, cloth):
        for q in range(5):
            tip = 2 - abs(q - 2)
            a, b = (-3, 9 + tip) if way > 0 else (-8 - tip, 4)
            v.box(a, y + q, 2, b, y + q, 3, "plank")
            v.set(a if way > 0 else b, y + q, 3, "wood")
        for i in range(0, 5):
            v.set(1 + i if way > 0 else 0 - i, y + 2, 3, cloth)
    board(BASE + 15, 1, "dark")
    board(BASE + 8, -1, "dark")
    v.set(0, BASE + 23, 0, "gold")
    v.set(1, BASE + 23, 1, "gold")
    v.box(-7, BASE, 5, -5, BASE, 7, "leaf")
    v.box(6, BASE, -5, 8, BASE + 1, -3, "stone")
    return v


def tent(v, x, z, w, h, d, cloth, trim, open_=True):
    """A ridge tent that opens this way."""
    for i in range(-w, w + 1):
        top = int(round(h * (1 - abs(i) / (w + 0.6))))
        for k in range(-d, d + 1):
            v.box(x + i, BASE, z + k, x + i, BASE + top, z + k, cloth if (k - d) % 4 or k == d else trim)
    for y in range(h):
        i = int(round((w + 0.6) * (1 - y / h) * 0.42))
        if open_ and y < h * 0.72:
            v.box(x - i, BASE + y, z + d, x + i, BASE + y, z + d, "black")
            v.box(x - i, BASE + y, z + d - 1, x + i, BASE + y, z + d - 1, "black")
    v.box(x, BASE + h, z - d - 1, x, BASE + h + 1, z + d + 1, "wood")


def chest(v, x, y, z, w=3, open_=False, band="gold"):
    v.box(x - w, y, z - 2, x + w, y + 3, z + 2, "wood")
    v.box(x - w, y + 4, z - 2, x + w, y + 5, z + 2, "plank")
    for i in (-w, w):
        v.box(x + i, y, z - 2, x + i, y + 5, z + 2, band)
    v.box(x - w, y + 3, z + 2, x + w, y + 3, z + 2, band)
    v.box(x - 1, y + 2, z + 2, x + 1, y + 4, z + 3, band)
    v.set(x, y + 3, z + 3, "black")


def p_camp():
    """The sleepers: hide tents round a cold fire, a chest between them."""
    v = base(Vox(), "gold", "glade")
    tent(v, -4, -3, 6, 12, 4, "bark", "straw")
    chest(v, 5, BASE, 4, 3)
    v.box(-7, BASE, 6, -5, BASE, 8, "stone")
    v.set(-6, BASE + 1, 7, "dark")
    for k, (x, y) in enumerate(((3, 14), (5, 17), (8, 20))):          # somebody snores
        s = 1 + (k > 0) + (k > 1)
        for i in range(s + 1):
            v.set(x + i, BASE + y + s, -2, "cloth")
            v.set(x + i, BASE + y, -2, "cloth")
            v.set(x + i, BASE + y + i, -2, "cloth")
    return v


def p_seam():
    """The old mine: a timbered hole in the rock, rails out of it, a cart of ore."""
    v = base(Vox(), "gold", "path")
    v.ball(0, BASE, -4, 11, 17, 6, "rock", 5, 0.25)
    v.box(-15, 0, -15, 15, 33, -11, None)
    v.box(-6, BASE, -4, 6, BASE + 11, 4, "rock")
    v.box(-5, BASE, 0, 5, BASE + 10, 4, "black")
    v.box(-6, BASE, 4, -5, BASE + 10, 5, "wood")
    v.box(5, BASE, 4, 6, BASE + 10, 5, "wood")
    v.box(-7, BASE + 10, 4, 7, BASE + 11, 5, "plank")
    v.box(-4, BASE, 4, 4, BASE + 9, 5, None)
    for x in (-3, 3):
        v.box(x, BASE, 2, x, BASE, 10, "iron")
    for z in (5, 8):
        v.box(-4, 1, z, 4, 1, z, "wood")
    v.box(-3, BASE + 2, 5, 3, BASE + 5, 9, "iron")
    v.box(-2, BASE + 5, 6, 2, BASE + 6, 8, "gold")
    v.set(0, BASE + 7, 7, "gold")
    v.set(-1, BASE + 7, 6, "gold")
    for x in (-3, 3):
        for z in (5, 9):
            v.box(x, BASE, z, x, BASE + 1, z, "dark")
    v.set(-7, BASE + 8, 6, "lamp")
    v.lamp(-7, BASE + 8, 8, reach=9)
    for q in ((-8, 9, 0), (8, 7, 1), (6, 13, 0), (-4, 15, 1)):
        v.set(q[0], BASE + q[1], q[2] + 1, "gold")
    return v


def p_ruin():
    """A broken tower: courses of stone, a torn top, a light in its window."""
    v = base(Vox(), "gold", "glade")
    rng = np.random.default_rng(7)
    for x in range(-7, 8):
        for z in range(-7, 8):
            d = math.hypot(x, z)
            if 4.6 < d <= 7.3:
                a = math.atan2(z, x)
                h = 17 + 5.5 * math.sin(a * 1.0 + 3.6) + rng.integers(0, 2)
                v.box(x, BASE, z, x, BASE + int(h), z, "slab")
    v.disc(4.8, BASE + 11, "plank")
    v.box(-1, BASE, 4, 1, BASE + 5, 8, "black")
    v.box(-1, BASE + 12, 5, 0, BASE + 14, 8, "lamp")
    v.lamp(0, BASE + 13, 10, reach=10)
    v.box(-2, BASE + 11, 7, 2, BASE + 11, 8, "wood")
    chest(v, 0, BASE + 12, 0, 2)
    for x, z, h in ((8, 5, 2), (9, 6, 1), (6, 8, 1), (-9, 3, 1), (-8, 5, 2)):
        v.box(x, BASE, z, x + 1, BASE + h, z + 1, "slab")
    for q in ((-7, 5, 2), (-6, 9, 3), (-7, 11, 1), (5, 8, 4), (6, 6, 3)):
        v.box(q[0], BASE + q[1] - 2, q[2] + 1, q[0], BASE + q[1], q[2] + 1, "leaf")
    return v


def p_stones():
    """Five tall stones in a ring, a tune written on them in light."""
    v = base(Vox(), "gold", "glade")
    for i in range(5):
        a = math.radians(-90 + 72 * i)
        x, z, h = int(round(7.6 * math.cos(a))), int(round(7.0 * math.sin(a))), (17, 14, 12, 13, 15)[i]
        for y in range(h):
            w = 1 if y < h - 2 else 0
            v.box(x - 1, BASE + y, z - 1, x + w, BASE + y, z + w, "rock")
        for k in range(3):
            v.set(x - (k % 2), BASE + h - 5 - k, z + 1, "rune")
        v.set(x + 1, BASE + h - 7, z, "rune")
        v.lamp(x, BASE + h - 6, z + 3, (0.2, 1.0, 0.9), 6, 0.6)
    v.disc(3.4, 1, "rune", inner=2.2)
    v.disc(1.2, 1, "rune")
    v.lamp(0, BASE + 2, 0, (0.2, 1.0, 0.9), 9, 0.7)
    return v


def p_fox():
    """A fox that sits with a lantern in its mouth and looks back."""
    v = base(Vox(), "gold", "glade")
    v.box(-3, BASE + 2, -5, 3, BASE + 8, 2, "fur")          # the body, upright
    v.box(-2, BASE + 9, -3, 2, BASE + 10, 2, "fur")
    v.box(-2, BASE + 3, 3, 2, BASE + 8, 3, "cloth")
    v.box(-3, BASE, 1, -2, BASE + 4, 4, "fur")
    v.box(2, BASE, 1, 3, BASE + 4, 4, "fur")
    for x in (-3, 2):
        v.box(x, BASE, 3, x + 1, BASE + 1, 5, "dark")
    v.box(-4, BASE + 10, -2, 4, BASE + 16, 4, "fur")        # the head
    v.box(-4, BASE + 10, 4, -2, BASE + 12, 4, "cloth")
    v.box(2, BASE + 10, 4, 4, BASE + 12, 4, "cloth")
    v.box(-1, BASE + 10, 5, 1, BASE + 12, 7, "cloth")
    v.box(-1, BASE + 12, 5, 1, BASE + 12, 7, "fur")
    v.set(0, BASE + 12, 8, "black")
    v.set(0, BASE + 12, 7, "black")
    for x in (-3, 3):
        v.box(x, BASE + 13, 4, x, BASE + 14, 4, "black")
        v.box(x - 1, BASE + 17, 0, x + 1, BASE + 18, 1, "fur")
        v.box(x, BASE + 19, 0, x, BASE + 20, 1, "dark")
    for i, (x, y, z) in enumerate(((5, 2, -4), (7, 3, -4), (9, 4, -3), (10, 6, -3), (10, 8, -3), (9, 10, -3))):
        v.box(x - 1, BASE + y - 1, z - 1, x + 1, BASE + y + 1, z + 1, "cloth" if i > 3 else "fur")
    v.box(-1, BASE + 9, 7, 1, BASE + 9, 7, "iron")          # the lantern
    v.box(-2, BASE + 4, 6, 2, BASE + 8, 9, "iron")
    v.box(-1, BASE + 4, 6, 1, BASE + 7, 9, "lamp")
    v.box(-2, BASE + 5, 7, 2, BASE + 7, 8, "lamp")
    v.lamp(0, BASE + 6, 11, reach=12, k=1.2)
    return v


def p_event():
    """Somebody waits under a lantern, hood up."""
    v = base(Vox(), "blue", "path")
    v.box(5, BASE, -2, 6, BASE + 19, -1, "wood")
    v.box(0, BASE + 19, -2, 6, BASE + 19, -1, "wood")
    v.box(0, BASE + 17, -1, 0, BASE + 18, -1, "iron")
    v.box(-1, BASE + 13, -2, 1, BASE + 16, 0, "lamp")
    v.box(-1, BASE + 16, -2, 1, BASE + 16, 0, "iron")
    v.box(-1, BASE + 12, -2, 1, BASE + 12, 0, "iron")
    v.lamp(0, BASE + 14, 3, reach=15, k=1.25)
    for y in range(0, 11):                                  # the cloak
        r = 4.2 - y * 0.16
        v.ball(-4, BASE + y, 3, r, 0.6, r * 0.8, "blue")
    v.ball(-4, BASE + 13, 3, 3.4, 3.4, 3.2, "blue")
    v.box(-5, BASE + 11, 5, -3, BASE + 14, 6, "black")
    v.set(-5, BASE + 13, 6, "lamp")
    v.set(-3, BASE + 13, 6, "lamp")
    v.box(-5, BASE + 1, 6, -3, BASE + 9, 6, "violet")
    v.box(0, BASE, 5, 0, BASE + 14, 5, "bark")
    v.box(-1, BASE + 6, 5, 0, BASE + 7, 5, "straw")
    return v


def wheel(v, x, z, r=3):
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            d = math.hypot(i, j)
            if d <= r + 0.3 and (d > r - 1.0 or i == 0 or j == 0):
                v.set(x + i, BASE + r + j, z, "gold" if d < 0.9 else "wood")


def p_trader():
    """The cart: a striped roof, crates and jars, two wheels, a lamp."""
    v = base(Vox(), "gold", "path")
    v.box(-8, BASE + 4, -4, 8, BASE + 5, 4, "plank")
    v.box(-8, BASE + 6, -4, 8, BASE + 7, -4, "wood")
    for x in (-8, 8):
        v.box(x, BASE + 4, -4, x, BASE + 15, -4, "wood")
        v.box(x, BASE + 4, 4, x, BASE + 14, 4, "wood")
    for i in range(-10, 11):                                # the awning falls toward who comes
        c = "red" if (i + 10) // 3 % 2 == 0 else "cloth"
        for z in range(-6, 7):
            v.box(i, BASE + 17 - (z + 6) // 4, z, i, BASE + 18 - (z + 6) // 4, z, c)
        v.box(i, BASE + (12 if (i + 10) % 3 == 1 else 13), 7, i, BASE + 15, 7, c)
    wheel(v, -5, 5)
    wheel(v, 5, 5)
    v.box(-7, BASE + 6, -2, -4, BASE + 9, 2, "wood")
    v.box(-6, BASE + 10, -1, -5, BASE + 10, 1, "cap")
    v.box(-2, BASE + 6, 0, 0, BASE + 9, 2, "blue")
    v.box(-1, BASE + 10, 1, -1, BASE + 10, 1, "wood")
    v.box(2, BASE + 6, 0, 4, BASE + 8, 2, "violet")
    v.set(3, BASE + 9, 1, "cloth")
    v.box(5, BASE + 6, 0, 7, BASE + 7, 3, "gold")
    v.set(6, BASE + 8, 1, "gold")
    v.box(9, BASE + 9, 5, 10, BASE + 11, 6, "lamp")
    v.lamp(9, BASE + 10, 8, reach=9)
    return v


def candle(v, x, y, z, h):
    v.box(x, y, z, x + 1, y + h, z + 1, "cloth")
    v.set(x, y + h + 1, z, "lamp")
    v.set(x, y + h + 2, z, "fire")
    v.lamp(x, y + h + 2, z + 2, reach=6, k=0.7)


def p_shrine():
    """A spring between stones: clear water that shines, candles, a stone with a hand's mark."""
    v = base(Vox(), "rune", "slab")
    v.box(-5, BASE, -6, 5, BASE + 15, -4, "slab")
    v.box(-4, BASE + 16, -6, 4, BASE + 17, -4, "slab")
    v.box(-7, BASE, -6, -6, BASE + 9, -4, "rock")
    v.box(6, BASE, -6, 7, BASE + 11, -4, "rock")
    for i, j in ((0, 5), (-1, 4), (1, 4), (-2, 3), (2, 3), (0, 3), (0, 1), (-1, 2), (1, 2), (0, 7), (-3, 5), (3, 5)):
        v.set(i, BASE + 5 + j, -3, "rune")
    v.lamp(0, BASE + 9, 0, (0.2, 1.0, 0.9), 10, 0.8)
    v.disc(5.6, BASE, "slab", z=2)
    v.disc(5.6, BASE + 1, "slab", z=2, inner=4.2)
    v.disc(4.2, BASE + 1, "water", z=2)
    v.disc(1.6, BASE + 1, "rune", z=2)
    candle(v, -8, BASE, 1, 5)
    candle(v, -6, BASE, 6, 3)
    candle(v, 7, BASE, 2, 6)
    candle(v, 5, BASE, 7, 3)
    v.box(-7, BASE + 1, -3, -6, BASE + 2, -3, "leaf")
    v.box(4, BASE + 13, -3, 5, BASE + 15, -3, "leaf")
    return v


def p_night():
    """A camp of their own: a tent, a fire that burns, a log to sit on, the moon over it."""
    v = base(Vox(), "blue", "glade")
    tent(v, -4, -4, 6, 11, 4, "blue", "cloth")
    v.box(-6, BASE, -1, -2, BASE + 1, 0, "black")
    v.fire(5, BASE, 4, 1.5)
    for a in range(6):
        t = a * math.pi / 3
        v.set(5 + 2.6 * math.cos(t), BASE, 4 + 2.6 * math.sin(t), "stone")
    v.box(-6, BASE, 6, 0, BASE + 1, 7, "wood")
    for i in range(-5, 6):                                  # the moon, a sickle
        for j in range(-5, 6):
            if math.hypot(i, j) <= 4.6 and math.hypot(i - 2.4, j - 1.2) > 4.0:
                v.set(7 + i, BASE + 20 + j, -5, "lamp")
    return v


def p_unknown():
    """Nobody has told: a stone with a question cut into it, mist round its foot."""
    v = base(Vox(), "stone", "dark")
    v.box(-6, BASE, -2, 6, BASE + 16, 2, "rock")
    v.box(-5, BASE + 17, -2, 5, BASE + 18, 2, "rock")
    q = ["01110", "11011", "00011", "00110", "01100", "01100", "00000", "01100", "01100"]
    for j, row in enumerate(q):
        for i, c in enumerate(row):
            if c == "1":
                v.box(-5 + 2 * i, BASE + 16 - 1.6 * j, 3, -4 + 2 * i, BASE + 16 - 1.6 * j + 1, 3, "lamp")
    v.lamp(0, BASE + 9, 8, (1.0, 0.8, 0.4), 9, 0.5)
    for k, (x, z, r) in enumerate(((-7, 6, 3.4), (-2, 8, 3.0), (4, 7, 3.6), (9, 3, 3.0), (-10, 1, 2.6))):
        v.ball(x, BASE + 1, z, r, r * 0.6, r * 0.8, "snow", k, 0.2)
    return v


def p_quiet():
    """Too quiet: a bush, and eyes in it."""
    v = base(Vox(), "red", "moss")
    v.ball(0, BASE + 5, 0, 9, 8, 8, "leaf2", 3, 0.28)
    v.ball(-6, BASE + 3, 4, 5, 5, 4, "leaf2", 5, 0.25)
    v.ball(6, BASE + 4, 3, 5, 6, 4, "leaf2", 6, 0.25)
    v.box(-5, BASE + 5, 7, 5, BASE + 9, 10, "black")
    for x in (-3, 2):
        v.box(x, BASE + 6, 10, x + 1, BASE + 8, 11, "eye")
    v.set(-3, BASE + 8, 11, "black")
    v.set(3, BASE + 8, 11, "black")
    v.lamp(0, BASE + 7, 14, (1.0, 0.2, 0.1), 8, 0.7)
    v.rod((7, BASE + 8, 6), (12, BASE + 16, 8), "iron")
    v.set(12, BASE + 17, 8, "iron")
    return v


def p_place():
    """Something to find: a bound chest."""
    v = base(Vox(), "gold", "glade")
    chest(v, 0, BASE, 0, 6)
    v.box(-6, BASE + 4, -4, 6, BASE + 6, 3, "plank")
    v.box(-6, BASE, -4, 6, BASE + 4, 3, "wood")
    v.box(-5, BASE + 7, -3, 5, BASE + 8, 2, "plank")
    for x in (-6, 0, 6):
        v.box(x, BASE, 4, x, BASE + 6, 4, "gold")
        v.box(x, BASE + 7, -3, x, BASE + 8, 3, "gold")
        v.set(x, BASE + 7, 3, "gold")
    v.box(-6, BASE + 4, 4, 6, BASE + 4, 4, "gold")
    v.box(-2, BASE + 3, 5, 2, BASE + 6, 5, "gold")
    v.set(0, BASE + 4, 5, "black")
    v.set(0, BASE + 5, 5, "black")
    return v


def p_road():
    """The way on: an open gate of wood, the road through it."""
    v = base(Vox(), "gold", "path")
    for x in (-7, 6):
        v.box(x, BASE, -1, x + 1, BASE + 16, 0, "bark")
        v.box(x - 1, BASE, -2, x + 2, BASE + 1, 1, "stone")
    v.box(-9, BASE + 17, -1, 9, BASE + 18, 0, "wood")
    v.box(-8, BASE + 13, -1, 8, BASE + 13, 0, "wood")
    for x in (-4, 4):
        v.set(x, BASE + 12, 0, "iron")
        v.box(x - 1, BASE + 9, -1, x + 1, BASE + 11, 1, "lamp")
        v.lamp(x, BASE + 10, 4, reach=9)
    for i in range(4):
        v.box(-3 + (i % 2), 1, -8 + 5 * i, 3 - (i % 2), 1, -6 + 5 * i, "slab")
    return v


def p_band():
    """One of the band has something to show: an open book, a star that rises off it."""
    v = base(Vox(), "blue", "slab")
    v.box(-8, BASE, -5, 8, BASE + 1, 5, "red")
    for i in range(0, 8):
        y = BASE + 2 + (1 if 1 < i < 6 else 0) + (1 if 2 < i < 5 else 0)
        v.box(i, BASE + 2, -4, i, y, 4, "cloth")
        v.box(-i, BASE + 2, -4, -i, y, 4, "cloth")
    for z in (-2, 0, 2):
        v.box(2, BASE + 5, z, 5, BASE + 5, z, "dark")
        v.box(-5, BASE + 5, z, -2, BASE + 5, z, "dark")
    for i in range(-6, 7):                                  # four points, a broad heart
        for j in range(-6, 7):
            if abs(i) + abs(j) <= 3 or min(abs(i), abs(j)) == 0 or (min(abs(i), abs(j)) == 1 and max(abs(i), abs(j)) <= 3):
                v.box(i, BASE + 16 + j, -1, i, BASE + 16 + j, 0 if abs(i) + abs(j) > 2 else 1, "lamp" if abs(i) + abs(j) <= 4 else "gold")
    v.lamp(0, BASE + 12, 3, reach=13, k=1.0)
    return v


def p_gate():
    """Where a land begins: two old stones, a lintel, light through them."""
    v = base(Vox(), "gold", "path")
    for x in (-7, 5):
        v.box(x, BASE, -2, x + 2, BASE + 14, 1, "stone")
        v.box(x, BASE + 3, 1, x + 1, BASE + 5, 1, "leaf")
    v.box(-9, BASE + 15, -2, 9, BASE + 17, 1, "slab")
    v.box(-4, BASE + 18, -1, 4, BASE + 18, 0, "slab")
    v.box(-2, BASE + 14, 1, 2, BASE + 17, 2, "gold")
    v.box(-1, BASE + 15, 2, 1, BASE + 16, 2, "lamp")
    v.lamp(0, BASE + 14, 5, reach=11)
    return v


PIECES = {"fight": p_fight, "elite": p_elite, "mini": p_mini, "boss": p_boss, "fork": p_fork, "camp": p_camp, "seam": p_seam, "ruin": p_ruin, "stones": p_stones, "fox": p_fox,
          "event": p_event, "trader": p_trader, "shrine": p_shrine, "night": p_night, "unknown": p_unknown, "quiet": p_quiet, "place": p_place, "road": p_road, "band": p_band, "gate": p_gate}
STAND = Eye(26, 33)                                         # pieces are looked at from lower than the land, so that their faces show


FOOT = 10.6                                                 # what the middle of a piece's picture looks at, in blocks over its foot


def piece(name, px, eye=STAND, over=3):
    """A stop's piece px a block, cut out: RGBA float, on nothing; its foot's middle is at foot() of the picture."""
    v = PIECES[name]()
    size = piece_size(px)
    mid = np.array([v.R + 0.5, FOOT, v.R + 0.5], np.float32)
    rgba, glow = shoot(v.g, mid, px, size, eye=eye, over=over, lamps=v.lamps, amb=0.50, key=0.55, reach=16, rim=0.6)
    return rgba, glow


def piece_size(px):
    n = int(round(36 * px / 2)) * 2
    return n, n


def outlined(rgba, glow, line=2.0, colour=(18, 10, 26), k=0.75, light=5.0):
    """The cut-out with its dark rim (so that it stands off any ground) and what light it gives spilling over it; premultiplied picture."""
    a = np.clip(rgba[..., 3], 0, 1)
    r = int(math.ceil(line)) + 1
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    fat = cv2.dilate(a, (np.hypot(x, y) <= line + 0.3).astype(np.uint8))
    fat = np.maximum(cv2.GaussianBlur(fat, (0, 0), 0.6), a)
    lit = bloom(rgba, glow, light, k)[..., :3]
    col = np.array(colour, np.float32) / 255.0
    rgb = lit * a[..., None] + col * (1 - a[..., None])
    out = np.dstack([np.clip(rgb, 0, 1), fat])
    return out


def to_image(f):
    return Image.fromarray((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "land":
        import time
        t = time.time()
        land = LANDS[a[1]]()
        t1 = time.time()
        rgba, glow = land.shot(over=1 if "--quick" in a else 2)
        print("built in %.1f s, drawn in %.1f s, grid %s" % (t1 - t, time.time() - t1, land.grid.shape))
        view(rgba, glow).save(a[2] if len(a) > 2 else "/tmp/y10-road/land.png")
    if a and a[0] == "pieces":
        names = list(PIECES) if len(a) < 3 else a[2].split(",")
        W = 8
        big, H = 170, (len(names) + W - 1) // W
        board = Image.new("RGB", (W * 200, H * 300), (92, 128, 66))
        d = ImageDraw.Draw(board)
        for i in range(H):
            d.rectangle((0, 300 * i + 150, W * 200, 300 * i + 300), fill=(224, 196, 140))
        for i, n in enumerate(names):
            x, y = (i % W) * 200, (i // W) * 300
            for px, dx, dy in ((5.6, 4, 0), (3.6, 0, 176), (2.4, 122, 206)):
                im = to_image(outlined(*piece(n, px), line=max(1.2, px * 0.42), light=px * 1.2))
                board.paste(im, (x + dx, y + dy), im)
            d.text((x + 130, y + 180), n, fill=(30, 20, 20), font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 14))
        board.save(a[1] if len(a) > 1 else "/tmp/y10-road/pieces.png")
