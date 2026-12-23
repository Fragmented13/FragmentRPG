#!/usr/bin/env python3
"""What the screen shows while a journey is walked: the mark of what waits (a picture on a gold sign that slides along the top as
he turns, with its name and the steps to go), the line that says what to do now, what has just happened, and what F does here. Writes the markup and
its textures into assets/Common/UI/Custom/Hud/FragmentRPG/Way (each texture at both sizes), and src/main/resources/rpg/way.json:
the sizes world/WayHud.java places them by, with the width of every letter, so that a plate is as wide as its words.

A HUD of its own, apart from the fight's (tools/hud_ui.py): the two are shown and changed apart. Only constructs the client has
been seen to take are used (tech notes, check 11): a Group with a texture or a 9-slice, a Label's style, anchors, Visible.
The frames are drawn here, in the kit's manner (stepped corners, a dark slab, a gold line). The pictures are painted by the
picture factory (design/render/forms5.py, on lane/a3-hud on Dec 22), from the rows below:

    python3 tools/way_ui.py                                  the frames, the markup and way.json
    python3 tools/way_ui.py --pictures <a design/render>     the pictures too, with the factory of that folder
    python3 tools/way_ui.py --look <out.png>                 every piece and three moments of the screen, to look at
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Way")
DATA = os.path.join(REPO, "src", "main", "resources", "rpg", "way.json")
FONT = "/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-Bold.ttf"          # the client's own text face (2% narrower than the client draws it)

INK, DIM, GOLD, NUM = "#f2ead6", "#b9b4c4", "#ffd36b", "#ffecbe"
DARK, SLAB, SLAB2 = (10, 8, 16), (27, 24, 40), (36, 32, 52)
G1, G2, G3, G4, G5 = (106, 66, 20), (176, 116, 36), (226, 166, 60), (255, 214, 118), (255, 246, 214)

# the marks' pictures: the piece's name -> the factory's row. A name is what foot/Next.java calls the thing.
PICTURES = {
    "Fire": {"key": "WayFire", "motif": "flame", "ramp": "fire"},
    "Blades": {"key": "WayBlades", "motif": "axe", "ramp": "blood"},
    "Skull": {"key": "WaySkull", "motif": "skull", "ramp": "blood"},
    "Quiet": {"key": "WayQuiet", "motif": "eye", "ramp": "arcane"},
    "Sign": {"key": "WaySign", "motif": "sign", "ramp": "nature"},
    "Place": {"key": "WayPlace", "motif": "chest", "ramp": "gold"},
    "Voice": {"key": "WayVoice", "motif": "lantern", "ramp": "gold"},
    "Cart": {"key": "WayCart", "motif": "loaf", "ramp": "earth"},
    "Candle": {"key": "WayCandle", "motif": "sun", "ramp": "light"},
    "Road": {"key": "WayRoad", "motif": "boot", "ramp": "nature"},
}
PIC = 40                                                    # a picture's side on the screen

# ---- places on a screen of 1920 by 1080
MARK_W, MARK_H, MARK_TOP = 300, 104, 10
FRAME, FRAME_TOP = 52, 4                                    # the sign round the picture; its middle is the marks' row (foot/Guide.ROW)
LINE_TOP, LINE_H, LINE_PX, LINE_LEAST = 116, 50, 24, 320
TAG_TOP, TAG_H, TAG_PX = FRAME_TOP + FRAME + 11, 26, 18                     # the mark's words on their own small slab
TOLD_TOP, TOLD_H, TOLD_PX, TOLD_LEAST = LINE_TOP + LINE_H + 8, 36, 18, 200       # what has just happened, under what to do
HAND_W, HAND_H, HAND_BOTTOM = 660, 92, 96
PAD = 14

S = 2                                                       # drawn at the client's larger size


def steps(box, step, n):
    """The outline of a box whose corners are cut in n steps, clockwise from its left side."""
    x0, y0, x1, y1 = box
    p = []
    for i in range(n):
        p += [(x0 + i * step, y0 + (n - i) * step), (x0 + (i + 1) * step, y0 + (n - i) * step)]
    p += [(x0 + n * step, y0), (x1 - n * step, y0)]
    for i in range(n):
        p += [(x1 - (n - i) * step, y0 + (i + 1) * step), (x1 - (n - i - 1) * step, y0 + (i + 1) * step)]
    p.append((x1, y1 - n * step))
    for i in range(n):
        p += [(x1 - (i + 1) * step, y1 - (n - i) * step), (x1 - (i + 1) * step, y1 - (n - i - 1) * step)]
    p.append((x0 + n * step, y1))
    for i in range(n):
        p += [(x0 + (n - i) * step, y1 - (i + 1) * step), (x0 + (n - i - 1) * step, y1 - (i + 1) * step)]
    return p


def poly(size, box, step, n):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(steps(box, step, n), fill=255)
    return m


def fill(im, mask, top, bottom=None):
    """A mask filled with a colour, or with a ramp from top to foot."""
    w, h = im.size
    col = Image.new("RGBA", (1, h))
    b = bottom or top
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), tuple(int(round(p + (q - p) * t)) for p, q in zip(top, b)) + (255,))
    im.paste(col.resize((w, h)), (0, 0), mask)


def shadowed(size, mask, glow=None):
    """The piece's ground: a soft shadow under it, down and to the right, or a warm glow round it."""
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    if glow:
        g = mask.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.62))
        im.paste(glow + (255,), (0, 0), g)
    s = Image.new("L", size, 0)
    s.paste(mask, (3 * S, 4 * S))
    s = s.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.5))
    im.alpha_composite(Image.merge("RGBA", (Image.new("L", size, 0),) * 3 + (s,)))
    return im


def slab(w, h, glow=None, line=True):
    """A dark slab with a thin gold line inside its edge; w, h without the pad, on the screen."""
    W, H = (w + 2 * PAD) * S, (h + 2 * PAD) * S
    x0, y0, x1, y1 = PAD * S, PAD * S, W - PAD * S - 1, H - PAD * S - 1
    st = 2 * S
    im = shadowed((W, H), poly((W, H), (x0, y0, x1, y1), st, 3), glow)
    fill(im, poly((W, H), (x0, y0, x1, y1), st, 3), DARK)
    fill(im, poly((W, H), (x0 + S, y0 + S, x1 - S, y1 - S), st, 3), SLAB2, SLAB)
    if line:
        a, b = 4 * S, 4 * S + S
        ring = poly((W, H), (x0 + a, y0 + a, x1 - a, y1 - a), st, 3)
        ring.paste(0, (0, 0), poly((W, H), (x0 + b, y0 + b, x1 - b, y1 - b), st, 3))
        fill(im, ring, G4 if glow else G3, G2)
    return im


def sign():
    """The mark's own frame: a gold sign with a hole for the picture and a point at its foot, over what it means."""
    W, H = (FRAME + 2 * PAD) * S, (FRAME + 12 + 2 * PAD) * S
    x0, y0 = PAD * S, PAD * S
    x1, y1 = x0 + FRAME * S - 1, y0 + FRAME * S - 1
    st = 2 * S
    body = poly((W, H), (x0, y0, x1, y1), st, 3)
    d = ImageDraw.Draw(body)
    cx = (x0 + x1 + 1) // 2
    for i in range(5):                                      # the point, in the same steps
        half = (10 - 2 * i) * S
        d.rectangle((cx - half, y1 + i * st, cx + half - 1, y1 + (i + 1) * st), fill=255)
    im = shadowed((W, H), body, (255, 184, 70))
    fill(im, body, DARK)
    inner = poly((W, H), (x0 + S, y0 + S, x1 - S, y1 - S), st, 3)
    d = ImageDraw.Draw(inner)
    for i in range(4):
        half = (10 - 2 * i) * S - S
        d.rectangle((cx - half, y1 - S + i * st, cx + half - 1, y1 - S + (i + 1) * st), fill=255)
    fill(im, inner, G4, G2)
    lit = poly((W, H), (x0 + 2 * S, y0 + 2 * S, x1 - 2 * S, y1 - 2 * S), st, 3)
    fill(im, lit, G3, G3)
    e = (FRAME - PIC) // 2 * S
    hole = poly((W, H), (x0 + e - S, y0 + e - S, x1 - e + S, y1 - e + S), st, 2)
    fill(im, hole, DARK)
    k = ImageDraw.Draw(im)
    k.line((x0 + 8 * S, y0 + S, x1 - 8 * S, y0 + S), fill=G5 + (255,), width=S)
    return im


def arrow(left):
    """The end's sign: turn this way."""
    W, H = (24 + 2 * PAD) * S, (36 + 2 * PAD) * S
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for i in range(9):                                      # two rows of blocks meeting in a point, each four high
        x = PAD * S + abs(4 - i) * 3 * S
        d.rectangle((x, (PAD + 4 * i) * S, x + 11 * S - 1, (PAD + 4 * i + 4) * S - 1), fill=255)
    im = shadowed((W, H), m, (255, 184, 70))
    fat = m.filter(ImageFilter.MaxFilter(2 * S + 1))
    fill(im, fat, DARK)
    fill(im, m, G4, G2)
    return im if left else im.transpose(Image.FLIP_LEFT_RIGHT)


def key(letter):
    """A key's cap with its letter."""
    n = 34
    W = (n + 2 * PAD) * S
    x0, x1 = PAD * S, (PAD + n) * S - 1
    st = 2 * S
    im = shadowed((W, W), poly((W, W), (x0, x0, x1, x1), st, 2))
    fill(im, poly((W, W), (x0, x0, x1, x1), st, 2), DARK)
    fill(im, poly((W, W), (x0 + S, x0 + S, x1 - S, x1 - S), st, 2), G2, G1)
    fill(im, poly((W, W), (x0 + S, x0 + S, x1 - S, x1 - 4 * S), st, 2), G4, G3)
    f = ImageFont.truetype(FONT, 21 * S)
    ImageDraw.Draw(im).text((W // 2, W // 2 - 2 * S), letter, font=f, fill=(34, 22, 8, 255), anchor="mm")
    return im


def save(name, im, pieces, border=0):
    im.save(os.path.join(OUT, name + "@2x.png"))
    small = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    small.save(os.path.join(OUT, name + ".png"))
    pieces[name] = {"w": small.width, "h": small.height, "pad": 0 if name in PICTURES else PAD}
    if border:
        pieces[name]["border"] = border


def pictures(folder, pieces):
    sys.path.insert(0, folder)
    import forms5
    for name, row in PICTURES.items():
        save(name, forms5.status(row, PIC * 2), pieces)


# ----------------------------------------------------------------------------------------------------- the markup
def group(id_, anchor, *children, bg=None, visible=None):
    lines = ["Group #%s {" % id_, "  Anchor: (%s);" % anchor, "  LayoutMode: Full;"]
    if bg:
        lines.append("  Background: %s;" % bg)
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    for c in children:
        lines.append("")
        lines += ["  " + l if l else "" for l in c.split("\n")]
    return "\n".join(lines + ["}"])


def label(id_, anchor, px, colour, align="Center", visible=None):
    # a label that begins at the left names no alignment, as the fight's panels leave it out
    side = " HorizontalAlignment: %s," % align if align else ""
    lines = ["Label #%s {" % id_, "  Anchor: (%s);" % anchor,
             "  Style: (FontSize: %d, TextColor: %s, OutlineColor: #000000(0.6), RenderBold: true,%s VerticalAlignment: Center);" % (px, colour, side),
             '  Text: "";']
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    return "\n".join(lines + ["}"])


def at(**k):
    return ", ".join("%s: %d" % (n[0].upper() + n[1:], v) for n, v in k.items())


def sliced(name, pieces):
    return '(TexturePath: "%s.png", Border: %d)' % (name, pieces[name]["border"])


# the marks of a fork's ways, one over each mouth, beside the one mark of what waits
WAYS = "ABC"


def a_mark(id_, pieces):
    f, a = pieces["Frame"], pieces["ArrowL"]
    fx = (MARK_W - f["w"]) // 2
    return group(id_ + "Mark", at(left=(1920 - MARK_W) // 2, top=MARK_TOP, width=MARK_W, height=MARK_H),
                 group(id_ + "Frame", at(left=fx, top=FRAME_TOP - PAD, width=f["w"], height=f["h"]), bg='"Frame.png"'),
                 group(id_ + "Picture", at(left=(MARK_W - PIC) // 2, top=FRAME_TOP + (FRAME - PIC) // 2, width=PIC, height=PIC), bg='"Fire.png"'),
                 group(id_ + "Left", at(left=MARK_W // 2 - FRAME // 2 - 10 - 24 - PAD, top=FRAME_TOP + (FRAME - 36) // 2 - PAD, width=a["w"], height=a["h"]), bg='"ArrowL.png"', visible=False),
                 group(id_ + "Right", at(left=MARK_W // 2 + FRAME // 2 + 10 - PAD, top=FRAME_TOP + (FRAME - 36) // 2 - PAD, width=a["w"], height=a["h"]), bg='"ArrowR.png"', visible=False),
                 group(id_ + "Tag", at(left=MARK_W // 2 - 80 - PAD, top=TAG_TOP - PAD, width=160 + 2 * PAD, height=TAG_H + 2 * PAD), bg=sliced("Tag", pieces)),
                 label(id_ + "Text", at(left=0, top=TAG_TOP, width=MARK_W, height=TAG_H - 1), TAG_PX, NUM),
                 visible=False)


def markup(pieces):
    n = pieces["KeyF"]
    w = LINE_LEAST
    line = group("RpgWayLine", at(top=LINE_TOP - PAD, width=w + 2 * PAD, height=LINE_H + 2 * PAD),
                 group("RpgWayPlate", at(full=0), bg=sliced("Plate", pieces)),
                 group("RpgWayNew", at(full=0), bg=sliced("PlateNew", pieces), visible=False),
                 label("RpgWayNow", at(left=PAD, top=PAD, right=PAD, bottom=PAD), LINE_PX, INK),
                 visible=False)
    told = group("RpgWayTold", at(top=TOLD_TOP - PAD, width=TOLD_LEAST + 2 * PAD, height=TOLD_H + 2 * PAD),
                 group("RpgWayToldPlate", at(full=0), bg=sliced("Tag", pieces)),
                 label("RpgWaySaid", at(left=PAD, top=PAD, right=PAD, bottom=PAD), TOLD_PX, NUM),
                 visible=False)
    tx = PAD + 60
    hand = group("RpgWayHand", at(bottom=HAND_BOTTOM - PAD, width=HAND_W + 2 * PAD, height=HAND_H + 2 * PAD),
                 group("RpgWayHandPlate", at(full=0), bg=sliced("Plate", pieces)),
                 group("RpgWayKey", at(left=PAD + 14 - PAD, top=PAD + (HAND_H - 34) // 2 - PAD, width=n["w"], height=n["h"]), bg='"KeyF.png"'),
                 label("RpgWayName", at(left=tx, top=PAD + 10, width=HAND_W - 76, height=26), 19, GOLD, None),
                 label("RpgWayDoesA", at(left=tx, top=PAD + 37, width=HAND_W - 76, height=22), 16, INK, None),
                 label("RpgWayDoesB", at(left=tx, top=PAD + 58, width=HAND_W - 76, height=22), 16, INK, None),
                 visible=False)
    # a file has one root, as every panel the client has been seen to take
    made = "GENERATED by tools/way_ui.py; edit it there. Shown by dev.fragment.rpg.world.WayHud."
    return {"Mark.ui": "// The mark of what waits, sliding along the top as he turns. " + made + "\n" + a_mark("RpgWay", pieces) + "\n",
            **{"Mark%s.ui" % w: "// The mark of one way of a fork, over its mouth. " + made + "\n" + a_mark("RpgWay" + w, pieces) + "\n" for w in WAYS},
            "Line.ui": "// The line that says what to do now. " + made + "\n" + line + "\n",
            "Told.ui": "// What has just happened. " + made + "\n" + told + "\n",
            "Hand.ui": "// What F does where he stands. " + made + "\n" + hand + "\n"}


def widths():
    """How wide each letter is, a share of the size, as the client's face has it."""
    f = ImageFont.truetype(FONT, 1000)
    return {chr(c): round(f.getlength(chr(c)) / 1000, 4) for c in range(32, 127)}


def draw(folder=None):
    os.makedirs(OUT, exist_ok=True)
    pieces = {}
    save("Plate", slab(60, LINE_H), pieces, 30)
    save("PlateNew", slab(60, LINE_H, glow=(255, 184, 70)), pieces, 30)
    save("Tag", slab(40, TAG_H, line=False), pieces, 26)
    save("Frame", sign(), pieces)
    save("ArrowL", arrow(True), pieces)
    save("ArrowR", arrow(False), pieces)
    save("KeyF", key("F"), pieces)
    if folder:
        pictures(folder, pieces)
    else:
        for name in PICTURES:
            im = Image.open(os.path.join(OUT, name + ".png"))
            pieces[name] = {"w": im.width, "h": im.height, "pad": 0}
    for name, text in markup(pieces).items():
        assert all(ord(c) < 128 for c in text)
        with open(os.path.join(OUT, name), "w", encoding="ascii") as f:
            f.write(text)
    data = {"about": "Written by tools/way_ui.py: the pieces of the walk's screen, where they stand (1920 by 1080) and how wide each letter is.",
            "pieces": pieces,
            "mark": {"w": MARK_W, "h": MARK_H, "top": MARK_TOP, "row": MARK_TOP + FRAME_TOP + FRAME // 2},
            "tag": {"top": TAG_TOP - PAD, "h": TAG_H + 2 * PAD, "pad": PAD, "px": TAG_PX, "least": 90, "side": 12},
            "line": {"top": LINE_TOP - PAD, "h": LINE_H + 2 * PAD, "pad": PAD, "px": LINE_PX, "least": LINE_LEAST, "side": 26},
            "told": {"top": TOLD_TOP - PAD, "h": TOLD_H + 2 * PAD, "pad": PAD, "px": TOLD_PX, "least": TOLD_LEAST, "side": 20},
            "hand": {"w": HAND_W, "h": HAND_H, "text": HAND_W - 76, "name": 19, "px": 16},
            "letters": widths()}
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return data


# ----------------------------------------------------------------------------------------------------- to look at
def nine(name, w, h, border):
    """A 9-slice at the larger size, as the client draws it: its corners as they are, the rest drawn out."""
    im = Image.open(os.path.join(OUT, name + "@2x.png")).convert("RGBA")
    b, W, H, iw, ih = border * S, w * S, h * S, im.width, im.height
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    xs, ys = [(0, b, 0, b), (b, iw - b, b, W - b), (iw - b, iw, W - b, W)], [(0, b, 0, b), (b, ih - b, b, H - b), (ih - b, ih, H - b, H)]
    for x0, x1, X0, X1 in xs:
        for y0, y1, Y0, Y1 in ys:
            if X1 > X0 and Y1 > Y0 and x1 > x0 and y1 > y0:
                out.paste(im.crop((x0, y0, x1, y1)).resize((X1 - X0, Y1 - Y0), Image.LANCZOS), (X0, Y0))
    return out


def moment(d, night, mark, line, new=False, hand=None):
    """A stand-in ground (ours, nothing of the game's) with the tall light on it and the walk's screen over it, 1920 by 1080 at both sizes."""
    import random
    r = random.Random(4 if night else 9)
    W, H = 1920 * S, 1080 * S
    im = Image.new("RGBA", (W, H))
    g = ImageDraw.Draw(im)
    top, low = ((14, 18, 44), (58, 52, 92)) if night else ((96, 158, 214), (196, 222, 232))
    for y in range(0, 620 * S, 4):
        t = y / (620 * S)
        g.rectangle((0, y, W, y + 4), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, low)) + (255,))
    g.rectangle((0, 600 * S, W, H), fill=(26, 40, 34, 255) if night else (88, 134, 62, 255))
    if mark and mark[1] == 0:
        x = mark[0] * S
        beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        b = ImageDraw.Draw(beam)
        for k, (w, a) in enumerate(((54, 40), (34, 70), (16, 130), (6, 210))):
            b.rectangle((x - w * S // 2, 0, x + w * S // 2, 640 * S), fill=(255, 196 + 12 * k, 90 + 34 * k, a))
        im.alpha_composite(beam.filter(ImageFilter.GaussianBlur(9)))
    for k in range(60):
        x, h = r.randrange(W), r.randrange(60, 190) * S
        c = (12, 22, 24, 255) if night else (44, 88 + r.randrange(24), 40, 255)
        y = (600 + r.randrange(50)) * S
        g = ImageDraw.Draw(im)
        for q in range(5):
            half = int((h * 0.32) * (1 - abs(q - 2) * 0.22))
            g.rectangle((x - half, y - h + q * h // 6, x + half, y - h + (q + 1) * h // 6), fill=c)
        g.rectangle((x - 6 * S, y - h // 6, x + 6 * S, y), fill=(30, 22, 20, 255) if night else (80, 56, 34, 255))
    f = lambda px: ImageFont.truetype(FONT, px * S)

    def put(name, x, y):
        im.alpha_composite(Image.open(os.path.join(OUT, name + "@2x.png")).convert("RGBA"), (int(x * S), int(y * S)))

    def say(x, y, text, px, col, anchor):
        ImageDraw.Draw(im).text((x * S, y * S), text, font=f(px), fill=col, anchor=anchor, stroke_width=S, stroke_fill=(0, 0, 0, 150))

    if mark:
        x, side, text, pic = mark
        p = d["pieces"]
        put("Frame", x - p["Frame"]["w"] / 2, MARK_TOP + FRAME_TOP - PAD)
        put(pic, x - PIC / 2, MARK_TOP + FRAME_TOP + (FRAME - PIC) / 2)
        if side:
            put("ArrowL" if side < 0 else "ArrowR", x + (-FRAME / 2 - 34 - PAD if side < 0 else FRAME / 2 + 10 - PAD), MARK_TOP + FRAME_TOP + (FRAME - 36) / 2 - PAD)
        t = int(sum(d["letters"][c] for c in text) * TAG_PX * 1.02) + 24
        im.alpha_composite(nine("Tag", t + 2 * PAD, TAG_H + 2 * PAD, 26), (int((x - t / 2 - PAD) * S), (MARK_TOP + TAG_TOP - PAD) * S))
        say(x, MARK_TOP + TAG_TOP + TAG_H / 2, text, TAG_PX, NUM, "mm")
    w = max(LINE_LEAST, int(sum(d["letters"][c] for c in line) * LINE_PX * 1.02) + 52)
    name = "PlateNew" if new else "Plate"
    im.alpha_composite(nine(name, w + 2 * PAD, LINE_H + 2 * PAD, 30), (int((960 - w / 2 - PAD) * S), (LINE_TOP - PAD) * S))
    say(960, LINE_TOP + LINE_H / 2, line, LINE_PX, INK, "mm")
    if hand:
        x0, y0 = 960 - HAND_W / 2, 1080 - HAND_BOTTOM - HAND_H
        im.alpha_composite(nine("Plate", HAND_W + 2 * PAD, HAND_H + 2 * PAD, 30), (int((x0 - PAD) * S), int((y0 - PAD) * S)))
        put("KeyF", x0 + 14 - PAD, y0 + (HAND_H - 34) / 2 - PAD)
        for text, y, px, col in zip(hand, (23, 48, 69), (19, 16, 16), (GOLD, INK, INK)):
            say(x0 + 60, y0 + y, text, px, col, "lm")
    return im


def look(d, out):
    all_ = [moment(d, True, (1120, 0, "The fire: 40 steps", "Fire"), "Night falls. Go to the fire.", True),
            moment(d, True, (1920 - 150, 1, "The fire: 24 steps", "Fire"), "Too dark! The fire is behind you."),
            moment(d, False, (700, 0, "3 on the road: 46 steps", "Blades"), "They sharpen blades. Creep up, strike first."),
            moment(d, False, (960, 0, "The road on: 12 steps", "Road"), "One more chest? Or walk on.", False,
                   ("The bound chest", "Holds something found on the road. Roll under 15 and they", "hear you."))]
    sheet = Image.new("RGB", (1920, 1080 * 2 // 2 * 2 // 2 * 2), (30, 30, 30))
    for i, m in enumerate(all_):
        sheet.paste(m.convert("RGB").resize((960, 540), Image.LANCZOS), (960 * (i % 2), 540 * (i // 2)))
    sheet = sheet.crop((0, 0, 1920, 1080))
    sheet.save(out)
    all_[0].convert("RGB").crop((760 * S, 0, 1500 * S, 200 * S)).save(os.path.splitext(out)[0] + "_near.png")


if __name__ == "__main__":
    a = sys.argv[1:]
    d = draw(a[a.index("--pictures") + 1] if "--pictures" in a else None)
    if "--look" in a:
        look(d, a[a.index("--look") + 1])
    print("wrote", len(d["pieces"]), "pieces, four .ui files and way.json; the marks' row is at", d["mark"]["row"])
