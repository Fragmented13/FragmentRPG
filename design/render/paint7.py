"""The moves' pictures, finished (Dec 25, 2026): each through its three lenses at full quality, kept outside the repository, laid on sheets, handed to the kit.

    python3 paint7.py make <class|all|Key,...> [--again]     paints what is not there yet: about half a minute a move
    python3 paint7.py sheet <class|Key,...> <out.jpg>        the moves at true size: the pick card's window, the raised move's square, the bar's cell
    python3 paint7.py bar <class|Key,...> <out.png>          their cells nine a row, as the bar has them
    python3 paint7.py left                                   what has no picture yet

A picture is painted again only when its scene's own text changed (or --again): PAINT is raised by hand when the brush itself gets better.
"""
import hashlib
import inspect
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.environ.get("PAINT7", "/home/claude/.cache/fragment-rpg/paint7")
RPG = os.path.join(HERE, "..", "..", "src", "main", "resources", "rpg")
PAINT = 1
SIZES = {"Scene": (400, 327), "Near": (150, 150), "Skill": (80, 80)}          # px in the kit: one for one on a screen of 2560 by 1440 (s1-small's units, Dec 25)
CLASSES = ("Mage", "Warrior", "Tank", "Healer", "Ranger")
SMALL = ("Strike", "Guard", "Potion")                                          # moves with a cell alone: acts7_small.py says what is on it


def scenes():
    import scenes7
    if not scenes7.SCENES:
        import importlib
        for m in ("mage", "warrior", "tank", "healer", "ranger", "small"):
            if os.path.exists(os.path.join(HERE, "acts7_%s.py" % m)):
                importlib.import_module("acts7_" + m)
    return scenes7


# the six spells and the signature each class learns by itself, before what they grow into
LEARNS = {"Mage": "Fireball FrostBolt Explosion LavaWave EarthArmor BlackHole Inferno", "Warrior": "HeavyBlow Cleave Shatter Rally Sunder Execute", "Tank": "ShieldBash Taunt Bulwark Slam HoldTheLine Bastion",
          "Healer": "Mend Smite Circle Ward Sanctuary Revival", "Ranger": "AimedShot ArrowRain Quarry PiercingShot PinningShot Skyfall"}


def keys_of(what):
    """The pictures' keys: a class's, everybody's, or those that are named."""
    if what == "all":
        return [k for c in CLASSES for k in keys_of(c)]
    if what not in CLASSES:
        return what.split(",")
    out = LEARNS[what].split()
    g = json.load(open(os.path.join(RPG, "growth.json")))
    for group in ("forms", "cards", "knots"):
        out += [key_of(d["id"]) for d in g[group] if d["cls"] == what]
    out += [d["key"] for d in json.load(open(os.path.join(HERE, "pictures.json")))["pictures"] if d["cls"] == what]
    return list(dict.fromkeys(out))


def key_of(name):
    return "".join(c for c in name if c.isalnum())


def mark(key):
    """What a picture hangs on: its scene's own lines, and those of the helpers its file has."""
    f = scenes().SCENES[key]
    mod = sys.modules[f.__module__]
    own = inspect.getsource(f)
    for n, g in sorted(vars(mod).items()):
        if inspect.isfunction(g) and g.__module__ == mod.__name__ and n not in scenes().SCENES and n + "(" in own:
            own += inspect.getsource(g)
    return hashlib.sha1((own + str(PAINT)).encode()).hexdigest()[:12]


def path(kind, key):
    return os.path.join(HOME, "%s_%s_%s.png" % (kind, key, mark(key)))


def save(c, file):
    im = Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA" if c.shape[2] == 4 else "RGB")
    im.save(file + ".tmp", "PNG", compress_level=4)
    os.replace(file + ".tmp", file)


def make(key, again=False, kinds=("Skill", "Near", "Scene")):
    Z = scenes()
    todo = [k for k in kinds if again or not os.path.exists(path(k, key))]
    if not todo:
        return False
    t = Z.take(key)
    for k in todo:
        save({"Scene": lambda: t.scene_picture(), "Near": lambda: t.near_picture(n=300, spp=16), "Skill": lambda: t.cell_picture(n=320, spp=18)}[k](), path(k, key))
    return True


def master(kind, key):
    """A finished painting, 0..1, painted now if it is not there yet."""
    f = path(kind, key)
    if not os.path.exists(f):
        make(key, kinds=(kind,))
    return np.asarray(Image.open(f)).astype(np.float32) / 255


def small(c, size, crisp=0.35):
    """A master at the size it is shown at, a little crisper than the plain mean of its pixels."""
    w, h = size
    c = c if c.shape[2] == 4 else np.dstack([c, np.ones(c.shape[:2], np.float32)])
    q = cv2.resize(np.dstack([c[..., :3] * c[..., 3:], c[..., 3]]).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    if crisp:
        q = q + crisp * (q - cv2.GaussianBlur(q, (0, 0), 0.8))
    a = np.clip(q[..., 3:], 0, 1)
    return np.dstack([np.clip(q[..., :3] / np.maximum(a, 1e-3), 0, 1), a])


def image(c):
    return Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def sheet(keys, out, cols=3):
    import board7
    cw, ch = 576, 350
    b = Image.new("RGB", (cols * cw + 10, ((len(keys) + cols - 1) // cols) * ch + 6), (24, 26, 34))
    d = ImageDraw.Draw(b)
    for i, key in enumerate(keys):
        x, y = 10 + i % cols * cw, 6 + i // cols * ch
        d.rectangle([x - 4, y + 52, x + 403, y + 330], fill=(120, 92, 60))
        im = image(small(master("Scene", key), SIZES["Scene"]))
        b.paste(im, (x, y), im)
        d.rectangle([x + 410, y + 20 + 12, x + 410 + 153, y + 20 + 154], fill=(120, 92, 60))
        im = image(small(master("Near", key), SIZES["Near"]))
        b.paste(im, (x + 412, y + 20), im)
        im = image(small(master("Skill", key), SIZES["Skill"]))
        b.paste(im, (x + 412, y + 184))
        b.paste(im.resize((40, 40), Image.LANCZOS), (x + 502, y + 184))
        d.text((x + 412, y + 300), key, font=board7.font("SemiBold", 14), fill=(236, 230, 214))
    b.save(out, quality=92)
    print(out, b.size)


def bar(keys, out, a_row=9):
    """Cells as the bar has them: is each told from its neighbours at a glance?"""
    rows = [keys[i:i + a_row] for i in range(0, len(keys), a_row)]
    b = Image.new("RGB", (a_row * 90 + 10, len(rows) * 140 + 6), (30, 33, 42))
    for r, row in enumerate(rows):
        for i, key in enumerate(row):
            im = image(small(master("Skill", key), SIZES["Skill"])).convert("RGB")
            b.paste(im, (10 + i * 90, 8 + r * 140))
            b.paste(im.resize((40, 40), Image.LANCZOS), (10 + i * 90, 94 + r * 140))
    b.save(out)
    print(out, b.size)


if __name__ == "__main__":
    os.makedirs(HOME, exist_ok=True)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if a[0] == "make":
        import time
        for k in keys_of(a[1]):
            if k not in scenes().SCENES:
                continue
            t = time.time()
            print(k, "%.0f s" % (time.time() - t) if make(k, "--again" in sys.argv) else "is there", flush=True)
    elif a[0] == "sheet":
        sheet(keys_of(a[1]), a[2])
    elif a[0] == "bar":
        bar(keys_of(a[1]), a[2])
    elif a[0] == "left":
        have = scenes().SCENES
        for c in CLASSES:
            l = [k for k in keys_of(c) if k not in have]
            print(c, len(l), " ".join(l))
