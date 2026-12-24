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
python3 prop3.py flats [names]  prop_flats.png: each flat prop's clip in six moments, as the fight's own eye sees it
python3 prop3.py fit        prop_fit.png: each hit on block figures the size of a wolf, a bear, the hero, a Trork Warrior
                            and an Aberrant Brute, scaled and hung as a fight hangs it (Stage.hit, stage.json's numbers)
python3 prop3.py film       out/p3/prop_ice_spikes.gif: the clip from the fight's side
python3 prop3.py export     the pack's files: assets/Common/Items/FragmentRPG/Props/Ice_Spikes[_Glow].blockymodel,
                            its texture and Animations/Ice_Spikes/Erupt.blockyanim, assets/Server/Models/
                            Rpg_Trial_Spikes[_Glow].json; the flat props the same way (Rpg_Prop_<Name>, and
                            Rpg_Prop_<Name>_L, the same blow struck from the other side); and
                            src/main/resources/rpg/props.json (what the plugin needs to know of each prop). None of
                            them is edited by hand.

The pictures go to PROP3_OUT if that is set.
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

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import fx_draw as D                             # noqa: E402  (the landings' paints)

OUT = os.environ.get("PROP3_OUT", "/home/claude/render/out/p3/")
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


def flight(start, out, up, half, spin, frames, floor=0.0):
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
        if start + pos[1] <= floor + half:
            pos[1] = floor + half - start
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
STEEL = S.pal(s0="2b3046", s1="4d5673", s2="7f8aa8", s3="b3bfd8", s4="dbe3f0", s5="f3f6fb")
STEEL_KEYS = ("s0", "s1", "s2", "s3", "s4", "s5")
BONE = S.pal(b0="2e1c0e", b1="5e3d1c", b2="96682e", b3="cfa456", b4="f0d898", b5="fff3d0")
BONE_KEYS = ("b0", "b1", "b2", "b3", "b4", "b5")
ARC = S.pal(a0="1c0f3a", a1="3b1d78", a2="6a2fc0", a3="a24bf0", a4="d48cff", a5="f1d6ff")
ARC_KEYS = ("a0", "a1", "a2", "a3", "a4", "a5")


def ramp_of(tones):
    """One of tools/fx_draw.py's paints as this file's materials take one (its six tones under white)."""
    pal = S.pal(**{"t%d" % i: c.lstrip("#") for i, c in enumerate(tones[:6])})
    return pal, tuple("t%d" % i for i in range(6))


PAINTS = {"hot": (HOT, HOT_KEYS), "steel": (STEEL, STEEL_KEYS), "bone": (BONE, BONE_KEYS), "arc": (ARC, ARC_KEYS),
          "dust": ramp_of(D.DUST), "stone": ramp_of(D.STONE), "storm": ramp_of(D.STORM), "light": ramp_of(D.LIGHT), "gold": ramp_of(D.GOLD)}

# The unit a flat prop is drawn for is a wolf, and how tall that is comes from the world's own table (clips.json: a
# unit's box is nose, tail, half its width, its height): a fight scales the prop by its target's height over this,
# never past its own size but on a special enemy (Stage.scale).
FITS = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "clips.json")))["units"]["Wolf"]["box"][3]

# Where a flat prop's middle hangs in its model, in texels above the model's own floor. Until 0.5.7 the model stood on
# the lawn and each prop came in three heights (58, 77, 99); since Dec 21 a fight lifts or sinks the whole model until
# this point is where the hit is wanted, to the inch, on any creature (Stage.hit). It is low enough that the model's own
# floor is always lifted, never sunk: the world lights a model by the place it stands at, and a place in the ground is dark.
CHEST = 58
# Where its blocks fall to, in texels from the model's floor: the lawn under the tallest ordinary target. On everybody else
# that is a little under the lawn, and a block goes into the ground; it never lies in the air.
FLOOR = -76
# How far a flat prop leans back, in degrees. The fight's eye looks down 33 degrees (stage.json camera.columns; 28 to 37
# to the units at the ends of the ranks): a drawing that stands upright is seen a sixth shorter than it is drawn, and
# one hung in front of a body is seen lower on it. Leaning, it faces the eye, and the flash is behind it along the line
# the eye looks.
TILT = 30
UNDER = 300                                 # how far under its place each piece waits: more than a hit on the tallest creature
                                            # stands above the floor, its own half height with it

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
# The flash behind is a star a little larger than the target, no more: at twice this stretch (0.1.14 and 0.1.15) its
# rays were four blocks across for the hit's first tenth of a second, a blaze that hid the drawing it was there to
# set off, and behind a claw swipe it read as an explosion (0.1.15, Dec 4, once the drawing stood where it should).
# round: a soft round of light instead of a star, for what is not a blow.
#
# A landing of tools/fx_draw.py (Dec 21) names its book only: its times, its end and its own middle are the drawing's
# (tools/fx_rpg.json), it is laid at 32 px a block (the density of the world's own blocks), and its strips are cut to
# fit. twin: a blow that comes from one side has a second model, the same the other way round, for the enemies' blows.
FLATS = {
    "Rpg_Prop_Ice_Impact": dict(
        model="Ice_Impact", seed=(115, 181), book="Trial_FrostBurst", strips=[[0, 1, 2, 3], [4, 5, 6, 7]],
        times=[0, 3, 6, 9, 13, 17, 22, 28], ends=36, stretch=1.25, front=30, back=-82,
        flash=dict(size=108, stretch=1.3, ramp=(P, ICE), rays=12, frames=7),
        bits=dict(n=7, size=(6, 11), material="ice", speed=(1.5, 3.3), up=(1.4, 4.0), spin=(10, 20), fall=44),
        end=50,
        what="What ice lands as: the ice burst's first eight drawings in front of the target, a flash behind it "
             "and seven blocks of ice that fly and land."),
    "Rpg_Prop_Claw_Swipe": dict(
        model="Claw_Swipe", seed=(108, 170), book="Trial_Claw", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 4, 6, 8, 10, 12, 14, 16, 18, 22, 26, 30, 34, 38, 42, 46], ends=52, stretch=2.0, front=30, back=-82,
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
        times=[0, 2, 4, 7, 10, 13, 16, 19, 22, 26, 30, 34, 38, 42, 46, 49], ends=52, stretch=2.0, front=30, back=-82,
        flash=dict(size=84, stretch=1.25, ramp=(HOT, HOT_KEYS), rays=10, frames=6, at=3),
        bits=dict(n=5, size=(3, 5), material="hot", speed=(1.6, 3.2), up=(0.8, 2.8), spin=(14, 26), fall=34, at=4),
        end=56,
        what="What a wolf's Bite lands as: two jaws of fangs snap shut in front of the target, a warm flash behind "
             "it at the snap, five sparks, and an oval of tooth marks left for a moment."),
    # Dec 6, step 2 of the order Angel took on Dec 5: the hits that landed as one of the game's particle systems. Two
    # of the four are here still, the fire burst and the arcane hit he called "100x better"; the slash and the arrow
    # were drawn again on Dec 21 (below).
    "Rpg_Prop_Fire_Burst": dict(
        model="Fire_Burst", seed=(137, 211), book="Trial_FireBurst", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52], ends=56, stretch=1.8, front=30, back=-82,
        flash=dict(size=96, stretch=1.3, ramp=(HOT, HOT_KEYS), rays=12, frames=7),
        bits=dict(n=7, size=(3, 6), material="hot", speed=(2.0, 3.8), up=(1.2, 3.4), spin=(14, 26), fall=42, at=6),
        end=60,
        what="What fire lands as: a white point, a sun, a ball of flame that swells and hollows into a "
             "ring of flame, torn into clumps that cool to red; a warm flash behind it and seven embers that fly."),
    "Rpg_Prop_Arcane_Hit": dict(
        model="Arcane_Hit", seed=(163, 233), book="Trial_ArcaneHit", strips=[[0, 1, 2, 3, 4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]],
        times=[0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52], ends=56, stretch=1.92, front=30, back=-82,
        flash=dict(size=84, stretch=1.3, ramp=(ARC, ARC_KEYS), rays=8, frames=6),
        bits=dict(n=6, size=(3, 5), material="arc", speed=(1.6, 3.2), up=(1.0, 3.0), spin=(12, 22), fall=40, at=4),
        end=60,
        what="What an arcane blow lands as: a star that swells into a disc of light in a ring of six runes, the "
             "light opening into rays while the ring widens, turns and breaks into arcs; a violet flash behind it "
             "and six motes."),
    # Dec 21, the art pass's second look: every blow lands as something of its own (tools/fx_draw.py).
    "Rpg_Prop_Blade_Slash": dict(
        model="Blade_Slash", seed=(149, 223), book="Trial_Blade_Slash", twin=True, front=30, back=-82,
        flash=dict(size=84, stretch=1.25, ramp=PAINTS["steel"], rays=8, frames=6, at=2),
        bits=dict(n=5, size=(2, 4), material="hot", speed=(1.8, 3.4), up=(0.6, 2.4), spin=(14, 26), fall=30, at=4),
        what="What a blade lands as: one pale crescent sweeps down across the target, white on its leading edge, breaks into "
             "slivers, and the cut it made glows on the body and cools; a pale flash behind and five sparks."),
    "Rpg_Prop_Blunt_Blow": dict(
        model="Blunt_Blow", seed=(151, 227), book="Trial_Blunt_Blow", twin=True, front=30, back=-82,
        flash=dict(size=84, stretch=1.25, ramp=PAINTS["dust"], rays=8, frames=6, at=1),
        bits=dict(n=6, size=(3, 6), material="dust", speed=(1.8, 3.4), up=(1.2, 3.2), spin=(12, 24), fall=36, at=2),
        what="What a club, a mace or a fist lands as: a dark star, a white one, a bent wave that jumps ahead of the blow and a "
             "ring of dust that rolls out and settles; six chips."),
    "Rpg_Prop_Arrow_Hit": dict(
        model="Arrow_Hit", seed=(157, 229), book="Trial_Arrow_Strike", twin=True, front=30, back=-82,
        flash=dict(size=64, stretch=1.2, ramp=PAINTS["bone"], rays=8, frames=5),
        bits=dict(n=4, size=(2, 4), material="bone", speed=(1.6, 3.0), up=(0.8, 2.6), spin=(16, 28), fall=30, at=2),
        arrow=dict(stays=58), end=76,
        what="What an arrow lands as: a hard star, two rings that jump back along the shaft, splinters; and the arrow itself, in "
             "blocks, that stands quivering in the body for a second before it drops."),
    "Rpg_Prop_Earth_Hit": dict(
        model="Earth_Hit", seed=(167, 239), book="Trial_Earth_Hit", front=30, back=-82,
        flash=dict(size=100, stretch=1.3, ramp=PAINTS["hot"], rays=9, frames=6, at=1),
        bits=dict(n=8, size=(6, 11), material="stone", speed=(1.6, 3.4), up=(1.4, 4.0), spin=(10, 20), fall=44, at=1),
        what="What earth lands as: a boulder that goes white along its cracks and flies apart in chips, dust rolling out behind "
             "them; glowing cracks stay on the body and dull; eight stones."),
    "Rpg_Prop_Storm_Hit": dict(
        model="Storm_Hit", seed=(173, 241), book="Trial_Storm_Hit", front=30, back=-82,
        flash=dict(size=100, stretch=1.3, ramp=PAINTS["storm"], rays=7, frames=6, at=4),
        bits=dict(n=5, size=(2, 4), material="storm", speed=(2.2, 4.0), up=(1.0, 3.0), spin=(16, 30), fall=28, at=5),
        what="What the storm lands as: lightning forks down, goes dark, forks another way; two blades of wind run round the "
             "target; small arcs crackle on and off where it stood."),
    "Rpg_Prop_Light_Hit": dict(
        model="Light_Hit", seed=(179, 251), book="Trial_Light_Hit", front=30, back=-82,
        flash=dict(size=84, stretch=1.25, ramp=PAINTS["light"], rays=0, frames=16, at=2, round=True), bits=None,
        what="What light lands as: a shaft from above, and where it touches a flower of light with round petals opens, drifts "
             "apart, and leaves motes that go on rising."),
    # laid over a landing, or in its place
    "Rpg_Prop_Crit": dict(
        model="Crit", seed=(181, 257), book="Trial_Crit", twin=True, front=38, back=-82,
        flash=None,
        bits=dict(n=7, size=(3, 6), material="gold", speed=(2.2, 4.2), up=(1.4, 3.8), spin=(16, 30), fall=42, at=8),
        what="What a critical lays over its blow's own landing: a dark lens, a long white-gold star, and the star cut in two, its "
             "halves sliding apart and breaking into shards, a crimson line between them."),
    "Rpg_Prop_Kill": dict(
        model="Kill", seed=(191, 263), book="Trial_Kill", front=34, back=-82, flash=None, bits=None,
        what="What the blow that ends a life lays over its landing: dashes close in from outside and meet in one cold point, and a "
             "small wisp climbs out of it, swaying, and goes out above the head."),
    "Rpg_Prop_Swish": dict(
        model="Swish", seed=(193, 269), book="Trial_Swish", twin=True, front=34, back=-82, flash=None, bits=None,
        what="What a miss is: three ribbons of air go by the body and on."),
    "Rpg_Prop_Guard_Round": dict(
        model="Guard_Round", seed=(197, 271), book="Trial_Guard_Round", front=36, back=-82,
        flash=dict(size=92, stretch=1.3, ramp=PAINTS["steel"], rays=0, frames=12, round=True), bits=None,
        what="What a guard answers with: eight rounded plates of light open in a ring before the body, hold while a ripple "
             "crosses them, and close. Nothing flies off."),
}


def book(name, take):
    """The pack's flipbook as a model can show it: the frames taken, cut at half alpha (a model's texel is whole or
    absent, so the faint haze round each drawing goes: the client's bloom is the model's haze), cropped to what
    they use. Returns (frames, (dx, dy)): how far the crop's middle lies from the effect's own (the frame's, unless
    the drawing names another), in texels, y up."""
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
    mid = cuts.get("mid", [0, 0])
    return [f[y0:y1, x0:x1] for f in frames], ((x0 + x1) / 2 - w / 2 - mid[0], h / 2 - (y0 + y1) / 2 - mid[1])


def settle(flats):
    """What an entry leaves to its drawing: the times, the end, the density, and strips that fit a model's texture."""
    cuts = json.load(open(os.path.join(REPO, "tools", "fx_rpg.json")))
    for spec in flats.values():
        c = cuts[spec["book"]]
        if "times" not in spec:
            spec.update(times=c["times"], ends=c["ends"], stretch=2.0, pop=False)
            frames, _ = book(spec["book"], range(c["frames"]))
            rows = 512 // frames[0].shape[0]                                    # drawings one above another in a strip
            need = -(-c["frames"] // rows)
            rows = -(-c["frames"] // need)
            spec["strips"] = [list(range(i, min(i + rows, c["frames"]))) for i in range(0, c["frames"], rows)]
        spec.setdefault("end", spec["ends"] + 4)
        spec.setdefault("pop", True)
        spec.setdefault("twin", False)
    return flats


settle(FLATS)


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


def flash_round(ramp):
    """A soft round of light for what is no blow: three rings of one colour, paler inward, its rim thinned."""
    pal, keys = ramp

    def paint(face, w, h, frame=None):
        ys, xs = np.mgrid[0:h, 0:w]
        r = np.hypot((xs + 0.5) / w * 2 - 1, (ys + 0.5) / h * 2 - 1)
        value = np.where(r < 0.46, 0.98, np.where(r < 0.72, 0.84, 0.68))
        thin = bust3.cell_rand(xs * 71 + ys * 197, 7) < np.clip((0.98 - r) / 0.24, 0, 1)
        return S.rgba(S.ramp(M3.stops(pal, keys), value), ((r < 0.98) & thin).astype(np.float32))
    return paint


def leaned(up):
    """A step up a flat prop's own plane, in the model's: up and away from the eye."""
    a = math.radians(TILT)
    return up * math.cos(a), -up * math.sin(a)


def stuck_arrow(root):
    """The arrow that stays in what it hit: a shaft with its vanes, its point inside the body, the rest leaning back the
    way it came and toward the eye. Built along +Z from the point, then turned."""
    def grain(top, side, dark):
        def paint(face, w, h, frame=None):
            img = np.zeros((h, w, 4), np.uint8)
            img[..., 3] = 255
            c = {"top": top, "left": side, "right": dark, "front": top, "back": dark, "bottom": dark}[face]
            img[..., :3] = c
            img[:, ::7, :3] = np.array(c) * 0.86
            return img
        return paint

    def vane(face, w, h, frame=None):
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 3] = 255
        img[..., :3] = (246, 238, 220)
        img[:, ::3, :3] = (214, 198, 170)
        if w > h or face in ("top", "bottom", "left", "right"):
            img[-3:, :, :3] = (196, 62, 44)
        return img
    d = np.array([-0.80, 0.30, 0.55])
    d /= np.linalg.norm(d)
    yaw, pitch = math.degrees(math.atan2(d[0], d[2])), -math.degrees(math.asin(d[1]))
    turn = q_mul(q_axis("y", yaw), q_axis("x", pitch))
    # its point: in the body, behind the drawing's middle along the line the eye looks
    deep, a = 46.0, math.radians(TILT)
    tip = (2.0, CHEST - deep * math.sin(a), 30 - deep * math.cos(a))
    arrow = Node("Arrow", pivot=tip, rot=turn)
    root.add(arrow)
    arrow.add(Node("Shaft", pivot=(0, 0, 0), shape=Shape("box", (5, 5, 74), offset=(0, 0, 37), painter=grain((222, 176, 108), (176, 124, 66), (124, 82, 42)))))
    arrow.add(Node("VaneA", pivot=(0, 0, 0), shape=Shape("box", (17, 2, 18), offset=(0, 0, 64), painter=vane)))
    arrow.add(Node("VaneB", pivot=(0, 0, 0), shape=Shape("box", (2, 17, 18), offset=(0, 0, 64), painter=vane)))
    return dict(name="Arrow", parts=("Shaft", "VaneA", "VaneB"), along=d)


def flat_prop(pid):
    """A flat effect as a prop, in the pose it has when it is out. Returns (root, parts for the clip)."""
    spec = FLATS[pid]
    sc = S.Sculpt(light=(-0.50, 0.72, 0.48), noise_seed=5, noise_amp=0.0, spot=0.08, ao=0.0)
    root = Node("Root")
    rng = np.random.default_rng(spec["seed"][0])
    bits = []
    b = spec["bits"]
    for i in range(b["n"] if b else 0):
        size = int(rng.integers(b["size"][0], b["size"][1] + 1))
        start = (float(rng.uniform(-10, 10)), CHEST + float(rng.uniform(-10, 12)), float(rng.uniform(-6, 12)))
        if b["material"] == "ice":
            material = ice(CHEST * 1.6, 40 + i, bias=0.02)
        else:
            pal, keys = PAINTS[b["material"]]
            material = M3.painted(pal, keys, contrast=1.1, bias=0.12, rim=keys[-1], rim_amt=0.5)
        n = sc.rounded(root, "Bit%d" % (i + 1), start, (size, size, size), bevel=0, p=10.0,
                       rot=q_mul(q_axis("y", float(rng.uniform(0, 90))), q_axis("x", float(rng.uniform(0, 60)))), material=material)
        bits.append(dict(name=n.name, start=start, half=size * 0.6))
    sc.finalize([root])
    # the drawings: quads at the camera's side of the lane, leaning back to face the eye
    takes = [i for strip in spec["strips"] for i in strip]
    frames, (dx, dy) = book(spec["book"], takes)
    fh, fw = frames[0].shape[:2]
    k = spec["stretch"]
    lean = q_axis("x", -TILT)
    up, back = leaned(dy * k)
    strips, at = [], 0
    for j, strip in enumerate(spec["strips"]):
        mine = frames[at:at + len(strip)]
        at += len(strip)
        node = Node("Draw%d" % (j + 1), pivot=(dx * k, CHEST + up, spec["front"] + back), rot=lean,
                    shape=Shape("quad", (fw, fh, 0), stretch=(k, k, 1), transparent=True, shading="fullbright", frames=len(strip),
                                painter=lambda face, w, h, frame=None, mine=mine: mine[frame if frame is not None else 0]))
        root.add(node)
        strips.append(dict(name=node.name, frames=len(strip)))
    f = spec["flash"]
    if f:
        # behind the drawing along the line the eye looks: lower as well as farther
        a, deep = math.radians(TILT), spec["front"] - spec["back"]
        root.add(Node("Flash", pivot=(0, CHEST - deep * math.sin(a), spec["front"] - deep * math.cos(a)), rot=lean,
                      shape=Shape("quad", (f["size"], f["size"], 0), stretch=(f["stretch"], f["stretch"], 1), transparent=True,
                                  shading="fullbright", painter=flash_round(f["ramp"]) if f.get("round") else flash_star(f["ramp"], f["rays"]))))
    for n in root.walk():
        if n.shape is not None:
            n.shape.shading = "fullbright"
    arrow = None
    if spec.get("arrow"):                                      # it has a body: it is lit as the world is lit
        arrow = stuck_arrow(root)
    return root, strips, bits, arrow


def flat_clip(pid, strips, bits, stride, arrow=None):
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
            a.uv(name, spec["times"][t + i] if (t + i) else 0, 0, (n // 2 - i) * stride.get(name, 0))
        t += n
    if spec["pop"]:                                             # the hit lands a little large and settles
        first = strips[0]["name"]
        a.stretch(first, 0, (0.72, 0.72, 1), smooth=False)
        a.stretch(first, 2, (1.12, 1.12, 1), smooth=False)
        a.stretch(first, 5, (1, 1, 1))
    # the flash behind: out in two frames, a little too far, and gone. at: the frame it comes at, where the hit is
    # not the clip's first frame (a bite's jaws shut a moment after they show)
    if spec["flash"]:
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
        if spec["flash"].get("round"):                          # it swells and draws in, and does not jump
            a.stretch("Flash", at + 4, (1.05, 1.05, 1))
            a.stretch("Flash", at + last, (0.30, 0.30, 1))
        else:
            a.stretch("Flash", at + 2, (1.15, 1.15, 1), smooth=False)
            a.stretch("Flash", at + 4, (1, 1, 1), smooth=False)
            a.stretch("Flash", at + last, (0.35, 0.35, 1), smooth=False)
    # the blocks: out of the hit, down to the floor, and away
    b = spec["bits"]
    for bit in bits:
        box, t0 = bit["name"], b.get("at", 0) + 1 + int(rng.integers(0, 3))
        ang = rng.uniform(0, 2 * math.pi)
        push = np.array([math.cos(ang), math.sin(ang) * 0.7 + 0.45]) * rng.uniform(*b["speed"])
        keys = flight(bit["start"][1], push, rng.uniform(*b["up"]), bit["half"], rng.uniform(*b["spin"]), b["fall"] - 2 - t0, FLOOR)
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
    if arrow:
        # it goes in, quivers, stands, works loose and drops
        name, d, stays = arrow["name"], arrow["along"], spec["arrow"]["stays"]
        for part in arrow["parts"]:
            a.visible(part, 0, True)
            a.visible(part, stays + 14, False)
            a.stretch(part, stays + 4, (1, 1, 1), smooth=False)
            a.stretch(part, stays + 13, (0.05, 0.05, 0.05), smooth=False)
        for f, far in ((0, 22.0), (2, -3.0), (4, 0.0), (stays, 0.0)):
            a.pos(name, f, tuple(float(v) for v in d * far + np.array([0, UNDER, 0])), smooth=False)
        for f in range(stays + 2, stays + 15, 2):
            k = f - stays
            a.pos(name, f, tuple(float(v) for v in d * (0.9 * k) + np.array([0, UNDER - 0.20 * k * k, 0])), smooth=False)
        a.rot(name, 0, B.QI, smooth=False)
        for f in range(2, 27, 2):                               # nine degrees at first, a sixth of that by the end
            swing = 9.0 * math.exp(-(f - 2) / 9.0) * math.cos((f - 2) * 1.45)
            a.rot(name, f, q_mul(q_axis("x", swing), q_axis("y", 0.4 * swing)), smooth=False)
        a.rot(name, 30, B.QI, smooth=False)
        a.rot(name, stays, B.QI, smooth=False)
        a.rot(name, stays + 14, q_axis("x", 62), smooth=False)
    return a


def build_flat(pid, twin=False):
    """(model, atlas, clip, nodes) of a flat prop, the model in its rest pose: every piece under the floor. twin: the
    same the other way round, on the same texture."""
    if (pid, twin) in _BUILT:
        return _BUILT[pid, twin]
    if twin:
        model, atlas, clip, n = build_flat(pid)
        model, clip = B.mirrored(model, clip)
        _BUILT[pid, True] = (model, atlas, clip, n)
        return _BUILT[pid, True]
    root, strips, bits, arrow = flat_prop(pid)
    atlas, w, h = B.pack_atlas([root], width=512)
    if h > 512:
        raise SystemExit("%s: the texture is %d px tall: a model's texture is 512 at most" % (pid, h))
    stride = {n.name: n.shape.frame_stride() for n in root.walk() if n.shape is not None and n.shape.frames > 1}
    clip = flat_clip(pid, strips, bits, stride, arrow)
    for n in root.children:
        n.pivot = (n.pivot[0], n.pivot[1] - UNDER, n.pivot[2])
    _BUILT[pid, False] = (B.to_json([root]), atlas, clip.to_json(), B.count_nodes([root]))
    return _BUILT[pid, False]


def reach(model, clip, frame):
    """How low and how high a posed model's shapes reach, in blocks."""
    ys = [v[1] for f in B.flatten(model, pose=B.sample_anim(clip, frame)) for v in f["verts"]]
    return (min(ys) / PX, max(ys) / PX) if ys else (0.0, 0.0)


# ---------------------------------------------------------------- a hit hung on what it lands on, as the fight's eye sees it
def hit_place(box, eye, special=False, front=0.0, lean=0.0):
    """Stage.hit with stage.json's numbers for a unit that stands at the lane's middle and faces -X (an enemy): (scale,
    x, y, z of the prop's own floor, the way it faces as a turn round Y in degrees). eye: in blocks."""
    n = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "stage.json")))["hit"]
    nose, tail, half, tall = box
    scale = max(n["least"], min(n["special"] if special else n["most"], tall / FITS))
    want = (n["chest"] if tall > nose + tail else n["flank"]) * tall
    mid = (tail - nose) / 2
    dx, dz = eye[0] - mid, eye[2]
    far = math.hypot(dx, dz)
    dx, dz = dx / far, dz / far
    slope = (eye[1] - want) / far
    reach_ = (nose + tail) / 2 * abs(dx) + half * abs(dz)
    out = (reach_ + n["clear"] + (tall - want) * slope) / (1 + slope * slope)       # to where the sight line is clear of the box's near upper edge
    side = -lean * scale
    x, z = mid + dx * (out - front * scale) + dz * side, dz * (out - front * scale) - dx * side
    return scale, (x, want + out * slope - CHEST / PX * scale, z), math.degrees(math.atan2(dx, dz))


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


# where the fight's eye stands from a unit in the enemies' front rank, in blocks: along, up, toward the camera (the solo
# fight on the two ranks, read off its stage lines on Dec 12: the eye 1.4 back, 12.9 out and 8.7 up, the wolves at 4.3)
EYE = (-5.7, 8.7, 12.9)


def seen(pid, box, frame, special=False, twin=False, size=(430, 330), eye=EYE, wide=4.6, night=False, extra=()):
    """One moment of a hit on a stand-in of this size, through the fight's own eye, cut to the unit."""
    upright = box[3] > box[0] + box[1]
    spec = FLATS[pid]
    model, atlas, clip, _n = build_flat(pid, twin)
    scale, at, turn = hit_place(box, eye, special, spec["front"] / PX, 0.0 if twin else ink_lean(pid))
    figure, f_atlas = stand_in(box, upright)
    ground, g_atlas = lawn()
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    r = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    faces, textures = [], [atlas, g_atlas, f_atlas]
    for f in B.flatten(model, pose=B.sample_anim(clip, frame), texture_id=0):
        f["verts"] = (np.asarray(f["verts"], np.float64) * scale) @ r.T + np.array(at) * PX
        f["normal"] = r @ f["normal"]
        faces.append(f)
    for m, tex in extra:
        faces += B.flatten(m, texture_id=len(textures))
        textures.append(tex)
    faces += B.flatten(ground, texture_id=1) + B.flatten(figure, texture_id=2)
    mid = (box[1] - box[0]) / 2
    look = (mid * PX, 0.55 * box[3] * PX, 0)
    e = np.array(eye) * PX
    far = float(np.linalg.norm(e - np.array(look)))
    fov = 2 * math.degrees(math.atan(wide * PX / 2 / far))                      # the same eye, a longer lens: cut to the unit
    return B.render(faces, textures, tuple(e), look, size=size, fov=fov, ssaa=2, flat_light=0.42 if night else 0.97, bloom=0.30,
                    bg_top=(26, 30, 60) if night else (120, 176, 232), bg_bottom=(40, 44, 78) if night else (168, 206, 236))


def label(board, at, words, light=False):
    from PIL import ImageDraw, ImageFont
    ImageDraw.Draw(board).text(at, words, font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 16), fill=(240, 240, 246) if light else (18, 22, 34))


def flats_sheet(path, names=None, shown=(1, 3, 6, 11, 20, 32, 44)):
    """Each flat prop on a stand-in wolf, a row each, in seven moments, through the fight's eye."""
    boxes = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "clips.json")))["units"]
    own = [pid for pid in FLATS if not names or FLATS[pid]["model"] in names]
    w, h = 300, 260
    board = Image.new("RGB", ((w + 6) * len(shown), len(own) * (h + 6)), (16, 18, 24))
    for row, pid in enumerate(own):
        model, atlas, clip, n = build_flat(pid)
        for i, f in enumerate(shown):
            board.paste(seen(pid, boxes["Wolf"]["box"], f, size=(w, h)).convert("RGB"), (i * (w + 6), row * (h + 6)))
            label(board, (i * (w + 6) + 8, row * (h + 6) + 6), (FLATS[pid]["model"].replace("_", " ") + "  " if i == 0 else "") + "%.2f s" % (f / 60))
        Image.fromarray(atlas, "RGBA").save(path.replace(".png", "_%s_texture.png" % FLATS[pid]["model"].lower()))
        print("%s: %d nodes, texture %s, clip %d frames" % (pid, n, atlas.shape[1::-1], clip["duration"]))
    board.save(path)
    print(path, board.size)


def fit_sheet(path, names=("Blade_Slash", "Blunt_Blow", "Earth_Hit", "Ice_Impact")):
    """Hits on a wolf, a bear, the hero, a Trork Warrior and an Aberrant Brute (a special enemy), hung as a fight hangs
    them: a row a unit."""
    clips = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "clips.json")))
    who = [("Wolf", clips["units"]["Wolf"]["box"], False), ("Bear", clips["units"]["Bear"]["box"], False), ("the hero", clips["player"]["box"], False),
           ("Trork Warrior", clips["units"]["Trork Warrior"]["box"], False), ("Aberrant Brute, special", clips["units"]["Aberrant Brute"]["box"], True)]
    pids = ["Rpg_Prop_" + n for n in names]
    w, h = 330, 300
    board = Image.new("RGB", ((w + 6) * len(pids), (h + 6) * len(who)), (16, 18, 24))
    for row, (name, box, special) in enumerate(who):
        for col, pid in enumerate(pids):
            board.paste(seen(pid, box, 6, special, size=(w, h), wide=5.4).convert("RGB"), (col * (w + 6), row * (h + 6)))
            label(board, (col * (w + 6) + 8, row * (h + 6) + 6), "%s: %s" % (name, FLATS[pid]["model"].replace("_", " ").lower()))
        scale, at, _t = hit_place(box, EYE, special)
        print("%-24s box %s: %.2f times its size, its middle %.2f up, %.2f toward the eye" % (name, box, scale, at[1] + CHEST / PX * scale, math.hypot(at[0], at[2])))
    board.save(path)
    print(path, board.size)


def ink_lean(pid):
    """Where the middle of a flat prop's ink lies from its place, along the model's +X, in blocks: every drawing's
    texels, counted for as many frames as the drawing shows. The claw's three marks lean 0.22 to one side of their
    drawing; a fight stands the prop that much to the other side (Stage.hit), so the marks are on what they hit. A
    drawing that names its own middle leans nowhere: what flies ahead of a blow is meant to be ahead of it."""
    spec = FLATS[pid]
    if "mid" in json.load(open(os.path.join(REPO, "tools", "fx_rpg.json")))[spec["book"]]:
        return 0.0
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


def write_model(name, pid, model, atlas, clips, texture, box, loops=()):
    """One model of the pack: its shape, its texture (unless it shows another's), its clips and the asset that names
    them. No light of its own, and no blending: an animation of a model asset blends in from the rest pose over 0.2 s
    unless it says otherwise (0.7.7: ModelAsset.Animation, read with javap), and a prop's rest pose is under the floor:
    0.1.14 showed each drawing rise through the lawn for its first fifth of a second (Dec 4). 141 of the game's own
    animations say 0."""
    common = os.path.join(REPO, "assets", "Common", "Items", "FragmentRPG", "Props")
    os.makedirs(os.path.join(common, "Animations", name), exist_ok=True)
    json.dump(model, open(os.path.join(common, name + ".blockymodel"), "w"))
    if atlas is not None:
        tex = atlas.copy()
        tex[..., 3] = np.where(tex[..., 3] >= 128, 255, 0)
        # the client wants every texture a multiple of 32 px either way, and 32 at the least (its log of Dec 23 names each one that is not)
        tex = np.pad(tex, ((0, -tex.shape[0] % 32), (0, -tex.shape[1] % 32), (0, 0)))
        Image.fromarray(tex, "RGBA").save(os.path.join(common, texture + "_Texture.png"))
    sets = {}
    for clip_name, clip in clips.items():
        json.dump(clip, open(os.path.join(common, "Animations", name, clip_name + ".blockyanim"), "w"))
        sets[clip_name] = {"Animations": [{"Animation": "Items/FragmentRPG/Props/Animations/%s/%s.blockyanim" % (name, clip_name),
                                           "Looping": clip_name in loops, "BlendingDuration": 0}]}
    asset = {"Model": "Items/FragmentRPG/Props/%s.blockymodel" % name, "Texture": "Items/FragmentRPG/Props/%s_Texture.png" % texture,
             "EyeHeight": 0.9, "MinScale": 1.0, "MaxScale": 1.0, "HitBox": box, "AnimationSets": sets}
    with open(os.path.join(REPO, "assets", "Server", "Models", pid + ".json"), "w") as f:
        json.dump(asset, f, indent=2)
        f.write("\n")


def export_flats(props):
    for pid, spec in FLATS.items():
        for twin in ((False, True) if spec["twin"] else (False,)):
            model, atlas, clip, n = build_flat(pid, twin)
            name, own = spec["model"] + ("_L" if twin else ""), pid + ("_L" if twin else "")
            low, high = reach(model, clip, int(round(spec["ends"] * 1000 / 60)) * 60 // 2000)
            f = spec["flash"]
            frames, _ = book(spec["book"], range(1))
            fw = max(f["size"] * f["stretch"] if f else 0, max(fr.shape[1] for fr in frames) * spec["stretch"]) / PX
            tall = max(high, CHEST / PX + fw / 2)               # its box: what it reaches at its largest
            write_model(name, own, model, None if twin else atlas, {"Play": clip}, spec["model"],
                        {"Min": {"X": round(-fw / 2, 2), "Y": 0.0, "Z": -0.9}, "Max": {"X": round(fw / 2, 2), "Y": round(tall + 0.1, 2), "Z": 0.9}})
            props[own] = {"what": spec["what"] if not twin else "The same from the other side: an enemy's.", "clip": "Play", "ms": int(round(spec["end"] * 1000 / 60)),
                          "breakMs": int(round(spec["ends"] * 1000 / 60)), "wide": round(fw, 2), "deep": round((spec["front"] - spec["back"]) / PX, 2),
                          "tall": round(high, 2), "ground": False, "fits": FITS, "front": round(spec["front"] / PX, 3), "lean": ink_lean(pid) * (-1 if twin else 1) + 0.0,
                          "chest": round(CHEST / PX, 3)}
            if spec["twin"] and not twin:
                props[own]["twin"] = pid + "_L"
            if spec.get("lamp"):
                props[own]["lamp"] = [dict(ms=int(round(fr * 1000 / 60)), color=c, radius=r) if c else dict(ms=int(round(fr * 1000 / 60))) for fr, c, r in spec["lamp"]]
            print("%s: %d nodes, texture %s, Play %d frames" % (own, n, atlas.shape[1::-1], clip["duration"]))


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
                      "high its middle hangs above the model's own floor, in blocks: a fight lifts or sinks the whole model "
                      "until that point is where the hit is wanted on its target (Stage.hit); twin: the same blow struck from "
                      "the other side, which an enemy's takes (look.json names the prop, never its twin); "
                      "lamp, which no prop of a fight has since Dec 5 and a trial may: the light the server puts on the "
                      "prop while its clip plays, in steps (ms from the clip's start, a colour of three levels 0 to f, "
                      "a radius in blocks; a step with no colour puts it out); erupt and break: the particle system of "
                      "ours and the game's sound "
                      "that play with each beat when the prop is dressed; round: it stands round a body, on the floor under its middle, "
                      "turned to the eye, and is sized by the body's height beside this one, for which it was drawn (Stage.round; wards6.py). A trial (Rpg_Trial_) is in no fight; look.json "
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
    import wards6                               # what a friend gives: mends and gifts that stand round a body
    wards6.props(props)
    with open(os.path.join(REPO, "src", "main", "resources", "rpg", "props.json"), "w") as f:
        json.dump(props, f, indent=1)
        f.write("\n")
    print("Ice_Spikes: %d nodes, texture %s, Erupt %d frames; %d model assets and props.json written" % (n, atlas.shape[1::-1], clip["duration"], len(PROPS)))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "export" in sys.argv[1:]:
        export()
    elif "flats" in sys.argv[1:]:
        flats_sheet(OUT + "prop_flats.png", [n for n in sys.argv[1:] if n != "flats"])
    elif "fit" in sys.argv[1:]:
        fit_sheet(OUT + "prop_fit.png")
    elif "film" in sys.argv[1:]:
        film(OUT + "prop_ice_spikes.gif")
    else:
        sheet(OUT + "prop_ice_spikes.png")
