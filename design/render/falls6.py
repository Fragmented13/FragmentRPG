"""How the great ones fall, what makes them angry, and a land's farewell (Dec 24, 2026, second round): the pieces of rpg/moments.json that belong to one
boss each. A fall has one strong idea, and it is the boss's own: what it did all fight comes back on it. moments6.py takes them in (its PLAYS), looks at them
and writes them into the pack:

    python3 moments6.py look Belly_Bursts[,...] [out.png] [frames]        python3 moments6.py export Belly_Bursts

A piece stands at the body's feet, its +Z to the eye. Its frames are the body's own time: when the scene slows time, both are slowed (stage: PieceCue, Board).
"""
import math

import numpy as np

import blocky as B
import blows6 as W
import moments6 as M
from blocky import Node, Shape, q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403
from blows6 import branches, drawn_in, hole, spread, splash
from moments6 import BRASS, CRIMSON, IVORY, MOSS_, dusted, q_rot_, rooted, shaken, thrown
from scenes6 import glowing, slit


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def rigid(r, name, parts, way, like=None):
    """A thing of several blocks that goes one way as a whole: parts (size, painter, place in it, turn in it[, glows]); way(frame) -> (place, turn, size) or None."""
    for k, part in enumerate(parts):
        size, paint, off, rot = part[:4]

        def goes(f, off=np.array(off, float), rot=rot):
            g = way(f)
            if g is None:
                return None
            return np.array(g[0], float) + np.array(q_rot_(g[1], off * g[2])), q_mul(g[1], rot), g[2]
        r.block("%s_%d" % (name, k + 1), size, paint, goes, like="%s_%d" % (like, k + 1) if like else None, glow=len(part) > 4 and part[4])


def sticks(at, to, t0, takes, high, turns, tilt, seed, ends, axis="x"):
    """Thrown up out of something, over and over, and down, point first, into the ground, where it stands and shivers. to: (x, z, how deep its middle is over the ground)."""
    a, b = np.array(at, float), np.array((to[0], to[2], to[1]), float)

    def way(f):
        g = f - t0
        if g < 0 or f > ends:
            return None
        u = min(1.0, g / float(takes))
        p = a + (b - a) * u + np.array((0, 4 * high * u * (1 - u), 0))
        q = q_mul(tilt, q_axis(axis, 360 * turns * (1 - u)))
        if u >= 1:
            h = g - takes
            q = q_mul(q_axis("z", 9 * math.exp(-h / 7.0) * math.sin(1.1 * h)), q)
        s = min(1.0, 0.4 + g / 6.0)
        sink = 60 * ease(ends - 16, ends, f)
        return p - np.array((0, sink, 0)), q, s
    return way


# ------------------------------------------------------------------------------------------------ the Brute: everything he ate comes out again
SICK = tones("#1c1420", "#3a3638", "#5c6248", "#86925a", "#b2be78", "#dfe4a8", "#ffffff")
LIT = tones("#1a3a10", "#3f7a1c", "#86c02c", "#d2ee4c", "#f6ffa0", "#ffffe0", "#ffffff")


def belly_bursts(name="Belly_Bursts", bursts=46, seed=3001):
    """His belly swells once more, and again, and light stands in its seams; it bursts, and all he ever swallowed comes out: blades that fly up and stand in the ground
    round him, a helmet, a boot, bones, and small things of the Void that run for their lives."""
    r = Rig(name, 200, ground=True, seed=seed)
    ends = 188
    mid = np.array((0.0, 72.0, 30.0))

    def big(f):
        return 1.22 * (0.46 + 0.20 * out(clamp((f - 2) / 9.0), 2) + 0.20 * out(clamp((f - 17) / 9.0), 2) + 0.30 * out(clamp((f - 31) / 9.0), 2) + 0.035 * math.sin(1.7 * f) * ease(24, 40, f))
    blobs = [((46, 42, 34), (0, 0, 0), 0), ((32, 30, 28), (-21, -4, 5), 14), ((32, 30, 28), (21, -6, 5), -12), ((36, 26, 26), (3, -21, 7), 4), ((28, 22, 24), (-2, 20, 4), -6)]
    for i, (size, off, tilt) in enumerate(blobs):
        def way(f, off=np.array(off, float), tilt=tilt):
            if f >= bursts:
                return None
            s = big(f)
            crack = 5.0 * ease(26, bursts, f)
            return mid + off * s * (1 + 0.02 * crack) + np.array((0, 0, 10 * s)), q_axis("z", tilt + shaken(f, ((3, 0.8), (17, 1.2), (31, 1.8)), 2.0)), s
        r.block("Skin%d" % (i + 1), size, chunk(SICK, seed + i, 0.02 - 0.04 * (i == 3), 0.05, 0.10, 0.18, LIT, 0.05), way)
    r.block("Light1", (50, 24, 30), ember(LIT, seed, 0.92, 0.30), lambda f: None if f < 20 or f >= bursts else (mid + np.array((0, 2, 12 * big(f))), q_axis("z", 18), big(f) * (0.84 + 0.36 * ease(26, bursts, f))), glow=True)
    r.block("Light2", (24, 48, 30), ember(LIT, seed + 1, 0.92, 0.30), lambda f: None if f < 20 or f >= bursts else (mid + np.array((2, -2, 12 * big(f))), q_axis("z", -14), big(f) * (0.84 + 0.36 * ease(28, bursts, f))), glow=True)
    pics, times = [], [28, 34, 40, bursts, bursts + 2, bursts + 5, bursts + 9, bursts + 14, bursts + 20]
    for i, t in enumerate(times):
        a = Art(4.6, 4.2, 30)
        if t < bursts:                                                           # light breaks out through the seams
            n = 5 + 3 * i
            for k in range(n):
                b = TAU * k / n + rnd(k, seed + i, -0.25, 0.25)
                far = (0.75 + 0.36 * i) * rnd(k, seed + 7 + i, 0.6, 1.1)
                a.under(a.stroke(0.30 * math.cos(b), 0.30 * math.sin(b), far * math.cos(b), far * math.sin(b), 0.020, 0.030 + 0.022 * i), 0.62 + 0.08 * (k % 3), LIT)
            a.rim(MOSS, 0.22, 1)
        else:
            q = (t - bursts) / 26.0
            splash(a, clamp(0.12 + 1.1 * q), MOSS, 21, 1.55, 12)
            if q < 0.42:
                a.cut_star(0, 0, 13, 1.95 * (0.6 + 0.6 * out(q / 0.42, 2)), 0.62 * (1 - 1.5 * q), LIT, 0.98, 1.0, 0.2, 1.4, 0.35, 8)
        pics.append(a)
    r.draw(pics, times, bursts + 27, name="Burst", at=(0, -0.10), front=44, dense=30, tilt=8, most=5)
    r.breaks = bursts + 27
    pool, ptimes = [], [bursts + 4, bursts + 9, bursts + 16, bursts + 30]
    for i, t in enumerate(ptimes):
        a = Art(3.9, 3.9, 28)
        k = (0.45, 0.75, 0.95, 1.0)[i]
        ang, d = np.arctan2(a.Y, a.X), np.hypot(a.X, a.Y * 1.05)
        edge = 1.36 * k * (1 + 0.16 * np.sin(5 * ang + 0.6) + 0.11 * np.sin(9 * ang + 2.0) + 0.05 * np.sin(17 * ang))
        a.lay(d < edge, np.clip(0.30 + 0.20 * (d / edge) ** 3 + 0.16 * (noise(a.px * 1.0, a.py * 1.0, 6.0, seed + 5) - 0.5), 0.16, 0.6), MOSS, 9)
        a.lay((d < edge * 0.86) & (np.sin(3.1 * a.X + 2 * a.Y) + np.sin(2.3 * a.Y - 1.4) > 1.32), 0.60, MOSS)
        for m in range(9):
            b_ = TAU * m / 9 + 0.5
            a.dot(1.74 * k * math.cos(b_ + 0.2 * m), 1.74 * k * math.sin(b_ + 0.2 * m), 2 + m % 2, 0.46, MOSS)
        a.rim(MOSS, 0.0, 2)
        pool.append(a)
    r.draw(pool, ptimes, ends, name="Pool", flat=True, dense=28, y=0.8, glow=False)
    blade = [((9, 50, 3), chunk(STEEL, seed + 20, 0.10, 0.03, 0.12, 0.22), (0, 0, 0), QI), ((24, 5, 7), chunk(BRASS, seed + 21, 0.04), (0, 27, 0), QI), ((5, 15, 5), chunk(WOOD, seed + 22, 0.0), (0, 37, 0), QI)]
    for i, (x, z, high, tilt, turns) in enumerate(((-96, 34, 118, 13, 1.5), (84, 58, 142, -16, 1.0), (-52, 92, 96, -9, 1.0), (112, -6, 104, 12, 1.5))):
        rigid(r, "Blade%d" % (i + 1), blade, sticks(mid + np.array((0, 0, 14)), (x, z, 17), bursts + 1 + i, 34 + 4 * i, high, turns, q_mul(q_axis("z", tilt), q_axis("y", 35 * i - 20)), seed + 23 + i, ends), like="Blade1" if i else None)
    out_ = ((-1, 0.4), (1, 0.7), (0.4, -0.6), (-0.5, 1.1))
    for i, (what, size, paint) in enumerate((("Helm", (22, 20, 24), chunk(IRON, seed + 30, 0.04, cut=2)), ("Boot", (12, 22, 14), chunk(WOOD, seed + 31, -0.04, cut=1)), ("Bone1", (7, 30, 7), chunk(BONE, seed + 32, 0.06)), ("Bone2", (7, 30, 7), None))):
        d = out_[i]
        r.block(what, size, paint or chunk(BONE, seed + 32, 0.06), thrown(mid + np.array((0, 4, 12)), (3.0 * d[0], 6.2 - 0.6 * i, 2.2 * d[1]), seed + 33 + i, bursts + 1 + i, ends - bursts - 6, spin=(7, 13), grow=(0.5, 1.0, 4), shrink=12, half=6.0), like="Bone1" if what == "Bone2" else None)
    small = [((17, 13, 18), chunk(OBSID, seed + 40, 0.06, 0.05, 0.10, 0.24, VOID, 0.0), (0, 0, 0), QI), ((9, 8, 4), ember(VOID, seed + 41, 0.98, 0.20), (0, 1, 9), QI, True), ((4, 11, 4), chunk(OBSID, seed + 42, 0.12), (-6, 9, -2), q_axis("z", 18)), ((4, 11, 4), chunk(OBSID, seed + 42, 0.12), (6, 9, -2), q_axis("z", -18))]
    for i, deg in enumerate((8, 172, 222, 318, 268)):
        b, t0 = math.radians(deg), bursts + 1 + 2 * i
        way_ = np.array((math.cos(b), 0, math.sin(b)))

        def flees(f, i=i, t0=t0, way_=way_):
            g = f - t0
            gone = 104 + 3 * i
            if g < 0 or g > gone:
                return None
            if g < 20:                                                           # out of the belly, head over heels
                u = g / 20.0
                p = mid * (1 - u) + way_ * 50 * u + np.array((0, 7 * u + 4 * 42 * u * (1 - u), 0))
                q = q_mul(q_axis("y", math.degrees(math.atan2(way_[0], way_[2]))), q_axis("x", 360 * (1 - u)))
                return p, q, 0.5 + 0.5 * min(1.0, g / 6.0)
            h = g - 20
            hop, k = divmod(h, 12.0)
            far = 50 + (3 if h < 12 else 0) + 23.0 * (h / 12.0) * min(1.0, h / 14.0)
            y = 7 + 13 * math.sin(math.pi * k / 12.0)
            back = 150 * bump(1, 11, h)                                          # it looks back once at what is left of him
            q = q_mul(q_axis("y", math.degrees(math.atan2(way_[0], way_[2])) + back), q_axis("x", -14 * math.cos(math.pi * k / 12.0)))
            return way_ * far + np.array((0, y, 0)), q, max(0.03, 1 - ease(gone - 12, gone, g))
        rigid(r, "Thing%d" % (i + 1), small, flees, like="Thing1" if i else None)
    W.drops(r, 7, tuple(mid + np.array((0, 0, 18))), seed + 60, MOSS, bursts, life=38, floor=0.0)
    return r


# ------------------------------------------------------------------------------------------------ the Chieftain: his crown rolls to the band
def crown_of_tusks(seed=1):
    """The parts of a chieftain's crown: a hoop of beaten brass, five tusks that stand up from it, red stones between them. Its own axis is y."""
    R, parts = 21.0, []
    for i in range(8):
        q = q_axis("y", 45 * i)
        parts.append(((19, 12, 6), chunk(BRASS, seed + i % 2, 0.02 + 0.04 * (i % 2), 0.04, 0.10, 0.20), tuple(q_rot_(q, (0, 0, R))), q))
    for i in range(5):
        q = q_axis("y", 72 * i)
        lean_ = q_mul(q, q_axis("x", 9))
        parts.append(((9, 25, 8), chunk(IVORY, seed + 3, 0.04), tuple(np.array(q_rot_(q, (0, 16, R + 2)))), lean_))
        parts.append(((5, 12, 5), chunk(IVORY, seed + 4, 0.14), tuple(np.array(q_rot_(q, (0, 33, R + 4.6)))), q_mul(q, q_axis("x", 14))))
    for i in range(3):
        q = q_axis("y", 72 * i + 36)
        parts.append(((8, 8, 5), ember(CRIMSON, seed + 5, 0.84, 0.30), tuple(q_rot_(q, (0, 1, R + 3))), q_mul(q, q_axis("z", 45)), True))
    return parts


def crown_rolls(name="Crown_Rolls", off=34, seed=3101):
    """The crown is struck from his head. It turns over in the air, comes down on its rim and rolls, on its own, out of the dust to the band's feet; there it goes round
    itself like a coin, faster and lower, and lies still."""
    r = Rig(name, 214, ground=True, seed=seed)
    ends, rim = 206, 25.0
    lands, rolls_, spins = off + 28, off + 40, off + 84
    lies = spins + 44
    path = [np.array((44.0, 54.0)), np.array((104.0, 58.0)), np.array((98.0, 118.0)), np.array((14.0, 102.0))]             # over the grass: x, z (the lens sees two blocks before his feet)

    def along(u):
        a, b, c, d = path
        p = (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d
        v = 3 * (1 - u) ** 2 * (b - a) + 6 * (1 - u) * u * (c - b) + 3 * u * u * (d - c)
        return p, math.degrees(math.atan2(v[0], v[1]))
    far = [0.0]
    for i in range(1, 101):
        far.append(far[-1] + float(np.hypot(*(along(i / 100.0)[0] - along((i - 1) / 100.0)[0]))))

    def stands(h, tilt, roll):
        """On its rim, on its way toward h; tilt: 90 upright, 0 lying on its hoop, tusks up."""
        return q_mul(q_axis("y", h), q_mul(q_axis("z", tilt), q_axis("y", roll)))
    p0, h0 = along(0.0)

    def way(f):
        if f < off or f > ends:
            return None
        sink = 46 * ease(ends - 14, ends, f)
        if f < lands:                                                            # struck off: up, over and down
            u = (f - off) / float(lands - off)
            a, b = np.array((0.0, 126.0, 14.0)), np.array((p0[0], rim, p0[1]))
            p = a + (b - a) * u + np.array((0, 4 * 62 * u * (1 - u), 0))
            q = q_mul(stands(h0, 90, 0), q_mul(q_axis("x", 330 * (1 - u)), q_axis("y", 300 * (1 - u))))
            return p, q, min(1.0, 0.5 + (f - off) / 8.0)
        if f < rolls_:                                                           # one jump
            u = (f - lands) / float(rolls_ - lands)
            return np.array((p0[0], rim + 4 * 13 * u * (1 - u), p0[1])), stands(h0, 90 - 10 * math.sin(math.pi * u), -60 * u), 1.0
        if f < spins:
            u = (f - rolls_) / float(spins - rolls_)
            u = u * (1.45 - 0.45 * u)
            p, h = along(u)
            gone = float(np.interp(u, np.linspace(0, 1, 101), far))
            return np.array((p[0], rim, p[1])), stands(h, 90 - 9 * math.sin(2.2 * math.pi * u) - 14 * ease(0.6, 1.0, u), -60 - math.degrees(gone / rim)), 1.0
        p, h = along(1.0)
        g = (f - spins) / float(lies - spins)
        if g < 1:                                                                # round itself, lower and faster
            tilt = 76 * (1 - g) ** 0.72
            turn = 620 * g ** 1.7
            wob = math.radians(h + turn)
            y = 6 + (rim - 6) * math.sin(math.radians(tilt))
            return np.array((p[0] + 7 * math.sin(wob) * (1 - g), y, p[1] + 7 * math.cos(wob) * (1 - g))), stands(h + turn, tilt, -60 - math.degrees(far[-1] / rim) - 0.86 * turn), 1.0
        return np.array((p[0], 6.0 - sink, p[1])), stands(h + 620, 0, -60 - math.degrees(far[-1] / rim) - 0.86 * 620), 1.0
    rigid(r, "Crown", crown_of_tusks(seed), way)
    star = []
    for t in range(4):                                                           # where the blow took it off, and a glint when it lies
        a = Art(1.6, 1.6, 36)
        q = t / 3.0
        a.cut_star(0, 0, 4 + 4 * (t == 1), 0.34 + 0.42 * out(q, 1.5), 0.075 * (1 - 0.7 * q), LIGHT, 0.98 - 0.2 * q, 1.0 - 0.5 * q, 0.78, 1.3, 0.2, 5, rim=1)
        star.append(a)
    for i, (t0, at) in enumerate(((off - 2, (0, 128, 22)), (lies + 4, (path[3][0] + 14, 30, path[3][1] + 16)))):
        r.sprite("Glint%d" % (i + 1), star, lambda f, t0=t0, at=at: None if f < t0 or f >= t0 + 12 else (np.array(at, float), 24.0 * (f - t0) / 12, 1.5 if t0 < lands else 0.5), lambda f, t0=t0: min(3, (f - t0) // 3), like="Glint1" if i else None, glow=True, dense=36)
    dusted(r, [(p0[0] - 8, 6, p0[1]), (p0[0] + 10, 6, p0[1] + 4), (p0[0], 6, p0[1] + 12)], [lands, lands + 1, lands + 2], seed + 9, SMOKE, 0.42, (0.5, 0.8), 1.2, name="Puff")
    dusted(r, [(74 * math.cos(b), 9, 62 * math.sin(b)) for b in (0.1, 1.0, 2.1, 3.0, 3.9, 5.2)], [77, 79, 78, 80, 77, 79], seed + 12, SMOKE, 0.66, (0.8, 1.2), 2.4, name="Fall")
    return r


# ------------------------------------------------------------------------------------------------ Hedera: her own flower closes over her
DRY = tones("#181216", "#352a28", "#574739", "#80694e", "#ab9570", "#d6c69c", "#f6eed4")
ROSE = tones("#3a0828", "#7a1448", "#c02c6a", "#ee5c92", "#ff9cbc", "#ffdcea", "#ffffff")
DEAD = tones("#1e1216", "#40252a", "#694040", "#94665a", "#bd937a", "#dfc4a4", "#fbf0dc")


def withered(seed=1):
    """The same root when the life has gone out of it: grey, furrowed, its edges pale."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        s = seed * 3 + hash_of(side)
        t = {"top": 0.62, "front": 0.46, "left": 0.52, "right": 0.28, "back": 0.30, "bottom": 0.16}[side]
        t = t + 0.30 * (noise(j * 1.0, i * 0.18, 2.0, s) - 0.5) - 0.20 * (np.sin(1.7 * j + 1.3 * np.sin(0.19 * i + s)) > 0.55) + 0.12 * ((j < 1) | (j >= w - 1))
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(DRY, np.clip(t, 0.02, 0.9), 12))
        img[..., 3] = 255
        return img
    return paint


def rose_closes(name="Rose_Closes", shut=44, seed=3201):
    """The bud of roots she came out of comes up round her once more, and shuts over her. For a breath it stands there, green and red. Then it withers from its tips
    down, its petals go brown and drop, it sags and falls to dust; and in its middle, where she stood, one small rose is left."""
    r = Rig(name, 226, ground=True, seed=seed)
    n, ends = 6, 168
    parts = ((36, 62), (33, 60), (20, 46))

    def dry_at(i, k):
        return 74 + (2 - k) * 13 + (i * 5) % 7

    for i in range(n):
        b = TAU * (i + 0.5) / n
        out_, own = q_axis("y", 90 - math.degrees(b)), rnd(i, seed, -5, 5)

        def bends(f, k, i=i, own=own):
            closed = ((13, -17, -50), (17, -15, -56))[i % 2][k] + own
            wide = ((60, 88, 122), (68, 96, 128))[i % 2][k] + own
            late = 8 + 2 * (2 - k) + (i * 3) % 5
            p = clamp((f - late) / 26.0) ** 1.7
            hit = shaken(f, ((shut, 1.4),), 2.6)
            sag = (10 + 16 * k) * ease(92 + 5 * (i % 3), 150, f) * (1 if i % 2 else -0.7)
            return wide + (closed - wide) * p + hit + sag

        def at(f, k, b=b, out_=out_, i=i):
            grown = out(clamp((f + 2) / 15.0), 2) * (1 - 0.10 * ease(80, 140, f))
            falls = ease(134 + 3 * (i % 4), ends, f)
            p = np.array((42 * math.cos(b), -8.0 - 58 * falls, 42 * math.sin(b)))
            for m in range(k + 1):
                q = q_mul(out_, q_axis("x", bends(f, m)))
                long_ = parts[m][1] * 0.90 * grown
                if m == k:
                    return p + np.array(q_rot_(q, (0, long_ / 2, 0))), q, grown
                p = p + np.array(q_rot_(q, (0, long_, 0)))
        for k, (w, l) in enumerate(parts):
            live = lambda f, k=k, at=at, t=dry_at(i, k): None if f >= t else (lambda g: (g[0], g[1], (1.0, max(0.05, g[2]), 1.0)))(at(f, k))
            dead = lambda f, k=k, at=at, t=dry_at(i, k): None if f < t or f >= ends else (lambda g: (g[0], g[1], (0.92 - 0.16 * ease(100, 160, f), max(0.05, g[2]), 0.92 - 0.16 * ease(100, 160, f))))(at(f, k))
            r.block("Root%d_%d" % (i + 1, k + 1), (w, l, w), rooted(seed + 3 * k + i % 2), live, like="Root%d_%d" % (i % 2 + 1, k + 1) if i > 1 else None)
            r.block("Dry%d_%d" % (i + 1, k + 1), (w, l, w), withered(seed + 40 + 3 * k + i % 2), dead, like="Dry%d_%d" % (i % 2 + 1, k + 1) if i > 1 else None)
    for i in range(6):                                                           # its petals: red at the tip of the bud, then brown, and down
        b = TAU * i / 6 + 0.2
        drop = 88 + 6 * ((i * 5) % 6)
        for dead in (0, 1):
            def way(f, i=i, b=b, drop=drop, dead=dead):
                if (f < shut - 4) or (f >= drop - 8) != bool(dead) or f > drop + 62:
                    return None
                s = out(clamp((f - shut + 4) / 12.0), 2)
                y = 134 + 5 * (i % 2)
                lean_ = 30 - 12 * (i % 2) + 6 * ease(shut, drop, f)
                if f < drop:
                    return np.array((19 * math.cos(b), y, 19 * math.sin(b))), q_mul(q_axis("y", 90 - math.degrees(b)), q_axis("x", lean_)), s
                g = f - drop
                x = 19 + 0.62 * g
                return np.array((x * math.cos(b) + 8 * math.sin(0.13 * g + i), max(2.0, y - 0.9 * g - 0.028 * g * g), x * math.sin(b) + 8 * math.cos(0.11 * g + i))), q_mul(q_axis("y", 90 - math.degrees(b) + 4 * g), q_axis("x", lean_ + 40 * math.sin(0.12 * g))), max(0.03, 0.9 * (1 - ease(48, 62, g)))
            r.block("%s%d" % ("Brown" if dead else "Petal", i + 1), (19, 24, 4), chunk(DEAD if dead else ROSE, seed + 14, 0.10 if not dead else -0.02), way, like=("Brown1" if dead else "Petal1") if i else None)
    bloom = 150
    stem = [((5, 34, 5), chunk(LEAF, seed + 50, 0.0), (0, 17, 0), QI), ((16, 3, 9), chunk(LEAF, seed + 51, 0.10), (9, 14, 0), q_axis("z", 24)), ((13, 13, 13), chunk(ROSE, seed + 52, 0.12), (0, 39, 0), q_axis("y", 45))]
    for i in range(4):
        q = q_axis("y", 90 * i + 20)
        stem.append(((14, 13, 4), chunk(ROSE, seed + 53, 0.02), tuple(q_rot_(q, (0, 40, 9))), q_mul(q, q_axis("x", 24))))
    rigid(r, "Rose", stem, lambda f: None if f < bloom or f > 222 else (np.array((0, -44 * (1 - out(clamp((f - bloom) / 20.0), 2.2)) - 50 * ease(212, 222, f), 8)), q_axis("z", 5 * math.sin(0.09 * f)), 1.0))
    times = [0, 7, 16, 28, shut, shut + 6, 96, 124]
    cr, pics = branches(9, seed + 16, 1.1, 1.8, 1.0, 7, 0.16, 0.075, 0.55), []
    for i, t in enumerate(times):
        a = Art(3.9, 3.9, 28)
        glowing(a, cr, 0.3 + 0.7 * min(1.0, t / 40.0), (0.40, 0.5, 0.6, 0.7, 0.9, 0.6, 0.25, 0.1)[i], W.SOIL, LEAF, 1.0)
        pics.append(a)
    r.draw(pics, times, 176, name="Cracks", flat=True, dense=28, y=1.0)
    r.breaks = 176
    dusted(r, [(58 * math.cos(TAU * i / 4 + 0.6), 14, 58 * math.sin(TAU * i / 4 + 0.6)) for i in range(4)], [142, 148, 145, 151], seed + 60, tones("#2a1e20", "#574739", "#80694e", "#ab9570", "#d6c69c", "#f6eed4", "#ffffff"), 0.60, (0.8, 1.1), 1.4)
    return r


# ------------------------------------------------------------------------------------------------ the Firesteel Golem: the fire that made it goes out
def fire_goes_out(name="Fire_Goes_Out", bursts=40, seed=3301):
    """The plates that once flew home on it tremble; steam blows out between them, their edges go white; and they burst off it, one ring of iron after another. What is left
    of it is its heart: it falls out of its chest, rolls, beats twice, slower, once more, and is a black stone with a thread of smoke."""
    r = Rig(name, 212, ground=True, seed=seed)
    ends = 200
    kinds = ((40, 30, 7), (28, 40, 7), (26, 24, 8), (46, 20, 7))
    on = [(0, 118, 40), (-34, 142, 30), (34, 142, 30), (-54, 104, 22), (54, 104, 22), (-20, 86, 40), (20, 86, 40), (0, 152, 32), (-46, 66, 26), (46, 66, 26)]
    beats = ((6, 0.5), (18, 0.9), (30, 1.4))
    for i, (x, y, z) in enumerate(on):
        face = q_axis("y", math.degrees(math.atan2(x, 60)))
        go = bursts + (i * 3) % 5
        side = 1 if x > 0 else -1 if x < 0 else (1 if i % 2 else -1)
        fly = thrown((x, y, z), (side * rnd(i, seed, 1.6, 4.6), rnd(i, seed + 1, 2.4, 6.4), rnd(i, seed + 2, -1.6, 3.4)), seed + 3 + i, go, ends - go - 4, spin=(6, 13), grow=None, shrink=14, half=4.0, turn0=face)

        def way(f, x=x, y=y, z=z, i=i, go=go, face=face, fly=fly):
            if f >= go:
                return fly(f)
            j = shaken(f - i % 3, beats, 2.2, 5.0)
            return np.array((x * (1 + 0.012 * abs(j)), y + 0.6 * j, z + 5 * ease(20, go, f))), q_mul(face, q_axis("z", j)), out(clamp((f + 3) / 6.0), 2)
        r.block("Plate%d" % (i + 1), kinds[i % 4], chunk(IRON, seed + i % 4, 0.05, 0.05, 0.10, 0.24, HOT, -0.06), way, like="Plate%d" % (i % 4 + 1) if i > 3 else None)
    pics, times = [], [8, 14, 20, 26, 32, 37, bursts, bursts + 2, bursts + 5, bursts + 9, bursts + 14, bursts + 20]
    for t in times:
        a = Art(4.4, 4.0, 30)
        if t < bursts:                                                           # what glows between the plates grows, and light comes through
            q = t / float(bursts)
            a.lay(a.disc(0, 0, 0.34 + 0.50 * q), 0.72 + 0.26 * q, HOT)
            n = 9
            for k in range(n):
                b = TAU * k / n + 0.02 * t + rnd(k, seed + 7, -0.15, 0.15)
                far = (0.5 + 1.25 * q) * rnd(k, seed + 8 + t % 3, 0.6, 1.1)
                a.under(a.stroke(0.2 * math.cos(b), 0.2 * math.sin(b), far * math.cos(b), far * math.sin(b), 0.10 * q + 0.02, 0.012), 0.80 + 0.12 * q, HOT)
            a.rim(HOT, 0.05, 1)
        else:
            g = (t - bursts) / 25.0
            n = 15
            for k in range(n):
                b = TAU * k / n + 0.2 * g + rnd(k, seed + 9, -0.1, 0.1)
                far = (0.70 + 1.30 * out(g, 1.6)) * rnd(k, seed + 10, 0.6, 1.05)
                near = 0.30 + 0.9 * g
                a.under(a.stroke(near * math.cos(b), near * math.sin(b), far * math.cos(b), far * math.sin(b), 0.13 * (1 - g) + 0.012, 0.006), 0.90 - 0.40 * g, HOT)
            if g < 0.5:
                a.lay(a.disc(0, 0, 0.62 * (1 - 1.9 * g)), 0.99, HOT)
            a.rim(HOT, 0.02, 1)
        pics.append(a)
    r.draw(pics, times, bursts + 27, name="Furnace", at=(0, 0.42), front=36, dense=30, tilt=8, most=6)
    r.breaks = bursts + 27
    steam = smoke(tones("#4a5068", "#7e88a0", "#aeb8cc", "#d4dcea", "#eef2fa", "#ffffff", "#ffffff"), seed + 20, 0.50, 4)
    for i, (x, y, t0) in enumerate(((-44, 122, 6), (46, 96, 14), (-30, 78, 22), (38, 146, 28), (0, 160, 34))):
        r.sprite("Steam%d" % (i + 1), steam, drifts((x, y, 34), (0.16 * x, 1.1, 0.6), seed + 21 + i, t0, 34, 1.0, 0.10, 0.16), stage(t0, 34, (0.10, 0.36, 0.56, 0.74, 0.88)), like="Steam1" if i else None)
    drop, cold = bursts + 4, 138
    hops = ((drop + 17, 0), (drop + 29, 26), (drop + 37, 9))

    def core(f):
        if f < drop or f > ends + 8:
            return None
        u = clamp((f - drop) / 52.0)
        x, z = 60 * out(u, 2), 44 + 26 * out(u, 1.8)
        if f <= hops[0][0]:
            y = 112 - 96 * ((f - drop) / 17.0) ** 1.8
        else:
            y = 16 + M.bounces(f - drop, tuple((a - drop, h) for a, h in hops)) if f < hops[-1][0] else 16
        beat = sum(k * math.exp(-((f - t) / 5.0) ** 2) for t, k in ((94, 0.30), (103, 0.16), (116, 0.22), (132, 0.12)))
        return np.array((x, y - 40 * ease(ends - 4, ends + 8, f), z)), q_mul(q_axis("x", 300 * out(u, 1.7)), q_axis("z", 40 + 70 * out(u, 1.7))), beat
    for k, size in enumerate(((30, 24, 24), (24, 30, 24), (24, 24, 30))):
        r.block("Heart%d" % (k + 1), size, ember(HOT, seed + 30 + k, 0.78, 0.34), lambda f: None if core(f) is None or f >= cold else (core(f)[0], core(f)[1], (1 + core(f)[2]) * (1 - 0.06 * ease(100, cold, f))), glow=True)
        r.block("Stone%d" % (k + 1), size, chunk(SOOT, seed + 33 + k, 0.02, 0.05, 0.10, 0.2, HOT if k == 0 else None, -0.10), lambda f: None if core(f) is None or f < cold else (core(f)[0], core(f)[1], 0.94))
    bars = [((6, 40, 6), chunk(IRON, seed + 37, 0.04), (sx * 16, 0, sz * 16), QI) for sx in (-1, 1) for sz in (-1, 1)] + [((40, 6, 40), chunk(IRON, seed + 38, 0.10), (0, sy * 21, 0), QI) for sy in (-1, 1)]
    rigid(r, "Cage", bars, lambda f: None if core(f) is None else (core(f)[0], core(f)[1], 1.0))
    r.sprite("Last1", smoke(SOOT, seed + 40, 0.40, 3), drifts((60, 34, 72), (0.05, 0.9, 0), seed + 41, cold, 52, 1.0, 0.04, 0.10), stage(cold, 52, (0.10, 0.36, 0.56, 0.74, 0.88)))
    r.sprite("Last2", smoke(SOOT, seed + 40, 0.40, 3), drifts((60, 34, 72), (-0.10, 0.9, 0), seed + 42, cold + 12, 44, 0.8, 0.04, 0.10), stage(cold + 12, 44, (0.10, 0.36, 0.56, 0.74, 0.88)), like="Last1")
    for i in range(8):
        b = spread(8, i, seed + 11)
        r.block("Coal%d" % (i + 1), ((8, 8, 8), (6, 6, 6))[i % 2], ember(HOT, i % 2, 0.86, 0.36), thrown((14 * math.cos(b), 112, 40), (3.4 * math.cos(b), rnd(i, seed + 12, 1.0, 4.8), 1.4 + 1.8 * abs(math.sin(b))), seed + 13 + i, bursts + i % 4, 44), like="Coal%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    dusted(r, [(60 * math.cos(b), 8, 54 * math.sin(b)) for b in (0.2, 1.3, 2.2, 3.3, 4.4, 5.5)], [82, 84, 83, 85, 84, 82], seed + 50, SMOKE, 0.60, (0.7, 1.0), 2.2)
    return r


FALLS = {"Belly_Bursts": belly_bursts, "Crown_Rolls": crown_rolls, "Rose_Closes": rose_closes, "Fire_Goes_Out": fire_goes_out}
PLAYS = {**FALLS}
THINGS = {}


# ------------------------------------------------------------------------------------------------ the Feastmaster: his last meal, and his own table
def table_falls(name="Table_Falls", breaks=64, seed=3401):
    """The leg he was eating rolls out of his hand to the band. He sways, he tips over, and behind him stands his own table: it breaks under him in the middle, both ends go up
    beside him, and the whole feast flies, higher than the trees, and comes down on him. The last of it is his bell: it falls, rings once, rolls, and is still."""
    r = M.feast_breaks(name, breaks, seed, beats=((12, 0.4), (34, 0.7)), frames=214, ends=204, back=-58.0, heave=1.55, front=0.9)
    ends = 204
    MEAT = tones("#2a0e12", "#6a2618", "#a4481e", "#d8782c", "#f8ac50", "#ffdc98", "#ffffff")
    leg = [((24, 20, 20), chunk(MEAT, seed + 70, 0.06, 0.10, 0.08, 0.16, cut=3), (0, 0, 0), QI), ((14, 13, 13), chunk(MEAT, seed + 71, 0.12, cut=2), (17, 0, 0), QI), ((24, 7, 7), chunk(BONE, seed + 72, 0.08), (32, 0, 0), QI), ((8, 12, 12), chunk(BONE, seed + 73, 0.14, cut=2), (46, 0, 0), q_axis("x", 45))]

    def rolling(f):
        t0, land, still = 6, 24, 92
        if f < t0 or f > ends:
            return None
        a, b, c = np.array((-34.0, 84.0, 42.0)), np.array((-40.0, 11.0, 50.0)), np.array((30.0, 11.0, 68.0))
        sink = np.array((0, 34 * ease(ends - 14, ends, f), 0))
        if f < land:
            u = (f - t0) / float(land - t0)
            return a + (b - a) * u + np.array((0, 73 * (u - u ** 2.2), 0)), q_mul(q_axis("y", 28), q_mul(q_axis("z", -40 + 40 * u), q_axis("x", 150 * u))), min(1.0, 0.5 + u)
        u = min(1.0, (f - land) / float(still - land))
        v = 1 - (1 - u) ** 2.0
        hop = 10 * 4 * ((f - land) / 12.0) * (1 - (f - land) / 12.0) if f < land + 12 else 0.0
        q = q_mul(q_axis("y", 28 + 74 * v), q_mul(q_axis("z", 7 * math.sin(0.34 * f) * (1 - u)), q_axis("x", 150 + 520 * v)))
        return b + (c - b) * v + np.array((0, hop, 0)) - sink, q, 1.0
    rigid(r, "Leg_", leg, rolling)
    brass = lambda s, up: chunk(BRASS, seed + 80 + s, up, 0.04, 0.10, 0.20)
    the_bell = [((22, 16, 22), brass(0, 0.06), (0, 4, 0), QI), ((16, 7, 16), brass(1, 0.12), (0, 15, 0), QI), ((29, 6, 29), brass(2, 0.02), (0, -6, 0), QI), ((6, 13, 6), chunk(WOOD, seed + 84, 0.10), (0, 24, 0), QI), ((7, 7, 7), chunk(IRON, seed + 85, 0.10, cut=1), (0, -11, 0), QI)]
    falls, lands, lies = breaks + 20, breaks + 56, breaks + 98

    def tolls(f):
        if f < falls or f > ends:
            return None
        a, b, c = np.array((4.0, 236.0, -10.0)), np.array((-2.0, 14.0, 46.0)), np.array((-62.0, 14.0, 62.0))
        sink = np.array((0, 40 * ease(ends - 14, ends, f), 0))
        if f < lands:
            u = (f - falls) / float(lands - falls)
            return np.array((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u ** 2.0, a[2] + (b[2] - a[2]) * u)), q_mul(q_axis("z", 26 * math.sin(0.35 * f)), q_axis("x", 14)), min(1.0, 0.4 + (f - falls) / 8.0)
        u = min(1.0, (f - lands) / float(lies - lands))
        v = 1 - (1 - u) ** 2.2
        hop = sum(4 * h * p * (1 - p) for h, s, l in ((30, 0, 16), (9, 16, 9)) for p in [(f - lands - s) / float(l)] if 0 <= p <= 1)
        tip = 92 * min(1.0, (f - lands) / 16.0)
        return b + (c - b) * v + np.array((0, hop, 0)) - sink, q_mul(q_axis("y", -52 - 40 * v), q_mul(q_axis("x", tip), q_axis("y", -430 * v))), 1.0
    rigid(r, "Bell", the_bell, tolls)
    rings = []
    for t in range(4):                                                           # it rings: the sound goes out of it in rings
        a = Art(2.6, 2.6, 30)
        q = t / 3.0
        a.lay(a.ring(0, 0, 0.42 + 0.72 * q, 0.10 * (1 - 0.6 * q)), 0.62 - 0.2 * q, GOLD)
        for k in range(6):
            b = TAU * k / 6 + 0.3
            a.under(a.stroke((0.60 + 0.72 * q) * math.cos(b), (0.60 + 0.72 * q) * math.sin(b), (0.78 + 0.86 * q) * math.cos(b), (0.78 + 0.86 * q) * math.sin(b), 0.045 * (1 - 0.6 * q), 0.012), 0.60 - 0.2 * q, GOLD)
        a.rim(GOLD, 0.0, 1)
        rings.append(a)
    r.sprite("Rings1", rings, lambda f: None if f < lands or f >= lands + 14 else (np.array((-2.0, 22.0, 56.0)), 0.0, 1.0), lambda f: min(3, (f - lands) // 3), glow=True, dense=30)
    r.breaks = ends
    return r


# ------------------------------------------------------------------------------------------------ the bear: the Void lets go of it
def void_leaves(name="Void_Leaves", shuts=104, seed=3501):
    """The air tears open behind it, and what came in through it goes back: the black hide comes off the bear in strips and is drawn into the gap, faster and faster, its
    violet with it. The gap shuts with a snap, its claws break off on the edge and stand in the ground; and what lies there in the grass is a bear, and asleep."""
    r = Rig(name, 214, ground=True, seed=seed)
    ends = 204
    eye_ = np.array((0.0, 146.0, -46.0))
    times = [2, 6, 11, 18, 28, 42, 58, 74, 88, 96, shuts, shuts + 3, shuts + 7, shuts + 12]
    pics = []
    for t in times:
        a = Art(3.7, 3.7, 30)
        opens_ = ease(4, 26, t) * (1 - ease(90, shuts + 2, t)) * (1 + 0.06 * math.sin(0.4 * t))
        if t < shuts:
            slit(a, 0.0, 0.0, 2.2 + 1.0 * opens_, 0.22 + 0.6 * opens_, 1.80, min(1.0, 0.3 + t / 14.0), VOID, 21)
            if opens_ > 0.08:
                hole(a, 0.98 * opens_, 1.30 * opens_, 0.06 * t, salt=5, stars=1.2, rim=0.17, ragged=0.20, torn=True)
            if 8 <= t < 98:
                drawn_in(a, 15, (t * 0.034) % 1.0, seed + 1, far=1.84, near=0.35 + 1.05 * opens_, squash=1.05, wide=0.042)
        else:
            q = (t - shuts) / 16.0
            a.cut_star(0, 0, 8, 1.75 * (0.5 + 0.6 * out(q, 2)), 0.40 * (1 - q), VOID, 0.96, 1.0, 0.3, 1.5, 0.4, 7)
        a.rim(VOID, 0.0, 1)
        pics.append(a)
    r.draw(pics, times, shuts + 17, name="Tear", at=(0, 1.02), front=-36, dense=30, tilt=6, most=5)
    r.breaks = shuts + 17
    n = 16
    for i in range(n):                                                           # its hide: strips that lie on it, come loose, stand up and are gone
        b, up_ = TAU * (i * 7 % n) / n, 34 + 56 * rnd(i, seed + 2, 0, 1)
        a0 = np.array((38 * math.cos(b), up_, 46 * math.sin(b)))
        t0, takes = 10 + int(3.6 * i), 34 - i // 2
        size = ((13, 30, 6), (17, 22, 7), (10, 36, 6), (20, 18, 8))[i % 4]
        turn0 = q_mul(q_axis("y", 90 - math.degrees(b)), q_axis("x", 62 - 40 * rnd(i, seed + 3, 0, 1)))

        def way(f, i=i, a0=a0, t0=t0, takes=takes, turn0=turn0):
            if f > t0 + takes:
                return None
            if f < t0:
                j = 1.4 * math.sin(0.5 * f + i) * ease(0, t0, f)
                return a0 + np.array((j, 1.4 * j, 0)), q_mul(turn0, q_axis("z", 3 * j)), out(clamp((f + 2) / 8.0), 2)
            u = (f - t0) / float(takes)
            v = u ** 2.1
            swing = 34 * math.sin(math.pi * u) * (1 if i % 2 else -1)
            p = a0 + (eye_ - a0) * v + np.array((swing * math.sin(b), 26 * math.sin(math.pi * u), 0))
            toward = eye_ - p
            q1 = q_mul(q_axis("y", math.degrees(math.atan2(toward[0], toward[2]))), q_axis("x", 90 - math.degrees(math.atan2(toward[1], math.hypot(toward[0], toward[2])))))
            return p, B.q_slerp(turn0, q1, min(1.0, 2.2 * u)), (max(0.03, 1 - 0.75 * v), max(0.03, (1 + 1.2 * u) * (1 - 0.7 * u ** 5)), max(0.03, 1 - 0.75 * v))
        r.block("Hide%d" % (i + 1), size, chunk(OBSID, seed + i % 4, 0.06, 0.06, 0.12, 0.24, VOID, 0.02), way, like="Hide%d" % (i % 4 + 1) if i > 3 else None)
    for i in range(12):
        b, t0 = spread(12, i, seed + 5), 16 + 6 * i
        r.block("Light%d" % (i + 1), ((8, 8, 8), (6, 6, 6))[i % 2], ember(VOID, i % 2, 0.88, 0.34), lambda f, b=b, t0=t0, i=i: None if f < t0 or f > t0 + 28 else (
            (lambda u: np.array((44 * math.cos(b), 60 + 20 * math.sin(3 * b), 50 * math.sin(b))) * (1 - u ** 2) + eye_ * u ** 2 + np.array((0, 30 * math.sin(math.pi * u), 0)))((f - t0) / 28.0), q_axis("y", 11 * f), max(0.03, 1 - 0.7 * ((f - t0) / 28.0) ** 2)), like="Light%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    flash = []
    for t in range(5):                                                           # where the last of it goes, it is hidden for a moment
        a = Art(3.6, 3.0, 28)
        q = t / 4.0
        a.puffs([(0.92 * math.cos(TAU * k / 7 + 0.3) * (0.7 + 0.5 * q), 0.62 * math.sin(TAU * k / 7 + 0.3) * (0.7 + 0.5 * q), 0.50 * (1 - 0.55 * q)) for k in range(7)] + [(0, 0, 0.62 * (1 - q))], OBSID, 0.56 - 0.1 * q, 0.06, whole=0.4)
        a.rim(VOID, 0.52 - 0.1 * q, 1)
        flash.append(a)
    r.draw(flash, [62, 66, 71, 77, 83], 90, name="Veil", at=(0, -0.42), front=66, dense=28, tilt=8)
    for i, (x, z, big, turn_) in enumerate(((82, 46, 0.92, -20), (106, 24, 1.10, 4), (128, 50, 0.96, 22))):        # its claws stay
        glass = lambda n, up: chunk(OBSID, seed + n, up, 0.05, 0.12, 0.34)
        claw = [((int(18 * big), int(30 * big), int(16 * big)), glass(30, -0.20), (0, 0, 0), q_axis("x", 6)), ((int(13 * big), int(26 * big), int(12 * big)), glass(31, -0.14), (0, 25 * big, 5 * big), q_axis("x", 24)), ((int(8 * big), int(22 * big), int(8 * big)), glass(32, -0.06), (0, 43 * big, 18 * big), q_axis("x", 50)),
                ((int(4 * big), int(14 * big), int(4 * big)), glass(33, 0.10), (0, 51 * big, 33 * big), q_axis("x", 76)), ((int(20 * big), 5, int(18 * big)), ember(VOID, seed + 34, 0.62, 0.30), (0, -11 * big, 0), QI, True)]
        t0, lands = shuts - 2 + 2 * i, shuts + 16 + 3 * i

        def drops_(f, x=x, z=z, turn_=turn_, t0=t0, lands=lands):
            if f < t0 or f > ends:
                return None
            u = min(1.0, (f - t0) / float(lands - t0))
            q = q_mul(q_axis("y", turn_), q_axis("x", 380 * (1 - u) ** 1.2 + (0 if u < 1 else 7 * math.exp(-(f - lands) / 7.0) * math.sin(1.1 * (f - lands)))))
            return np.array((x * u, 11 + 130 * (1 - u ** 2.2) - 60 * ease(ends - 14, ends, f), eye_[2] + (z - eye_[2]) * u)), q, min(1.0, 0.4 + (f - t0) / 8.0)
        rigid(r, "Claw%d" % (i + 1), claw, drops_)
    return r


# ------------------------------------------------------------------------------------------------ the giant of stone: an empty shell
def mossed(ramp, seed, up=0.0, seam=None):
    """Old stone with moss hanging over it from above."""
    base = chunk(ramp, seed, up, 0.05, 0.14, 0.20, seam, -0.12)

    def paint(side, w, h, frame=None):
        img = base(side, w, h)
        i, j = np.mgrid[0:h, 0:w]
        n = noise(j, i, 4.0, seed + hash_of(side))
        edge_ = h * (0.06 + 0.30 * noise(j * 1.0, j * 0.0, 5.0, seed + 5 + hash_of(side)))
        m = (i < edge_) | (n > 0.80) if side not in ("bottom", "top") else np.full((h, w), side == "top") & (n > 0.30)
        tone = 0.24 + 0.34 * n + 0.16 * (side == "top") - 0.10 * (side in ("right", "back")) - 0.12 * (np.abs(i - edge_) < 1.6)
        img[m, :3] = np.round(shade(MOSS_, np.clip(tone, 0, 0.72), 9))[m]
        return img
    return paint


def shell_stands(name="Shell_Stands", breaks=94, seed=3601):
    """Violet light runs through the stone along every line it was hit on; it is one flash, and the light is gone out of it. For a long breath it stands there, the whole giant,
    grey, a hole in its chest one can see through, the blade still in it. Then it remembers that it is dead: the head goes first, then the arms, and all of it comes down.
    The sword stands in the heap; and between the stones something opens an eye."""
    r = Rig(name, 268, ground=True, seed=seed)
    dead, ends = 24, 256
    stone = [("Head", (34, 32, 34), (0, 192, 4), 0, -10), ("ShoulderL", (54, 30, 48), (-32, 164, 0), 8, 0), ("ShoulderR", (54, 30, 48), (32, 164, 0), -8, 3), ("ChestL", (30, 56, 44), (-36, 122, 0), 3, 6), ("ChestR", (30, 56, 44), (36, 122, 0), -3, 7),
             ("Belly", (66, 26, 42), (0, 88, 0), 0, 10), ("Hips", (58, 24, 38), (0, 66, 0), 2, 13), ("ArmL", (28, 46, 30), (-72, 140, 2), 10, -4), ("ArmR", (28, 46, 30), (72, 140, 2), -10, -2), ("ForeL", (32, 50, 34), (-80, 92, 8), 4, -3), ("ForeR", (32, 50, 34), (80, 92, 8), -4, -1),
             ("FistL", (38, 30, 38), (-82, 54, 12), 0, -2), ("FistR", (38, 30, 38), (82, 54, 12), 0, 0), ("LegL", (34, 58, 36), (-26, 29, 0), 3, 15), ("LegR", (34, 58, 36), (26, 29, 0), -3, 17)]
    first = {}
    for i, (what, size, at, tilt, late) in enumerate(stone):
        t0 = breaks + late
        side = 1 if at[0] > 0 else -1 if at[0] < 0 else (1 if i % 2 else -1)
        turn = q_axis("z", tilt)
        fly = thrown(at, (side * rnd(i, seed + 1, 0.15, 0.95), rnd(i, seed + 2, -0.4, 0.5), rnd(i, seed + 3, -0.2, 1.1)), seed + 4 + i, t0, ends - t0, spin=(0.8, 2.6), grow=None, shrink=14, half=0.42 * min(size), turn0=turn)

        def way(f, at=at, t0=t0, turn=turn, fly=fly, i=i):
            if f < dead - 4:
                return None
            if f >= t0:
                return fly(f)
            j = shaken(f - i % 3, ((breaks - 22, 0.35),), 1.6)
            return np.array(at, float) + np.array((j, 0.6 * j, 0)), q_mul(turn, q_axis("x", 0.6 * j)), 1.0
        nm = first.get(what[:-1])
        r.block(what, size, mossed(ROCK, seed + i % 5, -0.10 + 0.05 * (i % 3), VOID if i % 3 == 0 else None), way, like=nm if nm and what[-1] in "LR" else None)
        if what[-1] in "LR":
            first.setdefault(what[:-1], what)
    r.block("Within", (46, 56, 6), chunk(OBSID, seed + 20, -0.10), lambda f: None if f < dead - 4 or f >= breaks + 5 else (np.array((0, 122, -18.0)), QI, 1.0))
    r.block("Glow", (30, 40, 8), ember(VOID, seed + 21, 0.86, 0.60), lambda f: None if f < dead - 4 or f >= 66 else (np.array((0, 122, -12.0)), QI, max(0.03, 1 - ease(dead + 4, 66, f))), glow=True)
    for s in (-1, 1):                                                            # the light behind its eyes goes out last
        r.block("Eye%d" % (s + 2), (8, 5, 3), ember(VOID, seed + 22, 0.95, 0.2), lambda f, s=s: None if f < dead - 4 or f >= 80 else (np.array((s * 9.0, 194, 22.0)), QI, (1.0, max(0.05, 1 - ease(64, 80, f)), 1.0)), like="Eye1" if s > 0 else None, glow=True)
    blade = [((15, 104, 5), chunk(STEEL, seed + 24, 0.02, 0.04, 0.12, 0.22, VOID, -0.02), (0, 0, 0), QI), ((40, 8, 11), chunk(IRON, seed + 25, 0.04), (0, 55, 0), QI), ((8, 28, 8), chunk(WOOD, seed + 26, -0.08), (0, 72, 0), QI), ((13, 11, 13), ember(VOID, seed + 27, 0.80, 0.34), (0, 90, 0), q_axis("y", 45), True)]

    def sword(f):
        if f < dead - 4 or f > ends:
            return None
        q0, p0 = q_mul(q_axis("z", -24), q_axis("x", -52)), np.array((6.0, 142.0, 26.0))
        t0, lands = breaks + 7, breaks + 29
        if f < t0:
            return p0, q0, 1.0
        u = min(1.0, (f - t0) / float(lands - t0))
        q1 = q_mul(q_axis("z", 11 + (0 if u < 1 else 7 * math.exp(-(f - lands) / 8.0) * math.sin(0.9 * (f - lands)))), q_axis("x", -6))
        p1 = np.array((8.0, 62.0, 20.0))
        return p0 + (p1 - p0) * np.array((u, u ** 2.0, u)) + np.array((0, 26 * 4 * u * (1 - u) - 100 * ease(ends - 14, ends, f), 0)), B.q_slerp(q0, q1, u), 1.0
    rigid(r, "Sword", blade, sword)
    pics, times = [], [0, 4, 9, 14, 19, dead - 3, dead, dead + 2, dead + 5, dead + 8]
    cr = branches(11, seed + 6, 1.4, 2.0, 1.1, 8, 0.20, 0.060, 0.55)
    for t in times:
        a = Art(4.6, 6.2, 24)
        if t < dead - 3:                                                         # the lines it was hit on
            glowing(a, cr, min(1.0, 0.3 + t / 18.0), 0.44 + 0.018 * t, VOID, VOID, 1.0 + 0.03 * t, 0.02)
        else:
            q = (t - dead + 3) / 13.0
            a.cut_star(0, 0.1, 15, 2.25 * (0.75 + 0.35 * out(q, 2)), 1.25 * (1 - 0.95 * q), VOID, 0.98 - 0.2 * q, 1.0, 0.2, 1.3, 0.35, 9)
        pics.append(a)
    r.draw(pics, times, dead + 12, name="Lines", at=(0, 0.92), front=48, dense=24, tilt=4, most=5)
    r.breaks = dead + 12
    dusted(r, [(88 * math.cos(TAU * i / 9 + 0.3), 12 + 10 * (i % 2), 66 * math.sin(TAU * i / 9 + 0.3) + 10) for i in range(9)], [breaks + 24, breaks + 27, breaks + 30, breaks + 33], seed + 40, SMOKE, 0.86, (1.0, 1.6), 2.8, life=(44, 62))
    lids = [M.S6.eye_pic(o, l, 1.0, VOID, SOUL, 32) for o, l in ((0.0, 0), (0.45, 0), (1.0, 0), (1.0, -1), (1.0, 1), (0.7, 0))]
    t0 = 168
    r.sprite("Looks", lids, lambda f: None if f < t0 or f > t0 + 62 else (np.array((-30.0, 52.0, 46.0)), 4.0, 0.9), lambda f: 0 if f < t0 + 5 else 1 if f < t0 + 8 else 2 if f < t0 + 20 else 3 if f < t0 + 32 else 4 if f < t0 + 46 else 2 if f < t0 + 54 else 1 if f < t0 + 57 else 0, glow=True, dense=32)
    return r


# ------------------------------------------------------------------------------------------------ the Great Void Eye: its own sky takes it back, and it is day
def sky_shuts(name="Sky_Shuts", shuts=78, seed=3701):
    """Behind it the lids in the sky open once more, and this time they look at it. It is drawn in, round and round, smaller and smaller; they shut on it, a line of light, a
    point, nothing; their lashes fall and break like glass. And where the hole was, the sun comes through."""
    r = Rig(name, 226, ground=True, seed=seed)
    ends = 216
    times = [0, 6, 11, 16, 22, 32, 44, 56, 66, 71, 75, shuts]
    gape = [0.01, 0.06, 0.45, 0.9, 1.06, 1.0, 1.05, 1.02, 0.80, 0.45, 0.16, 0.02]
    pics = []
    for t, g in zip(times, gape):
        a = Art(4.4, 3.4, 24)
        wide = 1.95 * (1 - 0.75 * ease(shuts - 2, shuts + 8, t))
        if 14 <= t < 70:
            drawn_in(a, 20, (t * 0.040) % 1.0, seed + 1, far=2.15, near=1.0, squash=0.80, wide=0.050)
        M.lids(a, wide, max(0.012, 1.22 * g), 0, 2 * t, seed)
        pics.append(a)
    r.draw(pics, times, shuts + 8, name="Eye", at=(0, 0.95), front=-20, dense=24, tilt=4, most=4)
    ball = [((44, 36, 36), M.eyeball((44, 36, 36)), (0, 0, 0), QI), ((36, 44, 36), M.eyeball((36, 44, 36)), (0, 0, 0), QI), ((36, 36, 45), M.eyeball((36, 36, 45)), (0, 0, 0), QI)]

    def drawn(f):
        a, b = 24, 70
        if f < a or f > b:
            return None
        u = (f - a) / float(b - a)
        far = 46 * math.sin(math.pi * min(1.0, 1.15 * u)) * (1 - u)
        turn = 9.0 * u ** 1.5
        return np.array((far * math.cos(turn), CHEST + 58 + 0.8 * far * math.sin(turn), 34 - 50 * u)), q_mul(q_axis("z", 560 * u ** 1.6), q_axis("x", 20 * math.sin(6 * u))), max(0.03, 1.5 * (1 - u ** 1.5))
    rigid(r, "Ball", ball, drawn)
    star, stimes = [], [shuts + 4, shuts + 6, shuts + 9, shuts + 13, shuts + 18]
    for i, t in enumerate(stimes):                                               # the point, and then the day
        a = Art(4.4, 4.0, 22)
        q = i / 4.0
        n = 16
        for k in range(n):
            b = TAU * k / n + 0.1 * i
            far = (0.5 + 1.5 * out(q, 1.6)) * (1.0 if k % 2 else 0.66)
            near = 0.05 + 0.7 * q
            a.under(a.stroke(near * math.cos(b), near * math.sin(b), far * math.cos(b), far * math.sin(b), 0.09 * (1 - 0.7 * q), 0.008), 0.66 - 0.1 * q, M.SUN)
        a.lay(a.disc(0, 0, 0.42 * (1 - 0.9 * q)), 0.84, M.SUN)
        a.rim(M.SUN, 0.10, 1)
        star.append(a)
    r.draw(star, stimes, shuts + 24, name="Star", at=(0, 0.95), front=-10, dense=22, tilt=4, most=5)
    r.breaks = shuts + 24
    beam = []
    for i in range(5):                                                           # the light that falls through: rays that slant out of one place, and slowly breathe
        a = Art(4.4, 6.0, 16)
        k = (0.25, 0.65, 1.0, 0.8, 0.4)[i]
        for m, (foot, wide_, tone_) in enumerate(((-1.75, 0.15, 0.40), (-0.95, 0.24, 0.50), (-0.10, 0.17, 0.44), (0.62, 0.28, 0.52), (1.50, 0.14, 0.40))):
            a.under(a.stroke(0.16 * foot + 0.5, 2.9, foot, -2.8 + 0.2 * abs(foot), 0.03 + 0.05 * k, wide_ * k), tone_ + 0.06 * (i == 2), M.SUN)
        beam.append(a)
    r.draw(beam, [shuts + 14, shuts + 19, shuts + 26, 194, 204], ends - 4, name="Beam", at=(0, 1.02), front=-14, dense=16, tilt=0, most=6)
    gold, gt = [], [shuts + 20, shuts + 26, shuts + 34, 190, 202]
    for i in range(5):
        a = Art(3.6, 3.6, 20)
        k = (0.4, 0.8, 1.0, 0.8, 0.4)[i]
        a.cut_star(0, 0, 14, 1.62 * k, 0.98 * k, M.SUN, 0.50, 0.62, 0.2, 0.8, 0.2, 7, rim=1, rim_ramp=M.SUN)
        gold.append(a)
    r.draw(gold, gt, ends - 4, name="Ground", flat=True, dense=20, y=1.0)
    for i in range(12):                                                          # its lashes fall and break
        up = i < 7
        n = 7 if up else 5
        q = ((i if up else i - 7) + 0.5) / n * 2 - 1
        size = ((10, 34, 8), (8, 44, 7), (12, 26, 9))[i % 3]
        x, arch_ = 118 * q, max(0.0, 1 - abs(q) ** 2.2) ** 0.75
        ang = (-34 * q * (1 if up else -1)) + (0 if up else 180)
        off = shuts + 5 + (i * 5) % 9

        def place(f, x=x, arch_=arch_, up=up, ang=ang):
            g = float(np.interp(f, times, gape))
            y = (1 if up else -1) * ((78 if up else 72) * g * arch_ + 13)
            a = math.radians(ang)
            return np.array((x * (1 - 0.12 * ease(66, shuts, f)) - 16 * math.sin(a), CHEST + 60 + y + 16 * math.cos(a), -16.0))
        fly = thrown(place(off), (rnd(i, seed + 6, -0.7, 0.7), rnd(i, seed + 7, 0.2, 1.4), rnd(i, seed + 8, 0.2, 1.4)), seed + 9 + i, off, 62, spin=(2, 6), grow=None, shrink=16, half=5.0, turn0=q_axis("z", ang))
        r.block("Lash%d" % (i + 1), size, chunk(OBSID, seed + i % 3, 0.08, 0.05, 0.10, 0.26, VOID, 0.0), lambda f, place=place, off=off, fly=fly, ang=ang, i=i: None if f < 4 + i % 4 else fly(f) if f >= off else (place(f), q_axis("z", ang + 3 * math.sin(0.2 * f + i)), min(1.0, (f - 3 - i % 4) / 6.0)),
                like="Lash%d" % (i % 3 + 1) if i > 2 else None)
    for i in range(10):                                                          # and crumbs of light go up in it
        b, R, t0 = spread(10, i, seed + 12), rnd(i, seed + 13, 14, 62), shuts + 26 + 7 * i
        r.block("Mote%d" % (i + 1), ((7, 7, 7), (5, 5, 5))[i % 2], ember(M.SUN, i % 2, 0.88, 0.34), lambda f, b=b, R=R, t0=t0: None if f < t0 or f > min(ends, t0 + 60) else (np.array((R * math.cos(b) + 5 * math.sin(0.1 * f + b), 8 + 1.9 * (f - t0), R * math.sin(b))), q_axis("y", 7 * f), max(0.03, min(1.0, (f - t0) / 8.0) * (1 - ease(t0 + 40, t0 + 60, f)))),
                like="Mote%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


FALLS.update({"Table_Falls": table_falls, "Void_Leaves": void_leaves, "Shell_Stands": shell_stands, "Sky_Shuts": sky_shuts})
PLAYS.update(FALLS)


# ------------------------------------------------------------------------------------------------ stand-ins of our own for four of them, for films without the game
_IN = {}


def stand_in(name, box, asleep=False):
    """A body of ours in a boss's size, facing -X as an enemy does (reel6 asks for it): a giant of mossy stone, an eye in its shell, a man of iron plates, a bear in the
    Void's hide, or only a bear. None for any other."""
    key = (name, asleep)
    if key in _IN:
        return _IN[key]
    nose, tail, half, tall = (v * PX for v in box)
    parts = []
    if name == "Void Guardian":
        k = tall / 206.0
        for what, size, at, tilt in (("Head", (34, 32, 34), (0, 190, 4), 0), ("SL", (54, 30, 48), (-32, 162, 0), 8), ("SR", (54, 30, 48), (32, 162, 0), -8), ("Chest", (92, 58, 44), (0, 122, 0), 0), ("Belly", (66, 28, 42), (0, 86, 0), 0), ("Hips", (58, 24, 38), (0, 64, 0), 2),
                                     ("AL", (28, 46, 30), (-72, 138, 2), 10), ("AR", (28, 46, 30), (72, 138, 2), -10), ("FL", (34, 90, 36), (-81, 76, 10), 3), ("FR", (34, 90, 36), (81, 76, 10), -3), ("LL", (34, 58, 36), (-26, 29, 0), 3), ("LR", (34, 58, 36), (26, 29, 0), -3)):
            parts.append((what, tuple(round(v * k) for v in size), tuple(v * k for v in at), q_axis("z", tilt), mossed(ROCK, 3601 + len(parts) % 5, -0.08, VOID if len(parts) % 3 == 0 else None), False))
        for s in (-1, 1):
            parts.append(("Eye%d" % s, (12, 7, 4), (s * 9.0 * k, 192 * k, 22.5 * k), QI, ember(VOID, 5, 0.95, 0.2), True))
        parts.append(("Core", (30, 34, 5), (0, 124 * k, 23 * k), q_axis("z", 45), ember(VOID, 6, 0.86, 0.5), True))
    elif name == "Great Void Eye":
        r = 0.62 * (tall - 75)
        d = int(r)
        for i, size in enumerate(((d + 10, d, d), (d, d + 10, d), (d, d, d + 11))):
            parts.append(("Ball%d" % i, size, (0, 75 + r / 2 + 6, 0), QI, M.eyeball(size), False))
        for i in range(6):
            b = TAU * i / 6
            parts.append(("Shell%d" % i, (26, 44, 40), (0.62 * d * math.cos(b), 75 + r / 2 + 6 + 0.62 * d * math.sin(b), -16), q_axis("z", math.degrees(b) - 90), chunk(OBSID, 7 + i % 3, 0.04, 0.05, 0.10, 0.24, VOID, 0.0), False))
        for i in range(4):
            parts.append(("Tail%d" % i, (9, 46, 9), ((i - 1.5) * 20, 52, -6), q_axis("z", (i - 1.5) * 8), chunk(OBSID, 11, 0.0), False))
    elif name == "Firesteel Golem":
        k = tall / 170.0
        for what, size, at, tilt in (("Head", (30, 26, 28), (0, 156, 4), 0), ("Chest", (74, 52, 42), (0, 116, 0), 0), ("Hips", (48, 24, 34), (0, 78, 0), 0), ("AL", (26, 40, 28), (-52, 124, 0), 12), ("AR", (26, 40, 28), (52, 124, 0), -12), ("FL", (32, 46, 34), (-60, 82, 6), 4), ("FR", (32, 46, 34), (60, 82, 6), -4), ("LL", (26, 66, 30), (-20, 33, 0), 2), ("LR", (26, 66, 30), (20, 33, 0), -2)):
            parts.append((what, tuple(round(v * k) for v in size), tuple(v * k for v in at), q_axis("z", tilt), chunk(IRON, 21 + len(parts) % 4, 0.02, 0.05, 0.10, 0.24, HOT, -0.10), False))
        parts.append(("Fire", (34, 28, 5), (0, 116 * k, 21 * k), QI, ember(HOT, 9, 0.86, 0.5), True))
        for s in (-1, 1):
            parts.append(("Eye%d" % s, (9, 6, 4), (s * 7 * k, 158 * k, 18 * k), QI, ember(HOT, 5, 0.95, 0.2), True))
    elif name == "Voidtaken Bear":
        fur = (lambda i: chunk(M.FUR, 31 + i, 0.02 - 0.05 * (i % 2), 0.09, 0.06, 0.08)) if asleep else (lambda i: chunk(OBSID, 31 + i, 0.08, 0.08, 0.10, 0.20, VOID, 0.0))
        long, z0 = nose + tail, (nose - tail) / 2
        h = 0.52 * tall if asleep else tall
        for what, size, at, rot in (("Body", (1.5 * half, 0.46 * tall, 0.62 * long), (0, 0.62 * h if not asleep else 0.24 * tall, z0 - 0.06 * long), QI), ("Hump", (1.2 * half, 0.24 * tall, 0.30 * long), (0, (0.86 * h if not asleep else 0.48 * tall), z0 + 0.06 * long), QI),
                                    ("Head", (0.86 * half, 0.30 * tall, 0.22 * long), (0, 0.74 * h if not asleep else 0.17 * tall, z0 + 0.37 * long), q_axis("x", 14)), ("Snout", (0.46 * half, 0.15 * tall, 0.12 * long), (0, 0.69 * h if not asleep else 0.11 * tall, z0 + 0.50 * long), QI),
                                    ("EarL", (0.26 * half, 0.10 * tall, 8), (-0.34 * half, 0.93 * h if not asleep else 0.35 * tall, z0 + 0.34 * long), QI), ("EarR", (0.26 * half, 0.10 * tall, 8), (0.34 * half, 0.93 * h if not asleep else 0.35 * tall, z0 + 0.34 * long), QI)):
            parts.append((what, tuple(max(4, round(v)) for v in size), at, rot, fur(len(parts)), False))
        for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            if asleep:
                parts.append(("Paw%d" % i, (round(0.44 * half), round(0.13 * tall), round(0.26 * long)), (sx * 0.86 * half, 0.07 * tall, z0 + sz * 0.24 * long + 0.10 * long), q_axis("y", sx * 12), fur(i), False))
            else:
                parts.append(("Leg%d" % i, (round(0.46 * half), round(0.44 * tall), round(0.17 * long)), (sx * 0.52 * half, 0.22 * tall, z0 + sz * 0.23 * long), QI, fur(i), False))
        if not asleep:
            for s in (-1, 1):
                parts.append(("Eye%d" % s, (8, 6, 3), (s * 0.22 * half, 0.78 * h, z0 + 0.485 * long), QI, ember(VOID, 5, 0.95, 0.2), True))
    else:
        _IN[key] = None
        return None
    root, turn = Node("Root"), Node("Turn", rot=q_axis("y", -90))
    root.add(turn)
    for what, size, at, rot, paint, glow in parts:
        turn.add(Node(what, pivot=at, rot=rot, shape=Shape("box", size, painter=paint, shading="fullbright" if glow else "flat")))
    atlas, w, h_ = B.pack_atlas([root], width=512)
    _IN[key] = M.F3.Model(B.to_json([root]), atlas)
    return _IN[key]
