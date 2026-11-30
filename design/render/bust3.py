"""A hero's portrait made the way the game makes a creature's: a model in Hytale's own format (boxes with painted
faces, 64 texels to a block), rendered three quarters on. The game's creature pictures are renders of its models,
which is why a flat painted emblem looked thin beside them (Angel, Nov 30: "a lot is missing"). This bust is our
own: an original mage, white-haired under a patched hat, a crystal staff at the shoulder. It is the pack's own art
and may ship as the Mage's face.

python3 bust3.py            out/p3/bust_mage.png (512 px, cut out), face_mage.png (closer, for the turn order's medallion)
                            and bust_mage_sheet.png (three views, the texture)
"""
import math
import os
from functools import partial

import numpy as np
from PIL import Image

import blocky as B
from blocky import Node, Shape, q_axis, q_mul

OUT = "/home/claude/render/out/p3/"


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


P = {k: hexc(v) for k, v in dict(
    skin_hi="f6cfa6", skin="e8b48c", skin_sh="c98e68", skin_dk="a36c4e", blush="e59a84", lip="d48b76", mouth="7a3c30",
    white="f6f6f1", iris="3aa0dc", iris_dk="255e9e", pupil="141c2e", lash="2a2226", brow="7e8794",
    hair_hi="f4f6fa", hair="d6dce6", hair_sh="a9b2c2", hair_dk="7b8799", hair_line="5c677a",
    felt_hi="5a63c4", felt="3d43a0", felt_sh="2a2d72", felt_dk="1b1c4a", stitch="8f96e0", star="f3d98a",
    patch="7a4fa8", patch_dk="52327a",
    gold_hi="ffe9a6", gold="e6ab3e", gold_sh="b07a22", gold_dk="6e4a12",
    robe_hi="4a4260", robe="342c44", robe_sh="231d30", robe_dk="15111e", trim="e27a2c", trim_hi="ffb05e", trim_dk="9a4a14",
    lining="7a2236", lining_dk="4e1422", wood="6e4c2c", wood_dk="46301a", wood_hi="8e683e",
    gem_hi="e9fbff", gem="7fd4ff", gem_sh="3f8fe6", gem_dk="2456a8",
).items()}


def rgba(rgb, alpha=None):
    h, w = rgb.shape[:2]
    a = np.full((h, w, 1), 255, np.float32) if alpha is None else alpha[..., None].astype(np.float32) * 255
    return np.clip(np.concatenate([rgb, a], axis=2), 0, 255).astype(np.uint8)


def noise(h, w, seed, amp=4.0):
    return np.random.default_rng(seed).uniform(-amp, amp, (h, w, 1)).astype(np.float32)


def vgrad(h, w, top, bottom):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return np.broadcast_to(top * (1 - t) + bottom * t, (h, w, 3)).copy()


def flat(col, face, w, h, seed=0, amp=3.0, edge=None):
    rgb = np.broadcast_to(P[col], (h, w, 3)).copy() + noise(h, w, seed, amp)
    if edge:
        rgb[-1:, :] = P[edge]
    return rgba(rgb)


# ---------------------------------------------------------------- hair: strands in four tones, a sheen, ragged ends
def strands(h, w, seed, ragged=0, sheen=0.30):
    rng = np.random.default_rng(seed)
    rgb = np.zeros((h, w, 3), np.float32)
    alpha = np.ones((h, w), np.float32)
    tone = 1
    tones = [P["hair_hi"], P["hair"], P["hair_sh"], P["hair_dk"]]
    for x in range(w):
        tone = int(np.clip(tone + rng.choice((-1, 0, 0, 1)), 0, 2))
        rgb[:, x] = tones[tone]
        if rng.random() < 0.22:                                   # a parting between two locks
            rgb[:, x] = P["hair_line"]
        if ragged:
            cut = int(rng.integers(0, ragged + 1))
            if cut:
                alpha[h - cut:, x] = 0
                rgb[max(0, h - cut - 2):h - cut, x] = P["hair_dk"]  # each lock ends darker
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    rgb = rgb * (1.0 - 0.20 * t)                                  # darker toward the ends
    s0 = int(h * sheen)
    rgb[s0:s0 + max(1, h // 9)] = np.minimum(255, rgb[s0:s0 + max(1, h // 9)] * 1.0 + 14)   # the band of light
    return rgb + noise(h, w, seed + 1, 2.5), alpha


def hair_painter(face, w, h, seed=0, ragged=0):
    rgb, a = strands(h, w, seed + hash(face) % 7, ragged=ragged if face in ("front", "back", "left", "right") else 0)
    if face in ("top", "bottom"):
        rgb = np.broadcast_to(P["hair_sh"] if face == "bottom" else P["hair"], (h, w, 3)).copy() + noise(h, w, seed, 4)
        a = np.ones((h, w), np.float32)
    return rgba(rgb, a)


# ---------------------------------------------------------------- the head: a face with a look in it
def head_painter(face, w, h):
    if face in ("top", "back"):
        return hair_painter(face, w, h, seed=3)
    skin = vgrad(h, w, P["skin"], P["skin_sh"] * 0.5 + P["skin"] * 0.5) + noise(h, w, 5, 2.5)
    if face == "bottom":
        return rgba(np.broadcast_to(P["skin_dk"], (h, w, 3)).copy())
    if face in ("left", "right"):                                # hair over most of it, the jaw and an ear showing
        rgb, _a = strands(h, w, 9 if face == "left" else 10)
        fx = slice(w - 9, w) if face == "left" else slice(0, 9)   # the part toward the face
        rgb[10:, fx] = skin[10:, fx]
        rgb[10:12, fx] = P["hair_dk"]
        rgb[h - 4:, :] = rgb[h - 4:, :] * 0.86
        return rgba(rgb)
    rgb = skin.copy()
    yy, xx = np.mgrid[0:h, 0:w]
    rgb[(xx < 2) | (xx >= w - 2)] *= 0.90                         # the cheeks turn away
    brim = np.clip(1 - yy / 9.0, 0, 1)[..., None]                 # the hat's shadow over the brow
    rgb = rgb * (1 - 0.34 * brim)
    cx = w // 2
    for sx in (-1, 1):                                            # eyes: lash, white, iris, pupil, a glint; brows over them
        ex = cx + sx * 7 - 2                                      # left column of a 5 px eye
        rgb[12, ex - (1 if sx < 0 else 0):ex + 5 + (1 if sx > 0 else 0)] = P["lash"]
        rgb[13:18, ex:ex + 5] = P["white"]
        rgb[17, ex:ex + 5] = P["white"] * 0.86
        ix = ex + (1 if sx < 0 else 1)
        rgb[13:18, ix:ix + 3] = P["iris"]
        rgb[16:18, ix:ix + 3] = P["iris_dk"]
        rgb[14:17, ix + 1] = P["pupil"]
        rgb[13, ix] = P["white"]
        rgb[18, ex:ex + 5] = P["skin_sh"]
        bx = ex - 1 if sx < 0 else ex
        rgb[9, bx + (0 if sx > 0 else 1):bx + 5 + (0 if sx > 0 else 1)] = P["brow"]
        rgb[10, bx:bx + 6] = P["brow"] * 0.82
        rgb[9 if sx < 0 else 9, bx + (5 if sx < 0 else 0)] = P["brow"] * 0.82
    rgb[15:20, cx - 1] = P["skin_hi"]                             # the nose: a lit bridge, a shadow under it
    rgb[19:21, cx] = P["skin_sh"]
    rgb[20, cx - 1:cx + 1] = P["skin_sh"]
    rgb[23, cx - 3:cx + 3] = P["mouth"]                           # the mouth, a little wry
    rgb[22, cx + 3] = P["mouth"]
    rgb[24, cx - 2:cx + 2] = P["lip"]
    for sx in (-1, 1):
        bx = cx + sx * 9 - 1
        rgb[19:21, bx:bx + 3] = rgb[19:21, bx:bx + 3] * 0.5 + P["blush"] * 0.5
    rgb[h - 3:] *= 0.88                                           # the chin's own shade
    return rgba(rgb)


# ---------------------------------------------------------------- the hat: felt with seams, stars and a patch
def felt(face, w, h, seed=0, stars=0, patch=False, ring=False):
    rgb = vgrad(h, w, P["felt_hi"] * 0.55 + P["felt"] * 0.45, P["felt_sh"]) + noise(h, w, seed, 4)
    rng = np.random.default_rng(seed + 3)
    if face == "bottom":
        return rgba(np.broadcast_to(P["felt_dk"], (h, w, 3)).copy() + noise(h, w, seed, 3))
    if face == "top":
        rgb = np.broadcast_to(P["felt"], (h, w, 3)).copy() + noise(h, w, seed, 4)
        if ring:                                                  # a line of stitches round the brim
            for i in range(3, w - 3, 2):
                rgb[3, i] = rgb[h - 4, i] = P["stitch"]
            for j in range(3, h - 3, 2):
                rgb[j, 3] = rgb[j, w - 4] = P["stitch"]
        return rgba(rgb)
    rgb[:, 0] = P["felt_dk"]                                      # a seam down each corner
    rgb[:, w - 1] = P["felt_dk"]
    if h >= 6:
        rgb[h - 1] = P["felt_dk"]
        for i in range(1, w - 1, 2):
            rgb[h - 3, i] = P["stitch"] * 0.8
    for _ in range(stars):                                        # small stars sewn on
        x, y = int(rng.integers(2, max(3, w - 3))), int(rng.integers(2, max(3, h - 4)))
        rgb[y, x - 1:x + 2] = P["star"]
        rgb[y - 1:y + 2, x] = P["star"]
        rgb[y, x] = P["gold_hi"]
    if patch and face == "front" and w >= 14:                     # a patch, stitched on
        x0, y0 = w - 9, 2
        rgb[y0:y0 + 6, x0:x0 + 6] = P["patch"]
        rgb[y0 + 3:y0 + 6, x0:x0 + 6] = P["patch_dk"]
        for i in range(x0, x0 + 6, 2):
            rgb[y0 - 1, i] = rgb[y0 + 6, i] = P["hair"]
        for j in range(y0, y0 + 6, 2):
            rgb[j, x0 - 1] = rgb[j, x0 + 6] = P["hair"]
    return rgba(rgb)


def band(face, w, h):
    rgb = vgrad(h, w, P["gold_hi"], P["gold_sh"]) + noise(h, w, 2, 3)
    rgb[0] = P["gold_hi"]
    rgb[h - 1] = P["gold_dk"]
    if face == "front":                                           # the buckle
        cx = w // 2
        rgb[0:h, cx - 4:cx + 4] = P["gold_dk"]
        rgb[1:h - 1, cx - 3:cx + 3] = P["gold_hi"]
        rgb[2:h - 2, cx - 2:cx + 2] = P["felt_dk"]
        rgb[2:h - 2, cx] = P["gold"]
    return rgba(rgb)


# ---------------------------------------------------------------- the robe, its collar, the staff
def robe(face, w, h, seed=0, front=False, hem=False):
    rgb = vgrad(h, w, P["robe_hi"] * 0.5 + P["robe"] * 0.5, P["robe_sh"]) + noise(h, w, seed, 3)
    rng = np.random.default_rng(seed + 5)
    if face == "top":
        return rgba(np.broadcast_to(P["robe"], (h, w, 3)).copy() + noise(h, w, seed, 3))
    if face == "bottom":
        return rgba(np.broadcast_to(P["robe_dk"], (h, w, 3)).copy())
    for x in range(2, w - 2):                                     # folds
        if rng.random() < 0.16:
            rgb[2:, x] = rgb[2:, x] * 0.80
            if x + 1 < w:
                rgb[2:, x + 1] = np.minimum(255, rgb[2:, x + 1] * 1.10)
    if hem:
        rgb[h - 3:h - 1] = P["trim"]
        rgb[h - 3] = P["trim_hi"]
        rgb[h - 1] = P["trim_dk"]
    if front and face == "front":                                 # the opening: two bands of trim, a clasp
        cx = w // 2
        rgb[:, cx - 4:cx - 1] = P["trim"]
        rgb[:, cx + 1:cx + 4] = P["trim"]
        rgb[:, cx - 4] = P["trim_hi"]
        rgb[:, cx + 3] = P["trim_dk"]
        rgb[:, cx - 1:cx + 1] = P["robe_dk"]
        rgb[3:8, cx - 3:cx + 3] = P["gold"]
        rgb[3, cx - 3:cx + 3] = P["gold_hi"]
        rgb[7, cx - 3:cx + 3] = P["gold_dk"]
        rgb[4:7, cx - 1:cx + 1] = P["gem"]
        rgb[4, cx - 1] = P["gem_hi"]
        rgb[6, cx] = P["gem_dk"]
    return rgba(rgb)


def collar(face, w, h, seed=0):
    if face == "front":                                           # its lining shows toward the face
        rgb = vgrad(h, w, P["lining"], P["lining_dk"]) + noise(h, w, seed, 3)
    else:
        rgb = vgrad(h, w, P["robe_hi"], P["robe"]) + noise(h, w, seed, 3)
    rgb[0] = P["trim_hi"]
    rgb[1] = P["trim"]
    return rgba(rgb)


def wood(face, w, h, seed=0):
    rgb = np.broadcast_to(P["wood"], (h, w, 3)).copy() + noise(h, w, seed, 5)
    rgb[:, 0] = P["wood_hi"]
    rgb[:, w - 1] = P["wood_dk"]
    for y in range(4, h, 9):
        rgb[y] = P["wood_dk"]
    return rgba(rgb)


def gem(face, w, h, seed=0):
    rgb = vgrad(h, w, P["gem_hi"] * 0.5 + P["gem"] * 0.5, P["gem_dk"]) + noise(h, w, seed, 2)
    rgb[:, 0] = P["gem_hi"]
    rgb[:, w - 1] = P["gem_dk"]
    if w >= 4 and h >= 6:
        rgb[1:h // 2, 1] = P["gem_hi"]
        rgb[h - 3:h - 1, w - 2] = P["gem_sh"]
    return rgba(rgb)


# ---------------------------------------------------------------- the model
def box(name, pivot, size, offset=(0, 0, 0), painter=None, rot=B.QI, shading="flat"):
    return Node(name, pivot=pivot, rot=rot, shape=Shape("box", size, offset=offset, painter=painter, shading=shading))


def mage():
    root = Node("Root")
    chest = root.add(box("Chest", (0, 0, 0), (40, 18, 20), offset=(0, 9, 0), painter=partial(robe, seed=1, front=True)))
    for side, sx in (("L", 1), ("R", -1)):
        chest.add(box("Shoulder" + side, (sx * 21, 17, 0), (14, 9, 22), offset=(sx * 2, -3, 0), rot=q_axis("z", sx * -10),
                      painter=partial(robe, seed=4 + sx, hem=True)))
        chest.add(box("Lapel" + side, (sx * 8, 18, 9), (11, 10, 2), offset=(sx * 1, 4, 0),
                      rot=q_mul(q_axis("y", sx * 24), q_axis("x", 12)), painter=partial(collar, seed=7 + sx)))
    chest.add(box("CollarBack", (0, 18, -8), (30, 13, 3), offset=(0, 6, 0), rot=q_axis("x", -6), painter=partial(collar, seed=9)))
    chest.add(box("Neck", (0, 18, 0), (12, 6, 11), offset=(0, 3, 0), painter=partial(flat, "skin_sh", amp=2)))
    head = chest.add(box("Head", (0, 23, 0), (30, 30, 28), offset=(0, 15, 1), painter=head_painter))
    head.add(box("Nose", (0, 12, 15), (2, 4, 2), offset=(0, 0, 0.6), painter=partial(flat, "skin", amp=2, edge="skin_sh")))
    head.add(box("HairBack", (0, 30, -13.5), (34, 42, 5), offset=(0, -21, 0), rot=q_axis("x", 4), painter=partial(hair_painter, seed=20, ragged=6)))
    for side, sx in (("L", 1), ("R", -1)):
        head.add(box("Lock" + side, (sx * 16.5, 27, 4), (5, 30, 13), offset=(0, -15, 0), rot=q_axis("z", sx * 3),
                     painter=partial(hair_painter, seed=24 + sx, ragged=5)))
        head.add(box("Ear" + side, (sx * 15.5, 13, 0), (2, 6, 4), offset=(0, 0, 0), painter=partial(flat, "skin_sh", amp=2)))
    head.add(box("Fringe", (0, 30, 15), (31, 9, 3), offset=(0, -4.5, 0.4), painter=partial(hair_painter, seed=30, ragged=5)))
    brim = head.add(box("HatBrim", (0, 26, 0), (52, 3, 52), offset=(0, 1.5, 0), rot=q_mul(q_axis("x", -7), q_axis("z", 3)),
                        painter=partial(felt, seed=40, ring=True)))
    brim.add(box("HatBand", (0, 3, 0), (31, 6, 31), offset=(0, 3, 0), painter=band))
    c1 = brim.add(box("Crown1", (0, 9, 0), (28, 13, 28), offset=(0, 6.5, 0), rot=q_axis("x", -5), painter=partial(felt, seed=41, stars=2, patch=True)))
    c2 = c1.add(box("Crown2", (0, 13, 0), (20, 12, 20), offset=(0, 6, 0), rot=q_mul(q_axis("x", -13), q_axis("z", 7)), painter=partial(felt, seed=42, stars=1)))
    c3 = c2.add(box("Crown3", (0, 12, 0), (13, 11, 13), offset=(0, 5.5, 0), rot=q_mul(q_axis("x", -22), q_axis("z", 12)), painter=partial(felt, seed=43, stars=1)))
    tip = c3.add(box("HatTip", (0, 11, 0), (7, 9, 7), offset=(0, 4.5, 0), rot=q_mul(q_axis("x", -34), q_axis("z", 16)), painter=partial(felt, seed=44)))
    tip.add(box("HatStar", (0, 9, 0), (4, 4, 4), offset=(0, 2, 0), rot=q_axis("z", 45), painter=partial(flat, "gold_hi", amp=2, edge="gold"), shading="fullbright"))
    staff = root.add(box("Staff", (-30, 0, 7), (3, 46, 3), offset=(0, 23, 0), rot=q_axis("z", -4), painter=wood))
    claw = staff.add(box("StaffClaw", (0, 46, 0), (8, 4, 8), offset=(0, 2, 0), painter=partial(flat, "gold", amp=3, edge="gold_dk")))
    for k, (dx, dz) in enumerate(((3.5, 3.5), (-3.5, 3.5), (3.5, -3.5), (-3.5, -3.5))):
        claw.add(box("Prong%d" % k, (dx, 4, dz), (2, 7, 2), offset=(0, 3.5, 0), painter=partial(flat, "gold", amp=3, edge="gold_sh")))
    claw.add(box("Crystal", (0, 5, 0), (6, 13, 6), offset=(0, 6.5, 0), rot=q_axis("y", 45), painter=gem, shading="fullbright"))
    return root


def build():
    root = mage()
    atlas, aw, ah = B.pack_atlas([root], width=256)
    return B.to_json([root]), atlas, B.count_nodes([root])


def shot(model, atlas, az=-28.0, el=10.0, look=(0, 47, 2), span=74.0, size=512, fov=20.0, cut=True):
    """The bust from az degrees round it and el above, the picture span units tall at what it looks at."""
    dist = span / 2 / math.tan(math.radians(fov) / 2)
    a, e = math.radians(az), math.radians(el)
    eye = (look[0] + dist * math.sin(a) * math.cos(e), look[1] + dist * math.sin(e), look[2] + dist * math.cos(a) * math.cos(e))
    return B.render(B.flatten(model), [atlas], eye, look, size=(size, size), fov=fov, ssaa=3, ambient=0.72, diffuse=0.34,
                    light_dir=(-0.5, 0.8, 0.6), bloom=0.25, alpha=cut)


def face(size=512):
    """The Mage's face for a medallion or a plate: closer, the face, the brim and the band, cut out."""
    model, atlas, _n = build()
    return shot(model, atlas, az=-24, el=8, look=(1, 43, 12), span=64, size=size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    model, atlas, n = build()
    shot(model, atlas).save(OUT + "bust_mage.png")
    face().save(OUT + "face_mage.png")
    sheet = Image.new("RGBA", (3 * 420 + 300, 440), (44, 56, 66, 255))
    for i, (az, el, span) in enumerate(((-28, 10, 74), (0, 4, 110), (38, 16, 110))):
        sheet.alpha_composite(shot(model, atlas, az=az, el=el, span=span, size=420, look=(0, 47, 2) if i == 0 else (-4, 40, 0)), (i * 420, 10))
    tex = Image.fromarray(atlas, "RGBA")
    k = max(1, 280 // max(tex.size))
    sheet.alpha_composite(tex.resize((tex.width * k, tex.height * k), Image.NEAREST), (3 * 420 + 10, 10))
    sheet.convert("RGB").save(OUT + "bust_mage_sheet.png")
    print("bust: %d nodes, texture %s" % (n, tex.size))
