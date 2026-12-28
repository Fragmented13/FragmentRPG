"""The Ranger's pictures (scenes7.py says what a scene is): Kit and Amos, arrows of every kind."""
import math

import numpy as np

import blocky as B
import fast3 as F
import places7 as W
import sets7 as S
from places7 import hour
from scenes7 import STRUCK, THROWN, facing, scene, toward

UP = (0, 1.0, 0)


# how a ranger stands with the bow drawn: seen from the front it lies across the body, the string at the cheek
DRAWN = {"L-Arm": ("=", -6, 0, 84), "L-Forearm": ("=", -4, 0, 0), "R-Arm": ("=", -66, 0, 50), "R-Forearm": ("=", -104, 0, 0)}


def _shaft(t, at, way, k=1.0, head="tin", feather="red cloth", layer=5, long_=2.0, wood="planks", barbs=0):
    """An arrow as large as one likes, of blocks: its point at at, flying along way."""
    at, way = np.asarray(at, float), np.asarray(way, float) / np.linalg.norm(way)
    tn = toward(way)
    put = lambda x, y, z, size, name, tilt=None, **o: S.box(t.s, at + tn @ (np.array((x, y, z), float) * k), np.asarray(size, float) * k, name, tn if tilt is None else tn @ tilt, int(abs(z) * 13), layer, **dict(dict(edge=1.2), **o))      # noqa: E731
    put(0, 0, -0.44 - long_ / 2, (0.11, 0.11, long_), wood)
    for i, w in enumerate((0.09, 0.19, 0.30, 0.38, 0.24)):           # the head: a leaf of iron
        put(0, 0, -0.05 - 0.10 * i, (w, 0.10, 0.11), head)
        put(0, 0, -0.05 - 0.10 * i, (0.07, w * 0.62, 0.11), head)
    put(0, 0, -0.60, (0.17, 0.17, 0.12), "gold")
    for q in range(3):                                               # three feathers
        r = F.about("z", 90 + 120 * q)
        for j in range(4):
            put(*(r @ np.array((0.13 + 0.02 * (j % 2), 0, -0.44 - long_ + 0.12 + 0.13 * j))), (0.24 - 0.02 * abs(j - 1), 0.04, 0.125), feather if j != 2 else "white cloth", r)
    put(0, 0, -0.44 - long_ - 0.06, (0.14, 0.14, 0.14), "bone")
    for i in range(barbs):
        for s_ in (-1, 1):
            put(s_ * 0.20, 0, -0.36 - 0.17 * i, (0.07, 0.07, 0.26), head, F.about("y", 38 * -s_))
            put(0, s_ * 0.18, -0.44 - 0.17 * i, (0.06, 0.06, 0.22), head, F.about("x", 38 * s_))


@scene
def AimedShot(t):
    """He breathes out. There is all the time in the world."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 1.62, 4.6), (0.0, 1.66, 0), 40, 0.09, 2.6
    way = np.array((0.34, 0.02, 1.0))
    _shaft(t, (0.42, 1.80, 2.35), way, 0.72, "tin", "red cloth", 2, 2.6)
    t.hero("Kit", 2, (-0.72, 0.0, -0.35), 18, None, turns={"L-Arm": ("=", -88, 0, -6), "L-Forearm": ("=", -4, 0, 0), "R-Arm": ("=", -84, 0, -18), "R-Forearm": ("=", -96, 0, 0), "Chest": (0, -20, 0)}, left=(0, 0, 0), size=1.18, face=(18, 0, 6), layer=3)
    for i in range(3):
        t.card(S.ring(128, 5 + i, "light", 0.86, 0.05, 0, 11, 0.3), np.array((0.42, 1.80, 2.35)) - way * (0.5 + 0.5 * i), 0.75 + 0.35 * i, 0, 0, 0.7 - 0.15 * i, face=way, gives=0.2)
    W.wood(t, "pine", 301)
    hour(t, "dawn", ex=1.04, sat=1.12)
    t.embers(40, (-1.8, 0.6, -1.2), (1.8, 3.2, 1.6), "light", (0.6, 1.0), (0.012, 0.035), 3.0)
    t.s.lamp((1.6, 2.8, 3.4), "#fff0d8", 11, 0.3)
    t.glints = [((0.40, 1.82, 2.32), 84, "#ffffff", 10)]
    t.one, t.cell, t.hue = ((0.18, 1.80, 1.6), 0.90), ((0.24, 1.80, 1.9), 0.62, (2,)), ("#1c2444", "#7a6c84", "#ffe0b8")


@scene
def ArrowRain(t):
    """One looks up at the wrong moment."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.72, 5.8), (0.0, 1.95, 0), 45, 0.05, 5.2
    for n, x, z, yaw, h in (("Goblin Scrapper", -1.45, 0.25, 20, 1.75), ("Trork Warrior", 0.15, -0.25, 0, 2.2), ("Goblin Guardian", 1.60, 0.15, -22, 1.95)):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=(-150, 0, 14), ForeR=(-80, 0, 0), ArmL=(-140, 0, -18), ForeL=(-80, 0, 0), LegR=(-20, 0, -10), LegL=(12, 0, 10), Jaw=(34, 0, 0)), lean=(-14, 0), face=(yaw * 0.5, -40, 0))
    rng = np.random.default_rng(4)
    d = np.array((0.30, -1.0, 0.10))
    for i in range(34):
        p = np.array((rng.uniform(-2.9, 2.6), rng.uniform(1.2, 4.6), rng.uniform(-2.2, 1.5)))
        if p[2] > 0.4 and abs(p[0]) < 1.0 and p[1] < 2.4:
            continue
        t.model("Cast_Arrow", "Fly", 150, p, toward(d + rng.normal(0, 0.03, 3)), 0.85 + 0.25 * (p[2] > 0), 5, middle=(0, 0, 0))
        t.trail(p - d * 0.2, d, 1.3, 0.12, "light", 5 + i, 2, 0.7, 6 if i % 2 else 0, 1, w=128, h=16, gives=0.0)
    for x, z in ((-0.72, 0.85), (0.92, 0.95), (2.35, 0.65), (-2.25, 0.75), (0.45, 1.35)):
        t.model("Cast_Arrow", "Fly", 150, (x, 0.10, z), toward(d), 0.95, 5, middle=(0, 0, 10))
        t.debris(5, (x, 0.05, z), (0, 1, 0), (0.1, 0.4), 0.7, (0.04, 0.09), "soil", int(x * 9) + 40)
    W.meadow(t, 303, "dry grass", "autumn", None, 0.8)
    hour(t, "ember", ex=1.04, sat=1.10)
    t.s.lamp((-1.4, 3.0, 3.0), "#ffe0c0", 11, 0.3)
    t.one, t.cell, t.hue = ((0.0, 2.35, 0.2), 1.45), ((-0.35, 3.05, 0.3), 1.35, (5, 6)), ("#24081c", "#8c3424", "#ffb060")


@scene
def Quarry(t):
    """From now on everybody sees only this one."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.25, 5.6), (0.0, 1.62, 0), 41, 0.05, 4.7
    f = t.foe("Mosshorn", (0.05, 0.0, -0.25), -34, 2.55, dict(LegFL=(-18, 0, 0), LegFR=(14, 0, 0), Head=(-8, 0, 0)), face=(-8, 0, 0), metal=None, layer=2)
    c = np.array((-0.35, 1.72, 1.55))
    for r, k, w in ((0.92, 1.0, 0.13), (0.50, 0.8, 0.10)):           # a mark of red that shuts about it, corner by corner
        for q in range(4):
            for i in range(9):
                a = math.radians(90 * q + 22 + 46 * i / 8)
                S.box(t.s, c + (math.cos(a) * r, math.sin(a) * r, 0), (w * 1.35, w, 0.07), None, F.about("z", math.degrees(a) + 90), i, 6, "light", tex=S.pane(16, 12, 1 + i % 3, "blood", 0.60, 0, 0.8, 0.0), glow=0.9 * k, from_=0.1, to=1.0, gives=0.3)
    for q in range(4):
        a = math.radians(90 * q)
        d = np.array((math.cos(a), math.sin(a), 0))
        S.box(t.s, c + d * 0.98, (0.42, 0.09, 0.07), None, F.about("z", 90 * q), q, 6, "light", tex=S.pane(48, 12, 1, "blood", 0.66, 0, 0.8, 0.0), glow=1.1, from_=0.1, to=1.0, gives=0.3)
    t.card(S.burst(48, 5, "blood", 9, 0.3, 0.08), c, 0.34, 0, 6, 1.4, gives=0.3)
    S.tufts(t.s, S.scatter(60, (-3.0, 3.0), (0.6, 2.8), 9, 0.0), "dusk", 0.85, None, 1, 5)
    W.wood(t, "oak", 307, grass="dusk", top="dusk grass")
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-1.4, 3.0, 3.0), "#fff0dc", 11, 0.3)
    t.s.lamp(c + (0, 0, -0.6), "#ff4a40", 5, 0.4, hard=False)
    t.one, t.cell, t.hue = ((-0.25, 1.80, 0.9), 1.15), ((-0.32, 1.76, 1.3), 1.02, (2, 6)), ("#141034", "#3c3c74", "#ff9a80")


@scene
def PiercingShot(t):
    """The second one had thought himself safe behind the first."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.15, 5.8), (0.0, 1.55, 0), 42, 0.05, 5.4
    y = 1.62
    for n, x, h, yaw in (("Goblin Guardian", -0.35, 2.15, -74), ("Skeleton Archer", 1.35, 2.15, -74)):
        t.foe(n, (x, 0.0, -0.10), yaw, h, dict(STRUCK, ArmR=(-50, 0, -60), ArmL=(-50, 0, 60)), lean=(-24, 0), face=(yaw + 22, -14, 0))
    _shaft(t, (2.35, y, 0.35), (1, 0.01, 0.03), 0.92, "tin", "red cloth", 5, 2.0)
    for i in range(3):
        t.trail((0.2, y + 0.12 * (i - 1), 0.30), (1, 0.01, 0.03), 3.4, 0.42 - 0.08 * i, "light" if i != 1 else "steel", 5 + i, 6, 1.0, 6, 1)
    for x, k in ((-0.75, 1.35), (0.30, 1.15), (1.15, 1.35), (1.95, 1.0)):      # rings in the air where it went through
        t.card(S.ring(160, int(5 + x * 3), "light", 0.86, 0.07, 0, 11, 0.12), (x, y, 0.35), k, 0, 6, 1.1, face=(1, 0, 0.42), gives=0.25)
    for x in (-0.55, 1.15):
        t.card(S.burst(112, int(5 + x * 3), "light", 13, 0.18, 0.05), (x, y, 0.45), 1.15, 12, 6, 1.2, gives=0.5)
        t.debris(9, (x, y, 0.4), (0.8, 0.5, 0.3), (0.3, 1.2), 0.7, (0.04, 0.12), "iron", int(x * 9) + 40)
    t.hero("Amos", 2, (-2.75, 0.0, -0.75), 78, None, turns=DRAWN, left=(0, 0, 0), size=1.05, face=(76, 0, 0), layer=3, body=16)
    W.canyon(t, 311)
    hour(t, "noon", ex=0.98, sat=1.14)
    t.s.lamp((-1.4, 3.0, 3.2), "#fff0dc", 10, 0.3)
    t.one, t.cell, t.hue = ((0.55, 1.65, 0.2), 1.35), ((1.35, 1.62, 0.35), 1.05, (5, 6)), ("#1c3458", "#6c9cb8", "#ffffff")


@scene
def PinningShot(t):
    """He was about to take a step."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 0.62, 4.4), (0.0, 1.10, 0), 43, 0.05, 3.6
    t.foe("Trork Warrior", (0.05, 0.0, -0.35), -14, 2.85, dict(LegR=(-34, 0, -8), ShinR=(20, 0, 0), LegL=(16, 0, 8), ShinL=(10, 0, 0), ArmR=(-90, 0, 30), ForeR=(-60, 0, 0), ArmL=(-110, 0, -24), ForeL=(-50, 0, 0), Jaw=(40, 0, 0)), lean=(6, 0), face=(-10, 30, 0))
    p = np.array((-0.42, 0.14, 0.62))
    _shaft(t, p, (0.42, -1.0, -0.30), 0.86, "tin", "red cloth", 5, 1.7)
    t.debris(20, p, (0, 1, 0.4), (0.2, 1.0), 0.9, (0.04, 0.13), "rock", 4)
    for i in range(3):
        t.card(S.ring(160, 5 + i, "light", 0.86, 0.06, 0, 11, 0.2), p + (0, 0.02 + 0.01 * i, 0), 1.2 + 0.6 * i, 0, 1, 1.0 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    for i in range(6):                                               # it still trembles
        a = p - np.array((0.42, -1.0, -0.30)) * 1.55
        t.arc(a + (0.05, 0, 0.05), 0.9 + 0.12 * i, 20 + 180 * (i % 2), "steel", 40, 0.05, 0.7, 5 + i)
    W.keep(t, 313, "mossy brick", gate=False)
    hour(t, "gold", ex=1.02, sat=1.12)
    t.s.lamp((-1.4, 2.4, 2.8), "#fff0d8", 9, 0.3)
    t.one, t.cell, t.hue = ((-0.25, 0.85, 0.4), 0.95), ((-0.50, 0.72, 0.6), 0.86, (5, 4)), ("#1c2440", "#6c7c74", "#ffe8b8")


@scene
def Skyfall(t):
    """There is no sky left. There are only arrows."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.15, 6.4), (0.0, 2.35, 0), 48, 0.045, 7.5
    rng = np.random.default_rng(9)
    d = np.array((0.34, -1.0, 0.42))
    for i in range(74):
        z = rng.uniform(-9.0, 1.6)
        w = 2.4 + 0.52 * (6.4 - z)
        p = np.array((rng.uniform(-w, w) * 0.62, 1.8 + rng.uniform(0.2, 1.0) * (6.4 - z) * 0.45 + rng.uniform(0, 1.2), z))
        t.model("Cast_Arrow_Light", "Fly", 150, p, toward(d + rng.normal(0, 0.03, 3)), 1.2, 5, "light", middle=(0, 0, 0), glow=0.75, from_=0.2, to=0.95)
        if i % 2 == 0:
            t.trail(p - d * 0.25, d, 2.0, 0.20, "mana" if i % 4 else "light", 5 + i, 3, 0.8, 0, 1, w=128, h=20, gives=0.0)
    _shaft(t, (-0.55, 1.95, 1.85), d, 1.05, "gold", "blue cloth", 2, 2.0)
    t.trail(np.array((-0.55, 1.95, 1.85)) - d * 0.8, d, 3.2, 0.62, "light", 5, 6, 0.9, 6, 2)
    t.hero("Kit", 3, (1.35, 0.0, 0.25), -160, "victory", 300, size=0.80, layer=2)
    for i in range(9):
        t.foe(("Goblin Scrapper", "Trork Warrior", "Skeleton Archer")[i % 3], (-4.0 + 1.0 * i, 0.0, -4.5 - (i % 3)), rng.uniform(-20, 20), 1.6, dict(ArmR=(-150, 0, 14), ForeR=(-60, 0, 0), ArmL=(-140, 0, -18), ForeL=(-60, 0, 0)), lean=(-14, 0), face=(0, -30, 0))
    W.meadow(t, 317, "dusk grass", "pine", None, 0.7)
    hour(t, "night", ex=1.12, seed=51)
    t.stars = 1.2
    t.s.lamp((-1.4, 3.0, 4.2), "#dce8ff", 14, 0.4)
    t.s.lamp((0.0, 4.4, -2.5), "#9fc4ff", 26, 0.6, hard=False)
    t.one, t.cell, t.hue = ((-0.40, 2.45, 1.5), 1.30), ((-0.62, 2.55, 1.85), 1.12, (2, 6, 5)), ("#060c30", "#1f3c94", "#d8e8ff")


@scene
def Bullseye(t):
    """In the same hole. Again."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.85, 1.55, 4.8), (0.0, 1.55, 0), 40, 0.05, 4.6
    c, tn = np.array((-0.05, 1.50, -0.05)), F.turned(-6) @ F.about("x", -5)
    for r, name, z in ((1.24, "dry straw", 0.0), (1.10, "red cloth", 0.10), (0.84, "white cloth", 0.13), (0.58, "red cloth", 0.16), (0.32, "gold", 0.19)):       # a target, ring in ring
        for q in range(4):
            S.box(t.s, c + tn @ np.array((0, 0, z)), (r * 2, r * 0.83, 0.12 if r < 1.2 else 0.34), "autumn leaves" if name == "dry straw" else name, tn @ F.about("z", 45 * q), q, 2, "cloth" if name != "gold" else "gold", tex=S.tile("dry grass", q) if name == "dry straw" else None, edge=0.8)
    for s_ in (-1, 1):
        S.box(t.s, c + (s_ * 0.55, -0.75, -0.35), (0.15, 2.2, 0.15), "planks", F.about("z", 12 * s_) @ F.about("x", 12), 2, 1, edge=1.0)
    e = tn @ np.array((0, 0, 1.0))
    p = c + e * 0.24
    _shaft(t, p - e * 0.15, -e + (0.06, -0.03, 0), 0.72, "tin", "green cloth", 2, 1.6)
    q_ = p + (e + (-0.06, 0.03, 0)) * 1.45                           # the second has split the first
    for i in range(6):
        a = i / 6 * 6.283
        S.box(t.s, q_ + (0.13 * math.cos(a), 0.13 * math.sin(a), -0.15), (0.05, 0.05, 0.55), "planks", tn @ F.about("x", 22 * math.sin(a)) @ F.about("y", -22 * math.cos(a)), i, 5, edge=1.0)
    _shaft(t, q_ - e * 0.25, -e + (0.06, -0.03, 0), 0.72, "gold", "red cloth", 2, 1.6)
    for k in ((-0.62, 0.42), (0.74, -0.30), (0.30, 0.86)):
        _shaft(t, c + tn @ np.array((k[0], k[1], 0.10)), -e + (0.10 * k[0], 0.10, 0), 0.52, "tin", "white cloth", 3, 1.4)
    t.card(S.burst(144, 5, "light", 15, 0.18, 0.05), q_ + (0, 0, -0.2), 1.35, 8, 6, 1.1, gives=0.4)
    W.keep(t, 319, "warm brick")
    hour(t, "dawn", ex=1.04, sat=1.12)
    t.s.lamp((1.9, 2.8, 3.2), "#fff0dc", 13, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.5), 1.15), ((-0.02, 1.52, 0.5), 1.18, (2, 5, 6)), ("#182850", "#5c6ca4", "#ffe8d0")


@scene
def LongShot(t):
    """From here to there, it takes a while."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.75, 1.75, 5.0), (0.15, 1.72, 0), 41, 0.07, 3.8
    way = np.array((0.72, -0.05, -1.0))
    _shaft(t, (0.35, 1.72, 0.75), way, 0.95, "tin", "red cloth", 2, 2.2)
    for i in range(3):
        t.trail(np.array((-1.15, 1.83, 2.35)) + (0, 0.05 * (i - 1), 0), way, 2.2, 0.36 - 0.08 * i, "light" if i else "steel", 5 + i, 5, 0.9, 6, 1, gives=0.2)
    for i in range(4):
        t.card(S.ring(160, 5 + i, "steel", 0.86, 0.05, 0, 11, 0.25), np.array((0.35, 1.72, 0.75)) + way * (0.22 - 0.55 * i), 0.65 + 0.34 * i, 0, 6, 0.8 - 0.12 * i, face=way, gives=0.2)
    S.box(t.s, (5.6, -1.2, -12.5), (6.5, 6.6, 4.4), "red rock", F.turned(12), 3, 0, edge=1.0)
    S.box(t.s, (5.6, 2.15, -12.5), (6.6, 0.35, 4.5), "dry grass", F.turned(12), 3, 0)
    t.foe("Trork Warrior", (5.05, 2.32, -11.4), -30, 2.3, dict(ArmR=(-10, 0, -10), ArmL=(-10, 0, 10)), face=(-60, 0, 0))
    W.cliff(t, 323, "dry grass", True)
    hour(t, "gold", ex=1.02, sat=1.12, glow=((0.32, 0.06, -1), "#ffe0a0", 8, 1.8))
    t.s.lamp((-1.8, 3.4, 3.4), "#fff0dc", 10, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.75, 1.0), 1.10), ((-0.02, 1.75, 1.2), 1.00, (2, 6)), ("#24385c", "#b08c64", "#fff0c0")


@scene
def Ricochet(t):
    """Not him. Him, then."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.25, 5.6), (0.0, 1.68, 0), 42, 0.05, 5.0
    a, b, c, d = (np.array(p) for p in ((-3.1, 2.55, 0.9), (-1.05, 1.95, 0.55), (0.55, 3.15, -0.2), (1.62, 1.55, 0.45)))
    t.foe("Goblin Guardian", (-1.45, 0.0, 0.0), 20, 2.05, dict(STRUCK), lean=(-14, 0), face=(10, -10, 14))
    S.box(t.s, (0.85, 1.75, -0.95), (1.15, 3.6, 1.15), "bark", F.turned(16), 3, 0, edge=1.0)
    t.foe("Goblin Food Bearer", (1.75, 0.0, 0.0), -30, 1.95, dict(STRUCK, ArmR=(-120, 0, -30), ArmL=(-120, 0, 30)), lean=(-20, 0), face=(-20, -16, 0))
    for p, q, w in ((a, b, 0.9), (b, c, 1.0), (c, d, 1.15)):         # the way it takes
        S.strip(t.s, p, q, 0.24, _line(), t.eye, 6, glow=w, from_=0.0, to=0.7, gives=0.3)
    for p, k in ((b, 1.45), (c, 1.15)):
        t.card(S.burst(112, int(k * 9), "light", 13, 0.18, 0.05), p, k, 12, 6, 1.3, gives=0.6)
        for i in range(9):
            r = t.rng.uniform(0, 6.283)
            t.trail(p + (math.cos(r) * 0.6, math.sin(r) * 0.6, 0.1), (math.cos(r), math.sin(r), 0), 0.42, 0.06, "light", 40 + i, 2, 1.5, 6, 1, w=64, h=12, gives=0.0)
    _shaft(t, d, d - c, 0.72, "gold", "red cloth", 5, 1.5)
    W.wood(t, "autumn", 327)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-1.4, 3.0, 3.2), "#fff0dc", 12, 0.3)
    t.one, t.cell, t.hue = ((0.55, 2.25, 0.2), 1.35), ((0.60, 2.30, 0.15), 1.35, (6, 5)), ("#180e34", "#5c3c5c", "#ffe0a0")


def _line(ramp="light", w=256, h=32):
    """The way something small and quick has taken: even, broken here and there."""
    key = ("line", str(ramp), w, h)
    if key not in S._TILES:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
        d = np.abs(y - h / 2) / (h * 0.34)
        n = S.cloudy(x / 9, y / 3, 7)
        S._TILES[key] = np.ascontiguousarray(np.dstack([S.tone(ramp, S.quant(np.clip(1.05 - 0.6 * d, 0, 1), 10)), np.where((d < 0.55 + 0.45 * x / w) & (n > 0.24 * (1 - x / w)), 255, 0)]).clip(0, 255).astype(np.uint8))
    return S._TILES[key]


@scene
def Harpoon(t):
    """Come here. There is somebody who wants to meet you."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.20, 5.4), (0.0, 1.62, 0), 42, 0.05, 4.4
    q = np.array((0.42, 1.72, 0.25))
    f = t.foe("Skeleton Archer", (0.62, 0.45, -0.25), -22, 2.25, dict(ArmR=(-60, 0, -80), ForeR=(-20, 0, 0), ArmL=(-60, 0, 80), ForeL=(-20, 0, 0), LegR=(40, 0, -10), LegL=(20, 0, 12), ShinR=(40, 0, 0), ShinL=(50, 0, 0), Jaw=(34, 0, 0)), lean=(26, 0), face=(-18, -6, 0))
    a = np.array((-1.55, 0.92, 2.65))
    d = q - a
    n = 15
    for i in range(n):                                               # a chain from it to us
        k = i / (n - 1)
        p = a + d * k * 0.86 + (0, -0.10 * math.sin(k * math.pi), 0)
        tn = toward(d) @ F.about("z", 90 * (i % 2)) @ F.about("x", 90)
        for x, y, w, h in ((-0.42, 0, 0.26, 1.2), (0.42, 0, 0.26, 1.2), (0, 0.56, 1.05, 0.26), (0, -0.56, 1.05, 0.26)):
            S.box(t.s, p + tn @ np.array((x, y, 0)) * 0.17, np.array((w, h, 0.28)) * 0.17, "iron", tn, i, 2, "steel", edge=1.5, tint=(1.5, 1.5, 1.6))
    e = d / np.linalg.norm(d)                                        # its head has hooks
    for i, w in enumerate((0.12, 0.26, 0.38, 0.30)):
        S.box(t.s, q + e * (0.20 - 0.14 * i), (w, 0.12, 0.15), "tin", toward(d), i, 2, "steel", edge=1.4)
    for r in range(4):
        tn = toward(d) @ F.about("z", 45 + 90 * r)
        S.box(t.s, q + tn @ np.array((0, 0.22, -0.18)), (0.09, 0.09, 0.42), "tin", tn @ F.about("x", 36), r, 2, "steel", edge=1.4)
    S.box(t.s, q - e * 0.55, (0.13, 0.13, 0.75), "planks", toward(d), 1, 2, edge=1.0)
    for i in range(12):
        o = t.rng.normal(0, 0.45, 3)
        t.trail(np.array((0.35, 1.45, 0.1)) + o + (0.3, 0.2, -0.3), -d, 1.6, 0.12, "steel", 5 + i, 2, 0.7, 6 if i % 2 else 0, 1, w=128, h=16, gives=0.0)
    for i in range(8):
        t.card(S.puff(64, 670 + i, "snow", 0.42, 0.95, count=9), (0.9 + 0.35 * i * 0.6, 0.25 + 0.05 * i, -0.8 - 0.3 * i), 0.5 + 0.06 * i, 30 * i, 5, full=False, mat="cloth", cast=False, leak=0.4)
    W.snowfield(t, 331)
    hour(t, "dusk", ex=1.05, sat=1.10)
    t.s.lamp((-1.4, 3.0, 3.4), "#fff0dc", 12, 0.3)
    t.one, t.cell, t.hue = ((0.25, 1.65, 0.4), 1.15), ((0.05, 1.52, 0.7), 1.00, (2,)), ("#141c44", "#4c5c94", "#ffe0c0")


@scene
def Pitfall(t):
    """A good pit, seen from where it is best."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, -1.35, 2.1), (0.0, 2.3, -0.3), 58, 0.05, 3.6
    R = 1.75
    for j in range(8):                                               # we are at the bottom; earth all round, roots in it, and up there the sky
        n = 14
        for i in range(n):
            a = i / n * 6.283 + 0.22 * (j % 2)
            k = 6.283 * R / n * 1.12
            d = np.array((math.cos(a), 0, math.sin(a)))
            S.box(t.s, d * (R + 0.14 * ((i * 7 + j * 3) % 3)) + (0, -2.0 + 0.62 * j, -0.3), (k, 0.66, 0.72), "soil" if (i + j) % 4 else "rock", toward(d), i + j, 1, edge=1.0)
            if (i * 5 + j * 3) % 7 == 0:
                S.box(t.s, d * (R - 0.35) + (0, -2.0 + 0.62 * j, -0.3), (0.08, 0.72, 0.08), "bark", F.about("z", 40 * math.sin(i)) @ F.about("x", 30 * math.cos(i)), i, 1)
    for i in range(16):                                              # its cover, coming down with him
        a = i / 16 * 6.283
        p = np.array((math.cos(a) * 1.25, 2.95 + 0.25 * math.sin(i * 2.1), math.sin(a) * 1.25 - 0.3))
        S.box(t.s, p, (0.08, 0.08, 1.05), "bark", F.turned(-math.degrees(a) + 90 + 20 * math.sin(i)) @ F.about("x", 24), i, 5, edge=1.0)
        S.quad(t.s, p + (0, -0.1, 0), 0.52, 0.52, S.t_leaves("leaf", i % 4, 0.5, 0.35).clip(0, 255).astype(np.uint8), (0.3 * math.sin(i), -1, 0.2), 40 * i, 5, "leaf", full=False)
    t.foe("Goblin Thief", (0.05, 1.75, -0.35), 8, 1.75, dict(ArmR=(-120, 0, -50), ForeR=(-10, 0, 0), ArmL=(-120, 0, 50), ForeL=(-10, 0, 0), LegR=(-40, 0, -24), LegL=(-20, 0, 26), ShinR=(20, 0, 0), ShinL=(10, 0, 0), Jaw=(44, 0, 0)), lean=(40, 0), foot=False, face=(4, 44, 0))
    for i in range(6):                                               # and what is down here with us
        a = i / 6 * 6.283 + 0.4
        for j in range(4):
            S.box(t.s, (math.cos(a) * 0.95, -1.75 + 0.27 * j, math.sin(a) * 0.95 - 0.3), (0.20 - 0.045 * j, 0.28, 0.20 - 0.045 * j), "planks", F.about("z", -10 * math.cos(a)) @ F.about("x", 10 * math.sin(a)), i, 2, edge=1.2)
    hour(t, "noon", ex=1.10, sat=1.14, front=0.0)
    t.s.lamp((0.6, 4.4, 0.9), "#fff4dc", 40, 0.4)
    t.s.lamp((-0.4, -0.6, 1.5), "#ffd8b0", 3.2, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.05, 2.0, -0.3), 1.05), ((0.05, 2.0, -0.3), 1.12, (4, 5)), ("#1c4c84", "#70bce8", "#ffffff")
