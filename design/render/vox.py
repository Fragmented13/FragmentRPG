"""Tiny voxel-style ray caster: axis-aligned boxes with procedural pixel textures.

Original stand-in art only: generic blocky terrain, props and figures.
"""
import numpy as np
from PIL import Image

W, H, SS = 1280, 720, 2
w, h = W * SS, H * SS
TEX = 16  # texels per world unit


def hash3(ix, iy, iz, seed=0):
    ix = np.asarray(ix, np.int64)
    iy = np.asarray(iy, np.int64)
    iz = np.asarray(iz, np.int64)
    n = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ np.int64(seed * 2654435761 & 0x7FFFFFFF)
    n = (n ^ (n >> 13)) * np.int64(1274126177)
    n = n ^ (n >> 16)
    return ((n & 0xFFFF) / 65536.0).astype(np.float32)


MATS = {
    "grass": dict(color=(0.37, 0.62, 0.26), dirt=(0.47, 0.33, 0.20), amp=0.10, kind="grass", grid=True, recv=True),
    "cliff": dict(color=(0.37, 0.62, 0.26), dirt=(0.52, 0.52, 0.55), amp=0.10, kind="grass", grid=True),
    "dirt": dict(color=(0.50, 0.36, 0.22), amp=0.10, grid=True, recv=True),
    "path": dict(color=(0.63, 0.52, 0.36), amp=0.09, grid=True, recv=True),
    "stone": dict(color=(0.56, 0.57, 0.60), amp=0.09, grid=True, recv=True),
    "rock": dict(color=(0.50, 0.51, 0.54), amp=0.13),
    "brick": dict(color=(0.58, 0.58, 0.60), amp=0.07, kind="brick"),
    "bark": dict(color=(0.36, 0.24, 0.14), amp=0.14, kind="bark"),
    "leaf": dict(color=(0.20, 0.47, 0.20), amp=0.18, kind="leaf"),
    "leaf2": dict(color=(0.27, 0.56, 0.23), amp=0.18, kind="leaf"),
    "leaf3": dict(color=(0.16, 0.40, 0.24), amp=0.16, kind="leaf"),
    "plank": dict(color=(0.62, 0.44, 0.26), amp=0.07, kind="plank"),
    "wood": dict(color=(0.42, 0.28, 0.16), amp=0.10, kind="bark"),
    "steel": dict(color=(0.72, 0.75, 0.80), amp=0.05),
    "flat": dict(color=(0.8, 0.8, 0.8), amp=0.06),
    "awning": dict(color=(0.74, 0.22, 0.18), color2=(0.93, 0.88, 0.76), amp=0.05, kind="stripes"),
    "emis": dict(color=(1.0, 0.75, 0.3), amp=0.0, emissive=True, noshadow=True),
    "cloud": dict(color=(1.0, 1.0, 1.0), amp=0.0, emissive=True, noshadow=True, fog=0.25),
}


class Scene:
    def __init__(self):
        self.boxes = []

    def box(self, x0, y0, z0, x1, y1, z1, mat, **o):
        self.boxes.append((min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1), mat, o))

    def cbox(self, cx, y0, cz, sx, sy, sz, mat, **o):
        self.box(cx - sx / 2, y0, cz - sz / 2, cx + sx / 2, y0 + sy, cz + sz / 2, mat, **o)

    def local(self, ox, oz, facing, s=1.0, oy=0.0):
        """Box helper in a figure's own frame: f = forward, y = up, sd = side."""
        def lb(f0, f1, y0, y1, s0, s1, mat="flat", **o):
            f0, f1, y0, y1, s0, s1 = f0 * s, f1 * s, y0 * s + oy, y1 * s + oy, s0 * s, s1 * s
            if facing == "+x":
                self.box(ox + f0, y0, oz + s0, ox + f1, y1, oz + s1, mat, **o)
            elif facing == "-x":
                self.box(ox - f0, y0, oz - s0, ox - f1, y1, oz - s1, mat, **o)
            elif facing == "+z":
                self.box(ox - s0, y0, oz + f0, ox - s1, y1, oz + f1, mat, **o)
            else:
                self.box(ox + s0, y0, oz - f0, ox + s1, y1, oz - f1, mat, **o)
        return lb


class Cam:
    def __init__(self, eye, target, fov=50.0):
        eye = np.array(eye, np.float64)
        target = np.array(target, np.float64)
        f = target - eye
        f /= np.linalg.norm(f)
        r = np.cross(f, (0.0, 1.0, 0.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        self.eye, self.f, self.r, self.u = eye, f, r, u
        self.focal = 0.5 * h / np.tan(np.radians(fov) / 2)

    def project(self, P):
        d = np.atleast_2d(np.array(P, np.float64)) - self.eye
        x, y, z = d @ self.r, d @ self.u, d @ self.f
        zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
        return w / 2 + self.focal * x / zz, h / 2 - self.focal * y / zz, z

    def screen(self, p):
        sx, sy, z = self.project(p)
        return [round(float(sx[0]) / SS), round(float(sy[0]) / SS)]


def build_shadow(scene, sdir, res=12, ext=44):
    n = int(2 * ext * res)
    sm = np.zeros((n, n), np.float32)
    for (x0, y0, z0, x1, y1, z1, mat, o) in scene.boxes:
        if o.get("noshadow") or MATS[mat].get("noshadow") or y1 <= 0.06:
            continue
        ya = max(y0, 0.0)
        steps = max(2, int((y1 - ya) * res * max(abs(sdir[0]), abs(sdir[1]))) + 2)
        for yy in np.linspace(ya, y1, steps):
            i0 = int(np.floor((x0 + sdir[0] * yy + ext) * res))
            i1 = int(np.ceil((x1 + sdir[0] * yy + ext) * res))
            j0 = int(np.floor((z0 + sdir[1] * yy + ext) * res))
            j1 = int(np.ceil((z1 + sdir[1] * yy + ext) * res))
            sm[max(j0, 0):max(j1, 0), max(i0, 0):max(i1, 0)] = 1.0
    for _ in range(3):
        sm = (sm + np.roll(sm, 1, 0) + np.roll(sm, -1, 0) + np.roll(sm, 1, 1) + np.roll(sm, -1, 1)) / 5.0
    return sm, res, ext


def shade(mat, o, P, axis, sgn, box, light, shadow, shadow_strength, plights=()):
    m = MATS[mat]
    base = np.array(o.get("color", m["color"]), np.float32)
    amp = o.get("amp", m.get("amp", 0.06))
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = np.where(axis == 0, z, x)
    v = np.where(axis == 1, z, y)
    iu = np.floor(u * TEX + 1e-3).astype(np.int64)
    iv = np.floor(v * TEX + 1e-3).astype(np.int64)
    ax64 = axis.astype(np.int64)
    n = hash3(iu, iv, ax64 + 3, 1)
    kind = m.get("kind", "flat")
    top = (axis == 1) & (sgn > 0)
    col = base[None, :] * (1 + amp * (2 * n[:, None] - 1))
    if kind == "grass":
        dirt = np.array(m["dirt"], np.float32)
        n2 = hash3(np.floor(u * 1.5), np.floor(v * 1.5), ax64, 7)
        gcol = col * (0.92 + 0.16 * n2[:, None])
        dcol = dirt[None, :] * (1 + 0.10 * (2 * n[:, None] - 1))
        d = (box[4] - y) * TEX
        fr = 2 + np.floor(hash3(iu, iu * 0, ax64, 11) * 3)
        col = np.where((top | ((axis != 1) & (d < fr)))[:, None], gcol, dcol)
    elif kind == "leaf":
        hole = n < 0.14
        col = col * np.where(hole, 0.66, 1.0)[:, None]
    elif kind == "bark":
        n3 = hash3(iu, iu * 0, ax64, 5)
        col = base[None, :] * (1 + amp * (2 * n3[:, None] - 1)) * (0.96 + 0.08 * n[:, None])
    elif kind == "plank":
        line = np.where(axis == 1, (iu % 5) == 0, (iv % 5) == 0)
        col = col * np.where(line, 0.78, 1.0)[:, None]
    elif kind == "brick":
        row = iv // 6
        line = ((iv % 6) == 0) | (((iu + 6 * (row % 2)) % 12) == 0)
        col = col * np.where(line, 0.74, 1.0)[:, None]
    elif kind == "stripes":
        c2 = np.array(m["color2"], np.float32)
        s = (np.floor(x * 1.6) % 2) == 0
        col = np.where(s[:, None], col, c2[None, :] * (1 + amp * (2 * n[:, None] - 1)))
    if m.get("grid"):
        g = ((iu % TEX) == 0) | ((iv % TEX) == 0)
        col = col * np.where(g, 0.91, 1.0)[:, None]
    if m.get("emissive") or o.get("emissive"):
        return col
    alb = col
    L = light[axis, (sgn > 0).astype(np.int64)]
    col = col * L[:, None]
    side = axis != 1
    ao = np.where(side, 0.84 + 0.16 * np.clip((y - box[1]) / 0.45, 0, 1), 1.0)
    col = col * ao[:, None]
    if shadow is not None and m.get("recv") and box[4] < 0.06:
        sm, res, ext = shadow
        ix = np.clip(((x + ext) * res).astype(np.int64), 0, sm.shape[1] - 1)
        iz = np.clip(((z + ext) * res).astype(np.int64), 0, sm.shape[0] - 1)
        s = np.where(top, sm[iz, ix], 0.0)
        col = col * (1 - shadow_strength * s)[:, None]
    # point lights (a campfire, a glowing slab): position, colour, reach in blocks, strength
    for (lp, lc, lr, ls) in plights:
        v = np.array(lp, np.float32)[None, :] - P
        dist = np.sqrt((v * v).sum(axis=1)) + 1e-4
        ndl = np.clip(v[np.arange(len(axis)), axis] * sgn / dist, 0, 1)
        fall = 1.0 / (1.0 + (dist / lr) ** 2)
        col = col + alb * np.array(lc, np.float32)[None, :] * (ls * (0.25 + 0.75 * ndl) * fall)[:, None]
    return col


def render(scene, cam, out, sky_top, sky_hor, fog_color, fog_density=0.011,
           light=None, sdir=(0.5, -0.45), shadow_strength=0.4, tint=(1, 1, 1), glows=(), plights=(), layers=None):
    if light is None:
        light = np.array([[0.88, 0.56], [0.42, 1.0], [0.50, 0.74]], np.float32)
    light = np.asarray(light, np.float32)
    shadow = build_shadow(scene, sdir)
    px = np.arange(w, dtype=np.float32) + 0.5 - w / 2
    py = h / 2 - (np.arange(h, dtype=np.float32) + 0.5)
    PX, PY = np.meshgrid(px, py)
    D = (cam.f[None, None, :] * cam.focal + PX[..., None] * cam.r[None, None, :] + PY[..., None] * cam.u[None, None, :]).astype(np.float32)
    Dn = np.linalg.norm(D, axis=2)
    eye = cam.eye.astype(np.float32)
    zbuf = np.full((h, w), np.inf, np.float32)
    tagb = np.zeros((h, w), np.int16) if layers is not None else None      # which tagged box each ray hit (0: none)
    t = np.clip((np.arange(h, dtype=np.float32) / (h * 0.62)), 0, 1) ** 0.9
    img = (np.array(sky_top, np.float32)[None, :] * (1 - t[:, None]) + np.array(sky_hor, np.float32)[None, :] * t[:, None])
    img = np.repeat(img[:, None, :], w, axis=1).copy()
    fogc = np.array(fog_color, np.float32)
    for box in scene.boxes:
        x0, y0, z0, x1, y1, z1, mat, o = box
        corners = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
        sx, sy, zc = cam.project(corners)
        if (zc <= 0.2).any():
            a0, a1, b0, b1 = 0, w, 0, h
        else:
            a0, a1 = int(max(np.floor(sx.min()) - 1, 0)), int(min(np.ceil(sx.max()) + 2, w))
            b0, b1 = int(max(np.floor(sy.min()) - 1, 0)), int(min(np.ceil(sy.max()) + 2, h))
        if a1 <= a0 or b1 <= b0:
            continue
        d = D[b0:b1, a0:a1]
        lo = np.array([x0, y0, z0], np.float32) - eye
        hi = np.array([x1, y1, z1], np.float32) - eye
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = 1.0 / d
            t0 = lo[None, None, :] * inv
            t1 = hi[None, None, :] * inv
        tmin = np.minimum(t0, t1)
        tmax = np.maximum(t0, t1)
        tn = tmin.max(axis=2)
        tf = tmax.min(axis=2)
        zs = zbuf[b0:b1, a0:a1]
        hit = (tf >= tn) & (tn > 1e-4) & (tn < zs)
        if not hit.any():
            continue
        axis = tmin.argmax(axis=2)[hit]
        tt = tn[hit]
        dh = d[hit]
        P = eye[None, :] + dh * tt[:, None]
        sgn = -np.sign(dh[np.arange(len(axis)), axis])
        col = shade(mat, o, P, axis, sgn, box, light, shadow, shadow_strength, plights)
        dist = tt * Dn[b0:b1, a0:a1][hit]
        fk = MATS[mat].get("fog", 1.0)
        ff = (1 - np.exp(-dist * fog_density * fk))[:, None]
        col = col * (1 - ff) + fogc[None, :] * ff
        zs[hit] = tt
        ims = img[b0:b1, a0:a1]
        ims[hit] = col
        if tagb is not None:
            tagb[b0:b1, a0:a1][hit] = o.get("tag", 0)
    if layers is not None:
        layers["img"], layers["tag"] = img.copy(), tagb
    img = img.reshape(H, SS, W, SS, 3).mean(axis=(1, 3))
    img = img * np.array(tint, np.float32)[None, None, :]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for (gx, gy, rad, gcol, strength) in glows:
        r2 = (xx - gx) ** 2 + (yy - gy) ** 2
        img = img + np.array(gcol, np.float32)[None, None, :] * (np.exp(-r2 / (2 * rad * rad)) * strength)[..., None]
    vg = 1 - 0.16 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    img = img * vg[..., None]
    if out:
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)


# ---------- generic stand-in models ----------

def humanoid(sc, x, z, facing, s=1.0, skin=(0.93, 0.76, 0.60), shirt=(0.3, 0.45, 0.7), pants=(0.25, 0.25, 0.3),
             hair=(0.25, 0.17, 0.1), arms="down", robe=False, eyes=True):
    b = sc.local(x, z, facing, s)
    if robe:
        b(-0.22, 0.22, 0.10, 0.80, -0.33, 0.33, color=tuple(c * 0.86 for c in shirt))
        b(-0.12, 0.14, 0.0, 0.10, -0.24, -0.04, color=pants)
        b(-0.12, 0.14, 0.0, 0.10, 0.04, 0.24, color=pants)
    else:
        b(-0.12, 0.12, 0.0, 0.75, -0.26, -0.02, color=pants)
        b(-0.12, 0.12, 0.0, 0.75, 0.02, 0.26, color=pants)
    b(-0.16, 0.16, 0.75, 1.42, -0.30, 0.30, color=shirt)
    if arms == "up":
        for sgn in (-1, 1):
            b(-0.11, 0.11, 1.28, 1.98, sgn * 0.30, sgn * 0.50, color=shirt)
            b(-0.11, 0.11, 1.98, 2.10, sgn * 0.30, sgn * 0.50, color=skin)
    else:
        for sgn in (-1, 1):
            b(-0.11, 0.11, 0.86, 1.42, sgn * 0.30, sgn * 0.50, color=shirt)
            b(-0.11, 0.11, 0.72, 0.86, sgn * 0.30, sgn * 0.50, color=skin)
    b(-0.25, 0.25, 1.42, 1.92, -0.25, 0.25, color=skin)
    if hair is not None:
        b(-0.27, 0.27, 1.84, 1.97, -0.27, 0.27, color=hair)
        b(-0.29, -0.19, 1.50, 1.97, -0.27, 0.27, color=hair)
    if eyes:
        b(0.25, 0.262, 1.62, 1.73, -0.16, -0.07, color=(0.12, 0.10, 0.10), amp=0)
        b(0.25, 0.262, 1.62, 1.73, 0.07, 0.16, color=(0.12, 0.10, 0.10), amp=0)
    return b


def quadruped(sc, x, z, facing, L, Hh, Wd, legh, head, body, dark, snout=None, eye=(0.95, 0.8, 0.2), tail="up", oy=0.0):
    b = sc.local(x, z, facing, 1.0, oy)
    b(-L / 2, L / 2, legh, legh + Hh, -Wd / 2, Wd / 2, color=body)
    b(-L / 2 + 0.05, L / 2 - 0.25, legh + Hh, legh + Hh + 0.06, -Wd / 2 + 0.08, Wd / 2 - 0.08, color=dark)
    lw = min(0.2, Wd * 0.3)
    for fx in (-L / 2 + 0.06, L / 2 - 0.06 - lw):
        for sgn in (-1, 1):
            s0 = sgn * (Wd / 2 - lw) if sgn > 0 else -Wd / 2
            b(fx, fx + lw, 0, legh, s0, s0 + lw, color=dark)
    hy = legh + Hh * 0.45
    b(L / 2 - 0.08, L / 2 - 0.08 + head, hy, hy + head, -head / 2, head / 2, color=body)
    sn = snout or dark
    b(L / 2 - 0.08 + head, L / 2 - 0.08 + head + head * 0.45, hy + 0.02, hy + head * 0.5, -head * 0.25, head * 0.25, color=sn)
    for sgn in (-1, 1):
        b(L / 2 + 0.02, L / 2 + 0.12, hy + head, hy + head + head * 0.3, sgn * head * 0.2 - 0.06, sgn * head * 0.2 + 0.06, color=dark)
        fx = L / 2 - 0.08 + head
        b(fx, fx + 0.012, hy + head * 0.58, hy + head * 0.76, sgn * head * 0.26 - 0.05, sgn * head * 0.26 + 0.05, mat="emis", color=eye)
    if tail == "up":
        b(-L / 2 - 0.1, -L / 2, legh + Hh * 0.5, legh + Hh + 0.3, -0.07, 0.07, color=dark)
    else:
        b(-L / 2 - 0.14, -L / 2, legh + Hh * 0.55, legh + Hh * 0.8, -0.08, 0.08, color=dark)
    return b


def tree(sc, x, z, th=3.0, r=1.5, leaf="leaf"):
    sc.cbox(x, 0, z, 0.6, th, 0.6, "bark")
    sc.cbox(x, th - 0.5, z, r * 2, 1.2, r * 2, leaf)
    sc.cbox(x, th + 0.7, z, r * 1.45, 1.0, r * 1.45, leaf)
    sc.cbox(x, th + 1.7, z, r * 0.8, 0.7, r * 0.8, leaf)


def pine(sc, x, z, th=5.0):
    sc.cbox(x, 0, z, 0.5, th * 0.45, 0.5, "bark")
    for i, r in enumerate((2.6, 2.0, 1.4, 0.8)):
        sc.cbox(x, th * 0.3 + i * th * 0.18, z, r, th * 0.18, r, "leaf3")


def scatter(sc, rng, n, xr, zr, avoid, kinds=("flower", "tuft", "tuft")):
    cols = [(0.95, 0.85, 0.3), (0.9, 0.4, 0.4), (0.93, 0.93, 0.95), (0.6, 0.5, 0.9)]
    for _ in range(n):
        x = rng.uniform(*xr)
        z = rng.uniform(*zr)
        if any((x - ax) ** 2 + (z - az) ** 2 < rr * rr for ax, az, rr in avoid):
            continue
        k = kinds[rng.integers(len(kinds))]
        if k == "flower":
            sc.cbox(x, 0, z, 0.05, 0.22, 0.05, "flat", color=(0.25, 0.5, 0.2), noshadow=True)
            sc.cbox(x, 0.22, z, 0.14, 0.12, 0.14, "flat", color=cols[rng.integers(len(cols))], amp=0.03, noshadow=True)
        else:
            hgt = rng.uniform(0.14, 0.3)
            sc.cbox(x, 0, z, 0.1, hgt, 0.1, "flat", color=(0.28, 0.52, 0.2), noshadow=True)
            sc.cbox(x + 0.1, 0, z + 0.05, 0.08, hgt * 0.7, 0.08, "flat", color=(0.31, 0.56, 0.22), noshadow=True)
