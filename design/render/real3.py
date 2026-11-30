"""The kit laid over Angel's own game: a proof to hold beside the game, for his eyes only.

Angel, Nov 29, on the stand-in mock: "it isn't hytale so its going to look a lot different". So this takes frames of a
fight recorded in his game (tools/study/fight_video.py pulls them out of the clip) and draws the interface, the rims
and a hit over them. The frames show Hytale's own art: they are read from a folder OUTSIDE the repository, and what
this writes goes back there. Nothing of it is committed, and nothing of it goes on the canvas (the stand-in mock,
stage3.py and screen3.py, is the one that may).

  python3 real3.py <folder> prep           plates and unit masks from the frames (out/masks.jpg to check them)
  python3 real3.py <folder> turn [look..]  your turn, in each look named (native and hewn if none is)
  python3 real3.py <folder> hit [look]     the Fireball landing
  (after the looks: "sun" fakes a low sun's long shadows; "game" shows the game's own picture in a cell where it has
  one, in place of our painting)

The folder holds idle.png (a "Your turn" frame), nowolf.png (the same shot after the wolf died: its difference from
idle is the wolf, and it gives back what the wolf's nameplate covered) and cast.png (the frame the Fireball lands in).
A lens half as wide shows the middle half of the picture, so the plates are that part of the frame brought up to 1920
by 1080: about what a 58 degree lens shows in place of the game's 96, with today's seats and today's camera spot.
Units are cut from the floor by their colours (GrabCut); the boxes and crops below are for the Nov 29 fight on Angel's
flat chequered space and need setting again for any other frame.
"""
import json
import math
import os
import sys
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import hud3
import screen3 as s3
from hud3 import S, LOOKS, DARK, font, fin

FW, FH = 1920, 1080
SRC = (sys.argv[1] if len(sys.argv) > 1 else "/tmp/real").rstrip("/") + "/"
DST = SRC + "out/"
if os.path.realpath(SRC).startswith(os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))):
    sys.exit("the frames show Hytale's own art: keep them, and what is drawn on them, outside the repository")

IDLE_CROP = (285, 286, 1245, 826)          # in the frame: what a lens half as wide shows of the "Your turn" shot
CAST_CROP = (420, 290, 1380, 830)
# the game's own nameplates and the cursor, in the frame: painted out before anything is laid over
IDLE_TEXT = [(462, 452, 568, 482), (978, 446, 1136, 465), (1050, 466, 1226, 488), (946, 486, 1062, 506)]
IDLE_SPOTS = [(953, 538, 984, 570)]
CAST_TEXT = [(982, 474, 1082, 494), (1040, 440, 1190, 458), (590, 440, 700, 462)]
CAST_SPOTS = [(1022, 394, 1086, 442), (985, 536, 1008, 566)]          # the game's own number, and the cursor

# the test fight (level 3), as the recording shows it at each moment; names and numbers are the game's own
UNITS = ["bear", "mage", "wolf", "trork", "archer"]
KINDS = {"mage": "mage", "bear": "bear", "wolf": "wolf", "trork": "trork", "archer": "skull"}
ORDER = [("wolf", 1), ("archer", 1), ("mage", 0), ("trork", 1), ("bear", 0)]
FOES = {"wolf": ("Wolf", 43, 43, "claw", "mage"), "trork": ("Trork Warrior", 62, 62, "axe", "bear"),
        "archer": ("Skeleton Archer", 48, 48, "arrow", "mage")}
NAMES = {"native": "D  Hytale's own style", "hewn": "A  iron and gold, seventh pass", "forged": "B  forged", "carved": "C  carved"}
# The game's own picture of each creature (Common/Icons/ModelsGenerated/<Role>.png, 128 px; written out of the zip into
# <folder>/portraits for this proof only) and the square of it that holds the head.
ROLES = {"wolf": ("Wolf_Black", (0, 34, 62, 96)), "bear": ("Bear_Grizzly", (6, 22, 70, 86)),
         "archer": ("Skeleton_Archer", (36, 16, 90, 70)), "trork": ("Trork_Warrior", (30, 6, 96, 72))}
PARTY_TURN = [("mage", "Mage", "Hero", 37, 54, 23, 64, 0.05), ("bear", "Bear", "Ally", 93, 102, 6, 24, None)]
PARTY_HIT = [("mage", "Mage", "Hero", 3, 54, 20, 64, 0.12), ("bear", "Bear", "Ally", 73, 102, 8, 24, None)]


def tight(bgr, crop):
    x0, y0, x1, y1 = crop
    im = Image.fromarray(cv2.cvtColor(bgr[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)).resize((FW, FH), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))


def paint_out(bgr, text_boxes, spots, donor=None, donor_boxes=(), plain_boxes=()):
    """The game's own nameplates (thin pale letters) and the cursor, taken out. Letters that lie across a unit are
    put back from donor, a frame of the same shot in which that nameplate is gone; the rest is filled in from what is
    around each stroke. plain_boxes: letters over grass, found by their strokes alone."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    lifted = cv2.morphologyEx(grey, cv2.MORPH_TOPHAT, np.ones((9, 9), np.uint8))     # thin strokes lighter than what is behind them
    strokes = ((lifted > 8) & (hsv[..., 1] < 90) & (hsv[..., 2] > 110)).astype(np.uint8) * 255

    def inside(boxes, grow):
        m = np.zeros(bgr.shape[:2], np.uint8)
        for x0, y0, x1, y1 in boxes:
            m[y0:y1, x0:x1] = cv2.dilate(strokes[y0:y1, x0:x1], np.ones((3, 3), np.uint8), iterations=grow)
        return m

    out = bgr.copy()
    if donor is not None and donor_boxes:
        m = inside(donor_boxes, 2)
        out[m > 0] = donor[m > 0]
    m = inside([b for b in text_boxes if b not in donor_boxes], 1)
    for x0, y0, x1, y1 in plain_boxes:
        m[y0:y1, x0:x1] = cv2.dilate((lifted[y0:y1, x0:x1] > 10).astype(np.uint8) * 255, np.ones((3, 3), np.uint8), iterations=2)
    for x0, y0, x1, y1 in spots:
        m[y0:y1, x0:x1] = 255
    return cv2.inpaint(out, m, 2, cv2.INPAINT_TELEA)


def grab(rgb, rect, never=None, sure=None, rounds=6):
    """A unit cut from the floor behind it by its colours (GrabCut), inside rect. never: what is certainly not it."""
    bgr = cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR)
    x0, y0, x1, y1 = rect
    mask = np.full(bgr.shape[:2], cv2.GC_BGD, np.uint8)
    mask[y0:y1, x0:x1] = cv2.GC_PR_FGD
    if never is not None:
        mask[never > 0] = cv2.GC_BGD
    if sure is not None:
        mask[sure > 0] = cv2.GC_FGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, mask, None, bg, fg, rounds, cv2.GC_INIT_WITH_MASK)
    out = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8) * 255
    out = cv2.morphologyEx(out, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, _c = cv2.connectedComponentsWithStats(out)
    if n > 1:                                           # keep the big pieces: a unit is one body, perhaps with a held thing
        keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > 0.04 * stats[1:, cv2.CC_STAT_AREA].max()]
        out = np.isin(lab, keep).astype(np.uint8) * 255
    return out


def not_floor(rgb, rect):
    """Inside rect, what is neither the grass nor the pale tiles: a first guess at a body, for GrabCut to start from."""
    hsv = cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    grass = (h > 32) & (h < 70) & (s > 90) & (v > 80)
    tile = (s < 60) & (v > 150)
    sky = (h > 95) & (h < 125) & (s > 60) & (v > 150)
    body = ~(grass | tile | sky)
    out = np.zeros(hsv.shape[:2], np.uint8)
    x0, y0, x1, y1 = rect
    out[y0:y1, x0:x1] = body[y0:y1, x0:x1] * 255
    return cv2.erode(out, np.ones((7, 7), np.uint8))


def trim_feet(rgb, mask, share=0.2):
    """In the lowest part of a body's mask, floor that came along (grass, tile, the body's own shadow on them) is taken
    off again: down there the hero is dark boots and a dark hem, so only what is dark stays."""
    hsv = cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    floor = (v > 92) | ((h > 32) & (h < 75) & (s > 70))
    ys = np.where(mask.any(axis=1))[0]
    y0 = int(ys.max() - share * (ys.max() - ys.min()))
    out = mask.copy()
    low = out[y0:]
    low[floor[y0:]] = 0
    out[y0:] = cv2.morphologyEx(low, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stats, _c = cv2.connectedComponentsWithStats(out)
    return (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8) * 255


def describe(masks):
    meta = {}
    for k, m in masks.items():
        ys, xs = np.where(m > 0)
        low = xs[ys > ys.max() - 0.12 * (ys.max() - ys.min())]
        meta[k] = dict(box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                       feet=[float((low.min() + low.max()) / 2), float(ys.max() - 6)])
    return meta


def save_set(tag, plate, masks):
    plate.save(DST + tag + ".png")
    for k, m in masks.items():
        Image.fromarray(m).save(DST + "%s_m_%s.png" % (tag, k))
    json.dump(describe(masks), open(DST + tag + ".json", "w"), indent=1)


def check_sheet(tag, plate, masks):
    im = np.asarray(plate).astype(np.float32) * 0.45
    cols = {"bear": (255, 190, 60), "mage": (255, 240, 120), "wolf": (255, 80, 80), "trork": (90, 200, 255), "archer": (200, 120, 255)}
    for k, m in masks.items():
        im[m > 0] = im[m > 0] * 0.3 + np.array(cols[k], np.float32) * 0.7
    return Image.fromarray(im.astype(np.uint8)).resize((960, 540), Image.LANCZOS)


def cmd_prep():
    os.makedirs(DST, exist_ok=True)
    gone = cv2.imread(SRC + "nowolf.png")
    idle = paint_out(cv2.imread(SRC + "idle.png"), IDLE_TEXT, IDLE_SPOTS, donor=gone, donor_boxes=IDLE_TEXT[3:])
    plate = tight(idle, IDLE_CROP)
    plate0 = tight(gone, IDLE_CROP)
    d = np.abs(np.asarray(plate).astype(np.int16) - np.asarray(plate0).astype(np.int16)).max(axis=2)
    wolf = np.zeros((FH, FW), np.uint8)
    wolf[440:640, 1290:1540] = (d[440:640, 1290:1540] > 44) * 255
    wolf = cv2.morphologyEx(cv2.morphologyEx(wolf, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
    n, lab, stats, _c = cv2.connectedComponentsWithStats(wolf)
    wolf = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8) * 255
    masks = {"wolf": wolf}
    masks["trork"] = grab(plate, (1380, 300, 1600, 580), never=wolf, sure=cv2.bitwise_and(not_floor(plate, (1400, 350, 1580, 560)), cv2.bitwise_not(cv2.dilate(wolf, np.ones((9, 9), np.uint8)))))
    masks["archer"] = grab(plate, (1600, 380, 1820, 650), sure=not_floor(plate, (1630, 420, 1790, 630)))
    masks["mage"] = trim_feet(plate, grab(plate, (800, 440, 980, 830), sure=not_floor(plate, (850, 620, 940, 800))))
    masks["bear"] = grab(plate, (110, 340, 860, 920), never=masks["mage"], sure=not_floor(plate, (200, 480, 780, 860)))
    save_set("turn", plate, masks)
    sheet = Image.new("RGB", (1920, 540))
    sheet.paste(check_sheet("turn", plate, masks), (0, 0))

    cast = paint_out(cv2.imread(SRC + "cast.png"), CAST_TEXT[1:], CAST_SPOTS, plain_boxes=CAST_TEXT[:1])
    plate = tight(cast, CAST_CROP)
    hsv = cv2.cvtColor(np.asarray(plate), cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    orange = ((h < 16) & (s > 120) & (v > 120)).astype(np.uint8) * 255          # the game tints a struck unit: that is the wolf
    box = np.zeros((FH, FW), np.uint8)
    box[380:620, 1080:1340] = 255
    wolf = cv2.morphologyEx(cv2.bitwise_and(orange, box), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    n, lab, stats, _c = cv2.connectedComponentsWithStats(wolf)
    wolf = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8) * 255
    masks = {"wolf": wolf}
    masks["trork"] = grab(plate, (1185, 290, 1370, 535), never=wolf, sure=cv2.bitwise_and(not_floor(plate, (1215, 340, 1340, 500)), cv2.bitwise_not(cv2.dilate(wolf, np.ones((9, 9), np.uint8)))))
    masks["archer"] = grab(plate, (1395, 360, 1590, 605), sure=not_floor(plate, (1425, 400, 1540, 580)))
    masks["mage"] = trim_feet(plate, grab(plate, (650, 420, 850, 760), sure=not_floor(plate, (690, 560, 780, 720))))
    masks["bear"] = grab(plate, (70, 320, 700, 830), never=masks["mage"], sure=not_floor(plate, (150, 460, 600, 780)))
    save_set("hit", plate, masks)
    sheet.paste(check_sheet("hit", plate, masks), (960, 0))
    sheet.save(DST + "masks.jpg", quality=88)
    print({k: v["box"] for k, v in describe(json_masks("turn")).items()})


def json_masks(tag):
    return {k: np.asarray(Image.open(DST + "%s_m_%s.png" % (tag, k)).convert("L")) for k in UNITS if os.path.exists(DST + "%s_m_%s.png" % (tag, k))}


def load(tag):
    plate = Image.open(DST + tag + ".png").convert("RGBA")
    meta = json.load(open(DST + tag + ".json"))
    masks = {k: Image.open(DST + "%s_m_%s.png" % (tag, k)).convert("L") for k in meta}
    return plate, meta, masks


# A cell's picture, where the game has one of its own (names read from its files; the pictures stay in the folder):
# glyph -> (file under <folder>/icons, the hue of the ground (hud3.BACKS) a picture cut out on nothing is laid on;
# None for a whole picture). Rune_* are the game's ability icons (Icons/Abilities), the rest its item pictures
# (Icons/ItemsGenerated).
GAME = {"fireball": ("Rune_Fireball", None),
        "potion": ("Potion_Health", "Blood"),
        "strike": ("Weapon_Staff_Crystal_Blue", "Steel"),
        "guard": ("Weapon_Shield_Iron", "Teal"),
        "frost": ("Ingredient_Ice_Essence", "Ice"),
        "inferno": ("Ingredient_Fire_Essence", "Fire"),
        "axe": ("Weapon_Battleaxe_Iron", "Earth"),
        "arrow": ("Rune_ChargedShot", None)}
BUST = {"mage": ("/home/claude/render/out/p3/emblem_mage.png", (0, 0, 512, 512))}     # the hero's mark: the Mage's hat on its ground (paint3.mage)
GAME_ON = [False]                           # "game" on the command line: cells show the game's own pictures where it has one


def game_icon(path, back, seed):
    """One of the game's own pictures as a cell's picture: whole, or cut out and laid on a backdrop of ours."""
    import paint3
    pic = Image.open(path).convert("RGBA")
    if back is None:
        return pic
    n = paint3.N
    back = hud3.BACKS[back]
    im = paint3.backdrop(back[0], back[1], seed=seed)
    k = int(n * 0.80)
    layer = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    layer.alpha_composite(pic.resize((k, k), Image.BICUBIC), ((n - k) // 2, (n - k) // 2))
    im = paint3.cast(im, layer)
    im = paint3.glow(im, layer, tuple(min(255, int(v * 1.9)) for v in back[1]), 34, 0.55)
    im.alpha_composite(layer)
    return im


def setup(st, party, charge):
    """The stand-in mock's pieces, told about the real fight: who is in it, and a mark for each kind of creature."""
    hud3.title_font(st)
    hud3.KINDS.clear()
    hud3.KINDS.update(KINDS)
    hud3.PORTRAITS.clear()
    for key, (role, box) in ROLES.items():
        path = SRC + "portraits/" + role + ".png"
        if os.path.exists(path):
            hud3.PORTRAITS[key] = Image.open(path).convert("RGBA").crop(box)
    for key, (path, box) in BUST.items():
        if os.path.exists(path):
            hud3.PORTRAITS[key] = Image.open(path).convert("RGBA").crop(box)
    hud3.GAME_ICONS.clear()
    for i, (glyph, (name, back)) in enumerate(GAME.items() if GAME_ON[0] else ()):
        path = SRC + "icons/" + name + ".png"
        if os.path.exists(path):
            hud3.GAME_ICONS[glyph] = game_icon(path, back, seed=i + 2)
    s3.PARTY, s3.FOES, s3.ORDER = party, FOES, ORDER
    s3.SKILLS = [k if k[0] != "inferno" else ("inferno", "sig", "Inferno", "%d%%" % charge) for k in s3.SKILLS]


SUN = [False]                               # "sun" on the command line: the proof shows a low sun's shadows


def low_sun(plate, meta, masks, lean=0.62, length=0.36, dark=0.46):
    """What the game's own sun would do at a low hour, faked for a proof. The fights so far were played at noon, with
    every shadow under its unit and the floor evenly lit. Here each unit's shape is laid on the floor from its feet,
    toward the camera and to the right, and the light is a little warmer. The game draws real shadows itself (and
    its sun can be set for one player: tech notes, "Light, shadow and time"); this only shows the look."""
    rgb = np.asarray(plate.convert("RGB"), np.float32)
    bodies = np.zeros((FH, FW), np.float32)
    shade = np.zeros((FH, FW), np.float32)
    for k, m in masks.items():
        a = np.asarray(m, np.uint8)
        bodies = np.maximum(bodies, a / 255.0)
        fy = meta[k]["box"][3] - 5.0                         # its feet: the lowest of it
        M = np.float32([[1, -lean, lean * fy], [0, -length, (1 + length) * fy]])
        shade = np.maximum(shade, cv2.warpAffine(a, M, (FW, FH), flags=cv2.INTER_LINEAR) / 255.0)
    shade = cv2.GaussianBlur(shade, (0, 0), 2.0) * (1 - cv2.GaussianBlur(bodies, (0, 0), 1.0))
    lit = rgb * np.array([1.05, 1.0, 0.91])
    out = lit * (1 - shade[..., None] * dark) + np.array([8.0, 14.0, 44.0]) * (shade[..., None] * dark * 0.4)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def edges_shade(canvas):
    """The sky and the near floor a little darker, so the pieces along the top and the bottom read."""
    g = np.zeros((FH, FW), np.float32)
    g[:210] = np.linspace(0.42, 0, 210)[:, None]
    g[760:] = np.linspace(0, 0.5, FH - 760)[:, None]
    shade = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    shade.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
    canvas.alpha_composite(shade)


def note(canvas, label, words):
    """Which look this is (top left), and what the picture is made of (top right)."""
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(hud3.INTER % "Bold", 17)
    w = d.textlength(label, font=f)
    d.rectangle([8, 6, w + 28, 34], fill=(0, 0, 0, 170))
    d.text((18, 10), label, font=f, fill=(255, 236, 190, 255))
    f = ImageFont.truetype(hud3.INTER % "SemiBold", 14)
    w = d.textlength(words, font=f)
    d.rectangle([FW - w - 28, 6, FW - 8, 32], fill=(0, 0, 0, 150))
    d.text((FW - w - 18, 11), words, font=f, fill=(255, 255, 255, 235))


def cmd_turn(key):
    st = LOOKS[key]
    setup(st, PARTY_TURN, 5)
    canvas, meta, masks = load("turn")
    if SUN[0]:
        canvas = low_sun(canvas, meta, masks)
    bodies = s3.all_bodies(masks)
    gold = st["accent"] if key in DARK else (255, 214, 110)
    s3.ground_ring(canvas, meta["mage"]["feet"], 84, gold, bodies)
    s3.ground_ring(canvas, meta["wolf"]["feet"], 112, (236, 70, 64), bodies)
    s3.outline(canvas, masks["mage"], (255, 220, 120), width=3, soft=6)
    s3.outline(canvas, masks["wolf"], (255, 84, 72), width=3, soft=6)
    edges_shade(canvas)
    wolf = meta["wolf"]
    s3.foe_plate(canvas, st, meta, "trork")
    s3.foe_plate(canvas, st, meta, "archer", spot=(meta["archer"]["box"][0] + 100, meta["archer"]["box"][1] - 66))
    s3.foe_plate(canvas, st, meta, "wolf", aimed=True, spot=((wolf["box"][0] + wolf["box"][2]) / 2, wolf["box"][3] + 40))
    s3.aim_marks(canvas, st, wolf["box"], (255, 84, 72))
    s3.rail(canvas, st, now="mage", round_no=1, centre=True)
    s3.party(canvas, st, now="mage")
    s3.skillbar(canvas, st)
    s3.card(canvas, st)
    s3.cursor(canvas, wolf["box"][0] + 96, wolf["box"][1] + 70)
    note(canvas, NAMES[key], "Your game, zoomed 2x; interface drawn over it." + (" Long shadows faked: a lower sun." if SUN[0] else ""))
    canvas.convert("RGB").save(DST + "real_turn_%s%s.jpg" % (key, "_sun" if SUN[0] else ""), quality=92, subsampling=0)
    print("turn", key)


def cmd_hit(key):
    st = LOOKS[key]
    setup(st, PARTY_HIT, 12)
    plate, meta, masks = load("hit")
    if SUN[0]:
        plate = low_sun(plate, meta, masks)
    wolf, mage = meta["wolf"], meta["mage"]
    hand = (mage["box"][2] - 8, mage["box"][1] + 136)                 # the outstretched hand in the cast pose
    land = (wolf["box"][0] + 70, (wolf["box"][1] + wolf["box"][3]) / 2)
    spots = {"wolf": ((wolf["box"][0] + wolf["box"][2]) / 2 + 10, wolf["box"][3] + 30),
             "archer": (meta["archer"]["box"][0] + 110, meta["archer"]["box"][1] - 66)}
    canvas = s3.hit_on(plate, meta, masks, st, caster="mage", target="wolf", origin=hand, land=land, number="21",
                       number_at=(wolf["box"][0] - 250, wolf["box"][1] - 235), hp=1, ghost=22 / 43.0, status=None,
                       back=("trork", "archer"), spots=spots, now="mage", round_no=2,
                       size=0.72, caster_lift=0.3, origin_glow=30, undo_tint=1.0, shade=0.62)
    note(canvas, NAMES[key], "Your game, zoomed 2x; effect and interface drawn over it." + (" Long shadows faked: a lower sun." if SUN[0] else ""))
    canvas.convert("RGB").save(DST + "real_hit_%s%s.jpg" % (key, "_sun" if SUN[0] else ""), quality=92, subsampling=0)
    print("hit", key)


if __name__ == "__main__":
    what = sys.argv[2] if len(sys.argv) > 2 else "prep"
    looks = [a for a in sys.argv[3:] if a not in ("sun", "game")] or ["native", "hewn"]
    SUN[0] = "sun" in sys.argv[3:]
    GAME_ON[0] = "game" in sys.argv[3:]
    if what == "prep":
        cmd_prep()
    if what == "turn":
        for key in looks:
            cmd_turn(key)
    if what == "hit":
        for key in looks[:1]:
            cmd_hit(key)
