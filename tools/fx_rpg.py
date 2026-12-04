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

What is known and what is not (tech notes, "Our own particles"): the keys are the game's own (read from its files,
0.7.7) and the fishing plugin's generator writes the same ones; what a Scale of 1 is in blocks for a frame that is not
32 px is NOT known, so Rpg_Trial_Scale1 plays a frame at Scale 1 to be measured against a floor of one-block tiles.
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
}


def system(spawners, life):
    out = []
    for sid, up, delay in spawners:
        g = {"SpawnerId": sid}
        if up:
            g["PositionOffset"] = {"Y": float(up)}
        if delay:
            g["StartDelay"] = float(delay)
        out.append(g)
    return {"Spawners": out, "LifeSpan": float(life), "CullDistance": 96, "BoundingRadius": 4.0, "IsImportant": False}


# ------------------------------------------------------------------------------------------- 2. flipbooks

PPB = 64            # the game draws a character at 64 px a block; a flipbook's pixels are laid at the same density
COLS = 4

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
                       take=[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 15, 17, 19, 21, 23], centre="box", camera=-0.7,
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


def flipbook(name, spec, cutting, scale=None):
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
    size = scale if scale is not None else w / PPB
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
    for sid, (what, spawners, life) in SYSTEMS.items():
        write(os.path.join(SERVER, sid + ".particlesystem"), system(spawners, life))
    for name, spec in FLIPBOOKS.items():
        if name not in manifest:
            print(f"{name}: no texture yet (run with --pixelfx <checkout>)")
            continue
        c = manifest[name]
        sid = "Rpg_" + name
        write(os.path.join(SERVER, sid + ".particlespawner"), flipbook(name, spec, c))
        up = c["upPx"] / PPB
        write(os.path.join(SERVER, sid + ".particlesystem"),
              {"Spawners": [{"SpawnerId": sid, "FixedRotation": True, **({"PositionOffset": {"Y": round(up, 3)}} if up else {})}],
               "LifeSpan": c["seconds"] + 0.2, "CullDistance": 96, "BoundingRadius": 4.0, "IsImportant": False})
    # the measure: the frost burst's frames at Scale 1, to be read against a floor of one-block tiles
    if "Trial_FrostBurst" in manifest:
        c = manifest["Trial_FrostBurst"]
        write(os.path.join(SERVER, "Rpg_Trial_Scale1.particlespawner"), flipbook("Trial_FrostBurst", FLIPBOOKS["Trial_FrostBurst"], c, scale=1.0))
        write(os.path.join(SERVER, "Rpg_Trial_Scale1.particlesystem"),
              {"Spawners": [{"SpawnerId": "Rpg_Trial_Scale1", "FixedRotation": True}], "LifeSpan": c["seconds"] + 0.2,
               "CullDistance": 96, "BoundingRadius": 4.0, "IsImportant": False})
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
