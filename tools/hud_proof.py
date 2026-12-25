#!/usr/bin/env python3
"""Lays out and paints the interface from what the client would be sent, and FAILS what a player could not read: the .ui files
tools/hud_ui.py wrote and the commands the Java sends (a scene written by src/test/.../world/HudScenes.java).

    python3 tools/hud_proof.py <scene.json> [<out.png>] [backdrop.png] [--size 2560x1440] [--pics <folder>] [--boxes]
    python3 tools/hud_proof.py <folder of scenes>            the checks alone, on every scene in it

A unit of the markup is the window's height over 1080 (measured in his game, Dec 21), so a window of another shape is wider or
narrower in units: --size 2480x1440 is his. Over 1080 the @2x textures are drawn, as the client draws them there. (What the
generators and the Java count in is another unit: tools/zoom.py. Here everything is as the client is told it.)

What fails a scene (exit 1), each with the element's name:
    overlap     two of the things a screen is made of (rpg/hud.json pieces) lie over one another
    covered     something drawn later lies over a text (a page's dark layers and a veil do so on purpose)
    off         a piece leaves the screen
    small       a text under the least there may be (zoom.LEAST)
    wide        a text wider than its box (the client's letters are 2 in a hundred wider than this font's: counted)
    frame       a text's ink on the rim of the slab it stands in, or within two units of it
A proof of our own arithmetic, never of the client: its own rules for text, 9-slices and @2x files are only seen in the game.
It reads the subset of the markup the generator writes: Group, Label, AssetImage and Sprite (its first frame, or the one at
--at seconds); Anchor, LayoutMode Full and Left, Background as a colour, a texture or a 9-slice, Visible, Text and Style.
Anything else stops it, so a construct added to the generator is added here too.

--pics: a folder OUTSIDE the repository holding the game's own pictures by file name (Wolf_Black.png ...), for the
AssetImages; without it they show their fallback texture. A picture made with --pics shows Hytale's art: it is for
Angel's eyes in the chat and is never committed or put on the canvas.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

import zoom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMON = os.path.join(ROOT, "assets", "Common")
CUSTOM = os.path.join(COMMON, "UI", "Custom")
RPG = os.path.join(ROOT, "src", "main", "resources", "rpg")
KIT = json.load(open(os.path.join(RPG, "kit.json"), encoding="utf-8"))
HUD = json.load(open(os.path.join(RPG, "hud.json"), encoding="utf-8"))
HUD["pieces"] = HUD["pieces"] + json.load(open(os.path.join(RPG, "way.json"), encoding="utf-8")).get("screen", [])          # the walk's own (tools/way_ui.py)
W, H = 1920, 1080
FONTS = ["/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-Bold.ttf", "/usr/share/fonts/opentype/inter/Inter-Bold.otf"]
FONT = next((f for f in FONTS if os.path.exists(f)), None)
# a label without RenderBold: the same face's Regular, which lies outside the repository (OFL; npm's @fontsource/nunito-sans); else the bold
PLAIN = next((f for f in ["/home/claude/.cache/fragment-rpg/fonts/NunitoSans-400.ttf"] if os.path.exists(f)), FONT)
WIDER = 1.02                                                # the client's letters against this font's (five labels measured in his game)
AIR = 1                                                     # units between a text's ink and the rim of its slab
RIM = {"Slab": 3, "SlabGold": 3.5, "SlabFoe": 3, "SlabFoeOn": 3.5, "SlabAlly": 3, "SlabDim": 3, "Pill": 1, "PillWarn": 3, "LeafRow": 1, "LeafOn": 2, "PillWood": 1.5, "Countdown": 3}


# ----------------------------------------------------------------------------------------------------- the markup

class El:
    def __init__(self, kind, id_, base):
        self.kind, self.id, self.base = kind, id_, base
        self.props, self.kids, self.rect = {}, [], None


def value(s):
    s = s.strip()
    if s.startswith('"'):
        return s[1:-1]
    if s.startswith("("):
        out, depth, part, quoted = {}, 0, "", False
        for ch in s[1:-1] + ",":
            if ch == '"':
                quoted = not quoted
            if ch == "(" and not quoted:
                depth += 1
            if ch == ")" and not quoted:
                depth -= 1
            if ch == "," and depth == 0 and not quoted:
                if part.strip():
                    k, v = part.split(":", 1)
                    out[k.strip()] = value(v)
                part = ""
            else:
                part += ch
        return out
    if s in ("true", "false"):
        return s == "true"
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return s                                                                    # a colour, a word


def parse(text, base):
    """The elements of one document. base: the folder a texture path in it is relative to."""
    text = re.sub(r"//[^\n]*", "", text)
    pos = 0

    def ws():
        nonlocal pos
        while pos < len(text) and text[pos].isspace():
            pos += 1

    def element():
        nonlocal pos
        m = re.compile(r"([A-Za-z]+)\s*(?:#([A-Za-z0-9]+))?\s*\{").match(text, pos)
        if not m:
            raise SystemExit("not an element at: " + text[pos:pos + 60].replace("\n", " "))
        el = El(m.group(1), m.group(2), base)
        if el.kind not in ("Group", "Label", "AssetImage", "Sprite"):
            raise SystemExit("an element this proof does not know: " + el.kind)
        pos = m.end()
        while True:
            ws()
            if text[pos] == "}":
                pos += 1
                return el
            p = re.compile(r"([A-Za-z]+)\s*:").match(text, pos)
            if p and not re.compile(r"[A-Za-z]+\s*(?:#[A-Za-z0-9]+)?\s*\{").match(text, pos):
                pos = p.end()
                depth, quoted, start = 0, False, pos
                while not (text[pos] == ";" and depth == 0 and not quoted):
                    if text[pos] == '"':
                        quoted = not quoted
                    elif not quoted and text[pos] == "(":
                        depth += 1
                    elif not quoted and text[pos] == ")":
                        depth -= 1
                    pos += 1
                el.props[p.group(1)] = value(text[start:pos])
                pos += 1
            else:
                el.kids.append(element())

    out = []
    ws()
    while pos < len(text):
        out.append(element())
        ws()
    return out


def walk(els):
    for e in els:
        yield e
        yield from walk(e.kids)


def build(commands):
    roots = []

    def find(id_):
        for e in walk(roots):
            if e.id == id_:
                return e
        raise SystemExit("a command for #%s, which the markup does not have" % id_)

    for c in commands:
        if c["type"] == "Append":
            path = os.path.join(CUSTOM, c["text"])
            roots.extend(parse(open(path).read(), os.path.dirname(path)))
        elif c["type"] == "AppendInline":
            find(c["selector"][1:]).kids.extend(parse(c["text"], CUSTOM))
        elif c["type"] == "Set":
            id_, prop = c["selector"][1:].split(".", 1)
            el, v = find(id_), json.loads(c["data"])["0"]
            if prop == "Background":
                el.props["Background"] = v
                el.base = CUSTOM                                                # a path set from the code is from Common/UI/Custom
            elif prop == "Style.TextColor":
                el.props.setdefault("Style", {})["TextColor"] = v
            elif prop in ("Anchor", "Visible", "Text", "AssetPath", "MaskTexturePath"):
                el.props[prop] = v
            else:
                raise SystemExit("a property this proof does not know: " + prop)
        else:
            raise SystemExit("a command this proof does not know: " + c["type"])
    return roots


# ----------------------------------------------------------------------------------------------------- the layout

def font(px, bold=True):
    return ImageFont.truetype(FONT if bold else PLAIN, max(6, int(round(px)))) if FONT else ImageFont.load_default()


def shown_text(el):
    t = str(el.props.get("Text", ""))
    return t.upper() if el.props.get("Style", {}).get("RenderUppercase") else t


def text_width(el):
    st = el.props.get("Style", {})
    f = font(st.get("FontSize", 14), st.get("RenderBold", False))
    t = shown_text(el)
    return int(round(f.getlength(t) * WIDER + st.get("LetterSpacing", 0) * max(0, len(t) - 1))) if t else 0


def ink(el):
    """Where a label's letters are, in units: {x0, y0, x1, y1}. The client centres the cap height in the box, as this does."""
    st = el.props.get("Style", {})
    f, t, (x, y, w, h) = font(st.get("FontSize", 14), st.get("RenderBold", False)), shown_text(el), el.rect
    tw = text_width(el)
    tx = x + {"Center": (w - tw) / 2, "End": w - tw}.get(st.get("HorizontalAlignment"), 0)
    asc, desc = f.getmetrics()
    ty = y + ((h - (asc + desc)) / 2 if st.get("VerticalAlignment") == "Center" else 0)
    b = f.getbbox(t)
    return tx, ty + b[1], tx + tw, ty + b[3]


def span(lo, size, near, far, length):
    """One axis of an anchor inside lo..lo+size."""
    if near is not None and length is not None:
        return lo + near, length
    if far is not None and length is not None:
        return lo + size - far - length, length
    if near is not None and far is not None:
        return lo + near, size - near - far
    if length is not None:
        return lo + (size - length) // 2, length
    if near is not None:
        return lo + near, size - near
    if far is not None:
        return lo, size - far
    return lo, size


def place(el, box):
    a = el.props.get("Anchor", {})
    x, y, w, h = box
    if "Full" in a:
        f = a["Full"]
        return (x + f, y + f, w - 2 * f, h - 2 * f)
    px, pw = span(x, w, a.get("Left"), a.get("Right"), a.get("Width"))
    py, ph = span(y, h, a.get("Top"), a.get("Bottom"), a.get("Height"))
    return (px, py, pw, ph)


def layout(el, box):
    el.rect = box
    mode = el.props.get("LayoutMode", "Full")
    if mode == "Left":
        x, y, w, h = box
        cur = x
        for k in el.kids:
            if k.props.get("Visible") is False:
                continue
            a = k.props.get("Anchor", {})
            kw = a.get("Width", text_width(k) if k.kind == "Label" else 0)
            top = a.get("Top", 0)
            layout(k, (cur + a.get("Left", 0), y + top, kw, a.get("Height", h - top)))
            cur += a.get("Left", 0) + kw
    elif mode == "Full":
        for k in el.kids:
            layout(k, place(k, box))
    else:
        raise SystemExit("a LayoutMode this proof does not know: " + mode)


# ----------------------------------------------------------------------------------------------------- the paint

def colour(s):
    m = re.fullmatch(r"#([0-9a-fA-F]{6})(?:\(([\d.]+)\))?", s)
    if not m:
        raise SystemExit("not a colour: " + s)
    v = int(m.group(1), 16)
    return (v >> 16, (v >> 8) & 255, v & 255, int(round(255 * float(m.group(2) or 1))))


def nine(im, border, w, h, k):
    """im (k source px to a screen px at its border) drawn w by h, its border kept and the rest stretched."""
    b = min(int(round(border * k[1])), w // 2, h // 2)
    bs = int(round(border * k[0]))
    out = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
    sx, sy = [0, bs, im.width - bs, im.width], [0, bs, im.height - bs, im.height]
    dx, dy = [0, b, w - b, w], [0, b, h - b, h]
    for i in range(3):
        for j in range(3):
            if dx[i + 1] <= dx[i] or dy[j + 1] <= dy[j] or sx[i + 1] <= sx[i] or sy[j + 1] <= sy[j]:
                continue
            part = im.crop((sx[i], sy[j], sx[i + 1], sy[j + 1])).resize((dx[i + 1] - dx[i], dy[j + 1] - dy[j]), Image.BILINEAR)
            out.paste(part, (dx[i], dy[j]))
    return out


_TEX = {}


def texture(path, big=False):
    """A texture and how many of its px stand for a unit."""
    two = path[:-4] + "@2x.png"
    n = 2 if big and os.path.exists(two) else 1
    p = two if n == 2 else path
    if p not in _TEX:
        if not os.path.exists(p):
            raise SystemExit("no such texture: " + p)
        _TEX[p] = Image.open(p).convert("RGBA")
    return _TEX[p], n


class Screen:
    """A window: its size in px, a unit in px, and what has been drawn on it, in order."""

    def __init__(self, w, h, back, pics, at=0.0):
        self.w, self.h, self.u, self.pics, self.at = w, h, h / 1080.0, pics, at
        self.units = (int(round(w / self.u)), 1080)
        self.im = Image.open(back).convert("RGBA").resize((w, h), Image.LANCZOS) if back else Image.new("RGBA", (w, h), (74, 92, 66, 255))
        self.drawn = []

    def px(self, r):
        x0, y0, x1, y1 = (int(round(v * self.u)) for v in (r[0], r[1], r[0] + r[2], r[1] + r[3]))
        return x0, y0, x1 - x0, y1 - y0

    def stamp(self, im, x, y):
        if x >= self.w or y >= self.h or x + im.width <= 0 or y + im.height <= 0:
            return
        box = (max(0, -x), max(0, -y), min(im.width, self.w - x), min(im.height, self.h - y))
        self.im.alpha_composite(im.crop(box), (max(0, x), max(0, y)))

    def paint(self, el, boxes=False):
        if el.props.get("Visible") is False:
            return
        x, y, w, h = self.px(el.rect)
        bg, big, pic = el.props.get("Background"), self.u > 1.001, None
        if w > 0 and h > 0:
            if isinstance(bg, dict):
                src, n = texture(os.path.join(el.base, bg["TexturePath"]), big)
                pic = nine(src, bg.get("Border", 0), w, h, (n, self.u))
            elif isinstance(bg, str) and bg.startswith("#"):
                pic = Image.new("RGBA", (w, h), colour(bg))
            elif isinstance(bg, str):
                pic = texture(os.path.join(el.base, bg), big)[0].resize((w, h), Image.BILINEAR if big else Image.LANCZOS)
            if el.kind == "AssetImage":
                asset = el.props.get("AssetPath")
                src = os.path.join(self.pics, os.path.basename(asset)) if self.pics and asset else None
                pic = Image.open(src).convert("RGBA") if src and os.path.exists(src) else texture(os.path.join(COMMON, el.props["FallbackTexturePath"]))[0]
                pic = pic.resize((w, h), Image.LANCZOS)
                mask = el.props.get("MaskTexturePath")
                if mask:                            # the client draws a picture times its mask (check 11, 0.1.3): here its alpha
                    m = texture(os.path.join(CUSTOM, mask))[0].resize((w, h), Image.BILINEAR).getchannel("A")
                    pic.putalpha(Image.composite(pic.getchannel("A"), Image.new("L", (w, h), 0), m.point(lambda v: 255 if v > 127 else 0)))
            if el.kind == "Sprite":
                f = el.props["Frame"]
                i = int(self.at * el.props.get("FramesPerSecond", 30)) % f["Count"]
                src = texture(os.path.join(el.base, el.props["TexturePath"]))[0]
                cx, cy = (i % f["PerRow"]) * f["Width"], (i // f["PerRow"]) * f["Height"]
                pic = src.crop((cx, cy, cx + f["Width"], cy + f["Height"])).resize((w, h), Image.BILINEAR)
        if pic is not None:
            self.stamp(pic, x, y)
            self.drawn.append((el, pic, x, y))
        if el.kind == "Label" and shown_text(el):
            self.words(el)
            self.drawn.append((el, None, x, y))
        if boxes and el.id and el.kind != "Label":
            ImageDraw.Draw(self.im).rectangle((x, y, x + w - 1, y + h - 1), outline=(0, 255, 255, 90))
        for k in el.kids:
            if k.rect is not None:
                self.paint(k, boxes)

    def words(self, el):
        st = el.props.get("Style", {})
        px = st.get("FontSize", 14)
        f, t = ImageFont.truetype(FONT if st.get("RenderBold") else PLAIN, px * self.u) if FONT else ImageFont.load_default(), shown_text(el)
        x0, _y0, _x1, _y1 = ink(el)
        x, y, w, h = el.rect
        asc, desc = f.getmetrics()
        ty = (y + h / 2) * self.u - (asc + desc) / 2 if st.get("VerticalAlignment") == "Center" else y * self.u
        d, sp = ImageDraw.Draw(self.im), st.get("LetterSpacing", 0) * self.u

        def run(ox, oy, fill):
            cx = x0 * self.u + ox
            for ch in t:                                    # letter by letter, each a little wider, as the client sets them
                d.text((cx, ty + oy), ch, font=f, fill=fill)
                cx += f.getlength(ch) * WIDER + sp
        if "OutlineColor" in st:
            oc = colour(st["OutlineColor"])
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (0, 2)):
                run(ox, oy, oc)
        run(0, 0, colour(st.get("TextColor", "#ffffff")))


# ----------------------------------------------------------------------------------------------------- the checks

def meet(a, b):
    """How far two places {x, y, w, h} reach into each other, or 0."""
    w, h = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]), min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return min(w, h) if w > 0 and h > 0 else 0


DIMS = re.compile(r"Rpg\w*Dim$")


def faults(screen, roots):
    out = []
    seen = {id(d[0]) for d in screen.drawn}
    up = {}

    def kin(e, over):
        up[id(e)] = over
        for k in e.kids:
            kin(k, over + [e])
    for r in roots:
        kin(r, [])
    on = [e for e in walk(roots) if e.id in HUD["pieces"] and e.rect and e.props.get("Visible") is not False and all(p.props.get("Visible") is not False for p in up[id(e)])]
    # a page puts the whole screen back under a dark (RpgDim): what lies behind them is seen, not read
    last = max([i for i, d in enumerate(screen.drawn) if DIMS.match(d[0].id or "")] or [-1])
    behind = {id(d[0]) for d in screen.drawn[:last]}
    on = [e for e in on if id(e) not in behind]
    wide_, high = screen.units
    for i, a in enumerate(on):
        for b in on[i + 1:]:
            if a in up[id(b)] or b in up[id(a)]:
                continue
            if meet(a.rect, b.rect) > 1:
                out.append("overlap: #%s and #%s, by %d units" % (a.id, b.id, meet(a.rect, b.rect)))
        x, y, w, h = a.rect
        if x < -1 or y < -1 or x + w > wide_ + 1 or y + h > high + 1:
            out.append("off: #%s at %d, %d, %d by %d leaves the screen" % (a.id, x, y, w, h))
    for i, (el, pic, _x, _y) in enumerate(screen.drawn):
        if el.kind != "Label" or id(el) in behind:
            continue
        px, name = el.props.get("Style", {}).get("FontSize", 14), "#%s \"%s\"" % (el.id, shown_text(el))
        if px < zoom.LEAST:
            out.append("small: %s is %d px" % (name, px))
        if el.rect[2] > 0 and text_width(el) > el.rect[2] + 1:
            out.append("wide: %s is %d units in %d" % (name, text_width(el), el.rect[2]))
        x0, y0, x1, y1 = ink(el)
        slab = None
        for o, p, _a, _b in screen.drawn[:i]:
            bg = o.props.get("Background")
            path = bg["TexturePath"] if isinstance(bg, dict) else bg if isinstance(bg, str) else ""
            piece = os.path.basename(path)[:-4] if path.endswith(".png") else None
            if piece not in RIM:
                continue
            pad = KIT[piece].get("pad", 0) * zoom.Z
            r = (o.rect[0] + pad, o.rect[1] + pad, o.rect[2] - 2 * pad, o.rect[3] - 2 * pad)
            if r[0] <= (x0 + x1) / 2 <= r[0] + r[2] and r[1] <= (y0 + y1) / 2 <= r[1] + r[3] and (slab is None or r[2] * r[3] < slab[0][2] * slab[0][3]):
                slab = (r, RIM[piece] + (AIR if piece.startswith("Slab") else 0), o.id)
        if slab:
            (rx, ry, rw, rh), m, who = slab
            over = max(rx + m - x0, ry + m - y0, x1 - (rx + rw - m), y1 - (ry + rh - m))
            if over > 0.5:
                out.append("frame: %s runs %.1f units into the rim of #%s" % (name, over, who))
        ix0, iy0, ix1, iy1 = (int(round(v * screen.u)) for v in (x0, y0, x1, y1))
        for o, p, ox, oy in screen.drawn[i + 1:]:
            if p is None or o in up[id(el)] or (o.id or "").endswith("Veil"):        # (a veil darkens the cards beside the raised one)
                continue
            bx = (max(ix0, ox), max(iy0, oy), min(ix1, ox + p.width), min(iy1, oy + p.height))
            if bx[2] - bx[0] < 3 or bx[3] - bx[1] < 3:
                continue
            a = p.getchannel("A").crop((bx[0] - ox, bx[1] - oy, bx[2] - ox, bx[3] - oy))
            hid = sum(i_ * n for i_, n in enumerate(a.histogram())) / 255.0 / max(1, (ix1 - ix0) * (iy1 - iy0))
            if hid > 0.06:
                out.append("covered: %s, %d%% of it by #%s" % (name, round(100 * hid), o.id))
    return out


def show(scene, size=(1920, 1080), back=None, pics=None, boxes=False, at=0.0):
    """A scene on a window: the picture, and what is wrong with it."""
    roots = build(json.load(open(scene)))
    s = Screen(size[0], size[1], back, pics, at)
    for r in roots:
        layout(r, place(r, (0, 0) + s.units))
        s.paint(r, boxes)
    return s.im, faults(s, roots)


def main():
    argv, opt = sys.argv[1:], {}
    for name in ("--pics", "--size", "--at"):
        if name in argv:
            i = argv.index(name)
            opt[name] = argv[i + 1]
            del argv[i:i + 2]
    boxes = "--boxes" in argv
    args = [a for a in argv if not a.startswith("--")]
    if "--pics" in opt and os.path.abspath(opt["--pics"]).startswith(ROOT + os.sep):
        raise SystemExit("the game's own pictures stay outside the repository")
    size = tuple(int(v) for v in opt.get("--size", "1920x1080").split("x"))
    if os.path.isdir(args[0]):
        bad = 0
        for f in sorted(os.listdir(args[0])):
            if f.endswith(".json"):
                _im, wrong = show(os.path.join(args[0], f), size)
                bad += len(wrong)
                for line in wrong:
                    print(f[:-5] + ": " + line)
        print("faults:", bad)
        sys.exit(1 if bad else 0)
    im, wrong = show(args[0], size, args[2] if len(args) > 2 else None, opt.get("--pics"), boxes, float(opt.get("--at", 0)))
    for line in wrong:
        print("  " + line)
    if len(args) > 1:
        im.convert("RGB").save(args[1], quality=92)
        print("wrote", args[1])
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
