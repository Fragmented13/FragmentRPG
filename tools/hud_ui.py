"""Writes the interface as markup: assets/Common/UI/Custom/Hud/FragmentRPG/*.ui, and what the Java must know of it:
src/main/resources/rpg/hud.json (where every element lies on a screen of 1920 by 1080, and how wide the game's letters
are). Run it after changing a place or a size here; the Java sets texts, textures, visibility and anchors by the ids
written here, reads its places from hud.json (world/Places), and UiMarkupTest holds the two together.

Look 5 of the art pass (Dec 21, 2026): thin slate panels from design/render/thin5.py, gold for one thing at a time, no
text under 16 px, nothing over bodies but numbers and intent. One unit here is the window's height over 1080, so on a
screen 1440 px high a unit is a pixel and a third (measured in the game's own frames).

Every size of a kit piece comes from src/main/resources/rpg/kit.json (written by design/render/kit3.py), so no size is
typed twice. Each file's root is anchored to its own edge of the screen (a root with a Width and no Left or Right is
centred, as the fishing plugin's reel bar is).

What the client's parser is known to hold us to (the fishing plugin's uilint.py, from seeing a join refused): an
element id is letters and digits only (no underscore), and the files are ASCII. Every construct here has been seen in his
game: a Group with a string Background, a 9-patch Background with a Border or a flat colour, a Label's style, anchors
(negative ones too), Visible, an AssetImage; and a Sprite that plays a sheet by itself, which the fishing plugin's reel bar
shows (tech notes, "Engine levers"). Nothing else goes into a file: a wish goes into check 11 first.

A texture named in a file is relative to the file's own folder ("Kit/Slab.png"); the Java names one from
Common/UI/Custom ("Hud/FragmentRPG/Kit/Slab.png"); an AssetImage's fallback is named from Common.

    python3 tools/hud_ui.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG")
RPG = os.path.join(HERE, "..", "src", "main", "resources", "rpg")
KIT = json.load(open(os.path.join(RPG, "kit.json")))
FALLBACK = "UI/Custom/Hud/FragmentRPG/Kit/%s.png"
W, H = 1920, 1080

INK, DIM, GOLD, NUM, DARK = "#f2ead6", "#a4aec0", "#e2ac4a", "#ffecbe", "#1c1408"
RED, BLUE, GREEN, SIG = "#ff7a66", "#7cc4ff", "#a6e88e", "#ffce60"
BRIGHT, CALM = "#fbf6e8", "#ccd4e2"                        # what a move does; what explains it
SHADE = "#000000(0.6)"

PENNANTS, PARTY_ROWS, KEYS, FOES, SAY_LINES, WHY_LINES, MORE_LINES = 13, 4, 9, 9, 3, 5, 7
STATUSES, FOE_STATUSES, CHARGES, INTENTS, POPS = 4, 4, 5, 9, 8
PICKS, FORMS, SPELLS, HELD, RULES = 3, 3, 6, 8, 3
SHEET_SPELLS, SHEET_CARDS, SHEET_GEAR, STATIONS = 6, 8, 3, 5


# --------------------------------------------------------------------------------------------------- elements as they are
class El:
    """One element: what the file says of it, its place, and its children. LOOKS and PLACES are read off these."""

    def __init__(self, kind, id_, anchor, lines=(), kids=(), layout=None, piece=False):
        self.kind, self.id, self.anchor, self.lines, self.kids, self.layout, self.piece = kind, id_, anchor, list(lines), list(kids), layout, piece

    def text(self, indent=0):
        pad = "  " * indent
        out = [pad + ("%s #%s {" % (self.kind, self.id) if self.id else self.kind + " {")]
        if self.anchor:
            out.append(pad + "  Anchor: (%s);" % ", ".join("%s: %d" % kv for kv in self.anchor))
        if self.layout:
            out.append(pad + "  LayoutMode: %s;" % self.layout)
        out += [pad + "  " + l for l in self.lines]
        for k in self.kids:
            out.append("")
            out.append(k.text(indent + 1))
        out.append(pad + "}")
        return "\n".join(out)


def size(name):
    return KIT[name]["w"], KIT[name]["h"]


def tex(name):
    assert name in KIT, name
    return '"Kit/%s.png"' % name


def patch(name):
    assert KIT[name]["border"], name
    return '(TexturePath: "Kit/%s.png", Border: %d)' % (name, KIT[name]["border"])


def at(left=None, top=None, w=None, h=None, right=None, bottom=None, full=None):
    a = []
    if full is not None:
        a.append(("Full", full))
    for key, v in (("Left", left), ("Top", top), ("Right", right), ("Bottom", bottom), ("Width", w), ("Height", h)):
        if v is not None:
            a.append((key, int(v)))
    return a


def vis(visible):
    return [] if visible is None else ["Visible: %s;" % ("true" if visible else "false")]


def group(id_, anchor, *kids, bg=None, visible=None, layout=None, piece=False):
    """piece: one of the things a screen is made of, which no other such thing may lie over (tools/hud_proof.py)."""
    return El("Group", id_, anchor, (["Background: %s;" % bg] if bg else []) + vis(visible), kids, layout or ("Full" if kids else None), piece)


def label(id_, anchor, px, colour, text="", align=None, bold=True, spacing=0, upper=False, shade=SHADE, visible=None):
    assert px >= 16, "%s: %d px: no text under 16" % (id_, px)
    st = ["FontSize: %d" % px, "TextColor: %s" % colour]
    if shade:
        st.append("OutlineColor: %s" % shade)
    if bold:
        st.append("RenderBold: true")
    if upper:
        st.append("RenderUppercase: true")
    if spacing:
        st.append("LetterSpacing: %d" % spacing)
    if align:
        st.append("HorizontalAlignment: %s" % align)
    st.append("VerticalAlignment: Center")
    return El("Label", id_, anchor, ["Style: (%s);" % ", ".join(st), 'Text: "%s";' % text] + vis(visible))


def picture(id_, anchor, fallback="Mark_Skull", visible=False):
    """One of the game's own pictures, named by the Java (its AssetPath), as the game's Memories page shows them."""
    return El("AssetImage", id_, anchor, ['FallbackTexturePath: "%s";' % (FALLBACK % fallback)] + vis(visible))


def whole(id_, name, left, top, *kids, visible=None):
    """A piece at its own size: its texture is larger than its place by its pad on every side."""
    w, h = size(name)
    pad = KIT[name].get("pad", 0)
    return group(id_, at(left - pad, top - pad, w, h), *kids, bg=tex(name), visible=visible)


def sliced(id_, name, left, top, w, h, *kids, visible=None):
    """A 9-slice piece drawn w by h at left, top: the texture keeps its shadows, so it is drawn its pad larger."""
    pad = KIT[name].get("pad", 0)
    return group(id_, at(left - pad, top - pad, w + 2 * pad, h + 2 * pad), *kids, bg=patch(name), visible=visible)


def flat(id_, name, left, top, w, h, visible=None):
    """A texture drawn at a size of our own choosing (a picture, a mark)."""
    return group(id_, at(left, top, w, h), bg=tex(name), visible=visible)


def track(id_, name, left, top, w, extras=(), visible=None):
    """A bar: its sunk track, and inside it the fill (and what was lost, draining behind it, or what would be taken), 1 px in."""
    th, fh = KIT["Track" + name]["h"], KIT["Fill" + name]["h"]
    body = [group(id_ + e, at(1, 1, w - 2, fh), bg=patch("FillTake" if e == "Take" else "FillLost")) for e in extras]
    body.append(group(id_, at(1, 1, w - 2, fh), bg=patch("Fill" + name)))
    return group(id_ + "Back", at(left, top, w, th), *body, bg=patch("Track" + name), visible=visible)


def rule(id_, left, top, w, colour="#7c90b8(0.45)"):
    return group(id_, at(left, top, w, 1), bg=colour)


def framed(id_, left, top, side, piece, lip="Lip"):
    """A square picture under a thin rim whose corners hide the picture's own: #idPic is the picture, #idLip the rim."""
    return [flat(id_ + "Pic", piece, left + 1, top + 1, side - 2, side - 2), sliced(id_ + "Lip", lip, left, top, side, side)]


# ----------------------------------------------------------------------------------------------------- the turn rail
RAIL_W, RAIL_H, RAIL_TOP = 1140, 176, 18


def rail():
    """A row that rolls: the one who acts at the left, large; then who acts next, in order; then a tablet with the next
    round's number, where the round turns; then those who have acted, who act again in it."""
    pw, ph = size("Pennant_Ally")
    fx, fy, fn = KIT["Pennant_Ally"]["face"]
    sp = KIT["PennantShadow_Ally"]["pad"]
    slots = []
    for i in range(PENNANTS):
        r = "RpgR%d" % i
        slots.append(group(r, at(0, RAIL_TOP, pw, ph),
                           group(r + "Shadow", at(-sp, -sp, pw + 2 * sp, ph + 2 * sp), bg=tex("PennantShadow_Ally")),
                           group(r + "Back", at(full=0), bg=tex("PennantBack_Ally")),
                           group(r + "Face", at(fx, fy, fn, fn), bg=tex("FaceS_Mage"), visible=False),
                           picture(r + "Pic", at(fx, fy, fn, fn)),
                           group(r + "Cloth", at(full=0), bg=tex("Pennant_Ally")),
                           group(r + "Done", at(full=0), bg=tex("PennantDone_Ally"), visible=False),
                           visible=False, piece=True))
    dw, dh = size("Digit_1")
    box = group("RpgRound", at(0, RAIL_TOP - 4, 92, 74),
                sliced("RpgRoundPlate", "Slab", 0, 0, 92, 74),
                label("RpgRoundWord", at(6, 7, 80, 20), 16, DIM, "Round", "Center", shade=None),
                group("RpgRoundD0", at(46 - dw // 2, 46 - dh // 2, dw, dh), bg=tex("Digit_1")),
                group("RpgRoundD1", at(46, 46 - dh // 2, dw, dh), bg=tex("Digit_1"), visible=False),
                visible=False, piece=True)
    turn = group("RpgTurn", at(0, RAIL_TOP, 66, 62),
                 sliced("RpgTurnPlate", "SlabDim", 0, 0, 66, 62),
                 label("RpgTurnWord", at(6, 7, 54, 20), 16, DIM, "Round", "Center", shade=None),
                 label("RpgTurnNo", at(6, 27, 54, 28), 23, GOLD, "2", "Center"),
                 visible=False, piece=True)
    bar = sliced("RpgRailBar", "Rail", 150, 10, 400, 10, visible=False)
    tag = group("RpgRailTag", at(0, 126, 120, 32),
                sliced("RpgRailTagPlate", "SlabGold", 0, 0, 120, 32),
                label("RpgRailTagText", at(8, 0, 104, 31), 18, NUM, "", "Center"), visible=False, piece=True)
    return group("RpgRail", at(top=0, w=RAIL_W, h=RAIL_H), bar, box, *slots, turn, tag)


# -------------------------------------------------------------------------------------------------- the party's plates
PARTY_W, PARTY_H, PARTY_X, PLATE_W, PLATE_H, PLATE_PITCH, PARTY_FOOT = 460, 320, 16, 306, 70, 75, 12
PBAR_X, PBAR_W, PSTEP = 76, 134, 12


def party():
    """A plate each: a face, a name, and under it a line for health, large, and one for mana, small. Only health says how much it
    could be: what a move costs is read against the mana there is."""
    rows = []
    for i in range(PARTY_ROWS):
        p = "RpgP%d" % i
        sts = []
        for j in range(STATUSES):
            s = "%sSt%d" % (p, j)
            sts.append(group(s, at(PLATE_W + 6 + 30 * j, 1, 28, 28), group(s + "Pic", at(full=0), bg=tex("St_Burn")),
                             label(s + "N", at(-6, 13, 37, 18), 16, INK, "", "End"), visible=False))
        rows.append(group(p, at(PARTY_X, PARTY_H - PARTY_FOOT - PLATE_H - PLATE_PITCH * (PARTY_ROWS - 1 - i), PLATE_W, PLATE_H),
                          sliced(p + "Plate", "Slab", 0, 0, PLATE_W, PLATE_H),
                          sliced(p + "On", "SlabGold", 0, 0, PLATE_W, PLATE_H, visible=False),
                          group(p + "Face", at(7, 7, 56, 56), bg=tex("FaceS_Mage"), visible=False),
                          picture(p + "Pic", at(7, 7, 56, 56)),
                          sliced(p + "Lip", "Lip", 6, 6, 58, 58),
                          group(p + "NameRow", at(PBAR_X, 4, 146, 24), label(p + "Name", None, 19, INK), group(None, at(w=6, h=24)), label(p + "Kind", at(top=2), 16, DIM, shade=None, bold=False), layout="Left"),
                          *[group("%sC%d" % (p, j), at(PLATE_W - 12 - 14 * (CHARGES - j), 11, 12, 12), bg=tex("ChargeOff"), visible=False) for j in range(CHARGES)],
                          track(p + "Hp", "Hp", PBAR_X, 31, PBAR_W, extras=("Loss",)),
                          track(p + "Mp", "Mp", PBAR_X, 52, PBAR_W),
                          group(p + "HpRow", at(PBAR_X + PBAR_W + 9, 25, 80, 24),
                                label(p + "HpNow", None, 21, INK),
                                label(p + "HpMax", at(top=2), 16, DIM, shade=None), layout="Left"),
                          label(p + "MpText", at(PBAR_X + PBAR_W + 9, 46, 72, 19), 16, BLUE, shade=None),
                          *sts,
                          group(p + "In", at(PLATE_W + 6, 37, 68, 26), sliced(p + "InPlate", "Pill", 0, 0, 68, 26), flat(p + "InPic", "Incoming", 6, 4, 18, 18),
                                label(p + "InText", at(26, 0, 38, 25), 18, RED, "", "Center"), visible=False),
                          visible=False, piece=True))
    return group("RpgParty", at(left=0, bottom=0, w=PARTY_W, h=PARTY_H), *rows)


# ------------------------------------------------------------------------------------------------------ the skill bar
BAR_W, BAR_H, BAR_PANEL, CELL, CELL_PITCH, CELL_GAP = 976, 206, (10, 42, 956, 150), 76, 101, 18
CELL_TOP = BAR_PANEL[1] + 16
SIGNATURE = 7


def cell_left(i):
    x0 = BAR_PANEL[0] + (BAR_PANEL[2] - (CELL_PITCH * (KEYS - 1) + CELL + CELL_GAP)) // 2
    return x0 + CELL_PITCH * i + (CELL_GAP if i >= 6 else 0)


def skillbar():
    cells, names = [], []
    sp = KIT["CellShadow"]["pad"]
    k0 = CELL / 72.0                                                            # a cell's picture and its shadow are drawn a little larger
    for i in range(KEYS):
        k = "RpgK%d" % i
        pips = [group("%sC%d" % (k, j), at(CELL // 2 - 32 + 13 * j, CELL - 10, 12, 12), bg=tex("ChargeOff"), visible=False) for j in range(CHARGES)] if i == SIGNATURE else []
        plate = [sliced(k + "PipPlate", "Pill", CELL // 2 - 38, CELL - 14, 76, 20, visible=False)] if i == SIGNATURE else []
        cells.append(group(k, at(cell_left(i), CELL_TOP, CELL, CELL),
                           sliced(k + "Slot", "SlotOn", -5, -5, CELL + 10, CELL + 10, visible=False),
                           group(k + "Shadow", at(-round(sp * k0), -round(sp * k0), round((72 + 2 * sp) * k0), round((72 + 2 * sp) * k0)), bg=tex("CellShadow")),
                           group(k + "Pic", at(full=0), bg=tex("Skill_Lock")),
                           group(k + "Veil", at(full=0), bg=tex("CellVeil"), visible=False),
                           label(k + "Why", at(-10, 21, CELL + 20, 34), 19, INK, "", "Center", visible=False),
                           group(k + "Key", at(-9, -9, 28, 28), bg=tex("Key_%d" % (i + 1))),
                           group(k + "Tag", at(17, CELL - 14, 42, 22), sliced(k + "TagPlate", "Pill", 0, 0, 42, 22),
                                 label(k + "Cost", at(0, 0, 42, 21), 16, BLUE, "", "Center"), visible=False),
                           *plate, *pips,
                           piece=True))
        # a name has room for two lines: the forms' are longer than the moves' ("Change of Heart"); one long word ("Splinterfrost") is set smaller
        nw = CELL + 24
        names.append(group("RpgName%d" % i, at(cell_left(i) - 12, CELL_TOP + CELL + 12, nw, 44),
                           label("RpgN%d" % i, at(0, 11, nw, 22), 18, INK, "", "Center"), label("RpgM%d" % i, at(0, 19, nw, 22), 18, INK, "", "Center", visible=False),
                           label("RpgNs%d" % i, at(-2, 11, nw + 4, 22), 16, INK, "", "Center", visible=False)))
    return group("RpgBar", at(bottom=0, w=BAR_W, h=BAR_H), sliced("RpgBarPanel", "Slab", *BAR_PANEL), *cells, *names, visible=False)


# ----------------------------------------------------------------------------------------------------- the move's card
CARD_W, CARD_H, CARD_AT, MORE_LINE = 462, 640, (18, 340, 424, 284), 24
SAY_PX, WHY_PX, RUNS = 21, 17, 5


def runs(id_, left, top, w, h, px, colour, bold=True):
    """A line of text that may change its colour: words in a row (the client lays each after the last by its own measure, as
    it does a plate's 54/96), a space's width between them. The Java gives each its words and its colour; one that is not
    needed is empty, and stands after the others."""
    kids = []
    for i in range(RUNS):
        if i:
            kids.append(group(None, at(w=max(3, round(0.26 * px)), h=h)))
        kids.append(label("%s%s" % (id_, "ABCDE"[i]), None, px, colour, "", bold=bold))
    return group(id_, at(left, top, w, h), *kids, layout="Left", visible=False)


def card():
    """What a move does. A picture and a name; then what it does, in one sentence, large and bright; what explains it, smaller and
    calm; then a row of facts as pictures with a word each: what it costs, whom it reaches, its element; and at the foot what to
    do now. The Java lays it: the card is as tall as its text, its foot where the bar's foot is. A second look opens the small
    print in a slab of its own over it."""
    ox, oy, w, h = CARD_AT
    more = [label("RpgMoreL%d" % i, at(20, 44 + MORE_LINE * i, w - 40, MORE_LINE), 17, INK, visible=False) for i in range(MORE_LINES)]
    fact = lambda id_, x, pic, size_: group(id_, at(x, 214, 116, 26), flat(id_ + "Pic", pic, 0, (26 - size_) // 2, size_, size_), label(id_ + "Text", at(29, 0, 84, 25), 17, INK), visible=False)
    return group("RpgCard", at(right=0, bottom=0, w=CARD_W, h=CARD_H),
                 group("RpgMore", at(ox, 0, w, 240), sliced("RpgMorePlate", "Slab", 0, 0, w, 240), label("RpgMoreWord", at(20, 12, 300, 26), 17, GOLD, "The small print"), *more, visible=False, piece=True),
                 group("RpgCardAll", at(ox, oy, w, h),
                       sliced("RpgCardPanel", "Slab", 0, 0, w, h),
                       whole("RpgCardStud", "Stud", w // 2 - 20, -3),
                       *framed("RpgCard", 16, 16, 74, "Skill_Strike"),
                       group("RpgCardWord", at(106, 16, 90, 36), bg=tex("Word_Strike"), visible=False),
                       label("RpgCardTitle", at(106, 16, w - 124, 36), 27, NUM, visible=False),
                       label("RpgCardFrom", at(106, 46, w - 124, 22), 16, GOLD, visible=False),
                       group("RpgCardGood", at(106, 62, 200, 28), sliced("RpgCardGoodPlate", "Pill", 0, 0, 200, 28), flat("RpgCardGoodPic", "Good", 7, 5, 18, 18), label("RpgCardGoodText", at(31, 0, 166, 27), 16, GREEN), visible=False),
                       *[runs("RpgCardS%d" % i, 20, 100 + 27 * i, w - 42, 27, SAY_PX, BRIGHT) for i in range(SAY_LINES)],
                       *[runs("RpgCardW%d" % i, 20, 157 + 23 * i, w - 42, 23, WHY_PX, CALM, bold=False) for i in range(WHY_LINES)],
                       fact("RpgCardCost", 20, "Drop", 20), fact("RpgCardReach", 150, "Reach_One", 24), fact("RpgCardEl", 280, "El_Fire", 24),
                       rule("RpgCardRule", 18, 250, w - 36),
                       label("RpgCardDo", at(20, 253, 222, 28), 18, GOLD),
                       label("RpgCardNote", at(244, 253, w - 264, 28), 16, DIM, "", "End", shade=None, bold=False),
                       piece=True),
                 visible=False)


# -------------------------------------------------------------------------------------------------------- the ribbon
RIBBON_W, RIBBON_H, RIBBON_TOP = 700, 62, 166


def ribbon():
    """The move that plays: its picture, its name, and its die under the name. The Java sets how wide it is."""
    return group("RpgRibbon", at(top=RIBBON_TOP, w=RIBBON_W, h=110),
                 group("RpgRibbonAll", at(0, 0, RIBBON_W, RIBBON_H),
                       sliced("RpgRibbonPlate", "Slab", 0, 0, RIBBON_W, RIBBON_H),
                       *framed("RpgRibbon", 6, 6, 50, "Mini_Fireball"),
                       label("RpgRibbonText", at(70, 5, RIBBON_W - 86, 50), 28, NUM),
                       label("RpgRibbonName", at(70, 6, RIBBON_W - 86, 27), 22, NUM, visible=False),
                       label("RpgRibbonDie", at(70, 32, RIBBON_W - 86, 24), 18, INK, visible=False),
                       piece=True),
                 group("RpgRibbonBig", at(200, 0, *size("Big_Victory")), bg=tex("Big_Victory"), visible=False),
                 visible=False)


# ----------------------------------------------------------------------------------------------- the enemies' plates
FOES_W, FOES_H, FOES_TOP, FOE_W, FOE_H, FOE_PITCH, FOE_RIGHT = 460, 540, 10, 316, 52, 58, 16


def foes():
    """A row each: a name, its health as a number and a bar, and at the row's right end what is on it. The Java shortens the bar and
    moves the number to make room for them, so that a row with nothing on it has no hole."""
    plates = []
    for j in range(FOES):
        f = "RpgF%d" % j
        sts = []
        for k in range(FOE_STATUSES):
            s = "%sSt%d" % (f, k)
            sts.append(group(s, at(FOE_W - 12 - 30 * (k + 1) + 2, 12, 28, 28), group(s + "Pic", at(full=0), bg=tex("St_Burn")), label(s + "N", at(-6, 13, 36, 18), 16, INK, "", "End"), visible=False))
        plates.append(group(f, at(FOES_W - FOE_RIGHT - FOE_W, 6 + FOE_PITCH * j, FOE_W, FOE_H),
                            sliced(f + "Plate", "SlabFoe", 0, 0, FOE_W, FOE_H),
                            sliced(f + "On", "SlabFoeOn", 0, 0, FOE_W, FOE_H, visible=False),
                            flat(f + "Good", "Good", 11, 9, 18, 18, visible=False), flat(f + "Bad", "Bad", 11, 9, 18, 18, visible=False),
                            label(f + "Name", at(14, 5, 210, 26), 19, INK),
                            label(f + "HpNow", at(FOE_W - 78, 5, 64, 26), 19, INK, "", "End"),
                            track(f + "Hp", "FoeHp", 14, 33, FOE_W - 28, extras=("Loss",)),
                            *sts, visible=False, piece=True))
    # in the top right corner, beside the rail: under it the column lay over the head of whoever stands at the far end
    return group("RpgFoes", at(right=0, top=FOES_TOP, w=FOES_W, h=FOES_H), *plates)


# --------------------------------------------------------------------- over the bodies: what each enemy means to do
MARK_W, MARK_H = 152, 62


def marks():
    """Over every living enemy while we choose: the move it has shown as a picture, what it does as a number, whom it is
    meant for, and its health as a thin bar, whose pale end is what a full hit of the raised move takes (a skull: it falls). A
    told blow burns: the turns until it falls, and the pips that break it."""
    out = []
    for i in range(INTENTS):
        m = "RpgI%d" % i
        out.append(group(m, at(200 + 170 * (i % 5), 260 + 120 * (i // 5), MARK_W, MARK_H),
                         sliced(m + "Plate", "Pill", 0, 0, MARK_W, 48),
                         sliced(m + "Warn", "PillWarn", 0, 0, MARK_W, 48, visible=False),
                         flat(m + "Pic", "Mini_Bite", 5, 5, 38, 38),
                         label(m + "Num", at(46, 0, 58, 47), 29, INK, "", "Center"),
                         group(m + "At", at(MARK_W - 41, 7, 34, 34), bg=tex("FaceR_Mage")),
                         track(m + "Hp", "MarkHp", 3, 51, MARK_W - 6, extras=("Take",)), flat(m + "Fell", "Fell", MARK_W - 14, 42, 24, 24, visible=False),
                         flat(m + "Good", "Good", MARK_W - 6, -12, 24, 24, visible=False), flat(m + "Bad", "Bad", MARK_W - 6, -12, 24, 24, visible=False),
                         group(m + "Count", at(-15, -15, 34, 34), bg=tex("Countdown"), visible=False),
                         label(m + "CountNo", at(-15, -15, 34, 33), 22, NUM, "", "Center", visible=False),
                         *[group("%sB%d" % (m, k), at(42 + 18 * k, -9, 14, 14), bg=tex("Brace"), visible=False) for k in range(4)],
                         visible=False, piece=True))
    # centred, not stretched: a window of another shape than 16 to 9 is wider or narrower, and what stands off its middle does
    # so by the same number of units, because the picture's height is what the lens is set by
    return group("RpgMarks", at(top=0, w=W, h=H), *out)


def pops():
    """A blow's number and its word where it lands: digits cut as pictures, so that they can be large and swell."""
    out = []
    for i in range(POPS):
        o = "RpgO%d" % i
        out.append(group(o, at(0, 0, 340, 130),
                         *[group("%sD%d" % (o, k), at(50 * k, 0, 50, 72), bg=tex("NumHit_8"), visible=False) for k in range(5)],
                         label(o + "Word", at(0, 88, 340, 38), 30, INK, "", "Center", shade="#000000(0.85)", visible=False),
                         visible=False))                # (no piece: what floats over a body may pass over another)
    return group("RpgPops", at(top=0, w=W, h=H), *out)


# ------------------------------------------------------------------------------------------------- the pick of a card
def dims(id_, n=3):
    """The world put back in steps: each layer shown is a step darker (a colour is never set from the code)."""
    return [group("%s%d" % (id_, i), at(full=0), bg="#04060c(0.28)", visible=False) for i in range(n)]


def title(id_, top, w=900):
    """Whose moment it is, over the words in the title face."""
    return group(id_, at(top=top, w=w, h=104),
                 *framed(id_ + "Face", 0, 8, 84, "Face_Mage"),
                 label(id_ + "Who", at(104, 6, w - 110, 26), 20, GOLD),
                 group(id_ + "Word", at(104, 34, 300, 56), bg=tex("Big_PickACard")),
                 visible=False, piece=True)


PICK_W, PICK_H, PICK_GAP, PICK_TOP, PIC = 300, 462, 44, 226, 276


def pick_left(i, n, w=PICK_W, gap=PICK_GAP):
    return (W - (n * w + (n - 1) * gap)) // 2 + i * (w + gap)


def pick():
    cards = []
    for i in range(PICKS):
        c = "RpgC%d" % i
        cards.append(group(c, at(pick_left(i, PICKS), PICK_TOP, PICK_W, PICK_H),
                           sliced(c + "Plate", "Slab", 0, 0, PICK_W, PICK_H),
                           sliced(c + "On", "SlabGold", 0, 0, PICK_W, PICK_H, visible=False),
                           flat(c + "Pic", "Art_TwinFlame", 12, 12, PIC, PIC),
                           sliced(c + "Lip", "Lip", 11, 11, PIC + 2, PIC + 2),
                           group(c + "Tag", at(PICK_W - 86, 22, 64, 28), sliced(c + "TagPlate", "Pill", 0, 0, 64, 28), label(c + "TagText", at(0, 0, 64, 27), 17, GREEN, "", "Center"), visible=False),
                           *[group("%sP%d" % (c, k), at(PICK_W // 2 - 8 + 28 * (k - 1), PIC + 5, 16, 16), bg=tex("PipOff")) for k in range(3)],
                           group(c + "Word", at(20, 312, 260, 36), bg=tex("Word_Strike"), visible=False),
                           label(c + "Title", at(8, 308, PICK_W - 16, 40), 28, NUM, "", "Center", visible=False),
                           label(c + "L0", at(10, 348, PICK_W - 20, 25), 18, INK, "", "Center"),
                           label(c + "L1", at(10, 372, PICK_W - 20, 25), 18, INK, "", "Center"),
                           sliced(c + "Row", "Row", 12, 406, PICK_W - 24, 44),
                           flat(c + "Of", "Mini_Fireball", 16, 409, 38, 38),
                           label(c + "OfText", at(64, 406, PICK_W - 82, 43), 18, DIM),
                           group(c + "Key", at(-12, -12, 40, 40), bg=tex("Key_%d" % (i + 1))),
                           visible=False, piece=True))
    held = []
    for i in range(HELD):
        h = "RpgH%d" % i
        held.append(group(h, at(118 + 54 * i, 0, 44, 60), flat(h + "Pic", "Mini_Fireball", 2, 0, 40, 40),
                          label(h + "N", at(0, 41, 44, 20), 16, GOLD, "", "Center"), visible=False))
    rows = []
    for i in range(RULES):
        r = "RpgRule%d" % i
        rows.append(group(r, at(24, 60 + 58 * i, 900, 52), sliced(r + "On", "RowOn", 0, 0, 900, 52, visible=False),
                          group(r + "Pip", at(14, 18, 16, 16), bg=tex("PipOff")), label(r + "L0", at(48, 2, 840, 25), 18, INK), label(r + "L1", at(48, 25, 840, 25), 18, INK), visible=False))
    return group("RpgPick", at(0, 0, right=0, bottom=0), *dims("RpgDim"),
                 title("RpgPickHead", 92),
                 *cards,
                 group("RpgSkip", at(top=732, w=360, h=52), sliced("RpgSkipPlate", "Slab", 0, 0, 360, 52), sliced("RpgSkipOn", "SlabGold", 0, 0, 360, 52, visible=False),
                       group("RpgSkipKey", at(10, 11, 30, 30), bg=tex("Key_4")), label("RpgSkipText", at(52, 0, 298, 51), 18, INK), visible=False, piece=True),
                 group("RpgRules", at(top=558, w=948, h=244), sliced("RpgRulesPlate", "Slab", 0, 0, 948, 244), label("RpgRulesName", at(24, 14, 640, 36), 24, NUM),
                       label("RpgRulesHint", at(660, 16, 264, 32), 16, DIM, "", "End", shade=None), *rows, visible=False, piece=True),
                 label("RpgPickHelp", at(top=800, w=1100, h=30), 18, DIM, "", "Center", visible=False),
                 group("RpgHeld", at(top=852, w=560, h=64), label("RpgHeldWord", at(0, 8, 110, 26), 18, DIM), *held, visible=False, piece=True),
                 visible=False)


# ---------------------------------------------------------------------------------------------- the pick of an evolution
SPELL_W, SPELL_H, SPELL_GAP, SPELL_TOP = 172, 226, 26, 372
FORM_W, FORM_H, FORM_GAP, FORM_TOP, FORM_PIC = 324, 546, 52, 214, 300


def evolve():
    """The run's big moment, in two steps: which spell, then what it becomes. A wheel of light turns behind both."""
    sheet = KIT["Halo"]["sheet"]
    spells = []
    for i in range(SPELLS):
        s = "RpgV%d" % i
        spells.append(group(s, at(pick_left(i, SPELLS, SPELL_W, SPELL_GAP), SPELL_TOP, SPELL_W, SPELL_H),
                            sliced(s + "Plate", "Slab", 0, 0, SPELL_W, SPELL_H), sliced(s + "On", "SlabGold", 0, 0, SPELL_W, SPELL_H, visible=False),
                            flat(s + "Pic", "Skill_Fireball", 13, 13, 146, 146),
                            group(s + "Veil", at(12, 12, 148, 148), bg="#06090f(0.62)", visible=False),
                            label(s + "Name", at(2, 166, SPELL_W - 4, 26), 18, INK, "", "Center"),
                            label(s + "Note", at(2, 192, SPELL_W - 4, 24), 16, DIM, "", "Center", shade=None),
                            flat(s + "Seal", "Seal", SPELL_W - 46, 118, 48, 48, visible=False),
                            group(s + "Key", at(-12, -12, 36, 36), bg=tex("Key_%d" % (i + 1))), visible=False, piece=True))
    forms = []
    for i in range(FORMS):
        f = "RpgB%d" % i
        forms.append(group(f, at(pick_left(i, FORMS, FORM_W, FORM_GAP), FORM_TOP, FORM_W, FORM_H),
                           sliced(f + "Plate", "Slab", 0, 0, FORM_W, FORM_H), sliced(f + "On", "SlabGold", 0, 0, FORM_W, FORM_H, visible=False),
                           sliced(f + "Head", "Head", 3, 3, FORM_W - 6, 68),
                           flat(f + "From", "Mini_Fireball", 40, 11, 52, 52), sliced(f + "FromLip", "Lip", 39, 10, 54, 54),
                           label(f + "FromText", at(104, 10, 214, 28), 18, INK), label(f + "Becomes", at(104, 36, 150, 26), 17, GOLD, "becomes", shade=None),
                           flat(f + "Arrow", "ArrowDown", 184, 42, 36, 24),
                           flat(f + "Pic", "Art_Meteor", 12, 80, FORM_PIC, FORM_PIC), sliced(f + "Lip", "Lip", 11, 79, FORM_PIC + 2, FORM_PIC + 2),
                           group(f + "Word", at(20, 392, 280, 48), bg=tex("Word_Strike"), visible=False),
                           label(f + "Title", at(8, 390, FORM_W - 16, 48), 32, NUM, "", "Center", visible=False),
                           label(f + "L0", at(8, 446, FORM_W - 16, 28), 19, INK, "", "Center"), label(f + "L1", at(8, 473, FORM_W - 16, 28), 19, INK, "", "Center"),
                           label(f + "Foot", at(8, 508, FORM_W - 16, 24), 16, DIM, "", "Center", shade=None),
                           group(f + "Key", at(-14, -14, 44, 44), bg=tex("Key_%d" % (i + 1))), visible=False, piece=True))
    halo = El("Sprite", "RpgHalo", at(W // 2 - 520, 480 - 520, 1040, 1040), ['TexturePath: %s;' % tex("Halo"), "Frame: (Width: %d, Height: %d, PerRow: %d, Count: %d);" % tuple(sheet),
                                                                              "FramesPerSecond: 12;", "Visible: false;"])
    return group("RpgEvo", at(0, 0, right=0, bottom=0), *dims("RpgEdim"), halo, title("RpgEvoHead", 76), *spells, *forms,
                 group("RpgEvoWait", at(top=800, w=360, h=52), sliced("RpgEvoWaitPlate", "Slab", 0, 0, 360, 52), sliced("RpgEvoWaitOn", "SlabGold", 0, 0, 360, 52, visible=False),
                       group("RpgEvoWaitKey", at(10, 11, 30, 30), bg=tex("Key_7")), label("RpgEvoWaitText", at(52, 0, 298, 51), 18, INK), visible=False, piece=True),
                 label("RpgEvoHelp", at(top=866, w=1100, h=30), 18, DIM, "", "Center", visible=False),
                 # the picture that flies from the spell to its form as the evolution is taken
                 group("RpgEvoFly", at(860, 440, 200, 200), bg=tex("Skill_Fireball"), visible=False),
                 visible=False)


# ---------------------------------------------------------------------------------------------------- the party's sheet
SHEET_W, SHEET_H, SHEET_GAP, SHEET_TOP = 440, 900, 20, 96


def sheet():
    cols = []
    for i in range(PARTY_ROWS):
        s = "RpgS%d" % i
        body = [sliced(s + "Plate", "Slab", 0, 0, SHEET_W, SHEET_H), sliced(s + "On", "SlabGold", 0, 0, SHEET_W, SHEET_H, visible=False),
                sliced(s + "Head", "Head", 3, 3, SHEET_W - 6, 104),
                *framed(s + "Face", 14, 14, 82, "Face_Mage"),
                label(s + "Name", at(112, 10, 200, 34), 26, INK), label(s + "Role", at(112, 40, 300, 22), 16, DIM, shade=None),
                track(s + "Hp", "Hp", 112, 68, 206), label(s + "HpText", at(326, 62, 104, 26), 18, INK), track(s + "Mp", "Mp", 112, 87, 206), label(s + "MpText", at(326, 82, 104, 22), 16, BLUE, shade=None),
                label(s + "SpellsWord", at(18, 114, 300, 24), 16, GOLD, "SPELLS", shade=None)]
        for j in range(SHEET_SPELLS):
            r = "%sA%d" % (s, j)
            body.append(group(r, at(14, 140 + 58 * j, SHEET_W - 28, 54), sliced(r + "Row", "Row", 0, 0, SHEET_W - 28, 54), flat(r + "Pic", "Skill_Fireball", 4, 4, 46, 46),
                              label(r + "Name", at(62, 0, 340, 53), 19, INK), label(r + "Form", at(62, 3, 290, 26), 19, NUM, visible=False), label(r + "Was", at(62, 27, 250, 24), 16, DIM, shade=None, visible=False),
                              flat(r + "Base", "Mini_Fireball", SHEET_W - 28 - 44, 8, 38, 38, visible=False), visible=False))
        body.append(label(s + "CardsWord", at(18, 492, 300, 24), 16, GOLD, "CARDS", shade=None))
        for j in range(SHEET_CARDS):
            r = "%sK%d" % (s, j)
            body.append(group(r, at(14 + 208 * (j % 2), 518 + 52 * (j // 2), 204, 48), sliced(r + "Row", "Row", 0, 0, 204, 48), flat(r + "Pic", "Mini_Fireball", 4, 4, 40, 40),
                              label(r + "Name", at(50, 2, 152, 24), 16, INK), *[group("%sP%d" % (r, k), at(52 + 18 * k, 27, 14, 14), bg=tex("PipOff"), visible=False) for k in range(3)], visible=False))
        body.append(label(s + "CardsNone", at(18, 522, 400, 24), 16, DIM, "none yet", shade=None, visible=False))
        body.append(label(s + "GearWord", at(18, 734, 300, 24), 16, GOLD, "WEARS", shade=None))
        for j in range(SHEET_GEAR):
            r = "%sG%d" % (s, j)
            body.append(group(r, at(14, 760 + 44 * j, SHEET_W - 28, 40), flat(r + "Pic", "Mini_Guard", 4, 1, 38, 38), label(r + "Name", at(52, 0, 180, 39), 17, INK),
                              label(r + "Does", at(220, 0, 186, 39), 16, DIM, "", "End", shade=None), visible=False))
        cols.append(group(s, at(pick_left(i, 4, SHEET_W, SHEET_GAP), SHEET_TOP, SHEET_W, SHEET_H), *body, visible=False, piece=True))
    return group("RpgSheet", at(0, 0, right=0, bottom=0), *dims("RpgSdim"), group("RpgSheetWord", at(top=30, w=300, h=56), bg=tex("Big_TheBand")), *cols,
                 label("RpgSheetHelp", at(top=1012, w=1100, h=30), 18, DIM, "", "Center"), visible=False)


# ------------------------------------------------------------------------------------ the walk, and a station's choices
WALK_FACES, WALK_BAR = 40, 118


def walk():
    """Between fights the screen is nearly empty: where you are and what you are after in one line, the band's health as
    four small bars, and a key when there is something to do."""
    small = []
    for i in range(PARTY_ROWS):
        w = "RpgW%d" % i
        small.append(group(w, at(20 + 178 * i, 0, 170, 44), sliced(w + "Plate", "Pill", 0, 0, 170, 44), *framed(w + "Face", 2, 2, 40, "Face_Mage"),
                           label(w + "Hp", at(48, 0, 116, 26), 16, INK, "", shade=None), track(w + "Life", "WalkHp", 48, 27, WALK_BAR - 4), visible=False, piece=True))
    return group("RpgWalk", at(0, 0, right=0, bottom=0),
                 group("RpgPlace", at(top=22, w=900, h=70), group("RpgPlaceAll", at(0, 0, 900, 70), sliced("RpgPlacePlate", "Pill", 0, 0, 900, 70), label("RpgPlaceName", at(20, 5, 860, 34), 25, NUM, "", "Center"),
                       label("RpgPlaceGoal", at(20, 38, 860, 26), 18, INK, "", "Center"), piece=True), visible=False),
                 group("RpgSmall", at(left=0, bottom=18, w=760, h=44), *small),
                 group("RpgPrompt", at(top=770, w=560, h=52), group("RpgPromptAll", at(0, 0, 560, 52), sliced("RpgPromptPlate", "Slab", 0, 0, 560, 52), group("RpgPromptKey", at(10, 10, 32, 32), bg=tex("KeyF")),
                       label("RpgPromptText", at(54, 0, 490, 51), 20, INK), piece=True), visible=False))


STN_W, STN_ROW, STN_ROWS_AT = 590, 92, 128


def station():
    rows = []
    for i in range(STATIONS):
        r = "RpgT%d" % i
        rows.append(group(r, at(18, STN_ROWS_AT + (STN_ROW + 10) * i, STN_W - 36, STN_ROW),
                          sliced(r + "Row", "Row", 0, 0, STN_W - 36, STN_ROW), sliced(r + "On", "RowOn", 0, 0, STN_W - 36, STN_ROW, visible=False),
                          *framed(r, 46, 10, 72, "Skill_Potion"),
                          group(r + "Veil", at(47, 11, 70, 70), bg="#06090f(0.60)", visible=False),
                          group(r + "Key", at(8, 31, 30, 30), bg=tex("Key_%d" % (i + 1))),
                          label(r + "Name", at(134, 11, 300, 32), 22, INK), label(r + "Does", at(134, 44, 404, 26), 18, DIM, shade=None),
                          group(r + "Cost", at(STN_W - 36 - 108, 12, 96, 32), sliced(r + "CostPlate", "Pill", 0, 0, 96, 32), flat(r + "CostPic", "Coin", 8, 4, 24, 24),
                                label(r + "CostText", at(34, 0, 58, 31), 20, NUM), visible=False), visible=False))
    goods = []
    for k, g in enumerate(("Coin", "Food", "Flask")):
        goods += [flat("RpgGood%d" % k, g, 24 + 104 * k, 653, 28, 28), label("RpgGood%dN" % k, at(58 + 104 * k, 652, 62, 30), 20, INK)]
    return group("RpgStn", at(right=36, top=150, w=STN_W, h=696),
                 sliced("RpgStnPlate", "Slab", 0, 0, STN_W, 696), sliced("RpgStnHead", "Head", 3, 3, STN_W - 6, 108),
                 whole("RpgStnStud", "Stud", STN_W // 2 - 20, -3),
                 group("RpgStnWord", at(22, 14, 300, 56), bg=tex("Big_TheFire")), label("RpgStnSays", at(24, 70, STN_W - 48, 30), 18, INK),
                 *rows, rule("RpgStnRule", 18, 642, STN_W - 36), *goods, label("RpgStnLeave", at(330, 652, STN_W - 330 - 22, 30), 18, DIM, "", "End", shade=None),
                 visible=False, piece=True)


# ---------------------------------------------------------------------------------------- check 4 (kept from P2)
def plates():
    boxes = [group("RpgQ%d" % i, at(0, 0, 120, 24), label("RpgQ%dText" % i, at(6, 0, right=4, bottom=0), 16, "#ffffff"), bg="#101820(0.82)", visible=False) for i in range(7)]
    return group("RpgPlates", at(0, 0, right=0, bottom=0), *boxes)


# ------------------------------------------------------------- check 11: each construct the interface stands on
def check11():
    """A throwaway HUD: what the interface is built from, each tried once, with a note of plain text under it."""
    def note(i, x, y, text, w=260):
        return label("RpgXNote%d" % i, at(x, y, w, 22), 16, "#ffffff", text, bold=False)

    now = KIT["Pennant_NowFoe"]["face"]
    body = [group("RpgXBack", at(full=0), bg="#101820(0.86)"),
            label("RpgXTitle", at(16, 8, 800, 22), 17, GOLD, "check 11: what the interface is built from"),
            # 1. one 9-slice frame at three sizes
            sliced("RpgXFrameA", "Slab", 24, 50, 80, 80),
            sliced("RpgXFrameB", "SlabGold", 124, 50, 160, 60),
            sliced("RpgXFrameC", "Slab", 304, 50, 300, 120),
            note(1, 24, 180, "1  9-slices at 80x80, 160x60, 300x120: corners crisp, never stretched?", 640),
            # 2. a whole piece with its pad
            whole("RpgXWhole", "PipNew", 700, 70),
            note(2, 660, 124, "2  a whole piece", 150),
            # 3. a texture swapped from the Java
            group("RpgXSwap", at(840, 44, 72, 72), bg=tex("Skill_Strike")),
            note(3, 800, 124, "3  changes each second", 200),
            # 4. which file the client takes: Probe.png or Probe@2x.png
            group("RpgXProbe", at(24, 214, 96, 48), bg=tex("Probe")),
            note(4, 130, 226, "4  the file the client drew: 1x or 2x"),
            # 5. baked words
            group("RpgXWord", at(420, 208, *size("Word_Fireball")), bg=tex("Word_Fireball")),
            group("RpgXCaps", at(600, 208, *size("Big_Victory")), bg=tex("Big_Victory")),
            note(5, 420, 256, "5  words baked in the title face"),
            # 6. one of the game's own pictures of a creature, by AssetImage
            picture("RpgXPic", at(24, 290, 128, 128), visible=True),
            note(6, 24, 422, "6  the game's picture", 170),
            # 7. the same picture as a pennant lays it: the light behind, the picture, the cloth over it
            group("RpgXPen", at(200, 290, *size("Pennant_NowFoe")),
                  group("RpgXPenBack", at(full=0), bg=tex("PennantBack_NowFoe")),
                  picture("RpgXPenPic", at(now[0], now[1], now[2], now[2]), visible=True),
                  group("RpgXPenCloth", at(full=0), bg=tex("Pennant_NowFoe"))),
            note(7, 196, 422, "7  in a pennant", 130),
            # 8. does a Group cut what sticks out of it? The picture is 128 px in a 64 px box, its head in the box.
            group("RpgXCut", at(370, 300, 64, 64), picture("RpgXCutPic", at(-40, -6, 128, 128), visible=True), bg="#3a1414"),
            note(8, 340, 422, "8  a 64 px box: is it cut to it?", 250),
            # 9. the hero's mark and a plain mark, as the turn order would fall back to
            group("RpgXFace", at(610, 290, 128, 128), bg=tex("Face_Mage")),
            group("RpgXHat", at(750, 290, 128, 128), bg=tex("Hat_Mage_Cut")),
            group("RpgXMark", at(890, 330, 44, 44), bg=tex("Mark_Wolf")),
            note(9, 610, 422, "9  the Mage's mark, the hat, a plain mark", 340),
            label("RpgXLine", at(16, 452, 920, 22), 16, "#9fc4ff", "")]
    return group("RpgX", at(left=24, top=120, w=960, h=484), *body)


# ----------------------------------------------------------------------------------------------- what the Java must know
def span(lo, size_, near, far, length):
    if near is not None and length is not None:
        return lo + near, length
    if far is not None and length is not None:
        return lo + size_ - far - length, length
    if near is not None and far is not None:
        return lo + near, size_ - near - far
    if length is not None:
        return lo + (size_ - length) // 2, length
    if near is not None:
        return lo + near, size_ - near
    return (lo, size_ - far) if far is not None else (lo, size_)


def places(el, box, parent, out):
    """Every element's parent and its place in it, as the client lays an anchor out; in a row (Left) only what is given."""
    a = dict(el.anchor or [])
    x, y, w, h = box
    if "Full" in a:
        f = a["Full"]
        r = (x + f, y + f, w - 2 * f, h - 2 * f)
    else:
        px, pw = span(x, w, a.get("Left"), a.get("Right"), a.get("Width"))
        py, ph = span(y, h, a.get("Top"), a.get("Bottom"), a.get("Height"))
        r = (px, py, pw, ph)
    if el.id:
        assert el.id not in out, "the id %s is there twice" % el.id
        out[el.id] = [parent or "", r[0] - x, r[1] - y, r[2], r[3]]
    for k in el.kids:
        if el.layout == "Left":
            if k.id:                                    # (what only parts two others has no name)
                out[k.id] = [el.id, 0, dict(k.anchor or []).get("Top", 0), r[2], r[3]]
        else:
            places(k, r, el.id, out)


def pieces(el, out):
    if el.piece:
        out.append(el.id)
    for k in el.kids:
        pieces(k, out)


def letters():
    """How wide the game's letters are, in thousandths of the size they are set at: Nunito Sans Bold (OFL, the client's own
    face), and two in a hundred more, which is what the client's lines measured in his game (five labels, Dec 21)."""
    from PIL import ImageFont
    f = ImageFont.truetype("/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-Bold.ttf", 1000)
    return {ch: int(round(f.getlength(ch) * 1.02)) for ch in [chr(c) for c in range(32, 127)] + ["\u00b7", "\u00bb"]}


FILES = [("Rail.ui", rail, "The turn rail (top centre). It rolls: who acts stands at the left, large; then who acts next, in order; a tablet with the next round's number where the round turns; then those who have acted."),
         ("Party.ui", party, "The party's plates (bottom left): a face, a name, health (what was just lost drains behind it), mana, the Signature's charge in five pips, what is on it, and what is coming at it."),
         ("Foes.ui", foes, "The enemies' plates, down the right edge: a name, health, what is on it; the one acting or aimed at in gold."),
         ("Marks.ui", marks, "Over every living enemy while we choose: the move it has shown, its number, whom it is meant for, its health. A told blow burns, with its countdown and the pips that break it."),
         ("Pops.ui", pops, "A blow's number and its word, where it lands."),
         ("Ribbon.ui", ribbon, "The ribbon (top centre): the picture and name of the move being played, and its die."),
         ("Bar.ui", skillbar, "The skill bar (bottom centre): nine cells (1 to 5 skills, 6 the class power, 7 Guard, 8 the Signature, 9 a potion); one that cannot be used is dark and says why."),
         ("Card.ui", card, "The skill card (bottom right): the chosen skill's picture and name, what it does, and what to do now."),
         ("Pick.ui", pick, "The pick of a card: three large cards, a way past them, the whole rule one key away, and what the hero holds."),
         ("Evolve.ui", evolve, "The pick of an evolution: which spell, then what it becomes."),
         ("Sheet.ui", sheet, "The band's page: each hero's health, spells and forms, cards with ranks, and what it wears."),
         ("Walk.ui", walk, "On foot: the place and the goal in one line, four small bars, a key when there is something to do."),
         ("Station.ui", station, "A station's choices (the merchant, the forge, the fire), at the right, so that the place stays in sight."),
         ("Plates.ui", plates, "Check 4 only: seven boxes the Java places where the battle camera should show the seats. Shown by dev.fragment.rpg.world.Checks.PlateHud."),
         ("Check11.ui", check11, "Check 11 only: each construct the interface is built from, tried once. Shown by dev.fragment.rpg.world.Checks.ConstructHud.")]


def main():
    os.makedirs(OUT, exist_ok=True)
    known, blocks = {}, []
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".ui") and f not in [n for n, _m, _t in FILES]:
            os.remove(os.path.join(OUT, f))
    for name, make, about in FILES:
        el = make()
        places(el, (0, 0, W, H), None, known)
        pieces(el, blocks)
        text = "// %s\n// GENERATED by tools/hud_ui.py from rpg/kit.json: edit it there, never here.\n%s\n" % (about, el.text())
        assert all(ord(c) < 128 for c in text), name
        assert "_" not in "".join(l for l in known if True), "an id with an underscore"
        with open(os.path.join(OUT, name), "w", encoding="ascii") as f:
            f.write(text)
    with open(os.path.join(RPG, "hud.json"), "w", encoding="utf-8") as f:
        f.write('{\n "about": "GENERATED by tools/hud_ui.py. places: an element, its parent, and its left, top, width and height in it, on a screen of 1920 by 1080. pieces: the things a screen is made of, none of which may lie over another. letters: how wide the game\'s letters are, in thousandths of their size.",\n "places": {\n')
        f.write(",\n".join('  %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in sorted(known.items())))
        f.write('\n },\n "pieces": %s,\n "letters": %s\n}\n' % (json.dumps(blocks), json.dumps(letters(), ensure_ascii=False)))
    print("wrote", len(FILES), "files,", len(known), "elements,", len(blocks), "pieces")


if __name__ == "__main__":
    main()
