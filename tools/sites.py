#!/usr/bin/env python3
"""Draws what stands at each kind of stop and writes it to src/main/resources/rpg/sites.json, a step a line: python3 tools/sites.py.
Every clearing lies the same way: the road comes in from the west and leaves by the east, a fight is seen from the south. put(what,
right, ahead, face): right is south, ahead is east, in blocks from the middle; "@role" is the land's own dress (rpg/lands.json), "#name"
one of the builds drawn in letters below (rows from north to south, layers from the ground up). world/SitePlans.java reads it."""
import json, os

import tower

B, S = {}, {}


def build(name, middle, keys, layers, low=1):
    B[name] = {"middle": middle, "low": low, "keys": keys, "layers": layers}


def put(what, r, a, face=None, **k):
    s = {"put": what, "at": [r, a]}
    if face:
        s["face"] = face
    s.update(k)
    return s


def scatter(what, n, near, far, r=0, a=0, high=None):
    s = {"scatter": what, "n": n, "at": [r, a], "use": [near, far]}
    if high is not None:
        s["high"] = high
    return s


def site(name, steps, like=None, stand=None, **places):
    o = {}
    if like:
        o["like"] = like
    if stand:
        o["stand"] = stand
    o["steps"] = steps
    if places:
        o["places"] = {k.replace("__", ":"): v for k, v in places.items()}
    S[name] = o


# "lit>dark": a lamp is one of two blocks. Gold means "come here", and only what is next says it (world/Lights.java); what is dangerous burns cold or not at all
FIRE, COLD, GOLD, SMOKE = "Fragment_Rpg_Fire>Deco_Campfire_Off", "Fragment_Rpg_Coldfire>Deco_Campfire_Off", "Rock_Crystal_Yellow_Block>Soil_Ash", "Fragment_Rpg_Smoke>"
POT, GLOW, GLINT = "Fragment_Rpg_Pot", "Fragment_Rpg_Glow", "Fragment_Rpg_Glint"

# ------------------------------------------------------------------------------------------------ builds
build("felled", [1, 6], {"B": "@bark", "m": "@moss", "f": "@mushroom", "r": "@bark"}, [
    ["r BBBBBBBBBBBB", "BBBBBBBBBBBBBB", "rr            "],
    ["BBBBBBBBBBBBB ", "BBBBBBBBBBBB  ", " r            "],
    ["BBmm fm  m    ", "BB  m   mf    "],
    [" r            ", "r             "]])
build("blocked", [4, 0], {"B": "@bark", "m": "@moss", "f": "@mushroom"}, [
    ["B ", "BB", "BB", "BB", "BB", "BB", "BB", "BB", " B"],
    ["B ", "BB", "BB", "BB", "BB", "BB", "BB", "B ", "  "],
    ["  ", "m ", " B", "fm", " m", "Bm", "m ", "  ", "  "],
    ["  ", "  ", " B", "  ", "  ", "  ", "  ", "  ", "  "]])
build("ruinwall", [0, 8], {"W": "@brick", "H": "@half", "S": "@smooth", "v": "@moss"}, [
    ["WWWWWWWWWWWWWWWWW", "H   W    H  H W  "],
    ["WWWWW  WWWWW WWWW", "    W         W  "],
    ["WWWWW  WWWWW  WWW", "    W         H  "],
    ["WWWWWSSWWWW    WW", "    H            "],
    [" WWWWWWWWH      W", ""],
    ["  WWWv WH       v", ""],
    ["  vWv  v         ", ""]])
build("lookrock", [1, 2], {"W": "@wild", "h": "@half", "m": "@moss"}, [
    [" WWW ", "WWWWW", "WWWW ", " hW  "],
    [" WWW ", " WWWW", "  W  "],
    [" m   ", "     "]])
build("lookout", [1, 1], {"P": "@plank", "b": "@beam", "F": "@fence", "L": "@ladder@S", "x": "Furniture_Flag_Small_Red", "l": "@lantern", "B": "@barrel"}, [
    ["b b", "   ", "bbb", " L "], ["b b", "   ", "bbb", " L "], ["b b", "   ", "bbb", " L "],
    ["PPP", "PPP", "PPP", " L "], ["FFF", "  F", "   "], ["x l", "   ", "   "]])
build("post", [0, 0], {"b": "@beam", "l": "@lantern", "S": "@brick"}, [["S"], ["b"], ["b"], ["l"]])
build("lamppost", [0, 0], {"F": "@beam", "l": "@lantern"}, [["F"], ["F"], ["l"]])
build("banner", [0, 0], {"b": "@beam", "F": "@fence", "R": "Furniture_Human_Ruins_Banner@S"}, [["F"], ["F"], ["F"], ["F"], ["x"]] and [["b"], ["b"], ["b"], ["b"]])
build("stall", [1, 2], {"b": "@beam", "P": "@plank", "R": "Cloth_Roof_Hide_Flat", "l": "@lantern", "B": "@barrel", "C": "@crate"}, [
    ["b B b", "     ", "PPPPP"], ["b   b", "     ", "     "], ["b l b", "     ", "     "], ["RRRRR", "RRRRR", "RRRRR"]])
build("brazier", [1, 1], {"S": "@brick", "h": "@half", "f": COLD}, [[" h ", "hSh", " h "], ["   ", " S ", "   "], ["   ", " f ", "   "]])
build("coldpost", [0, 0], {"S": "@brick", "s": "@smooth", "c": COLD}, [["S"], ["S"], ["s"], ["c"]])
# what is raised over a stop, to be seen from the one before: foot, shaft (as often as it takes) and head
build("beacon.foot", [2, 2], {"S": "@brick", "h": "@half", "P": "@pillar", "m": "@moss"}, [
    [" SSS ", "SSSSS", "SSSSS", "SSSSS", " SSS "], [" hhh ", "hSSSh", "hSSSh", "hSSSh", " hhh "], ["  m  ", " PSP ", " SSS ", " PSP ", "     "]])
build("beacon.shaft", [1, 1], {"S": "@brick", "s": "@smooth", "P": "@pillar"}, [["PSP", "SSS", "PSP"], ["PSP", "SSS", "PSP"], ["PSP", "SSS", "PSP"], ["sss", "sss", "sss"]])
build("beacon.head", [2, 2], {"s": "@smooth", "P": "@pillar", "g": GOLD, "h": "@half", "F": FIRE, "K": SMOKE}, [
    [" sss ", "sssss", "sssss", "sssss", " sss "], ["P   P", "  g  ", " ggg ", "  g  ", "P   P"], ["P   P", " ggg ", " ggg ", " ggg ", "P   P"], ["P   P", " ggg ", " ggg ", " ggg ", "P   P"],
    ["P   P", "  g  ", " ggg ", "  g  ", "P   P"], ["sssss", "sssss", "sssss", "sssss", "sssss"], ["     ", " hhh ", " hFh ", " hhh ", "     "], ["     ", "     ", "  K  ", "     ", "     "]])
# the wood's: a great lantern on a trunk, among the crowns
build("treelight.foot", [1, 1], {"T": "@bark", "b": "@beam"}, [[" T ", "TTT", " T "], [" b ", "bTb", " b "]])
build("treelight.shaft", [0, 0], {"T": "@bark"}, [["T"], ["T"]])
build("treelight.head", [2, 2], {"T": "@bark", "P": "@plank", "b": "@beam", "g": GOLD, "K": SMOKE}, [
    ["  b  ", "  b  ", "bbTbb", "  b  ", "  b  "], [" PPP ", "PPPPP", "PPTPP", "PPPPP", " PPP "], [" bgb ", "bgggb", "ggTgg", "bgggb", " bgb "], [" bgb ", "bgggb", "ggTgg", "bgggb", " bgb "],
    [" bgb ", "bgggb", "ggTgg", "bgggb", " bgb "], ["PPPPP", "PPPPP", "PPTPP", "PPPPP", "PPPPP"], [" PPP ", "PPPPP", "PPPPP", "PPPPP", " PPP "], ["  P  ", " PPP ", "PPPPP", " PPP ", "  P  "], ["     ", "     ", "  K  ", "     ", "     "]])
build("mast.foot", [1, 1], {"S": "@wild", "b": "@beam", "B": "@barrel"}, [["SSB", "SbS", " S "]])
build("mast.shaft", [0, 0], {"b": "@beam"}, [["b"], ["b"]])
build("mast.head", [1, 2], {"b": "@beam", "f": "@fence@E", "l": "@hang", "L": "@lantern"}, [["     ", "l b l", "     "], ["     ", "ffbff", "     "], ["  l  ", "  b  ", "  l  "], ["  f  ", "  b  ", "  f  "], ["     ", "  L  ", "     "]])
build("pole.foot", [0, 0], {"b": "@beam"}, [["b"], ["b"]])
build("pole.shaft", [0, 0], {"b": "@beam"}, [["b"], ["b"]])
build("pole.head", [0, 1], {"b": "@beam", "f": "@fence@E", "l": "@hang", "L": "@lantern"}, [[" bl"], [" bf"], [" L "]])
build("needle.foot", [1, 1], {"S": "@brick", "s": "@smooth"}, [["SSS", "SSS", "SSS"], [" S ", "SsS", " S "]])
build("needle.shaft", [0, 0], {"s": "@smooth", "S": "@brick"}, [["S"], ["s"]])
build("needle.head", [1, 1], {"s": "@smooth", "g": GOLD, "h": "@half"}, [["   ", " s ", "   "], [" h ", "hgh", " h "], ["   ", " g ", "   "], ["   ", " h ", "   "]])
def banner(name, cloth, sign, wide):
    """A mast with a cloth across the way, its face to the west where one comes from: so many blocks wide, a sign in its middle, two tails."""
    n, mid = wide, wide // 2
    row = lambda cells: [("C" if c == "C" else "E" if c == "E" else " ") + ("b" if k == mid else " ") for k, c in enumerate(cells)]
    tails, full, mark = ["C" if k != mid else " " for k in range(n)], ["C"] * n, ["E" if k == mid else "C" for k in range(n)]
    build(name + ".foot", [1, 1], {"S": "@wild", "b": "@beam"}, [["SSS", "SbS", "SSS"], [" S ", "Sb ", " S "]])
    build(name + ".shaft", [0, 0], {"b": "@beam"}, [["b"], ["b"]])
    build(name + ".head", [mid, 1], {"b": "@beam", "C": cloth, "E": sign}, [row(tails), row(full), row(mark), row(mark) if wide > 3 else row(full), row(full), [" b"] * n, [" b" if k == mid else "  " for k in range(n)]])


banner("warmast", "Cloth_Block_Wool_Red", "Cloth_Block_Wool_White", 3)
banner("dreadmast", "Cloth_Block_Wool_Black", "Cloth_Block_Wool_Red", 5)
build("menhir", [1, 1], {"W": "@wild", "s": "@turf"}, [["WWW", "WWW", " W "], ["WWW", "WWW", "   "], ["WWW", "WWW", "   "], ["WWW", " WW", "   "], [" WW", " WW", "   "], [" WW", " W ", "   "], [" Ws", "   ", "   "], [" s ", "   ", "   "]])
build("menhirlow", [0, 1], {"W": "@wild", "s": "@turf"}, [["WWW", " WW"], ["WW ", " W "], ["WW ", "   "], ["Ws ", "   "], ["s  ", "   "]])
build("trilith", [0, 3], {"W": "@wild", "s": "@turf"}, [["WW   WW", "WW   WW"], ["WW   WW", "WW   WW"], ["WW   WW", " W   WW"], ["WW   WW", " W   W "], ["WW   WW", " W   W "], ["WW   WW", " W   W "], ["WWWWWWW", "WWWWWWW"], [" WWWWW ", "ssssWWs"], [" s sss ", "       "]])
build("mineframe", [1, 2], {"b": "@beam", "l": "@lantern", "P": "@plankhalf"}, [
    ["b   b", "b   b"], ["b   b", "b   b"], ["b   b", "b   b"], ["bbbbb", "bbbbb"], ["     ", "l   l"]])
build("prop", [0, 1], {"b": "@beam"}, [["b b"], ["b b"], ["b b"], ["bbb"]])
build("tower", [4, 4], {"W": "@brick", "S": "@smooth", "R": "@brick", "H": "@half", "P": "@plank", "N": "@stair@S", "s": "@stair@N", "B": "@brick", "L": "@lantern", "F": "Furniture_Flag_Orange"},
      json.loads(tower.LAYERS))
build("cairn", [1, 1], {"S": "@wild", "h": "@half", "c": "@candle"}, [[" S ", "SSS", " S "], [" h ", " Sh", "   "], ["   ", " c ", "   "]])
def mass(heights, top="g", wall="W", caves=(), more=None):
    """A rock from the heights of its columns (rows from north to south, two digits a column with a blank between): walls below, top on its highest block. caves: cells that are cleared (layer, row, column); more: single letters {(layer, row, column): letter}."""
    rows = [[int(v) for v in r.split()] for r in heights]
    n = max(max(r) for r in rows)
    more = more or {}
    n = max([n] + [k[0] for k in more])
    out = []
    for y in range(1, n + 1):
        layer = []
        for i, r in enumerate(rows):
            layer.append("".join(more.get((y, i, j)) or ("." if (y, i, j) in caves else " " if h < y else top if h == y else wall) for j, h in enumerate(r)))
        out.append([l.rstrip() for l in layer])
    return out


# the den of the wolves: a hill with a dark mouth to the south, skulls over it, and something awake inside
build("wolfden", [5, 5], {"W": "@wild", "g": "@turf", "k": "Deco_Bone_Skulls", "e": "Fragment_Rpg_Den_Eyes", "c": "@glowcap"}, mass(
    ["0 0 2 4 5 5 4 3 2 0 0", "0 3 5 6 7 7 6 5 3 2 0", "2 4 6 7 7 8 7 6 5 3 1", "3 5 6 6 6 6 6 6 5 4 2", "2 4 5 5 5 5 5 5 4 3 1", "1 3 4 4 4 4 4 4 3 2 0", "0 2 3 0 0 0 0 3 2 1 0"],
    caves={(y, r, c) for y in (1, 2, 3) for r in (3, 4, 5) for c in (3, 4, 5, 6)}, more={(1, 4, 4): "e", (5, 5, 3): "k", (5, 5, 6): "k", (3, 6, 7): "c", (4, 6, 2): "k"}))
# where a rope gave way: a sheer face with a ledge, a peg at its top with what is left of the rope
build("cliff", [4, 5], {"W": "@wild", "g": "@turf", "r": "Deco_Rope", "b": "@beam@5", "n": "Deco_Nest", "h": "@half"}, mass(
    ["4 6 7 8 9 9 8 8 9 8 7 5 3", "3 5 7 8 9 9 9 8 8 7 6 4 2", "2 4 6 8 9 10 9 8 8 6 5 3 2", "2 3 5 7 9 9 9 8 5 5 4 2 1", "1 2 3 0 0 0 0 1 3 3 2 1 0"],
    more={(10, 3, 5): "b", (10, 4, 5): "b", (9, 4, 5): "r", (8, 4, 5): "r", (7, 4, 5): "r", (6, 4, 5): "r", (5, 4, 5): "r", (6, 3, 8): "n"}))
# where water wells from the rock: a cleft with water falling out of it into a basin, and the basin's rim
build("springrock", [3, 5], {"W": "@wild", "g": "@turf", "w": "water", "f": "Fragment_Rpg_Spring_Fall", "h": "@half", "s": "@smooth", "v": "@vine", "l": "Plant_Flower_Water_White"}, mass(
    ["0 3 5 6 6 7 7 6 5 3 0", "2 4 5 6 5 5 6 6 5 4 2", "3 4 4 4 1 1 1 4 4 3 1", "1 2 1 1 1 1 1 1 1 2 1", "0 0 1 1 1 1 1 1 1 0 0"],
    more={**{(1, 2, c): "w" for c in (4, 5, 6)}, **{(1, 3, c): "w" for c in (3, 4, 5, 6, 7)}, **{(1, 3, c): "s" for c in (2, 8)}, **{(1, 4, c): "s" for c in range(2, 9)}, (2, 2, 5): "f", (2, 3, 3): "l", (2, 3, 7): "l"}))
# where a deserter hides: a hide on four poles, a bed of straw, what he carries
build("hideout", [2, 3], {"b": "@fence", "R": "Cloth_Roof_Hide_Flat", "B": "Furniture_Crude_Bed", "c": "Furniture_Village_Crate", "l": "@lantern", "a": "@barrel"}, [
    ["b cca b", "       ", "       ", "b     b"], ["b  l  b", "", "", "b     b"], ["b     b", "", "", "b     b"], ["RRRRRRR", "RRRRRRR", "RRRRRRR", "RRRRRRR"]])
build("hearth", [1, 2], {"B": "@brick", "s": "@smooth", "h": "@half", "b": "@beam", "R": "Cloth_Roof_Hide_Flat"}, [
    ["BBBBB", "B   B", "     ", "b   b"], ["BBBBB", "B   B", "     ", "b   b"], ["BBBBB", "BsssB", "     ", "b   b"], [" BBB ", " BBB ", "RRRRR", "RRRRR"], [" BBB ", " BBB "], ["  B  ", " BBB "], ["  B  ", "  B  "], ["", "  h  "]])
build("dolmen", [1, 3], {"S": "@wild", "m": "@moss"}, [["SS   SS", "SS   SS", "SS   SS"], ["SS   SS", "SS   SS", "SS   SS"], ["SS   SS", " S   SS", "SS   S "], ["SSSSSSS", "SSSSSSS", "SSSSSS "], [" m  m  ", "  mm   ", ""]])
build("hut", [2, 2], {"b": "@beam", "P": "@plank", "R": "Cloth_Roof_Hide_Flat", "h": "@plankhalf"}, [
    ["bPPPb", "P   P", "P   P", "P   P", "b   b"], ["bPPPb", "P    ", "P   P", "P   P", "b   b"], ["bPPPb", "P   P", "P   P", "P   P", "bPPPb"], ["RRRRR", "RRRRR", "RRRRR", "RRRRR", "RRRRR"], ["     ", " RRR ", " RRR ", " RRR ", "     "]])

# ------------------------------------------------------------------------------------------------ the gate
site("gate", [
    put("@gate.0", -6, 13, "S"), put("@gate.1", 6, 13, "S"), put("@lantern", -3, 11), put("@lantern", 3, 11),
    put("@stone.0", -9, 6, "S"), put("@stone.1", 9, 6, "N"), put("@small.0", -10, 0, "S"), put("@small.1", 10, 0, "N"),
    put("@small.2", -8, -6, "E"), put("@small.3", 8, -6, "W"), put("@small.4", -4, -10, "E"), put("@small.2", 4, -10, "N"),
    scatter("@flower|@tuft|@flower", 16, 4, 9)], stand=[0, -6, "E"])

# ------------------------------------------------------------------------------------------------ where a fight may be: open to the south, its scenery to the north
OPEN = {"shot": ""}
site("fight.log", [OPEN, put("#felled", -10, 0), put("@stump", -9, 9), put("@rocklet", 9, 9), put("@log", 8, -8, "S"),
                   scatter("@fern|@bush|@mushroom", 12, 2, 7, -10, 0, -7), scatter("@flower|@tuft", 10, 7, 10)])
site("fight.stones", [OPEN, put("@stone.0", -10, -7, "S"), put("@stone.1", -12, 0, "S"), put("@stone.2", -10, 7, "S"), put("@small.0", -8, -11, "E"), put("@small.1", -8, 11, "W"),
                      put("@small.2", 9, -9, "N"), scatter("@fern|@flower", 12, 2, 8, -10, 0, -7), scatter("@flower|@tuft", 10, 7, 10)])
site("fight.wall", [OPEN, put("@ruin", -11, 0, "S"), scatter("@rubble", 8, 2, 7, -8, 0, -6), put("@rocklet", 9, 8), scatter("@fern|@tuft", 10, 7, 11)])
site("fight.stream", [OPEN, {"water": "", "at": [-10, -13, -7, 13], "as": "@reed|@rubble|@reed"}, put("@log", -12, -5, "S"), put("@sapling", -13, 3), put("@rock", -15, 9), put("@rocklet", -6, 10),
                      scatter("@fern|@flower|@bush", 14, 2, 7, -13, 0, -11), scatter("@flower|@tuft", 8, 7, 10)])
site("fight.rocks", [OPEN, put("@rock", -13, -5, "S"), put("@mossrock", -12, 5, "S"), put("@rocklet", -8, 0), put("@rocklet", 9, -8), put("@sapling", -10, 11),
                     scatter("@fern|@bush|@mushroom", 14, 3, 9, -12, 0, -7), scatter("@tuft|@flower", 8, 7, 10)])
site("fight.graves", [OPEN] + [put("@grave", -9 + (k % 2), -8 + 3 * k, "S") for k in range(6)] + [put("@grave", -12, -6 + 4 * k, "S") for k in range(4)]
     + [put("@dead", -13, 10), put("@small.0", -11, -10), scatter("@fern|@mushroom|@bones", 10, 2, 8, -10, 0, -7), scatter("@tuft", 8, 7, 10)])

# what the enemies are at: between the scenery and the seats
site("doing.waiting", [], foe=[[0, 5, "W"], [-2.4, 4.2, "W"], [2.4, 4.2, "W"], [-1.2, 6.8, "W"], [1.6, 6.8, "W"], [-4, 6, "W"]])
site("doing.eating", [put(COLD, -6, 4), put("@log", -8, 4, "S"), put("@barrel", -7, 1), put("@crate", -7, 7), put("Deco_Trash_Eaten_Fish", -4, 6), put("@bones", -5, 2), put("Deco_Plate", -7, 7, up=1), put("Deco_Mug", -7, 1, up=1)],
     foe=[[-4.3, 4.8, [-6, 4]], [-4.4, 2.6, [-6, 4]], [-5.6, 6, [-6, 4]], [-2.6, 5.8, [-6, 4]], [-2.4, 3, "W"], [-3.4, 1.2, [-6, 4]]])
site("doing.asleep", [put("Deco_Campfire_Off", -5, 4), put("Furniture_Crude_Bed", -4, 1, "W"), put("Furniture_Crude_Bed", -6, 6, "E"), put("Furniture_Crude_Bed", -7, 2, "W"), put("Furniture_Crude_Bed", -3, 6, "E"),
                      put("@barrel", -8, 5), put("@sack", -8, 4), put("@bones", -4, 3), {"scatter": "Wood_Sticks", "n": 5, "at": [-1, 0], "use": [2, 6], "high": 5}],
     foe=[[-4, 0.5, "W"], [-6, 6.5, "E"], [-7, 1.5, "W"], [-3, 6.5, "E"], [-6.6, 4.4, "S"], [-2, 3.6, "S"]])
site("doing.sharpening", [put("Bench_Weapon", -6, 5, "S"), put("@barrel", -7, 2), put("@crate", -7, 8), put("@stool", -5, 7), put("Deco_Iron_Stack", -7, 3)],
     foe=[[-4.4, 4.6, "N"], [-3.4, 7, [-6, 5]], [-2, 3.4, "W"], [-1, 6, "W"], [1.6, 5, "W"], [-5, 2, [-7, 3]]])
site("doing.watching", [put("#lookrock", -7, 5), put("Furniture_Flag_Small_Red", -9, 8)],
     foe=[[-7, 5, "W", 2], [-2, 5, "W"], [1.4, 6.4, "W"], [2.6, 3.8, "W"], [-3.6, 7.4, "W"], [0, 3.4, "W"]])
site("elite", [put("@warpost", -9, -9, "E"), put("@bones", -5, -5), put("@bones", 6, -7), put("@bigchest", -4, 10, "S", id="thing:find", use=[-4, 7.6]), put(GLINT, -3, 10)])

# ------------------------------------------------------------------------------------------------ the third stop of the second day, and the last of the third
site("mini", [OPEN, put("@wonder", -19, 2, "S"), put("@rock", -10, -9), scatter("@fern|@bush|@mushroom", 18, 3, 10, -12, 0, -7), put("#coldpost", -8, -7), put("#coldpost", -8, 9), scatter("@flower|@tuft", 12, 7, 10)])
site("mini.steppe", [OPEN, put("@wonder", -17, 0, "S"), scatter("@bones|Deco_Bone_Ribs|@rubble", 12, 2, 9, -9, 0, -6), put("#coldpost", -8, -8), put("#coldpost", -8, 8), scatter("@tuft|@flower", 14, 7, 10)])
site("mini.stones", [OPEN, put("@wonder", -20, 4, "S"), put("@stone.0", -11, -7), put("@stone.1", -12, 0), put("@stone.0", -11, 8), scatter("@rubble", 14, 3, 9, -10, 0, -6), put("#coldpost", -8, -5), put("#coldpost", -8, 6)])
site("boss", [OPEN, put("@great.0", -14, -9, "S"), put("@great.1", -17, 0, "S"), put("@great.2", -14, 9, "S"), put("@gate.0", -7, 17, "S"), put("@gate.1", 7, 17, "S"),
              put("#brazier", -9, -5), put("#brazier", -9, 5), put("#brazier", 9, -10), put("#brazier", 9, 10), put("@small.0", 10, -14, "N"), put("@small.1", 11, 14, "N"),
              {"ground": "@smooth|@brick|@brick|@worn", "at": [-7, -8, 7, 8], "n": 34}, scatter("@bones|@rubble", 14, 7, 12)], stand=[0, -6, "E"])

# ------------------------------------------------------------------------------------------------ a fork: on the level place where the ways part
FORK = [{"crossing": ""}, put("#lamppost", -6, -2), put("#lamppost", 6, -2), put("#lamppost", -6, -9), put("#lamppost", 6, -9), put("@rocklet", -9, -7), put("@rocklet", 9, -7), scatter("@fern|@tuft|@flower", 14, 6, 11), put("@thicket", -5, 17), put("@rock", -16, 12), put("@rock", 16, 13)]
site("fork.2", FORK + [{"block": "#blocked"}], stand=[0, -3, "E"], way=[[-8, 9, "E"], [8, 9, "E"]])
site("fork.3", FORK, stand=[0, -3, "E"], way=[[-8, 9, "E"], [0, 11, "E"], [8, 9, "E"]])
site("fork.4", FORK, stand=[0, -3, "E"], way=[[-8, 9, "E"], [0, 11, "E"], [8, 9, "E"], [10, 0, "S"]])
# beside a mouth: a road is seven wide and a block to either side of it stays free, so the nearest a thing stands to its middle is five
site("mouth.fight", [put("@fence", -5, 0), put("@fence", -5, 0, up=1), put("@fence", -5, 0, up=2), put("Furniture_Flag_Small_Red", -5, 0, up=3), put("@bones", 5, 1), put("@fence", 6, 0), put("@fence", 6, 0, up=1)])
site("mouth.elite", [put("Deco_Bone_Pile", -5, 1), put("Deco_Bone_Skulls", -6, 0), put("@fence", 5, 0), put("@fence", 5, 0, up=1), put("Deco_Bone_Skulls", 5, 0, up=2), put("Deco_Bone_Spine", 5, 2), put("@bones", -5, 2)])
site("mouth.place", [scatter("@fern|@bush|@tuft", 9, 4.5, 7)])
site("mouth.event", [put("#lamppost", -5, 0), put("@stool", 5, 0, "W")])
site("mouth.trader", [put("@barrel", -5, 0), put("@crate", -5, 1), put("@lantern", -5, 1, up=1), put("@sack", 5, 0), {"ground": "@dirt", "at": [-1, -2, -1, 4]}, {"ground": "@dirt", "at": [1, -2, 1, 4]}])
site("mouth.mini", [put("#coldpost", -5, 0), put("Deco_Bone_Skulls", 5, 0), put("@bones", 5, 1), put("@bones", 6, 2), put("Deco_Bone_Spine", 5, -1)])
site("mouth.boss", [put("#coldpost", -5, 0), put("#coldpost", 5, 0), put("Deco_Bone_Skulls", -5, 2), put("Deco_Bone_Skulls", 5, 2), put("@bones", 6, 1), put("@bones", -6, 1)])
site("mouth.camp", [put("#lamppost", -5, 0), put("#lamppost", 5, 0), put("@sign", 7, 1, "W")])
site("mouth.shrine", [put("#cairn", -6, 0), put("#cairn", 6, 1), put("@candle", -5, 2), put("@candle", 5, -1)])

# ------------------------------------------------------------------------------------------------ the frame of a mouth: where the road comes in it is narrow, then the place opens
site("frame", [put("@jamb", -7, -15), put("@jamb", 7, -16), put("@thicket", -6, -12), put("@thicket", 6, -12), scatter("@bush|@fern|@tuft", 10, 3, 7, 0, -15)])

# ------------------------------------------------------------------------------------------------ what is seen of a stop from the one before it, over the wood
FAR = lambda r, a, high, mast: {"sight": mast, "at": [r, a], "high": high}          # mast: what is raised beside it where a hill hides it
site("tall.camp", [{"raise": "beacon", "at": [-8, -14], "n": 14, "high": 30}])
site("tall.camp.steppe", [{"raise": "beacon", "at": [10, -14], "n": 14, "high": 30}])          # clear of the wagon and of what its box looks out on
site("tall.camp.stones", [{"raise": "beacon", "at": [10, -14], "n": 14, "high": 30}])
site("tall.camp.woods", [{"raise": "treelight", "at": [10, -14], "n": 12, "high": 30}])        # clear of the oak (tools/places/camp_woods.py)
site("tall.fight", [FAR(-8, -13, 9, "warmast"), put("@warpost", -8, -13, "W")])
site("tall.elite", [FAR(-9, -13, 11, "dreadmast"), put("@tower", -9, -13, "W")])
site("tall.mini", [FAR(-13, 0, 12, "dreadmast")])
site("tall.boss", [FAR(-14, -9, 9, "dreadmast")])
site("tall.place.camp", [{"raise": "warmast", "at": [-10, -15], "n": 10, "high": 28}])              # beside the tail of the beast (tools/places/place_camp.py)
site("tall.place.seam", [{"raise": "mast", "at": [-9, -13], "n": 8, "high": 18}])
site("tall.place.ruin", [{"raise": "needle", "at": [10, -14], "n": 10, "high": 28}])                # the tower itself is higher, but may lie behind a hill
site("tall.place.stones", [{"raise": "needle", "at": [9, -13], "n": 10, "high": 26}])              # across the road from the ring (tools/places/place_stones.py)
site("tall.place.fox", [{"raise": "mast", "at": [9, -15], "n": 8, "high": 18}])                     # across the road from the hollow (tools/places/place_fox.py), and west of the fox's way where it must stand on this side
site("tall.event", [{"raise": "pole", "at": [-5, -9], "n": 6, "high": 14}])
site("tall.trader", [{"raise": "mast", "at": [-7, -8], "n": 8, "high": 18}])
site("tall.shrine", [{"raise": "needle", "at": [-8, -9], "n": 8, "high": 18}])

# ------------------------------------------------------------------------------------------------ somebody on the road
ROADSIDE = {"shot": ""}
CLEAR = {"ground": "@turf", "at": [-8, -5, -1, 7]}               # what is asked about lies on short turf, never in tall grass
WORN = {"ground": "@worn", "at": [-6, -1, -4, 4], "n": 78}       # and before it the ground is trodden
site("event", [ROADSIDE, CLEAR, WORN, put(FIRE, -5, 2), put("@log", -7, 2, "S"), put("@lantern", -4, -2), scatter("@fern|@flower|@tuft", 12, 5, 10)], stand=[0, -1, "N"], thing__speaker=[[-3.6, 3.6, [0, 0]]])
site("event.cart", [ROADSIDE, CLEAR, put("Halloween_Wagon", -4, 2, "S"), {"ground": "Soil_Mud|@dirt", "at": [-6, 0, -2, 6], "n": 70}, put("@barrel", -2, 5), put("@barrel", -6, 6), put("@crate", -5, 0), put("@crate", -5, 0, up=1), put("@sack", -6, 3), put("@lantern", -2, -3),
                    scatter("@reed|@fern", 10, 4, 9, -4, 3, -3)], stand=[0, -1, "N"], thing__speaker=[[-3.4, -0.7, "E"]])
site("event.toll", [ROADSIDE, CLEAR, put("#post", -3, 3), put("#post", 3, 3), put("#hut", -8, 3), put("@barrel", -4, 0), put("@stool", -4, 1, "S"), {"water": "", "at": [-12, 6, -4, 9], "as": "@reed"}], stand=[0, -2, "E"], thing__speaker=[[0, 2.6, "W"]])
site("event.saint", [ROADSIDE, CLEAR, put("@arch", -10, 0, "S"), put("@statue", -6, 0, "S"), put("@candle", -5, -2), put("@candle", -5, 2), put("@candle", -4, -1), put("Furniture_Human_Ruins_Pot", -5, 0), scatter("@flower|@moss|@flower", 16, 2, 6, -6, 0, -2)],
     stand=[0, 0, "N"], thing__speaker=[[-4, 0, "S"]])
site("event.dicers", [ROADSIDE, CLEAR, WORN, put("@stool", -5, 1), put("Deco_Mug", -7, 2), put("Deco_Treasure", -6, 0), put(FIRE, -7, 5), put("@barrel", -7, -2), put("@foetent", -11, 1, "S"), put("@lantern", -3, -2)],
     stand=[-1.6, 1, "N"], thing__speaker=[[-6.2, 1, "S"]])
site("event.owl", [ROADSIDE, CLEAR, WORN, put("Deco_Trork_Cage", -5, 1, "S"), put("#lamppost", -5, -3), put("@tree", -11, -3), put("@bones", -3, 3), put("@crate", -6, 4), put("@lantern", -6, 4, up=1), scatter("@fern|@bush", 12, 6, 11, -7, 0, -4)], stand=[0, 0.5, "N"], thing__speaker=[[-3.4, 1, "S"]])
site("event.forge", [ROADSIDE, CLEAR, WORN, put("#hearth", -8, 1), put("Bench_Furnace", -7, 1, "S"), put("#lamppost", -4, -4), put("@stool", -5, 1), put("Bench_Weapon", -5, 4, "S"), put("@ruin", -11, 0, "S"), put("Deco_Iron_Stack", -6, -1), put("@barrel", -4, -2), put("@crate", -7, 5), put("@lantern", -4, 6)], stand=[0, 2, "N"], thing__speaker=[[-3.6, 1, "S"]])
site("event.bones", [ROADSIDE, CLEAR, WORN, put("#lamppost", -4, -5)] + [put("Deco_Bone_Pile", -5 - k % 3, -2 + k) for k in range(6)] + [put("Deco_Bone_Skulls", -6, 1, up=0), put("@ring", -8, 1), put("@dead", -11, 5), put("@candle", -4, 3), scatter("@bones|Deco_Bone_Ribs", 9, 1, 5, -6, 1, -3)], stand=[0, 1, "N"], thing__speaker=[[-4.4, 1, "S"]])
site("event.hermit", [ROADSIDE, CLEAR, WORN, put("@tent.0", -10, 1, "S"), put(FIRE, -5, 3), put(POT, -4, 4), put("@log", -7, -3, "S"), put("Deco_Book_Pile_Small", -5, -1), put("@stool", -3, 6, "S"), scatter("@mushroom|@fern", 12, 3, 8, -7, 1, -3)], stand=[-1.4, 1, "N"], thing__speaker=[[-4.8, 0.8, "S"]])
site("event.tunnel", [ROADSIDE, CLEAR, WORN, {"mound": "@wild", "as": "@turf", "at": [-13, 0], "use": [8, 9], "high": 7}, {"carve": "", "at": [-10, -1, -5, 1], "high": 3, "as": "@dirt"}, put("#mineframe", -6, 0), put("@rubble", -8, -1), put("@wild", -7, 0), put("@wild", -7, 1), put("@wild", -7, 1, up=1), put("@wild", -8, 0), put("@wild", -6, 0), put("@rubble", -6, 1), put("@rubble", -5, -1), put("Rail_Kart", -4, 4, "E"), put("@crate", -4, -3), put("@lantern", -4, -3, up=1)],
     stand=[0, 0, "N"], thing__speaker=[[-4.4, 0.4, "N"]])
site("event.den", [ROADSIDE, CLEAR, WORN, put("#wolfden", -9, 2), put("@bones", -5, 5), put("Deco_Bone_Ribs", -7, 6), put("Deco_Bone_Pile", -6, -2), put("@bones", -4, 0),
                   put("#lamppost", -4, -4), put("@fence", -7, -5), put("@fence", -7, -6), put("@fence", -7, -7), put("@fence", -6, -7), put("Plant_Hay_Bundle", -6, -6), put("Plant_Hay_Bundle", -5, -6), put("@lantern", -5, -6, up=1),
                   scatter("@fern|@bush|@rubble", 12, 8, 13, -8, 1, -4)], stand=[0, 0, "N"], thing__speaker=[[-1.4, 1, "E"]])
site("event.spring", [ROADSIDE, CLEAR, put("#springrock", -8, 1), {"water": "", "at": [-6, -3, -4, 5], "as": "@reed|@flower"}, put(GLINT, -8, 0, up=1), put(GLINT, -8, 2, up=1), put("@barrel", -3, 6), put("Deco_Bucket", -3, 5),
                      put("#lamppost", -4, -5), put("#lamppost", -5, 8), scatter("@flower|@fern", 14, 6, 10, -7, 1, -3)], stand=[0, 1, "N"], thing__speaker=[[-2.2, 2.6, [0, 1]]])
site("event.runaway", [ROADSIDE, CLEAR, WORN, put("#hideout", -7, 2), put("Furniture_Crude_Bed", -7, 0, "S"), put("Fragment_Rpg_Loot_Heap", -5, 4, "S"), put("Furniture_Royal_Magic_Chair", -6, 6, "W"), put("@sack", -4, -1), put("@sack", -5, -2),
                       put("@candle", -3, 3), put("@candle", -4, 0), put("@thicket", -8, -6), put("@thicket", -9, 9), put("@log", -11, 2, "E"), scatter("@bush|@fern|@fern", 16, 7, 12, -7, 1, -4)], stand=[0, 1, "N"], thing__speaker=[[-3.4, 1.4, "S"]])
site("event.pot", [ROADSIDE, CLEAR, WORN, put("#hut", -8, 1), put(POT, -4, 1), put("@table", -5, 5), put("Deco_Potion", -5, 5, up=1), put("@candle", -4, 6, up=1), scatter("@mushroom|@fern", 16, 2, 8, -7, 1, -3)], stand=[-1.4, 1, "N"], thing__speaker=[[-2.8, 2.4, "S"]])
site("event.keeper", [ROADSIDE, CLEAR, put("#post", -4, -2), put("#post", -4, 4), put("@statue", -8, 1, "S"), put("@candle", -5, 0), put("@candle", -5, 2), put("@arch", -11, 1, "S"), scatter("@moss|@flower", 10, 2, 6, -7, 1, -3)], stand=[0, 1, "N"], thing__speaker=[[-4, 1, "S"]])
site("event.climber", [ROADSIDE, CLEAR, WORN, put("#cliff", -7, 1), put("@sack", -4, 3), put("@lantern", -4, -2), put("@crate", -5, 5), put("@rubble", -6, 0), put("@rubble", -6, 4), put("Deco_Scroll", -3, 4),
                       put("#lamppost", -5, 7), scatter("@rubble|@fern", 12, 7, 11, -8, 1, -4)], stand=[0, 1, "N"], thing__speaker=[[-3, 2.4, "S"]])
site("trader", [ROADSIDE, put("@stall", -9, 0, "S"), put("Halloween_Wagon", -5, 6, "S"), put("@crate", -4, -2), put("Deco_Potion", -4, -2, up=1, id="thing:potion", use=[-2.6, -2]), put("@crate", -4, 0), put("Food_Bread|Deco_Plate", -4, 0, up=1, id="thing:food", use=[-2.6, 0]),
                put("@crate", -4, 2), put("Deco_Scroll", -4, 2, up=1, id="thing:redraw", use=[-2.6, 2]), put("@barrel", -6, 3), put("@barrel", -6, 4), put("@sack", -4, 4), put("#lamppost", -3, -5), put("#lamppost", -3, 9), put("@lantern", -6, 3, up=1),
                scatter("@tuft|@flower", 10, 5, 10)], stand=[-1.4, 0, "N"], thing__speaker=[[-5.4, 0, "S"]], foe=[[-5.4, 0, "S"]])
site("shrine", [ROADSIDE, put("@stone.0", -9, -5, "S"), put("@stone.1", -11, 0, "S"), put("@stone.2", -9, 5, "S"), put("@small.0", -5, -7, "E"), put("@small.1", -5, 7, "W"), put("@statue", -7, 0, "S", id="thing:kneel", use=[-4.8, 0]),
                {"ground": "@smooth|@brick", "at": [-8, -3, -3, 3], "n": 70}, put("Furniture_Human_Ruins_Pot", -5, 2, id="thing:bowl", use=[-3.8, 2]), put("@candle", -6, -2), put("@candle", -5, -2), put("@candle", -6, 2), put("@candle", -4, 3), put("@candle", -7, -1), put("@candle", -7, 1),
                put(GLOW, -5, 0), scatter("@flower|@moss|@flower", 18, 3, 8, -6, 0, -2)], stand=[-1, 0, "N"])

# ------------------------------------------------------------------------------------------------ the first three places
site("place.camp", [OPEN, {"open": "", "at": [-12, -11, 6, 11], "high": 10}, put("@foetent", -14, 7, "S"), put("@tent.0", -11, -6, "S"), put("Deco_Campfire_Off", -5, 1), put("@log", -7, 1, "S"), put("@foework.0", -12, -14, "E"), put("@warpost", 9, -9, "E"),
                    put("Furniture_Crude_Bed", -4, 3, "E"), put("Furniture_Crude_Bed", -6, -1, "W"), put("Furniture_Crude_Bed", -8, 5, "N"),
                    put("@chest", 6, -4, "W", id="thing:near", use=[4.8, -4.6]), put("@bigchest", -3, 0, "S", id="thing:middle", use=[-1.8, 0]), put("@bigchest", -8, 8, "S", id="thing:far", use=[-6.8, 8]),
                    put(GLINT, 6, -5), put(GLINT, -2, 1), put(GLINT, -7, 9), put("@barrel", 6, -2), put("@crate", 7, -3), put("@bones", -4, -1), put("@bones", -6, 3), put("Deco_Mug", -5, 3), put("@barrel", -9, 3), put("@fence", 5, 5), put("@fence", 5, 6), put("@fence", 5, 7), put("@fence", 5, 8),
                    put("Wood_Sticks", -2, -4), put("Wood_Sticks", -3, -2, over=True), put("Wood_Sticks", -2, 4), put("Wood_Sticks", -5, 5), put("Wood_Sticks", -6, 6), put("Wood_Sticks", 3, -3), scatter("@tuft|@fern", 10, 7, 11)],
     stand=[0, -8, "E"], foe=[[-4, 3.5, "E"], [-6, -1.5, "W"], [-8.5, 5, "N"]], noise=[[-2, -4, "N"], [-3, -2, "N"], [-2, 4, "N"], [-5, 5, "N"], [-6, 6, "N"], [3, -3, "S"]])
site("place.seam", [OPEN, {"open": "", "at": [-22, -12, 6, 12], "high": 16}, {"mound": "@wild", "as": "@turf", "at": [-12, 0], "use": [10, 12.5], "high": 10},
                    {"carve": "", "at": [-16, -6, -8, 6], "high": 4, "as": "@dirt|@wild|@dirt"}, {"carve": "", "at": [-7, -1, -2, 1], "high": 3, "as": "@dirt"}, put("#mineframe", -4, 0, over=True),
                    put("#prop", -10, -3, level=True), put("#prop", -10, 3, level=True), put("#prop", -14, 0, level=True), {"put": "Rail", "at": [-3, 0]}, *[put("Rail", -4 - k, 0, level=True) for k in range(9)], put("Rail_Kart", -9, 0, "S", up=0, level=True), put("@lantern", -8, -5, level=True), put("@lantern", -15, 5, level=True), put("@crate", -8, 5, level=True), put("@barrel", -8, 6, level=True), put("@torch", -3, 3),
                    put("Ore_Gold_Stone|Ore_Gold_Basalt", -7, -4, up=1, id="thing:thin", use=[-8.2, -4], level=True), put(GLINT, -8, -4, up=1, level=True), put("Ore_Gold_Stone", -11, 7, up=1, id="thing:thick", use=[-11, 5.6], level=True), put("Ore_Gold_Stone", -12, 7, up=1, level=True), put(GLINT, -11, 6, up=1, level=True),
                    put("Ore_Gold_Stone", -17, -1, up=1, id="thing:deep", use=[-15.6, -1], level=True), put("Ore_Gold_Stone", -17, 0, up=1, level=True), put("Ore_Gold_Stone", -17, -1, up=2, level=True), put(GLINT, -16, -1, up=1, level=True), put("Deco_Bone_Pile", -14, 4, level=True), put("Deco_Bone_Skulls", -15, -4, level=True), scatter("@rubble", 8, 1, 6, -12, 0),
                    scatter("@fern|@bush", 8, 3, 8, -3, 0, -2)], stand=[0, 0, "N"], foe=[[-14.5, 3, "S"], [-14.5, -4.5, "S"], [-12.6, 4.6, "W"]], roof=[[-10, 0, "N"], [-12, -4, "N"], [-13, 2, "N"], [-9, 4, "N"]])
site("place.ruin", [OPEN, {"open": "", "at": [-18, -10, 6, 14], "high": 18}, put("#tower", -9, 1), scatter("@rubble", 12, 5, 9, -8, 1), put("@small.0", -4, -8, "S"), put("@lantern", -3, 4), scatter("@fern|@tuft", 12, 6, 11)],
     stand=[0, -5, "E"], foe=[[-3, 2.6, "S"], [-2.6, 5, "W"], [-3.4, -1.6, "W"]], thing__ledge=[[-11, 0.5, "S", 4]], thing__loft=[[-6.5, 0, "N", 8]], thing__top=[[-11.5, 1, "E", 12]], thing__long=[[-3.6, 0.5, "N"]], thing__short=[[-3, 6.4, "N"]])

# the Singing Stones where there is no room for the ring that was drawn (tools/places/place_stones.py): five posts of the same blue stone, a mark of its colour
# for each place in the row, one on top of the other, and a plate before each; world/Ring finds both by their colour. The round plate lies in the road
SING = ["Soil_Clay_Red", "Soil_Clay_Green", "Rock_Runic_Blue_Brick", "Soil_Clay_Pink", "Soil_Clay_White"]
for _n, _c in enumerate(SING):
    build("sing%d" % (_n + 1), [0, 0], {"b": "Rock_Shale_Brick_Ornate", "c": _c, "s": "Rock_Slate_Brick_Smooth", "t": "Rock_Shale_Brick_Decorative", "g": "@turf"}, [["b"]] + [["c"] if k < _n + 1 else ["s"] for k in range(5)] + [["t"], ["g"]])
_PLATES = [(-4, -7, -4, -10), (-9, -4, -12, -5), (-10, 0, -13, 0), (-9, 4, -12, 5), (-4, 7, -4, 10)]        # a plate's middle, its post
site("place.stones", [OPEN, {"open": "", "at": [-14, -11, 1, 11], "high": 12}] +
     [{"ground": "Rock_Shale_Brick_Smooth", "at": [r - 1, a - 1, r + 1, a + 1], "n": 100} for r, a, _, _ in _PLATES] + [{"ground": c, "at": [r, a, r, a], "n": 100} for c, (r, a, _, _) in zip(SING, _PLATES)] +
     [{"ground": "Rock_Shale_Brick_Decorative", "at": [-4, -1, -2, 1], "n": 100}, {"ground": "Rock_Shale_Brick_Ornate", "at": [-3, 0, -3, 0], "n": 100}, {"ground": "Rock_Shale_Brick_Smooth", "at": [-7, -1, -6, 1], "n": 100}] +
     [put("#sing%d" % (k + 1), q[2], q[3]) for k, q in enumerate(_PLATES)] + [put("@candle", -11, -3), put("@candle", -11, 3), put("@lantern", -5, -4), put("@lantern", -5, 4), put("@bones", -12, -8), put("@bones", -12, 8), scatter("@tuft|@fern", 10, 7, 12)],
     stand=[0, -8, "E"], foe=[[-7, -3, "S"], [-7, 3, "S"], [-8, 0, "S"]], thing__round=[[-3, 0, "N"]], thing__gift=[[-7, 0, "S"]], **{"thing__plate__%d" % (k + 1): [[q[0], q[1], [q[2], q[3]]]] for k, q in enumerate(_PLATES)})

# the Fox's Hollow where there is no room for the one that was drawn (tools/places/place_fox.py): the fox runs a loop round the clearing's north side between logs,
# bushes and a stump, and its den is a dolmen by the road out. Its four legs: (r, a) from place to place
_RUN = [[(-4, -8), (-7, -9), (-10, -7), (-11, -4), (-9, -2), (-7, -4)], [(-5, -1), (-8, 1), (-11, 1), (-11, 4), (-8, 5), (-6, 3)],
        [(-4, 4), (-6, 6), (-8, 6), (-10, 5), (-7, 3), (-5, 6)], [(-3, 6), (-4, 3), (-7, 1), (-9, 4), (-7, 6), (-5, 8)]]
site("place.fox", [OPEN, {"open": "", "at": [-14, -11, 1, 11], "high": 8}, put("@stump", -9, -5), put("@log", -8, -1, "E"), put("@log", -4, 2, "S"), put("@thicket", -9, 3), put("@thicket", -8, 7), put("#dolmen", -9, 11), put("@bones", -5, 11), put("@bones", -7, 8),
                   {"ground": "@worn|@dirt", "at": [-11, -9, -4, 10], "n": 26}, scatter("@fern|@bush", 14, 3, 9, -7, 0, -3), scatter("@mushroom|@tuft", 12, 4, 11, -5, 0)],
     stand=[0, -8, "E"], foe=[[-3, 9, "W"], [-5, 7, "W"], [-2, 6, "W"]], thing__den=[[-5, 9, "N"]], **{"thing__run__%d__%02d" % (l + 1, k + 1): [[r, a, "N"]] for l, way in enumerate(_RUN) for k, (r, a) in enumerate(way)})

# ------------------------------------------------------------------------------------------------ the night
site("camp", [{"open": "", "at": [-13, -13, 13, 13], "high": 12},
              put(FIRE, 0, 0, over=True, id="station:talk", use=[1.8, 0]), put("@seat", -3, -1), put("@seat", -3, 0), put("@seat", -3, 1), put("@seat", 3, -1), put("@seat", 3, 0), put("@seat", 3, 1),
              put(POT, -2, 4, "S", id="station:cook", use=[-3.3, 3.4]), put("@barrel", -4, 5), put("@crate", -3, 6), put("Deco_Plate", -3, 6, up=1), put("@lantern", -4, 5, up=1),
              put("@tent.0", -10, -5, "S"), put("@tent.1", -11, 2, "S"), put("Furniture_Crude_Bed", -5, -6, "N", id="station:sleep", use=[-3.8, -5.6]), put("Furniture_Crude_Bed", -5, -4, "N"), put("Furniture_Crude_Bed", -6, -2, "N"), put("Furniture_Crude_Bed", -6, 0, "N"),
              put("Deco_Target", 7, -4, "N", id="station:train", use=[4.8, -4]), put("Tinkering_Target_Dummy", 6, -8, "N", id="station:dummy", use=[4.6, -7.6]), put("#lamppost", 8, -6), put("@fence", 9, -8), put("@fence", 9, -7), put("@fence", 9, -5), put("@fence", 9, -4), put("@fence", 9, -3),
              put("Bench_Weapon", 6, 4, "N", id="station:sharpen", use=[4.4, 3.6]), put("@barrel", 7, 1), put("Deco_Iron_Stack", 7, 2), put("@lantern", 6, 1),
              put("Halloween_Wagon", 6, 9, "N", id="station:trader", use=[3.8, 8.6]), put("@crate", 5, 7), put("@lantern", 5, 7, up=1), put("@sack", 8, 8),
              put("#lookout", -8, 9, id="station:scout", use=[-5.2, 9]), put("@torch", -5, 10),
              put("#lamppost", -3, -9, id="station:watch", use=[-1.8, -9.8]), put("@seatns", -5, -10), put("@seatns", -4, -11),
              put("@bigchest", 3, -3, "N", id="station:pack", use=[1.9, -3.4]), put("@sack", 4, -5),
              put("#post", -5, 12), put("#post", 5, 12), put("@sign", 7, 11, "W"),
              put(GLOW, -3, 3, over=True), put(GLOW, -4, -6, over=True), put(GLOW, 5, -4), put(GLOW, 5, -7), put(GLOW, 4, 4), put(GLOW, 4, 9), put(GLOW, -5, 9), put(GLOW, -2, -10, over=True),
              scatter("@thicket", 4, 12, 15), scatter("@bush|@rocklet|@fern", 16, 11, 14), scatter("@tuft|@flower", 14, 4, 11)], stand=[0, -7, "E"],
     seat=[[-2, -1.2, [0, 0]], [-2, 1.2, [0, 0]], [2, -1.2, [0, 0]], [2, 1.2, [0, 0]]], station__road=[[0, 12, "E"]], bed=[[-5.5, -6, "S"], [-5.5, -4, "S"], [-6.5, -2, "S"], [-6.5, 0, "S"]])


def dump():
    j = lambda v: json.dumps(v, ensure_ascii=False)
    o = ['{', '  "about": "What stands at each kind of stop (world/SitePlans.java, Sites.java). Every clearing lies the same way: the road comes in from the west and leaves by the east, so at is [right = south, ahead = east] from the middle in blocks. put: a prefab, a block, @role of the land\'s dress (lands.json) or #build; face: which way its front looks; up: blocks over the ground; id: how it is found again; use: where one stands to use it; over: it may stand on the road. A place is [right, ahead, the wind it looks to or the place it looks at, how far up].",', '  "builds": {']
    L = []
    for k, b in B.items():
        lay = ",\n".join("      " + j(l) for l in b["layers"])
        L.append('    %s: {"middle": %s, "low": %d, "keys": %s, "layers": [\n%s\n    ]}' % (j(k), j(b["middle"]), b["low"], j(b["keys"]), lay))
    o.append(",\n".join(L))
    o += ['  },', '  "sites": {']
    L = []
    for k, s in S.items():
        parts = []
        for f in ("like", "stand"):
            if f in s:
                parts.append('      "%s": %s' % (f, j(s[f])))
        parts.append('      "steps": [%s]' % ("\n" + ",\n".join("        " + j(q) for q in s["steps"]) + "\n      " if s["steps"] else ""))
        if "places" in s:
            parts.append('      "places": {%s}' % ", ".join("%s: %s" % (j(a), j(b)) for a, b in s["places"].items()))
        L.append("    %s: {\n%s\n    }" % (j(k), ",\n".join(parts)))
    o.append(",\n".join(L))
    o += ['  }', '}', '']
    return "\n".join(o)


if __name__ == "__main__":
    t = dump()
    json.loads(t)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources", "rpg", "sites.json"), "w", encoding="utf-8", newline="\n").write(t)
    print(len(B), "builds,", len(S), "sites,", len(t), "bytes")
