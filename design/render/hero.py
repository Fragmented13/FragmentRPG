"""The mage up close in the camp at dusk, for the hero menu: the same scene scenes.camp builds, from a camera near
the hero. Prints the screen anchors of the places the gear callouts point at.

    python3 hero.py out/hero.png
"""
import json
import sys

import numpy as np

import scenes
import vox

cap = {}


def grab(sc, cam, out, **kw):
    cap["sc"] = sc


def main(out):
    real = scenes.render
    scenes.render = grab
    scenes.camp("unused.png")
    scenes.render = real
    sc = cap["sc"]
    fx, fz = 0.3, 0.6
    mx, mz = -1.5, 1.2
    cam = vox.Cam((1.5, 2.0, 5.6), (-0.21, 1.15, 0.63), fov=40)
    fire = cam.screen((fx, 0.6, fz))
    vox.render(sc, cam, out, sky_top=(0.20, 0.27, 0.52), sky_hor=(0.93, 0.62, 0.48), fog_color=(0.80, 0.60, 0.52),
               fog_density=0.014, light=np.array([[0.74, 0.47], [0.36, 0.86], [0.42, 0.63]], np.float32),
               tint=(1.02, 0.95, 0.92), shadow_strength=0.45, glows=[(fire[0], fire[1], 150, (1.0, 0.55, 0.2), 0.36)],
               plights=[((fx, 0.9, fz), (1.0, 0.62, 0.30), 3.0, 1.0)])
    a = dict(fire=fire, hat=cam.screen((mx, 2.3, mz)), head=cam.screen((mx, 1.7, mz)), chest=cam.screen((mx, 1.25, mz)),
             legs=cam.screen((mx, 0.4, mz)), feet=cam.screen((mx, 0.0, mz)), staff_top=cam.screen((mx + 0.16, 2.3, mz + 0.6)),
             staff_mid=cam.screen((mx + 0.16, 1.2, mz + 0.6)), off_hand=cam.screen((mx, 1.0, mz - 0.45)),
             hand=cam.screen((mx + 0.2, 1.0, mz + 0.45)))
    print(json.dumps(a))


if __name__ == "__main__":
    main(sys.argv[1])
