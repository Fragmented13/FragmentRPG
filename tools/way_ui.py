#!/usr/bin/env python3
"""What the screen shows while a journey is walked, and the map of it: a storybook's hand (torn paper, brass, wood, things built of blocks), told apart
from the fight's slate. Every picture is built by design/render/map6.py, which writes them and their sizes; this writes the markup and the places:

    python3 tools/way_ui.py                 the .ui files beside the textures (assets/Common/UI/Custom/Hud/FragmentRPG/Way) and rpg/way.json
    python3 tools/way_ui.py check           says whether what is committed is what this makes

    Row.ui     the marks: a compass with the piece of what waits in it, its needle, its words; one for each way of a fork
    Line.ui    the strip: one thing to do now, or what has just happened, with its piece; it rolls up into the mark when it is no news any more
    Told.ui    what is counted in the place he is in, on a small tag
    Found.ui   something found: the thing itself, large
    Hand.ui    what F does where he stands
    Band.ui    the four of them: a head and a line of health; a whole plate where it matters
    Purse.ui   gold, food and potions; and the key of the map
    Fork.ui    the ways of a fork, a sheet each
    Map.ui     the map of the land (world/MapHud); all others are world/WayHud's

Only constructs the client has been seen to take are used (tech notes, check 11): a Group with a texture or a 9-slice, a Label's style, anchors, Visible.
One root a file. The numbers are in units of ours, of which the screen has 1920 / Z by 1080 / Z (tools/zoom.py; the map has a zoom of its own): Mark, in group and label, turns
them into the client's. The screen may be narrower than 16 to 9, so what stands in the middle names no side.
"""
import json
import os
import sys

from PIL import ImageFont

import zoom

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Way")
DATA = os.path.join(REPO, "src", "main", "resources", "rpg", "way.json")
FONT = "/home/claude/fragment-fishing/fishlab/fonts/NunitoSans-Bold.ttf"          # the client's own text face (2% narrower than the client draws it)

INK, SOFT, RED, CREAM, GOLD = "#3a1a14", "#7a4a30", "#a02418", "#fff2d4", "#ffd36b"          # on paper; on the land, wood and brass
PAD = 8

# ---- places on a screen 1080 / Z units high, 1920 / Z wide
SW, SH = (int(round(v)) for v in zoom.screen())
MARK_W, MARK_H, MARK_TOP = 320, 126, 10
RING, RING_TOP, PIN_FOOT = 76, 2, 20                        # the compass; how far under its middle the foot of the piece stands
NEEDLE, ORBIT = 28, 36
TAG_TOP, TAG_H, TAG_PX = 86, 28, 18
LINE_TOP, LINE_H, LINE_PX, LINE_LEFT, LINE_RIGHT = 142, 56, 27, 92, 40
TOLD_TOP, TOLD_H, TOLD_PX = 214, 28, 18
FOUND_W, FOUND_H, FOUND_TOP, FOUND_PX, FOUND_NUM = 430, 104, 262, 26, 34
HAND_W, HAND_H, HAND_BOTTOM, HAND_NAME, HAND_PX = 660, 112, 80, 24, 20
ROWS, ROW_Y, ROW_H, HEAD, FACE = 4, 13, 75, 62, 50          # the rows are the fight's own (rpg/hud.json RpgParty), so that nothing jumps when a fight begins
FULL_W, FULL_H, NAME_PX, HP_PX, EVE_PX = 300, 56, 20, 21, 18
PURSE_H, PURSE_PX = 56, 24
CARD_H, CARD_NAME, CARD_PX, WIDE, MID, SLIM, CARD_GAP, CARD_BOTTOM, CARDS = 194, 28, 21, 580, 520, 424, 22, 24, 4      # (two ways, three, four)
BAND_UP, PURSE_UP = CARD_BOTTOM + CARD_H + 10, CARD_BOTTOM + CARD_H + 24 - (16 - PAD)      # how far they step up while a fork's sheets are out
MAP_LINE, MAP_DAY, MAP_GOT = 26, 28, 17
MAP_SH = int(round(zoom.screen(zoom.of("RpgMap"))[1]))      # how high the screen is on which the map lies
CLOUDS, SIDES, OLD, GOTS = 14, 4, 9, 2                      # (the ways of a split; the ways of forks behind that were not taken)


NOW = [zoom.Z]                                              # the zoom of the file that is being written


def anchored(places):
    """A place in units of ours, as the client is told it."""
    return ", ".join("%s: %d" % (n, zoom.out(v, NOW[0])) for n, v in places)


def group(id_, anchor, *children, bg=None, visible=None):
    lines = ["Group #%s {" % id_, "  Anchor: (%s);" % anchored(anchor), "  LayoutMode: Full;"]
    if bg:
        lines.append("  Background: %s;" % bg)
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    for c in children:
        lines.append("")
        lines += ["  " + l if l else "" for l in c.split("\n")]
    return "\n".join(lines + ["}"])


def label(id_, anchor, px, colour, align=None, visible=None, outline=False, text=""):
    # a label that begins at the left names no alignment, as the fight's panels leave it out; ink on paper has no outline
    side = " HorizontalAlignment: %s," % align if align else ""
    line = " OutlineColor: #000000(0.6)," if outline else ""
    lines = ["Label #%s {" % id_, "  Anchor: (%s);" % anchored(anchor),
             "  Style: (FontSize: %d, TextColor: %s,%s RenderBold: true,%s VerticalAlignment: Center);" % (zoom.type_(px, NOW[0]), colour, line, side),
             '  Text: "%s";' % text]
    if visible is not None:
        lines.append("  Visible: %s;" % ("true" if visible else "false"))
    return "\n".join(lines + ["}"])


def at(**k):
    return [(n[0].upper() + n[1:], v) for n, v in k.items()]


class Ui:
    def __init__(self, data):
        self.p, self.map = data["pieces"], data["map"]

    def pic(self, name):
        return '"%s.png"' % name

    def sliced(self, name):
        return '(TexturePath: "%s.png", Border: %d)' % (name, self.p[name]["border"])

    # ---- the marks
    def mark(self, id_):
        c, n = MARK_W // 2, self.p["PinFight"]["w"]
        foot = self.map["foot"]["Pin"]
        mid = RING_TOP + RING // 2
        return group(id_ + "Mark", at(left=(SW - MARK_W) // 2, top=MARK_TOP, width=MARK_W, height=MARK_H),
                     group(id_ + "Ring", at(left=c - RING // 2, top=RING_TOP, width=RING, height=RING), bg=self.pic("Compass")),
                     group(id_ + "Picture", at(left=int(round(c - foot[0])), top=int(round(mid + PIN_FOOT - foot[1])), width=n, height=n), bg=self.pic("PinFight")),
                     group(id_ + "Needle", at(left=c - NEEDLE // 2, top=mid - ORBIT - NEEDLE // 2, width=NEEDLE, height=NEEDLE), bg=self.pic("Needle00")),
                     group(id_ + "Tag", at(left=c - 80 - PAD, top=TAG_TOP - PAD, width=160 + 2 * PAD, height=TAG_H + 2 * PAD), bg=self.sliced("Tag")),
                     label(id_ + "Text", at(left=0, top=TAG_TOP, width=MARK_W, height=TAG_H - 1), TAG_PX, INK, "Center"),
                     visible=False)

    def row(self):
        return group("RpgWayRow", at(top=0, width=SW, height=MARK_TOP + MARK_H), *[self.mark("RpgWay" + w) for w in ("", "A", "B", "C")])

    # ---- one thing to do now
    def line(self):
        n, foot = self.p["PinFight"]["w"], self.map["foot"]["Pin"]
        w = 420
        return group("RpgWayLine", at(top=LINE_TOP - PAD - 22, width=w + 2 * PAD, height=LINE_H + 2 * PAD + 22),
                     group("RpgWayPlate", at(left=0, top=22, right=0, bottom=0), bg=self.sliced("Strip")),
                     group("RpgWayPic", at(left=PAD + 8, top=22 + PAD + LINE_H - 14 - int(round(foot[1])), width=n, height=n), bg=self.pic("PinFight")),
                     label("RpgWayNow", at(left=PAD + LINE_LEFT, top=22 + PAD, right=PAD + 8, height=LINE_H - 2), LINE_PX, INK),
                     visible=False)

    def told(self):
        return group("RpgWayTold", at(top=TOLD_TOP - PAD, width=200 + 2 * PAD, height=TOLD_H + 2 * PAD),
                     group("RpgWayToldPlate", at(full=0), bg=self.sliced("Tag")),
                     label("RpgWaySaid", at(left=PAD, top=PAD, right=PAD, height=TOLD_H - 1), TOLD_PX, INK, "Center"),
                     visible=False)

    def found(self):
        g = self.p["GoodGold"]["w"]
        return group("RpgWayFound", at(top=FOUND_TOP - PAD - 14, width=FOUND_W + 2 * PAD, height=FOUND_H + 2 * PAD + 14),
                     group("RpgWayFoundPlate", at(left=0, top=14, width=FOUND_W + 2 * PAD, height=FOUND_H + 2 * PAD), bg=self.pic("Found")),
                     group("RpgWayFoundPic", at(left=PAD + 16, top=8, width=g, height=g), bg=self.pic("GoodGold")),
                     label("RpgWayFoundNum", at(left=PAD + 122, top=14 + PAD + 12, width=290, height=42), FOUND_NUM, RED),
                     label("RpgWayFoundText", at(left=PAD + 122, top=14 + PAD + 54, width=296, height=34), FOUND_PX - 4, INK),
                     visible=False)

    def hand(self):
        tx = PAD + 76
        return group("RpgWayHand", at(bottom=HAND_BOTTOM - PAD, width=HAND_W + 2 * PAD, height=HAND_H + 2 * PAD),
                     group("RpgWayHandPlate", at(full=0), bg=self.pic("Hand")),
                     group("RpgWayKey", at(left=PAD + 22, top=PAD + (HAND_H - 40) // 2, width=40, height=40), bg=self.pic("KeyF")),
                     label("RpgWayName", at(left=tx, top=PAD + 12, width=HAND_W - 100, height=30), HAND_NAME, RED),
                     label("RpgWayDoesA", at(left=tx, top=PAD + 43, width=HAND_W - 100, height=25), HAND_PX, INK),
                     label("RpgWayDoesB", at(left=tx, top=PAD + 68, width=HAND_W - 100, height=25), HAND_PX, INK),
                     visible=False)

    # ---- the band
    def member(self, i):
        id_, y, q = "RpgWayP%d" % i, ROW_Y + ROW_H * i, (HEAD - FACE) // 2
        x = 16
        return group(id_, at(left=0, top=y, width=640, height=ROW_H),
                     group(id_ + "Plate", at(left=x + 34 - PAD, top=3 - PAD, width=FULL_W + 2 * PAD, height=FULL_H + 2 * PAD), bg=self.sliced("Strip"), visible=False),
                     label(id_ + "Name", at(left=x + 74, top=6, width=150, height=26), NAME_PX, INK, visible=False),
                     label(id_ + "Now", at(left=x + 206, top=6, width=112, height=26), HP_PX, RED, "End", visible=False),
                     group(id_ + "Bed", at(left=x + 1, top=HEAD + 1, width=60, height=9), bg=self.pic("HpBed")),
                     group(id_ + "Fill", at(left=x + 2, top=HEAD + 2, width=58, height=7), bg=self.pic("HpFill")),
                     group(id_ + "Face", at(left=x + q, top=q, width=FACE, height=FACE), bg=self.pic("Compass")),
                     group(id_ + "Ring", at(left=x, top=0, width=HEAD, height=HEAD), bg=self.pic("RingMage")),
                     group(id_ + "Eve", at(left=x + 34 + FULL_W + 6 - PAD, top=16 - PAD, width=200 + 2 * PAD, height=28 + 2 * PAD), bg=self.sliced("Tag"), visible=False),
                     label(id_ + "EveText", at(left=x + 34 + FULL_W + 6 + 14, top=16, width=240, height=27), EVE_PX, INK, visible=False),
                     visible=False)

    def band(self):
        h = ROW_Y + ROW_H * ROWS + 5                        # (what is moved from the code lies inside, by its Left and Top: the sides sent from there so far)
        return group("RpgWayBand", at(left=0, bottom=0, width=660, height=h + BAND_UP),
                     group("RpgWayBandIn", at(left=0, top=BAND_UP, width=660, height=h), *[self.member(i) for i in range(ROWS)]), visible=False)

    def purse(self):
        kids, x = [group("RpgWayPursePlate", at(full=0), bg=self.sliced("Strip"))], PAD + 20
        for n in ("Gold", "Food", "Potions"):
            kids.append(group("RpgWay" + n + "Pic", at(left=x, top=PAD + 11, width=34, height=34), bg=self.pic("Small" + n)))
            kids.append(label("RpgWay" + n, at(left=x + 40, top=PAD, width=52, height=PURSE_H - 2), PURSE_PX, INK))
            x += 92 if n == "Gold" else 76
        kids.append(group("RpgWayMapKey", at(left=x + 4, top=PAD + 8, width=40, height=40), bg=self.pic("Key2")))
        kids.append(label("RpgWayMapWord", at(left=x + 52, top=PAD, width=60, height=PURSE_H - 2), 21, INK, text="Map"))
        w = self.purse_w = x + 118 + PAD
        return group("RpgWayPurse", at(right=16 - PAD, bottom=16 - PAD, width=w, height=PURSE_H + 2 * PAD + PURSE_UP),
                     group("RpgWayPurseIn", at(left=0, top=PURSE_UP, width=w, height=PURSE_H + 2 * PAD), *kids), visible=False)

    # ---- a fork
    def card(self, i):
        id_ = "RpgWayC%d" % i
        n, foot = self.p["NowFight"]["w"], self.map["foot"]["Now"]
        tx = PAD + 158
        return group(id_, at(left=0, top=14, width=WIDE + 2 * PAD, height=CARD_H + 2 * PAD),
                     group(id_ + "Sheet", at(full=0), bg=self.pic("Wide")),
                     group(id_ + "Pic", at(left=PAD + 10, top=PAD + CARD_H - 26 - int(round(foot[1])), width=n, height=n), bg=self.pic("NowFight")),
                     label(id_ + "Name", at(left=tx, top=PAD + 14, width=WIDE - 172, height=34), CARD_NAME, RED),
                     *[label(id_ + "L%d" % k, at(left=tx, top=PAD + 49 + 26 * k, width=WIDE - 172, height=26), CARD_PX, INK) for k in range(5)],
                     visible=False)

    def fork(self):
        w = 4 * SLIM + 3 * CARD_GAP + 2 * PAD
        return group("RpgWayFork", at(bottom=CARD_BOTTOM - PAD, width=w, height=CARD_H + 2 * PAD + 14), *[self.card(i) for i in range(CARDS)], visible=False)

    # ---- the map
    def map_top(self):
        """It lies in the middle of the screen, a little low: its title's board stands over its upper edge."""
        return (MAP_SH - (self.map["sheet"][1] + 34 + 2 * PAD)) // 2 + 17

    def sheet(self):
        m, p = self.map, self.p
        sw, sh = m["sheet"]
        wx, wy = PAD + m["window"][0], PAD + 34 + m["window"][1]            # the title's board stands over the sheet's upper edge
        lw, lh = m["land"]
        half = p["LandWoodL"]["w"]
        kids = [group("RpgMapLandL", at(left=wx, top=wy, width=half, height=lh), bg=self.pic("LandWoodL")), group("RpgMapLandR", at(left=wx + lw - half, top=wy, width=half, height=lh), bg=self.pic("LandWoodR"))]
        kids += [group("RpgMapCloud%d" % i, at(left=wx, top=wy, width=p["CloudA0"]["w"], height=p["CloudA0"]["h"]), bg=self.pic("CloudA0"), visible=False) for i in range(CLOUDS)]
        most = max(sum(len(g) for g in l["pips"]) for l in m["lands"].values())
        kids += [group("RpgMapPip%d" % i, at(left=wx, top=wy, width=14, height=14), bg=self.pic("PipOff"), visible=False) for i in range(most)]
        kids.append(group("RpgMapHalo", at(left=wx, top=wy, width=p["Halo"]["w"], height=p["Halo"]["h"]), bg=self.pic("Halo"), visible=False))
        s, n, big = p["SideFight"]["w"], p["StopFight"]["w"], p["NowFight"]["w"]
        kids += [group("RpgMapTwig%d" % i, at(left=wx, top=wy, width=10, height=10), bg=self.pic("PipOff"), visible=False) for i in range(2 * OLD + 3 * SIDES)]
        kids += [group("RpgMapOld%d" % i, at(left=wx, top=wy, width=s, height=s), bg=self.pic("SideFight"), visible=False) for i in range(OLD)]
        kids += [group("RpgMapStop%d" % i, at(left=wx, top=wy, width=n, height=n), bg=self.pic("StopUnknown"), visible=False) for i in range(13)]
        for i in range(SIDES):                              # the ways of a split, as large as the stop in hand, with their names: he chooses by them
            id_ = "RpgMapWay%d" % i
            kids.append(group(id_, at(left=wx, top=wy, width=big, height=big), bg=self.pic("NowFight"), visible=False))
            kids.append(group(id_ + "Tag", at(left=wx, top=wy, width=big, height=30 + 2 * PAD), bg=self.sliced("Tag"), visible=False))
            kids.append(label(id_ + "Name", at(left=wx, top=wy, width=big, height=28), MAP_GOT + 2, INK, "Center", visible=False))
        kids += [group("RpgMapSeal%d" % i, at(left=wx, top=wy, width=30, height=30), bg=self.pic("SealWon"), visible=False) for i in range(13)]
        for i in range(13):                                 # what each brought: a small tag, up to two things with their numbers
            id_ = "RpgMapGot%d" % i
            parts = []
            for k in range(GOTS):
                parts.append(group(id_ + "Pic%d" % k, at(left=PAD + 5, top=PAD - 1, width=30, height=30), bg=self.pic("SmallGold")))
                parts.append(label(id_ + "Num%d" % k, at(left=PAD + 37, top=PAD, width=60, height=26), MAP_GOT + 1, INK))
            kids.append(group(id_, at(left=wx, top=wy, width=80 + 2 * PAD, height=28 + 2 * PAD), group(id_ + "Tag", at(full=0), bg=self.sliced("Tag")), *parts, visible=False))
        kids.append(group("RpgMapHere", at(left=wx, top=wy, width=52, height=66), group("RpgMapHerePin", at(full=0), bg=self.pic("Here")), group("RpgMapHereFace", at(left=9, top=8, width=34, height=34), bg=self.pic("Here")), visible=False))
        kids += [group("RpgMapFrameL", at(left=0, top=34, width=p["FrameL"]["w"], height=p["FrameL"]["h"]), bg=self.pic("FrameL")),
                 group("RpgMapFrameR", at(left=sw + 2 * PAD - p["FrameR"]["w"], top=34, width=p["FrameR"]["w"], height=p["FrameR"]["h"]), bg=self.pic("FrameR"))]
        t = p["TitleWood"]
        kids.append(group("RpgMapTitle", at(top=0, width=t["w"], height=t["h"]), bg=self.pic("TitleWood")))
        fy = 34 + PAD + m["window"][1] + lh + 30
        kids += [label("RpgMapDay", at(left=PAD + 104, top=fy, width=300, height=40), MAP_DAY, RED), label("RpgMapLine", at(left=PAD + 320, top=fy, width=sw - 640, height=40), MAP_LINE, INK, "Center"),
                 group("RpgMapKey", at(left=PAD + sw - 104 - 178, top=fy, width=40, height=40), bg=self.pic("Key2")), label("RpgMapFold", at(left=PAD + sw - 104 - 130, top=fy, width=150, height=40), 21, SOFT)]
        return group("RpgMap", at(top=self.map_top(), width=sw + 2 * PAD, height=sh + 34 + 2 * PAD), *kids, visible=False)

    def drawn(self, make, root):
        """A file's body, written at the zoom of its root."""
        NOW[0] = zoom.of(root)
        try:
            return make()
        finally:
            NOW[0] = zoom.Z

    def files(self):
        made = "GENERATED by tools/way_ui.py; edit it there. Shown by dev.fragment.rpg.world."
        said = {"Row": ("The marks: what waits, or each way of a fork.", self.row(), "WayHud"), "Line": ("One thing to do now, or what has just happened.", self.line(), "WayHud"),
                "Told": ("What is counted in the place he is in.", self.told(), "WayHud"), "Found": ("Something found.", self.found(), "WayHud"), "Hand": ("What F does where he stands.", self.hand(), "WayHud"),
                "Band": ("The four of them on foot.", self.band(), "WayHud"), "Purse": ("What they carry, and the key of the map.", self.purse(), "WayHud"),
                "Fork": ("The ways of a fork, a sheet each.", self.fork(), "WayHud"), "Map": ("The map of the land.", self.drawn(self.sheet, "RpgMap"), "MapHud")}
        return {n + ".ui": "// %s %s%s.\n%s\n" % (words, made, who, body) for n, (words, body, who) in said.items()}


def widths():
    """How wide each letter is, a share of the size, as the client's face has it."""
    f = ImageFont.truetype(FONT, 1000)
    return {chr(c): round(f.getlength(chr(c)) / 1000, 4) for c in range(32, 127)}


def layout(d):
    p, m = d["pieces"], d["map"]
    return {"about": "The walk's screen and its map. pieces and map: written by design/render/map6.py export; the rest by tools/way_ui.py: where things stand (in units of ours: tools/zoom.py), the letters' widths.",
            "zoom": {"all": zoom.Z, "map": zoom.of("RpgMap")}, "pieces": p, "map": m,
            "mark": {"w": MARK_W, "h": MARK_H, "top": MARK_TOP, "row": MARK_TOP + RING_TOP + RING // 2, "mid": RING_TOP + RING // 2, "orbit": ORBIT, "needle": NEEDLE},
            "tag": {"top": TAG_TOP - PAD, "h": TAG_H + 2 * PAD, "pad": PAD, "px": TAG_PX, "least": 90, "side": 13},
            "line": {"top": LINE_TOP - PAD - 22, "h": LINE_H + 2 * PAD + 22, "pad": PAD, "px": LINE_PX, "least": 240, "left": LINE_LEFT, "right": LINE_RIGHT, "rolled": 96},
            "told": {"top": TOLD_TOP - PAD, "up": LINE_TOP - PAD, "h": TOLD_H + 2 * PAD, "pad": PAD, "px": TOLD_PX, "least": 90, "side": 16},
            "found": {"left": PAD + 16, "top": 8, "text": 296, "num": FOUND_NUM, "px": FOUND_PX - 4},
            "hand": {"w": HAND_W, "h": HAND_H, "bottom": HAND_BOTTOM, "text": HAND_W - 100, "name": HAND_NAME, "px": HAND_PX},
            "band": {"w": 660, "h": ROW_Y + ROW_H * ROWS + 5, "top": BAND_UP, "rows": ROWS, "x": 16, "head": HEAD, "small": [17, HEAD + 1, 60, 9], "full": [90, 36, 228, 13], "plate": [16 + 34 - PAD, 3 - PAD, FULL_W + 2 * PAD, FULL_H + 2 * PAD], "first": 60 + 2 * PAD, "nameRoom": 146, "name": NAME_PX, "eve": EVE_PX, "eveLeft": 16 + 34 + FULL_W + 6 - PAD, "eveTop": 16 - PAD, "eveH": 28 + 2 * PAD, "pad": PAD},
            "purse": {"px": PURSE_PX, "top": PURSE_UP, "w": 0, "h": PURSE_H + 2 * PAD},
            "fork": {"wide": WIDE, "mid": MID, "slim": SLIM, "h": CARD_H, "low": 136, "gap": CARD_GAP, "pad": PAD, "room": 4 * SLIM + 3 * CARD_GAP + 2 * PAD, "top": 14, "raised": 0, "text": 158, "end": 22, "textSlim": 114, "endSlim": 18, "name": CARD_NAME, "px": CARD_PX, "lines": 5},
            "sheet": {"top": (MAP_SH - (m["sheet"][1] + 34 + 2 * PAD)) // 2 + 17, "w": m["sheet"][0] + 2 * PAD, "h": m["sheet"][1] + 34 + 2 * PAD, "x": PAD + m["window"][0], "y": PAD + 34 + m["window"][1], "got": MAP_GOT + 1, "name": MAP_GOT + 2, "line": MAP_LINE, "room": m["sheet"][0] - 640, "gone": MAP_SH + 20},
            # what the screen is made of, for tools/hud_proof.py: no two of these may lie over one another
            "screen": ["RpgWayPlate", "RpgWayToldPlate", "RpgWayFoundPlate", "RpgWayHandPlate", "RpgWayPursePlate"] + ["RpgWayC%dSheet" % i for i in range(CARDS)] + ["RpgWay%s%s" % (w, x) for w in ("", "A", "B", "C") for x in ("Ring", "Tag")] + ["RpgWayP%dPlate" % i for i in range(ROWS)],
            "letters": widths()}


def main(argv):
    d = json.load(open(DATA, encoding="utf-8"))
    ui = Ui(d)
    files = ui.files()
    d = layout(d)
    d["purse"]["w"] = ui.purse_w
    text = "{\n" + ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in d.items()) + "\n}\n"
    bad = []
    for name, s in list(files.items()) + [("way.json", text)]:
        assert name == "way.json" or all(ord(c) < 128 for c in s)
        at_ = DATA if name == "way.json" else os.path.join(OUT, name)
        if argv[:1] == ["check"]:
            if not os.path.exists(at_) or open(at_, encoding="utf-8").read() != s:
                bad.append(name)
            continue
        with open(at_, "w", encoding="utf-8") as f:
            f.write(s)
    if argv[:1] == ["check"]:
        print("differs: " + ", ".join(bad) if bad else "as made")
        return 1 if bad else 0
    for f in os.listdir(OUT):
        if f.endswith(".ui") and f not in files:
            os.remove(os.path.join(OUT, f))
    print("wrote", len(files), "files and way.json; the marks' row is at", d["mark"]["row"], "; elements:", sum(s.count(" {\n") for s in files.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
