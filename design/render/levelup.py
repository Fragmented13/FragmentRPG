"""The camp scene again, seen from close by the fire, with three level-up picks risen from it.

    python3 levelup.py out/levelup.png      (prints the screen anchors as JSON)

It takes the camp's scene as scenes.camp builds it (its render call is swapped for one that only hands the scene
over), adds three glowing slabs over the fire with the embers that carry them up, and renders from its own camera.
The board lays one card on each slab, so the slabs' screen rectangles are what it needs (slab_<name>: left, top,
right, bottom).
"""
import json
import sys

import numpy as np

import scenes
import vox

cap = {}
HALF_W = 1.125


def grab(sc, cam, out, **kw):
    cap["sc"] = sc


def main(out):
    real = scenes.render
    scenes.render = grab
    scenes.camp("unused.png")
    scenes.render = real
    sc = cap["sc"]
    fx, fz = 0.3, 0.6
    # name: centre x, bottom, top, z, colour, half width. The one being looked at is larger and nearer.
    picks = {
        "skill": (-2.40, 2.95, 4.38, 0.10, (0.35, 0.66, 0.90), HALF_W),
        "evolve": (0.30, 3.10, 4.80, 0.30, (0.91, 0.45, 0.29), 1.32),
        "trait": (3.00, 2.95, 4.38, 0.10, (0.95, 0.71, 0.25), HALF_W),
    }
    for cx, y0, y1, z, colr, hw in picks.values():
        sc.box(cx - hw, y0, z - 0.04, cx + hw, y1, z + 0.04, "emis", color=colr)
        dark = tuple(0.45 * c for c in colr)
        sc.box(cx - hw + 0.06, y0 - 0.07, z - 0.10, cx + hw + 0.06, y1 - 0.07, z - 0.05, "emis", color=dark)
    rng = np.random.default_rng(5)
    for cx, y0, y1, z, colr, hw in picks.values():
        for t in np.linspace(0.12, 0.97, 11):
            ex = fx + (cx - fx) * t ** 1.5 + rng.uniform(-0.08, 0.08)
            ey = 0.95 + (y0 - 0.95) * t ** 0.75 + rng.uniform(-0.05, 0.05)
            ez = fz + (z - fz) * t
            s = 0.03 + 0.025 * (1 - t)
            sc.box(ex - s, ey - s, ez - s, ex + s, ey + s, ez + s, "emis", color=colr)
    cam = vox.Cam((0.3, 3.1, 8.6), (0.3, 1.95, 0.3), fov=44)
    fire = cam.screen((fx, 0.6, fz))
    glows = [(fire[0], fire[1], 120, (1.0, 0.55, 0.2), 0.36)]
    plights = [((fx, 0.9, fz), (1.0, 0.62, 0.30), 3.0, 1.0)]
    for cx, y0, y1, z, colr, hw in picks.values():
        g = cam.screen((cx, (y0 + y1) / 2, z))
        glows.append((g[0], g[1], 170, colr, 0.14))
        plights.append(((cx, y0 - 0.3, z + 0.6), colr, 1.6, 0.35))
    vox.render(sc, cam, out, sky_top=(0.20, 0.27, 0.52), sky_hor=(0.93, 0.62, 0.48), fog_color=(0.80, 0.60, 0.52),
               fog_density=0.014, light=np.array([[0.74, 0.47], [0.36, 0.86], [0.42, 0.63]], np.float32),
               tint=(1.02, 0.95, 0.92), shadow_strength=0.45, glows=glows, plights=plights)
    a = {}
    for k, (cx, y0, y1, z, _, hw) in picks.items():
        tl = cam.screen((cx - hw, y1, z))
        br = cam.screen((cx + hw, y0, z))
        a["slab_" + k] = [tl[0], tl[1], br[0], br[1]]
    a["fire"] = fire
    a["you"] = cam.screen((-1.5, 2.75, 1.2))
    a["kira"] = cam.screen((2.3, 2.5, 0.7))
    print(json.dumps(a))


if __name__ == "__main__":
    main(sys.argv[1])
