"""Stand-ins for a proof of the interface (Dec 22, 2026): where the game would draw its own creatures, its players and its ground,
figures and a ground of our own, so that a screen can be judged with something behind it and shown to anyone. Nothing here is
Hytale's, and nothing here goes into the pack.

    python3 stand5.py pics <folder>                          a head for each creature, by the file name of the game's own picture (Zombie.png ...),
                                                             laid where look.json kit.heads says a head is: tools/hud_proof.py --pics <folder>
    python3 stand5.py ground <seats.txt> <scene> <out.png>   the ground with a figure on every seat of a scene (seats.txt is written by
                                                             HudScenes beside its scenes): tools/hud_proof.py's backdrop
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import blocky as B
import faces5 as F
import mat3 as M3
import sculpt as S
from blocky import q_axis, q_mul
from bust3 import mottle, ragged, shade_of, shot

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = json.load(open(os.path.join(HERE, "..", "..", "src", "main", "resources", "rpg", "look.json")))
F.P.update(S.pal(**{
    **F.ramp("rot", "141c14", "263620", "42562e", "627a40", "88a058", "b6ca84"),
    **F.ramp("pale", "26243c", "46445e", "706f86", "9c9dac", "c6c8cc", "eeeee6"),
    **F.ramp("clay", "240e16", "44201e", "6e372a", "98543a", "c07a52", "e6ae84"),
    **F.ramp("bone", "3a2e44", "685a62", "9c8c80", "c8b89c", "e8dcbe", "fffae6"),
    **F.ramp("glow", "8a1c10", "f0601c", "ffd860"),
}))
P = F.P


def brute_face(eye="glow", mouth="stitch"):
    """A creature's front: eyes that glow in dark sockets, and a mouth of stitches, fangs or bare teeth."""
    def art(ctx, rgb):
        if ctx.face != "front":
            return rgb
        s, h, w = shade_of(ctx), ctx.h, ctx.w
        cx, y, dark = w // 2, 12, P["ink0"] if "ink0" in P else np.zeros(3, np.float32) + 0.05
        for sx in (-1, 1):
            e0 = cx - 11 if sx < 0 else cx + 3
            rgb[y - 1:y + 7, e0 - 1:e0 + 9] = rgb[y - 1:y + 7, e0 - 1:e0 + 9] * 0.25
            rgb[y + 1:y + 5, e0 + 2:e0 + 6] = P[eye + "1"]
            rgb[y + 2:y + 4, e0 + 3:e0 + 5] = P[eye + "2"]
        m = h - 9
        if mouth == "stitch":
            rgb[m:m + 2, cx - 8:cx + 8] = rgb[m:m + 2, cx - 8:cx + 8] * 0.3
            for j in range(cx - 7, cx + 8, 3):
                rgb[m - 2:m + 4, j] = rgb[m - 2:m + 4, j] * 0.4
        else:
            rgb[m - 2:m + 5, cx - 9:cx + 9] = dark
            for j in range(cx - 8, cx + 8, 3):
                rgb[m - 2:m + 1, j:j + 2] = P["bone4"] * s[m - 2:m + 1, j:j + 2]
                rgb[m + 3:m + 5, j + 1:j + 3] = P["bone3"] * s[m + 3:m + 5, j + 1:j + 3]
        return rgb
    return art


def monster(kind):
    """A creature's bust of our own: rotter, wailer, tusker or hooded archer."""
    skin, hair, cloth = {"rotter": ("rot", "bark", "hide"), "wailer": ("pale", "raven", "cream"), "tusker": ("clay", "umber", "black"), "archer": ("bone", "bark", "green")}[kind]
    w = dict(skin=skin, hair=hair, eyes="glow", blush=False)
    b = F.Bust(w)
    keep, F.features = F.features, lambda _w: brute_face("glow", "stitch" if kind == "rotter" else "teeth")
    try:
        b.body(b.cloth(cloth, None, -0.05), b.cloth(cloth, None, -0.08), wide=54 if kind == "tusker" else 40)
    finally:
        F.features = keep
    if kind == "rotter":
        b.crown(4, 33, 31)
        b.fringe([(-9, 8, 7, 8), (9, 6, 5, -8)])
    elif kind == "wailer":
        b.crown(6, 35, 33)
        b.back(40, 37, 7, rag=9)
        b.sides(34, 21, -4, 5, rag=8)
        b.fringe([(-12, 9, 17, -7), (13, 8, 19, 6)])
    elif kind == "tusker":
        iron = b.metal("steel", bias=-0.16)
        b.add(b.head, (0, 27, 0), (36, 8, 34), iron, offset=(0, 2, 0), p=4.0)
        b.add(b.head, (0, 33, -2), (12, 8, 26), b.cloth("wine", None, 0.0), offset=(0, 3, 0), p=3.0)
        b.add(b.head, (0, 0, 13), (30, 11, 10), b.mat("clay", 1.2, 0.0, [mottle(6, 0.05, 3)]), offset=(0, 3, 2), p=2.8)
        for sx in (1, -1):
            b.add(b.head, (sx * 12, 5, 21), (5, 13, 5), b.mat("bone", 1.2, 0.05), offset=(0, 4, 0), rot=q_axis("z", sx * -10), p=2.4)
            b.add(b.chest, (sx * 27, 14, 0), (20, 12, 28), iron, offset=(0, 2, 0), rot=q_axis("z", sx * -12), p=2.8)
    else:
        hood = b.cloth("green", None, -0.10)
        b.add(b.head, (0, 27, -2), (39, 9, 36), hood, offset=(0, 3, 0), p=2.8)
        b.add(b.head, (0, 32, -15), (39, 36, 8), hood, offset=(0, -14, 0), p=3.0)
        for sx in (1, -1):
            b.add(b.head, (sx * 18.6, 31, -2), (5, 34, 30), hood, offset=(0, -15, 0), p=3.0)
        b.add(b.chest, (0, 18, 0), (36, 7, 27), hood, offset=(0, 1, 0), p=2.6)
    return b


OF = {"Zombie": "rotter", "Ghoul": "wailer", "Trork Warrior": "tusker", "Skeleton Archer": "archer", "Aberrant Brute": "rotter", "Trork Chieftain": "tusker", "Trork Doctor Witch": "tusker", "Wolf": "rotter"}
ROLE = {"Zombie": "Zombie", "Ghoul": "Ghoul", "Trork_Warrior": "Trork Warrior", "Skeleton_Archer": "Skeleton Archer", "Zombie_Aberrant_Big": "Aberrant Brute", "Trork_Chieftain": "Trork Chieftain",
        "Trork_Doctor_Witch": "Trork Doctor Witch", "Wolf_Black": "Wolf"}
_CUT = {}


def head_of(kind, size=512):
    if kind not in _CUT:
        b = monster(kind)
        b.sc.finalize([b.root])
        atlas, _w, _h = B.pack_atlas([b.root], width=256)
        _CUT[kind] = shot(B.to_json([b.root]), atlas, az=27, el=7, look=(0, 41, 2), span=50, size=size)
    return _CUT[kind]


def pics(folder):
    """A head where the game's own picture has one, in a square of 512 for its 128."""
    os.makedirs(folder, exist_ok=True)
    heads = LOOK["kit"]["heads"]
    for role, name in ROLE.items():
        x, y, side = heads.get(role, (0, 0, 128))
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        im.alpha_composite(head_of(OF[name]).resize((side * 4, side * 4), Image.LANCZOS), (x * 4, y * 4))
        im.save(os.path.join(folder, role + ".png"))
    print("heads in", folder)


# ------------------------------------------------------------------------------------------------------ figures and a ground
def whole(b, cloth, legs, hold=None, arms=None):
    """A bust made a figure: a waist, legs, arms and what it holds."""
    c, wide = b.chest, b.chest.shape.size[0]
    b.add(c, (0, 0, 0), (wide * 0.86, 15, 19), b.cloth(cloth, None, -0.05), offset=(0, -7, 0), p=3.4)
    for sx in (1, -1):
        b.add(c, (sx * wide * 0.23, -13, 0), (wide * 0.38, 26, 16), b.cloth(legs, None, -0.08), offset=(0, -12, 0), rot=q_axis("x", sx * 9), p=3.2)
        arm = b.add(c, (sx * (wide / 2 + 3), 11, 0), (11, 24, 13), b.cloth(arms or cloth, None, -0.03), offset=(0, -12, 0), rot=q_mul(q_axis("x", -34 if sx < 0 else -14), q_axis("z", sx * 7)), p=3.0)
        hand = b.add(arm, (0, -24, 0), (10, 8, 11), b.skin, offset=(0, -3, 0), p=2.8)
        if hold and (hold[0] == "both" or sx < 0):
            hold[1](b, hand)
    return b


def staff(top):
    def f(b, hand):
        s = b.add(hand, (0, -2, 4), (4, 74, 4), b.mat("hide", 1.2, 0.0), offset=(0, 6, 0), rot=q_axis("x", 34), p=3.0, cast=False)
        b.add(s, (0, 43, 0), (12, 12, 12), M3.painted(P, tuple("%s%d" % (top, i) for i in (2, 3, 4, 5)), contrast=1.3), p=2.2, cast=False, glow=True)
    return f


def blade(b, hand):
    s = b.add(hand, (0, -2, 4), (5, 12, 5), b.mat("hide", 1.2, 0.0), rot=q_axis("x", 62), p=3.0, cast=False)
    b.add(s, (0, 7, 0), (18, 4, 6), b.mat("gold", 1.3, 0.0), p=3.0, cast=False)
    b.add(s, (0, 9, 0), (9, 46, 3), b.metal("steel", None, 0.10), offset=(0, 23, 0), p=5.0, cast=False)


def shield(b, hand):
    b.add(hand, (-7, 2, 4), (5, 40, 34), b.metal("steel", bias=0.0), p=3.6, cast=False)
    b.add(hand, (-10, 2, 4), (3, 16, 14), b.mat("yellow", 1.3, 0.0), p=2.4, cast=False)


def bow(b, hand):
    for a, d in ((-24, -13), (24, 13)):
        b.add(hand, (0, d, 9), (4, 28, 4), b.mat("hide", 1.2, 0.0), rot=q_axis("x", a), p=3.0, cast=False)


FIGURES = {
    "Tank": lambda: whole(F.nell(F.PEOPLE["Nell"]), "cobalt", "black", ("right", shield), "yellow"),
    "Warrior": lambda: whole(F.barnaby(F.PEOPLE["Barnaby"]), "green", "wine", ("right", blade)),
    "Mage": lambda: whole(F.quince(F.PEOPLE["Quince"]), "plum", "plum", ("right", staff("orange"))),
    "Healer": lambda: whole(F.linnet(F.PEOPLE["Linnet"]), "white", "white", ("right", staff("yellow"))),
    "Ranger": lambda: whole(F.kit(F.PEOPLE["Kit"]), "green", "hide", ("right", bow)),
    "rotter": lambda: whole(monster("rotter"), "hide", "black"), "wailer": lambda: whole(monster("wailer"), "cream", "cream"),
    "tusker": lambda: whole(monster("tusker"), "hide", "hide", ("right", blade)), "archer": lambda: whole(monster("archer"), "green", "bark", ("right", bow)),
}
_FIG = {}


def figure(kind, foe):
    if kind not in _FIG:
        b = FIGURES[kind]()
        b.sc.finalize([b.root])
        atlas, _w, _h = B.pack_atlas([b.root], width=256)
        im = shot(B.to_json([b.root]), atlas, az=38 if foe else 146, el=20, look=(0, 12, 0), span=140, size=900)
        _FIG[kind] = im.crop(im.getchannel("A").getbbox())
    return _FIG[kind]


def ground(size):
    """A clearing seen from above at a slant: turf in blocks that shrink with distance, a paler path, darkness to its edges."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = yy / h
    z = 1.0 / (v + 0.42)                                                    # how far a row of the picture lies
    gx, gz = (xx / w - 0.5) * z * 21 + 200.5, z * 24
    ix, iz = np.floor(gx + gz * 0.42).astype(np.int64), np.floor(gz - (gx - 200) * 0.30 + 100).astype(np.int64)
    n = (ix * 73856093) ^ (iz * 19349663)
    r = ((n ^ (n >> 13)) & 1023) / 1023.0
    path = np.exp(-(((gx - 200) * 0.34 + (gz - 20) * 0.30) ** 2) / 7.0)
    turf, stone = np.array((74, 104, 58), np.float32), np.array((142, 128, 96), np.float32)
    c = turf[None, None] * (0.80 + 0.30 * r[..., None]) * (1 - 0.62 * path[..., None]) + stone[None, None] * (0.78 + 0.30 * r[..., None]) * 0.62 * path[..., None]
    fx, fz = (gx + gz * 0.42) % 1.0, (gz - (gx - 200) * 0.30 + 100) % 1.0
    c *= np.where((fx < 0.05) | (fz < 0.05), 0.86, 1.0)[..., None]                        # the joints between two blocks
    light = 1.10 - 0.62 * ((xx / w - 0.5) ** 2 * 1.5 + (v - 0.52) ** 2 * 1.4) - 0.34 * np.clip(0.26 - v, 0, 1) / 0.26
    return Image.fromarray(np.clip(c * light[..., None], 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def scene(seats, size=(2559, 1461)):
    """The ground with a figure on each seat, the far ones first, each with its shadow; the fallen lie down."""
    im = ground(size)
    u = size[1] / 1080.0
    dx = (size[0] / u - 1920) / 2                                             # the picture's middle is the window's
    for s in sorted(seats, key=lambda s: s["box"][3]):
        x0, y0, x1, y1 = s["box"][:4]
        kind = OF.get(s["name"], "rotter") if s["foe"] else s["name"]
        fig = figure(kind if kind in FIGURES else "Warrior", s["foe"])
        high = (y1 - y0) * (1.14 if s["foe"] else 1.10) * u
        k = high / fig.height
        f = fig.resize((max(1, int(fig.width * k)), int(high)), Image.LANCZOS)
        cx, foot = ((x0 + x1) / 2 + dx) * u, y1 * u
        if s["down"]:
            continue
        sh = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([cx - high * 0.20, foot - high * 0.10, cx + high * 0.34, foot + high * 0.05], fill=(10, 14, 10, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * u)))
        im.alpha_composite(f, (int(cx - f.width / 2), int(foot - high)))
    return im


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "pics":
        pics(a[1])
    elif a and a[0] == "ground":
        scene(json.load(open(a[1]))[a[2]]).convert("RGB").save(a[3])
        print("wrote", a[3])
    else:
        print(__doc__)
