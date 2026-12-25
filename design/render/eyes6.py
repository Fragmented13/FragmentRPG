"""Is what matters seen? (Dec 24, 2026) A film's data (reel.sh) measured instead of looked at: how much of every body the things of ours cover, which of them,
for how long; and in a scene (its own eye) whether the one it shows is seen at all.

    python3 eyes6.py a.jsonl [b.jsonl ...] [step=2] [least=0.5] [long=1.0]
        a line for every stretch of `long` seconds and more in which more than `least` of a body lies behind something of ours, worst first,
        a line for every scene with how much of whom it is about is seen, and how much of all bodies is covered on the average.

Every face is drawn once with a number in place of its colour (fast3's own loop), so a pixel says what is seen there; each body is drawn alone as well,
so what lies before it can be counted. Bodies are the stand-ins of reel6: shares, not pictures of a creature of Hytale's.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast3 as F
import reel6 as R
from fast3 import PX

GROUND, BODIES, THINGS = 1, 10, 100
_white = {}


def white(atlas):
    """The same picture with nothing but its shape."""
    k = id(atlas)
    if k not in _white:
        w = np.ascontiguousarray(np.full_like(atlas, 255))
        w[..., 3] = atlas[..., 3]
        _white[k] = (atlas, w)
    return _white[k][1]


class Ids(F.Scene):
    """A scene whose faces carry a number."""
    now = 0

    def faces(self, faces, atlas, turn=None, size=1.0, at=(0, 0, 0), tint=None, extra=0):
        super().faces(faces, white(atlas), turn, size, at, (self.now / 255.0, 0, 0), extra | F.FULL)

    def take(self, other):
        """Another scene's faces under this one's number."""
        self.v.extend(other.v)
        self.n.extend(other.n)
        self.l.extend(other.l)
        self.f.extend(f | F.FULL for f in other.f)
        self.c.extend(np.broadcast_to(np.array((self.now / 255.0, 0, 0), np.float32), (len(v), 3)) for v in other.v)
        self.t.extend(np.full(len(t), self.texture(white(other.tex[t[0]])), np.int32) for t in other.t)


def look(s, eye, at, fov, size):
    """The numbers a picture shows, and how far away each is."""
    import ctypes
    import math
    W, H = size
    ids, z = np.zeros((H, W, 3), np.float32), np.full((H, W), 1e9, np.float32)
    if not s.v:
        return ids[..., 0], z
    v, n = np.ascontiguousarray(np.concatenate(s.v), np.float32), np.ascontiguousarray(np.concatenate(s.n), np.float32)
    lay, fl = np.ascontiguousarray(np.concatenate(s.l), np.float32), np.ascontiguousarray(np.concatenate(s.f), np.uint8)
    tint, tid = np.ascontiguousarray(np.concatenate(s.c), np.float32), np.ascontiguousarray(np.concatenate(s.t), np.int32)
    ptr = (ctypes.c_void_p * len(s.tex))(*[a.ctypes.data for a in s.tex])
    wh = np.array([[a.shape[1], a.shape[0]] for a in s.tex], np.int32)
    eye, at = np.asarray(eye, float), np.asarray(at, float)
    ahead = (at - eye) / np.linalg.norm(at - eye)
    right = np.cross(ahead, (0, 1, 0))
    right /= np.linalg.norm(right)
    up = np.cross(right, ahead)
    e = eye * PX
    view = np.array([[*right, -right @ e], [*up, -up @ e], [*(-ahead), ahead @ e]], np.float32)
    rgb, one, m = np.zeros((H, W, 3), np.float32), np.ones(3, np.float32), np.zeros(12, np.float32)
    F.lib().draw(v, n, lay, fl, tint, tid, len(v), ptr, wh.reshape(-1), view.reshape(-1), np.asarray(e, np.float32), (H / 2) / math.tan(math.radians(fov) / 2), W, H, one, one, one,
                 1.0, 1.0, m, None, 0, 0, 0.0, 1.0, np.zeros(7, np.float32), 0, rgb.reshape(-1), ids.reshape(-1), z.reshape(-1))
    return np.rint(ids[..., 0]), z


def covered(th, f, size=(480, 270)):
    """Of each body in a picture: its number of pixels, the share that lies behind something of ours, that share of its upper half, and what covers it, most first."""
    ms, s, names = f.get("ms", 0), Ids(), {GROUND: "ground"}
    g = F.Scene()
    th.ground.put(g, f["ground"])
    s.now = GROUND
    s.take(g)
    for i, b in enumerate(f["bodies"]):
        s.now = BODIES + i
        names[s.now] = b["name"]
        th.body(s, b, ms)
    j = THINGS
    for t in f["things"]:
        s.now, names[j] = j, t["model"].replace("Rpg_", "")
        th.thing(s, t, ms)
        j += 1
    for t in f["bolts"]:
        s.now, names[j] = j, "bolt"
        th.bolt(s, t, ms)
        j += 1
    for h in f["hits"]:
        s.now, names[j] = j, str(h.get("look")).replace("Rpg_", "")
        th.hit(s, h, ms)
        j += 1
    th.sparks.clear()
    eye, at = [(f[k][0], f[k][2], f[k][1]) for k in ("eye", "at")]
    ids, _ = look(s, eye, at, f["fov"], size)
    out = []
    for i, b in enumerate(f["bodies"]):
        a = Ids()
        a.now = 1
        th.body(a, b, ms)
        own = look(a, eye, at, f["fov"], size)[0] > 0
        n = int(own.sum())
        if n < 12:
            out.append(dict(name=b["name"], foe=b["foe"], down=b["down"], n=n, ours=0.0, head=0.0, all=0.0, by=[]))
            continue
        ys = np.nonzero(own.any(axis=1))[0]
        half = own.copy()
        half[int(ys[0] + 0.45 * (ys[-1] - ys[0])) + 1:] = False
        over = ids[own]
        ours = (over == GROUND) | (over >= THINGS)
        what, many = np.unique(over[ours], return_counts=True)
        by = {}
        for w, k in zip(what, many):
            by[names[int(w)]] = by.get(names[int(w)], 0) + int(k)
        top = ids[half]
        out.append(dict(name=b["name"], foe=b["foe"], down=b["down"], n=n, ours=float(ours.mean()), head=float(((top == GROUND) | (top >= THINGS)).mean()) if len(top) else 0.0,
                        all=float((over != BODIES + i).mean()), by=sorted(((k, v / n) for k, v in by.items()), key=lambda x: -x[1])))
    return out


def own_eye(frames):
    """The eye a fight is watched from, as it moves with the enemies' places: any that hangs high; a scene's is a person's height or a little more."""
    return [f["eye"][2] > 4.6 for f in frames]


def measure(path, step=2, least=0.5, long=1.0, say=print):
    row = json.loads(open(path).readline())
    fr, tick = row["frames"], row["tick"]
    name = os.path.basename(path)[:-6]
    th = R.Theatre("meadow", 12, 2)
    high = own_eye(fr)
    runs, open_, share, scenes = [], {}, [], []
    scene = None
    for i in range(0, len(fr), step):
        f, t = fr[i], i * tick / 1000
        c = covered(th, f)
        if not high[i]:                                              # a scene's eye: is the one it is about seen
            who = f.get("about")
            seen = [x for x in c if (x["name"] == who if who else not x["foe"]) and x["n"] >= 12]
            k = (who or "the band")
            if scene is None or scene["who"] != k:
                scene = dict(who=k, at=t, to=t, rows=[])
                scenes.append(scene)
            scene["to"] = t
            scene["rows"].append((t, [(x["name"], x["ours"], x["all"], x["by"][:3]) for x in seen]))
            continue
        scene = None
        now = set()
        for j, x in enumerate(c):
            if x["down"] or x["n"] < 12:
                continue
            share.append(x["ours"])
            key = (x["name"], j)
            if x["ours"] >= least or x["head"] >= max(least, 0.6):
                now.add(key)
                r = open_.setdefault(key, dict(name=x["name"], foe=x["foe"], at=t, most=0, sum=0, n=0, by={}))
                r["to"], r["most"], r["sum"], r["n"] = t, max(r["most"], x["ours"]), r["sum"] + x["ours"], r["n"] + 1
                for k, v in x["by"]:
                    r["by"][k] = r["by"].get(k, 0) + v
        for key in [k for k in open_ if k not in now]:
            r = open_.pop(key)
            if r["to"] - r["at"] >= long - 1e-9:
                runs.append(r)
    runs += [r for r in open_.values() if r["to"] - r["at"] >= long - 1e-9]
    runs.sort(key=lambda r: -(r["to"] - r["at"]) * r["sum"] / r["n"])
    total = sum(r["to"] - r["at"] for r in runs)
    say(f"== {name}: {len(fr) * tick / 1000:.0f} s; {100 * float(np.mean(share)):.1f}% of the bodies covered on the average; {total:.0f} body-seconds behind something of ours ({len(runs)} stretches)")
    for r in runs[:14]:
        say(f"   {r['at']:6.1f} to {r['to']:6.1f}  {r['name']:18} {100 * r['sum'] / r['n']:3.0f}% (at most {100 * r['most']:.0f}%) by " + ", ".join(f"{k} {100 * v / r['n']:.0f}" for k, v in sorted(r["by"].items(), key=lambda x: -x[1])[:4]))
    for s in scenes:
        worst = max(((ours, n, t, by, a) for t, xs in s["rows"] for n, ours, a, by in xs), default=(0, "nobody in the picture", s["at"], [], 0))
        mean = float(np.mean([ours for t, xs in s["rows"] for n, ours, a, by in xs])) if any(xs for _, xs in s["rows"]) else 0
        say(f"   scene {s['at']:6.1f} to {s['to']:6.1f} about {s['who']}: {100 * mean:.0f}% covered on the average, at most {100 * worst[0]:.0f}% ({worst[1]} at {worst[2]:.1f}: " + ", ".join(f"{k} {100 * v:.0f}" for k, v in worst[3]) + ")")
    return dict(name=name, share=float(np.mean(share)), seconds=total, runs=runs, scenes=scenes)


if __name__ == "__main__":
    kv = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    for p in sys.argv[1:]:
        if "=" not in p:
            measure(p, int(kv.get("step", 2)), float(kv.get("least", 0.5)), float(kv.get("long", 1.0)))
