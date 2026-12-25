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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import atlas
import zoom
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
        _lib.cast.argtypes = [_u8, c, c, c, _f, _f, _f, _f, c, c, _f, _f, _f, c, _f, c, fl, fl, fl, _f, c, c, c, _f, _f, _f, _i]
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
    "dust": (hx("5a3444", "946058", "c8967c", "ecc8a4", "fff0d4", "ffffff"), 0.09, 0.06, 0, 0, "clay"),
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
               reach, amb, key, L, len(lamps), texels, 0, rgba, depth, glow, who)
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



def stand_in(grid, eye, look, fov, size, over=2, sky=((92, 160, 220), (206, 230, 240)), lamps=(), amb=0.50, key=0.56, haze=150.0):
    """The same grid seen by somebody who stands in it: for looking at the walk's screen over a road of ours. eye, look: points; fov: the picture's height in degrees."""
    W, H = size[0] * over, size[1] * over
    f = np.asarray(look, np.float32) - np.asarray(eye, np.float32)
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]).astype(np.float32)
    r /= np.linalg.norm(r)
    u = np.cross(r, f).astype(np.float32)
    k = math.tan(math.radians(fov / 2)) / (H / 2)
    d0 = (f - r * k * (W / 2 - 0.5) + u * k * (H / 2 - 0.5)).astype(np.float32)
    g = np.ascontiguousarray(np.transpose(grid, (2, 1, 0)), np.uint8)
    rgba, depth, glow, who = np.empty((H, W, 4), np.float32), np.empty((H, W), np.float32), np.empty((H, W, 3), np.float32), np.empty((H, W), np.int32)
    s = -r * 0.55 + np.array([0, 0.85, 0], np.float32) - f * np.array([1, 0, 1], np.float32) * 0.35
    L = np.array(lamps, np.float32).reshape(-1, 7) if len(lamps) else np.zeros((1, 7), np.float32)
    lib().cast(g, grid.shape[0], grid.shape[1], grid.shape[2], np.asarray(eye, np.float32), (r * k).astype(np.float32), (-u * k).astype(np.float32), d0, W, H, MATS.copy(), RAMPS.copy(),
               around(4, 0.03, s), 4, skies(9), 15, 12.0, amb, key, L, len(lamps), 8, 1, rgba, depth, glow, who)
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None] ** 0.8
    air = (np.array(sky[0]) * (1 - t) + np.array(sky[1]) * t) / 255.0
    a = rgba[..., 3:]
    far = (1 - np.exp(-np.clip(depth, 0, 1e4) / haze))[..., None] * a
    out = rgba[..., :3] * (1 - far * 0.75) + np.array(sky[1]) / 255.0 * far * 0.75
    out = (out * a + air * (1 - a)).astype(np.float32)
    return cv2.resize(out, size, interpolation=cv2.INTER_AREA)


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

    def shot(self, over=2, pxu=PXU, **k):
        return shoot(self.grid, self.mid, U * pxu, (int(LW * pxu), int(LH * pxu)), over=over, lamps=self.lamps, **k)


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
    """A fir in steps: each a dark skirt with a cap of snow drawn in from its edge."""
    r = np.random.default_rng(seed)
    n = int(round(2.4 + size * 1.5 + 0.8 * r.random()))
    w = 1.6 + size * 1.5
    parts, y = [(rod(1, 3, "bark"), 0, 0, 0)], 2
    for i in range(n):
        k = max(1.0, w * (1 - i / (n + 0.4)))
        q = int(math.ceil(k))
        a, b = np.meshgrid(np.arange(2 * q + 1) - q, np.arange(2 * q + 1) - q, indexing="ij")
        d = np.hypot(a, b)
        g = np.zeros((2 * q + 1, 3, 2 * q + 1), np.uint8)
        g[:, 0][d <= k + 0.2] = ID[leaf]
        g[:, 1][d <= k + 0.2] = ID[leaf]
        g[:, 2][d <= k - 0.75] = ID[snow] if snow else ID[leaf]
        lean = r.random() * 6.28                            # the wind has laid more of it on one side
        g[:, 1][(d <= k + 0.2) & (d > k - 1.1) & (a * math.cos(lean) + b * math.sin(lean) > 0.35 * k)] = ID[snow] if snow else ID[leaf]
        parts.append((g, 0, y, 0))
        y += 2
    parts.append((rod(1, 2, snow or leaf), 0, y, 0))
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


def shape(L, hills, dells, high, roughs):
    """How high the ground lies: level along the road, hills in steps beside it, higher the farther from who looks."""
    n1, n2 = L.field(260, 1), L.field(80, 2)
    near = smooth(34, 120, L.road) * smooth(44, 110, L.stop)
    far = smooth(230, -60, L.py)
    h = near * (hills * smooth(0.45, 0.80, n1) - dells * smooth(0.40, 0.15, n1) + roughs * (n2 - 0.4) + high * far)
    return H0 + np.round(h / 2.0) * 2.0 if roughs < 3 else H0 + h


def water_at(L, points, half, lakes=()):
    """How far each cell is from water's edge, in units: below 0 in it. points: a river's line; lakes: (x, y, wide, seed)."""
    from scipy.spatial import cKDTree
    out = np.full(L.px.shape, 1e3, np.float32)
    if points:
        line, _ = curve(points, 40)
        d, _i = cKDTree(np.column_stack([line[:, 0], line[:, 1] / EYE.sin])).query(np.column_stack([L.px.ravel(), L.py.ravel() / EYE.sin]))
        out = d.reshape(L.px.shape).astype(np.float32) - half + 12 * (L.field(40, 7) - 0.5)
    for x, y, w, seed in lakes:
        out = np.minimum(out, np.hypot((L.px - x) / 1.45, (L.py - y) / EYE.sin * 1.02) + 46 * (L.field(110, seed) - 0.5) - w)
    return out


def clear(L, tall):
    """1 where something so many blocks tall hides neither the road nor a stop, 0 where it would: it stands before what lies behind it."""
    ok = np.ones(L.px.shape, np.float32)
    ys = np.arange(0, tall + 1, 1.0)
    from scipy.spatial import cKDTree
    e = EYE
    t = cKDTree(np.column_stack([L.line[:, 0], L.line[:, 1]]))
    n, last = cKDTree(np.array(L.nodes[1:END])), np.array(L.nodes[END])
    lift = (L.h - H0) * U * e.cos
    for y in ys[::2]:
        p = np.column_stack([L.px.ravel(), (L.py - lift - y * U * e.cos).ravel()])
        d, _ = t.query(p)
        q, _ = n.query(p)
        q = np.minimum(q, np.hypot(p[:, 0] - last[0], p[:, 1] - last[1]) - 26)
        ok *= smooth(17, 34, d.reshape(ok.shape)) * smooth(36, 58, q.reshape(ok.shape))
    return ok


def wood():
    """The Waking Wood: green hills, a river with bridges, old broad trees, here and there one that has turned."""
    L = Land("wood", NODES["wood"], 11)
    n2 = L.field(80, 2)
    h = shape(L, 10, 3, 9, 2)
    wet = water_at(L, [(470, -120), (436, 40), (432, 150), (392, 262), (352, 380), (366, 500), (300, 620), (270, 760)], 20, [(1036, 424, 62, 8)])
    h = np.where(wet < 30, np.minimum(h, H0 + (h - H0) * smooth(2, 30, wet)), h)
    water = wet < 0
    h = np.where(water, H0 - 2, h)
    lay(L, h, water, ("grass", "moss", "glade"), 0.62)
    bridges(L, water & (L.road < 15))
    plazas(L, "slab", "rim")
    # what stands alone and is known again: a great hollow oak, a stump as large as a house, a ring of caps, a boat
    great(L, 292, 74, oak(5, 3.5, "leaf", "bark"))
    great(L, 700, 372, stump())
    great(L, 1196, 392, oak(8, 2.9, "leaf3", "bark"))
    great(L, 60, 226, oak(9, 2.6, "leaf2", "bark"))
    great(L, 1040, 436, boat(), H0 - 1)
    great(L, 786, 246, caps())
    great(L, 180, 586, caps())
    free = clear(L, 9) * (L.road > 30) * (L.stop > 50) * (wet > 12) * (L.alone > 60)
    grove = smooth(0.40, 0.62, L.field(120, 5))
    apart = 24 + 20 * L.field(200, 6)
    for i, (x, z) in enumerate(L.places(free * (0.06 + 0.94 * grove), apart, 1)):
        big = apart[x, z] / 30.0 * (0.75 + 0.5 * L.rng.random())
        leaf = "leaf3" if L.rng.random() < 0.06 else "leaf2" if L.rng.random() < 0.5 else "leaf"
        L.stamp(x, z, L.h[x, z], oak(i, big, leaf, "birch" if L.rng.random() < 0.10 else "bark"), i % 4)
    low = clear(L, 3) * (L.road > 26) * (L.stop > 46) * (wet > 8)
    for i, (x, z) in enumerate(L.places(low, np.full(L.px.shape, 78.0), 2)):
        if L.grid[x, L.h[x, z], z] == 0:
            L.stamp(x, z, L.h[x, z], boulder(i, 0.7 + L.rng.random() * 0.8, "stone", "moss"), i % 4)
    for i, (x, z) in enumerate(L.places(low, np.full(L.px.shape, 42.0), 4)):      # bushes
        if L.grid[x, L.h[x, z], z] == 0:
            L.stamp(x, z, L.h[x, z], ball(1.6 + L.rng.random(), 1.2, 1.6, "leaf2" if i % 3 else "leaf", i, 0.2, 0.3), 0)
    dots(L, low, ("bloom", "straw", "cap", "cloth"), 26, 3)
    lamps(L)
    return L


def lay(L, h, water, kinds, dark):
    """The ground's tops: the land's grass, darker lumps in it, lighter beside the road; the road and its worn rim; water."""
    k = lambda c, a, b: np.where(c, ID[a], b)
    n2 = L.field(80, 2)
    pathw = L.road + 7 * (L.field(26, 3) - 0.5)
    top = k(n2 > dark, kinds[1], np.full(L.px.shape, ID[kinds[0]]))
    top = k((L.stop < 56 + 14 * (n2 - 0.5)) | (L.road < 30 + 16 * (n2 - 0.5)), kinds[2], top)
    way = "dust" if kinds[0] == "gold1" else "path"
    top = k(pathw < 17, "rim" if way == "path" else "clay", top)
    top = k(pathw < 12.5, way, top)
    top = k(water, "water", top)
    L.ground(h, top, np.full(L.px.shape, ID["earth" if kinds[0] == "grass" else "clay" if kinds[0] == "gold1" else "rock"]))
    L.alone = np.full(L.px.shape, 1e3, np.float32)


def great(L, x, y, model, high=None):
    """One of the land's own great things, with room round it."""
    cx, cz = L.cell(x, y)
    h = int(L.h[cx, cz]) if high is None else high
    L.stamp(cx, cz, h, model)
    r = max(model.shape[0], model.shape[2]) / 2 * U
    L.alone = np.minimum(L.alone, np.hypot(L.px - x, (L.py - y) / EYE.sin) - r + 60)


def stump():
    """The stump of a tree as large as a house, a door in it, a lamp."""
    v = Vox()
    for y in range(9):
        v.disc(6.6 - (0.9 if y > 1 else 0) + (1.2 if y == 0 else 0), y, "bark")
    v.disc(5.2, 9, "plank")
    v.disc(3.2, 9, "straw", inner=2.2)
    v.disc(1.0, 9, "straw")
    v.box(-1, 0, 4, 1, 4, 6, "black")
    v.box(3, 4, 4, 4, 5, 5, "lamp")
    for a in range(5):
        t = a * 1.256 + 0.3
        v.rod((5 * math.cos(t), 1, 5 * math.sin(t)), (9 * math.cos(t), 0, 9 * math.sin(t)), "bark", 1)
    v.ball(-4, 10, -3, 2.4, 1.6, 2.4, "leaf")
    return v.g


def caps():
    """A ring of red caps."""
    v = Vox()
    for a in range(7):
        t = a * 0.8976
        x, z, h = int(round(6 * math.cos(t))), int(round(6 * math.sin(t))), 2 + a % 3
        v.box(x, 0, z, x, h, z, "cloth")
        v.box(x - 1, h + 1, z - 1, x + 1, h + 1, z + 1, "cap")
        v.set(x, h + 2, z, "cap")
        v.set(x + 1, h + 1, z + 1, "cloth")
    return v.g


def boat():
    v = Vox()
    v.box(-5, 0, -2, 5, 1, 2, "wood")
    v.box(-4, 1, -1, 4, 1, 1, "plank")
    v.box(5, 1, -1, 6, 2, 1, "wood")
    v.box(-6, 1, -1, -6, 2, 1, "wood")
    v.box(0, 1, 0, 0, 9, 0, "wood")
    for y in range(3, 9):
        v.box(1, y, 0, 1 + (8 - y), y, 0, "cloth")
    return v.g


def reach():
    """The Golden Reach: dry grass that glows, red clay in steps, a canyon with a river far down, flat trees, bones."""
    L = Land("reach", NODES["reach"], 23)
    h = shape(L, 13, 2, 7, 2)
    mesa = smooth(0.62, 0.66, L.field(210, 12)) * smooth(60, 96, L.road) * smooth(70, 100, L.stop)
    h = np.where(mesa > 0.5, h + 7, h)
    wet = water_at(L, [(470, 760), (452, 610), (436, 500), (420, 380), (380, 280), (392, 140), (440, 20), (430, -120)], 15, [(1200, 210, 40, 8)])
    h = np.where(wet < 16, np.minimum(h, H0 - 1), h)
    water = wet < 0
    h = np.where(water, H0 - 5, h)
    lay(L, h, water, ("gold1", "gold3", "gold2"), 0.60)
    xs, zs = np.nonzero(mesa > 0.5)
    L.grid[xs, L.h[xs, zs] - 1, zs] = ID["gold3"]
    bridges(L, (wet < 6) & (L.road < 15))
    plazas(L, "slab", "clay", "dust")
    great(L, 276, 210, bones())
    great(L, 1010, 250, bones())
    great(L, 640, 372, windmill())
    great(L, 96, 512, flat_tree(4, 2.0))
    great(L, 1180, 330, flat_tree(5, 2.2))
    great(L, 760, 560, flat_tree(6, 2.4))
    great(L, 1004, 90, kites())
    great(L, 236, 560, kites())
    free = clear(L, 9) * (L.road > 30) * (L.stop > 52) * (wet > 12) * (L.alone > 60)
    for i, (x, z) in enumerate(L.places(free, np.full(L.px.shape, 74.0) + 50 * L.field(200, 6), 1)):
        L.stamp(x, z, L.h[x, z], flat_tree(i, 0.8 + 0.6 * L.rng.random()), i % 4)
    low = clear(L, 3) * (L.road > 24) * (L.stop > 46) * (wet > 6)
    for i, (x, z) in enumerate(L.places(low, np.full(L.px.shape, 16.0) + 16 * L.field(90, 9), 2, 9000)):          # the grass itself stands high
        y = L.h[x, z]
        if L.grid[x, y, z] == 0 and L.grid[x, y - 1, z] in (ID["gold1"], ID["gold2"], ID["gold3"]):
            L.box(x, y, z, x + 1, y + 1 + i % 3, z + 1, "straw")
            if i % 2:
                L.box(x + 1, y, z, x + 2, y + 1, z + 1, "gold2")
    for i, (x, z) in enumerate(L.places(low, np.full(L.px.shape, 80.0), 3)):
        L.stamp(x, z, L.h[x, z], boulder(i, 0.8 + L.rng.random(), "clay" if i % 3 else "stone"), i % 4)
    dots(L, low, ("red", "straw", "cap", "blue"), 44, 3)
    lamps(L)
    return L


def bones():
    """What is left of something as long as a street."""
    v = Vox()
    for i in range(6):
        z, k = -11 + 4 * i, (7, 9, 10, 9, 7, 5)[i]
        for y in range(k):
            t = y / (k - 1.0)
            o = 6 - (0 if t < 0.45 else int(round(5.2 * ((t - 0.45) / 0.55) ** 1.6)))
            for s in (-1, 1):
                v.set(s * o, y, z, "bone")
                v.set(s * o, y, z + 1, "bone") if y < 2 else None
    v.box(-3, 0, 11, 3, 6, 14, "bone")
    v.box(-2, 0, 15, 2, 3, 15, "bone")
    for i in (-1, 1):
        v.box(i * 2, 3, 14, i * 3, 4, 14, "black")
        for x, y in ((4, 5), (5, 6), (5, 7), (5, 8), (4, 9)):
            v.set(i * x, y, 12, "bone")
    return v.g


def windmill():
    v = Vox()
    for y in range(20):
        v.disc(6.0 - y * 0.15, y, "slab" if y < 15 else "plank")
    for i, r in enumerate((4.6, 4.0, 3.0, 2.0, 1.0)):
        v.disc(r, 20 + i, "red")
    v.box(-1, 0, 4, 1, 4, 7, "black")
    v.box(-1, 9, 4, 1, 11, 6, "lamp")
    v.box(0, 17, 4, 0, 17, 8, "wood")
    for i in range(1, 11):                                  # four sails, a frame and its cloth
        for x, y, o in ((i, 0, (0, -1)), (-i, 0, (0, 1)), (0, i, (1, 0)), (0, -i, (-1, 0))):
            v.set(x, 17 + y, 8, "wood")
            if i > 2:
                v.set(x + o[0], 17 + y + o[1], 8, "cloth")
                v.set(x + 2 * o[0], 17 + y + 2 * o[1], 8, "cloth")
    return v.g


def kites():
    """Poles with streamers: the wind never stops here."""
    v = Vox()
    for x, z, h, c in ((-5, 0, 12, "red"), (1, 3, 15, "blue"), (6, -2, 11, "cloth")):
        v.box(x, 0, z, x, h, z, "wood")
        for i in range(1, 8):
            y = h - 1 + (1 if i % 4 in (1, 2) else 0)
            v.box(x + i, y - (2 if i < 5 else 1), z, x + i, y, z, c)
    return v.g


def cold():
    """The Standing Cold: snow, dark firs, old stones with a light in them, ice; at the end a ring that is not right."""
    L = Land("cold", NODES["cold"], 37)
    n2 = L.field(80, 2)
    h = shape(L, 11, 3, 10, 2)
    peak = np.hypot((L.px - 1110) / 1.2, (L.py - 60) / EYE.sin)
    h = np.where((L.road > 60) & (L.stop > 80), h + 16 * smooth(170, 20, peak + 60 * (n2 - 0.5)), h)
    wet = water_at(L, [(330, -120), (356, 60), (352, 210), (330, 300), (300, 440), (300, 620), (330, 760)], 15, [(640, 372, 58, 8), (1010, 330, 40, 9)])
    h = np.where(wet < 24, np.minimum(h, H0 + (h - H0) * smooth(2, 24, wet)), h)
    ice = wet < 0
    h = np.where(ice, H0 - 1, h)
    lay(L, h, ice, ("snow", "snow", "snow"), 0.6)
    g = L.grid
    tundra = (n2 > 0.63) & (L.road > 30) & (L.stop > 56) & ~ice
    xs, zs = np.nonzero(tundra)
    g[xs, L.h[xs, zs] - 1, zs] = ID["tundra"]
    steep = np.zeros(L.px.shape, bool)
    steep[1:-1, 1:-1] = (np.abs(L.h[2:, 1:-1] - L.h[:-2, 1:-1]) > 3) | (np.abs(L.h[1:-1, 2:] - L.h[1:-1, :-2]) > 3)
    xs, zs = np.nonzero(steep & (L.road > 30))
    g[xs, L.h[xs, zs] - 1, zs] = ID["rock"]
    xs, zs = np.nonzero(ice)
    g[xs, H0 - 2, zs] = np.where(L.field(30, 14)[xs, zs] > 0.60, ID["snow"], ID["ice"])
    bridges(L, ice & (L.road < 15))
    plazas(L, "slab", "rock")
    great(L, 344, 392, ring())
    great(L, 930, 260, ring())
    great(L, 660, 380, ship(), H0 - 1)
    great(L, 1186, 452, wall())
    great(L, 90, 116, wall())
    free = clear(L, 11) * (L.road > 30) * (L.stop > 52) * (wet > 10) * (L.alone > 60)
    grove = smooth(0.46, 0.62, L.field(130, 5))
    apart = 34 + 24 * L.field(200, 6)
    for i, (x, z) in enumerate(L.places(free * (0.03 + 0.97 * grove), apart, 1)):
        L.stamp(x, z, L.h[x, z], pine(i, 0.8 + 1.0 * L.rng.random()), 0)
    for i, (x, z) in enumerate(L.places(free * (0.1 + 0.9 * (grove < 0.5)), np.full(L.px.shape, 92.0), 2)):
        if L.grid[x, L.h[x, z], z] == 0:
            L.stamp(x, z, L.h[x, z], menhir(i, 6 + i % 6, "rock", "rune" if i % 3 == 0 else None, "snow"), i % 4)
            if i % 3 == 0:
                L.lamps.append((x + 0.5, L.h[x, z] + 4.0, z + 2.5, 0.2, 0.9, 0.9, 7.0))
    low = clear(L, 3) * (L.road > 26) * (L.stop > 46) * (wet > 6)
    for i, (x, z) in enumerate(L.places(low, np.full(L.px.shape, 70.0), 3)):
        if L.grid[x, L.h[x, z], z] == 0:
            L.stamp(x, z, L.h[x, z], boulder(i, 0.8 + L.rng.random() * 0.8, "rock", "snow"), i % 4)
    dots(L, low, ("cap", "tundra", "ice"), 46, 3)
    lamps(L)
    return L


def ring():
    """Seven old stones round a light."""
    v = Vox()
    for a in range(7):
        t = a * 0.8976 + 0.2
        x, z, h = int(round(8 * math.cos(t))), int(round(8 * math.sin(t))), 8 + (a * 5) % 5
        v.box(x - 1, 0, z - 1, x + 1, h, z + 1, "rock")
        v.box(x - 1, h + 1, z - 1, x + 1, h + 1, z + 1, "snow")
        v.box(x, h - 4, z + 1, x, h - 2, z + 1, "rune")
    v.disc(3.0, 0, "rune", inner=1.8)
    return v.g


def ship():
    """A ship the ice has not let go."""
    v = Vox()
    for i in range(-10, 11):
        w = int(round(3.4 * math.sqrt(max(0, 1 - (i / 11.0) ** 2))))
        v.box(i, 0, -w, i, 2 + (abs(i) > 6) + (abs(i) > 8), w, "wood")
        if w > 0:
            v.box(i, 2, -w + 1, i, 2 + (abs(i) > 6) + (abs(i) > 8), w - 1, None)
            v.box(i, 1, -w + 1, i, 1, w - 1, "snow")
    v.box(0, 1, 0, 0, 15, 0, "wood")
    v.box(-4, 12, 0, 4, 12, 0, "wood")
    for y in range(6, 12):
        v.box(-3 + (y % 2), y, 0, 2 - (y % 3), y, 0, "cloth")
    v.box(-11, 4, 0, -11, 7, 0, "wood")
    return v.g


def wall():
    """What is left of a wall somebody built against the cold."""
    v = Vox()
    for i in range(-13, 14):
        h = int(round(6 + 3 * math.sin(i * 0.5) + (3 if abs(i + 8) < 3 else 0)))
        v.box(i, 0, -1, i, h, 1, "slab")
        v.box(i, h + 1, -1, i, h + 1, 1, "snow")
    v.box(1, 0, -1, 4, 4, 1, None)
    return v.g


def bridges(L, over):
    """Planks where the road crosses water, a rail at each side."""
    xs, zs = np.nonzero(over)
    for x, z in zip(xs, zs):
        L.grid[x, H0 - 1, z] = ID["plank"]
        L.grid[x, H0 - 2, z] = 0 if L.road[x, z] < 11 else ID["wood"]
        if L.road[x, z] > 11 and (x + z) % 3 == 0:
            L.box(x, H0, z, x + 1, H0 + 2, z + 1, "wood")
        L.h[x, z] = H0


def plazas(L, stones, rim, floor="path"):
    """A round of laid stone at every stop and every fire, and a wide one at the road's end."""
    d, w = L.stop + 2.5 * (L.field(16, 9) - 0.5), L.which
    for i in range(1, len(L.nodes)):
        r = 44 if i == END else 30 if i in FIRES else 31
        m = (w == i) & (d < r)
        xs, zs = np.nonzero(m)
        for x, z in zip(xs, zs):
            q = L.stop[x, z]
            L.box(x, H0 - 1, z, x + 1, TOPS, z + 1, None)
            L.grid[x, H0 - 1, z] = ID[rim if q > r - 6 else stones if (q > r - 12 or i == END) else floor if i not in FIRES else "earth"]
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


LANDS = {"wood": wood, "reach": reach, "cold": cold}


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


# ---------------------------------------------------------------------------------------------------- paper, clouds, wood, brass
CARDO = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
SHEET = (1560, 812)                                         # the whole sheet, in units; the land's window lies in it at WINDOW
WINDOW = (80, 84)
PAPER = hx("3a1a1e", "6a3626", "9c6234", "c08a4c", "d8ab68", "e8c688", "f2d9a4", "f9e9c2", "fff6de")
TEX = 2                                                     # the paper's own grain: one step of it is two units wide


def ramp_of(v, stops):
    """0..1 to a colour of a ramp, in its own flat tones (as a hand mixes a few paints)."""
    r = np.array(stops, np.float32)
    x = np.clip(v, 0, 1) * (len(r) - 1)
    k = np.floor(x + 0.5).astype(int)
    return r[np.clip(k, 0, len(r) - 1)]


def torn(shape, seed, depth, rough=1.0, box=None):
    """A box with torn edges as a mask, in the paper's own steps. box: x0, y0, x1, y1 before it is torn; depth: how deep the tears go."""
    h, w = shape
    x0, y0, x1, y1 = box or (depth, depth, w - depth, h - depth)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = lumps((h, w), 34, seed, 4) - 0.5
    m = lumps((h, w), 9, seed + 1, 2) - 0.5
    out = np.minimum(np.minimum(x - x0, x1 - 1 - x), np.minimum(y - y0, y1 - 1 - y)) + depth * rough * (1.5 * n + 0.8 * m)
    return out


def paper(w, h, seed, window=None, depth=9.0, burn=1.0, folds=True):
    """A sheet of old paper w by h units, torn at its edges (and round a window in it): RGBA uint8 at the paper's own steps."""
    W, H = int(round(w / TEX)), int(round(h / TEX))
    d = torn((H, W), seed, depth / TEX, 1.0, (depth / TEX, depth / TEX, W - depth / TEX, H - depth / TEX))
    if window:
        x0, y0, x1, y1 = (v / TEX for v in window)
        e = torn((H, W), seed + 7, depth / TEX, 1.2, (x0, y0, x1, y1))
        d = np.minimum(d, -e)
    a = d > 0
    big, mid, fine = lumps((H, W), 90, seed + 2, 3), lumps((H, W), 22, seed + 3, 3), np.random.default_rng(seed + 4).random((H, W)).astype(np.float32)
    lines = lumps((H, W * 3), 7, seed + 5, 1)[:, ::3]
    v = 0.76 + 0.20 * (big - 0.5) + 0.12 * (mid - 0.5) + 0.05 * (fine - 0.5) + 0.05 * (lines - 0.5)
    v -= burn * (0.34 * np.exp(-np.maximum(d, 0) / 3.0) + 0.16 * np.exp(-np.maximum(d, 0) / 13.0))
    if folds:
        for q in (0.25, 0.5, 0.75):
            c = int(W * q)
            v[:, c] -= 0.10
            v[:, min(W - 1, c + 1)] += 0.08
        c = int(H * 0.5)
        v[c] -= 0.08
        v[min(H - 1, c + 1)] += 0.06
    gy, gx = np.gradient(cv2.GaussianBlur(np.clip(d, -2, 6).astype(np.float32), (0, 0), 1.0))
    lit = -(gx * -0.6 + gy * -0.8)                          # the tear's own thickness catches the light at the upper left
    rim = (d > 0) & (d <= 1.6)
    v = np.where(rim, 0.97 - 0.30 * (lit > 0.1) - 0.10 * fine, v)
    v = np.where(rim & (lit < -0.1), 1.0, v)
    rgb = ramp_of(v, PAPER)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = rgb
    out[..., 3] = np.where(a, 255, 0)
    edge = cv2.dilate(a.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~a
    out[edge] = (46, 18, 22, 255)
    return out


def under(im, dx, dy, k, soft):
    """The shadow a cut-out throws, in the paper's steps: a hard one near it and a paler one round that. im is RGBA uint8; the answer is as large."""
    a = (im[..., 3] > 127).astype(np.float32)
    s = np.roll(np.roll(a, dy, 0), dx, 1)
    s[:max(0, dy)] = 0
    s[:, :max(0, dx)] = 0
    wide = cv2.dilate(s, np.ones((2 * soft + 1, 2 * soft + 1), np.uint8))
    v = np.maximum(s * k, wide * k * 0.45)
    out = im.copy()
    free = im[..., 3] < 128
    out[free] = (22, 8, 24, 0)
    out[..., 3] = np.where(free, (v * 255).astype(np.uint8), 255)
    return out


def big(a, k):
    """Every step of a picture k pixels wide."""
    return np.repeat(np.repeat(a, k, 0), k, 1)


def frame(seed=5):
    """The sheet with its window, the shade it throws on the land inside, and a fine ruled line round the window with corner marks: steps of TEX units."""
    w, h = SHEET
    x0, y0 = WINDOW
    p = paper(w, h, seed, (x0, y0, x0 + LW, y0 + LH))
    # ink: a double line round the window, broken where the pen ran dry
    H, W = p.shape[:2]
    rng = np.random.default_rng(seed)
    ink = np.zeros((H, W), bool)
    for o, thick in ((9, 2),):
        a, b, c, d = x0 // TEX - o, y0 // TEX - o, (x0 + LW) // TEX + o, (y0 + LH) // TEX + o
        for t in range(thick):
            ink[b - t, a - t:c + t] = ink[d + t, a - t:c + t] = True
            ink[b - t:d + t, a - t] = ink[b - t:d + t, c + t] = True
    ink &= lumps((H, W), 12, seed + 9, 2) > 0.24
    solid = p[..., 3] == 255
    p[ink & solid, :3] = (p[ink & solid, :3] * 0.35 + np.array((86, 34, 26)) * 0.65).astype(np.uint8)
    return p


def cloud(seed, w, thin=0.0):
    """A cloud of blocks w units wide, heaped, its underside in shade; thin: how much of it the wind has taken (0..1). RGBA float at PXU a unit."""
    n = int(w / U)
    d, hgt = max(12, int(n * 0.50)), max(9, int(n * 0.30))
    rng = np.random.default_rng(seed)
    x, y, z = np.meshgrid(np.arange(n), np.arange(hgt), np.arange(d), indexing="ij")
    f = np.zeros(x.shape, np.float32)
    k = 7
    for i in range(k):
        t = (i + 0.5) / k
        r = n * (0.085 + 0.085 * math.sin(math.pi * t) * (0.55 + 0.9 * rng.random()))
        cx, cz = n * (0.13 + 0.74 * t), d * (0.5 + 0.36 * (rng.random() - 0.5))
        f = np.maximum(f, 1.25 - np.sqrt(((x - cx) / r) ** 2 + ((y - 1.5) / (r * 0.95)) ** 2 + ((z - cz) / r) ** 2))
    q = np.random.default_rng(seed + 1).random((n // 4 + 3, hgt // 3 + 3, d // 4 + 3)).astype(np.float32)
    from scipy.ndimage import zoom
    q = zoom(q, (4, 3, 4), order=1)[:n, :hgt, :d]
    f = f + 0.42 * (q - 0.5) - thin * (0.50 + 0.9 * q)
    g = np.where(f > 0.24, ID["mist"], 0).astype(np.uint8)
    size = int((w + 40) * PXU) // 2 * 2, int((d * U * EYE.sin + hgt * U * EYE.cos + 30) * PXU) // 2 * 2
    rgba, glow = shoot(g, (n / 2, hgt * 0.40, d / 2), U * PXU, size, eye=Eye(0, 50), over=2, amb=0.62, key=0.34, reach=24, rim=0.35, looks=16)
    return outlined(rgba, glow, line=2.0, colour=(74, 70, 128), k=0)


BLOCKS["mist"] = (hx("4c4a8c", "6e70b0", "989fd2", "bfc8ea", "dfe8f8", "f8fbff"), 0.03, 0.04, 0, 0, None)
NAMES.append("mist")
ID["mist"] = len(NAMES) - 1
MATS, RAMPS = tables()


def plank_board(text, px=46, side=34, tall=78, font=CARDO, seed=1):
    """A board of old wood with words of raised brass on it, drawn by the same light: RGBA float, PXU pixels a unit; one block is one unit."""
    f = ImageFont.truetype(font, px)
    tw = int(f.getlength(text)) + 4
    w, h, D = tw + 2 * side, tall, 12
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text((w / 2, h / 2 + 1), text, font=f, fill=255, anchor="mm")
    letters = np.asarray(im) > 120
    g = np.zeros((w, h, D), np.uint8)
    rng = np.random.default_rng(seed)
    grain = lumps((h, w), 26, seed, 3)
    streak = cv2.resize(rng.random((h, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    for row in range(3):                                    # three boards, their ends sawn unevenly
        a, b = row * h // 3, (row + 1) * h // 3
        l, r = int(rng.integers(0, 10)), int(rng.integers(0, 10))
        for y in range(a, b - 1):
            jag = int(2 * grain[y, 5] + (y % 5 == 0))
            for x in range(l + jag, w - r - jag):
                g[x, h - 1 - y, 0:4 + (1 if grain[y, x] > 0.6 else 0)] = ID["wood" if streak[y, x] > 0.42 else "bark"]
    for x in (side // 2 - 3, w - side // 2 - 3):             # iron straps with a stud
        g[x:x + 8, 2:h - 2, 0:6] = ID["iron"]
        for y in (h // 6, h // 2, h - h // 6):
            g[x + 2:x + 6, y - 2:y + 2, 6:8] = ID["gold"]
    ys, xs = np.nonzero(letters)
    g[xs, h - 1 - ys, 4:8] = ID["gold"]
    size = int((w + 24) * PXU) // 2 * 2, int((h + 24) * PXU) // 2 * 2
    rgba, glow = shoot(g, (w / 2, h / 2, 4), PXU, size, eye=Eye(0, 14), over=2, amb=0.50, key=0.62, reach=10, texels=1, rim=0.5, spread=0.03)
    return outlined(rgba, glow, line=2.4, k=0)


def pip(on):
    """A stone of the road: sunk and dark, or lit gold. RGBA float at twice its size of 14 units."""
    n = 28
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2.0
    d = np.maximum(np.abs(x), np.abs(y)) * 0.55 + np.hypot(x, y) * 0.55
    out = np.zeros((n, n, 4), np.float32)
    def lay(r, c):
        out[d <= r] = tuple(v / 255.0 for v in c) + (1.0,)
    if on:
        lay(13.4, (64, 12, 20))
        lay(10.6, (222, 60, 36))
        lay(7.2, (255, 176, 62))
        out[(d <= 9.0) & (x + y < -7.5)] = (1.0, 0.62, 0.40, 1)
        lay(4.0, (255, 246, 196))
    else:
        lay(9.6, (74, 40, 44))
        lay(6.4, (128, 82, 66))
        out[(d <= 6.4) & (x + y < -3)] = (0.36, 0.20, 0.20, 1)
    return out


def seal(kind):
    """What became of a stop, pressed in wax: won (a tick on green), lost (a cross on red), found (a coin's ring on gold), past (a bar on blue-grey). 30 units, twice as large."""
    n = 30
    wax = {"won": hx("0c3420", "146038", "27964c", "58c866", "b0f0a0"), "lost": hx("3c0814", "7c1020", "b8242c", "e85848", "ffb090"),
           "found": hx("4c2008", "94500c", "d88c1c", "ffc84c", "fff0b0"), "past": hx("1c2040", "343c68", "586494", "8c9cc4", "d0dcf0")}[kind]
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2.0
    a = np.arctan2(y, x)
    r = 12.4 + 1.1 * np.sin(a * 5 + 1.2) + 0.7 * np.sin(a * 9)
    d = np.hypot(x, y)
    v = np.where(d < 9.2, 2, 3 - (x + y > 2) * 2)
    v = np.where((d >= 8.4) & (d < 9.4), np.where(x + y < 0, 1, 3), v)
    marks = {"won": ["0000000001", "0000000011", "0000000110", "1000001100", "1100011000", "0110110000", "0011100000", "0001000000"],
             "lost": ["1100000011", "0110000110", "0011001100", "0001111000", "0001111000", "0011001100", "0110000110", "1100000011"],
             "found": ["0011111100", "0111111110", "1110000111", "1100110011", "1100110011", "1110000111", "0111111110", "0011111100"],
             "past": ["0000000000", "0000000000", "0000000000", "1111111111", "1111111111", "0000000000", "0000000000", "0000000000"]}[kind]
    out = np.zeros((n, n, 4), np.uint8)
    solid = d <= r
    out[solid, :3] = np.array(wax, np.uint8)[np.clip(v, 0, 4)][solid]
    for j, row in enumerate(marks):
        for i, c in enumerate(row):
            if c == "1":
                out[11 + j, 10 + i, :3] = wax[4]
                if out[12 + j, 10 + i, 3] == 0 or (j + 1 < 8 and marks[j + 1][i] == "0") or j == 7:
                    out[12 + j, 10 + i, :3] = wax[0]
    out[solid, 3] = 255
    edge = cv2.dilate(solid.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~solid
    out[edge] = (20, 8, 18, 255)
    return big(out, 2)


def grade(L, img):
    """The land under the light: bright and warm along the road, cooler and darker the farther from it."""
    h, w = img.shape[:2]
    from scipy.ndimage import distance_transform_edt
    k = w / LW
    m = np.ones((h // 4, w // 4), bool)
    for x, y in L.line:
        if 0 <= x * k / 4 < m.shape[1] and 0 <= y * k / 4 < m.shape[0]:
            m[int(y * k / 4), int(x * k / 4)] = False
    d = cv2.resize(distance_transform_edt(m).astype(np.float32) * 4 / k, (w, h), interpolation=cv2.INTER_LINEAR)
    f = smooth(40, 175, d)[..., None]
    cool = np.array((0.60, 0.68, 0.84), np.float32) if L.key != "reach" else np.array((0.90, 0.80, 0.80), np.float32)
    return img * (1 - f) + img * cool * f


def land_picture(key, over=2, pxu=PXU):
    """A land's picture as the sheet's window shows it: the land itself (None where the picture was kept from before) and its RGB, 0..1."""
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    of = src[:src.index("# " + "-" * 103 + " the pieces that stand on it")] + src[src.index("def grade("):src.index("def pin(")]
    tag = hashlib.sha1((of + open(os.path.join(HERE, "map6.c"), encoding="utf-8").read()).encode()).hexdigest()[:12]
    kept = os.path.join(CACHE, "land-%s-%d-%.2f-%s.npy" % (key, over, pxu, tag))
    if os.path.exists(kept):
        return None, np.load(kept).astype(np.float32) / 255.0
    L = LANDS[key]()
    rgba, glow = L.shot(over=over, pxu=pxu) if over > 1 else L.shot(over=1, pxu=pxu, looks=5, suns=3)
    out = bloom(rgba, glow, 7.0 * pxu / 1.5, 0.45)[..., :3]
    m = out.mean(axis=2, keepdims=True)
    out = np.clip(grade(L, np.clip(m + (out - m) * 1.08, 0, 1)), 0, 1)
    os.makedirs(CACHE, exist_ok=True)
    np.save(kept, (out * 255 + 0.5).astype(np.uint8))
    return L, out


def pin():
    """Where they are: a gold drop with room for a head of 34 units in it; its point is the middle of its foot. Steps of one unit."""
    w, h = 52, 66
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, R = w / 2 - 0.5, 25.0, 23.0
    d = np.hypot(x - cx, y - cy)
    drop = (d <= R) | ((y > cy) & (np.abs(x - cx) <= np.maximum(0, (h - 3 - y) * 0.62)) & (y < h - 2) & (d > R - 8))
    gold = np.array(hx("5c2408", "a4560c", "e09a20", "ffca4c", "fff2b0"), np.uint8)
    out = np.zeros((h, w, 4), np.uint8)
    lit = (x - cx) + (y - cy)
    v = np.where(lit < -14, 3, np.where(lit > 15, 1, 2))
    v = np.where((d > R - 1.6) & (lit < -8) & (y < cy + 12), 4, v)
    v = np.where((d < R - 3.0) & (d > R - 5.2), np.where(lit < 0, 1, 3), v)
    out[drop, :3] = gold[np.clip(v, 0, 4)][drop]
    out[drop, 3] = 255
    out[d < R - 4.6] = (22, 14, 40, 255)
    edge = cv2.dilate(drop.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(bool) & ~drop
    out[edge] = (30, 8, 14, 255)
    return out


def halo(w=150):
    """The light under the stop they walk to: two broken rings of gold on the ground."""
    h = int(w * 0.62)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2))
    a = np.arctan2((y - h / 2) / h, (x - w / 2) / w)
    out = np.zeros((h, w, 4), np.uint8)
    out[(d > 0.60) & (d < 0.97)] = (255, 206, 90, 74)
    out[(d > 0.86) & (d < 0.97) & (np.sin(a * 9) > -0.55)] = (255, 226, 120, 255)
    out[(d > 0.90) & (d < 0.95) & (np.sin(a * 9) > -0.40)] = (255, 250, 214, 255)
    return out


TOKEN, NOW, SIDE = 2.5, 3.4, 1.7                            # units a block of a piece: on the map, the one they walk to, a way not taken


def foot(u, eye=STAND):
    """Where a piece's foot is in its picture, u units a block: from the picture's upper left corner, in units."""
    n = piece_size(u * PXU)[0] / PXU
    return n / 2, n / 2 + FOOT * eye.cos * u


def dim(f):
    """A way that was not taken, or a stop long behind: its colours sunk toward the paper's brown."""
    g = f.copy()
    m = g[..., :3].mean(axis=2, keepdims=True)
    g[..., :3] = (0.45 * g[..., :3] + 0.55 * m * np.array((0.96, 0.84, 0.72))) * 0.80
    return g


def way_pips(nodes, leg, gap=17.0, clear_=34.0):
    """Where the stones of one leg lie, from node leg to the next: evenly along the road, none under a stop."""
    line, of = curve(nodes, 40)
    on = (of >= leg) & (of <= leg + 1)
    p = line[on]
    e = EYE.sin
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1]) / e))])
    a = clear_ if leg > 0 else 4.0
    b = clear_ + (14 if leg + 1 == END else 0)
    n = max(1, int(round((d[-1] - a - b) / gap)))
    at_ = np.linspace(a, d[-1] - b, n + 1)
    return [(float(np.interp(t, d, p[:, 0])), float(np.interp(t, d, p[:, 1]))) for t in at_]


def lay_on(board, im, x, y, k=PXU):
    """A picture (already at the board's scale) with its upper left corner at x, y units."""
    if im.dtype != np.uint8:
        im = (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)
    board.alpha_composite(Image.fromarray(im, "RGBA"), (max(0, int(round(x * k))), max(0, int(round(y * k)))))


def scaled(im, k):
    if im.dtype != np.uint8:
        im = (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)
    a = im.astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255.0
    b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    b[..., :3] /= np.maximum(b[..., 3:], 1) / 255.0
    return np.clip(b, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------------- the road's own screen: paper, brass and enamel
PAD = 8                                                     # room round a paper piece for its shadow, in units
BRASS = hx("3c1408", "7a3a0c", "b8701a", "e6a62e", "ffd66a", "fff6c4")
CLASS = {"Mage": hx("1a0f4a", "3524a0", "5a4ae0", "9a8cff", "dcd4ff"), "Warrior": hx("3c0612", "841222", "c8282e", "f2604a", "ffb48c"),
         "Healer": hx("4c2408", "9c5a10", "e09c24", "ffd25a", "fff4bc"), "Tank": hx("0c1e40", "1c4680", "3c7cc0", "7cb8ea", "cfeaff"),
         "Ranger": hx("08300c", "145c20", "2c9034", "66c84c", "c4f29a"), "Skald": hx("3c0a34", "84186c", "c43898", "f07cc4", "ffd0ee"), "Other": hx("1c2034", "3c4664", "6c7c9c", "a4b4c8", "e4ecf4"), "Keeper": hx("1c0c14", "3c1c1c", "5c3024", "7c4830", "a86c40")}


def shaded(im, dx=1, dy=2, k=0.5, soft=1, px=TEX * 2):
    """A paper piece with room round it and its shadow, blown up to twice the unit; px: how many px one step of the paper is."""
    p = PAD // TEX
    q = np.zeros((im.shape[0] + 2 * p, im.shape[1] + 2 * p, 4), np.uint8)
    q[p:-p, p:-p] = im
    return big(under(q, dx, dy, k, soft), px)


GRAIN = 3                                                   # px a step of the paper in a 9-slice's larger file: a unit and a half of the client's, two whole px on his screen (Dec 25)


def ribbon(h, end=30, seed=2, tone=0.0, torn_=True):
    """A strip of paper torn off at both ends, its middle even so that it can be drawn out: a 9-slice of border end + PAD."""
    H, E = h // TEX, end // TEX
    W = 2 * E + 4
    p = paper(W * TEX, h, seed, depth=6.0 if torn_ else 2.0, burn=0.8, folds=False)
    rng = np.random.default_rng(seed)
    y = np.arange(H)
    v = 0.79 + tone - 0.30 * np.exp(-y / 1.6) - 0.42 * np.exp(-(H - 1 - y) / 2.2) + 0.012 * (rng.random(H) - 0.5)
    col = ramp_of(v, PAPER).astype(np.uint8)
    col[0] = PAPER[8]
    fine = np.random.default_rng(seed + 1).random((H, W)) < 0.10
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = col[:, None, :]
    out[..., 3] = 255
    out[fine, :3] = np.clip(out[fine, :3].astype(int) - 14, 0, 255)
    out[:, E - 5:E + 9, :3] = col[:, None, :]             # (all that may be drawn out)
    # the ends: torn, a light lip along the tear
    for side in (0, 1):
        n = lumps((H, 60), 7, seed + 3 + side, 3)[:, 30]
        for j in range(H):
            t = int(round(0.4 + 3.4 * n[j])) if torn_ else (2 if j in (0, H - 1) else 1 if j in (1, H - 2) else 0)
            xs = np.arange(0, t) if side == 0 else np.arange(W - t, W)
            out[j, xs] = 0
            if torn_:
                lip = t if side == 0 else W - 1 - t
                out[j, lip, :3] = PAPER[8] if side else PAPER[7]
                nxt = t + 1 if side == 0 else W - 2 - t
                out[j, nxt, :3] = PAPER[4]
    a = out[..., 3] > 0
    # the outline lies in the strip's own first and last rows, and round its torn ends
    ring = cv2.dilate((~np.pad(a, 1)).astype(np.uint8), np.ones((3, 3), np.uint8))[1:-1, 1:-1].astype(bool) & a
    out[ring] = (52, 22, 24, 255)
    return out


def sheet_card(w, h, seed, lit=False):
    """A torn sheet of its own size, for a way of a fork or what the hand can do; lit: gold light round it."""
    p = paper(w, h, seed, depth=6.0, burn=0.8, folds=False)
    if not lit:
        return shaded(p, 1, 2, 0.5, 1)
    q = np.zeros((p.shape[0] + 8, p.shape[1] + 8, 4), np.uint8)
    q[4:-4, 4:-4] = p
    a = q[..., 3] > 127
    out = q.copy()
    for r, c, k in ((4, (255, 170, 40), 90), (3, (255, 196, 70), 170), (2, (255, 236, 150), 255), (1, (120, 52, 10), 255)):
        m = cv2.dilate(a.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))).astype(bool) & ~a
        out[m] = c + (k,)
    return big(out, TEX * 2)


def smooth_px(draw, w, h, over=8):
    """Draws at eight times the size and takes the middle: crisp steps of one unit, twice as large on the texture."""
    im = Image.new("RGBA", (w * over, h * over), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im), over)
    a = np.asarray(im)[over // 2::over, over // 2::over].copy()
    return a


def pointer(deg, n=48):
    """The needle on a mark's ring: up is straight ahead, turned deg to the right. Half as many units as n."""
    def tri(d, o):
        c, a = n / 2, math.radians(deg)
        g = n / 48.0
        f = lambda x, y: ((c + g * (x * math.cos(a) - y * math.sin(a))) * o, (c + g * (x * math.sin(a) + y * math.cos(a))) * o)
        d.polygon([f(0, -23), f(19, 14), f(0, 7), f(-19, 14)], fill=(40, 6, 12, 255))
        d.polygon([f(0, -18.5), f(14.5, 10), f(0, 4), f(-14.5, 10)], fill=(255, 240, 206, 255))
        d.polygon([f(0, -13.5), f(-10.5, 7), f(0, 2)], fill=(255, 92, 60, 255))
        d.polygon([f(0, -13.5), f(10.5, 7), f(0, 2)], fill=(190, 24, 34, 255))
    im = Image.new("RGBA", (n * 6, n * 6), (0, 0, 0, 0))
    tri(ImageDraw.Draw(im), 6)
    return np.asarray(im.resize((n, n), Image.BOX))


def compass(n=76):
    """A mark's own ring: brass with eight ticks, a deep ground where a piece stands. n units, at twice."""
    m = n * 2
    y, x = np.mgrid[0:m, 0:m] - (m - 1) / 2.0
    d, a = np.hypot(x, y), np.arctan2(y, x)
    R = m / 2 - 6
    out = np.zeros((m, m, 4), np.uint8)
    lit = (-0.6 * x - 0.8 * y) / np.maximum(d, 1)
    g = np.clip(1 - np.hypot(x, y + 18) / (R * 0.95), 0, 1)
    ground = np.array((20, 26, 62))[None, None] * (1 - g[..., None]) + np.array((74, 104, 170))[None, None] * g[..., None]
    q = (d // 1).astype(int)
    out[d <= R, :3] = ground[d <= R]
    out[d <= R, 3] = 255
    b = np.array(BRASS, np.uint8)
    band = (d <= R) & (d > R - 12)
    v = np.where(d > R - 3, np.where(lit > 0.1, 4, 2), np.where(d > R - 9, np.where(lit > 0.35, 4, np.where(lit > -0.25, 3, 2)), np.where(lit > 0, 1, 4)))
    out[band, :3] = b[np.clip(v, 0, 5)][band]
    tick = band & (np.abs(((a / (math.pi / 4)) + 0.5) % 1 - 0.5) < 0.045) & (d < R - 2)
    out[tick, :3] = b[0]
    stud = [(R - 6) * np.array((math.cos(t), math.sin(t))) for t in (math.pi / 8 + k * math.pi / 4 for k in range(8))]
    for sx, sy in stud:
        e = np.hypot(x - sx, y - sy)
        out[e < 3.2, :3] = b[1]
        out[(e < 2.2), :3] = b[5]
    ring = (d <= R + 4) & (d > R)
    out[ring] = (34, 10, 14, 255)
    inner = (d <= R - 12) & (d > R - 15)
    out[inner, :3] = (12, 10, 30)
    return out


def head_frame(n, tone, thick, keeper=False):
    """What lies round a head of n units: brass, a band of enamel in its owner's colour, a dark line; the middle is empty. At twice the unit."""
    m, o = (n + 2 * thick) * 2, 0
    y, x = np.mgrid[0:m, 0:m]
    e = np.minimum.reduce([x, y, m - 1 - x, m - 1 - y])
    cut = 8 if thick < 10 else 14                           # the corners go in steps
    c = np.minimum.reduce([x + y, (m - 1 - x) + y, x + (m - 1 - y), (m - 1 - x) + (m - 1 - y)])
    e = np.minimum(e, ((c - cut) // 4) * 4 // 2 + (e % 2))
    T = thick * 2
    b, k = np.array(BRASS, np.uint8), np.array(CLASS[tone], np.uint8)
    lit = x + y < m
    out = np.zeros((m, m, 4), np.uint8)
    body = (e >= 0) & (e < T)
    a, z = max(3, T // 4), max(6, T // 2)
    v = np.where(e < a + 2, np.where(lit, 4, 2), 3)
    out[body, :3] = b[np.clip(v, 0, 5)][body]
    en = body & (e >= a + 2) & (e < T - a)
    vv = np.where(e == a + 2, np.where(lit, 1, 0), np.where(e >= T - a - 1, np.where(lit, 2, 3), np.where((x // 2 + y // 2) % 9 == 0, 3, 2)))
    out[en, :3] = k[np.clip(vv, 0, 4)][en]
    inn = body & (e >= T - a)
    out[inn, :3] = np.where(lit[..., None], b[1], b[4])[inn]
    out[body, 3] = 255
    out[(e >= 0) & (e < 2)] = (30, 8, 14, 255)
    out[(e >= T - 2) & (e < T)] = (30, 8, 14, 255)
    if thick >= 10:                                         # studs at the corners, or the keeper's notches down one side
        for cx, cy in ((T // 2 + 8, T // 2 + 8), (m - T // 2 - 9, T // 2 + 8), (T // 2 + 8, m - T // 2 - 9), (m - T // 2 - 9, m - T // 2 - 9)):
            q = np.hypot(x - cx, y - cy)
            out[q < 8] = (30, 8, 14, 255)
            out[q < 6.4, :3] = b[2]
            out[(q < 6.4) & (x - cx + y - cy < 0), :3] = b[4]
            out[q < 2.4, :3] = b[5]
        if keeper:
            for i in range(9):
                yy = int(m * 0.20 + i * m * 0.07)
                w = slice(4, T - 5) if i % 5 != 4 else slice(3, T - 3)
                out[yy:yy + 3, w, :3] = (52, 18, 8)
                out[yy + 3:yy + 5, w, :3] = b[5]
    # the shade the frame throws on the head
    sh = (e >= T) & ((x < T + 8) | (y < T + 8))
    out[sh] = (14, 6, 24, 0)
    out[sh, 3] = 96
    return out


def wood_strip(h=36, end=14, seed=4):
    """A slat for a name: a 9-slice, its middle even."""
    m, E = h * 2, end * 2
    W = 2 * E + 8
    w = np.array(BLOCKS["wood"][0], np.uint8)
    rng = np.random.default_rng(seed)
    v = np.clip(np.round(2.0 + 1.1 * (cv2.GaussianBlur(rng.random((m, 1)).astype(np.float32), (1, 5), 0) - 0.5) * 2.2), 1, 3).astype(int)[:, 0]
    out = np.zeros((m, W, 4), np.uint8)
    out[..., :3] = w[v][:, None]
    out[..., 3] = 255
    out[2:5, :, :3], out[m - 6:m - 2, :, :3] = w[4], w[0]
    for x0 in (8, W - 14):                                  # a brass nail at each end
        out[m // 2 - 4:m // 2 + 4, x0 - 1:x0 + 7, :3] = BRASS[0]
        out[m // 2 - 3:m // 2 + 3, x0:x0 + 6, :3] = BRASS[3]
        out[m // 2 - 3:m // 2, x0:x0 + 3, :3] = BRASS[5]
    out[:2], out[-2:] = (30, 8, 14, 255), (30, 8, 14, 255)
    out[:, :2], out[:, -2:] = (30, 8, 14, 255), (30, 8, 14, 255)
    for a, b in ((0, 0), (0, 1), (1, 0)):
        for ys in (slice(a * 2, a * 2 + 2), slice(m - a * 2 - 2, m - a * 2)):
            for xs in (slice(b * 2, b * 2 + 2), slice(W - b * 2 - 2, W - b * 2)):
                out[ys, xs] = 0
    return out


def stick(h=112, end=36, seed=8):
    """The keeper's own plate: a tally stick, dark and old, bound with brass, a notch cut for everything he counts: a 9-slice of border end + PAD, its middle even."""
    m, E, p = h * 2, end * 2, PAD * 2
    W = 2 * E + 24
    w = np.array(hx("140810", "2a1318", "44231f", "5e3427", "7d4a30", "b07646"), np.uint8)
    rng = np.random.default_rng(seed)
    y = np.arange(m)
    v = 2.1 + 1.2 * (cv2.GaussianBlur(rng.random((m, 1)).astype(np.float32), (1, 9), 0)[:, 0] - 0.5) * 1.7 + 0.35 * np.sin(y / 9.0)
    v = np.where(y < 6, 5, np.where(y > m - 9, 0.6, np.clip(v, 1, 3.4)))
    out = np.zeros((m, W, 4), np.uint8)
    out[..., :3] = w[np.round(v).astype(int)][:, None]
    out[..., 3] = 255
    b = np.array(BRASS, np.uint8)
    for x0 in (6, W - 6 - 16):                              # a band of brass at each end
        out[:, x0:x0 + 16, :3] = b[2]
        out[:, x0:x0 + 4, :3], out[:, x0 + 12:x0 + 16, :3] = b[4], b[1]
        for yy in (14, m // 2 - 5, m - 26):
            out[yy:yy + 10, x0 + 4:x0 + 12, :3] = b[1]
            out[yy:yy + 7, x0 + 4:x0 + 10, :3] = b[5]
    for x0 in [28 + 9 * k for k in range(5)] + [W - 32 - 9 * k for k in range(5)]:      # notches along its upper edge
        d = 14
        for k in range(d):
            half = max(1, (d - k) // 4)
            out[k, x0 - half:x0 + half] = 0
            out[k, x0 + half:x0 + half + 2, :3] = w[5]
    out[:2, :, :3] = np.where((out[:2, :, 3:] > 0), (24, 8, 14), 0)
    a = out[..., 3] > 0
    ring = cv2.dilate((~np.pad(a, 1)).astype(np.uint8), np.ones((5, 5), np.uint8))[1:-1, 1:-1].astype(bool) & a
    out[ring] = (24, 8, 14, 255)
    q = np.zeros((m + 2 * p, W + 2 * p, 4), np.uint8)
    q[p:-p, p:-p] = out
    s_ = np.zeros(q.shape[:2], np.float32)
    s_[p + 8:-p + 8 or None, p + 4:-p + 4 or None] = (out[..., 3] > 0)[:q.shape[0] - p - 8 - (p - 8), :]
    free = q[..., 3] == 0
    q[free] = (22, 8, 24, 0)
    q[..., 3] = np.where(free, (s_ * 128).astype(np.uint8), 255)
    return q


def keycap(letter, n=40):
    """A key of brass with its letter, at twice the unit."""
    m = n * 2
    y, x = np.mgrid[0:m, 0:m]
    e = np.minimum.reduce([x, y, m - 1 - x, m - 1 - y])
    c = np.minimum.reduce([x + y, (m - 1 - x) + y, x + (m - 1 - y), (m - 1 - x) + (m - 1 - y)])
    body = (c >= 8)
    b = np.array(BRASS, np.uint8)
    out = np.zeros((m, m, 4), np.uint8)
    out[body] = tuple(BRASS[0]) + (255,)
    out[body & (e >= 3), :3] = b[1]
    top = body & (e >= 3) & (y < m - 14)
    out[top, :3] = np.where((y < 9)[..., None], b[5], np.where((y > m - 20)[..., None], b[2], b[3]))[top]
    face = (x > 10) & (x < m - 11) & (y > 11) & (y < m - 21)
    out[face, :3] = b[4]
    im = Image.fromarray(out, "RGBA")
    d = ImageDraw.Draw(im)
    d.text((m / 2, (m - 9) / 2 + 1), letter, font=ImageFont.truetype("/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-ExtraBold.ttf", int(n * 1.16)), fill=(58, 18, 10, 255), anchor="mm")
    return np.asarray(im)


def health(w, h, full):
    """A line of health on paper: its sunk bed, or what is in it (drawn out to any width); at twice the unit."""
    H = h * 2
    if not full:
        W = w * 2
        out = np.zeros((H, W, 4), np.uint8)
        out[:] = (40, 14, 20, 255)
        out[2:-2, 2:-2] = (84, 40, 38, 255)
        out[2:5, 2:-2] = (58, 24, 28, 255)
        for ys in (slice(0, 2), slice(H - 2, H)):
            for xs in (slice(0, 2), slice(W - 2, W)):
                out[ys, xs] = 0
        return out
    r = hx("7c0c18", "b81c24", "e83c34", "ff7458", "ffc0a0")
    out = np.zeros((H, 8, 4), np.uint8)
    for y in range(H):
        t = y / (H - 1.0)
        out[y, :] = tuple(r[4 if t < 0.12 else 3 if t < 0.40 else 2 if t < 0.72 else 1]) + (255,)
    return out


# ---- what may be found, as small things of blocks
def g_gold():
    v = Vox()
    for x, z, n in ((-5, -3, 5), (4, -2, 7), (-1, 4, 3)):
        for k in range(n):
            o = (k * 7 + n) % 3 - 1
            v.disc(4.2, 2 * k, "plank", x + o * 0.4, z)
            v.disc(4.6, 2 * k + 1, "gold", x + o * 0.4, z)
        v.disc(2.8, 2 * n - 1, "straw", x + ((n - 1) * 7 + n) % 3 * 0.4 - 0.4, z, inner=1.4)
    v.disc(4.6, 0, "gold", 8, 5)
    v.disc(4.2, 1, "gold", 8, 5)
    v.disc(2.6, 1, "straw", 8, 5, inner=1.4)
    return v


def g_food():
    v = Vox()
    v.ball(0, 3, 0, 10, 6, 6, "fur", 2)
    v.ball(0, 1.4, 0, 9.6, 4, 6, "straw", 3)
    v.box(-12, 0, -10, 12, 0, 10, None)
    for x in (-6, -1, 4):                                   # cuts across its back, where the crust broke open
        for z in range(-5, 6):
            q = x + int(round(z * 0.5)) + 1
            for w in (0, 1):
                c = np.nonzero(v.g[q + w + v.R, :, z + v.R])[0]
                if len(c) and c[-1] > 4:
                    v.g[q + w + v.R, c[-1], z + v.R] = ID["cloth"]
    return v


def g_potions():
    v = Vox()
    v.ball(0, 5, 0, 6.4, 5.6, 6.0, "red", 3)
    v.ball(0, 7, 0, 5.4, 3.4, 5.4, "eye", 3)
    v.box(-2, 11, -2, 2, 13, 2, "ice")
    v.box(-3, 14, -3, 3, 14, 3, "gold")
    v.box(-1, 15, -1, 1, 17, 1, "wood")
    v.box(-4, 7, 5, -3, 9, 5, "ice")
    v.lamp(0, 8, 9, (1.0, 0.3, 0.2), 9, 0.5)
    return v


def g_redraws():
    v = Vox()
    for y in range(0, 17):
        for x in range(-6, 7):
            if (y < 14 or x < 3 + (y % 3)) and not (y == 0 and x % 3 == 0):
                v.box(x, y, -1 + (y > 11), x, y, 0 + (y > 11), "cloth")
    for y in (4, 7, 10, 13):
        v.box(-4, y, 1 + (y > 11), 3 if y < 12 else 0, y, 1 + (y > 11), "violet")
    v.box(-1, 1, 1, 1, 2, 1, "red")
    return v


def g_dice():
    v = Vox()
    v.box(-6, 0, -6, 6, 12, 6, "violet")
    for a in ((-3, 9, 7), (3, 3, 7), (0, 6, 7)):
        v.box(a[0] - 1, a[1] - 1, 6, a[0] + 1, a[1] + 1, 6, "gold")
    for a in ((-3, -3), (3, 3), (-3, 3), (3, -3)):
        v.box(a[0] - 1, 12, a[1] - 1, a[0] + 1, 12, a[1] + 1, "gold")
    v.box(6, 5, -1, 6, 7, 1, "gold")
    return v


def g_level():
    v = Vox()
    for i in range(-9, 10):
        for j in range(-9, 10):
            a, r = math.atan2(j, i) + math.pi / 2, math.hypot(i, j)
            k = abs(((a / (2 * math.pi / 5)) + 0.5) % 1 - 0.5) * 2
            if r <= 9.4 - 5.2 * (1 - k) ** 0.0 * k ** 0.9:
                v.box(i, 9 + j, -1 if r > 5 else -2, i, 9 + j, 1 if r > 4 else 2, "lamp" if r < 5 else "gold")
    v.lamp(0, 9, 7, reach=10, k=0.8)
    return v


def g_health():
    v = Vox()
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, y = i / 7.4, j / 7.4 + 0.1
            if (x * x + y * y - 0.72) ** 3 - x * x * y ** 3 * 1.3 < 0:
                v.box(i, 8 + j, -1, i, 8 + j, 1 + (abs(i) < 5 and -3 < j < 4), 0 or "red")
    v.box(-5, 11, 3, -3, 12, 3, "cloth")
    return v


def g_coin():
    """One coin, face on, for the small places."""
    v = Vox()
    for i in range(-8, 9):
        for j in range(-8, 9):
            d = math.hypot(i, j)
            if d <= 8.3:
                v.box(i, 9 + j, -1, i, 9 + j, 1, "gold")
            if 5.6 < d <= 8.3:
                v.set(i, 9 + j, 2, "gold")
    for i in range(-4, 5):
        for j in range(-4, 5):
            if abs(i) + abs(j) <= 4:
                v.set(i, 9 + j, 2, "straw")
    return v


GOODS = {"gold": g_gold, "coin": g_coin, "food": g_food, "potions": g_potions, "redraws": g_redraws, "dice": g_dice, "level": g_level, "health": g_health}


def good(name, units, k=2):
    """A found thing in a picture so many units a side, k pixels a unit: seen from a little above, cut out."""
    v = GOODS[name]()
    e, used = Eye(24, 28), np.argwhere(v.g > 0).astype(np.float32)
    c = np.concatenate([used + np.array(q, np.float32) for q in np.ndindex(2, 2, 2)])
    r, u = c @ e.r, c @ e.up
    mid = e.r * (r.min() + r.max()) / 2 + e.up * (u.min() + u.max()) / 2
    size = int(round(units * k / 2)) * 2
    px = (size - 5 * k) / max(r.max() - r.min(), u.max() - u.min())
    rgba, glow = shoot(v.g, mid, px, (size, size), eye=e, over=3, lamps=v.lamps, amb=0.52, key=0.56, reach=14, rim=0.6)
    return outlined(rgba, glow, line=max(1.4, units / 26.0), light=3)


# ------------------------------------------------------------------------------------------------------------------ into the pack
OUT = os.path.join(REPO, "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Way")
DATA = os.path.join(REPO, "src", "main", "resources", "rpg", "way.json")
STOP_U, NOW_U, SIDE_U, PIN_U = 2.9, 4.1, 1.8, 2.15          # units a block of a piece: a stop, the stop they walk to, a way not taken, a mark
CLOUDS = {"A": (3, 260), "B": (5, 300), "C": (6, 180)}
FORKED = ("fight", "elite", "camp", "seam", "ruin", "stones", "fox", "event", "trader", "shrine")          # what a way may lead to


def cap(n):
    return n[0].upper() + n[1:]


def spots(nodes):
    """For each stop, three places beside it where the ways not taken are laid: off the road to both sides, on the picture and clear of what lies near."""
    line, of = curve(nodes, 40)
    out = []
    for i in range(1, END):
        k = int(np.argmin(np.abs(of - i)))
        a, b = line[max(0, k - 6)], line[min(len(line) - 1, k + 6)]
        t = (b - a) / (np.linalg.norm(b - a) + 1e-6)
        n = np.array((-t[1], t[0]))
        all_ = []
        for along in (0, -46, 40):
            for side in (1, -1):
                for far in (84, 96):
                    p = np.array(nodes[i]) + n * side * far + t * along
                    if not (44 < p[0] < LW - 44 and 62 < p[1] < LH - 34):
                        continue
                    road = np.min(np.hypot(line[:, 0] - p[0], (line[:, 1] - p[1]) * 1.2))
                    others = min(np.hypot(q[0] - p[0], (q[1] - p[1]) * 1.2) for j, q in enumerate(nodes) if j != i)
                    all_.append((-min(road, 58) - min(others, 90) + 0.2 * abs(along) + (far - 84) * 0.4, side, tuple(p)))
        pick = []
        for score, side, p in sorted(all_):
            if all(math.hypot(p[0] - q[0], (p[1] - q[1]) * 1.2) > 62 for q in pick):
                pick.append(p)
            if len(pick) == 3:
                break
        out.append([[round(float(v)) for v in p] for p in pick])
    return out


FORKS = (2, 6, 11)                                          # a land's places where the road can split


def fans(nodes):
    """Where the ways of a split are laid while he chooses: for each fork's place, two spots, three and four, round it, each with room for a large piece and its name: clear of the
    other stops, of the pin that stands before the fork, and of one another."""
    import itertools
    line, of = curve(nodes, 40)

    def over(p, q):
        return max(0.0, min(p[2], q[2]) - max(p[0], q[0])) * max(0.0, min(p[3], q[3]) - max(p[1], q[1]))

    def way(p):
        return p[0] - 74, p[1] - 92, p[0] + 74, p[1] + 60

    def stop(q):
        return q[0] - 42, q[1] - 66, q[0] + 42, q[1] + 26
    out = []
    for i in FORKS:
        k = int(np.argmin(np.abs(of - i)))
        a, b = line[max(0, k - 6)], line[min(len(line) - 1, k + 6)]
        t = (b - a) / (np.linalg.norm(b - a) + 1e-6)
        c = np.array(nodes[i], float)
        me = line[int(np.argmin(np.abs(of - (i - 0.35))))]
        held = [stop(q) for q in nodes] + [(me[0] - 26, me[1] - 62, me[0] + 26, me[1])]
        some = []
        for r in range(104, 236, 8):
            for turn in np.linspace(0, 2 * math.pi, 48, endpoint=False):
                u = np.array((math.cos(turn), math.sin(turn)))
                p = c + u * r * np.array((1, 0.86))
                if not (96 < p[0] < LW - 96 and 110 < p[1] < LH - 66):
                    continue
                road = np.min(np.hypot(line[:, 0] - p[0], (line[:, 1] - p[1]) * 1.2))
                some.append((-sum(over(way(p), h) for h in held) / 700.0 + 0.45 * float(u @ t) - 0.012 * abs(r - 118) + 0.006 * min(road, 60), float(p[0]), float(p[1])))
        some = sorted(some, reverse=True)[:260]
        row = []
        for n in (2, 3):
            best = max(itertools.combinations(some[:260 if n == 2 else 130], n), key=lambda c_: sum(p[0] for p in c_) - sum(over(way(p[1:]), way(q[1:])) for p, q in itertools.combinations(c_, 2)) / 90.0)
            row.append(sorted([[round(p[1]), round(p[2])] for p in best]))
        best += (max(some, key=lambda p: p[0] - sum(over(way(p[1:]), way(q[1:])) for q in best) / 90.0),)     # (four are rare: the fourth is laid beside the three)
        row.append(sorted([[round(p[1]), round(p[2])] for p in best]))
        out.append(row)
    return out


def skies_over(nodes, seed):
    """Where the clouds of each day lie: (kind, x, y of its middle, the day whose dawn takes it), over what nobody has told of yet, thick off the road, none on a stop."""
    rng = np.random.default_rng(seed)
    line, of = curve(nodes, 40)
    out = []
    for day, (lo, hi) in ((2, (4.4, 8.0)), (3, (8.0, 12.0)), (4, (12.0, 13.0))):
        want = {2: 5, 3: 5, 4: 3}[day]
        on = line[(of >= lo) & (of <= hi)]
        box = on[:, 0].min() - 70, on[:, 0].max() + (110 if day < 4 else 40)
        for _ in range(4000):
            if want == 0:
                break
            kind = "ABC"[int(rng.integers(3))]
            w = CLOUDS[kind][1]
            x, y = rng.uniform(*box), rng.uniform(30, LH - 40)
            if x - w / 2 < -40 or x + w / 2 > LW + 40:
                continue
            near = min(abs(x - n[0]) / (w * 0.5 + 26) + abs(y - n[1]) / 86.0 for n in nodes)
            if near < 0.92 or any(abs(x - q[1]) / ((w + CLOUDS[q[0]][1]) * 0.56) + abs(y - q[2]) / 150.0 < 1 for q in out):
                continue
            j = int(np.argmin(np.hypot(line[:, 0] - x, line[:, 1] - y)))
            if not lo <= of[j] <= hi:
                continue
            out.append([kind, int(x), int(y), day])
            want -= 1
    return out


def halved(im):
    a = im.astype(np.float32)
    al = a[..., 3:] / 255.0
    a[..., :3] *= al
    b = cv2.resize(a, (im.shape[1] // 2, im.shape[0] // 2), interpolation=cv2.INTER_AREA)
    b[..., :3] /= np.maximum(b[..., 3:] / 255.0, 1e-3)
    return np.clip(b + 0.5, 0, 255).astype(np.uint8)


def paints(rgb, n):
    """n colours for these pixels, chosen so that a rare bright one (a red cap in a green wood) is not lost: a palette, and each pixel's place in it."""
    q = (rgb.reshape(-1, 3) >> 2).astype(np.int32)
    key = (q[:, 0] << 12) | (q[:, 1] << 6) | q[:, 2]
    uniq, back, count = np.unique(key, return_inverse=True, return_counts=True)
    c = np.stack([(uniq >> 12) & 63, (uniq >> 6) & 63, uniq & 63], 1).astype(np.float32) * 4 + 2
    if len(c) <= n:
        return c.astype(np.uint8), back.astype(np.uint8)
    w = count.astype(np.float32) ** 0.5
    eye = np.array((0.9, 1.15, 0.8), np.float32)
    p = c * eye
    cv2.setRNGSeed(7)
    mid = p[np.random.default_rng(5).choice(len(p), n, replace=False, p=w / w.sum())]
    for _ in range(14):
        d = (p ** 2).sum(1)[:, None] + (mid ** 2).sum(1)[None] - 2 * p @ mid.T
        k = d.argmin(1)
        sw = np.bincount(k, w, n)
        new = np.stack([np.bincount(k, w * p[:, i], n) for i in range(3)], 1) / np.maximum(sw, 1e-6)[:, None]
        far = d.min(1) * w
        empty = np.nonzero(sw < 1e-6)[0]
        if len(empty):
            new[empty] = p[np.argsort(-far)[:len(empty)]]
        mid = new.astype(np.float32)
    k = ((p ** 2).sum(1)[:, None] + (mid ** 2).sum(1)[None] - 2 * p @ mid.T).argmin(1)
    return np.clip(mid / eye + 0.5, 0, 255).astype(np.uint8), k[back].astype(np.uint8)


def few(im, n=256):
    """256 colours at the most, as the game's own interface pictures have them; what is half seen (an edge, a shadow) keeps a few steps of clearness."""
    if im[..., 3].min() == 255:
        pal, at_ = paints(im[..., :3], n)
        q = Image.fromarray(at_.reshape(im.shape[:2]), "P")
        q.putpalette(pal.tobytes())
        return q
    flat = np.unique(im.reshape(-1, 4).view(np.uint32))
    if len(flat) <= 256:
        table = flat.view(np.uint8).reshape(-1, 4)
        q = Image.fromarray(np.searchsorted(flat, im.reshape(-1, 4).view(np.uint32).ravel()).astype(np.uint8).reshape(im.shape[:2]), "P")
        q.putpalette(table[:, :3].tobytes())
        q.info["transparency"] = table[:, 3].tobytes()
        return q
    a = im[..., 3]
    solid, half = a >= 250, (a > 4) & (a < 250)
    pal, at_ = paints(im[..., :3][solid], 208)
    index, table = np.zeros(a.shape, np.uint8), [(0, 0, 0, 0)] + [tuple(int(v) for v in c) + (255,) for c in pal]
    index[solid] = at_ + 1
    light = im[..., :3].astype(int).sum(axis=2)
    for lv in range(8):
        for dark in range(5):
            m = half & (a // 32 == lv) & (np.minimum(4, light // 110) == dark)
            if m.any() and len(table) < 256:
                index[m] = len(table)
                table.append(tuple(int(v) for v in im[m].astype(float).mean(axis=0)))
    t = np.array(table, np.uint8)
    out = Image.fromarray(index, "P")
    out.putpalette(t[:, :3].tobytes())
    out.info["transparency"] = t[:, 3].tobytes()
    return out


def fitted(im, w, h):
    """A picture brought to w by h px, its clear parts lending no colour to its edge."""
    if (im.shape[1], im.shape[0]) == (w, h):
        return im
    return np.asarray(Image.fromarray(im, "RGBA").resize((w, h), Image.LANCZOS)).copy()


def refit():
    """The road's pictures as they lie there, brought to what tools/atlas.py allows them, without painting one again; its 9-slices are painted anew."""
    data = json.load(open(DATA, encoding="utf-8"))
    p = Pack(data["pieces"])
    strips(p)
    for name, m in sorted(data["pieces"].items()):
        path = os.path.join(OUT, name + ".png")
        if m.get("border") or not os.path.exists(path):
            continue
        im = np.asarray(Image.open(path).convert("RGBA"))
        k = im.shape[1] / m["w"]
        if atlas.way(m["w"], m["h"], k) < k - 0.02:
            p.save(name, im, (m["w"], m["h"]), m.get("pad", 0))
    data["pieces"] = p.pieces
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=None, separators=(", ", ": "), ensure_ascii=False)
        f.write("\n")
    print("the road has", len(p.pieces), "pieces (now tools/way_ui.py)")


class Pack:
    """What has been written: each piece's size in units, the room round it and a 9-slice's border. A whole picture is one file, whatever the window (as the kit's card
    pictures are): the pack goes to his machine over a slow road. Only a 9-slice has its two sizes, for its border counts in them."""

    def __init__(self, was=None):
        self.pieces = dict(was or {})

    def save(self, name, im, units, pad=0, border=0, colours=256, true=False):
        """units: how large it is drawn, in ours (tools/zoom.py). true: a 9-slice painted in the client's own units, which units, pad and border are counted in then."""
        if im.dtype != np.uint8:
            im = (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)
        im = im.copy()
        im[im[..., 3] == 0] = 0
        if not border:                                      # (no more pixels than the client's one atlas has room for: tools/atlas.py)
            k = atlas.way(units[0], units[1], im.shape[1] / units[0])
            im = fitted(im, int(round(units[0] * k)), int(round(units[1] * k)))
        if border:
            im = im[:im.shape[0] // 2 * 2, :im.shape[1] // 2 * 2]
        for tail, pic in (("@2x", im), ("", halved(im))) if border else (("", im),):
            q = few(np.ascontiguousarray(pic), colours)
            q.save(os.path.join(OUT, name + tail + ".png"), optimize=True, **({"transparency": q.info["transparency"]} if "transparency" in q.info else {}))
        other = os.path.join(OUT, name + "@2x.png")
        if not border and os.path.exists(other):
            os.remove(other)
        assert true == bool(border), name + ": a 9-slice is painted in the client's own units, and nothing else is"
        own = zoom.Z if true else 1
        self.pieces[name] = {"w": int(round(units[0] / own)), "h": int(round(units[1] / own)), **({"pad": round(pad / own, 4)} if pad else {}), **({"border": border, "file": [im.shape[1] // 2, im.shape[0] // 2]} if border else {"once": True})}


def strips(p):
    """The road's 9-slices, painted in the client's own units: the strip, a small tag, a slat of wood. Their steps are GRAIN px."""
    for name, rib, border in (("Strip", ribbon(52, 28), 24), ("Tag", ribbon(28, 14, 5, 0.05, False), 15)):
        im = shaded(rib, px=GRAIN)
        p.save(name, im, (im.shape[1] / 2, im.shape[0] / 2), PAD // TEX * GRAIN / 2, border, true=True)
    w = wood_strip(26, 10)
    p.save("Slat", w, (w.shape[1] / 2, w.shape[0] / 2), 0, 11, true=True)


LAND_PX = 1.0                                               # pixels a unit of a land's picture (tools/atlas.py: there is one atlas for everything)


def export(parts=("lands", "pieces", "paper")):
    os.makedirs(OUT, exist_ok=True)
    data = json.load(open(DATA, encoding="utf-8")) if os.path.exists(DATA) else {}
    p = Pack({k: v for k, v in data.get("pieces", {}).items()})
    if "lands" in parts:
        for key in LANDS:
            _L, im = land_picture(key)
            im = cv2.resize((im * 255 + 0.5).astype(np.uint8), (int(LW * LAND_PX), int(LH * LAND_PX)), interpolation=cv2.INTER_AREA)
            im = cv2.bilateralFilter(im, 5, 16, 1.6)        # (the finest grain goes: it is what a picture weighs, and nobody sees it)
            im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
            half = int((LW / 2 + 4) * LAND_PX)
            p.save("Land%sL" % cap(key), im[:, :half], (LW / 2 + 4, LH), colours=176)
            p.save("Land%sR" % cap(key), im[:, -half:], (LW / 2 + 4, LH), colours=176)
    if "pieces" in parts:
        for n in PIECES:
            for name, u, fade, line in (("Stop", STOP_U, False, 2.6), ("Now", NOW_U, False, 3.2), ("Pin", PIN_U, False, 2.0)) + ((("Side", SIDE_U, True, 1.8),) if n in FORKED else ()):
                f = outlined(*piece(n, u * PXU), line=line * 0.75, light=u * 1.8)
                p.save(name + cap(n), dim(f) if fade else f, (piece_size(u * PXU)[0] / PXU,) * 2)
        for g in GOODS:
            if g == "coin":
                continue
            p.save("Good" + cap(g), good(g, 88, PXU), (88, 88))
            p.save("Small" + cap(g), good("coin" if g == "gold" else g, 34), (34, 34))
        for k, (seed, w) in CLOUDS.items():
            for i, thin in enumerate((0.0, 0.35, 0.62, 0.84)):
                c = cloud(seed, w, thin)
                H, W = c.shape[0] + 40, c.shape[1] + 16
                q = np.zeros((H, W, 4), np.float32)
                q[34:34 + c.shape[0], 12:12 + c.shape[1], 3] = c[..., 3] * 0.34
                q[..., :3] = np.array((0.06, 0.07, 0.24))
                a = c[..., 3:]
                q[:c.shape[0], :c.shape[1], :3] = q[:c.shape[0], :c.shape[1], :3] * (1 - a) + c[..., :3] * a
                q[:c.shape[0], :c.shape[1], 3] = np.maximum(q[:c.shape[0], :c.shape[1], 3], c[..., 3])
                p.save("Cloud%s%d" % (k, i), q, (W / PXU, H / PXU))
    if "paper" in parts:
        f = frame()
        q = np.zeros((f.shape[0] + 8, f.shape[1] + 8, 4), np.uint8)
        q[4:-4, 4:-4] = f
        q = big(under(q, 3, 4, 0.55, 2), int(TEX * PXU))
        half = int((q.shape[1] / 2 + 4 * PXU) // 2 * 2)
        p.save("FrameL", q[:, :half], (half / PXU, q.shape[0] / PXU), pad=8)
        p.save("FrameR", q[:, -half:], (half / PXU, q.shape[0] / PXU), pad=8)
        for k, (key, name) in enumerate((("wood", "The Waking Wood"), ("reach", "The Golden Reach"), ("cold", "The Standing Cold"))):
            b = plank_board(name, seed=k + 1)
            p.save("Title" + cap(key), b, (b.shape[1] / PXU, b.shape[0] / PXU))
        for n, on in (("PipOn", True), ("PipOff", False)):
            p.save(n, pip(on), (14, 14))
        for n in ("won", "lost", "found", "past"):
            p.save("Seal" + cap(n), seal(n), (30, 30))
        p.save("Halo", big(halo(176), 2), (176, 109))
        p.save("Here", big(pin(), 2), (52, 66))
        p.save("Compass", compass(), (76, 76))
        for i in range(24):
            p.save("Needle%02d" % i, pointer(15 * i, 56), (28, 28))
        strips(p)
        for n, (cw, ch, seed) in {"Hand": (660, 112, 31), "Found": (430, 104, 37), "Wide": (580, 194, 41), "Mid": (520, 194, 42), "Slim": (424, 194, 43)}.items():
            p.save(n, sheet_card(cw, ch, seed), (cw + 2 * PAD, ch + 2 * PAD), PAD)
            if n in ("Wide", "Mid", "Slim"):                # (the one he walks at has a gold edge; Low: where no way has more than two lines to say)
                p.save(n + "On", sheet_card(cw, ch, seed, True), (cw + 16, ch + 16), PAD)
                p.save(n + "Low", sheet_card(cw, 136, seed + 10), (cw + 2 * PAD, 136 + 2 * PAD), PAD)
                p.save(n + "LowOn", sheet_card(cw, 136, seed + 10, True), (cw + 16, 136 + 16), PAD)
        for l in "F2":
            p.save("Key" + l, keycap(l), (40, 40))
        for t in CLASS:
            p.save("Ring" + t, head_frame(50, t, 6), (62, 62))
            p.save("Head" + t, head_frame(124, t, 12, t == "Keeper"), (148, 148))
        p.save("HpBed", health(60, 9, False), (60, 9))
        p.save("HpFill", health(60, 7, True), (4, 7))
    have = {os.path.basename(f)[:-4] for f in os.listdir(OUT) if f.endswith(".png") and "@2x" not in f}
    data["pieces"] = {k: v for k, v in sorted(p.pieces.items()) if k in have}
    data["map"] = {"sheet": list(SHEET), "window": list(WINDOW), "land": [LW, LH], "foot": {n: [round(v, 1) for v in foot(u)] for n, u in (("Stop", STOP_U), ("Now", NOW_U), ("Side", SIDE_U), ("Pin", PIN_U))},
                   "lands": {k: {"nodes": [list(n) for n in NODES[k]], "pips": [[[round(x, 1), round(y, 1)] for x, y in way_pips(NODES[k], leg, clear_=38)] for leg in range(END)],
                                 "sides": spots(NODES[k]), "fans": fans(NODES[k]), "clouds": skies_over(NODES[k], i + 2)} for i, k in enumerate(LANDS)}}
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=None, separators=(", ", ": "), ensure_ascii=False)
        f.write("\n")
    print("wrote", len(p.pieces), "pieces,", sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) // 1024, "KB")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "land":
        import time
        t = time.time()
        land = LANDS[a[1]]()
        t1 = time.time()
        rgba, glow = land.shot(over=1, pxu=1.0, looks=5, suns=3) if "--quick" in a else land.shot()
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
    if a and a[0] == "bits":
        c = Image.new("RGB", (1700, 1500), (96, 132, 70))
        def lay(f, x, y):
            im = to_image(f) if f.dtype != np.uint8 else Image.fromarray(f, "RGBA")
            c.paste(im, (x, y), im)
            return im.size
        y = 10
        for q, name in enumerate(("The Waking Wood", "The Golden Reach", "The Standing Cold")):
            sz = lay(plank_board(name, seed=q + 1), 10 + 560 * q if q < 3 else 0, y)
        y += 170
        x = 10
        for t in (0.0, 0.35, 0.62, 0.84):
            sz = lay(cloud(3, 260, t), x, y)
            x += 410
        y += 330
        lay(under(paper(620, 220, 3), 3, 4, 0.5, 1).repeat(3, 0).repeat(3, 1)[:640], 10, y)
        for q in range(2):
            lay(np.repeat(np.repeat(pip(q == 0), 3, 0), 3, 1), 1000 + 100 * q, y)
        for q, n in enumerate(("won", "lost", "found", "past")):
            lay(big(seal(n), 2), 1000 + 130 * q, y + 120)
        c.save(a[1] if len(a) > 1 else "/tmp/y10-road/bits.png")
    if a and a[0] == "road":
        c = Image.new("RGB", (1900, 1300), (96, 132, 70))

        def lay(f, x, y):
            im = to_image(f) if f.dtype != np.uint8 else Image.fromarray(f, "RGBA")
            c.paste(im, (x, y), im)
            return x + im.width + 14
        x = lay(shaded(ribbon(56)), 10, 10)
        x = lay(shaded(ribbon(30, 14, 5, 0.05, False)), x, 10)
        x = lay(wood_strip(), x, 10)
        for l in "F2":
            x = lay(keycap(l), x, 10)
        x = lay(compass(), x, 10)
        for q in range(0, 360, 45):
            x = lay(pointer(q), x, 30)
        x = 10
        for t in CLASS:
            x = lay(head_frame(50, t, 6), x, 190)
        for t in ("Warrior", "Healer", "Keeper"):
            x = lay(head_frame(128, t, 12, t == "Keeper"), x, 190)
        x = 10
        for g in GOODS:
            x = lay(good(g, 84), x, 520)
        for g in GOODS:
            x = lay(good(g, 34), x, 560)
        x = lay(sheet_card(440, 190, 21), 10, 720)
        x = lay(sheet_card(440, 190, 21, True), x, 720)
        lay(health(60, 8, False), 10, 1150)
        lay(np.repeat(health(60, 8, True), 12, 1), 160, 1150)
        c.save(a[1] if len(a) > 1 else "/tmp/y10-road/road.png")
    if a and a[0] == "export":
        export(a[1:] or ("lands", "pieces", "paper"))
