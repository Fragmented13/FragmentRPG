"""The sounds of a fight and of the road, as recipes for tools/sfx_kit.py. tools/sfx_rpg.py plays them into files.

A recipe makes one take. Chance inside it (rnd) makes the next take another blow by the same hand: a semitone or two,
a few milliseconds, never another sound. w is a hit's weight: 0 a light one, 1 a heavy one.

What the shapes follow (refs report of Dec 17, measured from CC0 recordings, and the game's own files, measured Dec 21):
a swish swells and a contact snaps; a blade speaks at 2 to 6 kHz and a club under 500 Hz; weight is length and low end,
never level; a light hit is 20 dB down within 70 ms and gone in a quarter of a second; a ring and a break are tails on
top; a heal is the opposite of a blow. Everything with a note stands on D F G A C, the notes the game's own fight, road,
crypt and camp music share, so a chime of ours never quarrels with what plays under it.
"""
from sfx_kit import *          # noqa: F401,F403  (the workshop: every name in here is from it)


# ================================================================================================ what is swung
def swing_small():
    """Claws, a knife, a hand: a thin quick rip of air."""
    d = rnd(.17, .21)
    y = swing(d, d * rnd(.60, .68), rnd(1750, 2300), hiss=-8, spread=.55, slow=.4)
    return room(y, wet=-20)


def swing_blade():
    """A sword or a short axe: the whistle of an edge with a little body to it."""
    d, f = rnd(.25, .30), rnd(1050, 1350)
    top = d * rnd(.62, .70)
    y = peak(swing(d, top, f, hiss=-9, tone=(.74, -9), spread=.6))
    y += db(-25) * whistle(d, f * 2.9 * (.55 + .45 * hump(d, top)), .012, 40, amp=hump(d, top) ** 4)      # a thread of steel
    return room(y, wet=-19)


def swing_heavy():
    """A great axe, a club, a slam: it moves a lot of air, slowly, and hums."""
    d, f = rnd(.40, .47), rnd(470, 590)
    top = d * rnd(.64, .70)
    y = peak(swing(d, top, f, hiss=-14, tone=(.58, -4), spread=.75, slow=.26))
    y += db(-7) * peak(air(d, 95 + 95 * hump(d, top), .45, hump(d, top) ** 2))
    return room(y, wet=-17)


def miss():
    """It goes past: bright, thin, higher as it comes than as it leaves, and nothing under it."""
    d = rnd(.20, .25)
    top = d * rnd(.38, .46)
    v = hump(d, top, 1.1, 1.3)
    f = rnd(2300, 2900)
    c = f * lines(d, (0, .75), (top, 1.0), (d, .42))
    y = air(d, c, .5, v ** 1.8) + db(-8) * air(d, np.minimum(c * 2.6, 12000), .6, v ** 2.4)
    y = peak(y) + db(-13) * whistle(d, c * .82, .04, 60, amp=v ** 2.2)
    return room(y, wet=-20)


# ================================================================================================ what it lands with
# Each is a crowd of small touches on a stuff (kit: touches, matter, hit), a burst of torn air, and a little low end; the
# weight of a blow is a sound of its own that is laid under (body_light, body_heavy), and so is what was hit (the game's own
# files). A heavy one is longer, lower and rougher, never only louder.

def cut(w):
    """A blade's edge: it touches, goes in, is drawn through, and the steel says a little."""
    f = rnd(.92, 1.09) * (1 - .12 * w)
    d, k = .26 + .20 * w, .13 + .07 * w
    y = mix(d,
            (snap(.03, 3000 * f, 12000, .0028), 0, -7),
            (unit(band(white(d), 1700 * f, 7200 * f)) * ebb(d, .012 + .006 * w, .045 + .02 * w, .28) * rough(d, 120, .55), 0, 0),
            (air(k, lines(k, (0, 4400 * f), (k, 1500 * f)), .5, ebb(k, .025, .05 + .02 * w, .4, .004) * rough(k, 90, .6)), .003, -2),
            (hit(d, touches(6 + 3 * w, .045 + .02 * w, .03 + .015 * w, .0009), matter(260 * f, 3600 * f, 70, -1.5, (.026, .008))), 0, -4 + w),
            (hit(d, touches(2, .01, .02, .0002), matter(2500 * f, 9500, 16, -1.0, (.085 + .06 * w, .035))), 0, -11 + 2 * w),
            (thump(.2, 250 * f, 122 * f, .012, .026 + .02 * w, .001, 2.0), .001, -9 + 3 * w))
    return room(press(y, 4), wet=-14)


def chop(w):
    """An axe: a hard knock with wood and iron in it, and splinters."""
    f = rnd(.92, 1.08) * (1 - .12 * w)
    d = .34 + .24 * w
    y = mix(d,
            (snap(.03, 1300, 10000, .0032), 0, -6),
            (hit(d, touches(5 + 2 * w, .035, .025, .0007),
                 matter(240 * f, 4600 * f, 80, -2.0, (.050 + .015 * w, .009), ((330 * f, 7, .25), (620 * f, 5, .25), (1250 * f, 3, .3)))), 0, 0),
            (unit(band(white(d), 700 * f, 5200 * f)) * ebb(d, .013 + .005 * w, .05 + .02 * w, .22) * rough(d, 110, .6), 0, -1),
            (hit(d, touches(2, .012, .02, .0002), matter(1700 * f, 7800, 18, -1.0, (.09 + .05 * w, .035))), 0, -9 + 2 * w),
            (thump(.3, 185 * f, 76 * f, .02, .045 + .03 * w, .0015, 2.2), .001, -7 + 3 * w),
            (grains(.3, lines(.3, (0, 0), (.015, 420), (.3, 0)), 900, 5600, (3, 8), 1.6), .010, -9 + 3 * w))
    return room(press(y, 4), wet=-14)


def thud(w):
    """A fist, a club, a shoulder: all weight, a slap on top so that it is heard on a phone."""
    f = rnd(.91, 1.09) * (1 - .12 * w)
    d = .30 + .24 * w
    y = mix(d,
            (thump(.4, 205 * f, 80 * f, .015, .042 + .03 * w, .0015, 2.4), 0, -3 + w),
            (hit(d, touches(5 + 2 * w, .035 + .01 * w, .03, .0016), matter(140 * f, 2300 * f, 90, -3.0, (.045 + .012 * w, .010))), 0, 0),
            (unit(band(white(d), 380 * f, 2600 * f)) * ebb(d, .011 + .005 * w, .042, .2) * rough(d, 90, .6), 0, -2),
            (snap(.05, 1700, 7000, .0045), 0, -6),
            (air(.12, 620 * f, .6, ebb(.12, .018, .045, .3, .003)), .003, -7))
    return room(press(y, 4), wet=-15)


def claw(w):
    """Three or four points one after another, each its own small rip, and the flesh behind them."""
    f = rnd(.93, 1.08) * (1 - .10 * w)
    d = .28 + .16 * w
    y = np.zeros(n_(d))
    at = 0.0
    for i in range(3 + w):
        k = .085 + .03 * w
        rip = mix(k, (air(k, lines(k, (0, rnd(4300, 5600) * f), (k, rnd(1600, 2200) * f)), .45, ebb(k, .014 + .005 * w, .035, .25, .0012) * rough(k, 130, .6)), 0, 0),
                  (snap(.02, 3000, 11000, .0016), 0, -8))
        put(y, rip, at, db((-1.5, 0, -2.5, -4)[i]))
        at += rnd(.017, .027)
    y = mix(d, (y, 0, 0),
            (hit(d, touches(7 + 2 * w, .05, .035, .0011), matter(280 * f, 3000 * f, 70, -2.0, (.026, .008))), .003, -4),
            (thump(.2, 190 * f, 96 * f, .015, .032 + .02 * w, .002, 2.0), .002, -10 + 4 * w))
    return room(press(y, 3), wet=-15)


def bite(w):
    """Two rows of teeth a hundredth of a second apart, then what is between them gives."""
    f = rnd(.93, 1.08) * (1 - .12 * w)
    d = .30 + .2 * w

    def teeth():
        return hit(.08, touches(3, .006, .01, .0003), matter(900 * f, 6500 * f, 26, -2.0, (.013, .004), ((1350 * f, 6, .3), (2700 * f, 4, .3))))
    y = mix(d,
            (teeth(), 0, -2), (teeth(), rnd(.010, .015), -3),
            (hit(d, touches(4, .03, .03, .0015), matter(190 * f, 1300 * f, 50, -3.0, (.034, .012))), 0, -3),
            (grains(.17, lines(.17, (0, 700), (.17, 0)), 550, 3600, (1.6, 4.5), 1.3), .008, 0),
            (thump(.25, 165 * f, 82 * f, .02, .04 + .02 * w, .002, 2.0), .002, -8 + 3 * w))
    if w:
        y = mix(d, (y, 0, 0), (grains(.15, lines(.15, (0, 850), (.15, 0)), 380, 2800, (1.5, 4), 1.2), .085, -4), (teeth(), .088, -9))
    return room(press(y, 4), wet=-15)


def arrow(w):
    """A point, the thock of the shaft behind it, and the shaft shaking."""
    f = rnd(.94, 1.07) * (1 - .10 * w)
    d = .30 + .14 * w
    t = tt(.26)
    hz = rnd(41, 47)
    shake = sum(np.sin(2 * np.pi * h * f * t + rnd(0, 6)) * g for h, g in ((302, 1), (331, .8), (497, .4)))
    shake = shake * (.45 + .55 * np.sin(2 * np.pi * hz * t * (1 - .7 * t))) * np.exp(-t / (.045 + .015 * w))
    y = mix(d,
            (snap(.02, 2600, 13000, .0021), 0, -3),
            (hit(d, touches(3, .010, .012, .0005), matter(330 * f, 5200 * f, 60, -2.5, (.032 + .01 * w, .006), ((430 * f, 5, .2), (760 * f, 4, .25)))), 0, 0),
            (unit(band(white(.12), 900, 5200)) * ebb(.12, .006, .022, .25) * rough(.12, 120, .5), .0004, -2),
            (thump(.2, 210 * f, 108 * f, .012, .028 + .025 * w, .001, 2.0), 0, -9 + 4 * w),
            (shake, .004, -10 + 2 * w))
    return room(press(y, 4), wet=-15)


def bash(w):
    """A shield: boards with an iron boss on them."""
    f = rnd(.94, 1.07) * (1 - .10 * w)
    d = .40 + .24 * w
    y = mix(d,
            (hit(d, touches(4, .02, .02, .0011), matter(150 * f, 3400 * f, 80, -3.0, (.075 + .02 * w, .010), ((262 * f, 6, .25), (520 * f, 4, .25)))), 0, 0),
            (hit(d, touches(3, .015, .02, .0003), matter(1000 * f, 7500, 34, -2.0, (.11 + .05 * w, .035))), 0, -4 + 2 * w),
            (snap(.05, 900, 6500, .0045), 0, -4),
            (thump(.4, 165 * f, 66 * f, .02, .05 + .03 * w, .0015, 2.2), 0, -5 + 2 * w))
    return room(press(y, 4), wet=-14)


# ================================================================================================ the weight under it
def body_light():
    f = rnd(.94, 1.06)
    y = mix(.22, (thump(.2, 225 * f, 112 * f, .012, .030, .001, 2.0), 0, 0), (hit(.2, touches(3, .02, .02, .002), matter(170 * f, 1100 * f, 40, -4, (.03, .010))), 0, -4))
    return room(press(y, 3), wet=-19)


def body_heavy():
    """A heavy blow's low end, with enough above 150 Hz that a small loudspeaker still says heavy."""
    f = rnd(.94, 1.06)
    y = mix(.58,
            (thump(.55, 165 * f, 47 * f, .030, .115, .0015, 2.8), 0, 0),
            (hit(.5, touches(5, .06, .05, .003), matter(80 * f, 900 * f, 60, -3.5, (.10, .020))), 0, -2),
            (unit(band(white(.4), 130, 1200)) * ebb(.4, .020, .08, .25) * rough(.4, 60, .6), 0, -5),
            (snap(.05, 1200, 6000, .0035), 0, -11),
            (air(.45, lines(.45, (0, 330), (.45, 130)), .7, fall(.45, .10, .012)), .01, -9))
    return room(press(y, 3), wet=-15)


def crit():
    """The crack and the ring that say critical: over the blow, 2 to 6 kHz where nothing else of a blow stays."""
    f = rnd(.995, 1.005)
    hs, lv, ta = [], [], []
    for nm, l, d in (("D7", 0, .18), ("A7", -3, .14), ("F7", -7, .15)):
        h = note(nm) * f
        hs += [h * .9975, h * 1.0021]
        lv += [l - 5, l - 6]
        ta += [d, d * .8]
    y = mix(.62,
            (snap(.03, 1800, 15000, .0022), 0, -4), (unit(band(white(.12), 900, 6500)) * ebb(.12, .006, .025, .25) * rough(.12, 130, .5), 0, -2),
            (snap(.03, 2500, 12000, .0030), rnd(.018, .024), -8),
            (strike(.6, hs, lv, ta, .0001), 0, 0), (hit(.4, touches(3, .02, .02, .0002), matter(2300, 11000, 22, -1, (.13, .05))), 0, -4))
    return room(press(y, 3), wet=-13, long=.45)


def kill():
    """The last blow: a deep one that opens under it, and the air going out."""
    f = rnd(.97, 1.03)
    y = mix(.80,
            (thump(.8, 128 * f, 36 * f, .045, .20, .002, 3.2), 0, 0),
            (hit(.8, touches(6, .08, .07, .003), matter(60 * f, 1000 * f, 80, -3.5, (.20, .030))), 0, -2),
            (air(.6, lines(.6, (0, 560), (.12, 300), (.6, 120)), .8, fall(.6, .11, .004) * rough(.6, 40, .4)), 0, -3),
            (unit(band(white(.2), 300, 3200)) * ebb(.2, .012, .05, .25) * rough(.2, 90, .5), 0, -5),
            (air(.6, lines(.6, (0, 1500), (.6, 430)), .45, lines(.6, (0, 0), (.09, 1), (.6, 0), bend=1.6)), .02, -9))
    return room(press(y, 3), wet=-13, long=.5)


# ================================================================================================ feet and bodies
def run(w):
    """A dash: three or four steps on earth, closer together as it nears, cloth about them. w: a large thing's."""
    y = np.zeros(n_(.62))
    at, gap = 0.0, rnd(.150, .165) + .02 * w
    for i in range(4 - w):
        f = rnd(.9, 1.1) * (1 - .25 * w)
        step = mix(.16, (thump(.14, 150 * f, 72 * f, .012, .022 + .014 * w, .003, 1.8), 0, -4 + 2 * w),
                   (hit(.15, touches(5, .035, .025, .0018), matter(150 * f, 2100 * f, 50, -3, (.028, .008))), 0, 0),
                   (unit(band(white(.12), 500 * f, 4200)) * ebb(.12, .010, .03, .3, .002) * rough(.12, 120, .7), .002, -5))
        put(y, step, at, db(-5 + 1.7 * i))
        at += gap
        gap *= .90
    y = mix(.62, (y, 0, 0), (air(.62, 900, .8, (.35 + .65 * np.abs(wander(.62, 9))) * lines(.62, (0, 0), (.1, 1), (.5, 1), (.62, 0))), 0, -13))
    return room(press(y, 3), wet=-19)


def down():
    """A body goes down: the weight, then the rest of it."""
    f = rnd(.93, 1.07)

    def fall_on(g, soft):
        return mix(.34, (thump(.3, 132 * f * g, 58 * f * g, .02, .055, .004, 2.0), 0, -2),
                   (hit(.32, touches(6, .05, .04, .0025), matter(110 * f * g, 1700 * f, 70, -3.5, (.05, .012))), 0, 0),
                   (unit(band(white(.3), 300, 2600)) * ebb(.3, .02, .06, .3, .003) * rough(.3, 60, .6), 0, -5 - soft))
    y = mix(.62, (fall_on(1, 0), 0, 0), (fall_on(1.2, 2), rnd(.11, .15), -6), (air(.4, 700, .8, lines(.4, (0, 0), (.03, 1), (.4, 0), bend=1.8)), 0, -10))
    return room(press(y, 3), wet=-17)


def loose(w):
    """A bow lets go: the string, the limbs, and the arrow leaving."""
    f = rnd(.95, 1.06) * (1 - .06 * w)
    k = .17 + .06 * w
    y = mix(.30 + .1 * w,
            (snap(.03, 1900, 8500, .0026), 0, -3),
            (string(174.6 * f, .3, .045 + .02 * w, .46, 1.5), 0, -2),
            (strike(.15, [390 * f, 640 * f, 1010 * f], [0, -4, -9], [.016, .011, .007], .0004, .03), 0, -5),
            (air(k, lines(k, (0, 5600), (k, 2100)), .45, fall(k, .042, .004)), .004, 0),
            (thump(.15, 150 * f, 88 * f, .01, .028, .001, 1.8), 0, -10))
    return room(y, wet=-19)


# ================================================================================================ the elements
def _gather(d):
    """How a cast swells: slowly, then all at once, and it is let go at 86 parts in a hundred of its length."""
    top = d * .86
    t = tt(d)
    up = np.clip(t / top, 0, 1)
    return top, up, up ** 2.1 * np.clip((d - t) / (d - top), 0, 1) ** 1.2


def cast_fire(d):
    top, up, e = _gather(d)
    lick = .62 + .38 * wander(d, 19)
    y = mix(d,
            (air(d, 240 + 780 * up ** 1.5, .75, e * lick), 0, 0),
            (air(d, 95 + 70 * up, .5, e), 0, -8),
            (air(d, 2600 + 2200 * up, .55, e ** 1.6 * (.5 + .5 * wander(d, 33))), 0, -9),
            (grains(d, 14 + 150 * up ** 2, 1400, 8500, (2, 7), 2.6) * np.clip(e * 3, 0, 1), 0, -7))
    return room(y, wet=-18)


def fly_fire():
    d = rnd(.32, .36)
    e = lines(d, (0, 0), (.022, 1), (.12, .62), (d, 0), bend=1.25)
    y = mix(d,
            (air(d, lines(d, (0, 700), (.03, 1500), (d, 520)), .7, e * (.7 + .3 * wander(d, 24))), 0, 0),
            (air(d, 130, .5, e), 0, -7), (snap(.06, 900, 5000, .008, .002), .004, -7),
            (grains(d, 90, 1600, 8000, (2, 7), 2.4) * e, 0, -9))
    return room(y, wet=-18)


def land_fire(w):
    """It bursts: a crack, a ball of flame that opens and sinks, embers."""
    d = .50 + .34 * w
    f = rnd(.94, 1.07) * (1 - .10 * w)
    e = ebb(d, .040 + .02 * w, .12 + .07 * w, .4, .002)
    y = mix(d,
            (snap(.04, 1400, 9500, .0035), 0, -7),
            (air(d, lines(d, (0, 2100 * f), (.05, 1000 * f), (d, 270 * f)), .95, e * rough(d, 55, .45), grain=512), 0, 0),
            (unit(band(white(d), 500, 5200)) * ebb(d, .012, .05, .3) * rough(d, 100, .6), 0, -4),
            (thump(d, 172 * f, 52 * f, .030, .070 + .055 * w, .0015, 2.4), 0, -4 + w),
            (air(d, lines(d, (0, 420), (d, 170)), .6, lines(d, (0, 0), (.05, 1), (d, 0), bend=1.7) * (.55 + .45 * wander(d, 17))), .01, -7 + 2 * w),
            (grains(d, lines(d, (0, 60), (.07, 190), (d, 10)), 1700, 9500, (2, 7), 2.0), .01, -7 + 2 * w))
    return room(press(y, 3), wet=-14, long=.45)


def cast_ice(d):
    top, up, e = _gather(d)
    y = mix(d,
            (air(d, 2300 + 3300 * up, .24, e ** 1.3), 0, -3),
            (grains(d, 30 + 300 * up ** 1.6, 2300, 9800, (9, 28), 2.1) * np.clip(e * 2.5, 0, 1), 0, 0),
            (whistle(d, note("D6") * (1 + .02 * up), .004, 9, .1, e ** 1.6), 0, -9),
            (whistle(d, note("A6") * (1 + .02 * up), .004, 9, .1, e ** 1.8), 0, -11),
            (whistle(d, note("F7") * (1 + .02 * up), .004, 9, .1, e ** 2.2), 0, -16),
            (air(d, 330 + 160 * up, .5, e), 0, -12))
    return room(y, wet=-15)


def fly_ice():
    d = rnd(.28, .32)
    e = lines(d, (0, 0), (.014, 1), (.10, .55), (d, 0), bend=1.2)
    y = mix(d,
            (air(d, lines(d, (0, 6200), (d, 2900)), .32, e), 0, 0), (air(d, lines(d, (0, 1500), (d, 800)), .4, e), 0, -7),
            (glass(note("A6"), d, .08), 0, -8), (grains(d, 130, 3200, 10000, (9, 26), 2.2) * e, 0, -6))
    return room(y, wet=-16)


def land_ice(w):
    """It breaks: two cracks, the lump, then splinters that ring as they go."""
    d = .46 + .30 * w
    f = rnd(.93, 1.08) * (1 - .10 * w)
    y = mix(d,
            (snap(.03, 2300, 14000, .0025), 0, -5), (snap(.03, 1500, 9000, .0035), rnd(.010, .015), -6),
            (hit(d, touches(6 + 3 * w, .05 + .02 * w, .035, .0005), matter(420 * f, 5200 * f, 90, -1.5, (.034, .012), ((880 * f, 4, .3), (1450 * f, 5, .3)))), 0, 0),
            (hit(d, touches(4 + 2 * w, .06, .05, .0001), matter(2300 * f, 11500, 40, -.5, (.09 + .05 * w, .035))), .001, -3),
            (unit(band(white(d), 1500, 9000)) * ebb(d, .010, .06 + .03 * w, .25) * rough(d, 130, .7), 0, -3),
            (grains(d, lines(d, (0, 60), (.025, 260), (d * .55, 80), (d, 5)), 2700, 11000, (10, 30), 1.8), .006, -4),
            (thump(.3, 205 * f, 88 * f, .013, .034 + .035 * w, .001, 2.2), 0, -7 + 3 * w))
    return room(press(y, 4), wet=-13, long=.45)


def _bent(f, ratio, index, dur):
    """One tone leaning on another: the sound of a thing that is not quite there."""
    p = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(p + index * np.sin(ratio * p))


def cast_arcane(d):
    top, up, e = _gather(d)
    beat = .5 + .5 * np.sin(2 * np.pi * np.cumsum(7 + 17 * up) / SR)
    y = mix(d,
            (sum(_bent(note(nm) * (.5 + .5 * up ** .8), 1.414, 1.6 * up, d) for nm in ("D4", "A4", "D5")) * e * (.55 + .45 * beat), 0, 0),
            (_bent(note("F6") * (.5 + .5 * up), 2.0, .8, d) * e ** 1.8, 0, -10),
            (air(d, 1500 + 2600 * up, .28, e ** 1.3 * (.6 + .4 * beat)), 0, -5),
            (grains(d, 10 + 90 * up, 3000, 9000, (12, 34), 2.4) * np.clip(e * 2, 0, 1), 0, -9))
    return room(y, wet=-14, long=.45)


def fly_arcane():
    d = rnd(.30, .34)
    e = lines(d, (0, 0), (.018, 1), (.13, .6), (d, 0), bend=1.2)
    y = mix(d,
            (_bent(lines(d, (0, note("A5")), (.05, note("D5")), (d, note("A4"))), 1.414, 1.8 * e, d) * e, 0, 0),
            (air(d, lines(d, (0, 2600), (d, 1100)), .4, e), 0, -3),
            (grains(d, 70, 3000, 9000, (12, 34), 2.4) * e, 0, -9))
    return room(y, wet=-15, long=.45)


def land_arcane(w):
    """A bright bolt that folds in on itself: a snap, a note thrown down two octaves, glass left in the air."""
    d = .46 + .34 * w
    k = .17 + .08 * w
    drop = lines(d, (0, note("A6")), (.045 + .02 * w, note("A4")), (k, note("D4")), (d, note("D4")))
    e = fall(d, .058 + .04 * w, .001)
    y = mix(d,
            (snap(.04, 1300, 10000, .0033), 0, -5),
            (_bent(drop, 2.01, 5.5 * fall(d, .045, .0005), d) * e, 0, 0),
            (glass(note("D6"), d, .13 + .09 * w, -30), .004, -6), (glass(note("A6"), d, .10 + .07 * w, -30), .012, -9),
            (thump(d, 190, 73, .022, .055 + .05 * w, .001, 2.4), 0, -4 + w),
            (air(d, lines(d, (0, 2600), (d, 800)), .5, fall(d, .05 + .03 * w, .002)), 0, -5),
            (grains(d, lines(d, (0, 90), (d, 6)), 3200, 10000, (12, 34), 2.4), .01, -10))
    return room(y, wet=-14, long=.5)


def cast_earth(d):
    top, up, e = _gather(d)
    y = mix(d,
            (air(d, 62 + 34 * up, .45, e * (.7 + .3 * wander(d, 13))), 0, -3),
            (grains(d, 60 + 190 * up, 170, 1500, (1.5, 4), 1.9) * np.clip(e * 2.4, 0, 1), 0, 0),
            (air(d, 380 + 260 * up, .55, e * (.5 + .5 * wander(d, 29))), 0, -5),
            (grains(d, 20 + 120 * up, 1500, 5200, (1.5, 4), 2.4) * np.clip(e * 2, 0, 1), 0, -8))
    return room(warm(y, 1.8), wet=-18)


def fly_earth():
    d = rnd(.36, .42)
    e = lines(d, (0, 0), (.02, 1), (.16, .7), (d, 0), bend=1.1)
    y = mix(d,
            (air(d, lines(d, (0, 420), (d, 230)), .6, e), 0, 0), (air(d, 90, .4, e * (.6 + .4 * wander(d, 22))), 0, -5),
            (grains(d, 150, 200, 1900, (1.5, 4), 1.8) * e, 0, -1), (snap(.08, 300, 2400, .012, .002), 0, -5))
    return room(y, wet=-18)


def land_earth(w):
    """Rock: the ground takes it, the lump breaks, and a moment later the pieces come down."""
    d = .66 + .36 * w
    f = rnd(.93, 1.07) * (1 - .08 * w)
    y = mix(d,
            (thump(d, 150 * f, 43 * f, .03, .085 + .05 * w, .0015, 2.8), 0, -2),
            (hit(d, touches(9 + 4 * w, .07 + .03 * w, .05, .0012), matter(170 * f, 3200 * f, 100, -3.0, (.040, .008), ((360 * f, 4, .4), (900 * f, 3, .4)))), 0, 0),
            (unit(band(white(d), 260 * f, 2600 * f)) * ebb(d, .015 + .006 * w, .07 + .03 * w, .25) * rough(d, 70, .75), 0, -1), (snap(.04, 2000, 8000, .003), 0, -8),
            (grains(d, lines(d, (0, 200), (.09, 140), (.22, 60), (.30, 230), (.46, 80), (d, 4)), 260, 3800, (1.5, 5), 1.7), .004, -1),
            (air(d, lines(d, (0, 480), (d, 200)), .7, fall(d, .10 + .06 * w, .008)), .004, -7))
    return room(press(y, 3), wet=-14, long=.45)


def cast_wind(d):
    top, up, e = _gather(d)
    gust = .72 + .28 * wander(d, 11)
    y = mix(d,
            (air(d, 330 + 950 * up ** 1.3, .5, e * gust), 0, 0), (whistle(d, 520 + 620 * up ** 1.3, .05, 30, .4, e ** 1.4), 0, -8),
            (air(d, 2300 + 2100 * up, .5, e ** 1.5 * gust), 0, -7))
    return room(y, wet=-18)


def fly_wind():
    d = rnd(.30, .34)
    e = lines(d, (0, 0), (.03, 1), (.13, .6), (d, 0), bend=1.2)
    y = mix(d, (air(d, lines(d, (0, 900), (.04, 1900), (d, 750)), .5, e), 0, 0), (air(d, 4600, .5, e ** 1.5), 0, -7),
            (whistle(d, lines(d, (0, 900), (.04, 1500), (d, 700)), .05, 40, .4, e), 0, -9))
    return room(y, wet=-18)


def land_wind(w):
    """A wall of air: a slap, then it turns round what it hit and is gone."""
    d = .48 + .28 * w
    t = tt(d)
    turn = .55 + .45 * np.cos(2 * np.pi * np.cumsum(np.maximum(5, 13 - 14 * t)) / SR)
    e = fall(d, .085 + .05 * w, .002)
    y = mix(d,
            (unit(band(white(.16), 420, 5600)) * ebb(.16, .008 + .003 * w, .035, .25) * rough(.16, 110, .5), 0, -2),
            (air(d, lines(d, (0, 2100), (.08, 1100), (d, 420)), .55, e * turn, grain=512), 0, 0),
            (air(d, lines(d, (0, 5200), (d, 2400)), .5, e ** 1.3 * turn), 0, -6),
            (hit(d, touches(4, .04, .03, .002), matter(120, 900, 40, -3, (.04, .012))), 0, -6 + w),
            (thump(d, 165, 68, .02, .05 + .035 * w, .002, 2.0), 0, -6 + 2 * w),
            (whistle(d, lines(d, (0, 1300), (d, 560)), .06, 30, .4, e * turn), 0, -9))
    return room(press(y, 3), wet=-15)


def cast_light(d):
    top, up, e = _gather(d)
    y = mix(d,
            (voice(note("D4"), d, d * .7, d * .14) + voice(note("A4"), d, d * .7, d * .14), 0, 0),
            (whistle(d, note("D6"), .002, 6, .1, e ** 1.3), 0, -6), (whistle(d, note("A6"), .002, 6, .1, e ** 1.7), 0, -9),
            (air(d, 3400 + 2400 * up, .5, e ** 1.5), 0, -9),
            (grains(d, 8 + 40 * up, 3500, 9000, (16, 40), 2.2) * np.clip(e * 2, 0, 1), 0, -9))
    return room(y * (.35 + .65 * up), wet=-13, long=.55)


def fly_light():
    y = mix(.42, (glass(note("A5"), .4, .10), 0, 0), (glass(note("D6"), .36, .12), .055, -1), (glass(note("A6"), .3, .10), .105, -5),
            (air(.3, lines(.3, (0, 3000), (.3, 5200)), .4, lines(.3, (0, 0), (.05, 1), (.3, 0))), 0, -9))
    return room(y, wet=-13, long=.55)


def land_light(w):
    """Light that hurts: a clean bell struck hard, with a blow under it."""
    d = .66 + .34 * w
    y = mix(d,
            (snap(.04, 2200, 12000, .0028), 0, -7),
            (chime(note("D6"), d, .17 + .10 * w, -40), 0, 0), (chime(note("A6"), d, .12 + .07 * w, -40), .006, -5),
            (chime(note("F6"), d, .16 + .10 * w, -40), .014, -7 if w else -30),
            (thump(d, 180, 78, .02, .05 + .035 * w, .0015, 2.2), 0, -5 + 2 * w),
            (snap(.1, 500, 3200, .012), 0, -5),
            (air(d, 5200, .5, fall(d, .10 + .05 * w, .004)), 0, -9))
    return room(y, wet=-13, long=.55)


# ================================================================================================ what is left on a unit
def burn_on():
    d = .46
    e = lines(d, (0, 0), (.010, 1), (.10, .55), (d, 0), bend=1.3)
    y = mix(d, (air(d, lines(d, (0, 600), (.05, 2000), (d, 720)), .65, e * (.7 + .3 * wander(d, 26))), 0, 0),
            (snap(.04, 1500, 8000, .004), 0, -8), (thump(.2, 150, 78, .02, .05, .004), 0, -8),
            (grains(d, lines(d, (0, 150), (d, 20)), 1700, 9000, (2, 7), 2.5), .01, -5))
    return room(y, wet=-18)


def burn_tick():
    d = .24
    e = lines(d, (0, 0), (.008, 1), (.07, .45), (d, 0), bend=1.3)
    y = mix(d, (air(d, lines(d, (0, 900), (.03, 2300), (d, 900)), .6, e), 0, 0), (grains(d, 170, 1900, 9000, (2, 7), 2.3) * e, 0, -3),
            (thump(.15, 170, 92, .015, .03, .003), 0, -10))
    return room(y, wet=-19)


def burn_off():
    """Put out: a hiss that thins."""
    d = .42
    y = mix(d, (air(d, lines(d, (0, 4200), (d, 6800)), .5, fall(d, .10, .006)), 0, 0), (air(d, 900, .6, fall(d, .05, .005)), 0, -8))
    return room(y, wet=-18)


def chill_on():
    """Frost closes: small cracks that quicken and stop, and two cold notes going down."""
    d = .58
    y = mix(d, (grains(d, lines(d, (0, 90), (.24, 420), (.27, 40), (d, 4)), 2500, 9800, (6, 22), 1.9), 0, 0),
            (glass(note("C7"), .5, .13), 0, -6), (glass(note("A6"), .45, .18), .10, -4), (glass(note("F6"), .36, .16), .20, -6),
            (air(d, lines(d, (0, 5200), (d, 2600)), .3, lines(d, (0, 0), (.02, .8), (.24, 1), (d, 0), bend=1.4)), 0, -8))
    return room(y, wet=-14, long=.5)


def chill_off():
    """It thaws: three drops, a tinkle."""
    def drop(f):
        t = tt(.09)
        return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * (t / .09) ** 1.6)) / SR) * np.exp(-t / .016) * np.clip(t / .001, 0, 1)
    y = mix(.42, (drop(rnd(760, 880)), 0, 0), (drop(rnd(1040, 1180)), rnd(.10, .12), -3), (drop(rnd(620, 700)), rnd(.21, .24), -4),
            (glass(note("D7"), .3, .06), .015, -11))
    return room(y, wet=-15)


def stagger_on():
    """Knocked off its feet: a hollow blow, then the head goes round and slows down."""
    d = .62
    t = tt(d)
    wob = .5 + .5 * np.cos(2 * np.pi * np.cumsum(lines(d, (0, 12), (d, 4.5))) / SR)
    ring = np.sin(2 * np.pi * note("F4") * t) + .7 * np.sin(2 * np.pi * note("F4") * 1.018 * t) + .35 * np.sin(2 * np.pi * note("C5") * t)
    y = mix(d, (hit(.4, touches(4, .02, .02, .0012), matter(200, 2400, 50, -3, (.055, .010), ((231, 6, .2), (540, 4, .25)))), 0, 0),
            (thump(.3, 170, 70, .02, .06, .0015, 2.2), 0, -5), (snap(.05, 900, 5000, .005), 0, -6),
            (ring * wob * np.exp(-t / .20) * np.clip(t / .02, 0, 1), .02, -5))
    return room(press(y, 3), wet=-15)


def stagger_off():
    """The feet are found again: one boot, set down."""
    y = mix(.2, (thump(.18, 165, 84, .012, .03, .002, 2.0), 0, 0), (snap(.06, 300, 2400, .009, .001), 0, -2),
            (thump(.12, 190, 100, .01, .02, .002), .062, -8))
    return room(y, wet=-20)


def buffet_on():
    """Thrown about by wind: a slap, and cloth beating in it."""
    d = .55
    t = tt(d)
    flap = np.maximum(0, np.sin(2 * np.pi * np.cumsum(lines(d, (0, 19), (d, 11))) / SR)) ** 1.6
    y = mix(d, (air(d, lines(d, (0, 700), (.06, 1500), (d, 520)), .55, lines(d, (0, 0), (.012, 1), (.14, .6), (d, 0), bend=1.2)), 0, 0),
            (air(d, 780, .8, (.15 + .85 * flap) * fall(d, .17, .012)), .02, -2), (snap(.08, 500, 4200, .009, .001), 0, -4),
            (whistle(d, lines(d, (0, 900), (.1, 1300), (d, 600)), .05, 26, .4, fall(d, .14, .02)), 0, -9))
    return room(y, wet=-18)


def buffet_off():
    d = .36
    y = mix(d, (air(d, lines(d, (0, 1300), (d, 380)), .5, lines(d, (0, 0), (.02, 1), (d, 0), bend=1.6)), 0, 0))
    return room(y, wet=-18)


def dazzle_on():
    """A flash in the eyes: white for an instant, then a high ring that shakes and fades."""
    d = .66
    t = tt(d)
    shake = .6 + .4 * np.sin(2 * np.pi * np.cumsum(lines(d, (0, 17), (d, 9))) / SR)
    tones = sum(np.sin(2 * np.pi * note(nm) * r * t) * g for nm, g in (("D7", 1.0), ("F7", .6), ("A7", .5)) for r in (.997, 1.004))
    y = mix(d, (snap(.05, 3000, 14000, .006), 0, -3), (tones * shake * fall(d, .17, .004), 0, 0),
            (air(d, 6500, .5, fall(d, .10, .004)), 0, -7), (thump(.15, 200, 110, .01, .03, .0015), 0, -9))
    return room(y, wet=-14, long=.5)


def dazzle_off():
    """The eyes clear: the ring runs backwards to a point."""
    d = .30
    e = lines(d, (0, 0), (.25, 1), (d, 0), bend=2.0)
    t = tt(d)
    y = mix(d, (sum(np.sin(2 * np.pi * note(nm) * t) for nm in ("D6", "A6")) * e, 0, 0), (air(d, lines(d, (0, 2400), (d, 6000)), .4, e), 0, -6))
    return room(y, wet=-15)


def numb_on():
    """All feeling goes: a low buzz with wool over it, sinking."""
    d = .56
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(lines(d, (0, 131), (d, 82))) / SR
    buzz = sum(np.sin(h * ph) / h ** .8 for h in range(1, 9))
    am = .45 + .55 * np.abs(np.sin(np.pi * np.cumsum(lines(d, (0, 34), (d, 13))) / SR))
    y = mix(d, (low(buzz * am * fall(d, .20, .006), 620, 2), 0, 0), (snap(.08, 250, 1600, .012, .001), 0, -4),
            (thump(.25, 150, 62, .02, .06, .002, 2.0), 0, -5), (air(d, lines(d, (0, 900), (d, 220)), .6, fall(d, .15, .01)), 0, -7))
    return room(y, wet=-19)


def numb_off():
    d = .28
    ph = 2 * np.pi * np.cumsum(lines(d, (0, 98), (d, 196))) / SR
    y = mix(d, (low(sum(np.sin(h * ph) / h for h in range(1, 7)) * lines(d, (0, 0), (.2, 1), (d, 0), bend=1.5), 900, 1), 0, 0),
            (snap(.03, 1200, 5000, .003), .23, -9))
    return room(y, wet=-19)


# ================================================================================================ shields, guards, mending
def shield_up():
    """A wall of light comes up round a unit: it rises, closes, hums a moment."""
    d = .72
    t = tt(d)
    e = lines(d, (0, 0), (.10, 1), (.30, .5), (d, 0), bend=1.4)
    lift = 1 - .06 * np.exp(-t / .05)
    y = mix(d, (sum(np.sin(2 * np.pi * np.cumsum(note(nm) * r * lift) / SR) * g for nm, g in (("D5", 1.0), ("A5", .7), ("D6", .35)) for r in (.998, 1.003)) * e, 0, 0),
            (glass(note("D6"), .5, .14), .085, -6), (glass(note("A6"), .4, .12), .10, -9),
            (air(d, lines(d, (0, 1200), (.12, 4600), (d, 3000)), .5, e), 0, -5), (thump(.3, 120, 74, .03, .08, .01), .05, -9))
    return room(y, wet=-14, long=.5)


def shield_hit():
    """The blow meets the wall: a hard bright knock, and the wall sings."""
    f = rnd(.98, 1.02)
    y = mix(.44, (snap(.03, 2200, 12000, .0024), 0, -5),
            (strike(.4, [note("A5") * f, note("A5") * f * 1.006, note("F6") * f, note("C7") * f, note("G7") * f], [-3, -4, -3, -6, -10], [.10, .09, .075, .05, .03], .0002, .004), 0, 0),
            (hit(.4, touches(3, .015, .02, .0004), matter(700 * f, 7500, 50, -1.5, (.05, .02))), 0, -1),
            (thump(.2, 215, 118, .012, .035, .001, 2.0), 0, -7), (air(.3, 3800, .4, fall(.3, .05, .003)), 0, -8))
    return room(press(y, 4), wet=-14, long=.45)


def shield_broken():
    """It goes: a crack, a sheet of glass coming down, its note falling away."""
    d = .95
    e = fall(d, .13, .001)
    y = mix(d, (snap(.05, 1500, 14000, .0045), 0, -5), (snap(.04, 2500, 12000, .003), .022, -8),
            (hit(d, touches(12, .16, .14, .0001), matter(1900, 11000, 60, -.8, (.13, .04))), 0, 0),
            (unit(band(white(d), 1400, 9500)) * ebb(d, .012, .10, .25) * rough(d, 110, .75), 0, -4),
            (grains(d, lines(d, (0, 60), (.04, 330), (.35, 90), (d, 4)), 2300, 11000, (10, 32), 1.8), .004, -2),
            (np.sin(2 * np.pi * np.cumsum(lines(d, (0, note("A5")), (.22, note("D4")), (d, note("D4")))) / SR) * e, 0, -6),
            (thump(.4, 190, 60, .02, .08, .001, 2.4), 0, -6))
    return room(press(y, 4), wet=-13, long=.5)


def guard():
    """The arm comes round and the shield is set: cloth, then boards and iron, held."""
    f = rnd(.95, 1.05)
    k = .055
    y = mix(.40, (air(k, 850, .7, lines(k, (0, 0), (.035, 1), (k, 0))), 0, -8),
            (hit(.34, touches(4, .03, .025, .0010), matter(180 * f, 2900 * f, 70, -3.0, (.055, .010), ((311 * f, 5, .25), (560 * f, 4, .3)))), .030, 0),
            (thump(.2, 172 * f, 96 * f, .012, .035, .0015, 2.0), .030, -5), (snap(.04, 900, 4200, .005), .030, -5),
            (hit(.34, touches(3, .02, .02, .0003), matter(1300 * f, 6500, 24, -2, (.08, .03))), .030, -8))
    return room(press(y, 4), wet=-16)


def _soft(f, dur, tau, rise=.014):
    t = tt(dur)
    y = np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t) * np.exp(-t / (tau * .6)) + .07 * np.sin(6 * np.pi * f * t) * np.exp(-t / (tau * .3))
    return y * np.exp(-t / tau) * (1 - np.exp(-t / rise))


def heal():
    """Three warm notes going up, each let in softly: nothing in it strikes."""
    y = mix(.80, (_soft(note("D5"), .6, .20), 0, -2), (_soft(note("F5"), .55, .20), .085, -1), (_soft(note("A5"), .6, .24), .170, 0),
            (glass(note("A6"), .4, .10, -40), .180, -13), (air(.7, lines(.7, (0, 1800), (.7, 4200)), .5, lines(.7, (0, 0), (.2, 1), (.7, 0), bend=1.4)), 0, -13))
    return room(y, wet=-13, long=.6)


def heal_big():
    d = 1.55
    y = mix(d, (_soft(note("D4"), 1.3, .5, .05), 0, -6), (_soft(note("D5"), 1.0, .28), 0, -3), (_soft(note("F5"), 1.0, .28), .09, -2),
            (_soft(note("A5"), 1.0, .30), .18, -1), (_soft(note("D6"), 1.1, .36), .28, 0),
            (voice(note("D4"), 1.3, .3, .7) + voice(note("A4"), 1.3, .3, .7), .05, -7), (glass(note("A6"), .8, .2, -40), .30, -12),
            (air(1.2, lines(1.2, (0, 1800), (.4, 4600), (1.2, 3000)), .5, lines(1.2, (0, 0), (.35, 1), (1.2, 0), bend=1.4)), 0, -13))
    return room(y, wet=-12, long=.7)


def boost():
    """A cry that lifts the band: a drum, and two notes on a horn, the second held."""
    y = mix(1.0, (drum(98, .5, .11, -12), 0, -4), (horn(note("D4"), .17, .02, .08, .8) + .6 * horn(note("A3"), .17, .02, .08, .8), .0, -4),
            (horn(note("A4"), .62, .03, .40, .9) + .6 * horn(note("D4"), .62, .03, .40, .9), .155, 0), (drum(73.4, .6, .14, -14), .155, -5),
            (air(.6, lines(.6, (0, 1100), (.6, 2600)), .5, lines(.6, (0, 0), (.2, 1), (.6, 0), bend=1.4)), .1, -12))
    return room(y, wet=-14, long=.6)


def mark():
    """This one: two quick taps on wood, the second higher, and it is pointed out."""
    def tap(f):
        return mix(.16, (hit(.16, touches(2, .004, .006, .0005), matter(f, f * 9, 24, -4, (.05, .008), ((f, 9, .08), (f * 2.7, 4, .1)))), 0, 0), (snap(.02, 1500, 7000, .0015), 0, -8))
    y = mix(.42, (tap(note("D4")), 0, -2), (tap(note("A4")), .085, 0), (glass(note("D6"), .3, .07, -40), .087, -12))
    return room(press(y, 4), wet=-16)


# ================================================================================================ the die
def _knock(f, soft=0.0):
    """One touch of a small hard die on a board."""
    return mix(.14, (hit(.05, touches(2, .003, .004, .00012), matter(2400 * f, 9500, 14, -1.5, (.0055, .0022), ((2650 * f, 6, .12), (3820 * f, 4, .12)))), 0, -4 - soft),
               (hit(.14, touches(2, .004, .006, .0006), matter(270 * f, 2300 * f, 26, -2.5, (.036, .008), ((292 * f, 5, .12), (474 * f, 7, .12), (763 * f, 4, .15)))), 0, 0),
               (snap(.02, 2500, 10000, .0011), 0, -8 - soft))


def die_roll():
    """The d20 shaken in a closed hand, on its way to the table: it ends as the die leaves the hand."""
    d = .24
    y = np.zeros(n_(d))
    at = 0.0
    while at < d - .06:
        put(y, _knock(rnd(.72, .92), soft=4), at, db(-8 + 26 * at + rnd(-2, 1)))
        at += rnd(.026, .044)
    y = mix(d, (y, 0, 0), (air(d, lines(d, (0, 700), (d, 1500)), .7, lines(d, (0, .3), (.18, 1), (d, 0))), 0, -9))
    return room(press(low(y, 5200), 6), wet=-22)


def die():
    """It lands on the table: one loud knock, three bounces closer and fainter, then it tips over and lies."""
    y = np.zeros(n_(.60))
    at = 0.0
    for gap, lv in ((rnd(.112, .128), 0), (rnd(.078, .090), -7.5), (rnd(.052, .062), -13), (rnd(.074, .090), -18), (0, -22)):
        put(y, peak(_knock(rnd(.94, 1.07), soft=-lv / 5)), at, db(lv + rnd(-1, 1)))
        at += gap
    return room(press(y, 6), wet=-17)


def die_flip():
    """A die that lay is turned over with one finger: it spins, and lands on its other side."""
    d = .46
    t = tt(d)
    whirr = .35 + .65 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(lines(d, (0, 46), (.24, 30), (d, 30))) / SR))
    e = lines(d, (0, 0), (.012, 1), (.20, .55), (.25, 0), (d, 0))
    y = mix(d, (_knock(1.12, 2), 0, -6), (air(d, lines(d, (0, 1700), (.12, 3300), (.25, 2300), (d, 2300)), .45, e * whirr), .004, -3),
            (_knock(.98), .245, 0), (_knock(1.05, 3), .335, -9), (tine(note("A5"), .2, .05), .247, -9))
    return room(press(y, 5), wet=-17)


def die_twenty():
    """The best a die can say: it rings. Three notes up, struck like small bells, and light over them."""
    y = mix(1.25, (chime(note("D6"), 1.1, .30, -22), 0, -3), (chime(note("A6"), 1.0, .28, -24), .060, -2), (chime(note("D7"), .9, .30, -26), .120, 0),
            (glass(note("F7"), .7, .16, -40), .122, -8), (snap(.03, 3000, 14000, .003), .120, -11),
            (air(.8, lines(.8, (0, 3000), (.2, 7500), (.8, 5000)), .45, lines(.8, (0, 0), (.14, 1), (.8, 0), bend=1.7)), 0, -12),
            (_soft(note("D4"), .8, .25), 0, -8))
    return room(y, wet=-13, long=.6)


def die_twenty_foe():
    """The same die, against you: the bells are low, two of them rub, and something falls under them."""
    d = 1.1
    y = mix(d, (chime(note("D4"), d, .34, -14), 0, 0), (chime(note("C4"), d, .32, -16), .050, -2), (chime(note("F4") * .5, d, .4, -30), .1, -4),
            (thump(d, 92, 41, .05, .22, .003, 2.6), 0, -4), (air(.8, lines(.8, (0, 700), (.8, 190)), .5, lines(.8, (0, 0), (.06, 1), (.8, 0), bend=1.6)), 0, -9))
    return room(y, wet=-14, long=.6)


def die_one():
    """The worst: the knock is dull, and a slack string goes down with it."""
    d = .62
    f = lines(d, (0, note("F3")), (.10, note("F3")), (.26, note("D3")), (d, note("D3") * .97))
    ph = 2 * np.pi * np.cumsum(f) / SR
    slack = sum(np.sin(h * ph) / h ** 1.1 * np.exp(-tt(d) * (2.5 + 2.2 * h)) for h in range(1, 12))
    y = mix(d, (strike(.2, [176, 288, 431], [0, -3, -8], [.05, .035, .02], .0015, .02), 0, 0), (slack * np.clip(tt(d) / .004, 0, 1), .02, 0),
            (snap(.05, 500, 2600, .006), 0, -6), (strike(.2, [150, 248, 402], [0, -3, -8], [.05, .035, .02], .0015, .02), .17, -7))
    return room(y, wet=-18)


# ================================================================================================ cards and the run's own moments
def card_deal():
    """A card leaves the pack and lies down."""
    k = rnd(.050, .062)
    y = mix(.15, (air(k, lines(k, (0, 2700), (k, 5600)), .5, lines(k, (0, 0), (k * .8, 1), (k, 0), bend=1.3)), 0, -3),
            (snap(.05, 1400 * rnd(.9, 1.1), 9000, .0032), k * .86, 0), (strike(.06, [430, 880, 1420], [0, -3, -6], [.010, .007, .005], .0005, .06), k * .86, -5),
            (snap(.05, 2600, 8000, .010), k * .86, -6))
    return room(y, wet=-22)


def card_turn():
    """A card is turned on its edge: the paper bends, then snaps flat."""
    k = rnd(.085, .10)
    y = mix(.2, (air(k, lines(k, (0, 2000), (k * .6, 4300), (k, 3300)), .5, lines(k, (0, 0), (k * .55, 1), (k, .15))), 0, -2),
            (grains(k, 240, 2200, 8500, (1.5, 4), 1.8), 0, -7), (snap(.05, 1800, 10000, .0028), k * .9, 0),
            (strike(.05, [610, 1190, 1980], [0, -3, -6], [.007, .005, .004], .0004, .06), k * .9, -6))
    return room(y, wet=-22)


def card_take():
    """This one: it is drawn off the table, tapped down, and says yes."""
    k = .075
    y = mix(.62, (air(k, lines(k, (0, 2200), (k, 4800)), .5, lines(k, (0, 0), (.055, 1), (k, 0))), 0, -9), (_knock(.8, 6), .062, -7),
            (tine(note("A5"), .5, .16), .066, -3), (tine(note("D6"), .5, .20), .135, 0), (glass(note("A6"), .35, .09, -40), .14, -12))
    return room(y, wet=-15)


def evolution():
    """
    The run's biggest moment, three seconds and a half. A blow; light runs up out of it for most of a second and is held back;
    then the whole of it opens at once, a chord with bells climbing over it, and is let go slowly.
    """
    d, go = 3.7, .92
    k = go + .06
    up = np.clip(tt(k) / go, 0, 1)
    e = up ** 2.4 * np.clip((k - tt(k)) / .06, 0, 1)
    lead = mix(k, (air(k, 500 + 5200 * up ** 1.5, .5, e), 0, -3),
               (sum(np.sin(2 * np.pi * np.cumsum(note(nm) * 2 ** (up ** 1.6 - 1)) / SR) for nm in ("D5", "A5", "D6")) * e * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(6 + 20 * up) / SR)), 0, 0),
               (grains(k, 10 + 240 * up ** 2, 3000, 10000, (14, 40), 2.0) * np.clip(e * 3, 0, 1), 0, -5))
    rest = d - go
    bloom = mix(rest,
                (drum(73.4, 1.4, .34), 0, -4), (thump(1.2, 120, 36.7, .05, .32, .002, 2.6), 0, -6),
                (snap(.06, 1800, 14000, .006), 0, -9),
                (sum(horn(note(nm), 1.9, .03, 1.5, .8) for nm in ("D3", "A3", "D4", "F4")), 0, -3),
                (sum(voice(note(nm), rest - .1, .10, rest - .5) for nm in ("D4", "A4", "D5", "F5")), 0, -1),
                (chime(note("D5"), 1.9, .5, -30), .00, -6), (chime(note("F5"), 1.8, .5, -30), .095, -6), (chime(note("A5"), 1.8, .55, -30), .185, -5),
                (chime(note("C6"), 1.7, .5, -30), .275, -6), (chime(note("D6"), 1.7, .6, -30), .370, -3), (chime(note("A6"), 1.5, .5, -30), .47, -9),
                (grains(rest, lines(rest, (0, 160), (.8, 60), (rest, 6)), 3200, 10500, (16, 44), 2.2), 0, -10),
                (air(rest, lines(rest, (0, 6500), (rest, 3600)), .5, fall(rest, .5, .01)), 0, -12))
    y = mix(d, (drum(73.4, .8, .20), 0, -8), (snap(.05, 1500, 9000, .005), 0, -14), (lead, 0, -6), (bloom, go, 0))
    return room(y, wet=-11, long=1.1, hi=6000)


def level():
    """A level: four steps up on plucked strings, the last one held, a drum under the first and the last."""
    y = mix(1.55, (drum(98, .5, .12), 0, -8), (string(note("D4"), .8, .30), 0, -4), (tine(note("D5"), .6, .22), 0, -3),
            (tine(note("F5"), .6, .22), .11, -3), (string(note("F4"), .8, .30), .11, -7), (tine(note("A5"), .6, .24), .22, -2), (string(note("A4"), .8, .3), .22, -7),
            (tine(note("D6"), 1.1, .42), .35, 0), (string(note("D5"), 1.1, .45), .35, -5), (string(note("A4"), 1.1, .45), .35, -8), (drum(73.4, .9, .2), .35, -6),
            (sum(horn(note(nm), .9, .03, .7, .55) for nm in ("D4", "F4", "A4")), .35, -7), (glass(note("A6"), .8, .2, -40), .36, -11))
    return room(y, wet=-13, long=.7)


def coin():
    """One coin on another: two touches, both ringing high."""
    f = rnd(.94, 1.07)

    def cling(g):
        return strike(.4, [3180 * f * g, 4710 * f * g, 6390 * f * g, 8870 * f * g, 11300 * f * g], [-4, 0, -2, -5, -9], [.075, .085, .06, .035, .02], .00005, .01)
    y = mix(.42, (cling(1), 0, 0), (snap(.01, 4000, 15000, .0009), 0, -6), (cling(rnd(1.06, 1.12)), rnd(.040, .056), -4))
    return room(y, wet=-19)


def won():
    """The fight is won: three short and a long, on horns with drums under them, and bells when it opens."""
    d = 3.5
    y = np.zeros(n_(d))
    beat = .155
    for i, (chord, at, k, lv) in enumerate(((("C4", "F4", "A4"), 0, .15, -5), (("C4", "F4", "A4"), beat, .13, -7), (("C4", "F4", "A4"), 2 * beat, .15, -5),
                                            (("F3", "C4", "F4", "A4", "C5"), 3 * beat + .02, 1.9, 0))):
        put(y, peak(sum(horn(note(nm), k, .022, .06 if k < 1 else 1.3, 1.0) for nm in chord)), at, db(lv))
        put(y, peak(drum(87.3 if k < 1 else 58, .9, .10 if k < 1 else .34)), at, db(lv - 1))
    go = 3 * beat + .02
    y = mix(d, (y, 0, 0), (snap(.4, 2500, 11000, .09, .002), go, -12), (sum(voice(note(nm), 2.4, .1, 1.7) for nm in ("F4", "A4", "C5")), go, -6),
             (chime(note("F5"), 2.0, .5, -30), go + .02, -9), (chime(note("A5"), 2.0, .5, -30), go + .17, -9), (chime(note("C6"), 1.9, .55, -30), go + .32, -8),
             (chime(note("F6"), 1.8, .6, -30), go + .49, -6), (string(note("F3"), 1.6, .7), go, -8))
    return room(y, wet=-11, long=1.0)


def lost():
    """The fight is lost: a slow drum, and voices stepping down onto it."""
    d = 3.6
    y = mix(d, (drum(55, 1.6, .40, -14), 0, -3), (sum(voice(note(nm), 1.15, .10, .5, (420, 900, 2300)) for nm in ("D3", "A3", "F4")), 0, 0),
            (drum(55, 1.4, .36, -14), .95, -5), (sum(voice(note(nm), 1.10, .12, .5, (420, 900, 2300)) for nm in ("C3", "G3", "D4")), .95, -1),
            (drum(49, 1.6, .5, -14), 1.90, -4), (sum(voice(note(nm), 1.65, .14, 1.2, (400, 800, 2200)) for nm in ("A2", "D3", "A3")), 1.90, 0),
            (chime(note("F4"), 1.6, .5, -40), .04, -8), (chime(note("D4"), 1.6, .6, -40), .99, -9), (chime(note("D3"), 1.6, .8, -40), 1.94, -8))
    return room(y, wet=-11, long=1.1, hi=3200)


def omen():
    """The boss does a thing that must be answered: one deep bell, struck once, and then nothing."""
    d = 2.1
    y = mix(d, (chime(note("D3"), d, .75, -20), 0, 0), (chime(note("D3") * 1.006, d, .7, -40), 0, -7), (thump(d, 98, 36.7, .05, .45, .003, 2.4), 0, -6),
            (chime(note("F3"), d, .5, -40), .02, -9), (voice(note("D3"), 1.8, .5, 1.0, (360, 760, 2200)), 0, -9))
    return room(y, wet=-12, long=1.0, hi=3200)


def omen_broken():
    """It was stopped: the bell cracks, and what it held back falls apart as light."""
    d = 1.15
    y = mix(d, (snap(.05, 1200, 13000, .005), 0, -5), (chime(note("D4"), .4, .05, -10), 0, -2), (thump(.5, 160, 55, .02, .09, .001, 2.4), 0, -6),
            (glass(note("A5"), .8, .16, -40), .045, -3), (glass(note("D6"), .8, .18, -40), .105, -2), (glass(note("F6"), .8, .22, -40), .165, -1),
            (grains(d, lines(d, (0, 260), (.3, 90), (d, 5)), 2600, 10500, (12, 34), 2.3), .01, -5))
    return room(y, wet=-13, long=.6)


# ================================================================================================ the fire's stations
def cook():
    """The pot: the ladle on the rim, and it bubbles."""
    d = 1.15
    y = np.zeros(n_(d))
    for _ in range(26):
        k = rnd(.03, .06)
        t = tt(k)
        f = rnd(260, 760)
        put(y, np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * (t / k) ** 1.5)) / SR) * np.sin(np.pi * t / k) ** 1.5 * rnd(.2, 1) ** 1.6, rnd(.06, d - .08), .5)
    y = peak(y)

    def rim(g):
        return strike(.6, [612 * g, 1490 * g, 2710 * g, 4170 * g], [0, -2, -6, -10], [.12, .10, .07, .04], .0004, .01)
    y = mix(d, (y, 0, 0), (rim(1), 0, -4), (rim(1.02), .17, -9), (snap(.03, 1200, 5000, .003), 0, -9), (air(d, 420, .7, lines(d, (0, 0), (.1, 1), (d, 0))), 0, -12))
    return room(y, wet=-18)


def anvil():
    """The hammer: a blow, a lighter one, and the head let fall."""
    def clang(g, long):
        return mix(.9, (strike(.9, [1182 * g, 2514 * g, 3932 * g, 5248 * g, 6810 * g, 8450 * g], [-3, 0, -2, -5, -8, -12],
                               [.22 * long, .26 * long, .17 * long, .11 * long, .07, .04], .00006, .004), 0, 0),
                   (snap(.03, 1500, 12000, .0022), 0, -7), (thump(.2, 230, 122, .01, .035, .001, 2.0), 0, -8), (strike(.1, [402, 655], [0, -4], [.02, .014], .0004), 0, -7))
    y = mix(1.3, (clang(1, 1), 0, 0), (clang(1.006, .8), .36, -4), (clang(1.012, .4), .50, -14), (clang(1.02, .3), .575, -20))
    return room(y, wet=-15, long=.5)


def train():
    """The post: three blows of a wooden blade on wood, the last with a will."""
    y = np.zeros(n_(1.05))
    for at, lv, w in ((0, -4, 0), (.27, -3, 0), (.62, 0, 1)):
        f = rnd(.95, 1.06) * (1 - .1 * w)
        put(y, mix(.3, (hit(.28, touches(4, .02, .02, .0006), matter(210 * f, 4200 * f, 60, -2.5, (.06, .008), ((262 * f, 6, .2), (431 * f, 6, .2), (705 * f, 4, .25)))), 0, 0),
                   (snap(.04, 900, 6000, .0036), 0, -5), (thump(.2, 180 * f, 92 * f, .012, .035, .001, 2.0), 0, -8)), at, db(lv))
    return room(press(y, 4), wet=-15, long=.4)


def read():
    """A page: lifted, turned over, smoothed."""
    d = .74
    e = lines(d, (0, 0), (.06, .5), (.14, .28), (.30, 1), (.40, .25), (.52, .32), (d, 0), bend=1.2)
    y = mix(d, (air(d, lines(d, (0, 2300), (.30, 4400), (.4, 3000), (d, 2400)), .6, e * (.65 + .35 * wander(d, 45))), 0, 0),
            (grains(d, 260 * e, 1700, 8000, (1.2, 3.5), 2.0), 0, -4), (snap(.05, 900, 6000, .005), .315, -5),
            (strike(.08, [310, 560, 930], [0, -3, -7], [.012, .009, .006], .0008, .05), .315, -9))
    return room(y, wet=-20)


def sleep():
    """Rest: a blanket drawn up, and a low warm chord that breathes out."""
    d = 2.5
    y = mix(d, (sum(voice(note(nm), 2.3, .55, 1.4, (430, 900, 2300)) for nm in ("D3", "A3", "F4")), .05, 0), (_soft(note("D4"), 1.8, .7, .06), .10, -7),
            (_soft(note("A4"), 1.6, .7, .06), .55, -9), (air(.5, lines(.5, (0, 900), (.5, 600)), .8, lines(.5, (0, 0), (.12, 1), (.22, .5), (.32, .8), (.5, 0)) * (.7 + .3 * wander(.5, 30))), 0, -9))
    return room(y, wet=-12, long=.9, hi=3000)


def trade():
    """The purse: a handful of coins from one hand to another."""
    y = np.zeros(n_(.72))
    at = 0.0
    for i in range(8):
        f = rnd(.88, 1.14)
        put(y, strike(.3, [3180 * f, 4710 * f, 6390 * f, 8870 * f], [-4, 0, -2, -5], [.05, .06, .045, .028], .00005, .02), at, db(rnd(-9, 0) - i * .6))
        at += rnd(.028, .085)
    y = mix(.72, (y, 0, 0), (air(.3, 1100, .8, lines(.3, (0, 0), (.04, 1), (.3, 0), bend=1.5)), 0, -12), (thump(.12, 210, 130, .01, .02, .002), .02, -13))
    return room(y, wet=-19)


def watch():
    """The lookout: two soft notes on a horn, out over the dark."""
    y = mix(1.5, (horn(note("D4"), .42, .06, .20, .35), 0, -2), (horn(note("A4"), .95, .07, .6, .35), .36, 0), (air(1.3, 700, .6, lines(1.3, (0, 0), (.3, 1), (1.3, 0))), 0, -14))
    return room(y, wet=-9, long=1.2, hi=2800, pre=.03)


def bond():
    """Two who talk by the fire: one note, and the other that fits it."""
    y = mix(1.35, (tine(note("F4"), 1.1, .45), 0, -1), (tine(note("A4"), 1.1, .45), .17, -1), (tine(note("D5"), 1.0, .5), .40, 0), (tine(note("A5"), .8, .4), .41, -9))
    return room(y, wet=-13, long=.7)


# ================================================================================================ the interface
def ui_move():
    """The eye goes to the next thing."""
    y = mix(.05, (strike(.05, [note("A6"), note("A6") * 2.7], [0, -9], [.007, .003], .0002), 0, 0), (snap(.01, 2500, 8000, .0009), 0, -7))
    return y


def ui_raise():
    """A move is lifted out of the hand: is it this one?"""
    y = mix(.20, (tine(note("D5"), .2, .045), 0, 0), (tine(note("A5"), .16, .05), .038, -2), (air(.09, lines(.09, (0, 1800), (.09, 3600)), .5, lines(.09, (0, 0), (.05, 1), (.09, 0))), 0, -11))
    return room(y, wet=-22)


def ui_choose():
    """Yes."""
    y = mix(.26, (_knock(.92, 4), 0, -6), (tine(note("A5"), .22, .05), .002, -2), (tine(note("D6"), .24, .07), .055, 0))
    return room(y, wet=-20)


def ui_no():
    """It cannot be done: two low taps, the second a little lower."""
    def tap(f):
        return mix(.08, (strike(.08, [f, f * 2.02, f * 3.4], [0, -5, -12], [.022, .014, .008], .0008), 0, 0), (snap(.02, 400, 1800, .003), 0, -9))
    return room(mix(.19, (tap(note("F4")), 0, 0), (tap(note("D4")), .072, 0)), wet=-22)


def ui_open():
    d = .26
    y = mix(d, (air(d, lines(d, (0, 1100), (.17, 3600), (d, 3000)), .6, lines(d, (0, 0), (.15, 1), (d, 0), bend=1.3)), 0, 0), (_knock(1.0, 6), .165, -5), (tine(note("D5"), .09, .04), .165, -8))
    return room(y, wet=-20)


def ui_close():
    d = .20
    y = mix(d, (air(d, lines(d, (0, 3200), (d, 1100)), .6, lines(d, (0, 0), (.04, 1), (d, 0), bend=1.3)), 0, 0), (_knock(.8, 7), .095, -6))
    return room(y, wet=-20)


def ui_turn():
    """Your turn: one warm note with its octave. The seat gives the note (D, F, G or A), so the ear learns who is up."""
    y = mix(.62, (tine(note("D5"), .6, .19, -13), 0, 0), (tine(note("D6"), .5, .13, -40), .012, -9), (string(note("D4"), .5, .16, .3, .7), 0, -9))
    return room(y, wet=-15)


def ui_turn_foe():
    """Not yours: a low wooden note, short."""
    y = mix(.30, (strike(.28, [note("D3"), note("D3") * 2.0, note("D3") * 3.9], [0, -7, -14], [.07, .04, .015], .0012), 0, 0), (snap(.03, 500, 2200, .004), 0, -9),
            (thump(.2, 120, 73.4, .02, .05, .002, 2.0), 0, -4))
    return room(y, wet=-19)


def ui_round():
    """A round begins: a skin drum struck softly, and breath."""
    y = mix(.85, (drum(98, .7, .17, -16), 0, 0), (drum(73.4, .7, .22, -18), .14, -2), (air(.5, 520, .7, lines(.5, (0, 0), (.12, 1), (.5, 0), bend=1.5)), 0, -9))
    return room(y, wet=-15, long=.6)


def ui_warn(w):
    """The move an enemy told a turn ago comes now: two short low strokes, a third under them if it is a heavy one."""
    d = .42 + .22 * w
    y = mix(d, (drum(110, .4, .07, -12), 0, -2), (drum(82, .5, .10 + .05 * w, -12), .105, 0),
            (horn(note("D3"), d - .12, .02, d - .22, .7) + horn(note("A2"), d - .12, .02, d - .22, .7), .105, -6 + 2 * w))
    return room(y, wet=-17)


def ui_count():
    """One more: gold, health, whatever is counted out."""
    y = mix(.05, (strike(.05, [note("D7"), note("D7") * 1.5], [0, -6], [.008, .005], .0001), 0, 0), (snap(.01, 3000, 12000, .0008), 0, -4))
    return y


# ------------------------------------------------------------------------------------------------ the places with a game of their own (world/Ring, world/FoxRun)
STONES = ("D4", "F4", "G4", "A4", "C5")          # five that sound well in any order; the lowest is the first stone's


def _stone(f, dur, knock=0.0):
    """A tall stone sings: a mouth of stone on one note, an octave of it far down, and the knock that woke it."""
    t = tt(dur)
    hum = voice(f, dur, rise=.05, off=dur * .55, vowel=(420, 900, 2300), breath=-20.0, waver=.003, thick=3)
    low_ = voice(f / 2, dur, rise=.09, off=dur * .5, vowel=(300, 700, 1900), breath=-30.0, waver=.002, thick=2)
    bar = strike(dur, [f, f * 2.0, f * 2.76, f * 5.40], [0, -9, -10, -20], [.34, .2, .11, .03], contact=.0006)      # as a bar of slate rings
    return mix(dur, (hum, 0, 0), (low_, 0, -7), (bar, 0, 1), (thump(.12, f * 1.4, f * .7, .012, .02, .001, 1.4), 0, -8 + knock)) * np.clip((dur - t) / .06, 0, 1)


def stone_note(k):
    """The k-th stone's note (1 to 5)."""
    return room(_stone(note(STONES[k - 1]), 1.05), wet=-11, long=.9)


def stone_all():
    """The tune was right: all five at once, from the lowest up, and they hold it."""
    y = mix(2.3, *[(_stone(note(n), 1.9 - .05 * i), .07 * i, -5 - (1 if i in (1, 3) else 0)) for i, n in enumerate(STONES)],
            (voice(note("D3"), 2.0, .2, 1.0, (300, 700, 1900), -26, .002, 3), .05, -6), (glass(note("D6"), 1.2, .4, -30), .42, -16), (glass(note("A5"), 1.2, .4, -30), .5, -15))
    return room(y, wet=-9, long=1.3)


def stone_wrong():
    """The wrong stone: a low hum of two notes that rub, and what lay on the stones slides down."""
    y = mix(1.7, (voice(note("D3"), 1.3, .03, .8, (260, 620, 1500), -26, .006, 3), 0, 0), (voice(note("D3") * 1.061, 1.3, .05, .8, (260, 620, 1500), -26, .006, 3), 0, -1),
            (thump(.7, 92, 44, .06, .2, .004, 2.0), 0, -3), (air(1.2, lines(1.2, (0, 700), (.5, 1500), (1.2, 480)), .8) * hump(1.2, .45), .25, -9),
            (grains(1.1, lines(1.1, (0, 30), (.35, 170), (1.1, 12)), 500, 3800, (5, 14), 2.4), .3, -11))
    return room(y, wet=-13, long=.7)


def stone_rise():
    """A plinth comes up out of the ground: stone on stone, earth running off it, and it stands."""
    y = mix(1.25, (unit(band(white(.75), 70, 420)) * hump(.75, .5) * rough(.75, 34, .8), 0, 0), (grains(.9, lines(.9, (0, 60), (.5, 220), (.9, 20)), 700, 5200, (4, 12), 2.2), .05, -8),
            (hit(.4, touches(6, .03, .03, .0012), matter(130, 2300, 80, -3, (.10, .010), ((290, 4, .4), (720, 3, .4)))), .76, 1), (thump(.4, 130, 44, .022, .10, .0015, 2.4), .76, 0))
    return room(y, wet=-15, long=.5)


def fox_dig():
    """Small quick paws in earth."""
    y = mix(1.35, *[(mix(.13, (grains(.12, lines(.12, (0, 380), (.12, 60)), 600, 5200, (4, 10), 2.3), 0, 0), (thump(.08, 150, 80, .01, .016, .001, 1.6), 0, -9)), .13 * i + .012 * (i % 3), -2 * (i % 2)) for i in range(9)])
    return room(y, wet=-19, long=.25)


def fox_gone():
    """Its light goes out: three small notes down, and a breath."""
    y = mix(1.5, (glass(note("A5"), .9, .26, -30), 0, 0), (glass(note("F5"), .9, .26, -30), .13, -1), (glass(note("D5"), 1.1, .34, -30), .28, -1),
            (air(.7, lines(.7, (0, 2400), (.7, 500)), .9) * hump(.7, .2), .05, -11))
    return room(y, wet=-11, long=.8)


def find():
    """Something worth having lies there: a lid, and what shines in it."""
    y = mix(1.15, (strike(.2, [168, 268, 420, 655], [0, -2, -6, -10], [.04, .03, .02, .012], .001, .02), 0, -4), (snap(.05, 700, 3600, .005), 0, -10),
            (tine(note("F5"), .8, .26), .12, -3), (tine(note("A5"), .8, .26), .20, -2), (tine(note("C6"), .9, .34), .28, 0), (glass(note("F6"), .7, .18, -40), .29, -9),
            (grains(.7, lines(.7, (0, 80), (.7, 6)), 3500, 10000, (14, 36), 2.2), .14, -10))
    return room(y, wet=-14, long=.6)


# ================================================================================================ what an evolution does (tools/forms_rpg.py names them)
def _slab(f, long=.10):
    """One block of stone set down on another."""
    return mix(.42, (thump(.4, 150 * f, 46 * f, .022, .07 + long * .3, .0015, 2.6), 0, -1), (hit(.4, touches(6, .03, .03, .0012), matter(150 * f, 2600 * f, 80, -3, (long, .010), ((310 * f, 4, .4), (770 * f, 3, .4)))), 0, 0),
               (unit(band(white(.2), 300 * f, 3000)) * ebb(.2, .010, .05, .25) * rough(.2, 80, .7), 0, -4))


def form_fuse():
    """Something is set down and waits: it lands softly, and a slow match burns on it."""
    d = 1.25
    e = lines(d, (0, 0), (.05, .2), (.16, 1), (.8, .7), (d, 0))
    y = mix(d, (thump(.3, 140, 62, .02, .05, .003, 2.0), 0, -3), (hit(.2, touches(4, .02, .02, .001), matter(210, 2400, 40, -3, (.03, .008))), 0, -5),
            (air(d, lines(d, (0, 5200), (d, 6600)), .5, e * (.55 + .45 * np.abs(wander(d, 38)))), 0, -3), (grains(d, 120 * e, 2600, 10500, (3, 9), 2.4), 0, -2),
            *[(strike(.05, [note("D5"), note("D5") * 2.7], [0, -8], [.010, .004], .0003), .28 + .26 * i, -7 - 2 * i) for i in range(4)])
    return room(y, wet=-16)


def form_burst():
    """What waited goes off: a crack, a deep one that opens under it, and what it threw up comes down."""
    d = 1.25
    f = rnd(.95, 1.05)
    y = mix(d, (snap(.05, 1100, 11000, .005), 0, -4), (thump(1.0, 170 * f, 31 * f, .045, .24, .0015, 3.2), 0, 1),
            (air(.9, lines(.9, (0, 1700), (.06, 760), (.9, 170)), .95, ebb(.9, .05, .20, .4, .002) * rough(.9, 48, .5), grain=512), 0, 0),
            (unit(band(white(.5), 420, 5200)) * ebb(.5, .014, .07, .3) * rough(.5, 90, .6), 0, -3),
            (grains(d, lines(d, (0, 40), (.10, 60), (.24, 260), (.5, 150), (d, 4)), 380, 5200, (1.6, 6), 1.8), .01, -3))
    return room(press(y, 3), wet=-12, long=.7)


def form_sky():
    """Out of the sky: a thing falls towards you, louder and lower the nearer it is. What it lands as comes after it."""
    d = .56
    e = lines(d, (0, .05), (.44, 1), (.50, .8), (d, 0)) ** 1.5
    y = mix(d, (whistle(d, lines(d, (0, 2300), (.46, 620), (d, 560)), .02, 40, .4, e), 0, -3), (air(d, lines(d, (0, 1500), (.46, 380), (d, 300)), .8, e), 0, 0),
            (air(d, 120, .6, e ** 1.5), 0, -4), (grains(d, 120 * e, 1500, 7500, (2, 7), 2.2), 0, -9))
    return room(y, wet=-14, long=.4)


def form_hole():
    """The ground falls in: it cracks, the middle goes, and the stones are heard going down."""
    d = 1.35
    down = lines(d, (0, 1.0), (d, .45))
    y = mix(d, (hit(.4, touches(7, .06, .05, .0012), matter(190, 3400, 90, -3, (.05, .010))), 0, -2), (thump(1.1, 105, 27, .12, .30, .004, 3.0), .05, 0),
            (air(d, 300 * down, .9, lines(d, (0, 0), (.12, 1), (.5, .6), (d, 0)) * rough(d, 34, .6), grain=512), 0, 0),
            (grains(d, lines(d, (0, 120), (.2, 260), (.7, 90), (d, 6)), 240, 2900, (1.5, 6), 1.8), .02, -1),
            *[(_slab(.9 - .1 * i, .16), .34 + .19 * i, -9 - 4 * i) for i in range(4)])
    return room(press(y, 2), wet=-9, long=1.1, hi=2600)


def form_swallow():
    """Pulled in and gone: a breath the wrong way, a gulp, and the hole is shut."""
    d = .80
    f = lines(d, (0, 420), (.40, 150), (.52, 58), (d, 50))
    e = lines(d, (0, 0), (.42, 1), (.53, .5), (d, 0)) ** 1.4
    y = mix(d, (np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * wander(d, 30))) / SR) * e, 0, -1), (air(d, lines(d, (0, 2600), (.45, 520), (d, 200)), .8, e), 0, 0),
            (thump(.3, 120, 38, .02, .08, .001, 2.6), .50, 1), (snap(.03, 300, 1900, .004), .50, -7), (grains(d, 60 * e, 300, 2400, (1.5, 5), 2.0), 0, -8))
    return room(y, wet=-12, long=.6)


def form_hawk():
    """A bird of fire: its cry, and the wings under it."""
    d = .82
    t = tt(d)
    f = lines(d, (0, 2050), (.05, 2950), (.16, 2700), (.46, 1750), (d, 1600)) * (1 + .018 * np.sin(2 * np.pi * 31 * t) + .012 * wander(d, 60))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = lines(d, (0, 0), (.02, 1), (.18, .9), (.48, .35), (.58, 0), (d, 0))
    cry = (np.sin(ph) + .55 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * e * (.7 + .3 * np.sin(2 * np.pi * 62 * t))
    y = mix(d, (cry, .03, -2), (band(white(d), 1900, 6200) * e, .03, -11))
    for i, at in enumerate((0, .19, .37)):
        y = mix(d, (y, 0, 0), (air(.20, lines(.20, (0, 420), (.06, 950), (.20, 360)), .7, hump(.20, .06, 1.3, 1.3)), at, -4 - 1.5 * i))
    y = mix(d, (y, 0, 0), (grains(d, lines(d, (0, 120), (d, 30)), 1700, 8500, (2, 7), 2.3), 0, -9))
    return room(y, wet=-14, long=.5)


def form_ember_wolf():
    """It climbs out of the fire: a growl with the fire still in it."""
    d = .95
    t = tt(d)
    f = lines(d, (0, 58), (.25, 84), (.6, 74), (d, 60)) * (1 + .05 * wander(d, 13))
    saw = 2 * (np.cumsum(f) / SR % 1) - 1
    e = lines(d, (0, 0), (.14, .8), (.34, 1), (.62, .7), (d, 0))
    body = (.55 * band(saw, 260, 620) + .5 * band(saw, 850, 1500) + .35 * low(saw, 190)) * (.55 + .45 * np.abs(wander(d, 26)))
    y = mix(d, (body * e, 0, 0), (band(white(d), 500, 2800) * e * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR)), 0, -7),
            (air(d, lines(d, (0, 900), (d, 420)), .8, lines(d, (0, .3), (.08, 1), (d, 0)) * (.6 + .4 * wander(d, 19))), 0, -5),
            (grains(d, lines(d, (0, 200), (d, 20)), 1500, 8500, (2, 7), 2.3), 0, -6))
    return room(warm(y, 1.8), wet=-15, long=.4)


def form_ice_up():
    """Ice grows and shuts: a run of small cracks that climbs, and it is closed."""
    d = .92
    at = .56
    y = mix(d, (grains(d, lines(d, (0, 60), (at, 420), (at + .03, 40), (d, 4)), 1500, 9500, (9, 26), 1.9), 0, 0),
            (whistle(d, lines(d, (0, note("D5")), (at, note("D6")), (d, note("D6"))), .012, 24, .5, lines(d, (0, 0), (at, 1), (at + .05, .2), (d, 0)) ** 1.5), 0, -7),
            (unit(band(white(d), 900, 7000)) * lines(d, (0, .1), (at, 1), (at + .02, 0), (d, 0)) ** 2 * rough(d, 60, .85), 0, -5),
            (hit(.35, touches(5, .012, .02, .0002), matter(1100, 9000, 60, -1.2, (.07, .02))), at, 0), (thump(.3, 210, 82, .02, .05, .001, 2.2), at, -4), (glass(note("A5"), .6, .16, -40), at, -10))
    return room(y, wet=-14, long=.5)


def form_ice_down():
    """The ice bursts off it: a thick crack, and the pieces."""
    d = .95
    y = mix(d, (snap(.05, 1300, 12000, .0045), 0, -4), (hit(.5, touches(9, .05, .05, .0002), matter(700, 9500, 90, -1.4, (.09, .02))), 0, 0), (thump(.4, 200, 60, .02, .08, .001, 2.6), 0, -3),
            (unit(band(white(.4), 900, 8000)) * ebb(.4, .012, .07, .3) * rough(.4, 95, .75), 0, -3),
            (grains(d, lines(d, (0, 80), (.05, 320), (.3, 120), (d, 4)), 1800, 11000, (8, 30), 1.9), .004, -1))
    return room(press(y, 4), wet=-13, long=.5)


def form_wall_up():
    """Stone comes up out of the ground and stands: it grinds, and it is there."""
    d = 1.0
    at = .52
    e = lines(d, (0, 0), (.06, .7), (at, 1), (at + .04, .1), (d, 0))
    y = mix(d, (air(d, lines(d, (0, 170), (at, 330), (d, 300)), 1.0, e * rough(d, 27, .8), grain=512), 0, 0), (unit(band(white(d), 420, 2300)) * e * rough(d, 46, .9), 0, -3),
            (air(d, 62, .5, e), 0, -3), (grains(d, lines(d, (0, 150), (at, 230), (d, 6)), 260, 3300, (1.5, 5), 1.8), 0, -4), (_slab(.85, .14), at, 1), (_slab(1.2, .08), at + .10, -9))
    return room(press(y, 2), wet=-14, long=.5)


def form_wall_down():
    """A wall comes down: it breaks, leans, and lies there."""
    d = 1.35
    y = mix(d, (hit(.4, touches(8, .05, .05, .001), matter(200, 4200, 90, -2.5, (.05, .010))), 0, -2), (snap(.04, 1500, 8000, .004), 0, -8), (_slab(.95, .14), .15, -3), (_slab(.72, .20), .27, 2), (_slab(1.1, .10), .40, -5),
            (thump(.9, 96, 30, .06, .22, .003, 3.0), .27, 1), (air(d, lines(d, (0, 700), (.3, 420), (d, 190)), .9, lines(d, (0, .3), (.28, 1), (d, 0)) * rough(d, 38, .6), grain=512), 0, -1),
            (grains(d, lines(d, (0, 120), (.28, 300), (.6, 130), (d, 4)), 260, 4200, (1.5, 6), 1.8), .01, -1))
    return room(press(y, 2), wet=-12, long=.7)


def form_giant():
    """He grows: something very large draws itself up, and sets one foot down."""
    d = 1.65
    e = lines(d, (0, 0), (.9, 1), (1.05, .5), (d, 0))
    f = lines(d, (0, note("D2")), (.9, note("A2")), (d, note("A2")))
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * wander(d, 7))) / SR
    y = mix(d, (low(sum(np.sin(h * ph + h) / h ** 1.15 for h in range(1, 14)), 900) * e, 0, 0), (voice(note("D3"), 1.3, .6, .5, (330, 700, 2100)), 0, -6),
            (air(d, lines(d, (0, 150), (.9, 380), (d, 200)), .9, e * rough(d, 21, .7), grain=512), 0, -3), (grains(d, 130 * e, 240, 2600, (1.5, 5), 1.9), 0, -7),
            (_slab(.6, .26), .98, 3), (thump(.6, 88, 26, .06, .20, .002, 3.0), .98, 2))
    return room(press(y, 2), wet=-11, long=.9, hi=2800)


def form_float():
    """The ground lets go of them: it hums, and climbs."""
    d = 1.15
    e = lines(d, (0, 0), (.5, 1), (d, 0)) ** 1.2
    up = lines(d, (0, 1), (.7, 1.5), (d, 1.5))
    t = np.cumsum(up) / SR
    y = mix(d, (sum(np.sin(2 * np.pi * note("D3") * k * t + k) * g for k, g in ((1, 1), (1.007, .8), (2, .5), (3.01, .3), (4.02, .16))) * e, 0, 0),
            (whistle(d, 760 * up, .02, 9, .4, e), 0, -6), (air(d, lines(d, (0, 300), (.8, 1500), (d, 1800)), .8, e * (.7 + .3 * wander(d, 8))), 0, -4), (grains(d, 40 * e, 700, 4200, (3, 12), 2.2), 0, -12))
    return room(y, wet=-10, long=.9)


def form_dark():
    """The light goes: the air is drawn out of the place, and a low note is left."""
    d = 1.25
    e = lines(d, (0, .1), (.42, 1), (.5, .25), (d, 0)) ** 1.6
    y = mix(d, (air(d, lines(d, (0, 420), (.42, 1900), (.5, 500), (d, 160)), .8, e), 0, 0), (_soft(note("D2"), 1.1, .5, .05) + .6 * _soft(note("D2") * 1.012, 1.1, .5, .05), .40, 2),
            (thump(.6, 80, 34, .05, .20, .004, 2.6), .42, 0), (voice(note("D3"), .8, .10, .5, (320, 680, 2000)), .42, -8))
    return room(y, wet=-9, long=1.2, hi=2200)


def form_banner():
    """A banner is driven into the ground, and the wind takes the cloth."""
    d = .98
    y = mix(d, (strike(.35, [136, 219, 371, 588], [0, -2, -5, -9], [.06, .045, .03, .015], .0012, .02), 0, 0), (thump(.4, 150, 52, .02, .08, .0015, 2.6), 0, 0),
            (hit(.3, touches(7, .05, .04, .0015), matter(170, 2400, 60, -3, (.03, .009))), 0, -2), (strike(.3, [430, 702], [0, -6], [.05, .03], .001, .03), .02, -9))
    for i, at in enumerate((.20, .36, .55)):
        k = .24
        y = mix(d, (y, 0, 0), (air(k, lines(k, (0, 600), (.05, 1500), (k, 480)), .7, hump(k, .05, 1.2, 1.5) * rough(k, 55, .5)), at, -3 - 3 * i), (snap(.03, 700, 3600, .004), at + .05, -10 - 3 * i))
    return room(press(y, 2), wet=-14, long=.5)


def form_great_die():
    """A die as large as a man comes down, tips over once, and lies."""
    def knock(f):
        return mix(.5, (thump(.5, 128 * f, 44 * f, .025, .10, .0015, 2.6), 0, 0), (hit(.5, touches(4, .012, .012, .0012), matter(170 * f, 2700 * f, 60, -2.5, (.09, .012), ((212 * f, 5, .12), (343 * f, 6, .12), (556 * f, 4, .15)))), 0, 0),
                   (snap(.03, 900, 5200, .003), 0, -9))
    y = mix(1.05, (knock(1), 0, 0), (knock(1.12), .24, -5), (knock(.95), .40, -10), (chime(note("D5"), .8, .22, -40), .24, -11), (air(.5, 420, .8, lines(.5, (0, 0), (.02, 1), (.5, 0), bend=1.7)), 0, -9))
    return room(press(y, 3), wet=-13, long=.6)


def form_thunder():
    """Lightning strikes right here: the crack tears, and it rolls away."""
    d = 1.7
    tear = lines(d, (0, 1), (.09, .5), (.14, .9), (.26, .2), (d, 0))
    y = mix(d, (snap(.06, 1200, 14000, .007), 0, 0), (unit(band(white(d), 700, 9000)) * tear * rough(d, 130, .9), 0, 0), (snap(.05, 900, 9000, .006), .12, -3),
            (thump(1.2, 150, 32, .05, .30, .001, 3.2), 0, 1), (air(d, lines(d, (0, 500), (.4, 190), (d, 90)), .9, lines(d, (0, 0), (.10, 1), (.5, .55), (d, 0)) * rough(d, 11, .75), grain=1024), .02, 0))
    return room(press(y, 4), wet=-11, long=1.1, hi=3000)


def form_rope():
    """A rope goes tight between two: it sings, and creaks under the pull."""
    d = .72
    t = tt(d)
    f = lines(d, (0, 74), (.06, 98), (d, 90))
    ph = 2 * np.pi * np.cumsum(f) / SR
    twang = sum(np.sin(h * ph) / h ** .9 * np.exp(-t * (3.5 + 1.6 * h)) for h in range(1, 16))
    creak = np.zeros(n_(d))
    at = .14
    while at < .52:
        put(creak, strike(.05, [rnd(420, 520), rnd(930, 1050), rnd(1600, 1900)], [0, -3, -6], [.010, .007, .004], .0008), at, db(rnd(-6, 0) - 14 * (at - .14)))
        at += rnd(.014, .030)
    y = mix(d, (twang, 0, 0), (snap(.03, 600, 4800, .004), 0, -7), (creak, 0, -4), (air(.3, 900, .7, fall(.3, .05, .004)), 0, -10))
    return room(y, wet=-17)


def form_rain():
    """Arrows out of the sky: a hiss of many, falling, and they strike the ground one over the other."""
    d = 1.05
    y = .30 * mix(d, (air(d, lines(d, (0, 5200), (.34, 2300), (d, 1500)), .8, lines(d, (0, .1), (.32, 1), (.6, .3), (d, 0))), 0, 0))
    for i in range(11):
        k = rnd(.18, .26)
        at = rnd(0, .42)
        put(y, unit(whistle(k, lines(k, (0, rnd(3400, 4300)), (k, rnd(1500, 2000))), .02, 50, .3, lines(k, (0, 0), (k * .85, 1), (k, 0)) ** 1.5)) * db(rnd(-12, -5)) * .12, at)
        put(y, unit(mix(.12, (snap(.03, 1200, 8000, .002), 0, -4), (thump(.1, 260 * rnd(.9, 1.1), 120, .008, .016, .0008, 2.0), 0, -3), (strike(.1, [rnd(290, 420), rnd(700, 900)], [0, -4], [.020, .010], .0006, .03), 0, 0))) * db(rnd(-9, -1)) * .30, at + k)
    return room(press(y, 3), wet=-15, long=.4)


def form_sun():
    """A sun comes up over them: a warm chord that opens, and stays a moment."""
    d = 2.0
    y = mix(d, (sum(voice(note(nm), 1.8, .35, .9, (520, 980, 2500)) for nm in ("D4", "A4")), 0, 0), (horn(note("D3"), 1.5, .28, .9, .3), .02, -4), (horn(note("F4"), 1.3, .30, .8, .3), .14, -7),
            (glass(note("D6"), 1.4, .45, -40), .34, -9), (glass(note("A6"), 1.2, .40, -40), .46, -12), (air(d, lines(d, (0, 1200), (.5, 4800), (d, 3600)), .6, lines(d, (0, 0), (.42, 1), (d, 0), bend=1.5)), 0, -11))
    return room(y, wet=-10, long=1.1)


def form_shield_flies():
    """A shield thrown flat: it turns as it goes, and each turn is heard."""
    d = .46
    turn = .42 + .58 * np.maximum(0, np.sin(2 * np.pi * np.cumsum(lines(d, (0, 19), (d, 14))) / SR)) ** .7
    e = lines(d, (0, 0), (.02, 1), (.30, .7), (d, 0))
    y = mix(d, (air(d, lines(d, (0, 700), (.05, 1300), (d, 640)), .6, e * turn), 0, 0), (air(d, 3600, .5, e ** 1.5 * turn), 0, -9),
            (strike(d, [588, 1174, 1761, 2720], [0, -4, -9, -13], [.20, .15, .10, .06], .002, .003) * turn, 0, -8))
    return room(y, wet=-17)


def form_spin():
    """He goes round once, the blade out: the air comes, passes, and is gone."""
    d = .42
    y = mix(d, (swing(d, .15, 1500, .9, -10, None, 1.3, 1.2, .9, .45), 0, 0), (air(d, lines(d, (0, 180), (.15, 420), (d, 170)), .7, hump(d, .15, 1.2, 1.4)), 0, -3))
    return room(y, wet=-17)


def form_undo():
    """The blow runs backwards: all of it comes back up to the moment it fell, and stops there."""
    x = mix(.62, (hit(.6, touches(8, .07, .06, .002), matter(150, 2600, 80, -3, (.10, .020))), 0, 0), (thump(.6, 150, 48, .03, .11, .0015, 2.4), 0, -1), (glass(note("D6"), .6, .20, -40), 0, -7), (glass(note("A5"), .6, .22, -40), 0, -9),
            (unit(band(white(.6), 600, 5200)) * ebb(.6, .03, .14, .4), 0, -4))[::-1]
    y = mix(1.0, (x, 0, 0), (tine(note("D6"), .4, .12, -40), .60, -8), (tine(note("A5"), .4, .12, -40), .60, -10))
    return room(y, wet=-14, long=.5)


def form_leap():
    """Off the ground: a push of the feet, cloth, and the air of going up."""
    d = .52
    y = mix(d, (thump(.2, 170, 78, .012, .03, .002, 2.0), 0, -2), (hit(.15, touches(4, .02, .015, .0015), matter(200, 2300, 40, -3, (.02, .007))), 0, -3),
            (air(d, lines(d, (0, 480), (.20, 1500), (d, 1900)), .75, lines(d, (0, 0), (.04, .8), (.20, 1), (d, 0), bend=1.2) * (.75 + .25 * wander(d, 25))), .01, 0))
    return room(y, wet=-17)


def form_firefly():
    """A small light darts across: four quick touches of glass."""
    y = mix(.62, *[(glass(note(nm), .45, .10, -26), .055 * i + rnd(-.006, .006), -2 * (3 - i)) for i, nm in enumerate(("A5", "D6", "F6", "A6"))],
            (air(.3, lines(.3, (0, 3000), (.3, 7000)), .5, lines(.3, (0, 0), (.16, 1), (.3, 0))), 0, -10))
    return room(y, wet=-14, long=.4)


# ================================================================================================ dice in company
def die_pair():
    """Two dice show the same: they answer each other, a fifth apart."""
    y = mix(.72, (chime(note("D6"), .6, .16, -26), 0, -2), (chime(note("A6"), .6, .18, -28), .085, 0), (glass(note("D7"), .4, .10, -40), .09, -10))
    return room(y, wet=-14, long=.4)


def die_wins():
    """It beats the one before: a step up."""
    y = mix(.40, (tine(note("A5"), .3, .07), 0, -3), (tine(note("D6"), .36, .11), .062, 0), (_knock(1.2, 6), .062, -10))
    return room(y, wet=-16)


def die_fails():
    """It does not: a step down, and it is over."""
    y = mix(.42, (tine(note("F5"), .3, .06), 0, -2), (tine(note("D5"), .36, .08), .075, 0), (strike(.2, [150, 248], [0, -4], [.04, .025], .0015, .02), .075, -5))
    return room(y, wet=-17)


def die_waits():
    """One lies open and waits: set down, not thrown."""
    y = mix(.42, (_knock(.86, 3), 0, 0), (tine(note("D5"), .38, .12, -40), .01, -7))
    return room(press(y, 5), wet=-16)


def die_taken():
    """The one that waited is taken up."""
    y = mix(.36, (_knock(1.1, 6), 0, -3), (air(.18, lines(.18, (0, 1500), (.18, 3600)), .5, lines(.18, (0, 0), (.07, 1), (.18, 0))), 0, -4), (tine(note("F5"), .3, .08, -40), .05, -3), (tine(note("A5"), .3, .09, -40), .11, -2))
    return room(y, wet=-17)


# ================================================================================================ the four moments of a boss
def boss_enters():
    """It comes: three great drums, each nearer, and low brass that does not let go."""
    d = 2.9
    y = mix(d, (drum(62, 1.2, .34, -14), 0, -4), (drum(62, 1.2, .34, -14), .62, -2), (drum(55, 1.6, .50, -12), 1.24, 1), (thump(1.2, 90, 27, .06, .34, .003, 3.0), 1.24, 0),
            (horn(note("D2"), 2.4, .9, .9, .8) + .8 * horn(note("A2"), 2.4, .9, .9, .7), .25, -3), (horn(note("D3") * 1.003, 1.5, .10, .9, .8), 1.24, -5),
            (air(d, lines(d, (0, 160), (1.3, 420), (d, 180)), .8, lines(d, (0, 0), (1.24, 1), (d, 0)) * rough(d, 13, .5)), 0, -8))
    return room(y, wet=-9, long=1.5, hi=2800)


def boss_told():
    """The first of its great blows is drawn back: a held breath of brass that leans up, and a warning struck under it."""
    d = 1.9
    f = lines(1.7, (0, note("D3")), (.9, note("D3")), (1.7, note("F3")))
    y = mix(d, (drum(73.4, 1.0, .26, -10), 0, 0), (horn(note("D3"), 1.7, .5, .35, .9), 0, -2), (whistle(1.7, f * 2, .01, 9, .3, lines(1.7, (0, 0), (1.3, 1), (1.7, 0))), 0, -8), (horn(note("G2") * 1.0, 1.7, .6, .35, .8), 0, -4),
            (air(1.8, lines(1.8, (0, 240), (1.4, 900), (1.8, 500)), .7, lines(1.8, (0, 0), (1.35, 1), (1.8, 0)) ** 1.4), 0, -5))
    return room(y, wet=-11, long=1.0, hi=3200)


def boss_half():
    """Half of it is gone and it knows: the drums double, and the brass goes up a third."""
    d = 2.2
    y = mix(d, *[(drum(73.4 if i % 2 else 62, .8, .20, -10), .15 * i, -7 + 1.4 * i) for i in range(5)], (thump(1.2, 100, 28, .05, .32, .002, 3.0), .75, 1), (snap(.05, 800, 7000, .006), .75, -5),
            (horn(note("D3"), .74, .10, .10, 1.0), 0, -4), (horn(note("F3"), 1.3, .03, .8, 1.1) + .9 * horn(note("C4"), 1.3, .03, .8, .9), .75, 0), (horn(note("F2"), 1.3, .03, .8, 1.0), .75, -2))
    return room(y, wet=-10, long=1.2, hi=3400)


def boss_falls():
    """It is over: the ground takes it, everything settles, and one bell says so."""
    d = 3.3
    y = mix(d, (thump(1.6, 120, 24, .07, .45, .002, 3.2), 0, 2), (_slab(.55, .3), 0, 0), (_slab(.8, .2), .30, -6), (air(1.6, lines(1.6, (0, 900), (.2, 420), (1.6, 120)), .9, ebb(1.6, .12, .45, .5, .004) * rough(1.6, 26, .5), grain=1024), 0, -1),
            (grains(1.8, lines(1.8, (0, 60), (.2, 230), (.8, 80), (1.8, 3)), 240, 3600, (1.5, 6), 1.8), .02, -5),
            (chime(note("D4"), 2.3, .85, -26), .95, -3), (chime(note("A4"), 2.1, .75, -30), 1.13, -7), (voice(note("D3"), 2.1, .5, 1.3, (430, 860, 2300)), .95, -7))
    return room(y, wet=-9, long=1.6, hi=3000)


# ================================================================================================ the way on foot
def fire_far():
    """A big fire a good way off: it breathes, and now and then a log cracks. It comes and goes at its ends, so one can follow another."""
    d = 3.2
    e = np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** .7
    y = mix(d, (air(d, 210, .9, e * (.62 + .38 * wander(d, 3.2)) * (.8 + .2 * wander(d, 17)), grain=1024), 0, 0), (air(d, 620, .8, e * (.45 + .55 * np.abs(wander(d, 6)))), 0, -7), (grains(d, 16 * e, 900, 5200, (2, 8), 2.8), 0, -5))
    for _ in range(int(rnd(2, 5))):
        at = rnd(.4, 2.6)
        y = mix(d, (y, 0, 0), (mix(.16, (snap(.03, 700, 4200, .004), 0, 0), (strike(.14, [rnd(300, 420), rnd(620, 800)], [0, -4], [.022, .012], .0006, .03), 0, -2)), at, rnd(-13, -6)))
    return room(y, wet=-10, long=.7, hi=2600)


def night():
    """The dark round a camp: a soft wind in leaves, and crickets that keep their own time. It comes and goes at its ends."""
    d = 6.4
    t = tt(d)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6
    y = mix(d, (air(d, 380 + 160 * wander(d, .5), .9, e * (.6 + .4 * wander(d, .7)), grain=2048), 0, 0), (air(d, 2300, .7, e * (.4 + .6 * np.abs(wander(d, .9))), grain=1024), 0, -9))
    for lv in (-9, -13, -17):
        f, beat, on = rnd(3900, 4700), rnd(.62, .95), rnd(.20, .30)
        tick = np.maximum(0, np.sin(2 * np.pi * rnd(26, 33) * t)) ** 1.6 * ((t + rnd(0, 1)) % beat < on)
        y = mix(d, (y, 0, 0), (np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * 7 * t)) * low(tick, 160) * e, 0, lv))
    return room(y, wet=-14, long=.6)


def night_call():
    """Something calls in the dark, far off: two low soft notes and a third that falls."""
    d = 1.9
    y = np.zeros(n_(d))
    f0 = rnd(.94, 1.06)
    for at, k, a, b, lv in ((0, .26, 392, 384, -3), (.42, .22, 392, 386, -5), (.80, .62, 398, 352, 0)):
        t = tt(k)
        f = lines(k, (0, a * f0), (k, b * f0)) * (1 + .006 * np.sin(2 * np.pi * 5.5 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        put(y, (np.sin(ph) + .16 * np.sin(2 * ph) + .05 * np.sin(3 * ph)) * lines(k, (0, 0), (.05, 1), (k * .6, .9), (k, 0)), at, db(lv))
    y = mix(d, (y, 0, 0), (band(white(d), 300, 1100) * np.abs(low(np.abs(y), 12)), 0, -20))
    return room(y, wet=-3, long=1.6, hi=2000, pre=.04)
