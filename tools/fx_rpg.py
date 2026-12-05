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

What the game showed (Dec 4, 0.1.8; tech notes, "Our own particles"): the client plays a pack's flipbook; a Scale of 1
draws a texture at 32 px a block whatever the frame's size (a frame of 178 px came out some 5.6 blocks wide), so a
flipbook's Scale is 32 over the density it is meant for; OneToOne with X alone keeps the frame's shape; a negative
CameraOffset draws it in front of the unit it plays on; and the scale given with a spawn works (check 9's number).
"""
import json
import os
import subprocess
import sys

from PIL import Image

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


# name -> who draws it, the 30ths of a second each drawing comes at (and when the last one ends), and how it plays
OWN = {
    "Trial_Bite": dict(draw=bite_frames, take=[0, 1, 2, 4, 5, 7, 8, 10, 11, 13, 15, 17, 19, 21, 23, 25], total=27, centre="box", camera=-0.7, ppb=40,
                       what="A bite: two jaws of fangs snap shut, white hot, let go, and leave an oval of tooth marks that cools to red."),
}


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
    return {"frame": [w, h], "frames": len(frames), "keys": keys, "seconds": round((spec["total"] - 1) / 30, 3), "upPx": 0}


def cut(name, spec, frames, total, pivot):
    """The taken frames, cut to one box round the effect's middle, laid out as the game reads a flipbook."""
    taken = [frames[i] for i in spec["take"]]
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


if __name__ == "__main__":
    main(sys.argv[1:])
