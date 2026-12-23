#!/usr/bin/env python3
"""The lights of the places that have a game of their own (world/Ring, world/FoxRun), for one player at a time:

    Rpg_Stone_Red .. _White     a stone sings: a short light of its colour stands over its head (6 to 20 blocks over the plate) and motes rise in it.
                                The tall golden light that means "this is next" stays the only one of its kind (tools/way_fx.py)
    Rpg_Stone_Step_Red .. _White    the same colour runs out in a ring over the stone's plate, before one's feet
    Rpg_Stone_Hum               a wrong note: the light goes out of a stone, and what lay on it slides down
    Rpg_Stone_Gift              something comes up in the middle: a ring, sparks, and the snow (or the dust) it throws up
    Rpg_Fox_Crumb               a small warm light that hangs for some seconds where the fox ran
    Rpg_Fox_Gift, Rpg_Fox_Gone  it has dug something up; it is gone

Drawn with the pictures and the keys of tools/way_fx.py, which the client is known to take.

    python3 tools/place_fx.py [--look <out.png>]"""
import json
import os
import sys

import numpy as np
from PIL import Image

import way_fx as W
from way_fx import frame, spawner, system

SERVER = os.path.join(W.REPO, "assets", "Server", "Particles", "FragmentRPG", "Places")
# as the crystals of the game shine, stone by stone: body and heart
COLOURS = {"Red": ("#ff5a24", "#ffd0b0"), "Green": ("#4fd83a", "#dcffc8"), "Blue": ("#2aa4ff", "#c8ecff"), "Pink": ("#ff5f9c", "#ffd6e6"), "White": ("#e8f0f4", "#ffffff")}
FOOT, HEAD = 6.0, 20.0                                      # the light over a stone, blocks over its plate
LIFE = 0.95
WARM, HOT, SNOW, DARK = "#ffb45a", "#fff0c8", "#f4f8fc", "#241c30"


def catalogue():
    tall = (HEAD - FOOT) / (256 / 32.0)
    mid = (HEAD + FOOT) / 2
    sp, sy = {}, {}
    for name, (body, heart) in COLOURS.items():
        n = "Rpg_Stone_" + name
        sp[n + "_Shaft"] = spawner("Way_Shaft", frame([1.9, tall], 1.0, body), {0: frame([0.5, 1.0], 0.0), 14: frame([1.0, 1.0], 0.9), 55: frame([0.9, 1.0], 0.62), 100: frame([0.5, 1.0], 0.0)}, (LIFE, LIFE),
                                   turns="BillboardY", mode="BlendLinear", free=True)
        sp[n + "_Core"] = spawner("Way_Core", frame([1.1, tall], 1.0, heart), {0: frame([0.3, 1.0], 0.0), 12: frame([1.0, 1.0], 1.0), 50: frame([0.7, 1.0], 0.6), 100: frame([0.2, 1.0], 0.0)}, (LIFE, LIFE),
                                  turns="BillboardY", free=True)
        sp[n + "_Motes"] = spawner("Way_Mote", frame([(0.28, 0.5)], 1.0, body), {0: frame([0.3], 0.0), 15: frame([1.0], 1.0), 70: frame([0.8], 0.9), 100: frame([0.1], 0.0)}, (0.8, 1.3),
                                   n=9, speed=(3, 8), pitch=(80, 90), emit={"X": (0, 1.3), "Y": (0, 2.5), "Z": (0, 1.3)})
        sy[n] = system([(n + "_Shaft", mid, 0), (n + "_Core", mid, 0), (n + "_Motes", FOOT + 1.5, 0)], 1.6, 24)
        s = "Rpg_Stone_Step_" + name
        sp[s + "_Ring"] = spawner("Way_Ring", frame([1.15], 1.0, body, rot={"X": 90}), {0: frame([0.35], 0.95), 35: frame([0.95], 0.9), 100: frame([1.1], 0.0)}, (0.7, 0.7), turns="None", soft=False, mode="BlendLinear")         # (light added to snow is snow)
        sp[s + "_Glow"] = spawner("Way_Glow", frame([1.5], 1.0, body, rot={"X": 90}), {0: frame([0.6], 0.0), 18: frame([1.0], 0.85), 100: frame([1.05], 0.0)}, (0.85, 0.85), turns="None", soft=False, mode="BlendLinear")
        sp[s + "_Motes"] = spawner("Way_Mote", frame([(0.14, 0.26)], 1.0, heart), {0: frame([0.3], 0.0), 18: frame([1.0], 1.0), 100: frame([0.2], 0.0)}, (0.5, 0.9),
                                   n=7, speed=(1.0, 2.6), pitch=(70, 90), emit={"X": (0, 1.2), "Z": (0, 1.2)})
        sy[s] = system([(s + "_Glow", 0.03, 0), (s + "_Ring", 0.06, 0), (s + "_Motes", 0.15, 0)], 1.2, 5)
    sp["Rpg_Stone_Hum_Dark"] = spawner("Way_Glow", frame([4.4], 1.0, DARK), {0: frame([0.5], 0.0), 20: frame([1.0], 0.75), 100: frame([1.2], 0.0)}, (1.1, 1.1), mode="BlendLinear")
    sp["Rpg_Stone_Hum_Slide"] = spawner("Way_Mote", frame([(0.2, 0.5)], 1.0, SNOW), {0: frame([0.6], 0.0), 10: frame([1.0], 1.0), 75: frame([0.9], 0.9), 100: frame([0.5], 0.0)}, (0.9, 1.6),
                                        n=26, speed=(0.2, 1.4), pitch=(-60, 20), emit={"X": (0, 1.6), "Y": (2, 5), "Z": (0, 1.6)}, lift=-9, mode="BlendLinear")
    sy["Rpg_Stone_Hum"] = system([("Rpg_Stone_Hum_Dark", 0.4, 0), ("Rpg_Stone_Hum_Slide", 1.0, 0)], 2.2, 9)
    sp["Rpg_Stone_Gift_Ring"] = spawner("Way_Ring", frame([3.4], 1.0, HOT, rot={"X": 90}), {0: frame([0.1], 0.9), 60: frame([0.85], 0.6), 100: frame([1.0], 0.0)}, (1.2, 1.2), turns="None", soft=False)
    sp["Rpg_Stone_Gift_Throw"] = spawner("Way_Mote", frame([(0.25, 0.6)], 1.0, SNOW), {0: frame([0.7], 0.0), 8: frame([1.0], 1.0), 70: frame([0.9], 0.9), 100: frame([0.4], 0.0)}, (0.7, 1.3),
                                         n=34, speed=(2, 6.5), pitch=(35, 80), emit={"X": (0, 0.9), "Z": (0, 0.9)}, lift=-10, mode="BlendLinear")
    sp["Rpg_Stone_Gift_Sparks"] = spawner("Way_Mote", frame([(0.2, 0.42)], 1.0, W.WARM), {0: frame([0.4], 0.0), 10: frame([1.0], 1.0), 60: frame([0.8], 0.9), 100: frame([0.1], 0.0)}, (1.2, 2.2),
                                          n=26, speed=(2.5, 9), pitch=(68, 90), emit={"X": (0, 0.7), "Z": (0, 0.7)}, lift=-2)
    sy["Rpg_Stone_Gift"] = system([("Rpg_Stone_Gift_Ring", 0.08, 0), ("Rpg_Stone_Gift_Throw", 0.2, 0), ("Rpg_Stone_Gift_Sparks", 1.2, 0.5)], 3.0, 9)
    # the fox
    sp["Rpg_Fox_Crumb_Glow"] = spawner("Way_Glow", frame([(0.6, 0.8)], 1.0, WARM), {0: frame([0.3], 0.0), 8: frame([1.0], 0.9), 60: frame([0.8], 0.6), 100: frame([0.4], 0.0)}, (3.4, 3.8))
    sp["Rpg_Fox_Crumb_Heart"] = spawner("Way_Mote", frame([(0.3, 0.38)], 1.0, HOT), {0: frame([0.2], 0.0), 8: frame([1.0], 1.0), 65: frame([0.75], 0.9), 100: frame([0.2], 0.0)}, (3.4, 3.8))
    sy["Rpg_Fox_Crumb"] = system([("Rpg_Fox_Crumb_Glow", 0, 0), ("Rpg_Fox_Crumb_Heart", 0, 0)], 4.2, 3)
    sp["Rpg_Fox_Gift_Sparks"] = spawner("Way_Mote", frame([(0.18, 0.4)], 1.0, W.WARM), {0: frame([0.4], 0.0), 10: frame([1.0], 1.0), 60: frame([0.8], 0.9), 100: frame([0.1], 0.0)}, (0.9, 1.7),
                                        n=24, speed=(2, 6.5), pitch=(60, 88), emit={"X": (0, 0.4), "Z": (0, 0.4)}, lift=-6)
    sp["Rpg_Fox_Gift_Glow"] = spawner("Way_Glow", frame([2.2], 1.0, WARM), {0: frame([0.2], 0.0), 15: frame([1.0], 0.8), 100: frame([0.8], 0.0)}, (1.1, 1.1))
    sy["Rpg_Fox_Gift"] = system([("Rpg_Fox_Gift_Glow", 0.5, 0), ("Rpg_Fox_Gift_Sparks", 0.3, 0)], 2.2, 6)
    sp["Rpg_Fox_Gone_Glow"] = spawner("Way_Glow", frame([2.6], 1.0, WARM), {0: frame([1.0], 0.9), 40: frame([0.5], 0.5), 100: frame([0.1], 0.0)}, (0.7, 0.7))
    sp["Rpg_Fox_Gone_Motes"] = spawner("Way_Mote", frame([(0.16, 0.3)], 1.0, HOT), {0: frame([0.6], 0.0), 12: frame([1.0], 1.0), 100: frame([0.1], 0.0)}, (0.8, 1.6),
                                       n=16, speed=(0.8, 2.6), pitch=(20, 90), emit={"X": (0, 0.5), "Y": (0, 0.5), "Z": (0, 0.5)}, lift=1.2)
    sy["Rpg_Fox_Gone"] = system([("Rpg_Fox_Gone_Glow", 0, 0), ("Rpg_Fox_Gone_Motes", 0, 0)], 2.0, 5)
    for d in sy.values():
        d["CullDistance"] = 90
    return sp, sy


def write():
    os.makedirs(SERVER, exist_ok=True)
    for f in os.listdir(SERVER):
        os.remove(os.path.join(SERVER, f))
    sp, sy = catalogue()
    for part, end in ((sp, "particlespawner"), (sy, "particlesystem")):
        for name, d in part.items():
            with open(os.path.join(SERVER, "%s.%s" % (name, end)), "w", encoding="utf-8") as f:
                json.dump(d, f, indent=1)
                f.write("\n")
    return len(sp), len(sy)


def look(out):
    """Each stone's light and ring as the systems lay them at their brightest, by day and by night: our own arithmetic, not the client's."""
    px, w, h = 26.0, 200, 640
    sheet = Image.new("RGB", (w * 5, h * 2))
    for r, (top, low) in enumerate((((104, 164, 218), (226, 236, 242)), ((14, 18, 44), (58, 52, 92)))):
        for i, (body, heart) in enumerate(COLOURS.values()):
            t = np.linspace(0, 1, h)[:, None, None]
            im = np.repeat(np.array(top)[None, None, :] * (1 - t) + np.array(low)[None, None, :] * t, w, axis=1) / 255.0
            im[h - 60:] = (0.93, 0.95, 0.98) if r == 0 else (0.16, 0.17, 0.27)
            im[h - 60 - int(9 * px):h - 60, w // 2 - int(1.5 * px):w // 2 + int(1.5 * px)] = (0.2, 0.27, 0.31) if r == 0 else (0.08, 0.10, 0.15)
            for tex, col, wide, y0, y1, op, add in (("Way_Shaft", body, 1.9 * 2, FOOT, HEAD, 0.9, False), ("Way_Core", heart, 1.1, FOOT, HEAD, 1.0, True), ("Way_Ring", body, 1.15 * 4, -0.55, 0.55, 0.9, False), ("Way_Glow", body, 1.5 * 2, -0.4, 0.4, 0.85, False)):
                a = Image.open(os.path.join(W.COMMON, tex + ".png")).split()[3].resize((int(wide * px), max(2, int((y1 - y0) * px))), Image.BILINEAR)
                a = np.asarray(a) / 255.0 * op
                y, x = h - 60 - int(y1 * px), w // 2 - a.shape[1] // 2
                a = a[max(0, -y):]
                y = max(0, y)
                c = np.array([int(col[j:j + 2], 16) for j in (1, 3, 5)]) / 255.0
                part = im[y:y + a.shape[0], x:x + a.shape[1]]
                im[y:y + a.shape[0], x:x + a.shape[1]] = part + a[:part.shape[0], :, None] * c if add else part * (1 - a[:part.shape[0], :, None]) + a[:part.shape[0], :, None] * c
            sheet.paste(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), (i * w, r * h))
    sheet.save(out)


if __name__ == "__main__":
    print("%d spawners, %d systems" % write())
    if "--look" in sys.argv:
        look(sys.argv[sys.argv.index("--look") + 1])
