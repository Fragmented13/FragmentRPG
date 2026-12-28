#!/usr/bin/env python3
"""The caption the band and the keeper speak in (world/Speech): its textures, its markup and its measures.

    python3 tools/speech_ui.py      writes assets/Common/UI/Custom/Hud/FragmentRPG/Say/{Say.ui, Road.ui, Art/*.png} and src/main/resources/rpg/speech.json
    python3 tools/speech_ui.py check    says whether the committed files are what this makes

It is a HUD of its own under its own key (as the fishing plugin shows several at once), in a folder of its own, so that the
fight's kit (design/render/kit3.py, tools/hud_ui.py) and this know nothing of each other. The look is the kit's thin one: a dark
field, a thin lip with stepped corners, a hard shadow, flat paint. The keeper's lip is lamplight; Linnet's plate is her slate.
Art/Keeper.png beside them is painted by design/render/tally5.py. On the road the same line stands in the road's own hand (Road.ui): the head twice as large in a
frame of its class's enamel, the name on a slat of wood, the words on torn paper; the keeper's on his tally stick (design/render/map6.py draws them). Every construct is one the fight's interface has shown in his game:
a string Background, a 9-slice, a Label's style, Anchor, Visible.

The places are in units of ours, of which the screen has 1080 / Z (tools/zoom.py): here, in group and label, they become the client's; world/SpeechHud reads them as they
are. A 9-slice is painted in the client's own units, a whole piece at its own size and brought down once. The letters' widths are Nunito Sans Bold's (the game's own face),
1000 to an em; the client draws them some 2% wider than that (measured by the interface lane), and MARGIN covers it.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "design" / "render"))
import map6                                                 # the road's own hand
import zoom                                                 # how large the interface is drawn

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SAY = ROOT / "assets/Common/UI/Custom/Hud/FragmentRPG/Say"
ART = SAY / "Art"                                           # beside the markup and not among it, as the kit's textures are ("Kit/...")
OUT = ROOT / "src/main/resources/rpg/speech.json"
BOLD = "/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-Bold.ttf"
EXTRA = "/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-ExtraBold.ttf"
S = 2                                                       # everything is drawn at twice its size; the small one is the half of it

# ---- places, in units: the caption's own box is W by H, centred, its top at TOP; the plate begins under the face
SCREEN = int(round(zoom.screen()[1]))                       # how high the screen is
W, H, TOP = 1040, 92, SCREEN - 481                          # (its foot over the picture of the raised move's card: hud_ui.py, RpgCardPic)
TOP_FOOT = SCREEN - 296                                     # on foot, where the hand's words (what F does) begin 188 over the screen's foot
FACE, PLATE_H, PLATE_TOP, UNDER = 84, 72, 10, 40            # the face, the plate beside it, how far the plate reaches under the face
TEXT_LEFT, TEXT_RIGHT = 62, 30                              # from the plate's left edge to the words, and after them
NAME_PX, TAG_PX, TEXT_PX, KEY = 18, 16, 25, 30
MARGIN = 1.04

EDGE = (6, 9, 16)
FIELD, FIELD_LO = (25, 36, 51), (16, 24, 35)
RIM = ((76, 92, 122), (128, 146, 180), (44, 56, 80))
LAMP = ((214, 156, 66), (255, 226, 146), (122, 74, 26))
WOOD = ((142, 92, 52), (196, 140, 84), (76, 44, 26))
SLATE, SLATE_LO = (40, 52, 54), (30, 40, 44)


def steps(x0, y0, x1, y1, c, n=2):
    """A box whose corners are cut in n block steps, c px deep in all."""
    k = max(1, int(c) // n)
    tl = []
    for i in range(n):
        tl += [(x0 + i * k, y0 + (n - i) * k), (x0 + (i + 1) * k, y0 + (n - i) * k)]
    tl.append((x0 + n * k, y0))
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


def plate(w, h, tone, field, c=4, rim=1.5, pad=4, alpha=238):
    """A thin panel in the client's own units: a dark line, a lip lit from above, a dark line, a flat field; a hard shadow down and to the right (as thin5.slab)."""
    ww, hh = (w + 2 * pad) * S, (h + 2 * pad) * S
    o = pad * S
    cut = lambda i: steps(o + int(i), o + int(i), o + w * S - 1 - int(i), o + h * S - 1 - int(i), c * S)
    m0 = mask((ww, hh), cut(0))
    out = Image.new("RGBA", (ww, hh), (0, 0, 0, 0))
    d = Image.new("RGBA", (ww, hh), (3, 4, 10, 0))
    d.putalpha(ImageChops.offset(m0, S * 3 // 2, 2 * S).point(lambda v: v // 2))
    out = Image.alpha_composite(out, d)
    body, hi, lo = tone
    out.paste(EDGE + (255,), (0, 0), m0)
    out.paste(wash((ww, hh), hi, lo, o, o + h * S), (0, 0), mask((ww, hh), cut(S)))
    out.paste(wash((ww, hh), tuple(min(255, int(v * 1.12)) for v in body), tuple(int(v * 0.72) for v in body), o, o + h * S), (0, 0), mask((ww, hh), cut(S + S // 2)))
    out.paste(EDGE + (255,), (0, 0), mask((ww, hh), cut(S + rim * S)))
    hole = mask((ww, hh), cut(S + rim * S + S // 2))
    f = wash((ww, hh), field[0], field[1], o, o + h * S).convert("RGBA")
    f.putalpha(hole.point(lambda v: v * alpha // 255))
    return Image.alpha_composite(Image.composite(Image.new("RGBA", (ww, hh), (0, 0, 0, 0)), out, hole), f)


def lip(n, tone, c=4, rim=2):
    """What lies over a face, in the client's own units: a rim whose stepped corners are filled, and the shade it throws on the picture; its middle is empty."""
    w = n * S
    out = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    k = int(S + rim * S)
    outer, inner = mask((w, w), steps(0, 0, w - 1, w - 1, c * S)), mask((w, w), steps(k, k, w - 1 - k, w - 1 - k, c * S))
    ring = ImageChops.subtract(outer, inner)
    sh = ImageChops.subtract(inner, ImageChops.offset(inner, 3 * S, 4 * S)).filter(ImageFilter.GaussianBlur(1.5 * S))
    d = Image.new("RGBA", (w, w), (4, 5, 12, 0))
    d.putalpha(ImageChops.multiply(sh, inner).point(lambda v: int(v * 0.62)))
    out = Image.alpha_composite(out, d)
    body, hi, lo = tone
    out.paste(EDGE + (255,), (0, 0), ring)
    at = lambda i, j: ImageChops.subtract(mask((w, w), steps(i, i, w - 1 - i, w - 1 - i, c * S)), mask((w, w), steps(j, j, w - 1 - j, w - 1 - j, c * S)))
    out.paste(wash((w, w), hi, lo), (0, 0), at(S, k - S // 2))
    out.paste(wash((w, w), tuple(min(255, int(v * 1.1)) for v in body), tuple(int(v * 0.72) for v in body)), (0, 0), at(S + S // 2, k - S // 2))
    return out


def slate():
    """Linnet's: a wooden frame, a dark stone in it, a little chalk left in the grain."""
    return plate(32, 32, WOOD, (SLATE, SLATE_LO), c=3, rim=3, alpha=250)


def key():
    """F reads on: the key's cap with two small wedges."""
    n = KEY * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    im.paste(EDGE + (255,), (0, 0), mask((n, n), steps(0, 0, n - 1, n - 1, 4 * S)))
    im.paste((30, 40, 62, 255), (0, 0), mask((n, n), steps(S, S, n - 1 - S, n - 1 - S, 3 * S)))
    im.paste(wash((n, n), (92, 110, 146), (62, 76, 108)), (0, 0), mask((n, n), steps(S, S, n - 1 - S, n - 1 - 4 * S, 3 * S)))
    d = ImageDraw.Draw(im)
    d.line([(4 * S, S + S // 2), (n - 1 - 4 * S, S + S // 2)], fill=(138, 156, 192, 255), width=1)
    d.text((n / 2, (n - 3 * S) / 2 + S * 0.4), "F", font=ImageFont.truetype(EXTRA, int(n * 0.6)), fill=(246, 244, 236, 255), anchor="mm")
    return im


# on the road: the head in its frame, the sheet that begins behind it, a slat with the name on the sheet's upper edge
R = {"w": 1320, "h": 156, "top": SCREEN - 380, "face": 124, "frame": 148, "frameTop": 3, "plateH": 112, "plateTop": 30, "under": 40, "textLeft": 66, "textRight": 34, "pad": round(map6.PAD // map6.TEX * map6.GRAIN / 2 / zoom.Z, 4),
     "name": 21, "tag": 17, "text": 30, "key": 40, "slat": 36, "slatTop": 9, "slatLeft": 52, "least": 220}


def down(im):
    """A piece painted at two px a unit of ours, brought to two px a unit of the client's."""
    im = im if isinstance(im, Image.Image) else Image.fromarray(im, "RGBA")
    return im.resize((zoom.out(im.width / 2) * 2, zoom.out(im.height / 2) * 2), Image.LANCZOS)


PLATE_PAD, PAPER_PAD = 4, map6.PAD // map6.TEX * map6.GRAIN / 2                 # the room round a plate and round a sheet, in the client's units
# each: how it is painted, its border and its pad in the client's units
PIECES = {"Plate": (lambda: plate(32, 32, RIM, (FIELD, FIELD_LO)), 13, PLATE_PAD), "PlateHis": (lambda: plate(32, 32, LAMP, ((40, 34, 36), (26, 22, 26))), 13, PLATE_PAD), "Slate": (slate, 13, PLATE_PAD),
          "Lip": (lambda: lip(zoom.out(FACE), RIM), 0, 0), "LipHis": (lambda: lip(zoom.out(FACE), LAMP), 0, 0), "KeyF": (lambda: down(key()), 0, 0),
          "Paper": (lambda: Image.fromarray(map6.shaded(map6.ribbon(104, 34, 11), px=map6.GRAIN), "RGBA"), 30, PAPER_PAD), "Stick": (lambda: down(map6.stick(R["plateH"])), 28, map6.PAD * zoom.Z),
          "Board": (lambda: Image.fromarray(map6.wood_strip(26, 10), "RGBA"), 11, 0), "KeyRoad": (lambda: down(map6.keycap("F")), 0, 0)}


# ------------------------------------------------------------------------------------------------------------ the markup
def anchor(at):
    """A place written in units of ours, as the client is told it."""
    return re.sub(r"-?[\d.]+", lambda m: "%d" % zoom.out(float(m.group())), at)


def group(name, at, bg=None, visible=None, kids=(), layout=False):
    out = ["Group #%s {" % name, "  Anchor: (%s);" % anchor(at)]
    if layout:
        out.append("  LayoutMode: Full;")
    if bg:
        out.append("  Background: %s;" % bg)
    if visible is not None:
        out.append("  Visible: %s;" % ("true" if visible else "false"))
    for k in kids:
        out += [""] + ["  " + l if l else "" for l in k.split("\n")]
    return "\n".join(out + ["}"])


def label(name, at, px, colour, shade=True):
    return "\n".join(["Label #%s {" % name, "  Anchor: (%s);" % anchor(at),
                      "  Style: (FontSize: %d, TextColor: %s, %sRenderBold: true, VerticalAlignment: Center);" % (zoom.type_(px), colour, "OutlineColor: #000000(0.6), " if shade else ""),
                      '  Text: "";', "}"])


def patch(name):
    return '(TexturePath: "Art/%s.png", Border: %d)' % (name, PIECES[name][1])


def markup():
    full = "Left: 0, Top: 0, Width: %d, Height: %d" % (W, PLATE_H + 12)
    plates = [group("Speech" + n, full, patch(n), n == "Plate") for n in ("Plate", "PlateHis", "Slate")]
    words = [label("SpeechName", "Left: 0, Top: %d, Width: 200, Height: 24" % (PLATE_TOP + 8), NAME_PX, "#ffecbe"), label("SpeechTag", "Left: 0, Top: %d, Width: 240, Height: 24" % (PLATE_TOP + 9), TAG_PX, "#9ea0a8"),
             label("SpeechText", "Left: 0, Top: %d, Width: 800, Height: 36" % (PLATE_TOP + 31), TEXT_PX, "#f2ead6")]
    face = [group("SpeechFace", "Left: 3, Top: 3, Width: %d, Height: %d" % (FACE - 6, FACE - 6), '"Art/Keeper.png"'), group("SpeechLip", "Left: 0, Top: 0, Width: %d, Height: %d" % (FACE, FACE), '"Art/Lip.png"'),
            group("SpeechLipHis", "Left: 0, Top: 0, Width: %d, Height: %d" % (FACE, FACE), '"Art/LipHis.png"', False)]
    k = group("SpeechKey", "Left: 0, Top: %d, Width: %d, Height: %d" % (PLATE_TOP + (PLATE_H - KEY) // 2, KEY, KEY), '"Art/KeyF.png"', False)
    root = group("Speech", "Top: %d, Width: %d, Height: %d" % (TOP, W, H), None, False, plates + words + [group("SpeechWho", "Left: 0, Top: 4, Width: %d, Height: %d" % (FACE, FACE), None, None, face, True), k], True)
    return ("// What the band and the keeper say: a face, a name, a line. GENERATED by tools/speech_ui.py; edit it there. Shown by dev.fragment.rpg.world.Speech.\n" + root + "\n")


def road():
    """The same caption on the road."""
    p, w = R["pad"], 900
    plate_ = "Left: %g, Top: %g, Width: %g, Height: %g" % (R["frame"] - R["under"] - p, R["plateTop"] - p, w + 2 * p, R["plateH"] + 2 * p)
    x = R["frame"] - R["under"] + R["textLeft"]
    kids = [group("SpeechRoadPaper", plate_, patch("Paper")), group("SpeechRoadStick", plate_, patch("Stick"), False), group("SpeechRoadSlate", plate_, patch("Slate"), False),
            group("SpeechRoadBoard", "Left: %d, Top: %d, Width: 200, Height: %d" % (x - 14, R["slatTop"], R["slat"]), patch("Board")),
            label("SpeechRoadName", "Left: %d, Top: %d, Width: 200, Height: %d" % (x + 10, R["slatTop"], R["slat"] - 2), R["name"], "#ffecbe"), label("SpeechRoadTag", "Left: %d, Top: %d, Width: 240, Height: %d" % (x + 100, R["slatTop"], R["slat"] - 1), R["tag"], "#d8c0a0"),
            label("SpeechRoadText", "Left: %d, Top: %d, Width: 1000, Height: 56" % (x, R["plateTop"] + 38), R["text"], "#3a1a14", False),
            group("SpeechRoadFace", "Left: 12, Top: %d, Width: %d, Height: %d" % (R["frameTop"] + 12, R["face"], R["face"]), '"Art/Keeper.png"'), group("SpeechRoadFrame", "Left: 0, Top: %d, Width: %d, Height: %d" % (R["frameTop"], R["frame"], R["frame"]), '"Art/Lip.png"'),
            group("SpeechRoadKey", "Left: 0, Top: %d, Width: %d, Height: %d" % (R["plateTop"] + (R["plateH"] - R["key"]) // 2, R["key"], R["key"]), '"Art/KeyRoad.png"', False)]
    root = group("SpeechRoad", "Top: %d, Width: %d, Height: %d" % (R["top"], R["w"], R["h"]), None, False, kids, True)
    return "// What the band and the keeper say on the road: a head in its frame, a name on a slat, a line on paper. GENERATED by tools/speech_ui.py; edit it there. Shown by dev.fragment.rpg.world.Speech.\n" + root + "\n"


def measures():
    f = ImageFont.truetype(BOLD, 1000)
    return {"about": "The caption's measures, written by tools/speech_ui.py: places in units of ours (tools/zoom.py), the widths of the letters from space to ~ at 1000 an em. world/SpeechHud.java reads it.",
            "w": W, "h": H, "top": TOP, "topFoot": TOP_FOOT, "face": FACE, "plateH": PLATE_H, "plateTop": PLATE_TOP, "under": UNDER, "textLeft": TEXT_LEFT, "textRight": TEXT_RIGHT, "pad": round(PLATE_PAD / zoom.Z, 4),
            "name": NAME_PX, "tag": TAG_PX, "text": TEXT_PX, "key": KEY, "margin": MARGIN, "road": R, "letters": [round(f.getlength(chr(c))) for c in range(32, 127)]}


def main(argv):
    files = {}
    for n, (make, border, pad) in PIECES.items():
        big = make()
        files[n + "@2x.png"] = big
        files[n + ".png"] = big.resize((big.width // 2, big.height // 2), Image.LANCZOS)
    ui, rd, js = markup(), road(), json.dumps(measures(), indent=1).replace("\n  ", " ").replace("\n ]", "]").replace("\n }", "}") + "\n"
    assert all(ord(c) < 128 for c in ui + rd)
    bad = []
    if argv[:1] == ["check"]:
        for n, im in files.items():
            p = ART / n
            if not p.exists() or np.asarray(Image.open(p).convert("RGBA")).tobytes() != np.asarray(im).tobytes():
                bad.append(n)
        bad += [n for n, p, t in (("Say.ui", SAY / "Say.ui", ui), ("Road.ui", SAY / "Road.ui", rd), ("speech.json", OUT, js)) if not p.exists() or p.read_text() != t]
        print("differs: " + ", ".join(bad) if bad else "as made")
        return 1 if bad else 0
    ART.mkdir(parents=True, exist_ok=True)
    for n, im in files.items():
        im.save(ART / n, optimize=True)
    (SAY / "Say.ui").write_text(ui)
    (SAY / "Road.ui").write_text(rd)
    OUT.write_text(js)
    print("wrote %d textures, Say.ui and speech.json" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
