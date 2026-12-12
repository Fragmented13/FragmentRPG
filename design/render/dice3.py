"""The d20 rules on the fight's screen: a first board for Angel (Dec 11), before anything of it is built.

Three boards, tall and narrow so that they read on a phone. The first two are drawn over frames of his own game with
look A's kit (real3.py's way, so the frames and what is drawn on them stay in a folder OUTSIDE the repository and
never go on the canvas); the third is a sketch in block figures of our own.

  python3 dice3.py <folder> [roll] [flip] [ranks] [seats]     (no word: the three boards; the folder is real3.py's)

  roll   the die on the screen: it lands in the move's ribbon with what it needed, the result is a word over the
         target; the four results; what makes it two dice; the odds on the card before the order is given
  flip   how a flip is offered, the class power on the bar, the counters on a hero's plate, what fires by itself
  ranks  two ranks on the stage: today's line with a gap, and why two real columns under a higher eye do not pay
  seats  prints the ranks sketch's numbers only

Every rule number on a board is the model's (rules/rules_d20.py), worked out here from it: nothing is typed from
memory. The ranks sketch seats its units with a port of Stage's own maths (dev.fragment.rpg.stage.Stage: side, fit,
its View), which must print StageTable's "solo" block for today's numbers before anything else it says is believed:
`seats` prints it. The seats of the two ranked layouts are a sketch; the real ones are Stage's to work out.
The class powers have no painted picture yet: the Mage's cell wears her cap, and the board says so.
"""
import json
import math
import os
import sys

BOARDS = ("roll", "flip", "ranks", "seats")
FOLDER = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] not in BOARDS else "/tmp/real"
WORDS = [a for a in sys.argv[1:] if a in BOARDS] or ["roll", "flip", "ranks"]
sys.argv = [sys.argv[0], FOLDER]                # real3 reads its folder there
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import blocky as B
import hud3
import screen3 as s3
import real3
from blocky import Node, Shape
from hud3 import S, LOOKS, font, fin, panel, put, text, icon, badge

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "rules"))
import rules_d20 as M

ST = LOOKS["hewn"]
DST = real3.DST
FW, FH = 1920, 1080
BW = 1440                                       # a board's width; a phone shows it about 390 points wide
INK, DIM, GOLD, PALE = ST["ink"], ST["dim"], ST["accent"], ST["line_hi"]
GROUND = (15, 15, 22)
DEG = ("MISS", "GRAZE", "HIT", "CRIT")
RAMPS = {                                       # a die's facets: lit, flat, shaded; its edge; its numeral
    "hit": ((252, 246, 228), (226, 212, 182), (168, 148, 118), (58, 42, 28), (34, 22, 14)),
    "crit": ((255, 240, 170), (240, 186, 74), (170, 108, 26), (70, 40, 8), (52, 26, 4)),
    "graze": ((214, 222, 232), (168, 180, 196), (110, 122, 142), (40, 46, 60), (26, 30, 42)),
    "miss": ((104, 106, 122), (66, 68, 84), (38, 39, 52), (14, 15, 22), (150, 152, 164)),
}
WORD_COLOUR = {"CRIT": (255, 214, 96), "HIT": (255, 244, 220), "GRAZE": (176, 196, 220), "MISS": (150, 152, 164)}
TONE = {"CRIT": "crit", "HIT": "hit", "GRAZE": "graze", "MISS": "miss"}


def inter(weight, px):
    return ImageFont.truetype(hud3.INTER % weight, int(px))


# ------------------------------------------------------------------------------------------------ the model's numbers
def example():
    """The fight on the frames, as the d20 rules have it: a level 3 Mage with a Bear against stage 6's Wolf, Trork
    Warrior and Skeleton Archer; and the four heroes at level 3 for their powers. Everything the boards say in
    numbers comes out of here."""
    stage = dict(stage=6, act=1, level=3, kind="normal", pos=6)
    party = M.make_party("solo", 3)
    foes = [M.foe(n, stage, 1) for n in ("Wolf", "Trork Warrior", "Skeleton Archer")]
    for i, u in enumerate(party + foes):
        u.slot, u.team = i, (party if u.side == 0 else foes)
    mage, bear, wolf, trork = party[0], party[1], foes[0], foes[1]
    fb = M.SK["Fireball"]
    _spell, need, _r, mode, small, off = M.rolled(mage, wolf, fb)
    assert (mode, small, off) == (0, 0, 0), "the example's roll is one plain die"
    _s, c = M.odds(mage, wolf, fb)
    read = {die: M.outcome(mage, [wolf], fb, [die], 0, 0, [0])[0] for die in (3, 14, 18, 20)}
    heroes = {u.name: u for u in M.make_party("coop", 3)}
    tank = heroes["Tank"]
    blade = M.chances(14 - M.D["BONUS"], None, 0, 0, False)         # a blade against Armour 14, the draft's worked roll
    full = {}                                                       # the level at which each class holds five skills beside Strike
    for level in range(1, 16):
        for u in M.make_party("coop", level):
            if len(u.kit) - 1 >= 5:
                full.setdefault(u.name, level)
    assert len(full) == 4, "a class never fills the bar's five skill cells"
    return dict(mage=mage, bear=bear, wolf=wolf, trork=trork, need=need, odds=c, read=read, fireball=fb,
                echo=max(1, int(read[18][2] * M.D["ECHO"] + 0.5)), afterglow=int(M.D["AFTERGLOW"]),
                blade=blade, blade_need=14 - int(M.D["BONUS"]), graze=int(M.D["GRAZE"]), bonus=int(M.D["BONUS"]),
                uses=int(M.D["POWER_USES"]), draw=int(M.D["DRAW"] * mage.max_mana), grit=int(M.D["GRIT"] * tank.max_hp + 0.5),
                tank=tank, heroes=heroes, daybreak=int(M.D["DAYBREAK"]), cover=int(M.D["COVER"]),
                side_per=int(M.D["AGI_PER_SIDE"]), payback=int(M.D["PAYBACK"]), vigil_mana=int(M.D["VIGIL_MANA"]),
                stagger=int(M.D["STAGGER_OFF"]), full=full)


# ------------------------------------------------------------------------------------------------ pieces
def die(n, px, tone="hit", faded=False):
    """A d20 seen face on, px across at 1080p (drawn at S): bone for a hit, gilt for a crit, pale steel for a graze,
    dead iron for a miss. One light from the upper left, a dark edge. faded: the die of two that is not kept."""
    lit, flat, shaded, edge, ink = RAMPS[tone]
    N, pad = px * S, 8 * S
    im = Image.new("RGBA", (N + 2 * pad, N + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = pad + N / 2.0
    R = N / 2.0
    H = [(cx + R * math.cos(math.radians(-90 + 60 * k)), cy + R * math.sin(math.radians(-90 + 60 * k))) for k in range(6)]
    r = R * 0.57
    T = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    facets = [(T[0], T[1], T[2]), (T[0], T[1], H[1]), (T[1], T[2], H[3]), (T[2], T[0], H[5]),
              (T[0], H[0], H[1]), (T[0], H[0], H[5]), (T[1], H[2], H[1]), (T[1], H[2], H[3]), (T[2], H[4], H[3]), (T[2], H[4], H[5])]
    for i, f in enumerate(facets):
        mx, my = sum(p[0] for p in f) / 3.0 - cx, sum(p[1] for p in f) / 3.0 - cy
        k = (-0.62 * mx - 0.78 * my) / R            # how far the facet leans toward the light
        t = 0.5 if i == 0 else max(0.0, min(1.0, 0.5 + 1.25 * k))
        a, b = (flat, lit) if t >= 0.5 else (shaded, flat)
        u = (t - 0.5) * 2 if t >= 0.5 else t * 2
        d.polygon(f, fill=tuple(int(a[j] + (b[j] - a[j]) * u) for j in range(3)) + (255,))
    for f in facets:
        d.line(list(f) + [f[0]], fill=edge + (150,), width=max(1, S))
    d.line(H + [H[0]], fill=edge + (255,), width=3 * S, joint="curve")
    d.line(T + [T[0]], fill=edge + (210,), width=int(1.5 * S))
    s = str(n)
    f = font("display", px * (0.40 if len(s) == 1 else 0.34))
    if tone != "miss":
        d.text((cx + S, cy + S * 1.5 + px * 0.012 * S), s, font=f, fill=lit + (255,), anchor="mm")
    d.text((cx, cy + px * 0.012 * S), s, font=f, fill=ink + (255,), anchor="mm")
    if faded:
        im.putalpha(im.split()[3].point(lambda v: int(v * 0.42)))
    return im, 8


def glow(piece, colour, blur=9, strength=0.9):
    """Light around a piece, to lay under it."""
    r = int(blur * 3) * S
    a = Image.new("L", (piece.width + 2 * r, piece.height + 2 * r), 0)
    a.paste(piece.split()[3], (r, r))
    a = a.filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: int(min(255, v * 1.6) * strength))
    out = Image.new("RGBA", a.size, colour + (0,))
    out.putalpha(a)
    return out, int(blur * 3)


def put_die(canvas, n, px, x, y, tone="hit", faded=False, lit=False):
    """A die on a canvas, its top left at x, y, standing on its shadow."""
    p, pad = die(n, px, tone, faded)
    if lit:
        g, gp = glow(p, RAMPS["crit"][1] if tone == "crit" else (255, 236, 190))
        put(canvas, g, x - pad - gp, y - pad - gp)
    if not faded:
        put(canvas, hud3.shadow_of(p, alpha=0.6, room=10, dx=3, dy=5), x - pad - 10, y - pad - 10)
    put(canvas, p, x, y, pad)


def chip(words, colour=None, px=15, tone=None, weight="Bold", minw=0, h=None):
    """A small plate with a few words. Returns the piece, its pad, and its size."""
    f = font(weight, px)
    w = max(minw, int(math.ceil(f.getlength(words) / S)) + int(px * 1.5))
    h = h or int(px * 1.9)
    p, pad = panel(w, h, ST, c=5, rim=2, tone=tone)
    text(ImageDraw.Draw(p), (pad * S + w * S / 2, pad * S + h * S / 2 - S), words, f, colour or INK, anchor="mm", shade=None)
    return p, pad, w, h


def put_chip(canvas, words, x, y, anchor="l", **kw):
    """A chip with its left end (or its middle, anchor "m") at x. Returns its width."""
    c, cp, cw, ch = chip(words, **kw)
    put(canvas, c, x - (cw / 2 if anchor == "m" else 0), y, cp)
    return cw


def word(canvas, s, x, y, px, colour, anchor="mm", weight="display", spacing=3):
    """A result's word, lettered large with a dark edge so that it stands on any ground."""
    lay = Image.new("RGBA", (canvas.width * S, canvas.height * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = font(weight, px)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                text(d, (x * S + dx * S, y * S + dy * S + S), s, f, (30, 12, 6), anchor=anchor, shade=None, spacing=spacing * S)
    text(d, (x * S, y * S), s, f, colour, anchor=anchor, shade=None, spacing=spacing * S)
    canvas.alpha_composite(fin(lay))


def mouse(px, button, colour=GOLD):
    """A mouse with one button lit: "left" or "right". px tall (drawn at S)."""
    w, h = int(px * 0.66) * S, px * S
    im = Image.new("RGBA", (w + 4 * S, h + 4 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o, r = 2 * S, int(w * 0.46)
    d.rounded_rectangle([o, o, o + w, o + h], radius=r, fill=(24, 26, 38, 255), outline=PALE + (255,), width=max(2, int(1.6 * S)))
    half = Image.new("L", im.size, 0)
    hd = ImageDraw.Draw(half)
    hd.rounded_rectangle([o, o, o + w, o + h], radius=r, fill=255)
    cut = Image.new("L", im.size, 0)
    x0, x1 = (o, o + w // 2) if button == "left" else (o + w // 2, o + w)
    ImageDraw.Draw(cut).rectangle([x0, o, x1, o + int(h * 0.44)], fill=255)
    lit = Image.new("RGBA", im.size, colour + (255,))
    im.paste(lit, (0, 0), Image.composite(half, Image.new("L", im.size, 0), cut))
    d.rounded_rectangle([o, o, o + w, o + h], radius=r, outline=PALE + (255,), width=max(2, int(1.6 * S)))
    d.line([(o + w // 2, o), (o + w // 2, o + int(h * 0.44))], fill=PALE + (255,), width=max(2, int(1.4 * S)))
    d.line([(o, o + int(h * 0.44)), (o + w, o + int(h * 0.44))], fill=PALE + (255,), width=max(2, int(1.4 * S)))
    return im, 2


def roll_ribbon(canvas, name, dice, need, tone, y=170, kept=0, tag=None, w=520):
    """The move's ribbon with its roll in it: the die (or two, the kept one bright) at its left end, the move's name,
    and what the die had to show at its right end."""
    p, pad = panel(w, 58, ST, c=14, rim=5, tone=GOLD, glow=GOLD)
    x0 = (FW - w) / 2
    hud3.gilt(p, (pad * S + (w / 2 + 6) * S, pad * S + 27 * S), name, font("display", 30), anchor="mm", spacing=5 * S)
    put(canvas, p, x0, y, pad)
    dx = x0 - 40
    for i, n in enumerate(dice):
        if i != kept:
            put_die(canvas, n, 64, dx - 58, y - 2, "hit", faded=True)
    put_die(canvas, dice[kept], 96, dx, y - 20, tone, lit=True)
    c, cp, cw, ch = chip("needs %d" % need, PALE, px=17, minw=96, h=34)
    put(canvas, c, x0 + w - cw - 14, y + 12, cp)
    if tag:
        put_chip(canvas, tag, dx + 48, y + 82, anchor="m", colour=(176, 196, 220), px=13, h=24)


# ------------------------------------------------------------------------------------------------ a board
class Board:
    """A tall sheet, BW wide: a title, then pictures and a few large words, one under the other."""

    def __init__(self, title, lead):
        self.im = Image.new("RGB", (BW, 9000), GROUND)
        self.d = ImageDraw.Draw(self.im)
        self.y = 46
        self.d.text((48, self.y), title, font=ImageFont.truetype(hud3.CARDO, 70), fill=PALE)
        self.y += 100
        self.say(lead, colour=INK)

    def say(self, words, px=42, colour=None, gap=18, indent=48, weight="Medium"):
        f = inter(weight, px)
        line, lines = "", []
        for w in words.split(" "):
            if f.getlength((line + " " + w).strip()) > BW - indent - 48:
                lines.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        for l in lines:
            self.d.text((indent, self.y), l, font=f, fill=colour or DIM)
            self.y += int(px * 1.34)
        self.y += gap

    def head(self, words):
        self.y += 22
        self.d.line([(48, self.y), (BW - 48, self.y)], fill=ST["line_lo"], width=2)
        self.y += 26
        self.d.text((48, self.y), words, font=inter("ExtraBold", 50), fill=GOLD)
        self.y += 82

    def picture(self, im, frame=True, gap=24):
        im = im.convert("RGB")
        if im.width != BW:
            im = im.resize((BW, int(round(im.height * BW / float(im.width)))), Image.LANCZOS)
        self.im.paste(im, (0, self.y))
        if frame:
            self.d.rectangle([0, self.y, BW - 1, self.y + im.height - 1], outline=ST["line_lo"], width=3)
        self.y += im.height + gap

    def save(self, name):
        out = self.im.crop((0, 0, BW, self.y + 30))
        path = DST + name
        out.save(path, quality=90, subsampling=0)
        print(path, out.size)


def strip(h):
    """An empty band of a board's own ground, for pieces laid by hand."""
    return Image.new("RGBA", (BW, h), GROUND + (255,))


def label(canvas, s, x, y, px=34, colour=None, anchor="ma", weight="SemiBold"):
    ImageDraw.Draw(canvas).text((x, y), s, font=inter(weight, px), fill=(colour or INK) + (255,), anchor=anchor)


# ------------------------------------------------------------------------------------------------ board 1: the roll
def hit_frame():
    """The frame the Fireball lands in, and where things are in it."""
    real3.setup(ST, real3.PARTY_HIT, 12)
    plate, meta, masks = real3.load("hit")
    wolf, mage = meta["wolf"], meta["mage"]
    hand = (mage["box"][2] - 8, mage["box"][1] + 136)
    land = (wolf["box"][0] + 70, (wolf["box"][1] + wolf["box"][3]) / 2)
    spots = {"wolf": ((wolf["box"][0] + wolf["box"][2]) / 2 + 10, wolf["box"][3] + 30),
             "archer": (meta["archer"]["box"][0] + 110, meta["archer"]["box"][1] - 66)}
    return plate, meta, masks, hand, land, spots


def hit_screen(ex):
    """The Fireball landing, with its roll in the ribbon and the result as a word over the number."""
    plate, meta, masks, hand, land, spots = hit_frame()
    wolf = meta["wolf"]
    deg, dmg = ex["read"][14][1], ex["read"][14][2]
    old = s3.ribbon
    s3.ribbon = lambda canvas, st, words, y=170, w=420: roll_ribbon(canvas, "FIREBALL", [14], ex["need"], TONE[DEG[deg]], y=y + 8)
    try:
        at = (wolf["box"][0] - 250, wolf["box"][1] - 176)
        canvas = s3.hit_on(plate, meta, masks, ST, caster="mage", target="wolf", origin=hand, land=land, number=str(dmg),
                           number_at=at, hp=ex["wolf"].max_hp - dmg, ghost=1.0, status=None, back=("trork", "archer"),
                           spots=spots, now="mage", round_no=2, size=0.72, caster_lift=0.3, origin_glow=30, undo_tint=1.0, shade=0.62)
    finally:
        s3.ribbon = old
    word(canvas, DEG[deg], at[0] + 186, at[1] + 38, 40, WORD_COLOUR[DEG[deg]], spacing=6)       # the number's middle is at +191, +125
    return canvas


def results_row(ex):
    """The four results, on a blade against Armour 14 (the draft's worked roll)."""
    c, need, g = ex["blade"], ex["blade_need"], ex["graze"]
    row = strip(500)
    cells = [(20, "crit", "CRIT", "a 20", c[0]), ((need + 19) // 2, "hit", "HIT", "%d to 19" % need, c[1]),
             (need - 2, "graze", "GRAZE", "%d to %d: half" % (need - g, need - 1), c[2]), (2, "miss", "MISS", "1 to %d" % (need - g - 1), c[3])]
    for i, (n, tone, name, when, p) in enumerate(cells):
        cx = 180 + i * 360
        put_die(row, n, 190, cx - 95, 22, tone, lit=(tone == "crit"))
        word(row, name, cx, 270, 54, WORD_COLOUR[name], spacing=5)
        label(row, when, cx, 316, 36, DIM)
        label(row, "%d%%" % round(100 * p), cx, 372, 52, INK, weight="ExtraBold")
    return row


def two_dice_row(ex):
    """What makes it two dice, and the small dice: each shows as a tag under the die."""
    row = strip(390)
    cases = [("GUARD", "the lower die", (15, 12), 1, None), ("WILD SWINGS", "the higher die", (6, 17), 1, None),
             ("STAGGER", "the lower, %d off" % ex["stagger"], (18, 13), 1, "-%d" % ex["stagger"]), ("CHILL", "a d4 off", (11,), 0, "-2")]
    for i, (name, rule, dice, kept, small) in enumerate(cases):
        cx = 172 + i * 350
        if len(dice) == 2:
            put_die(row, dice[1 - kept], 112, cx - 142, 56, "hit", faded=True)
            put_die(row, dice[kept], 168, cx - 62, 20, "hit", lit=True)
        else:
            put_die(row, dice[0], 168, cx - 96, 20, "hit", lit=True)
        if small:
            put_chip(row, small, cx + (76 if len(dice) == 1 else 94), 138, colour=(150, 214, 255) if name == "CHILL" else (255, 170, 150), px=26, h=44, minw=70)
        label(row, name, cx, 240, 38, GOLD, weight="ExtraBold")
        label(row, rule, cx, 292, 34, DIM)
    return row


def odds_card(ex):
    """The skill's card as the order is chosen: what the die must show on this target, and the odds."""
    c, fb = ex["odds"], ex["fireball"]
    w, h = 1344, 430
    row = strip(h + 60)
    p, pad = panel(w, h, ST, c=12, rim=6)
    d = ImageDraw.Draw(p)
    o = pad * S
    p.alpha_composite(icon("fireball", 136, ST, "fire"), (o + 30 * S, o + 28 * S))
    hud3.gilt(p, (o + 200 * S, o + 22 * S), "Fireball", font("display", 68))
    text(d, (o + 204 * S, o + 112 * S), "SPELL  ·  FIRE  ·  %d MANA" % fb["cost"], font("SemiBold", 26), DIM, shade=None, spacing=S)
    fire = (255, 150, 70)
    hit, graze = ex["read"][14][2], ex["read"][3][2]
    rows = [("Damage", "%d on a hit, %d on a graze" % (hit, graze), fire),
            ("On the Wolf", "needs %d or more  (Ward %d)" % (ex["need"], ex["wolf"].wardn), PALE),
            ("Odds", "hit %d%%   graze %d%%   crit %d%%" % (round(100 * c[1]), round(100 * c[2]), round(100 * c[0])), INK),
            ("Burn", "on a hit, %d turns" % fb["turns"], fire)]
    y = o + 186 * S
    for name, value, colour in rows:
        text(d, (o + 36 * S, y), name, font("SemiBold", 36), DIM, shade=None)
        text(d, (o + 300 * S, y), value, font("Bold", 36), colour, shade=None)
        y += 58 * S
    x0 = (BW - w) // 2
    put(row, p, x0, 24, pad)
    put_die(row, ex["need"], 150, x0 + w - 214, 52, "hit", lit=True)
    label(row, "or more", x0 + w - 139, 214, 30, DIM)
    return row


def board_roll(ex):
    b = Board("1 · The roll on the screen", "The die lands in the move's ribbon: what it showed, and what it needed. What it did stands over the target as a word.")
    b.picture(hit_screen(ex).convert("RGB").crop((500, 96, 1460, 736)))
    r = ex["read"][14]
    b.say("Your Mage's Fireball on the Wolf. The Wolf's Ward is %d and everyone adds %d, so the die needs a %d. It shows 14: a hit for %d."
          % (ex["wolf"].wardn, ex["bonus"], ex["need"], r[2]))
    b.head("The four results")
    b.picture(results_row(ex), frame=False, gap=8)
    b.say("A blade against Armour 14, as the example. A spell never misses outright: where a blade would miss, it grazes.")
    b.head("Two dice, and the small dice")
    b.picture(two_dice_row(ex), frame=False, gap=8)
    b.say("Each reason shows as a tag under the dice. More for the lower die: a spell or an arrow loosed from the front rank, the Tank's Step In. "
          "For the higher: a Wolf beside its pack. One each way cancels. Buffet on the target adds a d4.")
    b.head("Before you give the order")
    b.picture(odds_card(ex), frame=False, gap=8)
    b.say("The card shows what the die must show on the enemy under your pointer, and your odds.")
    b.save("d20_board_1_the_roll.jpg")


# ------------------------------------------------------------------------------------------------ board 2: the flip
def flip_screen(ex):
    """The roll held on a low die, on the frame of her turn: the bar gives way to a tray that offers the other face."""
    low, high = ex["read"][3], ex["read"][18]
    assert 21 - 3 == 18 and high[2] > low[2]
    real3.setup(ST, real3.PARTY_TURN, 12)
    canvas, meta, masks = real3.load("turn")
    bodies = s3.all_bodies(masks)
    s3.ground_ring(canvas, meta["mage"]["feet"], 84, GOLD, bodies)
    s3.ground_ring(canvas, meta["wolf"]["feet"], 112, (236, 70, 64), bodies)
    s3.outline(canvas, masks["mage"], (255, 220, 120), width=3, soft=6)
    s3.outline(canvas, masks["wolf"], (255, 84, 72), width=3, soft=6)
    canvas.alpha_composite(Image.new("RGBA", canvas.size, (8, 8, 20, 70)))
    real3.edges_shade(canvas)
    wolf = meta["wolf"]
    s3.foe_plate(canvas, ST, meta, "trork", back=True)
    s3.foe_plate(canvas, ST, meta, "archer", back=True, spot=(meta["archer"]["box"][0] + 100, meta["archer"]["box"][1] - 66))
    s3.foe_plate(canvas, ST, meta, "wolf", aimed=True, spot=((wolf["box"][0] + wolf["box"][2]) / 2, wolf["box"][3] + 40))
    s3.aim_marks(canvas, ST, wolf["box"], (255, 84, 72))
    s3.rail(canvas, ST, now="mage", round_no=2, label="YOUR ROLL", centre=True)
    roll_ribbon(canvas, "FIREBALL", [3], ex["need"], TONE[DEG[low[1]]], y=178)
    s3.party(canvas, ST, now="mage", dim=True)
    # the tray, where the bar was
    w, h = 920, 236
    x0, y0 = (FW - w) // 2, 838
    p, pad = panel(w, h, ST, c=14, rim=6)
    put(canvas, p, x0, y0, pad)
    lit, lp = panel(w // 2 - 22, h - 28, ST, c=10, rim=4, tone=GOLD, glow=GOLD)
    put(canvas, lit, x0 + w // 2 + 8, y0 + 14, lp)
    put_chip(canvas, "FIREBALL   needs %d" % ex["need"], x0 + w / 2, y0 - 24, anchor="m", colour=PALE, px=19, h=38, tone=GOLD, weight="ExtraBold")
    # keep, at the left
    put_die(canvas, 3, 112, x0 + 34, y0 + 28, TONE[DEG[low[1]]])
    word(canvas, DEG[low[1]], x0 + 170, y0 + 50, 34, WORD_COLOUR[DEG[low[1]]], anchor="lm", spacing=4)
    word(canvas, str(low[2]), x0 + 170, y0 + 108, 62, (255, 190, 120), anchor="lm")
    m, mp = mouse(44, "left", colour=(190, 196, 214))
    put(canvas, m, x0 + 52, y0 + 168, mp)
    word(canvas, "KEEP", x0 + 100, y0 + 190, 30, INK, anchor="lm", weight="ExtraBold", spacing=2)
    word(canvas, "»", x0 + w // 2 - 10, y0 + 84, 60, GOLD, anchor="mm", weight="ExtraBold")
    # flip, at the right
    rx = x0 + w // 2 + 30
    put_die(canvas, 18, 112, rx, y0 + 28, TONE[DEG[high[1]]], lit=True)
    word(canvas, DEG[high[1]], rx + 136, y0 + 50, 34, WORD_COLOUR[DEG[high[1]]], anchor="lm", spacing=4)
    word(canvas, str(high[2]), rx + 136, y0 + 108, 62, (255, 190, 120), anchor="lm")
    put_chip(canvas, "AFTERGLOW +%d" % ex["echo"], rx + 226, y0 + 90, colour=(255, 214, 150), px=18, h=36, tone=(255, 150, 70))
    m, mp = mouse(44, "right")
    put(canvas, m, rx + 18, y0 + 168, mp)
    word(canvas, "FLIP", rx + 66, y0 + 190, 30, PALE, anchor="lm", weight="ExtraBold", spacing=2)
    put_chip(canvas, "%d flip left" % ex["mage"].flips, rx + 176, y0 + 172, colour=DIM, px=17, h=34)
    return canvas


def bar_row(ex):
    """The Mage's bar at level 3, large: the class power on the sixth key, and what is quick marked so."""
    cells = [("strike", "plain", "Strike", "FREE", False), ("fireball", "fire", "Fireball", "10", False), ("frost", "ice", "Frost Bolt", "12", False),
             ("lock", "lock", "Lv 5", None, True), ("lock", "lock", "Lv 7", None, True), ("mage", "sig", "Draw Deep", "x%d" % ex["mage"].cp_uses, False),
             ("guard", "guard", "Guard", None, False), ("inferno", "sig", "Inferno", "12%", False), ("potion", "item", "Potion", "x2", False)]
    px, gap = 124, 30
    w = 9 * px + 8 * gap + 60
    row = strip(330)
    base, pad = panel(w, 236, ST, c=12, rim=6)
    x = (BW - w) // 2
    put(row, base, x, 64, pad)
    x += 30
    for i, (g, el, name, cost, locked) in enumerate(cells):
        up = 20 if i == 5 else 0
        y = 92 - up
        if i == 5:
            fr, fp = panel(px + 16, px + 16, ST, c=12, rim=6, tone=GOLD, glow=GOLD)
            put(row, fr, x - 8, y - 8, fp)
        cell = icon(g, px, ST, el, dim=True if locked else "low" if g == "inferno" else False)
        put(row, hud3.shadow_of(cell, **(hud3.CELL_SHADOW_UP if up else hud3.CELL_SHADOW)), x - 12, y - 12)
        put(row, cell, x, y)
        put(row, badge(str(i + 1), 44, ST, tone=None if not locked else (120, 122, 130)), x - 16, y - 16)
        if cost:
            mana = cost.isdigit()
            colour = ST["mp"][0] if mana else ST["sig"][0] if "%" in cost else INK
            put_chip(row, cost, x + px / 2, y + px - 16, anchor="m", colour=colour, px=20, h=34, minw=58, weight="ExtraBold")
        label(row, name, x + px // 2, 92 + px + 30, 24, GOLD if i == 5 else DIM if locked else INK, weight="Bold" if i == 5 else "SemiBold")
        if i in (5, 8):
            put_chip(row, "QUICK", x + px / 2, y - 52 if i == 5 else y - 44, anchor="m", colour=(150, 230, 170), px=18, h=32, tone=(90, 190, 120), weight="ExtraBold")
        x += px + gap
    return row


def powers_grid(ex):
    """The four class powers on that key: whose, what it does, how it is used. No pictures yet."""
    h = ex["heroes"]
    cards = [("Grit", "TANK  ·  QUICK", "Mends a fifth of his health", "%d of %d at level 3. Then he acts." % (ex["grit"], h["Tank"].max_hp)),
             ("Onrush", "WARRIOR", "He acts twice this turn", "Armed before his first blow."),
             ("Draw Deep", "MAGE  ·  QUICK", "A quarter of her mana back", "%d of %d at level 3. Then she acts." % (ex["draw"], h["Mage"].max_mana)),
             ("Daybreak", "HEALER  ·  HER ACTION", "One roll against each undead", "A hit: it cowers %d turns, or until hurt." % ex["daybreak"])]
    w, ch = 680, 236
    row = strip(2 * ch + 76)
    for i, (name, kind, what, more) in enumerate(cards):
        p, pad = panel(w, ch, ST, c=12, rim=5)
        d = ImageDraw.Draw(p)
        o = pad * S
        hud3.gilt(p, (o + 30 * S, o + 14 * S), name, font("display", 54))
        text(d, (o + (w - 30) * S, o + 34 * S), kind, font("SemiBold", 21), (150, 230, 170) if "QUICK" in kind else DIM, anchor="ra", shade=None)
        text(d, (o + 32 * S, o + 104 * S), what, font("Bold", 35), INK, shade=None)
        text(d, (o + 32 * S, o + 160 * S), more, font("Medium", 30), DIM, shade=None)
        put(row, p, 30 + (i % 2) * (w + 20), 16 + (i // 2) * (ch + 22), pad)
    return row


def plate_piece(member):
    """A party member's plate as screen3.party draws it, kept at S times its size so that it can be shown large."""
    key, name, role, hp, hpmax, mp, mpmax, sig = member
    p, pad, edge = hud3.party_plate(ST, True, seed=sum(map(ord, key)) % 97)
    d = ImageDraw.Draw(p)
    o = pad * S
    bx_, by_, bn = hud3.FACE_BOX
    spot = (o + bx_ * S, o + by_ * S)
    pic = hud3.face(key)
    if pic is not None:
        pic = pic.resize((bn * S, bn * S), Image.LANCZOS)
        p.paste(pic, spot, pic.split()[3])
    p.alpha_composite(edge, spot)
    text(d, (o + 66 * S, o + 6 * S), name, font("Bold", 17), INK, shade=(0, 0, 0, 120))
    nx = o + 66 * S + d.textlength(name, font=font("Bold", 17)) + 8 * S
    text(d, (nx, o + 9 * S), role.upper(), font("SemiBold", 12), DIM, shade=None, spacing=S)
    p.alpha_composite(hud3.bar(214, 15, ST, hp / hpmax, ST["hp"]), (o + 66 * S, o + 28 * S))
    p.alpha_composite(hud3.bar(214, 8, ST, mp / mpmax, ST["mp"]), (o + 63 * S, o + 45 * S))
    text(d, (o + 286 * S, o + 25 * S), "%d" % hp, font("ExtraBold", 15), INK, shade=None)
    hx = o + 286 * S + d.textlength("%d" % hp, font=font("ExtraBold", 15))
    text(d, (hx, o + 28 * S), "/%d" % hpmax, font("SemiBold", 12), DIM, shade=None)
    text(d, (o + 286 * S, o + 41 * S), "%d/%d" % (mp, mpmax), font("SemiBold", 12), ST["mp"][0], shade=None)
    p.alpha_composite(hud3.bar(52, 6, ST, sig, ST["sig"], slant=2), (o + 332 * S, o + 47 * S))
    text(d, (o + 366 * S, o + 13 * S), "%d%%" % round(sig * 100), font("Bold", 12), ST["sig"][0], anchor="rm", shade=None)
    return p, pad


def plate_row(ex):
    """The hero's plate with what she has left of each counted thing as chips standing on it."""
    mage = ex["mage"]
    real3.setup(ST, real3.PARTY_TURN, 12)
    p, pad = plate_piece(("mage", "Mage", "Hero", mage.max_hp, mage.max_hp, mage.max_mana - ex["fireball"]["cost"], mage.max_mana, 0.12))
    out = strip(p.height + 70)
    x, y = 60, 64
    out.alpha_composite(p, (x - pad * S, y - pad * S))                  # at S times its size: twice what the game shows
    out.alpha_composite(badge(s3.LEVEL, 26, ST), (x - 8 * S, y - 8 * S))
    cx = x + 150
    cx += put_chip(out, "FLIPS  %d" % mage.flips, cx, y - 44, colour=PALE, px=27, h=50, weight="ExtraBold", tone=GOLD) + 18
    cx += put_chip(out, "DRAW DEEP  %d" % mage.cp_uses, cx, y - 44, colour=(214, 180, 255), px=27, h=50, weight="ExtraBold", tone=GOLD) + 18
    if mage.sides:
        put_chip(out, "SIDESTEPS  %d" % mage.sides, cx, y - 44, colour=(150, 230, 170), px=27, h=50, weight="ExtraBold", tone=GOLD)
    label(out, "twice the size it has in the game", x + 392 * S + 40, y + 44, 30, DIM, anchor="la", weight="Medium")
    return out


def by_itself(ex):
    """What fires by itself: a tag over the unit, no key."""
    rows = [("SIDESTEP", (150, 230, 170), "a blow worth a third of your health grazes instead"),
            ("STEP IN", PALE, "Tank: a round's first attack on an ally in his rank keeps the lower die"),
            ("PAYBACK", PALE, "Warrior: an attack on him that shows %d or less is struck back" % ex["payback"]),
            ("AFTERGLOW", (255, 214, 150), "Mage: a paid spell that shows %d or more lands again at half" % ex["afterglow"]),
            ("VIGIL", PALE, "Healer: mends an ally a blow leaves under a third, for %d mana" % ex["vigil_mana"])]
    row = strip(len(rows) * 84 + 10)
    for i, (name, colour, what) in enumerate(rows):
        y = 8 + i * 84
        put_chip(row, name, 48, y, colour=colour, px=28, h=56, minw=250, weight="ExtraBold", tone=GOLD if i == 3 else None)
        assert inter("Medium", 33).getlength(what) <= BW - 320 - 40, what          # a line that would run off the board
        label(row, what, 320, y + 9, 33, DIM, anchor="la", weight="Medium")
    return row


def board_flip(ex):
    low, high = ex["read"][3], ex["read"][18]
    b = Board("2 · The flip, and your keys", "A low die on a hero who has a flip left: the roll holds, and the bar gives way to both faces.")
    b.picture(flip_screen(ex).convert("RGB").crop((490, 420, 1560, 1080)))
    b.say("A 3 grazes for %d. Flipped it is an 18 (the faces add to 21): a hit for %d, and Afterglow lands %d more. "
          "The fight only stops when the other face is better. Left-click keeps, right-click flips." % (low[2], high[2], ex["echo"]))
    b.head("Your class power: the sixth key")
    b.picture(bar_row(ex), frame=False, gap=8)
    b.say("One key for every class, and %d uses until the next camp. The picture is the Mage's cap as a stand-in: the powers are not painted yet." % ex["uses"])
    b.picture(powers_grid(ex), frame=False, gap=8)
    levels = sorted(set(ex["full"].values()))
    late = [n for n, l in ex["full"].items() if l != levels[0]]
    b.say("From level %d%s a hero knows five skills, and the bar holds four beside the power: which four is chosen at a camp. "
          "That is the draft's rule (the power takes a skill's place). It is not built or played yet."
          % (levels[0], "".join(" (the %s: %d)" % (n, ex["full"][n]) for n in late)))
    b.head("What you have left")
    b.picture(plate_row(ex), frame=False, gap=8)
    b.say("Flips, sidesteps and the power's uses stand over the plate while there is one to count. A camp gives them back.")
    b.head("What fires by itself")
    b.picture(by_itself(ex), frame=False, gap=8)
    b.say("No key and no question: a tag flashes over the unit as it happens.")
    b.save("d20_board_2b_the_flip_and_keys.jpg")


# ------------------------------------------------------------------------------------------------ the stage, ported
STAGE = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "stage.json")))
CLIPS = json.load(open(os.path.join(REPO, "src", "main", "resources", "rpg", "clips.json")))
GAME_SCALE = {"Wolf": 0.85, "Bear": 1.075, "Trork Warrior": 1.1}       # the scale the game gives each (StageTable.scale)
ASPECT = 1.7                                    # Lineup.ASPECT: the picture a shot is fitted to
PX = 32.0                                       # a block, in a model's units


def unit_size(name):
    """A unit's box in blocks: nose, tail, half its width, its height (clips.json, at the game's scale)."""
    box = CLIPS["units"][name]["box"] if name in CLIPS["units"] else CLIPS["player"]["box"]
    return tuple(v * GAME_SCALE.get(name, 1.0) for v in box)


class Seat:
    """Stage.Seat, with the unit's name and rank."""

    def __init__(self, name, f, r, size, enemy, rank):
        self.name, self.f, self.r, self.size, self.enemy, self.rank = name, f, r, size, enemy, rank
        self.nose, self.tail, self.half, self.tall = size
        self.f0, self.f1 = (f - self.nose, f + self.tail) if enemy else (f - self.tail, f + self.nose)
        self.r0, self.r1 = r - self.half, r + self.half
        self.outer = abs(f) + self.tail

    def corners(self):
        return [(f, r, u) for f in (self.f0, self.f1) for r in (self.r0, self.r1) for u in (0, self.tall)]


def lens(**over):
    c, o = STAGE["camera"], STAGE["camera"]["overview"]
    out = dict(fov=c["fov"], atF=o["at"]["f"], atR=o["at"]["r"], atU=o["at"]["u"], fromF=o["from"]["f"], fromR=o["from"]["r"],
               fromU=o["from"]["u"], left=o["left"], right=o["right"], maxBack=o["back"])
    out.update(over)
    return out


def eye_at(L, back):
    return (L["fromF"] * back, L["atR"] + L["fromR"] * back, L["atU"] + L["fromU"] * back)


def bearings(s, e):
    b = [(f - e[0]) / (e[1] - r) for f in (s.f0, s.f1) for r in (s.r0, s.r1)]
    return min(b), max(b)


def side_line(units, enemies, L, rank_gap=0.0):
    """Stage.side, the echelon: units are (name, rank), front unit first. rank_gap: blocks kept free before the back
    rank's first unit (0: today's line)."""
    n = STAGE["seats"]
    eyes = [eye_at(L, 1), eye_at(L, L["maxBack"])]
    out, sign = [], (1 if enemies else -1)
    for i, (name, rank) in enumerate(units):
        size = unit_size(name)
        r = n["deep"] + n["step"] * i
        inner = n["front"]
        if rank_gap and rank == "back" and any(p.rank == "front" for p in out):
            inner = max(inner, max(p.outer for p in out if p.rank == "front") + rank_gap)
        for _ in range(2000):
            s = Seat(name, sign * (inner + size[0]), r, size, enemies, rank)
            clear = True
            for p in out:
                if s.f0 < p.f1 + n["gap"] and s.f1 > p.f0 - n["gap"] and s.r0 < p.r1 and s.r1 > p.r0:
                    clear = False
                for e in eyes:
                    a, b = bearings(s, e), bearings(p, e)
                    g = n["gap"] / (e[1] - min(s.r0, p.r0))
                    if a[0] < b[1] + g and a[1] > b[0] - g:
                        clear = False
                if not clear:
                    break
            if clear:
                break
            inner += 0.02
        out.append(s)
    return out


class View:
    """Stage.View: a camera over the lane. (f, r, u) is left-handed, so every point becomes (f, -r, u)."""

    def __init__(self, e, at, fov, w=1920, h=1080):
        self.w, self.h = w, h
        self.eye = self.rh(e)
        fw = self.rh(at) - self.eye
        self.fw = fw / np.linalg.norm(fw)
        rt = np.cross(self.fw, (0, 0, 1.0))
        self.rt = rt / np.linalg.norm(rt)
        self.up = np.cross(self.rt, self.fw)
        self.focal = 0.5 * h / math.tan(math.radians(fov) / 2)

    @staticmethod
    def rh(p):
        return np.array([p[0], -p[1], p[2]], float)

    def project(self, p):
        d = self.rh(p) - self.eye
        z = float(d @ self.fw)
        zz = 1e-9 if abs(z) < 1e-9 else z
        return (self.w / 2 + self.focal * float(d @ self.rt) / zz, self.h / 2 - self.focal * float(d @ self.up) / zz, z)

    def box(self, s):
        ps = [self.project(c) for c in s.corners()]
        return min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)

    def outline(self, s):
        """Stage.outline: a seat's box in the picture as the convex hull of its eight corners."""
        pts = sorted((p[0], p[1]) for p in (self.project(c) for c in s.corners()))

        def turn(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        hull = []
        for q in pts:
            while len(hull) >= 2 and turn(hull[-2], hull[-1], q) <= 0:
                hull.pop()
            hull.append(q)
        least = len(hull) + 1
        for q in reversed(pts[:-1]):
            while len(hull) >= least and turn(hull[-2], hull[-1], q) <= 0:
                hull.pop()
            hull.append(q)
        return hull[:-1]


def meet(a, b, gap):
    """Stage.meet: do two outlines come nearer than gap px? Not when a line along one of their sides has them gap apart."""
    for poly in (a, b):
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]
            nx, ny = q[1] - p[1], p[0] - q[0]
            ln = math.hypot(nx, ny)
            if ln < 1e-9:
                continue
            nx, ny = nx / ln, ny / ln
            da = [c[0] * nx + c[1] * ny for c in a]
            db = [c[0] * nx + c[1] * ny for c in b]
            if max(da) + gap <= min(db) or max(db) + gap <= min(da):
                return False
    return True


def look_at(seats, L):
    lo, hi = min(s.f0 for s in seats), max(s.f1 for s in seats)
    return [(lo + hi) / 2 + L["atF"], L["atR"], L["atU"]]


def centre(seats, e, at, L, w, h):
    want = (w * L["left"] + w * (1 - L["right"])) / 2
    span = (0, w)
    for _ in range(12):
        v = View(e, at, L["fov"], w, h)
        xs = []
        for s in seats:
            for c in s.corners():
                p = v.project(c)
                if p[2] <= 0.5:
                    return (-1, w + 1)
                xs.append(p[0])
        span = (min(xs), max(xs))
        off = (span[0] + span[1]) / 2 - want
        if abs(off) < 0.5:
            break
        at[0] += max(-1, min(1, off * math.hypot(e[1] - at[1], e[2] - at[2]) / v.focal))
    return span


def rows_of(seats, e, at, L):
    """The rows the units span in a picture 1080 high: topmost, lowest."""
    v = View(e, at, L["fov"], 1920, 1080)
    ys = [v.project(c)[1] for s in seats for c in s.corners()]
    return min(ys), max(ys)


def fit(seats, L, band=None):
    """Stage.fit: the eye backs off along its line until every unit is inside the picture's free width. band: the
    rows (at 1080) the units must also stand between, which only a high eye needs (Stage.fit with RankNumbers): at
    each step back the camera is slid across the lane, eye and aim together, until the units stand in the middle of
    those rows."""
    w, h = 1920, int(round(1920 / ASPECT))
    back = 1.0
    while True:
        e, at = list(eye_at(L, back)), look_at(seats, L)
        ok_rows = True
        if band:
            focal = 0.5 * 1080 / math.tan(math.radians(L["fov"]) / 2)
            for _ in range(8):
                centre(seats, e, at, L, w, h)
                lo, hi = rows_of(seats, e, at, L)
                off = (lo + hi) / 2 - (band[0] + band[1]) / 2
                if abs(off) < 2:
                    break
                far = math.hypot(e[1] - at[1], e[2] - at[2])
                down = (e[2] - at[2]) / far
                slide = max(-1, min(1, 0.8 * off * far / focal / max(0.1, down)))
                e[1] += slide
                at[1] += slide
        span = centre(seats, e, at, L, w, h)
        if band:
            lo, hi = rows_of(seats, e, at, L)
            ok_rows = lo >= band[0] and hi <= band[1]
        ok = span[0] >= w * L["left"] - 1 and span[1] <= w * (1 - L["right"]) + 1 and ok_rows
        if ok or back + 0.02 > L["maxBack"]:
            return tuple(e), at, back
        back += 0.02


def tall_px(seats, e, at, L):
    """How tall each unit stands in a 1920 by 1080 picture, feet to crown (Stage.Seen.tallPx)."""
    v = View(e, at, L["fov"], 1920, 1080)
    return [v.project((s.f, s.r, 0))[1] - v.project((s.f, s.r, s.tall))[1] for s in seats]


def step_out(name, size, across, start, enemies, rank, placed, views, apart):
    """Stage.stepOut: a unit's seat in the row `across`, as near the lane's middle as `start` and the units already
    seated allow: out along the lane until its footprint is clear of theirs and each eye sees its outline apart px
    from each of theirs."""
    n = STAGE["seats"]
    sign = 1 if enemies else -1
    inner = start
    s = None
    for _ in range(2000):
        s = Seat(name, sign * (inner + size[0]), across, size, enemies, rank)
        clear = True
        for p in placed:
            if s.f0 < p.f1 + n["gap"] and s.f1 > p.f0 - n["gap"] and s.r0 < p.r1 + 0.05 and s.r1 > p.r0 - 0.05:
                clear = False
            for v in views:
                if clear and meet(v.outline(s), v.outline(p), apart):
                    clear = False
            if not clear:
                break
        if clear:
            break
        inner += 0.02
    return s


def rows_for(group, rows, taken, start, enemies, placed, views, apart):
    """Stage.rowsFor: the back units (tallest first) in rows of the front rank, each in a row of its own: the seats of
    the way that ends nearest the lane's middle; of ways as short, the first tried."""
    if len(taken) == len(group):
        return list(taken)
    best, best_far = None, float("inf")
    for k, row in enumerate(rows):
        name = group[len(taken)][0]
        seat = step_out(name, unit_size(name), row, start, enemies, "back", placed + taken, views, apart)
        way = rows_for(group, rows[:k] + rows[k + 1:], taken + [seat], start, enemies, placed, views, apart)
        far = max(t.outer for t in way)
        if far < best_far - 0.03:
            best, best_far = way, far
    return best


def side_columns(units, enemies, L, spread=2.6, rank_gap=0.5, apart=8.0):
    """The other way: each rank a line across the lane, its units spread blocks apart, the tallest farthest from the
    eye, and every unit as near the middle as the eye sees its box's outline apart px clear of those seated before it,
    from the nearest eye and the farthest; a back rank no larger than the front one stands in the front rank's rows,
    by the way that keeps the side shortest. Stage.columns (one side, one spread) is this rule in Java since the trial
    of Dec 11, and RanksTest holds the two to the same numbers."""
    n = STAGE["seats"]
    views = [View(eye_at(L, b), (L["atF"], L["atR"], L["atU"]), L["fov"], 1920, 1080) for b in (1.0, L["maxBack"])]
    out, start = [], n["front"]
    for rank in ("front", "back"):
        group = sorted([u for u in units if u[1] == rank], key=lambda u: -unit_size(u[0])[3])
        if not group:
            continue
        widths = [2 * unit_size(u[0])[2] for u in group]
        r = -(sum(widths) + spread * (len(group) - 1)) / 2.0
        rows = sorted(p.r for p in out) if rank == "back" and len(group) <= len(out) else []
        if rows:
            seated = rows_for(group, rows, [], start, enemies, out, views, apart)
        else:
            seated = []
            for (name, _rank), wide in zip(group, widths):
                seated.append(step_out(name, unit_size(name), r + wide / 2.0, start, enemies, rank, out + seated, views, apart))
                r += wide + spread
        out += seated
        start = max(p.outer for p in seated) + rank_gap
    return out


SPREAD_STEP = 0.4


def columns(party, foes, L, H):
    """Stage.columns: each side stood at every spread from the widest down to the tightest, every pair fitted, and the
    pair seen from nearest kept; of pairs as near, the one with the wider rows. Returns seats, eye, at, back, spreads."""
    spreads, k = [], 0
    while H["spread"] - SPREAD_STEP * k > H["tight"] - 1e-9:
        spreads.append(H["spread"] - SPREAD_STEP * k)
        k += 1
    ours = [side_columns(party, False, L, sp, H["column_gap"], H["apart"]) for sp in spreads]
    theirs = [side_columns(foes, True, L, sp, H["column_gap"], H["apart"]) for sp in spreads]
    best = None
    for i, a in enumerate(ours):
        for j, b in enumerate(theirs):
            e, at, back = fit(a + b, L, band=H["band"])
            if best is None or back < best[3] - 1e-9:
                best = (a + b, e, at, back, (spreads[i], spreads[j]))
    return best


PARTY = [("Bear", "front"), ("Wolf", "front"), ("Mage", "back"), ("Owl", "back")]          # by threat, as StageTable's "solo"
FOES = [("Wolf", "front"), ("Ghoul", "front"), ("Trork Warrior", "front"), ("Skeleton Archer", "back")]
RANK_GAP = 1.2
# The columns' numbers, as stage.json has them since the trial of Dec 11 ("twoRanks", "camera.columns"): the eye as far
# from what it looks at as today's and 33 degrees down, and the rows left free between the move's ribbon and the bar
HIGH = dict(pitch=33.0, from_r=10.65, from_u=6.92, at_r=0.0, at_u=0.7, spread=2.6, tight=1.0, column_gap=0.5, apart=8.0, band=(248, 790))


def model_ranks():
    """The ranks the model gives these units: the sketch may not seat anyone in a rank the rules do not."""
    stage = dict(stage=6, act=1, level=3, kind="normal", pos=6)
    mine = {u.name: u.rank for u in M.make_party("solo", 3)}
    theirs = {n: M.foe(n, stage, 1).rank for n, _r in FOES}
    assert all(mine[n] == r for n, r in PARTY) and all(theirs[n] == r for n, r in FOES), "a rank here is not the model's"


def layouts():
    """Today's line, the line with a gap before the back rank, and two columns under a higher eye: seats, shot, sizes."""
    model_ranks()
    L = lens()
    out = {}
    for key, gap in (("today", 0.0), ("line", RANK_GAP)):
        seats = side_line(PARTY, False, L, gap) + side_line(FOES, True, L, gap)
        e, at, back = fit(seats, L)
        out[key] = dict(seats=seats, eye=e, at=at, back=back, lens=L, tall=tall_px(seats, e, at, L))
    Lh = lens(fromR=HIGH["from_r"], fromU=HIGH["from_u"], atR=HIGH["at_r"], atU=HIGH["at_u"])
    assert abs(math.degrees(math.atan2(HIGH["from_u"], HIGH["from_r"])) - HIGH["pitch"]) < 0.1
    seats, e, at, back, spreads = columns(PARTY, FOES, Lh, HIGH)
    out["columns"] = dict(seats=seats, eye=e, at=at, back=back, lens=Lh, tall=tall_px(seats, e, at, Lh), spreads=spreads)
    # and the plain rule, every row at the widest spread: true columns, which three rows of fill the picture's height
    seats = (side_columns(PARTY, False, Lh, HIGH["spread"], HIGH["column_gap"], HIGH["apart"])
             + side_columns(FOES, True, Lh, HIGH["spread"], HIGH["column_gap"], HIGH["apart"]))
    e, at, back = fit(seats, Lh, band=HIGH["band"])
    out["wide"] = dict(seats=seats, eye=e, at=at, back=back, lens=Lh, tall=tall_px(seats, e, at, Lh), spreads=(HIGH["spread"],) * 2)
    return out


def print_seats(lay):
    for key in ("today", "line", "columns", "wide"):
        v = lay[key]
        e, at = v["eye"], v["at"]
        down = math.degrees(math.atan2(e[2] - at[2], e[1] - at[1]))
        print("%s: eye f %.3f r %.3f u %.3f (%.0f degrees down), %.2f times back, looks at f %.3f r %.3f; %.1f blocks end to end%s" % (
            key, e[0], e[1], e[2], down, v["back"], at[0], at[1], max(s.f1 for s in v["seats"]) - min(s.f0 for s in v["seats"]),
            "; rows %.1f and %.1f apart" % v["spreads"] if "spreads" in v else ""))
        for s, t in zip(v["seats"], v["tall"]):
            print("   %-16s %-5s f %7.3f r %6.3f  %5.1f px tall" % (s.name, s.rank, s.f, s.r, t))


# ------------------------------------------------------------------------------------------------ board 3: the ranks
COATS = {(False, "front"): ((74, 118, 190), (34, 58, 104)), (False, "back"): ((128, 176, 226), (66, 100, 150)),
         (True, "front"): ((186, 70, 58), (98, 32, 30)), (True, "back"): ((226, 142, 112), (144, 78, 60))}
SHORT = {"Skeleton Archer": "Archer", "Trork Warrior": "Trork"}


def coat(top, low):
    def paint(face, w, h):
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 3] = 255
        t = np.linspace(0, 1, h)[:, None]
        base = np.array(top, np.float32) * (1 - t) + np.array(low, np.float32) * t
        k = {"top": 1.18, "front": 1.0, "left": 0.9, "right": 0.74, "back": 0.7, "bottom": 0.5}[face]
        img[..., :3] = np.clip(base * k, 0, 255)[:, None, :]
        return img
    return paint


def figure(size, colours):
    """A block figure that fills a unit's box, facing -X as an enemy does (prop3.stand_in's, in a side's colour):
    four legs and a head for a beast, two legs, arms and a head for one that stands upright. Ours, and only as true
    as the box."""
    nose, tail, half, tall = (v * PX for v in size)
    long, wide, mid = nose + tail, 2 * half, (tail - nose) / 2
    fur, dark = coat(*colours), coat(tuple(int(v * 0.7) for v in colours[0]), tuple(int(v * 0.7) for v in colours[1]))
    root = Node("Figure")

    def box_at(name, x, y, z, sx, sy, sz, paint):
        root.add(Node(name, pivot=(x, y, z), shape=Shape("box", (max(2, int(sx)), max(2, int(sy)), max(2, int(sz))), painter=paint)))
    if tall > long:
        deep = min(long, 0.34 * PX)
        for i, z in enumerate((-0.16 * wide, 0.16 * wide)):
            box_at("Leg%d" % i, mid, 0.225 * tall, z, deep * 0.7, 0.45 * tall, 0.2 * wide, dark)
            box_at("Arm%d" % i, mid, 0.60 * tall, z * 2.6, deep * 0.6, 0.34 * tall, 0.16 * wide, dark)
        box_at("Body", mid, 0.615 * tall, 0, deep, 0.33 * tall, 0.6 * wide, fur)
        box_at("Head", mid - deep * 0.1, 0.89 * tall, 0, 0.2 * tall, 0.2 * tall, 0.2 * tall, fur)
    else:
        box_at("Body", mid + 0.04 * long, 0.55 * tall, 0, 0.62 * long, 0.38 * tall, 0.8 * wide, fur)
        box_at("Head", -nose + 0.12 * long, 0.80 * tall, 0, 0.24 * long, 0.36 * tall, 0.62 * wide, fur)
        for i, (x, z) in enumerate(((-0.24, 0.27), (-0.24, -0.27), (0.24, 0.27), (0.24, -0.27))):
            box_at("Leg%d" % i, mid + 0.04 * long + x * long, 0.19 * tall, z * wide, 0.09 * long, 0.38 * tall, 0.2 * wide, dark)
    atlas, _w, _h = B.pack_atlas([root], width=512)
    return B.to_json([root]), atlas


def zones(seats, pad=0.3):
    """Each side's ranks as strips of floor: (f0, f1, enemy, rank)."""
    out = []
    for enemy in (False, True):
        for rank in ("front", "back"):
            g = [s for s in seats if s.enemy == enemy and s.rank == rank]
            if g:
                out.append((min(s.f0 for s in g) - pad, max(s.f1 for s in g) + pad, enemy, rank))
    return out


def floor(marks, wide, deep):
    """A lawn to the horizon and the flat chequered space a fight stands on, wide blocks to each side along the lane
    and deep blocks to each side across it, with a strip of other stone under each front rank. marks: (f0, f1) in
    blocks."""
    def far(face, w, h):
        img = np.zeros((h, w, 4), np.uint8)
        img[...] = (72, 142, 44, 255)
        return img

    def tiles(face, w, h):
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 3] = 255
        ys, xs = np.mgrid[0:h, 0:w]
        n = int(PX)
        tile = ((xs // n) + (ys // n)) % 2 == 0
        inner = (xs % n > 4) & (xs % n < n - 4) & (ys % n > 4) & (ys % n < n - 4)
        img[..., :3] = (78, 150, 46)
        img[tile & inner] = (170, 184, 176, 255)
        if face == "top":
            for f0, f1 in marks:                            # the face's columns run with f
                zone = np.zeros((h, w), bool)
                zone[:, max(0, int((f0 + wide) * PX)):int((f1 + wide) * PX)] = True
                img[zone & tile & inner] = (228, 196, 110, 255)
                img[zone & ~(tile & inner)] = (120, 138, 52, 255)
        return img
    # the lawn: from far beyond the fight to just short of the eye (a face with a corner behind the eye is not drawn)
    lawn = Node("Lawn", shape=Shape("box", (120, 2, 34), offset=(0, -2.5, -3 * PX), stretch=(PX, 1, PX), painter=far))
    lawn.add(Node("Far", shape=Shape("box", (250, 2, 240), offset=(0, -2.5, -139.5 * PX), stretch=(2 * PX, 1, PX), painter=far)))
    space = Node("Space", shape=Shape("box", (int(2 * wide * PX), 2, int(2 * deep * PX)), offset=(0, -1, 0), painter=tiles))
    a1, _w, _h = B.pack_atlas([lawn], width=512)
    a2, _w, _h = B.pack_atlas([space], width=4096)
    return (B.to_json([lawn]), a1), (B.to_json([space]), a2)


def stage_picture(v, size=(1440, 810), marks=True, tags=True):
    """A layout as its eye sees it: block figures on the flat space, each in its side's colour (the back rank paler)."""
    seats, e, at, L = v["seats"], v["eye"], v["at"], v["lens"]
    wide = math.ceil(max(max(abs(s.f0), abs(s.f1)) for s in seats)) + 2
    deep = max(4, math.ceil(max(max(abs(s.r0), abs(s.r1)) for s in seats) + 1.4))
    strips = [(f0, f1) for f0, f1, _enemy, rank in zones(seats) if rank == "front"] if marks else []
    (lawn, a1), (space, a2) = floor(strips, wide, deep)
    faces = B.flatten(lawn, texture_id=0) + B.flatten(space, texture_id=1)
    textures = [a1, a2]
    for s in seats:
        model, atlas = figure(s.size, COATS[(s.enemy, s.rank)])
        fs = B.flatten(model, texture_id=len(textures))
        textures.append(atlas)
        turn = np.array((1.0, 1.0, 1.0) if s.enemy else (-1.0, 1.0, -1.0))        # the party faces the other way: half a turn
        for f in fs:
            f["verts"] = np.asarray(f["verts"], np.float64) * turn + np.array((s.f * PX, 0.0, s.r * PX))
            f["normal"] = np.asarray(f["normal"], np.float64) * turn
        faces += fs
    eye = (e[0] * PX, e[2] * PX, e[1] * PX)
    look = (at[0] * PX, at[2] * PX, at[1] * PX)
    img = B.render(faces, textures, eye, look, size=size, fov=L["fov"], ssaa=2, flat_light=0.97,
                   bg_top=(120, 176, 232), bg_bottom=(188, 220, 240)).convert("RGBA")
    if tags:
        d = ImageDraw.Draw(img)
        f = inter("Bold", 27)
        for s, t in zip(seats, v["tall"]):
            x, y = B.project_points([(s.f * PX, (s.tall + 0.18) * PX, s.r * PX)], eye, look, size, fov=L["fov"])[0]
            name = SHORT.get(s.name, s.name)
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2), (-2, -2), (2, -2), (-2, 2)):
                d.text((x + dx, y + dy), name, font=f, fill=(10, 14, 24, 255), anchor="mb")
            d.text((x, y), name, font=f, fill=(255, 255, 255, 255), anchor="mb")
        f = inter("ExtraBold", 25)
        for f0, f1, enemy, rank in zones(seats):
            x, y = B.project_points([((f0 + f1) / 2 * PX, 0.0, (deep - 0.45) * PX)], eye, look, size, fov=L["fov"])[0]
            x = max(64, min(size[0] - 64, x))
            col = (255, 226, 140) if rank == "front" else (226, 232, 240)
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                d.text((x + dx, y + dy), rank.upper(), font=f, fill=(10, 14, 24, 255), anchor="mm")
            d.text((x, y), rank.upper(), font=f, fill=col + (255,), anchor="mm")
    return img


def top_view(v, h=640):
    """A layout from above, the eye at the foot of the picture and the party at the left, with who reaches whom."""
    seats = v["seats"]
    im = strip(h)
    d = ImageDraw.Draw(im)
    span = max(max(abs(s.f0), abs(s.f1)) for s in seats) + 0.7
    k = (BW - 96) / (2 * span)
    cx = BW / 2.0
    cy = 186 + 3.3 * k
    X, Y = (lambda f: cx + f * k), (lambda r: cy + r * k)
    top, foot = Y(-3.3), Y(3.3)
    d.rounded_rectangle([X(-span), top, X(span), foot], radius=16, fill=(30, 48, 34, 255), outline=(60, 86, 62, 255), width=2)
    for f0, f1, enemy, rank in zones(seats):
        tone = (88, 76, 40) if rank == "front" else (40, 50, 60)
        d.rounded_rectangle([X(f0), top + 8, X(f1), foot - 8], radius=10, fill=tone + (255,))
        d.text(((X(f0) + X(f1)) / 2, foot - 16), rank.upper(), font=inter("ExtraBold", 25),
               fill=((255, 226, 140) if rank == "front" else (190, 200, 214)) + (255,), anchor="mb")
    for y in range(int(top) + 10, int(foot) - 10, 22):
        d.line([(cx, y), (cx, y + 11)], fill=(120, 140, 120, 255), width=3)
    for s in seats:
        fill, _low = COATS[(s.enemy, s.rank)]
        d.rounded_rectangle([X(s.f0), Y(s.r0), X(s.f1), Y(s.r1)], radius=7, fill=fill + (255,), outline=(12, 14, 22, 255), width=3)
        nx = X(s.f0 - 0.1) if s.enemy else X(s.f1 + 0.1)          # a snout, to show which way it faces
        d.polygon([(nx, Y(s.r) - 7), (nx + (-9 if s.enemy else 9), Y(s.r)), (nx, Y(s.r) + 7)], fill=fill + (255,))
        name = SHORT.get(s.name, s.name)
        if s.name == "Mage":                                    # beside it: the Owl stands under it
            d.text((X(s.f0) - 10, Y(s.r)), name, font=inter("Bold", 25), fill=(236, 238, 244, 255), anchor="rm")
        else:
            d.text(((X(s.f0) + X(s.f1)) / 2, Y(s.r1) + 8), name, font=inter("Bold", 25), fill=(236, 238, 244, 255), anchor="ma")
    by = {(s.enemy, s.name): s for s in seats}
    bear, mage, wolf, archer = by[(False, "Bear")], by[(False, "Mage")], by[(True, "Wolf")], by[(True, "Skeleton Archer")]

    def head(a, b, colour):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        d.polygon([b, (b[0] - 26 * math.cos(ang - 0.42), b[1] - 26 * math.sin(ang - 0.42)),
                   (b[0] - 26 * math.cos(ang + 0.42), b[1] - 26 * math.sin(ang + 0.42))], fill=colour + (255,))

    def over(a, b, rail, colour, words, shift):
        """From a up to a rail above the floor, along it, and down onto b."""
        xa, xb = (X(a.f0) + X(a.f1)) / 2 + shift, (X(b.f0) + X(b.f1)) / 2 + shift
        pts = [(xa, Y(a.r0) - 4), (xa, rail), (xb, rail), (xb, Y(b.r0) - 6)]
        d.line(pts[:3] + [(xb, Y(b.r0) - 22)], fill=colour + (255,), width=6, joint="curve")
        head(pts[2], pts[3], colour)
        d.text((cx, rail - 12), words, font=inter("Bold", 29), fill=colour + (255,), anchor="mb")
    gold = (255, 214, 120)
    y = Y(bear.r)                                                # a blade: straight across the middle, front to front
    a, b = (X(bear.f1) + 22, y), (X(wolf.f0) - 22, y)
    d.line([a, (b[0] - 20, y)], fill=gold + (255,), width=6)
    head(a, b, gold)
    d.text(((a[0] + b[0]) / 2, y - 14), "blade and claw:", font=inter("Bold", 27), fill=gold + (255,), anchor="mb")
    d.text(((a[0] + b[0]) / 2, y + 14), "the front rank only", font=inter("Bold", 27), fill=gold + (255,), anchor="ma")
    over(mage, archer, top - 118, (150, 214, 255), "a spell or an arrow reaches anyone", -9)
    over(archer, mage, top - 46, (255, 150, 130), "their archers aim at your back rank", 9)
    d.text((cx, foot + 16), "the eye looks from this side", font=inter("Medium", 26), fill=DIM + (255,), anchor="ma")
    return im


def sizes_table(lay):
    """How tall each unit stands at 1080, in the three layouts."""
    rows = [("Mage", False), ("Bear", False), ("Wolf", False), ("Trork Warrior", True), ("Skeleton Archer", True)]
    cols = [("today", "Today"), ("line", "The line"), ("columns", "The columns")]
    im = strip(86 + len(rows) * 62 + 16)
    d = ImageDraw.Draw(im)
    xs = [520, 880, 1250]
    for x, (_key, name) in zip(xs, cols):
        d.text((x, 16), name, font=inter("Bold", 29), fill=GOLD + (255,), anchor="ma")
    d.line([(48, 70), (BW - 48, 70)], fill=ST["line_lo"] + (255,), width=2)
    for i, (name, enemy) in enumerate(rows):
        y = 86 + i * 62
        d.text((60, y), ("your " if not enemy else "their ") + SHORT.get(name, name), font=inter("SemiBold", 34), fill=INK + (255,))
        for x, (key, _n) in zip(xs, cols):
            v = lay[key]
            t = next(t for s, t in zip(v["seats"], v["tall"]) if s.name == name and s.enemy == enemy)
            d.text((x, y), "%d px" % round(t), font=inter("SemiBold", 34), fill=(DIM if key == "today" else INK) + (255,), anchor="ma")
    return im


def board_ranks(ex, lay):
    line, cols, today = lay["line"], lay["columns"], lay["today"]
    mage = lambda v: round(next(t for s, t in zip(v["seats"], v["tall"]) if s.name == "Mage"))
    by_name = lambda v: [t for _key, t in sorted(((s.enemy, s.name), t) for s, t in zip(v["seats"], v["tall"]))]
    b = Board("3 · Two ranks on the stage", "Two ways to stand them. First the line: the front rank nearest the middle, a clear gap, then the back rank.")
    b.picture(stage_picture(line))
    b.say("Block figures of ours, seated by the stage's own maths at your camera's place. This is today's line with a gap of %.1f blocks "
          "before each back rank, and a strip of floor under each front rank." % RANK_GAP)
    b.head("From above, and who reaches whom")
    b.picture(top_view(line), frame=False, gap=8)
    b.say("A back rank has +%d Armour against arrows while its front stands. A spell or an arrow loosed from the front rank keeps the lower die. "
          "When a front rank falls, the back rank steps up and is the front." % ex["cover"])
    b.head("The other way: two columns")
    b.picture(stage_picture(cols))
    b.say("A higher eye, %d degrees down. Each rank stands across the lane, the tallest farthest from you." % round(HIGH["pitch"]))
    b.picture(sizes_table(lay), frame=False, gap=8)
    ratio = [c / t for c, t in zip(by_name(cols), by_name(today))]
    mean = sum(ratio) / len(ratio)
    assert mean > 1.0 and min(ratio) > 0.9, "the columns are no longer larger than today: say what they are"
    b.say("How tall each stands on a 1080 screen. The gap costs the line about %d%% of today's size. The columns come out "
          "%d%% larger than today on average: each side's rows stand as near as shows its units largest. The line is the safe "
          "build: nothing else changes. The columns read as ranks at a glance, and they need a new camera for everything built "
          "so far (creatures seen from above, hits drawn for a level eye). Block figures cannot settle that: I would stand both "
          "in your game." % (round(100 * (1 - mage(line) / float(mage(today)))), round(100 * (mean - 1))))
    b.save("d20_board_3_two_ranks.jpg")


if __name__ == "__main__":
    ex = example()
    if "roll" in WORDS:
        board_roll(ex)
    if "flip" in WORDS:
        board_flip(ex)
    if "ranks" in WORDS or "seats" in WORDS:
        lay = layouts()
        print_seats(lay)
        if "ranks" in WORDS:
            board_ranks(ex, lay)
