"""The Healer's pictures (scenes7.py says what a scene is): Linnet and Cobb, light and leaves."""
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
def Lantern(t):
    """Its light finds whoever hides in the dark, and it is warm for everybody else."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.2, 1.25, 5.6), (0.0, 1.72, 0), 36, 0.05, 4.7
    t.model("Worn_Lantern", "Loop", 600, (0.80, 1.86, 1.0), F.turned(-14) @ F.about("z", -9), 1.30, 5, "steel", middle="mid", glow=1.0, metal="steel", from_=0.30, to=0.98)
    t.foe("Skeleton Archer", (-0.98, 0.0, -0.3), 46, 2.55, dict(ArmL=(-104, 0, -20), ForeL=(-58, 0, 0), ArmR=(-74, 0, 40), ForeR=(-62, 0, 0), LegR=(20, 0, -4), LegL=(-22, 0, 6)), lean=(-14, 8), face=(38, -2, 8))
    l = S.Land(4)
    l.ground(-12, 12, -18, 3, lambda x, z: 0.3 * math.sin(x * 0.9 + z * 0.5) * (z < -2), "soil", "moss")
    for i, (x, z, h, w) in enumerate(((-6, -5, 10, 2), (3, -6, 11, 1), (6, -8, 12, 2), (-3, -10, 12, 1), (1, -13, 13, 2), (-9, -10, 13, 2), (10, -12, 13, 2))):
        S.tree(l, x, z, 0, h, "ebony", "dusk leaves", w, 3, i)
    l.lay(t.s, 0)
    S.tufts(t.s, S.scatter(46, (-4, 4), (-5, 1.6), 4, 0.0, lambda x, z: abs(x - 0.6) > 0.3 or z < 0), "marsh", 0.62)
    t.embers(46, (-2.4, 0.4, -1.0), (2.2, 3.2, 2.2), "gold", (0.6, 1.0), (0.014, 0.04), 4.0)
    t.s.lamp((0.45, 1.85, 1.45), "#ffc050", 24, 0.18)
    t.s.lamp((0.85, 1.9, -0.2), "#ffb040", 14, 0.2)
    t.s.sun((-0.8, 0.5, -0.8), "#8f7cff", 2.2, 3)
    t.s.sky = dict(up=(0.05, 0.05, 0.16), side=(0.09, 0.07, 0.20), down=(0.02, 0.03, 0.03), k=0.7)
    t.card(S.fire(48, 64, 9, 3, "gold"), (0.73, 1.92, 1.62), 0.62, 6, 6, 1.1, gives=0.1)
    t.s.air = dict(thick=0.045, colour=(0.95, 0.85, 1.0), ahead=0.4, low=0.0, high=2.5, lumps=0.9, grain=0.5, ambient=0.8, near=5.6)
    t.sky = lambda sh: S.gradient(sh, [(-1, "#1a1a3a"), (0, "#4a4684"), (0.12, "#362f74"), (0.4, "#17164a"), (1, "#070620")], seed=3, clouds=0.4, cloud="#4b3f8a")
    t.stars = 1.2
    t.glints = [((0.80, 1.90, 1.5), 110, "#fff0b0", 0)]
    t.paint = dict(ex=1.05, bloom_=0.9, tint="#ffb040", dark="#160c40", rim="#a890ff", rim_way=(-0.8, -0.5), rim_k=0.4)
    t.one, t.cell, t.hue = ((0.62, 1.86, 0.9), 1.10), ((0.78, 1.90, 1.0), 0.98, (5, 6)), ("#0c0a2c", "#2c2a70", "#ffc860")


HURT = {"R-Thigh": ("=", -88, 0, -8), "R-Calf": ("=", 88, 0, 0), "L-Thigh": ("=", 6, 0, 10), "L-Calf": ("=", 94, 0, 0), "R-Arm": ("=", -46, 0, -8), "R-Forearm": ("=", -44, 0, 0), "L-Arm": ("=", -10, 0, 14), "L-Forearm": ("=", -20, 0, 0)}


@scene
def Mend(t):
    """What was a wound a moment ago has leaves on it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.0), (0.0, 1.45, 0), 41, 0.05, 3.9
    S.hand(t.s, (-0.52, 0.86, 1.25), toward((0.35, 0.30, 0.25)) @ F.about("z", 4), 0.62, "fair", "white cloth", False, None, 2, long_=1.2, curl=20)
    S.hand(t.s, (0.62, 0.86, 1.25), toward((-0.35, 0.30, 0.25)) @ F.about("z", -4), 0.62, "fair", "white cloth", False, None, 2, long_=1.2, left=True, curl=20)
    c = np.array((0.05, 1.50, 1.30))
    for i in range(6):                                               # a shoot that opens in light, five leaves
        a = math.radians(90 + 60 * i)
        t.card(S.clover(64, 2, "mint", 1), c + (math.cos(a) * 0.30, math.sin(a) * 0.30 + 0.12, 0.02 * i), 0.62, 60 * i, 5, 0.9, full=True, mat="light", from_=0.2, to=1.0, gives=0.4)
    t.card(S.burst(112, 5, "light", 11, 0.26, 0.06), c + (0, 0.12, 0.12), 0.95, 0, 6, 1.4, gives=0.8)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "mint", 0.86, 0.05, 0, 11, 0.35), c + (0, 0.1, -0.3 - 0.1 * i), 1.7 + 0.75 * i, 40 * i, 0, 0.9 - 0.2 * i, gives=0.2)
    b = t.hero("Barnaby", 1, (0.95, -0.30, -0.95), -34, None, turns=HURT, hold=[], size=1.16, face=(-20, 10, 0), layer=3)
    t.hero("Linnet", 1, (-1.15, 0.0, -0.75), 22, None, turns={"R-Arm": (-50, 0, 20), "L-Arm": (-50, 0, -20)}, hold=[], size=1.10, face=(18, 16, 0), layer=3)
    for i in range(26):
        p = c + t.rng.normal(0, 1, 3) * (0.95, 0.70, 0.5)
        S.quad(t.s, p, 0.17, 0.17, S.clover(32, i % 5, "leaf", 1), t.rng.normal(0, 1, 3) + (0, 0, 1), i * 40, 5, "leaf", full=False)
    W.wood(t, "oak", 81, grass="grass", top="grass")
    hour(t, "dawn", ex=1.04, sat=1.14)
    t.embers(50, (-1.8, 0.4, -0.6), (1.8, 3.2, 1.8), "mint", (0.6, 1.0), (0.012, 0.04), 3.5)
    t.s.lamp(c + (0, 0.5, 0.9), "#b0ffc8", 9, 0.3, hard=False)
    t.s.lamp((-1.4, 3.0, 3.0), "#fff0d8", 7, 0.3)
    t.one, t.cell, t.hue = ((0.03, 1.40, 1.2), 0.98), ((0.05, 1.32, 1.3), 0.92, (2, 5, 6)), ("#0c2424", "#2c6c54", "#d8ffc0")


@scene
def Smite(t):
    """It comes from a long way up, and it does not miss."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 0.72, 5.8), (0.0, 1.72, 0), 42, 0.05, 5.4
    t.foe("Ghoul", (0.15, 0.0, 0.0), -8, 2.25, dict(ArmR=(-140, 0, 40), ForeR=(-40, 0, 0), ArmL=(-120, 0, -50), ForeL=(-50, 0, 0), LegR=(-24, 0, -14), LegL=(10, 0, 14), Jaw=(34, 0, 0)), lean=(-16, 6), face=(-8, -36, 0))
    for i, (w, g, r, z) in enumerate(((1.50, 0.55, "light", -0.50), (0.85, 0.95, "light", -0.30), (0.26, 1.5, "light", 0.30))):
        S.strip(t.s, (-0.75, 6.2, z), (0.12, 0.6, z), w, S.comet(256, 64, 7 + i, r, 8 - 2 * i), t.eye, 0 if z < 0 else 6, glow=g, from_=0.0, to=0.6, gives=0.4)
    c = np.array((0.12, 1.65, 0.45))
    t.card(S.burst(192, 5, "light", 21, 0.17, 0.05), c + (0, 0.25, -0.95), 3.9, 6, 0, 0.9, gives=0.8)
    t.card(S.burst(112, 9, "light", 13, 0.20, 0.05), c + (0.05, 0.62, 0.1), 1.05, 6, 6, 1.3, gives=0.6)
    for i in range(3):
        t.card(S.ring(224, 5 + i, "light", 0.90, 0.05, 24 if i == 1 else 0, 11, 0.12), (0.15, 0.06 + 0.012 * i, 0), 2.3 + 1.0 * i, 0, 1, 1.1 - 0.2 * i, face=(0, 1, 0.001), gives=0.4)
    t.hero("Cobb", 2, (-2.15, 0.0, -1.25), 52, "attack", 200, size=1.05, face=(44, -10, 0), layer=3)
    for i in range(20):
        a = t.rng.uniform(0, 6.283)
        t.debris(1, (0.15 + math.cos(a) * 0.8, 0.1, math.sin(a) * 0.8), (math.cos(a), 1.2, math.sin(a)), (0.2, 1.2), 0.3, (0.05, 0.14), "slate", i)
    W.graves(t, 88)
    hour(t, "night", ex=1.10, seed=31)
    t.embers(60, (-1.4, 0.3, -1.0), (1.6, 4.0, 1.4), "light", (0.6, 1.0), (0.012, 0.045), 4.0)
    t.s.lamp(c + (0.2, 0.8, 1.2), "#ffe090", 14, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.12, 1.75, 0.3), 1.30), ((0.08, 1.85, 0.3), 1.45, (6, 0, 4)), ("#0a1236", "#2c4a8c", "#fff0b0")


@scene
def Circle(t):
    """A ring of flowers comes up round them, and nobody inside it is tired."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 4.6, 4.3), (0.0, 0.62, 0.0), 41, 0.05, 6.0
    n = 40
    for i in range(n):
        a = i / n * 6.283
        r = 2.05 + 0.10 * math.sin(i * 2.4)
        p = np.array((math.cos(a) * r, 0.0, math.sin(a) * r))
        S.quad(t.s, p + (0, 0.36, 0), 0.62, 0.78, S.tuft("grass", i % 9, 26, ("rose", "light", "bone")[i % 3]), (0.05 * math.sin(i), 0.35, 1), 0, 2, "leaf", full=False)
        k = 0.20 + 0.07 * (i % 3)
        for q in range(5):                                           # a flower open to the sky
            b = q / 5 * 6.283 + i
            S.box(t.s, p + (math.cos(b) * k * 0.62, 0.62 + 0.05 * (i % 4), math.sin(b) * k * 0.62), (k, 0.05, k), None, F.turned(-math.degrees(b)) @ F.about("z", 16), i, 2, "cloth", tex=S.pane(24, 24, 1 + q, ("rose", "light", "snow")[i % 3], 0.62, 0, 1.0, 0.0))
        S.box(t.s, p + (0, 0.66 + 0.05 * (i % 4), 0), (k * 0.55, 0.09, k * 0.55), "gold", F.turned(20 * i), i, 2, "gold")
    for i in range(3):
        t.card(S.ring(256, 5 + i, "mint" if i else "light", 0.92, 0.035, 36 if i == 1 else 0, 11, 0.05 * i), (0, 0.06 + 0.012 * i, 0), 4.9 - 0.95 * i, 9 * i, 1, 1.2 - 0.2 * i, face=(0, 1, 0.001), gives=0.4)
    for i in range(12):
        a = i / 12 * 6.283
        t.card(S.clover(48, 2, "mint", 1), (math.cos(a) * 0.95, 0.10, math.sin(a) * 0.95), 0.62, -math.degrees(a) - 90, 1, 0.8, face=(0, 1, 0.001), gives=0.2)
    for i, (n_, a) in enumerate((("Linnet", 270), ("Barnaby", 0), ("Nell", 90), ("Quince", 180))):
        q = math.radians(a + 40)
        t.hero(n_, 1, (math.cos(q) * 0.95, 0.0, math.sin(q) * 0.95), 90 - (a + 40), "victory" if n_ == "Linnet" else None, 300, size=0.88, face=((90 - (a + 40)) % 360 if abs((90 - (a + 40)) % 360 - 180) > 90 else 0, -30, 0), layer=2)
    W.meadow(t, 101, hill=0.4, flowers=None)
    hour(t, "dusk", ex=1.02, sat=1.14)
    t.embers(60, (-2.4, 0.3, -2.4), (2.4, 2.8, 2.2), "mint", (0.6, 1.0), (0.012, 0.045), 3.5)
    t.s.lamp((0.0, 2.9, 0.0), "#d0ffc0", 14, 0.4, hard=False)
    t.s.lamp((-1.8, 4.6, 2.8), "#ffe8d0", 13, 0.3)
    t.one, t.cell, t.hue = ((0.0, 0.70, 0.1), 1.95), ((0.0, 0.40, 0.0), 2.62, (1, 2)), ("#0c2420", "#2c6c4c", "#e0ffb0")


@scene
def Ward(t):
    """Something golden has put itself between them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.45, 1.15, 5.2), (0.0, 1.62, 0), 41, 0.05, 4.4
    c, tn = np.array((0.02, 1.60, 0.75)), F.turned(-14)
    pts = [(-0.62, 0.86), (0.62, 0.86), (0.66, 0.10), (0.42, -0.52), (0.0, -0.98), (-0.42, -0.52), (-0.66, 0.10)]
    for j in range(13):                                              # a crest of light: rows of gold that narrow to a point
        y = 0.86 - 0.145 * j
        w = np.interp(-y, [-0.86, -0.10, 0.52, 0.98], [1.30, 1.34, 0.90, 0.10])
        S.box(t.s, c + tn @ np.array((0, y, 0)), (w, 0.146, 0.10), "gold", tn, j, 3, "glass", tex=S.pane(96, 12, 1 + j % 3, "light", 0.44 + 0.02 * j, 0, 0.6, 0.0), through=0.38, glow=0.70, from_=0.40, to=1.0, cast=False)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        a, b = np.array(a), np.array(b)
        m, d = (a + b) / 2, b - a
        S.box(t.s, c + tn @ np.array((m[0], m[1], 0.03)), (np.linalg.norm(d) + 0.12, 0.13, 0.17), "brass", tn @ F.about("z", math.degrees(math.atan2(d[1], d[0]))), 3, 3, "gold", edge=1.0)
    for i in range(8):
        a = i / 8 * 6.283
        l = 0.62 if i % 2 == 0 else 0.36
        S.box(t.s, c + tn @ np.array((math.cos(a) * l * 0.5, math.sin(a) * l * 0.5 + 0.10, 0.10)), (l, 0.11, 0.07), "light", tn @ F.about("z", math.degrees(a)), 1, 3, "light", tex=S.pane(48, 12, 3, "light", 0.86, 0, 0.6, 0.0), glow=1.5, from_=0.1, to=1.0)
    t.hero("Kit", 1, (-1.10, 0.0, -0.35), 26, None, turns={"R-Arm": ("=", -110, 0, 20), "R-Forearm": ("=", -80, 0, 0), "L-Arm": ("=", -40, 0, 20), "L-Forearm": ("=", -50, 0, 0)}, hold=[("bow", "left")], size=1.16, face=(26, 4, 0), lean=(-8, 0), layer=2)
    q = c + tn @ np.array((0.52, 0.30, 0.12))
    t.foe("Trork Warrior", (1.78, 0.0, 0.05), -60, 2.45, dict(ArmR=(-96, 0, -10), ForeR=(-14, 0, 0), ArmL=(-40, 0, 60), LegR=(-34, 0, -6), LegL=(26, 0, 6), Jaw=(24, 0, 0)), lean=(10, 0), face=(-52, 0, 0))
    t.card(S.burst(128, 5, "light", 13, 0.18, 0.05), q, 1.5, 8, 6, 1.4, gives=0.6)
    for i in range(3):
        t.card(S.ring(160, 5 + i, "light", 0.86, 0.06, 0, 11, 0.2), q + (0, 0, -0.04), 1.1 + 0.6 * i, 0, 6, 0.9 - 0.2 * i, face=tuple(tn @ np.array((0, 0, 1.0))), gives=0.2)
    W.wood(t, "pine", 83)
    hour(t, "violet", ex=1.08, sat=1.12)
    t.embers(40, (-1.6, 0.4, -0.4), (1.6, 3.2, 1.6), "light", (0.6, 1.0), (0.012, 0.04), 3.5)
    t.s.lamp(c + (0.2, 0.4, 1.0), "#ffd878", 8, 0.3, hard=False)
    t.s.lamp((-1.6, 3.0, 2.8), "#d0d4ff", 8, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.62, 0.5), 1.20), ((0.02, 1.58, 0.75), 1.15, (3,)), ("#120a34", "#3c2c80", "#ffd878")


@scene
def Sanctuary(t):
    """Outside it blows. Under the arch a flower has just opened."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 6.0), (0.0, 1.72, 0), 42, 0.05, 5.8
    for q, (r, k, g) in enumerate(((1.72, 0.20, 0.9), (1.95, 0.11, 0.6))):       # an arch of light, block by block
        n = 26
        for i in range(n):
            a = math.pi * i / (n - 1)
            p = np.array((math.cos(a) * r, 1.62 + math.sin(a) * r * 0.92, -0.1 * q))
            S.box(t.s, p, (6.283 * r / 2 / n * 1.12, k, k * 1.5), "gold", F.about("z", math.degrees(a) + 90), i, 2, "light", tex=S.pane(24, 16, 1 + i % 4, "light", 0.62, 0, 0.8, 0.0), glow=g, from_=0.2, to=1.0, gives=0.8, edge=0.0)
        for s_ in (-1, 1):
            for j in range(8):
                S.box(t.s, (s_ * r, 0.10 + 0.21 * j, -0.1 * q), (k, 0.20, k * 1.5), "gold", None, j, 2, "light", tex=S.pane(16, 24, 1 + j % 4, "light", 0.62, 0, 0.8, 0.0), glow=g, from_=0.2, to=1.0, gives=0.8, edge=0.0)
    for s_ in (-1, 1):
        S.box(t.s, (s_ * 1.83, 0.10, 0.0), (0.72, 0.24, 0.62), "marble", None, 1, 1, edge=1.0)
    for i in range(3):
        t.card(S.ring(96, 5 + i, "light", 0.72, 0.16, 12, 9), (0, 3.32, 0.12), 0.55 + 0.3 * i, 10 * i, 6, 1.2 - 0.3 * i, gives=0.2)
    for n, x, z, yaw, act in (("Linnet", 0.0, -0.20, 2, "victory"), ("Kit", -0.92, -0.45, 14, None), ("Barnaby", 0.95, -0.45, -14, None)):
        t.hero(n, 1, (x, 0.0, z), yaw, act, 300, size=0.98, face=(yaw, -6, 0), layer=2)
    S.tufts(t.s, S.scatter(70, (-1.7, 1.7), (-0.6, 1.4), 7, 0.0), "grass", 0.42, "rose", 1, 5)
    for i in range(90):                                              # what goes on outside
        x = t.rng.uniform(-3.6, 3.6)
        y, z = t.rng.uniform(0.2, 4.2), t.rng.uniform(-3.0, 1.6)
        if abs(x) < 1.95 and y < 3.2 and z > -0.6:
            continue
        S.box(t.s, (x, y, z), (t.rng.uniform(0.3, 0.7), 0.014, 0.014), "ice", F.about("z", 24), i, 6, "light", glow=0.8, from_=0.0, to=0.5, cast=False, gives=0.0)
    for n, x, z, yaw in (("Void Spectre", -2.75, -0.9, 52), ("Void Larva", 2.65, -0.6, -52)):
        t.foe(n, (x, 0.0, z), yaw, 2.0 if n == "Void Spectre" else 1.2, {}, layer=4, metal=None)
    W.cliff(t, 104, "dusk grass", False)
    hour(t, "storm", ex=1.10, sat=1.12)
    t.embers(50, (-1.5, 0.2, -0.5), (1.5, 3.0, 1.0), "light", (0.6, 1.0), (0.012, 0.045), 3.5)
    t.s.lamp((0.0, 2.7, 0.8), "#ffe0a0", 11, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.85, 0.0), 1.95), ((0.0, 1.75, 0.0), 2.10, (2, 6)), ("#08202c", "#1f5464", "#ffe8a0")


@scene
def Revival(t):
    """Nobody has said that it was over."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.82, 5.8), (0.0, 1.95, 0), 45, 0.05, 5.6
    t.hero("Barnaby", 2, (0.0, 0.62, 0.0), 0, None, turns={"R-Arm": ("=", -24, 0, -58), "L-Arm": ("=", -24, 0, 58), "R-Forearm": ("=", -14, 0, 0), "L-Forearm": ("=", -14, 0, 0), "R-Thigh": (8, 0, -8), "L-Thigh": (-14, 0, 8), "R-Calf": (22, 0, 0), "L-Calf": (30, 0, 0), "Chest": (-14, 0, 0)}, hold=[], size=1.02, face=(0, -24, 0), cape=(-20, -16, -10))
    for left in (False, True):
        S.wing(t.s, (-0.20 if left else 0.20, 1.98, -0.42), F.turned(8 if left else -8), 1.45, "light", left, 1.0, 2, 0.62)
    for i in range(17):
        a = math.radians(-20 + 220 * i / 16)
        d = np.array((math.cos(a), math.sin(a), 0.0))
        S.strip(t.s, np.array((0, 1.9, -1.4)) + d * 0.9, np.array((0, 1.9, -1.4)) + d * (3.4 + 0.8 * (i % 2)), 0.40, S.comet(192, 32, 3 + i, "light", 3), t.eye, 0, glow=0.40, from_=0.05, to=0.7, gives=0.0)
    for i in range(3):
        t.card(S.ring(224, 5 + i, "light", 0.90, 0.05, 24 if i == 1 else 0, 11, 0.12), (0, 0.06 + 0.012 * i, 0), 2.1 + 0.95 * i, 0, 1, 1.1 - 0.2 * i, face=(0, 1, 0.001), gives=0.4)
    for n, x, z, yaw in (("Linnet", -2.25, 0.35, 60), ("Otto", 2.30, 0.10, -60)):
        t.hero(n, 1, (x, 0.0, z), yaw, "victory" if n == "Linnet" else None, 300, size=0.98, face=(yaw * 0.8, -20, 0), layer=3)
    for i in range(26):                                              # feathers
        p = (t.rng.uniform(-2.2, 2.2), t.rng.uniform(0.3, 3.8), t.rng.uniform(-0.8, 1.6))
        S.box(t.s, p, (0.07, 0.24, 0.02), None, F.turned(i * 47) @ F.about("x", i * 31), i, 5, "cloth", tex=S.pane(24, 48, 1 + i % 4, "light", 0.66, 0, 0.8, 0.0), glow=0.5, from_=0.3, to=1.0, cast=False)
    W.sanctum(t, 107)
    hour(t, "night", ex=1.08, seed=33)
    t.embers(60, (-2.0, 0.2, -1.2), (2.0, 4.0, 1.6), "light", (0.6, 1.0), (0.012, 0.045), 4.0)
    t.s.lamp((0.0, 2.2, 1.5), "#ffe8b0", 9, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 2.20, 0.0), 1.55), ((0.0, 2.25, -0.2), 1.75, (2, 5)), ("#10103a", "#3c4c9c", "#fff0b0")


@scene
def Firefly(t):
    """It is small. It is also there all night."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.20, 5.0), (0.0, 1.55, 0), 41, 0.05, 3.7
    c = np.array((-0.30, 1.92, 1.05))
    tn = F.turned(70) @ F.about("x", -14)
    put = lambda x, y, z, size, name, tilt=None, mat=None, **o: S.box(t.s, c + tn @ np.array((x, y, z)) * 0.86, np.asarray(size, float) * 0.86, name, tn if tilt is None else tn @ tilt, int(abs(z) * 40), 2, mat, **o)      # noqa: E731
    lamp_ = dict(tex=S.pane(32, 32, 3, "light", 0.62, 0, 1.6, 0.0), glow=1.8, from_=0.1, to=1.0, gives=1.0)
    put(0, 0, 0.42, (0.40, 0.36, 0.34), "ebony", edge=1.2)           # its head, two large eyes
    for x in (-0.20, 0.20):
        put(x, 0.07, 0.52, (0.17, 0.20, 0.20), None, None, "glass", tex=S.pane(16, 16, 2, "mint", 0.70, 0, 1.0, 0.0), glow=0.7, from_=0.3, to=1.0)
        put(x * 0.7, 0.32, 0.58, (0.04, 0.30, 0.04), "ebony", F.about("x", 34) @ F.about("z", -20 * np.sign(x)))
    put(0, 0.02, 0.10, (0.52, 0.42, 0.40), "red rock", edge=1.2)
    put(0, 0.02, -0.22, (0.50, 0.46, 0.34), "ebony", edge=1.2)
    for i, (z, w) in enumerate(((-0.50, 0.56), (-0.78, 0.50), (-1.02, 0.36))):
        put(0, -0.05 - 0.05 * i, z, (w, w * 0.92, 0.27), None, F.about("x", 8 * i), "light", **lamp_)
    for sd in (-1, 1):                                               # two hard wings lifted, two of glass that beat
        put(sd * 0.36, 0.40, -0.16, (0.42, 0.08, 0.86), "red rock", F.about("z", -46 * sd) @ F.about("y", 18 * sd), edge=1.2)
        put(sd * 0.62, 0.22, -0.30, (0.92, 0.03, 0.62), None, F.about("z", -16 * sd) @ F.about("y", 26 * sd), "glass", tex=S.pane(48, 32, 4, "snow", 0.62, 3, 2.0, 0.0), through=0.55, cast=False)
        for z in (0.20, -0.02, -0.24):
            put(sd * 0.32, -0.28, z, (0.05, 0.30, 0.05), "ebony", F.about("z", 30 * sd))
    t.card(S.burst(128, 5, "light", 15, 0.22, 0.05), c + tn @ np.array((0, -0.1, -0.75)) + (0, 0, -0.3), 1.7, 10, 0, 0.7, gives=0.8)
    for i in range(34):                                              # the way it has come, in loops
        a = i / 33 * 6.283 * 1.3
        p = c + (0.6 + 1.5 * i / 33, 0.35 * math.sin(a * 1.4) - 0.1, -0.9 - 1.3 * i / 33 + 0.3 * math.cos(a))
        t.spark(p, 0.05 * (1 - 0.7 * i / 33), "light", 0.8, 3.0)
    t.hero("Kit", 1, (1.18, 0.0, -0.45), -34, None, turns={"R-Arm": (-20, 0, 0), "L-Arm": ("=", -96, 0, -10), "L-Forearm": ("=", -24, 0, 0)}, hold=[], size=1.16, face=(-26, -8, 0), layer=3)
    W.marsh(t, 91, floor="moss")
    hour(t, "night", ex=1.10, seed=35)
    t.stars = 1.0
    t.embers(26, (-2.4, 0.3, -1.6), (2.4, 3.2, 1.6), "light", (0.7, 1.0), (0.015, 0.045), 4.0)
    t.s.lamp(c + tn @ np.array((0, 0.1, -0.9)) + (0.1, 0.0, 0.7), "#ffe07a", 9, 0.25, hard=False)
    t.s.lamp((-1.6, 3.2, 2.8), "#c4d8ff", 8, 0.3)
    t.one, t.cell, t.hue = ((-0.35, 1.82, 1.2), 1.05), ((-0.48, 1.85, 1.15), 1.05, (2, 0)), ("#0a1a2c", "#1e4c5c", "#ffe88a")


@scene
def HighHopes(t):
    """Everybody looks up, and it goes on rising."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 0.70, 5.8), (0.0, 1.98, 0), 45, 0.05, 5.6
    c = np.array((0.05, 2.32, 0.15))
    S.d20(t.s, c, 0.82, F.turned(-10) @ F.about("x", 10) @ F.about("z", 8), 18, "mint", "light", 0.95, "stone", 2, edge=1.2, base=0.46)
    for left in (False, True):
        S.wing(t.s, c + (-0.55 if left else 0.55, 0.05, -0.25), F.turned(14 if left else -14) @ F.about("z", 6 if left else -6), 1.05, "snow", left, 1.0, 2, 0.0)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.88, 0.045, 0, 11, 0.3), c + (0, -0.95 - 0.42 * i, 0), 1.35 - 0.25 * i, 0, 0, 0.9 - 0.2 * i, face=(0, 1, 0.12), gives=0.2)
    for n, st, x, z, yaw, act in (("Cobb", 1, -1.75, 0.55, 40, "victory"), ("Hester", 1, 1.85, 0.45, -42, None), ("Amos", 1, -0.95, -1.35, 16, None), ("Yarrow", 1, 1.05, -1.35, -16, None)):
        t.hero(n, st, (x, 0.0, z), yaw, act, 300, size=0.98, face=(yaw * 0.7, -36, 0), layer=3)
    for i in range(9):                                               # small hearts that go with it
        t.heart((t.rng.uniform(-1.9, 1.9), t.rng.uniform(0.9, 3.7), t.rng.uniform(-0.8, 0.9)), t.rng.uniform(0.16, 0.30), "mint", F.about("z", t.rng.uniform(-20, 20)), 5, 0.6)
    W.cliff(t, 111, sea=False)
    hour(t, "dawn", ex=1.02, sat=1.14, glow=((0.10, 0.22, -1), "#fff0c0", 8, 1.6))
    t.s.lamp((-1.6, 3.6, 3.0), "#fff4e0", 13, 0.3)
    t.glints = [((-0.30, 2.80, 0.9), 76, "#ffffff", 12)]
    t.one, t.cell, t.hue = ((0.05, 2.35, 0.1), 1.40), ((0.05, 2.35, 0.1), 1.55, (2,)), ("#28326c", "#8a7cc0", "#ffe8d0")


@scene
def Undo(t):
    """The arrow was there. Now it is on its way back, and he only has a cold shoulder."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.4), (0.0, 1.62, 0), 41, 0.05, 4.9
    c = np.array((0.0, 1.72, -0.55))
    n = 36
    for i in range(n):                                               # a clock behind them, as large as a door
        a = i / n * 6.283
        S.box(t.s, c + (math.cos(a) * 1.72, math.sin(a) * 1.72, 0), (0.31, 0.17, 0.24), "brass", F.about("z", math.degrees(a) + 90), i, 0, "gold", edge=1.0)
        if i % 3 == 0:
            l = 0.36 if i % 9 == 0 else 0.20
            S.box(t.s, c + (math.cos(a) * (1.52 - l / 2), math.sin(a) * (1.52 - l / 2), 0.04), (l, 0.10, 0.06), None, F.about("z", math.degrees(a)), i, 0, "light", tex=S.pane(24, 12, 2, "mint", 0.72, 0, 0.8, 0.0), glow=1.1, from_=0.1, to=1.0)
    for r in range(3):
        S.quad(t.s, c + (0, 0, -0.10 - 0.01 * r), 3.4, 3.4, S.ring(192, 3 + r, "mint", (0.80, 0.55, 0.30)[r], 0.03, (0, 24, 0)[r], 11), (0, 0, 1), 9 * r, 0, "light", glow=0.5, from_=0.05, to=0.7, gives=0.0)
    for a, l, w in ((128, 1.15, 0.13), (28, 0.80, 0.16)):             # its hands, and the way they run: back
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        S.box(t.s, c + d * l * 0.45 + (0, 0, 0.10), (l, w, 0.08), "brass", F.about("z", a), 3, 0, "gold", edge=1.0)
        S.box(t.s, c + d * l * 0.98 + (0, 0, 0.10), (0.26, 0.26, 0.08), "brass", F.about("z", a + 45), 3, 0, "gold", edge=1.0)
    t.arc(c + (0, 0, 0.18), 2.7, 100, "mint", 250, 0.14, 1.2, 5, layer=0)
    t.hero("Barnaby", 1, (-0.35, 0.0, 0.45), 40, None, turns={"R-Arm": ("=", -60, 0, 26), "R-Forearm": ("=", -84, 0, 0), "L-Arm": ("=", -20, 0, 24), "L-Forearm": ("=", -40, 0, 0)}, hold=[], size=1.16, face=(38, 4, 0), layer=2)
    q = np.array((0.20, 1.72, 0.95))
    for i, k in enumerate((0.0, 0.62, 1.30)):                        # it was in him, then a hand away, then two
        t.model("Cast_Arrow_Bone" if i == 2 else "Cast_Arrow_Light", "Fly", 150, q + np.array((0.92, 0.16, 0.05)) * (k + 0.35), toward((-0.92, -0.16, -0.05)), 1.0, 5 if i == 2 else 6, "plain" if i == 2 else "light", middle="mid", **({} if i == 2 else dict(glow=0.55 + 0.25 * i, tint=(0.55, 1.15, 0.9), from_=0.2, to=1.0)))
    for i in range(16):
        k = t.rng.random()
        t.spark(q + np.array((0.92, 0.16, 0.05)) * k * 1.8 + t.rng.normal(0, 0.10, 3), t.rng.uniform(0.02, 0.05), "mint", 0.8, 3.5)
    W.temple(t, 113, "marble", "tile")
    hour(t, "aurora", ex=1.08, sat=1.10)
    t.s.lamp((0.1, 1.9, 1.9), "#b8ffe0", 8, 0.3, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#ffe8d0", 11, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.75, 0.0), 1.45), ((0.0, 1.72, -0.5), 1.78, (0,)), ("#0a2430", "#1f6a6c", "#c0ffe4")


@scene
def ChangeofHeart(t):
    """He has thought about it, and he likes the other ones better."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.15, 5.6), (0.0, 1.82, 0), 44, 0.05, 5.2
    t.foe("Trork Warrior", (-0.85, 0.0, 0.20), 62, 2.40, dict(ArmR=(-150, 0, 10), ForeR=(-40, 0, 0), ArmL=(-60, 0, -10), ForeL=(-40, 0, 0), LegR=(-34, 0, -6), LegL=(26, 0, 6), Jaw=(18, 0, 0)), lean=(12, 0), face=(50, 4, 0))
    t.foe("Goblin Scrapper", (1.35, 0.0, -0.05), -50, 1.95, dict(ArmR=(-120, 0, 14), ForeR=(-60, 0, 0), ArmL=(-120, 0, -14), ForeL=(-60, 0, 0), LegR=(-30, 0, -10), LegL=(12, 0, 10), Jaw=(40, 0, 0)), lean=(-18, 0), face=(-36, -16, 0))
    c = np.array((-0.30, 2.92, 0.45))
    t.heart(c, 1.05, "violet", F.turned(-10) @ F.about("z", 8), 5, 0.75, half="light")
    for i in range(3):
        t.card(S.ring(160, 5 + i, "light" if i % 2 else "rose", 0.86, 0.06, 0, 11, 0.25), c + (0, 0, -0.25), 1.5 + 0.55 * i, 0, 0, 0.9 - 0.2 * i, gives=0.2)
    for i in range(18):                                              # a thread of light from her hand to it
        k = i / 17
        t.spark(np.array((2.15, 1.65, -1.05)) * (1 - k) + (c + (0.3, -0.2, -0.2)) * k + (0, 0.65 * math.sin(k * math.pi), 0), 0.035 + 0.03 * k, "light", 0.8, 3.0, 6, turn=F.about("z", 45))
    t.hero("Linnet", 2, (2.35, 0.0, -1.25), -44, "attack", 200, size=1.02, face=(-40, -6, 0), layer=3)
    W.keep(t, 117, "mossy brick", gate=True)
    hour(t, "violet", ex=1.10, sat=1.14)
    t.s.lamp(c + (0.2, 0.1, 1.0), "#ffc0d8", 7, 0.3, hard=False)
    t.s.lamp((-1.4, 3.0, 3.0), "#ffe8d0", 11, 0.3)
    t.one, t.cell, t.hue = ((-0.35, 2.30, 0.2), 1.45), ((-0.30, 2.90, 0.45), 0.86, (5, 0)), ("#1c0a34", "#5c2c74", "#ffd0a0")


@scene
def Reckoning(t):
    """One for each time that somebody was hit. She has counted."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.75, 5.8), (0.0, 1.95, 0), 45, 0.05, 5.4
    c = np.array((0.0, 1.35, 0.10))
    for i in range(5):                                               # five blades of light, points down, in a fan over him
        a = math.radians(-46 + 23 * i)
        d = np.array((math.sin(a), math.cos(a), 0.0))
        p = c + d * 2.05 + (0, 0.05, 0.0)
        tn = F.about("z", -math.degrees(a))
        for part, (y, size) in enumerate(((-0.42, (0.24, 1.10, 0.10)), (-1.04, (0.15, 0.20, 0.09)), (-1.18, (0.07, 0.12, 0.07)))):
            S.box(t.s, p + tn @ np.array((0, y, 0)), size, None, tn, i, 2, "light", tex=S.pane(24, 96, 1 + i, "light", 0.66, 0, 2.2, 0.0), glow=0.95, from_=0.2, to=1.0, gives=0.7)
        S.box(t.s, p + tn @ np.array((0, 0.18, 0)), (0.66, 0.13, 0.17), "brass", tn, i, 2, "gold", edge=1.0)
        S.box(t.s, p + tn @ np.array((0, 0.42, 0)), (0.12, 0.40, 0.12), "brass", tn, i, 2, "gold", edge=1.0)
        S.box(t.s, p + tn @ np.array((0, 0.66, 0)), (0.20, 0.20, 0.20), "blue crystal", tn @ F.about("z", 45), i, 2, "glass")
        t.trail(p + d * 0.3, -d, 1.5, 0.42, "light", 5 + i, 4, 0.6, 0, 1, gives=0.0)
    t.foe("Void Fiend", (0.0, 0.0, 0.0), 6, 1.95, dict(ArmR=(-140, 0, 36), ForeR=(-40, 0, 0), ArmL=(-140, 0, -36), ForeL=(-40, 0, 0), LegR=(-10, 0, -14), LegL=(4, 0, 14)), lean=(-10, 0), face=(2, -36, 0))
    for i in range(2):
        t.card(S.ring(224, 5 + i, "light", 0.90, 0.05, 20 if i == 0 else 0, 11, 0.05), (0, 0.06 + 0.012 * i, 0), 2.6 + 0.9 * i, 0, 1, 1.0 - 0.2 * i, face=(0, 1, 0.001), gives=0.4)
    W.temple(t, 121, "void brick", "tile")
    hour(t, "void", ex=1.08, sat=1.10)
    t.embers(50, (-2.0, 0.2, -1.2), (2.0, 4.0, 1.6), "light", (0.6, 1.0), (0.012, 0.045), 4.0)
    t.s.lamp((0.0, 2.9, 1.3), "#ffe6a0", 14, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 2.25, 0.0), 1.65), ((0.0, 2.75, 0.0), 1.55, (2, 0)), ("#0e0830", "#40288c", "#ffe8a8")


@scene
def EvenHands(t):
    """As much for you as for you."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 2.55, 4.7), (0.0, 1.30, 0), 42, 0.05, 3.9
    for x, sk in ((-0.72, False), (0.72, True)):
        S.hand(t.s, (x, 0.80, 1.05), toward((-0.10 * np.sign(x), 0.24, 1.0)) @ F.about("z", 3 * np.sign(x)), 0.86, "brown", "green cloth", False, None, 2, long_=1.4, left=sk, curl=12)
        t.heart((x, 1.92, 1.05), 0.74, "blood", F.turned(-6 * np.sign(x)) @ F.about("x", -10), 5, 0.70)
        t.card(S.ring(128, 5, "light", 0.86, 0.06, 0, 11, 0.2), (x, 1.92, 0.85), 1.35, 20 * x, 0, 1.0, gives=0.3)
        for i in range(8):
            a = i / 8 * 6.283
            t.trail(np.array((x, 1.92, 0.8)) + (math.cos(a) * 0.95, math.sin(a) * 0.95, 0), (math.cos(a), math.sin(a), 0), 0.38, 0.09, "light", 5 + i, 2, 1.2, 0, 1, w=64, h=16, gives=0.0)
    for i in range(25):                                              # a level line of light between them
        k = i / 24
        t.spark((-0.72 + 1.44 * k, 1.92 + 0.02 * math.sin(i), 1.00), 0.045, "light", 0.8, 3.0, 6, turn=F.about("z", 45))
    t.hero("Cobb", 2, (0.0, 0.0, -0.35), 0, None, turns={"R-Arm": ("=", -58, 0, -14), "L-Arm": ("=", -58, 0, 14), "R-Forearm": ("=", -20, 0, 0), "L-Forearm": ("=", -20, 0, 0)}, hold=[], size=1.24, face=(0, 8, 0), layer=3)
    W.sanctum(t, 127, "sandstone", windows="#a8ffc8")
    hour(t, "gold", ex=1.02, sat=1.12)
    t.s.lamp((0.0, 2.2, 2.3), "#ffd8b8", 6, 0.3, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#fff0dc", 10, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.9), 1.30), ((0.0, 1.55, 1.0), 1.22, (2, 5, 6)), ("#10302c", "#3c7c58", "#ffe8b0")


@scene
def Ripple(t):
    """It is kind to the ones on this side of the water."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.35, 1.55, 5.8), (0.0, 1.25, 0), 42, 0.05, 5.4
    c = np.array((-0.55, 0.10, 0.35))
    for i, (r, h) in enumerate(((0.85, 0.30), (1.65, 0.46), (2.55, 0.62), (3.6, 0.34))):         # rings of water that stand up, block by block
        n = int(16 + 14 * i)
        for j in range(n):
            a = j / n * 6.283
            k = 6.283 * r / n * 1.06
            p = c + (math.cos(a) * r, h * 0.42, -math.sin(a) * r)
            S.box(t.s, p, (k, h * (0.86 + 0.24 * math.sin(j * 2.1 + i)), 0.15), "ice", F.turned(math.degrees(a) + 90), j, 2, "glass", tex=S.pane(32, 48, 1 + j % 5, "mint", 0.40, 0, 2.4, 0.0), through=0.45, glow=0.5, from_=0.45, to=1.0, cast=False)
            if j % 2 == 0:
                t.spark(p + (0, h * 0.62, 0), 0.045 + 0.02 * (j % 3), "mint", 0.85, 2.6)
    t.model("Cast_Mend", "Fly", 180, c + (0, 1.62, 0), F.about("x", 80), 0.95, 5, middle="mid")
    t.trail(c + (0, 1.5, 0), (0, -1, 0), 1.8, 0.42, "mint", 5, 5, 0.9, 6, 2, gives=0.3)
    for n, x, z, yaw in (("Linnet", -2.05, -0.35, 40), ("Nell", -1.35, -1.55, 24)):
        t.hero(n, 1, (x, 0.05, z), yaw, "victory" if n == "Linnet" else None, 300, size=0.98, face=(yaw, 0, 0), layer=3)
    for n, x, y, z, yaw, h in (("Magma Toad", 1.65, 0.45, -0.45, -44, 0.95), ("Goblin Burner", 2.35, 0.35, 0.45, -50, 1.7)):
        t.foe(n, (x, y, z), yaw, h, dict(STRUCK) if n != "Magma Toad" else {}, lean=(-26, 0), metal=None if n == "Magma Toad" else "steel")
    for i in range(6):
        t.card(S.puff(64, 590 + i, "snow", 0.42, 1.0, count=9), (1.5 + t.rng.uniform(-0.5, 1.0), 1.0 + 0.3 * i, t.rng.uniform(-0.8, 0.2)), 0.5 + 0.08 * i, 30 * i, 0, full=False, mat="cloth", cast=False, leak=0.4)
    W.lake(t, 131, "snow", False)
    hour(t, "aurora", ex=1.10, sat=1.10)
    t.stars = 0.6
    t.s.lamp(c + (0.3, 1.9, 1.0), "#a0ffe0", 11, 0.4, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#ffe8d8", 9, 0.3)
    t.one, t.cell, t.hue = ((-0.25, 0.95, 0.3), 1.45), ((-0.45, 0.55, 0.35), 2.05, (2, 5, 6)), ("#06202c", "#14606c", "#b8ffe8")


@scene
def SunnySpot(t):
    """It rains everywhere but here."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.15, 5.8), (0.0, 1.62, 0), 42, 0.05, 5.2
    t.model("Guest_Sunflowers", "Loop", 750, (0.85, 0.0, 0.25), F.turned(-14), 1.10, 2, "leaf")
    t.hero("Cobb", 1, (-0.62, -0.28, 0.35), 24, None, turns={"R-Thigh": ("=", -86, 0, -10), "R-Calf": ("=", 30, 0, 0), "L-Thigh": ("=", -80, 0, 10), "L-Calf": ("=", 78, 0, 0), "R-Arm": ("=", -150, 0, 30), "R-Forearm": ("=", -110, 0, 0), "L-Arm": ("=", -150, 0, -30), "L-Forearm": ("=", -110, 0, 0)}, hold=[], lean=(-26, 0), size=1.16, face=(14, -16, 0), layer=2)
    for i in range(7):                                               # a beam that comes through the clouds
        x = -1.35 + 0.45 * i
        S.strip(t.s, (x * 0.42 - 0.9, 5.6, -1.4), (x, 0.0, -0.5), 0.50, S.comet(256, 32, 7 + i, "light", 4), t.eye, 0, glow=0.30, from_=0.0, to=0.6, gives=0.0)
    n = 34
    for i in range(n):                                               # the edge of it, on the ground
        a = i / n * 6.283
        S.box(t.s, (math.cos(a) * 1.95, 0.04, math.sin(a) * 1.35), (0.28, 0.05, 0.12), "gold", F.turned(-math.degrees(a) + 90), i, 1, "light", tex=S.pane(16, 8, 1, "light", 0.75, 0, 0.6, 0.0), glow=1.2, from_=0.1, to=1.0)
    S.tufts(t.s, S.scatter(130, (-1.8, 1.8), (-1.2, 1.3), 9, 0.0), "grass", 0.34, "light", 1, 5)
    for i in range(120):
        p = np.array((t.rng.uniform(-3.6, 3.6), t.rng.uniform(0.1, 4.4), t.rng.uniform(-3.0, 2.0)))
        if (p[0] / 1.95) ** 2 + (p[2] / 1.4) ** 2 < 1.0 or abs(p[0]) < 1.3:
            continue
        S.box(t.s, p, (0.014, t.rng.uniform(0.25, 0.6), 0.014), "ice", F.about("z", -8), i, 6, "light", glow=0.7, from_=0.0, to=0.5, cast=False, gives=0.0)
    W.marsh(t, 137)
    hour(t, "storm", ex=1.12, sat=1.14)
    t.s.lamp((-0.7, 4.4, 1.0), "#ffe49a", 34, 0.35, to=(0.0, 0.4, 0.1), cone=26)
    t.s.lamp((0.2, 2.2, 2.4), "#ffeec0", 4, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.10, 1.35, 0.2), 1.45), ((0.85, 1.62, 0.3), 1.12, (2,)), ("#0c2430", "#2c6470", "#ffe89a")


@scene
def NotYet(t):
    """The axe hangs in the air. It will come down, but not now."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.10, 5.2), (0.0, 1.68, 0), 42, 0.05, 4.4
    S.hand(t.s, (-0.62, 1.22, 1.75), F.turned(-24) @ F.about("x", -84) @ F.about("z", 0), 0.80, "fair", "white cloth", False, None, 2, long_=1.3, curl=3, spread=9.0, left=True)
    c = np.array((0.42, 2.05, 0.95))
    t.model("Moment_Great_Warrior", "Loop", 200, c + (0.72, 0.42, 0.0), F.about("z", -132) @ F.about("y", 40), 1.05, 4, metal="both", middle="mid")
    for i in range(4):                                               # time stands in rings about it
        t.card(S.ring(192, 5 + i, "light", 0.88, 0.05, 12 if i % 2 else 36, 11, 0.0), np.array((-0.34, 1.72, 1.30)) + (0.10 * i, 0.05 * i, -0.10 * i), 1.35 + 0.42 * i, 15 * i, 0, 1.0 - 0.16 * i, face=(-0.5, -0.1, 1.0), gives=0.25)
    for i in range(22):                                              # sparks that have stopped too
        a = t.rng.uniform(0, 6.283)
        p = np.array((0.05, 1.95, 1.0)) + np.array((math.cos(a) * 0.7, math.sin(a), 0.4 * math.sin(a * 3))) * t.rng.uniform(0.4, 1.3)
        t.spark(p, t.rng.uniform(0.02, 0.05), "light", 0.85, 3.5, 6, turn=F.about("z", 45))
    t.hero("Quince", 1, (-1.35, 0.0, -0.85), 40, None, turns={"R-Arm": ("=", -110, 0, 20), "R-Forearm": ("=", -80, 0, 0), "L-Arm": ("=", -110, 0, -20), "L-Forearm": ("=", -80, 0, 0)}, hold=[], size=1.05, face=(38, -6, 0), layer=3)
    t.foe("Trork Chieftain", (1.62, 0.0, -0.95), -34, 2.65, dict(ArmR=(-150, 0, 10), ForeR=(-30, 0, 0), ArmL=(-150, 0, -10), ForeL=(-30, 0, 0), LegR=(-30, 0, -6), LegL=(22, 0, 6), Jaw=(30, 0, 0)), lean=(8, 0), face=(-28, 0, 0), layer=4)
    W.arena(t, 139)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-0.1, 2.0, 2.2), "#ffe0a0", 8, 0.3, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#fff0dc", 8, 0.3)
    t.one, t.cell, t.hue = ((-0.05, 1.90, 1.0), 1.20), ((-0.25, 1.72, 1.35), 1.05, (2, 0, 6)), ("#181040", "#5c4488", "#ffe0a0")


@scene
def Soak(t):
    """It takes the blow in, and gives it back as something else."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.25, 5.0), (0.0, 1.62, 0), 41, 0.05, 4.2
    c, tn = np.array((-0.05, 1.68, 0.75)), F.turned(8)
    for j in range(12):                                              # a crest that is water: rows that run
        y = 0.90 - 0.16 * j
        w = np.interp(-y, [-0.90, -0.05, 0.50, 1.0], [1.34, 1.38, 0.95, 0.12])
        S.box(t.s, c + tn @ np.array((0.03 * math.sin(j * 1.3), y, 0.03 * math.sin(j * 0.9))), (w, 0.162, 0.16), "ice", tn, j, 3, "glass", tex=S.pane(96, 12, 1 + j % 4, "water", 0.60, 0, 0.8, 0.0), through=0.40, glow=0.50, from_=0.45, to=1.0, cast=False)
    for j, w in enumerate((0.10, 0.22, 0.34, 0.44, 0.50, 0.46, 0.32)):           # a drop on it
        S.box(t.s, c + tn @ np.array((0, 0.46 - 0.115 * j, 0.15)), (w, 0.117, 0.12), None, tn, j, 3, "stone", tex=S.pane(24, 12, 1 + j % 3, "mint", 0.72, 0, 0.8, 0.0), glow=0.9, from_=0.3, to=1.0)
    for s_ in (-1, 1):
        for j in range(9):
            y = 0.90 - 0.16 * j
            w = np.interp(-y, [-0.90, -0.05, 0.50, 1.0], [1.34, 1.38, 0.95, 0.12])
            S.box(t.s, c + tn @ np.array((s_ * (w / 2 + 0.03), y, 0.02)), (0.13, 0.19, 0.22), "brass", tn @ F.about("z", 8 * s_), j, 3, "gold", edge=1.0)
    S.box(t.s, c + tn @ np.array((0, 1.03, 0.02)), (1.58, 0.14, 0.24), "brass", tn, 3, 3, "gold", edge=1.0)
    for i in range(26):                                              # what splashes off it
        a = t.rng.uniform(0, 6.283)
        d = np.array((math.cos(a), math.sin(a), t.rng.uniform(0.1, 0.8)))
        k = t.rng.uniform(0.05, 0.15)
        S.box(t.s, c + (0.45, 0.35, 0.1) + d * t.rng.uniform(0.4, 1.4), (k, k * 1.3, k), None, F.about("z", 45), i, 5, "stone", tex=S.pane(16, 16, 1 + i % 4, "water" if i % 3 else "mint", 0.72, 0, 1.0, 0.0), glow=0.6, from_=0.3, to=1.0, cast=False)
    t.card(S.ring(160, 5, "storm", 0.86, 0.09, 0, 11, 0.2), c + (0.45, 0.35, 0.14), 1.15, 0, 6, 0.9, gives=0.2)
    t.foe("Fen Stalker", (1.75, 0.0, 0.15), -58, 2.05, dict(ArmR=(-120, 0, 10), ForeR=(-20, 0, 0), ArmL=(-60, 0, 40), LegR=(-34, 0, -6), LegL=(26, 0, 6), Jaw=(30, 0, 0)), lean=(12, 0), face=(-50, 0, 0))
    t.hero("Hester", 1, (-1.10, 0.0, -0.40), 30, None, turns={"L-Arm": (-30, 0, 0)}, size=1.14, face=(30, 2, 0), layer=2)
    for i in range(5):
        t.heart((-1.55 + 0.30 * i, 2.35 + 0.22 * (i % 3), 0.45), 0.20 + 0.03 * (i % 2), "mint", F.about("z", 12 * (i - 2)), 5, 0.7)
    W.lake(t, 141, "moss", False)
    hour(t, "mist", ex=1.0, sat=1.14)
    t.s.lamp(c + (0.2, 0.5, 1.2), "#a8f0e8", 6, 0.3, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#fff0dc", 9, 0.3)
    t.one, t.cell, t.hue = ((-0.02, 1.68, 0.6), 1.22), ((-0.05, 1.66, 0.75), 1.18, (3, 5)), ("#06262e", "#1c6a70", "#c8fff0")


@scene
def BraveFace(t):
    """Behind it he is just as afraid as before. It does not show."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.35, 4.7), (0.0, 1.66, 0), 41, 0.05, 4.0
    c = np.array((0.0, 1.86, 0.52))
    for ring_, n, r, l, tl in ((0, 17, 0.62, 0.62, "gold"), (1, 15, 0.52, 0.46, "brass"), (2, 13, 0.42, 0.30, "gold cloth")):        # a mane of gold, three rows
        for i in range(n):
            a = i / n * 6.283 + 0.2 * ring_
            d = np.array((math.cos(a), math.sin(a), 0))
            S.box(t.s, c + d * r * 1.05 + (0, 0, -0.16 + 0.10 * ring_), (0.24, l, 0.13), tl, F.about("z", math.degrees(a) - 90) @ F.about("x", -20), i, 2, "gold", edge=1.0)
    S.box(t.s, c + (0, 0.02, 0.02), (0.92, 0.86, 0.30), "brass", None, 1, 2, "gold", edge=1.0)          # the face of a lion
    S.box(t.s, c + (0, 0.30, 0.14), (0.86, 0.22, 0.16), "gold", F.about("x", -12), 2, 2, "gold", edge=1.0)
    for x in (-1, 1):
        S.box(t.s, c + (x * 0.24, 0.30, 0.22), (0.36, 0.11, 0.12), "brass", F.about("z", -18 * x), 3, 2, "gold", edge=1.0)
        S.box(t.s, c + (x * 0.23, 0.13, 0.17), (0.22, 0.13, 0.05), "ebony", F.about("z", -10 * x), 3, 2, tint=(0.3, 0.2, 0.2))
        S.box(t.s, c + (x * 0.22, 0.13, 0.195), (0.10, 0.10, 0.03), None, None, 3, 2, "light", tex=S.pane(12, 12, 1, "storm", 0.8, 0, 1.0, 0.0), glow=2.2, from_=0.1, to=1.0)
        S.box(t.s, c + (x * 0.17, -0.22, 0.26), (0.33, 0.26, 0.24), "gold", None, 4, 2, "gold", edge=1.0)
        S.box(t.s, c + (x * 0.15, -0.44, 0.24), (0.09, 0.20, 0.09), "bone", None, 5, 2, "stone", edge=1.0)
        S.box(t.s, c + (x * 0.44, 0.52, 0.02), (0.26, 0.26, 0.14), "brass", F.about("z", 20 * x), 6, 2, "gold", edge=1.0)
        for j in range(3):
            S.box(t.s, c + (x * (0.42 + 0.10 * j), -0.18 - 0.07 * j, 0.32), (0.34, 0.025, 0.025), "bone", F.about("z", -12 * x * j), 6, 2, "stone")
    S.box(t.s, c + (0, 0.02, 0.24), (0.20, 0.44, 0.20), "brass", None, 7, 2, "gold", edge=1.0)
    S.box(t.s, c + (0, -0.10, 0.36), (0.26, 0.14, 0.12), "ebony", None, 7, 2, tint=(0.5, 0.25, 0.25))
    S.box(t.s, c + (0, -0.48, 0.14), (0.52, 0.20, 0.22), "red rock", None, 7, 2, tint=(0.8, 0.3, 0.3))
    t.hero("Kit", 1, (0.0, 0.0, -0.05), 0, None, turns={"R-Arm": ("=", -20, 0, -66), "R-Forearm": ("=", -90, 0, 0), "L-Arm": ("=", -20, 0, 66), "L-Forearm": ("=", -90, 0, 0)}, hold=[], size=1.12, face=(0, 2, 0), layer=2, cape=(40, 26, 12))
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.88, 0.05, 24 if i == 0 else 0, 11, 0.1 * i), c + (0, 0, -0.55 - 0.1 * i), 2.6 + 0.75 * i, 0, 0, 0.9 - 0.2 * i, gives=0.2)
    for n, x, z, yaw in (("Goblin Thief", -2.05, -0.95, 40), ("Goblin Food Bearer", 2.10, -0.95, -40)):
        t.foe(n, (x, 0.0, z), yaw, 1.8, dict(ArmR=(-130, 0, 14), ForeR=(-60, 0, 0), ArmL=(-130, 0, -14), ForeL=(-60, 0, 0), LegR=(-20, 0, -10), LegL=(12, 0, 10), Jaw=(40, 0, 0)), lean=(-20, 0), face=(yaw * 0.7, -10, 0))
    W.canyon(t, 143)
    hour(t, "gold", ex=1.0, sat=1.14)
    t.s.lamp((-1.4, 3.0, 3.0), "#fff0d0", 13, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.88, 0.4), 1.12), ((0.0, 1.88, 0.5), 1.10, (2,)), ("#241a50", "#8c5c40", "#ffe8a0")


@scene
def Truce(t):
    """Two swords in the grass, and something has begun to grow up them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 0.95, 5.0), (0.0, 1.42, 0), 42, 0.05, 4.2
    for x, r, st in ((-0.34, 16, 3), (0.34, -16, 2)):
        t.gear("sword" if x < 0 else "blade", st, (x * 0.5, 1.22, 0.65), F.about("z", 180 + r) @ F.turned(20), 1.95, 2, "mid", edge=1.0)
    rng = np.random.default_rng(3)
    for i in range(34):                                              # a vine up both, and its flowers
        k = i / 33
        s_ = 1 if i % 2 else -1
        p = np.array((s_ * (0.52 - 0.86 * k) + 0.10 * math.sin(k * 16), 0.12 + 1.60 * k, 0.72 + 0.14 * math.cos(k * 16)))
        S.box(t.s, p, (0.10, 0.17, 0.10), "moss", F.about("z", 40 * math.sin(k * 16 + i)), i, 2, "leaf", edge=0.8)
        S.quad(t.s, p + (0.08 * s_, 0.05, 0.08), 0.22, 0.22, S.clover(32, i % 5, "leaf", 2), (0.3 * s_, 0.3, 1), 40 * i, 2, "leaf", full=False)
        if i % 7 in (3, 6):
            for q in range(5):
                b = q / 5 * 6.283
                S.box(t.s, p + (math.cos(b) * 0.10, math.sin(b) * 0.10 + 0.05, 0.14), (0.12, 0.12, 0.05), None, F.about("z", math.degrees(b)), i, 2, "cloth", tex=S.pane(16, 16, 1 + q, ("rose", "snow", "light")[(i // 3) % 3], 0.66, 0, 1.0, 0.0))
            S.box(t.s, p + (0, 0.05, 0.18), (0.09, 0.09, 0.08), "gold", None, 1, 2, "gold")
    t.hero("Linnet", 1, (-1.25, 0.0, -0.45), 52, None, turns={"R-Arm": ("=", -78, 0, -6), "R-Forearm": ("=", -14, 0, 0), "L-Arm": (-10, 0, 10)}, hold=[], size=1.08, face=(50, 2, 0), layer=3)
    t.foe("Goblin Scrapper", (1.25, 0.0, -0.45), -52, 1.85, dict(ArmR=(-10, 0, -10), ArmL=(-80, 0, 8), ForeL=(-10, 0, 0), LegR=(-6, 0, -6), LegL=(4, 0, 6), Jaw=(10, 0, 0)), face=(-48, -2, 0), layer=4)
    S.tufts(t.s, S.scatter(110, (-2.6, 2.6), (-1.6, 2.0), 9, 0.0), "grass", 0.40, "rose", 1, 5)
    for n in range(14):                                              # butterflies
        p = np.array((t.rng.uniform(-1.9, 1.9), t.rng.uniform(0.9, 3.0), t.rng.uniform(-0.2, 1.6)))
        for s_ in (-1, 1):
            S.quad(t.s, p + (0.055 * s_, 0, 0), 0.11, 0.13, S.clover(24, 2, ("light", "snow", "rose")[n % 3], 2), (0.7 * s_, 0.3, 1), 0, 5, "leaf", full=False)
    W.meadow(t, 147, hill=0.8)
    hour(t, "dawn", ex=1.04, sat=1.14, glow=((0.1, 0.12, -1), "#ffe8b0", 8, 1.8))
    t.s.lamp((-1.4, 3.0, 3.0), "#fff0d8", 12, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.35, 0.6), 1.25), ((0.0, 1.25, 0.65), 1.30, (2,)), ("#1c3050", "#a87c94", "#ffe8c8")


@scene
def Veil(t):
    """They are there. You could walk past them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.25, 5.6), (0.0, 1.62, 0), 42, 0.05, 5.2
    for n, x, z, yaw in (("Kit", -0.72, -0.35, 12), ("Linnet", 0.62, -0.55, -10), ("Yarrow", 1.65, -1.15, -20)):
        t.hero(n, 1, (x, 0.0, z), yaw, None, size=1.06, face=(yaw * 0.5, 2, 0), layer=2)
    rng = np.random.default_rng(5)
    for i in range(34):                                              # banks of mist, one before the other
        z = -2.2 + 3.6 * (i / 33)
        x = rng.uniform(-3.0, 3.0)
        y = 0.35 + 0.55 * rng.random() + (0.9 if abs(x) > 1.8 and rng.random() < 0.5 else 0.0)
        k = rng.uniform(1.0, 1.9)
        t.card(S.puff(64, 610 + i, "mint" if i % 4 == 0 else "snow", 0.46, 0.96, count=9), (x, y - 0.22 * (z > 0.2), z), k * (0.72 if z > 0.2 else 1.0), rng.uniform(-18, 18), 3 if z > 0.2 else 0, full=False, mat="cloth", cast=False, leak=0.5, tint=(0.86, 0.95, 1.05))
    t.model("Guest_Moon", "Loop", 750, (0.10, 3.15, -2.6), None, 0.86, 0, "light", middle="mid", glow=0.9, from_=0.3, to=1.0)
    for n, x, z, yaw, f in (("Trork Warrior", -1.75, 1.35, 158, 140), ("Goblin Thief", 1.95, 1.25, 206, 222)):
        t.foe(n, (x, -0.55, z), yaw, 1.95 if n == "Trork Warrior" else 1.6, dict(ArmR=(-70, 0, 30), ForeR=(-70, 0, 0), ArmL=(-10, 0, 10)), face=(f, 0, 0), layer=7)
    W.wood(t, "dead", 149, grass="marsh", top="moss")
    hour(t, "night", ex=1.10, seed=41, thick=0.08)
    t.stars = 0.8
    t.s.lamp((0.1, 3.0, -0.6), "#b0dcff", 14, 0.4, hard=False)
    t.s.lamp((-1.6, 3.2, 2.8), "#d0e4ff", 8, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.0), 1.35), ((-0.10, 1.35, 0.2), 1.55, (2, 3)), ("#0a1c34", "#2c5c84", "#d8f0ff")


@scene
def SharedBurden(t):
    """It would have been too much for one."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 0.95, 5.8), (0.0, 1.72, 0), 43, 0.05, 5.4
    c = np.array((0.0, 2.72, 0.0))
    rng = np.random.default_rng(8)
    for i in range(7):                                               # a rock that would crush a house
        for k in range(3):
            q = np.array(((i - 3) * 0.55, 0.28 * math.cos((i - 3) * 0.42) + rng.uniform(-0.05, 0.10), (k - 1) * 0.55))
            w = rng.uniform(0.62, 0.80)
            S.box(t.s, c + q, (w, w * (1.08 - 0.12 * abs(i - 3)), w), "boulder" if (i + k) % 3 else "rock", F.turned(rng.uniform(0, 90)) @ F.about("x", rng.uniform(-14, 14)) @ F.about("z", rng.uniform(-14, 14)), i + k, 2, "stone", edge=1.3)
    for i in range(9):
        S.box(t.s, c + (rng.uniform(-1.5, 1.5), 0.62 + 0.12 * rng.random(), rng.uniform(-0.6, 0.6)), (0.62, 0.12, 0.52), "moss", F.turned(i * 40) @ F.about("z", rng.uniform(-10, 10)), i, 2, "ground")
    for n, st, x, z, yaw in (("Barnaby", 1, -1.42, 0.30, 14), ("Linnet", 1, -0.50, 0.42, 6), ("Otto", 1, 0.50, 0.42, -6), ("Quince", 1, 1.42, 0.30, -14)):
        t.hero(n, st, (x, 0.0, z), yaw, None, turns={"R-Arm": ("=", -168, 0, 8), "R-Forearm": ("=", -10, 0, 0), "L-Arm": ("=", -168, 0, -8), "L-Forearm": ("=", -10, 0, 0), "R-Thigh": (-14, 0, -8), "R-Calf": (18, 0, 0), "L-Thigh": (4, 0, 8)}, hold=[], size=0.98, face=(yaw * 0.4, -2 + 4 * (n == "Otto"), 0), layer=2)
    n = 30
    for i in range(n):                                               # the light helps too
        k = i / (n - 1)
        t.spark((-1.95 + 3.9 * k, 2.16 + 0.05 * math.sin(k * 18), 0.72), 0.045, "light", 0.8, 3.2, 6, turn=F.about("z", 45))
    for i in range(5):
        x = -1.6 + 0.8 * i
        t.trail((x, 2.2, -0.75), (0, 1, 0), 2.2, 0.36, "light", 5 + i, 4, 0.55, 0, 1, gives=0.0)
    t.debris(18, c + (0, -0.3, 0.5), (0, -1, 0.2), (0.3, 1.5), 0.7, (0.04, 0.12), "rock", 4)
    W.meadow(t, 151, hill=1.0)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((0.0, 1.9, 2.4), "#ffe4b8", 8, 0.35, hard=False)
    t.s.lamp((-1.8, 3.6, 3.2), "#ffecd8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.0, 2.05, 0.2), 1.60), ((0.0, 2.05, 0.2), 1.72, (2, 6)), ("#141440", "#4c4c8c", "#ffd8a0")


@scene
def UndyingLight(t):
    """The wind has tried."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 1.20, 5.0), (0.0, 1.62, 0), 42, 0.05, 4.4
    c = np.array((0.0, 0.0, 0.55))
    for i, (y, w, h) in enumerate(((0.30, 1.10, 0.60), (0.66, 0.86, 0.14))):     # a candle on a stone
        S.box(t.s, c + (0, y, 0), (w, h, w), "marble" if i == 0 else "brass", None, i, 2, edge=1.1)
    rng = np.random.default_rng(6)
    for j in range(5):
        S.box(t.s, c + (0, 0.86 + 0.17 * j, 0), (0.48 - 0.02 * (j % 2), 0.18, 0.48 - 0.02 * ((j + 1) % 2)), "white cloth", None, j, 2, "skin", tint=(1.05, 0.98, 0.86), edge=0.6)
    for i in range(9):                                               # wax that ran
        a = i / 9 * 6.283
        l = rng.uniform(0.18, 0.62)
        S.box(t.s, c + (math.cos(a) * 0.25, 1.64 - l / 2, math.sin(a) * 0.25), (0.10, l, 0.10), "white cloth", F.turned(-math.degrees(a)), i, 2, "skin", tint=(1.05, 0.98, 0.86), edge=0.6)
    S.box(t.s, c + (0, 1.74, 0), (0.04, 0.16, 0.04), "ebony", None, 1, 2)
    for j, w in enumerate((0.16, 0.30, 0.40, 0.43, 0.39, 0.31, 0.22, 0.13, 0.06)):        # a flame of blocks, hot in its heart
        for q, (r_, v, kk) in enumerate((("lava", 0.62, 1.0), ("light", 0.86, 0.62))):
            if q and j > 6:
                continue
            S.box(t.s, c + (0.03 * math.sin(j * 0.7), 1.74 + 0.115 * j, 0.10 * q), (w * kk, 0.118, w * kk * 0.8), None, F.turned(20), j, 2, "light", tex=S.pane(24, 12, 1 + j % 3, r_, v, 0, 0.0, 0.0), glow=1.1 + 0.9 * q, from_=0.0, to=0.9, gives=0.7, edge=0.0)
    for i in range(3):
        t.card(S.ring(224, 5 + i, "light", 0.90, 0.04, (36, 0, 12)[i], 11, 0.06 * i), c + (0, 2.10, -0.6 - 0.1 * i), 2.1 + 0.85 * i, 8 * i, 0, 1.0 - 0.2 * i, gives=0.2)
    for n, st, x, z, yaw in (("Barnaby", 1, -1.45, -0.45, 46), ("Nell", 1, 1.45, -0.45, -46), ("Cobb", 1, -0.55, -1.35, 14), ("Hester", 1, 0.75, -1.35, -20)):
        t.hero(n, st, (x, 0.0, z), yaw, None, size=1.02, face=(yaw * 0.7, -4, 0), layer=3)
    for i in range(28):                                              # the wind
        p = np.array((t.rng.uniform(-3.0, 3.0), t.rng.uniform(0.3, 3.9), t.rng.uniform(-2.6, 1.8)))
        t.trail(p, (1, 0.08 * math.sin(i), 0), t.rng.uniform(1.2, 2.6), 0.12, "ice", 5 + i, 2, 0.55, 6 if i % 4 == 0 else 0, 1, w=160, h=16, gives=0.0)
    W.graves(t, 153)
    hour(t, "storm", ex=1.12, sat=1.12)
    t.embers(26, (-1.2, 1.2, 0.0), (1.8, 3.4, 1.4), "light", (0.6, 1.0), (0.012, 0.04), 4.0)
    t.s.lamp(c + (0.0, 2.2, 0.35), "#ffc868", 24, 0.25, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.85, 0.5), 1.15), ((0.02, 1.88, 0.55), 1.02, (2, 0)), ("#08182a", "#1f4a64", "#ffdc90")


@scene
def NewFriend(t):
    """He was dead a moment ago, and rather angry with them. Look at him now."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.15, 1.05, 4.9), (0.0, 1.52, 0), 41, 0.05, 4.4
    f = t.foe("Goblin Scrapper", (0.30, 0.0, 0.25), -6, 2.15, dict(ArmR=(-40, 0, -72), ForeR=(-30, 0, 0), ArmL=(-150, 0, -34), ForeL=(-20, 0, 0), LegR=(-6, 0, -10), LegL=(4, 0, 10), Jaw=(34, 0, 0)), face=(-6, -8, 10), layer=2)
    h = np.asarray(f["Head"]) + (0.0, 0.62, 0.0)
    for i in range(8):                                               # a flower on his head, and a ring of light over it
        a = i / 8 * 6.283
        S.box(t.s, h + (math.cos(a) * 0.26, 0.24 + 0.03 * (i % 2), 0.12 + math.sin(a) * 0.26), (0.32, 0.07, 0.26), None, F.turned(-math.degrees(a)) @ F.about("z", 22), i, 2, "cloth", tex=S.pane(24, 24, 1 + i % 4, "snow" if i % 2 else "rose", 0.66, 0, 1.0, 0.0))
    S.box(t.s, h + (0, 0.29, 0.12), (0.26, 0.16, 0.26), "gold", None, 1, 2, "gold")
    S.box(t.s, h + (0, 0.05, 0.06), (0.06, 0.34, 0.06), "moss", None, 1, 2, "leaf")
    n = 22
    for i in range(n):
        a = i / n * 6.283
        S.box(t.s, h + (math.cos(a) * 0.56, 0.66 + 0.05 * math.sin(a), math.sin(a) * 0.36), (0.17, 0.09, 0.09), None, F.turned(-math.degrees(a) + 90), i, 2, "light", tex=S.pane(16, 8, 1 + i % 3, "light", 0.74, 0, 0.8, 0.0), glow=1.5, from_=0.1, to=1.0)
    t.hero("Linnet", 2, (-1.35, 0.0, -0.10), 48, None, turns={"R-Arm": ("=", -70, 0, -4), "R-Forearm": ("=", -14, 0, 0), "L-Arm": (-30, 0, 6)}, hold=[], size=1.10, face=(46, 2, 0), layer=3)
    t.hero("Barnaby", 1, (1.85, 0.0, -0.95), -36, None, turns={"R-Arm": ("=", -40, 0, 20), "R-Forearm": ("=", -110, 0, 0)}, size=1.08, face=(-34, 2, 10), layer=3)
    t.heart(np.asarray(f["Chest"]) + (0.0, 0.05, 0.42), 0.40, "mint", F.turned(-6), 2, 0.9)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "mint", 0.88, 0.05, 0, 11, 0.3), (0.30, 0.05 + 0.01 * i, 0.25), 1.9 + 0.8 * i, 0, 1, 1.0 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    for i in range(8):
        a = i / 8 * 6.283
        t.trail((0.30 + math.cos(a) * 0.85, 1.0 + 0.5 * (i % 3), 0.25 + math.sin(a) * 0.6), (0, 1, 0), 1.3, 0.22, "mint", 5 + i, 3, 0.7, 0 if math.sin(a) < 0 else 6, 1, w=128, h=24, gives=0.0)
    W.wood(t, "rose", 157)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.embers(30, (-1.6, 0.3, -0.6), (1.8, 3.2, 1.4), "mint", (0.6, 1.0), (0.012, 0.04), 3.5)
    t.s.lamp((-0.9, 2.8, 2.6), "#fff0dc", 12, 0.3)
    t.s.lamp((0.5, 2.6, 1.3), "#c8ffd8", 4, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.28, 1.75, 0.3), 1.12), ((0.28, 1.88, 0.35), 0.98, (2,)), ("#1c1440", "#5c4884", "#ffd8b8")


@scene
def Noon(t):
    """It stands right overhead, and it is not in a good mood."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.55, 5.8), (0.0, 2.02, 0), 46, 0.05, 6.2
    c = np.array((0.0, 2.95, -0.95))
    t.model("Guest_Sun", "Loop", 600, c, F.turned(4) @ F.about("x", 10), 1.12, 2, "gold", middle="mid", metal=None, glow=0.42, from_=0.35, to=1.0, edge=0.8)
    t.card(S.burst(224, 5, "light", 27, 0.24, 0.05), c + (0, 0, -0.7), 5.6, 6, 0, 0.75, gives=0.5)
    for i, x in enumerate((-1.55, -0.55, 0.65, 1.65)):                # what comes down from it
        S.strip(t.s, c + (x * 0.3, -0.4, -0.2), (x * 1.5, 0.0, 0.2), 0.34, S.comet(224, 32, 7 + i, "light", 4), t.eye, 6, glow=0.85, from_=0.0, to=0.6, gives=0.2)
        t.card(S.burst(80, i + 3, "light", 11, 0.2, 0.06), (x * 1.5, 0.25, 0.25), 0.95, 9 * i, 6, 1.1, gives=0.4)
    for n, x, z, yaw, h in (("Goblin Mace", -2.10, 0.35, 34, 1.7), ("Goblin Food Bearer", -0.72, 0.75, 14, 1.55), ("Trork Warrior", 0.85, 0.65, -14, 1.95), ("Ghoul", 2.25, 0.25, -36, 1.8)):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=(-150, 0, -10), ForeR=(-86, 0, 0), ArmL=(-110, 0, 30), ForeL=(-60, 0, 0), LegR=(-20, 0, -10), LegL=(12, 0, 10), Jaw=(34, 0, 0)), lean=(-16, 0), face=(yaw * 0.6, -10, 0))
    W.canyon(t, 163)
    hour(t, "noon", ex=0.96, sat=1.14)
    t.s.lamp((0.0, 2.8, 1.4), "#ffd880", 14, 0.5, hard=False)
    t.one, t.cell, t.hue = ((0.0, 2.60, -0.6), 1.80), ((0.0, 2.95, -0.95), 1.55, (2, 0)), ("#123a6c", "#4c9cd4", "#fff0c0")


@scene
def TwinMend(t):
    """Two leaves on one stalk."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.2), (0.0, 1.60, 0), 41, 0.05, 4.4
    c = np.array((0.0, 0.0, 0.75))
    for i in range(12):                                              # a sprout as tall as they are
        k = i / 11
        S.box(t.s, c + (0.05 * math.sin(k * 5), 0.12 + 1.35 * k, 0), (0.17 - 0.05 * k, 0.15, 0.17 - 0.05 * k), "moss", F.about("z", 8 * math.cos(k * 5)), i, 2, "leaf", edge=0.8)
    for s_ in (-1, 1):                                               # its two leaves, each of rows that widen and narrow
        for j in range(11):
            k = j / 10
            w = 0.74 * math.sin(math.pi * (0.10 + 0.86 * k)) ** 0.8
            a = math.atan2(1.24 * math.cos(2 * k), s_ * 1.02)
            p = c + (0.05, 1.48, 0) + np.array((s_ * (0.10 + 1.02 * k), 0.62 * math.sin(k * 2.0), 0.05 * k))
            tn = F.about("z", math.degrees(a) - 90)
            S.box(t.s, p, (0.70 * w, 0.150, 0.07), None, tn, j, 2, "leaf", tex=S.pane(48, 12, 1 + j % 4, "mint" if s_ > 0 else "leaf", 0.62 + 0.10 * math.sin(k * 3.1), 0, 1.0, 0.0), glow=0.45, from_=0.4, to=1.0, edge=0.8)
            S.box(t.s, p + (0, 0, 0.05), (0.09, 0.16, 0.04), None, tn, j, 2, "leaf", tex=S.pane(12, 12, 1, "light", 0.72, 0, 0.6, 0.0), glow=0.9, from_=0.2, to=1.0)
    for x in (-1.0, 1.0):
        t.card(S.burst(112, int(5 + x), "mint", 13, 0.2, 0.05), (x * 1.02, 2.42, 0.85), 0.95, 10 * x, 6, 1.0, gives=0.5)
    for n, st, x, yaw in (("Amos", 1, -1.30, 24), ("Yarrow", 1, 1.30, -24)):
        t.hero(n, st, (x, 0.0, -0.45), yaw, None, turns={"R-Arm": (-20, 0, 10), "L-Arm": (-20, 0, -10)}, hold=[], size=1.14, face=(yaw * 0.6, -8, 0), layer=3)
    for i in range(20):
        a = i / 20 * 6.283 * 2
        t.spark(c + (math.cos(a) * 0.42, 0.2 + 2.2 * i / 19, math.sin(a) * 0.42), 0.045, "mint", 0.85, 3.0)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "mint", 0.88, 0.05, 0, 11, 0.3), c + (0, 0.05 + 0.01 * i, 0), 1.6 + 0.9 * i, 0, 1, 0.9 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    W.wood(t, "birch", 167)
    hour(t, "gold", ex=1.02, sat=1.14)
    t.s.lamp((-1.4, 3.2, 3.0), "#fff0d8", 11, 0.3)
    t.s.lamp(c + (0, 1.9, 0.9), "#b0ffd0", 5, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.75, 0.7), 1.25), ((0.02, 1.62, 0.75), 1.25, (2, 6)), ("#0e2a24", "#3c7c50", "#e8ffc0")


@scene
def HeadsUp(t):
    """A good helmet, and a good friend who called."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.15, 1.05, 5.2), (0.0, 1.68, 0), 42, 0.05, 4.9
    t.hero("Otto", 1, (-0.25, -0.02, 0.15), 14, None, turns={"R-Arm": ("=", -150, 0, 24), "R-Forearm": ("=", -96, 0, 0), "L-Arm": ("=", -150, 0, -24), "L-Forearm": ("=", -96, 0, 0), "R-Thigh": ("=", -84, 0, -12), "R-Calf": ("=", 96, 0, 0), "L-Thigh": ("=", -84, 0, 12), "L-Calf": ("=", 96, 0, 0), "Chest": (16, 0, 0)}, hold=[], worn=[], size=1.24, face=(14, -14, 0))
    c = np.array((-0.05, 2.66, 0.45))                                # the helmet, and the arrow that has taken it along
    tn = F.about("z", -14) @ F.turned(24) @ F.about("x", 12)
    for (x, y, z), size, name in (((0, -0.16, 0), (1.02, 0.12, 1.02), "brass"), ((0, 0.08, 0), (0.90, 0.40, 0.90), "tin"), ((0, 0.34, 0), (0.70, 0.18, 0.70), "tin"), ((0, 0.45, 0), (0.14, 0.12, 0.84), "brass"), ((0, 0.10, 0.02), (0.13, 0.52, 0.92), "brass"), ((0, 0.70, -0.10), (0.13, 0.42, 0.78), "red cloth"), ((0, 0.62, -0.52), (0.11, 0.34, 0.30), "red cloth"), ((0, -0.24, 0.42), (0.16, 0.26, 0.10), "tin")):
        S.box(t.s, c + tn @ np.array((x, y, z)), size, name, tn, int(y * 10 + z * 5), 5, "cloth" if "cloth" in name else None, edge=1.0)
    t.model("Cast_Arrow_Long", "Fly", 150, c + (0.15, 0.10, 0.10), toward((-1, 0.10, 0.05)), 1.45, 5, middle="mid")
    t.trail(c + (0.8, 0.04, 0.05), (-1, 0.10, 0.05), 2.0, 0.24, "steel", 5, 3, 0.9, 6, 2)
    for i in range(4):
        t.arc(c + (0.25, -0.05, -0.2), 1.5 + 0.35 * i, 150 + 20 * i, "light", 60, 0.10, 0.8 - 0.15 * i, 5 + i, layer=0)
    t.hero("Cobb", 1, (-2.05, 0.0, -0.95), 44, None, turns={"R-Arm": ("=", -96, 0, 6), "R-Forearm": ("=", -4, 0, 0), "L-Arm": ("=", -120, 0, -20), "L-Forearm": ("=", -90, 0, 0)}, hold=[], size=1.05, face=(42, -8, 0), layer=3)
    t.foe("Skeleton Archer", (2.35, 0.0, -1.95), -40, 2.0, dict(ArmL=(-88, 0, -10), ForeL=(-6, 0, 0), ArmR=(-80, 0, 30), ForeR=(-90, 0, 0)), face=(-40, 0, 0))
    for i in range(22):
        S.quad(t.s, (t.rng.uniform(-2.0, 2.0), t.rng.uniform(0.4, 3.4), t.rng.uniform(-0.8, 1.4)), 0.13, 0.13, S.clover(24, i % 5, "autumn", 1), t.rng.normal(0, 1, 3), i * 40, 5, "leaf", full=False)
    W.wood(t, "autumn", 171)
    hour(t, "gold", ex=1.02, sat=1.12)
    t.s.lamp((-1.4, 3.2, 3.0), "#fff0d8", 12, 0.3)
    t.one, t.cell, t.hue = ((-0.08, 2.05, 0.3), 1.30), ((0.0, 2.72, 0.45), 0.98, (5, 6)), ("#241a44", "#8c5c48", "#ffe4a8")


@scene
def Radiance(t):
    """What burns him warms them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.25, 1.05, 5.8), (0.0, 1.95, 0), 45, 0.05, 5.2
    b = t.hero("Linnet", 3, (-0.45, 0.0, 0.10), 22, None, turns={"R-Arm": ("=", -112, 0, 2), "R-Forearm": ("=", -30, 0, 0), "L-Arm": ("=", -50, 0, 40), "L-Forearm": ("=", -30, 0, 0)}, right=(-6, 0, 0), size=1.16, face=(18, -8, 0), cape=(46, 30, 14))
    c = np.asarray(b["right"][0]) + (0.0, 1.42, 0.1)
    t.card(S.burst(192, 5, "light", 19, 0.20, 0.05), c + (0, 0, -0.3), 3.6, 6, 0, 1.0, gives=0.8)
    t.card(S.burst(96, 7, "light", 9, 0.26, 0.08), c + (0, 0, 0.25), 0.95, 0, 6, 1.6, gives=0.6)
    for i in range(3):                                               # red to the one side, green to the other
        d = np.array((1.0, -0.42 - 0.16 * i, 0.10))
        S.strip(t.s, c + d * 0.3, c + d * 2.3, 0.40, S.comet(224, 32, 7 + i, "lava", 4), t.eye, 6, glow=0.9, from_=0.0, to=0.6, gives=0.3)
        d = np.array((-1.0, -0.36 - 0.2 * i, -0.15))
        S.strip(t.s, c + d * 0.3, c + d * 1.7, 0.32, S.comet(224, 32, 17 + i, "mint", 4), t.eye, 6, glow=0.9, from_=0.0, to=0.6, gives=0.3)
    t.foe("Void Crawler", (1.95, 0.0, 0.0), -50, 1.35, {}, lean=(-14, 0), metal=None)
    t.hero("Otto", 1, (-2.05, -0.28, -0.35), 44, None, turns=HURT, hold=[], size=1.08, face=(40, -20, 0), layer=3)
    t.heart((-1.85, 2.45, -0.10), 0.42, "mint", F.about("z", -8), 5, 0.9)
    for i in range(10):
        t.spark((-1.9 + t.rng.uniform(-0.6, 0.6), t.rng.uniform(1.0, 2.6), t.rng.uniform(-0.4, 0.4)), t.rng.uniform(0.02, 0.05), "mint", 0.85, 3.5)
    W.cave(t, 173, "basalt", "gold crystal", "#ffb040")
    hour(t, "cave", ex=1.10, dark="#140a30")
    t.s.lamp(c + (0.1, 0.1, 0.9), "#ffe8a8", 17, 0.3, hard=False)
    t.s.lamp((-1.6, 2.6, 3.2), "#ffe8d0", 7, 0.3)
    t.one, t.cell, t.hue = ((-0.25, 2.20, 0.1), 1.30), (tuple(c), 1.05, (2, 0, 6)), ("#140a30", "#5c3c50", "#ffe8a0")


@scene
def Prism(t):
    """One light goes in. Six come out, and they are cold."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.25, 5.4), (0.0, 1.62, 0), 41, 0.05, 4.8
    c = np.array((-0.30, 1.72, 0.55))
    n = 11                                                           # a prism of glass, standing on its point's three sides
    for j in range(n):
        k = j / (n - 1)
        w = 1.50 * (1 - k) + 0.12
        S.box(t.s, c + (0, -0.62 + 1.28 * k, 0), (w, 1.28 / (n - 1) * 1.04, 0.72), "ice", F.turned(-10), j, 2, "glass", tex=S.pane(96, 12, 1 + j % 4, "snow", 0.52 + 0.03 * (j % 3), 0, 0.5, 0.0), through=0.45, glow=0.35, from_=0.6, to=1.0, cast=False)
    for s_ in (-1, 1):
        S.box(t.s, c + (s_ * 0.38, 0.02, 0.10), (0.09, 1.52, 0.80), None, F.turned(-10) @ F.about("z", 28 * s_), 1, 2, "glass", tex=S.pane(12, 96, 2, "snow", 0.86, 0, 0.6, 0.0), through=0.3, glow=0.8, from_=0.3, to=1.0, cast=False)
    S.box(t.s, c + (0, -0.70, 0.0), (1.70, 0.10, 0.80), None, F.turned(-10), 1, 2, "glass", tex=S.pane(96, 12, 2, "snow", 0.86, 0, 0.6, 0.0), through=0.3, glow=0.8, from_=0.3, to=1.0, cast=False)
    a = np.array((-3.2, 2.95, 0.45))
    S.strip(t.s, a, c + (-0.12, 0.10, 0.1), 0.34, _beam("light"), t.eye, 6, glow=1.5, from_=0.0, to=0.6, gives=0.4)
    for i, r in enumerate(("blood", "lava", "light", "mint", "ice", "violet")):
        d = np.array((2.45, 0.62 - 0.36 * i, -0.35))
        S.strip(t.s, c + (0.22, 0.08 - 0.05 * i, 0.12), c + d, 0.36, _beam(r), t.eye, 6, glow=1.15, from_=0.0, to=0.7, gives=0.3)
    t.foe("Ghoul", (1.85, 0.0, -0.10), -52, 2.2, dict(STRUCK, ArmR=(-60, 0, -80)), lean=(-22, 0), face=(-40, -10, 0), ramp="ice")
    S.shards(t.s, (1.75, 0.0, 0.15), 9, 0.75, (0.4, 1.1), "blue crystal", 4, 26, 4)
    t.hero("Yarrow", 1, (-2.05, 0.0, -1.0), 44, "attack", 200, size=1.02, face=(40, 0, 0), layer=3)
    W.sanctum(t, 177, "slate", windows="#a8d8ff")
    hour(t, "cave", ex=1.12, dark="#0a0e30")
    t.s.lamp(c + (0.1, 0.5, 1.2), "#f0f8ff", 7, 0.3, hard=False)
    t.s.lamp((1.8, 2.4, 1.5), "#b8f0ff", 7, 0.3, hard=False)
    t.s.lamp((-1.8, 3.2, 3.0), "#d8e4ff", 9, 0.3)
    t.one, t.cell, t.hue = ((0.10, 1.70, 0.4), 1.25), ((0.10, 1.68, 0.5), 1.25, (2, 6)), ("#0a0e2c", "#2c3c74", "#e8f4ff")


def _beam(ramp, w=256, h=40):
    """A ray with even sides, hot in its middle."""
    key = ("beam", str(ramp), w, h)
    if key not in S._TILES:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
        n = S.cloudy(x / 26, y / 3, 5)
        d = np.abs(y - h / 2) / (h * 0.42)
        S._TILES[key] = np.ascontiguousarray(np.dstack([S.tone(ramp, S.quant(np.clip(1.0 - 0.55 * d - 0.16 * n, 0, 1), 12)), np.where((d < 1) & (n < 1.06 - 0.35 * d), 255, 0)]).clip(0, 255).astype(np.uint8))
    return S._TILES[key]


@scene
def LayeredWard(t):
    """Through the first, perhaps. Through the second, hardly."""
    t.eye, t.look, t.fov, t.open_, t.focus = (3.05, 1.40, 4.5), (0.05, 1.55, 0.35), 42, 0.05, 4.7
    for q, (ramp, z, k, th) in enumerate((("rose", 1.45, 1.20, 0.34), ("mint", 0.75, 1.08, 0.36), ("light", 0.10, 0.96, 0.36))):       # three crests, one behind the other
        c, tn = np.array((-0.05, 1.62, z)), F.turned(4)
        for j in range(12):
            y = (0.86 - 0.155 * j) * k
            w = np.interp(-y / k, [-0.86, -0.10, 0.52, 0.98], [1.30, 1.34, 0.90, 0.10]) * k
            S.box(t.s, c + tn @ np.array((0, y, 0)), (w, 0.156 * k, 0.07), "gold", tn, j, 3, "glass", tex=S.pane(96, 12, 1 + j % 3, ramp, 0.50, 0, 0.6, 0.0), through=th + 0.16, glow=0.60, from_=0.40, to=1.0, cast=False)
            for s_ in (-1, 1):
                S.box(t.s, c + tn @ np.array((s_ * w / 2, y, 0.01)), (0.10, 0.19 * k, 0.12), None, tn, j, 3, "gold", tex=S.pane(12, 16, 1 + j % 3, ramp, 0.74, 0, 0.8, 0.0), glow=0.6, from_=0.4, to=1.0)
        S.box(t.s, c + tn @ np.array((0, 0.95 * k, 0.01)), (1.42 * k, 0.12, 0.13), None, tn, 1, 3, "gold", tex=S.pane(96, 12, 1, ramp, 0.74, 0, 0.8, 0.0), glow=0.6, from_=0.4, to=1.0)
        S.box(t.s, c + tn @ np.array((0, 0.10 * k, 0.07)), (0.46, 0.46, 0.06), None, tn @ F.about("z", 45), 1, 3, "light", tex=S.pane(24, 24, 1, ramp, 0.82, 0, 1.0, 0.0), glow=1.2, from_=0.1, to=1.0, gives=0.5)
    t.hero("Quince", 1, (-0.10, 0.0, -0.85), 14, None, turns={"R-Arm": (-20, 0, 0)}, size=1.12, face=(20, 2, 0), layer=2)
    rng = np.random.default_rng(7)
    for i in range(15):                                              # a green breath that goes no farther than the first
        p = np.array((rng.uniform(-1.6, 0.3), rng.uniform(0.7, 2.8), 1.75 + 0.8 * rng.random()))
        t.card(S.puff(48, 630 + i, "venom", 0.40, 0.90, count=8), p, rng.uniform(0.24, 0.46), 30 * i, 5, full=False, mat="cloth", cast=False, leak=0.5)
    W.marsh(t, 181)
    hour(t, "aurora", ex=1.10, sat=1.12)
    t.stars = 0.5
    t.s.lamp((0.3, 2.2, 1.9), "#ffe4e8", 6, 0.3, hard=False)
    t.s.lamp((2.6, 3.0, 2.8), "#ffecd8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.62, 0.7), 1.25), ((0.0, 1.60, 0.8), 1.25, (3,)), ("#0a1e30", "#2c5c6c", "#fff0d8")


@scene
def LongVigil(t):
    """She has not slept. The owl has not slept either, but it is paid for that."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.0), (0.0, 1.60, 0), 41, 0.05, 3.9
    t.foe("Owl", (-0.82, 1.28, 1.15), 24, 1.05, {}, foot=True, face=(12, 0, 8), metal=None, layer=2)
    S.box(t.s, (-0.95, 1.20, 1.10), (1.85, 0.17, 0.19), "bark", F.about("z", 4) @ F.turned(8), 1, 2, edge=1.0)      # its branch
    S.box(t.s, (-1.75, 0.92, 1.05), (0.16, 0.75, 0.16), "bark", F.about("z", -26), 1, 2, edge=1.0)
    for i in range(6):
        S.quad(t.s, (-1.55 + 0.32 * i, 1.38 + 0.05 * (i % 2), 1.22), 0.26, 0.26, S.clover(32, i % 5, "dusk", 1), (0.2 * math.sin(i), 0.3, 1), 40 * i, 2, "leaf", full=False)
    t.hero("Linnet", 1, (0.95, -0.02, -0.15), -14, None, turns={"R-Thigh": ("=", -84, 0, -4), "R-Calf": ("=", 88, 0, 0), "L-Thigh": ("=", -84, 0, 4), "L-Calf": ("=", 88, 0, 0), "R-Arm": ("=", -40, 0, 10), "R-Forearm": ("=", -80, 0, 0), "L-Arm": ("=", -40, 0, -10), "L-Forearm": ("=", -80, 0, 0)}, hold=[], size=1.12, face=(-10, 12, 0), layer=2)
    S.box(t.s, (0.95, 0.18, -0.30), (0.75, 0.36, 0.55), "planks", F.turned(-14), 3, 1)
    S.box(t.s, (2.05, 0.20, 0.10), (1.05, 0.34, 1.65), "red cloth", F.turned(8), 3, 0, edge=0.8)              # somebody who sleeps
    S.box(t.s, (2.02, 0.22, -0.95), (0.72, 0.36, 0.42), "white cloth", F.turned(8), 3, 0)
    c = np.array((0.30, 0.0, 0.75))
    for j in range(3):                                               # a candle nearly gone
        S.box(t.s, c + (0, 0.10 + 0.13 * j, 0), (0.24, 0.14, 0.24), "white cloth", None, j, 2, "skin", tint=(1.05, 0.98, 0.86))
    t.card(S.fire(48, 64, 5, 2, "light", 0.05), c + (0, 0.62, 0), 0.42, 0, 6, 1.6, gives=0.8)
    W.camp(t, 191, fire=False)
    t.model("Guest_Moon", "Loop", 750, (0.35, 3.05, -4.6), None, 0.95, 0, "light", middle="mid", glow=0.8, from_=0.3, to=1.0)
    hour(t, "night", ex=1.12, seed=43)
    t.stars = 1.3
    t.s.lamp(c + (0.1, 0.75, 0.35), "#ffc060", 6, 0.2, hard=False)
    t.s.lamp((-1.6, 2.8, 3.0), "#c4d8ff", 11, 0.3)
    t.one, t.cell, t.hue = ((-0.62, 1.75, 1.0), 1.02), ((-0.82, 1.82, 1.15), 0.80, (2,)), ("#080e2a", "#243c78", "#d8e4ff")


@scene
def NoBadRoll(t):
    """A two. And look what grew out of it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 1.35, 5.0), (0.0, 1.55, 0), 41, 0.06, 4.6
    c = np.array((0.0, 0.92, 0.25))
    S.d20(t.s, c, 0.92, F.turned(8) @ F.about("x", 4) @ F.about("z", -8), 2, "slate", "bone", 0.82, "stone", 2, crack=7, burst_=0.05, edge=1.2)
    for i in range(9):                                               # out of a crack in it a stalk, leaves, and a flower as large as the die
        k = i / 8
        S.box(t.s, c + (0.10 + 0.10 * math.sin(k * 4), 0.72 + 0.92 * k, 0.12), (0.11, 0.15, 0.11), "moss", F.about("z", 14 * math.cos(k * 4)), i, 2, "leaf", edge=0.8)
    h = c + (0.06, 1.72, 0.16)
    for row, (n, r, l, z, ramp) in enumerate(((9, 0.42, 0.50, 0.0, "rose"), (7, 0.26, 0.34, 0.07, "snow"))):
        for i in range(n):
            a = i / n * 6.283 + 0.2 * row
            d = np.array((math.cos(a), math.sin(a), 0))
            S.box(t.s, h + d * r + (0, 0, z), (l, 0.27 - 0.05 * row, 0.07), None, F.about("z", math.degrees(a)) @ F.about("y", 20), i, 2, "cloth", tex=S.pane(48, 24, 1 + i % 4, ramp, 0.60 + 0.06 * (i % 2), 0, 1.4, 0.0), edge=0.7)
    S.box(t.s, h + (0, 0, 0.13), (0.30, 0.30, 0.16), "gold", F.about("z", 45), 1, 2, "gold", edge=1.0)
    S.box(t.s, h + (0, 0, 0.13), (0.30, 0.30, 0.14), "gold", None, 1, 2, "gold", edge=1.0)
    for s_, y in ((-1, 0.30), (1, 0.52)):
        t.card(S.clover(64, 2, "leaf", 1), c + (0.10 + 0.28 * s_, 0.85 + y, 0.16), 0.50, -66 * s_, 2, full=False, mat="leaf", leak=0.4, cast=True)
    for i in (0, 1, 3, 4):
        t.heart((-1.25 + 0.62 * i, 2.15 + 0.35 * math.sin(i * 2.1), -0.35 + 0.3 * (i % 2)), 0.26 + 0.05 * (i % 2), "mint", F.about("z", 12 * (i - 2)), 5, 0.7)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "mint", 0.88, 0.05, 0, 11, 0.3), h + (0, 0, -0.4 - 0.1 * i), 1.7 + 0.7 * i, 0, 0, 0.8 - 0.2 * i, gives=0.2)
    t.hero("Cobb", 1, (-1.75, 0.0, -1.35), 36, None, turns={"R-Arm": (-40, 0, 20), "R-Forearm": (-70, 0, 0)}, hold=[], size=1.05, face=(32, 2, 8), layer=3)
    W.meadow(t, 193, hill=0.9)
    hour(t, "dawn", ex=1.04, sat=1.14)
    t.s.lamp((-1.4, 3.2, 3.0), "#fff0dc", 13, 0.3)
    t.one, t.cell, t.hue = ((0.02, 1.62, 0.2), 1.35), ((0.03, 1.62, 0.25), 1.38, (2,)), ("#203050", "#6c7cb0", "#ffe0d8")


@scene
def LongDawn(t):
    """It takes its time about it, and nobody minds."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.95, 6.2), (0.0, 1.60, 0), 42, 0.04, 7.0
    c = np.array((0.15, 1.30, -7.5))
    for r, ramp, v, z in ((3.55, "light", 0.86, 0.0), (4.10, "light", 0.62, -0.1), (4.75, "lava", 0.62, -0.2)):       # half a sun, laid in blocks
        m = 19
        for i in range(m):
            for j in range(m):
                x, y = (i - m // 2) * 0.54, (j - 2) * 0.54
                if math.hypot(x, y) < r:
                    S.box(t.s, c + (x, y, z), (0.55, 0.55, 0.10), None, None, i + j, 0, "light", tex=S.pane(16, 16, 1 + (i + j) % 4, ramp, v + 0.03 * ((i * 3 + j) % 3), 0, 0.0, 0.0), glow=0.95, from_=0.0, to=1.0, gives=0.0, edge=0.0)
    for i in range(15):                                              # its rays, long and flat
        a = math.radians(4 + 172 * i / 14)
        d = np.array((math.cos(a), math.sin(a), 0.0))
        S.strip(t.s, c + d * 5.0 + (0, 0, -0.4), c + d * (8.0 + 1.6 * (i % 2)) + (0, 0, -0.4), 0.70, S.comet(224, 40, 3 + i, "light", 3), t.eye, 0, glow=0.45, from_=0.05, to=0.7, gives=0.0)
    for n, st, x, yaw in (("Linnet", 2, -1.65, 172), ("Barnaby", 1, -0.62, 176), ("Nell", 1, 0.52, 184), ("Quince", 1, 1.55, 188)):
        t.hero(n, st, (x, 0.0, -0.35), yaw, "victory" if n == "Linnet" else None, 300, size=0.84, layer=2, cape=(28, 18, 8), lean=(0, 0))
    l = S.Land(5)
    l.ground(-14, 15, -9, 5, lambda x, z: 0.45 * math.sin(x * 0.35 + 1) * (z < -4), "soil", "meadow")
    l.lay(t.s, 1)
    for i in range(5):
        S.box(t.s, (-9 + 4.5 * i, 0.2 + 0.5 * (i % 2), -9.4), (5.2, 1.6 + 0.7 * (i % 3), 1.2), "dusk grass", None, i, 0)
    S.tufts(t.s, S.scatter(120, (-3.6, 3.6), (-3.0, 2.2), 9, 0.0), "grass", 0.46, "light", 1, 5)
    hour(t, "dawn", ex=1.0, sat=1.14, glow=((0.02, 0.10, -1), "#ffd890", 5, 2.4))
    t.s.lamp((0.2, 2.2, -5.5), "#ffc878", 60, 1.2, hard=False)
    t.s.lamp((-1.8, 3.0, 4.0), "#c0b4ff", 8, 0.4)
    t.one, t.cell, t.hue = ((0.0, 1.55, -1.0), 1.90), ((0.15, 2.70, -7.0), 4.6, (0,)), ("#3a2464", "#d87c84", "#ffe8b0")


@scene
def Fortune(t):
    """A three, one moment. Then he turned it over."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.45, 5.0), (0.0, 1.62, 0), 41, 0.05, 4.0
    c = np.array((0.05, 2.12, 0.65))
    S.d20(t.s, c, 0.68, F.turned(-10) @ F.about("x", -6) @ F.about("z", 10), 18, "gold", "blood", 0.22, "gold", 2, edge=1.0, glow=0.12, from_=0.3, to=1.0)
    S.d20(t.s, (-1.22, 1.22, 0.75), 0.36, F.turned(20) @ F.about("z", -24), 3, "slate", "bone", 0.82, "stone", 2, edge=1.2, glow=0.0)
    n = 22                                                           # an arrow of gold blocks that bends round over it
    for i in range(n):
        k = i / (n - 1)
        a = math.radians(205 - 235 * k)
        p = c + (math.cos(a) * 1.10, math.sin(a) * 0.98 + 0.02, -0.12)
        S.box(t.s, p, (0.21, 0.18 + 0.10 * k, 0.12), None, F.about("z", math.degrees(math.atan2(math.cos(a) * 0.98, -math.sin(a) * 1.10))), i, 2, "light", tex=S.pane(16, 16, 1 + i % 3, "light", 0.60 + 0.22 * k, 0, 1.0, 0.0), glow=0.40 + 0.40 * k, from_=0.2, to=1.0, gives=0.5)
    a = math.radians(-34)
    p = c + (math.cos(a) * 1.10, math.sin(a) * 0.98, -0.10)
    for i in range(5):
        S.box(t.s, p + np.array((0.0, 0.20, 0)) + F.about("z", -12) @ np.array((0, -0.115 * i, 0)), (0.66 - 0.145 * i, 0.12, 0.13), None, F.about("z", -12), i, 2, "light", tex=S.pane(32, 12, 1 + i % 3, "light", 0.80, 0, 1.0, 0.0), glow=0.8, from_=0.2, to=1.0, gives=0.5)
    S.hand(t.s, (0.10, 0.72, 1.0), toward((0.0, 0.42, 1.0)) @ F.about("z", 4), 0.74, "brown", "green cloth", False, None, 2, long_=1.4, curl=20)
    t.hero("Cobb", 2, (0.75, 0.0, -0.95), -10, None, turns={"R-Arm": (-40, 0, 10)}, hold=[], size=1.14, face=(-14, -10, 6), layer=3)
    for i in range(26):
        t.spark(c + t.rng.normal(0, 1, 3) * (1.1, 0.9, 0.5), t.rng.uniform(0.015, 0.05), "light", t.rng.uniform(0.7, 1.0), 4.0)
    W.table(t, 197, at=(-2.25, 0, -1.4))
    hour(t, "cave", ex=1.12, dark="#0a2028", rim="#ffe0a0")
    t.s.lamp(c + (0.2, 0.7, 1.4), "#ffe0a0", 8, 0.3, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#fff0dc", 13, 0.3)
    t.glints = [((-0.20, 2.45, 1.2), 74, "#fff4c8", 12)]
    t.one, t.cell, t.hue = ((0.05, 2.05, 0.6), 1.30), ((0.12, 2.15, 0.6), 1.30, (2, 6)), ("#0a2028", "#2c6464", "#ffe090")


@scene
def Herbalist(t):
    """It tastes of grass. It works."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.15, 1.65, 4.8), (0.0, 1.32, 0), 41, 0.06, 4.0
    c = np.array((-0.10, 1.42, 0.75))
    tn = F.about("z", -6)
    put = lambda x, y, z, size, name, mat=None, tilt=None, **o: S.box(t.s, c + tn @ np.array((x, y, z)), size, name, tn if tilt is None else tn @ tilt, int(abs(x * 9 + y * 7)), 2, mat, **o)      # noqa: E731
    for y, w in ((-0.62, 0.86), (-0.44, 1.08), (-0.24, 1.18), (-0.04, 1.14), (0.14, 0.98), (0.28, 0.72)):        # a flask with something green in it
        put(0, y, 0, (w, 0.20, w * 0.62), None, "glass", tex=S.pane(96, 16, 1 + int(abs(y * 10)) % 4, "mint" if y < 0.05 else "snow", 0.44 if y < 0.05 else 0.62, 0, 0.6, 0.0), through=0.35, glow=0.55 if y < 0.05 else 0.0, from_=0.35, to=1.0, cast=False)
    put(-0.36, 0.02, 0.36, (0.07, 0.62, 0.03), None, "light", F.about("z", -12), tex=S.pane(12, 48, 1, "snow", 0.86, 0, 0.4, 0.0), glow=0.9, from_=0.2, to=1.0)
    put(0, 0.52, 0, (0.34, 0.32, 0.32), None, "glass", tex=S.pane(32, 32, 2, "snow", 0.66, 0, 1.2, 0.0), through=0.4, cast=False)
    put(0, 0.70, 0, (0.46, 0.10, 0.44), "brass", "gold", edge=1.0)
    put(0, 0.88, 0, (0.28, 0.28, 0.28), "bark", None, edge=1.2)
    put(0, 0.36, 0.0, (0.78, 0.09, 0.52), "red cloth", "cloth", edge=0.8)
    for i in range(7):                                               # leaves about its neck
        a = math.radians(200 + 23 * i)
        t.card(S.clover(64, 2, "leaf" if i % 2 else "moss", 1), c + (math.cos(a) * 0.42, 0.50 + math.sin(a) * 0.28, 0.34), 0.50, math.degrees(a) + 90, 2, full=False, mat="leaf", leak=0.4, cast=False)
    for i in range(12):
        t.spark(c + tn @ np.array((t.rng.uniform(-0.36, 0.36), t.rng.uniform(-0.6, 0.0), 0.36)), t.rng.uniform(0.02, 0.05), "mint", 0.9, 2.5)
    S.hand(t.s, (-0.95, 1.05, 0.80), toward((0.86, 0.10, 0.10)) @ F.about("z", 88), 0.62, "fair", "white cloth", True, None, 2, long_=1.3)
    for x, z, k, r in ((1.25, 0.95, 0.52, "rose"), (1.62, 0.35, 0.44, "gold"), (-1.55, 1.15, 0.46, "violet")):       # what it is made of, on the table
        for q in range(5):
            S.quad(t.s, (x + 0.14 * math.cos(q * 1.3), 0.72 + 0.10 * (q % 2), z + 0.14 * math.sin(q * 1.3)), k, k, S.tuft("grass" if r != "violet" else "moss", q + int(z * 9), 24, r), (0.3 * math.sin(q), 0.5, 1), 0, 1, "leaf", full=False)
    for y, w in ((0.62, 0.42), (0.76, 0.52), (0.90, 0.62)):
        S.box(t.s, (1.30, y - 0.02, -0.35), (w, 0.15, w), "marble", F.turned(20), int(y * 9), 1, edge=1.1)
    S.box(t.s, (1.42, 1.18, -0.35), (0.13, 0.66, 0.13), "bone", F.about("z", -26), 1, 1, edge=1.1)
    t.hero("Linnet", 1, (-1.55, 0.0, -0.75), 36, None, turns={"R-Arm": (-40, 0, 10)}, hold=[], size=1.14, face=(30, 8, 0), layer=3)
    S.box(t.s, (0, 0.50, 0.35), (5.6, 0.16, 2.2), "planks", None, 3, 1)
    W.table(t, 199, candle=False)
    hour(t, "cave", ex=1.14, dark="#1c0a24", rim="#ffd890")
    t.s.lamp((1.9, 2.4, 1.4), "#ffb860", 12, 0.3, hard=False)
    t.s.lamp((-1.4, 3.2, 3.0), "#fff0dc", 15, 0.3)
    t.s.lamp(c + (0, -0.2, 0.9), "#a0ffc0", 3, 0.3, hard=False)
    t.one, t.cell, t.hue = ((-0.10, 1.45, 0.7), 1.08), ((-0.08, 1.48, 0.75), 1.02, (2,)), ("#1c0e20", "#5c3c38", "#ffd8a0")


@scene
def Spillover(t):
    """More than she can hold. Good."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.55, 5.0), (0.0, 1.55, 0), 41, 0.05, 4.2
    c = np.array((0.0, 1.55, 0.55))
    for y, w in ((-1.02, 0.86), (-0.90, 0.60), (-0.74, 0.30), (-0.56, 0.24), (-0.40, 0.42), (-0.26, 0.74), (-0.08, 0.98), (0.12, 1.12), (0.30, 1.20)):         # a cup of gold
        for q in range(2):
            S.box(t.s, c + (0, y, 0), (w * 0.94, 0.20, w * 0.94), "brass", F.turned(45 * q), int(y * 10) + q, 2, "gold", edge=1.0)
    for i in range(6):
        a = i / 6 * 6.283 + 0.26
        S.box(t.s, c + (math.sin(a) * 0.55, 0.08, math.cos(a) * 0.55), (0.17, 0.17, 0.08), "blue crystal", F.turned(math.degrees(a)) @ F.about("z", 45), i, 2, "glass", edge=1.2)
    S.box(t.s, c + (0, 0.45, 0), (1.04, 0.16, 1.04), None, None, 1, 2, "light", tex=S.pane(48, 48, 1, "mint", 0.70, 0, 1.0, 0.0), glow=1.0, from_=0.2, to=1.0)
    rng = np.random.default_rng(9)
    for i in range(16):                                              # it runs over on every side
        a = i / 16 * 6.283
        d = np.array((math.sin(a), 0, math.cos(a)))
        l = rng.uniform(0.6, 1.5)
        w = rng.uniform(0.14, 0.26)
        for j in range(int(l / 0.16)):
            S.box(t.s, c + d * (0.63 + 0.05 * min(j, 2)) + (0, 0.42 - 0.16 * j, 0), (w * (1 - 0.05 * j), 0.17, 0.10), None, F.turned(math.degrees(a)), i + j, 2, "light", tex=S.pane(16, 16, 1 + (i + j) % 4, "mint", 0.54 + 0.10 * ((i + j) % 2), 0, 0.6, 0.0), glow=0.45, from_=0.3, to=1.0, gives=0.7)
    t.card(S.burst(144, 5, "mint", 15, 0.2, 0.05), c + (0, 0.75, -0.4), 2.5, 6, 0, 0.9, gives=0.6)
    for i in range(26):
        p = c + (rng.normal(0, 0.55), 0.7 + rng.random() * 1.1, rng.normal(0, 0.4))
        t.spark(p, rng.uniform(0.02, 0.07), "mint", 0.85, 3.5, 5, turn=F.about("z", 45))
    for s_ in (-1, 1):                                               # and where it has run it stands as a shield
        q = np.array((s_ * 1.42, 1.05, 0.25))
        for j in range(8):
            y = 0.52 - 0.145 * j
            w = np.interp(-y, [-0.52, 0.0, 0.34, 0.62], [0.80, 0.82, 0.54, 0.10])
            S.box(t.s, q + (0, y, 0), (w, 0.146, 0.09), "ice", F.turned(-14 * s_), j, 3, "glass", tex=S.pane(48, 12, 1 + j % 3, "mint", 0.50, 0, 0.8, 0.0), through=0.42, glow=0.6, from_=0.4, to=1.0, cast=False)
    for n, x, yaw in (("Hester", -1.55, 24), ("Amos", 1.55, -24)):
        t.hero(n, 1, (x, 0.0, -0.75), yaw, None, size=1.08, face=(yaw * 0.7, 0, 0), layer=3)
    W.sanctum(t, 211, "marble", windows="#c0ffd8")
    hour(t, "violet", ex=1.08, sat=1.12)
    t.s.lamp(c + (0, 1.0, 1.0), "#b8ffd8", 9, 0.3, hard=False)
    t.s.lamp((-1.6, 3.2, 3.0), "#ffe8d8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.65, 0.5), 1.20), ((0.0, 1.62, 0.55), 1.18, (2, 0, 5)), ("#160e34", "#4c3c84", "#d0ffe0")


@scene
def Rainbow(t):
    """After the storm, and somebody has earned it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.85, 6.0), (0.0, 1.90, 0), 44, 0.05, 5.8
    n = 34
    for q, ramp in enumerate(("blood", "lava", "light", "mint", "mana", "violet")):         # seven would have been one too many
        r = 2.62 - 0.225 * q
        for i in range(n):
            a = math.pi * (0.02 + 0.96 * i / (n - 1))
            p = np.array((math.cos(a) * r * 1.02, 0.25 + math.sin(a) * r * 1.12, -1.25 - 0.02 * q))
            S.box(t.s, p, (math.pi * r / n * 1.16, 0.236, 0.16), None, F.about("z", math.degrees(a) + 90), i, 2, "light", tex=S.pane(24, 16, 1 + (i + q) % 4, ramp, 0.60 + 0.05 * ((i + q) % 2), 0, 0.5, 0.0), glow=0.62, from_=0.2, to=1.0, gives=0.4, edge=0.0)
    for n_, st, x, z, yaw, act in (("Kit", 1, -0.95, 0.35, 12, "victory"), ("Linnet", 2, 0.0, 0.55, 0, "victory"), ("Barnaby", 1, 0.95, 0.35, -12, "victory")):
        t.hero(n_, st, (x, 0.0, z), yaw, act, 400, size=0.92, face=(yaw * 0.5, -12, 0), layer=3)
    for s_ in (-1, 1):                                               # a cloud at either end
        for i in range(7):
            t.card(S.puff(64, 650 + i + 9 * s_, "snow", 0.46, 1.0, count=9), (s_ * 2.35 + t.rng.uniform(-0.75, 0.75), 0.35 + t.rng.uniform(-0.15, 0.45), -0.85 + 0.06 * i), t.rng.uniform(0.8, 1.3), t.rng.uniform(-20, 20), 2, full=False, mat="cloth", cast=False, leak=0.4)
    for i in range(18):
        t.spark((t.rng.uniform(-2.4, 2.4), t.rng.uniform(0.6, 3.8), t.rng.uniform(-0.8, 1.2)), t.rng.uniform(0.02, 0.05), ("light", "mint", "rose")[i % 3], 0.85, 3.0)
    W.meadow(t, 223, hill=0.9, flowers="light")
    hour(t, "noon", ex=1.0, sat=1.14)
    t.s.lamp((-1.4, 3.2, 3.4), "#fff0dc", 9, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.95, -0.6), 1.85), ((0.0, 1.55, -1.2), 2.95, (2,)), ("#1c4c8c", "#6cb4e4", "#ffffff")


@scene
def KeeptheChange(t):
    """He had no use for it. Somebody else will."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.15, 5.2), (0.0, 1.68, 0), 42, 0.05, 4.6
    f = t.foe("Trork Warrior", (0.75, 0.0, 0.05), -20, 2.30, dict(ArmR=(-20, 0, -40), ForeR=(-40, 0, 0), ArmL=(-20, 0, 40), ForeL=(-40, 0, 0), LegR=(-10, 0, -10), LegL=(8, 0, 10), Jaw=(20, 0, 0)), lean=(0, 6), face=(-16, 14, 12))
    h = np.asarray(f["Head"]) + (0.05, 0.92, 0.10)
    S.d20(t.s, h, 0.56, F.turned(-6) @ F.about("x", 6) @ F.about("z", -10), 2, "violet", "bone", 0.95, "stone", 2, edge=1.2, base=0.42, glow=0.0)
    for i in range(5):                                               # it has just come down on him
        a = math.radians(24 + 33 * i)
        d = np.array((math.cos(a), math.sin(a), 0.1))
        t.trail(h + d * 1.05, d, 0.42, 0.12, "violet", 5 + i, 2, 1.4, 6, 1, w=64, h=16, gives=0.0)
    n = 18
    for i in range(n):                                               # the way it came
        k = i / (n - 1)
        p = np.array((-1.25, 1.90, 0.10)) * (1 - k) + (h + (0, 0.35, 0)) * k + (0, 0.75 * math.sin(k * math.pi), 0)
        if k < 0.86:
            t.spark(p, 0.035 + 0.04 * k, "violet", 0.72, 3.0, 6, turn=F.about("z", 45))
    t.hero("Cobb", 1, (-1.35, 0.0, 0.05), 150, None, turns={"R-Arm": ("=", -150, 0, 10), "R-Forearm": ("=", -30, 0, 0), "L-Arm": ("=", -20, 0, 20), "L-Forearm": ("=", -90, 0, 0)}, hold=[], size=1.12, face=(60, 0, 0), layer=3, cape=(20, 14, 8))
    for s_ in (-1, 1):
        t.card(S.burst(48, 3 + s_, "light", 5, 0.34, 0.18), h + (0.75 * s_, -0.30, 0.2), 0.34, 20 * s_, 6, 1.1, gives=0.2)
    W.keep(t, 227, "warm brick", gate=True)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-1.4, 3.2, 3.0), "#fff0dc", 13, 0.3)
    t.s.lamp(h + (0.2, 0.4, 1.1), "#c8a0ff", 4, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.62, 2.35, 0.1), 1.15), ((0.70, 2.62, 0.15), 1.02, (2, 4)), ("#160a30", "#50307c", "#ffd8a0")
