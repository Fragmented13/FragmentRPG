"""The Tank's pictures (scenes7.py says what a scene is): Nell and Otto, their shields, and who runs into them."""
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
