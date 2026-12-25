"""The base (Dec 25, 2026): eight places round the fire that one raises, each a marked-out plot and three levels, and the stores that show what has been
brought home. One file a place (base_<key>.py); this one says where each lies, who keeps it, and what every one of them must give.

A place is drawn in cells of its own: x to the right, z toward whoever comes to it, y 0 its floor. Whatever level it stands at, the thing one touches (F) stands
in the open before it, at the same spot, with its keeper behind it, so that one finds it again and sees the gold arrow over it from the gate.

What a level gives (Built): its blocks; `touch`, the middle of the thing one touches; `stand`, where one stands for it; `works`, where its keeper works and at
what; `shows`, spots for what was found or won, by key; `goals`, what one must be able to walk to in it; `used`, spots where the others of the band make use of it.
"""
from homekit import EAST, NORTH, SOUTH, WEST, Part, Place, cell, noise, pick, runs, spun, state

LONG, DEEPER, DOWN = 5, 4, 8                    # a trunk or a rope laid along x, along z; a thing upside down
LAMP = 'Deco_Lantern_Ceiling'
WET = 'water'


class Built(Part):
    """One level of a place."""

    def __init__(self, at, turn, level):
        super().__init__(at, turn)
        self.level, self.touch, self.stand, self.works, self.shows, self.goals, self.up = level, None, None, [], {}, {}, 0.0
        self.used = []

    def touches(self, x, y, z, stand=2.1, up=0.0, low=0):
        """The thing one touches: the middle of it, seen from its front; one stands so far before it, so much lower than its floor. up: how much higher than usual the arrow hangs."""
        self.touch, self.stand, self.up = self.spot(x, y, z), self.spot(x, 1 - low, z + stand) + self.look(x, z), up

    def look(self, x, z):
        return [self.spot(x, 0, z)[k] for k in (0, 2)]

    def keeps(self, x, y, z, lx, lz, does):
        """Where its keeper works, what they look at, and at what (a motion by name: look.json knows its clips); the first is what they do most."""
        self.works.append(self.spot(x, y, z) + self.look(lx, lz) + [does])

    def uses(self, does, x, y, z, lx, lz):
        """A spot where somebody of the band who has nothing else to do makes use of the place: eats, reads, hits the dummy, fishes, sleeps."""
        self.used.append([does] + self.spot(x, y, z) + self.look(lx, lz))

    def show(self, key, x, y, z, lx, lz):
        """A spot for something found: its middle, and where its front looks."""
        self.shows[key] = self.spot(x, y, z) + self.look(lx, lz)

    def goal(self, name, x, y, z):
        self.goals[name] = self.spot(x, y, z)

    # ---- what several places have

    def banner(self, x, top, z, colour, high=3, rot=SOUTH):
        """A long cloth that hangs down a wall from a height, its end cut to two points."""
        for k in range(high - 1):
            self.put(x, top - k, z, 'Cloth_Roof_%s_Vertical' % colour, rot)
        self.put(x, top - high + 1, z, 'Cloth_Roof_%s_Flap' % colour, rot)

    def pole(self, x, y, z, high, colours, rot=EAST):
        """A flagpole with a long pennant."""
        self.post(x, y, z, high, 'Wood_Hardwood_Beam')
        for k, c in enumerate(colours):
            self.put(x + 1 + k if rot == EAST else x, y + high - 1, z + 1 + k if rot != EAST else z, 'Cloth_Roof_%s_%s' % (c, 'Flap' if k == len(colours) - 1 else 'Vertical'), SOUTH if rot == EAST else EAST)

    def apron(self, x0, z0, x1, z1, of, share=.8, y=0):
        """Trodden or paved ground before it, ragged at its sides."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = min(x - x0, x1 - x, z1 - z)
                if e > 0 or cell(71, *self.to(x, 0, z)) < share:
                    self.put(x, y, z, pick(of, cell(72, *self.to(x, 0, z))))

    def close(self, y, top, roof):
        """What a hipped roof leaves open at its top (as hip gives it), covered flat."""
        if top[0] <= top[1] and top[2] <= top[3]:
            self.box(top[0], y, top[2], top[1], y, top[3], roof + '_Flat')

    def lamp(self, x, y, z, name=LAMP):
        self.put(x, y, z, name)


def plot(b, x0, z0, x1, z1, heap=(), gate=True):
    """The marked-out plot: stakes with a string between them, a flag at each corner, a heap of timber and some stone, a spade and a barrow's worth of earth. The
    board with the picture of what will stand here is the thing one touches (a model of ours: design/render/base7.py)."""
    corners = ((x0, z0), (x1, z0), (x0, z1), (x1, z1))
    for x, z in corners:
        b.post(x, 1, z, 2, 'Wood_Softwood_Beam')
        b.put(x, 3, z, 'Furniture_Flag_Small_Red', EAST)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            if (x, z) in corners:
                continue
            if edge and (z != z1 or abs(x) > 1 or not gate):
                if (x == (x0 + x1) // 2 and z == z0) or (z == (z0 + z1) // 2 and x in (x0, x1)):
                    b.post(x, 1, z, 1, 'Wood_Softwood_Beam')
                else:
                    b.put(x, 1, z, 'Deco_Rope', LONG if z in (z0, z1) else DEEPER)
            if not edge:                                                      # the turf is off, the ground is levelled
                r = cell(81, *b.to(x, 0, z))
                b.put(x, 0, z, 'Soil_Dirt' if r < .62 else 'Soil_Pathway' if r < .84 else 'Soil_Gravel')
    for k, (x, z) in enumerate(heap):                                         # logs, two rows and one on top
        for a in range(3):
            b.put(x, 1, z - a, 'Wood_Oak_Trunk', LONG)
            b.put(x + 1, 1, z - a, 'Wood_Oak_Trunk', LONG)
            if a < 2:
                b.put(x, 2, z - a, 'Wood_Birch_Trunk', LONG)
                b.put(x + 1, 2, z - a, 'Wood_Birch_Trunk', LONG)


def drawing(b, x, z, low=0):
    """The board with the picture of what will stand here."""
    b.put(x, 1, z, 'Fragment_Rpg_Plan_' + b.key.capitalize())
    b.touches(x + .5, 1.4, z + .5, 1.9, low=low)


# ------------------------------------------------------------------------------------------------ what has been brought home

STORES = {'crystal': (8, 5, -21), 'stone': (9, 5, -21), 'timber': (11, 5, -21)}       # the first cell of each heap: two or three wide, two deep, up to four high
HEAPS = (1, 8, 20, 40)                         # from so many on, each heap is a size larger


def heap(kind, size):
    """What lies beside the builder's board for so much brought home: size 0 (nothing) to 4."""
    p, (x, y, z) = Place(), STORES[kind]
    if kind == 'timber':                                                      # trunks laid side by side, their ends to whoever comes in
        for k, (up, b) in enumerate([(0, 1), (0, 0), (1, 1), (1, 0), (2, 1), (2, 0), (3, 1)][:[0, 2, 4, 6, 7][size]]):
            for a in range(3 if up < 2 else 2):
                p.put(x + a, y + up, z + b, 'Wood_Birch_Trunk' if k in (1, 4, 6) else 'Wood_Oak_Trunk', LONG)
    elif kind == 'stone':                                                     # never higher than two, or it hides the timber
        put = [(0, 0, 1, 'Rock_Stone_Cobble'), (1, 0, 0, 'Rubble_Stone_Medium'), (1, 0, 0, 'Rock_Stone_Brick_Smooth'), (0, 0, 0, 'Rubble_Stone_Medium'), (1, 0, 1, 'Rock_Stone_Brick_Smooth'), (0, 0, 0, 'Rock_Stone_Cobble'),
               (1, 1, 1, 'Rock_Stone_Brick_Smooth'), (0, 1, 1, 'Rubble_Stone_Medium'), (1, 1, 0, 'Rock_Stone_Cobble'), (0, 1, 1, 'Rock_Stone_Brick_Smooth')]
        for a, up, b, n in put[:[0, 2, 5, 8, 10][size]]:
            p.put(x + a, y + up, z + b, n)
    else:                                                                     # and these no higher than one
        put = [(0, 1, 'Small'), (0, 1, 'Medium'), (0, 0, 'Small'), (0, 1, 'Large'), (0, 0, 'Medium'), (0, 0, 'Large'), (-1, 1, 'Medium')]
        for k, (a, b, n) in enumerate(put[:[0, 1, 3, 5, 7][size]]):
            p.put(x + a, y, z + b, 'Rock_Crystal_%s_%s' % ('Blue' if b else 'Cyan', n))
    return p


# ------------------------------------------------------------------------------------------------ the eight, in the order of the builder's board

from base_forge import forge                                                  # noqa: E402  (they take Built from here)
from base_hall import hall                                                    # noqa: E402
from base_kitchen import kitchen                                              # noqa: E402
from base_library import library                                              # noqa: E402
from base_light import light                                                  # noqa: E402
from base_ship import ship                                                    # noqa: E402
from base_still import still                                                  # noqa: E402
from base_yard import yard                                                    # noqa: E402

# key: name, who keeps it, where its front stands (x, y, z of the island), which way it looks, from which stage of the home on, the least level it has, the highest that is
# drawn (tops: above that it stands as it does there), its builder. The keys are home/Base.java's.
PLACES = {
    'yard': dict(name='The training yard', keeper='Nell', at=(10, 0, -12), turn=WEST, since=1, least=1, tops=2, build=yard),
    'forge': dict(name='The forge', keeper='Hester', at=(-17, 0, -8), turn=EAST, since=1, least=0, tops=3, build=forge),
    'library': dict(name='The library', keeper='Quince', at=(13, 1, 8), turn=NORTH, since=1, least=0, tops=3, build=library),
    'kitchen': dict(name='The kitchen', keeper='Cobb', at=(-17, 0, 6), turn=EAST, since=1, least=0, tops=2, build=kitchen),
    'still': dict(name='The stillroom', keeper='Linnet', at=(14, 0, 1), turn=WEST, since=1, least=0, tops=2, build=still),
    'hall': dict(name='The hall', keeper='Otto', at=(-11, 1, 11), turn=NORTH, since=1, least=0, tops=2, build=hall),
    'ship': dict(name='The harbour', keeper='Kit', at=(-28, 0, -4), turn=EAST, since=2, least=0, tops=2, build=ship),
    'light': dict(name='The chart room', keeper='Yarrow', at=(32, 1, 4), turn=WEST, since=3, least=0, tops=2, build=light),
}


def built(key, level):
    """One level of a place, as it stands on the island."""
    q = PLACES[key]
    b = Built(q['at'], q['turn'], level)
    b.key = key
    q['build'](b, level)
    if b.touch is None:
        raise ValueError('%s %d has nothing to touch' % (key, level))
    return b
