#!/usr/bin/env python3
"""The light that says "this is next" (world/Beacon.java): one tall, warm, golden light over what waits, seen over the trees by day and
by night, and nothing else in a land may have one (the lead, Dec 22: one language of light). Three systems of our own, drawn here,
for one player at a time:

    Rpg_Way_Light   the pillar: a gold shaft of 64 blocks with a white-hot line in it, motes rising in its foot. It lives 2.4 s, coming up
                    for half of them and going down for the other half; sent again every 1.2 s the two of them make one steady light, and
                    when the step is done nothing has to be taken away: it is gone in two seconds.
    Rpg_Way_Flare   the same light flaring once: when a step opens, and when the band calls.
    Rpg_Way_Wisp    a small light at foot height by the road; they wake one after another toward what waits.

Every key is one the fishing plugin's lights have shown in Angel's game (its Fragment_Ring_Shimmer, seen across a lake, and its catch
pillars). What draws it from afar is the system's own: "CullDistance: how far away the system still renders", and "IsImportant: the
system still renders when it is outside the player's field of vision, beyond the CullDistance or occluded" (the server's words for
its keys, asset/type/particle/config/ParticleSystem.java, 0.8.3). A Scale of 1 draws a texture at 32 px a block (tech notes).

    python3 tools/way_fx.py [--look <out.png>]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(REPO, "assets", "Server", "Particles", "FragmentRPG", "Way")
COMMON = os.path.join(REPO, "assets", "Common", "Particles", "FragmentRPG")
TEX = "Particles/FragmentRPG"
GOLD, WARM, HOT = "#ffb63a", "#ffd06a", "#fff0bf"
LIFE, TALL, DEEP = 2.4, 64.0, 2.0                           # seconds; blocks from its foot to its top, and how far its foot goes into the ground
CULL = 260


def r(a, b=None):
    return {"Min": float(a), "Max": float(a if b is None else b)}


def frame(scale=None, opacity=None, color=None, rot=None):
    out = {}
    if scale is not None:
        out["Scale"] = {k: (r(*v) if isinstance(v, tuple) else r(v)) for k, v in zip("XY", scale if isinstance(scale, list) else [scale])}
    if rot is not None:
        out["Rotation"] = {k: r(v) for k, v in rot.items()}
    if color:
        out["Color"] = color
    if opacity is not None:
        out["Opacity"] = float(opacity)
    return out


def spawner(tex, first, keys, life, n=1, rate=None, lasts=0.1, speed=(0, 0), pitch=(0, 0), emit=None, turns="Billboard", mode="BlendAdd", free=False, soft=True, lift=None):
    """One spawner: a burst of n at once, or rate a second for so long."""
    burst = rate is None
    d = {"Shape": "Sphere"}
    if emit:
        d["EmitOffset"] = {k: r(*v) for k, v in emit.items()}
    if burst:
        d["TotalParticles"] = {"Min": n, "Max": n}
    d["LifeSpan"] = float(lasts)
    d["MaxConcurrentParticles"] = n + 1 if burst else int(life[1] * rate) + 4
    d["ParticleLifeSpan"] = r(*life)
    d["SpawnRate"] = r(n if burst else rate)
    if burst:
        d["SpawnBurst"] = True
        d["WaveDelay"] = r(1)
    d["InitialVelocity"] = {"Yaw": r(0, 360), "Pitch": r(*pitch), "Speed": r(*speed)}
    d["ParticleRotationInfluence"] = turns
    if lift:
        d["Attractors"] = [{"LinearAcceleration": {"X": 0.0, "Y": float(lift), "Z": 0.0}}]
    d["RenderMode"] = mode
    d["LightInfluence"] = 0.0
    d["LinearFiltering"] = True
    d["Particle"] = {"Texture": "%s/%s.png" % (TEX, tex), "SoftParticles": "Enable" if soft else "Disable", "UVOption": "RandomFlipU",
                     "ScaleRatioConstraint": "None" if free else "OneToOne", "InitialAnimationFrame": first, "Animation": {str(k): v for k, v in keys.items()}}
    return d


def system(parts, life, radius):
    return {"Spawners": [dict({"SpawnerId": s, "PositionOffset": {"X": 0.0, "Y": float(y), "Z": 0.0}, "FixedRotation": True}, **({"StartDelay": float(w)} if w else {})) for s, y, w in parts],
            "LifeSpan": float(life), "CullDistance": CULL, "BoundingRadius": float(radius), "IsImportant": True}


def pillar(tex_h):
    return TALL / (tex_h / 32.0)


MID = TALL / 2 - DEEP
UP_DOWN = {0: frame(opacity=0.0), 50: frame(opacity=1.0), 100: frame(opacity=0.0)}


def catalogue():
    k = pillar(256)
    sp = {
        # the pillar's body holds its colour before a bright sky; the line in it burns by night
        "Rpg_Way_Shaft": spawner("Way_Shaft", frame([1.7, k], 1.0, GOLD), {0: frame(opacity=0.0), 50: frame(opacity=0.72), 100: frame(opacity=0.0)}, (LIFE, LIFE), turns="BillboardY", mode="BlendLinear", free=True),
        "Rpg_Way_Core": spawner("Way_Core", frame([0.9, k], 1.0, HOT), {0: frame(opacity=0.0), 50: frame(opacity=0.85), 100: frame(opacity=0.0)}, (LIFE, LIFE), turns="BillboardY", free=True),
        "Rpg_Way_Foot": spawner("Way_Glow", frame([3.0], 1.0, WARM, rot={"X": 90}), {0: frame(opacity=0.0), 50: frame(opacity=0.5), 100: frame(opacity=0.0)}, (LIFE, LIFE), turns="None", soft=False),
        "Rpg_Way_Motes": spawner("Way_Mote", frame([(0.22, 0.42)], 1.0, WARM), {0: frame([0.3], 0.0), 18: frame([1.0], 1.0), 70: frame([0.9], 0.9), 100: frame([0.2], 0.0)}, (1.8, 3.0),
                                 rate=11, lasts=1.2, speed=(2.2, 6.5), pitch=(86, 90), emit={"X": (0, 1.2), "Y": (0, 6), "Z": (0, 1.2)}, lift=0.8),
        "Rpg_Way_FlareShaft": spawner("Way_Shaft", frame([4.2, k], 1.0, WARM), {0: frame([0.15, 1.0], 0.0), 14: frame([1.0, 1.0], 1.0), 45: frame([0.62, 1.0], 0.7), 100: frame([0.2, 1.0], 0.0)}, (1.9, 1.9), turns="BillboardY", mode="BlendLinear", free=True),
        "Rpg_Way_FlareCore": spawner("Way_Core", frame([2.6, k], 1.0, HOT), {0: frame([0.1, 1.0], 0.0), 12: frame([1.0, 1.0], 1.0), 50: frame([0.5, 1.0], 0.75), 100: frame([0.1, 1.0], 0.0)}, (1.7, 1.7), turns="BillboardY", free=True),
        "Rpg_Way_FlareRing": spawner("Way_Ring", frame([4.6], 1.0, WARM, rot={"X": 90}), {0: frame([0.08], 0.9), 60: frame([0.85], 0.6), 100: frame([1.0], 0.0)}, (1.3, 1.3), turns="None", soft=False),
        "Rpg_Way_FlareSparks": spawner("Way_Mote", frame([(0.3, 0.6)], 1.0, WARM), {0: frame([0.4], 0.0), 10: frame([1.0], 1.0), 60: frame([0.8], 0.9), 100: frame([0.1], 0.0)}, (1.4, 2.6),
                                       n=46, speed=(4, 17), pitch=(70, 90), emit={"X": (0, 1.6), "Z": (0, 1.6)}, lift=-1.5),
        "Rpg_Way_WispGlow": spawner("Way_Glow", frame([(0.55, 0.7)], 1.0, GOLD), {0: frame([0.3], 0.0), 14: frame([1.0], 0.9), 45: frame([0.8], 0.65), 100: frame([0.45], 0.0)}, (1.9, 2.1)),
        "Rpg_Way_WispHeart": spawner("Way_Mote", frame([(0.42, 0.5)], 1.0, HOT), {0: frame([0.2], 0.0), 12: frame([1.0], 1.0), 60: frame([0.8], 0.9), 100: frame([0.2], 0.0)}, (1.9, 2.1)),
        "Rpg_Way_WispSparks": spawner("Way_Mote", frame([(0.12, 0.2)], 1.0, WARM), {0: frame([0.3], 0.0), 20: frame([1.0], 1.0), 100: frame([0.2], 0.0)}, (1.0, 1.7),
                                      n=3, speed=(0.5, 1.1), pitch=(65, 90), emit={"X": (0, 0.25), "Z": (0, 0.25)}),
    }
    sy = {
        "Rpg_Way_Light": system([("Rpg_Way_Shaft", MID, 0), ("Rpg_Way_Core", MID, 0), ("Rpg_Way_Foot", 0.12, 0), ("Rpg_Way_Motes", 0.5, 0)], 4.4, 40),
        "Rpg_Way_Flare": system([("Rpg_Way_FlareShaft", MID, 0), ("Rpg_Way_FlareCore", MID, 0), ("Rpg_Way_FlareRing", 0.14, 0), ("Rpg_Way_FlareSparks", 0.4, 0.08)], 3.0, 40),
        "Rpg_Way_Wisp": system([("Rpg_Way_WispGlow", 0.55, 0), ("Rpg_Way_WispHeart", 0.55, 0), ("Rpg_Way_WispSparks", 0.6, 0.1)], 2.2, 3),
    }
    return sp, sy


# ----------------------------------------------------------------------------------------------------- the pictures: white, tinted by the systems
def white(a, name):
    a = np.clip(a, 0, 1)
    im = Image.fromarray(np.dstack([np.full(a.shape, 255, np.uint8)] * 3 + [(a * 255 + 0.5).astype(np.uint8)]), "RGBA")
    im.save(os.path.join(COMMON, name + ".png"))
    return im


def strands(w, h, seed, n, thin):
    """Upright threads of light of uneven length: what tells a shaft of light from a painted post."""
    g = np.random.default_rng(seed)
    x = np.arange(w)[None, :]
    y = np.linspace(0, 1, h)[:, None]
    a = np.zeros((h, w))
    for _ in range(n):
        cx, half, a0, a1 = g.normal(w / 2, w * 0.16), g.uniform(*thin), g.uniform(-0.3, 0.5), g.uniform(0.55, 1.3)
        run = np.clip((y - a0) / 0.12, 0, 1) * np.clip((a1 - y) / 0.18, 0, 1)
        a += np.exp(-((x - cx) / half) ** 2) * run * g.uniform(0.35, 1)
    return a


def paint():
    os.makedirs(COMMON, exist_ok=True)
    h, w = 256, 64
    y = np.linspace(0, 1, h)[:, None]                       # 0 at the top
    x = np.linspace(-1, 1, w)[None, :]
    ends = np.clip(y / 0.34, 0, 1) ** 1.3 * np.clip((1 - y) / 0.02, 0, 1)
    body = np.exp(-(x / 0.46) ** 2) * 0.62 + strands(w, h, 5, 16, (1.0, 2.6)) * 0.3
    white(body * np.clip((1 - np.abs(x)) / 0.18, 0, 1) * ends, "Way_Shaft")
    w2 = 32
    x = np.linspace(-1, 1, w2)[None, :]
    core = np.exp(-(x / 0.2) ** 2) * 0.9 + np.exp(-(x / 0.55) ** 2) * 0.22 + strands(w2, h, 8, 7, (0.6, 1.2)) * 0.35
    white(core * np.clip((1 - np.abs(x)) / 0.25, 0, 1) * ends, "Way_Core")
    g = np.mgrid[0:64, 0:64] / 31.5 - 1
    d = np.hypot(g[0], g[1])
    white(np.clip(1 - d, 0, 1) ** 1.9, "Way_Glow")
    # a mote is a small square of light standing on its corner, hard at its heart, as the game's own sparks are
    m = np.mgrid[0:32, 0:32] - 15.5
    q = np.abs(m[0]) + np.abs(m[1])
    white((q <= 6) * 1.0 + np.clip(1 - np.hypot(m[0], m[1]) / 15, 0, 1) ** 2 * 0.45, "Way_Mote")
    n = np.mgrid[0:128, 0:128] / 63.5 - 1
    d, t = np.hypot(n[0], n[1]), np.arctan2(n[0], n[1])
    edge = 0.86 + 0.02 * np.sin(6 * t) + 0.012 * np.sin(13 * t + 1)
    white(np.clip(1 - np.abs(d - edge) / 0.09, 0, 1) ** 1.3 + (d < edge) * np.clip(d - 0.35, 0, 1) * 0.35, "Way_Ring")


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
    """The pillar as the systems lay it, 40 blocks off by day and by night: a mock of our own arithmetic, not of the client."""
    W, H, px = 420, 760, 11.0                               # px a block at that distance
    sheet = Image.new("RGB", (W * 4, H))
    skies = [((104, 164, 218), (190, 220, 232)), ((14, 18, 44), (58, 52, 92)), ((236, 176, 140), (250, 220, 180)), ((60, 84, 96), (120, 140, 148))]
    for i, (top, low) in enumerate(skies):
        t = np.linspace(0, 1, H)[:, None, None]
        im = np.array(top)[None, None, :] * (1 - t) + np.array(low)[None, None, :] * t
        im = np.repeat(im, W, axis=1) / 255.0
        for tex, col, wide, op, add in (("Way_Shaft", GOLD, 1.7 * 2, 0.72, False), ("Way_Core", HOT, 0.9, 0.85, True)):
            a = Image.open(os.path.join(COMMON, tex + ".png")).split()[3].resize((max(2, int(wide * px)), int(TALL * px)), Image.BILINEAR)
            a = np.asarray(a) / 255.0 * op
            y0 = H - 40 - int((TALL - DEEP) * px)
            c = np.array([int(col[j:j + 2], 16) for j in (1, 3, 5)]) / 255.0
            x0 = W // 2 - a.shape[1] // 2
            a = a[max(0, -y0):, :]
            y0 = max(0, y0)
            a = a[:H - y0]
            part = im[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
            im[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = part + a[..., None] * c if add else part * (1 - a[..., None]) + a[..., None] * c
        g = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
        from PIL import ImageDraw
        d = ImageDraw.Draw(g)
        dark = i == 1
        for k in range(9):                                  # trees of ten to sixteen blocks before it
            h, x = (10 + (k * 7) % 7) * px, k * 52 + 8
            col = (14, 26, 26) if dark else (52, 104, 46)
            for q in range(4):
                half = int(h * 0.3 * (1 - abs(q - 1.6) * 0.2))
                d.rectangle((x - half, H - 40 - h + q * h / 5, x + half, H - 40 - h + (q + 1) * h / 5), fill=col)
        d.rectangle((0, H - 40, W, H), fill=(22, 34, 30) if dark else (92, 138, 66))
        sheet.paste(g, (W * i, 0))
    sheet.save(out)


if __name__ == "__main__":
    paint()
    n = write()
    if "--look" in sys.argv:
        look(sys.argv[sys.argv.index("--look") + 1])
    print("wrote %d spawners, %d systems" % n)
