"""The P3 mock's screens, 1920 by 1080, on the stage from stage3.py with the kit from hud3.py.

  now     today's interface (0.1.2), drawn at the sizes measured in the recording, on the new stage
  turn    your turn: Fireball chosen, the wolf aimed at (one picture for each look)
  hit     the Fireball landing: the answers a hit should give, layered, the effect in painted sprites (Hewn)

  looks   the three looks' lower thirds, for choosing

python3 screen3.py now | turn | hit | looks | all      (out/p3/screen_*.jpg, looks_strip.jpg)
Stand-in creatures; the numbers are the test fight's own (level 3, from rules_v0.py): the boar carries the Trork
Warrior's health, the goblin the Skeleton Archer's.
"""
import json
import math
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import hud3
import vfx3
from hud3 import S, LOOKS, DARK, OUT, panel, put, bar, text, icon, glyph, badge, token, font, fin

FW, FH = 1920, 1080
PARTY = [("you", "Mage", "Hero", 35, 54, 20, 64, 0.30), ("kira", "Kira", "Tank", 77, 96, 15, 40, 0.55),
         ("bear", "Bear", "Ally", 91, 102, 9, 24, 0.40), ("owl", "Owl", "Ally", 54, 54, 22, 64, 0.20)]
FOES = {"boar": ("Boar", 62, 62, "strike", "kira"), "goblin": ("Goblin", 48, 48, "arrow", "you"), "wolf": ("Wolf", 23, 43, "strike", "bear")}
ORDER = [("goblin", 1), ("you", 0), ("boar", 1), ("kira", 0), ("wolf", 1), ("bear", 0), ("owl", 0)]
SKILLS = [("strike", "plain", "Strike", "FREE"), ("fireball", "fire", "Fireball", "10"), ("frost", "ice", "Frost Bolt", "12"),
          ("lock", "lock", "", "Lv 5"), ("lock", "lock", "", "Lv 7"), ("lock", "lock", "", "Lv 9"),
          ("guard", "guard", "Guard", "+7"), ("inferno", "sig", "Inferno", "30%"), ("potion", "item", "Potion", "x2")]


def load(tag=""):
    stage = Image.open(OUT + "stage%s.png" % tag).convert("RGBA")
    meta = json.load(open(OUT + "meta%s.json" % tag))["units"]
    masks = {k: Image.open(OUT + "m%s_%s.png" % (tag, k)).convert("L") for k in meta}
    return stage, meta, masks


def layer():
    return Image.new("RGBA", (FW * S, FH * S), (0, 0, 0, 0))


def outline(canvas, mask, colour, width=4, soft=7, strength=1.0):
    """A rim of light round a unit: what a model's highlight would give. Outside the body only."""
    fat = mask.filter(ImageFilter.MaxFilter(2 * width + 1))
    ring = ImageChops.subtract(fat, mask)
    halo = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(2 * (width + soft) + 1)).filter(ImageFilter.GaussianBlur(soft)), mask)
    for m, a in ((halo, 0.55 * strength), (ring, 1.0 * strength)):
        lay = Image.new("RGBA", canvas.size, colour + (0,))
        lay.putalpha(m.point(lambda v: int(v * a)))
        canvas.alpha_composite(lay)


def ground_ring(canvas, feet, rx, colour, keep_out, width=5):
    """A ring on the floor under a unit, behind every body."""
    ry = rx * 0.27
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x, y = feet
    d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=colour + (235,), width=width)
    d.ellipse([x - rx * 0.78, y - ry * 0.78, x + rx * 0.78, y + ry * 0.78], outline=colour + (110,), width=2)
    glow = lay.filter(ImageFilter.GaussianBlur(6))
    lay = Image.alpha_composite(glow, lay)
    lay.putalpha(ImageChops.multiply(lay.split()[3], ImageChops.invert(keep_out)))
    canvas.alpha_composite(lay)


def all_bodies(masks):
    out = Image.new("L", (FW, FH), 0)
    for m in masks.values():
        out = ImageChops.lighter(out, m)
    return out


# ------------------------------------------------------------------------------------------------ the kit's pieces, placed
def rail(canvas, st, now="you", round_no=2, label="YOUR TURN", centre=False):
    total = sum(92 if n == now else 70 for n, _s in ORDER) + 12 * (len(ORDER) - 1)
    x = int((FW - (total + 140)) / 2 + 140) if centre else 596
    p, pad = panel(118, 62, st, c=10, rim=5)
    d = ImageDraw.Draw(p)
    o = pad * S
    text(d, (o + 59 * S, o + 13 * S), "ROUND", font("Bold", 12), st["dim"], anchor="mm", spacing=3 * S)
    if st.get("rich"):
        hud3.gilt(p, (o + 59 * S, o + 39 * S), str(round_no), font("display", 34), anchor="mm")
    else:
        text(d, (o + 59 * S, o + 39 * S), str(round_no), font("display", 34), st["num"], anchor="mm")
    put(canvas, p, x - 140, 22, pad)
    strip, pad = panel(total + (20 if centre else 176), 10, st, c=3, rim=3)
    put(canvas, strip, x - 10, 20, pad)
    for name, side in ORDER:
        is_now = name == now
        w, h = (92, 118) if is_now else (70, 90)
        t = token(name, w, h, st, side, now=is_now, done=(ORDER.index((name, side)) < [n for n, _s in ORDER].index(now)))
        if is_now:
            glow = Image.new("RGBA", (t.width + 40 * S, t.height + 40 * S), (0, 0, 0, 0))
            glow.paste(st["accent"] + (255,), (20 * S, 20 * S), t.split()[3])
            glow = glow.filter(ImageFilter.GaussianBlur(9 * S))
            put(canvas, glow, x - 20, 28 - 20)
        if st.get("deep"):                                   # a pennant hangs clear of what is behind it
            put(canvas, hud3.shadow_of(t, **hud3.PENNANT_SHADOW), x - 18, 28 - 18)
        put(canvas, t, x, 28)
        if is_now:
            lab, lp = panel(96, 26, st, c=6, rim=3, tone=st["accent"])
            d = ImageDraw.Draw(lab)
            text(d, (lp * S + 48 * S, lp * S + 13 * S), label, font("ExtraBold", 12), st["ink"], anchor="mm", spacing=S)
            put(canvas, lab, x - 2, 28 + h + 2, lp)
        x += w + 12


SIG_GLYPH = {"you": "inferno", "mage": "inferno"}
LEVEL = "3"


def party(canvas, st, now="you", dim=False):
    y = 1072 - 70 * len(PARTY)
    for key, name, role, hp, hpmax, mp, mpmax, sig in PARTY:
        is_now = key == now
        x = 40 if is_now else 24
        p, pad, edge = hud3.party_plate(st, is_now, seed=sum(map(ord, key)) % 97)
        d = ImageDraw.Draw(p)
        o = pad * S
        bx_, by_, bn = hud3.FACE_BOX                                            # the face: a square picture, the box's edge over it
        spot = (o + bx_ * S, o + by_ * S)
        pic = hud3.face(key) if st.get("rich") else None
        if pic is not None:
            pic = pic.resize((bn * S, bn * S), Image.LANCZOS)
            p.paste(pic, spot, pic.split()[3])
        elif key in hud3.KINDS and st.get("sprites") and hud3.KINDS[key] in hud3.HEADS:
            sp = hud3.sprite("h_" + hud3.KINDS[key]).resize((48 * S, 48 * S), Image.NEAREST)
            p.alpha_composite(sp, (spot[0] + 2 * S, spot[1] + 2 * S))
        elif key in hud3.KINDS:
            g = glyph(hud3.KINDS[key], 40, top=(240, 244, 255), bot=(196, 206, 240))
            p.alpha_composite(g, (spot[0] + 6 * S, spot[1] + 6 * S))
        else:
            head = Image.open(OUT + "p_" + key + ".png").convert("RGBA").resize((bn * S, bn * S), Image.LANCZOS)
            p.paste(head, spot, head.split()[3])
        p.alpha_composite(edge, spot)
        text(d, (o + 66 * S, o + 6 * S), name, font("Bold", 17), st["ink"], shade=(0, 0, 0, 120) if st["key"] in DARK else None)
        nx = o + 66 * S + d.textlength(name, font=font("Bold", 17)) + 8 * S
        text(d, (nx, o + 9 * S), role.upper(), font("SemiBold", 12), st["dim"], shade=None, spacing=S)
        bx = o + 66 * S
        p.alpha_composite(bar(214, 15, st, hp / hpmax, st["hp"]), (bx, o + 28 * S))
        p.alpha_composite(bar(214, 8, st, mp / mpmax, st["mp"]), (bx - 3 * S, o + 45 * S))
        text(d, (o + 286 * S, o + 25 * S), "%d" % hp, font("ExtraBold", 15), st["hp"][0] if hp <= 0.2 * hpmax else st["ink"], shade=None)
        hx = o + 286 * S + d.textlength("%d" % hp, font=font("ExtraBold", 15))
        text(d, (hx, o + 28 * S), "/%d" % hpmax, font("SemiBold", 12), st["dim"], shade=None)
        text(d, (o + 286 * S, o + 41 * S), "%d/%d" % (mp, mpmax), font("SemiBold", 12), st["mp"][0], shade=None)
        if sig is not None:
            p.alpha_composite(bar(52, 6, st, sig, st["sig"], slant=2), (o + 332 * S, o + 47 * S))
            p.alpha_composite(glyph(SIG_GLYPH.get(key, "taunt"), 13), (o + 371 * S, o + 6 * S))
            text(d, (o + 366 * S, o + 13 * S), "%d%%" % round(sig * 100), font("Bold", 12), st["sig"][0] if st["key"] in DARK else st["sig"][1], anchor="rm", shade=None)
        if key == "kira":
            chip, cp = panel(64, 20, st, c=5, rim=2, tone=st["ally"])
            cd = ImageDraw.Draw(chip)
            text(cd, (cp * S + 32 * S, cp * S + 10 * S), "TAUNT 1", font("ExtraBold", 12), st["ink"], anchor="mm", shade=None)
            p.alpha_composite(chip, (o + 196 * S - cp * S, o + 4 * S - cp * S))
        piece = fin(p)
        if dim:
            piece.putalpha(piece.split()[3].point(lambda v: int(v * 0.8)))
        canvas.alpha_composite(piece, (x - pad, y - pad))
        lv = badge(LEVEL, 26, st)
        put(canvas, lv, x - 8, y - 8)
        y += 70


def skillbar(canvas, st, chosen=1, dim=False):
    """Nine cells: the key on the corner, the cost in the icon's own corner, the name under it."""
    lay = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    base, pad = panel(860, 134, st, c=12, rim=6)
    put(lay, base, 530, 938, pad)
    d1 = ImageDraw.Draw(lay)
    x = 530 + (860 - (9 * 72 + 8 * 20 + 16)) // 2
    for i, (g, el, name, cost) in enumerate(SKILLS):
        if i == 6:
            x += 16
        up = 12 if i == chosen else 0
        y = 956 - up
        locked = g == "lock"
        waiting = g == "inferno"
        if i == chosen:
            fr, fp = panel(84, 84, st, c=11, rim=5, tone=st["accent"], glow=st["accent"])
            put(lay, fr, x - 6, y - 6, fp)
        cell = icon(g, 72, st, el, dim=True if locked else "low" if waiting else False)
        if st.get("deep"):                                   # a cell stands on the bar; the chosen one stands higher
            put(lay, hud3.shadow_of(cell, **(hud3.CELL_SHADOW_UP if up else hud3.CELL_SHADOW)), x - 12, y - 12)
        put(lay, cell, x, y)
        put(lay, badge(str(i + 1), 26, st, tone=None if not locked else (120, 122, 130)), x - 10, y - 10)
        mana = cost.replace("+", "").isdigit()
        if not locked:
            cw = 34 if len(cost) <= 2 else 44
            chip, cp = panel(cw, 20, st, c=4, rim=2)
            cd = ImageDraw.Draw(chip)
            dark = st["key"] in DARK
            colour = (st["mp"][0] if dark else st["mp"][1]) if mana else (st["sig"][0] if dark else st["sig"][1]) if "%" in cost else st["ink"]
            text(cd, (cp * S + cw * S / 2, cp * S + 10 * S), cost, font("ExtraBold", 12), colour, anchor="mm", shade=None)
            put(lay, chip, x + (72 - cw) // 2, y + 72 - 9, cp)
        if waiting:
            put(lay, bar(60, 6, st, float(cost.strip("%")) / 100.0, st["sig"], slant=2), x + 6, y + 6)
        label = name if not locked else cost
        if st["key"] in DARK:
            d1.text((x + 36 + 1, 956 + 72 + 23 + 1), label, font=ImageFont.truetype(hud3.INTER % "SemiBold", 13), fill=(0, 0, 0, 255), anchor="mm")
        d1.text((x + 36, 956 + 72 + 23), label, font=ImageFont.truetype(hud3.INTER % ("Bold" if i == chosen else "SemiBold"), 13),
                fill=(st["dim"] if locked else st["accent"] if i == chosen and st["key"] in DARK else st["ink"]) + (255,), anchor="mm")
        x += 92
    if dim:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * 0.42)))
    canvas.alpha_composite(lay)


def card(canvas, st):
    """The chosen skill, read at a glance: what it does as lines of label and value, then one line of words."""
    dark = st["key"] in DARK
    p, pad = panel(452, 262, st, c=12, rim=6)
    d = ImageDraw.Draw(p)
    o = pad * S
    p.alpha_composite(icon("fireball", 72, st, "fire"), (o + 14 * S, o + 12 * S))
    if st.get("rich"):
        hud3.gilt(p, (o + 100 * S, o + 8 * S), "Fireball", font("display", 32))
    else:
        text(d, (o + 100 * S, o + 8 * S), "Fireball", font("display", 32), st["num"] if dark else st["ink"], shade=(0, 0, 0, 120) if dark else None)
    text(d, (o + 102 * S, o + 54 * S), "SKILL  ·  FIRE", font("SemiBold", 12), st["dim"], shade=None, spacing=S)
    d.line([(o + 18 * S, o + 92 * S), (o + 434 * S, o + 92 * S)], fill=st["line"] + (150,), width=S)
    fire = (255, 150, 70) if dark else (190, 70, 24)
    blue = st["mp"][0] if dark else st["mp"][1]
    y = o + 102 * S
    for g, label, value, colour in [("strike", "Damage", "1.6 x Magic", fire), ("drop", "Cost", "10 mana", blue),
                                    ("arrow", "Target", "One enemy", st["ink"]), ("flame", "Burn", "35% chance, 2 turns", fire)]:
        p.alpha_composite(glyph(g, 16, top=colour, bot=tuple(int(v * 0.72) for v in colour)), (o + 20 * S, y + 2 * S))
        text(d, (o + 46 * S, y), label, font("SemiBold", 15), st["dim"], shade=None)
        text(d, (o + 120 * S, y), "»", font("Bold", 15), st["dim"], shade=None)
        text(d, (o + 140 * S, y), value, font("Bold", 15), colour, shade=None)
        y += 25 * S
    d.line([(o + 18 * S, o + 208 * S), (o + 434 * S, o + 208 * S)], fill=st["line"] + (150,), width=S)
    text(d, (o + 20 * S, o + 220 * S), "Click an enemy", font("Bold", 15), st["accent"] if dark else st["line_lo"], shade=None)
    text(d, (o + 432 * S, o + 222 * S), "Right-click repeats", font("Medium", 12), st["dim"], anchor="ra", shade=None)
    put(canvas, p, 1444, 804, pad)


def foe_plate(canvas, st, meta, key, aimed=False, hp=None, ghost=None, status=None, back=False, spot=None):
    """spot: the plate's top middle, when it cannot sit over its unit (another unit stands there)."""
    if back:
        lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        foe_plate(lay, st, meta, key, aimed, hp, ghost, status, spot=spot)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * 0.34)))
        canvas.alpha_composite(lay)
        return
    name, cur, top, intent, at = FOES[key]
    cur = hp if hp is not None else cur
    u = meta[key]
    cx = (u["box"][0] + u["box"][2]) / 2
    w, h = (252, 60) if aimed else (204, 46)
    w += max(0, len(name) - 8) * (9 if aimed else 8)
    x, y = cx - w / 2, u["box"][1] - h - (34 if aimed else 20)
    if spot:
        x, y = spot[0] - w / 2, spot[1]
    p, pad = panel(w, h, st, c=8, rim=4, tone=st["accent"] if aimed else st["enemy"], glow=st["accent"] if aimed else None, seed=len(key), hue="foe")
    d = ImageDraw.Draw(p)
    o = pad * S
    text(d, (o + 26 * S, o + (7 if aimed else 5) * S), name, font("Bold", 16 if aimed else 14), st["ink"], shade=(0, 0, 0, 120) if st["key"] in DARK else None)
    bw = w - 84 if aimed else w - 70
    p.alpha_composite(bar(bw, 12 if aimed else 9, st, cur / top, st["hp"], ghost=ghost), (o + 24 * S, o + (33 if aimed else 27) * S))
    if aimed:
        text(d, (o + (w - 70) * S, o + 9 * S), "%d" % cur, font("ExtraBold", 16), st["ink"], anchor="ra", shade=None)
        text(d, (o + (w - 70) * S, o + 13 * S), "/%d" % top, font("SemiBold", 12), st["dim"], shade=None)
    p.alpha_composite(icon(intent, 30 if aimed else 26, st, "plain"), (o + (w - 40 if aimed else w - 36) * S, o + (22 if aimed else 12) * S))
    put(canvas, p, x, y, pad)
    put(canvas, badge(LEVEL, 28, st, tone=st["enemy"]), x - 8, y + h / 2 - 14)
    tk = fin(token(at, 22, 26, st, 0))
    canvas.alpha_composite(tk, (int(x + w - 18), int(y - 12)))
    if status:
        chip, cp = panel(72, 22, st, c=5, rim=2, tone=(255, 150, 70))
        cd = ImageDraw.Draw(chip)
        chip.alpha_composite(glyph("flame", 13, top=(255, 200, 90), bot=(240, 110, 40)), (cp * S + 6 * S, cp * S + 4 * S))
        text(cd, (cp * S + 23 * S, cp * S + 11 * S), status, font("ExtraBold", 12), st["ink"], anchor="lm", shade=None)
        put(canvas, chip, x + 24, y + h + 4, cp)
    return x, y, w, h


def aim_marks(canvas, st, box, colour):
    """Corner brackets round the unit the player is aiming at, and a pointer above it."""
    d = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = box[0] - 14, box[1] - 10, box[2] + 14, box[3] + 12
    n = 22
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        for off, col, wdt in ((2, (0, 0, 0, 150), 7), (0, colour + (255,), 4)):
            d.line([(cx + sx * n, cy + off), (cx, cy + off), (cx, cy + sy * n + off)], fill=col, width=wdt, joint="curve")


def cursor(canvas, x, y):
    d = ImageDraw.Draw(canvas)
    pts = [(x, y), (x, y + 26), (x + 7, y + 20), (x + 12, y + 31), (x + 17, y + 29), (x + 12, y + 18), (x + 21, y + 18)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))


def ribbon(canvas, st, words, y=170, w=420):
    p, pad = panel(w, 54, st, c=14, rim=5, tone=st["accent"], glow=st["accent"])
    d = ImageDraw.Draw(p)
    if st.get("rich"):
        hud3.gilt(p, (pad * S + w * S / 2, pad * S + 25 * S), words, font("display", 30), anchor="mm", spacing=5 * S)
    else:
        text(d, (pad * S + w * S / 2, pad * S + 25 * S), words, font("display", 30), st["num"] if st["key"] in DARK else st["ink"], anchor="mm",
             shade=(0, 0, 0, 140) if st["key"] in DARK else None, spacing=5 * S)
    put(canvas, p, (FW - w) / 2, y, pad)


# ------------------------------------------------------------------------------------------------ the screens
def screen_turn(key):
    st = LOOKS[key]
    hud3.title_font(st)
    canvas, meta, masks = load()
    bodies = all_bodies(masks)
    you, wolf = meta["you"], meta["wolf"]
    ground_ring(canvas, you["feet"], 62, st["accent"] if key in DARK else (255, 214, 110), bodies)
    ground_ring(canvas, wolf["feet"], 96, (236, 70, 64), bodies)
    outline(canvas, masks["you"], (255, 220, 120), width=3, soft=6)
    outline(canvas, masks["wolf"], (255, 84, 72), width=3, soft=6)
    shade = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    g = np.zeros((FH, FW), np.float32)
    g[:210] = np.linspace(0.42, 0, 210)[:, None]
    g[760:] = np.linspace(0, 0.5, FH - 760)[:, None]
    shade.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
    canvas.alpha_composite(shade)
    for k in ("boar", "goblin"):
        foe_plate(canvas, st, meta, k)
    foe_plate(canvas, st, meta, "wolf", aimed=True)
    aim_marks(canvas, st, wolf["box"], (255, 84, 72))
    rail(canvas, st)
    party(canvas, st)
    skillbar(canvas, st)
    card(canvas, st)
    cursor(canvas, wolf["box"][0] + 150, wolf["box"][1] + 96)
    canvas.convert("RGB").save(OUT + "screen_turn_%s.jpg" % key, quality=92, subsampling=0)
    print("turn", key)


def screen_now():
    """0.1.2's interface as the recording shows it: flat boxes, plain words, at the sizes measured."""
    canvas, meta, masks = load()
    d = ImageDraw.Draw(canvas)
    f = lambda px, kind="Bold": ImageFont.truetype(hud3.INTER % kind, px)
    x = 12
    for name, side in ORDER:
        label = {"goblin": "Goblin", "you": "Mage", "boar": "Boar", "kira": "Kira", "wolf": "Wolf", "bear": "Bear", "owl": "Owl"}[name]
        col = (212, 170, 70, 255) if name == "you" else (92, 26, 36, 255) if side else (30, 44, 70, 255)
        d.rectangle([x, 12, x + 90, 42], fill=col)
        d.text((x + 6, 19), label, font=f(14), fill=(255, 255, 255, 255))
        x += 96
    d.rectangle([12, 48, 340, 74], fill=(26, 34, 52, 240))
    d.text((20, 52), "Your turn: Mage", font=f(15), fill=(232, 190, 80, 255))
    for k, (name, cur, top, intent, at) in FOES.items():
        u = meta[k]
        cx = (u["box"][0] + u["box"][2]) / 2
        move = {"strike": "Bite", "arrow": "Shot"}[intent]
        who = {"kira": "Kira", "you": "Mage", "bear": "Bear"}[at]
        s = "%s  %d/%d  [%s > %s]" % (name, cur, top, move, who)
        d.text((cx + 1, u["box"][1] - 21), s, font=f(13, "SemiBold"), fill=(0, 0, 0, 120), anchor="mm")
        d.text((cx, u["box"][1] - 22), s, font=f(13, "SemiBold"), fill=(226, 226, 226, 235), anchor="mm")
    for k, name in (("you", "Mage"), ("kira", "Kira"), ("bear", "Bear"), ("owl", "Owl")):
        u = meta[k]
        row = [p for p in PARTY if p[0] == k][0]
        cx = (u["box"][0] + u["box"][2]) / 2
        d.text((cx, u["box"][1] - 16), "%s  %d/%d" % (name, row[3], row[4]), font=f(13, "SemiBold"), fill=(226, 226, 226, 235), anchor="mm")
    y = 826
    for key, name, role, hp, hpmax, mp, mpmax, sig in PARTY:
        d.rectangle([12, y, 312, y + 54], fill=(20, 28, 44, 235))
        if key == "you":
            d.rectangle([12, y, 15, y + 54], fill=(232, 190, 80, 255))
        d.text((22, y + 5), name, font=f(15), fill=(255, 255, 255, 255))
        d.text((182, y + 6), "%d/%d" % (hp, hpmax), font=f(12), fill=(255, 255, 255, 255))
        d.rectangle([22, y + 26, 302, y + 35], fill=(70, 18, 24, 255))
        d.rectangle([22, y + 26, 22 + 280 * hp / hpmax, y + 35], fill=(214, 48, 54, 255))
        d.rectangle([22, y + 38, 22 + 280 * mp / mpmax, y + 43], fill=(58, 130, 230, 255))
        d.rectangle([22, y + 46, 22 + 280 * sig, y + 49], fill=(232, 190, 80, 255))
        y += 60
    d.rectangle([326, 896, 992, 962], fill=(20, 28, 44, 235))
    d.text((336, 902), "Fireball", font=f(16), fill=(232, 190, 80, 255))
    d.text((780, 904), "2 potions", font=f(12), fill=(240, 150, 150, 255))
    d.text((336, 924), "10 mana · Magic x1.6 on one enemy · burn 35%", font=f(13, "SemiBold"), fill=(255, 255, 255, 255))
    d.text((336, 943), "Click an enemy.", font=f(12, "SemiBold"), fill=(150, 190, 255, 255))
    x = 326
    flat = [("Strike", "free"), ("Fireball", "10 mana"), ("Frost Bolt", "12 mana"), ("", ""), ("", ""), ("", ""), ("Guard", "+7 mana"), ("Inferno", "30%"), ("Potion", "2 left")]
    for i, (name, cost) in enumerate(flat):
        col = (150, 124, 70, 255) if i == 1 else (16, 20, 30, 235) if not name else (28, 40, 60, 235)
        d.rectangle([x, 968, x + 70, 1040], fill=col)
        d.text((x + 4, 971), str(i + 1), font=f(11), fill=(232, 190, 80, 255))
        d.text((x + 4, 996), name, font=f(12), fill=(255, 255, 255, 255) if name != "Inferno" else (130, 130, 130, 255))
        d.text((x + 4, 1023), cost, font=f(10, "SemiBold"), fill=(120, 170, 255, 255))
        x += 74
    for i, (a, b) in enumerate((("Creative Tools", "B"), ("Inventory", "TAB"), ("Map", "M"))):
        yy = 924 + i * 42
        d.text((1832, yy), a, font=f(14, "SemiBold"), fill=(255, 255, 255, 235), anchor="ra")
        d.rectangle([1842, yy - 4, 1842 + 14 + 9 * len(b), yy + 22], fill=(52, 60, 110, 255))
        d.text((1849, yy), b, font=f(13), fill=(255, 255, 255, 255))
    canvas.convert("RGB").save(OUT + "screen_now.jpg", quality=92, subsampling=0)
    print("now")


def add(buf, lay):
    """Light laid over the picture: a float RGB layer added, never past white."""
    np.minimum(buf + lay, 1.0, out=buf)


def blob(cx, cy, rx, ry, colour, power=1.0, fall=2.0):
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    a = np.clip(1 - r, 0, 1) ** fall * power
    return a[..., None] * (np.array(colour, np.float32) / 255.0)[None, None, :]


CELL = 3                                   # an effect's texel on this screen. The game's own effect sprites are 32, 64
                                           # and 128 px a frame; at this lens a block is about 180 px wide, so a sprite
                                           # drawn 64 texels to the block shows 3 px a texel (and one at 32, 6).


def hit_on(stage, meta, masks, st, caster="you", target="wolf", origin=None, land=None, number="20", number_at=None,
           hp=23, ghost=1.0, status="BURN 2", back=("boar", "goblin"), spots=None, now="you", round_no=2, seed=5,
           size=1.0, caster_lift=1.0, origin_glow=60, undo_tint=0.0, shade=0.74):
    """A Fireball landing, layered over any stage: the stage dims, light falls on the floor and on the target, a rim
    flashes, the burst stands behind the target in painted sprites (vfx3.py), flame, sparks and clods fly, a scorch
    and a ring lie on the floor, the number comes last. origin is
    where the bolt left from, land where it struck; spots are named places for plates that cannot sit over their unit;
    size fits the burst to its target; undo_tint (0 to 1) takes a colour the frame itself laid on the target back
    out of it, for a frame of the game that carries today's flat tint; shade is how dark the target stands."""
    spots = spots or {}
    rng = np.random.default_rng(seed)
    tgt, you = meta[target], meta[caster]
    hx, hy = land or (tgt["box"][0] + 62, (tgt["box"][1] + tgt["box"][3]) / 2 + 2)
    ox, oy = origin or (you["box"][0] + 80, you["box"][1] + 16)
    buf = np.asarray(stage.convert("RGB"), np.float32) / 255.0
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    far = np.minimum(np.sqrt(((xx - hx) / 1500) ** 2 + ((yy - hy) / 900) ** 2),
                     np.sqrt(((xx - ox) / 900) ** 2 + ((yy - oy - 120) / 700) ** 2) + 0.12)
    buf *= (0.50 + 0.50 * np.clip(1 - far, 0, 1) ** 1.5)[..., None]                 # the stage dims away from the caster and the hit
    bodies = np.asarray(all_bodies(masks), np.float32)[..., None] / 255.0
    wm = np.asarray(masks[target], np.float32)[..., None] / 255.0
    fx_, fy_ = tgt["feet"]
    k = size
    scorch = blob(fx_ - 30 * k, fy_ + 4, 150 * k, 40 * k, (255, 255, 255), 0.55, 1.2)[..., :1] * (1 - bodies)
    buf *= 1 - scorch * 0.75
    add(buf, blob(fx_ - 30 * k, fy_ + 6, 330 * k, 92 * k, (255, 150, 50), 0.70, 1.6) * (1 - bodies))   # light thrown on the floor
    own = buf                                                                        # the target: still itself and a shade darker,
    if undo_tint > 0:                                                               # for it stands against its own burst
        grey = (buf * np.array([0.30, 0.59, 0.11])).sum(axis=2, keepdims=True)       # (a flat tint taken out: what is left of the
        inside = grey[wm[..., 0] > 0.5]                                              # coat's own light and dark, spread again)
        lo, hi = np.percentile(inside, 4), np.percentile(inside, 97)
        coat = np.clip((grey - lo) / max(1e-3, hi - lo), 0, 1) ** 1.25 * np.array([0.60, 0.62, 0.68]) + 0.04
        own = buf * (1 - undo_tint) + coat * undo_tint
    buf[:] = buf * (1 - wm) + np.clip(own * np.array([1.0, 0.92, 0.89]) * shade + np.array([0.035, 0.012, 0.0]), 0, 1) * wm
    ym = np.asarray(masks[caster], np.float32)[..., None] / 255.0
    buf[:] = buf * (1 - ym) + np.clip(buf * (1 + 0.08 * caster_lift) + np.array([0.10, 0.06, 0.0]) * caster_lift, 0, 1) * ym
    canvas = Image.fromarray((np.clip(buf, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    outline(canvas, masks[target], (255, 255, 255), width=4, soft=9, strength=1.0)        # the rim flash
    outline(canvas, masks[target], (255, 170, 60), width=9, soft=12, strength=0.45)
    buf = np.asarray(canvas.convert("RGB"), np.float32) / 255.0
    arc = 0.07 * math.hypot(hx - ox, hy - oy)                                        # a bolt flies nearly straight
    path = lambda t: (ox + (hx - ox) * t, oy + (hy - oy) * t - arc * math.sin(math.pi * t))
    add(buf, blob(hx, hy - 20 * k, 330 * k, 270 * k, (255, 136, 40), 0.42, 1.7))         # the air round the burst glows
    add(buf, blob(ox, oy, origin_glow * 1.5, origin_glow * 1.5, (255, 170, 70), 0.55, 1.6))   # the caster's hand or staff still lit
    for i in range(10):                                                              # and the air the bolt came through
        px, py = path(0.15 + 0.085 * i)
        add(buf, blob(px, py, (30 + 9 * i) * k, (22 + 6 * i) * k, (255, 130, 40), 0.20 + 0.02 * i, 1.5))
    canvas = Image.fromarray((np.clip(buf, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lit = canvas.copy()
    body_l = all_bodies(masks)
    C = CELL
    # the effect itself: painted sprites, cel-shaded in a few flat tones, as the game's own are (vfx3.py)
    vfx3.stamp(canvas, vfx3.scorch(int(156 * k)), fx_ - 16 * k, fy_ + 4, cell=C, hide=body_l, keep=0.0)      # on the floor
    vfx3.stamp(canvas, vfx3.ring(int(176 * k), seed=seed), fx_ - 16 * k, fy_ + 2, cell=C, hide=body_l, keep=0.0)
    for i in range(3):                                                              # behind the target: the first smoke,
        n_ = int(rng.integers(22, 32) * k)
        vfx3.stamp(canvas, vfx3.puff(n_, seed + 40 + i, tones=((70, 54, 50), (104, 86, 78), (140, 122, 110)), alpha=190),
                   hx + rng.uniform(-120, 130) * k, hy - rng.uniform(150, 215) * k, cell=C)
    (ax, ay), (bx, by) = path(0.985), path(1.0)                                    # the bolt's tail, lying the way it came in,
    th = math.degrees(math.atan2(-(ax - bx), -(ay - by)))
    n_ = int(min(120, 0.62 * math.hypot(hx - ox, hy - oy) / C))
    tail = vfx3.turn(vfx3.tongue(n_, seed + 7, sway=0.45, fat=min(0.5, 20.0 / max(1, n_ // 2))), th)   # long, never fat
    ux, uy = (ax - bx) / math.hypot(ax - bx, ay - by), (ay - by) / math.hypot(ax - bx, ay - by)
    vfx3.stamp(canvas, tail, hx + ux * n_ * C * 0.5, hy + uy * n_ * C * 0.5, cell=C)
    R = 168 * k
    for i in range(9):                                                              # flame thrown out of it,
        th = math.radians(-112 + 224 * i / 8 + rng.uniform(-11, 11))                # (an angle from straight up)
        n_ = int(rng.uniform(20, 54) * k * (1.0 - 0.25 * abs(math.sin(th))))
        dx, dy = -math.sin(th), -math.cos(th)
        dist = R * rng.uniform(0.52, 0.74) + n_ * C / 2
        vfx3.stamp(canvas, vfx3.turn(vfx3.tongue(n_, seed + 60 + i, sway=1.3), math.degrees(th)), hx + dx * dist, hy + dy * dist * 0.88, cell=C)
    vfx3.stamp(canvas, vfx3.blast(int(122 * k) // 2 * 2, 0.30, seed=seed), hx, hy, cell=C)                 # and the blast
    canvas.paste(lit, (0, 0), masks[target])                                        # the target stands in front of its own burst
    for i in range(6):                                                              # in front: wisps where the bolt flew,
        px, py = path(0.16 + 0.085 * i)
        vfx3.stamp(canvas, vfx3.puff(int(7 + 1.6 * i), seed + 80 + i, tones=((88, 64, 56), (128, 100, 88), (168, 142, 124)), alpha=120 + 12 * i),
                   px + rng.uniform(-8, 8), py + rng.uniform(-8, 8), cell=C)
    for i, n_ in enumerate((13, 17)):                                               # a flame still in the caster's hand,
        vfx3.stamp(canvas, vfx3.tongue(n_, seed + 95 + i), ox - 7 + 12 * i, oy + 6, cell=C, anchor="mb")
    for i in range(5):                                                              # small fires at the target's feet
        vfx3.stamp(canvas, vfx3.tongue(int(rng.integers(12, 22) * k), seed + 100 + i), fx_ + rng.uniform(-150, 120) * k, fy_ + rng.uniform(4, 26) * k,
                   cell=C, anchor="mb")
    d = ImageDraw.Draw(canvas)

    def texel(px, py, colour, n_=1):
        x0, y0 = int(px // C * C), int(py // C * C)
        d.rectangle([x0, y0, x0 + n_ * C - 1, y0 + n_ * C - 1], fill=colour + (255,))

    for i in range(52):                                                             # sparks: a bright head, a tail cooling behind it
        a = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(1.0, 2.25) * R
        px, py = hx + L * math.cos(a), hy + L * math.sin(a) * 0.80 - rng.uniform(0, 46)
        big = 2 if i % 5 == 0 else 1
        for j, col in ((3, (150, 30, 14)), (2, (226, 84, 20)), (1, (255, 170, 50))):
            texel(px - j * C * big * math.cos(a), py - j * C * big * math.sin(a) * 0.80, col, big)
        texel(px, py, (255, 246, 196), big)
    for i in range(16):                                                             # embers along the bolt's path
        px, py = path(rng.uniform(0.18, 0.95))
        px, py = px + rng.normal(0, 14), py + rng.normal(0, 20)
        texel(px, py + C, (226, 84, 20))
        texel(px, py, (255, 206, 96))
    for i in range(6):                                                              # clods of the floor thrown clear, low and wide
        a = rng.choice((rng.uniform(math.pi * 1.02, math.pi * 1.22), rng.uniform(math.pi * 1.78, math.pi * 1.98)))
        L = rng.uniform(190, 330) * k
        px, py = hx + L * math.cos(a) * 1.15, fy_ - 6 + L * math.sin(a) * 0.62
        s_ = int(rng.integers(1, 3)) * C
        px, py = px // C * C, py // C * C
        col = [(112, 78, 50), (84, 58, 38), (140, 100, 62)][i % 3]
        d.rectangle([px, py, px + s_ * 2 - 1, py + s_ * 2 - 1], fill=col + (255,), outline=(40, 26, 18, 255))
        d.rectangle([px + 1, py + 1, px + s_ * 2 - 2, py + s_ // 2], fill=tuple(min(255, v + 34) for v in col) + (255,))
        d.rectangle([px + s_ * 2 - C, py + s_ // 2 + 1, px + s_ * 2 - 2, py + s_ * 2 - 2], fill=tuple(int(v * 0.7) for v in col) + (255,))
    outline(canvas, masks[target], (255, 255, 255), width=3, soft=5, strength=0.9)       # the rim again, over the burst
    for k in back:
        foe_plate(canvas, st, meta, k, back=True, spot=spots.get(k))
    foe_plate(canvas, st, meta, target, aimed=True, hp=hp, ghost=ghost, status=status, spot=spots.get(target))
    rail(canvas, st, now=now, round_no=round_no, label="ACTING", centre=(now != "you"))
    ribbon(canvas, st, "FIREBALL", y=170 if now == "you" else 178)
    num = Image.new("RGBA", (360 * S, 220 * S), (0, 0, 0, 0))                       # the number: big, in the element's colour, tilted
    nd = ImageDraw.Draw(num)
    f = font("display", 124)
    for dx in range(-6, 7, 2):
        for dy in range(-6, 7, 2):
            nd.text((180 * S + dx * S, 104 * S + dy * S), number, font=f, fill=(38, 12, 6, 255), anchor="mm")
    face = Image.new("L", num.size, 0)
    ImageDraw.Draw(face).text((180 * S, 104 * S), number, font=f, fill=255, anchor="mm")
    grad = Image.fromarray(np.clip(hud3.vgrad(num.width, num.height, (255, 250, 214), (255, 122, 30)), 0, 255).astype(np.uint8))
    num.paste(grad, (0, 0), face)
    num = fin(num).rotate(7, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(num, tuple(int(v) for v in (number_at or (tgt["box"][2] - 250, tgt["box"][1] - 300))))
    party(canvas, st, now=now, dim=True)
    skillbar(canvas, st, dim=True)
    return canvas


def screen_hit(key="hewn"):
    st = LOOKS[key]
    hud3.title_font(st)
    stage, meta, masks = load("_cast")
    canvas = hit_on(stage, meta, masks, st)
    canvas.convert("RGB").save(OUT + "screen_hit.jpg", quality=92, subsampling=0)
    print("hit", key)


def looks_strip():
    """The three looks' lower thirds under one another, for choosing."""
    f = ImageFont.truetype(hud3.INTER % "Bold", 30)
    rows = [("hewn", "A  Hewn: iron and gold, cut in block steps"), ("forged", "B  Forged: iron and gold, cut corners and diamonds"),
            ("carved", "C  Carved: stone and parchment, block steps")]
    sheet = Image.new("RGB", (FW, 3 * 386), (18, 18, 24))
    d = ImageDraw.Draw(sheet)
    for i, (key, label) in enumerate(rows):
        d.text((24, i * 386 + 10), label, font=f, fill=(240, 232, 210))
        sheet.paste(Image.open(OUT + "screen_turn_%s.jpg" % key).crop((0, 750, FW, FH)), (0, i * 386 + 56))
    sheet.save(OUT + "looks_strip.jpg", quality=90)
    print("looks")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("now", "all"):
        screen_now()
    if what in ("turn", "all"):
        for key in LOOKS:
            screen_turn(key)
    if what in ("hit", "all"):
        screen_hit()
    if what in ("looks", "turn", "all"):
        looks_strip()
