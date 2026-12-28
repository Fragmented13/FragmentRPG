"""What the base needs of our own (Dec 25, 2026): the board with a drawing on it that stands on every plot, hanging signs for the places that had none, a ship's
wheel, a mirror, a drum, and the gold arrow over whatever has something to do for you.

All are blocks but the arrow: models in the game's format for a block (32 units and 32 texels to a block, the origin in the middle of the cell's floor, the front
toward +z), made as the camp's signs and trophies are (camp6.py). The drawings on the boards are plans7/<key>.png: each is the place's own highest level in ink and
wash, drawn from its blocks. The arrow is a body like the props' (Server/Models), 64 units to a block.

  python3 base7.py [word ...]   a sheet to look at: out/p3/base7.png
  python3 base7.py export       Common/Blocks/FragmentRPG/Base, Server/Item/Items/FragmentRPG/Base, and their names in fragmentrpg.lang
"""
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

import blocky as B
import camp6
import lost3 as L
from blocky import Node, Shape, q_axis, q_mul
from camp6 import IRON, OAK, P, Thing, edge, paint, quad
from lost3 import BRASS, PAPER, RED, WALNUT

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PLACES = ("yard", "forge", "library", "kitchen", "still", "hall", "ship", "light")


def plan(key):
    """An easel of oak with a sheet pinned to its board: what will stand here."""
    t = Thing(5, ambient=0.70)
    wood = paint(OAK, 1.35, 0.02, 0.10, [edge("o5", 0.6)])
    tilt = q_axis("x", -8)
    j = Node("Board", pivot=(0, 33, 2), rot=tilt)
    t.root.add(j)
    t.box((0, 0, 0), (62, 54, 3), paint(OAK, 1.2, -0.22, 0.12), on=j)
    for s in (-1, 1):
        t.box((s * 31, -2, 0.5), (4, 62, 6), wood, on=j)
        t.box((s * 31, -22, 0), (5, 34, 5), wood, on=j)
    t.box((0, 28, 0.5), (70, 4, 6), wood, on=j)
    t.box((0, -28, 0.5), (66, 4, 6), wood, on=j)
    t.box((0, -30, -15), (4, 34, 4), wood, on=j, rot=q_axis("x", 34))
    f = os.path.join(HERE, "plans7", key + ".png")
    im = Image.open(f).convert("RGBA") if os.path.exists(f) else Image.new("RGBA", (60, 52), (232, 214, 172, 255))
    a = np.array(im)
    for x, y, w, h in ((0, 0, 3, 2), (57, 0, 3, 2), (0, 50, 2, 2), (57, 49, 3, 3)):         # the corners of the sheet are worn
        a[y:y + h, x:x + w, 3] = 0
    quad(t, (0, 0, 1.9), Image.fromarray(a), on=j, shading="flat")
    for s in (-1, 1):                                                                     # two pins of red
        t.box((s * 26, 23, 2.6), (3, 3, 2), paint(RED, 1.2, 0.2, 0.0), on=j)
    return t.done()


# ------------------------------------------------------------------------------------------------ the signs: a thing of ours, seen close, on its own ground

def ground(size, top, low, seed=4):
    """A sign's painted ground: lighter in its middle, laid on in short strokes."""
    y, x = np.mgrid[0:size, 0:size] / (size - 1)
    r = np.clip(1.15 - 1.5 * np.hypot(x - .5, y - .46), 0, 1)[..., None]
    rng = np.random.default_rng(seed)
    n = (rng.random((size // 3 + 1, size // 6 + 1)).repeat(3, 0).repeat(6, 1)[:size, :size] - .5)[..., None]
    return np.clip(np.array(low) * (1 - r) + np.array(top) * r + n * 16, 0, 255)


def of(root, size, top, low, turn=24, up=16, far=2.5, fov=24, at=None):
    """A model of ours painted on a sign."""
    atlas, w, h = B.pack_atlas([root], width=256)
    f = B.flatten(B.to_json([root], fmt="prop"))
    v = np.concatenate([q["verts"] for q in f])
    lo, hi = v.min(0), v.max(0)
    mid = (lo + hi) / 2 if at is None else np.array(at, float)
    d = float(np.linalg.norm(hi - lo)) * far
    a, e = math.radians(turn), math.radians(up)
    eye = (mid[0] + d * math.sin(a) * math.cos(e), mid[1] + d * math.sin(e), mid[2] + d * math.cos(a) * math.cos(e))
    im = B.render(f, [np.array(atlas)], eye, tuple(mid), size=(size * 6, size * 6), fov=fov, ssaa=2, flat_light=0.9, alpha=True).resize((size, size), Image.LANCZOS)
    p = np.asarray(im, np.float32)
    m = p[..., 3:] / 255
    dark = np.zeros((size, size), bool)
    s = p[..., 3] > 110
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        dark |= ~s & np.roll(s, (dy, dx), (0, 1))
    g = ground(size, top, low)
    out = g * (1 - m) + p[..., :3] * m
    out[dark] = (14, 9, 16)
    out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
    ImageDraw.Draw(out).rectangle([0, 0, size - 1, size - 1], outline=(12, 8, 14, 255))
    return out


def t_book():
    t = Thing(3, ambient=0.72)
    page = paint(PAPER, 1.2, 0.18, 0.04, [camp6.lines("c2", 4, .30, axis=1)])
    for s in (-1, 1):
        j = Node("P", pivot=(0, 6, 0), rot=q_axis("z", s * 14))
        t.root.add(j)
        t.box((s * 11.5, -1.5, 0), (24, 3, 30), paint(["n1", "n2", "n3", "n4", "n5"], 1.3, 0.1, 0.05, [edge("b3", .8)]), on=j)
        t.box((s * 11, 1.5, 0), (21, 4, 27), page, on=j)
    t.box((0, 10, 4), (4, 1, 24), paint(RED, 1.2, 0.2, 0.0))
    t.box((0, 4, 17), (4, 9, 2), paint(RED, 1.2, 0.1, 0.0))
    return t.done()


def t_flask():
    t = Thing(3, ambient=0.74)
    glass = paint(["a0", "a1", "a2", "a3", "a4"], 1.3, 0.05, 0.03)
    brew = paint(["m1", "m2", "m3", "m4", "m5"], 1.5, 0.22, 0.05)
    for w, h, y in ((26, 5, 3), (32, 14, 12), (24, 6, 22)):
        t.box((0, y, 0), (w, h, w), brew if y < 20 else glass)
    t.box((0, 31, 0), (10, 14, 10), glass)
    t.box((0, 39, 0), (15, 4, 15), glass)
    t.box((0, 43, 0), (9, 6, 9), paint(WALNUT, 1.3, 0.05, 0.08))
    for x, y in ((-7, 13), (4, 9), (8, 16), (-2, 18)):
        t.box((x, y, 16.6), (4, 4, 1), paint(["m5", "x5"], 1.0, 0.3, 0.0), shading="fullbright")
    return t.done()


def t_cup():
    """What hangs over the hall: a cup of gold with two ears, between two leaves."""
    t = Thing(3, ambient=0.70)
    gold = paint(["g0", "g1", "g2", "g3", "g4"], 1.5, 0.1, 0.05, [edge("g4", .8)])
    for w, h, y in ((22, 5, 2), (8, 9, 9), (18, 6, 16), (28, 14, 26), (32, 5, 35)):
        t.box((0, y, 0), (w, h, w), gold)
    for s in (-1, 1):
        t.box((s * 20, 31, 0), (10, 4, 5), gold)
        t.box((s * 23, 25, 0), (4, 13, 5), gold)
        t.box((s * 18, 20, 0), (9, 4, 5), gold)
        for k in range(4):
            t.box((s * (30 - k), 6 + 9 * k, -4), (9, 6, 3), paint(["m1", "m2", "m3", "m4"], 1.4, 0.1, 0.05), rot=q_axis("z", s * (30 - 60 * (k % 2))))
    t.box((0, 26, 14.6), (10, 8, 1), paint(RED, 1.3, 0.2, 0.0))
    return t.done()


def t_ship():
    t = Thing(3, ambient=0.72)
    hull = paint(WALNUT, 1.4, 0.06, 0.10, [camp6.lines("w0", 4, .5, axis=1)])
    for w, y, z in ((30, 2, 10), (40, 7, 13), (48, 12, 15)):
        t.box((0, y, 0), (w, 5, z), hull)
    t.box((24, 17, 0), (7, 7, 13), hull)
    t.box((-24, 16, 0), (5, 5, 10), hull)
    t.box((0, 32, 0), (3, 40, 3), paint(OAK, 1.3, 0.0, 0.05))
    cloth = paint(["c1", "c2", "c3", "c4", "x5"], 1.2, 0.2, 0.04)
    for w, y, z in ((26, 24, 4), (32, 31, 6), (30, 38, 5), (22, 45, 3)):
        t.box((0, y, z), (w, 7, 2), cloth)
    t.box((6, 53, 0), (11, 5, 1), paint(RED, 1.3, 0.2, 0.0))
    return t.done()


def t_compass():
    t = Thing(3, ambient=0.74)
    brass = paint(BRASS, 1.5, 0.08, 0.05, [edge("b4", .8)])
    for w, d in ((30, 44), (40, 34), (44, 24)):
        t.box((0, 4, 0), (w, 8, d), brass)
    for w, d in ((26, 36), (34, 28), (36, 20)):
        t.box((0, 8.4, 0), (w, 1, d), paint(PAPER, 1.1, 0.25, 0.03))
    j = Node("N", pivot=(0, 10, 0), rot=q_axis("y", 34))
    t.root.add(j)
    t.box((0, 0, 8), (6, 2, 14), paint(RED, 1.4, 0.2, 0.0), on=j)
    t.box((0, 0, 16), (3, 2, 4), paint(RED, 1.4, 0.3, 0.0), on=j)
    t.box((0, 0, -8), (6, 2, 14), paint(["n1", "n2", "n3", "n4"], 1.4, 0.0, 0.0), on=j)
    t.box((0, 1.5, 0), (5, 2, 5), brass, on=j)
    return t.done()


def t_hammer():
    t = Thing(3, ambient=0.72)
    j = Node("H", pivot=(0, 22, 0), rot=q_axis("z", 34))
    t.root.add(j)
    t.box((0, -4, 0), (6, 44, 6), paint(OAK, 1.4, 0.1, 0.08), on=j)
    t.box((0, 20, 0), (30, 13, 13), paint(IRON, 1.5, 0.12, 0.05, [edge("i5", .8)]), on=j)
    k = Node("S", pivot=(0, 18, -9), rot=q_axis("z", -40))
    t.root.add(k)
    t.box((0, 0, 0), (52, 9, 3), paint(OAK, 1.3, 0.05, 0.14), on=k)
    return t.done()


PICTURES = {"Read": (t_book, (74, 104, 170), (20, 26, 58), dict(up=42, turn=18)), "Brew": (t_flask, (70, 132, 92), (14, 38, 36), dict(up=10)), "Hall": (t_cup, (128, 62, 92), (38, 16, 40), dict(up=10, turn=14)),
            "Sail": (t_ship, (92, 158, 190), (22, 50, 84), dict(up=8, turn=22)), "Chart": (t_compass, (70, 150, 150), (14, 46, 58), dict(up=52, turn=0)), "Build": (t_hammer, (196, 142, 74), (74, 42, 26), dict(up=6, turn=20))}


def sign(key):
    """A hanging board like the camp's (camp6.sign), its painting one of the things above."""
    make, top, low, how = PICTURES[key]
    keep = camp6.picture
    camp6.picture = lambda k, n: of(make(), n, top, low, **how)
    try:
        return camp6.sign(key, False)
    finally:
        camp6.picture = keep


# ------------------------------------------------------------------------------------------------ things that stand there

def wheel():
    """A ship's wheel on a post: what one takes hold of at the harbour."""
    t = Thing(5, ambient=0.66)
    wood = paint(OAK, 1.4, 0.04, 0.10, [edge("o5", .6)])
    brass = paint(BRASS, 1.5, 0.06, 0.05, [edge("b4", .8)])
    t.box((0, 3, -6), (22, 6, 16), wood)
    t.box((0, 16, -8), (10, 24, 8), wood)
    j = Node("Wheel", pivot=(0, 33, 0))
    t.root.add(j)
    t.box((0, 0, 0), (9, 9, 8), brass, on=j)
    for k in range(4):
        t.box((0, 0, 0), (3, 50, 3), wood, on=j, rot=q_axis("z", 45 * k))
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        t.box((17 * math.sin(a), 17 * math.cos(a), 0), (15, 4, 5), wood, on=j, rot=q_axis("z", -(45 * k + 22.5)))
    return t.done()


def mirror():
    """A tall glass in a frame of gold on two feet, a cloth over one corner: cloaks, hats and colours."""
    t = Thing(5, ambient=0.70)
    gold = paint(BRASS, 1.5, 0.05, 0.06, [edge("b4", .8)])
    tilt = q_axis("x", -5)
    j = Node("Glass", pivot=(0, 31, 0), rot=tilt)
    t.root.add(j)
    for s in (-1, 1):
        t.box((s * 17, 3, 0), (6, 6, 22), gold)
        t.box((s * 17, 16, -1), (4, 24, 4), gold)
        t.box((s * 13, 0, 0), (4, 52, 5), gold, on=j)
        t.box((s * 13, 27, 0), (7, 7, 7), gold, on=j)
    for y in (-26, 28):
        t.box((0, y, 0), (26, 5, 5), gold, on=j)
    t.box((0, 32, 0), (12, 6, 6), gold, on=j)
    t.box((0, 0, -1), (24, 52, 2), paint(WALNUT, 1.2, -0.2, 0.08), on=j)
    a = np.zeros((50, 22, 4), np.uint8)
    y, x = np.mgrid[0:50, 0:22]
    g = np.clip(.45 + .5 * ((x + y * .55) % 26 < 7) + .12 * ((x + y * .55) % 26 < 10) - y / 160, 0, 1)[..., None]
    a[..., :3] = np.clip(np.array((52, 92, 112)) * (1 - g) + np.array((206, 236, 240)) * g, 0, 255)
    a[..., 3] = 255
    quad(t, (0, 1, .6), Image.fromarray(a), on=j)
    t.box((9, 25, 2), (13, 9, 4), paint(RED, 1.4, 0.05, 0.06), on=j)
    t.box((14, 13, 2), (5, 20, 3), paint(RED, 1.4, 0.0, 0.06), on=j)
    return t.done()


def drum():
    """A drum as wide as a barrel, hide over it, cords down its sides."""
    t = Thing(5, ambient=0.66)
    body = paint(RED, 1.4, -0.02, 0.08, [camp6.lines("r1", 7, .5)])
    for w, d in ((18, 28), (24, 24), (28, 18)):
        t.box((0, 11, 0), (w, 22, d), body)
        t.box((0, 23, 0), (w + 1, 3, d + 1), paint(BRASS, 1.4, 0.05, 0.05))
        t.box((0, 25, 0), (w - 1, 2, d - 1), paint(["k2", "k3", "k4", "k5"], 1.2, 0.15, 0.06))
        t.box((0, 1.5, 0), (w + 1, 3, d + 1), paint(BRASS, 1.4, 0.0, 0.05))
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        t.box((14.6 * math.sin(a), 12, 14.6 * math.cos(a)), (2, 18, 1.4), paint(["k3", "k4", "k5"], 1.2, 0.1, 0.0), rot=q_mul(q_axis("y", 45 * k + 22.5), q_axis("z", 18 if k % 2 else -18)))
    return t.done()


def bell():
    """The bell Cobb rings when it is ready: brass, as large as a head, on a hook, a rope with a knot under it."""
    t = Thing(5, ambient=0.66)
    brass = lambda b: paint(BRASS, 1.5, b, 0.05, [edge("b4", .8)])
    t.box((0, 30, 0), (3, 5, 3), paint(IRON, 1.2, 0.0, 0.05))
    t.box((0, 26, 0), (8, 4, 8), brass(0.10))
    t.box((0, 20, 0), (12, 9, 12), brass(0.06))
    t.box((0, 13, 0), (15, 6, 15), brass(0.02))
    t.box((0, 9, 0), (18, 3, 18), brass(0.12))
    t.box((0, 6, 0), (4, 5, 4), paint(IRON, 1.2, 0.05, 0.05))
    t.box((0, -1, 0), (2, 10, 2), paint(["k2", "k3", "k4", "k5"], 1.2, 0.10, 0.05))
    t.box((0, -7, 0), (4, 4, 4), paint(RED, 1.3, 0.1, 0.0))
    return t.done()


def small(key, w, h):
    """A place's drawing, made small."""
    f = os.path.join(HERE, "plans7", key + ".png")
    return Image.open(f).convert("RGB").crop((3, 2, 57, 50)).resize((w, h), Image.BOX) if os.path.exists(f) else Image.new("RGB", (w, h), (232, 214, 172))


def board():
    """The builder's board: one large sheet, three blocks wide and two high, with the eight places drawn on it round a fire, a gate over them and a tree under them, pinned to
    the planks behind it. It hangs in the middle of the six cells and reaches over all of them."""
    t = Thing(5, ambient=0.70)
    wood = paint(OAK, 1.35, 0.02, 0.10, [edge("o5", 0.6)])
    t.box((0, 32, -13), (96, 62, 3), paint(OAK, 1.2, -0.22, 0.12))
    for s in (-1, 1):
        t.box((s * 47, 32, -12), (4, 66, 6), wood)
        t.box((0, 32 + s * 31, -12), (92, 4, 6), wood)
    w, h = 90, 58
    rng = np.random.default_rng(5)
    a = np.array([232, 214, 172], np.float32) * (0.94 + .10 * rng.random((h // 2, w // 2)).repeat(2, 0).repeat(2, 1))[..., None]
    a[4::8] *= .96
    a[:, 4::8] *= .96
    ink, sand = np.array([96, 62, 42]), np.array([206, 176, 122])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    spots = {"ship": (2, 4), "light": (66, 4), "forge": (2, 22), "yard": (66, 22), "kitchen": (2, 40), "still": (66, 40), "hall": (24, 40), "library": (45, 40)}
    for k, (x, y) in spots.items():                                                        # the ways from the fire, dotted
        cx, cy = x + 10, y + 8
        n = int(math.hypot(cx - 45, cy - 24) // 3)
        for q in range(2, n):
            if q % 2:
                px, py = 45 + (cx - 45) * q / n, 24 + (cy - 24) * q / n
                d.rectangle((px, py, px + 1, py), fill=tuple(int(v) for v in ink))
    for k, (x, y) in spots.items():
        im.paste(small(k, 21, 17), (x, y))
        d.rectangle((x - 1, y - 1, x + 21, y + 17), outline=tuple(int(v) for v in sand))
    for x in (36, 53):                                                                     # the gate
        d.rectangle((x, 4, x + 2, 13), fill=tuple(int(v) for v in ink))
    d.rectangle((34, 3, 57, 5), fill=(188, 92, 44))
    d.polygon([(45, 17), (49, 25), (41, 25)], fill=(226, 104, 40))                          # the fire
    d.polygon([(45, 20), (47, 25), (43, 25)], fill=(250, 206, 92))
    d.line((40, 26, 50, 26), fill=tuple(int(v) for v in ink), width=1)
    b = np.dstack([np.array(im), np.full((h, w), 255, np.uint8)])
    for x, y, cw, ch in ((0, 0, 3, 2), (w - 4, 0, 4, 2), (0, h - 3, 2, 3), (w - 3, h - 2, 3, 2), (40, 0, 5, 1)):       # a worn edge
        b[y:y + ch, x:x + cw, 3] = 0
    quad(t, (0, 32, -11.2), Image.fromarray(b), shading="flat")
    for x, y in ((-41, 57), (41, 56), (-42, 7), (41, 6)):
        t.box((x, y, -10.6), (3, 3, 2), paint(RED, 1.2, 0.2, 0.0))
    return t.done()


THINGS = {**{"Plan_" + k.capitalize(): (lambda k=k: plan(k)) for k in PLACES}, **{"Sign_" + k: (lambda k=k: sign(k)) for k in PICTURES}, "Wheel": wheel, "Mirror": mirror, "Drum": drum, "Board": board, "Bell": bell}
NAMES = {**{"Plan_" + k.capitalize(): "What will stand here" for k in PLACES}, **{"Sign_" + k: "A sign of the base" for k in PICTURES}, "Wheel": "A ship's wheel", "Mirror": "A mirror", "Drum": "A drum", "Board": "The builder's board", "Bell": "A dinner bell"}
LIGHT = {"Sign_" + k: {"Color": "#753", "Radius": 6} for k in PICTURES}


def build(name):
    root = THINGS[name]()
    for wide in (64, 96, 128, 192, 256, 384, 512):
        try:
            atlas, w, h = B.pack_atlas([root], width=wide)
        except (ValueError, AssertionError, TypeError):
            continue
        if h <= 1.5 * wide:
            break
    high, broad = -(-atlas.shape[0] // 32) * 32, -(-atlas.shape[1] // 32) * 32
    full = np.zeros((high, broad, 4), np.uint8)
    full[:atlas.shape[0], :atlas.shape[1]] = atlas
    n = B.count_nodes([root])
    assert n <= 60 and max(full.shape) <= 512, (name, n, full.shape)
    return B.to_json([root], fmt="prop"), full, n


def item(name):
    hung = name.startswith("Sign_") or name in ("Board", "Bell")
    block = {"Material": "Empty" if hung else "Solid", "DrawType": "Model", "Opacity": "Transparent", "CustomModel": "Blocks/FragmentRPG/Base/%s.blockymodel" % name,
             "CustomModelTexture": [{"Texture": "Blocks/FragmentRPG/Base/%s.png" % name, "Weight": 1}], "VariantRotation": "NESW", "Flags": {"IsStackable": False}}
    if not hung:
        block["HitboxType"] = "Pumpkin"
    block.update({"BlockSoundSetId": "Wood", "PhysicalMaterialId": "Wood", "BlockParticleSetId": "Wood"})
    if name in LIGHT:
        block["Light"] = LIGHT[name]
    key = "Fragment_Rpg_" + name
    return key, {"TranslationProperties": {"Name": "fragmentrpg.items.%s.name" % key}, "Icon": "Icons/ItemsGenerated/Furniture_Crude_Brazier.png", "Categories": ["Blocks.Deco"], "MaxStack": 1,
                 "PlayerAnimationsId": "Block", "Interactions": {"Primary": "Block_Primary", "Secondary": "Block_Secondary"}, "BlockType": block}


def export():
    common, items = (os.path.join(REPO, "assets", *p) for p in (("Common", "Blocks", "FragmentRPG", "Base"), ("Server", "Item", "Items", "FragmentRPG", "Base")))
    for folder in (common, items):
        os.makedirs(folder, exist_ok=True)
        for f in os.listdir(folder):
            if not f.startswith("Rpg_Base_"):                                              # (what is held is tools/base_assets.py's)
                os.remove(os.path.join(folder, f))
    lang = os.path.join(REPO, "assets", "Server", "Languages", "en-US", "fragmentrpg.lang")
    mine = {"Fragment_Rpg_" + n for n in THINGS}
    text = [l for l in open(lang, encoding="utf-8").read().rstrip("\n").split("\n") if not (l.startswith("items.") and l.split(".")[1] in mine)]
    for name in THINGS:
        model, atlas, n = build(name)
        with open(os.path.join(common, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(os.path.join(common, name + ".png"), optimize=True)
        key, data = item(name)
        with open(os.path.join(items, key + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        text.append("items.%s.name = %s" % (key, NAMES[name]))
    with open(lang, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(text) + "\n")
    print("the base's things: %d models" % len(THINGS))


# ------------------------------------------------------------------------------------------------ the gold arrow: a body, not a block

GOLD = [(74, 34, 8), (148, 80, 14), (214, 138, 26), (250, 190, 48), (255, 222, 96), (255, 246, 178)]


def arrow():
    """It points down at whatever has something to do for you: a stem and a head in three steps, 0.45 blocks wide and 0.62 high, its own light in it, dark at its edge. It
    rises and sinks a little and turns once in four seconds. Returns the model, its texture and its clip."""
    root = Node("Arrow", pivot=(0, 20, 0))

    def gold(face, w, h, top=0.0):
        a = np.zeros((h, w, 4), np.uint8)
        for y in range(h):
            for x in range(w):
                rim = min(x, y, w - 1 - x, h - 1 - y)
                k = 5 if face == "top" else 1 if face == "bottom" else 4 if y < h * .35 else 3 if x < w * .66 else 2
                a[y, x] = (*GOLD[max(0, k - 2) if rim == 0 and min(w, h) > 5 else k], 255)
        return a
    rows = [("Stem", (0, 25, 0), (13, 22, 10)), ("Head1", (0, 9.5, 0), (30, 9, 12)), ("Head2", (0, 1.5, 0), (20, 7, 12)), ("Head3", (0, -5, 0), (10, 6, 12))]
    for name, at, size in rows:
        root.add(Node(name, pivot=at, shape=Shape("box", size, painter=gold, shading="fullbright")))
    model = B.to_json([root])
    atlas, w, h = B.pack_atlas([root], width=128)
    a = B.Anim(240)                                                                        # frames, 60 to a second
    for k in range(9):
        a.pos("Arrow", 30 * k, (0, 5.5 * math.sin(math.pi * k / 2), 0), smooth=True)
        a.rot("Arrow", 30 * k, q_axis("y", 45 * (k % 8)), smooth=False)
    return model, atlas, {"Loop": a.to_json()}


def export_arrow():
    import prop3 as P
    model, atlas, clips = arrow()
    P.write_model("Base_Arrow", "Rpg_Base_Arrow", model, atlas, clips, "Base_Arrow", {"Min": {"X": -0.3, "Y": 0.0, "Z": -0.3}, "Max": {"X": 0.3, "Y": 0.8, "Z": 0.3}}, loops=("Loop",))
    print("the arrow")


def look(words, size=300, cols=6):
    names = [n for n in THINGS if not words or any(w.lower() in n.lower() for w in words)]
    rows = -(-len(names) // cols)
    sheet = Image.new("RGBA", (size * cols, (size + 18) * rows), (96, 134, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        model, atlas, n = build(name)
        faces = B.flatten(model)
        v = np.concatenate([f["verts"] for f in faces])
        lo, hi = v.min(0), v.max(0)
        at = (lo + hi) / 2
        far = float(np.linalg.norm(hi - lo)) * 2.6
        a, e = math.radians(16), math.radians(10)
        eye = (at[0] + far * math.sin(a) * math.cos(e), at[1] + far * math.sin(e), at[2] + far * math.cos(a) * math.cos(e))
        im = B.render(faces, [atlas], eye, tuple(at), size=(size, size), fov=25, ssaa=2, flat_light=0.97, alpha=True)
        x, y = i % cols * size, i // cols * (size + 18)
        sheet.alpha_composite(im.convert("RGBA"), (x, y))
        d.text((x + 6, y + size + 2), "%s  %d nodes  %dx%d" % (name, n, atlas.shape[1], atlas.shape[0]), fill=(255, 255, 255, 255))
    out = os.environ.get("BASE7_OUT") or os.path.join(REPO, "out", "p3", "base7.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    if sys.argv[1:] == ["arrow"]:
        export_arrow()
    elif sys.argv[1:] == ["export"]:
        export()
    else:
        look(sys.argv[1:])
