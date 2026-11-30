"""P3.1's stage as a mock: seats in two arcs, 6.5 blocks between the two fronts, a side-on lens of 44 degrees, a clean
floor. It also measures the step's bar: how much of each unit another unit covers, and how tall each side stands on
screen. Original stand-in art only.

python3 stage3.py still | cast | portraits | all   (out/p3/: stage.png 1920x1080, meta.json, m_<unit>.png, p_<unit>.png;
                                                    cast: the same with the mage's staff up, stage_cast.png)
"""
import json
import os
import sys
import numpy as np
from PIL import Image
import vox
from vox import Scene, Cam, render, tree, pine, scatter, W, H, SS
from scenes import backdrop, mage, knight, goblin, owl, wolf, bear, boar

OUT = "/home/claude/render/out/p3/"
os.makedirs(OUT, exist_ok=True)
FW, FH = 1920, 1080                       # the game's window: every later layer is drawn at this size
EYE, TGT, FOV = (-1.5, 3.5, 12.6), (-0.3, 0.35, 0.3), 44
SKY = dict(sky_top=(0.30, 0.52, 0.86), sky_hor=(0.80, 0.88, 0.95), fog_color=(0.78, 0.87, 0.95), fog_density=0.010,
           shadow_strength=0.5)
cam = Cam(EYE, TGT, fov=FOV)

# name: (x, z, builder, facing, side). x runs along the lane (party at -x), z toward the camera.
UNITS = {
    "kira": (-3.25, 0.9, knight, "+x", 0),
    "you": (-4.6, -1.4, mage, "+x", 0),
    "owl": (-5.5, -2.5, owl, "+x", 0),
    "bear": (-6.3, 2.1, bear, "+x", 0),
    "boar": (3.25, 0.9, boar, "-x", 1),
    "goblin": (5.6, -1.5, goblin, "-x", 1),
    "wolf": (5.7, 2.3, wolf, "-x", 1),
}
NAMES = {"kira": "Kira", "you": "Mage", "owl": "Owl", "bear": "Bear", "boar": "Iron Boar", "goblin": "Goblin Sapper",
         "wolf": "Ash Wolf"}


def tagged(sc, start, tag):
    for i in range(start, len(sc.boxes)):
        b = sc.boxes[i]
        o = dict(b[7])
        o["tag"] = tag
        sc.boxes[i] = b[:7] + (o,)


def floor(sc, rng):
    """A worn dirt floor under the whole fight, ragged at the edge, with a paler lane down the middle."""
    for px, pz, sx, sz in [(0.0, 0.6, 17.0, 6.6), (0.0, 0.6, 15.0, 8.0), (-5.0, 0.9, 6.0, 8.6), (5.0, 0.9, 6.0, 8.6)]:
        sc.cbox(px, 0.0, pz, sx, 0.014, sz, "path")
    for i in range(110):
        px, pz = rng.uniform(-9.4, 9.4), rng.uniform(-4.4, 5.6)
        sc.cbox(round(px * 2) / 2, 0.0, round(pz * 2) / 2, 0.5, 0.014, 0.5, "path")


def stage_scene(units=True, poses=None):
    rng = np.random.default_rng(11)
    sc = Scene()
    backdrop(sc, rng)
    floor(sc, rng)
    for (x, z, th, r, leaf) in [(-12.5, -6.5, 3.4, 1.7, "leaf"), (11.5, -7.5, 3.0, 1.5, "leaf2"), (-17, -2.5, 3.2, 1.6, "leaf2"),
                                 (16.5, -3.5, 3.6, 1.8, "leaf"), (-6.5, -10.5, 3.2, 1.6, "leaf2"), (1.5, -12, 3.5, 1.7, "leaf"),
                                 (7.5, -11, 3.0, 1.5, "leaf2"), (-13.5, -13, 3.4, 1.7, "leaf"), (17, -12, 3.3, 1.6, "leaf")]:
        tree(sc, x, z, th, r, leaf)
    for (x, z) in [(-19, -8), (21, -9), (4.5, -16), (-2, -17)]:
        pine(sc, x, z)
    for (x, z, sx, sy, sz) in [(0.6, -6.4, 1.6, 0.9, 1.2), (1.7, -6.9, 0.9, 0.55, 0.8), (10.6, -4.6, 1.2, 0.8, 1.0),
                               (-10.6, -4.2, 1.0, 0.6, 0.9), (-11.1, -3.6, 0.6, 0.35, 0.6)]:
        sc.cbox(x, 0, z, sx, sy, sz, "rock")
    scatter(sc, rng, 260, (-20, 21), (-14, 7), [(0.0, 0.6, 10.5), (-6.0, 0.6, 5.5), (6.0, 0.6, 5.5)])
    if units:
        for i, (k, (x, z, fn, facing, side)) in enumerate(UNITS.items()):
            n = len(sc.boxes)
            (poses or {}).get(k, fn)(sc, x, z, facing)
            tagged(sc, n, i + 1)
    return sc


def down(buf, size=(FW, FH)):
    """The renderer's supersampled float picture as an 8-bit image at the game's size."""
    return Image.fromarray((np.clip(buf, 0, 1) * 255 + 0.5).astype(np.uint8)).resize(size, Image.LANCZOS)


def to_screen(p):
    sx, sy, _z = cam.project(p)
    k = FW / (W * SS)
    return [round(float(sx[0]) * k, 1), round(float(sy[0]) * k, 1)]


def cmd_still(tag="", poses=None):
    poses = poses or {}
    sc = stage_scene(poses=poses)
    L = {}
    render(sc, cam, None, layers=L, **SKY)
    down(L["img"]).save(OUT + "stage%s.png" % tag)
    if not tag:
        bare = {}
        render(stage_scene(units=False), cam, None, layers=bare, **SKY)
        down(bare["img"]).save(OUT + "stage_bare.png")
    meta = {"size": [FW, FH], "eye": EYE, "target": TGT, "fov": FOV, "units": {}}
    k = FW / (W * SS)
    for i, (name, (x, z, fn, facing, side)) in enumerate(UNITS.items()):
        solo = Scene()
        top = poses.get(name, fn)(solo, x, z, facing)
        tagged(solo, 0, 1)
        S = {}
        render(solo, cam, None, layers=S, **SKY)
        whole = S["tag"] == 1
        seen = L["tag"] == i + 1
        ys, xs = np.where(whole)
        box = [round(xs.min() * k), round(ys.min() * k), round(xs.max() * k), round(ys.max() * k)]
        alpha = Image.fromarray((seen * 255).astype(np.uint8)).resize((FW, FH), Image.LANCZOS)
        alpha.save(OUT + "m%s_" % tag + name + ".png")
        meta["units"][name] = dict(name=NAMES[name], side=side, x=x, z=z, feet=to_screen((x, 0, z)), top=to_screen((x, top, z)),
                                   box=box, tall=box[3] - box[1], shown=round(float(seen.sum()) / float(whole.sum()), 3))
        print("%-7s box %s  tall %4d px  shown %5.1f%%" % (name, box, box[3] - box[1], 100 * meta["units"][name]["shown"]))
    e = np.array(EYE)
    for name in ("boar", "goblin", "wolf"):
        x, z = UNITS[name][0], UNITS[name][1]
        ratio = float(np.linalg.norm(e - (-x, 1.0, z)) / np.linalg.norm(e - (x, 1.0, z)))
        meta["units"][name]["mirror"] = round(ratio, 2)
        print("a unit at %s's seat stands %.0f%% as tall as at the mirrored ally seat" % (name, 100 * ratio))
    json.dump(meta, open(OUT + "meta%s.json" % tag, "w"), indent=1)


def cmd_portraits():
    """Each unit's head from three quarters, cut out on nothing, for the turn rail and the plates."""
    for name, (x, z, fn, facing, side) in UNITS.items():
        sc = Scene()
        top = fn(sc, 0.0, 0.0, facing)
        tagged(sc, 0, 1)
        d = 1 if facing == "+x" else -1
        # where the face is, from the unit's top down, and how much of it the picture takes
        fwd, drop, span = {"kira": (0.05, 0.42, 1.0), "you": (0.05, 0.72, 1.3), "owl": (0.05, 0.30, 0.8),
                           "bear": (1.02, 0.44, 1.3), "boar": (0.86, 0.40, 1.2), "goblin": (0.05, 0.66, 1.05),
                           "wolf": (0.80, 0.26, 1.0)}[name]
        hx, hy = d * fwd, top - drop
        eye = (hx + d * 3.4, hy + 0.9, 3.6)
        c = Cam(eye, (hx, hy, 0.0), fov=2 * np.degrees(np.arctan(span / 2 / np.linalg.norm(np.array(eye) - (hx, hy, 0)))))
        L = {}
        render(sc, c, None, layers=L, sky_top=(0.5, 0.5, 0.5), sky_hor=(0.5, 0.5, 0.5), fog_color=(0.5, 0.5, 0.5),
               fog_density=0.0, shadow_strength=0.35)
        a = (L["tag"] == 1).astype(np.float32)
        rgba = np.dstack([np.clip(L["img"], 0, 1), a])
        hh = H * SS
        x0 = (W * SS - hh) // 2
        im = Image.fromarray((rgba[:, x0:x0 + hh] * 255 + 0.5).astype(np.uint8), "RGBA").resize((384, 384), Image.LANCZOS)
        im.save(OUT + "p_" + name + ".png")
        print("portrait", name)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("still", "all"):
        cmd_still()
    if what in ("cast", "all"):
        import motion                                  # the mage with the staff up, from the motion board
        cmd_still("_cast", {"you": motion.mage_cast})
    if what in ("portraits", "all"):
        cmd_portraits()
