"""What happens on each card's picture (Dec 25, 2026): who, where, in what light, through which lens. lens7.py takes it, hand7.py paints over it, sets7.py has the places.

    python3 scenes7.py look <Key>[,<Key>] [out.png] [--quick] [--manner film]     one or more pictures, large
    python3 scenes7.py sheet <class|all> [out.jpg]                                 a contact sheet

A scene is a function named by its picture's key. It gets a Take, puts things into its stage and says how it is seen; everything it does not say is as Take has it.
x goes to the right, y up, z toward the eye; a block is a unit, a man two of them.
"""
import math
import os
import sys

import cv2
import numpy as np

import blocky as B
import fast3 as F
import hand7 as H
import lens7 as L
import sets7 as S
from blocky import q_axis, q_euler, q_mul

FLAT = (0.0, 0.0, 0.0)
WIDE, HIGH, OVER = 860, 710, 130                      # px of a master: twice what the pick page shows on Angel's screen (430 by 290) and what may stand over its window
SCENES = {}


def scene(f):
    SCENES[f.__name__] = f
    return f


_GEAR = {}


def kept_gear(what, step):
    """A thing of gear6 as a model that knows its metal."""
    import gear6 as G
    if (what, step) not in _GEAR:
        m = G.model_of(what, step)
        m.metal = "both"
        _GEAR[what, step] = m
    return _GEAR[what, step]


def quat(m):
    """A turn as a matrix, as a quaternion (w, x, y, z)."""
    t = np.trace(m)
    if t > 0:
        k = math.sqrt(t + 1) * 2
        return (k / 4, (m[2, 1] - m[1, 2]) / k, (m[0, 2] - m[2, 0]) / k, (m[1, 0] - m[0, 1]) / k)
    i = int(np.argmax(np.diag(m)))
    j, l = (i + 1) % 3, (i + 2) % 3
    k = math.sqrt(max(1e-9, 1 + m[i, i] - m[j, j] - m[l, l])) * 2
    q = [0.0, 0.0, 0.0, 0.0]
    q[0], q[1 + i], q[1 + j], q[1 + l] = (m[l, j] - m[j, l]) / k, k / 4, (m[j, i] + m[i, j]) / k, (m[l, i] + m[i, l]) / k
    return tuple(q)


def facing(r):
    """(yaw, pitch, roll) as a turn: yaw 0 looks at us, 90 to the right; pitch up is negative."""
    return F.turned(r[0]) @ F.about("x", r[1] if len(r) > 1 else 0) @ F.about("z", r[2] if len(r) > 2 else 0)


class Take:
    """A scene in work: its stage, its lens, its sky and what the painter is told."""

    def __init__(self, seed=1):
        self.s = L.Stage()
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        self.eye, self.look, self.fov, self.open_, self.focus, self.roll = (0, 1.4, 6), (0, 1.2, 0), 36, 0.05, None, 0
        self.sky = None                                # (shot) -> light behind everything
        self.paint = dict(ex=1.0)
        self.stars = 0.0                               # how many stand in the sky
        self.glints = []                               # (place in the scene, size, colour, turn)
        self.who, self.other, self.front = (2, 3), (4,), (5, 6, 7)
        self.after = []                                # what is drawn over the painting: f(c, shot, hand) -> c

    # ---- things
    def model(self, name, clip=None, ms=0, at=(0, 0, 0), turn=None, size=1.0, layer=2, mat="plain", bend=None, aim=None, middle=None, hide=(), tint=None, cast=None, metal=None, **o):
        """One of the pack's models as a clip has it; bend: {node: (x, y, z) degrees} on top of that; middle: which place of the model (texels) lies at at."""
        m = F.Model.pack(name if name.startswith("Rpg_") else "Rpg_" + name)
        p = dict(m.pose(clip, ms, loops=False)) if clip else {}
        for n, r in (bend or {}).items():
            e = p.get(n, (FLAT, B.QI, {}))
            q = q_mul(q_euler(*r[:3]), e[1]) if len(r) > 3 and r[3] == "before" else q_mul(e[1], q_euler(*r[:3]))
            p[n] = (e[0], q, e[2] if len(e) > 2 else {})
        turn = np.eye(3) if turn is None else turn
        for n, want in (aim or {}).items():                              # a node turned so that it looks where the scene wants it, whatever its body does
            m.faces(p)
            i = m.index[n][0]
            up = m.last[0][m.parent[i]] if m.parent[i] >= 0 else np.eye(3)
            e = p.get(n, (FLAT, B.QI, {}))
            q0 = tuple(m.quat[i])
            q = q_mul((q0[0], -q0[1], -q0[2], -q0[3]), quat(up.T @ turn.T @ want))
            p[n] = (e[0], q, e[2] if len(e) > 2 else {})
        for n in hide:
            e = p.get(n, (FLAT, B.QI, {}))
            p[n] = (e[0], e[1], dict(e[2] if len(e) > 2 else {}, visible=False))
        at = np.asarray(at, float)
        if middle in ("mid", "foot"):                                     # the middle of what is seen of it, or the middle of its foot
            v = m.faces(p)[0].reshape(-1, 3)
            lo, hi = v.min(0), v.max(0)
            middle = (lo + hi) / 2 if middle == "mid" else ((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2)
        if middle is not None:
            at = at - turn @ (np.asarray(middle, float) * size / 64)
        with self.s.use(mat, layer, cast=cast, metal=metal, **o):
            self.s.add(m, p, turn, size, at, tint)
        return m, p

    def hero(self, name, step, at, yaw=0.0, act=None, since=300, ms=400, turns=None, right=None, left=None, lean=(0, 0), hold=None, worn=None, cape=(10, 8, 6), size=1.0, layer=2, body=None, face=None):
        """One of the ten, as band6 stands them, with more to say about it. act: a role of the stage's clips (windup, attack, guard, victory); turns: {bone: (x, y, z)} on top of
        it, or ("=", x, y, z) in its place; right, left: how the held things lie; lean: the whole body ahead and to a side; hold: other things in the hands [(model, hand)];
        cape: how far each length of it is blown out; face: (yaw, pitch, roll) the head looks in the scene, whatever the body does. Returns where each bone is: {bone: place}."""
        import band6 as N
        import gear6 as G
        cls = N.CLASS[name]
        flesh, head, off, k = N.person(name)
        p = N.acting(cls, act, since, ms) if act else N.pose_of(cls, 0.0)
        p = dict(p, turns=dict(p["turns"]))
        for b, r in (turns or {}).items():
            p["turns"][b] = N.turn(*r[1:]) if r[0] == "=" else q_mul(p["turns"].get(b, B.QI), N.turn(*r))
        for hand, r in (("right", right), ("left", left)):
            if r is not None:
                p[hand] = N.turn(*r)
        size, at = N.SCALE[name] * size, np.asarray(at, float)
        tilt = F.about("z", lean[1]) @ F.about("x", lean[0] + p.get("lean", 0))
        lane = F.turned(yaw) @ tilt
        way = F.turned(yaw + (p.get("body", 0) if body is None else body)) @ tilt
        s = self.s
        faces = flesh.faces({b: (FLAT, q, {}) for b, q in p["turns"].items()})
        if face is not None:
            p["turns"]["Head"] = quat(flesh.node("Chest")[0].T @ way.T @ facing(face))
            faces = flesh.faces({b: (FLAT, q, {}) for b, q in p["turns"].items()})
        low = min(0.0, float((faces[0].reshape(-1, 3) @ way.T)[:, 1].min()))
        base = at - np.array((0, low * size / 64, 0))
        spots = {}
        tank = cls == "Tank"
        with s.use("cloth" if not tank else "plain", layer, metal="steel" if tank else None):
            s.faces(faces, flesh.atlas, way, size, base)

        def bone(n):
            r, t = flesh.node(n)
            return r, t + r @ -np.array(N.BONES[n][1], float)
        bones = {n: bone(n) for n in N.BONES}
        for n, (r, c) in bones.items():
            spots[n] = base + way @ c * size / 64
        r, c = bones["Head"]
        with s.use("skin", layer):
            s.add(head, None, way @ r, k * size, base + way @ (c - r @ off * k) * size / 64)
        with s.use("plain", layer):
            for what, hand in ((G.OWN.get(name) or G.GEAR[cls](step)) if hold is None else hold):
                m = kept_gear(what, step) if isinstance(what, str) else what
                rh, ch = bones["R-Hand" if hand == "right" else "L-Hand"]
                grip = ch + rh @ np.array((0, -1.0, 0))
                q = p.get(hand)
                lie = lane @ B.q_to_mat(q)[:3, :3] if q is not None else way @ rh @ F.about("x", 90)
                s.add(m, m.pose("Loop", ms) if m.clips else None, lie, size, base + way @ grip * size / 64)
                spots[hand] = (base + way @ grip * size / 64, lie)
            for what in (G.WEARS[cls](step, name) if worn is None else worn):
                for m, node in G.worn_model(what):
                    if not hasattr(m, "metal"):
                        m.metal = "both" if not what.startswith("cape") and what not in G.THEIRS.values() else None
                    r, c = bones[node]
                    pose = m.pose("Loop", ms) if m.clips else {}
                    if "Cape1" in m.index:
                        pose = {"Cape%d" % (i + 1): (FLAT, q_axis("x", a), {}) for i, a in enumerate(cape)}
                        with s.use("cloth", layer):
                            s.add(m, pose, way @ r, size, base + way @ c * size / 64)
                        continue
                    s.add(m, pose, way @ r, size, base + way @ c * size / 64)
        return spots

    def foe(self, name, at, yaw=0.0, high=2.0, turns=None, lean=(0, 0), layer=4, hide=(), tint=None, mat="cloth", metal="steel", foot=True, face=None, **o):
        """A creature with its body (foes7.py). high: blocks; turns: {ArmR: (x, y, z), ...}; lean: the whole body back or ahead and to a side; foot: it stands on at (else at is
        its chest). Returns where some of it is."""
        import foes7
        m = foes7.foe(name)
        p = {n: (FLAT, B.q_mul(B.q_mul(q_axis("z", r[2]), q_axis("y", r[1])), q_axis("x", r[0])), {}) for n, r in (turns or {}).items()}
        for n in hide:
            p[n] = (FLAT, B.QI, {"visible": False})
        way = F.turned(yaw) @ F.about("z", lean[1]) @ F.about("x", lean[0])
        size = high * 64 / (m.span[1] - m.span[0])
        f = m.faces(p)
        if face is not None and "Head" in m.index:
            i = m.index["Head"][0]
            p["Head"] = (FLAT, quat(B.q_to_mat(tuple(m.quat[i])).T @ m.last[0][m.parent[i]].T @ way.T @ facing(face)), {})
            f = m.faces(p)
        at = np.asarray(at, float)
        if foot:
            at = at - (0, float((f[0].reshape(-1, 3) @ way.T)[:, 1].min()) * size / 64, 0)
        with self.s.use(mat, layer, metal=metal, **o):
            self.s.faces(f, m.atlas, way, size, at, tint)
        return {n: at + way @ (m.last[1][m.index[n][0]] + m.last[0][m.index[n][0]] @ m.off[m.index[n][0]]) * size / 64 for n in ("Head", "Chest", "HandR", "HandL", "FootR", "FootL") if n in m.index}

    def embers(self, n, lo, hi, ramp="lava", heat=(0.45, 0.95), size=(0.012, 0.045), glow=5.0, layer=6, seed=None, mat="light"):
        """Small burning blocks in the air."""
        rng = np.random.default_rng(self.seed * 31 + n if seed is None else seed)
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        for i in range(n):
            self.spark(lo + (hi - lo) * rng.random(3), rng.uniform(*size) * (0.6 + 1.2 * rng.random() ** 3), ramp, rng.uniform(*heat), glow, layer, rng)

    def spark(self, at, k, ramp="lava", heat=0.7, glow=5.0, layer=6, rng=None, long_=1.0, turn=None):
        rng = rng or self.rng
        key = ("spark", str(ramp), round(float(heat) * 12))
        if key not in S._TILES:
            c = S.tone(ramp, np.full((4, 4), key[2] / 12.0))
            S._TILES[key] = np.ascontiguousarray(np.dstack([c, np.full((4, 4), 255)]).astype(np.uint8))
        t = turn if turn is not None else F.turned(rng.uniform(0, 90)) @ F.about("x", rng.uniform(0, 90)) @ F.about("z", rng.uniform(0, 90))
        self.solid(at, (k, k, k * long_), S._TILES[key], t, layer, "light", glow=glow, from_=0.0, to=0.02)

    def solid(self, at, size, tex, turn=None, layer=2, mat="plain", full=None, cast=False, tint=None, **o):
        """A block with one picture on all its sides."""
        turn = np.eye(3) if turn is None else turn
        size = np.asarray(size, float)
        v = np.array([(c * size / 2) @ turn.T * 64 for _k, _n, c in S._FACES])
        n = np.array([n @ turn.T for _k, n, _c in S._FACES])
        full = mat == "light" if full is None else full
        with self.s.use(mat, layer, cast=cast, **o):
            self.s.faces((v, n, np.tile(np.array([0, 0, tex.shape[1], tex.shape[0]], np.float32), (6, 1)), np.full(6, F.FULL if full else 0, np.uint8)), tex, at=at, tint=tint)

    def smoke(self, spots, name="ash", layer=0, seed=1, tint=None, mat="cloth", **o):
        """Clumps of smoke or dust, in blocks: (x, y, z, how large)."""
        rng = np.random.default_rng(seed)
        for x, y, z, r in spots:
            for i in range(5):
                d = rng.normal(0, 0.42, 3) * r
                k = r * rng.uniform(0.55, 1.0)
                S.box(self.s, (x + d[0], y + d[1], z + d[2]), (k, k * 0.85, k), name, F.turned(rng.uniform(0, 90)) @ F.about("x", rng.uniform(-25, 25)) @ F.about("z", rng.uniform(-25, 25)), i, layer, mat, tint=tint, cast=False, **o)

    def debris(self, n, at, way, far=(0.4, 2.0), spread=0.5, size=(0.06, 0.2), name="rock", seed=1, layer=5):
        """Pieces that fly from a place."""
        rng = np.random.default_rng(seed)
        way = np.asarray(way, float) / np.linalg.norm(way)
        for i in range(n):
            d = way + rng.normal(0, spread, 3)
            d /= np.linalg.norm(d)
            k = rng.uniform(*size)
            t = F.turned(rng.uniform(0, 360)) @ F.about("x", rng.uniform(0, 360)) @ F.about("z", rng.uniform(0, 90))
            S.box(self.s, np.asarray(at, float) + d * rng.uniform(*far), (k * rng.uniform(0.7, 1.3), k * rng.uniform(0.6, 1.0), k), name, t, i, layer)

    def card(self, tex, at, high, roll=0.0, layer=6, glow=1.6, mat="light", flip=False, tint=None, full=True, face=None, **o):
        """A drawing that looks at the eye; high: blocks. Set eye and look before."""
        if flip:
            tex = np.ascontiguousarray(tex[:, ::-1])
            tex = S._TILES.setdefault(("flip", id(tex), tex.shape, tex[::7, ::7].tobytes()[:64]), tex)
        if full:
            o = dict(dict(glow=glow, from_=0.05, to=0.70, gives=0.35), **o)
        S.quad(self.s, at, high * tex.shape[1] / tex.shape[0], high, tex, np.asarray(self.eye, float) - np.asarray(at, float) if face is None else face, roll, layer, mat, tint, full, **o)

    # ---- the picture
    def draft(self, size=(WIDE // 2, HIGH // 2)):
        """Where things stand, in a tenth of a second: fast3's own picture through this lens (its roll aside)."""
        at = np.asarray(self.look, float)
        im = F.Scene.picture(self.s, self.eye, at, self.fov, size, ssaa=2, day=dict(F.DAY, top=(96, 118, 150), low=(150, 160, 170)), shadows=False, bloom=0.2)
        y = int(OVER * size[1] / HIGH)
        im[y:y + 1] = (255, 60, 60)
        im[int(size[1] * 0.905)] = (255, 60, 60)
        return im

    def shot(self, size, spp, **o):
        return self.s.shoot(self.eye, self.look, self.fov, size, spp=spp, open_=self.open_, focus=self.focus, roll=self.roll, **o)

    def light_of(self, shot):
        return shot.light(sky=self.sky(shot) if self.sky else None)

    def painted(self, manner="film", size=(WIDE, HIGH), spp=14, keep=None):
        shot = self.shot(size, spp)
        light = self.light_of(shot)
        if keep is not None:
            keep["shot"], keep["light"] = shot, light
        h = H.Hand(shot, light, self.who, self.other, self.front)
        c = getattr(h, manner)(**self.paint)
        if self.stars:
            y = np.linspace(1.25, 0.0, shot.h)[:, None]
            a = np.clip(S.stars((shot.h, shot.w), self.seed, self.stars, max(1, int(round(3 * h.k)))) * shot.a[..., 31] * np.clip(y, 0, 1), 0, 1)
            c = 1 - (1 - c) * (1 - a[..., None] * np.array([0.86, 0.93, 1.0], np.float32))
        for at, r, col, turn in self.glints:
            x, y, _z = shot.at(at) if len(at) == 3 else (at[0] * shot.w, at[1] * shot.h, 0)
            c = H.star(c, x, y, r * h.k, col, 1.0, turn)
        for f in self.after:
            c = f(c, shot, h)
        self.last = (shot, h)
        return c

    def figure(self):
        """How much of each pixel belongs to who it is about, with the line round it: what may stand over the window's edge."""
        shot, h = self.last
        m = shot.layer(2, 3, 4, 5, 6)
        return np.clip(np.maximum(m, H.edge_of(m, 1.8 * h.k) * 0.9), 0, 1)

    def cutout(self, c, over=OVER / HIGH, corner=8):
        """The painting as the card takes it: whole in its window, and over the window's upper edge only who it is about. RGBA 0..1."""
        a = self.figure()
        y = int(round(over * c.shape[0]))
        a[y:] = 1
        return np.dstack([c, a])


def take(key):
    t = Take(1 + sum(ord(c) for c in key) % 97)
    SCENES[key](t)
    return t


# ------------------------------------------------------------------------------------------------ the mage
@scene
def FireHawk(t):
    """It strikes out of a wood at night, wings wide, claws ahead."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.35, 0.95, 5.9), (0.02, 1.95, 0), 41, 0.05, 5.3
    yaw, roll, pitch = -16, 17, -58
    turn = F.turned(yaw) @ F.about("z", roll) @ F.about("x", pitch)
    t.model("Guest_Fire_Hawk", "Fly", 98, (0.05, 2.12, 0.5), turn, 2.35, 2, "light", dict(ArmL=(0, -30, 4, "before"), ArmR=(0, 30, -4, "before"), LegL=(-34, 0, 10), LegR=(-34, 0, -10)), dict(Head=F.turned(-42) @ F.about("x", 6) @ F.about("z", 6)), (0, 27, 0),
            glow=0.62, from_=0.16, to=0.98, gain=0.8, relief=0.2, edge=0.35)
    # what its wings and tail draw behind them
    for i, (x, y, z, h, r) in enumerate(((1.75, 2.55, 0.0, 1.0, 196), (2.3, 3.0, -0.1, 0.9, 212), (-1.7, 1.95, 0.1, 0.8, 160), (0.95, 0.95, -0.1, 1.0, 118), (1.3, 1.9, -0.2, 0.8, 182))):
        t.card(S.comet(192, 64, i + 3, "lava", 7), (x, y, z), h, r, 6, 0.55)
    l = S.Land(3)
    for i, (x, z, h) in enumerate(((-8, -5, 6), (6, -5, 5), (-4, -9, 6), (9, -8, 8), (2, -11, 5), (-11, -9, 9), (-1, -14, 7), (13, -13, 11), (6, -15, 8), (-7, -15, 9), (-15, -15, 12), (3, -5, 3))):
        S.pine(l, x, z, -5, h, seed=i)
    l.lay(t.s, layer=0)
    t.embers(56, (-3.4, 0.2, -2.5), (3.4, 4.2, 2.4))
    t.s.sun((-0.5, 0.7, -0.9), "#9ab8ff", 3.6)
    t.s.lamp((0.0, 1.5, 0.4), "#ff8a2a", 40, 0.3)
    t.s.sky = dict(up=(0.05, 0.09, 0.22), side=(0.07, 0.14, 0.26), down=(0.02, 0.03, 0.05), k=0.9)
    t.s.air = dict(thick=0.03, colour=(0.6, 0.85, 1.0), ahead=0.45, low=-1.0, high=2.0, lumps=0.8, grain=0.45, ambient=1.0, near=0.3)
    t.sky = lambda sh: S.moon(S.gradient(sh, [(-1, "#16405a"), (0, "#3f8a9a"), (0.12, "#2c5c96"), (0.35, "#1c2a6c"), (1, "#070a26")], seed=4, clouds=0.40, cloud="#38609c"), sh, (0.52, 0.37), 0.33, "#a9c2f4", "#5f7fd0", k=0.62, halo=0.35)
    t.stars = 1.0
    t.paint = dict(ex=1.1, bloom_=0.8, tint="#ff6a18", dark="#141048", rim="#9cc0ff", rim_way=(0.8, -0.6), rim_k=0.45)


def coffin(t, at, wide=1.55, high=2.5, deep=1.35, turn=0.0, seed=1, layer=3, ramp="ice"):
    """A block of clear ice as it froze: one great piece, its corners cut by smaller ones."""
    at = np.asarray(at, float)
    y = F.turned(turn)
    S.iceblock(t.s, at + (0, high / 2, 0), (wide, high, deep), y, seed, layer, ramp, through=0.84, deep=0.34, tr=0.78, tg=0.94)
    for sx, z, h, k, a in ((-1, 0.36, 0.52, 0.52, 24), (1, 0.30, 0.36, 0.60, -21)):
        S.iceblock(t.s, at + y @ np.array((sx * wide * 0.50, high * h / 2, deep * z)), (k, high * h, k), F.turned(turn + a) @ F.about("z", -sx * 6), seed + 3 + sx, layer, ramp, cracks=2, rime=0.8, through=0.80, deep=0.38, tr=0.74, tg=0.92)


@scene
def IceCoffin(t):
    """Caught in the middle of a throw, in a block of ice: even the spark of its fuse stands still."""
    t.eye, t.look, t.fov, t.open_, t.focus = (0.5, 0.95, 6.3), (0.0, 1.50, 0), 37, 0.05, 5.7
    t.foe("Goblin Lobber", (0.02, 0.08, 0.0), 12, 2.35, dict(ArmR=(-158, 0, 34), ForeR=(-18, 0, 0), ArmL=(-84, 0, 18), ForeL=(-22, 0, 0), LegR=(-34, 0, -6), LegL=(18, 0, 8), ShinR=(30, 0, 0)), lean=(-6, 5), face=(10, 6, 0), glow=6.0)
    coffin(t, (0.02, -0.05, 0.05), 2.05, 2.95, 1.5, 11, 3)
    for x, z, n, r, h, sd in ((-1.15, 0.35, 6, 0.36, (0.4, 1.0), 4), (1.18, 0.25, 6, 0.40, (0.4, 1.15), 5), (0.1, 1.0, 5, 0.5, (0.2, 0.46), 6), (-0.6, 0.9, 4, 0.3, (0.2, 0.5), 7), (1.7, -0.5, 4, 0.3, (0.3, 0.8), 8)):
        S.shards(t.s, (x, 0, z), n, r, h, "blue crystal", sd, 30, 1, "snow")
    l = S.Land(9)
    l.ground(-13, 13, -20, 3, lambda x, z: 0.6 * max(0, -z - 7) * 0.5 + 0.4 * math.sin(x * 0.7) * (z < -4), "slate", "snow")
    for i, (x, z, h) in enumerate(((-5, -6, 8), (4, -7, 9), (-8, -9, 11), (8, -9, 10), (1, -12, 9), (-3, -13, 12), (11, -12, 13), (-12, -12, 13), (5, -16, 12))):
        S.pine(l, x, z, 1, h, snow="snow", seed=i)
    l.lay(t.s, 0)
    t.embers(90, (-3.2, 0.1, -2.5), (3.2, 3.8, 2.6), "snow", (0.8, 1.0), (0.012, 0.035), 0.9)
    t.s.lamp((0.15, 1.9, -0.95), "#7fe0ff", 20, 0.3, hard=False)
    t.s.lamp((-1.3, 0.4, 1.5), "#3f8cff", 5, 0.3)
    t.s.sun((-0.7, 0.75, 0.35), "#9cc4ff", 1.3, 3)
    t.s.sun((0.8, 0.4, -0.7), "#8ff0ff", 2.4, 3)
    t.s.sky = dict(up=(0.06, 0.12, 0.30), side=(0.08, 0.16, 0.32), down=(0.10, 0.14, 0.24), k=0.7)
    t.s.air = dict(thick=0.06, colour=(0.6, 0.85, 1.0), ahead=0.4, low=0.0, high=1.5, lumps=0.8, grain=0.5, ambient=0.8, near=6.6)
    t.sky = lambda sh: S.gradient(sh, [(-1, "#1c4a78"), (0, "#2f86a8"), (0.12, "#1f5a94"), (0.35, "#142c68"), (1, "#080c30")], seed=8, clouds=0.42, cloud="#2a6a9a")
    t.stars = 1.2
    t.glints = [((-0.62, 2.45, 0.9), 70, "#e8fbff", 12), ((0.95, 1.15, 0.8), 46, "#d8f6ff", 30)]
    t.paint = dict(ex=1.05, bloom_=0.8, dark="#0c1450", rim="#c8f4ff", rim_way=(0.8, -0.5), rim_k=0.35)


# ------------------------------------------------------------------------------------------------ the tank
@scene
def BatteringRam(t):
    """The shield has become a ram's head, and what it meets leaves the ground."""
    t.eye, t.look, t.fov, t.open_, t.focus, t.roll = (-0.4, 0.8, 6.4), (-0.05, 1.62, 0), 38, 0.05, 6.0, -5
    t.model("Prop_Ram_Head", "Play", 150, (-0.72, 1.80, 1.05), F.turned(180 + 30) @ F.about("z", 8), 0.86, 5, "stone", hide=("F23", "F24", "F25"), middle=(37, 74, 17), relief=0.7, edge=0.9, glow=2.5, metal="gold")
    t.card(S.burst(144, 4), (-1.12, 1.80, -0.1), 2.7, 8, 0, 1.6, gives=0.5)
    t.hero("Nell", 3, (1.72, 0.52, -0.70), -50, "guard", 300, turns={"R-Thigh": (26, 0, 0), "L-Thigh": (-24, 0, 0), "R-Calf": (24, 0, 0), "R-Arm": (50, 0, -20), "L-Arm": (48, 0, 0)}, right=(150, 0, 0), lean=(20, 0), cape=(48, 22, -14), size=1.40, face=(-46, 4, 4))
    t.foe("Trork Warrior", (-1.78, 1.70, 0.35), 40, 2.5, dict(ArmR=(70, 0, -70), ForeR=(-20, 0, 0), ArmL=(-20, 0, 84), ForeL=(-50, 0, 0), LegR=(-70, 0, -8), LegL=(-40, 0, 12), ShinR=(44, 0, 0), ShinL=(50, 0, 0), Jaw=(18, 0, 0)), lean=(-22, 22), foot=False, face=(34, 4, 16))
    l = S.Land(5)
    l.ground(-12, 13, -18, 3, lambda x, z: 0, "marble", "tile")
    for x, z, h, br in ((-6, -8, 9, 0), (-1, -12, 10, 4), (5, -11, 12, 0), (-10, -13, 12, 0), (11, -14, 12, 3)):
        S.pillar(l, x, z, 0, h, "marble", True, br, x + 20)
    l.lay(t.s, 0)
    S.rubble(t.s, (0.6, 0.05, -1.0), 16, 2.2, (0.10, 0.34), "slate", 4)
    t.debris(22, (-1.0, 1.7, 0.3), (0.0, 0.7, 0.3), (0.6, 2.0), 0.8, (0.04, 0.14), "slate", 6)
    for i, (x, y, z, h) in enumerate(((1.9, 0.12, 0.6, 0.8), (1.0, 0.14, 0.9, 0.7), (0.2, 0.10, 0.5, 0.6), (2.4, 0.4, -0.6, 1.0))):
        t.card(S.puff(64, i + 2, "warm", 0.45, 1.0), (x, y, z), h, 0, 5, full=False, mat="cloth", cast=False)
    t.s.sun((0.55, 0.42, -0.75), "#ffb070", 3.0, 2)
    t.s.sun((-0.7, 0.5, -0.7), "#4fb8ff", 1.6, 3)
    t.s.lamp((-0.9, 2.0, 1.9), "#ffd890", 13, 0.3)
    t.s.lamp((0.7, 3.2, 2.2), "#ffcf9a", 8, 0.4)
    t.s.sky = dict(up=(0.08, 0.18, 0.40), side=(0.14, 0.26, 0.42), down=(0.08, 0.06, 0.12), k=0.7)
    t.s.air = dict(thick=0.035, colour=(1.0, 0.80, 0.66), ahead=0.55, low=0.0, high=6.0, lumps=0.6, grain=0.5, ambient=0.6, near=7.4)
    t.sky = lambda sh: S.gradient(sh, [(-1, "#f0a060"), (0, "#f09a58"), (0.08, "#d8685c"), (0.20, "#4c62ac"), (0.5, "#1c3f8a"), (1, "#102458")], sun=((0.35, 0.10, -1), "#ffc890", 9, 0.8), seed=5, clouds=0.45, cloud="#b85a70")
    t.paint = dict(ex=1.0, bloom_=0.7, dark="#14144e", rim="#8fd8ff", rim_way=(-0.7, -0.6), rim_k=0.4, sat=1.22, contrast=1.22)


# ------------------------------------------------------------------------------------------------ the healer
@scene
def Lantern(t):
    """Its light finds whoever hides in the dark, and it is warm for everybody else."""
    t.eye, t.look, t.fov, t.open_, t.focus = (-0.2, 1.25, 5.6), (0.0, 1.72, 0), 36, 0.05, 4.7
    t.model("Worn_Lantern", "Loop", 600, (0.80, 1.86, 1.0), F.turned(-14) @ F.about("z", -9), 1.30, 5, "steel", middle="mid", glow=1.0, metal="steel", from_=0.30, to=0.98)
    t.foe("Skeleton Archer", (-0.98, 0.0, -0.3), 46, 2.55, dict(ArmL=(-104, 0, -20), ForeL=(-58, 0, 0), ArmR=(-74, 0, 40), ForeR=(-62, 0, 0), LegR=(20, 0, -4), LegL=(-22, 0, 6)), lean=(-14, 8), face=(38, -2, 8))
    l = S.Land(4)
    l.ground(-12, 12, -18, 3, lambda x, z: 0.3 * math.sin(x * 0.9 + z * 0.5) * (z < -2), "soil", "moss")
    for i, (x, z, h, w) in enumerate(((-6, -5, 10, 2), (3, -6, 11, 1), (6, -8, 12, 2), (-3, -10, 12, 1), (1, -13, 13, 2), (-9, -10, 13, 2), (10, -12, 13, 2))):
        S.tree(l, x, z, 0, h, "ebony", "dusk leaves", w, 3, i)
    l.lay(t.s, 0)
    S.tufts(t.s, S.scatter(46, (-4, 4), (-5, 1.6), 4, 0.0, lambda x, z: abs(x - 0.6) > 0.3 or z < 0), "marsh", 0.62)
    t.embers(46, (-2.4, 0.4, -1.0), (2.2, 3.2, 2.2), "gold", (0.6, 1.0), (0.014, 0.04), 4.0)
    t.s.lamp((0.45, 1.85, 1.45), "#ffc050", 24, 0.18)
    t.s.lamp((0.85, 1.9, -0.2), "#ffb040", 14, 0.2)
    t.s.sun((-0.8, 0.5, -0.8), "#8f7cff", 2.2, 3)
    t.s.sky = dict(up=(0.05, 0.05, 0.16), side=(0.09, 0.07, 0.20), down=(0.02, 0.03, 0.03), k=0.7)
    t.card(S.fire(48, 64, 9, 3, "gold"), (0.73, 1.92, 1.62), 0.62, 6, 6, 1.1, gives=0.1)
    t.s.air = dict(thick=0.045, colour=(0.95, 0.85, 1.0), ahead=0.4, low=0.0, high=2.5, lumps=0.9, grain=0.5, ambient=0.8, near=5.6)
    t.sky = lambda sh: S.gradient(sh, [(-1, "#1a1a3a"), (0, "#4a4684"), (0.12, "#362f74"), (0.4, "#17164a"), (1, "#070620")], seed=3, clouds=0.4, cloud="#4b3f8a")
    t.stars = 1.2
    t.glints = [((0.80, 1.90, 1.5), 110, "#fff0b0", 0)]
    t.paint = dict(ex=1.05, bloom_=0.9, tint="#ffb040", dark="#160c40", rim="#a890ff", rim_way=(-0.8, -0.5), rim_k=0.4)


if __name__ == "__main__":
    import time
    from PIL import Image
    a = sys.argv[1:]
    if a[0] == "draft":                                               # python3 scenes7.py draft <Key>,... [out.png]
        keys = a[1].split(",")
        ims = [Image.fromarray(take(k).draft((WIDE, HIGH) if len(keys) == 1 else (WIDE // 2, HIGH // 2))) for k in keys]
        w, h = ims[0].size
        cols = min(len(ims), 4)
        b = Image.new("RGB", (cols * (w + 4), ((len(ims) + cols - 1) // cols) * (h + 4)), (20, 20, 26))
        for i, im in enumerate(ims):
            b.paste(im, (i % cols * (w + 4), i // cols * (h + 4)))
        b.save(a[2] if len(a) > 2 else "/tmp/draft7.png")
        sys.exit()
    quick = "--quick" in a
    manner = a[a.index("--manner") + 1] if "--manner" in a else "film"
    a = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] != "--manner")]
    if a[0] == "look":
        keys = a[1].split(",")
        out = a[2] if len(a) > 2 else "/tmp/scene7.png"
        size, spp = ((WIDE // 2, HIGH // 2), 8) if quick else ((WIDE, HIGH), 14)
        ims = []
        for k in keys:
            t0, tk, keep = time.process_time(), take(k), None
            for m in manner.split(","):
                if keep is None:
                    keep = {}
                    ims.append(H.image(tk.painted(m, size, spp, keep)))
                else:                                               # (the same picture under another hand)
                    tk.shot, tk.light_of = (lambda *_a, **_k: keep["shot"]), (lambda _s: keep["light"])
                    ims.append(H.image(tk.painted(m, size, spp)))
            print(k, "%.1f s" % (time.process_time() - t0))
        w, h = ims[0].size
        cols = min(len(ims), 4)
        b = Image.new("RGB", (cols * (w + 6), ((len(ims) + cols - 1) // cols) * (h + 6)), (20, 20, 26))
        for i, im in enumerate(ims):
            b.paste(im, (i % cols * (w + 6), i // cols * (h + 6)))
        b.save(out)
        print(out, b.size)
