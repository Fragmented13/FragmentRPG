"""The sounds of the art pass of Dec 24, 2026, as recipes for tools/sfx_kit.py: what gathers in a hand and flies, what the new landings
hit with, shields that lock and break, mends, gifts, what comes over a body and goes, waves, the big ones' great moves, the die in its
dish, the scenes between the fights, the map. tools/sfx_rpg.py plays them into files; which look is heard as which is look.json's.

Each is timed by its picture. The beats in here (three plates that lock, a boulder's pieces that come down) were read off the
pictures' own clips, a frame being a sixtieth of a second, and stand beside the sound they make. What a hand gathers is made to a
length (go): it swells until then and is let go of there, because there the bolt leaves; the fight picks the length and the height
that fit the wind-up (world/SoundBook). Nothing in here is a recording: noise, struck things, grains, bubbles, threads and arcs.
"""
from sfx_kit import *          # noqa: F401,F403
from sfx_recipes import _bent, _knock, _slab, _soft, bite, land_arcane, land_fire, land_light, land_wind  # noqa: F401  (made there, used here)
import sfx_kit as _K


# ================================================================================================ more ways of making a sound
def smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def swell(go, p=1.7, lo=.09, off=.05, tail=.10):
    """The line of a gathering: faint from the first instant, whole at go, gone a twentieth of a second after it. Returns its length, the time, how far it is (0 to 1), the line."""
    d = go + tail
    t = tt(d)
    u = np.clip(t / go, 0, 1)
    e = (lo + (1 - lo) * u ** p) * np.where(t < go, 1.0, np.cos(np.clip((t - go) / off, 0, 1) * np.pi / 2) ** 2)
    return d, t, u, e


def by(f, dur):
    """A line of heights into turns of a wave: 2 pi times what has gone by."""
    return 2 * np.pi * np.cumsum(_K._curve(f, dur)) / SR


def bubble(f, up=.12, most=.25):
    """One bubble in something wet, as physics has it: a larger one is lower and rings longer, and all of them rise as they come up."""
    damp = .0433 * f + .00139 * f ** 1.5
    d = min(most, 7 / damp)
    t = tt(d)
    return np.sin(2 * np.pi * f * t * (1 + .5 * up * damp * t)) * np.exp(-damp * t) * np.clip(t / .0008, 0, 1)


def bubbles(d, rate, lo, hi, up=.12, uneven=1.6, most=400):
    """Many of them at chance moments: rate a second, a number or a line."""
    r = _K._curve(rate, d)
    cum = np.cumsum(r) / SR
    y = np.zeros(n_(d) + n_(.3))
    at, n = 0.0, 0
    while n < most:
        at += -math.log(max(1e-9, _K._R.uniform()))
        if at >= cum[-1]:
            break
        i = int(np.searchsorted(cum, at))
        x = bubble(lo * (hi / lo) ** _K._R.uniform(), up) * (.1 + .9 * _K._R.uniform() ** uneven)
        y[i:i + len(x)] += x[:len(y) - i]
        n += 1
    return y[:n_(d)]


def arcs(d, rate, lo=1100.0, hi=9500.0, burst=(3, 9), gap=(.0008, .0055), tau=(.0004, .0016)):
    """Electricity: bursts of small hard cracks, each burst a few of them a thousandth of a second or so apart. rate: bursts a second."""
    r = _K._curve(rate, d)
    cum = np.cumsum(r) / SR
    push = np.zeros(n_(d) + n_(.1))
    at = 0.0
    while True:
        at += -math.log(max(1e-9, _K._R.uniform()))
        if at >= cum[-1]:
            break
        i = int(np.searchsorted(cum, at))
        g = .2 + .8 * _K._R.uniform() ** 1.5
        for _ in range(int(_K._R.randint(burst[0], burst[1] + 1))):
            k = max(4, n_(float(_K._R.uniform(*tau)) * 5))
            if i + k >= len(push):
                break
            push[i:i + k] += g * _K._R.standard_normal(k) * np.exp(-np.arange(k) / (k / 5))
            g *= float(_K._R.uniform(.6, 1.05))
            i += n_(float(_K._R.uniform(*gap)))
    return band(push[:n_(d)], lo, hi)


def modal(dur, heights, levels, taus):
    """How a thing rings, to be laid on whatever moves it (through())."""
    t = tt(dur)
    y = np.zeros(len(t))
    for f, lv, tau in zip(heights, levels, taus):
        if f < SR * .46:
            y += db(lv) * np.exp(-t / tau) * np.sin(2 * np.pi * f * t + rnd(0, 6.28))
    return y


def through(x, ring):
    """x moves a thing that rings so: a file drawn along steel, a rope that catches, sand on a skin."""
    size = 1 << (len(x) + len(ring) - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ring, size), size)[:len(x)]


def creak(d, rate, heights=(380, 910, 1650, 2700), levels=(0, -3, -6, -11), taus=(.012, .008, .005, .003), uneven=.28, soft=.0009):
    """What sticks and slips: wood under pull, a rope, a hide strap. rate: how often it lets go in a second, a number or a line."""
    r = _K._curve(rate, d)
    push = np.zeros(n_(d))
    at = rnd(.001, .004)
    k = max(3, n_(soft))
    pulse = np.hanning(k + 2)[1:-1]
    while at < d - .004:
        i = n_(at)
        g = float(_K._R.uniform(.35, 1.0))
        j = min(len(push), i + k)
        push[i:j] += g * pulse[:j - i]
        at += (1 / max(6.0, r[min(i, len(r) - 1)])) * (1 + uneven * float(_K._R.standard_normal()) * .8 if uneven else 1)
        at = max(at, i / SR + .0012)
    return through(push, modal(.12, heights, levels, taus))


def steel(d, move, lo=1900.0, hi=11000.0, count=34, tau=(.16, .05), tilt=-1.0):
    """Steel that is drawn along something: hiss through a crowd of its own heights, as loud as move (a line) says."""
    f, a, ta, _ = matter(lo, hi, count, tilt, tau)
    return through(band(white(d), 1200, 14000) * move, modal(.4, f, 20 * np.log10(a), ta))


def warp(x, ratio):
    """Played at a speed that changes: ratio, a line over time (1: as it is)."""
    at = np.cumsum(ratio) - ratio[0]
    return np.interp(at, np.arange(len(x)), x, right=0.0)


def going(d, at, near=.085, deep=.16):
    """A thing that comes, passes and goes: how loud it is over time, and by how much higher or lower it is heard."""
    t = tt(d) - at
    r = np.sqrt(t * t + near * near)
    return near / r, 1 - deep * t / r


def sweet(d, names, rate, tau=(.05, .16), at=(0.0, 1.0), bright=0.0, most=60):
    """Small touches of glass on these notes, at chance moments between two shares of the time, rate a second."""
    y = np.zeros(n_(d) + n_(.6))
    n = min(most, max(1, int(round(rate * d * (at[1] - at[0])))))
    for _ in range(n):
        f = note(names[int(_K._R.randint(len(names)))]) * rnd(.997, 1.003)
        ta = rnd(*tau)
        x = strike(min(.6, ta * 6), [f, f * 2.76, f * 5.4], [0, -13 + bright, -22 + bright], [ta, ta * .4, ta * .15], .0002)
        put(y, x, d * rnd(*at), rnd(.15, 1) ** 1.3)
    return y[:n_(d)]


def suck(d, go, lo=200.0, hi=2600.0, wide=.7, p=2.6):
    """A breath the wrong way: it grows out of nothing, falls in height as it nears, and is cut off at go."""
    t = tt(d)
    u = np.clip(t / go, 0, 1)
    e = u ** p * np.where(t < go, 1.0, np.exp(-np.maximum(t - go, 0) / .008))
    return air(d, hi * (lo / hi) ** (u ** .7), wide, e)


def whump(d, start, end, drop=.03, tau=.10, dirt=-6.0, at=0.0):
    """A soft low blow with enough above it that a small loudspeaker says it too."""
    y = mix(d, (thump(d, start, end, drop, tau, .004, 2.6), at, 0), (air(min(d, .4), lines(min(d, .4), (0, start * 5), (min(d, .4), start * 1.6)), .8, fall(min(d, .4), tau * .6, .004)), at, dirt))
    return y


def rustle(d, move, lo=2200.0, hi=9500.0, rate=420):
    """Leaves, feathers, paper: many dry touches, as many and as loud as move says."""
    return grains(d, rate * np.maximum(move, 0) + .5, lo, hi, (1.1, 3.2), 2.0) * np.clip(np.sqrt(np.maximum(move, 0)) * 1.3, 0, 1)


def hall(x, long=1.6, wet=-12.0, lo=160.0, hi=5200.0, pre=.018):
    """A larger place than room(): its low part dies slower than its high one. For what is seen once and remembered."""
    keep = np.random.RandomState(20261224)
    t = tt(long * 1.05)
    n = keep.standard_normal(len(t))
    ir = band(n, lo, 700) * np.exp(-6.9 * t / long) + band(n, 700, 2400) * np.exp(-6.9 * t / (long * .72)) + .8 * band(n, 2400, hi) * np.exp(-6.9 * t / (long * .45))
    ir *= np.clip(t / .03, 0, 1) ** .5
    ir = np.r_[np.zeros(n_(pre)), ir / math.sqrt(float(np.sum(ir ** 2)))]
    size = 1 << (len(x) + len(ir) - 1).bit_length()
    tail = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x) + len(ir)]
    out = tail * db(wet) * np.sqrt(np.sum(x ** 2) / (np.sum(tail ** 2) + 1e-12))
    out[:len(x)] += x
    return out


# ================================================================================================ what gathers in the hand
# go: when it is let go of, s. Each is faint from the first instant and whole at go: the picture grows so, spark by spark.

def gather_fire(go):
    """It catches, licks ten times a second, and roars up."""
    d, t, u, e = swell(go, 1.5, .12)
    lick = .60 + .40 * np.sin(by(9 + 3.5 * u, d)) * (.6 + .4 * wander(d, 7))
    y = mix(d, (air(d, 260 + 900 * u ** 1.4, .72, e * lick), 0, 0), (air(d, 92 + 60 * u, .45, e * (.8 + .2 * lick)), 0, -7),
            (air(d, 2700 + 2600 * u, .55, e ** 1.4 * (.45 + .55 * lick)), 0, -8), (grains(d, 24 + 170 * u ** 1.6, 1500, 8800, (2, 7), 2.5) * np.clip(e * 3, 0, 1), 0, -5),
            (mix(.12, (snap(.03, 1500, 8000, .004), 0, 0), (air(.12, lines(.12, (0, 600), (.03, 1900), (.12, 800)), .6, fall(.12, .03, .004)), 0, 0)), 0, -11))
    return room(warm(y, 1.5), wet=-19)


def gather_ice(go):
    """Three chips snap to a lance one after another, each higher, and the cold rings between them."""
    d, t, u, e = swell(go, 1.4, .10)
    y = mix(d, (air(d, 4300 + 2600 * u, .20, e ** 1.2 * (.75 + .25 * wander(d, 14))), 0, -5), (grains(d, 40 + 330 * u ** 1.5, 2600, 10500, (8, 26), 2.1) * np.clip(e * 2.6, 0, 1), 0, -2),
            (whistle(d, note("D6") * (1 + .012 * u), .003, 8, .12, e ** 1.5), 0, -10), (whistle(d, note("A6") * (1 + .012 * u), .003, 8, .12, e ** 2.0), 0, -11), (air(d, 420 + 180 * u, .5, e), 0, -14))
    for i, (at, nm) in enumerate(((.37, "D6"), (.58, "F6"), (.92, "A6"))):           # as they stop in the picture: 150, 233 and 367 ms of 400
        chip = mix(.22, (hit(.2, touches(3, .006, .01, .0002), matter(1500 + 260 * i, 10500, 34, -1, (.045, .015))), 0, 0), (snap(.02, 2500, 13000, .0014), 0, -5), (glass(note(nm), .2, .045), 0, -6))
        y = mix(d, (y, 0, 0), (chip, at * go, -5 + 1.5 * i))
    return room(y, wet=-15, long=.4)


def gather_storm(go):
    """A ball of lightning between four splinters of copper: it spits, faster and faster, and hums up."""
    d, t, u, e = swell(go, 1.5, .14)
    ph = by(58 + 62 * u, d)
    buzz = sum(np.sin(h * ph + .3 * h) / h ** .45 for h in range(1, 26))
    y = mix(d, (arcs(d, 9 + 46 * u, 1300, 10500) * (.3 + .7 * e), 0, 0), (band(buzz, 420, 5200) * e * (.35 + .65 * np.abs(wander(d, 38))), 0, -5), (whistle(d, 900 + 2300 * u ** 1.6, .015, 30, .3, e ** 1.8), 0, -12),
            (air(d, 6200, .5, e ** 1.4), 0, -11), (air(d, 130 + 40 * u, .4, e), 0, -10),
            (strike(d, [1180, 1893, 3021, 4466], [0, -3, -6, -10], [.10, .08, .05, .03], .0003, .01), 0, -12))          # copper, touched as it begins
    return room(y, wet=-18)


def gather_arcane(go):
    """A gem turns in two rings of marks: the light is drawn in, and beats quicker."""
    d, t, u, e = swell(go, 1.6, .10)
    beat = .5 + .5 * np.sin(by(9 + 15 * u, d))
    other = .5 + .5 * np.sin(by(6.3 + 11 * u, d) + 1.7)
    y = mix(d, (_bent(note("D4") * 2 ** (.5 * u - .5), 1.414, 1.8 * u, d) * e * (.45 + .55 * beat) + .8 * _bent(note("A4") * 2 ** (.5 * u - .5), 1.414, 1.5 * u, d) * e * (.45 + .55 * other), 0, 0),
            (_bent(note("D6") * 2 ** (.4 * u - .4), 2.0, .7, d) * e ** 1.8 * beat, 0, -10), (air(d, 5200 * (.32 ** (1 - u)), .30, e ** 1.3 * (.55 + .45 * other)), 0, -5),
            (sweet(d, ("D7", "A6", "F7", "C7"), 26, (.03, .09), (.1, .95)) * np.clip(e * 2.2, 0, 1), 0, -9), (air(d, 160, .5, e), 0, -12))
    return room(y, wet=-14, long=.45)


def gather_light(go):
    """Petals of brass shut round a white light: soft voices come up, and each petal is heard as it shuts."""
    d, t, u, e = swell(go, 1.4, .10)
    y = mix(d, ((voice(note("D4"), d, go * .9, .06) + voice(note("A4"), d, go * .9, .06)) * (.3 + .7 * u), 0, 0), (whistle(d, note("D6"), .002, 6, .08, e ** 1.4), 0, -7), (whistle(d, note("A6"), .002, 6, .08, e ** 1.9), 0, -10),
            (air(d, 3600 + 2600 * u, .5, e ** 1.6), 0, -9), (np.sin(by(note("D3"), d)) * e, 0, -9))
    for at, nm, lv in ((.10, "D5", -13), (.33, "F5", -11), (.62, "A5", -10), (.94, "D6", -7)):
        y = mix(d, (y, 0, 0), (chime(note(nm), min(.7, d), .10, -26), at * go, lv))
    return room(y, wet=-13, long=.5)


def gather_earth(go):
    """The ground lets six slabs go: it groans under them, and grit runs off."""
    d, t, u, e = swell(go, 1.3, .16)
    y = mix(d, (air(d, 58 + 32 * u, .42, e * (.7 + .3 * wander(d, 15))), 0, -4), (unit(band(white(d), 130, 900)) * e * rough(d, 30 + 0, .75), 0, 0), (grains(d, 90 + 230 * u, 210, 2400, (1.5, 4.5), 1.9) * np.clip(e * 2.2, 0, 1), 0, -2),
            (grains(d, 40 + 160 * u, 1700, 6200, (1.4, 4), 2.3) * np.clip(e * 2, 0, 1), 0, -8))
    for at, f, lv in ((.02, 1.05, -8), (.27, .95, -6), (.52, .85, -5)):
        y = mix(d, (y, 0, 0), (hit(.16, touches(4, .02, .02, .0012), matter(170 * f, 2400 * f, 50, -3, (.045, .009))), at * go, lv))
    return room(warm(y, 1.8), wet=-18)


def gather_void(go):
    """A hole that the world falls into: air and grit go the wrong way, down and in, and it hums under them."""
    d, t, u, e = swell(go, 2.0, .07)
    f = 98 * 2 ** (-.45 * u)
    low_ = np.sin(by(f, d)) + .7 * np.sin(by(f * 1.023, d)) + .35 * np.sin(by(f * 3.01, d)) + .22 * np.sin(by(f * 5.03, d))
    y = mix(d, (air(d, 3400 * (.085 ** (u ** .8)), .75, e ** 1.1 * (.75 + .25 * wander(d, 22))), 0, 0), (low_ * e, 0, -2), (grains(d, 16 + 210 * u ** 2, 700, 6200, (2, 8), 2.2)[::1] * np.clip(e * 2.6, 0, 1), 0, -8),
            (_bent(330 * 2 ** (-u), 1.07, 2.5 * u, d) * e ** 1.7, 0, -9))
    return room(y, wet=-12, long=.6, hi=3200)


def gather_mend(go):
    """A sprig grows in the hand: leaves open one by one, and a bud."""
    d, t, u, e = swell(go, 1.1, .20, .07)
    puffs = np.zeros(n_(d))
    for i in range(6):
        puffs += np.exp(-.5 * ((t - go * (.05 + .15 * i)) / .022) ** 2) * (.6 + .4 * u)
    y = mix(d, (rustle(d, puffs, 1900, 8800, 620), 0, -5), (air(d, 900 + 1500 * u, .6, e), 0, -8), (_soft(note("D5"), d, .16, .02), .02 * go, -4), (_soft(note("A5"), d, .16, .02), .42 * go, -2), (_soft(note("D6"), d, .16, .02), .80 * go, 0),
            (bubble(620, .5) if go < .6 else bubble(520, .5), .80 * go, -9), (_soft(note("D4"), d, .4, .06), 0, -8))
    return room(y, wet=-13, long=.55)


def gather_dusk(go):
    """The same sprig, withered: the leaves are dry, the notes go down, and a drop falls."""
    d, t, u, e = swell(go, 1.2, .18, .07)
    y = mix(d, (rustle(d, (.35 + .65 * np.abs(wander(d, 15))) * e, 1400, 6200, 520), 0, -4), (air(d, 1500 - 900 * u, .6, e), 0, -5), (_soft(note("A4"), d, .2, .02), .02 * go, -3), (_soft(note("F4"), d, .2, .02), .40 * go, -2), (_soft(note("D4"), d, .2, .02), .78 * go, 0),
            ((voice(note("D3"), d, go * .8, .08, (330, 720, 2200)) * u), 0, -4), (bubble(430, .3), .9 * go, -7))
    return room(y, wet=-13, long=.6, hi=3200)


def gather_steel(go):
    """A weapon is raised: the grip, and a glint that runs along the edge to its point."""
    f = rnd(.94, 1.06)
    d, t, u, e = swell(go, 1.8, .05, .05)
    glint = np.exp(-.5 * ((u - .86) / .13) ** 2)
    y = mix(d, (steel(d, .15 * e + .85 * glint * np.where(t < go, 1, 0), 2300 * f, 12000, 30, (.10, .04)), 0, 0), (air(d, lines(d, (0, 420 * f), (go, 900 * f), (d, 700)), .7, e * (.8 + .2 * wander(d, 20))), 0, -5),
            (creak(d, 60 + 40 * u, (330 * f, 760 * f, 1500 * f), (0, -4, -9), (.010, .007, .004)) * np.exp(-t / (.25 * go + .05)), 0, -11), (snap(.03, 700, 3200, .004), 0, -14),
            (strike(d, [note("A6") * f, note("D7") * f * 1.004, 5210 * f], [0, -2, -7], [.09, .07, .04], .0002), .80 * go, -8))
    return room(y, wet=-20)


def gather_dig(go):
    """An animal digs itself in: two rakes through the earth, the weight behind them, pebbles that hop."""
    f = rnd(.92, 1.08)
    d, t, u, e = swell(go, 1.2, .18, .06)
    rake = np.zeros(n_(d))
    for at, w, g in ((.13, .055, .75), (.55, .07, 1.0)):
        rake += g * np.exp(-.5 * ((t - at * go) / (w * (go / .4) ** .5)) ** 2)
    y = mix(d, (unit(band(white(d), 520 * f, 4600)) * rake * rough(d, 85, .75), 0, 0), (grains(d, 40 + 520 * rake, 380, 4200, (1.4, 4.5), 1.9), 0, -1), (air(d, 110 * f, .5, rake), 0, -4),
            (thump(.2, 135 * f, 66 * f, .015, .035, .003, 2.0), .10 * go, -6), (thump(.2, 125 * f, 60 * f, .015, .04, .003, 2.0), .52 * go, -4), (grains(d, 14 + 60 * u, 1400, 5600, (2, 5), 2.2), 0, -9))
    return room(y, wet=-19)


def gather_bow(go, dead=False):
    """A bow is drawn: the arrow slides along the wood, the limbs creak under the pull, and it is held. dead: rotten wood, a string of gut."""
    f = rnd(.95, 1.06) * (.74 if dead else 1)
    d, t, u, e = swell(go, .8, .30, .03, .06)
    pull = np.clip(1.15 - u, .12, 1)
    y = mix(d, (creak(d, (26 if dead else 38) + (50 if dead else 95) * u ** 1.4, (310 * f, 742 * f, 1290 * f, 2350 * f), (0, -2, -5, -10), (.013, .009, .006, .003), .5 if dead else .22) * (.35 + .65 * e), 0, 0),
            (unit(band(white(d), 2100 * f, 7200)) * pull * e * (.7 + .3 * wander(d, 40)), 0, -7), (string(146.8 * f, d, .08, .5, .8) * np.linspace(.6, 1.0, n_(d)), 0, -13), (snap(.02, 900, 4500, .003), 0, -11))
    if dead:
        y = mix(d, (y, 0, 0), (hit(.2, touches(6, .06, .06, .0004), matter(820, 5200, 24, -1.5, (.020, .006))), .05 * go, -5), (hit(.2, touches(5, .06, .06, .0004), matter(700, 4800, 24, -1.5, (.020, .006))), .62 * go, -6))
    return room(y, wet=-20)


def gather_spear(go):
    """A long shaft is drawn back over the shoulder: hide and wood, feathers in the air, a breath held."""
    d, t, u, e = swell(go, 1.1, .16, .05)
    y = mix(d, (air(d, 260 + 420 * hump(d, go * .55), .7, hump(d, go * .55) ** 1.4), 0, 0), (creak(d, 32 + 42 * u, (240, 570, 1130), (0, -3, -8), (.016, .010, .006), .35) * (.3 + .7 * u), 0, -4),
            (rustle(d, (.5 + .5 * np.sin(by(15, d))) * e, 900, 5200, 260), 0, -8), (hit(.2, touches(3, .012, .015, .0008), matter(240, 2600, 30, -3, (.05, .01))), 0, -7), (air(d, 1500, .5, e ** 2.2), 0, -10))
    return room(y, wet=-19)


def gather_stone(go):
    """A boulder comes up out of its bed: it grinds, the earth lets go, and it is on the shoulder."""
    d, t, u, e = swell(go, 1.0, .25, .05)
    y = mix(d, (unit(band(white(d), 160, 1100)) * e * rough(d, 26, .85), 0, 0), (grains(d, 190 * (1 - .5 * u), 260, 3200, (1.5, 5), 1.8), 0, -2), (air(d, 74, .45, e), 0, -4),
            (hit(.3, touches(6, .03, .03, .0014), matter(140, 2300, 70, -3, (.06, .010))), .20 * go, -3), (thump(.25, 118, 54, .02, .05, .003, 2.2), .86 * go, -4), (creak(d, 45, (290, 640), (0, -5), (.012, .008), .4) * u, 0, -12))
    return room(warm(y, 1.6), wet=-18)


def gather_bomb(go):
    """A fuse is lit and burns down in the hand: the match, then it spits, and hurries."""
    d, t, u, e = swell(go, .45, .55, .05)
    lit = np.clip((t - .05) / .07, 0, 1)
    y = mix(d, (air(d, 5200 + 1900 * u, .45, lit * e * (.45 + .55 * np.abs(wander(d, 46)))), 0, 0), (grains(d, (60 + 230 * u) * lit + 1, 2300, 11500, (2, 8), 2.2), 0, 1), (air(d, 900 + 500 * u, .6, lit * e * (.5 + .5 * np.abs(wander(d, 25)))), 0, -8),
            (mix(.16, (unit(band(white(.16), 1500, 8500)) * lines(.16, (0, .5), (.03, 1), (.16, 0)) * rough(.16, 130, .6), 0, 0), (snap(.03, 1200, 7000, .003), .03, 2)), 0, 0), (strike(.2, [980, 1890, 3120], [0, -3, -8], [.035, .025, .012], .0004, .01), .015, -10))
    return room(y, wet=-20)


def gather_web(go):
    """Thread is wound to a knot between quick hands: it sticks, and lets go, and sticks."""
    d, t, u, e = swell(go, .8, .3, .05)
    y = np.zeros(n_(d))
    for i, at in enumerate((.10, .30, .50, .72, .92)):
        k = .085
        s = mix(k, (whistle(k, lines(k, (0, 900 + 120 * i), (k, 2300 + 260 * i)), .03, 60, .5, hump(k, .055, 1.2, 1.0)), 0, -4), (grains(k, 520, 1600, 7200, (1.2, 3.2), 1.8) * hump(k, .05), 0, 0), (snap(.02, 1700, 6500, .002), .055, -5))
        put(y, peak(s), at * go - .04 if at * go > .04 else 0, db(-6 + 1.3 * i))
    y = mix(d, (y, 0, 0), (creak(d, 120 + 90 * u, (610, 1320, 2600), (0, -4, -9), (.006, .004, .002), .5) * e, 0, -8), (air(d, 2600, .6, e * .7), 0, -14))
    return room(y, wet=-19)


def gather_spores(go):
    """Toadstools shoot up and swell till they squeak."""
    d, t, u, e = swell(go, 1.1, .2, .06)
    y = mix(d, *[(bubble(rnd(230, 420), .45), at * go, -4 + 2 * i) for i, at in enumerate((.02, .20, .38, .60))],
            (creak(d, 70 + 150 * u ** 1.5, (520, 1180, 2050), (0, -3, -8), (.007, .005, .003), .3) * e, 0, -3), (whistle(d, 420 + 520 * u ** 1.4, .02, 22, .5, e ** 1.5), 0, -6), (air(d, 700, .7, e), 0, -7), (rustle(d, .5 * e, 900, 4800, 240), 0, -9))
    return room(y, wet=-17)


def gather_song(go):
    """A hand on the strings: notes jump out of them one after another."""
    d, t, u, e = swell(go, .5, .7, .08, .16)
    y = mix(d, *[(string(note(nm), max(.1, d - at * go), .22, .2, 1.1), at * go, lv) for at, nm, lv in ((0, "D4", -2), (.22, "A4", -2), (.44, "D5", -1), (.68, "F5", 0), (.90, "A5", 0))], (air(d, 1800, .6, e * u), 0, -15))
    return room(y * np.where(t < go, 1, np.exp(-np.maximum(t - go, 0) / .07)), wet=-14, long=.5)


# ================================================================================================ what flies, and passes
# A bolt is on its way about a third of a second and crosses the picture: it leaves with a push, is loudest as it goes by in the
# middle of its way, and is heard lower from there on. What it lands as comes after it.

def _flight(d, at=None, near=.075, deep=.13):
    t = tt(d)
    loud_, ratio = going(d, d * .46 if at is None else at, near, deep)
    return t, loud_ * np.clip(t / .004, 0, 1) * np.clip((d - t) / .06, 0, 1), ratio


def fly_fire():
    d = rnd(.38, .42)
    t, e, r = _flight(d)
    lap = .62 + .38 * np.sin(by(21, d) + rnd(0, 6)) * (.5 + .5 * wander(d, 16))
    y = mix(d, (air(d, 760 * r ** 2, .72, e * lap), 0, 0), (air(d, 150 * r, .5, e), 0, -5), (air(d, 3300 * r ** 2, .55, e ** 1.4 * lap), 0, -8), (grains(d, 130 * e + 4, 1500, 8500, (2, 7), 2.3) * np.clip(1.6 * e, 0, 1), 0, -5),
            (thump(.2, 150, 62, .02, .045, .002, 2.4), 0, -4), (air(.14, lines(.14, (0, 1700), (.14, 600)), .7, fall(.14, .03, .002)), 0, -4))
    return room(warm(y, 1.4), wet=-18)


def fly_ice():
    d = rnd(.34, .38)
    t, e, r = _flight(d, near=.06, deep=.10)
    y = mix(d, (air(d, 5600 * r ** 2, .24, e), 0, 0), (air(d, 1500 * r, .4, e), 0, -6), (whistle(d, 2349 * r, .006, 30, .25, e), 0, -8), (grains(d, 190 * e + 6, 3200, 11000, (8, 26), 2.1) * np.clip(1.5 * e, 0, 1), 0, -4),
            (hit(.2, touches(3, .004, .01, .0002), matter(1900, 11000, 30, -1, (.05, .016))), 0, -4), (snap(.03, 1800, 9000, .003), 0, -8))
    return room(y, wet=-16)


def fly_storm():
    """A dart of copper that goes in jumps: a crack at each, and the air burnt between them (100, 200 and 350 ms)."""
    d = .42
    t, e, r = _flight(d, near=.10)
    y = mix(d, (arcs(d, 34 * e + 8, 1500, 10500) * np.clip(1.5 * e, .2, 1), 0, -2), (air(d, 2300 * r ** 2, .5, e), 0, -6), (whistle(d, 1250 * r ** 3, .03, 60, .5, e), 0, -11))
    for at, lv in ((0, -3), (.10, -1), (.20, 0), (.335, -4)):
        k = .10
        z = mix(k, (unit(band(white(k), 1100, 9500)) * fall(k, .010, .0006) * rough(k, 300, .7), 0, 0), (band(np.sign(np.sin(by(lines(k, (0, 190), (k, 90)), k))), 300, 3800) * fall(k, .018, .001), 0, -5), (snap(.02, 2200, 13000, .0012), 0, -4))
        y = mix(d, (y, 0, 0), (z, at + rnd(-.004, .004) if at else 0, lv))
    return room(y, wet=-18)


def fly_arcane():
    """It hums past, two notes that lean on one another, and draws its tail behind it."""
    d = rnd(.40, .44)
    t, e, r = _flight(d, deep=.17)
    beat = .62 + .38 * np.sin(by(23, d))
    y = mix(d, (_bent(note("D5") * r ** 2, 1.414, 1.5 * e, d) * e * beat, 0, 0), (_bent(note("A4") * r ** 2, 2.0, 1.1, d) * e, 0, -4), (air(d, 2500 * r ** 2, .4, e), 0, -3), (sweet(d, ("D7", "A6", "F7"), 40, (.03, .08), (.25, .95)), 0, -10),
            (snap(.04, 900, 7000, .004), 0, -8), (np.sin(by(lines(d, (0, note("A5")), (.06, note("D5")), (d, note("D5"))), d)) * fall(d, .04, .001), 0, -5), (air(d, 170 * r, .5, e), 0, -10))
    return room(y, wet=-15, long=.45)


def fly_light():
    """A shaft of light goes over: a high clear line with a breath of voices in it."""
    d = rnd(.40, .44)
    t, e, r = _flight(d, near=.09, deep=.035)
    y = mix(d, (sum(np.sin(by(note(nm) * r * k, d)) * g for nm, g in (("D6", 1.0), ("A6", .55), ("D7", .22)) for k in (.997, 1.004)) * e, 0, 0), (air(d, 5200 * r ** 3, .45, e), 0, -5), (chime(note("D6"), .4, .07, -20), 0, -5),
            (voice(note("D5"), d, .06, .16) * e, 0, -6), (air(d, 900 * r, .5, e), 0, -9))
    return room(y, wet=-13, long=.5)


def fly_void():
    """A hole on its way: what is round it falls into it as it goes, so it is heard to breathe in."""
    d = .50
    t = tt(d)
    e = lines(d, (0, .25), (.30, 1), (.46, .85), (d, 0)) ** 1.6 * np.clip(t / .004, 0, 1)
    y = mix(d, (air(d, lines(d, (0, 2600), (.40, 380), (d, 260)), .7, e * (.7 + .3 * np.sin(by(17, d)))), 0, 0), (np.sin(by(lines(d, (0, 118), (.4, 74), (d, 66)), d)) * e + .5 * np.sin(by(lines(d, (0, 121), (.4, 77), (d, 69)) * 3, d)) * e, 0, -2),
            (_bent(lines(d, (0, 392), (d, 220)), 1.07, 2.6, d) * e, 0, -9), (grains(d, 150 * e + 2, 600, 5200, (2, 7), 2.1), 0, -8), (whump(.2, 120, 52, .02, .04), 0, -7))
    return room(y, wet=-13, long=.5, hi=3200)


def fly_mend():
    """The flower lets go of the hand and sails over: leaves, and a small tune under them."""
    d = .46
    t, e, r = _flight(d, d * .5, .13, .03)
    y = mix(d, (rustle(d, e * (.55 + .45 * np.sin(by(13, d))), 2000, 8500, 420), 0, -2), (air(d, 1500 * r ** 2, .6, e), 0, -3), (_soft(note("A5"), .4, .10), 0, -3), (_soft(note("D6"), .36, .10), .10, -2), (_soft(note("F6"), .3, .09), .20, -5))
    return room(y, wet=-13, long=.5)


def fly_dusk():
    d = .48
    t, e, r = _flight(d, d * .5, .13, .06)
    y = mix(d, (rustle(d, e * (.5 + .5 * np.sin(by(9, d))), 1100, 5200, 380), 0, -3), (air(d, 700 * r ** 2, .6, e), 0, 0), (_soft(note("A4"), .4, .12), 0, -3), (_soft(note("F4"), .36, .12), .11, -2), (_soft(note("D4"), .3, .12), .22, -3), (np.sin(by(note("D3") * r, d)) * e, 0, -6))
    return room(y, wet=-13, long=.55, hi=3000)


def fly_arrow(w):
    """The string, the limbs, and the shaft goes by with its feathers fluttering. w: a fully drawn one."""
    f = rnd(.95, 1.06) * (1 - .08 * w)
    d = .38 + .05 * w
    t, e, r = _flight(d, d * .44, .045 + .015 * w, .20)
    flut = .55 + .45 * np.sin(by(118 * r * f, d))
    y = mix(d, (snap(.03, 1900, 9000, .0024), 0, -4), (string(155.6 * f, .3, .040 + .025 * w, .46, 1.5), 0, -2 + w), (strike(.15, [360 * f, 610 * f, 980 * f], [0, -3, -8], [.018, .012, .008], .0004, .03), 0, -5), (thump(.16, 150 * f, 78 * f, .012, .03 + .02 * w, .001, 2.0), 0, -8 + 3 * w),
            (air(d, 3100 * f * r ** 2, .42, e * flut), 0, -1), (whistle(d, 1750 * f * r ** 2, .02, 70, .4, e), 0, -8), (air(d, 900 * r, .5, e), 0, -8 + 2 * w))
    return room(press(y, 3), wet=-18)


def fly_bone():
    """The dead one's: a slack string, a shaft that is not straight and wobbles as it goes."""
    d = .46
    t, e, r = _flight(d, d * .48, .07, .18)
    wob = .5 + .5 * np.sin(by(27, d))
    y = mix(d, (string(110, .3, .035, .46, 1.0), 0, -1), (hit(.2, touches(4, .02, .02, .0005), matter(620, 4600, 24, -2, (.022, .006))), 0, -2), (air(d, 1900 * r ** 2, .5, e * (.4 + .6 * wob)), 0, 0), (whistle(d, 1050 * r ** 2 * (1 + .03 * np.sin(by(27, d))), .03, 50, .5, e), 0, -6), (creak(d, 70, (640, 1300), (0, -4), (.006, .004), .5) * e, 0, -10))
    return room(press(y, 3), wet=-17)


def fly_spear():
    """A man's length of ash: the heave of the shoulder, then it goes over, slow and heavy, hide strips beating."""
    d = .56
    t, e, r = _flight(d, .28, .10, .16)
    y = mix(d, (swing(.26, .12, 620, .9, -14, (.55, -5), 1.3, 1.2), 0, -3), (air(d, 820 * r ** 2, .55, e * (.7 + .3 * np.sin(by(31, d)))), 0, 0), (air(d, 190 * r, .5, e), 0, -3), (rustle(d, e * (.5 + .5 * np.sin(by(31, d))), 1100, 5600, 320), 0, -7), (whistle(d, 470 * r ** 2, .03, 40, .4, e), 0, -7))
    return room(y, wet=-18)


def fly_stone():
    """A boulder thrown: it turns over as it goes, and each turn is heard; crumbs come off it."""
    d = .54
    t, e, r = _flight(d, .27, .11, .15)
    turn = .45 + .55 * np.maximum(0, np.sin(by(8.5, d) + .6))
    y = mix(d, (air(d, 330 * r ** 2, .6, e * turn), 0, 0), (air(d, 95 * r, .45, e), 0, -3), (air(d, 1300 * r ** 2, .5, e * turn), 0, -8), (grains(d, 90 * e + 6, 400, 3600, (1.5, 5), 1.9), 0, -6), (swing(.24, .11, 420, .9, -16, None, 1.3, 1.2), 0, -6), (creak(.2, 40, (260, 560), (0, -5), (.014, .009), .4) * fall(.2, .05, .002), 0, -10))
    return room(y, wet=-18)


def fly_bomb():
    """It goes over in a bow, its fuse spitting: heard rise, hang, and come down."""
    d = .50
    t = tt(d)
    e = lines(d, (0, .8), (.2, .55), (.42, 1), (d, 0))
    y = mix(d, (air(d, 5600 * (1 + .18 * np.sin(np.pi * t / d)), .45, e * (.5 + .5 * np.abs(wander(d, 48)))), 0, 0), (grains(d, 240 * e, 2400, 11500, (2, 8), 2.1), 0, 0), (whistle(d, 520 * (1 + .30 * np.sin(np.pi * np.clip(t / .46, 0, 1))), .02, 24, .4, e), 0, -8),
            (air(d, 480, .6, e * (.5 + .5 * np.sin(by(9, d)))), 0, -5), (swing(.2, .09, 760, .9, -12, None, 1.2, 1.2), 0, -6))
    return room(y, wet=-19)


def fly_web():
    """The knot bursts open on its way: threads whip out of it, and the net beats in the air."""
    d = .54
    t, e, r = _flight(d, .30, .13, .08)
    y = mix(d, (air(d, 1300 * r ** 2, .7, e * (.45 + .55 * np.maximum(0, np.sin(by(24, d))) ** .7)), 0, 0), (rustle(d, e, 2400, 9500, 420), 0, -6))
    for i, at in enumerate((.02, .06, .11, .15, .20)):
        k = .09
        y = mix(d, (y, 0, 0), (mix(k, (whistle(k, lines(k, (0, 1300 + 260 * i), (k, 3600 + 300 * i)), .02, 60, .4, hump(k, .055, 1.2, 1)), 0, 0), (snap(.02, 2200, 9000, .0016), .056, -2)), at, -7))
    return room(y, wet=-18)


def fly_song():
    d = .50
    t, e, r = _flight(d, .24, .13, .02)
    y = mix(d, *[(string(note(nm), .4, .13, .2, 1.2), at, lv) for at, nm, lv in ((0, "D5", -1), (.06, "F5", -1), (.12, "A5", 0), (.18, "D6", -2))], (air(d, 2100 * r ** 2, .6, e), 0, -8), (sum(np.sin(by(note(nm) * r, d)) for nm in ("A5", "D6")) * e, 0, -8))
    return room(y, wet=-13, long=.5)


# ================================================================================================ what the new landings hit with
# As with cut() and its kind: the whole of the contact and nothing of the weight under it or of what was hit, which the fight lays
# under it. w: 0 a light one, 1 a heavy one: longer, lower, rougher.

def slash(w):
    """A great sword: a wide edge goes through and out at the other side, and sings after it."""
    f = rnd(.92, 1.08) * (1 - .14 * w)
    d, k = .34 + .26 * w, .16 + .07 * w
    y = mix(d, (snap(.03, 2200 * f, 12000, .0030), 0, -6), (unit(band(white(d), 1100 * f, 6200 * f)) * ebb(d, .014 + .008 * w, .055 + .03 * w, .30) * rough(d, 105, .6), 0, 0),
            (air(k, lines(k, (0, 3600 * f), (k, 900 * f)), .55, ebb(k, .035, .07, .5, .004) * rough(k, 80, .5)), .003, -1), (hit(d, touches(7 + 3 * w, .05 + .02 * w, .035, .0011), matter(190 * f, 2800 * f, 80, -2, (.038 + .012 * w, .009))), 0, -3 + w),
            (hit(d, touches(3, .012, .02, .00012), matter(1250 * f, 9000, 34, -1.2, (.13 + .09 * w, .035), ((1410 * f, 4, .2), (2290 * f, 5, .2)))), .002, -8 + 3 * w), (thump(.3, 205 * f, 84 * f, .016, .034 + .03 * w, .001, 2.2), .001, -7 + 3 * w))
    return room(press(y, 4), wet=-14)


def iron(w):
    """A mass of iron: it does not ring like a bell, it clangs, and every plate of it at its own height."""
    f = rnd(.93, 1.07) * (1 - .12 * w)
    d = .46 + .34 * w
    h = [287, 463, 741, 1106, 1530, 2210, 3040, 4120, 5600]
    y = mix(d, (snap(.04, 900, 9500, .0036), 0, -4), (strike(d, [x * f * k for x in h for k in (rnd(.982, .996), rnd(1.004, 1.018))], [v - rnd(0, 3) for v in (-7, -3, 0, -1, -2, -4, -6, -9, -13) for _ in (0, 1)], [v * rnd(.55, 1.0) for v in (.13 + .10 * w, .15 + .10 * w, .14 + .09 * w, .12 + .07 * w, .10 + .05 * w, .08, .06, .04, .025) for _ in (0, 1)], .00025, .0, .006 + .01 * w), 0, 0),
            (hit(d, touches(5 + 2 * w, .03, .03, .0006), matter(330 * f, 6200 * f, 70, -2, (.09 + .04 * w, .018))), 0, -2), (thump(.4, 175 * f, 62 * f, .018, .05 + .03 * w, .0012, 2.6), 0, -4 + 2 * w), (unit(band(white(.2), 500, 4200)) * ebb(.2, .010, .04, .25) * rough(.2, 120, .6), 0, -4),
            (grains(d, lines(d, (0, 30), (.04, 170), (d, 4)), 3200, 11000, (5, 16), 2.2), .01, -11 + 2 * w))
    return room(press(y, 4), wet=-14)


def pick(w):
    """A pick's point: a hard tick of steel, and the stone behind it splits."""
    f = rnd(.94, 1.07) * (1 - .10 * w)
    d = .34 + .20 * w
    y = mix(d, (snap(.02, 2600, 13500, .0018), 0, -3), (strike(d, [2140 * f, 3390 * f, 4870 * f, 6920 * f], [0, -2, -5, -9], [.07 + .05 * w, .055 + .03 * w, .035, .02], .00007, .008), 0, -2),
            (hit(d, touches(5 + 2 * w, .03, .03, .0004), matter(420 * f, 5600 * f, 70, -2, (.034 + .01 * w, .008), ((880 * f, 4, .3), (1900 * f, 3, .3)))), 0, 0), (thump(.2, 220 * f, 104 * f, .012, .03 + .02 * w, .001, 2.2), 0, -7 + 3 * w),
            (grains(d, lines(d, (0, 40), (.03, 300), (d, 5)), 700, 6200, (2, 6), 1.8), .008, -5 + w))
    return room(press(y, 4), wet=-14)


def lash(w):
    """A limb comes over and cracks: the tip is faster than sound, then the length of it slaps down and is dragged off."""
    f = rnd(.94, 1.07) * (1 - .12 * w)
    d, k = .34 + .20 * w, .18 + .08 * w
    y = mix(d, (snap(.03, 1300, 15000, .0014, .0002), 0, 0), (unit(band(white(.08), 800 * f, 9000)) * ebb(.08, .006, .02, .3), 0, 0), (snap(.04, 500 * f, 3600, .006), rnd(.010, .014), -2), (hit(d, touches(4, .02, .02, .0018), matter(180 * f, 1700 * f, 50, -3, (.036 + .012 * w, .010))), .010, -2),
            (air(k, lines(k, (0, 2600 * f), (k, 520 * f)), .6, lines(k, (0, .2), (.05, 1), (k, 0), bend=1.3) * rough(k, 60, .5)), .02, -4), (thump(.25, 195 * f, 82 * f, .015, .036 + .03 * w, .0015, 2.2), .010, -6 + 3 * w))
    return room(press(y, 4), wet=-15)


def web():
    """A net shuts: soft, wide, and it sticks; the threads draw tight one after another."""
    d = .52
    y = mix(d, (unit(band(white(.12), 700, 5200)) * ebb(.12, .012, .04, .3, .0015) * rough(.12, 90, .5), 0, 0), (hit(.25, touches(6, .03, .03, .0022), matter(190, 1500, 40, -3, (.03, .010))), 0, -2),
            (creak(d, lines(d, (0, 70), (.3, 190), (d, 60)), (540, 1240, 2500, 4100), (0, -2, -6, -11), (.009, .006, .004, .002), .5) * lines(d, (0, .2), (.06, 1), (.28, .7), (d, 0)), 0, -2), (grains(d, lines(d, (0, 420), (.2, 160), (d, 10)), 1500, 7500, (1.2, 3.4), 1.8), 0, -4))
    for i, at in enumerate((.07, .13, .20)):
        k = .10
        y = mix(d, (y, 0, 0), (whistle(k, lines(k, (0, rnd(700, 900)), (k, rnd(1900, 2500))), .02, 50, .5, hump(k, .07, 1.2, .8)), at, -9 - i))
    return room(y, wet=-17)


def venom():
    """What goes in with the fangs: a squirt, a hiss where it burns, and it bubbles."""
    d = .62
    y = mix(d, (unit(band(white(.10), 1800, 8500)) * lines(.10, (0, .6), (.02, 1), (.10, 0)) * rough(.10, 170, .6), 0, -1), (air(d, lines(d, (0, 5200), (d, 7400)), .45, lines(d, (0, 0), (.03, .9), (.12, 1), (d, 0), bend=1.8) * (.6 + .4 * np.abs(wander(d, 34)))), 0, -1),
            (bubbles(d, lines(d, (0, 30), (.08, 60), (.35, 26), (d, 3)), 260, 1500, .18), .01, 0), (np.sin(by(lines(.14, (0, 300), (.14, 620)), .14)) * hump(.14, .04), 0, -8))
    return room(y, wet=-15)


def rime():
    """Cold on what is struck: it creeps out over it in needles."""
    d = .50
    y = mix(d, (grains(d, lines(d, (0, 420), (.05, 520), (.24, 160), (d, 6)), 2700, 11000, (7, 24), 1.9), 0, 0), (hit(d, touches(4, .03, .03, .0001), matter(2400, 11500, 34, -.6, (.09, .035))), 0, -3), (air(d, lines(d, (0, 6200), (d, 3600)), .28, fall(d, .12, .003)), 0, -6), (glass(note("D7"), .4, .07, -40), 0, -10), (glass(note("A6"), .4, .09, -40), .02, -10))
    return room(y, wet=-14, long=.4)


def hand():
    """A hand shuts: four fingers and a thumb, one just after another, and it squeezes."""
    d = .50
    y = np.zeros(n_(d))
    at = 0.0
    for i in range(5):
        f = rnd(.9, 1.12)
        put(y, peak(mix(.14, (hit(.13, touches(3, .006, .01, .0007), matter(360 * f, 4200 * f, 34, -2, (.030, .007), ((900 * f, 5, .25),))), 0, 0), (snap(.02, 1500, 7500, .0018), 0, -4))), at, db((0, -2, -1, -3, -1)[i]))
        at += rnd(.013, .022)
    y = mix(d, (y, 0, 0), (creak(.34, lines(.34, (0, 46), (.34, 88)), (430, 960, 1720), (0, -3, -8), (.011, .007, .004), .4) * hump(.34, .16), .07, -5), (thump(.25, 175, 76, .016, .045, .002, 2.2), .03, -5))
    return room(press(y, 4), wet=-15)


def bones():
    """Old bones fall out of one another: a rattle that runs down."""
    d = .62
    y = np.zeros(n_(d))
    at, gap = 0.0, .022
    while at < d - .16:
        f = rnd(.8, 1.25)
        put(y, peak(hit(.12, touches(2, .003, .005, .0003), matter(760 * f, 6200 * f, 20, -1.6, (.024, .006), ((1500 * f, 5, .2), (2700 * f, 4, .2))))), at, db(-9 * at / d + rnd(-7, 0)))
        at += gap * rnd(.6, 1.6)
        gap *= 1.10
    return room(press(y, 5), wet=-15)


def sand():
    """A handful of grit in the face: dry, wide, gone."""
    d = .38
    e = lines(d, (0, .8), (.012, 1), (.09, .45), (d, 0), bend=1.4)
    y = mix(d, (unit(band(white(d), 2600, 12000)) * e * rough(d, 75, .5), 0, 0), (grains(d, 900 * e, 1800, 9500, (1.1, 3), 1.7), 0, -1), (air(d, lines(d, (0, 1700), (d, 700)), .7, e), 0, -8), (grains(.3, lines(.3, (0, 0), (.08, 90), (.3, 10)), 900, 4200, (2, 5), 1.8), .08, -10))
    return room(y, wet=-20)


def splash(w):
    """Something thick bursts over him: a slap, a splash, and it runs down."""
    f = rnd(.94, 1.07) * (1 - .14 * w)
    d = .50 + .34 * w
    y = mix(d, (unit(band(white(.12), 480 * f, 5200)) * ebb(.12, .010, .035, .3, .001) * rough(.12, 100, .5), 0, 0), (bubbles(d, lines(d, (0, 260), (.06, 190), (.3, 46), (d, 6)), 190 * f, 1700 * f, .14), 0, 1), (hit(.3, touches(5, .03, .03, .0022), matter(120 * f, 1300 * f, 50, -3.4, (.05, .014))), 0, -1),
            (thump(.4, 165 * f, 58 * f, .024, .06 + .04 * w, .002, 2.4), 0, -4 + 2 * w), (air(d, lines(d, (0, 2600), (d, 800)), .7, fall(d, .09 + .05 * w, .004) * rough(d, 45, .5)), 0, -4), (bubbles(d, lines(d, (0, 0), (.16, 0), (.2, 26), (d, 10)), 170 * f, 640 * f, .28), 0, -4))
    return room(press(y, 3), wet=-14)


def door(w):
    """A whole door: planks, two bars of iron, and it splits."""
    f = rnd(.94, 1.07) * (1 - .10 * w)
    d = .52 + .22 * w
    y = mix(d, (hit(d, touches(6 + 2 * w, .03, .03, .0012), matter(130 * f, 2800 * f, 90, -2.6, (.075 + .02 * w, .010), ((205 * f, 6, .25), (410 * f, 5, .25), (690 * f, 4, .25)))), 0, 0), (snap(.05, 700, 6500, .0048), 0, -4), (thump(.4, 158 * f, 58 * f, .02, .055 + .03 * w, .0015, 2.4), 0, -4 + 2 * w),
            (strike(d, [905 * f, 1460 * f, 2330 * f, 3720 * f], [0, -2, -5, -9], [.10, .08, .05, .03], .0004, .01), 0, -9), (grains(.3, lines(.3, (0, 60), (.03, 260), (.3, 8)), 500, 4200, (1.8, 5), 1.7), .012, -6 + 2 * w), (hit(.3, touches(4, .05, .05, .0008), matter(260, 3600, 40, -2.6, (.05, .009))), .10, -11 + 2 * w))
    return room(press(y, 4), wet=-14)


def ram(w):
    """A hard head at a run: bone, all of the weight behind it, and the ground torn up under the feet."""
    f = rnd(.93, 1.07) * (1 - .10 * w)
    d = .46 + .24 * w
    y = mix(d, (hit(.2, touches(2, .004, .008, .0006), matter(410 * f, 3900 * f, 40, -2.2, (.045, .008), ((620 * f, 7, .2), (1240 * f, 5, .2)))), 0, 0), (thump(.45, 178 * f, 52 * f, .022, .075 + .03 * w, .0015, 2.8), 0, 0), (snap(.05, 900, 5200, .005), 0, -5),
            (unit(band(white(.3), 180, 2200)) * ebb(.3, .014, .06, .28) * rough(.3, 70, .6), 0, -2), (grains(d, lines(d, (0, 30), (.05, 190), (.25, 70), (d, 5)), 300, 3800, (1.5, 5), 1.8), .015, -5), (air(.4, lines(.4, (0, 760), (.4, 210)), .7, fall(.4, .09, .006)), 0, -6))
    return room(press(y, 4), wet=-14)


def spear():
    """A spear goes in and stands: the point, the wood behind it, the long shaft shaking itself still, and at the end it drops."""
    d = .98
    f = rnd(.95, 1.05)
    t = tt(.7)
    shake = sum(np.sin(2 * np.pi * h * f * t + rnd(0, 6)) * g for h, g in ((131, 1), (147, .8), (262, .5), (418, .3)))
    shake = shake * (.35 + .65 * np.sin(by(lines(.7, (0, 19), (.7, 12)), .7)) ** 2) * np.exp(-t / .16)
    y = mix(d, (snap(.02, 2200, 12000, .0024), 0, -4), (hit(.3, touches(4, .012, .015, .0007), matter(240 * f, 4200 * f, 70, -2.4, (.05, .008), ((330 * f, 6, .2), (640 * f, 5, .25)))), 0, 0), (unit(band(white(.14), 700, 4800)) * ebb(.14, .008, .03, .25), 0, -3), (thump(.3, 185 * f, 74 * f, .015, .05, .0012, 2.4), 0, -4), (shake, .006, -5),
            (hit(.25, touches(4, .03, .04, .0009), matter(260, 3000, 40, -2.6, (.05, .009))), .715, -15))
    return room(press(y, 4), wet=-14)


def spray():
    """A stream of fire washes over him from one side, a third of a second of it, and small flames stay."""
    d = 1.05
    e = lines(d, (0, .75), (.03, 1), (.26, .85), (.42, .25), (d, 0)) * (.7 + .3 * wander(d, 24))
    y = mix(d, (air(d, lines(d, (0, 1500), (.2, 900), (d, 420)), .9, e * rough(d, 60, .4), grain=512), 0, 0), (air(d, 4200, .7, e ** 1.3), 0, -6), (air(d, 135, .5, e), 0, -4), (unit(band(white(.1), 600, 6000)) * ebb(.1, .012, .04, .3, .001), 0, -3), (grains(d, lines(d, (0, 90), (.1, 230), (.5, 120), (d, 14)), 1500, 9000, (2, 7), 2.1), 0, -4),
            (thump(.3, 150, 58, .02, .05, .002, 2.4), 0, -5))
    return room(warm(y, 1.5), wet=-16, long=.4)


def blast(w):
    """A bomb of iron: the crack, the ground, and what was its shell comes down in pieces (670 and 750 ms)."""
    f = rnd(.95, 1.06) * (1 - .08 * w)
    d = 1.12
    y = mix(d, (snap(.05, 1000, 14000, .0044, .0002), 0, -2), (thump(.9, 168 * f, 34 * f, .040, .15 + .05 * w, .0012, 3.2), 0, 1), (air(.8, lines(.8, (0, 2200), (.05, 900), (.8, 190)), .95, ebb(.8, .045, .15, .4, .0015) * rough(.8, 52, .5), grain=512), 0, 0),
            (unit(band(white(.4), 400, 6000)) * ebb(.4, .012, .06, .28) * rough(.4, 95, .6), 0, -2), (strike(.5, [640 * f, 1070 * f, 1790 * f, 2960 * f], [0, -1, -4, -8], [.10, .09, .06, .04], .0003, .02), .004, -9), (grains(d, lines(d, (0, 40), (.06, 120), (.5, 60), (.70, 150), (d, 4)), 500, 5200, (2, 7), 1.8), .01, -6))
    for at, g in ((.665, 1.0), (.75, 1.2), (.86, .9)):
        y = mix(d, (y, 0, 0), (strike(.22, [1180 * g, 1910 * g, 3300 * g, 5100 * g], [0, -1, -4, -8], [.05, .045, .03, .02], .0002, .02), at, -13))
    return room(press(y, 3), wet=-12, long=.6)


def earth(w):
    """Rock on a body: the lump breaks, and half a second later its pieces come down (480, 670 and 780 ms)."""
    d = .98 + .12 * w
    f = rnd(.93, 1.07) * (1 - .08 * w)
    y = mix(d, (thump(.8, 150 * f, 43 * f, .03, .085 + .05 * w, .0015, 2.8), 0, -2), (hit(.6, touches(9 + 4 * w, .07 + .03 * w, .05, .0012), matter(170 * f, 3200 * f, 100, -3.0, (.040, .008), ((360 * f, 4, .4), (900 * f, 3, .4)))), 0, 0),
            (unit(band(white(.6), 260 * f, 2600 * f)) * ebb(.6, .015 + .006 * w, .07 + .03 * w, .25) * rough(.6, 70, .75), 0, -1), (snap(.04, 2000, 8000, .003), 0, -8), (grains(d, lines(d, (0, 180), (.09, 120), (.3, 40), (d, 4)), 260, 3800, (1.5, 5), 1.7), .004, -3),
            (air(.7, lines(.7, (0, 480), (.7, 200)), .7, fall(.7, .10 + .06 * w, .008)), .004, -7))
    for at, g, lv in ((.48, 1.25, -12), (.665, .95, -10), (.785, 1.4, -14)):
        y = mix(d, (y, 0, 0), (mix(.26, (hit(.24, touches(5, .03, .03, .001), matter(230 * g, 3000 * g, 50, -3, (.035, .008))), 0, 0), (grains(.24, lines(.24, (0, 260), (.24, 6)), 500, 4200, (1.5, 5), 1.7), .01, -3)), at + rnd(-.01, .01), lv + 2 * w))
    return room(press(y, 3), wet=-14, long=.45)


def storm(w):
    """Lightning on a body: it forks down, goes dark, and forks again another way a tenth of a second later; small arcs crackle on."""
    d = .72 + .26 * w
    f = rnd(.95, 1.06) * (1 - .08 * w)
    again = rnd(.105, .125)

    def fork(k, g):
        return mix(k, (snap(.03, 1500, 15000, .0018, .0002), 0, 0), (unit(band(white(k), 800 * f, 9500)) * ebb(k, .010 + .004 * w, .035 + .02 * w, .35) * rough(k, 210, .85), 0, 0), (band(np.sign(np.sin(by(lines(k, (0, 150 * g), (.05, 92 * g), (k, 70 * g)), k))), 240, 3600) * fall(k, .030 + .02 * w, .0008), 0, -5))
    y = mix(d, (fork(.32, 1), 0, 0), (fork(.28, 1.2), again, -4), (thump(.6, 172 * f, 46 * f, .028, .070 + .05 * w, .0012, 2.8), 0, -2 + w), (hit(.3, touches(4, .02, .02, .0008), matter(220 * f, 2600 * f, 50, -2.6, (.035, .008))), 0, -5),
            (arcs(d, lines(d, (0, 0), (.16, 26), (.45, 16), (d, 3)), 1700, 11000), 0, -8), (air(d, lines(d, (0, 2400), (d, 700)), .6, fall(d, .10 + .05 * w, .004)), 0, -8), (air(d, 6800, .4, fall(d, .09, .003)), 0, -11))
    return room(press(y, 4), wet=-14, long=.5)


def ice(w):
    """Spikes punch up out of him all at once; they stand, ring faintly, and two thirds of a second later they break."""
    d = 1.04 + .10 * w
    f = rnd(.93, 1.08) * (1 - .10 * w)
    goes = .70
    y = mix(d, (snap(.03, 2300, 14000, .0025), 0, -5), (snap(.03, 1500, 9000, .0035), rnd(.022, .030), -6), (hit(.6, touches(7 + 3 * w, .045, .035, .0005), matter(380 * f, 5200 * f, 90, -1.5, (.040, .012), ((820 * f, 5, .3), (1450 * f, 4, .3)))), 0, 0),
            (hit(.6, touches(4 + 2 * w, .05, .05, .0001), matter(2300 * f, 11500, 40, -.5, (.11 + .05 * w, .04))), .001, -4), (unit(band(white(.4), 1300, 9000)) * ebb(.4, .010, .05 + .03 * w, .25) * rough(.4, 130, .7), 0, -2), (grains(.6, lines(.6, (0, 60), (.03, 240), (.3, 40), (.6, 4)), 2600, 10500, (9, 28), 1.8), .006, -6),
            (thump(.35, 200 * f, 74 * f, .016, .045 + .035 * w, .001, 2.4), 0, -5 + 2 * w), (glass(note("D6"), .7, .16, -40), .03, -14),
            (mix(.32, (hit(.3, touches(6, .03, .03, .0002), matter(1100, 10500, 50, -1, (.06, .02))), 0, 0), (grains(.3, lines(.3, (0, 420), (.3, 6)), 2600, 11000, (8, 26), 1.7), .004, 0), (snap(.02, 2200, 12000, .002), 0, -6)), goes, -9 + 2 * w))
    return room(press(y, 4), wet=-13, long=.45)


def tear(w):
    """The void: the air is slit, everything near is pulled at the slit, and it folds shut (570 and 770 ms)."""
    d = .92 + .10 * w
    f = rnd(.95, 1.05) * (1 - .08 * w)
    pull = lines(d, (0, .25), (.10, .5), (.46, 1), (.50, .1), (d, 0)) ** 1.5
    y = mix(d, (unit(band(white(.14), 900 * f, 8000)) * ebb(.14, .010, .035, .35, .0004) * rough(.14, 240, .8), 0, 0), (snap(.03, 1800, 13000, .002), 0, -4), (thump(.7, 140 * f, 33 * f, .05, .12 + .05 * w, .001, 3.0), 0, 0), (_bent(lines(d, (0, 440), (.12, 175), (d, 92)) * f, 1.07, 3.2, d) * fall(d, .10 + .04 * w, .001), 0, -4),
            (air(d, lines(d, (0, 1700), (.46, 330), (d, 200)), .7, pull), 0, -5), (hit(.3, touches(5, .03, .03, .001), matter(150 * f, 2100 * f, 50, -3, (.05, .010))), 0, -3), (whump(.3, 118, 38, .02, .05), .50, -8 + w), (grains(d, lines(d, (0, 60), (.4, 120), (.5, 0), (d, 0)), 900, 6500, (2, 8), 2.1), 0, -10))
    return room(press(y, 3), wet=-13, long=.6, hi=3400)


def edge():
    """A trace of the void on another's blow: the air about it is cut, and shuts again."""
    d = .46
    y = mix(d, (unit(band(white(.10), 1400, 9000)) * ebb(.10, .006, .02, .35, .0004) * rough(.10, 260, .8), 0, -2), (_bent(lines(d, (0, 520), (.10, 196), (d, 98)), 1.07, 3.0, d) * fall(d, .07, .001), 0, 0), (thump(.4, 126, 40, .03, .08, .001, 2.8), 0, -1), (suck(d, .24, 260, 2600, .7, 2.2), 0, -5), (whump(.2, 110, 44, .02, .035), .24, -9))
    return room(y, wet=-13, long=.5, hi=3400)


def erupt():
    """It breaks out of the ground beneath him: the earth lifts, bursts, claws go up through it, and clods come down (780 ms)."""
    d = 1.02
    y = mix(d, (unit(band(white(.5), 160, 2600)) * ebb(.5, .024, .09, .35, .002) * rough(.5, 62, .7), 0, 0), (thump(.7, 150, 38, .035, .12, .0015, 3.0), 0, 0), (hit(.4, touches(10, .07, .06, .0014), matter(150, 2700, 90, -3, (.045, .009))), 0, -1), (snap(.04, 1300, 8000, .004), 0, -7), (grains(d, lines(d, (0, 120), (.08, 330), (.4, 90), (.74, 170), (d, 5)), 260, 4600, (1.4, 5), 1.8), 0, -1),
            (steel(.4, hump(.4, .08) ** 1.4, 1500, 9000, 24, (.06, .02)), .03, -9), (hit(.22, touches(5, .03, .03, .0012), matter(210, 2600, 50, -3, (.035, .008))), .775, -11))
    return room(press(y, 3), wet=-14, long=.45)


def splat():
    """A goblin arrives like a sack of wash; and then his boot, his spoon and his other boot."""
    d = 1.22

    def clink(a, k):
        return strike(k, [a, a * 2.76, a * 5.2], [0, -4, -10], [.05, .03, .015], .0002, .01)
    y = mix(d, (unit(band(white(.12), 300, 3800)) * ebb(.12, .012, .035, .3, .001), 0, 0), (hit(.35, touches(5, .03, .03, .0024), matter(120, 1300, 60, -3, (.055, .014))), 0, 0), (thump(.4, 170, 62, .025, .06, .0015, 2.6), 0, -2), (whistle(.30, lines(.30, (0, 1250), (.05, 700), (.16, 980), (.30, 560)), .01, 20, .2, lines(.30, (0, .4), (.03, 1), (.30, 0))), .03, -9),
            (hit(.2, touches(3, .01, .02, .0012), matter(220, 2100, 40, -3, (.03, .008))), .767, -11), (clink(1480, .3), .883, -11), (clink(1560, .3), .945, -15), (hit(.2, touches(3, .01, .02, .0012), matter(190, 1900, 40, -3, (.03, .008))), 1.0, -13), (clink(1510, .14), 1.05, -19))
    return room(press(y, 4), wet=-15)


# ================================================================================================ what a heavy one does to the ground
# It is heard after the blow, where the blow has gone: each begins softly a few hundredths of a second in.

def ground_quake():
    """Cracks run out, slabs jump and lie down again (380 ms), dust rolls off."""
    d = .92
    y = mix(d, (unit(band(white(d), 110, 1300)) * lines(d, (0, 0), (.06, 1), (.28, .35), (d, 0), bend=1.3) * rough(d, 30, .8), 0, 0), (grains(d, lines(d, (0, 60), (.08, 260), (.3, 90), (.40, 210), (d, 5)), 240, 3400, (1.5, 5), 1.8), 0, 0), (hit(.3, touches(7, .05, .05, .0012), matter(170, 2700, 70, -3, (.045, .009))), .30, -3),
            (air(d, lines(d, (0, 420), (d, 200)), .8, lines(d, (0, 0), (.15, 1), (d, 0), bend=1.5)), 0, -5), (thump(.4, 88, 38, .05, .10, .01, 2.6), .02, -4))
    return room(y, wet=-14, long=.5)


def ground_furrow():
    """The cut runs on through the ground and throws its lips up, clod after clod."""
    d = .74
    y = mix(d, (unit(band(white(d), 260, 2700)) * lines(d, (0, 0), (.05, 1), (.26, .5), (d, 0), bend=1.4) * rough(d, 42, .85), 0, 0), (grains(d, lines(d, (0, 40), (.06, 330), (.42, 120), (d, 6)), 300, 4300, (1.5, 4.5), 1.8), 0, 0), (steel(.35, lines(.35, (0, 0), (.04, 1), (.35, 0)), 1700, 8000, 20, (.05, .02)), 0, -11))
    for i, at in enumerate((.10, .17, .25, .33)):
        y = mix(d, (y, 0, 0), (hit(.14, touches(4, .02, .02, .0014), matter(190 + 20 * i, 1900, 40, -3, (.028, .008))), at, -7 - i))
    return room(y, wet=-15)


def ground_blaze():
    """A ring of flames runs out over the ground and burns down."""
    d = 1.0
    e = lines(d, (0, 0), (.08, 1), (.34, .55), (d, 0), bend=1.3) * (.62 + .38 * np.sin(by(11, d)) * (.5 + .5 * wander(d, 8)))
    y = mix(d, (air(d, lines(d, (0, 520), (.12, 1200), (d, 430)), .8, e), 0, 0), (air(d, 3600, .6, e ** 1.3), 0, -8), (air(d, 125, .5, e), 0, -6), (grains(d, lines(d, (0, 40), (.1, 210), (.5, 110), (d, 16)), 1400, 8800, (2, 7), 2.2), 0, -2))
    return room(y, wet=-16)


def ground_rime():
    """Ferns of rime run out, crystals stand up out of them, and by and by they shatter."""
    d = 1.36
    y = mix(d, (grains(d, lines(d, (0, 40), (.10, 460), (.30, 90), (.8, 12), (1.0, 30), (1.22, 90), (d, 5)), 2500, 10800, (7, 26), 1.9), 0, 0), (air(d, lines(d, (0, 4600), (.3, 6400), (d, 5600)), .25, lines(d, (0, 0), (.12, 1), (.5, .2), (d, 0))), 0, -7), (glass(note("A6"), .7, .14, -40), .09, -7), (glass(note("D7"), .6, .12, -40), .18, -9),
            (hit(.2, touches(5, .04, .04, .0002), matter(1300, 10000, 40, -1, (.05, .02))), 1.18, -17))
    return room(y, wet=-13, long=.5)


def ground_void():
    """The ground goes black with a burning edge; what floats up out of it is drawn back in as it shuts."""
    d = 1.24
    pull = lines(d, (0, 0), (.12, .7), (1.02, .8), (1.06, .05), (d, 0)) ** 1.7
    y = mix(d, (np.sin(by(lines(d, (0, 73.4), (d, 55)), d)) * lines(d, (0, 0), (.1, 1), (1.0, .5), (d, 0)) + .6 * np.sin(by(lines(d, (0, 220), (d, 158)), d)) * lines(d, (0, 0), (.1, 1), (1.0, .4), (d, 0)), 0, -2), (air(d, lines(d, (0, 1500), (1.02, 280), (d, 200)), .75, pull), 0, 0),
            (arcs(d, lines(d, (0, 0), (.1, 12), (1.0, 5), (d, 0)), 1500, 7500), 0, -10), (whump(.24, 112, 40, .025, .05), 1.04, -10), (grains(d, lines(d, (0, 20), (.9, 130), (1.03, 0), (d, 0)), 700, 5200, (2, 7), 2.0), 0, -9))
    return room(y, wet=-12, long=.6, hi=3000)


def ground_bog():
    """A sour pool spreads; bubbles come up in it, as large as fists, and burst (380 and 500 ms)."""
    d = 1.10
    y = mix(d, (bubbles(d, lines(d, (0, 20), (.08, 60), (.5, 34), (d, 5)), 150, 900, .2), 0, 0), (air(d, 620, .8, lines(d, (0, 0), (.07, 1), (.3, .3), (d, 0)) * rough(d, 30, .6)), 0, -5), (air(d, 5600, .5, lines(d, (0, 0), (.2, 1), (d, 0)) * (.5 + .5 * np.abs(wander(d, 20)))), 0, -11),
            (bubble(150, .4), .34, 0), (snap(.03, 500, 3200, .004), .385, -7), (bubble(118, .4), .46, 1), (snap(.03, 400, 2800, .004), .505, -6), (bubble(190, .4), .78, -5))
    return room(y, wet=-14)


def ground_dust():
    """The dust jumps and rolls off in a ring; small stones hop after it."""
    d = .66
    y = mix(d, (air(d, lines(d, (0, 900), (d, 340)), .9, lines(d, (0, 0), (.05, 1), (.2, .45), (d, 0), bend=1.4) * rough(d, 35, .5)), 0, 0), (grains(d, lines(d, (0, 30), (.05, 200), (.3, 90), (d, 8)), 500, 4600, (1.6, 5), 1.9), 0, -1), (thump(.2, 110, 58, .02, .04, .006, 2.2), .01, -7))
    return room(y, wet=-17)


def ground_light():
    """Plates of light stand up round him, and rays run out: small bells, not one of them hurried."""
    d = 1.10
    y = mix(d, *[(chime(note(nm), .9, .18, -40), .05 + .07 * i, -2 - i) for i, nm in enumerate(("D5", "A5", "F6", "D6"))], (air(d, lines(d, (0, 2600), (.3, 5600), (d, 4200)), .5, lines(d, (0, 0), (.18, 1), (d, 0), bend=1.5)), 0, -7), (np.sin(by(note("D4"), d)) * lines(d, (0, 0), (.1, 1), (d, 0), bend=1.4), 0, -6))
    return room(y, wet=-12, long=.7)


def ground_signs():
    """A circle of signs runs out over the ground and is lit, sign by sign."""
    d = 1.05
    y = mix(d, (_bent(lines(d, (0, note("D4")), (.25, note("A4")), (d, note("A4"))), 1.414, 1.6, d) * lines(d, (0, 0), (.12, 1), (d, 0), bend=1.5) * (.6 + .4 * np.sin(by(14, d))), 0, 0), (air(d, lines(d, (0, 1200), (.25, 3600), (d, 2400)), .4, lines(d, (0, 0), (.15, 1), (d, 0), bend=1.5)), 0, -4),
            *[(glass(note(nm), .4, .07, -30), .06 + .055 * i, -8) for i, nm in enumerate(("D6", "A6", "F6", "D7", "C7", "A6"))])
    return room(y, wet=-13, long=.55)


def ground_forks():
    """Lightning runs out over the ground, there, gone, and there again (100, 300 and 500 ms)."""
    d = .98
    y = mix(d, (arcs(d, lines(d, (0, 10), (.1, 40), (.6, 22), (d, 3)), 1400, 10000), 0, 0), (air(d, 5200, .5, lines(d, (0, 0), (.1, 1), (d, 0), bend=1.4)), 0, -9))
    for at, lv in ((.09, 0), (.295, -2), (.50, -4)):
        k = .16
        y = mix(d, (y, 0, 0), (mix(k, (unit(band(white(k), 1000, 9000)) * ebb(k, .010, .03, .35, .001) * rough(k, 230, .85), 0, 0), (band(np.sign(np.sin(by(lines(k, (0, 132), (k, 82)), k))), 250, 3200) * fall(k, .03, .001), 0, -5)), at, lv))
    return room(y, wet=-15, long=.45)


# ================================================================================================ shields
# Three stuffs: light (the Healer's golden plates), iron (the Tank's towers), rock (Earth Armor's stones). Each comes, takes a blow,
# is cracked down to its last plate, bursts, or folds up when its time is over.

def _plate(kind, f, w=0.0):
    """One plate of a shield as it is set, or struck: f its height, w how hard."""
    if kind == "light":
        return mix(.42, (strike(.4, [note("A5") * f, note("A5") * f * 1.007, note("D6") * f, note("F6") * f, note("C7") * f, note("G7") * f], [-1, -3, -2, -5, -7, -12], [.12, .10, .09, .07, .05, .03], .0002, .003), 0, 0),
                   (hit(.3, touches(3, .01, .02, .0004), matter(620 * f, 7200, 44, -1.6, (.045, .018))), 0, -3), (snap(.03, 2000, 11000, .0022), 0, -7), (thump(.2, 205, 104, .012, .03, .001, 2.0), 0, -9 + 4 * w))
    if kind == "iron":
        return mix(.46, (strike(.44, [x * f * rnd(.99, 1.01) for x in (212, 341, 527, 816, 1240, 1870, 2790, 4080)], [-4, -1, 0, -2, -3, -5, -8, -12], [.10, .12, .11, .09, .08, .06, .04, .025], .0004, .008), 0, 0),
                   (hit(.4, touches(4, .02, .02, .0010), matter(140 * f, 3200 * f, 60, -2.6, (.06, .010))), 0, -1), (snap(.04, 900, 6500, .004), 0, -5), (thump(.35, 150 * f, 56 * f, .02, .055, .0015, 2.6), 0, -3 + 2 * w))
    return mix(.42, (hit(.4, touches(6, .03, .03, .0012), matter(150 * f, 2700 * f, 80, -2.8, (.055, .010), ((330 * f, 4, .4), (820 * f, 3, .4)))), 0, 0), (thump(.4, 146 * f, 46 * f, .022, .065, .0015, 2.6), 0, -1 + 2 * w),
               (unit(band(white(.18), 280 * f, 3000)) * ebb(.18, .010, .045, .25) * rough(.18, 80, .7), 0, -4), (grains(.3, lines(.3, (0, 150), (.3, 6)), 420, 4200, (1.5, 5), 1.8), .01, -7))


def shield_on(kind):
    """It comes: three plates, one after another, and they lock (light: 183, 250 and 317 ms; iron: 167, 250 and 333; rock: 100, 183 and 267)."""
    if kind == "light":
        d = .98
        t = tt(d)
        hum = sum(np.sin(2 * np.pi * note(nm) * r * t) * g for nm, g in (("D5", 1.0), ("A5", .55), ("D4", .5)) for r in (.998, 1.003))
        y = mix(d, (air(.34, lines(.34, (0, 900), (.30, 4200), (.34, 3400)), .55, hump(.34, .27)), 0, -5), (hum * lines(d, (0, 0), (.18, .25), (.36, 1), (d, 0), bend=1.4), 0, -4), (_plate("light", .75), .183, -4), (_plate("light", .89), .250, -3), (_plate("light", 1.0), .317, 0),
                (air(.5, lines(.5, (0, 3200), (.12, 7800), (.5, 5200)), .4, lines(.5, (0, 0), (.09, 1), (.5, 0), bend=1.5)), .30, -7), (sweet(.5, ("A6", "D7", "F7"), 22, (.05, .12), (0, .7)), .32, -11))
        return room(press(y, 3), wet=-13, long=.55)
    if kind == "iron":
        d = .92
        y = mix(d, (air(.32, lines(.32, (0, 260), (.30, 620)), .8, hump(.32, .25)), 0, -6), (_plate("iron", 1.06), .167, -3), (_plate("iron", .94), .250, -2), (_plate("iron", .85, 1), .333, 0),
                (strike(.5, [1720, 2610, 3890, 5400], [0, -2, -5, -9], [.14, .11, .08, .05], .0002, .01), .333, -13), (grains(.4, lines(.4, (0, 120), (.4, 5)), 300, 3200, (1.5, 5), 1.8), .34, -9))
        return room(press(y, 4), wet=-14, long=.45)
    d = 1.0
    e = lines(d, (0, .6), (.24, 1), (.34, .25), (d, 0), bend=1.2)
    y = mix(d, (air(d, 66, .45, e), 0, -4), (unit(band(white(d), 150, 1500)) * e * rough(d, 32, .85), 0, -1), (grains(d, lines(d, (0, 180), (.26, 300), (.5, 90), (d, 5)), 260, 3600, (1.5, 5), 1.8), 0, -3),
            (_plate("rock", 1.12), .100, -3), (_plate("rock", .98), .183, -2), (_plate("rock", .84, 1), .267, 0))
    return room(press(y, 3), wet=-14, long=.45)


def shield_struck(kind):
    """It takes a blow and holds: the plate on that side jolts, chips fly, and it stands again (380 ms)."""
    f = rnd(.95, 1.05) if kind == "light" else rnd(.92, 1.08)
    d = .56
    chips = {"light": (3200, 11000, (9, 26)), "iron": (2600, 10000, (5, 16)), "rock": (420, 4600, (1.5, 5))}[kind]
    y = mix(d, (_plate(kind, f, 1), 0, 0), (grains(.4, lines(.4, (0, 260), (.10, 130), (.4, 4)), *chips, 1.9), .004, -7), (snap(.05, 700, 5200, .005), 0, -6))
    if kind == "light":
        t = tt(.5)
        y = mix(d, (y, 0, 0), (np.sin(2 * np.pi * note("D5") * t) * (.6 + .4 * np.cos(2 * np.pi * 13 * t)) * np.exp(-t / .12), 0, -8))
    return room(press(y, 4), wet=-14, long=.4)


def shield_cracks(kind):
    """The blow took it down to its last plate: two go at once and are heard to land (450 to 550 ms), and the last one rings alone."""
    d = .98
    y = mix(d, (_plate(kind, .92, 1), 0, 0), (snap(.05, 1200, 11000, .005), 0, -4), (snap(.04, 1600, 9000, .004), .035, -6), (hit(.4, touches(8, .07, .06, .0004), matter(*{"light": (1500, 10500, 50, -1, (.09, .03)), "iron": (380, 6000, 50, -2, (.09, .02)), "rock": (200, 3600, 80, -2.6, (.05, .010))}[kind])), .012, -2))
    for at, f, lv in ((.44, 1.2, -9), (.50, 1.05, -8), (.565, 1.35, -12)):
        y = mix(d, (y, 0, 0), (_plate(kind, f), at, lv))
    y = mix(d, (y, 0, 0), (_plate(kind, .75), .66, -13))
    return room(press(y, 4), wet=-13, long=.5)


def shield_bursts(kind):
    """It cannot hold the blow: all of it goes at once, and its pieces rain down (380 to 520 ms)."""
    d = 1.16
    if kind == "light":
        e = fall(d, .15, .001)
        y = mix(d, (snap(.05, 1500, 14000, .0045), 0, -4), (snap(.04, 2500, 12000, .003), .020, -7), (hit(d, touches(14, .13, .12, .0001), matter(1700, 11000, 60, -.8, (.14, .045))), 0, 0), (unit(band(white(.7), 1300, 9500)) * ebb(.7, .012, .09, .28) * rough(.7, 110, .75), 0, -2),
                (np.sin(by(lines(d, (0, note("A5")), (.24, note("D4")), (d, note("D4"))), d)) * e, 0, -5), (np.sin(by(lines(d, (0, note("D6")), (.24, note("A4")), (d, note("A4"))), d)) * e, 0, -9), (thump(.5, 185, 54, .022, .09, .001, 2.6), 0, -4),
                (grains(d, lines(d, (0, 80), (.05, 260), (.28, 60), (.42, 300), (.55, 190), (d, 4)), 2300, 11000, (10, 32), 1.8), .004, -2), (_plate("light", 1.35), .42, -13), (_plate("light", 1.6), .50, -15))
        return room(press(y, 4), wet=-13, long=.55)
    if kind == "iron":
        y = mix(d, (iron(1), 0, 0), (snap(.05, 1100, 11000, .005), .018, -5), (unit(band(white(.5), 500, 7000)) * ebb(.5, .012, .06, .28) * rough(.5, 100, .75), 0, -3), (thump(.6, 160, 44, .026, .10, .001, 2.8), 0, -2))
        for at, f, lv in ((.36, 1.5, -10), (.415, 1.25, -8), (.47, 1.8, -12), (.53, 1.1, -9), (.62, 2.1, -16)):
            y = mix(d, (y, 0, 0), (_plate("iron", f), at, lv))
        return room(press(y, 4), wet=-13, long=.5)
    y = mix(d, (thump(.8, 150, 38, .03, .13, .0015, 3.0), 0, 0), (hit(.6, touches(14, .09, .08, .0010), matter(160, 3600, 110, -2.6, (.050, .010))), 0, 0), (snap(.05, 1000, 8000, .005), 0, -5), (unit(band(white(.5), 240, 3000)) * ebb(.5, .016, .08, .3) * rough(.5, 72, .8), 0, -1),
            (grains(d, lines(d, (0, 120), (.05, 240), (.26, 80), (.42, 330), (.55, 150), (d, 4)), 240, 4000, (1.5, 5), 1.7), .004, -1), (_plate("rock", 1.3), .40, -9), (_plate("rock", 1.1), .47, -8))
    return room(press(y, 3), wet=-13, long=.5)


def shield_off(kind):
    """Its time is over: it folds up and is put away."""
    d = .40
    if kind == "light":
        e = lines(d, (0, 0), (.02, .5), (.27, 1), (d, 0), bend=1.4)
        y = mix(d, (np.sin(by(lines(d, (0, note("D5")), (.27, note("D6")), (d, note("D6"))), d)) * e, 0, -3), (air(d, lines(d, (0, 2200), (d, 6400)), .45, e), 0, 0), (glass(note("A6"), .3, .05, -40), .27, -8))
        return room(y, wet=-14, long=.4)
    if kind == "iron":
        y = mix(d, (_plate("iron", 1.5), .02, -4), (_plate("iron", 1.75), .11, -6), (_plate("iron", 1.35), .20, -3), (air(d, 700, .7, lines(d, (0, 0), (.15, 1), (d, 0))), 0, -6))
        return room(low(y, 3400), wet=-17)
    e = lines(d, (0, .8), (.22, 1), (d, 0))
    y = mix(d, (unit(band(white(d), 170, 1300)) * e * rough(d, 34, .85), 0, 0), (grains(d, 230 * e, 300, 3400, (1.5, 5), 1.8), 0, -1), (thump(.2, 98, 50, .02, .05, .003, 2.2), .24, -5))
    return room(y, wet=-17)


# ================================================================================================ mends
def _leaves(d, first, gap, many, up=1.0):
    """Leaves that open on their way up, one chain after another: how much of them is heard, over time."""
    t = tt(d)
    e = np.zeros(len(t))
    for i in range(many):
        e += np.exp(-.5 * ((t - first - gap * i) / .028) ** 2) * (.55 + .45 * i / many * up)
    return e


def _bud(nm, lv=0):
    """A bud opens: a soft pop and its own note, without an edge."""
    return mix(.5, (_soft(note(nm), .5, .13, .010), 0, 0), (bubble(560 if note(nm) > 800 else 430, .25), 0, -9), (air(.14, lines(.14, (0, 1800), (.14, 4200)), .5, hump(.14, .04)), 0, -12))


def mend():
    """A flower of light opens under him, two chains of leaves wind up, and two buds open over his shoulders (333 and 467 ms)."""
    d = 1.22
    y = mix(d, (_soft(note("D4"), 1.1, .34, .03), 0, -4), (_soft(note("D5"), .8, .20, .016), 0, -3), (rustle(d, _leaves(d, .05, .075, 11), 2000, 8800, 520), 0, -7), (_bud("F5"), .333, -1), (_bud("A5"), .467, 0), (air(d, lines(d, (0, 900), (.7, 3000), (d, 2400)), .55, lines(d, (0, 0), (.25, 1), (d, 0), bend=1.5)), 0, -9),
            (glass(note("A6"), .5, .10, -40), .48, -14))
    return room(y, wet=-12, long=.7)


def mend_great():
    """The same for the whole band: a larger flower, and three buds round the head (300, 417 and 533 ms), with voices behind them."""
    d = 1.68
    y = mix(d, (_soft(note("D3"), 1.5, .5, .04), 0, -7), (_soft(note("D4"), 1.4, .45, .03), 0, -4), (_soft(note("A4"), 1.2, .32, .02), 0, -4), (rustle(d, _leaves(d, .05, .062, 18), 1900, 9000, 560), 0, -8), (_bud("D5"), .300, -2), (_bud("F5"), .417, -1), (_bud("A5"), .533, 0), (_bud("D6"), .72, -4),
            (voice(note("D4"), 1.5, .35, .8) + voice(note("A4"), 1.5, .35, .8), .06, -5), (air(1.4, lines(1.4, (0, 1200), (.6, 4200), (1.4, 2800)), .5, lines(1.4, (0, 0), (.4, 1), (1.4, 0), bend=1.5)), 0, -11), (glass(note("A6"), .8, .16, -40), .74, -14))
    return room(y, wet=-11, long=.95)


def mend_small():
    """A turn's drop of health: a few leaves and one bud."""
    f = 1.0
    d = .72
    y = mix(d, (_soft(note("A4") * f, .6, .16, .014), 0, -3), (rustle(d, _leaves(d, .03, .07, 6), 2200, 8800, 460), 0, -6), (_bud("D5"), .20, 0))
    return room(y, wet=-13, long=.55)


def mend_dark():
    """It is taken from somebody: the leaves wind down, drop after drop goes into the breast (733 to 1217 ms), and the notes go down with it."""
    d = 1.46
    y = mix(d, (rustle(d, _leaves(d, .04, .07, 13, -.6), 900, 5200, 460), 0, -5), (voice(note("D3"), 1.3, .12, .6, (320, 680, 2100)), 0, -1), (_soft(note("A4"), .8, .22, .014), 0, -4), (_soft(note("F4"), .8, .24, .014), .26, -3), (_soft(note("D4"), .9, .34, .014), .52, -1), (air(d, lines(d, (0, 1500), (.8, 420), (d, 300)), .7, lines(d, (0, 0), (.6, 1), (d, 0))), 0, -8),
            *[(bubble(320 - 14 * i, .2), .733 + .083 * i, -5 - .6 * i) for i in range(6)])
    return room(y, wet=-11, long=.9, hi=3000)


def mend_light():
    """A mend that comes as light: a small sun on the ground, petals once round him."""
    d = 1.10
    y = mix(d, (chime(note("D5"), 1.0, .22, -40), 0, -3), (chime(note("A5"), .9, .20, -40), .117, -3), (chime(note("D6"), .8, .20, -40), .25, -1), (glass(note("F6"), .6, .13, -40), .383, -7), (_soft(note("D4"), 1.0, .30, .03), 0, -4), (air(d, lines(d, (0, 1800), (.4, 5200), (d, 3600)), .5, lines(d, (0, 0), (.3, 1), (d, 0), bend=1.5)), 0, -9))
    return room(y, wet=-12, long=.75)


def mend_blood():
    """What was taken comes back into him: seven drops, each a little higher (500 to 900 ms), and the wound draws shut."""
    d = 1.24
    y = mix(d, (suck(d, .86, 300, 1500, .8, 1.6), 0, -5), (np.sin(by(lines(d, (0, note("D3")), (.9, note("F3")), (d, note("F3"))), d)) * lines(d, (0, 0), (.5, 1), (.92, .8), (d, 0)), 0, -4), *[(bubble(300 + 46 * i, .22), .50 + .067 * i, -4 + .6 * i) for i in range(7)],
            (_soft(note("A4"), .5, .16, .02), .74, -3), (_soft(note("D5"), .42, .15, .02), .90, 0), (creak(.3, lines(.3, (0, 90), (.3, 40)), (520, 1100), (0, -5), (.007, .005), .4) * hump(.3, .2), .64, -13))
    return room(y, wet=-13, long=.6)


def undo():
    """A clock runs backwards, the splinters of the blow leap up and go back to where they came from (733, 783 and 833 ms), and it has not happened."""
    d = 1.34
    back = mix(.80, (hit(.8, touches(9, .10, .09, .0012), matter(170, 3200, 90, -2.6, (.10, .020))), 0, 0), (thump(.8, 150, 48, .03, .12, .0015, 2.4), 0, -2), (glass(note("D6"), .8, .22, -40), 0, -6), (glass(note("A5"), .8, .24, -40), 0, -8), (unit(band(white(.8), 600, 6000)) * ebb(.8, .03, .16, .4), 0, -3))[::-1]
    y = mix(d, (back, 0, 0), *[(strike(.06, [2350 * k, 4210 * k], [0, -5], [.008, .004], .0002), .05 + .10 * i, -8) for i, k in enumerate((1, .92, 1, .92, 1, .92, 1))], *[(snap(.03, 1600, 9000, .0025), at, -5 + i) for i, at in enumerate((.733, .783, .833))],
            (chime(note("D6"), .5, .14, -30), .84, -3), (chime(note("A5"), .5, .16, -30), .84, -6))
    return room(y, wet=-13, long=.6)


def rises():
    """
    He stands up again: a breath of light comes down on the one who lies there; a sun opens and two wings with it (from 200 ms, open at 333);
    then they beat, three times, slower and slower, over a chord that holds.
    """
    d = 2.05
    y = mix(d, (suck(.40, .30, 1100, 6500, .6, 2.0), 0, -7), (thump(.5, 128, 55, .035, .11, .004, 2.4), .30, -4), (sum(voice(note(nm), 1.6, .10, 1.0) for nm in ("D4", "A4", "D5", "F5")), .26, 0), (chime(note("D5"), 1.5, .42, -30), .30, -4), (chime(note("A5"), 1.4, .40, -30), .37, -4), (chime(note("D6"), 1.3, .40, -30), .45, -3), (glass(note("F6"), 1.0, .28, -40), .53, -8),
            (air(1.4, lines(1.4, (0, 2400), (.12, 6800), (1.4, 3600)), .5, lines(1.4, (0, 0), (.08, 1), (1.4, 0), bend=1.6)), .26, -9))
    for i, (at, lv) in enumerate(((.24, -3), (.78, -7), (1.06, -10), (1.36, -13))):
        k = .34
        y = mix(d, (y, 0, 0), (air(k, lines(k, (0, 260), (.10, 640), (k, 230)), .8, hump(k, .10, 1.2, 1.4)), at, lv), (rustle(k, hump(k, .10), 1200, 6800, 420), at, lv - 6))
    return room(y, wet=-10, long=1.3, hi=6000)


# ================================================================================================ what a friend gives: a face each, and a voice each
def gift_edge():
    """A sword stands up out of the ground (117 ms), fire runs up its edge, and it goes into his hand (1.2 s)."""
    d = 1.40
    y = mix(d, (steel(.3, lines(.3, (0, .4), (.10, 1), (.3, 0), bend=1.4), 1900, 11000, 34, (.16, .05)), 0, -1), (thump(.25, 150, 68, .018, .045, .002, 2.4), .117, -4), (hit(.2, touches(4, .02, .02, .001), matter(190, 2600, 40, -3, (.03, .008))), .117, -6),
            (air(d, lines(d, (0, 500), (.35, 700), (1.0, 1900), (d, 900)), .7, lines(d, (0, 0), (.2, 0), (.45, .6), (1.0, 1), (d, 0)) * (.62 + .38 * np.sin(by(11, d)))), 0, -2), (grains(d, lines(d, (0, 0), (.2, 0), (.5, 90), (1.0, 170), (d, 10)), 1600, 9000, (2, 7), 2.3), 0, -6),
            (strike(.6, [note("D5"), note("A5"), note("D6") * 1.003, 3120], [-3, 0, -3, -9], [.18, .16, .12, .05], .0002), .14, -6), (steel(.28, hump(.28, .18), 2300, 12000, 30, (.12, .04)), 1.0, -5), (horn(note("D4"), .5, .08, .30, .7) + .7 * horn(note("A4"), .5, .08, .30, .6), .74, -7))
    return room(y, wet=-14, long=.5)


def gift_shout():
    """A cry that lifts the band: a drum, and three rings of it go out."""
    d = 1.02
    y = mix(d, (drum(98, .6, .13, -12), 0, -1), (horn(note("D4"), .22, .02, .10, .9) + .7 * horn(note("A3"), .22, .02, .10, .9), 0, -3), (horn(note("A4"), .72, .03, .46, 1.0) + .7 * horn(note("D4"), .72, .03, .46, .9), .16, 0), (drum(73.4, .7, .16, -14), .16, -3),
            *[(air(.34, lines(.34, (0, 520 + 160 * i), (.34, 1500 + 300 * i)), .5, hump(.34, .09)), .02 + .17 * i, -8 - 2 * i) for i in range(3)], (grains(.4, lines(.4, (0, 120), (.4, 5)), 500, 4200, (1.5, 5), 2), .02, -12))
    return room(y, wet=-13, long=.7)


def gift_howl():
    """Cold rings go out from an open throat."""
    d = 1.24
    t = tt(d)
    f = lines(d, (0, 262), (.16, 392), (.5, 440), (.85, 392), (d, 330)) * (1 + .010 * np.sin(2 * np.pi * 5.6 * t) + .006 * wander(d, 18))
    ph = by(f, d)
    e = lines(d, (0, 0), (.07, .8), (.45, 1), (.85, .6), (d, 0))
    body = sum(np.sin(h * ph) * g for h, g in ((1, 1), (2, .55), (3, .26), (4, .13), (5, .06)))
    y = mix(d, (body * e, 0, 0), (voice(130.8, d, .08, .6, (420, 900, 2400)) * e, 0, -9), (band(white(d), 500, 2600) * e * (.4 + .6 * np.abs(np.sin(ph / 2))), 0, -14), *[(air(.36, lines(.36, (0, 700), (.36, 1700)), .5, hump(.36, .1)), .08 + .24 * i, -12) for i in range(3)])
    return room(y, wet=-9, long=1.2, hi=3400)


def gift_fury():
    """Blood is up: three great claws spring out over the head (67 ms) and close on nothing (500 ms), and a red ring runs out."""
    d = 1.08
    t = tt(d)
    f = lines(d, (0, 62), (.3, 88), (.8, 70), (d, 58)) * (1 + .05 * wander(d, 14))
    saw = 2 * (np.cumsum(f) / SR % 1) - 1
    growl = (.6 * band(saw, 240, 640) + .5 * band(saw, 850, 1500) + .4 * low(saw, 190)) * (.5 + .5 * np.abs(wander(d, 27)))
    y = mix(d, (growl * lines(d, (0, .3), (.14, 1), (.55, .8), (d, 0)), 0, 0), (steel(.24, lines(.24, (0, .4), (.055, 1), (.24, 0)), 1500, 9500, 30, (.10, .03)), 0, -4), *[(snap(.03, 2000, 10000, .002), .03 + .018 * i, -9) for i in range(3)], (bite(1), .485, -3), (air(.5, lines(.5, (0, 900), (.5, 300)), .8, hump(.5, .1)), .50, -7),
            (air(d, lines(d, (0, 420), (d, 700)), .7, lines(d, (0, 0), (.3, 1), (d, 0)) * (.6 + .4 * wander(d, 20))), 0, -8))
    return room(warm(y, 1.7), wet=-14, long=.5)


def gift_swift():
    """A move for free: two ribbons of wind run round his feet and up, feathers in them."""
    d = 1.0
    t = tt(d)
    turn = .45 + .55 * np.maximum(0, np.sin(by(lines(d, (0, 5), (.5, 9.5), (d, 12)), d)))
    e = lines(d, (0, .2), (.12, 1), (.55, .75), (d, 0), bend=1.2)
    y = mix(d, (air(d, lines(d, (0, 520), (.7, 2100), (d, 2600)), .5, e * turn), 0, 0), (whistle(d, lines(d, (0, 620), (.7, 1500), (d, 1760)), .03, 26, .4, e * turn), 0, -7), (rustle(d, e * turn, 2400, 9500, 340), 0, -7), (tine(note("D6"), .4, .09, -40), .30, -9), (tine(note("A6"), .4, .09, -40), .46, -8), (tine(note("D7"), .4, .10, -40), .62, -9))
    return room(y, wet=-14, long=.5)


def gift_sidestep():
    """Two small wings open at his heels and beat three times (250, 500 and 750 ms)."""
    d = .92
    y = np.zeros(n_(d))
    for at, lv in ((0, -2), (.22, 0), (.47, -2), (.72, -5)):
        k = .20
        put(y, peak(mix(k, (air(k, lines(k, (0, 420), (.06, 1100), (k, 420)), .7, hump(k, .06, 1.2, 1.3)), 0, 0), (rustle(k, hump(k, .06), 1500, 7500, 420), 0, -4))), at, db(lv))
    y = mix(d, (y, 0, 0), (tine(note("A5"), .4, .08, -40), .06, -8), (tine(note("D6"), .4, .10, -40), .22, -7))
    return room(y, wet=-16)


def gift_song():
    """Golden notes rise round him, and the ground swings with them: a hand across the strings, and the tune goes up."""
    d = 1.36
    y = mix(d, *[(string(note(nm), 1.0, .34, .2, 1.1), at, lv) for at, nm, lv in ((0, "D4", -3), (.03, "A4", -3), (.15, "D5", -2), (.283, "F5", -1), (.417, "A5", 0), (.60, "D6", -1))], (sum(voice(note(nm), 1.2, .25, .7) for nm in ("D4", "A4")), .05, -8), (drum(98, .4, .09, -18), 0, -9), (drum(98, .4, .09, -18), .417, -11), (glass(note("A6"), .6, .14, -40), .61, -13))
    return room(y, wet=-12, long=.8)


def gift_chant():
    """Signs light up on the ground one after another, and low voices go round with them."""
    d = 1.52
    t = tt(d)
    y = mix(d, (sum(voice(note(nm), 1.45, .25, .6, (360, 760, 2200)) for nm in ("D3", "A3")) * (.62 + .38 * np.sin(2 * np.pi * 3.4 * t[:n_(1.45)])), 0, 0), *[(glass(note(nm), .5, .10, -28), .05 + .11 * i, -10 + .4 * i) for i, nm in enumerate(("D5", "F5", "A5", "D5", "G5", "A5", "D6"))],
            (_bent(note("D4"), 1.414, 1.2, d) * lines(d, (0, 0), (.6, 1), (d, 0)), 0, -9), (air(d, lines(d, (0, 500), (.8, 1500), (d, 900)), .6, lines(d, (0, 0), (.7, 1), (d, 0))), 0, -11))
    return room(y, wet=-10, long=1.1, hi=3600)


def gift_taunt():
    """Here I am: a crest slams down over him (50 ms) between two swords that cross (183 ms), and it is looked at."""
    d = 1.12
    y = mix(d, (_plate("iron", 1.0, 1), .045, 0), (drum(82, .7, .18, -10), .045, -1), (steel(.3, lines(.3, (0, 1), (.3, 0), bend=2), 2100, 11500, 34, (.16, .05)), .183, -4), (strike(.5, [1960, 2930, 4310, 6120], [0, -2, -4, -8], [.14, .11, .07, .04], .0001, .01), .183, -6), (snap(.03, 2500, 12000, .002), .183, -8),
            (horn(note("D4"), .80, .03, .50, 1.2) + .8 * horn(note("A4"), .80, .03, .50, 1.1) + .6 * horn(note("D3"), .80, .03, .50, 1.2), .20, -2), (air(.5, lines(.5, (0, 500), (.5, 1500)), .6, hump(.5, .12)), .2, -10))
    return room(press(y, 3), wet=-13, long=.6)


def gift_wall(w):
    """The line holds: a tower of iron comes down before him and stands (150 ms). w: the fortress, four of them one after another (150, 267, 383 and 483 ms), and light runs along their rims."""
    if not w:
        d = .86
        y = mix(d, (air(.16, lines(.16, (0, 300), (.16, 760)), .7, hump(.16, .13)), 0, -7), (_plate("iron", .86, 1), .150, 0), (_plate("rock", .8, 1), .150, -5), (strike(.6, [note("D5"), note("A5"), 2610], [0, -3, -8], [.16, .12, .06], .0004, .004), .16, -9), (grains(.4, lines(.4, (0, 140), (.4, 5)), 300, 3400, (1.5, 5), 1.8), .16, -9))
        return room(press(y, 4), wet=-14, long=.5)
    d = 1.72
    y = mix(d, (air(.5, lines(.5, (0, 220), (.45, 620), (.5, 500)), .8, lines(.5, (0, 0), (.4, 1), (.5, 0))), 0, -8), (_plate("iron", 1.10, 1), .150, -3), (_plate("iron", .99, 1), .267, -2), (_plate("iron", .90, 1), .383, -1), (_plate("iron", .76, 1), .483, 1), (_slab(.75, .2), .483, -1), (thump(.6, 98, 30, .05, .16, .002, 3.0), .483, -1),
            (sum(horn(note(nm), 1.0, .10, .7, .7) for nm in ("D3", "A3", "D4")), .55, -5), (chime(note("D5"), .9, .24, -40), .62, -8), (chime(note("A5"), .8, .22, -40), .74, -9), (chime(note("D6"), .7, .22, -40), .86, -9), (air(.8, lines(.8, (0, 2600), (.3, 6200), (.8, 4200)), .45, lines(.8, (0, 0), (.3, 1), (.8, 0))), .58, -11))
    return room(press(y, 3), wet=-12, long=.9)


def gift_sanctuary():
    """Shelter: ribs of light run up out of the ground all round him, meet over his head (450 ms), and it is quiet in there."""
    d = 1.62
    y = mix(d, *[(chime(note(nm), 1.1, .26, -40), .02 + .085 * i, -7 + 1.1 * i) for i, nm in enumerate(("D4", "A4", "D5", "F5", "A5"))], (air(.52, lines(.52, (0, 600), (.45, 4600), (.52, 4000)), .5, lines(.52, (0, 0), (.45, 1), (.52, 0), bend=1.3)), 0, -7), (sum(voice(note(nm), 1.25, .22, .8) for nm in ("D4", "A4", "D5")), .32, 0),
            (chime(note("D6"), 1.0, .32, -30), .45, -3), (thump(.4, 118, 58, .03, .09, .006, 2.2), .45, -7), (sweet(.8, ("A6", "D7", "F7", "C7"), 16, (.06, .16), (0, .8)), .5, -14))
    return room(y, wet=-10, long=1.2, hi=5200)


def gift_die():
    """A die is added to his next roll: a small gold one falls out of the air, tumbles (117 ms), lies with its best number up (370), glints, and goes into him (1.2 s)."""
    d = 1.36
    y = mix(d, (_knock(1.25, 2), .117, -2), (_knock(1.34, 5), .215, -7), (_knock(1.3, 7), .30, -11), (chime(note("A6"), .7, .14, -36), .37, -3), (chime(note("D7"), .6, .14, -36), .43, -4), (air(.34, lines(.34, (0, 1500), (.24, 5200), (.34, 4000)), .5, hump(.34, .24)), .94, -8), (tine(note("D6"), .3, .10, -40), 1.17, -5), (sweet(.4, ("D7", "A6"), 14, (.04, .1)), .42, -14))
    return room(press(y, 4), wet=-15, long=.5)


def gift_keen():
    """The better of two: they tumble side by side, the grey one drops away, the golden one leaps up (from 620 ms) with its best number (1.02 s)."""
    d = 1.42
    y = mix(d, (_knock(.95, 2), .10, -4), (_knock(1.25, 2), .145, -3), (_knock(1.0, 5), .20, -9), (_knock(1.3, 5), .26, -9), (_knock(.72, 7), .52, -8), (whistle(.34, lines(.34, (0, note("D5")), (.34, note("D6"))), .01, 30, .4, hump(.34, .28)), .66, -8), (air(.36, lines(.36, (0, 1200), (.36, 4800)), .5, hump(.36, .30)), .66, -9),
            (chime(note("D6"), .4, .13, -30), 1.0, -3), (chime(note("A6"), .4, .15, -30), 1.03, -1), (_knock(1.25, 4), 1.0, -7))
    return room(press(y, 4), wet=-14, long=.5)


def gift_flip():
    """A flip is given back: an arrow runs round a low die (from 300 ms) and turns it to its best (600)."""
    d = 1.12
    t = tt(.34)
    whirr = .35 + .65 * np.maximum(0, np.sin(by(lines(.34, (0, 18), (.34, 38)), .34)))
    y = mix(d, (_knock(.78, 4), 0, -6), (air(.34, lines(.34, (0, 1100), (.30, 3600), (.34, 3000)), .5, hump(.34, .26) * whirr), .28, -2), (_knock(1.25, 2), .60, -1), (tine(note("A5"), .4, .10, -40), .60, -4), (tine(note("D6"), .45, .13, -40), .66, -1), (glass(note("A6"), .4, .09, -40), .67, -12))
    return room(press(y, 4), wet=-15, long=.45)


def gift_mana():
    """Blue drops come from round about and go into him one by one (533 to 983 ms), each higher than the last, and a ring runs out as on water."""
    d = 1.30
    names = ("D5", "F5", "A5", "C6", "D6", "F6", "A6", "C7", "D7")
    y = mix(d, *[(mix(.22, (_soft(note(nm), .2, .035, .003), 0, 0), (bubble(note(nm) * .5, .3), 0, -3)), .533 + .056 * i, -5 + .55 * i) for i, nm in enumerate(names)], (bubbles(d, lines(d, (0, 26), (.5, 30), (1.0, 12), (d, 2)), 500, 1700, .25), 0, -10), (air(d, lines(d, (0, 500), (.95, 2400), (d, 1500)), .55, lines(d, (0, 0), (.9, 1), (d, 0), bend=1.5)), 0, -9),
            (sum(np.sin(by(note(nm), d)) for nm in ("D4", "A4")) * lines(d, (0, 0), (.95, 1), (d, 0), bend=1.4), 0, -6), (glass(note("A5"), .4, .12, -40), .99, -8))
    return room(y, wet=-12, long=.7)


def gift_charge():
    """His great move fills: five pips light up one after another, and run together (1.02 s)."""
    d = 1.34
    y = mix(d, *[(tine(note(nm), .4, .10, -26), .10 + .165 * i, -7 + i) for i, nm in enumerate(("D5", "F5", "A5", "C6", "D6"))], (air(.4, lines(.4, (0, 900), (.28, 4600), (.4, 3000)), .5, hump(.4, .28)), .74, -8), (chime(note("D6"), .6, .20, -26), 1.0, 0), (chime(note("A5"), .6, .20, -30), 1.0, -4), (drum(98, .5, .10, -16), 1.0, -5))
    return room(y, wet=-14, long=.55)


def gift_aim():
    """She has marked it: a hunter's eye opens, its pupil draws together, and three darts of light leave it (817, 900 and 983 ms)."""
    d = 1.22
    y = mix(d, (_soft(note("D4"), .9, .30, .04), 0, -5), (whistle(.8, lines(.8, (0, 620), (.7, 1240), (.8, 1250)), .006, 12, .15, lines(.8, (0, 0), (.6, 1), (.8, 0), bend=1.4)), 0, -7), (creak(.7, lines(.7, (0, 30), (.7, 74)), (420, 930, 1700), (0, -4, -9), (.010, .007, .004), .25) * lines(.7, (0, .3), (.6, 1), (.7, 0)), .1, -9))
    for i, at in enumerate((.735, .818, .901)):
        k = .16
        y = mix(d, (y, 0, 0), (mix(k, (air(k, lines(k, (0, 5200), (.08, 3000), (k, 1700)), .4, hump(k, .07)), 0, -4), (tine(note(("A5", "C6", "D6")[i]), .14, .05, -14), .082, 0), (snap(.02, 2500, 9000, .0015), .082, -7)), at, -2 + i))
    return room(y, wet=-14, long=.5)


def gift_guard():
    """A round shield snaps up before him (67 ms), gives a little, and a light runs round its rim."""
    f = rnd(.96, 1.04)
    d = .74
    y = mix(d, (air(.07, 900, .7, hump(.07, .05)), 0, -9), (_plate("iron", 1.22 * f), .062, 0), (hit(.3, touches(4, .03, .025, .0010), matter(180 * f, 2900 * f, 70, -3.0, (.055, .010), ((311 * f, 5, .25), (560 * f, 4, .3)))), .062, -1), (thump(.2, 172 * f, 88 * f, .012, .04, .0015, 2.2), .062, -4),
            (whistle(.4, lines(.4, (0, note("D6")), (.4, note("A6"))), .002, 9, .1, lines(.4, (0, 0), (.1, 1), (.4, 0), bend=1.5)), .13, -13), (air(.4, 6200, .4, lines(.4, (0, 0), (.12, 1), (.4, 0), bend=1.5)), .12, -14))
    return room(press(y, 4), wet=-15, long=.4)


# ================================================================================================ what comes over a body, and goes
def frozen_on():
    """A wall of ice shuts round it: two courses grow out of the ground and lock (100 and 183 ms), and it creaks as it sets."""
    d = .92
    y = mix(d, (grains(d, lines(d, (0, 240), (.17, 460), (.21, 60), (d, 5)), 1500, 9500, (8, 26), 1.9), 0, -2), (unit(band(white(d), 800, 7000)) * lines(d, (0, .3), (.17, 1), (.19, 0), (d, 0)) * rough(d, 62, .85), 0, -4), (hit(.3, touches(6, .012, .02, .0003), matter(900, 9000, 60, -1.2, (.07, .02))), .10, -4),
            (hit(.4, touches(7, .012, .02, .0004), matter(560, 8000, 70, -1.5, (.09, .02))), .183, 0), (thump(.4, 190, 62, .02, .07, .001, 2.6), .183, -3), (glass(note("D6"), .7, .18, -40), .19, -10), (creak(.5, lines(.5, (0, 60), (.5, 14)), (720, 1610, 2900), (0, -3, -8), (.012, .008, .005), .5) * lines(.5, (0, 1), (.5, 0)), .24, -9))
    return room(press(y, 3), wet=-13, long=.5)


def frozen_off():
    """The ice bursts off it."""
    d = .86
    y = mix(d, (snap(.05, 1300, 12000, .0045), 0, -4), (hit(.5, touches(9, .05, .05, .0002), matter(620, 9500, 90, -1.4, (.09, .02))), 0, 0), (thump(.4, 195, 62, .02, .07, .001, 2.6), 0, -4), (unit(band(white(.4), 900, 8000)) * ebb(.4, .012, .07, .3) * rough(.4, 95, .75), 0, -3), (grains(d, lines(d, (0, 80), (.05, 260), (.30, 60), (.38, 330), (d, 4)), 1800, 11000, (8, 30), 1.9), .004, -1))
    return room(press(y, 4), wet=-13, long=.5)


def chain_on():
    """A chain is drawn round it link by link (33, 167 and 250 ms), a ball of iron drops at its end (283), and it crackles."""
    d = .94

    def link(f):
        return mix(.16, (strike(.15, [x * f for x in (1320, 2110, 3380, 4950, 6800)], [0, -1, -3, -6, -10], [.040, .034, .024, .016, .010], .0002, .02), 0, 0), (snap(.02, 2200, 9000, .0014), 0, -5))
    y = np.zeros(n_(d))
    for at in (.02, .05, .085, .115, .16, .185, .215, .245, .27):
        put(y, peak(link(rnd(.85, 1.2))), at + rnd(-.006, .006), db(rnd(-8, -2)))
    y = mix(d, (y, 0, -2), (_plate("iron", .72, 1), .283, 0), (thump(.4, 128, 46, .025, .08, .002, 2.6), .283, -2), (arcs(d, lines(d, (0, 0), (.3, 4), (.4, 20), (d, 3)), 1600, 8000), 0, -13), (low(sum(np.sin(h * by(lines(d, (0, 98), (d, 73)), d)) / h ** .8 for h in range(1, 9)), 620, 2) * lines(d, (0, 0), (.28, .4), (.34, 1), (d, 0), bend=1.4), 0, -8))
    return room(press(y, 4), wet=-15)


def chain_off():
    """It is let go: the links run out and lie on the ground (233 ms)."""
    d = .46
    y = np.zeros(n_(d))
    at = 0.0
    while at < .27:
        f = rnd(.9, 1.3)
        put(y, peak(strike(.12, [1500 * f, 2390 * f, 3820 * f, 5600 * f], [0, -1, -3, -7], [.030, .026, .018, .010], .0002, .02)), at, db(rnd(-9, -2)))
        at += rnd(.018, .036)
    return room(low(y, 7000), wet=-17)


def thorns_on():
    """Brambles as thick as a wrist arch out of the ground, one over the next (150 and 233 ms)."""
    d = .84
    e = lines(d, (0, .5), (.14, 1), (.25, .7), (.32, .2), (d, 0))
    y = mix(d, (creak(d, lines(d, (0, 60), (.24, 150), (d, 24)), (460, 1010, 1900, 3200), (0, -2, -5, -10), (.010, .007, .005, .003), .5) * e, 0, 0), (rustle(d, e, 1500, 8000, 620), 0, -2), (unit(band(white(d), 260, 2100)) * e * rough(d, 46, .85), 0, -3), (hit(.2, touches(4, .02, .02, .001), matter(260, 3200, 40, -2.6, (.03, .008))), .15, -4),
            (hit(.2, touches(5, .02, .02, .001), matter(210, 2900, 40, -2.6, (.035, .008))), .233, -2), (thump(.3, 120, 60, .02, .05, .004, 2.2), 0, -7))
    return room(press(y, 3), wet=-15)


def thorns_off():
    d = .42
    e = lines(d, (0, .4), (.18, 1), (d, 0))
    y = mix(d, (rustle(d, e, 1200, 6500, 560), 0, 0), (creak(d, lines(d, (0, 80), (d, 26)), (420, 900, 1700), (0, -3, -7), (.010, .007, .004), .5) * e, 0, -3))
    return room(y, wet=-17)


def stones_on():
    """Stones come loose of the ground and go round him."""
    d = .78
    y = mix(d, (grains(d, lines(d, (0, 180), (.2, 60), (d, 8)), 300, 3800, (1.5, 5), 1.8), 0, -1), *[(hit(.18, touches(3, .008, .012, .0008), matter(280 * g, 3400 * g, 40, -2.4, (.04, .008))), at, -2 - i) for i, (at, g) in enumerate(((.02, 1), (.14, 1.18), (.25, .92)))],
            (np.sin(by(lines(d, (0, 82), (.4, 123), (d, 123)), d)) * lines(d, (0, 0), (.35, 1), (d, 0)) + .5 * np.sin(by(lines(d, (0, 164), (.4, 246), (d, 246)), d)) * lines(d, (0, 0), (.35, 1), (d, 0)), 0, -5), (air(d, lines(d, (0, 260), (d, 640)), .6, lines(d, (0, 0), (.3, 1), (d, 0))), 0, -7))
    return room(y, wet=-15)


def spores_on():
    """Puffballs come up about its feet and let go of what is in them, three soft puffs."""
    d = .82
    y = mix(d, (rustle(d, .35 * lines(d, (0, 1), (.4, .6), (d, 0)), 900, 5200, 260), 0, -9))
    for i, (at, f) in enumerate(((.0, 1), (.16, .84), (.30, 1.14))):
        k = .34
        y = mix(d, (y, 0, 0), (mix(k, (bubble(250 * f, .5), 0, 0), (air(k, lines(k, (0, 1500 * f), (k, 520 * f)), .8, lines(k, (0, 0), (.022, 1), (k, 0), bend=1.8)), .018, 1), (snap(.03, 500, 3200, .004), .016, -7)), at, -i))
    return room(y, wet=-15)


def spores_off():
    d = .44
    y = mix(d, (air(d, lines(d, (0, 700), (d, 2200)), .8, lines(d, (0, .2), (.12, 1), (d, 0), bend=1.4)), 0, 0), (rustle(d, .4 * lines(d, (0, 1), (d, 0)), 1500, 7500, 260), 0, -8))
    return room(y, wet=-17)


def mist_on():
    """Mist rolls round it: a long breath out of the ground."""
    d = 1.0
    y = mix(d, (air(d, 420 + 260 * wander(d, 1.6), .9, lines(d, (0, .1), (.34, 1), (d, 0), bend=1.3) * (.8 + .2 * wander(d, 5)), grain=1024), 0, 0), (air(d, 3300, .7, lines(d, (0, 0), (.4, 1), (d, 0), bend=1.5)), 0, -10), (np.sin(by(note("D3"), d)) * lines(d, (0, 0), (.4, 1), (d, 0)), 0, -9))
    return room(y, wet=-12, long=.8, hi=3000)


def ash_on():
    """Ash comes down on it in heaps, still red underneath."""
    d = .86
    y = mix(d, (air(d, lines(d, (0, 1500), (d, 500)), .9, lines(d, (0, .2), (.12, 1), (d, 0), bend=1.4) * rough(d, 26, .4)), 0, 0), (grains(d, lines(d, (0, 60), (.2, 120), (d, 14)), 1300, 7500, (2, 6), 2.4), 0, -3), (thump(.3, 98, 52, .03, .06, .01, 2.2), .13, -7))
    return room(y, wet=-16)


def petals_on():
    """Roses open about its feet, and petals come swaying down."""
    d = .92
    y = mix(d, (rustle(d, _leaves(d, .02, .06, 12, -.5), 2400, 9500, 380), 0, -3), (_soft(note("F4"), .8, .22, .02), 0, -3), (_soft(note("C5"), .7, .2, .02), .12, -3), (_soft(note("A4"), .7, .22, .02), .24, -2), (air(d, 1900, .7, lines(d, (0, 0), (.2, 1), (d, 0), bend=1.4)), 0, -8))
    return room(y, wet=-13, long=.6)


def bared():
    """Plates are torn off it: iron that bends, a rivet that goes, and what is left swings."""
    d = .72
    y = mix(d, (creak(.3, lines(.3, (0, 46), (.3, 120)), (380, 810, 1560, 2700), (0, -1, -3, -7), (.028, .022, .015, .008), .3) * lines(.3, (0, .5), (.26, 1), (.3, 0)), 0, -1), (_plate("iron", 1.35, 1), .20, 0), (strike(.2, [3300, 5100, 7300], [0, -3, -7], [.05, .035, .02], .0001), .215, -8), (_plate("iron", 1.7), .42, -11), (_plate("iron", 1.75), .55, -16))
    return room(press(y, 4), wet=-15)


def bleeds():
    """It bleeds: three heavy drops."""
    d = .62
    y = mix(d, *[(mix(.24, (bubble(f, .2), 0, 0), (hit(.1, touches(3, .01, .01, .0018), matter(200, 1700, 24, -3, (.018, .007))), .004, -6)), at, lv) for f, at, lv in ((390, 0, -2), (320, .19, 0), (450, .36, -4))], (creak(.12, 60, (420, 900), (0, -4), (.009, .006), .5), 0, -9))
    return room(y, wet=-16)


def turned():
    """It is turned against its own: a tone bends back on itself."""
    d = .78
    f = lines(d, (0, note("D5")), (.16, note("A5")), (.34, note("D5")), (.5, note("F4")), (d, note("F4")))
    y = mix(d, (_bent(f, 1.5, 1.6 * lines(d, (0, 1), (d, .3)), d) * lines(d, (0, 0), (.02, .8), (.3, 1), (d, 0)), 0, 0), (_bent(f * 1.018, 2.0, .8, d) * lines(d, (0, 0), (.3, 1), (d, 0)), 0, -6), (air(d, f * 3, .4, lines(d, (0, .4), (.16, 1), (d, 0))), 0, -8), (snap(.04, 700, 5000, .004), 0, -10))
    return room(y, wet=-13, long=.6)


def cowers():
    """It dares not: a small breath that shakes, and it draws itself in."""
    d = .56
    t = tt(d)
    e = lines(d, (0, .3), (.05, 1), (.34, .6), (d, 0)) * (.45 + .55 * np.sin(by(lines(d, (0, 15), (d, 10)), d)) ** 2)
    y = mix(d, (air(d, lines(d, (0, 1300), (d, 620)), .45, e), 0, 0), (np.sin(by(lines(d, (0, 420), (d, 290)) * (1 + .02 * np.sin(2 * np.pi * 13 * t)), d)) * e, 0, -3), (hit(.2, touches(6, .05, .05, .0006), matter(700, 4200, 20, -2, (.014, .005))), .02, -9))
    return room(y, wet=-15)


def rim_tightens():
    """The rim about their feet draws in by a tooth: a small dry click of stone, and something low under it."""
    y = mix(.24, (hit(.2, touches(2, .004, .006, .0004), matter(640, 4200, 24, -2.4, (.030, .007))), 0, 0), (strike(.2, [147, 220], [0, -6], [.05, .03], .003), 0, -2))
    return room(y, wet=-17)


def rim_white(go=.50):
    """The last half second before a told blow: what lies round their feet goes white. It climbs to the blow and is cut off by it."""
    d = go + .02
    t = tt(d)
    u = np.clip(t / go, 0, 1)
    e = (.06 + .94 * u ** 2.6) * np.where(t < go, 1, 0)
    y = mix(d, (sum(np.sin(by(note(nm) * 2 ** (.08 * u - .08) * r, d)) * g for nm, g in (("D6", 1), ("F6", .6), ("A6", .5)) for r in (.996, 1.005)) * e * (.6 + .4 * np.sin(by(9 + 17 * u, d))), 0, -2), (air(d, 1100 * 6 ** u, .5, e), 0, 0), (np.sin(by(55 + 42 * u, d)) * e + .6 * np.sin(by(3 * (55 + 42 * u), d)) * e, 0, -3))
    k = n_(.018)
    y[-k:] *= np.linspace(1, 0, k)
    return y


# ================================================================================================ a body breaks up, a second and a half after it fell
def _leaves_it(d, at=.52):
    """The small light that goes up out of it."""
    k = d - at
    t = tt(k)
    f = note("A4") * 2 ** (np.clip(t / k, 0, 1) * 1.0)
    e = lines(k, (0, 0), (.16, 1), (k, 0), bend=1.5)
    return mix(k, (voice(note("A4"), k, .14, k * .6) * e, 0, -2), (whistle(k, f, .006, 7, .15, e), 0, 0), (sweet(k, ("A6", "D7", "F6"), 14, (.05, .12), (.1, .8)), 0, -10)), at


def goes(stuff):
    """What it was made of comes apart: dust, bone, wood, the void's black glass, coals (pieces lie down by half a second); and a small light leaves it."""
    d = 1.30
    up, at = _leaves_it(d)
    if stuff == "dust":
        y = mix(d, (air(.7, lines(.7, (0, 1100), (.7, 360)), .9, lines(.7, (0, 0), (.05, 1), (.7, 0), bend=1.5) * rough(.7, 34, .5)), 0, 0), (grains(.9, lines(.9, (0, 160), (.4, 90), (.52, 170), (.9, 4)), 380, 4200, (1.5, 5), 1.9), 0, -2), (thump(.3, 108, 52, .025, .055, .005, 2.2), 0, -7))
    elif stuff == "bone":
        y = mix(d, (bones(), 0, 0), (hit(.3, touches(8, .06, .06, .0004), matter(520, 5600, 34, -1.6, (.026, .007))), .0, 0), (hit(.2, touches(3, .01, .02, .0006), matter(330, 3000, 30, -2.4, (.04, .008))), .60, -9), (air(.5, 700, .8, hump(.5, .08)), 0, -9))
    elif stuff == "wood":
        y = mix(d, (creak(.4, lines(.4, (0, 110), (.4, 30)), (330, 720, 1390, 2500), (0, -2, -5, -9), (.014, .010, .006, .004), .5) * lines(.4, (0, 1), (.4, 0)), 0, -1), *[(hit(.2, touches(3, .01, .02, .0007), matter(260 * f, 3400 * f, 40, -2.6, (.045, .008), ((420 * f, 6, .2),))), a, lv) for a, f, lv in ((0, 1, 0), (.07, 1.3, -4), (.46, .9, -5), (.55, 1.2, -8))], (rustle(.8, lines(.8, (0, 1), (.8, 0)), 1500, 8000, 360), 0, -5))
    elif stuff == "void":
        y = mix(d, (hit(.4, touches(8, .05, .05, .0002), matter(980, 9000, 50, -1.4, (.07, .02))), 0, -1), (thump(.5, 120, 40, .04, .10, .002, 2.8), 0, -1), (suck(d, .98, 240, 2300, .7, 2.4), 0, -3), (whump(.22, 100, 40, .02, .04), .98, -7), (grains(d, lines(d, (0, 60), (.9, 150), (1.0, 0), (d, 0)), 900, 6500, (3, 10), 2.0), 0, -7))
    else:
        y = mix(d, (air(.8, lines(.8, (0, 1500), (.8, 420)), .8, lines(.8, (0, 0), (.03, 1), (.8, 0), bend=1.5) * (.7 + .3 * wander(.8, 18))), 0, 0), (grains(d, lines(d, (0, 220), (.42, 160), (.7, 60), (d, 5)), 1300, 8500, (2, 7), 2.2), 0, -1), (hit(.3, touches(7, .06, .06, .0008), matter(420, 4600, 50, -2, (.05, .010))), 0, -2), (hit(.2, touches(4, .02, .02, .0008), matter(520, 5200, 40, -2, (.04, .008))), .42, -8))
    return room(mix(d, (y, 0, 0), (up, at, -6)), wet=-12, long=.8)


# ================================================================================================ waves: one row of each, as the fight lays them down
# A wave runs along the ground row by row; the fight plays one of these for each row at the moment it sets out (stage/Waves).

def row_fire():
    """Tongues shoot up out of burst ground, lean over and are gone."""
    f = rnd(.9, 1.12)
    d = .44
    e = lines(d, (0, 0), (.012, .8), (.075, 1), (d, 0), bend=1.4)
    y = mix(d, (air(d, lines(d, (0, 620 * f), (.07, 1700 * f), (d, 560 * f)), .75, e * (.7 + .3 * wander(d, 26))), 0, 0), (thump(.2, 135 * f, 62, .02, .04, .003, 2.4), 0, -3), (unit(band(white(.1), 700, 6000)) * ebb(.1, .010, .03, .3, .002), 0, -5), (grains(d, lines(d, (0, 90), (.08, 200), (d, 12)), 1600, 9000, (2, 7), 2.2), 0, -4))
    return room(y, wet=-17)


def row_ice():
    """Spikes punch up through the ground."""
    f = rnd(.88, 1.14)
    d = .36
    y = mix(d, (snap(.03, 1900 * f, 12000, .0026), 0, -4), (hit(.3, touches(5, .03, .025, .0004), matter(520 * f, 7800 * f, 60, -1.4, (.05, .014), ((1100 * f, 5, .3),))), 0, 0), (unit(band(white(.14), 700, 6500)) * ebb(.14, .008, .03, .3) * rough(.14, 110, .7), 0, -3), (thump(.2, 180 * f, 82, .014, .035, .001, 2.2), 0, -6), (grains(d, lines(d, (0, 220), (d, 6)), 2600, 10500, (8, 24), 1.9), .004, -7))
    return room(press(y, 3), wet=-15)


def row_earth():
    """The ground heaves, a slab goes up on its edge, and drops back."""
    f = rnd(.9, 1.12)
    d = .52
    y = mix(d, (thump(.4, 128 * f, 44 * f, .03, .075, .002, 2.8), 0, 0), (hit(.4, touches(7, .04, .035, .0012), matter(160 * f, 2700 * f, 70, -2.8, (.045, .009))), 0, 0), (unit(band(white(.24), 200, 2300)) * ebb(.24, .016, .06, .3, .002) * rough(.24, 62, .8), 0, -2), (grains(d, lines(d, (0, 170), (.3, 60), (d, 5)), 280, 3600, (1.5, 5), 1.8), .005, -3))
    return room(press(y, 3), wet=-15)


def row_storm():
    """It strikes the ground: there, gone, and there another way."""
    f = rnd(.9, 1.12)
    d = .40
    y = mix(d, (snap(.02, 1700, 14000, .0016, .0002), 0, 0), (unit(band(white(.2), 900 * f, 9500)) * ebb(.2, .009, .028, .35) * rough(.2, 240, .85), 0, 0), (band(np.sign(np.sin(by(lines(.2, (0, 170 * f), (.2, 84)), .2))), 260, 3600) * fall(.2, .025, .001), 0, -4), (thump(.25, 165 * f, 62, .02, .04, .001, 2.6), 0, -4), (arcs(d, lines(d, (0, 0), (.06, 26), (d, 2)), 1700, 10500), 0, -7))
    return room(press(y, 4), wet=-15)


def row_arcane():
    """A round of marks opens on the ground and a cut gem stands up out of it. On D: the fight gives each its height."""
    d = .46
    y = mix(d, (glass(note("D5"), .44, .11, -18), 0, 0), (_bent(lines(d, (0, note("D4")), (.12, note("D5")), (d, note("D5"))), 1.414, 1.8, d) * lines(d, (0, .3), (.03, 1), (.2, .4), (d, 0)), 0, -3), (air(d, lines(d, (0, 1500), (.1, 4200), (d, 2600)), .4, lines(d, (0, .3), (.05, 1), (d, 0), bend=1.4)), 0, -7), (hit(.12, touches(2, .004, .006, .0003), matter(1400, 8200, 20, -1.2, (.03, .009))), 0, -9))
    return room(y, wet=-14, long=.45)


def row_light():
    """A flower of gold opens on the ground and a shaft of light stands in it. On D: a file of them is a tune that climbs."""
    d = .60
    y = mix(d, (chime(note("D5"), .58, .13, -28), 0, 0), (np.sin(by(note("D4"), d)) * fall(d, .10, .004), 0, -8), (air(d, lines(d, (0, 2600), (.1, 6200), (d, 4200)), .45, lines(d, (0, .4), (.04, 1), (d, 0), bend=1.6)), 0, -8))
    return room(y, wet=-13, long=.5)


def row_void():
    """The ground tears open on nothing, and what was there goes in."""
    f = rnd(.92, 1.09)
    d = .52
    y = mix(d, (unit(band(white(.12), 900, 7500)) * ebb(.12, .008, .03, .35, .0006) * rough(.12, 230, .8), 0, -2), (thump(.4, 118 * f, 40, .04, .075, .001, 2.8), 0, 0), (_bent(lines(d, (0, 370 * f), (.1, 160 * f), (d, 96 * f)), 1.07, 2.8, d) * fall(d, .09, .001), 0, -3), (suck(d, .34, 260, 2400, .7, 1.8), 0, -5))
    return room(y, wet=-13, long=.5, hi=3200)


def row_spores():
    """A puffball swells out of the ground and pops (330 ms): what is heard is the pop."""
    f = rnd(.86, 1.16)
    d = .40
    y = mix(d, (bubble(230 * f, .4), 0, 0), (snap(.03, 600, 4200, .004), .012, -4), (air(d, lines(d, (0, 1600 * f), (d, 520 * f)), .85, lines(d, (0, 0), (.03, 1), (d, 0), bend=1.8)), .008, 0), (bubbles(d, lines(d, (0, 0), (.1, 30), (d, 3)), 300, 1200, .2), 0, -9))
    return room(y, wet=-15)


def row_arrows():
    """An arrow out of the sky stands in the ground and quivers; there are more of them behind it."""
    f = rnd(.9, 1.12)
    d = .36
    y = mix(d, (air(.10, lines(.10, (0, 4200), (.10, 1900)), .5, lines(.10, (0, .15), (.09, 1), (.10, 0), bend=1.4)), 0, -5), (snap(.02, 1800, 10000, .002), .092, -2), (hit(.2, touches(3, .010, .012, .0006), matter(300 * f, 4600 * f, 50, -2.5, (.036, .007), ((420 * f, 5, .2),))), .092, 0), (thump(.14, 190 * f, 96, .012, .028, .001, 2.0), .092, -6),
            (np.sin(by(330 * f, .24)) * (.3 + .7 * np.sin(by(43, .24)) ** 2) * fall(.24, .055, .002), .096, -8), (hit(.12, touches(3, .010, .012, .0006), matter(360 * f, 4600 * f, 40, -2.5, (.03, .007))), rnd(.13, .17), -7))
    return room(press(y, 3), wet=-16)


def whirls():
    """Whirls of wind stand up, weave there and come apart: one breath that goes round, quicker and quicker, and is past."""
    d = 1.16
    t = tt(d)
    turn = .42 + .58 * np.maximum(0, np.sin(by(lines(d, (0, 4), (.7, 10.5), (d, 6)), d))) ** .8
    other = .42 + .58 * np.maximum(0, np.sin(by(lines(d, (0, 3), (.7, 8), (d, 5)), d) + 2)) ** .8
    e = lines(d, (0, .15), (.28, .8), (.68, 1), (d, 0), bend=1.2)
    y = mix(d, (air(d, lines(d, (0, 360), (.68, 1250), (d, 520)), .55, e * turn), 0, 0), (air(d, lines(d, (0, 620), (.68, 2300), (d, 900)), .5, e * other), 0, -4), (air(d, 130, .5, e), 0, -5), (whistle(d, lines(d, (0, 520), (.68, 1180), (d, 560)), .05, 26, .4, e * turn), 0, -8), (rustle(d, .7 * e * other, 1200, 6500, 300), 0, -9))
    return room(y, wet=-14, long=.5)


def heart_blast():
    """The heart of an explosion: a crown of fire bursts out of the ground, and stones and smoke roll away from it."""
    d = 1.36
    f = rnd(.96, 1.04)
    y = mix(d, (snap(.05, 1000, 11000, .005, .0003), 0, -4), (thump(1.1, 158 * f, 29, .05, .22, .0015, 3.2), 0, 2), (air(1.0, lines(1.0, (0, 1900), (.07, 800), (1.0, 170)), .95, ebb(1.0, .06, .20, .45, .003) * rough(1.0, 44, .5), grain=512), 0, 0), (unit(band(white(.5), 380, 5200)) * ebb(.5, .015, .08, .3) * rough(.5, 88, .6), 0, -2),
            (grains(d, lines(d, (0, 40), (.10, 80), (.5, 240), (.8, 130), (d, 4)), 320, 4600, (1.6, 6), 1.8), .01, -4), (air(d, 330, .8, lines(d, (0, 0), (.3, 1), (d, 0)) * rough(d, 14, .6)), 0, -7))
    return room(press(y, 3), wet=-12, long=.8)


def heart_hole():
    """A hole in the air over the middle of them: it draws everything to it for half a second and more, and folds shut (1.1 s)."""
    d = 1.52
    t = tt(d)
    pull = lines(d, (0, .12), (1.06, 1), (1.10, .04), (d, 0)) ** 1.6
    f = lines(d, (0, 98), (1.08, 49), (d, 46))
    y = mix(d, (air(d, lines(d, (0, 3000), (1.06, 300), (d, 200)), .8, pull * (.7 + .3 * np.sin(by(lines(d, (0, 5), (1.06, 15), (d, 15)), d)))), 0, 0), ((np.sin(by(f, d)) + .5 * np.sin(by(f * 3.02, d)) + .3 * np.sin(by(f * 5.05, d))) * lines(d, (0, 0), (.06, .5), (1.06, 1), (1.12, .1), (d, 0)), 0, 0), (_bent(lines(d, (0, 440), (1.06, 146), (d, 140)), 1.07, 2.6, d) * pull, 0, -6),
            (whump(.40, 110, 30, .03, .09), 1.08, 1), (snap(.05, 500, 4200, .005), 1.08, -5), (grains(d, lines(d, (0, 30), (1.0, 240), (1.07, 0), (d, 0)), 500, 5200, (2, 7), 2.0), 0, -6))
    return room(y, wet=-10, long=1.1, hi=3000)


# ================================================================================================ the great moves of the big ones
# Each is heard twice: as it gathers at whoever makes it (it begins 1.45 or 1.8 s before the first blow, and is over as that falls),
# and as it strikes, with what it leaves among them. Louder than any hit but the last one: they are the fight's thunder.

def rift_gathers():
    """The ground about the Chieftain cracks and glows; stones tear loose, rise and tremble (from 120 ms), and fall as he strikes (1.48 s)."""
    d = 1.76
    u = np.clip(tt(d) / 1.48, 0, 1)
    e = (.12 + .88 * u ** 1.5) * np.where(tt(d) < 1.50, 1, np.exp(-np.maximum(tt(d) - 1.50, 0) / .05))
    y = mix(d, (air(d, 44 + 34 * u, .5, e * (.7 + .3 * wander(d, 9)), grain=2048), 0, -1), (unit(band(white(d), 120, 1200)) * e * rough(d, 21, .85), 0, 0), (air(d, 300 + 900 * u ** 2, .7, e ** 1.5 * (.7 + .3 * wander(d, 17))), 0, -6), (grains(d, 40 + 170 * u, 260, 3400, (1.5, 5), 1.8) * np.clip(e * 2, 0, 1), 0, -4),
            *[(mix(.4, (hit(.3, touches(5, .03, .03, .0012), matter(170 * g, 2700 * g, 60, -2.8, (.05, .009))), 0, 0), (thump(.3, 120 * g, 52, .02, .05, .002, 2.4), 0, -3)), at, lv) for at, g, lv in ((.10, 1, -6), (.30, 1.15, -8), (.44, .9, -7), (.93, 1.1, -7))],
            ((np.sin(by(73.4 * 2 ** (.33 * u), d)) + .5 * np.sin(by(220 * 2 ** (.33 * u) * 1.01, d)) + .3 * np.sin(by(367 * 2 ** (.33 * u), d))) * e, 0, -5))
    return room(warm(y, 1.8), wet=-13, long=.7)


def rift():
    """Slabs as long as a man punch up under them (33 to 67 ms), the ground opens along the whole rank with fire in it (to 430), and by and by a crust goes over it."""
    d = 2.05
    y = mix(d, (snap(.06, 900, 10000, .006, .0003), 0, -4), (thump(1.4, 150, 24, .06, .30, .0015, 3.4), 0, 2), (unit(band(white(1.2), 110, 2400)) * ebb(1.2, .035, .22, .45, .002) * rough(1.2, 34, .75), 0, 0), *[(_slab(g, .16), at, lv) for at, g, lv in ((.0, .75, -1), (.10, .92, -3), (.22, 1.1, -4), (.35, .85, -3), (.43, 1.2, -6))],
            (air(d, lines(d, (0, 420), (.4, 760), (d, 300)), .85, lines(d, (0, 0), (.12, .8), (.4, 1), (1.0, .55), (d, 0)) * (.62 + .38 * np.sin(by(8, d)) * (.5 + .5 * wander(d, 7)))), 0, -3), (grains(d, lines(d, (0, 80), (.15, 260), (.7, 130), (d, 10)), 300, 5200, (1.6, 6), 1.8), .01, -4), (air(d, 62, .5, lines(d, (0, 1), (d, 0))), 0, -5))
    return room(press(y, 3), wet=-11, long=1.0)


def bile_gathers():
    """A sour pool spreads under the Brute; bubbles as large as heads swell round its belly (380 ms and 1.07 s) and tremble; it is stretched to bursting (1.43 s)."""
    d = 1.62
    u = np.clip(tt(d) / 1.43, 0, 1)
    e = (.15 + .85 * u ** 1.4) * np.where(tt(d) < 1.45, 1, np.exp(-np.maximum(tt(d) - 1.45, 0) / .03))
    y = mix(d, (bubbles(d, 8 + 52 * u, 95, 620, .2) * np.clip(e * 1.6, 0, 1), 0, 0), (air(d, 160 + 120 * u, .7, e * (.55 + .45 * np.sin(by(3 + 9 * u, d)))), 0, -3), (creak(d, 40 + 110 * u ** 2, (300, 690, 1240, 2150), (-2, 0, -2, -6), (.013, .010, .008, .005), .35) * e, 0, 0), (whistle(d, 330 + 420 * u ** 1.6, .03, 18, .5, e ** 1.4), 0, -3), (air(d, 5200, .5, e * (.5 + .5 * np.abs(wander(d, 18)))), 0, -13),
            (bubble(104, .5), .30, -1), (bubble(84, .5), 1.0, 0), (np.sin(by(55 + 18 * u, d)) * e, 0, -8))
    return room(warm(y, 1.7), wet=-14, long=.5)


def bile():
    """It bursts over them: a crown of bile, great bubbles that pop, and it runs down; and a pool among them goes on working (380 and 500 ms)."""
    d = 1.70
    y = mix(d, (splash(1), 0, 0), (thump(.9, 140, 34, .045, .16, .0015, 3.0), 0, 1), (unit(band(white(.4), 300, 4200)) * ebb(.4, .018, .07, .35, .001) * rough(.4, 70, .6), 0, 0), (bubbles(d, lines(d, (0, 200), (.15, 120), (.6, 40), (d, 6)), 110, 1300, .18), .01, 0), *[(bubble(f, .4), at, lv) for f, at, lv in ((120, .10, -3), (98, .30, -3), (88, .42, -2), (132, .74, -7), (108, 1.05, -9))],
            (air(d, 5400, .5, lines(d, (0, .6), (.2, 1), (d, 0), bend=1.4) * (.5 + .5 * np.abs(wander(d, 22)))), 0, -10))
    return room(press(y, 3), wet=-12, long=.7)


def roots_gather():
    """Thorned roots come out of the ground round Hedera one after another (50 to 770 ms), bow over and sway, leaves go round, and a thin note climbs out of her."""
    d = 1.62
    u = np.clip(tt(d) / 1.46, 0, 1)
    e = (.15 + .85 * u ** 1.3) * np.where(tt(d) < 1.47, 1, np.exp(-np.maximum(tt(d) - 1.47, 0) / .04))
    y = mix(d, (creak(d, 34 + 70 * u, (270, 610, 1150, 2100), (0, -2, -5, -10), (.018, .012, .008, .005), .5) * e, 0, 0), (unit(band(white(d), 150, 1300)) * e * rough(d, 24, .85), 0, -3), (rustle(d, e * (.5 + .5 * np.sin(by(4 + 5 * u, d))), 1300, 8000, 520), 0, -3),
            *[(mix(.3, (hit(.26, touches(4, .03, .03, .0011), matter(200 * g, 2600 * g, 40, -2.8, (.035, .008))), 0, 0), (grains(.28, lines(.28, (0, 220), (.28, 6)), 400, 4200, (1.4, 4), 1.8), 0, -1)), at, -7) for at, g in ((.03, 1), (.15, 1.2), (.29, .9), (.44, 1.1), (.56, .8), (.68, 1.25))],
            (whistle(d, 880 * 2 ** (.9 * u ** 1.5), .012, 9, .3, e ** 2.2), 0, -4), (whistle(d, 932 * 2 ** (.9 * u ** 1.5), .012, 9, .3, e ** 2.2), 0, -6))
    return room(y, wet=-13, long=.6)


def roots():
    """The scream goes through them, roots shoot up round everybody and shut (33 to 230 ms), and the ground is grown over with them until they draw back (from 1.37 s)."""
    d = 2.0
    t = tt(.9)
    f = lines(.9, (0, 1240), (.08, 1760), (.4, 1560), (.9, 980)) * (1 + .03 * np.sin(2 * np.pi * 27 * t) + .02 * wander(.9, 70))
    ph = by(f, .9)
    scream = (np.sin(ph) + .7 * np.sin(1.06 * ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.03 * ph)) * lines(.9, (0, .3), (.03, 1), (.45, .7), (.9, 0)) * (.6 + .4 * np.sin(2 * np.pi * 71 * t))
    y = mix(d, (scream, 0, 0), (band(white(.9), 1500, 7000) * lines(.9, (0, .4), (.03, 1), (.4, .5), (.9, 0)), 0, -5), (thump(.7, 140, 42, .04, .12, .0015, 2.8), 0, -1), (unit(band(white(.7), 200, 2600)) * ebb(.7, .03, .12, .4, .002) * rough(.7, 44, .85), 0, -1),
            (creak(d, lines(d, (0, 160), (.4, 70), (1.3, 26), (1.6, 80), (d, 20)), (320, 720, 1340, 2300), (0, -2, -5, -10), (.015, .010, .007, .004), .5) * lines(d, (0, 1), (.35, .6), (1.2, .15), (1.55, .45), (d, 0)), 0, -2), (rustle(d, lines(d, (0, 1), (.4, .5), (1.2, .1), (1.55, .5), (d, 0)), 1300, 8000, 520), 0, -5),
            *[(lash(0), at, lv) for at, lv in ((.05, -6), (.12, -7), (.22, -8))])
    return room(press(y, 3), wet=-11, long=.9)


def furnace_gathers():
    """Fire comes out of the ground round the Golem and goes round it, faster and nearer, and its iron begins to sing."""
    d = 1.74
    u = np.clip(tt(d) / 1.57, 0, 1)
    e = (.12 + .88 * u ** 1.4) * np.where(tt(d) < 1.58, 1, np.exp(-np.maximum(tt(d) - 1.58, 0) / .04))
    turn = .40 + .60 * np.maximum(0, np.sin(by(1.6 + 8.5 * u ** 1.6, d))) ** .8
    y = mix(d, (air(d, 300 + 900 * u ** 1.3, .75, e * turn), 0, 0), (air(d, 90 + 40 * u, .45, e), 0, -3), (air(d, 3200 + 1900 * u, .55, e ** 1.3 * turn), 0, -7), (grains(d, 30 + 210 * u, 1500, 9000, (2, 7), 2.2) * np.clip(2 * e, 0, 1), 0, -4),
            (sum(np.sin(by(h * (1 + .06 * u), d)) * g for h, g in ((233, 1), (377, .8), (611, .6), (988, .35))) * e ** 1.7, 0, -5), (creak(d, 26 + 40 * u, (410, 930, 1840), (0, -3, -7), (.03, .022, .012), .3) * e, 0, -8), (_plate("iron", .8), .02, -9), (_plate("iron", .7), .50, -10))
    return room(warm(y, 1.6), wet=-14, long=.6)


def furnace():
    """A wheel of fire five blocks wide goes round among them, whoomp after whoomp, slows, and burns down to a ring (1.35 s)."""
    d = 1.88
    turn = .30 + .70 * np.maximum(0, np.sin(by(lines(d, (0, 7.5), (.5, 6), (1.2, 2.6), (d, 1.5)), d) + 1.2)) ** .9
    e = lines(d, (0, .7), (.03, 1), (.55, .85), (1.35, .30), (d, 0))
    y = mix(d, (snap(.05, 900, 9000, .005), 0, -5), (thump(.9, 150, 36, .04, .16, .0015, 3.0), 0, 1), (air(d, lines(d, (0, 1300), (.5, 820), (d, 330)), .85, e * turn, grain=512), 0, 1), (air(d, 4200, .6, e ** 1.3 * turn), 0, -6), (air(d, 110, .5, e * turn), 0, -2), (unit(band(white(.4), 400, 5000)) * ebb(.4, .014, .07, .3) * rough(.4, 90, .6), 0, -2),
            (grains(d, lines(d, (0, 120), (.2, 230), (1.0, 130), (d, 16)), 1400, 9000, (2, 7), 2.1), 0, -5), (iron(1), 0, -5), (sum(np.sin(by(h, d)) * g for h, g in ((247, 1), (399, .7), (647, .5))) * e * turn, 0, -9))
    return room(press(y, 3), wet=-12, long=.7)


def belly_gathers():
    """The Feastmaster stamps, and stamps harder: dishes, bones and stones hop on the ground, higher each time (they come down at 820 ms, 1.27 and 1.52 s)."""
    d = 1.76

    def stamp(g, hop, seed_):
        k = .60
        z = mix(k, (thump(.5, 128, 38, .035, .11, .003, 3.0), 0, 0), (unit(band(white(.3), 140, 1700)) * ebb(.3, .016, .06, .3, .002) * rough(.3, 52, .7), 0, -3))
        for i in range(5):
            f = rnd(.85, 1.25)
            z = mix(k, (z, 0, 0), (strike(.18, [1650 * f, 2730 * f, 4180 * f, 6100 * f], [0, -2, -5, -9], [.045, .035, .022, .014], .0002, .02) if i % 2 else hit(.14, touches(2, .004, .006, .0004), matter(720 * f, 5200 * f, 20, -1.8, (.024, .006))), hop + rnd(-.02, .05), -9 + rnd(-3, 1)))
        return peak(z) * g
    y = np.zeros(n_(d))
    for at, g, hop in ((.0, .45, .18), (.48, .68, .30), (.93, .85, .32), (1.36, 1.0, .15)):
        put(y, stamp(g, hop, 0), at)
    y = mix(d, (y, 0, 0), (low(sum(np.sin(h * by(lines(d, (0, 55), (1.5, 82), (d, 82)), d)) / h for h in range(1, 10)), 700) * lines(d, (0, 0), (1.5, 1), (1.56, 0), (d, 0)) ** 1.3 * (.6 + .4 * np.abs(wander(d, 12))), 0, -5))
    return room(press(y, 2), wet=-13, long=.5)


def quake():
    """Belly Quake strikes: three rings of ground heave up one behind the other (100, 217 and 300 to 500 ms), and the whole table comes down after them."""
    d = 1.76

    def clatter(k, many):
        z = np.zeros(n_(k))
        for _ in range(many):
            f = rnd(.8, 1.3)
            put(z, strike(.2, [1580 * f, 2610 * f, 4020 * f, 5900 * f], [0, -2, -5, -9], [.06, .045, .03, .018], .0002, .02) if rnd() < .5 else peak(hit(.16, touches(2, .004, .006, .0004), matter(620 * f, 5000 * f, 20, -1.8, (.028, .006)))), rnd(0, k - .2) ** 1.0, rnd(.2, 1))
        return z
    y = mix(d, (thump(1.3, 138, 23, .06, .30, .0015, 3.4), 0, 2), (snap(.05, 700, 6500, .006), 0, -6), *[(mix(.7, (thump(.6, 118 * g, 34, .04, .12, .002, 2.8), 0, 0), (unit(band(white(.5), 130, 1900)) * ebb(.5, .02, .09, .35, .002) * rough(.5, 44, .75), 0, 0)), at, lv) for at, g, lv in ((.0, 1, 0), (.10, 1.1, -2), (.217, .95, -3), (.33, 1.05, -5))],
            (clatter(.9, 14), .26, -6), (clatter(.8, 9), .70, -10), (grains(d, lines(d, (0, 90), (.2, 260), (.8, 120), (d, 5)), 260, 3800, (1.5, 5), 1.8), 0, -3), (air(d, 420, .8, lines(d, (0, 0), (.15, 1), (d, 0), bend=1.4) * rough(d, 18, .5)), 0, -6))
    return room(press(y, 3), wet=-12, long=.8)


def void_gathers():
    """Violet light and black splinters are drawn to the Bear's mouth, one swarm after another (470 ms to 1.28 s), and the air before it goes dark."""
    d = 1.62
    u = np.clip(tt(d) / 1.46, 0, 1)
    e = (.10 + .90 * u ** 1.6) * np.where(tt(d) < 1.47, 1, np.exp(-np.maximum(tt(d) - 1.47, 0) / .012))
    f = 49 + 26 * u
    saw = 2 * (np.cumsum(f * (1 + .04 * wander(d, 12))) / SR % 1) - 1
    y = mix(d, (air(d, 3600 * (.09 ** (u ** .8)), .8, e * (.7 + .3 * wander(d, 19))), 0, 0), ((.7 * band(saw, 180, 520) + .5 * band(saw, 700, 1300) + .5 * low(saw, 160)) * e * (.55 + .45 * np.abs(wander(d, 23))), 0, -1), (_bent(300 * 2 ** (-.8 * u), 1.07, 2.8 * u, d) * e ** 1.5, 0, -6), (arcs(d, 4 + 22 * u, 1500, 8000) * e, 0, -9),
            *[(suck(.30, .28, 500, 4200, .6, 2.0), at - .28, -7 + 3 * i) for i, at in enumerate((.467, .633, .767, .933, 1.083, 1.283))])
    return room(warm(y, 1.6), wet=-11, long=.9, hi=3200)


def void_rips():
    """Rift Roar strikes: the air tears open in three gaps and stands open behind them; what is near is drawn in until they shut (700 ms to 1.7 s)."""
    d = 2.05
    pull = lines(d, (0, .2), (.4, .6), (1.30, 1), (1.36, .3), (1.70, .5), (1.74, 0), (d, 0)) ** 1.4
    y = mix(d, (tear(1), 0, 0), (tear(1), .06, -3), (tear(0), .13, -4), (thump(1.3, 132, 25, .07, .30, .0015, 3.4), 0, 2), (air(d, lines(d, (0, 1400), (1.3, 320), (d, 200)), .75, pull * (.7 + .3 * wander(d, 14))), 0, -2), ((np.sin(by(55, d)) + .6 * np.sin(by(164, d)) + .4 * np.sin(by(277, d))) * lines(d, (0, 0), (.1, 1), (1.3, .7), (1.7, .2), (d, 0)), 0, -3),
            (whump(.40, 108, 30, .03, .08), 1.32, -5), (whump(.36, 120, 36, .03, .06), 1.71, -8), (arcs(d, lines(d, (0, 20), (1.6, 5), (d, 0)), 1500, 8500), 0, -11))
    return room(press(y, 3), wet=-10, long=1.1, hi=3200)


def stones_rise():
    """Boulders tear loose round the Guardian (117, 233 and 533 ms), rise over its head, and shoot up out of sight (1.55 s)."""
    d = 1.72
    u = np.clip(tt(d) / 1.55, 0, 1)
    e = (.15 + .85 * u ** 1.4) * np.where(tt(d) < 1.56, 1, np.exp(-np.maximum(tt(d) - 1.56, 0) / .05))
    y = mix(d, (unit(band(white(d), 90, 900)) * e * rough(d, 17, .85), 0, 0), (air(d, 52 + 22 * u, .5, e, grain=2048), 0, -1), (sum(np.sin(by(h * 2 ** (.42 * u ** 1.4), d)) * g for h, g in ((73.4, 1), (110, .8), (220, .5), (331, .3))) * e, 0, -4), *[(_slab(g, .18), at, lv) for at, g, lv in ((.10, .8, -4), (.22, .95, -5), (.53, .7, -4), (.93, 1.05, -8))],
            (grains(d, 90 + 60 * u, 240, 3200, (1.5, 5), 1.8), 0, -5), (air(.52, lines(.52, (0, 260), (.46, 1900), (.52, 2200)), .7, lines(.52, (0, 0), (.44, 1), (.52, 0), bend=2)), 1.12, -3))
    return room(warm(y, 1.6), wet=-12, long=.8)


def mountain():
    """A boulder wider than a man comes down on each of them, and the ground they stand on breaks: slabs, three boulders sunk in it, dust that rolls away."""
    d = 1.92
    y = mix(d, (thump(1.5, 148, 21, .065, .36, .0015, 3.6), 0, 3), (hit(.9, touches(12, .10, .09, .0014), matter(105, 2600, 120, -2.8, (.08, .010))), 0, 0), (snap(.06, 700, 7000, .007, .0003), 0, -4), (unit(band(white(1.1), 100, 2100)) * ebb(1.1, .03, .18, .42, .002) * rough(1.1, 30, .75), 0, 0), *[(_slab(g, .2), at, lv) for at, g, lv in ((.05, .62, 0), (.13, .75, -2), (.25, .66, -2), (.42, .9, -5), (.535, .8, -5))],
            (grains(d, lines(d, (0, 80), (.15, 260), (.6, 150), (.9, 170), (d, 5)), 220, 3600, (1.5, 6), 1.8), .01, -2), (air(d, lines(d, (0, 520), (d, 210)), .85, lines(d, (0, 0), (.2, 1), (d, 0), bend=1.3) * rough(d, 15, .5)), 0, -5))
    return room(press(y, 3), wet=-11, long=1.1)


def stare_gathers():
    """The ground round the Eye goes dark, and out of it rise eyes that turn to look (230 and 500 ms): a low cluster, and lids that are heard to open."""
    d = 1.62
    u = np.clip(tt(d) / 1.46, 0, 1)
    e = (.10 + .90 * u ** 1.5) * np.where(tt(d) < 1.47, 1, np.exp(-np.maximum(tt(d) - 1.47, 0) / .02))
    lean = 1 + .012 * np.sin(by(.9 + 5 * u, d))
    y = mix(d, (sum(np.sin(by(h * lean ** k, d)) * g for k, (h, g) in enumerate(((73.4, 1), (77.8, .8), (146.8, .7), (155.6, .55), (220, .4), (233, .35), (440, .12), (466, .10)))) * e, 0, 0), (voice(note("D3"), d, 1.3, .12, (300, 620, 1900), -26, .008) * e, 0, -3), (air(d, 2600 * (.26 ** u), .7, e), 0, 0), (whistle(d, note("D6") * (1 + .06 * u), .004, 11, .2, e ** 2.0), 0, -6),
            *[(mix(.2, (bubble(f, .35), 0, 0), (creak(.10, 110, (620, 1400), (0, -4), (.006, .004), .4), 0, -3), (snap(.02, 900, 4500, .002), .03, -6)), at, -7) for at, f in ((.22, 330), (.33, 410), (.50, 290), (.61, 370), (.78, 450), (.95, 340))])
    return room(y, wet=-10, long=1.1, hi=3000)


def stare():
    """An eye as wide as he is opens before each of them and looks him through; the light goes hard and white-violet, then all of them blink and shut (830 ms), and a pool full of eyes sinks."""
    d = 2.05
    beam = lines(d, (0, 0), (.02, 1), (.66, .8), (.84, 0), (d, 0))
    y = mix(d, (snap(.05, 1200, 12000, .005), 0, -4), (thump(1.0, 140, 30, .05, .20, .0015, 3.2), 0, 1), (sum(np.sin(by(h * (1 + .008 * np.sin(by(31, d))), d)) * g for h, g in ((146.8, 1), (155.6, .9), (293.7, .8), (311, .7), (587, .45), (622, .4), (1175, .25), (1245, .2))) * beam, 0, 0), (band(np.sign(np.sin(by(73.4, d))), 500, 5200) * beam * rough(d, 90, .6), 0, -3), (air(d, 3000, .7, beam), 0, -5),
            (_bent(lines(d, (0, 880), (.10, 293), (d, 146)), 1.07, 3.4, d) * fall(d, .14, .001), 0, -3), (whump(.40, 116, 36, .03, .08), .83, -4), (hit(.2, touches(3, .02, .02, .001), matter(300, 3000, 30, -2.6, (.03, .008))), .83, -8), ((np.sin(by(73.4, d)) + .6 * np.sin(by(77.8 * 2, d))) * lines(d, (0, 0), (.85, 0), (1.0, 1), (d, 0)), 0, -7),
            *[(bubble(f, .3), at, -9 - 2 * i) for i, (at, f) in enumerate(((1.16, 260), (1.38, 210), (1.62, 230)))])
    return room(press(y, 3), wet=-10, long=1.1, hi=3600)


# ================================================================================================ the die in its dish
def die_air(d):
    """Thrown: it leaves the fingers and turns over in the air, quicker as it falls, for so long (d); then it is in its dish, and what it says comes after it."""
    t = tt(d + .012)
    d_ = len(t) / SR
    u = np.clip(t / d, 0, 1)
    out_ = np.clip((d_ - t) / .012, 0, 1)
    spin_ = .40 + .60 * np.maximum(0, np.sin(by(17 + 14 * u, d_))) ** .7
    y = mix(d_, (_knock(rnd(.82, .92), 5), 0, -5), (_knock(rnd(.9, 1.0), 7), rnd(.030, .045), -9), (air(d_, 900 + 1300 * u ** 2, .55, (.25 + .75 * u ** 1.4) * spin_ * out_), 0, 0), (whistle(d_, 620 + 420 * u ** 2, .012, 30, .4, (.2 + .8 * u) * spin_ * out_), 0, -8))
    return room(press(y, 4), long=.18, wet=-24)


def _dish(f, lv=0.0):
    """The stone in its dish: a hard die on carved stone with a rim of brass, that rings a little."""
    return mix(.42, (_knock(f, 0), 0, 0), (hit(.2, touches(3, .004, .006, .0004), matter(410 * f, 4600 * f, 40, -2.0, (.040, .008), ((720 * f, 6, .15), (1480 * f, 4, .15)))), 0, -1), (strike(.4, [note("D5") * f, note("A5") * f * 1.004, 1893 * f, 2790 * f], [0, -3, -6, -11], [.085, .070, .045, .025], .0004), 0, -7 + lv), (thump(.12, 230, 130, .01, .02, .001, 2.0), 0, -9))


def die_dish():
    """It is down: a knock on stone, it springs (45 and 90 ms), rattles round once, and lies on its number by 0.2 s."""
    f = rnd(.95, 1.06)
    y = np.zeros(n_(.62))
    put(y, peak(_dish(f)), 0, 1)
    for at, lv, g in ((rnd(.086, .098), -9, 1.12), (rnd(.138, .152), -14, 1.2), (rnd(.176, .19), -19, 1.05), (rnd(.205, .22), -24, 1.25)):
        put(y, peak(_knock(f * g, 3)), at, db(lv))
    return room(press(y, 6), wet=-17)


def die_best():
    """A twenty: the stone blazes, and the whole dish rings with it: three bells up, light over them, and the last one stays."""
    d = 1.36
    y = mix(d, (snap(.05, 2400, 14000, .005), 0, -7), (suck(.10, .09, 2600, 7200, .5, 1.6), 0, -8), (chime(note("D5"), 1.2, .30, -30), 0, -4), (chime(note("D6"), 1.2, .30, -24), .045, -2), (chime(note("A6"), 1.1, .30, -26), .105, -1), (chime(note("D7"), 1.0, .34, -28), .165, 0), (glass(note("F7"), .8, .18, -40), .17, -8),
            (air(1.0, lines(1.0, (0, 2800), (.16, 8200), (1.0, 5200)), .45, lines(1.0, (0, 0), (.10, 1), (1.0, 0), bend=1.7)), 0, -9), (sweet(1.0, ("D7", "A7", "F7", "C7"), 24, (.05, .16), (.1, .85)), .05, -10), (_soft(note("D4"), 1.0, .30, .006), 0, -6), (thump(.3, 150, 74, .02, .06, .002, 2.2), 0, -8))
    return room(y, wet=-12, long=.8)


def die_worst():
    """A one: the stone cracks across as it lands, its pieces fall into the dish one after another (to 270 ms), and a slack string goes down with them."""
    d = .92
    f = lines(d, (0, note("F3")), (.08, note("F3")), (.30, note("D3")), (d, note("D3") * .965))
    ph = by(f, d)
    slack = sum(np.sin(h * ph) / h ** 1.05 * np.exp(-tt(d) * (2.0 + 1.9 * h)) for h in range(1, 13))
    y = mix(d, (snap(.04, 1400, 11000, .004), 0, -3), (hit(.4, touches(7, .035, .04, .0003), matter(520, 7600, 60, -1.7, (.045, .010))), 0, 0), (slack * np.clip(tt(d) / .004, 0, 1), .03, 0), (creak(.12, 170, (900, 1900, 3300), (0, -2, -5), (.006, .004, .003), .5), 0, -5), *[(_knock(g, 2), at, lv) for at, g, lv in ((.09, 1.35, -6), (.145, 1.6, -8), (.19, 1.2, -9), (.265, 1.8, -12), (.33, 1.5, -16))], (thump(.3, 140, 60, .03, .07, .002, 2.4), 0, -4))
    return room(press(y, 3), wet=-15, long=.45)


# ================================================================================================ the scenes between the blows
def _brass(names, d, rise=.03, off=.5, bright=1.0):
    return sum(horn(note(nm) * rnd(.998, 1.002), d, rise, off, bright) for nm in names)


def _planted(big=0.0):
    """A pole is driven into the ground: iron shoe, wood, earth, and the cloth drops open behind it."""
    return mix(.9, (_slab(.95 - .2 * big, .12 + .08 * big), 0, 0), (strike(.4, [142 - 20 * big, 231 - 30 * big, 388, 610], [0, -2, -5, -9], [.07, .05, .035, .02], .0012, .02), 0, -2), (thump(.6, 132 - 18 * big, 36, .035, .11 + .06 * big, .0015, 3.0), 0, 0 + 2 * big), (grains(.5, lines(.5, (0, 200), (.5, 5)), 300, 3600, (1.5, 5), 1.8), .01, -7),
               (air(.34, lines(.34, (0, 520), (.10, 1500), (.34, 460)), .7, hump(.34, .09, 1.2, 1.5) * rough(.34, 50, .5)), .10, -6), (air(.30, lines(.30, (0, 560), (.08, 1250), (.30, 460)), .7, hump(.30, .08, 1.2, 1.5) * rough(.30, 50, .5)), .30, -10))


def victory_small():
    """
    An ordinary fight is won, and it takes two seconds: the standard drives into the ground (116 ms), the crest falls into its place (180), light goes
    up behind both (250), and the band's horns say it in four notes. He is walking on again before the last of it has gone.
    """
    d = 2.35
    y = mix(d, (air(.14, lines(.14, (0, 1900), (.14, 500)), .7, hump(.14, .11)), 0, -11), (_planted(), .116, -2), (chime(note("D5"), .9, .22, -14), .180, -9), (drum(87.3, .6, .12), .116, -4),
            (_brass(("A3", "D4", "F4"), .15, .018, .06, 1.1), .25, -4), (_brass(("A3", "D4", "F4"), .13, .018, .05, 1.1), .39, -6), (_brass(("C4", "F4", "A4"), .20, .018, .06, 1.2), .52, -3), (drum(98, .5, .09), .52, -8), (_brass(("D3", "A3", "D4", "F4", "A4", "D5"), 1.30, .022, .95, 1.25), .74, 0), (drum(73.4, 1.0, .26), .74, -2),
            (sum(voice(note(nm), 1.35, .08, .95) for nm in ("D4", "A4", "D5")), .74, -7), (snap(.4, 2600, 11000, .09, .002), .74, -13), *[(chime(note(nm), 1.0, .26, -36), .76 + .10 * i, -9 + i) for i, nm in enumerate(("A5", "D6", "F6"))], (air(1.2, lines(1.2, (0, 2200), (.3, 6000), (1.2, 4200)), .5, lines(1.2, (0, 0), (.25, 1), (1.2, 0), bend=1.4)), .25, -14))
    return hall(room(y, wet=-16, long=.5), long=1.0, wet=-13)


def victory_great():
    """
    One of the great ones is down: his trophy is set into the ground (116 ms), then the band's own standard beside it (816), light opens behind them (950),
    and the horns climb twice before they hold.
    """
    d = 3.55
    y = mix(d, (air(.14, lines(.14, (0, 1700), (.14, 420)), .7, hump(.14, .11)), 0, -11), (_planted(1), .116, 0), (chime(note("D4"), 1.4, .40, -14), .180, -8), (drum(62, 1.0, .30, -14), .116, -2), *[(drum(73.4 if i % 2 else 62, .6, .14, -12), .46 + .118 * i, -12 + 1.6 * i) for i in range(3)], (_brass(("D3", "A3"), .60, .20, .10, .8), .22, -8), (_planted(), .816, -4),
            (_brass(("A3", "D4", "F4"), .15, .018, .06, 1.1), .95, -4), (_brass(("C4", "F4", "A4"), .15, .018, .06, 1.1), 1.10, -4), (_brass(("D4", "F4", "A4", "D5"), .30, .018, .08, 1.2), 1.25, -2), (drum(98, .5, .10), 1.25, -7), (_brass(("C4", "F4", "A4", "C5"), .26, .018, .08, 1.2), 1.58, -3), (_brass(("D2", "D3", "A3", "D4", "F4", "A4", "D5"), 1.60, .025, 1.15, 1.3), 1.86, 0), (drum(55, 1.5, .42), 1.86, 0),
            (sum(voice(note(nm), 1.65, .10, 1.1) for nm in ("D4", "A4", "D5", "F5")), 1.86, -5), (snap(.5, 2400, 11000, .11, .002), 1.86, -12), *[(chime(note(nm), 1.3, .34, -36), 1.90 + .11 * i, -9 + i) for i, nm in enumerate(("D5", "A5", "D6", "F6"))], (air(2.0, lines(2.0, (0, 1800), (.9, 6200), (2.0, 4200)), .5, lines(2.0, (0, 0), (.9, 1), (2.0, 0), bend=1.4)), .95, -13))
    return hall(room(y, wet=-16, long=.5), long=1.5, wet=-11)


def victory_land():
    """
    The one a whole land was afraid of is down. Silence, and something falls out of the sky: his trophy, and the ground answers (466 ms). The standard goes
    in beside it (1.42 s), the great light opens (1.55), voices come in under the horns, and it ends on the land's own chord with every bell there is.
    """
    d = 5.6
    y = mix(d, (air(.50, lines(.50, (0, 2300), (.46, 320), (.50, 280)), .8, lines(.50, (0, .05), (.44, 1), (.50, 0), bend=1.8)), 0, -7), (_planted(1), .466, 2), (thump(1.6, 118, 24, .07, .42, .002, 3.2), .466, 1), (_slab(.6, .3), .466, 0), (chime(note("D3"), 2.6, .80, -18), .50, -5), (_brass(("D2", "A2", "D3"), 1.0, .35, .16, .8), .62, -7), *[(drum(62 if i % 2 else 55, .7, .16, -12), .92 + .125 * i, -13 + 1.8 * i) for i in range(4)], (_planted(), 1.416, -4),
            (_brass(("A3", "D4", "F4"), .17, .02, .06, 1.1), 1.55, -4), (_brass(("A3", "D4", "F4"), .15, .02, .06, 1.1), 1.73, -6), (_brass(("C4", "F4", "A4"), .34, .02, .08, 1.2), 1.90, -3), (drum(98, .6, .12), 1.90, -7), (_brass(("D4", "F4", "A4", "D5"), .34, .02, .08, 1.25), 2.28, -2), (_brass(("F4", "A4", "C5", "F5"), .42, .02, .10, 1.3), 2.66, -1), (drum(87.3, .8, .18), 2.66, -5),
            (_brass(("D2", "D3", "A3", "D4", "F4", "A4", "D5"), 2.35, .03, 1.7, 1.35), 3.14, 0), (_brass(("D5", "A5"), 1.6, .05, 1.2, 1.0), 3.20, -7), (drum(49, 2.0, .55), 3.14, 1), (drum(73.4, 1.0, .3), 3.14, -3), (sum(voice(note(nm), 1.5, .30, .5) for nm in ("D4", "F4", "A4")), 1.70, -7), (sum(voice(note(nm), 2.4, .10, 1.7) for nm in ("D4", "A4", "D5", "F5", "A5")), 3.14, -3), (snap(.7, 2200, 11000, .15, .002), 3.14, -11),
            *[(chime(note(nm), 2.0, .50, -34), 3.18 + .12 * i, -9 + .8 * i) for i, nm in enumerate(("D5", "F5", "A5", "D6", "F6", "A6"))], (air(3.2, lines(3.2, (0, 1500), (1.7, 6400), (3.2, 4200)), .5, lines(3.2, (0, 0), (1.7, 1), (3.2, 0), bend=1.4)), 1.55, -12), (sweet(2.0, ("D7", "A6", "F7", "C7"), 12, (.06, .2), (0, .8)), 3.3, -13))
    return hall(room(y, wet=-16, long=.5), long=2.2, wet=-10)


def victory_die():
    """
    The third way a fight is won: a die as large as a barrel comes down before the band (150 ms), hops once (383), its light opens under it (560), glory goes
    up (620), and the horns say their four notes over that.
    """
    d, o = 2.72, .37
    stone = mix(.5, (hit(.35, touches(3, .004, .008, .0003), matter(520, 7600, 26, -1.4, (.05, .012), ((610, 7, .2), (1420, 6, .2)))), 0, 0), (_slab(1.15, .12), 0, -1), (thump(.45, 150, 48, .03, .09, .0015, 2.8), 0, 0))
    y = mix(d, (air(.17, lines(.17, (0, 2100), (.17, 520)), .7, hump(.17, .14)), 0, -10), (stone, .150, 0), (drum(87.3, .6, .13), .150, -5), (warp(stone, np.full(n_(.4), 1.22)), .383, -8), (sweet(.5, ("D6", "A5", "F6"), 16, (.05, .14), (0, .8)), .40, -14),
            (chime(note("D5"), 1.0, .26, -16), .560, -8), (chime(note("A5"), 1.0, .26, -20), .580, -10), (_brass(("A3", "D4", "F4"), .15, .018, .06, 1.1), .25 + o, -4), (_brass(("A3", "D4", "F4"), .13, .018, .05, 1.1), .39 + o, -6), (_brass(("C4", "F4", "A4"), .20, .018, .06, 1.2), .52 + o, -3), (drum(98, .5, .09), .52 + o, -8),
            (_brass(("D3", "A3", "D4", "F4", "A4", "D5"), 1.30, .022, .95, 1.25), .74 + o, 0), (drum(73.4, 1.0, .26), .74 + o, -2), (sum(voice(note(nm), 1.35, .08, .95) for nm in ("D4", "A4", "D5")), .74 + o, -7), (snap(.4, 2600, 11000, .09, .002), .74 + o, -13),
            *[(chime(note(nm), 1.0, .26, -36), .76 + o + .10 * i, -9 + i) for i, nm in enumerate(("A5", "D6", "F6"))], (air(1.2, lines(1.2, (0, 2200), (.3, 6000), (1.2, 4200)), .5, lines(1.2, (0, 0), (.25, 1), (1.2, 0), bend=1.4)), .25 + o, -14))
    return hall(room(y, wet=-16, long=.5), long=1.0, wet=-13)


def journey_won():
    """
    The whole way is walked. Before them stands the gate of the last land, and light grows in its gap; the standard goes in (616 ms), glory opens (700) and
    the horns call; then the band's ten lights go up round them one after another (from 1.0 s, 150 ms apart), each a note higher, while the two leaves of the
    gate swing away (1.38 to 2.35 s); and with the sun that opens at their feet (2.52) everything stands on the one bright chord of the game, and stays.
    """
    d = 6.1
    leaves = lines(d, (0, 0), (1.34, 0), (1.44, 1), (1.85, .75), (2.25, .55), (2.38, 0), (d, 0))
    y = mix(d, (sum(voice(note(nm), 2.5, .8, .9) for nm in ("F3", "C4")), 0, -10), (air(2.6, lines(2.6, (0, 900), (2.5, 4800), (2.6, 4000)), .5, lines(2.6, (0, 0), (.6, .3), (2.45, 1), (2.6, 0))), 0, -12), (_planted(), .616, -2), (drum(65.4, 1.0, .28), .616, -3),
            (_brass(("C4", "F4", "A4"), .17, .02, .06, 1.1), .70, -5), (_brass(("C4", "F4", "A4"), .15, .02, .06, 1.1), .88, -7), (_brass(("D4", "F4", "A4", "D5"), .62, .02, .30, 1.15), 1.05, -5), (_brass(("C4", "F4", "A4", "C5"), .70, .03, .30, 1.2), 1.72, -4),
            *[(mix(1.1, (tine(note(nm), 1.0, .26, -22), 0, 0), (chime(note(nm), 1.0, .30, -30), 0, -5)), 1.0 + .15 * i, -7 + .25 * i) for i, nm in enumerate(("F4", "A4", "C5", "D5", "F5", "G5", "A5", "C6", "D6", "F6"))],
            (creak(d, lines(d, (0, 20), (1.38, 34), (1.8, 21), (2.35, 11), (d, 11)), (170, 350, 720, 1380), (0, -2, -5, -9), (.020, .014, .010, .006), .4) * leaves, 0, -8), (_slab(.62, .16), 2.37, -10), (thump(.6, 96, 38, .04, .12, .003, 2.4), 2.37, -8),
            *[(drum(65.4 if i % 2 else 87.3, .6, .13, -12), 2.05 + .118 * i, -13 + 2 * i) for i in range(4)],
            (_brass(("F2", "C3", "F3", "A3", "C4", "F4", "A4", "C5"), 2.55, .03, 1.8, 1.35), 2.56, 0), (_brass(("F5", "C5"), 2.0, .06, 1.5, 1.0), 2.62, -8), (drum(43.7, 2.0, .6), 2.56, 1), (drum(87.3, 1.0, .3), 2.56, -4), (sum(voice(note(nm), 2.9, .10, 2.1) for nm in ("F4", "A4", "C5", "F5", "A5")), 2.56, -2),
            (snap(.7, 2200, 11000, .15, .002), 2.56, -11), *[(chime(note(nm), 2.2, .6, -34), 2.60 + .13 * i, -9 + .7 * i) for i, nm in enumerate(("C5", "F5", "A5", "C6", "F6", "A6"))], (air(3.2, lines(3.2, (0, 5200), (.8, 6400), (3.2, 4200)), .5, lines(3.2, (0, 1), (.5, 1), (3.2, 0), bend=1.4)), 2.5, -13),
            (sweet(2.4, ("C7", "A6", "F7", "D7"), 11, (.06, .2), (0, .85)), 2.75, -13))
    return hall(room(y, wet=-16, long=.5), long=2.3, wet=-10)


def gate_opens():
    """The gate of a land stands shut before them, and light grows in its gap; then its two leaves swing away, heavy, on old iron (1.38 to 2.35 s), and the morning comes through."""
    d = 3.0
    swing = lines(d, (0, 0), (1.34, 0), (1.42, 1), (1.85, .78), (2.25, .55), (2.38, 0), (d, 0))
    wind = lines(d, (0, .05), (1.3, .35), (2.1, 1), (d, 0))
    y = mix(d, (creak(d, lines(d, (0, 20), (1.38, 40), (1.8, 23), (2.35, 11), (d, 11)), (150, 330, 700, 1360, 2350), (0, -1, -3, -7, -11), (.022, .015, .010, .007, .004), .42) * swing, 0, 0),
            (whistle(d, lines(d, (0, 610), (1.4, 640), (1.7, 760), (2.35, 560), (d, 560)), .02, 24, .5, swing ** 1.5), 0, -14), (thump(.35, 104, 44, .03, .07, .003, 2.4), 1.38, -5), (hit(.2, touches(3, .01, .02, .0008), matter(300, 3400, 30, -2.5, (.03, .008))), 1.38, -6),
            (_slab(.60, .16), 2.36, -3), (thump(.6, 92, 38, .04, .12, .003, 2.4), 2.36, -2), (air(d, lines(d, (0, 700), (2.1, 3600), (d, 2400)), .6, wind * (.7 + .3 * wander(d, 5))), 0, -8), (sum(voice(note(nm), 2.8, 1.2, .9) for nm in ("F3", "C4", "F4")), 0, -9),
            *[(chime(note(nm), 1.2, .32, -32), 1.62 + .20 * i, -13 + i) for i, nm in enumerate(("F5", "A5", "C6"))])
    return hall(room(y, wet=-15, long=.6), long=1.4, wet=-13)


def standard_falls():
    """Nobody holds it up any more: the cloth shivers, the pole leans and creaks, goes down in the grass (1.07 s), knocks once more, and the cloth comes down over it."""
    d = 2.05
    flap = lines(d, (0, .3), (.3, .8), (.85, .55), (1.05, 1), (1.12, .15), (1.25, .8), (1.75, .15), (d, 0)) * (.35 + .65 * np.abs(wander(d, 11)))
    y = mix(d, (air(d, lines(d, (0, 900), (1.05, 1500), (1.3, 800), (d, 420)), .75, flap * rough(d, 40, .5)), 0, -3), (creak(1.1, lines(1.1, (0, 16), (.75, 30), (1.1, 95)), (300, 690, 1340, 2300), (0, -2, -6, -10), (.016, .011, .007, .004), .45) * lines(1.1, (0, .1), (.5, .5), (1.05, 1), (1.1, 0)), 0, -6),
            (hit(.4, touches(4, .02, .03, .0009), matter(140, 2300, 46, -3, (.065, .010), ((205, 6, .2), (468, 5, .2)))), 1.07, 1), (thump(.45, 118, 44, .03, .09, .002, 2.6), 1.07, 1), (grains(.5, lines(.5, (0, 220), (.5, 5)), 900, 5200, (1.5, 4), 1.9), 1.07, -7),
            (hit(.3, touches(2, .01, .02, .0009), matter(170, 2500, 40, -3, (.050, .009), ((250, 6, .2),))), 1.235, -7))
    return room(y, wet=-14, long=.6)


def fire_wakes():
    """The fire of the camp is lit: a spark, it catches with a soft clap of air, leaps as high as a man, sparks go up into the evening; then it is a fire like any other."""
    d = 2.15
    e = lines(d, (0, 0), (.05, .15), (.11, 1), (.36, .72), (.8, .42), (1.5, .24), (d, 0))
    y = mix(d, (hit(.08, touches(3, .012, .02, .0002), matter(2100, 9500, 18, -1, (.012, .004))), 0, -6), (whump(.6, 92, 46, .05, .13, -5), .067, 0), (air(d, lines(d, (0, 500), (.12, 1500), (.5, 640), (d, 330)), .9, e * rough(d, 42, .5)), 0, 0),
            (air(d, lines(d, (0, 220), (.3, 330), (d, 150)), .5, e ** .8 * (.6 + .4 * wander(d, 9))), 0, -5), (grains(d, lines(d, (0, 0), (.09, 260), (.5, 170), (1.2, 110), (d, 30)), 1300, 8800, (2, 7), 2.3), 0, -4), (air(d, lines(d, (0, 2600), (.6, 6200), (d, 5200)), .4, lines(d, (0, 0), (.2, .6), (.7, 1), (1.6, 0), (d, 0))), 0, -14),
            (sum(voice(note(nm), 1.5, .35, .9) for nm in ("D4", "A4")), .30, -13), (sweet(1.2, ("D6", "A6", "F6", "C7"), 9, (.04, .10), (0, .9)), .5, -14))
    return room(warm(y, 1.4), wet=-15, long=.6)


def lamp_lit():
    """One lamp more along the way: a small flame takes, and its glass answers."""
    y = mix(.62, (snap(.02, 2600, 9500, .0016), 0, -8), (air(.4, lines(.4, (0, 900), (.05, 1700), (.4, 700)), .7, hump(.4, .045, 1.0, 1.7)), .004, -4), (tine(note("A5"), .5, .11, -26, -4), .035, -3), (tine(note("D6"), .5, .10, -30, -4), .05, -9))
    return room(y, wet=-13, long=.5)


def level_up():
    """
    Rings of light run up a hero in his own colour, three of them (50, 217 and 383 ms, half a second each), signs climb with them, and over his head it all comes together in a star (830 ms), and falls in crumbs.
    """
    d = 2.05
    y = np.zeros(n_(d))
    y = mix(d, (drum(98, .5, .11), .0, -8), *[(mix(.75, (whistle(.62, lines(.62, (0, note(a)), (.58, note(b)), (.62, note(b))), .003, 9, .12, lines(.62, (0, 0), (.08, .6), (.55, 1), (.62, 0))), 0, 0), (air(.62, lines(.62, (0, 700), (.58, 3400), (.62, 3200)), .45, lines(.62, (0, 0), (.10, .5), (.55, 1), (.62, 0))), 0, -2), (tine(note(a), .5, .14), 0, 0)), at, lv) for at, a, b, lv in ((.05, "D4", "D5", -5), (.217, "F4", "F5", -4), (.383, "A4", "A5", -3))],
            *[(tine(note(nm), .4, .10, -28), .14 + .085 * i, -9 + .5 * i) for i, nm in enumerate(("D5", "F5", "A5", "C6", "D6", "F6", "A6"))], (chime(note("D6"), 1.1, .32, -20), .833, 0), (chime(note("A5"), 1.1, .32, -26), .833, -3), (chime(note("F5"), 1.1, .30, -26), .833, -5), (_brass(("D4", "F4", "A4"), .85, .025, .62, .75), .833, -4), (string(note("D4"), 1.0, .4), .833, -7), (drum(73.4, .8, .18), .833, -5),
            (snap(.3, 3000, 12000, .06, .002), .833, -13), (sweet(1.0, ("D7", "A6", "F7", "C7"), 22, (.05, .14), (0, .8)), .87, -9))
    return hall(room(y, wet=-15, long=.5), long=.9, wet=-14)


EVOLVES = ("fire", "ice", "storm", "light", "earth", "mend", "steel", "void", "wind", "arcane")


def evolves(kind):
    """
    A spell becomes another over a hero's head: its stuff winds in from all round, the heart of it swells and trembles (to 720 ms), is still for a breath,
    and breaks (833); a ring runs out over the ground, the pieces come down (about 1.5 s), and what the spell is now stands there under a chord.
    """
    d, go = 2.75, .833
    held = .72
    t = tt(held + .02)
    u = np.clip(t / held, 0, 1)
    k = len(t) / SR
    turn = .5 + .5 * np.sin(by(3 + 15 * u ** 1.5, k))
    e = (.08 + .92 * u ** 1.9) * np.where(t < held, 1, np.exp(-np.maximum(t - held, 0) / .006))
    pull = air(k, 300 * 9 ** (u ** 1.3), .55, e * (.55 + .45 * turn))
    lead = {
        "fire": lambda: mix(k, (gather_fire(held)[:len(t)], 0, 0), (air(k, 90 + 70 * u, .5, e), 0, -4)), "ice": lambda: mix(k, (gather_ice(held)[:len(t)], 0, 0), (sweet(k, ("D6", "A6", "D7"), 30, (.04, .1)) * e, 0, -6)),
        "storm": lambda: gather_storm(held)[:len(t)], "light": lambda: gather_light(held)[:len(t)], "earth": lambda: gather_earth(held)[:len(t)], "mend": lambda: gather_mend(held)[:len(t)],
        "steel": lambda: mix(k, (steel(k, e * (.4 + .6 * turn), 1900, 12000, 40, (.14, .04)), 0, 0), (gather_steel(held)[:len(t)], 0, -4)), "void": lambda: gather_void(held)[:len(t)],
        "wind": lambda: mix(k, (air(k, 360 + 1500 * u ** 1.3, .5, e * (.35 + .65 * turn)), 0, 0), (whistle(k, 520 + 900 * u ** 1.3, .04, 30, .4, e * turn), 0, -7), (rustle(k, e * turn, 1500, 8000, 300), 0, -9)), "arcane": lambda: gather_arcane(held)[:len(t)]}[kind]()
    lands = {"fire": land_fire, "ice": ice, "storm": storm, "light": land_light, "earth": earth, "mend": None, "steel": iron, "void": tear, "wind": land_wind, "arcane": land_arcane}[kind]
    crack = mend_great() if kind == "mend" else lands(1)
    chord = {"fire": ("D4", "F4", "A4"), "ice": ("D4", "A4", "D5"), "storm": ("D4", "G4", "A4"), "light": ("D4", "A4", "F5"), "earth": ("D3", "A3", "D4"), "mend": ("F4", "A4", "C5"), "steel": ("D4", "A4", "D5"), "void": ("D3", "F3", "A3"), "wind": ("G4", "C5", "D5"), "arcane": ("D4", "F4", "C5")}[kind]
    bells = {"void": ("D4", "F4", "A4", "D5"), "earth": ("D4", "A4", "D5", "F5"), "mend": ("F5", "A5", "C6", "F6"), "wind": ("G5", "C6", "D6", "G6")}.get(kind, ("D5", "F5", "A5", "D6"))
    rest = d - go
    bright = kind not in ("void", "earth")
    after = {"fire": ground_blaze, "ice": ground_rime, "storm": ground_forks, "light": ground_light, "earth": ground_quake, "mend": None, "steel": None, "void": ground_void, "wind": whirls, "arcane": ground_signs}[kind]
    y = mix(d, (lead, 0, -4), (pull, 0, -9), (sum(np.sin(by(note(nm) * 2 ** (u ** 1.6 - 1), k)) for nm in chord) * e * (.6 + .4 * np.sin(by(6 + 20 * u, k))), 0, -8), (crack, go, 0), (drum(73.4, 1.2, .30), go, -3), (thump(1.1, 124, 34, .05, .22, .002, 2.8), go, -4),
            (sum(voice(note(nm), rest - .1, .06, rest - .7) for nm in chord), go, -5), (_brass(chord, 1.45, .04, 1.1, .8 if bright else .55), go, -6), *[(chime(note(nm), 1.4, .40, -34), go + .05 + .10 * i, -8 + i) for i, nm in enumerate(bells)], (sweet(1.3, ("D7", "A6", "F7") if bright else ("D6", "A5", "F6"), 16, (.05, .16), (0, .85)), go + .06, -12))
    if after:
        y = mix(d, (y, 0, 0), (after(), go + .10, -8))
    return hall(room(press(y, 3), wet=-16, long=.5), long=1.3, wet=-12)


def boss_tooth():
    """A tooth of his bar breaks off: he has changed. A crack of bone and iron, and one low stroke behind it."""
    d = 1.0
    y = mix(d, (snap(.04, 1200, 10000, .004), 0, -3), (hit(.3, touches(5, .02, .02, .0005), matter(420, 5600, 60, -1.9, (.05, .010), ((900, 5, .25),))), 0, 0), (_plate("iron", 1.15, 1), .012, -3), (drum(62, .95, .28, -12), .03, -1), (horn(note("D3"), .8, .03, .6, 1.0) + .8 * horn(note("A2"), .8, .03, .6, .9), .04, -5))
    return room(press(y, 3), wet=-12, long=.8, hi=3400)


# what a great one comes in through (design/render/moments6.py: Wall_Breaks and its kind)
def enters_wall():
    """He breaks a wall: he is heard behind it (two blows), and at 1.43 s it bursts and comes down round him."""
    d = 2.9
    y = mix(d, (_slab(.8, .1), .20, -9), (grains(1.2, lines(1.2, (0, 20), (1.2, 160)), 300, 3600, (1.5, 5), 1.8), .20, -12), (_slab(.7, .14), .80, -5), (thump(.5, 92, 40, .04, .1, .003, 2.6), .80, -4), (thump(1.3, 142, 25, .06, .30, .0015, 3.4), 1.433, 2), (hit(.9, touches(16, .12, .10, .0012), matter(130, 3200, 120, -2.7, (.07, .010))), 1.433, 0), (snap(.06, 800, 8000, .006), 1.433, -4), (unit(band(white(1.0), 120, 2600)) * ebb(1.0, .03, .16, .4, .002) * rough(1.0, 36, .75), 1.433, 0),
            *[(_slab(g, .16), at, lv) for at, g, lv in ((1.62, .9, -4), (1.76, 1.1, -5), (1.95, .8, -6), (2.2, 1.2, -10))], (grains(1.4, lines(1.4, (0, 260), (.5, 170), (1.4, 5)), 260, 4000, (1.5, 6), 1.8), 1.44, -3))
    return hall(press(y, 3), long=1.4, wet=-13, hi=3400)


def enters_plates():
    """Plate after plate of iron flies to it and is bolted on (970 ms, 1.12, 1.27, 1.42), and at 1.53 s the fire behind them is lit."""
    d = 2.7
    y = mix(d, (air(1.5, lines(1.5, (0, 180), (1.45, 620), (1.5, 500)), .8, lines(1.5, (0, 0), (1.4, 1), (1.5, 0), bend=1.4)), 0, -7), *[(mix(.6, (_plate("iron", g, 1), 0, 0), (strike(.3, [2300 * g, 3650 * g, 5200 * g], [0, -2, -6], [.07, .05, .03], .0001), .01, -7), (air(.12, lines(.12, (0, 900), (.12, 2400)), .5, hump(.12, .10)), 0, -12)), at, lv) for at, g, lv in ((.966, 1.2, -6), (1.116, 1.05, -5), (1.266, .92, -4), (1.416, .8, -3))],
            (iron(1), 1.533, 0), (thump(1.0, 138, 30, .05, .20, .0015, 3.2), 1.533, 1), (land_fire(1), 1.55, -2), (air(1.1, lines(1.1, (0, 420), (.3, 900), (1.1, 300)), .8, lines(1.1, (0, 0), (.12, 1), (1.1, 0), bend=1.3) * (.7 + .3 * wander(1.1, 14))), 1.55, -5))
    return hall(press(y, 3), long=1.3, wet=-13, hi=3600)


def enters_feast():
    """The Feastmaster's table: it groans under him as he comes (350 ms, 1.35 s), and at 2.1 s he goes through it, dishes and all."""
    d = 3.4

    def clatter(k, many):
        z = np.zeros(n_(k))
        for _ in range(many):
            f = rnd(.75, 1.35)
            put(z, strike(.24, [1480 * f, 2510 * f, 3900 * f, 5800 * f], [0, -2, -5, -9], [.07, .05, .032, .018], .0002, .02), rnd(0, k - .25), rnd(.2, 1))
        return z
    y = mix(d, (thump(.5, 110, 40, .04, .1, .003, 2.6), .35, -6), (clatter(.4, 4), .37, -14), (thump(.5, 118, 38, .04, .11, .003, 2.8), 1.35, -3), (clatter(.5, 6), 1.37, -11), (creak(.7, lines(.7, (0, 40), (.7, 96)), (240, 530, 1010, 1900), (0, -2, -5, -9), (.02, .014, .009, .005), .4) * lines(.7, (0, .2), (.68, 1), (.7, 0)), 1.40, -7), (door(1), 2.10, 1), (thump(1.2, 140, 27, .06, .26, .0015, 3.4), 2.10, 2), (hit(.7, touches(14, .10, .09, .001), matter(170, 3600, 100, -2.6, (.06, .010))), 2.10, 0),
            (clatter(1.0, 16), 2.14, -4), (grains(1.1, lines(1.1, (0, 260), (1.1, 6)), 400, 4600, (1.6, 6), 1.8), 2.11, -4), *[(_slab(g, .1), at, -8) for at, g in ((2.34, 1.2), (2.52, 1.4))])
    return hall(press(y, 3), long=1.2, wet=-13, hi=3800)


def enters_air():
    """The air tears before him, three times (0, 83 and 167 ms), he comes through (from 760 ms), and it shuts behind him (2.4 s)."""
    d = 3.2
    pull = lines(d, (0, .5), (.3, 1), (1.6, .7), (2.40, 1), (2.44, 0), (d, 0))
    y = mix(d, (tear(0), 0, -4), (tear(1), .083, -3), (tear(1), .166, 0), (thump(1.2, 128, 27, .06, .26, .002, 3.2), .166, 0), (air(d, 420 + 260 * wander(d, 3), .8, pull * (.75 + .25 * wander(d, 11))), 0, -4), ((np.sin(by(55, d)) + .6 * np.sin(by(166, d)) + .4 * np.sin(by(279, d))) * pull, 0, -4), (thump(.6, 104, 36, .04, .12, .003, 2.8), 1.14, -4), (thump(.6, 112, 34, .04, .12, .003, 2.8), 1.52, -2), (whump(.5, 112, 30, .03, .10), 2.41, 0), (arcs(d, lines(d, (0, 26), (2.4, 8), (d, 0)), 1500, 8500), 0, -11))
    return hall(press(y, 3), long=1.6, wet=-11, hi=3200)


def enters_stone():
    """A giant wakes: stone grinds on stone, moss tears, it sits up, stands (three heavy movements), and at the end it opens its hand of rock."""
    d = 3.6
    e = lines(d, (0, .1), (.5, .7), (.7, .3), (1.3, .9), (1.6, .35), (2.3, 1), (2.7, .15), (d, 0))
    y = mix(d, (air(d, 58, .5, e, grain=2048), 0, -2), (unit(band(white(d), 90, 1100)) * e * rough(d, 13, .88), 0, 0), (creak(d, 11 + 14 * e, (170, 390, 820, 1500), (0, -2, -5, -9), (.03, .02, .012, .007), .5) * e, 0, -4), (grains(d, 40 + 190 * e, 240, 3400, (1.5, 6), 1.8), 0, -5), *[(_slab(g, .24), at, lv) for at, g, lv in ((.52, .85, -5), (1.32, .72, -3), (2.34, .58, 1))], (thump(1.1, 104, 25, .06, .26, .002, 3.2), 2.34, 0), (rustle(1.2, lines(1.2, (0, .4), (.6, 1), (1.2, 0)), 1200, 6500, 420), .3, -12))
    return hall(press(warm(y, 1.6), 2), long=1.8, wet=-11, hi=2800)


def enters_sky():
    """The sky opens over them: a seam of dark runs across it, it is held wide, and what looks out of it is there (1.9 s)."""
    d = 3.7
    u = np.clip(tt(d) / 1.9, 0, 1)
    e = (.08 + .92 * u ** 1.6) * np.where(tt(d) < 1.92, 1, np.exp(-np.maximum(tt(d) - 1.92, 0) / .35))
    y = mix(d, (sum(np.sin(by(h * (1 + .01 * np.sin(by(.7 + 3 * u, d)) * (-1) ** i), d)) * g for i, (h, g) in enumerate(((55, 1), (58.3, .8), (110, .7), (116.5, .5), (164.8, .5), (220, .35), (233, .3), (440, .14), (466, .12)))) * e, 0, 0), (sum(voice(note(nm), 2.4, 1.6, .7, (420, 880, 2300), -22, .007) for nm in ("D3", "A3", "D4")), 0, 1), (air(d, 3400 * (.16 ** u), .8, e), 0, 1), (tear(1), 0, -8), (tear(1), 1.90, 0), (thump(1.6, 126, 22, .08, .40, .002, 3.4), 1.90, 2), (whistle(d, note("D6") * (1 - .03 * u), .004, 7, .2, e ** 2), 0, -11), (arcs(d, lines(d, (0, 3), (1.9, 26), (d, 0)), 1500, 8500) * e, 0, -11))
    return hall(press(y, 3), long=2.2, wet=-9, hi=3000)


def enters_roots():
    """Roots break out in a ring (367 and 667 ms), at 920 ms they open, and she stands in them."""
    d = 2.8
    y = mix(d, (creak(1.6, lines(1.6, (0, 30), (.9, 120), (1.6, 26)), (250, 560, 1080, 2000), (0, -2, -5, -10), (.018, .012, .008, .005), .5) * lines(1.6, (0, .2), (.9, 1), (1.6, 0)), 0, -1), (rustle(2.0, lines(2.0, (0, .2), (.9, 1), (2.0, 0)), 1300, 8500, 560), 0, -5), (row_earth(), .367, -5), (row_earth(), .667, -3), (thump(.9, 134, 32, .05, .18, .002, 3.0), .92, 1), (unit(band(white(.8), 160, 2600)) * ebb(.8, .03, .12, .4, .002) * rough(.8, 42, .8), .92, 0), (lash(1), .93, -5), (lash(0), 1.02, -8),
            *[(_soft(note(nm), 1.2, .30, .03), 1.0 + .12 * i, -7 - i) for i, nm in enumerate(("D4", "F4", "A4"))])
    return hall(press(y, 3), long=1.3, wet=-13, hi=4200)


# ================================================================================================ the map, the ways, what is found
def map_opens():
    """The sheet is lifted into sight, a little too high, and lies still (270 ms); the day's clouds are blown off it one after another."""
    d = 1.30
    e = lines(d, (0, .3), (.05, .9), (.22, 1), (.30, .25), (d, 0))
    y = mix(d, (air(d, lines(d, (0, 900), (.24, 3600), (d, 2600)), .6, e * (.6 + .4 * wander(d, 42))), 0, 0), (grains(d, 520 * e, 1300, 7800, (1.1, 3.4), 2.0), 0, -1), (snap(.05, 700, 4800, .006), .262, -3), (strike(.12, [210, 372, 640], [0, -3, -7], [.022, .014, .009], .001, .04), .265, -6), (air(.8, lines(.8, (0, 700), (.35, 1300), (.8, 520)), .7, lines(.8, (0, 0), (.25, 1), (.8, 0), bend=1.3) * (.75 + .25 * wander(.8, 9))), .30, -7))
    return room(y, wet=-17)


def map_stone():
    """A stone of the road is lit: one small touch, on D. The road is a row of them, each a step higher."""
    y = mix(.30, (tine(note("D5"), .28, .06, -16), 0, 0), (glass(note("D6"), .2, .035, -24), 0, -9), (hit(.05, touches(2, .003, .004, .0003), matter(900, 5200, 16, -2, (.014, .005))), 0, -8))
    return room(y, wet=-16)


def map_folds():
    """It is folded and put away: two folds and a pat."""
    d = .42
    e = lines(d, (0, .8), (.07, .3), (.13, 1), (.20, .2), (d, 0))
    y = mix(d, (air(d, lines(d, (0, 3200), (d, 1200)), .6, e * (.6 + .4 * wander(d, 42))), 0, 0), (grains(d, 480 * e, 1300, 7200, (1.1, 3.2), 2.0), 0, -1), (snap(.05, 700, 4200, .006), .205, -4), (strike(.1, [190, 330, 560], [0, -3, -7], [.020, .013, .008], .001, .04), .205, -6))
    return room(y, wet=-19)


def way_lifts():
    """A way's sheet lifts a little, and is lit."""
    d = .34
    y = mix(d, (air(.15, lines(.15, (0, 1500), (.15, 3600)), .5, hump(.15, .10) * (.7 + .3 * wander(.15, 50))), 0, -2), (grains(.14, 420, 1700, 7600, (1.1, 3), 1.9), 0, -4), (tine(note("D5"), .28, .07, -24), .07, -4), (tine(note("A5"), .24, .06, -30), .10, -5))
    return room(y, wet=-20)


def found_hops():
    """What is found hops up out of its scrap of paper, and lies still (230 ms)."""
    d = .60
    y = mix(d, (whistle(.13, lines(.13, (0, note("D4")), (.13, note("D5"))), .006, 20, .2, hump(.13, .06)), 0, -5), (grains(.08, 420, 1500, 7000, (1.1, 3), 1.9), 0, -7), (_knock(1.2, 5), .225, -9), (tine(note("A5"), .4, .11, -24), .10, -1), (tine(note("D6"), .44, .14, -26), .165, 0), (glass(note("A6"), .3, .07, -40), .17, -12))
    return room(y, wet=-16)


# ================================================================================================ the lava wolf
def wolf_climbs():
    """He climbs out of a pool of lava: it boils, he heaves himself up, shakes the fire off, and growls."""
    d = 1.34
    t = tt(d)
    f = lines(d, (0, 58), (.5, 74), (.8, 96), (d, 62)) * (1 + .05 * wander(d, 13))
    saw = 2 * (np.cumsum(f) / SR % 1) - 1
    growl = (.55 * band(saw, 240, 620) + .55 * band(saw, 820, 1500) + .35 * low(saw, 190)) * (.5 + .5 * np.abs(wander(d, 26))) * lines(d, (0, 0), (.45, .2), (.75, 1), (1.0, .7), (d, 0))
    y = mix(d, (bubbles(d, lines(d, (0, 50), (.5, 34), (d, 4)), 90, 620, .16), 0, -1), (air(d, lines(d, (0, 420), (.5, 900), (d, 420)), .85, lines(d, (0, .3), (.4, 1), (d, 0)) * (.65 + .35 * wander(d, 16))), 0, -1), (growl, 0, 0), (hit(.3, touches(5, .04, .04, .0014), matter(180, 2600, 50, -2.8, (.04, .009))), .42, -4), (thump(.4, 126, 44, .03, .08, .003, 2.6), .42, -3), (grains(d, lines(d, (0, 40), (.5, 210), (.75, 260), (d, 16)), 1300, 8800, (2, 7), 2.2), 0, -4),
            (air(.4, lines(.4, (0, 900), (.4, 500)), .7, np.maximum(0, np.sin(by(17, .4))) * hump(.4, .15)), .62, -4))
    return room(warm(y, 1.6), wet=-14, long=.5)


def wolf_bites():
    """He runs, and bites at 383 ms: three bounds that come nearer, a snarl, and the jaws."""
    d = 1.0
    y = np.zeros(n_(d))
    for at, lv in ((.02, -11), (.14, -8), (.25, -5)):
        put(y, peak(mix(.2, (thump(.18, 138, 58, .014, .035, .002, 2.4), 0, 0), (grains(.16, lines(.16, (0, 260), (.16, 8)), 500, 4200, (1.5, 5), 1.8), 0, -3))), at, db(lv))
    k = .42
    f = lines(k, (0, 82), (.30, 128), (k, 96)) * (1 + .05 * wander(k, 18))
    saw = 2 * (np.cumsum(f) / SR % 1) - 1
    snarl = (.6 * band(saw, 420, 900) + .6 * band(saw, 1200, 2400) + .3 * low(saw, 200)) * (.5 + .5 * np.abs(wander(k, 34))) * lines(k, (0, .1), (.30, 1), (k, 0))
    y = mix(d, (y, 0, -2), (snarl, .04, -1), (bite(1), .383, 0), (land_fire(0), .383, -2), (thump(.4, 150, 46, .03, .08, .0015, 2.8), .383, -2))
    return room(press(warm(y, 1.4), 3), wet=-14, long=.4)


def wolf_sinks():
    """He lies down, and the lava takes him back."""
    d = 1.0
    y = mix(d, (air(d, lines(d, (0, 520), (d, 190)), .8, lines(d, (0, .4), (.15, 1), (d, 0)) * (.7 + .3 * wander(d, 13))), 0, 0), (bubbles(d, lines(d, (0, 8), (.3, 46), (d, 4)), 100, 620, .16), 0, -1), (grains(d, lines(d, (0, 160), (d, 8)), 1300, 8000, (2, 7), 2.3), 0, -6), (thump(.3, 104, 48, .03, .06, .004, 2.4), .06, -4), (voice(note("D3"), .7, .10, .5, (300, 640, 1900)), .05, -10))
    return room(warm(y, 1.4), wet=-14, long=.5)
