"""The brush: how a move's picture is painted (paint3.py draws with it).

Angel, Nov 30: the move icons are still short of the game's own. Looked at again, pixel by pixel, the game's ability
icons (Common/Icons/Abilities, read in place) are not flat shapes. Each is:
  - a few big angular shapes, cut by hand, that fill the frame and often leave it;
  - a soft gradient inside every shape, from a deep shadow in a neighbouring hue to a warm or white light;
  - a band along the edge that faces the light and a darker one along the edge that does not, both hard;
  - a thick, uneven dark edge round the whole subject, in the ground's own hue, never black;
  - light that spills: a soft glow behind the subject and bloom off its brightest parts;
  - a dark ground in the same hue, cracked into large facets, quiet enough that the subject carries the picture.
So a picture here is painted the way the fishing project paints a creature (its bible, section 0.1): light picks the
colour off a ramp, and the light is worked out from a shape's form, never filled flat. The form is a relief: a
height made from the shape itself (how far a point is from the edge), lit from the upper left like every other piece
of look A.

Everything is float, N px square; a mask is 0..1.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

N = 512
SS = 2                                                          # masks are drawn this much larger and averaged down
LIGHT = np.array([-0.50, -0.66, 0.56], np.float32)
LIGHT /= np.linalg.norm(LIGHT)
LXY = np.array([-0.60, -0.80], np.float32)                      # towards the light, in the picture's plane
YY, XX = np.mgrid[0:N, 0:N].astype(np.float32)
UX, UY = (XX + 0.5) / N, (YY + 0.5) / N


# ---------------------------------------------------------------------------------------------------------- shapes
def cut(pts, wob=0.004, seed=0, step=0.05):
    """A polygon's edges as a hand would cut them: straight runs that wander a little, corners kept."""
    if not wob:
        return list(pts)
    rng = np.random.default_rng(seed)
    out = []
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        out.append((x0, y0))
        k = int(ln / step)
        if k < 2 or ln < 1e-6:
            continue
        nx, ny = -dy / ln, dx / ln
        for j in range(1, k):
            t = j / k
            d = wob * rng.normal() * math.sin(math.pi * t)
            out.append((x0 + dx * t + nx * d, y0 + dy * t + ny * d))
    return out


def mask(pts, wob=0.004, seed=0):
    """A polygon (points 0..1) as a mask."""
    pts = cut(pts, wob, seed)
    im = Image.new("L", (N * SS, N * SS), 0)
    ImageDraw.Draw(im).polygon([(x * N * SS, y * N * SS) for x, y in pts], fill=255)
    return np.asarray(im.resize((N, N), Image.BOX), np.float32) / 255.0


def masks(polys, wob=0.004, seed=0):
    m = np.zeros((N, N), np.float32)
    for i, p in enumerate(polys):
        m = np.maximum(m, mask(p, wob, seed + i * 7))
    return m


def turn(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def move(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def grow(pts, cx, cy, k, ky=None):
    ky = k if ky is None else ky
    return [(cx + (x - cx) * k, cy + (y - cy) * ky) for x, y in pts]


def blob(cx, cy, r, n=9, jit=0.10, seed=0, ry=None, rot=0.0):
    """A round thing as a hand cuts it: a many-sided shape, no two sides alike."""
    rng = np.random.default_rng(seed)
    ry = ry or r
    pts = []
    for i in range(n):
        a = rot + 2 * math.pi * (i + rng.uniform(-0.22, 0.22)) / n
        k = 1 + rng.uniform(-jit, jit)
        pts.append((cx + r * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def arc(cx, cy, r0, r1, a0, a1, n=7, taper=(1.0, 1.0), ry=1.0, bulge=0.0):
    """A band along an arc, in straight cuts: from angle a0 to a1 (degrees), r0 inside and r1 outside; taper thins the
    ends (1 = to a point), bulge fattens the middle."""
    inner, outer = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        k = 1.0
        if t < 0.5:
            k = 1 - taper[0] * (1 - t * 2) ** 1.6
        else:
            k = 1 - taper[1] * (t * 2 - 1) ** 1.6
        mid = (r0 + r1) / 2
        half = (r1 - r0) / 2 * k * (1 + bulge * math.sin(math.pi * t))
        inner.append((cx + (mid - half) * math.cos(a), cy + (mid - half) * math.sin(a) * ry))
        outer.append((cx + (mid + half) * math.cos(a), cy + (mid + half) * math.sin(a) * ry))
    return outer + inner[::-1]


def leaf(base, tip, width, bend=0.0, fat=0.42, n=5, hook=0.0):
    """A flame's tongue or a claw: from a base point to a tip, widest at fat along it, bent sideways by bend, its tip
    hooked by hook. In straight cuts."""
    (bx, by), (tx, ty) = base, tip
    dx, dy = tx - bx, ty - by
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        w = width * (math.sin(math.pi * min(1.0, t / (2 * fat))) if t < fat else math.cos(math.pi / 2 * (t - fat) / (1 - fat)) ** 0.8)
        if i == 0:
            w = width * 0.30
        off = bend * math.sin(math.pi * t) + hook * t * t
        px, py = bx + dx * t + nx * off, by + dy * t + ny * off
        left.append((px + nx * w, py + ny * w))
        right.append((px - nx * w, py - ny * w))
    return left[:-1] + [left[-1]] + right[-2::-1]


def star(cx, cy, r, r2=None, k=4, rot=0.0):
    r2 = r * 0.16 if r2 is None else r2
    pts = []
    for i in range(k * 2):
        a = rot + math.pi * i / k
        rr = r if i % 2 == 0 else r2
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    return pts


def along(a, b, s, o=0.0):
    """The point s of the way from a to b, o to the left of that line."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    return (a[0] + dx * s + (dy / ln) * o, a[1] + dy * s - (dx / ln) * o)


# ----------------------------------------------------------------------------------------------------------- fields
def noise(seed, scale, sx=1.0, sy=1.0):
    """Smooth noise -1..1, its lumps about scale px across (sx, sy stretch them)."""
    rng = np.random.default_rng(seed)
    w, h = max(2, int(N / (scale * sx)) + 3), max(2, int(N / (scale * sy)) + 3)
    g = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8))
    a = np.asarray(g.resize((N, N), Image.BICUBIC), np.float32) / 255.0
    return np.clip((a - 0.5) * 2.4, -1, 1)


def din(m):
    return ndi.distance_transform_edt(m > 0.5).astype(np.float32)


def dout(m):
    return ndi.distance_transform_edt(m <= 0.5).astype(np.float32)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def shift(m, dx, dy):
    return ndi.shift(m, (dy * N, dx * N), order=1, mode="constant", cval=0.0)


def blur(m, px):
    return ndi.gaussian_filter(m, px)


def relief(m, kind="pillow", r=0.06, soft=2.0):
    """A shape's surface, as normals: pillow (rounded off towards its edge), chisel (a flat top and a slope r wide),
    soft (in between)."""
    d = din(m)
    R = max(1.0, r * N)
    t = np.clip(d / R, 0, 1)
    if kind == "pillow":
        h = R * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    elif kind == "chisel":
        h = R * t
    else:
        h = R * t * t * (3 - 2 * t)
    h = blur(h, soft)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def lit(n, wrap=0.30, light=LIGHT):
    return np.clip((n @ light + wrap) / (1 + wrap), 0, 1)


def edges(m, w=0.02):
    """How a shape's rim catches the light: +1 on the band that faces it, -1 on the band that does not, 0 inside."""
    d = din(m)
    gy, gx = np.gradient(blur(d, 1.5))
    f = -(gx * LXY[0] + gy * LXY[1])
    b = 1 - smooth(w * N - 1.5, w * N + 1.5, d)
    return np.clip(f * 2.2, -1, 1) * b * (m > 0.5)


def ramp(v, stops):
    """Value 0..1 to colour, along a ramp of stops (0..255)."""
    s = np.asarray(stops, np.float32) / 255.0
    k = len(s) - 1
    x = np.clip(v, 0, 1) * k
    i = np.minimum(x.astype(np.int32), k - 1)
    f = (x - i)[..., None]
    return s[i] * (1 - f) + s[i + 1] * f


def band(v, k, soft=0.3):
    """Value in k steps whose joins are soft wide (0 hard, 1 none)."""
    x = np.clip(v, 0, 1) * k
    i = np.floor(x)
    f = x - i
    f = np.clip((f - 0.5) / max(soft, 1e-3) + 0.5, 0, 1)
    return (i + f * f * (3 - 2 * f)) / k


def sweep(m, v0, v1, deg):
    """Value from v0 to v1 across a shape, in the direction deg (0 = left to right, 90 = top to bottom)."""
    a = math.radians(deg)
    p = UX * math.cos(a) + UY * math.sin(a)
    inside = m > 0.5
    if not inside.any():
        return np.full((N, N), v0, np.float32)
    lo, hi = float(p[inside].min()), float(p[inside].max())
    return v0 + (v1 - v0) * np.clip((p - lo) / (hi - lo + 1e-6), 0, 1)


# ----------------------------------------------------------------------------------------------------------- ground
def slab(dark, mid, seed=1, focus=(0.5, 0.5), cells=8, kind="slab", reach=0.80, groove=0.010, streak=None, rays=0,
         lift=1.0):
    """The ground: a slab of hewn stone in the picture's hue, darker to its corners, cut by a few grooves that catch
    the light on one wall; streak = (degrees, how strong) lays the wake of something moving, rays = how many soft
    wedges of light leave the focus."""
    rng = np.random.default_rng(seed)
    fx, fy = focus
    r = np.sqrt((UX - fx) ** 2 + (UY - fy) ** 2)
    t = np.clip(1 - r / reach, 0, 1) ** 1.5 * lift
    if kind == "burst":
        sites = [(fx + 0.02, fy - 0.01)]
        k = cells - 1
        for i in range(k):
            a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / k
            rr = rng.uniform(0.34, 0.52)
            sites.append((fx + rr * math.cos(a), fy + rr * math.sin(a)))
    else:
        sites = [(rng.uniform(-0.1, 1.1), rng.uniform(-0.1, 1.1)) for _ in range(cells)]
    d = np.stack([np.sqrt((UX - sx) ** 2 + (UY - sy) ** 2) for sx, sy in sites])
    order = np.argsort(d, axis=0)
    first = np.take_along_axis(d, order[:1], 0)[0]
    second = np.take_along_axis(d, order[1:2], 0)[0]
    cell = order[0]
    tilt = np.zeros((N, N), np.float32)
    for i, (sx, sy) in enumerate(sites):
        ax, ay, off = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.05, 0.05)
        tilt = np.where(cell == i, off + (UX - sx) * ax * 0.30 + (UY - sy) * ay * 0.30, tilt)
    gap = second - first
    line = 1 - smooth(groove * 0.6, groove * 1.4, gap)
    lip = np.clip(shift(line, 0.006, 0.007) - line, 0, 1)
    v = t + tilt * (0.8 + t) - line * 0.34 * (0.5 + t) + lip * 0.22 * (0.4 + t)
    v += noise(seed + 40, 90) * 0.035 + noise(seed + 41, 30, 2.0, 0.6) * 0.02
    if rays:
        ang = np.arctan2(UY - fy, UX - fx)
        acc = np.zeros((N, N), np.float32)
        for i in range(rays):
            a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / rays
            w = rng.uniform(0.05, 0.13)
            da = np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi)
            acc = np.maximum(acc, (1 - smooth(w * 0.5, w, da)) * rng.uniform(0.4, 1.0))
        v += acc * 0.20 * np.clip(1 - r / 0.75, 0, 1) ** 0.7
    if streak:
        deg, amt = streak
        a = math.radians(deg)
        across = -(UX - 0.5) * math.sin(a) + (UY - 0.5) * math.cos(a)
        lanes = (noise(seed + 9, 26) * 0.5 + 0.5)
        idx = np.clip(((across + 0.75) / 1.5 * (N - 1)).astype(np.int32), 0, N - 1)
        lane = lanes[idx, N // 2]
        v += smooth(0.50, 0.80, lane) * amt * (0.3 + t)
    corner = np.clip((np.maximum(np.abs(UX - 0.5), np.abs(UY - 0.5)) - 0.30) / 0.22, 0, 1) ** 1.5
    v = v * (1 - 0.55 * corner) - 0.05 * corner
    dk, md = np.asarray(dark, np.float32) / 255.0, np.asarray(mid, np.float32) / 255.0
    v = np.clip(v, -0.3, 1.4)[..., None]
    return np.clip(dk + (md - dk) * v, 0, 1)


# ------------------------------------------------------------------------------------------------------------ paint
class Paint:
    """One picture: a ground, and a subject built piece by piece on it. finish() gives it its edge, its shadow and its
    light."""

    def __init__(self, ground, seed=0):
        self.g = ground.astype(np.float32)
        self.c = np.zeros((N, N, 3), np.float32)               # the subject, colour times alpha
        self.a = np.zeros((N, N), np.float32)
        self.hot = np.zeros((N, N), np.float32)                # where it gives light of its own
        self.seed = seed
        self.back = []                                         # things painted on the ground, behind the subject

    # -- laying colour
    def lay(self, m, rgb, hot=0.0):
        m3 = m[..., None]
        self.c = self.c * (1 - m3) + rgb * m3
        self.a = self.a * (1 - m) + m
        self.hot = self.hot * (1 - m) + hot * m

    def shade(self, m, k=0.35, clip=None, tint=None):
        """A darker shape laid on what is painted: a shadow drawn by hand."""
        m = m * (self.a if clip is None else clip)
        t = np.asarray(tint or (0.16, 0.10, 0.30), np.float32)
        m3 = (m * k)[..., None]
        self.c = self.c * (1 - m3) + (self.c * t[None, None, :] * 1.4) * m3
        self.hot = self.hot * (1 - m * k)

    def light(self, m, colour, k=1.0, clip=None, hot=0.6):
        """A lighter shape laid on what is painted: a glint, a lick of flame."""
        m = m * (self.a if clip is None else clip) * k
        col = np.asarray(colour, np.float32) / 255.0
        m3 = m[..., None]
        self.c = self.c * (1 - m3) + col[None, None, :] * self.a[..., None] * m3
        self.hot = np.maximum(self.hot, m * hot)

    def under(self, m, k=0.45, dx=0.020, dy=0.028):
        """The shadow a piece about to be laid throws on the pieces under it."""
        s = np.clip(shift(m, dx, dy) - m, 0, 1) * self.a * k
        self.c *= (1 - s)[..., None]
        self.hot *= (1 - s)

    def seam(self, m, px=4.0, colour=(10, 8, 26), k=0.85):
        """A dark line round a piece where it lies on another."""
        ln = (1 - smooth(px - 1, px + 1, dout(m))) * self.a * k
        col = np.asarray(colour, np.float32) / 255.0
        l3 = ln[..., None]
        self.c = self.c * (1 - l3) + col[None, None, :] * self.a[..., None] * l3

    # -- pieces
    def form(self, m, stops, kind="pillow", r=0.06, lo=0.0, hi=1.0, wrap=0.30, bands=0, soft=0.35, edge=None,
             grad=None, seam=0.0, under=0.0, hot=0.0, gloss=None, soften=2.0):
        """A piece with a rounded or chiselled surface, lit. lo..hi: the part of the ramp it uses; edge = (width, up,
        down): its rim's light and dark bands; grad = (degrees, amount): a wash across it; gloss = (threshold, colour):
        a hard highlight."""
        if under:
            self.under(m, under)
        if seam:
            self.seam(m, seam, tuple(int(c * 0.45) for c in stops[0]))
        n = relief(m, kind, r, soften)
        v = lit(n, wrap)
        if grad:
            v = v + sweep(m, -grad[1], grad[1], grad[0])
        if edge:
            e = edges(m, edge[0])
            v = v + np.where(e > 0, e * edge[1], e * edge[2])
        v = np.clip(v, 0, 1)
        if bands:
            v = band(v, bands, soft)
        rgb = ramp(lo + (hi - lo) * v, stops)
        if gloss:
            hl = smooth(gloss[0] - 0.012, gloss[0] + 0.012, n @ _half())[..., None]
            rgb = rgb * (1 - hl) + (np.asarray(gloss[1], np.float32) / 255.0)[None, None, :] * hl
        self.lay(m, rgb, hot)
        return v

    def facet(self, m, stops, v0, v1, deg=0.0, edge=None, seam=0.0, under=0.0, hot=0.0):
        """A flat face: one wash from v0 to v1 across it."""
        if under:
            self.under(m, under)
        if seam:
            self.seam(m, seam, tuple(int(c * 0.45) for c in stops[0]))
        v = sweep(m, v0, v1, deg)
        if edge:
            e = edges(m, edge[0])
            v = v + np.where(e > 0, e * edge[1], e * edge[2])
        self.lay(m, ramp(np.clip(v, 0, 1), stops), hot)

    def fire(self, m, stops, core, reach, rim=0.012, cool=0.40, lo=0.0, hi=1.0, bands=0, soft=0.3, gamma=1.0, hot=1.0, sy=1.0):
        """A piece that burns: hottest at core, cooling away from it, a little cooler again along its own edge."""
        d = din(m)
        heat = np.clip(1 - np.sqrt((UX - core[0]) ** 2 + ((UY - core[1]) * sy) ** 2) / reach, 0, 1) ** gamma
        v = np.clip(heat * (1 - cool + cool * smooth(0, rim * N, d)), 0, 1)
        if bands:
            v = band(v, bands, soft)
        self.lay(m, ramp(lo + (hi - lo) * v, stops), hot)

    def glowing(self, m, stops, r=0.05, lo=0.0, hi=1.0, bands=0, soft=0.4, hot=1.0, seam=0.0, under=0.0):
        """A piece lit from inside: brightest along its middle, cooling to its edge (a gash, a beam, a rune)."""
        if under:
            self.under(m, under)
        if seam:
            self.seam(m, seam, tuple(int(c * 0.45) for c in stops[0]))
        v = smooth(0, r * N, din(m))
        if bands:
            v = band(v, bands, soft)
        self.lay(m, ramp(lo + (hi - lo) * v, stops), hot * (0.3 + 0.7 * v))

    def behind(self, m, colour, k=1.0):
        """A shape on the ground, behind the subject and its edge (a wake, dust, a far flame)."""
        self.back.append((m * k, np.asarray(colour, np.float32) / 255.0))

    # -- the picture
    def finish(self, edge=0.026, edge_col=None, wob=0.30, shadow=(0.026, 0.036, 0.55), glow=None, bloom=0.50,
               bloom_px=20.0, tex=0.05, stars=(), star_col=(255, 255, 255), vignette=0.0):
        out = self.g.copy()
        for m, col in self.back:
            m3 = m[..., None]
            out = out * (1 - m3) + col[None, None, :] * m3
        a = np.clip(self.a, 0, 1)
        solid = (a > 0.5).astype(np.float32)
        do = dout(solid)
        gy, gx = np.gradient(blur(do, 2.0))
        away = np.clip(-(gx * LXY[0] + gy * LXY[1]), -1, 1)                 # +1 on the side away from the light
        w = edge * N * (1 + wob * noise(self.seed + 5, 46) + 0.30 * away)
        line = (1 - smooth(w - 1.2, w + 1.2, do)) * (do > 0) + solid
        line = np.clip(line, 0, 1)
        if edge_col is None:
            edge_col = tuple(float(c) * 0.42 for c in self.g[8, 8] * 255)
        ec = np.asarray(edge_col, np.float32) / 255.0
        if shadow:
            s = blur(shift(line, shadow[0], shadow[1]), 3.0) * shadow[2]
            out *= (1 - s)[..., None]
        if glow:
            col, px, k = glow
            gl = blur(solid, px) * k
            hue = (np.asarray(col, np.float32) / 255.0)[None, None, :]
            out = 1 - (1 - out) * (1 - np.clip(gl, 0, 1)[..., None] * hue)
        l3 = line[..., None]
        out = out * (1 - l3) + ec[None, None, :] * l3
        sub = self.c
        if tex:
            t = 1 + tex * (noise(self.seed + 11, 70) * 0.6 + noise(self.seed + 12, 24, 1.8, 0.7) * 0.4)
            sub = sub * t[..., None]
        out = out * (1 - a[..., None]) + np.clip(sub, 0, 1)
        if bloom:
            lum = (sub @ np.array([0.30, 0.55, 0.15], np.float32))
            src = sub * (np.clip(self.hot, 0, 1) * smooth(0.35, 0.90, lum) + smooth(0.80, 1.0, lum) * 0.35)[..., None]
            b = np.dstack([blur(src[..., i], bloom_px) for i in range(3)]) * bloom
            b += np.dstack([blur(src[..., i], bloom_px * 2.6) for i in range(3)]) * bloom * 0.7
            out = 1 - (1 - out) * (1 - np.clip(b, 0, 1))
        for x, y, r in stars:
            sm = mask(star(x, y, r, rot=0.0), 0)
            halo = blur(sm, r * N * 0.30) * 0.9
            sc = (np.asarray(star_col, np.float32) / 255.0)[None, None, :]
            out = 1 - (1 - out) * (1 - np.clip(halo, 0, 1)[..., None] * sc * 0.7)
            out = out * (1 - sm[..., None]) + sc * sm[..., None]
        if vignette:
            corner = np.clip((np.maximum(np.abs(UX - 0.5), np.abs(UY - 0.5)) - 0.34) / 0.18, 0, 1) ** 1.6
            out *= (1 - vignette * corner)[..., None]
        rgb = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
        return Image.fromarray(rgb, "RGB").convert("RGBA")


def _half():
    h = LIGHT + np.array([0, 0, 1], np.float32)
    return h / np.linalg.norm(h)
