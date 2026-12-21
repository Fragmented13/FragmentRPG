#!/usr/bin/env python3
"""The fight's own particle assets (first pieces: Dec 4, 0.1.8).

Two kinds, both written into the pack (assets/, committed like the kit):

1. Systems put together from the game's own spawners, by name. The game's ice effects each carry one see-through
   white layer (RenderMode BlendAdd) that adds itself to whatever is behind it, and behind a fight is a lawn: Frost Bolt
   read lime in three fights. A system of ours lists the same game's solid layers (Erosion, BlendLinear) and leaves the
   see-through one out. Nothing of the game's is copied: a system is a list of names and where each plays.

2. Trial flipbooks: an effect drawn frame by frame, played by ONE particle over its life (the game does the same:
   Explosion_Big_Smoke_Main plays 16 frames of Smoke_Tall.png by FrameIndex keys). The trial sheets are rendered with
   pixelfx (https://github.com/patch-gg/pixelfx, MIT; these three effects adapt Hugo Duprez's Sprite Fusion effects,
   MIT) and cut here to the game's layout. They are in no fight: /rpg check 9 <name> shows one. NOTICE.md credits them.

    python3 tools/fx_rpg.py                      the JSON again (systems, and each flipbook's spawner from its texture)
    python3 tools/fx_rpg.py --pixelfx <checkout> the trial textures again too (needs node; the checkout stays outside
                                                 this repository)
    python3 tools/fx_rpg.py sheet <out.png>      every flipbook's frames on one sheet, to look at
    python3 tools/fx_rpg.py ink <name> [out.png] one flipbook's drawings on a lawn, on white and by night, each with its
                                                 time and how much of its frame it inks (prints the shares)

What the game showed (Dec 4, 0.1.8; tech notes, "Our own particles"): the client plays a pack's flipbook; a Scale of 1
draws a texture at 32 px a block whatever the frame's size (a frame of 178 px came out some 5.6 blocks wide), so a
flipbook's Scale is 32 over the density it is meant for; OneToOne with X alone keeps the frame's shape; a negative
CameraOffset draws it in front of the unit it plays on; and the scale given with a spawn works (check 9's number).
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image

import fx_draw

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(REPO, "assets", "Server", "Particles", "FragmentRPG")
COMMON = os.path.join(REPO, "assets", "Common", "Particles", "FragmentRPG")
TEX = "Particles/FragmentRPG"

# ------------------------------------------------------------------------------------------- 1. the game's spawners

# id -> (what it is, [(the game's spawner, up, delay)], how long the system lives)
SYSTEMS = {
    "Rpg_Frost_Hit": ("An ice bolt lands: a ring snaps out, spikes stand on the target, then break into shards and "
                      "snow. The game's Effect_Snow_Impact without its white smoke, and with the charged shot's ring.",
                      [("Ability_Ice_Impact_Shockwave", 0.3, 0.0), ("StatusSnow_IceShard", 0.3, 0.0),
                       ("StatusSnow_Flash", 0.5, 0.55), ("StatusSnow_Sparks", 0.6, 0.55), ("StatusSnow_Fragment", 0.2, 0.55)],
                      1.8),
    "Rpg_Chill": ("Chill, while it holds: snow falls round the unit and frost specks drift. The game's Effect_Snow "
                  "without its white column.",
                  [("StatusSnow_Snow", 0.9, 0.0), ("Weapon_Frost_Specks", 0.3, 0.0)],
                  1.6),
    "Rpg_Threat": ("The ground under someone a wound-up blow will reach: a red rim that comes up, holds and turns orange, a "
                   "second and a half at a time. The game's slam warning without its two filled circles.",
                   [("Feastmaster_Slam_Indicator_Edge", 0.0, 0.0)],
                   1.5),
    # The two beats of the block ice spikes (design/render/prop3.py; props.json names them). Trials, as the prop is:
    # light and motion are flat pictures and small sprites, what stands on the ground is the prop's own blocks.
    "Rpg_Trial_SpikesErupt": ("The block spikes come out of the ground under a target: the frost burst over it (the trial "
                              "flipbook). Played at the target's feet. The game's ring along the ground was in it in "
                              "0.1.10 and was not seen under the crystals; the prop's own frost is the mark on the ground.",
                              [("Rpg_Trial_FrostBurst", 0.9, 0.0)],
                              1.2),
    "Rpg_Trial_SpikesBreak": ("The block spikes break: a flash, sparks and small fragments among the blocks that fly. "
                              "Played at the target's feet.",
                              [("StatusSnow_Flash", 0.9, 0.0), ("StatusSnow_Sparks", 0.9, 0.0), ("StatusSnow_Fragment", 0.5, 0.0)],
                              1.2),
}

# a spawner of ours that a system above names is a flipbook: it faces the camera whatever way the system is turned
FIXED = ("Rpg_",)


def system(spawners, life):
    out = []
    for sid, up, delay in spawners:
        g = {"SpawnerId": sid}
        if sid.startswith(FIXED):
            g["FixedRotation"] = True
        if up:
            g["PositionOffset"] = {"Y": float(up)}
        if delay:
            g["StartDelay"] = float(delay)
        out.append(g)
    return {"Spawners": out, "LifeSpan": float(life), "CullDistance": 96, "BoundingRadius": 4.0, "IsImportant": False}


# ------------------------------------------------------------------------------------------- 2. flipbooks

PPB = 64            # the game draws a character at 64 px a block; a flipbook's pixels are laid at the same density
COLS = 4            # unless it names its own (ppb): the claw's marks are drawn small and are laid at 40

# name -> the pixelfx effect, its options, the frames taken (of its 30 a second), where its middle is, and how it plays
#   centre: "burst" = the middle of what the first frame shows (an impact: it plays at a chest)
#           "ground" = the effect's own origin (it stands on the ground: it plays at the feet)
#           "box" = the middle of everything it ever shows
#   clip: (x0, y0, x1, y1) in pixelfx's own frame: only that part is kept, before the box is measured
FLIPBOOKS = {
    "Trial_FrostBurst": dict(fx="impacts/crit-hit", opts={"palette": ["#0c1430", "#162c5c", "#1f4f94", "#2f7fcc", "#58b4ec", "#9bdcff", "#d8f4ff", "#ffffff"], "light": 0.4},
                             take=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 19, 23], centre="burst", camera=-0.6,
                             what="An impact in ice colours: a star slams in white, a ring breaks into arcs, shards fly."),
    "Trial_IceSpikes": dict(fx="ice/ice-spikes", opts={"light": 0.35},
                            take=[3, 6, 9, 12, 18, 30, 40, 42, 44, 46, 48, 51, 54, 60, 68, 78], centre="ground", camera=-0.3, wide=250,
                            what="Spikes punch up along the ground, flash white, shatter, and their rubble fades."),
    "Trial_Claw": dict(fx="melee/claw-swipe", opts={"light": 0.35},
                       take=[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 15, 17, 19, 21, 23], centre="box", camera=-0.7, ppb=40,
                       what="Three claw marks rake down, white hot, cool to red and close."),
    # Dec 6, step 2 (the hits with no drawing yet): a blade's slash. pixelfx's sword slash in steel, not its own blue,
    # which beside the ice impact would read as ice: a pale crescent, a glint at its tip, warm sparks off the edge.
    # Its crescent is twelve pixels thick whatever its radius, so a smaller radius (28 for its own 42) gives a thicker
    # moon for its size, which the prop then shows larger: at its own radius the cut was a hair across a wolf (seen
    # in the game on Dec 6). Its sparks start warm: its own palest yellow reads lime over a lawn.
    "Trial_Slash": dict(fx="melee/sword-slash", opts={"palette": ["#2b3046", "#4d5673", "#7f8aa8", "#b3bfd8", "#dbe3f0", "#f3f6fb", "#ffffff"], "light": 0.35,
                                                      "radius": 28, "sparks": ["#fff0c0", "#ffc04a", "#ff8a2a", "#f2561d"]},
                        take=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16], centre="box", camera=-0.7, ppb=38,
                        # even about the crescent's own middle (55, 59 in its frame), and no taller than a prop at a
                        # wolf's chest can hang without dipping under the floor: the last sparks and motes fly out of it
                        clip=(23, 27, 101, 91),
                        what="A blade's slash: a pale steel crescent sweeps across, a glint at its tip, sparks off its edge, and its arc lingers as dots."),
}


def render(checkout, name, spec, scratch):
    """pixelfx's own sheet for one effect: (frames as RGBA images, fps, frame count, origin)."""
    out = os.path.join(scratch, name)
    subprocess.run(["node", os.path.join(checkout, "tools", "render.mjs"), spec["fx"], "--sheet", "--no-actor", "--out", out,
                    "--opts", json.dumps(spec["opts"])], check=True, stdout=subprocess.DEVNULL)
    folder = os.path.join(out, *spec["fx"].split("/"))
    base = spec["fx"].split("/")[1]
    meta = json.load(open(os.path.join(folder, base + ".json")))
    sheet = Image.open(os.path.join(folder, base + ".png")).convert("RGBA")
    frames = [sheet.crop((f["frame"]["x"], f["frame"]["y"], f["frame"]["x"] + f["frame"]["w"], f["frame"]["y"] + f["frame"]["h"]))
              for f in meta["frames"]]
    px = meta["meta"]["pixelfx"]
    return frames, px["fps"], px["frames"], px["pivot"]


# ------------------------------------------------------------------------------------- 2b. flipbooks drawn here
# pixelfx has no bite, and Angel asked for one (Dec 5: "either claws or a bite would be better"), so this one is drawn
# by this file, pixel by pixel, in the claw swipe's manner: hard pixels, white hot at the hit, cooling to red, the
# last frames thinned to dots. It needs no checkout: every run writes it again.

HOT = ["#6a1206", "#b82c0a", "#ee6410", "#ffa826", "#ffde72", "#fff4d4", "#ffffff"]        # the claw's ramp, and white


def _hash(x, y, salt):
    """A number in 0..1 for a pixel: the same every run."""
    n = (x * 374761393 + y * 668265263 + salt * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def bite_frames():
    """Sixteen drawings of a bite, 60 px square at 40 px a block: two jaws of fangs come together, snap with a flash
    along the line where they meet, hold, let go, and leave an oval of tooth marks that cools and thins."""
    w = h = 60
    cx, cy = 30, 30
    upper = [(-16, 15, 3.6), (-6, 10, 3.0), (6, 10, 3.0), (16, 15, 3.6)]              # x from the middle, length, half its base
    lower = [(-11, 13, 3.3), (0, 9, 2.8), (11, 13, 3.3)]
    bow = 0.016                                                                    # the gums' curve: the sides nearer the bite line
    shut_up, shut_low = cy - 17, cy + 13                                           # where each gum's middle is when the jaws are shut
    #        how far open, the jaws' heat, how much of them is left, the marks' heat, how much of them is left
    life = [(7, 5, 1.0, None, 0), (3, 6, 1.0, None, 0), (0, 6, 1.0, None, 0), (0, 5, 1.0, None, 0),
            (0, 4, 1.0, None, 0), (2, 3, 1.0, 6, 1.0), (4, 2, 0.8, 5, 1.0), (5, 1, 0.45, 4, 1.0),
            (0, None, 0, 4, 1.0), (0, None, 0, 3, 1.0), (0, None, 0, 3, 1.0), (0, None, 0, 2, 1.0),
            (0, None, 0, 2, 0.85), (0, None, 0, 1, 0.65), (0, None, 0, 1, 0.42), (0, None, 0, 0, 0.24)]
    sparks = []
    for i in range(10):                                                            # thrown from the two ends of the bite line at the snap
        side = -1 if i % 2 == 0 else 1
        sparks.append((side, 1.6 + 2.2 * _hash(i, 3, 7), -1.8 + 3.0 * _hash(i, 5, 11), int(2 * _hash(i, 9, 13))))
    frames = []
    for f, (gap, heat, left, mark, mark_left) in enumerate(life):
        px = {}

        def put(x, y, level, salt=0, keep=1.0):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < w and 0 <= y < h and (keep >= 1 or _hash(x, y, salt + f) < keep):
                px[(x, y)] = max(px.get((x, y), -1), max(0, min(6, level)))

        if mark is not None:                                                       # the marks: an oval of holes, a row from each jaw
            for sign, teeth, row in ((1, upper, cy - 7), (-1, lower, cy + 6)):
                for x0, length, half in teeth:
                    top = row + sign * bow * x0 * x0 * 0.9
                    deep = 8 if length > 12 else 5                                 # a canine's hole is longer, and wider at its mouth
                    for d in range(deep):
                        wide = (2 if length > 12 and d < 3 else 1) if d < deep - 2 else 0     # a wedge, its point toward the bite line
                        for dx in range(-wide, wide + 1):
                            put(cx + x0 + dx, top + sign * d, mark - (1 if abs(dx) == wide and wide else 0), 31, mark_left)
                    if sign < 0 and 9 <= f <= 13:                                  # and what runs from the lower ones
                        for d in range(1, f - 7):
                            put(cx + x0, top + d, max(0, mark - 1), 41, mark_left * 0.9)
        if heat is not None:
            for sign, teeth, shut in ((1, upper, shut_up), (-1, lower, shut_low)):
                gum = shut - sign * gap
                for x in range(-21, 22):                                           # the gum: a bowed band three pixels thick
                    y = gum + sign * bow * x * x
                    for t in range(3):
                        put(cx + x, y - sign * t, heat - 2 - (1 if t == 2 or abs(x) > 18 else 0), 17, left * (1.0 if abs(x) < 20 else 0.6))
                for x0, length, half in teeth:                                     # the fangs: hot along the middle and at the tip
                    base = gum + sign * bow * x0 * x0
                    for d in range(length + 1):
                        wide = half * (1 - d / (length + 0.6)) ** 0.8
                        for dx in range(-4, 5):
                            if abs(dx) <= wide:
                                edge = abs(dx) > wide - 1.0 and wide > 1.2
                                put(cx + x0 + dx, base + sign * d, heat - (1 if edge else 0) + (1 if d > length - 3 else 0), 23, left)
                    if f == 1:                                                     # the streak a closing fang leaves behind it
                        for d in range(2, 8 if length > 12 else 5):
                            put(cx + x0, base - sign * (d + 2), 4 - d // 3, 29, 0.75)
        if f in (2, 3):                                                            # the snap: a white line where the jaws meet
            reach = 23 if f == 2 else 15
            for x in range(-reach, reach + 1):
                thick = (1.9 if f == 2 else 1.0) * (1 - (abs(x) / (reach + 1.0)) ** 1.6)
                for dy in range(-2, 3):
                    if abs(dy) <= thick:
                        put(cx + x, cy + dy, 6 if abs(dy) < max(1, thick - 0.6) else 5, 43)
        if 2 <= f <= 6:
            t = f - 2
            for side, vx, vy, size in sparks:
                x, y = cx + side * (22 + vx * t), cy + vy * t + 0.35 * t * t
                level = 6 - t - (0 if size else 1)
                put(x, y, level, 47)
                if size and t < 3:
                    put(x - side, y, level - 1, 47)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for (x, y), level in px.items():
            c = HOT[level]
            img.putpixel((x, y), (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255))
        frames.append(img)
    return frames


# ------------------------------------------------------------------------------------- 2c. three more, Dec 6
# Step 2 of the order Angel took on Dec 5: the hits that still land as one of the game's particle systems. pixelfx has
# a slash (above) and nothing that reads as a burst of fire on a body, an arrow's hit or an arcane hit at this size
# (its explosion stands on a floor and is mostly smoke, its sparks are a spray along one way, its mana burst is cut
# off flat where its floor was). So these three are drawn here, in the bite's manner: hard pixels, white at the hit,
# cooling down a ramp of seven, the last frames thinned to dots. Each has a shape of its own, so that the four read
# apart without their colour: a ball that bursts into licks, a star with splinters and a small wound, a star with a
# ring of runes that pop one by one.

BONE = ["#2e1c0e", "#5e3d1c", "#96682e", "#cfa456", "#f0d898", "#fff3d0", "#ffffff"]       # an arrow: wood, bone, white
ARCANE = ["#1c0f3a", "#3b1d78", "#6a2fc0", "#a24bf0", "#d48cff", "#f1d6ff", "#ffffff"]     # violet to white


class Levels:
    """One drawing as levels of a ramp: a pixel keeps the hottest level put on it. keep under 1 thins by a dither
    that is the same every run."""

    def __init__(self, w, h, frame):
        self.w, self.h, self.f, self.px = w, h, frame, {}

    def put(self, x, y, level, ramp=0, salt=0, keep=1.0):
        x, y = int(round(x)), int(round(y))
        if not (0 <= x < self.w and 0 <= y < self.h) or level < 0:
            return
        if keep < 1 and _hash(x, y, salt) >= keep:
            return
        old = self.px.get((x, y))
        if old is None or level >= old[1] or ramp != old[0]:
            self.px[(x, y)] = (ramp, min(6, int(level)))

    def disc(self, cx, cy, r, level, ramp=0, salt=0, keep=1.0, lit=True):
        """A filled round, hottest a little up and left of its middle, a level cooler at its rim."""
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                d = math.hypot(x - cx, y - cy)
                if d > r:
                    continue
                core = math.hypot(x - (cx - 0.22 * r), y - (cy - 0.22 * r)) if lit else d
                step = 1 if core < 0.42 * r else 0 if d < 0.78 * r else -1
                self.put(x, y, level + step, ramp, salt, keep)

    def ring(self, cx, cy, r, level, ramp=0, salt=0, keep=1.0, arcs=0, gap=0.3, turn=0.0, thick=1):
        """A ring a pixel or two thick; arcs: broken into so many, each gap this share of an arc."""
        n = max(24, int(2 * math.pi * r * 1.6))
        for i in range(n):
            a = 2 * math.pi * i / n
            if arcs:
                t = ((a - turn) / (2 * math.pi) * arcs) % 1.0
                if t < gap:
                    continue
            for k in range(thick):
                self.put(cx + (r - k) * math.cos(a), cy + (r - k) * math.sin(a), level, ramp, salt, keep)

    def ray(self, cx, cy, angle, r0, r1, level, ramp=0, salt=0, keep=1.0, wide=0.0):
        """A straight stroke from r0 to r1 out from a point; wide: half its width at r0, tapering to a pixel at r1."""
        n = max(1, int((r1 - r0) * 2))
        ca, sa = math.cos(angle), math.sin(angle)
        for i in range(n + 1):
            r = r0 + (r1 - r0) * i / n
            half = wide * (1 - i / (n + 1.0))
            steps = int(half * 2) + 1
            for j in range(-steps, steps + 1):
                o = j / 2.0
                if abs(o) <= half + 0.01:
                    self.put(cx + r * ca - o * sa, cy + r * sa + o * ca, level - (1 if abs(o) > max(0.4, half - 0.6) and half > 1 else 0), ramp, salt, keep)

    def image(self, ramps):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for (x, y), (ramp, level) in self.px.items():
            c = ramps[ramp][level]
            img.putpixel((x, y), (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255))
        return img


def _wave(turn, salt, lobes=(5, 9, 14)):
    """A ragged number in -1..1 round a circle (turn in 0..1): a few waves of different counts, each with its own start."""
    v = 0.0
    for i, n in enumerate(lobes):
        v += math.sin(2 * math.pi * (turn * n + _hash(n, i, salt))) / (1.0 + 0.6 * i)
    return v / 1.9


def _clumps(turn, depth, cells, salt):
    """Value noise in 0..1 on a ring: turn (0..1) wraps after so many cells; depth is in cells."""
    x, y = turn * cells, depth
    xi, yi = math.floor(x), math.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def at(i, j):
        return _hash(int(i) % cells, int(j) + 64, salt)
    top = at(xi, yi) * (1 - fx) + at(xi + 1, yi) * fx
    low = at(xi, yi + 1) * (1 - fx) + at(xi + 1, yi + 1) * fx
    return top * (1 - fy) + low * fy


def fire_frames():
    """Sixteen drawings of a burst of fire, 64 px square at 40 px a block: a white point, a sun with rays, a ball of
    flame with a spiked rim, then a ragged fireball that swells, hollows into a ring of flame that leans upward,
    tears into clumps and cools from yellow through orange to red cinders; sparks fly past it, and embers rise last."""
    w = h = 64
    cx, cy = 32.0, 34.0
    sparks = [(2 * math.pi * _hash(i, 5, 11), 0.8 + 0.5 * _hash(i, 6, 13), int(3 * _hash(i, 7, 15))) for i in range(16)]
    embers = [(-17 + 34 * _hash(i, 8, 17), -8 + 18 * _hash(i, 12, 29), 1.3 + 1.5 * _hash(i, 9, 19), 0.8 + 0.9 * _hash(i, 10, 21), int(4 * _hash(i, 11, 25)))
              for i in range(11)]
    #         outer radius, hollow, hottest level, how ragged its rim is, how much of it the tearing leaves
    life = {4: (19.0, 0.0, 5, 2.5, 1.0), 5: (22.5, 4.0, 5, 3.4, 1.0), 6: (25.0, 9.5, 4, 4.0, 0.82), 7: (26.8, 13.5, 4, 4.4, 0.68),
            8: (28.0, 16.5, 3, 4.6, 0.56), 9: (28.8, 18.5, 3, 4.6, 0.45), 10: (29.3, 20.0, 2, 4.6, 0.35), 11: (29.6, 21.0, 2, 4.4, 0.26),
            12: (29.8, 21.8, 1, 4.2, 0.18), 13: (30.0, 22.4, 1, 4.0, 0.12), 14: (30.0, 22.8, 0, 3.8, 0.07), 15: (30.0, 23.0, 0, 3.6, 0.04)}
    frames = []
    for f in range(16):
        d = Levels(w, h, f)
        if f == 0:
            d.disc(cx, cy, 5.5, 6, lit=False)
        elif f == 1:
            d.disc(cx, cy, 10.5, 5, lit=False)
            d.disc(cx, cy, 6.5, 6, lit=False)
            for k in range(10):
                d.ray(cx, cy, 2 * math.pi * k / 10 + 0.2, 11, 15 + 3 * (k % 2), 5)
        elif f <= 3:
            # the ball: a rim of nine flame points, white at its heart
            body, deep = (11.0, 3.5) if f == 2 else (11.5, 7.0)
            for y in range(h):
                for x in range(w):
                    r = math.hypot(x - cx, y - cy)
                    turn = math.atan2(y - cy, x - cx) / (2 * math.pi)
                    spike = 1 - abs(((turn * 9 + 0.21) % 1.0) - 0.5) * 2            # 1 on a point, 0 between two
                    edge = body + deep * spike ** 1.7
                    if r <= edge:
                        d.put(x, y, 6 if r < 5.5 - (f - 2) else 5 if r < 9.0 - (f - 2) * 0.5 else 4 if r < edge - 2.2 else 3)
            d.ring(cx, cy, 19 if f == 2 else 24.5, 4 if f == 2 else 3, salt=3, keep=1 if f == 2 else 0.8, arcs=0 if f == 2 else 9, gap=0.3, turn=0.3)
        else:
            outer, hollow, top, ragged, left = life[f]
            t = f - 4
            lift = 0.9 * t                                                         # the whole of it rises as it cools
            for y in range(h):
                for x in range(w):
                    dx, dy = x - cx, y - (cy - lift * 0.45)
                    r = math.hypot(dx, dy)
                    turn = (math.atan2(dy, dx) / (2 * math.pi)) % 1.0
                    up = max(0.0, -dy / (r + 1e-6))                                # 1 straight up
                    rim = outer + ragged * _wave(turn, 31 + f // 2) + up * up * (1.2 * t if t < 6 else 7.0) - (1 - up) * 0.25 * t
                    inner = hollow * (1.0 + 0.22 * _wave(turn, 37, lobes=(4, 7, 11))) + (0 if hollow == 0 else (1 - up) * 1.5)
                    if r > rim or r < inner:
                        continue
                    band = (r - inner) / max(1e-6, rim - inner)                    # 0 at the hollow, 1 at the rim
                    if left < 1:                                                   # torn into clumps that move out with the ring
                        ring_r = (outer + hollow) / 2
                        cells = max(6, int(round(2 * math.pi * ring_r / 6.5)))
                        if _clumps(turn, r / 6.0 - 0.33 * t, cells, 41) < 1 - left - 0.15 * (0.5 - abs(band - 0.5)):
                            continue
                    if hollow == 0:                                                # still a ball: hottest at its heart
                        level = top + (1 if r < 4.5 else 0) - (0 if r < 10 else 1 if r < rim - 2.5 else 2)
                    else:                                                          # a ring: hottest a third of the way out
                        level = top - (0 if 0.16 < band < 0.58 else 1 if 0.05 < band < 0.84 else 2)
                    d.put(x, y, level)
            for a, speed, late in sparks:
                k = t - late
                if 0 <= k <= 6:
                    r = (17 + 13 * (1 - 0.66 ** (k + 1)) / 0.34 * 0.36) * speed
                    x, y = cx + r * math.cos(a), cy + r * math.sin(a) + 0.10 * k * k
                    d.put(x, y, 6 - k)
                    if k < 3:
                        d.put(x - math.cos(a), y - math.sin(a), 5 - k)
            for x0, y0, rise, wob, late in embers:
                k = t - 4 - late
                if k < 0:
                    continue
                y = cy + y0 - rise * k
                x = cx + x0 + wob * math.sin(k * 1.3 + x0)
                level = 4 - k // 2
                if level >= 0:
                    d.put(x, y, level)
                    if k < 3:
                        d.put(x, y + 1, level - 1)
        frames.append(d.image([HOT]))
    return frames


def arrow_frames():
    """Sixteen drawings of an arrow's hit, 60 px square at 40 px a block: a bold four-pointed star where the point
    goes in, a ring that breaks at once, splinters of wood and bone thrown out in straight lines that drop, a piece
    of the shaft that tumbles away, and a small red wound that stays a moment, runs, and thins to dots."""
    w = h = 60
    cx = cy = 30.0
    splinters = [(2 * math.pi * (i + 0.6 * _hash(i, 1, 31)) / 9 + 0.35, 4.6 + 3.4 * _hash(i, 2, 33), 5 + int(4 * _hash(i, 3, 35)), i % 3 != 1)
                 for i in range(9)]
    flecks = [(-9 + 18 * _hash(i, 4, 37), 0.7 + 0.6 * _hash(i, 5, 39), _hash(i, 6, 41) < 0.5) for i in range(4)]
    frames = []
    for f in range(16):
        d = Levels(w, h, f)
        # the wound: two short strokes that cross, red, under everything else
        if f >= 2:
            level = [2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0][f - 2]
            keep = [1, 1, 1, 1, 1, 1, 1, 1, 1, 0.85, 0.7, 0.55, 0.4, 0.25][f - 2]
            for a, reach in ((math.radians(52), 3.8), (math.radians(128), 2.8)):
                for sign in (1, -1):
                    d.ray(cx, cy, a + (math.pi if sign < 0 else 0), 0, reach, level, ramp=1, salt=43, keep=keep, wide=0.9 if f < 9 else 0.5)
            d.put(cx, cy, level + 1, ramp=1, salt=43, keep=keep)
            if 6 <= f <= 12:                                                       # and what runs from it
                for k in range(1, min(6, f - 4)):
                    d.put(cx + 1, cy + 2 + k, max(0, level - 1), ramp=1, salt=45, keep=keep * 0.9)
        # the ring: whole for one drawing, then five arcs that open, then dots
        if 1 <= f <= 5:
            d.ring(cx, cy, [8, 13, 17.5, 21, 23.5][f - 1], [5, 4, 4, 3, 2][f - 1], salt=47, keep=[1, 1, 0.85, 0.6, 0.35][f - 1],
                   arcs=0 if f == 1 else 5, gap=[0, 0.3, 0.42, 0.52, 0.6][f - 1], turn=0.9, thick=2 if f == 1 else 1)
        # the star: long up and down and across, short between; bold for two drawings, gone by the fourth
        if f <= 2:
            long, short, heat, wide = [(14, 7, 6, 2.4), (20, 9, 6, 1.9), (8, 4, 5, 1.2)][f]
            for k in range(4):
                d.ray(cx, cy, math.pi / 2 * k, 0, long, heat, wide=wide)
                d.ray(cx, cy, math.pi / 2 * k + math.pi / 4, 0, short, heat - 1, wide=wide * 0.6)
            d.disc(cx, cy, [4.2, 3.6, 2.4][f], 6, lit=False)
        # the splinters: straight, flung out, then dropping; some bone, some wood; two pixels thick while they are near
        if 2 <= f <= 11:
            t = f - 2
            for a, speed, length, bone in splinters:
                r = 7 + speed * (1 - 0.72 ** (t + 1)) / 0.28 * 0.62
                x, y = cx + r * math.cos(a), cy + r * math.sin(a) + 0.11 * t * t
                tilt = a + 0.22 * t * (1 if math.cos(a) > 0 else -1)                # each turns a little as it flies
                n = max(2, length - t // 2)
                level = (5 if bone else 3) - t // 3
                keep = 1.0 if t < 6 else [0.8, 0.6, 0.42, 0.25][t - 6]
                for k in range(n):
                    px, py = x + (k - n / 2) * math.cos(tilt), y + (k - n / 2) * math.sin(tilt)
                    d.put(px, py, level - (1 if k == 0 else 0), salt=49, keep=keep)
                    if t < 3 and 0 < k < n - 1:
                        d.put(px - math.sin(tilt), py + math.cos(tilt), level - 1, salt=49, keep=keep)
        # a piece of the shaft: wood with a pale end, thrown up and back, tumbling
        if 2 <= f <= 10:
            t = f - 2
            x, y = cx - 6 - 2.3 * t, cy - 7 - 3.4 * t + 0.42 * t * t
            tilt = -0.9 + 0.75 * t
            level = 3 - t // 4
            keep = 1.0 if t < 6 else 0.6
            for k in range(-4, 5):
                px, py = x + k * math.cos(tilt), y + k * math.sin(tilt)
                d.put(px, py, 5 if k == 4 else level, salt=53, keep=keep)
                if abs(k) < 4 and t < 5:
                    d.put(px - math.sin(tilt), py + math.cos(tilt), level - 1, salt=53, keep=keep)
        # the fletching: a few small flecks that drift down
        if 3 <= f <= 14:
            t = f - 3
            for x0, fall, left in flecks:
                x = cx + x0 + (1.6 if left else -1.6) * math.sin(t * 0.9 + x0)
                y = cy - 7 + fall * t * 1.5
                level = 5 - t // 3
                keep = 1.0 if t < 8 else 0.55
                d.put(x, y, level, salt=51, keep=keep)
                d.put(x + (1 if left else -1), y - 1, level - 1, salt=51, keep=keep)
                if t < 6:
                    d.put(x + (2 if left else -2), y - 2, level - 2, salt=51, keep=keep)
        frames.append(d.image([BONE, HOT]))
    return frames


RUNES = ["#.#.#/.###./..#../..#../..#..", "..#../.#.#./#...#/.#.#./..#..", "..#../.#.../#..../.#.../..#..",
         "..#../.###./#.#.#/..#../..#..", "#...#/##..#/#.#.#/#..##/#...#", "#...#/.#.#./..#../.#.#./#...#"]


def arcane_frames():
    """Sixteen drawings of an arcane hit, 60 px square at 40 px a block, as one motion: a point in a violet ring,
    an eight-pointed star that swells into a disc of light with a ring of six runes round it, the light opening
    from its middle and thinning away while the ring of runes widens and turns, then the ring breaking at its six
    notches into arcs that turn on, thin and cool, each rune left as a spark; a small star turns the other way in
    the middle and shrinks, and motes are thrown outward. Nothing jumps: every part is where it was a drawing ago,
    a little further on. (The first take, in a fight in 0.1.27, was a thin star, a circle seen for four drawings
    and runes that popped one after another in different places: Angel, Dec 9: "its only seen for like 3/4 frames
    ... like the arcane hit teleports through its animation".)"""
    w = h = 60
    cx = cy = 29.5
    ticks = [0, 2, 4, 6, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52]      # the sixtieths each drawing comes at
    spin = 0.06                                   # radians a tick: the ring turns a half turn in its life
    broad = 5.8                                   # how broad the ring of runes is, in px
    #    the ring's outer radius, how far the light has opened from the middle, the ring's level, how much of it a
    #    dither keeps, the gap at each notch (a share of a sixth of the ring), the light's level, and how much of the
    #    light is left: under 1 it stands as twenty-four rays between the star and the ring, each that share of its cell
    life = {3: (19.0, 0.0, 4, 1.0, 0.0, 5, 1.0), 4: (22.5, 5.5, 4, 1.0, 0.0, 4, 0.9), 5: (25.0, 10.5, 4, 1.0, 0.0, 4, 0.74),
            6: (26.6, 15.0, 4, 1.0, 0.07, 4, 0.56), 7: (27.6, 18.6, 4, 1.0, 0.12, 3, 0.36), 8: (28.3, 21.0, 3, 1.0, 0.2, 3, 0.2),
            9: (28.8, 23.0, 3, 0.94, 0.3, 3, 0.0), 10: (29.1, 24.2, 3, 0.82, 0.42, 3, 0.0), 11: (29.3, 25.1, 3, 0.66, 0.54, 3, 0.0),
            12: (29.4, 25.8, 2, 0.5, 0.64, 2, 0.0), 13: (29.5, 26.4, 2, 0.36, 0.73, 2, 0.0), 14: (29.5, 26.9, 2, 0.22, 0.81, 2, 0.0),
            15: (29.5, 27.3, 2, 0.11, 0.87, 2, 0.0)}
    motes = [(2 * math.pi * (i + 0.6 * _hash(i, 1, 61)) / 12, 0.7 + 0.55 * _hash(i, 2, 63), int(3 * _hash(i, 3, 65))) for i in range(12)]
    frames = []
    for f in range(16):
        d = Levels(w, h, f)
        turn = spin * ticks[f]

        def star(points, hollows, level, core, at=0.0, rim=None):
            """An eight-pointed star, filled: its points reach `points`, the hollows between them `hollows`; hotter
            toward its middle, and its edge a rim of another level."""
            for y in range(h):
                for x in range(w):
                    dx, dy = x - cx, y - cy
                    r = math.hypot(dx, dy)
                    part = ((math.atan2(dy, dx) - at) / (2 * math.pi) * 8) % 1.0
                    edge = hollows + (points - hollows) * abs(part - 0.5) * 2      # straight from a hollow to a point
                    if r <= edge:
                        if rim is not None and r > edge - 1.4:
                            d.put(x, y, rim)
                        else:
                            d.put(x, y, level + (2 if r < core * 0.5 else 1 if r < core else 0))

        if f == 0:
            d.disc(cx, cy, 4.2, 6, lit=False)
            d.ring(cx, cy, 8.0, 3, thick=2)
            for k in range(8):
                d.ray(cx, cy, math.pi / 4 * k + 0.2, 9.5, 12.5 if k % 2 == 0 else 11, 4)
        elif f == 1:
            star(14.5, 9.0, 4, 7.0, at=turn, rim=2)
            d.ring(cx, cy, 16.5, 3)
        elif f == 2:
            star(19.0, 13.0, 4, 10.0, at=turn, rim=2)
            d.ring(cx, cy, 20.5, 3, thick=2)

        if f in life:
            outer, opened, level, keep, gap, glow, glow_keep = life[f]
            seam = outer - broad                                              # where the ring of runes begins
            inner = max(seam, opened)
            for y in range(h):
                for x in range(w):
                    dx, dy = x - cx, y - cy
                    r = math.hypot(dx, dy)
                    if r > outer or r < opened:
                        continue
                    if r < seam:                                              # the light inside the ring
                        if r > seam - 1.0:
                            if glow_keep >= 0.5:
                                d.put(x, y, 2)                                # the line the ring is drawn along
                            continue
                        if opened == 0:                                       # a whole disc: white, pale, lilac
                            lv = 6 if r < seam * 0.34 else 5 if r < seam * 0.66 else 4
                        else:                                                 # opening: paler toward its inner edge
                            lv = glow + (2 if r < opened + 1.3 else 1 if r < opened + (seam - opened) * 0.45 else 0)
                            ray = (((math.atan2(dy, dx) - turn) / (2 * math.pi) * 24) % 1.0 - 0.5) * 2
                            if abs(ray) > glow_keep:
                                continue                                      # between two rays
                        d.put(x, y, min(6, lv))
                        continue
                    sixth = ((math.atan2(dy, dx) - turn) / (2 * math.pi) * 6) % 1.0       # 0 at a notch, 0.5 at a rune
                    if gap and (sixth < gap / 2 or sixth > 1 - gap / 2):
                        continue                                              # the ring has broken here
                    lv = level + (1 if r < inner + 1.3 else 0)                # the ring: its inner edge lit,
                    if r > inner + (outer - inner) * 0.6:
                        lv = level - 1                                        # its outer part a level cooler,
                    if r > outer - 1.1:
                        lv = max(2, level - 2)                                # and a rim
                    if not gap and min(sixth, 1 - sixth) * (2 * math.pi * r / 6) < 0.9:
                        lv = 1                                                # a notch: a dark stroke across the ring
                    d.put(x, y, lv, salt=69, keep=keep)
            # the six runes ride the ring, half way between two notches: white while it is broad
            if outer - inner >= 3.4 and f <= 9:
                for k, rows in enumerate(RUNES):
                    a = turn + 2 * math.pi * (k + 0.5) / 6
                    x0, y0 = int(round(cx + (outer + inner) / 2 * math.cos(a))), int(round(cy + (outer + inner) / 2 * math.sin(a)))
                    small = outer - inner < 5.0                               # a thinner ring carries the rune's heart only
                    for j, row in enumerate(rows.split("/")):
                        for i, ch in enumerate(row):
                            if ch == "#" and (not small or (1 <= i <= 3 and 1 <= j <= 3)):
                                d.put(x0 + i - 2, y0 + j - 2, 6 if f <= 7 else 5)
            elif 9 <= f <= 13:                                                # then each is a spark where its rune was
                for k in range(6):
                    a = turn + 2 * math.pi * (k + 0.5) / 6
                    x0, y0 = cx + (outer - 2.4) * math.cos(a), cy + (outer - 2.4) * math.sin(a)
                    lv = [6, 6, 5, 4, 3][f - 9]
                    d.put(x0, y0, lv)
                    if f <= 11:
                        for q in range(4):
                            d.put(x0 + math.cos(math.pi / 2 * q), y0 + math.sin(math.pi / 2 * q), lv - 1)
                    if f <= 10:
                        for q in range(4):
                            d.put(x0 + 2 * math.cos(math.pi / 2 * q), y0 + 2 * math.sin(math.pi / 2 * q), lv - 2)

        # the star left in the middle when the light opens: it turns the other way and shrinks to a glint
        if 5 <= f <= 11:
            points = [7.5, 7.0, 6.2, 5.2, 4.2, 3.0, 1.8][f - 5]
            star(points, points * 0.62, [4, 4, 4, 4, 3, 3, 3][f - 5], points * 0.8, at=-turn * 1.5, rim=[2, 2, 2, 2, 2, None, None][f - 5])
        # a thin ring between that star and the runes, in four arcs, turning with the star and widening
        if 6 <= f <= 11:
            r = [10.5, 13.0, 15.2, 17.0, 18.4, 19.4][f - 6]
            d.ring(cx, cy, r, [4, 4, 3, 3, 3, 2][f - 6], salt=71, keep=[1, 1, 1, 0.85, 0.6, 0.35][f - 6], arcs=4,
                   gap=[0.25, 0.32, 0.4, 0.5, 0.6, 0.7][f - 6], turn=-turn * 1.5)
        # the motes: thrown outward as the light opens, each on its own line, slowing and thinning; a cross at first
        if f >= 5:
            t = (ticks[f] - ticks[5]) / 4.0
            for a, far, late in motes:
                k = t - late * 0.7
                if k < 0:
                    continue
                r = 15 + 13.5 * far * (1 - 0.74 ** (k + 1))
                if r > 28.5:
                    continue
                x, y = cx + r * math.cos(a + turn * 0.4), cy + r * math.sin(a + turn * 0.4)
                level = max(3, 6 - int(k * 0.6))
                keep_m = 1.0 if k < 6 else max(0.1, 0.8 - 0.16 * (k - 6))
                d.put(x, y, level, salt=75, keep=keep_m)
                if k < 3:
                    for q in range(4):
                        d.put(x + math.cos(math.pi / 2 * q), y + math.sin(math.pi / 2 * q), level - 1, salt=75)
        frames.append(d.image([ARCANE]))
    return frames


# name -> who draws it, the 30ths of a second each drawing comes at (and when the last one ends), and how it plays
OWN = {
    "Trial_Bite": dict(draw=bite_frames, take=[0, 1, 2, 4, 5, 7, 8, 10, 11, 13, 15, 17, 19, 21, 23, 25], total=27, centre="box", camera=-0.7, ppb=40,
                       what="A bite: two jaws of fangs snap shut, white hot, let go, and leave an oval of tooth marks that cools to red."),
    "Trial_FireBurst": dict(draw=fire_frames, take=[0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26], total=28, centre="box", camera=-0.7, ppb=40,
                            what="A burst of fire: a white ball bursts into a dozen licks of flame thrown out and up, which cool to red cinders; sparks, then embers."),
    "Trial_ArrowHit": dict(draw=arrow_frames, take=[0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26], total=28, centre="box", camera=-0.7, ppb=40,
                           what="An arrow's hit: a thin star where the point goes in, a ring that breaks, splinters of wood and bone, and a small red wound that runs and thins."),
    "Trial_ArcaneHit": dict(draw=arcane_frames, take=[0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26], total=28, centre="box", camera=-0.7, ppb=40,
                            what="An arcane hit: a star swells into a disc of light in a ring of six runes; the light opens into rays, the ring widens, turns and breaks into arcs; motes."),
}


# Dec 21, the art pass's landings: drawn by tools/fx_draw.py at the world's own density (32 px a block), each with the
# sixtieth of a second its drawings come at, which the prop that shows them reads from here (design/render/prop3.py)
for _name, (_draw, _times, _ends, _mid) in fx_draw.TIMES.items():
    OWN[_name] = dict(draw=_draw, take=[t / 2 for t in _times], total=_ends / 2 + 1, centre="box", camera=-0.7, ppb=32, mid=_mid, times=_times, ends=_ends,
                      what=" ".join(_draw.__doc__.split()))


def cut_own(name, spec):
    """A flipbook drawn here, laid out as the game reads one: its frames as they are, four to a row."""
    frames = spec["draw"]()
    w, h = frames[0].size
    sheet = Image.new("RGBA", (w * COLS, h * ((len(frames) + COLS - 1) // COLS)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, ((i % COLS) * w, (i // COLS) * h))
    os.makedirs(COMMON, exist_ok=True)
    sheet.save(os.path.join(COMMON, name + ".png"))
    keys = []
    for i in spec["take"]:
        k = round(100 * i / (spec["total"] - 1))
        keys.append(k if not keys or k > keys[-1] else keys[-1] + 1)
    keys[0] = 0
    out = {"frame": [w, h], "frames": len(frames), "keys": keys, "seconds": round((spec["total"] - 1) / 30, 3), "upPx": 0}
    if spec.get("mid"):                               # the effect's own middle, from the frame's: right and up, px
        out.update(upPx=spec["mid"][1] - h / 2, mid=[spec["mid"][0] - w / 2, h / 2 - spec["mid"][1]], times=spec["times"], ends=spec["ends"])
    return out


def cut(name, spec, frames, total, pivot):
    """The taken frames, cut to one box round the effect's middle, laid out as the game reads a flipbook."""
    taken = [frames[i] for i in spec["take"]]
    if spec.get("clip"):                              # only this part of pixelfx's own frame is kept: what flies further is dropped
        kept = []
        for f in taken:
            only = Image.new("RGBA", f.size, (0, 0, 0, 0))
            only.paste(f.crop(spec["clip"]), spec["clip"][:2])
            kept.append(only)
        taken = kept
    boxes = [f.getchannel("A").point(lambda a: 255 if a > 10 else 0).getbbox() for f in taken]
    boxes = [b for b in boxes if b]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    if spec["centre"] == "burst":
        b = taken[0].getchannel("A").point(lambda a: 255 if a > 128 else 0).getbbox()
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    elif spec["centre"] == "ground":
        cx, cy = (x0 + x1) / 2, pivot[1]
    else:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    # the frame's middle is where the particle is, so the box is made even about the effect's middle; a ground effect
    # keeps its ground line and is lifted by half its height when it is placed (up, below)
    half_w = max(cx - x0, x1 - cx)
    if spec.get("wide"):                              # the game's own sheets are 1024 px across at the most
        half_w = min(half_w, spec["wide"] / 2 - 2)
    if spec["centre"] == "ground":
        top, bottom = y0, max(y1, cy)
        up = ((top + bottom) / 2 - cy) * -1          # the frame's middle above the ground line, px
    else:
        half_h = max(cy - y0, y1 - cy)
        top, bottom = cy - half_h, cy + half_h
        up = 0
    left, right = int(cx - half_w) - 2, int(cx + half_w + 0.999) + 2
    top, bottom = int(top) - 2, int(bottom + 0.999) + 2
    w, h = right - left, bottom - top
    w += w % 2
    h += h % 2
    rows = (len(taken) + COLS - 1) // COLS
    sheet = Image.new("RGBA", (w * COLS, h * rows), (0, 0, 0, 0))
    for i, f in enumerate(taken):
        sheet.paste(f.crop((left, top, left + w, top + h)), ((i % COLS) * w, (i // COLS) * h))
    os.makedirs(COMMON, exist_ok=True)
    sheet.save(os.path.join(COMMON, name + ".png"))
    keys = []
    for i in spec["take"]:
        k = round(100 * i / (total - 1))
        keys.append(k if not keys or k > keys[-1] else keys[-1] + 1)
    keys[0] = 0
    return {"frame": [w, h], "frames": len(taken), "keys": keys, "seconds": round((total - 1) / 30, 3), "upPx": round(up, 1)}


def flipbook(name, spec, cutting):
    """One particle that plays the sheet once: solid colour (BlendLinear), unlit, crisp, never faded where it meets a body."""
    w, h = cutting["frame"]
    anim = {}
    for i, k in enumerate(cutting["keys"]):
        anim[str(k)] = {"FrameIndex": {"Min": i, "Max": i}}
    anim["0"].update({"Opacity": 1.0, "Color": "#ffffff", "Scale": {"X": {"Min": 1.0, "Max": 1.0}}})
    last = cutting["keys"][-1]
    if last < 96:
        anim["96"] = {"Opacity": 1.0}
    anim["100"] = {"Opacity": 0.0}
    # a Scale of 1 is 32 px of the texture to a block (seen Dec 4), so this lays the frame's pixels at its density
    size = 32 / spec.get("ppb", PPB)
    return {
        "Shape": "Sphere",
        "TotalParticles": {"Min": 1, "Max": 1},
        "MaxConcurrentParticles": 2,
        "ParticleLifeSpan": {"Min": cutting["seconds"], "Max": cutting["seconds"]},
        "SpawnRate": {"Min": 1.0, "Max": 1.0},
        "SpawnBurst": True,
        "InitialVelocity": {"Yaw": {"Min": 0.0, "Max": 0.0}, "Pitch": {"Min": 0.0, "Max": 0.0}, "Speed": {"Min": 0.0, "Max": 0.0}},
        "ParticleRotationInfluence": "Billboard",
        "RenderMode": "BlendLinear",
        "LightInfluence": 0.0,
        "LinearFiltering": False,
        "CameraOffset": spec["camera"],
        "Particle": {
            "Texture": f"{TEX}/{name}.png",
            "SoftParticles": "Disable",
            "UVOption": "None",
            "ScaleRatioConstraint": "OneToOne",
            "FrameSize": {"Width": w, "Height": h},
            "InitialAnimationFrame": {"Scale": {"X": {"Min": size, "Max": size}}, "Opacity": 1.0, "Color": "#ffffff",
                                      "FrameIndex": {"Min": 0, "Max": 0}},
            "Animation": anim,
        },
    }


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")


def main(argv):
    if argv[:1] == ["sheet"]:
        return look(argv[1])
    if argv[:1] == ["ink"]:
        return ink(argv[1], argv[2] if len(argv) > 2 else None)
    checkout = argv[argv.index("--pixelfx") + 1] if "--pixelfx" in argv else None
    manifest_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx_rpg.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    if checkout:
        scratch = os.environ.get("FX_RPG_TMP", "/tmp/fx_rpg")
        for name, spec in FLIPBOOKS.items():
            frames, fps, total, pivot = render(checkout, name, spec, scratch)
            assert fps == 30, f"{name}: {fps} frames a second"
            manifest[name] = cut(name, spec, frames, total, pivot)
            print(f"{name}: {manifest[name]}")
        write(manifest_path, manifest)
    for name, spec in OWN.items():
        manifest[name] = cut_own(name, spec)
    write(manifest_path, manifest)
    for sid, (what, spawners, life) in SYSTEMS.items():
        write(os.path.join(SERVER, sid + ".particlesystem"), system(spawners, life))
    for name, spec in {**FLIPBOOKS, **OWN}.items():
        if name not in manifest:
            print(f"{name}: no texture yet (run with --pixelfx <checkout>)")
            continue
        c = manifest[name]
        sid = "Rpg_" + name
        write(os.path.join(SERVER, sid + ".particlespawner"), flipbook(name, spec, c))
        up = c["upPx"] / spec.get("ppb", PPB)
        write(os.path.join(SERVER, sid + ".particlesystem"),
              {"Spawners": [{"SpawnerId": sid, "FixedRotation": True, **({"PositionOffset": {"Y": round(up, 3)}} if up else {})}],
               "LifeSpan": c["seconds"] + 0.2, "CullDistance": 96, "BoundingRadius": 4.0, "IsImportant": False})
    print("systems:", ", ".join(sorted(f[:-15] for f in os.listdir(SERVER) if f.endswith(".particlesystem"))))


def look(out):
    """Every flipbook's frames in a row on a dark and a lawn-green ground, four times their size."""
    manifest = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx_rpg.json")))
    rows = []
    for name, c in manifest.items():
        sheet = Image.open(os.path.join(COMMON, name + ".png"))
        w, h = c["frame"]
        for ground in ((24, 24, 34, 255), (86, 158, 52, 255)):
            per = 8
            row = Image.new("RGBA", (w * per, h * ((c["frames"] + per - 1) // per)), ground)
            for i in range(c["frames"]):
                f = sheet.crop(((i % COLS) * w, (i // COLS) * h, (i % COLS) * w + w, (i // COLS) * h + h))
                row.alpha_composite(f, ((i % per) * w, (i // per) * h))
            rows.append(row)
    width = max(r.width for r in rows)
    board = Image.new("RGBA", (width, sum(r.height for r in rows)), (10, 10, 14, 255))
    y = 0
    for r in rows:
        board.paste(r, (0, y))
        y += r.height
    board.save(out)
    print(out, board.size)


def ink(name, out=None):
    """One flipbook's drawings, four times their size, on a lawn, on white (a creature in its flash) and on a night
    ground, each with its time and how much of its frame it inks; the shares are printed too. Look at this before
    the game: a hit that is to be followed as one motion holds a tenth of its frame or more through half its
    drawings, and nothing in it appears at a new place. The fire burst holds that through nine of sixteen; the
    first arcane hit held it through four, then scattered, and Angel saw it "for like 3/4 frames" (Dec 9)."""
    from PIL import ImageDraw
    c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fx_rpg.json")))[name]
    sheet = Image.open(os.path.join(COMMON, name + ".png")).convert("RGBA")
    w, h = c["frame"]
    frames = [sheet.crop(((i % COLS) * w, (i // COLS) * h, (i % COLS) * w + w, (i // COLS) * h + h)) for i in range(c["frames"])]
    shares = [round(100.0 * sum(f.getchannel("A").histogram()[1:]) / (w * h)) for f in frames]
    print(name, "ink by drawing, in hundredths of the frame:", shares)
    print("  a tenth or more in", sum(1 for v in shares if v >= 10), "of", len(shares), "drawings")
    if out:
        big, per = 4, 8
        lines = (len(frames) + per - 1) // per
        grounds = ((62, 112, 42), (245, 245, 245), (12, 14, 22))
        board = Image.new("RGB", (per * (w * big + 6) + 6, len(grounds) * lines * (h * big + 22) + 6), (10, 10, 14))
        d = ImageDraw.Draw(board)
        for g, ground in enumerate(grounds):
            for i, f in enumerate(frames):
                x = 6 + (i % per) * (w * big + 6)
                y = 6 + (g * lines + i // per) * (h * big + 22)
                board.paste(Image.new("RGB", (w * big, h * big), ground), (x, y + 16))
                up = f.resize((w * big, h * big), Image.NEAREST)
                board.paste(up, (x, y + 16), up)
                d.text((x + 2, y + 2), "%d   %.2f s   ink %d" % (i, c["keys"][i] / 100.0 * c["seconds"], shares[i]), fill=(235, 235, 235))
        board.save(out)
        print(out, board.size)


if __name__ == "__main__":
    main(sys.argv[1:])
