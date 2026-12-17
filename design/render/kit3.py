"""Look A (Hewn) as the game's own textures: every piece the fight's interface is built from, cut out of hud3.py's
drawings, at 1x and @2x, with a manifest (kit.json: each piece's size, 9-slice border, pad and face) for
tools/hud_ui.py, the Java and UiMarkupTest.

python3 kit3.py [folder]     default: assets/Common/UI/Custom/Hud/FragmentRPG/Kit (the plugin's own pack; its manifest
                             goes to src/main/resources/rpg/kit.json, a scratch folder's into the folder)
python3 kit3.py sheet        every piece on one sheet, to look the kit over (out/p3/kit_export.png)
python3 kit3.py proof [folder]   the turn order, two party plates and the skill bar put together from the written
                             textures alone, as the game's markup will lay them (out/p3/kit_proof.png); the pack's
                             own if no folder is named

Two kinds of panel. A piece named Panel... is a whole panel at the size the layout uses it, with its shadow and glow
round it ("pad" in kit.json: lay it that many pixels up and left of its place): what the mock shows is the texture.
The others are 9-slice sources for panels whose size changes (a plate that grows with a name, a tag): small squares
whose corners hold the whole stepped corner; the game stretches the middle, so their fields carry no lattice.
A face is a square picture, and the game's markup lays pictures as squares, so what cuts a face to its place lies
OVER it: a pennant is PennantBack (the light behind the face), the face, then Pennant (the cloth, with a hole where
the face shows, and the gold ring); a party plate is its panel, the face, then FaceEdge (the box's corners and edge).
kit.json's "face" gives the square the face fills in each. A creature's face is the game's own picture of it
(Icons/ModelsGenerated/<Role>.png, 128 px, shown by an AssetImage as the game's Memories page shows it): the kit ships
none, only a hero's class mark (Face_<Class>: the Mage's painted cap; Hat_<Class> and Hat_<Class>_Cut are its second
take, a block model's picture, kept for other uses) and plain marks to fall back on. Words in the title face are
baked, because the client draws only its own fonts. Skill icons are paintings (paint3.py, with brush3.py).
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import hud3
import paint3
import paint4                               # the class marks, the skills that showed the staff, the cards' tags (Dec 16)
import paint5                               # the creatures' and allies' moves that showed the staff (Dec 17, night K4)
from hud3 import S, HEWN, OUT, panel, bar, badge, token, icon, font, fin

ST = HEWN
HERE = os.path.dirname(os.path.abspath(__file__))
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
WORDS = ["Strike", "Fireball", "Frost Bolt", "Guard", "Inferno", "Potion", "Maul", "Roar", "Bite", "Shot",
         "Heavy Swing", "Chop", "Victory", "Defeat"]


PAD = 14                                    # the shadow's room round a whole panel (hud3.panel's own)
FACE = {}                                   # piece: the square a face fills in it (x, y, side), filled in by pieces()


def frame(w, h, **o):
    """A 9-slice source: a small panel with a plain field, its shadows round it (its border in kit.json counts
    them: the pad, then the corner)."""
    p, pad = panel(w, h, ST, weave=False, **o)
    p.info["pad"] = pad
    return p


def whole(w, h, **o):
    """A panel as the layout uses it, shadow and glow and all."""
    p, pad = panel(w, h, ST, **o)
    assert pad == PAD
    p.info["pad"] = pad
    return p


def padded(im, pad):
    im.info["pad"] = pad
    return im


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


def pieces():
    hud3.title_font(ST)
    gold, foe = ST["accent"], ST["enemy"]
    out = {}                                               # name: (image drawn at S, border or 0)
    out["Frame"] = (frame(80, 80, c=10, rim=5, ornate=True), 26)
    out["FrameGold"] = (frame(80, 80, c=10, rim=5, tone=gold, ornate=True), 26)
    out["FrameBig"] = (frame(96, 96, c=12, rim=6, ornate="big"), 30)
    out["PlateFoe"] = (frame(48, 46, c=8, rim=4, tone=foe, ornate=False, hue="foe"), 14)
    out["PlateAim"] = (frame(64, 60, c=8, rim=4, tone=gold, ornate=True, hue="foe"), 24)
    out["Ribbon"] = (frame(60, 54, c=14, rim=5, tone=gold, ornate=False), 18)
    out["PanelRound"] = (whole(118, 62, c=10, rim=5), 0)                  # the sizes and cuts screen3.py lays them in
    out["PanelSkills"] = (whole(860, 134, c=12, rim=6), 0)
    out["PanelCard"] = (whole(452, 262, c=12, rim=6), 0)
    out["PanelRibbon"] = (whole(420, 54, c=14, rim=5, tone=gold, glow=gold), 0)
    for name, now in (("PanelParty", False), ("PanelPartyNow", True)):
        p, _pad, edge = hud3.party_plate(ST, now, seed=7)
        out[name] = (padded(p, PAD), 0)
        out["FaceEdge" + ("Now" if now else "")] = (edge, 0)
        FACE[name] = (PAD + hud3.FACE_BOX[0], PAD + hud3.FACE_BOX[1], hud3.FACE_BOX[2])
    out["Tag"] = (frame(24, 20, c=4, rim=2, ornate=False), 7)
    out["TagGold"] = (frame(40, 26, c=6, rim=3, tone=gold, ornate=False), 10)
    out["TagAlly"] = (frame(24, 20, c=5, rim=2, tone=ST["ally"], ornate=False), 7)
    out["TagFire"] = (frame(24, 22, c=5, rim=2, tone=(255, 150, 70), ornate=False), 7)
    out["Rail"] = (frame(16, 10, c=3, rim=3, ornate=False), 4)
    out["SlotOn"] = (whole(84, 84, c=11, rim=5, tone=gold, glow=gold), 0)
    key = Image.new("RGBA", (40 * S, 11 * S), (0, 0, 0, 0))   # the keystone that sits on a big panel's top edge
    kd = ImageDraw.Draw(key)
    for (x0, y0, x1, y1) in ((0, 0, 40 * S - 1, 7 * S), (11 * S, 6 * S, 29 * S - 1, 11 * S - 1)):
        kd.rectangle([x0, y0, x1, y1], fill=ST["line"] + (255,), outline=ST["rim_edge"] + (255,), width=S)
        kd.line([(x0 + S, y0 + S), (x1 - S, y0 + S)], fill=ST["line_hi"] + (255,), width=S)
        kd.line([(x0 + S, y1 - S), (x1 - S, y1 - S)], fill=ST["line_lo"] + (255,), width=S)
    out["Keystone"] = (key, 0)
    for name, pic in SKILLS.items():
        out["Skill_" + name] = (icon(pic, 72, ST, dim=(pic == "lock")), 0)
    for name, pic in CLASSES.items():
        out["Class_" + name] = (icon(pic, 72, ST), 0)
    for name, pic in CARDS.items():
        out["Card_" + name] = (icon(pic, 72, ST), 0)
    for name, pic in FACES.items():                                            # 128 px, as the game's own creature pictures are
        out["Face_" + name] = (paint3.painted(pic, 128 * S), 0)
    import bust3
    for name, pic in HATS.items():
        out["Hat_" + name] = (paint3.painted(pic, 128 * S), 0)
        out["Hat_" + name + "_Cut"] = (bust3.emblem(128 * S), 0)
    for hue in hud3.BACKS:                                                     # a cell in three layers, for one of the game's own
        out["CellBack_" + hue] = (hud3.cell_back(hue, 72, ST), 0)              # pictures: this ground, the picture, then CellLip
    out["CellLip"] = (hud3.cell_lip(72, ST), 0)
    n_, _pts, cm = hud3.cell_shape(72, ST)                                     # a dark veil in a cell's own shape: laid over a
    veil = Image.new("RGBA", (n_, n_), (6, 6, 12, 0))                          # move that cannot be used now
    veil.putalpha(cm.point(lambda v: v * 150 // 255))
    out["CellVeil"] = (veil, 0)
    for n in range(1, 10):
        out["Key_%d" % n] = (badge(str(n), 26, ST), 0)
        out["KeyOff_%d" % n] = (badge(str(n), 26, ST, tone=(120, 122, 130)), 0)
    out["Badge"] = (badge("", 26, ST), 0)
    out["BadgeFoe"] = (badge("", 28, ST, tone=foe), 0)
    for name, h, colours in (("Hp", 15, ST["hp"]), ("Mp", 8, ST["mp"]), ("Sig", 6, ST["sig"]), ("FoeHp", 9, ST["hp"]), ("AimHp", 12, ST["hp"])):
        # a border never takes the whole height: the client's 9-slice keeps a middle band (the Signature's bar is 6 px
        # high, its fill 4), and these bars' ends are a pixel's worth of art, so a smaller border cuts nothing
        out["Track" + name] = (bar(24, h, ST, 0.0, colours), min(3, (h - 1) // 2))
        out["Fill" + name] = (bar(24, h, ST, 1.0, colours).crop((S, S, 23 * S, (h - 1) * S)), min(2, (h - 3) // 2))
    out["FillLost"] = (bar(24, 15, ST, 0.0, ST["hp"], ghost=1.0).crop((S, S, 23 * S, 14 * S)), 2)
    for name, side, now, w, h in (("Ally", 0, False, 70, 90), ("Foe", 1, False, 70, 90), ("NowAlly", 0, True, 92, 118), ("NowFoe", 1, True, 92, 118)):
        out["Pennant_" + name] = (token("x", w, h, ST, side, now=now, kind="none", part="cloth"), 0)
        out["PennantBack_" + name] = (token("x", w, h, ST, side, now=now, kind="none", part="well"), 0)
        n = int(round(2.16 * w * 0.37))                                        # the face's square round the medallion (hud3.token)
        FACE["Pennant_" + name] = (int(round(w / 2 - n / 2)), int(round(h * 0.41 - n / 2)), n)
    for name, w, h, now in (("S", 70, 90, False), ("L", 92, 118, True)):       # what each throws on what is behind it: laid first
        out["PennantShadow_" + name] = (padded(hud3.shadow_of(token("x", w, h, ST, 0, now=now, kind="none"), **hud3.PENNANT_SHADOW),
                                               hud3.PENNANT_SHADOW["room"]), 0)
    for name, cut in (("CellShadow", hud3.CELL_SHADOW), ("CellShadowUp", hud3.CELL_SHADOW_UP)):
        out[name] = (padded(hud3.shadow_of(icon("strike", 72, ST), **cut), cut["room"]), 0)
    veil = token("x", 70, 90, ST, 0, kind="none")
    dark = Image.new("RGBA", veil.size, (10, 10, 16, 0))
    dark.putalpha(veil.split()[3].point(lambda v: v * 96 // 255))
    out["Pennant_Done"] = (dark, 0)
    for k in ("wolf", "bear", "skull", "trork"):          # a plain mark for a kind, if the game's own portrait cannot be shown
        out["Mark_" + k.capitalize()] = (hud3.glyph(k, 44, top=(240, 244, 255), bot=(196, 206, 240)), 0)
    for w in WORDS:
        out["Word_" + w.replace(" ", "")] = (word(w, 32, ST["num"]), 0)
        out["Caps_" + w.replace(" ", "")] = (word(w, 30, ST["num"], caps=True), 0)
    for n in range(10):
        out["Digit_%d" % n] = (word(str(n), 34, ST["num"]), 0)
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


def export(folder):
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder):                              # a piece dropped from the kit leaves no file behind
        if old.endswith(".png") or old == "kit.json":
            os.remove(os.path.join(folder, old))
    manifest = {}
    for name, (im, border) in pieces().items():
        im.save(os.path.join(folder, name + "@2x.png"))
        small = fin(im)
        small.save(os.path.join(folder, name + ".png"))
        pad = im.info.get("pad", 0)
        manifest[name] = {"w": small.width, "h": small.height, "border": border + pad if border else 0}
        if pad:
            manifest[name]["pad"] = pad
        if name in FACE:
            manifest[name]["face"] = list(FACE[name])
    probe(True).save(os.path.join(folder, "Probe@2x.png"))
    probe(False).save(os.path.join(folder, "Probe.png"))
    manifest["Probe"] = {"w": 96, "h": 48, "border": 0}
    for name, im in head_masks().items():
        im.save(os.path.join(folder, name + "@2x.png"))
        im.resize((128, 128), Image.BOX).save(os.path.join(folder, name + ".png"))       # hard edges stay where they are
        manifest[name] = {"w": 128, "h": 128, "border": 0}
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


def proof(folder):
    """The pieces put together from the written files alone, in the order and at the places the markup will use:
    nothing here is drawn but live text (in Inter, standing in for the game's font) and the faces."""
    kit = json.load(open(manifest_of(folder)))
    get = lambda n: Image.open(os.path.join(folder, n + ".png")).convert("RGBA")
    im = Image.new("RGBA", (1000, 470), (74, 122, 62, 255))
    d = ImageDraw.Draw(im)

    def lay(name, x, y):
        pad = kit[name].get("pad", 0)
        im.alpha_composite(get(name), (x - pad, y - pad))

    def face(pic, name, x, y):
        fx, fy, n = kit[name]["face"]
        pad = kit[name].get("pad", 0)
        im.alpha_composite(pic.resize((n, n), Image.LANCZOS), (x - pad + fx, y - pad + fy))

    faces = [get("Face_Mage") if k == "you" else hud3.face(k) for k in ("wolf", "goblin", "you", "boar", "bear")]
    lay("PanelRound", 30, 22)
    lay("Digit_2", 30 + 59 - kit["Digit_2"]["w"] // 2, 22 + 24)
    x = 170
    for i, (pic, piece) in enumerate(zip(faces, ("Foe", "Foe", "NowAlly", "Foe", "Ally"))):
        lay("PennantShadow_" + ("L" if piece.startswith("Now") else "S"), x, 28)
        lay("PennantBack_" + piece, x, 28)
        face(pic, "Pennant_" + piece, x, 28)
        lay("Pennant_" + piece, x, 28)
        if i == 0:
            lay("Pennant_Done", x, 28)
        x += kit["Pennant_" + piece]["w"] + 12
    for i, (pic, piece) in enumerate(((faces[2], "PanelPartyNow"), (faces[4], "PanelParty"))):
        x, y = 46 - 16 * i, 190 + 70 * i
        lay(piece, x, y)
        face(pic, piece, x, y)
        lay("FaceEdge" + ("Now" if i == 0 else ""), x + hud3.FACE_BOX[0], y + hud3.FACE_BOX[1])
        im.alpha_composite(get("TrackHp").resize((214, kit["TrackHp"]["h"])), (x + 66, y + 28))
        im.alpha_composite(get("FillHp").resize((int(212 * (0.65 - 0.2 * i)), kit["FillHp"]["h"])), (x + 67, y + 29))
        d.text((x + 66, y + 5), ("Mage", "Bear")[i], font=ImageFont.truetype(hud3.INTER % "Bold", 17), fill=(244, 240, 228, 255))
        lay("Badge", x - 8, y - 8)
    lay("PanelSkills", 110, 330)
    x = 110 + (860 - (9 * 72 + 8 * 20 + 16)) // 2
    for i, name in enumerate(("Strike", "Fireball", "FrostBolt", "Lock", "Lock", "Lock", "Guard", "Inferno", "Potion")):
        x += 16 if i == 6 else 0
        y = 348 - (12 if i == 1 else 0)
        if i == 1:
            lay("SlotOn", x - 6, y - 6)
        lay("CellShadowUp" if i == 1 else "CellShadow", x, y)
        lay("Skill_" + name, x, y)
        lay(("KeyOff_%d" if name == "Lock" else "Key_%d") % (i + 1), x - 10, y - 10)
        x += 92
    lay("Word_Fireball", 470, 210)
    lay("Caps_Fireball", 470, 262)
    for i, ch in enumerate("21"):
        lay("Digit_" + ch, 700 + i * 24, 206)
    im.convert("RGB").save(OUT + "kit_proof.png")
    print("proof from", os.path.normpath(folder))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else PACK
    if arg == "sheet":
        sheet()
    elif arg == "proof":
        proof(sys.argv[2] if len(sys.argv) > 2 else PACK)
    else:
        export(arg)
