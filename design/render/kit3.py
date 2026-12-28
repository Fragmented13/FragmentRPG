"""The interface's own textures (look 5: Hewn, thinned; Dec 21, 2026), at 1x and @2x, with a manifest (kit.json: each
piece's size, 9-slice border, pad and face) for tools/hud_ui.py, the Java and UiMarkupTest.

python3 kit3.py [folder]     default: assets/Common/UI/Custom/Hud/FragmentRPG/Kit (the plugin's own pack; its manifest
                             goes to src/main/resources/rpg/kit.json, a scratch folder's into the folder)
python3 kit3.py only <start of a name> ...    those pieces alone, the others and the manifest's other rows kept
python3 kit3.py frames       the frames, the keys and the bars alone, in a second (after tools/zoom.py or a rim was changed)
python3 kit3.py sheet        every piece on one sheet, to look the kit over (out/p3/kit_export.png)

Where a piece comes from:
    thin5.py     the frames (Slab...), rows, pills, rims, keys, pips, aims, coins, the numbers cut for a blow (Num...)
    hud3.py      the pennants of the turn rail (a foe's foot is cut in two points), the bars, a skill's cell
    paint3..5    the paintings done by hand: the moves, the class marks
    forms5.py    the paintings made from a row of pictures.json: cards, evolved spells, statuses, elements, the camp's things
    faces5.py    the ten of the band
    creatures5.py  the creatures of the road, by their heads
    here         words and digits baked in the title face (the client draws only its own fonts), masks, the wheel of light

A picture comes in the sizes it is shown at, because the client keeps no smaller copies of a texture and one drawn at a
third of its size crawls: Art_ (360 px, one file: the figure
alone, cut out of its painting by kit6.py) for a pick, before its Mat_, Skill_ (72) for the bar's cell, Mini_ (40)
for a row, an enemy's shown move and the ribbon, St_ (28) for a status, El_ (24) for an element, Thing_ (72) for what a camp
offers, Face_ (128), FaceS_ (48) and FaceR_ (34, round, in its ring) for one of the band or a class. A piece named Word_ is a name in gold leaf; Big_ a screen's title.

Slab pieces are 9-slices: a small square whose corners hold the stepped corner, its shadow and glow round it ("pad" in
kit.json: lay it that many pixels up and left of its place). A face is a square picture, and what cuts it to its place lies
OVER it: a pennant is PennantBack (the light behind the face), the face, then Pennant (the cloth, with a hole where the
face shows, and its ring); on a plate it is the face, then Lip. kit.json's "face" gives the square the face fills. A
creature shows our own painting of its head (Dec 23: the game's picture is of the whole body, and a head cut from it is a
blur or nothing at the rail's size); one without a painting keeps the game's (Icons/ModelsGenerated/<Role>.png, 128 px,
shown by an AssetImage as the game's Memories page shows it), else a plain mark. world/Faces.java chooses.
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import hashlib
import hud3
import paint3
import paint4                               # the class marks, the skills that showed the staff, the cards' tags (Dec 16)
import paint5                               # the creatures' and allies' moves that showed the staff (Dec 17, night K4)
import forms5                               # a picture from a row of data (Dec 21)
import thin5                                # the thinned frames, the keys, the pips, the numbers (Dec 21)
import faces5                               # the ten of the band (Dec 22)
import creatures5                           # the creatures of the road (Dec 23)
import kit6                                 # the die in its dish, the bosses, the moments (Dec 24)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import atlas                                # how many pixels each may have (Dec 24)
import zoom                                 # how large the interface is drawn (Dec 25)
from hud3 import S, HEWN, OUT, bar, token, icon, font, fin

ST = HEWN
IDLE = dict(HEWN, line=(150, 166, 194), line_hi=(208, 220, 240))     # a pennant of one who waits: gold is for who acts
HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "..", "src", "main", "resources", "rpg")
PACK = os.path.join(HERE, "..", "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Kit")
MANIFEST = os.path.join(HERE, "..", "..", "src", "main", "resources", "rpg", "kit.json")
# The pack's folder holds textures only: everything under Common goes to every client, and nothing has shown what a
# client or the server's asset check makes of a stray .json there. The manifest lies with the plugin's other data.
# key: the painting (paint3.py)     the test fight's moves; a move with no picture yet shows Skill_Strike
SKILLS = {"Strike": "strike", "Fireball": "fireball", "FrostBolt": "frost", "Guard": "guard", "Inferno": "inferno",
          "Potion": "potion", "Maul": "claw", "Roar": "roar", "Bite": "bite", "Shot": "arrow", "HeavySwing": "axe",
          "Chop": "axe", "Lock": "lock",
          # Dec 16 (paint4.py): a melee Strike and the Healer's, and every hero skill that showed the staff until then
          "Blade": "blade", "Sceptre": "sceptre", "HeavyBlow": "heavy_blow", "Cleave": "cleave", "Shatter": "shatter", "Rally": "rally",
          "Sunder": "sunder", "Execute": "execute", "ShieldBash": "shield_bash", "Taunt": "taunt", "Bulwark": "bulwark", "Slam": "slam",
          "HoldTheLine": "hold_the_line", "Bastion": "bastion", "Mend": "mend", "Smite": "smite", "Circle": "circle", "Ward": "ward",
          "Sanctuary": "sanctuary", "Revival": "revival", "Daybreak": "daybreak", "Explosion": "explosion", "LavaWave": "lava_wave",
          "EarthArmor": "earth_armor", "BlackHole": "black_hole", "Grit": "grit",
          # Dec 16, night K2 (paint4.py): the Ranger's six skills and her power; her Strike keeps Shot
          "AimedShot": "aimed_shot", "PinningShot": "pinning_shot", "ArrowRain": "arrow_rain", "Quarry": "quarry",
          "PiercingShot": "piercing_shot", "Skyfall": "skyfall", "Steady": "steady",
          # Dec 17, night K3 (paint4.py): the Skald's five skills, her Signature and her power; her Strike keeps Sceptre
          "WarChant": "war_chant", "Jeer": "jeer", "RousingAir": "rousing_air", "Tempo": "tempo", "Dirge": "dirge", "Anthem": "anthem",
          "Encore": "encore",
          # Dec 17, night K4 (paint5.py): the creatures' and the allies' moves that showed the staff or another idea's picture
          "Burst": "burst", "Earthsplitter": "earthsplitter", "Hex": "hex", "Chant": "chant", "Talon": "talon", "Gust": "gust",
          "Rend": "rend", "Pounce": "pounce"}
# a class's cell on the run's first question (Class_<Class>): the Mage's is her cap, Face_Mage's painting cut as a cell
CLASSES = {"Tank": "class_tank", "Warrior": "class_warrior", "Mage": "mage", "Healer": "class_healer", "Ranger": "class_ranger",
           "Skald": "class_skald"}
# a card's cell by its tag (Card_<Tag>), for a card that does not change one skill alone (look.json kit.road "tag-<tag>")
CARDS = {"Fire": "card_fire", "Ice": "card_ice", "Arcane": "card_arcane", "Blade": "card_blade", "Guard": "card_guard", "Mend": "card_mend",
         "Light": "card_light", "Fate": "card_fate", "Shield": "card_shield", "Taunt": "card_taunt", "Bow": "card_bow", "Hunt": "card_hunt",
         "Mark": "card_mark", "Verse": "card_verse", "Jeer": "card_jeer", "Tempo": "card_tempo"}
FACES = {"Mage": "mage", "Tank": "class_tank", "Warrior": "class_warrior", "Healer": "class_healer", "Ranger": "class_ranger",
           "Skald": "class_skald"}
                                            # a hero has no picture in the game's files: its class's mark stands for it:
                                            # take A, the painted cap (paint3.cap), on a ground of its own
HATS = {"Mage": "hat3d"}                    # take B, the hat as a block model (bust3.hat): kept beside A (Angel, Nov 30: "they
                                            # can serve different purposes, so save both"). Hat_<Class> on A's ground, and
                                            # Hat_<Class>_Cut on nothing, as the game's own pictures of creatures and items are
# a screen's title, baked large: Big_<Key>
TITLES = {"PickACard": "Pick a card", "Evolve": "Evolve a spell", "Victory": "Victory", "Defeat": "Defeat", "RoadIsYours": "The road is yours", "CarriedHome": "Carried home",
          "LearnASpell": "Learn a spell"}                       # (a spell that comes when the bar is full: which one stands on its card)


MAT = {}                                    # a row's key: the mat its large picture lies under, filled in by pieces()
FACE = {}                                   # piece: the square a face fills in it (x, y, side), filled in by pieces()


def kept():
    """paint3.painted, kept on disk by the painters' own code: the hand-painted moves take two minutes to paint again."""
    h = hashlib.sha1()
    for f in ("brush3.py", "paint3.py", "paint4.py", "paint5.py", "bust3.py"):
        h.update(open(os.path.join(HERE, f), "rb").read())
    code, plain = h.hexdigest()[:16], paint3.painted

    def painted(name, size=128):
        if name not in paint3._DONE:
            path = os.path.join(forms5.CACHE, "hand-%s-%s.png" % (name, code))
            if os.path.exists(path):
                paint3._DONE[name] = Image.open(path).convert("RGBA")
            else:
                plain(name, size)
                os.makedirs(forms5.CACHE, exist_ok=True)
                paint3._DONE[name].save(path)
        return paint3._DONE[name].resize((size, size), Image.LANCZOS)

    paint3.painted = painted


def padded(im, pad):
    im.info["pad"] = pad
    return im


def data(name):
    return json.load(open(os.path.join(RULES, name + ".json"), encoding="utf-8"))


def key(name):
    """A name as Kit.key makes it: letters and digits alone."""
    return "".join(ch for ch in name if ch.isalnum())


def hero_moves():
    """The moves a hero can have, its class power, and what everyone has, by the rules' names."""
    out = ["Guard", "Potion"]
    for c in data("classes"):
        if c["seat"] == "hero":
            out += [k["skill"] for k in c["kit"]] + [c["sig"], c["power"]]
    return list(dict.fromkeys(out))


def tags_wanted(rows):
    """The tags whose painting a card still needs: it has no row of its own, and changes no one spell alone."""
    have, spells, out = {r["key"] for r in rows}, set(hero_moves()), set()
    for c in data("cards")["cards"]:
        on = {m["key"].split("@", 1)[1] for m in c.get("mods", []) if "@" in m["key"]}
        if key(c["id"]) not in have and not (len(on) == 1 and next(iter(on)) in spells):
            out.add(c["tag"].capitalize())
    return out


def die(stops, px, front, lit=1.0):
    """A d20 on nothing, its front face plain, for a number to stand on."""
    import brush3 as B
    p = B.Paint(np.zeros((B.N, B.N, 3), np.float32), seed=3)
    paint4.d20(p, (0.5, 0.5), 0.45, stops, 5, face=front, lit=lit)
    solid = (np.clip(p.a, 0, 1) > 0.5).astype(np.float32)
    out = np.asarray(p.finish(edge=0.020, edge_col=(7, 6, 18), wob=0.0, shadow=None, bloom=0.25, tex=0.03).convert("RGB"))
    w = 0.020 * B.N
    alpha = np.maximum(solid, 1 - np.clip((B.dout(solid) - (w - 1.2)) / 2.4, 0, 1))
    return Image.fromarray(np.dstack([out, (alpha * 255).round().astype(np.uint8)]), "RGBA").resize((px * S, px * S), Image.LANCZOS)


# What is a painting is written in so many flat colours: under half the bytes, and nearer the game's own icons, which are flat
# tones with firm edges. Everything else keeps every colour it has.
FLAT = {"Heart": 96, "Cards": 96, "Star": 96, "Flip": 96, "RoadDie": 96, "Art": 128, "Mini": 96, "Skill": 160, "Class": 160, "Card": 160, "Thing": 160, "St": 96, "El": 96, "Face": 160, "FaceS": 96, "FaceR": 0, "Hat": 200}


def indexed(im, n):
    """An RGBA picture as an indexed one of 256 colours at most, as the game's own interface has them (Custom/Common/IconCheckGreen
    .png and its fellows, 0.8.3): the opaque part in n colours, the few that are not in a handful more. None if it has too
    many that are half seen (a shadow, a glow): those stay as they are."""
    a = np.asarray(im)
    flat = a.reshape(-1, 4)
    seen, inverse = np.unique(flat.view(np.uint32).ravel(), return_inverse=True)
    if len(seen) <= 256:                                        # nothing is lost
        table = seen.view(np.uint8).reshape(-1, 4)
        index = inverse.astype(np.uint8)
    elif n:
        solid = flat[:, 3] == 255
        half = ~solid & (flat[:, 3] > 0)
        if half.mean() > 0.12:
            return None
        table, index = [(0, 0, 0, 0)], np.zeros(len(flat), np.uint8)
        q = Image.fromarray(np.asarray(im.convert("RGB")).reshape(-1, 3)[solid][None, :, :]).quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal, used = np.array(q.getpalette()).reshape(-1, 3), int(np.asarray(q).max()) + 1
        index[solid] = np.asarray(q).ravel() + 1
        table += [tuple(int(v) for v in c) + (255,) for c in pal[:used]]
        for lv in range(8):
            m = half & (flat[:, 3] // 32 == lv)
            if m.any():
                index[m] = len(table)
                table.append(tuple(int(v) for v in flat[m].mean(axis=0)))
        table = np.array(table, np.uint8)
    else:
        return None
    out = Image.fromarray(index.reshape(im.height, im.width), "P")
    out.putpalette(table[:, :3].astype(np.uint8).tobytes())
    if (table[:, 3] < 255).any():
        out.info["transparency"] = table[:, 3].astype(np.uint8).tobytes()
    return out


# Letters and numbers cut on nothing: their soft edges need shades of see-through, so the 256 colours are shared out over colour and
# clearness together. A quarter of the bytes, a shade in 255 off.
SOFT = ("Word", "Big", "Digit", "NumHit", "NumCrit", "NumHeal", "NumHurt", "NumShield", "Pennant", "PennantBack", "FaceR", "Dice")


def write(im, name, path):
    if name.split("_")[0] in kit6.SOFT:
        q = kit6.indexed(im)
        q.save(path, optimize=True, transparency=q.info["transparency"])
        return
    if name.split("_")[0] in SOFT:
        im.convert("RGBA").quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(path, optimize=True)
        return
    small = indexed(im.convert("RGBA"), FLAT.get(name.split("_")[0], 0))
    if small is None:
        im.save(path, optimize=True)
    else:
        small.save(path, optimize=True, **({"transparency": small.info["transparency"]} if "transparency" in small.info else {}))


def scar(w, h):
    """The hatching of a deep wound: stripes of old bone on dried blood, leaning, in the bar's own light from above."""
    y, x = np.mgrid[0:h * S, 0:w * S].astype(np.float32)
    k = ((x + y) / S) % 7.0
    stripe = np.clip(1.6 - np.abs(k - 3.5), 0, 1)[..., None]
    rgb = np.array([58, 20, 34], np.float32) * (1 - stripe) + np.array([176, 150, 142], np.float32) * stripe
    rgb = rgb * (1.12 - 0.42 * (y / (h * S - 1)))[..., None]
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.full((h * S, w * S), 255)]).astype(np.uint8), "RGBA")


def cell_of(im):
    """An evolved spell's painting in the bar's cell, as hud3.painted_cell lays a hand-painted one."""
    n, _pts, m = hud3.cell_shape(72, ST)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(im.resize((n, n), Image.LANCZOS), (0, 0), m)
    out.alpha_composite(hud3.cell_lip(72, ST))
    return out


def cut_corners(im, c):
    """A square picture whose corners are cut in the two block steps every frame of the kit has."""
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), thin5.mask(im.size, thin5.steps(0, 0, im.width - 1, im.height - 1, c)))
    return out


def ringed(im):
    """A small face in its blue ring: whom of us an enemy's shown move is meant for."""
    ring, disc = thin5.ring_face(im.width // S, "ally")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), disc.point(lambda v: 255 if v > 250 else 0))
    out.alpha_composite(ring)
    return out


def word(text, px, colour=None, caps=False):
    """A word in the title face, in gold leaf with its dark edge and shadow, on nothing."""
    f = font("display", px)
    gap = 5 * S if caps else 0
    text = text.upper() if caps else text
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    w = int(sum(d0.textlength(ch, font=f) for ch in text) + gap * (len(text) - 1)) + 12 * S
    h = int(px * S * 1.9)
    im = Image.new("RGBA", (w + (w % 2), h + (h % 2)), (0, 0, 0, 0))
    hud3.gilt(im, (5 * S, int(px * S * 0.22)), text, f, spacing=gap)
    box = im.getbbox()                                      # cut to the letters, a pixel of air round them, even sides
    x0, y0 = max(0, box[0] - S) // 2 * 2, max(0, box[1] - S) // 2 * 2
    x1, y1 = min(im.width, box[2] + S + 1) // 2 * 2, min(im.height, box[3] + S + 1) // 2 * 2
    return im.crop((x0, y0, x1, y1))


def bars():
    """The bars, in the client's own units (as thin5.frames): a sunk track, what fills it a unit in, and what was lost or would be taken; and the band the pennants hang from."""
    o = {"Rail": (thin5.fill(16, 7, (42, 58, 84), (22, 32, 50), edge=thin5.EDGE), 2)}
    for name, h, colours in (("Hp", 8, ST["hp"]), ("Mp", 5, ST["mp"]), ("FoeHp", 6, ST["hp"]), ("MarkHp", 5, ST["hp"]), ("WalkHp", 6, ST["hp"])):
        # a border never takes the whole height: the client's 9-slice keeps a middle band
        o["Track" + name] = (bar(20, h, ST, 0.0, colours), min(3, (h - 1) // 2))
        o["Fill" + name] = (bar(20, h, ST, 1.0, colours).crop((S, S, 19 * S, (h - 1) * S)), 1)
    o["FillLost"] = (bar(20, 8, ST, 0.0, ST["hp"], ghost=1.0).crop((S, S, 19 * S, 7 * S)), 1)
    left = bar(20, 8, ST, 0.0, ST["hp"]).crop((S, S, 19 * S, 7 * S))
    ImageDraw.Draw(left).rectangle([left.width - 2 * S, 0, left.width - 1, left.height - 1], fill=(236, 224, 200, 255))
    o["FillRoom"] = (left, 2)
    # a deep wound (Dec 22): the end of a member's bar that stays empty until the fight is over. The hatching is drawn once, as long as
    # the whole bar, so that no stripe is ever stretched; the room that is left, with a pale mark at its end, is laid over it
    o["WoundHp"] = (scar(100, 6), 0)
    o["FillTake"] = (thin5.fill(20, 3, (255, 232, 168), (244, 178, 78)), 1)                  # what the raised move would take of an enemy's health
    for im, _border in o.values():
        im.info["true"] = True
    return o


def tiles():
    """What is on a body, and an element: small painted tiles, in the client's own units (24 of them, the size they are read at in a fight)."""
    o = {"St_" + d["key"]: (forms5.status(d, 24 * S), 0) for d in forms5.rows("statuses")}
    o.update({"El_" + d["key"]: (forms5.status(d, 24 * S), 0) for d in forms5.rows("elements")})
    o["Dice"] = (die(forms5.VIOLET, 24, forms5.AMBER), 0)                          # a die, beside the number it has to show
    for im, _border in o.values():
        im.info["true"] = True
    return o


def pieces():
    kept()
    hud3.title_font(ST)
    rows = forms5.rows()
    out = dict(thin5.pieces())                             # name: (image drawn at S, border or 0)
    # ---- the turn rail: a pennant is two layers with the face between them; its shadow is laid first
    for name, side, now, w, h in (("Ally", 0, False, 62, 80), ("Foe", 1, False, 62, 80), ("NowAlly", 0, True, 82, 106), ("NowFoe", 1, True, 82, 106)):
        st, cut = ST if now else IDLE, dict(side=side, now=now, kind="none", tail=side == 1)
        cloth = token("x", w, h, st, part="cloth", **cut)
        out["Pennant_" + name] = (cloth, 0)
        out["PennantBack_" + name] = (token("x", w, h, st, part="well", **cut), 0)
        whole_ = token("x", w, h, st, **cut)
        out["PennantShadow_" + name] = (padded(hud3.shadow_of(whole_, blur=0, alpha=0.42, room=14, dx=3, dy=5, soft=(5.0, 0.36, 6)), 14), 0)
        n = int(round(2.16 * w * 0.37))                    # the face's square round the medallion (hud3.token)
        FACE["Pennant_" + name] = (int(round(w / 2 - n / 2)), int(round(h * 0.41 - n / 2)), n)
        if not now:                                        # one who has acted: the same cloth in shade
            dark = Image.new("RGBA", whole_.size, (8, 10, 18, 0))
            dark.putalpha(whole_.split()[3].point(lambda v: v * 132 // 255))
            out["PennantDone_" + name] = (dark, 0)
    for n in range(10):
        out["Digit_%d" % n] = (word(str(n), 34, ST["num"]), 0)
    out.update(bars())
    # ---- the pictures
    for name, pic in SKILLS.items():
        out["Skill_" + name] = (icon(pic, 72, ST, dim=(pic == "lock")), 0)
        if name != "Lock":
            out["Mini_" + name] = (paint3.painted(pic, 40 * S), 0)
    for name, pic in CLASSES.items():
        out["Class_" + name] = (icon(pic, 72, ST), 0)
    wanted = tags_wanted(rows)
    for name, pic in CARDS.items():
        out["Card_" + name] = (icon(pic, 72, ST), 0)
        if name in wanted:
            out["Mini_Card" + name] = (paint3.painted(pic, 40 * S), 0)
    for d in rows:
        im = forms5.painted(d)
        assert "Mini_" + d["key"] not in out, "two pictures are called " + d["key"]
        out["Mini_" + d["key"]] = (im.resize((40 * S, 40 * S), Image.LANCZOS), 0)
        if d["kind"] in ("form", "power"):
            out["Skill_" + d["key"]] = (cell_of(im), 0)
    # ---- a die for a number to stand on: as it rolls, at its best, at its worst; the lower of two; and small, beside the number it needs
    violet, amber = forms5.VIOLET, forms5.AMBER
    out.update(tiles())
    for d in forms5.rows("things"):
        out["Thing_" + d["key"]] = (cell_of(forms5.painted(forms5.plain(d))), 0)
    for name, pic in FACES.items():                                            # 128 px, as the game's own creature pictures are
        out["Face_" + name] = (paint3.painted(pic, 128 * S), 0)
        out["FaceS_" + name] = (paint3.painted(pic, 48 * S), 0)
    for name in faces5.PEOPLE:                                                 # one of the band by their own face; the small one is nearer
        out["Face_" + name] = (faces5.face(name, 128 * S), 0)
        out["FaceS_" + name] = (faces5.small(name, 48 * S), 0)
    for name in list(FACES) + list(faces5.PEOPLE):
        out["FaceS_" + name] = (cut_corners(out["FaceS_" + name][0], 6 * S), 0)       # (the rim over it on a plate is cut in steps)
        near = faces5.small(name, 34 * S) if name in faces5.PEOPLE else paint3.painted(FACES[name], 34 * S)
        out["FaceR_" + name] = (ringed(near), 0)
    for name in creatures5.CREATURES:                                          # a creature by its head, by the rules' name for it
        out["Face_" + key(name)] = (creatures5.face(name, 128 * S), 0)
        out["FaceS_" + key(name)] = (cut_corners(creatures5.small(name, 48 * S), 6 * S), 0)
        out["FaceR_" + key(name)] = (ringed(creatures5.small(name, 34 * S)), 0)
    for name, motif, ramp in (("Heart", "heart", "blood"), ("Cards", "cards", "arcane"), ("Star", "star", "gold"), ("Flip", "die", "gold"), ("RoadDie", "die", "blood")):
        # beside a number: health, a look again, a level, a flip, a die the road has against the band
        out[name] = (forms5.status({"key": name, "motif": motif, "ramp": ramp}, 24 * S), 0)
    import bust3
    for name, pic in HATS.items():
        out["Hat_" + name] = (paint3.painted(pic, 128 * S), 0)
        out["Hat_" + name + "_Cut"] = (bust3.emblem(128 * S), 0)
    for k in ("wolf", "bear", "skull", "trork"):          # a plain mark for a kind, if the game's own portrait cannot be shown
        out["Mark_" + k.capitalize()] = (hud3.glyph(k, 44, top=(240, 244, 255), bot=(196, 206, 240)), 0)
    out["Fell"] = (hud3.glyph("skull", 24, top=(255, 246, 226), bot=(236, 196, 160)), 0)      # on an enemy's health: the raised move fells it
    # ---- a cell's own dark, and its shadow
    out["CellVeil"] = (thin5.cell_veil(hud3.cell_shape(72, ST)), 0)
    for name, cut in (("CellShadow", hud3.CELL_SHADOW), ("CellShadowUp", hud3.CELL_SHADOW_UP)):
        out[name] = (padded(hud3.shadow_of(icon("strike", 72, ST), **cut), cut["room"]), 0)
    # ---- words in the title face: a hero's moves, the cards and the evolved spells, and the screens' titles
    for w in list(dict.fromkeys(hero_moves() + [d["name"] for d in rows])):
        out["Word_" + key(w)] = (word(w, 32, ST["num"]), 0)
    for k, w in TITLES.items():
        out["Big_" + k] = (word(w, 50, ST["num"]), 0)
    # ---- the die, the bosses, the great moments and the cards of the pages (kit6.py; the figures of the cards are cut out of the same paintings)
    import plan7                                            # the quiet layer: what an enemy means to do, who has the turn (Dec 25)
    more = {**kit6.pieces(), **plan7.pieces(), **plan7.faces()}
    assert not set(more) & set(out), sorted(set(more) & set(out))[:5]
    out.update(more)
    MAT.update(kit6.mats())
    return out


def manifest_of(folder):
    """Where a kit's manifest lies: beside the plugin's data for the pack's own folder, in the folder for any other."""
    return MANIFEST if os.path.normpath(folder) == os.path.normpath(PACK) else os.path.join(folder, "kit.json")


def probe(two):
    """Check 11's question, which file the client draws: the 1x picture says 1x on blue, the @2x one 2x on red."""
    n = 2 if two else 1
    im = Image.new("RGBA", (96 * n, 48 * n), (150, 30, 30, 255) if two else (30, 60, 150, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width - 1, im.height - 1], outline=(255, 255, 255, 255), width=2 * n)
    d.text((im.width // 2, im.height // 2), "2x" if two else "1x", font=ImageFont.truetype(hud3.INTER % "ExtraBold", 30 * n),
           fill=(255, 255, 255, 255), anchor="mm")
    return im


LOOK = os.path.join(os.path.dirname(os.path.dirname(HERE)), "src", "main", "resources", "rpg", "look.json")


def head_masks():
    """A mask for each head square in look.json (kit.heads: a creature's head in the game's own 128 px picture of it),
    and one for the whole picture. White where the picture shows and nothing elsewhere: laid on a picture drawn larger
    than its place, it leaves the head's square alone (tech notes, "Heads cut by a mask"). Ours: no pixel of the game's."""
    heads = json.load(open(LOOK)).get("kit", {}).get("heads", {})
    out = {"HeadMask_Full": Image.new("RGBA", (128 * S, 128 * S), (255, 255, 255, 255))}
    for role, square in sorted(heads.items()):
        if role == "about":
            continue
        x, y, side = square
        assert 0 <= x and 0 <= y and x + side <= 128 and y + side <= 128 and side >= 16, (role, x, y, side)
        im = Image.new("RGBA", (128 * S, 128 * S), (255, 255, 255, 0))
        im.paste((255, 255, 255, 255), (x * S, y * S, (x + side) * S, (y + side) * S))
        out["HeadMask_%d_%d_%d" % (x, y, side)] = im
    return out


def framed(im, sheet, size):
    """A strip whose frames are size (w, h) px: each brought to it by itself, so that none bleeds into the next."""
    fw, fh, per, n = sheet
    out = Image.new("RGBA", (size[0] * per, size[1] * ((n + per - 1) // per)), (0, 0, 0, 0))
    for i in range(n):
        x, y = i % per, i // per
        f = im.crop((x * fw, y * fh, x * fw + fw, y * fh + fh))
        out.paste(f if (fw, fh) == size else f.resize(size, Image.LANCZOS), (x * size[0], y * size[1]))
    return out


def put(name, im, border, folder, manifest):
    """One piece into a folder, and its row into the manifest; how many bytes it takes. How large it is drawn says tools/zoom.py: w, h, pad and show are in units of ours, file, border
    and sheet in its picture's own px; how many of these it may have, and whether it has an @2x beside it, tools/atlas.py: the client has one atlas for all of the interface's
    pictures. A picture is brought down once, here; what is painted in the client's own units already (info "true": a frame, a bar, a key) is written as it is."""
    path, pad, sheet = os.path.join(folder, name + ".png"), im.info.get("pad", 0), im.info.get("sheet")
    two, size, row, z = path[:-4] + "@2x.png", 0, {}, atlas.zoomed(name)
    if im.info.get("true"):
        w, h = im.width // S, im.height // S
        row = {"w": zoom.units(w, z), "h": zoom.units(h, z), "border": border + pad if border else 0, "file": [w, h]}
        write(im, name, two)
        write(fin(im), name, path)
        size, pad = os.path.getsize(two), round(pad / z, 4)
    elif sheet:                                                     # (a strip a Sprite plays: show, the units a frame is drawn at)
        show = im.info.get("show") or sheet[:2]
        k = atlas.kit(name, show[0], show[1], True)
        px = tuple(max(1, int(round(v * k))) for v in show)
        out = framed(im, sheet, px)
        row = {"w": out.width, "h": out.height, "border": 0, "sheet": [px[0], px[1], sheet[2], sheet[3]], "show": [int(round(v)) for v in show]}
        write(out, name, path)
    else:
        w, h = im.width // S, im.height // S
        k = atlas.kit(name, w, h) if not border else None
        row = {"w": w, "h": h, "border": int(math.ceil((border + pad) * z)) if border else 0}
        if k is None:
            row["file"] = [max(1, zoom.out(w, z)), max(1, zoom.out(h, z))]
            large = im.resize((row["file"][0] * S, row["file"][1] * S), Image.LANCZOS)
            write(large, name, two)
            size = os.path.getsize(two)
            write(fin(large), name, path)
        else:
            out = im.resize((int(round(w * k)), int(round(h * k))), Image.LANCZOS)
            write(out, name, path)
            row["once"], row["file"] = True, [out.width, out.height]
    if "once" in row or sheet:
        if os.path.exists(two):
            os.remove(two)
    if pad:
        row["pad"] = pad
    manifest[name] = row
    return size + os.path.getsize(path)


def frames():
    """What is painted in the client's own units alone (thin5.frames, thin5.keys, bars), in a second: after the zoom or a rim was changed."""
    rows = json.load(open(MANIFEST))
    words = {"St_" + d["key"]: d["word"] for d in forms5.rows("statuses")}
    for name, (im, border) in {**thin5.frames(), **thin5.keys(), **thin5.smalls(), **bars(), **tiles()}.items():
        put(name, im, border, PACK, rows)
        if name in words:
            rows[name]["word"] = words[name]
    json.dump(rows, open(MANIFEST, "w"), indent=1, sort_keys=True)
    print(len(rows), "pieces, the frames, keys, bars and small tiles painted anew")


def refit():
    """The kit's pictures as they lie there, brought to what tools/zoom.py and tools/atlas.py want of them, without painting one again: what is larger than it is to be is brought
    down, once, from the larger of its files. (A second run finds nothing to do; what would have to grow is painted: kit3.py, kit6.py export.)"""
    rows = json.load(open(MANIFEST))
    own = {**thin5.frames(), **thin5.keys(), **thin5.smalls(), **bars(), **tiles()}
    done, small = 0, []
    for name in sorted(rows):
        m, path = rows[name], os.path.join(PACK, name + ".png")
        two, z = path[:-4] + "@2x.png", atlas.zoomed(name)
        if name == "Probe" or "sheet" in m or name in own or name.startswith("HeadMask_"):
            continue
        if not m.get("border") and atlas.kit(name, m["w"], m["h"]) is not None:
            continue                                                # (one file, whose px a unit says atlas.py)
        want = (max(1, zoom.out(m["w"], z)) * S, max(1, zoom.out(m["h"], z)) * S)
        im = Image.open(two if os.path.exists(two) else path).convert("RGBA")
        if im.size == want:
            continue
        if im.width < want[0]:
            small.append(name)
            continue
        pad = m.get("pad", 0)
        big = im.resize((m["w"] * S, m["h"] * S), Image.LANCZOS) if im.size != (m["w"] * S, m["h"] * S) else im
        if pad:
            big.info["pad"] = pad
        more = {k: v for k, v in m.items() if k in ("mat", "face", "word")}
        put(name, big, m["border"] - pad if m["border"] else 0, PACK, rows)
        rows[name].update(more)
        done += 1
    json.dump(rows, open(MANIFEST, "w"), indent=1, sort_keys=True)
    print("the kit has", len(rows), "pieces,", done, "brought down", "; to be painted, because they would have to grow: " + ", ".join(small) if small else "")


def export(folder, only=None):
    """The whole kit; or, with only, the pieces whose names begin so, the rest of the folder and of the manifest left as they are."""
    os.makedirs(folder, exist_ok=True)
    ps = pieces()                                               # (painted before the old ones go: a stop on the way leaves a whole kit)
    if only:
        ps = {n: p for n, p in ps.items() if n.startswith(only)}
    for old in os.listdir(folder):                              # a piece dropped from the kit leaves no file behind
        if (old.startswith(only) if only else old.endswith(".png") or old == "kit.json"):
            os.remove(os.path.join(folder, old))
    manifest, words = {}, {"St_" + d["key"]: d["word"] for d in forms5.rows("statuses")}
    if only:
        manifest = {n: v for n, v in json.load(open(manifest_of(folder))).items() if not n.startswith(only)}
    for name, (im, border) in ps.items():
        put(name, im, border, folder, manifest)
        if name[4:] in MAT and name.startswith("Art_"):
            manifest[name]["mat"] = MAT[name[4:]]
        if name in FACE:
            manifest[name]["face"] = list(FACE[name])
        if name in words:
            manifest[name]["word"] = words[name]              # the stage's word for it (StagePlayer.words)
    if only and not "HeadMask_".startswith(only):
        json.dump(manifest, open(manifest_of(folder), "w"), indent=1, sort_keys=True)
        print(len(ps), "pieces written of", len(manifest))
        return
    if not only:
        probe(True).save(os.path.join(folder, "Probe@2x.png"))
        probe(False).save(os.path.join(folder, "Probe.png"))
        manifest["Probe"] = {"w": 96, "h": 48, "border": 0, "file": [96, 48]}
    for name, im in head_masks().items():
        im.resize((128, 128), Image.BOX).save(os.path.join(folder, name + ".png"))       # hard edges stay where they are
        manifest[name] = {"w": 128, "h": 128, "border": 0, "once": True, "file": [128, 128]}
    json.dump(manifest, open(manifest_of(folder), "w"), indent=1, sort_keys=True)
    print(len(manifest), "pieces in", os.path.normpath(folder), "; manifest", os.path.normpath(manifest_of(folder)))


def sheet():
    ps = pieces()
    W = 1900
    im = Image.new("RGBA", (W, 1600), (58, 92, 60, 255))
    d = ImageDraw.Draw(im)
    x = y = 10
    rowh = 0
    for name, (p, border) in ps.items():
        q = fin(p)
        if q.width > 500:                                    # the big panels: half size on the sheet
            q = q.resize((q.width // 2, q.height // 2), Image.LANCZOS)
        if x + q.width + 10 > W:
            x, y, rowh = 10, y + rowh + 20, 0
        im.alpha_composite(q, (x, y))
        d.text((x, y + q.height + 1), name[:max(6, q.width // 6)], fill=(255, 255, 255, 255))
        x += max(q.width, 40) + 10
        rowh = max(rowh, q.height)
    im.crop((0, 0, W, y + rowh + 24)).convert("RGB").save(OUT + "kit_export.png")
    print("sheet", len(ps))


def pictures(keys):
    """These rows of pictures.json alone, at the three sizes a picture is shown at, the rest of the kit left as it is: what a new or a bettered picture takes, in seconds."""
    rows = json.load(open(MANIFEST))
    under = kit6.mats()
    known = {d["key"]: d for d in forms5.rows()}
    for key in keys:
        if key in SKILLS:                                   # a spell every hero of a class learns: painted in paint3 or paint4
            put("Skill_" + key, icon(SKILLS[key], 72, ST), 0, PACK, rows)
            put("Mini_" + key, paint3.painted(SKILLS[key], 40 * S), 0, PACK, rows)
            put("Art_" + key, kit6.figures(("Art_" + key,))["Art_" + key](), 0, PACK, rows)
            rows["Art_" + key]["mat"] = under[key]
            continue
        d = known[key]
        im = forms5.painted(d)
        put("Mini_" + key, im.resize((40 * S, 40 * S), Image.LANCZOS), 0, PACK, rows)
        if d["kind"] in ("form", "power"):
            put("Skill_" + key, cell_of(im), 0, PACK, rows)
        put("Art_" + key, kit6.figures(("Art_" + key,))["Art_" + key](), 0, PACK, rows)
        rows["Art_" + key]["mat"] = under[key]
    json.dump(rows, open(MANIFEST, "w"), indent=1, sort_keys=True)
    print(len(keys), "pictures written")


def titles(keys):
    """These titles of TITLES alone (Big_<Key>), the rest of the kit left as it is."""
    rows = json.load(open(MANIFEST))
    for k in keys or TITLES:
        put("Big_" + k, word(TITLES[k], 50, ST["num"]), 0, PACK, rows)
    json.dump(rows, open(MANIFEST, "w"), indent=1, sort_keys=True)
    print(len(keys or TITLES), "titles written")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else PACK
    if arg == "pictures":
        pictures(sys.argv[2:])
    elif arg == "titles":
        titles(sys.argv[2:])
    elif arg == "frames":
        frames()
    elif arg == "sheet":
        sheet()
    elif arg == "only":                                         # python3 kit3.py only Face FaceS El_ : those families alone
        export(PACK, tuple(sys.argv[2:]))
    else:
        export(arg)
