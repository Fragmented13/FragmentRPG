"""Writes the fight's interface as markup: assets/Common/UI/Custom/Hud/FragmentRPG/*.ui (prompt P3.2: look A, Hewn,
built from the kit's textures). Run it after changing a place or a size here; the Java (world/BattleHud.java) sets
texts, textures, visibility and anchors by the ids written here, and UiMarkupTest holds the two together.

Every size of a kit piece comes from src/main/resources/rpg/kit.json (written by design/render/kit3.py), so no size is
typed twice. Places are for a 1920 by 1080 screen; each file's root is anchored to its own edge of the screen (a root
with a Width and no Left or Right is centred, as the fishing plugin's reel bar is).

What the client's parser is known to hold us to (the fishing plugin's uilint.py, from seeing a join refused): an
element id is letters and digits only (no underscore), and the files are ASCII. Every construct here is one the
fishing plugin's HUD has shown in the game (a string Background, a 9-patch Background with a Border, a Label's style,
anchors, negative anchors, Visible), or one the game's own files use (AssetImage, from its Memories page).

A texture named in a file is relative to the file's own folder ("Kit/Frame.png"); the Java names one from
Common/UI/Custom ("Hud/FragmentRPG/Kit/Frame.png"); an AssetImage's fallback is named from Common.

    python3 tools/hud_ui.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG")
KIT = json.load(open(os.path.join(HERE, "..", "src", "main", "resources", "rpg", "kit.json")))
FALLBACK = "UI/Custom/Hud/FragmentRPG/Kit/%s.png"

INK, DIM, GOLD, NUM, DARK = "#f2ead6", "#9ea0a8", "#deac4e", "#ffecbe", "#1c1408"
RED, BLUE, SIG = "#f4564c", "#68b8fa", "#ffce60"
SHADE = "#000000(0.6)"

PENNANTS, PARTY_ROWS, KEYS, FOES, CARD_LINES = 9, 4, 9, 5, 4
PAD = 14                                                    # the room a whole panel keeps round itself for its shadows


def size(name):
    return KIT[name]["w"], KIT[name]["h"]


def tex(name):
    assert name in KIT, name
    return '"Kit/%s.png"' % name


def patch(name):
    assert KIT[name]["border"], name
    return '(TexturePath: "Kit/%s.png", Border: %d)' % (name, KIT[name]["border"])


def at(left=None, top=None, w=None, h=None, right=None, bottom=None, full=None):
    parts = []
    if full is not None:
        parts.append("Full: %d" % full)
    for key, v in (("Left", left), ("Top", top), ("Right", right), ("Bottom", bottom), ("Width", w), ("Height", h)):
        if v is not None:
            parts.append("%s: %d" % (key, v))
    return ", ".join(parts)


def group(id_, anchor, *children, bg=None, visible=None, layout=None):
    lines = ["Group #%s {" % id_ if id_ else "Group {"]
    if anchor:
        lines.append("  Anchor: (%s);" % anchor)
    if layout:
        lines.append("  LayoutMode: %s;" % layout)
    if bg:
        lines.append("  Background: %s;" % bg)
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    for c in children:
        lines.append("")
        lines.extend("  " + l if l else "" for l in c.split("\n"))
    lines.append("}")
    return "\n".join(lines)


def label(id_, anchor, px, colour, text="", align=None, bold=True, spacing=0, upper=False, shade=SHADE, visible=None):
    style = ["FontSize: %d" % px, "TextColor: %s" % colour]
    if shade:
        style.append("OutlineColor: %s" % shade)
    if bold:
        style.append("RenderBold: true")
    if upper:
        style.append("RenderUppercase: true")
    if spacing:
        style.append("LetterSpacing: %d" % spacing)
    if align:
        style.append("HorizontalAlignment: %s" % align)
    style.append("VerticalAlignment: Center")
    lines = ["Label #%s {" % id_]
    if anchor:
        lines.append("  Anchor: (%s);" % anchor)
    lines.append("  Style: (%s);" % ", ".join(style))
    lines.append('  Text: "%s";' % text)
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    lines.append("}")
    return "\n".join(lines)


def picture(id_, anchor, fallback="Mark_Skull", visible=False):
    """One of the game's own pictures, named by the Java (its AssetPath), as the game's Memories page shows them."""
    return "\n".join(["AssetImage #%s {" % id_, "  Anchor: (%s);" % anchor, '  FallbackTexturePath: "%s";' % (FALLBACK % fallback),
                      "  Visible: %s;" % ("true" if visible else "false"), "}"])


def whole(id_, name, left, top, *children, visible=None, layout=None):
    """A whole panel: its texture is larger than its place by its pad on every side."""
    w, h = size(name)
    pad = KIT[name].get("pad", 0)
    return group(id_, at(left - pad, top - pad, w, h), *children, bg=tex(name), visible=visible, layout=layout)


def sliced(id_, name, left, top, w, h, *children, visible=None, layout=None):
    """A 9-slice piece drawn w by h at left, top: the texture keeps its shadows, so it is drawn its pad larger."""
    pad = KIT[name].get("pad", 0)
    return group(id_, at(left - pad, top - pad, w + 2 * pad, h + 2 * pad), *children, bg=patch(name), visible=visible, layout=layout)


def track(id_, name, left, top, w, extras=(), visible=None):
    """A bar: its sunk track, and inside it the fill (and what was lost, draining behind it), 1 px in."""
    th = KIT["Track" + name]["h"]
    fh = KIT["Fill" + name]["h"]
    body = [group(id_ + e, at(1, 1, w - 2, fh), bg=patch("FillLost")) for e in extras]
    body.append(group(id_, at(1, 1, w - 2, fh), bg=patch("Fill" + name)))
    return group(id_ + "Back", at(left, top, w, th), *body, bg=patch("Track" + name), layout="Full", visible=visible)


def write(name, header, element):
    text = "\n".join("// " + h for h in header) + "\n" + element + "\n"
    assert all(ord(c) < 128 for c in text), name
    with open(os.path.join(OUT, name), "w", encoding="ascii") as f:
        f.write(text)


# ----------------------------------------------------------------------------------------------------- the turn rail
RAIL_W = 1060


def rail():
    pw, ph = size("Pennant_Ally")
    fx, fy, fn = KIT["Pennant_Ally"]["face"]
    sp = KIT["PennantShadow_S"]["pad"]
    slots = []
    for i in range(PENNANTS):
        r = "RpgR%d" % i
        slots.append(group(r, at(0, 28, pw, ph),
                           group(r + "Shadow", at(-sp, -sp, pw + 2 * sp, ph + 2 * sp), bg=tex("PennantShadow_S")),
                           group(r + "Back", at(full=0), bg=tex("PennantBack_Ally")),
                           group(r + "Face", at(fx, fy, fn, fn), bg=tex("Face_Mage"), visible=False),
                           picture(r + "Pic", at(fx, fy, fn, fn)),
                           group(r + "Cloth", at(full=0), bg=tex("Pennant_Ally")),
                           group(r + "Done", at(full=0), bg=tex("Pennant_Done"), visible=False),
                           layout="Full", visible=False))
    dw, dh = size("Digit_1")
    round_box = whole("RpgRound", "PanelRound", PAD, 22,
                      label("RpgRoundWord", at(PAD, PAD + 4, 118, 18), 12, DIM, "ROUND", "Center", spacing=3, shade=None),
                      group("RpgRoundD0", at(PAD + 59 - dw // 2, PAD + 39 - dh // 2, dw, dh), bg=tex("Digit_1")),
                      group("RpgRoundD1", at(PAD + 59, PAD + 39 - dh // 2, dw, dh), bg=tex("Digit_1"), visible=False),
                      layout="Full", visible=False)
    bar = sliced("RpgRailBar", "Rail", 150, 20, 400, 10, visible=False)
    tag = sliced("RpgRailTag", "TagGold", 0, 148, 96, 26,
                 label("RpgRailTagText", at(PAD, PAD, 96, 26), 12, INK, "", "Center", spacing=1),
                 layout="Full", visible=False)
    return group("RpgRail", at(top=0, w=RAIL_W, h=196), bar, round_box, *slots, tag, layout="Full")


# -------------------------------------------------------------------------------------------------- the party plates
PARTY_W, PARTY_H = 470, 320


def party():
    fx, fy, fn = [v - PAD for v in KIT["PanelParty"]["face"][:2]] + [KIT["PanelParty"]["face"][2]]
    rows = []
    for i in range(PARTY_ROWS):
        p = "RpgP%d" % i
        rows.append(group(p, at(24, PARTY_H - 70 * (PARTY_ROWS - i), 392, 62),
                          whole(p + "Panel", "PanelParty", 0, 0),
                          group(p + "Face", at(fx, fy, fn, fn), bg=tex("Face_Mage"), visible=False),
                          picture(p + "Pic", at(fx, fy, fn, fn)),
                          group(p + "Edge", at(fx, fy, fn, fn), bg=tex("FaceEdge")),
                          group(p + "Head", at(66, 4, 250, 22),
                                label(p + "Name", "", 17, INK),
                                label(p + "Role", at(left=8, top=3), 12, DIM, spacing=1, upper=True, shade=None),
                                layout="Left"),
                          sliced(p + "Tag", "TagAlly", 196, 4, 64, 20,
                                 label(p + "TagText", at(full=PAD), 12, INK, "", "Center"), layout="Full", visible=False),
                          track(p + "Hp", "Hp", 66, 28, 214, extras=("Loss",)),
                          track(p + "Mp", "Mp", 63, 45, 214),
                          group(p + "HpRow", at(286, 22, 100, 22),
                                label(p + "HpNow", "", 15, INK),
                                label(p + "HpMax", at(top=3), 12, DIM, shade=None),
                                layout="Left"),
                          label(p + "MpText", at(286, 40, 80, 16), 12, BLUE, shade=None),
                          track(p + "Sig", "Sig", 332, 47, 52, visible=False),
                          label(p + "SigText", at(306, 5, 60, 16), 12, SIG, "", "End", shade=None),
                          group(p + "Lv", at(-8, -8, 26, 26), label(p + "LvText", at(full=0), 13, DARK, "", "Center", shade=None),
                                bg=tex("Badge"), layout="Full"),
                          label(p + "Pop", at(392 - 96, -24, 96, 22), 18, RED, "", "End"),
                          layout="Full", visible=False))
    return group("RpgParty", at(left=0, bottom=0, w=PARTY_W, h=PARTY_H), *rows, layout="Full")


# ------------------------------------------------------------------------------------------------------ the skill bar
BAR_W, BAR_H = 900, 190
BAR_PANEL = (20, 48, 860, 134)                              # the panel's place in the bar's root
CELL_TOP = BAR_PANEL[1] + 18


def cell_left(i):
    x0 = BAR_PANEL[0] + (BAR_PANEL[2] - (KEYS * 72 + (KEYS - 1) * 20 + 16)) // 2
    return x0 + 92 * i + (16 if i >= 6 else 0)


def skillbar():
    cells, names = [], []
    sp = KIT["CellShadow"]["pad"]
    so = (KIT["SlotOn"]["w"] - 2 * KIT["SlotOn"]["pad"] - 72) // 2      # the chosen slot's frame stands this far out
    for i in range(KEYS):
        k = "RpgK%d" % i
        cells.append(group(k, at(cell_left(i), CELL_TOP, 72, 72),
                           whole(k + "Slot", "SlotOn", -so, -so, visible=False),
                           group(k + "Shadow", at(-sp, -sp, 72 + 2 * sp, 72 + 2 * sp), bg=tex("CellShadow")),
                           group(k + "Pic", at(full=0), bg=tex("Skill_Lock")),
                           group(k + "Veil", at(full=0), bg=tex("CellVeil"), visible=False),
                           track(k + "Sig", "Sig", 6, 6, 60, visible=False),
                           group(k + "Key", at(-10, -10, 26, 26), bg=tex("KeyOff_%d" % (i + 1))),
                           sliced(k + "Tag", "Tag", 19, 63, 34, 20,
                                  label(k + "Cost", at(full=PAD), 12, INK, "", "Center", shade=None), layout="Full", visible=False),
                           layout="Full"))
        names.append(label("RpgN%d" % i, at(cell_left(i) - 10, CELL_TOP + 72 + 14, 92, 18), 13, INK, "", "Center"))
    panel = whole("RpgBarPanel", "PanelSkills", BAR_PANEL[0], BAR_PANEL[1])
    return group("RpgBar", at(bottom=0, w=BAR_W, h=BAR_H), panel, *cells, *names, layout="Full", visible=False)


# ----------------------------------------------------------------------------------------------------- the skill card
CARD_W, CARD_H = 500, 300
CARD_AT = (24, 24)                                          # the card's place in its root: 24 from the right, 14 from the foot


def card():
    ox, oy = CARD_AT
    lines = []
    for i in range(CARD_LINES):
        y = oy + 102 + 25 * i
        c = "RpgCardL%d" % i
        lines.append(group(c, at(ox, y, 452, 22),
                           label(c + "Name", at(46, 0, 72, 22), 15, DIM, shade=None, bold=False),
                           label(c + "Mark", at(120, 0, 18, 22), 15, DIM, shade=None),
                           label(c + "Value", at(140, 0, 300, 22), 15, INK),
                           layout="Full", visible=False))
    body = [whole("RpgCardPanel", "PanelCard", ox, oy),
            group("RpgCardPic", at(ox + 14, oy + 12, 72, 72), bg=tex("Skill_Strike")),
            group("RpgCardWord", at(ox + 100, oy + 8, 90, 36), bg=tex("Word_Strike"), visible=False),
            label("RpgCardTitle", at(ox + 100, oy + 8, 330, 38), 26, NUM, visible=False),
            label("RpgCardKind", at(ox + 102, oy + 52, 330, 18), 12, DIM, spacing=1, upper=True, shade=None),
            group("RpgCardRuleA", at(ox + 18, oy + 92, 416, 1), bg="#deac4e(0.55)"),
            *lines,
            group("RpgCardRuleB", at(ox + 18, oy + 208, 416, 1), bg="#deac4e(0.55)"),
            label("RpgCardDo", at(ox + 20, oy + 216, 412, 24), 15, GOLD),
            label("RpgCardNote", at(ox + 232, oy + 218, 200, 20), 12, DIM, "", "End", shade=None, bold=False)]
    return group("RpgCard", at(right=0, bottom=0, w=CARD_W, h=CARD_H), *body, layout="Full", visible=False)


# -------------------------------------------------------------------------------------------------------- the ribbon
def ribbon():
    w, h = size("PanelRibbon")
    return group("RpgRibbon", at(top=184 - PAD, w=w, h=h),                     # 10 px under the acting pennant's tag
                 group("RpgRibbonWord", at((w - 146) // 2, PAD + 12, 146, 30), bg=tex("Caps_Strike"), visible=False),
                 label("RpgRibbonText", at(PAD, PAD, w - 2 * PAD, h - 2 * PAD - 4), 26, NUM, "", "Center", spacing=3, upper=True, visible=False),
                 # a move's die on two lines when name and die are too long for one (0.1.33: "Heavy Blow 12 - nee..." was cut)
                 label("RpgRibbonName", at(PAD, PAD, w - 2 * PAD, 26), 20, NUM, "", "Center", spacing=2, upper=True, visible=False),
                 label("RpgRibbonDie", at(PAD, PAD + 26, w - 2 * PAD, 24), 16, NUM, "", "Center", spacing=1, upper=True, visible=False),
                 bg=tex("PanelRibbon"), layout="Full", visible=False)


# -------------------------------------------------------------------------------------------- enemy plates, docked
FOES_W, FOES_H = 400, 400


def foes():
    plates = []
    for j in range(FOES):
        f = "RpgF%d" % j
        w = 204
        normal = group(f + "N", at(full=0),
                       sliced(f + "NPlate", "PlateFoe", 0, 0, w, 46),
                       label(f + "NName", at(26, 4, w - 70, 20), 14, INK),
                       track(f + "NHp", "FoeHp", 24, 27, w - 70, extras=("Loss",)),
                       group(f + "NIntent", at(w - 36, 12, 26, 26), bg=tex("Skill_Strike"), visible=False),
                       layout="Full")
        w = 252
        aimed = group(f + "A", at(full=0),
                      sliced(f + "APlate", "PlateAim", 0, 0, w, 60),
                      label(f + "AName", at(26, 6, w - 150, 22), 16, INK),
                      label(f + "AHpNow", at(w - 70 - 62, 5, 60, 24), 16, INK, "", "End"),
                      label(f + "AHpMax", at(w - 70, 9, 36, 18), 12, DIM, shade=None),
                      track(f + "AHp", "AimHp", 24, 33, w - 84, extras=("Loss",)),
                      group(f + "AIntent", at(w - 40, 22, 30, 30), bg=tex("Skill_Strike"), visible=False),
                      layout="Full", visible=False)
        plates.append(group(f, at(FOES_W - 24 - 204, 20 + 54 * j, 204, 46), normal, aimed,
                            group(f + "Lv", at(-8, 9, 28, 28), label(f + "LvText", at(full=0), 13, INK, "", "Center"),
                                  bg=tex("BadgeFoe"), layout="Full"),
                            group(f + "At", at(204 - 18, -12, 24, 24), bg=tex("Face_Mage"), visible=False),
                            sliced(f + "Tag", "TagFire", 24, 50, 72, 22,
                                   label(f + "TagText", at(full=PAD), 12, INK, "", "Center"), layout="Full", visible=False),
                            layout="Full", visible=False))
    # in the top right corner, beside the rail: under it (top 200, as built for P3.2) the column lay over the head of
    # whoever stands at the enemies' far end, once P3.1's shot put the units across the middle of the picture
    return group("RpgFoes", at(right=0, top=8, w=FOES_W, h=FOES_H), *plates, layout="Full")


# ---------------------------------------------------------------------------------------- check 4 (kept from P2)
def plates():
    boxes = []
    for i in range(7):
        boxes.append(group("RpgQ%d" % i, at(0, 0, 120, 24),
                           label("RpgQ%dText" % i, at(6, 0, right=4, bottom=0), 13, "#ffffff"),
                           bg="#101820(0.82)", layout="Full", visible=False))
    return group("RpgPlates", at(0, 0, right=0, bottom=0), *boxes, layout="Full")


# ------------------------------------------------------------- check 11: each construct the interface stands on
def check11():
    """A throwaway HUD: what the interface is built from, each tried once, with a note of plain text under it."""
    def note(i, x, y, text, w=260):
        return label("RpgXNote%d" % i, at(x, y, w, 18), 12, "#ffffff", text, bold=False)

    fw, fh = 80, 80
    body = [group("RpgXBack", at(full=0), bg="#101820(0.86)"),
            label("RpgXTitle", at(16, 8, 800, 22), 15, GOLD, "check 11: what the interface is built from"),
            # 1. one 9-slice frame at three sizes
            sliced("RpgXFrameA", "Frame", 24, 50, fw, fh),
            sliced("RpgXFrameB", "Frame", 124, 50, 160, 60),
            sliced("RpgXFrameC", "Frame", 304, 50, 300, 120),
            note(1, 24, 176, "1  one 9-slice frame at 80x80, 160x60, 300x120: corners crisp, never stretched?", 620),
            # 2. a whole panel with its pad
            whole("RpgXWhole", "PanelRound", 640, 50),
            note(2, 636, 124, "2  a whole panel", 150),
            # 3. a texture swapped from the Java
            group("RpgXSwap", at(820, 44, 72, 72), bg=tex("Skill_Strike")),
            note(3, 800, 124, "3  changes each second", 160),
            # 4. which file the client takes: Probe.png or Probe@2x.png
            group("RpgXProbe", at(24, 210, 96, 48), bg=tex("Probe")),
            note(4, 130, 224, "4  which file the client drew: 1x or 2x"),
            # 5. baked words
            group("RpgXWord", at(400, 206, *size("Word_Fireball")), bg=tex("Word_Fireball")),
            group("RpgXCaps", at(540, 208, *size("Caps_Fireball")), bg=tex("Caps_Fireball")),
            note(5, 400, 248, "5  words baked in the title face"),
            # 6. one of the game's own pictures of a creature, by AssetImage
            picture("RpgXPic", at(24, 290, 128, 128), visible=True),
            note(6, 24, 422, "6  the game's picture", 150),
            # 7. the same picture as a pennant lays it: the light behind, the picture, the cloth over it
            group("RpgXPen", at(190, 290, *size("Pennant_NowFoe")),
                  group("RpgXPenBack", at(full=0), bg=tex("PennantBack_NowFoe")),
                  picture("RpgXPenPic", at(*KIT["Pennant_NowFoe"]["face"][:2], KIT["Pennant_NowFoe"]["face"][2], KIT["Pennant_NowFoe"]["face"][2]), visible=True),
                  group("RpgXPenCloth", at(full=0), bg=tex("Pennant_NowFoe")),
                  layout="Full"),
            note(7, 186, 422, "7  in a pennant", 130),
            # 8. does a Group cut what sticks out of it? The picture is 128 px in a 64 px box, its head in the box.
            group("RpgXCut", at(360, 300, 64, 64),
                  picture("RpgXCutPic", at(-40, -6, 128, 128), visible=True),
                  bg="#3a1414", layout="Full"),
            note(8, 330, 422, "8  a 64 px box: is it cut to it?", 250),
            # 9. the hero's mark and a plain mark, as the turn order would fall back to
            group("RpgXFace", at(600, 290, 128, 128), bg=tex("Face_Mage")),
            group("RpgXHat", at(740, 290, 128, 128), bg=tex("Hat_Mage_Cut")),
            group("RpgXMark", at(880, 330, 44, 44), bg=tex("Mark_Wolf")),
            note(9, 600, 422, "9  the Mage's mark (A), the hat (B), a plain mark", 340),
            label("RpgXLine", at(16, 452, 920, 20), 13, "#9fc4ff", "")]
    return group("RpgX", at(left=24, top=120, w=960, h=484), *body, layout="Full")


os.makedirs(OUT, exist_ok=True)
for old in ("Strip.ui", "Turn.ui", "Banner.ui"):            # P2's flat-colour panels, replaced by the kit's
    if os.path.exists(os.path.join(OUT, old)):
        os.remove(os.path.join(OUT, old))
NOTE = "GENERATED by tools/hud_ui.py from the kit's manifest (rpg/kit.json); edit it there. Shown by dev.fragment.rpg.world.BattleHud."
write("Rail.ui", ["The turn rail (top centre): the round, and every unit's pennant in the order they act; the acting one's is larger,",
                  "with a tag under it. A pennant is its shadow, the light behind the face, the face, then the cloth (which has a",
                  "hole where the face shows). The Java places every piece: the row is centred and its length changes. " + NOTE], rail())
write("Party.ui", ["The party's plates (bottom left): a face, the name and role, health (what was just lost drains behind it), mana,",
                   "the Signature's charge, the level, a status. " + NOTE], party())
write("Bar.ui", ["The skill bar (bottom centre): nine cells (1 to 6 skills, 7 Guard, 8 the Signature, 9 a potion), each with its key on",
                 "its corner, its cost on a tag over its foot and its name under it; the chosen one stands higher in a gold frame.",
                 "It slides up when a party member must choose and away when they have. " + NOTE], skillbar())
write("Card.ui", ["The skill card (bottom right): the chosen skill's picture and name, what it does as lines of label and value, and",
                  "what to do now. " + NOTE], card())
write("Ribbon.ui", ["The ribbon (top centre, under the rail): the name of the move being played, in the title face where the kit has",
                    "it baked and in the game's own font where it has not. " + NOTE], ribbon())
write("Foes.ui", ["The enemies' plates, docked down the right edge: a name, health, the level, the move it has shown and whom it will",
                  "hit; the one acting or aimed at is larger (its N and A halves swap). " + NOTE], foes())
write("Plates.ui", ["Check 4 only: seven boxes the Java places where the battle camera should show the seats, beside the",
                    "units' own nameplates. GENERATED by tools/hud_ui.py. Shown by dev.fragment.rpg.world.Checks.PlateHud."], plates())
write("Check11.ui", ["Check 11 only: each construct the interface is built from, tried once. GENERATED by tools/hud_ui.py.",
                     "Shown by dev.fragment.rpg.world.Checks.ConstructHud."], check11())
print("wrote", sorted(f for f in os.listdir(OUT) if f.endswith(".ui")))
