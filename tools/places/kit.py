"""The drawing board for a camp or a place: a small stretch of ground with everything that stands on it, written down as
data (src/main/resources/rpg/sites/<key>.json) that world/Places.java lays into a land.

x is east, z is south, y is up; a block (0, 0, 0) is the ground block in the middle of the clearing, so feet stand at
y = 1 on level ground. The road comes in from the west and leaves by the east along z = 0, three blocks wide. Places of
feet and eyes (spots, shots) are given in the same measure with decimals: the middle of column 3 is 3.5.

Everything of the game's is named, never copied: its prefabs by path, its blocks by name. Chance is drawn here from a
seed of the place's own, so what is written down is what stands there."""
import json
import math
import os
import random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "src", "main", "resources", "rpg", "sites")
S, E, N, W = 0, 1, 2, 3                      # which way a thing's front looks: the quarter turns that bring its south there


def cell(seed, x, z):
    """Chance by place, 0 to 1."""
    h = (seed * 0x9E3779B1 ^ (x * 0x85EBCA77) ^ (z * 0xC2B2AE3D)) & 0xFFFFFFFF
    h = ((h ^ (h >> 15)) * 0x2C1B3C6D) & 0xFFFFFFFF
    h = ((h ^ (h >> 12)) * 0x297A2D39) & 0xFFFFFFFF
    return ((h ^ (h >> 15)) & 0xFFFFFFFF) / 4294967296.0


def hills(seed, x, z, size):
    """Rolling chance, 0 to 1, about size blocks from hill to hill."""
    u, v = x / size, z / size
    i, k = math.floor(u), math.floor(v)
    a, b = u - i, v - k
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return ((cell(seed, i, k) * (1 - a) + cell(seed, i + 1, k) * a) * (1 - b)
            + (cell(seed, i, k + 1) * (1 - a) + cell(seed, i + 1, k + 1) * a) * b)


def off(px, pz, line):
    """How far a place lies from a line of places."""
    best = 1e9
    for (ax, az), (bx, bz) in zip(line, line[1:] or line):
        dx, dz = bx - ax, bz - az
        n = dx * dx + dz * dz
        t = 0 if n == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / n))
        best = min(best, math.hypot(px - ax - t * dx, pz - az - t * dz))
    return best


class Place:
    def __init__(self, key, about, west, north, east, south, land="woods", ease=5, seed=1, sky=14, corner=7.0, ragged=2.2):
        """west to south: the columns that are ours, a rounded and ragged field. sky: how high the air over it is cleared."""
        self.key, self.about, self.land, self.ease, self.seed, self.sky = key, about, land, ease, seed, sky
        self.box = (west, north, east, south)
        self.h, self.top, self.cells = {}, {}, {}
        self.prefabs, self.loose, self.spots, self.shots, self.marks = [], [], {}, {}, []
        self.held = set()                     # columns something stands on: nothing is scattered there
        self.rng = random.Random(seed)
        mx, mz, rx, rz = (west + east) / 2, (north + south) / 2, (east - west) / 2, (south - north) / 2
        for x in range(west, east + 1):
            for z in range(north, south + 1):
                dx, dz = max(0.0, abs(x - mx) - (rx - corner)), max(0.0, abs(z - mz) - (rz - corner))
                edge = corner - ragged * hills(seed, x, z, 5.0)
                if math.hypot(dx, dz) <= edge or abs(z) <= 2:
                    self.h[(x, z)] = 0

    # ---- the ground
    def mine(self, x, z):
        return (x, z) in self.h

    def raise_(self, cx, cz, rx, rz, high, flat=0.35, rough=0.0, only=None):
        """A hill (or a hollow, high below 0) over an oval: level on top as far as flat goes, then down."""
        for (x, z) in self.h:
            d = math.hypot((x + 0.5 - cx) / rx, (z + 0.5 - cz) / rz)
            if d >= 1 or only and not only(x, z):
                continue
            t = 1.0 if d <= flat else (1 - d) / (1 - flat)
            t = t * t * (3 - 2 * t)
            v = high * t + rough * (hills(self.seed + 5, x, z, 3.5) - 0.5) * (1 if t < 1 else 0)
            self.h[(x, z)] = max(self.h[(x, z)], round(v)) if high > 0 else min(self.h[(x, z)], round(v))

    def level(self, x0, z0, x1, z1, y=0):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if self.mine(x, z):
                    self.h[(x, z)] = y

    def soil(self, name, x, z):
        if self.mine(x, z):
            self.top[(x, z)] = name

    def path(self, line, wide, core="Soil_Pathway", edge=("Soil_Pathway", "Soil_Dirt", None), fray=1.2):
        """Ground worn by feet along a line of places; its edges fray into the grass."""
        for (x, z) in self.h:
            d = off(x + 0.5, z + 0.5, line)
            rag = (hills(self.seed + 11, x, z, 2.6) - 0.5) * fray
            if d <= wide / 2 + rag * 0.5:
                self.top[(x, z)] = core
            elif d <= wide / 2 + 1.0 + rag and (x, z) not in self.top:
                pick = edge[int(cell(self.seed + 13, x, z) * len(edge))]
                if pick:
                    self.top[(x, z)] = pick

    def patch(self, names, cx, cz, rx, rz, full=0.6):
        """An oval of other ground: whole in the middle, in pieces towards its edge."""
        for (x, z) in self.h:
            d = math.hypot((x + 0.5 - cx) / rx, (z + 0.5 - cz) / rz) + (hills(self.seed + 17, x, z, 2.5) - 0.5) * 0.5
            if d < full or d < 1 and cell(self.seed + 19, x, z) > (d - full) / (1 - full):
                n = names[int(cell(self.seed + 23, x, z) * len(names))]
                if n:
                    self.top[(x, z)] = n

    # ---- what stands on it
    def put(self, name, x, y, z, turn=0):
        """One block of the game's (or of ours) in a cell; "" clears the cell."""
        self.cells[(x, y, z)] = (name, turn)
        if y <= 3:
            self.held.add((x, z))

    def on(self, name, x, z, turn=0, up=0):
        """One block on the ground of its column."""
        self.put(name, x, self.h.get((x, z), 0) + 1 + up, z, turn)

    def fill(self, name, x0, y0, z0, x1, y1, z1, turn=0):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(name, x, y, z, turn)

    def hang(self, name, x, top, z, rope, by="Deco_Rope"):
        """A lamp on a rope: top is the cell the rope is tied under, rope how many cells it is long."""
        for k in range(rope):
            self.put(by, x, top - 1 - k, z)
        self.put(name, x, top - 1 - rope, z)

    def prefab(self, path, x, z, turn=0, y=None, cut=None, hold=()):
        """One of the game's prefabs with its ground block on a column. cut: boxes (x0, y0, z0, x1, y1, z1) of the place where its leaves are left out."""
        self.prefabs.append((path, x, self.h.get((x, z), 0) if y is None else y, z, turn % 4, cut or []))
        for (dx0, dz0, dx1, dz1) in hold:
            for a in range(dx0, dx1 + 1):
                for b in range(dz0, dz1 + 1):
                    self.held.add((x + a, z + b))

    def hold(self, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.held.add((x, z))

    def scatter(self, names, n, where, clear=0):
        """n small things by chance on free ground: where says how likely a column is, 0 to 1."""
        cols = [c for c in self.h if c not in self.held and self.top.get(c) not in ("Soil_Pathway",)]
        self.rng.shuffle(cols)
        done = 0
        for (x, z) in cols:
            if done >= n:
                break
            if (x, z) in self.held or self.rng.random() > where(x, z):
                continue
            if clear and any((x + a, z + b) in self.held for a in range(-clear, clear + 1) for b in range(-clear, clear + 1)):
                continue
            self.on(names[self.rng.randrange(len(names))], x, z, self.rng.randrange(4))
            done += 1
        return done

    # ---- what the game's code asks for
    def spot(self, name, x, z, look, reach=2.4, block=None, y=None):
        """A named place to stand: feet at (x, z), looking at a place (x, z) or along a wind. block: the block one uses there."""
        if isinstance(look, tuple):
            yaw = math.degrees(math.atan2(-(look[0] - x), -(look[1] - z)))
        else:
            yaw = {S: 180.0, E: -90.0, N: 0.0, W: 90.0}[look]
        if y is None:
            y = self.h.get((math.floor(x), math.floor(z)), 0) + 1
        self.spots[name] = (round(x, 2), y, round(z, 2), round(yaw, 1), reach, block)

    def shot(self, name, eye, at):
        """Where the camera stands and what it looks at while a thing is asked about."""
        self.shots[name] = (eye, at)

    def sound(self, name, x, y, z):
        self.marks.append((name, x, y, z))

    # ---- written down
    def data(self):
        w, n, e, s = self.box
        soils, letters = [], {}
        alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for v in sorted(set(self.top.values())):
            letters[v] = alphabet[len(soils)]
            soils.append(v)
        ground, soil = [], []
        for z in range(n, s + 1):
            ground.append("".join(" " if (x, z) not in self.h else height(self.h[(x, z)]) for x in range(w, e + 1)).rstrip())
            soil.append("".join(letters[self.top[(x, z)]] if (x, z) in self.top else " " for x in range(w, e + 1)).rstrip())
        blocks = {}
        for (x, y, z), (name, turn) in sorted(self.cells.items(), key=lambda c: (c[1][0], c[1][1], c[0][1], c[0][2], c[0][0])):
            blocks.setdefault(name + ("@%d" % turn if turn else ""), []).append((x, y, z))
        return {
            "about": self.about, "land": self.land, "box": list(self.box), "ease": self.ease, "sky": self.sky,
            "ground": ground, "soils": soils, "soil": soil,
            "prefabs": [[p, x, y, z, t] + ([[list(c) for c in cut]] if cut else []) for p, x, y, z, t, cut in self.prefabs],
            "blocks": {k: " ".join("%d,%d,%d" % c for c in v) for k, v in blocks.items()},
            "spots": {k: [v[0], v[1], v[2], v[3], v[4]] + ([list(v[5])] if v[5] else []) for k, v in self.spots.items()},
            "shots": {k: [round(q, 2) for q in (*a, *b)] for k, (a, b) in self.shots.items()},
        }

    def write(self):
        os.makedirs(OUT, exist_ok=True)
        d = self.data()
        j = lambda v: json.dumps(v, ensure_ascii=False)
        lines = []
        for k, v in d.items():
            if k in ("ground", "soil") or k == "prefabs" and v:
                lines.append('  %s: [\n%s\n  ]' % (j(k), ",\n".join("    " + j(r) for r in v)))
            elif k in ("blocks", "spots", "shots") and v:
                lines.append('  %s: {\n%s\n  }' % (j(k), ",\n".join("    %s: %s" % (j(a), j(b)) for a, b in v.items())))
            else:
                lines.append("  %s: %s" % (j(k), j(v)))
        t = "{\n" + ",\n".join(lines) + "\n}\n"
        json.loads(t)
        with open(os.path.join(OUT, self.key + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        return len(t)


def height(v):
    """A height as one letter: 0 to 9, a for 10 and on, A for -1 and on down."""
    return str(v) if 0 <= v <= 9 else chr(ord("a") + v - 10) if v > 9 else chr(ord("A") - v - 1)
