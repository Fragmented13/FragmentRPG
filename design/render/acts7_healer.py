"""The Healer's pictures (scenes7.py says what a scene is): Linnet and Cobb, light and leaves."""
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
