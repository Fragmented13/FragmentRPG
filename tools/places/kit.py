"""The drawing board for a camp or a place: everything that stands at a stop, written down as data
(src/main/resources/rpg/sites/<key>.json) that world/Drawn.java lays into a land.

x is east, z is south, y is up, all from the stop's middle. The road comes in from the west and leaves by the east along
z = 0. The stop's own floor is a level disc 27 across (piece "0"). Beyond it a place may have more ground of its own: level
pieces ("A" and on), each of which will lie as high as the land about it, and free ground (".") between them that lies as
the land does and can be walked everywhere. A thing stands on a piece (y = 0 is that piece's ground block, feet at y = 1) or,
on free ground, on its own column. Whoever draws sets the piece with `on_piece`.

Everything of the game's is named, never copied: its prefabs by path, its blocks by name; "@role" is one of the land's own
things (rpg/lands.json, dress), for a place that must stand in any land. "lit>dark" is a lamp of two blocks. Chance is
drawn here from a seed of the place's own, so what is written down is what stands there."""
import json
import math
import os
import random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "src", "main", "resources", "rpg", "sites")
S, E, N, W = 0, 1, 2, 3                      # which way a thing's front looks: the quarter turns that bring its south there
FLOOR = 13.5                                 # how far the stop's own floor reaches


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
    def __init__(self, key, about, seed=1, sky=14):
        """sky: how high the air over it is cleared of what grew there."""
        self.key, self.about, self.seed, self.sky = key, about, seed, sky
        self.part = {(x, z): "0" for x in range(-14, 15) for z in range(-14, 15) if math.hypot(x, z) <= FLOOR}
        self.h, self.top, self.cells = {}, {}, {}
        self.later = {}                       # {(from night, to night): cells}
        self.steps, self.spots = [], {}
        self.held = set()                     # columns something stands on: nothing is scattered there
        self.rng = random.Random(seed)
        self.base = "0"
        self.night, self.until = 1, 9        # what is put from now on is there from this night of a land to that one (a camp's: a land has three)

    # ---- the ground
    def mine(self, x, z):
        return (x, z) in self.part

    def piece(self, letter, where):
        """More level ground: the columns where(x, z) says, none of them the floor's. where: a test, or (x0, z0, x1, z1) with its corners off."""
        f = self._where(where)
        for x in range(-34, 35):
            for z in range(-34, 35):
                if self.part.get((x, z), ".") == "." and f(x, z):
                    self.part[(x, z)] = letter

    def free(self, where):
        """Ground of ours that lies as the land does."""
        f = self._where(where)
        for x in range(-34, 35):
            for z in range(-34, 35):
                if (x, z) not in self.part and f(x, z):
                    self.part[(x, z)] = "."

    def filled(self, where):
        """Ground something of ours stands on whole (a crag, a mound): filled up to the floor where the land is lower, left where it is higher."""
        f = self._where(where)
        for x in range(-34, 35):
            for z in range(-34, 35):
                if (x, z) not in self.part and f(x, z):
                    self.part[(x, z)] = "+"

    @staticmethod
    def _where(w):
        if callable(w):
            return w
        x0, z0, x1, z1 = w
        return lambda x, z: x0 <= x <= x1 and z0 <= z <= z1 and not (x in (x0, x1) and z in (z0, z1))

    @staticmethod
    def oval(cx, cz, rx, rz):
        return lambda x, z: ((x + 0.5 - cx) / rx) ** 2 + ((z + 0.5 - cz) / rz) ** 2 <= 1

    def on_piece(self, letter):
        """What is put from now on stands on this piece; "." for its own column's ground."""
        self.base = letter

    def raise_(self, cx, cz, rx, rz, high, flat=0.35, rough=0.0, only=None):
        """A hump (or a hollow, high below 0) over an oval of level ground: level on top as far as flat goes, then down."""
        for (x, z), q in self.part.items():
            d = math.hypot((x + 0.5 - cx) / rx, (z + 0.5 - cz) / rz)
            if q == "." or d >= 1 or only and not only(x, z):
                continue
            t = 1.0 if d <= flat else (1 - d) / (1 - flat)
            t = t * t * (3 - 2 * t)
            v = round(high * t + rough * (hills(self.seed + 5, x, z, 3.5) - 0.5) * (1 if t < 1 else 0))
            was = self.h.get((x, z), 0)
            self.h[(x, z)] = max(was, v) if high > 0 else min(was, v)

    def soil(self, name, x, z):
        if self.mine(x, z):
            self.top[(x, z)] = name

    def path(self, line, wide, core="Soil_Pathway", edge=("Soil_Pathway", "Soil_Dirt", None), fray=1.2):
        """Ground worn by feet along a line of places; its edges fray into the grass."""
        for (x, z) in self.part:
            d = off(x + 0.5, z + 0.5, line)
            rag = (hills(self.seed + 11, x, z, 2.6) - 0.5) * fray
            if d <= wide / 2 + rag * 0.5:
                self.top[(x, z)] = core
            elif d <= wide / 2 + 1.0 + rag and (x, z) not in self.top:
                pick = edge[int(cell(self.seed + 13, x, z) * len(edge))]
                if pick:
                    self.top[(x, z)] = pick

    def patch(self, names, cx, cz, rx, rz, full=0.6, over=True):
        """An oval of other ground: whole in the middle, in pieces towards its edge."""
        for (x, z) in self.part:
            d = math.hypot((x + 0.5 - cx) / rx, (z + 0.5 - cz) / rz) + (hills(self.seed + 17, x, z, 2.5) - 0.5) * 0.5
            if (over or (x, z) not in self.top) and (d < full or d < 1 and cell(self.seed + 19, x, z) > (d - full) / (1 - full)):
                n = names[int(cell(self.seed + 23, x, z) * len(names))]
                if n:
                    self.top[(x, z)] = n

    # ---- what stands on it
    def put(self, name, x, y, z, turn=0):
        """One block of the game's (or of ours) in a cell; "" clears the cell."""
        if (self.night, self.until) == (1, 9):
            self.cells[(self.base, x, y, z)] = (name, turn)
        else:
            self.later.setdefault((self.night, self.until), {})[(self.base, x, y, z)] = (name, turn)
        if y <= 3 and name:
            self.held.add((x, z))

    def nights(self, first, last=9):
        """What is put from now on is there from a land's first-th night on, and no longer than its last-th. nights(1) is what always stands."""
        self.night, self.until = first, last

    # ---- what makes a camp theirs (world/Camp)
    def corner(self, n, bed, own):
        """The n-th of the band sleeps here: bed (x, z, turn) or (x, y, z, turn), where the game's bed would lie; own the same, for the stand with their things."""
        for name, q in (("roll", bed), ("own", own)):
            x, y, z, turn = q if len(q) == 4 else (q[0], self.ground(q[0], q[1]) + 1, q[1], q[2])
            self.block_spot("%s:%d" % (name, n), x, y, z, turn)
            self.held.add((x, z))

    def trophies(self, cells, turn):
        """Where what they have beaten hangs, the best place first: cells (x, y, z) before a wall, their front looking to turn."""
        n = sum(k.startswith("trophy:") for k in self.spots)
        for k, (x, y, z) in enumerate(cells):
            self.block_spot("trophy:%d" % (n + k + 1), x, y, z, turn)

    def block_spot(self, name, x, y, z, turn):
        self.spots[name] = [x + 0.5, y, z + 0.5, {S: 180.0, E: -90.0, N: 0.0, W: 90.0}[turn], 0.0, self.base]

    def sign(self, word, x, y, z, turn):
        """A station's sign: its cell is the one right under the beam it hangs from, and it reaches two blocks down from there."""
        self.put("Fragment_Rpg_Sign_" + word, x, y, z, turn)

    def gallows(self, word, x, z, arm, turn, high=5, post="Wood_Softwood_Beam", along=None, lamp=None):
        """A post with an arm and a station's sign on it. arm: which way the arm reaches (S, E, N, W); turn: which way the sign looks; high: the arm's height over the ground."""
        dx, dz = {S: (0, 1), E: (1, 0), N: (0, -1), W: (-1, 0)}[arm]
        g = self.ground(x, z)
        for k in range(1, high + 1):
            self.put(post, x, g + k, z)
        lie = along if along is not None else (4 if dz else 5)
        for k in range(1, 3):
            self.put(post, x + dx * k, g + high, z + dz * k, lie)
        self.sign(word, x + dx, g + high - 1, z + dz, turn)
        if lamp:
            self.put(lamp, x, g + high + 1, z)

    def ground(self, x, z):
        return self.h.get((x, z), 0) if self.base != "." else 0

    def on(self, name, x, z, turn=0, up=0):
        """One block on the ground of its column."""
        self.put(name, x, self.ground(x, z) + 1 + up, z, turn)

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

    def prefab(self, path, x, z, turn=0, y=None, hold=()):
        """One of the game's prefabs (or a role's) with its ground block on a column."""
        self.steps.append([path, x, self.ground(x, z) if y is None else y, z, turn % 4, self.base])
        self.held.add((x, z))
        for (dx0, dz0, dx1, dz1) in hold:
            self.hold(x + dx0, z + dz0, x + dx1, z + dz1)

    def cut(self, *box):
        """Leaves of what was set so far that are left out: a box x0, y0, z0, x1, y1, z1."""
        self.steps.append(["cut", list(box), self.base])

    def hold(self, x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.held.add((x, z))

    def scatter(self, names, n, where, clear=0, bare=("Soil_Pathway", "@worn")):
        """n small things by chance on free ground: where says how likely a column is, 0 to 1."""
        cols = [c for c in sorted(self.part) if c not in self.held and self.top.get(c) not in bare]
        self.rng.shuffle(cols)
        done, was = 0, self.base
        for (x, z) in cols:
            if done >= n:
                break
            if (x, z) in self.held or self.rng.random() > where(x, z):
                continue
            if clear and any((x + a, z + b) in self.held for a in range(-clear, clear + 1) for b in range(-clear, clear + 1)):
                continue
            self.base = "." if self.part[(x, z)] == "+" else self.part[(x, z)]
            self.on(names[self.rng.randrange(len(names))], x, z, self.rng.randrange(4))
            done += 1
        self.base = was
        return done

    # ---- what the game's code asks for
    def spot(self, name, x, z, look, reach=2.4, block=None, y=None):
        """A named place to stand: feet at (x, z), looking at a place (x, z) or along a wind. block: the block one uses there."""
        if isinstance(look, tuple):
            yaw = math.degrees(math.atan2(-(look[0] - x), -(look[1] - z)))
        else:
            yaw = {S: 180.0, E: -90.0, N: 0.0, W: 90.0}[look]
        c = (math.floor(x), math.floor(z))
        if y is None:
            y = self.ground(*c) + 1
        if y <= self.ground(*c) + 1.6:
            self.held.add(c)
        self.spots[name] = [round(x, 2), y, round(z, 2), round(yaw, 1), reach, self.base] + ([list(block)] if block else [])

    # ---- written down
    def data(self):
        xs, zs = [c[0] for c in self.part], [c[1] for c in self.part]
        w, n, e, s = min(xs), min(zs), max(xs), max(zs)
        alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        soils = sorted(set(self.top.values()))
        letters = {v: alphabet[k] for k, v in enumerate(soils)}
        row = lambda f: ["".join(f((x, z)) for x in range(w, e + 1)).rstrip() for z in range(n, s + 1)]
        for (x, z), q in self.part.items():             # a level piece meets what lies round it at its own height
            if self.h.get((x, z)) and any(self.part.get((x + a, z + b)) != q for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                raise ValueError("%s: column %d %d lies %d over its piece at that piece's edge" % (self.key, x, z, self.h[(x, z)]))
        for (base, x, y, z), (name, _) in [q for c in [self.cells, *self.later.values()] for q in c.items()]:       # the road's whole width stays free where it comes in and goes out, whichever way it bends there
            if name and y in (1, 2, 3) and base in "0." and not name.startswith(("Plant_", "Rubble_", "@fern", "@bush", "@tuft", "@flower", "@rubble", "Fragment_Rpg_Gl", "Fragment_Rpg_Bunting", "Fragment_Rpg_Sign")) and (abs(x) >= 10 and abs(z) <= 4 or abs(x) >= 12 and abs(z) <= 5):
                raise ValueError("%s: %s at %d %d stands in the mouth of the road" % (self.key, name, x, z))
        def grouped(cells):
            groups = {}
            for (base, x, y, z), (name, turn) in sorted(cells.items(), key=lambda c: (c[0][0], c[1][0], c[1][1], c[0][2], c[0][3], c[0][1])):
                groups.setdefault(base, {}).setdefault(name + ("@%d" % turn if turn else ""), []).append((x, y, z))
            return {g: {k: " ".join("%d,%d,%d" % c for c in v) for k, v in b.items()} for g, b in groups.items()}
        out = {
            "about": self.about, "box": [w, n, e, s], "sky": self.sky,
            "parts": row(lambda c: self.part.get(c, " ")), "over": row(lambda c: height(self.h[c]) if self.h.get(c) else " "),
            "soils": soils, "soil": row(lambda c: letters[self.top[c]] if c in self.top else " "),
            "steps": self.steps,
            "blocks": grouped(self.cells),
            "spots": self.spots,
        }
        if self.later:
            out["later"] = [{"from": a, "to": b, "blocks": grouped(c)} for (a, b), c in sorted(self.later.items())]
        return out

    def write(self):
        os.makedirs(OUT, exist_ok=True)
        j = lambda v: json.dumps(v, ensure_ascii=False)
        lines = []
        for k, v in self.data().items():
            if k in ("parts", "over", "soil", "steps") and v:
                lines.append('  %s: [\n%s\n  ]' % (j(k), ",\n".join("    " + j(r) for r in v)))
            elif k == "blocks":
                lines.append('  %s: {\n%s\n  }' % (j(k), ",\n".join("    %s: {\n%s\n    }" % (j(g), ",\n".join("      %s: %s" % (j(a), j(b)) for a, b in of.items())) for g, of in v.items())))
            elif k == "later":
                lines.append('  %s: [\n%s\n  ]' % (j(k), ",\n".join('    {"from": %d, "to": %d, "blocks": {\n%s\n    }}' % (q["from"], q["to"], ",\n".join("      %s: {\n%s\n      }" % (
                    j(g), ",\n".join("        %s: %s" % (j(a), j(b)) for a, b in of.items())) for g, of in q["blocks"].items())) for q in v)))
            elif k == "spots":
                lines.append('  %s: {\n%s\n  }' % (j(k), ",\n".join("    %s: %s" % (j(a), j(b)) for a, b in v.items())))
            else:
                lines.append("  %s: %s" % (j(k), j(v)))
        t = "{\n" + ",\n".join(lines) + "\n}\n"
        json.loads(t)
        with open(os.path.join(OUT, self.key + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        return len(t)


def height(v):
    """A height as one letter: 1 to 9, a for 10 and on, A for -1 and on down."""
    return str(v) if 0 <= v <= 9 else chr(ord("a") + v - 10) if v > 9 else chr(ord("A") - v - 1)
