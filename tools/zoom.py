#!/usr/bin/env python3
"""How large the interface is drawn: the one place that says it (Angel, Dec 25, 2026: "the ui is too big maybe like 30% smaller").

Two kinds of units, and only here one becomes the other:
    ours        what everything is laid in: the generators' numbers, rpg/hud.json, rpg/way.json, rpg/speech.json, a piece's w and h in rpg/kit.json, every number of the Java.
                The screen is 1920 / Z by 1080 / Z of them, so what is smaller has more room round it, and everything keeps to its own edge or to the middle.
    the client's   what stands in a .ui file and in an anchor the Java sends: the window's height over 1080. One of ours is Z of them.
The doors: tools/hud_ui.py, tools/way_ui.py and tools/speech_ui.py where they write the markup; world/Zoom.java (it reads these numbers from rpg/hud.json) where the Java
sends an anchor (BattleHud.place, BattleHud.barAt, SpeechHud.at, Sent.place); design/render/kit3.py put, design/render/map6.py Pack.save and tools/speech_ui.py where a picture
is written: what is painted at two px of ours comes out at two px of the client's, brought down once.

To change the size: change Z (or a root's own number), run the three generators, `python3 tools/atlas.py fit`, and the tests of the interface.
"""
import math

Z = 0.7                                                     # of everything
# what stands in the world's picture is not interface: a blow's number over a body, a great moment's crest, an enemy's own card, the map before one's eyes
ROOTS = {"RpgPops": 0.8, "RpgMoment": 0.75, "RpgTitle": 0.75, "RpgMap": 0.8}
LEAST = 13                                                  # no letter is set smaller than this, in the client's units (17 px on his screen)
SCREEN = (1920, 1080)                                       # the client's units on a window of 16 to 9


def of(root):
    """The zoom of a file's root."""
    return ROOTS.get(root, Z)


def screen(z=Z):
    """How large the screen is in units of ours."""
    return SCREEN[0] / z, SCREEN[1] / z


def out(v, z=Z):
    """A place or a size on its way out: whole units of the client's. The Java rounds the same way (Zoom.out)."""
    return int(math.floor(v * z + 0.5))


def type_(px, z=Z):
    """The size a letter of px is set at in the client's units."""
    return max(LEAST, out(px, z))


def real(px, z=Z):
    """... and what that is in ours: what a line is measured by."""
    return type_(px, z) / z


def gap(px, z=Z):
    """What parts two runs of a line of letters of px, in ours: a space's width, whole units of the client's (Lines.gap)."""
    return max(2, out(0.26 * type_(px, z), 1.0)) / z


def units(n, z=Z):
    """Whole units of ours that come out as n of the client's."""
    return int(round(n / z))
