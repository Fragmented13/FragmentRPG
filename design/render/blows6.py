"""How a blow lands (Dec 24, 2026): the pictures of blows6 are built, not only drawn. (Its page is written at the end of the work.)

python3 blows6.py look <Name> [frames]      a landing on four grounds at fight size
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import hawk5 as H
import prop3 as P
from blocky import q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403


def spread(n, i, seed, wobble=0.3):
    return TAU * (i + rnd(i, seed, -wobble, wobble)) / n


def blunt(foe=False):
    r = Rig("Blunt_Blow", 62, seed=11)
    pics = []
    times = [0, 2, 4, 6, 8, 11, 14, 18, 22, 27, 33, 40, 48]
    for i, t in enumerate(times):
        a = Art(3.0, 2.7)
        # the wave ahead of the blow
        if 1 <= i <= 6:
            q = i - 1
            a.crescent((-0.35 + 0.16 * q, 0.0), 0.98 + 0.05 * q, 0.95 + 0.06 * q, 0.0, -1.05, 1.05, 0.0, 1.0, [0.30, 0.28, 0.23, 0.17, 0.12, 0.08][q], GOLD, peak=0.5, worn=[0, 0, 0.1, 0.3, 0.55, 0.8][q],
                       bright=[1, 1, .95, .85, .72, .6][q], salt=33, rim=2 if q < 4 else 1)
        if i == 0:
            a.cut_star(0, 0, 9, 1.10, 0.52, SMOKE, 0.15, 0.6, 0.2, 1.3, 0.35, 31, rim=0, low=0.0)
            a.cut_star(0, 0, 9, 0.66, 0.34, GOLD, 1.0, 0.5, 0.2, 1.2, 0.3, 31, rim=0, low=0.45)
            for y, x0 in ((0.26, -1.45), (0.0, -1.5), (-0.27, -1.4)):
                m = a.stroke(x0, y, -0.55, y * 0.7, 0.01, 0.055)
                a.lay(m, 0.95, GOLD)
                a.rim(SMOKE, 0.0, 1, of=m)
        elif i == 1:
            a.cut_star(0, 0, 9, 1.30, 0.62, GOLD, 1.0, 0.62, 0.2, 1.35, 0.32, 31, rim=2, low=0.30)
        elif i == 2:
            a.cut_star(0, 0, 9, 1.36, 0.50, GOLD, 1.0, 0.55, 0.2, 1.7, 0.32, 31, rim=2, low=0.26)
        elif i == 3:
            a.cut_star(0, 0, 9, 1.40, 0.34, GOLD, 0.95, 0.5, 0.2, 2.4, 0.32, 31, rim=2, low=0.22)
        # its rays, flung off
        if 4 <= i <= 9:
            q = (t - 7) / 24.0
            for k in range(9):
                ang = 0.2 + TAU * k / 9
                far = 1.36 * (1 - 0.32 * float(D._hash(k, 3, 31)))
                x = 0.62 + 0.62 * out(q, 2.2) * (0.7 + 0.5 * far)
                long = 0.30 * far * (1 - q) ** 0.8
                f, u, v = a.spindle(x * math.cos(ang), x * math.sin(ang), ang, long, 0.075 * (1 - 0.6 * q), 0.9)
                m = f > 0
                a.lay(m, 0.86 - 0.42 * q + 0.14 * np.sign(v), GOLD)
                a.rim(GOLD, 0.0, 1, of=m)
        # what it left: a dent with hot cracks
        if i >= 3:
            q = (t - 6) / 46.0
            for k in range(6):
                ang = 0.5 + TAU * k / 6 + rnd(k, 41, -0.3, 0.3)
                far = rnd(k, 42, 0.26, 0.44) * (1 - 0.55 * max(0, q - 0.4) / 0.6)
                pts = zigzag(0.06 * math.cos(ang), 0.06 * math.sin(ang), far * math.cos(ang), far * math.sin(ang), 3, 0.05, 43 + k)
                a.line(pts, 0.042 * (1 - 0.6 * q), 0.012, max(0.12, 0.95 - 0.95 * q), GOLD, rim=1, rim_ramp=SMOKE)
        pics.append(a)
    r.draw(pics, times, 56)
    # dust, in blocks
    for i in range(11):
        ang = spread(11, i, 51)
        ahead = 0.5 + 0.5 * math.cos(ang)
        v = (rnd(i, 52, 5.0, 6.4) + 1.6 * ahead)
        size = (12, 15, 18)[i % 3] + int(2 * ahead)
        way = rolls((4, CHEST - 6, 8), (v * math.cos(ang), v * math.sin(ang) * 0.72, rnd(i, 53, -3.4, 3.0)), 60 + i, 3, 40 + int(rnd(i, 54, 0, 12)), 1.15, 0.13, 0.12)
        r.block("Puff%d" % (i + 1), (size, size, size), puff(SMOKE, i, 4), way)
    # chips
    for i in range(7):
        ang = spread(7, i, 61)
        v = rnd(i, 62, 1.8, 3.4)
        s = (5, 7, 9)[i % 3]
        r.block("Chip%d" % (i + 1), (s, s, max(3, s - 2)), chunk(ROCK, i), thrown((0, CHEST - 4, 10), (v * math.cos(ang) + 0.8, rnd(i, 63, 1.4, 4.0), v * math.sin(ang) * 0.6 + 0.8), 70 + i, 3, 40))
    return r


ALL = {"Blunt_Blow": blunt}


# ------------------------------------------------------------------------------------------------ looked at
_FIGS = {}


def body(kind, tall, faces_right, white=False):
    """A stand-in of ours as tall as the one it stands for."""
    import stand5 as T
    if kind not in _FIGS:
        rig = T.FIGURES[kind]()
        rig.sc.finalize([rig.root])
        atlas, _w, _h = B.pack_atlas([rig.root], width=256)
        model = B.to_json([rig.root])
        ys = np.concatenate([np.asarray(f["verts"])[:, 1] for f in B.flatten(model)])
        _FIGS[kind] = (model, atlas, float(ys.min()), float(ys.max()))
    model, atlas, lo, hi = _FIGS[kind]
    faces = B.flatten(model)
    for f in faces:
        f["verts"] = np.asarray(f["verts"], float) - (0, lo, 0)
    tex = atlas
    if white:
        tex = atlas.copy()
        tex[..., :3] = 255
    return H.put(faces, (0, 0, 0), 90 if faces_right else -90, tall * PX / (hi - lo)), tex


WHO = {"hero": ("Warrior", (0.23, 0.20, 0.39, 1.89), True), "tank": ("Tank", (0.23, 0.20, 0.39, 1.89), True), "mage": ("Mage", (0.23, 0.20, 0.39, 1.89), True),
       "healer": ("Healer", (0.23, 0.20, 0.39, 1.89), True), "foe": ("tusker", (0.84, 0.21, 0.85, 2.31), False), "rotter": ("rotter", (0.45, 0.14, 0.42, 1.81), False), "small": ("rotter", (0.54, 0.38, 0.67, 1.63), False)}


def at_body(kind, special=False, eye=P.EYE):
    """Where a landing hangs for this one: (size, place, turn)."""
    _k, box, right = WHO[kind]
    if right:                                       # one of the band faces +x: hit_place is written for an enemy
        scale, (x, y, z), turn = P.hit_place(box, (-eye[0], eye[1], eye[2]), special, FRONT / PX, 0.0)
        return scale, (-x, y, z), -turn
    return P.hit_place(box, eye, special, FRONT / PX, 0.0)


BUILT = {}


def built(name):
    if name not in BUILT:
        rig = ALL[name]()
        BUILT[name] = (rig,) + rig.build()
    return BUILT[name]


def scene(names, frame, who="hero", ground="meadow", size=(330, 300), block=90.0, mirror=None, night=False, look=(0, 0.95, 0), reel=0):
    """One moment: landings [(name, frames late)] on a body, on one of the grounds, a block so many pixels wide."""
    kind, box, right = WHO[who]
    lawn, l_atlas = H.floor(ground, 8)
    white = 0 <= frame < 6
    faces, tex = body(kind, box[3], right, white)
    for f in faces:
        f["tex"] = 1
        if white:
            f["shading"] = "fullbright"
    textures = [l_atlas, tex]
    faces += H.put(B.flatten(lawn, texture_id=0))
    for name, late in names:
        rig, model, atlas, clip, n = built(name)
        f = frame - late
        if f < 0 or f > rig.end:
            continue
        flip = right if mirror is None else mirror
        m, c = B.mirrored(model, clip) if flip and not rig.foe else (model, clip)
        mine = B.flatten(m, pose=B.sample_anim(c, f), texture_id=len(textures))
        textures.append(atlas)
        if rig.ground:
            H.put(mine, (0, 0.02, 0), 0)
        else:
            scale, at, turn = at_body(who)
            H.put(mine, at, turn, scale)
        faces += mine
    e, at = np.array(P.EYE, float) * PX + np.array(look, float) * PX, np.array(look, float) * PX
    fov = 2 * math.degrees(math.atan(size[1] / block * PX / 2 / float(np.linalg.norm(e - at))))
    return B.render(faces, textures, tuple(e), tuple(at), size=size, fov=fov, ssaa=2, flat_light=0.42 if night else 0.97, bloom=0.22,
                    bg_top=(26, 30, 60) if night else (120, 176, 232), bg_bottom=(40, 44, 78) if night else (168, 206, 236)).convert("RGB")


OUT = os.environ.get("BLOWS_OUT", "/home/claude/swarm-2026-12-21/y4-blows/out/")
GROUNDS = ("meadow", "earth", "sand", "snow")


def look(names, frames, path, who="hero", grounds=GROUNDS, size=(290, 270), block=90.0, night=False):
    board = Image.new("RGB", ((size[0] + 4) * len(frames), (size[1] + 4) * len(grounds)), (16, 18, 24))
    for g, ground in enumerate(grounds):
        for i, f in enumerate(frames):
            board.paste(scene(names, f, who, ground, size, block, night=night), (i * (size[0] + 4), g * (size[1] + 4)))
            if g == 0:
                P.label(board, (i * (size[0] + 4) + 6, 4), "%.2f s" % (f / 60.0))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[1:]
    if a and a[0] == "look":
        names = [(n.split("+")[0], int(n.split("+")[1]) if "+" in n else 0) for n in a[1].split(",")]
        frames = [int(x) for x in a[2].split(",")] if len(a) > 2 else [1, 3, 5, 8, 14, 24, 38]
        who = a[3] if len(a) > 3 else "hero"
        grounds = a[4].split(",") if len(a) > 4 else GROUNDS
        look(names, frames, OUT + "look_%s.png" % names[0][0].lower(), who, grounds)
        rig, model, atlas, clip, n = built(names[0][0])
        Image.fromarray(atlas, "RGBA").save(OUT + "tex_%s.png" % names[0][0].lower())
        print(names[0][0], n, "nodes, texture", atlas.shape[1::-1], sum(len(v) for t in clip["nodeAnimations"].values() for v in t.values()), "keys")
