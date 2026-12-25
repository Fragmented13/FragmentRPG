"""Where the cards' pictures happen, and at what hour (Dec 25, 2026): each a function that puts a place of blocks (sets7.py) behind a scene of scenes7.py, and an hour that gives it its sky,
its light from afar and the painter's darks. Any place goes with any hour.

    hour(t, "dusk", sun=(0.4, 0.1, -1))            sky, sun or moon, the light of the air, the hues of the shadows
    wood(t, "pine", seed=3)                        and so on: PLACES has them all

    python3 places7.py <out.png> [place,...]       every place with somebody standing in it
"""
import math
import sys

import numpy as np

import fast3 as F
import sets7 as S


# ------------------------------------------------------------------------------------------------ hours
# sky: heights and colours; env: what the air gives (above, beside, below, how strong); far: a sun or a moon (the way it comes from, colour, how strong, how wide);
# fill: a second, from the other side; air: how thick, its colour; dark, rim: the painter's
HOURS = {
    "night": dict(sky=[(-1, "#16405a"), (0, "#3a8298"), (0.12, "#2a5890"), (0.35, "#1a2866"), (1, "#070a26")], cloud=("#34589a", 0.40), env=((0.05, 0.09, 0.22), (0.07, 0.14, 0.26), (0.02, 0.03, 0.05), 0.9), far=((-0.6, 0.7, -0.8), "#9ab8ff", 2.6, 3),
                  fill=((0.8, 0.4, 0.5), "#4a70d8", 0.5, 4), air=(0.035, (0.6, 0.85, 1.0)), stars=1.0, dark="#101048", rim="#9cc0ff"),
    "violet": dict(sky=[(-1, "#1a1a3a"), (0, "#5a4a92"), (0.12, "#3e327c"), (0.4, "#1a174e"), (1, "#070620")], cloud=("#5a4596", 0.40), env=((0.05, 0.05, 0.16), (0.09, 0.07, 0.20), (0.02, 0.03, 0.03), 0.8), far=((-0.8, 0.5, -0.8), "#9a86ff", 2.4, 3),
                   fill=None, air=(0.04, (0.95, 0.85, 1.0)), stars=1.2, dark="#160c40", rim="#a890ff"),
    "dusk": dict(sky=[(-1, "#f0a060"), (0, "#f09a58"), (0.08, "#d8685c"), (0.20, "#4c62ac"), (0.5, "#1c3f8a"), (1, "#102458")], cloud=("#b85a70", 0.45), env=((0.08, 0.18, 0.40), (0.14, 0.26, 0.42), (0.08, 0.06, 0.12), 0.7), far=((0.55, 0.32, -0.75), "#ffa860", 3.2, 2),
                 fill=((-0.7, 0.5, -0.7), "#4fb8ff", 1.4, 3), air=(0.035, (1.0, 0.80, 0.66)), stars=0.0, dark="#14144e", rim="#ffb070"),
    "gold": dict(sky=[(-1, "#f8d890"), (0, "#fbe0a0"), (0.10, "#c8dcb0"), (0.28, "#5cb0c0"), (0.7, "#2a78a8"), (1, "#1c4c88")], cloud=("#fff0c8", 0.45), env=((0.20, 0.34, 0.50), (0.40, 0.42, 0.40), (0.20, 0.16, 0.10), 0.62), far=((-0.75, 0.42, -0.35), "#ffd080", 4.6, 2),
                 fill=((0.8, 0.5, -0.5), "#7fd0ff", 1.0, 3), air=(0.03, (1.0, 0.90, 0.66)), stars=0.0, dark="#1c2458", rim="#ffe6a0"),
    "noon": dict(sky=[(-1, "#a8e4e8"), (0, "#a6e2f0"), (0.12, "#5cb8ea"), (0.4, "#2f86d8"), (1, "#1c4fa8")], cloud=("#ffffff", 0.52), env=((0.30, 0.50, 0.80), (0.46, 0.60, 0.72), (0.24, 0.28, 0.16), 0.62), far=((-0.55, 0.85, 0.30), "#fff0cc", 4.2, 1.5),
                 fill=((0.7, 0.4, -0.8), "#a0e0ff", 1.2, 3), air=(0.018, (0.8, 0.95, 1.0)), stars=0.0, dark="#1a2a70", rim="#ffffff"),
    "dawn": dict(sky=[(-1, "#ffd0a8"), (0, "#ffc8a8"), (0.10, "#f49aa0"), (0.24, "#a884c8"), (0.5, "#5a78c8"), (1, "#2c4a98")], cloud=("#ffd8c8", 0.48), env=((0.20, 0.24, 0.46), (0.42, 0.32, 0.36), (0.16, 0.12, 0.12), 0.7), far=((0.6, 0.30, -0.7), "#ffc090", 3.4, 2),
                 fill=((-0.7, 0.6, 0.2), "#a0b0ff", 0.9, 3), air=(0.04, (1.0, 0.84, 0.80)), stars=0.0, dark="#241a5a", rim="#ffd8b0"),
    "storm": dict(sky=[(-1, "#1e3c48"), (0, "#4a7c86"), (0.10, "#345e70"), (0.30, "#1c3850"), (1, "#0a1626")], cloud=("#0f2230", 0.72), env=((0.06, 0.12, 0.18), (0.10, 0.18, 0.22), (0.03, 0.04, 0.04), 0.9), far=((-0.5, 0.7, -0.7), "#9fe0f0", 1.7, 5),
                  fill=None, air=(0.05, (0.7, 0.92, 1.0)), stars=0.0, dark="#0a1838", rim="#a8f0ff"),
    "ember": dict(sky=[(-1, "#ff8a30"), (0, "#f0601c"), (0.07, "#a82c1c"), (0.20, "#5a1a2c"), (0.5, "#260f28"), (1, "#0e0818")], cloud=("#2a1018", 0.62), env=((0.10, 0.05, 0.10), (0.24, 0.08, 0.05), (0.40, 0.12, 0.03), 0.75), far=((0.6, 0.4, -0.8), "#ff7a30", 2.2, 4),
                  fill=((-0.7, 0.6, -0.5), "#7c6cff", 0.9, 4), air=(0.045, (1.0, 0.62, 0.42)), stars=0.0, dark="#1c0a34", rim="#ff9a50"),
    "aurora": dict(sky=[(-1, "#0e3a52"), (0, "#1f8a8c"), (0.10, "#2aa890"), (0.22, "#256a94"), (0.5, "#1a2468"), (1, "#070a28")], cloud=("#38d0a0", 0.44), env=((0.05, 0.14, 0.24), (0.06, 0.20, 0.24), (0.04, 0.07, 0.10), 0.9), far=((0.6, 0.7, -0.7), "#a0ffe0", 2.0, 4),
                   fill=((-0.8, 0.5, 0.2), "#6a8cff", 0.6, 4), air=(0.035, (0.6, 1.0, 0.95)), stars=1.4, dark="#0a1448", rim="#a8ffe4"),
    "void": dict(sky=[(-1, "#0a0418"), (0, "#4a1a86"), (0.10, "#341270"), (0.35, "#170a40"), (1, "#050210")], cloud=("#6a28b4", 0.42), env=((0.07, 0.04, 0.16), (0.12, 0.05, 0.24), (0.03, 0.01, 0.06), 0.85), far=((-0.7, 0.4, -0.8), "#b070ff", 2.4, 3),
                 fill=((0.8, 0.3, 0.3), "#4a5cff", 0.5, 4), air=(0.04, (0.85, 0.65, 1.0)), stars=1.8, dark="#10062e", rim="#c890ff"),
    "mist": dict(sky=[(-1, "#b8dcd8"), (0, "#c4e4e0"), (0.15, "#98c8d0"), (0.45, "#5f98b4"), (1, "#38648c")], cloud=("#e8f8f4", 0.60), env=((0.34, 0.50, 0.58), (0.46, 0.58, 0.60), (0.24, 0.30, 0.30), 0.6), far=((-0.5, 0.8, -0.5), "#f4ffe8", 2.0, 8),
                 fill=None, air=(0.10, (0.88, 1.0, 0.98)), stars=0.0, dark="#17365a", rim="#ffffff"),
    "cave": dict(sky=[(-1, "#05060f"), (1, "#05060f")], cloud=None, env=((0.03, 0.03, 0.07), (0.05, 0.05, 0.10), (0.03, 0.02, 0.04), 0.8), far=None, fill=None, air=(0.045, (0.8, 0.85, 1.0)), stars=0.0, dark="#0a0830", rim="#8fa0ff"),
}


def hour(t, name, sun=None, k=1.0, front=0.55, near=None, thick=None, sky=None, moon=None, glow=None, seed=None, clouds=None, **paint):
    """The hour of a scene. sun: the way its light comes from, in place of the hour's own; k: how strong all of it is; front: the light from our own side; near: from how far off the air is thick (None: from behind who it is
    about); moon: (x, y, half) shares of the picture; glow: (way, colour, how wide, how strong) in the sky."""
    h = HOURS[name]
    s = t.s
    up, side, down, e = h["env"]
    s.sky = dict(up=up, side=side, down=down, k=e * k)
    if h["far"]:
        way, col, p, wide = h["far"]
        s.sun(sun or way, col, p * k, wide)
    if h["fill"]:
        way, col, p, wide = h["fill"]
        if sun is not None and np.dot(sun, way) > 0:
            way = (-way[0], way[1], way[2])
        s.sun(way, col, p * k, wide)
    if front:                                                       # a breath of light from over our own shoulder, so that no face is a hole
        w = np.asarray(t.eye, float) - np.asarray(t.look, float)
        w = w / np.linalg.norm(w) + (-0.35, 0.55, 0)
        c = np.array(side) + np.array(up)
        s.sun(tuple(w), tuple(0.5 * c / c.max() + 0.5), front, 12)
    a, col = h["air"]
    far = float(np.linalg.norm(np.asarray(t.look, float) - np.asarray(t.eye, float)))
    s.air = dict(thick=a if thick is None else thick, colour=col, ahead=0.45, low=0.0, high=4.0, lumps=0.7, grain=0.5, ambient=0.8, near=far + 0.9 if near is None else near)
    stops = sky or h["sky"]
    sd = t.seed if seed is None else seed
    cl = h["cloud"]

    def paint_sky(shot):
        g = S.gradient(shot, stops, sun=glow, seed=sd, clouds=(cl[1] if clouds is None else clouds) if cl else 0.0, cloud=cl[0] if cl else (1, 1, 1))
        if moon:
            g = S.moon(g, shot, moon[:2], moon[2], *(moon[3:5] if len(moon) > 3 else ("#b8ccf4", "#6f8cd8")), k=0.62, halo=0.35)
        return g
    t.sky = paint_sky
    t.stars = h["stars"]
    t.paint = dict(dict(ex=1.05, bloom_=0.8, dark=h["dark"], rim=h["rim"], rim_way=(math.copysign(0.8, (sun or (h["far"] or ((-1, 0, 0),))[0])[0]), -0.5), rim_k=0.35), **paint)


# ------------------------------------------------------------------------------------------------ places
def _hills(k=0.6, sd=0):
    return lambda x, z: k * (math.sin(x * 0.45 + z * 0.3 + sd) + 0.7 * math.sin(z * 0.6 + sd * 2 + 1) * math.cos(x * 0.25)) - 0.2


def small(l, s, layer=0, k=0.5, origin=(0, 0, 0)):
    """A land laid at half its size: what stands far off keeps its shape."""
    l.lay(s, layer, origin, k)


def wood(t, kind="pine", seed=3, top="dusk grass", side="soil", near=6, wall=False, snow=False, grass="dusk", tall=0.62, spots=40, keep=1.6, high=9, floor=True, leaves=None, trunk=None):
    """A wood's edge: trunks near, a crowd of trees behind. kind: pine, oak, birch, autumn, dead, rose."""
    s, rng = t.s, np.random.default_rng(seed)
    if snow:
        top, grass, spots = "snow", None, 0
    if floor:
        l = S.Land(seed)
        l.ground(-13, 13, -14, 3, lambda x, z: _hills(0.7, seed)(x, z) * min(1.0, max(0.0, (-z - 1.5) / 4)), side, top)
        l.lay(s, 0)
    l = S.Land(seed + 1)                                           # far trees, at half size: in blocks of 32 texels
    leaf = leaves or {"pine": "pine leaves", "oak": "leaves", "birch": "leaves", "autumn": "autumn leaves", "dead": None, "rose": "rose leaves"}[kind]
    bark = trunk or {"pine": "ebony", "oak": "bark", "birch": "birch", "autumn": "bark", "dead": "ebony", "rose": "ebony"}[kind]
    for i in range(22):
        x, z = rng.uniform(-24, 24), rng.uniform(-34, -13)
        if abs(x) < 4.5 and z > -26:                                # (a way through it, where the sky comes down)
            continue
        h = int(rng.integers(high - 1, high + 8))
        if kind == "pine":
            S.pine(l, int(x), int(z), 0, h, bark, leaf, "snow" if snow else None, seed + i)
        else:
            S.tree(l, int(x), int(z), 0, h, bark, leaf, 1 + (i % 3 == 0), 3, seed + i)
    small(l, s, 0)
    l = S.Land(seed + 2)                                           # and a few near ones, whose bark is seen
    for i in range(near):
        x = (-1) ** i * rng.uniform(2.6, 7.5)
        z = rng.uniform(-7, -3.4)
        for y in range(1, high + 3):
            l.put(x, y, z, "mossy bark" if bark == "bark" and i % 2 else bark)
            if i % 3 == 0:
                l.put(x + 1, y, z, bark)
        for a, b in ((-1, 0), (1, 0), (0, 1)):
            if rng.random() < 0.6:
                l.put(x + a, 1, z + b, bark)
    l.lay(s, 0)
    if spots and grass:
        S.tufts(s, S.scatter(spots, (-5, 5), (-5.5, 1.9), seed, 0.0, lambda x, z: abs(x) > keep or z < -1.6), grass, tall)
    S.rubble(s, (rng.choice([-2.6, 2.4]), 0.02, -1.8), 5, 0.9, (0.25, 0.65), "slate", seed)


def snowfield(t, seed=5, trees=True, peaks=True, drift=True):
    """A snow plain under mountains."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    l.ground(-14, 14, -16, 3, lambda x, z: _hills(0.8, seed)(x, z) * min(1.0, max(0.0, (-z - 2) / 4)), "slate", "snow")
    l.lay(s, 0)
    l = S.Land(seed + 1)
    if peaks:
        for i in range(7):
            cx, cz, h = -26 + i * 9 + rng.uniform(-2, 2), rng.uniform(-44, -34), int(rng.integers(12, 24))
            for a in range(-h // 2 - 2, h // 2 + 3):
                for b in range(-4, 3):
                    y = int(h - abs(a) * 1.7 - abs(b) * 2.2 + rng.uniform(-1.2, 1.2))
                    for q in range(max(0, y - 3), y + 1):
                        l.put(cx + a, q, cz + b, "snow" if q > h * 0.45 or q == y else "slate")
    if trees:
        for i in range(12):
            S.pine(l, int(rng.uniform(-20, 20)), int(rng.uniform(-26, -13)), 0, int(rng.integers(7, 14)), snow="snow", seed=seed + i)
    small(l, s, 0)


def temple(t, seed=5, stone="marble", floor="tile", rows=2, broken=True, wall=False, high=9, vines=False):
    """Pillars, some of them broken, on a floor of slabs."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    l.ground(-13, 13, -18, 3, lambda x, z: 0, stone, floor)
    for r in range(rows):
        for i in range(-2, 3):
            x, z = i * 5 + (r % 2) * 2.5 + rng.uniform(-0.4, 0.4), -7 - r * 5
            if abs(x) < 2 and r == 0:
                continue
            S.pillar(l, int(x), z, 0, high + r * 2, stone, True, int(rng.integers(3, 6)) if broken and rng.random() < 0.5 else 0, seed + i + 9 * r)
    if wall:
        for x in range(-13, 14):
            for y in range(1, 12):
                if not (abs(x) < 2 and y < 7) and rng.random() > 0.03 * max(0, y - 6):
                    l.put(x, y, -18, stone)
    if vines:
        for k in range(26):
            l.put(rng.integers(-12, 12), rng.integers(6, 11), -6 - rng.integers(0, 6), "leaves")
    l.lay(s, 0)
    S.rubble(s, (rng.uniform(-3, 3), 0.02, -2.2), 12, 2.4, (0.12, 0.42), stone if stone != "marble" else "slate", seed)


def keep(t, seed=6, stone="brick", floor="tile", banners="red cloth", torches=True, gate=True):
    """Under a castle's wall: battlements, a gate, banners, torches."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    l.ground(-13, 13, -9, 3, lambda x, z: 0, stone, floor)
    for x in range(-13, 14):
        for y in range(1, 10):
            if gate and abs(x + 0.5) < 2 and y < 6:
                continue
            l.put(x, y, -9, stone if rng.random() > 0.10 else "mossy brick" if stone == "brick" else stone)
        if x % 2:
            l.put(x, 10, -9, stone)
        l.put(x, 9, -8, stone) if x % 3 == 0 else None
    for tx in (-10, 9):
        for x in range(tx, tx + 3):
            for z in range(-8, -5):
                for y in range(1, 14 if (x + z) % 2 else 13):
                    l.put(x, y, z, stone)
    l.lay(s, 0)
    for x in (-5.5, 5.5):
        if banners:
            S.box(s, (x, 5.4, -7.9), (1.5, 3.4, 0.1), banners, None, 1, 0, "cloth")
            S.box(s, (x, 7.2, -7.85), (1.9, 0.16, 0.16), "planks", None, 1, 0)
    if torches:
        for x in (-2.9, 2.9):
            S.box(s, (x, 3.4, -7.8), (0.16, 0.8, 0.16), "planks", F.about("x", 18), 2, 0)
            t.card(S.fire(48, 64, 3, 3), (x, 4.2, -7.5), 1.1, 0, 0, 2.2)
            s.lamp((x, 4.0, -7.0), "#ff9a3a", 14, 0.2, 7)


def canyon(t, seed=7, stone="sandstone", rock="red rock", floor="sand"):
    """Between walls of warm stone, an arch behind."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    l.ground(-13, 13, -18, 3, lambda x, z: _hills(0.4, seed)(x, z) * (z < -2), rock, floor)
    for x in range(-13, 14):
        for z in range(-20, -3):
            d = abs(x) - 4.6 - 0.9 * math.sin(z * 0.6 + seed)
            if d > 0:
                h = int(min(13, 2 + d * 2.6 + 1.4 * math.sin(z * 0.9 + x)))
                for y in range(max(1, h - 4), h + 1):
                    l.put(x, y, z, rock if (y + (z // 4)) % 5 else stone)
    for x in range(-5, 6):
        l.put(x, 9 - abs(x) // 3, -16, rock), l.put(x, 10 - abs(x) // 3, -16, rock)
    l.lay(s, 0)
    S.rubble(s, (2.6, 0.02, -1.8), 8, 1.2, (0.2, 0.6), rock, seed)


def cave(t, seed=8, rock="slate", crystal="crystal", glow="#9a5cff", floor=None, light=16, more=6):
    """Under the earth, by the light of what grows there."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    for x in range(-12, 13):
        for z in range(-15, 4):
            r = math.hypot(x * 0.75, (z + 4) * 0.72) + 0.8 * math.sin(x * 1.3 + z) * math.cos(z * 0.9)
            f = int(round(max(0, (r - 6.4) * 1.3)))
            for y in range(f - 1, f + 1):
                l.put(x, y, z, floor or rock)
            c = int(round(9 - max(0, (r - 4.5) * 0.9) + 0.8 * math.sin(x * 0.9) * math.cos(z * 0.8)))
            if c > f and z < 1:
                for y in range(c, c + 2):
                    l.put(x, y, z, rock)
    l.lay(s, 0)
    s.lamp((0.5, 5.5, -5.0), glow, light * 0.7, 0.8, 14, hard=False)
    for i in range(more):
        x, z = (-1) ** i * rng.uniform(2.5, 6.0), rng.uniform(-8.5, -2.2)
        S.shards(s, (x, 0.0, z), 7, 0.6, (0.7, 2.2), crystal, seed + i, 30, 0, "light", (0.2, 0.42), glow=0.55, from_=0.1, to=0.9, gives=0.6)
        s.lamp((x, 1.0, z + 0.7), glow, light * 0.5, 0.3, 6, hard=False)


def lava(t, seed=9, rock="basalt", floor="ash", river=True):
    """Black stone, rivers of fire."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    way = lambda z: 2.6 * math.sin(z * 0.42 + seed) + 0.4
    for x in range(-13, 14):
        for z in range(-20, 4):
            d = abs(x + 0.5 - way(z) - (2.8 if z > -5 else 0) * (1 if seed % 2 else -1))
            wet = river and d < (1.5 if z < -4 else 0.9) and z < -2.5
            h = -1 if wet else int(round(max(0, (abs(x) - 5) * 0.9 + 1.2 * math.sin(x * 0.8 + z * 0.5)) * (z < -3)))
            for y in range(min(-2, h - 2), h + 1):
                l.put(x, y, z, "lava" if wet and y == h else "ember rock" if d < 2.6 and river and z < -2.5 else rock, "lava" if wet else floor if h == 0 and z > -3 else None)
    for i in range(6):
        cx, cz, h = (-1) ** i * rng.uniform(5, 11), rng.uniform(-18, -8), int(rng.integers(5, 12))
        for y in range(1, h):
            w = 1 + (h - y) // 4
            for a in range(-w, w + 1):
                for b in range(-w, w + 1):
                    if abs(a) + abs(b) <= w + 1:
                        l.put(cx + a, y, cz + b, rock if rng.random() > 0.14 else "ember rock")
    with s.use("plain", 0):
        for name in ("lava", "ember rock"):
            S.SORT[name] = "stone"
        l.lay(s, 0)
    for z in (-6, -10, -15):
        s.lamp((way(z), 0.2, z), "#ff6a1c", 26, 0.6, 11, hard=False)


def meadow(t, seed=10, top="meadow", far="oak", flowers="rose", hill=1.0, water=False):
    """Green hills in blocks, flowers, a few trees far off."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    l.ground(-14, 14, -18, 3, lambda x, z: _hills(1.1 * hill, seed)(x, z) * min(1.0, max(0.0, (-z - 1.5) / 5)), "soil", top)
    l.lay(s, 0)
    l = S.Land(seed + 1)
    for i in range(13):
        x, z = rng.uniform(-24, 24), rng.uniform(-40, -24)
        S.tree(l, int(x), int(z), 2, int(rng.integers(5, 9)), "bark", {"oak": "leaves", "rose": "rose leaves", "autumn": "autumn leaves"}[far], 1, 3, seed + i)
    for x in range(-34, 35, 1):
        for z in range(-56, -46, 3):
            h = int(6 + 5 * math.sin(x * 0.16 + seed) + 3 * math.sin(x * 0.41 + z))
            for y in range(max(0, h - 3), h + 1):
                l.put(x, y, z, "slate" if y < h else "moss")
    small(l, s, 0)
    S.tufts(s, S.scatter(52, (-5, 5), (-6, 1.9), seed, 0.0, lambda x, z: abs(x) > 1.3 or z < -1.2), "grass", 0.55, flowers)


def marsh(t, seed=11, trees=True, floor="mud"):
    """Black water, reeds, dead trees."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    for x in range(-13, 14):
        for z in range(-18, 4):
            wet = S.cloudy(np.array([x * 0.33 + 40]), np.array([z * 0.33 + 40]), seed)[0] > 0.46 and (z < -1 or abs(x) > 2)
            l.put(x, -1 if wet else 0, z, "marsh water" if wet else floor, "marsh water" if wet else "moss")
            l.put(x, -2 if wet else -1, z, floor)
    l.lay(s, 0)
    if trees:
        l = S.Land(seed + 1)
        for i in range(14):
            x, z, h = int(rng.uniform(-22, 22)), int(rng.uniform(-30, -11)), int(rng.integers(8, 17))
            S.tree(l, x, z, 0, h, "ebony", None, 1 + i % 2, 2, seed + i)
            for k in range(4):
                a, y = rng.choice([-1, 1]), int(rng.integers(h // 2, h))
                for q in range(1, int(rng.integers(2, 5))):
                    l.put(x + a * q, y + q // 2, z, "ebony")
        small(l, s, 0)
    S.tufts(s, S.scatter(46, (-5, 5), (-6, 1.9), seed, 0.0, lambda x, z: abs(x) > 1.2 or z < -1.4), "marsh", 0.85)


def void(t, seed=12, floor=True, stone="void stone"):
    """Pieces of a world that hang in nothing."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    if floor:
        for x in range(-6, 7):
            for z in range(-6, 3):
                r = math.hypot(x * 0.8, (z + 1.5)) + rng.uniform(-0.5, 0.5)
                if r < 4.6:
                    for y in range(-int(4.8 - r) - 1, 1):
                        l.put(x, y, z, stone, "void brick" if y == 0 else None)
        l.lay(s, 0)
    l = S.Land(seed + 1)
    for i in range(16):
        cx, cy, cz, r = rng.uniform(-22, 22), rng.uniform(-3, 22), rng.uniform(-40, -14), rng.uniform(1.4, 4.2)
        for a in range(-4, 5):
            for b in range(-5, 2):
                for c in range(-3, 4):
                    if (a / r) ** 2 + (b / (r * (1.4 if b < 0 else 0.5))) ** 2 + (c / r) ** 2 < 1:
                        l.put(cx + a, cy + b, cz + c, stone if b < 0 else "void brick")
    small(l, s, 0)
    for i in range(3):
        S.shards(s, ((-1) ** i * rng.uniform(2.6, 4.2), 0, rng.uniform(-4, -2)), 5, 0.4, (0.5, 1.6), "crystal", seed + i, 26, 0, "light", glow=0.5, from_=0.1, to=0.9)


def camp(t, seed=13, fire=True, at=(0, 0, -3.0)):
    """The band's camp: a fire, a tent, chests, trees round it."""
    s, rng = t.s, np.random.default_rng(seed)
    wood(t, "pine", seed, near=5, spots=26, keep=2.6)
    for sx, z, cloth in ((-3.6, -4.4, "red cloth"), (3.9, -5.0, "blue cloth")):
        for a in (1, -1):
            S.box(s, (sx + a * 0.62, 0.95, z), (0.12, 2.4, 2.4), cloth, F.about("z", a * 32), 1, 0, "cloth", leak=0.4)
        S.box(s, (sx, 1.98, z), (0.14, 0.14, 2.8), "planks", None, 1, 0)
    if fire:
        x, y, z = at
        for a in range(4):
            S.box(s, (x, 0.12, z), (0.18, 0.18, 1.1), "bark", F.turned(a * 45), a, 0)
        t.card(S.fire(96, 112, 5, 5), (x, 0.75, z), 1.5, 0, 0, 2.2)
        s.lamp((x, 0.9, z + 0.3), "#ff8a2c", 30, 0.35, 12)


def table(t, seed=14, wood_="planks", candle=True, back="cave", at=(1.9, 0, -0.9)):
    """A table top seen from near, a candle on it: for dice and small things (a block here is a hand's breadth)."""
    s, rng = t.s, np.random.default_rng(seed)
    for i in range(-4, 5):
        S.box(s, (i * 1.0, -0.25, -1.5), (0.985, 0.5, 8), wood_, None, i, 1, "wood")
    if candle:
        x, y, z = at
        S.box(s, (x, 0.55, z), (0.42, 1.1, 0.42), "bone", None, 1, 1, "snow", leak=0.5)
        S.box(s, (x, 0.05, z), (0.9, 0.1, 0.9), "gold", F.turned(20), 1, 1)
        t.card(S.fire(48, 80, 7, 1), (x, 1.55, z), 1.0, 0, 6, 2.4)
        s.lamp((x, 1.7, z + 0.1), "#ffae52", 26, 0.16)
    for i in range(9):                                             # shelves with things on them, far behind
        x, y = rng.uniform(-6, 6), rng.uniform(0.6, 5.5)
        S.box(s, (x, y, -8.5), (rng.uniform(0.4, 0.9), rng.uniform(0.5, 1.2), 0.5), ("red cloth", "blue cloth", "planks", "gold", "violet cloth")[i % 5], None, i, 0)
    for y in (0.2, 2.2, 4.2):
        S.box(s, (0, y, -8.8), (16, 0.2, 1.0), "dark planks", F.about("z", 0), 3, 0)
    S.box(s, (0, 3, -9.4), (18, 9, 0.2), "dark brick", None, 3, 0)


def mine(t, seed=15, ore="gold crystal", rock="basalt"):
    """A gallery in timbers, ore in its walls, a lantern."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    for z in range(-18, 4):
        for x in range(-6, 7):
            wide = 4 + (z % 5 == 0)
            for y in range(-1, 8):
                if y <= 0 or abs(x + 0.5) > wide or y > 5:
                    if y in (0, 6) or abs(x + 0.5) < wide + 1.6:
                        l.put(x, y, z, rock if rng.random() > 0.05 or y == 0 else ore, "ash" if y == 0 else None)
    l.lay(s, 0)
    for z in (-3.5, -8.5, -13.5):
        for x in (-3.9, 3.7):
            S.box(s, (x, 2.8, z), (0.55, 5.6, 0.55), "planks", None, 1, 0)
        S.box(s, (0, 5.4, z), (8.4, 0.6, 0.6), "planks", None, 2, 0)
    for z in range(-17, 3):
        S.box(s, (0, 0.05, z + 0.5), (2.4, 0.12, 0.3), "dark planks", None, z, 0)
    for x in (-0.8, 0.8):
        S.box(s, (x, 0.16, -7), (0.12, 0.14, 20), "iron", None, 1, 0)
    for z in (-4.5, -10):
        s.lamp((1.2, 4.2, z), "#ffb050", 22, 0.2, 9)


def arena(t, seed=16, floor="sand"):
    """A ring of sand, steps full of people, flags."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    for x in range(-14, 15):
        for z in range(-19, 4):
            r = math.hypot(x, (z + 2) * 1.05)
            h = 0 if r < 9 else 2 + int((r - 9) * 1.1)
            for y in range(max(0, h - 2), h + 1) if h else (0, -1):
                l.put(x, y, z, "sandstone" if h else floor)
    l.lay(s, 0)
    for i in range(70):                                            # the crowd: heads and shoulders, a few with an arm up
        a, r = rng.uniform(0.18, 0.82) * math.pi, rng.uniform(10, 14.5)
        x, z = math.cos(a) * r, -2 - math.sin(a) * r / 1.05
        y = 2 + int((r - 9) * 1.1) + 0.02
        c = ("red cloth", "blue cloth", "gold cloth", "violet cloth", "leaves")[int(rng.integers(0, 4))]
        S.box(s, (x, y + 0.35, z), (0.6, 0.8, 0.45), c, None, i, 0, "cloth")
        S.box(s, (x, y + 1.0, z), (0.46, 0.46, 0.46), "bone" if i % 3 else "warm rock", None, i, 0)
        if i % 4 == 0:
            S.box(s, (x + 0.34, y + 1.15, z), (0.16, 0.8, 0.16), "bone", F.about("z", -16), i, 0)
    for x in (-8, -3, 3, 8):
        S.box(s, (x, 9.0, -14), (0.2, 7, 0.2), "planks", None, 1, 0)
        S.box(s, (x + 0.95, 11.3, -14), (1.7, 1.2, 0.08), "red cloth" if x % 2 else "blue cloth", None, 1, 0, "cloth")


def lake(t, seed=17, shore="snow", ice=True):
    """A sheet of ice (or still water) with mountains round it."""
    s = t.s
    l = S.Land(seed)
    for x in range(-14, 15):
        for z in range(-20, 4):
            edge = math.hypot(x * 0.55, (z + 7) * 0.62) + 0.7 * math.sin(x + z * 0.7) > 7.4
            l.put(x, 0 if not edge else 1, z, shore if edge else ("ice" if ice else "water"))
    l.lay(s, 0)
    snowfield_peaks(t, seed)


def snowfield_peaks(t, seed, rock="slate", cap="snow", trees="pine"):
    rng = np.random.default_rng(seed)
    l = S.Land(seed + 1)
    for i in range(7):
        cx, cz, h = -27 + i * 9 + rng.uniform(-2, 2), rng.uniform(-50, -42), int(rng.integers(14, 26))
        for a in range(-h // 2 - 2, h // 2 + 3):
            for b in range(-4, 3):
                y = int(h - abs(a) * 1.7 - abs(b) * 2.2 + rng.uniform(-1.2, 1.2))
                for q in range(max(0, y - 3), y + 1):
                    l.put(cx + a, q, cz + b, cap if q > h * 0.45 or q == y else rock)
    if trees:
        for i in range(14):
            S.pine(l, int(rng.uniform(-24, 24)), int(rng.uniform(-42, -34)), 1, int(rng.integers(6, 12)), snow="snow" if cap == "snow" else None, seed=seed + i)
    small(l, t.s, 0)


def graves(t, seed=18):
    """An old field of stones under dead trees."""
    s, rng = t.s, np.random.default_rng(seed)
    wood(t, "dead", seed, top="moss", grass="marsh", near=4, spots=36)
    for i in range(9):
        x, z = (-1) ** i * rng.uniform(1.9, 6), rng.uniform(-7, -1.8)
        y = F.turned(rng.uniform(-14, 14)) @ F.about("z", rng.uniform(-9, 9))
        S.box(s, (x, 0.55, z), (0.8, 1.3, 0.24), "rock", y, i, 0)
        S.box(s, (x, 1.24, z), (0.5, 0.24, 0.22), "rock", y, i, 0)


def cliff(t, seed=19, top="meadow", sea=True):
    """The edge of a cliff over the sea."""
    s, rng = t.s, np.random.default_rng(seed)
    l = S.Land(seed)
    for x in range(-13, 14):
        for z in range(-9, 4):
            e = -4 + 1.6 * math.sin(x * 0.5 + seed)
            if z > e:
                for y in range(-3, 1):
                    l.put(x, y, z, "slate" if y < 0 else "soil", top if y == 0 else None)
    l.lay(s, 0)
    if sea:
        S.box(s, (0, -9, -60), (180, 0.2, 110), "water", None, 1, 0, "wet", tint=(0.9, 1.0, 1.1))
        l = S.Land(seed + 1)
        for i in range(6):
            cx, cz, h = rng.uniform(-60, 60), rng.uniform(-110, -60), int(rng.integers(6, 16))
            for a in range(-6, 7):
                for y in range(-18, h - int(abs(a) * 1.6)):
                    l.put(cx + a, y, cz, "slate")
        small(l, s, 0)


def sanctum(t, seed=20, stone="marble", floor="marble", windows="#ffe0a0", light=30, back=True):
    """A high hall, light falling in at one side."""
    s = t.s
    l = S.Land(seed)
    l.ground(-9, 9, -14, 3, lambda x, z: 0, stone, floor)
    for x in range(-9, 10):
        for y in range(1, 13):
            if not (x % 4 in (1, 2) and 3 < y < 10):
                l.put(x, y, -14, stone)
    for z in (-11, -7, -3):
        for x in (-7, 5):
            S.pillar(l, x, z, 0, 11, stone, True, 0, z)
    l.lay(s, 0)
    s.lamp((-3.5, 9.5, -11.5), windows, light * 4, 0.6, 0, (0.5, 0, -1), 60)
    for x in (-6.5, -2.5, 1.5, 5.5):                               # the windows themselves
        S.box(s, (x, 7.0, -14.4), (2, 6, 0.1), "gold cloth", None, 1, 0, "light", glow=1.4, from_=0.0, to=0.4, cast=False, gives=0.2)


PLACES = {"wood": wood, "snowfield": snowfield, "temple": temple, "keep": keep, "canyon": canyon, "cave": cave, "lava": lava, "meadow": meadow, "marsh": marsh, "void": void, "camp": camp, "table": table, "mine": mine, "arena": arena, "lake": lake, "graves": graves,
          "cliff": cliff, "sanctum": sanctum}
AT = {"wood": "night", "snowfield": "aurora", "temple": "gold", "keep": "dusk", "canyon": "gold", "cave": "cave", "lava": "ember", "meadow": "noon", "marsh": "storm", "void": "void", "camp": "violet", "table": "cave", "mine": "cave", "arena": "noon", "lake": "night", "graves": "aurora",
      "cliff": "dawn", "sanctum": "cave"}


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    import hand7 as H
    import scenes7 as Z
    out, names = sys.argv[1], (sys.argv[2].split(",") if len(sys.argv) > 2 else list(PLACES))
    ims = []
    for n in names:
        n, _, hr = n.partition(":")
        t = Z.Take(3)
        t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 1.2, 6.2), (0, 1.7, 0), 38, 0.05, 6.0
        PLACES[n](t)
        hour(t, hr or AT[n])
        t.foe("Goblin Scrapper", (0.3, 0, 0), 20, 2.0)
        t.s.lamp((-1.5, 2.6, 2.6), "#ffe0b0", 7, 0.3)
        im = H.image(t.painted("film", (430, 355), 6))
        ImageDraw.Draw(im).text((6, 6), "%s, %s" % (n, hr or AT[n]), fill=(255, 255, 255))
        ims.append(im)
        print(n, flush=True)
    cols = 4
    b = Image.new("RGB", (cols * 434, ((len(ims) + cols - 1) // cols) * 359), (20, 20, 26))
    for i, im in enumerate(ims):
        b.paste(im, (i % cols * 434, i // cols * 359))
    b.save(out)
