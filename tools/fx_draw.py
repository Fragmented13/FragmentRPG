"""The drawings of the fight's landings (Dec 21, the art pass's look 2): what a blow leaves in the air and on a body.

tools/fx_rpg.py cuts them into sheets and design/render/prop3.py hangs them in front of a body. Everything here is
drawn by numbers, in the manner the first hits were: whole pixels, no half-clear ones, seven flat tones of one ramp
(two at the most in one drawing). What each drawing is held to, learned from the hits Angel liked and the two he did
not (tech notes, "The arcane hit drawn again"):

- up in one to three ticks, slow to leave: the largest drawing comes by the third, and the last half of its life is
  its pieces going;
- a big burst begins with one dark drawing, then a white one: the pair is what is felt as a blow;
- a mass dies by breaking into pieces that shrink (slivers, dots, crescents of dust), never by fading or by a dither;
- nothing jumps: every piece is where it was a drawing ago, a little further on;
- something is left behind for half a second or more, and it says what hit: a cut that cools, dust, an arrow, cracks,
  a last crackle, motes.

An Ink is one drawing. Coordinates are pixels from the upper left corner, y down; angles are radians, 0 to the right
and turning clockwise as the picture is seen. "Along" is to the right: the way a blow of the party's goes (the party
stands on the picture's left). A blow of the enemies' shows the same drawing the other way round (prop3.py's twins).
"""
import math

import numpy as np
from PIL import Image
from scipy import ndimage

TAU = 2 * math.pi

# ---------------------------------------------------------------------------------------------------- the paints
# seven tones each: 0 the darkest (a contour, a last trace), 6 the hottest
HOT = ["#6a1206", "#b82c0a", "#ee6410", "#ffa826", "#ffde72", "#fff4d4", "#ffffff"]
STEEL = ["#232a42", "#46506f", "#7886a8", "#b0bdd8", "#d9e2f0", "#f2f6fc", "#ffffff"]
WOOD = ["#2e1c0e", "#5e3d1c", "#96682e", "#cfa456", "#f0d898", "#fff3d0", "#ffffff"]
DUST = ["#33251a", "#6d5238", "#a5845c", "#cfb189", "#ead7b5", "#fbf2de", "#ffffff"]
STONE = ["#241a14", "#4f3b2b", "#80614a", "#ad8a68", "#d8bd97", "#f6e8cd", "#ffffff"]
STORM = ["#0c2436", "#135068", "#1f88a0", "#4cc3cc", "#9aebe2", "#dcfff6", "#ffffff"]
LIGHT = ["#6b430a", "#b67a16", "#eaaf2c", "#ffd95c", "#ffeea0", "#fffadf", "#ffffff"]
GOLD = ["#5a1410", "#a3271a", "#e0602a", "#ffb03a", "#ffe07a", "#fff6cf", "#ffffff"]          # a critical: crimson into gold
SOUL = ["#1d2036", "#3d4570", "#7480b4", "#aebbe6", "#d6def8", "#f1f5ff", "#ffffff"]          # a kill: cold and pale
MINT = ["#0d3b3a", "#14706a", "#2cb08f", "#74dcae", "#bff5cf", "#effff0", "#ffffff"]          # a mend: a green that is not a lawn's
DUSK = ["#170c2c", "#37195c", "#6a2b93", "#a355c4", "#d59ae4", "#f6dcf8", "#ffffff"]          # a mend that costs somebody
AIR = ["#41506a", "#7d90ac", "#b4c4d8", "#d8e3ee", "#eef4fa", "#fbfdff", "#ffffff"]           # a miss: nothing but air
VOID = ["#07040f", "#1c0b33", "#43147a", "#7d2bd0", "#c069ff", "#f0c8ff", "#ffffff"]          # the void: a hole with a lit rim
MOSS = ["#0e1f0c", "#24461a", "#4c7d22", "#8fb82f", "#cfe05a", "#f3f7b0", "#ffffff"]          # poison and spores: sour, never a lawn's green
SILK = ["#2c2632", "#5d5661", "#958e97", "#c9c6cf", "#e8ebf3", "#f9fbff", "#ffffff"]          # a web: steel's lights over a warm grey


# ---------------------------------------------------------------------------------------------------- chance
def _hash(ix, iy, salt):
    n = (np.asarray(ix, np.int64) * 374761393 + np.asarray(iy, np.int64) * 668265263 + int(salt) * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def rnd(i, salt, lo=0.0, hi=1.0):
    """The same number every run for the same i and salt."""
    return lo + (hi - lo) * float(_hash(int(i), 17, salt))


def noise(x, y, cell, salt):
    """Value noise in 0..1 whose lumps are about a cell across."""
    x, y = np.asarray(x, float) / cell, np.asarray(y, float) / cell
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(xi, yi, salt), _hash(xi + 1, yi, salt)
    c, d = _hash(xi, yi + 1, salt), _hash(xi + 1, yi + 1, salt)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def out(t, k=2.0):
    """Fast, then slow: 0 to 1."""
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** k


# ---------------------------------------------------------------------------------------------------- one drawing
class Ink:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.level = np.full((h, w), -1, np.int16)
        self.paint = np.zeros((h, w), np.int16)
        y, x = np.mgrid[0:h, 0:w]
        self.X, self.Y = x + 0.5, y + 0.5

    # ---- laying colour
    def lay(self, mask, level, paint=0):
        """Over whatever is there."""
        lv = np.broadcast_to(np.asarray(level), mask.shape)
        m = mask & (lv >= 0)
        self.level[m] = np.clip(lv[m], 0, 6)
        self.paint[m] = paint

    def under(self, mask, level, paint=0):
        """Only where nothing is yet."""
        self.lay(mask & (self.level < 0), level, paint)

    def hot(self, mask, level, paint=0):
        """Only where it is hotter than what is there."""
        self.lay(mask & (np.broadcast_to(np.asarray(level), mask.shape) > self.level), level, paint)

    def cut(self, mask):
        self.level[mask] = -1

    def inked(self):
        return self.level >= 0

    def contour(self, level=0, paint=0, over=None):
        """A line one pixel wide round everything that is there (over: only round this), so it holds on a pale ground."""
        m = self.inked() if over is None else over
        near = np.zeros_like(m)
        near[1:] |= m[:-1]
        near[:-1] |= m[1:]
        near[:, 1:] |= m[:, :-1]
        near[:, :-1] |= m[:, 1:]
        self.under(near & ~m, level, paint)

    # ---- shapes, as masks
    def disc(self, x, y, r, squash=1.0):
        return np.hypot(self.X - x, (self.Y - y) / squash) <= r

    def ring(self, x, y, r, thick, squash=1.0):
        d = np.hypot(self.X - x, (self.Y - y) / squash)
        return (d <= r) & (d > r - thick)

    def oval(self, x, y, rx, ry, thick):
        """The line of an oval, as thick at its ends as at its sides."""
        dx, dy = self.X - x, self.Y - y
        f = np.hypot(dx / rx, dy / ry)
        g = np.hypot(dx / (rx * rx), dy / (ry * ry)) / np.maximum(f, 1e-6)
        return np.abs((f - 1) / np.maximum(g, 1e-6)) <= thick / 2

    def turn(self, x, y, start=0.0):
        """Each pixel's turn round a point, 0..1 clockwise from start."""
        return ((np.arctan2(self.Y - y, self.X - x) - start) / TAU) % 1.0

    def stroke(self, x0, y0, x1, y1, r0, r1=None):
        """A tapered stroke from one point to another, r0 and r1 half its width at the two ends."""
        r1 = r0 if r1 is None else r1
        dx, dy = x1 - x0, y1 - y0
        n = dx * dx + dy * dy or 1e-9
        t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / n, 0, 1)
        return np.hypot(self.X - (x0 + dx * t), self.Y - (y0 + dy * t)) <= r0 + (r1 - r0) * t

    def spindle(self, x, y, angle, long, wide, power=1.0):
        """A glint: pointed at both ends, long and wide its half lengths."""
        c, s = math.cos(angle), math.sin(angle)
        u, v = (self.X - x) * c + (self.Y - y) * s, -(self.X - x) * s + (self.Y - y) * c
        t = np.clip(1 - np.abs(u) / max(1e-6, long), 0, 1)
        return (np.abs(u) <= long) & (np.abs(v) <= wide * t ** power)

    def star(self, x, y, points, far, near, start=0.0, bend=1.0, uneven=0.0, salt=0, squash=1.0):
        """A filled star: its points reach far (each a little less, by uneven), the hollows between them near."""
        dx, dy = self.X - x, (self.Y - y) / squash
        r, t = np.hypot(dx, dy), (np.arctan2(dy, dx) - start) / TAU * points
        k = np.floor(t + 0.5)
        reach = far * (1 - uneven * _hash(k % points, 3, salt))
        spike = np.clip(1 - np.abs(t - k) * 2, 0, 1) ** bend
        return r <= near + (reach - near) * spike

    def poly(self, points):
        inside = np.zeros((self.h, self.w), bool)
        n = len(points)
        for i in range(n):
            (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
            if y0 == y1:
                continue
            crosses = (self.Y < y0) != (self.Y < y1)
            inside ^= crosses & (self.X < x0 + (self.Y - y0) * (x1 - x0) / (y1 - y0))
        return inside

    # ---- things made of shapes
    def crescent(self, at, rx, ry, tilt, a0, a1, tail=0.0, head=1.0, thick=9.0, peak=0.6, worn=0.0, heat=6, cool=0,
                 strand=2.0, salt=1, paint=0, steps=(0.26, 0.5, 0.74), pieces=(5, 9)):
        """A blade's (or the wind's) crescent on a tilted ellipse, from the angle a0 round to a1. The outer edge leads
        and is the hottest; the inside is strands that begin later and go sooner. tail and head: how much of the arc
        shows (0..1). worn: how far it has broken into slivers (0 whole, 1 gone), the inner strands first. cool:
        tones taken off everywhere."""
        c, s = math.cos(tilt), math.sin(tilt)
        dx, dy = self.X - at[0], self.Y - at[1]
        u, v = (dx * c + dy * s) / rx, (-dx * s + dy * c) / ry
        ang = np.arctan2(v, u)
        along = ((ang - a0) % TAU) / (a1 - a0)
        local = np.hypot(rx * np.cos(ang), ry * np.sin(ang))
        depth = (1 - np.hypot(u, v)) * local                                    # px inward from the leading edge
        q = (along - tail) / max(1e-6, head - tail)
        q = np.where((q >= 0) & (q <= 1), q, -1)
        body = np.where(q < peak, np.clip(q / peak, 0, 1) ** 0.75, np.clip((1 - q) / (1 - peak), 0, 1) ** 0.62)
        t = thick * body
        inside = (q >= 0) & (depth >= -0.01) & (depth <= t) & (t >= 1.2)
        b = np.where(t > 0, depth / np.maximum(t, 1e-6), 1)
        k = np.floor(np.clip(depth, 0, None) / strand)
        late = _hash(k, 5, salt) * 0.30 * np.clip(b, 0, 1)                      # a strand's own ragged tail
        inside &= q >= late
        if worn > 0:
            n = pieces[0] + np.floor(_hash(k, 7, salt) * (pieces[1] - pieces[0] + 1))
            p = along * n + _hash(k, 9, salt)
            cell = np.floor(p)
            life = _hash(cell, k + 40, salt)
            left = 1 - worn * (0.72 + 0.75 * np.clip(b, 0, 1) + 0.55 * life)
            inside &= np.abs(p - cell - 0.5) < 0.5 * np.clip(left * 1.35, 0, 1)
        if worn <= 0.1:                                                         # whole: no crumb of it stands apart
            parts, many = ndimage.label(inside, np.ones((3, 3)))
            if many > 1:
                inside &= parts == 1 + np.argmax(np.bincount(parts.ravel())[1:])
        lv = heat - cool - (b > steps[0]).astype(int) - (b > steps[1]).astype(int) - (b > steps[2]).astype(int)
        self.lay(inside, np.maximum(lv, 0), paint)
        return inside

    def cloud(self, puffs, tones=(4, 3), paint=0, contour=None, frm=None):
        """Balls of dust as one cloud in two flat tones, lit from the upper left. A puff is (x, y, r, eaten): eaten 0..1
        is how far a hole has grown in it, from the side frm (a point: where the blow was) or from below, until a thin
        moon and then nothing is left."""
        whole = np.zeros((self.h, self.w), bool)
        parts = []
        for x, y, r, eaten in puffs:
            if r <= 0.6 or eaten >= 1:
                continue
            m = self.disc(x, y, r)
            if eaten > 0:
                bx, by = 0.35, 0.94
                if frm is not None:
                    far = math.hypot(frm[0] - x, frm[1] - y) or 1e-9
                    bx, by = (frm[0] - x) / far, (frm[1] - y) / far + 0.45
                    n = math.hypot(bx, by) or 1e-9
                    bx, by = bx / n, by / n
                gap = 0.98 * r * (1 - eaten * 0.72)
                m &= ~self.disc(x + bx * gap, y + by * gap, r * (0.22 + 0.86 * eaten))
            whole |= m
            parts.append((x, y, r, m))
        light = np.zeros((self.h, self.w), bool)
        for x, y, r, m in parts:                                                # the light lies on the cloud, not on each ball
            light |= self.disc(x - 0.26 * r, y - 0.32 * r, r * 0.74)
        self.lay(whole, tones[1], paint)
        self.lay(whole & light, tones[0], paint)
        if len(tones) > 2:
            spot = np.zeros((self.h, self.w), bool)
            for x, y, r, m in parts:
                if r > 5.5:
                    spot |= self.disc(x - 0.42 * r, y - 0.46 * r, r * 0.34)
            self.lay(whole & light & spot, tones[2], paint)
        if contour is not None:
            self.contour(contour, paint, over=whole)
        return whole

    def facets(self, points, tones=(5, 3, 1), paint=0, light=(-0.55, -0.83)):
        """A flat stone chip: the triangles between its middle and its sides, each one tone by the way its side faces."""
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        whole = self.poly(points)
        for i in range(len(points)):
            a, b = points[i], points[(i + 1) % len(points)]
            nx, ny = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
            d = math.hypot(nx, ny) or 1e-9
            lit = (nx * light[0] + ny * light[1]) / d
            self.lay(self.poly([(cx, cy), a, b]) & whole, tones[0] if lit > 0.35 else tones[1] if lit > -0.4 else tones[2], paint)
        return whole

    def bolt(self, points, core=1.4, halo=2.6, tones=(6, 4, 2), paint=0, sky=False):
        """Lightning along a line of points: a white core in a paler sheath with a dark edge, thinner toward its end
        (sky: thin where it starts instead, and full where it strikes)."""
        n = max(1, len(points) - 1)

        def wide(i):                                                            # a point at its start if it comes from the sky
            return (0.18 + 0.82 * min(1.0, i / 1.6)) if sky else 1 - 0.55 * i / n
        for grow, tone in ((halo, tones[2]), ((core + halo) / 2, tones[1]), (core, tones[0])):
            for i in range(n):
                a, b = points[i], points[i + 1]
                self.lay(self.stroke(a[0], a[1], b[0], b[1], grow * wide(i), grow * wide(i + 1)), tone, paint)

    def dot(self, x, y, size, level, paint=0):
        """A square spark, whole pixels: size 1, 2, 3 ..."""
        x0, y0 = int(round(x - size / 2)), int(round(y - size / 2))
        m = (self.X > x0) & (self.X < x0 + size) & (self.Y > y0) & (self.Y < y0 + size)
        self.lay(m, level, paint)

    def cross(self, x, y, arm, level, paint=0, core=None):
        """A small plus: a spark that twinkles, a mend's mark."""
        x0, y0 = int(round(x)), int(round(y))
        for k in range(-arm, arm + 1):
            for px, py in ((x0 + k, y0), (x0, y0 + k)):
                if 0 <= px < self.w and 0 <= py < self.h:
                    self.level[py, px] = level if (k or core is None) else core
                    self.paint[py, px] = paint

    def image(self, paints):
        table = np.array([[[int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255] for c in p] for p in paints], np.uint8)
        img = np.zeros((self.h, self.w, 4), np.uint8)
        m = self.level >= 0
        img[m] = table[self.paint[m], self.level[m]]
        return Image.fromarray(img, "RGBA")


def zigzag(x0, y0, x1, y1, kinks, sway, salt):
    """A lightning's line: points between two ends, each pushed aside by turns."""
    dx, dy = x1 - x0, y1 - y0
    far = math.hypot(dx, dy) or 1e-9
    nx, ny = -dy / far, dx / far
    out_ = [(x0, y0)]
    for i in range(1, kinks):
        t = (i + rnd(i, salt, -0.22, 0.22)) / kinks
        side = (1 if i % 2 else -1) * sway * rnd(i, salt + 1, 0.55, 1.0)
        out_.append((x0 + dx * t + nx * side, y0 + dy * t + ny * side))
    out_.append((x1, y1))
    return out_


def chip(x, y, r, turn, salt, corners=5):
    """An uneven many-sided chip of stone round a point."""
    return [(x + r * rnd(i, salt, 0.72, 1.12) * math.cos(turn + TAU * (i + rnd(i, salt + 3, -0.18, 0.18)) / corners),
             y + r * rnd(i, salt, 0.72, 1.12) * math.sin(turn + TAU * (i + rnd(i, salt + 3, -0.18, 0.18)) / corners)) for i in range(corners)]


# ==================================================================================================== the landings
# Each returns (its drawings, the paints). TIMES says when each comes, in sixtieths of a second, and when the last goes.

def blade_slash():
    """A blade: one crescent of light sweeps down across the body, white on its leading edge; it breaks into strands,
    slivers and dots, and the cut it made glows on the body and cools."""
    w, h, n = 88, 76, 18
    at, rx, ry, tilt = (31.0, 38.0), 36.0, 33.0, math.radians(-14)
    a0, a1 = math.radians(-112), math.radians(100)
    #        tail, head, thick, worn, cool
    life = [(0.02, 0.36, 9.0, 0.0, 0), (0.04, 0.80, 13.0, 0.0, 0), (0.06, 1.0, 14.5, 0.0, 0), (0.10, 1.0, 14.5, 0.06, 0), (0.16, 1.0, 13.6, 0.16, 0),
            (0.23, 1.0, 12.2, 0.27, 0), (0.30, 1.0, 10.8, 0.38, 0), (0.37, 1.0, 9.4, 0.48, 1), (0.43, 1.0, 8.2, 0.57, 1), (0.48, 1.0, 7.0, 0.65, 1),
            (0.52, 1.0, 6.0, 0.73, 2), (0.56, 1.0, 5.0, 0.80, 2), (0.60, 1.0, 4.2, 0.86, 3), (0.63, 1.0, 3.4, 0.92, 3)]
    # the cut: a line through the body along the blow's way, from the shoulder to the hip: (how much of it, tone, half its width)
    cut = [None, None, (1.0, 6, 1.9), (1.0, 6, 1.8), (1.0, 5, 1.6), (1.0, 5, 1.5), (1.0, 5, 1.4), (0.98, 4, 1.35), (0.96, 4, 1.3), (0.94, 4, 1.25), (0.90, 3, 1.2),
           (0.86, 3, 1.15), (0.80, 3, 1.1), (0.72, 2, 1.0), (0.62, 2, 0.95), (0.50, 1, 0.9), (0.38, 1, 0.8), (0.24, 0, 0.7)]
    sparks = [(rnd(i, 71, 1.5, 3.0), rnd(i, 72, -0.35, 1.05), int(rnd(i, 73, 0, 2.99)), rnd(i, 74, 0.0, 5.0)) for i in range(7)]
    frames = []
    for f in range(n):
        d = Ink(w, h)
        if cut[f]:
            share, tone, wide = cut[f]
            cx, cy, ang = 43.0, 39.0, math.radians(56)
            long = 27.0 * share
            edge = d.spindle(cx, cy, ang, long + 1.5, wide + 1.1, 0.5)
            core = d.spindle(cx, cy, ang, long, wide, 0.5)
            if f > 11:                                                          # it closes in pieces
                along = (d.X - cx) * math.cos(ang) + (d.Y - cy) * math.sin(ang)
                gone = _hash(np.floor(along / 4.2), 3, 77) < (f - 11) / 7.0 * 0.85
                core &= ~gone
                edge &= ~gone
            d.lay(edge, max(0, tone - 2), 1)
            d.lay(core, tone, 1)
        if f < len(life):
            tail, head, thick, worn, cool = life[f]
            grow = 0.4 * max(0, f - 3)
            m = d.crescent(at, rx + grow, ry + grow, tilt, a0, a1, tail, head, thick, peak=0.66, worn=worn, cool=cool, salt=11, strand=2.7, pieces=(4, 7))
            if f <= 4:
                d.contour(1, 0, over=m)
        # the glint that rides the crescent's end
        if f <= 3:
            ang = a0 + (a1 - a0) * min(1.0, [0.34, 0.78, 0.97, 1.0][f])
            c, s = math.cos(tilt), math.sin(tilt)
            ux, uy = (rx - 3) * math.cos(ang), (ry - 3) * math.sin(ang)
            gx, gy = at[0] + ux * c - uy * s, at[1] + ux * s + uy * c
            size = [6, 9, 11, 7][f]
            for a in (0, math.pi / 2):
                d.lay(d.spindle(gx, gy, a + 0.2, size, 1.7, 0.9), 6)
        # sparks: thrown on along the blow's end, warm, falling
        if f >= 2:
            t = f - 2
            for vx, vy, late, y0 in sparks:
                k = t - late
                if 0 <= k <= 9:
                    x = 38 - 3.2 * vx * out(k / 7.0, 1.6) * 3.4
                    y = 62 + y0 * 0.6 + vy * k * 1.1 + 0.16 * k * k - 5 * vx * 0.4
                    d.dot(x, y, 2 if k < 4 else 1, max(1, 6 - k // 2), 1)
        frames.append(d.image([STEEL, HOT]))
    return frames


def blunt_blow():
    """A club, a mace, a fist: one dark star and one white, a bent wave that jumps ahead of the blow, and dust that
    bursts out in three clumps, rolls, is eaten from the blow's side and settles; chips fly."""
    w, h, n = 92, 80, 17
    cx, cy = 42.0, 40.0
    ticks = TIMES["Trial_Blunt_Blow"][1]
    balls = []                                                                  # (which way, how far, size, how late it is eaten)
    for i in range(15):
        a = TAU * (i + rnd(i, 21, -0.30, 0.30)) / 15 + 0.1
        ahead = 0.5 + 0.5 * math.cos(a)                                         # more of it goes the way the blow went
        balls.append((a, rnd(i, 22, 0.80, 1.08) + 0.20 * ahead, (rnd(i, 23, 3.4, 5.4) if i % 3 == 1 else rnd(i, 23, 6.0, 8.6)) + 0.8 * ahead, rnd(i, 24, 0.0, 0.26)))
    for i in range(6):                                                          # and small ones between and beyond
        a = TAU * (i + rnd(i, 27, -0.35, 0.35)) / 6 + 0.5
        balls.append((a, rnd(i, 28, 1.18, 1.36), rnd(i, 29, 2.4, 3.8), rnd(i, 30, 0.1, 0.3)))
    chips = [(-2.9, 2.0, 0), (-2.2, 2.9, 1), (-1.55, 2.3, 2), (-0.95, 3.1, 0), (-0.45, 2.4, 1), (0.1, 2.9, 2), (0.75, 1.9, 0), (2.6, 1.8, 1)]
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        # the dust: out fast, then slow, growing for a moment and then eaten
        if f >= 2:
            puffs = []
            for a, far, size, late in balls:
                p = max(0.0, (t - 3.0) / 50.0)
                r = 12 + 20.5 * far * out(p * 1.2, 3.4)
                x = cx + 2 + r * math.cos(a) * 1.06
                y = cy + r * math.sin(a) * 0.88 - (4.0 if math.sin(a) < 0 else -1.5) * p
                puffs.append((x, y, size * (0.55 + 0.45 * out(p * 6, 2)) * (1 - 0.30 * p), max(0.0, (p - 0.16 - late * 0.6) / 0.74)))
            d.cloud(puffs, tones=(5, 4) if f < 4 else (4, 3) if f < 7 else (3, 2), contour=1 if f < 11 else None, frm=(cx, cy))
        if f == 0:
            d.lay(d.star(cx, cy, 8, 27, 14, 0.25, 1.3, 0.35, 31), 0)
            d.lay(d.star(cx, cy, 8, 17, 9, 0.25, 1.2, 0.3, 31), 6)
            for y0, x0, r in ((cy - 7, 3, 1.4), (cy + 1, 0, 1.9), (cy + 9, 5, 1.2)):              # it came from the left
                d.lay(d.stroke(x0, y0, cx - 18, y0 * 0.9 + cy * 0.1, 0.3, r), 5)
        elif f == 1:
            d.lay(d.star(cx, cy, 8, 36, 17, 0.25, 1.35, 0.32, 31), 1)
            d.lay(d.star(cx, cy, 8, 34, 15.5, 0.25, 1.35, 0.32, 31), 4)
            d.lay(d.star(cx, cy, 8, 28, 13.5, 0.25, 1.3, 0.32, 31), 5)
            d.lay(d.star(cx, cy, 8, 23, 11.5, 0.25, 1.25, 0.32, 31), 6)
        elif f == 2:
            whole = d.star(cx, cy, 8, 33, 17, 0.25, 1.6, 0.32, 31) & ~d.star(cx + 1, cy, 8, 13, 8, 0.25, 1.2, 0.3, 31)
            d.contour(1, 0, over=whole)
            d.lay(whole, 5)
            d.lay(whole & d.star(cx, cy, 8, 27, 14.5, 0.25, 1.4, 0.32, 31), 6)
        elif f == 3:                                                            # its points, flung off
            whole = d.star(cx, cy, 8, 35, 15, 0.25, 2.0, 0.32, 31) & ~d.disc(cx, cy, 21)
            d.lay(whole, 6)
        # the wave: a bow bent the way the blow went, ahead of the dust
        if 1 <= f <= 7:
            p = f - 1
            x = cx + [4, 9, 13, 16, 18, 19.5, 20.5][p]
            m = d.crescent((x - 13, cy), 29 + 1.2 * p, 28 + 1.5 * p, 0.0, -1.0, 1.0, 0.0, 1.0, [8.0, 7.5, 6.2, 4.8, 3.6, 2.8, 2.0][p], peak=0.5,
                           worn=[0, 0, 0, 0.14, 0.32, 0.52, 0.72][p], heat=6, cool=[0, 0, 0, 0, 1, 1, 2][p], salt=33, strand=2.2, pieces=(3, 5))
            if p < 4:
                d.contour(1, 0, over=m)
        # chips: square, thrown out on their own ways, falling
        if f >= 2:
            for a, speed, kind in chips:
                k = (t - 3) / 2.0
                x = cx + 13 * math.cos(a) + speed * math.cos(a) * k * 0.95
                y = cy + 13 * math.sin(a) + speed * math.sin(a) * k * 0.95 + 0.085 * k * k
                if k < 18 - 2 * kind:
                    size = 4 if k < 4 and kind == 0 else 3 if k < 8 and kind != 2 else 2 if k < 14 else 1
                    d.dot(x, y, size, (6, 5, 1)[kind])
        frames.append(d.image([DUST]))
    return frames


def arrow_hit():
    """An arrow: a hard four-pointed star where the point goes in, two rings seen edge on that jump back along the
    shaft, and splinters thrown back the way it came. The arrow itself is blocks, and stays (prop3.py)."""
    w, h, n = 84, 72, 15
    cx, cy = 45.0, 36.0
    ticks = TIMES["Trial_Arrow_Strike"][1]
    bits = [(math.pi + rnd(i, 41, -1.05, 1.05), rnd(i, 42, 1.3, 3.3), rnd(i, 43, 3.0, 7.0), i % 3) for i in range(12)]
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        # the rings, edge on: they run back along the shaft and open
        for start, x0 in ((2, 0.0), (7, 5.0)):
            k = t - start
            if 0 <= k <= 18:
                p = k / 18.0
                x = cx - 6 - x0 - 17 * out(p, 2)
                m = d.oval(x, cy, 3.2 + 3.4 * out(p, 2), 10 + 15 * out(p, 2.4), 2.6 - 1.4 * p)
                if p > 0.3:                                                     # broken into arcs that shrink
                    m &= np.abs(d.turn(x, cy, 0.4) * 5 % 1.0 - 0.5) < 0.5 * (1 - (p - 0.3) * 1.3)
                if p < 0.5:
                    d.contour(2, 0, over=m)
                d.lay(m, 6 if p < 0.4 else 5 if p < 0.7 else 4)
        # the splinters: short straight strokes flung back, turning as they drop
        if f >= 1:
            for a, speed, length, kind in bits:
                k = (t - 1) / 2.0
                if k > 15 - kind * 2:
                    continue
                r = 6 + speed * 7.5 * out(k / 13.0, 2.0)
                x, y = cx - 2 + r * math.cos(a), cy + r * math.sin(a) * 0.9 + 0.10 * k * k
                tilt = a + 0.16 * k * (1 if kind else -1)
                far = max(0.8, length * (1 - k / 17.0))
                m = d.stroke(x, y, x + far * math.cos(tilt), y + far * math.sin(tilt), 1.35 if k < 6 else 0.8, 0.6)
                d.lay(m, max(1, (5, 3, 2)[kind] - (1 if k > 9 else 0)))
        # the star
        if f <= 4:
            up, side, wide = [(17, 13, 3.6), (28, 22, 3.8), (24, 19, 2.8), (17, 13, 1.9), (9, 7, 1.2)][f]
            shape = np.zeros((h, w), bool)
            for ang, far, thick in ((math.pi / 2, up, wide), (0.0, side, wide), (math.pi / 4, side * 0.55, wide * 0.8), (-math.pi / 4, side * 0.55, wide * 0.8)):
                shape |= d.spindle(cx, cy, ang, far, thick, 1.0)
            shape |= d.disc(cx, cy, [5, 7, 5, 3, 1.5][f])
            if f <= 2:
                d.contour(0 if f == 0 else 2, 0, over=shape)
            d.lay(shape, 5 if f < 4 else 4)
            core = d.disc(cx, cy, [4, 5.5, 3.5, 2, 0][f])
            for ang, far in ((math.pi / 2, up * 0.8), (0.0, side * 0.8)):
                core |= d.spindle(cx, cy, ang, far, wide * 0.55, 1.0)
            d.lay(core, 6)
        # the hole it made: a small dark star with a warm edge that closes
        if 5 <= f <= 13:
            r = [4.6, 4.4, 4.2, 4.0, 3.6, 3.2, 2.6, 2.0, 1.2][f - 5]
            d.lay(d.star(cx, cy, 6, r + 1.8, r * 0.75, 0.3, 1.0, 0.25, 47), 3 if f < 9 else 2)
            d.lay(d.star(cx, cy, 6, r, r * 0.5, 0.3, 1.0, 0.25, 47), 0)
        # a few flecks of down that rock as they fall
        if f >= 3:
            for i in range(4):
                k = (t - 6) / 4.0
                x = cx - 14 - 5 * i % 13 + 2.4 * math.sin(k * 1.1 + i * 2)
                y = cy - 12 + 3 * i + k * (1.5 + 0.35 * i)
                if k < 9 - i:
                    d.lay(d.spindle(x, y, 0.5 * math.sin(k * 1.1 + i), 3.2, 1.3, 0.5), 5 if k < 5 else 4)
        frames.append(d.image([WOOD]))
    return frames


def earth_hit():
    """Earth: a boulder that has just hit: white-hot along its cracks, then in pieces, each a chip of flat facets that
    tumbles down; dust rolls out behind; the cracks it left on the body glow and dull."""
    w, h, n = 92, 80, 18
    cx, cy = 45.0, 39.0
    ticks = TIMES["Trial_Earth_Hit"][1]
    stones = [(0.0, 0.0, 9.6, 6)]
    for i in range(7):
        a = TAU * (i + rnd(i, 51, -0.16, 0.16)) / 7 - 0.35
        stones.append((13.2 * math.cos(a), 12.6 * math.sin(a), rnd(i, 52, 6.2, 8.8), 5 if i % 2 else 6))
    for i in range(6):
        a = TAU * (i + 0.5 + rnd(i, 53, -0.2, 0.2)) / 6
        stones.append((19.5 * math.cos(a), 18.0 * math.sin(a), rnd(i, 54, 3.2, 4.8), 4))
    cracks = []
    for i, (a, far, forks) in enumerate(((-2.45, 27, 1), (-1.25, 22, 0), (-0.25, 30, 1), (0.85, 24, 1), (2.15, 27, 1), (3.05, 19, 0))):
        line = zigzag(cx + 2 * math.cos(a), cy + 2 * math.sin(a), cx + far * math.cos(a), cy + far * math.sin(a) * 0.9, 5, 2.1, 60 + 7 * i)
        cracks.append((line, 1.0))
        if forks:
            p = line[2]
            b = a + (0.75 if i % 2 else -0.75)
            cracks.append((zigzag(p[0], p[1], p[0] + 11 * math.cos(b), p[1] + 11 * math.sin(b), 3, 1.4, 66 + 7 * i), 0.7))
    balls = []
    for j, (a, far, group) in enumerate(((-2.7, 1.0, ((0, 0, 8.5), (-8, -1, 6.4), (7, -2, 6.0), (0, 6, 4.6))),
                                         (-0.9, 1.05, ((0, 0, 8.8), (8, -2, 6.0), (-8, -2, 6.6), (2, 6, 4.4))),
                                         (0.75, 1.0, ((0, 0, 9.2), (8, 0, 6.6), (-9, -1, 6.0), (14, 1, 4.2))),
                                         (2.3, 1.0, ((0, 0, 8.8), (9, -1, 6.4), (-8, 0, 6.6), (-14, 1, 4.0))))):
        for i, (aside, along, r) in enumerate(group):
            balls.append((a, far, aside, along, r, 0.05 * i + 0.02 * j))
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        k = max(0.0, (t - 3) / 2.0)
        # the dust behind the stones
        if f >= 2:
            puffs = []
            for a, far, aside, along, size, late in balls:
                p = max(0.0, (t - 4) / 46.0 - late * 0.4)
                r = 12 + 21 * far * out(p * 1.2, 3.2) + along
                open_ = 0.6 + 0.6 * out(p * 1.4, 2.4)
                puffs.append((cx + r * math.cos(a) * 1.08 - aside * open_ * math.sin(a), cy + r * math.sin(a) * 0.85 + aside * open_ * math.cos(a) * 0.85 + 5 * p,
                              size * (0.6 + 0.4 * out(p * 5)) * (1 - 0.3 * p), max(0.0, (p - 0.10 - late) / 0.58)))
            d.cloud(puffs, tones=(3, 2), contour=0 if f < 8 else None, frm=(cx, cy))
        # the cracks on the body: hot, then dull, and closing from their tips
        if f >= 2:
            left = 1.0 if f < 10 else 1 - (f - 9) / 10.0
            tone = [6, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0][f - 2]
            for hot in (False, True):
                if hot and tone < 1:
                    continue
                for line, wide in cracks:
                    n_ = len(line) - 1
                    keep = left * n_
                    for i in range(n_):
                        if i >= keep:
                            break
                        a, b = line[i], line[i + 1]
                        q = min(1.0, keep - i)
                        b = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
                        r0, r1 = wide * 1.15 * (1 - 0.75 * i / n_), wide * 1.15 * (1 - 0.75 * (i + 1) / n_)
                        grow = 0.0 if hot else 0.95 if tone > 1 else 0.35
                        d.lay(d.stroke(a[0], a[1], b[0], b[1], max(0.5, r0) + grow, max(0.45, r1) + grow), tone if hot else 0, 1 if hot else 0)
        # the light between the pieces
        if f == 0:
            d.lay(d.star(cx, cy, 9, 31, 19, 0.1, 1.3, 0.3, 61), 0)
            d.lay(d.disc(cx, cy, 19.5), 6, 1)
        elif f == 1:
            d.lay(d.star(cx, cy, 9, 38, 21, 0.1, 1.4, 0.3, 61), 3, 1)
            d.lay(d.star(cx, cy, 9, 34, 19.5, 0.1, 1.3, 0.3, 61), 5, 1)
            d.lay(d.star(cx, cy, 9, 27, 17, 0.1, 1.2, 0.3, 61), 6, 1)
        elif f == 2:
            d.lay(d.star(cx, cy, 9, 27, 13, 0.1, 1.5, 0.3, 61), 5, 1)
            d.lay(d.star(cx, cy, 9, 20, 10, 0.1, 1.3, 0.3, 61), 6, 1)
        # the stones
        for i, (x0, y0, r, corners) in enumerate(stones):
            if i == 0 and f >= 2:
                continue                                                        # the middle one is what became dust
            far = math.hypot(x0, y0)
            if f <= 1:
                push, drop, size, spin = [1.0, 1.28][f], 0.0, r * [0.93, 0.95][f], 0.0
            else:
                push = 1.28 + (1.35 + 0.45 * rnd(i, 62)) * out(k / 11.0, 1.9)
                drop = 0.115 * k * k - 0.55 * k * rnd(i, 63, 0.3, 1.0)
                size = r * max(0.0, 1 - max(0.0, k - 5) / (12.0 + 5 * rnd(i, 64)))
                spin = 0.11 * k * (1 if i % 2 else -1) * rnd(i, 65, 0.6, 1.4)
            if size < 1.1:
                continue
            x, y = cx + x0 * push, cy + y0 * push + drop
            pts = chip(x, y, size, spin + i, 100 + 9 * i, corners)
            if f <= 4:
                m = d.poly(chip(x, y, size + 1.1, spin + i, 100 + 9 * i, corners))
                d.lay(m, 0)
            d.facets(pts, tones=(5, 3, 1) if f > 0 else (4, 2, 1))
        frames.append(d.image([STONE, HOT]))
    return frames


def storm_hit():
    """The storm: lightning forks down on the body, goes dark, forks another way; two blades of wind run round it;
    small arcs crackle on and off where it stood."""
    w, h, n = 88, 92, 20
    cx, cy = 44.0, 52.0
    ticks = TIMES["Trial_Storm_Hit"][1]
    strikes = {0: (zigzag(60, 3, cx, cy, 6, 6.5, 81), 2.3, 4.5), 2: (zigzag(30, 2, cx + 1, cy, 6, 7.5, 91), 2.2, 4.4), 5: (zigzag(52, 8, cx, cy, 6, 6.0, 97), 1.1, 2.7)}
    forks = {0: [(3, 22, 9, 83), (4, -17, 13, 85)], 2: [(2, -21, 14, 93), (4, 20, 9, 95)], 5: [(4, 13, 9, 99)]}
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        # the wind: two blades that chase each other round the body, and fray
        if f >= 3:
            p = (t - 6) / 42.0
            turn = -0.9 + 4.6 * out(p, 1.8)
            for side in (0, 1):
                a = turn + math.pi * side
                r = 25 + 10 * out(p, 2.2)
                worn = max(0.0, (p - 0.30) / 0.66)
                if worn < 1:
                    m = d.crescent((cx, cy), r, r * 0.84, 0.0, a - 2.15, a, 0.0, 1.0, 12.5 * (1 - 0.55 * p) * min(1.0, 0.5 + (f - 3) * 0.25), peak=0.74,
                                   worn=worn, heat=6, cool=0 if p < 0.3 else 1 if p < 0.62 else 2, salt=101 + side, strand=2.6, pieces=(3, 5))
                    if f <= 7:
                        d.contour(1, 0, over=m)
        # the ring the strike leaves, inside them
        if 3 <= f <= 6:
            d.under(d.oval(cx, cy, [10, 15, 18, 20][f - 3], [8.5, 12.5, 15, 16.5][f - 3], [3.4, 2.4, 1.7, 1.2][f - 3]), [6, 5, 4, 3][f - 3])
        # the lightning, and the dark between two strikes
        if f in strikes:
            line, core, halo = strikes[f]
            for at, sx, sy, salt in forks[f]:
                a = line[at]
                d.bolt(zigzag(a[0], a[1], a[0] + sx, a[1] + sy, 3, 3.2, salt), core * 0.55, halo * 0.55)
            d.bolt(line, core, halo, sky=True)
        if f in (0, 2):
            far, near = ((20, 8), (30, 12))[f // 2]
            d.lay(d.star(cx, cy, 7, far + 2, near + 1.5, 0.3 * f, 1.5, 0.3, 87), 1)
            d.lay(d.star(cx, cy, 7, far, near, 0.3 * f, 1.5, 0.3, 87), 4)
            d.lay(d.star(cx, cy, 7, far * 0.8, near * 0.9, 0.3 * f, 1.4, 0.3, 87), 6)
        elif f == 1:
            d.lay(d.star(cx, cy, 7, 15, 5, 0.2, 1.5, 0.3, 87), 3)
            d.lay(d.star(cx, cy, 7, 10, 3.5, 0.2, 1.4, 0.3, 87), 5)
        elif f in (3, 4):
            d.lay(d.star(cx, cy, 7, [17, 9][f - 3], [6, 3][f - 3], 0.7, 1.5, 0.3, 87), [5, 4][f - 3])
        # the crackle left on the body: there, gone, there somewhere else
        if f >= 6 and f % 2 == 0:
            k = (f - 6) // 2
            for i in range(3 if f < 12 else 2 if f < 17 else 1):
                a = rnd(i + 5 * k, 111, 0, TAU)
                r = rnd(i + 5 * k, 112, 4, 17)
                x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.9
                b, far = a + rnd(i + 5 * k, 113, 1.0, 2.1), rnd(i + 5 * k, 114, 11, 17) * (1 if f < 14 else 0.7)
                d.bolt(zigzag(x, y, x + far * math.cos(b), y + far * math.sin(b), 4, 3.4, 120 + i + 7 * k), 0.9, 1.9, tones=(6, 4, 2))
        # sparks
        if f >= 3:
            for i in range(8):
                a = TAU * (i + rnd(i, 115, -0.3, 0.3)) / 8
                k = (t - 5) / 2.0
                if k < 12 - i % 4:
                    r = 12 + 25 * rnd(i, 116, 0.7, 1.15) * out(k / 12.0, 2.2)
                    d.dot(cx + r * math.cos(a), cy + r * math.sin(a) * 0.85, 2 if k < 6 else 1, 6 if k < 5 else 4 if k < 9 else 3)
        frames.append(d.image([STORM]))
    return frames


def light_hit():
    """Light: a shaft comes down, and where it touches a flower of light opens, round petals and no spikes; the petals
    drift off, the shaft draws up again, and motes go on rising."""
    w, h, n = 88, 92, 20
    cx, cy = 44.0, 52.0
    ticks = TIMES["Trial_Light_Hit"][1]
    motes = [(rnd(i, 131, -25, 25), rnd(i, 132, -4, 20), rnd(i, 133, 0.50, 0.95), rnd(i, 134, 0, 14), i % 3) for i in range(13)]
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        # the shaft: thin, wide, then drawn up from below
        if f <= 9:
            half = [1.2, 5.5, 9.0, 8.4, 7.2, 5.8, 4.4, 3.2, 2.2, 1.2][f]
            foot = [cy, cy, cy, cy, cy - 4, cy - 12, cy - 22, cy - 32, cy - 40, cy - 46][f]
            widen = 0.75 + 0.6 * d.Y / h
            top = 1 + 26 * _hash(np.floor(d.X / 2.0), 7, 139) * np.clip(1.15 - np.abs(d.X - cx) / 22.0, 0.35, 1)     # it begins as rays, not at an edge
            for share, tone in ((1.0, 3), (0.72, 4), (0.42, 5), (0.2, 6)):
                m = (np.abs(d.X - cx) <= half * share * widen) & (d.Y <= foot + 3 * (1 - share)) & (d.Y >= top)
                if f >= 4 and share == 1.0:                                     # its edge falls into upright strokes
                    m &= noise(d.X, d.Y * 0.16 + 3 * f, 2.2, 137) > 0.22 + 0.06 * (f - 4)
                d.lay(m, tone)
            if f <= 3:
                d.contour(1, 0, over=(np.abs(d.X - cx) <= half * widen) & (d.Y <= foot) & (d.Y >= top))
        # the flower
        if f >= 1:
            p = out((t - 2) / 34.0, 2.4)
            petals = 8
            r0 = [0, 8, 14, 17][f] if f <= 3 else 17 + 19 * out((t - 6) / 40.0, 2.0)
            size = [0, 5.0, 7.6, 8.2][f] if f <= 3 else 8.2 * max(0.0, 1 - ((t - 6) / 46.0) ** 1.25)
            turn = 0.2 + 0.55 * p
            if size > 0.9:
                shape = np.zeros((h, w), bool)
                inner = np.zeros((h, w), bool)
                for i in range(petals):
                    a = turn + TAU * i / petals
                    x, y = cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 0.92
                    u = (d.X - x) * math.cos(a) + (d.Y - y) * math.sin(a)
                    v = -(d.X - x) * math.sin(a) + (d.Y - y) * math.cos(a)
                    shape |= np.hypot(u / (size * 1.15), v / (size * 0.74)) <= 1
                    inner |= np.hypot((u + size * 0.22) / (size * 0.72), v / (size * 0.42)) <= 1
                if f <= 7:
                    d.contour(1, 0, over=shape)
                d.lay(shape, 4 if f <= 8 else 3)
                d.lay(inner, 6 if f <= 5 else 5)
        if 1 <= f <= 7:
            r = [7, 11, 10.5, 9, 7, 5, 2.5][f - 1]
            d.lay(d.disc(cx, cy, r + 1.6), 5)
            d.lay(d.disc(cx, cy, r), 6)
        # a soft ring that opens once
        if 3 <= f <= 11:
            r = 15 + 24 * out((f - 3) / 9.0, 2.0)
            m = d.ring(cx, cy, r, 2.2 if f < 6 else 1.4, 0.92)
            if f >= 7:
                m &= np.abs(d.turn(cx, cy, 0.1) * 12 % 1.0 - 0.5) < 0.5 - 0.085 * (f - 6)
            d.under(m, 5 if f < 6 else 4 if f < 9 else 3)
        # the motes: up, slowly, and out one by one
        if f >= 4:
            for x0, y0, rise, late, kind in motes:
                k = t - 9 - late
                if k < 0 or k > 44:
                    continue
                x = cx + x0 + 1.8 * math.sin(k * 0.13 + x0)
                y = cy + y0 - rise * k
                tone = 6 if k < 14 else 5 if k < 26 else 4 if k < 36 else 3
                if kind == 0 and 4 < k < 30:
                    d.cross(x, y, 2 if k < 20 else 1, tone, core=6)
                else:
                    d.dot(x, y, 2 if k < 28 else 1, tone)
        frames.append(d.image([LIGHT]))
    return frames


# ==================================================================================================== what is laid over a landing
def crit():
    """A critical, laid over the blow's own landing: a dark lens and a long star of white gold across the body; then the
    star is cut in two along its length, the halves slide apart whole, a crimson line between them, and break into
    shards that spin down."""
    w, h, n = 124, 88, 19
    cx, cy, ang = 62.0, 42.0, math.radians(-27)
    ticks = TIMES["Trial_Crit"][1]
    c, s = math.cos(ang), math.sin(ang)
    shards = []
    for i in range(16):
        side = 1 if i % 2 else -1
        shards.append((rnd(i, 141, -40, 40), side, rnd(i, 142, 0.7, 1.7), rnd(i, 143, 3.6, 6.6), rnd(i, 144, 0, TAU), rnd(i, 145, 0, 4)))
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        u = (d.X - cx) * c + (d.Y - cy) * s
        v = -(d.X - cx) * s + (d.Y - cy) * c

        def star(uu, vv, grow, thin, k):
            long = np.clip(1 - np.abs(uu) / (57 * grow * k), 0, 1)
            tall = np.clip(1 - np.abs(vv) / (31 * grow * k), 0, 1)
            return (np.abs(vv) <= 9.5 * thin * k * long ** 1.35) | (np.abs(uu) <= 7.0 * thin * k * tall ** 1.3)
        # the cut between the halves
        if 3 <= f <= 15:
            i = f - 3
            long = 54 * (1.0 if f < 8 else 1 - (f - 7) / 10.0)
            wide = [2.2, 2.0, 1.8, 1.6, 1.5, 1.4, 1.3, 1.2, 1.1, 1.0, 0.9, 0.8, 0.7][i]
            d.lay(d.spindle(cx, cy, ang, long, wide, 0.5), [6, 5, 4, 3, 2, 2, 2, 1, 1, 1, 1, 0, 0][i])
        if f == 0:
            d.lay(d.spindle(cx, cy, ang, 57, 16, 0.75), 0)
            d.lay(d.spindle(cx, cy, ang, 50, 2.6, 0.8), 6)
        elif f <= 2:
            grow = (0.88, 1.0)[f - 1]
            body = star(u, v, grow, 1.0, 1.0)
            d.contour(1, 0, over=body)
            d.lay(body, 4)
            d.lay(star(u, v, grow, 1.0, 0.86), 5)
            d.lay(star(u, v, grow, 1.0, 0.70), 6)
        elif f <= 11:
            i = f - 3
            slide, part = [2.0, 5.5, 9.0, 12.0, 14.5, 16.5, 18.2, 19.6, 20.8][i], [2.2, 3.8, 5.0, 5.9, 6.7, 7.4, 8.0, 8.5, 9.0][i]
            tone, thin = [6, 6, 5, 5, 4, 4, 3, 3, 2][i], [1.0, 0.96, 0.90, 0.84, 0.78, 0.72, 0.66, 0.60, 0.54][i]
            worn = [0, 0, 0, 0, 0.22, 0.42, 0.60, 0.76, 0.90][i]
            for side in (1, -1):
                uu, vv = u - side * slide, v - side * part
                half = vv * side >= 0
                body = star(uu, vv, 1.0, thin, 1.0) & half
                if worn:                                                        # in pieces, from the points in
                    body &= noise(uu * 0.8 + 40, vv + 90 + 9 * side, 5.5, 147) + 0.25 * (1 - np.abs(uu) / 50) > worn
                d.contour(1 if tone > 2 else 0, 0, over=body)
                d.lay(body, max(1, tone - 1))
                d.lay(body & star(uu, vv, 1.0, thin, 0.76), tone)
        # the shards: slim triangles of the star, spinning down
        if f >= 4:
            for x0, side, speed, size, turn, late in shards:
                k = (t - 8 - late) / 2.0
                if k < 0:
                    continue
                along = x0 + side * 8 + (x0 / 40.0) * speed * k * 0.9
                aside = side * (6 + speed * k * 0.55)
                x = cx + along * c - aside * s
                y = cy + along * s + aside * c + 0.050 * k * k
                r = size * min(1.0, 0.6 + 0.2 * k) * max(0.0, 1 - max(0.0, k - 5) / (13 + 5 * speed))
                if r < 0.9:
                    continue
                a = turn + 0.24 * k * side
                flat = 0.30 + 0.70 * abs(math.sin(a * 1.2))                     # it turns on itself as it falls
                pts = []
                for b, far in ((0.0, 1.0), (2.35, 0.72), (-2.35, 0.72)):
                    px, py = r * far * math.cos(b), r * far * math.sin(b) * flat
                    pts.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
                tone = (6 if flat > 0.85 else 4 if flat > 0.55 else 3) - (1 if k > 11 else 0)
                m = d.poly(pts)
                if r > 3 and k < 9:
                    d.contour(1, 0, over=m)
                d.lay(m, max(2, tone))
        frames.append(d.image([GOLD]))
    return frames


def kill():
    """The blow that ends a life: everything goes the other way. Dashes close in on the body from outside and meet in
    one cold point; out of it a small wisp of light climbs, swaying, its tail behind it, and goes out above the head."""
    w, h, n = 96, 112, 22
    cx, cy = 48.0, 72.0
    ticks, ends = TIMES["Trial_Kill"][1], TIMES["Trial_Kill"][2]
    begin = ticks[6]

    def way(p):
        """Where the wisp is, 0..1 of its climb: it sways twice."""
        return cx + 9.0 * math.sin(p * 8.2) * min(1.0, p * 4) * (1 - 0.35 * p), cy - 2 - 60 * p
    frames = []
    for f in range(n):
        d = Ink(w, h)
        t = ticks[f]
        if f <= 6:                                                              # the ring comes in, faster and faster
            p = [0.0, 0.08, 0.20, 0.37, 0.58, 0.80, 0.94][f]
            for i in range(12):
                a = TAU * (i + 0.5) / 12 + 0.8 * p
                far = 33 * (1 - p) + 3
                long = [5, 7, 9.5, 11, 10.5, 8, 5][f]
                x, y = math.cos(a), math.sin(a) * 0.92
                m = d.stroke(cx + (far + long) * x, cy + (far + long) * y, cx + far * x, cy + far * y, 0.5, 1.9)
                d.contour(0, 0, over=m)
                d.lay(m, [2, 3, 4, 4, 5, 6, 6][f])
            if f <= 4:
                r = 28 * (1 - p) + 2.0
                d.under(d.oval(cx, cy, r, r * 0.92, 1.4) & (np.abs(d.turn(cx, cy, 0.8 * p) * 12 % 1.0 - 0.5) < 0.26), [2, 2, 3, 3, 4][f])
        if 5 <= f <= 9:                                                         # the point it all meets in
            r = [6.0, 9.5, 8.0, 5.0, 2.5][f - 5]
            m = d.disc(cx, cy, r) | d.spindle(cx, cy, 0.0, r * 2.2, r * 0.55, 1.0) | d.spindle(cx, cy, math.pi / 2, r * 1.8, r * 0.55, 1.0)
            d.contour(0, 0, over=m)
            d.lay(m, 5)
            d.lay(d.disc(cx, cy, r * 0.72), 6)
        if 6 <= f <= 13:                                                        # a last ripple outward, thin
            q = (f - 6) / 7.0
            r = 9 + 26 * out(q, 2)
            d.under(d.oval(cx, cy, r, r * 0.92, 1.8 - 0.9 * q) & (np.abs(d.turn(cx, cy, 0.4) * 8 % 1.0 - 0.5) < 0.46 - 0.36 * q), 4 if q < 0.4 else 3 if q < 0.8 else 2)
        if f >= 7:                                                              # the wisp
            p = (t - begin) / float(ends - begin)
            at = out(p, 1.35)
            big = min(1.0, p * 5) * (1 - max(0.0, p - 0.62) / 0.38 * 0.85)
            x, y = way(at)
            tail = []
            for i in range(1, 13):                                              # where it was: thinner the older
                q = at - 0.034 * i
                if q > 0:
                    px, py = way(q)
                    tail.append((px, py, 4.2 * big * (1 - i / 13.0) ** 1.15))
            body = d.disc(x, y, 5.4 * big) | d.spindle(x, y - 2.0 * big, math.pi / 2 + 0.5 * math.cos(at * 8.2), 9.5 * big, 4.2 * big, 0.9)
            last = (x, y, 4.6 * big)
            for q in tail:
                body |= d.stroke(last[0], last[1], q[0], q[1], max(0.4, last[2]), max(0.35, q[2]))
                last = q
            d.contour(1, 0, over=body)
            d.lay(body, 4 if p < 0.7 else 3)
            d.lay(d.disc(x - 0.3, y + 0.2, 4.0 * big), 5)
            d.lay(d.disc(x - 0.3, y + 0.6, 2.5 * big), 6)
            for i in range(8):                                                  # sparks it lets fall
                k = t - begin - 4 - 4 * i
                if 0 <= k <= 22:
                    px, py = way(out((begin + 4 + 4 * i - begin) / float(ends - begin), 1.35))
                    d.dot(px + rnd(i, 151, -5, 5) + 0.12 * k * (1 if i % 2 else -1), py + 5 + 0.28 * k, 2 if k < 10 else 1, 6 if k < 7 else 5 if k < 14 else 3)
        frames.append(d.image([SOUL]))
    return frames


def swish():
    """A miss: nothing is hit. Three ribbons of air go by the body and on, thin, one over another, and are gone in a
    third of a second."""
    w, h, n = 116, 64, 10
    frames = []
    #        centre, radii, start and end angle, thickness, when it begins
    ribbons = [((52, 74), 66, 56, -2.62, -0.62, 6.0, 0.0), ((56, 80), 58, 48, -2.55, -0.72, 4.4, 0.8), ((50, 66), 72, 58, -2.42, -0.70, 3.2, 1.5)]
    for f in range(n):
        d = Ink(w, h)
        for i, (at, rx, ry, a0, a1, thick, late) in enumerate(ribbons):
            k = f - late
            if k < 0:
                continue
            head = min(1.0, 0.30 + 0.34 * k)
            tail = max(0.0, 0.17 * (k - 0.8))
            if tail >= 0.98:
                continue
            worn = max(0.0, (k - 2.6) / 6.0)
            m = d.crescent(at, rx, ry, 0.0, a0, a1, tail, max(head, tail + 0.05), thick, peak=0.72, worn=worn, heat=6, cool=0 if k < 4 else 1,
                           salt=161 + i, strand=1.6, pieces=(3, 6))
            if k < 4:
                d.contour(0, 0, over=m)
        for i in range(6):                                                      # a little dust it drew along
            k = f - 2 - i % 3
            if 0 <= k <= 6:
                x = 66 + 6 * i + 6.5 * k * (1 - 0.04 * k)
                y = 40 - 5 * (i % 4) + 0.5 * k
                d.dot(x, y, 2 if k < 3 else 1, 5 if k < 3 else 3)
        frames.append(d.image([AIR]))
    return frames


def guard_round(paint=STEEL):
    """A guard answers round: eight rounded plates of light open in a ring before the body, give a little, hold while a
    ripple crosses them, and close. Nothing flies off."""
    w, h, n = 88, 88, 20
    cx, cy = 44.0, 44.0
    #          the ring's radius, how thick, how much of each plate, tone
    life = [(9, 7.0, 0.90, 6), (20, 9.5, 0.86, 6), (30, 9.5, 0.84, 6), (33.5, 9.0, 0.82, 6), (32.0, 8.6, 0.82, 5), (30.5, 8.4, 0.82, 5), (31.2, 8.2, 0.82, 5),
            (31.6, 8.0, 0.82, 4), (31.4, 7.8, 0.82, 4), (31.4, 7.6, 0.81, 4), (31.4, 7.4, 0.80, 4), (31.3, 7.2, 0.79, 4), (31.0, 6.8, 0.76, 4), (30.5, 6.4, 0.70, 4),
            (29.8, 5.9, 0.60, 3), (28.8, 5.3, 0.48, 3), (27.4, 4.7, 0.35, 3), (25.6, 4.0, 0.22, 3), (23.4, 3.2, 0.10, 2), (21.0, 2.4, 0.0, 2)]
    frames = []
    for f in range(n):
        d = Ink(w, h)
        r, thick, share, tone = life[f]
        turn = 0.392 + 0.012 * f
        rr = np.hypot(d.X - cx, d.Y - cy)
        aa = d.turn(cx, cy, turn) * 8
        mid = r - thick / 2
        arc = (np.abs(aa % 1.0 - 0.5) - share / 2) * TAU * mid / 8                  # px past the plate's straight part
        end = np.clip(arc + thick / 2, 0, None)
        dist = np.hypot(end, rr - mid)                                          # round ends: a plate is a bent pill
        plates = dist <= thick / 2
        d.contour(1 if tone > 3 else 0, 0, over=plates)
        d.lay(plates, max(1, tone - 2))
        d.lay(plates & (rr > mid - thick * 0.18), max(2, tone - 1))
        d.lay(plates & (rr > mid + thick * 0.12) & (dist <= thick / 2 - 0.8), tone)
        if f == 0:
            d.lay(d.disc(cx, cy, 6), 6)
        # the ripple the blow sends across, from the middle out, once
        if 2 <= f <= 8:
            q = [6, 11, 15.5, 19, 21.5, 23.2, 24.2][f - 2]
            d.lay(d.ring(cx, cy, q, [3.4, 3.0, 2.5, 2.0, 1.6, 1.2, 1.0][f - 2]), [6, 6, 5, 5, 4, 3, 3][f - 2])
        if 1 <= f <= 6:
            r0 = [4.5, 6.0, 5.0, 3.8, 2.6, 1.4][f - 1]
            d.lay(d.disc(cx, cy, r0), 6 if f < 5 else 5)
        # a light that runs round the ring while it holds
        if 5 <= f <= 15:
            a = (f - 5) / 10.0 * TAU * 0.9 - 1.9
            m = plates & (np.abs(((np.arctan2(d.Y - cy, d.X - cx) - a + math.pi) % TAU) - math.pi) < 0.34) & (rr > mid - thick * 0.05)
            d.lay(m, 6)
        frames.append(d.image([paint]))
    return frames


# name -> who draws it, the sixtieth of a second each drawing comes at, when the last one goes, and where in the frame
# the effect's own middle is (it is hung with that point on the body, so what flies ahead of a blow is ahead of it)
TIMES = {
    "Trial_Blade_Slash": (blade_slash, [0, 2, 4, 6, 8, 10, 12, 14, 17, 20, 23, 26, 29, 33, 37, 41, 45, 49], 53, (44, 38)),
    "Trial_Blunt_Blow": (blunt_blow, [0, 2, 4, 6, 8, 11, 14, 17, 20, 23, 26, 29, 33, 37, 41, 45, 49], 53, (43, 40)),
    "Trial_Arrow_Strike": (arrow_hit, [0, 2, 4, 6, 8, 10, 13, 16, 19, 22, 26, 30, 34, 38, 42], 46, (45, 36)),
    "Trial_Earth_Hit": (earth_hit, [0, 2, 4, 6, 8, 11, 14, 17, 20, 23, 26, 30, 34, 38, 42, 46, 50, 54], 58, (45, 39)),
    "Trial_Storm_Hit": (storm_hit, [0, 2, 4, 6, 8, 10, 13, 16, 19, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49, 52], 55, (44, 52)),
    "Trial_Light_Hit": (light_hit, [0, 2, 4, 6, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38, 42, 46, 50, 54, 58], 62, (44, 52)),
    "Trial_Crit": (crit, [0, 2, 4, 6, 8, 10, 12, 14, 17, 20, 23, 26, 29, 32, 36, 40, 44, 48, 52], 56, (62, 42)),
    "Trial_Kill": (kill, [0, 3, 6, 9, 12, 14, 16, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 58, 62], 66, (48, 72)),
    "Trial_Swish": (swish, [0, 2, 4, 6, 8, 10, 12, 14, 16, 18], 21, (58, 32)),
    "Trial_Guard_Round": (guard_round, [0, 2, 4, 6, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38, 41, 44, 47, 50, 53], 56, (44, 44)),
}
