"""The pack's models drawn fast (Dec 24, 2026): what blocky.render does, in C (fast3.c), with a sun that throws shadows and a bloom.
For films and for looking at a thing over and over; blocky.render stays the reference for the still boards that exist.

    m = Model.pack("Rpg_Guest_Fire_Hawk")                    one of the pack's models with its texture and clips (or Model(nodes, atlas, clips))
    s = Scene()
    s.add(m, m.pose("Fly", ms), turn=turned(90), size=1.0, at=(x, y, z))      at in blocks, y up; tint=(r, g, b) shares
    im = s.picture(eye, at, fov, (1280, 720), lamps=[((x, y, z), (r, g, b), radius)])      an RGB array

A model's faces are worked out for all its nodes at once, so a scene of thirty models at 1280 x 720 takes about a tenth of a second.
The library is built by gcc on first use into ~/.cache/fragment.
"""
import ctypes
import hashlib
import json
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PX = 64.0                                               # texels to a block
FULL, FLAT, TWO, MIRROR, NOSHADE = 1, 2, 4, 8, 16
_f, _u8, _i = np.ctypeslib.ndpointer(np.float32, flags="C"), np.ctypeslib.ndpointer(np.uint8, flags="C"), np.ctypeslib.ndpointer(np.int32, flags="C")
_lib = None


def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, "fast3.c")
        tag = hashlib.sha1(open(src, "rb").read()).hexdigest()[:12]
        so = os.path.expanduser(f"~/.cache/fragment/fast3-{tag}.so")
        if not os.path.exists(so):
            os.makedirs(os.path.dirname(so), exist_ok=True)
            tmp = f"{so}.{os.getpid()}"
            subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", tmp, src, "-lm"], check=True, stderr=subprocess.DEVNULL)
            os.replace(tmp, so)
        _lib = ctypes.CDLL(so)
        pp, c, fl = ctypes.POINTER(ctypes.c_void_p), ctypes.c_int, ctypes.c_float
        _lib.shade_map.argtypes = [_f, _f, _u8, _i, c, pp, _i, _f, _f, c, c]
        _lib.draw.argtypes = [_f, _f, _f, _u8, _f, _i, c, pp, _i, _f, _f, fl, c, c, _f, _f, _f, fl, fl, _f, ctypes.c_void_p, c, c, fl, fl, _f, c, _f, _f, _f]
    return _lib


# ------------------------------------------------------------------------------------------------ turning
def turned(deg):
    """About the upright: 0 looks along +z, 90 along +x."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def about(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis].astype(float)


def mats(q):
    w, x, y, z = np.moveaxis(np.asarray(q, float), -1, 0)
    n = np.sqrt(w * w + x * x + y * y + z * z)
    n = np.where(n == 0, 1, n)
    w, x, y, z = w / n, x / n, y / n, z / n
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
                     np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
                     np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


# ------------------------------------------------------------------------------------------------ a model
_BOX = {"front": ((0, 0, 1), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))), "back": ((0, 0, -1), ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1))),
        "right": ((1, 0, 0), ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1))), "left": ((-1, 0, 0), ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1))),
        "top": ((0, 1, 0), ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1))), "bottom": ((0, -1, 0), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)))}


def _corners():
    """The corners as blocky.py has them, so that a face's picture lies the same way up."""
    import blocky as B
    return {k: (n, c) for k, (n, c) in B._BOX_FACES.items()}


class Model:
    _kept = {}

    def __init__(self, nodes, atlas, clips=None):
        nodes = nodes["nodes"] if isinstance(nodes, dict) else nodes
        self.atlas = np.ascontiguousarray(np.asarray(atlas, np.uint8))
        if self.atlas.shape[2] == 3:
            self.atlas = np.ascontiguousarray(np.dstack([self.atlas, np.full(self.atlas.shape[:2], 255, np.uint8)]))
        self.clips = clips or {}
        self.names, self.parent, pos, quat, off, seen = [], [], [], [], [], []
        self.index = {}
        box = _corners()
        face_node, corner, normal, layout, flags, stretch, axis = [], [], [], [], [], [], []

        def visit(n, up):
            i = len(self.names)
            self.names.append(n["name"])
            self.index.setdefault(n["name"], []).append(i)
            self.parent.append(up)
            p, o, sh = n["position"], n["orientation"], n.get("shape") or {}
            pos.append((p["x"], p["y"], p["z"]))
            quat.append((o["w"], o["x"], o["y"], o["z"]))
            f = sh.get("offset") or {}
            off.append((f.get("x", 0), f.get("y", 0), f.get("z", 0)))
            kind = sh.get("type", "none")
            seen.append(kind in ("box", "quad") and sh.get("visible", True))
            if kind in ("box", "quad"):
                st, size = sh.get("stretch") or {"x": 1, "y": 1, "z": 1}, sh["settings"]["size"]
                sx, sy, sz = size["x"], size["y"], size.get("z", 0)
                fl = {"fullbright": FULL, "flat": FLAT}.get(sh.get("shadingMode", "flat"), 0) | (TWO if sh.get("doubleSided") else 0)
                dims = {"front": (sx, sy), "back": (sx, sy), "left": (sz, sy), "right": (sz, sy), "top": (sx, sz), "bottom": (sx, sz)}
                faces = box if kind == "box" else {"front": ((0, 0, 1), ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)))}
                for name, (nrm, cs) in faces.items():
                    lay = sh["textureLayout"].get(name)
                    if lay is None:
                        continue
                    m = bool((lay.get("mirror") or {}).get("x"))
                    face_node.append(i)
                    corner.append([[c[0] * sx / 2, c[1] * sy / 2, c[2] * sz / 2] for c in cs])
                    normal.append(nrm)
                    layout.append((lay["offset"]["x"] - (dims[name][0] if m else 0), lay["offset"]["y"], dims[name][0], dims[name][1]))
                    flags.append(fl | (MIRROR if m else 0))
                    stretch.append((st["x"], st["y"], st["z"]))
            for c in n.get("children") or []:
                visit(c, i)

        for n in nodes:
            visit(n, -1)
        self.pos, self.quat, self.off, self.seen = np.array(pos, float), np.array(quat, float), np.array(off, float), np.array(seen)
        self.fn = np.array(face_node, int)
        self.corner, self.normal = np.array(corner, float).reshape(-1, 4, 3), np.array(normal, float).reshape(-1, 3)
        self.layout, self.flags, self.stretch = np.array(layout, np.float32).reshape(-1, 4), np.array(flags, np.uint8), np.array(stretch, float).reshape(-1, 3)
        self._rest = None

    @staticmethod
    def pack(name, repo=REPO):
        """One of the pack's models by its asset's name (Rpg_...), with its texture and every clip."""
        path = f"{repo}/assets/Server/Models/{name}.json"
        stamp = (path, os.path.getmtime(path))
        asset = json.load(open(path))
        common = f"{repo}/assets/Common/"
        files = [common + asset["Model"], common + asset["Texture"]] + [common + v["Animations"][0]["Animation"] for v in (asset.get("AnimationSets") or {}).values()]
        stamp += tuple(os.path.getmtime(f) for f in files)
        if Model._kept.get(name, (None,))[0] != stamp:
            clips = {k: json.load(open(common + v["Animations"][0]["Animation"])) for k, v in (asset.get("AnimationSets") or {}).items()}
            m = Model(json.load(open(files[0])), np.array(Image.open(files[1]).convert("RGBA")), clips)
            m.asset = asset
            Model._kept[name] = (stamp, m)
        return Model._kept[name][1]

    def pose(self, clip, ms, loops=None):
        """Where a clip has its nodes, ms after it began. A clip whose name begins with Loop, Fly or Idle goes round; loops says otherwise."""
        import blocky as B
        c = self.clips.get(clip) or (self.clips.get("Loop") or next(iter(self.clips.values()), None))
        if c is None:
            return {}
        frame = ms * 60 / 1000
        round_ = clip.startswith(("Loop", "Fly", "Idle")) if loops is None else loops
        frame = frame % c["duration"] if round_ else min(max(frame, 0), c["duration"])
        return B.sample_anim(c, frame)

    def faces(self, pose=None):
        """Corners, normals, places in the texture and flags of what is seen, in the model's own texels."""
        if not pose and self._rest is not None:
            return self._rest
        pos, quat, seen, st, lay = self.pos, self.quat, self.seen, self.stretch, self.layout
        if pose:
            pos, quat, seen = pos.copy(), quat.copy(), seen.copy()
            mul, uv = None, None
            for name, e in pose.items():
                for i in self.index.get(name, ()):
                    pos[i] += e[0]
                    quat[i] = qmul(quat[i], e[1])
                    x = e[2] if len(e) > 2 else {}
                    if "visible" in x:
                        seen[i] = bool(x["visible"]) and (self.fn == i).any()
                    if "stretch" in x:
                        if mul is None:
                            mul = np.ones((len(self.names), 3))
                        mul[i] = x["stretch"]
                    if x.get("uv"):
                        if uv is None:
                            uv = np.zeros((len(self.names), 2), np.float32)
                        uv[i] = (x["uv"][0], -x["uv"][1])
            if mul is not None:
                st = st * mul[self.fn]
            if uv is not None:
                lay = lay.copy()
                lay[:, :2] += uv[self.fn]
        r = mats(quat)
        rw, tw = np.empty_like(r), np.empty_like(pos)
        for i, p in enumerate(self.parent):
            if p < 0:
                rw[i], tw[i] = r[i], pos[i]
            else:
                rw[i] = rw[p] @ r[i]
                tw[i] = tw[p] + rw[p] @ (self.off[p] + pos[i])
        self.last = (rw, tw)
        fn = self.fn
        keep = seen[fn] & (np.abs(st).max(1) > 1e-3)
        fn = fn[keep]
        v = (self.corner[keep] * st[keep][:, None, :] + self.off[fn][:, None, :]) @ np.swapaxes(rw[fn], 1, 2) + tw[fn][:, None, :]
        n = np.einsum("nij,nj->ni", rw[fn], self.normal[keep] * np.where(st[keep] < 0, -1, 1))
        out = (v, n, lay[keep], self.flags[keep])
        if not pose:
            self._rest = out
        return out

    def node(self, name):
        """Where a node was in the last faces(): its turn and its place, texels."""
        i = self.index[name][0]
        return self.last[0][i], self.last[1][i]


# ------------------------------------------------------------------------------------------------ a scene
DAY = dict(sun=(-0.52, 0.80, 0.42), ambient=(0.52, 0.56, 0.64), diffuse=(0.66, 0.60, 0.48), top=(120, 176, 232), low=(196, 222, 236))
NIGHT = dict(sun=(0.35, 0.80, 0.45), ambient=(0.17, 0.20, 0.33), diffuse=(0.16, 0.20, 0.32), top=(14, 18, 42), low=(30, 38, 74))


def light(hour):
    """The day's light at an hour, 12 the brightest."""
    from_noon = min(abs(hour - 12), 24 - abs(hour - 12))
    k = max(0.0, min(1.0, (from_noon - 6) / 5))
    return {a: tuple(DAY[a][i] * (1 - k) + NIGHT[a][i] * k for i in range(3)) for a in DAY}


class Scene:
    def __init__(self):
        self.v, self.n, self.l, self.f, self.c, self.t, self.tex, self.at = [], [], [], [], [], [], [], {}
        self.lamps = []

    def texture(self, atlas):
        k = id(atlas)
        if k not in self.at:
            self.at[k] = len(self.tex)
            self.tex.append(atlas)
        return self.at[k]

    def faces(self, faces, atlas, turn=None, size=1.0, at=(0, 0, 0), tint=None, extra=0):
        v, n, l, f = faces
        if len(v) == 0:
            return
        turn = np.eye(3) if turn is None else turn
        self.v.append((v * size) @ turn.T + np.asarray(at, float) * PX)
        self.n.append(n @ turn.T)
        self.l.append(l)
        self.f.append(f | extra if extra else f)
        self.c.append(np.broadcast_to(np.asarray((1, 1, 1) if tint is None else tint, np.float32), (len(v), 3)))
        self.t.append(np.full(len(v), self.texture(atlas), np.int32))

    def add(self, model, pose=None, turn=None, size=1.0, at=(0, 0, 0), tint=None, extra=0):
        self.faces(model.faces(pose), model.atlas, turn, size, at, tint, extra)
        lamp = (getattr(model, "asset", None) or {}).get("Light")
        if lamp:
            c = lamp.get("Color", "#fff").lstrip("#")
            c = [int(x * (2 if len(c) == 3 else 1), 16) / 255 for x in (c if len(c) == 3 else (c[:2], c[2:4], c[4:6]))]
            self.lamps.append((np.asarray(at, float) + (0, 0.8, 0), np.array(c) * 0.9, float(lamp.get("Radius", 3)) * 1.6))

    def picture(self, eye, at, fov, size=(1280, 720), ssaa=2, day=None, bloom=0.55, shadows=True, cut=None, raw=False):
        """An RGB picture. eye and at in blocks; fov: the picture's height in degrees; cut: (x, y, half) as forms_sheet.part gives it."""
        day = day or DAY
        L = lib()
        W, H = size[0] * ssaa, size[1] * ssaa
        v = np.ascontiguousarray(np.concatenate(self.v), np.float32)
        n = np.ascontiguousarray(np.concatenate(self.n), np.float32)
        lay, fl = np.ascontiguousarray(np.concatenate(self.l), np.float32), np.ascontiguousarray(np.concatenate(self.f), np.uint8)
        tint, tid = np.ascontiguousarray(np.concatenate(self.c), np.float32), np.ascontiguousarray(np.concatenate(self.t), np.int32)
        ptr = (ctypes.c_void_p * len(self.tex))(*[a.ctypes.data for a in self.tex])
        wh = np.array([[a.shape[1], a.shape[0]] for a in self.tex], np.int32)
        eye, at = np.asarray(eye, float), np.asarray(at, float)
        ahead = (at - eye) / np.linalg.norm(at - eye)
        right = np.cross(ahead, (0, 1, 0))
        right /= np.linalg.norm(right)
        up = np.cross(right, ahead)
        if cut is not None:                             # a part of the fight's picture, seen from the same eye
            look = ahead + cut[0] * right + cut[1] * up
            fov = 2 * math.degrees(math.atan(cut[2] / math.sqrt(1 + cut[0] ** 2 + cut[1] ** 2)))
            ahead = look / np.linalg.norm(look)
            right = np.cross(ahead, (0, 1, 0))
            right /= np.linalg.norm(right)
            up = np.cross(right, ahead)
        e = eye * PX
        view = np.array([[*right, -right @ e], [*up, -up @ e], [*(-ahead), ahead @ e]], np.float32)
        focal = (H / 2) / math.tan(math.radians(fov) / 2)
        sun = np.asarray(day["sun"], float) / np.linalg.norm(day["sun"])
        m, mp, side = np.zeros((3, 4), np.float32), None, 0
        if shadows:
            mid = (eye + ahead * (np.linalg.norm(at - eye))) * PX
            a = np.cross((0, 1, 0), sun)
            a /= np.linalg.norm(a)
            b = np.cross(sun, a)
            side, reach = 1536, 13 * PX
            k = side / (2 * reach)
            m = np.array([[*(a * k), side / 2 - a @ mid * k], [*(b * k), side / 2 - b @ mid * k], [*(-sun), sun @ mid]], np.float32)
            mp = np.full((side, side), 1e9, np.float32)
            L.shade_map(v, lay, fl, tid, len(v), ptr, wh.reshape(-1), m.reshape(-1), mp.reshape(-1), side, side)
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        rgb = np.ascontiguousarray(np.broadcast_to(np.asarray(day["top"], np.float32) * (1 - g) + np.asarray(day["low"], np.float32) * g, (H, W, 3)).copy())
        emis, z = np.zeros((H, W, 3), np.float32), np.full((H, W), 1e9, np.float32)
        lamps = np.array([[*(np.asarray(p, float) * PX), *c, r * PX] for p, c, r in self.lamps], np.float32).reshape(-1, 7)
        amb, dif = np.array(day["ambient"], np.float32), np.array(day["diffuse"], np.float32)
        L.draw(v, n, lay, fl, tint, tid, len(v), ptr, wh.reshape(-1), view.reshape(-1), np.asarray(e, np.float32), focal, W, H, np.asarray(sun, np.float32), amb, dif,
               float((amb + dif * 0.72).mean() * 0.99), 1.06, m.reshape(-1), mp.ctypes.data if mp is not None else None, side, side, 2.2, 0.62,
               lamps.reshape(-1) if len(lamps) else np.zeros(7, np.float32), len(lamps), rgb.reshape(-1), emis.reshape(-1), z.reshape(-1))
        if ssaa > 1:
            rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA)
        if bloom:
            q = (max(1, size[0] // 4), max(1, size[1] // 4))
            s = cv2.resize(emis, q, interpolation=cv2.INTER_AREA)
            near, far = cv2.GaussianBlur(s, (0, 0), q[1] * 0.012 + 0.6), cv2.GaussianBlur(s, (0, 0), q[1] * 0.045 + 1)
            rgb += cv2.resize(near * (0.34 * bloom) + far * (0.60 * bloom), size, interpolation=cv2.INTER_LINEAR)
        out = np.clip(rgb, 0, 255).astype(np.uint8)
        return (out, z) if raw else out


if __name__ == "__main__":
    import sys
    import time
    m = Model.pack(sys.argv[1] if len(sys.argv) > 1 else "Rpg_Guest_Fire_Hawk")
    t = time.time()
    for i in range(20):
        s = Scene()
        s.add(m, m.pose("Fly" if "Fly" in m.clips else "Loop", i * 50), turned(60), 1.0, (0, 0.4, 0))
        im = s.picture((2.2, 2.4, 3.4), (0, 0.8, 0), 40, (640, 480))
    print("a picture in %.3f s" % ((time.time() - t) / 20))
    Image.fromarray(im).save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/fast3.png")
