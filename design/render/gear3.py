"""Pieces of our own that the band's people wear and carry, in the game's format (Dec 21, 2026).

A worn piece is a .blockymodel whose root carries a node name of the player's body and is marked as a piece: the client
hangs it from that node (Head, Chest, L-Attachment for what the left hand holds) and it follows every clip. A cloth piece
names its joints as the game's capes do (Cape1, Cape2, Cape3), because 543 of the game's clips move those.

Six are here, each somebody's (rpg/heroes.json):
  StarHat      Quince's: the Mage's own mark (bust3.hat), worn. A brim cut in steps, a cone that crooks over, a gold
               band with a star, a moon and a patch sewn on.
  Quiver       the Rangers': leather, a brass lip and five arrows in cream and red at the right shoulder. From the
               fight's camera a bow at rest is seen from its end; the arrows say what they are.
  DaisyShield  Nell's: round, as big as a cartwheel, a steel rim and boss outside; inside, where only she sees it, a daisy.
               The fight's camera stands on her right and looks at the inside.
  IronHat      Otto's: a wide brim, a low crown, rivets, rust, and the dent of forty years ago.
  WatchCape    Otto's: a long navy cape with a gold hem and the two gold chevrons of the Tank's mark.
  ShortCape    Kit's: orange, to the small of the back.
The two capes are paint alone: they are worn on the game's own long cape (Items/Back/Cape_Long.blockymodel, named, not
copied), whose faces take their texels from the places CAPE_UV gives.

  python3 gear3.py                  a sheet to look at: out/p3/gear3.png
  python3 gear3.py export <assets>  the files, under <assets>/Common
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
    # Otto's navy, Kit's orange (each from a violet shadow to a lit fold), and the orange cape's cream hem
    t0="090d22", t1="111c40", t2="1c2e60", t3="2c4684", t4="4a68aa", t5="8ea8da",
    o0="4a1420", o1="8c3018", o2="cc5a1e", o3="ee7e2e", o4="ffa84e", o5="ffd694",
    h0="8a6648", h1="c8a67c", h2="f0dcb4", h3="fff6da",
    # Nell's shield: oak, steel, a daisy
    d0="24141a", d1="46281e", d2="704626", d3="9a6a38", d4="c49556", d5="e6c486",
    m0="20222e", m1="444a58", m2="737c88", m3="a6aeb6", m4="d6dcde", m5="fbfffa",
    p0="a89cb8", p1="e4def0", p2="ffffff", y0="a85c10", y1="eca01e", y2="ffd84a",
)
LEATHER = ("a0", "a1", "a2", "a3", "a4", "a5")
BRASS = ("b0", "b1", "b2", "b3", "b4")
SHAFT = ("s0", "s1", "s2", "s3")
OAK = ("d0", "d1", "d2", "d3", "d4", "d5")
STEEL = ("m0", "m1", "m2", "m3", "m4", "m5")


# ---------------------------------------------------------------------------------------------- the star hat

def star_hat():
    """bust3's hat with its root as a piece of the head. The head's box is 28 tall about its own middle; the brim sits
    a third of the way down from its top, as a hat that is worn and not set on."""
    root = bust3.hat()
    root.name = "Head"
    brim = root.children[0]
    brim.pivot = (0, 9.5, 0)
    return root


# ---------------------------------------------------------------------------------------------- the iron hat

def iron_hat():
    """A watchman's hat of beaten iron: a brim in three boxes, as a block circle, a band with rivets, a low crown."""
    sc = S.Sculpt(light=(-0.40, 0.85, 0.45), ambient=0.56, diffuse=0.50, noise_seed=3, noise_amp=0.0, spot=0.12, ao=0.34, ao_range=2.6)

    def worn(ctx, rgb):
        """Rust low on the crown, a pale worn edge on top, the dent on the right of the brow where the eye meets it."""
        s = bust3.shade_of(ctx)
        x, y, z = ctx.P[..., 0], ctx.P[..., 1], ctx.P[..., 2]
        rust = np.clip(0.55 * np.sin(x * 0.5 + 1.3) * np.sin(z * 0.6) + 0.35 * np.sin(y * 1.9 + x * 0.2), 0, 1) * 0.5
        rgb = rgb * (1 - rust[..., None]) + P["d2"] * rust[..., None] * s
        d = np.hypot((y - 13.5) / 3.6, np.hypot(x + 17, z - 9) / 6.5)
        return np.where((d < 1)[..., None], rgb * 0.55, np.where((d < 1.35)[..., None], rgb * 0.6 + P["m4"] * 0.4, rgb))

    def rivets(ctx, rgb):
        if ctx.face in ("front", "back", "left", "right"):
            s = bust3.shade_of(ctx)
            for i in range(3, ctx.w - 1, 6):
                rgb[1, i] = P["m5"] * s[1, i]
                rgb[2, i] = P["m0"]
        return rgb

    iron = M3.painted(P, ("m0", "m1", "m2", "m3"), contrast=1.3, bias=-0.16, values=[bust3.mottle(4.0, 0.10, 5)], decorate=[worn])
    band = M3.painted(P, STEEL, contrast=1.4, bias=-0.28, decorate=[rivets])

    def piece(parent, name, pivot, size, material, p=5.0):
        n = sc.rounded(parent, name, pivot, size, bevel=0, p=p, material=material)
        n.shape.shading = "flat"
        return n

    root = Node("Head")
    brim = piece(root, "Brim", (0, 7.5, 0), (42, 3, 40), iron, p=8.0)
    brim.rot = q_axis("x", 3)
    piece(brim, "BrimWide", (0, -0.1, 0), (48, 3, 28), iron, p=8.0)
    piece(brim, "BrimDeep", (0, -0.2, 0), (28, 3, 46), iron, p=8.0)
    piece(brim, "Band", (0, 3, 0), (35, 4, 33), band, p=8.0)
    crown = piece(brim, "Crown", (0, 7.5, 0), (34, 7, 32), iron, p=3.6)
    piece(crown, "Top", (0, 5, 0), (26, 3, 24), iron, p=3.0)
    piece(crown, "Knob", (0, 7.5, 0), (5, 3, 5), iron, p=2.5)
    sc.finalize([root])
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


# ---------------------------------------------------------------------------------------------- the shield

def daisy_shield():
    """A round shield, 64 texels across, a block's width: three boxes make its circle, planks inside, steel round the rim
    and over the outside. It hangs from the left hand with its outside toward +x, as the game's shields do."""
    sc = S.Sculpt(light=(-0.30, 0.85, 0.45), ambient=0.58, diffuse=0.48, noise_seed=7, noise_amp=0.0, spot=0.12, ao=0.30, ao_range=2.0)
    cx = 3.5

    def face(ctx, rgb):
        """Both flats, by where a texel lies on the disc: the boxes' own edges do not show."""
        y, z = ctx.P[..., 1], ctx.P[..., 2]
        r = np.hypot(y, z)
        turn = np.arctan2(y, z)
        lit = 0.55 + 0.25 * y / 32 - 0.12 * z / 32
        oak = [(i / 5, P[k]) for i, k in enumerate(OAK)]
        steel = [(i / 5, P[k]) for i, k in enumerate(STEEL)]
        plank = np.floor((z + 40) / 9).astype(int)
        grain = 0.10 * np.sin(y * 0.55 + plank * 2.1) * np.sin(z * 2.3 + plank) + 0.06 * ((plank * 7) % 3 - 1)
        out = S.ramp(oak, np.clip(lit + grain, 0, 1))
        seam = np.abs((z + 40) % 9 - 0.5) < 0.6
        out = np.where(seam[..., None], out * 0.55, out)
        if ctx.face == "left":                                # the inside: a grip, and the daisy painted over the planks
            petals = (r < 8.5 + 5.5 * np.abs(np.cos(turn * 4))) & (r > 3.5)
            shade = np.clip(0.55 + 0.5 * np.abs(np.cos(turn * 4)) - 0.03 * (r - 6), 0, 1)
            flower = S.ramp([(0, P["p0"]), (0.5, P["p1"]), (1, P["p2"])], shade)
            out = np.where(petals[..., None], flower, out)
            eye = S.ramp([(0, P["y0"]), (0.5, P["y1"]), (1, P["y2"])], np.clip(0.6 + 0.09 * y - 0.05 * z, 0, 1))
            out = np.where((r <= 4.6)[..., None], eye, out)
        else:                                                 # the outside: four steel straps to the boss
            strap = (np.abs(y) < 3.2) | (np.abs(z) < 3.2)
            out = np.where(strap[..., None], S.ramp(steel, np.clip(lit + 0.05, 0, 1)), out)
            stud = strap & (np.abs(r - 20) < 1.4)
            out = np.where(stud[..., None], P["m5"], out)
        rim = r > 27
        out = np.where(rim[..., None], S.ramp(steel, np.clip(lit + 0.12 * np.where(r > 30, -1, 1) + 0.08, 0, 1)), out)
        return out if ctx.face in ("left", "right") else rgb

    disc = M3.painted(P, STEEL, contrast=1.4, bias=0.02, decorate=[face])
    steel = M3.painted(P, STEEL, contrast=1.5, bias=0.06)
    strap = M3.painted(P, LEATHER, contrast=1.3, bias=0.0)

    def piece(parent, name, pivot, size, material, p=8.0):
        n = sc.rounded(parent, name, pivot, size, bevel=0, p=p, material=material)
        n.shape.shading = "flat"
        n.mass.cast_ao = name in ("Boss", "Grip")
        return n

    root = Node("L-Attachment")
    # a circle of 64 in three boxes; each a hair thinner than the last, so that no two faces lie in one plane
    for i, (y, z) in enumerate(((64, 28), (28, 64), (50, 50))):
        piece(root, "Disc%d" % (i + 1), (cx, 0, 0), (5, y, z), disc)
        root.children[-1].shape.stretch = (1 - 0.04 * i, 1, 1)
    boss = piece(root, "Boss", (cx + 3.5, 0, 0), (4, 16, 16), steel, p=3.0)
    piece(boss, "BossTop", (2.5, 0, 0), (3, 10, 10), steel, p=3.0)
    piece(root, "Grip", (cx - 4, 0, -11), (3, 5, 9), strap)
    sc.finalize([root])
    return root


# ---------------------------------------------------------------------------------------------- the capes

# where the game's long cape takes its texels from (read in its .blockymodel, 0.8.3): x, y, width, height on a square of
# 96; the three lengths of the cloth hang one under another, so the whole back is one picture, 4..40 by 10..95
CAPE_SIDE = 96
CAPE_UV = {"collar front": (37, 0, 35, 6), "collar back": (2, 0, 35, 6), "cloth 1": (4, 10, 36, 35), "cloth 2": (0, 45, 43, 26), "cloth 3": (0, 71, 44, 24),
           "yoke": (40, 10, 30, 11), "collar foot": (43, 21, 35, 7), "collar top": (43, 39, 35, 7)}


def cape(ramp, trim, sign, torn, seed, foot=95):
    """A cape's paint. ramp: its cloth's colours, dark to light; trim: its hem's; sign(x, y): a colour ramp and a value
    for a texel of a sign on it, or None; torn: how deep the foot is cut, in texels; foot: where the cloth ends."""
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
        return 10 <= y < foot and spread <= x <= 44 - spread + 2 and y < foot - 1 - cut[x]

    for y in range(10, foot):
        down = (y - 10) / (foot - 10)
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


PAINTS = {"WatchCape": lambda: cape(("t0", "t1", "t2", "t3", "t4", "t5"), BRASS, chevrons, 6, 21),
          "ShortCape": lambda: cape(("o0", "o1", "o2", "o3", "o4", "o5"), ("h0", "h1", "h2", "h3"), lambda x, y: None, 5, 9, foot=58)}
MODELS = {"StarHat": star_hat, "IronHat": iron_hat, "Quiver": quiver, "DaisyShield": daisy_shield}
# what is worn lies with the people's own models, what is held with the items
FOLDERS = {"DaisyShield": "Items/FragmentRPG/Heroes"}
WORN = "NPC/FragmentRPG/Heroes"


def build(name):
    root = MODELS[name]()
    atlas, _w, _h = B.pack_atlas([root], width=256 if name == "StarHat" else 128)
    model = B.to_json([root])
    model["nodes"][0]["shape"]["settings"] = {"isPiece": True}
    return model, atlas


def export(assets):
    def path(name, end):
        folder = os.path.join(assets, "Common", FOLDERS.get(name, WORN))
        os.makedirs(folder, exist_ok=True)
        return os.path.join(folder, name + end)
    for name in MODELS:
        model, atlas = build(name)
        with open(path(name, ".blockymodel"), "w") as f:
            json.dump(model, f)
        Image.fromarray(atlas, "RGBA").save(path(name, ".png"))
        print(name, atlas.shape)
    for name, paint in PAINTS.items():
        Image.fromarray(paint(), "RGBA").save(path(name, ".png"))
        print(name)


if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        export(sys.argv[2])
        sys.exit()
    out = os.environ.get("GEAR3_OUT", bust3.OUT)
    os.makedirs(out, exist_ok=True)
    sheet = Image.new("RGBA", (1500, 520), (74, 92, 84, 255))
    for i, (what, az, at) in enumerate((("Quiver", 200, (0, 6, -12)), ("DaisyShield", -75, (3, 0, 0)), ("IronHat", -60, (0, 8, 0)))):
        model, atlas = build(what)
        a, e = math.radians(az), math.radians(18)
        d = 190
        eye = (at[0] + d * math.sin(a) * math.cos(e), at[1] + d * math.sin(e), at[2] + d * math.cos(a) * math.cos(e))
        im = B.render(B.flatten(model), [atlas], eye, at, size=(300, 500), fov=24, ssaa=3, flat_light=0.97, alpha=True)
        sheet.alpha_composite(im, (i * 300, 10))
    for i, name in enumerate(PAINTS):
        im = Image.fromarray(PAINTS[name](), "RGBA").resize((288, 288), Image.NEAREST)
        sheet.alpha_composite(im, (910 + i * 292, 10))
    sheet.convert("RGB").save(os.path.join(out, "gear3.png"))
    print(os.path.join(out, "gear3.png"))
