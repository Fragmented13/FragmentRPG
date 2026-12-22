"""The workshop behind tools/sfx_rpg.py: noise, struck things, grains, strings, a room, and the ruler that measures them.

Numpy alone. Every sound starts from seed(name), and the numbers come from numpy's RandomState, whose stream numpy
promises never to change, so the same name gives the same sound on every build. There are no samples in here.

Three ways of making a sound, because three kinds of thing make them:

  air      noise through a band that moves: a blade, a gust, a flame. A thing in the air whistles at a height that goes
           with its speed and is heard with about the third power of it, so one speed curve gives both (swing()).
  strike   a thing that is hit rings at its own few heights, each dying at its own pace, the high ones first. Wood dies
           in a few hundredths of a second, metal and glass in tenths. How hard the thing that hits is says how much of
           the top is woken (contact).
  grains   many small breaks at chance moments: fire, frost, grit, bones, coins.

Loudness here is the broadcast measure (ITU-R BS.1770, momentary): the loudest 0.4 s after a filter that hears as an ear
does, in LUFS. It is the number ffmpeg's ebur128 prints; measure() was held against it (sfx_rpg.py check).
"""
import math
import zlib

import numpy as np

SR = 48000
_R = np.random.RandomState(1)


def seed(name):
    """Every sound has its own stream of chance, by its name."""
    global _R
    _R = np.random.RandomState(zlib.crc32(name.encode("utf-8")) & 0x7FFFFFFF)


def rnd(lo=0.0, hi=1.0):
    return float(_R.uniform(lo, hi))


def n_(dur):
    return max(1, int(round(dur * SR)))


def tt(dur):
    return np.arange(n_(dur)) / SR


def white(dur):
    return _R.standard_normal(n_(dur))


def db(x):
    return 10.0 ** (x / 20.0)


# ------------------------------------------------------------------------------------------------ filters
# A filter is a list of biquads. It is laid on through its frequency response with room after the sound for its tail, which
# gives the same as running it sample by sample, and runs at numpy's speed.

def _bq(kind, f, q=0.7071, gain=0.0):
    f = min(max(f, 5.0), SR * 0.49)
    w = 2 * math.pi * f / SR
    c, s = math.cos(w), math.sin(w)
    al = s / (2 * q)
    a = 10 ** (gain / 40)
    if kind == "low":
        b, d = [(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al]
    elif kind == "high":
        b, d = [(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]
    elif kind == "band":
        b, d = [al, 0, -al], [1 + al, -2 * c, 1 - al]
    elif kind == "peak":
        b, d = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
    elif kind == "lowshelf":
        r = 2 * math.sqrt(a) * al
        b = [a * ((a + 1) - (a - 1) * c + r), 2 * a * ((a - 1) - (a + 1) * c), a * ((a + 1) - (a - 1) * c - r)]
        d = [(a + 1) + (a - 1) * c + r, -2 * ((a - 1) + (a + 1) * c), (a + 1) + (a - 1) * c - r]
    elif kind == "highshelf":
        r = 2 * math.sqrt(a) * al
        b = [a * ((a + 1) + (a - 1) * c + r), -2 * a * ((a - 1) + (a + 1) * c), a * ((a + 1) + (a - 1) * c - r)]
        d = [(a + 1) - (a - 1) * c + r, 2 * ((a - 1) - (a + 1) * c), (a + 1) - (a - 1) * c - r]
    else:
        raise ValueError(kind)
    return np.array(b) / d[0], np.array(d) / d[0]


def _lay(x, sections, tail=0.25):
    m = len(x) + n_(tail)
    size = 1 << (m - 1).bit_length()
    z = np.exp(-2j * np.pi * np.arange(size // 2 + 1) / size)
    h = np.ones(size // 2 + 1, complex)
    for b, a in sections:
        h *= (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return np.fft.irfft(np.fft.rfft(x, size) * h, size)[:len(x)]


_STEEP = {1: [0.7071], 2: [0.5412, 1.3066], 3: [0.5176, 0.7071, 1.9319]}      # Butterworth, 12 dB an octave a step


def low(x, f, steep=1):
    return _lay(x, [_bq("low", f, q) for q in _STEEP[steep]])


def high(x, f, steep=1):
    return _lay(x, [_bq("high", f, q) for q in _STEEP[steep]])


def band(x, lo, hi, steep=1):
    return _lay(x, [_bq("high", lo, q) for q in _STEEP[steep]] + [_bq("low", hi, q) for q in _STEEP[steep]])


def bell_eq(x, f, gain, q=1.0):
    return _lay(x, [_bq("peak", f, q, gain)])


def shelf(x, lo=None, hi=None):
    """lo and hi: (Hz, dB)."""
    s = []
    if lo:
        s.append(_bq("lowshelf", lo[0], 0.7071, lo[1]))
    if hi:
        s.append(_bq("highshelf", hi[0], 0.7071, hi[1]))
    return _lay(x, s)


# ------------------------------------------------------------------------------------------------ shapes in time
def lines(dur, *pts, bend=1.0):
    """A line through (second, value) points."""
    xs, ys = zip(*pts)
    e = np.interp(tt(dur), xs, ys)
    return np.sign(e) * np.abs(e) ** bend if bend != 1.0 else e


def fall(dur, tau, rise=0.001, at=0.0):
    """Up in rise seconds, then away: down to a third every tau seconds."""
    t = tt(dur) - at
    e = np.where(t < 0, 0.0, np.exp(-np.maximum(t, 0) / tau))
    return e * np.clip(t / max(rise, 1e-5), 0, 1)


def ebb(dur, first, then, share=0.25, rise=0.0008):
    """Falls fast, then slowly: most of a blow is over at once and a part of it (share) takes its time."""
    return (1 - share) * fall(dur, first, rise) + share * fall(dur, then, rise)


def rough(dur, hz=95.0, deep=0.6):
    """Things that break or scrape do it in many small catches: a line that shakes between 1 - deep and about 1."""
    return 1 - deep + deep * np.minimum(1.4, np.abs(wander(dur, hz)) * 1.7)


def hump(dur, top, up=1.6, down=1.4):
    """0, up to 1 at top (seconds), 0 at the end: the speed of a thing that is swung."""
    t = tt(dur)
    a = np.clip(t / top, 0, 1)
    b = np.clip((dur - t) / max(dur - top, 1e-4), 0, 1)
    a = np.sin(a * np.pi / 2) ** (2 * up)
    b = np.sin(b * np.pi / 2) ** (2 * down)
    return np.where(t < top, a, b)


def wander(dur, hz):
    """A slow line of chance between about -1 and 1."""
    k = max(4, int(dur * hz * 2) + 4)
    pts = _R.standard_normal(k)
    x = np.linspace(0, k - 1.001, n_(dur))
    i = x.astype(int)
    u = x - i
    u = u * u * (3 - 2 * u)
    y = pts[i] * (1 - u) + pts[np.minimum(i + 1, k - 1)] * u
    return y / 1.6


def put(buf, x, at=0.0, gain=1.0):
    """Lays x into buf at a second. It is let go over its last hundredths, so a ring that is cut leaves no click."""
    i = n_(at) if at > 0 else 0
    if i >= len(buf):
        return buf
    j = min(len(buf), i + len(x))
    y = x[:j - i] * gain
    k = min(len(y) // 3, n_(0.03))
    if k > 1:
        y[-k:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))
    buf[i:j] += y
    return buf


def mix(dur, *parts):
    """
    Parts are (sound, second, dB): each is first brought to the same loudness (its loudest 0.4 s as an ear weighs it), so
    the dB say how loud a part is beside the others, whether it is a knock, a hiss or a tone. 0 is the main thing.
    """
    out = np.zeros(n_(dur))
    for x, at, g in parts:
        put(out, x, at, db(g - loud(x)))
    return out


def unit(x):
    """To an rms of 1 over where it is heard (within 30 dB of its top)."""
    p = np.max(np.abs(x)) + 1e-12
    on = np.abs(x) > p * 0.0316
    return x / (np.sqrt(np.mean(x[on] ** 2)) + 1e-12) if on.any() else x


def peak(x, to=1.0):
    return x * (to / (np.max(np.abs(x)) + 1e-12))


# ------------------------------------------------------------------------------------------------ air
def _curve(v, dur):
    return np.full(n_(dur), float(v)) if np.isscalar(v) else np.asarray(v, float)


def air(dur, centre, width, amp=1.0, grain=None):
    """
    Noise in a band that moves: centre in Hz and width in octaves (to one side, where it is down by two fifths), each one
    number or a line. The band is drawn anew every few milliseconds, so it can go anywhere without a filter's ringing.
    """
    c, w = _curve(centre, dur), _curve(width, dur)
    lowest = float(np.min(c))
    win = 512 if lowest > 700 else 1024 if lowest > 250 else 2048
    if grain:
        win = grain
    hop = win // 4
    n = n_(dur)
    m = (n + win) // hop + 2
    at = np.clip(np.arange(m) * hop - win // 2, 0, n - 1)
    f = np.fft.rfftfreq(win, 1 / SR)
    f[0] = 1.0
    g = np.exp(-0.5 * ((np.log2(f)[None, :] - np.log2(np.maximum(c[at], 20))[:, None]) / np.maximum(w[at], 0.02)[:, None]) ** 2)
    g[:, 0] = 0
    g /= np.sqrt(np.sum(g * g, 1, keepdims=True)) + 1e-12
    z = (_R.standard_normal(g.shape) + 1j * _R.standard_normal(g.shape)) * g
    fr = np.fft.irfft(z, win, axis=1) * win / 2
    h = np.hanning(win + 1)[:win]
    out = np.zeros(m * hop + win)
    for i in range(m):
        out[i * hop:i * hop + win] += fr[i] * h
    out = out[win // 2:win // 2 + n] / math.sqrt(1.5)
    return out * _curve(amp, dur)


def whistle(dur, f, waver=0.03, rate=70.0, breath=0.35, amp=1.0):
    """A tone air makes round an edge: its height and its strength shake a little all the time."""
    fc = _curve(f, dur) * (1 + waver * wander(dur, rate))
    y = np.sin(2 * np.pi * np.cumsum(fc) / SR + rnd(0, 6.28))
    return y * (1 - breath + breath * wander(dur, rate * 0.8)) * _curve(amp, dur)


def swing(dur, top, high_, body=0.8, hiss=-11.0, tone=None, up=1.6, down=1.3, spread=0.75, slow=0.32):
    """
    A thing swung past: one speed curve gives the height of the whistle and how loud it is. high_: the band's centre at full
    speed; hiss: the thin air above it, dB; tone: a whistle of its own at a share of high_ (a haft's voom), (share, dB).
    """
    v = hump(dur, top, up, down)
    c = high_ * (slow + (1 - slow) * v)
    y = body * air(dur, c, spread, v ** 2.2)
    y += db(hiss) * air(dur, np.minimum(c * 3.4, 12500), 0.7, v ** 3.0)
    if tone:
        y += db(tone[1]) * 1.414 * whistle(dur, c * tone[0], 0.05, 60, amp=v ** 2.4)
    return y


# ------------------------------------------------------------------------------------------------ struck things
def strike(dur, heights, levels, taus, contact=0.0005, waver=0.0, bend=0.0):
    """
    A struck thing: each height in Hz with its level (dB) and how long it takes to fall to a third (s). contact: how long
    the two touch (s); a soft thing touches longer and wakes less of the top. waver: chance in the heights (share).
    bend: how much sharper (share) it starts, falling back within a few hundredths of a second (a hard blow does it).
    """
    t = tt(dur)
    y = np.zeros(len(t))
    glide = 1 + bend * np.exp(-t / 0.018) if bend else None
    ph = np.cumsum(glide) / SR if bend else t
    for f, lv, tau in zip(heights, levels, taus):
        f = f * (1 + waver * rnd(-1, 1))
        if f >= SR * 0.46:
            continue
        x = f * contact
        woken = 1.0 if x < 0.02 else abs(math.cos(math.pi * x) / (1 - 4 * x * x)) if abs(x - 0.5) > 0.02 else 0.785
        woken = max(woken, 0.5 / (1 + (2.2 * x) ** 2))
        y += db(lv) * woken * np.exp(-t / tau) * np.sin(2 * np.pi * f * ph)
    return y


def snap(dur, lo, hi, tau, rise=0.0004, steep=1):
    """A burst of noise in a band: what the first few milliseconds of any contact are."""
    return unit(band(white(dur), lo, hi, steep)) * fall(dur, tau, rise)


def thump(dur, start, end, drop, tau, rise=0.002, push=1.0):
    """A low blow: a tone that falls from start to end Hz (to a third of the way every drop s). push over 1 adds the
    overtones that let a small loudspeaker say it."""
    t = tt(dur)
    f = end + (start - end) * np.exp(-t / drop)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau) * np.clip(t / rise, 0, 1)
    return np.tanh(push * y) / math.tanh(push) if push > 1.0 else y


def grains(dur, rate, lo, hi, ring=(3.0, 9.0), level=2.2, most=900):
    """
    Small breaks at chance moments: rate a second (a number or a line), each a tiny ring somewhere between lo and hi Hz that
    lasts ring waves or so. level: how uneven they are (higher: few loud ones among many soft). Where the rate is low they
    are softer too, so a tail thins out and does not end in lone clicks.
    """
    r = _curve(rate, dur)
    cum = np.cumsum(r) / SR
    total, most_r = cum[-1], float(np.max(r)) + 1e-9
    y = np.zeros(n_(dur) + n_(0.12))
    at, count = 0.0, 0
    while count < most:
        at += -math.log(max(1e-9, _R.uniform()))
        if at >= total:
            break
        i = int(np.searchsorted(cum, at))
        f = lo * (hi / lo) ** _R.uniform()
        tau = _R.uniform(*ring) / (math.pi * f)
        k = min(n_(0.12), int(tau * 9 * SR) + 8)
        q = np.arange(k) / SR / tau
        g = (0.12 + 0.88 * _R.uniform() ** level) * (r[min(i, len(r) - 1)] / most_r) ** 0.6
        y[i:i + k] += g * q ** 0.35 * np.exp(-q) * np.sin(2 * np.pi * f * tau * q) * (1 if _R.uniform() < 0.5 else -1)
        count += 1
    return y[:n_(dur)]


# ------------------------------------------------------------------------------------------------ what a thing is made of
def matter(lo, hi, count, tilt=-3.0, long=(0.05, 0.008), heights=()):
    """
    What a stuff answers with when it is hit: not two or three clean tones (that is a toy) but a crowd of them between lo and
    hi Hz. tilt: how much each octave up is weaker, dB; long: how long the lowest and the highest ring (s); heights: where
    this thing in particular speaks, (Hz, dB, octaves wide). For hit().
    """
    f = lo * (hi / lo) ** _R.uniform(size=count)
    up = np.log(f / lo) / math.log(hi / lo)
    lv = tilt * np.log2(f / lo)
    for h, g, w in heights:
        lv = lv + g * np.exp(-0.5 * (np.log2(f / h) / w) ** 2)
    tau = long[0] * (long[1] / long[0]) ** up * _R.uniform(0.55, 1.5, count)
    a = 10 ** (lv / 20) * (0.35 + np.abs(_R.standard_normal(count)))
    return f, a, tau, _R.uniform(0, 2 * np.pi, count)


def touches(count, spread, fade, each=0.0007):
    """
    How it is hit: once hard, then count - 1 more small touches within about spread seconds, fainter by a third every fade. each:
    how long a touch lasts; a soft thing is touched longer, which wakes less of the top. For hit().
    """
    at = np.r_[0.0, np.sort(_R.exponential(spread * 0.5, max(0, count - 1)))]
    lv = np.exp(-at / fade) * np.r_[1.0, _R.uniform(0.3, 0.95, max(0, count - 1))]
    return at, lv, each


def hit(dur, how, what):
    """A thing (matter) hit in a way (touches)."""
    at, lv, each = how
    f, a, tau, ph = what
    n = n_(dur)
    t = tt(dur)
    ring = np.zeros(n)
    for i in range(0, len(f), 16):
        ring += np.sum(a[i:i + 16, None] * np.exp(-t[None, :] / tau[i:i + 16, None]) * np.sin(2 * np.pi * f[i:i + 16, None] * t[None, :] + ph[i:i + 16, None]), 0)
    push = np.zeros(n)
    k = max(3, n_(each))
    pulse = np.sin(np.pi * (np.arange(k) + 0.5) / k) ** 2
    for s, g in zip(at, lv):
        i = n_(s) if s > 0 else 0
        j = min(n, i + k)
        if i < n:
            push[i:j] += g * pulse[:j - i]
    size = 1 << (2 * n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(ring, size) * np.fft.rfft(push, size), size)[:n]


# ------------------------------------------------------------------------------------------------ things with a note
NOTES = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def note(name):
    """'D5' in Hz (A4 is 440). Every note of ours is one of D F G A C: they stand in the keys of the game's music we use."""
    return 440.0 * 2 ** ((NOTES[name[0]] + 12 * (int(name[-1]) - 4)) / 12)


def tine(f, dur=0.9, tau=0.42, knock=-15.0, bright=0.0):
    """A thumb piano's tongue: nearly pure, a quick bright edge, wood behind it."""
    y = strike(dur, [f, f * 2.005, f * 5.4, f * 9.1], [0, -22 + bright, -17 + bright, -27 + bright], [tau, tau * 0.45, 0.045, 0.018],
               contact=0.0002)
    return y + db(knock) * snap(dur, 500, 2600, 0.006)


def glass(f, dur=1.2, tau=0.5, edge=-14.0):
    """A glass touched: pairs that beat, the top soon gone."""
    y = np.zeros(n_(dur))
    for r, lv, d in ((1, 0, 1.0), (2.32, -9, 0.62), (4.25, -17, 0.35), (6.63, -24, 0.2)):
        off = rnd(1.5, 3.5) / 1000
        y += strike(dur, [f * r * (1 - off / 2), f * r * (1 + off / 2)], [lv - 5, lv - 7], [tau * d, tau * d * 0.85], contact=0.0002)
    return y + db(edge) * snap(dur, 4000, 12000, 0.004)


def chime(f, dur=2.0, tau=1.0, knock=-18.0):
    """A small cast bell: hum, note, the third above it, the octave."""
    y = strike(dur, [f * 0.5, f, f * 1.19, f * 1.5, f * 2.0, f * 2.74, f * 3.0, f * 4.07, f * 5.4],
               [-13, 0, -12, -14, -6, -14, -15, -20, -25],
               [tau * 1.3, tau, tau * 0.6, tau * 0.5, tau * 0.55, tau * 0.3, tau * 0.28, tau * 0.18, tau * 0.1], contact=0.0004, waver=0.0006)
    return y + db(knock) * snap(dur, 1500, 6000, 0.005)


def string(f, dur=1.2, tau=0.6, where=0.22, bright=1.0, most=26):
    """A plucked string: the overtones by where it is plucked, the high ones gone first."""
    k = np.arange(1, most + 1)
    h = f * k * np.sqrt(1 + 0.00012 * k * k)
    lv = 20 * np.log10(np.abs(np.sin(np.pi * k * where)) / k ** (1.15 / max(bright, 0.2)) + 1e-5)
    return strike(dur, h, lv, tau / (1 + 0.32 * (k - 1)), contact=0.0003)


def voice(f, dur, rise=0.12, off=0.3, vowel=(600, 1050, 2500), breath=-24.0, waver=0.004, thick=3):
    """Voices on one note, soft: a few sources a hair apart through a mouth's three heights."""
    t = tt(dur)
    y = np.zeros(len(t))
    for i in range(thick):
        det = 1 + (i - (thick - 1) / 2) * 0.0045 + rnd(-0.0008, 0.0008)
        fc = f * det * (1 + waver * np.sin(2 * np.pi * rnd(4.6, 5.6) * t + rnd(0, 6.28)) * np.clip((t - 0.1) / 0.3, 0, 1) + 0.0015 * wander(dur, 9))
        ph = 2 * np.pi * np.cumsum(fc) / SR + rnd(0, 6.28)
        top = int(min(40, 5500 // f))
        for h in range(1, top + 1):
            hz = f * h
            g = sum(a * math.exp(-0.5 * ((hz - v) / (90 + 0.09 * v)) ** 2) for v, a in zip(vowel, (1.0, 0.5, 0.18))) + 0.05
            y += g / h ** 0.7 * np.sin(h * ph)
    e = np.clip(t / rise, 0, 1) ** 1.5 * np.clip((dur - t) / off, 0, 1) ** 1.6
    y = unit(y) + db(breath) * unit(band(white(dur), 1500, 6500))
    return y * e * 0.5


def horn(f, dur, rise=0.05, off=0.18, bright=1.0, waver=0.003):
    """Brass: the louder it is blown, the more of its top is there."""
    t = tt(dur)
    e = np.clip(t / rise, 0, 1) ** 0.8 * np.clip((dur - t) / off, 0, 1) ** 1.3
    e = e * (0.82 + 0.18 * np.exp(-np.maximum(t - rise, 0) / 0.12))
    fc = f * (1 - 0.02 * np.exp(-t / 0.02) + waver * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.25) / 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(fc) / SR
    y = np.zeros(len(t))
    for h in range(1, int(min(28, 7500 // f)) + 1):
        y += np.sin(h * ph + 0.1 * h) / h ** 0.55 * e ** (1 + 0.16 * (h - 1) / bright)
    return y * 0.28


def drum(f, dur=1.0, tau=0.28, skin=-9.0, drop=0.22):
    """A big skin drum: its note bends down as it is struck."""
    y = strike(dur, [f, f * 1.59, f * 2.14, f * 2.65, f * 2.92, f * 3.6], [0, -6, -10, -14, -17, -20],
               [tau, tau * 0.55, tau * 0.4, tau * 0.3, tau * 0.25, tau * 0.18], contact=0.002, bend=drop)
    return y + db(skin) * snap(dur, 250, 2600, 0.012, 0.001)


# ------------------------------------------------------------------------------------------------ the room, and the end
_ROOMS = {}


def room(x, long=0.32, wet=-15.0, lo=220.0, hi=4200.0, pre=0.006, more=None):
    """
    The place it is heard in: a few first echoes and a short tail, the same for every sound of ours, so that they stand in
    one place. long: seconds until it is 60 dB down; wet: the tail's level under the sound, dB. The sound grows by the tail.
    """
    key = (long, lo, hi, pre)
    if key not in _ROOMS:
        keep = np.random.RandomState(20261221)
        t = tt(long * 1.05)
        ir = keep.standard_normal(len(t)) * np.exp(-6.9 * t / long)
        ir = band(ir, lo, hi)
        for d, g in ((0.0047, 0.55), (0.0083, -0.42), (0.0131, 0.36), (0.0197, -0.28), (0.0282, 0.22)):
            k = n_(d)
            if k < len(ir):
                ir[k] += g * 3.0 * np.std(ir[:n_(0.03)])
        ir /= math.sqrt(float(np.sum(ir ** 2)))
        _ROOMS[key] = np.r_[np.zeros(n_(pre)), ir]
    ir = _ROOMS[key]
    size = 1 << (len(x) + len(ir) - 1).bit_length()
    tail = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x) + len(ir)]
    k = db(wet) * np.sqrt(np.sum(x ** 2) / (np.sum(tail ** 2) + 1e-12))
    out = tail * k
    out[:len(x)] += x
    return out


def warm(x, push=1.6):
    """Pressed against its ceiling a little: thicker, and its top a little lower for the same loudness."""
    p = np.max(np.abs(x)) + 1e-12
    return np.tanh(push * x / p) / math.tanh(push) * p


def press(x, by=4.0):
    """The first thousandth of a second of a blow stands far over the rest and only the meter sees it: brought down by so many
    dB, softly, and the whole can be louder."""
    top = np.max(np.abs(x)) * db(-by)
    knee = 0.6 * top
    a = np.abs(x)
    return np.where(a > knee, np.sign(x) * (knee + (top - knee) * np.tanh((a - knee) / (top - knee))), x)


def finish(x, start=-36.0, end=-58.0, foot=28.0, longest=None):
    """No rumble under it, no wait before it, nothing kept after it has died, and no click at either end."""
    x = high(np.asarray(x, float), foot)
    p = np.max(np.abs(x)) + 1e-12
    loud = np.flatnonzero(np.abs(x) > p * db(start))
    x = x[max(0, loud[0] - 48):]
    if longest and len(x) > n_(longest):
        x = x[:n_(longest)]
    k = n_(0.005)
    env = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same"))
    last = np.flatnonzero(env > p * db(end))
    x = x[:min(len(x), last[-1] + n_(0.02))]
    a, z = min(32, len(x) // 8), min(n_(0.03), len(x) // 4)
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a)
    x[-z:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, z))
    return x


# ------------------------------------------------------------------------------------------------ the ruler
_K = [(np.array([1.53512485958697, -2.69169618940638, 1.19839281085285]), np.array([1, -1.69065929318241, 0.73248077421585])),
      (np.array([1.0, -2.0, 1.0]), np.array([1, -1.99004745483398, 0.99007225036621]))]


def loud(x):
    """The loudest 0.4 s, LUFS (BS.1770, momentary; one channel)."""
    y = _lay(np.r_[np.zeros(n_(0.4)), x, np.zeros(n_(0.4))], _K, tail=0.5)
    c = np.cumsum(np.r_[0.0, y * y])
    w, hop = n_(0.4), n_(0.01)
    i = np.arange(0, len(c) - w, hop)
    return float(-0.691 + 10 * np.log10(np.max(c[i + w] - c[i]) / w + 1e-15))


EDGES = (0, 120, 500, 2000, 6000, 24000)


def measure(x):
    """What a sound is, in numbers: lufs, top (dBFS), start (ms, first within 20 dB of the top), at (ms, the top), gone (ms after
    the top until its 5 ms strength is 20 dB down for good), ms, middle (Hz, the weight's middle), bands (% of its energy)."""
    a = np.abs(x)
    p = float(a.max()) + 1e-12
    k = n_(0.005)
    env = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same"))
    i = int(a.argmax())
    e = env.max()
    over = np.flatnonzero(env > e * 0.1)
    s = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    tot = s.sum() + 1e-15
    return {"lufs": round(loud(x), 1), "top": round(20 * math.log10(p), 1),
            "start": round(float(np.argmax(a > p * 0.1)) / SR * 1000, 1), "faint": round(float(np.argmax(a > p * 0.01)) / SR * 1000, 1),
            "at": round(i / SR * 1000), "gone": round((over[-1] - int(env.argmax())) / SR * 1000), "ms": round(len(x) / SR * 1000),
            "middle": round(float((f * s).sum() / tot)),
            "bands": [round(float(s[(f >= lo) & (f < hi)].sum() / tot) * 100) for lo, hi in zip(EDGES, EDGES[1:])]}
