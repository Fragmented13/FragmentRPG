"""The painter's hand over what the lens saw (Dec 25, 2026): light becomes colour, shadows turn to a second hue, what glows spreads, strokes follow the forms, the rim of who it
is about is drawn where it meets what lies behind, sparks and glints are set last. lens7.py takes the picture, this makes a card's painting of it.

    im = Hand(shot, light, dark="#1a0f3a", warm="#ffb060").film()...      see film(), brushed(), inked(): three manners
"""
import math

import cv2
import numpy as np

import lens7 as L

LUM = np.array([0.30, 0.59, 0.11], np.float32)


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s) if s > 0.05 else a


def lum(a):
    return a @ LUM


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def srgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    return np.asarray(c, np.float32) / 255


def tone(x):
    """Light to colour: a film's curve, its shoulder soft, so that a flame goes from orange over yellow to white and never to a flat patch."""
    x = np.maximum(x, 0)
    a = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14)
    return np.clip(a, 0, 1) ** (1 / 2.2)


def bloom(glow, k=1.0, cap=3.0, sizes=((2.2, 0.30), (7, 0.26), (22, 0.24), (60, 0.20))):
    g = np.minimum(glow, cap)
    h, w = g.shape[:2]
    out = np.zeros_like(g)
    for s, a in sizes:
        q = max(1, int(s // 5))
        small = cv2.resize(g, (max(1, w // q), max(1, h // q)), interpolation=cv2.INTER_AREA) if q > 1 else g
        b = blur(small, s / q)
        out += (cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR) if q > 1 else b) * a
    return out * k


def flow(gray, soft=3.0):
    """Which way the picture's lines run at each place, and how clearly: (cos, sin, 0..1)."""
    gx, gy = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    a, b, c = blur(gx * gx, soft), blur(gx * gy, soft), blur(gy * gy, soft)
    d = np.sqrt(np.maximum((a - c) ** 2 + 4 * b * b, 0))
    l1, l2 = (a + c + d) / 2, (a + c - d) / 2
    ang = 0.5 * np.arctan2(2 * b, a - c) + math.pi / 2
    return np.dstack([np.cos(ang), np.sin(ang), np.clip((l1 - l2) / (l1 + l2 + 1e-6), 0, 1)]).astype(np.float32)


def strokes(rgb, way, rad, sharp=8.0):
    h, w = rgb.shape[:2]
    a = np.ascontiguousarray(rgb, np.float32)
    out = np.empty_like(a)
    r = np.ascontiguousarray(np.broadcast_to(np.asarray(rad, np.float32), (h, w)), np.float32)
    L.lib().strokes(a.reshape(-1), out.reshape(-1), np.ascontiguousarray(way, np.float32).reshape(-1), r.reshape(-1), w, h, sharp)
    return out


def swayed(way, clear=0.25, lay=(0.86, -0.5)):
    """The same lines, but where the picture has none the hand's own slant."""
    k = smooth(clear * 0.4, clear * 1.6, way[..., 2])[..., None]
    a = np.asarray(lay, np.float32) / np.linalg.norm(lay)
    d = way[..., :2] * np.where((way[..., :2] @ a) < 0, -1, 1)[..., None]
    v = d * k + a * (1 - k)
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-5)
    return np.dstack([v, way[..., 2:3]]).astype(np.float32)


class Canvas:
    """Paint laid on in touches, and how thick it lies."""

    def __init__(self, c, seed=1):
        self.c, self.b, self.seed = np.ascontiguousarray(c, np.float32).copy(), np.full(c.shape[:2], 0.3, np.float32), seed
        self.h, self.w = c.shape[:2]

    def lay(self, src, way, where, long_, wide, apart=None, keep=0.35, shake=0.06, thick=0.9):
        self.seed += 1
        f = lambda a: np.ascontiguousarray(a, np.float32).reshape(-1)
        wh = np.broadcast_to(np.asarray(where, np.float32), (self.h, self.w))
        L.lib().touches(self.c.reshape(-1), self.b.reshape(-1), f(src), f(way), f(wh), self.w, self.h, long_, wide, apart or max(1.5, wide * 1.15), keep, shake, thick, self.seed)
        return self

    def relief(self, k=0.5, soft=0.6):
        """The light from the upper left on the thickness of the paint."""
        b = blur(self.b, soft)
        d = (np.roll(b, 1, 0) - np.roll(b, -1, 0)) * 0.8 + (np.roll(b, 1, 1) - np.roll(b, -1, 1)) * 0.6
        return np.clip(self.c * (1 - k * np.clip(d, -0.5, 0.5))[..., None], 0, 1)


def hairs(shape, way, seed=1, steps=11, grain=1.0):
    """The marks of a brush's hairs, along the lines: -1..1."""
    h, w = shape
    rng = np.random.default_rng(seed)
    n = rng.random((h, w)).astype(np.float32)
    n = blur(n, 0.7 * grain)
    out = np.empty((h, w), np.float32)
    L.lib().hairs(np.ascontiguousarray(n).reshape(-1), out.reshape(-1), np.ascontiguousarray(way, np.float32).reshape(-1), w, h, steps, 1.0)
    out -= out.mean()
    return np.clip(out / (2.2 * out.std() + 1e-6), -1, 1)


def graded(c, dark="#1a1038", light=None, deep=0.55, sat=1.12, contrast=1.10, lift=0.02):
    """Colour in 0..1: its shadows go to a second hue, its lights to a third, its middle stands out."""
    y = lum(c)[..., None]
    c = np.clip(y + (c - y) * sat, 0, 1.3)
    d = srgb(dark)
    k = deep * (1 - smooth(0.0, 0.52, y)) ** 1.4
    c = c * (1 - k) + (d * (0.30 + 2.3 * y)) * k
    if light is not None:
        l = srgb(light)
        k = 0.30 * smooth(0.62, 1.0, y)
        c = c * (1 - k) + np.minimum(1, l * (0.35 + 0.85 * y)) * k
    c = np.clip(c, 0, 1)
    c = c + (contrast - 1) * (c - 0.42) * (1 - np.abs(2 * c - 1) ** 2)
    return np.clip(c * (1 - lift) + d * lift, 0, 1)


def edge_of(m, wide=1.6):
    """Just outside a shape (how much of each pixel it covers): 0..1."""
    k = max(1, int(round(wide * 2)) | 1)
    grown = blur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k + 2, k + 2))), 0.7)
    return np.clip(grown - m, 0, 1)


def inside(m, wide=2.0):
    k = int(round(wide * 2)) | 1
    return np.clip(m - blur(cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k + 2, k + 2))), 0.8), 0, 1)


def over(c, col, a):
    a = a[..., None] if a.ndim == 2 else a
    return c * (1 - a) + srgb(col) * a if isinstance(col, str) else c * (1 - a) + col * a


def star(c, x, y, r, col, k=1.0, turn=0.0, arms=4, thin=0.055):
    """A glint: a few thin rays and a hot heart, added as light."""
    h, w = c.shape[:2]
    R = int(r * 1.2) + 2
    x0, x1, y0, y1 = max(0, int(x) - R), min(w, int(x) + R + 1), max(0, int(y) - R), min(h, int(y) + R + 1)
    if x0 >= x1 or y0 >= y1:
        return c
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - x, yy - y
    v = np.zeros_like(dx)
    for i in range(arms // 2):
        a = math.radians(turn) + math.pi * i / (arms // 2)
        u, q = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        ln = r * (1.0 if i % 2 == 0 else 0.62)
        t = np.clip(1 - np.abs(u) / ln, 0, 1)
        v = np.maximum(v, np.clip(1 - np.abs(q) / (r * thin * t + 0.35), 0, 1) * t ** 0.7)
    v += np.exp(-(dx * dx + dy * dy) / (0.10 * r) ** 2) * 0.9 + np.exp(-(dx * dx + dy * dy) / (0.36 * r) ** 2) * 0.28
    a = np.clip(v * k, 0, 1)[..., None]
    s = c[y0:y1, x0:x1]
    c[y0:y1, x0:x1] = 1 - (1 - s) * (1 - np.clip(srgb(col) if isinstance(col, str) else col, 0, 1) * a)
    return c


class Hand:
    """One picture in work. who: the layers it is about (sharp, textured, with a rim); front: what flies before all."""

    def __init__(self, shot, light, who=(2, 3), other=(4,), front=(5, 6, 7), scale=None):
        self.shot, self.light = shot, light
        self.h, self.w = light.shape[:2]
        self.k = scale or self.w / 860.0                         # how large a stroke is: everything is meant for a picture 860 px wide
        self.who, self.other, self.front = shot.layer(*who), shot.layer(*other), shot.layer(*front)
        self.body = np.clip(self.who + self.other, 0, 1)

    # ---- the way from light to colour, shared by all manners
    def colour(self, ex=1.0, bloom_=1.0, cap=3.0, tint=None, **grade):
        x = self.light * ex
        g = np.minimum(self.shot.glow, cap) * ex
        hot = np.maximum(x - 1.1, 0)
        b = bloom(g * 0.8 + np.minimum(hot, 2.0) * 0.5, bloom_, 9)
        b = b * (1 - 0.72 * blur(self.body, 1.0 * self.k))[..., None]                   # a halo is round a body, not over it: what is dark on it stays dark
        if tint is not None:
            t = L.lin(tint)
            b = b * 0.45 + lum(b)[..., None] * t / max(1e-3, float(lum(t))) * 0.55
        return graded(tone(x + b), **grade)

    def film(self, ex=1.0, bloom_=1.0, cap=3.0, tint=None, line="#0c0620", lines=0.75, rim=None, rim_way=(-0.6, -0.8), rim_k=0.6, paint=1.0, relief=0.5, seed=1, vignette=0.55, grain=0.008, lay=(0.86, -0.5), **grade):
        """A film still a painter went over: what lies behind is laid on in touches, who it is about keeps its texels under a lighter hand."""
        k = self.k
        c = self.colour(ex, bloom_, cap, tint, **grade).astype(np.float32)
        near = np.clip(blur(self.body, 1.6 * k) + blur(self.front, 1.2 * k) * 0.9, 0, 1)
        # behind: calm masses first, then touches from broad to fine, the finest only where there is something to say
        way = swayed(flow(blur(lum(c), 1.6 * k), 4.0 * k), 0.30, lay)
        calm = strokes(c, way, 5.0 * k * (1 - near))
        far = np.clip(1 - near * 1.15, 0, 1)
        busy = np.clip(blur(np.abs(lum(calm) - blur(lum(calm), 5 * k)), 3 * k) * 16, 0, 1)
        p = Canvas(calm, seed)
        for ln, wd, where, sh in ((42, 11.0, far * 0.9 * (1 - 0.7 * busy), 0.075), (24, 7.0, far * 0.8, 0.075), (11, 3.4, far * busy, 0.06)):
            p.lay(calm, way, where * min(1.0, paint), ln * k, wd * k, keep=0.22, shake=sh * paint, thick=0.80)
        back = p.relief(0.26 * paint, 1.0 * k)
        # who it is about: the texels stay, the paint only softens the stairs between two tones that belong together
        way2 = swayed(flow(lum(c), 2.2 * k), 0.2, lay)
        body = strokes(c, way2, 1.7 * k * paint) * 0.42 + c * 0.58
        fine = lum(c) - blur(lum(c), 2.4 * k)
        body = np.clip(body + (fine * relief)[..., None], 0, 1)
        body = np.clip(body * (1 + hairs((self.h, self.w), way2, seed, 9)[..., None] * 0.030 * paint), 0, 1)
        c = back * (1 - near[..., None]) + body * near[..., None]
        c = self.lined(c, line, lines)
        if rim is not None:
            c = self.rimmed(c, rim, rim_way, rim_k)
        return self.closed(c, vignette, grain, seed, line)

    def lined(self, c, line, k):
        """Where a body meets what lies behind, a dark line, thick on the side away from the light and gone in it."""
        g = lum(blur(c, 1.2 * self.k))
        for m in (self.who, self.other):
            e = edge_of(m, 1.7 * self.k) * k * (1 - 0.75 * smooth(0.55, 0.95, g))
            low = cv2.warpAffine(m, np.float32([[1, 0, 1.6 * self.k], [0, 1, 2.4 * self.k]]), (self.w, self.h))
            c = over(c, line, np.clip(e * 0.75 + np.clip(low - m, 0, 1) * k * 0.55, 0, 1))
        return c

    def oil(self, ex=1.0, bloom_=1.0, cap=3.0, tint=None, line="#0c0620", lines=0.55, rim=None, rim_way=(-0.6, -0.8), rim_k=0.6, paint=1.0, relief=0.5, seed=1, vignette=0.55, grain=0.0, lay=(0.86, -0.5), **grade):
        """A painting: all of it laid on in touches that follow the forms, thick where it is light."""
        k = self.k
        c = self.colour(ex, bloom_, cap, tint, **grade).astype(np.float32)
        near = np.clip(blur(self.body, 1.6 * k) + blur(self.front, 1.2 * k) * 0.9, 0, 1)
        way = swayed(flow(blur(lum(c), 1.4 * k), 4.5 * k), 0.30, lay)
        calm = strokes(strokes(c, way, (5.0 - 2.4 * near) * k), way, (3.0 - 1.2 * near) * k)
        calm = np.clip(calm + (calm - blur(calm, 14 * k)) * 0.22, 0, 1)
        busy = np.clip(blur(np.abs(lum(calm) - blur(lum(calm), 4 * k)), 2 * k) * 14, 0, 1)
        p = Canvas(calm, seed)
        for ln, wd, where, sh in ((40, 10.0, (1 - near) * 0.95, 0.07), (22, 6.4, 1 - 0.65 * near, 0.075), (13, 4.2, 0.35 + 0.6 * near, 0.07), (8, 2.6, busy, 0.06), (5, 1.7, busy * near, 0.05)):
            p.lay(calm, way, where, ln * k, wd * k, keep=0.26 if wd > 4 else 0.20, shake=sh, thick=0.92)
        c = p.relief(1.05, 0.7 * k)
        c = self.lined(c, line, lines)
        if rim is not None:
            c = self.rimmed(c, rim, rim_way, rim_k * 0.8)
        return self.closed(c, vignette, grain, seed, line)

    def ink(self, ex=1.0, bloom_=1.0, cap=3.0, tint=None, line="#0c0620", lines=1.0, rim=None, rim_way=(-0.6, -0.8), rim_k=0.9, paint=1.0, relief=0.5, seed=1, vignette=0.6, grain=0.0, lay=(0.86, -0.5), **grade):
        """Ink and light: the light falls in four steps, the dark is one mass of ink, and the half-tones between are drawn with a pen that follows the forms."""
        k = self.k
        c = self.colour(ex, bloom_, cap, tint, **grade).astype(np.float32)
        near = np.clip(blur(self.body, 1.2 * k) + blur(self.front, 1.0 * k) * 0.9, 0, 1)[..., None]
        way = swayed(flow(blur(lum(c), 1.4 * k), 4.0 * k), 0.30, lay)
        calm = strokes(c, way, (4.0 - 2.6 * near[..., 0]) * k)
        y = lum(calm)
        # the light in steps, soft only by a breath
        steps = np.array([0.0, 0.13, 0.30, 0.52, 0.78, 1.01], np.float32)
        out = np.zeros_like(calm)
        level = np.zeros_like(y)
        for a, b in zip(steps, steps[1:]):
            level += (b - a) * smooth(a + (b - a) * 0.36, a + (b - a) * 0.64, y)
        out = calm * (level / np.maximum(y, 0.03))[..., None]
        out = np.clip(out * 0.62 + calm * 0.38, 0, 1)
        # the pen: lines across the forms, closer where it is darker; each plane has its own slant
        nrm = self.shot.normal
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        ink = np.zeros_like(y)
        up, side = nrm[..., 1] > 0.62, np.abs(nrm[..., 0]) > 0.62
        for turns, dark in (((0.95, 1.45, 0.45), 0.36), ((-0.75, 0.25, -1.15), 0.17)):
            u = np.where(up, xx * math.cos(turns[1]) + yy * math.sin(turns[1]), np.where(side, xx * math.cos(turns[2]) + yy * math.sin(turns[2]), xx * math.cos(turns[0]) + yy * math.sin(turns[0])))
            w = np.abs(((u / (5.2 * k)) % 1) - 0.5) * 2
            want = np.clip((dark - y) / dark, 0, 1) ** 0.7
            ink = np.maximum(ink, smooth(1 - want * 0.95 - 0.10, 1 - want * 0.95 + 0.14, w) * (want > 0.02))
        ink *= 0.55 + 0.45 * smooth(-1.0, 0.4, hairs((self.h, self.w), way, seed, 7))
        c = over(out, line, np.clip(ink * 0.70 * (0.55 + 0.45 * near[..., 0]), 0, 1))
        # where planes meet, a line; round a body, a heavier one
        g = np.dstack([nrm, np.clip(self.shot.depth / 40, 0, 1) * 3])
        e = np.zeros_like(y)
        for i in range(4):
            e += np.hypot(cv2.Sobel(g[..., i].astype(np.float32), cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g[..., i].astype(np.float32), cv2.CV_32F, 0, 1, ksize=3))
        c = over(c, line, np.clip(blur(e, 0.6 * k) * 0.22 - 0.10, 0, 0.75) * near[..., 0])
        for m in (self.who, self.other):
            c = over(c, line, np.clip(edge_of(m, 2.6 * k) * lines, 0, 1))
        if rim is not None:
            c = self.rimmed(c, rim, rim_way, rim_k)
        return self.closed(c, vignette, grain, seed, line)

    def rimmed(self, c, col, way, k):
        """A line of light along the side of the body that the way points to."""
        m = np.clip(self.body, 0, 1)
        n = np.asarray(way, float) / np.linalg.norm(way)
        d = 2.4 * self.k
        shifted = cv2.warpAffine(m, np.float32([[1, 0, -n[0] * d], [0, 1, -n[1] * d]]), (self.w, self.h), borderMode=cv2.BORDER_REPLICATE)
        r = blur(np.clip(m - shifted, 0, 1), 0.7 * self.k) * k * (0.45 + 0.9 * lum(c))
        a = np.clip(r, 0, 1)[..., None]
        return 1 - (1 - c) * (1 - srgb(col) * a)

    def closed(self, c, vignette=0.55, grain=0.018, seed=1, dark="#0c0620", middle=(0.5, 0.52)):
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        r = np.sqrt(((x / self.w - middle[0]) * 1.05) ** 2 + ((y / self.h - middle[1]) * 1.05) ** 2)
        v = smooth(0.34, 0.80, r) * vignette
        c = c * (1 - v[..., None]) + srgb(dark) * 0.35 * v[..., None]
        n = np.random.default_rng(seed + 9).normal(0, 1, (self.h, self.w)).astype(np.float32)
        n = blur(n, 0.9 * self.k)
        return np.clip(c + (n / n.std() * grain * (0.35 + 0.65 * lum(c)))[..., None], 0, 1)


def image(c):
    from PIL import Image
    return Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8))
