"""Minimal toolkit for Hytale .blockymodel / .blockyanim files.

(Copied on 2026-11-30 from fragment-fishing, fishlab/blocky.py, where it builds and renders that project's creatures.
One change here: render(..., alpha=True) gives the picture cut out on nothing. Models, clips and renders of our own
art only: a hero's bust today, a clip written for a creature's own parts later.)

Format rules follow the official Blockbench Hytale plugin (JannisX11/hytale-blockbench-plugin):
  * node transform  = T(parent.shape.offset + position) * R(orientation)
  * shape mesh      = node transform * T(shape.offset) * S(shape.stretch)
  * 1 model unit = 1 texture pixel; character format = 64 units per block
  * face UV rect size = shape size (pre-stretch); offset = rect top-left in texture
  * animation time is in frames at 60 fps; deltas are relative to the bind pose,
    orientation = bind (x) delta, position = bind + delta
"""
import json
import math

import numpy as np
from PIL import Image

FPS = 60
MAX_NODES = 255

# ---------------------------------------------------------------- quaternions (w, x, y, z)
QI = (1.0, 0.0, 0.0, 0.0)


def q_axis(axis, deg):
    a = math.radians(deg) / 2
    s = math.sin(a)
    ax = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return (math.cos(a), ax[0] * s, ax[1] * s, ax[2] * s)


def q_mul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (
        aw * bw - ax * bx - ay * by - az * bz,
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
    )


def q_euler(x=0.0, y=0.0, z=0.0):
    """Yaw (y) * pitch (x) * roll (z), applied in the node's local frame."""
    return q_mul(q_mul(q_axis("y", y), q_axis("x", x)), q_axis("z", z))


def q_norm(q):
    n = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / n for c in q)


def q_slerp(a, b, t):
    dot = sum(x * y for x, y in zip(a, b))
    if dot < 0:
        b = tuple(-c for c in b)
        dot = -dot
    if dot > 0.9995:
        return q_norm(tuple(x + (y - x) * t for x, y in zip(a, b)))
    th = math.acos(dot)
    s = math.sin(th)
    wa, wb = math.sin((1 - t) * th) / s, math.sin(t * th) / s
    return tuple(wa * x + wb * y for x, y in zip(a, b))


def q_to_mat(q):
    w, x, y, z = q_norm(q)
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def mat_t(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def mat_r(q):
    m = np.eye(4)
    m[:3, :3] = q_to_mat(q)
    return m


def mat_s(v):
    return np.diag([v[0], v[1], v[2], 1.0])


# ---------------------------------------------------------------- model building
FACE_DIMS = {  # (width axis, height axis) of each face's texture rect, by box size index
    "front": (0, 1), "back": (0, 1), "left": (2, 1), "right": (2, 1), "top": (0, 2), "bottom": (0, 2),
}


class Shape:
    def __init__(self, kind="none", size=(0, 0, 0), offset=(0, 0, 0), stretch=(1, 1, 1),
                 painter=None, shading="flat", double_sided=False, transparent=False, faces=None, frames=1, mirror=False):
        self.kind = kind
        self.frames = int(frames)  # >1: each face gets a vertical strip of frames; the layout points at the middle one
        self.size = tuple(int(round(s)) for s in size)
        self.offset = tuple(float(o) for o in offset)
        self.stretch = tuple(float(s) for s in stretch)
        self.painter = painter  # painter(face_name, w, h) -> RGBA uint8 array (h, w, 4)
        self.shading = shading
        self.double_sided = double_sided
        self.transparent = transparent
        self.mirror = mirror                    # its texture the other way round (a quad's, or every face of a box)
        if faces is None:
            faces = ["front"] if kind == "quad" else (list(FACE_DIMS) if kind == "box" else [])
        self.faces = faces
        self.layout = {}  # face -> (x, y) atlas offset, filled by pack()

    def face_rect(self, face):
        if self.kind == "quad":
            return self.size[0], self.size[1]
        a, b = FACE_DIMS[face]
        return self.size[a], self.size[b]

    def frame_stride(self):
        """Rows between flipbook frames: one UV offset of this many pixels reaches the next frame on every face."""
        return max(self.face_rect(f)[1] for f in self.faces)


class Node:
    def __init__(self, name, pivot=(0, 0, 0), rot=QI, shape=None):
        self.name = name
        self.pivot = tuple(float(p) for p in pivot)  # pivot in parent's local frame, relative to parent pivot
        self.rot = rot
        self.shape = shape or Shape()
        self.children = []

    def add(self, child):
        self.children.append(child)
        return child

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


def count_nodes(roots):
    return sum(1 for r in roots for _ in r.walk())


def mirrored(model, clip):
    """A model and its clip the other way round (left for right), on the same texture: places and turns across the
    model's middle, every face's texture read from its other side, a box's left face for its right. Both as JSON."""
    def turn(q):
        return {"x": q["x"], "y": -q["y"], "z": -q["z"], "w": q["w"]}

    def flip(node):
        n = dict(node)
        n["position"] = dict(node["position"], x=-node["position"]["x"] + 0.0)
        n["orientation"] = turn(node["orientation"])
        sh = dict(node["shape"])
        sh["offset"] = dict(sh["offset"], x=-sh["offset"]["x"] + 0.0)
        lay = {}
        size = (sh.get("settings") or {}).get("size") or {}
        for face, at in sh.get("textureLayout", {}).items():
            other = {"left": "right", "right": "left"}.get(face, face)
            wide = size.get("z", 0) if face in ("left", "right") else size.get("x", 0)
            on = at["mirror"]["x"]
            lay[other] = dict(at, offset=dict(at["offset"], x=at["offset"]["x"] + (-wide if on else wide)), mirror=dict(at["mirror"], x=not on))
        sh["textureLayout"] = lay
        n["shape"] = sh
        if node.get("children"):
            n["children"] = [flip(c) for c in node["children"]]
        return n
    out = dict(model, nodes=[flip(n) for n in model["nodes"]])
    tracks = {}
    for name, tr in clip["nodeAnimations"].items():
        t = dict(tr)
        t["position"] = [dict(k, delta=dict(k["delta"], x=-k["delta"]["x"] + 0.0)) for k in tr["position"]]
        t["orientation"] = [dict(k, delta=turn(k["delta"])) for k in tr["orientation"]]
        tracks[name] = t
    return out, dict(clip, nodeAnimations=tracks)


def pack_atlas(roots, width=512, pad=1):
    """Shelf-pack every face rect; returns (atlas RGBA array, width, height)."""
    items = []
    for r in roots:
        for n in r.walk():
            s = n.shape
            if s.kind in ("box", "quad"):
                for f in s.faces:
                    w, h = s.face_rect(f)
                    if w > 0 and h > 0:
                        items.append(((s.frame_stride() * s.frames) if s.frames > 1 else h, w, n, f))
    items.sort(key=lambda it: (-it[0], -it[1]))
    # skyline bottom-left packing: much tighter than shelves when rect heights vary a lot
    sky = [(0, 0, width)]  # segments (x, y, w) of the current top contour
    placed = []

    def fit(i, w):
        x = sky[i][0]
        if x + w > width:
            return None
        y, rem, j = sky[i][1], w, i
        while rem > 0:
            if j >= len(sky):
                return None
            y = max(y, sky[j][1])
            rem -= sky[j][2]
            j += 1
        return y

    for h, w, n, f in items:
        best = None
        for i in range(len(sky)):
            y = fit(i, w + pad)
            if y is not None and (best is None or y + h < best[0] + best[2] or (y + h == best[0] + best[2] and sky[i][0] < best[1])):
                best = (y, sky[i][0], h)
        y, x, _ = best
        placed.append((x, y, w, h, n, f))
        top = y + h + pad
        new_sky, nx0, nx1 = [], x, x + w + pad
        for sx, sy, sw in sky:
            a0, a1 = sx, sx + sw
            if a1 <= nx0 or a0 >= nx1:
                new_sky.append((sx, sy, sw))
                continue
            if a0 < nx0:
                new_sky.append((a0, sy, nx0 - a0))
            if a1 > nx1:
                new_sky.append((nx1, sy, a1 - nx1))
        new_sky.append((nx0, top, nx1 - nx0))
        new_sky.sort()
        merged = []
        for seg in new_sky:
            if merged and merged[-1][1] == seg[1] and merged[-1][0] + merged[-1][2] == seg[0]:
                merged[-1] = (merged[-1][0], seg[1], merged[-1][2] + seg[2])
            else:
                merged.append(seg)
        sky = merged
    y = shelf_h = 0
    for x0, y0, w0, h0, _, _ in placed:
        shelf_h = max(shelf_h, y0 + h0)
    total_h = shelf_h
    height = 1
    while height < total_h:
        height *= 2
    atlas = np.zeros((height, width, 4), dtype=np.uint8)
    for x, y, w, h, n, f in placed:
        fr = n.shape.frames
        fh = n.shape.frame_stride() if fr > 1 else h
        if fr > 1:
            fw_, fhh = n.shape.face_rect(f)
            img = np.zeros((h, w, 4), np.uint8)
            for k in range(fr):
                img[k * fh:k * fh + fhh] = n.shape.painter(f, fw_, fhh, frame=k)
        else:
            img = n.shape.painter(f, w, h) if n.shape.painter else np.full((h, w, 4), 255, np.uint8)
        assert img.shape == (h, w, 4), (n.name, f, img.shape, (h, w))
        atlas[y:y + h, x:x + w] = img
        if pad:  # bleed edges into the padding so mipmaps don't pick up seams
            if x + w < width:
                atlas[y:y + h, x + w] = np.where(img[:, -1, 3:] > 0, img[:, -1], 0)
            if y + h < height:
                atlas[y + h, x:x + w] = np.where(img[-1, :, 3:] > 0, img[-1], 0)
        n.shape.layout[f] = (x, y + fh * (fr // 2))
    return atlas, width, height


def _vec(v):
    return {"x": round(v[0], 4), "y": round(v[1], 4), "z": round(v[2], 4)}


def to_json(roots, fmt="character"):
    counter = [0]

    def emit(node, parent):
        counter[0] += 1
        parent_off = parent.shape.offset if parent else (0, 0, 0)
        pos = tuple(p - o for p, o in zip(node.pivot, parent_off))
        s = node.shape
        shape = {
            "type": s.kind,
            "offset": _vec(s.offset),
            "stretch": _vec(s.stretch),
            "settings": {"isPiece": False},
            "textureLayout": {},
            "unwrapMode": "custom",
            "visible": True,
            "doubleSided": s.double_sided,
            "shadingMode": s.shading,
        }
        if s.kind == "box":
            shape["settings"] = {"isPiece": False, "size": {"x": s.size[0], "y": s.size[1], "z": s.size[2]}}
        elif s.kind == "quad":
            shape["settings"] = {"isPiece": False, "size": {"x": s.size[0], "y": s.size[1]}, "normal": "+Z"}
        for f, (ox, oy) in s.layout.items():
            # a mirrored face starts at its rect's right edge and reads leftward (1,686 of the game's own mirrored faces
            # can only be read so, 2 only the other way; Assets.zip 0.8.3, Dec 21)
            face = {"offset": {"x": ox + (s.face_rect(f)[0] if s.mirror else 0), "y": oy}, "mirror": {"x": s.mirror, "y": False}, "angle": 0}
            if s.transparent:
                face["transparent"] = True
            shape["textureLayout"][f] = face
        w, x, y, z = q_norm(node.rot)
        out = {
            "id": str(counter[0]),
            "name": node.name,
            "position": _vec(pos),
            "orientation": {"x": round(x, 6), "y": round(y, 6), "z": round(z, 6), "w": round(w, 6)},
            "shape": shape,
        }
        if node.children:
            out["children"] = [emit(c, node) for c in node.children]
        return out

    return {"nodes": [emit(r, None) for r in roots], "format": fmt, "lod": "auto"}


# ---------------------------------------------------------------- animation
class Anim:
    def __init__(self, duration_frames, hold_last=False):
        self.duration = int(duration_frames)
        self.hold_last = hold_last
        self.tracks = {}  # name -> {"orientation": [(t, q)], "position": [(t, v)]}

    def rot(self, node_name, frame, q, smooth=True):
        self.tracks.setdefault(node_name, {"orientation": [], "position": []})["orientation"].append((int(frame), q, smooth))

    def pos(self, node_name, frame, v, smooth=True):
        self.tracks.setdefault(node_name, {"orientation": [], "position": []})["position"].append((int(frame), v, smooth))

    def _tr(self, node_name):
        return self.tracks.setdefault(node_name, {"orientation": [], "position": []})

    def stretch(self, node_name, frame, v, smooth=True):
        self._tr(node_name).setdefault("stretch", []).append((int(frame), v, smooth))

    def visible(self, node_name, frame, on):
        self._tr(node_name).setdefault("visible", []).append((int(frame), bool(on)))

    def uv(self, node_name, frame, dx, dy):
        """UV offset in texture pixels (file convention: +y moves the sampling window up)."""
        self._tr(node_name).setdefault("uv", []).append((int(frame), (int(dx), int(dy))))

    def to_json(self):
        nodes = {}
        for name, tr in self.tracks.items():
            ori = []
            for t, q, sm in sorted(tr["orientation"], key=lambda k: k[0]):
                w, x, y, z = q_norm(q)
                ori.append({"time": t, "delta": {"x": round(x, 6), "y": round(y, 6), "z": round(z, 6), "w": round(w, 6)},
                            "interpolationType": "smooth" if sm else "linear"})
            pos = []
            for t, v, sm in sorted(tr["position"], key=lambda k: k[0]):
                pos.append({"time": t, "delta": _vec(v), "interpolationType": "smooth" if sm else "linear"})
            st = [{"time": t, "delta": _vec(v), "interpolationType": "smooth" if sm else "linear"}
                  for t, v, sm in sorted(tr.get("stretch", []), key=lambda k: k[0])]
            vis = [{"time": t, "delta": on, "interpolationType": "linear"}
                   for t, on in sorted(tr.get("visible", []), key=lambda k: k[0])]
            uvo = [{"time": t, "delta": {"x": d[0], "y": d[1]}, "interpolationType": "linear"}
                   for t, d in sorted(tr.get("uv", []), key=lambda k: k[0])]
            nodes[name] = {"position": pos, "orientation": ori, "shapeStretch": st, "shapeVisible": vis,
                           "shapeUvOffset": uvo}
        return {"formatVersion": 1, "duration": self.duration, "holdLastKeyframe": self.hold_last, "nodeAnimations": nodes}


class AbsAnim(Anim):
    """A clip whose rot() takes a node's whole orientation in its parent's frame, the way the build sets it.

    The format wants a delta: the game shows bind * key (the Blockbench plugin reads the field as `delta`), so a key
    that repeats the bind rotation doubles it (the Riptide Fry's riptide curled twice over, the otter's tail sat at
    -44 degrees for -22; `anim_audit.py` finds these). rot() stores conj(bind) * q; drot() stores a delta as it is
    (a wiggle on top of the rest pose). Use this class for any node that has a rest rotation."""

    def __init__(self, duration_frames, roots, hold_last=False):
        super().__init__(duration_frames, hold_last)
        self.rest = {}
        for root in (roots if isinstance(roots, (list, tuple)) else [roots]):
            for n in root.walk():
                self.rest[n.name] = n.rot

    def rot(self, node_name, frame, q, smooth=True):
        r = self.rest.get(node_name, QI)
        super().rot(node_name, frame, q_mul((r[0], -r[1], -r[2], -r[3]), q), smooth)

    def drot(self, node_name, frame, q, smooth=True):
        super().rot(node_name, frame, q, smooth)


def sample_anim(anim_json, frame):
    """Return {name: (dpos, dquat)} at a frame (loops unless holdLastKeyframe)."""
    dur = anim_json["duration"]
    if not anim_json.get("holdLastKeyframe"):
        frame = frame % dur if dur else 0
    pose = {}

    def ease(t):
        return t * t * (3 - 2 * t)

    for name, tr in anim_json["nodeAnimations"].items():
        dq, dp = QI, (0.0, 0.0, 0.0)
        ks = tr.get("orientation") or []
        if ks:
            dq = _sample(ks, frame, lambda d: (d["w"], d["x"], d["y"], d["z"]), q_slerp, ease)
        ks = tr.get("position") or []
        if ks:
            dp = _sample(ks, frame, lambda d: (d["x"], d["y"], d["z"]),
                         lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)), ease)
        extra = {}
        ks = tr.get("shapeStretch") or []
        if ks:
            extra["stretch"] = _sample(ks, frame, lambda d: (d["x"], d["y"], d["z"]),
                                       lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)), ease)
        ks = tr.get("shapeVisible") or []
        if ks:
            extra["visible"] = _step(ks, frame, lambda d: bool(d), True)
        ks = tr.get("shapeUvOffset") or []
        if ks:
            extra["uv"] = _step(ks, frame, lambda d: (d["x"], d["y"]), (0, 0))
        pose[name] = (dp, dq, extra)
    return pose


def _step(keys, frame, get, default):
    """Stepped channel: the value of the last key at or before `frame` (matches the official plugin)."""
    val = default
    for k in keys:
        if k["time"] <= frame:
            val = get(k["delta"])
    return val


def _sample(keys, frame, get, lerp, ease):
    if frame <= keys[0]["time"]:
        return get(keys[0]["delta"])
    for a, b in zip(keys, keys[1:]):
        if a["time"] <= frame <= b["time"]:
            span = b["time"] - a["time"]
            t = (frame - a["time"]) / span if span else 0.0
            if a.get("interpolationType") == "smooth" and b.get("interpolationType") == "smooth":
                t = ease(t)
            return lerp(get(a["delta"]), get(b["delta"]), t)
    return get(keys[-1]["delta"])


# ---------------------------------------------------------------- reading + flattening (straight from the JSON)
_BOX_FACES = {  # (normal, 4 corners as (sx, sy, sz) signs, UV corners bl, br, tr, tl)
    "front": ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]),
    "back": ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
    "right": ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]),
    "left": ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
    "top": ((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]),
    "bottom": ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
}
_QUAD_UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def flatten(model_json, pose=None, texture_id=0, joints=None):
    """World-space faces: list of dicts with verts (4x3), uvs (4x2), layout, normal, shading, double, tex.
    If `joints` is a list, (name, world pivot, parent world pivot) tuples are appended to it."""
    pose = pose or {}
    faces = []

    def visit(node, parent_world, parent_off, parent_pivot=None):
        p = node["position"]
        o = node["orientation"]
        q = (o["w"], o["x"], o["y"], o["z"])
        pos = np.array([p["x"], p["y"], p["z"]], float)
        extra = {}
        if node["name"] in pose:
            entry = pose[node["name"]]
            dp, dq = entry[0], entry[1]
            extra = entry[2] if len(entry) > 2 else {}
            pos = pos + np.array(dp)
            q = q_mul(q, dq)
        local = mat_t(np.array(parent_off) + pos) @ mat_r(q)
        world = parent_world @ local
        pivot_w = world[:3, 3].copy()
        if joints is not None:
            joints.append((node["name"], pivot_w, parent_pivot))
        sh = node.get("shape") or {}
        off = sh.get("offset") or {"x": 0, "y": 0, "z": 0}
        off = (off["x"], off["y"], off["z"])
        kind = sh.get("type", "none")
        # an animated visibility wins over the model's default (vanilla: Mug hides Liquid, Mug_Full shows it)
        if kind in ("box", "quad") and extra.get("visible", sh.get("visible", True)):
            st = sh.get("stretch") or {"x": 1, "y": 1, "z": 1}
            mul = extra.get("stretch", (1, 1, 1))
            final = world @ mat_t(off) @ mat_s((st["x"] * mul[0], st["y"] * mul[1], st["z"] * mul[2]))
            uvo = extra.get("uv")
            if uvo:
                sh = dict(sh)
                sh["textureLayout"] = {k: dict(v, offset={"x": v["offset"]["x"] + uvo[0], "y": v["offset"]["y"] - uvo[1]})
                                       for k, v in sh["textureLayout"].items()}
            size = sh["settings"]["size"]
            sx, sy = size["x"], size["y"]
            sz = size.get("z", 0)
            if kind == "box":
                todo = [(f, _BOX_FACES[f]) for f in _BOX_FACES if f in sh["textureLayout"]]
                dims = {"front": (sx, sy), "back": (sx, sy), "left": (sz, sy), "right": (sz, sy),
                        "top": (sx, sz), "bottom": (sx, sz)}
                for f, (nrm, corners) in todo:
                    verts = np.array([[c[0] * sx / 2, c[1] * sy / 2, c[2] * sz / 2, 1] for c in corners])
                    faces.append(_face(final, verts, nrm, sh, f, dims[f], texture_id))
            else:
                verts = np.array([[-sx / 2, -sy / 2, 0, 1], [sx / 2, -sy / 2, 0, 1],
                                  [sx / 2, sy / 2, 0, 1], [-sx / 2, sy / 2, 0, 1]])
                if "front" in sh["textureLayout"]:
                    faces.append(_face(final, verts, (0, 0, 1), sh, "front", (sx, sy), texture_id))
        for c in node.get("children", []) or []:
            visit(c, world, off, pivot_w)

    for n in model_json["nodes"]:
        visit(n, np.eye(4), (0, 0, 0))
    return faces


def project_points(points, eye, target, size, fov=35.0):
    """Screen positions (x, y) for world points, matching render()'s perspective camera."""
    view = look_at(eye, target)
    W, H = size
    focal = (H / 2) / math.tan(math.radians(fov) / 2)
    out = []
    for p in points:
        c = view @ np.r_[p, 1.0]
        z = -c[2]
        out.append((W / 2 + focal * c[0] / z, H / 2 - focal * c[1] / z))
    return out


def _face(final, verts, nrm, sh, fname, dims, tex):
    wv = (final @ verts.T).T[:, :3]
    n3 = final[:3, :3] @ np.array(nrm, float)
    n3 = n3 / (np.linalg.norm(n3) or 1)
    lay = sh["textureLayout"][fname]
    uvs, ox = np.array(_QUAD_UV, float), lay["offset"]["x"]
    if (lay.get("mirror") or {}).get("x"):
        uvs[:, 0] = 1 - uvs[:, 0]
        ox -= dims[0]
    return {"verts": wv, "uvs": uvs, "normal": n3,
            "layout": (ox, lay["offset"]["y"], dims[0], dims[1]),
            "shading": sh.get("shadingMode", "flat"), "double": sh.get("doubleSided", False), "tex": tex}


# ---------------------------------------------------------------- software renderer
def look_at(eye, target, up=(0, 1, 0)):
    eye, target, up = map(lambda v: np.array(v, float), (eye, target, up))
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m


def render(faces, textures, eye, target, size=(900, 900), fov=35.0, ssaa=2,
           bg_top=(196, 236, 230), bg_bottom=(120, 190, 190), light_dir=(-0.45, 0.85, 0.55),
           ambient=0.62, diffuse=0.42, ortho_height=None, ambient_rgb=None, diffuse_rgb=None, lights=None,
           bloom=0.0, bloom_radius=0.035, fullbright_gain=1.08, sprites=None, flat_light=None, alpha=False):
    """lights: [(pos, (r,g,b) 0..1, radius_units)] point lights (Hytale ModelAsset Light / DynamicLight preview).
    bloom: strength of a glow halo around fullbright texels (preview of the engine's bloom; approximate).
    sprites: [(pos, size_units, (r,g,b), alpha, additive)] camera-facing particles drawn after geometry."""
    W, H = size[0] * ssaa, size[1] * ssaa
    emis = np.zeros((H, W, 3), np.float32) if bloom else None
    view = look_at(eye, target)
    img = np.zeros((H, W, 3), np.float32)
    grad = np.linspace(0, 1, H)[:, None]
    img[:] = (np.array(bg_top) * (1 - grad) + np.array(bg_bottom) * grad)[:, None, :]
    zbuf = np.full((H, W), np.inf, np.float32)
    L = np.array(light_dir, float)
    L /= np.linalg.norm(L)
    focal = (H / 2) / math.tan(math.radians(fov) / 2)
    eye_v = np.array(eye, float)

    for fc in faces:
        tex = textures[fc["tex"]]
        th, tw = tex.shape[:2]
        v4 = np.c_[fc["verts"], np.ones(4)]
        cam = (view @ v4.T).T[:, :3]
        if np.any(cam[:, 2] > -1.0):
            continue  # behind / at the camera
        center = fc["verts"].mean(axis=0)
        to_eye = eye_v - center
        facing = float(np.dot(fc["normal"], to_eye))
        if facing <= 0 and not fc["double"]:
            continue
        n = fc["normal"] if facing > 0 else -fc["normal"]
        emissive = fc["shading"] == "fullbright"
        if emissive:
            light = fullbright_gain
        elif flat_light is not None and fc["shading"] == "flat":
            light = flat_light       # Hytale "flat" shading: no side shading, the texture carries the form
        elif ambient_rgb is not None:
            light = np.array(ambient_rgb, float) + np.array(diffuse_rgb, float) * max(0.0, float(np.dot(n, L)))
        else:
            light = ambient + diffuse * max(0.0, float(np.dot(n, L)))
        if lights and not emissive:
            light = np.broadcast_to(np.asarray(light, float), (3,)).copy()
            for lp, lc, lr in lights:
                v = np.asarray(lp, float) - center
                d = float(np.linalg.norm(v)) or 1e-6
                att = max(0.0, 1.0 - d / lr) ** 2
                if att > 0:
                    light += np.asarray(lc, float) * att * (0.35 + 0.65 * max(0.0, float(np.dot(n, v / d))))
        if ortho_height:
            sx = W / 2 + cam[:, 0] * (H / ortho_height)
            sy = H / 2 - cam[:, 1] * (H / ortho_height)
            iw = np.ones(4)
            depth_v = -cam[:, 2]
        else:
            z = -cam[:, 2]
            sx = W / 2 + focal * cam[:, 0] / z
            sy = H / 2 - focal * cam[:, 1] / z
            iw = 1.0 / z
            depth_v = z
        ox, oy, fw, fh = fc["layout"]
        for tri in ((0, 1, 2), (0, 2, 3)):
            _raster(img, zbuf, sx[list(tri)], sy[list(tri)], iw[list(tri)], depth_v[list(tri)],
                    fc["uvs"][list(tri)], tex, ox, oy, fw, fh, light, ortho_height is not None,
                    emis if emissive else None)

    if sprites:
        _draw_sprites(img, zbuf, sprites, view, focal, W, H, emis)
    if bloom:
        from PIL import ImageFilter
        e = Image.fromarray(np.clip(emis, 0, 255).astype(np.uint8), "RGB")
        r1, r2 = max(1, int(H * bloom_radius * 0.35)), max(2, int(H * bloom_radius))
        b1 = np.asarray(e.filter(ImageFilter.GaussianBlur(r1)), np.float32)
        b2 = np.asarray(e.filter(ImageFilter.GaussianBlur(r2)), np.float32)
        img += bloom * (0.55 * b1 + 0.9 * b2)
    out = np.clip(img, 0, 255).astype(np.uint8)
    im = Image.fromarray(out, "RGB")
    if alpha:                                               # cut out: only what a face covered
        im = im.convert("RGBA")
        im.putalpha(Image.fromarray((np.isfinite(zbuf) * 255).astype(np.uint8), "L"))
    if ssaa > 1:
        im = im.resize(size, Image.LANCZOS)
    return im


def _homography(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    h = np.linalg.solve(np.array(A, float), np.array(dst, float).reshape(-1))
    return np.append(h, 1.0).reshape(3, 3)


_UNIT_SQ = ((0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))  # texture (s, t) of c-u-v, c+u-v, c+u+v, c-u+v


def _draw_quad(img, zbuf, q, view, focal, W, H, emis):
    """Textured particle quad: q = {c, u, v (half-axes, world), tex (h,w,4 float 0..1), rgb (0..255), alpha, add}."""
    c, au, av = (np.asarray(q[k], float) for k in ("c", "u", "v"))
    corners = (c - au - av, c + au - av, c + au + av, c - au + av)
    pts, zs = [], []
    for p in corners:
        k = view @ np.r_[p, 1.0]
        z = -k[2]
        if z <= 1.0:
            return
        zs.append(z)
        pts.append((W / 2 + focal * k[0] / z, H / 2 - focal * k[1] / z))
    pts = np.array(pts)
    x0, x1 = int(max(0, math.floor(pts[:, 0].min()))), int(min(W - 1, math.ceil(pts[:, 0].max())))
    y0, y1 = int(max(0, math.floor(pts[:, 1].min()))), int(min(H - 1, math.ceil(pts[:, 1].max())))
    if x0 > x1 or y0 > y1:
        return
    try:
        Hi = np.linalg.inv(_homography(_UNIT_SQ, pts))
    except np.linalg.LinAlgError:
        return
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    den = Hi[2, 0] * X + Hi[2, 1] * Y + Hi[2, 2]
    s = (Hi[0, 0] * X + Hi[0, 1] * Y + Hi[0, 2]) / den
    t = (Hi[1, 0] * X + Hi[1, 1] * Y + Hi[1, 2]) / den
    inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
    if not inside.any():
        return
    tex = q["tex"]
    th, tw = tex.shape[:2]
    px_ = np.clip((s * tw).astype(int), 0, tw - 1)
    py_ = np.clip((t * th).astype(int), 0, th - 1)
    smp = tex[py_, px_]
    a = smp[..., 3] * inside * float(q["alpha"])
    # planar quad: 1/z is affine in screen space -> per-pixel depth (big flat rings/foam on the water need it)
    M = np.c_[pts[:3], np.ones(3)]
    try:
        abc = np.linalg.solve(M, 1.0 / np.array(zs[:3]))
        zpix = 1.0 / np.maximum(1e-9, abc[0] * X + abc[1] * Y + abc[2])
    except np.linalg.LinAlgError:
        zpix = float(np.mean(zs))
    a = np.where(zbuf[y0:y1 + 1, x0:x1 + 1] > zpix - 0.5, a, 0)[..., None]
    col = smp[..., :3] * (np.asarray(q["rgb"], np.float32) / 255.0) * 255.0
    reg = img[y0:y1 + 1, x0:x1 + 1]
    if q.get("add"):
        reg += col * a
        if emis is not None:
            emis[y0:y1 + 1, x0:x1 + 1] += col * a * 0.5
    else:
        reg[:] = reg * (1 - a) + col * a


def _draw_sprites(img, zbuf, sprites, view, focal, W, H, emis):
    """Soft round camera-facing sprites (particle preview), or textured quads (dict entries). Depth-tested."""
    for sp in sprites:
        if isinstance(sp, dict):
            _draw_quad(img, zbuf, sp, view, focal, W, H, emis)
            continue
        pos, size_u, col, alpha, additive = sp
        c = view @ np.r_[np.asarray(pos, float), 1.0]
        z = -c[2]
        if z <= 1.0:
            continue
        sx, sy = W / 2 + focal * c[0] / z, H / 2 - focal * c[1] / z
        r = max(0.8, focal * size_u / 2 / z)
        x0, x1 = int(max(0, sx - r)), int(min(W - 1, sx + r))
        y0, y1 = int(max(0, sy - r)), int(min(H - 1, sy + r))
        if x0 > x1 or y0 > y1:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = np.hypot(X - sx, Y - sy) / r
        a = np.clip(1 - d, 0, 1) ** 1.6 * alpha
        a = np.where(zbuf[y0:y1 + 1, x0:x1 + 1] > z, a, 0)[..., None]
        reg = img[y0:y1 + 1, x0:x1 + 1]
        colv = np.asarray(col, np.float32)
        if additive:
            reg += colv * a
            if emis is not None:
                emis[y0:y1 + 1, x0:x1 + 1] += colv * a * 0.6
        else:
            reg[:] = reg * (1 - a) + colv * a


def _raster(img, zbuf, xs, ys, iws, depths, uvs, tex, ox, oy, fw, fh, light, ortho, emis=None):
    H, W = zbuf.shape
    x0, x1 = int(max(0, math.floor(xs.min()))), int(min(W - 1, math.ceil(xs.max())))
    y0, y1 = int(max(0, math.floor(ys.min()))), int(min(H - 1, math.ceil(ys.max())))
    if x0 > x1 or y0 > y1:
        return
    area = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
    if abs(area) < 1e-9:
        return
    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    b0 = ((xs[1] - X) * (ys[2] - Y) - (xs[2] - X) * (ys[1] - Y)) / area
    b1 = ((xs[2] - X) * (ys[0] - Y) - (xs[0] - X) * (ys[2] - Y)) / area
    b2 = 1 - b0 - b1
    inside = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6)
    if not inside.any():
        return
    if ortho:
        depth = b0 * depths[0] + b1 * depths[1] + b2 * depths[2]
        u = b0 * uvs[0, 0] + b1 * uvs[1, 0] + b2 * uvs[2, 0]
        v = b0 * uvs[0, 1] + b1 * uvs[1, 1] + b2 * uvs[2, 1]
    else:
        iw = b0 * iws[0] + b1 * iws[1] + b2 * iws[2]
        iw = np.where(iw == 0, 1e-9, iw)
        depth = 1.0 / iw
        u = (b0 * uvs[0, 0] * iws[0] + b1 * uvs[1, 0] * iws[1] + b2 * uvs[2, 0] * iws[2]) / iw
        v = (b0 * uvs[0, 1] * iws[0] + b1 * uvs[1, 1] * iws[1] + b2 * uvs[2, 1] * iws[2]) / iw
    zr = zbuf[y0:y1 + 1, x0:x1 + 1]
    m = inside & (depth < zr - 0.01)
    if not m.any():
        return
    px = np.clip(np.floor(ox + np.clip(u, 0, 0.99999) * fw).astype(int), 0, tex.shape[1] - 1)
    py = np.clip(np.floor(oy + np.clip(v, 0, 0.99999) * fh).astype(int), 0, tex.shape[0] - 1)
    col = tex[py, px]
    m &= col[..., 3] > 0
    if not m.any():
        return
    region = img[y0:y1 + 1, x0:x1 + 1]
    region[m] = np.clip(col[..., :3][m].astype(np.float32) * light, 0, 255)
    zr[m] = depth[m]
    if emis is not None:
        er = emis[y0:y1 + 1, x0:x1 + 1]
        er[m] = col[..., :3][m].astype(np.float32)


def load_texture(path):
    return np.array(Image.open(path).convert("RGBA"))


def save_json(obj, path):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1)
