"""A lens for our block models (Dec 25, 2026): a scene of them as a film would light it, for the pictures on the cards.

fast3.py draws for the eye of a fight: a sun, a flat shade, thirty pictures a second. This is for one picture at a time. Light goes where light goes (lens7.c traces it):
a flame lights what stands beside it and in the flame's own shape, a wall gives its colour back to what is before it, steel mirrors, ice lets through, air has dust in it,
what is far from the point looked at goes soft. The models, their textures and their clips are the pack's own, texel for texel.

    s = Stage()
    s.use("stone", layer=1); s.add(model, pose, turn, size, at)          what fast3.Scene takes; band6.stand(s, ...) works as it is
    s.lamp((1, 2, 0), (1, .6, .2), 30); s.sun((-1, 1, .4), (.5, .6, 1), 2)
    shot = s.shoot(eye, look, fov, (784, 612), spp=24, focus=None, open_=0.04)
    rgb = shot.light(sky=picture)                                        light as numbers without an upper end (H, W, 3); hand7.py makes a painting of it

A layer is a number from 0 to 7 that says whose a face is (0 what is far, 1 the ground, 2 and 3 who it is about, 4 who it happens to, 5 what flies, 6 light and sparks, 7 what
is before all): shot.layer(2, 3) is how much of each pixel they cover.
"""
import contextlib
import ctypes
import hashlib
import math
import os
import subprocess

import cv2
import numpy as np

import fast3 as F3

HERE = os.path.dirname(os.path.abspath(__file__))
PX, CH = F3.PX, 36
_lib = None
_f, _u8, _i = (np.ctypeslib.ndpointer(t, flags="C") for t in (np.float32, np.uint8, np.int32))


def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, "lens7.c")
        so = os.path.expanduser("~/.cache/fragment/lens7-%s.so" % hashlib.sha1(open(src, "rb").read()).hexdigest()[:12])
        if not os.path.exists(so):
            os.makedirs(os.path.dirname(so), exist_ok=True)
            tmp = "%s.%d" % (so, os.getpid())
            subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", "-o", tmp, src, "-lm"], check=True, stderr=subprocess.DEVNULL)
            os.replace(tmp, so)
        L = ctypes.CDLL(so)
        pp, c, fl = ctypes.POINTER(ctypes.c_void_p), ctypes.c_int, ctypes.c_float
        L.trace.argtypes = [_f, _f, _u8, _f, _i, _i, _u8, c, pp, _i, _f, _f, c, _f, _f, _f, c, c, c, c, c, c, ctypes.c_uint32, ctypes.c_uint32, _f]
        L.calm.argtypes = [_f, _f, _f, _f, c, c, c, fl, fl, fl]
        L.strokes.argtypes = [_f, _f, _f, _f, c, c, fl]
        L.hairs.argtypes = [_f, _f, _f, c, c, c, fl]
        L.touches.argtypes = [_f, _f, _f, _f, _f, c, c, fl, fl, fl, fl, fl, fl, ctypes.c_uint32]
        _lib = L
    return _lib


def lin(c):
    """A colour as it is written (0..255 or #rrggbb) as light."""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    return np.asarray(c, np.float32) ** 2.2 / 255 ** 2.2


#        glow  from  to    shine rough metal thru  bend  tint of what goes through  frost relief leak gain edge gives
MATS = {
    "plain": (3.2, 0.42, 0.86, 0.025, 0.80, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.35, 0.0, 1.0, 0.45, 1.0),
    "cloth": (3.2, 0.42, 0.86, 0.015, 0.90, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.30, 0.10, 1.0, 0.35, 1.0),
    "skin": (3.2, 0.42, 0.86, 0.025, 0.62, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.10, 0.12, 1.0, 0.35, 1.0),
    "stone": (3.2, 0.42, 0.86, 0.040, 0.70, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.75, 0.0, 1.0, 0.70, 1.0),
    "wood": (3.2, 0.42, 0.86, 0.035, 0.66, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.60, 0.0, 1.0, 0.55, 1.0),
    "steel": (3.2, 0.42, 0.86, 0.040, 0.42, 0.80, 0.0, 1.0, 1, 1, 1, 0.0, 0.32, 0.0, 1.0, 0.75, 1.0),
    "gold": (3.2, 0.55, 0.95, 0.040, 0.40, 0.75, 0.0, 1.0, 1, 1, 1, 0.0, 0.30, 0.0, 1.0, 0.75, 1.0),
    "ice": (0.0, 0.42, 0.86, 0.060, 0.22, 0.0, 0.72, 1.12, 0.72, 0.90, 1.0, 0.05, 0.40, 0.0, 1.0, 0.80, 1.0),
    "glass": (0.0, 0.42, 0.86, 0.060, 0.12, 0.0, 0.88, 1.06, 0.92, 0.98, 1.0, 0.0, 0.10, 0.0, 1.0, 0.60, 1.0),
    "leaf": (3.2, 0.42, 0.86, 0.030, 0.60, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.40, 0.55, 1.0, 0.30, 1.0),
    "ground": (3.2, 0.42, 0.86, 0.020, 0.80, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.80, 0.0, 1.0, 0.25, 1.0),
    "snow": (3.2, 0.42, 0.86, 0.045, 0.45, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.45, 0.15, 1.0, 0.35, 1.0),
    "wet": (3.2, 0.42, 0.86, 0.070, 0.26, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.70, 0.0, 0.9, 0.40, 1.0),
    "light": (3.2, 0.20, 0.80, 0.0, 0.90, 0.0, 0.0, 1.0, 1, 1, 1, 0.0, 0.0, 0.0, 1.0, 0.0, 1.0),
}
FIELDS = ("glow", "from_", "to", "shine", "rough", "metal", "through", "bend", "tr", "tg", "tb", "frost", "relief", "leak", "gain", "edge", "gives")


def metals(atlas, steel=True, gold=False):
    """A texture whose steel (grey, bluish) or gold texels say that they are metal: by their alpha, 128 to 254 (lens7.c spot)."""
    a = atlas.copy()
    rgb = a[..., :3].astype(np.float32) / 255
    hi, lo = rgb.max(-1), rgb.min(-1)
    sat = (hi - lo) / np.maximum(hi, 1e-3)
    k = np.zeros(hi.shape, np.float32)
    if steel:
        cool = rgb[..., 2] >= rgb[..., 0] - 0.02
        k = np.maximum(k, np.clip((0.40 - sat) / 0.16, 0, 1) * np.clip((hi - 0.16) / 0.20, 0, 1) * cool)
    if gold:
        hue = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[..., 0]
        k = np.maximum(k, np.clip((sat - 0.34) / 0.16, 0, 1) * np.clip((hi - 0.42) / 0.20, 0, 1) * ((hue > 27) & (hue < 56)))
    seen = a[..., 3] >= 128
    a[..., 3] = np.where(seen, np.where(k > 0.05, 128 + (126 * np.clip(k, 0, 1)), 255), 0).astype(np.uint8)
    return np.ascontiguousarray(a)


class Stage(F3.Scene):
    """What stands before the lens. add, faces and band6.stand put things into it as into a fast3.Scene; use() says what they are made of and whose they are."""

    def __init__(self):
        super().__init__()
        self.m, self.y = [], []                                # each face's material and layer
        self.table, self.lights = [], []
        self.kept, self.metal = {}, {}
        self.now = (self.mat("plain"), 1, None, None)
        self.air = dict(thick=0.0, colour=(1, 1, 1), ahead=0.35, low=0.0, high=3.0, lumps=0.0, grain=0.8, ambient=1.0, near=0.2)
        self.sky = dict(up=(0.10, 0.14, 0.24), side=(0.16, 0.18, 0.24), down=(0.06, 0.05, 0.05), k=1.0)

    # ---- what a thing is
    def mat(self, name, **o):
        key = (name, tuple(sorted(o.items())))
        if key not in self.kept:
            row = dict(zip(FIELDS, MATS[name]))
            row.update(o)
            self.kept[key] = len(self.table)
            self.table.append([float(row[f]) for f in FIELDS])
        return self.kept[key]

    @contextlib.contextmanager
    def use(self, mat="plain", layer=None, cast=None, metal=None, **o):
        """Everything added inside is of this material and layer. cast=False: it throws no shadow. metal: "steel", "gold" or "both": those texels of its texture are metal."""
        was = self.now
        self.now = (self.mat(mat, **o), was[1] if layer is None else layer, cast, metal)
        self.pad(was)
        try:
            yield self
        finally:
            self.pad(self.now)
            self.now = was

    def pad(self, now):
        """What another module put into the lists by itself (reel6.Ground) is of the material that holds now."""
        for i in range(len(self.m), len(self.v)):
            self.m.append(np.full(len(self.v[i]), now[0], np.int32))
            self.y.append(np.full(len(self.v[i]), now[1], np.uint8))

    def faces(self, faces, atlas, turn=None, size=1.0, at=(0, 0, 0), tint=None, extra=0):
        v, n, l, f = faces
        if len(v) == 0:
            return
        mat, layer, cast, metal = self.now
        metal = getattr(self, "of", None) or metal
        if metal:
            key = (id(atlas), metal)
            if key not in self.metal:
                self.metal[key] = metals(atlas, metal in ("steel", "both"), metal in ("gold", "both"))
            atlas = self.metal[key]
        flat = (f & F3.TWO) > 0
        glow = (f & F3.FULL) > 0
        f = f & ~np.uint8(F3.NOSHADE) if cast else f
        if cast is False:
            f = f | F3.NOSHADE
        elif cast is None:
            f = np.where(flat & glow, f | F3.NOSHADE, f)                      # (a drawing of light throws no shadow)
        super().faces((v, n, l, f.astype(np.uint8)), atlas, turn, size, at, tint, extra)
        self.m.append(np.full(len(v), mat, np.int32))
        self.y.append(np.full(len(v), layer, np.uint8))

    def add(self, model, pose=None, turn=None, size=1.0, at=(0, 0, 0), tint=None, extra=0):
        self.of = getattr(model, "metal", None)                 # (a model may say itself which of its texels are metal)
        self.faces(model.faces(pose), model.atlas, turn, size, at, tint, extra)
        self.of = None

    # ---- light
    def lamp(self, at, colour, power=10.0, radius=0.12, reach=0.0, to=None, cone=None, hard=True):
        """A small ball of light, unseen. power: about how bright a white wall a block away is; to and cone (degrees): a spot; hard=False: it throws no shadow."""
        c = lin(colour) if isinstance(colour, str) else np.asarray(colour, float)
        c = c / max(1e-6, float(c.max())) * power
        way = np.asarray(to, float) - np.asarray(at, float) if to is not None else np.zeros(3)
        self.lights.append([0, *at, *c, radius, reach, math.cos(math.radians(cone / 2)) if cone else -1, *way, 0 if hard else 1, 0, 0])

    def sun(self, way, colour, power=2.0, wide=2.0):
        """Light from far off, from the side the way points to. wide: degrees."""
        c = lin(colour) if isinstance(colour, str) else np.asarray(colour, float)
        c = c / max(1e-6, float(c.max())) * power
        self.lights.append([1, *way, *c, math.radians(wide), 0, -1, 0, 0, 0, 0, 0, 0])

    # ---- the picture
    def shoot(self, eye, look, fov, size=(784, 612), spp=16, open_=0.0, focus=None, roll=0.0, shift=(0, 0), only=None, rows=None, bounces=3, seed=1, threads=2, cut=None):
        """size in px; fov: the picture's height in degrees; open_: how wide the lens is (blocks), focus: how far off it is sharp (None: at look); shift: the middle moved,
        shares of the picture; only: the layers the eye sees (the others still give light and shadow); rows: a part of the picture alone;
        cut: (x, y, half): the same eye on a part of its picture, its middle and half its height in shares of the whole picture's height, measured from the whole's middle."""
        L = lib()
        self.pad(self.now)
        W, H = size
        v = np.ascontiguousarray(np.concatenate(self.v) / PX, np.float32)
        lay, fl = np.ascontiguousarray(np.concatenate(self.l), np.float32), np.ascontiguousarray(np.concatenate(self.f), np.uint8)
        tint, tid = np.ascontiguousarray(np.concatenate(self.c), np.float32), np.ascontiguousarray(np.concatenate(self.t), np.int32)
        mid, layer = np.ascontiguousarray(np.concatenate(self.m)), np.ascontiguousarray(np.concatenate(self.y))
        ptr = (ctypes.c_void_p * len(self.tex))(*[a.ctypes.data for a in self.tex])
        wh = np.array([[a.shape[1], a.shape[0]] for a in self.tex], np.int32).reshape(-1)
        eye, look = np.asarray(eye, float), np.asarray(look, float)
        ahead = (look - eye) / np.linalg.norm(look - eye)
        right = np.cross(ahead, (0, 1, 0))
        right /= np.linalg.norm(right)
        up = np.cross(right, ahead)
        if roll:
            c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
            right, up = right * c + up * s, up * c - right * s
        focal = (H / 2) / math.tan(math.radians(fov) / 2)
        axis = (W * (0.5 + shift[0]), H * (0.5 + shift[1]))
        if cut is not None:
            focal *= 0.5 / cut[2]
            axis = (W / 2 - cut[0] * H * 0.5 / cut[2], H / 2 - cut[1] * H * 0.5 / cut[2])
        cam = np.array([*eye, *right, *up, *ahead, focal, open_, focus or float(np.linalg.norm(look - eye)), *axis], np.float32)
        lamps = np.array(self.lights, np.float32).reshape(-1, 16) if self.lights else np.zeros((1, 16), np.float32)
        k = self.sky
        env = np.array([*k["up"], *k["side"], *k["down"], k["k"], 0, 0], np.float32)
        a = self.air
        fog = np.array([a["thick"], *a["colour"], a["ahead"], a["low"], a["high"], a["lumps"], a["grain"], a["ambient"], a["near"], 0], np.float32)
        y0, y1 = rows or (0, H)
        out = np.zeros((y1 - y0, W, CH), np.float32)
        mask = 0xffffffff if only is None else sum(1 << i for i in only)
        os.environ.setdefault("OMP_NUM_THREADS", str(threads))
        L.trace(v.reshape(-1), lay.reshape(-1), fl, tint.reshape(-1), tid, mid, layer, len(v), ptr, wh, np.array(self.table, np.float32).reshape(-1), lamps.reshape(-1), len(self.lights), env, fog, cam, W, H, y0, y1, spp,
                bounces, mask, seed, out.reshape(-1))
        shot = Shot(out, dict(eye=eye, right=right, up=up, ahead=ahead, focal=focal, w=W, h=H, cx=cam[15], cy=cam[16], y0=y0))
        return shot


def quieted(img, guide, var, steps, sn, sz, sl):
    h, w = var.shape
    a, g, v = np.ascontiguousarray(img, np.float32), np.ascontiguousarray(guide, np.float32), np.ascontiguousarray(var, np.float32)
    for k in range(steps):
        b = np.empty_like(a)
        lib().calm(a.reshape(-1), b.reshape(-1), g.reshape(-1), v.reshape(-1), w, h, 1 << k, sn, sz, sl)
        a, v = b, v * 0.35
    return a


class Shot:
    """What the lens saw, in parts, so that each can be made quiet by its own measure."""

    def __init__(self, a, cam):
        self.a, self.cam = a, cam
        self.h, self.w = a.shape[:2]

    def layer(self, *which):
        return np.clip(sum(self.a[..., 18 + i] for i in which), 0, 1)

    def at(self, p):
        """Where a place in the scene is in the picture, px, and how far off."""
        c = self.cam
        d = np.asarray(p, float) - c["eye"]
        z = float(d @ c["ahead"])
        return c["cx"] + c["focal"] * float(d @ c["right"]) / z, c["cy"] - c["focal"] * float(d @ c["up"]) / z - c["y0"], z

    @property
    def normal(self):
        n = self.a[..., 13:16]
        return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4)

    @property
    def depth(self):
        return self.a[..., 16]

    def light(self, sky=None, quiet=True, air=1.0):
        """The picture as light, H W 3. sky: what lies behind everything, H W 3 light."""
        a = self.a
        guide = np.dstack([self.normal, a[..., 30]])
        spread, var = a[..., 0:3] / np.maximum(a[..., 17:18], 0.02), a[..., 29] / np.maximum(a[..., 17], 0.02) ** 2     # (at an edge only a part of a pixel is covered)
        if quiet:
            var = cv2.GaussianBlur(var, (0, 0), 1.5)
            spread = quieted(spread, guide, var, 4, 0.10, 0.06, 3.0)
            fogged = cv2.GaussianBlur(a[..., 9:12], (0, 0), 5.0)
            shine = a[..., 6:9] - a[..., 26:29] * a[..., 12:13]
            e = shine.sum(-1)
            shine = quieted(shine, guide, cv2.GaussianBlur((e - cv2.GaussianBlur(e, (0, 0), 1.2)) ** 2, (0, 0), 2.0), 2, 0.05, 0.04, 1.4) + a[..., 26:29] * a[..., 12:13]
        else:
            fogged, shine = a[..., 9:12], a[..., 6:9]
        out = spread * a[..., 3:6] * a[..., 12:13] + shine + fogged * air
        if sky is not None:
            out = out + sky * a[..., 31:34]
        return np.maximum(out, 0)

    @property
    def glow(self):
        return self.a[..., 26:29]
