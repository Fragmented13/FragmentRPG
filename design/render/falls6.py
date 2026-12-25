"""How the great ones fall, what makes them angry, and a land's farewell (Dec 24, 2026, second round): the pieces of rpg/moments.json that belong to one
boss each. A fall has one strong idea, and it is the boss's own: what it did all fight comes back on it. moments6.py takes them in (its PLAYS), looks at them
and writes them into the pack:

    python3 moments6.py look Belly_Bursts[,...] [out.png] [frames]        python3 moments6.py export Belly_Bursts

A piece stands at the body's feet, its +Z to the eye. Its frames are the body's own time: when the scene slows time, both are slowed (stage: PieceCue, Board).
"""
import math

import numpy as np

import blows6 as W
import hawk5 as H
import moments6 as M
from blocky import q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403
from blows6 import branches, drawn_in, hole, spread, splash
from moments6 import BRASS, CRIMSON, GREEN, IVORY, MOSS_, dusted, q_rot_, rooted, shaken, timber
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
        return 0.42 + 0.20 * out(clamp((f - 2) / 9.0), 2) + 0.20 * out(clamp((f - 17) / 9.0), 2) + 0.30 * out(clamp((f - 31) / 9.0), 2) + 0.035 * math.sin(1.7 * f) * ease(24, 40, f)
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
                a.under(a.stroke(0.30 * math.cos(b), 0.30 * math.sin(b), far * math.cos(b), far * math.sin(b), 0.020, 0.030 + 0.022 * i), 0.86, LIT)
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
        a = Art(3.8, 3.8, 28)
        k = (0.45, 0.75, 0.95, 1.0)[i]
        a.cut_star(0, 0, 15, 1.75 * k, 1.05 * k, MOSS, 0.40, 0.52, 0.4, 0.7, 0.5, 11, rim=2)
        for m in range(9):
            b = TAU * m / 9 + 0.5
            a.dot(1.62 * k * math.cos(b + 0.2 * m), 1.62 * k * math.sin(b + 0.2 * m), 2 + m % 2, 0.5, MOSS)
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
    W.drops(r, 7, tuple(mid + np.array((0, 0, 18))), seed + 60, MOSS, bursts, life=38)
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
    path = [np.array((26.0, 62.0)), np.array((58.0, 100.0)), np.array((34.0, 140.0)), np.array((-14.0, 156.0))]            # over the grass: x, z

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
        a.cut_star(0, 0, 4 + 2 * (t == 1), 0.30 + 0.44 * out(q, 1.5), 0.13 * (1 - 0.7 * q), GOLD, 0.98 - 0.25 * q, 1.0 - 0.6 * q, 0.4 + 0.2 * t, 1.6, 0.3, 5)
        star.append(a)
    for i, (t0, at) in enumerate(((off - 2, (0, 128, 22)), (lies + 4, (path[3][0] + 14, 30, path[3][1] + 16)))):
        r.sprite("Glint%d" % (i + 1), star, lambda f, t0=t0, at=at: None if f < t0 or f >= t0 + 12 else (np.array(at, float), 24.0 * (f - t0) / 12, 1.5 if t0 < lands else 0.9), lambda f, t0=t0: min(3, (f - t0) // 3), like="Glint1" if i else None, glow=True, dense=36)
    dusted(r, [(p0[0] - 8, 6, p0[1]), (p0[0] + 10, 6, p0[1] + 4), (p0[0], 6, p0[1] + 12)], [lands, lands + 1, lands + 2], seed + 9, SMOKE, 0.42, (0.5, 0.8), 1.2, name="Puff")
    dusted(r, [(74 * math.cos(b), 9, 62 * math.sin(b)) for b in (0.1, 1.0, 2.1, 3.0, 3.9, 5.2)], [66, 68, 67, 69, 66, 68], seed + 12, SMOKE, 0.66, (0.8, 1.2), 2.4, name="Fall")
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
    parts = ((27, 62), (22, 60), (15, 46))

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
    for i in range(8):                                                           # its petals: red at the tip of the bud, then brown, and down
        b = TAU * i / 8 + 0.2
        drop = 88 + 5 * ((i * 3) % 8)
        for dead in (0, 1):
            def way(f, i=i, b=b, drop=drop, dead=dead):
                if (f < shut - 4) or (f >= drop - 8) != bool(dead) or f > drop + 62:
                    return None
                s = out(clamp((f - shut + 4) / 12.0), 2)
                y = 146 + 5 * (i % 2)
                lean_ = 30 - 12 * (i % 2) + 6 * ease(shut, drop, f)
                if f < drop:
                    return np.array((19 * math.cos(b), y, 19 * math.sin(b))), q_mul(q_axis("y", 90 - math.degrees(b)), q_axis("x", lean_)), s
                g = f - drop
                x = 19 + 0.62 * g
                return np.array((x * math.cos(b) + 8 * math.sin(0.13 * g + i), max(2.0, y - 0.9 * g - 0.028 * g * g), x * math.sin(b) + 8 * math.cos(0.11 * g + i))), q_mul(q_axis("y", 90 - math.degrees(b) + 4 * g), q_axis("x", lean_ + 40 * math.sin(0.12 * g))), max(0.03, 0.9 * (1 - ease(48, 62, g)))
            r.block("%s%d" % ("Brown" if dead else "Petal", i + 1), (19, 24, 4), chunk(DEAD if dead else ROSE, seed + 14, 0.10 if not dead else -0.02), way, like=("Brown1" if dead else "Petal1") if i else None)
    bloom = 150
    stem = [((5, 34, 5), chunk(LEAF, seed + 50, 0.0), (0, 17, 0), QI), ((16, 3, 9), chunk(LEAF, seed + 51, 0.10), (9, 14, 0), q_axis("z", 24)), ((13, 13, 13), chunk(ROSE, seed + 52, 0.12), (0, 39, 0), q_axis("y", 45))]
    for i in range(5):
        q = q_axis("y", 72 * i)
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
    dusted(r, [(58 * math.cos(TAU * i / 6 + 0.2), 14, 58 * math.sin(TAU * i / 6 + 0.2)) for i in range(6)], [142, 146, 150, 144, 152, 148], seed + 60, tones("#2a1e20", "#574739", "#80694e", "#ab9570", "#d6c69c", "#f6eed4", "#ffffff"), 0.60, (0.8, 1.1), 1.4)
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
        x, z = 16 * out(u, 2), 44 + 60 * out(u, 1.8)
        if f <= hops[0][0]:
            y = 112 - 96 * ((f - drop) / 17.0) ** 1.8
        else:
            y = 16 + M.bounces(f - drop, tuple((a - drop, h) for a, h in hops)) if f < hops[-1][0] else 16
        beat = sum(k * math.exp(-((f - t) / 5.0) ** 2) for t, k in ((94, 0.30), (103, 0.16), (116, 0.22), (132, 0.12)))
        return np.array((x, y - 40 * ease(ends - 4, ends + 8, f), z)), q_mul(q_axis("x", 300 * out(u, 1.7)), q_axis("z", 40 + 70 * out(u, 1.7))), beat
    for k, size in enumerate(((30, 24, 24), (24, 30, 24), (24, 24, 30))):
        r.block("Heart%d" % (k + 1), size, ember(HOT, seed + 30 + k, 0.96, 0.44), lambda f: None if core(f) is None or f >= cold else (core(f)[0], core(f)[1], (1 + core(f)[2]) * (1 - 0.06 * ease(100, cold, f))), glow=True)
        r.block("Stone%d" % (k + 1), size, chunk(SOOT, seed + 33 + k, 0.02, 0.05, 0.10, 0.2, HOT if k == 0 else None, -0.10), lambda f: None if core(f) is None or f < cold else (core(f)[0], core(f)[1], 0.94))
    r.sprite("Last1", smoke(SOOT, seed + 40, 0.40, 3), drifts((16, 34, 106), (0.05, 0.9, 0), seed + 41, cold, 52, 1.0, 0.04, 0.10), stage(cold, 52, (0.10, 0.36, 0.56, 0.74, 0.88)))
    r.sprite("Last2", smoke(SOOT, seed + 40, 0.40, 3), drifts((16, 34, 106), (-0.10, 0.9, 0), seed + 42, cold + 12, 44, 0.8, 0.04, 0.10), stage(cold + 12, 44, (0.10, 0.36, 0.56, 0.74, 0.88)), like="Last1")
    for i in range(8):
        b = spread(8, i, seed + 11)
        r.block("Coal%d" % (i + 1), ((8, 8, 8), (6, 6, 6))[i % 2], ember(HOT, i % 2, 0.86, 0.36), thrown((14 * math.cos(b), 112, 40), (3.4 * math.cos(b), rnd(i, seed + 12, 1.0, 4.8), 1.4 + 1.8 * abs(math.sin(b))), seed + 13 + i, bursts + i % 4, 44), like="Coal%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    dusted(r, [(60 * math.cos(b), 8, 54 * math.sin(b)) for b in (0.2, 1.3, 2.2, 3.3, 4.4, 5.5)], [82, 84, 83, 85, 84, 82], seed + 50, SMOKE, 0.60, (0.7, 1.0), 2.2)
    return r


FALLS = {"Belly_Bursts": belly_bursts, "Crown_Rolls": crown_rolls, "Rose_Closes": rose_closes, "Fire_Goes_Out": fire_goes_out}
PLAYS = {**FALLS}
THINGS = {}
