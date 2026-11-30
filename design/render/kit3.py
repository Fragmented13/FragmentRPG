"""Look A (Hewn) as the game's own textures: every piece the fight's interface is built from, cut out of hud3.py's
drawings, at 1x and @2x, with a manifest (kit.json: each piece's size and 9-slice border) for tools/hud_ui.py.

python3 kit3.py [folder]     default: assets/Common/UI/Custom/Hud/FragmentRPG/Kit (the plugin's own pack)
python3 kit3.py sheet        every piece on one sheet, to look the kit over (out/p3/kit_export.png)

Frames are 9-slice sources: small squares whose corners hold the whole stepped corner and its ornament; the game
stretches the middle. Words in the title face are baked, because the client draws only its own two fonts.
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
import hud3
from hud3 import S, HEWN, OUT, panel, bar, badge, token, sprite, sprite_cell, font, fin, HEADS

ST = HEWN
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "..", "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Kit")
# key: (sprite, element)          the test fight's moves; a move with no picture yet shows Skill_Strike
SKILLS = {"Strike": ("strike", "plain"), "Fireball": ("fireball", "fire"), "FrostBolt": ("frost", "ice"),
          "Guard": ("guard", "guard"), "Inferno": ("inferno", "sig"), "Potion": ("potion", "item"),
          "Maul": ("claw", "earth"), "Roar": ("roar", "earth"), "Bite": ("claw", "plain"), "Shot": ("arrow", "plain"),
          "HeavySwing": ("axe", "plain"), "Chop": ("axe", "plain"), "Lock": ("lock", "lock")}
WORDS = ["Strike", "Fireball", "Frost Bolt", "Guard", "Inferno", "Potion", "Maul", "Roar", "Bite", "Shot",
         "Heavy Swing", "Chop", "Victory", "Defeat"]


def frame(w, h, **o):
    """A panel without the soft shadow round it: what a 9-slice source needs."""
    p, pad = panel(w, h, ST, **o)
    return p.crop((pad * S, pad * S, (pad + w) * S, (pad + h) * S))


def word(text, px, colour, caps=False, shade=(0, 0, 0, 150)):
    f = font("display", px)
    gap = 5 * S if caps else 0
    text = text.upper() if caps else text
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    w = int(sum(d0.textlength(ch, font=f) for ch in text) + gap * (len(text) - 1)) + 6 * S
    h = int(px * S * 1.36)
    im = Image.new("RGBA", (w + (w % 2), h + (h % 2)), (0, 0, 0, 0))
    hud3.text(ImageDraw.Draw(im), (2 * S, int(px * S * 0.12)), text, f, colour, shade=shade, spacing=gap)
    return im


def pieces():
    hud3.title_font(ST)
    gold, foe = ST["accent"], ST["enemy"]
    out = {}                                               # name: (image drawn at S, border or 0)
    out["Frame"] = (frame(80, 80, c=10, rim=5, ornate=True), 26)
    out["FrameGold"] = (frame(80, 80, c=10, rim=5, tone=gold, ornate=True), 26)
    out["FrameBig"] = (frame(96, 96, c=12, rim=6, ornate="big"), 30)
    out["PlateFoe"] = (frame(48, 46, c=8, rim=4, tone=foe, ornate=False), 14)
    out["PlateAim"] = (frame(64, 60, c=8, rim=4, tone=gold, ornate=True), 24)
    out["Ribbon"] = (frame(60, 54, c=14, rim=5, tone=gold, ornate=False), 18)
    out["Tag"] = (frame(24, 20, c=4, rim=2, ornate=False), 7)
    out["TagGold"] = (frame(40, 26, c=6, rim=3, tone=gold, ornate=False), 10)
    out["TagAlly"] = (frame(24, 20, c=5, rim=2, tone=ST["ally"], ornate=False), 7)
    out["TagFire"] = (frame(24, 22, c=5, rim=2, tone=(255, 150, 70), ornate=False), 7)
    out["Rail"] = (frame(16, 10, c=3, rim=3, ornate=False), 4)
    out["SlotOn"] = (frame(84, 84, c=11, rim=5, tone=gold, ornate=False), 0)
    key = Image.new("RGBA", (40 * S, 11 * S), (0, 0, 0, 0))   # the keystone that sits on a big panel's top edge
    kd = ImageDraw.Draw(key)
    for (x0, y0, x1, y1) in ((0, 0, 40 * S - 1, 7 * S), (11 * S, 6 * S, 29 * S - 1, 11 * S - 1)):
        kd.rectangle([x0, y0, x1, y1], fill=ST["line"] + (255,), outline=ST["rim_edge"] + (255,), width=S)
        kd.line([(x0 + S, y0 + S), (x1 - S, y0 + S)], fill=ST["line_hi"] + (255,), width=S)
        kd.line([(x0 + S, y1 - S), (x1 - S, y1 - S)], fill=ST["line_lo"] + (255,), width=S)
    out["Keystone"] = (key, 0)
    for name, (sp, el) in SKILLS.items():
        out["Skill_" + name] = (sprite_cell(sp, 72, ST, el, dim=(sp == "lock")), 0)
    for n in range(1, 10):
        out["Key_%d" % n] = (badge(str(n), 26, ST), 0)
        out["KeyOff_%d" % n] = (badge(str(n), 26, ST, tone=(120, 122, 130)), 0)
    out["Badge"] = (badge("", 26, ST), 0)
    out["BadgeFoe"] = (badge("", 28, ST, tone=foe), 0)
    for name, h, colours in (("Hp", 15, ST["hp"]), ("Mp", 8, ST["mp"]), ("Sig", 6, ST["sig"]), ("FoeHp", 9, ST["hp"]), ("AimHp", 12, ST["hp"])):
        out["Track" + name] = (bar(24, h, ST, 0.0, colours), 3)
        out["Fill" + name] = (bar(24, h, ST, 1.0, colours).crop((S, S, 23 * S, (h - 1) * S)), 2)
    out["FillLost"] = (bar(24, 15, ST, 0.0, ST["hp"], ghost=1.0).crop((S, S, 23 * S, 14 * S)), 2)
    for name, side, now, w, h in (("Ally", 0, False, 70, 90), ("Foe", 1, False, 70, 90), ("NowAlly", 0, True, 92, 118), ("NowFoe", 1, True, 92, 118)):
        out["Pennant_" + name] = (token("x", w, h, ST, side, now=now, kind="none"), 0)
    veil = token("x", 70, 90, ST, 0, kind="none")
    dark = Image.new("RGBA", veil.size, (10, 10, 16, 0))
    dark.putalpha(veil.split()[3].point(lambda v: v * 96 // 255))
    out["Pennant_Done"] = (dark, 0)
    for k in HEADS:
        out["Head_" + k.capitalize()] = (sprite("h_" + k).resize((48 * S, 48 * S), Image.NEAREST), 0)
        out["HeadBig_" + k.capitalize()] = (sprite("h_" + k).resize((72 * S, 72 * S), Image.NEAREST), 0)
    for w in WORDS:
        out["Word_" + w.replace(" ", "")] = (word(w, 32, ST["num"]), 0)
        out["Caps_" + w.replace(" ", "")] = (word(w, 30, ST["num"], caps=True), 0)
    for n in range(10):
        out["Digit_%d" % n] = (word(str(n), 34, ST["num"]), 0)
    return out


def export(folder):
    os.makedirs(folder, exist_ok=True)
    manifest = {}
    for name, (im, border) in pieces().items():
        im.save(os.path.join(folder, name + "@2x.png"))
        small = fin(im)
        small.save(os.path.join(folder, name + ".png"))
        manifest[name] = {"w": small.width, "h": small.height, "border": border}
    json.dump(manifest, open(os.path.join(folder, "kit.json"), "w"), indent=1, sort_keys=True)
    print(len(manifest), "pieces in", os.path.normpath(folder))


def sheet():
    ps = pieces()
    W = 1900
    im = Image.new("RGBA", (W, 900), (58, 92, 60, 255))
    d = ImageDraw.Draw(im)
    x = y = 10
    rowh = 0
    for name, (p, border) in ps.items():
        q = fin(p)
        if x + q.width + 10 > W:
            x, y, rowh = 10, y + rowh + 20, 0
        im.alpha_composite(q, (x, y))
        d.text((x, y + q.height + 1), name[:max(6, q.width // 6)], fill=(255, 255, 255, 255))
        x += max(q.width, 40) + 10
        rowh = max(rowh, q.height)
    im.crop((0, 0, W, y + rowh + 24)).convert("RGB").save(OUT + "kit_export.png")
    print("sheet", len(ps))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else PACK
    if arg == "sheet":
        sheet()
    else:
        export(arg)
