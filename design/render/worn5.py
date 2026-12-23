"""What the lands' creatures bring (Dec 22): the lines between two bodies, and what their tricks put on a body. Drawn as worn3 and worn4
draw, written into the pack with theirs (worn4.export reads this file).

    lines   silk (the Spider's thread), gaze (an Eye's stare, a dotted line), void (its ray), root (what feeds Hedera), tongue
    worn    sword (a blade in a stone chest, five steps: the count is the hits still to go), sword lit (its glow while the giant is
            bent over), door (three planks, one fewer each), spear (it stands in the ground), dish (a roast held over the head), flask and
            blue drop (what a thief has on its back), bump (something moves under the skin), cloud (low green spores round the feet)
    colours the iron's heat in three steps, and the kinds a hide has learnt

python3 worn5.py [names]    the pictures: PROP3_OUT/foes_<table>.png: each on a stand-in of its own creature's box, at the size it has in the
                            fight's picture (72 pixels a block), with what it was before beside it
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import mat3 as M3
import prop3 as P
import sculpt as S
import worn3 as W
import worn4 as F
from blocky import Node, Shape, q_axis, q_mul
from worn3 import BEAST, D, LEAN, LIE, LOOP, PERSON, PX, TAU, plain, scatter, still
from worn4 import Rig

SPORE = ["#1f3a17", "#33591f", "#4f7d2c", "#74a53d", "#a3cc58", "#d0ea8c", "#f4ffd0"]


def box(name, at, size, colour, glow=False, rot=None):
    return Node(name, pivot=at, rot=rot or B.QI, shape=Shape("box", size, painter=plain(colour), **({"shading": "fullbright"} if glow else {})))


def turned(aim):
    """The turn that lays a thing's own +z along this way."""
    a = np.array(aim, float)
    a /= np.linalg.norm(a)
    return q_mul(q_axis("y", math.degrees(math.atan2(a[0], a[2]))), q_axis("x", -math.degrees(math.asin(a[1]))))


# ------------------------------------------------------------------------------------------------ the lines
def silk(body):
    """A stretch of spider's silk: two pale strands wound round one another, a drop of dew on them."""
    r = Rig("Line_Silk")

    def one(node, sc):
        for j in range(3):
            node.add(box("%s_a%d" % (node.name, j), (2.4 * math.cos(2.1 * j), 2.4 * math.sin(2.1 * j), -11 + 11 * j), (4, 4, 13), (246, 248, 255), True, q_axis("y", 9 if j % 2 else -9)))
            node.add(box("%s_b%d" % (node.name, j), (-2.6 * math.cos(2.1 * j), -2.6 * math.sin(2.1 * j), -11 + 11 * j), (3, 3, 13), (196, 206, 224), True, q_axis("y", -12 if j % 2 else 12)))
        node.add(box(node.name + "_d", (0, -5, 4), (7, 8, 7), (255, 255, 255), True))
    r.blocks(one, still(0, 0, 0), size=lambda t: 0.94 + 0.06 * math.sin(TAU * t), pop=1.6)
    return r


def gaze(body):
    """A dash of an Eye's stare: violet, with a pale heart."""
    r = Rig("Line_Gaze")

    def one(node, sc):
        node.add(box(node.name + "_a", (0, 0, 0), (7, 7, 15), (150, 62, 226), True))
        node.add(box(node.name + "_b", (0, 0, 0), (4, 4, 19), (244, 214, 255), True))
    r.blocks(one, still(0, 0, 0), size=lambda t: 0.85 + 0.15 * math.sin(TAU * 2 * t), pop=1.8)
    return r


def void(body):
    """A stretch of a beam of the Void: a white heart, violet bars that turn about it."""
    r = Rig("Line_Void")

    def heart(node, sc):
        node.add(box(node.name + "_a", (0, 0, 0), (10, 10, 38), (252, 238, 255), True))

    def bars(node, sc):
        for j in range(4):
            a = TAU * j / 4
            node.add(box("%s_%d" % (node.name, j), (10 * math.cos(a), 10 * math.sin(a), 0), (6, 6, 38), (142, 48, 224) if j % 2 else (196, 104, 250), True))
    r.blocks(heart, still(0, 0, 0), size=lambda t: 0.92 + 0.08 * math.sin(TAU * 6 * t), pop=1.6)
    r.blocks(bars, still(0, 0, 0), turn=lambda t: q_axis("z", 360 * 2 * t), pop=1.6, step=6)
    return r


def root(body):
    """A stretch of living root, two strands twisted, a leaf on it and a green light that runs along it."""
    r = Rig("Line_Root")

    def one(node, sc):
        for j in range(4):
            a = 1.45 * j
            node.add(box("%s_a%d" % (node.name, j), (4.5 * math.cos(a), 4.5 * math.sin(a), -14 + 9.5 * j), (9, 9, 12), (108, 82, 48) if j % 2 else (86, 62, 36), rot=q_axis("z", 22 * j)))
            node.add(box("%s_b%d" % (node.name, j), (-4.5 * math.cos(a), -4.5 * math.sin(a), -14 + 9.5 * j), (7, 7, 12), (92, 138, 52) if j % 2 else (70, 110, 42), rot=q_axis("z", -18 * j)))
        node.add(box(node.name + "_l", (6, 11, 2), (3, 11, 13), (146, 204, 78), rot=q_axis("x", -28)))
        node.add(box(node.name + "_m", (-8, 7, -9), (3, 9, 10), (120, 180, 64), rot=q_axis("x", 24)))
    r.blocks(one, still(0, 0, 0), pop=1.5, step=LOOP)
    r.blocks(lambda node, sc: node.add(box(node.name + "_g", (0, 0, 0), (13, 13, 8), (206, 255, 130), True)), lambda t: (0, 0, -18 + 36 * ((2 * t) % 1.0)), size=lambda t: 0.7 + 0.3 * math.sin(TAU * 4 * t), pop=1.5)
    return r


def tongue(body):
    """A stretch of a great wet tongue: rose above, dark below, a wet light along its back."""
    r = Rig("Line_Tongue")

    def one(node, sc):
        node.add(box(node.name + "_a", (0, 0, 0), (20, 9, 36), (226, 92, 108)))
        node.add(box(node.name + "_b", (0, -5, 0), (15, 5, 36), (156, 42, 70)))
        node.add(box(node.name + "_c", (-4, 5, -4), (4, 2, 22), (255, 190, 190), True))
        node.add(box(node.name + "_d", (5, 5, 8), (3, 2, 9), (255, 214, 208), True))
    r.blocks(one, still(0, 0, 0), turn=lambda t: q_axis("z", 7 * math.sin(TAU * 2 * t)), pop=1.4)
    return r


# ------------------------------------------------------------------------------------------------ what a body wears
SWORD = (-0.72, 0.34, 0.60)                     # the way it sticks out: at the band, up, and toward the eye
OUT = {5: 4, 4: 16, 3: 29, 2: 43, 1: 58}        # hits still to go: how much of the blade is out of the stone


def sword(body):
    """A sword in its chest, in to the hilt; each notch draws it further out, five of them and it is free."""
    r = Rig("Sword", steps=5)
    r.first = 5
    turn = turned(SWORD)
    for left, out in OUT.items():
        def one(node, sc, out=out):
            rod = Node(node.name + "_s", rot=q_mul(turn, q_axis("z", 58)))      # its flat toward the eye
            node.add(rod)
            z = out - 6
            rod.add(box(node.name + "_b", (0, 0, z / 2 - 6), (22, 5, out + 14), (222, 230, 244)))
            rod.add(box(node.name + "_f", (0, 0, z / 2 - 6), (6, 7, out + 14), (128, 142, 172)))
            rod.add(box(node.name + "_g", (0, 0, z + 9), (46, 11, 9), (232, 178, 74)))
            for s in (-1, 1):
                rod.add(box("%s_e%d" % (node.name, s), (s * 23, 0, z + 5), (9, 13, 14), (252, 214, 118)))
            rod.add(box(node.name + "_h", (0, 0, z + 25), (9, 9, 24), (122, 60, 44)))
            rod.add(box(node.name + "_i", (0, 0, z + 20), (11, 11, 4), (232, 178, 74)))
            rod.add(box(node.name + "_p", (0, 0, z + 41), (15, 15, 11), (252, 214, 118)))
        p = r.blocks(one, still(0, 0, -6), pop=1.0, step=LOOP, late=0.0)
        p.only = left
        # stone broken round the wound, wider the further it is out
        q = r.flat(W.star(["#07060a", "#0b0a10", "#121018", "#1b1824", "#272332", "#373146", "#4a425c"], 8 + 2 * (5 - left), 7, 0.5), still(0, 0, -9), k=2.0, pop=1.2, step=LOOP)
        q.only = left
    return r


def sword_lit(body):
    """The sword in its chest is in reach: it burns with light, and rays go out from it."""
    r = Rig("Sword_Lit")
    a = np.array(SWORD) / np.linalg.norm(SWORD)
    at = a * 40
    r.flat(F.rays(D.LIGHT, 21, 10, 4), still(*(at + np.array([0, 0, -14]))), k=2.5, turn=lambda t: q_mul(LEAN, q_axis("z", 360 * t)), size=lambda t: 0.9 + 0.1 * math.sin(TAU * 2 * t), pop=1.8)
    r.flat(W.flare(D.LIGHT, 13), still(*(a * 26 + np.array([0, 0, 10]))), k=2.0, size=lambda t: 0.75 + 0.25 * math.sin(TAU * 2 * t), late=0.1)
    for i in range(5):
        s = D.rnd(i, 311)
        r.flat(W.spark(D.LIGHT, 5, 3), lambda t, s=s, i=i: tuple(at + np.array([46 * math.cos(TAU * (s + 0.2 * i)), -20 + 74 * ((t + s) % 1.0), 12 + 10 * math.sin(TAU * (s + t))])), k=2.0,
               size=lambda t, s=s: max(0.02, math.sin(math.pi * ((t + s) % 1.0))), late=0.2, step=5)
    return r


OAK = [(150, 104, 58), (128, 86, 46), (166, 118, 68)]


def door(body):
    """A door off its hinges, held before the body: three planks and two bars of iron; each hit takes a plank."""
    r = Rig("Door", steps=3)
    r.first = 3
    turn = q_axis("y", -52)                         # it stands before the body, and its face is turned a little to the eye
    c, s = math.cos(math.radians(-52)), math.sin(math.radians(-52))
    at = np.array([-46.0, 0, 15.0])
    for i, z in enumerate((0, -25, 25)):            # the middle one goes last
        def plank(node, sc, i=i):
            q = Node(node.name + "_s", rot=turn)
            node.add(q)
            high = (104, 96, 100)[i]
            q.add(box(node.name + "_a", (0, high / 2 + 4, 0), (24, high, 9), OAK[i]))
            q.add(box(node.name + "_t", (0, high + 1, 0), (18, 6, 7), tuple(int(v * 0.8) for v in OAK[i])))
            for y in (26, 78):
                q.add(box("%s_b%d" % (node.name, y), (0, y, 5), (24, 10, 4), (92, 96, 112)))
                q.add(box("%s_n%d" % (node.name, y), (0, y, 7.5), (6, 6, 3), (188, 194, 210)))
            for j, (x, y, h) in enumerate(((-5, 50, 26), (4, 62, 20), (-1, 14, 14))):                  # the grain
                q.add(box("%s_g%d" % (node.name, j), (x, y, 4.8), (2, h, 1), tuple(int(v * 0.66) for v in OAK[i])))
        x = at + np.array([c * z, 0, -s * z])
        p = r.blocks(plank, still(*x), pop=1.1, comes=(0, 60, 0), goes=(-50, -30, 0), step=LOOP, late=0.06 * i)
        p.least = i + 1
    ring = r.blocks(lambda node, sc: node.add(box(node.name + "_r", (0, 0, 0), (9, 12, 4), (240, 200, 96), rot=turn)), still(at[0] - 8 * s * -1, 54, at[2] + 8 * c), pop=1.4, step=LOOP, late=0.2)
    ring.least = 1
    return r


def spear(body):
    """Its spear stands in the ground before it, where it can be picked up again."""
    r = Rig("Spear")

    def one(node, sc):
        q = Node(node.name + "_s", rot=q_mul(q_axis("z", 15), q_axis("x", 10)))
        node.add(q)
        q.add(box(node.name + "_a", (0, 62, 0), (7, 116, 7), (158, 112, 64)))
        for y in (34, 40, 46):
            q.add(box("%s_w%d" % (node.name, y), (0, y, 0), (10, 4, 10), (196, 62, 52)))
        q.add(box(node.name + "_t", (0, 8, 0), (13, 20, 5), (182, 192, 208)))
        q.add(box(node.name + "_v", (9, 104, 0), (14, 22, 2), (236, 226, 204)))
        q.add(box(node.name + "_x", (-9, 100, 0), (12, 18, 2), (214, 72, 58)))
    r.blocks(one, still(-38, 0, 30), pop=1.0, comes=(10, 130, 10), goes=(0, 60, 0), step=LOOP)
    r.flat(W.ground_ring(D.DUST, 13, 3.0, 5, 3, 0.2, 9), still(-38, 1.0, 30), k=1.8, rest=LIE, both=True, late=0.35, pop=1.6, step=LOOP)
    return r


def dish(body):
    """A roast on a dish, held high over its head, steam rising from it."""
    r = Rig("Dish")

    def one(node, sc):
        node.add(box(node.name + "_p", (0, 0, 0), (60, 5, 46), (206, 212, 226)))
        node.add(box(node.name + "_q", (0, 3, 0), (50, 3, 36), (150, 158, 178)))
        node.add(box(node.name + "_m", (-2, 15, 0), (30, 22, 24), (176, 92, 42)))
        node.add(box(node.name + "_n", (-2, 27, 0), (22, 6, 18), (226, 142, 70)))
        node.add(box(node.name + "_o", (18, 17, 0), (12, 9, 9), (240, 226, 198)))
        node.add(box(node.name + "_k", (25, 17, 0), (6, 15, 13), (250, 240, 218)))
        for j, (x, z, col) in enumerate(((-21, 12, (120, 184, 66)), (-19, -12, (96, 158, 52)), (13, 15, (220, 60, 48)), (-10, 17, (120, 184, 66)))):
            node.add(box("%s_v%d" % (node.name, j), (x, 7, z), (9, 7, 9), col))
    r.blocks(one, lambda t: (0, 46 + 2 * math.sin(TAU * 2 * t), 6), turn=lambda t: q_mul(q_axis("y", -24), q_axis("z", 3 * math.sin(TAU * 2 * t))), pop=1.4, comes=(0, 40, 0))
    for i in range(3):
        s = i / 3
        r.flat(F.cloud(210 + i, 13, 9, ["#8f8a86", "#a8a39e", "#c2beb8", "#d9d5d0", "#eae7e3", "#f6f4f1", "#ffffff"]), lambda t, s=s, i=i: (-12 + 11 * i + 4 * math.sin(TAU * (t + s)), 78 + 32 * ((2 * t + s) % 1.0), 8), k=1.7,
               size=lambda t, s=s: max(0.02, math.sin(math.pi * ((2 * t + s) % 1.0))), late=0.3, step=5)
    return r


def flask(body):
    """Your potion, tied to its back."""
    r = Rig("Flask")

    def one(node, sc):
        node.add(box(node.name + "_a", (0, 0, 0), (25, 23, 25), (226, 50, 62), True))
        node.add(box(node.name + "_b", (0, 13, 0), (17, 5, 17), (255, 134, 126), True))
        node.add(box(node.name + "_c", (0, 20, 0), (9, 12, 9), (226, 232, 246)))
        node.add(box(node.name + "_d", (0, 28, 0), (12, 7, 12), (150, 104, 62)))
        node.add(box(node.name + "_e", (-7, 5, 13), (5, 9, 1.5), (255, 226, 220), True))
        node.add(box(node.name + "_f", (0, -3, 0), (28, 4, 28), (104, 72, 44)))
    r.blocks(one, lambda t: (25 + 1.5 * math.sin(TAU * 2 * t), 72, 16), turn=lambda t: q_axis("z", -16 + 7 * math.sin(TAU * 2 * t)), pop=1.5, comes=(-60, 30, 0))
    return r


def blue_drop(body):
    """Your mana, in a drop of light that hangs at its back."""
    r = Rig("Blue_Drop")
    blue = [(40, 104, 214), (92, 170, 255), (206, 236, 255)]

    def one(node, sc):
        for y, w, c in ((-7, 21, 0), (3, 23, 1), (13, 15, 1), (21, 8, 2)):
            node.add(box("%s_%d" % (node.name, y), (0, y, 0), (w, 11, w), blue[c], True))
        node.add(box(node.name + "_g", (-5, 2, 11.5), (5, 9, 1.5), (240, 250, 255), True))
    r.blocks(one, lambda t: (26, 74 + 3 * math.sin(TAU * t), 16), turn=lambda t: q_axis("y", 360 * t), pop=1.5, comes=(-60, 30, 0))
    r.flat(W.flare(D.ARC if hasattr(D, "ARC") else D.STORM, 8), lambda t: (18, 86, 30), k=1.8, size=lambda t: max(0.02, math.sin(TAU * 2 * t)), late=0.2)
    return r


def bump(body):
    """Something moves under the skin of its back, and two small lights look out."""
    r = Rig("Bump")
    way = lambda t: (17 + 5 * math.sin(TAU * t), 74 + 13 * math.sin(TAU * t + 1.2), 17 + 7 * math.cos(TAU * t))

    def lump(node, sc):
        node.add(box(node.name + "_a", (0, 0, 0), (32, 28, 26), (104, 52, 142)))
        node.add(box(node.name + "_b", (0, 2, 2), (24, 35, 24), (134, 70, 176)))
        for x in (-7, 6):
            node.add(box("%s_e%d" % (node.name, x), (x, 5, 14.5), (6, 7, 2), (244, 196, 255), True))
    r.blocks(lump, way, size=lambda t: 0.88 + 0.12 * math.sin(TAU * 3 * t), turn=lambda t: q_axis("z", 12 * math.sin(TAU * t)), pop=1.4)
    return r


def spore_cloud(body):
    """Green spores lie low round the feet and drift; where one stands beside another they are one cloud."""
    r = Rig("Cloud")
    for i in range(7):
        s, way = i / 7, 1 if i % 2 else -1
        far = (0.72 + 0.34 * D.rnd(i, 321)) * PX
        r.flat(F.cloud(330 + i % 4, 34, 15, SPORE), lambda t, s=s, way=way, far=far, i=i: (far * math.cos(TAU * (way * t + s)), 13 + 8 * (i % 3) + 3 * math.sin(TAU * (t + s)), 0.8 * far * math.sin(TAU * (way * t + s)) + 8), k=2.2,
               late=0.05 * i, pop=1.2, size=lambda t, i=i: 0.9 + 0.1 * math.sin(TAU * (t + i / 4)))
    for i in range(6):
        s = D.rnd(i, 322)
        a = TAU * D.rnd(i, 323)
        r.flat(W.spark(SPORE, 6, 3), lambda t, s=s, a=a: (46 * math.cos(a) + 5 * math.sin(TAU * (t + s)), 8 + 62 * ((t + s) % 1.0), 34 * math.sin(a) + 14), k=2.0, size=lambda t, s=s: max(0.02, math.sin(math.pi * ((t + s) % 1.0))), late=0.3, step=5)
    return r


LINES = {"silk": silk, "gaze": gaze, "void": void, "root": root, "tongue": tongue}
WORN = {
    "sword": (sword, "body", False), "sword lit": (sword_lit, "body", False), "door": (door, "feet", False), "spear": (spear, "feet", False), "dish": (dish, "head", False),
    "flask": (flask, "feet", False), "blue drop": (blue_drop, "feet", False), "bump": (bump, "feet", False), "cloud": (spore_cloud, "feet", False),
}
# the iron's heat, and what a hide has learnt: top and bottom of the body (see worn4.COLOURS)
COLOURS = {"Heat1": ("#9c2c12", "#4a0f08"), "Heat2": ("#d8661c", "#8a2a0c"), "Heat3": ("#ffcf7a", "#e0721e"), "Cold": ("#23262e", "#14161c"),
           "Ice": ("#3f86c0", "#1f4a78"), "Storm": ("#6d5cd0", "#2e2670"), "Steel": ("#8f96a6", "#535a6c"), "Arrow": ("#5f7a3a", "#33461e"), "Spell": ("#8a3cc0", "#3c1658")}


# ------------------------------------------------------------------------------------------------ the look, before the game
ON_WHOM = {"sword": "Void Guardian", "sword lit": "Void Guardian", "door": "Goblin Guardian", "spear": "Trork Sentry", "dish": "Goblin Food Bearer", "flask": "Goblin Thief", "blue drop": "Goblin Thief",
           "bump": "Voidtaken Goblin", "cloud": "hero"}
A_BLOCK = 72                                    # pixels a block has in the fight's picture of 1920 by 1080, about


def picture(path, words):
    clips = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "clips.json")))
    ground, g_atlas = P.lawn()
    rows = []
    for word in words:
        name = ON_WHOM[word]
        u = clips["player"] if name == "hero" else clips["units"][name]
        k = 1.0 if name == "hero" else u.get("scale") or 1.0
        rows.append((word, name, [v * k for v in u["box"]] if name != "hero" else u["box"]))
    w, h = 300, 400
    board = Image.new("RGB", (w * 5 + 10, (h + 4) * len(rows)), (16, 18, 24))
    for i, (word, name, b) in enumerate(rows):
        rig = WORN[word][0](PERSON)
        model, atlas, clip, n = rig.build()
        save, W.WORN = W.WORN, dict(W.WORN, **WORN)
        at, big = W.anchor(word, b, name)
        W.WORN = save
        turn = 0.0
        if at is None:
            scale, at, turn = P.hit_place(b, P.EYE)
            at, big = (at[0], at[1] + P.CHEST / PX * scale, at[2]), scale
        figure, f_atlas = P.stand_in(b, b[3] > b[0] + b[1])
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        steps = rig.steps
        shown = [("On", 14)] + ([("Loop%d" % k, 30) for k in range(steps, 0, -1)][:4] if steps else [("Loop", 10), ("Loop", 45), ("Loop", 90), ("Off", 8)])
        for j, (key, frame) in enumerate(shown):
            faces = []
            for f in B.flatten(model, pose=B.sample_anim(clip[key], frame), texture_id=0):
                f["verts"] = (np.asarray(f["verts"], np.float64) * big) @ rot.T + np.array(at) * PX
                f["normal"] = rot @ f["normal"]
                faces.append(f)
            faces += B.flatten(ground, texture_id=1) + B.flatten(figure, texture_id=2)
            look = (0, min(1.7, 0.5 * b[3]) * PX if b[3] < 3.4 else 0.55 * b[3] * PX, 0)
            e = np.array(P.EYE) * PX
            px = A_BLOCK if b[3] < 3.4 else A_BLOCK * 0.9
            fov = 2 * math.degrees(math.atan(h / px * PX / 2 / float(np.linalg.norm(e - np.array(look)))))
            img = B.render(faces, [atlas, g_atlas, f_atlas], tuple(e), look, size=(w, h), fov=fov, ssaa=2, flat_light=0.97, bloom=0.22, bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))
            board.paste(img.convert("RGB"), (j * w, i * (h + 4)))
            P.label(board, (j * w + 6, i * (h + 4) + 5), ("%s on %s, " % (word, name) if j == 0 else "") + key)
        print("%-10s %d nodes, texture %s, %d KB of clips" % (word, n, atlas.shape[1::-1], sum(len(json.dumps(c_, separators=(",", ":"))) for c_ in clip.values()) // 1024), flush=True)
    board.save(path)
    print(path, board.size)


def lines_picture(path, words):
    """Each line between a creature's stand-in and a hero, laid as stage/Extras.Rope lays it."""
    clips = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "clips.json")))
    forms = json.load(open(os.path.join(P.REPO, "src", "main", "resources", "rpg", "forms.json")))["links"]
    from_ = {"silk": "Spider", "gaze": "Void Eye", "void": "Void Eye", "root": "Root Spirit", "tongue": "Magma Toad"}
    ground, g_atlas = P.lawn()
    w, h = 760, 330
    board = Image.new("RGB", (w, (h + 4) * len(words)), (16, 18, 24))
    for i, word in enumerate(words):
        look_ = forms[word]
        u = clips["units"][from_[word]]
        b = [v * (u.get("scale") or 1.0) for v in u["box"]]
        hero = clips["player"]["box"]
        model, atlas, clip, n = LINES[word](PERSON).build()
        foe_at, hero_at = np.array([4.3, 0, 0.0]), np.array([-4.3, 0, 0.4])
        a, z = foe_at + [0, (u.get("lift") or 0) + 0.55 * b[3], 0], hero_at + [0, 1.05, 0]
        d = z - a
        far = float(np.linalg.norm(d))
        many = max(2, min(20, int(round(far / look_["gap"]))))
        yaw, pitch = math.atan2(d[0], d[2]), -math.asin(d[1] / far)
        R = B.q_to_mat(q_mul(q_axis("y", math.degrees(yaw)), q_axis("x", math.degrees(pitch))))
        faces = []
        for k in range(many):
            p = (k + 0.5) / many
            at = a + d * p - np.array([0, look_.get("sag", 0) * 4 * p * (1 - p), 0])
            for f in B.flatten(model, pose=B.sample_anim(clip["Loop"], (11 * k) % 120), texture_id=0):
                f["verts"] = (np.asarray(f["verts"], np.float64) * look_["size"]) @ R.T + at * PX
                f["normal"] = R @ f["normal"]
                faces.append(f)
        atlases = [atlas, g_atlas]
        for box_, where in ((b, foe_at), (hero, hero_at)):
            figure, f_atlas = P.stand_in(box_, box_[3] > box_[0] + box_[1])
            for f in B.flatten(figure, texture_id=len(atlases)):
                f["verts"] = np.asarray(f["verts"], np.float64) + where * PX
                faces.append(f)
            atlases.append(f_atlas)
        faces += B.flatten(ground, texture_id=1)
        e = np.array(P.EYE) * PX
        look = (0, 1.0 * PX, 0)
        fov = 2 * math.degrees(math.atan(h / A_BLOCK * PX / 2 / float(np.linalg.norm(e - np.array(look)))))
        img = B.render(faces, atlases, tuple(e), look, size=(w, h), fov=fov, ssaa=2, flat_light=0.97, bloom=0.22, bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))
        board.paste(img.convert("RGB"), (0, i * (h + 4)))
        P.label(board, (6, i * (h + 4) + 5), "%s: %s to a hero, %d beads" % (word, from_[word], many))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    os.makedirs(P.OUT, exist_ok=True)
    asked = sys.argv[1:]
    words = [x for x in WORN if not asked or x in asked]
    if words:
        picture(P.OUT + "foes_worn.png", words)
    words = [x for x in LINES if not asked or x in asked]
    if words:
        lines_picture(P.OUT + "foes_lines.png", words)
