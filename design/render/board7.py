"""Boards of the cards' pictures (Dec 25, 2026): beside today's, as a card shows them, at the sizes his screen has.

    python3 board7.py manners <Key,...> <out.jpg>          a move a row: today's, then each manner, on the pick page's card, as the raised move and in the bar's cell
    python3 board7.py class <Mage|...> <out.jpg>           a contact sheet
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import hand7 as H
import scenes7 as Z

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Kit")
RPG = os.path.join(HERE, "..", "..", "src", "main", "resources", "rpg")
F_ = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
ART = (400, 267)                                                # px on his screen: the window of a card of the pick page (s1-small, Dec 25)
RAISED, CELL = 150, 80                                          # the raised move's picture, a cell of the bar


def kit(name):
    return Image.open(os.path.join(KIT, name + ".png")).convert("RGBA")


def font(kind, px):
    return ImageFont.truetype(F_ % kind, px)


def pictures():
    return {d["key"]: d for d in json.load(open(os.path.join(HERE, "pictures.json")))["pictures"]}


def today(key, size):
    """The picture as the installed game shows it: its figure before its ground, over the window's edge."""
    rows = json.load(open(os.path.join(RPG, "kit.json")))
    w, h = size
    over = int(round(h * 60 / 246.0))
    mat = kit(rows["Art_" + key]["mat"]).resize((w, h), Image.LANCZOS)
    im = Image.new("RGBA", (w, h + over), (0, 0, 0, 0))
    im.alpha_composite(mat, (0, over))
    side = int(round(320 / 392.0 * w))
    a = kit("Art_" + key).resize((side, side), Image.LANCZOS)
    im.alpha_composite(a, ((w - side) // 2, 0))
    return im.crop((0, 0, w, h + over)), over


def ours(rgba, size):
    """A master as the card has it: its window as wide as size, what stands over it on top."""
    w, h = size
    k = w / rgba.shape[1]
    H_ = int(round(rgba.shape[0] * k))
    pre = np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3]])
    q = cv2.resize(pre.astype(np.float32), (w, H_), interpolation=cv2.INTER_AREA)
    a = np.clip(q[..., 3:], 1e-4, 1)
    im = Image.fromarray((np.clip(np.dstack([q[..., :3] / a, q[..., 3]]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    return im, H_ - h


def card(art, over, name, cls, say, metal="Rare"):
    """The pick page's card at his screen's size, its picture in it."""
    w, h = ART
    side, top = 20, 22
    W, HH = w + 2 * side, top + h + 150
    k = W / 440.0
    s = lambda im: im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    head, mid, foot = (s(kit("Board%s_%s%s" % (p, cls, metal))) for p in ("Head", "Side", "Foot"))
    pad = round(10 * k)
    im = Image.new("RGBA", (W + 2 * pad, HH + 2 * pad + over), (0, 0, 0, 0))
    y0 = over
    im.alpha_composite(mid.resize((mid.width, HH + 2 * pad - head.height - foot.height + 2)), (0, y0 + head.height - 1))
    im.alpha_composite(head, (0, y0))
    im.alpha_composite(foot, (0, y0 + HH + 2 * pad - foot.height))
    ImageDraw.Draw(im).rectangle([pad + side - 2, y0 + pad + top - 2, pad + side + w + 1, y0 + pad + top + h + 1], fill=(8, 5, 14, 255))
    im.alpha_composite(art, (pad + side, y0 + pad + top - over))
    sash = kit("Sash_" + cls)
    sash = sash.resize((W + 24, round(sash.height * (W + 24) / sash.width * 0.86)), Image.LANCZOS)
    ys = y0 + pad + top + h - 26
    im.alpha_composite(sash, (pad - 12, ys))
    word = kit("Word_" + name.replace(" ", "")) if os.path.exists(os.path.join(KIT, "Word_%s.png" % name.replace(" ", ""))) else None
    if word:
        word = word.resize((round(word.width * 0.95), round(word.height * 0.95)), Image.LANCZOS)
        im.alpha_composite(word, (pad + W // 2 - word.width // 2, ys + 30 - word.height // 2 + 2))
    d = ImageDraw.Draw(im)
    f, y, line = font("SemiBold", 20), ys + 82, ""
    for part in say.split():
        if d.textlength(line + " " + part, font=f) > w - 20:
            d.text((pad + side + 8, y), line.strip(), font=f, fill=(240, 236, 226, 255))
            y, line = y + 27, ""
        line += " " + part
    d.text((pad + side + 8, y), line.strip(), font=f, fill=(240, 236, 226, 255))
    return im


def raised(rgba, box, px=RAISED, over=0.16):
    """The raised move's picture: a square out of the master, who it is about standing over its frame."""
    h, w = rgba.shape[:2]
    cx, cy, half = box[0] * w, box[1] * h, box[2] * w
    n = int(round(px * (1 + over)))
    k = 2 * half / px
    M = np.float32([[1 / k, 0, px / 2 - cx / k], [0, 1 / k, px / 2 + (n - px) - cy / k]])
    full = np.dstack([rgba[..., :3], np.ones((h, w), np.float32)]).astype(np.float32)
    a = cv2.warpAffine(cv2.GaussianBlur(full, (0, 0), max(0.01, k * 0.42)), M, (px, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    fig = cv2.warpAffine(cv2.GaussianBlur(rgba[..., 4].astype(np.float32) if rgba.shape[2] > 4 else rgba[..., 3].astype(np.float32), (0, 0), max(0.01, k * 0.42)), M, (px, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a[: n - px, :, 3] = fig[: n - px]
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA"), n - px


def frame(im, over, colour=(214, 170, 92)):
    """A small card's edge round a square picture, under what stands over it."""
    px = im.width
    b = Image.new("RGBA", (px + 12, im.height + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, over, px + 11, over + px + 11], 5, fill=(12, 9, 20, 255))
    d.rounded_rectangle([2, over + 2, px + 9, over + px + 9], 4, outline=colour + (255,), width=2)
    b.alpha_composite(im, (6, 6))
    return b


def cell(rgba, box, px=CELL):
    im, over = raised(rgba, box, px * 2, 0)
    im = im.convert("RGB").resize((px, px), Image.LANCZOS)
    b = Image.new("RGBA", (px + 6, px + 6), (10, 8, 16, 255))
    b.paste(im, (3, 3))
    return b


SHORT = {"FireHawk": "27 damage and burns. It dies? The hawk hits another.", "BatteringRam": "24 damage. Good roll: throws it into the back row.", "IceCoffin": "21 damage. Freezes it: it misses a turn.", "Lantern": "19 damage. Whoever hits it now is healed."}
NEAR = {"FireHawk": (0.42, 0.44, 0.27), "BatteringRam": (0.47, 0.46, 0.30), "IceCoffin": (0.50, 0.46, 0.26), "Lantern": (0.52, 0.42, 0.34)}


def manners(keys, out, which=("film", "oil", "ink"), size=(Z.WIDE, Z.HIGH), spp=14):
    rows, pic = [], pictures()
    for key in keys:
        t, keep, cells = Z.take(key), {}, []
        d = pic[key]
        art, over = today(key, ART)
        a = np.asarray(art).astype(np.float32) / 255
        sq = np.asarray(kit("Art_" + key).resize((300, 300), Image.LANCZOS)).astype(np.float32) / 255
        mat = np.asarray(kit(json.load(open(os.path.join(RPG, "kit.json")))["Art_" + key]["mat"]).resize((478, 300), Image.LANCZOS).crop((89, 0, 389, 300))).astype(np.float32) / 255
        flat = np.dstack([mat[..., :3] * (1 - sq[..., 3:]) + sq[..., :3] * sq[..., 3:], sq[..., 3]])
        cells.append((card(art, over, d["name"], d["cls"], SHORT.get(key, "")), frame(*raised(flat, (0.5, 0.5, 0.5))), cell(flat, (0.5, 0.5, 0.5))))
        for m in which:
            if keep:
                shot, light = keep["shot"], keep["light"]
                t.shot, t.light_of = (lambda *_a, **_k: shot), (lambda _s: light)
                c = t.painted(m, size, spp)
            else:
                c = t.painted(m, size, spp, keep)
            rgba = t.cutout(c)
            art, over = ours(rgba, ART)
            five = np.dstack([rgba, t.figure()])
            cells.append((card(art, over, d["name"], d["cls"], SHORT.get(key, "")), frame(*raised(five, NEAR.get(key, (0.5, 0.5, 0.35)))), cell(five, NEAR.get(key, (0.5, 0.5, 0.35)))))
        rows.append(cells)
        print(key, flush=True)
    cw, ch = rows[0][0][0].size
    gap, left, top = 26, 26, 92
    W = left * 2 + (cw + gap) * len(rows[0]) - gap
    rh = ch + 200
    b = Image.new("RGB", (W, top + rh * len(rows) + 10), (44, 58, 50))
    y, x = np.mgrid[0:b.height, 0:b.width].astype(np.float32)
    g = 0.86 + 0.14 * np.sin(x / 190) * np.sin(y / 230)
    b = Image.fromarray((np.array([52, 66, 58], np.float32) * g[..., None]).astype(np.uint8))
    d = ImageDraw.Draw(b)
    for i, n in enumerate(["Today"] + [{"film": "A  a film still, painted over", "oil": "B  oil, thick paint", "ink": "C  ink and light"}.get(m, m) for m in which]):
        d.text((left + i * (cw + gap) + 12, 26), n, font=font("Bold", 34), fill=(255, 244, 214))
    for r, cells in enumerate(rows):
        for i, (c, q, s) in enumerate(cells):
            x0, y0 = left + i * (cw + gap), top + r * rh
            b.paste(c, (x0, y0), c)
            b.paste(q, (x0 + 60, y0 + ch + 4), q)
            b.paste(s, (x0 + 60 + q.width + 40, y0 + ch + 4 + q.height - s.height), s)
    b.save(out, quality=93)
    print(out, b.size)


def lay(b, rgba, at, size):
    """A painting on a board at the size it is shown at."""
    w, h = size
    k = w / rgba.shape[1]
    pre = (np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3]]) if rgba.shape[2] == 4 else np.dstack([rgba, np.ones(rgba.shape[:2])])).astype(np.float32)
    q = cv2.resize(pre, (w, h), interpolation=cv2.INTER_AREA)
    a = np.clip(q[..., 3:], 1e-4, 1)
    im = Image.fromarray((np.clip(np.dstack([q[..., :3] / a, q[..., 3]]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    b.paste(im, at, im)


def true(keys, out, k=0.5, spp=8, cols=3, lenses=True):
    """Each move as his screen shows it: the pick card's window, the raised move's square, the bar's cell. For looking while one works."""
    cw, ch = 400 + (176 if lenses else 10), 350
    b = Image.new("RGB", (cols * cw + 10, ((len(keys) + cols - 1) // cols) * ch + 6), (24, 26, 34))
    d = ImageDraw.Draw(b)
    for i, key in enumerate(keys):
        x, y = 10 + i % cols * cw, 6 + i // cols * ch
        t = Z.take(key)
        c = t.scene_picture(k=k, spp=spp)
        d.rectangle([x - 4, y + 52, x + 403, y + 330], fill=(120, 92, 60))
        lay(b, c, (x, y), (400, 327))
        if lenses:
            c = t.near_picture(n=int(300 * max(0.5, k)), spp=spp)
            d.rectangle([x + 410, y + 20 + 12, x + 410 + 153, y + 20 + 154], fill=(120, 92, 60))
            lay(b, c, (x + 412, y + 20), (150, 150))
            c = t.cell_picture(n=int(320 * max(0.5, k)), spp=spp)
            lay(b, c, (x + 412, y + 184), (80, 80))
            lay(b, c, (x + 500, y + 184), (37, 37))
        d.text((x + (412 if lenses else 4), y + (300 if lenses else 334)), key, font=font("SemiBold", 14), fill=(236, 230, 214))
        b.save(out)
        print(key, flush=True)
    print(out, b.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "manners":
        manners(a[1].split(","), a[2], tuple(a[3].split(",")) if len(a) > 3 else ("film", "oil", "ink"))
    elif a[0] == "true":                                        # python3 board7.py true <Key,...> <out> [--fine]
        true(a[1].split(","), a[2], *((0.5, 7) if "--fine" not in a else (1.0, 14)))
