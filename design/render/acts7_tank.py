"""The Tank's pictures (scenes7.py says what a scene is): Nell and Otto, their shields, and who runs into them."""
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
def BatteringRam(t):
    """The shield has become a ram's head, and what it meets leaves the ground."""
    t.eye, t.look, t.fov, t.open_, t.focus, t.roll = (-0.4, 0.8, 6.4), (-0.05, 1.62, 0), 38, 0.05, 6.0, -5
    t.model("Prop_Ram_Head", "Play", 150, (-0.72, 1.80, 1.05), F.turned(180 + 30) @ F.about("z", 8), 0.86, 5, "stone", hide=("F23", "F24", "F25"), middle=(37, 74, 17), relief=0.7, edge=0.9, glow=2.5, metal="gold")
    t.card(S.burst(144, 4), (-1.12, 1.80, -0.1), 2.7, 8, 0, 1.6, gives=0.5)
    t.hero("Nell", 3, (1.72, 0.52, -0.70), -50, "guard", 300, turns={"R-Thigh": (26, 0, 0), "L-Thigh": (-24, 0, 0), "R-Calf": (24, 0, 0), "R-Arm": (50, 0, -20), "L-Arm": (48, 0, 0)}, right=(150, 0, 0), lean=(20, 0), cape=(48, 22, -14), size=1.40, face=(-46, 4, 4))
    t.foe("Trork Warrior", (-1.78, 1.70, 0.35), 40, 2.5, dict(ArmR=(70, 0, -70), ForeR=(-20, 0, 0), ArmL=(-20, 0, 84), ForeL=(-50, 0, 0), LegR=(-70, 0, -8), LegL=(-40, 0, 12), ShinR=(44, 0, 0), ShinL=(50, 0, 0), Jaw=(18, 0, 0)), lean=(-22, 22), foot=False, face=(34, 4, 16))
    l = S.Land(5)
    l.ground(-12, 13, -18, 3, lambda x, z: 0, "marble", "tile")
    for x, z, h, br in ((-6, -8, 9, 0), (-1, -12, 10, 4), (5, -11, 12, 0), (-10, -13, 12, 0), (11, -14, 12, 3)):
        S.pillar(l, x, z, 0, h, "marble", True, br, x + 20)
    l.lay(t.s, 0)
    S.rubble(t.s, (0.6, 0.05, -1.0), 16, 2.2, (0.10, 0.34), "slate", 4)
    t.debris(22, (-1.0, 1.7, 0.3), (0.0, 0.7, 0.3), (0.6, 2.0), 0.8, (0.04, 0.14), "slate", 6)
    for i, (x, y, z, h) in enumerate(((1.9, 0.12, 0.6, 0.8), (1.0, 0.14, 0.9, 0.7), (0.2, 0.10, 0.5, 0.6), (2.4, 0.4, -0.6, 1.0))):
        t.card(S.puff(64, i + 2, "warm", 0.45, 1.0), (x, y, z), h, 0, 5, full=False, mat="cloth", cast=False)
    t.s.sun((0.55, 0.42, -0.75), "#ffb070", 3.0, 2)
    t.s.sun((-0.7, 0.5, -0.7), "#4fb8ff", 1.6, 3)
    t.s.lamp((-0.9, 2.0, 1.9), "#ffd890", 13, 0.3)
    t.s.lamp((0.7, 3.2, 2.2), "#ffcf9a", 8, 0.4)
    t.s.sky = dict(up=(0.08, 0.18, 0.40), side=(0.14, 0.26, 0.42), down=(0.08, 0.06, 0.12), k=0.7)
    t.s.air = dict(thick=0.035, colour=(1.0, 0.80, 0.66), ahead=0.55, low=0.0, high=6.0, lumps=0.6, grain=0.5, ambient=0.6, near=7.4)
    t.sky = lambda sh: S.gradient(sh, [(-1, "#f0a060"), (0, "#f09a58"), (0.08, "#d8685c"), (0.20, "#4c62ac"), (0.5, "#1c3f8a"), (1, "#102458")], sun=((0.35, 0.10, -1), "#ffc890", 9, 0.8), seed=5, clouds=0.45, cloud="#b85a70")
    t.paint = dict(ex=1.0, bloom_=0.7, dark="#14144e", rim="#8fd8ff", rim_way=(-0.7, -0.6), rim_k=0.4, sat=1.22, contrast=1.22)
    t.one, t.cell, t.hue = ((-0.75, 1.85, 0.7), 1.20), ((-0.72, 1.85, 0.9), 1.12, (5, 0)), ("#141440", "#5a4a80", "#ffd090")


FRONT = -90                                                          # a shield of gear6 looks along +x: with this it looks at us


@scene
def ShieldBash(t):
    """Nobody has ever been so near to that shield and stayed on his feet."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.05, 5.2), (0.0, 1.62, 0), 41, 0.05, 4.6
    t.hero("Otto", 2, (-1.20, 0.0, -0.25), 62, None, turns={"L-Arm": ("=", -86, 0, -8), "L-Forearm": ("=", -8, 0, 0), "R-Arm": (30, 0, -20), "R-Thigh": (-36, 0, -6), "L-Thigh": (30, 0, 8), "R-Calf": (22, 0, 0), "Chest": (0, 30, 0)}, left=(0, -10, 0), lean=(20, 0), size=1.22, face=(50, 6, 0), cape=(50, 32, 14))
    t.gear("shield", 2, (0.25, 1.72, 0.55), F.turned(FRONT + 74) @ F.about("x", 8), 1.42, 2, "mid", edge=1.0)
    t.foe("Zombie", (1.35, 0.05, 0.0), -58, 2.35, dict(STRUCK, ArmR=(-60, 0, -80), ArmL=(-50, 0, 84), Head=(0, 0, 24)), lean=(-34, 0), face=(-20, -14, 26))
    c = np.array((0.68, 1.80, 0.62))
    t.card(S.burst(176, 5, "light", 15, 0.16, 0.05), c + (0, 0, -0.75), 3.1, 10, 0, 1.0, gives=0.6)
    t.model("Worn_Stagger", "Loop", 600, (1.42, 2.62, 0.35), F.turned(20) @ F.about("x", 14), 0.95, 6, "light", middle="mid", glow=1.0, from_=0.2, to=0.9)
    for i in range(22):
        a = t.rng.uniform(-1.4, 1.6)
        d = np.array((math.cos(a), math.sin(a), t.rng.uniform(-0.2, 0.8)))
        t.trail(c + d * t.rng.uniform(0.6, 1.7), d, 0.5, 0.07, "light", 40 + i, 2, 1.6, 6, 1, w=96, h=12, gives=0.0)
    t.debris(12, c, (0.8, 0.5, 0.3), (0.4, 1.6), 0.7, (0.04, 0.10), "bone", 4)
    W.graves(t, 51)
    hour(t, "dusk", ex=1.06, sat=1.12)
    t.s.lamp(c + (-0.2, 0.3, 1.2), "#ffe0a0", 9, 0.3, hard=False)
    t.s.lamp((-1.4, 3.0, 2.6), "#e0e8ff", 9, 0.3)
    t.one, t.cell, t.hue = ((0.45, 1.80, 0.5), 1.15), ((0.30, 1.74, 0.55), 1.05, (2, 0, 6)), ("#14143a", "#3c4c90", "#ffe0a0")


@scene
def Taunt(t):
    """He knocks on his shield, and every eye in the place is on him."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.8), (0.0, 1.70, 0), 41, 0.05, 6.2
    t.hero("Otto", 2, (0.0, 0.12, -0.75), 4, None, turns={"L-Arm": ("=", -62, 0, -26), "L-Forearm": ("=", -46, 0, 0), "R-Arm": ("=", -90, 0, 30), "R-Forearm": ("=", -40, 0, 0), "R-Thigh": (-6, 0, -12), "L-Thigh": (4, 0, 12)}, left=(0, 0, 0), right=(24, 0, 60), size=1.16, face=(0, 4, 0), cape=(30, 20, 10))
    for i in range(3):                                               # the ring of it: a mask of gold that shouts, and its waves
        t.card(S.ring(192, 5 + i, "lava", 0.86, 0.07 - 0.015 * i, 0, 11, 0.25), (0.0, 1.95, -1.3 - 0.1 * i), 2.6 + 1.35 * i, 14 * i, 0, 1.0 - 0.25 * i, gives=0.15)
    for x, z, n, yaw, h in ((-1.75, 1.15, "Goblin Scrapper", 150, 1.75), (1.85, 1.05, "Trork Warrior", 208, 2.2), (-2.35, -0.2, "Skeleton Archer", 110, 2.2), (2.45, -0.4, "Goblin Mace", 250, 1.95)):
        t.foe(n, (x, -0.25 if z > 0 else 0.0, z), yaw, h, dict(ArmR=(-50, 0, -20), ForeR=(-50, 0, 0), ArmL=(-50, 0, 20), ForeL=(-50, 0, 0), LegR=(-20, 0, -4), LegL=(16, 0, 4)), lean=(8, 0), layer=7 if z > 0 else 4)
    W.arena(t, 56)
    hour(t, "dusk", ex=1.06, sat=1.14)
    t.embers(50, (-2.4, 0.4, -1.6), (2.4, 3.8, 1.6))
    t.s.lamp((0.0, 2.6, 0.8), "#ff9a50", 13, 0.3, hard=False)
    t.s.lamp((-1.8, 3.4, 2.2), "#ffe4c8", 9, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.95, -0.7), 1.40), ((0.0, 1.95, -0.7), 1.30, (2, 0)), ("#220a18", "#7c2c28", "#ffb050")


@scene
def Bulwark(t):
    """The shield is as large as he needs it to be."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.75, 1.15, 5.4), (0.0, 1.62, 0), 40, 0.05, 4.9
    tn = F.turned(-20) @ F.about("x", -6)
    c = np.array((-0.10, 1.55, 0.35))
    S.tower(t.s, c, tn, 1.42, "blue cloth", "gold", "diamond", 2, glow=True)
    for i, (x, y, yaw, pitch) in enumerate(((-0.35, 0.72, 170, 8), (0.42, 0.42, 196, -6), (0.30, -0.62, 184, 14), (-0.42, -0.35, 166, -4), (0.12, 1.05, 190, 20))):
        t.model("Cast_Arrow", "Fly", 150, c + tn @ np.array((x * 1.4, y * 1.2, 0.20)), F.turned(yaw - 20) @ F.about("x", pitch), 1.0, 2, middle=(0, 0, 14))
    t.hero("Nell", 2, (0.62, 0.0, -0.75), -28, None, turns={"L-Arm": ("=", -80, 0, -10), "L-Forearm": ("=", -20, 0, 0), "R-Thigh": (28, 0, -8), "L-Thigh": (-30, 0, 8), "L-Calf": (20, 0, 0)}, hold=[("sword", "right")], lean=(12, 0), size=1.12, face=(-16, 4, 0), cape=(30, 20, 10), layer=3)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "mana", 0.88, 0.05, 0, 11, 0.22), c + (0.05, 0, -0.5 - 0.12 * i), 3.4 + 0.7 * i, 0, 0, 0.8 - 0.2 * i, gives=0.2)
    for i in range(9):                                               # more of them come
        q = np.array((t.rng.uniform(-3.0, 1.2), t.rng.uniform(1.8, 4.0), t.rng.uniform(0.8, 2.0)))
        t.model("Cast_Arrow", "Fly", 150, q, toward((c - q) * (1, 1, 0.6)), 0.75, 5, middle=(0, 0, 0))
    W.snowfield(t, 63)
    hour(t, "violet", ex=1.06, sat=1.12)
    t.s.lamp(c + (0.2, 0.6, 1.8), "#cfe0ff", 9, 0.3)
    t.s.lamp(c + (0, 0.1, 0.8), "#5fb0ff", 5, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.70, 0.2), 1.40), ((-0.10, 1.58, 0.35), 1.45, (2,)), ("#0c1038", "#3a4a9c", "#a8d0ff")


@scene
def Slam(t):
    """The edge goes into the ground, and the ground tells everybody."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 2.75, 5.0), (0.0, 1.12, 0), 43, 0.05, 5.0
    t.hero("Nell", 3, (0.0, 0.0, -0.55), 0, None, turns={"L-Arm": ("=", -66, 0, -30), "L-Forearm": ("=", -26, 0, 0), "R-Arm": ("=", -66, 0, 30), "R-Forearm": ("=", -26, 0, 0), "R-Thigh": ("=", -76, 0, -18), "R-Calf": ("=", 86, 0, 0), "L-Thigh": ("=", -20, 0, 18), "L-Calf": ("=", 74, 0, 0)}, hold=[], lean=(16, 0), size=1.24, face=(0, 0, 0), cape=(60, 40, 18))
    t.gear("shield_daisy", 3, (0.0, 0.98, 0.42), F.turned(FRONT) @ F.about("z", 8), 1.36, 2, "mid", edge=1.0)
    for i in range(11):                                              # the ground cracks from under it, toward us and to the sides
        a = math.radians(-196 + 21.2 * i)
        d = np.array((math.cos(a), 0, -math.sin(a) * 1.0))
        p = np.array((0.0, 0.03, 0.42))
        for j in range(7):
            w = 0.26 * (1 - j / 8.5)
            q = p + d * (0.34 + 0.40 * j) + np.array((d[2], 0, -d[0])) * 0.13 * math.sin(j * 2.2 + i)
            S.box(t.s, q, (w * 0.7, 0.05, 0.42), "lava", toward(d + np.array((d[2], 0, -d[0])) * 0.3 * math.cos(j * 2.2 + i)), i, 1, "light", glow=1.9 - 0.18 * j, from_=0.0, to=0.8)
            for sd in (-1, 1):
                k = t.rng.uniform(0.12, 0.26) * (1.2 - 0.11 * j)
                S.box(t.s, q + np.array((d[2], 0, -d[0])) * sd * (0.24 + 0.4 * w) + (0, 0.02 + 0.5 * k, 0), (k, k * 1.1, k * 1.3), "slate", toward(d) @ F.about("z", 26 * sd) @ F.about("x", t.rng.uniform(-14, 14)), i + j, 1, edge=1.3)
    t.debris(46, (0, 0.2, 0.4), (0, 1, 0.3), (0.5, 2.7), 0.9, (0.05, 0.19), "slate", 4)
    for i in range(8):
        a = i / 8 * 6.283
        t.card(S.puff(64, 390 + i, "warm", 0.45, 1.0, count=9), (math.cos(a) * 1.9, 0.25, math.sin(a) * 0.8 - 0.4), t.rng.uniform(0.6, 1.0), 30 * i, 0, full=False, mat="cloth", cast=False)
    W.temple(t, 97, "marble", "tile")
    hour(t, "dawn", ex=1.04, sat=1.12)
    t.s.lamp((0.0, 0.45, 1.3), "#ff9a48", 9, 0.3, hard=False)
    t.s.lamp((-1.5, 3.0, 2.6), "#fff0dc", 9, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.35, 0.1), 1.30), ((0.0, 0.82, 0.5), 1.25, (2, 1)), ("#1c1030", "#7c4a4c", "#ffb060")


@scene
def HoldTheLine(t):
    """Two of them in a narrow place, a wall of shields, and all the others in front of it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.30, 6.0), (0.0, 1.62, 0), 42, 0.05, 5.9
    for i, (x, n) in enumerate(((-0.78, "Otto"), (0.78, "Nell"))):
        t.hero(n, 2, (x, 0.12, -0.42), -6 * x, None, turns={"L-Arm": ("=", -80, 0, -6), "L-Forearm": ("=", -16, 0, 0), "R-Arm": ("=", -150, 0, 24), "R-Forearm": ("=", -30, 0, 0)}, hold=[("sword", "right")], right=(-20, 0, -12), lean=(8, 0), size=1.24, face=(-4 * x, 6, 0), layer=2, cape=(24, 16, 8))
    for i in range(4):                                               # the wall they make
        S.tower(t.s, (-1.80 + 1.20 * i, 1.00, 0.30 + 0.05 * (i % 2)), F.turned((i - 1.5) * -3) @ F.about("x", -6), 1.08, "blue cloth", "gold", "boss", 3, i)
    for n, x, z, yaw, h in (("Trork Warrior", -2.05, 2.25, 160, 2.15), ("Goblin Scrapper", -0.55, 2.55, 176, 1.75), ("Trork Sentry", 1.05, 2.45, 186, 2.05), ("Goblin Mace", 2.25, 2.05, 202, 1.85)):
        t.foe(n, (x, -0.95, z), yaw, h, dict(ArmR=(-150, 0, 24), ForeR=(-30, 0, 0), ArmL=(-140, 0, -24), ForeL=(-40, 0, 0), LegR=(-30, 0, -4), LegL=(24, 0, 4)), lean=(10, 0), layer=7)
    for x, y, r in ((-1.2, 1.35, 14), (0.55, 1.62, -8), (1.85, 1.20, 22)):
        t.card(S.burst(96, int(9 + x * 3), "light", 11, 0.18, 0.06), (x, y, 0.75), 0.85, r, 6, 1.2, gives=0.5)
    for i in range(12):
        t.card(S.puff(64, 410 + i, "sand", 0.42, 0.95, count=9), (t.rng.uniform(-3.0, 3.0), t.rng.uniform(0.0, 0.4), t.rng.uniform(-1.4, 1.4)), t.rng.uniform(0.5, 0.9), 30 * i, 5, full=False, mat="cloth", cast=False)
    W.canyon(t, 83)
    hour(t, "ember", ex=1.04, sat=1.10)
    t.embers(50, (-2.6, 0.8, -2.6), (2.6, 3.8, 1.0))
    t.s.lamp((-1.4, 3.0, 3.0), "#ffe4c8", 13, 0.35)
    t.s.lamp((0.0, 3.2, -1.6), "#ff9a50", 8, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.50, 0.2), 1.45), ((0.0, 1.12, 0.3), 1.30, (3,)), ("#180c1c", "#6c2c24", "#ffb060")


@scene
def Bastion(t):
    """Four walls come up out of nothing, and inside them it is quiet."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.45, 2.10, 6.4), (0.0, 1.45, 0), 42, 0.05, 6.0
    for i in range(7):
        a = math.radians(-26 + i * 38.7)
        d = np.array((math.cos(a), 0, -math.sin(a)))
        S.tower(t.s, d * 1.95 + (0, 1.32, 0), toward(d), 1.36, "iron", "gold", "diamond", 3, i, back="iron", glow=True)
    b = t.hero("Otto", 3, (0.0, 0.10, 0.10), 8, None, turns={"R-Arm": ("=", -168, 0, 10), "R-Forearm": ("=", -10, 0, 0), "L-Arm": (-20, 0, 16), "R-Thigh": (-8, 0, -10), "L-Thigh": (6, 0, 10)}, right=(-6, 0, 0), size=1.02, face=(6, -8, 0), cape=(30, 20, 10))
    for n, x, z, yaw in (("Linnet", -0.92, 0.25, 24), ("Kit", 0.92, 0.10, -24)):
        t.hero(n, 1, (x, 0.10, z), yaw, None, size=0.86, face=(yaw * 0.5, 0, 0), layer=2)
    for i in range(3):
        t.card(S.ring(224, 5 + i, "light", 0.90, 0.045, 24 if i == 1 else 0, 11, 0.15), (0, 0.06 + 0.012 * i, 0), 3.4 + 1.1 * i, 0, 1, 1.0 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    for i in range(7):
        a = math.radians(-26 + i * 38.7)
        d = np.array((math.cos(a), 0, -math.sin(a)))
        t.trail(d * 1.95 + (0, 3.6, 0), (0, 1, 0), 1.2, 0.5, "light", 5 + i, 5, 0.7, 0, 1, w=96, h=48, gives=0.0)
    W.void(t, 23)
    hour(t, "void", ex=1.08, sat=1.12)
    t.embers(50, (-2.2, 0.3, -1.8), (2.2, 4.2, 1.6), "light", (0.6, 1.0), (0.012, 0.04), 3.5)
    t.s.lamp((0.0, 2.2, 0.4), "#ffd890", 10, 0.3, hard=False)
    t.s.lamp((-1.6, 4.0, 3.0), "#dce4ff", 12, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, -0.2), 1.85), ((0.0, 1.45, -0.5), 2.25, (2, 3)), ("#0e0a2c", "#3c2c80", "#ffd890")


@scene
def BodyShield(t):
    """He is not a large shield. But he is there."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 1.05, 4.9), (0.0, 1.52, 0), 41, 0.05, 4.2
    t.foe("Goblin Thief", (0.0, 0.32, 0.62), 12, 1.85, dict(ArmR=(-24, 0, -96), ForeR=(-20, 0, 0), ArmL=(-24, 0, 96), ForeL=(-20, 0, 0), LegR=(-34, 0, -14), LegL=(-20, 0, 16), ShinR=(40, 0, 0), ShinL=(30, 0, 0), Jaw=(34, 0, 0)), lean=(-8, 6), face=(24, 0, 6))
    t.hero("Nell", 1, (-0.12, 0.0, -0.45), 12, None, turns={"R-Arm": ("=", -104, 0, 14), "R-Forearm": ("=", -24, 0, 0), "L-Arm": ("=", -40, 0, 30), "L-Forearm": ("=", -50, 0, 0)}, hold=[("shield_daisy", "left")], left=(0, 10, 0), size=1.26, face=(14, 6, 4), cape=(20, 14, 8))
    for i, (x, y, z, k) in enumerate(((1.22, 1.72, 2.05, 1.5), (1.75, 2.75, 1.4, 1.15), (0.72, 0.75, 2.5, 1.2))):
        q = np.array((x, y, z))
        d = np.array((0.1, 1.45, 0.7)) - q
        t.model("Cast_Arrow_Bone", "Fly", 150, q, toward(d), k, 5, middle=(0, 0, 0))
        t.trail(q - d / np.linalg.norm(d) * 0.3, d, 1.2, 0.16, "steel", 5 + i, 3, 0.8, 6, 1, w=128, h=16, gives=0.0)
    W.keep(t, 67, "mossy brick", gate=False)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((1.2, 2.2, 2.6), "#ffd8a8", 9, 0.3)
    t.s.lamp((-1.6, 3.0, 2.0), "#c8d4ff", 8, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.55, 0.4), 1.05), ((0.05, 1.42, 0.6), 1.00, (4, 2)), ("#1c0e2c", "#6a3a4c", "#ffd8a0")


@scene
def ShieldThrow(t):
    """It comes back. Mostly."""
    t.eye, t.look, t.fov, t.open_, t.focus, t.roll = (0.2, 1.05, 5.4), (0.0, 1.60, 0), 42, 0.05, 3.6, 6
    c = np.array((0.42, 1.78, 1.55))
    t.gear("shield_daisy", 2, c, F.about("x", 58) @ F.about("z", 20) @ F.turned(FRONT), 1.55, 5, "mid", edge=1.1)
    for i in range(3):
        t.arc(c + (0, 0, -0.05 * i), 2.3 + 0.35 * i, 160 + 60 * i, "steel" if i else "light", 200, 0.12, 0.9 - 0.15 * i, 5 + i, face=(0.05, 0.84, 0.54))
    for i in range(12):
        o = np.array((t.rng.uniform(-0.7, 0.7), t.rng.uniform(-0.3, 0.3), -0.3))
        t.trail(c + o, (0.42, 0.02, 1.0), 2.8, 0.13, "mana" if i % 2 else "steel", 5 + i, 3, 0.8, 6, 1, w=192, h=18, gives=0.0)
    t.hero("Nell", 2, (-1.35, 0.0, -1.55), 30, None, turns={"L-Arm": ("=", -84, 0, -10), "L-Forearm": ("=", -4, 0, 0), "R-Arm": (30, 0, -30), "R-Thigh": (30, 0, -6), "L-Thigh": (-36, 0, 8), "L-Calf": (24, 0, 0), "Chest": (0, 24, 0)}, hold=[("sword", "right")], lean=(14, 0), size=1.06, face=(24, 2, 0), cape=(46, 30, 12), layer=3)
    for n, x, z, yaw in (("Goblin Miner", 2.05, -0.9, -40), ("Goblin Scrapper", 2.75, -1.9, -50)):
        t.foe(n, (x, 0.0, z), yaw, 1.8, dict(ArmR=(-150, 0, 20), ForeR=(-40, 0, 0), ArmL=(-150, 0, -20), ForeL=(-40, 0, 0), LegR=(-20, 0, -6), LegL=(16, 0, 6), Jaw=(24, 0, 0)), lean=(-8, 0), face=(-30, 0, 0))
    W.wood(t, "pine", 41)
    hour(t, "noon", ex=1.0, sat=1.14)
    t.s.lamp(c + (-0.6, 1.4, 1.4), "#fff0dc", 10, 0.3)
    t.one, t.cell, t.hue = ((0.35, 1.75, 1.3), 1.05), ((0.42, 1.78, 1.55), 1.00, (5, 6)), ("#0c2430", "#2c6c6c", "#e0f4ff")


@scene
def RedRag(t):
    """All of them at once, heads down, at a piece of cloth."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 0.95, 5.8), (0.0, 1.55, 0), 42, 0.05, 5.0
    t.hero("Otto", 1, (-1.30, 0.0, -0.45), 52, None, turns={"R-Arm": ("=", -78, 0, 26), "R-Forearm": ("=", -4, 0, 0), "L-Arm": ("=", 20, 0, 60), "L-Forearm": ("=", -90, 0, 0), "R-Thigh": (4, 0, -4), "L-Thigh": (-4, 0, 4)}, hold=[], lean=(-8, 0), size=1.18, face=(50, 2, 0), cape=(14, 10, 6))
    t.model("Worn_Red_Rag", "Loop", 360, (0.10, 1.72, 0.45), F.turned(-16) @ F.about("z", -5), 1.18, 2, "cloth", middle="mid", metal="gold")
    t.foe("Bear", (1.62, 0.0, 0.05), -58, 1.95, dict(LegFL=(-50, 0, 0), LegFR=(-20, 0, 0), ShinFL=(40, 0, 0), LegHL=(34, 0, 0), LegHR=(10, 0, 0), Head=(18, 0, 0), Jaw=(26, 0, 0)), lean=(6, 0), metal=None)
    t.foe("Goblin Scrapper", (2.55, 0.1, -1.9), -48, 1.75, dict(ArmR=(-150, 0, 24), ArmL=(-110, 0, -20), LegR=(-50, 0, -4), LegL=(34, 0, 4), Jaw=(24, 0, 0)), lean=(20, 0), face=(-40, 0, 0))
    for i in range(14):
        t.card(S.puff(64, 430 + i, "sand", 0.42, 0.95, count=9), (t.rng.uniform(0.6, 3.2), t.rng.uniform(0.0, 0.6), t.rng.uniform(-2.0, 0.4)), t.rng.uniform(0.5, 1.0), 30 * i, 5, full=False, mat="cloth", cast=False)
    t.debris(20, (1.2, 0.1, 0.0), (0.6, 0.8, 0.3), (0.3, 1.6), 0.8, (0.04, 0.12), "sand", 4)
    W.arena(t, 66)
    hour(t, "noon", ex=0.98, sat=1.18)
    t.s.lamp((-1.6, 3.0, 3.0), "#fff0dc", 9, 0.3)
    t.one, t.cell, t.hue = ((0.25, 1.70, 0.3), 1.25), ((0.12, 1.70, 0.45), 1.08, (2,)), ("#3a2410", "#c08a44", "#fff0c0")


@scene
def LaughingStock(t):
    """They laugh so much that they cannot aim."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.25, 5.0), (0.0, 1.70, 0), 41, 0.05, 4.7
    b = t.hero("Otto", 1, (0.0, 0.0, 0.0), 0, None, turns={"R-Arm": ("=", -70, 0, -62), "R-Forearm": ("=", -80, 0, 0), "L-Arm": ("=", -70, 0, 62), "L-Forearm": ("=", -80, 0, 0), "R-Thigh": ("=", -60, 0, -20), "R-Calf": ("=", 70, 0, 0), "L-Thigh": (0, 0, 6)}, hold=[], size=1.18, face=(0, -4, 12), lean=(0, -5), cape=(30, 20, 10))
    t.model("Worn_Jester_Cap", "Loop", 300, np.asarray(b["Head"]) + (0.12, 0.72, 0.02), F.about("z", 12), 0.80, 2, "cloth", middle="mid", metal="gold")
    for n, x, z, yaw, h, lean in (("Goblin Scrapper", -1.72, -0.35, 46, 1.85, (-24, 8)), ("Trork Warrior", 1.80, -0.55, -46, 2.35, (-18, -8)), ("Goblin Food Bearer", -2.55, -1.6, 34, 1.9, (24, 0)), ("Goblin Thief", 2.75, -1.6, -40, 1.8, (-26, 0))):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=(-50, 0, 40), ForeR=(-90, 0, 0), ArmL=(-50, 0, -40), ForeL=(-90, 0, 0), LegR=(-14, 0, -6), LegL=(10, 0, 8), Jaw=(40, 0, 0)), lean=lean, face=(yaw * 0.7, -24, 0))
    cols = ("rose", "light", "violet", "mint")
    for i in range(9):                                               # lamps as a stage has them
        x = -2.6 + 0.65 * i
        S.box(t.s, (x, 0.06, 1.55), (0.22, 0.14, 0.18), "iron", None, i, 1)
        t.spark((x, 0.17, 1.55), 0.12, "light", 0.9, 4.0, 1)
    for x, s in ((-3.1, 1), (3.1, -1)):                              # and a curtain on either side
        for j in range(6):
            S.box(t.s, (x + s * 0.18 * j - s * 0.4, 2.6, -2.4 + 0.12 * (j % 2)), (0.26, 5.4, 0.30), "red cloth", F.turned(18 * (-1) ** j), j, 0)
    S.box(t.s, (0, 4.55, -2.5), (7.6, 0.9, 0.3), "red cloth", None, 3, 0)
    S.box(t.s, (0, 4.05, -2.45), (7.6, 0.12, 0.36), "gold", None, 3, 0)
    S.box(t.s, (0, 2.0, -4.2), (12, 7, 0.3), "violet cloth", None, 3, 0)
    S.box(t.s, (0, -0.10, -0.5), (12, 0.2, 7), "planks", None, 3, 1)
    hour(t, "cave", ex=1.12, sat=1.16)
    t.s.lamp((0.0, 0.5, 1.9), "#ffc870", 13, 0.5, hard=False)
    t.s.lamp((-0.9, 4.2, 2.2), "#ffe8c8", 18, 0.3, to=(0, 1.5, 0), cone=30)
    t.one, t.cell, t.hue = ((0.0, 2.05, 0.0), 1.10), ((0.08, 2.42, 0.0), 0.92, (2,)), ("#1c0a34", "#6a2c84", "#ffd070")


@scene
def LeapBehind(t):
    """They look for him where he was."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 6.0), (0.0, 1.62, 0), 42, 0.05, 5.2
    for n, x, z, yaw, h, f in (("Trork Warrior", -1.25, 0.55, 10, 2.25, 16), ("Goblin Mace", 1.30, 0.55, -8, 2.0, -20)):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=(-60, 0, -16), ForeR=(-60, 0, 0), ArmL=(-60, 0, 16), ForeL=(-60, 0, 0), LegR=(-16, 0, -6), LegL=(14, 0, 6)), lean=(6, 0), face=(f, 6, 0))
    t.hero("Nell", 2, (0.05, 0.62, -1.05), 0, None, turns={"R-Arm": ("=", -150, 0, 30), "R-Forearm": ("=", -20, 0, 0), "L-Arm": ("=", -40, 0, 40), "L-Forearm": ("=", -40, 0, 0), "R-Thigh": ("=", -70, 0, -14), "R-Calf": ("=", 84, 0, 0), "L-Thigh": ("=", -30, 0, 14), "L-Calf": ("=", 70, 0, 0)}, right=(-30, 0, -16), left=(0, -30, 0), size=1.16, face=(0, 8, 0), cape=(-70, -40, -20))
    n = 30                                                           # the way over their heads
    for i in range(n):
        k = i / (n - 1)
        a = math.pi * (0.10 + 0.72 * k)
        p = np.array((2.35 * math.cos(a) * 0.55 + 0.25 * k, 0.55 + 2.85 * math.sin(a), 2.0 - 3.0 * k))
        r = 0.05 + 0.10 * k
        t.spark(p, r, "light", 0.8, 2.0 + 1.5 * k, 6, turn=F.about("z", 45))
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.86, 0.06, 0, 11, 0.3), (0.05, 0.06 + 0.01 * i, -1.05), 1.8 + 0.9 * i, 0, 1, 1.0 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    for i in range(9):
        a = i / 9 * 6.283
        t.card(S.puff(64, 450 + i, "snow", 0.42, 0.95, count=9), (0.05 + math.cos(a) * 1.1, 0.15, -1.05 + math.sin(a) * 0.9), 0.6, 30 * i, 5, full=False, mat="cloth", cast=False, leak=0.4)
    W.snowfield(t, 73)
    hour(t, "night", ex=1.10, seed=21, moon=(0.72, 0.16, 0.09))
    t.stars = 0.8
    t.s.lamp((0.0, 2.6, 0.2), "#ffd890", 9, 0.3, hard=False)
    t.s.lamp((-1.6, 2.6, 3.0), "#c8d8ff", 9, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.90, -0.6), 1.35), ((0.05, 1.85, -0.9), 1.25, (2, 6)), ("#0a1234", "#2c4a90", "#ffe0a0")


@scene
def BeatThat(t):
    """Seven was too low. Eleven was too low. Now it takes a sixteen."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.30, 1.35, 5.2), (0.0, 1.55, 0), 40, 0.05, 4.6
    tn = F.turned(-10) @ F.about("x", -4)
    c = np.array((0.12, 1.55, 0.0))
    S.tower(t.s, c, tn, 1.36, "iron", "gold", None, 2)
    S.d20(t.s, c + tn @ np.array((0, 0.12, 0.42)), 0.62, tn @ F.about("z", 6), 16, "gold", "blood", 0.22, "gold", 2, edge=1.0, glow=0.10, from_=0.3, to=1.0)
    for at, r, n, q in (((-1.30, 1.05, 1.15), 0.42, 7, 40), ((1.35, 2.35, 0.95), 0.40, 11, -30)):        # two that were not enough
        S.d20(t.s, at, r, F.turned(q * 0.5) @ F.about("z", q), n, "slate", "bone", 0.8, "stone", 4, crack=5, burst_=0.24, edge=1.1)
        at = np.asarray(at, float)
        d = at - c
        t.debris(9, at, d + (0, 0.3, 0.3), (0.3, 0.9), 0.6, (0.04, 0.12), "slate", int(r * 100))
        t.card(S.burst(96, int(r * 90), "light", 11, 0.18, 0.06), at - d * 0.30, 0.95, 20, 6, 1.2, gives=0.5)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.86, 0.05, 0, 11, 0.25), c + tn @ np.array((0, 0.12, -0.35 - 0.1 * i)), 2.6 + 0.8 * i, 0, 0, 0.8 - 0.2 * i, gives=0.2)
    t.hero("Otto", 1, (0.75, 0.0, -0.95), -20, None, turns={"L-Arm": ("=", -80, 0, -10), "L-Forearm": ("=", -20, 0, 0)}, hold=[], size=1.14, face=(-12, 0, 0), layer=3)
    W.cave(t, 45, "basalt", "gold crystal", "#ffb040")
    hour(t, "cave", ex=1.12, dark="#0c1030")
    t.embers(40, (-2.0, 0.4, -1.0), (2.0, 3.4, 1.6), "light", (0.6, 1.0), (0.012, 0.04), 3.5)
    t.s.lamp(c + (0.0, 0.5, 1.9), "#ffd890", 9, 0.35, hard=False)
    t.s.lamp((-1.8, 3.2, 2.6), "#c8d8ff", 11, 0.3)
    t.one, t.cell, t.hue = ((0.12, 1.65, 0.1), 1.30), ((0.12, 1.62, 0.1), 1.20, (2, 0)), ("#0e1230", "#3c4c7c", "#ffd070")


@scene
def LivingStone(t):
    """It grows a little every turn, and it has begun to flower."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.45, 0.95, 5.0), (0.0, 1.50, 0), 41, 0.05, 4.4
    rng = np.random.default_rng(6)
    c = np.array((0.0, 1.10, 0.45))
    for j in range(5):                                               # a shield of stones that lean on one another, moss in every joint
        for i in range(5):
            x, y = (i - 2) * 0.50 + 0.25 * (j % 2 == 0), (j - 2) * 0.46
            if abs(x) > (0.30, 0.62, 0.95, 1.10, 0.95)[j]:
                continue
            k = rng.uniform(0.46, 0.60)
            q = c + np.array((x, y, -0.10 * x * x + rng.uniform(-0.05, 0.10)))
            tn = F.turned(-16 * x) @ F.about("z", rng.uniform(-9, 9)) @ F.about("x", rng.uniform(-6, 6))
            S.box(t.s, q, (k, k * 0.92, 0.42), "boulder" if (i + j) % 3 else "rock", tn, i + 5 * j, 2, "stone", edge=1.3)
            if rng.random() < 0.72:
                S.box(t.s, q + tn @ np.array((0, k * 0.46, 0.02)), (k * 0.96, 0.10, 0.44), "moss", tn, i, 2, "ground")
                for _ in range(2):
                    S.quad(t.s, q + tn @ np.array((rng.uniform(-0.2, 0.2), k * 0.46 + 0.12, 0.14)), 0.26, 0.26, S.tuft("grass", int(rng.integers(9)), 24, "rose" if rng.random() < 0.6 else "gold"), (0.1, 0, 1), 0, 2, "leaf", full=False)
    for i in range(5):
        S.box(t.s, c + ((-0.55, 0.62, 0.02, -0.30, 0.40)[i], (0.42, -0.10, -0.55, -0.62, 0.86)[i], 0.24), (0.06, 0.30, 0.05), "lava", F.about("z", 40 * i), i, 2, "light", glow=1.6, from_=0.0, to=0.8)
    t.hero("Otto", 1, (0.05, 0.42, -0.30), 6, None, turns={"L-Arm": ("=", -80, 0, -14), "L-Forearm": ("=", -16, 0, 0), "R-Arm": ("=", -80, 0, 14), "R-Forearm": ("=", -16, 0, 0)}, hold=[], size=1.30, face=(8, 0, 0), layer=3)
    t.foe("Goblin Miner", (-1.85, 0.0, 0.10), 74, 1.75, dict(ArmR=(-150, 0, 20), ForeR=(-30, 0, 0), ArmL=(-120, 0, -20), LegR=(-24, 0, -6), LegL=(18, 0, 6), Jaw=(20, 0, 0)), lean=(-10, 0), face=(60, -4, 0))
    W.wood(t, "oak", 51, grass="grass", top="grass")
    hour(t, "dawn", ex=1.02, sat=1.14)
    t.embers(30, (-1.8, 0.4, -0.6), (1.8, 3.2, 1.4), "light", (0.6, 1.0), (0.012, 0.035), 3.5)
    t.s.lamp((-1.4, 3.0, 2.6), "#fff0d8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.55, 0.3), 1.30), ((0.0, 1.28, 0.45), 1.28, (2,)), ("#0e2426", "#3c6c50", "#ffe8b0")


@scene
def WideShield(t):
    """The fire goes up one side of it. On the other they talk about supper."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 6.2), (0.0, 1.62, 0), 43, 0.05, 5.8
    for j in range(5):                                               # a wall of light, bent about them
        for i in range(11):
            a = math.radians(-58 + 11.6 * i + 5.8 * (j % 2))
            r = 2.35
            p = np.array((math.sin(a) * r, 0.36 + 0.62 * j, math.cos(a) * r - 2.05))
            if j == 4 and abs(i - 5) > 3:
                continue
            S.box(t.s, p, (0.46, 0.58, 0.05), "gold", F.turned(math.degrees(a)), i + j, 3, "glass", tex=S.pane(48, 48, 1 + (i + j) % 5, "light", 0.40, 0, 4.0, 0.0), through=0.62, glow=0.55, from_=0.55, to=1.0, cast=False)
    for n, x, z, yaw, f in (("Otto", 0.0, -1.35, 0, 0), ("Linnet", -1.15, -1.55, 16, 20), ("Quince", 1.15, -1.55, -16, -22)):
        t.hero(n, 2 if n == "Otto" else 1, (x, 0.0, z), yaw, "guard" if n == "Otto" else None, 300, size=1.04, face=(f, 0, 0), layer=2)
    for i in range(9):                                               # what breaks on it
        a = math.radians(-52 + 13 * i)
        p = np.array((math.sin(a) * 2.5, 0.35 + 0.16 * (i % 3), math.cos(a) * 2.5 - 2.0))
        t.card(S.fire(96, 128, 71 + i, 5), p + (0, 0.40, 0.05), 1.15 + 0.35 * (i % 2), 26 * math.sin(a), 6, 0.75, gives=0.35)
    for i in range(3):
        t.card(S.fire(96, 128, 81 + i, 6), (-0.75 + 0.75 * i, 1.35 + 0.35 * (i == 1), 0.42), 2.0 + 0.5 * (i == 1), 10 * (1 - i), 6, 0.75, gives=0.35)
    t.foe("Magma Toad", (0.15, -0.55, 2.75), 178, 1.45, {}, layer=7, metal=None)
    W.marsh(t, 41, floor="moss")
    hour(t, "dusk", ex=1.06, sat=1.14)
    t.embers(70, (-2.8, 0.4, -0.6), (2.8, 3.8, 1.8))
    t.s.lamp((0.0, 2.4, -0.6), "#ffe0a0", 9, 0.3, hard=False)
    t.s.lamp((0.0, 1.4, 1.6), "#ff8a34", 8, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.55, -0.6), 1.70), ((0.0, 1.55, 0.1), 1.85, (3, 2, 6)), ("#141034", "#4c3c74", "#ffd880")


@scene
def Tremor(t):
    """The ground goes through them like a wave."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.55, 2.15, 6.0), (0.1, 1.15, 0), 43, 0.05, 5.8
    d = np.array((0.80, 0, -0.60))
    k = 0.44
    rng = np.random.default_rng(4)
    for i in range(-11, 12):                                         # the meadow, block by block, with a wave under it
        for j in range(-13, 7):
            x, z = i * k, j * k
            far = x * d[0] + z * d[2]
            w = math.exp(-((far + 0.15) / 2.3) ** 2)
            y = 0.92 * w * math.cos((far + 0.15) * 2.05) + 0.06 * rng.random() - 0.10
            up = y > 0.35
            tn = toward(d) @ F.about("x", -34 * w * math.sin((far + 0.15) * 2.05)) @ F.about("z", rng.uniform(-4, 4) * w) @ F.turned(-math.degrees(math.atan2(d[0], d[2])))
            S.box(t.s, (x, y - 0.45, z), (k * 1.0, 0.80, k * 1.0), "soil" if rng.random() < 0.7 else "rock", tn, i + j, 1, edge=1.0)
            S.box(t.s, (x, y, z), (k * 1.02, 0.16, k * 1.02), "dry grass" if not up else "meadow", tn, i * 3 + j, 1, "ground")
    for n, x, z, y, yaw, lean in (("Goblin Scrapper", 0.05, 0.25, 2.10, -20, (-26, 16)), ("Trork Warrior", 1.55, 0.95, 1.75, -40, (-30, -12)), ("Skeleton Archer", -1.35, -0.95, 2.20, 20, (20, 40))):
        t.foe(n, (x, y, z), yaw, 1.7, THROWN, lean=lean, foot=False, face=(yaw, 0, 0))
    t.debris(60, (0.0, 0.9, 0.1), (0.2, 1, 0.1), (0.2, 2.2), 1.1, (0.04, 0.17), "soil", 4)
    for i in range(12):
        q = rng.uniform(-2.2, 2.2)
        t.card(S.puff(64, 470 + i, "sand", 0.42, 0.98, count=9), np.array((-d[2], 0, d[0])) * q + (rng.uniform(-0.4, 0.4), 0.95, rng.uniform(-0.3, 0.5)), rng.uniform(0.35, 0.7), 30 * i, 5, full=False, mat="cloth", cast=False)
    hour(t, "gold", ex=1.0, sat=1.14, sun=(0.7, 0.42, -0.6))
    l = S.Land(6)
    for i, (x, z, h) in enumerate(((-7, -10, 7), (-3, -12, 8), (2, -12, 7), (6, -10, 8), (9, -11, 7), (-10, -9, 8))):
        S.tree(l, x, z, 0, h, "bark", "autumn leaves", 1, 3, i)
    l.ground(-14, 15, -18, -6, lambda x, z: 0.3 * math.sin(x * 0.6), "soil", "dry grass")
    l.lay(t.s, 0)
    t.s.lamp((-2.0, 3.6, 3.4), "#ffe8c8", 14, 0.3)
    t.one, t.cell, t.hue = ((0.1, 1.55, 0.3), 1.45), ((0.05, 1.05, 0.3), 1.75, (1, 4, 5)), ("#24183c", "#8c6a48", "#ffe0a0")


@scene
def Upheaval(t):
    """He turns the floor over like a plate, and whoever stood in front now stands behind."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.2, 0.80, 6.2), (0.0, 1.75, 0), 43, 0.05, 6.0
    tn = F.about("z", 38)
    c = np.array((0.30, 1.35, -0.2))
    for i in range(6):                                               # a slab of the meadow, on its way over
        for k in range(3):
            p = np.array(((i - 2.5) * 0.66, 0, (k - 1) * 0.80))
            S.box(t.s, c + tn @ (p + (0, 0.30, 0)), (0.67, 0.22, 0.81), "meadow", tn, i + k, 2, "ground")
            S.box(t.s, c + tn @ (p + (0, 0.05, 0)), (0.67, 0.30, 0.81), "soil", tn, i + k, 2)
            h = t.rng.uniform(0.25, 0.62)
            S.box(t.s, c + tn @ (p + (0, -0.10 - h / 2, 0)), (0.62, h, 0.76), "rock", tn, i + k, 2, edge=1.2)
    S.tufts(t.s, [tuple(c + tn @ np.array((t.rng.uniform(-1.9, 1.9), 0.41, t.rng.uniform(-1.0, 1.1)))) for _ in range(26)], "grass", 0.42, "gold", 2, 5)
    for n, p, yaw, lean, h in (("Goblin Mace", (1.25, 1.55, 0.2), -30, (-24, -52), 1.75), ("Trork Warrior", (0.05, 1.45, 0.1), 20, (10, -34), 2.1), ("Goblin Thief", (1.95, 2.35, -0.2), 40, (30, -110), 1.6)):
        t.foe(n, c + tn @ np.array((p[0] - 0.4, 0, 0)) + (0, p[1], p[2]), yaw, h, THROWN, lean=lean, foot=False)
    t.hero("Otto", 3, (-2.05, 0.0, 0.55), 58, None, turns={"R-Arm": ("=", -110, 0, 6), "R-Forearm": ("=", -30, 0, 0), "L-Arm": ("=", -110, 0, -6), "L-Forearm": ("=", -30, 0, 0), "R-Thigh": (-40, 0, -8), "L-Thigh": (30, 0, 8), "R-Calf": (30, 0, 0)}, hold=[], lean=(14, 0), size=1.14, face=(46, -8, 0), cape=(40, 26, 12))
    t.debris(44, c + (-0.8, -0.9, 0.4), (0.0, 0.7, 0.5), (0.4, 2.2), 1.0, (0.05, 0.20), "soil", 4)
    for i in range(9):
        t.card(S.puff(64, 490 + i, "soil", 0.50, 1.0, count=9), (t.rng.uniform(-1.6, 1.8), t.rng.uniform(0.0, 0.5), t.rng.uniform(-1.2, 0.8)), t.rng.uniform(0.6, 1.0), 30 * i, 5, full=False, mat="cloth", cast=False)
    W.meadow(t, 63, hill=0.6)
    hour(t, "noon", ex=0.98, sat=1.14)
    t.s.lamp((-1.6, 3.0, 3.4), "#fff0dc", 9, 0.3)
    t.one, t.cell, t.hue = ((0.35, 1.70, 0.0), 1.60), ((0.30, 1.40, 0.0), 1.72, (2,)), ("#123048", "#5a94b4", "#ffffff")


@scene
def BrokenGround(t):
    """The floor does not hold where he hit it, and it does not mend."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.1, 2.55, 4.6), (0.0, 0.85, 0), 42, 0.05, 5.0
    c = np.array((0.0, 0.0, 0.25))
    rng = np.random.default_rng(12)
    for ring_, n in ((0.95, 9), (1.60, 13), (2.35, 17), (3.1, 21)):      # floes of the floor round a hole, each tipped its own way
        for i in range(n):
            a = i / n * 6.283 + ring_
            d = np.array((math.cos(a), 0, math.sin(a)))
            k = 6.283 * ring_ / n * 0.80
            S.box(t.s, c + d * ring_ + (0, -0.10 + 0.06 * rng.random(), 0), (k, 0.34, 0.52), "tile", toward(d) @ F.about("x", rng.uniform(-6, 22)) @ F.about("z", rng.uniform(-12, 12)), i, 1, "wet", edge=1.4)
    S.quad(t.s, c + (0, -0.32, 0), 9, 9, S.tile("lava", 3), (0, 1, 0.001), 0, 1, "light", full=True, glow=0.85, from_=0.10, to=0.9, tint=(0.35, 1.4, 2.2))
    t.foe("Trork Sentry", c + (0.05, -0.95, -0.05), 8, 2.45, dict(ArmR=(-40, 0, -104), ForeR=(-10, 0, 0), ArmL=(-40, 0, 104), ForeL=(-10, 0, 0), Jaw=(36, 0, 0)), lean=(-10, 8), foot=True, face=(4, -26, 8))
    t.debris(30, c + (0, 0.2, 0.2), (0, 1, 0.2), (0.4, 1.8), 0.9, (0.05, 0.18), "slate", 4)
    for i in range(8):
        a = i / 8 * 6.283
        t.trail(c + (math.cos(a) * 0.8, 0.9 + 0.2 * (i % 3), math.sin(a) * 0.7), (0, 1, 0), 1.1, 0.26, "storm", 5 + i, 4, 0.6, 0, 1, w=96, h=32, gives=0.0)
    W.temple(t, 101, "slate", "tile")
    hour(t, "aurora", ex=1.10, sat=1.12)
    t.embers(30, (-1.8, 0.2, -1.4), (1.8, 2.6, 1.6), "storm", (0.6, 1.0), (0.012, 0.04), 3.5)
    t.s.lamp(c + (0, 0.35, 0.2), "#4fd8f0", 11, 0.5, hard=False)
    t.s.lamp((-1.4, 3.8, 2.4), "#ffe0c8", 13, 0.3)
    t.one, t.cell, t.hue = ((0.0, 0.75, 0.2), 1.25), ((0.0, 0.62, 0.25), 1.35, (4, 1, 5)), ("#081c28", "#1c5a6c", "#a0f0ff")


@scene
def UnbrokenLine(t):
    """The number stands on the wall. Whoever throws less may as well go home."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.75, 1.05, 5.8), (0.0, 1.62, 0), 41, 0.05, 5.0
    way = np.array((0.94, 0, 0.34))
    for i in range(7):                                               # a wall of light that runs across, pale stones along its foot
        p = way * (i - 3) * 0.98
        S.box(t.s, p + (0, 1.05, 0), (0.96, 1.9, 0.10), "ice", toward(np.array((-way[2], 0, way[0]))), i, 3, "glass", tex=S.pane(64, 128, 3 + i % 4, "mana", 0.42, 0, 3.0, 0.0), through=0.55, glow=0.6, from_=0.5, to=1.0, cast=False)
        S.box(t.s, p + (0, 0.10, 0), (0.92, 0.26, 0.34), "marble", toward(np.array((-way[2], 0, way[0]))), i, 1, edge=1.2)
        S.box(t.s, p + (0, 2.04, 0), (0.98, 0.10, 0.18), "gold", toward(np.array((-way[2], 0, way[0]))), i, 3, "gold", edge=1.2)
    S.d20(t.s, (0.0, 2.42, 0.12), 0.80, F.turned(-14) @ F.about("x", -2) @ F.about("z", 6), 17, "blue", "light", 0.92, "stone", 2, edge=1.2, glow=0.0)
    for i, (x, y) in enumerate(((-1.35, 1.35), (1.15, 1.05), (0.35, 0.72), (2.0, 1.75))):        # what comes stays outside
        q = way * x + (0, y, 0.10)
        d = np.array((0.15, -0.10, -1.0))
        t.model("Cast_Arrow_Bone", "Fly", 150, q + (0, 0, 0.10), toward(d), 0.95, 5, middle=(0, 0, 10))
        t.card(S.ring(96, 5 + i, "storm", 0.80, 0.10, 0, 9, 0.0), q + (0, 0, 0.02), 0.95, 0, 6, 1.0, face=np.array((-way[2], 0, way[0])), gives=0.3)
        t.card(S.burst(64, 5 + i, "storm", 9, 0.2, 0.06), q + (0, 0, 0.12), 0.55, 20 * i, 6, 1.4, gives=0.3)
    for n, x, z in (("Otto", -0.55, -1.35), ("Kit", 0.85, -1.05), ("Cobb", -1.75, -1.75)):
        t.hero(n, 1, (x, 0.0, z), 6, None, size=1.0, face=(4, 2, 0), layer=3)
    W.cliff(t, 34, "snow")
    hour(t, "aurora", ex=1.10, sat=1.12)
    t.stars = 0.5
    t.s.lamp((0.0, 2.0, 1.3), "#7fc0ff", 9, 0.4, hard=False)
    t.s.lamp((-1.6, 3.4, 3.0), "#ffe4cc", 11, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.95, 0.1), 1.35), ((0.0, 2.05, 0.1), 1.25, (2, 3)), ("#081238", "#2450a4", "#c8e8ff")


@scene
def AnswerinKind(t):
    """What they send him he sends back, and it is faster on the way home."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.15, 5.8), (0.0, 1.60, 0), 41, 0.05, 5.2
    t.hero("Nell", 3, (-1.25, 0.0, 0.15), 66, None, turns={"L-Arm": ("=", -88, 0, -6), "L-Forearm": ("=", -14, 0, 0), "R-Arm": (30, 0, -26), "R-Thigh": (24, 0, -6), "L-Thigh": (-34, 0, 8), "L-Calf": (22, 0, 0)}, left=(0, -4, 0), lean=(10, 0), size=1.20, face=(52, 2, 0), cape=(40, 26, 12))
    q = np.array((-0.10, 1.85, 0.45))
    t.foe("Skeleton Archer", (1.85, 0.0, -0.75), -58, 2.25, dict(STRUCK, ArmR=(-40, 0, -96), ArmL=(-60, 0, 90)), lean=(-24, 0), face=(-46, -12, 0))
    a = np.array((2.4, 2.75, 1.25))
    d = q - a                       # it comes, red; it goes, gold
    t.model("Cast_Arrow_Void", "Fly", 150, a + d * 0.42, toward(d), 1.05, 5, middle="mid")
    t.trail(a + d * 0.34, d, 1.8, 0.30, "violet", 5, 4, 1.0, 6, 2)
    b = np.array((1.75, 1.40, -0.35))
    e = b - q
    t.model("Cast_Arrow_Light", "Fly", 150, q + e * 0.66, toward(e), 1.35, 5, "light", middle="mid", glow=0.9, from_=0.2, to=0.9)
    t.trail(q + e * 0.62, e, 1.6, 0.62, "light", 9, 6, 1.2, 6, 3)
    t.card(S.burst(160, 5, "light", 15, 0.18, 0.05), q, 2.0, 8, 6, 1.2, gives=0.6)
    for i in range(3):
        t.card(S.ring(128, 5 + i, "light", 0.84, 0.09, 0, 10, 0.2), q + (0.05 + 0.10 * i, 0, 0), 1.4 + 0.7 * i, 0, 6, 0.9 - 0.2 * i, face=(1.0, 0.0, 0.55), gives=0.2)
    W.graves(t, 57)
    hour(t, "violet", ex=1.08, sat=1.12)
    t.s.lamp(q + (0.2, 0.3, 1.1), "#ffe0a0", 11, 0.3, hard=False)
    t.s.lamp((-1.8, 3.0, 2.6), "#d8dcff", 9, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.80, 0.3), 1.30), ((0.35, 1.80, 0.4), 1.30, (5, 6, 2)), ("#160a30", "#4a2c7c", "#ffe0a0")


@scene
def ThroughMe(t):
    """Everything they have, and all of it at him."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.4), (0.0, 1.62, 0), 42, 0.05, 5.2
    t.hero("Otto", 3, (0.0, 0.0, -0.10), 0, None, turns={"L-Arm": ("=", -30, 0, 62), "L-Forearm": ("=", -30, 0, 0), "R-Arm": ("=", -30, 0, -62), "R-Forearm": ("=", -30, 0, 0), "R-Thigh": (-8, 0, -16), "L-Thigh": (4, 0, 16), "Chest": (-8, 0, 0)}, right=(30, 0, -30), left=(0, 40, 0), size=1.18, face=(0, 2, 0), cape=(50, 32, 14))
    c = np.array((0.0, 1.55, 0.15))
    for i in range(15):                                              # points, from every side
        a = i / 15 * 6.283 + 0.21
        r = 1.95 + 0.22 * (i % 3)
        d = np.array((math.cos(a), math.sin(a) * 0.88, 0.34 if math.sin(a) < -0.2 else -0.10))
        p = c + d * r
        n = ("Cast_Spear", "Cast_Arrow_Bone", "Cast_Arrow_Long")[i % 3]
        t.model(n, "Fly", 150, p, toward(-d), 1.15, 5, middle=(0, 0, 0))
        t.trail(p + d * 0.2, -d, 1.5, 0.20, "blood", 5 + i, 3, 0.9, 6, 1, w=128, h=20, gives=0.0)
    t.card(S.ring(224, 5, "blood", 0.88, 0.05, 30, 11, 0.0), c + (0, 0, -0.9), 3.7, 0, 0, 0.9, gives=0.2)
    t.card(S.ring(224, 7, "blood", 0.88, 0.04, 0, 11, 0.3), c + (0, 0, -1.0), 4.8, 0, 0, 0.6, gives=0.2)
    W.keep(t, 73, "basalt", banners="dark cloth", gate=False)
    hour(t, "ember", ex=1.06, sat=1.10)
    t.s.lamp((0.0, 2.4, 2.2), "#ffe0c4", 11, 0.3)
    t.s.lamp((0.0, 1.8, -1.3), "#ff4a40", 14, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.75, 0.1), 1.25), ((0.0, 1.70, 0.1), 1.30, (2, 5, 0)), ("#1c0610", "#6c141e", "#ff8a70")


@scene
def Fortress(t):
    """First he is a man, then a wall, then a town."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 0.62, 6.0), (0.0, 1.72, 0), 43, 0.05, 5.6
    def turret(x, z, h, r, sd, flag=None):
        n = int(h / 0.42)
        for j in range(n):
            S.box(t.s, (x, 0.21 + 0.42 * j, z), (r * 2, 0.42, r * 2), "brick" if (j + sd) % 4 else "warm brick", F.turned(0), sd + j, 2, "stone", edge=1.0)
        y = 0.42 * n
        S.box(t.s, (x, y + 0.08, z), (r * 2.3, 0.18, r * 2.3), "slate", None, sd, 2, edge=1.2)
        for i in range(4):
            for q in (-1, 0, 1):
                d = F.turned(90 * i) @ np.array((q * r * 0.92, 0, r * 1.02))
                S.box(t.s, (x + d[0], y + 0.32, z + d[2]), (r * 0.46, 0.34, r * 0.46), "brick", F.turned(90 * i), sd + i, 2, "stone", edge=1.2)
        S.box(t.s, (x, y * 0.62, z + r * 1.005), (r * 0.42, 0.42, 0.03), "gold", None, sd, 2, "light", tex=S.pane(24, 32, 3, "light", 0.7, 0, 1.0, 0.0), glow=2.4, from_=0.2, to=1.0)
        if flag:
            S.box(t.s, (x, y + 0.95, z), (0.06, 1.3, 0.06), "planks", None, 1, 2)
            for k in range(5):
                S.box(t.s, (x + 0.14 + 0.18 * k, y + 1.32 + 0.05 * math.sin(k * 1.4), z), (0.19, 0.46 - 0.03 * k, 0.03), flag, F.turned(16 * math.sin(k * 1.6)), 1, 2, "cloth")
    turret(-1.30, -0.35, 2.55, 0.46, 3)
    turret(1.32, -0.35, 2.10, 0.46, 7)
    turret(0.05, -1.25, 3.35, 0.60, 11, "blue cloth")
    for i in range(5):                                               # the wall between them, its gate behind his back
        for j in range(4):
            if abs(i - 2) < 1 and j < 3:
                continue
            S.box(t.s, (-0.88 + 0.44 * i, 0.21 + 0.42 * j, -0.45), (0.44, 0.42, 0.5), "brick" if (i + j) % 3 else "warm brick", None, i + j, 2, "stone", edge=1.0)
        S.box(t.s, (-0.88 + 0.44 * i, 1.84, -0.45), (0.26, 0.28, 0.46), "brick", None, i, 2, "stone", edge=1.2)
    t.hero("Otto", 2, (0.0, 0.0, 0.62), 4, "guard", 300, size=0.92, face=(2, 2, 0), cape=(24, 16, 8))
    for n, x, z, yaw in (("Goblin Scrapper", -2.05, 1.55, 130), ("Goblin Mace", 2.15, 1.45, 214), ("Goblin Thief", 1.15, 2.15, 196)):
        t.foe(n, (x, -0.10, z), yaw, 1.05, dict(ArmR=(-150, 0, 20), ForeR=(-30, 0, 0), ArmL=(-120, 0, -20), LegR=(-24, 0, -6), LegL=(18, 0, 6)), lean=(-8, 0), layer=4)
    for i in range(9):
        t.card(S.puff(64, 510 + i, "warm", 0.45, 1.0, count=9), (t.rng.uniform(-2.2, 2.2), t.rng.uniform(0.0, 0.3), t.rng.uniform(-0.6, 0.6)), t.rng.uniform(0.5, 0.9), 30 * i, 5, full=False, mat="cloth", cast=False)
    W.meadow(t, 71, hill=1.0)
    hour(t, "dawn", ex=1.02, sat=1.14, glow=((-0.35, 0.10, -1), "#ffd080", 7, 1.6))
    t.s.lamp((-1.8, 3.2, 3.2), "#fff0d8", 12, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.90, -0.4), 1.75), ((0.15, 1.95, -0.6), 1.95, (2,)), ("#22304c", "#b0785c", "#ffe8b0")


@scene
def FallingWall(t):
    """They had wondered what would happen to the wall afterwards."""
    t.eye, t.look, t.fov, t.open_, t.focus = (1.9, 0.62, 5.6), (-0.1, 1.85, 0), 45, 0.05, 5.6
    tn = F.turned(62) @ F.about("x", 40)                             # seen from the side: it leans over them, its head coming to pieces
    c = np.array((-1.05, 1.72, -0.55))
    for j in range(8):
        for i in range(8):
            x, y = (i - 3.5) * 0.62 + 0.31 * (j % 2), (j - 3.5) * 0.44
            loose = max(0.0, (j - 4.4) * 0.07)
            p = np.array((x + t.rng.normal(0, loose), y + t.rng.normal(0, loose), t.rng.uniform(-0.03, 0.05) + t.rng.random() * loose * 3))
            S.box(t.s, c + tn @ p, (0.60, 0.42, 0.62), ("warm brick", "sandstone", "warm brick", "mossy brick")[(i * 3 + j * 5) % 4], tn @ F.about("z", t.rng.normal(0, 50 * loose)), i + 8 * j, 2, "stone", edge=1.25)
    for i in range(18):
        k = t.rng.uniform(0.16, 0.42)
        S.box(t.s, c + tn @ np.array((t.rng.uniform(-2.0, 2.0), 1.9 + t.rng.uniform(0.0, 0.6), 0.2 + 1.2 * t.rng.random())), (k * 1.4, k, k), "warm brick", F.turned(i * 40) @ F.about("x", i * 31), i, 5, "stone", edge=1.3)
    for n, x, z, yaw, h in (("Goblin Scrapper", 0.85, 1.15, 62, 1.35), ("Trork Warrior", 1.05, -0.15, 74, 1.75), ("Goblin Food Bearer", 2.10, 0.75, 50, 1.45)):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=(-158, 0, 26), ForeR=(-20, 0, 0), ArmL=(-158, 0, -26), ForeL=(-20, 0, 0), LegR=(-46, 0, -6), LegL=(30, 0, 6), ShinL=(30, 0, 0), Jaw=(34, 0, 0)), lean=(8, 0), face=(yaw * 0.5 - 30, -26, 0), layer=4)
    for i in range(12):
        t.card(S.puff(64, 530 + i, "warm", 0.45, 1.0, count=9), (t.rng.uniform(-3.2, -0.2), t.rng.uniform(0.0, 0.9), t.rng.uniform(-1.6, 1.0)), t.rng.uniform(0.7, 1.2), 30 * i, 5, full=False, mat="cloth", cast=False)
    W.meadow(t, 91, hill=0.7)
    hour(t, "noon", ex=1.0, sat=1.12, sun=(0.35, 0.8, 0.35))
    t.s.lamp((2.6, 2.6, 2.4), "#ffecd0", 9, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.95, 0.1), 1.55), ((-0.35, 2.05, -0.1), 1.70, (2, 5, 4)), ("#143050", "#5a8cb0", "#ffffff")


@scene
def Giant(t):
    """She has always wanted to know what it is like up there."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.75, 0.40, 6.4), (0.0, 1.92, 0), 46, 0.04, 7.0
    t.hero("Nell", 3, (-0.35, -0.05, -2.2), 14, None, turns={"R-Arm": ("=", -40, 0, -40), "R-Forearm": ("=", -50, 0, 0), "L-Arm": ("=", -40, 0, 24), "L-Forearm": ("=", -56, 0, 0), "R-Thigh": ("=", -58, 0, -8), "R-Calf": ("=", 52, 0, 0), "L-Thigh": (8, 0, 8)}, right=(20, 0, -20), left=(0, 16, 0), lean=(4, 0), size=2.55, face=(10, 14, 0), cape=(36, 24, 12))
    for i, (n, x, z, yaw, h) in enumerate((("Goblin Scrapper", -1.55, 1.75, -26, 0.70), ("Goblin Thief", 1.55, 1.45, 30, 0.72), ("Trork Warrior", 0.35, 2.05, 6, 0.86), ("Goblin Mace", 2.35, 0.55, 46, 0.75))):
        t.foe(n, (x, 0.03, z), yaw, h, dict(ArmR=(-160, 0, 24), ForeR=(-20, 0, 0), ArmL=(-160, 0, -24), ForeL=(-20, 0, 0), LegR=(-60, 0, -4), ShinR=(50, 0, 0), LegL=(36, 0, 4), ShinL=(40, 0, 0), Jaw=(34, 0, 0)), lean=(14, 0), face=(yaw * 0.4, -6, 0))
    l = S.Land(8)                                                    # woods that reach to her knee
    for i, (x, z, h) in enumerate(((-4.6, -4, 4), (-3.4, -6, 5), (3.6, -4.4, 4), (4.8, -5.5, 5), (2.6, -7, 5), (-6.2, -3, 4), (6.4, -3.2, 4))):
        S.tree(l, int(round(x)), int(round(z)), 0, h, "bark", "leaves", 1, 2, i)
    l.lay(t.s, 0)
    for i in range(9):                                               # clouds at her shoulder
        t.card(S.puff(64, 550 + i, "snow", 0.42, 1.0, count=9), ((-3.4, -2.6, 2.2, 3.0, 1.7, -3.9, 3.7, -1.9, 0.9)[i], (3.2, 3.6, 3.4, 2.9, 3.9, 2.7, 3.7, 4.2, 4.4)[i], -3.4 - 0.2 * (i % 3)), 1.1 + 0.3 * (i % 3), 20 * i, 0, full=False, mat="cloth", cast=False, leak=0.4)
    t.debris(20, (0.45, 0.1, -0.7), (0, 0.8, 0.4), (0.3, 1.2), 0.9, (0.05, 0.15), "soil", 4)
    W.meadow(t, 81, hill=0.7)
    hour(t, "noon", ex=0.98, sat=1.14)
    t.s.lamp((-2.6, 5.0, 3.0), "#fff0dc", 26, 0.4)
    t.one, t.cell, t.hue = ((-0.25, 2.55, -1.9), 2.05), ((-0.20, 2.20, -2.0), 2.95, (2, 4)), ("#143456", "#5c9cc8", "#ffffff")


@scene
def RingingBlow(t):
    """There was a goblin in the bell. There still is."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.95, 5.4), (0.0, 1.62, 0), 41, 0.05, 5.0
    c = np.array((0.42, 1.62, 0.10))
    tn = F.about("z", -9)
    for y, w, h in ((1.02, 0.44, 0.14), (0.90, 0.72, 0.16), (0.76, 0.92, 0.18), (0.56, 1.02, 0.26), (0.28, 1.08, 0.34), (0.22, 1.16, 0.09), (-0.06, 1.12, 0.36), (-0.34, 1.20, 0.24), (-0.52, 1.32, 0.16), (-0.66, 1.48, 0.14), (-0.80, 1.72, 0.16)):       # a bell of brass, twelve-sided
        for q in range(3):
            S.box(t.s, c + tn @ np.array((0, y, 0)), (w * 0.94, h, w * 0.94), "brass", tn @ F.turned(30 * q), int(y * 10) + q, 2, "gold", edge=0.9)
    S.box(t.s, c + tn @ np.array((0, 1.16, 0)), (0.16, 0.26, 0.30), "iron", tn, 1, 2, "steel", edge=1.2)
    t.foe("Goblin Food Bearer", (0.36, 0.0, 0.10), 6, 1.7, dict(LegR=(-6, 0, -12), LegL=(6, 0, 12), ArmR=(-20, 0, 10), ArmL=(-20, 0, -10)), hide=())
    t.hero("Otto", 2, (-1.62, 0.0, 0.0), 70, None, turns={"L-Arm": ("=", -88, 0, -6), "L-Forearm": ("=", -6, 0, 0), "R-Arm": (30, 0, -20), "R-Thigh": (28, 0, -6), "L-Thigh": (-36, 0, 8), "L-Calf": (24, 0, 0)}, hold=[("shield", "left")], left=(0, -4, 0), lean=(14, 0), size=1.18, face=(52, 2, 0), cape=(46, 30, 12))
    for i in range(4):                                               # and it can be heard
        t.card(S.ring(224, 5 + i, "light", 0.90, 0.055 - 0.008 * i, 0, 11, 0.12 + 0.06 * i), c + (0, -0.1, -0.7 - 0.12 * i), 2.7 + 0.85 * i, 0, 0, 1.0 - 0.2 * i, gives=0.2)
    t.foe("Goblin Thief", (2.25, 0.0, -0.75), -30, 1.75, dict(ArmR=(-130, 0, 10), ForeR=(-96, 0, 0), ArmL=(-130, 0, -10), ForeL=(-96, 0, 0), LegR=(-10, 0, -8), LegL=(8, 0, 8), Jaw=(30, 0, 0)), lean=(-8, -8), face=(-20, -4, 10))
    t.card(S.burst(112, 5, "light", 11, 0.18, 0.06), c + (-0.86, 0.0, 0.45), 1.2, 12, 6, 1.3, gives=0.5)
    W.wood(t, "autumn", 61)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-1.0, 3.0, 2.8), "#ffe8c8", 13, 0.3)
    t.s.lamp(c + (0.4, 0.2, 1.8), "#ffc860", 4, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.35, 1.55, 0.0), 1.35), ((0.42, 1.55, 0.1), 1.35, (2, 0)), ("#140e34", "#54407c", "#ffd878")


@scene
def LoudVoice(t):
    """She only has to say it once. She says it twice."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 1.35, 4.9), (0.0, 1.62, 0), 42, 0.05, 3.9
    a, b = np.array((-0.62, 1.58, 0.15)), np.array((0.78, 1.86, 1.55))
    d = b - a
    n = 9
    for i in range(n):                                               # a speaking horn of red tin
        k = i / (n - 1)
        w = 0.20 + 0.86 * k ** 1.5
        for q in range(2):
            S.box(t.s, a + d * k, (w, w, np.linalg.norm(d) / n * 1.15), "brass" if i in (0, n - 1, 4) else "red tin", toward(d) @ F.about("z", 45 * q), i, 2, "gold" if i in (0, n - 1, 4) else "steel", edge=1.0)
    S.box(t.s, a + d * 1.045, (0.86, 0.86, 0.03), "ebony", toward(d), 1, 2, tint=(0.25, 0.12, 0.12))
    t.hero("Nell", 1, (-0.98, 0.0, -0.45), 34, None, turns={"R-Arm": ("=", -112, 0, 16), "R-Forearm": ("=", -36, 0, 0), "L-Arm": ("=", -104, 0, -12), "L-Forearm": ("=", -20, 0, 0)}, hold=[], size=1.24, face=(30, -4, 0), cape=(30, 20, 10))
    e = d / np.linalg.norm(d)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "lava", 0.86, 0.08 - 0.015 * i, 0, 11, 0.10 + 0.05 * i), b + e * (0.12 + 0.20 * i), 1.25 + 0.42 * i, 0, 6, 1.0 - 0.16 * i, face=e, gives=0.25)
    for i in range(26):                                              # it takes the leaves along
        p = b + e * t.rng.uniform(-1.4, 1.2) + t.rng.normal(0, 0.75, 3)
        S.quad(t.s, p, 0.15, 0.15, S.clover(32, i % 5, "autumn", 3), t.rng.normal(0, 1, 3), i * 40, 5, "leaf", full=False)
    W.cliff(t, 44)
    hour(t, "noon", ex=1.0, sat=1.14)
    t.s.lamp((-0.6, 3.2, 3.2), "#fff0dc", 11, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.72, 0.8), 1.15), ((0.20, 1.72, 0.9), 1.12, (2, 6)), ("#12304c", "#4c94b8", "#ffffff")


@scene
def SpikedShield(t):
    """He struck it once. He is not going to strike it twice."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.65, 1.15, 5.0), (0.0, 1.55, 0), 41, 0.05, 4.4
    c, tn = np.array((-0.45, 1.52, 0.35)), F.turned(26) @ F.about("x", -4)
    for q in range(4):                                               # a round of iron and red leather, full of points
        S.box(t.s, c, (1.86, 0.80, 0.16), "red cloth", tn @ F.about("z", 45 * q), q, 2, "cloth", edge=0.8)
        S.box(t.s, c + tn @ np.array((0, 0, -0.02)), (2.06, 0.88, 0.12), "iron", tn @ F.about("z", 45 * q), q, 2, "steel", edge=1.3)
        S.box(t.s, c + tn @ np.array((0, 0, 0.09)), (1.70, 0.09, 0.05), "iron", tn @ F.about("z", 45 * q), q, 2, "steel", edge=1.3)
    def spike(p, k):
        for i in range(5):
            w = 0.24 * (1 - i / 5.2) * k
            S.box(t.s, c + tn @ (np.asarray(p, float) + (0, 0, 0.12 + (0.11 * i + 0.05) * k)), (w, w, 0.12 * k), "tin", tn @ F.about("z", 45), i, 2, "steel", edge=1.4)
    spike((0, 0, 0.06), 2.3)
    for i in range(8):
        a = i / 8 * 6.283 + 0.39
        spike((math.cos(a) * 0.66, math.sin(a) * 0.66, 0.0), 1.45)
    t.hero("Otto", 1, (-0.85, 0.0, -0.55), 30, None, turns={"L-Arm": ("=", -80, 0, -10), "L-Forearm": ("=", -16, 0, 0)}, hold=[], size=1.16, face=(28, 2, 0), layer=3)
    t.foe("Trork Warrior", (1.45, 0.0, -0.30), -44, 2.35, dict(ArmR=(-110, 0, 14), ForeR=(-70, 0, 0), ArmL=(-104, 0, -14), ForeL=(-80, 0, 0), LegR=(-60, 0, -8), ShinR=(60, 0, 0), LegL=(0, 0, 6), Jaw=(40, 0, 0)), lean=(-14, 0), face=(-20, -20, 8))
    for i in range(7):
        a = math.radians(20 + 24 * i)
        p = np.array((1.05, 2.05, 0.35))
        d = np.array((math.cos(a), math.sin(a), 0.2))
        t.trail(p + d * 0.95, d, 0.55, 0.10, "blood" if i % 2 else "light", 5 + i, 2, 1.4, 6, 1, w=96, h=16, gives=0.0)
    W.canyon(t, 93)
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((0.9, 2.8, 2.6), "#ffe8d0", 12, 0.3)
    t.s.lamp((-1.8, 2.2, 1.9), "#a8c0ff", 7, 0.3)
    t.one, t.cell, t.hue = ((-0.15, 1.62, 0.3), 1.20), ((-0.42, 1.52, 0.45), 1.12, (2,)), ("#1c0e2c", "#6c3a48", "#ffd0a0")


@scene
def LooseStones(t):
    """Three good stones that go wherever he goes."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.75, 5.6), (0.0, 1.62, 0), 42, 0.05, 5.2
    t.hero("Otto", 2, (0.0, 0.0, 0.0), 6, None, turns={"R-Arm": (-10, 0, -10)}, size=1.12, face=(4, 4, 0), cape=(20, 14, 8))
    n = 54
    for i in range(n):                                               # the way they take
        a = i / n * 6.283
        t.spark((1.72 * math.cos(a), 1.62 - 0.95 * math.sin(a), 1.20 * math.sin(a)), 0.055 + 0.03 * (math.sin(a * 3 + 1.2) > 0.3), "light", 0.72, 2.4, 6, turn=F.turned(-math.degrees(a)))
    for i, (a, k) in enumerate(((0.62, 0.36), (2.72, 0.38), (4.85, 0.36))):
        p = np.array((1.72 * math.cos(a), 1.62 - 0.95 * math.sin(a), 1.20 * math.sin(a)))
        for j, (x, y, z, q) in enumerate(((0, 0, 0, 1.0), (0.42, 0.22, 0.1, 0.62), (-0.40, -0.16, 0.12, 0.66), (0.05, 0.42, -0.1, 0.60))):
            S.box(t.s, p + np.array((x, y, z)) * k * 1.3, (k * 1.5 * q, k * 1.35 * q, k * 1.5 * q), "boulder" if j != 3 else "moss", F.turned(40 * i + 31 * j) @ F.about("x", 20 * j + 14) @ F.about("z", 13 * j), i + j, 5, "stone" if j != 3 else "ground", edge=1.35)
        d = np.array((math.sin(a), 0.0, -math.cos(a)))               # and what each leaves behind it
        t.trail(p - d * 0.2, d, 1.1, 0.44, "sand", 5 + i, 5, 0.8, 6, 2, gives=0.2)
    t.foe("Goblin Scrapper", (2.25, 0.0, -1.55), -36, 1.8, dict(ArmR=(-60, 0, 40), ForeR=(-60, 0, 0), ArmL=(-20, 0, 10), LegR=(-10, 0, -6), LegL=(8, 0, 6), Jaw=(20, 0, 0)), face=(-30, -6, 0))
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.86, 0.045, 0, 11, 0.3), (0, 0.05 + 0.01 * i, 0), 2.3 + 0.9 * i, 0, 1, 0.8 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    W.lake(t, 53, "sand", False)
    hour(t, "dawn", ex=1.04, sat=1.12)
    t.s.lamp((-1.4, 3.0, 2.8), "#fff0d8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.2), 1.45), ((0.0, 1.50, 0.2), 1.85, (5, 6)), ("#1c2444", "#6a5c74", "#ffe0a8")


@scene
def CloseRanks(t):
    """From above there is nothing of them to be seen but shields."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 5.2, 2.7), (0.0, 0.85, 0.0), 40, 0.05, 4.7
    S.tower(t.s, (0.0, 1.52, 0.0), F.about("x", -90) @ F.about("z", 12), 0.86, "blue cloth", "gold", "diamond", 2, glow=True)
    for i in range(6):                                               # one overhead, six round it, each over the edge of the next
        a = math.radians(60 * i + 30)
        d = np.array((math.cos(a), 0, -math.sin(a)))
        S.tower(t.s, d * 1.12 + (0, 1.02 + 0.03 * (i % 2), 0), toward(d) @ F.about("x", -46) @ F.about("z", 5), 0.98, "blue cloth" if i % 2 else "iron", "gold", "boss", 2, i)
    for i, (n, x, z, yaw) in enumerate((("Goblin Scrapper", -2.2, -0.9, 60), ("Goblin Mace", 2.25, -0.5, -70), ("Goblin Thief", 0.4, -2.35, 0), ("Trork Warrior", -1.35, 1.75, 150), ("Goblin Miner", 1.6, 1.7, 214))):
        t.foe(n, (x, 0.0, z), yaw, 1.25, dict(ArmR=(-150, 0, 24), ForeR=(-30, 0, 0), ArmL=(-100, 0, -20), LegR=(-30, 0, -6), LegL=(20, 0, 6)), lean=(-4, 0), face=(yaw * 0.6, -50, 0), layer=4)
    for i in range(3):
        t.card(S.ring(192, 5 + i, "light", 0.86, 0.045, 0, 11, 0.3), (0, 0.05 + 0.01 * i, 0), 3.3 + 0.8 * i, 0, 1, 0.8 - 0.2 * i, face=(0, 1, 0.001), gives=0.3)
    W.snowfield(t, 83)
    hour(t, "dusk", ex=1.02, sat=1.12)
    t.s.lamp((-1.6, 4.6, 1.8), "#ffe8d0", 17, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.10, 0.0), 1.70), ((0.0, 1.10, 0.0), 1.62, (2,)), ("#101840", "#4c5ca0", "#ffe0b0")


@scene
def Goad(t):
    """You. Yes, you."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.30, 5.0), (0.0, 1.55, 0), 42, 0.05, 3.1
    q, d = np.array((0.30, 1.32, 1.30)), np.array((-0.80, 0.0, 0.62))
    S.hand(t.s, q, toward(d) @ F.about("z", 14), 0.86, "fair", "blue cloth", True, None, 2, long_=1.2, glove="blue cloth", plate="gold", point=True, left=True)
    t.hero("Nell", 2, (1.12, 0.0, -0.75), -24, None, turns={"R-Arm": (-20, 0, 0), "L-Arm": (-10, 0, 20)}, hold=[], size=1.18, face=(-22, 0, -6), layer=3, cape=(20, 14, 8))
    for i in range(3):
        t.card(S.ring(160, 5 + i, "lava", 0.86, 0.08 - 0.015 * i, 0, 11, 0.12), q + d * (1.30 - 0.12 * i) + (0, 0.14, 0), 0.85 + 0.50 * i, 0, 6, 1.1 - 0.25 * i, face=(-0.8, 0, 0.9), gives=0.2)
    for n, x, z, yaw in (("Goblin Scrapper", -1.75, -0.8, 46), ("Goblin Mace", -2.7, -1.9, 44)):
        t.foe(n, (x, 0.0, z), yaw, 1.85, dict(ArmR=(-40, 0, -30), ForeR=(-60, 0, 0), ArmL=(-40, 0, 30), ForeL=(-60, 0, 0), Jaw=(24, 0, 0)), face=(yaw, -4, 0))
    W.keep(t, 83, "warm brick")
    hour(t, "dusk", ex=1.05, sat=1.12)
    t.s.lamp((-1.4, 3.0, 3.6), "#ffecd4", 13, 0.3)
    t.one, t.cell, t.hue = ((0.10, 1.62, 1.4), 1.05), ((0.02, 1.52, 1.6), 0.98, (2, 6)), ("#200c20", "#7c3440", "#ffd0a0")


@scene
def Watchman(t):
    """The others sleep. He does not, and neither does his shield."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 5.4), (0.0, 1.62, 0), 41, 0.05, 4.8
    c = np.array((0.38, 1.35, 0.55))
    tn = F.turned(-8) @ F.about("x", -5)
    S.tower(t.s, c, tn, 1.24, "dark cloth", "iron", None, 2)
    # an eye on it that is open: a lid of gold over it, one under it, a ring of blue, and dark in the middle
    for i in range(13):
        a = math.radians(-60 + 10 * i)
        for s_ in (-1, 1):
            p = np.array((math.sin(a) * 0.62, s_ * (math.cos(a) * 0.62 - 0.27), 0.13))
            S.box(t.s, c + tn @ (p * 1.12), (0.16, 0.09, 0.10), "brass", tn @ F.about("z", -math.degrees(a) * s_), i, 2, "gold", edge=1.0)
    for i in range(12):
        a = math.radians(30 * i)
        for r, k_, g in ((0.225, 0.13, 1.5), (0.125, 0.10, 0.8)):
            S.box(t.s, c + tn @ np.array((math.cos(a) * r, math.sin(a) * r, 0.17)), (k_, k_ * 0.95, 0.05), "blue crystal", tn @ F.about("z", 30 * i), i, 2, "light", glow=g, from_=0.0, to=0.8, edge=0.0)
    S.box(t.s, c + tn @ np.array((0, 0, 0.185)), (0.10, 0.26, 0.06), "ebony", tn, 1, 2, tint=(0.2, 0.2, 0.4))
    for i in range(9):
        a = math.radians(-40 + 10 * i + 90)
        d = tn @ np.array((math.cos(a), math.sin(a), 0.0))
        S.strip(t.s, c + d * 0.62 + (0, 0, 0.2), c + d * (0.95 + 0.12 * (i % 2)) + (0, 0, 0.2), 0.10, S.comet(96, 16, 3 + i, "storm", 2), t.eye, 6, glow=1.2, from_=0.05, to=0.7, gives=0.0)
    t.hero("Otto", 1, (-0.62, 0.0, -0.05), 14, None, turns={"L-Arm": ("=", -46, 0, 20), "L-Forearm": ("=", -30, 0, 0)}, hold=[("sword", "right")], size=1.16, face=(10, 0, 0), cape=(12, 8, 6))
    for x, z, sd in ((-2.15, -1.2, 3), (2.15, -1.35, 7)):            # two who sleep under their blankets
        S.box(t.s, (x, 0.22, z), (1.75, 0.34, 0.72), "blue cloth" if sd == 3 else "red cloth", F.turned(14 if sd == 3 else -14), sd, 0, edge=0.8)
        S.box(t.s, (x - 0.95 * (1 if sd == 3 else -1), 0.24, z), (0.42, 0.40, 0.44), "white cloth", F.turned(14), sd, 0)
    W.camp(t, 23, at=(-0.3, 0, -2.6))
    hour(t, "night", ex=1.10, seed=27, moon=(0.16, 0.15, 0.08))
    t.stars = 1.0
    t.s.lamp(c + (0.0, 0.3, 1.1), "#7fd8ff", 6, 0.3, hard=False)
    t.s.lamp((-1.8, 2.6, 2.4), "#c0d0ff", 9, 0.3)
    t.one, t.cell, t.hue = ((0.20, 1.60, 0.4), 1.20), ((0.38, 1.38, 0.6), 1.00, (2, 6)), ("#080e2a", "#223c74", "#8fdcff")


@scene
def Anchor(t):
    """Where he has put it down, he stays, and so do they."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.55, 0.85, 5.4), (0.0, 1.62, 0), 42, 0.05, 4.8
    c, tn = np.array((0.45, 1.55, 0.45)), F.turned(-10) @ F.about("z", -9)
    put = lambda x, y, size, name="tin", tilt=None, z=0.0: S.box(t.s, c + tn @ np.array((x, y, z)), size, name, tn if tilt is None else tn @ tilt, int(abs(x * 9 + y * 5)), 2, edge=1.35)      # noqa: E731
    put(0, 0.10, (0.24, 2.05, 0.24))                                 # an anchor for a ship
    put(0, 0.72, (1.36, 0.20, 0.20), "planks")
    for x in (-0.70, 0.70):
        put(x, 0.72, (0.12, 0.27, 0.27), "iron")
    for i in range(8):                                               # its ring
        a = i / 8 * 6.283
        put(math.cos(a) * 0.24, 1.36 + math.sin(a) * 0.24, (0.21, 0.10, 0.10), "gold", F.about("z", math.degrees(a) + 90))
    for i in range(-5, 6):                                           # its arms, a bow
        a = math.radians(i * 13.5)
        put(math.sin(a) * 1.05, -1.05 + (1 - math.cos(a)) * 1.05, (0.30, 0.25 - 0.012 * abs(i), 0.25), "tin", F.about("z", math.degrees(a)))
    for s_ in (-1, 1):
        put(s_ * 1.04, -0.28, (0.42, 0.44, 0.13), "tin", F.about("z", 45))
        put(s_ * 1.04, -0.28, (0.22, 0.22, 0.17), "gold", F.about("z", 45))
    for i in range(9):                                               # a rope from it, round and up to his hand
        k = i / 8
        S.box(t.s, c + tn @ np.array((0.0, 1.5, 0)) + (-1.35 * k, 0.05 + 0.35 * math.sin(k * 3.14) - 0.30 * k, -0.3 * k), (0.20, 0.12, 0.12), "bone", F.about("z", -60 + 70 * k), i, 2, "cloth", tint=(0.86, 0.68, 0.46))
    t.hero("Otto", 2, (-0.95, 0.0, -0.10), 28, None, turns={"R-Arm": ("=", -96, 0, 10), "R-Forearm": ("=", -40, 0, 0), "L-Arm": ("=", -90, 0, -10), "L-Forearm": ("=", -36, 0, 0), "R-Thigh": (-20, 0, -14), "L-Thigh": (14, 0, 14)}, hold=[], size=1.18, face=(18, 2, 0), cape=(74, 50, 24), lean=(-8, 0))
    t.hero("Linnet", 1, (-2.05, 0.0, -0.85), 34, None, turns={"R-Arm": (-60, 0, 10), "L-Arm": (-60, 0, -10)}, hold=[], size=0.98, face=(26, 0, 0), layer=3, lean=(-6, 0))
    for i in range(18):                                              # a wind that would take anybody else
        p = np.array((t.rng.uniform(-1.2, 2.8), t.rng.uniform(0.3, 3.4), t.rng.uniform(-1.5, 1.4)))
        t.trail(p, (-1, 0.05 * math.sin(i), 0.1), t.rng.uniform(1.2, 2.4), 0.12, "steel", 5 + i, 2, 0.5, 6 if i % 3 == 0 else 0, 1, w=160, h=16, gives=0.0)
    t.debris(14, c + (0, -1.35, 0.2), (0, 0.8, 0.4), (0.2, 0.9), 0.9, (0.05, 0.15), "rock", 4)
    W.cliff(t, 57, "dusk grass", True)
    hour(t, "storm", ex=1.12, sat=1.14)
    t.s.lamp((1.8, 2.8, 2.8), "#ffe4c8", 13, 0.3)
    t.one, t.cell, t.hue = ((0.20, 1.55, 0.3), 1.42), ((0.45, 1.52, 0.45), 1.48, (2,)), ("#0a1a30", "#2c5c80", "#d8f0ff")


@scene
def SharedGrit(t):
    """One takes a deep breath, and the other can breathe again too."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.45, 5.2), (0.0, 1.62, 0), 41, 0.05, 4.4
    for n, st, x, yaw in (("Otto", 2, -1.12, 26), ("Barnaby", 1, 1.18, -28)):
        t.hero(n, st, (x, 0.0, -0.15), yaw, None, turns={"R-Arm": ("=", -46, 0, 16), "R-Forearm": ("=", -84, 0, 0), "L-Arm": ("=", -46, 0, -16), "L-Forearm": ("=", -84, 0, 0)}, size=1.24, face=(yaw * 0.9, 10, 0), layer=2, hold=[], cape=(14, 10, 6))
    big, small = np.array((-0.74, 1.22, 1.05)), np.array((0.95, 1.26, 0.95))
    for p, k, sd in ((big, 0.98, 1), (small, 0.60, 2)):              # a large heart and a small one, of green stone
        for j, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
            for i, on in enumerate(row):
                if on == "1":
                    deep = 0 < i < 6 and 0 < j < 4 and row[i - 1:i + 2] == "111"
                    S.box(t.s, p + np.array(((i - 3) * 0.165, (2.5 - j) * 0.165, 0.05 * deep)) * k, np.array((0.166, 0.166, 0.26)) * k, "leaf", None, i + j, 5, "stone", tex=S.pane(32, 32, 1 + (i + j) % 4, "mint", 0.42 + 0.06 * ((i * 3 + j) % 3), 0, 0.5, 0.0), glow=0.75, from_=0.4, to=1.0, edge=1.0)
        t.card(S.ring(128, sd, "mint", 0.84, 0.07, 0, 10, 0.25), p + (0, 0, -0.2), 1.75 * k, 0, 0, 0.9, gives=0.3)
    for i in range(26):                                              # warm light, from one to the other
        k = i / 25
        p = big + (small - big) * k + (0.0, 0.62 * math.sin(k * math.pi) + 0.06 * math.sin(i * 1.9), 0.15 * math.cos(i * 1.3))
        t.spark(p, 0.045 + 0.05 * (1 - k), "mint", 0.72, 2.6, 6, turn=F.about("z", 45))
    W.cave(t, 63, "slate", "crystal", "#4fe0a0")
    hour(t, "cave", ex=1.12, sat=1.12)
    t.s.lamp(big + (0.6, 0.5, 1.0), "#9cffc8", 7, 0.3, hard=False)
    t.s.lamp((-1.6, 2.8, 3.2), "#ffe4c8", 11, 0.3)
    t.one, t.cell, t.hue = ((0.05, 1.62, 0.7), 1.20), ((0.02, 1.48, 1.0), 1.22, (5, 6)), ("#08201e", "#1f5c4c", "#a8ffd0")


@scene
def ScarredShield(t):
    """It has a long memory, and every number in it hurt once."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.45, 4.9), (0.0, 1.52, 0), 40, 0.05, 4.4
    c, tn = np.array((0.0, 1.45, 0.25)), F.turned(9) @ F.about("x", -5) @ F.about("z", 4)
    S.tower(t.s, c, tn, 1.42, "tin", "gold", None, 2, back="iron")
    for i, (n, x, y, k, r) in enumerate(((7, -0.40, 0.72, 0.84, 9), (12, 0.38, 0.30, 0.92, -8), (3, -0.36, -0.28, 0.74, -6), (18, 0.36, -0.68, 0.86, 7))):        # each number that got through, cut into it
        S.quad(t.s, c + tn @ np.array((x, y, 0.118)), k, k, S.number(n, "lava", 72, i + 1), tuple(tn @ np.array((0, 0, 1.0))), r, 2, "light", glow=0.75, from_=0.1, to=0.9, gives=0.3)
    for i in range(3):                                               # and the claw that has just added one
        a = tn @ np.array((0.62 + 0.13 * i, 1.30 - 0.05 * i, 0.16))
        b = tn @ np.array((0.18 + 0.13 * i, -0.02 - 0.05 * i, 0.16))
        S.strip(t.s, c + a, c + b, 0.10, S.comet(160, 16, 3 + i, "steel", 2), t.eye, 6, glow=0.9, from_=0.05, to=0.7, gives=0.0)
    t.hero("Otto", 1, (-0.95, 0.0, -0.75), 20, None, turns={"L-Arm": ("=", -80, 0, -10), "L-Forearm": ("=", -16, 0, 0)}, hold=[], size=1.16, face=(16, 0, 0), layer=3)
    t.foe("Wolf", (2.05, 0.0, -1.25), -44, 1.35, dict(LegFL=(-20, 0, 0), LegFR=(20, 0, 0), Jaw=(24, 0, 0)), face=(-30, -4, 0))
    W.wood(t, "dead", 71, grass="marsh", top="moss")
    hour(t, "ember", ex=1.05, sat=1.06)
    t.embers(30, (-1.8, 0.4, -0.6), (1.8, 3.2, 1.4))
    t.s.lamp((-1.4, 3.0, 2.8), "#ffe4cc", 12, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.60, 0.2), 1.25), ((0.0, 1.50, 0.3), 1.12, (2, 6)), ("#180c18", "#5c2c30", "#ff9050")


@scene
def OldScars(t):
    """It knows this one. It has been waiting for it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.35, 1.10, 5.4), (0.0, 1.60, 0), 42, 0.05, 4.6
    c, tn = np.array((-0.55, 1.62, 0.35)), F.turned(38) @ F.about("x", 4) @ F.about("z", -8)
    S.tower(t.s, c, tn, 1.12, "tin", "gold", None, 2, back="iron")
    for i, (n, x, y, k, r) in enumerate(((12, 0.0, 0.42, 1.05, -6), (7, 0.0, -0.48, 0.90, 8))):
        S.quad(t.s, c + tn @ np.array((x, y, 0.108)), k, k, S.number(n, "light", 72, i + 1), tuple(tn @ np.array((0, 0, 1.0))), r, 2, "light", glow=1.6, from_=0.05, to=0.9, gives=0.7)
    t.hero("Otto", 2, (-1.55, 0.0, -0.35), 52, None, turns={"L-Arm": ("=", -86, 0, -8), "L-Forearm": ("=", -8, 0, 0), "R-Arm": (30, 0, -20), "R-Thigh": (28, 0, -6), "L-Thigh": (-36, 0, 8), "L-Calf": (24, 0, 0)}, hold=[], lean=(16, 0), size=1.14, face=(46, 2, 0), cape=(46, 30, 12))
    n12 = np.asarray(tn @ np.array((0, 0, 1.0)))
    for i in range(3):                                               # the number leaves the shield, larger each time
        if i == 2:
            S.quad(t.s, c + tn @ np.array((0, 0.42, 0)) + n12 * (0.38 + 0.34 * i), 1.15 + 0.30 * i, 1.15 + 0.30 * i, S.number(12, "light", 72, 1), tuple(n12), -6, 6, "light", glow=1.1 - 0.28 * i, from_=0.05, to=0.9, gives=0.2)
        t.card(S.ring(128, 5 + i, "light", 0.86, 0.07, 0, 10, 0.2), c + tn @ np.array((0, 0.2, 0)) + n12 * (0.40 + 0.36 * i), 1.5 + 0.5 * i, 0, 6, 1.0 - 0.2 * i, face=tuple(n12), gives=0.3)
    t.foe("Goblin Mace", (1.55, 1.15, 0.25), -46, 1.95, THROWN, lean=(-46, -10), foot=False, face=(-30, -14, 0))
    t.card(S.burst(144, 5, "light", 15, 0.18, 0.05), (0.95, 1.65, 0.45), 1.7, 8, 6, 1.1, gives=0.6)
    W.lava(t, 73)
    hour(t, "ember", ex=1.04, sat=1.08)
    t.embers(50, (-1.8, 0.4, -0.6), (2.4, 3.4, 1.4))
    t.s.lamp((-1.6, 3.0, 2.6), "#ffe4cc", 10, 0.3)
    t.one, t.cell, t.hue = ((0.10, 1.70, 0.35), 1.25), ((-0.42, 1.68, 0.45), 1.05, (2, 6)), ("#180a10", "#6c2420", "#ffd070")


@scene
def ComeOnThen(t):
    """A great swing, a wet stone, and there he lies."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.25, 5.2), (0.0, 1.20, 0), 42, 0.05, 4.4
    f = t.foe("Trork Warrior", (0.45, 0.62, 0.95), 64, 2.35, dict(ArmR=(-160, 0, 50), ForeR=(-20, 0, 0), ArmL=(-30, 0, 80), LegR=(-104, 0, -10), LegL=(-66, 0, 14), ShinR=(10, 0, 0), ShinL=(30, 0, 0), Jaw=(40, 0, 0)), lean=(-78, 0), foot=False, face=(6, -30, 40))
    club = np.array((1.65, 2.35, 0.15))
    S.box(t.s, club, (0.13, 1.25, 0.13), "bark", F.about("z", 52), 1, 5, edge=1.0)
    S.box(t.s, club + (0.42, -0.34, 0), (0.42, 0.62, 0.42), "dark planks", F.about("z", 52), 2, 5, edge=1.2)
    for i in range(8):                                               # what one sees when one lies like that
        a = i / 8 * 6.283
        p = np.asarray(f["Head"]) + (0.85 * math.cos(a), 0.30 + 0.16 * math.sin(a * 2), 0.42 * math.sin(a) + 0.2)
        t.card(S.burst(48, i + 1, "light", 5, 0.34, 0.18), p, 0.42 + 0.08 * (i % 2), 20 * i, 6, 1.2, gives=0.2)
    t.hero("Nell", 2, (-1.35, 0.0, -0.45), 34, None, turns={"R-Arm": ("=", -56, 0, 30), "R-Forearm": ("=", -60, 0, 0), "L-Arm": ("=", -20, 0, 30), "L-Forearm": ("=", -60, 0, 0), "L-Thigh": (-6, 0, 12), "R-Thigh": (4, 0, -8)}, hold=[("shield_daisy", "left")], left=(0, 10, 0), size=1.16, face=(28, 10, -8), cape=(16, 12, 8), lean=(-6, 0))
    for i in range(10):
        a = i / 10 * 6.283
        t.card(S.puff(64, 570 + i, "sand", 0.42, 0.95, count=9), (0.75 + math.cos(a) * 1.4, 0.15, 0.55 + math.sin(a) * 0.7), t.rng.uniform(0.4, 0.7), 30 * i, 5, full=False, mat="cloth", cast=False)
    t.debris(12, (0.6, 0.1, 0.7), (0, 0.8, 0.4), (0.4, 1.2), 0.9, (0.04, 0.12), "rock", 4)
    W.meadow(t, 95, hill=0.8, flowers="gold")
    hour(t, "noon", ex=1.0, sat=1.14)
    t.s.lamp((-1.0, 3.2, 3.2), "#fff0dc", 10, 0.3)
    t.one, t.cell, t.hue = ((0.35, 1.25, 0.6), 1.25), ((0.35, 1.15, 0.7), 1.22, (4, 6)), ("#143054", "#5a98c4", "#ffffff")


@scene
def Rockfall(t):
    """All of them at once, please."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 3.55, 4.9), (0.0, 1.45, 0.0), 44, 0.05, 4.6
    for i, (x, y, z, k) in enumerate(((-1.15, 2.75, 0.75, 0.44), (1.25, 2.60, 0.45, 0.42), (0.10, 3.00, -0.35, 0.46))):
        p = np.array((x, y, z))
        for j, (a, b, c, q) in enumerate(((0, 0, 0, 1.0), (0.42, 0.22, 0.1, 0.62), (-0.40, -0.16, 0.12, 0.66), (0.05, 0.42, -0.1, 0.60))):
            S.box(t.s, p + np.array((a, b, c)) * k * 1.3, (k * 1.5 * q, k * 1.35 * q, k * 1.5 * q), "boulder" if j != 3 else "moss", F.turned(40 * i + 31 * j) @ F.about("x", 20 * j + 14) @ F.about("z", 13 * j), i + j, 5, "stone" if j != 3 else "ground", edge=1.35)
        d = np.array((0.10 - 0.1 * i, -1.0, -0.62))
        for j in range(5):
            o = t.rng.normal(0, 0.26, 3)
            t.trail(p + o - d * 0.1, d, 1.9, 0.16, "sand" if j % 2 else "light", 5 + i * 5 + j, 3, 0.8, 6, 1, w=160, h=20, gives=0.0)
    for n, x, z, yaw, h in (("Goblin Scrapper", -1.05, 0.05, 10, 1.55), ("Trork Warrior", 0.35, -0.95, -6, 2.0), ("Goblin Food Bearer", 1.55, -0.35, -24, 1.6)):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=(-156, 0, 26), ForeR=(-40, 0, 0), ArmL=(-156, 0, -26), ForeL=(-40, 0, 0), LegR=(-14, 0, -10), LegL=(8, 0, 10), Jaw=(34, 0, 0)), lean=(-10, 0), face=(yaw, -46, 0))
    for i, (x, z) in enumerate(((-1.05, 0.05), (0.35, -0.95), (1.55, -0.35))):
        t.card(S.ring(128, 5 + i, "blood", 0.86, 0.09, 24, 10, 0.0), (x, 0.05, z), 1.7, 0, 1, 0.8, face=(0, 1, 0.001), gives=0.3)
    W.canyon(t, 97)
    hour(t, "noon", ex=0.98, sat=1.14)
    t.s.lamp((-1.8, 5.2, 2.8), "#fff0dc", 15, 0.3)
    t.one, t.cell, t.hue = ((0.05, 2.45, 0.2), 1.55), ((0.02, 2.85, 0.1), 1.72, (5, 6)), ("#2c1a38", "#a07050", "#ffecc0")
