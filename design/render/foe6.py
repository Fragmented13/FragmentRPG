"""What the enemies are introduced with (Dec 24, 2026): in his game a scene showed an enemy large, and the sentence that says what to do about it stood in the
game's own event title, longer than its strip and gold on snow. These are the pieces of our own card for it (world/Title, world/Moment):

    Foe_<Name>     an enemy's medal: the rail's red pennant grown up, its head breaking out of the ring
    FoeCardL, R    the two ends of the plate its sentence stands on; the right one lies over the left, so far along as the words need
    FoeShade       what lies under the plate, a 9-slice
    Name_<Name>    its name, cut in bone
    Crest_<Boss>   a boss's crest, as great as a victory's: its head in its ring before a sun of black iron, its name on a ribbon of blood
    VeilFoe_0..2   the band of dark behind that, across the picture's lower third
    Motes_Ember    what rises beside it (the light behind it is kit6's own wheel, Rays_Blood)

kit6.pieces() takes them in; python3 kit6.py export Foe Name_ Crest_Hedera ... makes some of them alone.

python3 foe6.py look <medals|card|crests|light> <out.png> [names]      to look at
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

import kit6 as K
import paint3 as P
from kit6 import BLOODIRON, BRONZE, IRON, S, Sheet, hewn, letters, poly2, ring_pts

# the enemies' own colours: a cloth the colour of blood, the light of a forge
BLOOD = [(22, 2, 10), (58, 8, 18), (106, 16, 26), (158, 28, 34), (208, 58, 46), (246, 132, 92), (255, 222, 188)]
EMBERS = [(44, 6, 8), (118, 16, 16), (206, 44, 20), (252, 112, 34), (255, 178, 84), (255, 228, 160), (255, 253, 236)]
FOES = ("Wolf", "Trork Warrior", "Zombie", "Ghoul", "Skeleton Archer", "Trork Doctor Witch", "Trork Sentry", "Spider", "Fen Stalker", "Mosshorn", "Root Spirit", "Goblin Scrapper", "Goblin Thief", "Goblin Lobber",
        "Goblin Miner", "Goblin Guardian", "Goblin Burner", "Goblin Mace", "Magma Toad", "Goblin Food Bearer", "Void Larva", "Void Crawler", "Voidtaken Goblin", "Void Spectre", "Void Eye", "Void Necromancer",
        "Void Tentacle", "Void Fiend")


def kept(make):
    """kit6's keeper of paintings for this file's functions: a picture is kept by the code of both files and by what it was asked for."""
    import functools
    import hashlib
    src = {}

    @functools.wraps(make)
    def asked(*a, **k):
        if not src:
            here = os.path.dirname(os.path.abspath(__file__))
            src["of"] = hashlib.sha1(b"".join(open(os.path.join(here, f), "rb").read() for f in ("foe6.py", "brush3.py"))).hexdigest()
        name = "f6-%s-%s" % (make.__name__, hashlib.sha1((src["of"] + repr(a) + repr(sorted(k.items()))).encode()).hexdigest()[:18])
        one, many = os.path.join(K.CACHE, name + ".png"), os.path.join(K.CACHE, name + ".n")
        if os.path.exists(many):
            return [Image.open(os.path.join(K.CACHE, "%s-%d.png" % (name, i))).convert("RGBA") for i in range(int(open(many).read()))]
        if os.path.exists(one):
            return Image.open(one).convert("RGBA")
        got = make(*a, **k)
        os.makedirs(K.CACHE, exist_ok=True)
        if isinstance(got, list):
            for i, im in enumerate(got):
                im.save(os.path.join(K.CACHE, "%s-%d.png" % (name, i)))
            open(many, "w").write(str(len(got)))
        else:
            got.save(one)
        return got
    return asked


def head_of(name):
    """A creature's head alone, as the rail's own picture has it, kept for all who ask."""
    import creatures5
    path = os.path.join(K.CACHE, "f6-head-%s-%d.png" % (name.replace(" ", ""), int(os.path.getmtime(creatures5.__file__))))
    if not os.path.exists(path):
        im = creatures5.cut_out(name, 640)
        os.makedirs(K.CACHE, exist_ok=True)
        im.crop(im.getbbox()).save(path)
    return Image.open(path).convert("RGBA")


# ------------------------------------------------------------------------------------------------------- an ordinary enemy's medal
MEDAL = (224, 268)                                          # units: the medal, its ring's middle and half width
RING, R_OUT, R_IN = (112, 143), 74, 63.5


def hanging(w, h, ramp, seed=3):
    """A cloth that hangs: folds down its length, a thread along each edge, its foot cut to a swallow's tail. w by h units."""
    q = Sheet(h, w)
    K.cloth(q, 0, h, 0, w, ramp, seed, 2.2, True)
    im = q.done().rotate(-90, expand=True)
    a = np.asarray(im).astype(np.float32)
    yy = np.mgrid[0:h * S, 0:w * S][0].astype(np.float32) / (h * S)
    a[..., :3] *= (1.12 - 0.42 * yy)[..., None]                                       # darker toward its foot
    m = poly2((w, h), [(1, 0), (w - 1, 0), (w - 1, h - 1), (w / 2, h - 24), (1, h - 1)])
    return Image.fromarray(np.dstack([a[..., :3].clip(0, 255), a[..., 3] * m]).round().astype(np.uint8), "RGBA"), m


@kept
def medal(name):
    """What an enemy wears on its card: the red pennant that stands for it in the turn's row, and its head breaking out of the ring. A boss's ring is of his own metal, and the boss
    of a land has his horns on it."""
    w, h = MEDAL
    great = K.BOSSES.get(name)
    metal = BRONZE if great else P.STEEL
    q = Sheet(w, h)
    cx, cy = RING
    cw, top = 108, 48
    cloth, cut = hanging(cw, h - top - 8, BLOOD)
    cm = np.zeros((h * S, w * S), np.float32)
    x0 = int((cx - cw / 2) * S)
    cm[top * S:top * S + cut.shape[0], x0:x0 + cut.shape[1]] = cut
    outer, inner = q.poly(ring_pts(cx, cy, R_OUT, 28, 6)), q.poly(ring_pts(cx, cy, R_IN, 28, 6))
    bar = q.poly([(cx - 72, top - 6.5), (cx + 72, top - 6.5), (cx + 72, top + 6.5), (cx - 72, top + 6.5)])
    for sx in (-1, 1):
        bar = np.maximum(bar, q.poly(ring_pts(cx + sx * 74, top, 11, 8, 22.5)))
        bar = np.maximum(bar, q.poly([(cx + sx * 82, top - 5.5), (cx + sx * 98, top), (cx + sx * 82, top + 5.5)]))
    spikes = np.zeros_like(outer)
    for a in (28, 152, 180, 0):
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        spikes = np.maximum(spikes, q.poly([(cx + ux * (R_OUT - 4) - uy * 8, cy + uy * (R_OUT - 4) + ux * 8), (cx + ux * (R_OUT + 10), cy + uy * (R_OUT + 10)), (cx + ux * (R_OUT - 4) + uy * 8, cy + uy * (R_OUT - 4) - ux * 8)]))
    if great:
        for sx in (-1, 1):
            spikes = np.maximum(spikes, q.poly([(cx + sx * (R_OUT - 11), cy - 33), (cx + sx * (R_OUT + 11), cy - 30), (cx + sx * (R_OUT + 23), cy - 55), (cx + sx * (R_OUT + 19), cy - 86), (cx + sx * (R_OUT + 7), cy - 61), (cx + sx * (R_OUT - 14), cy - 53)]))
    allm = np.maximum(np.maximum(outer, spikes), np.maximum(cm, bar))
    q.shadow(allm, 2, 5, 3.0, 0.62)
    q.rim(allm, 2.0)
    q.picture(cloth, x0 / S, top)
    q.lay((6, 3, 8), np.clip(cv2.GaussianBlur(np.maximum(outer, spikes), (0, 0), 4 * S) - outer, 0, 1) * cm * 0.8)            # the ring's shade on the cloth
    q.rim(bar, 1.6)
    q.lay(*hewn((w, h), bar, IRON, 5, 3.0, 0.16, 0.92, 0, 0.10, edge=0.55))
    ringed(q, name, cx, cy, R_OUT, R_IN, spikes, metal, metal if great else IRON, 1.16, (30, 62, 90, 118, 150))
    return q.done()


def ringed(q, name, cx, cy, ro, ri, spikes, metal, horn, wide, rivets):
    """A ring of metal, a burst of light in it, and a head that breaks out of it over its upper rim: the ring's lower half lies over the shoulders."""
    size = (q.w, q.h)
    outer, inner = q.poly(ring_pts(cx, cy, ro, 28, 6)), q.poly(ring_pts(cx, cy, ri, 28, 6))
    q.rim(np.maximum(outer, spikes), 1.8)
    q.lay(*hewn(size, spikes, horn, 5, 4.0, 0.12, 0.92, 0, 0.10, edge=0.5))
    yy, xx = np.mgrid[0:q.h * S, 0:q.w * S].astype(np.float32) / S
    r, ang = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / ro, np.arctan2(yy - cy, xx - cx)
    beams = 0.5 + 0.5 * np.sign(np.cos(ang * 9 + 0.4))
    dark, mid, hot = (np.array(c, np.float32) for c in ((22, 4, 10), (150, 26, 24), (255, 150, 70)))
    t = np.clip(1.05 - r, 0, 1) ** 1.1
    q.lay(dark + (mid - dark) * (t * (0.72 + 0.28 * beams))[..., None] + (hot - mid) * (np.clip(t - 0.55, 0, 1) * 0.9)[..., None], outer)
    band_ = np.clip(outer - inner, 0, 1)
    band = lambda m: q.lay(*hewn(size, m, metal, 9, 2.6, 0.14, 0.95, 14, 0.10, 0.12, 0.30, 0.55))
    band(band_)
    im = head_of(name)
    k = min(1.0, (2 * cx - 8) * S / im.width, (cy + ro * 0.96 - 3) * S / im.height, wide * 2 * ro * S / im.width)
    k = max(k, min(1.0, 0.98 * 2 * ro * S / im.width))
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x, y = cx - im.width / S / 2, max(2.0, cy + ro * 0.97 - im.height / S)
    low = q.poly([(0, 0), (q.w, 0), (q.w, cy + 6)] + [(cx + (ri + 2.5) * math.cos(math.radians(a)), cy + (ri + 2.5) * math.sin(math.radians(a))) for a in range(4, 178, 6)] + [(0, cy + 6)])
    lay = Image.new("RGBA", (q.w * S, q.h * S), (0, 0, 0, 0))
    lay.paste(im, (int(x * S), int(y * S)))
    la = np.asarray(lay.getchannel("A")).astype(np.float32) / 255 * low
    sh = cv2.GaussianBlur(cv2.warpAffine(la, np.float32([[1, 0, 3 * S], [0, 1, 5 * S]]), (q.w * S, q.h * S)), (0, 0), 2.5 * S) * 0.6
    q.c *= (1 - sh * np.minimum(1, q.a))[..., None]
    q.rim(la, 1.8)
    q.lay(np.asarray(lay.convert("RGB")).astype(np.float32), la)
    lower = band_ * np.clip((yy - (cy + 10)) / 3.0, 0, 1)
    q.lay((5, 4, 9), np.clip(cv2.dilate(lower, np.ones((5, 5))) - lower, 0, 1) * inner)
    band(lower)
    rr = (ro + ri) / 2
    for a in rivets:
        px, py = cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a))
        q.lay((8, 5, 8), q.poly(ring_pts(px, py, 3.4, 10)))
        q.lay(metal[5], q.poly(ring_pts(px - 0.3, py - 0.4, 2.2, 10)))
        q.lay(metal[6], q.poly(ring_pts(px - 0.8, py - 0.9, 1.0, 8)))


# ----------------------------------------------------------------------------------------------------------- the plate under its words
CARD_H, CARD_PAD, CARD_END, CARD_LONG = 168, 8, 560, 1140        # units: how high the plate is, the room round it, how long each of its two ends is, how long it is painted


@kept
def card_whole():
    """The plate an enemy's sentence stands on: blood iron, hewn broad and calm so that letters are read on it, a rim of steel, its far end cut like a banner's."""
    o, w, h = CARD_PAD, CARD_LONG, CARD_H
    q = Sheet(w + 2 * o, h + 2 * o)
    out = [(o, o + 10), (o + 10, o + 10), (o + 10, o), (o + w - 34, o), (o + w - 34, o + 7), (o + w - 20, o + 7), (o + w - 20, o + 16), (o + w, o + 16), (o + w - 17, o + h * 0.5),
           (o + w, o + h - 16), (o + w - 20, o + h - 16), (o + w - 20, o + h - 7), (o + w - 34, o + h - 7), (o + w - 34, o + h), (o + 10, o + h), (o + 10, o + h - 10), (o, o + h - 10)]
    m = q.poly(out)
    q.rim(m, 2.0)
    q.lay(*hewn((q.w, q.h), m, P.STEEL, 3, 2.4, 0.08, 0.90, 0, 0.10, 0.10, 0.34, 0.55))
    solid = (m > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(solid, cv2.DIST_L2, 5) / S
    step = lambda x: cv2.GaussianBlur((d > x).astype(np.float32), (0, 0), 0.7)
    q.lay((5, 3, 7), step(4.0))
    q.lay(np.array(BLOOD[3], np.float32), step(5.2))                                  # a thread of the enemies' red inside the rim
    q.lay((8, 3, 8), step(6.8))
    rgb, inner = hewn((q.w, q.h), step(7.8), BLOODIRON, 11, 3.0, 0.05, 0.52, 44, 0.10, 0.16, 0.42, 0.30)
    yy = np.mgrid[0:q.h * S, 0:q.w * S][0].astype(np.float32) / (q.h * S)
    q.lay(rgb * (1.10 - 0.40 * yy)[..., None], inner)
    for i, (x, y0, y1, half) in enumerate(((w - 212, 22, h - 34, 4.6), (w - 166, 12, h - 16, 6.4), (w - 120, 26, h - 26, 5.2))):       # something has clawed it: three gouges near its far end, low enough in tone for words to stand on them
        n, pts = 9, []
        for side in (-1, 1):
            row = []
            for j in range(n + 1):
                t = j / n
                bow = 10 * math.sin(math.pi * t)
                row.append((o + x + 26 - 58 * t + bow + side * half * math.sin(math.pi * min(1.0, 0.04 + 0.98 * t)) ** 0.8, o + y0 + (y1 - y0) * t))
            pts += row if side < 0 else row[::-1]
        g = q.poly(pts) * inner
        lit = np.clip(cv2.warpAffine(g, np.float32([[1, 0, 1.5 * S], [0, 1, 1.1 * S]]), (g.shape[1], g.shape[0])) - g, 0, 1) * inner
        q.lay(np.array(BLOOD[4], np.float32), lit * 0.62)
        q.lay((9, 2, 7), g * 0.86)
    return q.done()


def card(end):
    """One of its two ends; the picture is cut straight where the other lies on it."""
    im, n = card_whole(), (CARD_END + CARD_PAD) * S
    return im.crop((0, 0, n, im.height)) if end == "L" else im.crop((im.width - n, 0, im.width, im.height))


@kept
def card_shade(n=112, soft=13):
    """The dark that lies under the plate, on snow as on grass."""
    q = Sheet(n, n)
    m = cv2.GaussianBlur(q.poly([(2 * soft, 2 * soft), (n - 2 * soft, 2 * soft), (n - 2 * soft, n - 2 * soft), (2 * soft, n - 2 * soft)]), (0, 0), soft * S * 0.62)
    return Image.fromarray(np.dstack([np.full(m.shape + (3,), (6, 2, 8), np.uint8), (m * 168).round().astype(np.uint8)]), "RGBA")


IVORY = [(56, 34, 30), (138, 110, 90), (202, 180, 150), (234, 219, 192), (249, 241, 222), (255, 252, 242), (255, 255, 255)]


def named(name, px=46):
    """An enemy's name, cut in ivory (the gold on its card is for what to do about it)."""
    return letters(name, px, IVORY, 1.4, edge=2.6, depth=2.6)


# ------------------------------------------------------------------------------------------------------------------ a boss's crest
HEART, TALL = 158, 364                                      # units: how far under the crest's top its ring's middle lies, and how high the crest is (its sun stands higher than a land's window)


def sun(q, cx, cy, metal, tips):
    """A sun of black iron behind the ring: long blades and short ones in turn, the points of the long ones in the ring's own metal."""
    long_, short, glow = np.zeros_like(q.a), np.zeros_like(q.a), np.zeros_like(q.a)
    for i in range(17):
        a = math.radians(-188 + 196 * i / 16)
        far, half = ((150, 9.5) if i % 2 == 0 else (112, 7.5))
        far -= 26 * abs(math.cos(a)) ** 3                                              # lower toward its two sides, where the ribbon begins
        ux, uy = math.cos(a), math.sin(a)
        pts = [(cx + ux * 50 - uy * half * 1.1, cy + uy * 50 + ux * half * 1.1), (cx + ux * far * 0.80 - uy * half, cy + uy * far * 0.80 + ux * half), (cx + ux * far, cy + uy * far),
               (cx + ux * far * 0.80 + uy * half, cy + uy * far * 0.80 - ux * half), (cx + ux * 50 + uy * half * 1.1, cy + uy * 50 - ux * half * 1.1)]
        m = q.poly(pts)
        if i % 2 == 0:
            long_ = np.maximum(long_, m)
            glow = np.maximum(glow, q.poly([(cx + ux * far * 0.70 - uy * half * 1.4, cy + uy * far * 0.70 + ux * half * 1.4), (cx + ux * far * 1.02 - uy * half * 1.4, cy + uy * far * 1.02 + ux * half * 1.4),
                                            (cx + ux * far * 1.02 + uy * half * 1.4, cy + uy * far * 1.02 - ux * half * 1.4), (cx + ux * far * 0.70 + uy * half * 1.4, cy + uy * far * 0.70 - ux * half * 1.4)]) * m)
        else:
            short = np.maximum(short, m)
    allm = np.maximum(long_, short)
    q.shadow(allm, 2, 5, 3.0, 0.6)
    q.rim(allm, 2.0)
    q.lay(*hewn((q.w, q.h), short, BLOODIRON, 15, 5.0, 0.16, 0.84, 0, 0.10, edge=0.60))
    q.rim(long_, 1.2)
    q.lay(*hewn((q.w, q.h), long_, IRON, 5, 5.0, 0.14, 0.92, 0, 0.12, edge=0.62))
    if tips:
        q.lay(*hewn((q.w, q.h), glow, metal, 6, 5.0, 0.20, 0.98, 0, 0.10, edge=0.62))


@kept
def boss_crest(name, great):
    """A boss's coming in: its head breaking out of its ring before a sun of black iron, and before that its name on a ribbon the colour of blood. The boss of a land has bronze, a mini boss steel."""
    w, h = K.CREST_W, TALL
    metal = BRONZE if great else P.STEEL
    q = Sheet(w, h)
    c = w / 2
    sun(q, c, HEART + 4, metal, True)
    im = q.done()
    head = K.boss_head(name, great)
    k = 1.46
    head = head.resize((int(head.width * k), int(head.height * k)), Image.LANCZOS)
    im.alpha_composite(head, (int(c * S - head.width / 2), int(HEART * S - head.height * 0.565)))
    band = K.scroll(name, BLOOD, 62 if len(name) < 12 else 52, metal=P.GOLD if great else P.BONE)
    im.alpha_composite(band, (0, h * S - band.height))
    return im


# ------------------------------------------------------------------------------------------------------------------------- its light
VEIL_AT = (0.655, 0.955)


@kept
def veil_low(stage, stages=3):
    """The band of dark a boss's crest stands on: kit6.veil's, across the picture's lower third, in blood, a thread of fire along each edge."""
    dark, lit = np.array((26, 3, 9), np.float32), np.array((255, 98, 58), np.float32)
    w, h = K.VEIL_W * S, K.VEIL_H * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    y0, y1 = VEIL_AT
    mid, half = (y0 + y1) / 2, (y1 - y0) / 2 * (0.10 + 0.90 * K.ease_out(stage / max(1, stages - 1), 2))
    ends = np.clip((0.5 - np.abs(u - 0.5)) / 0.42, 0, 1)
    ends = ends * ends * (3 - 2 * ends)
    d = np.abs(v - mid) / half
    band = np.clip((1.0 - d) / 0.05, 0, 1) * (0.30 + 0.50 * ends) * (0.88 + 0.12 * np.clip(1 - d, 0, 1))
    r = np.sqrt(((u - 0.5) / 0.62) ** 2 + ((v - 0.48) / 0.66) ** 2)
    a = np.maximum(band, np.clip((r - 0.62) / 0.55, 0, 1) ** 1.4 * 0.72 * (stage + 1) / stages)
    warm = np.exp(-((u - 0.5) / 0.32) ** 2) * np.exp(-((v - mid) / (half * 0.9)) ** 2) * band
    c = dark[None, None] * (1 - 0.34 * warm[..., None]) + lit[None, None] * 0.34 * warm[..., None]
    line = np.exp(-((v - (mid - half)) * 270 / 0.75) ** 2) + np.exp(-((v - (mid + half)) * 270 / 0.75) ** 2)
    line = np.clip(line, 0, 1) * np.clip(ends * 1.2, 0, 1) ** 1.6
    haze = (np.exp(-((v - (mid - half)) * 270 / 5) ** 2) + np.exp(-((v - (mid + half)) * 270 / 5) ** 2)) * ends * 0.28
    for m, col in ((np.clip(haze, 0, 1), lit), (line * 0.95, lit * 0.75 + 255 * 0.25)):
        a2 = a * (1 - m) + m
        c = (c * (a * (1 - m))[..., None] + col[None, None] * m[..., None]) / np.maximum(a2, 1e-3)[..., None]
        a = a2
    return Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).round().astype(np.uint8), "RGBA")


@kept
def embers(frames=16, w=240, h=320, n=26):
    """What rises beside it: sparks off a forge, some of them large, that swing as they go up and burn out."""
    rng = np.random.default_rng(21)
    ps = [(rng.uniform(16, w - 16), i / n + 0.02 * rng.uniform(0, 1), rng.uniform(4.0, 10.5), rng.uniform(0, 6.28), rng.uniform(90, 200), rng.random()) for i in range(n)]
    out = []
    for f in range(frames):
        L = K.Light(w, h)
        for x, ph, s, a, dist, q in ps:
            t = (f / frames + ph) % 1.0
            y, xx, k = h - 14 - q * (h - dist - 28) - dist * t, x + 13 * math.sin(a + 2 * math.pi * t), math.sin(math.pi * t) ** 0.7
            if k < 0.12:
                continue
            if s > 8.6:
                turn, r = math.degrees(a) + 220 * t, s * 0.78 * k                       # a flake that turns, its edge still white
                pts = [(xx + r * math.cos(math.radians(turn + 90 * j)) * (1.0 if j % 2 else 0.6), y + r * math.sin(math.radians(turn + 90 * j)) * (1.0 if j % 2 else 0.6)) for j in range(4)]
                L.lay(pts, EMBERS[3])
                L.lay([pts[0], pts[1], ((pts[1][0] + pts[3][0]) / 2, (pts[1][1] + pts[3][1]) / 2)], EMBERS[6])
            else:
                L.gem(xx, y, s * 0.66 * k, EMBERS)
        out.append(L.done(1.3, (70, 10, 10), (255, 110, 46), 0.62, 4.0, 1.0))
    return out


# --------------------------------------------------------------------------------------------------------------------- into the kit
def pieces(want, small):
    """What kit6.pieces() takes in: name: (picture, border)."""
    o = {}
    key = lambda n: n.replace(" ", "")
    if want("Foe", "Name_"):
        for n in list(FOES) + list(K.BOSSES):
            if want("Foe_" + key(n)):
                o["Foe_" + key(n)] = (medal(n), 0)
        if want("FoeCard"):
            for end in "LR":
                o["FoeCard" + end] = (card(end), 0)
        if want("FoeShade"):
            o["FoeShade"] = (card_shade(), 40)
        for n in list(FOES) + list(K.BOSSES):
            if want("Name_" + key(n)):
                o["Name_" + key(n)] = (named(n), 0)
    for n, great in K.BOSSES.items():
        if want("Crest_" + key(n)):
            o["Crest_" + key(n)] = (boss_crest(n, great), 0)
    if want("VeilFoe"):
        for i in range(3):
            o["VeilFoe_%d" % i] = (veil_low(i), 0)
    if want("Motes_Ember"):
        o["Motes_Ember"] = (K.strip(small(embers()), 8), 0)
    return o


GROUNDS = ((104, 150, 60), (148, 128, 92), (228, 236, 244), (30, 34, 52))


def look(what, out, names):
    if what == "medals":
        ns = names or list(FOES)
        im = Image.new("RGBA", (7 * 220, -(-len(ns) // 7) * 256), (84, 118, 72, 255))
        for i, n in enumerate(ns):
            x, y = i % 7 * 220, i // 7 * 256
            ImageDraw.Draw(im).rectangle([x, y, x + 219, y + 255], fill=GROUNDS[(i + i // 7) % 4] + (255,))
            im.alpha_composite(medal(n).resize(MEDAL, Image.LANCZOS), (x + 8, y + 8))
    elif what == "crests":
        ns = names or list(K.BOSSES)
        im = Image.new("RGBA", (2 * 780, -(-len(ns) // 2) * 384), (84, 118, 72, 255))
        for i, n in enumerate(ns):
            x, y = i % 2 * 780, i // 2 * 384
            ImageDraw.Draw(im).rectangle([x, y, x + 779, y + 383], fill=GROUNDS[(i + i // 2) % 4] + (255,))
            im.alpha_composite(boss_crest(n, K.BOSSES[n]).resize((K.CREST_W, TALL), Image.LANCZOS), (x + 10, y + 10))
    elif what == "card":
        im = Image.new("RGBA", (1200, 4 * 250), (0, 0, 0, 255))
        for i in range(4):
            y, n, wide = i * 250, (names or ["Void Spectre", "Goblin Food Bearer", "Zombie", "Spider"])[i], (800, 900, 700, 1000)[i]
            ImageDraw.Draw(im).rectangle([0, y, 1200, y + 250], fill=GROUNDS[i] + (255,))
            lay = Image.new("RGBA", (1200 * S, 250 * S), (0, 0, 0, 0))
            x0, y0 = 150, 52
            for end, x in (("L", x0 - CARD_PAD), ("R", x0 + wide - CARD_END)):
                lay.alpha_composite(card(end), (x * S, (y0 - CARD_PAD) * S))
            lay.alpha_composite(medal(n), ((x0 - 64) * S, (y0 - 51) * S))
            nm = named(n)
            lay.alpha_composite(nm, ((x0 + 152) * S, (y0 + 6) * S))
            im.alpha_composite(lay.resize((1200, 250), Image.LANCZOS), (0, y))
    else:
        im = Image.new("RGBA", (1920, 1080), (120, 150, 110, 255))
        im.alpha_composite(veil_low(2).resize((1920, 1080), Image.BICUBIC))
        im.alpha_composite(K.rays("Blood")[0].resize((620, 620), Image.BICUBIC), (650, 500))
        for k in range(4):
            f = embers()[4 * k]
            im.alpha_composite(f.resize((f.width // S, f.height // S), Image.LANCZOS), (40 + k * 260, 60))
    im.convert("RGB").save(out)


if __name__ == "__main__":
    look(sys.argv[2], sys.argv[3], sys.argv[4:])
