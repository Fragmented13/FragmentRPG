"""Pieces of our own that the band's people wear, in the game's format (Dec 21, 2026).

A worn piece is a .blockymodel whose root carries a node name of the player's body and is marked as a piece: the client
hangs it from that node (Head, Chest) and it follows every clip. A cloth piece names its joints as the game's capes do
(Cape1, Cape2, Cape3), because 543 of the game's clips move those.

Four are here:
  StarHat      the Mage's: the class's own mark (bust3.hat), worn. A brim cut in steps, a cone that crooks over, a gold
               band with a star, a moon and a patch sewn on.
  Quiver       the Ranger's: leather, a brass lip and five arrows in cream and red at the right shoulder. From the
               fight's camera a bow at rest is seen from its end; the arrows say what she is.
  ShieldCape   the Tank's: blue cloth with a gold hem and the two gold chevrons of the class's shield.
  RedCape      the Warrior's: red cloth, torn at the foot, three black claw strokes across it.
The two capes are paint alone: they are worn on the game's own long cape (Items/Back/Cape_Long.blockymodel, named, not
copied), whose faces take their texels from the places CAPE_UV gives.

  python3 gear3.py                  a sheet to look at: out/p3/gear3.png
  python3 gear3.py export <folder>  the files (assets/Common/NPC/FragmentRPG/Heroes is where the plugin keeps them)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

import blocky as B
import bust3
import mat3 as M3
import sculpt as S
from blocky import Node, Shape, q_axis, q_mul

P = S.pal(
    # leather, from violet-brown shadow to a warm rubbed edge
    a0="1e0f16", a1="3a1d1c", a2="613420", a3="8a5228", a4="b67c3e", a5="dcae68",
    # brass
    b0="42240e", b1="7e4e14", b2="c48826", b3="ecbe48", b4="ffe794",
    # an arrow's shaft and its feathers
    s0="3a2418", s1="6e4a2a", s2="a87c46", s3="d8b47a",
    v0="5a4a5e", v1="a4988e", v2="ddd2bc", v3="fbf4e2", r0="4c0c18", r1="8e1a22", r2="cc3428", r3="ee6440",
    # the Tank's blue, the Warrior's red (each from a violet shadow to a lit fold)
    t0="0c1236", t1="142668", t2="1e459e", t3="3069cc", t4="5c96ea", t5="a4ccfa",
    w0="25060f", w1="500e18", w2="8a1a1e", w3="bc2c26", w4="e0523a", w5="f6936a",
    ink="190a14",
)
LEATHER = ("a0", "a1", "a2", "a3", "a4", "a5")
BRASS = ("b0", "b1", "b2", "b3", "b4")
SHAFT = ("s0", "s1", "s2", "s3")


# ---------------------------------------------------------------------------------------------- the star hat

def star_hat():
    """bust3's hat with its root as a piece of the head. The head's box is 28 tall about its own middle; the brim sits
    a third of the way down from its top, as a hat that is worn and not set on."""
    root = bust3.hat()
    root.name = "Head"
    brim = root.children[0]
    brim.pivot = (0, 9.5, 0)
    return root


# ---------------------------------------------------------------------------------------------- the quiver

def feather(ctx_face, w, h, seed):
    """An arrow's vane: cream with two red bars, a dark quill down its middle, its edge cut in steps."""
    img = np.zeros((h, w, 4), np.uint8)
    mid = (w - 1) / 2
    for y in range(h):
        for x in range(w):
            d = abs(x - mid)
            reach = mid + 0.5 if 2 <= y <= h - 4 else mid - 1 if y in (1, h - 3) else mid - 2
            if d > reach:
                continue
            t = 0.62 + 0.30 * (1 - y / h) - 0.10 * (x > mid)
            key = ("v0", "v1", "v2", "v3")
            if (y - 3 + seed) % 6 in (0, 1):
                key = ("r0", "r1", "r2", "r3")
            c = S.ramp([(i / 3, P[k]) for i, k in enumerate(key)], np.array(t))
            if d < 0.6:
                c = P["v0"] * 0.8
            elif (x + 2 * y) % 5 == 0:                    # the barbs
                c = c * 0.86
            img[y, x, :3] = np.clip(c, 0, 255)
            img[y, x, 3] = 255
    return img


def quiver():
    """Leather on the back, slung so that its mouth is at the right shoulder, with five arrows in it."""
    sc = S.Sculpt(light=(-0.45, 0.85, 0.40), ambient=0.56, diffuse=0.50, noise_seed=5, noise_amp=0.0, spot=0.10, ao=0.34, ao_range=2.4)

    def seam(ctx, rgb):
        """A stitched seam down the faces the eye meets, and a rubbed edge."""
        if ctx.face in ("back", "left", "right") and ctx.w >= 8 and ctx.h > 12:
            s = bust3.shade_of(ctx)
            x = ctx.w // 2
            rgb[:, x] = P["a0"] * s[:, x]
            for y in range(1, ctx.h - 1, 3):
                rgb[y, x - 1] = P["a5"] * s[y, x - 1]
                rgb[y, x + 1] = P["a5"] * s[y, x + 1]
            rgb[:, 0] = rgb[:, 0] * 0.7 + P["a4"] * 0.3 * s[:, 0]
            rgb[:, -1] = rgb[:, -1] * 0.7 + P["a4"] * 0.3 * s[:, -1]
        return rgb

    leather = M3.painted(P, LEATHER, contrast=1.45, bias=-0.04, values=[bust3.mottle(5.0, 0.08, 3), bust3.grain(1.6, 0.06, 4)], decorate=[seam])
    brass = M3.painted(P, BRASS, contrast=1.5, bias=0.02)
    strap = M3.painted(P, LEATHER, contrast=1.3, bias=-0.12, values=[bust3.grain(1.4, 0.10, 8)])

    def piece(parent, name, pivot, size, material, offset=(0, 0, 0), rot=B.QI, p=4.0):
        n = sc.rounded(parent, name, pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=material)
        n.shape.shading = "flat"
        return n

    root = Node("Chest")
    slung = q_axis("z", 26)
    piece(root, "Strap", (0, 0, 0), (6, 50, 26), strap, rot=slung, p=8.0)
    body = piece(root, "Pouch", (-3, 1, -20), (13, 32, 11), leather, rot=q_mul(slung, q_axis("x", -5)), p=5.0)
    piece(body, "Foot", (0, -16, 0), (11, 4, 9), leather, offset=(0, -1, 0))
    piece(body, "Lip", (0, 15, 0), (16, 5, 14), brass, p=5.0)
    piece(body, "Band", (0, -6, 0), (15, 3, 13), brass, p=6.0)
    # five arrows: where each leaves the mouth, how far it stands out, how it leans
    for i, (x, z, up, lean, tip) in enumerate(((-4.5, 1.5, 15, 9, 0), (-0.5, -2.5, 19, 3, -5), (3.5, 1.0, 14, -5, 4), (1.0, 3.0, 17, -1, 7), (-3.0, -1.0, 12, 14, -8))):
        shaft = Node("Arrow%d" % (i + 1), pivot=(x, 17, z), rot=q_mul(q_axis("z", lean), q_axis("x", tip)),
                     shape=Shape("box", (2, up, 2), offset=(0, up / 2, 0), shading="flat"))
        shaft.shape.painter = shaft_paint
        body.add(shaft)
        for k, turn in enumerate((0, 90)):
            vane = Node("Vane%d%s" % (i + 1, "ab"[k]), pivot=(0, up - 1, 0), rot=q_axis("y", 45 + turn),
                        shape=Shape("quad", (9, 13), offset=(0, 0, 0), shading="flat", double_sided=True))
            vane.shape.painter = lambda face, w, h, seed=i: feather(face, w, h, seed)
            shaft.add(vane)
    sc.finalize([root])
    return root


def shaft_paint(face, w, h):
    img = np.zeros((h, w, 4), np.uint8)
    t = {"front": 0.62, "back": 0.45, "left": 0.55, "right": 0.7, "top": 0.95, "bottom": 0.2}[face]
    c = S.ramp([(i / 3, P[k]) for i, k in enumerate(SHAFT)], np.full((h, w), t, np.float32))
    img[..., :3] = np.clip(c, 0, 255)
    img[..., 3] = 255
    return img


# ---------------------------------------------------------------------------------------------- the capes

# where the game's long cape takes its texels from (read in its .blockymodel, 0.8.3): x, y, width, height on a square of
# 96; the three lengths of the cloth hang one under another, so the whole back is one picture, 4..40 by 10..95
CAPE_SIDE = 96
CAPE_UV = {"collar front": (37, 0, 35, 6), "collar back": (2, 0, 35, 6), "cloth 1": (4, 10, 36, 35), "cloth 2": (0, 45, 43, 26), "cloth 3": (0, 71, 44, 24),
           "yoke": (40, 10, 30, 11), "collar foot": (43, 21, 35, 7), "collar top": (43, 39, 35, 7)}


def cape(ramp, trim, sign, torn, seed):
    """A cape's paint. ramp: its cloth's colours, dark to light; trim: its hem's; sign(x, y): a colour ramp and a value
    for a texel of the class's sign, or None; torn: how deep the foot is cut, in texels."""
    rng = np.random.default_rng(seed)
    stops = [(i / (len(ramp) - 1), P[k]) for i, k in enumerate(ramp)]
    edge = [(i / (len(trim) - 1), P[k]) for i, k in enumerate(trim)]
    img = np.zeros((CAPE_SIDE, CAPE_SIDE, 4), np.uint8)
    folds = [(rng.uniform(3, 41), rng.uniform(-0.06, 0.06), rng.uniform(1.8, 3.4), rng.uniform(0.6, 1.0)) for _ in range(9)]
    deep = [(rng.uniform(4, 40), rng.uniform(-0.05, 0.05), rng.uniform(1.4, 2.6), rng.uniform(0.6, 1.0)) for _ in range(8)]
    # the cloth's outline: its shoulders are narrower than its foot, and the foot is cut into tongues
    cut = np.interp(np.arange(CAPE_SIDE), np.linspace(0, 44, 12), rng.uniform(0, torn, 12))

    def inside(x, y):
        spread = 4 + max(0, 4 - (y - 10) / 14)
        return 10 <= y < 95 and spread <= x <= 44 - spread + 2 and y < 94 - cut[x]

    for y in range(10, 95):
        down = (y - 10) / 85
        for x in range(0, 45):
            if not inside(x, y):
                continue
            v = 0.40 + 0.10 * math.sin(down * math.pi)
            for fx, slope, wide, amt in folds:
                v += 0.26 * amt * math.exp(-((x - fx - slope * (y - 50)) / wide) ** 2) * (0.35 + 0.65 * down)
            for fx, slope, wide, amt in deep:
                v -= 0.26 * amt * math.exp(-((x - fx - slope * (y - 50)) / wide) ** 2) * (0.35 + 0.65 * down)
            v -= 0.22 * max(0, 1 - (y - 10) / 9)                    # the collar's shadow
            v = min(0.97, max(0.03, v))
            c = S.ramp(stops, np.array(v))
            s = sign(x, y)
            if s is not None:
                keys, lit = s
                c = S.ramp([(i / (len(keys) - 1), P[k]) for i, k in enumerate(keys)], np.array(min(1, max(0, lit + 0.55 * (v - 0.45)))))
            rim = not all(inside(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, 1)))
            near = not all(inside(x + dx, y + dy) for dx, dy in ((-2, 0), (2, 0), (0, 2), (-3, 0), (3, 0), (0, 3)))
            if near and y > 14:
                c = S.ramp(edge, np.array(0.25 if rim else 0.62 + 0.3 * math.sin(y / 5 + x / 7)))
            img[y, x, :3] = np.clip(c, 0, 255)
            img[y, x, 3] = 255
    for name in ("collar front", "collar back", "yoke", "collar foot", "collar top"):
        x0, y0, w, h = CAPE_UV[name]
        for y in range(h):
            for x in range(w):
                if name == "yoke" and y > 10 - ((x - w / 2) / (w / 2)) ** 2 * 7:
                    continue                                        # the yoke hangs in a bow
                v = 0.60 - 0.34 * y / h + 0.10 * math.sin(x / 2.3)
                c = S.ramp(stops, np.array(min(1, max(0, v))))
                if name != "collar foot" and (y in (h - 1, h - 2) if name != "yoke" else y > 8 - ((x - w / 2) / (w / 2)) ** 2 * 7):
                    c = S.ramp(edge, np.array(0.75 - 0.35 * (y == h - 1)))
                img[y0 + y, x0 + x, :3] = np.clip(c, 0, 255)
                img[y0 + y, x0 + x, 3] = 255
    return img


def chevrons(x, y):
    """Two chevrons, points up, in the middle of the back."""
    for top, thick in ((34, 7), (48, 7)):
        d = y - (top + abs(x - 22) * 0.75)
        if 0 <= d < thick and abs(x - 22) <= 12:
            return BRASS, 0.92 if d < 1 else 0.30 if d >= thick - 1 else 0.62
    return None


def claws(x, y):
    """Three strokes down the back, wide at the middle and thin at the ends, as claws leave them."""
    for x0, y0, long in ((15, 34, 30), (22, 30, 38), (29, 36, 28)):
        p = (y - y0) / long
        if not 0 <= p <= 1:
            continue
        half = 2.2 * math.sin(math.pi * p) ** 0.7
        d = x - (x0 + 4 - 7 * p)
        if abs(d) <= half:
            return ("ink", "w0"), 0.9 if d > half - 1 else 0.2
    return None


PAINTS = {"ShieldCape": lambda: cape(("t0", "t1", "t2", "t3", "t4", "t5"), BRASS, chevrons, 6, 21),
          "RedCape": lambda: cape(("w0", "w1", "w2", "w3", "w4", "w5"), ("ink", "w0", "w1", "w2"), claws, 16, 9)}
MODELS = {"StarHat": star_hat, "Quiver": quiver}


def build(name):
    root = MODELS[name]()
    atlas, _w, _h = B.pack_atlas([root], width=256 if name == "StarHat" else 128)
    model = B.to_json([root])
    model["nodes"][0]["shape"]["settings"] = {"isPiece": True}
    return model, atlas


def export(folder):
    os.makedirs(folder, exist_ok=True)
    for name in MODELS:
        model, atlas = build(name)
        with open(os.path.join(folder, name + ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(os.path.join(folder, name + ".png"))
        print(name, atlas.shape)
    for name, paint in PAINTS.items():
        Image.fromarray(paint(), "RGBA").save(os.path.join(folder, name + ".png"))
        print(name)


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        export(sys.argv[2])
        sys.exit()
    out = os.environ.get("GEAR3_OUT", bust3.OUT)
    os.makedirs(out, exist_ok=True)
    sheet = Image.new("RGBA", (1500, 520), (74, 92, 84, 255))
    model, atlas = build("Quiver")
    for i, az in enumerate((180, 215, 90)):
        a, e = math.radians(az), math.radians(18)
        d = 190
        eye = (d * math.sin(a) * math.cos(e), 6 + d * math.sin(e), -12 + d * math.cos(a) * math.cos(e))
        im = B.render(B.flatten(model), [atlas], eye, (0, 6, -12), size=(300, 500), fov=24, ssaa=3, flat_light=0.97, alpha=True)
        sheet.alpha_composite(im, (i * 300, 10))
    for i, name in enumerate(PAINTS):
        im = Image.fromarray(PAINTS[name](), "RGBA").resize((288, 288), Image.NEAREST)
        sheet.alpha_composite(im, (910 + i * 292, 10))
    sheet.convert("RGB").save(os.path.join(out, "gear3.png"))
    print(os.path.join(out, "gear3.png"))
