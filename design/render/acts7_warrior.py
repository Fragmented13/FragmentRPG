"""The Warrior's pictures (scenes7.py says what a scene is): Barnaby and Hester, axe, sword and lightning."""
import math

import numpy as np

import blocky as B
import fast3 as F
import places7 as W
import sets7 as S
from places7 import hour
from scenes7 import STRUCK, THROWN, facing, scene, toward

UP = (0, 1.0, 0)

@scene
def HeavyBlow(t):
    """He is in the air, the axe over his head, and we stand behind the one he means."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.75, 1.05, 6.1), (0.0, 2.02, 0), 45, 0.05, 6.1
    b = t.hero("Barnaby", 2, (-0.55, 0.72, -0.25), 30, None, turns={"R-Arm": ("=", -176, 0, 10), "R-Forearm": ("=", -26, 0, 0), "L-Arm": ("=", -172, 0, -12), "L-Forearm": ("=", -34, 0, 10), "R-Thigh": (-64, 0, -6), "L-Thigh": (-14, 0, 10), "R-Calf": (84, 0, 0), "L-Calf": (64, 0, 0)},
               right=(-46, 78, 0), lean=(10, 6), size=1.16, face=(24, 12, 4), cape=(-50, -36, -18))
    t.foe("Trork Sentry", (1.30, -0.45, 1.75), 206, 2.15, dict(ArmR=(-120, 0, 34), ForeR=(-70, 0, 0), ArmL=(-118, 0, -34), ForeL=(-66, 0, 0)), lean=(-8, 0), face=(214, -20, 0), layer=7)
    t.arc((-0.35, 2.35, -0.95), 4.3, 74, "light", 160, 0.22, 0.6, 3, layer=0)
    for i in range(7):
        t.trail((-0.55 + t.rng.uniform(-0.9, 0.9), 0.7 + t.rng.uniform(-0.2, 1.0), -1.1), (0.05, -1, 0.1), 2.4, 0.16, "steel", 5 + i, 3, 0.35, 0, 1, w=192, h=20, gives=0.0)
    W.keep(t, 6)
    hour(t, "dusk", ex=1.04, sat=1.12)
    t.debris(16, (-0.3, 0.3, 0.2), (0, 0.8, 0.3), (0.4, 1.8), 1.0, (0.04, 0.12), "slate", 4)
    t.s.lamp((-1.6, 3.2, 2.4), "#ffe0b0", 12, 0.3)
    t.one, t.cell, t.hue = ((-0.50, 2.60, -0.2), 1.35), ((-0.45, 2.75, -0.2), 1.25, (2, 0)), ("#1c0a24", "#7c2c2c", "#ffc060")


@scene
def Avalanche(t):
    """The first of them takes the others with him, and half the slope."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.95, 6.6), (0.0, 1.55, 0), 40, 0.05, 6.2
    t.hero("Barnaby", 1, (-2.05, 0.0, 0.2), 66, "attack", 200, lean=(10, 0), size=1.15, face=(56, 4, 0))
    for n, at, yaw, h, lean in (("Trork Warrior", (-0.15, 1.55, 0.3), -50, 2.15, (-58, 10)), ("Goblin Scrapper", (1.05, 1.15, 0.1), 20, 1.75, (-10, -78)), ("Goblin Thief", (1.90, 2.10, -0.3), -10, 1.7, (30, -150))):
        t.foe(n, at, yaw, h, dict(ArmR=(-70, 0, -70), ForeR=(-20, 0, 0), ArmL=(-110, 0, 60), LegR=(-60, 0, -14), LegL=(10, 0, 18), ShinR=(50, 0, 0), ShinL=(30, 0, 0), Jaw=(16, 0, 0)), lean=lean, foot=False)
    for i in range(34):                                              # the snow that goes with them
        k = t.rng.random()
        t.card(S.puff(64, 230 + i, "snow", 0.42, 1.0, count=11), (-1.2 + 4.3 * k, 0.15 + 1.9 * k * t.rng.random() ** 0.8, t.rng.uniform(-1.6, 1.0)), 0.6 + 0.95 * k * t.rng.uniform(0.6, 1.2), t.rng.uniform(-40, 40), 5 if i % 2 else 0, full=False, mat="cloth", cast=False, leak=0.4)
    for i in range(40):
        k = t.rng.uniform(0.06, 0.28)
        S.box(t.s, (t.rng.uniform(-1.0, 2.9), t.rng.uniform(0.2, 3.4), t.rng.uniform(-1.0, 1.6)), (k * 1.2, k, k), "snow", F.turned(i * 40) @ F.about("x", i * 27), i, 5, "snow", cast=False)
    t.arc((-1.05, 1.35, 0.6), 2.7, -24, "steel", 190, 0.26, 0.8, 4)
    t.card(S.burst(128, 3, "light", 13, 0.16, 0.05), (-0.62, 1.55, 0.75), 1.5, 0, 6, 1.0, gives=0.4)
    W.snowfield(t, 21)
    hour(t, "noon", ex=0.92, sun=(-0.6, 0.6, 0.25), sat=1.12)
    t.one, t.cell, t.hue = ((0.05, 1.50, 0.3), 1.45), ((0.05, 1.45, 0.3), 1.50, (4, 5, 6)), ("#1a2c78", "#6aa0e0", "#ffffff")


@scene
def CoiledBlow(t):
    """He has the swing ready, and with every breath it gets worse."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.5, 1.05, 5.2), (0.0, 1.55, 0), 39, 0.05, 4.9
    t.hero("Barnaby", 3, (0.0, 0.0, 0.0), 32, "windup", 240, turns={"Chest": (0, -26, 0), "R-Thigh": (-34, 0, -10), "L-Thigh": (20, 0, 14), "R-Calf": (34, 0, 0), "L-Calf": (20, 0, 0)}, lean=(12, 0), size=1.14, face=(30, 4, 0), cape=(18, 12, 8))
    n = 96                                                          # a spring of gold round him, tighter below
    for i in range(n):
        k = i / (n - 1)
        a, r, y = k * 6.283 * 4.2 + 0.5, 1.02 + 0.30 * k, 0.12 + 2.35 * k ** 1.15
        p = np.array((math.cos(a) * r, y, math.sin(a) * r))
        d = np.array((-math.sin(a) * r, 0.36, math.cos(a) * r))
        S.box(t.s, p, (0.10, 0.12, 6.283 * 4.2 * r / n * 1.15), "gold", toward(d), i, 2, "gold", edge=1.0)
        if i % 3 == 0:
            t.spark(p, 0.03, "light", 0.9, 3.5)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.86, 0.045, 0, 11, 0.30), (0, 0.05 + 0.01 * i, 0), 3.0 + 1.0 * i, 0, 1, 0.9 - 0.2 * i, face=(0, 1, 0.001), gives=0.4)
    W.temple(t, 81, "slate", "tile")
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.embers(50, (-1.8, 0.1, -1.4), (1.8, 3.4, 1.6), "light", (0.6, 1.0), (0.012, 0.035), 4.0)
    t.s.lamp((0.2, 0.9, 1.3), "#ffc850", 8, 0.3, hard=False)
    t.s.lamp((-1.6, 3.0, 2.2), "#ffe4c0", 9, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.70, 0.1), 1.20), ((0.0, 1.45, 0.1), 1.55, (2, 6)), ("#1a1038", "#6a3a5c", "#ffd060")


@scene
def Rodeo(t):
    """It has not asked for a rider."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 0.85, 6.6), (0.0, 1.95, 0), 41, 0.05, 6.4
    t.foe("Mosshorn", (0.10, 0.35, 0.0), 58, 2.35, dict(LegFL=(-60, 0, 0), ShinFL=(60, 0, 0), LegFR=(-46, 0, 0), ShinFR=(70, 0, 0), LegHL=(34, 0, 0), LegHR=(20, 0, 0), Head=(-18, 0, 6), Jaw=(20, 0, 0)), lean=(-24, 0), metal=None)
    t.hero("Barnaby", 1, (-0.58, 1.72, -0.15), 58, None, turns={"R-Thigh": (-64, 0, -40), "L-Thigh": (-64, 0, 40), "R-Calf": (60, 0, 0), "L-Calf": (60, 0, 0), "R-Arm": (-150, 0, -26), "R-Forearm": (-20, 0, 0), "L-Arm": (-52, 0, 10), "L-Forearm": (-30, 0, 0)}, hold=[], lean=(6, -8), size=0.98, face=(40, -4, -6))
    for i in range(14):
        t.card(S.puff(64, 270 + i, "sand", 0.40, 0.95, thin=0.0 if i % 2 else 0.2), (t.rng.uniform(-2.2, 1.6), t.rng.uniform(0.0, 0.5), t.rng.uniform(-1.4, 0.9)), t.rng.uniform(0.6, 1.2), t.rng.uniform(-30, 30), 5, full=False, mat="cloth", cast=False)
    t.debris(26, (-0.3, 0.2, 0.2), (0, 0.8, 0.3), (0.4, 2.0), 1.0, (0.05, 0.15), "soil", 4)
    W.meadow(t, 31, hill=0.8)
    hour(t, "noon", ex=0.98, sat=1.14)
    t.s.lamp((-1.4, 3.0, 3.0), "#fff0d8", 9, 0.3)
    t.one, t.cell, t.hue = ((0.05, 2.15, 0.2), 1.45), ((0.05, 2.0, 0.2), 1.75, (2, 4)), ("#1a3c70", "#6ab0e0", "#f0ffff")


@scene
def Cleave(t):
    """One stroke, three of them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 6.2), (0.0, 1.55, 0), 40, 0.05, 5.6
    t.hero("Hester", 2, (0.0, 0.0, 1.15), 180, "attack", 180, turns={"Chest": (0, 30, 0), "R-Arm": (-20, 0, -40)}, lean=(12, 0), size=0.98, face=(150, 4, 0), layer=7, cape=(20, 14, 8))
    for n, x, z, yaw, h, lean in (("Goblin Scrapper", -1.75, -0.5, 34, 1.95, (-26, 14)), ("Trork Warrior", 0.10, -1.1, 0, 2.35, (-22, 0)), ("Goblin Mace", 1.85, -0.5, -34, 2.05, (-24, -14))):
        t.foe(n, (x, 0.12, z), yaw, h, dict(ArmR=(-50, 0, -70), ForeR=(-30, 0, 0), ArmL=(-60, 0, 70), ForeL=(-30, 0, 0), LegR=(-36, 0, -8), LegL=(8, 0, 10), Jaw=(18, 0, 0)), lean=lean, face=(yaw * 0.6, -8, 0))
    t.arc((0.0, 1.15, 0.25), 4.7, 90, "light", 200, 0.26, 0.75, 3, face=(0, 0.62, 1.0))
    t.arc((0.0, 1.10, 0.20), 4.0, 84, "steel", 170, 0.20, 0.6, 7, face=(0, 0.62, 1.0))
    for x in (-1.45, 0.05, 1.5):
        t.card(S.burst(96, int(5 + x * 3), "light", 11, 0.18, 0.06), (x, 1.25 + 0.2 * (x == 0.05), 0.3 - 0.45 * abs(x == 0.05)), 0.95, 20 * x, 6, 1.2, gives=0.5)
    W.canyon(t, 61)
    hour(t, "gold", ex=1.0, sat=1.14)
    t.debris(26, (0, 1.2, 0.0), (0, 0.6, 0.4), (0.5, 2.6), 1.2, (0.04, 0.12), "red rock", 4)
    t.s.lamp((0.0, 2.6, 2.6), "#fff0d0", 8, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.0), 1.55), ((0.0, 1.10, 0.25), 2.05, (6,)), ("#201a48", "#a8703c", "#fff0b0")


@scene
def Whirlwind(t):
    """He turns, and does not stop."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 1.75, 6.2), (0.0, 1.42, 0), 41, 0.05, 6.0
    t.hero("Barnaby", 2, (0.0, 0.05, 0.0), -30, "attack", 200, turns={"R-Arm": (10, 0, -60), "L-Arm": (0, 0, 60), "Chest": (0, 20, 0), "R-Thigh": (-10, 0, -14), "L-Thigh": (16, 0, 14)}, size=1.12, face=(6, 2, 0), cape=(60, 30, 10))
    for i, (y, k, r, ramp, g) in enumerate(((0.35, 2.9, 20, "steel", 0.55), (0.85, 3.7, 140, "steel", 0.65), (1.35, 4.4, 255, "light", 0.75), (1.90, 4.0, 40, "steel", 0.60), (2.45, 3.3, 170, "steel", 0.45))):
        t.arc((0.0, y, 0.0), k, r, ramp, 230, 0.20, g, 3 + i, face=(0.0, 1.0, 0.34 if i else 0.3), layer=6)
        t.arc((0.0, y + 0.06, 0.0), k * 0.92, r + 180, ramp, 170, 0.15, g * 0.7, 13 + i, face=(0.0, 1.0, 0.34), layer=6)
    for n, at, yaw, lean in (("Goblin Scrapper", (-2.05, 2.25, -0.4), 70, (-30, 70)), ("Goblin Thief", (2.15, 2.55, -0.8), -40, (20, -130)), ("Goblin Miner", (1.75, 1.05, 0.9), -70, (-50, -30))):
        t.foe(n, at, yaw, 1.6, dict(ArmR=(-70, 0, -70), ArmL=(-110, 0, 60), LegR=(-60, 0, -14), LegL=(10, 0, 18), ShinR=(50, 0, 0), ShinL=(30, 0, 0), Jaw=(16, 0, 0)), lean=lean, foot=False)
    for i in range(60):
        a, y = t.rng.uniform(0, 6.283), t.rng.uniform(0.1, 3.4)
        r = 1.0 + 0.45 * y + t.rng.uniform(-0.2, 0.6)
        k = t.rng.uniform(0.06, 0.15)
        S.box(t.s, (math.cos(a) * r, y, math.sin(a) * r * 0.9), (k * 1.6, k * 0.3, k), "autumn leaves" if i % 3 else "soil", F.turned(math.degrees(-a)) @ F.about("x", i * 33), i, 5, "leaf" if i % 3 else "stone", tex=S.tile("dry grass", i) if i % 3 else None, cast=False)
    W.meadow(t, 37, "dry grass", "autumn", None, 0.8)
    hour(t, "gold", ex=1.0, sat=1.12, sun=(0.75, 0.5, -0.3))
    t.s.lamp((-1.2, 3.2, 3.0), "#ffecd0", 10, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.2), 1.35), ((0.0, 1.35, 0.0), 2.05, (2, 6)), ("#1c2a50", "#7a8cae", "#ffffff")


@scene
def RedHarvest(t):
    """She reaps, and what they took comes back to her."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.4, 0.75, 5.8), (0.0, 1.55, 0), 41, 0.05, 5.5
    t.hero("Hester", 3, (-0.45, 0.0, 0.0), 48, "attack", 200, turns={"R-Arm": (6, 0, -52), "Chest": (0, 18, 0), "R-Thigh": (-26, 0, -6), "L-Thigh": (24, 0, 8)}, lean=(10, 0), size=1.16, face=(38, 2, 0), cape=(50, 28, 10))
    t.arc((0.25, 1.15, 0.45), 4.0, 56, "blood", 210, 0.26, 0.9, 5, face=(0.1, 0.55, 1.0))
    for i, (n, x, z, h) in enumerate((("Goblin Scrapper", 1.75, -0.8, 1.7), ("Goblin Mace", 2.45, 0.2, 1.8))):
        t.foe(n, (x, 0.05, z), -60, h, dict(ArmR=(-60, 0, -70), ArmL=(-50, 0, 70), LegR=(-40, 0, -8), LegL=(8, 0, 10), Jaw=(18, 0, 0)), lean=(-34, 0), face=(-46, -8, 0))
    for i in range(44):                                              # drops of red on their way to her
        k = t.rng.random()
        at = (1.9 - 2.2 * k, 1.35 + 1.1 * math.sin(k * 3.0) + t.rng.normal(0, 0.16), 0.2 + t.rng.normal(0, 0.3))
        q = t.rng.uniform(0.04, 0.12) * (0.6 + 0.6 * math.sin(k * 3.1))
        S.box(t.s, at, (q, q, q), "red rock", F.turned(i * 30) @ F.about("z", i * 43), i, 6, "light", tex=S.pane(32, 32, 3, "blood", 0.60, 0, 1.0, 0.0), glow=1.2, from_=0.2, to=0.9, cast=False)
    S.tufts(t.s, S.scatter(170, (-3.6, 3.6), (-6.0, 2.6), 5, 0.0), "autumn", 0.95, "blood", 1, 3)
    W.meadow(t, 41, "dry grass", "autumn", "blood", 0.7)
    hour(t, "ember", ex=1.02, sat=1.05, glow=((0.3, 0.09, -1), "#ffb060", 9, 1.6))
    t.s.lamp((-1.6, 2.8, 2.6), "#ffd8c0", 10, 0.3)
    t.one, t.cell, t.hue = ((-0.25, 1.65, 0.2), 1.25), ((0.25, 1.15, 0.45), 1.85, (6,)), ("#1a0412", "#6c1420", "#ff6a50")


@scene
def CrossCut(t):
    """Two strokes, one mark."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.6), (0.0, 1.72, 0), 39, 0.05, 5.0
    t.foe("Void Fiend", (0.0, 0.05, -0.75), 0, 2.75, dict(ArmR=(-40, 0, -76), ForeR=(-40, 0, 0), ArmL=(-40, 0, 76), ForeL=(-40, 0, 0), LegL=(-10, 0, 10), LegR=(-10, 0, -10)), lean=(-14, 0), face=(0, -8, 0))
    for r, sd, ramp in ((42, 3, "lava"), (138, 8, "lava")):
        a = math.radians(r)
        d = np.array((math.cos(a), math.sin(a), 0))
        S.strip(t.s, np.array((0, 1.72, 0.55)) - d * 2.55, np.array((0, 1.72, 0.55)) + d * 2.55, 0.62, _cut(sd), t.eye, 6, glow=1.0, from_=0.05, to=0.7, gives=0.5)
    t.card(S.burst(144, 9, "light", 15, 0.18, 0.05), (0, 1.72, 0.75), 2.0, 8, 6, 1.1, gives=0.5)
    for i in range(46):
        d = t.rng.normal(0, 1, 3) * (1, 1, 0.5)
        d /= np.linalg.norm(d)
        t.spark(np.array((0, 1.72, 0.7)) + d * t.rng.uniform(0.4, 2.2), t.rng.uniform(0.015, 0.06), "lava", t.rng.uniform(0.6, 1.0), 4.0)
    W.temple(t, 91, "void brick", "tile")
    hour(t, "night", ex=1.08, seed=4)
    t.s.lamp((0.0, 1.8, 1.8), "#ffb060", 15, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0, 1.75, 0.4), 1.35), ((0, 1.72, 0.6), 1.55, (6,)), ("#1c0a20", "#7a2a24", "#ffc060")


def _club(t, a, b, layer=4, k=1.0):
    """A trork's club: a shaft from a to b, an iron head with its spikes at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    n = np.linalg.norm(d)
    tn = toward(d)
    S.box(t.s, (a + b) / 2, (0.13 * k, 0.13 * k, n), "bark", tn, 1, layer, edge=1.0)
    S.box(t.s, b, (0.40 * k, 0.40 * k, 0.58 * k), "dark planks", tn, 2, layer, edge=1.1)
    for i in (-1, 1):
        S.box(t.s, b + tn @ np.array((0, 0, 0.20 * i * k)), (0.45 * k, 0.45 * k, 0.09 * k), "iron", tn, 3, layer, edge=1.2)
    for i in range(8):
        q = tn @ F.about("z", 45 * i)
        S.box(t.s, b + q @ np.array((0, 0.25 * k, 0.09 * k * (1 if i % 2 else -1))), (0.08 * k, 0.20 * k, 0.08 * k), "iron", q, i, layer, edge=1.4)


def _cut(seed=1, w=256, h=48, ramp="lava"):
    """A cut that glows: a white line, thick in the middle, fire along both sides."""
    key = ("cut", seed, w, h, str(ramp))
    if key not in S._TILES:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
        t = np.abs(x / w - 0.5) * 2
        half = h * 0.40 * np.clip(1 - t ** 1.7, 0, 1) ** 0.9
        n = S.cloudy(x / 12, y / 5, seed)
        d = np.abs(y - h / 2) / np.maximum(half * (0.6 + 0.7 * n), 0.4)
        v = np.clip(1.25 - d, 0, 1)
        S._TILES[key] = np.ascontiguousarray(np.dstack([S.tone(ramp, S.quant(0.16 + 0.84 * v ** 0.75, 12)), np.where((d < 1) & (half > 0.5), 255, 0)]).clip(0, 255).astype(np.uint8))
    return S._TILES[key]


@scene
def Shatter(t):
    """There was a door behind which a goblin felt safe."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.5, 1.15, 5.8), (0.0, 1.62, 0), 40, 0.05, 5.4
    t.hero("Barnaby", 2, (-1.55, 0.0, 0.0), 62, "attack", 160, turns={"R-Thigh": (-24, 0, -6), "L-Thigh": (26, 0, 8)}, lean=(14, 0), size=1.24, face=(50, 4, 0), cape=(30, 20, 10))
    t.foe("Goblin Guardian", (1.55, 0.05, -0.5), -46, 2.25, dict(ArmR=(-110, 0, 30), ForeR=(-70, 0, 0), ArmL=(-40, 0, 90), LegR=(-30, 0, -6), LegL=(16, 0, 8)), lean=(-20, 0), face=(-34, -8, 0), hide=())
    c = np.array((0.35, 1.60, 0.35))
    for i in range(30):                                              # the door, in splinters
        d = np.array((t.rng.uniform(0.0, 1.0), t.rng.normal(0, 0.75), t.rng.normal(0.15, 0.6)))
        d /= np.linalg.norm(d)
        tn = F.turned(t.rng.uniform(0, 180)) @ F.about("z", t.rng.uniform(0, 180)) @ F.about("x", t.rng.uniform(0, 180))
        S.box(t.s, c + d * t.rng.uniform(0.3, 1.9), (t.rng.uniform(0.08, 0.22), t.rng.uniform(0.4, 1.1), 0.09), "planks", tn, i, 5, "wood", edge=0.9)
    for i in range(6):
        S.box(t.s, c + t.rng.normal(0, 0.8, 3), (0.62, 0.12, 0.06), "iron", F.turned(i * 50) @ F.about("z", i * 37), i, 5, "steel", edge=1.0)
    t.card(S.burst(176, 5, "light", 17, 0.16, 0.05), c + (0, 0, -0.2), 3.2, 12, 6, 0.8, gives=0.6)
    W.keep(t, 14, gate=False)
    hour(t, "dusk", ex=1.05, sun=(-0.5, 0.4, -0.7), sat=1.1)
    t.s.lamp(c + (-0.2, 0.3, 1.2), "#ffd890", 12, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.25, 1.65, 0.35), 1.30), ((0.35, 1.60, 0.35), 1.45, (5, 6)), ("#1a0c24", "#6c3a24", "#ffe0a0")


@scene
def Rally(t):
    """He stands on the rock with the axe up, and the sun comes up behind it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 0.65, 6.2), (0.0, 1.98, 0), 43, 0.05, 6.0
    for x, y, z, k, i in ((0.0, -0.05, 0.0, 1.5, 1), (-0.75, -0.25, 0.35, 1.1, 2), (0.85, -0.30, 0.25, 1.2, 3), (0.15, -0.35, 0.85, 1.0, 4)):
        S.box(t.s, (x, y + 0.10, z), (k, 0.80, k * 0.9), "boulder", F.turned(i * 23) @ F.about("z", 4 * (i - 2)), i, 1, edge=1.2)
        S.box(t.s, (x, y + 0.52, z), (k * 0.92, 0.10, k * 0.8), "grass", F.turned(i * 23) @ F.about("z", 4 * (i - 2)), i, 1)
    t.hero("Barnaby", 2, (0.0, 0.50, 0.0), 24, None, turns={"R-Arm": ("=", -172, 0, -8), "R-Forearm": ("=", -8, 0, 0), "L-Arm": (-10, 0, 46), "L-Forearm": (-70, 0, 0), "R-Thigh": (-30, 0, -6), "R-Calf": (34, 0, 0), "L-Thigh": (12, 0, 8)}, right=(-6, 66, 6), size=1.10, face=(30, -10, 0), cape=(48, 30, 14))
    for n, x, z, yaw, st in (("Linnet", -1.75, -0.9, 34, 1), ("Nell", -2.55, -0.2, 46, 2), ("Quince", 1.75, -0.9, -30, 1), ("Kit", 2.60, -0.3, -44, 2)):
        t.hero(n, st, (x, 0.0, z), yaw, "victory", 400, size=0.98, face=(yaw * 0.7, -14, 0), layer=3)
    for i in range(15):                                              # rays from the axe
        a = math.radians(-90 + i * 24 + 7)
        d = np.array((math.cos(a), math.sin(a), 0.0))
        S.strip(t.s, np.array((-0.18, 3.05, -0.9)) + d * 0.9, np.array((-0.18, 3.05, -0.9)) + d * (3.2 + 0.9 * (i % 2)), 0.42, S.comet(192, 32, 3 + i, "light", 3), t.eye, 0, glow=0.42, from_=0.05, to=0.7, gives=0.0)
    W.cliff(t, 24, sea=False)
    hour(t, "dawn", ex=1.02, sat=1.12, glow=((0.47, 0.20, -1), "#ffd080", 7, 2.2))
    t.embers(40, (-2.4, 0.6, -1.2), (2.4, 3.8, 1.6), "light", (0.6, 1.0), (0.012, 0.035), 3.5)
    t.s.lamp((-1.4, 3.0, 2.8), "#ffdca8", 11, 0.3)
    t.glints = [((-0.16, 3.40, 0.1), 70, "#fff0c0", 10)]
    t.one, t.cell, t.hue = ((0.0, 2.45, 0.0), 1.30), ((-0.10, 2.95, 0.0), 1.05, (2, 0)), ("#2a1038", "#b0542c", "#ffd070")


@scene
def Sunder(t):
    """She calls the storm down into the blade, and brings it with her."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.5, 0.95, 5.9), (0.0, 1.75, 0), 41, 0.05, 5.7
    b = t.hero("Hester", 2, (-0.85, 0.0, 0.1), 60, "attack", 170, turns={"R-Thigh": (-34, 0, -6), "L-Thigh": (26, 0, 8), "R-Calf": (20, 0, 0)}, lean=(16, 0), size=1.18, face=(52, 6, 0), cape=(46, 30, 12))
    f = t.foe("Goblin Guardian", (1.25, 0.05, -0.35), -52, 2.45, dict(STRUCK, ArmR=(-40, 0, -84)), lean=(-26, 0), face=(-40, -10, 0))
    h = np.array((0.55, 1.62, 0.45))                                 # where the edge meets the plate
    t.flash((-1.55, 4.6, -0.6), h, 1.5, 3, "storm", 1.8, forks=5, w=288, h=96)
    t.flash((0.65, 4.7, -0.9), h + (0, 0, -0.2), 0.9, 9, "storm", 1.2, forks=3)
    for i in range(7):                                               # it runs on over the plate and into the ground
        a = i * 0.9 + 0.3
        t.flash(h, h + np.array((1.15 * math.cos(a) + 0.3, 1.0 * math.sin(a) - 0.2, 0.25)), 0.42, 20 + i, "storm", 1.4, forks=2, w=128, h=40)
    t.card(S.burst(144, 5, "storm", 15, 0.18, 0.05), h + (0, 0, 0.1), 1.9, 0, 6, 1.3, gives=0.6)
    t.arc((-0.15, 1.75, 0.35), 2.9, 20, "storm", 150, 0.20, 0.8, 6)
    t.debris(18, h, (0.6, 0.5, 0.3), (0.4, 1.7), 0.9, (0.05, 0.16), "iron", 4)
    W.cliff(t, 27, "dusk grass", True)
    hour(t, "storm", ex=1.08, sat=1.12)
    t.s.lamp(h + (-0.1, 0.3, 1.0), "#9fe8ff", 14, 0.3, hard=False)
    t.s.lamp((-1.9, 2.8, 2.6), "#cfe0ff", 8, 0.3)
    t.one, t.cell, t.hue = ((0.10, 1.85, 0.2), 1.30), ((0.35, 1.95, 0.3), 1.45, (6, 2)), ("#0a1430", "#2a5890", "#c8f4ff")


@scene
def Execute(t):
    """The great swing, seen from where the small one stands."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 0.42, 4.9), (0.0, 1.75, 0), 47, 0.05, 4.6
    t.hero("Barnaby", 3, (-0.55, 0.0, -0.85), 14, None, turns={"R-Arm": ("=", -104, 0, 14), "R-Forearm": ("=", -20, 0, 0), "L-Arm": ("=", -78, 0, -22), "L-Forearm": ("=", -46, 0, 0), "R-Thigh": (-26, 0, -12), "L-Thigh": (10, 0, 12), "R-Calf": (20, 0, 0)}, hold=[], lean=(6, 0), size=1.34, face=(14, 18, 0), cape=(44, 30, 14))
    m = t.model("Moment_Great_Warrior", "Loop", 200, (0.66, 2.62, 0.30), F.about("z", 128) @ F.about("y", 14), 1.22, 2, metal="both", middle="mid")
    t.arc((-0.15, 2.05, -0.2), 5.0, 58, "lava", 175, 0.24, 0.75, 5, layer=0)
    t.arc((-0.15, 2.05, -0.3), 4.2, 50, "light", 150, 0.14, 0.6, 9, layer=0)
    t.foe("Goblin Scrapper", (0.85, -0.05, 1.25), 200, 0.95, dict(ArmR=(-150, 0, 30), ArmL=(-150, 0, -30), ForeR=(-40, 0, 0), ForeL=(-40, 0, 0)), lean=(-10, 0), layer=7)
    W.keep(t, 19, "red rock", gate=False)
    hour(t, "ember", ex=1.02, sat=1.08)
    t.embers(90, (-2.4, 0.2, -1.6), (2.4, 4.2, 1.8))
    t.s.lamp((1.2, 2.6, 1.6), "#ff9a40", 16, 0.3, hard=False)
    t.s.lamp((-1.6, 2.2, 2.4), "#ffd8b0", 7, 0.3)
    t.glints = [((0.95, 2.35, 0.6), 84, "#ffe8b0", 14)]
    t.one, t.cell, t.hue = ((0.15, 2.40, 0.1), 1.35), ((0.45, 2.70, 0.3), 1.15, (2, 0)), ("#240610", "#8a2418", "#ffa040")


@scene
def Clash(t):
    """Both want it. Neither gives."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.95, 5.7), (0.0, 1.62, 0), 40, 0.05, 5.4
    t.hero("Hester", 1, (-1.10, 0.0, 0.05), 74, None, turns={"R-Arm": ("=", -112, 0, -6), "R-Forearm": ("=", -26, 0, 0), "L-Arm": ("=", -94, 0, 12), "L-Forearm": ("=", -40, 0, 14), "R-Thigh": (-34, 0, -6), "L-Thigh": (30, 0, 8), "R-Calf": (22, 0, 0)}, right=(-40, 0, -10), lean=(18, 0), size=1.18, face=(40, 2, 0), cape=(50, 34, 16))
    _club(t, (0.75, 1.55, 0.45), (-0.45, 2.75, 0.30))
    t.foe("Trork Chieftain", (1.20, 0.0, -0.05), -76, 2.45, dict(ArmR=(-96, 0, 16), ForeR=(-30, 0, 0), ArmL=(-88, 0, -16), ForeL=(-44, 0, 0), LegR=(-30, 0, -6), LegL=(26, 0, 6), Jaw=(24, 0, 0)), lean=(16, 0), face=(-66, 0, 0))
    c = np.array((0.05, 2.02, 0.35))
    for i in range(26):                                              # sparks fly off where they meet
        a = t.rng.uniform(0, 6.283)
        d = np.array((math.cos(a), math.sin(a) * 0.9, t.rng.uniform(-0.2, 0.7)))
        l = t.rng.uniform(0.5, 1.7)
        t.trail(c + d * l, d, 0.35 + 0.25 * l, 0.07, "light", 40 + i, 2, 1.6, 6, 1, w=96, h=12, gives=0.0)
    t.card(S.burst(176, 7, "light", 13, 0.14, 0.05), c + (0, 0, 0.1), 2.3, 14, 6, 1.1, gives=0.7)
    for i in range(130):
        at = np.array((t.rng.uniform(-3.2, 3.2), t.rng.uniform(0.0, 4.2), t.rng.uniform(-2.5, 2.8)))
        S.box(t.s, at, (0.012, t.rng.uniform(0.25, 0.6), 0.012), "ice", F.about("z", -12), i, 6, "light", glow=0.7, from_=0.0, to=0.5, cast=False, gives=0.0)
    S.box(t.s, (0, -0.02, -0.5), (26, 0.06, 10), "tile", None, 2, 1, "wet", rough=0.12, shine=0.10)
    W.temple(t, 44, "slate", "tile", broken=True)
    hour(t, "storm", ex=1.10, sat=1.1)
    t.s.lamp(c + (0, 0.1, 0.9), "#ffd890", 13, 0.25, hard=False)
    t.s.lamp((-2.2, 2.6, 2.2), "#bcd4ff", 8, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.95, 0.3), 1.25), ((0.05, 1.95, 0.3), 1.30, (2, 4, 6)), ("#0c1830", "#36587c", "#ffe0a0")


@scene
def BrokenDie(t):
    """A die that will not be thrown again: the axe went through its twenty."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.75, 5.4), (0.0, 1.45, 0), 39, 0.06, 5.0
    c = np.array((0.0, 1.38, 0.15))
    S.d20(t.s, c, 1.16, F.turned(6) @ F.about("x", -4) @ F.about("z", 4), 20, "slate", "bone", 0.86, "stone", 2, crack=5, burst_=0.20, edge=1.1)
    S.d20(t.s, c, 0.92, F.turned(6) @ F.about("x", -4) @ F.about("z", 4), 20, "lava", "lava", 0.9, "light", 2, numbers=False, glow=1.5, from_=0.0, to=0.6)
    t.model("Moment_Great_Warrior", "Loop", 200, c + (0.55, 1.42, 0.10), F.about("z", -18) @ F.about("y", 60), 1.12, 3, metal="both", middle="mid")
    for i in range(30):
        a = t.rng.uniform(0, 6.283)
        d = np.array((math.cos(a), math.sin(a) * 0.8 + 0.2, t.rng.uniform(-0.3, 0.8)))
        k = t.rng.uniform(0.05, 0.20)
        S.box(t.s, c + d * t.rng.uniform(1.15, 2.1), (k, k * 0.7, k), "slate", F.turned(i * 40) @ F.about("x", i * 33), i, 5, edge=1.2)
    for i in range(24):
        a = t.rng.uniform(0, 6.283)
        d = np.array((math.cos(a), math.sin(a) * 0.9, t.rng.uniform(0.0, 0.7)))
        t.trail(c + d * t.rng.uniform(1.4, 2.4), d, 0.6, 0.06, "lava", 40 + i, 2, 1.8, 6, 1, w=96, h=12, gives=0.0)
    W.arena(t, 16)
    hour(t, "night", ex=1.10, seed=5)
    t.s.lamp(c + (0.2, 0.9, 1.5), "#ff7a34", 12, 0.3, hard=False)
    t.s.lamp((-1.9, 3.2, 2.6), "#c8d4ff", 13, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.1), 1.35), ((0.0, 1.48, 0.1), 1.40, (2, 3, 6)), ("#10102a", "#3c3c6c", "#ff7a34")


@scene
def BreakingPoint(t):
    """Everything they did to it comes out at once."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.25, 0.85, 6.0), (0.0, 1.72, 0), 41, 0.05, 5.6
    t.foe("Firesteel Golem", (0.0, 0.0, -0.45), 6, 2.9, dict(ArmR=(-20, 0, -86), ForeR=(-20, 0, 0), ArmL=(-20, 0, 86), ForeL=(-20, 0, 0), LegR=(-10, 0, -12), LegL=(-10, 0, 12)), lean=(-16, 0), face=(6, -26, 0))
    c = np.array((0.0, 1.52, 0.45))
    ramps = ("lava", "ice", "venom", "light", "violet", "storm")
    for i in range(18):                                              # a ray of its own colour for each thing that ailed it
        a = i / 18 * 6.283 + 0.17
        d = np.array((math.cos(a), math.sin(a), 0.0))
        l = 2.3 + 1.0 * (i % 3) / 2 + t.rng.uniform(0, 0.4)
        S.strip(t.s, c + d * 0.25 + (0, 0, -1.7), c + d * l + (0, 0, -1.7), 0.62, _cut(50 + i, 192, 48, ramps[i % 6]), t.eye, 0, glow=1.05, from_=0.05, to=0.7, gives=0.2)
    for i in range(7):                                               # and through the cracks of its breast
        a = math.radians(-206 + 232 * i / 6)
        d = np.array((math.cos(a), math.sin(a), 0.45))
        S.strip(t.s, c + d * 0.12, c + d * (0.75 + 0.35 * (i % 2)), 0.26, _cut(80 + i, 128, 32, ramps[(i * 5) % 6]), t.eye, 6, glow=1.2, from_=0.05, to=0.7, gives=0.3)
    t.card(S.burst(112, 5, "light", 13, 0.24, 0.05), c + (0, 0, 0.15), 1.05, 0, 6, 1.4, gives=0.8)
    for i in range(20):                                              # its plates fly
        a = t.rng.uniform(0, 6.283)
        d = np.array((math.cos(a), math.sin(a), t.rng.uniform(0.0, 0.8)))
        k = t.rng.uniform(0.12, 0.34)
        S.box(t.s, c + d * t.rng.uniform(0.9, 2.2), (k, k, 0.07), "iron", F.turned(i * 47) @ F.about("x", i * 31), i, 5, "steel", edge=1.2)
    for i in range(36):
        d = t.rng.normal(0, 1, 3) * (1, 1, 0.6)
        d /= np.linalg.norm(d)
        t.spark(c + d * t.rng.uniform(0.7, 2.6), t.rng.uniform(0.02, 0.06), ramps[i % 6], 0.75, 4.0)
    W.mine(t, 25)
    hour(t, "cave", ex=1.10, sat=1.14)
    t.s.lamp(c + (0, 0.2, 1.2), "#fff0c8", 14, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.95, 0.0), 1.55), ((0.0, 1.95, 0.0), 1.50, (0, 4, 6)), ("#0c0a20", "#33305c", "#fff0c0")


@scene
def WarBanner(t):
    """Where it stands, they stand."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.9, 0.55, 5.8), (0.15, 1.85, 0), 42, 0.05, 5.5
    t.model("Guest_Banner", "Loop", 600, (-0.35, 0.0, 0.0), F.turned(10) @ F.about("z", 5), 1.36, 2, "cloth", metal="gold", middle=None)
    t.hero("Barnaby", 1, (0.95, 0.0, -0.75), -20, None, turns={"R-Arm": (-20, 0, -30), "L-Arm": (-30, 0, 30), "R-Forearm": (-50, 0, 0), "L-Forearm": (-60, 0, 0)}, hold=[], size=1.02, face=(-8, -8, 0), cape=(48, 30, 14), layer=3)
    for i in range(9):                                               # its light runs over the ground
        t.card(S.ring(192, 5 + i % 3, "light", 0.86, 0.040, 0, 11, 0.36), (-0.35, 0.05 + 0.012 * i, 0), 1.2 + 0.75 * i, 0, 1, 0.95 - 0.09 * i, face=(0, 1, 0.001), gives=0.25)
    t.debris(16, (-0.35, 0.05, 0.1), (0, 1, 0.2), (0.3, 1.0), 0.8, (0.05, 0.14), "soil", 4)
    W.cliff(t, 28)
    hour(t, "violet", ex=1.06, sat=1.14)
    t.stars = 0.6
    t.embers(40, (-2.4, 0.2, -1.2), (2.4, 3.8, 1.6), "light", (0.6, 1.0), (0.012, 0.035), 3.5)
    t.s.lamp((-0.6, 0.6, 1.7), "#ffc860", 10, 0.3, hard=False)
    t.s.lamp((-1.6, 3.0, 2.6), "#ffe0c0", 10, 0.3)
    t.one, t.cell, t.hue = ((0.10, 2.55, 0.0), 1.45), ((0.10, 2.75, 0.0), 1.30, (2,)), ("#0c2030", "#2c6a7c", "#ffd070")


@scene
def BattleCry(t):
    """One blows, and all the others are already running."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 0.80, 5.2), (0.0, 1.55, 0), 44, 0.05, 4.0
    horn = np.array((-0.55, 1.50, 1.35))                             # a horn of a beast, bent, with gold about its mouth
    p, d = horn + (-0.95, -0.42, 0.1), np.array((0.72, 0.10, 0.10))
    for i in range(13):
        k = i / 12
        a = math.radians(-36 + 74 * k)
        d = np.array((math.cos(a), math.sin(a), 0.22))
        d /= np.linalg.norm(d)
        w = 0.11 + 0.42 * k ** 1.35
        S.box(t.s, p, (w, w, 0.185), "bone" if i % 4 != 3 and i < 11 else "gold", toward(d, 8 * i), i, 2, mat="stone" if i % 4 != 3 and i < 11 else "gold", edge=1.2)
        p = p + d * 0.15
    S.box(t.s, p - d * 0.03, (0.44, 0.44, 0.10), "ebony", toward(d, 96), 1, 2, tint=(0.3, 0.2, 0.2))
    S.hand(t.s, horn + (-0.42, -0.72, 0.18), F.turned(20) @ F.about("x", -70) @ F.about("z", 20), 0.46, "brown", "red cloth", True, "red cloth", 2)
    for i in range(3):                                               # what comes out of it
        t.arc(p + (0, 0, 0.1), 1.0 + 0.62 * i, math.degrees(math.atan2(d[1], d[0])), "light", 96, 0.13, 1.2 - 0.25 * i, 5 + i)
    for n, x, z, yaw, st, act in (("Barnaby", 1.72, -1.35, -14, 2, "windup"), ("Nell", 0.30, -2.1, 0, 2, None), ("Kit", 2.75, -2.4, -18, 2, None), ("Quince", -1.15, -2.3, 10, 1, "windup")):
        t.hero(n, st, (x, 0.08, z), yaw, act, 300, turns={"R-Thigh": (-56, 0, -4), "R-Calf": (50, 0, 0), "L-Thigh": (30, 0, 4), "L-Calf": (52, 0, 0)}, lean=(16, 0), size=1.04, face=(yaw, 2, 0), cape=(56, 36, 18), layer=3)
    for i in range(16):
        t.card(S.puff(64, 290 + i, "sand", 0.42, 0.95, count=9), (t.rng.uniform(-2.6, 2.6), t.rng.uniform(0.0, 0.35), t.rng.uniform(-3.0, -0.2)), t.rng.uniform(0.45, 0.9), t.rng.uniform(-30, 30), 5, full=False, mat="cloth", cast=False)
    W.canyon(t, 66)
    hour(t, "gold", ex=1.0, sat=1.14, sun=(-0.6, 0.7, 0.35))
    t.one, t.cell, t.hue = ((-0.15, 1.72, 1.2), 1.02), ((-0.10, 1.62, 1.35), 1.02, (2, 6)), ("#1c1a48", "#a4683c", "#ffe0a0")


@scene
def OneDie(t):
    """One good number, and four hands that may take it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 4.9, 2.6), (0.0, 0.62, 0.05), 40, 0.05, 4.4
    S.d20(t.s, (0.0, 0.92, 0.0), 0.74, F.about("x", -62) @ F.about("z", 8), 18, "gold", "blood", 0.22, "gold", 2, edge=1.0, glow=0.10, from_=0.3, to=1.0)
    for i, (a, sk, cl) in enumerate(((38, "fair", "red cloth"), (142, "brown", "violet cloth"), (218, "fair", "green cloth"), (322, "fair", "blue cloth"))):
        d = np.array((math.cos(math.radians(a)), 0.0, -math.sin(math.radians(a))))
        at = np.array((0.0, 0.58, 0.0)) + d * (1.24, 1, 1.12)
        S.hand(t.s, at, toward(-d) @ F.about("x", 6), 0.50, sk, cl, False, None, 3, seed=i, left=i % 2 == 0)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.86, 0.05, 0 if i else 24, 11, 0.2 * i), (0, 0.10 + 0.01 * i, 0), 1.9 + 0.9 * i, 12 * i, 1, 1.0 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    for i in range(14):
        a = i / 14 * 6.283
        d = np.array((math.cos(a), 0.0, -math.sin(a)))
        S.strip(t.s, np.array((0, 0.22, 0)) + d * 0.7, np.array((0, 0.22, 0)) + d * (2.0 + 0.6 * (i % 2)), 0.30, S.comet(192, 32, 3 + i, "light", 3), t.eye, 0, glow=0.5, from_=0.05, to=0.7, gives=0.0)
    W.temple(t, 47, "slate", "tile")
    hour(t, "night", ex=1.12, seed=7)
    t.embers(36, (-1.8, 0.4, -1.6), (1.8, 2.6, 1.6), "light", (0.6, 1.0), (0.012, 0.035), 3.5)
    t.s.lamp((0.0, 2.4, 0.6), "#ffd878", 13, 0.35, hard=False)
    t.s.lamp((0.0, 0.35, 0.0), "#ffc850", 5, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 0.85, 0.0), 1.45), ((0.0, 0.85, 0.0), 1.35, (2, 3)), ("#0c0e34", "#2c3a80", "#ffd060")


@scene
def Thunderclap(t):
    """It strikes one, and looks for whoever is already hurt."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 0.95, 6.4), (0.0, 1.70, 0), 41, 0.05, 5.8
    spots = {}
    for n, x, z, yaw, h, lean in (("Fen Stalker", -1.75, -0.2, 34, 1.9, (-22, 12)), ("Trork Doctor Witch", 0.05, 0.25, 4, 2.3, (-16, 0)), ("Skeleton Archer", 1.85, -0.3, -30, 2.1, (-24, -12))):
        spots[n] = t.foe(n, (x, 0.02, z), yaw, h, dict(STRUCK, ArmR=(-60, 0, -96), ArmL=(-60, 0, 96)), lean=lean, face=(yaw * 0.5, -14, 0))
    a, b, c = (np.asarray(spots[n]["Chest"]) + (0, 0.1, 0.3) for n in ("Fen Stalker", "Trork Doctor Witch", "Skeleton Archer"))
    t.flash((0.65, 4.9, -0.3), b, 1.7, 3, "storm", 2.0, forks=5, w=288, h=96)
    t.flash(b, a, 0.85, 11, "storm", 1.7, forks=3)
    t.flash(b, c, 0.85, 14, "storm", 1.7, forks=3)
    for q, k in ((b, 1.5), (a, 1.0), (c, 1.0)):
        t.card(S.burst(112, int(20 * k), "storm", 13, 0.20, 0.05), q + (0, 0, 0.15), k, 12 * k, 6, 1.5, gives=0.5)
        t.s.lamp(q + (0, 0.2, 0.9), "#9fe8ff", 6 * k, 0.3, hard=False)
    for i in range(16):
        q = (a, b, c)[i % 3]
        d = np.array((t.rng.normal(0, 1), t.rng.uniform(-1.2, -0.3), t.rng.uniform(0, 0.4)))
        t.flash(q, q + d * 0.7, 0.22, 30 + i, "storm", 1.4, forks=1, w=96, h=24)
    W.marsh(t, 31)
    hour(t, "storm", ex=1.10, sat=1.14)
    t.one, t.cell, t.hue = ((0.05, 1.95, 0.3), 1.45), ((0.05, 1.85, 0.3), 2.05, (6, 4)), ("#06161c", "#17505c", "#c8f4ff")


@scene
def StolenThunder(t):
    """It was hers a moment ago."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 5.3), (0.0, 1.62, 0), 41, 0.05, 3.9
    q = np.array((-0.55, 1.62, 1.25))
    S.hand(t.s, q, F.about("z", -14) @ F.about("x", -80) @ F.about("y", 10), 0.92, "brown", "red cloth", True, None, 2, long_=1.2, glove="red cloth")
    t.model("Worn_Captured_Bolt", "Loop", 180, q + (0.08, 0.30, -0.02), F.about("z", -48) @ F.about("y", 12), 1.25, 6, "light", middle="mid", glow=1.5, from_=0.1, to=0.8)
    for i in range(12):
        a = i * 0.55
        d = np.array((math.cos(a), math.sin(a), 0.15))
        t.flash(q + d * 0.3 + (0.1, 0.2, 0.3), q + d * (0.9 + 0.35 * (i % 3)) + (0.1, 0.2, 0.3), 0.30, 20 + i, "storm", 1.3, forks=2, w=128, h=32)
    t.foe("Trork Doctor Witch", (1.25, 0.0, -1.1), -18, 2.5, dict(ArmR=(-62, 0, -34), ForeR=(-56, 0, 0), ArmL=(-62, 0, 34), ForeL=(-56, 0, 0), HandR=(-40, 0, 0), HandL=(-40, 0, 0), Jaw=(28, 0, 0)), lean=(8, 0), face=(-14, 24, 0))
    W.temple(t, 71, "void brick", "tile")
    hour(t, "violet", ex=1.10, sat=1.12)
    t.s.lamp(q + (0.3, 0.5, 0.7), "#9fe8ff", 9, 0.2, hard=False)
    t.s.lamp((1.0, 2.2, 0.8), "#8fe0ff", 7, 0.3, hard=False)
    t.s.lamp((-1.8, 3.2, 3.0), "#ffd8c0", 8, 0.3)
    t.one, t.cell, t.hue = ((-0.45, 1.70, 1.3), 1.05), ((-0.45, 1.65, 1.35), 1.02, (2, 6)), ("#180a30", "#4c2c80", "#a0ecff")


@scene
def Crackplate(t):
    """The first of its plates is gone. There will be others."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.05, 5.5), (0.0, 1.65, 0), 40, 0.05, 4.8
    t.foe("Goblin Guardian", (0.75, 0.0, -0.75), -24, 2.6, dict(STRUCK, ArmR=(-30, 0, -70)), lean=(-20, 0), face=(-20, -6, 0))
    t.hero("Hester", 1, (-1.75, 0.0, -0.25), 62, "attack", 190, turns={"R-Thigh": (-30, 0, -6), "L-Thigh": (24, 0, 8)}, lean=(12, 0), size=1.12, face=(52, 4, 0), cape=(46, 30, 12))
    m = np.array((-0.10, 2.05, 1.15))                                # the plate, large, turning toward us
    t.model("Worn_Plates", "On", 160, m, F.turned(-22) @ F.about("x", -12) @ F.about("z", 16), 2.05, 5, metal="both", middle="mid", edge=1.2)
    t.card(S.burst(160, 7, "light", 15, 0.15, 0.05), (0.15, 1.62, 0.15), 2.7, 9, 6, 1.0, gives=0.7)
    for i in range(26):
        d = np.array((t.rng.normal(0, 0.9), t.rng.normal(0.4, 0.7), t.rng.uniform(0.0, 0.9)))
        d /= np.linalg.norm(d)
        k = t.rng.uniform(0.05, 0.16)
        S.box(t.s, np.array((0.15, 1.6, 0.3)) + d * t.rng.uniform(0.7, 2.0), (k, k, 0.05), "iron", F.turned(i * 47) @ F.about("x", i * 31), i, 5, "steel", edge=1.3)
        t.trail(np.array((0.15, 1.6, 0.3)) + d * t.rng.uniform(1.0, 2.2), d, 0.6, 0.06, "light", 40 + i, 2, 1.6, 6, 1, w=96, h=12, gives=0.0)
    W.arena(t, 26)
    hour(t, "gold", ex=1.0, sat=1.12, sun=(-0.6, 0.55, 0.45))
    t.s.lamp((0.1, 1.9, 1.0), "#ffe0a0", 6, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.05, 1.95, 0.8), 1.10), ((-0.08, 2.00, 1.1), 0.95, (5, 6)), ("#141c40", "#4a6494", "#ffe8b0")


@scene
def Trophy(t):
    """He holds up what was its, and the fire looks at it with him."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.1, 0.85, 5.6), (0.0, 1.98, 0), 43, 0.05, 5.3
    t.hero("Barnaby", 2, (0.0, 0.0, 0.0), 6, None, turns={"R-Arm": ("=", -166, 0, 34), "R-Forearm": ("=", -10, 0, 0), "L-Arm": ("=", -166, 0, -34), "L-Forearm": ("=", -10, 0, 0), "R-Thigh": (-8, 0, -10), "L-Thigh": (6, 0, 10)}, hold=[], size=1.10, face=(4, -16, 0), cape=(20, 14, 8))
    t.model("Moment_Trophy_Tusk", "Loop", 600, (0.05, 3.10, 0.12), F.about("z", 82) @ F.turned(-24), 0.92, 2, metal="both", middle="mid")
    for i in range(13):
        a = math.radians(-20 + i * 220 / 12)
        d = np.array((math.cos(a), math.sin(a), 0.0))
        S.strip(t.s, np.array((0, 3.0, -0.9)) + d * 0.9, np.array((0, 3.0, -0.9)) + d * (2.2 + 0.5 * (i % 2)), 0.30, S.comet(192, 32, 3 + i, "light", 3), t.eye, 0, glow=0.6, from_=0.05, to=0.7, gives=0.0)
    for n, x, z, yaw, st in (("Amos", -1.95, -0.7, 52, 1), ("Linnet", 1.95, -0.7, -50, 1)):
        t.hero(n, st, (x, 0.0, z), yaw, None, 400, turns={"R-Arm": (-60, 0, 30), "L-Arm": (-60, 0, -30)}, hold=[], size=0.98, face=(yaw * 0.6, -18, 0), layer=3)
    t.card(S.fire(96, 128, 7, 5), (0.15, 0.35, 1.55), 1.15, 0, 6, 0.9, gives=0.8)
    for a in range(5):
        S.box(t.s, (0.15, 0.02, 1.45), (0.16, 0.16, 1.05), "bark", F.turned(a * 36), a, 1)
    t.s.lamp((0.15, 0.9, 1.7), "#ff9a40", 17, 0.35, hard=False)
    W.camp(t, 13, fire=False)
    hour(t, "night", ex=1.08, seed=11)
    t.stars = 0.8
    t.embers(50, (-1.4, 0.4, 0.4), (1.6, 3.6, 2.2))
    t.s.lamp((0.0, 3.9, 1.0), "#b48cff", 5, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 2.75, 0.0), 1.35), ((0.0, 2.85, 0.1), 1.25, (2,)), ("#100a2c", "#3a2470", "#ffb050")


@scene
def OldWounds(t):
    """Every cut they ever gave it opens again."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.3, 1.05, 5.7), (0.0, 1.70, 0), 41, 0.05, 5.1
    t.foe("Aberrant Brute", (0.05, 0.0, -0.75), 4, 3.4, dict(ArmR=(-20, 0, -80), ForeR=(-60, 0, 0), ArmL=(-20, 0, 80), ForeL=(-60, 0, 0), LegR=(-10, 0, -8), LegL=(-6, 0, 8), Jaw=(24, 0, 0)), lean=(-14, 0), face=(2, -24, 0))
    c = np.array((0.05, 1.52, 0.45))
    for i, (r, l, ramp, x, y) in enumerate(((24, 1.45, "lava", -0.25, 0.22), (-30, 1.25, "ice", 0.35, 0.34), (62, 1.00, "venom", 0.62, -0.20), (-66, 1.05, "storm", -0.62, -0.25), (6, 1.05, "light", 0.05, -0.52), (-12, 1.35, "violet", 0.0, -0.10))):
        d = np.array((math.cos(math.radians(r)), math.sin(math.radians(r)), 0.0))
        o = c + (x, y, 0.05 * i)
        S.strip(t.s, o - d * l, o + d * l, 0.36, _cut(90 + i, 256, 40, ramp), t.eye, 6, glow=1.15, from_=0.05, to=0.7, gives=0.4)
        for j in range(5):
            e = d * t.rng.choice((-1, 1)) + t.rng.normal(0, 0.3, 3)
            t.spark(o + e * t.rng.uniform(0.5, 1.7), t.rng.uniform(0.02, 0.07), ramp, 0.75, 4.0)
    W.cave(t, 35, "slate", "blue crystal", "#4a9cff")
    hour(t, "cave", ex=1.12, sat=1.14)
    t.s.lamp(c + (0, 0.2, 1.3), "#fff0d8", 10, 0.35, hard=False)
    t.s.lamp((-1.8, 3.2, 1.6), "#c8d4ff", 8, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.95, 0.2), 1.40), ((0.05, 1.75, 0.5), 1.50, (6, 4)), ("#0a0e24", "#28406c", "#fff0d0")


@scene
def Dread(t):
    """They are not running from him. They are running from what they see behind him."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.62, 5.6), (0.0, 1.95, 0), 44, 0.05, 4.8
    t.model("Prop_Dread", "Play", 320, (0.0, 2.35, -2.9), F.turned(-6), 1.62, 0, "cloth", middle="mid", from_=0.75, to=1.0, glow=0.8)
    t.hero("Barnaby", 2, (0.0, 0.0, -0.9), 0, None, turns={"R-Arm": (-8, 0, -34), "L-Arm": (-8, 0, 34), "R-Thigh": (-6, 0, -14), "L-Thigh": (6, 0, 14)}, size=1.02, face=(0, 10, 0), cape=(40, 26, 12))
    for n, x, z, yaw, h in (("Goblin Thief", -1.35, 1.05, -18, 1.35), ("Goblin Food Bearer", 1.40, 0.85, 22, 1.45)):
        t.foe(n, (x, 0.06, z), yaw, h, dict(ArmR=(-160, 0, 24), ForeR=(-20, 0, 0), ArmL=(-160, 0, -24), ForeL=(-20, 0, 0), LegR=(-66, 0, -4), ShinR=(60, 0, 0), LegL=(36, 0, 4), ShinL=(40, 0, 0), Jaw=(34, 0, 0)), lean=(14, 0), face=(yaw * 0.4, -10, 0), hide=())
    for i in range(12):
        t.card(S.puff(64, 310 + i, "void", 0.40, 0.95, count=9), (t.rng.uniform(-2.6, 2.6), t.rng.uniform(0.1, 1.2), t.rng.uniform(-3.4, -1.6)), t.rng.uniform(0.9, 1.7), t.rng.uniform(-30, 30), 0, full=False, mat="cloth", cast=False)
    W.graves(t, 48)
    hour(t, "aurora", ex=1.10, sat=1.12)
    t.s.lamp((0.0, 3.2, -1.2), "#6fd8ff", 20, 0.4, hard=False)
    t.s.lamp((0.0, 1.2, 2.9), "#ffe0c8", 7, 0.35, hard=False)
    t.one, t.cell, t.hue = ((0.0, 2.15, -1.4), 1.85), ((0.0, 2.55, -2.9), 1.75, (0,)), ("#06101e", "#164050", "#8ff0ff")


@scene
def PaintedDie(t):
    """Painted for war, and it comes down like a rock."""
    def many(m):
        return int(np.floor((m[0] * 3.1 + m[1] * 5.3 + m[2] * 7.7) * 4.0)) % 5

    def paint(m):                                                    # red here, ochre there, plain bone between
        return ("blood", "bone", "gold", "blood", "bone")[many(m)]

    def ink(m):
        return (0.95, 0.12, 0.10, 0.95, 0.12)[many(m)]
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 0.85, 5.8), (0.0, 1.55, 0), 41, 0.05, 5.2
    c = np.array((0.0, 1.72, 0.0))
    S.d20(t.s, c, 1.12, F.turned(-16) @ F.about("x", 6) @ F.about("z", 22), 7, paint, "bone", ink, "stone", 2, edge=1.1)
    for i in range(14):                                              # the ground bursts round it
        a = i / 14 * 6.283
        d = np.array((math.cos(a), 0, math.sin(a)))
        k = t.rng.uniform(0.34, 0.60)
        S.box(t.s, d * (1.18 + 0.2 * (i % 2)) + (0, 0.36, 0), (k, 1.0 + 0.35 * (i % 3), k * 0.8), "red rock", toward(d) @ F.about("x", 34), i, 1, edge=1.2)
    t.debris(40, (0, 0.5, 0.1), (0, 1, 0.15), (0.8, 2.9), 0.75, (0.06, 0.24), "red rock", 4)
    for i in range(18):
        a = i / 18 * 6.283
        t.card(S.puff(64, 330 + i, "sand", 0.42, 0.98, count=9), (math.cos(a) * 1.9, 0.25 + 0.2 * (i % 3), math.sin(a) * 1.4), t.rng.uniform(0.7, 1.2), 30 * i, 5 if math.sin(a) > 0 else 0, full=False, mat="cloth", cast=False)
    for i in range(6):
        t.trail(c + (t.rng.uniform(-0.8, 0.8), 0.9, -0.5), (-0.15, -1, 0), 2.4, 0.22, "light", 5 + i, 3, 0.7, 0, 1, w=192, h=24, gives=0.0)
    W.canyon(t, 68)
    hour(t, "noon", ex=0.98, sat=1.14)
    t.s.lamp((-1.6, 3.4, 3.0), "#fff0dc", 9, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.70, 0.1), 1.45), ((0.0, 1.66, 0.1), 1.38, (2, 1)), ("#2a1430", "#9c5038", "#ffe0a8")


@scene
def TornGround(t):
    """What she tears out of the ground does not stop at the front row."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 0.70, 5.6), (0.0, 1.55, 0), 43, 0.05, 3.6
    c = np.array((0.62, 1.95, 1.65))
    for i, (x, y, z, k) in enumerate(((0, 0, 0, 1.0), (0.38, 0.26, -0.18, 0.62), (-0.40, -0.18, 0.02, 0.62), (0.10, -0.42, -0.10, 0.60), (-0.22, 0.40, -0.12, 0.56))):
        S.box(t.s, c + np.array((x, y, z)), (k, k * 0.92, k), "boulder" if i != 4 else "moss", F.turned(24 + 31 * i) @ F.about("x", 18 + 23 * i) @ F.about("z", 12 * i), i, 5, "stone", edge=1.3)
    for i in range(11):
        o = np.array((t.rng.uniform(-0.5, 0.5), t.rng.uniform(-0.5, 0.5), -0.4))
        t.trail(c + o, (0.52, 0.42, 1.0), 2.6, 0.13, "sand", 5 + i, 3, 0.5, 6, 1, w=192, h=20, gives=0.0)
    t.hero("Hester", 2, (-1.35, 0.0, -1.55), 36, "attack", 210, turns={"R-Thigh": (-34, 0, -6), "L-Thigh": (26, 0, 8)}, lean=(16, 0), size=1.02, face=(30, 0, 0), cape=(50, 32, 14))
    for i in range(16):                                              # the furrow, opening toward us
        k = i / 15
        p = np.array((-1.0 + 1.75 * k, 0.05, -1.2 + 3.0 * k))
        for s in (-1, 1):
            w = 0.18 + 0.20 * k
            S.box(t.s, p + np.array((0.30, 0, -0.20)) * s * (0.7 + 1.3 * k) + (0, 0.10 + 0.16 * k, 0), (w, w * 1.3, w), "soil", F.turned(30 * i) @ F.about("x", 24 * s) @ F.about("z", 30 * s), i, 1, edge=1.1)
    t.debris(44, (0.2, 0.2, 0.6), (0.4, 0.8, 0.5), (0.4, 2.6), 0.8, (0.05, 0.20), "soil", 4)
    for i in range(8):
        t.card(S.puff(64, 350 + i, "soil", 0.50, 1.0, count=9), (-1.0 + 0.32 * i, 0.4 + 0.10 * i, -1.0 + 0.3 * i), 0.6 + 0.07 * i, 30 * i, 0, full=False, mat="cloth", cast=False)
    W.meadow(t, 49, hill=0.7)
    hour(t, "gold", ex=1.0, sat=1.14, sun=(-0.75, 0.55, 0.2))
    t.s.lamp((-1.2, 2.6, 3.4), "#ffe8c8", 7, 0.3)
    t.one, t.cell, t.hue = ((0.45, 1.80, 1.5), 1.05), ((0.62, 1.95, 1.65), 0.98, (5, 6)), ("#1a2436", "#7a7048", "#ffe8a8")


@scene
def Aftershock(t):
    """It is over. Then it comes again, from below."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 4.3, 4.9), (0.0, 0.92, 0), 41, 0.05, 5.9
    for r, n, up in ((0.85, 10, 0.55), (1.55, 16, 0.42), (2.35, 24, 0.28), (3.2, 32, 0.14)):    # rings of the floor stand up, one outside the other
        for i in range(n):
            a = i / n * 6.283 + r
            d = np.array((math.cos(a), 0, math.sin(a)))
            S.box(t.s, d * r + (0, up * 0.5, 0), (6.283 * r / n * 0.86, 0.26, 0.40), "slate", toward(d) @ F.about("x", 26), i, 1, edge=1.3)
            S.box(t.s, d * (r - 0.34) + (0, 0.05, 0), (6.283 * r / n * 1.02, 0.05, 0.22), "lava", toward(d), i, 1, "light", glow=1.9 - 0.4 * r, from_=0.0, to=0.8)
    t.foe("Goblin Miner", (0.35, 1.95, 0.0), 24, 1.9, THROWN, lean=(-40, 20), foot=False, face=(10, 10, 0))
    t.model("Moment_Great_Warrior", "Loop", 200, (-0.62, 1.02, 0.15), F.about("z", 16) @ F.about("y", 30), 0.92, 2, metal="both", middle="mid")
    t.debris(40, (0, 0.3, 0.1), (0, 1, 0.1), (0.5, 2.4), 0.8, (0.05, 0.20), "slate", 4)
    W.temple(t, 93, "slate", "tile")
    hour(t, "dusk", ex=1.10, sat=1.12)
    t.s.lamp((0.0, 0.5, 0.0), "#ff8a34", 16, 0.4, hard=False)
    t.s.lamp((-1.4, 3.4, 2.6), "#ffd8b8", 10, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.30, 0.0), 1.45), ((0.0, 0.62, 0.0), 1.95, (1, 2)), ("#140a22", "#4a2a4c", "#ff9a48")


@scene
def TagTeam(t):
    """His storm, his friend's fire, and one good knock of the knuckles."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 4.7), (0.0, 1.52, 0), 41, 0.05, 3.6
    q = np.array((0.0, 1.45, 1.05))
    S.hand(t.s, q + (-0.72, 0, 0), toward((1, 0.05, 0.10)) @ F.about("z", 58), 0.90, "fair", "green cloth", True, None, 2, long_=1.4, glove="red cloth")
    S.hand(t.s, q + (0.72, 0, 0), toward((-1, 0.05, 0.10)) @ F.about("z", -58), 0.90, "brown", "violet cloth", True, None, 2, long_=1.4, left=True, glove="violet cloth", plate="gold")
    t.card(S.burst(176, 5, "light", 17, 0.16, 0.05), q + (0, 0.05, -0.35), 3.3, 8, 6, 1.0, gives=0.7)
    for i in range(6):
        t.card(S.fire(96, 128, 11 + i, 4), q + (0.95 + 0.34 * (i % 3), 0.62 + 0.10 * (i % 2), -0.1 + 0.3 * (i % 2)), 1.0 + 0.2 * (i % 3), -16 + 8 * i, 6 if i % 2 else 0, 0.8, gives=0.4)
        a = math.radians(100 + 24 * i)
        d = np.array((math.cos(a), math.sin(a) * 0.8, 0.1))
        t.flash(q + (-0.75, 0.2, 0.2), q + (-0.75, 0.2, 0.2) + d * (1.2 + 0.2 * (i % 3)), 0.42, 40 + i, "storm", 1.5, forks=2, w=160, h=40)
    t.hero("Barnaby", 1, (-1.75, 0.0, -1.25), 44, None, turns={"R-Arm": (-40, 0, 0)}, size=1.1, face=(40, 0, 0), layer=3, hold=[])
    t.hero("Quince", 1, (1.75, 0.0, -1.25), -44, None, turns={"R-Arm": (-40, 0, 0)}, size=1.1, face=(-40, 0, 0), layer=3, hold=[])
    W.wood(t, "autumn", 23)
    hour(t, "dusk", ex=1.06, sat=1.12)
    t.s.lamp(q + (-1.0, 0.8, 0.9), "#9fe8ff", 7, 0.3, hard=False)
    t.s.lamp(q + (1.0, 0.8, 0.9), "#ffa050", 8, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.55, 1.0), 1.20), ((0.0, 1.50, 1.05), 1.15, (2, 6)), ("#170c2e", "#4a2a5c", "#ffe0a0")


@scene
def NeverTwice(t):
    """The numbers that failed him are gold now."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.55, 5.2), (0.0, 1.45, 0), 39, 0.06, 4.8
    c = np.array((0.0, 1.45, 0.2))
    tn = F.turned(4) @ F.about("x", -4) @ F.about("z", 10)
    gold = lambda m: m[2] > 0.60 and m[0] > -0.55                    # noqa: E731  (three of its sides, one by the other)
    S.d20(t.s, c, 1.20, tn, 4, lambda m: "light" if gold(tn @ m) else "slate", lambda m: "blood" if gold(tn @ m) else "bone", lambda m: 0.30 if gold(tn @ m) else 0.66, lambda m: "gold" if gold(tn @ m) else "stone", 2, edge=1.1)
    for i in range(9):                                               # light leaves them
        a = math.radians(-50 + 24 * i)
        d = np.array((math.cos(a), math.sin(a), 0.4))
        t.trail(c + np.array((0.25, 0.1, 0.9)) + d * (1.2 + 0.4 * (i % 2)), d, 1.0, 0.16, "light", 5 + i, 3, 1.2, 6, 1, w=128, h=20, gives=0.0)
    for i in range(34):
        d = t.rng.normal(0, 1, 3)
        d /= np.linalg.norm(d)
        t.spark(c + d * t.rng.uniform(1.3, 2.4), t.rng.uniform(0.015, 0.05), "light", t.rng.uniform(0.6, 1.0), 4.0)
    W.table(t, 27, "dark planks", at=(-2.2, 0, -1.3))
    hour(t, "cave", ex=1.12, dark="#0c1030")
    t.s.lamp(c + (0.6, 0.4, 1.9), "#ffd060", 9, 0.35, hard=False)
    t.s.lamp((-1.8, 3.4, 2.6), "#c8d4ff", 14, 0.3)
    t.glints = [((0.35, 1.75, 1.35), 80, "#fff4c8", 12)]
    t.one, t.cell, t.hue = ((0.0, 1.48, 0.2), 1.35), ((0.0, 1.46, 0.2), 1.34, (2, 6)), ("#0a0e28", "#2c3c70", "#ffd060")


@scene
def CrowdPleaser(t):
    """She landed one, and the whole house is on its feet."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.3, 0.62, 4.9), (0.0, 1.95, 0), 45, 0.05, 4.6
    t.hero("Hester", 3, (0.0, 0.0, 0.0), -14, None, turns={"R-Arm": ("=", -166, 0, 26), "R-Forearm": ("=", -8, 0, 0), "L-Arm": ("=", -30, 0, 66), "L-Forearm": ("=", -46, 0, 0), "R-Thigh": (-8, 0, -12), "L-Thigh": (4, 0, 14)}, right=(0, 66, -10), size=1.14, face=(-12, -14, 4), cape=(46, 30, 14))
    t.foe("Trork Warrior", (1.35, 0.32, 0.55), 80, 1.9, dict(ArmR=(-20, 0, -80), ArmL=(-20, 0, 80), LegR=(4, 0, -10), LegL=(0, 0, 10), Jaw=(18, 0, 0)), lean=(-86, 0), foot=False, layer=4)
    cols = ("light", "blood", "storm", "venom", "rose", "violet")
    for i in range(150):                                             # paper of every colour
        at = np.array((t.rng.uniform(-2.9, 2.9), t.rng.uniform(0.1, 4.3), t.rng.uniform(-3.0, 1.9)))
        k = t.rng.uniform(0.05, 0.12)
        S.box(t.s, at, (k * 1.3, k, 0.012), "snow", F.turned(i * 47) @ F.about("x", i * 31), i, 6, "cloth", tex=S.pane(32, 32, i % 6, cols[i % 6], 0.62, 0, 0.5, 0.0), cast=False)
    for i in range(9):                                               # streamers
        a = math.radians(24 + 16.5 * i)
        d = np.array((math.cos(a), math.sin(a), -0.3))
        t.trail(np.array((0.0, 1.4, -1.5)) + d * 3.0, d, 1.7, 0.26, cols[i % 6], 60 + i, 3, 0.6, 0, 1, w=192, h=32, gives=0.0)
    W.arena(t, 36)
    hour(t, "noon", ex=0.98, sat=1.18)
    t.s.lamp((-1.6, 3.0, 3.0), "#fff0dc", 11, 0.3)
    t.glints = [((-0.62, 3.15, 0.2), 84, "#fff8dc", 14)]
    t.one, t.cell, t.hue = ((-0.10, 2.35, 0.0), 1.40), ((-0.20, 2.45, 0.0), 1.30, (2, 6)), ("#2a1650", "#8c4a8c", "#ffe0a0")


@scene
def Riposte(t):
    """It was meant for his friend. He was in the way, and he hits back."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 1.00, 5.5), (0.0, 1.62, 0), 41, 0.05, 5.1
    t.hero("Barnaby", 1, (-0.45, 0.0, 0.15), 58, None, turns={"R-Arm": ("=", -66, 0, 14), "R-Forearm": ("=", -44, 0, 0), "L-Arm": ("=", -58, 0, -10), "L-Forearm": ("=", -50, 0, 0), "R-Thigh": (-30, 0, -8), "L-Thigh": (24, 0, 10), "R-Calf": (18, 0, 0)}, right=(-16, 60, -46), lean=(10, 0), size=1.18, face=(30, 2, 0), cape=(36, 24, 12))
    t.hero("Linnet", 1, (-1.95, 0.0, -0.65), 48, None, turns={"R-Arm": (-60, 0, 20), "L-Arm": (-70, 0, -20), "R-Forearm": (-40, 0, 0), "L-Forearm": (-40, 0, 0)}, hold=[], size=0.98, face=(44, 4, 0), layer=3, lean=(-6, 0))
    t.foe("Goblin Mace", (1.62, 0.0, 0.10), -52, 2.15, dict(ArmR=(-70, 0, -60), ForeR=(-20, 0, 0), ArmL=(-40, 0, 70), LegR=(-30, 0, -8), LegL=(20, 0, 8), Jaw=(26, 0, 0)), lean=(-20, 0), face=(-50, -6, 0))
    q = np.array((0.55, 1.80, 0.55))
    t.arc(q + (-0.75, -0.10, -0.9), 3.1, 0, "light", 200, 0.20, 0.8, 4, layer=0)
    t.arc(q + (-0.75, -0.10, -0.95), 2.5, 14, "steel", 170, 0.16, 0.6, 7, layer=0)
    t.card(S.burst(128, 5, "light", 13, 0.18, 0.05), q, 1.5, 12, 6, 1.3, gives=0.6)
    for i in range(18):
        a = t.rng.uniform(-1.2, 1.6)
        d = np.array((math.cos(a), math.sin(a), t.rng.uniform(-0.2, 0.7)))
        t.trail(q + d * t.rng.uniform(0.6, 1.4), d, 0.5, 0.06, "light", 40 + i, 2, 1.6, 6, 1, w=96, h=12, gives=0.0)
    W.wood(t, "birch", 27)
    hour(t, "noon", ex=1.0, sat=1.12)
    t.s.lamp(q + (0, 0.3, 1.1), "#ffe0a0", 7, 0.3, hard=False)
    t.s.lamp((-1.4, 3.0, 2.8), "#fff0dc", 8, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.75, 0.2), 1.25), ((0.20, 1.62, 0.6), 1.40, (6, 2)), ("#0e2a2a", "#3a7c5c", "#fff0b0")


@scene
def HotBlood(t):
    """The more of them fall, the hotter it runs."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.25, 5.0), (0.0, 1.62, 0), 41, 0.05, 4.4
    c = np.array((0.0, 1.62, 0.35))
    shape = ("011000110", "111101111", "111111111", "111111111", "011111110", "001111100", "000111000", "000010000")
    for j, row in enumerate(shape):
        for i, on in enumerate(row):
            if on == "1":
                deep = 0 < i < 8 and 0 < j < 6 and row[i - 1:i + 2] == "111" and shape[j - 1][i] == "1" and shape[j + 1][i] == "1"
                hot = (i * 3 + j * 5 + i * j) % 5
                S.box(t.s, c + np.array(((i - 4) * 0.235, (3.4 - j) * 0.235, 0.10 * deep)), (0.234, 0.234, 0.46), "red rock" if hot < 3 else "lava", None, i + 9 * j, 2, "stone", tint=(1.7, 0.55, 0.50) if hot < 3 else None, glow=0.55, from_=0.30, to=1.0, edge=1.1)
    for i, (x, y, z, h, r) in enumerate(((0.0, 2.65, -0.45, 3.0, 0), (-0.75, 2.30, -0.40, 2.3, 14), (0.75, 2.30, -0.40, 2.3, -14), (-1.15, 1.65, -0.30, 1.6, 22), (1.15, 1.65, -0.30, 1.6, -22), (-0.95, 2.62, 0.05, 0.9, 10), (0.98, 2.60, 0.05, 0.8, -10), (0.0, 0.95, -0.35, 1.4, 0))):
        t.card(S.fire(96, 128, 61 + i, 5), (x, y, z), h, r, 0 if z < 0 else 6, 0.72, gives=0.4)
    for i, (n, x, z, yaw) in enumerate((("Trork Warrior", -1.95, -1.9, 66), ("Goblin Scrapper", 1.95, -1.8, -70), ("Goblin Thief", 2.5, -0.9, 20))):
        t.foe(n, (x, 0.30, z), yaw, 1.8, dict(ArmR=(-20, 0, -80), ArmL=(-20, 0, 80), Jaw=(18, 0, 0)), lean=(-86, 0), foot=False)
    W.lava(t, 39)
    hour(t, "ember", ex=1.02, sat=1.08)
    t.embers(90, (-2.4, 0.4, -1.2), (2.4, 4.0, 1.8))
    t.s.lamp(c + (0, 0.3, 1.9), "#ff9048", 7, 0.35, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.85, 0.2), 1.40), ((0.0, 1.85, 0.2), 1.50, (2, 0, 6)), ("#16040c", "#5a1220", "#ff8030")


@scene
def LastStraw(t):
    """Down on one knee, full of arrows, and getting up."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.6, 0.80, 5.3), (0.0, 1.55, 0), 42, 0.05, 5.0
    b = t.hero("Barnaby", 1, (0.0, -0.30, 0.0), 58, None, turns={"R-Thigh": ("=", -88, 0, -10), "R-Calf": ("=", 88, 0, 0), "L-Thigh": ("=", 8, 0, 12), "L-Calf": ("=", 96, 0, 0), "R-Arm": ("=", -46, 0, -10), "R-Forearm": ("=", -44, 0, 0), "L-Arm": ("=", -6, 0, 16), "L-Forearm": ("=", -14, 0, 0), "Chest": (8, 0, 0)},
               hold=[], lean=(14, 0), size=1.44, face=(24, 2, 0), cape=(6, 6, 6))
    t.gear("axe", 1, (-1.35, 0.95, -0.25), F.about("z", 160) @ F.about("y", 40), 1.35, 2, "mid")
    ch = b["Chest"]
    for i, (x, y, z, yaw, pitch) in enumerate(((-0.52, 0.42, 0.12, 128, 20), (0.56, 0.44, 0.05, -130, 30), (0.34, -0.02, 0.30, -158, 14), (0.70, 0.16, 0.10, -118, 8))):
        t.model("Cast_Arrow_Bone", "Fly", 150, np.asarray(ch) + (x, y, z), F.turned(yaw) @ F.about("x", pitch), 0.80, 2, middle=(0, 0, 10))
    for i in range(12):                                              # red light goes up from him
        x = t.rng.uniform(-1.3, 1.3)
        t.trail((x, t.rng.uniform(1.6, 3.6), -0.6 - 0.5 * t.rng.random()), (0, 1, 0), t.rng.uniform(1.2, 2.2), 0.22, "blood", 20 + i, 3, 0.9, 0, 1, w=128, h=24, gives=0.0)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "blood", 0.86, 0.05, 0, 11, 0.3), (0, 0.05 + 0.01 * i, 0), 2.0 + 1.0 * i, 0, 1, 1.0 - 0.25 * i, face=(0, 1, 0.001), gives=0.3)
    W.snowfield(t, 53)
    hour(t, "dusk", ex=1.06, sat=1.10)
    t.embers(50, (-1.8, 0.1, -1.2), (1.8, 3.2, 1.4), "blood", (0.5, 0.8), (0.015, 0.05), 3.0)
    t.s.lamp((0.2, 0.5, 1.7), "#ff6a50", 6, 0.3, hard=False)
    t.s.lamp((-1.6, 2.8, 2.4), "#ffe0c4", 10, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.45, 0.1), 1.05), ((0.05, 1.50, 0.1), 0.98, (2, 0)), ("#1a0c24", "#6c2436", "#ffb0a0")


@scene
def OneTwo(t):
    """The first is steel. The second is anything he likes."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.45, 5.0), (0.0, 1.55, 0), 44, 0.05, 2.9
    t.hero("Barnaby", 2, (0.0, 0.05, -0.85), 0, None, turns={"R-Arm": ("=", -84, 0, -26), "L-Arm": ("=", -84, 0, 26), "R-Forearm": ("=", -10, 0, 0), "L-Forearm": ("=", -10, 0, 0)}, hold=[], size=1.20, face=(0, 4, 0), lean=(14, 0), cape=(50, 30, 14), layer=3)
    S.hand(t.s, (-0.66, 1.40, 1.35), toward((0.12, -0.34, 1)) @ F.about("z", 12), 0.86, "fair", "green cloth", True, None, 2, long_=1.2, glove="red cloth")
    S.hand(t.s, (0.80, 1.95, 0.75), toward((-0.16, -0.46, 1)) @ F.about("z", -12), 0.84, "fair", "green cloth", True, None, 2, long_=1.0, left=True, glove="red cloth")
    for i in range(12):                                              # how fast they come
        a = i / 12 * 6.283
        for c, ramp, k in (((-0.66, 1.40, 1.15), "steel", 1.0), ((0.80, 1.95, 0.55), "lava", 1.0)):
            o = np.array((math.cos(a) * 0.74, math.sin(a) * 0.62, 0.0)) * k
            t.trail(np.array(c) + o, (0.10 * np.sign(c[0]), 0.0, 1.0), 2.2, 0.12, ramp, 5 + i, 2, 0.9, 6, 1, w=160, h=16, gives=0.0)
    t.card(S.fire(96, 128, 8, 5), (0.88, 2.66, 0.45), 1.3, -12, 0, 0.8, gives=0.4)
    t.card(S.fire(96, 128, 18, 5), (1.42, 2.30, 0.35), 1.1, -34, 0, 0.8, gives=0.4)
    t.arc((-0.66, 1.40, 1.0), 2.0, 150, "steel", 200, 0.18, 0.8, 5, layer=0)
    W.arena(t, 46)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-1.2, 2.4, 3.4), "#ffecd8", 9, 0.3)
    t.s.lamp((1.6, 2.8, 1.9), "#ff9a48", 7, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.05, 1.60, 1.2), 1.10), ((0.05, 1.58, 1.2), 1.08, (2, 6, 0)), ("#1a0e34", "#5c3a6c", "#ffd8a0")


@scene
def Counterweight(t):
    """What comes down on one side goes up on the other."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.15, 1.05, 6.2), (0.0, 2.02, 0), 45, 0.05, 6.0
    p = np.array((0.0, 1.62, 0.0))                                   # a great balance of gold, thrown out of true
    S.box(t.s, (0, 0.10, 0), (1.10, 0.20, 0.80), "gold", None, 1, 2, "gold", edge=1.0)
    S.box(t.s, (0, 0.85, 0), (0.20, 1.50, 0.20), "gold", None, 2, 2, "gold", edge=1.0)
    S.box(t.s, p, (0.36, 0.36, 0.36), "gold", F.about("z", 45), 3, 2, "gold", edge=1.0)
    a = math.radians(24)
    d = np.array((math.cos(a), math.sin(a), 0))
    S.box(t.s, p, (3.6, 0.15, 0.17), "gold", F.about("z", 24), 4, 2, "gold", edge=1.0)
    for s, name in ((-1, "low"), (1, "high")):
        e = p + d * 1.72 * s
        for x in (-0.42, 0.42):
            m = e + np.array((x * 0.5, -0.40, 0))
            S.box(t.s, m, (0.035, 0.90, 0.035), "gold", F.about("z", math.degrees(math.atan2(x, 0.8))), 5, 2, "gold")
        S.box(t.s, e + (0, -0.84, 0), (1.10, 0.09, 0.80), "gold", None, 6, 2, "gold", edge=1.0)
        for x in (-0.55, 0.55):
            S.box(t.s, e + (x, -0.77, 0), (0.06, 0.20, 0.84), "gold", None, 7, 2, "gold", edge=1.0)
    lo, hi = p - d * 1.72, p + d * 1.72
    t.model("Moment_Great_Warrior", "Loop", 200, lo + (0.05, 0.02, 0.05), F.about("z", 10) @ F.about("y", 20), 0.92, 2, metal="both", middle="mid")
    t.foe("Goblin Food Bearer", hi + (0.25, 0.95, 0.0), 24, 1.8, THROWN, lean=(-30, -24), foot=False, face=(10, 6, 0))
    t.arc(lo + (0.2, 0.7, -0.4), 2.5, 200, "light", 150, 0.20, 0.8, 4, layer=0)
    for i in range(6):
        t.trail(hi + (t.rng.uniform(-0.5, 0.6), 0.5 + 0.2 * i, -0.4), (0.1, 1, 0), 1.6, 0.14, "light", 7 + i, 3, 0.9, 0, 1, w=128, h=20, gives=0.0)
    W.sanctum(t, 57)
    hour(t, "gold", ex=1.0, sat=1.1)
    t.debris(14, lo + (0, -0.7, 0.2), (-0.2, 0.8, 0.4), (0.3, 1.2), 0.8, (0.04, 0.12), "marble", 4)
    t.s.lamp((-1.6, 3.4, 3.0), "#fff0d8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.1, 1.95, 0.0), 1.75), ((0.05, 1.55, 0.0), 1.95, (2,)), ("#161c44", "#5a6aa0", "#ffe8b0")


@scene
def Unbroken(t):
    """They had him in chains. They had."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.75, 5.2), (0.0, 1.70, 0), 43, 0.05, 4.9
    b = t.hero("Barnaby", 3, (0.0, 0.0, 0.0), 0, None, turns={"R-Arm": ("=", -52, 0, -74), "L-Arm": ("=", -52, 0, 74), "R-Forearm": ("=", -58, 0, 0), "L-Forearm": ("=", -58, 0, 0), "R-Thigh": (-10, 0, -16), "L-Thigh": (4, 0, 16), "Chest": (-10, 0, 0)}, hold=[], size=1.18, face=(0, -14, 0), cape=(56, 34, 14))

    def link(at, turn, k=0.24, seed=1, glow=False):                  # one link of iron, a ring of four bars
        for x, y, w, h in ((-0.42, 0, 0.26, 1.15), (0.42, 0, 0.26, 1.15), (0, 0.55, 1.05, 0.26), (0, -0.55, 1.05, 0.26)):
            S.box(t.s, np.asarray(at) + turn @ np.array((x, y, 0)) * k, np.array((w, h, 0.26)) * k, "gold" if glow else "iron", turn, seed, 5, "gold" if glow else "steel", edge=1.5, tint=None if glow else (1.7, 1.7, 1.8))
    for s, hand in ((-1, "R-Hand"), (1, "L-Hand")):
        h = np.asarray(b[hand])
        d = np.array((s * 0.80, 0.62, 0.55))
        d /= np.linalg.norm(d)
        for i in range(6):                                           # what is left of it flies out from the wrists
            link(h + d * (0.30 + 0.36 * i) + (0, 0.06 * math.sin(i * 1.7), 0), toward(d) @ F.about("x", 90) @ F.about("y", 90 * (i % 2) + 20), 0.31, i)
        S.box(t.s, h + (0, -0.05, 0), (0.42, 0.24, 0.42), "iron", F.about("z", 20 * s), 3, 5, "steel", edge=1.3)
    for i in range(12):                                              # and the rest in every direction
        a = i / 12 * 6.283 + 0.2
        d = np.array((math.cos(a), math.sin(a) * 0.9 + 0.1, 0.35))
        link(np.array((0, 1.6, 0.6)) + d * t.rng.uniform(1.0, 2.0), F.turned(i * 57) @ F.about("x", i * 43), 0.26, i, i % 4 == 0)
    c = np.array((0.0, 1.66, -0.7))
    t.card(S.burst(192, 5, "light", 19, 0.16, 0.05), c, 5.2, 6, 0, 0.75, gives=0.4)
    for i in range(24):
        a = t.rng.uniform(0, 6.283)
        d = np.array((math.cos(a), math.sin(a), t.rng.uniform(0, 0.6)))
        t.trail(c + (0, 0, 1.2) + d * t.rng.uniform(1.2, 2.4), d, 0.6, 0.07, "light", 40 + i, 2, 1.5, 6, 1, w=96, h=12, gives=0.0)
    W.keep(t, 59, "brick", gate=False, banners=None)
    hour(t, "night", ex=1.10, seed=17)
    t.s.lamp((0.0, 2.3, 1.7), "#ffd078", 10, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.85, 0.2), 1.35), ((0.0, 1.85, 0.2), 1.28, (2, 5, 0)), ("#10102e", "#3a3a74", "#ffd880")


@scene
def PassItOn(t):
    """He throws it over his shoulder. Somebody will be there."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.55, 5.2), (0.0, 1.62, 0), 42, 0.05, 4.2
    S.hand(t.s, (-1.25, 0.72, 0.95), toward((0.55, 0.42, 0.18)) @ F.about("z", 8), 0.80, "fair", "green cloth", False, None, 2, long_=1.2)
    S.hand(t.s, (1.32, 0.98, 0.75), toward((-0.60, 0.40, 0.18)) @ F.about("z", -8), 0.80, "brown", "red cloth", False, None, 3, long_=1.2, left=True)
    for i in range(7):                                               # the way it takes, and it once more at each beat of it
        k = i / 6
        at = np.array((-1.05 + 2.05 * k, 1.25 + 1.55 * math.sin(math.pi * (0.08 + 0.80 * k)), 0.7))
        if i != 4:
            S.d20(t.s, at, 0.10 + 0.035 * i, F.turned(40 * i) @ F.about("x", 33 * i), 20, "light", "light", 0.9, "light", 0, numbers=False, glow=0.35 + 0.10 * i, from_=0.0, to=0.8)
    S.d20(t.s, (0.42, 2.52, 0.75), 0.52, F.turned(-14) @ F.about("x", 8) @ F.about("z", -12), 20, "gold", "blood", 0.22, "gold", 2, edge=1.0, glow=0.12, from_=0.3, to=1.0)
    t.arc((-0.02, 1.15, 0.5), 3.2, 90, "light", 175, 0.10, 0.75, 6, layer=0)
    for n, x, z, yaw in (("Barnaby", -1.70, -0.95, 30), ("Hester", 1.72, -1.05, -30)):
        t.hero(n, 1, (x, 0.0, z), yaw, None, turns={"R-Arm": (-30, 0, 0)}, size=1.10, face=(yaw * 0.4, -14, 0), layer=3, hold=[])
    W.wood(t, "autumn", 33)
    hour(t, "gold", ex=1.02, sat=1.12)
    t.embers(30, (-1.6, 0.9, 0.2), (1.8, 3.4, 1.4), "light", (0.6, 1.0), (0.012, 0.035), 3.5)
    t.s.lamp((0.4, 2.7, 1.9), "#ffd878", 7, 0.3, hard=False)
    t.s.lamp((-1.4, 3.0, 3.2), "#fff0dc", 7, 0.3)
    t.glints = [((0.30, 2.72, 1.2), 70, "#fff4c8", 12)]
    t.one, t.cell, t.hue = ((0.25, 1.95, 0.7), 1.30), ((0.10, 1.75, 0.8), 1.45, (2, 3, 0)), ("#141a3c", "#6a5a48", "#ffd878")


@scene
def Onrush(t):
    """Two things in one breath: there are three of him before the first has landed."""
    t.eye, t.look, t.fov, t.open_, t.focus = (1.25, 0.80, 5.4), (0.0, 1.55, 0), 42, 0.05, 4.5
    pose = {"R-Thigh": (-62, 0, -4), "R-Calf": (54, 0, 0), "L-Thigh": (40, 0, 4), "L-Calf": (40, 0, 0), "L-Arm": (30, 0, 20)}
    t.hero("Barnaby", 3, (0.55, 0.10, 0.75), 44, "windup", 300, turns=pose, lean=(24, 0), size=1.16, face=(36, 6, 0), cape=(66, 44, 20))
    for i, (x, z, g) in enumerate(((-0.75, -0.35, 0.55), (-1.95, -1.45, 0.30))):        # what he leaves in the air
        t.hero("Barnaby", 1, (x, 0.10, z), 44, "windup", 300 - 60 * i, turns=pose, lean=(24, 0), size=1.12, face=(36, 6, 0), cape=(66, 44, 20), layer=0, ramp=("lava", "blood")[i])
    for i in range(16):
        o = np.array((t.rng.uniform(-0.6, 0.6), t.rng.uniform(0.2, 2.6), t.rng.uniform(-0.6, 0.6)))
        t.trail(np.array((0.10, 0.0, 0.35)) + o, (0.72, 0.0, 0.69), t.rng.uniform(1.8, 3.4), 0.20, "blood" if i % 3 else "light", 5 + i, 3, 1.0, 6 if i % 2 else 0, 1, w=192, h=28, gives=0.0)
    for i in range(12):
        t.card(S.puff(64, 370 + i, "sand", 0.42, 0.95, count=9), (-1.9 + 0.22 * i, 0.10 + 0.1 * (i % 3), -1.3 + 0.2 * i), 0.4 + 0.03 * i, 30 * i, 5, full=False, mat="cloth", cast=False)
    W.canyon(t, 78)
    hour(t, "ember", ex=1.02, sat=1.10)
    t.s.lamp((2.2, 2.4, 2.4), "#ffd8b0", 9, 0.3)
    t.one, t.cell, t.hue = ((0.55, 1.75, 0.8), 1.15), ((0.35, 1.65, 0.6), 1.25, (2, 6, 0)), ("#22060c", "#8a2020", "#ffb080")
