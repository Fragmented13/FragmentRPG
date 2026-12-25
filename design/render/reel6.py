"""Films of a fight without the game (Dec 24, 2026): any move, evolution, trick or whole fight, played by the stage's own cues on the board
and drawn with the pack's own models as the fight's camera sees it, so that a look is judged in motion and at its true size.

    B=/home/claude/swarm-2026-12-21/bin; $B/c.sh <worktree>                      (compile once)
    $B/reel.sh <worktree> /tmp/a.jsonl move Mage "Lava Wave" 1                    (world/Reel.java: form, trick, move, fight)
    python3 reel6.py film  /tmp/a.jsonl out.gif  [--size 640x360] [--ground meadow|earth|sand|snow] [--from ms] [--to ms] [--whole] [--hour 12] [--slow 1]
    python3 reel6.py strip /tmp/a.jsonl out.png  [--n 12] [--cols 4] [...]        the same moments as a sheet, to look at
    python3 reel6.py one   /tmp/a.jsonl out.png  --at 1200                        one moment, large (1280 x 720)
    python3 reel6.py cost  /tmp/a.jsonl [more.jsonl ...]                          how much stands at once: models and their nodes, at the worst moment

A .gif or an .mp4. --whole: the fight's whole picture as his screen shows it; else the part where something is. The bodies are stand-ins of
ours (stand5.py) with a few poses of their own, so what is right here is the place, the size and the time of things, never how a creature of
Hytale's looks. Not in it: the game's own particle systems (a caption names each that would play) and its sounds. Particles of ours that hang
on a model are played by hand from their own files, roughly.
"""
import argparse
import json
import math
import os
import random
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocky as B
import fast3 as F
import prop3 as P
import stand5 as T
from fast3 import PX, about, turned
from forms_sheet import BLOCKS, KIND, TALL, TINT, aimed

FONT = "/usr/share/fonts/truetype/inter/Inter-%s.ttf"
if not os.path.exists(FONT % "Bold"):
    import forms_sheet
    FONT = forms_sheet.FONT


# ------------------------------------------------------------------------------------------------ the ground
def _noise(n, seed, cell):
    r = np.random.default_rng(seed).random((n // cell + 1, n // cell + 1)).astype(np.float32)
    return np.repeat(np.repeat(r, cell, 0), cell, 1)[:n, :n]


def turf(base, dark, pale, seed, streak=True):
    """A block's top, 32 texels: grain in three sizes, a few pale and dark texels, blades."""
    a = np.array(base, np.float32)[None, None] * np.ones((32, 32, 1), np.float32)
    a *= (0.90 + 0.12 * _noise(32, seed, 8) + 0.10 * _noise(32, seed + 1, 3))[..., None]
    r = np.random.default_rng(seed + 7)
    for k, c in ((34, dark), (30, pale)):
        for _ in range(k):
            y, x = int(r.integers(0, 32)), int(r.integers(0, 32))
            h = int(r.integers(2, 5)) if streak else 1
            for j in range(h):
                a[(y + j) % 32, (x + (j > 1)) % 32] = np.array(c, np.float32) * (0.92 + 0.16 * r.random())
    return np.dstack([np.clip(a, 0, 255), np.full((32, 32), 255)]).astype(np.uint8)


GROUNDS = {
    "meadow": ((98, 150, 54), (70, 118, 42), (142, 186, 78), (124, 88, 56)),
    "earth": ((124, 90, 58), (92, 64, 42), (156, 120, 80), (104, 74, 50)),
    "sand": ((214, 186, 126), (184, 152, 98), (238, 216, 164), (196, 164, 108)),
    "snow": ((226, 234, 244), (190, 204, 224), (250, 252, 255), (150, 160, 178)),
}


class Ground:
    """The lawn, block by block, and what a fight has made of it."""

    def __init__(self, kind):
        base, dark, pale, side = GROUNDS[kind]
        self.kind = kind
        self.tops = [turf(base, dark, pale, 11 + 5 * i, kind in ("meadow", "snow")) for i in range(6)]
        path = GROUNDS["earth" if kind != "earth" else "sand"]
        self.way = [turf(*[tuple(int(c * 0.72 + d * 0.28) for c, d in zip(path[j], (base, dark, pale)[j])) for j in range(3)], 91 + 3 * i, False) for i in range(4)]
        self.made, self.last = {}, (None, None)
        self.tufts = self._tufts()

    def _tufts(self):
        """Blades and a flower or two: a picture on a quad, whole or absent texels."""
        out, r = [], np.random.default_rng(3)
        base, dark, pale, _ = GROUNDS[self.kind]
        for k in range(4):
            a = np.zeros((16, 16, 4), np.uint8)
            for _ in range(9):
                x, h, lean = int(r.integers(1, 15)), int(r.integers(5, 14)), r.uniform(-0.35, 0.35)
                c = (dark, base, pale)[int(r.integers(0, 3))]
                for j in range(h):
                    xx = int(round(x + lean * j))
                    if 0 <= xx < 16:
                        a[15 - j, xx] = (*[int(min(255, v * (0.78 + 0.34 * j / h))) for v in c], 255)
            if k == 3 and self.kind == "meadow":
                a[3:6, 6:9] = (244, 238, 224, 255)
                a[4, 7] = (246, 196, 70, 255)
            out.append(np.ascontiguousarray(a))
        return out

    def block(self, name):
        if name not in self.made:
            rgb = next((BLOCKS[k] for k in sorted(BLOCKS, key=len, reverse=True) if name.startswith(k)), (255, 0, 255))
            seed = sum(ord(c) for c in name)
            self.made[name] = turf(rgb, tuple(int(c * 0.72) for c in rgb), tuple(int(min(255, c * 1.22 + 10)) for c in rgb), seed, False)
        return self.made[name]

    def put(self, s, cells, reach=(-15, 16, -13, 8)):
        """The ground as it is now; the same ground as a picture ago is not worked out again."""
        key = json.dumps(cells)
        if self.last[0] != key:
            keep = F.Scene()
            self.lay(keep, cells, reach)
            self.far(keep, reach)
            self.last = (key, keep)
        k = self.last[1]
        for a in ("v", "n", "l", "f", "c"):
            getattr(s, a).extend(getattr(k, a))
        s.t.extend(np.full(len(t), s.texture(k.tex[t[0]]), np.int32) for t in k.t)

    def far(self, s, reach):
        """Something behind the fight, so that it stands somewhere: trees, a boulder or two (ours, in blocks)."""
        x0, x1, z0, _ = reach
        r = random.Random(12)
        leaf = {"meadow": ((66, 122, 40), (44, 88, 32), (110, 164, 58)), "earth": ((150, 96, 36), (112, 66, 28), (196, 138, 52)), "sand": ((124, 132, 60), (92, 98, 44), (168, 172, 88)),
                "snow": ((86, 120, 110), (58, 86, 84), (226, 236, 244))}[self.kind]
        if not hasattr(self, "leaves"):
            self.leaves = [turf(*leaf, 201 + i, False) for i in range(3)]
            for t in self.leaves:
                holes = np.random.default_rng(int(t[0, 0, 0])).random((8, 8)) < 0.16
                t[np.repeat(np.repeat(holes, 4, 0), 4, 1), 3] = 0
            self.bark = turf((96, 70, 48), (66, 46, 32), (126, 96, 66), 77, True)
            self.rock = turf((128, 130, 136), (94, 96, 106), (160, 162, 166), 88, False)

        def cube(x, y, z, side, tex, tall=None):
            tall = tall or side
            v = [[[x + a * side / 2, y + tall / 2 + b * tall / 2, z + d * side / 2] for a, b, d in cs] for _, cs in B._BOX_FACES.values()]
            n = [m for m, _ in B._BOX_FACES.values()]
            s.faces((np.array(v, float) * PX, np.array(n, float), np.tile(np.array([0, 0, 32, 32], np.float32), (6, 1)), np.zeros(6, np.uint8)), tex)
        spots = [(x + r.uniform(-0.8, 0.8), z0 + r.uniform(0.4, 2.6)) for x in range(x0 + 1, x1, 3)] + [(x1 - 0.6, z) for z in (-8, -4.4)] + [(x0 + 0.6, z) for z in (-8.6, -5)]
        for i, (x, z) in enumerate(spots):
            if i % 5 == 3:
                cube(x, 0, z, 1.5, self.rock, 1.0)
                cube(x + 0.9, 0, z + 0.5, 0.9, self.rock, 0.7)
                continue
            h = r.randint(3, 5)
            for y in range(h):
                cube(x, y, z, 0.8, self.bark, 1.0)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dy in (0, 1, 2):
                        if abs(dx) + abs(dz) + (dy == 2) < 3 and r.random() > 0.10:
                            cube(x + dx * 1.05, h - 0.6 + dy, z + dz * 1.05, 1.12, self.leaves[r.randrange(3)])

    def lay(self, s, cells, reach):
        shown, columns, deep = {}, {}, set()
        for x, y, z, name in cells:
            shown[(x, y, z)] = name

        def at(x, y, z):
            own = "same" if y == -1 else "Soil_Dirt" if y < -1 else ""
            name = shown.get((x, y, z), own)
            return (own or "same") if name.startswith("=") or name == "same" else name
        for x, y, z in shown:
            columns.setdefault((x, z), set()).add(y)
            if y <= -1 and at(x, y, z) == "":
                deep |= {(x, z), (x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)}
        faces = {}
        x0, x1, z0, z1 = reach
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in sorted({-1} | columns.get((x, z), set()) | ({-2, -3, -4, -5} if (x, z) in deep else set())):
                    name = at(x, y, z)
                    if name:
                        self.one(faces, x, y, z, name, at)
        for k, (tex, vs, ns) in faces.items():
            n = len(vs)
            s.faces((np.array(vs, float) * PX, np.array(ns, float), np.tile(np.array([0, 0, tex.shape[1], tex.shape[0]], np.float32), (n, 1)), np.zeros(n, np.uint8)), tex)
        r = random.Random(5)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                a, b, c = r.random(), r.random(), r.random()
                if a > 0.24 or (x, z) in columns or abs(z + 0.4) < 2.6 and abs(x) < 7:
                    continue
                self.quad(s, self.tufts[int(b * 4)], x + 0.2 + 0.6 * b, z + 0.2 + 0.6 * c, 0.42 + 0.3 * c, 45 + 60 * a)

    def quad(self, s, tex, x, z, tall, deg):
        c = np.array([[-1, 0, 0], [1, 0, 0], [1, 2, 0], [-1, 2, 0]], float) * tall / 2 * PX
        for d in (deg, deg + 90):
            t = turned(d)
            s.faces((np.array([c @ t.T + np.array((x, 0, z)) * PX]), np.array([(0, 1.0, 0)]), np.array([[0, 0, 16, 16]], np.float32), np.array([F.TWO | F.NOSHADE], np.uint8)), tex)

    def one(self, faces, x, y, z, name, at):
        small, half = name.startswith(("Rubble", "Plant")), name.endswith("_Half")
        wide, high = 0.42 if small else 1.0, 0.34 if small else 0.5 if half else 1.0
        mid = (x + 0.5, y + high / 2, z + 0.5)
        for n, corners in B._BOX_FACES.values():
            if n[1] < 0:
                continue
            beside = at(x + int(n[0]), y + int(n[1]), z + int(n[2]))
            if not small and not half and beside and not beside.startswith(("Rubble", "Plant")) and not beside.endswith("_Half"):
                continue
            h = (x * 7349 ^ z * 9151 ^ y * 31) & 1023
            if name == "same":
                walked = abs(z + 0.4 + 0.8 * math.sin(x * 0.45)) < 2.1 + ((h >> 4) & 3) * 0.2 and self.kind != "snow"
                key, tex = (("way", h % 4), self.way[h % 4]) if walked else (("top", h % 6), self.tops[h % 6])
            else:
                key, tex = ("block", name), self.block(name)
            vs = [[mid[0] + a * wide / 2, mid[1] + b * high / 2, mid[2] + d * wide / 2] for a, b, d in corners]
            e = faces.setdefault(key, (tex, [], []))
            e[1].append(vs)
            e[2].append(n)


# ------------------------------------------------------------------------------------------------ the stand-ins
_FIG = {}


def figure(name, foe, box):
    kind = KIND.get(name) if foe or name in KIND else name
    if kind not in T.FIGURES:
        kind = "tusker" if box[3] > box[0] + box[1] else None
    key = kind or tuple(round(v, 2) for v in box)
    if key not in _FIG:
        if kind is None:
            model, atlas = P.stand_in(box, False)[:2]
            _FIG[key] = (F.Model(model, atlas), None, None)
        else:
            rig = T.FIGURES[kind]()
            chest = rig.chest
            arms = [n for n in chest.children if n.shape is not None and tuple(round(v) for v in n.shape.size[:2]) == (11, 24)]
            legs = [n for n in chest.children if n.shape is not None and round(n.shape.size[1]) == 26]
            rig.sc.finalize([rig.root])
            atlas, _, _ = B.pack_atlas([rig.root], width=256)
            m = F.Model(B.to_json([rig.root]), atlas)
            ys = m.faces()[0][..., 1]
            _FIG[key] = (m, (float(ys.min()), float(ys.max())), dict(chest=chest.name, arms=[(n.name, n.pivot[0]) for n in arms], legs=[(n.name, n.pivot[0]) for n in legs]))
    return _FIG[key]


def ease(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def posed(clip, since, ms, who):
    """How a stand-in holds itself: (lean ahead, hop, twist, right arm, left arm), degrees and shares of its height."""
    breath = math.sin(ms / 1000 * 2.4 + who)
    lean, hop, twist, right, left = 1.2 * breath, 0.0, 0.0, 3 * breath, -3 * breath
    clip = clip or ""
    if clip in ("windup", "cast", "release", "draw", "power", "chant") or clip.startswith("wind"):
        k = ease(since / 240)
        lean, twist, right, left = -9 * k, -16 * k, -118 * k, -64 * k
    elif clip in ("attack", "strike", "loose", "swing"):
        k = ease(since / 110) * (1 - ease((since - 420) / 300))
        lean, twist, right, left = 17 * k, 22 * k, (-118 + 150 * ease(since / 110)) * (1 - ease((since - 420) / 300)), 24 * k
    elif clip.startswith("hurt") or clip == "dazed":
        k = ease(since / 60) * (1 - ease((since - 120) / 260)) * (1.6 if "heavy" in clip else 1)
        lean, right, left = -17 * k, 34 * k, 34 * k
    elif clip == "guard":
        k = ease(since / 160) * (1 - ease((since - 900) / 300))
        lean, right, left, hop = 9 * k, -62 * k, -50 * k, -0.03 * k
    elif clip == "kneel":
        k = ease(since / 200)
        lean, hop, right, left = 12 * k, -0.17 * k, -26 * k, -34 * k
    elif clip == "victory":
        hop, right, left = 0.12 * abs(math.sin(since / 260)), -140, -140
    return lean, hop, twist, right, left


HEROES = ("Mage", "Warrior", "Healer", "Tank", "Ranger")
# when a great one's own Death begins to tip it over, and when it lies, ms of the clip (guessed from the clips' lengths; the Feastmaster's from a film of the game)
FELL = {"Aberrant Brute": (350, 1000), "Trork Chieftain": (150, 700), "Hedera": (150, 700), "Firesteel Golem": (250, 800), "Feastmaster": (600, 1350), "Voidtaken Bear": (400, 1300), "Void Guardian": (500, 1400), "Great Void Eye": (200, 1000)}


class Theatre:
    def __init__(self, ground="meadow", hour=12, step=1):
        self.step = step
        self.ground, self.hour, self.sparks, self.stock = Ground(ground), hour, {}, {}
        self.tick = 50                                                          # how long a picture is apart from the next, ms (the film's own)

    def hero(self, s, b, ms):
        """One of the band as they are in a land (band6: a body of our own in the game's proportions, with what gear6 gives a class at a step)."""
        import band6 as N
        cls, (f, r, u) = b["name"], b["at"]
        who = N.FIRST[cls]
        lean = N.acting(cls, b.get("clip"), b.get("since", 0), ms, len(who))
        N.stand(s, who, self.step, (f, u, r), 90 + 360 * b["turns"], ms, lean, tint=tuple(TINT[b["tint"]]) if b.get("tint") else None, size=b.get("size", 1.0), down=b["down"])

    def body(self, s, b, ms):
        if self.step and not b["foe"] and b["name"] in HEROES:
            self.hero(s, b, ms)
            return
        if b["foe"] and b["name"] in FELL:                                      # four of the great ones have a stand-in of their own (falls6)
            import falls6
            m = falls6.stand_in(b["name"], b["box"], bool(b.get("asleep")))
            if m is not None:
                f, r, u = b["at"]
                a, z = FELL[b["name"]]
                over = min(1.0, max(0.0, (b.get("since", 9999) - a) / float(z - a))) ** 2.2 if b["down"] and not b.get("asleep") else 0.0
                lean, hop, twist, _r, _l = posed(b.get("clip"), b.get("since", 0), ms, 1)
                tint = tuple(TINT[b["tint"]]) if b.get("tint") and not b.get("asleep") else None
                s.add(m, None, turned(360 * b["turns"]) @ about("z", -84 * over - lean * 0.6), 1.0, (f, u + max(0, hop) * b["box"][3] + 0.25 * over, r), tint)
                return
        m, span, rig = figure(b["name"], b["foe"], b["box"])
        f, r, u = b["at"]
        tint = b.get("tint")
        tint = tuple(TINT[tint]) if tint else None
        turn = 360 * b["turns"]
        who = sum(ord(c) for c in b["name"]) % 7
        lean, hop, twist, right, left = posed(b.get("clip"), b.get("since", 0), ms, who)
        if span is None:
            way = turned((0 if b["foe"] else 180) + turn)
            s.add(m, None, way @ about("z", -lean * 0.5), 1.0, (f, u + max(0, hop) * b["box"][3], r), tint)
            return
        pose, flat = {}, (0.0, 0.0, 0.0)
        for (n, x) in rig["arms"]:
            pose[n] = (flat, B.q_axis("x", right if x < 0 else left), {})
        if rig["legs"]:
            for (n, x) in rig["legs"]:
                pose[n] = (flat, B.q_axis("x", (-lean * 0.7) * (1 if x < 0 else -1)), {})
        way = turned((-90 if b["foe"] else 90) + turn) @ about("y", -twist * (1 if b["foe"] else -1) * 0.4)
        if b["down"]:
            a, z = FELL.get(b["name"], (0, 1))                                  # (over on its back: the great ones take their time, as their own clip does)
            over = min(1.0, max(0.0, (b.get("since", 9999) - a) / float(z - a))) ** 2.2
            way = way @ B.q_to_mat(B.q_axis("x", -88 * over))[:3, :3]
        else:
            over = 0.0
            way = way @ about("x", lean)
        v, n, l, fl = m.faces(pose)
        v = v - np.array((0, span[0], 0))
        size = b["box"][3] * PX / (span[1] - span[0])
        s.faces((v, n, l, fl), m.atlas, way, size, (f, u + (0.25 * over if b["down"] else hop * b["box"][3]), r), tint)

    def thing(self, s, t, ms):
        name, size, way, (f, r, u) = t["model"], t["size"], t.get("to"), t["at"]
        if name.startswith("="):
            m, span, _ = figure(name[1:], True, (0.52, 0.5, 0.6, 2.2))
            v, n, l, fl = m.faces()
            s.faces((v - np.array((0, span[0], 0)), n, l, fl), m.atlas, turned(90), 2.2 * PX / (span[1] - span[0]), (f, u, r))
            return
        if name == "Arrow_Crude":
            self.arrow(s, way, size * 1.15, (f, u, r))
            return
        if name in ("Fireball", "Emberwulf") or not os.path.exists(f"{F.REPO}/assets/Server/Models/{name}.json"):
            self.stock[name] = ms
            s.add(F.Model.pack("Rpg_Mote_Fire"), None, turned(t["yaw"]), 3.0, (f, u, r))
            return
        m = F.Model.pack(name)
        turn = aimed(way) if way else turned(t["yaw"])
        pose = m.pose(t.get("clip") or "Loop", t["ms"])
        s.add(m, pose, turn, size, (f, u, r))
        self.embers(s, m, name, turn, size, (f, u, r), ms, id(t))

    def arrow(self, s, way, size, at):
        wood, vane = self.ground.block("Rock_Gold_Brick_Smooth"), self.ground.block("Soil_Snow")
        turn = aimed(way)
        for (sx, sy, sz), z, tex in (((5, 5, 58), 0, wood), ((14, 2, 14), -22, vane), ((2, 14, 14), -22, vane), ((8, 8, 9), 31, vane)):
            vs = np.array([[[c[0] * sx / 2, c[1] * sy / 2, z + c[2] * sz / 2] for c in cs] for _, cs in B._BOX_FACES.values()], float)
            ns = np.array([n for n, _ in B._BOX_FACES.values()], float)
            s.faces((vs, ns, np.tile(np.array([4, 4, 8, 8], np.float32), (6, 1)), np.zeros(6, np.uint8)), tex, turn, size, at)

    def bolt(self, s, t, ms):
        f, r, u = t["at"]
        self.stock["bolt " + str(t.get("element"))] = ms
        if t.get("element") in (None, "plain"):
            self.arrow(s, t["to"], 1.0, (f, u, r))
        else:
            mote = {"fire": "Fire", "ice": "Ice", "storm": "Storm", "light": "Light", "earth": "Stone", "arcane": "Mana", "heal": "Leaf", "wind": "Leaf"}.get(t["element"], "Light")
            m = F.Model.pack("Rpg_Mote_" + mote)
            s.add(m, m.pose("Loop", 500), turned(t["yaw"]), 2.2, (f, u, r))

    def hit(self, s, h, ms):
        look = h.get("look")
        if not look or not os.path.exists(f"{F.REPO}/assets/Server/Models/{look}.json"):
            if look:
                self.stock[look] = ms
            return
        m = F.Model.pack(look)
        clip = next(iter(m.clips), None)
        if clip is None or h["ms"] * 60 / 1000 > m.clips[clip]["duration"]:
            return
        if h.get("round"):                                                              # what stands round a body (wards6.py)
            at = h["round"]
            f, r, u = at["at"]
            s.add(m, m.pose(clip, h["ms"], loops=False), turned(at["yaw"]), at["scale"], (f, u, r))
            return
        f, r, u = h["at"]
        s.add(m, m.pose(clip, h["ms"], loops=False), turned(h["yaw"]), h["scale"], (f, u if h.get("ground") else u - P.CHEST / PX * h["scale"], r))

    # ---- particles of ours that hang on a model, by their own files

    def embers(self, s, m, name, turn, size, at, ms, key):
        for hung in (m.asset.get("Particles") or []):
            sp = _spawner(hung.get("SystemId"))
            if sp is None:
                continue
            node = hung.get("TargetNodeName")
            rot, off = m.node(node) if node in m.index else (np.eye(3), np.zeros(3))
            where = np.asarray(at) + (off * size) @ turn.T / PX
            had = self.sparks.setdefault((name, node, sp["id"]), [])
            was = next((w for t0, w, _s, _f in reversed(had[-6:]) if 0 < ms - t0 <= 1.5 * self.tick and np.linalg.norm(w - where) < 3), where)
            had.append((ms, where, sp, was))                                    # (from where it was a picture ago to where it is: the client lets go of them on the way)

    def leaves(self, f):
        """A picture that is not drawn: what its things let go of is in the air all the same."""
        for t in f["things"]:
            if not t["model"].startswith("=") and os.path.exists(f"{F.REPO}/assets/Server/Models/{t['model']}.json"):
                m = F.Model.pack(t["model"])
                if m.asset.get("Particles"):
                    turn = aimed(t["to"]) if t.get("to") else turned(t["yaw"])
                    m.faces(m.pose(t.get("clip") or "Loop", t["ms"]))
                    self.embers(None, m, t["model"], turn, t["size"], (t["at"][0], t["at"][2], t["at"][1]), f.get("ms", 0), id(t))

    def shower(self, im, eye, look, fov, cut, ms, size):
        """The embers in the air now, small squares: born where their node was, falling by their spawner's own numbers."""
        eye, look = np.asarray(eye, float), np.asarray(look, float)
        ahead = (look - eye) / np.linalg.norm(look - eye)
        right = np.cross(ahead, (0, 1, 0))
        right /= np.linalg.norm(right)
        up = np.cross(right, ahead)
        half = cut[2] if cut else math.tan(math.radians(fov) / 2)
        cx, cy = (cut[0], cut[1]) if cut else (0, 0)
        for key, born in self.sparks.items():
            rnd = random.Random(hash(key[2]) & 0xFFFF)
            for t0, here, sp, was in born:
                for j in range(int(sp["rate"] * self.tick / 1000 + rnd.random())):
                    v, life, sz = sp["throw"](rnd), rnd.uniform(*sp["life"]), rnd.uniform(*sp["size"])
                    back, wide = rnd.random(), sp.get("wide", 0)
                    where = here + (was - here) * back + np.array([rnd.uniform(-wide, wide) for _ in range(3)])
                    a = (ms - t0 + back * self.tick * (was is not here)) / 1000
                    if not 0 <= a < life or where[1] < -0.6:                 # (over, or let go of under the ground: nobody sees that)
                        continue
                    p = where + np.array(v) * a + np.array((0, 0.5 * sp["g"] * a * a, 0)) - eye
                    z = p @ ahead
                    if z < 0.5:
                        continue
                    x, y = ((p @ right) / z - cx) / half, ((p @ up) / z - cy) / half
                    px, py = size[0] / 2 + x * size[1] / 2, size[1] / 2 - y * size[1] / 2
                    if sp.get("book") is not None:                      # a particle that is a flipbook of ours: the drawing it is at now
                        self.leaf(im, sp, a / life, px, py, sz / z / half * size[1] / 2)
                        continue
                    h = max(1.0, sz * (1 - 0.6 * a / life) / z / half * size[1] / 4)
                    if 0 <= px < size[0] and 0 <= py < size[1]:
                        c = sp["colour"](a / life)
                        cv2.rectangle(im, (int(px - h), int(py - h)), (int(px + h), int(py + h)), c, -1)
        return im

    @staticmethod
    def leaf(im, sp, share, x, y, scale):
        """One drawing of a flipbook particle, whole or absent texels, at a point of the picture. scale: how many pixels a block is, times its own size."""
        at = max(k for k in sp["book"] if k <= share * 100)
        pic = sp["book"][at]
        n = max(2, int(round(pic.shape[0] / 32 * scale)))
        pic = cv2.resize(pic, (n, n), interpolation=cv2.INTER_NEAREST)
        x0, y0 = int(round(x - n / 2)), int(round(y - n / 2))
        a, b = max(0, -x0), max(0, -y0)
        c, d = min(n, im.shape[1] - x0), min(n, im.shape[0] - y0)
        if a >= c or b >= d:
            return
        part, on = pic[b:d, a:c], pic[b:d, a:c, 3] > 127
        im[y0 + b:y0 + d, x0 + a:x0 + c][on] = part[..., :3][on]

    # ---- a picture

    def picture(self, f, cut, size, ssaa=2):
        s = F.Scene()
        ms = f.get("ms", 0)
        self.ground.put(s, f["ground"])
        for b in f["bodies"]:
            self.body(s, b, ms)
        for t in f["things"]:
            self.thing(s, t, ms)
        for t in f["bolts"]:
            self.bolt(s, t, ms)
        for h in f["hits"]:
            self.hit(s, h, ms)
        eye, at = [(f[k][0], f[k][2], f[k][1]) for k in ("eye", "at")]
        im = s.picture(eye, at, f["fov"], size, ssaa, F.light(f.get("hour", self.hour)), cut=cut)
        im = self.shower(np.ascontiguousarray(im), eye, at, f["fov"], cut, ms, size)
        return self.numbers(im, f, eye, at, cut, size)

    def numbers(self, im, f, eye, look, cut, size):
        said = [n for n in f.get("numbers", []) if n.get("to") is not None and n["what"] in ("damage", "crit", "graze", "heal", "burn")]
        if not said:
            return im
        eye, look = np.asarray(eye, float), np.asarray(look, float)
        ahead = (look - eye) / np.linalg.norm(look - eye)
        right = np.cross(ahead, (0, 1, 0))
        right /= np.linalg.norm(right)
        up = np.cross(right, ahead)
        half = cut[2] if cut else math.tan(math.radians(f["fov"]) / 2)
        cx, cy = (cut[0], cut[1]) if cut else (0, 0)
        pic = Image.fromarray(im)
        pen = ImageDraw.Draw(pic)
        for n in said:
            x, r, u = n["at"]
            p = np.array((x, u + 0.1, r)) - eye
            z = p @ ahead
            px, py = size[0] / 2 + ((p @ right) / z - cx) / half * size[1] / 2, size[1] / 2 - ((p @ up) / z - cy) / half * size[1] / 2
            t = n["since"]
            pop = 1.35 - 0.35 * ease(t / 140)
            high = int(size[1] * 0.062 * (1.3 if n["what"] == "crit" else 1.0) * pop / max(0.45, half / 0.36))
            colour = {"heal": (150, 240, 160), "crit": (255, 214, 92), "burn": (255, 170, 80)}.get(n["what"], (255, 250, 238))
            pen.text((px, py - 0.03 * size[1] * ease(t / 900)), str(int(round(n["to"]))), font=ImageFont.truetype(FONT % "Bold", max(12, high)), fill=colour, stroke_width=max(2, high // 11), stroke_fill=(24, 18, 22), anchor="ms")
        return np.array(pic)


_SPAWN = {}


def _spawner(system):
    """A system of ours as a few numbers; None for one that is not ours."""
    if system in _SPAWN:
        return _SPAWN[system]
    out = None
    for root, _d, files in os.walk(f"{F.REPO}/assets/Server/Particles"):
        for f in files:
            if f == f"{system}.particlespawner":
                j = json.load(open(os.path.join(root, f)))
                p = j.get("Particle", {})
                keys = sorted((int(k), v) for k, v in (p.get("Animation") or {}).items() if v.get("Color"))
                cols = [tuple(int(v["Color"][i:i + 2], 16) for i in (1, 3, 5)) for _, v in keys] or [(255, 190, 90)]
                iv, life = j.get("InitialVelocity") or {}, j.get("ParticleLifeSpan") or {"Min": 0.6, "Max": 1.0}
                sc = ((p.get("InitialAnimationFrame") or {}).get("Scale") or {}).get("X") or {"Min": 0.1, "Max": 0.2}
                g = sum(((a.get("LinearAcceleration") or {}).get("Y") or 0) for a in j.get("Attractors") or [])
                pitch, speed = iv.get("Pitch") or {"Min": -90, "Max": 90}, iv.get("Speed") or {"Min": 0, "Max": 0.4}

                def throw(rnd, pitch=pitch, speed=speed):
                    y, a, v = rnd.uniform(0, math.tau), math.radians(rnd.uniform(pitch["Min"], pitch["Max"])), rnd.uniform(speed["Min"], speed["Max"])
                    return math.cos(y) * math.cos(a) * v, math.sin(a) * v, math.sin(y) * math.cos(a) * v
                out = dict(wide=0.6 * max([0.0] + [(v or {}).get("Max", 0) for v in (j.get("EmitOffset") or {}).values()]), id=system, rate=(j.get("SpawnRate") or {}).get("Max", 8), life=(life["Min"], life["Max"]), size=(sc["Min"], sc["Max"]), g=g, throw=throw,
                           colour=lambda p, cols=cols: tuple(int(v) for v in cols[min(len(cols) - 1, int(p * len(cols)))]))
                if p.get("FrameSize"):
                    w, h = p["FrameSize"]["Width"], p["FrameSize"]["Height"]
                    sheet = np.array(Image.open(f"{F.REPO}/assets/Common/{p['Texture']}").convert("RGBA"))
                    cut = lambda i: np.ascontiguousarray(sheet[i // (sheet.shape[1] // w) * h:, i % (sheet.shape[1] // w) * w:][:h, :w])
                    out["book"] = {int(k): cut(int(v["FrameIndex"]["Min"])) for k, v in p["Animation"].items() if "FrameIndex" in v}
    _SPAWN[system] = out
    return out


# ------------------------------------------------------------------------------------------------ the films
def part(frames, tight=1.0):
    """The part of the fight's picture where something is over the whole film (forms_sheet.part, over many frames)."""
    from forms_sheet import part as one
    few = frames[::max(1, len(frames) // 24)] + [frames[-1]]
    few = [dict(f, bodies=[b for b in f["bodies"] if b["at"][2] > -1.5]) for f in few]
    x, y, h = one([f for f in few if f["bodies"]])
    return x, y, h * tight


def cost(paths):
    """What the client is given at once: every model of ours (each is an entity) and its nodes, at the moment there is most. Bodies are not counted."""
    for p in paths:
        row = json.loads(open(p).readline())
        worst, busy = (0, 0, 0, ""), 0
        for f in row["frames"]:
            names = [d.get("model") or d.get("look") for v in f.values() if isinstance(v, list) for d in v if isinstance(d, dict) and (d.get("model") or d.get("look"))]
            names = [n for n in names if n and os.path.exists(f"{F.REPO}/assets/Server/Models/{n}.json")]
            nodes = sum(len(F.Model.pack(n).names) for n in names)
            busy += nodes
            if nodes > worst[0]:
                top = {}
                for n in names:
                    top[n] = top.get(n, 0) + len(F.Model.pack(n).names)
                worst = (nodes, len(names), f.get("ms", 0), ", ".join(f"{n.replace('Rpg_', '')} {k}" for n, k in sorted(top.items(), key=lambda x: -x[1])[:4]))
        print(f"{row.get('title', p)[:44]:44} at most {worst[1]:3} models, {worst[0]:5} nodes (at {worst[2]} ms: {worst[3]}); {busy / max(1, len(row['frames'])):.0f} nodes on average")


def gif(path, pics, ms, colours=250):
    """A GIF in which what does not change is not written again: far smaller than what Pillow makes of the same pictures."""
    import subprocess
    import tempfile
    pics = [np.asarray(p) for p in pics]
    raw = b"".join(p.tobytes() for p in pics)
    said = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % pics[0].shape[1::-1], "-r", "1000/%d" % ms, "-i", "-"]
    with tempfile.TemporaryDirectory() as d:
        pal = os.path.join(d, "colours.png")
        subprocess.run(said + ["-vf", "palettegen=max_colors=%d:reserve_transparent=1:stats_mode=full" % colours, "-frames:v", "1", pal], input=raw, check=True)
        subprocess.run(said + ["-i", pal, "-lavfi", "paletteuse=dither=none:diff_mode=rectangle", "-gifflags", "+transdiff+offsetting", "-loop", "0", path], input=raw, check=True)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "cost":
        return cost(sys.argv[2:])
    a = argparse.ArgumentParser()
    a.add_argument("do", choices=["film", "strip", "one"])
    a.add_argument("data")
    a.add_argument("out")
    a.add_argument("--size", default=None)
    a.add_argument("--ground", default="meadow", choices=list(GROUNDS))
    a.add_argument("--hour", type=float, default=12)
    a.add_argument("--step", type=int, default=1, choices=[0, 1, 2, 3], help="what the band carries and wears: the first land's, the second's, the third's; 0: plain stand-ins")
    a.add_argument("--from", dest="lo", type=int, default=0)
    a.add_argument("--to", dest="hi", type=int, default=10 ** 9)
    a.add_argument("--at", type=int, default=0)
    a.add_argument("--whole", action="store_true")
    a.add_argument("--slow", type=float, default=1.0)
    a.add_argument("--n", type=int, default=12)
    a.add_argument("--cols", type=int, default=4)
    a.add_argument("--ssaa", type=int, default=2)
    o = a.parse_args()
    row = json.loads(open(o.data).readline())
    frames, tick = row["frames"], row.get("tick", 50)
    frames = frames[max(0, o.lo // tick):max(1, min(len(frames), o.hi // tick))]
    size = tuple(int(v) for v in (o.size or {"film": "640x360", "strip": "480x270", "one": "1280x720"}[o.do]).split("x"))
    cut = None if o.whole else part(frames)
    th = Theatre(o.ground, o.hour, o.step)
    th.tick = tick
    if o.do == "one":
        i = min(len(frames) - 1, o.at // tick)
        for f in frames[max(0, i - 40):i]:
            th.leaves(f)
        Image.fromarray(th.picture(frames[i], cut, size, o.ssaa)).save(o.out)
        print(o.out, frames[i]["title"], frames[i].get("ms"))
        return
    if o.do == "strip":
        at = [round(k * (len(frames) - 1) / max(1, o.n - 1)) for k in range(o.n)]
        rows = -(-o.n // o.cols)
        board = Image.new("RGB", (size[0] * o.cols, size[1] * rows), (17, 19, 26))
        pen = ImageDraw.Draw(board)
        done = -1
        for k, i in enumerate(at):
            for f in frames[done + 1:i]:
                th.leaves(f)
            done = i
            x, y = k % o.cols * size[0], k // o.cols * size[1]
            board.paste(Image.fromarray(th.picture(frames[i], cut, size, o.ssaa)), (x, y))
            pen.text((x + 6, y + 4), f"{i * tick / 1000:.2f} s", font=ImageFont.truetype(FONT % "SemiBold", 14), fill=(20, 22, 30))
        board.save(o.out)
        print(o.out, board.size, "the game's own, not drawn:", ", ".join(sorted(th.stock)) or "none")
        return
    pics = [th.picture(f, cut, size, o.ssaa) for f in frames]
    if o.out.endswith(".gif"):
        gif(o.out, pics, int(tick * o.slow))
    else:
        import subprocess
        w = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(1000 / tick / o.slow), "-i", "-", "-c:v", "libx264", "-pix_fmt",
                              "yuv420p", "-crf", "19", "-preset", "veryfast", o.out], stdin=subprocess.PIPE)
        for p in pics:
            w.stdin.write(p.tobytes())
        w.stdin.close()
        w.wait()
    print(o.out, len(pics), "pictures", os.path.getsize(o.out) // 1024, "KB; the game's own, not drawn:", ", ".join(sorted(th.stock)) or "none")


if __name__ == "__main__":
    main()
