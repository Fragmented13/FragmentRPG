"""Look A, thinned (Dec 21, 2026): the interface kit's panels, plates, marks, pips, keys and numbers to the art pass's rules
(docs/design/art-pass.md, look 5). What stays from Hewn: corners cut in block steps, gilt words, cloth pennants, painted
pictures, one light from the upper left, flat hard shadows. What goes: the stone rim five px wide, the gold inlay on every
panel, the lattice, the wide soft shadows. A panel is now a flat slate field in the game's own two blues (#151f2b, its
header #1f3450) inside an edge of three px, and gold is kept for one thing on the screen at a time: what acts, or what is
picked.

Everything is drawn at S = 2 (hud3.S), as every kit piece is, on whole pixels, so that steps stay steps. A piece whose size
changes is a 9-slice source: a small square whose corners hold the whole cut (its border in kit.json counts the pad).
kit3.py takes pieces() from here into the kit; python3 thin5.py draws them all on one sheet (out/p3/thin5.png).

Since the interface is drawn at 70% (Dec 25, tools/zoom.py) a frame is painted anew for that, not shrunk: frames() are in the client's own units (info "true"), so that
every line of them is a whole pixel: a dark line of 2 px, a light one of 1, a rim of 2 or 3, a dark one of 1, at S = 2. The rest is painted at its old size and brought down.
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

S = 2
OUT = "/home/claude/render/out/p3/"
NUNITO = "/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-ExtraBold.ttf"         # the game's own face, OFL
CARDO = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"

EDGE = (6, 9, 16)
FIELD, FIELD_LO = (25, 36, 51), (16, 24, 35)            # round the game's #151f2b
HEAD, HEAD_LO = (36, 60, 92), (27, 45, 70)              # round its header's #1f3450
RIM, RIM_HI, RIM_LO = (76, 92, 122), (128, 146, 180), (44, 56, 80)
GOLD, GOLD_HI, GOLD_LO = (226, 172, 74), (255, 236, 166), (134, 84, 26)
FOE, FOE_HI, FOE_LO = (186, 52, 54), (246, 122, 108), (92, 20, 30)
ALLY, ALLY_HI, ALLY_LO = (62, 138, 196), (142, 206, 244), (22, 62, 104)
EMBER, EMBER_HI, EMBER_LO = (238, 112, 34), (255, 206, 110), (128, 34, 14)
TONES = {None: (RIM, RIM_HI, RIM_LO), "gold": (GOLD, GOLD_HI, GOLD_LO), "foe": (FOE, FOE_HI, FOE_LO), "ally": (ALLY, ALLY_HI, ALLY_LO), "ember": (EMBER, EMBER_HI, EMBER_LO), "bone": ((226, 218, 200), (255, 252, 240), (142, 132, 116))}


def steps(x0, y0, x1, y1, c, n=2):
    """A box whose corners are cut in n block steps, c px deep in all (whole pixels; x1 and y1 are inside it)."""
    k = max(1, c // n)
    tl = []
    for i in range(n):
        tl += [(x0 + i * k, y0 + (n - i) * k), (x0 + (i + 1) * k, y0 + (n - i) * k)]
    tl.append((x0 + n * k, y0))
    # tl runs from the left side's end to the top side's start; the other three are its mirrors
    tr = [(x1 - (x - x0), y) for x, y in tl][::-1]
    br = [(x1 - (x - x0), y1 - (y - y0)) for x, y in tl]
    bl = [(x, y1 - (y - y0)) for x, y in tl][::-1]
    return tl + tr + br + bl


def mask(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def wash(size, top, bot, y0=0, y1=None):
    w, h = size
    y1 = h if y1 is None else y1
    t = np.clip((np.arange(h, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    a = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    return Image.fromarray(np.repeat(a, w, axis=1).astype(np.uint8), "RGB")


def pad_of(im, pad):
    im.info["pad"] = pad
    return im


def slab(w, h, tone=None, c=6, rim=2, pad=6, glow=0, field=(FIELD, FIELD_LO), alpha=242, throw=(2, 3), drop=0.50, inner=True):
    """A thin panel w by h units: a dark line, a rim lit from above, a dark line, a flat field; a hard shadow down and to
    the right. tone: whose it is, or gold for the one in use, which may glow."""
    W, H = (w + 2 * pad) * S, (h + 2 * pad) * S
    o = pad * S
    box = lambda i: (o + i, o + i, o + w * S - 1 - i, o + h * S - 1 - i)
    cut = lambda i: steps(*box(int(i)), int(c * S))     # the same cut at every depth: a rim is then as thick round a corner
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m0 = mask((W, H), cut(0))
    if glow:
        g = m0.filter(ImageFilter.MaxFilter(2 * int(round(glow * 0.45)) * S // 2 * 2 + 1)).filter(ImageFilter.GaussianBlur(glow * S * 0.5))
        lay = Image.new("RGBA", (W, H), TONES[tone][0] + (0,))
        lay.putalpha(g.point(lambda v: int(v * 0.78)))
        out = Image.alpha_composite(out, lay)
    if throw:
        sh = ImageChops.offset(m0, int(throw[0] * S), int(throw[1] * S))
        d = Image.new("RGBA", (W, H), (3, 4, 10, 0))
        d.putalpha(sh.point(lambda v: int(v * drop)))
        out = Image.alpha_composite(out, d)
    body, hi, lo = TONES[tone]
    out.paste(EDGE + (255,), (0, 0), m0)
    out.paste(wash((W, H), hi, lo, o, o + h * S), (0, 0), mask((W, H), cut(S)))
    out.paste(wash((W, H), tuple(min(255, int(v * 1.12)) for v in body), tuple(int(v * 0.72) for v in body), o, o + h * S), (0, 0), mask((W, H), cut(S + S // 2)))
    if inner:
        out.paste(EDGE + (255,), (0, 0), mask((W, H), cut(S + rim * S)))
    hole = mask((W, H), cut(S + rim * S + (S // 2 if inner else 0)))
    f = wash((W, H), field[0], field[1], o, o + h * S).convert("RGBA")
    f.putalpha(hole.point(lambda v: v * alpha // 255))
    clear = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out = Image.composite(clear, out, hole)
    return pad_of(Image.alpha_composite(out, f), pad)


def fill(w, h, top, bot, alpha=255, c=0, edge=None, foot=None, head=None):
    """A flat piece with no rim: a header strip, a row, a pill's ground. foot, head: a line along its foot or its head."""
    W, H = w * S, h * S
    im = wash((W, H), top, bot).convert("RGBA")
    m = mask((W, H), steps(0, 0, W - 1, H - 1, c * S) if c else [(0, 0), (W, 0), (W, H), (0, H)])
    im.putalpha(m.point(lambda v: v * alpha // 255))
    d = ImageDraw.Draw(im)
    if foot:
        d.rectangle([0, H - S, W, H], fill=foot + (alpha,))
    if head:
        d.rectangle([0, 0, W, S - 1], fill=head + (alpha,))
    if edge:
        p = steps(0, 0, W - 1, H - 1, c * S) if c else [(0, 0), (W - 1, 0), (W - 1, H - 1), (0, H - 1)]
        d.line(p + [p[0]], fill=edge + (255,), width=S)
    return im


def lip(w, h, c=6, tone=None, rim=2, shade=True):
    """What lies over a picture: a thin rim whose stepped corners are filled in, so that a square picture under it ends at
    the steps, and the shade the rim throws on the picture's upper and left sides. Its middle is empty."""
    W, H = w * S, h * S
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    outer = mask((W, H), steps(0, 0, W - 1, H - 1, c * S))
    k = int(S + rim * S)
    inner = mask((W, H), steps(k, k, W - 1 - k, H - 1 - k, c * S))
    ring = ImageChops.subtract(outer, inner)
    if shade:
        sh = ImageChops.subtract(inner, ImageChops.offset(inner, 3 * S, 4 * S)).filter(ImageFilter.GaussianBlur(1.5 * S))
        d = Image.new("RGBA", (W, H), (4, 5, 12, 0))
        d.putalpha(ImageChops.multiply(sh, inner).point(lambda v: int(v * 0.62)))
        out = Image.alpha_composite(out, d)
    body, hi, lo = TONES[tone]
    out.paste(EDGE + (255,), (0, 0), ring)
    r1 = ImageChops.subtract(mask((W, H), steps(S, S, W - 1 - S, H - 1 - S, c * S)), mask((W, H), steps(k - S // 2, k - S // 2, W - 1 - k + S // 2, H - 1 - k + S // 2, c * S)))
    out.paste(wash((W, H), hi, lo), (0, 0), r1)
    r2 = ImageChops.subtract(mask((W, H), steps(S + S // 2, S + S // 2, W - 1 - S - S // 2, H - 1 - S - S // 2, c * S)), mask((W, H), steps(k - S // 2, k - S // 2, W - 1 - k + S // 2, H - 1 - k + S // 2, c * S)))
    out.paste(wash((W, H), tuple(min(255, int(v * 1.1)) for v in body), tuple(int(v * 0.72) for v in body)), (0, 0), r2)
    return out


# ------------------------------------------------------------------------------------------------- keys, pips, small marks
def face(px, ttf=NUNITO):
    return ImageFont.truetype(ttf, int(round(px * S)))


def key(label, w=28, h=28, on=False, off=False, c=4, foot=4, share=0.62):
    """A key cap: slate with a pale letter, its lower side thick; gold for the one that is picked. c: how deep its corners are cut; foot: how thick it is below; share: of its height its letter takes."""
    W, H = w * S, h * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = mask((W, H), steps(0, 0, W - 1, H - 1, c * S))
    top, low, side, ink = ((250, 214, 118), (214, 154, 54), (120, 74, 20), (38, 24, 8)) if on else ((92, 98, 110), (66, 71, 82), (34, 38, 46), (178, 184, 196)) if off \
        else ((92, 110, 146), (62, 76, 108), (30, 40, 62), (246, 244, 236))
    im.paste(EDGE + (255,), (0, 0), m)
    im.paste(side + (255,), (0, 0), mask((W, H), steps(S, S, W - 1 - S, H - 1 - S, (c - 1) * S)))
    im.paste(wash((W, H), top, low), (0, 0), mask((W, H), steps(S, S, W - 1 - S, H - 1 - foot * S, (c - 1) * S)))
    d = ImageDraw.Draw(im)
    d.line([(c * S, S + S // 2), (W - 1 - c * S, S + S // 2)], fill=tuple(min(255, v + 46) for v in top) + (255,), width=S // 2 or 1)
    f = face(h * share if len(label) < 2 else h * 0.44)
    d.text((W / 2, (H - (foot - 1) * S) / 2 + S * 0.4), label, font=f, fill=ink + (255,), anchor="mm")
    return im


def diamond(px, fill_, hi, lo, edge=EDGE, hollow=False, glow=None):
    """A pip: a square stone set on its corner, cut in steps."""
    n = px * S
    pad = 5 * S if glow else 0
    im = Image.new("RGBA", (n + 2 * pad, n + 2 * pad), (0, 0, 0, 0))
    c = pad + n / 2
    D = lambda r: [(c, c - r), (c + r, c), (c, c + r), (c - r, c)]
    if glow:
        g = mask(im.size, D(n / 2 + S)).filter(ImageFilter.GaussianBlur(2.2 * S))
        lay = Image.new("RGBA", im.size, glow + (0,))
        lay.putalpha(g)
        im = Image.alpha_composite(im, lay)
    d = ImageDraw.Draw(im)
    d.polygon(D(n / 2 - 0.5), fill=edge + (255,))
    r = n / 2 - 0.5 - 1.4 * S
    d.polygon(D(r), fill=lo + (255,))
    d.polygon([(c, c - r), (c + r, c), (c - r, c)], fill=hi + (255,))
    r2 = r - 1.5 * S
    if hollow:
        d.polygon(D(r2 + S * 0.4), fill=(14, 20, 30, 255))
    else:
        d.polygon(D(r2), fill=fill_ + (255,))
        d.polygon([(c - r2 * 0.5, c - r2 * 0.1), (c, c - r2 * 0.6), (c + r2 * 0.16, c - r2 * 0.42), (c - r2 * 0.34, c + r2 * 0.06)], fill=tuple(min(255, v + 70) for v in fill_) + (255,))
    return pad_of(im, pad // S) if glow else im


def poly_mark(w, h, polys, top, bot, edge=EDGE, fat=1.5):
    """A small flat mark from polygons in units: a dark edge round it, one wash down it."""
    k = 4
    W, H = w * S * k, h * S * k
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for p in polys:
        sub = p[0] == "-"
        pts = [(x * S * k, y * S * k) for x, y in (p[1:] if sub else p)]
        d.polygon(pts, fill=0 if sub else 255)
    m = m.resize((w * S, h * S), Image.LANCZOS)
    fatm = m.filter(ImageFilter.MaxFilter(2 * int(round(fat * S)) + 1))
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    im.paste(edge + (235,), (0, 0), fatm)
    im.paste(wash((w * S, h * S), top, bot), (0, 0), m)
    return im


def arrow_right(w=40, h=28):
    """'Becomes': a gold arrow."""
    a, b = h * 0.32, h * 0.68
    return poly_mark(w, h, [[(3, a), (w * 0.52, a), (w * 0.52, 3), (w - 4, h / 2), (w * 0.52, h - 3), (w * 0.52, b), (3, b)]], GOLD_HI, GOLD)


def arrow_down(w=36, h=24):
    return poly_mark(w, h, [[(w * 0.34, 3), (w * 0.66, 3), (w * 0.66, h * 0.44), (w - 4, h * 0.44), (w / 2, h - 3), (4, h * 0.44), (w * 0.34, h * 0.44)]], GOLD_HI, GOLD)


# whom a shown move reaches, where it is not one of us: every one, the front rank, the back rank, its own side
def aim(kind, w=30, h=30):
    RED, DIMM = ((255, 170, 150), (222, 62, 54)), ((120, 128, 146), (84, 92, 112))
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def man(cx, base, k, tones):
        p = poly_mark(w, h, [[(cx - 3.0 * k, base - 10.2 * k), (cx + 3.0 * k, base - 10.2 * k), (cx + 3.0 * k, base - 5.2 * k), (cx - 3.0 * k, base - 5.2 * k)],
                             [(cx - 4.6 * k, base - 4.4 * k), (cx + 4.6 * k, base - 4.4 * k), (cx + 4.6 * k, base), (cx - 4.6 * k, base)]], *tones, fat=1.0)
        im.alpha_composite(p)
    if kind == "all":
        for cx, b in ((8.5, 15), (21.5, 15), (8.5, 28), (21.5, 28)):
            man(cx, b, 0.98, RED)
    elif kind in ("front", "back"):
        f, b = (RED, DIMM) if kind == "front" else (DIMM, RED)
        for cx, y, t in ((8.5, 15, b), (8.5, 28, b), (21.5, 15, f), (21.5, 28, f)):       # we stand at the left, our front rank nearer them
            man(cx, y, 0.98, t)
    else:                                                                                # its own side: an arrow up
        im = poly_mark(w, h, [[(w / 2, 4), (w - 5, h * 0.52), (w * 0.64, h * 0.52), (w * 0.64, h - 4), (w * 0.36, h - 4), (w * 0.36, h * 0.52), (5, h * 0.52)]], (190, 244, 170), (74, 170, 80))
    return im


# whom a move of ours reaches, beside its words on the card: figures in two rows as they stand on the screen (their front row at the left)
def reach(kind, w=24, h=24):
    RED, BLUE_, DIMM = ((255, 176, 156), (224, 64, 56)), ((178, 222, 255), (64, 136, 214)), ((104, 114, 136), (70, 80, 100))
    GREEN_ = ((206, 248, 186), (88, 186, 92))
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def man(cx, base, k, tones):
        pt = lambda *xy: [(cx + x * k, base - y * k) for x, y in xy]                  # a square head, shoulders, arms that end above the feet
        p = poly_mark(w, h, [pt((-2.5, 11.6), (2.5, 11.6), (2.5, 7.4), (-2.5, 7.4)),
                             pt((-4.3, 6.7), (4.3, 6.7), (4.3, 2.4), (2.6, 2.4), (2.6, 0), (-2.6, 0), (-2.6, 2.4), (-4.3, 2.4))], *tones, fat=0.9)
        im.alpha_composite(p)
    four = ((6.6, 11.6), (6.6, 22.4), (17.4, 11.6), (17.4, 22.4))
    lit = {"all": (1, 1, 1, 1), "front": (1, 1, 0, 0), "back": (0, 0, 1, 1), "row": (1, 1, 0, 0), "friends": (1, 1, 1, 1)}
    if kind in lit:
        for (cx, b), on in zip(four, lit[kind]):
            man(cx, b, 0.78, (GREEN_ if kind == "friends" else RED) if on else DIMM)
    elif kind == "line":
        man(6.6, 18.0, 1.0, RED)
        man(17.6, 18.0, 1.0, RED)
    else:
        man(12, 22.2, 1.66, {"one": RED, "friend": GREEN_, "self": ((255, 236, 170), (226, 166, 62))}[kind])
    return im


def ring_face(n, tone):
    """The round lip over a small picture of one of us: a gold or blue ring, its outside empty."""
    k = 4
    W = n * S * k
    m = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([0, 0, W - 1, W - 1], fill=255)
    out = m.resize((n * S, n * S), Image.LANCZOS)
    d.ellipse([3 * S * k, 3 * S * k, W - 1 - 3 * S * k, W - 1 - 3 * S * k], fill=0)
    ring = m.resize((n * S, n * S), Image.LANCZOS)
    im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    im.paste(EDGE + (255,), (0, 0), ring)
    m2 = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m2)
    d.ellipse([S * k, S * k, W - 1 - S * k, W - 1 - S * k], fill=255)
    d.ellipse([2.4 * S * k, 2.4 * S * k, W - 1 - 2.4 * S * k, W - 1 - 2.4 * S * k], fill=0)
    body, hi, lo = TONES[tone]
    im.paste(wash(im.size, hi, lo), (0, 0), m2.resize((n * S, n * S), Image.LANCZOS))
    return im, out


# ---------------------------------------------------------------------------------------------------------------- numbers
NUM = {"Hit": ((255, 255, 250), (255, 226, 176), (34, 14, 10)), "Crit": ((255, 250, 200), (255, 176, 40), (66, 18, 4)), "Heal": ((236, 255, 214), (116, 220, 96), (8, 38, 14)),
       "Hurt": ((255, 226, 214), (255, 92, 74), (52, 6, 10)), "Shield": ((236, 250, 255), (120, 196, 250), (8, 24, 58))}


def glyphs(word, px, tone, spacing=0.0, outline=3.0, ttf=NUNITO, drop=3):
    """Letters as the numbers over a body are cut: heavy, one wash from pale to its colour, a dark edge all round, and a
    hard shadow. px: the letters' height as set (units)."""
    top, bot, edge = NUM[tone] if isinstance(tone, str) else tone
    f = face(px, ttf)
    d0 = ImageDraw.Draw(Image.new("L", (4, 4)))
    gap = spacing * S
    w = int(sum(d0.textlength(ch, font=f) for ch in word) + gap * (len(word) - 1))
    o = int(math.ceil(outline * S))
    W, H = w + 2 * o + 4 * S, int(px * S * 1.42) + 2 * o
    m, fat = Image.new("L", (W, H), 0), Image.new("L", (W, H), 0)
    md, fd = ImageDraw.Draw(m), ImageDraw.Draw(fat)
    x, y = o + S, o
    for ch in word:
        md.text((x, y), ch, font=f, fill=255)
        fd.text((x, y), ch, font=f, fill=255, stroke_width=o)
        x += d0.textlength(ch, font=f) + gap
    im = Image.new("RGBA", (W, H + drop * S), (0, 0, 0, 0))
    big = lambda a: ImageChops.offset(Image.new("L", im.size, 0), 0) if a is None else a
    F, M = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
    F.paste(fat, (0, 0))
    M.paste(m, (0, 0))
    im.paste((2, 3, 8, 150), (0, 0), ImageChops.offset(F, S, drop * S))
    im.paste(edge + (255,), (0, 0), F)
    bb = M.getbbox()
    im.paste(wash(im.size, top, bot, bb[1], bb[3]), (0, 0), M)
    box = im.getbbox()
    x0, y0 = box[0] // 2 * 2, box[1] // 2 * 2
    return im.crop((x0, y0, x0 + (box[2] - x0 + 1) // 2 * 2, y0 + (box[3] - y0 + 1) // 2 * 2))


DIGIT_OUT = 3                                            # the dark edge round a digit, units: two digits side by side share it
SIGNS = {"-": "Minus", "+": "Plus", "!": "Bang"}


def digits(px, tone, ttf=NUNITO):
    """0 to 9 and the signs, one picture each, all of one height so that they stand on one line. A digit's own width is its
    picture's less twice DIGIT_OUT: laid that far apart, their edges run together."""
    top, bot, edge = NUM[tone]
    f = face(px, ttf)
    o = DIGIT_OUT * S
    up, down = f.getbbox("8", anchor="ls")[1], f.getbbox("8", anchor="ls")[3]
    H = down - up + 2 * o + 3 * S
    H += H % 2
    out = {}
    for ch in "0123456789-+!":
        adv = int(math.ceil(f.getlength(ch)))
        W = adv + 2 * o
        W += W % 2
        m, fat = Image.new("L", (W, H), 0), Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).text((o, o - up), ch, font=f, fill=255, anchor="ls")
        ImageDraw.Draw(fat).text((o, o - up), ch, font=f, fill=255, anchor="ls", stroke_width=o - 1)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        im.paste((2, 3, 8, 150), (0, 0), ImageChops.offset(fat, S // 2, 2 * S))
        im.paste(edge + (255,), (0, 0), fat)
        im.paste(wash((W, H), top, bot, o, o + down - up), (0, 0), m)
        out[SIGNS.get(ch, ch)] = im
    return out


# ------------------------------------------------------------------------------------------------ light behind the moment
def halo(n=480, k=9, frames=24, per=6, tone=(255, 214, 120)):
    """A wheel of light turning slowly behind the evolution's pictures: a sheet of frames that comes round to its start
    after one ray's step, so the loop has no seam."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2
    r = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (n / 2)
    a = np.arctan2(yy - c, xx - c)
    rows = (frames + per - 1) // per
    sheet = Image.new("RGBA", (n * per, n * rows), (0, 0, 0, 0))
    for i in range(frames):
        t = i / frames * 2 * math.pi / k
        w = 0.5 + 0.5 * np.cos((a - t) * k)
        w2 = 0.5 + 0.5 * np.cos((a - t) * 3 * k + 1.1)
        ray = np.clip((w - 0.52) * 9, 0, 1) * 0.62 + np.clip((w2 - 0.80) * 9, 0, 1) * 0.26
        fall = np.clip(1.04 - r, 0, 1) ** 1.9 * np.clip((r - 0.10) * 4, 0, 1)            # gone before the frame ends: a ray has no cut foot
        al = np.round(np.clip(ray * fall, 0, 1) * 24) / 24
        im = np.zeros((n, n, 4), np.uint8)
        im[..., :3] = tone
        im[..., 3] = (al * 170).astype(np.uint8)
        sheet.paste(Image.fromarray(im, "RGBA"), ((i % per) * n, (i // per) * n))
    return sheet


def stud(w=40, h=11):
    """The one ornament a large panel keeps: a gold stone set in the middle of its upper edge."""
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in ((0, 0, w * S - 1, 6 * S), (11 * S, 5 * S, (w - 11) * S - 1, h * S - 1)):
        d.rectangle([x0, y0, x1, y1], fill=EDGE + (255,))
        im.paste(wash((x1 - x0 + 1 - 2 * S, y1 - y0 + 1 - 2 * S), GOLD_HI, GOLD_LO), (x0 + S, y0 + S))
        d.rectangle([x0 + S + S // 2, y0 + S + S, x1 - S - S // 2, y1 - S - S // 2], fill=GOLD + (255,))
    return im


def disc(n, top, bot, rim, notches=0):
    k = 4
    W = n * S * k
    layers = []
    for r, c in ((W / 2 - 1, None), (W / 2 - 1.4 * S * k, None), (W / 2 - 3.4 * S * k, None)):
        m = Image.new("L", (W, W), 0)
        ImageDraw.Draw(m).ellipse([W / 2 - r, W / 2 - r, W / 2 + r, W / 2 + r], fill=255)
        layers.append(m.resize((n * S, n * S), Image.LANCZOS))
    im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    im.paste(EDGE + (255,), (0, 0), layers[0])
    im.paste(wash(im.size, tuple(min(255, v + 60) for v in rim), tuple(int(v * 0.6) for v in rim)), (0, 0), layers[1])
    im.paste(wash(im.size, top, bot), (0, 0), layers[2])
    d = ImageDraw.Draw(im)
    c = n * S / 2
    for i in range(notches):
        a = 2 * math.pi * i / notches - math.pi / 2
        r0, r1 = c - 3.0 * S, c - 1.6 * S
        d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + r1 * math.cos(a), c + r1 * math.sin(a))], fill=EDGE + (255,), width=S)
    return im


def seal(n=48):
    """What closes a spell that has evolved in this run: a gold seal with a star cut in it."""
    im = disc(n, (246, 204, 104), (188, 126, 42), GOLD, notches=16)
    c = n / 2
    star = []
    for i in range(10):
        a = math.pi * i / 5 - math.pi / 2
        r = n * 0.30 if i % 2 == 0 else n * 0.13
        star.append((c + r * math.cos(a), c + r * math.sin(a)))
    im.alpha_composite(poly_mark(n, n, [star], (120, 72, 18), (84, 46, 10), edge=(255, 232, 160), fat=0.5))
    return im


def coin(n=28):
    im = disc(n, (255, 222, 120), (214, 150, 48), GOLD)
    c = n / 2
    im.alpha_composite(poly_mark(n, n, [[(c, c - 7), (c + 5, c), (c, c + 7), (c - 5, c)]], (150, 92, 24), (112, 64, 14), edge=(255, 240, 180), fat=0.4))
    return im


def food(n=28):
    """A loaf."""
    im = poly_mark(n, n, [[(3, 17), (4, 11), (8, 7), (14, 5.5), (20, 7), (24, 11), (25, 17), (23, 22), (5, 22)]], (244, 190, 110), (170, 100, 44), fat=1.4)
    for x in (9.0, 14.0, 19.0):
        im.alpha_composite(poly_mark(n, n, [[(x - 1.6, 9.5), (x + 0.4, 9.0), (x + 2.0, 14.0), (x, 14.6)]], (255, 232, 180), (250, 214, 150), edge=(140, 80, 34), fat=0.3))
    return im


def flask(n=28):
    im = poly_mark(n, n, [[(11, 3), (17, 3), (17, 10), (23, 18), (22, 24), (6, 24), (5, 18), (11, 10)]], (214, 236, 246), (150, 190, 214), fat=1.4)
    im.alpha_composite(poly_mark(n, n, [[(8, 16.5), (20, 16.5), (21, 19), (20.4, 22.4), (7.6, 22.4), (7, 19)]], (255, 124, 116), (196, 40, 62), edge=(120, 20, 40), fat=0.3))
    im.alpha_composite(poly_mark(n, n, [[(10.4, 1.6), (17.6, 1.6), (17.6, 4.6), (10.4, 4.6)]], (196, 140, 80), (138, 88, 44), fat=0.8))
    return im


def incoming(n=18):
    """What is coming at one of us: a red point turned toward the plate."""
    return poly_mark(n, n, [[(2, n / 2), (9, 2.4), (9, 6.2), (n - 2, 6.2), (n - 2, n - 6.2), (9, n - 6.2), (9, n - 2.4)]], (255, 170, 150), (222, 62, 54), fat=1.0)


def good(n=24):
    """Good against it: an arrow up, green."""
    return poly_mark(n, n, [[(n / 2, 2.6), (n - 2.8, n * 0.52), (n * 0.68, n * 0.52), (n * 0.68, n - 3), (n * 0.32, n - 3), (n * 0.32, n * 0.52), (2.8, n * 0.52)]], (196, 255, 150), (74, 190, 72), fat=1.3)


def bad(n=24):
    """Poor against it: an arrow down, grey red."""
    return poly_mark(n, n, [[(n / 2, n - 2.6), (n - 2.8, n * 0.48), (n * 0.68, n * 0.48), (n * 0.68, 3), (n * 0.32, 3), (n * 0.32, n * 0.48), (2.8, n * 0.48)]], (255, 176, 160), (196, 72, 62), fat=1.3)


def drop(n=20):
    """A drop of mana, for a cost."""
    im = poly_mark(n, n, [[(n / 2, 1.8), (n * 0.80, n * 0.50), (n * 0.84, n * 0.70), (n * 0.68, n - 2.4), (n * 0.32, n - 2.4), (n * 0.16, n * 0.70), (n * 0.20, n * 0.50)]], (170, 222, 255), (52, 122, 230), fat=1.1)
    im.alpha_composite(poly_mark(n, n, [[(n * 0.34, n * 0.56), (n * 0.46, n * 0.48), (n * 0.44, n * 0.74), (n * 0.32, n * 0.72)]], (255, 255, 255), (210, 236, 255), edge=(120, 180, 250), fat=0.6))
    return im


def slot(w=44, h=44):
    """The picked cell's frame: a gold ring and the light round it, its middle empty."""
    return slab(w, h, "gold", c=6, rim=2, pad=9, glow=7, alpha=0, throw=None)


def cell_veil(st_shape):
    """The dark over a move that cannot be used, in a cell's own shape: dark enough to say so from across a room."""
    n, _pts, cm = st_shape
    v = Image.new("RGBA", (n, n), (5, 7, 12, 0))
    v.putalpha(cm.point(lambda x: x * 176 // 255))
    return v


def frames():
    """The frames, which hold their corners whatever is drawn out between them, in the client's own units: name: (image at S, its border)."""
    line = dict(c=4, rim=1.5, pad=4, throw=(1.5, 2))
    gold = dict(c=4, rim=2, pad=9, glow=7, throw=(1.5, 2))
    o = {"Slab": (slab(32, 32, **line), 9), "SlabGold": (slab(34, 34, "gold", **gold), 9), "SlabFoe": (slab(30, 28, "foe", field=((56, 24, 32), (32, 13, 20)), **line), 8),
         "SlabFoeOn": (slab(34, 30, "gold", field=((66, 28, 36), (38, 15, 22)), **gold), 9), "SlabAlly": (slab(30, 30, "ally", **line), 8),
         "SlabDim": (slab(32, 32, field=((20, 25, 33), (13, 17, 24)), alpha=236, **line), 9), "Head": (fill(18, 18, HEAD, HEAD_LO, foot=(58, 86, 124)), 4),
         "Pill": (fill(18, 18, (13, 18, 27), (9, 13, 20), alpha=206, c=3), 5), "PillWarn": (slab(28, 24, "ember", c=4, rim=1.5, pad=3, throw=(1.5, 2), field=((62, 22, 12), (36, 11, 8)), alpha=238), 8),
         "Lip": (lip(30, 30, c=4, rim=1.5), 9), "LipGold": (lip(30, 30, c=4, tone="gold", rim=2), 9), "LipBone": (lip(30, 30, c=4, tone="bone", rim=2), 9), "SlotOn": (slot(), 10)}
    for im, _border in o.values():
        im.info["true"] = True
    return o


def keys():
    """The keys, in the client's own units: a number is no smaller than the letters round it."""
    o = {}
    for n in range(1, 10):
        for name, how in (("Key_%d", {}), ("KeyOn_%d", {"on": True}), ("KeyOff_%d", {"off": True})):
            o[name % n] = (key(str(n), 21, 21, c=3, foot=3, share=0.68, **how), 0)
            o[name % n][0].info["true"] = True
    o["KeyF"] = (key("F", 24, 24, c=3, foot=3, share=0.66), 0)
    o["KeyF"][0].info["true"] = True
    return o


def smalls():
    """What stands beside a number in a fight, in the client's own units: whom a move reaches, what it costs, good or poor against it, what comes at one of us, the great move's pips."""
    o = {"Reach_" + k.capitalize(): (reach(k), 0) for k in ("one", "line", "row", "front", "back", "all", "friend", "friends", "self")}
    o["Good"], o["Bad"], o["Drop"], o["Incoming"] = (good(18), 0), (bad(18), 0), (drop(21), 0), (incoming(18), 0)
    o["Charge"], o["ChargeOff"] = (diamond(9, GOLD, GOLD_HI, GOLD_LO), 0), (diamond(9, None, RIM, RIM_LO, hollow=True), 0)
    for im, _border in o.values():
        im.info["true"] = True
    return o


def pieces():
    """name: (image at S, its border or 0), as kit3.pieces gives them."""
    o = {**frames(), **keys(), **smalls()}
    o["PipOn"] = (diamond(16, GOLD, GOLD_HI, GOLD_LO), 0)
    o["PipNew"] = (diamond(22, (255, 226, 130), (255, 250, 220), GOLD, glow=(255, 196, 90)), 0)
    o["PipOff"] = (diamond(16, None, RIM_HI, RIM_LO, hollow=True), 0)
    o["Brace"] = (diamond(14, EMBER, EMBER_HI, EMBER_LO), 0)
    o["BraceOff"] = (diamond(14, None, (120, 100, 96), (70, 56, 54), hollow=True), 0)
    o["ArrowRight"] = (arrow_right(), 0)
    o["ArrowDown"] = (arrow_down(), 0)
    for k in ("all", "front", "back", "self"):
        o["Aim_" + k.capitalize()] = (aim(k), 0)
    o["RingAlly"] = (ring_face(34, "ally")[0], 0)
    o["Stud"] = (stud(), 0)
    o["Countdown"] = (disc(34, (150, 44, 14), (70, 14, 8), EMBER, notches=8), 0)
    o["Seal"] = (seal(), 0)
    o["Coin"], o["Food"], o["Flask"] = (coin(), 0), (food(), 0), (flask(), 0)
    for tone in NUM:
        for ch, im in digits(60, tone).items():
            o["Num%s_%s" % (tone, ch)] = (im, 0)
    return o


def sheet():
    ps = pieces()
    im = Image.new("RGBA", (1700, 1100), (84, 118, 72, 255))
    d = ImageDraw.Draw(im)
    x, y, rh = 14, 14, 0
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 13)
    for n, (p, b) in ps.items():
        q = p
        if x + q.width + 14 > im.width:
            x, y, rh = 14, y + rh + 26, 0
        im.alpha_composite(q, (x, y))
        d.text((x, y + q.height + 2), n, font=f, fill=(255, 255, 255, 255))
        x += max(q.width, len(n) * 8) + 14
        rh = max(rh, q.height)
    y += rh + 40
    x = 14
    for tone, t in (("Hit", "-24"), ("Crit", "-138!"), ("Heal", "+18"), ("Hurt", "-31"), ("Shield", "+12")):
        ds = digits(60, tone)
        for ch in t:
            g = ds[SIGNS.get(ch, ch)]
            im.alpha_composite(g, (x, y))
            x += g.width - 2 * DIGIT_OUT * S + S
        x += 40
    im.convert("RGB").save(OUT + "thin5.png" if len(sys.argv) < 2 else sys.argv[1])
    print("pieces", len(ps))


if __name__ == "__main__":
    sheet()
