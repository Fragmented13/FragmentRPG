"""The Mage's pictures (scenes7.py says what a scene is): fire, ice, stone and the dark, by Quince and Yarrow."""
import math

import numpy as np

import blocky as B
import fast3 as F
import places7 as W
import sets7 as S
from places7 import hour
from scenes7 import facing, scene, toward

UP = (0, 1.0, 0)


@scene
def FireHawk(t):
    """It strikes out of a wood at night, wings wide, claws ahead."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 0.95, 5.9), (0.02, 1.95, 0), 41, 0.05, 5.3
    yaw, roll, pitch = -16, 17, -58
    turn = F.turned(yaw) @ F.about("z", roll) @ F.about("x", pitch)
    t.model("Guest_Fire_Hawk", "Fly", 98, (0.05, 2.12, 0.5), turn, 2.35, 2, "light", dict(ArmL=(0, -30, 4, "before"), ArmR=(0, 30, -4, "before"), LegL=(-34, 0, 10), LegR=(-34, 0, -10)), dict(Head=F.turned(-42) @ F.about("x", 6) @ F.about("z", 6)), (0, 27, 0),
            glow=0.62, from_=0.16, to=0.98, gain=0.8, relief=0.2, edge=0.35)
    # what its wings and tail draw behind them
    for i, (x, y, z, h, r) in enumerate(((1.75, 2.55, 0.0, 1.0, 196), (2.3, 3.0, -0.1, 0.9, 212), (-1.7, 1.95, 0.1, 0.8, 160), (0.95, 0.95, -0.1, 1.0, 118), (1.3, 1.9, -0.2, 0.8, 182))):
        t.card(S.comet(192, 64, i + 3, "lava", 7), (x, y, z), h, r, 6, 0.55)
    l = S.Land(3)
    for i, (x, z, h) in enumerate(((-8, -5, 6), (6, -5, 5), (-4, -9, 6), (9, -8, 8), (2, -11, 5), (-11, -9, 9), (-1, -14, 7), (13, -13, 11), (6, -15, 8), (-7, -15, 9), (-15, -15, 12), (3, -5, 3))):
        S.pine(l, x, z, -5, h, seed=i)
    l.lay(t.s, layer=0)
    t.embers(56, (-3.4, 0.2, -2.5), (3.4, 4.2, 2.4))
    t.s.sun((-0.5, 0.7, -0.9), "#9ab8ff", 3.6)
    t.s.lamp((0.0, 1.5, 0.4), "#ff8a2a", 40, 0.3)
    t.s.sky = dict(up=(0.05, 0.09, 0.22), side=(0.07, 0.14, 0.26), down=(0.02, 0.03, 0.05), k=0.9)
    t.s.air = dict(thick=0.03, colour=(0.6, 0.85, 1.0), ahead=0.45, low=-1.0, high=2.0, lumps=0.8, grain=0.45, ambient=1.0, near=0.3)
    t.sky = lambda sh: S.moon(S.gradient(sh, [(-1, "#16405a"), (0, "#3f8a9a"), (0.12, "#2c5c96"), (0.35, "#1c2a6c"), (1, "#070a26")], seed=4, clouds=0.40, cloud="#38609c"), sh, (0.52, 0.37), 0.33, "#a9c2f4", "#5f7fd0", k=0.62, halo=0.35)
    t.one, t.cell, t.hue = ((-0.08, 2.50, 0.8), 1.02), ((0.02, 2.36, 0.8), 1.16, (2,)), ("#0c1240", "#2c5ca4", "#6a9ce0")
    t.stars = 1.0
    t.paint = dict(ex=1.1, bloom_=0.8, tint="#ff6a18", dark="#141048", rim="#9cc0ff", rim_way=(0.8, -0.6), rim_k=0.45)


def coffin(t, at, wide=1.55, high=2.5, deep=1.35, turn=0.0, seed=1, layer=3, ramp="ice"):
    """A block of clear ice as it froze: one great piece, its corners cut by smaller ones."""
    at = np.asarray(at, float)
    y = F.turned(turn)
    S.iceblock(t.s, at + (0, high / 2, 0), (wide, high, deep), y, seed, layer, ramp, through=0.84, deep=0.34, tr=0.78, tg=0.94)
    for sx, z, h, k, a in ((-1, 0.36, 0.52, 0.52, 24), (1, 0.30, 0.36, 0.60, -21)):
        S.iceblock(t.s, at + y @ np.array((sx * wide * 0.50, high * h / 2, deep * z)), (k, high * h, k), F.turned(turn + a) @ F.about("z", -sx * 6), seed + 3 + sx, layer, ramp, cracks=2, rime=0.8, through=0.80, deep=0.38, tr=0.74, tg=0.92)


@scene
def IceCoffin(t):
    """Caught in the middle of a throw, in a block of ice: even the spark of its fuse stands still."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.5, 0.95, 6.3), (0.0, 1.50, 0), 37, 0.05, 5.7
    t.foe("Goblin Lobber", (0.02, 0.08, 0.0), 12, 2.35, dict(ArmR=(-158, 0, 34), ForeR=(-18, 0, 0), ArmL=(-84, 0, 18), ForeL=(-22, 0, 0), LegR=(-34, 0, -6), LegL=(18, 0, 8), ShinR=(30, 0, 0)), lean=(-6, 5), face=(10, 6, 0), glow=6.0)
    coffin(t, (0.02, -0.05, 0.05), 2.05, 2.95, 1.5, 11, 3)
    for x, z, n, r, h, sd in ((-1.15, 0.35, 6, 0.36, (0.4, 1.0), 4), (1.18, 0.25, 6, 0.40, (0.4, 1.15), 5), (0.1, 1.0, 5, 0.5, (0.2, 0.46), 6), (-0.6, 0.9, 4, 0.3, (0.2, 0.5), 7), (1.7, -0.5, 4, 0.3, (0.3, 0.8), 8)):
        S.shards(t.s, (x, 0, z), n, r, h, "blue crystal", sd, 30, 1, "snow")
    l = S.Land(9)
    l.ground(-13, 13, -20, 3, lambda x, z: 0.6 * max(0, -z - 7) * 0.5 + 0.4 * math.sin(x * 0.7) * (z < -4), "slate", "snow")
    for i, (x, z, h) in enumerate(((-5, -6, 8), (4, -7, 9), (-8, -9, 11), (8, -9, 10), (1, -12, 9), (-3, -13, 12), (11, -12, 13), (-12, -12, 13), (5, -16, 12))):
        S.pine(l, x, z, 1, h, snow="snow", seed=i)
    l.lay(t.s, 0)
    t.embers(90, (-3.2, 0.1, -2.5), (3.2, 3.8, 2.6), "snow", (0.8, 1.0), (0.012, 0.035), 0.9)
    t.s.lamp((0.15, 1.9, -0.95), "#7fe0ff", 20, 0.3, hard=False)
    t.s.lamp((-1.3, 0.4, 1.5), "#3f8cff", 5, 0.3)
    t.s.sun((-0.7, 0.75, 0.35), "#9cc4ff", 1.3, 3)
    t.s.sun((0.8, 0.4, -0.7), "#8ff0ff", 2.4, 3)
    t.s.sky = dict(up=(0.06, 0.12, 0.30), side=(0.08, 0.16, 0.32), down=(0.10, 0.14, 0.24), k=0.7)
    t.s.air = dict(thick=0.06, colour=(0.6, 0.85, 1.0), ahead=0.4, low=0.0, high=1.5, lumps=0.8, grain=0.5, ambient=0.8, near=6.6)
    t.sky = lambda sh: S.gradient(sh, [(-1, "#1c4a78"), (0, "#2f86a8"), (0.12, "#1f5a94"), (0.35, "#142c68"), (1, "#080c30")], seed=8, clouds=0.42, cloud="#2a6a9a")
    t.one, t.cell, t.hue = ((0.0, 1.75, 0.3), 1.12), ((0.02, 1.85, 0.3), 1.12, (3, 4)), ("#06103c", "#1c62a8", "#6ad0ff")
    t.stars = 1.2
    t.glints = [((-0.62, 2.45, 0.9), 70, "#e8fbff", 12), ((0.95, 1.15, 0.8), 46, "#d8f6ff", 30)]
    t.paint = dict(ex=1.05, bloom_=0.8, dark="#0c1450", rim="#c8f4ff", rim_way=(0.8, -0.5), rim_k=0.35)


@scene
def Fireball(t):
    """Quince lets go of a ball of fire, straight past us."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.5, 0.95, 6.2), (0.0, 1.62, 0), 38, 0.06, 4.6
    way = (0.62, 0.02, 0.80)
    t.model("Cast_Fire", "Fly", 120, (0.72, 1.40, 1.75), toward(way, 20), 1.55, 5, "light", middle="mid", glow=0.75, from_=0.2, to=0.95, relief=0.3)
    t.trail((0.60, 1.40, 1.60), way, 2.7, 1.15, "lava", 3, 11, 0.8, 6, 3)
    t.hero("Quince", 2, (-1.30, 0.1, -0.6), 40, "attack", 160, lean=(10, 0), size=1.22, face=(30, 2, 0), cape=(30, 20, 10))
    W.temple(t, 5, "warm brick", "tile", vines=True)
    hour(t, "violet", ex=1.08, tint="#ff7a20")
    t.embers(50, (-2.6, 0.3, -1.0), (2.6, 3.2, 2.4))
    t.s.lamp((0.45, 1.45, 1.5), "#ff8a2a", 16, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.62, 1.42, 1.75), 0.88), ((0.68, 1.42, 1.75), 0.84, (5, 6)), ("#2a0610", "#b8401a", "#ff8a30")


@scene
def Meteor(t):
    """It comes out of the evening sky, and three goblins see it too late."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.75, 7.6), (0.1, 2.35, 0), 46, 0.03, 7.0
    way = (0.72, -0.66, 0.16)
    t.model("Shot_Rock", "Fly", 180, (0.15, 3.15, -0.4), toward(way, 30), 1.75, 2, "stone", middle="mid", glow=1.4, from_=0.35, to=0.95, relief=0.8)
    t.trail((0.35, 2.98, -0.5), way, 6.4, 2.6, "lava", 5, 12, 1.0, 6, 3, 0.10)
    for i, (n, x, z, yaw, h, a, b) in enumerate((("Goblin Scrapper", -1.7, 0.4, 150, 1.55, (-150, 0, 30), (-40, 0, 20)), ("Goblin Mace", 0.1, 0.9, 168, 1.75, (30, 0, -20), (-160, 0, -30)), ("Goblin Thief", 1.75, 0.2, 200, 1.5, (-140, 0, 24), (-150, 0, -24)))):
        t.foe(n, (x, 0, z), yaw, h, dict(ArmR=a, ArmL=b, LegL=(-26, 0, 0), LegR=(22, 0, 0)), lean=(-12, 0), face=(yaw, -34, 0))
    W.canyon(t, 7)
    hour(t, "dusk", sun=(-0.6, 0.35, -0.7), ex=1.02, tint="#ff7420", sat=1.18)
    t.embers(60, (-3.6, 1.6, -1.5), (1.2, 5.2, 0.8))
    t.s.lamp((0.6, 2.5, 0.6), "#ff8030", 60, 0.5, hard=False)
    t.one, t.cell, t.hue = ((0.55, 2.75, -0.4), 1.40), ((0.62, 2.70, -0.4), 1.15, (2, 6)), ("#1c0a2c", "#7c2a48", "#ff7a30")


@scene
def EmberSwarm(t):
    """Five wasps of fire, and a spirit of roots that has no hand free."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.3, 1.25, 6.0), (0.05, 1.70, 0), 38, 0.06, 5.2
    t.foe("Root Spirit", (0.95, 0, -0.7), -28, 2.45, dict(ArmR=(-120, 0, 44), ForeR=(-46, 0, 0), ArmL=(-96, 0, -30), ForeL=(-70, 0, 0), LegL=(-22, 0, 4), LegR=(16, 0, -4)), lean=(-13, -5), face=(-30, 6, -8))
    for i, (x, y, z, k, d) in enumerate(((-0.95, 1.72, 1.9, 1.05, (0.80, 0.05, -0.55)), (-0.55, 2.72, 0.9, 0.80, (0.86, -0.42, -0.5)), (0.10, 1.10, 1.2, 0.72, (0.8, 0.45, -0.7)), (-1.9, 1.05, 0.3, 0.72, (0.95, 0.25, -0.2)), (0.55, 3.0, 0.0, 0.62, (0.4, -0.85, -0.3)))):
        t.model("Shot_Wasp", "Fly", 40 + 37 * i, (x, y, z), toward(d, (-14, 10, 20, -8, 16)[i]), k, 5, "light", middle="mid", glow=1.0, from_=0.35, to=0.98, relief=0.2, gain=0.95)
        t.trail((x - 0.25 * k * d[0], y - 0.25 * k * d[1], z - 0.25 * k * d[2]), d, 1.7 * k, 0.42 * k, "lava", 11 + i, 5, 1.0, 6, 1, w=128, h=40)
        t.s.lamp((x, y, z + 0.1), "#ff8a2a", 7 * k, 0.15, hard=False)
    W.marsh(t, 11)
    hour(t, "storm", ex=1.12, tint="#ff7a20")
    t.embers(40, (-2.6, 0.4, -1.0), (2.2, 3.4, 2.4))
    t.one, t.cell, t.hue = ((-0.85, 1.85, 1.9), 0.95), ((-0.92, 1.80, 1.9), 0.80, (5,)), ("#04202a", "#17606a", "#ff9a40")


@scene
def FrostBolt(t):
    """Yarrow's lance of ice, and who stands in its way."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.7, 1.0, 6.2), (0.0, 1.62, 0), 38, 0.05, 5.2
    way = (0.90, 0.06, 0.42)
    t.model("Cast_Ice", "Fly", 120, (0.02, 1.28, 1.25), toward(way, 14), 1.35, 5, "wet", middle="mid", glow=0.75, from_=0.3, to=0.98, relief=0.4, edge=0.8)
    t.trail((-0.36, 1.26, 1.05), way, 2.2, 0.75, "ice", 6, 9, 0.8, 6, 3)
    t.hero("Yarrow", 2, (-1.55, 0.1, -0.3), 54, "attack", 160, lean=(8, 0), size=1.20, face=(40, 2, 0), cape=(26, 16, 8))
    t.foe("Fen Stalker", (1.72, 0, -0.7), -50, 2.55, dict(ArmR=(-60, 0, -50), ForeR=(-60, 0, 0), ArmL=(-50, 0, 60), ForeL=(-70, 0, 0), LegL=(-18, 0, 4), LegR=(20, 0, -4)), lean=(-16, -4), face=(-46, 4, -6))
    W.cave(t, 8, "slate", "blue crystal", "#58b8ff", light=20)
    hour(t, "cave", ex=1.12, dark="#0a1450", rim="#a8e4ff", tint="#6ac8ff")
    t.s.lamp((0.15, 1.75, 1.5), "#7fd0ff", 15, 0.25, hard=False)
    t.s.lamp((-1.0, 3.0, 1.6), "#c8b0ff", 6, 0.3)
    for i in range(16):
        k = t.rng.uniform(0.04, 0.12)
        S.box(t.s, (t.rng.uniform(-1.6, 1.2), t.rng.uniform(1.0, 2.4), t.rng.uniform(0.4, 1.8)), (k, k * 2.2, k), "blue crystal", F.turned(t.rng.uniform(0, 90)) @ F.about("x", t.rng.uniform(0, 90)), i, 6, "light", glow=0.7, from_=0.1, to=0.9, cast=False)
    t.one, t.cell, t.hue = ((0.10, 1.28, 1.25), 0.78), ((0.10, 1.28, 1.25), 0.74, (5, 6)), ("#081040", "#1c5cb0", "#7fd8ff")


@scene
def BlackIce(t):
    """The ground has turned to a dark mirror, and it does not hold a Trork."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.4, 1.7, 6.2), (0.0, 1.10, 0), 37, 0.05, 6.0
    t.foe("Trork Sentry", (0.05, 1.08, 0.1), 26, 2.55, dict(ArmR=(40, 0, -128), ForeR=(-10, 0, 0), ArmL=(-40, 0, 112), ForeL=(-24, 0, 0), LegR=(-96, 0, -10), LegL=(-70, 0, 14), ShinR=(20, 0, 0), ShinL=(46, 0, 0), Jaw=(18, 0, 0)), lean=(-44, 8), foot=False, face=(22, -6, 10))
    S.box(t.s, (0, -0.09, -0.6), (26, 0.24, 9.5), "slate", None, 1, 1, "wet", tex=S.pane(512, 512, 5, "mana", 0.10, 16, 2.0, 0.0), rough=0.10, shine=0.10, tint=(0.55, 0.65, 0.95), relief=0.12)
    for x, z, n, r, h, sd in ((-1.9, 0.6, 7, 0.5, (0.3, 1.0), 4), (1.9, 0.4, 7, 0.5, (0.3, 1.15), 5), (-1.2, -1.6, 6, 0.6, (0.4, 1.3), 6), (1.6, -1.9, 6, 0.6, (0.4, 1.5), 7), (0.5, 1.7, 4, 0.4, (0.15, 0.4), 8)):
        S.shards(t.s, (x, 0, z), n, r, h, "blue crystal", sd, 32, 1, "snow", tint=(0.8, 0.95, 1.1))
    W.snowfield(t, 5)
    hour(t, "aurora", ex=1.1, seed=3)
    t.s.lamp((-0.8, 2.8, 2.6), "#dff4ff", 10, 0.3)
    for i in range(12):
        k = t.rng.uniform(0.05, 0.15)
        S.box(t.s, (t.rng.uniform(-1.3, 1.3), t.rng.uniform(0.15, 1.0), t.rng.uniform(0.2, 1.4)), (k, k * 0.5, k), "ice", F.turned(t.rng.uniform(0, 90)) @ F.about("x", t.rng.uniform(0, 90)), i, 5, "snow", cast=False)
    t.one, t.cell, t.hue = ((0.05, 1.45, 0.1), 1.25), ((0.1, 1.35, 0.1), 1.30, (4, 1, 5)), ("#061030", "#1f6a90")


@scene
def Splinterfrost(t):
    """What was frozen flies apart."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 1.05, 6.2), (0.0, 1.62, 0), 38, 0.06, 5.8
    c = np.array((0.0, 1.70, 0.0))
    t.foe("Skeleton Archer", (0.0, 0.05, 0.0), 10, 2.3, dict(ArmR=(-60, 0, -84), ForeR=(-20, 0, 0), ArmL=(-50, 0, 86), ForeL=(-20, 0, 0), LegR=(-20, 0, -8), LegL=(14, 0, 10)), lean=(-10, 4), face=(6, -14, 6), ramp="ice", mat="wet", shine=0.10, rough=0.22, edge=1.0)
    for i in range(46):
        d = t.rng.normal(0, 1, 3) * (1.0, 0.9, 0.9) + (0, 0.15, 0.35)
        d /= np.linalg.norm(d)
        far, k = t.rng.uniform(0.75, 2.7), t.rng.uniform(0.06, 0.20)
        tn = toward(d, t.rng.uniform(0, 90))
        S.box(t.s, c + d * far, (k, k * 0.8, k * t.rng.uniform(2.6, 5.5)), "blue crystal", tn, i, 5, "light", glow=0.55, from_=0.15, to=0.95, gives=0.3, cast=False, edge=0.8, shine=0.08, rough=0.2)
    t.card(S.burst(160, 7, "ice", 17, 0.14, 0.045), c + (0, 0, -0.5), 4.6, 6, 6, 0.8, gives=0.6)
    W.snowfield(t, 12, peaks=True)
    hour(t, "dawn", sun=(-0.7, 0.32, -0.6), ex=1.04, dark="#1a1a5c", rim="#ffe0c0")
    t.s.lamp(c + (0, 0.2, 1.4), "#9fe4ff", 12, 0.3, hard=False)
    t.embers(50, (-2.8, 0.2, -1.5), (2.8, 3.6, 2.6), "snow", (0.8, 1.0), (0.012, 0.04), 1.0)
    t.one, t.cell, t.hue = ((0, 1.85, 0), 1.35), ((0, 1.9, 0), 1.2, (4, 5, 6)), ("#101848", "#5a78c8", "#a8ecff")


@scene
def Explosion(t):
    """One blow under a whole row of them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.8, 6.8), (0.0, 1.75, 0), 40, 0.05, 6.5
    c = np.array((0.0, 0.9, -0.3))
    for i, (r, z, k, sd) in enumerate(((3.7, -0.9, 0.75, 5), (2.6, -0.5, 1.0, 8))):
        t.card(S.burst(176, sd, "lava", 15 + 4 * i, 0.26, 0.06), c + (0, 0.35, z), r * 1.25, 9 * i, 0, k, gives=0.5)
    for i in range(15):                                              # clouds of fire that roll out
        a, r = i / 15 * 6.283 + t.rng.uniform(-0.2, 0.2), t.rng.uniform(0.7, 1.5)
        k = t.rng.uniform(0.8, 1.35)
        t.card(S.puff(64, 20 + i, "lava", 0.30, 1.0, count=9), c + (math.cos(a) * r * 1.5, 0.2 + abs(math.sin(a)) * r * 0.95, -0.1 + t.rng.uniform(-0.5, 0.3)), k, t.rng.uniform(-30, 30), 6, 0.62, gives=0.3)
    for n, at, yaw, h, lean, a, b in (("Goblin Scrapper", (-1.95, 1.75, 0.5), 40, 1.75, (-60, 38), (-110, 0, -60), (-60, 0, 80)), ("Trork Warrior", (0.10, 2.75, -0.2), 10, 2.05, (-34, -10), (-120, 0, 50), (-120, 0, -50)), ("Goblin Mace", (1.95, 1.85, 0.4), -44, 1.85, (-54, -40), (-60, 0, -80), (-120, 0, 40))):
        t.foe(n, at, yaw, h, dict(ArmR=a, ArmL=b, LegR=(-60, 0, -10), LegL=(-20, 0, 14), ShinR=(50, 0, 0), ShinL=(30, 0, 0), Jaw=(18, 0, 0)), lean=lean, foot=False, face=(yaw * 0.6, -4, lean[1] * 0.5))
    t.debris(40, c, (0, 0.8, 0.35), (1.0, 3.2), 0.9, (0.05, 0.20), "slate", 6)
    W.keep(t, 6, torches=False, banners=None)
    hour(t, "dusk", ex=1.02, tint="#ff7a20", sat=1.18)
    t.embers(80, (-3.2, 0.2, -1.0), (3.2, 4.2, 2.6))
    t.s.lamp(c + (0, 0.5, 1.1), "#ff9a3a", 34, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0, 1.6, 0), 1.75), ((0, 1.35, 0), 1.45, (0, 6, 5)), ("#2a0812", "#a8341a", "#ffb040")


@scene
def SlowFuse(t):
    """Somebody has stuck a bomb to his helmet, and he has just heard it hiss."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 1.85, 4.6), (0.05, 2.10, 0), 38, 0.05, 4.4
    t.foe("Goblin Miner", (-0.05, 0, 0), 12, 2.35, dict(ArmR=(-120, 0, 60), ForeR=(-58, 0, 0), ArmL=(-120, 0, -60), ForeL=(-58, 0, 0), Jaw=(20, 0, 0)), lean=(-4, 2), face=(8, -8, 5))
    t.model("Worn_Bomb", "Loop", 300, (0.05, 2.76, -0.08), F.turned(24) @ F.about("z", -14), 1.12, 5, "steel", middle="mid", metal="steel")
    t.card(S.burst(96, 9, "lava", 12, 0.20, 0.07), (0.29, 3.25, 0.04), 0.75, 10, 6, 1.6, gives=1.0)
    for i in range(30):
        d = t.rng.normal(0, 1, 3)
        d /= np.linalg.norm(d)
        t.spark((0.29, 3.25, 0.04) + d * t.rng.uniform(0.15, 0.75), t.rng.uniform(0.012, 0.035), "lava", t.rng.uniform(0.6, 1.0), 5.0)
    W.mine(t, 15)
    hour(t, "cave", ex=1.12, dark="#1a0c34", rim="#ffb860", tint="#ffa040")
    t.s.lamp((0.32, 3.25, 0.7), "#ffb050", 10, 0.12)
    t.s.lamp((-1.4, 1.6, 2.2), "#7f8cff", 5, 0.3)
    t.one, t.cell, t.hue = ((0.05, 2.65, 0.1), 0.98), ((0.12, 2.98, 0.0), 0.60, (5, 6)), ("#1a0c20", "#7a3c1c", "#ffb050")


@scene
def UpinFlames(t):
    """Whoever burns goes up like a torch, and lights the next."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.5, 0.95, 6.8), (0.0, 1.85, 0), 40, 0.05, 6.8
    for i, (n, x, z, h, sd) in enumerate((("Zombie", -1.75, 0.5, 2.15, 3), ("Ghoul", 0.05, 0.0, 2.35, 5), ("Zombie", 1.85, -0.7, 2.15, 9))):
        t.foe(n, (x, 0, z), 14 - 12 * i, h, dict(ArmR=(-150, 0, 30), ForeR=(-20, 0, 0), ArmL=(-140, 0, -34), ForeL=(-26, 0, 0), LegL=(-14, 0, 6), LegR=(10, 0, -6), Jaw=(16, 0, 0)), lean=(-8, 6 - 6 * i), face=(8 - 8 * i, -16, 0))
        for j, (dx, dz, hh, k) in enumerate(((0, -0.45, 4.3, 0.72), (-0.45, 0.30, 1.8, 0.55), (0.45, 0.35, 1.5, 0.55))):
            t.card(S.fire(96, 128, sd + j, (7, 4, 4)[j], tight=(1.0, 1.0, 1.0)[j]), (x + dx, hh * 0.46, z + dz), hh, 0, 6 if j else 0, k, gives=0.6)
        t.s.lamp((x, 1.7, z + 0.9), "#ff8a2c", 14, 0.3, hard=False)
    W.graves(t, 18)
    hour(t, "violet", ex=1.02, tint="#ff7420")
    t.embers(70, (-3.4, 0.4, -1.5), (3.4, 4.2, 2.0))
    t.one, t.cell, t.hue = ((0.05, 1.75, 0), 1.45), ((0.05, 1.9, 0), 1.35, (0, 4, 6)), ("#160828", "#5c2468", "#ff8030")


@scene
def HeadsorTails(t):
    """A coin of fire with two sides, and each side has its own way to go."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.5, 6.0), (0.0, 1.72, 0), 38, 0.05, 5.0
    a, b = np.array((-0.50, 0.20, 0.85)), np.array((0.56, -0.06, 0.82))
    t.model("Shot_Heads", "Fly", 150, (-0.80, 1.98, 1.1), toward(a, 14), 1.45, 5, "light", middle=(0, 0, 0), glow=0.75, from_=0.25, to=0.98, relief=0.3)
    t.model("Shot_Tails", "Fly", 150, (0.92, 1.42, 1.2), toward(b, -10), 1.45, 5, "light", middle=(0, 0, 0), glow=0.75, from_=0.25, to=0.98, relief=0.3)
    t.trail((-0.72, 1.94, 0.95), (-0.80, 0.24, 0.55), 2.2, 1.1, "lava", 4, 10, 0.8, 6, 2)
    t.trail((0.84, 1.42, 1.05), (0.85, -0.12, 0.5), 2.2, 1.1, "mana", 9, 10, 0.8, 6, 2)
    t.card(S.burst(128, 4, "light", 12, 0.16, 0.05), (0.05, 1.70, -0.6), 2.6, 0, 6, 0.8, gives=0.4)
    W.keep(t, 9, stone="dark brick", gate=False, banners="gold cloth", torches=False)
    hour(t, "violet", ex=1.05)
    t.embers(26, (-2.8, 0.6, -0.8), (-0.2, 3.4, 2.2))
    t.embers(26, (0.2, 0.6, -0.8), (2.8, 3.4, 2.2), "mana", (0.55, 0.95))
    t.s.lamp((-1.0, 1.9, 1.6), "#ff8a2a", 12, 0.25, hard=False)
    t.s.lamp((1.0, 1.4, 1.7), "#4a90ff", 12, 0.25, hard=False)
    t.one, t.cell, t.hue = ((0.05, 1.70, 1.0), 1.38), ((0.05, 1.70, 1.0), 1.36, (5, 6)), ("#12082c", "#4a2a7c")


@scene
def LavaWave(t):
    """A wave of lava, its crest already over them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.7, 1.0, 6.8), (0.05, 1.80, 0), 40, 0.05, 6.2
    curve = ((-2.35, 0.2), (-2.25, 0.95), (-2.10, 1.65), (-1.85, 2.30), (-1.45, 2.85), (-0.90, 3.20), (-0.30, 3.25), (0.22, 3.02), (0.52, 2.62))
    for i in range(8):                                               # lumps of glowing stone along the curve of a breaker, row behind row
        z = 1.25 - i * 0.62
        k = 1.0 + 0.05 * math.sin(i * 1.7) - 0.02 * i
        for j, (x, y) in enumerate(curve):
            w = 0.92 - 0.045 * j
            a = (0, 6, 12, 24, 40, 66, 96, 124, 146)[j]
            what = "lava" if j > 5 or (i * 5 + j * 3) % 7 < 3 else "ember rock"
            S.box(t.s, (x * k + t.rng.uniform(-0.06, 0.06), y * k, z), (w * 0.86, w * 1.05, 0.70), what, F.about("z", -a + t.rng.uniform(-7, 7)) @ F.about("x", t.rng.uniform(-7, 7)), i + j, 2, "light", glow=0.34 + 0.05 * j, from_=0.34, to=0.98, gives=0.8, relief=0.8, edge=0.6, cast=True)
            if j > 2 and i % 2 == 0:
                t.card(S.fire(96, 112, 30 + i * 9 + j, 4, lean=-0.25), (x * k - 0.10, y * k + 0.42, z - 0.1), t.rng.uniform(0.75, 1.15), a * 0.35 - 20, 6, 0.62, gives=0.2)
        for q in range(2):
            t.card(S.puff(64, 40 + 2 * i + q, "lava", 0.35, 1.0, count=8), (0.55 + 0.22 * q, 2.55 * k - 0.30 * q, z + 0.1), 0.62 - 0.12 * q, t.rng.uniform(-40, 40), 6, 0.55, gives=0.2)
        S.box(t.s, (-3.1, 0.7, z), (1.4, 2.6, 0.70), "lava", F.about("z", -8), i, 2, "light", glow=0.34, from_=0.34, to=0.98, gives=0.8, relief=0.8, cast=True)
    for i in range(40):
        t.spark((t.rng.uniform(-1.6, 2.6), t.rng.uniform(1.0, 3.9), t.rng.uniform(-1.0, 1.8)), t.rng.uniform(0.03, 0.10), "lava", t.rng.uniform(0.45, 0.95), 1.4)
    for n, x, z, yaw, h, a, b in (("Goblin Food Bearer", 0.35, 0.7, 62, 1.60, (-140, 0, 30), (-130, 0, -24)), ("Goblin Thief", 1.30, 1.0, 74, 1.55, (-120, 0, 20), (40, 0, 20)), ("Goblin Scrapper", 2.05, 0.2, 66, 1.65, (50, 0, -20), (-130, 0, -20))):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=a, ArmL=b, LegR=(-56, 0, 0), LegL=(44, 0, 0), ShinL=(56, 0, 0), ShinR=(14, 0, 0), Jaw=(16, 0, 0)), lean=(18, 0), face=(yaw - 50, -6, 0))
    W.lava(t, 9, river=False)
    hour(t, "ember", ex=1.0, tint="#ff7a20")
    t.s.lamp((0.2, 1.9, 0.9), "#ff8a2c", 16, 0.4, hard=False)
    t.s.lamp((2.2, 2.8, 3.0), "#9a8cff", 7, 0.3)
    t.one, t.cell, t.hue = ((-0.55, 2.10, 0.4), 1.55), ((-0.95, 1.95, 0.2), 1.75, (2, 6)), ("#1c0616", "#6c1420", "#ff7a28")


@scene
def ObsidianWall(t):
    """The lava has cooled in the time it took him to run up."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.5, 1.15, 6.2), (0.0, 1.60, 0), 38, 0.05, 6.0
    for i, (x, h, w, a) in enumerate(((-0.35, 2.9, 0.85, -5), (-1.15, 2.45, 0.80, 7), (-1.95, 2.9, 0.85, -9), (0.45, 2.2, 0.72, 10), (-2.75, 2.2, 0.8, 4), (-0.75, 1.5, 0.7, 14), (-1.6, 1.3, 0.7, -12))):
        tn = F.turned(-24 + 8 * (i % 3)) @ F.about("z", a)
        S.box(t.s, (x, h * 0.47, -0.25 + 0.3 * (i > 4)), (w, h, w * 0.8), "void", tn, i, 3, "wet", shine=0.10, rough=0.16, relief=0.5, edge=1.0)
        S.box(t.s, np.array((x, h * 0.47, -0.25 + 0.3 * (i > 4))) + tn @ np.array((0, h * 0.5 + w * 0.12, 0)), (w * 0.62, w * 0.62, w * 0.55), "void", tn @ F.about("z", 45), i, 3, "wet", shine=0.10, rough=0.16, edge=1.0)
    for i in range(14):                                              # what still glows between the stones
        S.box(t.s, (-3.0 + 0.27 * i, t.rng.uniform(0.05, 1.7), 0.14 + t.rng.uniform(-0.05, 0.2)), (0.08, t.rng.uniform(0.4, 1.2), 0.08), "lava", F.about("z", t.rng.uniform(-24, 24)), i, 3, "light", glow=1.6, from_=0.1, to=0.8, cast=False)
    t.foe("Goblin Mace", (1.55, 0, 0.55), -58, 2.25, dict(ArmR=(-96, 0, 18), ForeR=(-14, 0, 0), ArmL=(-70, 0, 20), ForeL=(-40, 0, 0), LegR=(-34, 0, 0), LegL=(26, 0, 0), Jaw=(12, 0, 0)), lean=(8, 6), face=(-46, 2, 6))
    t.card(S.burst(128, 6, "light", 13, 0.14, 0.05), (0.18, 1.85, 0.75), 1.5, 14, 6, 1.2, gives=0.8)
    t.debris(26, (0.35, 1.7, 0.8), (0.4, 0.5, 0.6), (0.3, 1.6), 0.8, (0.04, 0.15), "void", 4)
    W.cave(t, 21, "basalt", "gold crystal", "#ff8a3a", light=14)
    hour(t, "cave", ex=1.12, dark="#140a38", rim="#c090ff", tint="#ff9040")
    t.s.lamp((-1.4, 0.3, 0.9), "#ff7a24", 14, 0.4, hard=False)
    t.s.lamp((-1.6, 3.4, 2.6), "#b8a4ff", 26, 0.4)
    t.one, t.cell, t.hue = ((-0.35, 1.75, 0.2), 1.45), ((-1.0, 1.75, 0), 1.50, (3,)), ("#1c0a20", "#b04a24", "#ffa040")


@scene
def Ashfall(t):
    """Ash in their eyes: they strike about them and see nothing."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.3, 1.0, 6.4), (0.0, 1.70, 0), 39, 0.05, 6.0
    t.foe("Trork Warrior", (-0.85, 0, 0.3), 24, 2.35, dict(ArmR=(-104, 0, 36), ForeR=(-84, 0, 0), ArmL=(-70, 0, 60), ForeL=(-20, 0, 0), LegL=(-22, 0, 6), LegR=(16, 0, -6), Jaw=(14, 0, 0)), lean=(10, -5), face=(14, 14, -8))
    t.foe("Goblin Guardian", (1.25, 0, -0.5), -24, 2.05, dict(ArmR=(-120, 0, 34), ForeR=(-96, 0, 0), ArmL=(-40, 0, 40), LegL=(-10, 0, 6), LegR=(18, 0, -6)), lean=(12, 6), face=(-18, 18, 8))
    t.model("Guest_Ash_Cloud", "Loop", 750, (0.1, 3.55, -0.5), F.turned(8), 1.25, 5, "cloth", middle=(0, 130, 0), glow=0.0)
    for i in range(13):
        t.card(S.puff(64, 60 + i, "basalt", 0.40, 0.95, count=11), (-2.9 + i * 0.48, 3.35 + 0.25 * math.sin(i * 2.1), -0.7 + 0.3 * (i % 3)), t.rng.uniform(1.0, 1.6), t.rng.uniform(-20, 20), 0, full=False, mat="cloth", cast=False)
    for i in range(120):                                             # flakes, a few still glowing
        k, hot = t.rng.uniform(0.02, 0.075), i % 6 == 0
        at = (t.rng.uniform(-2.8, 2.8), t.rng.uniform(0.1, 3.4), t.rng.uniform(-1.2, 2.6))
        if hot:
            t.spark(at, k * 0.8, "lava", t.rng.uniform(0.4, 0.8), 3.0)
        else:
            S.box(t.s, at, (k * 1.6, k * 0.35, k * 1.3), "marble" if i % 3 else "basalt", F.turned(t.rng.uniform(0, 90)) @ F.about("x", t.rng.uniform(-60, 60)), i, 6, "cloth", cast=False)
    W.lava(t, 14)
    hour(t, "mist", sky=[(-1, "#d88a58"), (0, "#d08a60"), (0.10, "#a07a74"), (0.30, "#6a6474"), (1, "#3c3c50")], ex=0.98, dark="#241430", rim="#ffb070", thick=0.07, tint="#ff8a40", clouds=0.6)
    t.s.lamp((0.6, 0.4, -2.2), "#ff7a2a", 26, 0.5, hard=False)
    t.s.lamp((-1.6, 2.6, 2.8), "#ffd8b8", 8, 0.3)
    t.one, t.cell, t.hue = ((-0.80, 1.85, 0.4), 1.05), ((-0.78, 1.90, 0.4), 0.98, (4, 6)), ("#241824", "#8a6a62", "#ffb080")


@scene
def LavaWolf(t):
    """It has climbed out of the lava, and the snow melts under it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.75, 0.75, 5.4), (0.15, 1.42, 0), 38, 0.05, 4.8
    t.model("Guest_Lava_Wolf", "Run", 200, (-0.15, 0.0, 0.15), F.turned(48), 1.95, 2, "light", dict(Head=(14, -8, 0)), None, "foot", glow=0.72, from_=0.30, to=0.96, relief=0.7, edge=0.7, gain=1.5, cast=True)
    for i, (x, z, h) in enumerate(((-0.95, -1.0, 2.0), (-0.35, -1.25, 2.5), (0.35, -1.15, 2.1), (0.95, -0.9, 1.7))):
        t.card(S.fire(96, 128, 50 + i, 5), (x, h * 0.42, z), h, 0, 0, 0.55, gives=0.3)
    S.box(t.s, (0.1, -0.02, 0.1), (3.6, 0.10, 2.8), "ember rock", F.turned(20), 3, 1, "light", glow=0.7, from_=0.34, to=0.96)
    for i in range(9):
        t.card(S.puff(64, 80 + i, "snow", 0.55, 1.0, thin=0.30), (t.rng.uniform(-2.2, 2.2), t.rng.uniform(0.15, 0.6), t.rng.uniform(-1.0, 1.4)), t.rng.uniform(0.5, 0.9), t.rng.uniform(-30, 30), 6, full=False, mat="cloth", cast=False)
    W.wood(t, "pine", 4, snow=True)
    hour(t, "night", ex=1.08, tint="#ff6a1c", seed=7)
    t.embers(50, (-2.2, 0.2, -1.0), (2.2, 3.0, 2.2))
    t.embers(50, (-2.8, 0.2, -2.0), (2.8, 3.2, 2.2), "snow", (0.8, 1.0), (0.012, 0.03), 0.8)
    t.s.lamp((0.3, 0.6, 1.3), "#ff7a24", 9, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.75, 1.55, 1.0), 0.98), ((0.70, 1.55, 1.0), 0.90, (2, 6)), ("#0a1238", "#24508c", "#ff7a30")


@scene
def Landslide(t):
    """The stones that kept a friend safe come down the slope at them."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.7, 0.75, 6.6), (0.0, 1.75, 0), 40, 0.05, 6.0
    rocks = ((-1.55, 2.55, -0.9, 1.55, 3), (0.35, 3.05, -1.6, 1.35, 5), (-0.25, 1.55, -0.1, 1.25, 7), (1.75, 2.35, -1.9, 1.2, 9), (-2.35, 1.10, 0.0, 1.0, 11), (-0.95, 3.65, -2.2, 1.2, 13), (1.15, 1.25, -0.8, 0.8, 15))
    for x, y, z, k, sd in rocks:
        tn = F.turned(sd * 37) @ F.about("x", sd * 23) @ F.about("z", sd * 11)
        S.box(t.s, (x, y, z), (k, k * 0.86, k * 0.92), "warm rock", tn, sd, 5, "stone", edge=0.9)
        S.box(t.s, (x, y, z), (k * 0.80, k * 1.06, k * 0.76), "warm rock", tn @ F.turned(31), sd + 1, 5, "stone", edge=0.9)
        S.box(t.s, np.array((x, y, z)) + tn @ np.array((0, k * 0.44, 0)), (k * 0.78, k * 0.16, k * 0.72), "moss", tn, sd, 5, "ground")
    for i in range(20):
        t.card(S.puff(64, 90 + i, "warm", 0.42, 1.0, thin=0.0 if i % 3 else 0.2), (t.rng.uniform(-3.0, 2.4), t.rng.uniform(0.0, 0.8) + 0.5 * (i % 4 == 0), t.rng.uniform(-2.2, 0.3)), t.rng.uniform(0.7, 1.4), t.rng.uniform(-30, 30), 5, full=False, mat="cloth", cast=False)
    t.debris(44, (-0.4, 1.9, -0.6), (0.4, 0.35, 0.6), (0.3, 3.0), 1.0, (0.05, 0.20), "warm rock", 6)
    for n, x, z, yaw, h, a, b in (("Goblin Scrapper", 0.95, 1.5, 34, 1.55, (-150, 0, 34), (40, 0, 24)), ("Goblin Guardian", 2.05, 0.9, 28, 1.75, (-140, 0, 30), (-30, 0, 30))):
        t.foe(n, (x, 0.0, z), yaw, h, dict(ArmR=a, ArmL=b, LegR=(-58, 0, 0), LegL=(44, 0, 0), ShinL=(56, 0, 0), ShinR=(14, 0, 0), Jaw=(16, 0, 0)), lean=(18, 0), face=(yaw - 22, -4, 0))
    W.canyon(t, 23)
    hour(t, "gold", ex=1.0, sat=1.15, sun=(-0.8, 0.55, -0.25))
    t.s.lamp((0.6, 2.4, 2.8), "#ffe2b8", 8, 0.3)
    t.one, t.cell, t.hue = ((-0.6, 2.2, -0.3), 1.45), ((-0.5, 2.15, -0.4), 1.55, (5,)), ("#1c2450", "#c89858", "#ffe0a0")


@scene
def StandingStones(t):
    """Three old faces of stone have moved up, and stand before her."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.85, 6.6), (0.0, 1.72, 0), 39, 0.05, 6.2
    t.hero("Yarrow", 2, (0.05, 0.0, 1.0), 6, "victory", 300, turns={"R-Arm": (0, 0, -34)}, size=0.94, face=(4, -4, 0), cape=(14, 10, 6))
    for i, (x, z, h, yaw) in enumerate(((-1.55, -0.25, 2.95, 20), (1.62, -0.35, 2.75, -20), (0.05, -1.30, 3.95, 2))):
        tn = F.turned(yaw) @ F.about("z", (3, -4, 1)[i])
        w = 1.12
        S.box(t.s, (x, h * 0.5, z), (w, h, 0.9), "rock", tn, i, 3, "stone", edge=1.0)
        S.box(t.s, (x, 0.22, z), (w * 1.28, 0.5, 1.15), "mossy brick", tn, i, 3, "stone")
        S.box(t.s, np.array((x, h, z)) + tn @ np.array((0, 0.05, 0)), (w * 1.04, 0.16, 0.94), "moss", tn, i, 3, "ground")
        f = np.array((x, h * 0.70, z)) + tn @ np.array((0, 0, 0.47))
        S.box(t.s, f + tn @ np.array((0, 0.26, 0.02)), (w * 0.96, 0.22, 0.16), "rock", tn, i, 3, "stone")
        S.box(t.s, f + tn @ np.array((0, -0.14, 0.05)), (0.22, 0.56, 0.22), "rock", tn, i, 3, "stone")
        S.box(t.s, f + tn @ np.array((0, -0.56, 0.02)), (0.56, 0.10, 0.08), "basalt", tn, i, 3, "stone")
        for sx in (-1, 1):
            S.box(t.s, f + tn @ np.array((sx * 0.27, 0.05, 0.01)), (0.24, 0.15, 0.07), "gold", tn, i, 3, "light", glow=3.2, from_=0.1, to=0.6)
        t.s.lamp(f + tn @ np.array((0, 0.05, 0.4)), "#ffc850", 3.2, 0.1, 2.6)
        for q in range(3):
            S.box(t.s, np.array((x, h * 0.32 - 0.24 * q, z)) + tn @ np.array((0, 0, 0.452)), (0.10 + 0.14 * (q % 2), 0.10, 0.03), "gold", tn, q, 3, "light", glow=1.5, from_=0.1, to=0.6)
    W.meadow(t, 10, "dusk grass", hill=0.7, flowers="violet")
    hour(t, "dawn", ex=1.06, thick=0.07)
    t.embers(34, (-2.6, 0.2, -1.5), (2.6, 3.4, 2.2), "gold", (0.6, 1.0), (0.012, 0.03), 4.0)
    t.s.lamp((-0.7, 2.4, 3.0), "#ffe0d0", 6, 0.3)
    t.one, t.cell, t.hue = ((0.0, 2.55, -1.2), 1.30), ((0.0, 2.62, -1.1), 0.95, (3,)), ("#201848", "#7a6a9c", "#ffd080")


@scene
def StoneFists(t):
    """Two fists of stone, and a small mage behind them who means it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 0.75, 5.4), (0.0, 1.55, 0), 40, 0.05, 4.2
    def fist(at, turn, k, sd):
        at = np.asarray(at, float)
        put = lambda x, y, z, size, what, tilt=None, mat="stone", **o: S.box(t.s, at + turn @ np.array((x, y, z)) * k, np.asarray(size) * k, what, turn if tilt is None else turn @ tilt, sd, 5, mat, **o)
        put(0, 0.02, 0, (1.02, 0.86, 0.56), "rock", edge=1.0)                                          # the back of the hand
        for i in range(4):                                           # four fingers, bent: the knuckle and what lies under it
            x = -0.39 + 0.26 * i
            put(x, 0.21, 0.40 + 0.03 * (i in (1, 2)), (0.225, 0.42, 0.34), "boulder", F.about("x", 6 * (i - 1.5)), edge=1.3)
            put(x, -0.22, 0.32, (0.215, 0.38, 0.36), "pale boulder", edge=1.3)
        put(-0.05, -0.33, 0.50, (0.66, 0.24, 0.24), "boulder", F.about("z", 10), edge=1.3)               # the thumb over them
        put(0.0, 0.46, -0.02, (0.94, 0.07, 0.46), "moss", mat="ground")
        for i in range(3):
            put(-0.26 + 0.26 * i, 0.455, 0.02, (0.05, 0.08, 0.40), "lava", mat="light", glow=1.8, from_=0.1, to=0.8)
        put(0, 0, -0.50, (0.80, 0.70, 0.5), "warm rock", edge=1.0)
        for i in range(3):
            put(0, 0, -0.90 - 0.42 * i, (0.72 - 0.1 * i, 0.62 - 0.08 * i, 0.34), "rock", F.about("z", 12 * i), edge=1.0)
    fist((1.18, 1.32, 1.55), F.turned(8) @ F.about("x", -4) @ F.about("z", -8), 1.32, 3)
    fist((-1.15, 1.92, 0.55), F.turned(12) @ F.about("x", -6) @ F.about("z", 12), 1.28, 8)
    t.hero("Quince", 1, (0.05, 0.02, -1.25), 2, "attack", 200, lean=(12, 0), size=1.18, face=(2, 2, 0), hold=[])
    t.debris(26, (0.0, 1.4, 0.4), (0.0, 0.3, 0.8), (0.6, 2.6), 1.1, (0.04, 0.13), "rock", 6)
    for i in range(6):
        t.card(S.puff(64, 120 + i, "warm", 0.45, 1.0, thin=0.2), (t.rng.uniform(-2.2, 2.2), t.rng.uniform(0.0, 0.5), t.rng.uniform(-1.4, 0.6)), t.rng.uniform(0.6, 1.0), 0, 5, full=False, mat="cloth", cast=False)
    W.temple(t, 31, "sandstone", "sand")
    hour(t, "gold", ex=1.0, sun=(-0.7, 0.6, 0.15), sat=1.12)
    t.one, t.cell, t.hue = ((0.55, 1.45, 1.4), 1.12), ((1.18, 1.36, 1.6), 0.80, (5,)), ("#1c2250", "#a87c4c", "#ffd890")


@scene
def EarthArmor(t):
    """Slabs of old stone close round a friend."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 0.95, 5.6), (0.0, 1.55, 0), 40, 0.05, 5.2
    t.hero("Linnet", 1, (0.0, 0.0, -0.1), 10, "guard", 300, size=1.08, face=(8, -2, 0))
    for i in range(7):                                               # a broken shell of slabs, open toward us
        a = math.radians(-128 + i * 256 / 6 + 90)
        for j in range(2):
            y, r = 0.80 + 1.12 * j, 1.28 - 0.10 * j
            at = np.array((math.cos(a) * r, y + 0.10 * math.sin(i * 2.4 + j), -math.sin(a) * r * 0.9))
            if at[2] > 0.95 or (abs(at[0]) < 0.62 and at[2] > 0):
                continue
            tn = F.turned(90 - math.degrees(-a)) @ F.about("x", (5, -9)[j]) @ F.about("z", 7 * math.sin(i * 3.1 + j))
            S.box(t.s, at, (0.88, 0.98 - 0.1 * j, 0.26), "mossy brick" if (i + j) % 3 else "rock", tn, i, 3, "stone", edge=1.0)
            S.box(t.s, at + tn @ np.array((0, 0.05, 0.14)), (0.5, 0.09, 0.02), "lava", tn @ F.about("z", 24 * (-1) ** i), i, 3, "light", glow=2.0, from_=0.1, to=0.8)
            S.box(t.s, at + tn @ np.array((0, 0.52 - 0.05 * j, 0)), (0.80, 0.10, 0.28), "moss", tn, i, 3, "ground")
    t.debris(22, (0, 0.5, 0), (0, 0.6, 0.3), (0.9, 2.3), 1.2, (0.05, 0.16), "rock", 9)
    t.card(S.ring(160, 4, "gold", 0.84, 0.07, 18), (0, 0.04, 0.0), 3.6, 0, 1, 1.4, face=(0, 1, 0.001), gives=0.8)
    W.wood(t, "oak", 7, top="meadow", grass="grass", near=4)
    hour(t, "gold", ex=1.04, sat=1.12)
    t.embers(30, (-2.0, 0.2, -1.0), (2.0, 3.0, 2.0), "gold", (0.5, 1.0), (0.012, 0.035), 3.0)
    t.s.lamp((0.0, 0.5, 0.9), "#ffb04a", 5, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0, 1.62, 0), 1.18), ((0, 1.50, 0), 1.45, (2, 3)), ("#1c2a30", "#5a7a3a", "#ffe08a")


@scene
def BlackHole(t):
    """A hole in the air, and everything goes to it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.0, 6.4), (0.0, 1.85, 0), 39, 0.05, 6.2
    c = np.array((0.15, 2.15, -0.6))
    _hole(t, c, 1.12)
    for n, at, yaw, h, lean, a, b, f in (("Goblin Thief", (-1.75, 1.35, 0.5), 62, 1.8, (62, 24), (-150, 0, 24), (-170, 0, -20), (30, 0, -34)), ("Trork Doctor Witch", (1.80, 1.25, 0.1), -70, 2.05, (58, -30), (-160, 0, 30), (-140, 0, -20), (-30, 0, 34))):
        t.foe(n, at, yaw, h, dict(ArmR=a, ArmL=b, LegR=(30, 0, -14), LegL=(10, 0, 16), ShinR=(24, 0, 0), ShinL=(34, 0, 0), Jaw=(16, 0, 0)), lean=lean, foot=False, face=f)
    for i in range(46):                                              # what the ground was made of, on its way in
        a, r = i * 2.4, 1.25 + 0.052 * i
        k = 0.05 + 0.012 * (i % 9) + 0.004 * i
        S.box(t.s, c + (math.cos(a) * r * 1.15, math.sin(a) * r * 0.72 - 0.004 * i * r, 0.4 * math.sin(a * 0.7)), (k * 1.2, k, k), "void stone" if i % 3 else "tile", F.turned(i * 37) @ F.about("x", i * 53), i, 5, "stone")
    W.temple(t, 41, "void brick", "void brick")
    hour(t, "void", ex=1.1, seed=5)
    t.s.lamp(c + (0, 0, 1.6), "#b05cff", 26, 0.5, hard=False)
    t.one, t.cell, t.hue = ((0.15, 2.15, -0.5), 1.45), ((0.15, 2.15, -0.5), 1.35, (2, 6)), ("#0c0426", "#4a1c8c", "#c070ff")


def _hole(t, c, k=1.0, layer=2, tilt=0.0, seed=3):
    """The void as this game draws it: a dark heart, a lit rim, arms of light that turn in."""
    n = 192
    key = ("hole", n, seed)
    if key not in S._TILES:
        y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
        dx, dy = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2)
        r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
        arm = 0.5 + 0.5 * np.cos(3 * a + 7.5 * np.log(np.maximum(r, 0.05)) + 1.0)
        fine = S.cloudy(a * 5 + 20, r * 16 - a * 2.5, seed)
        rim = np.clip(1.25 - np.abs(r - 0.42) / 0.085, 0, 1.2)
        heat = np.maximum(rim, (arm ** 1.6 * 0.95 + 0.25 * fine) * np.clip((1.0 - r) / 0.55, 0, 1) ** 0.7 * (r > 0.42))
        core = r < 0.41
        v = np.where(core, 0.02 + 0.10 * np.clip((r - 0.22) / 0.19, 0, 1) * fine, 0.16 + 0.84 * np.clip(heat, 0, 1) ** 0.9)
        seen = core | (heat > 0.24)
        S._TILES[key] = np.ascontiguousarray(np.dstack([S.tone("violet", S.quant(v, 13)), np.where(seen, 255, 0)]).clip(0, 255).astype(np.uint8))
    t.card(S._TILES[key], c, 3.4 * k, tilt, layer, 1.5, gives=0.6, from_=0.12, to=0.8)


@scene
def Sinkhole(t):
    """The ground opens and brings the archer from the back to the front."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 2.6, 5.6), (0.0, 0.85, -0.2), 42, 0.05, 5.0
    t.model("Moment_Is_Pit", "Loop", 600, (0.0, 0.03, -0.35), F.turned(10), 1.75, 2, "light", middle="foot", glow=1.4, from_=0.30, to=0.9)
    for i, (r, k) in enumerate(((1.9, 1.0), (2.6, 0.8))):
        t.card(S.ring(192, 8 + i, "violet", 0.86, 0.06, 0, 11, 0.42), (0, 0.05 + 0.01 * i, -0.35), r * 2, 0, 1, 1.0 * k, face=(0, 1, 0.001), gives=0.3)
    t.foe("Skeleton Archer", (-0.25, 0.95, 0.15), -8, 2.15, dict(ArmR=(-162, 0, 30), ForeR=(-20, 0, 0), ArmL=(-120, 0, -30), ForeL=(-20, 0, 0), LegR=(-20, 0, -4), LegL=(22, 0, 6), Jaw=(16, 0, 0)), lean=(20, -16), foot=False, face=(-4, -24, -10))
    for i in range(40):
        a, r = t.rng.uniform(0, 6.283), t.rng.uniform(1.2, 2.9)
        k = t.rng.uniform(0.08, 0.30)
        S.box(t.s, (math.cos(a) * r, 0.1 + t.rng.uniform(0, 0.9) * (2.9 - r) * 0.5, -0.35 + math.sin(a) * r * 0.9), (k * 1.2, k * 0.8, k), "rock" if i % 3 else "void stone", F.turned(i * 37) @ F.about("x", t.rng.uniform(-40, 40)) @ F.about("z", t.rng.uniform(-40, 40)), i, 5, "stone")
    W.wood(t, "autumn", 9, top="dry grass", grass="autumn", near=3)
    hour(t, "dusk", ex=1.05, sun=(-0.6, 0.5, -0.5))
    t.s.lamp((0.0, 0.4, 0.4), "#b060ff", 16, 0.4, hard=False)
    t.one, t.cell, t.hue = ((-0.2, 1.15, 0.1), 1.25), ((0.0, 0.75, -0.2), 1.60, (2, 4, 1)), ("#1a0a2e", "#5a2c6a", "#c070ff")


@scene
def HungryDark(t):
    """Seen from inside: the dark opens its teeth, and a ghoul is what it sees."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.2), (0.0, 1.62, 0), 44, 0.045, 5.4
    for i in range(17):                                              # two rows of teeth and the gums they stand in
        x = -2.4 + i * 0.30
        e = abs(x) / 2.4
        for s in (1, -1):
            y = 1.62 + s * (1.55 - 0.72 * e ** 2.2)
            h = (0.62 if i % 2 else 0.86) * (1 - 0.35 * e) * (1.0 if s > 0 else 0.86)
            tn = F.about("z", (-10 * x) * s) @ F.about("x", 8 * s)
            S.box(t.s, (x, y - s * h * 0.36, 1.35), (0.24, h, 0.22), "bone", tn, i, 5, "stone", edge=1.0, shine=0.07, rough=0.35)
            S.box(t.s, np.array((x, y - s * h * 0.36, 1.35)) - tn @ np.array((0, s * h * 0.52, 0)), (0.17, 0.17, 0.16), "bone", tn @ F.about("z", 45), i, 5, "stone", edge=1.0)
            S.box(t.s, (x, y + s * 0.18, 1.35), (0.36, 0.50, 0.44), "void", tn, i, 5, "wet", shine=0.08, rough=0.2)
            S.box(t.s, (x, y + s * 0.02, 1.60), (0.30, 0.10, 0.10), "crystal", tn, i, 5, "light", glow=0.5, from_=0.2, to=0.9)
    for s in (1, -1):
        for x in np.linspace(-3.0, 3.0, 9):
            S.box(t.s, (x, 1.62 + s * 2.15, 1.5), (0.9, 0.9, 0.7), "void", F.about("z", 12 * x), 3, 5, "wet", shine=0.06, rough=0.25)
    t.foe("Ghoul", (0.05, 0.10, -1.35), 0, 2.15, dict(ArmR=(-150, 0, 40), ForeR=(-20, 0, 0), ArmL=(-140, 0, -40), ForeL=(-26, 0, 0), LegL=(-30, 0, 6), LegR=(26, 0, -6)), lean=(-14, 5), face=(0, -4, 4))
    W.graves(t, 27)
    hour(t, "aurora", ex=1.1, dark="#0c0428", rim="#c890ff", near=3.0)
    t.s.lamp((0.0, 1.6, 0.35), "#a24cff", 12, 0.4, hard=False)
    t.s.lamp((0.0, 1.7, 3.2), "#c89aff", 5, 0.5, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.62, 0.6), 1.55), ((0.0, 1.62, 1.3), 1.70, (5, 4)), ("#06021a", "#6a24b0", "#e0a0ff")


@scene
def Weightless(t):
    """Nothing holds them down, and an axe is no use to somebody upside down."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.0, 6.4), (0.0, 1.78, 0), 40, 0.05, 6.0
    for n, at, yaw, h, lean, a, b, f in (("Goblin Mace", (-0.95, 2.15, 0.4), 24, 2.15, (6, 158), (-20, 0, -120), (-30, 0, 100), (14, 0, 164)), ("Goblin Food Bearer", (1.30, 1.55, 0.1), -30, 1.9, (-30, -40), (-60, 0, -80), (-70, 0, 80), (-18, -4, -30))):
        t.foe(n, at, yaw, h, dict(ArmR=a, ArmL=b, ForeR=(-24, 0, 0), ForeL=(-24, 0, 0), LegR=(-40, 0, -14), LegL=(24, 0, 16), ShinR=(44, 0, 0), ShinL=(34, 0, 0), Jaw=(14, 0, 0)), lean=lean, foot=False, face=f)
    for i in range(15):
        k = t.rng.uniform(0.16, 0.46)
        at = np.array((t.rng.uniform(-2.7, 2.7), t.rng.uniform(0.35, 3.6), t.rng.uniform(-1.8, 0.9)))
        tn = F.turned(i * 37) @ F.about("x", t.rng.uniform(-50, 50)) @ F.about("z", t.rng.uniform(-50, 50))
        S.box(t.s, at, (k * 1.2, k, k), "soil" if i % 2 else "rock", tn, i, 5, "stone", edge=0.9)
        if i % 2:
            S.box(t.s, at + tn @ np.array((0, k * 0.53, 0)), (k * 1.22, k * 0.14, k * 1.02), "meadow", tn, i, 5, "ground")
        S.box(t.s, at - tn @ np.array((0, k * 0.56, 0)), (k * 0.7, k * 0.08, k * 0.6), "crystal", tn, i, 5, "light", glow=1.4, from_=0.1, to=0.8)
    for i in range(3):
        t.card(S.ring(192, 12 + i, "violet", 0.86, 0.05, 12 if i == 1 else 0, 11, 0.0 if i == 1 else 0.35), (0, 0.05 + 0.01 * i, 0), 2.6 + 1.4 * i, 0, 1, 1.1, face=(0, 1, 0.001), gives=0.5)
    t.embers(60, (-2.6, 0.1, -1.6), (2.6, 3.6, 2.0), "violet", (0.55, 0.95), (0.014, 0.04), 4.0)
    W.meadow(t, 13, hill=0.9)
    hour(t, "dawn", ex=1.04, sat=1.12)
    t.s.lamp((0.0, 0.3, 0.6), "#b070ff", 14, 0.4, hard=False)
    t.one, t.cell, t.hue = ((-0.90, 2.15, 0.4), 1.22), ((-0.90, 2.15, 0.4), 1.22, (4,)), ("#201450", "#7a5ab8", "#d8a8ff")


@scene
def Inferno(t):
    """He has set everything on fire, and stands in the middle of it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.65, 6.4), (0.0, 1.78, 0), 40, 0.05, 6.4
    t.hero("Quince", 3, (0.0, 0.0, 0.0), 6, "victory", 300, turns={"R-Arm": (0, 0, -40)}, size=1.20, face=(4, 0, 0), cape=(-30, -24, -12))
    for ring_, (r, n, h, g) in enumerate(((3.1, 13, 3.6, 0.60), (2.2, 9, 2.4, 0.62))):
        for i in range(n):
            a = math.radians(200 - i * 220 / (n - 1))
            hh = h * t.rng.uniform(0.75, 1.2)
            t.card(S.fire(96, 128, 60 + i + 20 * ring_, 6), (math.cos(a) * r, hh * 0.44, -math.sin(a) * r * 0.75 - 0.3), hh, 0, 0 if ring_ == 0 else 0, g, gives=0.35)
    for i in range(7):                                               # and some before him, low
        t.card(S.fire(96, 96, 95 + i, 5), (-2.4 + 0.8 * i, 0.30, 1.8 + 0.2 * math.sin(i * 2)), t.rng.uniform(0.7, 1.05), 0, 7, 0.55, gives=0.2)
    t.card(S.ring(192, 5, "lava", 0.86, 0.08, 20), (0, 0.05, 0), 3.0, 0, 1, 1.6, face=(0, 1, 0.001), gives=0.6)
    W.keep(t, 33, torches=False, gate=False)
    hour(t, "ember", ex=1.0, tint="#ff7a20")
    t.embers(110, (-3.2, 0.2, -1.6), (3.2, 4.2, 2.6))
    t.s.lamp((0.0, 0.7, 1.3), "#ff8a2c", 12, 0.4, hard=False)
    t.one, t.cell, t.hue = ((0.0, 1.75, 0), 1.30), ((0.0, 1.55, 0), 1.65, (2, 0, 6, 7)), ("#1a0410", "#8c1c10", "#ffb040")


@scene
def EndlessFire(t):
    """It rains on him, and he burns on."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.35, 0.85, 5.8), (0.0, 1.72, 0), 39, 0.05, 5.7
    t.foe("Skeleton Archer", (0.0, 0.0, 0.0), 14, 2.35, dict(ArmR=(-20, 0, -34), ForeR=(-62, 0, 0), ArmL=(-24, 0, 30), ForeL=(-70, 0, 0), LegL=(-20, 0, 4), LegR=(20, 0, -4), Jaw=(18, 0, 0)), lean=(4, 0), face=(10, -10, 0))
    for i, (x, y, z, h, r, sd) in enumerate(((0.0, 1.95, -0.5, 4.0, 0, 5), (-0.62, 1.20, 0.30, 1.7, 10, 7), (0.66, 1.25, 0.25, 1.8, -10, 9), (0.05, 2.95, 0.05, 1.5, 0, 11), (-0.25, 0.45, 0.50, 1.0, 0, 13), (0.35, 0.42, 0.55, 0.9, 0, 15))):
        t.card(S.fire(96, 128, sd, 6 if i == 0 else 4), (x, y, z), h, r, 0 if i == 0 else 6, 0.62, gives=0.5)
    for i in range(130):                                             # the rain, slanting, and where it meets him it is steam
        at = np.array((t.rng.uniform(-3.2, 3.2), t.rng.uniform(0.0, 4.2), t.rng.uniform(-2.5, 2.8)))
        S.box(t.s, at, (0.012, t.rng.uniform(0.25, 0.6), 0.012), "ice", F.about("z", -14), i, 6, "light", glow=0.9, from_=0.0, to=0.5, cast=False, gives=0.0)
    for i in range(5):                                               # steam goes up beside the flame
        t.card(S.puff(64, 140 + i, "storm", 0.30, 0.86, count=8), ((-1.35, 1.40, -1.05, 1.15, 1.62)[i], (2.35, 2.55, 3.05, 3.20, 1.95)[i], -0.9), (0.62, 0.70, 0.46, 0.42, 0.40)[i], 40 * i, 0, full=False, mat="cloth", cast=False, leak=0.4)
    S.box(t.s, (0, -0.02, -0.5), (26, 0.06, 10), "tile", None, 2, 1, "wet", rough=0.12, shine=0.10)
    W.graves(t, 36)
    hour(t, "storm", ex=1.1, tint="#ff7a24")
    t.embers(30, (-1.6, 0.4, -0.8), (1.6, 3.6, 1.6))
    t.s.lamp((0.0, 1.7, 1.0), "#ff8a2c", 12, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.0, 2.0, 0.2), 1.10), ((0.0, 2.05, 0.2), 1.15, (4, 0, 6)), ("#0c1c2c", "#1f5a6c", "#ff8030")


@scene
def HomeFire(t):
    """A fire of the camp's kind: it hurts them, and it warms a friend."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 1.05, 5.8), (0.0, 1.35, 0), 40, 0.05, 5.6
    for a in range(5):
        S.box(t.s, (0.25, 0.12, 0.45), (0.20, 0.20, 1.25), "bark", F.turned(a * 36), a, 1)
    for i in range(9):
        a = i / 9 * 6.283
        S.box(t.s, (0.25 + math.cos(a) * 0.82, 0.12, 0.45 + math.sin(a) * 0.72), (0.34, 0.28, 0.30), "rock", F.turned(i * 40), i, 1, "stone")
    t.card(S.fire(96, 128, 17, 5), (0.25, 1.05, 0.45), 2.0, 0, 2, 0.75, gives=0.9)
    t.card(S.fire(64, 80, 23, 3, "mint"), (0.25, 0.62, 0.80), 0.95, 0, 2, 0.8, gives=0.5)
    t.hero("Quince", 1, (-1.35, -0.40, 0.05), 58, None, turns={"R-Thigh": (-88, 0, -6), "L-Thigh": (-84, 0, 8), "R-Calf": (78, 0, 0), "L-Calf": (70, 0, 0), "R-Arm": (-40, 0, 0), "L-Arm": (-54, 0, 0)}, hold=[], size=1.08, face=(48, 6, 0))
    t.hero("Barnaby", 1, (1.72, -0.40, -0.05), -56, None, turns={"R-Thigh": (-80, 0, -8), "L-Thigh": (-86, 0, 8), "R-Calf": (74, 0, 0), "L-Calf": (80, 0, 0), "R-Arm": (10, 0, 0), "L-Arm": (-26, 0, 0)}, hold=[], size=1.05, face=(-44, 4, 0))
    for x, z, a in ((-1.45, 0.0, 20), (1.80, -0.1, -20)):
        S.box(t.s, (x, 0.22, z), (0.62, 0.42, 1.3), "bark", F.turned(a + 60), 3, 1)
    m = S.fire(48, 64, 5, 1, "mint")
    for i in range(26):                                              # warmth that goes to a friend: green sparks on a curve
        k = i / 25
        at = (0.35 + 1.25 * k, 1.35 + 1.1 * math.sin(k * 2.6) - 0.2 * k, 0.55 - 0.3 * k)
        t.spark(np.array(at) + t.rng.normal(0, 0.05, 3), 0.028 + 0.03 * math.sin(k * 3.14), "mint", 0.75, 4.0)
    W.camp(t, 13, fire=False)
    hour(t, "violet", ex=1.08, tint="#ff9040")
    t.embers(34, (-0.8, 0.6, -0.4), (1.2, 3.4, 1.2))
    t.s.lamp((0.25, 1.0, 0.9), "#ff9a3c", 20, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.25, 1.05, 0.5), 1.00), ((0.25, 0.92, 0.5), 1.05, (2, 1)), ("#120a30", "#4c3a86", "#ff9a40")


@scene
def Ablaze(t):
    """He is on fire himself, and he likes it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.35, 4.7), (0.0, 1.74, 0), 40, 0.05, 4.5
    b = t.hero("Quince", 3, (0.0, -0.15, 0.0), 10, None, turns={"R-Arm": (-30, 0, -72), "L-Arm": (-30, 0, 72), "R-Forearm": (-62, 0, 0), "L-Forearm": (-62, 0, 0)}, hold=[], size=1.10, face=(8, -2, -4), lean=(4, 0), cape=(-34, -30, -20))
    for hand, sd in (("R-Hand", 3), ("L-Hand", 8)):
        p = b[hand]
        t.card(S.fire(96, 128, sd, 4), p + (-0.24 if hand == "R-Hand" else 0.24, 0.32, 0.10), 0.92, 12 if hand == "R-Hand" else -12, 6, 0.70, gives=0.7)
        t.s.lamp(p + (0, 0.4, 0.5), "#ff8a2c", 5, 0.15, hard=False)
    for i, (x, y, z, h, r, sd) in enumerate(((0.0, 1.95, -0.62, 3.6, 0, 21), (-0.55, 2.2, -0.45, 2.2, 14, 24), (0.62, 2.25, -0.45, 2.2, -14, 27), (-0.30, 0.95, 0.40, 0.8, 6, 31), (0.36, 0.88, 0.40, 0.7, -6, 33), (0.18, 2.86, -0.1, 1.0, -8, 35))):
        t.card(S.fire(96, 128, sd, 5), (x, y, z), h, r, 0 if i < 3 else 6, 0.60, gives=0.35)
    W.temple(t, 52, "warm brick", "tile")
    hour(t, "night", ex=1.02, tint="#ff7420", seed=9)
    t.embers(80, (-1.9, 0.6, -1.2), (1.9, 3.6, 1.8))
    t.one, t.cell, t.hue = ((0.0, 1.95, 0.1), 0.98), ((0.0, 2.10, 0.1), 0.86, (2, 0, 6)), ("#0c1040", "#2a4c94", "#ff8a30")


@scene
def TwinFlame(t):
    """Two balls of fire over still water, and each has its likeness under it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.95, 6.2), (0.0, 1.45, 0), 39, 0.05, 5.2
    a, b = np.array((-0.50, 0.10, 0.86)), np.array((0.62, 0.16, 0.78))
    for at, d, k, sd in (((-0.92, 2.15, 0.7), a, 1.12, 3), ((0.95, 1.55, 1.2), b, 1.02, 9)):
        t.model("Cast_Fire", "Fly", 60 + sd * 20, at, toward(d, sd * 9), k, 5, "light", middle="mid", glow=0.75, from_=0.2, to=0.95, relief=0.3)
        t.trail(np.array(at) - d * 0.1, d, 2.6, 0.85, "lava", sd, 9, 0.8, 6, 3)
        t.s.lamp(np.array(at) + (0, -0.1, 0.4), "#ff8a2c", 14, 0.25, hard=False)
    n = 40                                                          # the threads that hold them together: a double curl
    for s in (0, math.pi):
        for i in range(n):
            k = i / (n - 1)
            t.spark((-1.7 + 3.4 * k, 1.85 + 0.62 * math.sin(k * 9 + s), -0.3 + 0.62 * math.cos(k * 9 + s)), 0.05 * math.sin(k * 3.14) + 0.012, "lava", 0.85, 3.0)
    S.box(t.s, (0, -0.1, -5.0), (34, 0.2, 17), "water", None, 1, 1, "wet", rough=0.07, shine=0.30, relief=0.18, tint=(0.35, 0.45, 0.7), edge=0.0)
    W.snowfield_peaks(t, 17, cap="slate", trees="pine")
    hour(t, "violet", ex=1.08, tint="#ff7a20")
    t.embers(50, (-2.8, 0.2, -1.5), (2.8, 3.6, 2.2))
    t.one, t.cell, t.hue = ((0.0, 1.85, 0.9), 1.45), ((0.02, 1.85, 0.9), 1.42, (5, 6)), ("#140a34", "#5a3a8c")


@scene
def Blast(t):
    """What hits one splashes over whoever stands beside him: fire to the left, frost to the right."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 6.2), (0.0, 1.62, 0), 40, 0.05, 6.0
    t.foe("Trork Warrior", (0.0, 0.0, 0.0), 0, 2.4, dict(ArmR=(-40, 0, -86), ForeR=(-30, 0, 0), ArmL=(-40, 0, 86), ForeL=(-30, 0, 0), LegL=(-10, 0, 10), LegR=(-10, 0, -10), Jaw=(20, 0, 0)), lean=(-10, 0), face=(0, -10, 0))
    for sx, ramp, sd in ((-1, "lava", 3), (1, "ice", 7)):
        for i, (k, g) in enumerate(((5.2, 0.55), (3.6, 0.75))):
            b = S.burst(192, sd + i, ramp, 17 + 4 * i, 0.30, 0.055)
            key = ("half", sd, i, ramp)
            if key not in S._TILES:
                h = b.copy()
                (h[:, 96:] if sx < 0 else h[:, :96])[..., 3] = 0
                S._TILES[key] = np.ascontiguousarray(h)
            t.card(S._TILES[key], (0.0, 1.45, -0.65 + 0.12 * i), k, 0, 0, g, gives=0.5)
        for i in range(8):
            a = math.radians(-20 + 24 * i)
            t.card(S.puff(64, 160 + i + 9 * sd, ramp, 0.35, 1.0, count=8), (sx * (0.75 + 0.75 * math.cos(a)), 1.25 + 0.95 * math.sin(a), 0.35 + 0.1 * (i % 3)), 0.55 + 0.25 * (i % 2), 20 * i, 6, 0.5, gives=0.2)
        for i in range(30):
            d = np.array((sx * t.rng.uniform(0.2, 1.0), t.rng.uniform(-0.3, 1.0), t.rng.uniform(-0.2, 0.7)))
            d /= np.linalg.norm(d)
            t.spark(np.array((0, 1.35, 0.3)) + d * t.rng.uniform(0.9, 2.8), t.rng.uniform(0.03, 0.13), ramp, t.rng.uniform(0.5, 0.95), 2.0)
        t.s.lamp((0.9 * sx, 1.5, 1.0), "#ff8a2c" if sx < 0 else "#5ac0ff", 14, 0.3, hard=False)
    for n, x, yaw, tint in (("Goblin Scrapper", -2.05, 40, None), ("Goblin Thief", 2.05, -40, None)):
        t.foe(n, (x, 0, -0.35), yaw, 1.85, dict(ArmR=(-120, 0, 40), ForeR=(-60, 0, 0), ArmL=(-120, 0, -40), ForeL=(-60, 0, 0), LegL=(-16, 0, 6), LegR=(14, 0, -6)), lean=(-20, 0), face=(yaw * 0.7, -6, 0))
    W.temple(t, 61, "dark brick", "tile")
    hour(t, "violet", ex=1.05, seed=2)
    t.one, t.cell, t.hue = ((0.0, 1.65, 0.3), 1.40), ((0.0, 1.45, 0.3), 1.70, (6, 0)), ("#120a2c", "#3a3070")


@scene
def SpreadingFire(t):
    """One goes out, and his fire leaps to the next."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 6.4), (0.0, 1.55, 0), 40, 0.05, 6.0
    t.foe("Goblin Scrapper", (-1.75, 0.0, 0.1), 70, 1.9, dict(ArmR=(-20, 0, -40), ArmL=(-30, 0, 60), LegR=(-10, 0, -8), LegL=(-30, 0, 8)), lean=(-84, 0), tint=(0.35, 0.30, 0.30))
    t.foe("Goblin Food Bearer", (1.55, 0.0, 0.0), -46, 2.0, dict(ArmR=(-120, 0, 20), ForeR=(-40, 0, 0), ArmL=(-96, 0, -20), ForeL=(-50, 0, 0), LegR=(24, 0, -4), LegL=(-24, 0, 6), Jaw=(18, 0, 0)), lean=(-18, -6), face=(-40, -8, -6))
    pts = [(-1.7 + 2.75 * k, 0.55 + 2.35 * math.sin(k * 2.55) * (1 - 0.18 * k), 0.35) for k in np.linspace(0, 1, 9)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):                   # the leap: licks laid along an arc, larger toward its head
        d = np.array(b) - np.array(a)
        t.trail(np.array(b) + d * 0.55, d, 1.05 + 0.10 * i, 0.55 + 0.09 * i, "lava", 3 + i, 8, 0.85, 6, 2, 0.12)
    d = np.array(pts[-1]) - np.array(pts[-2])
    t.model("Cast_Fire", "Fly", 160, np.array(pts[-1]) + d * 0.35, toward(d, 40), 0.72, 5, "light", middle="mid", glow=0.8, from_=0.2, to=0.95)
    for i in range(4):
        t.card(S.fire(96, 96, 170 + i, 4), (-2.25 + 0.42 * i, 0.55, 0.25), t.rng.uniform(0.7, 1.15), 0, 6, 0.7, gives=0.5)
    W.wood(t, "autumn", 13, top="dry grass", grass="autumn")
    hour(t, "violet", ex=1.08, tint="#ff7a20")
    t.embers(60, (-2.6, 0.4, -1.0), (2.2, 3.6, 2.0))
    t.s.lamp((0.6, 2.2, 1.0), "#ff8a2c", 16, 0.3, hard=False)
    t.s.lamp((-1.7, 0.8, 0.9), "#ff8a2c", 8, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0.1, 2.05, 0.35), 1.45), ((0.0, 1.95, 0.35), 1.45, (5, 6)), ("#180a2c", "#6a2a3c")


@scene
def LongBurn(t):
    """A glass whose sand is fire: it takes longer to run out."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.3, 1.45, 5.4), (0.0, 1.45, 0), 38, 0.06, 5.1
    c, tn = np.array((-0.10, 1.42, 0.0)), F.turned(18) @ F.about("z", -7)
    put = lambda p, size, what, mat=None, tilt=None, layer=2, **o: S.box(t.s, c + tn @ np.array(p), size, what, tn if tilt is None else tn @ tilt, 3, layer, mat, **o)
    for y in (1.30, -1.30):
        put((0, y, 0), (1.55, 0.20, 1.10), "gold", "gold", edge=1.0)
        put((0, y * 0.90, 0), (1.32, 0.12, 0.92), "planks", "wood")
    for x in (-0.66, 0.66):
        for z in (-0.42, 0.42):
            put((x, 0, z), (0.13, 2.45, 0.13), "gold", "gold", edge=1.0)
            put((x, 0, z), (0.20, 0.20, 0.20), "gold", "gold", F.about("y", 45))
    glass = dict(through=0.95, tr=0.96, tg=0.98, tb=1.0, bend=1.03, shine=0.12, rough=0.06, frost=0.0, relief=0.1)
    for s in (1, -1):                                               # two bulbs in steps
        for i, w in enumerate((1.04, 0.90, 0.64, 0.36)):
            put((0, s * (1.03 - 0.27 * i), 0), (w, 0.28, w * 0.72), "blue crystal", "glass", **glass, tint=(1, 1, 1))
    for i, (y, w, h) in enumerate(((0.62, 0.72, 0.30), (0.36, 0.48, 0.22), (-0.98, 0.86, 0.22), (-0.80, 0.62, 0.18), (-0.66, 0.34, 0.14))):
        put((0, y, 0), (w, h, w * 0.68), "lava", "light", glow=1.5, from_=0.15, to=0.95, gives=1.0, cast=False)
    put((0, -0.12, 0), (0.07, 1.10, 0.07), "lava", "light", glow=3.5, from_=0.1, to=0.7, cast=False)
    t.card(S.fire(64, 80, 9, 3), c + tn @ np.array((0, -0.42, 0.10)), 0.62, 0, 2, 1.2, gives=0.6)
    t.card(S.fire(64, 64, 14, 3), c + tn @ np.array((0, 0.92, 0.10)), 0.42, 0, 2, 1.0, gives=0.3)
    W.table(t, 14, at=(2.15, 0, -1.4))
    hour(t, "cave", ex=1.1, dark="#160a30", rim="#ffb860", tint="#ff8a30")
    t.embers(40, (-1.8, 0.2, -1.0), (1.8, 3.4, 1.6))
    t.s.lamp(c + (0, 0.1, 1.2), "#ff8a30", 5, 0.3, hard=False)
    t.s.lamp((-2.0, 3.2, 2.6), "#a8b8ff", 10, 0.3)
    t.one, t.cell, t.hue = ((-0.1, 1.42, 0), 1.30), ((-0.1, 1.42, 0), 1.48, (2, 6)), ("#1a0a20", "#6a2c1c", "#ff9a40")


@scene
def FrozenDie(t):
    """Its next roll is in there already, and everybody can read it."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.75, 5.2), (0.0, 1.22, 0), 38, 0.05, 5.0
    S.d20(t.s, (0.0, 1.25, 0.0), 0.80, F.turned(10) @ F.about("x", -4) @ F.about("z", 8), 3, "blood", "bone", 0.92, "stone", 4, shine=0.06, rough=0.35)
    S.iceblock(t.s, (0.0, 1.20, 0.0), (2.10, 2.15, 1.85), F.turned(16), 5, 3, through=0.86, deep=0.30, tr=0.82, tg=0.95, cracks=6)
    for x, z, h, k, a in ((-1.08, 0.55, 0.85, 0.52, 26), (1.05, 0.62, 0.62, 0.56, -20)):
        S.iceblock(t.s, (x, h / 2, z), (k, h, k), F.turned(a) @ F.about("z", -6 * np.sign(x)), 9, 3, cracks=1, rime=0.8, through=0.80, deep=0.36, tr=0.78, tg=0.93)
    for x, z, n, r, h, sd in ((-1.35, 0.1, 5, 0.3, (0.2, 0.7), 4), (1.45, 0.1, 5, 0.3, (0.2, 0.8), 5), (0.3, 1.25, 4, 0.4, (0.1, 0.3), 6)):
        S.shards(t.s, (x, 0, z), n, r, h, "blue crystal", sd, 30, 1, "snow")
    for i in range(16):                                              # frost over the boards
        S.box(t.s, (t.rng.uniform(-2.2, 2.2), 0.01, t.rng.uniform(-0.9, 1.9)), (t.rng.uniform(0.2, 0.8), 0.03, t.rng.uniform(0.2, 0.7)), "snow", F.turned(t.rng.uniform(0, 90)), i, 1)
    W.table(t, 14, "dark planks", at=(2.35, 0, -1.6))
    hour(t, "cave", ex=1.12, dark="#0a1044", rim="#a8e4ff")
    t.s.lamp((0.1, 1.7, -1.2), "#7fe0ff", 16, 0.3, hard=False)
    t.s.lamp((-1.9, 3.0, 2.8), "#c0e4ff", 16, 0.3)
    t.embers(40, (-2.0, 0.2, -1.2), (2.0, 3.2, 1.8), "snow", (0.8, 1.0), (0.010, 0.028), 1.2)
    t.glints = [((-0.75, 2.10, 1.0), 56, "#f0fcff", 14)]
    t.one, t.cell, t.hue = ((0, 1.22, 0.2), 1.16), ((0, 1.20, 0.2), 1.22, (3, 4)), ("#060e38", "#1c66a8", "#7fd8ff")


@scene
def Quickstone(t):
    """The stones are there before he has said the word."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.05, 5.8), (0.0, 1.62, 0), 39, 0.05, 5.0
    c = np.array((0.42, 1.68, 0.55))
    for i, (x, y, w, h, a, far) in enumerate(((0.0, 0.62, 0.86, 0.62, 0, 0.0), (-0.52, 0.10, 0.74, 0.70, 6, 0.05), (0.50, 0.12, 0.72, 0.68, -5, 0.0), (0.0, -0.10, 0.60, 0.60, 45, 0.0), (-0.34, -0.62, 0.66, 0.62, -8, 0.12), (0.34, -0.60, 0.66, 0.60, 9, 0.04), (0.0, -1.10, 0.46, 0.46, 45, 0.18), (-0.62, 0.74, 0.50, 0.44, 14, 0.30), (0.60, 0.76, 0.48, 0.42, -12, 0.0))):
        p = c + (x - far * 2.4, y, 0.10 * math.cos(x * 2) - 0.1)
        tn = F.turned(-12 + 14 * x) @ F.about("z", a)
        S.box(t.s, p, (w, h, 0.30), "rock" if i != 3 else "gold", tn, i, 2, "stone" if i != 3 else "gold", edge=1.1)
        if i not in (3,):
            S.box(t.s, p + tn @ np.array((0, h * 0.5, 0.0)), (w * 0.9, 0.07, 0.30), "moss", tn, i, 2, "ground")
        t.trail(p + (-0.1, 0, -0.1), (1, 0.0, 0.12), 2.6 + 0.4 * (i % 3), 0.34, "light", 40 + i, 4, 0.45, 6, 1, w=192, h=32, gives=0.1)
    t.hero("Quince", 2, (1.02, 0.0, -0.75), -16, "guard", 200, size=1.10, face=(-10, -2, 0))
    for i in range(24):                                              # what is late still comes flying
        k = t.rng.uniform(0.05, 0.20)
        p = np.array((t.rng.uniform(-2.8, -0.4), t.rng.uniform(0.7, 2.9), t.rng.uniform(-0.2, 1.4)))
        S.box(t.s, p, (k * 1.4, k, k), "rock", F.turned(i * 40) @ F.about("z", i * 23), i, 5, "stone")
        if i % 3 == 0:
            t.trail(p, (1, 0, 0.1), 1.0, 0.10, "light", 60 + i, 2, 0.4, 6, 1, w=128, h=16, gives=0.0)
    W.canyon(t, 37)
    hour(t, "dawn", ex=1.05, sat=1.12)
    t.s.lamp((-0.6, 2.8, 3.0), "#fff0d8", 10, 0.3)
    t.one, t.cell, t.hue = ((0.40, 1.60, 0.5), 1.20), ((0.42, 1.62, 0.5), 1.25, (2,)), ("#1c1c54", "#8a6a9c", "#ffe0b0")


@scene
def Echo(t):
    """The same spell again, and once more, each fainter."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.9, 1.35, 5.8), (0.0, 1.60, 0), 39, 0.045, 4.7
    for i, (x, y, z, k, g) in enumerate(((-0.55, 1.62, 1.0, 1.75, 1.15), (0.55, 1.80, -0.9, 1.75, 0.55), (1.70, 1.98, -3.0, 1.80, 0.26))):
        t.model("Cast_Arcane", "Fly", 200 + 40 * i, (x, y, z), F.turned(-24), k, 5, "light", middle="mid", glow=g, from_=0.2, to=0.95, tint=(1, 1, 1) if i == 0 else (0.80, 0.70, 1.15) if i == 1 else (0.6, 0.5, 1.1))
        t.card(S.ring(192, 3 + i, "violet", 0.88, 0.05, 24, 11), (x, y, z - 0.15), 2.5, 9 * i, 6, 0.75 * g, gives=0.3, face=(-0.35, 0, 1))
        t.s.lamp((x, y, z + 0.6), "#a860ff", 13 * g, 0.3, hard=False)
    for i in range(34):
        k = i / 33
        t.spark(np.array((-0.55 + 2.2 * k, 1.62 + 0.36 * k, 1.0 - 4.0 * k)) + t.rng.normal(0, 0.55 - 0.25 * k, 3), t.rng.uniform(0.012, 0.045), "violet", t.rng.uniform(0.6, 0.95), 4.0)
    W.cave(t, 8, "slate", "crystal", "#9a5cff", light=16)
    hour(t, "cave", ex=1.15, dark="#0c0632", rim="#c8a8ff", tint="#a868ff")
    t.one, t.cell, t.hue = ((-0.55, 1.62, 1.0), 1.02), ((-0.42, 1.66, 0.9), 1.15, (5, 6)), ("#0a0428", "#4a2a94", "#c890ff")


@scene
def OddsandEvens(t):
    """One die, two weathers."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.45, 5.2), (0.0, 1.55, 0), 39, 0.06, 4.9
    side = lambda a, b: (lambda m: a if m[0] < 0.02 else b)
    S.d20(t.s, (0.0, 1.55, 0.0), 1.18, F.turned(-6) @ F.about("x", 6) @ F.about("z", -4), 7, side("lava", "ice"), side("lava", "ice"), side(0.04, 0.03), side("stone", "wet"), 2, numbers=(8, 13, 6, 3, 14, 11, 2, 9, 20, 5, 16, 1, 12, 17, 4, 19, 10, 15, 18), shine=0.07, rough=0.3)
    for i in range(6):
        a = math.radians(120 + 24 * i)
        t.card(S.fire(96, 128, 180 + i, 4), (1.18 * math.cos(a) - 0.1, 1.55 + 1.10 * math.sin(a) + 0.42, -0.35 + 0.18 * (i % 3)), 1.25 + 0.3 * (i % 2), 20 - 14 * i, 0 if i % 2 else 6, 0.62, gives=0.4)
    for i in range(16):
        a = math.radians(-72 + 9 * i)
        d = np.array((math.cos(a), math.sin(a), t.rng.uniform(-0.3, 0.4)))
        k = t.rng.uniform(0.10, 0.22)
        S.box(t.s, np.array((0, 1.55, -0.1)) + d * t.rng.uniform(1.15, 1.45), (k, k, k * t.rng.uniform(2.5, 4.5)), "blue crystal", toward(d, 20 * i), i, 5, "light", glow=0.42, from_=0.15, to=0.95, gives=0.3, cast=False, edge=0.8)
    t.embers(50, (-2.6, 0.4, -0.8), (0.0, 3.6, 1.8))
    t.embers(50, (0.0, 0.4, -0.8), (2.6, 3.6, 1.8), "ice", (0.7, 1.0), (0.012, 0.04), 2.5)
    W.temple(t, 71, "dark brick", "tile")
    hour(t, "violet", ex=1.08)
    t.s.lamp((-1.6, 1.8, 1.7), "#ff8a2c", 16, 0.3, hard=False)
    t.s.lamp((1.7, 1.7, 1.7), "#5ac0ff", 16, 0.3, hard=False)
    t.one, t.cell, t.hue = ((0, 1.60, 0), 1.40), ((0, 1.58, 0), 1.42, (2, 5, 6, 0)), ("#140a34", "#4a3a7c")


@scene
def LuckyNumber(t):
    """The first number of the day, and it turns up everywhere."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.2, 1.75, 5.2), (0.0, 1.35, 0), 39, 0.06, 4.9
    S.d20(t.s, (0.0, 1.32, 0.2), 1.02, F.turned(8) @ F.about("x", -6) @ F.about("z", -6), 13, "gold", "blood", 0.22, "gold", 2, edge=1.0)
    t.card(S.clover(128), (0.05, 1.62, -0.85), 3.7, 8, 3, full=False, mat="leaf", leak=0.4, cast=True)       # a clover with four leaves behind it, small ones that fly
    for i in range(9):
        at = ((-2.1, 2.9, 0.6), (2.0, 2.7, 0.2), (-1.7, 0.75, 1.0), (1.65, 0.65, 1.2), (-2.5, 1.7, -0.4), (2.6, 1.6, -0.6), (0.9, 3.3, -0.2), (-0.9, 3.4, 0.2), (0.5, 0.3, 1.7))[i]
        t.card(S.clover(48, i + 2), at, 0.42 + 0.14 * (i % 3), 40 * i, 5, full=False, mat="leaf", leak=0.4, cast=False, face=(math.sin(i * 2.1), 0.3 * math.cos(i), 1.4))
    for i in range(22):                                              # stars
        at = (t.rng.uniform(-2.4, 2.4), t.rng.uniform(0.6, 3.5), t.rng.uniform(-0.6, 1.8))
        t.spark(at, t.rng.uniform(0.02, 0.06), "light", t.rng.uniform(0.7, 1.0), 4.0)
    W.table(t, 14, at=(2.3, 0, -1.6))
    hour(t, "cave", ex=1.12, dark="#180a34", rim="#ffd880", tint="#ffc050")
    t.s.lamp((0.0, 1.8, -0.2), "#a8ff70", 5, 0.4, hard=False)
    t.s.lamp((-1.6, 3.4, 2.8), "#ffe4b0", 22, 0.3)
    t.glints = [((-0.42, 2.02, 1.0), 86, "#fff4c8", 12)]
    t.one, t.cell, t.hue = ((0, 1.45, 0.1), 1.32), ((0, 1.45, 0.1), 1.42, (2, 3)), ("#1a0c24", "#5a4a24", "#ffd060")


@scene
def Overdraw(t):
    """The blue is empty, so he pays with the red."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.45, 5.2), (0.0, 1.50, 0), 39, 0.06, 5.0
    def drop(c, k, ramp, tile_, layer, glow, tilt=0.0):
        c, tn = np.asarray(c, float), F.about("z", tilt)
        for i, (y, w, h) in enumerate(((-0.62, 0.72, 0.24), (-0.34, 1.12, 0.40), (0.02, 1.06, 0.38), (0.34, 0.78, 0.32), (0.62, 0.48, 0.28), (0.86, 0.24, 0.24))):
            S.box(t.s, c + tn @ np.array((0, y * k, 0)), (w * k, h * k, w * k * 0.72), tile_, tn, i, layer, "wet", tex=S.pane(64, 64, 3 + i, ramp, 0.44, 0, 1.2, 0.0), shine=0.14, rough=0.08, relief=0.2, edge=1.2)
        S.box(t.s, c + tn @ np.array((-0.28 * k, 0.06 * k, 0.40 * k)), (0.12 * k, 0.40 * k, 0.05 * k), "snow", tn, 1, layer, "light", glow=0.9, from_=0.0, to=0.4, cast=False)
        t.s.lamp(c + (0, 0, 1.1), "#ff3a30" if ramp == "blood" else "#4a90ff", glow, 0.25, hard=False)
    drop((-0.72, 1.62, 0.35), 1.18, "blood", "red rock", 2, 9)
    # the glass that was full of blue: cracked, a last finger of it at its foot
    c, tn = np.array((1.05, 1.02, -0.05)), F.turned(-18) @ F.about("z", -9)
    glass = dict(through=0.92, deep=0.12, tr=0.94, tg=0.97, tb=1.0, bend=1.04, cracks=6, rim=1.8, rime=0.0)
    S.iceblock(t.s, c, (1.05, 1.30, 0.95), tn, 4, 3, "ice", 64, **glass)
    S.iceblock(t.s, c + tn @ np.array((0, 0.86, 0)), (0.46, 0.46, 0.42), tn, 5, 3, "ice", 64, **glass)
    S.box(t.s, c + tn @ np.array((0, 1.14, 0)), (0.64, 0.14, 0.58), "gold", tn, 2, 3, "gold", edge=1.0)
    S.box(t.s, c + tn @ np.array((0, -0.52, 0)), (0.96, 0.18, 0.86), "water", tn, 2, 3, "light", tex=S.tile("blue cloth"), glow=1.1, from_=0.2, to=0.9, cast=False)
    for i in range(5):
        t.spark((1.05 - 0.4 + 0.2 * i, 2.35 + 0.3 * math.sin(i * 2), 0.1), 0.05, "mana", 0.7, 2.5)
    pts = [(-0.05 + 0.85 * k, 1.95 + 0.75 * math.sin(k * 3.0) - 0.05 * k, 0.32 - 0.3 * k) for k in np.linspace(0, 1, 14)]
    for i, p in enumerate(pts):                                      # red that runs over into the glass
        k = 0.17 - 0.007 * i
        S.box(t.s, p, (k, k, k), "red rock", F.turned(20 * i) @ F.about("z", 25 * i), i, 6, "light", tex=S.pane(32, 32, 3, "blood", 0.55, 0, 1.0, 0.0), glow=1.0, from_=0.2, to=0.9, cast=False)
    W.table(t, 14, "dark planks", at=(2.45, 0, -1.8))
    hour(t, "cave", ex=1.12, dark="#0c0830", rim="#ff9a90")
    t.s.lamp((-1.5, 3.2, 2.8), "#ffe0d8", 15, 0.3)
    t.one, t.cell, t.hue = ((-0.05, 1.55, 0.2), 1.32), ((-0.72, 1.72, 0.35), 1.12, (2,)), ("#0c0a2c", "#3a2a5c", "#ff5a4a")


@scene
def SteamBurst(t):
    """Fire from one side, frost from the other, and he sits where they meet."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 0.95, 6.2), (0.0, 1.72, 0), 39, 0.05, 6.0
    t.foe("Goblin Guardian", (0.12, 2.42, 0.1), 14, 2.1, dict(ArmR=(-60, 0, -80), ForeR=(-30, 0, 0), ArmL=(-120, 0, -20), LegR=(-80, 0, -12), LegL=(-46, 0, 16), ShinR=(40, 0, 0), ShinL=(40, 0, 0)), lean=(-34, 12), foot=False, face=(10, -4, 12))
    for i in range(30):                                              # steam: heads over heads, up and out
        k = i / 29
        a = t.rng.uniform(-1, 1)
        t.card(S.puff(72, 200 + i, "snow", 0.42, 1.0, count=12), (a * (0.35 + 1.15 * k), 0.25 + 2.2 * k + t.rng.uniform(-0.15, 0.15), -0.55 + t.rng.uniform(-0.4, 0.9) * (1 - 0.5 * k)), 0.65 + 0.85 * k * t.rng.uniform(0.7, 1.2), t.rng.uniform(-40, 40), 6, full=False, mat="cloth", cast=False, leak=0.5)
    t.trail((-0.30, 0.95, 0.5), (0.95, 0.10, 0.05), 2.9, 1.25, "lava", 3, 11, 0.8, 6, 3)
    t.trail((0.30, 0.95, 0.5), (-0.95, 0.10, 0.05), 2.9, 1.25, "ice", 9, 11, 0.8, 6, 3)
    t.card(S.burst(144, 5, "light", 15, 0.20, 0.05), (0, 0.98, 0.62), 1.8, 0, 6, 1.0, gives=0.5)
    W.canyon(t, 51)
    hour(t, "dusk", ex=1.04, sat=1.12)
    t.s.lamp((-1.4, 1.0, 1.3), "#ff8a2c", 15, 0.3, hard=False)
    t.s.lamp((1.4, 1.0, 1.3), "#5ac0ff", 15, 0.3, hard=False)
    t.s.lamp((0.0, 3.6, 2.6), "#fff0e0", 7, 0.3)
    t.one, t.cell, t.hue = ((0.0, 1.55, 0.3), 1.50), ((0.0, 1.35, 0.4), 1.35, (6,)), ("#14184c", "#5a5a9c")


@scene
def Jackpot(t):
    """Three dice, one number, and it rains gold."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.6), (0.0, 1.62, 0), 40, 0.05, 5.2
    for i, (x, y, z, r, a, b, c) in enumerate(((-1.28, 1.28, 0.25, 0.74, 14, 8, 10), (0.0, 1.92, 0.45, 0.86, -4, 2, -5), (1.30, 1.30, 0.2, 0.74, -16, 6, -12))):
        S.d20(t.s, (x, y, z), r, F.turned(a) @ F.about("x", b) @ F.about("z", c), 7, "gold", "blood", 0.22, "gold", 2, edge=1.0)
    coin = S.side_of_coin()
    for i in range(46):
        k = t.rng.uniform(0.13, 0.24)
        at = (t.rng.uniform(-2.8, 2.8), t.rng.uniform(0.2, 4.1), t.rng.uniform(-1.6, 2.2))
        S.coin(t.s, at, k, F.turned(i * 47) @ F.about("x", i * 31), 5, coin)
    t.card(S.burst(192, 3, "light", 23, 0.20, 0.035), (0.0, 1.7, -1.1), 6.2, 4, 0, 0.55, gives=0.6)
    for i in range(16):
        S.coin(t.s, (t.rng.uniform(-2.4, 2.4), 0.06 + 0.05 * (i % 3), t.rng.uniform(-0.6, 1.8)), 0.22, F.turned(i * 47) @ F.about("x", 88 + t.rng.uniform(-8, 8)), 1, coin)
    W.table(t, 14, candle=False)
    hour(t, "cave", ex=1.1, dark="#200a30", rim="#ffe08a", tint="#ffc050")
    t.s.lamp((0.0, 2.2, -0.5), "#ffc850", 16, 0.4, hard=False)
    t.s.lamp((-1.4, 3.6, 3.0), "#ffe8b8", 26, 0.3)
    t.glints = [((-0.42, 2.55, 1.1), 80, "#fff8d8", 14), ((1.05, 1.75, 0.9), 50, "#fff8d8", 30)]
    t.one, t.cell, t.hue = ((0, 1.62, 0.3), 1.55), ((0, 1.92, 0.45), 1.06, (2, 5)), ("#1c0a24", "#7a4a1c", "#ffd060")


@scene
def StoneBlood(t):
    """A heart that has bled for its spells, and has a shell of stone now."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.0, 1.35, 5.2), (0.0, 1.58, 0), 39, 0.06, 4.9
    c = np.array((0.0, 1.62, 0.1))
    cells = [(x, y) for y, row in enumerate(("..xx.xx..", ".xxxxxxx.", "xxxxxxxxx", "xxxxxxxxx", ".xxxxxxx.", "..xxxxx..", "...xxx...", "....x....")) for x, ch in enumerate(row) if ch == "x"]
    k = 0.27
    for x, y in cells:
        e = sum((x + a, y + b) in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        deep = 0.42 + 0.16 * e
        rock = (x * 5 + y * 7) % 11 < 4 or e < 3 and (x + y) % 3
        S.box(t.s, c + ((x - 4) * k, (3.5 - y) * k, 0), (k * 1.0, k * 1.0, deep * (1.10 if rock else 0.92)), "ember rock" if rock else "red rock", None, x * 9 + y, 2, "light", tex=S.tile("ember rock", x + y) if rock else S.pane(32, 32, 3 + (x + y) % 4, "blood", 0.60, 0, 1.0, 0.0), glow=0.9, from_=0.34, to=0.98, cast=True, relief=0.6, edge=1.1, shine=0.05, rough=0.35)
    for i in range(6):                                               # plates of stone that stand round it
        a = math.radians(30 + 60 * i)
        tn = F.about("z", math.degrees(a) - 90) @ F.about("x", -10)
        p = c + (math.cos(a) * 1.72, math.sin(a) * 1.50, 0.15)
        S.box(t.s, p, (1.02, 0.52, 0.34), "rock", tn, i, 3, "stone", edge=1.1)
        S.box(t.s, p + tn @ np.array((0, 0, 0.18)), (0.60, 0.07, 0.03), "lava", tn, i, 3, "light", glow=2.2, from_=0.1, to=0.8)
    t.debris(26, c, (0, 0.2, 0.6), (1.5, 2.6), 1.4, (0.04, 0.14), "rock", 8)
    for i in range(12):
        t.spark(c + t.rng.normal(0, 0.9, 3) + (0, 0, 0.8), t.rng.uniform(0.03, 0.07), "blood", 0.65, 2.5)
    W.cave(t, 21, "basalt", "gold crystal", "#ff5a3a", light=12)
    hour(t, "cave", ex=1.12, dark="#180628", rim="#ff9a80", tint="#ff5a40")
    t.s.lamp(c + (0, 0, 1.5), "#ff5040", 10, 0.3, hard=False)
    t.s.lamp((-1.8, 3.2, 2.8), "#ffd8c8", 16, 0.3)
    t.one, t.cell, t.hue = ((0, 1.62, 0.1), 1.36), ((0, 1.62, 0.1), 1.42, (2,)), ("#16061c", "#5c1c2c", "#ff6a50")


@scene
def DrawDeep(t):
    """She closes her eyes, and the blue comes to her from all sides."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.25, 1.35, 4.6), (0.0, 1.66, 0), 39, 0.05, 4.4
    b = t.hero("Yarrow", 1, (0.0, -0.10, 0.0), 8, None, turns={"R-Arm": (-46, 0, 10), "L-Arm": (-46, 0, -10), "R-Forearm": (-70, 0, 30), "L-Forearm": (-70, 0, -30)}, hold=[], size=1.14, face=(4, -14, 0))
    c = np.array((0.05, 1.28, 0.62))
    for i in range(9):                                               # streams that curl in to her hands
        a = i / 9 * 6.283 + 0.3
        for j in range(7):
            r0, r1 = 2.7 - 0.36 * j, 2.7 - 0.36 * (j + 1)
            a0, a1 = a + 0.17 * j, a + 0.17 * (j + 1)
            p0, p1 = (c + (math.cos(q) * r * 1.05, math.sin(q) * r * 0.80, -0.75 + 0.15 * (2.7 - r)) for q, r in ((a0, r0), (a1, r1)))
            S.strip(t.s, p0 - (p1 - p0) * 0.75, p1 + (p1 - p0) * 0.2, 0.30 - 0.02 * j, S.comet(160, 32, 5 + i + j, "mana", 5), t.eye, 0 if math.sin(a0) > -0.2 else 6, glow=0.85, gives=0.25, from_=0.05, to=0.7)
    for i, (dx, dy, k) in enumerate(((0, 0, 0.34), (0.30, 0.10, 0.15), (-0.28, 0.14, 0.13), (0.10, -0.30, 0.12))):
        S.box(t.s, c + (dx, dy, 0.12 * i), (k, k * 1.25, k), "blue crystal", F.about("z", 45) @ F.turned(30 * i), i, 6, "light", tex=S.pane(32, 32, 3, "mana", 0.62, 0, 1.4, 0.0), glow=1.3, from_=0.15, to=0.9)
    t.embers(90, (-2.0, 0.4, -1.0), (2.0, 3.4, 1.8), "mana", (0.55, 0.95), (0.012, 0.04), 4.0)
    W.wood(t, "pine", 23)
    hour(t, "night", ex=1.12, moon=(0.72, 0.34, 0.17), tint="#4a90ff")
    t.s.lamp(c + (0, 0.05, 0.5), "#5aa0ff", 9, 0.2, hard=False)
    t.one, t.cell, t.hue = ((0.03, 1.72, 0.2), 1.05), ((0.05, 1.30, 0.6), 0.95, (6, 0)), ("#060c34", "#1c4ca8", "#7fc0ff")
