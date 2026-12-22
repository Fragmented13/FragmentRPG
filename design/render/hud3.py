"""The interface kit for the P3 mock, in two looks, drawn from nothing but shapes: frames, bars, icons, portraits'
tokens, plates. Every piece is drawn at twice its size and brought down, so edges are clean at 1080p.

Forged: dark iron with a gold hairline, cut corners, diamonds for keys and levels (in the spirit of Angel's pictures).
Hewn:   the same iron and gold cut in block steps: stepped corners, square badges, square-ended bars. The look Angel
        picked (A). Its third pass, after his word that the art was too simple and read as 8 or 16 bit: hammered
        iron, an embossed gold inlay, patterned fields tinted by whose plate it is, cloth pennants with a medallion,
        gilt titles, and skill icons painted at 128 px (paint3.py) as the game's own ability icons are.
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
import paint3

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
HEWN = dict(FORGED, key="hewn", corner="step", badge="square", slant=0, studs=True, rich=True, painted=True, tip=True, deep=True,
            rim_hi=(132, 134, 150), rim_lo=(44, 46, 60), fill_hi=(42, 38, 68), fill_lo=(15, 13, 28))
FIELDS = {"ally": ((26, 46, 68), (9, 17, 30)), "foe": ((66, 26, 36), (26, 9, 15))}     # a rich panel's field, by whose it is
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


KINDS = {"you": "mage"}                 # unit key -> glyph name: a unit shown by a mark of its kind instead of a head
                                        # (the hero by its class's cap: Angel, Nov 30, "just the mage cap ... no face")
PORTRAITS = {}                          # unit key -> a square picture of its head (a proof on the real game sets these)
GAME_ICONS = {}                         # glyph name -> a square picture that stands in a cell in place of our painting
                                        # (a proof on the real game: the game's own picture of a potion, a staff, a spell)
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


def cloud(w, h, seed, cell, amp):
    """Soft blotches: what a hammer leaves on iron, or wear on a painted field."""
    rng = np.random.default_rng(seed)
    small = Image.fromarray(rng.normal(0, 1, (h // cell + 2, w // cell + 2)).astype(np.float32))
    return np.asarray(small.resize((w, h), Image.BICUBIC))[..., None] * amp


def face(name, kind=None):
    """The picture that stands for a unit: its portrait if one was given, its class's painted emblem, or a stand-in's
    rendered head. None if there is none."""
    if name in PORTRAITS:
        return PORTRAITS[name]
    kind = kind or KINDS.get(name)
    if kind in paint3.ICONS:
        return paint3.painted(kind, 256)
    if os.path.exists(OUT + "p_" + name + ".png"):
        return Image.open(OUT + "p_" + name + ".png").convert("RGBA")
    return None


def gilt(im, xy, s, f, anchor="la", spacing=0, top=(255, 247, 210), bot=(230, 166, 62), edge=(24, 15, 6)):
    """Words in gold leaf: pale at the top of the letters, deep at their feet, a dark edge, a shadow under them."""
    d = ImageDraw.Draw(im)
    x, y = xy
    if spacing and anchor[0] == "m":
        x -= (sum(d.textlength(ch, font=f) for ch in s) + spacing * (len(s) - 1)) / 2
        anchor = "l" + anchor[1]
    mask, fat = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
    md, fd = ImageDraw.Draw(mask), ImageDraw.Draw(fat)
    for ch in (list(s) if spacing else [s]):
        fd.text((x, y), ch, font=f, fill=255, anchor=anchor, stroke_width=2 * S)
        md.text((x, y), ch, font=f, fill=255, anchor=anchor)
        x += d.textlength(ch, font=f) + spacing
    bb = mask.getbbox()
    if not bb:
        return x
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 150), (0, 0), fat)
    im.alpha_composite(ImageChops.offset(shadow, S, 2 * S))
    im.paste(edge + (255,), (0, 0), fat)
    t = np.clip((np.arange(im.size[1], dtype=np.float32) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None, None]
    g = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    g = np.repeat(g, im.size[0], axis=1)
    g[: bb[1] + (bb[3] - bb[1]) * 2 // 5] += 0                    # (the leaf's upper part stays pale)
    im.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), (0, 0), mask)
    return x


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


def panel(w, h, st, c=10, rim=5, tone=None, glow=None, seed=1, plain=False, ornate=None, hue=None, weave=True):
    """A framed panel w by h: a rim with a bevel, a hairline inside it, a quiet field. tone tints the rim (a side's
    colour, or gold for the piece in use); glow lays light around it. ornate: None leaves a look's ornament to the
    panel's size; True forces the corner brackets, "big" the rivets too (for a 9-slice source, which is small).
    hue ("ally", "foe") tints a rich look's field by whose plate it is; weave=False leaves the field's lattice out
    (a 9-slice source: the game stretches its middle, and a stretched lattice smears)."""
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
    deep = st.get("deep")
    out.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(5 * S)).point(lambda v: min(255, int(v * (1.3 if deep else 1.0)))))
    thick = (3 if h >= 40 else 2) * S if deep else 0        # a deep look's plate has a thickness: its side shows under it
    if deep:                                                # and it throws a hard shadow down and to the right, as a block
        k = 4.0 if h >= 40 else 2.5                         # does: flat, firm-edged, the same way on every piece
        hard = mask_of((W2, H2), [(x + k * S, y + thick + (k + 1) * S) for x, y in outer])
        out.paste((3, 3, 10, 255), (0, 0), hard.point(lambda v: int(v * 0.58)))
    if glow:
        g = mo.filter(ImageFilter.MaxFilter(2 * (3 * S) + 1)).filter(ImageFilter.GaussianBlur(5 * S))
        lay = Image.new("RGBA", (W2, H2), glow + (0,))
        lay.putalpha(g.point(lambda v: int(v * 0.85)))
        out = Image.alpha_composite(out, lay)
    hi, lo = st["rim_hi"], st["rim_lo"]
    if tone:
        hi = tuple(int(0.45 * a + 0.55 * b) for a, b in zip(hi, tone))
        lo = tuple(int(0.55 * a + 0.45 * b * 0.55) for a, b in zip(lo, tone))
    rich = st.get("rich")
    metal = vgrad(W2, H2, hi, lo) + grain(W2, H2, seed, st.get("grain", 6.0), 6 * S)
    if rich:                                                # hammered: soft dents, and a fine pitting over them
        metal = metal + cloud(W2, H2, seed + 3, 5 * S, 11.0) + grain(W2, H2, seed + 4, 4.0, 1)
    if deep:
        under = [(x, y + thick) for x, y in outer]
        out.paste(tuple(int(v * 0.40) for v in lo) + (255,), (0, 0), mask_of((W2, H2), under))
        ImageDraw.Draw(out).line(under + [under[0]], fill=st["rim_edge"] + (255,), width=S)
    out.paste(Image.fromarray(np.clip(metal, 0, 255).astype(np.uint8)), (0, 0), mo)
    fa = st["fill_a"] if not plain else 255
    fh, fl_ = FIELDS[hue] if (rich and hue in FIELDS) else (st["fill_hi"], st["fill_lo"])
    field = vgrad(W2, H2, fh, fl_) + grain(W2, H2, seed + 7, 2.2, 1)
    if rich:                                                # a faint lattice, worn in patches, darker toward its edges
        yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32)
        pitch = 11 * S
        lattice = (((xx + yy) % pitch) < S) | (((xx - yy) % pitch) < S)
        field = field + lattice[..., None] * (9.0 if weave else 0.0) + cloud(W2, H2, seed + 5, 9 * S, 4.0)
        near = np.minimum(np.minimum(xx - box[0], box[2] - xx), np.minimum(yy - box[1], box[3] - yy)) / (15.0 * S)
        field = field * (0.66 + 0.34 * np.clip(near, 0, 1))[..., None]
    fl = Image.fromarray(np.clip(field, 0, 255).astype(np.uint8)).convert("RGBA")
    fl.putalpha(mi.point(lambda v: v * fa // 255))
    out = Image.alpha_composite(out, fl)
    if deep:                                                # the rim stands over the field: its shadow lies along the
        sx, sy = int(min(4.0, w * 0.05) * S), int(min(7.0, h * 0.14) * S)      # field's upper and left sides
        band = ImageChops.subtract(mi, ImageChops.offset(mi, sx, sy))
        band = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(max(1.0, sy * 0.45))), mi)
        dark = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        dark.putalpha(band.point(lambda v: int(v * 0.66)))
        out = Image.alpha_composite(out, dark)
    d = ImageDraw.Draw(out)
    edges(d, outer, tuple(min(255, v + 46) for v in hi) + (255,), st["rim_edge"] + (255,), max(2, S))
    d.line(outer + [outer[0]], fill=st["rim_edge"] + (255,), width=S)
    edges(d, inner, st["rim_edge"] + (230,), tuple(min(255, v + 30) for v in lo) + (200,), S)
    hair = shape((box[0] + r + 2 * S, box[1] + r + 2 * S, box[2] - r - 2 * S, box[3] - r - 2 * S), max(0, c * S - r), st["corner"])
    if rich and w >= 40 and h >= 30:                        # the inlay: a strip of gold, lit on its upper edge
        gold = tone or st["line"]
        loop = hair + [hair[0]]
        d.line([(x + S, y + S) for x, y in loop], fill=tuple(int(v * 0.42) for v in gold) + (255,), width=3 * S, joint="curve")
        d.line(loop, fill=gold + (255,), width=3 * S, joint="curve")
        d.line([(x - S // 2, y - S // 2) for x, y in loop], fill=tuple(min(255, int(v * 1.2 + 34)) for v in gold) + (255,), width=S)
    else:
        d.line(hair + [hair[0]], fill=(tone or st["line"]) + (235,), width=max(1, S // 2 + 1))
    if st.get("etch") and w >= 150 and h >= 90:                               # a stepped knot cut faintly into each corner
        for (kx, ky, sx, sy) in [(box[0] + r, box[1] + r, 1, 1), (box[2] - r, box[1] + r, -1, 1),
                                 (box[0] + r, box[3] - r, 1, -1), (box[2] - r, box[3] - r, -1, -1)]:
            for i, n in enumerate((26, 18, 10)):
                q = (6 + i * 5) * S
                d.line([(kx + sx * (q + n * S), ky + sy * q), (kx + sx * q, ky + sy * q), (kx + sx * q, ky + sy * (q + n * S))],
                       fill=st["line"] + (70,), width=S)
    if st.get("studs") and (ornate or (ornate is None and w >= 120 and h >= 56)):
        gold = tone or st["line"]
        x0, y0, x1, y1 = box[0] + r + 2 * S, box[1] + r + 2 * S, box[2] - r - 2 * S, box[3] - r - 2 * S
        cc, n = max(0, c * S - r), 12 * S
        for (kx, ky, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
            bw = (5 if rich else 2) * S
            d.line([(kx + sx * cc, ky), (kx + sx * (cc + n), ky)], fill=gold + (255,), width=bw)
            d.line([(kx, ky + sy * cc), (kx, ky + sy * (cc + n))], fill=gold + (255,), width=bw)
            if rich:
                lit = tuple(min(255, int(v * 1.2 + 34)) for v in gold) + (255,)
                d.line([(kx + sx * cc, ky - 2 * S), (kx + sx * (cc + n), ky - 2 * S)], fill=lit, width=S)
                d.line([(kx - 2 * S, ky + sy * cc), (kx - 2 * S, ky + sy * (cc + n))], fill=lit, width=S)

        def block(bx0, by0, bx1, by1):                       # a small bevelled block of gold
            d.rectangle([bx0, by0, bx1, by1], fill=st["line"] + (255,), outline=st["rim_edge"] + (255,), width=S)
            d.line([(bx0 + S, by0 + S), (bx1 - S, by0 + S)], fill=st["line_hi"] + (255,), width=S)
            d.line([(bx0 + S, by1 - S), (bx1 - S, by1 - S)], fill=st["line_lo"] + (255,), width=S)

        if ornate == "big" or (ornate is None and w >= 200 and h >= 90):
            q = 2 * S
            for rx in (box[0] + (c + 7) * S, box[2] - (c + 7) * S):
                for ry in (box[1] + r // 2, box[3] - r // 2):
                    block(rx - q, ry - q, rx + q, ry + q)
        if ornate is None and w >= 300 and h >= 100:
            mx = (box[0] + box[2]) // 2
            block(mx - 20 * S, box[1] - S, mx + 20 * S, box[1] + r + S)
            block(mx - 9 * S, box[1] + r, mx + 9 * S, box[1] + r + 4 * S)
    if st["corner"] == "cut" and c >= 8:                                     # studs in the cut corners
        for (sx, sy) in [(box[0] + r * 0.9, box[1] + r * 0.9), (box[2] - r * 0.9, box[1] + r * 0.9),
                         (box[0] + r * 0.9, box[3] - r * 0.9), (box[2] - r * 0.9, box[3] - r * 0.9)]:
            q = 2.6 * S
            d.polygon([(sx, sy - q), (sx + q, sy), (sx, sy + q), (sx - q, sy)], fill=st["line"] + (255,), outline=st["line_lo"] + (255,))
            d.point((sx - q * 0.3, sy - q * 0.3), fill=st["line_hi"] + (255,))
    return out, pad


FACE_BOX = (5, 5, 52)                       # a party plate's face box: left, top, side


def party_plate(st, now=False, seed=1, w=392, h=62):
    """A party member's plate with the box its face sits in, and that box's edge as a piece of its own. The edge is
    laid OVER the face: it carries the plate's own corners outside the box's stepped shape, so a square picture ends
    at the steps (the game's markup lays pictures as squares)."""
    p, pad = panel(w, h, st, c=10, rim=5, tone=st["accent"] if now else None, glow=st["accent"] if now else None, seed=seed, hue="ally")
    o = pad * S
    x, y, n = FACE_BOX
    pts = shape((0, 0, n * S - 1, n * S - 1), 7 * S, st["corner"])
    hm = mask_of((n * S, n * S), pts)
    spot = (o + x * S, o + y * S)
    edge = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    edge.paste(p.crop((spot[0], spot[1], spot[0] + n * S, spot[1] + n * S)), (0, 0), ImageChops.invert(hm))
    back = Image.fromarray(np.clip(vgrad(n * S, n * S, tuple(int(v * 0.6) for v in st["ally"]), tuple(int(v * 0.2) for v in st["ally"])), 0, 255).astype(np.uint8))
    p.paste(back, spot, hm)
    if st.get("deep"):                                      # the box is sunk: its edge shades the face's upper and left sides
        band = ImageChops.subtract(hm, ImageChops.offset(hm, 4 * S, 7 * S))
        band = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(3 * S)), hm)
        dark = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
        dark.putalpha(band.point(lambda v: int(v * 0.62)))
        edge = Image.alpha_composite(edge, dark)
    ImageDraw.Draw(edge).line(pts + [pts[0]], fill=(st["line"] if st.get("rich") else st["rim_edge"]) + (255,), width=(2 * S if st.get("rich") else S))
    return p, pad, edge


PENNANT_SHADOW = dict(blur=0, alpha=0.42, room=18, dx=5, dy=7, soft=(6.0, 0.40, 8))      # the mock and the kit cut the same
CELL_SHADOW = dict(blur=0, alpha=0.66, room=12, dx=3, dy=4)
CELL_SHADOW_UP = dict(blur=0, alpha=0.50, room=12, dx=5, dy=9, soft=(5.0, 0.45, 10))        # the chosen cell stands higher


def shadow_of(piece, blur=0.0, alpha=0.55, room=12, dx=0, dy=0, soft=None):
    """A piece's own shadow, to lay under it: dark, firm-edged unless blur is given, moved dx, dy, with room px of
    margin all round (lay it room px up and left of the piece). soft=(blur, alpha, dy) adds a wide faint one under it."""
    r = room * S
    sh = Image.new("L", (piece.width + 2 * r, piece.height + 2 * r), 0)
    sh.paste(piece.split()[3].point(lambda v: 255 if v > 96 else 0), (r + int(dx * S), r + int(dy * S)))
    if blur:
        sh = sh.filter(ImageFilter.GaussianBlur(blur * S))
    out = Image.new("RGBA", sh.size, (3, 3, 10, 0))
    out.putalpha(sh.point(lambda v: int(v * alpha)))
    if soft:
        wide = Image.new("L", sh.size, 0)
        wide.paste(piece.split()[3], (r, r + int(soft[2] * S)))
        under = Image.new("RGBA", sh.size, (0, 0, 0, 0))
        under.putalpha(wide.filter(ImageFilter.GaussianBlur(soft[0] * S)).point(lambda v: int(v * soft[1])))
        out = Image.alpha_composite(under, out)
    return out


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
    if st.get("rich") and not ticks and w >= 50 and h >= 8:   # cut into segments, as a row of set stones would be
        ticks = max(2, w // 20)
    if st.get("rich") and h >= 8:                           # the track's own shade under its upper lip
        d.line([(sl + S, S), (W2 - S, S)], fill=(0, 0, 0, 90), width=S)
        if st.get("deep") and h >= 12:                      # and, deeper, a second line of it and a dark foot to the fill
            d.line([(sl + S, 2 * S), (W2 - S, 2 * S)], fill=(0, 0, 0, 56), width=S)
            d.line([(sl + S, H2 - 2 * S), (W2 - S, H2 - 2 * S)], fill=(0, 0, 0, 70), width=S)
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


# ---------------------------------------------------------------- sprites: each skill's own picture, drawn pixel by pixel
# A sprite is 24 by 24 texels, three screen pixels to a texel on a 72 px cell: the grain of the world's own textures.
# Each is laid on from a few flat tones of one or two materials, lit from the top left, and edged in near-black.
MAT = {
    "steel": [(92, 100, 122), (150, 160, 182), (208, 216, 232), (255, 255, 255)],
    "gold": [(150, 96, 24), (214, 160, 56), (248, 208, 104), (255, 244, 190)],
    "fire": [(170, 40, 16), (240, 110, 24), (255, 190, 60), (255, 250, 210)],
    "ice": [(40, 100, 190), (90, 170, 240), (170, 226, 255), (255, 255, 255)],
    "leaf": [(30, 110, 84), (60, 170, 120), (140, 226, 170), (236, 255, 236)],
    "blood": [(120, 20, 40), (200, 44, 70), (250, 110, 130), (255, 226, 232)],
    "wood": [(84, 52, 26), (132, 86, 44), (180, 128, 72), (222, 180, 120)],
    "bone": [(150, 140, 120), (206, 198, 178), (240, 236, 222), (255, 255, 255)],
    "glass": [(96, 128, 156), (150, 186, 210), (200, 226, 240), (255, 255, 255)],
    "fur": [(84, 54, 30), (128, 86, 50), (170, 124, 80), (214, 176, 130)],
    "pelt": [(44, 46, 60), (76, 80, 100), (116, 122, 144), (176, 184, 204)],
    "hide": [(52, 78, 64), (86, 120, 92), (126, 160, 120), (184, 212, 168)],
    "moss": [(54, 70, 34), (88, 108, 50), (124, 146, 72), (176, 194, 116)],
    "cloth": [(26, 44, 110), (44, 76, 170), (84, 124, 220), (170, 200, 255)],
    "skin": [(150, 100, 70), (206, 150, 110), (240, 190, 150), (255, 226, 200)],
    "eye": [(120, 90, 0), (230, 180, 20), (255, 226, 90), (255, 250, 200)],
}
HEADS = ("wolf", "bear", "skull", "trork", "mage")     # kinds of creature with a head sprite ("h_" + kind)
SPRITE_EDGE = (18, 16, 24)


class Sprite:
    """A 24 by 24 canvas of hard texels with a few drawing helpers; tone 0 is a material's darkest, 3 its lightest."""
    N = 24

    def __init__(self):
        self.im = Image.new("RGBA", (self.N, self.N), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def c(self, mat, tone):
        return MAT[mat][tone] + (255,)

    def rect(self, x0, y0, x1, y1, mat, tone):
        self.d.rectangle([x0, y0, x1, y1], fill=self.c(mat, tone))

    def poly(self, pts, mat, tone):
        self.d.polygon(pts, fill=self.c(mat, tone))

    def line(self, pts, mat, tone, width=1):
        self.d.line(pts, fill=self.c(mat, tone), width=width)

    def dot(self, pts, mat, tone):
        for p in pts:
            self.im.putpixel(p, self.c(mat, tone))

    def disc(self, cx, cy, r, mat, tone):
        for y in range(self.N):
            for x in range(self.N):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.im.putpixel((x, y), self.c(mat, tone))

    def done(self):
        """The edge: every empty texel that touches a filled one turns near-black."""
        a = np.asarray(self.im)[..., 3] > 0
        near = np.zeros_like(a)
        near[1:] |= a[:-1]
        near[:-1] |= a[1:]
        near[:, 1:] |= a[:, :-1]
        near[:, :-1] |= a[:, 1:]
        out = np.asarray(self.im).copy()
        out[near & ~a] = SPRITE_EDGE + (255,)
        return Image.fromarray(out, "RGBA")


def sprite(name):
    s = Sprite()
    if name == "strike":                                   # a sword, hilt low left, point high right
        for i in range(13):
            x, y = 8 + i, 15 - i
            s.dot([(x, y)], "steel", 2)
            s.dot([(x, y - 1)], "steel", 3 if i % 4 == 1 else 2)
            s.dot([(x + 1, y)], "steel", 1)
            s.dot([(x + 1, y + 1)], "steel", 0)
        s.dot([(21, 2), (21, 3), (20, 2)], "steel", 3)
        s.line([(4, 13), (10, 19)], "gold", 1, 2)          # the guard, across the blade
        s.dot([(4, 12), (5, 13), (6, 14)], "gold", 3)
        s.dot([(9, 19), (10, 20), (10, 19)], "gold", 0)
        s.line([(3, 20), (6, 17)], "wood", 1, 2)           # the grip
        s.dot([(4, 18), (5, 17)], "wood", 2)
        s.rect(1, 20, 3, 22, "gold", 1)                    # the pommel
        s.dot([(1, 20)], "gold", 3)
        s.dot([(3, 22)], "gold", 0)
    elif name == "fireball":                               # a ball of fire low right, its tail thrown back up left
        s.poly([(11, 9), (2, 1), (13, 6)], "fire", 0)
        s.poly([(9, 12), (1, 7), (10, 8)], "fire", 0)
        s.poly([(12, 9), (5, 2), (14, 7)], "fire", 1)
        s.poly([(9, 12), (3, 8), (10, 9)], "fire", 1)
        s.poly([(13, 10), (8, 5), (14, 8)], "fire", 2)
        s.disc(14.5, 14.5, 6.6, "fire", 0)
        s.disc(14.2, 14.2, 5.6, "fire", 1)
        s.disc(13.6, 13.6, 4.0, "fire", 2)
        s.disc(13.0, 13.0, 2.0, "fire", 3)
        s.dot([(5, 13), (3, 4), (7, 2), (20, 8), (19, 20)], "fire", 2)
        s.dot([(6, 14), (21, 9)], "fire", 1)
    elif name == "frost":                                  # a shard of ice, point high right, with two sparkles
        s.poly([(4, 20), (8, 9), (20, 3), (14, 15)], "ice", 1)
        s.poly([(8, 9), (20, 3), (12, 12)], "ice", 2)
        s.poly([(4, 20), (14, 15), (12, 12), (9, 13)], "ice", 0)
        s.line([(8, 9), (20, 3)], "ice", 3)
        s.line([(8, 10), (5, 18)], "ice", 2)
        s.dot([(12, 12), (11, 13), (10, 14)], "ice", 3)
        for cx, cy in ((4, 5), (19, 17)):
            s.dot([(cx, cy)], "ice", 3)
            s.dot([(cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)], "ice", 2)
        s.dot([(15, 20), (20, 11)], "ice", 2)
    elif name == "guard":                                  # a shield: steel, a gold rim and boss, lit on its left half
        s.poly([(4, 3), (19, 3), (19, 12), (12, 21), (11, 21), (4, 12)], "gold", 1)
        s.poly([(6, 5), (17, 5), (17, 12), (12, 18), (11, 18), (6, 12)], "steel", 1)
        s.poly([(6, 5), (11, 5), (11, 18), (6, 12)], "steel", 2)
        s.line([(4, 3), (19, 3)], "gold", 2)
        s.line([(4, 3), (4, 12)], "gold", 2)
        s.dot([(4, 3), (5, 3)], "gold", 3)
        s.line([(19, 5), (19, 12), (13, 20)], "gold", 0)
        s.rect(10, 8, 13, 13, "gold", 1)
        s.rect(8, 10, 15, 11, "gold", 1)
        s.dot([(10, 8), (8, 10)], "gold", 3)
        s.dot([(13, 13), (15, 11)], "gold", 0)
        s.dot([(7, 6), (8, 6), (7, 7)], "steel", 3)
    elif name == "inferno":                                # a tall flame with its own heart, embers round it
        s.poly([(12, 0), (16, 6), (20, 13), (18, 19), (13, 23), (10, 23), (5, 19), (3, 13), (7, 8), (9, 4)], "fire", 0)
        s.poly([(12, 4), (15, 9), (17, 14), (15, 19), (12, 21), (9, 20), (6, 15), (8, 10), (10, 8)], "fire", 1)
        s.poly([(12, 9), (14, 13), (15, 16), (13, 19), (10, 19), (8, 16), (10, 12)], "fire", 2)
        s.poly([(12, 13), (13, 16), (12, 18), (10, 17), (10, 15)], "fire", 3)
        s.poly([(4, 6), (6, 9), (4, 11)], "fire", 1)
        s.poly([(20, 5), (21, 9), (18, 9)], "fire", 1)
        s.dot([(2, 3), (22, 14), (1, 17), (21, 20)], "fire", 2)
        s.dot([(5, 2), (19, 1)], "fire", 1)
    elif name == "potion":                                 # a round flask of red, corked
        s.rect(10, 1, 13, 2, "wood", 1)
        s.dot([(10, 1)], "wood", 3)
        s.rect(10, 3, 13, 8, "glass", 1)
        s.rect(10, 3, 10, 8, "glass", 3)
        s.rect(9, 6, 14, 6, "glass", 2)
        s.disc(11.5, 15.0, 7.0, "glass", 1)
        s.disc(11.5, 15.0, 6.0, "blood", 1)
        for y in range(8, 13):                             # the empty top of the flask
            for x in range(24):
                if (x - 11.5) ** 2 + (y - 15.0) ** 2 <= 36:
                    s.im.putpixel((x, y), s.c("glass", 2 if y < 12 else 3))
        s.rect(7, 12, 16, 12, "blood", 2)
        s.disc(13.5, 17.0, 3.2, "blood", 0)
        s.disc(10.5, 15.5, 3.4, "blood", 1)
        s.dot([(7, 14), (7, 15), (8, 13)], "blood", 3)
        s.dot([(8, 10), (8, 9), (9, 9)], "glass", 3)
        s.dot([(13, 16), (15, 14)], "blood", 2)
    elif name == "lock":
        s.rect(7, 4, 16, 5, "steel", 1)
        s.rect(6, 5, 7, 11, "steel", 1)
        s.rect(16, 5, 17, 11, "steel", 0)
        s.dot([(7, 4), (6, 5), (6, 6)], "steel", 2)
        s.rect(4, 11, 19, 21, "steel", 1)
        s.rect(4, 11, 19, 11, "steel", 2)
        s.rect(4, 11, 4, 21, "steel", 2)
        s.rect(5, 21, 19, 21, "steel", 0)
        s.rect(19, 12, 19, 21, "steel", 0)
        s.rect(11, 14, 12, 15, "steel", 0)
        s.rect(11, 16, 12, 18, "steel", 0)
        s.dot([(10, 14), (13, 14)], "steel", 0)
    elif name == "claw":                                   # three cuts, bone-white, wet at their ends
        for x0 in (4, 10, 16):
            for i in range(17):
                x, y = x0 + i * 4 // 16, 3 + i
                tone = 3 if i < 5 else 2 if i < 12 else 1
                s.dot([(x, y), (x + 1, y)], "bone", tone)
                s.dot([(x + 2, y)], "bone" if i < 12 else "blood", 0 if i < 12 else 1)
            s.dot([(x0 + 4, 20), (x0 + 5, 20), (x0 + 5, 21)], "blood", 1)
    elif name == "arrow":                                  # shaft low left to head high right, red feathers
        s.line([(4, 19), (17, 6)], "wood", 2)
        s.line([(5, 19), (18, 6)], "wood", 0)
        s.poly([(15, 3), (21, 2), (20, 8)], "steel", 1)
        s.poly([(16, 4), (21, 2), (18, 5)], "steel", 3)
        s.dot([(20, 7), (19, 7)], "steel", 0)
        s.poly([(2, 17), (5, 17), (3, 21)], "blood", 1)
        s.poly([(4, 21), (7, 21), (7, 18)], "blood", 0)
        s.dot([(2, 17), (3, 17)], "blood", 2)
    elif name == "axe":                                    # a bearded axe, haft low left
        s.line([(5, 21), (15, 6)], "wood", 1, 2)
        s.dot([(6, 19), (8, 16), (10, 13), (12, 10)], "wood", 2)
        s.poly([(12, 3), (18, 2), (22, 7), (21, 13), (16, 12), (15, 8), (11, 7)], "steel", 1)
        s.poly([(18, 2), (22, 7), (21, 13), (19, 11), (19, 6)], "steel", 2)
        s.line([(18, 2), (22, 7), (21, 13)], "steel", 3)
        s.poly([(12, 4), (15, 4), (14, 7), (11, 7)], "steel", 0)
        s.rect(3, 20, 5, 22, "gold", 1)
    elif name == "roar":                                   # a bear's head, and the sound leaving it
        s.rect(2, 4, 5, 7, "fur", 1)
        s.rect(11, 4, 14, 7, "fur", 0)
        s.rect(2, 6, 14, 19, "fur", 1)
        s.rect(2, 6, 14, 7, "fur", 2)
        s.rect(2, 6, 3, 19, "fur", 2)
        s.rect(13, 8, 14, 19, "fur", 0)
        s.rect(4, 10, 5, 11, "steel", 3)
        s.rect(10, 10, 11, 11, "steel", 3)
        s.dot([(5, 11), (11, 11)], "wood", 0)
        s.rect(5, 13, 11, 19, "fur", 3)
        s.rect(6, 15, 10, 18, "blood", 0)
        s.dot([(6, 15), (10, 15), (6, 18), (10, 18)], "bone", 3)
        s.rect(7, 13, 9, 13, "wood", 0)
        for x, y0, y1 in ((17, 9, 15), (19, 7, 17), (21, 5, 19)):
            s.line([(x, y0 + 1), (x, y1 - 1)], "gold", 2)
            s.dot([(x - 1, y0), (x - 1, y1)], "gold", 2)
    elif name == "h_wolf":                                 # heads, from the front, lit from the left
        s.poly([(3, 1), (8, 7), (3, 9)], "pelt", 2)
        s.poly([(20, 1), (15, 7), (20, 9)], "pelt", 0)
        s.poly([(2, 8), (21, 8), (21, 13), (17, 18), (15, 22), (8, 22), (6, 18), (2, 13)], "pelt", 1)
        s.poly([(2, 8), (11, 8), (11, 22), (8, 22), (6, 18), (2, 13)], "pelt", 2)
        s.poly([(8, 13), (15, 13), (14, 21), (9, 21)], "pelt", 3)
        s.rect(10, 17, 13, 18, "pelt", 0)
        s.rect(11, 19, 12, 20, "pelt", 0)
        s.rect(5, 10, 7, 11, "eye", 2)
        s.rect(16, 10, 18, 11, "eye", 1)
        s.dot([(5, 10), (18, 10)], "pelt", 1)
        s.dot([(7, 11), (16, 11)], "pelt", 0)
        s.dot([(4, 4), (4, 5)], "pelt", 3)
    elif name == "h_bear":
        s.rect(2, 2, 6, 6, "fur", 2)
        s.rect(3, 3, 5, 5, "fur", 3)
        s.rect(17, 2, 21, 6, "fur", 0)
        s.rect(18, 3, 20, 5, "fur", 1)
        s.rect(3, 5, 20, 21, "fur", 1)
        s.rect(3, 5, 11, 21, "fur", 2)
        s.rect(3, 5, 20, 5, "fur", 3)
        s.rect(19, 6, 20, 21, "fur", 0)
        s.rect(7, 12, 16, 21, "fur", 3)
        s.rect(10, 13, 13, 14, "wood", 0)
        s.rect(11, 15, 12, 17, "wood", 0)
        s.rect(9, 18, 14, 18, "wood", 0)
        for x in (6, 16):
            s.rect(x, 9, x + 1, 10, "wood", 0)
            s.dot([(x, 9)], "steel", 3)
    elif name == "h_skull":                                # a skull in a mossy hood
        s.poly([(5, 1), (18, 1), (22, 6), (22, 20), (19, 22), (4, 22), (1, 20), (1, 6)], "moss", 1)
        s.poly([(5, 1), (11, 1), (11, 4), (5, 6), (4, 22), (1, 20), (1, 6)], "moss", 2)
        s.poly([(18, 1), (22, 6), (22, 20), (19, 22), (19, 6)], "moss", 0)
        s.rect(6, 5, 17, 15, "bone", 2)
        s.rect(6, 5, 17, 5, "bone", 3)
        s.rect(6, 5, 6, 15, "bone", 3)
        s.rect(17, 6, 17, 15, "bone", 1)
        s.rect(8, 15, 15, 19, "bone", 1)
        s.rect(7, 8, 10, 11, "wood", 0)
        s.rect(13, 8, 16, 11, "wood", 0)
        s.dot([(9, 10), (14, 10)], "ice", 2)
        s.rect(11, 12, 12, 13, "wood", 0)
        s.rect(8, 16, 15, 16, "bone", 3)
        s.rect(8, 17, 15, 17, "wood", 0)
        s.rect(8, 18, 15, 18, "bone", 2)
        s.dot([(x, y) for x in (10, 12, 14) for y in (16, 18)], "wood", 0)
    elif name == "h_trork":                                # a tusked brute with paint across its brow
        s.poly([(0, 8), (4, 7), (4, 13)], "hide", 2)
        s.poly([(23, 8), (19, 7), (19, 13)], "hide", 0)
        s.rect(4, 3, 19, 17, "hide", 1)
        s.rect(4, 3, 11, 17, "hide", 2)
        s.rect(4, 3, 19, 3, "hide", 3)
        s.rect(18, 4, 19, 17, "hide", 0)
        s.rect(5, 17, 18, 21, "hide", 1)
        s.rect(5, 17, 11, 21, "hide", 2)
        s.rect(4, 5, 19, 6, "ice", 0)
        s.rect(4, 5, 11, 5, "ice", 1)
        s.rect(4, 8, 19, 9, "hide", 0)
        s.rect(7, 10, 8, 11, "blood", 2)
        s.rect(15, 10, 16, 11, "blood", 2)
        s.dot([(8, 11), (15, 11)], "wood", 0)
        s.rect(11, 12, 12, 14, "hide", 0)
        s.rect(8, 19, 15, 19, "wood", 0)
        for x in (7, 15):
            s.rect(x, 15, x + 1, 19, "bone", 2)
            s.dot([(x, 14), (x, 15)], "bone", 3)
            s.dot([(x + 1, 19)], "bone", 1)
    elif name == "h_mage":                                 # a pointed hat over a face
        s.poly([(14, 0), (18, 9), (6, 9), (10, 3)], "cloth", 1)
        s.poly([(10, 3), (12, 3), (9, 9), (6, 9)], "cloth", 2)
        s.dot([(15, 0), (16, 1)], "cloth", 0)
        s.rect(6, 8, 18, 9, "gold", 1)
        s.dot([(11, 8), (12, 8)], "gold", 3)
        s.rect(2, 10, 21, 11, "cloth", 1)
        s.rect(2, 10, 12, 10, "cloth", 2)
        s.rect(13, 11, 21, 11, "cloth", 0)
        s.rect(5, 12, 6, 20, "steel", 2)
        s.rect(17, 12, 18, 20, "steel", 1)
        s.rect(7, 12, 16, 20, "skin", 2)
        s.rect(7, 12, 16, 12, "skin", 1)
        s.rect(15, 13, 16, 20, "skin", 1)
        s.rect(9, 15, 9, 16, "wood", 0)
        s.rect(14, 15, 14, 16, "wood", 0)
        s.rect(11, 18, 12, 18, "skin", 0)
        s.rect(6, 21, 17, 22, "cloth", 1)
        s.rect(6, 21, 11, 21, "cloth", 2)
    return s.done()


def sprite_cell(name, px, st, element="plain", dim=False):
    """A skill's cell in the picked look: a dark iron slot, its element's light low in it, the sprite on top."""
    n = px * S
    glow = ELEMENT[element][0]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.sqrt((xx - n * 0.5) ** 2 + (yy - n * 0.62) ** 2) / (n * 0.62)
    t = (np.clip(1 - r, 0, 1) ** 1.6)[..., None] * (0.30 if dim == "low" else 0.20 if dim else 0.50)
    field = vgrad(n, n, (34, 37, 52), (15, 16, 24)) * (1 - t) + np.array(glow, np.float32) * t + grain(n, n, 9, 2.4, 1)
    pts = shape((0, 0, n - 1, n - 1), n * 0.14, st["corner"])
    m = mask_of((n, n), pts)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(Image.fromarray(np.clip(field, 0, 255).astype(np.uint8)).convert("RGBA"), (0, 0), m)
    sp = sprite(name)
    if dim:
        a = np.asarray(sp).astype(np.float32)
        g = a[..., :3].mean(axis=2, keepdims=True)
        a[..., :3] = a[..., :3] * 0.62 if dim == "low" else (a[..., :3] * 0.25 + g * 0.75) * 0.62
        sp = Image.fromarray(a.astype(np.uint8), "RGBA")
    k = (px * S) // 24                                       # whole screen pixels to a texel
    sp = sp.resize((24 * k, 24 * k), Image.NEAREST)
    off = (n - sp.width) // 2
    sh = Image.new("RGBA", sp.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), (0, 0), sp.split()[3])
    out.alpha_composite(sh, (off + S, off + 2 * S))
    out.alpha_composite(sp, (off, off))
    keep = out.split()[3]
    out.putalpha(ImageChops.multiply(keep, m))
    d = ImageDraw.Draw(out)
    rim = tuple(int(v * (0.5 if dim else 0.8)) for v in glow)
    inner = shape((2 * S, 2 * S, n - 1 - 2 * S, n - 1 - 2 * S), n * 0.14 - 2 * S, st["corner"])
    d.line(inner + [inner[0]], fill=rim + (255,), width=S)
    edges(d, pts, tuple(min(255, v + 40) for v in st["rim_hi"]) + (255,), st["rim_edge"] + (255,), 2 * S)
    d.line(pts + [pts[0]], fill=st["rim_edge"] + (255,), width=S)
    return out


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


SPRITES = ("strike", "fireball", "frost", "guard", "inferno", "potion", "lock", "claw", "arrow", "axe", "roar")


BACKS = {"Fire": ((44, 10, 4), (146, 46, 10)), "Ice": ((6, 20, 56), (24, 72, 152)), "Blood": ((46, 8, 20), (124, 24, 46)),
         "Steel": ((10, 18, 44), (36, 66, 126)), "Teal": ((6, 34, 40), (22, 100, 108)), "Earth": ((30, 16, 10), (98, 58, 30))}
                                        # a cell's rayed ground, by hue: what one of the game's own pictures is laid on


def cell_shape(px, st):
    n = px * S
    pts = shape((0, 0, n - 1, n - 1), n * 0.14, st["corner"])
    return n, pts, mask_of((n, n), pts)


def cell_lip(px, st):
    """What lies over a cell's picture: the shade of its iron lip along the picture's upper and left sides (a deep
    look), and the lip itself. Transparent where the picture shows."""
    n, pts, m = cell_shape(px, st)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    if st.get("deep"):
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        k = np.maximum(np.clip(1 - yy / (0.17 * n), 0, 1) ** 1.7 * 0.60, np.clip(1 - xx / (0.11 * n), 0, 1) ** 1.7 * 0.40)
        out.putalpha(ImageChops.multiply(Image.fromarray((k * 255).astype(np.uint8)), m))
    d = ImageDraw.Draw(out)
    lip = max(S, int(round(n * 0.03)))
    inner = shape((lip, lip, n - 1 - lip, n - 1 - lip), n * 0.14 - lip, st["corner"])
    d.line(inner + [inner[0]], fill=(0, 0, 0, 150), width=S)
    edges(d, pts, tuple(min(255, v + 44) for v in st["rim_hi"]) + (255,), st["rim_edge"] + (255,), lip)
    d.line(pts + [pts[0]], fill=st["rim_edge"] + (255,), width=S)
    return out


def cell_back(hue, px, st):
    """A cell's rayed ground alone, cut to the cell: one of the game's own pictures is laid on it, then the lip."""
    n, _pts, m = cell_shape(px, st)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(paint3.backdrop(BACKS[hue][0], BACKS[hue][1], seed=3 + sorted(BACKS).index(hue)).resize((n, n), Image.LANCZOS), (0, 0), m)
    return out


def painted_cell(name, px, st, dim=False):
    """A skill's cell: its picture to the cell's own edge (our painting, paint3.py, or a picture a proof gave), and
    the iron lip over it."""
    n, _pts, m = cell_shape(px, st)
    pic = GAME_ICONS[name].resize((n, n), Image.LANCZOS) if name in GAME_ICONS else paint3.painted(name, n)
    if dim:
        a = np.asarray(pic).astype(np.float32)
        g = a[..., :3].mean(axis=2, keepdims=True)
        a[..., :3] = a[..., :3] * 0.58 if dim == "low" else (a[..., :3] * 0.2 + g * 0.8) * 0.6
        pic = Image.fromarray(a.astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(pic, (0, 0), m)
    out.alpha_composite(cell_lip(px, st))
    return out


def icon(name, px, st, element="plain", dim=False):
    """A skill's tile. In a look with sprites: sprite_cell. Otherwise its element's colour lit from the middle, a white
    glyph on it, a rim in the look's own corner."""
    if st.get("painted") and name in paint3.ICONS:
        return painted_cell(name, px, st, dim)
    if st.get("sprites") and name in SPRITES and px >= 24:
        return sprite_cell(name, px, st, element, dim)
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


def token(name, w, h, st, side, number=None, now=False, done=False, kind=None, part=None, tail=False):
    """A unit's place in the turn order: its head in a pennant, its side's colour on the rim. tail cuts its foot in two
    points, as a foe's is (Dec 21), so that the sides differ by shape as well as by colour. part cuts a rich
    look's pennant in the two layers the game lays it in: "well", the light behind the face, and "cloth", the pennant
    with a hole where the face shows and the gold ring round it. The face goes between them, so a square picture
    ends at the ring."""
    W2, H2 = w * S, h * S
    kind = kind or KINDS.get(name)
    bare = kind == "none"                                   # the pennant alone, for a head laid over it in the game
    kind = None if bare else kind
    tone = st["accent"] if now else (st["ally"] if side == 0 else st["enemy"])
    pts = [(0, 0), (W2 - 1, 0), (W2 - 1, H2 * 0.74), (W2 / 2, H2 - 1), (0, H2 * 0.74)]
    if tail:
        pts = [(0, 0), (W2 - 1, 0), (W2 - 1, H2 - 1), (W2 / 2, H2 * 0.83), (0, H2 - 1)]
    m = mask_of((W2, H2), pts)
    out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    if st.get("rich") and W2 >= 96:
        yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32)
        cloth = vgrad(W2, H2, tuple(v * 0.92 for v in tone), tuple(v * 0.40 for v in tone))
        folds = 1.0 + 0.11 * np.sin(xx / W2 * 2 * np.pi * 2.5 + 0.7) * (0.35 + 0.65 * yy / H2)
        if st.get("deep"):                                  # deeper folds, the rod's shadow along the top, sides that turn away
            th = xx / W2 * 2 * np.pi * 2.5 + 0.7
            wave = np.sin(th) + 0.33 * np.sin(3 * th + 0.5)  # painted as the icons are: flat tones with firm edges
            step = np.where(wave > 0.66, 1.22, np.where(wave > -0.28, 1.0, np.where(wave > -0.86, 0.78, 0.60)))
            folds = 1.0 + (step - 1.0) * (0.50 + 0.50 * yy / H2)
            sag = 2.2 * S * np.sin(th + 0.6)                 # the rod's shadow follows the folds
            folds = folds * np.where(yy < 9 * S + sag, 0.56, np.where(yy < 15 * S + sag, 0.80, 1.0))
            folds = folds * (1.0 - 0.20 * np.clip((yy - H2 * 0.62) / (H2 * 0.38), 0, 1))
        weave = ((xx.astype(np.int32) // S + yy.astype(np.int32) // S) % 2) * 6.0
        out.paste(Image.fromarray(np.clip(cloth * folds[..., None] + weave[..., None], 0, 255).astype(np.uint8)), (0, 0), m)
        d = ImageDraw.Draw(out)
        q = 5 * S
        hem = [(q, q), (W2 - 1 - q, q), (W2 - 1 - q, H2 * 0.74 - q * 0.45), (W2 / 2, H2 - 1 - q * 1.5), (q, H2 * 0.74 - q * 0.45)]
        if tail:
            hem = [(q, q), (W2 - 1 - q, q), (W2 - 1 - q, H2 - 1 - q * 2.2), (W2 / 2, H2 * 0.83 - q * 1.25), (q, H2 - 1 - q * 2.2)]
        d.line(hem + [hem[0]], fill=tuple(int(v * 0.5) for v in st["line"]) + (255,), width=3 * S, joint="curve")
        d.line(hem + [hem[0]], fill=st["line"] + (255,), width=2 * S, joint="curve")
        cx, cy, r = W2 / 2, H2 * 0.41, W2 * 0.37
        rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        w_hi, w_lo = ((112, 136, 180), (26, 34, 62)) if side == 0 else ((184, 124, 110), (56, 22, 26))    # light behind the face
        if st.get("deep") and side == 1:
            w_hi, w_lo = (222, 170, 146), (74, 30, 32)      # (brighter behind a foe: many of them are dark, and the ring shades them)
        fall = np.clip(rr, 0, 1)[..., None] ** 1.6
        well = np.array(w_hi, np.float32) * (1 - fall) + np.array(w_lo, np.float32) * fall
        disc_m = Image.new("L", (W2, H2), 0)
        ImageDraw.Draw(disc_m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        if part == "well":
            alone = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
            alone.paste(Image.fromarray(well.astype(np.uint8)), (0, 0), disc_m)
            return alone
        if part == "cloth":
            hole = Image.new("L", (W2, H2), 0)
            ImageDraw.Draw(hole).ellipse([cx - r + S, cy - r + S, cx + r - S, cy + r - S], fill=255)
            out.putalpha(ImageChops.subtract(out.split()[3], hole))
        else:
            out.paste(Image.fromarray(well.astype(np.uint8)), (0, 0), disc_m)
        pic = None if (bare or part) else face(name, kind)
        if pic is not None:
            side_px = int(2.16 * r)
            pic = pic.resize((side_px, side_px), Image.LANCZOS)
            lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
            lay.paste(pic, (int(cx - side_px / 2), int(cy - side_px / 2)), pic)
            lay.putalpha(ImageChops.multiply(lay.split()[3], disc_m))
            out.alpha_composite(lay)
        elif kind and not bare:
            g = glyph(kind, int(w * 0.5), top=(240, 244, 255), bot=(196, 206, 240))
            out.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
        if st.get("deep"):
            ringm = Image.new("L", (W2, H2), 0)             # the ring stands off the cloth: its shadow falls on the cloth,
            ImageDraw.Draw(ringm).ellipse([cx - r - 3 * S + 2 * S, cy - r - 3 * S + 5 * S, cx + r + 3 * S + 2 * S, cy + r + 3 * S + 5 * S], fill=255)
            ringm = ImageChops.multiply(ImageChops.subtract(ringm, disc_m).filter(ImageFilter.GaussianBlur(2.2 * S)), ImageChops.subtract(m, disc_m))
            dark = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
            dark.putalpha(ringm.point(lambda v: int(v * 0.60)))
            out = Image.alpha_composite(out, dark)
            inside = Image.new("L", (W2, H2), 0)            # and the face sits in it: shade along its upper and left sides
            ImageDraw.Draw(inside).ellipse([cx - r + 4 * S, cy - r + 7 * S, cx + r + 4 * S, cy + r + 7 * S], fill=255)
            inside = ImageChops.multiply(ImageChops.subtract(disc_m, inside).filter(ImageFilter.GaussianBlur(3 * S)), disc_m)
            dark = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
            dark.putalpha(inside.point(lambda v: int(v * 0.50)))
            out = Image.alpha_composite(out, dark)
        if done:
            out.paste(Image.new("RGBA", (W2, H2), (10, 10, 16, 255)), (0, 0), m.point(lambda v: v * 110 // 255))
        d = ImageDraw.Draw(out)
        gold = st["line_hi"] if now else st["line"]
        d.ellipse([cx - r - 2 * S, cy - r - 2 * S, cx + r + 2 * S, cy + r + 2 * S], outline=tuple(int(v * 0.45) for v in st["line"]) + (255,), width=4 * S)
        d.ellipse([cx - r - S, cy - r - S, cx + r + S, cy + r + S], outline=gold + (255,), width=3 * S)
        d.arc([cx - r - S, cy - r - S, cx + r + S, cy + r + S], 200, 300, fill=(255, 250, 220, 255), width=S)
        if st.get("deep"):                                  # the ring's own dark side
            d.arc([cx - r - S, cy - r - S, cx + r + S, cy + r + S], 20, 150, fill=tuple(int(v * 0.55) for v in st["line"]) + (255,), width=S + S // 2)
        d.rectangle([0, 0, W2 - 1, 3 * S], fill=st["line"] + (255,))
        d.line([(0, S), (W2 - 1, S)], fill=st["line_hi"] + (255,), width=S)
        d.line(pts + [pts[0]], fill=tuple(int(v * 0.45) for v in tone) + (255,), width=2 * S, joint="curve")
        d.line(pts + [pts[0]], fill=st["rim_edge"] + (255,), width=S)
        return out
    lift = (0.86, 0.34) if ((kind or bare) and st.get("sprites")) else (0.62, 0.22)
    back = vgrad(W2, H2, tuple(int(v * lift[0]) for v in tone), tuple(int(v * lift[1]) for v in tone))
    out.paste(Image.fromarray(np.clip(back, 0, 255).astype(np.uint8)), (0, 0), m)
    if kind and st.get("sprites") and kind in HEADS and W2 >= 96:
        k = 2 * max(1, int(round(W2 * 0.84 / 48)))           # an even count of drawn pixels to a texel: whole pixels on screen
        sp = sprite("h_" + kind).resize((24 * k, 24 * k), Image.NEAREST)
        out.alpha_composite(sp, ((W2 - sp.width) // 2, int(H2 * 0.40) - sp.height // 2))
    elif kind:
        g = glyph(kind, int(w * 0.66), top=(240, 244, 255), bot=(196, 206, 240))
        out.alpha_composite(g, ((W2 - g.width) // 2, int(H2 * 0.36) - g.height // 2))
    elif not bare:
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


def sprite_sheet():
    names = list(SPRITES) + ["h_" + k for k in HEADS]
    sheet = Image.new("RGBA", (len(names) * 208 + 16, 2 * 208 + 16), (30, 32, 44, 255))
    els = {"strike": "plain", "fireball": "fire", "frost": "ice", "guard": "guard", "inferno": "sig", "potion": "item",
           "lock": "lock", "claw": "earth", "arrow": "plain", "axe": "plain", "roar": "earth"}
    for i, n in enumerate(names):
        sheet.alpha_composite(sprite(n).resize((192, 192), Image.NEAREST), (16 + i * 208, 16))
        if n.startswith("h_"):
            t = fin(token(n, 92, 118, HEWN, 0 if n in ("h_bear", "h_mage") else 1, kind=n[2:]))
            sheet.alpha_composite(t.resize((138, 177), Image.NEAREST), (43 + i * 208, 224))
            continue
        c = fin(sprite_cell(n, 72, HEWN, els[n], dim=(n == "lock")))
        sheet.alpha_composite(c.resize((144, 144), Image.NEAREST), (40 + i * 208, 240))
    return sheet


if __name__ == "__main__":
    sprite_sheet().convert("RGB").save(OUT + "sprites.png")
    for key, st in LOOKS.items():
        title_font(st)
        kit_sheet(st).convert("RGB").save(OUT + "kit_%s.png" % key)
        print("kit", key)
