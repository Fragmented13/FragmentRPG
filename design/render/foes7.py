"""The creatures of the road with bodies, for the cards' pictures (Dec 25, 2026): the busts of creatures5.py (ours, drawn after words) on arms and legs that bend, and its beasts on four.
Nothing of it goes into the pack.

    m = foe("Trork Warrior")        a fast3.Model whose nodes ArmR, ForeR, HandR, ArmL ..., LegR, ShinR, FootR ..., Chest, Head, Jaw can be turned; m.span its foot and its crown, texels
    python3 foes7.py [name ...] [--out x.png]       all of them standing and with their arms up
"""
import hashlib
import math
import os
import pickle
import sys

import numpy as np

import blocky as B
import creatures5 as C
import fast3 as F
from blocky import q_axis, q_mul
from bust3 import folds, mottle, ragged

# who: (skin, cloth, legs, feet, how broad an arm is, what the hands hold)
LOOKS = {
    "Zombie": ("rot", "rag", "umber", "rot", 1.0, None), "Ghoul": ("pale", "pale", "pale", "pale", 0.86, "claws"), "Skeleton Archer": ("bone", "hood", "bone", "bone", 0.72, "bow"),
    "Trork Warrior": ("azure", "hide", "umber", "hide", 1.22, "cleaver"), "Trork Doctor Witch": ("lapis", "wine", "umber", "hide", 1.0, "staff"), "Trork Chieftain": ("ember", "iron", "umber", "iron", 1.36, "cleaver"),
    "Aberrant Brute": ("sick", "sick", "rag", "sick", 1.5, None), "Trork Sentry": ("tide", "hide", "umber", "hide", 1.16, "spear"), "Fen Stalker": ("fen", "fen", "fen", "fin", 1.1, "claws"),
    "Root Spirit": ("root", "root", "root", "root", 1.0, "claws"), "Hedera": ("ivy", "ivy", "leaf2", "leaf2", 1.0, "claws"),
    "Goblin Scrapper": ("olive", "rag", "umber", "olive", 0.92, "knife"), "Goblin Mace": ("teal", "iron", "umber", "iron", 1.2, "mace"), "Goblin Lobber": ("ochre", "rag", "hide", "hide", 0.95, "bomb"),
    "Goblin Guardian": ("olive", "board", "umber", "hide", 1.05, "door"), "Goblin Miner": ("ashen", "coat", "umber", "hide", 0.95, "pick"), "Goblin Thief": ("olive", "shade", "shade", "black", 0.86, "knife"),
    "Goblin Burner": ("soot", "wine", "soot", "iron", 1.0, None), "Goblin Food Bearer": ("fresh", "white", "umber", "hide", 1.0, None), "Firesteel Golem": ("slag", "slag", "slag", "slag", 1.7, None),
    "Feastmaster": ("ochre", "wine", "umber", "gilt", 1.4, None), "Voidtaken Goblin": ("vhide", "rag", "shade", "vhide", 0.95, "claws"), "Void Spectre": ("mist", "shade", "shade", "shade", 0.9, "claws"),
    "Void Necromancer": ("vhide", "wine", "shade", "vhide", 0.95, "staff"), "Void Fiend": ("scarab", "scarab", "scarab", "scarab", 1.3, "claws"), "Void Guardian": ("marble", "shade", "marble", "marble", 1.6, None),
}
FOUR = {"Wolf": ("coal", 1.0), "Bear": ("bear", 1.35), "Mosshorn": ("shag", 1.3), "Voidtaken Bear": ("vhide", 1.4), "Magma Toad": ("basalt", 1.0)}
_KEPT = {}


def held(b, hand, what, sx):
    m, steel = b.mat, lambda bias=0.0: b.mat("steel", 1.5, bias, [mottle(6.0, 0.08, 4)], [C.bevel("steel5", "steel0", 0.5)])
    wood = b.mat("board", 1.35, 0.0, [mottle(5.0, 0.10, 3)])
    iron = lambda bias=0.0: b.mat("iron", 1.6, bias, [mottle(4.0, 0.12, 4)], [C.bevel("iron5", "iron0", 0.55)])
    up = q_axis("x", 84)
    if what == "claws":
        for i in (-1, 0, 1):
            b.add(hand, (i * 3.6, -7, 3), (2.6, 9, 3), m("bone", 1.2, 0.05), offset=(0, -4, 0), rot=q_axis("x", -18), p=2.6, cast=False)
    elif what == "knife":
        s = b.add(hand, (0, -4, 4), (4, 12, 4), m("hide", 1.2, 0.0), rot=up, p=3.0, cast=False)
        b.add(s, (0, 6, 0), (3, 26, 8), steel(0.05), offset=(0, 13, 1), p=5.0, cast=False)
        b.add(s, (0, 6, 0), (5, 3, 12), iron(), p=3.0, cast=False)
    elif what == "cleaver":
        s = b.add(hand, (0, -4, 4), (5, 46, 5), wood, offset=(0, 10, 0), rot=up, p=3.0, cast=False)
        b.add(s, (0, 30, 5), (4, 22, 24), iron(0.05), offset=(0, 0, 5), p=4.0, cast=False)
        b.add(s, (0, 30, 5), (2, 24, 5), steel(0.18), offset=(0, 0, 18), p=4.0, cast=False)
    elif what == "mace":
        s = b.add(hand, (0, -4, 4), (5, 44, 5), wood, offset=(0, 10, 0), rot=up, p=3.0, cast=False)
        h = b.add(s, (0, 34, 0), (20, 20, 20), iron(0.05), p=2.6, cast=False)
        for r in (q_axis("x", 0), q_axis("x", 90), q_axis("z", 90), q_axis("x", 180), q_axis("x", -90), q_axis("z", -90)):
            b.add(h, (0, 0, 0), (6, 8, 6), steel(0.12), offset=(0, 13, 0), rot=r, p=2.6, cast=False)
    elif what == "pick":
        s = b.add(hand, (0, -4, 4), (5, 48, 5), wood, offset=(0, 10, 0), rot=up, p=3.0, cast=False)
        for t in (1, -1):
            b.add(s, (0, 32, 0), (5, 6, 20), iron(0.08), offset=(0, 0, 10), rot=q_mul(q_axis("y", 0 if t > 0 else 180), q_axis("x", 14)), p=3.0, cast=False)
    elif what == "spear":
        s = b.add(hand, (0, -4, 4), (4, 96, 4), wood, offset=(0, 14, 0), rot=up, p=3.0, cast=False)
        b.add(s, (0, 62, 0), (4, 20, 10), steel(0.10), offset=(0, 8, 0), p=2.4, cast=False)
        b.add(s, (0, 56, 0), (7, 5, 7), m("quill", 1.2, 0.0), p=2.6, cast=False)
    elif what == "staff":
        s = b.add(hand, (0, -4, 4), (4, 82, 4), wood, offset=(0, 12, 0), rot=up, p=3.0, cast=False)
        b.add(s, (0, 54, 0), (15, 15, 15), m("bone", 1.2, 0.0), p=2.6, cast=False)
        b.add(s, (0, 54, 0), (16, 4, 17), C.M3.painted(C.P, ("hex0", "hex1", "hex2", "hex3"), contrast=1.2), p=2.6, cast=False, glow=True)
    elif what == "bow":
        for a, d in ((-26, -15), (26, 15)):
            b.add(hand, (0, d - 4, 7), (4, 32, 4), wood, rot=q_axis("x", a), p=3.0, cast=False)
        b.add(hand, (0, -4, -1), (1, 58, 1), m("bone", 1.0, 0.1), p=5.0, cast=False)
    elif what == "bomb":
        b.add(hand, (0, -14, 2), (18, 18, 18), iron(-0.05), p=2.4, cast=False)
        b.add(hand, (0, -14, 2), (4, 6, 4), m("bone", 1.1, 0.1), offset=(0, 12, 0), rot=q_axis("z", 24), p=3.0, cast=False)
    elif what == "door":
        b.add(hand, (sx * -8, 0, 4), (6, 62, 40), b.mat("board", 1.4, 0.02, [mottle(4.0, 0.12, 5)], [C.bevel("board5", "board0", 0.4)]), p=5.0, cast=False)
        for y in (-20, 20):
            b.add(hand, (sx * -11.4, y, 4), (2, 5, 42), iron(0.05), p=5.0, cast=False)


def limbs(b, name):
    skin, cloth, legs, feet, bulk, hold = LOOKS[name]
    size = b.chest.shape.size
    wide = size[0]
    hide = lambda key, seed, bias=0.0: b.mat(key, 1.35, bias - 0.08, [folds(5.0, 0.14, seed) if key in ("rag", "hide", "umber", "wine", "hood", "shade", "white", "coat", "black") else mottle(5.0, 0.09, seed)], [C.bevel(key + "5", key + "0", 0.25, 0.30)])
    b.add(b.chest, (0, 1, 0), (wide * 0.84, 17, 19), hide(cloth, 5), offset=(0, -8, 0), p=3.4, name="Belly")
    b.add(b.chest, (0, -13, 0), (wide * 0.90, 6, 21), b.mat("hide", 1.3, 0.0, [mottle(5, 0.1, 3)], [C.bevel("hide5", "hide0", 0.3)]), p=3.4, name="Belt")
    k = bulk
    for sx, s in ((1, "L"), (-1, "R")):                            # (its left is the picture's right when it looks at us)
        a = b.add(b.chest, (sx * (wide / 2 + 3 * k), 14, 0), (11 * k, 21, 13 * k), hide(cloth if cloth not in ("board", "iron") else skin, 7 + sx), offset=(sx * 1.5, -8, 0), rot=q_axis("z", sx * 9), p=2.9, name="Arm" + s)
        f = b.add(a, (sx * 1.5, -17, 0), (11.5 * k, 21, 13.5 * k), hide(skin, 9 + sx, 0.03), offset=(0, -8, 0), rot=q_axis("x", -16), p=2.8, name="Fore" + s)
        if cloth in ("hide", "iron", "rag"):
            b.add(f, (0, -13, 0), (13 * k, 6, 15 * k), b.mat("iron" if cloth != "rag" else "rag", 1.4, 0.0, [mottle(4, 0.1, 2)], [C.bevel("iron5", "iron0", 0.4)]), p=3.0, cast=False)
        h = b.add(f, (0, -18, 0), (12 * k, 11, 13 * k), hide(skin, 11 + sx, 0.06), offset=(0, -4, 1), p=2.6, name="Hand" + s)
        if hold and (hold in ("claws",) or (hold in ("bow", "door")) == (sx > 0)):
            held(b, h, hold, sx)
        t = b.add(b.chest, (sx * wide * 0.23, -14, 0), (13.5 * max(1, k * 0.86), 20, 16 * max(1, k * 0.8)), hide(legs, 13 + sx), offset=(0, -8, 0), rot=q_axis("z", sx * 3), p=3.0, name="Leg" + s)
        c = b.add(t, (0, -17, 0), (13 * max(1, k * 0.86), 19, 15 * max(1, k * 0.8)), hide(legs if name not in ("Zombie",) else "rag", 15 + sx, -0.03), offset=(0, -7, 0), rot=q_axis("x", 6), p=3.0, name="Shin" + s)
        b.add(c, (0, -16, 3), (14.5 * max(1, k * 0.86), 8, 21 * max(1, k * 0.8)), hide(feet, 17 + sx, 0.02), offset=(0, -2, 2), p=2.8, name="Foot" + s)


def beast(b, name):
    key, k = FOUR[name]
    c = b.chest
    wide = c.shape.size[0]
    m = lambda seed, bias=0.0: b.mat(key, 1.4, bias - 0.05, [C.locks(4.0, 0.14, seed, 0.9)] if key not in ("basalt",) else [mottle(5, 0.12, seed)], [C.bevel(key + "4", key + "0", 0.2, 0.3)])
    body = b.add(c, (0, 6, -8), (wide * 0.92 * min(1.2, k), 26 * k, 54 * k), m(3), offset=(0, -2, -22 * k), rot=q_axis("x", -4), p=3.0, name="Barrel")
    b.add(body, (0, 6, -30 * k), (wide * 0.80 * min(1.2, k), 23 * k, 24 * k), m(5), offset=(0, -4, -12 * k), p=2.8, name="Rump")
    if name == "Wolf":
        q = b.add(body, (0, 8, -40 * k), (9, 9, 34), ragged(m(7), depth=5, seed=4), offset=(0, 0, -15), rot=q_axis("x", 34), p=2.6, name="Tail")
        b.add(q, (0, 0, -30), (7, 7, 16), m(8, 0.08), offset=(0, 0, -5), rot=q_axis("x", -20), p=2.6)
    for z, n in ((2, "F"), (-42 * k, "H")):
        for sx, s in ((1, "L"), (-1, "R")):
            t = b.add(c if n == "F" else body, (sx * wide * 0.34 * min(1.15, k), 2 if n == "F" else -4, z), (11 * k, 25 * k, 15 * k), m(9 + sx), offset=(0, -10 * k, 0), rot=q_axis("x", 8 if n == "F" else -10), p=2.8, name="Leg" + n + s)
            u = b.add(t, (0, -21 * k, 0), (9 * k, 21 * k, 11 * k), m(11 + sx, -0.02), offset=(0, -8 * k, 0), rot=q_axis("x", -14 if n == "F" else 18), p=2.8, name="Shin" + n + s)
            b.add(u, (0, -18 * k, 2), (11 * k, 6 * k, 15 * k), m(13 + sx, 0.04), offset=(0, -1, 3), rot=q_axis("x", 6 if n == "F" else -8), p=2.8, name="Foot" + n + s)


def code():
    h = hashlib.sha1()
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ("foes7.py", "creatures5.py", "faces5.py", "sculpt.py", "mat3.py", "bust3.py", "blocky.py"):
        src = open(os.path.join(here, f), "rb").read()
        h.update(src.split(b"\ndef code():")[0] if f == "foes7.py" else src)
    return h.hexdigest()[:12]


def foe(name):
    """A creature as a model that can be posed. Building one takes seconds, so each is kept on disk by the code that makes it."""
    if name in _KEPT:
        return _KEPT[name]
    path = os.path.expanduser("~/.cache/fragment/foe7-%s-%s.pkl" % (name.replace(" ", ""), code()))
    if not os.path.exists(path):
        w = C.CREATURES[name]
        b = w["make"](w)
        for part, called in (("chest", "Chest"), ("head", "Head"), ("jaw", "Jaw")):
            if getattr(b, part, None) is not None:
                getattr(b, part).name = called
        if name in LOOKS:
            limbs(b, name)
        elif name in FOUR:
            beast(b, name)
        b.sc.finalize([b.root])
        atlas, _w, _h = B.pack_atlas([b.root], width=512)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".%d" % os.getpid(), "wb") as f:
            pickle.dump((B.to_json([b.root]), atlas), f)
        os.replace(path + ".%d" % os.getpid(), path)
    model, atlas = pickle.load(open(path, "rb"))                   # (our own file, written above)
    m = F.Model(model, atlas)
    y = m.faces()[0][..., 1]
    m.span = (float(y.min()), float(y.max()))
    _KEPT[name] = m
    return m


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    a = sys.argv[1:]
    out = "/tmp/foes7.png"
    if "--out" in a:
        k = a.index("--out")
        out = a[k + 1]
        del a[k:k + 2]
    names = a or list(C.CREATURES)
    ims = []
    for n in names:
        m = foe(n)
        for up in (False, True):
            p = {} if not up else {"ArmR": ((0, 0, 0), q_mul(q_axis("x", -150), q_axis("z", -10)), {}), "ForeR": ((0, 0, 0), q_axis("x", -30), {}), "ArmL": ((0, 0, 0), q_mul(q_axis("x", -70), q_axis("z", 30)), {}), "ForeL": ((0, 0, 0), q_axis("x", -50), {}),
                                    "LegL": ((0, 0, 0), q_axis("x", -30), {}), "LegR": ((0, 0, 0), q_axis("x", 24), {}), "LegFL": ((0, 0, 0), q_axis("x", -40), {}), "LegHR": ((0, 0, 0), q_axis("x", 30), {})}
            p = {k: v for k, v in p.items() if k in m.index}
            s = F.Scene()
            s.add(m, p, F.turned(32))
            lo, hi = m.span
            im = Image.fromarray(s.picture((0, 1.0, 5.4), (0, (lo + hi) / 128, 0), 30, (250, 290), day=dict(F.DAY, top=(62, 74, 88), low=(48, 56, 66)), shadows=False, bloom=0.3))
            ImageDraw.Draw(im).text((4, 4), n if not up else "", fill=(255, 255, 255))
            ims.append(im)
    W = 8
    H = (len(ims) + W - 1) // W
    b = Image.new("RGB", (W * 252, H * 292))
    for i, im in enumerate(ims):
        b.paste(im, (i % W * 252, i // W * 292))
    b.save(out)
    print(out, b.size)
