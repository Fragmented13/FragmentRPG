"""What the blows of blows6.py and great6.py are made with (Dec 24, 2026): a rig of drawings and painted blocks with one clip that is its
whole life, as every landing is (prop3.py's first page; tech notes, "Flats as props"). New here:

- a drawing is painted in colour (Art): shapes with planes, a light from the upper left and a dark rim, forty-eight pixels to a block where
  the landings before had thirty-two. It is laid on strips that are cut to what they show, however many it takes to fill one texture best;
- a block (chunk, puff, ember ...) is painted at sixty-four texels a block with a lit top, a rim and a shadow of another hue;
- where a piece is, how it is turned and how large it is, is a function of the frame (a way); what the clip keeps of it is what a straight
  line between two keys cannot say (fewer);
- a picture that stands on the ground (Rig(ground=True)), for the second beat of a heavy blow.

Places are texels, sixty-four to a block: x along the blow (a blow of the band's goes toward +x; one that only an enemy strikes is turned
round as it is written: foe), y up, z toward the eye. A drawing hangs at CHEST and FRONT; the middle of the body behind it is at BODY (Stage.hit
puts it there for one of the band; for a wide creature it is up to half a block farther back).
"""
import json
import math
import os

import numpy as np
from scipy import ndimage

import blocky as B
import prop3 as P
from blocky import Node, Shape, q_axis, q_mul

import fx_draw as D

TAU = 2 * math.pi
PX = 64
DENSE = 48                                      # pixels of a drawing to a block
CHEST, FRONT, TILT, UNDER, FLOOR = P.CHEST, 30, P.TILT, P.UNDER, P.FLOOR
BODY = (0.0, 34.0, -12.0)
QI = B.QI
G = 0.34                                        # gravity, texels a frame a frame


# ---------------------------------------------------------------------------------------------------- colour
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def tones(*c):
    return np.array([rgb(x) for x in c], float)


HOT, STEEL, STORM, LIGHT, GOLD, SOUL = (tones(*x) for x in (D.HOT, D.STEEL, D.STORM, D.LIGHT, D.GOLD, D.SOUL))
VOID, MOSS, SILK = (tones(*x) for x in (D.VOID, D.MOSS, D.SILK))
ICE = tones("#0f1240", "#1c3b9a", "#2670d8", "#3fb0f4", "#86dcff", "#d3f4ff", "#ffffff")
ARC = tones("#1c0f3a", "#3b1d78", "#6a2fc0", "#a24bf0", "#d48cff", "#f6dcff", "#ffffff")
# matter: its shadows are cool (a plum, a slate), so that it stands off brown earth and off green alike
SMOKE = tones("#2e1b30", "#5c3c4c", "#946b62", "#c79c78", "#e8cd9f", "#fbecc8", "#fffdf2")
ROCK = tones("#1e1826", "#3f3446", "#695863", "#98827c", "#c7b098", "#efe0c4", "#ffffff")
IRON = tones("#12141f", "#272c40", "#454e69", "#717d99", "#a9b6cb", "#e2eaf4", "#ffffff")
BONE = tones("#2b1c2c", "#5d4450", "#977a74", "#cdb193", "#eedfbd", "#fdf8e6", "#ffffff")
WOOD = tones("#22121a", "#4b2a24", "#7c4b2c", "#b07a3e", "#dcae66", "#f7deac", "#fffaf0")
FLESH = tones("#33081c", "#6d1128", "#b3263a", "#e35252", "#f9908a", "#ffd2c8", "#ffffff")
SAND = tones("#3a2436", "#7a5148", "#b98652", "#e6b866", "#fbdf95", "#fff5d2", "#ffffff")
SOOT = tones("#0c0a12", "#1e1a26", "#38323f", "#5b5159", "#857a7c", "#b8aca6", "#e8e0d8")
OBSID = tones("#07040f", "#150c26", "#2a1748", "#46287a", "#6e45ad", "#a98be0", "#e6d8ff")     # a black block out of the void
LEAF = tones("#12201c", "#1f4030", "#35702f", "#6ba636", "#aed653", "#e6f59e", "#ffffff")


def shade(ramp, t, steps=14):
    """Tones 0..1 as colours of a ramp, in so many flat steps."""
    t = np.clip(np.asarray(t, float), 0, 1)
    if steps:
        t = np.round(t * steps) / steps
    k = t * (len(ramp) - 1)
    lo = np.minimum(np.floor(k).astype(int), len(ramp) - 2)
    return ramp[lo] + (ramp[lo + 1] - ramp[lo]) * (k - lo)[..., None]


rnd, noise, out = D.rnd, D.noise, D.out


def ease(a, b, f):
    k = min(1.0, max(0.0, (f - a) / float(b - a)))
    return k * k * (3 - 2 * k)


def bump(a, b, f):
    """Up and down again between two frames: 0, 1 half way, 0."""
    return math.sin(math.pi * min(1.0, max(0.0, (f - a) / float(b - a))))


# ---------------------------------------------------------------------------------------------------- a drawing
class Art:
    """One drawing in colour. Its middle is its own (0, 0): x to the right, y up, in blocks; a mask is where a shape is, a tone 0..1 how
    light. Whole pixels, whole or absent."""

    def __init__(self, wide, high, dense=DENSE, middle=(0.5, 0.5)):
        self.d = dense
        self.w, self.h = int(round(wide * dense / 2)) * 2, int(round(high * dense / 2)) * 2
        self.cx, self.cy = self.w * middle[0], self.h * (1 - middle[1])
        j, i = np.meshgrid(np.arange(self.w) + 0.5, np.arange(self.h) + 0.5)
        self.X, self.Y = (j - self.cx) / dense, (self.cy - i) / dense
        self.px, self.py = j, i
        self.rgb = np.zeros((self.h, self.w, 3))
        self.on = np.zeros((self.h, self.w), bool)
        self.one = 1.0 / dense                                                  # a pixel, in blocks

    # ---- laying
    def lay(self, mask, tone, ramp, steps=14):
        c = shade(ramp, np.broadcast_to(np.asarray(tone, float), mask.shape), steps)
        self.rgb[mask] = c[mask]
        self.on |= mask
        return mask

    def under(self, mask, tone, ramp, steps=14):
        return self.lay(mask & ~self.on, tone, ramp, steps)

    def cut(self, mask):
        self.on &= ~mask

    def grown(self, mask, n=1):
        """A mask so many pixels larger, corners cut."""
        for k in range(n):
            mask = ndimage.binary_dilation(mask, np.ones((3, 3)) if k % 2 else None)
        return mask

    def rim(self, ramp, tone=0.0, n=1, of=None):
        """A dark line round everything there is (or round one shape), so that it holds on any ground."""
        m = self.on if of is None else of
        return self.under(self.grown(m, n) & ~m, tone, ramp)

    def image(self):
        a = np.zeros((self.h, self.w, 4), np.uint8)
        a[..., :3] = np.clip(np.round(self.rgb), 0, 255)
        a[..., 3] = self.on * 255
        a[~self.on] = 0
        return a

    # ---- shapes: masks, and fields that say how far in a point lies
    def polar(self, x=0.0, y=0.0, squash=1.0):
        dx, dy = self.X - x, (self.Y - y) / squash
        return np.hypot(dx, dy), np.arctan2(dy, dx)

    def disc(self, x, y, r, squash=1.0):
        return self.polar(x, y, squash)[0] <= r

    def ring(self, x, y, r, thick, squash=1.0):
        d = self.polar(x, y, squash)[0]
        return (d <= r) & (d > r - thick)

    def stroke(self, x0, y0, x1, y1, r0, r1=None):
        r1 = r0 if r1 is None else r1
        dx, dy = x1 - x0, y1 - y0
        n = dx * dx + dy * dy or 1e-9
        t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / n, 0, 1)
        return np.hypot(self.X - (x0 + dx * t), self.Y - (y0 + dy * t)) <= r0 + (r1 - r0) * t

    def spindle(self, x, y, angle, long, wide, power=1.0):
        """Pointed at both ends; its field: 1 on its axis, 0 at its edge."""
        c, s = math.cos(angle), math.sin(angle)
        u, v = (self.X - x) * c + (self.Y - y) * s, -(self.X - x) * s + (self.Y - y) * c
        half = wide * np.clip(1 - np.abs(u) / max(1e-6, long), 0, 1) ** power
        return np.where((np.abs(u) <= long) & (half > 0), 1 - np.abs(v) / np.maximum(half, 1e-6), -1), u, v

    def star(self, x, y, points, far, near, start=0.0, bend=1.0, uneven=0.0, salt=0, squash=1.0, long=None):
        """A star with cut rays. Returns (how far in, 0 at the edge and 1 at the middle; which side of its ray's ridge a point lies on, -1
        to 1). long: a share for each ray, over uneven."""
        r, a = self.polar(x, y, squash)
        t = (a - start) / TAU * points
        k = np.floor(t + 0.5)
        reach = far * (1 - uneven * D._hash(k % points, 3, salt))
        if long is not None:
            reach = far * np.asarray(long, float)[(k % points).astype(int)]
        spike = np.clip(1 - np.abs(t - k) * 2, 0, 1) ** bend
        edge = near + (reach - near) * spike
        return 1 - r / np.maximum(edge, 1e-6), np.clip((t - k) * 2, -1, 1)

    def cut_star(self, x, y, points, far, near, ramp, light=0.92, core=1.0, start=0.0, bend=1.2, uneven=0.0, salt=0, squash=1.0, rim=2, rim_ramp=None, long=None, low=0.30, face=0.10, heart=0.42):
        """A star of light with faces: each ray has a lit and a shaded side (face: by how much), and at its middle a smaller star of white
        (heart: how large beside it)."""
        q, side = self.star(x, y, points, far, near, start, bend, uneven, salt, squash, long)
        m = q >= 0
        r, a = self.polar(x, y, squash)
        lit = side * np.sign(np.cos(a - 2.2 + math.pi / 2)) if face else np.zeros_like(r)
        tone = low + (light - low) * np.clip(q / max(1e-6, core), 0, 1) ** 0.85 + face * np.where(lit > 0, 1.0, -1.0) * np.clip(1.15 - q, 0, 1) * (r > near * 0.45)
        self.lay(m, tone, ramp)
        if heart:
            h, _s = self.star(x, y, points, far * heart, near * heart, start, bend, uneven, salt, squash, long)
            self.lay(h >= 0, 1.0, ramp)
        if rim:
            self.rim(rim_ramp if rim_ramp is not None else ramp, 0.0, rim, of=m)
        return m

    def crescent(self, at, rx, ry, tilt, a0, a1, tail=0.0, head=1.0, thick=0.3, ramp=STEEL, peak=0.62, worn=0.0, bright=1.0, strand=0.055, salt=1, rim=1, rim_ramp=None, pieces=(4, 8), inner=0.18):
        """A blade's light on a tilted ellipse, from the angle a0 to a1 (radians, counterclockwise). Its outer edge leads and is white; inside
        it falls off through the ramp in strands, each beginning a little later. tail, head: how much of it is there. worn: how far it has
        broken into slivers, from the inside."""
        c, s = math.cos(tilt), math.sin(tilt)
        dx, dy = self.X - at[0], self.Y - at[1]
        u, v = (dx * c + dy * s) / rx, (-dx * s + dy * c) / ry
        ang = np.arctan2(v, u)
        turn = 1 if a1 > a0 else -1
        along = ((ang - a0) * turn % TAU) / abs(a1 - a0)
        local = np.hypot(rx * np.cos(ang), ry * np.sin(ang))
        deep = (1 - np.hypot(u, v)) * local                                     # inward from the leading edge
        q = (along - tail) / max(1e-6, head - tail)
        q = np.where((q >= 0) & (q <= 1), q, -1)
        body = np.where(q < peak, np.clip(q / peak, 0, 1) ** 0.7, np.clip((1 - q) / (1 - peak), 0, 1) ** 0.55)
        t = thick * body
        b = np.where(t > 0, deep / np.maximum(t, 1e-6), 1)
        k = np.floor(np.clip(deep, 0, None) / strand)
        inside = (q >= D._hash(k, 5, salt) * 0.28 * np.clip(b, 0, 1)) & (deep >= -self.one * 0.4) & (deep <= t) & (t >= self.one * 1.2)
        if worn > 0:
            n = pieces[0] + np.floor(D._hash(k, 7, salt) * (pieces[1] - pieces[0] + 1))
            p = along * n + D._hash(k, 9, salt)
            cell = np.floor(p)
            left = 1 - worn * (0.70 + 0.75 * np.clip(b, 0, 1) + 0.50 * D._hash(cell, k + 40, salt))
            inside &= np.abs(p - cell - 0.5) < 0.5 * np.clip(left * 1.35, 0, 1)
        tone = bright * (1.0 - (1 - inner) * np.clip(b, 0, 1) ** 0.8) + 0.10 * (D._hash(k, 11, salt) - 0.5) * (b > 0.2)
        tone = np.where(deep < 2.2 * self.one, np.maximum(tone, bright), tone)
        self.lay(inside, tone, ramp)
        if rim:
            self.rim(rim_ramp if rim_ramp is not None else ramp, 0.0, rim, of=inside)
        return inside

    def puffs(self, balls, ramp, high=0.92, low=0.10, rough=0.03, rim=1, light=(-0.52, 0.70, 0.49), steps=7, rim_tone=0.14, whole=0.0):
        """Smoke with a body: the balls (x, y, r) are one swelling surface, lit from the upper left; its shadows are the ramp's own. A fourth
        number eats a ball away from below (0 whole, 1 gone)."""
        top = np.full((self.h, self.w), -1.0)
        nx, ny, nz = (np.zeros_like(top) for _ in range(3))
        for ball in balls:
            x, y, r = ball[:3]
            if r <= self.one * 0.8:
                continue
            dx, dy = (self.X - x) / r, (self.Y - y) / r
            d2 = dx * dx + dy * dy
            z = np.sqrt(np.clip(1 - d2, 0, None))
            m = d2 <= 1
            if len(ball) > 3 and ball[3] > 0:                                    # eaten from its underside: a moon, then nothing
                e = ball[3]
                m &= np.hypot(dx - 0.25 * (1 - e), dy + 1.02 * (1 - 0.78 * e)) > 0.28 + 0.84 * e
            m &= z * r > top
            top = np.where(m, z * r, top)
            nx, ny, nz = np.where(m, dx, nx), np.where(m, dy, ny), np.where(m, z, nz)
        m = top >= 0
        lit = np.clip((nx * light[0] + ny * light[1] + nz * light[2]) * 0.80 + 0.30, 0, 1)
        if whole and m.any():                                                   # the light lies on the cloud, not on each ball of it
            ys, xs = self.Y[m], self.X[m]
            u = (self.X - xs.min()) / max(1e-6, xs.max() - xs.min()) * 2 - 1
            v = (self.Y - ys.min()) / max(1e-6, ys.max() - ys.min()) * 2 - 1
            lit = (1 - whole) * lit + whole * np.clip(0.52 + 0.42 * v - 0.26 * u, 0, 1)
        tone = low + (high - low) * lit + rough * (noise(self.px, self.py, 5, 77) - 0.5) * 2
        self.lay(m, tone, ramp, steps)
        if rim:
            self.rim(ramp, rim_tone, rim, of=m)
        return m

    def line(self, points, r0, r1, tone, ramp, rim=0, rim_ramp=None):
        """A line of strokes from r0 half wide to r1."""
        n = len(points) - 1
        m = np.zeros((self.h, self.w), bool)
        for i in range(n):
            (x0, y0), (x1, y1) = points[i], points[i + 1]
            m |= self.stroke(x0, y0, x1, y1, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
        if rim:
            self.lay(self.grown(m, rim) & ~m, 0.0, rim_ramp if rim_ramp is not None else ramp)
        self.lay(m, tone, ramp)
        return m

    def dot(self, x, y, size, tone, ramp):
        """A square spark of whole pixels."""
        i0, j0 = int(round(self.cy - y * self.d - size / 2)), int(round(self.cx + x * self.d - size / 2))
        m = np.zeros((self.h, self.w), bool)
        m[max(0, i0):max(0, i0 + size), max(0, j0):max(0, j0 + size)] = True
        self.lay(m, tone, ramp)


def zigzag(x0, y0, x1, y1, kinks, sway, salt):
    return D.zigzag(x0, y0, x1, y1, kinks, sway, salt)


# ---------------------------------------------------------------------------------------------------- blocks, painted
FACE = {"top": 0.86, "front": 0.60, "left": 0.70, "right": 0.40, "back": 0.34, "bottom": 0.16}


def chunk(ramp, seed=1, up=0.0, rough=0.05, planes=0.10, edge=0.16, seam=None, seam_at=0.0, face=FACE, cut=0):
    """Something hard that has broken off: each side its own light, a pale edge above and a dark one below, two or three planes across it, a
    little grain. seam: a ramp whose light shows in cracks over it. cut: texels off each corner."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        t = np.full((h, w), face[side] + up)
        s = seed * 7 + hash_of(side)
        a = rnd(s, 3, 0, TAU)
        k = np.floor(((j - w / 2) * math.cos(a) + (i - h / 2) * math.sin(a)) / max(4.0, 0.46 * max(w, h)) + 0.5 + rnd(s, 4, -0.3, 0.3))
        t += planes * (D._hash(k, 5, s) - 0.5) * 2
        t += rough * (D._hash(i // 2, j // 2, s) - 0.5) * 2
        if side != "bottom":
            t += edge * (i == 0) + 0.5 * edge * (j == 0)
        t -= edge * (i == h - 1) + 0.6 * edge * (j == w - 1)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(ramp, t, 12))
        img[..., 3] = 255
        if seam is not None:
            cx, cy = w * rnd(s, 8, 0.3, 0.7), h * rnd(s, 9, 0.3, 0.7)
            for n in range(3):
                b = rnd(s, 10 + n, 0, TAU)
                pts = zigzag(cx, cy, cx + w * math.cos(b), cy + h * math.sin(b), 4, max(1.0, 0.10 * max(w, h)), s + n)
                for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                    dx, dy = x1 - x0, y1 - y0
                    q = np.clip(((j + 0.5 - x0) * dx + (i + 0.5 - y0) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
                    far = np.hypot(j + 0.5 - x0 - dx * q, i + 0.5 - y0 - dy * q)
                    img[far < 1.25, :3] = np.round(shade(seam, np.array(0.55 + seam_at)))
                    img[far < 0.7, :3] = np.round(shade(seam, np.array(0.85 + seam_at)))
        return corners(img, cut)
    return paint


def puff(ramp, seed=1, cut=3, low=0.0):
    """A cube of dust or smoke: soft, without an edge, pale above and in cool shadow below, its corners gone."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        s = seed * 5 + hash_of(side)
        u, v = (j + 0.5) / w - 0.5, (i + 0.5) / h - 0.5
        t = {"top": 0.92, "front": 0.66, "left": 0.74, "right": 0.50, "back": 0.44, "bottom": 0.24}[side] + low
        t = t - (0.34 * v + 0.12 * u if side not in ("top", "bottom") else 0.10 * (u + v)) + 0.10 * (noise(j, i, 3.2, s) - 0.5) * 2
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(ramp, t, 8))
        img[..., 3] = 255
        return corners(img, cut)
    return paint


def ember(ramp, seed=1, hot=0.80, fall=0.42, cut=0):
    """A crumb of what burns or shines, hot in the middle of each side and deep in colour at its edges."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        u, v = np.abs((j + 0.5) / w * 2 - 1), np.abs((i + 0.5) / h * 2 - 1)
        t = hot + 0.10 * (side == "top") - 0.10 * (side in ("right", "bottom")) - fall * np.maximum(u, v) ** 2 + 0.08 * (D._hash(i // 2, j // 2, seed) - 0.5)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(ramp, t, 10))
        img[..., 3] = 255
        return corners(img, cut)
    return paint


def gem(ramp, seed=1, up=0.0, tip=0.0):
    """Clear stone: broad planes aslant, one bright edge, lighter toward the top (tip)."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        s = seed * 11 + hash_of(side)
        a = rnd(s, 1, 0.5, 1.1)
        q = (j * math.cos(a) + i * math.sin(a)) / max(3.5, 0.38 * max(w, h)) + rnd(s, 2)
        k = np.floor(q)
        t = {"top": 0.80, "front": 0.60, "left": 0.72, "right": 0.38, "back": 0.36, "bottom": 0.22}[side] + up + 0.22 * (D._hash(k, 3, s) - 0.5) + tip * (0.5 - (i + 0.5) / h)
        t = np.where((q - k > 0.80) & (D._hash(k, 4, s) > 0.4), t + 0.22, t)
        t = t + 0.24 * ((i == 0) | (j == 0)) - 0.10 * ((i == h - 1) | (j == w - 1))
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(ramp, t, 12))
        img[..., 3] = 255
        return img
    return paint


def hash_of(side):
    return {"top": 1, "front": 2, "left": 3, "right": 4, "back": 5, "bottom": 6}[side]


def corners(img, n):
    """A painted side with n texels cut off each corner, in steps."""
    if n <= 0 or min(img.shape[:2]) <= 2 * n:
        return img
    h, w = img.shape[:2]
    i, j = np.mgrid[0:h, 0:w]
    gone = np.minimum(i, h - 1 - i) + np.minimum(j, w - 1 - j) < n
    img[gone] = 0
    return img


# ---------------------------------------------------------------------------------------------------- the rig
def lean(up, tilt=TILT):
    """A step up the plane of a drawing, in the model's y and z."""
    a = math.radians(tilt)
    return up * math.cos(a), -up * math.sin(a)


class Rig:
    """One landing: its drawings, its blocks, their ways and its clip."""

    def __init__(self, name, end, ground=False, foe=False, seed=1):
        self.name, self.end, self.ground, self.foe, self.seed = name, int(end), ground, foe, seed
        self.root, self.draws, self.pieces, self.like = Node("Root"), [], [], {}
        self.breaks = None                                                       # when its drawing is over (props.json breakMs)

    # ---- drawings
    def draw(self, pics, times, ends, name="Draw", at=(0, 0), front=FRONT, tilt=TILT, dense=DENSE, flat=False, y=None, most=6, big=None, turn=0.0, glow=True, deep=0.0):
        """Drawings one after another (Art, or None for nothing), each from its frame on, the last until ends. at: where their middle lies
        from the landing's own, in blocks, across and up the plane. flat: it lies on the ground, its top away from the eye (y: how high).
        big: a way for its size, (frame) -> share. most: strips at the most. deep: so far behind that place on the line the eye looks (texels;
        112 is behind any body): it needs a name of its own, Draw is what hangs in front."""
        frames = [(p.image() if isinstance(p, Art) else p) for p in pics]
        first = next(p for p in pics if isinstance(p, Art))
        mid = (first.cx, first.cy)
        k = PX / float(dense)
        for a, b, crop in cuts(frames, most):
            y0, y1, x0, x1 = crop
            n = b - a
            mine = [f[y0:y1, x0:x1] if f is not None else np.zeros((y1 - y0, x1 - x0, 4), np.uint8) for f in frames[a:b]]
            dx, dy = ((x0 + x1) / 2 - mid[0]) / dense + at[0], (mid[1] - (y0 + y1) / 2) / dense + at[1]
            if flat:
                pivot, rot = (dx * PX, y if y is not None else 1.0, -dy * PX), q_axis("x", -90)
            else:
                up, back = lean(dy * PX, tilt)
                down = math.radians(TILT)
                pivot, rot = (dx * PX, CHEST + up - deep * math.sin(down), front + back - deep * math.cos(down)), q_axis("x", -tilt)
            if turn:
                rot = q_mul(rot, q_axis("z", turn))
            node = Node("%s%d" % (name, len([1 for d in self.draws if d["name"].startswith(name)]) + 1), pivot=pivot, rot=rot,
                        shape=Shape("quad", (x1 - x0, y1 - y0, 0), stretch=(k, k, 1), transparent=True, shading="fullbright" if glow else "flat", frames=n,
                                    painter=(lambda face, w, h, frame=None, mine=mine: mine[frame or 0])))
            self.root.add(node)
            stop = times[b] if b < len(times) else ends
            self.draws.append(dict(name=node.name, times=list(times[a:b]), ends=stop, big=big))
        if name == "Draw" or self.breaks is None:
            self.breaks = max(self.breaks or 0, ends)

    # ---- blocks
    def block(self, name, size, paint, way, like=None, glow=False, faces=None, smooth=False, fine=1.0):
        """A painted block that goes its way: way(frame) -> (place, turn, size) or None while it is not there. size: one number or three. like:
        another block of the same size whose texture it shows."""
        n = Node(name, shape=Shape("box", size, painter=paint, shading="fullbright" if glow else "flat", transparent=True, faces=faces))
        self.root.add(n)
        self.pieces.append(dict(name=name, way=way, smooth=smooth, fine=fine))
        if like:
            self.like[name] = like
        return n

    def card(self, name, pic, way, glow=True, fine=1.0, dense=DENSE):
        """One drawing that goes a way of its own: a quad, turned as the way turns it."""
        img = pic.image() if isinstance(pic, Art) else pic
        k = PX / float(dense)
        n = Node(name, shape=Shape("quad", (img.shape[1], img.shape[0], 0), stretch=(k, k, 1), transparent=True, shading="fullbright" if glow else "flat", double_sided=True,
                                   painter=lambda face, w, h, frame=None: img))
        self.root.add(n)
        self.pieces.append(dict(name=name, way=way, smooth=False, fine=fine))
        return n

    def sprite(self, name, pics, way, look, like=None, glow=False, fine=1.0, dense=DENSE, tilt=TILT):
        """A small picture that faces the eye and goes its own way, showing one of its drawings at each frame: look(frame) -> which. Its way's
        turn is about the line to the eye, in degrees (a number)."""
        img = [(p.image() if isinstance(p, Art) else p) for p in pics]
        k, h, w = PX / float(dense), img[0].shape[0], img[0].shape[1]
        n = Node(name, rot=q_axis("x", -tilt), shape=Shape("quad", (w, h, 0), stretch=(k, k, 1), transparent=True, shading="fullbright" if glow else "flat", frames=len(img),
                                                           painter=lambda face, w_, h_, frame=None: img[frame or 0]))
        self.root.add(n)

        def go(f):
            at = way(f)
            if at is None:
                return None
            q = q_axis("z", at[1]) if np.isscalar(at[1]) else QI
            return at[0], q, at[2] if not np.isscalar(at[2]) else (at[2], at[2], 1.0)
        self.pieces.append(dict(name=name, way=go, smooth=False, fine=fine, look=look, count=len(img)))
        if like:
            self.like[name] = like
        return n

    # ---- done
    def clip(self, stride):
        a = B.Anim(self.end, hold_last=True)
        for d in self.draws:
            name, n = d["name"], len(d["times"])
            a.pos(name, 0, (0, UNDER, 0), smooth=False)
            a.pos(name, self.end, (0, UNDER, 0), smooth=False)
            a.visible(name, 0, d["times"][0] <= 0)
            if d["times"][0] > 0:
                a.visible(name, d["times"][0], True)
            a.visible(name, min(d["ends"], self.end - 1), False)
            for i, t in enumerate(d["times"]):
                a.uv(name, t if i else 0, 0, (n // 2 - i) * stride.get(name, 0))
            if d["big"]:
                track = [(f, d["big"](f)) for f in range(d["times"][0], min(d["ends"], self.end) + 1)]
                for f, v in fewer([(f, v if isinstance(v, tuple) else (v, v, 1.0)) for f, v in track], 0.02):
                    a.stretch(name, f, v, smooth=False)
        for p in self.pieces:
            self.track(a, p)
            if "look" in p:
                step, last = stride.get(self.like.get(p["name"], p["name"]), 0), None
                for f in range(self.end):
                    if p["way"](f) is None:
                        continue
                    i = max(0, min(p["count"] - 1, int(p["look"](f))))
                    if i != last:
                        a.uv(p["name"], f if last is not None else 0, 0, (p["count"] // 2 - i) * step)
                        last = i
        return a

    def track(self, a, p):
        """A piece's way as keys: only while it is there, and only those a straight line cannot do without."""
        name, places = p["name"], []
        for f in range(self.end + 1):
            places.append((f, p["way"](f)))
        spans, open_ = [], None
        for f, w in places + [(self.end + 1, None)]:
            if w is not None and open_ is None:
                open_ = f
            elif w is None and open_ is not None:
                spans.append((open_, f - 1))
                open_ = None
        a.visible(name, 0, bool(spans) and spans[0][0] == 0)
        pos, rot, big = [], [], []
        for s, e in spans:
            if s > 0:
                a.visible(name, s, True)
            e_ = min(e, self.end - 1)
            a.visible(name, min(e + 1, self.end - 1) if e + 1 < self.end else self.end - 1, False)
            here = [(f, w) for f, w in places[s:e_ + 1]]
            pos += fewer([(f, (float(w[0][0]), float(w[0][1]) + UNDER, float(w[0][2]))) for f, w in here], 0.55 * p["fine"])
            rot += fewer([(f, tuple(float(v) for v in w[1])) for f, w in here], 3.0 * p["fine"])
            big += fewer([(f, (float(w[2]),) * 3 if np.isscalar(w[2]) else tuple(float(v) for v in w[2])) for f, w in here], 0.035 * p["fine"])
        for f, v in pos:
            a.pos(name, f, v, smooth=False)
        if any(max(abs(x - y) for x, y in zip(v, QI)) > 1e-6 for _f, v in rot):
            for f, v in rot:
                a.rot(name, f, v, smooth=False)
        if any(max(abs(x - 1) for x in v) > 1e-6 for _f, v in big):
            for f, v in big:
                a.stretch(name, f, tuple(max(0.02, x) for x in v), smooth=False)

    def build(self):
        """(model, texture, clip, nodes)."""
        nodes = {n.name: n for n in self.root.walk()}
        kept = {}
        for n, of in self.like.items():
            s, t = nodes[n].shape, nodes[of].shape
            assert s.size == t.size, (n, of, s.size, t.size)
            kept[n], s.faces = s.faces, []
        for wide in (128, 256, 512):
            atlas, w, h = B.pack_atlas([self.root], width=wide) if self.fits(wide) else (None, wide, 9999)
            if h <= wide:
                break
        if h > 512:
            raise SystemExit("%s: its texture is %d by %d: 512 at the most" % (self.name, w, h))
        for n, of in self.like.items():
            nodes[n].shape.faces, nodes[n].shape.layout = kept[n], dict(nodes[of].shape.layout)
        stride = {n.name: n.shape.frame_stride() for n in self.root.walk() if n.shape.kind != "none" and n.shape.frames > 1}
        clip = self.clip(stride).to_json()
        for n in self.root.children:
            n.pivot = (n.pivot[0], n.pivot[1] - UNDER, n.pivot[2])
        model = B.to_json([self.root])
        for n in self.root.children:
            n.pivot = (n.pivot[0], n.pivot[1] + UNDER, n.pivot[2])
        if self.foe:
            model, clip = B.mirrored(model, clip)
        slim(clip)
        return model, atlas, clip, B.count_nodes([self.root])

    def fits(self, wide):
        return all(n.shape.kind == "none" or not n.shape.faces or max(n.shape.face_rect(f)[0] for f in n.shape.faces) + 1 <= wide for n in self.root.walk())


def slim(clip):
    """Small files: a hundredth of a texel is nothing."""
    for tr in clip["nodeAnimations"].values():
        for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
            for key in tr[ch]:
                key["delta"] = {k: round(v, places) + 0.0 for k, v in key["delta"].items()}
    return clip


def fewer(track, near):
    """The keys a track needs: those without which a straight way between its neighbours would be off by more than `near`."""
    if len(track) <= 2:
        return track
    keep = {0, len(track) - 1}
    turn = len(track[0][1]) == 4
    f = np.array([t[0] for t in track], float)
    v = np.array([t[1] for t in track], float)
    if turn:                                                                     # the same turn either way round
        for i in range(1, len(v)):
            if np.dot(v[i], v[i - 1]) < 0:
                v[i] = -v[i]
    stack = [(0, len(track) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        k = ((f[a + 1:b] - f[a]) / (f[b] - f[a]))[:, None]
        q = v[a] + (v[b] - v[a]) * k
        if turn:
            q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
            off = np.degrees(2 * np.arccos(np.clip(np.abs((q * v[a + 1:b]).sum(1)), 0, 1)))
            if np.dot(v[a], v[b]) < 0.35:                                        # a turn of more than a quarter and a half: never in one go
                off = np.maximum(off, near + 1)
        else:
            off = np.abs(q - v[a + 1:b]).max(1)
        i = int(np.argmax(off))
        if off[i] > near:
            m = a + 1 + i
            keep.add(m)
            stack += [(a, m), (m, b)]
    return [(track[i][0], tuple(v[i])) for i in sorted(keep)]


def used(frame):
    if frame is None or not frame[..., 3].any():
        return None
    ys, xs = np.nonzero(frame[..., 3])
    return ys.min(), ys.max() + 1, xs.min(), xs.max() + 1


def cuts(frames, most=6, high=510):
    """How to lay drawings on strips so that they take the least of a texture: runs of drawings, each cut to what its own show. Returns
    (first, past the last, (y0, y1, x0, x1)) for each strip."""
    n = len(frames)
    box = [used(f) for f in frames]
    h, w = next(f for f in frames if f is not None).shape[:2]

    def join(a, b):
        got = [x for x in box[a:b] if x is not None]
        if not got:
            return (0, 2, 0, 2)
        y0, y1, x0, x1 = min(g[0] for g in got), max(g[1] for g in got), min(g[2] for g in got), max(g[3] for g in got)
        return y0, y1 + (y1 - y0) % 2 if y1 + (y1 - y0) % 2 <= h else y1, x0, x1 + (x1 - x0) % 2 if x1 + (x1 - x0) % 2 <= w else x1
    best = {(0, 0): (0, None)}
    for b in range(1, n + 1):
        for a in range(b):
            y0, y1, x0, x1 = join(a, b)
            if (y1 - y0 + 0) * (b - a) > high:
                continue
            cost = (x1 - x0 + 1) * ((y1 - y0) * (b - a) + 1) + 500
            for s in range(1, most + 1):
                if (a, s - 1) in best and best[(a, s - 1)][0] + cost < best.get((b, s), (1e18, None))[0]:
                    best[(b, s)] = (best[(a, s - 1)][0] + cost, a)
    s = min((s for s in range(1, most + 1) if (n, s) in best), key=lambda s: best[(n, s)][0])
    out_, b = [], n
    while b > 0:
        a = best[(b, s)][1]
        out_.append((a, b, join(a, b)))
        b, s = a, s - 1
    return out_[::-1]


# ---------------------------------------------------------------------------------------------------- ways of going
def turned(axis, deg):
    a = math.radians(deg) / 2
    n = np.array(axis, float)
    n = n / (np.linalg.norm(n) or 1.0)
    s = math.sin(a)
    return (math.cos(a), n[0] * s, n[1] * s, n[2] * s)


def rest(seed):
    """A block's own first turn: any."""
    return q_mul(q_axis("y", rnd(seed, 501, 0, 360)), q_axis("x", rnd(seed, 502, 0, 360)))


def thrown(at, vel, seed, t0=0, life=40, spin=(6, 16), grow=(0.5, 1.0, 3), shrink=10, drag=0.0, g=G, floor=FLOOR, half=4.0, turn0=None, hold=None):
    """Out of the hit and down: a place, a speed (texels a frame), its own spin; it is born small and grows for a few frames, falls, lies where
    it lands and shrinks away in its last frames. drag: how much of its speed the air takes each frame. hold: (from, to, share): time runs so
    much slower for it between these frames of its own, so that it hangs."""
    axis = (rnd(seed, 511, -1, 1), rnd(seed, 512, -1, 1), rnd(seed, 513, -1, 1))
    speed = rnd(seed, 514, *spin) * (1 if rnd(seed, 515) > 0.5 else -1)
    q0 = rest(seed) if turn0 is None else turn0
    pos, v, places, turn, lies = np.array(at, float), np.array(vel, float), [], 0.0, False
    clock = 0.0
    for i in range(int(life) + 1):
        places.append((pos.copy(), turn))
        step = 1.0
        if hold and hold[0] <= i < hold[1]:
            step = hold[2]
        if not lies:
            v = v * (1 - drag * step)
            v[1] -= g * step
            pos = pos + v * step
            turn += speed * step
            if pos[1] <= floor + half and v[1] < 0:
                pos[1], lies = floor + half, True

    def way(f):
        i = f - t0
        if i < 0 or i > life:
            return None
        p, a = places[int(i)]
        size = grow[0] + (grow[1] - grow[0]) * min(1.0, i / max(1.0, grow[2])) if grow else 1.0
        size *= 1 - ease(life - shrink, life, i) if shrink else 1.0
        if size < 0.03:
            return None
        return p, q_mul(turned(axis, a), q0), size
    return way


def rolls(at, vel, seed, t0=0, life=40, big=1.0, drag=0.12, rise=0.10, spin=2.0, peak=0.35, late=0.0):
    """Smoke's way: out fast, slower and slower, a little upward; it swells, then shrinks away."""
    axis = (rnd(seed, 521, -1, 1), rnd(seed, 522, -0.4, 0.4), rnd(seed, 523, -1, 1))
    q0 = rest(seed)
    a = np.array(at, float)
    v = np.array(vel, float)

    def way(f):
        i = f - t0
        if i < 0 or i > life:
            return None
        far = (1 - (1 - drag) ** i) / drag
        q = i / float(life)
        size = big * (0.34 + 0.66 * out(q / peak, 2.0)) if q < peak else big * (1 - ((q - peak) / (1 - peak)) ** 1.7)
        if size < 0.05:
            return None
        return a + v * far + np.array((0, rise * i * (0.4 + q), 0)), q_mul(turned(axis, spin * far * 0.9), q0), size
    return way


def upon(axis):
    """The turn that lays a block's own height along a way."""
    d = np.array(axis, float)
    d = d / (np.linalg.norm(d) or 1.0)
    y = np.array((0.0, 1.0, 0.0))
    c, w = np.cross(y, d), 1 + float(y @ d)
    if w < 1e-6:
        return (0.0, 1.0, 0.0, 0.0)
    return B.q_norm((w, c[0], c[1], c[2]))


CORNER = q_mul(q_axis("x", 35.26), q_axis("z", 45))                             # a block stood on a corner: a point from blocks


def drifts(at, vel, seed, t0=0, life=40, big=1.0, drag=0.12, rise=0.10, peak=0.30, small=0.40, last=0.72, turn=0.0):
    """Smoke's way for a sprite: out fast, slower and slower, a little upward; it swells and keeps its size (its drawings eat it away)."""
    a, v = np.array(at, float), np.array(vel, float)

    def way(f):
        i = f - t0
        if i < 0 or i > life:
            return None
        far, q = (1 - (1 - drag) ** i) / drag, i / float(life)
        size = big * (small + (1 - small) * out(q / peak, 2.0)) if q < peak else big * (1 - (1 - last) * ((q - peak) / (1 - peak)) ** 1.4)
        return a + v * far + np.array((0, rise * i * (0.4 + q), 0)), turn * i, size
    return way


def stage(t0, life, steps):
    """Which of a sprite's drawings is shown: steps are shares of its life at which the next one comes."""
    return lambda f: sum(1 for s in steps if (f - t0) / float(life) >= s)


def smoke(ramp, seed=1, size=0.62, balls=4, hot=None, low=0.10, high=0.90, dense=DENSE, rim=1):
    """The drawings of a puff of smoke, six of them: struck pale (hot: a ramp it is lit by), whole, deeper; then it comes apart into the balls
    it is made of, and they shrink."""
    core = [(0.02, -0.02, 0.30)] + [(0.25 * math.cos(TAU * (i + rnd(i, seed, -0.25, 0.25)) / balls + seed), 0.17 * math.sin(TAU * (i + rnd(i, seed, -0.25, 0.25)) / balls + seed), (0.23, 0.15, 0.20, 0.12, 0.17)[i % 5]) for i in range(balls)]
    pics = []
    for f, (apart, left, up) in enumerate(((0.90, 0.92, 0.06), (1.0, 1.0, 0.0), (1.10, 0.97, -0.04), (1.30, 0.80, -0.08), (1.52, 0.56, -0.12), (1.70, 0.30, -0.16))):
        a = Art(size * 1.62, size * 1.42, dense)
        k = size / 0.80
        a.puffs([(x * k * apart, (y + 0.03 * f) * k * (apart if y > 0 else 0.5 + 0.5 * apart), r * k * left * (1 if n else (1.0, 1.0, 0.95, 0.76, 0.48, 0.0)[f])) for n, (x, y, r) in enumerate(core)],
                hot if hot is not None and f == 0 else ramp, high + up, low, rim=rim if f < 4 else 0, whole=(0.62, 0.62, 0.60, 0.40, 0.2, 0.0)[f])
        pics.append(a)
    return pics


# ---------------------------------------------------------------------------------------------------- written down
def held_reach(model, clip, frame):
    """How low and how high a posed model reaches as the test of the pack's props measures it: the last key at or before the frame holds,
    and a shape is as large as it was built."""
    ys = []

    def key(name, track):
        best = None
        for k in clip["nodeAnimations"].get(name, {}).get(track, []):
            if k["time"] <= frame:
                best = k["delta"]
        return best

    def walk(node, at, q, off):
        p = node["position"]
        pos = np.array((p["x"], p["y"], p["z"]))
        m = key(node["name"], "position")
        if m:
            pos = pos + np.array((m["x"], m["y"], m["z"]))
        here = at + B.q_to_mat(q) @ (off + pos)
        o = node["orientation"]
        rot = q_mul(q, (o["w"], o["x"], o["y"], o["z"]))
        s = node["shape"]
        so = np.array((s["offset"]["x"], s["offset"]["y"], s["offset"]["z"]))
        if s["type"] != "none" and key(node["name"], "shapeVisible") is not False:
            size, st = s["settings"]["size"], s["stretch"]
            half = np.array((size["x"] * st["x"], size["y"] * st["y"], size.get("z", 0) * st["z"])) / 2
            r = B.q_to_mat(rot)
            ys.extend((here + r @ (so + half * np.array((a, b, c))))[1] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1))
        for c in node.get("children", []):
            walk(c, here, rot, so)
    for n in model["nodes"]:
        walk(n, np.zeros(3), QI, np.zeros(3))
    return (min(ys) / PX, max(ys) / PX) if ys else (0.0, 0.0)


def write(rig, what, props, twin=False):
    """A landing's files, and its row of props.json. twin: the same struck from the other side, on the same texture."""
    model, atlas, clip, n = rig.build()
    clip = slim(clip)                                                           # as it is written: what is measured below is what the pack holds
    pid = "Rpg_Prop_" + rig.name
    ms = int(round(rig.end * 1000 / 60))
    brk = int(round(min(rig.breaks or rig.end - 4, rig.end - 2) * 1000 / 60))
    low, high = held_reach(model, clip, int(brk * 60 / 1000.0 / 2))
    wide = [abs(x) for f in range(0, rig.end, 6) for q in B.flatten(model, pose=B.sample_anim(clip, f)) for x in np.asarray(q["verts"])[:, 0]]
    deep = [abs(x) for f in range(0, rig.end, 6) for q in B.flatten(model, pose=B.sample_anim(clip, f)) for x in np.asarray(q["verts"])[:, 2]]
    fw, fd = round(2 * max(wide) / PX, 2), round(2 * max(deep) / PX, 2)
    box = {"Min": {"X": -round(fw / 2, 2), "Y": 0.0, "Z": -round(fd / 2, 2)}, "Max": {"X": round(fw / 2, 2), "Y": round(max(high, 1.0) + 0.1, 2), "Z": round(fd / 2, 2)}}
    # how wide the row says it is: its drawings', not how far its splinters fly
    drawn = {d["name"] for d in rig.draws}
    edge = [abs(n.pivot[0]) + n.shape.size[0] * n.shape.stretch[0] / 2 for n in rig.root.children if n.name in drawn]
    if edge:
        fw = round(2 * max(edge) / PX, 2)
    # the rules a prop of the pack is held to (PropAssetsTest, StageDataTest), so that an export says it and not a test an hour later
    if rig.ground:
        assert -0.6 < low <= 0.03, "%s lies on the ground: its lowest point is at %.2f" % (pid, low)
    else:
        assert low > -1.35, "%s hangs too low: %.2f" % (pid, low)
        assert fw * 1.4 < 5.6, "%s is %.2f blocks wide, and 1.4 times that on a boss" % (pid, fw)
    for t in ((False, True) if twin else (False,)):
        m, c = B.mirrored(model, clip) if t else (model, clip)
        name, own = rig.name + ("_L" if t else ""), pid + ("_L" if t else "")
        P.write_model(name, own, m, None if t else atlas, {"Play": c}, rig.name, box)
        row = {"what": what if not t else "The same from the other side: an enemy's.", "clip": "Play", "ms": ms, "breakMs": brk, "wide": min(fw, 9.99), "deep": min(fd, 9.99), "tall": round(high, 2),
               "ground": rig.ground}
        if not rig.ground:
            row.update(fits=P.FITS, front=round(getattr(rig, "front", FRONT) / PX, 3), lean=0.0, chest=round(CHEST / PX, 3))
        if twin and not t:
            row["twin"] = pid + "_L"
        props[own] = row
    keys = sum(len(v) for t in clip["nodeAnimations"].values() for v in t.values())
    print("%-24s %2d nodes, texture %s, %d frames, %d keys, %d KB" % (pid, n, atlas.shape[1::-1], rig.end, keys, len(json.dumps(clip)) // 1024))
    return row
