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
import places7 as W
import sets7 as S
from blocky import q_axis, q_euler, q_mul

FLAT = (0.0, 0.0, 0.0)
# how a creature hangs in the air when it is thrown, and how it takes a blow standing (turns for Take.foe)
THROWN = dict(ArmR=(-70, 0, -70), ForeR=(-20, 0, 0), ArmL=(-110, 0, 60), LegR=(-60, 0, -14), LegL=(10, 0, 18), ShinR=(50, 0, 0), ShinL=(30, 0, 0), Jaw=(16, 0, 0))
STRUCK = dict(ArmR=(-50, 0, -70), ForeR=(-30, 0, 0), ArmL=(-60, 0, 70), ForeL=(-30, 0, 0), LegR=(-36, 0, -8), LegL=(8, 0, 10), Jaw=(18, 0, 0))
# px of a master: something over twice what Angel's screen shows. The pick page's card shows 300 by 245 units of it (400 by 327 px, Scene_): its window, 300 by 200, and over that a strip of 45
# units where only who breaks out of the window is seen
WIDE, HIGH, OVER = 860, 702, 129
NEAR, NEAR_OVER = 150, 14                             # Near_: the raised move's square, px on his screen, and the strip at its top for what breaks out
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


_CAST = {}


def turned_to(atlas, ramp, lo=0.06, hi=0.98, keep_glow=0.0):
    """A texture as if its thing were of another matter: its light and dark on another ramp."""
    key = (id(atlas), str(ramp), lo, hi)
    if key not in _CAST:
        rgb = atlas[..., :3].astype(np.float32) / 255
        y = rgb @ np.array([0.30, 0.59, 0.11], np.float32)
        a, b = np.percentile(y[atlas[..., 3] > 127], (2, 98))
        c = S.tone(ramp, lo + (hi - lo) * np.clip((y - a) / max(1e-3, b - a), 0, 1))
        _CAST[key] = np.ascontiguousarray(np.dstack([c, atlas[..., 3]]).clip(0, 255).astype(np.uint8))
    return _CAST[key]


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


def toward(d, roll=0.0):
    """A turn that has a model's own way ahead (+z) go along d."""
    z = np.asarray(d, float) / np.linalg.norm(d)
    x = np.cross((0, 1.0, 0), z)
    x /= max(1e-9, np.linalg.norm(x))
    return np.column_stack([x, np.cross(z, x), z]) @ F.about("z", roll)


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
        self.one = None                                # the ONE thing: (place, how many blocks from its middle to the picture's edge): what the raised move's square is about
        self.cell = None                               # the same for the bar's cell, nearer: (place, half[, the layers that are seen])
        self.hue = ("#120a24", "#4a3a8a")              # the cell's calm ground: its dark, its middle[, a light in it]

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

    def hero(self, name, step, at, yaw=0.0, act=None, since=300, ms=400, turns=None, right=None, left=None, lean=(0, 0), hold=None, worn=None, cape=(10, 8, 6), size=1.0, layer=2, body=None, face=None, ramp=None):
        """One of the ten, as band6 stands them, with more to say about it. act: a role of the stage's clips (windup, attack, guard, victory); turns: {bone: (x, y, z)} on top of
        it, or ("=", x, y, z) in its place; right, left: how the held things lie; lean: the whole body ahead and to a side; hold: other things in the hands [(model, hand)];
        cape: how far each length of it is blown out; face: (yaw, pitch, roll) the head looks in the scene, whatever the body does; ramp: a likeness of them in one matter's colours. Returns where each bone is: {bone: place}."""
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

        def add(m, pose, turn, k, at_):
            own = m.atlas
            if ramp is not None:
                m.atlas = turned_to(own, ramp)
            s.add(m, pose, turn, k, at_)
            m.atlas = own
        faces = flesh.faces({b: (FLAT, q, {}) for b, q in p["turns"].items()})
        if face is not None:
            p["turns"]["Head"] = quat(flesh.node("Chest")[0].T @ way.T @ facing(face))
            faces = flesh.faces({b: (FLAT, q, {}) for b, q in p["turns"].items()})
        low = min(0.0, float((faces[0].reshape(-1, 3) @ way.T)[:, 1].min()))
        base = at - np.array((0, low * size / 64, 0))
        spots = {}
        tank = cls == "Tank"
        with s.use("cloth" if not tank else "plain", layer, metal="steel" if tank else None):
            s.faces(faces, flesh.atlas if ramp is None else turned_to(flesh.atlas, ramp), way, size, base)

        def bone(n):
            r, t = flesh.node(n)
            return r, t + r @ -np.array(N.BONES[n][1], float)
        bones = {n: bone(n) for n in N.BONES}
        for n, (r, c) in bones.items():
            spots[n] = base + way @ c * size / 64
        r, c = bones["Head"]
        with s.use("skin", layer):
            add(head, None, way @ r, k * size, base + way @ (c - r @ off * k) * size / 64)
        with s.use("plain", layer):
            for what, hand in ((G.OWN.get(name) or G.GEAR[cls](step)) if hold is None else hold):
                m = kept_gear(what, step) if isinstance(what, str) else what
                rh, ch = bones["R-Hand" if hand == "right" else "L-Hand"]
                grip = ch + rh @ np.array((0, -1.0, 0))
                q = p.get(hand)
                lie = lane @ B.q_to_mat(q)[:3, :3] if q is not None else way @ rh @ F.about("x", 90)
                add(m, m.pose("Loop", ms) if m.clips else None, lie, size, base + way @ grip * size / 64)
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
                            add(m, pose, way @ r, size, base + way @ c * size / 64)
                        continue
                    add(m, pose, way @ r, size, base + way @ c * size / 64)
        return spots

    def gear(self, what, step, at, turn=None, size=1.0, layer=2, middle=None, **o):
        """A thing one of the ten holds, lying or standing by itself. middle: "mid" for its middle at at, else its grip."""
        m = kept_gear(what, step)
        turn, at = np.eye(3) if turn is None else turn, np.asarray(at, float)
        p = m.pose("Loop", 300) if m.clips else {}
        if middle == "mid":
            v = m.faces(p)[0].reshape(-1, 3)
            at = at - turn @ ((v.min(0) + v.max(0)) / 2 * size / 64)
        with self.s.use("plain", layer, **o):
            self.s.add(m, p, turn, size, at)

    def foe(self, name, at, yaw=0.0, high=2.0, turns=None, lean=(0, 0), layer=4, hide=(), tint=None, mat="cloth", metal="steel", foot=True, face=None, ramp=None, **o):
        """A creature with its body (foes7.py). high: blocks; turns: {ArmR: (x, y, z), ...}; lean: the whole body back or ahead and to a side; foot: it stands on at (else at is
        its chest); ramp: it is of another matter (sets7.RAMPS: "ice", "stone" ...). Returns where some of it is."""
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
        with self.s.use(mat, layer, metal=metal if ramp is None else None, **o):
            self.s.faces(f, m.atlas if ramp is None else turned_to(m.atlas, ramp), way, size, at, tint)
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

    def trail(self, head, way, long_, wide, ramp="lava", seed=1, strands=9, glow=1.2, layer=6, n=1, spread=0.16, w=192, h=64, **o):
        """What something that flies draws behind it: head: where it is; way: where it goes; n: how many lie over one another."""
        way = np.asarray(way, float) / np.linalg.norm(way)
        head = np.asarray(head, float)
        o = dict(dict(gives=0.35, from_=0.05, to=0.70), **o)
        for i in range(n):
            d = way + self.rng.normal(0, spread, 3) * (i > 0)
            d /= np.linalg.norm(d)
            S.strip(self.s, head - d * long_ * (1 - 0.16 * i), head, wide * (1 - 0.12 * i), S.comet(w, h, seed + 7 * i, ramp, strands), self.eye, layer, glow=glow, **o)

    def flash(self, a, b, wide=0.7, seed=1, ramp="storm", glow=3.0, layer=6, forks=3, w=256, h=64, **o):
        """Lightning from a to b."""
        S.strip(self.s, a, b, wide, S.bolt(seed, w, h, ramp, forks), self.eye, layer, **dict(dict(glow=glow, gives=0.4, from_=0.05, to=0.70), **o))

    def arc(self, at, high, roll=0.0, ramp="steel", arc=170, thick=0.24, glow=0.9, seed=1, face=None, layer=6, n=192, **o):
        """The track a blade leaves: a crescent about a place, its middle to the right before roll."""
        self.card(S.slash(n, n, seed, ramp, arc, thick), at, high, roll, layer, glow, face=face, **dict(dict(gives=0.3), **o))

    def heart(self, at, k=1.0, ramp="blood", turn=None, layer=5, glow=0.65, half=None, seed=1, **o):
        """A heart of small blocks, a block wide at k=1. half: another matter for its right side."""
        turn, at = np.eye(3) if turn is None else turn, np.asarray(at, float)
        rows = ("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")
        for j, row in enumerate(rows):
            for i, on in enumerate(row):
                if on == "1":
                    deep = 0 < i < 6 and 0 < j < 4 and row[i - 1:i + 2] == "111"
                    r = half if half and i > 3 - (j % 2 == 0) * 0 and (i > 3 or (j % 2 and i == 3)) else ramp
                    v = 0.56 + 0.07 * ((i * 3 + j * 5 + seed) % 3) + 0.10 * (j == 0) - 0.05 * j / 2
                    S.box(self.s, at + turn @ np.array(((i - 3) * 0.146, (2.5 - j) * 0.146, 0.05 * deep)) * k, np.array((0.147, 0.147, 0.24)) * k, None, turn, i + 7 * j, layer, "stone", tex=S.pane(32, 32, 1 + (i + j) % 4, r, v, 0, 0.8, 0.0),
                          **dict(dict(glow=glow, from_=0.45, to=1.0, edge=1.0), **o))

    def crowd(self, names, at, yaw=0.0, high=2.0, apart=1.0, layer=4, **o):
        """Several of a kind side by side, each a little different."""
        for i, n in enumerate(names):
            r = self.rng
            self.foe(n, (at[0] + (i - (len(names) - 1) / 2) * apart, at[1], at[2] + r.uniform(-0.25, 0.25)), yaw + r.uniform(-14, 14), high * r.uniform(0.94, 1.06),
                     dict(ArmR=(r.uniform(-60, 10), 0, r.uniform(-20, 0)), ArmL=(r.uniform(-60, 10), 0, r.uniform(0, 20)), LegR=(r.uniform(-24, 24), 0, -4), LegL=(r.uniform(-24, 24), 0, 4)), layer=layer, **o)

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

    def painted(self, manner="film", size=(WIDE, HIGH), spp=14, keep=None, cut=None, only=None, sky=None, near=1.0, paint=None):
        """The picture in paint, H W 3 in 0..1. cut, only: as Stage.shoot has them; sky: another ground behind it; near: how much finer the brush is (a part seen larger)."""
        shot = self.shot(size, spp, cut=cut, only=only)
        light = shot.light(sky=sky(shot)) if sky else self.light_of(shot)
        if keep is not None:
            keep["shot"], keep["light"] = shot, light
        h = H.Hand(shot, light, self.who, self.other, self.front, scale=shot.w / WIDE * near)
        c = getattr(h, manner)(**dict(self.paint, **(paint or {})))
        if self.stars and not sky:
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

    # ---- the three lenses of a move
    def aimed(self, what, over=0.0):
        """The cut of the picture whose middle is a place in the scene and whose edge is so many blocks from it; over: a strip on top, share of the whole square."""
        at, half = np.asarray(what[0], float), what[1]
        eye, look = np.asarray(self.eye, float), np.asarray(self.look, float)
        ahead = (look - eye) / np.linalg.norm(look - eye)
        right = np.cross(ahead, (0, 1, 0))
        right /= np.linalg.norm(right)
        up = np.cross(right, ahead)
        if self.roll:
            c, s = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
            right, up = right * c + up * s, up * c - right * s
        d = at - eye
        z, k = float(d @ ahead), 0.5 / math.tan(math.radians(self.fov) / 2)
        h = half * k / z                                                   # shares of the picture's height
        return (float(d @ right) * k / z, -float(d @ up) * k / z - h * over, h)

    def scene_picture(self, manner="film", k=1.0, spp=14):
        """RGBA: the pick card's window and the strip above it."""
        return self.cutout(self.painted(manner, (int(WIDE * k), int(HIGH * k)), spp))

    def near_picture(self, manner="film", n=300, spp=16):
        """RGBA: a square about the one thing, its upper strip for what stands out."""
        one = self.one or ((0, 1.6, 0), 1.2)
        over = NEAR_OVER / NEAR
        return self.cutout(self.painted(manner, (n, n), spp, cut=self.aimed(one, over), near=1.5), over)

    def cell_picture(self, manner="film", n=288, spp=20):
        """RGB: the one thing alone before a calm ground."""
        cell = self.cell or ((self.one[0], self.one[1] * 0.92) if self.one else ((0, 1.6, 0), 1.1))
        only = cell[2] if len(cell) > 2 else (2, 3, 4, 5, 6)
        hue = self.hue
        return self.painted(manner, (n, n), spp, cut=self.aimed(cell), only=only, sky=lambda shot: S.calm(shot, *hue, seed=self.seed), near=1.7, paint=dict(vignette=0.35, lines=0.95))

    def figure(self):
        """How much of each pixel belongs to who it is about, with the line round it: what may stand over the window's edge."""
        shot, h = self.last
        m = shot.layer(2, 3, 4, 5, 6)
        return np.clip(np.maximum(m, H.edge_of(m, 1.8 * h.k) * 0.9), 0, 1)

    def cutout(self, c, over=OVER / HIGH, corner=8):
        """The painting as the card takes it: whole in its window, and over the window's upper edge only who it is about. RGBA 0..1."""
        a = self.figure()
        hh, ww = a.shape
        y = int(round(over * hh))
        m = max(2, int(round(0.018 * ww)))                                 # nothing may touch the strip's own edges: it runs out before them
        x_, y_ = np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32)
        a = a * np.clip((np.minimum(x_, ww - 1 - x_) - 0.35 * m) / m, 0, 1)[None, :] * np.clip((y_ - 0.35 * m) / m, 0, 1)[:, None]
        a[y:] = 1
        return np.dstack([c, a])


def take(key):
    if not SCENES:
        import acts7_healer, acts7_mage, acts7_ranger, acts7_tank, acts7_warrior      # noqa: F401  (each puts its scenes into SCENES)
    t = Take(1 + sum(ord(c) for c in key) % 97)
    SCENES[key](t)
    return t


if __name__ == "__main__":
    import time
    sys.modules["scenes7"] = sys.modules["__main__"]                  # (the acts import this file by its name: one register for all)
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
