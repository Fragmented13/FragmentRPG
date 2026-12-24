"""What the band carries and wears as it grows (Dec 24, 2026): a weapon for each class in three steps, and three things to wear.

Angel's film of Dec 23 showed the same heroes at the first fight and in the third land: the game's own weapons in their hands and the same
clothes. Here every class has its own, and each step is another shape at a glance, seen from the side by the fight's eye:

    1  what somebody carries who has just set out: plain, worn, mended with cord
    2  after the first land: metal, and a first light in it
    3  after the second: large, its element alive in it (the parts that burn or shine are fullbright, and the item plays a clip of its own)

A held thing is an item with a model of ours. Its root is the hand (R-Attachment, or L-Attachment for bow and shield), it stands along +y, its
broad side lies in the y-z plane (what the fight's eye sees when its bearer looks along the lane) and the hand is at its origin: the places
the game's own weapons have (read off the forge's sword, axe and bow, which were seen in his game). The joints of a bow carry the names the
game's bow clips move.

    python3 gear6.py look <what ...> [out]     each step large, in a hand, and as small as a fight shows it, on four grounds
    python3 gear6.py export                    the pack's files (tools/heroes_rpg.py and hands_rpg.py make the items and the people of them)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import blocky as B
import bust3
import hawk5
import mat3 as M3
import prop3 as P3
import sculpt as S
from blocky import Node, Shape, q_axis, q_mul
from bust3 import folds, grain, shade_of

import fx_draw as D

OUT = P3.OUT
FRAMES = hawk5.FRAMES
TAU = 2 * math.pi


def six(name, *cols):
    return {"%s%d" % (name, i): c for i, c in enumerate(cols)}


P = S.pal(**{
    # wood: a hedge's branch, oak, birch, wood stained with plum
    **six("bark", "170d14", "33211f", "573a2a", "80593a", "ab845a", "d8b888"),
    **six("oak", "24141a", "4a291e", "784a28", "a5713a", "cf9f5a", "f0d294"),
    **six("birch", "453c4c", "7e7272", "b5a898", "dccfb6", "f4ead2", "fffdf2"),
    **six("stain", "0e0818", "22123a", "3a215c", "573684", "7c58ac", "aa8ad2"),
    **six("hide", "1e0f16", "3a1d1c", "613420", "8a5228", "b67c3e", "dcae68"),
    **six("cord", "33241c", "5e462c", "927242", "c2a05e", "e8cd8c", "fff0c2"),
    # metal: iron that was found, steel, silver, gold, and a black that holds fire
    **six("iron", "15161f", "2c2f3a", "4c515e", "757c86", "a4acb2", "dce2e2"),
    **six("steel", "161a2c", "303a54", "5a6884", "8d9ab2", "c2ccd8", "f6faf8"),
    **six("silver", "2c2e48", "5c6484", "929eb8", "c2ccd8", "e8eef0", "ffffff"),
    **six("gold", "3e1a10", "824612", "c8841e", "f4b83c", "ffe184", "fffad8"),
    **six("black", "07060e", "15142a", "272744", "3f4264", "666c94", "a2a9cc"),
    **six("rust", "2a1014", "56241a", "8a4420", "b46a34", "d49a5c", "f0c890"),
    # the classes' cloth: Mage, Warrior, Healer, Tank, Ranger
    **six("vio", "110a2e", "251a62", "3b2f9c", "5a50cc", "8a86ee", "c6c6ff"),
    **six("crim", "22060e", "560e1a", "961c22", "d03c30", "f2744e", "ffba90"),
    **six("white", "4a4a70", "8084a8", "b8bed2", "e0e4ec", "f8f8f6", "ffffff"),
    **six("leaf", "0a1f18", "184a26", "31782e", "5ca83c", "9cd454", "e0f2a0"),
    **six("navy", "080c22", "13204c", "21397c", "3659ac", "5c88d2", "a6caf4"),
    **six("orng", "3a1010", "7e2a10", "c85c18", "f28e2c", "ffc05e", "ffe9aa"),
    **six("moss", "0b1712", "1a3420", "2f5a2c", "4f8238", "82aa4c", "bed07c"),
    "ember": "d8481a", "rime": "4aa8ee",
    **six("coal", "0b0709", "1b1013", "33201f", "55352c", "7e5440", "b0805e"),
})


def rgb(ramp):
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in ramp]


def keys(name):
    return tuple("%s%d" % (name, i) for i in range(6))


# ------------------------------------------------------------------------------------------------ what a surface is
def bevel(up=0.20, down=0.26):
    """A block's own edges: the upper and the front one catch the light, the lower ones lie in shade. It is what keeps blocks of one colour apart."""
    def f(ctx, c):
        if min(ctx.h, ctx.w) < 3:
            return c
        c[0] = c[0] + (255 - c[0]) * up
        c[-1] = c[-1] * (1 - down)
        c[1:-1, 0] = c[1:-1, 0] + (255 - c[1:-1, 0]) * up * 0.45
        c[1:-1, -1] = c[1:-1, -1] * (1 - down * 0.55)
        return c
    return f


def mottle(size=6.0, depth=0.08, seed=0):
    return bust3.mottle(size, depth, abs(int(seed)))


def mat(key, contrast=1.45, bias=0.0, values=(), dec=()):
    return M3.painted(P, keys(key), contrast=contrast, bias=bias, values=list(values), decorate=[bevel()] + list(dec))


def wood(key="oak", bias=0.0, seed=4, dec=()):
    return mat(key, 1.45, bias - 0.14, [grain(1.7, 0.10, seed), mottle(5.0, 0.07, seed)], dec)


DEEP = {"gold": -0.20, "black": -0.34, "steel": -0.12, "silver": -0.16, "iron": -0.12}


def brushed(seed=0, depth=0.05):
    """Metal that was hammered and rubbed: short strokes along it, each its own value."""
    def f(ctx, v):
        q = mid(ctx)
        k = np.floor(q[..., 1] / 2.0) * 7 + np.floor((q[..., 0] + q[..., 2]) / 5.0 + np.floor(q[..., 1] / 2.0) * 0.37) * 13
        return v + (bust3.cell_rand(k, seed) - 0.5) * 2 * depth
    return f


def metal(key="steel", bias=0.0, seed=4, dec=()):
    """Metal: a hard turn from dark to light, hammered; its middle tones carry it, its edges are pale."""
    return mat(key, 1.70, bias + DEEP.get(key, 0.0), [mottle(6.0, 0.07, seed), brushed(seed)], dec)


def cloth(key, bias=-0.04, seed=5, dec=(), wide=4.0):
    return mat(key, 1.45, bias - 0.16, [folds(wide, 0.17, seed), mottle(6.0, 0.05, seed)], dec)


def leather(bias=0.0, seed=3, dec=(), key="hide"):
    return mat(key, 1.45, bias - 0.12, [mottle(4.0, 0.08, seed), grain(1.6, 0.05, seed)], dec)


def wound(key="cord", every=3, bias=0.06, seed=2):
    """Cord or a strip wound round something: turn upon turn, a little aslant, each with its own light and a dark line under it."""
    def turns(ctx, c):
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        k = (i * 2 + j) % (2 * every)
        c = np.where((k < 2)[..., None], c * 0.52, c)
        return np.where((k >= 2 * every - 2)[..., None], c + (255 - c) * 0.22, c)
    return mat(key, 1.3, bias - 0.10, [mottle(3.0, 0.06, seed)], [turns])


def mid(ctx):
    """Where each texel lies from the middle of its block, in the block's own frame."""
    return ctx.mass.local(ctx.P) - ctx.mass.center


def studs(key, spots, r=1.0):
    """Rivets or a small sign on the broad sides: (y, z) from the block's middle."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        pl = mid(ctx)
        for y, z in spots:
            d = np.maximum(np.abs(pl[..., 1] - y), np.abs(pl[..., 2] - z))
            c = np.where((d <= r + 0.6)[..., None], c * 0.45, c)
            c = np.where((d <= r)[..., None], P[key + "4"], c)
            c = np.where(((d <= r) & (pl[..., 1] > y))[..., None], P[key + "5"], c)
        return c
    return f


def glows(ramp, heat):
    """What burns or shines: fullbright, in an element's ramp. heat(p): 0 to 1, by the place in the block."""
    return lambda size, seed=1, **how: hawk5.solid(size, heat, seed, ramp=rgb(ramp), rough=how.pop("rough", 0.05), edge=how.pop("edge", 0.09), **how)


# ------------------------------------------------------------------------------------------------ building
class Kit:
    """One thing being built, on a node of the body: boxes, each painted with the light the band's own clothes have (from the front and above)."""
    calm = False                                                # as a player carries it on foot, before his own eyes: no flames, and nothing in it moves

    def __init__(self, node, seed=3):
        self.sc = S.Sculpt(light=(-0.55, 0.78, 0.40), ambient=0.46, diffuse=0.44, noise_seed=seed, noise_amp=0.0, spot=0.12, ao=0.36, ao_range=2.6)
        self.roots, self.n, self.by = [Node(node)], 0, {}
        self.moves = None                                       # (frames, a function that writes its clip)

    @property
    def root(self):
        return self.roots[0]

    def keep(self, n, name):
        self.n += 1
        n.name = name or "N%d" % self.n
        assert n.name not in self.by, n.name
        self.by[n.name] = n
        return n

    def joint(self, parent, pivot, rot=B.QI, name=None):
        n = Node("", pivot=pivot, rot=rot)
        parent.add(n)
        return self.keep(n, name)

    def add(self, parent, pivot, size, material, offset=(0, 0, 0), rot=B.QI, p=4.0, cast=True, name=None):
        n = self.sc.rounded(parent, name or "N", pivot, size, bevel=0, offset=offset, rot=rot, p=p, material=material)
        n.mass.cast_ao = cast
        n.shape.shading = "flat"
        return self.keep(n, name)

    def lit(self, parent, pivot, size, paint, offset=(0, 0, 0), rot=B.QI, name=None, cut=False):
        """A block that makes its own light. paint: what glows() gave."""
        n = Node("", pivot=pivot, rot=rot, shape=Shape("box", size, offset=offset, shading="fullbright", painter=paint(size, self.n + 3), transparent=cut))
        parent.add(n)
        return self.keep(n, name)

    def flame(self, parent, pivot, w, high, salt, ramp=None, rot=B.QI, hot=1.0, bend=0.0, slim=0.36, name=None):
        """A tongue that stands up from its place (+y), broad to the side the eye is on: four drawings that lick for as long as the clip plays."""
        if self.calm:
            return
        pics = hawk5.tongue(w, high, salt, hot, bend, slim, ramp)
        n = Node("", pivot=pivot, rot=rot, shape=Shape("quad", (w, high), offset=(0, high / 2, 0), shading="fullbright", frames=FRAMES, double_sided=True, transparent=True,
                                                       painter=lambda face, w_, h_, frame=0: pics[frame or 0]))
        parent.add(n)
        return self.keep(n, name or "Lick%d" % self.n)

    # ---- shapes in the broad side's plane (y up, z ahead)

    def spoke(self, parent, at, angle, r0, r1, tang, thick, material, name=None, lit=False, p=4.0, cast=True):
        """A block that points away from a middle: angle from ahead (+z) toward up."""
        size, off, rot = (thick, tang, r1 - r0), (0, 0, (r0 + r1) / 2), q_axis("x", -angle)
        if lit:
            return self.lit(parent, at, size, material, off, rot, name)
        return self.add(parent, at, size, material, off, rot, p, cast, name)

    def ring(self, parent, at, r, a0, a1, n, wide, thick, material, lit=False, ends=0.0):
        """A ring, or a part of one, of n straight pieces: r its middle; ends: how much thinner its two last pieces are."""
        step = (a1 - a0) / n
        long_ = int(round(2 * (r + wide / 2) * math.tan(math.radians(abs(step)) / 2)))
        out = []
        for i in range(n):
            a = a0 + (i + 0.5) * step
            w = max(2, int(round(wide * (1 - ends * (abs(i - (n - 1) / 2) / max(1, (n - 1) / 2)) ** 2))))
            t = max(2, thick - (1 if i % 2 else 0))                              # (no two of its faces in one plane)
            out.append(self.spoke(parent, at, a, r - w / 2, r + w / 2, long_, t, material, lit=lit, cast=False))
        return out

    def shaft(self, y0, y1, material, thick=4, parent=None, x=0, z=0, lean=0.0, name=None):
        n = y1 - y0
        return self.add(parent or self.root, (x, y0, z), (thick, n, thick), material, offset=(0, n / 2, 0), rot=q_axis("x", lean), p=6.0, name=name)

    def crystal(self, parent, at, wide, high, paint, name=None):
        """A cut stone, or a thing that burns: a block with a corner-up block over and under it."""
        j = self.joint(parent, at, name=name)
        self.lit(j, (0, 0, 0), (wide, high, wide), paint, rot=q_axis("y", 45))
        tip = max(3, int(round(wide * 0.72)))
        up = q_mul(q_axis("x", 45), q_axis("y", 0))
        for s in (1, -1):
            self.lit(j, (0, s * high / 2, 0), (tip, tip, tip), paint, rot=q_mul(q_axis("y", 45), q_mul(q_axis("z", 35.3), q_axis("x", 45))))
        del up
        return j

    def done(self):
        self.sc.finalize(self.roots)
        return self


def turn_round(a, node, frames, turns=1, keys_=8, about="y", start=0.0):
    """A node that turns about itself, whole turns to a loop. a: blocky.Anim (changes on the bind pose)."""
    for i in range(keys_ + 1):
        a.drot(node, round(frames * i / keys_), q_axis(about, start + 360.0 * turns * i / keys_), smooth=False)


def sway(a, node, frames, how, waves=1, phase=0.0, keys_=8):
    """A node that goes to and fro: how(s) is its change of turn at s in -1..1."""
    for i in range(keys_ + 1):
        a.drot(node, round(frames * i / keys_), how(math.sin(TAU * (waves * i / keys_ + phase))), smooth=True)


def bob(a, node, frames, far, waves=1, phase=0.0, keys_=8):
    for i in range(keys_ + 1):
        a.pos(node, round(frames * i / keys_), (0, far * math.sin(TAU * (waves * i / keys_ + phase)), 0), smooth=True)


def licks(a, kit, frames, stride, beat=5):
    """Every tongue goes through its drawings, one after the other, each a step behind the one before it."""
    names = [n for n, x in kit.by.items() if x.shape is not None and x.shape.frames > 1]
    n = frames // beat
    n -= n % FRAMES                                             # (a loop's last drawing is its first)
    for i, name in enumerate(names):
        for k in range(n + 1):
            a.uv(name, round(k * frames / n), 0, (FRAMES // 2 - (k + i) % FRAMES) * stride[name])


# ------------------------------------------------------------------------------------------------ the Mage's staff
def heart(lo, hi, wide):
    """Heat by how near a texel is to its block's middle: a stone lit from inside."""
    return lambda p: hi - (hi - lo) * np.clip(np.sqrt((p ** 2).sum(-1)) / wide, 0, 1.3)


def cracks(P_key, seed=3, size=4.5, width=0.16):
    """Dark stone with something red in its cracks (it does not shine: the fire in it is nearly out)."""
    def f(ctx, c):
        d1, d2, _ = M3.voronoi(mid(ctx) + 40, size, seed)[:3]
        m = (d2 - d1) < width * size
        return np.where(m[..., None], P[P_key], c)
    return f


def star_on(key="gold", at=(0, 0), r=3):
    """A four-pointed star on the broad sides: the Mage's sign."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        pl = mid(ctx)
        y, z = np.abs(pl[..., 1] - at[0]), np.abs(pl[..., 2] - at[1])
        m = np.minimum(y, z) * 2.2 + np.maximum(y, z) < r + 0.7
        return np.where(m[..., None], P[key + "4"], c)
    return f


ICE = ["#0b1a4e", "#1c4fb0", "#2f93e6", "#62cdf8", "#aeeffc", "#e8fdff", "#ffffff"]


def staff_mage(step, burns=None, crack="ember"):
    """burns: the ramp of what is alive in it."""
    k = Kit("R-Attachment", 5)
    r, burns = k.root, burns or D.HOT
    if step == 1:                       # a branch out of a hedge, broken once and splinted, with a coal that is nearly out tied into its fork
        w = lambda b, s, dec=(): wood("bark", b, s, dec)
        k.shaft(-52, -18, w(-0.02, 2), 4, z=1, lean=-2.0)
        k.shaft(-19, 14, w(0.04, 3), 5, z=0, lean=1.5)
        k.shaft(12, 40, w(0.02, 4), 4, z=0.8, lean=-4.0)
        k.add(r, (0, -30, 1.4), (3, 4, 6), w(0.10, 6), offset=(0, 0, 2), rot=q_axis("x", -30), p=3.0)             # a twig that was cut off
        k.add(r, (0, 0, 0.4), (6, 13, 6), cloth("vio", 0.02, 3), p=5.0)
        k.add(r, (0, 22, 0), (6, 15, 2), w(0.16, 8), offset=(0, 0, 3), p=6.0)                                     # the splint, and the cord that holds it
        for y in (17, 27):
            k.add(r, (0, y, 0.8), (7, 5, 8), wound(seed=y), p=5.0)
        f = k.joint(r, (0, 39, -1.2))
        k.add(f, (0, -2, 1), (4, 17, 4), w(0.08, 9), offset=(0, 8, 0), rot=q_axis("x", 34), p=4.0)                # the fork: a long arm that bends over, a short one that broke
        k.add(f, (0, 10, 9), (4, 14, 4), w(0.10, 10), offset=(0, 6, 0), rot=q_axis("x", -16), p=4.0)
        k.add(f, (0, 21, 5.6), (3, 9, 3), w(0.14, 11), offset=(0, 4, 0), rot=q_axis("x", -58), p=4.0)
        k.add(f, (0, -2, -1), (4, 15, 4), w(0.02, 12), offset=(0, 7, 0), rot=q_axis("x", -38), p=4.0)
        coal = k.add(f, (0, 11, -0.5), (10, 11, 11), mat("coal", 1.4, -0.24, [mottle(3.0, 0.1, 3)], [cracks(crack, 5, 5.0, 0.13)]), rot=q_axis("x", 45), p=3.0)
        k.add(coal, (0, 0, 0), (11, 12, 2), wound(every=2, seed=4), rot=q_axis("x", 45), p=5.0)
        rag = k.add(f, (0, 3, 5.4), (1, 17, 7), cloth("vio", 0.06, 6, [star_on("gold", (1, 0), 3)]), offset=(0, -8, 1), rot=q_axis("x", -8), p=6.0)
        k.add(rag, (0, -16, 1), (1, 6, 4), cloth("vio", -0.02, 7), offset=(0, -2, -1), rot=q_axis("x", 14), p=6.0)
        return k.done()
    if step == 2:                       # a brass moon on a dark straight staff, and in it a crystal that has caught fire
        k.shaft(-50, -7, wood("stain", -0.02, 2), 5)
        k.shaft(-7, 7, leather(0.02, 3, key="hide"), 6)
        k.shaft(7, 40, wood("stain", 0.05, 4), 5)
        g = lambda b=0.0, s=4, dec=(): metal("gold", -0.10 + b, s, dec)
        for y, h in ((-51, 6), (-10, 3), (8, 3), (24, 3), (39, 6)):
            k.add(r, (0, y, 0), (7, h, 7), g(0.02, y + 60), p=5.0)
        k.add(r, (0, -57, 0), (4, 7, 4), g(-0.04, 3), p=3.0)
        k.add(r, (0, 43, 0), (9, 4, 11), g(0.06, 7), p=4.0)
        c = (0, 59, 0)
        k.ring(r, c, 14, -218, 38, 7, 6, 5, g(0.05, 8), ends=0.55)                                                 # the moon, open to the sky
        for s in (1, -1):
            k.spoke(r, c, 90 - s * 47, 14, 22, 3, 3, g(0.14, 9 + s), p=3.0)                                       # its two points
        k.spoke(r, c, 0, 17, 23, 4, 3, g(0.10, 12), p=3.0)
        k.spoke(r, c, 180, 17, 23, 4, 3, g(0.10, 13), p=3.0)
        k.crystal(r, (0, 60, 0), 8, 9, glows(burns, heart(0.34, 0.86, 7)), name="Stone")
        for s, x in ((1, 4), (-1, -4)):                                                                            # a ribbon under it, two tails in the wind
            k.add(r, (x * 0.4, 39, -3 * s), (1, 19, 6), cloth("vio", 0.06, 6 + s), offset=(0, -10, 0), rot=q_mul(q_axis("x", s * 15), q_axis("z", s * 5)), p=6.0, name="Tail%s" % ("A" if s > 0 else "B"))
        k.moves = (180, lambda a: (turn_round(a, "Stone", 180, 1), bob(a, "Stone", 180, 1.2, 2), sway(a, "TailA", 180, lambda s: q_axis("x", 6 * s), 2), sway(a, "TailB", 180, lambda s: q_axis("x", 6 * s), 2, 0.3)))
        return k.done()
    # a star that fell: it burns in a broken ring of black metal, chips of it go round it
    line = studs("gold", [(y, 0) for y in range(-18, 20, 6)], 0.6)
    k.shaft(-52, -8, metal("black", 0.02, 2, [line]), 5)
    k.shaft(-8, 8, leather(0.0, 3, key="vio"), 6)
    k.shaft(8, 42, metal("black", 0.06, 4, [line]), 5)
    g = lambda b=0.0, s=4, dec=(): metal("gold", -0.08 + b, s, dec)
    for y, h, w in ((-53, 7, 8), (-46, 2, 8), (-9, 3, 8), (9, 3, 8), (26, 2, 7), (40, 5, 9)):
        k.add(r, (0, y, 0), (w, h, w), g(0.02, y + 60), p=5.0)
    k.add(r, (0, -61, 0), (4, 11, 4), g(0.0, 3), p=3.0)
    c = (0, 67, 0)
    k.add(r, (0, 45, 0), (9, 5, 10), g(0.08, 6), p=3.0)
    # the great moon, open to the sky: black metal, thick at its foot and drawn out to two points, gold along its inner edge, a mark burning in every other piece
    moon = [(-90, 12), (-67, 12), (-113, 12), (-44, 11), (-136, 11), (-21, 9), (-159, 9), (2, 7), (178, 7), (25, 5), (155, 5), (45, 3), (135, 3)]
    for i, (a, w) in enumerate(moon):
        lip = 21
        k.spoke(r, c, a, lip, lip + w, 13 - (i > 8) * 2, 6 if i % 4 in (0, 3) else 5, metal("black", 0.06, 7 + i), p=5.0, cast=False)
        if w > 3:
            k.spoke(r, c, a, lip - 2, lip + 1, 10, 7 if i % 4 in (0, 3) else 6, g(0.10, 11 + i), p=5.0, cast=False)
        if w > 8 and i in (0, 3, 4):
            k.spoke(r, c, a, lip + 3, lip + w - 2, 4, 8, glows(burns, lambda p: 0.50 + 0.03 * p[..., 1]), lit=True)
    fire = glows(burns, heart(0.40, 0.94, 10))
    star = k.joint(r, (0, 69, 0), name="Star")
    k.lit(star, (0, 0, 0), (12, 12, 12), fire, rot=q_axis("x", 45))
    k.lit(star, (0, 0, 0), (13, 11, 11), fire)
    for a, far in ((90, 27), (-90, 17), (0, 19), (180, 19)):                                                       # its four points
        k.spoke(star, (0, 0, 0), a, 5, far - 7, 7, 6, glows(burns, lambda p: 0.80 - 0.018 * (p[..., 2] + 6)), lit=True)
        k.spoke(star, (0, 0, 0), a, far - 7, far, 4, 4, glows(burns, lambda p: 0.46 - 0.035 * p[..., 2]), lit=True)
    for i, (z, x, w, h, lean) in enumerate(((0, 3, 16, 38, 0), (-9, 2, 12, 28, 14), (9, -2, 12, 30, -14), (-3, -4, 12, 32, 5))):
        k.flame(r, (x, 71, z), w, h, i + 1, burns, rot=q_mul(q_axis("y", 90), q_axis("z", lean)), hot=0.92, name="Lick%d" % (i + 1))
    chips = k.joint(r, (0, 66, 0), name="Chips")
    for i in range(4):                                                                                             # chips of the star, on their way round it
        a = math.radians(90 * i + 45)
        k.lit(chips, (17 * math.sin(a), 5 * (i % 2) - 3, 17 * math.cos(a)), (5, 5, 5), glows(burns, lambda p: 0.30 + 0.05 * p[..., 1]), rot=q_axis("x", 45), name="Chip%d" % i)
    k.moves = (240, lambda a: (turn_round(a, "Chips", 240, 1), bob(a, "Star", 240, 1.4, 2), licks(a, k, 240, k.stride)))
    return k.done()


# ------------------------------------------------------------------------------------------------ the Healer's staff
def flecks(seed=1):
    """Birch bark: short dark strokes across it."""
    def f(ctx, c):
        if ctx.face in ("top", "bottom"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        k = D._hash(j // 3 + 7 * bust3.FACE_N[ctx.face], i, seed)
        return np.where((k > 0.86)[..., None], c * 0.42, c)
    return f


def vein(key="leaf"):
    """A leaf's pale rib along its middle, its small ones off it, a dark edge."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q = mid(ctx)
        y, z = q[..., 1], q[..., 2]
        c = np.where(((np.floor(z) + np.floor(np.abs(y))) % 5 == 0)[..., None], c * 0.88, c)
        c = np.where((y < -ctx.mass.half[1] + 1.1)[..., None], c * 0.66, c)
        return np.where((np.abs(y) < 0.6)[..., None], P[key + "4"], c)
    return f


def feathered(edge="gold", bars=True):
    """A feather's vane: its quill along the middle, barbs aslant, a border of another colour at its tip and its under side."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q, (hy, hz) = mid(ctx), ctx.mass.half[1:]
        y, z = q[..., 1], q[..., 2]
        foot = np.clip(0.46 - 0.6 * (z + hz) / (2 * hz), 0, 1)[..., None]                   # its foot lies in the shade of the feather over it
        c = c * (1 - foot) + P["white1"] * foot
        if bars:
            c = np.where(((np.floor(z) - np.floor(np.abs(y))) % 5 == 0)[..., None], c * 0.93, c)
        c = np.where((np.abs(y) < 0.6)[..., None], c * 0.80, c)
        rim = (z > hz - 2.6) | (y < -hy + 1.1)
        return np.where(rim[..., None], P[edge + "3"] * 0.7 + P[edge + "2"] * 0.3, c)
    return f


def leaf(k, parent, at, angle, long_, wide=8, b=0.0, seed=3, thick=2, x=0, name=None):
    """A leaf that points away from its place: a broad piece and a narrower tip, a little folded."""
    m = mat("leaf", 1.5, -0.24 + b, [mottle(4.0, 0.06, seed)], [vein()])
    a = k.spoke(parent, (at[0] + x, at[1], at[2]), angle, 1, int(long_ * 0.66), wide, thick, m, p=5.0, cast=False, name=name)
    k.add(a, (0, 0, int(long_ * 0.66) - 1), (max(1, thick - 1), max(3, wide - 4), int(round(long_ * 0.36))), m, offset=(0, 0, long_ * 0.18), rot=q_axis("x", 9), p=5.0, cast=False)
    return a


def staff_healer(step):
    k = Kit("R-Attachment", 9)
    r = k.root
    if step == 1:                       # a birch stick with a crook, a strip of bandage, one bud that has not opened
        w = lambda b, s: wood("birch", b - 0.10, s, [flecks(s)])
        k.shaft(-52, -14, w(0.0, 2), 4, z=0.6, lean=1.0)
        k.shaft(-15, 20, w(0.04, 3), 5, lean=-1.5)
        k.shaft(18, 46, w(0.02, 4), 4, z=-0.4, lean=1.5)
        k.add(r, (0, 0, 0), (6, 12, 6), wound("cord", 3, 0.02), p=5.0)
        for i, (y, z, a) in enumerate(((44, 0.6, 24), (52, 4, 62), (55, 12, 104), (51, 19, 148))):
            k.add(r, (0, y, z), (4, 11, 4), w(0.05, 5 + i), offset=(0, 4, 0), rot=q_axis("x", a), p=5.0)
        stem = k.joint(r, (0, 45, 21.5), name="Bud")                                                              # the bud hangs from the crook and swings a little
        k.add(stem, (0, 0, 0), (2, 6, 2), wood("moss", 0.10, 3), offset=(0, -2, 0), p=5.0)
        g = lambda b, s: mat("leaf", 1.5, b - 0.12, [mottle(3.0, 0.08, s)])
        k.add(stem, (0, -5, 0), (7, 4, 7), g(-0.08, 4), p=3.0)
        k.add(stem, (0, -10, 0), (9, 8, 9), g(0.05, 5), p=2.6)
        k.add(stem, (0, -16, 0), (6, 5, 6), g(0.14, 6), p=2.6)
        k.add(stem, (0, -19, 0), (3, 3, 3), mat("white", 1.2, -0.1), p=3.0)
        leaf(k, r, (0, 30, -1), 142, 13, 6, 0.0, 7)
        k.add(r, (0, 33, 0), (6, 6, 6), wound("white", 3, -0.02), p=5.0)
        rag = k.add(r, (0, 31, 3), (1, 15, 6), cloth("white", 0.02, 6, [cross()]), offset=(0, -7, 1), rot=q_axis("x", -10), p=6.0)
        k.add(rag, (0, -14, 1), (1, 5, 4), cloth("white", -0.06, 8), offset=(0, -2, 0), rot=q_axis("x", 16), p=6.0)
        k.moves = (180, lambda a: sway(a, "Bud", 180, lambda s: q_axis("x", 5 * s), 1))
        return k.done()
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    v = lambda b=0.0, s=4, dec=(): metal("silver", b, s, dec)
    if step == 2:                       # white wood and silver; four leaves stand open like small wings round a drop of green light
        k.shaft(-50, -8, wood("birch", 0.02, 2), 5)
        k.shaft(-8, 8, leather(0.0, 3, key="leaf"), 6)
        k.shaft(8, 44, wood("birch", 0.06, 4), 5)
        for y, h, w in ((-51, 6, 7), (-9, 3, 7), (9, 3, 7), (26, 2, 7), (42, 6, 9)):
            k.add(r, (0, y, 0), (w, h, w), v(0.04, y + 60), p=5.0)
        k.add(r, (0, -57, 0), (4, 6, 4), v(0.0, 3), p=3.0)
        for y, a in ((33, 28), (19, 156), (-16, 24), (-30, 152)):                                                  # a vine climbs it
            leaf(k, r, (0, y, 1.5 if a < 90 else -1.5), a, 11, 6, 0.04, y + 40)
        for s in (1, -1):
            for i, (a, n, w) in enumerate(((18, 24, 9), (44, 27, 10), (70, 24, 9))):
                leaf(k, r, (0, 45 + i, s * 2), 90 - s * (90 - a), n, w, 0.02 + 0.05 * i, 5 + i, 2 + i % 2, x=(i - 1) * 1.2)
        k.ring(r, (0, 63, 0), 9, -160, -20, 4, 3, 5, v(0.10, 6))
        d = k.joint(r, (0, 64, 0), name="Drop")
        shine = glows(D.MINT, heart(0.36, 0.86, 7))
        k.lit(d, (0, 0, 0), (9, 9, 9), shine, rot=q_axis("x", 45))
        k.lit(d, (0, 0, 0), (9, 10, 9), shine, rot=q_axis("y", 45))
        k.lit(d, (0, 7, 0), (5, 5, 5), shine, rot=q_axis("x", 45))
        k.moves = (180, lambda a: (turn_round(a, "Drop", 180, 1), bob(a, "Drop", 180, 1.0, 2)))
        return k.done()
    # two great wings that open and close about a flower with a small sun in it
    k.shaft(-52, -8, wood("birch", 0.04, 2), 5)
    k.shaft(-8, 8, leather(0.04, 3, key="leaf"), 6)
    k.shaft(8, 46, wood("birch", 0.06, 4), 5)
    for y, h, w in ((-53, 6, 8), (-46, 2, 7), (-9, 3, 8), (9, 3, 8), (28, 3, 7), (43, 5, 10)):
        k.add(r, (0, y, 0), (w, h, w), g(0.04, y + 60), p=5.0)
    k.add(r, (0, -60, 0), (4, 9, 4), g(0.0, 3), p=3.0)
    for y, a in ((36, 24), (20, 156), (-18, 24), (-34, 156)):
        leaf(k, r, (0, y, 1.5 if a < 90 else -1.5), a, 12, 6, 0.04, y + 40)
    down = lambda b, sd: mat("white", 1.5, b - 0.02, [mottle(5.0, 0.05, sd)], [feathered()])
    for s, side in ((1, "A"), (-1, "B")):
        w = k.joint(r, (0, 50, s * 3), name="Wing" + side)
        at = lambda a: 90 - s * (90 - a)
        k.spoke(w, (0, 0, 0), at(44), 0, 17, 7, 5, g(0.06, 5), p=4.0)                                                # the wing's arm
        k.spoke(w, (0, 11, s * 12), at(68), 0, 13, 6, 4, g(0.12, 6), p=4.0)
        for i, (y, z, a, n, t) in enumerate(((21, 16, 78, 32, 3), (16, 14, 60, 31, 2), (10, 11, 42, 27, 3), (4, 7, 22, 21, 2))):
            q = k.spoke(w, (1.4 - 0.9 * i, y, s * z), at(a), -3, n - 8, 11, t, down(0.03 * i - 0.04, 6 + i), p=5.0, cast=False)
            k.add(q, (0, 0, n - 9), (t - 1, 7, 10), down(0.02 * i, 9 + i), offset=(0, 0, 4), rot=q_axis("x", 9 * s), p=5.0, cast=False)
    f = k.joint(r, (0, 62, 0), name="Flower")
    for i in range(6):                                                                                             # green round the sun, so that it stands off the white
        k.spoke(f, (3.4 if i % 2 else 2.4, 0, 0), 30 + 60 * i, 5, 17, 9, 3, mat("leaf", 1.5, -0.14, [mottle(4.0, 0.05, i)], [vein()]), p=3.0, cast=False)
    sun = glows(D.LIGHT, heart(0.44, 0.92, 7))
    k.lit(f, (0, 0, 0), (10, 9, 9), sun, rot=q_axis("x", 45))
    k.lit(f, (0, 0, 0), (9, 10, 10), sun)
    k.moves = (240, lambda a: (sway(a, "WingA", 240, lambda s: q_axis("x", 7 * s - 2), 2), sway(a, "WingB", 240, lambda s: q_axis("x", -7 * s + 2), 2), turn_about_x(a, "Flower", 240)))
    return k.done()


def staff_lantern(step):
    """Cobb's: the light he carries in front of the others. A crook with a lantern hung from it, that swings as he stands."""
    k = Kit("R-Attachment", 21)
    r = k.root
    if step == 1:                       # a drover's staff, a candle end in an iron lantern
        w = lambda b, s: wood("hide", b - 0.06, s)
        k.shaft(-52, -16, w(0.0, 2), 5, z=0.6, lean=-1.5)
        k.shaft(-17, 16, w(0.05, 3), 5)
        k.shaft(14, 46, w(0.08, 4), 5, z=0.4, lean=-2.0)
        for y in (-8, 0, 8):
            k.add(r, (0, y, 0), (7, 5, 7), wound("cord", seed=y + 20), p=5.0)
        hook, lamp, light, size = metal("iron", 0.16, 6, [rusty(5, 0.2)]), lambda b, s, dec=(): metal("iron", 0.12 + b, s, [rusty(s, 0.24)] + list(dec)), D.HOT, (11, 13)
    elif step == 2:                     # brass now, and in it the green light that mends
        k.shaft(-52, -8, wood("moss", 0.08, 2), 5)
        k.shaft(-8, 8, cloth("white", 0.0, 3), 6)
        k.shaft(8, 46, wood("moss", 0.14, 4), 5)
        for y, h, w in ((-53, 6, 8), (-10, 3, 8), (8, 3, 8), (26, 3, 7), (44, 5, 8)):
            k.add(r, (0, y, 0), (w, h, w), metal("gold", -0.04, y + 60), p=5.0)
        hook, lamp, light, size = metal("gold", 0.02, 6), lambda b, s, dec=(): metal("gold", b - 0.02, s, dec), D.MINT, (14, 17)
    else:                               # daylight in a cage of white and gold, two wings at the crook
        k.shaft(-52, -8, wood("birch", 0.04, 2), 5)
        k.shaft(-8, 8, leather(0.04, 3, key="leaf"), 6)
        k.shaft(8, 48, wood("birch", 0.06, 4), 5)
        for y, h, w in ((-53, 6, 8), (-46, 2, 7), (-10, 3, 8), (8, 3, 8), (28, 3, 7), (46, 5, 10)):
            k.add(r, (0, y, 0), (w, h, w), metal("gold", 0.0, y + 60), p=5.0)
        k.add(r, (0, -60, 0), (4, 9, 4), metal("gold", -0.04, 3), p=3.0)
        hook, lamp, light, size = metal("gold", 0.04, 6), lambda b, s, dec=(): metal("gold", b + 0.02, s, dec), D.LIGHT, (18, 22)
    if step == 2:
        for y, a in ((34, 24), (18, 156), (-22, 24)):
            leaf(k, r, (0, y, 1.5 if a < 90 else -1.5), a, 11, 6, 0.02, y + 40)
    thick = (4, 5, 5)[step - 1]
    top, out = (48, 50, 52)[step - 1], (13, 16, 19)[step - 1]
    arc = [(0, top - 4, 0.0, 9, 14), (0, top + 4, 2.4, 9, 46), (0, top + 9.5, 9.0, out - 6, 86), (0, top + 9.0, out + 1.6, 6, 140)]
    for i, (x, y, z, n, a) in enumerate(arc):                                                                      # the crook bends ahead, out of four straight pieces
        k.add(r, (x, y, z), (thick - i % 2, n + 2, thick), hook, offset=(0, n / 2 - 1, 0) if i < 3 else (0, 0, 0), rot=q_axis("x", a), p=5.0)
    wide, high = size
    j = k.joint(r, (0, top + 5, out + 2), name="Lamp")
    k.add(j, (0, -2, 0), (2, 5, 4), lamp(0.10, 30), p=4.0)
    y0 = -4 - 3
    k.add(j, (0, y0, 0), (wide - 5, 4, wide - 5), lamp(0.10, 31), p=3.4)
    k.add(j, (0, y0 - 3, 0), (wide, 3, wide), lamp(0.02, 32), p=4.0)
    mid_ = y0 - 4.5 - (high - 7) / 2
    core = wide - 5
    if step == 1:
        k.lit(j, (0, mid_, 0), (core, high - 7, core), glows(light, lambda p: 0.62 - 0.040 * np.abs(p[..., 1] + 1)), name="Light")
    else:
        k.crystal(j, (0, mid_, 0), int(core * 0.86), int((high - 7) * 0.72), glows(light, heart(0.34, 0.94, core * 0.8)), name="Light")
    for sx in (1, -1):
        for sz in (1, -1):
            k.add(j, (sx * (wide / 2 - 1.5), mid_, sz * (wide / 2 - 1.5)), (2, high - 6, 2), lamp(0.06, 33 + sx + 3 * sz), p=5.0, cast=False)
    k.add(j, (0, mid_ - (high - 7) / 2 - 1, 0), (wide, 3, wide), lamp(-0.02, 40), p=4.0)
    k.add(j, (0, mid_ - (high - 7) / 2 - 3.5, 0), (wide - 7, 4, wide - 7), lamp(0.04, 41), p=3.2)
    if step == 1:                       # a rag of green, and a sprig somebody stuck behind it
        rag = k.add(r, (0, 40, -3), (1, 15, 6), cloth("leaf", 0.04, 6), offset=(0, -7, 0), rot=q_axis("x", 12), p=6.0, name="Rag")
        k.add(rag, (0, -14, 0), (1, 6, 4), cloth("leaf", -0.04, 7), offset=(0, -2, 1), rot=q_axis("x", -14), p=6.0)
        k.add(r, (0, 41, 0), (7, 5, 7), wound("cord", seed=9), p=5.0)
        k.moves = (180, lambda a: (sway(a, "Lamp", 180, lambda s: q_axis("x", 7 * s), 1), sway(a, "Rag", 180, lambda s: q_mul(q_axis("x", 12), q_axis("x", 5 * s)), 2)))
        return k.done()
    for s in (1, -1):                   # leaves over its roof
        for sz in (1, -1):
            k.add(j, (s * (wide / 2 - 2), y0 - 1, sz * (wide / 2 - 2)), (8, 2, 7), mat("leaf", 1.5, -0.14, [mottle(4.0, 0.05, s + sz)], [vein()]), rot=q_mul(q_axis("y", s * sz * -45), q_axis("z", -s * 22)), p=3.0, cast=False)
    if step == 2:
        k.moves = (180, lambda a: (sway(a, "Lamp", 180, lambda s: q_axis("x", 6 * s), 1), turn_round(a, "Light", 180, 1)))
        return k.done()
    down = lambda b, sd: mat("white", 1.5, b - 0.02, [mottle(5.0, 0.05, sd)], [feathered()])
    for s, side in ((1, "A"), (-1, "B")):                                                                          # two wings behind the crook, one to either side of the pole's top
        w = k.joint(r, (s * 2.5, top + 2, -2), q_axis("y", s * 14), name="Wing" + side)
        for i, (y, z, a, n) in enumerate(((10, 1, 118, 27), (6, -2, 140, 25), (1, -3, 162, 21))):
            q = k.spoke(w, (s * (0.8 * i), y, z), a, -2, n - 7, 10, 2 + i % 2, down(0.02 * i, 6 + i), p=5.0, cast=False)
            k.add(q, (0, 0, n - 8), (2, 6, 9), down(0.04, 9 + i), offset=(0, 0, 4), rot=q_axis("x", -8), p=5.0, cast=False)
    for i, (z, w_, h, lean) in enumerate(((0, 14, 27, 0), (0, 12, 21, 0))):                                         # the light burns up out of the roof
        k.flame(j, (0, y0 + 1, z), w_, h, i + 3, D.LIGHT, rot=q_mul(q_axis("y", 90 * (1 - i)), q_axis("z", lean)), hot=0.95, name="Lick%d" % (i + 1))
    k.moves = (240, lambda a: (sway(a, "Lamp", 240, lambda s: q_axis("x", 5 * s), 1), turn_round(a, "Light", 240, 1), sway(a, "WingA", 240, lambda s: q_mul(q_axis("y", 14), q_axis("y", 7 * s)), 2),
                               sway(a, "WingB", 240, lambda s: q_mul(q_axis("y", -14), q_axis("y", -7 * s)), 2), licks(a, k, 240, k.stride)))
    return k.done()


def cross(key="leaf"):
    """A small cross sewn on a strip of cloth: whoever carries it mends."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q = mid(ctx)
        y, z = np.abs(q[..., 1] - 1), np.abs(q[..., 2])
        return np.where((((y < 1.1) & (z < 2.6)) | ((z < 1.1) & (y < 2.6)))[..., None], P[key + "3"], c)
    return f


def turn_about_x(a, node, frames, turns=1):
    turn_round(a, node, frames, turns, 8, "x")


# ------------------------------------------------------------------------------------------------ the Warrior's axe
def rusty(seed=3, much=0.32):
    """Iron that has lain out in the rain: patches of rust in its low places."""
    nz = S.Noise3(seed, 3.6)

    def f(ctx, c):
        n = nz(mid(ctx) + 20)
        c = np.where((n > much)[..., None], P["rust2"] * shade_of(ctx), c)
        return np.where((n > much + 0.22)[..., None], P["rust3"] * shade_of(ctx), c)
    return f


def edged(key="steel", wide=2.2, side="z"):
    """A cutting edge: the last texels toward the front are ground bright, a dark line before them."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q, h = mid(ctx), ctx.mass.half
        z = q[..., 2] - h[2]
        c = np.where((z > -wide - 1)[..., None], c * 0.62, c)
        return np.where((z > -wide)[..., None], P[key + "5"] * 0.55 + P[key + "4"] * 0.45, c)
    return f


def inlay(key="gold", at=0.0, wide=1.0):
    """A line of another metal let into the broad sides, across the way the block points."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        z = mid(ctx)[..., 2]
        c = np.where((np.abs(z - at) < wide + 0.9)[..., None], c * 0.55, c)
        return np.where((np.abs(z - at) < wide)[..., None], P[key + "3"] * 0.5 + P[key + "4"] * 0.5, c)
    return f


def notched(m, at=(3, 4), deep=3):
    """A material with a bite out of its cutting edge."""
    def g(ctx):
        out = m(ctx)
        alpha = np.ones((ctx.h, ctx.w), np.float32)
        if ctx.face in ("left", "right"):
            q, h = mid(ctx), ctx.mass.half
            alpha[(np.abs(q[..., 1] - at[0]) < at[1] / 2) & (q[..., 2] > h[2] - deep)] = 0
        return (out[0], alpha)
    g.lit = True
    return g


def axe(step):
    k = Kit("R-Attachment", 12)
    r = k.root
    if step == 1:                       # what stood in the shed: a woodcutter's axe with a chip out of it, its haft splinted
        w = lambda b, s: wood("oak", b, s)
        k.shaft(-34, 4, w(0.0, 2), 5, z=-0.6, lean=1.5)
        k.shaft(3, 52, w(0.05, 3), 5, z=0.4, lean=-1.0)
        k.add(r, (0, -34, -0.8), (6, 5, 7), w(-0.04, 5), p=3.0)
        k.add(r, (0, 16, 3), (4, 17, 2), w(0.14, 8), p=6.0)
        for y in (10, 21):
            k.add(r, (0, y, 0.6), (7, 5, 8), wound(seed=y + 3), p=5.0)
        k.add(r, (0, -14, -0.3), (6, 14, 6), wound("crim", 3, 0.0), p=5.0)
        i = lambda b, s, dec=(): metal("iron", b, s, [rusty(s)] + list(dec))
        k.add(r, (0, 44, 0), (7, 13, 10), i(-0.02, 4), p=4.0)
        k.add(r, (0, 44, -7), (6, 10, 5), i(-0.06, 5), p=3.4)
        k.add(r, (0, 45, 8), (5, 12, 8), i(0.02, 6), p=4.0)
        k.add(r, (0, 44, 14), (4, 17, 6), i(0.05, 7), p=5.0)
        k.add(r, (0, 43, 19), (3, 22, 6), notched(i(0.10, 8, [edged("iron")]), (4, 4), 4), p=6.0)
        k.add(r, (0, 52, 0), (4, 3, 6), w(0.16, 9), p=4.0)
        rag = k.add(r, (0, 36, -2), (1, 15, 6), cloth("crim", 0.04, 6), offset=(0, -7, -1), rot=q_axis("x", 12), p=6.0)
        k.add(rag, (0, -13, -1), (1, 6, 4), cloth("crim", -0.04, 8), offset=(0, -2, 0), rot=q_axis("x", -16), p=6.0)
        return k.done()
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    if step == 2:                       # a war axe: a long beard of steel, a beak behind, a coal alight in its eye
        st = lambda b, s, dec=(): metal("steel", b, s, dec)
        k.shaft(-38, 56, wood("oak", -0.16, 2), 5)
        for y in range(-26, 8, 8):
            k.add(r, (0, y, 0), (6, 6, 6), leather(0.02 + 0.03 * (y % 3), y + 40, key="crim"), p=5.0)
        for y, h, w in ((-39, 6, 8), (10, 3, 7), (30, 3, 7), (57, 5, 7)):
            k.add(r, (0, y, 0), (w, h, w), g(0.02, y + 50), p=4.0)
        k.add(r, (0, 62, 0), (4, 8, 4), st(0.06, 3), p=3.0)
        k.add(r, (0, 44, 0), (8, 20, 9), st(-0.10, 4), p=4.0)
        c = (0, 46, -6)
        for i, (a, r0, r1, t) in enumerate(((58, 12, 32, 9), (40, 11, 33, 11), (20, 10, 33, 12), (0, 10, 33, 12), (-20, 10, 34, 12), (-39, 13, 36, 12), (-55, 20, 38, 10))):
            k.spoke(r, c, a, r0, r1, t, 4 + i % 2, st(0.0, 5 + i, [edged("steel", 3.0), inlay("gold", -2.5 if i < 5 else -4, 0.9)]), p=6.0, cast=False)
        for r0, r1, t in ((4, 11, 9), (11, 17, 6), (17, 22, 3)):
            k.spoke(r, (0, 47, 0), 180 - 6 * (r0 > 4), r0, r1, t, 5, st(-0.02, r0), p=4.0, cast=False)
        k.lit(r, (0, 46, 1), (9, 6, 6), glows(D.HOT, heart(0.36, 0.80, 5)), rot=q_axis("x", 45), name="Coal")
        rag = k.joint(r, (0, 30, -2), name="Rag")
        for s, x in ((1, 1.5), (-1, -1.5)):
            k.add(rag, (x, 0, 0), (1, 20, 6), cloth("crim", 0.04, 6 + s), offset=(0, -10, -1), rot=q_mul(q_axis("x", 10 + 6 * s), q_axis("z", s * 5)), p=6.0)
        k.moves = (180, lambda a: (sway(a, "Rag", 180, lambda s: q_axis("x", 6 * s), 2)))
        return k.done()
    # a great axe of black metal: both its edges are as hot as when they were made, and fire stands on it
    bk = lambda b, s, dec=(): metal("black", b, s, dec)
    k.shaft(-42, 60, bk(0.02, 2, [studs("gold", [(y, 0) for y in range(-46, 48, 7)], 0.6)]), 5)
    for y in range(-28, 10, 9):
        k.add(r, (0, y, 0), (7, 7, 7), leather(0.04, y + 40, key="crim"), p=5.0)
    for y, h, w in ((-43, 6, 9), (14, 4, 8), (31, 3, 8), (62, 6, 9)):
        k.add(r, (0, y, 0), (w, h, w), g(0.04, y + 50), p=4.0)
    k.add(r, (0, -49, 0), (4, 8, 4), g(0.0, 3), p=3.0)
    k.add(r, (0, 69, 0), (5, 10, 5), g(0.06, 4), p=3.0)
    k.add(r, (0, 47, 0), (10, 26, 12), bk(0.0, 4, [inlay("gold", 0, 1.0)]), p=4.0)
    c = (0, 48, 0)
    for s in (1, -1):
        for i, (a, r0, r1, t) in enumerate(((56, 26, 36, 7), (42, 18, 33, 10), (22, 9, 31, 12), (0, 7, 30, 12), (-22, 9, 31, 12), (-42, 19, 34, 10), (-57, 28, 38, 7))):
            at = 90 - s * (90 - a)
            k.spoke(r, c, at, r0, r1, t, 5 + i % 2, bk(0.04, 5 + i, [cracks("ember", 4 + i, 7.0, 0.09)]), p=6.0, cast=False)
            k.spoke(r, c, at, r1 - 1, r1 + 4, t, 3 + i % 2, glows(D.HOT, lambda p: 0.52 + 0.080 * p[..., 2]), lit=True)
    k.lit(r, c, (12, 9, 9), glows(D.HOT, heart(0.40, 0.92, 7)), rot=q_axis("x", 45), name="Heart")
    for i, (y, z, w, h, lean) in enumerate(((70, 20, 11, 22, -12), (70, -20, 11, 22, 12), (60, 28, 9, 16, -20), (60, -28, 9, 16, 20), (64, 0, 13, 26, 0))):
        k.flame(r, (0.6 * (i % 2), y, z), w, h, i + 1, rot=q_mul(q_axis("y", 90), q_axis("z", lean)), hot=0.95)
    rag = k.joint(r, (0, 31, -3), name="Rag")
    for s, x in ((1, 2), (-1, -2)):
        k.add(rag, (x, 0, 0), (1, 25, 7), cloth("crim", 0.04, 6 + s, [star_on("gold", (-6, 0), 2)]), offset=(0, -12, -1), rot=q_mul(q_axis("x", 10 + 6 * s), q_axis("z", s * 5)), p=6.0)
    k.moves = (240, lambda a: (sway(a, "Rag", 240, lambda s: q_axis("x", 6 * s), 3), licks(a, k, 240, k.stride)))
    return k.done()


def blade(step):
    """The same hands may carry a great blade instead (Hester): longer than an arm, red where the axe is red, and at last as hot at its edges."""
    k = Kit("R-Attachment", 13)
    r = k.root
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    if step == 1:                       # an old duelling sword with a bite out of it; its guard was mended with wire
        i = lambda b, s, dec=(): metal("iron", b, s, [rusty(s, 0.40)] + list(dec))
        k.add(r, (0, -24, 0), (6, 6, 6), i(0.0, 4), p=3.0)
        k.add(r, (0, -7, 0), (5, 28, 5), wound("crim", 3, -0.02), p=5.0)
        k.add(r, (0, 9, 0), (6, 4, 27), i(-0.02, 5), rot=q_axis("x", -3), p=4.0)
        k.add(r, (0, 9, 5), (7, 6, 6), wound("cord", 2, 0.04), p=5.0)
        k.add(r, (0, 26, 0), (3, 30, 9), i(0.10, 6, [fuller("iron")]), p=6.0)
        k.add(r, (0, 54, 0), (3, 27, 8), notched(i(0.12, 7, [fuller("iron")]), (-4, 5), 2.4), p=6.0)
        k.add(r, (0, 70, 0), (3, 6, 6), i(0.14, 8), p=5.0)
        k.add(r, (0, 74, 0.6), (3, 4, 3), i(0.18, 9), p=4.0)
        return k.done()
    if step == 2:                       # steel as broad as a palm, a red stone alight over the guard, a ribbon at the hilt
        st = lambda b, s, dec=(): metal("steel", b, s, dec)
        k.add(r, (0, -27, 0), (7, 7, 7), g(0.04, 5), rot=q_axis("x", 45), p=3.0)
        k.add(r, (0, -8, 0), (5, 31, 5), leather(0.04, 3, key="crim"), p=5.0)
        for y in (-20, -8, 4):
            k.add(r, (0, y, 0), (6, 2, 6), g(0.0, y + 30), p=5.0)
        k.add(r, (0, 10, 0), (7, 7, 15), g(0.05, 6), p=4.0)
        for s in (1, -1):
            k.spoke(r, (0, 10, 0), 90 - s * 70, 6, 22, 5, 6, g(0.08, 7 + s), p=4.0)
        k.lit(r, (0, 11, 0), (9, 6, 6), glows(D.HOT, heart(0.34, 0.80, 5)), rot=q_axis("x", 45), name="Stone")
        k.add(r, (0, 22, 0), (4, 18, 16), st(-0.10, 8, [fuller("steel", "gold", 0.8)]), p=6.0)
        k.add(r, (0, 46, 0), (4, 32, 14), st(0.0, 9, [fuller()]), p=6.0)
        k.add(r, (0, 71, 0), (4, 20, 12), st(0.04, 10, [fuller()]), p=6.0)
        k.add(r, (0, 83, 0), (3, 6, 8), st(0.08, 11), p=5.0)
        k.add(r, (0, 88, 0), (3, 5, 4), st(0.12, 12), p=4.0)
        rag = k.joint(r, (0, -24, -2), name="Rag")
        for s, x in ((1, 1.5), (-1, -1.5)):
            k.add(rag, (x, 0, 0), (1, 18, 5), cloth("crim", 0.04, 6 + s), offset=(0, -9, -1), rot=q_mul(q_axis("x", 14 + 8 * s), q_axis("z", s * 6)), p=6.0)
        k.moves = (180, lambda a: sway(a, "Rag", 180, lambda s: q_axis("x", 7 * s), 2))
        return k.done()
    bk = lambda b, s, dec=(): metal("black", b, s, dec)     # black, wider toward its end than at the hilt, both edges as hot as when it was made
    k.add(r, (0, -31, 0), (8, 8, 8), g(0.04, 5), rot=q_axis("x", 45), p=3.0)
    k.add(r, (0, -10, 0), (6, 36, 6), leather(0.04, 3, key="crim"), p=5.0)
    for y in (-25, -14, -3, 7):
        k.add(r, (0, y, 0), (7, 2, 7), g(0.0, y + 40), p=5.0)
    k.add(r, (0, 12, 0), (9, 8, 20), bk(0.06, 6, [inlay("gold", 0, 1.0)]), p=4.0)
    for s in (1, -1):
        k.spoke(r, (0, 12, 0), 90 - s * 60, 9, 27, 7, 7, bk(0.08, 7 + s), p=4.0)
        k.spoke(r, (0, 21, s * 23), 90 - s * 20, 0, 10, 5, 5, g(0.10, 9 + s), p=3.4)
    k.lit(r, (0, 14, 0), (11, 8, 8), glows(D.HOT, heart(0.40, 0.92, 7)), rot=q_axis("x", 45), name="Heart")
    hot = glows(D.HOT, lambda p: 0.44 + 0.10 * np.abs(p[..., 2]))
    for i, (y, h, w) in enumerate(((27, 20, 15), (46, 20, 17), (65, 20, 19), (83, 18, 18))):
        k.add(r, (0, y, 0), (5 - i % 2, h, w), bk(0.02, 8 + i, [cracks("ember", 4 + i, 7.0, 0.08)]), p=6.0)
        for s in (1, -1):
            k.lit(r, (0, y, s * (w / 2 + 1.5)), (3, h, 4), glows(D.HOT, lambda p, s=s: 0.62 + 0.10 * s * p[..., 2]))
    for i, (y, h, w) in enumerate(((94, 5, 15), (98, 4, 10), (101, 4, 5))):
        k.lit(r, (0, y, 0), (4 - i % 2, h, w), hot)
    for i, (y, z, w, h, lean) in enumerate(((60, 10, 9, 20, -10), (60, -10, 9, 20, 10), (88, 5, 10, 24, -4), (86, -6, 9, 20, 6))):
        k.flame(r, (0.6 * (i % 2), y, z), w, h, i + 1, rot=q_mul(q_axis("y", 90), q_axis("z", lean)), hot=0.95)
    k.moves = (240, lambda a: licks(a, k, 240, k.stride))
    return k.done()


# ------------------------------------------------------------------------------------------------ the Tank's sword and shield
def fuller(key="steel", line=None, wide=1.0):
    """A blade's groove: dark down its middle, or a line of another metal in it; both its edges ground bright."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q, h = mid(ctx), ctx.mass.half
        z = np.abs(q[..., 2])
        c = np.where((z < wide + 0.9)[..., None], c * 0.60, c)
        if line:
            c = np.where((z < wide)[..., None], P[line + "4"], c)
        c = np.where((z > h[2] - 2.0)[..., None], P[key + "5"] * 0.7 + P[key + "4"] * 0.3, c)
        return np.where(((z > h[2] - 3.0) & (z <= h[2] - 2.0))[..., None], c * 0.80, c)
    return f


def sword(step):
    k = Kit("R-Attachment", 14)
    r = k.root
    if step == 1:                       # a militia sword: short, chipped, a guard of plain iron, its grip bound with cord
        i = lambda b, s, dec=(): metal("iron", b, s, [rusty(s, 0.36)] + list(dec))
        k.add(r, (0, -12, 0), (6, 6, 7), wood("oak", 0.04, 5), p=3.0)
        k.add(r, (0, -1, 0), (5, 16, 5), wound("cord", 3, -0.04), p=5.0)
        k.add(r, (0, 9, 0), (6, 4, 21), i(-0.04, 4), rot=q_axis("x", 4), p=4.0)
        k.add(r, (0, 21, 0), (3, 20, 9), i(0.10, 5, [fuller("iron")]), p=6.0)
        k.add(r, (0, 40, 0.3), (3, 18, 8), notched(i(0.12, 6, [fuller("iron")]), (3, 4), 2), p=6.0)
        k.add(r, (0, 51, 0.5), (3, 6, 6), i(0.14, 7), p=5.0)
        k.add(r, (0, 55, 0.8), (3, 4, 3), i(0.18, 8), p=4.0)
        return k.done()
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    st = lambda b, s, dec=(): metal("steel", b, s, dec)
    if step == 2:                       # a knight's sword: a golden guard that hangs down like two leaves, a blue stone that shines in it
        k.add(r, (0, -14, 0), (7, 7, 7), g(0.04, 5), rot=q_axis("x", 45), p=3.0)
        k.add(r, (0, -1, 0), (5, 18, 5), leather(0.04, 3, key="navy"), p=5.0)
        for y in (-7, 5):
            k.add(r, (0, y, 0), (6, 2, 6), g(0.0, y + 20), p=5.0)
        k.add(r, (0, 10, 0), (7, 6, 12), g(0.06, 6), p=4.0)
        for s in (1, -1):
            k.spoke(r, (0, 11, 0), 90 - s * 78, 5, 17, 5, 6, g(0.08, 7 + s), p=4.0)
            k.spoke(r, (0, 9.5, s * 15), 90 - s * 112, 0, 8, 4, 5, g(0.12, 9 + s), p=3.4)
        k.lit(r, (0, 11, 0), (9, 5, 5), glows(["#0c1f5a", "#1f4fc0", "#4a92f4", "#8cc8ff", "#d2efff", "#ffffff"], heart(0.30, 0.86, 4)), rot=q_axis("x", 45), name="Stone")
        k.add(r, (0, 27, 0), (4, 28, 12), st(0.0, 8, [fuller()]), p=6.0)
        k.add(r, (0, 52, 0), (4, 23, 11), st(0.04, 9, [fuller()]), p=6.0)
        k.add(r, (0, 66, 0), (3, 6, 8), st(0.08, 10, [fuller()]), p=5.0)
        k.add(r, (0, 71, 0), (3, 5, 4), st(0.12, 11), p=4.0)
        return k.done()
    # a sword as broad as a hand is long: two golden wings for a guard, and down its middle a line of light that breathes
    k.add(r, (0, -17, 0), (8, 8, 8), g(0.04, 5), rot=q_axis("x", 45), p=3.0)
    k.add(r, (0, -17, 0), (9, 4, 4), g(0.14, 6), rot=q_axis("x", 45), p=3.0)
    k.add(r, (0, -2, 0), (6, 20, 6), leather(0.04, 3, key="navy"), p=5.0)
    for y in (-9, -2, 5):
        k.add(r, (0, y, 0), (7, 2, 7), g(0.0, y + 20), p=5.0)
    k.add(r, (0, 11, 0), (8, 8, 14), g(0.04, 6), p=4.0)
    for s in (1, -1):                                                                                              # the guard: three feathers a side
        for i, (a, n, t) in enumerate(((52, 24, 6), (24, 22, 5), (-4, 17, 6))):
            q = k.spoke(r, (0, 10, s * 4), 90 - s * (90 - a), 2, n, 6, t, metal("gold", 0.02 + 0.05 * i, 8 + i, [feathered("gold", True)]), p=5.0, cast=False)
    k.add(r, (0, 22, 0), (6, 16, 17), metal("navy", 0.02, 9, [fuller("gold")]), p=5.0)
    k.add(r, (0, 45, 0), (4, 32, 16), st(0.0, 10, [fuller("steel", None, 2.4)]), p=6.0)
    k.add(r, (0, 70, 0), (4, 20, 14), st(0.04, 11, [fuller("steel", None, 2.0)]), p=6.0)
    k.add(r, (0, 82, 0), (3, 8, 10), st(0.10, 12), p=5.0)
    k.add(r, (0, 87, 0), (3, 6, 6), st(0.14, 13), p=4.0)
    k.add(r, (0, 91, 0), (2, 4, 3), st(0.18, 14), p=4.0)
    k.lit(r, (0, 45, 0), (5, 34, 3), glows(D.LIGHT, lambda p: 0.70 - 0.006 * p[..., 1] - 0.08 * np.abs(p[..., 2])), name="Line")
    k.lit(r, (0, 69, 0), (5, 14, 2), glows(D.LIGHT, lambda p: 0.52 - 0.016 * p[..., 1]), name="LineTip")
    k.lit(r, (0, 23, 0), (8, 7, 7), glows(D.LIGHT, heart(0.44, 0.92, 5)), rot=q_axis("x", 45), name="Sun")
    k.moves = (180, lambda a: [a.stretch(n, round(180 * i / 8), (1, 1, 1 + 0.35 * math.sin(TAU * i / 8 - 1.2 * (n == "LineTip"))), smooth=True) for n in ("Line", "LineTip") for i in range(9)])
    return k.done()


def field(step, daisy=False):
    """A shield's two broad sides, by where a texel lies on the whole of it, so that its boxes show no joints. Outside: planks, or a navy field with the
    band's chevrons; inside: planks, a grip's shadow, and on Nell's a daisy."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        y, z = ctx.P[..., 1], ctx.P[..., 2]
        lit = np.clip(0.50 + 0.007 * y - 0.003 * z, 0.1, 0.95)
        oak = [(i / 5, P["oak%d" % i]) for i in range(6)]
        board = np.floor((z + 40) / 8).astype(int)
        wood_ = S.ramp(oak, np.clip(lit - 0.10 + 0.12 * (bust3.cell_rand(board, 3 + step) - 0.5) + 0.09 * np.sin(y * 0.5 + board * 2.1) * np.sin(z * 2.2 + board), 0, 1))
        wood_ = np.where((np.abs((z + 40) % 8 - 0.5) < 0.6)[..., None], wood_ * 0.5, wood_)
        if ctx.face == "left":
            out = wood_ * 0.92
            if step > 1:                                        # lined with the watch's own blue, nailed along its edge
                out = S.ramp([(i / 5, P["navy%d" % i]) for i in range(6)], np.clip(lit - 0.12 + 0.07 * np.sin(z * 0.55 + y * 0.2), 0, 1))
                w = np.interp(y, (-47, -32, -4, 40) if step == 3 else (-33, -21, 0, 30), (5, 17, 24, 23) if step == 3 else (5, 16, 23, 23))
                nail = (np.abs(np.abs(z) - w + 4) < 1.1) & (np.abs((y + 60) % 8 - 4) < 1.1)
                out = np.where(nail[..., None], P["gold4"], out)
            if daisy:
                r, t = np.hypot(y - 2, z), np.arctan2(y - 2, z)
                out = np.where(((r < 11 + 6 * np.abs(np.cos(t * 4))) & (r > 3.5))[..., None], P["white5"] * np.clip(0.80 + 0.22 * np.abs(np.cos(t * 4)), 0, 1)[..., None], out)
                out = np.where((r <= 5.2)[..., None], P["gold3"], out)
            return out
        if step == 1:
            out = np.where((np.abs(y - 3 + 0.25 * z) < 4)[..., None], S.ramp([(i / 5, P["navy%d" % i]) for i in range(6)], np.clip(lit + 0.10, 0, 1)) * 0.7 + wood_ * 0.3, wood_)      # what is left of a painted bar
            return out
        navy = S.ramp([(i / 5, P["navy%d" % i]) for i in range(6)], np.clip(lit - 0.06 + 0.05 * np.sin(z * 0.3 + y * 0.12), 0, 1))
        out = navy
        for top, thick in ((13, 7), (-1, 7)) if step == 2 else ((20, 7), (6, 7)):                            # two chevrons, points up: the mark of the watch
            d = (top - np.abs(z) * 0.75) - y
            gold = S.ramp([(i / 5, P["gold%d" % i]) for i in range(6)], np.clip(0.86 - 0.11 * d + 0.004 * y, 0, 1))
            on = (d >= 0) & (d < thick)
            out = np.where(on[..., None], gold, out)
            out = np.where(((d >= thick) & (d < thick + 1.4))[..., None], out * 0.55, out)
        return out
    return f


def shield(step, daisy=False):
    k = Kit("L-Attachment", 16)
    r = k.root
    cx = 3.5
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    if step == 1:                       # a round thing of planks, its iron rim half gone, a crack laced up with cord, a patch nailed on
        face = M3.painted(P, keys("oak"), contrast=1.4, bias=-0.1, decorate=[field(1, daisy)])
        i = lambda b, s, dec=(): metal("iron", b, s, [rusty(s, 0.30)] + list(dec))
        for n, (y, z) in enumerate(((46, 20), (20, 46), (36, 36))):
            q = k.add(r, (cx, 0, 0), (5 - n * 0, y, z), face, p=9.0)
            q.shape.stretch = (1 - 0.06 * n, 1, 1)
        for a in (90, 135, 180, 225, 0):
            k.spoke(r, (cx, 0, 0), a, 21, 25, 19, 7, i(0.02, int(a) + 3), p=5.0, cast=False)
        k.add(r, (cx + 3, 0, 0), (4, 13, 13), i(0.04, 5), p=3.0)
        k.add(r, (cx + 5.4, 0, 0), (3, 8, 8), i(0.12, 6), p=3.0)
        k.add(r, (cx + 2.4, -13, 9), (2, 11, 12), i(0.0, 7, [studs("iron", ((3, 4), (-3, -4), (3, -4), (-3, 4)))]), rot=q_axis("x", 14), p=6.0)
        for j in range(3):
            k.add(r, (cx + 2.6, 15 - 5 * j, -9 + 1.5 * j), (2, 2, 9), wound("cord", 2, 0.06, j), rot=q_axis("x", 24 - 40 * (j % 2)), p=5.0)
        k.add(r, (cx - 4, 0, -8), (3, 5, 9), leather(0.0, 3), p=6.0)
        return k.done()
    if step == 2:                       # a knight's shield: navy under two gold chevrons, a rim of steel, a boss
        face = M3.painted(P, keys("navy"), contrast=1.4, decorate=[field(2, daisy)])
        rows = ((29, 14, 46), (14, 0, 46), (0, -12, 42), (-12, -21, 33), (-21, -28, 22), (-28, -33, 10))
        rim = lambda s: metal("steel", 0.04, s)
        k.add(r, (cx, 0, 0), (5, 2, 2), face, p=9.0)
        for n, (y1, y0, w) in enumerate(rows):
            k.add(r, (cx, (y0 + y1) / 2, 0), (5, y1 - y0, w), face, p=9.0)
            for s in (1, -1):
                k.add(r, (cx, (y0 + y1) / 2, s * (w / 2 + 0.5)), (7 - n % 2, y1 - y0 + (2 if n > 1 else 0), 4), rim(n + 5 * s), rot=q_axis("x", s * (0, 0, 12, 22, 34, 40)[n]), p=4.0, cast=False)
        k.add(r, (cx, 30, 0), (7, 4, 50), rim(9), p=5.0)
        k.add(r, (cx + 3, 2, 0), (4, 12, 12), g(0.0, 5), rot=q_axis("x", 45), p=3.0)
        k.add(r, (cx + 5.6, 2, 0), (3, 7, 7), g(0.12, 6), rot=q_axis("x", 45), p=3.0)
        for z in (-19, 0, 19):
            k.add(r, (cx + 3.4, 30, z), (3, 4, 4), g(0.08, z + 30), p=3.0)
        k.add(r, (cx - 4, 0, -10), (3, 5, 10), leather(0.0, 3), p=6.0)
        return k.done()
    # a wall with wings: as tall as he is to the chest, gold round navy, and a sun in its middle
    face = M3.painted(P, keys("navy"), contrast=1.4, decorate=[field(3, daisy)])
    rows = ((38, 18, 46), (18, -4, 48), (-4, -20, 43), (-20, -32, 34), (-32, -41, 23), (-41, -47, 11))
    for n, (y1, y0, w) in enumerate(rows):
        k.add(r, (cx, (y0 + y1) / 2, 0), (6, y1 - y0, w), face, p=9.0)
        for s in (1, -1):
            k.add(r, (cx, (y0 + y1) / 2, s * (w / 2 + 0.5)), (9 - n % 2, y1 - y0 + (3 if n > 1 else 0), 5), g(0.0, n + 5 * s), rot=q_axis("x", s * (0, 0, 12, 24, 36, 42)[n]), p=4.0, cast=False)
    for s in (1, -1):                                                                                              # its upper edge rises to the middle; a wing on each shoulder
        k.add(r, (cx, 41, s * 12.5), (9, 6, 26), g(0.04, 9 + s), rot=q_axis("x", -s * 12), p=5.0)
        for i, (a, n, t) in enumerate(((68, 23, 6), (44, 22, 5), (18, 18, 6))):
            k.spoke(r, (cx, 27 - 6 * i, s * 23), 90 - s * (90 - a), 0, n, 9, t, mat("white", 1.5, 0.0, [mottle(5.0, 0.05, i)], [feathered("gold")]), p=5.0, cast=False)
    k.add(r, (cx, 46, 0), (10, 9, 9), g(0.10, 12), rot=q_axis("x", 45), p=3.0)
    for a in range(0, 360, 45):                                                                                    # the sun: a stone that shines, eight rays of gold
        k.spoke(r, (cx + 3.2, -4, 0), a, 8, 17 if a % 90 == 0 else 14, 5, 4, g(0.10, a), p=3.4, cast=False)
    k.add(r, (cx + 3, -4, 0), (5, 17, 17), g(0.0, 13), rot=q_axis("x", 45), p=3.0)
    k.lit(r, (cx + 5.5, -4, 0), (5, 11, 11), glows(D.LIGHT, heart(0.46, 0.94, 7)), rot=q_axis("x", 45), name="Sun")
    k.lit(r, (cx + 6.5, -4, 0), (5, 8, 8), glows(D.LIGHT, heart(0.60, 0.98, 6)), name="SunHeart")
    k.add(r, (cx - 5, 0, -12), (3, 5, 11), leather(0.0, 3), p=6.0)
    k.moves = (180, lambda a: turn_about_x(a, "Sun", 180))
    return k.done()


# ------------------------------------------------------------------------------------------------ the Ranger's bow and quiver
def bow(step):
    """On the joints the game's bow clips move (the forge's bow, which was drawn in his game): its limbs run along the handle's own x, its string and the
    arrow hang from them. What makes it larger from step to step is what grows on the limbs, never their joints."""
    k = Kit("L-Attachment", 18)
    r = k.root
    h2 = (0.5, -0.5, -0.5, 0.5)                                # the handle's x is up, its y looks back
    proj = k.joint(r, (0, 41, -8), name="Origin_Projectile")
    item = k.joint(proj, (0, -41, 2), name="Origin_Item")
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    limb = {1: lambda b, s: wood("cord", b + 0.10, s), 2: lambda b, s: wood("oak", b - 0.06, s), 3: lambda b, s: metal("leaf", b - 0.24, s, [studs("gold", [(0, 0)], 0.6)])}[step]
    grip = {1: wound("leaf", 3, -0.04), 2: leather(0.04, 3, key="orng"), 3: leather(0.04, 3, key="orng")}[step]
    han = k.add(item, (0, 0, 6), (30, 6 if step == 1 else 5, 6 if step == 1 else 5), limb(-0.02, 2), rot=h2, p=5.0, name="Handle")
    k.add(han, (0, 0, 0), (13, 7, 7), grip, p=5.0)
    if step > 1:
        for x in (8, -8):
            k.add(han, (x, 0, 0), (2 + step - 2, 7, 7), g(0.04, x + 20), p=5.0)
    cord = lambda: mat("cord" if step < 3 else "gold", 1.1, 0.12)
    for s, part in ((1, "Top"), (-1, "Bot")):
        q = lambda deg, s=s: q_axis("z", s * deg)
        one = k.add(han, (s * 17, 0, 0), (14, 5, 4 + (step == 1)), limb(0.02, 4 + s), offset=(s * 6, 0, 0), rot=q(22.5), p=5.0, name="Bow-" + part)
        k.add(one, (s * 7, 0, 0), (13, 4, 3 + (step == 1)), limb(0.06, 6 + s), offset=(s * 6.5, 0.5, 0), p=5.0)
        two = k.joint(one, (s * 19, 2, 0), q(67.5), name="Bow-%s2" % part)
        k.add(two, (0, 0, 0), (6 + 2 * (step > 1), 3, 3), limb(0.10, 8 + s), offset=(s * 2.5, 0, 0), rot=q(-53.1), p=5.0)
        k.add(two, (s * 3, -4, 0), (3, 4, 4), wound("cord", 2, 0.1) if step == 1 else g(0.10, 9), p=4.0)
        if step < 3:
            k.add(two, (s * 3, -4, 0), (44, 1, 1), cord(), offset=(-s * 22, 0, 0), rot=q(-90), p=6.0, cast=False, name="Rope-" + part)
        else:                                                   # a string of light
            k.lit(two, (s * 3, -4, 0), (44, 1, 1), glows(rgb_orange(), lambda p: 0.66 + 0 * p[..., 0]), offset=(-s * 22, 0, 0), rot=q(-90), name="Rope-" + part)
        if step == 1:                                           # a knot, a twig that still has its leaf
            k.add(one, (s * 6, 0, 0), (5, 7, 7), wound("leaf", 2, 0.0), p=4.0)
            k.add(one, (s * 21, 2, 0), (16, 4, 4), limb(0.14, 20 + s), offset=(s * 7, 0, 0), rot=q(-34), p=5.0)       # the tips bend away from the string again, and are capped with horn
            k.add(one, (s * 32, -7, 0), (6, 6, 5), mat("orng", 1.5, -0.10), offset=(s * 2, 0, 0), rot=q(-58), p=3.6)
            if s > 0:
                k.add(one, (12, 3, 0), (3, 7, 3), limb(0.12, 12), offset=(0, 3, 0), rot=q_axis("z", -30), p=5.0)
                k.add(one, (14, 8, 0), (7, 10, 2), mat("leaf", 1.5, 0.0, [], [ribbed("leaf")]), offset=(0, 4, 0), rot=q_axis("z", -40), p=4.0)
        elif step == 2:                                         # bronze leaves lie along the limbs, their points past the nocks; an ember of copper light at each end
            for i, (x, n, a, w) in enumerate(((1, 18, -30, 7), (10, 18, -32, 7), (19, 16, -34, 6))):
                k.add(one, (s * x, -2, 0), (n, w, 2 + i % 2), metal("gold", -0.12 + 0.05 * i, 5 + i, [ribbed()]), offset=(s * n / 2, -1, 0), rot=q(a), p=5.0, cast=False)
            k.lit(one, (s * 2, -1, 0), (5, 5, 7), glows(rgb_orange(), heart(0.34, 0.80, 4)), rot=q_axis("z", 45))
        else:                                                   # two wings of green metal and gold, each feather's end alight; the string is a line of light
            for i, (x, y, n, a, w) in enumerate(((-4, -1, 20, -58, 9), (4, -2, 25, -50, 10), (13, -2, 28, -44, 9), (22, -1, 27, -36, 8))):
                f = k.add(one, (s * x, y, 0), (n, w, 3 - i % 2), mat("leaf", 1.7, -0.34 + 0.05 * i, [mottle(6.0, 0.05, i)], [ribbed("leaf", "gold")]), offset=(s * n / 2, 0, 0), rot=q(a), p=5.0, cast=False)
                k.lit(f, (s * (n + 1), 0, 0), (5, w - 4, 4 - i % 2), glows(rgb_orange(), lambda p, s=s: 0.44 - 0.05 * p[..., 0] * s))
            k.lit(one, (s * 0, -1, 0), (7, 7, 8), glows(rgb_orange(), heart(0.36, 0.86, 5)), rot=q_axis("z", 45))
    arrow = k.joint(han, (0, -24, 5), q_axis("z", -90), name="ARROW-PLACEHOLDER")                               # the game shows its own arrow here as the bow is drawn
    del arrow
    return k.done()


def rgb_orange():
    return ["#7a2406", "#c44c0c", "#f28420", "#ffb648", "#ffe08c", "#fff6d2", "#ffffff"]


def ribbed(key="gold", edge=None):
    """A leaf or a feather of metal along a bow's limb: a rib down its length, its outer edge pale or of another metal."""
    def f(ctx, c):
        if ctx.face not in ("front", "back"):
            return c
        q, h = mid(ctx), ctx.mass.half
        y = q[..., 1]
        c = np.where((np.abs(y) < 0.6)[..., None], c * 0.62, c)
        c = np.where(((np.floor(q[..., 0]) + np.floor(np.abs(y))) % 5 == 0)[..., None], c * 0.86, c)
        return np.where((np.abs(y) > h[1] - 1.3)[..., None], P[(edge or key) + "4"] * np.where(y > 0, 0.72, 1.0)[..., None], c)
    return f


HELD = {"staff_mage": staff_mage, "staff_ice": lambda step, **how: staff_mage(step, ICE, "rime", **how), "staff_healer": staff_healer, "staff_lantern": staff_lantern, "axe": axe, "blade": blade, "sword": sword, "shield": shield,
        "shield_daisy": lambda step: shield(step, True), "bow": bow}


# ------------------------------------------------------------------------------------------------ what they wear
def hem(key="gold", foot=2, sides=0):
    """A border along the foot of a cloth, and down its sides."""
    def f(ctx, c):
        if ctx.face in ("top", "bottom") or ctx.h < 6:
            return c
        sh = shade_of(ctx)
        m = np.zeros((ctx.h, ctx.w), bool)
        m[-foot:] = True
        if sides and ctx.w > 6:
            m[:, :sides] = m[:, -sides:] = True
        near = np.zeros_like(m)
        near[:-1] |= m[1:]
        c = np.where((near & ~m)[..., None], c * 0.6, c)
        return np.where(m[..., None], P[key + "3"] * 0.6 * sh + P[key + "4"] * 0.4 * sh, c)
    return f


def on_front(sign):
    """The same drawing on the front and the back of a cloth: sign(x, y) is a palette's colour or None, from the block's middle."""
    def f(ctx, c):
        if ctx.face not in ("front", "back"):
            return c
        q = mid(ctx)
        for y in range(ctx.h):
            for x in range(ctx.w):
                k = sign(q[y, x, 0], q[y, x, 1])
                if k is not None:
                    c[y, x] = P[k]
        return c
    return f


def belt(cls):
    """The first thing that is theirs: a sash in the class's colour, and at the right hip, where the fight's eye sees it, what they live by."""
    k = Kit("Pelvis", 21)
    r = k.root
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    key = {"Mage": "vio", "Warrior": "crim", "Healer": "white", "Tank": "navy", "Ranger": "leaf"}[cls]
    k.add(r, (0, 4, 0), (30, 7, 22), cloth(key, 0.02, 4, [hem("gold" if cls != "Ranger" else "orng", 1)]), p=8.0)
    tail = lambda x, z, n, lean, w=9, dec=(), name=None: k.add(r, (x, 1, z), (1 if abs(x) > 14 else w, n, w if abs(x) > 14 else 1), cloth(key, 0.02, int(n + abs(x)), [hem("gold" if cls != "Ranger" else "orng", 3)] + list(dec)),
                                                               offset=(0, -n / 2, 0), rot=lean, p=6.0, name=name)
    if cls == "Mage":                   # a book of spells on a strap, a star on its cover
        tail(-15.6, 6, 21, q_axis("z", -5), 8)
        b = k.joint(r, (-17.5, 1, -3), q_axis("z", -4), name="Book")
        k.add(b, (0, -1, 0), (2, 6, 5), leather(0.0, 5), p=6.0)
        k.add(b, (0, -12, 0), (7, 17, 14), cloth("vio", -0.06, 6, [star_on("gold", (0, 0), 5)]), p=9.0)
        k.add(b, (0.2, -12, 0.8), (5, 15, 14), mat("birch", 1.2, 0.0), p=9.0)
        for y in (-5, -19):
            for z in (-6, 6):
                k.add(b, (0, y, z), (8, 4, 4), g(0.06, 5), p=4.0)
    elif cls == "Warrior":              # a sash knotted at the hip, an iron buckle, two tails that have been through something
        k.add(r, (0, 4, 11.6), (12, 11, 3), metal("iron", 0.04, 5, [bevel(0.1, 0.3)]), p=3.0)
        k.add(r, (0, 4, 13), (7, 6, 2), g(0.0, 6), p=3.0)
        k.add(r, (-15.6, 3, 2), (5, 9, 9), cloth("crim", 0.08, 7), rot=q_axis("x", 30), p=3.0)
        tail(-16, 4, 26, q_mul(q_axis("z", -6), q_axis("x", 6)), 8)
        tail(-17, -1, 20, q_mul(q_axis("z", -9), q_axis("x", -8)), 7)
    elif cls == "Healer":               # a satchel with a leaf cross on it, a small bottle that shines
        k.add(r, (-17, -8, -1), (8, 14, 17), leather(0.04, 5), p=4.0)
        k.add(r, (-19, -4, -1), (6, 9, 18), leather(0.10, 6, [cross("leaf")]), p=4.0)
        k.add(r, (-21.6, -7, -1), (2, 4, 4), g(0.08, 5), p=3.0)
        k.add(r, (-15, 0, 9), (5, 7, 5), metal("silver", 0.04, 6), offset=(0, -1, 2), p=4.0)
        k.lit(r, (-15, -8, 11), (6, 9, 6), glows(D.MINT, heart(0.34, 0.80, 5)))
        tail(-15.6, -11, 18, q_axis("z", -4), 5)
    elif cls == "Tank":                 # a tabard before and behind with the watch's chevron, a broad belt with a gold plate
        chev = on_front(lambda x, y: "gold4" if 0 <= (4 - abs(x) * 0.7) - y < 3.4 else None)
        for z, lean in ((11.6, -5), (-11.6, 5)):
            tail(0, z, 27, q_axis("x", lean), 17, [chev])
        k.add(r, (0, 4, 0), (31, 5, 23), leather(0.0, 5), p=8.0)
        k.add(r, (0, 4, 12), (12, 9, 3), g(0.04, 6), p=3.4)
        k.add(r, (-16, 2, 1), (4, 11, 9), g(0.0, 7), p=4.0)
    else:                               # a hip cloth, a coil of rope, two pouches
        tail(-15.8, 2, 20, q_axis("z", -5), 13)
        k.add(r, (-17.6, 0, -4), (5, 15, 13), wound("cord", 3, 0.0), rot=q_axis("x", 12), p=3.0)
        k.add(r, (-18.4, 0, -4), (5, 8, 6), leather(-0.10, 6), rot=q_axis("x", 12), p=3.0)
        k.add(r, (-13, 0, 11), (9, 9, 6), leather(0.06, 7), p=3.4)
        k.add(r, (-13, 3, 11.6), (10, 4, 6), leather(0.12, 8), p=4.0)
        k.add(r, (-13, 1, 14.8), (3, 3, 2), g(0.06, 8), p=3.0)
    return k.done()


def shoulder(cls):
    """The second: a piece on the upper arms, the greater one on the right, toward the fight's eye. It goes with the arm."""
    k = Kit("R-Arm", 23)
    left = Node("L-Arm")
    k.roots.append(left)
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    for root, sx, big in ((k.root, -1, 1), (left, 1, 0)):
        lean = lambda a: q_axis("z", sx * -a)
        if cls == "Mage":               # three folds of midnight velvet, and on the right one a golden moon with a star in it
            for i, (y, w, h, d) in enumerate(((3, 13, 8, 17), (7, 14, 7, 18), (10, 12, 5, 16))):
                k.add(root, (sx * (2.5 + 0.4 * i), y, 0), (w, h, d), cloth("vio", -0.06 + 0.06 * i, 5 + i, [hem("gold", 2)]), rot=lean(12 + 4 * i), p=4.0)
            if big:
                c = (sx * 7, 19, 0)
                k.ring(root, c, 8, -215, 35, 6, 4, 4, g(0.06, 7), ends=0.5)
                k.lit(root, (c[0], c[1] + 1, 0), (6, 6, 6), glows(D.LIGHT, heart(0.44, 0.90, 5)), rot=q_axis("x", 45), name="Star")
        elif cls == "Warrior":          # black plate with a rim of gold, a mane of fur under it, two horns on the right
            k.add(root, (sx * 1.5, 11, 0), (15, 6, 20), mat("bark", 1.6, 0.10, [bust3.locks(2.6, 0.22, 3)]), rot=lean(8), p=3.0)
            for i, (y, w, h, d) in enumerate(((1, 12, 8, 16), (6, 14, 8, 18), (11, 14, 7, 18))):
                k.add(root, (sx * (3 + 0.5 * i), y, 0), (w, h, d), metal("black", 0.06 + 0.05 * i, 5 + i, [hem("gold", 1)]), rot=lean(10 + 4 * i), p=3.4)
            horn = lambda b, sd: mat("birch", 1.7, b - 0.16, [grain(2.4, 0.06, sd), mottle(4.0, 0.06, sd)])
            for z, tip in ((6, 1), (-6, -1)) if big else ((0, 0),):                                               # a horn out of its collar: thick, then it bends up, then its point
                k.add(root, (sx * 8, 11, z), (6, 5, 9), g(0.02, 9), rot=lean(24), p=3.0)
                a = k.add(root, (sx * 9, 12, z), (6, 10, 7), horn(-0.22, 9), offset=(0, 4, 0), rot=q_mul(lean(58), q_axis("x", tip * 10)), p=3.0)
                b = k.add(a, (0, 8, 0), (5, 9, 5), horn(-0.02, 10), offset=(0, 4, 0), rot=q_mul(lean(-34), q_axis("x", tip * 8)), p=3.0)
                k.add(b, (0, 8, 0), (3, 8, 3), horn(0.14, 11), offset=(0, 3, 0), rot=q_mul(lean(-22), q_axis("x", tip * 8)), p=3.0)
        elif cls == "Healer":           # white wings folded over the shoulder, a green leaf under them, a pearl that clasps them
            k.add(root, (sx * 2, 5, 0), (12, 11, 17), cloth("white", 0.0, 5, [hem("gold", 2)]), rot=lean(8), p=3.6)
            leaf_ = mat("leaf", 1.5, -0.16, [mottle(4.0, 0.06, 3)], [vein()])
            k.add(root, (sx * 7, 2, 0), (2, 9, 13), leaf_, rot=lean(16), p=4.0)
            for i, (z, y, n, a) in enumerate(((5, 11, 17, 16), (0, 12, 20, 0), (-5, 11, 17, -16)) if big else ((0, 11, 13, 0),)):
                k.add(root, (sx * (5 + 0.7 * i), y, z), (3, n, 9), feather_up(5 + i), offset=(0, n / 2 - 4, 0), rot=q_mul(lean(26), q_axis("x", a)), p=5.0)
            k.lit(root, (sx * 9, 8, 0), (4, 6, 6), glows(D.MINT, heart(0.40, 0.86, 5)), rot=q_axis("x", 45))
        elif cls == "Tank":             # plates as broad as the shield is high, navy in rims of gold, a sun on the right one
            for i, (y, w, h, d) in enumerate(((-3, 12, 8, 17), (3, 14, 9, 20), (10, 17, 10, 23))):
                k.add(root, (sx * (2.5 + 0.8 * i), y, 0), (w, h, d), metal("navy", -0.06 + 0.04 * i, 5 + i, [hem("gold", 2)]), rot=lean(6 + 4 * i), p=3.0)
            k.add(root, (sx * 1.0, 16, 0), (5, 10, 21), g(0.02, 8), rot=lean(-6), p=4.0)
            if big:
                c = (sx * 13, 11, 0)
                for a in range(0, 360, 60):
                    k.spoke(root, c, a, 3, 9, 3, 3, g(0.10, a), p=3.4, cast=False)
                k.lit(root, c, (5, 7, 7), glows(D.LIGHT, heart(0.46, 0.92, 5)), rot=q_axis("x", 45))
        else:                           # great leaves laid over each other from the neck outward, an orange one over each three, clasped with a drop of amber
            for i, (x, y, z, n, w, key, b, a, out) in enumerate(((7, 9, 7, 21, 12, "leaf", -0.30, 22, 24), (7, 9, -7, 21, 12, "leaf", -0.26, -22, 24), (8, 9, 0, 22, 13, "leaf", -0.20, 0, 30),
                                                                 (4, 13, 5, 14, 10, "orng", -0.24, 18, 40), (4, 13, -5, 14, 10, "orng", -0.20, -18, 40), (5, 14, 0, 15, 11, "leaf", -0.10, 0, 48))):
                k.add(root, (sx * x, y, z), (3, n, w), mat(key, 1.5, b, [mottle(4.0, 0.06, i)], [rib_down(key)]), offset=(0, -n / 2 + 1, 0), rot=q_mul(q_axis("z", sx * out), q_axis("x", a)), p=4.6)
            k.add(root, (sx * 0.5, 13, 0), (9, 5, 13), cloth("moss", 0.10, 6), rot=lean(8), p=3.2)
            if big:
                k.lit(root, (sx * 4, 16, 0), (5, 6, 6), glows(rgb_orange(), heart(0.44, 0.88, 5)), rot=q_axis("x", 45))
    return k.done()


def feather_up(seed):
    """A feather that stands: white from a cool foot, a gold end."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q, h = mid(ctx), ctx.mass.half
        foot = np.clip(0.40 - 0.6 * (q[..., 1] + h[1]) / (2 * h[1]), 0, 1)[..., None]
        c = c * (1 - foot) + P["white1"] * foot
        c = np.where((np.abs(q[..., 2]) < 0.6)[..., None], c * 0.8, c)
        return np.where((q[..., 1] > h[1] - 2.6)[..., None], P["gold3"], c)
    return mat("white", 1.5, -0.02, [mottle(5.0, 0.05, seed)], [f])


def rib_down(key):
    """A leaf that hangs: a pale rib down it, its foot cut to a point by its shade."""
    def f(ctx, c):
        if ctx.face not in ("left", "right"):
            return c
        q, h = mid(ctx), ctx.mass.half
        c = np.where((np.abs(q[..., 2]) < 0.6)[..., None], P[key + "4"], c)
        return np.where((np.abs(q[..., 2]) * 1.1 - q[..., 1] > h[1] + 1.0)[..., None], c * 0.45, c)
    return f


def quiver(step):
    """At the right shoulder, for from the fight's eye a bow at rest is seen from its end: the arrows say what they are, and how many, how good."""
    k = Kit("Chest", 25)
    r = k.root
    slung = q_axis("z", 26)
    g = lambda b=0.0, s=4, dec=(): metal("gold", b, s, dec)
    skin = {1: leather(-0.04, 3), 2: leather(0.02, 3), 3: metal("leaf", -0.18, 3, [hem("gold", 2, 1)])}[step]
    k.add(r, (0, 0, 0), (6, 50, 26), leather(-0.10, 8), rot=slung, p=8.0)
    n = {1: 26, 2: 32, 3: 36}[step]
    b = k.add(r, (-3, 1, -20), (11 + step, n, 9 + step), skin, rot=q_mul(slung, q_axis("x", -5)), p=5.0)
    if step == 1:
        k.add(b, (0, -4, 0), (13, 6, 11), wound("cord", 3, 0.0), p=5.0)
        k.add(b, (0, 11, 0), (14, 4, 12), leather(0.08, 6), p=4.0)
    else:
        k.add(b, (0, -n / 2, 0), (10 + step, 5, 8 + step), g(0.0, 5), p=4.0)
        k.add(b, (0, n / 2 - 1, 0), (14 + step, 5, 12 + step), g(0.06, 6), p=5.0)
        k.add(b, (0, -5, 0), (13 + step, 3, 11 + step), g(0.02, 7), p=6.0)
    if step == 3:                       # a wing of three green feathers behind its mouth
        for i, (a, m) in enumerate(((8, 19), (-14, 23), (-36, 19))):
            q = k.add(b, (-6 - i, 12, -5), (8, m, 2), metal("leaf", -0.10 + 0.06 * i, 8 + i, [ribbed("leaf", "gold")]), offset=(0, m / 2, 0), rot=q_axis("z", -a + 20), p=5.0, cast=False)
            k.lit(q, (0, m, 0), (5, 4, 3), glows(rgb_orange(), lambda p: 0.44 + 0.08 * p[..., 1]))
    arrows = {1: ((-3.0, 1, 13, 8, 0), (1.5, -2, 16, -2, -4), (3.5, 1.5, 11, -9, 5)), 2: ((-4.5, 1.5, 15, 9, 0), (-0.5, -2.5, 19, 3, -5), (3.5, 1, 14, -5, 4), (1, 3, 17, -1, 7), (-3, -1, 12, 14, -8)),
              3: ((-4.5, 1.5, 17, 9, 0), (-0.5, -2.5, 22, 3, -5), (3.5, 1, 16, -5, 4), (1, 3, 20, -1, 7), (4.5, -2, 13, -13, -3))}[step]
    for i, (x, z, up, lean, tip) in enumerate(arrows):
        shaft = k.add(b, (x, n / 2, z), (2, up, 2), wood("birch" if step == 3 else "oak", 0.06, i + 3), offset=(0, up / 2, 0), rot=q_mul(q_axis("z", lean), q_axis("x", tip)), p=6.0, cast=False)
        if step < 3:                    # vanes of cream with a red bar
            for t in (0, 90):
                k.add(shaft, (0, up, 0), (8, 11, 1), vane(i), rot=q_axis("y", 45 + t), p=6.0, cast=False)
        else:                           # vanes of light
            for t in (0, 90):
                k.lit(shaft, (0, up, 0), (8, 11, 1), glows(rgb_orange(), lambda p: 0.52 - 0.06 * np.abs(p[..., 0]) + 0.02 * p[..., 1]), rot=q_axis("y", 45 + t))
    return k.done()


def vane(seed):
    def f(ctx, c):
        i = np.mgrid[0:ctx.h, 0:ctx.w][0]
        c = np.where(((i + 2 + seed) % 6 < 2)[..., None], P["crim3"], c)
        return np.where((np.abs(np.mgrid[0:ctx.h, 0:ctx.w][1] - (ctx.w - 1) / 2) < 0.6)[..., None], c * 0.7, c) if ctx.w > 3 else c
    return mat("birch", 1.2, 0.08, [], [f])


# the third: a long cloak in the class's colours, paint of ours on the game's own long cape (gear3.cape), so that it swings as that does
def cape_paint(cls):
    import gear3
    gear3.P.update({k: P[k] for k in P})
    six_ = lambda n: tuple("%s%d" % (n, i) for i in range(6))
    gold = ("gold0", "gold1", "gold2", "gold3", "gold4")

    def mage(x, y):                     # a moon over the shoulder blades, stars that lie as they fell
        r = math.hypot(x - 22, y - 34)
        if r < 10 and math.hypot(x - 26, y - 31) > 8.5:
            return gold, 0.80
        for sx, sy, n in ((12, 52, 3), (31, 57, 4), (20, 66, 2), (34, 74, 2), (13, 76, 4), (25, 82, 3), (35, 46, 2), (9, 40, 2), (28, 24, 2)):
            dx, dy = abs(x - sx), abs(y - sy)
            if min(dx, dy) * 2.4 + max(dx, dy) < n + 0.6:
                return gold, 0.92
        return None

    def warrior(x, y):                  # the great axe, its two edges burning
        dx, dy = abs(x - 22), y - 44
        if dx <= 1.2 and -17 <= dy <= 34:
            return gold, 0.55 if (y // 4) % 2 else 0.78
        if dx <= 3 and abs(dy) <= 5:
            return gold, 0.90
        reach, high = 14.5 - dy * dy / 28.0, 3.5 + max(0, dx - 2) * 1.05            # a blade flares from the haft to its edge, and its edge is a bow
        if dx <= reach and abs(dy) <= high:
            return (("crim2", "ember", "orng3", "orng4", "orng5"), 0.95) if dx > reach - 2.6 else (gold, 0.42 - 0.012 * dy)
        return None

    def healer(x, y):                   # a vine that climbs it, leaf after leaf, and buds of light
        mid_ = 22 + 6 * math.sin(y / 9.0)
        if abs(x - mid_) < 1.1 and y > 22:
            return ("leaf1", "leaf2", "leaf3"), 0.7
        for j, ly in enumerate(range(28, 92, 9)):
            s = 1 if j % 2 else -1
            cx = 22 + 6 * math.sin(ly / 9.0) + s * 5
            if (x - cx) ** 2 / 18.0 + (y - ly + s * 0.4 * (x - cx)) ** 2 / 5.0 < 1:
                return ("leaf1", "leaf2", "leaf3", "leaf4"), 0.72 - 0.05 * (x - cx) * s
            if math.hypot(x - cx - s * 6, y - ly + 3) < 1.7:
                return gold, 0.9
        return None

    def tank(x, y):                     # a sun over two chevrons
        r, a = math.hypot(x - 22, y - 32), math.degrees(math.atan2(y - 32, x - 22)) % 45
        if r < 5 or (r < 10.5 and min(a, 45 - a) < 9):
            return gold, 0.88 if r < 5 else 0.70
        for top in (50, 64):
            d = y - (top + abs(x - 22) * 0.75)
            if 0 <= d < 7 and abs(x - 22) <= 13:
                return gold, 0.92 if d < 1 else 0.30 if d >= 6 else 0.62
        return None

    def ranger(x, y):                   # leaves laid over one another like scales, green above, and toward the foot as in autumn
        row = (y - 10) // 7
        fx, fy = (x + 5 * (row % 2)) % 10 - 4.5, (y - 10) % 7
        edge = abs(fx) * 0.85 + fy > 6.6
        fall = (y - 10) / 85.0 + 0.16 * math.sin(x * 1.7 + row * 2.3)
        keys_ = ("leaf0", "leaf1", "leaf2", "leaf3") if fall < 0.52 else ("orng0", "orng1", "orng2", "orng3") if fall > 0.72 else ("moss1", "moss2", "moss3", "gold2")
        return keys_, 0.12 if edge else 0.86 if abs(fx) < 0.7 else 0.62 - 0.05 * fy

    ramp, trim, sign, torn, seed = {"Mage": (six_("vio"), gold, mage, 5, 41), "Warrior": (six_("crim"), ("black0", "black1", "black3", "black4"), warrior, 16, 43), "Healer": (six_("white"), gold, healer, 3, 45),
                                    "Tank": (six_("navy"), gold, tank, 4, 47), "Ranger": (six_("leaf"), ("orng1", "orng2", "orng3", "orng4"), ranger, 12, 49)}[cls]
    return gear3.cape(ramp, trim, sign, torn, seed)


WORN = {**{"belt_" + c.lower(): (lambda c=c: belt(c)) for c in ("Mage", "Warrior", "Healer", "Tank", "Ranger")}, **{"shoulder_" + c.lower(): (lambda c=c: shoulder(c)) for c in ("Mage", "Warrior", "Healer", "Tank", "Ranger")},
        **{"quiver_%d" % i: (lambda i=i: quiver(i)) for i in (1, 2, 3)}}
CAPES = {"cape_" + c.lower(): c for c in ("Mage", "Warrior", "Healer", "Tank", "Ranger")}


THEIRS = {"Otto": "WatchCape", "Kit": "ShortCape", "Linnet": "white"}                 # who has a cape of their own (heroes.json): it goes when the class's comes


def their_cape(what):
    """The paint of a cape somebody had before: gear3's; and plain white for the game's own that Linnet wears."""
    import gear3
    return gear3.PAINTS[what]() if what in gear3.PAINTS else np.dstack([np.full((96, 96, 3), 226, np.uint8), np.full((96, 96), 255, np.uint8)])


def wears(cls, step):
    """What a class wears of ours at a step, a thing more each time."""
    c = cls.lower()
    return (["quiver_%d" % step] if cls == "Ranger" else []) + ["belt_" + c] + (["shoulder_" + c] if step > 1 else []) + (["cape_" + c] if step > 2 else [])


# ------------------------------------------------------------------------------------------------ model, texture, clip
def finish(k, width=256):
    """A Kit made a model: its nodes, its texture (multiples of 32 either way), its clip."""
    flames = [x for x in k.by.values() if x.shape is not None and x.shape.frames > 1]
    atlas, _w, h = B.pack_atlas(k.roots, width=width)
    k.stride = {x.name: x.shape.frame_stride() for x in flames}
    atlas = atlas.copy()
    atlas[..., 3] = np.where(atlas[..., 3] >= 128, 255, 0)
    atlas = np.pad(atlas, ((0, -atlas.shape[0] % 32), (0, -atlas.shape[1] % 32), (0, 0)))
    clip = None
    if k.moves and not k.calm:
        frames, write = k.moves
        a = B.AbsAnim(frames, k.roots)
        write(a)
        clip = a.to_json()
        for tr in clip["nodeAnimations"].values():
            for ch, places in (("position", 2), ("shapeStretch", 3), ("orientation", 4)):
                for key in tr[ch]:
                    key["delta"] = {n: round(v, places) for n, v in key["delta"].items()}
    return B.to_json(k.roots), atlas, clip, sum(B.count_nodes([r]) for r in k.roots)


_BUILT, _WORN = {}, {}


def worn_model(what):
    """A worn thing as the client hangs it: (a model, the bone it hangs from), one for each of its roots; a cape is stood in for by three lengths of cloth."""
    if what not in _WORN:
        if what in CAPES or what in THEIRS.values():
            pic = cape_paint(CAPES[what]) if what in CAPES else their_cape(what)
            root = Node("Chest")
            up, z = root, -11.0
            for i, (x, y, w, h) in enumerate(((4, 10, 36, 35), (0, 45, 43, 26), (0, 71, 44, 24))):
                n = Node("Cape%d" % (i + 1), pivot=(0, 9, z) if i == 0 else (0, -(35, 26)[i - 1], 0), rot=q_axis("x", (7, 4, 5)[i]), shape=Shape("quad", (w, h), offset=(0, -h / 2, 0), shading="flat", double_sided=True, transparent=True))
                n.shape.layout = {"front": (x, y)}
                up.add(n)
                up = n
            m = B.to_json([root])
            _WORN[what] = [(F3.Model(m, pic), "Chest")]
        else:
            k = WORN[what]()
            m, atlas, clip, _n = finish(k, 128)
            _WORN[what] = [(F3.Model([n], atlas), n["name"]) for n in m["nodes"]]
    return _WORN[what]


def built(what, step):
    if (what, step) not in _BUILT:
        for width in (128, 256):
            k = HELD[what](step)
            out = finish(k, width)
            if out[1].shape[0] <= (128 if width == 128 else 512):
                break
        _BUILT[what, step] = out
    return _BUILT[what, step]


# ------------------------------------------------------------------------------------------------ to look at
import fast3 as F3                                              # noqa: E402  (the fast renderer, for looking)

EYE = np.array(P3.EYE, float)                                   # the fight's eye: x to the enemies, y up, z toward it


def model_of(what, step):
    m, atlas, clip, _n = built(what, step)
    return F3.Model(m, atlas, {"Loop": clip} if clip else {})


def large(what, step, ms=400, size=(300, 420), look=(0, 0.35, 0), high=2.45, az=-62, el=16, bg=((92, 122, 84), (66, 92, 62))):
    """A thing by itself, from the side the fight sees it from."""
    s = F3.Scene()
    m = model_of(what, step)
    s.add(m, m.pose("Loop", ms) if m.clips else None)
    a, e, d = math.radians(az), math.radians(el), 9.0
    eye = (look[0] + d * math.sin(a) * math.cos(e), look[1] + d * math.sin(e), look[2] + d * math.cos(a) * math.cos(e))
    day = dict(F3.DAY, top=bg[0], low=bg[1])
    return Image.fromarray(s.picture(eye, look, 2 * math.degrees(math.atan(high / 2 / d)), size, day=day, shadows=False, ssaa=3))


def text(im, at, s, size=15, fill=(255, 255, 255)):
    from PIL import ImageFont
    f = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
    ImageDraw.Draw(im).text(at, s, font=ImageFont.truetype(f, size) if os.path.exists(f) else ImageFont.load_default(size), fill=fill, stroke_width=2, stroke_fill=(16, 18, 24))


GEAR = {"Mage": lambda step: [("staff_mage", "right")], "Healer": lambda step: [("staff_healer", "right")], "Warrior": lambda step: [("axe", "right")],
        "Tank": lambda step: [("sword", "right"), ("shield", "left")], "Ranger": lambda step: [("bow", "left")]}
OWN = {"Yarrow": [("staff_ice", "right")], "Cobb": [("staff_lantern", "right")], "Hester": [("blade", "right")], "Nell": [("sword", "right"), ("shield_daisy", "left")]}      # whose is another than their class's


WEARS = {c: (lambda step, name, c=c: wears(c, step) + ([THEIRS[name]] if step < 3 and name in THEIRS else [])) for c in GEAR}


def ground_model(kind="meadow", wide=14):
    g, atlas = hawk5.floor(kind, wide)
    return F3.Model(g, atlas)


def view(s, look, high_px, block, size, hour=12, ssaa=3, **kw):
    """The fight's eye on a scene: a block so many pixels wide in the middle of the picture."""
    e = EYE + np.asarray(look, float)
    far = float(np.linalg.norm(EYE))
    fov = 2 * math.degrees(math.atan(size[1] / block / 2 / far))
    return Image.fromarray(s.picture(e, look, fov, size, ssaa=ssaa, day=F3.light(hour), **kw))


def look_at(what, path, who=None):
    """Each step by itself; in a hand as a fight shows it (a hero 195 px tall); and at 110 px on four grounds."""
    import band6
    who = who or band6.FIRST[next(c for c, g in GEAR.items() if any(what == w for w, _ in g(1)))]
    cell, near, far = (306, 430), (306, 330), (153, 170)
    board = Image.new("RGB", (3 * cell[0], cell[1] + near[1] + 2 * far[1] + 12), (18, 20, 28))
    for i, step in enumerate((1, 2, 3)):
        m, atlas, clip, n = built(what, step)
        board.paste(large(what, step, az=62 if what == "shield" else -62), (i * 306 + 3, 4))
        text(board, (i * 306 + 8, 8), "%s %d: %d nodes, %dx%d%s" % (what, step, n, atlas.shape[1], atlas.shape[0], ", moves" if clip else ""), 13)
        for g, kind in enumerate(("meadow", "earth", "sand", "snow")):
            for size, block, xy in (((near, 103.0, (i * 306, cell[1])),) if g == 0 else ()) + ((far, 58.0, (i * 306 + (g % 2) * far[0], cell[1] + near[1] + 6 + (g // 2) * far[1])),):
                s = F3.Scene()
                s.add(ground_model(kind))
                band6.stand(s, who, step)
                board.paste(view(s, (0.05, 1.15, 0), None, block, (size[0] - 2, size[1] - 2)), xy)
    board.save(path)
    print(path, board.size, [(built(what, s)[3], built(what, s)[1].shape[:2]) for s in (1, 2, 3)])


# ------------------------------------------------------------------------------------------------ the pack's files
# an item of ours, by what follows Rpg_Hand_ in its name before its step (rpg/heroes.json "steps"): the first word is the set of clips it is held by
ITEMS = {"Staff_Mage": "staff_mage", "Staff_Ice": "staff_ice", "Staff_Healer": "staff_healer", "Staff_Lantern": "staff_lantern", "Battleaxe": "axe", "Longsword": "blade", "Sword": "sword", "Shield": "shield",
         "Shield_Daisy": "shield_daisy", "Bow": "bow"}
CALM = {n + "_Road": ITEMS[n] for n in ("Staff_Mage", "Battleaxe", "Staff_Healer", "Sword")}        # a class's own at its last step as a player carries it on foot
HOLDS = os.path.join(P3.REPO, "assets", "Common", "Items", "FragmentRPG", "Heroes")
WEARING = os.path.join(P3.REPO, "assets", "Common", "NPC", "FragmentRPG", "Heroes")


def title(what):
    """A worn thing's file: belt_mage is Belt_Mage."""
    return "_".join(w.capitalize() for w in what.split("_"))


def write(folder, name, model, atlas, clip=None):
    """A model, its picture, its clip; every root of it is a piece that hangs from the body's node of that name."""
    for n in model["nodes"]:
        n["shape"]["settings"] = {"isPiece": True}
    os.makedirs(folder, exist_ok=True)
    for end, what in ((".blockymodel", model),) + (((".blockyanim", clip),) if clip else ()):
        with open(os.path.join(folder, name + end), "w") as f:
            json.dump(what, f)
            f.write("\n")
    Image.fromarray(atlas, "RGBA").save(os.path.join(folder, name + ".png"), optimize=True)
    return {name + ".blockymodel", name + ".png"} | ({name + ".blockyanim"} if clip else set())


def export():
    """Every held thing in its three steps, every worn one, and the paint of the five cloaks; what those folders have of ours that is made no more goes."""
    made = {"DaisyShield.blockymodel", "DaisyShield.png"}         # (gear3's)
    for name, what in {**ITEMS, **CALM}.items():
        for step in (3,) if name in CALM else (1, 2, 3):
            if name in CALM:
                Kit.calm = True
                model, atlas, clip, n = finish(HELD[what](step))
                Kit.calm = False
            else:
                model, atlas, clip, n = built(what, step)
            assert n <= 60 and max(atlas.shape[:2]) <= 512 and not atlas.shape[0] % 32 and not atlas.shape[1] % 32, (name, step, n, atlas.shape)
            made |= write(HOLDS, "%s_%d" % (name, step), json.loads(json.dumps(model)), atlas, clip)
            print("%-18s %2d nodes, %dx%d%s" % ("%s_%d" % (name, step), n, atlas.shape[1], atlas.shape[0], ", a clip of %.1f s" % (clip["duration"] / 60) if clip else ""))
    for f in set(os.listdir(HOLDS)) - made:
        os.remove(os.path.join(HOLDS, f))
    for what, make in WORN.items():
        model, atlas, _clip, n = finish(make(), 128)
        assert n <= 60 and max(atlas.shape[:2]) <= 512, (what, n, atlas.shape)
        write(WEARING, title(what), model, atlas)
        print("%-18s %2d nodes, %dx%d, on %s" % (title(what), n, atlas.shape[1], atlas.shape[0], ", ".join(r["name"] for r in model["nodes"])))
    for what, cls in CAPES.items():
        pic = np.asarray(cape_paint(cls)).copy()
        pic[..., 3] = np.where(pic[..., 3] >= 128, 255, 0)
        Image.fromarray(pic, "RGBA").save(os.path.join(WEARING, title(what) + ".png"), optimize=True)
        print("%-18s paint, %dx%d" % (title(what), pic.shape[1], pic.shape[0]))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv[1:]
    if a[:1] == ["export"]:
        export()
    if a[:1] == ["look"]:
        look_at(a[1], a[2] if len(a) > 2 else OUT + "gear6_%s.png" % a[1], a[3] if len(a) > 3 else None)
