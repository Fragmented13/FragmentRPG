"""The moments between the blows (Dec 24, 2026): what stands in the world when a fight is won, a level is gained, a spell evolves, a boss
comes on, a land begins, night falls, somebody falls or stands up, a journey ends. Until this day each of them was a word or a page.

Two kinds of things, both our own models:

    Thing     something that is there for as long as it is wanted: the band's standard, a trophy, a lamp. Clips On, Loop and Off.
    Rig/Gift  something that happens: a slam, a burst of coins, a ring of light. One clip, Play, which is its whole life (blowkit6, wards6).

Every one of them stands on its own floor, its +Z to the eye. rpg/pieces.json names them all with the length of their clips (stage/Pieces);
rpg/moments.json says when each is stood in a scene (its verb: piece), pieces.json's grows what a level and each evolution show.

python3 moments6.py look <word>[,<word>] [out.png]        a thing in its moments, near, as the camera of these scenes sees it
python3 moments6.py export                                the pack's files and rpg/pieces.json
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import blocky as B
import blows6 as W
import fast3 as F3
import gear6 as E6
import hawk5 as H
import prop3 as P
import scenes6 as S6
import wards6 as Y
from blocky import Node, Shape, q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403
from scipy import ndimage
from blows6 import SOIL, branches, drawn_in, hole, ring_of, spread
from scenes6 import glowing, slit
from wards6 import Gift, LEAN, LIE, crumb, opens, shown, swell

import fx_draw as D

_thrown = thrown


def thrown(*a, floor=0.0, **how):
    """blowkit6.thrown, for things that stand on their own floor: what is thrown comes down on the ground and lies there (a landing's floor lies as far under its middle as a chest is high)."""
    return _thrown(*a, floor=floor, **how)


OUT = P.OUT
RPG = os.path.join(P.REPO, "src", "main", "resources", "rpg")

# the band's own colours: a royal blue with violet in its folds, and gold (the ribbon of the interface's crest has the same)
BLUE = tones("#0c0b2e", "#1a1c66", "#2438a6", "#3a62dc", "#6f9cf6", "#b8d6ff", "#ffffff")
BRASS = tones("#2e1010", "#71370e", "#b8741a", "#efab32", "#ffd968", "#fff2b4", "#ffffff")
IVORY = tones("#3a2438", "#7a5a60", "#b8937c", "#e2c79c", "#f7e8c4", "#fffaea", "#ffffff")
CRIMSON = tones("#2a0614", "#5e0c1e", "#a01c28", "#d8423a", "#f58362", "#ffc8a2", "#ffffff")
VIOLET = tones("#150a34", "#33176e", "#5a2cb4", "#8a54e6", "#ba90fb", "#e6d4ff", "#ffffff")
GREEN = tones("#0a2018", "#14502a", "#2a8838", "#5cba3e", "#a6e254", "#e8f8a8", "#ffffff")
PEARL = tones("#3c4470", "#6c7cb0", "#a4b6d8", "#d2e0f0", "#f0f6fc", "#ffffff", "#ffffff")
# a class's light, and its matter: (light, cloth)
CLASS = {"Mage": (ARC, VIOLET), "Warrior": (HOT, CRIMSON), "Healer": (tones(*D.MINT), PEARL), "Tank": (tones("#0d1f4a", "#1c4a9c", "#2f86dc", "#6cc0f6", "#b4e4ff", "#ecf9ff", "#ffffff"), BLUE),
         "Ranger": (LEAF, GREEN)}


# ------------------------------------------------------------------------------------------------ clips of things that stay
def clip_of(roots, frames, how, loops=False):
    """how(frame) -> {node: {"pos": a move, "rot": a turn on its rest, "big": (x, y, z), "seen": bool, "uv": rows}}: written with the keys it needs."""
    a = B.Anim(frames, hold_last=not loops)
    tracks = {}
    for f in range(frames + 1):
        for n, d in how(f if not loops or f < frames else 0).items():
            for k, v in d.items():
                tracks.setdefault((n, k), []).append((f, v))
    for (n, k), t in tracks.items():
        if k == "pos":
            for f, v in fewer([(f, tuple(float(x) for x in v)) for f, v in t], 0.35):
                a.pos(n, f, v, smooth=False)
        elif k == "rot":
            for f, v in fewer([(f, tuple(float(x) for x in v)) for f, v in t], 1.0):
                a.drot(n, f, v, smooth=False) if hasattr(a, "drot") else a.rot(n, f, v, smooth=False)
        elif k == "big":
            for f, v in fewer([(f, tuple(max(0.02, float(x)) for x in ((v,) * 3 if np.isscalar(v) else v))) for f, v in t], 0.02):
                a.stretch(n, f, v, smooth=False)
        elif k == "seen":
            last = None
            for f, v in t:
                if v != last:
                    a.visible(n, f, v)
                    last = v
        else:
            last = None
            for f, v in t:
                if v != last:
                    a.uv(n, f, 0, v)
                    last = v
    return slim(a.to_json())


class Thing:
    """Something that comes, stays and goes. kit: gear6.Kit, done. on, loop, off: (frames, how) of clip_of."""

    def __init__(self, name, kit, on, loop, off, what, light=None, width=256, tall=2.0, wide=1.4):
        self.name, self.kit, self.what, self.light, self.tall, self.wide = name, kit, " ".join(what.split()), light, tall, wide
        self.on, self.loop, self.off = on, loop, off
        self.width = width

    def build(self):
        kept, twins = {}, getattr(self.kit, "twins", {})
        for n, of in twins.items():                                              # two blocks of one size show one texture
            a, b = self.kit.by[n].shape, self.kit.by[of].shape
            assert a.size == b.size, (n, of, a.size, b.size)
            kept[n], a.faces = a.faces, []
        for w in (128, 256, 512):
            if any(max(x.shape.face_rect(f)[0] for f in x.shape.faces) + 1 > w for r in self.kit.roots for x in r.walk() if x.shape.kind != "none" and x.shape.faces):
                continue
            atlas, _w, h = B.pack_atlas(self.kit.roots, width=w)
            if h <= w or w == 512:
                break
        for n, of in twins.items():
            self.kit.by[n].shape.faces, self.kit.by[n].shape.layout = kept[n], dict(self.kit.by[of].shape.layout)
        assert h <= 512, (self.name, h)
        clips = {}
        for word, c, loops in (("On", self.on, False), ("Loop", self.loop, True), ("Off", self.off, False)):
            clips[word] = clip_of(self.kit.roots, c[0], c[1], loops)
        for word, (frames, how, loops) in getattr(self, "more", {}).items():
            clips[word] = clip_of(self.kit.roots, frames, how, loops)
        return B.to_json(self.kit.roots), atlas, clips, sum(B.count_nodes([r]) for r in self.kit.roots)


def slams(f, lands=7, high=270.0, sinks=9.0, power=1.7):
    """How high something is that falls out of the sky and drives itself into the ground."""
    if f < lands:
        return high * (1 - (f / float(lands)) ** power)
    g = f - lands
    return -sinks * math.exp(-g / 5.0) * math.cos(0.9 * g) if g < 24 else 0.0


def quivers(f, lands=7, far=6.0, fast=1.05, dies=8.0):
    g = f - lands
    return 0.0 if g < 0 else far * math.exp(-g / dies) * math.cos(fast * g)


# ------------------------------------------------------------------------------------------------ the band's standard
def polygon(w, h, pts, k=4):
    im = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX)) >= 128


def d20(tone, on, cx, cy, r, turn=0.0):
    """A die of twenty sides seen on one of them, cut stone: its ten faces each a tone of their own, dark lines between them."""
    h, w = tone.shape
    at = lambda a, k: (cx + r * k * math.cos(math.radians(a + turn)), cy - r * k * math.sin(math.radians(a + turn)))
    o = [at(90 + 60 * i, 1.0) for i in range(6)]                                      # its outline
    t = [at(90 + 120 * i, 0.60) for i in range(3)]                                    # the face that looks at you
    faces = [(t, 0.78)]
    for i in range(3):
        faces.append(((t[i], t[(i + 1) % 3], o[2 * i + 1]), (0.90, 0.40, 0.58)[i]))
        faces.append(((t[i], o[2 * i], o[2 * i + 1]), (0.98, 0.52, 0.30)[i]))
        faces.append(((t[i], o[2 * i], o[(2 * i - 1) % 6]), (0.72, 0.62, 0.24)[i]))
    whole = polygon(w, h, [at(90 + 60 * i, 1.12) for i in range(6)])
    tone[whole], on[whole] = 0.0, True
    for pts, v in faces:
        mx, my = sum(p[0] for p in pts) / 3, sum(p[1] for p in pts) / 3
        m = polygon(w, h, [(mx + (x - mx) * 0.90, my + (y - my) * 0.90) for x, y in pts])
        tone[m] = v
    return whole


def laurel(tone, on, cx, cy, r, a0, a1, n, size, lit=0.0):
    """A branch of leaves on a bow round a middle."""
    h, w = tone.shape
    Yy, Xx = np.mgrid[0:h, 0:w] + 0.5
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        way = a + math.pi / 2 * (1 if a1 > a0 else -1)
        for side in (-1, 1):
            b = way + side * 0.62
            u, v = (Xx - x) * math.cos(b) - (Yy - y) * math.sin(b), (Xx - x) * math.sin(b) + (Yy - y) * math.cos(b)
            q = np.hypot((u - size * 0.8) / size, v / (size * 0.46))
            tone[(q <= 1.28)], on[(q <= 1.28)] = 0.04, True
            m = q <= 1
            tone[m] = 0.62 + lit + 0.16 * (v[m] < 0) - 0.14 * (i % 2)


def banner_picture(ramp=BLUE, trim=BRASS, w=60, h=96, tail=20, mark=True):
    """The whole cloth, before it is cut into its lengths: folds that hang from the bar, a woven grain, a border of gold with a dark line inside it,
    the die in its wreath; at its foot two points."""
    i, j = np.mgrid[0:h, 0:w]
    x, y = j + 0.5 - w / 2, i + 0.5
    fold = np.sin(TAU * x / 15.0 + 0.5 * np.sin(y / 19.0)) * (0.55 + 0.45 * np.minimum(1, y / 50.0))
    t = 0.47 + 0.12 * fold + 0.030 * np.where((i + j) % 2, 1, -1) - 0.0009 * y + 0.05 * (noise(j, i, 9.0, 5) - 0.5)
    t -= 0.20 * np.clip(1 - y / 7.0, 0, 1)                                              # under the bar it lies in shade
    c = shade(ramp, t, 16)
    edge = np.minimum(x + w / 2, w / 2 - x)
    foot = h - tail * np.clip(1 - np.abs(np.abs(x) - w / 4) / (w / 4), 0, 1) * 0 - tail * np.clip(1 - np.abs(x) / (w / 2), 0, 1)       # two points at its sides
    low = foot - y
    border = (np.minimum(edge, low * 0.72) < 5.2)
    gold = shade(trim, 0.56 + 0.20 * fold + 0.14 * (np.minimum(edge, low * 0.72) > 3.2) + 0.03 * np.where((i // 2 + j // 2) % 2, 1, -1), 12)
    c = np.where(border[..., None], gold, c)
    line = (np.minimum(edge, low * 0.72) >= 5.2) & (np.minimum(edge, low * 0.72) < 6.6)
    c = np.where(line[..., None], shade(ramp, 0.12 + 0.05 * fold, 12), c)
    if mark:
        tone, on = np.zeros((h, w)), np.zeros((h, w), bool)
        mx, my = w / 2, 0.44 * h
        laurel(tone, on, mx, my, 21.5, 250, 122, 7, 4.6, 0.02)
        laurel(tone, on, mx, my, 21.5, 290, 418, 7, 4.6, 0.02)
        d20(tone, on, mx, my, 14.5)
        c = np.where(on[..., None], shade(trim, tone + 0.05 * fold, 16), c)
    a = np.where(low > 0, 255, 0)
    return np.dstack([np.clip(np.round(c), 0, 255), a]).astype(np.uint8)


def hang(kit, parent, at, pic, rows, name="Cloth", trim=BRASS, thick=2):
    """A cloth cut into lengths, each hung from the one above it: the names of its joints."""
    h, w = pic.shape[:2]
    cut_at = [round(h * i / rows) for i in range(rows + 1)]
    up, names = parent, []
    for i in range(rows):
        a, b = cut_at[i], cut_at[i + 1]
        mine = pic[a:b]

        def paint(face, w_, h_, frame=None, mine=mine):
            if face == "front":
                return mine
            if face == "back":
                back = mine[:, ::-1].copy()
                back[..., :3] = (back[..., :3] * 0.66).astype(np.uint8)
                return back
            img = np.zeros((h_, w_, 4), np.uint8)
            if face in ("left", "right"):
                img[..., :3] = np.round(shade(trim, np.full((h_, w_), 0.44), 8))
                img[..., 3] = mine[:, :1, 3] if face == "left" else mine[:, -1:, 3]
            return img
        n = Node("%s%d" % (name, i + 1), pivot=at if i == 0 else (0, -(cut_at[i] - cut_at[i - 1]), 0), shape=Shape("box", (w, b - a, thick), offset=(0, -(b - a) / 2, 0), painter=paint, transparent=True,
                                                                                                                 faces=["front", "back", "left", "right"]))
        up.add(n)
        kit.keep(n, n.name)
        up = n
        names.append(n.name)
    return names


def furled(names, highs, f, starts, takes=14):
    """A cloth that drops open from its bar, one length after another, and swings out: moves for clip_of. highs: how long each length is."""
    out_ = {}
    for i, n in enumerate(names):
        k = min(1.0, max(0.0, (f - starts - 2.2 * i) / (takes * 0.55)))
        k = 1 - (1 - k) ** 2
        g = f - starts - takes * 0.7
        swing = 0.0 if g < 0 else 17 * math.exp(-g / 13.0) * math.cos(0.30 * g - 0.55 * i)
        up = highs[i - 1] * (1 - out_[names[i - 1]]["k"]) if i else 0.0
        out_[n] = {"k": k, "big": (1, max(0.04, k), 1), "rot": q_axis("x", swing * (0.5 + 0.3 * i)), "pos": (0, up, 0), "seen": k > 0.02}
    for i, n in enumerate(names):
        k = out_[n].pop("k")
        # a stretched box draws in toward its own middle: it is kept at its upper edge
        out_[n]["pos"] = (0, out_[n]["pos"][1] + 0.0, 0)
        out_[n]["half"] = highs[i] * (1 - k) / 2
    # each length hangs on its joint; the half it is shorter by lifts it (and lowers the next one by as much)
    lift = 0.0
    for i, n in enumerate(names):
        h_ = out_[n].pop("half")
        out_[n]["pos"] = (0, out_[n]["pos"][1] + h_ - lift, 0)
        lift = h_
    return out_


def waves(names, t, far=5.0, late=0.85, grows=0.45, about="x", phase=0.0):
    """How a cloth breathes in the wind: t 0..1 goes round once."""
    return {n: {"rot": q_axis(about, far * (0.6 + grows * i) * math.sin(TAU * t - late * i + phase))} for i, n in enumerate(names)}


def standard():
    """The band's standard: an oak pole with grips of leather and rings of gold, a cut die for its head, a bar, and a blue cloth with the die in its wreath."""
    k = E6.Kit("Root", 5)
    r = k.root
    lift = k.joint(r, (0, 0, 0), name="Lift")
    w = lambda b=0.0, s=4: E6.wood("oak", 0.04 + b, s)
    gold = lambda b=0.0, s=4: E6.metal("gold", b, s)
    k.add(lift, (0, 40, 0), (8, 110, 8), w(0, 2), p=6.0, name="PoleA")
    k.add(lift, (0, 143, 0), (7, 96, 7), w(0.05, 3), p=6.0, name="PoleB")
    k.add(lift, (0, 64, 0), (10, 26, 10), E6.leather(0.02, 3, key="hide"), p=5.0, name="Grip")
    for i, (y, h, s) in enumerate(((94, 7, 12), (48, 5, 11), (187, 7, 12))):
        k.add(lift, (0, y, 0), (s, h, s), gold(0, 3 + i), p=4.0, name="Ring%d" % i)
    # its head: a die of gold stood on a corner in a claw
    k.add(lift, (0, 198, 0), (12, 6, 12), gold(-0.06, 6), p=4.0, name="Claw")
    n = k.lit(lift, (0, 212, 0), (15, 15, 15), E6.glows(["#%02x%02x%02x" % tuple(int(v) for v in c) for c in GOLD], E6.heart(0.42, 0.92, 11.0)), rot=CORNER, name="Head")
    n.shape.shading = "fullbright"
    # the bar, its knobs, two cords
    bar = k.joint(lift, (0, 180, 6), name="Bar")
    k.add(bar, (0, 0, 0), (72, 6, 6), w(0.02, 7), p=6.0, name="Beam")
    for s in (-1, 1):
        k.add(bar, (s * 37, 0, 0), (6, 10, 10), gold(0.02, 8 + s), p=3.0, name="Knob%d" % (s + 1))
        k.add(bar, (s * 15, 9, -3), (3, 30, 3), E6.wound("cord", 3, 0.06, 5), rot=q_axis("z", s * 62), p=6.0, name="Cord%d" % (s + 1))
    pic = banner_picture()
    names = hang(k, bar, (0, -1, 3), pic, 4)
    k.done()
    highs = [24, 24, 24, 24]

    def on(f):
        q = q_mul(q_axis("z", quivers(f, 7, 5.0)), q_axis("x", quivers(f, 7, -3.0, 0.9)))
        d = furled(names, highs, f, 8)
        d["Lift"] = {"pos": (0, slams(f), 0), "rot": q_mul(q, q_axis("y", 80 * (1 - min(1.0, f / 7.0)) ** 1.5))}
        d["Bar"] = {"rot": q_axis("z", quivers(f, 8, 7.0, 0.8, 9.0))}
        return d

    def loop(f):
        d = waves(names, f / 150.0, 4.6)
        d["Bar"] = {"rot": q_axis("z", 1.1 * math.sin(TAU * f / 150.0 + 0.7))}
        return d

    def off(f):
        d = waves(names, f / 60.0, 6.0)
        d["Lift"] = {"pos": (0, 6 * math.sin(math.pi * min(1.0, f / 7.0)) - 250 * ease(6, 30, f) ** 1.4, 0), "rot": q_axis("z", 3 * math.sin(1.1 * f) * (1 - f / 32.0))}
        return d
    return Thing("Standard", k, (54, on), (150, loop), (32, off), standard.__doc__, tall=3.4)


# ------------------------------------------------------------------------------------------------ what is won
def hexes(ramp):
    return ["#%02x%02x%02x" % tuple(int(round(v)) for v in c) for c in ramp]


def spins(name, frames, turns=1, up=0.0, bobs=0.0):
    """A small thing that turns as it flies, and hangs in the air."""
    return lambda f: {name: {"rot": q_axis("y", 360.0 * turns * f / frames), "pos": (0, up + bobs * math.sin(TAU * f / frames), 0)}}


def pops(name, parts, frames=14):
    """It has reached whom it was for: a little larger, and gone."""
    def how(f):
        k = (1 + 0.35 * math.sin(math.pi * min(1.0, f / 6.0))) * (1 - ease(4, frames, f))
        return {n: {"big": max(0.02, k), "seen": f < frames - 1} for n in parts}
    return how


def small(name, k, what, spin=48, bobs=0.0):
    parts = [x.name for r in k.roots for x in r.walk() if x.shape.kind != "none"]
    go = spins("Lift", spin, bobs=bobs)
    return Thing(name, k, (2, lambda f: {"Lift": {"pos": (0, 0, 0)}}), (spin, go), (14, pops(name, parts)), what, tall=0.5, wide=0.5)


def coin_face(ctx, c):
    """The die on a coin, struck in relief."""
    if ctx.face not in ("front", "back") or min(ctx.w, ctx.h) < 14:
        return c
    p = E6.mid(ctx)
    x, y = p[..., 0], p[..., 1]
    r = np.maximum(np.abs(x) * 0.87 + np.abs(y) * 0.5, np.abs(y))
    lo, hi = E6.P["gold1"], E6.P["gold5"]
    c = np.where(((r > 5.0) & (r < 6.4))[..., None], lo, c)
    tri = (y > -2.4) & (y < 4.4 - 1.9 * np.abs(x))
    c = np.where((tri & (r < 5.0))[..., None], hi, c)
    return c


def loot_coin():
    """A gold piece of the road, the die struck on it."""
    k = E6.Kit("Root", 7)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    g = lambda b, s: E6.metal("gold", 0.22 + b, s, [coin_face])
    k.add(lift, (0, 0, 0), (17, 17, 4), g(0.04, 2), p=8.0, name="A")
    k.add(lift, (0, 0, 0), (21, 11, 3), g(-0.02, 3), p=8.0, name="B")
    k.add(lift, (0, 0, 0), (11, 21, 5), g(-0.06, 4), p=8.0, name="C")
    k.done()
    return small("Loot_Coin", k, loot_coin.__doc__, 40)


def loot_potion():
    """A round flask with a red draught in it, corked, a string about its neck."""
    k = E6.Kit("Root", 8)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    red = E6.glows(["#3a0614", "#8a1024", "#d42a34", "#f8604c", "#ffa27a", "#ffe2c0", "#ffffff"], lambda p: 0.52 + 0.016 * p[..., 1] - 0.012 * p[..., 0] + 0.30 * ((np.abs(p[..., 0] + 4) < 1.6) & (p[..., 1] > 0) & (p[..., 1] < 6)))
    k.lit(lift, (0, -5, 0), (22, 16, 22), red, name="Body")
    k.lit(lift, (0, -5, 0), (17, 21, 17), red, name="Core")
    k.add(lift, (0, 9, 0), (9, 10, 9), E6.mat("silver", 1.3, 0.10), p=4.0, name="Neck")
    k.add(lift, (0, 8, 0), (11, 4, 11), E6.metal("gold", 0.05, 3), p=4.0, name="Band")
    k.add(lift, (0, 16, 0), (7, 7, 7), E6.wood("bark", 0.16, 4), p=4.0, name="Cork")
    k.done()
    return small("Loot_Potion", k, loot_potion.__doc__, 72)


def loot_bread():
    """A loaf, still warm: a dark crust, three cuts across it, flour on its back."""
    def cuts_(ctx, c):
        if ctx.face != "top":
            return c
        p = E6.mid(ctx)
        k = (p[..., 0] * 0.9 + p[..., 2] * 0.45 + 40.0) % 11.0
        c = np.where((k < 3.0)[..., None], np.array((250, 226, 172), np.float32), c)
        return np.where(((k >= 3.0) & (k < 4.2))[..., None], np.array((110, 58, 26), np.float32), c)
    k = E6.Kit("Root", 9)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    m = lambda b, s: E6.mat("oak", 1.4, -0.06 + b, [E6.mottle(4.0, 0.10, s)], [cuts_])
    k.add(lift, (0, 0, 0), (32, 13, 18), m(0.0, 2), p=4.0, name="A")
    k.add(lift, (0, 1, 0), (26, 17, 15), m(0.08, 3), p=4.0, name="B")
    k.add(lift, (0, -1, 0), (36, 9, 14), m(-0.05, 4), p=4.0, name="C")
    k.done()
    return small("Loot_Bread", k, loot_bread.__doc__, 72)


def ico():
    """The corners of a body of twenty sides, and its sides: three corners each, seen from outside against the clock."""
    p = (1 + 5 ** 0.5) / 2
    v = []
    for a in (-1, 1):
        for b in (-p, p):
            v += [(0, a, b), (a, b, 0), (b, 0, a)]
    v = np.array(v, float) / math.hypot(1, p)
    f = []
    for i in range(12):
        for j in range(i + 1, 12):
            for l in range(j + 1, 12):
                d = [np.linalg.norm(v[i] - v[j]), np.linalg.norm(v[j] - v[l]), np.linalg.norm(v[i] - v[l])]
                if max(d) < 1.06:
                    n = np.cross(v[j] - v[i], v[l] - v[i])
                    f.append((i, j, l) if n @ (v[i] + v[j] + v[l]) > 0 else (i, l, j))
    return v, f


DIGITS = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010",
          "8": "111101111101111", "9": "111101111001111"}


def triangle(side, tone, ramp, number=None, ink=0.06, big=2):
    """One side of the die: cut stone with a pale edge and its number."""
    h = int(round(side * math.sqrt(3) / 2))
    i, j = np.mgrid[0:h, 0:side]
    x, y = j + 0.5 - side / 2.0, i + 0.5
    half = y / h * side / 2.0
    far = np.minimum((half - np.abs(x)) * math.cos(math.radians(30)), h - y)                # how far in from its edges
    t = tone + 0.10 * (0.5 - y / h) + 0.07 * (noise(j, i, 7.0, 3) - 0.5) - 0.05 * x / side
    t = np.where(far < (1.7 if side > 30 else 0.8), 0.10, np.where(far < (3.4 if side > 30 else 1.8), t + 0.22, t))
    c = shade(ramp, t, 14)
    if number is not None:
        w = len(number) * 4 * big - big
        for n, ch in enumerate(number):
            for q, bit in enumerate(DIGITS[ch]):
                if bit == "1":
                    x0, y0 = int(side / 2 - w / 2 + n * 4 * big + (q % 3) * big), int(h * 0.44 + (q // 3) * big)
                    c[y0:y0 + big, x0:x0 + big] = shade(ramp, np.array(ink))
    return np.dstack([np.round(c), np.where(far > 0, 255, 0)]).astype(np.uint8)


def basis(xa, ya, za):
    """The turn whose x, y and z go these ways."""
    m = np.array([xa, ya, za], float).T
    t = m.trace()
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return (0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s)
    i = int(np.argmax(np.diag(m)))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2
    q = [0, 0, 0, 0]
    q[0], q[1 + i], q[1 + j], q[1 + k] = (m[k, j] - m[j, k]) / s, 0.25 * s, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s
    return tuple(q)


def die_body(parent, r, ramp=BRASS, glow=True, front="20", tone=0.56):
    """A die of twenty sides, truly round: each side a cut picture. It lies on a side, and the one that looks at the eye, a little upward, has the number."""
    v, f = ico()
    n = [np.cross(v[b] - v[a], v[c] - v[a]) for a, b, c in f]
    n = [x / np.linalg.norm(x) for x in n]
    # turned so that one side lies on the ground and one of the ring over the middle looks along +z
    down = n[0]
    ahead = next(x for x in n if abs(x @ down + 1 / 3.0) < 0.02)                          # 109.5 degrees from the lowest: it looks up by 19.5
    y = -down
    z = ahead - (ahead @ y) * y
    z /= np.linalg.norm(z)
    turn = np.array([np.cross(y, z), y, z])
    v, n = v @ turn.T, [turn @ x for x in n]
    side = int(round(r * np.linalg.norm(v[f[0][0]] - v[f[0][1]])))
    high = side * math.sqrt(3) / 2
    in_ = r * 0.7947
    said = ["7", "13", "4", "16", "9", "2", "18", "11", "5", "14", "1", "8", "19", "3", "12", "6", "17", "10", "15"]
    names = []
    for i, (a, b, c) in enumerate(f):
        m = (v[a] + v[b] + v[c]) / 3
        eye_ = n[i] @ (turn @ ahead) > 0.999
        up = v[a] - m if not eye_ else max((v[a] - m, v[b] - m, v[c] - m), key=lambda q: q[1])
        up = up / np.linalg.norm(up)
        num = front if eye_ else said[(i * 7) % 19]
        pic = triangle(side, tone + (0.22 if eye_ else 0.07 * ((i * 5) % 3 - 1)), ramp, num, big=2 if side >= 44 else 1)
        node = Node("Side%d" % i, pivot=tuple(m / np.linalg.norm(m) * in_), rot=basis(np.cross(up, n[i]), up, n[i]),
                    shape=Shape("quad", (side, pic.shape[0], 0), offset=(0, high / 6.0, 0), transparent=True, shading="fullbright" if glow else "flat", painter=lambda face, w, h, frame=None, pic=pic: pic))
        parent.add(node)
        names.append(node.name)
    return names, in_


def loot_die():
    """One of the dice of luck: a small one of gold."""
    k = E6.Kit("Root", 9)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    die_body(lift, 14)
    k.done()
    return small("Loot_Die", k, loot_die.__doc__, 48)


def loot_find():
    """Something found: a small box of plum-coloured leather with corners of gold, a ribbon round it."""
    k = E6.Kit("Root", 9)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    k.add(lift, (0, -2, 0), (24, 15, 20), E6.cloth("vio", 0.05, 3), p=4.0, name="Box")
    k.add(lift, (0, 8, 0), (27, 7, 23), E6.cloth("vio", 0.14, 4), p=4.0, name="Lid")
    k.add(lift, (0, 1, 0), (6, 23, 25), E6.metal("gold", 0.06, 5), p=4.0, name="RibbonA")
    k.add(lift, (0, 1, 0), (29, 24, 6), E6.metal("gold", 0.02, 6), p=4.0, name="RibbonB")
    for s in (-1, 1):
        k.add(lift, (s * 5, 15, 0), (10, 5, 5), E6.metal("gold", 0.10, 7), rot=q_axis("z", s * 28), p=4.0, name="Bow%d" % (s + 1))
    k.done()
    return small("Loot_Find", k, loot_find.__doc__, 72)


# ------------------------------------------------------------------------------------------------ light, and a thing that lands
def ray_pic(ramp, w=26, h=92, seed=1, heart=0.86):
    """One ray: slim where it begins, wider and thinner outward, where it comes apart into texels."""
    i, j = np.mgrid[0:h, 0:w]
    t = 1 - (i + 0.5) / h                                                                 # 0 at its root, 1 at its end
    u = np.abs(j + 0.5 - w / 2.0) / (w / 2.0) / np.maximum(0.16 + 0.84 * t, 0.05)
    grain = D._hash(i // 3, j // 2, seed)
    m = (u < 1 - 0.25 * grain) & (grain > 1.55 * t - 0.62) & (t > 0.02)
    v = heart - 0.62 * t - 0.26 * u ** 2
    return np.dstack([np.round(shade(ramp, v, 8)), np.where(m, 255, 0)]).astype(np.uint8)


def rays_round(g, ramp, at, first, last, n=11, near=26, long_=2.0, wide=2.0, spin=0.35, salt=3, uneven=0.35, tilt=0.0, h=92, fan=360.0):
    """Rays that open round a place, turn slowly and go out from the inside: at is their middle, texels from the floor. fan: over so many
    degrees, the middle one upright; less than the whole round, so that nobody's face has one before it."""
    pics = [ray_pic(ramp, 26, h, salt + q) for q in range(2)]
    a0 = math.radians(P.TILT) if tilt is None else math.radians(tilt)

    def place(f, i):
        b = TAU * i / n + math.radians(spin) * f + 0.2 * math.sin(i) if fan >= 360 else math.radians(fan * ((i + 0.5) / n - 0.5) + 5 * math.sin(0.045 * f + 2.2 * i))
        k = (0.55 + 0.45 * math.sin(2.4 * i + 1)) * uneven + (1 - uneven)
        open_ = out(min(1.0, (f - first + 1) / 7.0), 2.6)
        gone = ease(last - 13, last, f)
        l = long_ * k * open_ * (1 - 0.55 * gone)
        r = near + gone * 0.8 * h * long_ + l * h / 2.0
        return b, r, l * (1 - 0.35 * gone), wide * (1 - 0.8 * gone) * (0.75 + 0.25 * math.sin(0.2 * f + 1.9 * i))
    for i in range(n):
        def where(f, i=i):
            b, r, _l, _w = place(f, i)
            return (at[0] + r * math.sin(b), at[1] + r * math.cos(b) * math.cos(a0), at[2] - r * math.cos(b) * math.sin(a0))
        g.n += 1
        node = Node("Ray%d" % (i + 1), shape=Shape("quad", (26, h, 0), transparent=True, shading="fullbright", double_sided=True, painter=lambda face, w_, h_, frame=None, pic=pics[i % 2]: pic))
        g.add(node, where, (first, last), lambda f, i=i: q_mul(q_axis("x", -math.degrees(a0)), q_axis("z", -math.degrees(place(f, i)[0]))))
        g.pieces[-1]["three"] = lambda f, i=i: (place(f, i)[3], place(f, i)[2], 1.0)


class Show(Gift):
    """A gift whose pieces may be stretched three ways, and that may stand on the ground without a body in it."""

    def finish(self, width=256):
        # a piece that says three has its own stretch track, written after the rest
        model, atlas, clip, n = super().finish(width)
        for p in self.pieces:
            if "three" not in p:
                continue
            s, e = int(p["shown"][0]), min(int(p["shown"][1]), self.end - 1)
            keys_ = fewer([(f, tuple(max(0.02, float(x)) for x in p["three"](f))) for f in range(s, e + 1)], 0.04)
            clip["nodeAnimations"][p["node"].name]["shapeStretch"] = [{"time": f, "delta": {"x": round(v[0], 3), "y": round(v[1], 3), "z": round(v[2], 3)}, "interpolationType": "linear"} for f, v in keys_]
        return model, atlas, clip, n


def glory(name="Glory", ramp=None, frames=108, high=132, n=9, long_=1.5, motes=9, near=40, shafts=False, fan=190.0):
    """Light behind what was planted: rays that open round it and turn, a shaft that falls on it, crumbs of gold that climb."""
    ramp = SUN if ramp is None else ramp
    g = Show(name, frames, glory.__doc__)
    rays_round(g, ramp, (0, high, -16), 2, frames - 6, n, near, long_, 1.7, fan=fan)
    if shafts:
        beam = Y.shaft_pics(["#%02x%02x%02x" % tuple(int(v) for v in c) for c in ramp] and [tuple(int(v) for v in c) for c in ramp], 34, 108)
        g.flat(beam, lambda f: Y.standing(2.6, beam[0].shape[0], -26), (0, 60), 2.6, frame=lambda f: sum(f >= t for t in (0, 2, 5, 34, 41, 47, 52, 56)) - 1)
    for i in range(motes):
        s = 6 + 6 * i
        a, r = TAU * D.rnd(i, 81), D.rnd(i, 82, 30, 74)
        g.group(crumb([tuple(int(v) for v in c) for c in ramp], (6, 5, 7)[i % 3], 0.70), lambda f, s=s, a=a, r=r: (r * math.cos(a) + 4 * math.sin(0.11 * f + a), 10 + 2.1 * (f - s), 0.7 * r * math.sin(a)), (s, min(frames - 2, s + 52)),
                lambda f, i=i: q_mul(q_axis("y", 6 * f + 30 * i), q_axis("x", 35)), lambda f, s=s: swell(f, s, min(frames - 2, s + 52), 6, 20), "mote%d" % (i % 3))
    return g


SUN = tones("#6a2a0a", "#b4581a", "#e88f2c", "#ffc04a", "#ffdf8a", "#fff4cc", "#ffffff")          # the light of a good hour: amber, never lemon


def sun_opens(name="Sun_Opens", ramp=SUN, frames=100):
    """A sun opens on the ground round something that has landed, turns a little and goes out from its middle; crumbs of light jump off it."""
    g = Show(name, frames, sun_opens.__doc__)
    ints = [tuple(int(v) for v in c) for c in ramp]
    opens(g, Y.sun_pics(ints, 30), 0, (0, 2, 4, 7, 44, 58, 66, 74, 82, 90), 2.7, spin=0.35)
    for i in range(12):
        a, v = TAU * i / 12 + 0.3 * D.rnd(i, 71), D.rnd(i, 72, 1.5, 2.7)
        s = 1 + i % 3
        g.group(crumb(ints, (7, 5, 6)[i % 3], 0.72), lambda f, a=a, v=v, s=s, i=i: (30 * math.cos(a) + v * (f - s) * math.cos(a), max(3.0, 6 + D.rnd(i, 73, 3.0, 5.2) * (f - s) - 0.12 * (f - s) ** 2), 30 * math.sin(a) + v * (f - s) * math.sin(a) * 0.9), (s, 52),
                lambda f, i=i: q_mul(q_axis("y", 9 * f + 30 * i), q_axis("x", 7 * f)), lambda f, s=s: min(1.0, (f - s + 1) / 3.0) * (1 - ease(36, 51, f)), "crumb%d" % (i % 3))
    return g


def slam(name="Slam", ramp=ROCK, light=GOLD, dusts=SMOKE, big=0.74, slabs=7):
    """Something drives itself into the ground: cracks with light in them, clods that jump, a ring of dust."""
    r = W.quake(name, ramp, light, dusts, big, 0, slabs)
    r.name = name
    return r

# ------------------------------------------------------------------------------------------------ the great die, the great weapons
def bounces(f, plan):
    """How high something is that falls and jumps: plan: (frame it lands, how high it had come from) one after another; and after the last it lies."""
    last, high = 0, None
    for i, (lands, up) in enumerate(plan):
        if f <= lands:
            if i == 0:
                return up * (1 - (f / float(lands)) ** 1.8)
            q = (f - last) / float(lands - last)
            return up * 4 * q * (1 - q)
        last = lands
    return 0.0


def great_die():
    """A die of gold as high as the band's knees falls out of the sky, jumps twice, rolls and lies: a twenty looks at them, and light stands in its edges."""
    k = E6.Kit("Root", 9)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    ball = k.joint(lift, (0, 0, 0), name="Ball")
    names, in_ = die_body(ball, 46, BRASS, True, "20", 0.46)
    k.done()
    plan = ((9, 300), (23, 74), (33, 24), (39, 7))

    def on(f):
        left = max(0.0, 1 - f / 40.0)
        q = q_mul(q_axis("y", -200 * left ** 1.5), q_mul(q_axis("x", 620 * left ** 1.35), q_axis("z", 160 * left ** 2)))
        return {"Lift": {"pos": (-70 * left ** 1.2, in_ + 2 + bounces(f, plan), -40 * left ** 1.2)}, "Ball": {"rot": q}}

    def loop(f):
        t = f / 120.0
        return {"Lift": {"pos": (0, in_ + 2 + 1.5 * max(0.0, math.sin(TAU * t)), 0)}, "Ball": {"rot": q_axis("y", 5 * math.sin(TAU * t))}}

    def off(f):
        d = {n: {"big": 1 - ease(8, 26, f) * 0.97, "pos": (0, 0, 0), "seen": f < 27} for n in names}
        d["Lift"] = {"pos": (0, in_ + 2 + 70 * ease(0, 26, f) ** 1.5, 0)}
        d["Ball"] = {"rot": q_axis("y", 260 * ease(0, 28, f) ** 1.6)}
        return d
    return Thing("Great_Die", k, (46, on), (120, loop), (30, off), great_die.__doc__, tall=1.3, wide=1.3)


def places_of(root):
    """The corners of everything that hangs on a node, in the node's own frame."""
    out_ = []

    def walk(n, m):
        here = m @ B.mat_t(n.pivot) @ B.mat_r(n.rot) if n is not root else np.eye(4)
        s = n.shape
        if s is not None and s.kind != "none":
            half = np.array((s.size[0], s.size[1], s.size[2] if s.kind == "box" else 0), float) / 2
            out_.extend((here @ np.append(np.array(s.offset) + half * np.array((a, b, c)), 1))[:3] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1))
        for c in n.children:
            walk(c, here @ B.mat_t(s.offset if s is not None and s.kind != "none" else (0, 0, 0)))
    walk(root, np.eye(4))
    return out_


PLANTED = {"Warrior": ("axe", 3, 176, 2.0, 14, 70), "Tank": ("sword", 3, 180, 2.3, 9, 66), "Mage": ("staff_mage", 2, 5, 1.0, 0, 52), "Healer": ("staff_healer", 3, 4, 1.0, 0, 52)}


def planted(cls):
    """The weapon of whoever struck the last blow, twice as large as they carry it, falls out of the sky and stands in the ground."""
    k = E6.Kit("Root", 9)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    stand = k.joint(lift, (0, 0, 0), name="Stand")
    if cls == "Ranger":                                                                   # three arrows as long as she is tall
        for i, (x, z, tip, side, late) in enumerate(((0, 0, 12, -6, 0), (-17, -9, 20, 16, 4), (18, -5, 4, -24, 7))):
            a = k.joint(stand, (x, 0, z), q_mul(q_axis("x", -tip), q_axis("z", side)), name="Arrow%d" % i)
            k.add(a, (0, 50, 0), (5, 116, 5), E6.wood("birch", 0.02, 3 + i), p=6.0, name="Shaft%d" % i)
            for q in (0, 90):
                for y, w in ((98, 22), (88, 18)):
                    k.add(a, (0, y, 0), (w, 14, 2) if q == 0 else (2, 14, w), E6.cloth("leaf" if y > 90 else "white", 0.08, 5 + i), p=6.0, name="Vane%d_%d_%d" % (i, q, y))
            k.add(a, (0, 64, 0), (7, 5, 7), E6.metal("gold", 0.05, 4), p=4.0, name="Wrap%d" % i)
        k.done()
        parts = ["Arrow0", "Arrow1", "Arrow2"]

        def on(f):
            d = {}
            for i, n in enumerate(parts):
                late = (0, 5, 9)[i]
                d[n] = {"pos": tuple(B.q_to_mat(k.by[n].rot)[:3, :3] @ np.array((0, slams(max(0, f - late), 5, 300, 7), 0))), "rot": q_mul(q_axis("x", quivers(f, 5 + late, 7, 1.5, 7)), q_axis("z", quivers(f, 5 + late, 4, 1.2, 7))), "seen": f >= late}
            return d

        def loop(f):
            return {n: {"rot": q_axis("z", 0.8 * math.sin(TAU * f / 120.0 + i))} for i, n in enumerate(parts)}
        lands = 5
    else:
        what, step, over, big, lean_, foot = PLANTED[cls]
        t = E6.HELD[what](step)
        body = t.roots[0]
        body.name = "Weapon"
        ys = [p[1] for p in places_of(body)]
        stands = -min(ys) if over < 90 else max(ys)
        body.pivot, body.rot = (0, stands - 13, 0), q_mul(q_axis("y", 90), q_axis("x", over))          # its broad side to the eye
        stand.rot = q_axis("z", lean_)
        stand.add(body)
        for n, x in t.by.items():
            k.by[n] = x
        k.done = lambda: k
        lands = 7

        def on(f):
            return {"Lift": {"pos": (0, slams(f, lands, 300, 8), 0), "rot": q_mul(q_axis("z", quivers(f, lands, 6)), q_axis("y", 120 * (1 - min(1.0, f / 7.0)) ** 1.4))}, **burning(f)}

        def loop(f):
            return {"Lift": {"rot": q_axis("z", 0.7 * math.sin(TAU * f / 120.0))}, **burning(f)}
    flames = [n for n, x in k.by.items() if x.shape is not None and x.shape.kind != "none" and x.shape.frames > 1]

    def burning(f):
        return {n: {"uv": (H.FRAMES // 2 - (f // 5 + i) % H.FRAMES) * k.by[n].shape.frame_stride()} for i, n in enumerate(flames)}

    def off(f):
        return {"Lift": {"pos": (0, -240 * ease(4, 28, f) ** 1.4, 0), "rot": q_axis("z", 3 * math.sin(1.1 * f) * (1 - f / 30.0))}, **burning(f)}
    return Thing("Great_" + cls, k, (40, on), (120, loop), (30, off), planted.__doc__, tall=2.4)


# ------------------------------------------------------------------------------------------------ trophies
def cairn(k, parent, seed=3, r=26, n=6, key="iron", big=1.0):
    """Stones heaped round a foot."""
    for i in range(n):
        a = TAU * (i + 0.3 * D.rnd(i, seed)) / n
        w = int(D.rnd(i, seed + 1, 15, 23) * big)
        k.add(parent, (r * math.cos(a), w * 0.30, r * 0.86 * math.sin(a)), (w, int(w * 0.8), int(w * 0.9)), stone_mat(0.02 * (i % 3), seed + i), rot=q_mul(q_axis("y", 50 * i), q_axis("x", D.rnd(i, seed + 2, -14, 14))), p=3.0, name="Stone%d" % i)


def stone_mat(b=0.0, seed=3, moss=True):
    def top(ctx, c):
        if ctx.face != "top" or not moss:
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        m = noise(j, i, 4.0, seed) > 0.56
        return np.where(m[..., None], c * 0.35 + np.array((86, 128, 46), np.float32) * 0.65, c)
    return E6.mat("iron", 1.35, 0.08 + b, [E6.mottle(5.0, 0.12, seed), E6.mottle(2.0, 0.06, seed + 9)], [top])


def ivory(b=0.0, seed=3):
    """Tusk and horn: long lines along it, yellow in its cracks."""
    def lines(ctx, v):
        q = E6.mid(ctx)
        a = q[..., 0] * 0.9 + q[..., 2] * 0.7
        return v + 0.07 * np.sin(a * 0.95 + 0.6 * np.sin(q[..., 1] * 0.22 + seed)) + 0.05 * (np.sin(q[..., 1] * 0.33 + seed) > 0.93)
    return E6.mat("horn", 1.45, -0.12 + b, [lines, E6.mottle(6.0, 0.05, seed)])


E6.P.update(__import__("sculpt").pal(**{**E6.six("horn", "4a2c2c", "87604c", "bf9a70", "e4cb9c", "f8ecc8", "fffdf0"), **E6.six("obs", "07040f", "160c28", "2b184a", "482a7c", "744cb4", "b090e4"),
                                        **E6.six("bile", "0e1f0c", "2a5418", "5a9022", "9cc832", "d4ea66", "f8fbc0"), **E6.six("brute", "0c2228", "1f4648", "417672", "7aa392", "c2bd9a", "f0e2c0"), **E6.six("helm", "07060c", "15151f", "262a38", "424a5c", "76839a", "ccd8e6"), **E6.six("rose", "2a0418", "661034", "b0204c", "e8506c", "ff94a0", "ffd8d4"),
                                        **E6.six("brass", "2e1410", "6e3a12", "b4741e", "e8ac3c", "fcd876", "fff4c4")}))


def tusk():
    """The Chieftain's tusk, taller than they are, bound with iron and a strip of his red cloth, in a heap of stones."""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    at, a = np.array((-13.0, -8.0)), 72.0
    sizes = ((31, 30), (30, 28), (27, 27), (24, 26), (20, 25), (16, 24), (12, 22), (7, 18))
    for i, (w, h) in enumerate(sizes):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        m = at + d * h / 2
        q = q_axis("z", a - 90)
        k.add(lift, (m[0], m[1], 0), (w, h + 5, w - 2 + i % 2), ivory(0.012 * i, 3 + i), rot=q, p=5.0, name="T%d" % i)
        if i in (1, 4):
            k.add(lift, (m[0], m[1], 0), (w + 5, 8, w + 4), E6.metal("iron", 0.10, 5 + i, [E6.studs("gold", [(0, -8), (0, 8)], 1.2)]), rot=q, p=4.0, name="Iron%d" % i)
        if i == 2:
            k.add(lift, (m[0], m[1] - 3, 0), (w + 4, 13, w + 3), E6.cloth("crim", 0.06, 6), rot=q, p=4.0, name="Red")
            rag = (m[0] - 6, m[1] - 6, w / 2.0 + 3)
        at = at + d * h
        a += (8, 9, 10, 10, 10, 9, 8, 0)[i]
    pic = banner_picture(CRIMSON, BRASS, 16, 44, 8, False)
    names = hang(k, lift, rag, pic, 2, "Rag", CRIMSON)
    cairn(k, lift, 7, 24, 6)
    k.done()

    def on(f):
        d = {"Lift": {"pos": (0, slams(f, 7, 320, 8), 0), "rot": q_axis("z", quivers(f, 7, 4, 1.0, 7))}}
        for i in range(6):                                                                # the stones are thrown up by it and fall about its foot
            g = f - 7
            n = "Stone%d" % i
            p = np.array(k.by[n].pivot)
            d[n] = {"seen": g >= 0, "pos": (0, 0, 0) if g < 0 else tuple(np.array((-p[0] * 0.5, 0, -p[2] * 0.5)) * (1 - min(1.0, g / 14.0)) + np.array((0, 60 * 4 * (q := min(1.0, g / 14.0)) * (1 - q), 0))), "rot": q_axis("x", 260 * (1 - min(1.0, max(0, g) / 14.0)))}
        d.update({n: {"rot": q_axis("x", quivers(f, 7, 24, 0.5, 14) * (1 + 0.4 * i))} for i, n in enumerate(names)})
        return d
    return Thing("Trophy_Tusk", k, (40, on), (150, lambda f: waves(names, f / 150.0, 7.0)), (32, sinks_), tusk.__doc__, tall=2.7)


def sinks_(f):
    return {"Lift": {"pos": (0, -260 * ease(4, 30, f) ** 1.4, 0), "rot": q_axis("z", 2 * math.sin(1.1 * f) * (1 - f / 32.0))}}


def bell():
    """The Feastmaster's dinner bell in its frame of beams, his ladle hung beside it. It rings as it lands."""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    for s in (-1, 1):
        k.add(lift, (s * 39, 48, 0), (12, 112, 12), E6.wood("oak", 0.02, 3 + s), rot=q_axis("z", s * 5), p=5.0, name="Post%d" % (s + 1))
        k.add(lift, (s * 36, 5, 0), (17, 16, 26), E6.wood("bark", 0.10, 6 + s), p=4.0, name="Foot%d" % (s + 1))
        k.add(lift, (s * 35, 96, 0), (15, 7, 15), E6.metal("iron", 0.10, 3 + s), rot=q_axis("z", s * 5), p=4.0, name="Hoop%d" % (s + 1))
    k.add(lift, (0, 108, 0), (100, 13, 14), E6.wood("oak", 0.08, 5), p=5.0, name="Beam")
    b = k.joint(lift, (0, 102, 0), name="Bell")
    k.add(b, (0, -4, 0), (7, 12, 7), E6.metal("iron", 0.06, 3), p=4.0, name="Hook")
    y = -8
    for i, (w, h) in enumerate(((18, 8), (30, 11), (37, 14), (42, 12), (54, 7))):
        m = E6.mat("brass", 1.75, -0.24 + 0.02 * i, [E6.mottle(6.0, 0.07, 3 + i), E6.brushed(3 + i)])
        k.add(b, (0, y - h / 2.0, 0), (w, h, int(w * 0.74)), m, p=4.0, name="BellA%d" % i)
        k.add(b, (0, y - h / 2.0 - 0.4, 0), (int(w * 0.74), h - 1, w), m, p=4.0, name="BellB%d" % i)
        y -= h
    c = k.joint(b, (0, -46, 0), name="Clapper")
    k.add(c, (0, -13, 0), (11, 13, 11), E6.metal("iron", 0.12, 8), p=3.0, name="Tongue")
    l = k.joint(lift, (-52, 104, 4), name="Ladle")
    k.add(l, (0, -26, 0), (5, 52, 4), E6.wood("bark", 0.16, 9), p=5.0, name="Stick")
    k.add(l, (0, -56, 3), (20, 13, 18), E6.metal("iron", 0.14, 9), p=3.0, name="Cup")
    k.done()

    def rings(f, far, dies=1e9):
        s = math.sin(TAU * f / 48.0)
        e = math.exp(-f / dies)
        return {"Bell": {"rot": q_axis("z", far * e * s)}, "Clapper": {"rot": q_axis("z", -1.5 * far * e * math.sin(TAU * f / 48.0 - 0.9))}, "Ladle": {"rot": q_axis("z", 0.4 * far * e * math.sin(TAU * f / 48.0 + 1.0))}}

    def on(f):
        d = {"Lift": {"pos": (0, slams(f, 7, 300, 6), 0), "rot": q_axis("z", quivers(f, 7, 2.5, 1.0, 6))}}
        d.update(rings(max(0, f - 7), 34, 40.0) if f >= 7 else {"Bell": {"rot": q_axis("z", 0)}, "Clapper": {"rot": q_axis("z", 0)}, "Ladle": {"rot": q_axis("z", 0)}})
        return d
    return Thing("Trophy_Bell", k, (103, on), (144, lambda f: rings(f, 5.0)), (32, sinks_), bell.__doc__, tall=1.9, wide=1.8)


def eyeball(size, slit=1.0):
    """The Void Eye: black glass round it, a violet iris with rays in it, an upright slit."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        u, v = (j + 0.5) / w * 2 - 1, (i + 0.5) / h * 2 - 1
        r, a = np.hypot(u, v), np.arctan2(v, u)
        img = np.zeros((h, w, 4), np.uint8)
        if side == "front":
            t = 0.50 + 0.10 * np.sin(17 * a) * (r > 0.3) + 0.26 * (0.85 - r)
            c = shade(VOID, np.where(r > 0.80, 0.20, t), 12)
            c = np.where((r > 0.80)[..., None], shade(tones("#2a1638", "#5a3a6e", "#9a78a8", "#d6bcd8", "#f6e8f4", "#ffffff", "#ffffff"), 0.62 - 0.35 * (r - 0.8) - 0.12 * v + 0.10 * (np.abs(np.sin(5 * a + 2 * r * 6)) < 0.2), 10), c)
            c = np.where((np.abs(u) < 0.17 * slit * np.clip(1 - np.abs(v / 0.74) ** 2, 0, 1))[..., None], np.array((8, 4, 16.0)), c)
            c = np.where((np.hypot(u + 0.34, v + 0.36) < 0.15)[..., None], np.array((255, 250, 255.0)), c)
        else:
            q = {"top": 0.62, "left": 0.52, "right": 0.36, "back": 0.30, "bottom": 0.22}[side]
            vein = np.abs(np.sin(0.55 * j + 1.3 * np.sin(0.30 * i))) < 0.14
            c = shade(tones("#2a1638", "#5a3a6e", "#9a78a8", "#d6bcd8", "#f6e8f4", "#ffffff", "#ffffff"), q - 0.20 * vein + 0.06 * (noise(j, i, 4, 3) - 0.5), 10)
            c = np.where(vein[..., None], shade(FLESH, 0.36 + q * 0.3, 8), c)
        img[..., :3], img[..., 3] = np.round(c), 255
        return img
    return paint


def eye():
    """The Great Void Eye in a claw of black stone. It is shut, and opens, and looks about: it still sees them."""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    ob = lambda b, s: E6.mat("obs", 1.6, -0.24 + b, [E6.mottle(7.0, 0.12, s)])
    k.add(lift, (0, 6, 0), (50, 16, 46), ob(0.0, 3), rot=q_axis("y", 20), p=3.0, name="Base")
    k.add(lift, (0, 17, 0), (34, 12, 32), ob(0.05, 4), rot=q_axis("y", 50), p=3.0, name="Neck")
    claws = []
    for i, a in enumerate((35, 145, 215, 325)):                                           # four fingers that bow round it
        c = k.joint(lift, (0, 18, 0), q_axis("y", a), name="Claw%d" % i)
        claws.append(c.name)
        for j, (z, y, w, h, tip) in enumerate(((15, 8, 13, 34, 40), (34, 32, 11, 32, 8), (35, 58, 8, 28, -20), (26, 78, 5, 18, -44))):
            k.add(c, (0, y, z), (w, h, w), ob(0.03 * j, 5 + i + j), rot=q_axis("x", tip), p=4.0, name="Bone%d_%d" % (i, j))
    ball = k.joint(lift, (0, 62, 0), name="Ball")
    glass = lambda size: E6.glows(VOID and hexes(VOID), lambda p: 0.0)
    for n, size in (("EyeA", (40, 32, 32)), ("EyeB", (32, 40, 32)), ("EyeC", (32, 32, 41))):
        x = Node(n, shape=Shape("box", size, shading="fullbright", painter=eyeball(size)))
        ball.add(x)
        k.keep(x, n)
    lids = []
    for s, n in ((1, "LidUp"), (-1, "LidLow")):
        j = k.joint(ball, (0, 0, 0), name=n)
        lids.append(n)
        k.add(j, (0, s * 13, 9), (44, 19, 32), E6.mat("obs", 1.5, -0.12, [E6.mottle(5.0, 0.10, 6)]), p=4.0, name=n + "A")
        k.add(j, (0, s * 5, 22), (38, 9, 8), E6.mat("obs", 1.5, -0.04, [E6.mottle(5.0, 0.10, 7)]), p=4.0, name=n + "B")
    k.done()

    def gaze(open_, yaw=0.0, pitch=0.0, up=0.0):
        return {"Ball": {"pos": (0, up, 0), "rot": q_mul(q_axis("y", yaw), q_axis("x", pitch))}, "LidUp": {"rot": q_axis("x", -74 * open_)}, "LidLow": {"rot": q_axis("x", 66 * open_)}}

    def on(f):
        d = {"Lift": {"pos": (0, slams(f, 7, 300, 6), 0), "rot": q_axis("z", quivers(f, 7, 3, 1.0, 6))}}
        shut_ = 1 - ease(9, 15, f)
        d.update({c: {"rot": q_axis("x", 26 * shut_)} for c in claws})
        d.update(gaze(ease(24, 30, f), 26 * ease(34, 38, f) - 52 * ease(44, 49, f) + 26 * ease(54, 58, f), 0, -3 * shut_))
        return d

    def loop(f):
        t = f / 210.0
        blink = 1 - bump(60, 70, f) - bump(150, 158, f) - bump(160, 168, f)
        look_ = 24 * (ease(20, 25, f) - ease(72, 78, f)) - 26 * (ease(100, 106, f) - ease(176, 184, f))
        return gaze(max(0.0, blink), look_, 5 * math.sin(TAU * t), 2.2 * math.sin(TAU * 2 * t))
    return Thing("Trophy_Eye", k, (60, on), (210, loop), (32, lambda f: {**sinks_(f), **gaze(1 - ease(0, 5, f))}), eye.__doc__, tall=1.7, wide=1.6)


def fist():
    """The Brute's fist, as high as a man's belt, stitched across its wrist and still clenched: it comes up out of a heap of stones in its iron cuff, a spike of bone through it.
    (What hangs of him in the camp is the same: camp6.fist.)"""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    cairn(k, lift, 5, 33, 6)

    def seam(ctx, c):
        if ctx.face not in ("front", "left"):
            return c
        i, j = np.mgrid[0:ctx.h, 0:ctx.w]
        y = 0.74 * ctx.h + 2.0 * np.sin(j * 0.23)
        stitch = (np.abs(i - y) < 6.0) & (j % 9 < 2.6) & (j > 2) & (j < ctx.w - 3)
        c = np.where(stitch[..., None], np.array((186, 44, 44), np.float32), c)
        return np.where((np.abs(i - y) < 1.4)[..., None], np.array((96, 14, 28), np.float32), c)
    skin = lambda b=0.0, n=3, deco=(): E6.mat("brute", 1.50, b - 0.34, [E6.mottle(6.0, 0.12, n), E6.mottle(2.4, 0.05, n + 7)], list(deco))
    k.add(lift, (0, 17, 0), (44, 26, 38), E6.metal("iron", 0.06, 5, [E6.studs("gold", [(0, -13), (0, 0), (0, 13)], 1.8)]), p=5.0, name="Cuff")
    k.add(lift, (0, 31, 0), (48, 7, 42), E6.metal("iron", 0.18, 6), p=4.0, name="Rim")
    hand = k.joint(lift, (0, 33, 0), q_axis("z", -5), name="Hand")
    k.add(hand, (0, 23, -2), (58, 46, 40), skin(0.0, 3, [seam]), p=6.0, name="Back")
    for i, x in enumerate((-21.5, -7.2, 7.2, 21.5)):                               # four fingers, folded down before the palm
        k.add(hand, (x, 48 - (i == 3) * 3, 3), (13, 17, 34), skin(0.22 - 0.05 * (i % 2), 5 + i), p=5.0, name="Knuckle%d" % i)
        k.add(hand, (x, 36 - (i == 3) * 3, 21), (12, 25, 12), skin(0.07 - 0.03 * (i % 2), 9 + i), p=5.0, name="Finger%d" % i)
    k.add(hand, (-17, 22, 25), (34, 12, 13), skin(0.12, 14), rot=q_axis("z", 24), p=5.0, name="Thumb")
    bone = k.joint(hand, (27, 44, -8), q_axis("z", -36), name="Spike")
    k.add(bone, (0, 14, 0), (12, 52, 12), ivory(0.10, 4), p=5.0, name="Bone")
    k.add(bone, (0, 47, 0), (7, 18, 7), ivory(0.18, 5), p=4.0, name="Tip")
    k.done()
    return Thing("Trophy_Fist", k, (40, lambda f: {"Lift": {"pos": (0, slams(f, 7, 280, 6), 0)}, "Hand": {"rot": q_axis("z", quivers(f, 8, 8, 0.8, 9))}}), (120, lambda f: {"Hand": {"rot": q_axis("z", 0.9 * math.sin(TAU * f / 120.0))}}), (32, sinks_),
                 fist.__doc__, tall=1.9, wide=1.2)


def helm():
    """The Guardian's helm on a stone that moss has begun to take: black iron, a crown of five spikes on it, its light still behind the slit. (In the camp: camp6.crown.)"""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    k.add(lift, (0, 13, 0), (60, 30, 50), stone_mat(-0.02, 4), p=4.0, name="Block")
    for i, (x, z, w) in enumerate(((36, 12, 20), (-35, 8, 23), (14, -28, 22), (-20, 26, 15))):
        k.add(lift, (x, w * 0.30, z), (w, int(w * 0.8), int(w * 0.9)), stone_mat(0.03 * (i % 2), 6 + i), rot=q_axis("y", 40 * i + 12), p=3.0, name="Stone%d" % i)
    head = k.joint(lift, (0, 28, 0), q_mul(q_axis("y", -8), q_axis("z", 4)), name="Helm")
    iron = lambda b=0.0, n=4: E6.mat("helm", 1.5, b - 0.40, [E6.mottle(5.0, 0.08, n), E6.mottle(2.0, 0.05, n + 9)])
    k.add(head, (0, 22, 0), (48, 44, 42), iron(0.02, 3), p=6.0, name="Skull")
    k.lit(head, (0, 25, 20.8), (40, 9, 3), E6.glows(hexes(VOID), lambda p: 0.90 - 0.012 * np.abs(p[..., 0])), name="Slit")
    k.add(head, (0, 16, 22), (8, 30, 7), iron(0.20, 5), p=4.0, name="Nose")
    for s in (-1, 1):
        k.add(head, (s * 20, 8, 11), (12, 32, 24), iron(0.10, 6), rot=q_axis("y", s * 12), p=5.0, name="Cheek%d" % (s + 1))
    k.add(head, (0, 45, 0), (56, 9, 50), E6.metal("gold", 0.02, 5), p=5.0, name="Band")
    for i, (x, h) in enumerate(((-23, 22), (-12, 30), (0, 40), (12, 30), (23, 22))):
        z = 19 - 0.022 * x * x
        a = k.joint(head, (x, 48, z), q_axis("z", -0.75 * x), name="Spike%d" % i)
        k.add(a, (0, h / 2.0, 0), (9, h, 9), iron(0.16, 7 + i), p=4.0, name="Iron%d" % i)
        k.lit(a, (0, h + 4, 0), (7, 9, 7), E6.glows(hexes(VOID), lambda p: 0.80 + 0.02 * p[..., 1]), rot=q_axis("y", 45), name="Point%d" % i)
    k.done()
    glow = lambda f, n=120: {"Slit": {"big": (1, 1 + 0.22 * math.sin(TAU * f / n), 1)}}
    return Thing("Trophy_Crown", k, (40, lambda f: {"Lift": {"pos": (0, slams(f, 7, 280, 6), 0)}, "Helm": {"rot": q_axis("z", quivers(f, 8, 7, 0.8, 9))}, **glow(0)}), (120, glow), (32, lambda f: {**sinks_(f), **glow(0)}),
                 helm.__doc__, tall=2.1, wide=1.2)


def briar():
    """Hedera's rose, dark as wine, still growing out of a knot of her thorns."""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    vine = lambda b, s: E6.wood("bark", 0.04 + b, s)
    arcs = []
    for i in range(4):                                                                    # four bows of thorn that cross
        a = k.joint(lift, (0, 0, 0), q_axis("y", 45 * i + 12), name="Arc%d" % i)
        arcs.append(a.name)
        for j in range(5):
            b = math.radians(18 + 36 * j)
            r = 31 + 3 * (i % 2)
            k.add(a, (r * math.cos(b), r * 0.92 * math.sin(b) - 2, 0), (22, 8 - abs(j - 2) % 2, 8), vine(0.03 * (j % 3), 3 + i + j), rot=q_axis("z", math.degrees(b) + 90), p=4.0, name="V%d_%d" % (i, j))
            if j % 2 == i % 2:
                k.add(a, ((r + 8) * math.cos(b), (r + 8) * 0.92 * math.sin(b) - 2, 0), (4, 13, 4), E6.mat("horn", 1.3, 0.05), rot=q_axis("z", math.degrees(b) - 90), p=3.0, name="Th%d_%d" % (i, j))
    stem = k.joint(lift, (0, 24, 0), name="Stem")
    k.add(stem, (0, 16, 0), (6, 44, 6), E6.mat("leaf", 1.3, -0.05, [E6.mottle(4.0, 0.10, 4)]), p=5.0, name="Stalk")
    for s in (-1, 1):
        k.add(stem, (s * 13, 18 + 6 * s, 1), (22, 3, 12), E6.mat("leaf", 1.35, 0.04, [E6.mottle(4.0, 0.08, 5)]), rot=q_mul(q_axis("z", s * 24), q_axis("x", 14)), p=5.0, name="Leaf%d" % (s + 1))
    head = k.joint(stem, (0, 42, 0), name="Head")
    red = lambda b, s: E6.mat("rose", 1.45, b, [E6.mottle(4.0, 0.06, s)])
    k.add(head, (0, 6, 0), (15, 15, 15), red(0.10, 3), rot=q_axis("y", 45), p=4.0, name="HeartR")
    petals_ = []
    for ring, (n, r, w, h, tip) in enumerate(((4, 9, 17, 17, 14), (5, 15, 20, 17, 42))):
        for i in range(n):
            j = k.joint(head, (0, 1, 0), q_axis("y", 360.0 * i / n + 24 * ring), name="P%d_%d" % (ring, i))
            petals_.append((j.name, ring))
            k.add(j, (0, h / 2.0 - 1, r), (w, h, 4), red(0.02 - 0.08 * ring, 5 + i), rot=q_axis("x", tip), p=4.0, name="Petal%d_%d" % (ring, i))
    k.done()

    def on(f):
        d = {a: {"rot": q_mul(q_axis("y", 90 * (1 - out(min(1.0, f / 22.0), 2))), q_axis("z", 0)), "pos": (0, -42 * (1 - out(min(1.0, max(0, f - 2 * i) / 14.0), 2.4)), 0)} for i, a in enumerate(arcs)}
        d["Stem"] = {"pos": (0, -80 * (1 - out(min(1.0, max(0, f - 8) / 20.0), 2)), 0), "rot": q_axis("z", quivers(f, 20, 8, 0.4, 14))}
        op = ease(24, 44, f)
        d.update({n: {"rot": q_axis("x", (-34 if r else -14) * (1 - op))} for n, r in petals_})
        return d

    def loop(f):
        t = TAU * f / 180.0
        d = {"Stem": {"rot": q_mul(q_axis("z", 3 * math.sin(t)), q_axis("x", 2 * math.sin(t + 1)))}}
        d.update({n: {"rot": q_axis("x", 3 * math.sin(t + r))} for n, r in petals_})
        return d
    return Thing("Trophy_Rose", k, (50, on), (180, loop), (32, sinks_), briar.__doc__, tall=1.6, wide=1.3)


def heart_of_steel():
    """The Firesteel Golem's heart: a coal that beats behind bars of blued steel, on a block of its own armour."""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    st = lambda b, s, dec=(): E6.metal("steel", b, s, dec)
    k.add(lift, (0, 10, 0), (52, 22, 44), st(-0.10, 3, [E6.studs("gold", [(5, -16), (5, 16)], 1.4)]), rot=q_axis("y", 12), p=3.0, name="Base")
    k.add(lift, (4, 25, -2), (36, 12, 32), st(-0.02, 4), rot=q_axis("y", -14), p=3.0, name="Step")
    cage = k.joint(lift, (0, 58, 0), name="Cage")
    fire = E6.glows(D.HOT, E6.heart(0.34, 0.98, 17.0))
    core = k.joint(cage, (0, 0, 0), q_axis("y", 45), name="Core")
    k.lit(core, (0, 0, 0), (24, 30, 24), fire, name="CoalA")
    k.lit(core, (0, 0, 0), (30, 22, 22), fire, name="CoalB")
    k.lit(core, (0, 0, 0), (22, 22, 30), fire, name="CoalC")
    for i in range(6):
        c = k.joint(cage, (0, 0, 0), q_axis("y", 60 * i), name="Rib%d" % i)
        for s in (-1, 1):
            k.add(c, (0, s * 10, 22), (7, 24, 6), st(0.02, 5 + i), rot=q_axis("x", s * 16), p=4.0, name="Bar%d_%d" % (i, s + 1))
    for y, w in ((25, 40), (-25, 40)):
        k.add(cage, (0, y, 0), (w, 7, w), st(0.04, 8), rot=q_axis("y", 45), p=4.0, name="Cap%d" % (y > 0))
    k.add(cage, (0, 33, 0), (12, 10, 12), E6.metal("gold", 0.0, 8), rot=q_axis("y", 45), p=4.0, name="Knob")
    k.done()
    beat = lambda f: 1 + 0.16 * max(0.0, math.sin(TAU * f / 40.0)) ** 3 + 0.08 * max(0.0, math.sin(TAU * f / 40.0 - 0.9)) ** 3
    beats = lambda f: {n: {"big": beat(f)} for n in ("CoalA", "CoalB", "CoalC")}
    return Thing("Trophy_Heart", k, (40, lambda f: {"Lift": {"pos": (0, slams(f, 7, 280, 5), 0), "rot": q_axis("z", quivers(f, 7, 2.5, 1, 6))}, "Cage": {"rot": q_axis("y", 180 * (1 - ease(6, 24, f)))}, **beats(f)}), (120, beats),
                 (32, lambda f: {**sinks_(f), **beats(f)}), heart_of_steel.__doc__, tall=1.6, wide=0.9)


def claws():
    """The claws of the Voidtaken Bear, five of black glass as long as an arm, driven into the ground as if the paw were still about to close."""
    k = E6.Kit("Root", 4)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    ob = lambda b, s: E6.mat("obs", 1.6, -0.22 + b, [E6.mottle(6.0, 0.10, s)])
    glow = E6.glows(hexes(VOID), lambda p: 0.58 + 0.01 * p[..., 1])
    names = []
    for i, (x, z, big, turn_) in enumerate(((-44, 6, 0.82, -26), (-23, -9, 1.0, -13), (0, -14, 1.12, 0), (23, -9, 1.0, 13), (44, 6, 0.82, 26))):
        c = k.joint(lift, (x, 0, z), q_axis("y", turn_), name="Claw%d" % i)
        names.append(c.name)
        for j, (y, zz, w, h, tip) in enumerate(((11, 0, 18, 32, -6), (36, 4, 15, 30, 14), (59, 15, 11, 26, 36), (76, 31, 7, 20, 60))):
            k.add(c, (0, y * big, zz * big), (int(w * big), int(h * big), int(w * big)), ob(0.03 * j, 3 + i + j), rot=q_axis("x", tip), p=4.0, name="C%d_%d" % (i, j))
        k.lit(c, (0, 2, 9 * big), (int(22 * big), 7, 5), glow, name="Glow%d" % i)
    k.done()

    def on(f):
        d = {}
        for i, n in enumerate(names):
            late = (6, 3, 0, 3, 6)[i]
            d[n] = {"pos": (0, slams(max(0, f - late), 6, 260, 8), 0), "rot": q_axis("x", quivers(f, 6 + late, 9, 1.0, 7)), "seen": f >= late}
        return d
    flex = lambda f: {n: {"rot": q_axis("x", 3.0 * math.sin(TAU * f / 160.0 + 0.6 * i))} for i, n in enumerate(names)}
    return Thing("Trophy_Claws", k, (40, on), (160, flex), (32, sinks_), claws.__doc__, tall=1.5, wide=1.9)

# ------------------------------------------------------------------------------------------------ a level gained
def ints(ramp):
    return [tuple(int(round(v)) for v in c) for c in ramp]


def hoop(ramp, r=46, n=14, high=9, thick=4, tip=0.0, k=0.70):
    """A ring of light in blocks: straight pieces that close round a body, each lit from its middle; every other one a step lower."""
    long_ = int(round(2 * (r + thick / 2.0) * math.tan(math.pi / n))) + 1

    def build(node):
        for i in range(n):
            a = 360.0 * i / n
            size = (long_, high - 2 * (i % 2), thick)
            node.add(Node("%s_%d" % (node.name, i), pivot=(r * math.sin(math.radians(a)), 0, r * math.cos(math.radians(a))), rot=q_axis("y", a), shape=Shape("box", size, shading="fullbright", transparent=True, faces=["front", "back", "top", "bottom"],
                          painter=lambda face, w, h, frame=None, i=i: strip_of_light(ramp, w, h, face, k + 0.08 * (i % 3 == 0)))))
    return build


def strip_of_light(ramp, w, h, face, k):
    i, j = np.mgrid[0:h, 0:w]
    v = np.abs((i + 0.5) / h * 2 - 1)
    t = k + 0.28 * (1 - v) - 0.42 * v ** 2 + 0.05 * (D._hash(i, j // 2, 7) - 0.5)
    if face in ("top", "bottom"):
        t = np.full((h, w), k + (0.12 if face == "top" else -0.25))
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3], img[..., 3] = np.round(shade(np.array(ramp, float), t, 10)), 255
    return img


def sign_pic(ramp, i, k=1.7, tone_=4):
    n = int(13 * k) | 1
    d = D.Ink(n, n)
    m = Y.sign_mask(d, i, n / 2.0, n / 2.0, 0.0, k)
    d.contour(0, 0, over=m)
    d.lay(m, tone_)
    return shown(d, ramp)


def level(cls):
    """A level gained: rings of light run up them in their own colour, signs turn round them as they climb, light goes up behind; over their head it all comes together in a star, and falls in crumbs."""
    ramp = ints(CLASS[cls][0])
    g = Show("Level_" + cls, 112, level.__doc__)
    salt = list(CLASS).index(cls)
    opens(g, Y.circle_pics(ramp, 31, 8, 9, salt), 0, (0, 2, 5, 9, 13, 44, 52, 60, 68), 2.0, spin=1.4)
    light = Y.streaks_pics(ramp, 44, 66, 14, 11, 31 + salt)
    g.flat(light, lambda f: Y.standing(2.3, light[0].shape[0], -14), (4, 78), 2.3, frame=lambda f: (f - 4) / 5.3)
    climbs = lambda f, s: ease(s, s + 34, f)
    for q, (s, r, n) in enumerate(((3, 47, 14), (13, 41, 12), (23, 36, 12))):
        def at(f, s=s):
            return (0, 6 + 132 * climbs(f, s), 0)
        g.group(hoop(ramp, r, n, 10 - q, 4), at, (s, s + 40), lambda f, s=s, q=q: q_mul(q_axis("y", (5.0 if q % 2 == 0 else -5.0) * (f - s)), q_axis("z", 7 * math.sin(0.12 * (f - s) + q))))
    marks = g.pieces
    for i in range(6):                                                                    # signs that turn round them and climb
        pic = sign_pic(ramp, i + salt)
        s = 8 + 3 * i

        def where(f, i=i, s=s):
            a = TAU * i / 6 + 0.075 * f
            return (56 * math.sin(a), 22 + 108 * ease(s, s + 52, f), 56 * math.cos(a))
        g.flat(pic, where, (s, s + 60), 1.7, lambda f, i=i: q_axis("y", math.degrees(TAU * i / 6 + 0.075 * f)), lambda f, s=s: swell(f, s, s + 60, 6, 14), both=True)
    # the star over their head
    star = []
    for t in range(5):
        a = Art(2.2, 2.2, 40)
        a.cut_star(0, 0, 8, (0.45, 0.95, 1.05, 0.95, 0.70)[t], (0.18, 0.26, 0.22, 0.14, 0.07)[t], np.array(ramp, float), 0.95 - 0.10 * t, 1.0, 0.39 * (t % 2), 1.5, 0.0, 3, long=[1, 0.55] * 4, heart=0.5)
        star.append(a.image())
    g.flat(star, lambda f: (0, 196, 4), (50, 78), 58 / 40.0, frame=lambda f: sum(f - 50 >= t for t in (2, 5, 11, 19)))
    for i in range(6):
        a, v, s = TAU * i / 6, D.rnd(i, 91, 0.8, 2.0), 51 + i % 3
        g.group(crumb(ramp, (7, 5, 6)[i % 3], 0.70), lambda f, a=a, v=v, s=s, i=i: (v * (f - s) * math.cos(a) * 0.98 ** (f - s), max(3.0, 192 + D.rnd(i, 92, 0.6, 2.4) * (f - s) - 0.085 * (f - s) ** 2), v * (f - s) * math.sin(a) * 0.98 ** (f - s) + 4), (s, 110),
                lambda f, i=i: q_mul(q_axis("y", 8 * f + 60 * i), q_axis("x", 6 * f)), lambda f, s=s: min(1.0, (f - s + 1) / 3.0) * (1 - ease(92, 109, f)), "crumb%d" % (i % 3))
    return g


# ------------------------------------------------------------------------------------------------ a spell that becomes another
TOP = 172.0                                     # where it gathers: over their head, texels from the floor


def matter(el):
    """What an element's stuff is, in blocks: (its light, builders of its pieces, whether they shine)."""
    def one(size, paint, glow):
        def build(node):
            node.shape = Shape("box", size, painter=paint, shading="fullbright" if glow else "flat", transparent=True)
        return build

    def leaf_(i):
        return Y.leaf(ints(LEAF), (30, 25, 34)[i % 3], (10, 9, 11)[i % 3], 0.05 * (i % 2))

    def shard(ramp, i):
        def build(node):
            w, h = ((9, 26), (8, 20), (11, 30))[i % 3]
            node.shape = Shape("box", (w, h, w), painter=gem(ramp, 5 + i, 0.06, 0.2), shading="fullbright")
            node.add(Node(node.name + "t", pivot=(0, h / 2.0, 0), rot=CORNER, shape=Shape("box", (w - 2,) * 3, painter=gem(ramp, 9 + i, 0.16), shading="fullbright")))
        return build

    def plate_(i):
        return one(((22, 26, 5), (18, 18, 5), (26, 16, 5))[i % 3], chunk(IRON, 7 + i, 0.06, 0.05, 0.12, 0.24, cut=3), False)

    def petal(i):
        return Y.leaf(ints(LIGHT), (26, 22, 29)[i % 3], (11, 10, 12)[i % 3], 0.08 * (i % 2), 18)
    rock = lambda i: one(((20, 16, 18), (14, 13, 15), (17, 20, 14))[i % 3], chunk(ROCK, 5 + i, 0.02, 0.06, 0.13, 0.16, HOT if el == "lava" else None, 0.0, cut=2), False)
    return {"fire": (HOT, lambda i: one(((13, 12, 13), (10, 10, 10), (16, 13, 14))[i % 3], ember(HOT, i, 0.80, 0.40), True)), "ice": (ICE, lambda i: shard(ICE, i)), "storm": (tones(*D.STORM), lambda i: one(((5, 26, 5), (6, 19, 6), (4, 31, 4))[i % 3], chunk(tones("#2a120c", "#6e3018", "#b8622c", "#eea04a", "#ffd488", "#fff0cc", "#ffffff"), 5 + i, 0.05), False)),
            "light": (SUN, petal), "earth": (tones("#2a1c10", "#6a4a1c", "#a8802c", "#dcb84e", "#f6e08c", "#fff6d0", "#ffffff"), rock), "mend": (Y_BLOOM, leaf_), "steel": (STEEL, plate_),
            "void": (VOID, lambda i: one(((15, 19, 13), (12, 12, 12), (18, 13, 15))[i % 3], chunk(OBSID, 5 + i, 0.02, 0.05, 0.14, 0.24, VOID, 0.0, cut=2), False)),
            "wind": (tones("#0e2a2a", "#1c5a4c", "#3c9a74", "#86d0a0", "#c8f0c8", "#f2ffec", "#ffffff"), leaf_), "arcane": (ARC, lambda i: shard(ARC, i))}[el]


Y_BLOOM = np.array(Y.BLOOM, float)


def gather(el, spin=1):
    """An element comes together over a hero's head: its stuff winds in from all round, a heart of it swells and trembles, is still for a breath, and breaks; a ring runs out over
    the ground, the pieces fall, and where it broke a ring of light stays for what the spell is now."""
    ramp, piece = matter(el)
    ri = ints(ramp)
    g = Show("Gather_" + el.capitalize(), 150, gather.__doc__)
    breaks = 50
    n = 7 if el in ("light", "mend", "wind") else 10 if el in ("ice", "arcane") else 12              # (a leaf is three nodes, a crystal two)
    opens(g, Y.circle_pics(ri, 31, 8, 9, len(el)), 0, (0, 3, 8, 16, 26, 52, 58, 64, 70), 2.0, spin=spin * 1.0)

    def coil(i, f, s):
        """In along a coil, faster and faster; its place and the way it goes."""
        k = min(1.0, max(0.0, (f - s) / float(breaks - 8 - s)))
        k = k ** 1.7
        a = TAU * (i * 0.381966) + spin * TAU * 1.15 * k
        r = (104 - 14 * (i % 3)) * (1 - k) ** 0.85 + 6 * (1 - k)
        y = 18 + 22 * (i % 4) + (TOP - 18 - 22 * (i % 4)) * k ** 0.8
        return np.array((r * math.cos(a), y, 0.86 * r * math.sin(a)))
    for i in range(n):
        s = 1 + (i * 5) % 17
        def turn(f, i=i, s=s):
            d = coil(i, f + 1, s) - coil(i, f, s)
            return q_mul(Y.along(d if np.linalg.norm(d) > 0.01 else np.array((0, 1.0, 0)), 9.0 * f + 40 * i), QI)
        g.group(piece(i), lambda f, i=i, s=s: coil(i, f, s), (s, breaks - 7), turn, lambda f, s=s: min(1.0, (f - s + 1) / 6.0) * (1 - 0.45 * ease(breaks - 16, breaks - 7, f)), "in%d" % (i % 3))
    # the heart
    size = lambda f: (0.12 + 0.95 * ease(8, breaks - 8, f) ** 1.3 + 0.07 * math.sin(1.3 * f) * ease(20, 40, f)) * (1 - 0.35 * ease(breaks - 7, breaks - 2, f))

    def heart_(node):
        for q, (sz, rot) in enumerate((((26, 26, 26), CORNER), ((30, 18, 18), QI), ((18, 30, 18), QI), ((18, 18, 30), QI))):
            node.add(Node("%s_%d" % (node.name, q), rot=rot, shape=Shape("box", sz, painter=(gem if el in ("ice", "arcane") else ember)(ramp, 3 + q, *((0.16,) if el in ("ice", "arcane") else (0.92, 0.42))), shading="fullbright")))
    shake = lambda f: 1.6 * ease(26, breaks - 6, f) * (1 - ease(breaks - 6, breaks - 4, f))
    g.group(heart_, lambda f: (shake(f) * math.sin(2.7 * f), TOP + shake(f) * math.sin(3.4 * f + 1), 0), (6, breaks), lambda f: q_mul(q_axis("y", 5.0 * f * spin), q_axis("x", 3.0 * f)), size)
    for i in range(3 if el in ("fire", "lava") else 0):
        pics = H.tongue(34, 56, 5 + i, 1.0, 0.10 * (i - 1))
        g.flat(pics, lambda f, i=i: (14 * (i - 1), TOP + 24 * size(f), 7 - 4 * abs(i - 1)), (12, breaks), 1.0, lambda f, i=i: q_mul(q_axis("x", -12), q_axis("z", -13 * (i - 1))), size, lambda f, i=i: (f // 4 + i) % len(pics), both=True)
    # it breaks
    star = []
    for t in range(5):
        a = Art(2.9, 2.9, 32)
        a.cut_star(0, 0, 12, (0.80, 1.34, 1.40, 1.20, 0.90)[t], (0.36, 0.46, 0.34, 0.18, 0.08)[t], ramp, 1.0 - 0.10 * t, 1.0, 0.26 * (t % 2), 1.4, 0.0, 2, long=[1, 0.6, 0.8] * 4, heart=0.55)
        star.append(a.image())
    g.flat(star, lambda f: (0, TOP, -6), (breaks, breaks + 17), 64 / 32.0, frame=lambda f: sum(f - breaks >= t for t in (2, 4, 8, 12)))
    ring = Y.ring_pics(ri, 30, 9, 12, 5)
    g.flat(ring, lambda f: (0, 1.6, 0), (breaks + 1, breaks + 36), 3.0, lambda f: q_mul(q_axis("y", 0.6 * f), LIE), frame=lambda f: (f - breaks - 1) / 4.0, both=True)
    for i in range(n):
        a, v, s = TAU * (i + 0.4 * D.rnd(i, 95)) / n, D.rnd(i, 93, 1.3, 2.9), breaks + i % 2
        floor_ = 4.0

        def falls(f, a=a, v=v, s=s, i=i):
            t = f - s
            up = D.rnd(i, 94, 0.4, 3.0)
            y = TOP + up * t - 0.10 * t * t
            land = (up + math.sqrt(up * up + 4 * 0.10 * (TOP - floor_))) / (2 * 0.10)
            t_ = min(t, land)
            return np.array((v * t_ * math.cos(a), max(floor_, y), v * t_ * math.sin(a) * 0.9))
        light_ = el in ("mend", "wind", "light")
        g.group(piece(i), falls, (s, 116), lambda f, i=i: q_mul(q_axis("y", 60 * i + 5 * min(f, 100)), q_axis("x", (4 if light_ else 11) * min(f, 98) + 30 * i)), lambda f, s=s: 0.72 * min(1.0, (f - s + 2) / 3.0) * (1 - ease(98, 115, f)), "in%d" % (i % 3))
    # and a ring of light stays behind the place, turning, for what comes now
    halo = []
    for t in range(4):
        a = Art(2.7, 2.7, 32)
        d, ang = a.polar()
        q, w = (ang / TAU * 24 + 0.25 * t) % 1.0, (ang / TAU * 6 + 0.25) % 1.0
        a.lay((np.abs(d - 1.12) < 0.034) & (w < 0.86) | (np.abs(d - 1.25) < 0.036) & (q < 0.45) | (np.abs(d - 0.98) < 0.022) & (w > 0.30), 0.56, ramp)
        a.lay((np.abs(d - 1.12) < 0.016) & (w > 0.2) & (w < 0.66), 0.86, ramp)
        a.rim(ramp, 0.0, 1)
        halo.append(a.image())
    g.flat(halo, lambda f: (0, TOP, -16), (breaks + 4, 148), 64 / 32.0, lambda f: q_mul(q_axis("x", -12), q_axis("z", spin * 0.9 * f)), lambda f: min(1.0, 0.35 + (f - breaks - 4) / 9.0) * (1 - ease(132, 147, f)), lambda f: (f // 6) % 4)
    return g


ELEMENTS = ("fire", "ice", "storm", "light", "earth", "mend", "steel", "void", "wind", "arcane")

# ------------------------------------------------------------------------------------------------ what a spell is now, where it has nothing of its own to show
class Emblem:
    """A small thing in blocks that opens where an element has just broken, turns there for a moment, and goes. build(k, mid): on the joint in its middle.
    how: turns (it goes round), rises (it comes up out of the ground), swings (it only sways)."""

    def __init__(self, word, build, how="turns", tall=1.0, wide=1.0, more=None):
        self.word, self.build, self.how, self.tall, self.wide, self.more = word, build, how, tall, wide, more

    def __call__(self):
        k = E6.Kit("Root", 7)
        lift = k.joint(k.root, (0, 0, 0), name="Lift")
        self.build(k, lift)
        k.done()
        parts = [(n, np.array(x.pivot, float)) for n, x in k.by.items() if n != "Lift"]
        seen = [n for n, x in k.by.items() if x.shape.kind != "none"]
        tall = max(p[1] for p in places_of(k.root)) if self.how == "rises" else 0.0
        extra = self.more or (lambda f, t: {})

        def sized(b):
            return {n: ({"pos": tuple(p * (b - 1)), "big": b, "seen": b > 0.03} if n in seen else {"pos": tuple(p * (b - 1))}) for n, p in parts}

        def merged(a, b):
            for n, d in b.items():
                m = a.setdefault(n, {})
                for q, v in d.items():
                    m[q] = tuple(x + y for x, y in zip(m[q], v)) if q == "pos" and q in m else v
            return a

        def on(f):
            if self.how == "rises":
                q = min(1.0, f / 11.0)
                up = (1 - (1 - q) ** 2.4) * (1 + 0.10 * math.sin(math.pi * min(1.0, max(0.0, (f - 5) / 10.0))))
                return merged({"Lift": {"pos": (0, -(tall + 6) * (1 - up), 0)}}, extra(f, 0.0))
            q = min(1.0, f / 12.0)
            b = (1 - (1 - q) ** 2.2) * (1 + 0.22 * math.sin(math.pi * min(1.0, max(0.0, (f - 4) / 13.0))))
            d = sized(max(0.02, b))
            d["Lift"] = {"rot": q_axis("y", (-200 if self.how == "turns" else -50) * (1 - q) ** 1.6)}
            return merged(d, extra(f, 0.0))

        def loop(f):
            t = f / 120.0
            d = {"Lift": {"rot": q_axis("y", 360 * t) if self.how == "turns" else q_axis("z", 3 * math.sin(TAU * t)), "pos": (0, 0 if self.how == "rises" else 2.5 * math.sin(TAU * t), 0)}}
            if self.how == "rises":
                d = {}
            return merged(d, extra(f, t))

        def off(f):
            if self.how == "rises":
                return merged({"Lift": {"pos": (0, -(tall + 8) * ease(0, 13, f), 0)}}, extra(0, 0.0))
            return merged({**sized(max(0.02, (1 + 0.25 * math.sin(math.pi * min(1.0, f / 5.0))) * (1 - ease(3, 13, f)))), "Lift": {"rot": q_axis("y", 150 * ease(0, 14, f))}}, extra(0, 0.0))
        return Thing(self.word, k, (18, on), (120, loop), (14, off), self.build.__doc__ or self.word, tall=self.tall, wide=self.wide)


def lit_box(k, parent, at, size, ramp, hot=0.80, fall=0.40, rot=B.QI, name=None):
    n = Node("", pivot=at, rot=rot, shape=Shape("box", size, painter=ember(ramp, k.n + 3, hot, fall), shading="fullbright", transparent=True))
    parent.add(n)
    return k.keep(n, name)


def round_(n, r, start=0.0):
    return [(r * math.cos(start + TAU * i / n), r * math.sin(start + TAU * i / n), start + TAU * i / n) for i in range(n)]


def e_embers(k, m):
    """Five embers that go round one another."""
    for i, (x, z, a) in enumerate(round_(5, 40)):
        j = k.joint(m, (x, 8 * math.sin(2.5 * i), z), q_axis("y", -math.degrees(a)), name="E%d" % i)
        lit_box(k, j, (0, 0, 0), (13, 13, 13), HOT, 0.90, 0.42, CORNER, "A%d" % i)
        lit_box(k, j, (0, 0, -13), (8, 8, 10), HOT, 0.62, 0.40, QI, "B%d" % i)
        lit_box(k, j, (0, 0, -23), (5, 5, 8), HOT, 0.42, 0.30, QI, "C%d" % i)


def e_splinters(k, m):
    """A burr of ice: splinters that stand out to every side."""
    pts = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)] + [(a, b, c) for a in (-0.6, 0.6) for b in (-0.6, 0.6) for c in (-0.6, 0.6)]
    for i, d in enumerate(pts):
        d = np.array(d, float) / np.linalg.norm(d)
        long_ = 34 if i < 6 else 26
        n = Node("", pivot=tuple(d * (8 + long_ / 2)), rot=upon(d), shape=Shape("box", (9 - 2 * (i > 5), long_, 9 - 2 * (i > 5)), painter=gem(ICE, 3 + i, 0.02, 0.3), shading="fullbright"))
        m.add(n)
        k.keep(n, "S%d" % i)
        t = Node("", pivot=tuple(d * (8 + long_)), rot=q_mul(upon(d), CORNER), shape=Shape("box", (6, 6, 6), painter=gem(ICE, 30 + i, 0.24), shading="fullbright"))
        m.add(t)
        k.keep(t, "T%d" % i)
    lit_box(k, m, (0, 0, 0), (17, 17, 17), ICE, 0.95, 0.3, CORNER, "Core")


def e_wall(k, m, ramp=None):
    """A wall of black glass, five pillars of it, light in its cracks."""
    for i, (x, h, w) in enumerate(((-46, 58, 22), (-24, 86, 25), (1, 104, 27), (26, 80, 24), (48, 52, 21))):
        n = Node("", pivot=(x, h / 2.0 - 4, 3 * (i % 2)), rot=q_mul(q_axis("y", 9 * (i % 3 - 1)), q_axis("z", 3 * (2 - i))), shape=Shape("box", (w, h, w - 4), painter=chunk(OBSID, 3 + i, 0.02, 0.05, 0.16, 0.26, HOT, -0.05, cut=2), shading="flat", transparent=True))
        m.add(n)
        k.keep(n, "W%d" % i)
        c = Node("", pivot=(x, h - 4, 3 * (i % 2)), rot=q_mul(q_axis("y", 30 * i), CORNER), shape=Shape("box", (w - 8,) * 3, painter=chunk(OBSID, 13 + i, 0.10, 0.05, 0.16, 0.26, HOT, 0.0), shading="flat"))
        m.add(c)
        k.keep(c, "P%d" % i)


def e_menhirs(k, m):
    """Three standing stones, moss on their heads, a sign alight on each."""
    for i, (x, z, h, tip) in enumerate(((-40, 2, 84, 5), (0, -14, 108, -1), (41, 4, 76, -6))):
        s = k.joint(m, (x, 0, z), q_mul(q_axis("z", tip), q_axis("y", 14 * (1 - i))), name="S%d" % i)
        k.add(s, (0, h * 0.32, 0), (32, int(h * 0.68), 22), stone_mat(0.0, 3 + i, False), p=3.0, name="Low%d" % i)
        k.add(s, (1, h * 0.80, 0), (27, int(h * 0.42), 19), stone_mat(0.05, 7 + i), p=3.0, name="Up%d" % i)
        pic = sign_pic(ints(SUN), i, 1.3)
        n = Node("", pivot=(0, h * 0.55, 12.2), shape=Shape("quad", (pic.shape[1], pic.shape[0], 0), stretch=(1.3, 1.3, 1), painter=lambda face, w, h_, frame=None, pic=pic: pic, shading="fullbright", transparent=True))
        s.add(n)
        k.keep(n, "Sign%d" % i)


def hole_pic(ramp, size=2.4, dense=32, salt=5):
    a = Art(size, size, dense)
    d, ang = a.polar()
    r = size / 2 - 0.12
    edge = r * (1 + 0.05 * np.sin(5 * ang + 1) + 0.03 * np.sin(11 * ang))
    a.lay(d < edge, 0.55 + 0.30 * np.clip((d - 0.86 * edge) / (0.14 * edge), 0, 1), ramp, 8)
    arm = np.sin(3 * ang + 9 * d / r + salt)
    a.lay(d < 0.86 * edge, 0.02 + 0.30 * np.clip(d / edge - 0.35, 0, 1) + 0.16 * (arm > 0.35) * np.clip(d / edge, 0, 1), ramp, 8)
    a.lay(d < 0.30 * edge, 0.0, ramp)
    a.rim(ramp, 0.0, 2)
    return a.image()


def e_pit(k, m):
    """The ground opens: a hole with a lit rim that turns, stones on its edge that tip into it."""
    pic = hole_pic(VOID, 2.6)
    d = k.joint(m, (0, 2, 0), LIE, name="Disc")
    n = Node("", shape=Shape("quad", (pic.shape[1], pic.shape[0], 0), stretch=(2, 2, 1), painter=lambda face, w, h, frame=None: pic, shading="fullbright", transparent=True))
    d.add(n)
    k.keep(n, "Hole")
    for i, (x, z, a) in enumerate(round_(8, 78)):
        n = Node("", pivot=(x, 5, z), rot=q_mul(q_axis("y", -math.degrees(a)), q_axis("z", 16 + 9 * (i % 3))), shape=Shape("box", ((20, 14, 26), (16, 12, 20))[i % 2], painter=chunk(ROCK, 3 + i, 0.02, 0.06, 0.12, 0.18, cut=2), shading="flat", transparent=True))
        m.add(n)
        k.keep(n, "R%d" % i)


def e_dark(k, m):
    """A black round with light bending about it; what comes near is torn to crumbs that go round and in."""
    pic, ring = hole_pic(VOID, 1.7, 32, 2), None
    n = Node("", pivot=(0, 0, 0), shape=Shape("quad", (pic.shape[1], pic.shape[0], 0), stretch=(2, 2, 1), painter=lambda face, w, h, frame=None: pic, shading="fullbright", transparent=True, double_sided=True))
    m.add(n)
    k.keep(n, "Hole")
    for i, (x, y, a) in enumerate(round_(9, 66)):
        s = (13, 9, 11)[i % 3]
        n = Node("", pivot=(x, y, 10 * math.sin(3 * a)), rot=q_mul(q_axis("z", math.degrees(a)), q_axis("x", 40 * i)), shape=Shape("box", (s, s + 3, s), painter=chunk(OBSID, 3 + i, 0.04, 0.05, 0.14, 0.26, VOID, 0.0), shading="flat"))
        m.add(n)
        k.keep(n, "C%d" % i)


def e_floating(k, m):
    """Stones that have forgotten their weight: they hang about in the air, light beneath each."""
    for i, (x, z, a) in enumerate(round_(6, 52, 0.4)):
        s = ((26, 20, 24), (19, 16, 18), (22, 24, 17))[i % 3]
        j = k.joint(m, (x, 16 * math.sin(2.2 * i), z), q_axis("y", 50 * i), name="J%d" % i)
        n = Node("", rot=q_axis("x", 14 * (i % 3 - 1)), shape=Shape("box", s, painter=chunk(ROCK, 5 + i, 0.02, 0.06, 0.13, 0.18, VOID, 0.0, cut=2), shading="flat", transparent=True))
        j.add(n)
        k.keep(n, "R%d" % i)
        lit_box(k, j, (0, -s[1] / 2.0 - 7, 0), (int(s[0] * 0.5), 4, int(s[2] * 0.5)), VOID, 0.72, 0.4, QI, "L%d" % i)


def e_boulders(k, m):
    """A fall of rock that hangs in the air for a breath: broken boulders tumbling round the largest of them, earth between."""
    for i, (x, y, z, w, h, d) in enumerate(((0, 2, 0, 46, 40, 42), (-44, 14, 8, 28, 24, 26), (42, -8, 10, 30, 26, 28), (24, 34, -12, 24, 22, 22), (-26, -28, 16, 26, 20, 24), (-20, 40, 10, 17, 15, 16), (50, 26, -6, 16, 14, 15), (12, -36, -8, 18, 14, 17))):
        j = k.joint(m, (x, y, z), q_axis("y", 47 * i), name="J%d" % i)
        n = Node("", rot=q_mul(q_axis("x", 24 * (i % 3 - 1)), q_axis("z", 19 * i)), shape=Shape("box", (w, h, d), painter=chunk(ROCK if i % 3 else SOIL, 11 + i, 0.02, 0.06, 0.14, 0.20, cut=2 + (w > 40)), shading="flat", transparent=True))
        j.add(n)
        k.keep(n, "R%d" % i)


def e_coil(k, m):
    """A spring of gold wound tight: it draws together and jumps."""
    for i in range(22):
        a = TAU * i / 8.0
        n = Node("", pivot=(26 * math.cos(a), -34 + 3.2 * i, 26 * math.sin(a)), rot=q_mul(q_axis("y", -math.degrees(a) - 90), q_axis("z", 7)), shape=Shape("box", (23, 7, 8), painter=chunk(BRASS, 3 + i % 4, 0.10, 0.03, 0.08, 0.22), shading="flat"))
        m.add(n)
        k.keep(n, "C%d" % i)


def coil_more(f, t):
    b = 1.0 + 0.32 * math.sin(TAU * 3 * t) if t else 1.0
    return {"C%d" % i: {"pos": (0, (-34 + 3.2 * i) * (b - 1), 0)} for i in range(22)}


def e_crossed(k, m):
    """Two great blades laid across one another, their edges alight."""
    for s in (-1, 1):
        j = k.joint(m, (0, 0, s * 3), q_axis("z", s * 42), name="Arm%d" % (s + 1))
        k.add(j, (0, 14, 0), (13, 84, 4), E6.metal("steel", 0.06, 3 + s), p=6.0, name="Blade%d" % (s + 1))
        k.add(j, (0, 60, 0), (9, 9, 3), E6.metal("steel", 0.14, 5 + s), rot=q_axis("z", 45), p=6.0, name="Tip%d" % (s + 1))
        lit_box(k, j, (7.4, 14, 0), (2, 82, 2), HOT, 0.90, 0.2, QI, "Edge%d" % (s + 1))
        k.add(j, (0, -31, 0), (32, 7, 8), E6.metal("gold", 0.04, 4 + s), p=4.0, name="Guard%d" % (s + 1))
        k.add(j, (0, -44, 0), (7, 20, 7), E6.leather(0.04, 5), p=4.0, name="Hilt%d" % (s + 1))
        k.add(j, (0, -56, 0), (10, 8, 10), E6.metal("gold", 0.08, 6 + s), p=3.0, name="Knob%d" % (s + 1))


def e_five(k, m):
    """Five stones of five lights that go round: fire, ice, storm, earth, light."""
    for i, (x, z, a) in enumerate(round_(5, 44)):
        ramp = (HOT, ICE, tones(*D.STORM), tones("#1c2410", "#3e5a1c", "#6a9a2c", "#a8d04a", "#dcf08a", "#f8ffd0", "#ffffff"), SUN)[i]
        for q, s in ((0, (15, 24, 15)), (1, (11, 11, 11)), (2, (11, 11, 11))):
            n = Node("", pivot=(x, 6 * math.sin(2.5 * i) + (0, 12, -12)[q], z), rot=q_axis("y", 45) if q == 0 else CORNER, shape=Shape("box", s, painter=gem(ramp, 3 + i + q, -0.10, 0.2), shading="fullbright"))
            m.add(n)
            k.keep(n, "G%d_%d" % (i, q))


def e_skull(k, m):
    """A skull with cold light in its eyes; its jaw drops."""
    iv = lambda b, s: ivory(0.04 + b, s)
    k.add(m, (0, 12, 0), (46, 38, 44), iv(0.0, 3), p=3.0, name="Cap")
    k.add(m, (0, 16, 0), (38, 40, 50), iv(0.03, 4), p=3.0, name="CapB")
    k.add(m, (0, -11, 9), (34, 15, 26), iv(-0.03, 5), p=3.0, name="Cheek")
    for s in (-1, 1):
        k.add(m, (s * 11, 8, 23), (13, 13, 6), E6.mat("obs", 1.4, -0.30), p=4.0, name="Socket%d" % (s + 1))
        lit_box(k, m, (s * 11, 8, 26), (7, 7, 3), VOID, 0.86, 0.3, QI, "Eye%d" % (s + 1))
    k.add(m, (0, -4, 25), (6, 8, 4), E6.mat("obs", 1.4, -0.30), rot=q_axis("z", 45), p=4.0, name="Nose")
    j = k.joint(m, (0, -14, -4), name="Jaw")
    k.add(j, (0, -10, 14), (30, 9, 26), iv(-0.05, 6), p=3.0, name="JawA")
    for i in range(5):
        k.add(m if i % 2 else j, ((-12 + 6 * i), -21 if i % 2 else -4, 23 if i % 2 else 26), (5, 6, 4), iv(0.12, 7 + i), p=4.0, name="Tooth%d" % i)


def skull_more(f, t):
    return {"Jaw": {"rot": q_axis("x", 13 * max(0.0, math.sin(TAU * 2 * t)) + (16 * (1 - ease(6, 16, f)) if not t else 0))}}


def e_scales(k, m):
    """Golden scales that come to rest level: as much in one hand as in the other."""
    g = lambda b, s: E6.metal("gold", 0.04 + b, s)
    k.add(m, (0, -4, 0), (6, 76, 6), g(0, 3), p=5.0, name="Post")
    k.add(m, (0, -42, 0), (34, 7, 22), g(-0.05, 4), p=4.0, name="Foot")
    b = k.joint(m, (0, 32, 0), name="Beam")
    k.add(b, (0, 0, 0), (92, 6, 6), g(0.05, 5), p=5.0, name="Bar")
    lit_box(k, b, (0, 8, 0), (11, 11, 11), SUN, 0.92, 0.4, CORNER, "Light")
    for s in (-1, 1):
        p = k.joint(b, (s * 42, -2, 0), name="Pan%d" % (s + 1))
        for q in (-1, 1):
            k.add(p, (q * 8, -15, 0), (2, 32, 2), g(0.08, 6), rot=q_axis("z", q * 28), p=5.0, name="Cord%d_%d" % (s + 1, q + 1))
        k.add(p, (0, -32, 0), (36, 5, 26), g(0.02, 7 + s), p=4.0, name="Dish%d" % (s + 1))
        lit_box(k, p, (0, -25, 0), (13, 10, 13), (tones(*D.MINT), SUN)[s > 0], 0.86, 0.36, q_axis("y", 30), "Weight%d" % (s + 1))


def scales_more(f, t):
    a = 16 * math.exp(-f / 14.0) * math.cos(0.5 * f) if not t else 5 * math.sin(TAU * t)
    return {"Beam": {"rot": q_axis("z", a)}, "Pan0": {"rot": q_axis("z", -a)}, "Pan2": {"rot": q_axis("z", -a)}}


def e_glass(k, m):
    """An hourglass whose sand has stopped in the air."""
    for s in (-1, 1):
        k.add(m, (0, s * 42, 0), (46, 9, 46), E6.wood("oak", 0.04, 3 + s), p=4.0, name="Lid%d" % (s + 1))
        k.lit(m, (0, s * 21, 0), (34, 30, 34), E6.glows(hexes(tones("#1c3a5a", "#3a6a92", "#6aa6c8", "#a4d4e8", "#d4f0f8", "#f4fdff", "#ffffff")), lambda p: 0.62 - 0.004 * p[..., 0] + 0.24 * ((np.abs(p[..., 0] + 9) < 2) & (np.abs(p[..., 1]) < 9)) - 0.34 * ((np.abs(p[..., 0]) < 14.8) & (np.abs(p[..., 1]) < 12.8))), name="Glass%d" % (s + 1))
        lit_box(k, m, (0, s * 21 - 4, 0), (28, 17, 35), SUN, 0.74, 0.30, QI, "Sand%d" % (s + 1))
        for q in (-1, 1):
            k.add(m, (q * 20, 0, s * 20), (5, 82, 5), E6.metal("gold", 0.02, 5), p=5.0, name="Rod%d_%d" % (s + 1, q + 1))
    lit_box(k, m, (0, 0, 0), (13, 16, 13), SUN, 0.90, 0.3, QI, "Neck")


def e_bloom(k, m, ramp=PEARL, heart=SUN):
    """A great white flower that opens."""
    for ring, (n, r, w, h, tip) in enumerate(((5, 11, 21, 30, 24), (7, 19, 24, 36, 62))):
        for i in range(n):
            j = k.joint(m, (0, -4, 0), q_axis("y", 360.0 * i / n + 24 * ring), name="P%d_%d" % (ring, i))
            x = Node("", pivot=(0, h * 0.42 * math.cos(math.radians(tip)), r + h * 0.42 * math.sin(math.radians(tip))), rot=q_axis("x", tip), shape=Shape("box", (w, h, 4), painter=chunk(ramp, 5 + i % 3, 0.02 - 0.08 * ring, 0.02, 0.07, 0.18, cut=4), shading="flat", transparent=True))
            j.add(x)
            k.keep(x, "Petal%d_%d" % (ring, i))
    lit_box(k, m, (0, 7, 0), (19, 15, 19), heart, 0.90, 0.40, q_axis("y", 45), "Heart")


def bloom_more(f, t):
    q = 1 - ease(4, 18, f) if not t else 0.0
    return {"P%d_%d" % (ring, i): {"rot": q_axis("x", (-20 if ring == 0 else -48) * q + 3 * math.sin(TAU * t + ring))} for ring, n in ((0, 5), (1, 7)) for i in range(n)}


def e_links(k, m):
    """Two rings of light, one through the other."""
    for s in (0, 1):
        j = k.joint(m, ((-17, 17)[s], 0, 0), q_mul(q_axis("x", 90), q_axis("z", (0, 90)[s])) if s else q_axis("x", 90), name="Ring%d" % s)
        for i in range(12):
            a = 30.0 * i
            n = Node("", pivot=(28 * math.sin(math.radians(a)), 0, 28 * math.cos(math.radians(a))), rot=q_axis("y", a), shape=Shape("box", (17, 9, 9), painter=ember((SUN, tones(*D.MINT))[s], i % 3, 0.60, 0.40), shading="fullbright"))
            j.add(n)
            k.keep(n, "L%d_%d" % (s, i))


def e_heart(k, m, ramp=None):
    """A heart, in blocks; it beats."""
    r = tones("#3a0618", "#7e1234", "#c8284c", "#f45a6c", "#ff9a98", "#ffd8cc", "#ffffff") if ramp is None else ramp
    rows = ((22, (-18, 18), 24), (10, (0,), 72), (-2, (0,), 62), (-13, (0,), 46), (-23, (0,), 28), (-32, (0,), 13))
    for i, (y, xs, w) in enumerate(rows):
        for q, x in enumerate(xs):
            n = Node("", pivot=(x, y, 0), shape=Shape("box", (w, 13, 24 - 3 * (i in (0, 4)) - 7 * (i == 5)), painter=ember(r, 3 + i + q, 0.52 + 0.03 * (3 - i), 0.24), shading="fullbright"))
            m.add(n)
            k.keep(n, "H%d_%d" % (i, q))
    lit_box(k, m, (-17, 20, 11), (9, 9, 5), PEARL, 0.95, 0.2, QI, "Shine")


def heart_more(f, t):
    b = 1 + 0.12 * max(0.0, math.sin(TAU * 3 * t)) ** 2 if t else 1.0
    return {n: {"big": b} for n in ("H0_0", "H0_1", "H1_0", "H2_0", "H3_0", "H4_0", "H5_0")} if t else {}


def e_bricks(k, m):
    """A wall of hewn stone comes up, course upon course."""
    for y in range(4):
        for x in range(4 if y % 2 else 5):
            n = Node("", pivot=(-62 + 31 * x + (15 if y % 2 else 0), 10 + 20 * y, 1.5 * ((x + y) % 2)), shape=Shape("box", (30, 19, 20), painter=chunk(ROCK, 3 + (x * 3 + y) % 7, 0.04 * ((x + y) % 3) - 0.02, 0.05, 0.07, 0.20, cut=1), shading="flat", transparent=True))
            m.add(n)
            k.keep(n, "B%d_%d" % (y, x))


def e_tower(k, m):
    """A tower with battlements, a light in its window, the band's blue at its top."""
    for i, (y, w, h) in enumerate(((22, 60, 46), (62, 52, 40), (97, 48, 32))):
        k.add(m, (0, y, 0), (w, h, w - 3), stone_mat(0.02 * i, 3 + i, i == 0), p=3.0, name="T%d" % i)
    k.add(m, (0, 116, 0), (60, 9, 58), stone_mat(0.06, 8, False), p=3.0, name="Shelf")
    for i, (x, z, _a) in enumerate(round_(6, 24)):
        k.add(m, (x, 127, z), (14, 15, 12), stone_mat(0.04, 9 + i), p=3.0, name="M%d" % i)
    lit_box(k, m, (0, 66, 26), (13, 21, 4), SUN, 0.92, 0.34, QI, "Window")
    k.add(m, (0, 18, 30), (24, 34, 6), E6.wood("oak", 0.0, 5), p=4.0, name="Door")
    k.add(m, (0, 156, 0), (4, 48, 4), E6.wood("oak", 0.06, 6), p=5.0, name="Pole")
    n = Node("", pivot=(16, 170, 0), shape=Shape("box", (30, 18, 2), painter=chunk(BLUE, 5, 0.0, 0.03, 0.10, 0.16), shading="flat"))
    m.add(n)
    k.keep(n, "Flag")


def tower_more(f, t):
    return {"Flag": {"rot": q_axis("y", 14 * math.sin(TAU * 2 * t)), "pos": (0, 0, 4 * math.sin(TAU * 2 * t + 0.6))}}


def e_moon(k, m):
    """The moon in its last quarter, and stars about it."""
    pale = tones("#20264e", "#4a5490", "#8a96cc", "#c4cef0", "#eaf0ff", "#ffffff", "#ffffff")
    for i in range(9):
        a = math.radians(-112 + 28 * i)
        w = 15 - abs(i - 4) * 2.4
        n = Node("", pivot=(-34 * math.cos(a) + 8, 34 * math.sin(a), 0), rot=q_axis("z", -math.degrees(a)), shape=Shape("box", (int(w) + 3, 19, 11 - abs(i - 4)), painter=ember(pale, i % 3, 0.60, 0.34), shading="fullbright"))
        m.add(n)
        k.keep(n, "M%d" % i)
    for i, (x, y, s) in enumerate(((26, 24, 13), (36, -10, 9), (14, -2, 10), (44, 34, 7), (20, -30, 8))):
        lit_box(k, m, (x, y, 0), (s, s, 5), pale, 0.72, 0.3, q_axis("z", 45), "S%d" % i)


def e_arrows(k, m):
    """An arrow that chases another round and round."""
    for s in (0, 1):
        a = k.joint(m, ((38, -38)[s], (6, -6)[s], 0), q_mul(q_axis("y", (0, 180)[s]), q_axis("x", (8, 8)[s])), name="A%d" % s)
        k.add(a, (0, 0, 0), (5, 5, 62), E6.wood("oak", 0.10, 3 + s), p=6.0, name="Shaft%d" % s)
        lit_box(k, a, (0, 0, 36), (11, 11, 11), SUN, 0.90, 0.4, CORNER, "Head%d" % s)
        for q in (0, 1):
            k.add(a, (0, 0, -27), (18, 2, 17) if q else (2, 18, 17), E6.cloth("leaf" if s else "white", 0.10, 5), p=6.0, name="Vane%d_%d" % (s, q))
        for q in range(3):
            lit_box(k, a, (0, 0, -44 - 12 * q), (6 - q, 6 - q, 9), SUN, 0.70 - 0.1 * q, 0.3, QI, "Tail%d_%d" % (s, q))


def e_ice(k, m):
    """Black ice spreads over the ground, clear and dark, a star of cracks in it, rime at its rim."""
    a = Art(3.4, 3.4, 32)
    d, ang = a.polar()
    edge = 1.55 * (1 + 0.10 * np.sin(5 * ang + 0.6) + 0.06 * np.sin(9 * ang + 2) + 0.03 * np.sin(17 * ang))
    ramp = tones("#070d24", "#10204a", "#1e4488", "#3c86c8", "#86c8f0", "#d4f2ff", "#ffffff")
    a.lay(d < edge, 0.10 + 0.16 * noise(a.px, a.py, 9.0, 3) + 0.10 * np.clip(0.4 - np.abs(a.X + a.Y - 0.5), 0, 1), ramp, 9)
    a.lay((d < edge) & (d > edge - 0.10), 0.84, ramp)
    a.lay((d < edge - 0.10) & (d > edge - 0.17), 0.52, ramp)
    for i in range(7):
        b = TAU * i / 7 + 0.3
        a.line(zigzag(0, 0, 1.25 * math.cos(b), 1.25 * math.sin(b), 5, 0.10, i), 0.030, 0.012, 0.72, ramp)
    a.rim(ramp, 0.0, 1)
    pic = a.image()
    n = Node("", pivot=(0, 1.6, 0), rot=LIE, shape=Shape("quad", (pic.shape[1], pic.shape[0], 0), stretch=(2, 2, 1), painter=lambda face, w, h, frame=None: pic, shading="fullbright", transparent=True))
    m.add(n)
    k.keep(n, "Sheet")
    for i, (x, z, _a) in enumerate(round_(7, 74, 0.5)):
        h = (22, 14, 30)[i % 3]
        n = Node("", pivot=(x, h / 2.0 - 3, z), rot=q_mul(q_axis("y", 40 * i), q_axis("x", 10)), shape=Shape("box", (9, h, 9), painter=gem(ICE, 3 + i, 0.0, 0.3), shading="fullbright"))
        m.add(n)
        k.keep(n, "I%d" % i)


def e_wolf(k, m):
    """The head of a wolf made of cooling lava: black crust, fire in its cracks, its mouth and its eyes."""
    crust = lambda b, s: chunk(tones("#0c0709", "#201114", "#3a2022", "#5e3630", "#8a5844", "#b98668", "#e8c0a0"), s, b, 0.05, 0.12, 0.16, HOT, 0.0, cut=1)

    def put(at, size, b, seed, rot=QI, of=None, name=None, glow=False):
        n = Node("", pivot=at, rot=rot, shape=Shape("box", size, painter=crust(b, seed), shading="flat", transparent=True))
        (of or m).add(n)
        return k.keep(n, name)
    put((0, 0, -6), (46, 40, 38), 0.02, 3, name="Skull")
    put((0, -4, -26), (56, 48, 22), -0.02, 4, name="Mane")
    put((0, -5, 24), (24, 18, 32), 0.05, 5, name="Snout")
    put((0, 3, 40), (10, 8, 6), -0.10, 6, name="Nose")
    j = k.joint(m, (0, -13, 8), name="Jaw")
    put((0, -5, 14), (20, 8, 28), 0.0, 7, of=j, name="JawA")
    lit_box(k, m, (0, -13, 20), (17, 5, 26), HOT, 0.88, 0.3, QI, "Mouth")
    for s in (-1, 1):
        put((s * 16, 26, -8), (13, 24, 8), 0.06, 8 + s, q_mul(q_axis("z", -s * 12), q_axis("x", -10)), name="Ear%d" % (s + 1))
        lit_box(k, m, (s * 13, 7, 13.6), (11, 6, 3), SUN, 0.95, 0.2, q_axis("z", s * 14), "Eye%d" % (s + 1))
        for q in range(2):
            n = Node("", pivot=(s * 8, -16, 26 + 9 * q), shape=Shape("box", (4, 9, 4), painter=chunk(IVORY, 5, 0.1), shading="flat"))
            m.add(n)
            k.keep(n, "Fang%d_%d" % (s + 1, q))
    for i in range(4):
        pics = H.tongue(20, 34, 3 + i, 1.0, 0.1 * (i - 1.5))
        n = Node("", pivot=(-18 + 12 * i, 20 - 3 * abs(i - 1.5), -30), rot=q_axis("x", -24), shape=Shape("quad", (20, 34, 0), offset=(0, 15, 0), shading="fullbright", frames=H.FRAMES, double_sided=True, transparent=True, painter=lambda face, w, h, frame=0, pics=pics: pics[frame or 0]))
        m.add(n)
        k.keep(n, "Flame%d" % i)


def wolf_more(f, t):
    d = {"Jaw": {"rot": q_axis("x", (26 * (1 - ease(12, 22, f)) + 4) if not t else 4 + 16 * max(0.0, math.sin(TAU * 2 * t)))}}
    d.update({"Flame%d" % i: {"uv": (H.FRAMES // 2 - ((f // 5) + i) % H.FRAMES) * 34} for i in range(4)})
    return d


EMBLEMS = {w: Emblem(w, b, how, more=more) for w, b, how, more in (
    ("Is_Embers", e_embers, "turns", None), ("Is_Splinters", e_splinters, "turns", None), ("Is_Obsidian", e_wall, "rises", None), ("Is_Menhirs", e_menhirs, "rises", None), ("Is_Pit", e_pit, "grows", None), ("Is_Dark", e_dark, "swings", None),
    ("Is_Floating", e_floating, "turns", None), ("Is_Boulders", e_boulders, "turns", None), ("Is_Coil", e_coil, "turns", coil_more), ("Is_Crossed", e_crossed, "swings", None), ("Is_Five", e_five, "turns", None), ("Is_Skull", e_skull, "swings", skull_more), ("Is_Scales", e_scales, "swings", scales_more),
    ("Is_Hourglass", e_glass, "swings", None), ("Is_Bloom", e_bloom, "turns", bloom_more), ("Is_Links", e_links, "turns", None), ("Is_Heart", e_heart, "swings", heart_more), ("Is_Bricks", e_bricks, "rises", None), ("Is_Tower", e_tower, "rises", tower_more),
    ("Is_Moon", e_moon, "swings", None), ("Is_Arrows", e_arrows, "turns", None), ("Is_Black_Ice", e_ice, "grows", None), ("Is_Wolf", e_wolf, "swings", wolf_more))}


# ------------------------------------------------------------------------------------------------ how the bosses come on
FUR = tones("#1a1020", "#3a2430", "#6a4236", "#9c6a42", "#cc9a5e", "#ecc98c", "#ffffff")
CLOTH = tones("#3a0a1c", "#74142a", "#b0243a", "#dc4a48", "#f58a6a", "#ffd0a4", "#ffffff")


def dusted(r, places, t0, seed, ramp=SMOKE, size=0.62, big=(0.8, 1.2), speed=2.0, up=0.6, life=(36, 52), name="Dust", hot=None):
    """Puffs of dust that swell where something has broken: places (x, y, z), each rolls away from the middle."""
    books = [smoke(ramp, seed + 5 * k, size, 4 + k, hot) for k in range(2)]
    for i, p in enumerate(places):
        t = t0[i % len(t0)] if isinstance(t0, (list, tuple)) else t0
        d = math.hypot(p[0], p[2]) or 1.0
        v = speed * rnd(i, seed + 1, 0.7, 1.3)
        l = int(rnd(i, seed + 2, *life))
        r.sprite("%s%d" % (name, i + 1), books[i % 2], drifts(p, (v * p[0] / d, up, v * p[2] / d), seed + 3 + i, t, l, rnd(i, seed + 4, *big), 0.10, 0.12), stage(t, l, (0.10, 0.40, 0.58, 0.74, 0.88)),
                 like="%s%d" % (name, i % 2 + 1) if i > 1 else None)


def shaken(f, beats, far=3.0, dies=8.0):
    """How far something trembles after each of these beats (a frame, how hard)."""
    return sum(k * far * math.exp(-(f - t) / dies) * math.sin(2.1 * (f - t)) for t, k in beats if f >= t)


def timber(seed=1, up=0.0, ropes=()):
    """A log of a wall: bark in long furrows, dark where it meets the next one, two or three knots; ropes: rows where a rope goes round it."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        t = {"top": 0.60, "front": 0.42, "left": 0.46, "right": 0.24, "back": 0.24, "bottom": 0.12}[side] + up
        s = seed * 3 + hash_of(side)
        n = noise(j * 1.0, i * 0.22, 2.2, s)
        t = t + 0.24 * (n - 0.5) - 0.15 * (np.sin(1.15 * j + 0.9 * np.sin(0.13 * i + s)) > 0.62)
        t = t - 0.20 * ((j < 2) | (j >= w - 2)) + 0.12 * ((j == 3) | (j == 4))
        for k in range(2):
            y, x = rnd(s, 20 + k, 0.15, 0.85) * h, rnd(s, 22 + k, 0.3, 0.7) * w
            d = np.hypot((j - x) / 3.0, (i - y) / 4.6)
            t = np.where(d < 1.0, 0.16 + 0.16 * (d < 0.45), np.where(d < 1.5, t + 0.12, t))
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(WOOD, np.clip(t, 0.02, 0.9), 12))
        for y in ropes:
            m = np.abs(i - y) < 5
            tw = 0.62 + 0.22 * np.sin((j + 1.4 * i) * 1.25) - 0.08 * np.abs(i - y)
            img[m, :3] = np.round(shade(SAND, np.clip(tw, 0.1, 0.95), 9))[m]
            img[(np.abs(i - y) == 5), :3] = np.round(shade(WOOD, np.array(0.04)))
        img[..., 3] = 255
        return img
    return paint


def wall_breaks(name="Wall_Breaks", breaks=86, seed=2001):
    """A wall of sharpened logs, roped together, stands before him. His steps shake it, and then he walks through it: the logs fly in two, the stumps stay and lean."""
    r = Rig(name, 204, ground=True, seed=seed)
    n, wide = 7, 27
    beats = ((12, 0.5), (48, 1.0), (70, 1.5))
    ends = 188
    for i in range(n):
        x = (i - (n - 1) / 2) * wide
        up_, lean_, off = rnd(i, seed, -12, 12), rnd(i, seed + 1, -3.5, 3.5), rnd(i, seed + 2, -4, 4)
        side = 1 if x > 0 or (x == 0 and i % 2) else -1
        mid = 1 - abs(x) / (n * wide / 2)

        def stands(f, i=i, lean_=lean_):
            return q_mul(q_axis("z", lean_ + shaken(f, beats, 2.2)), q_axis("x", shaken(f - i % 2, beats, 2.8) - 5 * ease(74, breaks, f)))

        def low(f, i=i, x=x, off=off, mid=mid):
            if f >= ends:
                return None
            q = stands(f)
            if f >= breaks:
                g = out(min(1.0, (f - breaks) / 7.0), 2)
                q = q_mul(q_axis("x", (18 + 34 * mid) * g), q_axis("z", lean_ - 9 * g * (1 if i % 2 else -1)))
            y = -10.0 - 46 * ease(ends - 26, ends, f)
            return np.array((x, y, off)) + np.array(q_rot_(q, (0, 26, 0))), q, 1.0

        t0_at = np.array((x, 52 + 46 + up_, off))
        fly = thrown(t0_at, (side * rnd(i, seed + 3, 2.2, 5.0) * (1.25 - 0.4 * mid), rnd(i, seed + 4, 3.8, 6.6), rnd(i, seed + 5, 0.6, 2.4)), seed + 9 + i, breaks, 62, spin=(4, 9), grow=None, shrink=14, half=12.0, turn0=QI)

        def high(f, x=x, off=off, up_=up_, fly=fly):
            if f >= breaks:
                return fly(f)
            q = stands(f)
            return np.array((x, -10.0, off)) + np.array(q_rot_(q, (0, 62 + 46 + up_, 0))), q, 1.0

        def tip(f, k, high=high):
            got = high(f)
            return None if got is None else (got[0] + np.array(q_rot_(got[1], (0, k, 0))) * got[2], got[1], got[2])
        r.block("Stump%d" % (i + 1), (24, 72, 22), timber(seed + i % 2, 0.02), low, like="Stump%d" % (i % 2 + 1) if i > 1 else None)
        r.block("Log%d" % (i + 1), (24, 92, 22), timber(seed + 3 + i % 2, 0.06, (22,)), high, like="Log%d" % (i % 2 + 1) if i > 1 else None)
        r.block("Tip%d" % (i + 1), (17, 18, 16), chunk(WOOD, seed + 5, 0.16), lambda f, tip=tip: tip(f, 54), like="Tip1" if i else None)
        r.block("Point%d" % (i + 1), (9, 14, 8), chunk(WOOD, seed + 6, 0.24), lambda f, tip=tip: tip(f, 69), like="Point1" if i else None)
    for k, y in enumerate((64, 112)):                                           # what holds them together
        for s in (-1, 1):
            fly = thrown((s * 47, y, 15), (s * rnd(k, seed + 20, 3.0, 4.4), 4.5 - k, 2.2), seed + 21 + k + 2 * s, breaks, 54, spin=(5, 10), grow=None, shrink=12, half=5.0, turn0=q_axis("z", s * 4))
            r.block("Beam%d" % (2 * k + (s > 0) + 1), (94, 11, 9), chunk(WOOD, seed + 23, -0.08), lambda f, fly=fly, s=s, y=y: fly(f) if f >= breaks else (np.array((s * 47 + shaken(f, beats, 1.2), y + shaken(f - 1, beats, 1.0), 15)), q_axis("z", s * 4), 1.0),
                    like="Beam1" if k or s > 0 else None)
    for i in range(12):                                                         # splinters
        side = 1 if i % 2 else -1
        r.block("Splinter%d" % (i + 1), ((5, 24, 5), (6, 16, 4), (4, 30, 4))[i % 3], chunk(WOOD, seed + 30 + i % 3, 0.12), thrown((rnd(i, seed + 31, -60, 60), rnd(i, seed + 32, 40, 120), 8), (side * rnd(i, seed + 33, 1.8, 7.0), rnd(i, seed + 34, 1.6, 6.4), rnd(i, seed + 35, 1.0, 4.2)), seed + 36 + i, breaks, 48, spin=(8, 20)),
                like="Splinter%d" % (i % 3 + 1) if i > 2 else None)
    dusted(r, [((i - 3.5) * 24, 16 + 26 * (i % 3), 14) for i in range(8)], [breaks, breaks + 2, breaks + 1], seed + 50, SMOKE, 0.66, (0.9, 1.5), 2.6)
    return r


def q_rot_(q, v):
    return S6.q_rot(q, v)


def plates_come(name="Plates_Come", lands=92, seed=2101):
    """Iron plates lie about it in the grass. One after another they lift, hang and turn, their edges going red; then they fly to it from all sides and ring home on its chest, its shoulders, its arms, and a furnace opens in the last of them."""
    r = Rig(name, 168, ground=True, seed=seed)
    kinds = ((40, 30, 7), (28, 40, 7), (26, 24, 8), (46, 20, 7))
    on = [(0, 118, 40), (-34, 142, 30), (34, 142, 30), (-54, 104, 22), (54, 104, 22), (-20, 86, 40), (20, 86, 40), (0, 152, 32), (-46, 66, 26), (46, 66, 26), (-14, 52, 34), (14, 52, 34)]
    hits = []
    for i, at in enumerate(on):
        ang = TAU * (i * 5 % 12) / 12 + 0.26 + rnd(i, seed, -0.16, 0.16)
        R, up_, t0 = rnd(i, seed + 1, 104, 150), rnd(i, seed + 2, 60, 128), 2 + 4 * i
        go, hit = 48 + 3 * i, 58 + 3 * i
        hits.append((hit, at))
        a0 = np.array((R * math.cos(ang), 6.0, R * math.sin(ang) * 0.8))
        if math.sin(ang) > 0.35:                                                 # none hangs before the lens
            up_ *= 0.45

        def way(f, i=i, a0=a0, at=np.array(at, float), up_=up_, t0=t0, go=go, hit=hit, ang=ang):
            if f > hit + 34:
                return None
            lie = q_mul(q_axis("y", 47.0 * i), q_axis("x", 84))
            rise = out(np.clip((f - t0) / 26.0, 0, 1), 2.2)
            hang = a0 + np.array((0, up_ * rise + 3.5 * math.sin(0.16 * f + i) * rise, 0))
            hang[0] += 1.4 * shaken(f, ((t0, 1.0),), 2.0)
            q0 = B.q_slerp(lie, q_mul(q_axis("y", 47.0 * i + 5.0 * max(0, f - t0)), q_axis("x", 26)), rise)
            if f < go:
                return hang, q0, 1.0
            p = np.clip((f - go) / float(hit - go), 0, 1) ** 2.1
            q1 = q_axis("y", math.degrees(math.atan2(at[0], 60)))
            q = B.q_slerp(q0, q1, p)
            if f < hit:
                return hang + (at - hang) * p + np.array((0, 0, 26 * math.sin(math.pi * p))), q, 1.0
            g = f - hit
            return at + np.array((0, 0, 2.5 * math.exp(-g / 4.0) * math.cos(1.6 * g))), q1, max(0.03, 1 - ease(22, 34, g))
        r.block("Plate%d" % (i + 1), kinds[i % 4], chunk(IRON, seed + i % 4, 0.05, 0.05, 0.10, 0.24, HOT, -0.06), way, like="Plate%d" % (i % 4 + 1) if i > 3 else None)
    star = []
    for t in range(4):
        a = Art(1.2, 1.2, 40)
        q = t / 3.0
        a.cut_star(0, 0, 4 + 2 * (t > 0), 0.20 + 0.36 * out(q, 1.5), 0.10 * (1 - 0.7 * q), HOT, 0.98 - 0.25 * q, 1.0 - 0.6 * q, 0.4 + 0.2 * t, 1.6, 0.3, 5)
        star.append(a)
    for i, (hit, at) in enumerate(hits):
        r.sprite("Ring%d" % (i + 1), star, lambda f, hit=hit, at=at: None if f < hit or f >= hit + 9 else (np.array(at) + np.array((0, 0, 9)), 31.0 * hit, 1.0 + 0.3 * (at[1] > 100)), lambda f, hit=hit: min(3, (f - hit) // 2), like="Ring1" if i else None, glow=True, dense=40)
    pics, times = [], [lands, lands + 2, lands + 4, lands + 7, lands + 11, lands + 16, lands + 22]
    for t in times:                                                             # the furnace in it opens
        g = (t - lands) / 27.0
        a = Art(3.6, 3.2, 32)
        n = 14
        for k in range(n):
            b = TAU * k / n + 0.2 * g + rnd(k, seed + 7, -0.1, 0.1)
            far = (0.55 + 1.05 * out(g, 1.6)) * rnd(k, seed + 8, 0.55, 1.05)
            a.under(a.stroke(0.30 * math.cos(b), 0.30 * math.sin(b), far * math.cos(b), far * math.sin(b), 0.115 * (1 - g) + 0.012, 0.006), 0.86 - 0.34 * g, HOT)
        a.lay(a.disc(0, 0, 0.40 * (1 - 0.85 * g)), 0.98 - 0.2 * g, HOT)
        a.rim(HOT, 0.02, 1)
        pics.append(a)
    r.draw(pics, times, lands + 28, name="Furnace", at=(0, 0.45), dense=32, tilt=8)
    r.breaks = lands + 48
    for i in range(10):
        b = spread(10, i, seed + 9)
        r.block("Coal%d" % (i + 1), ((8, 8, 8), (6, 6, 6))[i % 2], ember(HOT, i % 2, 0.86, 0.36), thrown((14 * math.cos(b), 112, 40), (3.4 * math.cos(b), rnd(i, seed + 10, 1.0, 4.8), 1.4 + 1.8 * abs(math.sin(b))), seed + 11 + i, lands + i % 4, 44), like="Coal%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    W.rolling(r, 8, SMOKE, seed + 30, lands, None, reach=(4.6, 6.0), big=(0.6, 0.9))
    return r


def feast_breaks(name="Feast_Breaks", breaks=126, seed=2201, beats=((21, 0.7), (81, 1.2)), frames=204, ends=190, back=0.0, heave=1.0, front=0.0):
    """His table stands laid before him, as long as he is broad: a red cloth, a roast, pies, cups, candles that burn. He brings both fists down on it: it breaks in the middle, and the feast flies.
    (falls6.table_falls stands it behind him, back, for him to fall on: it is thrown higher then, heave, and forward, front.)"""
    r = Rig(name, frames, ground=True, seed=seed)
    top, half = 58, 62
    there = np.array((0.0, 0.0, back))

    def board(f, s):
        """Where one half of it is: its middle, and how it lies."""
        jig = shaken(f, beats, 1.6, 6.0)
        if f < breaks:
            return there + np.array((s * half / 2, top + abs(jig), 0.0)), q_axis("z", 0.6 * jig)
        g = f - breaks
        tilt = 38 * out(min(1.0, g / 9.0), 2) - 5 * math.exp(-max(0, g - 9) / 5.0) * math.sin(0.9 * max(0, g - 9))
        y = top - 27 * out(min(1.0, g / 9.0), 1.6) - 60 * ease(ends - 22 - breaks, ends - breaks, g)
        return there + np.array((s * (half / 2 + 5 * min(1.0, g / 9.0)), y, 0.0)), q_axis("z", s * tilt)

    def cloth(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        t = {"top": 0.60, "front": 0.50, "left": 0.52, "right": 0.34, "back": 0.32, "bottom": 0.16}[side] + 0.05 * (noise(j, i, 5.0, seed) - 0.5) * 2
        if side == "front":
            t = t - 0.16 * (np.sin(j * 0.62 + 0.4 * np.sin(i * 0.3)) > 0.45) - 0.12 * (i / h)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(CLOTH, t, 9))
        hem = (i >= h - 5) & (i < h - 2) if side == "front" else (j % 24 < 2) & (i % 16 < 8) if side == "top" else np.zeros((h, w), bool)
        img[hem, :3] = np.round(shade(BRASS, np.full((h, w), 0.64), 9))[hem]
        img[..., 3] = 255
        if side == "front":                                                     # scalloped below
            img[(i > h - 2 - 2.5 * (np.cos(j * TAU / 12.0) > 0.2)), 3] = 0
            img[i < h - 8, 3] = 255
        return img
    for k, s in enumerate((-1, 1)):
        r.block("Board%d" % (k + 1), (half, 8, 46), chunk(WOOD, seed + 1, -0.02), lambda f, s=s: None if f >= ends else (*board(f, s), 1.0), like="Board1" if k else None)
        r.block("Cloth%d" % (k + 1), (half + 1, 26, 49), cloth, lambda f, s=s: None if f >= ends else (board(f, s)[0] + np.array(q_rot_(board(f, s)[1], (0, -7, 0))), board(f, s)[1], 1.0), like="Cloth1" if k else None)
        for m, z in enumerate((-15, 15)):
            fly = thrown((s * 46, 26, z + back), (s * 2.6, 2.4, 0.4 * (1 if z > 0 else -1)), seed + 3 + 2 * k + m, breaks + 1, 50, grow=None, spin=(4, 9), turn0=QI)
            r.block("Leg%d" % (2 * k + m + 1), (10, 52, 10), chunk(WOOD, seed + 2, -0.14), lambda f, s=s, z=z, fly=fly: fly(f) if f > breaks else (np.array((s * 48, 26 + 0.5 * abs(shaken(f, beats, 1.4)), z + back)), QI, 1.0), like="Leg1" if k or m else None)

    def plate_(edge, mid):
        def paint(side, w, h, frame=None):
            img = chunk(edge, seed + 4, 0.04)(side, w, h)
            if side == "top":
                i, j = np.mgrid[0:h, 0:w]
                d = np.hypot((j + 0.5) / w - 0.5, (i + 0.5) / h - 0.5)
                img[d < 0.36, :3] = np.round(shade(mid, 0.62 - 0.5 * d, 9))[d < 0.36]
                img[d > 0.52, 3] = 0
            return img
        return paint
    ROAST = tones("#2a0e12", "#5c2214", "#963c16", "#cc6a24", "#f2a044", "#ffd488", "#ffffff")
    PIE = tones("#3a1a14", "#74401c", "#b4742a", "#e2a848", "#fbd684", "#fff0c4", "#ffffff")
    lies = [("Roast", (34, 22, 24), chunk(ROAST, seed + 5, 0.04, 0.10, 0.08, 0.14, cut=2), (-4, 11, 0), 3.2), ("Shank", (7, 7, 20), chunk(BONE, seed + 6, 0.05), (18, 14, 8), 4.2), ("Pie", (22, 10, 22), chunk(PIE, seed + 7, 0.05, cut=3), (-42, 5, 8), 3.8),
            ("Pie", (22, 10, 22), None, (40, 5, -8), 4.6), ("Dish", (30, 4, 30), plate_(BRASS, IVORY), (42, 2, 10), 5.4), ("Dish", (30, 4, 30), None, (-26, 2, -10), 5.0), ("Cup", (10, 16, 10), chunk(BRASS, seed + 8, 0.04), (-56, 8, -4), 6.0),
            ("Cup", (10, 16, 10), None, (22, 8, -14), 5.6), ("Cup", (10, 16, 10), None, (56, 8, 4), 5.2), ("Fruit", (11, 11, 11), chunk(CRIMSON, seed + 9, 0.08, cut=1), (30, 8, 12), 6.4), ("Fruit", (11, 11, 11), None, (36, 9, 4), 5.8), ("Fruit", (11, 11, 11), None, (-32, 10, -2), 6.2),
            ("Leek", (6, 26, 6), chunk(GREEN, seed + 10, 0.06), (-14, 4, 16), 5.0), ("Loaf", (24, 12, 13), chunk(PIE, seed + 11, 0.0, cut=2), (8, 7, 16), 4.4)]
    seen = {}
    for i, (what, size, paint, at, fast) in enumerate(lies):
        s = 1 if at[0] > 0 else -1
        fly = thrown((at[0], top + 4 + at[1], at[2] + back), (s * rnd(i, seed + 12, 0.8, 4.6), heave * fast * rnd(i, seed + 13, 0.95, 1.25), front + rnd(i, seed + 14, -0.6, 1.9)), seed + 15 + i, breaks, 58 if heave <= 1 else ends - breaks - 6, spin=(6, 15), grow=None, shrink=12, half=size[1] / 2, turn0=QI if what != "Leek" else q_axis("z", 90))

        def way(f, i=i, at=at, s=s, fly=fly, what=what):
            if f >= breaks:
                return fly(f)
            hop = sum(4 * k * 7 * p * (1 - p) for t, k in beats for p in [(f - t - i % 3) / 13.0] if 0 <= p <= 1)
            return np.array((at[0], top + 4 + at[1] + hop, at[2] + back)), QI if what != "Leek" else q_axis("z", 90 + hop), 1.0
        nm = "%s%d" % (what, i + 1)
        r.block(nm, size, paint, way, like=seen.get(what))
        seen.setdefault(what, nm)
    flame = H.tongue(10, 20, salt=7, hot=1.0, bend=0.05)
    for i, x in enumerate((-12, 14)):                                            # two candles
        fly = thrown((x, top + 16, -16 + back), (x * 0.2, 4.6, -0.8), seed + 40 + i, breaks, 46, grow=None, turn0=QI)
        r.block("Candle%d" % (i + 1), (6, 24, 6), chunk(IVORY, seed + 41, 0.08), lambda f, x=x, fly=fly: fly(f) if f >= breaks else (np.array((x, top + 16, -16 + back)), QI, 1.0), like="Candle1" if i else None)
        r.sprite("Flame%d" % (i + 1), flame, lambda f, x=x: None if f >= breaks else (np.array((x, top + 36, -15 + back)), 3 * math.sin(0.3 * f + x), 0.55 + 0.04 * math.sin(0.5 * f)), lambda f, i=i: ((f + 2 * i) // 3) % len(flame), like="Flame1" if i else None, glow=True, dense=40)
    for i in range(8):
        r.block("Splinter%d" % (i + 1), ((5, 20, 5), (4, 26, 4))[i % 2], chunk(WOOD, seed + 44 + i % 2, 0.10), thrown((rnd(i, seed + 45, -16, 16), top, 6 + back), ((1 if i % 2 else -1) * rnd(i, seed + 46, 1.4, 5.4), rnd(i, seed + 47, 3.0, 6.6), rnd(i, seed + 48, 0.4, 2.6)), seed + 49 + i, breaks, 46, spin=(8, 18)), like="Splinter%d" % (i % 2 + 1) if i > 1 else None)
    dusted(r, [((i - 2.5) * 26, 12, 18 + back) for i in range(6)], breaks + 1, seed + 60, SMOKE, 0.62, (0.8, 1.2), 2.6)
    return r


def torn_air(name="Air_Torn", seed=2301):
    """Three claws go through the air from behind it: three gaps, one after another, black with stars in them; they gape into one, wide enough for a bear, and shut again behind him."""
    r = Rig(name, 196, ground=True, seed=seed)
    times = [0, 4, 8, 12, 17, 23, 30, 38, 62, 86, 108, 124, 136, 146]
    pics = []
    for t in times:
        a = Art(3.7, 3.7, 34)
        opens_ = ease(20, 44, t) * (1 - ease(104, 150, t))
        for k, (x, long, turn, late) in enumerate(((-0.62, 2.7, 1.86, 0), (0.0, 3.3, 1.80, 5), (0.66, 2.8, 1.72, 10))):
            g = t - late
            if g < 0:
                continue
            thin = min(1.0, 0.25 + g / 9.0) * (1 - 0.94 * ease(108, 150, t))
            slit(a, x * (1 - 0.35 * opens_), 0.02 * k, long * out(min(1.0, 0.35 + g / 8.0), 2), 0.30 + 0.52 * opens_, turn, thin, VOID, 21 + k)
        if opens_ > 0.05:
            hole(a, 1.12 * opens_, 1.46 * opens_, 0.05 * t, salt=5, stars=1.2, rim=0.16, ragged=0.20, torn=True)
        if 12 <= t < 120:
            drawn_in(a, 12, (t * 0.021) % 1.0, seed + 1, far=1.80, near=0.4 + 1.25 * opens_, squash=1.05, wide=0.034)
        a.rim(VOID, 0.0, 1)
        pics.append(a)
    r.draw(pics, times, 158, name="Tear", at=(0, 0.72), front=0, dense=34, tilt=6, most=5)
    r.breaks = 158
    for i in range(16):                                                          # splinters of what was there hang about it and are drawn in
        ang, R = spread(16, i, seed + 2), rnd(i, seed + 3, 92, 124)
        size = ((9, 24, 7), (12, 14, 10), (7, 30, 6), (10, 10, 9))[i % 4]
        t0 = 6 + 2 * (i % 8)
        glows = i % 4 == 3

        def way(f, i=i, ang=ang, R=R, t0=t0):
            g = f - t0
            if g < 0 or f > 152:
                return None
            far = R * (0.55 + 0.45 * out(min(1.0, g / 14.0), 2)) * (1 - 0.86 * ease(100, 150, f))
            b = ang + 0.006 * g
            y = 118 + 1.12 * far * math.sin(b)
            if y < 8:
                y = 8 + 0.2 * y
            return np.array((far * math.cos(b), y, 10 + 16 * math.sin(3 * ang))), q_mul(q_axis("z", 57 * i + 1.6 * g), q_axis("y", 40 * i)), max(0.03, min(1.0, g / 5.0) * (1 - ease(130, 152, f)))
        r.block("Shard%d" % (i + 1), size, ember(VOID, 1, 0.84, 0.36) if glows else chunk(OBSID, seed + i % 4, 0.05, 0.05, 0.10, 0.24, VOID, 0.0), way, like="Shard%d" % (i % 4 + 1) if i > 3 else None, glow=glows)
    return r


MOSS_ = tones("#0e1a1a", "#1c3a2a", "#33602c", "#5a8a34", "#8fb648", "#cfe08c", "#ffffff")


def stone_wakes(name="Stone_Wakes", seed=2401):
    """It has stood here so long that the land has grown over it: slabs with moss on them lie on its chest, its shoulders and its arms. Violet light comes up in the cracks between them, they tremble, and it straightens up: they slide off it and break on the ground."""
    r = Rig(name, 230, ground=True, seed=seed)
    on = [(-30, 150, 34, 24), (28, 156, 36, -18), (0, 118, 48, 6), (-46, 108, 34, 34), (46, 112, 34, -30), (-18, 82, 46, 12), (22, 78, 46, -14), (-56, 70, 28, 40), (58, 74, 28, -38), (0, 180, 26, 0), (-30, 46, 38, 16), (32, 42, 38, -12)]
    kinds = ((44, 34, 13), (36, 42, 13), (48, 28, 14), (32, 30, 12))

    def mossy(k):
        base = chunk(ROCK, seed + k, -0.16, 0.05, 0.14, 0.20, VOID if k % 2 else None, -0.12)

        def paint(side, w, h, frame=None):
            img = base(side, w, h)
            i, j = np.mgrid[0:h, 0:w]
            n = noise(j, i, 4.0, seed + 9 * k + hash_of(side))
            edge_ = h * (0.16 + 0.42 * noise(j * 1.0, j * 0.0, 5.0, seed + 5 * k + hash_of(side)))           # it hangs over from above, in tongues
            m = (i < edge_) | (n > 0.74) if side not in ("bottom", "top") else np.full((h, w), side == "top") & (n > 0.24)
            tone = 0.26 + 0.34 * n + 0.16 * (side == "top") - 0.10 * (side in ("right", "back")) - 0.12 * (np.abs(i - edge_) < 1.6)
            img[m, :3] = np.round(shade(MOSS_, np.clip(tone, 0, 0.72), 9))[m]
            return img
        return paint
    beats = ((22, 0.7), (56, 1.0), (84, 1.5))
    for i, (x, y, z, tilt) in enumerate(on):
        size = kinds[i % 4]
        falls = 96 + 5 * ((i * 5) % 12)
        turn = q_mul(q_axis("y", math.degrees(math.atan2(x, 90)) * 0.9), q_axis("z", tilt * 0.5))
        side = 1 if x > 0 else -1 if x < 0 else (1 if i % 2 else -1)
        fly = thrown((x, y, z), (side * rnd(i, seed + 1, 0.5, 1.7), rnd(i, seed + 2, 0.2, 1.4), rnd(i, seed + 3, 0.8, 2.0)), seed + 4 + i, falls, 58, spin=(2, 6), grow=None, shrink=16, half=8.0, turn0=turn)

        def way(f, x=x, y=y, z=z, i=i, falls=falls, turn=turn, fly=fly):
            if f >= falls:
                return fly(f)
            s = 1.0
            return np.array((x + shaken(f - i % 3, beats, 1.6), y + shaken(f - i % 2 - 1, beats, 1.2), z + 3.0 * ease(60, falls, f))), q_mul(turn, q_axis("x", shaken(f, beats, 3.0) + 7 * ease(76, falls, f))), s
        r.block("Slab%d" % (i + 1), size, mossy(i % 4), way, like="Slab%d" % (i % 4 + 1) if i > 3 else None)
    times = [14, 24, 40, 58, 78, 92, 104, 118, 134]
    pics = []
    cr = branches(9, seed + 5, 1.0, 1.7, 1.0, 7, 0.14, 0.070, 0.5)
    for i, t in enumerate(times):                                                # the ground about its feet splits, violet in it
        a = Art(3.8, 3.8, 30)
        glow = min(1.0, 0.3 + t / 90.0) * (1 - 0.9 * ease(112, 150, t))
        glowing(a, cr, 0.25 + 0.75 * min(1.0, t / 84.0), 0.22 + 0.36 * glow, ROCK, VOID, 1.0)
        pics.append(a)
    r.draw(pics, times, 150, name="Cracks", flat=True, dense=30, y=1.0)
    r.breaks = 150
    for i in range(8):                                                           # what lies on the ground breaks when a slab lands on it
        side = 1 if i % 2 else -1
        r.block("Chip%d" % (i + 1), ((12, 10, 11), (8, 9, 8))[i % 2], chunk(ROCK, seed + 20 + i % 2, 0.02), thrown((side * rnd(i, seed + 21, 20, 70), 10, 60), (side * rnd(i, seed + 22, 0.8, 3.2), rnd(i, seed + 23, 2.4, 4.8), rnd(i, seed + 24, 0.4, 2.0)), seed + 25 + i, 118 + 6 * i, 40), like="Chip%d" % (i % 2 + 1) if i > 1 else None)
    dusted(r, [((i - 4.5) * 17, 8 + 4 * (i % 2), 52 + 6 * (i % 3)) for i in range(10)], [114, 122, 130, 138, 118, 126, 134, 142, 116, 146], seed + 30, SMOKE, 0.60, (0.7, 1.1), 1.8)
    return r


def lids(a, w, h, look, t, seed, ramp=VOID):
    """An eye as wide as a gate and what is behind it: lids with a burning edge, deep black between them with a whirl of stars."""
    x, y = a.X / max(1e-6, w), a.Y
    arch_ = np.clip(1 - np.abs(x) ** 2.2, 0, 1)
    up = h * arch_ ** 0.72 * (1 + 0.05 * np.sin(17 * x + seed))
    low_ = h * 0.92 * arch_ ** 0.80 * (1 + 0.05 * np.sin(13 * x - seed))
    lid = (np.abs(x) < 1.0) & (y < up + 0.20 * arch_ ** 0.4 + 0.02) & (y > -low_ - 0.16 * arch_ ** 0.4 - 0.02)
    a.lay(lid, np.clip(0.42 - 0.55 * np.abs(np.where(y > 0, y - up, -y - low_)) / 0.2, 0.08, 0.5), OBSID)
    in_ = (np.abs(x) < 1.0) & (y < up) & (y > -low_)
    a.lay(a.grown(in_, 2) & lid, 0.62, ramp)
    a.lay(a.grown(in_, 1), 0.92, ramp)
    d = np.hypot(a.X, a.Y)
    ang = np.arctan2(a.Y, a.X)
    sw = 0.5 + 0.5 * np.sin(3 * ang + 5.2 * d - 0.09 * t)
    deep = ndimage.distance_transform_edt(in_)
    n = noise(a.px * 0.9 + 30 * np.cos(ang + 1.6 * d - 0.03 * t), a.py * 0.9 + 30 * np.sin(ang + 1.6 * d - 0.03 * t), 7.0, seed + 5)
    a.lay(in_, np.clip(np.clip(0.34 - 0.045 * deep, 0.0, 0.34) + 0.30 * np.clip(n - 0.52, 0, 1) + 0.05 * (sw > 0.72), 0, 0.42), ramp, 10)
    for k in range(26):                                                         # stars that go round, each on its own ring
        b, q = rnd(k, seed + 2, 0, TAU) + 0.012 * t, 0.2 + 0.75 * rnd(k, seed + 3, 0, 1)
        px_, py_ = q * w * math.cos(b), q * h * math.sin(b)
        if abs(py_) < h * 0.8 * max(0.0, 1 - abs(px_ / w) ** 2.2):
            a.dot(px_, py_, 1 + (k % 5 == 0), 0.92 if k % 3 else 0.7, ramp)
    a.rim(OBSID, 0.0, 2)


def sky_opens(name="Sky_Opens", seed=2501):
    """A line of light in the air; it is an eyelid, and it opens: behind it there is no sky but a black with stars going round in it. Splinters as long as an arm stand about it as lashes. What looks out comes through, and it shuts."""
    r = Rig(name, 236, ground=True, seed=seed)
    times = [0, 6, 14, 22, 27, 31, 36, 44, 60, 80, 100, 124, 146, 158, 166, 174]
    gape = [0.0, 0.01, 0.03, 0.05, 0.02, 0.35, 0.78, 1.0, 1.06, 1.0, 1.05, 1.0, 0.9, 0.5, 0.15, 0.02]
    pics = []
    for i, (t, g) in enumerate(zip(times, gape)):
        a = Art(4.4, 3.5, 30)
        wide = 1.95 * min(1.0, 0.25 + t / 24.0) * (1 - 0.5 * ease(166, 180, t))
        if 36 <= t < 158:
            drawn_in(a, 16, (t * 0.017) % 1.0, seed + 1, far=2.15, near=1.5, squash=0.80, wide=0.040)
        lids(a, wide, max(0.012, 1.22 * g), 0, t, seed)
        pics.append(a)
    r.draw(pics, times, 182, name="Eye", at=(0, 0.95), front=0, dense=30, tilt=4, most=4)
    r.breaks = 182
    for i in range(18):                                                          # its lashes
        up = i < 11
        n = 11 if up else 7
        q = ((i if up else i - 11) + 0.5) / n * 2 - 1
        size = ((10, 34, 8), (8, 44, 7), (12, 26, 9))[i % 3]
        x, arch_, mid = 118 * q, max(0.0, 1 - abs(q) ** 2.2) ** 0.75, CHEST + 60.0

        def way(f, i=i, q=q, x=x, arch_=arch_, up=up, mid=mid):
            if f < 10 + i % 5 or f > 184:
                return None
            g = float(np.interp(f, times, gape))
            y = (1 if up else -1) * ((78 if up else 72) * g * arch_ + 13)
            ang = (-34 * q * (1 if up else -1)) + (0 if up else 180) + 3 * math.sin(0.11 * f + i)
            far = 14 + 3 * math.sin(0.08 * f + 2 * i)
            a = math.radians(ang)
            return np.array((x - far * math.sin(a), mid + y + far * math.cos(a), 6)), q_mul(q_axis("z", ang), q_axis("y", 20 * math.sin(i))), max(0.03, min(1.0, (f - 10 - i % 5) / 8.0) * (1 - ease(168, 184, f)))
        r.block("Lash%d" % (i + 1), size, chunk(OBSID, seed + i % 3, 0.08, 0.05, 0.10, 0.26, VOID, 0.0), way, like="Lash%d" % (i % 3 + 1) if i > 2 else None)
    for i in range(12):
        b = spread(12, i, seed + 6)
        t0 = 30 + i
        r.block("Star%d" % (i + 1), ((8, 8, 8), (6, 6, 6))[i % 2], ember(VOID, i % 2, 0.88, 0.34), lambda f, b=b, t0=t0, i=i: None if f < t0 or f > t0 + 58 else (
            np.array(((50 + 2.0 * (f - t0)) * math.cos(b), CHEST + 60 + (30 + 1.5 * (f - t0)) * math.sin(b), 20 + 0.6 * (f - t0))), q_axis("y", 9 * f), max(0.03, 1 - ease(26, 58, f - t0))), like="Star%d" % (i % 2 + 1) if i > 1 else None, glow=True)
    return r


def rooted(seed=1):
    """A root as thick as an arm: dark furrowed wood that goes red toward its edges, moss along one side of it."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        s = seed * 3 + hash_of(side)
        t = {"top": 0.52, "front": 0.36, "left": 0.40, "right": 0.22, "back": 0.24, "bottom": 0.12}[side]
        t = t + 0.24 * (noise(j * 1.0, i * 0.20, 2.2, s) - 0.5) - 0.13 * (np.sin(1.3 * j + 1.1 * np.sin(0.15 * i + s)) > 0.62) - 0.16 * ((j < 1) | (j >= w - 1)) + 0.10 * (j == 2)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(WOOD, np.clip(t, 0.02, 0.8), 12))
        if side in ("left", "top", "front"):
            m = j < w * (0.10 + 0.42 * noise(i * 0.8, i * 0.0, 5.0, s + 1))
            img[m, :3] = np.round(shade(MOSS_, np.clip(t + 0.10, 0.1, 0.72), 9))[m]
        img[..., 3] = 255
        return img
    return paint


def roots_open(name="Roots_Open", opens_at=54, seed=2601):
    """A bud of roots as thick as arms stands closed; it swells, its thorns stand up, and it opens like a flower: leaves and petals burst out of it, and she stands in its middle."""
    r = Rig(name, 206, ground=True, seed=seed)
    n, ends = 8, 176
    parts = ((22, 58), (18, 56), (13, 44))
    for i in range(n):
        b = TAU * (i + 0.5) / n
        out_ = q_axis("y", 90 - math.degrees(b))                                  # its own +z is outward
        own = rnd(i, seed, -5, 5)

        def bends(f, k, i=i, own=own):
            """How far each length leans outward, degrees from upright."""
            shut = ((14, -16, -46), (18, -14, -52))[i % 2][k] + own
            wide = ((58, 84, 118), (66, 92, 124))[i % 2][k] + own
            late = opens_at + 2 * k + (i * 3) % 5
            p = out(np.clip((f - late) / 13.0, 0, 1), 2.2)
            swell_ = 5 * ease(20, opens_at, f) * (k + 1) * 0.6
            back = 7 * math.exp(-max(0.0, f - late - 13) / 7.0) * math.sin(0.55 * max(0.0, f - late - 13))
            return shut + swell_ + shaken(f, ((22, 0.5), (40, 0.9)), 1.6) + (wide - shut - swell_) * p + back

        def at(f, k, b=b, out_=out_):
            p = np.array((38 * math.cos(b), -8.0 - 74 * ease(ends - 30, ends, f), 38 * math.sin(b)))
            grown = out(np.clip((f + 6) / 16.0, 0, 1), 2)
            for m in range(k + 1):
                q = q_mul(out_, q_axis("x", bends(f, m)))
                long_ = parts[m][1] * 0.90 * grown
                if m == k:
                    return p + np.array(q_rot_(q, (0, long_ / 2, 0))), q, grown
                p = p + np.array(q_rot_(q, (0, long_, 0)))
        for k, (w, l) in enumerate(parts):
            r.block("Root%d_%d" % (i + 1, k + 1), (w, l, w), rooted(seed + 3 * k + i % 2), lambda f, k=k, at=at: None if f >= ends else (lambda g: (g[0], g[1], (1.0, max(0.05, g[2]), 1.0)))(at(f, k)), like="Root%d_%d" % (i % 2 + 1, k + 1) if i > 1 else None)
        r.block("Thorn%d" % (i + 1), (7, 18, 7), chunk(BONE, seed + 9, -0.10), lambda f, at=at, i=i: None if f >= ends else (lambda g: (g[0] + np.array(q_rot_(g[1], (0, 10, 13))), q_mul(g[1], q_axis("x", 62)), max(0.03, 0.4 + 0.6 * ease(20, opens_at, f))))(at(f, 1)), like="Thorn1" if i else None)
    ROSE = tones("#3a0828", "#7a1448", "#c02c6a", "#ee5c92", "#ff9cbc", "#ffdcea", "#ffffff")
    for i in range(16):
        b, t0 = spread(16, i, seed + 10), opens_at + 2 + (i * 5) % 9
        rose = i % 2 == 0
        l = int(rnd(i, seed + 11, 66, 96))

        def way(f, b=b, t0=t0, i=i, l=l):
            g = f - t0
            if g < 0 or g > l:
                return None
            far = 118 * out(min(1.0, g / 34.0), 2.4) * rnd(i, seed + 12, 0.6, 1.1)
            y = 70 + 66 * out(min(1.0, g / 22.0), 2) * rnd(i, seed + 13, 0.5, 1.2) - 1.25 * max(0, g - 18) + 5 * math.sin(0.16 * g + i)
            return np.array((far * math.cos(b), max(3.0, y), far * math.sin(b) * 0.85)), q_mul(q_axis("y", 7 * g + 40 * i), q_axis("x", 10 * g)), max(0.03, min(1.0, g / 4.0) * (1 - ease(l - 14, l, g)))
        r.block("Petal%d" % (i + 1), (15, 3, 12) if rose else (17, 3, 9), chunk(ROSE, seed + 14, 0.12) if rose else chunk(LEAF, seed + 15, 0.06), way, like="Petal%d" % (i % 2 + 1) if i > 1 else None)
    times = [0, 8, 20, 34, opens_at, opens_at + 5, opens_at + 12, opens_at + 24]
    cr, pics = branches(9, seed + 16, 1.1, 1.8, 1.0, 7, 0.16, 0.075, 0.55), []
    for i, t in enumerate(times):
        a = Art(3.9, 3.9, 30)
        glowing(a, cr, 0.3 + 0.7 * min(1.0, t / 60.0), 0.40 + 0.35 * (t >= opens_at) * (1 - (t - opens_at) / 40.0), SOIL, LEAF, 1.0)
        pics.append(a)
    r.draw(pics, times, opens_at + 60, name="Cracks", flat=True, dense=30, y=1.0)
    r.breaks = opens_at + 60
    dusted(r, [(70 * math.cos(TAU * i / 8 + 0.2), 12, 70 * math.sin(TAU * i / 8 + 0.2)) for i in range(8)], opens_at + 2, seed + 40, SMOKE, 0.60, (0.7, 1.0), 2.6)
    return r


ENTERS = {"Wall_Breaks": wall_breaks, "Plates_Come": plates_come, "Feast_Breaks": feast_breaks, "Air_Torn": torn_air, "Stone_Wakes": stone_wakes, "Sky_Opens": sky_opens, "Roots_Open": roots_open}


# ------------------------------------------------------------------------------------------------ a land begins: its gate
FROST = tones("#141a3a", "#27407a", "#4478b4", "#7db4dc", "#b6dff0", "#e6f7fb", "#ffffff")
STONE_ = tones("#241c2c", "#463a48", "#6f6066", "#9a897f", "#c6b49a", "#e9dbbd", "#ffffff")
GATES = {"Woods": dict(post=WOOD, lit=SUN, sky=("#2a5a8c", "#69b0dc", "#c4ecf2", "#fff0b0"), hill=(LEAF, LEAF), mote=LEAF), "Reach": dict(post=SAND, lit=GOLD, sky=("#8c4a3a", "#e08a4a", "#ffc870", "#fff2c0"), hill=(SAND, BRASS), mote=GOLD),
         "Cold": dict(post=STONE_, lit=ICE, sky=("#26306e", "#5a7cc4", "#b4d4f0", "#f4fbff"), hill=(FROST, FROST), mote=PEARL)}


def boards(ramp, seed, w=92, h=196, trim=BRASS, kind="Woods"):
    """Both leaves of a gate as one picture, before it is cut in two: planks and iron for the woods, bronze in squares for the dry land, ice between stone for the cold; the band's die in its wreath over the gap."""
    W2 = 2 * w
    i, j = np.mgrid[0:h, 0:W2]
    x, y = j + 0.5 - w, i + 0.5
    if kind == "Woods":
        plank = np.floor((j + 0.0) / 15.4).astype(int)
        t = 0.40 + 0.10 * (D._hash(plank, 3, seed) - 0.5) * 2 + 0.20 * (noise(j * 1.0, i * 0.16, 2.2, seed) - 0.5) - 0.12 * (np.sin(0.9 * j + 1.2 * np.sin(i * 0.10 + plank)) > 0.7)
        t = t - 0.26 * ((j % 15.4) < 1.4) + 0.12 * (((j % 15.4) >= 1.4) & ((j % 15.4) < 2.6))
        c = shade(ramp, t, 12)
    elif kind == "Reach":
        bx, by = (j % 46) - 22.5, (i % 49) - 24
        t = 0.50 + 0.06 * (noise(j, i, 6.0, seed) - 0.5) * 2
        m = np.maximum(np.abs(bx) / 23.0, np.abs(by) / 24.5)
        t = t + 0.22 * ((m > 0.70) & (m < 0.80)) * np.where((bx + by) < 0, 1, -1) - 0.24 * (m > 0.94)
        r = np.hypot(bx, by)
        t = t + 0.26 * ((r < 9) & (bx + by < 0)) - 0.10 * ((r < 9) & (bx + by >= 0)) - 0.30 * ((r >= 9) & (r < 10.5))
        c = shade(trim, t - 0.10, 12)
    else:
        a = j * 0.86 + i * 0.5
        q = a / 19.0 + 0.8 * noise(j, i, 12.0, seed)
        k = np.floor(q)
        t = 0.44 + 0.30 * (D._hash(k, 7, seed) - 0.5) + 0.22 * ((q - k) > 0.88) + 0.10 * (noise(j, i, 5.0, seed + 3) - 0.5)
        c = shade(FROST, t, 12)
        rime = (noise(j, i, 4.0, seed + 5) + 0.8 * np.clip(np.abs(y - h / 2) / (h / 2), 0, 1) ** 3) > 1.05
        c = np.where(rime[..., None], shade(PEARL, 0.62 + 0.3 * noise(j, i, 2.0, seed), 8), c)
    band = np.zeros((h, W2), bool)
    for yy in (22, h - 26):                                                      # two bands across, with nails
        band |= np.abs(y - yy) < 7
    if kind != "Reach":
        t2 = 0.42 + 0.20 * (((y - 22) % (h - 48)) < -3) + 0.08 * (noise(j, i, 3.0, seed + 7) - 0.5) - 0.12 * ((np.abs(y - 22) > 5.6) & (np.abs(y - h + 26) > 5.6))
        c = np.where(band[..., None], shade(IRON if kind == "Woods" else trim, t2, 10), c)
        for yy in (22, h - 26):
            for xx in range(12, W2, 23):
                d = np.hypot(j - xx, i - yy)
                c = np.where((d < 3.2)[..., None], shade(trim, np.full((h, W2), 0.66) + 0.2 * ((j - xx) + (i - yy) < 0), 8), c)
    edge = np.minimum(np.abs(np.abs(x)), np.abs(np.abs(x) - w))
    c = np.where((np.minimum(edge, np.minimum(y, h - y)) < 3.6)[..., None], shade(IRON if kind == "Woods" else trim, 0.34 + 0.26 * (y < 3.6) + 0.10 * (x < 0), 8), c)
    tone, on = np.zeros((h, W2)), np.zeros((h, W2), bool)
    mx, my = w, 0.47 * h
    disc = np.hypot(j + 0.5 - mx, i + 0.5 - my)
    c = np.where((disc < 55)[..., None], shade(IRON if kind != "Cold" else BLUE, 0.16 + 0.10 * (noise(j, i, 4.0, seed) - 0.5) + 0.22 * ((disc > 50) & (disc < 53)), 9), c)
    c = np.where(((disc >= 53) & (disc < 57))[..., None], shade(trim, 0.60 + 0.24 * ((j - mx) + (i - my) < 0), 8), c)
    laurel(tone, on, mx, my, 42, 250, 118, 8, 9.0, 0.02)
    laurel(tone, on, mx, my, 42, 290, 422, 8, 9.0, 0.02)
    d20(tone, on, mx, my, 27)
    c = np.where(on[..., None], shade(trim, tone, 16), c)
    return np.dstack([np.clip(np.round(c), 0, 255), np.full((h, W2), 255)]).astype(np.uint8)


def beyond(kind, w=186, h=198, steps=6, seed=31):
    """What shines through the gap as the leaves swing: the land's morning, a sun with its rays over two hills; and how it thins to nothing, so that he sees the road itself."""
    g = GATES[kind]
    cs = [np.array([int(v[k:k + 2], 16) for k in (1, 3, 5)], float) for v in g["sky"]]
    i, j = np.mgrid[0:h, 0:w]
    x, y = (j + 0.5) / w - 0.5, (i + 0.5) / h
    q = np.clip(y / 0.72, 0, 1) * (len(cs) - 1)
    n = np.clip(np.floor(q).astype(int), 0, len(cs) - 2)
    f = np.floor((q - n) * 5) / 5.0
    c = np.array(cs)[n] * (1 - f[..., None]) + np.array(cs)[n + 1] * f[..., None]
    sx, sy = 0.0, 0.60
    d, ang = np.hypot((x - sx) * w / h, y - sy), np.arctan2(y - sy, (x - sx) * w / h)
    ray = (np.sin(ang * 13 + 0.4) > 0.35) & (d > 0.17)
    c = np.where((ray & (y < sy + 0.05))[..., None], c * 0.72 + np.array((255, 250, 226.0)) * 0.28, c)
    c = np.where((d < 0.150)[..., None], shade(g["lit"], np.clip(1.02 - 0.9 * d, 0, 1), 8), c)
    for k, (base, amp, tone) in enumerate(((0.72, 0.050, 0.56), (0.84, 0.045, 0.36))):
        ridge = base - amp * np.sin(5.2 * x + 1.1 + 2.3 * k) - 0.4 * amp * np.sin(12.7 * x + 2 * k)
        m = y > ridge
        c = np.where(m[..., None], shade(g["hill"][k], tone + 0.20 * ((y - ridge) < 0.018) + 0.10 * (noise(j, i, 5.0, seed + k) - 0.5) - 0.10 * (y - ridge) * 4, 9), c)
    road = np.abs(x + 0.03 * np.sin(9 * y)) < 0.03 + 0.34 * np.clip(y - 0.80, 0, 1) * 1.6
    c = np.where((road & (y > 0.80))[..., None], shade(SAND, 0.62 + 0.12 * (noise(j, i, 4.0, seed + 9) - 0.5), 8), c)
    base, out_ = np.dstack([np.clip(np.round(c), 0, 255), np.full((h, w), 255)]).astype(np.uint8), []
    grain = 0.55 * noise(j, i, 9.0, seed + 11) + 0.45 * noise(j, i, 3.5, seed + 12)
    lo, hi = float(grain.min()), float(grain.max())
    grain = (grain - lo) / max(1e-6, hi - lo)
    for s in range(steps):
        im = base.copy()
        k = s / (steps - 1.0)
        im[grain < 1.12 * k ** 1.2 + (0 if s else -1), 3] = 0
        lit = (grain < 1.12 * k ** 1.2 + 0.07) & (im[..., 3] > 0) & (s > 0)
        im[lit, :3] = np.round(shade(g["lit"], np.full((h, w), 0.92), 8))[lit]
        out_.append(im)
    return out_


def solid(k, parent, at, size, painter, rot=B.QI, offset=(0, 0, 0), name=None, glow=False, cut=False, like=None, faces=None):
    """A block of a standing thing painted by blowkit6's hands (chunk, gem, ember), lit by the world unless it glows. like: another of its size whose texture it shows."""
    n = Node("", pivot=at, rot=rot, shape=Shape("box", size, offset=offset, shading="fullbright" if glow else "flat", painter=painter, transparent=cut, faces=faces))
    parent.add(n)
    k.keep(n, name)
    if like and like != name:
        k.twins = {**getattr(k, "twins", {}), name: like}
    return n


def flat_pic(k, parent, at, pics, wide, rot=B.QI, name=None, glow=True):
    """A picture, or a strip of them, wide texels across in the world: seen from both its sides."""
    h, w = pics[0].shape[:2]
    n = Node("", pivot=at, rot=rot, shape=Shape("quad", (w, h, 0), stretch=(wide / float(w), wide / float(w), 1), transparent=True, shading="fullbright" if glow else "flat", frames=len(pics), double_sided=True, painter=lambda face, w_, h_, frame=None: pics[frame or 0]))
    parent.add(n)
    return k.keep(n, name)


def gate(kind="Woods"):
    """The gate of a land, twice as tall as they are. It stands shut; light stands in its gap, its two leaves swing away and the land's morning comes through, thins and leaves the road free. It stays till he is through."""
    g = GATES[kind]
    k = E6.Kit("Root", {"Woods": 21, "Reach": 23, "Cold": 25}[kind])
    r = k.root
    lift = k.joint(r, (0, 0, 0), name="Lift")
    seed = 40
    post = timber(seed + 1, 0.04, (12, 124)) if kind == "Woods" else chunk(g["post"], seed + 1, -0.02, 0.05, 0.10, 0.18)
    for s in (-1, 1):
        n = str(s + 1)
        solid(k, lift, (s * 117, 30, 0), (52, 60, 50), chunk(ROCK if kind != "Reach" else SAND, seed + 5, -0.10, 0.06, 0.13, 0.18), name="Foot" + n, like="Foot0")
        solid(k, lift, (s * 115, 132, 0), (38, 150, 38), post, name="Post" + n, like="Post0")
        solid(k, lift, (s * 115, 212, 0), (54, 18, 52), chunk(BRASS if kind == "Reach" else WOOD if kind == "Woods" else ROCK, seed + 8, 0.04, 0.05, 0.08, 0.20), name="Cap" + n, like="Cap0")
        solid(k, lift, (s * 75, 226, 0), (150, 28, 36), chunk(WOOD if kind == "Woods" else SAND if kind == "Reach" else ROCK, seed + 11, -0.02, 0.06, 0.12, 0.20), name="Beam" + n, like="Beam0")
        solid(k, lift, (s * 44, 248, 0), (88, 18, 30), chunk(WOOD if kind == "Woods" else BRASS if kind == "Reach" else FROST, seed + 12, 0.04, 0.05, 0.10, 0.20), name="Crest" + n, like="Crest0")
    solid(k, lift, (0, 230, 20), (30, 30, 12), ember(g["lit"], 3, 0.84, 0.44), rot=q_axis("z", 45), name="Stone", glow=True)
    sways = []
    if kind == "Woods":                                                          # leaves over it
        for i, (x, y, z, big) in enumerate(((-128, 236, 2, 1), (128, 238, -2, 1), (-64, 262, 4, 0), (58, 268, 0, 1), (-4, 278, -4, 0), (-150, 190, 10, 0), (152, 196, 8, 0))):
            solid(k, lift, (x, y, z), ((50, 34, 44), (64, 42, 54))[big], leafage(seed + big), rot=q_axis("y", (90 if i % 2 else 0) + 9 * i), name="Leaf%d" % i, cut=True, like="Leaf2" if not big and i != 2 else "Leaf0" if big and i else None)
    elif kind == "Reach":                                                        # two long cloths, a sun of brass over it
        for s in (-1, 1):
            sways.append(hang(k, lift, (s * 152, 206, 6), banner_picture(CRIMSON, BRASS, 40, 120, 16, False), 4, "Cloth%s" % "AB"[s > 0]))
        for i in range(7):
            a = 90 + (i - 3) * 27
            solid(k, lift, (40 * math.cos(math.radians(a)), 258 + 34 * math.sin(math.radians(a)), 0), (13, 34, 10), chunk(BRASS, seed + 20, 0.10), rot=q_axis("z", a - 90), name="Ray%d" % i, like="Ray0")
    else:                                                                        # icicles, snow on what lies flat, marks that burn blue
        for i, (x, big) in enumerate(((-84, 1), (-52, 0), (-20, 1), (22, 0), (56, 1), (86, 0))):
            h = (26, 42)[big]
            solid(k, lift, (x, 214 - h / 2, 15), (11, h, 10), gem(ICE, seed + 30, 0.06, 0.3), name="Ice%d" % i, glow=True, like="Ice1" if not big and i != 1 else "Ice0" if big and i else None)
            solid(k, lift, (x, 214 - h - 5, 15), (6, 14, 6), gem(ICE, seed + 31, 0.14, 0.3), name="Tip%d" % i, glow=True, like="Tip0")
        solid(k, lift, (0, 261, 0), (184, 9, 40), chunk(PEARL, seed + 33, 0.02, 0.04, 0.05, 0.10), name="Snow0")
        for s in (-1, 1):
            solid(k, lift, (s * 124, 243, 0), (58, 9, 50), chunk(PEARL, seed + 34, 0.02, 0.04, 0.05, 0.10), name="Cold%d" % (s + 1), like="Cold0")
            solid(k, lift, (s * 115, 136, 20), (16, 96, 2), marks(seed, [tuple(int(v) for v in c) for c in ICE]), name="Mark%d" % (s + 1), cut=True, glow=True, like="Mark0")
    pic = boards(g["post"], seed + 14, kind=kind)
    side = chunk(IRON if kind == "Woods" else BRASS if kind == "Reach" else FROST, seed + 15, -0.10)
    for n, s in enumerate((-1, 1)):
        hinge = k.joint(lift, (s * 94, 106, 0), name="Hinge%d" % (n + 1))
        solid(k, hinge, (0, 0, 0), (92, 196, 9), side, offset=(-s * 46, 0, 0), name="Leaf_%d" % (n + 1), like="Leaf_1", faces=["left", "right", "top", "bottom"])
        door = flat_pic(k, hinge, (0, 0, 4.5), [pic[:, :92] if s < 0 else pic[:, 92:]], 92, name="Door%d" % (n + 1), glow=False)
        door.shape.offset = (-s * 46.0, 0.0, 0.0)
    seen = [np.asarray(Image.fromarray(im).resize((93, 99), Image.NEAREST)) for im in beyond(kind, steps=5)]
    flat_pic(k, lift, (0, 107, -8), seen, 186, name="Sky")
    light = []
    for q in range(3):                                                           # light on the ground before it, wider as they swing
        a = Art(4.6, 3.2, 18)
        far = 1.46 * (q + 1) / 3.0
        u = np.clip((1.52 - a.Y) / 3.0, 0, 1)
        fan = np.abs(a.X) < (0.10 + 0.45 * q) + (0.24 + 0.50 * q) * u
        on_ = fan & (a.Y < 1.52) & (a.Y > 1.52 - 2 * far) & ((np.sin(np.arctan2(a.X, 2.5 - a.Y) * 34 + q) > -0.45 + 1.1 * u ** 2))
        a.lay(on_ & (noise(a.px, a.py, 3.0, 9) > 0.15 + 0.75 * u ** 2.2), 0.88 - 0.28 * u, g["lit"])
        light.append(a.image())
    flat_pic(k, lift, (0, 2, 118), light, 4.6 * PX, rot=q_axis("x", -90), name="Floor")
    paints = [ember(g["mote"], 2, 0.74, 0.30) if kind != "Woods" else chunk(LEAF, seed + 50, 0.10), chunk(g["mote"], seed + 51, 0.16)]
    for i in range(8):
        solid(k, lift, (0, 100, 0), ((12, 3, 9), (9, 9, 9) if kind != "Woods" else (15, 3, 10))[i % 2], paints[i % 2], name="Mote%d" % i, glow=kind != "Woods", like="Mote%d" % (i % 2) if i > 1 else None)
    k.done()
    n = len(seen)

    def motes(f, first=26):
        d = {}
        for i in range(8):
            g_ = f - first - 5 * i
            if g_ < 0 or g_ > 66:
                d["Mote%d" % i] = {"seen": False}
                continue
            a = (i - 3.5) * 0.24
            far = 172 * out(g_ / 66.0, 1.5) * (0.7 + 0.5 * D.rnd(i, 5))
            d["Mote%d" % i] = {"seen": True, "pos": (far * math.sin(a) * 1.5, -30 + 84 * D.rnd(i, 6) + 26 * math.sin(0.09 * g_ + i), far * math.cos(a)), "rot": q_mul(q_axis("y", 8 * g_ + 30 * i), q_axis("x", 11 * g_)), "big": min(1.0, g_ / 5.0) * (1 - ease(50, 66, g_))}
        return d

    def cloths(t):
        d = {}
        for q, names in enumerate(sways):
            d.update(waves(names, t, 4.0, phase=0.8 * q))
        return d

    def stand(f, swing, shows, floor_):
        d = {"Hinge1": {"rot": q_axis("y", swing)}, "Hinge2": {"rot": q_axis("y", -swing)}, "Sky": {"seen": shows < n, "uv": (n // 2 - min(shows, n - 1)) * k.by["Sky"].shape.frame_stride()}, "Floor": {"seen": floor_ >= 0, "uv": (1 - max(0, floor_)) * k.by["Floor"].shape.frame_stride()}}
        return d

    def on(f):
        all_, f = f / 158.0, f - 40                                              # it stands shut while he looks down the road (OnFoot.ARRIVES), and opens as the land's name falls
        p = np.clip((f - 14) / 46.0, 0, 1)
        swing = 104 * (p * p * (3 - 2 * p)) + 4 * math.exp(-max(0, f - 60) / 9.0) * math.sin(0.5 * max(0, f - 60)) - 1.2 * math.sin(0.9 * f) * (0 < f < 14)
        shows = 0 if f < 66 else int(min(n, 1 + (f - 66) // 7))
        d = stand(f, swing, shows, -1 if f < 16 or f > 88 else min(2, (f - 16) // 12))
        d["Stone"] = {"big": 1 + 0.5 * math.exp(-((f - 12) / 7.0) ** 2)}
        d.update(motes(f))
        d.update(cloths(all_))
        return d

    def loop(f):
        d = stand(f, 104, n, -1)
        d.update({"Mote%d" % i: {"seen": False} for i in range(8)})
        d.update(cloths(f / 150.0))
        return d

    def off(f):
        d = loop(f)
        d["Lift"] = {"pos": (0, -345 * ease(4, 46, f) ** 1.6, 0), "rot": q_axis("z", 0.5 * math.sin(1.7 * f) * (1 - f / 48.0))}
        return d
    return Thing("Gate_" + kind, k, (158, on), (150, loop), (48, off), gate.__doc__, tall=4.4, wide=5.2)


def way(kind):
    """The gate of the next land, at the end of a land that is won: it comes up out of the road before him, stands shut for a breath, and opens on the light of that land,
    which stays in it: he walks into it, and is there."""
    t = gate(kind)
    shut, comes = 0, 26                                                          # (so much of a gate's own waiting is left out, none: its sound is the gate's; so long it takes to rise)

    def on(f, whole=t.on[1]):
        d = whole(f + shut)
        up = out(min(1.0, f / float(comes)), 2.0)
        d["Lift"] = {"pos": (0, -345 * (1 - up) - 5 * bump(comes, comes + 9, f), 0), "rot": q_axis("z", 0.7 * math.sin(1.9 * f) * (1 - up))}
        return lit(d, f) if f >= 96 else d
    sky, floor_ = t.kit.by["Sky"].shape, t.kit.by["Floor"].shape

    def lit(d, f):
        """The light stands in it, whole, and lies on the road before it."""
        return {**d, "Sky": {"seen": True, "uv": sky.frames // 2 * sky.frame_stride()}, "Floor": {"seen": True, "uv": -floor_.frame_stride()}}
    t.loop = (t.loop[0], lambda f, whole=t.loop[1]: lit(whole(f), f))
    t.name, t.on, t.what = "Way_" + kind, (t.on[0] - shut, on), " ".join(way.__doc__.split())
    return t


def leafage(seed=1):
    """A crown of leaves as a block of them: tufts, pale above, holes at its edge."""
    def paint(side, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w]
        s = seed * 7 + hash_of(side)
        n = 0.6 * noise(j, i, 5.0, s) + 0.4 * noise(j, i, 2.2, s + 1)
        t = {"top": 0.62, "front": 0.46, "left": 0.52, "right": 0.30, "back": 0.30, "bottom": 0.16}[side] + 0.55 * (n - 0.5) - 0.14 * (i / h)
        img = np.zeros((h, w, 4), np.uint8)
        img[..., :3] = np.round(shade(LEAF, np.clip(t, 0.04, 0.82), 9))
        edge = np.minimum(np.minimum(i, h - 1 - i), np.minimum(j, w - 1 - j))
        img[..., 3] = np.where((edge < 4) & (noise(j, i, 2.4, s + 5) > 0.42 + 0.10 * edge), 0, 255)
        return img
    return paint


def marks(seed, ramp):
    """Old signs cut one under another, that burn."""
    def paint(side, w, h, frame=None):
        img = np.zeros((h, w, 4), np.uint8)
        if side not in ("front", "back"):
            return img
        for k in range(h // 19):
            pic = sign_pic(ramp, (seed * 3 + k) % 6)
            pic = pic.image() if isinstance(pic, Art) else pic
            pic = np.asarray(Image.fromarray(pic).resize((w, 16), Image.NEAREST))
            img[2 + 19 * k:18 + 19 * k] = pic[:max(0, min(16, h - 2 - 19 * k))]
        return img
    return paint


def fire_wakes(name="Fire_Wakes", seed=2701):
    """The fire of the camp is lit: it leaps as high as a man, sparks go up into the evening, a ring of its light runs out over the grass; then it is a fire like any other."""
    r = Rig(name, 118, ground=True, seed=seed)
    times = [2, 5, 9, 14, 20, 28, 38, 50]
    pics = []
    for t in times:
        a = Art(5.6, 5.6, 22)
        q = (t - 2) / 56.0
        d, ang = a.polar()
        R = 0.5 + 2.2 * out(q, 2.0)
        w = 0.42 * (1 - 0.75 * q)
        m = (d < R) & (d > R - w) & (noise(a.px, a.py, 3.0, seed) > 0.10 + 0.72 * q)
        a.lay(m, np.clip(0.94 - 0.42 * q - 0.9 * (R - d), 0.2, 1), HOT)
        inner = (d < R - w) & (np.sin(ang * 17 + 0.4) > 0.55 + 0.5 * q) & (d > 0.4) & (noise(a.px, a.py, 3.0, seed + 1) > 0.25 + 0.8 * q)
        a.lay(inner, 0.66 - 0.3 * q, HOT)
        pics.append(a)
    r.draw(pics, times, 62, name="Ring", flat=True, dense=22, y=1.5)
    r.breaks = 62
    kinds = [H.tongue(34, 86, salt=5 + 3 * k, hot=1.0, bend=0.05 * (1 - 2 * k)) for k in range(2)]
    n = len(kinds[0])
    for i, (x, z, tall, t0) in enumerate(((0, 4, 1.45, 0), (-16, 0, 1.05, 2), (17, -2, 1.12, 3), (-7, -10, 1.25, 1), (9, 10, 0.86, 4), (0, -4, 1.0, 6))):
        def way(f, x=x, z=z, tall=tall, t0=t0, i=i):
            g = f - t0
            if g < 0 or g > 104:
                return None
            k = tall * (out(min(1.0, g / 9.0), 2.0) * (1 - 0.55 * ease(16, 54, g))) * (1 - ease(70, 104, g)) * (1 + 0.05 * math.sin(0.7 * g + i))
            return None if k < 0.06 else (np.array((x, 14 + 42 * k, z)), 4 * math.sin(0.21 * g + i), (max(0.05, 0.55 + 0.45 * min(1.0, k)) * min(1.0, 3 * k), k, 1.0))
        r.sprite("Tongue%d" % (i + 1), kinds[i % 2], way, lambda f, i=i: ((f + 3 * i) // 4) % n, like="Tongue%d" % (i % 2 + 1) if i > 1 else None, glow=True, dense=34)
    for i in range(18):
        b, t0, l = spread(18, (i * 7) % 18, seed + 3), 3 + 3 * (i % 9), int(rnd(i, seed + 4, 46, 74))
        up, far = rnd(i, seed + 5, 2.2, 3.9), rnd(i, seed + 6, 14, 58)

        def go(f, b=b, t0=t0, l=l, up=up, far=far, i=i):
            g = f - t0
            if g < 0 or g > l:
                return None
            p = g / float(l)
            c = b + 1.4 * p + 0.4 * math.sin(0.2 * g + i)
            return np.array((far * out(p, 1.5) * math.cos(c), 24 + up * g * (1 - 0.35 * p), far * out(p, 1.5) * math.sin(c))), q_mul(q_axis("y", 11 * g), q_axis("x", 9 * g)), max(0.03, (1 - p) ** 0.7 * min(1.0, g / 3.0))
        r.block("Spark%d" % (i + 1), ((6, 6, 6), (4, 4, 4), (5, 8, 5))[i % 3], ember(HOT, i % 3, 0.88, 0.34), go, like="Spark%d" % (i % 3 + 1) if i > 2 else None, glow=True)
    return r


def lamplight():
    """A lamp comes on: a star of light, and from then on small lights go round it, as they do on a warm evening."""
    k = E6.Kit("Root", 31)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    star = []
    for q in (0.0, 0.34, 0.67, 1.0):
        a = Art(1.7, 1.7, 26)
        a.cut_star(0, 0, 8, 0.30 + 0.46 * out(q, 1.6), 0.10 * (1 - 0.75 * q), SUN, 0.98 - 0.22 * q, 1.0 - 0.65 * q, 0.4 + 0.15 * q, 1.7, 0.35, 5)
        star.append(a.image())
    for i in range(2):
        flat_pic(k, lift, (0, 0, 0), star, 1.7 * PX, rot=q_axis("y", 45 - 90 * i), name="Star%d" % i)
        if i:
            k.twins = {**getattr(k, "twins", {}), "Star1": "Star0"}
    for i in range(6):
        solid(k, lift, (0, 0, 0), ((8, 8, 8), (6, 6, 6))[i % 2], ember(SUN, i % 2, 0.92, 0.42), name="Fly%d" % i, glow=True, like="Fly%d" % (i % 2) if i > 1 else None)
    k.done()
    n, size = 180, k.by["Star0"].shape

    def flies(t, share=1.0, up=0.0):
        d = {}
        for i in range(6):
            turns = (1, -1, 2, -1, 1, -2)[i]
            a, R = TAU * (t * turns + i / 6.0), 30 + 7 * (i % 3)
            d["Fly%d" % i] = {"pos": (R * math.cos(a) * share, (10 * math.sin(TAU * t * (1 + i % 2) + 1.3 * i) + 6 * (i % 3 - 1)) + up * (0.6 + 0.4 * (i % 3)), R * math.sin(a) * share), "rot": q_axis("y", 360 * t * turns), "big": max(0.02, 0.62 + 0.38 * math.sin(TAU * t * 3 + 2.1 * i))}
        return d

    def on(f):
        q = min(3, f // 5)
        d = flies(f / float(n), out(min(1.0, f / 24.0), 2.0))
        for i in range(6):
            d["Fly%d" % i]["big"] *= min(1.0, (f + 1) / 12.0)
        for i in range(2):
            d["Star%d" % i] = {"seen": f < 20, "uv": (2 - q) * k.by["Star0"].shape.frame_stride()}
        return d

    def loop(f):
        d = flies((f + 36) / float(n))
        for i in range(2):
            d["Star%d" % i] = {"seen": False}
        return d

    def off(f):
        d = flies((f + 36) / float(n), 1.0, 60 * ease(0, 40, f) ** 1.4)
        for i in range(6):
            d["Fly%d" % i]["big"] = max(0.02, d["Fly%d" % i]["big"] * (1 - ease(10, 40, f)))
        for i in range(2):
            d["Star%d" % i] = {"seen": False}
        return d
    return Thing("Lamplight", k, (36, on), (n, loop), (40, off), lamplight.__doc__, tall=0.8, wide=1.2)


def spark(cls):
    """What of a hero burns on while they lie there: a cut stone of their colour that turns over them, a ring of light on the ground, crumbs that rise. When they are raised it goes up and opens."""
    ramp = CLASS[cls][0]
    k = E6.Kit("Root", 41)
    lift = k.joint(k.root, (0, 84, 0), name="Lift")
    solid(k, lift, (0, 0, 0), (17, 17, 17), gem(ramp, 3, -0.08, 0.2), rot=CORNER, name="Gem", glow=True)
    for i in range(4):                                                           # held in four claws of brass
        a = 90 * i + 45
        solid(k, lift, (19 * math.cos(math.radians(a)), 0, 19 * math.sin(math.radians(a))), (4, 20, 4), chunk(BRASS, 5, 0.10), rot=q_mul(q_axis("y", -a), q_axis("z", 14)), name="Claw%d" % i, like="Claw0")
    pics = []
    for q in range(2):
        a = Art(2.1, 2.1, 30)
        d, ang = a.polar()
        m = (np.abs(d - 0.78) < 0.055) & (np.sin(6 * ang + q * 1.2) > -0.55)
        a.lay(m, 0.72, ramp)
        a.lay((np.abs(d - 0.92) < 0.030) & (np.sin(18 * ang) > 0.2), 0.52, ramp)
        for i in range(6):
            b = TAU * (i + 0.5 * q) / 6
            a.lay(a.stroke(0.52 * math.cos(b), 0.52 * math.sin(b), 0.66 * math.cos(b), 0.66 * math.sin(b), 0.045, 0.02), 0.84, ramp)
        a.rim(ramp, 0.04, 1)
        pics.append(a.image())
    flat_pic(k, k.root, (0, 2.0, 0), pics[:1], 2.1 * PX, rot=q_axis("x", -90), name="Ring")
    for i in range(6):
        solid(k, k.root, (0, 0, 0), ((6, 6, 6), (4, 7, 4))[i % 2], ember(ramp, i % 2, 0.86, 0.34), name="Crumb%d" % i, glow=True, like="Crumb%d" % (i % 2) if i > 1 else None)
    k.done()
    n = 150

    def crumbs_(t, burst=0.0):
        d = {}
        for i in range(6):
            p = (t + i / 6.0) % 1.0
            b = TAU * i / 6 + 1.1 * p
            R = 40 + 60 * burst
            d["Crumb%d" % i] = {"pos": (R * math.cos(b), 4 + 92 * p, R * math.sin(b)), "rot": q_axis("y", 200 * p), "big": max(0.02, math.sin(math.pi * p) ** 0.7)}
        return d

    def loop(f):
        t = f / float(n)
        d = crumbs_(t)
        d["Lift"] = {"pos": (0, 5 * math.sin(TAU * t), 0), "rot": q_axis("y", 360 * t)}
        d["Ring"] = {"rot": q_axis("z", 60 * t)}
        return d

    def on(f):
        d = loop(0)
        p = out(min(1.0, f / 26.0), 2.2)
        d["Lift"] = {"pos": (0, -70 * (1 - p), 0), "rot": q_axis("y", 420 * (p - 1)), "big": max(0.02, min(1.0, f / 12.0) * (1 + 0.5 * math.exp(-((f - 16) / 5.0) ** 2)))}
        d["Ring"] = {"rot": q_axis("z", 80 * (p - 1)), "big": max(0.02, 0.3 + 0.7 * p)}
        for i in range(6):
            d["Crumb%d" % i]["big"] = max(0.02, d["Crumb%d" % i]["big"] * ease(16, 36, f))
        return d

    def off(f):
        d = crumbs_(0, ease(0, 26, f))
        d["Lift"] = {"pos": (0, 72 * ease(0, 22, f) ** 1.4, 0), "rot": q_axis("y", 34 * f), "big": max(0.02, (1 + 0.8 * ease(0, 16, f)) * (1 - ease(18, 30, f)))}
        d["Ring"] = {"rot": q_axis("z", 6 * f), "big": max(0.02, (1 + 0.6 * ease(0, 20, f)) * (1 - ease(20, 32, f)))}
        for i in range(6):
            d["Crumb%d" % i]["big"] = max(0.02, d["Crumb%d" % i]["big"] * (1 - ease(14, 32, f)))
        return d
    return Thing("Spark_" + cls, k, (40, on), (n, loop), (34, off), spark.__doc__, tall=1.6, wide=2.0)


def standard_falls():
    """The band's standard when nobody holds it up any more: it shivers, leans, and goes down on its side in the grass; its cloth settles over it."""
    t = standard()
    k = t.kit
    names, highs = ["Cloth%d" % (i + 1) for i in range(4)], [24, 24, 24, 24]

    def lean(f):
        if f < 24:
            return 2.4 * math.sin(0.9 * f) * (f / 24.0)
        p = np.clip((f - 24) / 40.0, 0, 1)
        if p < 1:
            return 2.4 * math.sin(0.9 * f) * (1 - p) + 84 * p ** 2.6
        g = f - 64
        return 84 - 7 * abs(math.sin(0.20 * g)) * math.exp(-g / 11.0)

    def on(f):
        a = lean(f)
        d = waves(names, f / 90.0, 5.0 * (1 - 0.8 * ease(40, 80, f)))
        for i, n in enumerate(names):                                            # it lies on the grass: the cloth falls to the ground's side
            d[n] = {"rot": q_mul(d[n]["rot"], q_axis("z", -(10 - 2 * i) * ease(34, 74, f)))}
        d["Lift"] = {"rot": q_mul(q_axis("y", 24 * ease(24, 64, f)), q_axis("z", -a)), "pos": (0, 5 * ease(40, 64, f), 0)}
        d["Bar"] = {"rot": q_axis("z", 9 * ease(30, 66, f))}
        return d

    def loop(f):
        d = on(140)
        for i, n in enumerate(names):
            d[n] = {"rot": q_mul(d[n]["rot"], q_axis("x", 1.6 * math.sin(TAU * f / 150.0 - 0.8 * i)))}
        return d

    def off(f):
        d = loop(0)
        d["Lift"] = {"rot": d["Lift"]["rot"], "pos": (0, 5 - 46 * ease(4, 40, f), 0)}
        return d
    return Thing("Standard_Falls", k, (140, on), (150, loop), (40, off), standard_falls.__doc__, tall=3.4)


LOST = ("Otto", "Cobb", "Barnaby", "Quince", "Kit", "Hester", "Yarrow", "Amos", "Nell", "Linnet", "Tally")


def given(name):
    """What one of them had lost, given back at the journey's end: it comes up out of a light in the grass, hangs there and turns, small lights going round it. It is the very
    thing that then stands on the shelf at home (lost3), at a block's scale, 32 units: it is stood at more than twice its size."""
    import lost3
    k = E6.Kit("Root", 61)
    lift = k.joint(k.root, (0, 0, 0), name="Lift")
    for i in range(6):
        solid(k, k.root, (0, 0, 0), ((4, 4, 4), (3, 3, 3))[i % 2], ember(SUN, i % 2, 0.92, 0.42), name="Fly%d" % i, glow=True, like="Fly%d" % (i % 2) if i > 1 else None)
    k.done()
    lift.add(lost3.THINGS[name]())                                               # (painted by its own hand already)
    n, high = 200, 25

    def flies(t, share=1.0):
        d = {}
        for i in range(6):
            turns = (1, -1, 1, -1, 2, -2)[i]
            a, R = TAU * (t * turns + i / 6.0), (19 + 3 * (i % 3)) * share
            d["Fly%d" % i] = {"pos": (R * math.cos(a), high + 11 + 9 * math.sin(TAU * t * (1 + i % 2) + 1.3 * i), R * math.sin(a)), "rot": q_axis("y", 360 * t * turns), "big": max(0.02, 0.66 + 0.34 * math.sin(TAU * t * 3 + 2.1 * i))}
        return d

    def on(f):
        p = out(min(1.0, f / 40.0), 2.6)
        d = flies(f / float(n), max(0.05, out(min(1.0, f / 46.0), 1.6)))
        for i in range(6):
            d["Fly%d" % i]["big"] *= min(1.0, (f + 1) / 18.0)
        d["Lift"] = {"pos": (0, -36 + (36 + high) * p + 2.5 * math.sin(math.pi * p) * (f < 40), 0), "rot": q_axis("y", -560 * (1 - out(min(1.0, f / 60.0), 2.0)))}
        return d

    def loop(f):
        t = f / float(n)
        d = flies(t + 60 / float(n))
        d["Lift"] = {"pos": (0, high + 1.6 * math.sin(TAU * t), 0), "rot": q_axis("y", 360 * t)}
        return d

    def off(f):
        d = flies((f + 60) / float(n), 1.0 - 0.9 * ease(0, 30, f))
        for i in range(6):
            d["Fly%d" % i]["big"] = max(0.02, d["Fly%d" % i]["big"] * (1 - ease(12, 34, f)))
        d["Lift"] = {"pos": (0, high - (high + 38) * ease(2, 32, f) ** 1.5, 0), "rot": q_axis("y", 200 * ease(0, 34, f))}
        return d
    return Thing("Lost_" + name, k, (60, on), (n, loop), (36, off), given.__doc__, tall=1.5, wide=1.0)


GATE_THINGS = {**{"Lost_" + n: (lambda n=n: given(n)) for n in LOST}, **{"Gate_" + n: (lambda n=n: gate(n)) for n in GATES}, **{"Way_" + n: (lambda n=n: way(n)) for n in GATES if n != "Woods"}, "Lamplight": lamplight, "Standard_Falls": standard_falls, **{"Spark_" + c: (lambda c=c: spark(c)) for c in ("Mage", "Warrior", "Healer", "Tank", "Ranger")}}


THINGS = {"Standard": standard, **EMBLEMS, **GATE_THINGS, "Great_Die": great_die, **{"Great_" + c: (lambda c=c: planted(c)) for c in ("Mage", "Warrior", "Healer", "Tank", "Ranger")}, "Trophy_Tusk": tusk, "Trophy_Bell": bell, "Trophy_Eye": eye, "Trophy_Fist": fist, "Trophy_Crown": helm,
          "Trophy_Rose": briar, "Trophy_Heart": heart_of_steel, "Trophy_Claws": claws, "Loot_Coin": loot_coin, "Loot_Potion": loot_potion, "Loot_Bread": loot_bread, "Loot_Die": loot_die, "Loot_Find": loot_find}
PLAYS = {"Glory": glory, "Glory_Great": lambda: glory("Glory_Great", None, 210, 150, 13, 2.1, 16, 46, False, 220.0), "Sun_Opens": sun_opens, "Slam": slam, "Fire_Wakes": fire_wakes, **ENTERS, **{"Level_" + c: (lambda c=c: level(c)) for c in CLASS}, **{"Gather_" + e.capitalize(): (lambda e=e: gather(e)) for e in ELEMENTS}}


def more():
    """What the bosses' falls, their halves and the lands' farewells need is drawn in falls6.py (it builds on this module, so it is taken in when it is asked for)."""
    import falls6
    import things6                                                              # the treasure's chests, their lights, what they hold for the base
    PLAYS.update(falls6.PLAYS)
    THINGS.update(falls6.THINGS)
    THINGS.update(things6.PIECES)
    LIGHTS.update(things6.LIGHTS)
    AGAIN.update({w: w for w in things6.words()})


def stays(t):
    """Whether it is a thing that stands (a Thing), whichever copy of this file made it."""
    return type(t).__name__ == "Thing"


# ------------------------------------------------------------------------------------------------ the pack's files
LIGHTS = {"Trophy_Heart": {"Color": "#410", "Radius": 2}, "Trophy_Crown": {"Color": "#213", "Radius": 2}, "Trophy_Eye": {"Color": "#314", "Radius": 2}}     # what burns or shines by itself throws a light of its own (a camp by night). A colour's
#          digits are levels from 0 to 15 and a level fades by one a block: with a red of 12 a whole camp and the faces in it were red (Angel's game, Dec 25), with 4 it is the ground about it
ABOUT = ("What stands in the world in the moments between the blows (stage/Pieces, world/PieceCue). Written by design/render/moments6.py; never by hand. pieces, by word: model, a model asset of the "
         "pack; on, loop, off: the lengths of its three clips, ms, for what stays (idle, goes: their names where they are others); ms: the length of Play, for what happens once; tall, wide: blocks. grows: what a hero shows as they gain a level "
         "(level and their class) or as a spell of theirs becomes another (its name): at, ms from its beginning; piece; where on them (feet, hand, arm, over, chest, before, side, other side, head); off: so far "
         "from there, ahead, to their left and up, blocks; turn: degrees its painted side is turned away from the eye; size; ms: how long it stays, for what stays.")


def ms_of(frames):
    return int(round(frames * 1000 / 60.0))


def bounds(model, clips):
    """How tall and how wide it is when it stands (On's end), or at its largest (Play), blocks."""
    m = F3.Model(model, np.zeros((8, 8, 4), np.uint8), clips)
    if "Loop" in clips:
        v = m.faces(m.pose("Loop", 0))[0].reshape(-1, 3)
        return float(v[:, 1].max()) / PX, 2 * float(np.abs(v[:, [0, 2]]).max()) / PX
    n = clips["Play"]["duration"]
    tall = wide = 0.0
    for f in range(0, n, 6):
        v = m.faces(m.pose("Play", f * 1000 / 60.0, loops=False))[0]
        if len(v):
            v = v.reshape(-1, 3)
            tall, wide = max(tall, float(v[:, 1].max()) / PX), max(wide, 2 * float(np.abs(v[:, [0, 2]]).max()) / PX)
    return tall, wide


def export(only=()):
    """Every thing and every play, into the pack, and rpg/pieces.json."""
    more()
    path = os.path.join(RPG, "pieces.json")
    rows = json.load(open(path))["pieces"] if only and os.path.exists(path) else {}
    rows = {w: r for w, r in rows.items() if w in THINGS or w in PLAYS}          # (what is no longer made here is no longer named)
    for word, make in list(THINGS.items()) + list(PLAYS.items()):
        if only and word not in only:
            continue
        t = make()
        if stays(t):
            model, atlas, clips, n = t.build()
        else:
            model, atlas, clip, n = t.finish() if (type(t).__name__ == "Gift") else t.build()
            clips = {"Play": clip}
        assert n <= 64 and max(atlas.shape[:2]) <= 512, (word, n, atlas.shape)
        tall, wide = bounds(model, clips)
        w, h = round(min(6.0, wide) / 2 + 0.1, 2), round(min(6.0, tall) + 0.1, 2)
        P.write_model("Moment_" + word, "Rpg_Moment_" + word, model, atlas, clips, "Moment_" + word, {"Min": {"X": -w, "Y": 0.0, "Z": -w}, "Max": {"X": w, "Y": max(0.5, h), "Z": w}}, loops=("Loop",) + tuple(n for n, c in getattr(t, "more", {}).items() if c[2]))
        if word in LIGHTS:
            at = os.path.join(P.REPO, "assets", "Server", "Models", "Rpg_Moment_%s.json" % word)
            asset = json.load(open(at))
            asset["Light"] = LIGHTS[word]
            with open(at, "w") as f:
                json.dump(asset, f, indent=2)
                f.write("\n")
        row = {"model": "Rpg_Moment_" + word}
        if stays(t):
            row.update(on=ms_of(clips["On"]["duration"]), loop=ms_of(clips["Loop"]["duration"]), off=ms_of(clips["Off"]["duration"]))
            if getattr(t, "more", None):                                          # clips beside those three, by name: their lengths
                row["more"] = {n: ms_of(clips[n]["duration"]) for n in t.more}
        else:
            row.update(ms=ms_of(clips["Play"]["duration"]))
        row.update(tall=round(tall, 2), wide=round(wide, 2))
        rows[word] = row
        print("%-16s %2d nodes, texture %s, %s" % (word, n, atlas.shape[1::-1], {k: v["duration"] for k, v in clips.items()}))
    with open(path, "w") as f:
        f.write('{\n "about": %s,\n "pieces": {\n' % json.dumps(ABOUT))
        rows.update(again())
        f.write(",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in rows.items()))
        f.write("\n },\n \"grows\": {\n")
        f.write(",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in grows().items()))
        f.write("\n }\n}\n")



# ------------------------------------------------------------------------------------------------ the ninety-two
# what of the pack is shown again as it will be in a fight: a word -> its model, and which of its loops
AGAIN = {"Hawk": "Guest_Fire_Hawk", "Great_Shield": "Guest_Great_Shield:3", "Standing_Arrows": "Guest_Standing_Arrows:6", "Sun": "Guest_Sun", "Firefly": "Guest_Firefly", "Banner": "Guest_Banner", "Rock": "Shot_Rock",
         "Lava_Wolf": "Guest_Lava_Wolf", "Die": "Worn_Die:20", "Pins": "Worn_Pins:4", "Fists": "Worn_Fists:3", "Stoneskin": "Worn_Stoneskin:4",
         "Plates": "Worn_Plates:3", "Burn": "Worn_Burn", "Frozen": "Worn_Frozen", "Lantern": "Worn_Lantern", "Coin": "Worn_Coin", "Target": "Worn_Target:3", "Mist": "Worn_Mist",
         "Trail": "Worn_Trail", "Copper": "Worn_Copper", "Bomb": "Worn_Bomb:3", "Buffet": "Worn_Buffet", "Cracked_Die": "Worn_Cracked_Die",
         "Petals": "Worn_Petals", "Dizzy": "Worn_Dizzy", "Hearth": "Worn_Hearth", "Deep_Burn": "Worn_Deep_Burn", "Spear": "Worn_Spear", "Paw": "Worn_Marked",
         "Undo": "Prop_Undo", "Sidestep": "Prop_Sidestep", "Quake": "Prop_Quake", "Taunt": "Prop_Taunt", "Edge": "Prop_Edge", "Bile": "Prop_Bile_Splash", "Bile_Gathers": "Prop_Bile_Gathers",
         # what the evolutions' own lane made (last6.py)
         "Wasp": "Shot_Wasp", "Coin_Sun": "Shot_Heads", "Coin_Flame": "Shot_Tails", "Boulder": "Shot_Boulder", "Splinter": "Shot_Splinter", "Barb": "Shot_Harpoon", "Boomerang": "Shot_Boomerang",
         "Ice_Breaks": "Prop_Ice_Breaks", "Geyser": "Prop_Geyser", "Steel_Whirl": "Prop_Steel_Whirl", "Cross_X": "Prop_Cross_X", "War_Horn": "Prop_War_Horn", "Sky_Bolt": "Prop_Sky_Bolt", "Five_Wounds": "Prop_Old_Wounds",
         "Horned_Shade": "Prop_Dread", "Sun_Falls": "Prop_Sun_Falls", "Ripple": "Prop_Ripple", "Ram_Head": "Prop_Ram_Head", "Earth_Rolls": "Prop_Earth_Rolls", "Slab_Tips": "Prop_Slab_Tips", "Wall_Falls": "Prop_Wall_Falls", "Red_Mend": "Prop_Mend_Blood",
         "Glass": "Guest_Glass:2", "Ash_Cloud": "Guest_Ash_Cloud", "Maw": "Guest_Maw", "Scales": "Guest_Scales", "Sunflowers": "Guest_Sunflowers", "Stone_Faces": "Guest_Stone_Faces", "Briars": "Guest_Briars", "Bait": "Guest_Bait",
         "Moon": "Guest_Moon", "Arrow_Sky": "Guest_Arrow_Sky", "Band_Die": "Guest_Great_Die:20", "Menhir": "Worn_Menhir", "Stone_Hands": "Worn_Stone_Hands", "Captured_Bolt": "Worn_Captured_Bolt",
         "Hourglass": "Worn_Hourglass:3", "Water_Shield": "Worn_Soak:3", "Lion": "Worn_Lion", "Red_Rag": "Worn_Red_Rag", "Jester_Cap": "Worn_Jester_Cap", "Magnet": "Worn_Magnet", "Snail": "Worn_Snail", "Sun_Heart": "Worn_Heart"}
# an evolution: what gathers, and then each thing that is there: (word, where on them, size) or (word, where, size, (ahead, left, up))
FORMS = {
    # the Mage
    "Meteor": ("fire", ("Rock", "over", 1.35, (0, 0, 0.35), -52)), "Ember Swarm": ("fire", ("Wasp", "over", 0.55, (0, 0.62, 0.05), 55), ("Wasp", "over", 0.45, (0, -0.55, -0.05), -40), ("Wasp", "over", 0.6, (0.2, 0.0, 0.42), 48)), "Fire Hawk": ("fire", ("Hawk", "arm", 0.85)),
    "Ice Coffin": ("ice", ("Frozen", "feet", 1.05)), "Black Ice": ("ice", ("Is_Black_Ice", "feet", 1.0)), "Splinterfrost": ("ice", ("Splinter", "over", 0.75, (0, 0.5, 0.1)), ("Splinter", "over", 0.75, (0, -0.5, 0.1)), ("Ice_Breaks", "before", 0.75)),
    "Slow Fuse": ("fire", ("Bomb", "over", 1.35)), "Up in Flames": ("fire", ("Geyser", "side", 0.8), ("Geyser", "other side", 0.8), ("Geyser", "before", 0.9)), "Heads or Tails": ("fire", ("Coin_Sun", "over", 0.95, (0, 0.6, 0)), ("Coin_Flame", "over", 0.95, (0, -0.6, 0))),
    "Obsidian Wall": ("fire", ("Glass", "before", 0.85, (0.35, 0, 0.9))), "Ashfall": ("fire", ("Ash_Cloud", "over", 2.0, (0, 0, -0.55))), "Lava Wolf": ("fire", ("Lava_Wolf", "side", 1.0, (0.15, -0.35, 0))),
    "Landslide": ("earth", ("Boulder", "over", 1.1, (0, 0.6, 0.0)), ("Boulder", "over", 0.9, (0, -0.65, 0.15)), ("Quake", "feet", 0.7)), "Standing Stones": ("earth", ("Menhir", "side", 1.0), ("Menhir", "other side", 1.0, (0, -0.62, 0))), "Stone Fists": ("earth", ("Stone_Hands", "chest", 1.0)),
    "Sinkhole": ("void", ("Is_Pit", "feet", 0.70, (0.45, 0, 0))), "Hungry Dark": ("void", ("Maw", "before", 0.75, (0.45, 0, 0))), "Weightless": ("void", ("Is_Floating", "over", 1.0)),
    "Endless Fire": ("fire", ("Deep_Burn", "feet", 1.0)), "Home Fire": ("fire", ("Hearth", "over", 1.5)), "Ablaze": ("fire", ("Burn", "before", 1.15), ("Is_Embers", "over", 1.0)),
    # the Warrior
    "Avalanche": ("earth", ("Boulder", "over", 1.2, (0, 0.55, 0.0)), ("Boulder", "over", 0.95, (0, -0.6, 0.35)), ("Quake", "feet", 0.7)), "Coiled Blow": ("steel", ("Is_Coil", "over", 0.72, (0, 0, -0.12)), ("Die", "over", 0.62, (0, 0, 0.68))), "Rodeo": ("steel", ("Dizzy", "over", 1.7)),
    "Whirlwind": ("wind", ("Steel_Whirl", "feet", 0.9)), "Red Harvest": ("steel", ("Petals", "over", 1.6), ("Red_Mend", "feet", 1.0)), "Cross Cut": ("steel", ("Cross_X", "feet", 0.62, (0.55, 0, 0.35))),
    "Clash": ("storm", ("Die", "over", 0.9, (0, 0.6, 0)), ("Die", "over", 0.9, (0, -0.6, 0)), ("Edge", "feet", 1.0)), "Broken Die": ("earth", ("Cracked_Die", "over", 1.3)), "Breaking Point": ("arcane", ("Is_Five", "over", 1.1)),
    "War Banner": ("light", ("Banner", "side", 1.0)), "Battle Cry": ("fire", ("War_Horn", "feet", 0.9)), "One Die": ("light", ("Band_Die", "over", 1.5)),
    "Thunderclap": ("storm", ("Sky_Bolt", "side", 0.6), ("Sky_Bolt", "other side", 0.6), ("Quake", "before", 0.55)), "Stolen Thunder": ("storm", ("Captured_Bolt", "over", 1.6)), "Crackplate": ("storm", ("Plates", "over", 1.4)),
    "Trophy": ("void", ("Trophy_Claws", "before", 0.55), ("Coin", "over", 1.1)), "Old Wounds": ("void", ("Five_Wounds", "feet", 0.62, (0.55, 0, 0.3))), "Dread": ("void", ("Horned_Shade", "feet", 0.8, (-0.9, 0, 0))),
    # the Healer
    "Firefly": ("light", ("Firefly", "over", 1.6)), "High Hopes": ("mend", ("Die", "over", 1.5)), "Undo": ("mend", ("Undo", "feet", 1.0), ("Hourglass", "over", 0.9)),
    "Change of Heart": ("light", ("Sun_Heart", "over", 1.3)), "Lantern": ("light", ("Lantern", "over", 1.4)), "Reckoning": ("light", ("Sun_Falls", "feet", 0.8, (-1.35, 0, 0))),
    "Even Hands": ("mend", ("Scales", "over", 1.7)), "Ripple": ("mend", ("Ripple", "feet", 0.45)), "Sunny Spot": ("mend", ("Sunflowers", "side", 0.8), ("Sunflowers", "other side", 0.7), ("Sun_Opens", "feet", 0.8)),
    "Not Yet": ("light", ("Hourglass", "over", 1.6)), "Soak": ("light", ("Water_Shield", "feet", 1.05)), "Brave Face": ("light", ("Lion", "head", 1.0)),
    "Truce": ("light", ("Is_Bloom", "over", 1.1)), "Veil": ("light", ("Mist", "feet", 1.0)), "Shared Burden": ("light", ("Is_Links", "over", 1.1)),
    "Undying Light": ("light", ("Sun", "over", 1.8)), "New Friend": ("light", ("Is_Heart", "over", 1.25)), "Noon": ("light", ("Sun_Falls", "side", 0.6), ("Sun_Falls", "other side", 0.6), ("Sun", "over", 1.4)),
    # the Tank
    "Battering Ram": ("steel", ("Ram_Head", "feet", 0.72, (0.45, 0, 0.05), -35)), "Body Shield": ("steel", ("Great_Shield", "before", 0.72)), "Shield Throw": ("steel", ("Great_Shield", "over", 1.7), ("Buffet", "feet", 1.0)),
    "Red Rag": ("fire", ("Red_Rag", "over", 1.7)), "Laughing Stock": ("light", ("Jester_Cap", "over", 1.6), ("Taunt", "feet", 1.0)), "Leap Behind": ("wind", ("Sidestep", "feet", 1.0)),
    "Beat That": ("steel", ("Die", "over", 1.6)), "Living Stone": ("earth", ("Stoneskin", "feet", 1.0)), "Wide Shield": ("steel", ("Great_Shield", "before", 0.9)),
    "Tremor": ("earth", ("Earth_Rolls", "feet", 0.42, (0.9, -1.2, 0))), "Upheaval": ("earth", ("Slab_Tips", "side", 0.75, (0.1, -0.3, 0))), "Broken Ground": ("earth", ("Quake", "feet", 0.9), ("Is_Boulders", "over", 0.8)),
    "Unbroken Line": ("earth", ("Stone_Faces", "before", 0.72, (0.25, 0, 0), -90)), "Answer in Kind": ("earth", ("Briars", "before", 0.72, (0.25, 0, 0), -90)), "Through Me": ("steel", ("Is_Bricks", "before", 0.72, (0.3, 0, 0)), ("Magnet", "over", 1.8)),
    "Fortress": ("earth", ("Is_Tower", "side", 0.95, (-0.5, -0.5, 0))), "Falling Wall": ("earth", ("Wall_Falls", "before", 0.6, (0.9, 0, 0), -90)), "Giant": ("earth", ("Fists", "over", 2.0), ("Quake", "feet", 0.7)),
    # the Ranger
    "Bullseye": ("wind", ("Target", "over", 1.6)), "Long Shot": ("wind", ("Is_Arrows", "over", 1.0)), "Ricochet": ("storm", ("Is_Arrows", "over", 1.1)),
    "Harpoon": ("steel", ("Barb", "over", 0.62, (0, 0, 0), 72)), "Pitfall": ("earth", ("Is_Pit", "feet", 0.62, (0.45, 0, 0)), ("Bait", "before", 0.8, (0.45, 0, 0))), "Dead Last": ("steel", ("Snail", "over", 1.6)),
    "Long Rain": ("wind", ("Standing_Arrows", "before", 0.8)), "Borrowed Fire": ("arcane", ("Is_Five", "over", 1.1)), "Pincushion": ("wind", ("Pins", "over", 1.6)),
    "Pack Hunt": ("wind", ("Paw", "over", 1.4)), "Blood Trail": ("void", ("Trail", "before", 1.0)), "Bounty": ("light", ("Coin", "over", 1.4)),
    "There and Back": ("wind", ("Boomerang", "over", 1.5)), "Skewer": ("steel", ("Spear", "over", 1.9)), "Stormshaft": ("storm", ("Sky_Bolt", "other side", 0.6), ("Copper", "over", 1.4)),
    "Night Watch": ("void", ("Moon", "over", 1.9)), "Every Arrow": ("light", ("Arrow_Sky", "over", 2.4, (0, 0, 0.5)))}
SHOWN_AT, STAYS = 880, 1420                     # when what it is now is there, and how long before it goes, ms


def again():
    """The rows of what the pack has already, their lengths read from its files."""
    rows = {}
    for word, what in AGAIN.items():
        name, _c, n = what.partition(":")
        asset = json.load(open(os.path.join(P.REPO, "assets", "Server", "Models", "Rpg_%s.json" % name)))
        sets = asset["AnimationSets"]
        long_ = lambda c: ms_of(json.load(open(os.path.join(P.REPO, "assets", "Common", sets[c]["Animations"][0]["Animation"])))["duration"]) if c in sets else 0
        row = {"model": "Rpg_" + name}
        if "Play" in sets:
            row["ms"] = long_("Play")
        else:
            idle = "Fly" if "Fly" in sets and "Loop" + n not in sets else "Loop" + n        # (a shot is always on its way)
            assert idle in sets, (word, idle, list(sets))
            row.update(on=long_("On"), loop=long_(idle), off=long_("Off") or long_("Break"))
            if idle != "Loop":
                row["idle"] = idle
            if "Off" not in sets and "Break" in sets:
                row["goes"] = "Break"
        rows[word] = dict(row, tall=1.5, wide=1.5)
    return rows


def hung(word, where, size):
    """What the pack has already was made to hang on a body in a fight, each at its own height over its floor. Here its middle is what is placed (over them, in the hand), or its
    foot (before them, beside them); over them its size is how large its larger side is to be, blocks. Returns (size, how far to move it: ahead, left, up)."""
    name, _c, n = AGAIN[word].partition(":")
    m = F3.Model.pack("Rpg_" + name)
    clip = "Play" if "Play" in m.clips else "Fly" if "Loop" + n not in m.clips else "Loop" + n
    v = np.concatenate([m.faces(m.pose(clip, t, loops=clip != "Play"))[0].reshape(-1, 3) for t in (200, 700)]) / PX
    lo, hi = np.percentile(v, 2, axis=0), np.percentile(v, 98, axis=0)
    if where == "over":
        k = size / float(max(hi[0] - lo[0], hi[1] - lo[1]))
        mid = (lo + hi) / 2 * k
        return round(k, 3), (-mid[2], -mid[0], -mid[1])
    if where in ("before", "side", "other side"):
        return size, (0.0, 0.0, -max(0.0, float(lo[1])) * size)
    return size, (0.0, 0.0, 0.0)


def grows():
    out_ = {"level " + c: [{"at": 0, "piece": "Level_" + c, "where": "feet"}] for c in CLASS}
    of = json.load(open(os.path.join(RPG, "forms.json")))["forms"]
    assert set(of) == set(FORMS), set(of) ^ set(FORMS)
    for form, (el, *things) in FORMS.items():
        rows = [{"at": 0, "piece": "Gather_" + el.capitalize(), "where": "feet"}]
        for i, t in enumerate(things):
            size, off = hung(t[0], t[1], t[2]) if t[0] in AGAIN else (t[2], (0, 0, 0))
            off = [round(float(a + b), 2) + 0.0 for a, b in zip(off, t[3] if len(t) > 3 else (0, 0, 0))]
            row = {"at": SHOWN_AT + 90 * i, "piece": t[0], "where": t[1], "size": size, "ms": STAYS}
            if any(off):
                row["off"] = off
            if len(t) > 4:
                row["turn"] = t[4]
            rows.append(row)
        out_[form] = rows
    return out_


# ------------------------------------------------------------------------------------------------ looked at
_FLOOR = {}


def lawn(kind="meadow"):
    import reel6
    if kind not in _FLOOR:
        _FLOOR[kind] = reel6.Ground(kind)
    return _FLOOR[kind]


def model_of(word):
    """A thing or a play as fast3 draws it, made now: nothing is written."""
    more()
    if word in THINGS:
        t = THINGS[word]()
        m, atlas, clips, n = t.build()
    else:
        t = PLAYS[word]()
        out_ = t.finish() if (type(t).__name__ == "Gift") else t.build()
        m, atlas, clips, n = out_[0], out_[1], {"Play": out_[2]}, out_[3]
    keys_ = sum(len(v) for c in clips.values() for tr in c["nodeAnimations"].values() for v in tr.values())
    print("%-16s %2d nodes, texture %s, %s frames, %d keys" % (word, n, atlas.shape[1::-1], {k: c["duration"] for k, c in clips.items()}, keys_))
    fm = F3.Model(m, atlas, clips)
    fm.asset = {}
    return fm


def look(words, path, frames=None, size=(330, 360), eye=(0.9, 1.9, 5.2), at=(0, 1.35, 0), fov=40, ground="meadow", cols=6, hour=12):
    """Each in its moments, from as near as these scenes see it, one of the band beside it for its size."""
    import band6 as N
    rows = []
    for word in words:
        m = model_of(word)
        if "Play" in m.clips:
            n = m.clips["Play"]["duration"]
            shots = [("Play", f) for f in (frames or [round(n * k) for k in (0.03, 0.10, 0.20, 0.34, 0.55, 0.80)])]
        else:
            shots = [("On", 3), ("On", 9), ("On", 16), ("On", 30), ("Loop", 40), ("Off", 14)]
        for clip, f in shots:
            s = F3.Scene()
            lawn(ground).put(s, [], (-5, 5, -7, 3))
            s.add(m, m.pose(clip, f * 1000 / 60.0, loops=False), F3.turned(0), 1.0, (0, 0.02, 0))
            N.stand(s, "Hester", 1, (1.35, 0, -0.3), 0, 0, lambda b: {}) if False else None
            rows.append((word, clip, f, s.picture(eye, at, fov, size, 2, F3.light(hour))))
    board = Image.new("RGB", (size[0] * cols, size[1] * -(-len(rows) // cols)), (17, 19, 26))
    pen = ImageDraw.Draw(board)
    for i, (word, clip, f, im) in enumerate(rows):
        x, y = i % cols * size[0], i // cols * size[1]
        board.paste(Image.fromarray(im), (x, y))
        pen.text((x + 6, y + 4), "%s %s %d" % (word, clip, f), fill=(14, 18, 30), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13))
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    if a[:1] == ["look"]:
        look(a[1].split(","), a[2] if len(a) > 2 else OUT + "moments6.png", [int(v) for v in a[3].split(",")] if len(a) > 3 else None)
    elif a[:1] == ["export"]:
        export(a[1].split(",") if len(a) > 1 else ())
