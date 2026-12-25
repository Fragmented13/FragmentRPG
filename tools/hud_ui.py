"""Writes the interface as markup: assets/Common/UI/Custom/Hud/FragmentRPG/*.ui, and what the Java must know of it:
src/main/resources/rpg/hud.json (where every element lies on a screen of 1920 by 1080, and how wide the game's letters
are). Run it after changing a place or a size here; the Java sets texts, textures, visibility and anchors by the ids
written here, reads its places from hud.json (world/Places), and UiMarkupTest holds the two together.

Look 5 of the art pass (Dec 21, 2026): thin slate panels from design/render/thin5.py, gold for one thing at a time,
nothing over bodies but numbers and intent. One unit of the client's is the window's height over 1080, so on a screen
1440 px high it is a pixel and a third (measured in the game's own frames).

THE SIZE (Dec 25: "the ui is too big maybe like 30% smaller"). Every number here is in units of ours, of which the screen has
1920 / Z by 1080 / Z: tools/zoom.py has the one Z and says who turns ours into the client's. Here that is El.text, and nothing
else. A root may have a zoom of its own (the numbers over bodies, the great moments); what stands in it is laid on a screen of its own size.
No letter comes out smaller than zoom.LEAST. What must be a whole number of the client's units (a rim, a hair line) is asked for by zoom.units.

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
import math
import os

import zoom

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG")
RPG = os.path.join(HERE, "..", "src", "main", "resources", "rpg")
KIT = json.load(open(os.path.join(RPG, "kit.json")))
FALLBACK = "UI/Custom/Hud/FragmentRPG/Kit/%s.png"
W, H = (int(round(v)) for v in zoom.screen())                                  # the screen in units of ours (2743 by 1543)
HAIR = 1 / zoom.Z                                                              # one unit of the client's

INK, DIM, GOLD, NUM, DARK = "#f2ead6", "#a4aec0", "#e2ac4a", "#ffecbe", "#1c1408"
RED, BLUE, GREEN, SIG = "#ff7a66", "#7cc4ff", "#a6e88e", "#ffce60"
WRIT, SCRIPT, RUBRIC = "#3a1a14", "#5f3824", "#a02418"        # the road's own pages are paper (tools/way_ui.py has the same inks): a name, what is said, what is in red
BRIGHT, CALM = "#fbf6e8", "#ccd4e2"                        # what a move does; what explains it
SHADE = "#000000(0.6)"

PENNANTS, PARTY_ROWS, KEYS, FOES, SAY_LINES, WHY_LINES, MORE_LINES = 13, 4, 9, 9, 4, 5, 7
STATUSES, FOE_STATUSES, CHARGES, INTENTS, POPS = 4, 3, 5, 9, 8
PICKS, TABS, HELD, STATIONS, SAID, CHIPS, ROW_LINES, OTHER_LINES, BIG_SAYS = 3, 6, 8, 9, 5, 6, 4, 4, 4


# --------------------------------------------------------------------------------------------------- elements as they are
class El:
    """One element: what the file says of it, its place, and its children. LOOKS and PLACES are read off these."""

    def __init__(self, kind, id_, anchor, lines=(), kids=(), layout=None, piece=False):
        self.kind, self.id, self.anchor, self.lines, self.kids, self.layout, self.piece = kind, id_, anchor, list(lines), list(kids), layout, piece

    def text(self, indent=0, z=None):
        """What the file says of it: here ours become the client's units, by the zoom of its root."""
        z = z or zoom.of(self.id)
        pad = "  " * indent
        out = [pad + ("%s #%s {" % (self.kind, self.id) if self.id else self.kind + " {")]
        if self.anchor:
            out.append(pad + "  Anchor: (%s);" % ", ".join("%s: %d" % (k, zoom.out(v, z)) for k, v in self.anchor))
        if self.layout:
            out.append(pad + "  LayoutMode: %s;" % self.layout)
        out += [pad + "  " + (l(z) if callable(l) else l) for l in self.lines]
        for k in self.kids:
            out.append("")
            out.append(k.text(indent + 1, z))
        out.append(pad + "}")
        return "\n".join(out)


def size(name):
    return KIT[name]["w"], KIT[name]["h"]


def shown(name):
    """The units a frame of a strip is drawn at (its px are fewer: tools/atlas.py)."""
    return tuple(KIT[name]["show"])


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
            a.append((key, v))
    return a


def vis(visible):
    return [] if visible is None else ["Visible: %s;" % ("true" if visible else "false")]


def group(id_, anchor, *kids, bg=None, visible=None, layout=None, piece=False):
    """piece: one of the things a screen is made of, which no other such thing may lie over (tools/hud_proof.py)."""
    return El("Group", id_, anchor, (["Background: %s;" % bg] if bg else []) + vis(visible), kids, layout or ("Full" if kids else None), piece)


def label(id_, anchor, px, colour, text="", align=None, bold=True, upper=False, shade=SHADE, visible=None):
    """px: how large its letters are, in ours; the client is told zoom.type_ of it."""
    st = ["TextColor: %s" % colour]
    if shade:
        st.append("OutlineColor: %s" % shade)
    if bold:
        st.append("RenderBold: true")
    if upper:
        st.append("RenderUppercase: true")
    if align:
        st.append("HorizontalAlignment: %s" % align)
    st.append("VerticalAlignment: Center")
    return El("Label", id_, anchor, [lambda z: "Style: (FontSize: %d, %s);" % (zoom.type_(px, z), ", ".join(st)), 'Text: "%s";' % text] + vis(visible))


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


PAPER = 8                                                                      # a sheet's shadow lies so far round it


def paper(id_, kind, w, h):
    """A sheet of the road's paper: its side first, drawn out as far as the page is long (PageView.leaf), its head and its foot over the side's ends."""
    head, side, foot = (size("Paper%s_%s" % (part, kind))[1] for part in ("Head", "Side", "Foot"))
    return group(id_, at(-PAPER, -PAPER, w + 2 * PAPER, h + 2 * PAPER), group(id_ + "Side", at(0, head - 1, w + 2 * PAPER, h + 2 * PAPER - head - foot + 2), bg=tex("PaperSide_" + kind)),
                 group(id_ + "Head", at(0, 0, w + 2 * PAPER, head), bg=tex("PaperHead_" + kind)), group(id_ + "Foot", at(0, h + 2 * PAPER - foot, w + 2 * PAPER, foot), bg=tex("PaperFoot_" + kind)))


def flat(id_, name, left, top, w, h, visible=None):
    """A texture drawn at a size of our own choosing (a picture, a mark)."""
    return group(id_, at(left, top, w, h), bg=tex(name), visible=visible)


def track(id_, name, left, top, w, extras=(), visible=None, scar=False):
    """A bar: its sunk track, and inside it the fill (and what was lost, draining behind it, or what would be taken), a unit of the client's in.
    scar: a deep wound can take its end (Dec 22): the hatching as long as the whole bar, and over it the room that is left."""
    th = KIT["Track" + name]["h"]
    inside = (HAIR, HAIR, w - 2 * HAIR, th - 2 * HAIR)
    body = [flat(id_ + "Wound", "WoundHp", *inside, visible=False), group(id_ + "Room", at(*inside), bg=patch("FillRoom"), visible=False)] if scar else []
    body += [group(id_ + e, at(*inside), bg=patch({"Take": "FillTake", "Gain": "FillGain"}.get(e, "FillLost")), visible=False if e == "Gain" else None) for e in extras]
    body.append(group(id_, at(*inside), bg=patch("Fill" + name)))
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
    turn = group("RpgTurn", at(0, RAIL_TOP, 74, 62),
                 sliced("RpgTurnPlate", "SlabDim", 0, 0, 74, 62),
                 label("RpgTurnWord", at(6, 7, 62, 20), 16, DIM, "Round", "Center", shade=None),
                 label("RpgTurnNo", at(6, 27, 62, 28), 23, GOLD, "2", "Center"),
                 visible=False, piece=True)
    bar = sliced("RpgRailBar", "Rail", 150, 10, 400, 10, visible=False)
    tag = group("RpgRailTag", at(0, 126, 120, 32),
                sliced("RpgRailTagPlate", "SlabGold", 0, 0, 120, 32),
                label("RpgRailTagText", at(8, 0, 104, 31), 18, NUM, "", "Center"), visible=False, piece=True)
    return group("RpgRail", at(top=0, w=RAIL_W, h=RAIL_H), bar, box, *slots, turn, tag)


# -------------------------------------------------------------------------------------------------- the party's plates
PARTY_W, PARTY_H, PARTY_X, PLATE_W, PLATE_H, PLATE_PITCH, PARTY_FOOT = 620, 320, 16, 306, 70, 75, 12
PBAR_X, PBAR_W, PSTEP = 76, 124, 12


def party():
    """A plate each: a face, a name, and under it a line for health, large, and one for mana, small. Only health says how much it
    could be: what a move costs is read against the mana there is."""
    rows = []
    for i in range(PARTY_ROWS):
        p = "RpgP%d" % i
        sts = []
        for j in range(STATUSES):
            s = "%sSt%d" % (p, j)
            sts.append(group(s, at(PLATE_W + 4 + 31 * j, 3, 30, 30), group(s + "Pic", at(full=0), bg=tex("St_Burn")),            # (four of them; up to three are laid larger: BattleHud.partyStatuses)
                             label(s + "N", at(-14, 7, 44, 25), 21, NUM, "", "End", shade="#000000(0.95)"), visible=False))
        rows.append(group(p, at(PARTY_X, PARTY_H - PARTY_FOOT - PLATE_H - PLATE_PITCH * (PARTY_ROWS - 1 - i), PLATE_W, PLATE_H),
                          sliced(p + "Plate", "Slab", 0, 0, PLATE_W, PLATE_H),
                          sliced(p + "On", "SlabGold", 0, 0, PLATE_W, PLATE_H, visible=False),
                          group(p + "Face", at(7, 7, 56, 56), bg=tex("FaceS_Mage"), visible=False),
                          picture(p + "Pic", at(7, 7, 56, 56)),
                          sliced(p + "Lip", "Lip", 6, 6, 58, 58),
                          group(p + "NameRow", at(PBAR_X, 4, 146, 24), label(p + "Name", None, 19, INK), group(None, at(w=6, h=24)), label(p + "Kind", at(top=2), 16, DIM, shade=None, bold=False), layout="Left"),
                          *[group("%sC%d" % (p, j), at(PLATE_W - 12 - 14 * (CHARGES - j), 11, 12, 12), bg=tex("ChargeOff"), visible=False) for j in range(CHARGES)],
                          track(p + "Hp", "Hp", PBAR_X, 31, PBAR_W, extras=("Loss", "Gain"), scar=True),
                          track(p + "Mp", "Mp", PBAR_X, 52, PBAR_W),
                          group(p + "HpRow", at(PBAR_X + PBAR_W + 9, 25, 80, 24),
                                label(p + "HpNow", None, 21, INK),
                                label(p + "HpMax", at(top=2), 16, DIM, shade=None), layout="Left"),
                          label(p + "MpText", at(PBAR_X + PBAR_W + 9, 46, 72, 19), 16, BLUE, shade=None),
                          *sts,
                          group(p + "In", at(PLATE_W + 6, 38, 76, 30), sliced(p + "InPlate", "Pill", 0, 0, 76, 30), flat(p + "InPic", "Incoming", 6, 5, 20, 20),
                                label(p + "InText", at(28, 0, 44, 29), 21, RED, "", "Center"), visible=False),
                          group(p + "Eve", at(PLATE_W + 8, 15, 240, 40), sliced(p + "EvePlate", "Pill", 0, 0, 240, 40), flat(p + "EvePic", "Mini_Fireball", 4, 4, 32, 32),
                                label(p + "EveText", at(44, 0, 190, 39), 17, INK), visible=False),
                          visible=False, piece=True))
    return group("RpgParty", at(left=0, bottom=0, w=PARTY_W, h=PARTY_H), *rows)


# ------------------------------------------------------------------------------------------------------ the skill bar
BAR_W, BAR_H, BAR_PANEL, CELL, CELL_PITCH, CELL_GAP = 976, 206, (10, 42, 956, 154), 77, 100, 20
CELL_TOP = BAR_PANEL[1] + 16
SLOT = zoom.units(3)                                                           # how far the gold ring of the raised cell stands out round it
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
                           sliced(k + "Slot", "SlotOn", -SLOT, -SLOT, CELL + 2 * SLOT, CELL + 2 * SLOT, visible=False),
                           group(k + "Shadow", at(-round(sp * k0), -round(sp * k0), round((72 + 2 * sp) * k0), round((72 + 2 * sp) * k0)), bg=tex("CellShadow")),
                           group(k + "Pic", at(full=0), bg=tex("Skill_Lock")),
                           group(k + "Veil", at(full=0), bg=tex("CellVeil"), visible=False),
                           group(k + "Poor", at(0, -2, 76, 76), bg=tex("CellPoor"), visible=False), group(k + "Shut", at(0, -3, 76, 76), bg=tex("CellShut"), visible=False),
                           label(k + "Why", at(-10, 21, CELL + 20, 34), 20, INK, "", "Center", visible=False), label(k + "Lack", at(4, 26, CELL - 8, 36), 27, NUM, "", "Center", visible=False),
                           label(k + "Lv", at(0, 48, CELL, 26), 20, INK, "", "Center", visible=False),
                           group(k + "Evo", at((CELL - 96) // 2, (CELL - 96) // 2, 96, 96), bg=tex("CellEvolved"), visible=False),
                           *([group(k + "Blaze", at((CELL - 112) // 2, (CELL - 112) // 2, 112, 112), sprite(k + "BlazeStrip", "CellBlaze", 112, 112, 12), visible=False)] if i == SIGNATURE else []),
                           group(k + "Key", at(-9, -9, 28, 28), bg=tex("Key_%d" % (i + 1))),
                           group(k + "Tag", at(17, CELL - 15, 42, 24), sliced(k + "TagPlate", "Pill", 0, 0, 42, 24),
                                 label(k + "Cost", at(0, 0, 42, 23), 18, BLUE, "", "Center"), visible=False),
                           *plate, *pips,
                           piece=True))
        # a name has room for two lines: the forms' are longer than the moves' ("Change of Heart"); one long word ("Splinterfrost") is set smaller
        nw = CELL + 24
        names.append(group("RpgName%d" % i, at(cell_left(i) - 12, CELL_TOP + CELL + 12, nw, 44),
                           label("RpgN%d" % i, at(0, 11, nw, 22), 18, INK, "", "Center"), label("RpgM%d" % i, at(0, 19, nw, 22), 18, INK, "", "Center", visible=False),
                           label("RpgNs%d" % i, at(-8, 11, nw + 16, 22), 16, INK, "", "Center", visible=False)))
    # whose skills they are, over the bar's left end: their face in a ring, their name on their class's cloth
    tw, th = size("Tab_Mage")
    tab = group("RpgTab", at(20, BAR_PANEL[1] - th + 8, tw, th), bg=tex("Tab_Mage"), visible=False)
    face = group("RpgTabFace", at(20 + 7, BAR_PANEL[1] - th + 8 + 7, 48, 48), bg=tex("FaceR_Mage"), visible=False)
    name = label("RpgTabName", at(20 + 68, BAR_PANEL[1] - th + 8 + 9, tw - 98, 43), 24, NUM, "", visible=False)
    return group("RpgBar", at(bottom=0, w=BAR_W, h=BAR_H), tab, face, name, sliced("RpgBarPanel", "Slab", *BAR_PANEL), *cells, *names, visible=False)


# ----------------------------------------------------------------------------------------------------- the move's card
CARD_W, CARD_H, CARD_AT, MORE_LINE = 500, 640, (18, 340, 462, 284), 24
SAY_PX, WHY_PX, RUNS = 21, 17, 5


def runs(id_, left, top, w, h, px, colour, bold=True):
    """A line of text that may change its colour: words in a row (the client lays each after the last by its own measure, as
    it does a plate's 54/96), a space's width between them. The Java gives each its words and its colour; one that is not
    needed is empty, and stands after the others."""
    kids = []
    for i in range(RUNS):
        if i:
            kids.append(group(None, at(w=zoom.gap(px), h=h)))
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
RIBBON_W, RIBBON_H, RIBBON_TOP = 1240, 58, 104
DISH_X, DISH_Y = RIBBON_W // 2, 90                                              # the dish's middle in the ribbon's group: the middle of the screen, under the rail
DIE_BIG, DIE_LESS, DIE_ROW, ROW_DICE = 114, 52, 78, 5


def sprite(id_, name, w, h, fps):
    """A strip its client plays by itself, over and over. (It stands in a group, and the group is what is shown and hidden.)"""
    return El("Sprite", id_, at(0, 0, w, h), ["TexturePath: %s;" % tex(name), "Frame: (Width: %d, Height: %d, PerRow: %d, Count: %d);" % tuple(KIT[name]["sheet"]), "FramesPerSecond: %d;" % fps])


def stone(pre, i, x, y, side):
    """A die: in the air a strip that tumbles, one for each side's stone; then the stone as it lies, its number on it, and what a 1 does to it."""
    t = "%sThrow%d" % (pre, i)
    dw, dh = size("DieNoOurs_8")
    k = side / float(DIE_BIG)
    return group(t, at(x - side // 2, y - side // 2, side, side),
                 group(t + "Ours", at(0, 0, side, side), sprite(t + "OursStrip", "Tumble_Ours", side, side, 26), visible=False),
                 *([group(t + "Foe", at(0, 0, side, side), sprite(t + "FoeStrip", "Tumble_Foe", side, side, 26), visible=False)] if pre == "Rpg" else []),
                 group(t + "Stone", at(full=0), bg=tex("Die_Ours" if side > DIE_LESS else "DieS_OursDim"), visible=False),
                 group(t + "Crack", at(full=0), bg=tex("DieCrack"), visible=False),
                 *[group("%sD%d" % (t, k_), at(int(side / 2 - dw * k + dw * k * k_), int(side / 2 - dh * k / 2), int(dw * k), int(dh * k)), bg=tex("DieNoOurs_1"), visible=False) for k_ in range(2)],
                 visible=False)


def dish(pre, x, y):
    """What the die that counts falls into: a dish of slate, twenty notches in its rim, a white gate where a hit begins, a pointer where the die came down."""
    import math
    seg, gat, big, near = KIT["SegOurs_Lit7"]["w"], KIT["Gate_7"]["w"], KIT["Dish_Ours"]["w"], KIT["NotchOurs_7"]["w"]
    ring = []
    for f in range(1, 21):
        a = math.radians(126.0 + 288.0 * (f - 1) / 19.0)                          # (kit6.py SWEEP, RING_R)
        ring.append((big / 2 + 66.0 * math.cos(a), big / 2 + 66.0 * math.sin(a)))
    mid = lambda q, n: (int(round(q[0] - n / 2)), int(round(q[1] - n / 2)), n, n)
    return group(pre + "Dish", at(x - big // 2, y - big // 2, big, big), group(pre + "DishBack", at(full=0), bg=tex("Dish_Ours")),
                 group(pre + "Ring", at(full=0), *[group("%sRing%d" % (pre, f + 1), at(*mid(q, seg)), bg=tex("SegOurs_Shut%d" % (f + 1))) for f, q in enumerate(ring)]),
                 group(pre + "Gate", at(*mid(ring[9], gat)), bg=tex("Gate_10"), visible=False), group(pre + "Notch", at(*mid(ring[9], near)), bg=tex("NotchOurs_10"), visible=False), visible=False)


def needs(pre, x, y):
    return group(pre + "Needs", at(x - 48, y + 62, 96, 28), sliced(pre + "NeedsPlate", "Pill", 0, 0, 96, 28), label(pre + "NeedsText", at(0, 0, 96, 27), 18, NUM, "", "Center"), visible=False)


def ribbon():
    """The move that plays: a belt with its picture and its name, on the side of whoever makes it, and in the middle its die: a stone that tumbles into a dish
    of slate and stops on its number. A belt with no die stands alone in the middle, one line or two on it."""
    blaze, shine, shard = size("TwentyOurs_0")[0], shown("Shine_Ours")[0], size("Shatter_0")[0]
    round_ = lambda n: at(DISH_X - n // 2, DISH_Y - n // 2, n, n)
    row = [stone("Rpg", 2 + i, DISH_X, DISH_Y, DIE_ROW) for i in range(ROW_DICE)]
    return group("RpgRibbon", at(top=RIBBON_TOP, w=RIBBON_W, h=320),
                 group("RpgShineOurs", round_(shine), sprite("RpgShineOursStrip", "Shine_Ours", shine, shine, 14), visible=False),
                 group("RpgShineFoe", round_(shine), sprite("RpgShineFoeStrip", "Shine_Foe", shine, shine, 14), visible=False),
                 group("RpgBlaze", round_(blaze), bg=tex("TwentyOurs_0"), visible=False),
                 group("RpgRibbonAll", at(0, DISH_Y - RIBBON_H // 2, RIBBON_W, RIBBON_H),
                       sliced("RpgRibbonPlate", "Slab", 0, 0, RIBBON_W, RIBBON_H), sliced("RpgRibbonFoe", "SlabFoe", 0, 0, RIBBON_W, RIBBON_H, visible=False), sliced("RpgRibbonGold", "SlabGold", 0, 0, RIBBON_W, RIBBON_H, visible=False),
                       *framed("RpgRibbon", 6, 6, 46, "Mini_Fireball"),
                       label("RpgRibbonText", at(66, 5, RIBBON_W - 82, 46), 28, NUM),
                       label("RpgRibbonName", at(66, 4, RIBBON_W - 82, 27), 22, NUM, visible=False),
                       label("RpgRibbonDie", at(66, 29, RIBBON_W - 82, 24), 18, INK, visible=False),
                       group("RpgRibbonWord", at(66, 9, 260, 40), bg=tex("Word_Strike"), visible=False),
                       piece=True),
                 group("RpgThrow", at(0, 0, RIBBON_W, 320),
                       stone("Rpg", 1, DISH_X + 104, DISH_Y, DIE_LESS), dish("Rpg", DISH_X, DISH_Y), stone("Rpg", 0, DISH_X, DISH_Y, DIE_BIG), *row,
                       group("RpgShard", round_(shard), bg=tex("Shatter_0"), visible=False), needs("Rpg", DISH_X, DISH_Y), visible=False),
                 group("RpgRibbonBig", at(200, 0, *size("Big_Victory")), bg=tex("Big_Victory"), visible=False),
                 visible=False)


# ------------------------------------------------------------------------------------------------- the great moments
HALO = 900                                                                      # the wheel of light behind a card
MW, MH = (int(round(v)) for v in zoom.screen(zoom.of("RpgMoment")))             # the screen they are laid on, in units of their own zoom
MOMENT_TOP, MOMENT_X, MOMENT_Y, RAYS, MOTES_AT = 92, MW // 2, 230, 620, (330, 60)          # the crest's top, its light's middle, how wide that is, how far from the middle the sparks begin and how high
FOE_STRIP, FOE_EMBERS, TOLD_PX = (MH - 120, 62), MH - 444, 36                   # a boss's crest stands at the picture's foot, so that he is seen over it: the strip under it (its top, how high), the top of its embers, how large what is told of an enemy is


def moment():
    """A victory, a defeat, a level, a new land: the world's corners go dark, a band of dark opens across the upper third with a thread of light along each edge, and
    the moment's crest falls into it. Behind it a wheel of light turns; beside it sparks rise, or ash comes down. All of it is gone again in two seconds and a half."""
    cw, ch = size("Crest_Victory")
    blaze, shard = size("TwentyOurs_0")[0], size("Shatter_0")[0]
    mw, mh = shown("Motes_Gold")
    round_ = lambda n: at(MOMENT_X - n // 2, MOMENT_Y - n // 2, n, n)
    motes = []
    for k in ("Gold", "Ash", "Ember"):
        x, y = MOTES_AT if k != "Ember" else (MOTES_AT[0], FOE_EMBERS)
        motes.append(group("RpgMotes" + k, at(MOMENT_X - x - mw, y, 2 * (x + mw), mh),
                           *[group("RpgMotes%s%d" % (k, j), at(j * (2 * x + mw), 0, mw, mh), sprite("RpgMotes%s%dStrip" % (k, j), "Motes_" + k, mw, mh, 12)) for j in range(2)], visible=False))
    return group("RpgMoment", at(0, 0, right=0, bottom=0), group("RpgMomentVeil", at(full=0), bg=tex("VeilGold_2")),
                 group("RpgMomentAll", at(top=0, w=MW, h=MH),
                       *[group("RpgRays" + k, round_(RAYS), sprite("RpgRays%sStrip" % k, "Rays_" + k, RAYS, RAYS, 14), visible=False) for k in ("Gold", "Plum", "Pale", "Blood")],
                       *motes,
                       group("RpgMomentBlaze", round_(int(blaze * 1.7)), bg=tex("TwentyOurs_0"), visible=False),
                       group("RpgCrest", at((MW - cw) // 2, MOMENT_TOP, cw, ch), bg=tex("Crest_Victory")),
                       *[group("RpgCrestD%d" % k, at(MW // 2 - 42 + 42 * k, 100, 42, 52), bg=tex("DieNoOurs_1"), visible=False) for k in range(2)],
                       group("RpgMomentShard", round_(int(shard * 1.9)), bg=tex("Shatter_0"), visible=False),
                       label("RpgMomentLine", at((MW - 1200) // 2, MOMENT_TOP + ch - 26, 1200, 42), 30, INK, "", "Center"),
                       # what is told of a boss as he comes in: on a strip of the enemies' own red, as wide as its words (Moment.java)
                       sliced("RpgMomentStrip", "SlabFoe", (MW - 800) // 2, FOE_STRIP[0], 800, FOE_STRIP[1], visible=False),
                       runs("RpgMomentSay", (MW - 740) // 2, FOE_STRIP[0] + 6, 740, FOE_STRIP[1] - 14, TOLD_PX, BRIGHT)),
                 visible=False)


# --------------------------------------------------------------------------------------------- what a scene tells of an enemy
TITLE_W, TITLE_H, TITLE_TOP, TITLE_LINE, TITLE_LINES = 1240, 276, 62, 44, 2       # the place it has at the screen's foot, how far under that place's top its plate begins, a line of its sentence, how many
CARD_PAD, CARD_LEFT, WORDS_AT, MEDAL_AT = 8, 150, (162, 68), (-64, -59)            # (design/render/foe6.py) the plate's own room; where the plate begins; in it its words and its medal


def title():
    """An enemy's own card (Title.java): its head in a ring before the red pennant it has in the turn rail, its name cut in bone, and under that what it does and, in gold, what to
    do about it, a line each. It stands where the skill bar stands in a fight. The plate is two pictures: the right one lies over the left, so far along as the words need."""
    (cw, ch), (mw, mh), (nw, nh) = size("FoeCardL"), size("Foe_Zombie"), size("Name_Zombie")
    x, y = CARD_LEFT, TITLE_TOP
    return group("RpgTitle", at(bottom=0, w=TITLE_W, h=TITLE_H),
                 group("RpgTitleAll", at(0, 0, TITLE_W, TITLE_H),
                       group("RpgTitleShade", at(x - 30, y - 22, 1000, ch + 32), bg=patch("FoeShade")),
                       group("RpgTitleLeft", at(x - CARD_PAD, y - CARD_PAD, cw, ch), bg=tex("FoeCardL")),
                       group("RpgTitleRight", at(x + 940 - cw + CARD_PAD, y - CARD_PAD, cw, ch), bg=tex("FoeCardR")),
                       group("RpgTitleName", at(x + WORDS_AT[0], y + 7, nw, nh), bg=tex("Name_Zombie")),
                       label("RpgTitleNamed", at(x + WORDS_AT[0], y + 10, 640, 50), 36, INK, visible=False),
                       *[runs("RpgTitleS%d" % i, x + WORDS_AT[0], y + WORDS_AT[1] + TITLE_LINE * i, 740, TITLE_LINE, TOLD_PX, BRIGHT) for i in range(TITLE_LINES)],
                       group("RpgTitleFace", at(x + MEDAL_AT[0], y + MEDAL_AT[1], mw, mh), bg=tex("Foe_Zombie")), piece=True),
                 visible=False)


# ----------------------------------------------------------------------------------------------- the enemies' plates
FOES_W, FOES_H, FOES_TOP, FOE_W, FOE_H, FOE_PITCH, FOE_RIGHT = 520, 640, 10, 330, 54, 60, 16
# a boss's own block, at the head of the column: his head in its ring, his plate behind it, on it his name, his bar and what builds up in him
BOSS_W, BOSS_H, BOSS_HEAD, BOSS_PLATE, BOSS_IN, BOSS_BAR, BOSS_PIPS, BOSS_OMEN = 484, 146, 150, (84, 38, 392, 104), 150, (152, 80, 300, 24), 5, (96, 146, 380, 40)


def boss():
    b, (px, py, pw, ph), (bx, by, bw, bh) = "RpgBoss", BOSS_PLATE, BOSS_BAR
    fire = shown("BossFire")
    pad = KIT["BossPlate_Great"]["pad"]
    pw0, ph0 = size("BossPlate_Great")
    nw, nh = size("BossNotch")
    sts = []
    for k in range(STATUSES):
        t = "%sSt%d" % (b, k)
        sts.append(group(t, at(bx + bw - 35 * (k + 1), by + bh + 2, 32, 32), group(t + "Pic", at(full=0), bg=tex("St_Burn")), label(t + "N", at(-8, 10, 43, 25), 21, NUM, "", "End", shade="#000000(0.95)"), visible=False))
    ox, oy, ow, oh = BOSS_OMEN
    omen = group(b + "Omen", at(ox, oy, ow, oh), sliced(b + "OmenPlate", "PillWarn", 0, 0, ow, oh), flat(b + "OmenPic", "Mini_Burst", 5, 5, 30, 30), label(b + "OmenName", at(42, 0, 150, oh - 1), 20, NUM),
                 *[group("%sBrace%d" % (b, k), at(150 + 17 * k, (oh - 14) // 2, 14, 14), bg=tex("Brace"), visible=False) for k in range(6)],
                 label(b + "OmenWhen", at(200, 0, 96, oh - 1), 18, SIG, "", "End"), visible=False)
    return group(b, at(FOES_W - 12 - BOSS_W, 0, BOSS_W, BOSS_H),
                 group(b + "Fire", at(px - 4, py - fire[1] + 5, fire[0], fire[1]), sprite(b + "FireStrip", "BossFire", fire[0], fire[1], 12), visible=False),
                 group(b + "Plate", at(px - pad, py - pad, pw0, ph0), bg=tex("BossPlate_Great")),
                 sliced(b + "On", "SlotOn", px - 3, py - 3, pw + 6, ph + 6, visible=False),
                 group(b + "Word", at(BOSS_IN + 2, py + 5, 240, 36), bg=tex("Word_TrorkChieftain"), visible=False), label(b + "Title", at(BOSS_IN + 2, py + 5, 240, 36), 26, NUM, visible=False),
                 label(b + "HpNow", at(bx + bw - 92, py + 9, 92, 32), 26, INK, "", "End"),
                 group(b + "HpBack", at(bx, by, bw, bh), group(b + "HpLoss", at(2 * HAIR, 2 * HAIR, bw - 4 * HAIR, bh - 4 * HAIR), bg=patch("FillBossLost")), group(b + "Hp", at(2 * HAIR, 2 * HAIR, bw - 4 * HAIR, bh - 4 * HAIR), bg=patch("FillBoss")), bg=patch("TrackBoss")),
                 *[group("%sNotch%d" % (b, k), at(bx + bw // 2 - nw // 2, by + bh // 2 - nh // 2, nw, nh), bg=tex("BossNotch"), visible=False) for k in range(2)],
                 *[group("%sPip%d" % (b, k), at(bx + 28 * k, by + bh + 5, 26, 26), bg=tex("BossBloat_Off"), visible=False) for k in range(BOSS_PIPS)],
                 label(b + "Trick", at(bx + 2, by + bh + 4, 230, 28), 18, GOLD, visible=False), *sts,
                 flat(b + "Good", "Good", bx + bw - 124, py + 14, 24, 24, visible=False), flat(b + "Bad", "Bad", bx + bw - 124, py + 14, 24, 24, visible=False),
                 group(b + "Head", at(0, 0, BOSS_HEAD, BOSS_HEAD), bg=tex("Boss_TrorkChieftain")), omen, visible=False, piece=True)


def foes():
    """A row each: a name, its health as a number and a bar, and at the row's right end what is on it. The Java shortens the bar and
    moves the number to make room for them, so that a row with nothing on it has no hole. A creature with a trick says it in a word
    under its bar, and its row is as much taller (Dec 22)."""
    plates = []
    for j in range(FOES):
        f = "RpgF%d" % j
        sts = []
        for k in range(FOE_STATUSES):
            s = "%sSt%d" % (f, k)
            sts.append(group(s, at(FOE_W - 12 - 38 * (k + 1) + 3, 9, 35, 35), group(s + "Pic", at(full=0), bg=tex("St_Burn")), label(s + "N", at(-8, 12, 45, 26), 22, NUM, "", "End", shade="#000000(0.95)"), visible=False))
        plates.append(group(f, at(FOES_W - FOE_RIGHT - FOE_W, 6 + FOE_PITCH * j, FOE_W, FOE_H),
                            sliced(f + "Plate", "SlabFoe", 0, 0, FOE_W, FOE_H),
                            sliced(f + "On", "SlabFoeOn", 0, 0, FOE_W, FOE_H, visible=False),
                            flat(f + "Good", "Good", 11, 9, 18, 18, visible=False), flat(f + "Bad", "Bad", 11, 9, 18, 18, visible=False),
                            label(f + "Name", at(14, 5, 210, 26), 19, INK),
                            label(f + "HpNow", at(FOE_W - 78, 5, 64, 27), 21, INK, "", "End"),
                            track(f + "Hp", "FoeHp", 14, 35, FOE_W - 28, extras=("Loss",)),
                            label(f + "Trick", at(14, 46, FOE_W - 28, 22), 17, GOLD, visible=False),
                            *sts, visible=False, piece=True))
    # in the top right corner, beside the rail: under it the column lay over the head of whoever stands at the far end
    return group("RpgFoes", at(right=0, top=FOES_TOP, w=FOES_W, h=FOES_H), boss(), *plates)


# --------------------------------------------------------------------- over the bodies: what each enemy means to do
MARK_W, MARK_H = 164, 62                                                        # (a told blow's plate, its fire and its fuse stand out round this; the forecast hangs under it)


def marks():
    """Over every living enemy while we choose: the move it has shown as a picture, what it does as a number, whom it is
    meant for, and its health as a thin bar, whose pale end is what a full hit of the raised move takes. A told blow burns: a plate of glowing iron with
    fire on its edge, a disc with the turns until it falls, a shield for each hit that breaks it. Under the mark of an enemy the raised move can hit, what that
    move would do to it: the number the die has to show, and what the blow takes, a skull if it falls; round it four gold corners. One it cannot reach is in shade."""
    out = []
    fw, fh = shown("ToldFire")
    tw, th = size("ToldPlate")
    cw, ch = size("Forecast")
    for i in range(INTENTS):
        m = "RpgI%d" % i
        cast = group(m + "Cast", at((MARK_W - cw) // 2, MARK_H - 2, cw, ch), group(m + "CastBack", at(full=0), bg=tex("Forecast")),
                     group(m + "CastDie", at(8, 3, 28, 28), bg=tex("DieS_OursDim")), label(m + "CastNeed", at(38, 2, 44, 31), 22, NUM, ""),
                     flat(m + "CastUp", "Good", -5, -7, 22, 22, visible=False), flat(m + "CastDown", "Bad", -5, -7, 22, 22, visible=False),
                     group(m + "CastEl", at(88, 5, 24, 24), bg=tex("El_Fire")), label(m + "CastBlow", at(114, 2, 46, 31), 23, INK, ""),
                     flat(m + "Fell", "Fell", cw - 20, -8, 28, 28, visible=False), visible=False)
        out.append(group(m, at(200 + 210 * (i % 5), 260 + 160 * (i // 5), MARK_W, MARK_H), cast,
                         group(m + "Fire", at((MARK_W - fw) // 2, 6 - fh, fw, fh), sprite(m + "FireStrip", "ToldFire", fw, fh, 12), visible=False),
                         sliced(m + "Plate", "Pill", 0, 0, MARK_W, 52),
                         group(m + "Warn", at((MARK_W - tw) // 2, -6, tw, th), bg=tex("ToldPlate"), visible=False),
                         flat(m + "Pic", "Mini_Bite", 5, 5, 42, 42),
                         label(m + "Num", at(50, 0, 66, 51), 32, INK, "", "Center"),
                         group(m + "At", at(MARK_W - 47, 6, 40, 40), bg=tex("FaceR_Mage")),
                         track(m + "Hp", "MarkHp", 3, 54, MARK_W - 6, extras=("Take",)),
                         *[group("%sB%d" % (m, k), at(26 + 28 * k, -21, 26, 26), bg=tex("WardPip_On"), visible=False) for k in range(4)],
                         group(m + "Aim", at(-7, -7, *size("MarkAim")), bg=tex("MarkAim"), visible=False), group(m + "AimTold", at((MARK_W - size("MarkAimTold")[0]) // 2, -13, *size("MarkAimTold")), bg=tex("MarkAimTold"), visible=False),
                         sliced(m + "Far", "Shade", 0, 0, MARK_W, MARK_H, visible=False), group(m + "Count", at(-62, -8, 62, 62), bg=tex("Fuse_1"), visible=False),
                         visible=False, piece=True))
    pw, ph = shown("Turn_Ours")
    out.append(group("RpgMine", at(400, 400, pw, ph), sprite("RpgMineStrip", "Turn_Ours", pw, ph, 12), visible=False))        # over whoever has the turn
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
    pw, ph = (int(round(v)) for v in zoom.screen(zoom.of("RpgPops")))
    return group("RpgPops", at(top=0, w=pw, h=ph), *out)


# ------------------------------------------------------------------------------------------- a page: the picks between fights
def dims(id_):
    """What a page puts over the world: a warm dark, lighter in the middle, near black in the corners."""
    return group(id_, at(full=0), bg=tex("Dusk"), visible=False)


PAGE_H, PAGE_TOP = 1110, (H - 1110) // 2                                        # a page in the middle is laid on a sheet so high, which hangs so far under the screen's upper edge
BOARD_PAD, CLASSES = 10, ("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Band")
BIG_W, BIG_H, BIG_GAP, BIG_TOP, BIG_M, BIG_SAY, BIG_WHY, BIG_LINES = 440, 700, 46, 190, 34, 23, 20, 6
SIGHT, FIGURE, SASH_AT, STEP_SIDE = (24, 24, 392, 246), (60, -36, 320), (-14, 236), 34      # a card's window, the figure that stands out of it (left, top, side), its name's cloth
TAB_W, TAB_H, TAB_PITCH, TAB_TOP = 132, 116, 144, 156


def spread(i, n, w, gap):
    return (W - (n * w + (n - 1) * gap)) // 2 + i * (w + gap)


def whose(id_, top):
    """Whose moment it is, small, over what is asked, in the title face; the portrait before them. The Java sets the three in the middle."""
    return group(id_, at((W - 700) // 2, top, 700, 92),
                 *framed(id_, 0, 2, 88, "Face_Mage"),
                 label(id_ + "Who", at(108, 4, 590, 26), 20, GOLD),
                 group(id_ + "Word", at(108, 32, 300, 56), bg=tex("Big_PickACard"), visible=False),
                 label(id_ + "Title", at(108, 34, 590, 50), 40, NUM, visible=False),
                 visible=False, piece=True)


def big(i):
    """A card of a pick. Its frame says whose it is (the enamel, the cloth its name is on: the class's own colour) and how far it has come (the metal); its figure stands
    in a window of light and out over its edge; under the name a stone for each step, what it does in one bright sentence, what explains it calm under that; at its
    foot what an evolved spell costs and reaches, or what the card's next steps will add. Behind it, once it is raised, its light."""
    c, w, m = "RpgC%d" % i, BIG_W, BIG_M
    fact = lambda id_, x, pic, size_: group(id_, at(x, 560, 118, 28), flat(id_ + "Pic", pic, 0, (28 - size_) // 2, size_, size_), label(id_ + "Text", at(30, 0, 86, 27), 19, INK), visible=False)
    others = []
    for k in range(2):
        n = "%sN%d" % (c, k)
        others.append(group(n, at(m, 540 + 46 * k, w - 2 * m, 96), label(n + "Step", at(0, 0, 60, 24), 18, DIM, "Step 2", shade=None),
                            *[label("%sL%d" % (n, q), at(66, 24 * q, w - 2 * m - 66, 24), 18, CALM, bold=False, visible=False) for q in range(OTHER_LINES)], visible=False))
    fx, fy, fs = FIGURE
    sw, sh = size("Sash_Mage")
    hd = size("BoardHead_MageCopper")[1]
    y = SASH_AT[1] + 32                                                         # the middle of the cloth
    return group(c, at(spread(i, 3, BIG_W, BIG_GAP), BIG_TOP, w, BIG_H),
                 sliced(c + "On", "HaloEdge", 0, 0, w, BIG_H, visible=False), *[group(c + part, at(-BOARD_PAD, y_, w + 2 * BOARD_PAD, h_), bg=tex("Board%s_MageCopper" % part)) for part, y_, h_ in (("Side", hd - BOARD_PAD - 1, BIG_H + 2 * BOARD_PAD - 2 * hd + 2), ("Head", -BOARD_PAD, hd), ("Foot", BIG_H + BOARD_PAD - hd, hd))],
                 flat(c + "Mat", "Mat_Fire", *SIGHT), flat(c + "Pic", "Art_Meteor", fx, fy, fs, fs),
                 group(c + "Crack", at(fx, fy, fs, fs), bg=tex("Rift_0"), visible=False),
                 group(c + "Sash", at(*SASH_AT, sw, sh), bg=tex("Sash_Mage")),
                 group(c + "Word", at(m, y - 22, w - 2 * m, 44), bg=tex("Word_Strike"), visible=False), label(c + "Title", at(m, y - 24, w - 2 * m, 46), 30, NUM, "", "Center", visible=False),
                 *[group("%sP%d" % (c, k), at(w // 2 - 51 + STEP_SIDE * k, 291, STEP_SIDE, STEP_SIDE), bg=tex("Step_None"), visible=False) for k in range(3)],
                 label(c + "From", at(m - 18, 304, w - 2 * m + 36, 26), 18, GOLD, "", "Center", visible=False),
                 *[runs("%sS%d" % (c, k), m, 334 + 30 * k, w - 2 * m, 30, BIG_SAY, BRIGHT) for k in range(BIG_SAYS)],
                 *[runs("%sW%d" % (c, k), m, 460 + 26 * k, w - 2 * m, 26, BIG_WHY, CALM, bold=False) for k in range(BIG_LINES)],
                 fact(c + "Cost", m, "Drop", 20), fact(c + "Reach", 150, "Reach_One", 24), fact(c + "El", 280, "El_Fire", 24),
                 rule(c + "Rule", 34, 530, w - 68), *others,
                 group(c + "Tag", at(w - 132, -8, *size("Flag_New")), bg=tex("Flag_New"), visible=False), label(c + "TagText", at(w - 132, -3, size("Flag_New")[0], 30), 18, NUM, "", "Center", visible=False),
                 group(c + "Key", at(-15, -15, 40, 40), bg=tex("Key_%d" % (i + 1))),
                 visible=False, piece=True)


KNOWN, KNOWN_W, KNOWN_H, KNOWN_AT, KNOWN_GAP, KNOWN_SAYS, KNOWN_SAY = 4, 408, 286, (806, 190), 22, 4, 20    # the spells a hero has, beside the one that would take the place of one


def known(i):
    """A spell the hero has, as a smaller card in the class's own frame: its picture as it is now (an evolved one in the evolved cell's frame), its name, what it was, what
    it does in its first sentence, what it costs and reaches."""
    c, w, h, m = "RpgL%d" % i, KNOWN_W, KNOWN_H, 30
    fact = lambda id_, x, pic, size_: group(id_, at(x, h - 60, 118, 28), flat(id_ + "Pic", pic, 0, (28 - size_) // 2, size_, size_), label(id_ + "Text", at(30, 0, 86, 27), 18, INK), visible=False)
    x, y = KNOWN_AT
    return group(c, at(x + (w + KNOWN_GAP) * (i % 2), y + (h + KNOWN_GAP) * (i // 2), w, h),
                 sliced(c + "On", "HaloEdge", 0, 0, w, h, visible=False), *[sliced(c + n, "Board_" + n, 0, 0, w, h, visible=False) for n in CLASSES],
                 flat(c + "Pic", "Skill_Fireball", 32, 34, 80, 80), group(c + "Evo", at(32 - 11, 34 - 11, 102, 102), bg=tex("CellEvolved"), visible=False),
                 group(c + "Word", at(128, 40, w - 158, 38), bg=tex("Word_Strike"), visible=False), label(c + "Title", at(128, 38, w - 158, 40), 28, NUM, visible=False),
                 label(c + "From", at(128, 80, w - 158, 26), 18, GOLD, visible=False),
                 *[runs("%sS%d" % (c, k), m, 128 + 26 * k, w - 2 * m, 26, KNOWN_SAY, BRIGHT) for k in range(KNOWN_SAYS)],
                 rule(c + "Rule", m, h - 68, w - 2 * m), fact(c + "Cost", m, "Drop", 20), fact(c + "Reach", 150, "Reach_One", 24), fact(c + "El", 280, "El_Fire", 24),
                 group(c + "Key", at(-13, -13, 38, 38), bg=tex("Key_%d" % (i + 1))), visible=False, piece=True)


def pick():
    """What a hero grows by: a card, or a spell's new form. Large cards in the middle of the dimmed world; over them, where a spell is
    chosen first, the spells it has; under them one look again, what the hero holds already, and what to do now."""
    tabs, held = [], []
    k0, sp, x0 = CELL / 72.0, KIT["CellShadow"]["pad"], (TAB_W - CELL) // 2
    for i in range(TABS):
        v = "RpgV%d" % i
        tabs.append(group(v, at(spread(i, TABS, TAB_W, TAB_PITCH - TAB_W), TAB_TOP, TAB_W, TAB_H),
                          sliced(v + "Slot", "SlotOn", x0 - SLOT, -SLOT, CELL + 2 * SLOT, CELL + 2 * SLOT, visible=False),
                          group(v + "Shadow", at(x0 - round(sp * k0), -round(sp * k0), round((72 + 2 * sp) * k0), round((72 + 2 * sp) * k0)), bg=tex("CellShadow")),
                          group(v + "Pic", at(x0, 0, CELL, CELL), bg=tex("Skill_Fireball")),
                          group(v + "Key", at(x0 - 9, -9, 28, 28), bg=tex("Key_%d" % (i + 1))),
                          label(v + "Name", at(-6, 84, TAB_W + 12, 26), 19, INK, "", "Center"), visible=False, piece=True))
    for i in range(HELD):
        h = "RpgH%d" % i
        held.append(group(h, at(160 + 152 * i, 6, 148, 66), flat(h + "Pic", "Mini_Fireball", 51, 0, 40, 40),
                          *[group("%sP%d" % (h, k), at(96, 26 - 13 * k, 12, 12), bg=tex("PipOff"), visible=False) for k in range(3)],
                          label(h + "Name", at(0, 42, 148, 23), 18, INK, "", "Center", shade=None, bold=False), visible=False))
    # (the picture that moves stands in a group, and the group is what is shown and hidden: his client has never read a word about hiding a sprite)
    halo = group("RpgHalo", at(W // 2 - HALO // 2, 500 - HALO // 2, HALO, HALO), sprite("RpgHaloSheet", "Rays_Gold", HALO, HALO, 12), visible=False)
    blaze = size("TwentyOurs_0")[0] * 2
    return group("RpgPick", at(0, 0, right=0, bottom=0), dims("RpgDim"),
                 group("RpgPickAll", at(top=PAGE_TOP, w=W, h=PAGE_H), halo, whose("RpgHead", 34), *tabs, group("RpgBurst", at(W // 2 - blaze // 2, 310 - blaze // 2, blaze, blaze), bg=tex("TwentyOurs_0"), visible=False),
                       *[big(i) for i in range(PICKS)], *[known(i) for i in range(KNOWN)], group("RpgBits", at(W // 2 - blaze // 2, 310 - blaze // 2, blaze, blaze), bg=tex("TwentyOurs_6"), visible=False),
                       group("RpgSide", at((W - 320) // 2, 820, 320, 46), sliced("RpgSidePlate", "Slab", 0, 0, 320, 46), sliced("RpgSideOn", "SlabGold", 0, 0, 320, 46, visible=False),
                             group("RpgSideKey", at(9, 9, 28, 28), bg=tex("Key_4")), label("RpgSideText", at(47, 0, 260, 45), 19, INK), visible=False, piece=True),
                       group("RpgHeld", at((W - 1400) // 2, 976, 1400, 70), label("RpgHeldWord", at(0, 6, 150, 40), 19, INK, "", "End"), *held, visible=False, piece=True),
                       label("RpgPickDo", at((W - 1200) // 2, 1056, 1200, 34), 22, GOLD, "", "Center")),
                 visible=False)


# --------------------------------------------------------------- a page of rows, at the right: an event, a station, a trader
STN_W, STN_H, STN_AT, STN_M = 648, 1000, (W - 706, 40), 28                         # (its right edge is inside a window of 2558 by 1496, which is 1847 of the client's units wide)


def panel():
    """Something to answer, at the right, so that the place stays in sight: a sheet of the road's own paper under a board with its title, what is said, a row for each
    thing to do (its picture, its name, what it does, what it costs or the number a die must reach), and what the band carries at the foot."""
    rows, w = [], STN_W - 2 * STN_M
    for i in range(STATIONS):
        r = "RpgT%d" % i
        rows.append(group(r, at(STN_M, 246 + 82 * i, w, 76),
                          sliced(r + "Row", "LeafRow", 0, 0, w, 76), sliced(r + "On", "LeafOn", 0, 0, w, 76, visible=False),
                          *framed(r, 46, 9, 58, "Skill_Potion"),
                          group(r + "Veil", at(47, 10, 56, 56), bg="#e6c890(0.62)", visible=False),
                          group(r + "Key", at(9, 24, 28, 28), bg=tex("Key_%d" % (i + 1))),
                          label(r + "Name", at(118, 8, w - 250, 28), 22, WRIT, shade=None),
                          *[label("%sL%d" % (r, k), at(118, 36 + 23 * k, w - 134, 23), 18, SCRIPT, shade=None, bold=False, visible=False) for k in range(ROW_LINES)],
                          group(r + "By", at(w - 150, 9, 28, 28), bg=tex("FaceR_Mage"), visible=False),
                          group(r + "Cost", at(w - 110, 9, 98, 30), sliced(r + "CostPlate", "PillWood", 0, 0, 98, 30), flat(r + "CostPic", "Coin", 6, 3, 24, 24),
                                label(r + "CostText", at(35, 0, 60, 29), 18, NUM), visible=False), visible=False))
    goods = []
    for k, g in enumerate(("Coin", "Food", "Flask")):
        goods += [flat("RpgGood%d" % k, g, 36 + 92 * k, 930, 28, 28), label("RpgGood%dN" % k, at(70 + 92 * k, 930, 52, 28), 21, WRIT, shade=None)]
    pw, ph = size("Plank_Road")
    return group("RpgStn", at(top=0, w=W, h=H), group("RpgStnAll", at(*STN_AT, STN_W, STN_H),
                 paper("RpgStnPaper", "Page", STN_W, STN_H), group("RpgStnPlank", at((STN_W - pw) // 2, -4, pw, ph), bg=tex("Plank_Road")),
                 label("RpgStnTitle", at(24, 12, STN_W - 48, 46), 31, NUM, "", "Center"),
                 label("RpgStnFrom", at(34, 84, STN_W - 68, 26), 20, RUBRIC, shade=None),
                 *[label("RpgStnL%d" % k, at(34, 113 + 25 * k, STN_W - 68, 25), 19, SCRIPT, shade=None, bold=False, visible=False) for k in range(SAID)],
                 label("RpgStnAsk", at(34, 226, STN_W - 68, 28), 22, WRIT, shade=None, visible=False),
                 *rows, rule("RpgStnRule", 32, 920, STN_W - 64, "#7a4a30(0.60)"), *goods, label("RpgStnDo", at(300, 930, STN_W - 336, 28), 20, WRIT, "", "End", shade=None), piece=True),
                 visible=False)


# ------------------------------------------------------------------------------- the die in sight, and what came of it
TELL_W, TELL_H, TELL_TOP = 860, 250, 258
TELL_X, TELL_Y, TELL_M = 108, 112, 218                                          # the dish's middle in the tablet, and where its words begin


def tell():
    """A die that falls where everyone sees it, into its dish, with what each face does round it; beside it who rolled, how it went in a word, how the number was
    made, and what came of it: a line or two, and each thing won or lost as a picture with its number."""
    chips = []
    for k in range(CHIPS):
        t = "RpgTk%d" % k
        chips.append(group(t, at(TELL_M + 94 * k, 196, 88, 36), sliced(t + "Plate", "PillWood", 0, 0, 88, 36), flat(t + "Pic", "Coin", 7, 6, 24, 24),
                           label(t + "Text", at(36, 0, 60, 35), 20, INK), visible=False))
    blaze, shard = size("TwentyOurs_0")[0], size("Shatter_0")[0]
    round_ = lambda n: at(TELL_X - n // 2, TELL_Y - n // 2, n, n)
    shine = 236                                                                 # (its light ends where the words begin)
    return group("RpgTell", at(top=TELL_TOP - 60, w=TELL_W + 120, h=TELL_H + 180),
                 group("RpgTellAll", at(60, 60, TELL_W, TELL_H), paper("RpgTellPaper", "Tell", TELL_W, TELL_H),
                       group("RpgTellShineOurs", round_(shine), sprite("RpgTellShineStrip", "Shine_Ours", shine, shine, 14), visible=False),
                       group("RpgTellBlaze", round_(blaze), bg=tex("TwentyOurs_0"), visible=False),
                       label("RpgTellWho", at(TELL_M, 18, TELL_W - TELL_M - 24, 26), 20, RUBRIC, shade=None),
                       label("RpgTellWord", at(TELL_M, 44, TELL_W - TELL_M - 24, 48), 38, WRIT, shade=None),
                       label("RpgTellSum", at(TELL_M, 92, TELL_W - TELL_M - 24, 28), 21, WRIT, shade=None),
                       *[label("RpgTellL%d" % k, at(TELL_M, 126 + 27 * k, TELL_W - TELL_M - 24, 27), 20, SCRIPT, shade=None, bold=False, visible=False) for k in range(4)],
                       *chips, piece=True),
                 group("RpgTellThrow", at(60, 60, TELL_M, 260), stone("RpgTell", 1, TELL_X + 66, TELL_Y - 62, DIE_LESS), dish("RpgTell", TELL_X, TELL_Y), stone("RpgTell", 0, TELL_X, TELL_Y, DIE_BIG),
                       group("RpgTellShard", at(TELL_X - shard // 2, TELL_Y - shard // 2, shard, shard), bg=tex("Shatter_0"), visible=False), needs("RpgTell", TELL_X, TELL_Y), visible=False),
                 visible=False)


# ---------------------------------------------------------------------------------------------------- the end of a run
END_W, END_H, END_COL, END_TOP, BECAME, SAYS_OF = 1360, 752, 314, 236, 5, 3


def ending():
    """The first page of a journey and its last, on the road's own paper: a crest over its head, a line, the four who walk it, each in their class's own frame (what is
    said of them, what they can do or what it became), and four numbers. After a win the wheel of light turns behind the crest."""
    cols, stats = [], []
    x0 = (END_W - (4 * END_COL + 3 * 12)) // 2
    for i in range(PARTY_ROWS):
        e = "RpgE%d" % i
        cols.append(group(e, at(x0 + (END_COL + 12) * i, 130, END_COL, 452), *[sliced(e + c, "Board_" + c, 0, 0, END_COL, 452, visible=False) for c in CLASSES],
                          *framed(e, 30, 30, 96, "Face_Mage"),
                          label(e + "Name", at(138, 34, END_COL - 158, 34), 24, NUM), label(e + "Kind", at(138, 68, END_COL - 158, 26), 18, INK, bold=False),
                          label(e + "Cards", at(138, 94, END_COL - 158, 26), 18, GOLD),
                          *[label("%sSay%d" % (e, k), at(32, 136 + 24 * k, END_COL - 60, 24), 18, INK, bold=False, visible=False) for k in range(SAYS_OF)],
                          *[group("%sF%d" % (e, k), at(32, 142 + 56 * k, END_COL - 60, 52), flat("%sF%dPic" % (e, k), "Mini_Meteor", 0, 4, 42, 42), label("%sF%dName" % (e, k), at(54, 2, END_COL - 114, 26), 20, NUM),
                                  label("%sF%dFrom" % (e, k), at(54, 27, END_COL - 114, 22), 17, CALM, shade=None, bold=False), visible=False) for k in range(BECAME)],
                          label(e + "None", at(34, 144, END_COL - 64, 26), 18, CALM, "No spell evolved", shade=None, bold=False, visible=False), visible=False))
    for k in range(4):
        q = "RpgEn%d" % k
        stats.append(group(q, at(x0 + (END_COL + 12) * k, 603, END_COL, 74), label(q + "No", at(0, 0, END_COL, 46), 38, RUBRIC, "", "Center", shade=None), label(q + "Word", at(0, 44, END_COL, 26), 19, WRIT, "", "Center", shade=None), visible=False))
    cw, ch = size("Crest_RoadIsYours")
    return group("RpgEnd", at(0, 0, right=0, bottom=0), dims("RpgEndDim"),
                 group("RpgEndAll", at(top=PAGE_TOP, w=W, h=PAGE_H), group("RpgEndRays", at(W // 2 - 380, 150 - 380, 760, 760), sprite("RpgEndRaysStrip", "Rays_Gold", 760, 760, 12), visible=False),
                       group("RpgEndPage", at((W - END_W) // 2, END_TOP, END_W, END_H), paper("RpgEndPaper", "Wide", END_W, END_H),
                             label("RpgEndLine", at(60, 86, END_W - 120, 34), 24, WRIT, "", "Center", shade=None),
                             *cols, *stats, rule("RpgEndRule", 40, 692, END_W - 80, "#7a4a30(0.60)"), label("RpgEndDo", at(60, 700, END_W - 120, 34), 21, RUBRIC, "", "Center", shade=None), piece=True),
                       group("RpgEndCrest", at((W - cw) // 2, 6, cw, ch), bg=tex("Crest_RoadIsYours"))),
                 visible=False)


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
    n = lambda v: int(math.floor(v + 0.5))
    if el.id:
        assert el.id not in out, "the id %s is there twice" % el.id
        out[el.id] = [parent or "", n(r[0] - x), n(r[1] - y), n(r[2]), n(r[3])]
    for k in el.kids:
        if el.layout == "Left":
            if k.id:                                    # (what only parts two others has no name)
                out[k.id] = [el.id, 0, n(dict(k.anchor or []).get("Top", 0)), n(r[2]), n(r[3])]
        else:
            places(k, r, el.id, out)


def side(el):
    """Which edge of the screen a root keeps to: what hangs on the middle or on the right lies elsewhere in a window of another shape."""
    a = dict(el.anchor)
    return "left" if "Left" in a and "Right" not in a else "right" if "Right" in a and "Left" not in a else "middle"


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
         ("Pick.ui", pick, "What a hero grows by: a card, or a spell's new form, as large cards over the dimmed world; one look again, and what the hero holds."),
         ("Moment.ui", moment, "A great moment: a victory, a defeat, a level, a new land. A band of dark across the upper third, the moment's crest in it, its light behind it. Moment.java draws it."),
         ("Title.ui", title, "What a scene tells of an enemy (bottom centre, where the skill bar stands in a fight): its head on a red pennant, its name, what it does and what to do about it. Title.java draws it."),
         ("Panel.ui", panel, "Something to answer, at the right: an event, a station of the night, a trader. A row for each thing to do."),
         ("Tell.ui", tell, "The die in sight and what came of it; what was found."),
         ("End.ui", ending, "The end of a run: a title, a line of the story, the four who walked it, four numbers."),
         ("Plates.ui", plates, "Check 4 only: seven boxes the Java places where the battle camera should show the seats. Shown by dev.fragment.rpg.world.Checks.PlateHud."),
         ("Check11.ui", check11, "Check 11 only: each construct the interface is built from, tried once. Shown by dev.fragment.rpg.world.Checks.ConstructHud.")]


def main():
    os.makedirs(OUT, exist_ok=True)
    known, blocks, roots = {}, [], {}
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".ui") and f not in [n for n, _m, _t in FILES]:
            os.remove(os.path.join(OUT, f))
    for name, make, about in FILES:
        el = make()
        z = zoom.of(el.id)
        places(el, (0, 0, *(int(round(v)) for v in zoom.screen(z))), None, known)
        roots[el.id] = [z, side(el)]
        pieces(el, blocks)
        text = "// %s\n// GENERATED by tools/hud_ui.py from rpg/kit.json: edit it there, never here.\n%s\n" % (about, el.text())
        assert all(ord(c) < 128 for c in text), name
        assert "_" not in "".join(l for l in known if True), "an id with an underscore"
        with open(os.path.join(OUT, name), "w", encoding="ascii") as f:
            f.write(text)
    with open(os.path.join(RPG, "hud.json"), "w", encoding="utf-8") as f:
        f.write('{\n "about": "GENERATED by tools/hud_ui.py. zoom: how many of the client\'s units one of ours is, and least: the smallest letter, in the client\'s (tools/zoom.py). roots: each file\'s root, its own zoom, and the edge of the screen it keeps to. places: an element, its parent, and its left, top, width and height in it, in units of ours, of which the screen has 1920 by 1080 over the root\'s zoom. pieces: the things a screen is made of, none of which may lie over another. letters: how wide the game\'s letters are, in thousandths of their size.",\n "zoom": %s,\n "least": %d,\n "roots": %s,\n "places": {\n' % (zoom.Z, zoom.LEAST, json.dumps(roots)))
        f.write(",\n".join('  %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in sorted(known.items())))
        f.write('\n },\n "pieces": %s,\n "letters": %s\n}\n' % (json.dumps(blocks), json.dumps(letters(), ensure_ascii=False)))
    print("wrote", len(FILES), "files,", len(known), "elements,", len(blocks), "pieces")


if __name__ == "__main__":
    main()
