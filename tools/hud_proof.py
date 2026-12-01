#!/usr/bin/env python3
"""Lays out and paints the fight's interface from what the client would be sent: the .ui files tools/hud_ui.py wrote and
the commands the Java sends (a scene written by src/test/.../world/HudScenes.java), at 1920 by 1080.

    python3 tools/hud_proof.py <scene.json> <out.png> [backdrop.png] [--pics <folder>] [--boxes]

A proof of our own arithmetic (is every piece where the mock has it, does a name run into a bar), never of the client:
the client's own rules for text, 9-slices and @2x files are only seen in the game. It reads the subset of the markup the
generator writes: Group, Label and AssetImage; Anchor, LayoutMode Full and Left, Background as a colour, a texture or a
9-slice, Visible, Text and Style. Anything else stops it, so a construct added to the generator is added here too.

--pics: a folder OUTSIDE the repository holding the game's own pictures by file name (Wolf_Black.png ...), for the
AssetImages; without it they show their fallback texture. A picture made with --pics shows Hytale's art: it is for
Angel's eyes in the chat and is never committed or put on the canvas.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMON = os.path.join(ROOT, "assets", "Common")
CUSTOM = os.path.join(COMMON, "UI", "Custom")
W, H = 1920, 1080
FONTS = ["/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-Bold.ttf", "/usr/share/fonts/opentype/inter/Inter-Bold.otf"]
FONT = next((f for f in FONTS if os.path.exists(f)), None)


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
        if el.kind not in ("Group", "Label", "AssetImage"):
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

def font(px):
    return ImageFont.truetype(FONT, max(6, int(round(px)))) if FONT else ImageFont.load_default()


def shown_text(el):
    t = str(el.props.get("Text", ""))
    return t.upper() if el.props.get("Style", {}).get("RenderUppercase") else t


def text_width(el):
    st = el.props.get("Style", {})
    f = font(st.get("FontSize", 14))
    t = shown_text(el)
    return int(round(f.getlength(t) + st.get("LetterSpacing", 0) * max(0, len(t) - 1))) if t else 0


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


def nine(im, border, w, h):
    """im drawn w by h, its border kept and the rest stretched."""
    b = min(border, w // 2, h // 2)
    out = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
    sx = [0, border, im.width - border, im.width]
    sy = [0, border, im.height - border, im.height]
    dx = [0, b, w - b, w]
    dy = [0, b, h - b, h]
    for i in range(3):
        for j in range(3):
            if dx[i + 1] <= dx[i] or dy[j + 1] <= dy[j] or sx[i + 1] <= sx[i] or sy[j + 1] <= sy[j]:
                continue
            part = im.crop((sx[i], sy[j], sx[i + 1], sy[j + 1])).resize((dx[i + 1] - dx[i], dy[j + 1] - dy[j]), Image.BILINEAR)
            out.paste(part, (dx[i], dy[j]))
    return out


def texture(path):
    if not os.path.exists(path):
        raise SystemExit("no such texture: " + path)
    return Image.open(path).convert("RGBA")


def paint(el, canvas, pics, boxes):
    if el.props.get("Visible") is False:
        return
    x, y, w, h = el.rect
    bg = el.props.get("Background")
    if w > 0 and h > 0:
        if isinstance(bg, dict):
            canvas.alpha_composite(nine(texture(os.path.join(el.base, bg["TexturePath"])), bg.get("Border", 0), w, h), (x, y)) if in_view(x, y, w, h) else None
        elif isinstance(bg, str) and bg.startswith("#"):
            canvas.alpha_composite(Image.new("RGBA", (w, h), colour(bg)), (x, y)) if in_view(x, y, w, h) else None
        elif isinstance(bg, str):
            stamp(canvas, texture(os.path.join(el.base, bg)).resize((w, h), Image.LANCZOS), x, y)
        if el.kind == "AssetImage":
            asset = el.props.get("AssetPath")
            src = os.path.join(pics, os.path.basename(asset)) if pics and asset else None
            if src and os.path.exists(src):
                pic = Image.open(src).convert("RGBA").resize((w, h), Image.LANCZOS)
            else:
                pic = texture(os.path.join(COMMON, el.props["FallbackTexturePath"])).resize((w, h), Image.LANCZOS)
            mask = el.props.get("MaskTexturePath")
            if mask:                                # the client draws a picture times its mask (check 11, 0.1.3): here its alpha
                m = texture(os.path.join(CUSTOM, mask)).resize((w, h), Image.BILINEAR).getchannel("A")
                pic.putalpha(Image.composite(pic.getchannel("A"), Image.new("L", (w, h), 0), m.point(lambda v: 255 if v > 127 else 0)))
            stamp(canvas, pic, x, y)
    if el.kind == "Label" and shown_text(el):
        st = el.props.get("Style", {})
        f, t, sp = font(st.get("FontSize", 14)), shown_text(el), st.get("LetterSpacing", 0)
        tw = text_width(el)
        tx = x + {"Center": (w - tw) / 2, "End": w - tw}.get(st.get("HorizontalAlignment"), 0)
        asc, desc = f.getmetrics()
        ty = y + ((h - (asc + desc)) / 2 if st.get("VerticalAlignment") == "Center" else 0)
        d = ImageDraw.Draw(canvas)

        def run(ox, oy, fill):
            cx = tx + ox
            for ch in (t if sp else [t]):
                d.text((cx, ty + oy), ch, font=f, fill=fill)
                cx += f.getlength(ch) + sp
        if "OutlineColor" in st:
            oc = colour(st["OutlineColor"])
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                run(ox, oy, oc)
        run(0, 0, colour(st.get("TextColor", "#ffffff")))
        if boxes and tw > w + 1:
            d.rectangle((x, y, x + w, y + h), outline=(255, 0, 255, 255))      # text wider than its label
    if boxes and el.id and el.kind != "Label":
        ImageDraw.Draw(canvas).rectangle((x, y, x + w - 1, y + h - 1), outline=(0, 255, 255, 90))
    for k in el.kids:
        if k.rect is not None:
            paint(k, canvas, pics, boxes)


def in_view(x, y, w, h):
    return x < W and y < H and x + w > 0 and y + h > 0


def stamp(canvas, im, x, y):
    """alpha_composite that lets a piece hang off the canvas (a bar on its way off the screen)."""
    if not in_view(x, y, im.width, im.height):
        return
    box = (max(0, -x), max(0, -y), min(im.width, W - x), min(im.height, H - y))
    canvas.alpha_composite(im.crop(box), (max(0, x), max(0, y)))


def wide_labels(roots):
    """Labels whose text is wider than the place the markup gives them (by the stand-in font: a warning, not a fact)."""
    out = []
    for e in walk(roots):
        if e.kind == "Label" and e.rect and e.props.get("Visible") is not False and shown_text(e):
            if text_width(e) > e.rect[2] + 1 and e.rect[2] > 0:
                out.append("%s: \"%s\" is %d px in %d" % (e.id, shown_text(e), text_width(e), e.rect[2]))
    return out


def hidden_parent(roots):
    hid = set()

    def mark(e, off):
        off = off or e.props.get("Visible") is False
        if off:
            hid.add(id(e))
        for k in e.kids:
            mark(k, off)
    for r in roots:
        mark(r, False)
    return hid


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pics = sys.argv[sys.argv.index("--pics") + 1] if "--pics" in sys.argv else None
    if pics:
        args.remove(pics)
        if os.path.abspath(pics).startswith(ROOT + os.sep):
            raise SystemExit("the game's own pictures stay outside the repository")
    scene, out = args[0], args[1]
    back = args[2] if len(args) > 2 else None
    roots = build(json.load(open(scene)))
    canvas = Image.open(back).convert("RGBA").resize((W, H), Image.LANCZOS) if back else Image.new("RGBA", (W, H), (58, 74, 66, 255))
    for r in roots:
        layout(r, place(r, (0, 0, W, H)))
        paint(r, canvas, pics, "--boxes" in sys.argv)
    hid = hidden_parent(roots)
    for line in wide_labels([r for r in roots]):
        e_id = line.split(":")[0]
        el = next(e for e in walk(roots) if e.id == e_id)
        if id(el) not in hid:
            print("  wide:", line)
    canvas.convert("RGB").save(out, quality=92)
    print("wrote", out)


if __name__ == "__main__":
    main()
