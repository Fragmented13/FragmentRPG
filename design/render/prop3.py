"""Effect props: what has a body and stands on the ground is built in blocks.

Angel, Dec 4, on the three trial effects: the impact and the claw swipe are liked; the ice spikes, one flat picture
that faces the camera, "really dont match with 2dness with the 3dness". So the rule is by what a thing is: light and
motion stay flipbooks; a thing that stands on the ground is a model of ours in Hytale's format, a display entity the
fight stands under its target, with one clip that is its whole life (tech notes, "Props").

The first is the ice spikes (ice_spikes()): a crown of twelve crystals round the target, the tall ones behind it and
the short ones in front (the prop is turned so its +Z looks at the camera), each a stepped spire of blocks with a
corner-up block for a point, and ten loose shards. Its rest pose is under the ground: every crystal is sunk by its own
height, so a prop that has just been stood shows nothing and needs no Idle clip to hide it. Its one clip, Erupt:

    0.00 s  the crystals punch up from the middle outward, a little too far, and settle (each out in 4 frames;
            the nearest start with the clip, so a burst played with it lands on ice that is already coming);
            frost spreads over the ground under them
    0.50 s  a twinkle runs along the tips
    1.33 s  everything goes white
    1.40 s  it breaks: every block above a crystal's foot flies off on its own arc and tumbles, the feet sink,
            the shards burst out of the middle; all of it shrinks away as it falls
    2.10 s  the blocks are gone; the frost on the ground is what is left behind
    2.80 s  the frost has drawn back to nothing, and the last key holds that

Painted with the craft the hat is painted with (sculpt.py, mat3.py): light worked out in 3D for the side the fight is
seen from (upper left of a camera at +Z), a ramp from violet-blue shadow through clear cyan to white, planes inside
the ice as bands of value, a lit rim; nothing flat, no grain. The ramp is the one the ice flipbooks were cut in
(tools/fx_rpg.py), so a block crystal and a flat burst over it are one effect.

The second kind is a flat effect as a prop (flat_prop(), FLATS): Angel on the spikes, "Its really good makes me
think if we could improve the 'flats'". A flat effect played as particles cannot glow and cannot light anything (the
game's particle format has no key for either), so the same drawings are laid on quads in a model: fullbright, so the
client's bloom gives them the halo the ice has; with a lamp in the model asset, so a hit lights the creature and the
ground; in two layers, the drawing in front of the target and a flash behind it; and with a few blocks that fly from
the hit and land. The drawings are the pack's own flipbooks (tools/fx_rpg.py), frame for frame.

python3 prop3.py            out/p3/prop_ice_spikes.png: the clip in nine moments from the fight's side and from three
                            quarters, over a stand-in beast on a lawn, and its texture
python3 prop3.py flats      out/p3/prop_flats.png: each flat prop's clip in six moments, and its texture
python3 prop3.py fit        out/p3/prop_fit.png: each hit on block figures the size of a wolf, a bear, the hero and a
                            Trork Warrior, scaled and stood as a fight fits it (Stage.hit, stage.json's numbers)
python3 prop3.py film       out/p3/prop_ice_spikes.gif: the clip from the fight's side
python3 prop3.py export     the pack's files: assets/Common/Items/FragmentRPG/Props/Ice_Spikes[_Glow].blockymodel,
                            its texture and Animations/Ice_Spikes/Erupt.blockyanim, assets/Server/Models/
                            Rpg_Trial_Spikes[_Glow].json; the flat props' Ice_Impact and Claw_Swipe the same way
                            (Rpg_Prop_Ice_Impact, Rpg_Prop_Claw_Swipe: in the fight since 0.1.17); and
                            src/main/resources/rpg/props.json (what the plugin needs to know of each prop). None of
                            them is edited by hand.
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

OUT = "/home/claude/render/out/p3/"
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PX = 64                                     # model units (texels) to a block, as the game draws a character

P = S.pal(i0="121a52", i1="1a3a92", i2="2468cc", i3="38a2f0", i4="74cffc", i5="c6efff", i6="ffffff")
ICE = ("i0", "i1", "i2", "i3", "i4", "i5", "i6")

# ---------------------------------------------------------------- the clip's beats, in frames of a sixtieth
RISE, OVER, SETTLE = 4, 1.12, 8             # a crystal is out in 4 frames, a little too far, and settles by the 8th
TWINKLE = 30                                # the first tip lights at 0.50 s
FLASH, BREAK, GONE, END = 80, 84, 126, 168  # white at 1.33 s, broken at 1.40 s, the blocks gone at 2.10 s, the frost at 2.80 s
SUNK = 6                                    # how far under the ground a crystal's tip rests
ROOT = 3                                    # how far a crystal's foot reaches into the ground when it is out
GRAVITY = 0.34                              # texels a frame, each frame: a little under twice the world's, for snap
FROST = (150, 76, 2.0)                      # the frost on the ground: its texture, and how far that is stretched (32 texels
                                            # to a block, the density the game paints its blocks at)
# The frost of the prop that makes its own light is fullbright as its ice is, and painted deeper: where the paler
# painting's values ran from 0.50 to 0.96 this one's run from 0.40 to 0.72. Seen in the game on Dec 4: fullbright and
# pale it was a white bar on the ground by night (0.1.11); taking the world's light it was a black patch on ground
# that the prop's own lamp lit all round it (0.1.12: a model is lit by the world, not by its own lamp).
GLOW_FROST = (0.40, 0.70)

# x (along the lane, toward the enemies), z (toward the camera), height, lean toward +x and toward the camera, turn.
# A crown round the target: a fan of tall crystals behind it that lean outward, a low row in front so it stays seen.
SPIKES = [
    ("B1", -86, -28, 80, -15, -5, 38), ("B2", -44, -33, 112, -7, -7, 45), ("B3", 2, -36, 130, 0, -8, 32), ("B4", 46, -33, 104, 8, -7, 48),
    ("B5", 88, -27, 74, 16, -5, 40),
    ("F1", -64, 31, 40, -14, 9, 35), ("F2", -22, 36, 52, -5, 11, 50), ("F3", 22, 37, 44, 5, 11, 30), ("F4", 64, 31, 36, 13, 9, 42),
    ("E1", -120, 0, 30, -23, 2, 30), ("E2", 122, -2, 28, 23, 0, 44),
    ("F5", 100, 16, 24, 20, 6, 36),
]


def tipward(height, amt=0.20):
    """A crystal is deep at its foot and light at its tip."""
    def f(ctx, v):
        return v + amt * (np.clip(ctx.P[..., 1] / max(1.0, height), 0, 1) - 0.42)
    return f


def planes(width=15.0, depth=0.10, seed=0):
    """Planes inside the ice: broad bands of value that run aslant through the block, some with one lit edge."""
    def f(ctx, v):
        pl = ctx.mass.local(ctx.P)
        u = (pl[..., 0] * 0.9 + pl[..., 1] * 0.5 + pl[..., 2] * 0.7 + seed * 3.7) / width
        k = np.floor(u)
        r = bust3.cell_rand(k, seed)
        v = v + (r - 0.5) * 2 * depth
        glint = (u - k > 0.86) & (r > 0.45)
        return np.where(glint, v + depth * 1.3, v)
    return f


def ice(height, seed, bias=-0.06):
    """Two tones to a crystal: the faces that look at the light are pale cyan going white at the tip, the ones that
    look away a full blue, so a block's edge is where the two meet."""
    return M3.painted(P, ICE, contrast=1.2, bias=bias, values=[tipward(height), planes(15.0, 0.09, seed)], rim="i6", rim_amt=0.6)


def frost_patch(face, w, h, frame=None):
    """The frost on the ground under the spikes, seen from above: a ragged star of rime, pale at its rim and deeper
    toward the middle, with cracks running out from under the crystals. Whole or absent texels: its edge is ragged
    because frost's is. Painted twice, one above the other: the lower one (the frame the model's layout points at)
    for a prop the world lights, the upper one deeper, for the prop that makes its own light (GLOW_FROST)."""
    ys, xs = np.mgrid[0:h, 0:w]
    u, v = (xs + 0.5) / w * 2 - 1, (ys + 0.5) / h * 2 - 1
    r, th = np.hypot(u, v), np.arctan2(v, u)
    turn = th / (2 * np.pi)
    rays = sum(amp * np.abs(((turn * n + ph) % 1.0) - 0.5) * 2 for n, ph, amp in ((9, 0.37, 0.13), (14, 0.11, 0.08), (23, 0.71, 0.05)))
    ragged = (bust3.cell_rand(np.floor(xs / 2) * 131 + np.floor(ys / 2) * 17, 5) - 0.5) * 0.07
    inside = (0.70 + rays + ragged) - r                                 # how far inside the outline, in radii
    value = np.clip(0.96 - inside * 0.95, 0.50, 0.96)                   # rime at the rim, clearer ice toward the middle
    cells = np.floor(u * 7 + v * 3.1) * 13 + np.floor(v * 5 - u * 2.3)  # plates of ice, each its own value
    value = value + (bust3.cell_rand(cells, 9) - 0.5) * 0.12
    crack = (np.abs(((turn * 11 + 0.23) % 1.0) - 0.5) < 0.010 / np.maximum(r, 0.15)) & (r > 0.16) & (inside > 0.05)
    value = np.where(crack, value + 0.22, value)
    if frame == 0:
        value = GLOW_FROST[0] + (value - 0.5) * GLOW_FROST[1]
    rgb = S.ramp(M3.stops(P, ICE), np.clip(value, 0, 1))
    # the last tenth toward the edge thins out texel by texel: grass shows through the rime there
    thin = bust3.cell_rand(xs * 71 + ys * 197, 3) < np.clip(inside / 0.10, 0, 1) * 0.75 + 0.25
    return S.rgba(rgb, ((inside > 0) & thin).astype(np.float32))


def flashing(node):
    """A second frame for a box's faces: the same paint driven to white, shown for a few frames before it breaks."""
    paint = node.shape.painter

    def two(face, w, h, frame=None):
        img = paint(face, w, h)
        if frame == 0:
            rgb = img[..., :3].astype(np.float32)
            img = img.copy()
            img[..., :3] = np.clip(rgb * 0.14 + np.array([228, 247, 255], np.float32) * 0.86, 0, 255).astype(np.uint8)
        return img
    node.shape.frames = 2
    node.shape.painter = two


def profile(height):
    """A crystal's blocks from foot to tip: (width, height) each. A foot three tenths as wide as the crystal is tall,
    stepped in like a block spire (a fifth as wide was a row of pencils; three blocks to a tall one, a wedding cake)."""
    w0 = int(max(9, min(38, round(height * 0.31))))
    if height >= 90:
        parts, widths = (0.34, 0.28, 0.22, 0.16), (1.0, 0.74, 0.5, 0.29)
    elif height >= 44:
        parts, widths = (0.42, 0.33, 0.25), (1.0, 0.68, 0.38)
    else:
        parts, widths = (0.56, 0.44), (1.0, 0.55)
    out, left = [], height
    for i, (p, k) in enumerate(zip(parts, widths)):
        h = left if i == len(parts) - 1 else int(round(height * p))
        left -= h
        out.append((max(4, int(round(w0 * k))), h))
    return out


def ice_spikes():
    """The prop as it stands when it is out (the pose its light is worked out in), and what the clip needs."""
    sc = S.Sculpt(light=(-0.50, 0.72, 0.48), noise_seed=5, noise_amp=0.0, spot=0.08, ao=0.0)
    root = Node("Root")
    crystals, boxes = [], []
    corner_up = q_mul(q_axis("x", 35.26), q_axis("z", 45))          # a block stood on a corner: a point from blocks
    for i, (name, x, z, height, lean_x, lean_z, turn) in enumerate(SPIKES):
        # leaning toward +x is a turn about z the other way; toward the camera (+z), a turn about x
        q = q_mul(q_axis("z", -lean_x), q_mul(q_axis("x", lean_z), q_axis("y", turn)))
        base = Node(name, pivot=(x, -ROOT, z), rot=q)
        root.add(base)
        y, parts = 0, []
        for k, (w, h) in enumerate(profile(height)):
            n = sc.rounded(base, "%s_%d" % (name, k + 1), (0, y + h / 2, 0), (w, h, w), bevel=0, p=10.0, material=ice(height, 7 + i * 5 + k))
            boxes.append(n)
            parts.append(dict(name=n.name, y=y + h / 2, half=max(w, h) / 2, w=w, h=h))
            y += h
        e = max(4, int(round(w * 0.62)))
        n = sc.rounded(base, name + "_Tip", (0, y, 0), (e, e, e), bevel=0, rot=corner_up, p=10.0, material=ice(height, 3 + i * 7, bias=0.02))
        boxes.append(n)
        parts.append(dict(name=n.name, y=y, half=e * 0.7, w=e, h=e))
        crystals.append(dict(name=name, x=x, z=z, height=height + ROOT, q=q, parts=parts))
    shards = []
    rng = np.random.default_rng(11)
    for i in range(10):
        c = crystals[(i * 5) % len(crystals)]
        size = int(rng.integers(6, 12))
        start = (c["x"] + float(rng.uniform(-4, 4)), c["height"] * float(rng.uniform(0.4, 0.8)), c["z"] + float(rng.uniform(-3, 3)))
        n = sc.rounded(root, "Shard%d" % (i + 1), start, (size, size, size), bevel=0, p=10.0,
                       rot=q_mul(q_axis("y", float(rng.uniform(0, 90))), q_axis("x", float(rng.uniform(0, 60)))), material=ice(start[1] * 1.3, 90 + i, bias=0.0))
        boxes.append(n)
        shards.append(dict(name=n.name, start=start, half=size * 0.6))
    sc.finalize([root])
    for n in boxes:
        flashing(n)
    # a quad's face looks along its +Z: turned a quarter about x it looks up, its texture's top away from the camera
    w, d, stretch = FROST
    root.add(Node("Frost", pivot=(2, FROST_UP, 0), rot=q_axis("x", -90),
                  shape=Shape("quad", (w, d, 0), stretch=(stretch, stretch, 1), transparent=True, painter=frost_patch, frames=2)))
    return root, crystals, shards


def flight(start, out, up, half, spin, frames):
    """A broken piece's way from where it stood: (frame, world offset, turn in degrees) every third frame. It leaves
    with a push outward and upward, falls, and lies where it lands."""
    keys, pos, vel, turn = [], np.zeros(3), np.array([out[0], up, out[1]], float), 0.0
    landed = False
    for f in range(frames + 1):
        if f % 3 == 0 or f == frames:
            keys.append((f, tuple(pos), turn))
        if landed:
            continue
        vel[1] -= GRAVITY
        pos = pos + vel
        turn += spin
        if start + pos[1] <= half:
            pos[1] = half - start
            landed = True
    return keys


def erupt(crystals, shards, stride):
    """The prop's one clip. Every key is a move from the rest pose, and the rest pose is under the ground."""
    a = B.Anim(END, hold_last=True)
    rng = np.random.default_rng(23)
    order = sorted(crystals, key=lambda c: c["x"])
    for c in crystals:
        name, out = c["name"], c["height"] + SUNK
        start = max(0, int(round(math.hypot(c["x"], c["z"]) / 13.0)) - 3)          # from the middle outward, 6 frames across
        a.pos(name, 0, (0, 0, 0), smooth=False)
        a.pos(name, start, (0, 0, 0), smooth=False)
        a.pos(name, start + RISE, (0, out * OVER, 0), smooth=False)
        a.pos(name, start + SETTLE, (0, out, 0))
        a.pos(name, GONE - 1, (0, out, 0), smooth=False)
        a.pos(name, GONE, (0, 0, 0), smooth=False)
        to_local = B.q_to_mat((c["q"][0], -c["q"][1], -c["q"][2], -c["q"][3]))    # world offsets into the crystal's own frame
        away = np.array([c["x"], c["z"] * 1.5 + 14.0])                            # outward, and a little toward the camera
        away = away / (np.linalg.norm(away) or 1.0)
        twinkle = TWINKLE + 3 * order.index(c)
        for k, part in enumerate(c["parts"]):
            box, t0 = part["name"], BREAK + int(rng.integers(0, 3))
            a.uv(box, 0, 0, 0)
            if k == len(c["parts"]) - 1 or (k == len(c["parts"]) - 2 and c["height"] >= 90):
                a.uv(box, twinkle, 0, stride[box])
                a.uv(box, twinkle + 3, 0, 0)
            a.uv(box, FLASH, 0, stride[box])
            a.uv(box, BREAK + 2, 0, 0)
            a.visible(box, 0, True)
            a.visible(box, GONE - 1, False)
            a.pos(box, 0, (0, 0, 0), smooth=False)
            if k == 0:                                                             # the foot sinks back where it came from
                drop = part["h"] + ROOT + 4
                for f, e in ((0, 0.0), (3, 0.12), (6, 0.45), (10, 1.0)):
                    a.pos(box, t0 + f, (0, -drop * e, 0), smooth=False)
                continue
            side = rng.uniform(-0.6, 0.6)
            push = (away + np.array([-away[1], away[0]]) * side) * rng.uniform(0.7, 1.7)
            keys = flight(part["y"], push, rng.uniform(1.4, 2.8) + 0.45 * k, part["half"], rng.uniform(7, 15), GONE - 2 - t0)
            ax, bx = rng.uniform(0.4, 1.0) * rng.choice((-1, 1)), rng.uniform(0.3, 1.0) * rng.choice((-1, 1))
            a.rot(box, 0, B.QI, smooth=False)
            for f, off, turn in keys:
                a.pos(box, t0 + f, tuple(float(v) for v in to_local @ np.array(off)), smooth=False)
                a.rot(box, t0 + f, q_mul(q_axis("x", turn * ax), q_axis("z", turn * bx)), smooth=False)
            a.stretch(box, 0, (1, 1, 1), smooth=False)
            a.stretch(box, GONE - 16, (1, 1, 1), smooth=False)
            a.stretch(box, GONE - 3, (0.04, 0.04, 0.04))
    for s in shards:
        box, t0 = s["name"], BREAK + int(rng.integers(0, 3))
        rest_y = -14.0                                                             # where it waits (build() puts it there)
        ang = rng.uniform(0, 2 * math.pi)
        push = np.array([math.cos(ang), math.sin(ang) * 0.8 + 0.5]) * rng.uniform(1.6, 3.4)
        keys = flight(s["start"][1], push, rng.uniform(2.6, 5.2), s["half"], rng.uniform(12, 22), GONE - 2 - t0)
        ax, bx = rng.uniform(0.4, 1.0) * rng.choice((-1, 1)), rng.uniform(0.3, 1.0) * rng.choice((-1, 1))
        a.visible(box, 0, False)
        a.visible(box, t0, True)
        a.visible(box, GONE - 1, False)
        a.pos(box, 0, (0, 0, 0), smooth=False)
        a.pos(box, t0 - 1, (0, 0, 0), smooth=False)
        a.rot(box, 0, B.QI, smooth=False)
        for f, off, turn in keys:
            a.pos(box, t0 + f, (float(off[0]), float(s["start"][1] - rest_y + off[1]), float(off[2])), smooth=False)
            a.rot(box, t0 + f, q_mul(q_axis("x", turn * ax), q_axis("z", turn * bx)), smooth=False)
        a.stretch(box, 0, (1, 1, 1), smooth=False)
        a.stretch(box, GONE - 14, (1, 1, 1), smooth=False)
        a.stretch(box, GONE - 3, (0.04, 0.04, 0.04))
        a.uv(box, 0, 0, 0)
    # the frost: out from the middle with the first crystals, a little too far, and back to nothing at the end
    a.pos("Frost", 0, (0, FROST_UP - FROST_REST, 0), smooth=False)
    a.pos("Frost", END, (0, FROST_UP - FROST_REST, 0), smooth=False)
    a.stretch("Frost", 0, (0.04, 0.04, 1), smooth=False)
    a.stretch("Frost", 6, (1.08, 1.08, 1), smooth=False)
    a.stretch("Frost", 11, (1, 1, 1))
    a.stretch("Frost", END - 22, (1, 1, 1), smooth=False)
    a.stretch("Frost", END - 3, (0.04, 0.04, 1))
    a.visible("Frost", 0, True)
    a.visible("Frost", END - 1, False)
    return a


FROST_UP, FROST_REST = 1.0, -6.0            # where the frost lies when it is out, and where it waits


_BUILT = {}


def build():
    """(model, glowing model, atlas, clip, nodes): the model in its rest pose, sunk; the glowing one differs in its
    shapes' shading (fullbright: the game lights them by nothing, so they are as bright by night as by day, and its
    bloom gives them a halo) and in which painting of the frost it shows."""
    if "b" in _BUILT:
        return _BUILT["b"]
    root, crystals, shards = ice_spikes()
    atlas, w, h = B.pack_atlas([root], width=512)
    if h > 512:
        raise SystemExit("the texture is %d px tall: a model's texture is 512 at most" % h)
    stride = {n.name: n.shape.frame_stride() for n in root.walk() if n.shape is not None and n.shape.frames > 1}
    clip = erupt(crystals, shards, stride)
    # the light is baked: now every piece goes to where it waits
    by = {n.name: n for n in root.children}
    for c in crystals:
        by[c["name"]].pivot = (c["x"], -ROOT - (c["height"] + SUNK), c["z"])
    for s in shards:
        by[s["name"]].pivot = (s["start"][0], -14.0, s["start"][2])
    by["Frost"].pivot = (2, FROST_REST, 0)
    model = B.to_json([root])
    # the prop that makes its own light: every shape fullbright, and its frost the deeper painting, one frame up
    for n in root.walk():
        if n.shape is not None:
            n.shape.shading = "fullbright"
    frost = by["Frost"].shape
    frost.layout = {f: (x, y - frost.frame_stride()) for f, (x, y) in frost.layout.items()}
    glow = B.to_json([root])
    _BUILT["b"] = (model, glow, atlas, clip.to_json(), B.count_nodes([root]))
    return _BUILT["b"]


# ---------------------------------------------------------------- the look, before the game
def lawn():
    """A flat floor of grass and pale tiles, a block each: ours, in the manner of the flat space the fights stand on."""
    def paint(face, w, h):
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 3] = 255
        ys, xs = np.mgrid[0:h, 0:w]
        tile = ((xs // PX) + (ys // PX)) % 2 == 0
        inner = (xs % PX > 5) & (xs % PX < PX - 5) & (ys % PX > 5) & (ys % PX < PX - 5)
        img[..., :3] = (78, 150, 46)
        img[tile & inner] = (170, 184, 176, 255)
        return img
    g = Node("Ground", shape=Shape("box", (448, 4, 448), offset=(0, -2, 0), painter=paint))
    atlas, _w, _h = B.pack_atlas([g], width=512)
    return B.to_json([g]), atlas


def beast():
    """A stand-in for whatever is hit: a dark four-legged block beast about a wolf's size. Not Hytale's art."""
    def coat(top, low):
        def paint(face, w, h):
            img = np.zeros((h, w, 4), np.uint8)
            img[..., 3] = 255
            t = np.linspace(0, 1, h)[:, None]
            base = np.array(top, np.float32) * (1 - t) + np.array(low, np.float32) * t
            k = {"top": 1.18, "front": 1.0, "left": 0.9, "right": 0.74, "back": 0.7, "bottom": 0.5}[face]
            img[..., :3] = np.clip(base * k, 0, 255)[:, None, :]
            return img
        return paint
    root = Node("Beast")
    fur = coat((58, 60, 78), (30, 31, 44))
    root.add(Node("Body", pivot=(0, 40, 0), shape=Shape("box", (104, 36, 34), offset=(0, 14, 0), painter=fur)))
    root.add(Node("Head", pivot=(-66, 60, 0), shape=Shape("box", (32, 30, 30), offset=(0, 0, 0), painter=fur)))
    for i, (x, z) in enumerate(((-40, 11), (-40, -11), (40, 11), (40, -11))):
        root.add(Node("Leg%d" % i, pivot=(x, 0, z), shape=Shape("box", (12, 36, 12), offset=(0, 18, 0), painter=coat((40, 42, 56), (20, 20, 30)))))
    atlas, _w, _h = B.pack_atlas([root], width=256)
    return B.to_json([root]), atlas


def moment(model, atlas, clip, frame, az, el, size=(520, 380), span=250.0, look=(4, 50, 0), fov=20.0, bloom=0.0):
    ground, g_atlas = lawn()
    stand_in, b_atlas = beast()
    faces = B.flatten(model, pose=B.sample_anim(clip, frame), texture_id=0)
    faces += B.flatten(ground, texture_id=1) + B.flatten(stand_in, texture_id=2)
    dist = span / 2 / math.tan(math.radians(fov) / 2)
    a, e = math.radians(az), math.radians(el)
    eye = (look[0] + dist * math.sin(a) * math.cos(e), look[1] + dist * math.sin(e), look[2] + dist * math.cos(a) * math.cos(e))
    return B.render(faces, [atlas, g_atlas, b_atlas], eye, look, size=size, fov=fov, ssaa=2, flat_light=0.97, bloom=bloom,
                    bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))


FRAMES = (2, 5, 12, 40, 82, 88, 96, 110, 140)


def sheet(path, views=((-6, 14), (38, 26)), frames=FRAMES):
    model, glow, atlas, clip, n = build()
    w, h = 520, 380
    board = Image.new("RGB", (w * 3 + 16, len(views) * (h * 3 + 40)), (16, 18, 24))
    for row, (az, el) in enumerate(views):
        for i, f in enumerate(frames):
            img = moment(model, atlas, clip, f, az, el, size=(w, h))
            board.paste(img.convert("RGB"), ((i % 3) * (w + 8), row * (h * 3 + 40) + (i // 3) * (h + 8)))
    tex = Image.fromarray(atlas, "RGBA")
    board.save(path)
    tex.save(path.replace(".png", "_texture.png"))
    print("%s: %d nodes, texture %s, clip %d frames" % (path, n, tex.size, clip["duration"]))


def film(path, az=-6, el=14, step=2, size=(520, 380)):
    """The clip as a GIF at thirty pictures a second, from the fight's side."""
    model, glow, atlas, clip, n = build()
    shots = [moment(model, atlas, clip, f, az, el, size=size).convert("RGB") for f in range(0, END + 1, step)]
    shots += [shots[-1]] * 12
    shots[0].save(path, save_all=True, append_images=shots[1:], duration=int(1000 * step / 60), loop=0)
    print("%s: %d pictures" % (path, len(shots)))


# ---------------------------------------------------------------- flats as props
FX = os.path.join(REPO, "assets", "Common", "Particles", "FragmentRPG")
HOT = S.pal(h0="6a1206", h1="b82c0a", h2="ee6410", h3="ffa826", h4="ffde72", h5="fff4d4")
HOT_KEYS = ("h0", "h1", "h2", "h3", "h4", "h5")
# the ramps of the hits of Dec 6 (tools/fx_rpg.py has the same colours): a blade's steel, an arrow's wood and bone,
# arcane violet. PAINTS: what a prop's flying blocks are painted with, by the name its bits give.
STEEL = S.pal(s0="2b3046", s1="4d5673", s2="7f8aa8", s3="b3bfd8", s4="dbe3f0", s5="f3f6fb")
STEEL_KEYS = ("s0", "s1", "s2", "s3", "s4", "s5")
BONE = S.pal(b0="2e1c0e", b1="5e3d1c", b2="96682e", b3="cfa456", b4="f0d898", b5="fff3d0")
BONE_KEYS = ("b0", "b1", "b2", "b3", "b4", "b5")
ARC = S.pal(a0="1c0f3a", a1="3b1d78", a2="6a2fc0", a3="a24bf0", a4="d48cff", a5="f1d6ff")
ARC_KEYS = ("a0", "a1", "a2", "a3", "a4", "a5")
PAINTS = {"hot": (HOT, HOT_KEYS), "steel": (STEEL, STEEL_KEYS), "bone": (BONE, BONE_KEYS), "arc": (ARC, ARC_KEYS)}
CHEST = 58                                  # a flat prop's middle above the floor: a wolf's chest (0.9 blocks)
# The unit a flat prop is drawn for is a wolf, and how tall that is comes from the world's own table (clips.json: a
# unit's box is nose, tail, half its width, its height). A fight scales the prop by its target's height over this,
# which also puts its middle at the same share of a taller or a smaller unit (Stage.fit).
FITS = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "clips.json")))["units"]["Wolf"]["box"][3]
UNDER = 184                                 # how far under its place a flat prop's piece waits: more than the flash's
                                            # top stands above the floor (at 96 the test found a drawing's edge showing)

# id -> the flipbook it shows, which of its frames each strip holds (a strip is one quad: 512 px of texture hold four
# frames of the impact one above the other, eight of the claw), the frame of the clip each drawing comes at, when the
# drawing ends, how far a texel is stretched, the flash behind, the blocks that fly, the lamp, the clip's length.
# seed: what the blocks' sizes and flights are drawn from (the numbers the two had under their trial names, so the
# props in the fight are the ones Angel took on Dec 4, block for block).
#
# The lamp is a light the server puts on the prop and changes while the clip plays (Prop.java; a DynamicLight, the
# component a dropped torch lights the ground with): (frame, colour, radius in blocks) and at last the frame it goes
# out. A light's colour is three levels of 0 to 15. 0.1.14 gave each model one light for its whole life, #8cf and
# #fc8 at radius 4 and 3: by night that was a floodlight switched on for a second, the lawn daylight green before the
# drawing showed and long after it had gone (Dec 4). So the lamp flared with the hit and died in under half a second,
# its colour the effect's own, with little green in it: green is what a lawn gives back.
# **Since Dec 5 a hit in a fight has no lamp** (Angel, on the frames of a night fight, where a Maul's lamp turned the
# whole enemy line red: "no lamp"). The drawing is fullbright, so it still glows; it lights nothing. `lamp` stays a
# key a trial may carry, and check 17 still takes a lamp as a word: the two the fight had were
# 0.39f.3_83.28c.3_183.146.2_300.023.2_417.off (ice) and 0.f83.3_133.c52.3_267.831.2_400.410.2_533.off (claws).
#
# chest: how high the prop's middle hangs, in texels (CHEST, a wolf's flank, unless it says otherwise). A hit is one
# size for every ordinary unit since Dec 5 (Angel: "sizes can be normal"), so a taller unit is no longer reached by
# scaling: each prop has two higher copies (LEVELS), the same drawings and the same blocks hung higher, whose blocks
# still fall to the floor, and a fight takes the copy whose middle is nearest the unit's chest (Stage.level).
#
# The flash behind is a star a little larger than the target, no more: at twice this stretch (0.1.14 and 0.1.15) its
# rays were four blocks across for the hit's first tenth of a second, a blaze that hid the drawing it was there to
# set off, and behind a claw swipe it read as an explosion (0.1.15, Dec 4, once the drawing stood where it should).
FLATS = {
    "Rpg_Prop_Ice_Impact": dict(
        model="Ice_Impact", seed=(115, 181), book="Trial_FrostBurst", strips=[[0, 1, 2, 3], [4, 5, 6, 7]],
        times=[0, 3, 6, 9, 13, 17, 22, 28], ends=36, stretch=1.25, front=30, back=-30,
        flash=dict(size=108, stretch=1.3, ramp=(P, ICE), rays=12, frames=7),
        bits=dict(n=7, size=(6, 11), material="ice", speed=(1.5, 3.3), up=(1.4, 4.0), spin=(10, 20), fall=44),
        end=50,
        what="What ice lands as: the ice burst's first eight drawings in front of the target, a flash behind it "
             "and seven blocks of ice that fly and land."),
    "Rpg_Prop_Claw_Swipe": dict(
        model="Claw_Swipe", seed=(108, 170), book="Trial_Claw", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 4, 6, 8, 10, 12, 14, 16, 18, 22, 26, 30, 34, 38, 42, 46], ends=52, stretch=2.0, front=30, back=-30,
        flash=dict(size=84, stretch=1.25, ramp=(HOT, HOT_KEYS), rays=10, frames=6),
        bits=dict(n=6, size=(3, 6), material="hot", speed=(1.8, 3.6), up=(0.6, 2.6), spin=(14, 26), fall=30),
        end=56,
        what="What a wolf's and a bear's claws land as: the claw swipe's sixteen drawings in front of the target, a "
             "warm flash behind it and six sparks that fly and land."),
    # Dec 5: Angel, shown the claw swipe on every blow of a wolf and a bear: "either claws or a bite would be better";
    # and, shown this beside the claws the same afternoon: "its good". A trial for an hour (Rpg_Trial_Bite), now what
    # a wolf's Bite lands as. The drawing is ours (tools/fx_rpg.py, bite_frames; pixelfx has no bite): the jaws are
    # open with the hit's first frame and shut on its fifth, so the flash behind and the sparks wait for the snap (at).
    "Rpg_Prop_Bite": dict(
        model="Bite", seed=(131, 197), book="Trial_Bite", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 2, 4, 7, 10, 13, 16, 19, 22, 26, 30, 34, 38, 42, 46, 49], ends=52, stretch=2.0, front=30, back=-30,
        flash=dict(size=84, stretch=1.25, ramp=(HOT, HOT_KEYS), rays=10, frames=6, at=3),
        bits=dict(n=5, size=(3, 5), material="hot", speed=(1.6, 3.2), up=(0.8, 2.8), spin=(14, 26), fall=34, at=4),
        end=56,
        what="What a wolf's Bite lands as: two jaws of fangs snap shut in front of the target, a warm flash behind "
             "it at the snap, five sparks, and an oval of tooth marks left for a moment."),
    # Dec 6, step 2 of the order Angel took on Dec 5: the hits that landed as one of the game's particle systems
    # (LandingTest prints what still does). Each a shape of its own (tools/fx_rpg.py: three drawn there, the slash
    # pixelfx's in steel). Trials for a day (Rpg_Trial_Fire_Burst and so on, 0.1.26), shown to Angel on two boards
    # and a film; his word the same evening was "alright next", so since 0.1.27 they are what fire, an arcane Strike,
    # a Shot and a Trork's battleaxe land as: the same models byte for byte but for the names inside them.
    # /rpg check 17 fire | blade | arrow | arcane still plays one beside the game's system it took the place of.
    "Rpg_Prop_Fire_Burst": dict(
        model="Fire_Burst", seed=(137, 211), book="Trial_FireBurst", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52], ends=56, stretch=1.8, front=30, back=-30,
        flash=dict(size=96, stretch=1.3, ramp=(HOT, HOT_KEYS), rays=12, frames=7),
        bits=dict(n=7, size=(3, 6), material="hot", speed=(2.0, 3.8), up=(1.2, 3.4), spin=(14, 26), fall=42, at=6),
        end=60,
        what="What fire lands as: a white point, a sun, a ball of flame that swells and hollows into a "
             "ring of flame, torn into clumps that cool to red; a warm flash behind it and seven embers that fly."),
    "Rpg_Prop_Blade_Slash": dict(
        model="Blade_Slash", seed=(149, 223), book="Trial_Slash", strips=[[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15]],
        times=[0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 22, 26, 30, 34, 38, 42], ends=46, stretch=1.65, front=30, back=-30,
        flash=dict(size=84, stretch=1.25, ramp=(STEEL, STEEL_KEYS), rays=8, frames=5),
        bits=dict(n=5, size=(2, 4), material="hot", speed=(1.8, 3.4), up=(0.6, 2.4), spin=(14, 26), fall=30, at=3),
        end=52,
        what="What a blade lands as: a pale steel crescent sweeps across the target, a glint at its "
             "tip, its arc left as dots; a pale flash behind it and five sparks."),
    "Rpg_Prop_Arrow_Hit": dict(
        model="Arrow_Hit", seed=(157, 229), book="Trial_ArrowHit", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52], ends=56, stretch=1.7, front=30, back=-30,
        flash=dict(size=64, stretch=1.2, ramp=(BONE, BONE_KEYS), rays=8, frames=5),
        bits=dict(n=4, size=(2, 4), material="bone", speed=(1.6, 3.0), up=(0.8, 2.6), spin=(16, 28), fall=30, at=2),
        end=60,
        what="What an arrow lands as: a bold star where the point goes in, a ring that breaks, splinters "
             "and a piece of the shaft thrown off, and a small red wound left for a moment."),
    "Rpg_Prop_Arcane_Hit": dict(
        model="Arcane_Hit", seed=(163, 233), book="Trial_ArcaneHit", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52], ends=56, stretch=1.92, front=30, back=-30,
        flash=dict(size=84, stretch=1.3, ramp=(ARC, ARC_KEYS), rays=8, frames=6),
        bits=dict(n=6, size=(3, 5), material="arc", speed=(1.6, 3.2), up=(1.0, 3.0), spin=(12, 22), fall=40, at=4),
        end=60,
        what="What an arcane blow lands as: a star that swells into a disc of light in a ring of six runes, the "
             "light opening into rays while the ring widens, turns and breaks into arcs; a violet flash behind it "
             "and six motes."),
}

# The higher copies of every flat prop: a tail for the name, and how high the middle hangs. 77 texels is 1.20 blocks,
# a person's chest (the hero is 1.89 tall); 99 is 1.55, the chest of an upright creature of 2.3 to 2.5 blocks (a
# Trork Warrior, a Ghoul). A copy is its prop in everything else: `of` names the prop it is a copy of.
LEVELS = (("_Mid", 77), ("_High", 99))


def with_levels(flats):
    for pid in list(flats):
        flats[pid].setdefault("chest", CHEST)
        for tail, chest in LEVELS:
            flats[pid + tail] = dict(flats[pid], model=flats[pid]["model"] + tail, chest=chest, of=pid)
    return flats


with_levels(FLATS)


def book(name, take):
    """The pack's flipbook as a model can show it: the frames taken, cut at half alpha (a model's texel is whole or
    absent, so the faint haze round each drawing goes: the client's bloom is the model's haze), cropped to what
    they use. Returns (frames, (dx, dy)): how far the crop's middle lies from the frame's, in texels, y up."""
    cuts = json.load(open(os.path.join(REPO, "tools", "fx_rpg.json")))[name]
    sheet = np.array(Image.open(os.path.join(FX, name + ".png")).convert("RGBA"))
    w, h = cuts["frame"]
    frames = []
    for i in take:
        f = sheet[(i // 4) * h:(i // 4 + 1) * h, (i % 4) * w:(i % 4 + 1) * w].copy()
        f[..., 3] = np.where(f[..., 3] >= 128, 255, 0)
        f[f[..., 3] == 0] = 0
        frames.append(f)
    used = np.nonzero(np.max([f[..., 3] for f in frames], axis=0))
    y0, y1, x0, x1 = used[0].min(), used[0].max() + 1, used[1].min(), used[1].max() + 1
    x0, x1 = max(0, x0 - 1), min(w, x1 + 1)
    y0, y1 = max(0, y0 - 1), min(h, y1 + 1)
    return [f[y0:y1, x0:x1] for f in frames], ((x0 + x1) / 2 - w / 2, h / 2 - (y0 + y1) / 2)


def flash_star(ramp, rays):
    """The flash behind the target: a star of light, white at its heart, the effect's colour at its points, its rim
    thinned texel by texel. One drawing: the clip throws it out and takes it back."""
    pal, keys = ramp

    def paint(face, w, h, frame=None):
        ys, xs = np.mgrid[0:h, 0:w]
        u, v = (xs + 0.5) / w * 2 - 1, (ys + 0.5) / h * 2 - 1
        r, turn = np.hypot(u, v), np.arctan2(v, u) / (2 * np.pi)
        spike = np.abs(((turn * rays + 0.13) % 1.0) - 0.5) * 2                # 0 on a ray, 1 between two
        long_ray = (np.floor(turn * rays + 0.13) % 2 == 0)
        reach = np.where(long_ray, 0.98, 0.62) * (1 - spike) ** 2.6 + 0.24     # the outline's radius: thin rays
        inside = reach - r
        value = np.clip(0.70 + (0.30 - r) * 1.3, 0.62, 1.0)
        thin = bust3.cell_rand(xs * 71 + ys * 197, 7) < np.clip(inside / 0.07, 0, 1) * 0.8 + 0.2
        return S.rgba(S.ramp(M3.stops(pal, keys), value), ((inside > 0) & thin).astype(np.float32))
    return paint


def flat_prop(pid):
    """A flat effect as a prop, in the pose it has when it is out. Returns (root, parts for the clip)."""
    spec = FLATS[pid]
    sc = S.Sculpt(light=(-0.50, 0.72, 0.48), noise_seed=5, noise_amp=0.0, spot=0.08, ao=0.0)
    root = Node("Root")
    rng = np.random.default_rng(spec["seed"][0])
    bits = []
    b = spec["bits"]
    # built at a wolf's flank whatever the copy, so that a block's baked light, and with it the texture, is the
    # prop's own; a higher copy is lifted once everything is painted (below)
    chest = CHEST
    for i in range(b["n"]):
        size = int(rng.integers(b["size"][0], b["size"][1] + 1))
        start = (float(rng.uniform(-10, 10)), chest + float(rng.uniform(-10, 12)), float(rng.uniform(-6, 12)))
        if b["material"] == "ice":
            material = ice(CHEST * 1.6, 40 + i, bias=0.02)
        else:
            pal, keys = PAINTS[b["material"]]
            material = M3.painted(pal, keys, contrast=1.1, bias=0.12, rim=keys[-1], rim_amt=0.5)
        n = sc.rounded(root, "Bit%d" % (i + 1), start, (size, size, size), bevel=0, p=10.0,
                       rot=q_mul(q_axis("y", float(rng.uniform(0, 90))), q_axis("x", float(rng.uniform(0, 60)))), material=material)
        bits.append(dict(name=n.name, start=start, half=size * 0.6))
    sc.finalize([root])
    # the drawings: quads that look along +Z, at the camera's side of the lane
    takes = [i for strip in spec["strips"] for i in strip]
    frames, (dx, dy) = book(spec["book"], takes)
    fh, fw = frames[0].shape[:2]
    k = spec["stretch"]
    strips, at = [], 0
    for j, strip in enumerate(spec["strips"]):
        mine = frames[at:at + len(strip)]
        at += len(strip)
        node = Node("Draw%d" % (j + 1), pivot=(dx * k, chest + dy * k, spec["front"]),
                    shape=Shape("quad", (fw, fh, 0), stretch=(k, k, 1), transparent=True, shading="fullbright", frames=len(strip),
                                painter=lambda face, w, h, frame=None, mine=mine: mine[frame if frame is not None else 0]))
        root.add(node)
        strips.append(dict(name=node.name, frames=len(strip)))
    f = spec["flash"]
    root.add(Node("Flash", pivot=(0, chest, spec["back"]),
                  shape=Shape("quad", (f["size"], f["size"], 0), stretch=(f["stretch"], f["stretch"], 1), transparent=True,
                              shading="fullbright", painter=flash_star(f["ramp"], f["rays"]))))
    for n in root.walk():
        if n.shape is not None:
            n.shape.shading = "fullbright"
    lift = spec["chest"] - CHEST
    if lift:
        for n in root.children:
            n.pivot = (n.pivot[0], n.pivot[1] + lift, n.pivot[2])
        for bit in bits:
            bit["start"] = (bit["start"][0], bit["start"][1] + lift, bit["start"][2])
    return root, strips, bits


def flat_clip(pid, strips, bits, stride):
    """A flat prop's one clip: every drawing at its frame, the flash thrown out behind and taken back, the blocks'
    flights. Every piece waits UNDER its place and is lifted by the first key."""
    spec = FLATS[pid]
    end = spec["end"]
    a = B.Anim(end, hold_last=True)
    rng = np.random.default_rng(FLATS[pid]["seed"][1])
    # the drawings, strip after strip
    t, switch = 0, []
    for st in strips:
        switch.append(spec["times"][t])
        t += st["frames"]
    switch.append(spec["ends"])
    t = 0
    for j, st in enumerate(strips):
        name, n = st["name"], st["frames"]
        a.pos(name, 0, (0, UNDER, 0), smooth=False)
        a.pos(name, end, (0, UNDER, 0), smooth=False)
        a.visible(name, 0, j == 0)
        if j:
            a.visible(name, switch[j], True)
        a.visible(name, switch[j + 1], False)
        for i in range(n):
            a.uv(name, spec["times"][t + i] if (t + i) else 0, 0, (n // 2 - i) * stride[name])
        t += n
    first = strips[0]["name"]                                   # the hit lands a little large and settles
    a.stretch(first, 0, (0.72, 0.72, 1), smooth=False)
    a.stretch(first, 2, (1.12, 1.12, 1), smooth=False)
    a.stretch(first, 5, (1, 1, 1))
    # the flash behind: out in two frames, a little too far, and gone. at: the frame it comes at, where the hit is
    # not the clip's first frame (a bite's jaws shut a moment after they show)
    last, at = spec["flash"]["frames"], spec["flash"].get("at", 0)
    a.pos("Flash", 0, (0, UNDER, 0), smooth=False)
    a.pos("Flash", end, (0, UNDER, 0), smooth=False)
    if at:
        a.visible("Flash", 0, False)
        a.visible("Flash", at, True)
    else:
        a.visible("Flash", 0, True)
    a.visible("Flash", at + last, False)
    a.stretch("Flash", at, (0.30, 0.30, 1), smooth=False)
    a.stretch("Flash", at + 2, (1.15, 1.15, 1), smooth=False)
    a.stretch("Flash", at + 4, (1, 1, 1), smooth=False)
    a.stretch("Flash", at + last, (0.35, 0.35, 1), smooth=False)
    # the blocks: out of the hit, down to the floor, and away
    b = spec["bits"]
    for bit in bits:
        box, t0 = bit["name"], b.get("at", 0) + 1 + int(rng.integers(0, 3))
        ang = rng.uniform(0, 2 * math.pi)
        push = np.array([math.cos(ang), math.sin(ang) * 0.7 + 0.45]) * rng.uniform(*b["speed"])
        keys = flight(bit["start"][1], push, rng.uniform(*b["up"]), bit["half"], rng.uniform(*b["spin"]), b["fall"] - 2 - t0)
        ax, bx = rng.uniform(0.4, 1.0) * rng.choice((-1, 1)), rng.uniform(0.3, 1.0) * rng.choice((-1, 1))
        a.visible(box, 0, False)
        a.visible(box, t0, True)
        a.visible(box, b["fall"] - 1, False)
        a.pos(box, 0, (0, 0, 0), smooth=False)
        a.rot(box, 0, B.QI, smooth=False)
        for f, off, turn in keys:
            a.pos(box, t0 + f, (float(off[0]), float(UNDER + off[1]), float(off[2])), smooth=False)
            a.rot(box, t0 + f, q_mul(q_axis("x", turn * ax), q_axis("z", turn * bx)), smooth=False)
        a.stretch(box, 0, (1, 1, 1), smooth=False)
        a.stretch(box, b["fall"] - 12, (1, 1, 1), smooth=False)
        a.stretch(box, b["fall"] - 3, (0.04, 0.04, 0.04))
    return a


def build_flat(pid):
    """(model, atlas, clip, nodes) of a flat prop, the model in its rest pose: every piece under the floor."""
    if pid in _BUILT:
        return _BUILT[pid]
    root, strips, bits = flat_prop(pid)
    atlas, w, h = B.pack_atlas([root], width=512)
    if h > 512:
        raise SystemExit("%s: the texture is %d px tall: a model's texture is 512 at most" % (pid, h))
    stride = {n.name: n.shape.frame_stride() for n in root.walk() if n.shape is not None and n.shape.frames > 1}
    clip = flat_clip(pid, strips, bits, stride)
    for n in root.children:
        n.pivot = (n.pivot[0], n.pivot[1] - UNDER, n.pivot[2])
    _BUILT[pid] = (B.to_json([root]), atlas, clip.to_json(), B.count_nodes([root]))
    return _BUILT[pid]


def reach(model, clip, frame):
    """How low and how high a posed model's shapes reach, in blocks."""
    ys = [v[1] for f in B.flatten(model, pose=B.sample_anim(clip, frame)) for v in f["verts"]]
    return (min(ys) / PX, max(ys) / PX) if ys else (0.0, 0.0)


def flats_sheet(path, frames=(1, 4, 9, 15, 24, 40)):
    w, h = 520, 380
    own = [pid for pid in FLATS if "of" not in FLATS[pid]]
    board = Image.new("RGB", (w * 3 + 16, len(own) * (h * 2 + 24)), (16, 18, 24))
    for row, pid in enumerate(own):
        model, atlas, clip, n = build_flat(pid)
        for i, f in enumerate(frames):
            img = moment(model, atlas, clip, f, -6, 14, size=(w, h), bloom=0.35)
            board.paste(img.convert("RGB"), ((i % 3) * (w + 8), row * (h * 2 + 24) + (i // 3) * (h + 8)))
        Image.fromarray(atlas, "RGBA").save(path.replace(".png", "_%s_texture.png" % FLATS[pid]["model"].lower()))
        print("%s: %d nodes, texture %s, clip %d frames, reach at frame 12 %s" % (pid, n, atlas.shape[1::-1], clip["duration"], reach(model, clip, 12)))
    board.save(path)


# ---------------------------------------------------------------- a hit fitted to what it lands on (a proof)
def hit_fit(box, pid, special=False):
    """Stage.hit for an eye square on to the lane, with stage.json's numbers: (scale, how far toward the camera, which
    copy of the prop) for a unit's box (nose, tail, half its width, its height, in blocks). One size for every
    ordinary unit (a smaller one gets it smaller, a special enemy larger), and the copy whose middle hangs nearest the
    unit's chest: Stage.scale, Stage.want, Stage.level. The game's eye sees most units from an angle, and the picture
    is turned to it (Stage.hit's other form); this sheet looks square on."""
    n = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "stage.json")))["hit"]
    scale = max(n["least"], min(n["special"] if special else n["most"], box[3] / FITS))
    want = (n["chest"] if box[3] > box[0] + box[1] else n["flank"]) * box[3]
    base = FLATS[pid].get("of", pid)
    copies = [v for v in FLATS if FLATS[v].get("of", v) == base]
    vid = min(copies, key=lambda v: (abs(FLATS[v]["chest"] / PX * scale - want), FLATS[v]["chest"]))
    return scale, max(0.0, box[2] + n["clear"] - FLATS[vid]["front"] / PX * scale), vid


def stand_in(box, upright):
    """A block figure that fills a unit's box, facing -X as an enemy does: four legs and a head for a beast, two legs,
    arms and a head for one that stands upright. Ours, and only as true as the box: it shows where a hit sits on a
    unit of that size, not what the unit looks like."""
    nose, tail, half, tall = (v * PX for v in box)
    long, wide, mid = nose + tail, 2 * half, (tail - nose) / 2

    def coat(top, low):
        def paint(face, w, h):
            img = np.zeros((h, w, 4), np.uint8)
            img[..., 3] = 255
            t = np.linspace(0, 1, h)[:, None]
            base = np.array(top, np.float32) * (1 - t) + np.array(low, np.float32) * t
            k = {"top": 1.18, "front": 1.0, "left": 0.9, "right": 0.74, "back": 0.7, "bottom": 0.5}[face]
            img[..., :3] = np.clip(base * k, 0, 255)[:, None, :]
            return img
        return paint
    fur, dark = coat((66, 68, 86), (34, 35, 48)), coat((44, 46, 60), (22, 22, 32))
    root = Node("StandIn")

    def box_at(name, x, y, z, sx, sy, sz, paint):
        root.add(Node(name, pivot=(x, y, z), shape=Shape("box", (max(2, int(sx)), max(2, int(sy)), max(2, int(sz))), painter=paint)))
    if upright:
        deep = min(long, 0.34 * PX)
        for i, z in enumerate((-0.16 * wide, 0.16 * wide)):
            box_at("Leg%d" % i, mid, 0.225 * tall, z, deep * 0.7, 0.45 * tall, 0.2 * wide, dark)
            box_at("Arm%d" % i, mid, 0.60 * tall, z * 2.6, deep * 0.6, 0.34 * tall, 0.16 * wide, dark)
        box_at("Body", mid, 0.615 * tall, 0, deep, 0.33 * tall, 0.6 * wide, fur)
        box_at("Head", mid - deep * 0.1, 0.89 * tall, 0, 0.2 * tall, 0.2 * tall, 0.2 * tall, fur)
    else:
        box_at("Body", mid + 0.04 * long, 0.55 * tall, 0, 0.62 * long, 0.38 * tall, 0.8 * wide, fur)
        box_at("Head", -nose + 0.12 * long, 0.80 * tall, 0, 0.24 * long, 0.36 * tall, 0.62 * wide, fur)
        for i, (x, z) in enumerate(((-0.24, 0.27), (-0.24, -0.27), (0.24, 0.27), (0.24, -0.27))):
            box_at("Leg%d" % i, mid + 0.04 * long + x * long, 0.19 * tall, z * wide, 0.09 * long, 0.38 * tall, 0.2 * wide, dark)
    atlas, _w, _h = B.pack_atlas([root], width=512)
    return B.to_json([root]), atlas


def fit_sheet(path):
    """Each hit on a wolf, a bear, the hero and a Trork Warrior, fitted as a fight fits it: a row a unit from the
    fight's side (the ice impact, the claw swipe), and a last row from three quarters, where the drawing in front and
    the flash behind can be told apart. Two columns, so that it reads on a phone."""
    from PIL import ImageDraw, ImageFont
    clips = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "clips.json")))
    who = [("Wolf", clips["units"]["Wolf"]["box"], False), ("Bear", clips["units"]["Bear"]["box"], False),
           ("the hero", clips["player"]["box"], True), ("Trork Warrior", clips["units"]["Trork Warrior"]["box"], True)]
    side, around = (-6, 14), (52, 24)
    cells = []
    for unit in who:
        cells += [("Rpg_Prop_Ice_Impact", 8, side, unit, None), ("Rpg_Prop_Claw_Swipe", 12, side, unit, None)]
    cells += [("Rpg_Prop_Ice_Impact", 3, around, who[0], "from three quarters: the drawing in front"),
              ("Rpg_Prop_Ice_Impact", 3, around, who[1], "and the flash behind, on a Bear")]
    w, h, cols = 430, 330, 2
    rows = (len(cells) + cols - 1) // cols
    board = Image.new("RGB", (w * cols + 8 * (cols - 1), h * rows + 8 * (rows - 1)), (16, 18, 24))
    pen, font = ImageDraw.Draw(board), ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 17)
    names = {"Rpg_Prop_Ice_Impact": "ice impact", "Rpg_Prop_Claw_Swipe": "claw swipe"}
    ground, g_atlas = lawn()
    for i, (pid, frame, (az, el), (name, box, upright), words) in enumerate(cells):
        scale, out, vid = hit_fit(box, pid)
        model, atlas, clip, _n = build_flat(vid)
        figure, f_atlas = stand_in(box, upright)
        faces = B.flatten(model, pose=B.sample_anim(clip, frame), texture_id=0)
        for f in faces:
            # over the middle of the unit's box (Stage.middle; the figure faces -X, so its middle is at (tail - nose) / 2)
            f["verts"] = np.asarray(f["verts"], np.float64) * scale + np.array(((box[1] - box[0]) / 2 * PX - ink_lean(pid) * scale * PX, 0.0, out * PX))
        faces += B.flatten(ground, texture_id=1) + B.flatten(figure, texture_id=2)
        span, fov, look = 400.0, 20.0, (0, 70, 0)
        dist = span / 2 / math.tan(math.radians(fov) / 2)
        a, e = math.radians(az), math.radians(el)
        eye = (look[0] + dist * math.sin(a) * math.cos(e), look[1] + dist * math.sin(e), look[2] + dist * math.cos(a) * math.cos(e))
        img = B.render(faces, [atlas, g_atlas, f_atlas], eye, look, size=(w, h), fov=fov, ssaa=2, flat_light=0.97, bloom=0.35,
                       bg_top=(120, 176, 232), bg_bottom=(168, 206, 236))
        x, y = (i % cols) * (w + 8), (i // cols) * (h + 8)
        board.paste(img.convert("RGB"), (x, y))
        up = FLATS[vid]["chest"] / PX * scale
        label = words or "%s, on %s: its middle %.2f up%s" % (names[pid], name if name.startswith("the") else ("a " + name), up,
                                                              "" if abs(scale - 1) < 0.005 else ", %.2f times its size" % scale)
        pen.text((x + 9, y + 7), label, font=font, fill=(18, 22, 34))
        if i % cols == 0 and words is None:
            print("%-14s box %s: scale %.2f, %s, %.2f blocks toward the camera, its middle %.2f up (%.0f%% of its height)"
                  % (name, box, scale, vid, out, up, 100 * up / box[3]))
    board.save(path)
    print(path)


def ink_lean(pid):
    """Where the middle of a flat prop's ink lies from its place, along the model's +X, in blocks: every drawing's
    texels, counted for as many frames as the drawing shows. The claw's three marks lean 0.22 to one side of their
    drawing; a fight stands the prop that much to the other side (Stage.hit), so the marks are on what they hit."""
    spec = FLATS[pid]
    takes = [i for strip in spec["strips"] for i in strip]
    frames, (dx, _dy) = book(spec["book"], takes)
    times = list(spec["times"]) + [spec["ends"]]
    fw = frames[0].shape[1]
    total = moment = 0.0
    for i, f in enumerate(frames):
        xs = np.nonzero(f[..., 3] > 0)[1]
        if len(xs) == 0:
            continue
        weight = len(xs) * (times[i + 1] - times[i])
        total += weight
        moment += weight * ((xs + 0.5).mean() - fw / 2 + dx) * spec["stretch"] / PX
    return round(moment / total, 2) + 0.0


def export_flats(props):
    common = os.path.join(REPO, "assets", "Common", "Items", "FragmentRPG", "Props")
    models = os.path.join(REPO, "assets", "Server", "Models")
    for pid, spec in FLATS.items():
        model, atlas, clip, n = build_flat(pid)
        name = spec["model"]
        os.makedirs(os.path.join(common, "Animations", name), exist_ok=True)
        json.dump(model, open(os.path.join(common, name + ".blockymodel"), "w"))
        # a higher copy has its prop's texture, texel for texel (the same shapes, hung higher): it shows that file
        texture = name
        if "of" in spec:
            if not np.array_equal(atlas, build_flat(spec["of"])[1]):
                raise SystemExit("%s: its texture is not its prop's" % pid)
            texture = FLATS[spec["of"]]["model"]
        else:
            tex = atlas.copy()
            tex[..., 3] = np.where(tex[..., 3] >= 128, 255, 0)
            Image.fromarray(tex, "RGBA").save(os.path.join(common, name + "_Texture.png"))
        json.dump(clip, open(os.path.join(common, "Animations", name, "Play.blockyanim"), "w"))
        shown = spec["ends"] // 2
        low, high = reach(model, clip, shown)
        fw = FLATS[pid]["flash"]["size"] * FLATS[pid]["flash"]["stretch"] / PX
        asset = {
            "Model": "Items/FragmentRPG/Props/%s.blockymodel" % name,
            "Texture": "Items/FragmentRPG/Props/%s_Texture.png" % texture,
            "EyeHeight": 0.9,
            "MinScale": 1.0,
            "MaxScale": 1.0,
            "HitBox": {"Min": {"X": round(-fw / 2, 2), "Y": 0.0, "Z": -0.6}, "Max": {"X": round(fw / 2, 2), "Y": round(max(high, spec["chest"] / PX + fw / 2) + 0.1, 2), "Z": 0.6}},
            # no light of its own, and no blending: an animation of a model asset
            # blends in from the rest pose over 0.2 s unless it says otherwise (0.7.7: ModelAsset.Animation, read with
            # javap), and a flat prop's rest pose is under the floor: 0.1.14 showed each drawing rise through the lawn
            # for its first fifth of a second (Dec 4). 141 of the game's own animations say 0.
            "AnimationSets": {"Play": {"Animations": [{"Animation": "Items/FragmentRPG/Props/Animations/%s/Play.blockyanim" % name,
                                                        "Looping": False, "BlendingDuration": 0}]}},
        }
        with open(os.path.join(models, pid + ".json"), "w") as f:
            json.dump(asset, f, indent=2)
            f.write("\n")
        props[pid] = {"what": spec["what"], "clip": "Play", "ms": int(round(spec["end"] * 1000 / 60)), "breakMs": int(round(spec["ends"] * 1000 / 60)),
                      "wide": round(fw, 2), "deep": round((spec["front"] - spec["back"]) / PX, 2), "tall": round(high, 2), "ground": False,
                      "fits": FITS, "front": round(spec["front"] / PX, 3), "lean": ink_lean(pid), "chest": round(spec["chest"] / PX, 3)}
        if "of" in spec:
            props[pid]["of"] = spec["of"]
        if spec.get("lamp"):
            props[pid]["lamp"] = [dict(ms=int(round(f * 1000 / 60)), color=c, radius=r) if c else dict(ms=int(round(f * 1000 / 60))) for f, c, r in spec["lamp"]]
        print("%s: %d nodes, texture %s, Play %d frames" % (pid, n, atlas.shape[1::-1], clip["duration"]))


# ---------------------------------------------------------------- the pack
# What plays with a prop's two beats when it is dressed: a particle system of ours (tools/fx_rpg.py) at its feet and one
# of the game's sounds. The sounds' names were read from Assets.zip of 0.7.7 (Dec 4): a frost golem's slam for the
# eruption, an ice block breaking for the break.
BEATS = {"erupt": {"system": "Rpg_Trial_SpikesErupt", "sound": "SFX_Golem_Frost_Slam_Impact"},
         "break": {"system": "Rpg_Trial_SpikesBreak", "sound": "SFX_Ice_Break"}}

PROPS = {
    # the model asset's id -> its model file, a light of its own, and what it is
    "Rpg_Trial_Spikes": dict(model="Ice_Spikes", light=None,
                             what="Ice spikes in blocks, lit as the world is lit."),
    "Rpg_Trial_Spikes_Glow": dict(model="Ice_Spikes_Glow", light={"Color": "#28c", "Radius": 4},
                                  what="The same spikes making their own light: as bright by night, and they light what stands near."),
}


def export():
    model, glow, atlas, clip, n = build()
    common = os.path.join(REPO, "assets", "Common", "Items", "FragmentRPG", "Props")
    os.makedirs(os.path.join(common, "Animations", "Ice_Spikes"), exist_ok=True)
    json.dump(model, open(os.path.join(common, "Ice_Spikes.blockymodel"), "w"))
    json.dump(glow, open(os.path.join(common, "Ice_Spikes_Glow.blockymodel"), "w"))
    # the game cuts a model's texture at half alpha: every texel is whole or absent
    tex = atlas.copy()
    tex[..., 3] = np.where(tex[..., 3] >= 128, 255, 0)
    Image.fromarray(tex, "RGBA").save(os.path.join(common, "Ice_Spikes_Texture.png"))
    json.dump(clip, open(os.path.join(common, "Animations", "Ice_Spikes", "Erupt.blockyanim"), "w"))
    xs = [s[1] for s in SPIKES]
    zs = [s[2] for s in SPIKES]
    top = max(s[3] for s in SPIKES)
    models = os.path.join(REPO, "assets", "Server", "Models")
    os.makedirs(models, exist_ok=True)
    props = {"about": "Effect props: a model of ours stood under a target, with one clip that is its whole life. Written by "
                      "design/render/prop3.py; never by hand. clip: the animation set to play; ms: its length; breakMs: when it "
                      "breaks (a flat prop's: when its drawing ends); wide, deep and tall: its size in blocks when it is out; "
                      "ground: it stands on the floor (a flat prop hangs at a chest's height); fits, front and lean, a "
                      "flat prop's: the height of the unit it was drawn for (a unit shorter than that gets it smaller and a "
                      "special enemy larger; everyone else gets it as it is), how far in front of its place its drawing "
                      "hangs, in blocks (a wider target has it stood that much nearer the camera), and where the middle "
                      "of its ink lies to one side of its place (it is stood that much to the other side); chest: how "
                      "high its middle hangs, in blocks, and of: the prop this one is a higher copy of (a fight takes "
                      "the copy whose middle is nearest its target's chest; look.json names the prop, never a copy); "
                      "lamp, which no prop of a fight has since Dec 5 and a trial may: the light the server puts on the "
                      "prop while its clip plays, in steps (ms from the clip's start, a colour of three levels 0 to f, "
                      "a radius in blocks; a step with no colour puts it out); erupt and break: the particle system of "
                      "ours and the game's sound "
                      "that play with each beat when the prop is dressed. A trial (Rpg_Trial_) is in no fight; look.json "
                      "names the others where a hit lands."}
    for name, p in PROPS.items():
        asset = {
            "Model": "Items/FragmentRPG/Props/%s.blockymodel" % p["model"],
            "Texture": "Items/FragmentRPG/Props/Ice_Spikes_Texture.png",
            "EyeHeight": 0.5,
            "MinScale": 1.0,
            "MaxScale": 1.0,
            "HitBox": {"Min": {"X": round((min(xs) - 16) / PX, 2), "Y": 0.0, "Z": round((min(zs) - 16) / PX, 2)},
                       "Max": {"X": round((max(xs) + 16) / PX, 2), "Y": round(top * OVER / PX, 2), "Z": round((max(zs) + 16) / PX, 2)}},
        }
        if p["light"]:
            asset["Light"] = p["light"]
        asset["AnimationSets"] = {"Erupt": {"Animations": [{"Animation": "Items/FragmentRPG/Props/Animations/Ice_Spikes/Erupt.blockyanim", "Looping": False}]}}
        with open(os.path.join(models, name + ".json"), "w") as f:
            json.dump(asset, f, indent=2)
            f.write("\n")
        props[name] = {"what": p["what"], "clip": "Erupt", "ms": int(round(END * 1000 / 60)), "breakMs": int(round(BREAK * 1000 / 60)),
                       "wide": round((max(xs) - min(xs) + 32) / PX, 2), "deep": round((max(zs) - min(zs) + 32) / PX, 2), "tall": round(top / PX, 2),
                       "ground": True, "erupt": BEATS["erupt"], "break": BEATS["break"]}
    export_flats(props)
    with open(os.path.join(REPO, "src", "main", "resources", "rpg", "props.json"), "w") as f:
        json.dump(props, f, indent=1)
        f.write("\n")
    print("Ice_Spikes: %d nodes, texture %s, Erupt %d frames; %d model assets and props.json written" % (n, atlas.shape[1::-1], clip["duration"], len(PROPS)))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "export" in sys.argv[1:]:
        export()
    elif "flats" in sys.argv[1:]:
        flats_sheet(OUT + "prop_flats.png")
    elif "fit" in sys.argv[1:]:
        fit_sheet(OUT + "prop_fit.png")
    elif "film" in sys.argv[1:]:
        film(OUT + "prop_ice_spikes.gif")
    else:
        sheet(OUT + "prop_ice_spikes.png")
