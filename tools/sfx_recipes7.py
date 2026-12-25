"""The sounds of the night of Dec 24, 2026, as recipes for tools/sfx_kit.py: how each of the eight great ones falls. tools/sfx_rpg.py plays
them into files; which beat of a scene plays which is moments.json's.

A fall is a few sounds, each begun by the scene at its own moment, so that a click that ends the scene ends what has not begun; and each is
timed inside by its picture. The beats in here were read off the pictures' own blocks (design/render/falls6.py: when each of them comes
down), a frame being a sixtieth of a second and the first half second running at two fifths. Every one stands on D, F, G, A or C where it
has a note, because the won scene's music begins under its last picture.
"""
from sfx_kit import *          # noqa: F401,F403
from sfx_recipes import _bent, _knock, _slab, _soft  # noqa: F401
from sfx_recipes6 import _plate, arcs, bubble, bubbles, by, creak, door, hall, iron, modal, rustle, smooth, splash, steel, suck, sweet, tear, through, whump  # noqa: F401


# ================================================================================================ more ways of making a sound
def earth(k, f=1.0, soft=0.0):
    """What the ground answers when something comes down on it: a dull knock, clods, a little of it thrown up."""
    return mix(k, (hit(min(k, .4), touches(6, .03, .03, .0016), matter(120 * f, 1900 * f, 60, -3.2, (.050, .010))), 0, 0), (unit(band(white(min(k, .2)), 260 * f, 3000)) * ebb(min(k, .2), .010, .04, .28, .001) * rough(min(k, .2), 75, .7), 0, -4 - soft),
               (grains(min(k, .34), lines(min(k, .34), (0, 210), (min(k, .34), 5)), 320, 3800, (1.4, 4.5), 1.8), .006, -8 - soft))


def tolls(d, f, taus=1.0, hard=.0006, bright=0.0):
    """A cast bell, as bells are: the hum an octave under its note, the small third and the fifth over it, the octave that is the loudest at first, and a crowd above; every one a pair a hair apart, so that it beats."""
    y = np.zeros(n_(d))
    for r, lv, ta in ((.5, -6, 1.70), (1.0, 0, 1.40), (1.19, -4, 1.05), (1.5, -10, .60), (2.0, 0, 1.10), (2.52, -12, .34), (2.67, -10, .32), (3.01, -4, .62), (4.08, -7, .34), (5.24, -12, .18), (6.51, -16, .11), (8.1, -21, .06)):
        off = rnd(.5, 1.3)
        y += strike(d, [f * r - off / 2, f * r + off / 2], [lv - 1 + bright * math.log2(max(r, 1)), lv - 10 + bright * math.log2(max(r, 1))], [ta * taus, ta * taus * .9], hard)
    return y


def hoop(d, f=1.0, tau=1.0, hard=.00022):
    """A hoop of beaten brass, plates and rivets: it does not ring clean. The heights of a ring that bends, in its plane and out of it, and of its plates."""
    h = [418, 487, 1183, 1330, 2270, 2540, 3650, 4090, 762, 1490, 2790, 5300]
    lv = [-2, -5, 0, -3, -2, -5, -6, -9, -4, -3, -6, -12]
    ta = [.17, .15, .16, .14, .11, .10, .07, .055, .07, .055, .04, .025]
    return strike(d, [x * f * rnd(.985, 1.015) for x in h], [v - rnd(0, 2.5) for v in lv], [t * tau * rnd(.8, 1.15) for t in ta], hard, .0, .004)


def tusks(k, f=1.0):
    """Old ivory knocks: hard and short, a little hollow."""
    return hit(k, touches(3, .010, .014, .0004), matter(560 * f, 5200 * f, 26, -1.8, (.030, .006), ((980 * f, 6, .2), (2150 * f, 4, .2))))


def stuck(k, f):
    """A blade comes down point first and stands: it goes in, and shivers itself still (ten times a second, as the picture has it)."""
    t = tt(k)
    shake = strike(k, [388 * f, 611 * f, 1040 * f, 1725 * f, 2890 * f, 4420 * f], [-3, 0, -1, -4, -7, -12], [.20, .19, .16, .12, .08, .05], .00012, .006) * (.30 + .70 * np.abs(np.cos(2 * np.pi * 10.5 * t)) ** .7)
    return mix(k, (snap(.02, 1900, 12000, .0022), 0, -4), (earth(min(k, .4), 1.25 * f ** .5, 2), 0, 0), (shake, .004, -2), (thump(.2, 170, 78, .014, .036, .001, 2.2), 0, -5))


def flaps(d, at, wide, f, strength=1.0):
    """Air that something turning cuts again and again: a cut at each of these moments, so wide (s), its height f."""
    t = tt(d)
    e = np.zeros(len(t))
    for a in at:
        e += np.exp(-.5 * ((t - a) / wide) ** 2)
    return air(d, f, .55, np.minimum(e, 1.2) * strength)


# ================================================================================================ the Trork Chieftain: his crown
def falls_body():
    """A body as heavy as a cart comes down on its face: the ground takes it, then the rest of him, then what he wears."""
    d = 1.55
    y = mix(d, (thump(1.3, 128, 25, .06, .24, .0015, 3.3), 0, 2), (earth(.4, .72), 0, 0), (snap(.05, 500, 4600, .007), 0, -8), (unit(band(white(.7), 130, 2300)) * ebb(.7, .022, .12, .35, .0015) * rough(.7, 42, .7), 0, -1), (earth(.4, .95), .135, -5), (thump(.5, 108, 40, .03, .09, .002, 2.8), .135, -4),
            *[(_plate("iron", g), at, lv) for at, g, lv in ((.028, 1.55, -12), (.105, 1.85, -14), (.185, 1.4, -14), (.29, 2.1, -20))], (air(1.1, lines(1.1, (0, 620), (.25, 420), (1.1, 220)), .85, lines(1.1, (0, 0), (.09, 1), (1.1, 0), bend=1.6) * rough(1.1, 16, .5)), .02, -8),
            (grains(1.0, lines(1.0, (0, 30), (.14, 170), (1.0, 4)), 300, 3600, (1.5, 5), 1.9), .05, -10))
    return room(press(y, 3), wet=-13, long=.8, hi=3600)


def falls_crown_off():
    """It is struck from his head, turns over in the air, and comes down on its rim (467 ms after)."""
    d, lands = 1.02, .467
    t = tt(lands + .02)
    free = hoop(lands + .02, 1.06, 2.2, .00008) * (.55 + .45 * np.cos(2 * np.pi * 2.3 * t + .4)) * np.clip((lands + .012 - t) / .012, 0, 1)
    y = mix(d, (snap(.03, 1500, 12000, .0026), 0, -5), (hit(.2, touches(4, .01, .012, .0004), matter(520, 6400, 40, -1.6, (.05, .010))), 0, -3), (tusks(.16, 1.1), .004, -6), (free, 0, -4),
            (flaps(lands, (.10, .25, .39), .036, lines(lands, (0, 700), (.2, 1250), (lands, 1750))), 0, -9),
            (hoop(.5, .93, .8), lands, 0), (tusks(.16, .85), lands + .003, -4), (tusks(.14, 1.2), lands + .045, -11), (earth(.36, 1.1), lands, -1), (thump(.3, 146, 60, .018, .05, .0012, 2.4), lands, -3))
    return room(press(y, 4), wet=-15, long=.45)


def falls_crown():
    """It hops, comes down again (0), and rolls: each plate of its hoop ticks over (to 734 ms). There it goes round itself like a coin, lower and faster, and lies (1.467 s); a glint."""
    d = 1.92
    rolls, spins, lies = .734, .733, 1.467
    y = np.zeros(n_(d))
    # the way it rolls: fast out of the dust, slower toward them; a plate every eighth of its way round, and it goes round about once and a quarter
    u = np.linspace(0, 1, 400)
    way = u * (1.45 - .45 * u)
    for k in range(1, 11):
        at = float(np.interp(k / 10.6, way, u)) * rolls
        g = rnd(.94, 1.06)
        put(y, peak(mix(.16, (hoop(.15, 1.05 * g, .34), 0, 0), (hit(.08, touches(2, .003, .005, .0006), matter(300 * g, 3200 * g, 24, -2.4, (.024, .006))), 0, -3))), at, db(-9 - rnd(0, 3)))
    e = lines(d, (0, .5), (.05, 1), (rolls, .55), (rolls + .1, .25), (lies - .02, .12), (lies, 0), (d, 0))
    y = mix(d, (y, 0, 0), (unit(band(white(d), 170, 1300)) * e * rough(d, 34, .7), 0, -6), (rustle(d, .5 * e, 1600, 7200, 260), 0, -13))
    # round itself: the point it stands on runs round the hoop, 620 degrees in all, by the picture's own law; sixteen edges and tusks to a round
    turn = lambda g: 620 * g ** 1.7
    z = np.zeros(n_(d))
    k = 1
    while 22.5 * k <= 620:
        g = (22.5 * k / 620) ** (1 / 1.7)
        rise = 2 ** (5.0 * g ** 1.5 / 12)
        heavy = 1.0 if k % 2 else .62
        put(z, peak(hoop(.13, .96 * rise * rnd(.97, 1.03), .30 + .10 * g) + (.5 * tusks(.13, 1.05 * rise) if k % 4 == 0 else 0)), rolls + spins * g, heavy * db(-2 - 9 * g ** 1.3 + rnd(-1.2, .8)))
        k += 1
    t = tt(d)
    g = np.clip((t - rolls) / spins, 0, 1)
    ph = np.radians(turn(g))
    whirl = sum(np.sin(by(h * 2 ** (5.0 * g ** 1.5 / 12), d)) * a for h, a in ((409, 1.0), (1171, .55), (1319, .35), (2255, .2)))
    whirl = whirl * (.25 + .75 * np.abs(np.sin(2 * ph))) * np.where((t > rolls) & (t < lies), .25 + .75 * g ** 1.4, 0) * np.clip((lies - t) / .006, 0, 1)
    y = mix(d, (y, 0, 0), (z, 0, 1), (whirl, 0, -7), (hoop(.42, 1.0, .9), 0, 0), (earth(.3, 1.2), 0, -3), (tusks(.15, .95), .002, -6),
            (hoop(.40, 1.22, .55), lies, 1), (tusks(.15, 1.05), lies + .004, -5), (earth(.26, 1.35), lies, -3), (hoop(.3, 1.31, .4), lies + .036, -8), (thump(.2, 158, 84, .012, .034, .0012, 2.2), lies, -5),
            (glass(note("A6"), .34, .075, -40), lies + .075, -15), (glass(note("D7"), .30, .06, -40), lies + .11, -17))
    return room(press(y, 4), wet=-15, long=.45)


# ================================================================================================ the Aberrant Brute: his belly
def falls_swells():
    """His belly swells, and again, and again, each time tighter (83 to 458 ms, 583 to 733, 817 to 967); light stands in its seams from the second on; a breath, and it goes (1.067 s)."""
    d = 1.062
    t = tt(d)
    y = np.zeros(n_(d))
    for at, k, g, lv in ((.07, .42, 1.0, -5), (.575, .21, 1.24, -2), (.808, .22, 1.52, 0)):
        u = np.clip(tt(k) / k, 0, 1)
        e = np.sin(np.pi * np.clip(u, 0, 1)) ** .5 * (.35 + .65 * u)
        y = mix(d, (y, 0, 0), (mix(k, (creak(k, 46 * g + 170 * g * u ** 1.2, (265 * g, 610 * g, 1130 * g, 1980 * g), (-1, 0, -3, -7), (.014, .011, .008, .005), .30) * e, 0, 0), (whistle(k, (330 + 300 * u) * g ** 1.6, .02, 26, .35, e ** 1.6), 0, -4), (air(k, (150 + 120 * u) * g, .6, e), 0, -3)), at, lv),
                (whump(.3, 104 * g ** .4, 46, .028, .06), at + .01, lv - 3), (bubble(150 / g, .4), at + k * .7, lv - 3), (bubble(210 / g, .4), at + k * .9, lv - 5))
    u = np.clip((t - .62) / .43, 0, 1)
    seams = u ** 1.6 * np.where(t < 1.036, 1, np.clip((1.046 - t) / .01, 0, 1))
    y = mix(d, (y, 0, 0), (bubbles(d, 10 + 40 * t, 110, 620, .22) * np.clip(1.5 * t, .2, 1), 0, -5), (whistle(d, note("D5") * 2 ** (u * 7 / 12), .006, 15, .15, seams * (.7 + .3 * np.sin(2 * np.pi * 16 * t))), 0, -5), (air(d, 3200 + 3400 * u, .5, seams), 0, -5))
    return room(warm(y, 1.5), wet=-15, long=.35)


def falls_bursts():
    """It bursts: the hide rips, all of him that was held in goes at once, blades and bones whirl up out of it, and drops as large as fists come down (430 to 570 ms)."""
    d = 1.45
    y = mix(d, (unit(band(white(.12), 700, 9500)) * ebb(.12, .009, .035, .35, .0003) * rough(.12, 250, .8), 0, -1), (snap(.05, 900, 11000, .005, .0002), 0, -3), (thump(1.2, 156, 27, .055, .22, .0012, 3.4), 0, 3), (splash(1), 0, 1), (air(.9, lines(.9, (0, 2400), (.06, 1000), (.9, 210)), .95, ebb(.9, .05, .16, .42, .0015) * rough(.9, 48, .5), grain=512), 0, -1),
            (bubbles(d, lines(d, (0, 220), (.12, 130), (.5, 50), (d, 4)), 120, 1500, .18), .01, -2),
            *[(flaps(.62, [.06 + g * i for i in range(n)], .030 + .006 * n, lines(.62, (0, 900 * f), (.24, 1900 * f), (.62, 1000 * f))), .03 + .02 * j, -9 - j) for j, (g, n, f) in enumerate(((.105, 5, 1.0), (.15, 4, 1.25), (.17, 3, .85)))])
    for at in (.433, .45, .466, .516, .533, .55, .566):
        f = rnd(.75, 1.3)
        y = mix(d, (y, 0, 0), (mix(.2, (bubble(330 * f, .35), .006, 0), (snap(.03, 500, 4200, .005), 0, -2), (hit(.1, touches(2, .006, .01, .002), matter(150 * f, 1300 * f, 20, -3, (.03, .010))), 0, -2)), at + rnd(-.008, .008), -12 + rnd(-3, 1)))
    return room(press(y, 3), wet=-12, long=.7)


def falls_blades():
    """What he swallowed comes down round him: four blades that stand and shiver (33, 116, 200 and 283 ms), two bones, a boot, and a helmet that rocks itself still."""
    d = 1.12
    f = [.86, 1.12, .97, 1.27]
    y = mix(d, *[(stuck(.62, g), at, lv) for at, g, lv in ((.033, f[0], 0), (.116, f[1], -1), (.200, f[2], -1), (.283, f[3], 0))], *[(hit(.14, touches(2, .004, .006, .0004), matter(700 * g, 5600 * g, 20, -1.7, (.028, .006), ((1500 * g, 5, .2),))), at, -9) for at, g in ((.133, 1.0), (.15, 1.25))],
            (earth(.3, .9, 3), .183, -9), *[(strike(.3, [522 * g, 1180 * g, 2065 * g, 3240 * g], [0, -2, -5, -9], [.075, .06, .045, .03], .0004, .008), at, lv) for at, g, lv in ((.216, 1, -8), (.33, 1.03, -14), (.415, 1.02, -17), (.475, 1.05, -20), (.52, 1.04, -23))])
    return room(press(y, 4), wet=-15, long=.45)


def falls_scurry():
    """Five small things of the void tumble out (17 to 150 ms), look back once at what is left of him, and run for their lives, hop after hop, and are gone."""
    d = 1.62
    y = np.zeros(n_(d))
    for i in range(5):
        lands = .017 + .033 * i
        f = (1.0, 1.22, .88, 1.35, 1.1)[i]
        put(y, peak(mix(.16, (bubble(420 * f, .3), 0, 0), (hit(.1, touches(2, .005, .008, .0009), matter(340 * f, 3400 * f, 22, -2.4, (.022, .006))), 0, -1))), lands, db(-6))
        k = .085
        asks = _bent(lines(k, (0, 760 * f), (.05, 1180 * f), (k, 1420 * f)), 1.07, 1.3, k) * hump(k, .05, 1.0, .8)                 # it looks back
        put(y, peak(asks), lands + .10 + .03 * i, db(-9 - i % 2))
        for h in range(1, 8):
            at = lands + .2 * h + rnd(-.012, .012)
            far = db(-2.4 * h)
            for q, a in ((0, 1.0), (.034, .7)):                                     # two feet to a hop
                put(y, peak(hit(.07, touches(2, .003, .004, .0005), matter(620 * f, 5200 * f, 18, -2.0, (.013, .004)))), at + q, far * a * db(-7))
            if (h + i) % 3 == 0:
                k = rnd(.05, .075)
                squeak = _bent(lines(k, (0, 1500 * f), (.02, 1900 * f), (k, 1050 * f)), 1.07, 1.1, k) * hump(k, .02, .8, 1.0)
                put(y, peak(squeak), at + .05, far * db(-8))
    y = mix(d, (high(y, 420, 2), 0, 0), (rustle(d, lines(d, (0, .1), (.25, .6), (d, 0)), 1500, 7000, 190), 0, -12))
    return room(y, wet=-14, long=.5, hi=4200)


# ================================================================================================ Hedera: her own flower
def falls_shuts():
    """The roots she came out of come up round her, arch over, faster and faster, and her cry is shut in with her: they close at 1.033 s, a hollow knock of six great limbs, and petals start out at the tip."""
    d, shut = 1.75, 1.033
    t = tt(d)
    u = np.clip(t / shut, 0, 1)
    e = (.18 + .82 * u ** 1.5) * np.where(t < shut, 1, np.exp(-np.maximum(t - shut, 0) / .03))
    k = 1.20
    q = tt(k)
    f = lines(k, (0, 1180), (.10, 1690), (.55, 1610), (.92, 1480), (k, 1240)) * (1 + .028 * np.sin(2 * np.pi * 27 * q) + .018 * wander(k, 70))
    ph = by(f, k)
    cry = (np.sin(ph) + .7 * np.sin(1.06 * ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.03 * ph)) * lines(k, (0, .1), (.05, 1), (.7, .85), (.93, .8), (k, 0)) * (.62 + .38 * np.sin(2 * np.pi * 71 * q))
    breath = band(white(k), 1500, 7000) * lines(k, (0, .1), (.05, 1), (.93, .7), (k, 0))
    cry = cry + .35 * unit(breath) * np.sqrt(np.mean(cry ** 2))
    shutin = smooth((q - .42) / .50)
    cry = cry * (1 - shutin) + 2.0 * low(cry, 620, 2) * shutin * np.where(q < .935, 1, .35)
    y = mix(d, (cry, .10, 12), (creak(d, lines(d, (0, 30), (.7, 86), (1.02, 190), (d, 30)), (250, 560, 1080, 2000), (0, -2, -5, -10), (.018, .012, .008, .005), .5) * e, 0, 9), (unit(band(white(d), 140, 1250)) * lines(d, (0, .7), (.25, 1), (.6, .4), (1.03, .5), (1.1, 0), (d, 0)) * rough(d, 26, .85), 0, 4),
            (rustle(d, e * (.6 + .4 * np.sin(by(4 + 7 * u, d))), 1300, 8200, 560), 0, 7), (air(d, lines(d, (0, 260), (shut, 1250), (d, 600)), .7, np.where(t < shut, u ** 3.2, 0)), 0, 8))
    knock = np.zeros(n_(.62))
    for i in range(6):                                                              # six limbs, one on another, within a twentieth of a second
        g = (.80, 1.0, .9, 1.12, .74, 1.05)[i]
        put(knock, peak(mix(.5, (hit(.45, touches(4, .012, .02, .0012), matter(118 * g, 2300 * g, 60, -2.8, (.085, .010), ((172 * g, 6, .2), (402 * g, 5, .2)))), 0, 0), (snap(.03, 700, 5200, .0036), 0, -4), (hit(.2, touches(3, .008, .012, .0005), matter(480 * g, 4200 * g, 30, -2.0, (.040, .008), ((760 * g, 5, .2),))), 0, -2))), .009 * i, db(-(i % 3)))
    y = mix(d, (y, 0, -8), (knock, shut, 0), (thump(.8, 134, 40, .035, .11, .0015, 3.0), shut, -3), (modal(.5, (143, 226, 371, 588), (-4, -1, 0, -4), (.10, .10, .09, .06)), shut + .004, -4), (rustle(.55, lines(.55, (0, 1), (.55, 0), bend=1.5), 1500, 8800, 520), shut + .01, -9),
            *[(air(.07, lines(.07, (0, 900), (.07, 2400)), .5, hump(.07, .035)), shut + .03 + .023 * i, -19) for i in range(6)])
    return room(press(y, 3), wet=-13, long=.6)


def falls_withers():
    """The life goes out of it from the tips down, in three rows (0, 217 and 434 ms): each dries, cracks and hangs; then all of it sags, and groans lower and lower."""
    d = 1.40
    y = np.zeros(n_(d))
    for at, g, lv in ((.0, 1.30, 0), (.217, 1.0, 0), (.434, .76, 0)):
        for i in range(6):
            f = g * rnd(.86, 1.16)
            put(y, peak(mix(.2, (hit(.18, touches(6, .035, .03, .0003), matter(430 * f, 6200 * f, 34, -1.8, (.022, .005), ((900 * f, 5, .25), (1900 * f, 4, .25)))), 0, 0), (snap(.02, 1700, 9500, .0016), 0, -4))), at + (i * 5 % 7) * .0167, db(lv - rnd(0, 6)))
        y = mix(d, (y, 0, 0), (grains(.34, lines(.34, (0, 60), (.05, 460), (.34, 20)), 1500 * g, 8200 * g, (1.2, 3.6), 1.7), at, -2), (creak(.30, lines(.30, (0, 150), (.30, 46)), (520 * g, 1180 * g, 2150 * g), (0, -2, -6), (.009, .006, .004), .5) * lines(.30, (0, .4), (.05, 1), (.30, 0)), at + .01, -4))
    u = np.clip((tt(d) - .45) / .85, 0, 1)
    sag = np.sin(np.pi * u) ** .8
    y = mix(d, (y, 0, 0), (creak(d, 62 * (1 - .78 * u) + 6, (236, 530, 1010, 1850), (0, -2, -6, -11), (.020, .014, .009, .005), .45) * sag, 0, 0), (_bent(note("A3") * 2 ** (-7 * u / 12), 1.5, .8, d) * sag, 0, -11), (rustle(d, lines(d, (0, .4), (.5, .7), (d, .15)), 1700, 8000, 330), 0, -6), (air(d, lines(d, (0, 1200), (d, 420)), .7, lines(d, (0, .5), (.4, 1), (d, .2))), 0, -13))
    return room(y, wet=-14, long=.5)


def falls_dust():
    """It cannot stand any longer: it goes at the foot, runs down like sand and husks (to 350 ms), and the dust of it rolls away."""
    d = 1.25
    e = lines(d, (0, .15), (.10, .8), (.24, 1), (.42, .55), (d, 0), bend=1.3)
    y = mix(d, (grains(d, 620 * e, 420, 6400, (1.2, 3.8), 1.7), 0, 0), (unit(band(white(d), 380, 5200)) * e * rough(d, 38, .6), 0, -3), (whump(.45, 98, 42, .035, .08, -8), .13, -1), (whump(.4, 88, 40, .035, .07, -8), .27, -4), *[(hit(.12, touches(3, .012, .014, .0004), matter(520 * g, 5200 * g, 22, -2.0, (.020, .005))), at, lv) for at, g, lv in ((.05, 1.1, -8), (.14, .8, -7), (.19, 1.3, -10), (.31, .95, -9), (.43, 1.2, -13))],
            (air(d, lines(d, (0, 900), (.4, 620), (d, 260)), .9, lines(d, (0, 0), (.25, 1), (d, 0), bend=1.4) * (.7 + .3 * wander(d, 9))), 0, -4))
    return room(y, wet=-14, long=.55)


def falls_rose():
    """And where she stood, one small rose comes up (a third of a second), and is still: three notes, let in as softly as they can be."""
    d = 1.75
    y = mix(d, (rustle(.34, lines(.34, (0, .2), (.12, 1), (.34, 0)), 2200, 8600, 330), 0, -11), (_soft(note("D5"), 1.2, .36, .03), .02, -5), (_soft(note("F5"), 1.2, .38, .03), .15, -2), (_soft(note("A5"), 1.35, .46, .03), .30, 0), (glass(note("A6"), .9, .20, -40), .31, -15), (glass(note("D7"), .7, .14, -40), .40, -19),
            ((voice(note("D4"), 1.55, .45, .9) + voice(note("A4"), 1.55, .45, .9)), .08, -8), (air(1.4, lines(1.4, (0, 2600), (.4, 5200), (1.4, 4200)), .45, lines(1.4, (0, 0), (.35, 1), (1.4, 0), bend=1.5)), .05, -15))
    return hall(room(y, wet=-15, long=.5), long=1.1, wet=-13)


# ================================================================================================ the Firesteel Golem: the fire that made it
def falls_trembles():
    """The plates tremble on it, harder each time (250, 600 and 800 ms), steam blows out between them, and what is behind them wants out: a boiler, a breath before it goes (967 ms)."""
    d = .965
    t = tt(d)
    u = t / d
    y = np.zeros(n_(d))
    for at, g, lv in ((.250, .5, -8), (.600, .9, -3), (.800, 1.0, 0)):
        for c in range(5):                                                          # they knock twenty times a second, and less and less
            for i in range(3):
                f = rnd(1.15, 2.3)
                put(y, peak(strike(.2, [x * f for x in (341, 527, 816, 1240, 1870, 2790)], [0, 0, -2, -3, -6, -9], [.045, .05, .045, .035, .025, .015], .0004, .01)), at + .048 * c + rnd(0, .02), g * db(lv - 3.5 * c - rnd(0, 6)))
    jets = np.zeros(len(t))
    for at, g in ((.250, .22), (.533, .36), (.667, .55), (.767, .78), (.867, 1.0)):
        jets += g * np.where(t < at, 0, np.exp(-np.maximum(t - at, 0) / .085)) * np.clip((t - at) / .008, 0, 1)
    end = np.clip((d - t) / .012, 0, 1)
    y = mix(d, (y, 0, 3), (air(d, 3600 + 2600 * u, .55, jets * end), 0, -3), (air(d, 900 + 500 * u, .6, jets * end), 0, -9), (whistle(d, 300 * 2 ** (2.0 * u ** 1.6), .012, 22, .3, u ** 2.0 * end), 0, -3), (whistle(d, 451 * 2 ** (2.0 * u ** 1.6), .012, 22, .3, u ** 2.4 * end), 0, -6), (air(d, 62 + 46 * u, .45, (.04 + .96 * u ** 1.8) * end), 0, -4),
            (air(d, 420 + 700 * u, .7, u ** 1.7 * end * (.7 + .3 * wander(d, 15))), 0, -5), *[(whump(.3, 92, 46, .025, .05), at, lv) for at, lv in ((.25, -10), (.6, -6), (.8, -4))])
    return room(warm(y, 1.5), wet=-15, long=.35)


def falls_plates():
    """They burst off it, one ring of iron after another, and whirl away; coals patter down (500 to 700 ms), plate after plate comes down in the grass (566 to 750), and what was inside them falls in on itself."""
    d = 1.75
    y = mix(d, (snap(.05, 900, 12000, .0048, .0002), 0, -2), (iron(1), 0, 3), (iron(1), .018, 0), (iron(1), .05, -4), (thump(1.3, 152, 25, .055, .25, .0012, 3.4), 0, 2), (air(.9, lines(.9, (0, 2300), (.06, 1000), (.9, 200)), .95, ebb(.9, .045, .15, .42, .0015) * rough(.9, 50, .5), grain=512), 0, -1),
            (unit(band(white(.5), 420, 7000)) * ebb(.5, .014, .07, .3) * rough(.5, 95, .7), 0, -3), (air(.8, lines(.8, (0, 700), (.15, 1200), (.8, 380)), .8, lines(.8, (0, 0), (.05, 1), (.8, 0), bend=1.4) * (.65 + .35 * wander(.8, 16))), 0, -6),
            *[(flaps(.60, [.05 + g * i for i in range(n)], .020, lines(.60, (0, 1300 * f), (.25, 2300 * f), (.60, 1300 * f))), .03, -12) for g, n, f in ((.075, 7, 1.0), (.095, 6, .8), (.06, 9, 1.3))],
            (grains(.55, lines(.55, (0, 0), (.25, 60), (.45, 260), (.55, 20)), 900, 6800, (2, 7), 2.0), .22, -11))
    for at, g, lv in ((.566, 1.25, -11), (.583, 1.6, -13), (.633, .95, -9), (.650, 1.8, -14), (.666, 1.15, -11), (.699, 1.45, -12), (.742, 1.05, -9), (.752, 1.7, -13), (.768, .85, -9), (.86, 2.0, -18), (.93, 1.5, -20)):
        y = mix(d, (y, 0, 0), (_plate("iron", g), at + rnd(-.004, .004), lv))
    y = mix(d, (y, 0, 0), (_slab(.62, .2), .70, -11), (thump(.7, 116, 34, .04, .13, .002, 3.0), .71, -11), (earth(.4, .8), .72, -10), (air(.8, lines(.8, (0, 520), (.8, 220)), .85, lines(.8, (0, 0), (.12, 1), (.8, 0), bend=1.5)), .72, -10))
    return room(press(y, 3), wet=-12, long=.8)


def falls_heart():
    """Its heart, a stone in a cage of iron, falls out of its chest (0), hops (200 and 333 ms) and rolls. It beats (550 and 700 ms); it beats again, slower (917 and 1183); and goes out: a hiss, cracks in the cold stone, a thread of smoke."""
    d = 2.45
    t = tt(d)
    y = mix(d, *[(mix(.42, (_slab(g, .08), 0, 0), (_plate("iron", 1.7 * g), 0, -4), (_plate("iron", 2.15 * g), .012, -8)), at, lv) for at, g, lv in ((.0, 1.0, -2), (.200, 1.12, -6), (.333, 1.25, -10))],
            (unit(band(white(.62), 150, 1100)) * lines(.62, (0, 0), (.36, .3), (.42, 1), (.62, 0)) * rough(.62, 24, .8), .0, -13), *[(strike(.14, [980 * g, 1710 * g, 2900 * g], [0, -3, -7], [.035, .025, .015], .0004), at, -17) for at, g in ((.40, 1), (.47, 1.1), (.545, .95))])

    def beat(f, k, tau):
        """One beat of something as large as a barrel: the push, and the skin that lets it through."""
        x = strike(k, [f, 2 * f, 3.02 * f, 4.1 * f, 5.3 * f], [0, -3, -6, -11, -16], [tau, tau * .8, tau * .6, tau * .42, tau * .3], .004, 0, .30) * np.clip(tt(k) / .006, 0, 1)
        return mix(k, (np.tanh(2.2 * peak(x)) * fall(k, tau * 1.1, .002), 0, 0), (air(min(k, .22), lines(min(k, .22), (0, 620), (min(k, .22), 180)), .8, hump(min(k, .22), .022, 1.0, 1.6)), 0, -7))
    for at, f, lv in ((.550, 62, 0), (.700, 74, -4), (.917, 58, -3), (1.183, 66, -9)):
        y = mix(d, (y, 0, 0), (beat(f, .55, .13 if at < .8 else .15), at, lv + 2))
    glow = np.zeros(len(t))
    for at, g, w in ((.55, .8, .10), (.70, .7, .13), (.917, .62, .14), (1.183, .34, .13)):
        glow += g * np.where(t < at, np.exp(-.5 * ((t - at) / .035) ** 2), np.exp(-(t - at) / w))
    glow = np.minimum(glow + .22 * np.clip(1 - t / 1.25, 0, 1), 1.1) * np.clip((1.30 - t) / .05, 0, 1)
    y = mix(d, (y, 0, 0), (sum(np.sin(by(note(nm) * (1 - .02 * np.clip(t / 1.3, 0, 1)), d)) * g for nm, g in (("D3", 1), ("A3", .8), ("D4", .6), ("F4", .45), ("A4", .3))) * glow, 0, -7), (air(d, 1500, .8, glow * (.55 + .45 * np.abs(wander(d, 17)))), 0, -13),
            (air(.75, lines(.75, (0, 6200), (.2, 4200), (.75, 2600)), .5, lines(.75, (0, 0), (.02, 1), (.16, .45), (.75, 0), bend=1.4) * (.75 + .25 * wander(.75, 40))), 1.283, -5), *[(hit(.16, touches(3, .008, .012, .0003), matter(760 * g, 6400 * g, 26, -1.7, (.022, .006))), at, lv) for at, g, lv in ((1.30, 1.0, -9), (1.385, 1.3, -11), (1.52, .85, -12), (1.71, 1.45, -16))],
            (air(1.0, lines(1.0, (0, 1500), (1.0, 900)), .6, lines(1.0, (0, 0), (.2, 1), (1.0, 0), bend=1.5) * (.6 + .4 * wander(1.0, 5))), 1.40, -15))
    return room(y, wet=-14, long=.6)


# ================================================================================================ the Feastmaster: his table, his bell
def falls_leg():
    """The leg he was eating rolls out of his hand: it flops down (0, and 200 ms), and rolls on over its bone, slower and slower."""
    d = 1.15
    y = np.zeros(n_(d))
    for at, lv, g in ((.0, 0, 1.0), (.200, -5, 1.1)):
        put(y, peak(mix(.3, (hit(.26, touches(4, .02, .02, .0030), matter(120 * g, 1200 * g, 40, -3.4, (.05, .012))), 0, 0), (thump(.2, 150 * g, 78, .018, .045, .003, 2.8), 0, -6), (snap(.05, 420, 3000, .009), 0, -3), (hit(.1, touches(2, .004, .006, .0006), matter(560 * g, 3600 * g, 16, -2, (.026, .007))), .012, -2))), at, db(lv))
    for i, at in enumerate((.33, .47, .64, .86)):
        put(y, peak(mix(.16, (hit(.12, touches(2, .005, .008, .0008), matter(480, 3200, 18, -2.2, (.028, .007), ((760, 6, .2),))), 0, 0), (hit(.14, touches(3, .01, .012, .0028), matter(140, 1100, 26, -3.2, (.04, .011))), 0, -2))), at, db(-9 - 2.5 * i))
    e = lines(d, (0, 0), (.20, .2), (.26, 1), (d, 0), bend=1.5)
    y = mix(d, (y, 0, 0), (unit(band(white(d), 170, 1300)) * e * rough(d, 22, .8), 0, -9), (rustle(d, .7 * e, 1500, 6500, 260), 0, -11))
    return room(y, wet=-16)


def falls_table():
    """He goes down on his own table: it breaks in the middle under him, and the whole feast flies. It comes down on him: splinters (516 to 716 ms), the roast, pies, a loaf, two dishes that spin (900), cups, fruit."""
    d = 2.05

    def dish(f, k=.62):
        """A plate of brass that falls on its edge and spins itself down."""
        z = np.zeros(n_(k))
        at, gap = 0.0, .085
        while at < k - .10:
            put(z, peak(strike(.2, [1240 * f, 2020 * f, 3130 * f, 4550 * f, 6400 * f], [0, -1, -3, -6, -11], [.07, .06, .045, .03, .02], .0002, .012)), at, db(-11 * at / k - rnd(0, 2)))
            at += gap
            gap *= .84
            gap = max(gap, .016)
        return z

    def cup(f):
        return strike(.24, [1720 * f, 2790 * f, 4310 * f, 6200 * f], [0, -2, -5, -10], [.06, .045, .03, .02], .0002, .015)

    def soft(f, wet=0.0):
        return mix(.26, (hit(.24, touches(4, .02, .02, .0026), matter(120 * f, 1300 * f, 34, -3.2, (.045, .011))), 0, 0), (thump(.18, 140 * f, 68, .016, .04, .002, 2.2), 0, -3), *([(snap(.05, 500, 3600, .007), 0, -4), (bubble(300 * f, .3), .01, -4)] if wet else []))
    y = mix(d, (door(1), 0, 2), (door(1), .024, -3), (thump(1.3, 140, 25, .06, .26, .0015, 3.4), 0, 3), (hit(.6, touches(12, .08, .07, .0009), matter(180, 4200, 90, -2.5, (.06, .009), ((420, 5, .3), (1050, 4, .3)))), 0, 0), (snap(.05, 800, 9000, .005), 0, -4), (unit(band(white(.7), 130, 2600)) * ebb(.7, .02, .10, .35, .0015) * rough(.7, 44, .7), 0, -2),
            *[(cup(g), at, lv) for at, g, lv in ((.012, .9, -8), (.035, 1.2, -9), (.07, .75, -10), (.11, 1.4, -13))], (air(.5, lines(.5, (0, 500), (.2, 1100), (.5, 700)), .8, hump(.5, .14, 1.0, 1.2)), .04, -9))
    for at, g in ((.516, 1.2), (.55, .9), (.566, 1.4), (.583, 1.05), (.633, 1.3), (.65, .85), (.683, 1.15), (.716, 1.0)):       # splinters
        y = mix(d, (y, 0, 0), (hit(.14, touches(2, .006, .010, .0005), matter(380 * g, 4200 * g, 24, -2.4, (.034, .007), ((620 * g, 5, .2),))), at, -13 + rnd(-3, 1)))
    y = mix(d, (y, 0, 0), (soft(.72, 1), .650, -10), (soft(1.0, 1), .700, -14), (soft(1.15), .766, -16), (hit(.14, touches(2, .004, .006, .0004), matter(620, 4600, 18, -1.8, (.030, .007))), .783, -15), (soft(1.05, 1), .800, -14), (soft(1.6), .816, -19),
            (dish(1.0), .900, -12), (dish(.84, .70), .908, -13), *[(cup(g), at, lv) for at, g, lv in ((.950, 1.0, -14), (.983, 1.25, -15), (1.04, 1.02, -21), (1.133, .88, -16), (1.21, .9, -22))], *[(soft(1.8), at, -16) for at in (1.016, 1.083, 1.166)],
            (grains(1.1, lines(1.1, (0, 60), (.35, 190), (.8, 70), (1.1, 4)), 420, 4600, (1.6, 5), 1.9), .30, -13))
    return room(press(y, 3), wet=-12, long=.7)


def falls_bell():
    """The last thing on the table was his bell, and it is a great one. It falls out of the sky, strikes the ground on its rim (0), jumps, strikes again (267 and 417 ms), rolls with its tongue knocking in it (to 700), lies still, and rings out."""
    d, f = 3.35, note("D4")
    t = tt(d)

    def held(x, at, to, down):
        """Free in the air until to, then the ground takes hold of it."""
        q = tt(len(x) / SR)
        return x * np.where(q < to - at, 1, down + (1 - down) * np.exp(-np.maximum(q - (to - at), 0) / .006))
    one = held(tolls(d, f, 1.0, .0011, -.5), 0, .267, .42)
    two = held(tolls(d - .267, f, 1.0, .0010), .267, .417, .55)
    last = tolls(d - .417, f, .95, .0009)
    y = mix(d, (one, 0, 0), (two, .267, -3), (last, .417, -3), (tolls(1.0, f * 1.003, .5, .00016, 1.5), .016, -7), (tolls(.8, f * .998, .4, .00016, 1.5), .285, -11), (iron(1), 0, -8),
            (earth(.4, .78), 0, -1), (thump(.7, 142, 40, .03, .11, .0012, 3.0), 0, 0), (earth(.36, .95), .267, -6), (thump(.4, 128, 52, .022, .07, .0015, 2.4), .267, -6), (earth(.3, 1.1), .417, -10), (snap(.04, 900, 7000, .004), 0, -9),
            *[(mix(.5, (tolls(.5, f * g, .22, .00014, 2.0), 0, 0), (strike(.12, [1650, 2710, 4020], [0, -3, -7], [.03, .02, .012], .0002), 0, -3)), at, lv) for at, g, lv in ((.475, 1.002, -13), (.535, .999, -15), (.60, 1.003, -17), (.70, 1.0, -17))],
            (unit(band(white(.34), 180, 1500)) * hump(.34, .12) * rough(.34, 30, .7), .42, -17))
    return hall(room(y * np.clip((d - t) / .8, 0, 1) ** .7, wet=-17, long=.5), long=1.3, wet=-15)


# ================================================================================================ the Voidtaken Bear: the Void lets go of it
def falls_hide():
    """The air tears open behind it (from 83 ms), and the black hide comes off in strips, one after another and faster (417 ms to 1.37 s), each drawn in with a rush; the gap draws in the last of it, narrows, and is about to shut (2.03 s)."""
    d = 2.03
    t = tt(d)
    pull = lines(d, (0, 0), (.08, .12), (.45, .35), (1.3, .6), (1.85, 1), (2.0, .9), (d, 0)) ** 1.4
    y = mix(d, (unit(band(white(.16), 800, 8500)) * ebb(.16, .014, .05, .4, .002) * rough(.16, 210, .8), .05, -7), (thump(.6, 124, 38, .05, .11, .002, 2.8), .06, -9), (air(d, lines(d, (0, 480), (.5, 900), (1.6, 1700), (d, 2600)), .75, pull * (.75 + .25 * wander(d, 13))), 0, 0),
            ((np.sin(by(lines(d, (0, 55), (d, 73.4)), d)) + .6 * np.sin(by(lines(d, (0, 166), (d, 220)), d)) + .4 * np.sin(by(lines(d, (0, 279), (d, 371)), d))) * pull, 0, -7), (arcs(d, lines(d, (0, 14), (1.4, 8), (d, 2)), 1500, 8500), 0, -13))
    strips = np.zeros(n_(d))
    for i, at in enumerate((.417, .517, .583, .633, .700, .767, .817, .883, .933, 1.0, 1.067, 1.117, 1.183, 1.233, 1.30, 1.367)):
        f = (.82, 1.0, .74, 1.16)[i % 4] * (1 + .012 * i)
        big = i in (0, 2, 5, 8, 10, 12, 14, 15)
        k = .085 if big else .05
        rip = through(np.maximum(0, _saws(k, lines(k, (0, 95 * f), (k, 330 * f)))) * white(k), modal(.05, (640 * f, 1420 * f, 2600 * f, 4300 * f), (0, -1, -3, -6), (.006, .005, .004, .003))) * lines(k, (0, .2), (.02, 1), (k * .7, .8), (k, 0))
        gone = suck(.42 - .008 * i, .41 - .008 * i, 2600, 520 * f, .5, 2.2)                      # a rush that climbs as it goes in
        lv = (0 if big else -9) + .35 * i
        put(strips, peak(rip), at - .03, db(lv - 5))
        put(strips, peak(hit(.14, touches(3, .01, .02, .0016), matter(210 * f, 2100 * f, 26, -2.8, (.03, .008)))), at, db(lv - 11))
        if big:
            put(strips, peak(gone), at + .02, db(lv - 13))
    y = mix(d, (y, 0, -2), (strips, 0, 0))
    return room(warm(y, 1.3), wet=-12, long=.7, hi=3600)


def _saws(d, f):
    """How a seam gives, stitch after stitch: a saw that runs f times a second."""
    return 1 - 2 * (np.cumsum(f) / SR % 1)


def falls_gap():
    """It shuts with a snap; its claws are cut off on the edge, come down (267, 317 and 367 ms) and stand in the ground like black glass."""
    d = 1.30
    y = mix(d, (snap(.05, 900, 12000, .004, .0002), 0, -2), (unit(band(white(.2), 500, 7000)) * ebb(.2, .010, .035, .3) * rough(.2, 170, .8), 0, -3), (thump(1.0, 148, 27, .05, .19, .0012, 3.3), 0, 3), (hit(.4, touches(6, .02, .03, .0012), matter(120, 2400, 70, -3, (.06, .010))), 0, 0), (_bent(lines(.6, (0, 620), (.10, 196), (.6, 73)), 1.07, 3.2, .6) * fall(.6, .10, .001), 0, -5),
            (air(.7, lines(.7, (0, 700), (.7, 220)), .8, ebb(.7, .03, .12, .4, .002)), .01, -6), *[(hit(.2, touches(3, .004, .006, .0001), matter(1600 * g, 10500, 24, -.8, (.05, .02))), at, -13) for at, g in ((.02, 1), (.05, 1.2), (.085, .9))])
    for at, g, lv in ((.267, 1.0, -5), (.317, .86, -5), (.367, 1.14, -6)):
        y = mix(d, (y, 0, 0), (mix(.5, (hit(.34, touches(4, .010, .012, .0001), matter(780 * g, 9000 * g, 44, -1.0, (.075, .022), ((1180 * g, 5, .2), (2460 * g, 5, .2)))), 0, 0), (earth(.3, 1.25), 0, -3), (thump(.2, 168 * g, 80, .013, .035, .001, 2.2), 0, -5), (strike(.4, [587 * g, 1411 * g, 2590 * g], [0, -3, -7], [.12, .09, .06], .0002, .004) * (.4 + .6 * np.abs(np.cos(2 * np.pi * 10.5 * tt(.4)))), .004, -6)), at, lv))
    return room(press(y, 3), wet=-12, long=.8, hi=4200)


def falls_sleeps():
    """What lies there is a bear, and asleep: one long breath in, with a rattle in it, and out."""
    d = 1.62
    t = tt(d)
    drawn = lines(d, (0, 0), (.18, .7), (.50, 1), (.62, 0), (d, 0)) ** 1.2
    out_ = lines(d, (0, 0), (.74, 0), (.86, 1), (1.12, .6), (1.55, 0), (d, 0)) ** 1.2
    rattle = .25 + .75 * np.maximum(0, np.sin(by(lines(d, (0, 25), (.6, 31), (d, 24)), d))) ** 1.6
    y = mix(d, (air(d, lines(d, (0, 300), (.55, 520), (d, 480)), .5, drawn * rattle), 0, 0), (air(d, lines(d, (0, 900), (.55, 1500), (d, 1300)), .5, drawn * rattle), 0, -7), (low(np.sign(np.sin(by(lines(d, (0, 25), (.6, 31), (d, 24)), d))) + 0.0, 240) * drawn, 0, -3), (air(d, lines(d, (0, 520), (.8, 560), (1.5, 260), (d, 240)), .6, out_), 0, -2), (air(d, lines(d, (0, 1500), (.8, 1700), (1.5, 800), (d, 700)), .6, out_), 0, -9),
            (voice(note("D3") * .5, d, .9, .5, (260, 520, 1500), -30, .01) * out_, 0, -7))
    return room(y, wet=-16, long=.4)


# ================================================================================================ the Void Guardian: an empty shell
def falls_hollow():
    """Light runs along every line it was hit on, brighter and brighter; one flash (700 ms), and it is gone out of the stone. It stands there, and the wind goes through the hole in its chest; a pebble falls, and another."""
    d = 2.0
    t = tt(d)
    u = np.clip(t / .69, 0, 1)
    e = (.12 + .88 * u ** 1.4) * np.where(t < .69, 1, np.exp(-np.maximum(t - .69, 0) / .008))
    gone = np.clip((t - .70) / .62, 0, 1)
    fades = np.where(t < .70, 0, (1 - gone) ** 1.5)
    blows = lines(d, (0, 0), (.95, 0), (1.25, .8), (1.5, .55), (1.78, 1), (d, 0)) ** 1.2
    y = mix(d, (arcs(d, np.where(t < .70, 12 + 62 * u, .2), 1400, 9500) * (.35 + .65 * e), 0, -2), (sum(np.sin(by(h * 2 ** (u ** 1.5), d)) * g for h, g in ((73.4, 1), (110, .7), (146.8, .6), (220, .4), (293.7, .3), (440, .16))) * e, 0, -2), (whistle(d, note("D5") * 2 ** (u ** 1.5), .006, 14, .2, e ** 2), 0, -8),
            *[(hit(.16, touches(4, .012, .014, .0004), matter(360 * g, 5200 * g, 34, -2, (.034, .008))), at, lv) for at, g, lv in ((.05, 1, -9), (.19, 1.2, -9), (.33, .85, -8), (.46, 1.1, -7), (.57, .95, -6))],
            (snap(.06, 1100, 13000, .006, .0003), .690, -2), (thump(.9, 150, 34, .05, .15, .0015, 3.1), .690, 1), (unit(band(white(.3), 700, 9000)) * ebb(.3, .012, .05, .3) * rough(.3, 180, .8), .690, -3),
            (sum(np.sin(by(h * 2 ** (-2.2 * gone ** .8), d)) * g for h, g in ((293.7, 1), (440, .6), (587.3, .45), (880, .25))) * fades, 0, -5),
            (whistle(d, 220 * (1 + .05 * np.sin(2 * np.pi * .9 * t + 1.2) + .02 * wander(d, 4)), .010, 11, .45, blows), 0, -7), (whistle(d, 331 * (1 + .05 * np.sin(2 * np.pi * .9 * t + 1.2)), .012, 11, .6, blows ** 1.6), 0, -13), (air(d, 520 + 260 * blows, .6, blows), 0, -10),
            *[(hit(.10, touches(2, .004, .006, .0004), matter(620 * g, 4600 * g, 16, -2, (.018, .005))), at, lv) for at, g, lv in ((1.16, 1.2, -17), (1.50, .9, -13), (1.535, 1.3, -16), (1.60, 1.1, -18), (1.66, 1.5, -21))])
    return room(press(y, 3), wet=-12, long=.9, hi=3800)


def falls_giant():
    """Then it remembers that it is dead: the head goes (0), then the arms, and all of it comes down (400 to 720 ms), the sword last but for the chest (650), and stands and sings in the heap; dust rolls off, and small stones after it."""
    d = 2.45
    grind = lines(d, (0, .5), (.12, .8), (.40, 1), (.72, .8), (1.0, .2), (1.7, 0), (d, 0)) ** 1.2
    y = mix(d, (hit(.3, touches(5, .02, .02, .0008), matter(210, 4200, 60, -2.4, (.05, .009))), 0, -5), (snap(.04, 700, 6500, .005), 0, -9), (hit(.3, touches(5, .02, .02, .0008), matter(180, 3600, 60, -2.4, (.05, .009))), .145, -6), (unit(band(white(d), 130, 1700)) * grind * rough(d, 19, .85), 0, 1), (air(d, 54, .5, grind, grain=2048), 0, -7),
            (grains(d, lines(d, (0, 60), (.4, 260), (.75, 300), (1.2, 110), (d, 3)), 230, 3800, (1.5, 6), 1.8), 0, -4))
    for at, g, lv in ((.400, .92, -6), (.417, 1.02, -7), (.483, .95, -7), (.500, 1.08, -8), (.533, .78, -3), (.550, .9, -6), (.583, 1.0, -7), (.617, .84, -5), (.683, .60, -1), (.690, .72, -3), (.702, .66, -2), (.717, .55, 0), (.90, 1.2, -13), (1.08, 1.4, -16)):
        y = mix(d, (y, 0, 0), (_slab(g, .20), at, lv))
    t = tt(1.5)
    sings = strike(1.5, [note("D4"), note("A4") * 1.003, 1131, 1822, 2790, 4120], [-2, 0, -2, -5, -9, -14], [.55, .50, .36, .24, .14, .08], .0002, .002) * (.45 + .55 * np.abs(np.cos(2 * np.pi * 8.6 * t)) ** .7 * np.exp(-t / .5) + .3 * (1 - np.exp(-t / .5)))
    y = mix(d, (y, 0, 0), (thump(1.6, 138, 24, .065, .28, .002, 3.5), .69, 0), (thump(.8, 122, 34, .04, .13, .002, 3.0), .53, -6), (hit(.9, touches(16, .11, .10, .0010), matter(190, 4200, 110, -2.4, (.06, .009))), .685, 1), (snap(.06, 700, 7500, .007, .0003), .69, -5), (mix(1.5, (sings, .004, 0), (snap(.03, 1800, 11000, .003), 0, -5), (earth(.36, 1.2), 0, -5)), .650, -7),
            (air(1.7, lines(1.7, (0, 560), (1.7, 190)), .9, lines(1.7, (0, 0), (.14, 1), (1.7, 0), bend=1.4) * rough(1.7, 13, .5)), .66, -4))
    return room(press(y, 3), wet=-11, long=1.0, hi=3600)


def falls_looks():
    """And between the stones something opens an eye (to 133 ms): it looks to one side (333), to the other (533), and shuts again (950)."""
    d = 1.25
    t = tt(d)
    e = lines(d, (0, 0), (.13, .8), (.5, 1), (.92, .7), (.97, 0), (d, 0))
    lean = 1 + .012 * np.sin(2 * np.pi * 5.2 * t)

    def lid(f):
        return mix(.2, (bubble(f, .4), 0, 0), (creak(.10, 120, (620, 1400), (0, -4), (.006, .004), .4) * hump(.10, .05), 0, -2), (snap(.02, 900, 4500, .002), .03, -7))
    y = mix(d, (sum(np.sin(by(h * lean ** k, d)) * g for k, (h, g) in enumerate(((73.4, 1), (146.8, .8), (155.6, .6), (293.7, .4), (311, .3), (587, .16), (622, .13)))) * e, 0, 0), (voice(note("D3"), d, .3, .3, (300, 620, 1900), -28, .008) * e, 0, -5), (whistle(d, note("D6"), .004, 9, .2, e ** 2), 0, -12), (lid(300), .0, -4), (lid(390), .075, -6),
            (mix(.12, (bubble(520, .3), 0, 0), (snap(.02, 1200, 5000, .002), 0, -6)), .333, -13), (mix(.12, (bubble(470, .3), 0, 0), (snap(.02, 1200, 5000, .002), 0, -6)), .533, -12), (lid(250), .90, -6))
    return room(y, wet=-11, long=.9, hi=3200)


# ================================================================================================ the Great Void Eye: its own sky
def falls_drawn():
    """The lids in the sky open once more (250 to 667 ms), and this time they look at it. It is drawn in, round and round, quicker and quicker, smaller and smaller (700 ms to 1.47 s), and they come down on it (1.6 s)."""
    d = 1.597
    t = tt(d)
    opens = lines(d, (0, 0), (.22, .35), (.45, 1), (.72, .35), (d, .1)) ** 1.2
    u = np.clip((t - .70) / .767, 0, 1)
    pull = lines(d, (0, 0), (.25, .15), (.7, .5), (1.45, 1), (1.57, .9), (d, 0)) ** 1.5
    goes = np.where(t > .70, 1, 0) * np.clip((1.50 - t) / .06, 0, 1) * (.35 + .65 * u)
    ph = 9.0 * u ** 1.5
    round_ = (.5 + .5 * np.sin(ph * 2.6 - 1.2)) ** 1.4
    y = mix(d, (air(d, 56 + 30 * opens, .5, opens, grain=2048), 0, -2), (creak(d, lines(d, (0, 9), (.45, 26), (.8, 12), (d, 40)), (150, 330, 690, 1250), (0, -1, -4, -8), (.030, .020, .012, .008), .5) * (opens + .5 * np.clip((t - 1.38) / .2, 0, 1)), 0, -4),
            (air(d, 420 * 6 ** (pull ** .8), .75, pull * (.8 + .2 * wander(d, 14))), 0, -4), ((np.sin(by(55 * (1 + .5 * pull), d)) + .6 * np.sin(by(164.8 * (1 + .5 * pull), d)) + .4 * np.sin(by(277 * (1 + .5 * pull), d))) * pull, 0, -3),
            (air(d, (620 + 1500 * u) * (.8 + .5 * round_), .4, goes * (.06 + .94 * round_)), 0, 2), (high(_bent((310 + 900 * u ** 1.4) * (.88 + .24 * round_), 1.07, 1.6, d), 260) * goes * (.12 + .88 * round_) * (1 - .5 * u), 0, -3), (arcs(d, lines(d, (0, 2), (.4, 10), (1.5, 26), (d, 0)), 1500, 8500) * pull, 0, -12))
    return room(press(y, 2), wet=-11, long=.6, hi=3600)


def falls_sky():
    """They shut on it: a line, a point, nothing. Its lashes break off (83 to 217 ms), fall, and shatter on the ground like glass (517 to 700)."""
    d = 1.35
    y = mix(d, (snap(.05, 700, 11000, .005, .0002), 0, -2), (thump(1.2, 150, 23, .06, .27, .0012, 3.5), 0, 4), (hit(.5, touches(8, .03, .04, .0013), matter(105, 2300, 90, -2.9, (.085, .010))), 0, 1), (hit(.4, touches(5, .02, .03, .0012), matter(130, 2600, 60, -2.9, (.06, .010))), .034, -5), (unit(band(white(.25), 300, 6000)) * ebb(.25, .012, .045, .3) * rough(.25, 110, .7), 0, -3),
            (_bent(lines(.5, (0, 780), (.09, 220), (.5, 73)), 1.07, 3.0, .5) * fall(.5, .09, .001), 0, -6), (whistle(.36, lines(.36, (0, note("D6")), (.36, note("D7"))), .003, 12, .1, lines(.36, (0, .2), (.05, 1), (.36, 0), bend=1.6)), .067, -11))

    def shard(g, k=.3):
        return mix(k, (hit(k, touches(3, .004, .006, .00008), matter(1450 * g, 11000, 26, -.7, (.07, .026), ((2350 * g, 5, .15),))), 0, 0), (strike(k, [1760 * g, 2960 * g, 4700 * g], [0, -2, -6], [.09, .06, .04], .0001, .006), 0, -5))
    for i in range(12):
        off = .083 + .0167 * ((i * 5) % 9)
        y = mix(d, (y, 0, 0), (peak(hit(.10, touches(2, .003, .004, .0002), matter(900 * rnd(.8, 1.2), 7600, 18, -1.3, (.024, .008)))), off, -13 + rnd(-3, 1)))
    for at in (.517, .533, .533, .550, .583, .617, .633, .633, .650, .667, .700, .702):
        g = rnd(.72, 1.38)
        y = mix(d, (y, 0, 0), (shard(g), at + rnd(-.006, .006), -15 + rnd(-4, 1)), (shard(g * 1.4, .18), at + rnd(.05, .13), -24 + rnd(-3, 2)))
    return room(press(y, 3), wet=-11, long=1.0)


def falls_sun():
    """And where the hole was, the sun comes through: it grows (to 430 ms), stands, and crumbs of light go up in it, one after another. The one thing in all of this that is in a bright key."""
    d = 2.9
    e = lines(d, (0, 0), (.12, .35), (.43, 1), (1.7, .8), (d, 0))
    y = mix(d, (sum(voice(note(nm), d - .1, .40, 1.2) * g for nm, g in (("F3", .8), ("C4", .9), ("F4", 1.0), ("A4", 1.0), ("C5", .7))), 0, 0), (air(d, lines(d, (0, 1600), (.45, 5600), (d, 4400)), .5, e), 0, -9), (sum(np.sin(by(note(nm), d)) * g for nm, g in (("F2", .6), ("F3", 1), ("C4", .5))) * e, 0, -6),
            *[(chime(note(nm), 1.6, .45, -36), .10 + .11 * i, -7 + .5 * i) for i, nm in enumerate(("F4", "C5", "F5", "A5"))], *[(mix(.6, (tine(note(nm), .5, .12, -30, -5), 0, 0), (glass(note(nm) * 2, .3, .06, -40), 0, -13)), .30 + .117 * i, -9 - .45 * i) for i, nm in enumerate(("F5", "A5", "C6", "D6", "F6", "A6", "C7", "D7", "F7", "C7"))],
            (whump(.5, 87.3, 43.7, .04, .12, -12), .02, -8))
    return hall(room(y, wet=-15, long=.5), long=1.6, wet=-11)


FALLS = {           # each: its recipe, how loud, what it is
    "Body": (falls_body, -21, "a body as heavy as a cart comes down"), "Crown_Off": (falls_crown_off, -25, "the Chieftain's crown is struck off, and comes down on its rim"), "Crown": (falls_crown, -24, "it rolls, goes round itself faster and faster, and lies"),
    "Swells": (falls_swells, -25, "the Brute's belly swells, three times"), "Bursts": (falls_bursts, -20, "it bursts"), "Blades": (falls_blades, -25, "what he swallowed comes down round him"), "Scurry": (falls_scurry, -29, "small things of the void run from him"),
    "Shuts": (falls_shuts, -21, "Hedera's roots shut over her, and her cry with her"), "Withers": (falls_withers, -26, "they wither from the tips down"), "Dust": (falls_dust, -26, "they fall to dust"), "Rose": (falls_rose, -27, "one small rose is left"),
    "Trembles": (falls_trembles, -25, "the Golem's plates tremble, and steam comes out between them"), "Plates": (falls_plates, -20, "they burst off it"), "Heart": (falls_heart, -23, "its heart rolls out, beats twice, and goes out"),
    "Leg": (falls_leg, -31, "the leg rolls out of the Feastmaster's hand"), "Table": (falls_table, -20, "his table breaks under him, and the feast comes down on him"), "Bell": (falls_bell, -21, "his bell falls, strikes the ground, and rings out"),
    "Hide": (falls_hide, -23, "the Void's hide is torn off the Bear"), "Gap": (falls_gap, -20, "the gap shuts, and its claws stay"), "Sleeps": (falls_sleeps, -31, "what is left of it is a bear, asleep"),
    "Hollow": (falls_hollow, -22, "the light goes out of the giant, and it stands there hollow"), "Giant": (falls_giant, -20, "all of it comes down"), "Looks": (falls_looks, -27, "between the stones something opens an eye"),
    "Drawn": (falls_drawn, -23, "the sky opens, and draws the Eye in"), "Sky": (falls_sky, -20, "it shuts on it, and its lashes break"), "Sun": (falls_sun, -24, "the sun comes through")}


# ================================================================================================ what had none of its own: the way on foot
def way_calls():
    """What waits calls from where it is, every few seconds while he goes toward it: two notes of far glass, and the air round them. It is heard more often than anything on the road, so nothing in it strikes."""
    low_, high_ = (("A5", "D6"), ("F5", "C6"), ("G5", "D6"), ("D5", "A5"))[int(rnd(0, 3.999))]
    gap = rnd(.17, .22)
    d = 1.45
    y = mix(d, (_soft(note(low_), 1.0, .22, .016), 0, -2), (_soft(note(high_), 1.2, .30, .018), gap, 0), (glass(note(high_) * 2, .7, .12, -44), gap + .01, -15), (sum(voice(note(nm), 1.2, .30, .7) for nm in (low_, high_)), .05, -11), (air(1.2, lines(1.2, (0, 1800), (.35, 3800), (1.2, 2600)), .4, lines(1.2, (0, 0), (.3, 1), (1.2, 0), bend=1.5)), 0, -14))
    return hall(y, long=1.2, wet=-9)


def way_opens():
    """The next thing opens, and its light goes up: it draws breath, stands (at 260 ms), and rings once."""
    d = 1.9
    y = mix(d, (air(.42, lines(.42, (0, 420), (.26, 3600), (.42, 2400)), .6, hump(.42, .25)), 0, -5), (whump(.5, 98, 49, .035, .10, -9), .25, -4), (_soft(note("D4"), 1.5, .45, .02), .25, -5), (chime(note("D5"), 1.4, .36, -34), .26, 0), (chime(note("A5"), 1.4, .36, -36), .335, -2), (chime(note("D6"), 1.3, .32, -38), .41, -4),
            (sum(voice(note(nm), 1.5, .25, .9) for nm in ("D4", "A4")), .2, -8), (sweet(1.0, ("D7", "A6", "F7"), 14, (.05, .13), (0, .8)), .35, -14))
    return hall(room(y, wet=-16, long=.5), long=1.1, wet=-13)


def noticed():
    """They have seen him: a breath caught, two strings struck together, and somebody takes hold of his axe."""
    d = .80
    f = rnd(.97, 1.03)
    y = mix(d, (air(.10, lines(.10, (0, 500), (.10, 2700)), .55, lines(.10, (0, .1), (.085, 1), (.10, 0), bend=1.4)), 0, -7), (string(note("D4"), .6, .13, .14, 1.5), .085, 0), (string(note("A4"), .6, .12, .14, 1.5), .087, -1), (string(note("D5"), .5, .10, .12, 1.4), .165, -1), (_knock(.72, 0), .085, -5), (drum(98, .4, .07, -14), .085, -4),
            (hit(.2, touches(5, .05, .05, .0004), matter(520 * f, 5200, 24, -1.8, (.030, .007))), .26, -11), (steel(.22, hump(.22, .08) ** 1.3, 2300, 9800, 20, (.06, .02)), .27, -14), (creak(.16, 70, (330 * f, 760 * f, 1500 * f), (0, -4, -9), (.010, .007, .004)) * hump(.16, .06), .24, -13))
    return room(press(y, 4), wet=-15)


def _cling(f, k=.3):
    return strike(k, [3180 * f, 4710 * f, 6390 * f, 8870 * f, 11300 * f], [-4, 0, -2, -5, -9], [.075, .085, .06, .035, .02], .00005, .01)


def spoils_bursts():
    """What was won bursts up out of the grass, and hangs there: a soft push, and all of it glitters."""
    d = .95
    y = mix(d, (whump(.4, 128, 62, .022, .055, -5), 0, -3), (air(.5, lines(.5, (0, 700), (.16, 2600), (.5, 1500)), .6, hump(.5, .10, 1.0, 1.4)), 0, -4), (rustle(.3, lines(.3, (0, 1), (.3, 0)), 1500, 7500, 380), 0, -8), *[(_cling(rnd(.8, 1.15)), .03 + .045 * i + rnd(0, .02), -8 - .8 * i) for i in range(7)], (sweet(.7, ("D7", "A6", "F7", "C7"), 24, (.04, .11), (0, .8)), .06, -8))
    return room(y, wet=-15, long=.4)


def spoils_lands(kind):
    """A piece of it has reached somebody: a coin in a palm, a loaf, a flask, a die."""
    f = rnd(.95, 1.06)
    if kind == "coin":
        y = mix(.34, (_cling(f), .004, 0), (_cling(f * 1.09), .030, -7), (hit(.08, touches(2, .006, .01, .0016), matter(260, 1700, 16, -3, (.020, .006))), 0, -5))
        return room(y, wet=-19)
    if kind == "bread":
        y = mix(.34, (hit(.2, touches(4, .02, .02, .0018), matter(250 * f, 2300, 34, -2.2, (.032, .009))), 0, 0), (grains(.16, lines(.16, (0, 420), (.16, 20)), 1300, 6200, (1.2, 3.2), 1.8), .004, -3), (thump(.14, 170, 96, .012, .03, .002, 2.6), 0, -9))
        return room(y, wet=-18)
    if kind == "flask":
        y = mix(.50, (strike(.34, [1310 * f, 2270 * f, 3560 * f, 5210 * f], [0, -3, -6, -11], [.075, .055, .035, .02], .00022), 0, 0), (hit(.08, touches(2, .004, .006, .0010), matter(420, 2600, 16, -2.4, (.022, .006))), 0, -5), (bubble(520, .5), .055, -4), (bubble(720, .5), .115, -7), (bubble(610, .5), .20, -10))
        return room(y, wet=-17)
    y = mix(.40, (_knock(.95 * f, 0), 0, 0), (_knock(1.1 * f, 3), .060, -7), (_knock(1.2 * f, 4), .105, -12), (tine(note("D5"), .3, .06, -40), .004, -9))
    return room(y, wet=-17)


def says():
    """Somebody has something to say, and it stands on the screen: a finger on a tongue of wood. On D; everybody has a height of his own (look.json, says)."""
    other = (None, "D6", "D4")[int(rnd(0, 2.999))]
    y = mix(.42, (tine(note("D5"), .36, .060, -22, -7), 0, 0), *([(tine(note(other), .3, .045, -30, -8), .055, -8)] if other else []), (hit(.08, touches(2, .004, .006, .0008), matter(330, 2100, 14, -2.4, (.020, .006))), 0, -9), (grains(.07, 260, 1500, 6200, (1.1, 2.6), 1.9), .004, -14))
    return room(y, wet=-19)


def spark_on():
    """Whoever lies there burns on: a cut stone of their colour turns over them, and a ring of light lies under it. It is not mourning: it says, here."""
    d = 1.9
    t = tt(d)
    turn = .72 + .28 * np.sin(2 * np.pi * 1.6 * t - 1.2)
    y = mix(d, (air(.5, lines(.5, (0, 900), (.5, 2800)), .5, hump(.5, .36)), 0, -9), (chime(note("D4"), 1.7, .50, -40), .16, 0), (glass(note("A5"), 1.4, .34, -40), .22, -4), (glass(note("F5"), 1.4, .32, -40), .34, -5), ((voice(note("D4"), 1.7, .30, 1.0) + voice(note("A4"), 1.7, .30, 1.0)) * turn[:n_(1.7)], .1, -5), (whistle(1.6, note("D6"), .002, 6, .08, lines(1.6, (0, 0), (.35, 1), (1.6, 0), bend=1.5) * turn[:n_(1.6)]), .1, -13))
    return hall(room(y, wet=-15, long=.5), long=1.0, wet=-13)


# ================================================================================================ what flies from one to another, small
def mote(kind):
    """Something small leaves one of them, rises, and goes into another (after 500 ms)."""
    d, at = .86, .50
    t = tt(at)
    u = t / at
    if kind == "light":
        y = mix(d, (whistle(at, note("D5") * 2 ** u, .004, 9, .15, hump(at, .34)), 0, -6), (sweet(at, ("D7", "A6", "F7"), 26, (.03, .07)), 0, -9), (tine(note("D6"), .32, .09, -30, -3), at, 0), (glass(note("A6"), .3, .06, -40), at + .02, -8))
    elif kind == "fire":
        lick = .55 + .45 * np.sin(by(17, at))
        y = mix(d, (air(at, 900 + 900 * u, .6, hump(at, .34) * lick), 0, 0), (grains(at, 60, 1800, 8800, (2, 7), 2.4) * hump(at, .3), 0, -5), (air(.22, lines(.22, (0, 1700), (.22, 600)), .7, fall(.22, .05, .004)), at, 1), (snap(.02, 900, 5200, .003), at, -7))
    else:
        y = mix(d, *[(bubble(f, .4), a, lv) for f, a, lv in ((520, .02, -9), (640, .14, -8), (790, .26, -7), (960, .38, -6))], (whistle(at, note("A4") * 2 ** (.5 * u), .006, 12, .3, hump(at, .34)), 0, -7), (bubble(420, .35), at, 1), (_soft(note("A5"), .3, .07, .006), at, -3))
    return room(y, wet=-15, long=.4)


def fly_wasp():
    """A wasp of fire: it weaves, near and far and near, and its wings are heard more than its flame."""
    f = rnd(.9, 1.15)
    d = .60
    t = tt(d)
    way = lines(d, (0, .2), (.10, 1), (.24, .45), (.38, .9), (.50, 1), (d, 0))
    h = 196 * f * (1 + .10 * np.sin(2 * np.pi * 4.6 * t + rnd(0, 6)) + .03 * wander(d, 30))
    ph = by(h, d)
    buzz = sum(np.sin(k * ph + .4 * k) / k ** .55 for k in range(1, 24))
    y = mix(d, (band(buzz, 480, 5200) * way * (.75 + .25 * np.sin(2 * np.pi * 41 * t)), 0, 0), (air(d, 1500 + 500 * way, .6, way * (.6 + .4 * wander(d, 24))), 0, -6), (grains(d, 90 * way, 1800, 8800, (2, 6), 2.3), 0, -9))
    return room(y, wet=-17)


# ================================================================================================ voices that were somebody else's
def root_hurt():
    """A Root Spirit is hurt: dry wood cries out, cracks, and drops leaves."""
    f = rnd(.90, 1.14)
    d = .46
    e = lines(d, (0, .4), (.02, 1), (.12, .75), (.34, 0), (d, 0))
    y = mix(d, (creak(d, lines(d, (0, 250 * f), (.05, 330 * f), (.34, 120 * f), (d, 90)), (590 * f, 1320 * f, 2440 * f, 3700 * f), (0, -1, -4, -9), (.012, .009, .006, .004), .14) * e, 0, 0), (whistle(.26, lines(.26, (0, 760 * f), (.04, 1180 * f), (.26, 640 * f)), .02, 34, .4, hump(.26, .05, .8, 1.3)), .004, -5),
            (snap(.02, 1100, 7200, .0024), 0, -5), (hit(.14, touches(3, .02, .02, .0005), matter(420 * f, 4600, 24, -2, (.024, .006))), rnd(.02, .05), -6), (rustle(.4, lines(.4, (0, 0), (.08, 1), (.4, 0)), 1700, 8200, 300), .03, -9))
    return room(y, wet=-17)


def toad_hurt():
    """A Magma Toad is hurt: it croaks out of a throat as wide as a barrel, and what is in there spits."""
    f = rnd(.90, 1.12)
    d = .62
    e = lines(d, (0, .3), (.03, 1), (.20, .85), (.44, 0), (d, 0))
    croak = creak(d, lines(d, (0, 64 * f), (.08, 92 * f), (.44, 47 * f), (d, 44)), (214 * f, 505 * f, 1010 * f, 1930 * f, 2900 * f), (-5, 0, 0, -4, -9), (.018, .013, .009, .006, .004), .06, .0016) * e
    y = mix(d, (np.tanh(2.4 * peak(croak)), 0, 0), (bubble(300 * f, .4), .05, -5), (bubble(380 * f, .4), .19, -6), (air(d, lines(d, (0, 1700), (d, 700)), .8, lines(d, (0, 0), (.04, 1), (d, 0), bend=1.6) * (.6 + .4 * np.abs(wander(d, 26)))), 0, -8), (grains(d, lines(d, (0, 60), (.12, 150), (d, 8)), 1500, 8200, (2, 7), 2.3), .02, -11), (thump(.2, 104, 58, .02, .05, .003, 2.4), 0, -6))
    return room(warm(y, 1.4), wet=-16)


def hedera_hurt():
    """Hedera is hurt: the thin cry she has in all of her fight, cut short, and a root that jerks."""
    f = rnd(.93, 1.09)
    k = rnd(.30, .38)
    d = .56
    q = tt(k)
    h = lines(k, (0, 940 * f), (.035, 1610 * f), (.14, 1420 * f), (k, 900 * f)) * (1 + .03 * np.sin(2 * np.pi * 27 * q) + .02 * wander(k, 70))
    ph = by(h, k)
    e = lines(k, (0, .2), (.02, 1), (.14, .7), (k, 0))
    cry = (np.sin(ph) + .7 * np.sin(1.06 * ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.03 * ph)) * e * (.62 + .38 * np.sin(2 * np.pi * 71 * q))
    y = mix(d, (cry, 0, 0), (band(white(k), 1500, 7000) * e, 0, -8), (rustle(.4, lines(.4, (0, .6), (.05, 1), (.4, 0)), 1500, 8000, 380), .02, -8), (creak(.18, lines(.18, (0, 160), (.18, 60)), (320 * f, 720 * f, 1340 * f), (0, -2, -6), (.013, .009, .006), .4) * hump(.18, .05), .03, -14), (hit(.14, touches(3, .01, .02, .0012), matter(320, 2600, 26, -2.4, (.024, .007))), .01, -15))
    return room(y, wet=-15, long=.4)


def dinner_bell():
    """The Feastmaster rings for the next dish: the bell he falls under in the end, twice, by hand."""
    d, f = 2.0, note("D4")
    y = mix(d, (tolls(2.0, f, .55, .00022, -.4), 0, 0), (tolls(1.64, f * 1.001, .60, .00022, -.4), .36, -1), (strike(.2, [1650, 2710, 4020], [0, -3, -7], [.04, .03, .02], .0002), 0, -10), (strike(.2, [1650, 2710, 4020], [0, -3, -7], [.04, .03, .02], .0002), .36, -11), (creak(.2, 24, (420, 980), (0, -4), (.02, .012), .3) * hump(.2, .1), .22, -17))
    return hall(room(y * np.clip((d - tt(d)) / .5, 0, 1) ** .7, wet=-17, long=.5), long=.9, wet=-16)


REST = {            # each: its recipe, what it is given, takes, group, channel, how loud, how far it wanders (dB, semitones), what it is
    "Way_Calls": (way_calls, (), 4, "places", "Place", -30, (.5, 0), "what waits calls from where it is"), "Way_Opens": (way_opens, (), 1, "places", "Place", -27, (0, 0), "the next thing opens, and its light goes up"),
    "Noticed": (noticed, (), 2, "places", "Hits", -25, (.4, .3), "they have seen him"), "Spoils_Bursts": (spoils_bursts, (), 2, "cards", "Interface", -28, (.4, .3), "what was won bursts up"),
    "Spoils_Coin": (spoils_lands, ("coin",), 3, "cards", "Interface", -35, (.8, .4), "a coin reaches somebody"), "Spoils_Bread": (spoils_lands, ("bread",), 1, "cards", "Interface", -32, (.4, .4), "a loaf does"), "Spoils_Flask": (spoils_lands, ("flask",), 1, "cards", "Interface", -31, (.4, .3), "a flask does"),
    "Spoils_Die": (spoils_lands, ("die",), 1, "cards", "Interface", -31, (.4, .3), "a die does"), "Says": (says, (), 3, "interface", "Interface", -38, (.4, 0), "somebody has something to say"),
    "Spark_On": (spark_on, (), 1, "moments", "Big", -29, (0, 0), "whoever lies there burns on"), "Mote_Light": (mote, ("light",), 2, "gifts", "Status", -33, (.5, 0), "a light flies from one to another"), "Mote_Fire": (mote, ("fire",), 2, "gifts", "Status", -33, (.5, .4), "a flame does"),
    "Mote_Mana": (mote, ("mana",), 1, "gifts", "Status", -33, (.5, .3), "a drop does"), "Fly_Wasp": (fly_wasp, (), 3, "flights", "Spells", -30, (.6, .6), "a wasp of fire weaves its way"),
    "Voice_Root_Hurt": (root_hurt, (), 3, "voices", "Hits", -26, (.8, .8), "a Root Spirit is hurt"), "Voice_Toad_Hurt": (toad_hurt, (), 3, "voices", "Hits", -26, (.8, .8), "a Magma Toad is hurt"), "Voice_Hedera_Hurt": (hedera_hurt, (), 3, "voices", "Hits", -26, (.8, .6), "Hedera is hurt"),
    "Dinner_Bell": (dinner_bell, (), 1, "moments", "Big", -26, (.4, 0), "the Feastmaster rings for the next dish")}
