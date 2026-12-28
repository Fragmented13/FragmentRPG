"""The interface's quiet layer (Dec 25, 2026: "the enemies have all this clutter above their names", "the ui is too big maybe like 30% smaller").

What an enemy means to do is one shape and one number on a soft dark shadow, without a box; what stands beside them is as small. So these pieces are
drawn as shapes that are read at 30 of the client's units (40 px on a screen of 1440 lines): a blade, two for a blow on several, a shield, a cross
that mends, two arrows for what makes its side stronger, a skull for the great blow, a broken blade for one who does nothing. Red strikes this round,
pale gets ready, dark cannot be reached by the raised move.

Everything here is painted in the CLIENT's own units, two px each (info "true": tools/zoom.py), and is drawn one to one.

python3 plan7.py look <out.png>        the pieces, large and as they are, on grass and on slate
python3 plan7.py export                the pieces into the kit
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

import brush3 as B
import kit6 as K
import paint3 as P
from kit6 import S, Sheet, eight, hewn, kept, poly2, ring_pts

RED = [(38, 4, 8), (92, 10, 16), (156, 22, 24), (214, 46, 38), (248, 98, 70), (255, 168, 130), (255, 238, 220)]
PALE = [(40, 38, 46), (84, 82, 92), (132, 130, 138), (178, 175, 178), (214, 210, 204), (240, 236, 224), (255, 254, 248)]
DARK = [(10, 11, 16), (20, 22, 30), (31, 34, 44), (44, 48, 60), (58, 63, 76), (74, 80, 94), (96, 102, 116)]
TONES = {"Red": RED, "Pale": PALE, "Off": DARK}
KINDS = ("Blade", "Blades", "Shield", "Mend", "Rally", "Skull", "Broken")
SMALLS = ("Glass", "Door", "Egg", "Puff", "Boot", "Heart")       # what is counted down beside it: turns, a door's hits, what hatches, spores, one who runs; and a heart that splits: the blow fells it
PLAN, SMALL = 30, 21                                    # units: a plan's picture, and one of what stands beside it
FACE, RING = 66, 96                                     # units: the face of whoever has the turn, and its ring with the ring's shadow


def turned(pts, deg, c=(0.0, 0.0), at=(0.0, 0.0), k=1.0):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(at[0] + k * ((x - c[0]) * ca - (y - c[1]) * sa), at[1] + k * ((x - c[0]) * sa + (y - c[1]) * ca)) for x, y in pts]


def sword(deg, at, k=1.0, cut_=None):
    """A short broad sword, its point up before it is turned: its blade in two halves (the lit one and the other), its guard, its grip."""
    left = [(0, -15.6), (0, 3.2), (-3.5, 3.2), (-3.5, -10.6)]
    right = [(0, -15.6), (3.5, -10.6), (3.5, 3.2), (0, 3.2)]
    guard = [(-7.6, 3.0), (7.6, 3.0), (6.6, 6.6), (-6.6, 6.6)]
    grip = [(-1.9, 6.4), (1.9, 6.4), (1.9, 11.4), (-1.9, 11.4)]
    knob = [(0, 9.8), (2.9, 12.6), (0, 15.4), (-2.9, 12.6)]
    return [turned(p, deg, (0, 0), at, k) for p in (left, right, guard, grip, knob)]


def whole_of(q, polys):
    m = np.zeros((q.h * S, q.w * S), np.float32)
    for p in polys:
        m = np.maximum(m, q.poly(p))
    return m


def laid(q, ramp, polys, tones, rim=2.0, seed=2):
    """Shapes in one ramp, each with a tone of its own, with one dark rim round them all, the light from the upper left on every edge."""
    q.rim(whole_of(q, polys), rim, (9, 6, 12))
    for p, (lo, hi) in zip(polys, tones):
        q.lay(*hewn((q.w, q.h), q.poly(p), ramp, seed, 1.7, lo, hi, 0, 0.05, 0.0, 0.10, 0.34))


@kept
def plan(kind, tone, n=PLAN):
    """What an enemy means to do, as one shape."""
    ramp = TONES[tone]
    q = Sheet(n, n)
    c = n / 2.0
    blade = ((0.62, 1.0), (0.36, 0.72), (0.30, 0.86), (0.16, 0.60), (0.34, 0.92))
    if kind == "Blade":
        laid(q, ramp, sword(45, (c - 0.6, c + 0.6), 1.10), blade)
    elif kind == "Blades":
        back, front = sword(-45, (c + 0.6, c + 0.6), 1.10), sword(45, (c - 0.6, c + 0.6), 1.10)
        laid(q, ramp, back, [(lo * 0.62, hi * 0.72) for lo, hi in blade], 1.9)
        laid(q, ramp, front, blade, 1.7, 5)
    elif kind == "Shield":
        out = [(c - 11.2, 5.2), (c, 2.4), (c + 11.2, 5.2), (c + 10.6, 15.0), (c + 6.4, 22.6), (c, 27.6), (c - 6.4, 22.6), (c - 10.6, 15.0)]
        inn = [(c + (x - c) * 0.70, 14.4 + (y - 14.4) * 0.70) for x, y in out]
        laid(q, ramp, [out], [(0.42, 1.0)])
        q.lay(*hewn((n, n), q.poly(inn), ramp, 4, 1.4, 0.20, 0.62, 0, 0.05, 0.0, 0.16, 0.30))
        q.lay(*hewn((n, n), q.poly([(c - 1.7, 7.4), (c + 1.7, 7.4), (c + 1.7, 23.0), (c, 24.8), (c - 1.7, 23.0)]), ramp, 4, 1.2, 0.55, 1.0, 0, 0.0, 0.0, 0.1, 0.3))
    elif kind == "Mend":
        a, r = 4.4, 12.2
        cross = [(c - a, c - r), (c + a, c - r), (c + a, c - a), (c + r, c - a), (c + r, c + a), (c + a, c + a), (c + a, c + r), (c - a, c + r), (c - a, c + a), (c - r, c + a), (c - r, c - a), (c - a, c - a)]
        laid(q, ramp, [cross], [(0.46, 1.0)])
    elif kind == "Rally":
        up = lambda y, k: [(c, y - 8.0 * k), (c + 11.4 * k, y + 2.6 * k), (c + 11.4 * k, y + 8.4 * k), (c, y - 1.8 * k), (c - 11.4 * k, y + 8.4 * k), (c - 11.4 * k, y + 2.6 * k)]
        laid(q, ramp, [up(9.8, 1.0), up(19.2, 1.0)], [(0.56, 1.0), (0.26, 0.74)])
    elif kind == "Skull":
        head = [(c - 11.0, 12.4), (c - 9.0, 6.0), (c - 3.8, 2.4), (c + 3.8, 2.4), (c + 9.0, 6.0), (c + 11.0, 12.4), (c + 10.2, 18.0), (c + 6.4, 20.8), (c + 6.0, 27.2), (c - 6.0, 27.2), (c - 6.4, 20.8), (c - 10.2, 18.0)]
        laid(q, ramp, [head], [(0.44, 1.0)], 2.1)
        ink = (18, 5, 9) if tone == "Red" else (20, 20, 28) if tone == "Pale" else (6, 7, 10)
        for s in (-1, 1):
            q.lay(ink, q.poly([(c + s * 1.9, 13.4), (c + s * 4.4, 10.6), (c + s * 8.6, 11.6), (c + s * 8.4, 16.0), (c + s * 5.4, 18.0), (c + s * 2.6, 16.6)]))
        q.lay(ink, q.poly([(c, 17.4), (c + 1.9, 20.8), (c - 1.9, 20.8)]))
        for x in (-3.2, 0.0, 3.2):
            q.lay(ink, q.poly([(c + x - 0.6, 22.8), (c + x + 0.6, 22.8), (c + x + 0.6, 27.0), (c + x - 0.6, 27.0)]) * 0.9)
    elif kind == "Broken":
        # the hilt with a stump of its blade, and the point that fell off it, apart
        at, k = (c - 0.6, c + 0.6), 1.08
        l, r, guard, grip, knob = sword(45, at, k)
        stump = [turned(p, 45, (0, 0), at, k) for p in ([(0, -5.0), (0, 3.2), (-3.5, 3.2), (-3.5, -2.2)], [(0, -5.0), (3.5, -1.2), (3.5, 3.2), (0, 3.2)])]
        tip = [turned(p, 80, (0, -10), (c + 8.4, 8.2), k) for p in ([(0, -15.6), (0, -6.6), (-3.5, -9.0), (-3.5, -10.6)], [(0, -15.6), (3.5, -10.6), (3.5, -8.6), (0, -6.6)])]
        laid(q, ramp, stump + [guard, grip, knob] + tip, [blade[0], blade[1], blade[2], blade[3], blade[4], blade[0], blade[1]])
    return q.done()


@kept
def soft(n=50, k=0.62):
    """The shadow that a picture and its number stand on, with no edge anywhere: a 9-slice whose corners hold the whole of its fading."""
    yy, xx = np.mgrid[0:n * S, 0:n * S].astype(np.float32) / S + 0.25
    c = n / 2.0
    # how far outside a small square in the middle a point lies: round corners by themselves
    dx, dy = np.maximum(np.abs(xx - c) - 1.0, 0), np.maximum(np.abs(yy - c) - 1.0, 0)
    d = np.hypot(dx, dy) / (c - 1.0)
    v = np.clip(1 - d, 0, 1)
    v = v * v * (3 - 2 * v)
    v = np.clip(v * 1.5, 0, 1) * k
    a = np.zeros((n * S, n * S, 4), np.float32)
    a[..., 0:3] = (9, 9, 15)
    a[..., 3] = v * 255
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


@kept
def small(kind, tone="Pale", n=SMALL):
    """What is counted beside a plan, in the same one ramp."""
    ramp = TONES[tone]
    q = Sheet(n, n)
    c = n / 2.0
    if kind == "Glass":
        caps = [[(c - 7.2, 1.8), (c + 7.2, 1.8), (c + 7.2, 4.8), (c - 7.2, 4.8)], [(c - 7.2, n - 4.8), (c + 7.2, n - 4.8), (c + 7.2, n - 1.8), (c - 7.2, n - 1.8)]]
        glass = [(c - 5.4, 4.4), (c + 5.4, 4.4), (c + 5.0, 7.2), (c + 1.3, c), (c + 5.0, n - 7.2), (c + 5.4, n - 4.4), (c - 5.4, n - 4.4), (c - 5.0, n - 7.2), (c - 1.3, c), (c - 5.0, 7.2)]
        laid(q, ramp, [glass] + caps, [(0.10, 0.34), (0.60, 1.0), (0.44, 0.86)], 1.6)
        for p in ([(c - 3.4, 7.2), (c + 3.4, 7.2), (c + 0.6, c - 0.4), (c - 0.6, c - 0.4)], [(c, n - 9.4), (c + 4.2, n - 4.9), (c - 4.2, n - 4.9)]):
            q.lay(ramp[5], q.poly(p))
    elif kind == "Door":
        wood = [(c - 7.4, 2.0), (c + 7.4, 2.0), (c + 7.4, n - 2.0), (c - 7.4, n - 2.0)]
        laid(q, ramp, [wood], [(0.26, 0.70)], 1.6)
        for x in (-2.6, 2.2):
            q.lay(ramp[0], q.poly([(c + x, 2.4), (c + x + 0.8, 2.4), (c + x + 0.8, n - 2.4), (c + x, n - 2.4)]) * 0.85)
        for y in (4.8, n - 8.0):
            q.lay(*hewn((n, n), q.poly([(c - 7.4, y), (c + 7.4, y), (c + 7.4, y + 3.0), (c - 7.4, y + 3.0)]), ramp, 3, 1.0, 0.60, 1.0, 0, 0.0, 0.0, 0.1, 0.3))
        q.lay(ramp[6], q.poly(ring_pts(c + 4.9, c + 0.6, 1.3, 12)))
    elif kind == "Egg":
        egg = [(c + 7.0 * math.sin(t) * (1.0 - 0.16 * math.cos(t)), c + 0.8 - 8.6 * math.cos(t)) for t in [2 * math.pi * i / 36 for i in range(36)]]
        laid(q, ramp, [egg], [(0.42, 1.0)], 1.6)
        q.lay(ramp[0], q.poly([(c - 7.0, 9.4), (c - 4.0, 11.4), (c - 1.6, 8.6), (c + 1.2, 11.8), (c + 3.6, 8.8), (c + 7.0, 11.0), (c + 7.0, 12.4), (c + 3.7, 10.6), (c + 1.2, 13.8), (c - 1.5, 10.6), (c - 4.1, 13.2), (c - 7.0, 11.0)]))
    elif kind == "Puff":
        laid(q, ramp, [ring_pts(6.4, 12.6, 4.6, 24), ring_pts(14.2, 13.2, 4.9, 24), ring_pts(10.2, 7.4, 5.2, 24)], [(0.26, 0.76), (0.34, 0.88), (0.50, 1.0)], 1.6)
        for x, y, r in ((5.4, 12.2, 1.0), (13.6, 14.2, 1.2), (15.4, 11.6, 0.8), (10.8, 6.6, 1.2), (8.6, 8.8, 0.8)):
            q.lay(ramp[1], q.poly(ring_pts(x, y, r, 12)))
    elif kind == "Boot":
        boot = [(5.4, 2.2), (11.8, 2.2), (11.4, 10.6), (17.4, 12.8), (18.8, 15.6), (18.8, 17.0), (4.6, 17.0), (5.8, 10.0)]
        laid(q, ramp, [boot, [(4.2, 16.4), (19.0, 16.4), (19.0, 19.0), (12.6, 19.0), (11.6, 18.0), (9.2, 18.0), (8.8, 19.0), (4.2, 19.0)], [(4.6, 2.0), (12.6, 2.0), (12.6, 5.0), (4.6, 5.0)]], [(0.34, 0.86), (0.10, 0.40), (0.60, 1.0)], 1.5)
    elif kind == "Heart":
        def lobe(t):
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            return x * 0.52, y * 0.52
        half = [lobe(math.pi * i / 30) for i in range(31)]                          # the right one, from the notch round to the point
        crack = [(0.6, 4.6), (2.4, 1.4), (-1.2, -1.2), (1.4, -3.6)]
        right = [(c + 0.9 + x, c + 0.2 + y) for x, y in half + crack]
        left_ = [(c - 0.9 - x, c + 0.2 + y) for x, y in half] + [(c - 1.1 + x, c + 0.2 + y) for x, y in crack]
        laid(q, ramp, [left_, right], [(0.40, 1.0), (0.24, 0.80)], 1.5)
    return q.done()


@kept
def mouse(side, w=21, h=27):
    """The hand's own two buttons, for a question with two answers: the one that is meant is lit."""
    q = Sheet(w, h)
    c = w / 2.0
    body = [(c - 5.0, 1.9), (c + 5.0, 1.9), (c + 8.0, 5.4), (c + 8.6, 12.0), (c + 8.0, 20.4), (c + 4.6, 25.0), (c - 4.6, 25.0), (c - 8.0, 20.4), (c - 8.6, 12.0), (c - 8.0, 5.4)]
    m = q.poly(body)
    q.rim(m, 1.7)
    q.lay(*hewn((w, h), m, PALE, 3, 2.4, 0.30, 0.86, 0, 0.05, 0.0, 0.18, 0.34))
    s = -1 if side == "Left" else 1
    half = q.poly([(c + s * 0.9, 0), (c + s * 12, 0), (c + s * 12, 11.0), (c + s * 0.9, 11.0)])
    other = q.poly([(c - s * 0.9, 0), (c - s * 12, 0), (c - s * 12, 11.0), (c - s * 0.9, 11.0)])
    inner = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    q.lay(*hewn((w, h), np.minimum(half, inner), K.GOLD, 4, 1.8, 0.50, 1.0, 0, 0.0, 0.0, 0.12, 0.30))
    q.lay(*hewn((w, h), np.minimum(other, inner), DARK, 4, 1.8, 0.45, 0.95, 0, 0.0, 0.0, 0.12, 0.30))
    q.lay((14, 13, 20), np.minimum(q.poly([(c - 9, 11.0), (c + 9, 11.0), (c + 9, 12.4), (c - 9, 12.4)]) + q.poly([(c - 0.8, 1.6), (c + 0.8, 1.6), (c + 0.8, 11.6), (c - 0.8, 11.6)]), m))
    return q.done()


@kept
def medal(cls, n=RING):
    """The ring round the face of whoever has the turn: gold, a band of enamel in the class's own colour in it, four studs; dark where the face lies."""
    band = K.BANDS[cls][0]
    q = Sheet(n, n)
    c = n / 2.0
    out, mid, inn, hole = (q.poly(ring_pts(c, c, r, 64)) for r in (42, 38.6, 35.2, 32.6))
    q.shadow(out, 1.2, 2.4, 2.2, 0.62)
    q.rim(out, 1.6)
    q.lay(*hewn((n, n), out, K.GOLD, 5, 2.6, 0.16, 1.0, 9, 0.08, 0.12, 0.26, 0.42))
    q.lay((14, 8, 10), np.clip(q.poly(ring_pts(c, c, 39.4, 64)) - hole, 0, 1))
    q.lay(*hewn((n, n), np.clip(mid - inn, 0, 1), band, 3, 1.5, 0.34, 0.92, 0, 0.05, 0.0, 0.26, 0.34))
    q.lay(*hewn((n, n), np.clip(q.poly(ring_pts(c, c, 34.8, 64)) - hole, 0, 1), K.GOLD, 7, 1.1, 0.30, 1.0, 0, 0.05, 0.0, 0.26, 0.40))
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        x, y = c + 38.4 * math.cos(t), c + 38.4 * math.sin(t)
        g = q.poly([(x, y - 5.2), (x + 5.2, y), (x, y + 5.2), (x - 5.2, y)])
        q.rim(g, 1.2)
        q.lay(*hewn((n, n), g, K.GOLD, 4, 2.2, 0.40, 1.0, 0, 0.0, 0.0, 0.1, 0.42))
    q.lay((12, 9, 18), hole)
    return q.done()


def in_ring(im, n=FACE):
    """A face cut round, for that ring's hole; the shade the ring throws on it."""
    big = im.convert("RGBA").resize((n * S, n * S), Image.LANCZOS)
    a = np.asarray(big).astype(np.float32)
    q = Sheet(n, n)
    c = n / 2.0
    m = q.poly(ring_pts(c, c, c - 0.25, 72))
    yy, xx = np.mgrid[0:n * S, 0:n * S].astype(np.float32) / S + 0.25
    lit = 1 - 0.55 * np.clip((np.hypot(xx - c - 1.6, yy - c - 2.2) - (c - 6)) / 7.0, 0, 1)
    a[..., :3] *= lit[..., None]
    a[..., 3] = m * 255
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), "RGBA")


@kept
def name_cloth(cls, w=66, h=30):
    """What the name of whoever has the turn is written on: a strip of their class's own cloth, its ends cut to a point, a thread of gold along it. A 9-slice: its ends are never drawn out."""
    ramp = K.BANDS[cls][0]
    q = Sheet(w, h)
    m = q.poly([(12, 3), (w - 12, 3), (w - 3, 13.5), (w - 12, 24), (12, 24), (3, 13.5)])
    q.shadow(m, 0, 2.4, 1.8, 0.55)
    q.rim(m, 1.5)
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    v = 0.46 - 0.17 * np.abs(yy - 12) / 11 - 0.06 * (np.mod(yy, 2.0) < 1.0)
    q.lay(B.ramp(np.clip(v, 0, 1), ramp) * 255, m)
    a, b = (q.poly([(12 + k * 0.4, 3 + k), (w - 12 - k * 0.4, 3 + k), (w - 3 - k * 1.3, 13.5), (w - 12 - k * 0.4, 24 - k), (12 + k * 0.4, 24 - k), (3 + k * 1.3, 13.5)]) for k in (1.6, 2.7))
    q.lay(B.ramp(np.clip(0.92 - yy / h * 0.6, 0, 1), P.GOLD) * 255, np.clip(a - b, 0, 1))
    return q.done()


@kept
def round_mark(n=30):
    """Where the round turns, between two pictures of the turn order: a small slab of slate on its point, the next round's number on it."""
    q = Sheet(n, n)
    c = n / 2.0
    d = lambda r: q.poly([(c, c - r), (c + r, c), (c, c + r), (c - r, c)])
    m = d(13.4)
    q.shadow(m, 0, 1.6, 1.4, 0.5)
    q.rim(m, 1.1)
    q.lay(*hewn((n, n), m, K.STEELY, 3, 1.8, 0.10, 0.72, 0, 0.05, 0.0, 0.2, 0.34))
    q.lay((22, 30, 44), d(10.8))
    return q.done()


GRASS = (74, 104, 52)


def pieces():
    """name: (image at two px a unit of the client's, its border or 0)."""
    o = {}
    for kind in KINDS:
        for tone in TONES:
            o["Plan_%s%s" % (kind, tone)] = (plan(kind, tone), 0)
    for kind in SMALLS:
        for tone in ("Pale", "Off"):
            o["Count_%s%s" % (kind, tone)] = (small(kind, tone), 0)
    for side in ("Left", "Right"):
        o["Mouse_" + side] = (mouse(side), 0)
    for cls in K.BANDS:
        o["Medal_" + cls], o["Named_" + cls] = (medal(cls), 0), (name_cloth(cls), 14)
    o["RoundMark"] = (round_mark(), 0)
    o["Soft"], o["SoftS"] = (soft(), 24), (soft(26, k=0.80), 12)
    for im, _b in o.values():
        im.info["true"] = True
    return o


def faces():
    """Everybody who can have a turn of ours, cut round for the ring."""
    import faces5
    import kit3
    import paint3
    o = {}
    for name, pic in kit3.FACES.items():
        o["FaceM_" + name] = (in_ring(paint3.painted(pic, FACE * S)), 0)
    for name in faces5.PEOPLE:
        o["FaceM_" + name] = (in_ring(faces5.face(name, FACE * S)), 0)
    for im, _b in o.values():
        im.info["true"] = True
    return o


def look(out):
    ps = {**pieces(), **faces()}
    W, H = 1500, 1300
    im = Image.new("RGBA", (W, H), GRASS + (255,))
    im.paste((24, 32, 46, 255), (0, H // 2, W, H))
    for half in (0, H // 2):
        x, y, row = 14, half + 14, 0
        for name, (p, b) in ps.items():
            big = p.resize((p.width * 2, p.height * 2), Image.NEAREST)
            if x + big.width + p.width > W - 20:
                x, y, row = 14, y + row + 10, 0
            im.alpha_composite(big, (x, y))
            im.alpha_composite(p.resize((int(round(p.width * 2 / 3)), int(round(p.height * 2 / 3))), Image.BILINEAR), (x + big.width + 2, y + 8))
            x += big.width + p.width + 6
            row = max(row, big.height)
    im.convert("RGB").save(out)


def export(only=()):
    import json
    import kit3
    rows = json.load(open(kit3.MANIFEST))
    n = 0
    for name, (im, border) in {**pieces(), **faces()}.items():
        if not only or name.startswith(tuple(only)):
            kit3.put(name, im, border, kit3.PACK, rows)
            n += 1
    json.dump(rows, open(kit3.MANIFEST, "w"), indent=1, sort_keys=True)
    print(n, "pieces; the kit has", len(rows))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["export"]:
        export(a[1:])
    else:
        look(a[1] if len(a) > 1 else "/tmp/plan7.png")
