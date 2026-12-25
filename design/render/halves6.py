"""What a boss wears from its half on, and what marks an elite (Dec 24, 2026, fourth round): each boss's second act has one sign of its own, begun by its entrance and
ended by its fall (falls6.py): the Brute's belly shows light in its seams, the Chieftain's crown sits crooked, the Golem has lost a plate. Most of them strike twice a
turn from there on, so what comes on them strikes, beats or kicks twice as it comes.

    python3 halves6.py look [word,...] [out.png] [frames]        python3 halves6.py export

All of it is worn (rpg/worn.json, stage/Wear.java) under the words "boss ..." and "elite ...". A boss's thing is "whole": it is drawn in blocks for that boss's own box
(tall: how high the body is that it was drawn for), stands at its feet and looks where it looks (+Z its front, X its sides). An elite's is worn at the feet, turned to the
fight's eye, and grows with the body. Clips: On (its large moment), Loop, Off.
"""
import json
import math
import os
import sys

import numpy as np

import blocky as B
import gear6 as E6
import moments6 as M
from blocky import q_axis, q_mul
from blowkit6 import *                          # noqa: F401,F403
from falls6 import LIT, SICK, clamp, crown_of_tusks, mossed
from moments6 import BRASS, CRIMSON, GREEN, IVORY, PEARL, VIOLET, Thing, eyeball, quivers, rooted, shaken, solid

SILVER = tones("#1c1e38", "#474d70", "#8089aa", "#b7c1d6", "#e2e9f2", "#ffffff", "#ffffff")
SPROUT = tones("#0f2a14", "#1f5a22", "#3f9a2c", "#7ccf3e", "#c2f06a", "#f2ffc0", "#ffffff")
WIND = tones("#12343c", "#1f6670", "#3fa7a8", "#86dcd0", "#c8f6ea", "#ffffff", "#ffffff")


def flies(at, vel, t0, life, spin, seed, floor=5.0, grav=0.34, shrink=12):
    """Struck off something: where it is at a frame, as a move from where it sat (pos), a turn (rot), a size (big) and whether it is there."""
    at, vel = np.array(at, float), np.array(vel, float)
    ax = ("x", "y", "z")[seed % 3]

    def how(f):
        g = f - t0
        if g < 0:
            return {"seen": True, "pos": (0, 0, 0), "big": 1.0}
        if g > life:
            return {"seen": False}
        p, v, down = at.copy(), vel.copy(), 0
        for _ in range(int(g)):
            v[1] -= grav
            p += v
            if p[1] < floor:
                p[1], v[1], down = floor, -0.34 * v[1] if abs(v[1]) > 1.4 else 0.0, down + 1
                v[0] *= 0.55
                v[2] *= 0.55
        turned_ = spin * min(g, 34) * (1 - 0.35 * clamp((g - 20) / 14.0))
        return {"seen": True, "pos": tuple(p - at), "rot": q_mul(q_axis(ax, turned_), q_axis("y", 0.4 * turned_)), "big": max(0.03, 1 - ease(life - shrink, life, g))}
    return how


def sized(k, name, s, d):
    """d (node -> its moves) with everything under a joint s times as large, about that joint: a stretch in the game is a shape's own and goes to nobody it carries."""
    def walk(n):
        for c in n.children:
            own = d.setdefault(c.name, {})
            piv, pos = np.array(c.pivot, float), np.array(own.get("pos", (0, 0, 0)), float)
            off = np.array(c.shape.offset, float) if c.shape is not None and c.shape.offset is not None else np.zeros(3)
            turned_ = np.array(M.q_rot_(q_mul(c.rot, own["rot"]) if "rot" in own else c.rot, off))
            own["pos"] = tuple(piv * (s - 1) + pos * s + turned_ * (s - 1))
            if c.shape is not None and c.shape.kind != "none":
                b = own.get("big", 1.0)
                own["big"] = tuple(s * v for v in (b if not np.isscalar(b) else (b,) * 3))
            walk(c)
    walk(k.by[name] if name in k.by else k.root)
    return d


def shapes(k, name=None):
    """The names of the blocks under a joint (all of them without one)."""
    out_ = []

    def walk(n):
        for c in n.children:
            if c.shape is not None and c.shape.kind != "none":
                out_.append(c.name)
            walk(c)
    walk(k.by[name] if name else k.root)
    return out_


def unseen(k, name=None):
    return {n: {"seen": False} for n in shapes(k, name)}


# ------------------------------------------------------------------------------------------------ the eight
def belly():
    """The Brute's belly has swollen till its seams stand open: light shows in them, and whatever is alive in there kicks, left, right. It is as large as his fall finds it."""
    k = E6.Kit("Root", 31)
    s = 0.62
    b = k.joint(k.root, (0, 72, 34), name="Lift")
    for i, (n, size, off, tilt) in enumerate((("Mid", (46, 42, 34), (0, 0, 0), 0), ("Left", (32, 30, 28), (-21, -4, 5), 14), ("Right", (32, 30, 28), (21, -6, 5), -12), ("Low", (36, 26, 26), (3, -21, 7), 4), ("High", (28, 22, 24), (-2, 20, 4), -6))):
        solid(k, b, tuple(s * v for v in off), tuple(int(round(s * v)) for v in size), chunk(SICK, 3001 + i, -0.10 - 0.04 * (i == 3), 0.05, 0.12, 0.20, LIT, 0.03), rot=q_axis("z", tilt), name=n)
    seams = ((-10.5, 3, 15.5, 20, 21), (10.5, 1, 15.5, -17, 21), (1, -8.5, 16.5, 84, 25), (-1, 9.5, 14.0, 97, 20), (-17, -12, 15.0, 58, 12), (18, -13, 15.0, -52, 12))
    for i, (x, y, z, a, long_) in enumerate(seams):
        solid(k, b, (x, y, z), (4, long_, 3), ember(LIT, 40 + i, 0.70, 0.10), rot=q_axis("z", a), name="Seam%d" % i, glow=True)
    drops = {}
    for i in range(8):
        left = i < 4
        n = "Drop%d" % i
        solid(k, k.root, (-18 if left else 18, 74, 54), ((7, 7, 7), (5, 9, 5))[i % 2], ember(LIT, 50, 0.74, 0.16), name=n, glow=True, like="Drop%d" % (i % 2) if i > 1 else None)
        drops[n] = flies((-18 if left else 18, 74, 54), ((-1 if left else 1) * (1.2 + 0.9 * (i % 4)), 2.6 + 0.8 * (i % 3), 1.0 + 0.5 * (i % 2)), (17 if left else 39) + i % 2, 30, 14, i, 3.0)
    k.done()

    def kicks(l, r, big):
        d = {"Lift": {"rot": q_axis("z", 5 * (l - r))},
             "Left": {"pos": (-13 * l, 3 * l, 12 * l), "big": 1 + 0.42 * l}, "Right": {"pos": (13 * r, 3 * r, 12 * r), "big": 1 + 0.42 * r}}
        for i in range(len(seams)):
            d["Seam%d" % i] = {"big": (1 + 1.1 * max(l, r) * (0.5 + 0.5 * (i % 2 == (l < r))), 1 + 0.35 * max(l, r), 1.0)}
        return sized(k, "Lift", big, d)

    def on(f):
        d = kicks(bump(16, 32, f), bump(38, 54, f), (0.30 + 0.70 * out(clamp(f / 9.0), 2.4)) * (1 + 0.34 * ease(8, 16, f) * (1 - ease(54, 72, f))))
        for n, how in drops.items():
            g = how(f)
            d[n] = g if f >= (17 if int(n[4:]) < 4 else 39) else {"seen": False}
        return d

    def loop(f):
        d = kicks(0.34 * bump(62, 76, f), 0.34 * bump(80, 94, f), 1 + 0.03 * math.sin(TAU * f / 60.0))
        d.update({n: {"seen": False} for n in drops})
        return d
    return Thing("Worn_Boss_Belly", k, (84, on), (120, loop), (18, lambda f: {**kicks(0, 0, max(0.03, 1 - ease(0, 18, f))), **{n: {"seen": False} for n in drops}}), belly.__doc__)


def _crown(k, parent):
    """The crown of the fall (falls6.crown_of_tusks), one of its tusks broken off short."""
    for i, part in enumerate(crown_of_tusks(3101)):
        size, paint, off, rot = part[:4]
        if i == 11:
            continue
        if i == 10:
            size, off = (9, 13, 8), tuple(np.array(off) - np.array(M.q_rot_(rot, (0, 6, 0))))
        solid(k, parent, off, size, paint, rot=rot, name="Cr%d" % i, glow=len(part) > 4)


LIES, HEAD = np.array((-34.0, 15.0, 74.0)), np.array((3.0, 152.0, 16.0))


def crown_down():
    """The blow that brought the Chieftain to his knees has struck the crown from his head: it turns over twice, rings on the ground before him and lies there, one tusk
    broken, and shines: as long as it lies there every hit on him is critical."""
    k = E6.Kit("Root", 32)
    c = k.joint(k.root, tuple(LIES), q_mul(q_axis("z", 20), q_axis("x", 12)), name="Lift")
    _crown(k, c)
    glint = k.joint(k.root, tuple(LIES + np.array((14, 40, 20))), name="Glint")
    for i, a in enumerate((0, 90, 45, 135)):
        solid(k, glint, (0, 0, i), ((3, 30, 3), (3, 16, 3))[i // 2], ember(BRASS, 7, 0.86, 0.12), rot=q_axis("z", a), name="Ray%d" % i, glow=True, like="Ray%d" % (0 if i < 2 else 2))
    tip = solid(k, k.root, tuple(HEAD + np.array((22, 26, 8))), (6, 22, 6), chunk(IVORY, 3104, 0.10), name="Tusk")
    k.done()
    broke = flies(tuple(HEAD + np.array((22, 26, 8))), (2.6, 3.4, 1.4), 6, 70, 17, 1, 4.0)
    away = HEAD - LIES

    def shine(big, turn_):
        return {"Glint": {"rot": q_axis("z", turn_)}, **{"Ray%d" % i: {"seen": big > 0.04, "big": max(0.03, big)} for i in range(4)}}

    def on(f):
        if f < 6:
            p, q = away + np.array((shaken(f, ((0, 1.0),), 3), 0, 0)), q_mul(q_axis("x", -12), q_axis("z", -20))
        elif f < 32:
            u = (f - 6) / 26.0
            p, q = away * (1 - u) + np.array((0, 4 * 34 * u * (1 - u), 0)), q_mul(q_axis("x", 720 * u - 12 * (1 - u)), q_axis("z", -20 * (1 - u)))
        else:
            h = f - 32
            p, q = np.array((0, 13 * bump(0, 13, h) + 5 * bump(13, 22, h), 0)), q_mul(q_axis("z", 26 * math.exp(-h / 9.0) * math.cos(0.62 * h)), q_axis("y", 40 * (1 - ease(0, 30, h))))
        return {"Lift": {"pos": tuple(p), "rot": q}, **shine(1.2 * bump(46, 66, f), 3 * (f - 46)), "Tusk": broke(f) if f >= 6 else {"seen": True, "pos": (0, 0, 0)}}

    def loop(f):
        return {**shine(bump(20, 40, f) + 0.7 * bump(48, 62, f), 2.2 * f), "Tusk": {"seen": False}}
    return Thing("Worn_Boss_Crown_Down", k, (74, on), (110, loop), (16, lambda f: {**sized(k, "Lift", max(0.03, 1 - ease(0, 16, f)), {}), **shine(0, 0), "Tusk": {"seen": False}}), crown_down.__doc__)


def crown_crooked():
    """He has snatched his crown up and jammed it back on: it sits crooked, one tusk short, and will not come straight again. Two rings of heat go out from it."""
    k = E6.Kit("Root", 33)
    c = k.joint(k.root, tuple(HEAD), q_mul(q_axis("z", -17), q_axis("x", 8)), name="Lift")
    _crown(k, c)
    for w in range(2):
        for i in range(8):
            a = 45.0 * i + 22 * w
            solid(k, k.root, tuple(HEAD + np.array((0, 4, 0))), (18, 5, 5), ember(HOT, 9 + w, 0.76, 0.2), rot=q_axis("y", a), offset=(0, 0, 26), name="Heat%d_%d" % (w, i), glow=True, like="Heat%d_0" % w)
    k.done()
    from_ = LIES - HEAD

    def on(f):
        d = {}
        if f < 24:
            u = ease(3, 24, f)
            p, q = from_ * (1 - u) + np.array((0, 4 * 30 * u * (1 - u), 0)), q_mul(q_axis("y", 360 * (1 - u)), q_axis("z", 37 * (1 - u)))
            d["Lift"] = {"pos": tuple(p), "rot": q}
        else:
            h = f - 24
            d["Lift"] = {"pos": (0, -7 * bump(0, 9, h), 0), "rot": q_axis("z", 17 * math.exp(-h / 8.0) * math.cos(0.55 * h))}
        for w, t0 in enumerate((24, 44)):
            g = (f - t0) / 18.0
            for i in range(8):
                d["Heat%d_%d" % (w, i)] = {"seen": 0 <= g <= 1, "big": (0.7 + 1.5 * clamp(g), max(0.05, 1 - clamp(g) ** 2), 0.7 + 1.9 * out(clamp(g), 2))}
        return d

    def loop(f):
        d = {"Lift": {"rot": q_mul(q_axis("z", 1.6 * math.sin(TAU * f / 160.0)), q_axis("x", 1.2 * math.sin(TAU * f / 80.0))), "pos": (0, 0.8 * math.sin(TAU * f / 80.0), 0)}}
        d.update({"Heat%d_%d" % (w, i): {"seen": False} for w in range(2) for i in range(8)})
        return d
    return Thing("Worn_Boss_Crown", k, (70, on), (160, loop), (16, lambda f: sized(k, "Lift", max(0.03, 1 - ease(0, 16, f)), loop(0))), crown_crooked.__doc__)


def thorns():
    """Two arms of thorn as thick as a man have broken out of the ground at Hedera's shoulders, a red rose open on each: they strike, one, two, and stand over her."""
    k = E6.Kit("Root", 34)
    lens, wide, turns_ = (62, 58, 54, 46, 36), (19, 17, 14, 11, 8), (-16, 8, 26, 38, 40)
    red = lambda b, s: chunk(CRIMSON, s, 0.10 + b, 0.05, 0.10, 0.18)
    names = {}
    for q, s in enumerate((-1, 1)):
        p, js = k.root, []
        for i in range(5):
            at = (s * 60, -4, -30) if i == 0 else (0, lens[i - 1] - 3, 0)
            rot = q_mul(q_axis("z", s * (-9 if i == 0 else 4)), q_axis("x", turns_[i]))
            p = k.joint(p, at, rot, name="V%d_%d" % (q, i))
            js.append(p.name)
            solid(k, p, (0, 0, 0), (wide[i], lens[i], wide[i]), rooted(5 + i), offset=(0, lens[i] / 2.0, 0), name="Wood%d_%d" % (q, i), like="Wood0_%d" % i)
            if i < 4:
                solid(k, p, ((-1 if i % 2 else 1) * (wide[i] / 2.0 + 5), 0.58 * lens[i], 2), (15, 6, 6), chunk(BONE, 60, 0.06), rot=q_axis("z", (28 if i % 2 == 0 else -28)), name="Th%d_%d" % (q, i), like="Th0_0")
        solid(k, p, (0, lens[4] - 3, 0), (7, 26, 7), chunk(BONE, 61, 0.14), rot=q_axis("x", 26), offset=(0, 12, 0), name="Hook%d" % q, like="Hook0")
        rose = k.joint(k.by[js[2]], (0, lens[2] - 2, -wide[2] / 2.0 - 3), q_axis("x", -52), name="Rose%d" % q)
        solid(k, rose, (0, 7, 0), (11, 11, 11), ember(CRIMSON, 62, 0.86, 0.3), rot=q_axis("y", 45), name="Heart%d" % q, glow=True, like="Heart0")
        for i in range(5):
            j = k.joint(rose, (0, 2, 0), q_axis("y", 72 * i), name="Pj%d_%d" % (q, i))
            solid(k, j, (0, 8, 11), (17, 17, 4), red(-0.05 * (i % 2), 63 + i % 2), rot=q_axis("x", 34), name="Petal%d_%d" % (q, i), like="Petal0_%d" % (i % 2) if q or i > 1 else None)
        names[q] = js
    clods = {}
    for i in range(6):
        n, s = "Clod%d" % i, -1 if i < 3 else 1
        at = (s * 60 + 8 * (i % 3 - 1), 6, -22)
        solid(k, k.root, at, ((13, 11, 12), (9, 8, 10))[i % 2], chunk(ROCK, 64 + i % 2, -0.06), name=n, like="Clod%d" % (i % 2) if i > 1 else None)
        clods[n] = flies(at, (s * 1.1 + 0.9 * (i % 3 - 1), 3.6 + 0.8 * (i % 2), 1.6 - 0.9 * (i % 3)), 2 + i % 2, 40, 13, i, 5.0)
    k.done()

    def bends(f, up, curl, hit, t=0.0):
        d = {}
        for q in (0, 1):
            for i, n in enumerate(names[q]):
                sway_ = 2.4 * math.sin(TAU * t + 0.7 * i + 1.9 * q)
                r = curl[q] * (0, 26, 34, 40, 46)[i] + hit[q] * (6, 26, 24, 8, -18)[i] + sway_ * (0.4, 1, 1, 1.2, 1.4)[i]
                d[n] = {"rot": q_axis("x", r)}
            d[names[q][0]]["pos"] = (0, -250 * (1 - up[q]), 0)
        return d

    def on(f):
        up = [out(clamp((f - 2 * q) / 18.0), 2.2) for q in (0, 1)]
        curl = [1 - ease(8 + 2 * q, 30 + 2 * q, f) for q in (0, 1)]
        hit = [-0.55 * bump(28, 42, f) + 1.25 * ease(38, 43, f) * (1 - ease(50, 66, f)), -0.55 * bump(44, 58, f) + 1.25 * ease(54, 59, f) * (1 - ease(66, 84, f))]
        d = bends(f, up, curl, hit)
        d.update({n: how(f) if f >= 2 else {"seen": False} for n, how in clods.items()})
        for q in (0, 1):
            op = ease(20 + 6 * q, 38 + 6 * q, f)
            d.update({"Pj%d_%d" % (q, i): {"rot": q_axis("x", 0)} for i in range(5)})
            d.update({"Petal%d_%d" % (q, i): {"rot": q_axis("x", -46 * (1 - op)), "big": 0.7 + 0.3 * op} for i in range(5)})
        return d

    def loop(f):
        d = bends(f, (1, 1), (0, 0), (0, 0), f / 180.0)
        d.update({n: {"seen": False} for n in clods})
        return d

    def off(f):
        d = bends(f, (1 - ease(0, 24, f),) * 2, (0.6 * ease(0, 20, f),) * 2, (0, 0))
        d.update({n: {"seen": False} for n in clods})
        return d
    return Thing("Worn_Boss_Thorns", k, (90, on), (180, loop), (24, off), thorns.__doc__)


def furnace():
    """A plate has burst from the Golem's chest and is gone; behind it the furnace stands open, and its heart beats: twice, and twice again."""
    k = E6.Kit("Root", 35)
    at = np.array((0.0, 120.0, 34.0))
    b = k.joint(k.root, tuple(at), name="Lift")
    solid(k, b, (0, 0, 0), (48, 44, 8), chunk(SOOT, 71, -0.20, 0.04, 0.06, 0.10), name="Hole")
    coal = k.joint(b, (0, 0, 7), name="Coal")
    for i, size in enumerate(((22, 26, 12), (28, 18, 12), (16, 16, 18))):
        solid(k, coal, (0, 0, 0), size, ember(HOT, 72 + i, 0.80, 0.34), rot=q_axis("z", (45, 0, 45)[i]), name="Coal%d" % i, glow=True)
    rim = ((-25, 14, 26, 15, 16), (-27, -10, 14, 30, -9), (24, 17, 20, 18, -20), (28, -8, 13, 32, 8), (-6, 25, 26, 11, 6), (9, -25, 34, 12, -7), (-18, -23, 16, 12, 24))
    for i, (x, y, w, h, a) in enumerate(rim):
        solid(k, b, (x, y, 5 + i % 3), (w, h, 10), chunk(IRON, 75 + i % 3, 0.06, 0.05, 0.12, 0.26, HOT, -0.03), rot=q_mul(q_axis("z", a), q_axis("y", -9 if x < 0 else 9)), name="Rim%d" % i)
    for i, a in enumerate((-58, -26, 8, 40, 72, 130, 168, 214)):
        j = k.joint(b, (0, 0, 9), q_axis("z", a), name="Rj%d" % i)
        solid(k, j, (0, 0, 0), (5, 34, 5), ember(HOT, 80, 0.74, 0.16), offset=(0, 36, 0), name="Ray%d" % i, glow=True, like="Ray0")
    solid(k, k.root, tuple(at + np.array((0, 0, 14))), (46, 40, 8), chunk(IRON, 81, 0.05, 0.05, 0.12, 0.26, HOT, -0.05), name="Plate")
    sparks = []
    for i in range(5):
        solid(k, b, (0, 0, 14), (4, 4, 4), ember(HOT, 82, 0.76, 0.1), name="Spark%d" % i, glow=True, like="Spark0")
        sparks.append("Spark%d" % i)
    k.done()
    plate = flies(tuple(at + np.array((0, 0, 14))), (-2.5, 4.6, 3.1), 12, 74, 16, 0, 6.0)

    def beats(f, times, amp):
        q = sum(bump(t, t + 13, f) for t in times)
        return 1 + amp * q, q

    def glow(f, q, burst=0.0):
        d = {}
        for i in range(8):
            v = clamp(max(burst, 0.55 * q * (0.6 + 0.4 * (i % 2))))
            v *= 1 if i % 2 else 0.74
            d["Ray%d" % i] = {"seen": v > 0.05, "big": (0.4 + 0.6 * v, max(0.03, v), 1.0), "pos": (0, -20 * (1 - v), 0)}
        return d

    def rising(f, n, span):
        d = {}
        for i, name in enumerate(sparks):
            g = ((f + span * i / len(sparks)) % span) / span
            d[name] = {"pos": ((i - 2) * 6 + 7 * math.sin(5 * g + i), 46 * g, 6 + 8 * math.sin(math.pi * g)), "big": max(0.03, n * (1 - g))}
        return d

    def on(f):
        big, q = beats(f, (32, 52), 0.42)
        d = {**{"Coal%d" % i: {"big": max(0.05, ease(10, 16, f)) * big} for i in range(3)}, "Lift": {"rot": q_axis("z", shaken(f, ((0, 0.4), (5, 0.7), (12, 1.6)), 2.4))}}
        d.update(glow(f, q, 1.6 * bump(11, 27, f)))
        d["Plate"] = plate(f)
        if f < 12:
            d["Plate"] = {"seen": True, "pos": (shaken(f, ((0, 0.6), (5, 1.0)), 3), 0, 5 * ease(4, 12, f)), "rot": q_axis("z", shaken(f, ((0, 0.6), (5, 1.0)), 4))}
        d.update(rising(f + 32, ease(12, 20, f), 40))                                   # (at its last frame, the 88th, they are where the loop begins)
        return d

    def loop(f):
        big, q = beats(f, (6, 24, 66, 84), 0.26)
        d = {**{"Coal%d" % i: {"big": big} for i in range(3)}, "Plate": {"seen": False}}
        d.update(glow(f, q))
        d.update(rising(f, 1.0, 40))
        return d
    return Thing("Worn_Boss_Furnace", k, (88, on), (120, loop), (18, lambda f: sized(k, "Lift", max(0.03, 1 - ease(0, 18, f)), loop(0))), furnace.__doc__)


def platter():
    """The Feastmaster's kitchen has failed him: over his shoulder he carries a silver dish now, and what sticks out under its lid are a goblin's ears. Somebody knocks, twice."""
    k = E6.Kit("Root", 36)
    at = np.array((84.0, 176.0, -14.0))
    t = k.joint(k.root, tuple(at), q_axis("z", -8), name="Lift")
    for i, (size, y) in enumerate((((82, 6, 52), 0), ((62, 6, 72), 1), ((48, 7, 40), -5), ((20, 10, 20), -12))):
        solid(k, t, (0, y, 0), size, chunk(SILVER, 90 + i, 0.02, 0.04, 0.10, 0.24), name="Tray%d" % i)
    solid(k, t, (-6, -40, 4), (9, 56, 9), chunk(WOOD, 94, 0.0), rot=q_axis("z", -14), name="Pole")
    g = k.joint(t, (0, 8, 4), name="Goblin")
    skin = lambda b, s: chunk(SPROUT, s, -0.12 + b, 0.05, 0.10, 0.18)
    solid(k, g, (0, 10, 0), (34, 24, 30), skin(0.0, 95), name="Face")
    for i, s in enumerate((-1, 1)):
        solid(k, g, (s * 30, 11, -2), (32, 12, 5), skin(0.10, 96), rot=q_mul(q_axis("z", s * -14), q_axis("y", s * 16)), name="Ear%d" % i, like="Ear0")
        solid(k, g, (s * 45, 7, 2), (13, 7, 4), skin(-0.02, 97), rot=q_mul(q_axis("z", s * -26), q_axis("y", s * 16)), name="Tip%d" % i, like="Tip0")
        solid(k, g, (s * 8, 9, 15.5), (9, 6, 3), ember(M.SUN, 98, 0.84, 0.2), name="Eye%d" % i, glow=True, like="Eye0")
    lid = k.joint(t, (0, 21, 0), name="Lid")
    for i, (size, y) in enumerate((((66, 8, 50), 0), ((54, 14, 42), 9), ((36, 9, 28), 20))):
        solid(k, lid, (0, y, 0), size, chunk(SILVER, 100 + i, 0.08, 0.04, 0.10, 0.26), name="Dome%d" % i)
    solid(k, lid, (0, 29, 0), (12, 10, 12), chunk(BRASS, 103, 0.10), rot=q_axis("y", 45), name="Knob")
    k.done()

    def shows(lift, peeks, tilt=0.0):
        return {"Lid": {"pos": (0, lift, 0), "rot": q_axis("z", tilt)}, "Goblin": {"pos": (0, -7 + 12 * peeks, 0)}}

    def ears(f, w):
        return {"Ear0": {"rot": q_axis("z", 12 * w * math.sin(0.9 * f))}, "Ear1": {"rot": q_axis("z", -12 * w * math.sin(0.9 * f + 0.6))}}

    def on(f):
        up = out(clamp(f / 14.0), 2.0)
        lift = 62 * ease(8, 20, f) if f < 30 else 62 * (1 - ((f - 30) / 6.0) ** 2) if f < 36 else 11 * bump(46, 55, f) + 11 * bump(60, 69, f)
        d = shows(max(0.0, lift), 1 - 0.75 * ease(33, 37, f) + 0.25 * (bump(46, 55, f) + bump(60, 69, f)), 10 * bump(46, 55, f) - 10 * bump(60, 69, f) + 14 * bump(8, 34, f))
        d["Lift"] = {"pos": (0, -170 * (1 - up) - 9 * bump(35, 44, f), 0), "rot": q_axis("z", quivers(f, 35, 5, 0.9, 7))}
        d.update(ears(f, 1.0 if 16 < f < 36 else 0.6 * bump(46, 72, f)))
        return d

    def loop(f):
        d = shows(8 * bump(70, 78, f) + 8 * bump(84, 92, f), 0.25 + 0.2 * (bump(70, 78, f) + bump(84, 92, f)), 7 * bump(70, 78, f) - 7 * bump(84, 92, f))
        d["Lift"] = {"rot": q_axis("z", 1.5 * math.sin(TAU * f / 150.0))}
        d.update(ears(f, 0.5 * bump(66, 98, f)))
        return d
    return Thing("Worn_Boss_Platter", k, (80, on), (150, loop), (20, lambda f: {**loop(0), "Lift": {"pos": (0, -190 * ease(0, 20, f), 0)}}), platter.__doc__)


def claws_out():
    """The hide of the Voidtaken Bear has split along its back: out of the slit two more claws have grown, black glass with violet edges. They strike, one, two, and stay raised."""
    k = E6.Kit("Root", 37)
    solid(k, k.root, (0, 134, 8), (12, 9, 92), ember(VOID, 110, 0.78, 0.34), rot=q_axis("x", 4), name="Slit", glow=True)
    for i, (x, z, a) in enumerate(((-10, 34, 24), (9, 12, -20), (-9, -12, 18), (10, -32, -26))):
        solid(k, k.root, (x, 137, z), (7, 14, 13), chunk(OBSID, 111 + i % 2, 0.06, 0.05, 0.10, 0.24, VOID, 0.0), rot=q_axis("z", a), name="Lip%d" % i, like="Lip%d" % (i % 2) if i > 1 else None)
    lens, wide, turns_ = (36, 40, 34, 32), (18, 15, 11, 7), (-14, 48, 46, 26)
    names = {}
    for q, s in enumerate((-1, 1)):
        p, js = k.root, []
        for i in range(4):
            p = k.joint(p, (s * 22, 126, 24) if i == 0 else (0, lens[i - 1] - 4, 0), q_mul(q_axis("z", s * (-42 if i == 0 else 17 if i == 1 else 0)), q_axis("x", turns_[i])), name="C%d_%d" % (q, i))
            js.append(p.name)
            solid(k, p, (0, 0, 0), (wide[i], lens[i], wide[i]), chunk(OBSID, 114 + i, 0.10, 0.05, 0.10, 0.24, VOID, 0.0), offset=(0, lens[i] / 2.0, 0), name="Bone%d_%d" % (q, i), like="Bone0_%d" % i)
            if i > 0:                                                             # the edge that cuts
                solid(k, p, (0, 0, wide[i] / 2.0 + 1), (4, lens[i] - 6, 4), ember(VOID, 118, 0.76, 0.24), offset=(0, lens[i] / 2.0, 0), name="Edge%d_%d" % (q, i), glow=True, like="Edge0_%d" % i)
        solid(k, p, (0, lens[3] - 2, 0), (4, 15, 4), ember(VOID, 119, 0.82, 0.24), rot=q_axis("x", 12), offset=(0, 9, 0), name="Point%d" % q, glow=True, like="Point0")
        names[q] = js
    k.done()

    def pose(big, hit, t=0.0):
        d = {}
        for q in (0, 1):
            for i, n in enumerate(names[q]):
                d[n] = {"rot": q_axis("x", hit[q] * (58, 6, -26, -22)[i] + (1 - big[q]) * (-20, 74, 70, 60)[i] + (3.0 * math.sin(TAU * t + 0.8 * i + 1.3 * q)) * (0.6, 1, 1.2, 1.2)[i])}
            d[names[q][0]]["pos"] = (0, -64 * (1 - big[q]), -6 * (1 - big[q]))
            d.update({n: {"seen": big[q] > 0.04} for n in shapes(k, names[q][0])})
        return d

    def on(f):
        big = [out(clamp((f - 10 - 6 * q) / 9.0), 2.6) * (1 + 0.16 * bump(12 + 6 * q, 26 + 6 * q, f)) for q in (0, 1)]
        hit = [-0.45 * bump(26, 38, f) + ease(34, 39, f) * (1 - ease(46, 62, f)), -0.45 * bump(42, 54, f) + ease(50, 55, f) * (1 - ease(62, 80, f))]
        d = pose(big, hit)
        d["Slit"] = {"big": (0.4 + 1.6 * bump(0, 26, f) + 0.6 * ease(14, 26, f), 1.0, max(0.04, ease(0, 9, f)))}
        return d

    def loop(f):
        d = pose((1, 1), (0, 0), f / 160.0)
        d["Slit"] = {"big": (1.0 + 0.22 * math.sin(TAU * f / 80.0), 1.0, 1.0)}
        return d
    return Thing("Worn_Boss_Claws", k, (86, on), (160, loop), (18, lambda f: {**pose((1 - ease(0, 14, f),) * 2, (0, 0)), "Slit": {"big": (1, 1, max(0.04, 1 - ease(6, 18, f)))}}), claws_out.__doc__)


def crust():
    """The crust of the giant breaks where it was hit: its slabs fall, and in the stone under them stands violet light, in lines that all run to the blade in its chest."""
    k = E6.Kit("Root", 38)
    b = k.joint(k.root, (0, 178, 36), name="Lift")
    lines = ((-20, 14, 48, 30), (-50, 34, 72, 34), (22, 16, -52, 32), (54, 36, -68, 36), (-18, -20, -40, 34), (-34, -48, -12, 32), (18, -22, 44, 32), (36, -50, 16, 34), (2, 32, 4, 34), (-76, 44, 100, 22), (80, 46, -104, 22))
    for i, (x, y, a, long_) in enumerate(lines):
        solid(k, b, (x, y, 1 + i % 2), (7 if i % 3 else 9, long_, 5), ember(VOID, 120 + i % 3, 0.76, 0.24), rot=q_axis("z", a), name="Line%d" % i, glow=True)
    solid(k, b, (0, 0, 2), (20, 20, 7), ember(VOID, 124, 0.84, 0.3), rot=q_axis("z", 45), name="Core", glow=True)
    slabs = {}
    for i, (x, y, size, t0) in enumerate(((-40, 26, (52, 38, 14), 12), (-28, -32, (44, 40, 14), 15), (44, 24, (50, 40, 14), 34), (30, -34, (46, 38, 14), 37))):
        n = "Slab%d" % i
        solid(k, k.root, (x, 178 + y, 44), size, mossed(ROCK, 3601 + i, 0.02), rot=q_axis("z", (8, -7, -9, 6)[i]), name=n)
        slabs[n] = (flies((x, 178 + y, 44), ((-1 if x < 0 else 1) * (1.6 + 0.5 * (i % 2)), 2.4 - 0.8 * (i % 2), 2.6), t0, 66, 7, i, 9.0, 0.40, 16), t0)
    k.done()

    def lit(w, core=1.0):
        d = {"Line%d" % i: {"big": (w * (0.8 + 0.4 * (i % 3 == 0)), 1.0, 1.0)} for i in range(len(lines))}
        d["Core"] = {"big": core}
        return d

    def on(f):
        flash = 1.5 * bump(12, 30, f) + 1.5 * bump(34, 54, f)
        d = lit(0.5 + 0.5 * ease(12, 20, f) + flash, max(0.05, ease(10, 16, f)) * (1 + 0.6 * flash))
        for n, (how, t0) in slabs.items():
            d[n] = how(f) if f >= t0 else {"seen": True, "pos": (shaken(f, ((0, 0.5), (6, 0.9)), 2.4), 0, 0)}
        return d

    def loop(f):
        d = lit(1 + 0.32 * math.sin(TAU * f / 70.0), 1 + 0.12 * math.sin(TAU * f / 70.0))
        d.update({n: {"seen": False} for n in slabs})
        return d
    return Thing("Worn_Boss_Crust", k, (100, on), (140, loop), (18, lambda f: {**lit(max(0.03, 1 - ease(0, 18, f)), max(0.03, 1 - ease(0, 18, f))), **{n: {"seen": False} for n in slabs}}), crust.__doc__)


def more_eyes():
    """Its tentacles have withered, and the Great Void Eye does not need them any more: on both sides of it a lid opens in the air, and behind each is another eye. They look at you, one, two."""
    k = E6.Kit("Root", 39)
    names = []
    for q, s in enumerate((-1, 1)):
        j = k.joint(k.root, (s * 108, 176 - 14 * q, 16), q_axis("z", s * -8), name="Eye%d" % q)
        names.append(j.name)
        ball = k.joint(j, (0, 0, 0), name="Ball%d" % q)
        for i, size in enumerate(((38, 30, 30), (30, 38, 30), (30, 30, 39))):
            solid(k, ball, (0, 0, 0), size, eyeball(size), name="B%d_%d" % (q, i), glow=True, like="B0_%d" % i)
        for h, (up, lid) in enumerate(((1, "Up"), (-1, "Low"))):
            l = k.joint(j, (0, 0, 0), name="%s%d" % (lid, q))
            solid(k, l, (0, up * 12, 8), (42, 18, 32), chunk(OBSID, 130, 0.08, 0.05, 0.10, 0.24, VOID, 0.0), name="LidA%d_%d" % (q, h), like="LidA0_0")
            solid(k, l, (0, up * 5, 21), (35, 9, 8), chunk(OBSID, 131, 0.14, 0.05, 0.10, 0.24, VOID, 0.0), name="LidB%d_%d" % (q, h), like="LidB0_0")
        for i, a in enumerate((-40, 0, 40)):
            solid(k, j, (30 * math.sin(math.radians(a)), 30 * math.cos(math.radians(a)), 2), (5, 18, 5), chunk(OBSID, 132, 0.12, 0.05, 0.10, 0.24, VOID, 0.0), rot=q_axis("z", -a), name="Lash%d_%d" % (q, i), like="Lash0_0")
        solid(k, j, (0, 0, 24), (62, 4, 4), ember(VOID, 133, 0.84, 0.2), name="Slit%d" % q, glow=True, like="Slit0")
        solid(k, j, (0, 0, 20), (7, 7, 92), ember(VOID, 134, 0.80, 0.2), offset=(0, 0, 46), name="Ray%d" % q, glow=True, like="Ray0")
    k.done()

    def one(q, there, open_, yaw=0.0, pitch=0.0, ray=0.0, slit_=0.0, up=0.0):
        body = {n: {"seen": there > 0.05} for n in shapes(k, names[q]) if n[:4] not in ("Slit", "Ray%d" % q)}
        d = sized(k, names[q], max(0.05, there), body) if there < 0.99 else body
        more = {names[q]: {"pos": (0, up, 0)}, "Ball%d" % q: {"rot": q_mul(q_axis("y", yaw), q_axis("x", pitch))}, "Up%d" % q: {"rot": q_axis("x", -72 * open_)}, "Low%d" % q: {"rot": q_axis("x", 64 * open_)},
                "Slit%d" % q: {"seen": slit_ > 0.02, "big": (max(0.03, slit_), 1, 1)}, "Ray%d" % q: {"seen": ray > 0.02, "big": (0.4 + ray, 0.4 + ray, max(0.03, ray)), "pos": (0, 0, -40 * (1 - ray))}}
        for n, v in more.items():
            d[n] = {**d.get(n, {}), **v}
        return d

    def on(f):
        d = {}
        for q, t0 in enumerate((2, 16)):
            d.update(one(q, out(clamp((f - t0) / 9.0), 2.4), ease(t0 + 9, t0 + 17, f), (30 - 60 * q) * bump(t0 + 16, t0 + 34, f), 0, bump(t0 + 36, t0 + 46, f), 1.3 * bump(t0, t0 + 14, f)))
        return d

    def loop(f):
        t = f / 200.0
        blink = 1 - bump(58, 68, f) - bump(140, 148, f)
        look_ = 22 * (ease(18, 24, f) - ease(76, 82, f)) - 22 * (ease(104, 110, f) - ease(170, 178, f))
        d = {}
        for q in (0, 1):
            d.update(one(q, 1.0, max(0.0, blink), look_, 4 * math.sin(TAU * t), 0, 0, 3.0 * math.sin(TAU * 2 * t + 1.6 * q)))
        return d

    def off(f):
        d = {}
        for q in (0, 1):
            d.update(one(q, 1 - ease(8, 20, f), 1 - ease(0, 7, f)))
        return d
    return Thing("Worn_Boss_Eyes", k, (76, on), (200, loop), (20, off), more_eyes.__doc__)


# ------------------------------------------------------------------------------------------------ an elite: small, one for each affix
def _flare(k, ramp=BRASS):
    """The ring that goes out from the feet of one that is more than the others, as it is met."""
    for i in range(10):
        solid(k, k.root, (0, 7, 0), (20, 8, 4), ember(ramp, 140, 0.84, 0.16), rot=q_axis("y", 36 * i), offset=(0, 0, 30), name="Ring%d" % i, glow=True, like="Ring0")
    return lambda f, t0=0: {"Ring%d" % i: {"seen": 0 <= f - t0 <= 20, "big": (0.6 + 1.3 * clamp((f - t0) / 20.0), max(0.05, 1 - clamp((f - t0) / 20.0) ** 2), 1.0), "pos": tuple(np.array(M.q_rot_(q_axis("y", 36 * i), (0, 0, 34 * out(clamp((f - t0) / 20.0), 2) - 10))))} for i in range(10)}


def armoured():
    """Armoured: two shoulder plates of iron, a spike on each, a stud of brass: they slam on from both sides."""
    k = E6.Kit("Root", 41)
    ring = _flare(k)
    for q, s in enumerate((-1, 1)):
        j = k.joint(k.root, (s * 36, 92, 2), q_axis("z", s * -14), name="Side%d" % q)
        for i, (at, size) in enumerate((((0, 0, 0), (30, 9, 32)), ((s * 6, -9, 0), (24, 12, 28)), ((s * 11, -18, 0), (16, 11, 24)))):
            solid(k, j, at, size, chunk(IRON, 142 + i, 0.08 - 0.05 * i, 0.05, 0.12, 0.26), name="Plate%d_%d" % (q, i), like="Plate0_%d" % i)
        solid(k, j, (s * 2, 11, 0), (8, 18, 8), chunk(SILVER, 145, 0.04), rot=q_axis("z", s * -16), name="Spike%d" % q, like="Spike0")
        solid(k, j, (s * 4, -4, 17), (9, 9, 4), chunk(BRASS, 146, 0.10), rot=q_axis("z", 45), name="Stud%d" % q, like="Stud0")
    k.done()

    def on(f):
        d = ring(f, 9)
        for q, s in enumerate((-1, 1)):
            u = clamp(f / 9.0) ** 2
            d["Side%d" % q] = {"pos": (s * 74 * (1 - u), 34 * (1 - u) - 5 * bump(9, 17, f), 0), "rot": q_axis("z", s * (-40 * (1 - u) + quivers(f, 9, 7, 0.9, 6)))}
            d.update({n: {"seen": True} for n in shapes(k, "Side%d" % q)})
        return d

    def loop(f):
        d = {"Side%d" % q: {"pos": (0, 0.9 * math.sin(TAU * f / 120.0), 0)} for q in (0, 1)}
        d.update({"Ring%d" % i: {"seen": False} for i in range(10)})
        return d
    return Thing("Worn_Elite_Armoured", k, (42, on), (120, loop), (16, lambda f: {**loop(0), **{"Side%d" % q: {"pos": (s * 30 * ease(0, 16, f), -96 * ease(0, 16, f) ** 2, 0)} for q, s in enumerate((-1, 1))}}), armoured.__doc__)


def swift():
    """Swift: a pair of wings at its heels, the colour of wind, that never stand still."""
    k = E6.Kit("Root", 42)
    ring = _flare(k)
    for q, s in enumerate((-1, 1)):
        j = k.joint(k.root, (s * 22, 15, -4), name="Heel%d" % q)
        for i, (long_, a) in enumerate(((40, 14), (36, 34), (30, 56), (22, 80))):
            g = k.joint(j, (0, 0, -2 * i), q_axis("z", s * a), name="Fj%d_%d" % (q, i))
            solid(k, g, (0, 0, 0), (long_, 10, 4), chunk(WIND, 150 + i, 0.10 - 0.04 * i, 0.04, 0.10, 0.26), offset=(s * long_ / 2.0, 0, 0), name="Feather%d_%d" % (q, i), like="Feather0_%d" % i)
    k.done()

    def beat(a, wide=1.0):
        return {"Fj%d_%d" % (q, i): {"rot": q_axis("z", s * (a * (0.5 + 0.28 * i) - (1 - wide) * (14, 34, 56, 80)[i]))} for q, s in enumerate((-1, 1)) for i in range(4)}

    def on(f):
        return {**ring(f, 4), **beat(24 * math.sin(TAU * f / 11.0) * (1 - 0.55 * ease(20, 42, f)) , ease(0, 9, f))}

    def loop(f):
        return {**beat(10 * math.sin(TAU * f / 24.0) + 5 * math.sin(TAU * f / 48.0)), **{"Ring%d" % i: {"seen": False} for i in range(10)}}
    return Thing("Worn_Elite_Swift", k, (44, on), (48, loop), (14, lambda f: {**loop(0), **beat(0, 1 - ease(0, 14, f)), **{n: {"big": max(0.03, 1 - ease(4, 14, f))} for q in (0, 1) for n in shapes(k, "Heel%d" % q)}}), swift.__doc__)


def regenerating():
    """Regenerating: green shoots stand round its feet, and small crosses of light rise from them."""
    k = E6.Kit("Root", 43)
    ring = _flare(k)
    shoots = []
    for i, (x, z, h, a) in enumerate(((-38, 12, 30, 12), (38, 8, 34, -12), (-24, 30, 20, 6), (27, 28, 22, -8))):
        j = k.joint(k.root, (x, -2, z), q_axis("z", a), name="Shoot%d" % i)
        shoots.append(j.name)
        solid(k, j, (0, 0, 0), (5, h, 5), chunk(SPROUT, 160 + i % 2, -0.08), offset=(0, h / 2.0, 0), name="Stem%d" % i)
        for m, s in enumerate((-1, 1)):
            solid(k, j, (0, h - 6 - 7 * m, 0), (19, 4, 11), chunk(SPROUT, 162, 0.10), rot=q_axis("z", s * 26), offset=(s * 10, 0, 0), name="Leaf%d_%d" % (i, m), like="Leaf0_0")
        solid(k, j, (0, h + 1, 0), (8, 9, 8), ember(SPROUT, 163, 0.74, 0.2), rot=q_axis("y", 45), name="Bud%d" % i, glow=True, like="Bud0")
    for i in range(3):
        c = k.joint(k.root, ((-40, 40, 10)[i], 30, (16, 14, 34)[i]), name="Cross%d" % i)
        solid(k, c, (0, 0, 0), (5, 17, 4), ember(SPROUT, 164, 0.80, 0.16), name="CrA%d" % i, glow=True, like="CrA0")
        solid(k, c, (0, 0, 0), (17, 5, 5), ember(SPROUT, 165, 0.80, 0.16), name="CrB%d" % i, glow=True, like="CrB0")
    k.done()

    def rises(f, n=1.0):
        d = {}
        for i in range(3):
            g = ((f + 30 * i) % 90) / 90.0
            v = n * bump(0, 1, g) ** 0.6
            d["Cross%d" % i] = {"pos": (4 * math.sin(6 * g + i), 58 * g, 0)}
            d.update({"Cr%s%d" % (c, i): {"seen": v > 0.06, "big": max(0.04, v)} for c in "AB"})
        return d

    def on(f):
        d = {**ring(f, 6), **rises(f + 46, ease(12, 26, f))}                             # (at its last frame, the 44th, they are where the loop begins)
        for i, n in enumerate(shoots):
            d = sized(k, n, max(0.04, out(clamp((f - 4 - 3 * i) / 14.0), 2.4) * (1 + 0.16 * bump(12 + 3 * i, 26 + 3 * i, f))), d)
            d[n] = {**d.get(n, {}), "rot": q_axis("z", 3 * math.sin(i) * ease(26, 44, f))}
        return d

    def loop(f):
        return {**rises(f), **{n: {"rot": q_axis("z", 3 * math.sin(TAU * f / 90.0 + i))} for i, n in enumerate(shoots)}, **{"Ring%d" % i: {"seen": False} for i in range(10)}}

    def off(f):
        d = {**rises(0, 0.0), **{"Ring%d" % i: {"seen": False} for i in range(10)}}
        for n in shoots:
            d = sized(k, n, max(0.03, 1 - ease(0, 16, f)), d)
        return d
    return Thing("Worn_Elite_Regenerating", k, (44, on), (90, loop), (16, off), regenerating.__doc__)


def vengeful():
    """Vengeful: a ring of iron thorns turns about it, each red-hot at its point: whoever fells it is struck."""
    k = E6.Kit("Root", 44)
    ring = _flare(k, CRIMSON)
    turn_ = k.joint(k.root, (0, 56, 0), name="Turn")
    for i in range(6):
        j = k.joint(turn_, (0, 0, 0), q_mul(q_axis("y", 60 * i), q_axis("x", -10 if i % 2 else 8)), name="Tj%d" % i)
        solid(k, j, (0, 0, 40), (9, 9, 22), chunk(IRON, 170 + i % 2, 0.02, 0.05, 0.12, 0.26), name="Thorn%d" % i, like="Thorn%d" % (i % 2) if i > 1 else None)
        solid(k, j, (0, 0, 56), (5, 5, 14), ember(CRIMSON, 172, 0.66, 0.30), name="Point%d" % i, glow=True, like="Point0")
    k.done()
    each = [("Tj%d" % i, q_mul(q_axis("y", 60 * i), q_axis("x", -10 if i % 2 else 8))) for i in range(6)]

    def reach_(far, a, hot=1.0):
        d = {"Turn": {"rot": q_axis("y", a)}}
        for i, (n, q) in enumerate(each):
            d[n] = {"pos": tuple(M.q_rot_(q, (0, 0, far)))}
            d["Point%d" % i] = {"big": hot}
        return d

    def on(f):
        d = {**ring(f, 7), **reach_(-44 * (1 - out(clamp((f - 2) / 9.0), 2.6)) + 13 * bump(8, 24, f), 90 * (1 - ease(0, 40, f)), 1 + 0.9 * bump(8, 30, f))}
        d.update({"%s%d" % (w, i): {**d.get("%s%d" % (w, i), {}), "seen": f >= 3} for w in ("Thorn", "Point") for i in range(6)})
        return d

    def loop(f):
        return {**reach_(1.5 * math.sin(TAU * f / 60.0), 120.0 * f / 240.0, 1 + 0.22 * math.sin(TAU * f / 40.0)), **{"Ring%d" % i: {"seen": False} for i in range(10)}}
    return Thing("Worn_Elite_Vengeful", k, (44, on), (240, loop), (14, lambda f: {**loop(0), **reach_(-46 * ease(0, 14, f), 0), **{"%s%d" % (w, i): {"big": max(0.03, 1 - ease(6, 14, f))} for w in ("Thorn", "Point") for i in range(6)}}), vengeful.__doc__)


def splitting():
    """Splitting: a pale mask that has come apart down its middle; its halves hang at its two sides, and would be two."""
    k = E6.Kit("Root", 45)
    ring = _flare(k, VIOLET)
    halves = []
    for q, s in enumerate((-1, 1)):
        j = k.joint(k.root, (s * 46, 86, 14), q_axis("z", s * -9), name="Half%d" % q)
        halves.append(j.name)
        solid(k, j, (0, 0, 0), (20, 34, 7), chunk(PEARL, 180, -0.10, 0.04, 0.10, 0.24), name="Face%d" % q, like="Face0")
        solid(k, j, (s * 1.5, -21, 0), (13, 10, 6), chunk(PEARL, 181, -0.18, 0.04, 0.10, 0.24), name="Chin%d" % q, like="Chin0")
        solid(k, j, (s * 2, 4, 3.2), (9, 6, 3), chunk(OBSID, 182, -0.24, 0.02, 0.04, 0.08), rot=q_axis("z", s * 14), name="Eye%d" % q, like="Eye0")
        solid(k, j, (s * 7, 21, -1), (7, 15, 6), chunk(PEARL, 183, -0.04), rot=q_axis("z", s * -22), name="Horn%d" % q, like="Horn0")
        solid(k, j, (-s * 10.5, -2, 0), (3, 38, 5), ember(VIOLET, 184, 0.74, 0.2), name="Break%d" % q, glow=True, like="Break0")
    k.done()

    def apart(u, w=0.0, up=0.0):
        return {halves[q]: {"pos": (-s * 35.5 * (1 - u), up + s * w, 12 * (1 - u)), "rot": q_axis("z", s * (9 * (1 - u) + 0.7 * w))} for q, s in enumerate((-1, 1))}

    def on(f):
        u = out(clamp((f - 14) / 14.0), 2.2)
        d = {**ring(f, 14), **apart(u + 0.22 * bump(18, 34, f), shaken(f, ((8, 0.7),), 2.4), 24 * (1 - ease(0, 9, f)))}
        for q in (0, 1):
            for n in shapes(k, halves[q]):
                d[n] = {"seen": True, "big": (0.3 + 0.7 * ease(0, 7, f)) if n[:5] != "Break" else (1 + 1.6 * bump(10, 26, f), 1.0, 1.0)}
        return d

    def loop(f):
        return {**apart(1.0, 2.6 * math.sin(TAU * f / 110.0)), **{"Ring%d" % i: {"seen": False} for i in range(10)}}
    return Thing("Worn_Elite_Splitting", k, (46, on), (110, loop), (14, lambda f: {**loop(0), **{n: {"big": max(0.03, 1 - ease(0, 14, f))} for q in (0, 1) for n in shapes(k, halves[q])}}), splitting.__doc__)


# word -> who draws it, how tall the body is that it is drawn for (blocks: clips.json's boxes)
BOSS = {"boss belly": (belly, 2.94), "boss crown down": (crown_down, 2.31), "boss crown": (crown_crooked, 2.31), "boss thorns": (thorns, 3.22), "boss furnace": (furnace, 2.89), "boss platter": (platter, 2.94),
        "boss claws": (claws_out, 2.2), "boss crust": (crust, 4.67), "boss eyes": (more_eyes, 3.49)}
ELITE = {"elite armoured": (armoured,), "elite swift": (swift,), "elite regenerating": (regenerating,), "elite vengeful": (vengeful,), "elite splitting": (splitting,)}


DEEP = 900.0


def sunk(model, clips):
    """It waits far under the floor, as everything worn does: in the tick before its clip begins and after the last one nothing of it is seen. Every clip lifts it by as much."""
    for n in model["nodes"]:
        n["position"]["y"] -= DEEP
        for word, c in clips.items():
            keys = c["nodeAnimations"].setdefault(n["name"], {"position": [], "orientation": [], "shapeStretch": [], "shapeVisible": [], "shapeUvOffset": []})
            for k in keys["position"]:
                k["delta"]["y"] += DEEP
            if not keys["position"]:
                keys["position"] = [{"time": t, "delta": {"x": 0, "y": DEEP, "z": 0}, "interpolationType": "linear"} for t in (0, c["duration"])]
        for word, c in clips.items():
            if word == "Off":                                                           # and with its last frame there is nothing of it
                for x in _shapes(n):
                    keys = c["nodeAnimations"].setdefault(x["name"], {"position": [], "orientation": [], "shapeStretch": [], "shapeVisible": [], "shapeUvOffset": []})
                    keys["shapeVisible"] = ([k for k in keys["shapeVisible"] if k["time"] < c["duration"]] or [{"time": 0, "delta": True, "interpolationType": "smooth"}]) + [{"time": c["duration"], "delta": False, "interpolationType": "smooth"}]


def _shapes(node):
    if node["shape"]["type"] != "none":
        yield node
    for c in node.get("children", []):
        yield from _shapes(c)


def _model(word):
    from fast3 import Model
    t = (BOSS.get(word) or ELITE[word])[0]()
    model, atlas, clips, n = t.build()
    sunk(model, clips)
    return Model(model, atlas, clips), n, atlas.shape


BOXES = {"boss belly": "Aberrant Brute", "boss crown down": "Trork Chieftain", "boss crown": "Trork Chieftain", "boss thorns": "Hedera", "boss furnace": "Firesteel Golem", "boss platter": "Feastmaster", "boss claws": "Voidtaken Bear",
         "boss crust": "Void Guardian", "boss eyes": "Great Void Eye"}


def look(words, path, shots=None, size=(330, 330), cols=7, turn=25.0):
    """Each on the body it is for (a stand-in), as the scene of the half sees it: a little from the side, from before it."""
    import fast3 as F3
    import falls6
    from PIL import Image, ImageDraw, ImageFont
    units = json.load(open(os.path.join(M.RPG, "clips.json")))["units"]
    rows = []
    for word in words:
        m, n, shape = _model(word)
        print("%-16s %2d nodes, texture %s, %s" % (word, n, shape[1::-1], {k: c["duration"] for k, c in m.clips.items()}))
        elite = word in ELITE
        box = [0.45, 0.35, 0.45, 1.9] if elite else units[BOXES[word]]["box"]
        body = None if elite else falls6.stand_in(BOXES[word], box)
        if body is None:
            nodes, atlas = M.P.stand_in(box, False)[:2]
            body = F3.Model(nodes, atlas)
        elif isinstance(body, tuple):
            body = F3.Model(*body[:2])
        tall = box[3]
        for clip, f in shots or (("On", 6), ("On", 18), ("On", 30), ("On", 42), ("On", 56), ("On", 68), ("Loop", 72)):
            s = F3.Scene()
            M.lawn("meadow").put(s, [], (-5, 5, -7, 3))
            s.add(body, None, F3.turned(90 if not elite else 60), 1.0, (0, 0.02, 0))
            s.add(m, m.pose(clip, f * 1000 / 60.0, loops=clip == "Loop"), F3.turned(0), 1.0, (0, 0.02, 0))
            far, a = 1.35 * tall + 2.4, math.radians(turn)
            rows.append((word, clip, f, s.picture((far * math.sin(a), 0.62 * tall + 0.5, far * math.cos(a)), (0, 0.55 * tall, 0), 46, size, 2, F3.light(12))))
    board = Image.new("RGB", (size[0] * cols, size[1] * -(-len(rows) // cols)), (17, 19, 26))
    pen = ImageDraw.Draw(board)
    for i, (word, clip, f, im) in enumerate(rows):
        x, y = i % cols * size[0], i // cols * size[1]
        board.paste(Image.fromarray(im), (x, y))
        pen.text((x + 6, y + 4), "%s %s %d" % (word, clip, f), fill=(14, 18, 30), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13))
    board.save(path)
    print(path, board.size)


def export():
    """The models into the pack, and their words into rpg/worn.json (worn3.py writes that file; worn4.py's export calls this after it)."""
    path = os.path.join(M.RPG, "worn.json")
    data = json.load(open(path))
    for word, of in list(BOSS.items()) + list(ELITE.items()):
        t = of[0]()
        model, atlas, clips, n = t.build()
        assert n <= 64 and max(atlas.shape[:2]) <= 512, (word, n, atlas.shape)
        tall, wide = M.bounds(model, clips)
        sunk(model, clips)
        w, h = round(min(8.0, wide) / 2 + 0.1, 2), round(min(8.0, tall) + 0.1, 2)
        M.P.write_model(t.name, "Rpg_" + t.name, model, atlas, clips, t.name, {"Min": {"X": -w, "Y": -0.5, "Z": -w}, "Max": {"X": w, "Y": h, "Z": w}}, loops=("Loop",))
        ms = lambda f: int(round(f * 1000 / 60))
        row = {"what": t.what, "model": "Rpg_" + t.name, "beast": False, "at": "whole" if word in BOSS else "feet", "on": ms(clips["On"]["duration"]), "loop": ms(clips["Loop"]["duration"]), "off": ms(clips["Off"]["duration"]), "steps": 0}
        if word in BOSS:
            row["tall"] = of[1]
        data["worn"][word] = row
        print("%-18s %s, %d nodes, texture %s" % (word, row["model"], n, atlas.shape[1::-1]))
    says = " whole (halves6.py): drawn in blocks for a body so tall (tall), at its feet and turned as it is turned."
    if says not in data["about"]:
        data["about"] = data["about"].replace(" on, loop and off:", says + " on, loop and off:", 1)
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["export"]:
        export()
    if a[:1] == ["look"]:
        words_ = [w for w in a[1].split(",")] if len(a) > 1 and a[1] else list(BOSS) + list(ELITE)
        look(words_, a[2] if len(a) > 2 else M.OUT + "halves6.png")
