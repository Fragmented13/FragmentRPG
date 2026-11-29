import json
import sys
import numpy as np
from vox import Scene, Cam, render, humanoid, quadruped, tree, pine, scatter

AMBER = (1.0, 0.76, 0.28)
STEEL = (0.70, 0.73, 0.78)


def backdrop(sc, rng, far=-30):
    sc.box(-80, -3, -80, 80, 0, 40, "grass")
    sc.box(-80, 0, -80, 80, 2.0, far, "cliff")
    sc.box(-80, 2.0, -80, 14, 4.5, far - 9, "cliff")
    sc.box(-34, 4.5, -80, 2, 7.5, far - 18, "cliff")
    sc.box(26, 2.0, -80, 80, 5.5, far - 13, "cliff")
    sc.box(44, 5.5, -80, 80, 9.0, far - 22, "stone")
    for (cx, cy, cz, sx, sz) in [(-30, 30, -70, 16, 7), (-4, 34, -78, 22, 8), (28, 29, -66, 14, 6), (52, 33, -76, 18, 7), (-58, 32, -74, 14, 6)]:
        sc.cbox(cx, cy, cz, sx, 1.6, sz, "cloud")
        sc.cbox(cx + sx * 0.2, cy + 1.6, cz, sx * 0.5, 1.2, sz * 0.7, "cloud")
    for i in range(44):
        x = rng.uniform(-52, 52)
        z = rng.uniform(far + 1.5, far + 13)
        (pine if rng.random() < 0.4 else tree)(sc, x, z)
    for i in range(14):
        x = rng.uniform(-44, 44)
        z = rng.uniform(far - 16, far - 4)
        if rng.random() < 0.5:
            sc.cbox(x, 2.0, z, 0.6, 3.0, 0.6, "bark")
            sc.cbox(x, 4.5, z, 3.0, 2.4, 3.0, "leaf")
        else:
            sc.cbox(x, 2.0, z, 0.5, 2.0, 0.5, "bark")
            sc.cbox(x, 3.6, z, 2.2, 3.0, 2.2, "leaf3")


def ring(sc, x, z, r=0.75, color=AMBER):
    t = 0.07
    sc.box(x - r, 0.02, z - r, x + r, 0.05, z - r + t, "emis", color=color)
    sc.box(x - r, 0.02, z + r - t, x + r, 0.05, z + r, "emis", color=color)
    sc.box(x - r, 0.02, z - r, x - r + t, 0.05, z + r, "emis", color=color)
    sc.box(x + r - t, 0.02, z - r, x + r, 0.05, z + r, "emis", color=color)


def mage(sc, x, z, facing):
    blue = (0.24, 0.44, 0.80)
    b = humanoid(sc, x, z, facing, shirt=blue, pants=(0.2, 0.2, 0.28), hair=(0.30, 0.20, 0.10), robe=True)
    hat = (0.15, 0.25, 0.55)
    b(-0.40, 0.40, 1.90, 1.98, -0.40, 0.40, color=hat)
    b(-0.26, 0.26, 1.98, 2.22, -0.26, 0.26, color=hat)
    b(-0.27, 0.27, 1.98, 2.05, -0.27, 0.27, color=AMBER, amp=0.02)
    b(-0.17, 0.17, 2.22, 2.44, -0.17, 0.17, color=hat)
    b(-0.09, 0.09, 2.44, 2.62, -0.09, 0.09, color=hat)
    b(-0.17, 0.17, 0.78, 0.86, -0.31, 0.31, color=AMBER, amp=0.02)
    b(0.12, 0.20, 0.0, 2.2, 0.56, 0.64, mat="wood")
    b(0.06, 0.26, 2.2, 2.4, 0.50, 0.70, mat="emis", color=(1.0, 0.82, 0.36))
    return 2.62


def knight(sc, x, z, facing):
    b = humanoid(sc, x, z, facing, shirt=STEEL, pants=(0.36, 0.38, 0.44), skin=(0.66, 0.69, 0.75), hair=None, eyes=False)
    b(0.25, 0.262, 1.60, 1.70, -0.20, 0.20, color=(0.10, 0.10, 0.12), amp=0)
    b(-0.25, 0.10, 1.92, 2.12, -0.05, 0.05, color=(0.80, 0.20, 0.20))
    for sgn in (-1, 1):
        s0, s1 = sorted((sgn * 0.28, sgn * 0.56))
        b(-0.18, 0.18, 1.36, 1.52, s0, s1, color=(0.60, 0.63, 0.70))
    b(-0.20, -0.16, 0.45, 1.40, -0.28, 0.28, color=(0.72, 0.18, 0.18))
    b(-0.28, 0.32, 0.70, 1.50, -0.62, -0.54, color=(0.28, 0.40, 0.70))
    b(-0.08, 0.12, 0.98, 1.24, -0.66, -0.62, color=AMBER, amp=0.02)
    b(0.18, 0.24, 0.92, 1.95, 0.37, 0.43, color=(0.86, 0.89, 0.93), amp=0.02)
    b(0.14, 0.28, 0.84, 0.92, 0.33, 0.47, color=(0.50, 0.36, 0.18))
    return 2.12


def goblin(sc, x, z, facing):
    skin = (0.44, 0.63, 0.30)
    s = 0.74
    b = humanoid(sc, x, z, facing, s=s, skin=skin, shirt=(0.47, 0.31, 0.18), pants=(0.30, 0.22, 0.15), hair=None, arms="up")
    for sgn in (-1, 1):
        s0, s1 = sorted((sgn * 0.25, sgn * 0.54))
        b(-0.03, 0.05, 1.58, 1.80, s0, s1, color=skin)
    b(0.25, 0.34, 1.50, 1.61, -0.05, 0.05, color=(0.36, 0.53, 0.25))
    b(-0.21, 0.21, 2.10, 2.52, -0.21, 0.21, color=(0.13, 0.13, 0.15), amp=0.04)
    b(-0.03, 0.03, 2.52, 2.66, -0.03, 0.03, mat="emis", color=(1.0, 0.5, 0.2))
    return 2.66 * s


def owl(sc, x, z, facing):
    sc.cbox(x, 0, z, 0.5, 0.55, 0.5, "bark")
    b = sc.local(x, z, facing, 1.0, 0.55)
    b(-0.17, 0.17, 0.0, 0.46, -0.19, 0.19, color=(0.78, 0.68, 0.50))
    b(0.17, 0.182, 0.04, 0.28, -0.12, 0.12, color=(0.92, 0.86, 0.72))
    for sgn in (-1, 1):
        w0, w1 = sorted((sgn * 0.19, sgn * 0.25))
        e0, e1 = sorted((sgn * 0.03, sgn * 0.13))
        t0, t1 = sorted((sgn * 0.10, sgn * 0.18))
        b(-0.14, 0.12, 0.06, 0.38, w0, w1, color=(0.55, 0.42, 0.28))
        b(0.17, 0.185, 0.30, 0.40, e0, e1, mat="emis", color=(1.0, 0.85, 0.2))
        b(-0.05, 0.05, 0.46, 0.56, t0, t1, color=(0.50, 0.38, 0.25))
    b(0.17, 0.23, 0.22, 0.29, -0.03, 0.03, color=(0.95, 0.65, 0.2))
    return 0.55 + 0.56


def wolf(sc, x, z, facing):
    quadruped(sc, x, z, facing, 1.25, 0.5, 0.46, 0.42, 0.42, (0.56, 0.58, 0.62), (0.36, 0.38, 0.42), snout=(0.72, 0.72, 0.74), eye=(1.0, 0.3, 0.2))
    return 0.42 + 0.5 * 0.45 + 0.42 + 0.14


def bear(sc, x, z, facing):
    quadruped(sc, x, z, facing, 1.7, 0.85, 0.9, 0.45, 0.6, (0.46, 0.30, 0.17), (0.33, 0.21, 0.12), snout=(0.72, 0.56, 0.38), eye=(0.08, 0.06, 0.05), tail="down")
    return 0.45 + 0.85 * 0.45 + 0.6 + 0.18


def boar(sc, x, z, facing):
    L, Hh, Wd, legh, head = 1.45, 0.7, 0.66, 0.35, 0.5
    b = quadruped(sc, x, z, facing, L, Hh, Wd, legh, head, (0.37, 0.26, 0.21), (0.25, 0.18, 0.15), snout=(0.80, 0.56, 0.52), eye=(1.0, 0.35, 0.2), tail="down")
    b(-0.55, 0.42, legh + Hh + 0.06, legh + Hh + 0.17, -0.37, 0.37, mat="steel")
    hy = legh + Hh * 0.45
    for sgn in (-1, 1):
        s0, s1 = sorted((sgn * Wd / 2, sgn * (Wd / 2 + 0.07)))
        b(-0.42, 0.30, legh + 0.14, legh + Hh - 0.04, s0, s1, mat="steel")
        t0, t1 = sorted((sgn * 0.17, sgn * 0.24))
        b(L / 2 + 0.44, L / 2 + 0.52, hy + 0.04, hy + 0.32, t0, t1, color=(0.95, 0.93, 0.85), amp=0.02)
    b(L / 2 - 0.06, L / 2 + 0.40, hy + head, hy + head + 0.08, -0.22, 0.22, mat="steel")
    for fx in (-0.4, -0.1, 0.2):
        b(fx, fx + 0.12, legh + Hh + 0.17, legh + Hh + 0.32, -0.06, 0.06, mat="steel")
    return hy + head + 0.2


def battle(out):
    rng = np.random.default_rng(7)
    sc = Scene()
    backdrop(sc, rng)
    eye, tgt = (-3.5, 3.0, 7.8), (1.0, 1.02, -0.4)
    cam = Cam(eye, tgt, fov=44)
    rx, rz = cam.r[0], cam.r[2]
    n = float(np.hypot(cam.f[0], cam.f[2]))
    dx, dz = cam.f[0] / n, cam.f[2] / n

    def place(R, Dp):
        return (round(tgt[0] + R * rx + Dp * dx, 2), round(tgt[2] + R * rz + Dp * dz, 2))
    units = {
        "you": place(-1.7, -1.6), "kira": place(-3.1, 1.0), "bear": place(-4.6, -0.4), "owl": place(-4.4, -2.6),
        "wolf": place(1.9, -0.5), "goblin": place(3.3, 1.5), "boar": place(4.7, -0.7),
    }
    avoid = [(x, z, 1.3) for x, z in units.values()]
    for px, pz, sx, sz in [(1.0, 0.0, 8.0, 3.0), (0.2, 0.6, 5.0, 5.0), (2.4, -0.6, 4.0, 4.6), (-1.6, 1.4, 3.0, 2.4), (3.8, 1.2, 3.0, 2.6)]:
        sc.cbox(px, 0.0, pz, sx, 0.014, sz, "path")
    for i in range(60):
        px, pz = rng.uniform(-3.6, 5.6), rng.uniform(-2.8, 3.2)
        sc.cbox(round(px * 2) / 2, 0.0, round(pz * 2) / 2, 0.5, 0.014, 0.5, "path")
    for (x, z, th, r, leaf) in [(-9.5, -3.5, 3.4, 1.7, "leaf"), (10.5, -4.5, 3.0, 1.5, "leaf2"), (-13, 1.5, 3.2, 1.6, "leaf2"),
                                 (13.5, 0.5, 3.6, 1.8, "leaf"), (-5.5, -8.5, 3.2, 1.6, "leaf2"), (1.5, -10, 3.5, 1.7, "leaf"),
                                 (7.5, -9, 3.0, 1.5, "leaf2"), (-11.5, -11, 3.4, 1.7, "leaf"), (15, -10, 3.3, 1.6, "leaf")]:
        tree(sc, x, z, th, r, leaf)
    for (x, z) in [(-16, -6), (18, -7), (4.5, -14), (-2, -15)]:
        pine(sc, x, z)
    for (x, z, sx, sy, sz) in [(0.9, -5.2, 1.6, 0.9, 1.2), (1.9, -5.6, 0.9, 0.55, 0.8), (8.2, -2.4, 1.2, 0.8, 1.0), (-7.4, 0.6, 1.0, 0.6, 0.9), (-7.9, 1.2, 0.6, 0.35, 0.6)]:
        sc.cbox(x, 0, z, sx, sy, sz, "rock")
    sc.cbox(-6.5, 0, -4.5, 2.2, 0.5, 0.5, "wood")
    scatter(sc, rng, 240, (-14, 15), (-12, 6), avoid + [(1.0, 0.2, 3.4)])
    tops = {}
    tops["you"] = mage(sc, *units["you"], "+x")
    tops["kira"] = knight(sc, *units["kira"], "+x")
    tops["bear"] = bear(sc, *units["bear"], "+x")
    tops["owl"] = owl(sc, *units["owl"], "+x")
    tops["wolf"] = wolf(sc, *units["wolf"], "-x")
    tops["goblin"] = goblin(sc, *units["goblin"], "-x")
    tops["boar"] = boar(sc, *units["boar"], "-x")
    ring(sc, *units["you"])
    render(sc, cam, out, sky_top=(0.36, 0.60, 0.90), sky_hor=(0.78, 0.89, 0.97), fog_color=(0.78, 0.88, 0.96), fog_density=0.010, shadow_strength=0.45)
    anchors = {k: cam.screen((units[k][0], tops[k] + 0.3, units[k][1])) for k in units}
    anchors.update({k + "_feet": cam.screen((units[k][0], 0, units[k][1])) for k in units})
    anchors.update({k + "_mid": cam.screen((units[k][0], tops[k] * 0.5, units[k][1])) for k in units})
    return anchors


def camp(out):
    rng = np.random.default_rng(11)
    sc = Scene()
    backdrop(sc, rng, far=-28)
    sc.cbox(0.5, 0.0, 0.0, 15, 0.014, 7.5, "path")
    sc.cbox(0.0, 0.0, 0.5, 9, 0.014, 9, "path")
    # trader's stall (left)
    cx0, cx1, cz = -7.3, -2.5, -1.3
    sc.box(cx0, 0, cz - 0.4, cx1, 1.0, cz + 0.4, "plank")
    for px in (cx0 + 0.05, cx1 - 0.25):
        sc.box(px, 0, cz - 1.45, px + 0.2, 2.7, cz - 1.25, "wood")
        sc.box(px, 0, cz + 0.55, px + 0.2, 2.7, cz + 0.75, "wood")
    sc.box(cx0 - 0.3, 2.7, cz - 1.7, cx1 + 0.3, 2.88, cz + 1.05, "awning")
    sc.box(cx0 - 0.3, 2.4, cz + 0.95, cx1 + 0.3, 2.7, cz + 1.05, "awning")
    sc.cbox(-8.0, 0, cz - 1.4, 0.9, 0.9, 0.9, "plank")
    sc.cbox(-7.9, 0.9, cz - 1.4, 0.6, 0.6, 0.6, "plank")
    sc.cbox(-1.8, 0, cz - 1.3, 0.7, 1.0, 0.7, "wood")
    b = humanoid(sc, -6.6, cz - 1.0, "+z", shirt=(0.45, 0.33, 0.62), pants=(0.25, 0.2, 0.3), hair=(0.2, 0.15, 0.1))
    b(-0.27, 0.27, 1.92, 2.08, -0.27, 0.27, color=(0.85, 0.75, 0.45))
    b(-0.42, -0.18, 0.7, 1.6, -0.3, 0.3, color=(0.5, 0.36, 0.2))
    wares = {"wand": (-5.7, 2.14), "shield": (-4.85, 1.75), "potion": (-4.05, 1.48), "rune": (-3.3, 1.32)}
    wx = wares["wand"][0]
    sc.box(wx - 0.05, 1.0, cz - 0.05, wx + 0.05, 1.9, cz + 0.05, "wood")
    sc.box(wx - 0.12, 1.9, cz - 0.12, wx + 0.12, 2.14, cz + 0.12, "emis", color=(1.0, 0.8, 0.35))
    wx = wares["shield"][0]
    sc.box(wx - 0.34, 1.0, cz - 0.06, wx + 0.34, 1.75, cz + 0.04, "flat", color=(0.28, 0.40, 0.70))
    sc.box(wx - 0.10, 1.26, cz + 0.04, wx + 0.10, 1.50, cz + 0.08, "flat", color=AMBER, amp=0.02)
    wx = wares["potion"][0]
    sc.box(wx - 0.13, 1.0, cz - 0.13, wx + 0.13, 1.34, cz + 0.13, "flat", color=(0.85, 0.25, 0.25), amp=0.03)
    sc.box(wx - 0.06, 1.34, cz - 0.06, wx + 0.06, 1.48, cz + 0.06, "flat", color=(0.8, 0.7, 0.5))
    wx = wares["rune"][0]
    sc.box(wx - 0.16, 1.0, cz - 0.16, wx + 0.16, 1.32, cz + 0.16, "emis", color=(0.45, 0.75, 1.0))
    for lx in (cx0 - 0.1, cx1 + 0.1):
        sc.box(lx - 0.1, 2.1, cz + 0.8, lx + 0.1, 2.4, cz + 1.0, "emis", color=(1.0, 0.8, 0.4))
    # campfire and party (centre)
    fx, fz = 0.3, 0.6
    for ddx, ddz in [(-0.5, 0), (0.5, 0), (0, -0.5), (0, 0.5), (-0.38, -0.38), (0.38, 0.38), (-0.38, 0.38), (0.38, -0.38)]:
        sc.cbox(fx + ddx, 0, fz + ddz, 0.26, 0.2, 0.26, "rock")
    sc.box(fx - 0.38, 0.02, fz - 0.07, fx + 0.38, 0.16, fz + 0.07, "wood")
    sc.box(fx - 0.07, 0.02, fz - 0.38, fx + 0.07, 0.16, fz + 0.38, "wood")
    sc.cbox(fx, 0.14, fz, 0.34, 0.34, 0.34, "emis", color=(1.0, 0.55, 0.15))
    sc.cbox(fx, 0.44, fz, 0.22, 0.3, 0.22, "emis", color=(1.0, 0.75, 0.25))
    sc.cbox(fx + 0.03, 0.72, fz, 0.11, 0.22, 0.11, "emis", color=(1.0, 0.92, 0.55))
    sc.box(-1.2, 0, -1.9, 0.2, 0.38, -1.45, "wood")
    sc.box(fx + 1.0, 0, fz - 1.9, fx + 2.5, 0.38, fz - 1.45, "wood")
    units = {"you": (-1.5, 1.2), "kira": (2.3, 0.7), "bear": (0.5, -2.4), "owl": (3.5, -1.4), "toll": (7.9, 1.2)}
    tops = {}
    tops["you"] = mage(sc, *units["you"], "+x")
    tops["kira"] = knight(sc, *units["kira"], "-x")
    tops["bear"] = bear(sc, *units["bear"], "+x")
    tops["owl"] = owl(sc, *units["owl"], "-x")
    # tent (back centre)
    for i, (hw, y0, y1) in enumerate([(1.5, 0, 0.6), (1.15, 0.6, 1.15), (0.8, 1.15, 1.65), (0.42, 1.65, 2.1)]):
        sc.box(-1.6 - hw, y0, -5.6, -1.6 + hw, y1, -3.2, "flat", color=(0.80, 0.72, 0.55))
    sc.box(-1.95, 0, -3.2, -1.25, 1.2, -3.17, "flat", color=(0.25, 0.2, 0.16))
    # class banners (right, back)
    banners = {"mage": (4.3, (0.24, 0.44, 0.80)), "flame": (5.8, (0.80, 0.36, 0.20)), "ninja": (7.3, (0.30, 0.32, 0.38))}
    bz = -2.7
    for name, (bx, colr) in banners.items():
        sc.cbox(bx, 0, bz, 0.7, 0.3, 0.7, "brick")
        sc.cbox(bx, 0.3, bz, 0.14, 3.2, 0.14, "wood")
        sc.box(bx - 0.6, 3.3, bz - 0.06, bx + 0.6, 3.42, bz + 0.06, "wood")
        sc.box(bx - 0.5, 1.65, bz + 0.07, bx + 0.5, 3.3, bz + 0.13, "flat", color=colr, amp=0.05)
        sc.box(bx - 0.18, 2.3, bz + 0.13, bx + 0.18, 2.66, bz + 0.16, "flat", color=(0.95, 0.9, 0.78), amp=0.02)
        sc.box(bx - 0.5, 1.45, bz + 0.07, bx - 0.2, 1.65, bz + 0.13, "flat", color=colr, amp=0.05)
        sc.box(bx + 0.2, 1.45, bz + 0.07, bx + 0.5, 1.65, bz + 0.13, "flat", color=colr, amp=0.05)
    # stone gate (far right) and its keeper
    gx = 9.7
    sc.box(gx, 0, -2.2, gx + 1.2, 3.4, -1.2, "brick")
    sc.box(gx, 0, 1.6, gx + 1.2, 3.4, 2.6, "brick")
    sc.box(gx, 3.4, -2.2, gx + 1.2, 4.3, 2.6, "brick")
    sc.box(gx + 0.5, 0, -1.2, gx + 1.2, 3.4, 1.6, "flat", color=(0.08, 0.09, 0.12), amp=0.02)
    sc.box(gx + 1.2, 0, -9, gx + 2.4, 2.6, -2.2, "brick")
    sc.box(gx + 1.2, 0, 2.6, gx + 2.4, 2.6, 8, "brick")
    for lz in (-1.5, 1.9):
        sc.box(gx - 0.12, 2.2, lz - 0.1, gx, 2.5, lz + 0.1, "emis", color=(1.0, 0.8, 0.4))
    tb = humanoid(sc, *units["toll"], "-x", shirt=(0.40, 0.27, 0.16), pants=(0.25, 0.18, 0.12), hair=None, robe=True, skin=(0.80, 0.82, 0.84))
    tb(-0.29, 0.20, 1.40, 1.98, -0.29, 0.29, color=(0.33, 0.22, 0.13))
    tb(0.20, 0.29, 1.88, 1.98, -0.29, 0.29, color=(0.33, 0.22, 0.13))
    tb(0.10, 0.18, 0.0, 2.1, -0.64, -0.56, mat="wood")
    tops["toll"] = 1.98
    for (x, z, th, r, leaf) in [(-11.5, -5, 3.4, 1.7, "leaf"), (-13, 2.5, 3.2, 1.6, "leaf2"), (2.5, -9.5, 3.5, 1.7, "leaf"),
                                 (-6, -9, 3.1, 1.5, "leaf2"), (8.5, -9.5, 3.2, 1.6, "leaf"), (15.5, -6, 3.4, 1.7, "leaf2")]:
        tree(sc, x, z, th, r, leaf)
    for (x, z) in [(-16, -8), (5.5, -13), (-1, -14)]:
        pine(sc, x, z)
    avoid = [(x, z, 1.2) for x, z in units.values()] + [(0.5, 0, 6.5), (-4.9, -1.3, 3.3)]
    scatter(sc, rng, 200, (-15, 16), (-12, 6), avoid)
    cam = Cam((-3.3, 4.3, 11.6), (1.05, 1.25, -1.0), fov=47)
    fire = cam.screen((fx, 0.6, fz))
    wand_tip = cam.screen((wares["wand"][0], 2.0, cz))
    rune = cam.screen((wares["rune"][0], 1.15, cz))
    render(sc, cam, out, sky_top=(0.30, 0.42, 0.72), sky_hor=(0.98, 0.78, 0.60), fog_color=(0.93, 0.76, 0.62), fog_density=0.012,
           light=np.array([[0.82, 0.52], [0.40, 0.95], [0.46, 0.70]], np.float32), tint=(1.03, 0.97, 0.92), shadow_strength=0.45,
           glows=[(fire[0], fire[1], 95, (1.0, 0.55, 0.2), 0.34), (wand_tip[0], wand_tip[1], 26, (1.0, 0.8, 0.4), 0.22), (rune[0], rune[1], 22, (0.4, 0.7, 1.0), 0.2)],
           plights=[((fx, 0.9, fz), (1.0, 0.62, 0.30), 2.8, 0.85)])
    anchors = {k: cam.screen((units[k][0], tops[k] + 0.3, units[k][1])) for k in units}
    anchors.update({"ware_" + k: cam.screen((x, top + 0.22, cz)) for k, (x, top) in wares.items()})
    anchors.update({"ware_base_" + k: cam.screen((x, 1.0, cz)) for k, (x, top) in wares.items()})
    anchors.update({"banner_" + k: cam.screen((bx, 3.6, bz)) for k, (bx, _) in banners.items()})
    anchors.update({"banner_foot_" + k: cam.screen((bx, 0.0, bz + 0.5)) for k, (bx, _) in banners.items()})
    anchors["fire"] = fire
    anchors["fire_top"] = cam.screen((fx, 1.3, fz))
    anchors["gate_top"] = cam.screen((gx, 4.5, 0.2))
    anchors["gate_mid"] = cam.screen((gx, 1.7, 0.2))
    anchors["stall_top"] = cam.screen(((cx0 + cx1) / 2, 3.1, cz))
    anchors["awning_l"] = cam.screen((cx0 - 0.3, 2.88, cz + 1.05))
    anchors["awning_r"] = cam.screen((cx1 + 0.3, 2.88, cz + 1.05))
    anchors["merchant"] = cam.screen((-6.6, 2.3, cz - 1.0))
    return anchors


if __name__ == "__main__":
    which = sys.argv[1]
    out = sys.argv[2]
    a = battle(out) if which == "battle" else camp(out)
    print(json.dumps(a))
