"""An event on the road: the toll keeper at a bridge, the party of four walking up. python3 event.py out/event.png"""
import json, sys
import numpy as np
from vox import Scene, Cam, render, humanoid, tree, pine, scatter
from scenes import backdrop, mage, knight, bear, owl, ring, AMBER

out = sys.argv[1]
rng = np.random.default_rng(23)
sc = Scene()
backdrop(sc, rng, far=-28)
# the road, left to right
sc.cbox(1.0, 0.0, 0.6, 36, 0.014, 3.0, "path")
for i in range(40):
    px, pz = rng.uniform(-14, 16), rng.choice([-1.2, 2.4]) + rng.uniform(-0.3, 0.3)
    sc.cbox(round(px * 2) / 2, 0.0, round(pz * 2) / 2, 0.5, 0.014, 0.5, "path")
# the river and its banks
rx0, rx1 = 5.7, 8.5
sc.box(rx0, 0.0, -28, rx1, 0.03, 14, "flat", color=(0.22, 0.50, 0.80), amp=0.05, noshadow=True)
for i in range(26):
    z = rng.uniform(-24, 11)
    x = rng.uniform(rx0 + 0.3, rx1 - 0.9)
    sc.box(x, 0.03, z, x + rng.uniform(0.4, 0.8), 0.034, z + 0.12, "flat", color=(0.62, 0.82, 0.96), amp=0.02, noshadow=True)
for bx in (rx0 - 0.28, rx1):
    sc.box(bx, 0, -28, bx + 0.28, 0.14, -1.0, "rock")
    sc.box(bx, 0, 2.2, bx + 0.28, 0.14, 14, "rock")
# the bridge
bz0, bz1 = -0.95, 2.15
sc.box(rx0 - 0.9, 0.0, bz0, rx1 + 0.9, 0.42, bz1, "plank")
sc.box(rx0 - 1.5, 0.0, bz0, rx0 - 0.9, 0.22, bz1, "plank")
sc.box(rx1 + 0.9, 0.0, bz0, rx1 + 1.5, 0.22, bz1, "plank")
for pz in (bz0 + 0.06, bz1 - 0.06):
    for px in (rx0 - 0.8, (rx0 + rx1) / 2, rx1 + 0.8):
        sc.cbox(px, 0.42, pz, 0.18, 0.95, 0.18, "wood")
    sc.box(rx0 - 0.85, 1.16, pz - 0.07, rx1 + 0.85, 1.28, pz + 0.07, "wood")
# the toll hut, its lantern, the barrier and the coin chest
hx, hz = 2.6, -3.0
sc.cbox(hx, 0, hz, 2.0, 1.9, 1.7, "brick")
sc.cbox(hx, 1.9, hz, 2.5, 0.22, 2.2, "plank")
sc.cbox(hx, 2.12, hz, 1.6, 0.2, 1.4, "plank")
sc.box(hx - 0.35, 0.95, hz + 0.85, hx + 0.35, 1.5, hz + 0.88, "emis", color=(1.0, 0.80, 0.42))
sc.box(hx + 0.55, 0, hz + 0.85, hx + 0.95, 1.35, hz + 0.88, "flat", color=(0.25, 0.18, 0.12))
lx, lz = 4.35, -1.25
sc.cbox(lx, 0, lz, 0.14, 2.4, 0.14, "wood")
sc.box(lx - 0.45, 2.3, lz - 0.05, lx + 0.05, 2.4, lz + 0.05, "wood")
sc.cbox(lx - 0.36, 1.98, lz, 0.2, 0.3, 0.2, "emis", color=(1.0, 0.80, 0.40))
gx = rx0 - 1.75
for pz in (bz0 - 0.1, bz1 + 0.1):
    sc.cbox(gx, 0, pz, 0.2, 1.25, 0.2, "wood")
for i, z0 in enumerate(np.arange(bz0, bz1, 0.62)):
    sc.box(gx - 0.06, 0.98, z0, gx + 0.06, 1.12, min(bz1, z0 + 0.62), "flat", color=(0.84, 0.25, 0.20) if i % 2 == 0 else (0.94, 0.92, 0.86), amp=0.02)
cxh, czh = 2.75, -0.75
sc.cbox(cxh, 0, czh, 0.62, 0.42, 0.46, "plank")
sc.cbox(cxh, 0.42, czh, 0.66, 0.1, 0.5, "flat", color=AMBER, amp=0.02)
# the keeper, and the party walking up
units = {"toll": (3.1, 0.75), "you": (-0.7, 0.75), "kira": (-2.5, -0.15), "bear": (-4.3, 1.75), "owl": (-2.3, 2.05)}
tops = {}
tb = humanoid(sc, *units["toll"], "-x", shirt=(0.40, 0.27, 0.16), pants=(0.25, 0.18, 0.12), hair=None, robe=True, skin=(0.80, 0.82, 0.84))
tb(-0.29, 0.20, 1.40, 1.98, -0.29, 0.29, color=(0.33, 0.22, 0.13))
tb(0.20, 0.29, 1.88, 1.98, -0.29, 0.29, color=(0.33, 0.22, 0.13))
tb(0.10, 0.18, 0.0, 2.1, -0.64, -0.56, mat="wood")
tops["toll"] = 1.98
tops["you"] = mage(sc, *units["you"], "+x")
tops["kira"] = knight(sc, *units["kira"], "+x")
tops["bear"] = bear(sc, *units["bear"], "+x")
tops["owl"] = owl(sc, *units["owl"], "+x")
# the far bank: a signpost and the wood the road goes into
sx, sz = 10.6, -1.3
sc.cbox(sx, 0, sz, 0.14, 1.9, 0.14, "wood")
sc.box(sx - 0.1, 1.35, sz - 0.05, sx + 0.9, 1.7, sz + 0.05, "plank")
for (x, z, th, r, leaf) in [(-9.5, -4.5, 3.4, 1.7, "leaf"), (-13, 3.2, 3.2, 1.6, "leaf2"), (-6.5, -9.5, 3.2, 1.6, "leaf2"), (0.5, -8.5, 3.5, 1.7, "leaf"),
                             (11.5, -5.5, 3.2, 1.6, "leaf"), (14.5, -1.8, 3.6, 1.8, "leaf2"), (13.0, 3.4, 3.2, 1.6, "leaf"), (17, -7, 3.4, 1.7, "leaf2"),
                             (10.2, -10, 3.0, 1.5, "leaf2"), (-14.5, -8, 3.4, 1.7, "leaf"), (16.5, 2.5, 3.0, 1.5, "leaf")]:
    tree(sc, x, z, th, r, leaf)
for (x, z) in [(-17, -6), (4.0, -13), (-2, -14.5), (19, -11)]:
    pine(sc, x, z)
for (x, z, a, b, c) in [(-7.4, 3.4, 1.0, 0.6, 0.9), (-7.9, 4.0, 0.6, 0.35, 0.6), (9.6, 3.6, 1.1, 0.7, 0.9), (4.9, 3.3, 0.7, 0.45, 0.6), (-11, -2.2, 0.9, 0.5, 0.8)]:
    sc.cbox(x, 0, z, a, b, c, "rock")
avoid = [(x, z, 1.2) for x, z in units.values()] + [(1.0, 0.6, 3.2), (-6, 0.6, 3.2), (-12, 0.6, 3.2), (12, 0.6, 3.2), (7.1, -8, 2.2), (7.1, -3, 2.2),
                                                     (7.1, 3, 2.2), (7.1, 6, 2.2), (7.1, 0.6, 3.0), (hx, hz, 2.0)]
scatter(sc, rng, 240, (-15, 17), (-12, 6), avoid)
ring(sc, *units["you"])
cam = Cam((-0.9, 3.9, 11.3), (1.3, 1.2, -0.4), fov=46)
lamp = cam.screen((lx - 0.36, 2.1, lz))
win = cam.screen((hx, 1.2, hz + 0.9))
render(sc, cam, out, sky_top=(0.33, 0.54, 0.86), sky_hor=(0.97, 0.87, 0.70), fog_color=(0.94, 0.86, 0.72), fog_density=0.011,
       tint=(1.03, 0.99, 0.93), shadow_strength=0.45,
       glows=[(lamp[0], lamp[1], 30, (1.0, 0.8, 0.4), 0.22), (win[0], win[1], 28, (1.0, 0.8, 0.4), 0.16)])
anchors = {k: cam.screen((units[k][0], tops[k] + 0.3, units[k][1])) for k in units}
anchors.update({k + "_feet": cam.screen((units[k][0], 0, units[k][1])) for k in units})
anchors["bridge"] = cam.screen(((rx0 + rx1) / 2, 0.45, 0.6))
anchors["bridge_top"] = cam.screen(((rx0 + rx1) / 2, 1.4, bz0))
anchors["hut_top"] = cam.screen((hx, 2.5, hz))
anchors["barrier"] = cam.screen((gx, 1.1, 0.6))
anchors["sign"] = cam.screen((sx + 0.4, 1.9, sz))
anchors["chest"] = cam.screen((cxh, 0.6, czh))
print(json.dumps({k: [round(v[0]), round(v[1])] for k, v in anchors.items()}))
