"""The places the cards' pictures happen in (Dec 25, 2026): blocks of our own, painted at 64 texels to a block, and what is built of them: a wood at dusk, broken pillars, a cave
with crystals, snow, lava, a keep, the camp, the void. Put into a lens7.Stage; nothing of it goes into the pack.

    python3 sets7.py tiles [out.png]          every block's picture on one sheet
    python3 sets7.py place <name> [out.png]   a place as the lens sees it, with a post of a man's height in the middle
"""
import math
import os
import sys

import cv2
import numpy as np

import blocky as B
import fast3 as F3
import fast3 as F
import lens7 as L

PX = 64


def chance(seed):
    return np.random.default_rng(abs(int(seed)))


def hx(*s):
    return np.array([[int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for c in s], np.float32)


# seven tones each, dark to light; the shadows turn cool, the lights warm
RAMPS = {
    "grass": hx("10231f", "1b3f26", "2f622a", "4f8a30", "7cae3e", "aecb5c", "dfe99a"), "moss": hx("0d1c1a", "18331f", "2c5226", "4a742e", "73983c", "a3bd58", "d6e092"),
    "dusk": hx("0b1626", "122a33", "1d4338", "2f6040", "4f8450", "80a868", "bcd094"), "autumn": hx("2a0f1a", "57201c", "8d3c1c", "c4671f", "e8983a", "f8c768", "fff0b4"),
    "soil": hx("1a0f16", "33201d", "523625", "755033", "9a7046", "c09764", "e4c691"), "sand": hx("4a2a24", "7c4a33", "ae7845", "d3a25e", "ebc985", "f8e4b2", "fffbe2"),
    "stone": hx("131525", "272b3e", "414858", "616a77", "87909a", "b0b7bb", "dcdfda"), "warm": hx("231823", "43303a", "6a5150", "93766b", "b99c89", "d9c3ab", "f5e8d0"),
    "slate": hx("0b0d1c", "171c31", "283049", "3f4a63", "5e6b83", "8893a8", "bcc6d4"), "marble": hx("3b3650", "655f7a", "958fa4", "c0bcc8", "dfdde2", "f3f2f1", "ffffff"),
    "basalt": hx("08060d", "15101a", "261d28", "3a2e39", "54444e", "76636a", "a08d8e"), "lava": hx("4a0608", "8e1606", "d63d06", "fb7a14", "ffb53a", "ffe486", "fffbe0"),
    "snow": hx("4a5c94", "7a90c4", "a6bbe2", "cbdaf2", "e4edfb", "f5f9ff", "ffffff"), "ice": hx("0c2a63", "17539c", "2c86cf", "57b8ec", "96dcfa", "cdf2ff", "ffffff"),
    "bark": hx("120b12", "271a1c", "432e27", "634634", "876347", "ae875f", "d6b485"), "pale": hx("2c2630", "544a52", "82746f", "ae9d8d", "d2c4ad", "ebe1cb", "fffaea"),
    "oak": hx("1d0f12", "3f231b", "683d25", "925c31", "b98044", "dca763", "f7d695"), "ebony": hx("0a0710", "1a1220", "2f2130", "4a3443", "6a4d58", "917074", "c0a29a"),
    "leaf": hx("0b1f1c", "123a26", "20592c", "3a7f33", "65a43f", "9cc75a", "d9ec94"), "pine": hx("071a22", "0f2f31", "1a4a40", "2c684e", "4a8a62", "7cae80", "b9d3a6"),
    "rose": hx("33081f", "6d1432", "a82846", "d94d5e", "f3858a", "fcbab4", "fff0e6"), "violet": hx("0e0626", "220f4b", "3f1d80", "6636bb", "935fe6", "c29bff", "eedfff"),
    "void": hx("05030c", "0f0820", "1d1138", "302057", "4a367c", "6f57a6", "a08cd0"), "gold": hx("3a140c", "74340f", "b1641a", "e09a2c", "f8cb56", "ffea9c", "fffce0"),
    "bone": hx("2e2230", "5b484c", "8f7b6c", "c0ab8c", "e2d2b0", "f6edd4", "ffffff"), "iron": hx("0b0d18", "1b2030", "30394c", "4c586c", "707e90", "9eabb8", "d6dfe4"),
    "cloth": hx("240613", "4f0e1f", "851c2b", "b93634", "dd5b46", "f28d6a", "ffcfa6"), "blue": hx("080e2e", "122058", "1f3b8e", "3563c2", "5f94e6", "9ac4fa", "dcefff"),
    "steel": hx("1c2440", "46567c", "7f92b8", "b4c4de", "dfe8f5", "f6faff", "ffffff"), "storm": hx("0a2c4c", "12609c", "2fa4dc", "7fe0f4", "ccfaff", "f4ffff", "ffffff"), "mint": hx("06302e", "0f6a5e", "26ac84", "6fe0a6", "c0fad0", "f0fff2", "ffffff"),
    "light": hx("5a2e08", "a8640e", "e8a422", "ffd75a", "ffefa4", "fffbe0", "ffffff"), "blood": hx("22040e", "5a0a1c", "9c1526", "d8323a", "f56a5c", "ffb09a", "ffece0"), "mana": hx("081046", "102c82", "1854c4", "3488f0", "78c0ff", "c8e8ff", "ffffff"), "venom": hx("0e1f0c", "24461a", "4c7d22", "8fb82f", "cfe05a", "f3f7b0", "ffffff"),
    "fair": hx("4a1a20", "80392f", "b86644", "de9763", "f4c08c", "fcdcb4", "fff4e0"), "brown": hx("1a0a12", "381a1c", "5e3027", "874d38", "ae6e4e", "d49a76", "f4cfac"), "goblin": hx("0f1c10", "223a1a", "3f6426", "648f34", "92b84a", "c4da74", "f0f6b8"),
    "marsh": hx("0c1418", "1a2a26", "2f4433", "4c6340", "74834e", "a3a868", "d8d29a"), "water": hx("061426", "0b2a44", "124a68", "1f7390", "44a3b4", "8bd3d3", "dcf7ee"),
}


def tone(name, v):
    """A ramp by a height 0..1 (H, W) as a picture 0..255."""
    r = RAMPS[name] if isinstance(name, str) else name
    x = np.clip(v, 0, 1) * (len(r) - 1)
    i = np.minimum(x.astype(int), len(r) - 2)
    f = (x - i)[..., None]
    return r[i] * (1 - f) + r[i + 1] * f


# ------------------------------------------------------------------------------------------------ a tile's reliefs: each goes on over its edges
def field(n, cells, seed):
    """Smooth lumps, so many to a side."""
    rng = chance(seed)
    g = rng.random((cells, cells)).astype(np.float32)
    g = np.pad(g, 2, mode="wrap")
    k = n / cells
    big = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    a = int(round(2 * k))
    return np.clip(big[a:a + n, a:a + n], 0, 1)


def lumps(n, cells, seed, octaves=3):
    v, w, s = 0, 1.0, 0
    for k in range(octaves):
        v = v + field(n, min(n, cells * 2 ** k), seed + 31 * k) * w
        s += w
        w *= 0.55
    return v / s


def stones(n, count, seed, square=1.0, even=0.75):
    """A tile cut into stones: which one a texel is of, how far it is from the joint (texels), where it lies in it."""
    rng = chance(seed)
    side = int(round(math.sqrt(count)))
    gx, gy = np.meshgrid(np.arange(side), np.arange(side))
    p = (np.stack([gx.ravel(), gy.ravel()], 1) + 0.5 + (rng.random((side * side, 2)) - 0.5) * even) * n / side
    y, x = np.mgrid[0:n, 0:n] + 0.5
    best, second, who = np.full((n, n), 1e9), np.full((n, n), 1e9), np.zeros((n, n), int)
    off = np.zeros((n, n, 2))
    for i, (px, py) in enumerate(p):
        dx, dy = (x - px + n / 2) % n - n / 2, (y - py + n / 2) % n - n / 2
        d = np.maximum(abs(dx), abs(dy)) * square + np.hypot(dx, dy) * (1 - square)
        near = d < best
        second = np.where(near, best, np.minimum(second, d))
        off[near] = np.stack([dx, dy], -1)[near]
        who[near] = i
        best = np.where(near, d, best)
    return who, second - best, off


def per(who, seed, lo=0.0, hi=1.0):
    r = chance(seed).random(int(who.max()) + 1)
    return lo + (hi - lo) * r[who]


def quant(v, steps=11):
    return np.round(v * steps) / steps


def lit(h, k=1.0):
    """How the light from the upper left falls on a relief that goes on over its edges."""
    dx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
    dy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    return np.clip((-dx - 1.25 * dy) * k, -1, 1)


N = PX


def t_rock(ramp="stone", seed=1, count=5, base=0.46, joint=2.2, rough=1.0, seam=None):
    who, d, off = stones(N, count, seed, 0.55, 0.9)
    h = np.clip(d / 5.0, 0, 1) * 0.6 + lumps(N, 6, seed + 1) * 0.55 * rough + (off[..., 0] * per(who, seed + 2, -1, 1) + off[..., 1] * per(who, seed + 3, -1, 1)) * 0.022
    v = base + per(who, seed + 4, -0.10, 0.10) + lit(h, 0.42) * 0.36 + (lumps(N, 16, seed + 5, 2) - 0.5) * 0.20 * rough
    v = np.where(d < joint, v * 0.36 + 0.02, v)
    out = tone(ramp, quant(v, 17))
    if seam is not None:
        m = np.clip(1 - d / (joint * 1.4), 0, 1)
        hot = tone("lava", quant(0.30 + 0.62 * m + 0.2 * (lumps(N, 5, seed + 9) - 0.5), 9))
        out = np.where((d < joint * 1.05)[..., None], hot, np.where((d < joint * 2.0)[..., None], out * 0.55 + np.array([70, 12, 4]) * 0.45, out))
    return out


def t_brick(ramp="stone", seed=1, rows=4, base=0.50, mossy=0.0, worn=1.0):
    y, x = np.mgrid[0:N, 0:N]
    rh = N // rows
    r = y // rh
    wide = N // 2
    xx = (x + (r % 2) * wide // 2) % N
    who = r * 2 + xx // wide
    ex, ey = np.minimum(xx % wide, wide - 1 - xx % wide), np.minimum(y % rh, rh - 1 - y % rh)
    d = np.minimum(ex, ey) + (lumps(N, 12, seed) - 0.5) * 2.4 * worn
    h = np.clip(d / 3.0, 0, 1) + lumps(N, 8, seed + 1) * 0.7 * worn
    v = base + per(who, seed + 2, -0.13, 0.13) + lit(h, 0.5) * 0.30 + (lumps(N, 20, seed + 3, 2) - 0.5) * 0.22 * worn
    v = np.where(d < 0.9, v * 0.34, v)
    out = tone(ramp, quant(v, 17))
    if mossy:
        g = lumps(N, 5, seed + 7) + (1 - np.clip(d / 6, 0, 1)) * 0.22 + 0.10 * (y % rh < 4)
        m = g > 1.0 - mossy
        out = np.where(m[..., None], tone("moss", quant(0.34 + (lumps(N, 18, seed + 8, 2) - 0.4) * 0.8 + 0.12 * lit(g * 3, 0.7), 11)), out)
    return out


def t_grass(ramp="grass", seed=1, base=0.44, flowers=0):
    rng = chance(seed)
    v = base + (lumps(N, 5, seed) - 0.5) * 0.42
    y, x = np.mgrid[0:N, 0:N]
    out = np.array(v)
    for _ in range(260):                                        # blades: short strokes that lie over one another
        px, py, ln, k = rng.integers(0, N), rng.integers(0, N), rng.integers(3, 9), rng.uniform(-0.17, 0.26)
        lean = rng.choice([-1, 0, 0, 1])
        for j in range(ln):
            a, b = (px + (lean * j) // 3) % N, (py - j) % N
            out[b, a] = v[b, a] + k * (0.4 + 0.6 * j / ln)
        out[(py + 1) % N, px] = v[(py + 1) % N, px] - 0.16
    rgb = tone(ramp, quant(out, 15))
    for i in range(flowers):
        px, py, c = rng.integers(0, N), rng.integers(0, N), [(255, 244, 214), (255, 214, 92), (246, 160, 190)][i % 3]
        for dx, dy, k in ((0, 0, 1.0), (1, 0, 0.86), (0, 1, 0.80), (-1, 0, 0.94), (0, -1, 1.0)):
            rgb[(py + dy) % N, (px + dx) % N] = np.array(c) * k
        rgb[py, px] = (240, 150, 40)
    return rgb


def t_soil(ramp="soil", seed=1, base=0.42, pebbles=9, wet=0.0):
    v = base + (lumps(N, 6, seed) - 0.5) * 0.5 + lit(lumps(N, 14, seed + 1), 1.2) * 0.22
    rng = chance(seed)
    y, x = np.mgrid[0:N, 0:N]
    for _ in range(pebbles):
        px, py, r, k = rng.integers(0, N), rng.integers(0, N), rng.uniform(1.6, 3.8), rng.uniform(0.02, 0.2)
        dx, dy = (x - px + N / 2) % N - N / 2, (y - py + N / 2) % N - N / 2
        d = np.hypot(dx, dy * 1.25)
        v = np.where(d < r + 1, base - 0.24, v)
        v = np.where(d < r, base + 0.16 + k - 0.055 * (dx + dy), v)
    return tone(ramp, quant(v - wet, 15))


def t_bark(ramp="bark", seed=1, base=0.42, mossy=0.0):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    bend = (lumps(N, 4, seed) - 0.5) * 13
    u = (x + bend) / N * 7
    ridge = np.abs((u % 1) - 0.5) * 2
    broken = lumps(N, 9, seed + 1)
    cut = ((y / N * 5 + np.floor(u) * 0.37 + (broken - 0.5) * 0.8) % 1) < 0.10
    h = ridge ** 0.6 * 0.9 + broken * 0.6 - cut * 0.5
    v = base + (h - 0.8) * 0.36 + lit(h, 0.45) * 0.34 + (lumps(N, 24, seed + 2, 1) - 0.5) * 0.14
    out = tone(ramp, quant(v, 15))
    if mossy:
        m = lumps(N, 4, seed + 5) > 1 - mossy
        out = np.where(m[..., None], tone("moss", quant(0.36 + (lumps(N, 20, seed + 6, 2) - 0.45) * 0.9, 11)), out)
    return out


def t_leaves(ramp="leaf", seed=1, base=0.44, holes=0.24, size=6.5):
    """Leaves over leaves, with holes between them."""
    rng = chance(seed)
    y, x = np.mgrid[0:N, 0:N] + 0.5
    v, z = np.full((N, N), base - 0.30), np.zeros((N, N))
    seen = np.zeros((N, N), bool)
    count = int(150 * (6.5 / size) ** 2)
    for i in range(count):
        px, py, a, s, k = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, 6.28), size * rng.uniform(0.7, 1.25), i / count
        dx, dy = (x - px + N / 2) % N - N / 2, (y - py + N / 2) % N - N / 2
        u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        e = (u / s) ** 2 + (w / (s * 0.52)) ** 2 + 0.25 * np.abs(u / s) ** 3
        m = e < 1
        rim = e > 0.62
        t = base - 0.20 + 0.36 * k + rng.uniform(-0.07, 0.10) + 0.12 * np.clip(-dy / s, -1, 1) - 0.13 * rim + 0.10 * (np.abs(w) < 0.7)
        v = np.where(m, t, v)
        if k > holes:
            seen |= m
    rgb = tone(ramp, quant(v, 15))
    return np.dstack([rgb, np.where(seen, 255, 0)])


def t_planks(ramp="oak", seed=1, boards=4, base=0.48, across=False):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    w = N // boards
    who = (x // w).astype(int)
    e = np.minimum(x % w, w - 1 - x % w)
    grain = np.sin((x + (lumps(N, 3, seed) - 0.5) * 22 + who * 9.7) * 1.3 + np.sin(y / N * 6.283 + who) * 1.4)
    v = base + per(who, seed + 1, -0.13, 0.13) + grain * 0.055 + (lumps(N, 14, seed + 2) - 0.5) * 0.24
    cut = np.abs(y - per(who, seed + 3, 6, N - 6)) < 0.8
    v = np.where((e < 0.9) | cut, v * 0.36, np.where(e < 1.9, v + 0.10 * (x % w < 3) - 0.08 * (x % w > 3), v))
    out = tone(ramp, quant(v, 15))
    for i in range(boards):
        for yy in (int(N * 0.12), int(N * 0.88)):
            out[yy:yy + 2, i * w + w // 2:i * w + w // 2 + 2] = tone("iron", np.array([[0.7, 0.5], [0.4, 0.3]]))
    return np.rot90(out).copy() if across else out


def t_snow(seed=1, base=0.70, ramp="snow"):
    v = base + (lumps(N, 4, seed) - 0.5) * 0.36 + lit(lumps(N, 9, seed + 1), 0.9) * 0.12
    rng = chance(seed)
    v[rng.integers(0, N, 46), rng.integers(0, N, 46)] = 1.0
    return tone(ramp, quant(v, 21))


def t_ice(seed=1, base=0.40, ramp="ice", cracks=9):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    v = base + (lumps(N, 3, seed) - 0.5) * 0.42 + 0.10 * ((x + y * 0.6 + 40 * field(N, 2, seed + 3)) % 32 < 7)
    who, d, _ = stones(N, cracks, seed + 4, 0.0, 1.0)
    v = v + per(who, seed + 5, -0.06, 0.08)
    v = np.where(d < 1.0, v + 0.34, np.where(d < 2.2, v - 0.07, v))
    return tone(ramp, quant(v, 17))


def t_crystal(ramp="violet", seed=1, base=0.50):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    f = 0.16 * np.sign(np.sin(x / N * 6.283 * 1.5 + 0.7)) + 0.10 * np.sign(np.sin((x * 0.8 + y * 0.35) / N * 6.283 * 2))
    v = base + f + (lumps(N, 4, seed) - 0.5) * 0.22 - (y / N - 0.5) * 0.30
    v = np.where(((x * 1.0 + y * 0.5 + 60 * field(N, 2, seed + 1)) % 41) < 1.6, v + 0.30, v)
    return tone(ramp, quant(v, 13))


def t_cloth(ramp="cloth", seed=1, base=0.50, folds=3):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    f = np.sin(x / N * 6.283 * folds + (lumps(N, 2, seed) - 0.5) * 5)
    v = base + 0.24 * f + (((x + y) % 2) - 0.5) * 0.05 + (lumps(N, 10, seed + 1) - 0.5) * 0.14
    return tone(ramp, quant(v, 15))


def t_metal(ramp="iron", seed=1, base=0.50):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    streak = chance(seed).random(N)[:, None] * 0.14
    rust = lumps(N, 5, seed + 2)
    v = base + streak - 0.07 + (lumps(N, 6, seed) - 0.5) * 0.3
    e = np.minimum(np.minimum(x, y), np.minimum(N - 1 - x, N - 1 - y))
    v = np.where(e < 1, v * 0.5, np.where(e < 3, v + 0.16, v))
    out = tone(ramp, quant(v, 17))
    return np.where((rust > 0.70)[..., None], out * 0.55 + tone("autumn", quant(0.3 + (lumps(N, 16, seed + 3, 1) - 0.4) * 0.6, 9)) * 0.45, out)


def t_brass(ramp="gold", seed=1, base=0.56):
    """Metal that somebody polishes: nearly even, a few dents, no grain."""
    n = PX
    a, b = lumps(n, 3, seed), field(n, 9, seed + 4)
    v = base + 0.16 * (a - 0.5) + 0.05 * (b - 0.5)
    v = np.where(b < 0.13, v - 0.16, np.where(b > 0.90, v + 0.12, v))
    return tone(ramp, quant(v, 15))


def t_water(seed=1, base=0.30, ramp="water"):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    w = np.sin(y / N * 6.283 * 4 + (lumps(N, 3, seed) - 0.5) * 9)
    v = base + 0.10 * w + (lumps(N, 5, seed + 1) - 0.5) * 0.24
    v = np.where(w > 0.93, v + 0.34, v)
    return tone(ramp, quant(v, 13))


TILES = {
    "grass": lambda s: t_grass("grass", s), "meadow": lambda s: t_grass("grass", s, 0.48, 2 if s % 2 else 0), "dusk grass": lambda s: t_grass("dusk", s, 0.40), "dry grass": lambda s: t_grass("autumn", s, 0.46),
    "moss": lambda s: t_grass("moss", s, 0.40), "soil": lambda s: t_soil("soil", s), "mud": lambda s: t_soil("marsh", s, 0.30, 5), "sand": lambda s: t_soil("sand", s, 0.56, 4), "ash": lambda s: t_soil("basalt", s, 0.44, 8),
    "rock": lambda s: t_rock("stone", s), "boulder": lambda s: t_rock("stone", s, 1, 0.56, 1.0, 1.1), "pale boulder": lambda s: t_rock("warm", s, 1, 0.62, 1.0, 1.1), "warm rock": lambda s: t_rock("warm", s), "slate": lambda s: t_rock("slate", s, 6, 0.42), "red rock": lambda s: t_rock("autumn", s, 5, 0.36),
    "basalt": lambda s: t_rock("basalt", s, 6, 0.42), "ember rock": lambda s: t_rock("basalt", s, 6, 0.40, 2.0, 1.0, "lava"), "lava": lambda s: tone("lava", quant(0.52 + (lumps(N, 5, s) - 0.5) * 0.9, 9)),
    "brick": lambda s: t_brick("stone", s), "mossy brick": lambda s: t_brick("stone", s, 4, 0.46, 0.44), "warm brick": lambda s: t_brick("warm", s, 4, 0.52), "marble": lambda s: t_brick("marble", s, 2, 0.60, 0.0, 0.6),
    "dark brick": lambda s: t_brick("slate", s, 4, 0.40), "sandstone": lambda s: t_brick("sand", s, 3, 0.52), "void brick": lambda s: t_brick("void", s, 4, 0.44), "tile": lambda s: t_brick("slate", s, 2, 0.44, 0.10, 0.7),
    "bark": lambda s: t_bark("bark", s), "mossy bark": lambda s: t_bark("bark", s, 0.42, 0.42), "birch": lambda s: t_bark("pale", s, 0.62), "ebony": lambda s: t_bark("ebony", s),
    "leaves": lambda s: t_leaves("leaf", s), "dusk leaves": lambda s: t_leaves("dusk", s, 0.36), "autumn leaves": lambda s: t_leaves("autumn", s, 0.50), "pine leaves": lambda s: t_leaves("pine", s, 0.38, 0.24, 5.0), "rose leaves": lambda s: t_leaves("rose", s, 0.56),
    "planks": lambda s: t_planks("oak", s), "dark planks": lambda s: t_planks("ebony", s), "snow": lambda s: t_snow(s), "ice": lambda s: t_ice(s), "crystal": lambda s: t_crystal("violet", s), "blue crystal": lambda s: t_crystal("ice", s, 0.44),
    "gold crystal": lambda s: t_crystal("gold", s, 0.52), "red cloth": lambda s: t_cloth("cloth", s), "blue cloth": lambda s: t_cloth("blue", s), "gold cloth": lambda s: t_cloth("gold", s), "violet cloth": lambda s: t_cloth("violet", s, 0.42), "green cloth": lambda s: t_cloth("leaf", s, 0.46), "teal cloth": lambda s: t_cloth("mint", s, 0.36), "white cloth": lambda s: t_cloth("bone", s, 0.72), "dark cloth": lambda s: t_cloth("void", s, 0.40), "iron": lambda s: t_metal("iron", s),
    "gold": lambda s: t_metal("gold", s, 0.60), "brass": lambda s: t_brass("gold", s), "tin": lambda s: t_brass("steel", s, 0.46), "red tin": lambda s: t_brass("blood", s, 0.50), "bone": lambda s: t_rock("bone", s, 3, 0.62, 1.2, 0.6), "water": lambda s: t_water(s), "marsh water": lambda s: t_water(s, 0.26, "marsh"), "void": lambda s: t_rock("void", s, 5, 0.44), "void stone": lambda s: t_rock("void", s, 5, 0.40),
}
# what each is made of, for the lens
SORT = {"grass": "ground", "meadow": "ground", "moss": "ground", "dusk grass": "ground", "dry grass": "ground", "snow": "snow", "ice": "wet", "crystal": "glass", "blue crystal": "glass", "gold crystal": "glass", "iron": "steel", "gold": "gold", "brass": "gold", "tin": "steel", "red tin": "steel", "water": "wet", "marsh water": "wet", "marble": "wet",
        "tile": "wet"}
_TILES = {}


def tile(name, seed=0):
    """A block's picture, one of four of its kind."""
    key = (name, seed % 4)
    if key not in _TILES:
        a = np.asarray(TILES[name](11 + 17 * (seed % 4) + 7 * len(name)), np.float32)
        if a.shape[2] == 3:
            a = np.dstack([a, np.full(a.shape[:2], 255, np.float32)])
        _TILES[key] = np.ascontiguousarray(a.clip(0, 255).astype(np.uint8))
    return _TILES[key]


def sort_of(name):
    return SORT.get(name) or ("wood" if any(k in name for k in ("bark", "planks", "birch", "ebony")) else "leaf" if "leaves" in name else "cloth" if "cloth" in name else "stone")


# ------------------------------------------------------------------------------------------------ building
_FACES = [(k, np.array(n, float), np.array(c, float)) for k, (n, c) in B._BOX_FACES.items()]


def box(s, at, size, name, turn=None, seed=0, layer=None, mat=None, tint=None, tex=None, only=None, **o):
    """One block of any size (blocks), its middle at a place, painted at 64 texels to a block."""
    size = np.asarray(size, float)
    turn = np.eye(3) if turn is None else turn
    full = o.pop("full", mat == "light")
    v, n, l = [], [], []
    rng = np.random.default_rng(int(abs(hash((round(at[0], 2), round(at[1], 2), round(at[2], 2), seed))) % (1 << 31)))
    a = tex if tex is not None else tile(name, seed)
    for k, nn, c in _FACES:
        if only and k not in only:
            continue
        v.append((c * size / 2) @ turn.T * PX)
        n.append(nn @ turn.T)
        w, h = (size[2], size[1]) if k in ("left", "right") else (size[0], size[2]) if k in ("top", "bottom") else (size[0], size[1])
        tw, th = max(2, min(a.shape[1], round(w * PX))), max(2, min(a.shape[0], round(h * PX)))
        l.append((int(rng.integers(0, a.shape[1] - tw + 1)), int(rng.integers(0, a.shape[0] - th + 1)), tw, th))
    with s.use(mat or sort_of(name), layer, **o):
        s.faces((np.array(v), np.array(n), np.array(l, np.float32), np.full(len(v), F3.FULL if full else 0, np.uint8)), a, at=at, tint=tint)


def pane(w, h, seed=1, ramp="ice", deep=0.20, cracks=5, rim=2.6, frost=0.5):
    """A side of a block of clear ice: dark where one looks into it, white where it has cracked, along its edges and where frost has grown over its corners."""
    key = ("pane", w, h, seed, str(ramp), deep, cracks, rim, frost)
    if key in _TILES:
        return _TILES[key]
    rng = chance(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    n = cloudy(x / 11 + seed, y / 11, seed) * 0.6 + cloudy(x / 4.5, y / 4.5 + seed, seed + 1) * 0.4
    v = deep + 0.16 * (n - 0.5) + 0.10 * (((x * 0.8 + y * 0.5 + 23 * seed) % 57) < 15) + 0.12 * np.clip(1 - e / 12, 0, 1)
    for _ in range(cracks):                                        # a crack: a line that turns at its knots, a finer one off it
        px, py, a = rng.uniform(0.1, 0.9) * w, rng.uniform(0.1, 0.9) * h, rng.uniform(0, 6.283)
        for k in range(int(rng.integers(3, 6))):
            ln = rng.uniform(0.10, 0.26) * max(w, h)
            qx, qy = px + ln * math.cos(a), py + ln * math.sin(a)
            t = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / (ln * ln), 0, 1)
            d = np.hypot(x - px - t * (qx - px), y - py - t * (qy - py))
            v = np.where(d < 0.75, 0.93, np.where(d < 2.0, np.maximum(v, 0.42), v))
            px, py, a = qx, qy, a + rng.uniform(-0.9, 0.9)
    corner = np.minimum(np.hypot(x, y), np.minimum(np.hypot(w - x, y), np.minimum(np.hypot(x, h - y), np.hypot(w - x, h - y))))
    f = np.clip(1 - corner / (0.42 * min(w, h)), 0, 1) * frost * 1.5 + np.clip(1 - (h - y) / (0.16 * h), 0, 1) * frost + (n - 0.5) * 0.9
    v = np.where(f > 0.42, np.maximum(v, 0.62 + 0.3 * (n - 0.3)), v)
    v = np.where(e + (n - 0.5) * 2.4 < rim, 0.95 - 0.12 * n, v)
    for _ in range(int(w * h / 900)):
        bx, by = int(rng.integers(3, w - 3)), int(rng.integers(3, h - 3))
        v[by, bx] = 0.90
    _TILES[key] = np.ascontiguousarray(np.dstack([tone(ramp, quant(v, 21)), np.full((h, w), 255)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def iceblock(s, at, size, turn=None, seed=1, layer=3, ramp="ice", texel=48, **o):
    """A block of clear ice (lens7: what is white in a pane hides what is behind it)."""
    turn = np.eye(3) if turn is None else turn
    size = np.asarray(size, float)
    o = dict(dict(through=0.94, frost=0.0, relief=0.30, edge=1.0, tr=0.90, tg=0.97, tb=1.0, bend=1.07, shine=0.09, rough=0.14), **o)
    look = {k: o.pop(k) for k in ("deep", "cracks", "rim") if k in o} | ({"frost": o.pop("rime")} if "rime" in o else {})
    for i, (k, n, c) in enumerate(_FACES):
        w, h = (size[2], size[1]) if k in ("left", "right") else (size[0], size[2]) if k in ("top", "bottom") else (size[0], size[1])
        t = pane(max(8, int(w * texel)), max(8, int(h * texel)), seed * 7 + i, ramp, **look)
        with s.use("ice", layer, cast=True, **o):
            s.faces(((c * size / 2 @ turn.T * PX)[None], (n @ turn.T)[None], np.array([[0, 0, t.shape[1], t.shape[0]]], np.float32), np.zeros(1, np.uint8)), t, at=at)


class Land:
    """Blocks in a grid: put them in, then lay() them into a stage, only the faces that can be seen."""

    def __init__(self, seed=1):
        self.at, self.seed = {}, seed
        self.rng = chance(seed)

    def put(self, x, y, z, name, top=None):
        self.at[(int(x), int(y), int(z))] = (name, top)

    def fill(self, x0, x1, y0, y1, z0, z1, name, top=None):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.put(x, y, z, name, top)

    def ground(self, x0, x1, z0, z1, high, name, top=None, deep=2):
        """A floor whose height at a place is high(x, z)."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                h = int(round(high(x, z)))
                for y in range(h - deep, h + 1):
                    self.put(x, y, z, name, top if y == h else None)

    def lay(self, s, layer=0, origin=(0, 0, 0), size=1.0, turn=None, tint=None):
        """origin: where the corner of the cell 0, 0, 0 lies; its floor is at y = 0 (a block of height 0 has its top at 0)."""
        turn = np.eye(3) if turn is None else turn
        groups = {}
        for (x, y, z), (name, top) in self.at.items():
            cut = "leaves" in name
            for k, n, c in _FACES:
                other = self.at.get((x + int(n[0]), y + int(n[1]), z + int(n[2])))
                if other and (not ("leaves" in other[0]) or cut and other[0] == name and (x + y + z) % 3):
                    continue
                kind = top if top and k == "top" else name
                h = (x * 7349 ^ z * 9151 ^ y * 3119 ^ self.seed) & 1023
                g = groups.setdefault((kind, h % 4), ([], [], []))
                g[0].append(((np.array((x + 0.5, y - 0.5, z + 0.5)) + c / 2) * size) @ turn.T * PX)
                g[1].append(n @ turn.T)
                g[2].append(0.90 + 0.20 * ((h >> 2) % 7) / 6)
        for (kind, i), (v, n, t) in groups.items():
            m = len(v)
            with s.use(sort_of(kind), layer):
                k = np.array(t, np.float32)[:, None] * (np.ones(3, np.float32) if tint is None else np.asarray(tint, np.float32))
                s.faces((np.array(v), np.array(n), np.tile(np.array([0, 0, PX, PX], np.float32), (m, 1)), np.full(m, F3.TWO if "leaves" in kind else 0, np.uint8)), tile(kind, i), at=origin, tint=k)
        return self


def quad(s, at, wide, tall, tex, face=(0, 0, 1), roll=0.0, layer=6, mat="light", tint=None, full=True, cast=False, **o):
    """A flat drawing that looks a way (blocks); tex RGBA."""
    f = np.asarray(face, float) / np.linalg.norm(face)
    up = np.array((0, 1.0, 0)) if abs(f[1]) < 0.95 else np.array((0, 0, -1.0))
    r = np.cross(up, f)
    r /= np.linalg.norm(r)
    u = np.cross(f, r)
    c, q = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    r, u = r * c + u * q, u * c - r * q
    v = np.array([[-r * wide / 2 - u * tall / 2, r * wide / 2 - u * tall / 2, r * wide / 2 + u * tall / 2, -r * wide / 2 + u * tall / 2]]) * PX
    with s.use(mat, layer, cast=cast, **o):
        s.faces((v, f[None], np.array([[0, 0, tex.shape[1], tex.shape[0]]], np.float32), np.array([F3.TWO | (F3.FULL if full else 0)], np.uint8)), tex, at=at, tint=tint)


def strip(s, a, b, wide, tex, eye, layer=6, mat="light", tint=None, full=True, cast=False, **o):
    """A drawing drawn out from a to b (its left end at a, its right end at b), so wide, turned to the eye as far as it can be."""
    a, b, eye = (np.asarray(v, float) for v in (a, b, eye))
    u = (b - a) / 2
    n = np.cross(u, np.cross(eye - (a + b) / 2, u))
    n /= max(1e-9, np.linalg.norm(n))
    v = np.cross(n, u)
    v = v / np.linalg.norm(v) * wide / 2
    c = np.array([[-u - v, u - v, u + v, -u + v]]) * PX
    with s.use(mat, layer, cast=cast, **o):
        s.faces((c, n[None], np.array([[0, 0, tex.shape[1], tex.shape[0]]], np.float32), np.array([F3.TWO | (F3.FULL if full else 0)], np.uint8)), tex, at=(a + b) / 2, tint=tint)


def bolt(seed=1, w=256, h=64, ramp="storm", forks=3, thick=2.6):
    """A flash of lightning from the left end to the right: a white heart, a cold rim, a few arms that die away."""
    key = ("bolt", seed, w, h, str(ramp), forks, thick)
    if key in _TILES:
        return _TILES[key]
    rng = chance(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    heat = np.zeros((h, w), np.float32)

    def line(px, py, qx, qy, k):
        nonlocal heat
        ln = max(1e-3, math.hypot(qx - px, qy - py))
        t = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / (ln * ln), 0, 1)
        d = np.hypot(x - px - t * (qx - px), y - py - t * (qy - py))
        heat = np.maximum(heat, np.clip(1.30 - d / (thick * k), 0, 1.25) * (0.55 + 0.45 * k))
    n = max(5, w // 22)
    ys = [h / 2] + [h * (0.5 + float(np.clip(rng.normal(0, 0.17), -0.33, 0.33))) for _ in range(n - 1)] + [h / 2]
    xs = [w * i / n + (rng.uniform(-0.3, 0.3) * w / n if 0 < i < n else 0) for i in range(n + 1)]
    for i in range(n):
        line(xs[i], ys[i], xs[i + 1], ys[i + 1], 1.0)
    for _ in range(forks):
        i = int(rng.integers(1, n))
        px, py, k, up = xs[i], ys[i], 0.62, rng.choice([-1, 1])
        for _q in range(int(rng.integers(2, 5))):
            qx, qy = px + rng.uniform(8, 20), py + up * rng.uniform(3, 10)
            line(px, py, qx, qy, k)
            px, py, k = qx, qy, k * 0.72
    seen = heat > 0.12
    _TILES[key] = np.ascontiguousarray(np.dstack([tone(ramp, quant(0.16 + 0.84 * np.clip(heat, 0, 1) ** 0.8, 12)), np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def ring(n=128, seed=1, ramp="violet", r=0.80, thick=0.10, teeth=0, steps=11, broken=0.0):
    """A ring of light, seen whole: teeth: marks along it; broken: how much of it is missing."""
    key = ("ring", n, seed, str(ramp), r, thick, teeth, steps, broken)
    if key in _TILES:
        return _TILES[key]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    dx, dy = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2)
    q, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    wob = (cloudy(np.cos(a) * 3 + 9, np.sin(a) * 3 + 9, seed) - 0.5) * thick * 0.9
    heat = np.clip(1.30 - np.abs(q - r + wob) / (thick * 0.5), 0, 1.25)
    if teeth:
        t = np.abs(((a / (2 * math.pi) * teeth) % 1) - 0.5) * 2
        heat = np.maximum(heat, np.clip(1.2 - np.abs(q - r + 1.5 * thick) / (thick * 0.55), 0, 1.0) * (t > 0.62))
        heat = np.maximum(heat, np.clip(1.2 - np.abs(q - r + 2.5 * thick) / (thick * 0.22), 0, 1.0) * 0.8)
    if broken:
        heat *= cloudy(np.cos(a) * 4 + 3, np.sin(a) * 4 + 5, seed + 3) > broken
    seen = heat > 0.14
    _TILES[key] = np.ascontiguousarray(np.dstack([tone(ramp, quant(0.14 + 0.86 * np.clip(heat, 0, 1) ** 0.8, steps)), np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def slash(w=192, h=192, seed=1, ramp="steel", arc=150, thick=0.20, steps=12):
    """The track of a blade: a crescent, white along its outer edge, thinning to both ends, torn on the inside."""
    key = ("slash", w, h, seed, str(ramp), arc, thick, steps)
    if key in _TILES:
        return _TILES[key]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    dx, dy = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2)
    q, a = np.hypot(dx, dy), np.degrees(np.arctan2(-dy, dx))
    t = np.clip(np.abs(a) / (arc / 2), 0, 1)
    wide = thick * (1 - t ** 2.2)
    k = (0.96 - q) / np.maximum(wide, 1e-3)                        # 0 at the outer edge, 1 at the inner
    n = cloudy(np.degrees(np.arctan2(dy, dx)) / 5 + 40, q * 26, seed)
    seen = (k > 0) & (k < 1.0 - 0.75 * np.clip(n - 0.42, 0, 1) * 1.6) & (t < 1)
    v = np.clip(1.05 - k * 1.1 + (n - 0.5) * 0.3, 0.08, 1)
    _TILES[key] = np.ascontiguousarray(np.dstack([tone(ramp, quant(v, steps)), np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


# ------------------------------------------------------------------------------------------------ the die
def _ico():
    f = (1 + math.sqrt(5)) / 2
    v = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float)
    v /= np.linalg.norm(v[0])
    t = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return v, t


def side_of_die(number, ramp="gold", ink="gold", ink_at=0.10, n=72, seed=1, base=0.52, glow=False, rim=0.94, crack=0):
    """One side of a d20 as a texture laid askew (its triangle is where u + v <= 1): a worn rim, a field with its own stone, the number cut into it."""
    from PIL import Image, ImageDraw, ImageFont
    key = ("die", number, str(ramp), str(ink), ink_at, n, seed, base, rim, crack)
    if key in _TILES:
        return _TILES[key]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    u, v = x / n, 1 - y / n
    X, Y = u + 0.5 * v, v * 0.8660254                               # the place in a true triangle, its foot 1 long
    d = np.minimum(np.minimum(Y, 0.8660254 * X - 0.5 * Y), 0.8660254 * (1 - X) - 0.5 * Y)      # how far from the nearest edge
    g = cloudy(X * 9 + seed, Y * 9, seed) * 0.6 + cloudy(X * 23, Y * 23 + seed, seed + 1) * 0.4
    val = base + 0.20 * (g - 0.5) + 0.16 * (Y - 0.35) - 0.10 * (X - 0.5) + 0.07 * (((X * 1.3 + Y * 0.6 + seed * 0.37) % 0.33) < 0.07)
    val = np.where(d < 0.030, rim - 0.12 * g, np.where(d < 0.052, base - 0.34, val))
    rgb = tone(ramp, quant(val, 17))
    if crack:
        c = np.abs(cloudy(X * 4 + crack, Y * 4, crack) - 0.5)
        rgb = np.where((c < 0.022)[..., None], tone(ramp, np.full((n, n), 0.03)), np.where((c < 0.05)[..., None], tone(ramp, quant(np.full((n, n), 0.92), 9)), rgb))
    if number is not None:
        N_ = 512
        im = Image.new("L", (N_, N_), 0)
        dr = ImageDraw.Draw(im)
        text = str(number)
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 190 if len(text) == 1 else 158)
        dr.text((N_ * 0.5, N_ * (1 - 0.300)), text, font=f, fill=255, anchor="mm")
        if text in ("6", "9"):
            dr.rectangle([N_ * 0.42, N_ * 0.865, N_ * 0.58, N_ * 0.888], fill=255)
        a = np.asarray(im, np.float32) / 255
        m = cv2.remap(a, (X * N_).astype(np.float32), ((1 - Y) * N_).astype(np.float32), cv2.INTER_AREA) > 0.5
        e = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        rgb = np.where((e & ~m)[..., None], tone(ramp, quant(np.full((n, n), min(1.0, base + 0.36)), 9)), rgb)
        rgb = np.where(m[..., None], tone(ink, quant(ink_at + 0.10 * (g - 0.5), 21)), rgb)
    seen = u + v <= 1.0 + 0.6 / n
    _TILES[key] = np.ascontiguousarray(np.dstack([rgb, np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


NEXT = (8, 14, 2, 17, 11, 5, 19, 7, 16, 3, 13, 10, 1, 9, 18, 4, 12, 6, 15)


def d20(s, at, r=0.8, turn=None, show=20, ramp="gold", ink="gold", ink_at=0.10, mat="gold", layer=2, numbers=None, full=False, base=0.52, crack=0, only=None, burst_=0.0, tint=None, **o):
    """A d20 of our own: its number shown is on the side that looks at us before turn. ramp, ink, mat: one, or a function of a side's middle (x, y, z in -1..1); burst_: how far its sides
    have come apart, in shares of r."""
    v, t = _ico()
    c0 = v[list(t[0])].mean(0)
    z = c0 / np.linalg.norm(c0)
    y = v[t[0][2]] - c0
    y = y / np.linalg.norm(y)
    B_ = np.stack([np.cross(y, z), y, z])                           # its first side to us, the third corner up
    v = v @ B_.T
    turn = np.eye(3) if turn is None else turn
    order = sorted(range(20), key=lambda i: -v[list(t[i])].mean(0)[2])
    nums = {order[0]: show}
    rest = [k for k in (numbers or NEXT) if k != show]
    for i, k in zip(order[1:], rest + [20] * 20):
        nums[i] = k
    pick_ = lambda f, m: f(m) if callable(f) else f
    for i, tri in enumerate(t):
        A, B2, C = (v[k] for k in tri)
        m = (A + B2 + C) / 3
        # the corner that is highest is the number's top
        k = int(np.argmax([A[1], B2[1], C[1]]))
        A, B2, C = ((B2, C, A), (C, A, B2), (A, B2, C))[k]
        if only and not only(m):
            continue
        n = np.cross(B2 - A, C - A)
        if n @ m < 0:
            A, B2 = B2, A
            n = -n
        n /= np.linalg.norm(n)
        tex = side_of_die(nums[i], pick_(ramp, m), pick_(ink, m), pick_(ink_at, m), seed=i + 1, base=base, crack=crack + i if crack else 0)
        off = m * burst_
        quad_ = np.array([[A + off, B2 + off, B2 + C - A + off, C + off]]) * r * PX
        with s.use(pick_(mat, m), layer, cast=True, **o):
            s.faces((quad_ @ turn.T, (turn @ n)[None], np.array([[0, 0, tex.shape[1], tex.shape[0]]], np.float32), np.array([(F3.FULL if full else 0) | (F3.TWO if burst_ else 0)], np.uint8)), tex, at=at, tint=tint)


def clover(n=96, seed=1, ramp="grass", leaves=4):
    """A leaf of clover, drawn: so many hearts round a stalk, a pale line down each, a pale bow across."""
    key = ("clover", n, seed, str(ramp), leaves)
    if key in _TILES:
        return _TILES[key]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    dx, dy = (x - n / 2) / (n / 2), (n * 0.46 - y) / (n / 2)
    v, seen = np.zeros((n, n), np.float32), np.zeros((n, n), bool)
    st = (np.abs(dx - 0.10 * np.sin((dy + 1) * 3) * (dy < 0)) < 0.045) & (dy < 0) & (dy > -0.98)
    v, seen = np.where(st, 0.42, v), seen | st
    for i in range(leaves):
        a = 2 * math.pi * i / leaves + math.pi / leaves
        u, w = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        q = u / 0.86
        half = 0.52 * np.sin(np.clip(q, 0, 1) ** 0.72 * math.pi * 0.80) ** 0.8
        notch = q > 0.98 - 0.26 * np.clip(1 - np.abs(w) / 0.20, 0, 1)
        m = (q > 0.02) & (np.abs(w) < half) & ~notch
        e = np.minimum((half - np.abs(w)) / 0.10, 1) * np.clip((0.99 - q) / 0.08, 0, 1)
        t = 0.50 + 0.16 * dy - 0.08 * dx + 0.20 * (np.abs(np.abs(q) - 0.58 - 0.24 * np.abs(w)) < 0.05) + 0.16 * (np.abs(w) < 0.022) + 0.12 * (cloudy(x / 6, y / 6, seed + i) - 0.5) - 0.24 * (e < 0.7)
        v, seen = np.where(m, t, v), seen | m
    _TILES[key] = np.ascontiguousarray(np.dstack([tone(ramp, quant(v, 15)), np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def side_of_coin(ramp="gold", sign="die", n=48, seed=1):
    """A coin's face: a rim, a ring of dots, a sign (die, heart, sword or star) that stands out."""
    key = ("coin", str(ramp), sign, n, seed)
    if key in _TILES:
        return _TILES[key]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    dx, dy = (x - n / 2) / (n / 2), (n / 2 - y) / (n / 2)
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    oct_ = np.maximum(np.maximum(np.abs(dx), np.abs(dy)), (np.abs(dx) + np.abs(dy)) * 0.7071)
    v = 0.52 + 0.12 * (dy - dx) + 0.10 * (cloudy(x / 5, y / 5, seed) - 0.5)
    v = np.where(oct_ > 0.84, 0.80 + 0.14 * (dy - dx), np.where(oct_ > 0.76, 0.24, v))
    if sign == "die":
        m = np.abs(dx) * 0.88 + np.abs(dy) * 0.5 < 0.44
        m &= np.abs(dy) < 0.52
        q = (np.abs(dy - 0.06 - np.abs(dx) * -1.5 + 0.30) < 0.06) | (np.abs(dy + 0.20) < 0.05) & (np.abs(dx) < 0.36)
    elif sign == "heart":
        q = np.zeros_like(m := ((dx * 1.5) ** 2 + (dy * 1.45 + 0.10 - 0.72 * np.sqrt(np.abs(dx * 1.4))) ** 2 < 0.40))
    elif sign == "sword":
        m = (np.abs(dx) < 0.10) & (np.abs(dy) < 0.60) | (np.abs(dy + 0.26) < 0.08) & (np.abs(dx) < 0.34)
        q = np.zeros_like(m)
    else:
        m = r < 0.30 + 0.26 * np.abs(((a / (2 * math.pi) * 5 + 0.25) % 1) - 0.5) * 2
        q = np.zeros_like(m)
    e = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    v = np.where(e & ~m, 0.20, np.where(m, 0.90 - 0.16 * r, v))
    v = np.where(m & q, 0.34, v)
    seen = oct_ < 0.99
    _TILES[key] = np.ascontiguousarray(np.dstack([tone(ramp, quant(v, 15)), np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def t_skin(ramp="fair", seed=1, base=0.56):
    """Skin as blocks have it: nearly plain, darker toward its edges, a few lines."""
    n = PX
    v = base + 0.10 * (lumps(n, 3, seed) - 0.5) + 0.05 * (lumps(n, 12, seed + 5) - 0.5)
    y = (np.arange(n) + 0.5) / n
    return tone(ramp, quant(v + 0.05 * (0.5 - y)[:, None], 14))


def hand(s, at, turn, k=1.0, ramp="fair", sleeve="red cloth", shut=True, wrap=None, layer=5, trim="gold", seed=1, long_=1.0, left=False, spread=5.0, curl=16, glove=None, plate="iron", point=False):
    """A hand as large as one likes, of blocks: a fist whose knuckles look along +z with its back up, or an open one, palm up, its fingers along +z. The arm goes along -z.
    wrap: a cloth tied round it; glove: what a glove without fingers is of, plate: the piece of metal on its back; point: its first finger is out and its thumb up; left: the thumb is on the other side."""
    at, sd = np.asarray(at, float), (-1 if left else 1)
    key = ("skin", ramp, seed)
    if key not in _TILES:
        _TILES[key] = np.ascontiguousarray(np.dstack([t_skin(ramp, seed + i) for i in range(1)] + [np.full((PX, PX), 255.0)]).clip(0, 255).astype(np.uint8))
    tex = _TILES[key]

    def put(x, y, z, size, tilt=None, name=None, mat="skin", **o):
        box(s, at + turn @ np.array((x * sd, y, z)) * k, np.asarray(size, float) * k, name, turn if tilt is None else turn @ tilt, int(abs(x) * 90) + seed, layer, mat, tex=tex if name is None else None, **dict(dict(edge=0.7), **o))
    if shut:
        put(0, 0, 0, (0.98, 0.74, 0.70))
        put(0, -0.02, 0.34, (0.92, 0.60, 0.36), tint=(0.42, 0.34, 0.38))                         # the dark between the fingers
        for i in range(4):
            x, y = -0.378 + 0.252 * i, (0.0, 0.035, 0.02, -0.03)[i]
            if point and i == 0:                                     # this one shows somebody something
                for j in range(3):
                    put(x, 0.18 - 0.015 * j, 0.50 + 0.31 * j, (0.225 - 0.015 * j, 0.25 - 0.02 * j, 0.32))
                    put(x, 0.31 - 0.02 * j, 0.36 + 0.31 * j, (0.19, 0.05, 0.10))
                continue
            put(x, 0.17 + y, 0.45 + 0.04 * (i in (1, 2)), (0.205, 0.40, 0.27), F.about("x", 5 * (i - 1.5)))
            put(x, 0.36 + y, 0.40, (0.17, 0.10, 0.16), F.about("x", 24))                         # its knuckle
            put(x, -0.20, 0.42, (0.198, 0.34, 0.30))
            put(x, -0.42, 0.16 + 0.03 * (i in (1, 2)), (0.195, 0.20, 0.42), F.about("x", -4 * (i - 1.5)))
        if point:
            put(-0.52, 0.10, 0.16, (0.23, 0.30, 0.44), F.about("x", -52))
            put(-0.52, 0.42, 0.34, (0.21, 0.24, 0.36), F.about("x", -64))
        else:
            put(-0.17, -0.50, 0.40, (0.66, 0.21, 0.24), F.about("y", -14 * sd) @ F.about("z", 6 * sd))
            put(-0.50, -0.30, 0.02, (0.22, 0.34, 0.56), F.about("y", -10 * sd))
    else:
        put(0, 0, 0, (0.96, 0.28, 0.90))
        for i in range(4):
            x, a = -0.375 + 0.25 * i, (i - 1.5) * spread * sd
            tn = F.about("y", a) @ F.about("x", -curl)
            q = np.array((x * sd, 0.02, 0.44))
            for j, l in enumerate((0.36, 0.30)):
                t2 = tn @ F.about("x", -curl * 0.9 * j)
                c = q + t2 @ np.array((0, 0, l * 0.5))
                box(s, at + turn @ c * k, np.array((0.215 - 0.02 * j, 0.22 - 0.03 * j, l + 0.03)) * k, None, turn @ t2, i + 3 * j, layer, "skin", tex=tex, edge=0.7)
                q = q + t2 @ np.array((0, 0, l))
        tn = F.about("y", -46 * sd) @ F.about("x", -24)
        put(-0.60, 0.10, 0.10, (0.24, 0.24, 0.62), F.about("y", -40 * sd) @ F.about("x", -20))
    if glove:
        h = (0.80, 0.02) if shut else (0.36, 0.0)
        put(0, h[1], -0.07, (1.04, h[0], 0.50), None, glove, "cloth")
        put(0, h[1], 0.17, (1.06, h[0] + 0.03, 0.06), None, trim or glove, "gold" if trim else "cloth", edge=1.0)
        if plate and shut:
            put(0, 0.44, -0.06, (0.62, 0.09, 0.36), F.about("x", 3), plate, "gold" if plate == "gold" else "steel", edge=1.2)
            put(0, 0.49, -0.06, (0.20, 0.07, 0.20), F.about("y", 45), "gold" if plate != "gold" else "iron", "gold", edge=1.0)
    if wrap:
        for i in range(3):
            put(0.0, 0.01, -0.16 + 0.17 * i, (1.03 if shut else 1.0, 0.79 if shut else 0.33, 0.13), F.about("y", 7 * (i - 1)), wrap, "cloth")
        put(0.42, 0.30 if shut else 0.12, -0.32, (0.10, 0.34, 0.10), F.about("z", 34 * sd), wrap, "cloth")
    put(0, -0.01, -0.50, (0.74, 0.58, 0.36))
    if sleeve:
        put(0, 0, -0.76, (0.98, 0.80, 0.30), None, sleeve, "cloth")
        if trim:
            put(0, 0, -0.61, (1.02, 0.84, 0.08), None, trim, "gold", edge=1.0)
        put(0, 0, -0.90 - 0.85 * long_, (0.86, 0.70, 1.7 * long_), None, sleeve, "cloth")


def tower(s, at, turn=None, k=1.0, field_="blue cloth", trim="gold", sign="diamond", layer=2, seed=1, back="planks", glow=False):
    """A shield as high as a man (1.1 by 1.9 blocks at k=1), its face along +z: boards behind, a field, a frame with its rivets, a sign in the middle."""
    at, turn = np.asarray(at, float), np.eye(3) if turn is None else turn
    metal = "gold" if trim == "gold" else "steel"

    def put(x, y, z, size, name, tilt=None, mat=None, **o):
        box(s, at + turn @ np.array((x, y, z)) * k, np.asarray(size, float) * k, name, turn if tilt is None else turn @ tilt, seed + int(abs(x * 7 + y * 13)), layer, mat, **o)
    put(0, 0, -0.05, (1.06, 1.86, 0.08), back, edge=1.0)
    put(0, 0, 0.02, (0.96, 1.76, 0.10), field_, mat=None if "cloth" in field_ else sort_of(field_), edge=0.8)
    for x in (-0.52, 0.52):
        put(x, 0, 0.03, (0.13, 1.92, 0.17), trim, mat=metal, edge=1.2)
    for y in (-0.92, 0.92):
        put(0, y, 0.03, (1.16, 0.13, 0.18), trim, mat=metal, edge=1.2)
    put(0, 0.0, 0.07, (0.10, 1.72, 0.05), trim, mat=metal, edge=1.0)
    put(0, 0.0, 0.07, (0.94, 0.10, 0.05), trim, mat=metal, edge=1.0)
    for x in (-0.52, 0.52):
        for y in (-0.92, 0.92):
            put(x, y, 0.10, (0.19, 0.19, 0.14), "iron" if trim == "gold" else "gold", mat="steel" if trim == "gold" else "gold", edge=1.2)
    if sign == "diamond":
        put(0, 0, 0.13, (0.42, 0.42, 0.12), trim, about45, metal, edge=1.2)
        put(0, 0, 0.20, (0.22, 0.22, 0.08), "blue crystal" if trim == "gold" else "gold", about45, "glass" if trim == "gold" else "gold", **(dict(glow=0.8, from_=0.3, to=0.9) if glow else {}))
    elif sign == "boss":
        put(0, 0, 0.13, (0.46, 0.46, 0.14), trim, None, metal, edge=1.2)
        put(0, 0, 0.21, (0.28, 0.28, 0.10), trim, about45, metal, edge=1.2)


about45 = F.about("z", 45)


def number(text, ramp="lava", n=72, seed=1, rough=1.0, thick=0):
    """A number by itself, scratched: a drawing on nothing."""
    from PIL import Image, ImageDraw, ImageFont
    key = ("number", str(text), str(ramp), n, seed, rough, thick)
    if key not in _TILES:
        im = Image.new("L", (n * 4, n * 4), 0)
        t = str(text)
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", int(n * (3.6 if len(t) == 1 else 2.9)))
        ImageDraw.Draw(im).text((n * 2, n * 2), t, font=f, fill=255, anchor="mm")
        a = np.asarray(im, np.float32) / 255
        y, x = np.mgrid[0:n * 4, 0:n * 4].astype(np.float32)
        dx, dy = (cloudy(x / 22, y / 60, seed) - 0.5) * 7 * rough, (cloudy(x / 60, y / 18, seed + 3) - 0.5) * 9 * rough
        a = cv2.resize(cv2.remap(a, (x + dx).astype(np.float32), (y + dy).astype(np.float32), cv2.INTER_LINEAR), (n, n), interpolation=cv2.INTER_AREA)
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        g = cloudy(x / 9, y / 9, seed + 7)
        d = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
        rgb = tone(ramp, quant(0.35 + 0.10 * d + 0.25 * g, 12))
        _TILES[key] = np.ascontiguousarray(np.dstack([rgb, np.where(a > 0.5 + 0.12 * rough * (g - 0.5), 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def wing(s, at, turn=None, k=1.0, ramp="bone", left=False, open_=1.0, layer=5, glow=0.0, seed=1):
    """One wing of long feathers, its root at a place, its face along +z, to the right (left: to the left). open_: 1 wide open, 0 shut."""
    at, turn, sd = np.asarray(at, float), np.eye(3) if turn is None else turn, -1 if left else 1
    o = dict(glow=glow, from_=0.35, to=1.0, gives=0.6) if glow else {}
    wrist = np.array((0.78, 0.60)) * (0.45 + 0.55 * open_)           # the arm goes out and up; from its end the long feathers spread, along it the short ones hang
    for row, (n, long_, z, wide) in enumerate(((11, 1.42, 0.0, 0.22), (9, 0.86, 0.05, 0.20), (7, 0.48, 0.10, 0.19))):
        for i in range(n):
            f = i / (n - 1)
            a = 72 - (138 * f + 6 * row) * (0.35 + 0.65 * open_)
            l = long_ * (1.0 - 0.46 * f + 0.10 * math.sin(f * 9)) * k
            t = turn @ F.about("z", sd * (a - 90))
            q = wrist * (1 - f) + np.array((0.06, 0.04)) * f
            root = at + turn @ np.array((sd * q[0] * k, (q[1] + 0.12 * math.sin(math.pi * f)) * k, z * k))
            tex = pane(24, 96, 1 + (seed + i + row) % 5, ramp, 0.46 + 0.12 * row, 0, 1.6, 0.0)
            box(s, root + t @ np.array((0, l * 0.5, 0.004 * i)), (wide * k, l, 0.05 * k), None, t, i, layer, "cloth", tex=tex, edge=0.7, **o)
            box(s, root + t @ np.array((0, l + 0.045 * k, 0.004 * i)), (wide * 0.58 * k, 0.11 * k, 0.045 * k), None, t, i, layer, "cloth", tex=tex, edge=0.7, **o)
    for i in range(6):                                               # the arm itself
        f = i / 5
        q = wrist * f + np.array((0.04, 0.02)) * (1 - f)
        t = turn @ F.about("z", sd * (math.degrees(math.atan2(wrist[1], wrist[0])) + 16 * (0.5 - f)))
        box(s, at + turn @ np.array((sd * q[0] * k, (q[1] + 0.13 * math.sin(math.pi * f) + 0.03) * k, 0.15 * k)), (0.24 * k, 0.19 * k, 0.13 * k), None, t, i, layer, "cloth", tex=pane(24, 24, 2 + i % 2, ramp, 0.74, 0, 1.2, 0.0), edge=0.7, **o)


def coin(s, at, r=0.3, turn=None, layer=5, face=None, ramp="gold", mat="gold", **o):
    """A coin of eight sides, r its half."""
    turn = np.eye(3) if turn is None else turn
    face = side_of_coin(ramp) if face is None else face
    d = r * 0.18
    with s.use(mat, layer, **o):
        for z, f in ((d, 1), (-d, -1)):
            c = np.array([[(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]], float)
            if f < 0:
                c = c[:, [1, 0, 3, 2]]
            s.faces((c * PX @ turn.T, (turn @ np.array((0, 0, f), float))[None], np.array([[0, 0, face.shape[1], face.shape[0]]], np.float32), np.zeros(1, np.uint8)), face, at=at)
    w = r * 0.828
    for i in range(8):
        tn = turn @ F3.about("z", 45 * i)
        box(s, np.asarray(at, float) + tn @ np.array((0, r * 0.955, 0)), (w, r * 0.08, d * 2), "gold", tn, i, layer, mat, tex=None if ramp == "gold" else tile("iron"), **o)


# ------------------------------------------------------------------------------------------------ what grows and stands there
def tuft(ramp="grass", seed=0, tall=26, flower=None):
    key = ("tuft", str(ramp), seed, tall, flower)
    if key not in _TILES:
        rng = chance(100 + seed)
        a = np.zeros((40, 40, 4), np.uint8)
        for i in range(17):
            x, h, lean, k = rng.uniform(6, 34), int(rng.integers(tall // 2, tall + 10)), rng.uniform(-0.6, 0.6), rng.uniform(0.30, 0.62)
            for j in range(min(h, 39)):
                xx = int(round(x + lean * j * (0.5 + j / h)))
                w = 2 if j < h * 0.55 else 1
                for q in range(w):
                    if 0 <= xx + q < 40:
                        a[39 - j, xx + q] = (*tone(ramp, np.array(k - 0.14 + 0.34 * j / h - 0.08 * q)).astype(int), 255)
            if flower and i % 5 == 0 and 2 <= xx < 37 and 3 < h < 38:
                c = RAMPS[flower]
                for dx, dy, t in ((-1, 0, 5), (1, 0, 4), (0, -1, 6), (0, 1, 4), (0, 0, 3), (-2, 0, 4), (2, 0, 3), (0, -2, 5), (0, 2, 3)):
                    a[np.clip(39 - h + dy, 0, 39), np.clip(xx + dx, 0, 39)] = (*c[t].astype(int), 255)
                a[39 - h, xx] = (*RAMPS["gold"][5].astype(int), 255)
        _TILES[key] = np.ascontiguousarray(a)
    return _TILES[key]


def tufts(s, spots, ramp="grass", tall=0.62, flower=None, layer=1, seed=0, tint=None):
    """Grass where it is asked for: (x, y, z) feet."""
    for i, (x, y, z) in enumerate(spots):
        rng = chance(seed * 977 + i)
        t, k, d = tuft(ramp, int(rng.integers(0, 5)), flower=flower if i % 3 == 0 else None), tall * rng.uniform(0.75, 1.3), rng.uniform(0, 180)
        for a in (d, d + 90):
            quad(s, (x, y + k / 2 - 0.02, z), k, k, t, (math.sin(math.radians(a)), 0, math.cos(math.radians(a))), layer=layer, mat="leaf", full=False, cast=True, tint=tint)


def scatter(n, x, z, seed=1, y=0.0, keep=None):
    """n places on the ground between x = (x0, x1) and z = (z0, z1); keep(x, z): whether it may stand there."""
    rng = chance(seed)
    out = []
    for _ in range(n * 6):
        a, b = rng.uniform(*x), rng.uniform(*z)
        if keep is None or keep(a, b):
            out.append((a, y(a, b) if callable(y) else y, b))
        if len(out) == n:
            break
    return out


def tree(l, x, z, y=0, high=7, trunk="bark", leaves="leaves", wide=1, crown=3, seed=1):
    """A tree of blocks: a trunk so wide with roots, a crown of leaves in lumps."""
    rng = chance(seed)
    for h in range(high):
        for a in range(wide):
            for b in range(wide):
                l.put(x + a, y + h + 1, z + b, trunk)
    for a, b in ((-1, 0), (wide, 0), (0, -1), (0, wide)):
        if rng.random() < 0.7:
            l.put(x + a, y + 1, z + b, trunk)
    if leaves:
        for i in range(crown + 2):
            cx, cy, cz, r = x + rng.integers(-crown, crown + 1) * 0.8, y + high + rng.integers(-1, 2), z + rng.integers(-crown, crown + 1) * 0.8, rng.uniform(1.6, 2.6)
            for a in range(-3, 4):
                for b in range(-2, 3):
                    for c in range(-3, 4):
                        if (a / r) ** 2 + (b / (r * 0.75)) ** 2 + (c / r) ** 2 < 1 and rng.random() > 0.08:
                            p = (int(cx + a), int(cy + b), int(cz + c))
                            if p not in l.at:
                                l.put(*p, leaves)


def pine(l, x, z, y=0, high=9, trunk="ebony", leaves="pine leaves", snow=None, seed=1):
    for h in range(high):
        l.put(x, y + h + 1, z, trunk)
    for h in range(2, high + 2):
        r = max(0, (high + 1 - h) * 0.42 + (h % 2) * 0.7)
        for a in range(-4, 5):
            for c in range(-4, 5):
                if abs(a) + abs(c) <= r + 0.4 and (a or c or h > high):
                    l.put(x + a, y + h + 1, z + c, leaves)
                    if snow and (abs(a) + abs(c) > r - 1 or h > high):
                        l.put(x + a, y + h + 2, z + c, snow) if (x + a, y + h + 2, z + c) not in l.at else None


def pillar(l, x, z, y=0, high=6, name="warm brick", cap=True, broken=0, seed=1):
    """A square pillar two blocks thick, broken off above so high."""
    rng = chance(seed)
    for a in range(2):
        for b in range(2):
            top = high - (int(rng.integers(0, broken + 1)) if broken else 0)
            for h in range(top):
                l.put(x + a, y + h + 1, z + b, name)
    if cap:
        for a in range(-1, 3):
            for b in range(-1, 3):
                l.put(x + a, y + 1, z + b, name)
                if not broken:
                    l.put(x + a, y + high + 1, z + b, name)


def shards(s, at, n=7, r=0.5, high=(0.5, 1.6), name="blue crystal", seed=1, lean=26, layer=1, mat=None, wide=(0.12, 0.30), tint=None, **o):
    """Crystals that grow out of a place, each with a point; mat="light", glow=...: they give light of their own."""
    rng = chance(seed)
    for i in range(n):
        a, d = rng.uniform(0, 6.283), r * math.sqrt(rng.random())
        h, w = rng.uniform(*high) * (1 - 0.45 * d / max(r, 1e-3)), rng.uniform(*wide)
        tilt = lean * d / max(r, 1e-3) * rng.uniform(0.6, 1.2)
        t = F3.turned(math.degrees(a)) @ F3.about("x", tilt) @ F3.turned(rng.uniform(0, 90))
        foot = np.asarray(at, float) + (d * math.sin(a), -0.05, d * math.cos(a))
        up = t @ np.array((0, 1.0, 0))
        box(s, foot + up * h * 0.44, (w, h * 0.88, w), name, t, i, layer, mat, tint=tint, **o)
        p = t @ F3.turned(45) @ F3.about("x", 0)
        for k, (q, c) in enumerate(((0.74, 0.90), (0.42, 0.975))):
            box(s, foot + up * h * c, (w * q, h * 0.10, w * q), name, p if k else t, i + 1, layer, mat, tint=tint, **o)


def rubble(s, at, n=12, r=1.0, size=(0.10, 0.34), name="rock", seed=1, layer=1, flat=True):
    rng = chance(seed)
    for i in range(n):
        a, d, k = rng.uniform(0, 6.283), r * math.sqrt(rng.random()), rng.uniform(*size)
        t = F3.turned(rng.uniform(0, 90)) @ F3.about("x", rng.uniform(-22, 22)) @ F3.about("z", rng.uniform(-22, 22))
        box(s, np.asarray(at, float) + (d * math.cos(a), k * 0.34 if flat else rng.uniform(0, r), d * math.sin(a)), (k * rng.uniform(0.8, 1.4), k * rng.uniform(0.6, 1.0), k), name, t, i, layer)


# ------------------------------------------------------------------------------------------------ light that is drawn: fire, smoke, streaks (RGBA, whole or absent texels)
def warp(x, y, seed, k, cell):
    a, b = cloudy(x / cell, y / cell, seed) - 0.5, cloudy(x / cell + 19.7, y / cell + 7.3, seed + 5) - 0.5
    a2, b2 = cloudy(x / cell * 2.3, y / cell * 2.3, seed + 9) - 0.5, cloudy(x / cell * 2.3 + 3.1, y / cell * 2.3 + 11.9, seed + 13) - 0.5
    return x + k * (a + 0.5 * a2), y + k * (b + 0.5 * b2)


def fire(w=96, h=128, seed=1, tongues=5, ramp="lava", lean=0.0, hot=1.0, tight=1.0, steps=13):
    """Tongues of fire out of one foot: many tones, a dark red rim, scraps that have come loose above it."""
    key = ("fire", w, h, seed, tongues, str(ramp), lean, hot, tight, steps)
    if key in _TILES:
        return _TILES[key]
    rng = chance(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    up = 1 - y / h                                              # 0 at the foot, 1 above
    X, Y = warp(x + lean * w * up ** 1.4, y * 0.8, seed, 26 * up ** 0.8 + 3, 26)
    heat = np.zeros((h, w), np.float32)
    for i in range(tongues):
        c = w * (0.5 + (0 if tongues == 1 else (i / (tongues - 1) - 0.5) * 0.60) + rng.uniform(-0.03, 0.03))
        top = (0.96 - 0.55 * abs(c / w - 0.5) * 2 * rng.uniform(0.7, 1.2)) * (1 if i == tongues // 2 else rng.uniform(0.72, 0.98))
        half = w * rng.uniform(0.12, 0.17) * (1.5 if tongues < 3 else 1.0) / tight
        t = np.clip(up / top, 0, 1.4)
        prof = np.maximum(np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)), 0) ** 0.75 * (1 - 0.35 * t)
        d = np.abs(X - c - 0.10 * w * np.sin(t * 5 + i * 2.1) * t) / np.maximum(half * prof, 0.4)
        heat = np.maximum(heat, np.clip(1.25 - d, 0, 1.25) * np.clip(1.32 - t, 0, 1) ** 0.65)
    n = cloudy(X / 9, Y / 13 + seed, seed + 3) * 0.6 + cloudy(X / 4.5, Y / 6, seed + 4) * 0.4
    side = np.clip(np.minimum(x, w - x) / (0.10 * w), 0, 1)
    foot = np.clip((1.0 - ((x - w / 2) / (w * 0.46)) ** 2) * 1.9 - np.clip(1 - up / 0.10, 0, 1) * 1.1, 0, 1)
    heat = heat * (0.74 + 0.62 * n) * hot * side ** 0.5 * foot - 0.10 * up
    v = np.clip((heat - 0.20) / 0.92, 0, 1)
    scraps = (cloudy(X / 7, Y / 8, seed + 8) > 0.80) & (up > 0.45) & (heat > 0.02) & (heat < 0.28)
    seen = (heat > 0.24) | scraps
    v = np.where(scraps, np.maximum(v, 0.30), v)
    rgb = tone(ramp, quant(0.10 + 0.90 * v ** 0.85, steps))
    _TILES[key] = np.ascontiguousarray(np.dstack([rgb, np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def puff(n=64, seed=1, ramp="stone", low=0.30, high=0.92, steps=11, way=(-0.5, -0.8), count=11, thin=0.0):
    """A cloud of dust or smoke: heads over heads, each lit from above and to a side, its foot in shade."""
    key = ("puff", n, seed, str(ramp), low, high, steps, way, count, thin)
    if key in _TILES:
        return _TILES[key]
    rng = chance(seed)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    X, Y = warp(x, y, seed, 0.09 * n, n / 7)
    v, seen = np.zeros((n, n), np.float32), np.zeros((n, n), bool)
    heads = [(n / 2 + rng.normal(0, 0.17) * n, n * 0.54 + rng.normal(0, 0.11) * n, n * rng.uniform(0.13, 0.25)) for _ in range(count)]
    heads = [(min(max(a, r * 1.12 + 1), n - 1 - r * 1.12), min(max(b, r * 1.12 + 1), n - 1 - r * 1.12), r) for a, b, r in heads]
    for cx, cy, r in sorted(heads, key=lambda q: -q[2]):
        dx, dy = (X - cx) / r, (Y - cy) / r
        d = np.hypot(dx, dy)
        m = d < 1
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        s = 0.42 + 0.40 * (dx * way[0] + dy * way[1]) + 0.26 * z - 0.16 * (d > 0.86)
        v = np.where(m, s, v)
        seen |= m
    v += (cloudy(X / 5, Y / 5, seed + 2) - 0.5) * 0.16
    if thin:
        seen &= cloudy(X / 6, Y / 6, seed + 6) > thin
    rgb = tone(ramp, quant(low + (high - low) * np.clip(v, 0, 1), steps))
    _TILES[key] = np.ascontiguousarray(np.dstack([rgb, np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def burst(n=128, seed=1, ramp="lava", rays=13, core=0.20, thin=0.05, steps=12, reach=(0.55, 1.0)):
    """The star of a blow: rays of many lengths out of a white heart, a dark rim round each."""
    key = ("burst", n, seed, str(ramp), rays, core, thin, steps, reach)
    if key in _TILES:
        return _TILES[key]
    rng = chance(seed)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    dx, dy = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2)
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    heat = np.clip(1.35 - r / core, 0, 1.3)
    for i in range(rays):
        c = 2 * math.pi * (i + rng.uniform(-0.28, 0.28)) / rays
        ln = rng.uniform(*reach) * (1.0 if i % 2 else 0.80)
        d = np.abs((a - c + math.pi) % (2 * math.pi) - math.pi) * r
        t = np.clip(r / ln, 0, 1.2)
        half = thin * rng.uniform(0.7, 1.5) * np.clip(1 - t, 0, 1) ** 0.8 * (0.45 + 1.4 * np.clip(t * 3, 0, 1))
        heat = np.maximum(heat, np.clip(1.30 - d / np.maximum(half, 0.004), 0, 1.25) * np.clip(1.2 - 0.62 * t, 0, 1))
    heat *= np.clip((1 - r) * 8, 0, 1) ** 0.4
    seen = heat > 0.16
    rgb = tone(ramp, quant(0.12 + 0.88 * np.clip((heat - 0.14) / 0.78, 0, 1) ** 0.8, steps))
    _TILES[key] = np.ascontiguousarray(np.dstack([rgb, np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


def comet(w=192, h=64, seed=1, ramp="lava", strands=9, taper=0.75, steps=13):
    """What something that flies to the right draws behind it: strands that part and thin out to the left."""
    key = ("comet", w, h, seed, str(ramp), strands, taper, steps)
    if key in _TILES:
        return _TILES[key]
    rng = chance(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    back = 1 - x / w                                             # 0 at the head
    X, Y = warp(x * 0.7, y + 0.0, seed, 3 + 15 * back, 24)
    heat = np.zeros((h, w), np.float32)
    for i in range(strands):
        c, ln, half = h * (0.5 + float(np.clip(rng.normal(0, 0.13), -0.24, 0.24))), rng.uniform(0.45, 1.0), h * rng.uniform(0.05, 0.13)
        t = np.clip(back / ln, 0, 1.3)
        d = np.abs(Y - c - (c - h / 2) * 0.7 * t) / np.maximum(half * np.clip(1 - t, 0, 1) ** taper, 0.3)
        heat = np.maximum(heat, np.clip(1.25 - d, 0, 1.2) * np.clip(1.15 - t, 0, 1) ** 0.6)
    heat *= (0.72 + 0.62 * cloudy(X / 14, Y / 5, seed + 3)) * np.clip(np.minimum(y, h - y) / (0.12 * h), 0, 1) ** 0.5 * np.clip(((w - x) - 0.5 * h * (1 - np.sqrt(np.clip(1 - ((y - h / 2) / (h * 0.5)) ** 2, 0, 1)))) / 5.0, 0, 1) ** 0.5
    seen = heat > 0.22
    rgb = tone(ramp, quant(0.08 + 0.92 * np.clip((heat - 0.2) / 0.9, 0, 1) ** 0.85, steps))
    _TILES[key] = np.ascontiguousarray(np.dstack([rgb, np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    return _TILES[key]


# ------------------------------------------------------------------------------------------------ skies: light behind everything, H W 3
def gradient(shot, stops, sun=None, seed=1, clouds=0.0, cloud=(1, 1, 1)):
    """stops: [(height, colour)] with height 0 at the horizon of the picture's middle, 1 straight up, by the way each pixel looks. sun: (place or way, colour, how wide, how strong)."""
    h, w, c = shot.h, shot.w, shot.cam
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    d = c["ahead"][None, None] + ((x - c["cx"]) / c["focal"])[..., None] * c["right"] - ((y + c["y0"] - c["cy"]) / c["focal"])[..., None] * c["up"]
    d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    e = np.degrees(np.arcsin(d[..., 1])) / 90
    az = np.arctan2(d[..., 0], -d[..., 2])
    hs = np.array([a for a, _ in stops], float)
    cs = np.array([L.lin(k) if isinstance(k, str) else k for _, k in stops], float)
    out = np.stack([np.interp(e, hs, cs[:, i]) for i in range(3)], -1)
    if clouds:
        n = sum(cloudy(az * (3.0 * 2 ** k) + seed * 3.7, e * (16.0 * 2 ** k), seed + k) * 0.55 ** k for k in range(5)) / 2.0
        m = np.clip((n - (1.05 - clouds)) * 3.2, 0, 1)[..., None]
        shade = np.clip((n - 0.9) * 1.6 + 0.55, 0.2, 1.4)[..., None]
        col = L.lin(cloud) if isinstance(cloud, str) else np.asarray(cloud, float)
        out = out * (1 - m) + (col * shade) * m
    if sun is not None:
        at, col, wide, k = sun
        at = np.asarray(at, float)
        at = at / np.linalg.norm(at)
        ang = np.degrees(np.arccos(np.clip(d @ at, -1, 1)))
        col = L.lin(col) if isinstance(col, str) else np.asarray(col, float)
        out = out + col * (k * (np.exp(-(ang / wide) ** 2) + 0.22 * np.exp(-ang / (wide * 2.6))))[..., None]
    return out.astype(np.float32)


def calm(shot, dark, mid, light=None, at=(0.5, 0.52), reach=0.62, seed=1):
    """The ground a single thing stands before in a small picture: light behind it, dark to the edges, a few broad lumps."""
    h, w = shot.h, shot.w
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((x / w - at[0]) * w / h, y / h - at[1]) / reach
    n = (cloudy(x / w * 3.1 + seed, y / h * 3.1 + 7, seed) - 0.5) * 0.30 + (cloudy(x / w * 7 + seed, y / h * 7, seed + 1) - 0.5) * 0.14
    t = np.clip(1 - r + n, 0, 1)[..., None] ** 1.25
    a, b = L.lin(dark), L.lin(mid)
    out = a * (1 - t) + b * t
    if light is not None:
        k = np.clip(1 - r * 2.0 + n, 0, 1)[..., None] ** 1.5
        out = out + L.lin(light) * k * 0.6
    return out.astype(np.float32)


def moon(sky, shot, at, r, col="#dfe9ff", dark="#8fa6e0", seed=3, k=1.6, halo=0.5, step=None):
    """A moon as the game would have it, its rim in steps: at: its middle, shares of the picture; r: its half, share of the height."""
    h, w = shot.h, shot.w
    st = step or max(2, h // 60)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = (np.floor(x / st) + 0.5) * st, (np.floor(y / st) + 0.5) * st
    cx, cy, R = at[0] * w, at[1] * h, r * h
    d = np.hypot(X - cx, Y - cy) / R
    n = cloudy((X - cx) / R * 2.2 + 9, (Y - cy) / R * 2.2 + 4, seed) * 0.6 + cloudy((X - cx) / R * 5 + 2, (Y - cy) / R * 5 + 8, seed + 1) * 0.4
    a, b = L.lin(col), L.lin(dark)
    t = np.clip((n - 0.46) * 5, 0, 1) * 0.75 + np.clip((d - 0.80) * 3, 0, 1) * 0.5 + 0.35 * np.clip((X - cx + Y - cy) / R * 0.7, 0, 1)
    disc = (a[None, None] * (1 - np.clip(t, 0, 1)[..., None]) + b[None, None] * np.clip(t, 0, 1)[..., None]) * k
    m = (d < 1)[..., None]
    g = np.exp(-np.maximum(np.hypot(x - cx, y - cy) / R - 1, 0) * 2.6)[..., None] * halo
    return np.where(m, disc, sky + b * g).astype(np.float32)


def stars(shape, seed=1, many=1.0, step=2):
    """Stars as the game would have them, small squares of a few sizes: how bright each pixel is, 0..1."""
    h, w = shape
    rng = chance(seed)
    out = np.zeros((h, w), np.float32)
    for _ in range(int(46 * many * h * w / 600000.0)):
        x, y, k = int(rng.integers(0, w - 6)), int(rng.integers(0, h - 6)), rng.random() ** 2.2
        n = max(1, int(round(step * (0.6 + 1.3 * k))))
        out[y:y + n, x:x + n] = 0.35 + 0.65 * k
    return out


def cloudy(x, y, seed):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 2147483647) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535.0
    return (h(xi, yi) * (1 - fx) + h(xi + 1, yi) * fx) * (1 - fy) + (h(xi, yi + 1) * (1 - fx) + h(xi + 1, yi + 1) * fx) * fy


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    a = sys.argv[1:] or ["tiles"]
    if a[0] == "tiles":
        k, cols = 2, 10
        names = list(TILES)
        im = Image.new("RGB", (cols * 138 + 8, ((len(names) + cols - 1) // cols) * 156 + 8), (30, 32, 40))
        d = ImageDraw.Draw(im)
        for i, n in enumerate(names):
            t = Image.fromarray(tile(n, 0)).resize((128, 128), Image.NEAREST)
            im.paste(t, (8 + i % cols * 138, 8 + i // cols * 156), t)
            d.text((8 + i % cols * 138, 138 + i // cols * 156), n, fill=(240, 236, 220))
        out = a[1] if len(a) > 1 else "/tmp/tiles7.png"
        im.save(out)
        print(out, im.size)
