"""Writes the battle HUD's markup: assets/Common/UI/Custom/Hud/FragmentRPG/*.ui (prompt P2, point 5: flat-colour boxes,
no textures). Run it after changing a size here; the Java (world/BattleHud.java) sets texts, visibility and the bars'
anchors by the ids written here, and UiMarkupTest holds the two together.

Rules the client's parser is known to hold us to (the fishing plugin's uilint.py, from seeing a join refused): an element
id is letters and digits only (no underscore), and the files are ASCII.

    python3 tools/hud_ui.py
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG")

PANEL = "#101820(0.82)"
CELL = "#1a2230(0.88)"
GOLD = "#f2c14e"
FOE = "#5a1e22(0.92)"
TEXT = "Style: (FontSize: %d, TextColor: %s, OutlineColor: #000000, RenderBold: true, VerticalAlignment: Center%s);"

STRIP_CELLS, STRIP_W, STRIP_H = 8, 92, 30
PARTY_ROWS, PARTY_W, ROW_H = 4, 300, 56
BAR_W = 300
KEYS, KEY_W = 9, 70
KEYS_LEFT = 12 + PARTY_W + 14
CARD_H = 66


def label(id_, anchor, size=14, color="#ffffff", extra="", text=""):
    return 'Label #%s {\n  Anchor: (%s);\n  Text: "%s";\n  %s\n}' % (id_, anchor, text, TEXT % (size, color, extra))


def box(id_, anchor, background=None, visible=None, layout=None, body=()):
    lines = ["Group #%s {" % id_ if id_ else "Group {", "  Anchor: (%s);" % anchor]
    if layout:
        lines.append("  LayoutMode: %s;" % layout)
    if background:
        lines.append("  Background: %s;" % background)
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    for b in body:
        lines.append("")
        lines.extend("  " + l if l else "" for l in b.split("\n"))
    lines.append("}")
    return "\n".join(lines)


def write(name, header, element):
    text = "\n".join("// " + h for h in header) + "\n" + element + "\n"
    assert all(ord(c) < 128 for c in text), name
    with open(os.path.join(OUT, name), "w", encoding="ascii") as f:
        f.write(text)


def strip():
    cells = []
    for i in range(STRIP_CELLS):
        cells.append(box("RpgS%d" % i, "Width: %d, Height: %d, Right: 4" % (STRIP_W, STRIP_H), CELL, None, "Full", [
            box("RpgS%dFoe" % i, "Full: 0", FOE, False),
            box("RpgS%dOn" % i, "Full: 0", GOLD + "(0.85)", False),
            label("RpgS%dName" % i, "Left: 6, Right: 4, Top: 0, Bottom: 0", 13),
        ]))
    return box("RpgStrip", "Top: 12, Left: 12, Width: %d, Height: %d" % (STRIP_CELLS * (STRIP_W + 4), STRIP_H), None, None, "Left", cells)


def turn():
    return box("RpgTurn", "Top: %d, Left: 12, Width: 320, Height: 28" % (12 + STRIP_H + 6), PANEL, None, "Full", [
        label("RpgTurnName", "Left: 8, Right: 8, Top: 0, Bottom: 0", 15, GOLD),
    ])


def banner():
    return box("RpgBanner", "Top: 110, Left: 0, Right: 0, Height: 48", None, False, "Full", [
        label("RpgBannerText", "Full: 0", 30, "#ffffff", ", HorizontalAlignment: Center"),
    ])


def bar_track(id_, top, height, back, fill, loss=None):
    body = []
    if loss:
        body.append(box(id_ + "Loss", "Left: 0, Top: 0, Width: %d, Height: %d" % (BAR_W - 16, height), loss))
    body.append(box(id_, "Left: 0, Top: 0, Width: %d, Height: %d" % (BAR_W - 16, height), fill))
    return box(id_ + "Back", "Left: 8, Top: %d, Width: %d, Height: %d" % (top, BAR_W - 16, height), back, None, "Full", body)


def party():
    rows = []
    for i in range(PARTY_ROWS):
        p = "RpgP%d" % i
        rows.append(box(p, "Height: %d, Bottom: 4" % ROW_H, PANEL, i == 0, "Full", [
            box(p + "On", "Left: 0, Top: 0, Width: 4, Bottom: 0", GOLD, False),
            label(p + "Name", "Left: 10, Top: 3, Width: 150, Height: 18", 14),
            label(p + "Text", "Left: 160, Top: 3, Width: 90, Height: 18", 13, "#dfe7ef"),
            label(p + "Pop", "Left: 248, Top: 3, Width: 50, Height: 18", 14, "#ff6b5a"),
            bar_track(p + "Hp", 24, 10, "#3a1414", "#d43a3a", "#f0f0f0"),
            bar_track(p + "Mp", 37, 6, "#14203a", "#4a8cff"),
            bar_track(p + "Sig", 46, 5, "#2e2610", GOLD),
        ]))
    return box("RpgParty", "Bottom: 12, Left: 12, Width: %d, Height: %d" % (PARTY_W, PARTY_ROWS * (ROW_H + 4)), None, None, "Top", rows)


def keys():
    slots = []
    for i in range(KEYS):
        k = "RpgK%d" % i
        slots.append(box(k, "Width: %d, Height: %d, Right: 4" % (KEY_W, KEY_W), CELL, None, "Full", [
            box(k + "Sel", "Full: 0", GOLD + "(0.4)", False),
            label(k + "Key", "Left: 4, Top: 2, Width: 20, Height: 14", 12, GOLD),
            label(k + "Name", "Left: 3, Right: 3, Top: 18, Height: 32", 12, "#ffffff", ", Wrap: true, WrapMaxLines: 2"),
            label(k + "Cost", "Left: 4, Right: 3, Bottom: 2, Height: 14", 11, "#9fc4ff"),
            box(k + "Off", "Full: 0", "#000000(0.55)", False),
        ]))
    card = box("RpgCard", "Left: 0, Top: 0, Width: %d, Height: %d" % (KEYS * (KEY_W + 4), CARD_H), PANEL, None, "Full", [
        label("RpgCardName", "Left: 10, Top: 4, Width: 420, Height: 20", 16, GOLD),
        label("RpgPotions", "Left: %d, Top: 4, Width: 200, Height: 20" % (KEYS * (KEY_W + 4) - 210), 13, "#ffb3b3"),
        label("RpgCardText", "Left: 10, Top: 25, Width: %d, Height: 18" % (KEYS * (KEY_W + 4) - 20), 13, "#dfe7ef"),
        label("RpgCardNote", "Left: 10, Top: 44, Width: %d, Height: 18" % (KEYS * (KEY_W + 4) - 20), 13, "#9fc4ff"),
    ])
    row = box("RpgKeys", "Left: 0, Top: %d, Width: %d, Height: %d" % (CARD_H + 6, KEYS * (KEY_W + 4), KEY_W), None, None, "Left", slots)
    return box("RpgBar", "Bottom: 12, Left: %d, Width: %d, Height: %d" % (KEYS_LEFT, KEYS * (KEY_W + 4), CARD_H + 6 + KEY_W), None, False, "Full", [card, row])


def plates():
    boxes = []
    for i in range(7):
        boxes.append(box("RpgQ%d" % i, "Left: 0, Top: 0, Width: 120, Height: 24", PANEL, False, "Full", [
            label("RpgQ%dText" % i, "Left: 6, Right: 4, Top: 0, Bottom: 0", 13),
        ]))
    return box("RpgPlates", "Left: 0, Top: 0, Right: 0, Bottom: 0", None, None, "Full", boxes)


os.makedirs(OUT, exist_ok=True)
NOTE = "GENERATED by tools/hud_ui.py; edit it there. Shown by dev.fragment.rpg.world.BattleHud."
write("Strip.ui", ["The turn strip (top left): who acts this round, in order; the one acting is lit.", NOTE], strip())
write("Turn.ui", ["The corner panel under the strip: whose turn it is.", NOTE], turn())
write("Banner.ui", ["A line across the top: the name of the skill being used, a Signature's title, the result.", NOTE], banner())
write("Party.ui", ["The party panel (bottom left): each member's health (its lost part drains), mana and Signature charge.", NOTE], party())
write("Bar.ui", ["The skill bar (bottom) and its card: keys 1 to 6 the skills, 7 Guard, 8 the Signature, 9 a potion. It slides",
                 "up when a party member must choose and away when they have. " + NOTE], keys())
write("Plates.ui", ["Check 4 only: seven boxes the Java places where the battle camera should show the seats, beside the",
                    "units' own nameplates, to see which way of drawing a unit's plate works. " + NOTE.replace("BattleHud", "Checks.PlateHud")], plates())
print("wrote", sorted(os.listdir(OUT)))
