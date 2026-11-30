"""Effect sprites for the P3 mock, painted the way the game's own are.

Read on Nov 30 from the game's Particles/Textures (420 pictures, never copied): an effect there is small painted
sprites, most of them 32, 64 or 128 px a frame, many of them flipbooks of four to nine frames, each cel-shaded in three
to five flat tones with hard edges (greys are tinted by the particle's colour). Not squares of one colour. These are
our own drawings in that manner: lumps for a blast, tongues for flame, puffs for smoke, a spiked ring and a scorch for
the floor. Each is drawn at its own texel size; a screen shows it at a whole number of pixels a texel.

python3 vfx3.py       a sheet: the Fireball's blast as a flipbook, and every other sprite (out/p3/vfx.png)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

OUT = "/home/claude/render/out/p3/"
FIRE = [(98, 14, 12), (204, 38, 16), (250, 112, 24), (255, 198, 58), (255, 249, 210)]      # rim, body, bright, hot, white-hot
SMOKE = [(40, 32, 34), (74, 62, 60), (112, 98, 92)]
LIGHT = (-0.55, -0.70)                                   # where the light sits: up and to the left
DEEP = True                                              # the fourth pass: a wider dark side on every lump


def mix(a, b, u):
    u = min(1.0, max(0.0, u))
    return tuple(int(round(x + (y - x) * u)) for x, y in zip(a, b))


def key(t, frames):
    """A value at life t from (time, value or list of values) keys, straight between them."""
    for (t0, v0), (t1, v1) in zip(frames, frames[1:]):
        if t <= t1:
            u = 0.0 if t1 == t0 else min(1.0, max(0.0, (t - t0) / (t1 - t0)))
            if isinstance(v0, (list, tuple)):
                return [a + (b - a) * u for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * u
    return frames[-1][1]


def grid(w, h=None):
    yy, xx = np.mgrid[0:(h or w), 0:w].astype(np.float32) + 0.5
    return xx, yy


def lumps(seed, count=9, spread=0.215, size=(0.13, 0.26), middle=0.28):
    """The lumps a blast or a puff is made of, as parts of its frame (x, y, radius, heat): a hot one in the middle,
    two warm ones against it, the rest round them and cooler, no two alike."""
    rng = np.random.default_rng(seed)
    out = [(0.5, 0.5, middle, 1.0)]
    for i in range(2):
        a = rng.uniform(0, 2 * math.pi)
        out.append((0.5 + 0.11 * math.cos(a), 0.5 + 0.10 * math.sin(a), middle * rng.uniform(0.70, 0.85), 0.9))
    for i in range(count - 3):
        a = i * 2 * math.pi / (count - 3) + rng.uniform(-0.34, 0.34)
        d = spread * rng.uniform(0.78, 1.16)
        out.append((0.5 + d * math.cos(a), 0.5 + d * math.sin(a) * 0.94, rng.uniform(*size), rng.uniform(0.15, 0.6)))
    return out


def cloud(n, parts, tones, shrink, lean, holes=(), alpha=255):
    """Lumps shaded in flat tones: the first tone fills them all, each next tone fills the same lumps made smaller
    (shrink) and moved toward the light (lean), so every lump carries its own bright side. A cool lump (heat under
    1) loses its inner tones first, so the brightest tones gather into one heart and do not dot every lump."""
    xx, yy = grid(n)
    cut = np.zeros((n, n), bool)
    for cx, cy, r in holes:
        cut |= (xx - cx * n) ** 2 + (yy - cy * n) ** 2 <= (r * n) ** 2
    out = np.zeros((n, n, 4), np.uint8)
    prev = None
    depth = len(tones) - 1.0
    for k, (tone, s, q) in enumerate(zip(tones, shrink, lean)):
        m = np.zeros((n, n), bool)
        for cx, cy, r, heat in parts:
            rr = r * s * n * (1 - (1 - heat) * (k / depth) ** 1.5 if depth > 1 else 1)
            if rr >= 0.7:
                m |= (xx - (cx + LIGHT[0] * r * q) * n) ** 2 + (yy - (cy + LIGHT[1] * r * q) * n) ** 2 <= rr * rr
        m &= ~cut
        if prev is not None:
            m &= prev
        out[m, :3] = tone
        out[m, 3] = alpha
        prev = m
    return out


def blast(n, t, seed=3):
    """A blast of fire at life t (0 to 1), n texels across: a white flash, lumps that swell fast and cool from the
    outside in, holes that open, dark smoke that drifts up and thins."""
    grow = key(t, [(0, 0.30), (0.10, 0.62), (0.22, 0.88), (0.38, 1.0), (1.0, 1.10)])
    parts = [(0.5 + (cx - 0.5) * grow * (1 + 0.2 * t), 0.5 + (cy - 0.5) * grow * (1 + 0.2 * t) - 0.07 * t * t, r * grow * (1 - 0.25 * max(0, t - 0.6)), heat)
             for cx, cy, r, heat in lumps(seed)]
    rng = np.random.default_rng(seed + 5)
    for i in range(7):                                                                 # gobs thrown clear of it
        a, far = rng.uniform(0, 2 * math.pi), rng.uniform(0.30, 0.47)
        d = far * key(t, [(0, 0.2), (0.25, 0.8), (0.6, 1.0), (1.0, 1.04)])
        size_ = rng.uniform(0.022, 0.05) * key(t, [(0, 0.6), (0.2, 1.0), (0.55, 0.8), (0.8, 0.0), (1.0, 0.0)])
        if t > 0.05:
            parts.append((0.5 + d * math.cos(a), 0.5 + d * math.sin(a) * 0.92 - 0.04 * t, size_, 0.75))
    shrink = key(t, [(0, [1, 0.90, 0.84, 0.78, 0.66]), (0.12, [1, 0.89, 0.80, 0.70, 0.54]), (0.30, [1, 0.87, 0.74, 0.60, 0.40]),
                     (0.46, [1, 0.83, 0.62, 0.38, 0.12]), (0.58, [1, 0.74, 0.40, 0.0, 0.0]), (0.72, [1, 0.62, 0.0, 0.0, 0.0]), (1.0, [1, 0.46, 0, 0, 0])])
    cool = (t - 0.46) / 0.26                                                           # the fire turns to smoke
    tones = [mix(FIRE[0], SMOKE[0], cool), mix(FIRE[1], SMOKE[1], (t - 0.56) / 0.2), mix(FIRE[2], (150, 60, 30), (t - 0.5) / 0.2), FIRE[3], FIRE[4]]
    open_ = max(0.0, (t - 0.50) / 0.50)                                               # it is eaten from below and to the right:
    rng = np.random.default_rng(seed + 11)                                             # what is left of a lump is a crescent
    holes = [(cx + r * 0.42 * (1 - 0.5 * open_) + rng.uniform(-0.02, 0.02), cy + r * 0.38 * (1 - 0.5 * open_) + rng.uniform(-0.02, 0.02),
              r * (0.30 + 0.72 * open_) * rng.uniform(0.85, 1.05)) for cx, cy, r, _h in parts] if open_ > 0 else ()
    lean = [0, 0.17, 0.25, 0.33, 0.40] if DEEP else [0, 0.10, 0.20, 0.30, 0.38]      # deeper: each lump's dark side is wider
    return cloud(n, parts, tones, shrink, lean, holes, alpha=int(255 * key(t, [(0, 1), (0.7, 1), (1.0, 0.45)])))


def puff(n, seed, tones=SMOKE, alpha=215):
    """A puff of smoke, n texels across: five lumps in three tones."""
    return cloud(n, lumps(seed, count=8, spread=0.20, size=(0.15, 0.24), middle=0.25), tones, [1, 0.76, 0.50],
                 [0, 0.26, 0.42] if DEEP else [0, 0.18, 0.36], alpha=alpha)


def shaded(mask, tones, steps, toward=(0.0, 0.0)):
    """A flat shape shaded by its depth: each next tone begins steps[k] of the way in, moved by toward (texels a step)."""
    depth = ndimage.distance_transform_edt(mask)
    top = max(1e-3, float(depth.max()))
    out = np.zeros(mask.shape + (4,), np.uint8)
    out[mask, :3] = tones[0]
    out[mask, 3] = 255
    prev = mask
    for k, (tone, s) in enumerate(zip(tones[1:], steps), 1):
        d = ndimage.shift(depth, (toward[1] * k, toward[0] * k), order=0, mode="constant", cval=0.0) if toward != (0.0, 0.0) else depth
        m = (d > s * top) & prev
        out[m, :3] = tone
        prev = m
    return out


def tongue(n, seed, tones=FIRE, sway=1.0, fat=1.0):
    """A tongue of flame n texels tall and half as wide, its foot at the bottom, hottest low in its belly."""
    w = max(6, n // 2)
    rng = np.random.default_rng(seed)
    ph, amp = rng.uniform(0, 6.28), sway * w * 0.20
    K = 4
    left, right = [], []
    for i in range(25):
        v = i / 24                                                            # 0 at the foot, 1 at the tip
        cx = w / 2 + amp * math.sin(ph + v * 3.6) * v ** 1.2
        half = fat * w * 0.40 * ((0.50 + 0.50 * (v / 0.24) ** 0.7) if v < 0.24 else ((1 - v) / 0.76) ** 0.80)
        y = n - 1.0 - v * (n - 2.0)
        left.append(((cx - half) * K, y * K))
        right.append(((cx + half) * K, y * K))
    im = Image.new("L", (w * K, n * K), 0)
    ImageDraw.Draw(im).polygon(left + right[::-1], fill=255)
    mask = np.asarray(im.resize((w, n), Image.BOX)) > 120
    out = shaded(mask, tones, [0.24, 0.50, 0.74, 0.92][:len(tones) - 1], toward=(0.0, 0.55))
    for i in range(2):                                                          # a fleck or two torn off above its tip
        fx_, fy_ = int(w / 2 + amp * math.sin(ph + 3.6) + rng.integers(-2, 3)), int(rng.integers(0, max(1, n // 7)))
        if 0 <= fx_ < w - 1 and n >= 20:
            out[fy_:fy_ + 1 + i, fx_:fx_ + 1 + (1 - i)] = tones[2 - i] + (255,)
    return out


def ring(n, flat=0.30, spikes=13, seed=1, tones=((214, 56, 18), (255, 150, 40), (255, 240, 190))):
    """A shock ring lying on the floor, n texels wide and flat times as high, spiked outward: three tones, the
    brightest on its inner edge."""
    h = max(10, int(round(n * flat)) // 2 * 2)
    xx, yy = grid(n, h)
    u, v = (xx - n / 2) / (n / 2 - 1.0), (yy - h / 2) / (h / 2 - 1.0)
    r, ang = np.sqrt(u * u + v * v), np.arctan2(v, u)
    rng = np.random.default_rng(seed)
    reach = np.zeros_like(r)
    for i in range(spikes):
        a = i * 2 * math.pi / spikes + rng.uniform(-0.12, 0.12)
        d = np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi)
        reach = np.maximum(reach, np.clip(1 - d / rng.uniform(0.07, 0.12), 0, 1) * rng.uniform(0.5, 1.0))
    outer = 0.80 + 0.20 * reach
    out = np.zeros((h, n, 4), np.uint8)
    for tone, lo, hi in ((tones[0], 0.66, None), (tones[1], 0.68, 0.80), (tones[2], 0.70, 0.75)):
        m = (r > lo) & (r < (outer if hi is None else hi))
        out[m, :3] = tone
        out[m, 3] = 255
    return out


def scorch(n, flat=0.34, seed=2):
    """What a blast leaves on the floor, n texels wide: a burnt star, darker at its heart, cracks still glowing near
    the middle and gone dark toward their ends."""
    h = max(8, int(round(n * flat)) // 2 * 2)
    rng = np.random.default_rng(seed)
    K = 4
    pts, tips = [], []
    m = 12
    for i in range(m * 2):
        a = i * math.pi / m + rng.uniform(-0.08, 0.08)
        L = rng.uniform(0.66, 1.0) if i % 2 == 0 else rng.uniform(0.32, 0.50)
        pts.append(((n / 2 + L * (n / 2 - 1) * math.cos(a)) * K, (h / 2 + L * (h / 2 - 1) * math.sin(a)) * K))
        if i % 2 == 0:
            tips.append((a, L))
    im = Image.new("L", (n * K, h * K), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    mask = np.asarray(im.resize((n, h), Image.BOX)) > 120
    out = shaded(mask, [(40, 26, 20), (22, 15, 14), (9, 7, 9)], [0.26, 0.60])
    out[mask, 3] = 200
    xx, yy = grid(n, h)
    rad = np.sqrt(((xx - n / 2) / (n / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    cr = Image.new("L", (n, h), 0)
    cd = ImageDraw.Draw(cr)
    for a, L in tips[::2]:
        x, y = n / 2, h / 2
        for s_ in range(1, 6):                                                  # a crack: a few bent strokes outward
            b = a + rng.uniform(-0.32, 0.32)
            x2, y2 = n / 2 + L * 0.17 * s_ * (n / 2) * math.cos(b), h / 2 + L * 0.17 * s_ * (h / 2) * math.sin(b)
            cd.line([(x, y), (x2, y2)], fill=255, width=1)
            x, y = x2, y2
    c = (np.asarray(cr) > 0) & mask
    for lo, hi, tone in ((0.0, 0.22, (255, 226, 120)), (0.22, 0.45, (255, 138, 34)), (0.45, 0.68, (196, 52, 18)), (0.68, 2.0, (92, 22, 14))):
        k = c & (rad >= lo) & (rad < hi)
        out[k, :3] = tone
        out[k, 3] = 255
    return out


def turn(sprite, degrees):
    """A sprite turned (anticlockwise), its texels kept whole."""
    return np.asarray(Image.fromarray(sprite, "RGBA").rotate(degrees, resample=Image.NEAREST, expand=True))


def stamp(canvas, sprite, cx, cy, cell=3, hide=None, keep=0.3, anchor="mm"):
    """Lay a sprite on a picture with its middle (or "mb": the middle of its foot) at cx, cy, cell screen pixels to
    a texel. hide is a mask of what should stay readable through it: there only keep of the sprite shows."""
    im = Image.fromarray(sprite, "RGBA")
    im = im.resize((im.width * cell, im.height * cell), Image.NEAREST)
    x = int(round((cx - im.width / 2) / cell)) * cell
    y = int(round((cy - (im.height if anchor == "mb" else im.height / 2)) / cell)) * cell
    if hide is not None:
        a = np.asarray(im.split()[3], np.float32)
        box = (x, y, x + im.width, y + im.height)
        hm = np.asarray(hide.crop(box), np.float32) / 255.0
        im.putalpha(Image.fromarray((a * (1 - (1 - keep) * hm)).astype(np.uint8)))
    canvas.alpha_composite(im, (x, y)) if (x >= 0 and y >= 0) else canvas.paste(im, (x, y), im)


def sheet():
    try:
        import hud3
        f = ImageFont.truetype(hud3.INTER % "Bold", 20)
        g = ImageFont.truetype(hud3.INTER % "SemiBold", 15)
    except Exception:
        f = g = ImageFont.load_default()
    W, H = 1852, 790
    im = Image.new("RGBA", (W, H), (24, 25, 36, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 12), "The Fireball's blast: a flipbook of nine frames, 96 px a frame, drawn here at two screen pixels a texel", font=f, fill=(240, 232, 210))
    for i in range(9):
        t = i / 8 * 0.96
        x = 16 + i * 203
        d.rectangle([x, 48, x + 195, 48 + 195 + 22], fill=(38, 52, 44))
        stamp(im, blast(96, t), x + 98, 48 + 98, cell=2)
        d.text((x + 6, 48 + 198), "frame %d" % (i + 1), font=g, fill=(200, 198, 190))
    y = 330
    d.text((16, y), "Flame (four tongues of a flipbook), smoke, the ring and the scorch it leaves on the floor: three screen pixels a texel", font=f, fill=(240, 232, 210))
    d.rectangle([16, y + 36, W - 16, H - 16], fill=(38, 52, 44))
    for i in range(4):
        stamp(im, tongue(44, 20 + i, sway=1.0 + 0.2 * i), 80 + i * 86, H - 40, cell=3, anchor="mb")
    for i in range(3):
        stamp(im, tongue(26 + 4 * i, 30 + i), 430 + i * 60, H - 40, cell=3, anchor="mb")
    for i in range(3):
        stamp(im, puff(40 - 6 * i, 40 + i), 700 + i * 130, y + 150 + 26 * i, cell=3)
    stamp(im, ring(150), 1330, y + 150, cell=3)
    stamp(im, scorch(150), 1330, y + 330, cell=3)
    im.convert("RGB").save(OUT + "vfx.png")
    print("vfx sheet", im.size)


if __name__ == "__main__":
    sheet()
