"""Small parts for building places out of blocks: noise, islands torn out of a land, lines, posts, plants.

A place is a dict {(x, y, z): (block name, rotation)}; y 0 is the ground's top layer, x grows east, z grows south.
A rotation is Hytale's own index, roll * 16 + pitch * 4 + yaw, in quarters: at 0 furniture looks south (+z), at 1 east,
at 2 north, at 3 west. "Empty" clears a cell of what a piece of the game's brought.
"""
import math

SOUTH, EAST, NORTH, WEST = 0, 1, 2, 3


def cell(seed, *p):
    """A number from 0 to 1 for a cell, always the same one."""
    h = seed & 0xffffffffffffffff
    for v in p + (seed,):
        h = (h + 0x9e3779b97f4a7c15 + (int(math.floor(v * 8)) & 0xffffffff)) & 0xffffffffffffffff
        h = (h ^ (h >> 30)) * 0xbf58476d1ce4e5b9 & 0xffffffffffffffff
        h = (h ^ (h >> 27)) * 0x94d049bb133111eb & 0xffffffffffffffff
        h ^= h >> 31
    return h / 18446744073709551616.0


def noise(seed, x, z, size):
    """Smooth noise from 0 to 1 with bumps about `size` blocks across."""
    x, z = x / size, z / size
    a, b = math.floor(x), math.floor(z)
    u, v = x - a, z - b
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    k = lambda i, j: cell(seed, a + i, b + j)
    return (k(0, 0) * (1 - u) + k(1, 0) * u) * (1 - v) + (k(0, 1) * (1 - u) + k(1, 1) * u) * v


def rough(seed, x, z, size):
    return (noise(seed, x, z, size) * 4 + noise(seed + 1, x, z, size / 2) * 2 + noise(seed + 2, x, z, size / 4)) / 7


def pick(of, r):
    """One of a list by a number from 0 to 1; an entry may be (name, weight)."""
    of = [o if isinstance(o, tuple) else (o, 1) for o in of]
    r *= sum(w for _, w in of)
    for n, w in of:
        if r < w:
            return n
        r -= w
    return of[-1][0]


class Place(dict):
    """Cells with a few ways to fill them."""

    def put(self, x, y, z, name, turn=0):
        self[(int(x), int(y), int(z))] = (name, turn)

    def box(self, x0, y0, z0, x1, y1, z1, name, turn=0):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.put(x, y, z, name(x, y, z) if callable(name) else name, turn)

    def clear(self, x0, y0, z0, x1, y1, z1):
        self.box(x0, y0, z0, x1, y1, z1, 'Empty')

    def free(self, x, y, z):
        return self.get((x, y, z), ('Empty', 0))[0] == 'Empty'

    def post(self, x, y, z, high, name, turn=0):
        self.box(x, y, z, x, y + high - 1, z, name, turn)


def _matrix(i):
    y, p, r = i & 3, i >> 2 & 3, i >> 4 & 3
    c, s = (1, 0, -1, 0), (0, 1, 0, -1)
    a, b, d, e, f, g = c[y], s[y], c[p], s[p], c[r], s[r]
    return (a * f + b * e * g, -a * g + b * e * f, b * d, d * g, d * f, -e, -b * f + a * e * g, b * g + a * e * f, a * d)


_MAT = [_matrix(i) for i in range(64)]
_OF = {}
for _i, _m in enumerate(_MAT):
    _OF.setdefault(_m, _i)


def spun(i, q):
    """The rotation index of a block of index i in a thing turned by q quarters."""
    if q % 4 == 0 or i == 0:
        return i if q % 4 == 0 else q % 4
    a, b = _MAT[q % 4], _MAT[i]
    return _OF[tuple(sum(a[3 * r + k] * b[3 * k + c] for k in range(3)) for r in range(3) for c in range(3))]


def state(name, which):
    """A block in one of its states, named as the game names it (a roof's corner, a fence that turns)."""
    return '*%s_State_Definitions_%s' % (name.lstrip('*'), which)


class Part:
    """Something drawn in a place of its own and set down turned: x to the right, z toward whoever comes to it (its front looks along +z), y 0 its floor."""

    def __init__(self, at, turn=0, into=None):
        self.at, self.turn, self.p = at, turn % 4, Place() if into is None else into

    def to(self, x, y, z):
        """A cell of its own as a cell of the island."""
        a, b = [(x, z), (z, -x), (-x, -z), (-z, x)][self.turn]
        return self.at[0] + a, self.at[1] + y, self.at[2] + b

    def spot(self, x, y, z):
        """The same for a place between cells (the middle of cell 3 is 3.5)."""
        a, b = [(x, z), (z, -x), (-x, -z), (-z, x)][self.turn]
        w = [(0, 0), (0, 1), (1, 1), (1, 0)][self.turn]
        return [round(self.at[0] + a + w[0], 2), round(self.at[1] + y, 2), round(self.at[2] + b + w[1], 2)]

    def put(self, x, y, z, name, rot=0):
        self.p.put(*self.to(x, y, z), name, spun(rot, self.turn))

    def get(self, x, y, z):
        return self.p.get(self.to(x, y, z), ('Empty', 0))[0]

    def free(self, x, y, z):
        return self.p.free(*self.to(x, y, z))

    def cut(self, x0, y0, z0, x1, y1, z1):
        """Takes out what it has put into a box."""
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.p.pop(self.to(x, y, z), None)

    def box(self, x0, y0, z0, x1, y1, z1, name, rot=0):
        """name: a block, a list to pick from by the cell, or a function of x, y, z that gives one (or None, or a pair with its rotation)."""
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    n = name(x, y, z) if callable(name) else pick(name, cell(5, *self.to(x, y, z))) if isinstance(name, list) else name
                    if n:
                        self.put(x, y, z, *(n if isinstance(n, tuple) else (n, rot)))

    def post(self, x, y, z, high, name, rot=0):
        self.box(x, y, z, x, y + high - 1, z, name, rot)

    def ring(self, x0, z0, x1, z1, y0, y1, name, rot=0):
        """The four walls of a box, corners and all."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    self.box(x, y0, z, x, y1, z, name, rot)

    def gable(self, x0, x1, z0, z1, y, roof, over=1, ends=None, ridge=None, along='x', steep=False, out=1):
        """
        A pitched roof over the walls x0..x1, z0..z1, its ridge along x or z; it begins at y, over its eaves (over blocks out), and stands out over the gables by out.
        ends: what the gables are filled with; ridge: what lies on the ridge of a roof of an odd width. Gives the height of its highest blocks.
        """
        a0, a1, b0, b1 = (x0, x1, z0, z1) if along == 'x' else (z0, z1, x0, x1)
        n, up = roof + ('_Steep' if steep else ''), 2 if steep else 1
        low, high = b0 - over, b1 + over
        k = 0
        put = lambda a, h, b, name, r: self.put(a, h, b, name, r) if along == 'x' else self.put(b, h, a, name, r)
        while low + k <= high - k:
            lo, hi, h = low + k, high - k, y + up * k
            for a in range(a0 - out, a1 + out + 1):
                if lo < hi:
                    put(a, h, lo, n, NORTH if along == 'x' else WEST)
                    put(a, h, hi, n, SOUTH if along == 'x' else EAST)
                else:
                    put(a, h, lo, ridge or roof + '_Flat', 0 if along == 'x' else 1)
            if ends:
                for b in range(lo + 1, hi):
                    if b0 <= b <= b1:
                        for a in (a0, a1):
                            for q in range(up):
                                e = ends(a, h + q, b) if callable(ends) else ends
                                if e:
                                    put(a, h + q, b, *(e if isinstance(e, tuple) else (e, 0)))
            k += 1
        return y + up * (k - 1)

    def hip(self, x0, x1, z0, z1, y, roof, over=1, steep=False, stop=99, fill=None):
        """A roof that falls to all four sides, over the walls x0..x1, z0..z1, with its corners; stop: so many rings at the most. Gives the height over its last ring and what it leaves open there."""
        n, up, k = roof + ('_Steep' if steep else ''), 2 if steep else 1, 0
        x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over
        while x0 < x1 and z0 < z1 and k < stop:
            for x in range(x0 + 1, x1):
                self.put(x, y, z0, n, NORTH)
                self.put(x, y, z1, n, SOUTH)
            for z in range(z0 + 1, z1):
                self.put(x0, y, z, n, WEST)
                self.put(x1, y, z, n, EAST)
            for x, z, r in ((x1, z1, 0), (x1, z0, 1), (x0, z0, 2), (x0, z1, 3)):
                self.put(x, y, z, state(n, 'Corner_Left'), r)
            if fill and k:
                self.box(x0 + 1, y, z0 + 1, x1 - 1, y + up - 1, z1 - 1, fill)
            x0, x1, z0, z1, y, k = x0 + 1, x1 - 1, z0 + 1, z1 - 1, y + up, k + 1
        return y, (x0, x1, z0, z1)

    def fence(self, cells, name, y=1, shut=False):
        """A fence along columns that lie side by side, turned as it goes; shut: its last joins its first."""
        cells = [tuple(c) for c in cells]
        n = len(cells)
        for i, (x, z) in enumerate(cells):
            to = [cells[(i + d) % n] for d in (-1, 1) if shut or 0 <= i + d < n]
            d = {(a - x, b - z) for a, b in to if abs(a - x) + abs(b - z) == 1}
            if d <= {(1, 0), (-1, 0)}:
                self.put(x, y, z, name, SOUTH)
            elif d <= {(0, 1), (0, -1)}:
                self.put(x, y, z, name, EAST)
            else:                                                             # (its corner at rotation 0 goes to the west and to the south)
                r = {frozenset(((-1, 0), (0, 1))): 0, frozenset(((0, 1), (1, 0))): 1, frozenset(((1, 0), (0, -1))): 2, frozenset(((0, -1), (-1, 0))): 3}[frozenset(d)]
                self.put(x, y, z, state(name, 'Corner'), r)

    def window(self, x, y, z, rot, name='Furniture_Village_Window', high=1, wide=1):
        for a in range(wide):
            for k in range(high):
                self.put(x + (a if rot % 2 == 0 else 0), y + k, z + (a if rot % 2 else 0), name, rot)

    def panes(self, x, y, z, wide, high, rot=0, round_=False):
        """One large window of glass, wide by high, its frame all round; round_: its corners are round (seen from its front). (x, y, z) its lower left cell, seen from there."""
        dx, dz = [(1, 0), (0, -1), (-1, 0), (0, 1)][rot % 4]
        P = 'Prototype_Window_'
        for a in range(wide):
            for k in range(high):
                l, r, b, t = a == 0, a == wide - 1, k == 0, k == high - 1
                if wide == 1 and high == 1:
                    n = 'Single'
                elif (l or r) and (b or t) and wide > 1 and high > 1:
                    n = 'Corner_%s%s_%s' % ('Rounded_' if round_ else '', 'Bottom' if b else 'Top', 'Left' if l else 'Right')
                elif wide == 1:
                    n = 'Vertical_End_Bottom' if b else 'Long_Vertical_End_Top' if t else 'Long_Vertical'
                elif high == 1:
                    n = 'Long_Horizontal_End_L' if l else 'Long_Horizontal_End_R' if r else 'Long_Horizontal'
                else:
                    n = 'Edge_' + ('Left' if l else 'Right' if r else 'Bottom' if b else 'Top') if l or r or b or t else 'Middle'
                self.put(x + dx * a, y + k, z + dz * a, P + n, rot)


class Isle:
    """A piece of land with nothing under it: its outline, how high its top lies and how deep its rock hangs."""

    def __init__(self, x, z, rx, rz, deep, seed, flat=0.0, wild=0.16):
        self.x, self.z, self.rx, self.rz, self.deep, self.seed, self.flat, self.wild = x, z, rx, rz, deep, seed, flat, wild
        self.hills = []                          # (x, z, reach, height)
        self.level = []                          # (x, z, reach): kept at height 0
        self.tops = {}
        self.base = 0

    def edge(self, x, z):
        """0 in the middle, 1 at the edge, more outside."""
        dx, dz = (x - self.x) / self.rx, (z - self.z) / self.rz
        d, a = math.hypot(dx, dz), math.atan2(dz, dx)
        s = self.seed
        ragged = 1 + self.wild * (0.55 * math.sin(2 * a + s) + 0.4 * math.sin(3 * a + 1.7 * s) + 0.3 * math.sin(5 * a + 0.6 * s))
        return max(0.0, d / ragged + (noise(s + 9, x, z, 5) - 0.5) * 0.14)

    def top(self, x, z):
        h = (rough(self.seed + 20, x, z, 13) - 0.5) * 2.6 * (1 - self.flat)
        for a, b, r, up in self.hills:
            h += up * math.exp(-((x - a) ** 2 + (z - b) ** 2) / (r * r))
        for a, b, r in self.level:
            d = math.hypot(x - a, z - b)
            h *= max(0.0, min(1.0, (d - r) / 3.0))
        return self.base + round(h)

    def build(self, p, turf, soil, rock, dark, hang=()):
        """turf, soil, rock, dark: names (or lists of them) from the top down; hang: what hangs under it."""
        span_x, span_z = int(self.rx * 1.5) + 2, int(self.rz * 1.5) + 2
        s = self.seed
        for x in range(int(self.x) - span_x, int(self.x) + span_x + 1):
            for z in range(int(self.z) - span_z, int(self.z) + span_z + 1):
                e = self.edge(x, z)
                if e >= 1:
                    continue
                t = self.top(x, z)
                if e > 0.93 and cell(s + 3, x, z) < 0.45:
                    t -= 1
                thick = 2.2 + self.deep * (1 - e ** 1.7) * (0.35 + 0.95 * rough(s + 30, x, z, 9))
                tooth = max(0.0, noise(s + 40, x, z, 6) - 0.62) * self.deep * 1.5 * (1 - e)          # long teeth of rock
                low = t - max(2, round(thick + tooth))
                self.tops[(x, z)] = t
                earth = 1 + round(1.6 * noise(s + 50, x, z, 4)) if e < 0.9 else 1
                for y in range(low, t + 1):
                    if y == t:
                        n = turf
                    elif y >= t - earth:
                        n = soil
                    elif y > low + (thick + tooth) * 0.35 or noise(s + 60, x + y * 3, z - y * 2, 4) > 0.62:
                        n = rock
                    else:
                        n = dark
                    p.put(x, y, z, n if isinstance(n, str) else pick(n, noise(s + 70, x * 1.3 + y, z * 1.3 - y, 3.1)))
                if hang and cell(s + 80, x, z) < (0.30 if e > 0.75 else 0.12):
                    n = pick(hang, cell(s + 81, x, z))
                    if n:
                        name, most = n if isinstance(n, tuple) else (n, 1)
                        for k in range(1, 1 + max(1, round(most * cell(s + 82, x, z)))):
                            p.put(x, low - k, z, name)
        return self

    def shore(self):
        """The columns with nothing beside them, and which way is out: (x, z, dx, dz)."""
        for (x, z) in sorted(self.tops):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, z + dz) not in self.tops:
                    yield x, z, dx, dz


class Land(Isle):
    """An island of several ovals grown together, with floors, hills and ramps of its own."""

    def __init__(self, ovals, deep, seed, wild=0.14):
        x0, x1 = min(o[0] - o[2] for o in ovals), max(o[0] + o[2] for o in ovals)
        z0, z1 = min(o[1] - o[3] for o in ovals), max(o[1] + o[3] for o in ovals)
        super().__init__((x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, deep, seed, wild=wild)
        self.ovals = ovals
        self.floors = []                         # (distance outside of it, height, over how many blocks it runs out)
        self.lifts = []                          # what is added: a function of x, z
        self.ramps = {}                          # column: height of a way that climbs
        self.rolls = 1.1

    def edge(self, x, z):
        k, s = 5.0, self.seed
        e = -math.log(sum(math.exp(-k * math.hypot((x + 0.5 - a) / rx, (z + 0.5 - b) / rz)) for a, b, rx, rz in self.ovals)) / k
        return max(0.0, e + (noise(s + 9, x, z, 4.5) - 0.5) * self.wild + (noise(s + 8, x, z, 10) - 0.5) * self.wild)

    def height(self, x, z):
        h = (rough(self.seed + 20, x, z, 12) - 0.5) * 2 * self.rolls
        for f in self.lifts:
            h += f(x, z)
        for d, level, soft in self.floors:
            w = max(0.0, min(1.0, 1 - d(x, z) / soft))
            w = w * w * (3 - 2 * w)
            h = h * (1 - w) + level * w
        return h

    def top(self, x, z):
        return self.base + round(self.ramps[(x, z)] - 0.49 if (x, z) in self.ramps else self.height(x, z))

    def ramp(self, pts, half):
        """A way that climbs: points (x, z, height), as wide as 2 * half + 1. Its columns get their heights by the way's own."""
        line = [(p[0], p[1]) for p in pts]
        run = [0.0]
        for (a, b), (c, d) in zip(line, line[1:]):
            run.append(run[-1] + math.hypot(c - a, d - b))
        for x in range(int(min(p[0] for p in pts) - half) - 2, int(max(p[0] for p in pts) + half) + 3):
            for z in range(int(min(p[1] for p in pts) - half) - 2, int(max(p[1] for p in pts) + half) + 3):
                best = (1e9, 0)
                for i, ((a, b), (c, d)) in enumerate(zip(line, line[1:])):
                    dx, dz = c - a, d - b
                    u = max(0.0, min(1.0, ((x - a) * dx + (z - b) * dz) / ((dx * dx + dz * dz) or 1)))
                    q = math.hypot(x - a - u * dx, z - b - u * dz)
                    if q < best[0]:
                        best = (q, pts[i][2] + (pts[i + 1][2] - pts[i][2]) * u)
                if best[0] <= half:
                    self.ramps[(x, z)] = best[1]


def oval(cx, cz, rx, rz):
    """How far a column lies outside an oval, in blocks (0 inside)."""
    r = min(rx, rz)
    return lambda x, z: max(0.0, (math.hypot((x - cx) / rx, (z - cz) / rz) - 1) * r)


def hump(cx, cz, flat, foot, high, steep=None):
    """A hill: level on top as far as flat, down to nothing at foot; steep(x, z) makes a side nearer than it is."""
    def f(x, z):
        d = math.hypot(x - cx, z - cz) * (steep(x, z) if steep else 1)
        u = max(0.0, min(1.0, 1 - (d - flat) / (foot - flat)))
        return high * u * u * (3 - 2 * u)
    return f


def grow(p, isle, seed, plants, share, where=None, keep=()):
    """Plants on an island's turf. plants: (name, weight); share: of the free columns, thicker in patches."""
    for (x, z), t in sorted(isle.tops.items()):
        if (x, z) in keep or not p.free(x, t + 1, z) or (where and not where(x, z)):
            continue
        if not p.get((x, t, z), ('',))[0].startswith(('Soil_Grass', 'Soil_Snow', 'Soil_Sand', 'Soil_Ash', 'Soil_Dirt', 'Soil_Leaves', 'Soil_Needles', 'Soil_Gravel')):
            continue
        thick = share * (0.25 + 1.6 * noise(seed, x, z, 6) ** 1.6)
        if cell(seed + 1, x, z) < thick:
            n = pick(plants, noise(seed + 2, x, z, 4) * 0.75 + cell(seed + 3, x, z) * 0.25)
            if n:
                p.put(x, t + 1, z, n)


def away(x, z, pts):
    """How far a column lies from a way of points."""
    best = 1e9
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        dx, dz = bx - ax, bz - az
        t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / ((dx * dx + dz * dz) or 1)))
        best = min(best, math.hypot(x - ax - t * dx, z - az - t * dz))
    return best


def bend(pts, n=8):
    """A way of points made round (Catmull-Rom)."""
    out = []
    q = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [tuple(pts[-1])]


def trail(p, isle, pts, half, seed, of, edge=(), keep=None):
    """A trodden way with ragged sides: `of` in the middle, `edge` mixed in where it thins out."""
    pts = bend(pts)
    for (x, z), t in isle.tops.items():
        d = away(x, z, pts) - half - (noise(seed, x, z, 3) - 0.5) * 1.5
        if d < 0:
            p.put(x, t, z, pick(of, cell(seed + 1, x, z)))
        elif edge and d < 1.1 and cell(seed + 2, x, z) < 0.6:
            p.put(x, t, z, pick(edge, cell(seed + 3, x, z)))
        else:
            continue
        if keep is not None:
            keep.add((x, z))


def boulder(p, x, y, z, r, high, seed, of, moss=None, keep=()):
    """A rock lying in the ground, its top at about y + high; it leaves the columns of `keep` alone."""
    for a in range(int(x - r) - 1, int(x + r) + 2):
        for b in range(int(z - r) - 1, int(z + r) + 2):
            d = math.hypot(a - x, b - z) / r + (noise(seed, a, b, 2) - 0.5) * 0.5
            if d >= 1 or (a, b) in keep:
                continue
            top = y + round(high * math.sqrt(1 - d * d) - 0.2)
            for c in range(y - 1, top + 1):
                p.put(a, c, b, pick(of, noise(seed + 1, a + c, b - c, 2.5)))
            if moss and top > y and cell(seed + 2, a, b) < 0.4:
                p.put(a, top + 1, b, moss)


def line(x0, z0, x1, z1):
    """The columns of a straight way between two."""
    n = max(abs(x1 - x0), abs(z1 - z0), 1)
    seen = []
    for i in range(n + 1):
        q = (round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n))
        if q not in seen:
            seen.append(q)
    return seen


def runs(p):
    """Cells as [palette, runs]: a run is x, y, z, how many along x, which of the palette."""
    names, out = {}, []
    last = None
    for (x, y, z) in sorted(p, key=lambda c: (c[1], c[2], c[0])):
        k = names.setdefault(p[(x, y, z)], len(names))
        if last and last[1] == y and last[2] == z and last[0] + last[3] == x and last[4] == k:
            last[3] += 1
        else:
            last = [x, y, z, 1, k]
            out.append(last)
    return [[n, r] if r else n for n, r in names], out
