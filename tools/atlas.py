#!/usr/bin/env python3
"""How many pixels a picture of the interface may have, and what all of them take.

    python3 tools/atlas.py                     what the pack's pictures take, by group, the largest first
    python3 tools/atlas.py fit                 the pictures that are there already, brought to the sizes below (the exporters do it by themselves)

The client packs every picture of every pack's interface, the game's own among them, into ONE atlas of 16384 by 8192 px, the largest first, and draws a red cross for
each that finds no room (Dec 24, 2026: 0.9.0 had 121 M px of ours and nearly every picture was a cross; the game's own take 17.5 M). So ours are held to MOST.
A unit here is one of ours (tools/zoom.py), of which the client draws one at Z of its own: what is wide has ONE file with about a px for each of them, which on his screen of 1440
lines is a px of the screen (0.93); what is light and soft less; and what is small has two files, a px and two for each unit of the CLIENT's, as every 9-slice has. Of a
picture and its @2x the client takes one: the larger is counted.
The kit's exporter (design/render/kit3.py put) and the road's (design/render/map6.py Pack) ask here; src/test AtlasTest holds the sum."""
import collections
import os
import re
import struct
import sys

import zoom

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "..", "assets", "Common", "UI", "Custom")
MOST = 60e6                                                 # px, of all of ours together; about 55 M is what we aim at
WIDE = 150                                                  # units: what is wider or higher than this has one file, a px a unit
ZOOMED = {"Num": zoom.of("RpgPops")}                        # a family that is not drawn at the zoom of everything else: a blow's digits

# px a unit for a family that has one file whatever its size. (A unit: the size the manifest gives it; an Art_ is shown at 320 and has 180 units.)
KIT = {"Art": 256 / 180.0, "Mat": 0.75, "Crest": 1.0, "TwentyOurs": 0.75, "TwentyFoe": 0.75, "Shatter": 1.0, "LandOurs": 1.0, "LandFoe": 1.0, "VeilGold": 1.25, "VeilWine": 1.25, "VeilNight": 1.25, "VeilFoe": 1.25, "Foe": 1.0, "Name": 1.0,
       "Dusk": 1.25, "Sash": 1.0, "PaperHead": 1.0, "PaperSide": 1.0, "PaperFoot": 1.0, "Plank": 1.0, "Rift": 1.25, "BoardHead": 1.0, "BoardSide": 1.0, "BoardFoot": 1.0, "Word": 1.0, "Big": 1.0, "Face": 1.0, "Hat": 1.0,
       "HeadMask": 1.0, "Boss": 1.0, "BossPlate": 1.0, "Tab": 1.0, "PennantShadow": 1.0, "Dish": 1.0,
       "Skill": 96 / 72.0, "Thing": 96 / 72.0, "Got": 96 / 72.0, "Card": 96 / 72.0, "Class": 96 / 72.0, "Mini": 56 / 40.0}
# strips a Sprite plays: px a unit of what a frame is drawn at. What is light alone may be soft.
STRIPS = {"Rays_Gold": 0.6, "Rays": 0.4, "Shine": 0.67, "Motes": 0.6, "Tumble": 1.0}


def zoomed(name):
    """At which zoom a piece with two files is drawn."""
    return next((z for f, z in ZOOMED.items() if re.match(f + "[A-Z]", name)), zoom.Z)


def kit(name, w, h, sheet=False):
    """px a unit for a piece of the kit that has one file; None for one that has two, at 1x and @2x."""
    fam = name.split("_")[0]
    if sheet:
        return STRIPS.get(name, STRIPS.get(fam, 1.0))
    if fam in KIT:
        return KIT[fam]
    return 1.0 if max(w, h) > WIDE else None


def way(w, h, k):
    """px a unit for a picture of the road (all have one file), painted at k."""
    return min(k, 1.0)


def measure(root=PACK):
    """{path without @2x: (px, w, h)}: of each picture the larger of its files."""
    best = {}
    for d, _s, fs in os.walk(root):
        for f in fs:
            if f.endswith(".png"):
                with open(os.path.join(d, f), "rb") as h_:
                    w, h = struct.unpack(">II", h_.read(24)[16:24])
                key = os.path.relpath(os.path.join(d, f), root).replace("@2x", "")
                if key not in best or w * h > best[key][0]:
                    best[key] = (w * h, w, h)
    return best


def groups(best):
    g = collections.defaultdict(list)
    for key, (a, w, h) in best.items():
        g[os.path.dirname(key).split("/")[-1] + "/" + re.split(r"[_\d]", os.path.basename(key)[:-4])[0]].append((a, w, h))
    return sorted(g.items(), key=lambda x: -sum(v[0] for v in x[1]))


def report(n=30):
    best = measure()
    total = sum(v[0] for v in best.values())
    by = collections.Counter()
    for key, v in best.items():
        by[os.path.dirname(key).split("/")[-1]] += v[0]
    print("%.1f M px of %.0f: %s" % (total / 1e6, MOST / 1e6, ", ".join("%s %.1f" % (k, v / 1e6) for k, v in by.most_common())))
    for name, l in groups(best)[:n]:
        big = max(l)
        print("%6.2f  %-18s %4d, the largest %d x %d" % (sum(v[0] for v in l) / 1e6, name, len(l), big[1], big[2]))
    return total


if __name__ == "__main__":
    if sys.argv[1:2] == ["fit"]:
        sys.path.insert(0, os.path.join(HERE, "..", "design", "render"))
        if "way" not in sys.argv:
            import kit3
            kit3.refit()
        if "kit" not in sys.argv:
            import map6
            map6.refit()
    report()
