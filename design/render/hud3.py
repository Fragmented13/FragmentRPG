"""The interface kit for the P3 mock, in two looks, drawn from nothing but shapes: frames, bars, icons, portraits'
tokens, plates. Every piece is drawn at twice its size and brought down, so edges are clean at 1080p.

Forged: dark iron with a gold hairline, cut corners, diamonds for keys and levels (in the spirit of Angel's pictures).
Hewn:   the same iron and gold cut in block steps: stepped corners, square badges, square-ended bars.
Carved: pale stone and parchment with stepped corners and square badges.
Native: built the way Hytale builds its own menus (navy fields, a thin double border, small round corners, gold only
        for what is chosen, pale glyphs), so the fight's interface sits beside the game's without a seam.

python3 hud3.py kit        (out/p3/kit_forged.png, kit_carved.png: every piece on one sheet)
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = "/home/claude/render/out/p3/"
S = 2
CARDO = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"

FORGED = dict(
    key="forged", corner="cut", badge="diamond",
    rim_hi=(112, 120, 142), rim_lo=(40, 44, 58), rim_edge=(10, 11, 16),
    line=(222, 172, 78), line_hi=(255, 232, 160), line_lo=(120, 82, 28),
    fill_hi=(30, 35, 52), fill_lo=(12, 14, 22), fill_a=236,
    ink=(242, 234, 214), dim=(158, 160, 168), dark=(14, 15, 22),
    ally=(70, 160, 226), enemy=(206, 58, 62),
    hp=((244, 86, 76), (150, 24, 34)), mp=((104, 184, 250), (30, 82, 176)), sig=((255, 206, 96), (196, 112, 22)),
    track=(8, 9, 14), chip=(22, 26, 38), num=(255, 236, 190))
CARVED = dict(
    key="carved", corner="step", badge="square",
    rim_hi=(150, 142, 122), rim_lo=(84, 78, 66), rim_edge=(40, 36, 30),
    line=(40, 132, 128), line_hi=(120, 208, 198), line_lo=(18, 78, 78),
    fill_hi=(246, 236, 208), fill_lo=(222, 208, 172), fill_a=246,
    ink=(44, 36, 26), dim=(112, 100, 82), dark=(44, 36, 26),
    ally=(34, 128, 150), enemy=(190, 66, 44),
    hp=((226, 84, 62), (150, 40, 30)), mp=((70, 150, 210), (30, 86, 150)), sig=((240, 176, 60), (176, 104, 22)),
    track=(92, 84, 68), chip=(206, 192, 158), num=(60, 40, 20))
HEWN = dict(FORGED, key="hewn", corner="step", badge="square", slant=0,
            rim_hi=(124, 126, 138), rim_lo=(46, 48, 60), fill_hi=(34, 36, 50), fill_lo=(14, 15, 22))
NATIVE = dict(
    key="native", corner="round", badge="key", slant=0, grain=0.0, etch=True, tip=True, sans=True, thin=True,
    rim_hi=(84, 104, 150), rim_lo=(48, 62, 100), rim_edge=(8, 12, 24),
    line=(104, 126, 178), line_hi=(176, 196, 240), line_lo=(40, 52, 86), accent=(236, 188, 88),
    fill_hi=(28, 38, 64), fill_lo=(16, 22, 40), fill_a=244,
    ink=(234, 238, 252), dim=(140, 152, 188), dark=(12, 16, 28),
    ally=(92, 156, 236), enemy=(220, 74, 88),
    hp=((236, 88, 96), (150, 34, 54)), mp=((104, 166, 250), (44, 86, 192)), sig=((248, 204, 100), (198, 132, 40)),
    track=(9, 13, 25), chip=(22, 30, 52), num=(255, 242, 206))
FORGED.update(slant=5, accent=FORGED["line"])
HEWN.update(accent=HEWN["line"])
CARVED.update(slant=0, accent=CARVED["line"])
LOOKS = {"forged": FORGED, "hewn": HEWN, "carved": CARVED, "native": NATIVE}
DARK = ("forged", "hewn", "native")


KINDS = {}                              # unit key -> glyph name: a unit shown by a mark of its kind instead of a head
SANS_TITLES = [False]                   # a look can ask for its titles in the game's own sans (set by title_font)


def font(kind, px):
    if kind == "display" and SANS_TITLES[0]:
        return ImageFont.truetype(INTER % "ExtraBold", int(round(px * S * 0.86)))
    return ImageFont.truetype(CARDO if kind == "display" else INTER % kind, int(round(px * S)))


def title_font(st):
    SANS_TITLES[0] = bool(st.get("sans"))


def fin(im):
    """A piece drawn at S times its size, brought down to its real size."""
    return im.resize((max(1, im.width // S), max(1, im.height // S)), Image.LANCZOS)


def shape(box, c, kind):
    """The outline of a panel: corners cut on a slant, or stepped twice like blocks."""
    x0, y0, x1, y1 = box
    if c <= 0:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if kind == "cut":
        return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    if kind == "round":
        r = min(c * 0.6, (x1 - x0) / 2, (y1 - y0) / 2)
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(6):
                a = math.radians(a0 + i * 18)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts
    h = c / 2
    return [(x0 + c, y0), (x1 - c, y0), (x1 - c, y0 + h), (x1 - h, y0 + h), (x1 - h, y0 + c), (x1, y0 + c),
            (x1, y1 - c), (x1 - h, y1 - c), (x1 - h, y1 - h), (x1 - c, y1 - h), (x1 - c, y1), (x0 + c, y1),
            (x0 + c, y1 - h), (x0 + h, y1 - h), (x0 + h, y1 - c), (x0, y1 - c), (x0, y0 + c), (x0 + h, y0 + c),
            (x0 + h, y0 + h), (x0 + c, y0 + h)]


def vgrad(w, h, top, bot):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, np.float32)[None, None, :] * (1 - t) + np.array(bot, np.float32)[None, None, :] * t
    return np.repeat(a, w, axis=1)


def grain(w, h, seed, amp=7.0, streak=1):
    """Fine grain; streak > 1 pulls it sideways, like brushed metal."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, max(1, w // streak) + 1)).astype(np.float32)
    n = np.repeat(n, streak, axis=1)[:, :w]
    return n[..., None] * amp


def mask_of(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def edges(d, pts, light, dark, width):
    """A bevel: edges that face up or left catch the light, the others fall into shade."""
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        nx, ny = by - ay, -(bx - ax)                       # outward for a clockwise outline on screen
        d.line([(ax, ay), (bx, by)], fill=light if (ny < 0 or (ny == 0 and nx < 0)) else dark, width=width)


def panel(w, h, st, c=10, rim=5, tone=None, glow=None, seed=1, plain=False):
    """A framed panel w by h: a rim with a bevel, a hairline inside it, a quiet field. tone tints the rim (a side's
    colour, or gold for the piece in use); glow lays light around it."""
    pad = 14
    W2, H2 = (w + 2 * pad) * S, (h + 2 * pad) * S
    o = pad * S
    box = (o, o, o + w * S, o + h * S)
    if st.get("thin"):
        rim = max(2, int(round(rim * 0.6)))
    r = rim * S
    outer = shape(box, c * S, st["corner"])
    inner = shape((box[0] + r, box[1] + r, box[2] - r, box[3] - r), max(0, c * S - r * 0.6), st["corner"])
    mo, mi = mask_of((W2, H2), outer), mask_of((W2, H2), inner)
    out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    sh = Image.new("L", (W2, H2), 0)
    ImageDraw.Draw(sh).polygon([(x, y + 4 * S) for x, y in outer], fill=150)
    out.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(5 * S)))
    if glow:
        g = mo.filter(ImageFilter.MaxFilter(2 * (3 * S) + 1)).filter(ImageFilter.GaussianBlur(5 * S))
        lay = Image.new("RGBA", (W2, H2), glow + (0,))
        lay.putalpha(g.point(lambda v: int(v * 0.85)))
        out = Image.alpha_composite(out, lay)
    hi, lo = st["rim_hi"], st["rim_lo"]
    if tone:
        hi = tuple(int(0.45 * a + 0.55 * b) for a, b in zip(hi, tone))
        lo = tuple(int(0.55 * a + 0.45 * b * 0.55) for a, b in zip(lo, tone))
    metal = np.clip(vgrad(W2, H2, hi, lo) + grain(W2, H2, seed, st.get("grain", 6.0), 6 * S), 0, 255).astype(np.uint8)
    out.paste(Image.fromarray(metal), (0, 0), mo)
    fa = st["fill_a"] if not plain else 255
    field = np.clip(vgrad(W2, H2, st["fill_hi"], st["fill_lo"]) + grain(W2, H2, seed + 7, 2.2, 1), 0, 255).astype(np.uint8)
    fl = Image.fromarray(field).convert("RGBA")
    fl.putalpha(mi.point(lambda v: v * fa // 255))
    out = Image.alpha_composite(out, fl)
    d = ImageDraw.Draw(out)
    edges(d, outer, tuple(min(255, v + 46) for v in hi) + (255,), st["rim_edge"] + (255,), max(2, S))
    d.line(outer + [outer[0]], fill=st["rim_edge"] + (255,), width=S)
    edges(d, inner, st["rim_edge"] + (230,), tuple(min(255, v + 30) for v in lo) + (200,), S)
    hair = shape((box[0] + r + 2 * S, box[1] + r + 2 * S, box[2] - r - 2 * S, box[3] - r - 2 * S), max(0, c * S - r), st["corner"])
    d.line(hair + [hair[0]], fill=(tone or st["line"]) + (235,), width=max(1, S // 2 + 1))
    if st.get("etch") and w >= 150 and h >= 90:                               # a stepped knot cut faintly into each corner
        for (kx, ky, sx, sy) in [(box[0] + r, box[1] + r, 1, 1), (box[2] - r, box[1] + r, -1, 1),
                                 (box[0] + r, box[3] - r, 1, -1), (box[2] - r, box[3] - r, -1, -1)]:
            for i, n in enumerate((26, 18, 10)):
                q = (6 + i * 5) * S
                d.line([(kx + sx * (q + n * S), ky + sy * q), (kx + sx * q, ky + sy * q), (kx + sx * q, ky + sy * (q + n * S))],
                       fill=st["line"] + (70,), width=S)
    if st["corner"] == "cut" and c >= 8:                                     # studs in the cut corners
        for (sx, sy) in [(box[0] + r * 0.9, box[1] + r * 0.9), (box[2] - r * 0.9, box[1] + r * 0.9),
                         (box[0] + r * 0.9, box[3] - r * 0.9), (box[2] - r * 0.9, box[3] - r * 0.9)]:
            q = 2.6 * S
            d.polygon([(sx, sy - q), (sx + q, sy), (sx, sy + q), (sx - q, sy)], fill=st["line"] + (255,), outline=st["line_lo"] + (255,))
            d.point((sx - q * 0.3, sy - q * 0.3), fill=st["line_hi"] + (255,))
    return out, pad


def put(canvas, piece, x, y, pad=0):
    """Lay a piece (drawn at S) on the 1080p canvas with its top-left at x, y."""
    p = fin(piece)
    canvas.alpha_composite(p, (int(round(x - pad)), int(round(y - pad))))


def bar(w, h, st, frac, colours, ghost=None, slant=None, ticks=0):
    """A health, mana or charge bar: a sunk track, a filled part with a gloss, a paler part for what was just lost."""
    W2, H2 = w * S, h * S
    sl = min(st["slant"], h // 3 + 1 if slant is None else slant) * S if st["slant"] else 0
    track = [(sl, 0), (W2, 0), (W2 - sl, H2), (0, H2)]
    out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.polygon(track, fill=st["track"] + (255,))
    def part(f, top, bot):
        if f <= 0:
            return
        x1 = sl + (W2 - sl) * f
        m = mask_of((W2, H2), [(sl + S, S), (x1 - S, S), (x1 - sl - S, H2 - S), (S, H2 - S)])
        g = vgrad(W2, H2, top, bot)
        g[: max(1, int(H2 * 0.34))] = np.minimum(255, g[: max(1, int(H2 * 0.34))] * 1.0 + 38)
        out.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), (0, 0), m)
    if ghost and ghost > frac:
        part(ghost, (250, 240, 214), (206, 190, 150))
    part(frac, colours[0], colours[1])
    if st.get("tip") and 0.02 < frac < 0.98:
        xt = sl + (W2 - sl) * frac
        d.rectangle([xt - 2 * S, S, xt - S, H2 - S], fill=(255, 255, 255, 190))
    for i in range(1, ticks):
        x = sl + (W2 - sl) * i / ticks
        d.line([(x, S), (x - sl, H2 - S)], fill=st["track"] + (150,), width=S)
    d.line(track + [track[0]], fill=st["rim_edge"] + (255,), width=S)
    return out


def text(d, xy, s, f, fill, anchor="la", shade=(0, 0, 0, 170), spacing=0):
    x, y = xy
    if spacing:
        if anchor[0] == "m":
            x -= (sum(d.textlength(ch, font=f) for ch in s) + spacing * (len(s) - 1)) / 2
            anchor = "l" + anchor[1]
        for ch in s:
            if shade:
                d.text((x + S, y + S), ch, font=f, fill=shade, anchor=anchor)
            d.text((x, y), ch, font=f, fill=fill, anchor=anchor)
            x += d.textlength(ch, font=f) + spacing
        return x
    if shade:
        d.text((x + S, y + S), s, font=f, fill=shade, anchor=anchor)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)
    return x + d.textlength(s, font=f)


# ---------------------------------------------------------------- icons: each a glyph on a tile in its element's colour
ELEMENT = {"plain": ((142, 150, 168), (62, 68, 86)), "fire": ((255, 150, 60), (150, 40, 24)), "ice": ((130, 214, 255), (38, 96, 170)),
           "guard": ((120, 190, 150), (36, 96, 82)), "sig": ((255, 214, 110), (190, 84, 20)), "item": ((224, 120, 150), (120, 36, 70)),
           "lock": ((70, 74, 88), (36, 38, 48)), "earth": ((190, 150, 96), (98, 66, 34))}


def glyph_mask(name, n=256):
    """The white shape of an icon on black, n by n."""
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    k = n / 256.0
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    if name == "strike":                                   # a blade from low left to high right, with a cut of wind
        d.polygon(P([(70, 196), (176, 62), (206, 50), (194, 80), (88, 214)]), fill=255)
        d.polygon(P([(52, 176), (108, 232), (96, 244), (40, 188)]), fill=255)
        d.polygon(P([(44, 214), (70, 240), (52, 250), (34, 232)]), fill=255)
        d.arc(P([(60, 40), (236, 216)]), 200, 262, fill=255, width=int(9 * k))
    elif name == "fireball":
        d.ellipse(P([(96, 104), (212, 220)]), fill=255)
        d.polygon(P([(110, 128), (40, 44), (150, 100)]), fill=255)
        d.polygon(P([(130, 112), (112, 28), (188, 112)]), fill=255)
        d.polygon(P([(100, 150), (28, 112), (120, 120)]), fill=255)
        d.ellipse(P([(128, 138), (184, 194)]), fill=0)
        d.ellipse(P([(138, 148), (174, 184)]), fill=255)
    elif name == "frost":
        d.polygon(P([(128, 20), (160, 110), (128, 236), (96, 110)]), fill=255)
        d.polygon(P([(46, 84), (104, 112), (60, 150)]), fill=255)
        d.polygon(P([(210, 84), (152, 112), (196, 150)]), fill=255)
        d.polygon(P([(64, 196), (104, 160), (110, 200)]), fill=255)
        d.polygon(P([(192, 196), (152, 160), (146, 200)]), fill=255)
        d.line(P([(128, 44), (128, 210)]), fill=0, width=int(5 * k))
    elif name == "guard":
        d.polygon(P([(54, 50), (128, 30), (202, 50), (202, 132), (128, 228), (54, 132)]), fill=255)
        d.polygon(P([(76, 68), (128, 54), (180, 68), (180, 126), (128, 198), (76, 126)]), fill=0)
        d.polygon(P([(120, 62), (136, 62), (136, 190), (128, 202), (120, 190)]), fill=255)
        d.rectangle(P([(82, 104), (174, 120)]), fill=255)
    elif name == "inferno":
        for i in range(8):
            a = i * math.pi / 4
            tip = (128 + 104 * math.cos(a), 128 + 104 * math.sin(a))
            l = (128 + 56 * math.cos(a - 0.42), 128 + 56 * math.sin(a - 0.42))
            r = (128 + 56 * math.cos(a + 0.42), 128 + 56 * math.sin(a + 0.42))
            d.polygon(P([l, tip, r]), fill=255)
        d.ellipse(P([(64, 64), (192, 192)]), fill=255)
        d.ellipse(P([(86, 86), (170, 170)]), fill=0)
        d.polygon(P([(128, 92), (156, 140), (128, 168), (100, 140)]), fill=255)
    elif name == "potion":
        d.rectangle(P([(108, 34), (148, 86)]), fill=255)
        d.rectangle(P([(98, 26), (158, 44)]), fill=255)
        d.ellipse(P([(56, 78), (200, 222)]), fill=255)
        d.ellipse(P([(74, 96), (182, 204)]), fill=0)
        d.chord(P([(74, 96), (182, 204)]), 10, 170, fill=255)
        d.ellipse(P([(92, 112), (116, 136)]), fill=255)
    elif name == "lock":
        d.arc(P([(84, 44), (172, 150)]), 180, 360, fill=255, width=int(20 * k))
        d.rectangle(P([(66, 112), (190, 212)]), fill=255)
        d.ellipse(P([(114, 140), (142, 168)]), fill=0)
        d.rectangle(P([(123, 158), (133, 190)]), fill=0)
    elif name == "claw":
        for dx in (-50, 0, 50):
            d.polygon(P([(96 + dx, 40), (124 + dx, 52), (150 + dx, 214), (136 + dx, 220), (84 + dx, 66)]), fill=255)
    elif name == "arrow":
        d.polygon(P([(40, 216), (176, 80), (150, 54), (222, 34), (202, 106), (176, 80)]), fill=255)
        d.line(P([(40, 216), (178, 78)]), fill=255, width=int(16 * k))
        d.polygon(P([(40, 216), (30, 168), (58, 186)]), fill=255)
        d.polygon(P([(40, 216), (88, 226), (70, 198)]), fill=255)
    elif name == "drop":
        d.polygon(P([(128, 30), (186, 140), (70, 140)]), fill=255)
        d.ellipse(P([(66, 100), (190, 224)]), fill=255)
    elif name == "flame":
        d.polygon(P([(128, 24), (196, 150), (60, 150)]), fill=255)
        d.ellipse(P([(60, 96), (196, 232)]), fill=255)
        d.polygon(P([(128, 120), (160, 190), (96, 190)]), fill=0)
        d.ellipse(P([(96, 160), (160, 224)]), fill=0)
    elif name == "snow":
        for i in range(3):
            a = i * math.pi / 3
            d.line(P([(128 - 96 * math.cos(a), 128 - 96 * math.sin(a)), (128 + 96 * math.cos(a), 128 + 96 * math.sin(a))]), fill=255, width=int(18 * k))
        d.ellipse(P([(104, 104), (152, 152)]), fill=255)
    elif name == "wolf":                                   # a head from the front: ears, a muzzle, slanted eyes
        d.polygon(P([(52, 28), (104, 96), (52, 112)]), fill=255)
        d.polygon(P([(204, 28), (152, 96), (204, 112)]), fill=255)
        d.polygon(P([(44, 96), (212, 96), (212, 152), (172, 200), (152, 232), (104, 232), (84, 200), (44, 152)]), fill=255)
        d.polygon(P([(72, 128), (112, 144), (112, 160), (80, 152)]), fill=0)
        d.polygon(P([(184, 128), (144, 144), (144, 160), (176, 152)]), fill=0)
        d.rectangle(P([(112, 200), (144, 216)]), fill=0)
    elif name == "bear":                                   # a broad head, square ears, a pale muzzle
        d.rectangle(P([(36, 36), (92, 92)]), fill=255)
        d.rectangle(P([(164, 36), (220, 92)]), fill=255)
        d.rectangle(P([(44, 64), (212, 212)]), fill=255)
        d.rectangle(P([(68, 212), (188, 228)]), fill=255)
        d.rectangle(P([(76, 112), (100, 136)]), fill=0)
        d.rectangle(P([(156, 112), (180, 136)]), fill=0)
        d.rectangle(P([(92, 156), (164, 208)]), fill=0)
        d.rectangle(P([(104, 168), (152, 196)]), fill=255)
        d.rectangle(P([(116, 168), (140, 180)]), fill=0)
    elif name == "skull":
        d.rectangle(P([(52, 32), (204, 152)]), fill=255)
        d.rectangle(P([(68, 152), (188, 176)]), fill=255)
        d.rectangle(P([(84, 176), (172, 224)]), fill=255)
        d.rectangle(P([(76, 84), (112, 124)]), fill=0)
        d.rectangle(P([(144, 84), (180, 124)]), fill=0)
        d.polygon(P([(128, 132), (140, 156), (116, 156)]), fill=0)
        for x in (104, 124, 144):
            d.rectangle(P([(x, 188), (x + 6, 224)]), fill=0)
    elif name == "trork":                                  # a heavy brow, ears out to the sides, two tusks up from the jaw
        d.polygon(P([(12, 80), (56, 72), (56, 124)]), fill=255)
        d.polygon(P([(244, 80), (200, 72), (200, 124)]), fill=255)
        d.rectangle(P([(52, 44), (204, 180)]), fill=255)
        d.rectangle(P([(68, 180), (188, 228)]), fill=255)
        d.rectangle(P([(52, 92), (204, 108)]), fill=0)
        d.rectangle(P([(80, 108), (108, 128)]), fill=0)
        d.rectangle(P([(148, 108), (176, 128)]), fill=0)
        d.rectangle(P([(96, 196), (160, 208)]), fill=0)
        for x0 in (72, 160):
            d.polygon(P([(x0 - 6, 204), (x0 + 30, 204), (x0 + 12, 140)]), fill=0)
            d.polygon(P([(x0, 200), (x0 + 24, 200), (x0 + 12, 152)]), fill=255)
    elif name == "mage":                                   # a pointed hat over a small face
        d.polygon(P([(128, 16), (184, 148), (72, 148)]), fill=255)
        d.rectangle(P([(32, 148), (224, 180)]), fill=255)
        d.rectangle(P([(84, 124), (172, 136)]), fill=0)
        d.rectangle(P([(88, 180), (168, 236)]), fill=255)
        d.rectangle(P([(104, 196), (120, 212)]), fill=0)
        d.rectangle(P([(136, 196), (152, 212)]), fill=0)
    elif name == "taunt":
        d.polygon(P([(128, 34), (150, 104), (224, 104), (164, 148), (188, 220), (128, 176), (68, 220), (92, 148), (32, 104), (106, 104)]), fill=255)
    return m


def glyph(name, px, top=(255, 255, 255), bot=(214, 220, 236), edge=(10, 10, 16)):
    """An icon's shape alone, shaded and edged, px across (drawn at S)."""
    n = px * S * 2
    m = glyph_mask(name, n)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    fat = m.filter(ImageFilter.MaxFilter(2 * max(1, n // 40) + 1))
    out.paste(edge + (255,), (0, 0), fat)
    body = Image.fromarray(np.clip(vgrad(n, n, top, bot), 0, 255).astype(np.uint8))
    out.paste(body, (0, 0), m)
    return out.resize((px * S, px * S), Image.LANCZOS)


def icon(name, px, st, element="plain", dim=False):
    """A skill's tile: its element's colour lit from the middle, the glyph on it, a rim in the look's own corner."""
    n = px * S
    hi, lo = ELEMENT[element]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.sqrt((xx - n * 0.42) ** 2 + (yy - n * 0.36) ** 2) / (n * 0.9)
    t = np.clip(r, 0, 1)[..., None]
    tile = np.array(hi, np.float32) * (1 - t) + np.array(lo, np.float32) * t + grain(n, n, 5, 3.0, 1)
    if st["key"] == "native":
        rake = np.clip((xx + yy) / (2.0 * n), 0, 1)[..., None] ** 1.6
        band = (0.5 + 0.5 * np.sin((xx - yy) / (n * 0.11)))[..., None] * 0.16 * rake
        tile = np.array(st["fill_hi"], np.float32) * (1 - rake * 0.86) + np.array(hi, np.float32) * (rake * 0.86) + band * 255
    if dim:
        tile = tile * 0.45 + 30
    tile_im = Image.fromarray(np.clip(tile, 0, 255).astype(np.uint8)).convert("RGBA")
    pts = shape((0, 0, n - 1, n - 1), n * 0.14, st["corner"])
    m = mask_of((n, n), pts)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(tile_im, (0, 0), m)
    g = glyph(name, int(px * 0.78), top=(255, 255, 255) if not dim else (170, 172, 180), bot=(232, 226, 210) if not dim else (120, 122, 130))
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), (0, 0), g.split()[3])
    off = (n - g.width) // 2
    out.alpha_composite(sh, (off + S, off + 2 * S))
    out.alpha_composite(g, (off, off))
    d = ImageDraw.Draw(out)
    if st["key"] == "native":
        d.line(pts + [pts[0]], fill=tuple(int(v * (0.5 if dim else 0.9)) for v in hi) + (255,), width=2 * S)
    else:
        edges(d, pts, (255, 255, 255, 120), (0, 0, 0, 150), S)
    d.line(pts + [pts[0]], fill=st["rim_edge"] + (255,), width=S)
    return out


def badge(label, px, st, tone=None, f=None):
    """A key or a level: a diamond in Forged, a square in Carved, with one or two characters."""
    n = px * S
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    c = n / 2
    if st["badge"] == "key":                                # a key cap: navy, a pale rim, pale characters
        pts = shape((2, 2, n - 3, n - 3), n * 0.26, "round")
        base = tone or (52, 66, 106)
        out.paste(Image.fromarray(np.clip(vgrad(n, n, tuple(min(255, v + 26) for v in base), tuple(int(v * 0.7) for v in base)), 0, 255).astype(np.uint8)),
                  (0, 0), mask_of((n, n), pts))
        d.line(pts + [pts[0]], fill=(tone and tuple(min(255, v + 60) for v in tone) or st["line_hi"]) + (255,), width=S)
        d.text((c, c + S * 0.2), label, font=f or font("ExtraBold", px * 0.5), fill=(240, 244, 255, 255), anchor="mm")
        return out
    pts = [(c, 1), (n - 2, c), (c, n - 2), (1, c)] if st["badge"] == "diamond" else shape((2, 2, n - 3, n - 3), n * 0.16, "step")
    base = tone or st["line"]
    m = mask_of((n, n), pts)
    g = vgrad(n, n, tuple(min(255, v + 40) for v in base), tuple(int(v * 0.62) for v in base))
    out.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), (0, 0), m)
    edges(d, pts, (255, 255, 255, 150), (0, 0, 0, 160), S)
    d.line(pts + [pts[0]], fill=(16, 14, 10, 255), width=S)
    f = f or font("ExtraBold", px * (0.44 if st["badge"] == "diamond" else 0.56))
    d.text((c, c + S * 0.2), label, font=f, fill=(24, 18, 10, 255), anchor="mm")
    return out


def token(name, w, h, st, side, number=None, now=False, done=False, kind=None):
    """A unit's place in the turn order: its head in a pennant, its side's colour on the rim."""
    W2, H2 = w * S, h * S
    kind = kind or KINDS.get(name)
    tone = st["accent"] if now else (st["ally"] if side == 0 else st["enemy"])
    pts = [(0, 0), (W2 - 1, 0), (W2 - 1, H2 * 0.74), (W2 / 2, H2 - 1), (0, H2 * 0.74)]
    m = mask_of((W2, H2), pts)
    out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    back = vgrad(W2, H2, tuple(int(v * 0.62) for v in tone), tuple(int(v * 0.22) for v in tone))
    out.paste(Image.fromarray(np.clip(back, 0, 255).astype(np.uint8)), (0, 0), m)
    if kind:
        g = glyph(kind, int(w * 0.66), top=(240, 244, 255), bot=(196, 206, 240))
        out.alpha_composite(g, ((W2 - g.width) // 2, int(H2 * 0.36) - g.height // 2))
    else:
        head = Image.open(OUT + "p_" + name + ".png").convert("RGBA").resize((W2, W2), Image.LANCZOS)
        hm = ImageChops.multiply(head.split()[3], m.crop((0, 0, W2, W2)))
        out.paste(head, (0, int(H2 * 0.02)), hm)
    if done:
        out = Image.eval(out, lambda v: v)                       # (kept: units that have acted stay in the rail)
        veil = Image.new("RGBA", (W2, H2), (10, 10, 16, 255))
        out.paste(veil, (0, 0), m.point(lambda v: v * 96 // 255))
    d = ImageDraw.Draw(out)
    rimw = (4 if now else 3) * S
    d.line(pts + [pts[0]], fill=tone + (255,), width=rimw, joint="curve")
    d.line(pts + [pts[0]], fill=st["rim_edge"] + (255,), width=S)
    return out


def kit_sheet(st):
    """Every piece on one sheet, to look the kit over."""
    sheet = Image.new("RGBA", (1500, 560), (88, 132, 84, 255))
    p, pad = panel(420, 150, st, c=12, rim=6)
    put(sheet, p, 30, 30, pad)
    p, pad = panel(300, 70, st, c=10, rim=5, tone=st["accent"], glow=st["accent"])
    put(sheet, p, 480, 30, pad)
    p, pad = panel(220, 50, st, c=8, rim=4, tone=st["enemy"])
    put(sheet, p, 480, 130, pad)
    put(sheet, bar(260, 20, st, 0.65, st["hp"], ghost=0.85), 820, 34)
    put(sheet, bar(260, 12, st, 0.31, st["mp"]), 820, 62)
    put(sheet, bar(260, 10, st, 0.9, st["sig"], ticks=5), 820, 82)
    x = 30
    for name, el in [("strike", "plain"), ("fireball", "fire"), ("frost", "ice"), ("guard", "guard"), ("inferno", "sig"),
                     ("potion", "item"), ("lock", "lock"), ("claw", "earth")]:
        put(sheet, icon(name, 84, st, el, dim=(name == "lock")), x, 210)
        put(sheet, badge(str(1 + (x - 30) // 100), 30, st), x - 8, 200)
        x += 100
    x = 30
    for i, (name, side) in enumerate([("goblin", 1), ("you", 0), ("boar", 1), ("kira", 0), ("wolf", 1), ("bear", 0), ("owl", 0)]):
        now = i == 1
        w, h = (92, 118) if now else (70, 90)
        put(sheet, token(name, w, h, st, side, now=now, done=(i == 0)), x, 330)
        x += w + 12
    x = 860
    for g in ("drop", "flame", "snow", "taunt", "arrow", "strike"):
        put(sheet, glyph(g, 40), x, 220)
        x += 52
    put(sheet, badge("3", 34, st, tone=st["enemy"]), 860, 290)
    put(sheet, badge("12", 34, st), 904, 290)
    return sheet


if __name__ == "__main__":
    for key, st in LOOKS.items():
        title_font(st)
        kit_sheet(st).convert("RGB").save(OUT + "kit_%s.png" % key)
        print("kit", key)
