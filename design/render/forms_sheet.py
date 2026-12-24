"""The evolutions as a fight shows them, a sheet a class and a row a form: on its way, the hit, right after, what is left, later.

    mvn -o test -Dtest=FormSheetTest -Dsheet.out=/tmp/moments.jsonl [-Dsheet.of="Mage,Fire Hawk"]
    python3 forms_sheet.py /tmp/moments.jsonl <folder>/ [class or form ...]        WIDE=480 is the width of one picture

The first line plays each form's best scene on a board (world/FormMoments) and writes what stands, flies, lies and is worn at
each of its moments; this file draws that with the pack's own models, the way the fight's camera sees it, the part of the
picture where something is. The bodies are stand-ins of ours (stand5.py). What is Hytale's is a plain shape: the arrow, the wolf of
fire, the bolt of a spell that has none of ours. The game's own particles are not in it.

A picture is kept (PROP3_OUT/forms/) and taken again as long as nothing in it has changed.
"""
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import blocky as B
import prop3 as P
import stand5 as T

PX = 64
W = int(os.environ.get("WIDE", 480))
H = W * 9 // 16
FONT = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
KEPT = P.OUT + "forms/"
LIGHT = np.array((-0.45, 0.85, 0.5)) / np.linalg.norm((-0.45, 0.85, 0.5))
TINT = {"fire": (1.5, .62, .42), "light": (1.5, 1.28, .62), "earth": (.92, .78, .62), "plain": (.72, .72, .74), "wind": (.78, 1.12, 1.02),
        # what the lands' creatures wear (worn5.COLOURS)
        "cold": (.46, .48, .54), "heat1": (1.35, .55, .40), "heat2": (1.7, .86, .40), "heat3": (2.0, 1.55, .90), "ice": (.60, .98, 1.45), "storm": (.86, .76, 1.5), "steel": (1.05, 1.1, 1.22),
        "arrow": (.82, 1.08, .60), "spell": (1.18, .60, 1.5)}
# a stand-in for each creature of the scenes; any other body is a dark block of its size
KIND = {"Trork Warrior": "tusker", "Trork Chieftain": "tusker", "Zombie": "rotter", "Ghoul": "wailer", "Skeleton Archer": "archer", "Trork Doctor Witch": "wailer"}
# the colour of a block by the beginning of its name, the longest that fits; "same" is the lawn
BLOCKS = {
    "same": (92, 142, 56), "Soil_Dirt": (124, 86, 54), "Soil_Dirt_Burnt": (70, 50, 40), "Soil_Gravel": (150, 140, 130), "Soil_Ash": (104, 100, 102), "Soil_Snow": (240, 244, 250),
    "Soil_Grass": (92, 142, 56), "Soil_Grass_Burnt": (84, 70, 40), "Soil_Grass_Cold": (126, 170, 150), "Soil_Grass_Sunny": (160, 196, 62), "Soil_Grass_Wet": (60, 104, 58),
    "Rock_Stone": (112, 112, 116), "Rock_Stone_Cobble": (132, 130, 128), "Rock_Stone_Mossy": (104, 122, 92), "Rock_Ice": (150, 208, 244), "Rock_Ice_Permafrost": (196, 226, 240),
    "Rock_Magma_Cooled": (62, 48, 46), "Rock_Volcanic": (52, 46, 54), "Rock_Volcanic_Cracked_Lava": (232, 96, 24), "Rock_Volcanic_Cracked_Incandescent": (255, 150, 40),
    "Rock_Crystal_Yellow_Block": (255, 226, 96), "Rock_Gold_Brick_Smooth": (226, 180, 70),
    "Rubble": (128, 120, 112), "Rubble_Ice": (190, 226, 246), "Rubble_Magma": (90, 60, 50),
    "Plant": (200, 230, 220), "Plant_Flower_Common_White": (250, 250, 244), "Plant_Flower_Common_Yellow": (252, 214, 70), "Plant_Petals_Yellow": (250, 204, 84),
}
# how far some things reach above where they stand, in blocks: the picture is cut so that they are in it
TALL = {"Rpg_Guest_Fire_Hawk": 1.0, "Rpg_Guest_Sun": 1.3, "Rpg_Guest_Banner": 2.9, "Rpg_Guest_Great_Die": 1.0, "Rpg_Guest_Great_Shield": 2.6, "Rpg_Worn_Die": 0.9, "Rpg_Worn_Bomb": 1.0, "Rpg_Worn_Coin": 0.7}
# what shows the bolt of a spell whose own the game draws
BOLT = {"fire": "Fire", "ice": "Ice", "storm": "Storm", "light": "Light", "earth": "Stone", "arcane": "Mana", "heal": "Leaf", "wind": "Leaf"}


# ------------------------------------------------------------------------------------------------ parts
_models, _figures = {}, {}


def pack(name):
    """One of the pack's models: its nodes, its texture, its clips."""
    if name not in _models:
        asset = json.load(open(f"{P.REPO}/assets/Server/Models/{name}.json"))
        common = f"{P.REPO}/assets/Common/"
        clips = {k: json.load(open(common + v["Animations"][0]["Animation"])) for k, v in asset["AnimationSets"].items()}
        _models[name] = (json.load(open(common + asset["Model"])), np.array(Image.open(common + asset["Texture"]).convert("RGBA")), clips)
    return _models[name]


def turned(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def aimed(way):
    """A thing that lies along z, laid along this way."""
    d = np.array((way[0], way[2], way[1]), float)
    n = np.linalg.norm(d)
    d = d / n if n > 1e-9 else np.array((1.0, 0, 0))
    side = np.cross((0, 1, 0), d)
    m = np.linalg.norm(side)
    side = side / m if m > 1e-6 else np.array((1.0, 0, 0))
    return np.stack([side, np.cross(d, side), d], 1)


def figure(name, foe, box):
    """The stand-in of a body: its nodes, its texture, how low and how high it reaches (None: made to the body's own size)."""
    kind = KIND.get(name) if foe or name in KIND else name
    if kind not in T.FIGURES:
        kind = "tusker" if box[3] > box[0] + box[1] else None
    key = kind or tuple(round(v, 2) for v in box)
    if key not in _figures:
        if kind is None:
            _figures[key] = P.stand_in(box, False) + (None,)
        else:
            rig = T.FIGURES[kind]()
            rig.sc.finalize([rig.root])
            atlas, _, _ = B.pack_atlas([rig.root], width=256)
            model = B.to_json([rig.root])
            ys = np.concatenate([np.asarray(f["verts"])[:, 1] for f in B.flatten(model)])
            _figures[key] = (model, atlas, (float(ys.min()), float(ys.max())))
    return _figures[key]


def slab(size, at, texture):
    out = []
    for normal, corners in B._BOX_FACES.values():
        verts = np.array([[at[i] + c[i] * size[i] / 2 for i in range(3)] for c in corners], float)
        out.append({"verts": verts, "uvs": np.array(B._QUAD_UV, float), "normal": np.array(normal, float), "layout": (0, 0, 4, 4), "shading": "standard", "double": False, "tex": texture})
    return out


class Picture:
    """What one picture is made of: faces, and the textures they are painted with."""

    def __init__(self):
        self.faces, self.textures, self.index = [], [], {}

    def texture(self, key, make):
        if key not in self.index:
            self.index[key] = len(self.textures)
            self.textures.append(make())
        return self.index[key]

    def colour(self, rgb):
        def one():
            a = np.zeros((4, 4, 4), np.uint8)
            a[...] = (*rgb, 255)
            return a
        return self.texture(rgb, one)

    def add(self, faces, turn, size, at):
        for f in faces:
            f["verts"] = (np.asarray(f["verts"], float) * size) @ turn.T + np.array(at, float) * PX
            f["normal"] = turn @ np.asarray(f["normal"], float)
            self.faces.append(f)

    # ---- the ground, a block a cell where it is other than the lawn

    def ground(self, cells):
        shown, columns, deep = {}, {}, set()
        for x, y, z, name in cells:
            shown[(x, y, z)] = name

        def at(x, y, z):
            """The block that stands there: "" for none, "same" for the lawn's own top."""
            own = "same" if y == -1 else "Soil_Dirt" if y < -1 else ""
            name = shown.get((x, y, z), own)
            return (own or "same") if name.startswith("=") or name == "same" else name

        for x, y, z in shown:
            columns.setdefault((x, z), set()).add(y)
            if y <= -1 and at(x, y, z) == "":                   # a hole: its own sides are seen, and its neighbours'
                deep |= {(x, z), (x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)}
        for x in range(-17, 18):
            for z in range(-14, 8):
                for y in sorted({-1} | columns.get((x, z), set()) | ({-2, -3, -4, -5} if (x, z) in deep else set())):
                    name = at(x, y, z)
                    if name:
                        self.block(x, y, z, name, at)

    def block(self, x, y, z, name, at):
        small, half = name.startswith(("Rubble", "Plant")), name.endswith("_Half")
        wide, high = 0.42 if small else 1.0, 0.34 if small else 0.5 if half else 1.0
        middle = (x + 0.5, y + high / 2, z + 0.5)
        rgb = next((BLOCKS[k] for k in sorted(BLOCKS, key=len, reverse=True) if name.startswith(k)), (255, 0, 255))
        for normal, corners in B._BOX_FACES.values():
            if normal[1] < 0 or normal[1] == 0 and (normal[2] < 0 or abs(x) > 16 or z > 6 or z < -13):
                continue                                        # not seen from the fight's side
            beside = at(x + int(normal[0]), y + int(normal[1]), z + int(normal[2]))
            if not small and not half and beside and not beside.startswith(("Rubble", "Plant")) and not beside.endswith("_Half"):
                continue
            k = (0.62 + 0.42 * max(0, float(np.dot(normal, LIGHT)))) * (0.95 + 0.10 * ((x * 7 + z * 13 + y * 5) % 5) / 4)
            if name == "same":
                k *= 0.94 + 0.09 * ((x + z) % 2)
            c = tuple(int(min(255, v * k)) for v in rgb)
            verts = np.array([[middle[0] + a * wide / 2, middle[1] + b * high / 2, middle[2] + d * wide / 2] for a, b, d in corners]) * PX
            self.faces.append({"verts": verts, "uvs": np.array(B._QUAD_UV, float), "normal": np.array(normal, float), "layout": (0, 0, 4, 4), "shading": "flat", "double": False,
                               "tex": self.colour(c)})

    # ---- who stands there

    def body(self, b):
        model, atlas, span = figure(b["name"], b["foe"], b["box"])
        f, r, u = b["at"]
        tint = b.get("tint")

        def coloured():
            a = atlas.astype(float)
            a[..., :3] = np.clip(a[..., :3] * TINT[tint], 0, 255)
            return a.astype(np.uint8)
        faces = B.flatten(model, texture_id=self.texture((b["name"], tint, None if span else tuple(b["box"])), coloured if tint else lambda: atlas))
        turn = 360 * b["turns"]
        if span is None:
            self.add(faces, turned((0 if b["foe"] else 180) + turn), 1.0, (f, u, r))
            return
        self.upright(faces, span, turned((-90 if b["foe"] else 90) + turn), b["box"][3], (f, u, r), b["down"])

    def upright(self, faces, span, turn, tall, at, down=False):
        for q in faces:
            q["verts"] = np.asarray(q["verts"], float) - np.array((0, span[0], 0))
        if down:
            turn = turn @ B.q_to_mat(B.q_axis("x", -88))
        self.add(faces, turn, tall * PX / (span[1] - span[0]), (at[0], at[1] + (0.25 if down else 0), at[2]))

    # ---- what flies, stands beside them, is worn, hangs between two

    def thing(self, t):
        name, size, way, (f, r, u) = t["model"], t["size"], t.get("to"), t["at"]
        if name == "Arrow_Crude":
            self.add(self.arrow(), aimed(way), size * 1.15, (f, u, r))
        elif name == "Emberwulf":
            model, atlas, _ = figure("wolf", True, (1.5, 1.69, 0.49, 1.76))
            hot = lambda: np.clip(atlas.astype(float) * (3.2, 1.3, 0.7, 1), 0, 255).astype(np.uint8)
            self.add(B.flatten(model, texture_id=self.texture(name, hot)), turned(180), size, (f, u, r))
        elif name.startswith("="):                              # one of the enemies, who stands with the band
            model, atlas, span = figure(name[1:], True, (0.52, 0.5, 0.6, 2.2))
            self.upright(B.flatten(model, texture_id=self.texture(name, lambda: atlas)), span, turned(90), 2.2, (f, u, r))
        else:
            if name == "Fireball":                              # the game's own flight: a flame of ours in its place
                name, size, way = "Rpg_Mote_Fire", size * 3.2, None
            self.model(name, t.get("clip") or "Loop", t["ms"], aimed(way) if way else turned(t["yaw"]), size, (f, u, r))

    def model(self, name, clip, ms, turn, size, at):
        model, atlas, clips = pack(name)
        c = clips.get(clip) or clips["Loop"]
        frame = ms * 60 / 1000
        frame = frame % c["duration"] if clip.startswith("Loop") or clip == "Fly" else min(frame, c["duration"])
        self.add(B.flatten(model, pose=B.sample_anim(c, frame), texture_id=self.texture(name, lambda: atlas)), turn, size, at)

    def arrow(self):
        wood, vane = self.colour((176, 124, 66)), self.colour((238, 226, 204))
        return slab((5, 5, 58), (0, 0, 0), wood) + slab((14, 2, 14), (0, 0, -22), vane) + slab((2, 14, 14), (0, 0, -22), vane) + slab((8, 8, 9), (0, 0, 31), vane)

    def bolt(self, t):
        f, r, u = t["at"]
        if t.get("element") in (None, "plain"):
            self.add(self.arrow(), aimed(t["to"]), 1.0, (f, u, r))
        else:
            self.model("Rpg_Mote_" + BOLT.get(t["element"], "Light"), "Loop", 500, turned(t["yaw"]), 1.0 if t["element"] == "ice" else 2.0, (f, u, r))

    def hit(self, h):
        """A blow's own picture, or a few leaves where the game's own system plays for a mend."""
        (f, r, u), frame, look = h["at"], h["ms"] * 60 / 1000, h.get("look")
        if h.get("round"):                                      # what stands round a body (wards6.py)
            (f, r, u), at = h["round"]["at"], h["round"]
            clip = pack(look)[2]["Play"]
            if frame <= clip["duration"]:
                self.model(look, "Play", h["ms"], turned(at["yaw"]), at["scale"], (f, u, r))
            return
        if look and look.startswith("Rpg_Prop_"):                               # ours, as it is in the pack; what lies on the ground is at the feet
            model, atlas, clips = pack(look)
            clip = next(iter(clips.values()))
            if frame <= clip["duration"]:
                faces = B.flatten(model, pose=B.sample_anim(clip, frame), texture_id=self.texture(look, lambda: atlas))
                self.add(faces, turned(h["yaw"]), h["scale"], (f, u if h.get("ground") else u - P.CHEST / PX * h["scale"], r))
        elif look in ("Effect_Heal", "Buff_Windstrikes"):
            for j in range(5):
                q = j / 5 * math.tau + frame * 0.05
                self.model("Rpg_Mote_Leaf", "Loop", h["ms"] + 333 * j, turned(h["yaw"]), 0.9, (f + 0.5 * math.cos(q), u - 0.5 + frame * 0.02 + 0.2 * (j % 2), r + 0.4 * math.sin(q)))


# ------------------------------------------------------------------------------------------------ the camera
def shot(f):
    """The fight's eye, where it looks, and which way is right and up in its picture."""
    eye, at = (np.array((f[k][0], f[k][2], f[k][1]), float) for k in ("eye", "at"))
    ahead = (at - eye) / np.linalg.norm(at - eye)
    right = np.cross(ahead, (0, 1, 0))
    right /= np.linalg.norm(right)
    return eye, ahead, right, np.cross(right, ahead)


def part(frames):
    """The part of the fight's picture everything of these moments is in: its middle and half its height, as shares of the distance."""
    seen = []
    for f in frames:
        eye, ahead, right, up = shot(f)
        points = []
        for b in f["bodies"]:
            x, z, y = b["at"]
            wide = max(b["box"][:3])
            if not b["down"]:
                points += [(x + dx, max(0, y) + dy, z) for dx in (-wide, wide) for dy in (0, b["box"][3] * 1.05)]
        for t in f["things"]:
            x, z, y = t["at"]
            if not (t["model"].startswith("Rpg_Shot") and y > 4):       # (what falls out of the sky comes from above the picture)
                points += [(x - 0.3, y, z), (x + 0.3, y + TALL.get(t["model"], 0.35) * max(1, t["size"]), z)]
        for x, y, z, name in f["ground"]:
            if y >= 0 and name:
                points += [(x, y + 1, z), (x + 1, y + 1, z + 1)]
        for p in points:
            d = np.array(p, float) - eye
            far = float(d @ ahead)
            if far > 0.5:
                seen.append((float(d @ right) / far, float(d @ up) / far))
    x, y = np.array(seen).T
    whole = math.tan(math.radians(frames[0]["fov"]) / 2)
    half = min(whole, max((y.max() - y.min()) / 2, (x.max() - x.min()) / 2 * 9 / 16) * 1.10 + 0.012)
    room = whole - half
    return (float(np.clip((x.min() + x.max()) / 2, -room * 16 / 9, room * 16 / 9)), float(np.clip((y.min() + y.max()) / 2 + 0.01, -room, room)), half)


def draw(f, cut):
    p = Picture()
    p.ground(f["ground"])
    for b in f["bodies"]:
        p.body(b)
    for t in f["things"]:
        p.thing(t)
    for t in f["bolts"]:
        p.bolt(t)
    for h in f["hits"]:
        p.hit(h)
    night = 0.0
    if "hour" in f:
        from_noon = min(abs(f["hour"] - 12), 24 - abs(f["hour"] - 12))
        night = max(0.0, min(1.0, (from_noon - 6) / 5))
    eye, ahead, right, up = shot(f)
    look = eye + (ahead + cut[0] * right + cut[1] * up) * 10
    fov = 2 * math.degrees(math.atan(cut[2] / math.sqrt(1 + cut[0] ** 2 + cut[1] ** 2)))
    sky = [tuple(int(v) for v in np.array(day, float) * (1 - night) + np.array(dark, float) * night) for day, dark in (((120, 176, 232), (18, 22, 48)), ((168, 206, 236), (34, 40, 74)))]
    return B.render(p.faces, p.textures, tuple(eye * PX), tuple(look * PX), size=(W, H), fov=fov, ssaa=2, flat_light=0.98 - 0.62 * night, bloom=0.16, bg_top=sky[0], bg_bottom=sky[1]).convert("RGB")


def kept(f, cut):
    """The picture of a moment: drawn, or taken as it was if the same things with the same models were drawn before."""
    h = hashlib.sha1(json.dumps([{k: v for k, v in f.items() if k != "title"}, [round(v, 5) for v in cut], W], sort_keys=True).encode())
    for name in sorted({t["model"] for t in f["things"]}):
        path = f"{P.REPO}/assets/Server/Models/{name}.json"
        if os.path.exists(path):
            asset = json.load(open(path))
            for file in [asset["Model"], asset["Texture"]] + [v["Animations"][0]["Animation"] for v in asset["AnimationSets"].values()]:
                h.update(open(f"{P.REPO}/assets/Common/{file}", "rb").read())
    path = KEPT + h.hexdigest() + ".png"
    if not os.path.exists(path):
        os.makedirs(KEPT, exist_ok=True)
        draw(f, cut).save(path)
    return Image.open(path).convert("RGB")


# ------------------------------------------------------------------------------------------------ the sheets
def font(kind, size):
    return ImageFont.truetype(FONT % kind, size)


def sheet(title, forms, path):
    head, gap = 64, 6
    cols = max(5, max(len(r["frames"]) for r in forms))
    board = Image.new("RGB", (cols * (W + gap) + gap, 70 + len(forms) * (H + head + gap)), (17, 19, 26))
    pen = ImageDraw.Draw(board)
    pen.text((16, 16), title, font=font("Bold", 30), fill=(244, 238, 224))
    for i, r in enumerate(forms):
        y = 70 + i * (H + head + gap)
        pen.text((gap + 8, y + 4), r["form"], font=font("Bold", 24), fill=(255, 214, 110))
        pen.text((gap + 20 + pen.textlength(r["form"], font=font("Bold", 24)), y + 9), "of " + r["of"], font=font("Regular", 18), fill=(160, 166, 184))
        pen.text((gap + 8, y + 36), r["tells"], font=font("Regular", 17), fill=(214, 218, 228))
        cut = part(r["frames"])
        for j, f in enumerate(r["frames"]):
            x = gap + j * (W + gap)
            board.paste(kept(f, cut), (x, y + head))
            pen.rectangle((x, y + head, x + pen.textlength(f["title"], font=font("SemiBold", 15)) + 12, y + head + 22), fill=(17, 19, 26))
            pen.text((x + 6, y + head + 2), f["title"], font=font("SemiBold", 15), fill=(230, 232, 240))
        print(r["cls"], r["form"], flush=True)
    board.save(path)
    print(path, board.size, flush=True)


if __name__ == "__main__":
    moments, folder, asked = [json.loads(line) for line in open(sys.argv[1])], sys.argv[2], sys.argv[3:]
    os.makedirs(os.path.dirname(folder) or ".", exist_ok=True)
    by = {}
    for r in moments:
        if not asked or r["cls"] in asked or r["form"] in asked:
            by.setdefault(r["cls"] if not asked or r["cls"] in asked else "Some", []).append(r)
    for cls, forms in by.items():
        sheet(f"{cls}: {len(forms)} {'tricks' if forms[0]['cls'].startswith('Land') else 'evolutions'}, each in its moments", forms, folder + cls.lower().replace(" ", "_") + ".png")
