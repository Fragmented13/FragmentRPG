"""Layers for the battle-in-motion board: the stage without its units, each unit as its own cut-out with its ground
shadow, the rings and marks that lie on the ground, and the lava wave as frames. Original stand-in art only.

python3 motion.py proj | stage | units | marks | wave | check | all
"""
import json
import os
import sys
import numpy as np
from PIL import Image
import vox
from vox import Scene, Cam, render, tree, pine, scatter, humanoid, hash3, W, H, SS
from scenes import backdrop, mage, knight, goblin, owl, wolf, bear, boar, AMBER

OUT = "/home/claude/render/out/motion/"
os.makedirs(OUT, exist_ok=True)
EYE, TGT, FOV = (-3.5, 3.0, 7.8), (1.0, 1.02, -0.4), 44
SKY = dict(sky_top=(0.36, 0.60, 0.90), sky_hor=(0.78, 0.89, 0.97), fog_color=(0.78, 0.88, 0.96), fog_density=0.010,
           shadow_strength=0.45)
EMBER = (0.93, 0.42, 0.24)
cam = Cam(EYE, TGT, fov=FOV)
RX, RZ = float(cam.r[0]), float(cam.r[2])
_n = float(np.hypot(cam.f[0], cam.f[2]))
DX, DZ = float(cam.f[0] / _n), float(cam.f[2] / _n)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VG = 1 - 0.16 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2


def place(R, D):
    """A spot on the ground: R blocks to the camera's right of the stage's middle, D blocks further from the camera."""
    return (round(TGT[0] + R * RX + D * DX, 3), round(TGT[2] + R * RZ + D * DZ, 3))


def lane(x, z):
    """The reverse of place()."""
    return ((x - TGT[0]) * RX + (z - TGT[2]) * RZ, (x - TGT[0]) * DX + (z - TGT[2]) * DZ)


def mage_cast(sc, x, z, facing):
    """The mage with both arms up and the staff lifted: the wind-up pose."""
    blue = (0.24, 0.44, 0.80)
    b = humanoid(sc, x, z, facing, shirt=blue, pants=(0.2, 0.2, 0.28), hair=(0.30, 0.20, 0.10), robe=True, arms="up")
    hat = (0.15, 0.25, 0.55)
    b(-0.40, 0.40, 1.90, 1.98, -0.40, 0.40, color=hat)
    b(-0.26, 0.26, 1.98, 2.22, -0.26, 0.26, color=hat)
    b(-0.27, 0.27, 1.98, 2.05, -0.27, 0.27, color=AMBER, amp=0.02)
    b(-0.17, 0.17, 2.22, 2.44, -0.17, 0.17, color=hat)
    b(-0.09, 0.09, 2.44, 2.62, -0.09, 0.09, color=hat)
    b(-0.17, 0.17, 0.78, 0.86, -0.31, 0.31, color=AMBER, amp=0.02)
    b(0.12, 0.20, 0.55, 2.75, 0.56, 0.64, mat="wood")
    b(0.02, 0.30, 2.75, 3.03, 0.46, 0.74, mat="emis", color=(1.0, 0.86, 0.42))
    return 3.03


# name: (R, D, builder, facing, side)
UNITS = {
    "you": (-3.3, 1.3, mage, "+x", 0),
    "kira": (-1.7, -0.7, knight, "+x", 0),
    "bear": (-5.25, 0.4, bear, "+x", 0),
    "owl": (-4.6, -2.2, owl, "+x", 0),
    "boar": (2.2, -0.7, boar, "-x", 1),
    "wolf": (4.4, -1.7, wolf, "-x", 1),
    "goblin": (3.9, 1.3, goblin, "-x", 1),
}
POSES = {"you_cast": ("you", mage_cast)}


def tagged(sc, start, tag):
    for i in range(start, len(sc.boxes)):
        b = sc.boxes[i]
        o = dict(b[7])
        o["tag"] = tag
        sc.boxes[i] = b[:7] + (o,)


def stage_scene():
    rng = np.random.default_rng(7)
    sc = Scene()
    backdrop(sc, rng)
    spots = [place(R, D) for (R, D, *_r) in UNITS.values()]
    avoid = [(x, z, 1.3) for x, z in spots]
    for px, pz, sx, sz in [(1.0, 0.0, 8.0, 3.0), (0.2, 0.6, 5.0, 5.0), (2.4, -0.6, 4.0, 4.6), (-1.6, 1.4, 3.0, 2.4), (3.8, 1.2, 3.0, 2.6)]:
        sc.cbox(px, 0.0, pz, sx, 0.014, sz, "path")
    for i in range(60):
        px, pz = rng.uniform(-3.6, 5.6), rng.uniform(-2.8, 3.2)
        sc.cbox(round(px * 2) / 2, 0.0, round(pz * 2) / 2, 0.5, 0.014, 0.5, "path")
    for (x, z, th, r, leaf) in [(-9.5, -3.5, 3.4, 1.7, "leaf"), (10.5, -4.5, 3.0, 1.5, "leaf2"), (-13, 1.5, 3.2, 1.6, "leaf2"),
                                 (13.5, 0.5, 3.6, 1.8, "leaf"), (-5.5, -8.5, 3.2, 1.6, "leaf2"), (1.5, -10, 3.5, 1.7, "leaf"),
                                 (7.5, -9, 3.0, 1.5, "leaf2"), (-11.5, -11, 3.4, 1.7, "leaf"), (15, -10, 3.3, 1.6, "leaf")]:
        tree(sc, x, z, th, r, leaf)
    for (x, z) in [(-16, -6), (18, -7), (4.5, -14), (-2, -15)]:
        pine(sc, x, z)
    for (x, z, sx, sy, sz) in [(0.9, -5.2, 1.6, 0.9, 1.2), (1.9, -5.6, 0.9, 0.55, 0.8), (8.2, -2.4, 1.2, 0.8, 1.0), (-7.4, 0.6, 1.0, 0.6, 0.9), (-7.9, 1.2, 0.6, 0.35, 0.6)]:
        sc.cbox(x, 0, z, sx, sy, sz, "rock")
    sc.cbox(-6.5, 0, -4.5, 2.2, 0.5, 0.5, "wood")
    # the middle of the stage is kept clear of flowers: units run and effects lie there
    scatter(sc, rng, 240, (-14, 15), (-12, 6), avoid + [(1.0, 0.2, 3.4), (-1.2, 0.0, 2.6), (3.4, -0.4, 2.8)])
    return sc


def lava_lights():
    out = []
    for R in (0.8, 1.9, 3.0, 4.1, 5.0):
        for D in (-1.4, 0.4):
            x, z = place(R, D)
            out.append(((x, 0.7, z), (1.0, 0.50, 0.14), 1.6, 0.5))
    return out


def cut(layers, tag):
    img, tb = layers["img"], layers["tag"]
    m = (tb == tag).astype(np.float32)
    cov = m.reshape(H, SS, W, SS).sum(axis=(1, 3))
    col = (img * m[..., None]).reshape(H, SS, W, SS, 3).sum(axis=(1, 3)) / np.maximum(cov, 1e-6)[..., None]
    col = np.clip(col * VG[..., None], 0, 1)
    return np.dstack([col, cov / (SS * SS)])


def box_of(alpha, pad=2):
    ys, xs = np.where(alpha > 0.004)
    if len(xs) == 0:
        return None
    return [int(max(xs.min() - pad, 0)), int(max(ys.min() - pad, 0)), int(min(xs.max() + pad + 1, W)), int(min(ys.max() + pad + 1, H))]


def save_rgba(rgba, name, box=None):
    box = box or box_of(rgba[..., 3])
    x0, y0, x1, y1 = box
    Image.fromarray((rgba[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT + name + ".png")
    return [x0, y0, x1 - x0, y1 - y0]


def scr(R, D, y=0.0):
    x, z = place(R, D)
    return cam.screen((x, y, z))


def cmd_proj():
    for k, (R, D, fn, facing, side) in UNITS.items():
        print("%-7s feet %s  one block right %s" % (k, scr(R, D), scr(R + 1, D)))
    for R in (-6, -1.2, 0, 1.4, 6):
        print("R %5.1f: D -2.4 %s  D 0 %s  D 1.5 %s" % (R, scr(R, -2.4), scr(R, 0), scr(R, 1.5)))


def cmd_stage(meta):
    sc = stage_scene()
    render(sc, cam, OUT + "stage.png", **SKY)
    render(sc, cam, OUT + "stage_lit.png", plights=lava_lights(), **SKY)
    for n in ("stage", "stage_lit"):
        Image.open(OUT + n + ".png").convert("RGB").save(OUT + n + ".jpg", quality=92, subsampling=0)


def ground_only():
    g = Scene()
    g.box(-80, -3, -80, 80, 0, 40, "path", tag=2)
    L = {}
    render(g, cam, None, layers=L, **SKY)
    return L


def unit_layers(name, fn, R, D, facing, G, plights=()):
    x, z = place(R, D)
    sc = Scene()
    top = fn(sc, x, z, facing)
    tagged(sc, 0, 1)
    L = {}
    render(sc, cam, None, layers=L, plights=plights, **SKY)
    rgba = cut(L, 1)
    sc2 = Scene()
    sc2.box(-80, -3, -80, 80, 0, 40, "path", tag=2)
    fn(sc2, x, z, facing)
    tagged(sc2, 1, 1)
    L2 = {}
    render(sc2, cam, None, layers=L2, **SKY)
    both = (L2["tag"] == 2) & (G["tag"] == 2)
    ratio = np.where(both, L2["img"].mean(axis=2) / np.maximum(G["img"].mean(axis=2), 1e-4), 1.0)
    a = np.clip(1 - ratio, 0, 1).reshape(H, SS, W, SS).mean(axis=(1, 3))
    sh = np.dstack([np.zeros((H, W, 3), np.float32), a])
    return rgba, sh, top


def cmd_units(meta):
    G = ground_only()
    for k, (R, D, fn, facing, side) in UNITS.items():
        rgba, sh, top = unit_layers(k, fn, R, D, facing, G)
        x, z = place(R, D)
        meta["units"][k] = dict(R=R, D=D, side=side, box=save_rgba(rgba, "u_" + k), shadow=save_rgba(sh, "s_" + k),
                                feet=cam.screen((x, 0, z)), top=cam.screen((x, top, z)), mid=cam.screen((x, top * 0.5, z)))
        if side == 1:
            lit, _s, _t = unit_layers(k, fn, R, D, facing, G, plights=lava_lights())
            b = meta["units"][k]["box"]
            save_rgba(lit, "u_" + k + "_lit", [b[0], b[1], b[0] + b[2], b[1] + b[3]])
        print(k, meta["units"][k])
    for k, (base, fn) in POSES.items():
        R, D, _f, facing, side = UNITS[base]
        rgba, sh, top = unit_layers(k, fn, R, D, facing, G)
        x, z = place(R, D)
        meta["units"][k] = dict(box=save_rgba(rgba, "u_" + k), top=cam.screen((x, top, z)))
        print(k, meta["units"][k])


def ring(sc, x, z, r, color, t=0.08):
    for (x0, z0, x1, z1) in [(x - r, z - r, x + r, z - r + t), (x - r, z + r - t, x + r, z + r), (x - r, z - r, x - r + t, z + r), (x + r - t, z - r, x + r, z + r)]:
        sc.box(x0, 0.02, z0, x1, 0.05, z1, "emis", color=color)


def brackets(sc, x, z, r, color, t=0.09, ln=0.36):
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = x + sx * r, z + sz * r
            sc.box(cx, 0.02, cz, cx - sx * ln, 0.05, cz - sz * t, "emis", color=color)
            sc.box(cx, 0.02, cz, cx - sx * t, 0.05, cz - sz * ln, "emis", color=color)


def cmd_marks(meta):
    radius = dict(you=0.75, kira=0.78, bear=1.15, owl=0.6, boar=1.05, wolf=0.9, goblin=0.7)
    for k, (R, D, fn, facing, side) in UNITS.items():
        x, z = place(R, D)
        for kind, draw, color in (("ring", ring, EMBER if side else AMBER), ("mark", brackets, AMBER if side else EMBER)):
            sc = Scene()
            draw(sc, x, z, radius[k], color)
            tagged(sc, 0, 4)
            L = {}
            render(sc, cam, None, layers=L, **SKY)
            meta["marks"][kind + "_" + k] = save_rgba(cut(L, 4), kind + "_" + k)
    print(meta["marks"])


# ---- the lava wave: a front that rises out of the ground in the gap and rolls over the enemy side
CELL = 0.25
N_WAVE = 20
R0, R1 = 0.35, 6.3
DT = 0.05


def front(k):
    """Where the wave's front is on frame k, in blocks along R."""
    t = min(1.0, k / 13.0)
    return R0 + (R1 - R0) * (t * t * (3 - 2 * t) * 0.35 + t * 0.65)


def wave_boxes(sc, k):
    F = front(k)
    grow = min(1.0, (k + 1) / 3.0)                       # it rises over the first frames
    fade = max(0.0, 1.0 - max(0, k - 12) / 5.0)          # and sinks over the last ones
    xs = np.arange(-2.0, 9.0, CELL)
    zs = np.arange(-6.0, 4.0, CELL)
    for xi, x in enumerate(xs):
        for zi, z in enumerate(zs):
            R, D = lane(x + CELL / 2, z + CELL / 2)
            n1 = float(hash3(xi, zi, 0, 3))
            n2 = float(hash3(xi, zi, 1, 9))
            if R < R0 - 0.2 or R > R1 - 0.6 or D < -2.55 + 0.5 * n2 or D > 1.55 - 0.5 * n1:
                continue
            s = F - R
            if s < 0:
                continue
            hgt = 0.0
            if s < 1.3:
                hgt = (1.20 * np.exp(-((s - 0.38) / 0.36) ** 2) + 0.16) * (0.62 + 0.76 * n1) * grow * fade
            elif s < 2.3:
                hgt = 0.14 * (1.0 if n2 > 0.3 else 0.0) * fade
            hgt = round(hgt / 0.125) * 0.125
            if s >= 0.9:                                   # what the wave leaves behind: scorched ground, a few embers
                sc.box(x, 0.016, z, x + CELL, 0.034, z + CELL, "flat", color=(0.20, 0.14, 0.11) if n1 > 0.25 else (0.28, 0.18, 0.13), amp=0.12)
                if n2 > 0.86 and hgt == 0:
                    e = 0.09
                    sc.box(x + 0.08, 0.034, z + 0.08, x + 0.08 + e, 0.034 + e, z + 0.08 + e, "emis", color=(1.0, 0.55, 0.16))
            if hgt <= 0:
                continue
            v = 0.90 + 0.20 * n2
            crust = s > 0.7 and n2 < 0.3
            parts = [(0.0, 0.5, (0.72, 0.16, 0.05)), (0.5, 0.84, (0.98, 0.42, 0.08)), (0.84, 1.0, (1.0, 0.80, 0.30))]
            if crust:
                parts = [(0.0, 1.0, (0.33, 0.10, 0.05))]
            for (a, b, col) in parts:
                y0, y1 = 0.034 + a * hgt, 0.034 + b * hgt
                if y1 - y0 < 0.02:
                    continue
                sc.box(x, y0, z, x + CELL, y1, z + CELL, "emis", color=tuple(min(1.0, c * v) for c in col))
    # sparks thrown up off the crest
    for m in range(70):
        born = int(hash3(m, 7, 0, 21) * 14)
        age = (k - born) * DT
        if age < 0 or age > 0.5:
            continue
        Rb = front(born) - 0.2
        Db = -2.3 + 3.6 * float(hash3(m, 3, 0, 22))
        up = 3.2 + 2.6 * float(hash3(m, 5, 0, 23))
        fw = 1.5 + 2.5 * float(hash3(m, 9, 0, 24))
        R, D = Rb + fw * age, Db + (float(hash3(m, 11, 0, 25)) - 0.5) * age
        y = 0.9 + up * age - 6.5 * age * age
        if y < 0.05 or R > R1:
            continue
        x, z = place(R, D)
        e = 0.11 if age < 0.25 else 0.08
        sc.box(x, y, z, x + e, y + e, z + e, "emis", color=(1.0, 0.90, 0.50) if age < 0.2 else (1.0, 0.55, 0.15))


def cmd_wave(meta):
    mats = Scene()
    for k, (R, D, fn, facing, side) in UNITS.items():
        x, z = place(R, D)
        fn(mats, x, z, facing)
    tagged(mats, 0, 1)
    frames = []
    for k in range(N_WAVE):
        sc = Scene()
        sc.boxes = list(mats.boxes)
        st = len(sc.boxes)
        wave_boxes(sc, k)
        tagged(sc, st, 3)
        L = {}
        render(sc, cam, None, layers=L, **SKY)
        frames.append(cut(L, 3))
        print("wave", k, len(sc.boxes) - st, "boxes", box_of(frames[-1][..., 3]))
    boxes = [b for b in (box_of(f[..., 3]) for f in frames) if b]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    fw, fh = x1 - x0, y1 - y0
    cols = 5
    rows = (N_WAVE + cols - 1) // cols
    sheet = np.zeros((rows * fh, cols * fw, 4), np.float32)
    for i, f in enumerate(frames):
        r, c = divmod(i, cols)
        sheet[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw] = f[y0:y1, x0:x1]
        Image.fromarray((f * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT + "wave_%02d.png" % i)
    Image.fromarray((sheet * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT + "wave_sheet.png")
    meta["wave"] = dict(box=[x0, y0, fw, fh], cols=cols, rows=rows, n=N_WAVE, front=[scr(front(k), -0.4)[0] for k in range(N_WAVE)])
    print(meta["wave"])


def cmd_check(meta, frame=None, name="check"):
    base = Image.open(OUT + ("stage_lit.jpg" if frame is not None else "stage.jpg")).convert("RGBA")
    order = sorted(UNITS, key=lambda k: -UNITS[k][1])
    for k in order:
        b = meta["units"][k]["shadow"]
        base.alpha_composite(Image.open(OUT + "s_" + k + ".png"), (b[0], b[1]))
    for k in ("ring_you", "mark_boar", "mark_wolf", "mark_goblin"):
        b = meta["marks"][k]
        base.alpha_composite(Image.open(OUT + k + ".png"), (b[0], b[1]))
    for k in order:
        b = meta["units"][k]["box"]
        nm = "u_" + k + ("_lit" if frame is not None and UNITS[k][4] == 1 else "")
        base.alpha_composite(Image.open(OUT + nm + ".png"), (b[0], b[1]))
    if frame is not None:
        base.alpha_composite(Image.open(OUT + "wave_%02d.png" % frame))
    base.convert("RGB").save(OUT + name + ".png")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    mp = OUT + "meta.json"
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    for key in ("units", "marks"):
        meta.setdefault(key, {})
    if what == "proj":
        cmd_proj()
    if what in ("stage", "all"):
        cmd_stage(meta)
    if what in ("units", "all"):
        cmd_units(meta)
    if what in ("marks", "all"):
        cmd_marks(meta)
    if what in ("wave", "all"):
        cmd_wave(meta)
    json.dump(meta, open(mp, "w"), indent=1)
    if what in ("check", "all"):
        cmd_check(meta)
        for f in (4, 8, 12, 19):
            cmd_check(meta, f, "check_w%02d" % f)
