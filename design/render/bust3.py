"""Models of our own in Hytale's format (boxes with painted faces, 64 texels to a block), rendered three quarters
on, the way the game makes a creature's picture.

Two are here. The Mage's hat (hat(), Nov 30) is take B of the hero's mark: the cap alone, as Angel asked ("I liked
just the mage cap better, no face"), built as a block model; take A, the one in use, is painted (paint3.cap). The
Mage's bust (mage()) is the portrait with a face that he turned down; it stays for the record and for its parts.

Both are painted with the fishing project's craft (sculpt.py, mat3.py, copied here), which is also what Hytale's own
art guide asks for ("paint or bake shadows, ambient occlusion and highlights into the texture"; "avoid noise,
excessive grain and perfectly flat surfaces"; "a hint of purple in shadows"): every texel's colour comes from light
worked out in 3D (a smooth form light, a light from above, a shadow where parts meet) and is picked from a ramp that
turns cool and violet in shadow and warm in light; hair is locks, cloth is folds, and nothing is flat. A model is
lit for the view its picture is drawn from: the light sits to the upper left of that view, so one of the two faces
the camera sees is lit and the other falls into shadow (the bust's light sat between them, and it looked flat).

python3 bust3.py            the hat: out/p3/hat_mage.png (512 px, cut out, filling its square) and hat_mage_sheet.png
                            (three views, the texture)
python3 bust3.py bust       the bust: bust_mage.png and bust_mage_sheet.png
python3 bust3.py export <folder>    the hat as the game's own files: MageHat.blockymodel and MageHat.png
"""
import math
import os

import numpy as np
from PIL import Image

import blocky as B
import mat3 as M3
import sculpt as S
from blocky import Node, q_axis, q_mul

OUT = "/home/claude/render/out/p3/"

P = S.pal(
    sk0="5c3246", sk1="93564a", sk2="cc8662", sk3="eab28a", sk4="f8d4ac", sk5="fff0d8",          # skin: plum shadow to warm light
    h0="3a4268", h1="66739a", h2="9eabc6", h3="d0d9e8", h4="eef2f8", h5="fdfeff",              # hair: violet-blue shadow to white
    f0="0f0c30", f1="1a1a56", f2="292c86", f3="3b44b0", f4="5466cc", f5="7e94e8",              # the hat's felt
    e0="0d0932", e1="17175c", e2="222c98", e3="2f44c2", e4="4664dc", e5="6c90f2", e6="a4c6ff",   # the emblem hat's felt: a deeper royal blue
    g0="4a260a", g1="875312", g2="cb8c24", g3="f0be46", g4="ffe288", g5="fffad6",              # gold
    r0="0a0714", r1="17112c", r2="282042", r3="3d335c", r4="594d7e", r5="8276a4",              # the robe
    t0="4e160c", t1="8e3412", t2="d0621e", t3="f09238", t4="ffc66c",                           # its trim
    l0="220818", l1="441024", l2="701c32", l3="9a3244", l4="c05860",                           # the collar's lining
    w0="22140e", w1="3e2818", w2="664426", w3="8e6838", w4="ba9458",                           # wood
    c0="123a78", c1="2672c4", c2="58b4f0", c3="a6e2ff", c4="e8faff",                           # crystal
    white="f2f2ec", iris0="1a4682", iris1="3896d6", iris2="8ad2f4", pupil="0e1628", lash="241a22", brow="5e6a82",
    lip="c87868", mouth="652a28", blush="e88e7a", star="f6dc8c", patch0="45266c", patch1="6e44a0", patch2="9668c6",
    thread="d6dae6", glint="ffffff",
)
SKIN = ("sk0", "sk1", "sk2", "sk3", "sk4", "sk5")
HAIR = ("h0", "h1", "h2", "h3", "h4", "h5")
FELT = ("f0", "f1", "f2", "f3", "f4", "f5")
ROYAL = ("e0", "e1", "e2", "e3", "e4", "e5", "e6")
GOLD = ("g0", "g1", "g2", "g3", "g4", "g5")
ROBE = ("r0", "r1", "r2", "r3", "r4", "r5")
LINING = ("l0", "l1", "l2", "l3", "l4")
WOOD = ("w0", "w1", "w2", "w3", "w4")
GEM = ("c0", "c1", "c2", "c3", "c4")
FACE_N = {"front": 0, "back": 1, "left": 2, "right": 3, "top": 4, "bottom": 5}


def cell_rand(k, seed):
    n = (np.asarray(k).astype(np.int64) * 73856093) ^ np.int64(seed * 19349663 + 83492791)
    n = (n ^ (n >> 13)) * np.int64(1274126177)
    n = n ^ (n >> 16)
    return ((n & 0xFFFF) / 65535.0).astype(np.float32)


# ---------------------------------------------------------------- value passes: what makes a surface a material
def locks(width=3.0, depth=0.17, seed=0, wave=0.7):
    """Hair as locks, worked out in 3D so they run round a block: each lock its own value, a dark parting on one
    side of it and a lit edge on the other, a slow wave down its length. Clusters, never one-texel stripes."""
    def f(ctx, v):
        pl = ctx.mass.local(ctx.P)
        u = (pl[..., 0] + pl[..., 2] * 0.74 + wave * np.sin(pl[..., 1] * 0.30 + seed * 1.7)) / width
        k = np.floor(u)
        fr = u - k
        v = v + (cell_rand(k, seed) - 0.5) * 2 * depth
        v = np.where(fr < 0.24, v - depth * 1.5, v)
        v = np.where(fr > 0.70, v + depth * 0.55, v)
        return v
    return f


def sheen(at=0.25, width=0.16, amt=0.13):
    """The band of light that lies across combed hair."""
    def f(ctx, v):
        return v + amt * np.clip(1 - np.abs(ctx.l[..., 1] - at) / width, 0, 1)
    return f


def folds(width=5.5, depth=0.15, seed=0):
    """Cloth: soft folds that run downward."""
    nz = S.Noise3(seed, width)

    def f(ctx, v):
        pl = ctx.mass.local(ctx.P)
        return v + nz(np.stack([pl[..., 0], pl[..., 1] * 0.16, pl[..., 2]], -1)) * depth
    return f


def mottle(size=6.0, depth=0.08, seed=0):
    """Felt and skin are never flat: broad, soft patches of value (no grain)."""
    nz = S.Noise3(seed, size)

    def f(ctx, v):
        return v + nz(ctx.mass.local(ctx.P)) * depth
    return f


def grain(width=1.6, depth=0.12, seed=0):
    """Wood: grain along its length."""
    def f(ctx, v):
        pl = ctx.mass.local(ctx.P)
        k = np.floor((pl[..., 0] + pl[..., 2] * 0.6) / width)
        return v + (cell_rand(k, seed) - 0.5) * 2 * depth
    return f


def ragged(mat, depth=5, seed=0, width=(2, 4)):
    """A material whose side faces end in points along their lower edge: locks of hair, each longest in its middle."""
    def m2(ctx):
        res = mat(ctx)
        alpha = np.ones((ctx.h, ctx.w), np.float32)
        if ctx.face in ("front", "back", "left", "right"):
            rng = np.random.default_rng(seed * 7 + FACE_N[ctx.face])
            x = 0
            while x < ctx.w:
                n = int(rng.integers(width[0], width[1] + 1))
                d = int(rng.integers(1, depth + 1))
                base = int(rng.integers(0, 2))
                for j in range(n):
                    if x + j >= ctx.w:
                        break
                    cut = base + int(round(d * abs(j - (n - 1) / 2) / max(1.0, n / 2)))
                    if cut:
                        alpha[ctx.h - cut:, x + j] = 0
                x += n
        return (res[0], alpha)
    m2.lit = True
    return m2


def shade_of(ctx):
    """How lit a texel is, for art laid over a painted surface: it keeps the surface's own light and shadow."""
    return np.clip(0.50 + 0.85 * ctx.lum, 0.55, 1.12)[..., None]


# ---------------------------------------------------------------- art laid over a surface
def face_art(ctx, rgb):
    """The face: brows, eyes with a lit iris and two glints, the nose's shadow, a wry mouth, a blush."""
    if ctx.face != "front":
        return rgb
    h, w = ctx.h, ctx.w
    s = shade_of(ctx)
    out = rgb.copy()

    def put(i0, i1, j0, j1, key, k=1.0):
        out[i0:i1, j0:j1] = P[key] * k * s[i0:i1, j0:j1]

    cx = w // 2
    for sx in (-1, 1):
        e0 = cx - 9 if sx < 0 else cx + 3                        # a 6 px eye's left column
        put(12, 13, e0, e0 + 6, "lash")                           # the lash, a wing at the outer corner
        put(13, 14, e0 - 1 if sx < 0 else e0 + 6, (e0 if sx < 0 else e0 + 7), "lash")
        put(13, 18, e0, e0 + 6, "white")
        put(13, 14, e0, e0 + 6, "white", 0.80)                    # the lid's shade on it
        i0 = e0 + 1                                               # the iris, four wide, lit from below
        put(13, 15, i0, i0 + 4, "iris0")
        put(15, 17, i0, i0 + 4, "iris1")
        put(17, 18, i0, i0 + 4, "iris2")
        put(14, 17, i0 + 1, i0 + 3, "pupil")
        out[14, i0:i0 + 2] = P["glint"]                           # glints make their own light
        out[16, i0 + 3] = P["iris2"]
        put(18, 19, e0, e0 + 6, "sk2")                            # the lower lid
        b0 = e0 - 1 if sx < 0 else e0                             # the brow: thick, its inner end lower
        for j in range(7):
            col = b0 + j
            drop = 1 if (j >= 4 if sx < 0 else j <= 2) else 0
            put(9 + drop, 11 + drop, col, col + 1, "brow", 1.0 if j % 3 else 0.86)
    put(18, 20, cx - 1, cx + 1, "sk1")                            # under the nose
    put(23, 24, cx - 3, cx + 3, "mouth")
    put(22, 23, cx + 3, cx + 4, "mouth")                          # one corner up
    put(24, 25, cx - 2, cx + 2, "sk4")                            # the lower lip catches light
    yy, xx = np.mgrid[0:h, 0:w]
    for sx in (-1, 1):                                            # a blush, dithered
        b = (yy >= 19) & (yy <= 21) & (xx >= cx + sx * 10 - 2) & (xx <= cx + sx * 10 + 1) & ((xx + yy) % 2 == 0)
        out[b] = (out[b] * 0.45 + P["blush"] * 0.55)
    return out


def stars(count=2, seed=0):
    """Small stars sewn on the felt: a cross of pale gold, its middle bright."""
    def dec(ctx, rgb):
        if ctx.face in ("top", "bottom") or ctx.w < 9 or ctx.h < 9:
            return rgb
        rng = np.random.default_rng(seed * 11 + FACE_N[ctx.face])
        s = shade_of(ctx)
        for _ in range(count):
            x, y = int(rng.integers(2, ctx.w - 2)), int(rng.integers(2, ctx.h - 3))
            rgb[y, x - 1:x + 2] = P["star"] * s[y, x - 1:x + 2]
            rgb[y - 1:y + 2, x] = P["star"] * s[y - 1:y + 2, x]
            rgb[y, x] = P["g5"]
        return rgb
    return dec


def patch(ctx, rgb):
    """A patch on the hat's front, darker toward its foot, a thread round it."""
    if ctx.face != "front" or ctx.w < 16:
        return rgb
    s = shade_of(ctx)
    x0, y0, n = ctx.w - 11, 2, 7
    for k, key in enumerate(("patch2", "patch1", "patch1", "patch1", "patch0", "patch0", "patch0")):
        rgb[y0 + k, x0:x0 + n] = P[key] * s[y0 + k, x0:x0 + n]
    rgb[y0 + 1, x0 + 1] = P["patch2"] * 1.1
    for i in range(0, n, 2):
        rgb[y0 - 1, x0 + i] = rgb[y0 + n, x0 + i] = P["thread"] * s[y0, x0 + i]
        rgb[y0 + i, x0 - 1] = rgb[y0 + i, x0 + n] = P["thread"] * s[y0 + i, x0]
    return rgb


def hem_stitch(ctx, rgb):
    """A line of stitches near the lower edge of a piece of felt, and round a brim's top."""
    s = shade_of(ctx)
    if ctx.face == "top" and ctx.w > 40:
        for i in range(3, ctx.w - 3, 2):
            rgb[3, i] = P["f5"] * s[3, i]
            rgb[ctx.h - 4, i] = P["f5"] * s[ctx.h - 4, i]
        for j in range(3, ctx.h - 3, 2):
            rgb[j, 3] = P["f5"] * s[j, 3]
            rgb[j, ctx.w - 4] = P["f5"] * s[j, ctx.w - 4]
    elif ctx.face in ("front", "back", "left", "right") and ctx.h >= 9:
        for i in range(1, ctx.w - 1, 2):
            rgb[ctx.h - 3, i] = P["f4"] * s[ctx.h - 3, i]
    return rgb


def buckle(ctx, rgb):
    """The band's buckle: a dark frame, a bright plate, the hole and the tongue."""
    if ctx.face != "front":
        return rgb
    s = shade_of(ctx)
    cx, h = ctx.w // 2, ctx.h
    rgb[0:h, cx - 5:cx + 5] = P["g0"] * s[0:h, cx - 5:cx + 5]
    rgb[1:h - 1, cx - 4:cx + 4] = P["g4"] * s[1:h - 1, cx - 4:cx + 4]
    rgb[1, cx - 4:cx + 4] = P["g5"]
    rgb[2:h - 2, cx - 2:cx + 2] = P["f0"]
    rgb[2:h - 2, cx - 1] = P["g3"]
    return rgb


def trim_front(ctx, rgb):
    """The robe's opening: two bands of trim with a gold stud on every fourth row, a clasp with a stone."""
    if ctx.face != "front":
        return rgb
    s = shade_of(ctx)
    cx, h = ctx.w // 2, ctx.h
    for j0 in (cx - 5, cx + 1):
        for k, key in enumerate(("t3", "t2", "t2", "t1")):
            rgb[:, j0 + k] = P[key] * s[:, j0 + k]
    rgb[:, cx - 1:cx + 1] = P["r0"] * s[:, cx - 1:cx + 1]
    for y in range(9, h, 4):
        rgb[y, cx - 4] = rgb[y, cx + 3] = P["g4"]
    rgb[2:8, cx - 4:cx + 4] = P["g2"] * s[2:8, cx - 4:cx + 4]
    rgb[2, cx - 4:cx + 4] = P["g4"] * s[2, cx - 4:cx + 4]
    rgb[7, cx - 4:cx + 4] = P["g0"] * s[7, cx - 4:cx + 4]
    rgb[3:7, cx - 2:cx + 2] = P["c1"]
    rgb[3, cx - 2:cx + 1] = P["c3"]
    rgb[4, cx - 2] = P["c4"]
    rgb[6, cx - 1:cx + 2] = P["c0"]
    return rgb


def hem(ctx, rgb):
    """A band of trim along a piece's lower edge, lit along its top, a gold stud on every third texel."""
    if ctx.face in ("top", "bottom"):
        return rgb
    s = shade_of(ctx)
    h = ctx.h
    rgb[h - 4] = P["t4"] * s[h - 4]
    rgb[h - 3] = P["t2"] * s[h - 3]
    rgb[h - 2] = P["t2"] * s[h - 2]
    rgb[h - 1] = P["t0"] * s[h - 1]
    for i in range(1, ctx.w, 3):
        rgb[h - 3, i] = P["g4"] * s[h - 3, i]
    return rgb


def collar_edge(ctx, rgb):
    if ctx.face in ("top", "bottom"):
        return rgb
    s = shade_of(ctx)
    rgb[0] = P["g4"] * s[0]
    rgb[1] = P["g2"] * s[1]
    return rgb


# ---------------------------------------------------------------- the model
def mage():
    sc = S.Sculpt(noise_seed=7, noise_amp=0.0, spot=0.14, ao=0.50, ao_range=3.4)
    skin = M3.painted(P, SKIN, contrast=1.15, bias=0.04, values=[mottle(7.0, 0.05, 2)])
    hair = M3.painted(P, HAIR, contrast=1.3, bias=-0.02, values=[locks(3.0, 0.20, 3), sheen()])
    felt = M3.painted(P, FELT, contrast=1.4, bias=-0.13, values=[mottle(5.0, 0.10, 4)], decorate=[hem_stitch])
    gold = M3.painted(P, GOLD, contrast=1.35, gloss="g5", gloss_size=(0.10, 0.22))
    wood = M3.painted(P, WOOD, contrast=1.15, values=[grain(1.6, 0.12, 6)])

    def piece(parent, name, pivot, size, material, offset=(0, 0, 0), rot=B.QI, p=2.8, cast=True, shading="flat"):
        n = sc.rounded(parent, name, pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=material)
        n.mass.cast_ao = cast
        n.shape.shading = shading
        return n

    root = Node("Root")
    chest = piece(root, "Chest", (0, 0, 0), (40, 18, 20),
                  M3.painted(P, ROBE, contrast=1.35, bias=-0.12, values=[folds(5.5, 0.16, 5)], decorate=[trim_front]), offset=(0, 9, 0), p=3.2)
    robe_hem = M3.painted(P, ROBE, contrast=1.35, bias=-0.12, values=[folds(4.5, 0.16, 8)], decorate=[hem])
    for side, sx in (("L", 1), ("R", -1)):
        piece(chest, "Shoulder" + side, (sx * 20, 16, 0), (15, 10, 22), robe_hem, offset=(sx * 2, -3, 0), rot=q_axis("z", sx * -10), p=2.6)
        piece(chest, "Lapel" + side, (sx * 8, 18, 9), (11, 11, 2), M3.painted(P, ROBE, contrast=1.3, bias=-0.06, decorate=[collar_edge]),
              offset=(sx * 1, 4.5, 0), rot=q_mul(q_axis("y", sx * 24), q_axis("x", 12)), p=6.0, cast=False)
    piece(chest, "CollarBack", (0, 18, -8), (30, 14, 3), M3.painted(P, LINING, contrast=1.2, decorate=[collar_edge]),
          offset=(0, 7, 0), rot=q_axis("x", -6), p=6.0, cast=False)
    piece(chest, "Neck", (0, 18, 0), (12, 6, 11), skin, offset=(0, 3, 0), p=3.0)
    head = piece(chest, "Head", (0, 23, 0), (30, 30, 28),
                 M3.painted(P, SKIN, contrast=1.25, bias=0.0, values=[mottle(7.0, 0.05, 2)], decorate=[face_art]), offset=(0, 15, 1), p=3.4)
    piece(head, "Nose", (0, 12.5, 15), (3, 5, 3), skin, offset=(0, 0, 1), p=2.4)
    piece(head, "HairBack", (0, 30, -13), (34, 42, 5), ragged(hair, depth=6, seed=2), offset=(0, -21, 0), rot=q_axis("x", 4), p=5.0)
    for side, sx in (("L", 1), ("R", -1)):
        piece(head, "Ear" + side, (sx * 15.5, 13, 1), (2, 6, 4), skin, p=2.6, cast=False)
        piece(head, "HairSide" + side, (sx * 15.5, 30, -3), (3, 21, 22), ragged(hair, depth=4, seed=3 + sx), offset=(0, -10.5, 0), p=5.0)
        piece(head, "Lock" + side, (sx * 16.5, 28, 7), (5, 31, 9), ragged(hair, depth=6, seed=6 + sx), offset=(0, -15.5, 0), rot=q_axis("z", sx * 3), p=3.0)
        piece(head, "Strand" + side, (sx * 12.5, 28, 15.2), (4, 21, 3), ragged(hair, depth=5, seed=9 + sx, width=(2, 2)), offset=(0, -10.5, 0),
              rot=q_axis("z", sx * 6), p=3.0)
    piece(head, "Fringe", (0, 30, 15), (30, 8, 3), ragged(hair, depth=5, seed=1), offset=(0, -4, 0.6), p=5.0)
    piece(head, "Tuft", (7, 27, 16), (5, 8, 3), ragged(hair, depth=4, seed=14, width=(2, 3)), offset=(0, -4, 0), rot=q_axis("z", 22), p=3.0)
    brim = piece(head, "HatBrim", (0, 26, 0), (54, 3, 54), felt, offset=(0, 1.5, 0), rot=q_mul(q_axis("x", -7), q_axis("z", 3)), p=8.0)
    piece(brim, "HatBand", (0, 3, 0), (31, 6, 31), M3.painted(P, GOLD, contrast=1.35, decorate=[buckle]), offset=(0, 3, 0), p=6.0)
    c1 = piece(brim, "Crown1", (0, 9, 0), (28, 13, 28),
               M3.painted(P, FELT, contrast=1.4, bias=-0.13, values=[mottle(5.0, 0.10, 4)], decorate=[hem_stitch, stars(2, 1), patch]), offset=(0, 6.5, 0), rot=q_axis("x", -5), p=3.2)
    c2 = piece(c1, "Crown2", (0, 13, 0), (21, 12, 21),
               M3.painted(P, FELT, contrast=1.4, bias=-0.13, values=[mottle(5.0, 0.10, 9)], decorate=[hem_stitch, stars(1, 2)]), offset=(0, 6, 0),
               rot=q_mul(q_axis("x", -13), q_axis("z", 7)), p=3.0)
    c3 = piece(c2, "Crown3", (0, 12, 0), (14, 11, 14), M3.painted(P, FELT, contrast=1.4, bias=-0.13, values=[mottle(4.0, 0.10, 12)], decorate=[stars(1, 3)]),
               offset=(0, 5.5, 0), rot=q_mul(q_axis("x", -22), q_axis("z", 12)), p=2.8)
    tip = piece(c3, "HatTip", (0, 11, 0), (8, 9, 8), felt, offset=(0, 4.5, 0), rot=q_mul(q_axis("x", -34), q_axis("z", 16)), p=2.6)
    piece(tip, "HatStar", (0, 9, 0), (4, 4, 4), M3.painted(P, ("g2", "g3", "g4", "g5")), offset=(0, 2, 0), rot=q_axis("z", 45), p=2.4,
          cast=False, shading="fullbright")
    staff = piece(root, "Staff", (-31, 0, 7), (3, 48, 3), wood, offset=(0, 24, 0), rot=q_axis("z", -4), p=3.0, cast=False)
    claw = piece(staff, "StaffClaw", (0, 48, 0), (9, 4, 9), gold, offset=(0, 2, 0), p=3.0)
    for k, (dx, dz) in enumerate(((3.5, 3.5), (-3.5, 3.5), (3.5, -3.5), (-3.5, -3.5))):
        piece(claw, "Prong%d" % k, (dx, 4, dz), (2, 8, 2), gold, offset=(0, 4, 0), rot=q_mul(q_axis("z", -dx * 2.5), q_axis("x", dz * 2.5)),
              p=3.0, cast=False)
    crystal = piece(claw, "Crystal", (0, 5, 0), (6, 14, 6), M3.painted(P, GEM, contrast=1.6, bias=-0.10, gloss="c4", gloss_size=(0.14, 0.30)),
                    offset=(0, 7, 0), rot=q_axis("y", 45), p=2.2, cast=False, shading="fullbright")
    sc.glow(crystal, (0, 7, 0), P["c3"], 15.0, 0.42)              # its light on the hair and the brim beside it
    sc.finalize([root])
    return root


def moon(ctx, rgb):
    """A crescent moon sewn on the felt in pale gold thread."""
    if ctx.face != "front" or ctx.w < 14 or ctx.h < 7:
        return rgb
    s = shade_of(ctx)
    cx, cy = ctx.w // 4, ctx.h // 2
    for dy, cols in ((-2, (0, 1)), (-1, (-1, 0)), (0, (-1,)), (1, (-1, 0)), (2, (0, 1))):
        for dx in cols:
            y, x = cy + dy, cx + dx
            if 0 <= y < ctx.h and 0 <= x < ctx.w:
                rgb[y, x] = P["star"] * s[y, x]
    return rgb


def small_patch(ctx, rgb):
    """A patch sewn on the felt: plum cloth, darker to its foot, stitches in the felt's own pale thread."""
    if ctx.face != "front" or ctx.w < 16 or ctx.h < 7:
        return rgb
    s = shade_of(ctx)
    x0, y0, n = ctx.w - 9, 1, 5
    for k, key in enumerate(("patch2", "patch1", "patch1", "patch0", "patch0")):
        rgb[y0 + k, x0:x0 + n] = P[key] * s[y0 + k, x0:x0 + n]
    for i in range(0, n, 2):
        rgb[y0 + i, x0 - 1] = P["e6"] * s[y0 + i, x0 - 1]
        rgb[y0 + i, x0 + n] = P["e6"] * s[y0 + i, x0 + n]
    return rgb


def star_plate(ctx, rgb):
    """The band's clasp: a plate of dark gold and a five-texel star on it, its middle bright."""
    s = shade_of(ctx)
    h, w = ctx.h, ctx.w
    if ctx.face in ("front", "back", "left", "right"):
        rgb[0] = P["g4"] * s[0]
        rgb[h - 1] = P["g0"] * s[h - 1]
        for i in range(2, w - 1, 4):
            rgb[h // 2, i] = P["g0"] * s[h // 2, i]
            rgb[h // 2 - 1, i] = P["g5"] * s[h // 2 - 1, i]
    if ctx.face == "front":
        cx = w // 2
        rgb[0:h, cx - 4:cx + 5] = P["g0"] * s[0:h, cx - 4:cx + 5]
        rgb[1:h - 1, cx - 3:cx + 4] = P["g1"] * s[1:h - 1, cx - 3:cx + 4]
        m = h // 2
        rgb[m, cx - 2:cx + 3] = P["g4"]
        rgb[m - 2:m + 3, cx] = P["g4"]
        rgb[m - 1:m + 2, cx - 1:cx + 2] = P["g4"]
        rgb[m, cx] = P["g5"]
        rgb[m - 1, cx] = P["g5"]
    return rgb


BRIM = (54, 66, 40)                       # the brim: a square this wide, and two bars this long and this wide across it


def _pale(rgb, s, sl):
    rgb[sl] = rgb[sl] * 0.55 + P["e6"] * 0.45 * s[sl]


def worn_rim(ctx, rgb):
    """The brim's middle square: rubbed pale along the parts of its edge that are the brim's own outline (its
    corners, past the bars), and a row of stitches inside."""
    s = shade_of(ctx)
    if ctx.face == "top":
        c = (BRIM[0] - BRIM[2]) // 2
        for sl in ((0, slice(0, c)), (0, slice(ctx.w - c, ctx.w)), (-1, slice(0, c)), (-1, slice(ctx.w - c, ctx.w)),
                   (slice(0, c), 0), (slice(ctx.h - c, ctx.h), 0), (slice(0, c), -1), (slice(ctx.h - c, ctx.h), -1)):
            _pale(rgb, s, sl)
        if ctx.w > 12 and ctx.h > 12:
            for i in range(4, ctx.w - 4, 2):
                rgb[3, i] = P["e6"] * s[3, i]
                rgb[ctx.h - 4, i] = P["e6"] * s[ctx.h - 4, i]
            for j in range(4, ctx.h - 4, 2):
                rgb[j, 3] = P["e6"] * s[j, 3]
                rgb[j, ctx.w - 4] = P["e6"] * s[j, ctx.w - 4]
    elif ctx.face in ("front", "back", "left", "right"):
        _pale(rgb, s, 0)
    return rgb


def bar_rim(ctx, rgb):
    """One of the brim's two bars: pale along its ends and the short lengths of its sides that stand out past the
    middle square, so the three pieces read as one stepped disc."""
    s = shade_of(ctx)
    if ctx.face == "top":
        e = (BRIM[1] - BRIM[0]) // 2
        if ctx.w >= ctx.h:
            for sl in ((slice(None), 0), (slice(None), -1), (0, slice(0, e)), (-1, slice(0, e)), (0, slice(ctx.w - e, ctx.w)), (-1, slice(ctx.w - e, ctx.w))):
                _pale(rgb, s, sl)
        else:
            for sl in ((0, slice(None)), (-1, slice(None)), (slice(0, e), 0), (slice(0, e), -1), (slice(ctx.h - e, ctx.h), 0), (slice(ctx.h - e, ctx.h), -1)):
                _pale(rgb, s, sl)
    elif ctx.face in ("front", "back", "left", "right"):
        _pale(rgb, s, 0)
    return rgb


def hat():
    """The Mage's emblem (Angel, Nov 30: "I liked just the mage cap better, no face"): the hat alone. A brim cut in
    steps like a block circle; a cone in eight pieces that leans and crooks over; a gold band with a star for a clasp;
    a moon, stars and a patch sewn on; a charm at the tip. The light comes from the upper left of the view the emblem
    is drawn from, so the face toward us is lit and the one beside it falls into violet shadow."""
    sc = S.Sculpt(light=(-0.38, 0.80, 0.58), ambient=0.54, diffuse=0.52, noise_seed=11, noise_amp=0.0, spot=0.10, ao=0.34, ao_range=2.4)

    def felt(seed, dec=(), bias=-0.06):
        return M3.painted(P, ROYAL[:6], contrast=1.5, bias=bias, values=[mottle(5.0, 0.07, seed), folds(3.4, 0.10, seed + 1)], decorate=list(dec))

    brim_felt = M3.painted(P, ROYAL[:6], contrast=1.45, bias=-0.14, values=[mottle(6.0, 0.10, 3)], decorate=[worn_rim])

    def piece(parent, name, pivot, size, material, offset=(0, 0, 0), rot=B.QI, p=2.8, cast=True, shading="flat"):
        n = sc.rounded(parent, name, pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=material)
        n.mass.cast_ao = cast
        n.shape.shading = shading
        return n

    root = Node("Root")
    bar_felt = M3.painted(P, ROYAL[:6], contrast=1.45, bias=-0.14, values=[mottle(6.0, 0.10, 3)], decorate=[bar_rim])
    brim = piece(root, "Brim", (0, 0, 0), (BRIM[0], 3.2, BRIM[0]), brim_felt, offset=(0, 1.6, 0), rot=q_mul(q_axis("x", 5), q_axis("z", 3)), p=8.0)
    piece(brim, "BrimWide", (0, 1.5, 0), (BRIM[1], 3.0, BRIM[2]), bar_felt, p=8.0)
    piece(brim, "BrimDeep", (0, 1.4, 0), (BRIM[2], 2.8, BRIM[1]), bar_felt, p=8.0)
    piece(brim, "Band", (0, 3, 0), (35, 5, 35), M3.painted(P, GOLD, contrast=1.45, bias=-0.02, decorate=[star_plate]), offset=(0, 2.5, 0), p=6.0)
    widths = (32, 28, 24, 20, 16, 12, 9, 6)
    heights = (10, 7, 7, 7, 6, 6, 6, 6)
    lean = ((-2, -2), (-3, -4), (-3, -6), (-4, -9), (-4, -12), (-4, -16), (-3, -22), (0, -28))
    sewn = ([stars(2, 1)], [moon], [stars(1, 2), small_patch], [stars(1, 3)], [stars(1, 4)], [], [], [])
    parent, top = brim, 3.0
    for i, (w, h) in enumerate(zip(widths, heights)):
        parent = piece(parent, "Crown%d" % (i + 1), (0, top, 0), (w, h, w), felt(4 + i * 3, sewn[i], bias=-0.17), offset=(0, h / 2, 0),
                       rot=q_mul(q_axis("x", lean[i][0]), q_axis("z", lean[i][1])), p=5.0)
        top = h
    charm = piece(parent, "Charm", (0, top, 0), (5, 5, 5), M3.painted(P, ("g2", "g3", "g4", "g5")), offset=(0, 2.6, 0), rot=q_axis("z", 45), p=2.2,
                  cast=False, shading="fullbright")
    sc.glow(charm, (0, 2.6, 0), P["g3"], 8.0, 0.22)             # its light on the felt beside it
    sc.finalize([root])
    return root


def build(what="hat"):
    root = hat() if what == "hat" else mage()
    atlas, _aw, _ah = B.pack_atlas([root], width=256)
    return B.to_json([root]), atlas, B.count_nodes([root])


def shot(model, atlas, az=-28.0, el=10.0, look=(0, 47, 2), span=74.0, size=512, fov=20.0, cut=True):
    """The model from az degrees round it and el above, the picture span units tall at what it looks at. Lit flat:
    the texture carries the light, as in the game."""
    dist = span / 2 / math.tan(math.radians(fov) / 2)
    a, e = math.radians(az), math.radians(el)
    eye = (look[0] + dist * math.sin(a) * math.cos(e), look[1] + dist * math.sin(e), look[2] + dist * math.cos(a) * math.cos(e))
    return B.render(B.flatten(model), [atlas], eye, look, size=(size, size), fov=fov, ssaa=3, flat_light=0.97, bloom=0.25, alpha=cut)


HAT_VIEW = dict(az=30.0, el=21.0, look=(7, 26, 0), span=84.0)
_HAT = {}


def emblem(size=512, margin=0.05):
    """The hat, cut out and filling its square: what stands for the Mage in the turn order, on its plate and as its
    class's mark."""
    if "m" not in _HAT:
        _HAT["m"] = build("hat")
    if "big" not in _HAT:
        model, atlas, _n = _HAT["m"]
        big = shot(model, atlas, size=1024, **HAT_VIEW)
        x0, y0, x1, y1 = big.getchannel("A").getbbox()
        side = int(max(x1 - x0, y1 - y0) * (1 + 2 * margin))
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        sq.alpha_composite(big, (side // 2 - cx, side // 2 - cy))
        _HAT["big"] = sq
    return _HAT["big"].resize((size, size), Image.LANCZOS)


def face(size=512):
    """The Mage's picture for a medallion or a plate: the hat (the bust with a face was turned down on Nov 30)."""
    return emblem(size)


def export(folder, what="hat", name="MageHat"):
    """The model itself in the game's format, for the day it stands in the world (worn, an item, a prop): its
    .blockymodel and its texture."""
    import json
    os.makedirs(folder, exist_ok=True)
    model, atlas, n = build(what)
    json.dump(model, open(os.path.join(folder, name + ".blockymodel"), "w"))
    Image.fromarray(atlas, "RGBA").save(os.path.join(folder, name + ".png"))
    print("%s: %d nodes, %s and its texture in %s" % (what, n, name + ".blockymodel", folder))


if __name__ == "__main__":
    import sys
    os.makedirs(OUT, exist_ok=True)
    if "export" in sys.argv[1:]:
        export(sys.argv[sys.argv.index("export") + 1])
        sys.exit()
    what = "bust" if "bust" in sys.argv[1:] else "hat"
    model, atlas, n = build(what)
    if what == "bust":
        shot(model, atlas).save(OUT + "bust_mage.png")
        views = ((-28, 10, 74, (0, 47, 2)), (0, 4, 110, (-4, 40, 0)), (38, 16, 110, (-4, 40, 0)))
    else:
        emblem(512).save(OUT + "hat_mage.png")
        views = ((30, 21, 84, (7, 26, 0)), (0, 6, 98, (7, 27, 0)), (-140, 30, 98, (7, 27, 0)))
    sheet = Image.new("RGBA", (3 * 420 + 300, 440), (44, 56, 66, 255))
    for i, (az, el, span, look) in enumerate(views):
        sheet.alpha_composite(shot(model, atlas, az=az, el=el, span=span, size=420, look=look), (i * 420, 10))
    tex = Image.fromarray(atlas, "RGBA")
    k = max(1, 280 // max(tex.size))
    sheet.alpha_composite(tex.resize((tex.width * k, tex.height * k), Image.NEAREST), (3 * 420 + 10, 10))
    sheet.convert("RGB").save(OUT + ("bust_mage_sheet.png" if what == "bust" else "hat_mage_sheet.png"))
    print("%s: %d nodes, texture %s" % (what, n, tex.size))
