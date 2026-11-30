"""v3 painting ("the mix", Oct 26 night): rich, hue-shifted, illustrated textures on clean shapes.

(Copied on 2026-11-30 from fragment-fishing, fishlab/paint3.py (named mat3.py here: this repo's paint3.py paints the skill icons), unchanged: the craft that project's creatures
are painted with, light baked from 3D into hue-shifted ramps. Here it paints a hero's bust.)

Angel's verdict on v2: a real upgrade in shape and cleanliness, but it "lost color/gradient" and the high-def texture
detail he likes in Hytale's own creatures (and in our Riptide Leviathan). v3 keeps the v2 shapes and the painted
volume, and paints like Hytale's artists do:

  * Light picks the colour, not just the brightness: each material is a 5-7 stop ramp that shifts hue from a cool
    deep shadow (blue / purple) through the local colour to a warm light and a pale highlight.
  * Surface detail made in 3D so it wraps across blocks: fish scales, Voronoi plates / facets / knobs, speckles.
  * Several materials per creature (body, belly, accent) plus glows; colourful but organised.
  * Eyes that pop out of the head (3D, fullbright, blinking), drawn procedurally at any size.

Everything here plugs into sculpt.Sculpt: materials return (rgb, alpha[, emissive]) and carry `lit = True`.
"""
import math

import numpy as np

from paint import rgba
from sculpt import mix, ramp, smooth


# ====================================================================== helpers
def stops(P, keys):
    """A hue-shifted ramp from palette keys, evenly spaced from 0 (deepest shadow) to 1 (highlight)."""
    n = len(keys)
    return [(k / (n - 1), P[c]) for k, c in enumerate(keys)]


def _hash3(ix, iy, iz, seed):
    """Deterministic pseudo-random 0..1 per integer cell (vectorised)."""
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float32) / float(0xFFFFFF)


def voronoi(Pl, size, seed=0, jitter=0.85):
    """3D Voronoi on a jittered grid (local units). Returns d1, d2 (distances to the nearest two feature points),
    the nearest point (..., 3) and a per-cell random 0..1."""
    q = Pl / size
    base = np.floor(q)
    offs = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], np.float32)
    cells = base[..., None, :] + offs                                  # (..., 27, 3)
    ix, iy, iz = cells[..., 0], cells[..., 1], cells[..., 2]
    jit = np.stack([_hash3(ix, iy, iz, seed + s) for s in (1, 2, 3)], -1)
    feat = cells + 0.5 + (jit - 0.5) * jitter                          # feature points in grid units
    d = np.linalg.norm(feat - q[..., None, :], axis=-1)
    order = np.argsort(d, axis=-1)
    d_sorted = np.take_along_axis(d, order, axis=-1)
    i1 = order[..., 0]
    near = np.take_along_axis(feat, i1[..., None, None].repeat(3, -1), axis=-2)[..., 0, :]
    rnd = _hash3(*[np.take_along_axis(c, i1[..., None], -1)[..., 0] for c in (ix, iy, iz)], seed + 9)
    return d_sorted[..., 0] * size, d_sorted[..., 1] * size, near * size, rnd


# ====================================================================== patterns (value modifiers)
def scales(size=3.0, depth=0.16, axis=2, back=-1, seed=0, hi=0.6):
    """Overlapping fish scales over a mass, laid along `axis` (2 = z, the body's length), opening toward `back`.
    Rows run round the body. Returns a function (ctx, v) -> v: each scale has a light upper edge, a darker rim
    where it overlaps the next, and darker gaps; all as value shifts so the material ramp gives the colour."""

    def f(ctx, v):
        m = ctx.mass
        pl = m.local(ctx.P) - m.center
        ax = [0, 1, 2]
        ax.remove(axis)
        a, b = ax
        u = pl[..., axis] * (-back)                                     # increases toward the head
        ang = np.arctan2(pl[..., b] / m.half[b], pl[..., a] / m.half[a])
        rad = float(np.mean([m.half[a], m.half[b]]))
        t = ang * rad                                                   # arc length round the body
        L, A = size, size * 0.8
        row = np.floor(t / A)
        tt = t / A - row
        uu = u / L + 0.5 * (row % 2)
        cu = uu - np.floor(uu)                                          # 0 at the scale's free (back) edge
        d = ((1 - cu) / 1.0) ** 2 + ((tt - 0.5) / 0.5) ** 2             # ellipse from the scale's root
        rim = (d > 0.55) & (d <= 1.0)
        gap = d > 1.0
        top = (tt > 0.45) & (d < 0.45)
        # faces looking along the body axis (the snout, the tail end) would show the rows converging: fade them out
        nl = m.inv[:3, :3] @ ctx.nf
        k = 1.0 - smooth(0.55, 0.85, abs(float(nl[axis])))
        v = v + k * (-depth * rim - depth * 0.6 * gap + depth * hi * top)
        return v

    return f


def plates(size=4.0, bevel=0.22, line=0.3, seed=0, line_w=0.45):
    """Voronoi plates / knobs / facets: each cell is shaded like a little bevelled bump (lit on the side facing the
    light), with a dark seam between cells. Use for bone, armour, crystal, basalt."""

    def f(ctx, v):
        m = ctx.mass
        pl = m.local(ctx.P)
        d1, d2, near, rnd = voronoi(pl, size, seed)
        to = pl - near
        n = np.linalg.norm(to, axis=-1, keepdims=True) + 1e-6
        Ll = m.inv[:3, :3] @ ctx.sc.L
        tilt = (to / n) @ Ll                                             # -1 (away from light) .. 1 (toward)
        dome = np.clip(d1 / (size * 0.55), 0, 1)
        v = v + bevel * tilt * dome + (rnd - 0.5) * bevel * 0.5
        seam = (d2 - d1) < line_w
        v = np.where(seam, v - line, v)
        return v

    return f


def speckles(size=2.5, amount=0.18, density=0.35, seed=0, delta=-0.22):
    """Soft speckles (value shift only): a share of Voronoi cells get a round darker (or lighter) dot."""

    def f(ctx, v):
        m = ctx.mass
        d1, d2, near, rnd = voronoi(m.local(ctx.P), size, seed + 50)
        dot = (rnd < density) & (d1 < size * amount * 2.2)
        return np.where(dot, v + delta, v)

    return f


# ====================================================================== colour overlays
def spots(P, keys, size=4.0, radius=0.35, density=0.4, seed=0, region=None):
    """Coloured spots shaded by the same light value through their own ramp. region(ctx) -> bool mask limits them."""
    st = stops(P, keys)

    def f(ctx, v, rgb):
        m = ctx.mass
        d1, d2, near, rnd = voronoi(m.local(ctx.P), size, seed + 70)
        r = size * radius * (0.7 + 0.6 * rnd)
        mask = (rnd < density) & (d1 < r)
        if region is not None:
            mask &= region(ctx)
        col = ramp(st, np.clip(v, 0, 1))
        return np.where(mask[..., None], col, rgb), None

    return f


def bubbles(P, key="spec", n=6, size=0.9, seed=0):
    """Tiny bright bubbles caught just under a jelly surface (fixed points in the mass's normalized space)."""
    rng = np.random.default_rng(seed)
    pts = rng.uniform(-0.85, 0.85, (n, 3)).astype(np.float32)
    rr = rng.uniform(0.6, 1.0, n).astype(np.float32) * size

    def f(ctx, v, rgb):
        m = ctx.mass
        pl = (ctx.l - 0)
        out = rgb
        for p, r in zip(pts, rr):
            d = np.linalg.norm((pl - p) * m.half, axis=-1)
            ring = (d < r)
            core = d < r * 0.45
            out = np.where(ring[..., None], mix(out, P[key], 0.35), out)
            out = np.where(core[..., None], mix(out, P[key], 0.8), out)
        return out, None

    return f


def hot_patches(P, keys, patches, edge_seed=3, wobble=0.18, emissive=0.9, seep=None, seep_size=7.0, seep_reach=1.8,
                seep_width=0.4, bands=None):
    """Molten / glowing patches (koi pattern in lava): colour from a hot ramp by distance to the patch centre
    (white-hot core, gold, orange, red rim), unshaded (emissive) so they read as light, edges broken by noise."""
    st = stops(P, keys)
    import sculpt as S
    nz = S.Noise3(edge_seed, 2.4)

    def f(ctx, v, rgb):
        l = ctx.l
        wob = nz(ctx.P) * wobble
        best = np.full(l.shape[:-1], 9.0, np.float32)
        for (c, rad) in patches:
            d = np.linalg.norm(l - np.array(c, np.float32), axis=-1) / rad + wob
            best = np.minimum(best, d)
        inside = best < 1.0
        heat = np.clip(1.0 - best, 0, 1)                                 # 0 at the rim, 1 at the core
        hv = np.clip(0.15 + heat * 1.25, 0, 1)
        if bands:
            hv = (np.floor(np.clip(hv, 0, 0.999) * bands) + 0.5) / bands
        col = ramp(st, hv)
        out = np.where(inside[..., None], col, rgb)
        emis = np.where(inside, emissive * np.clip(heat * 3, 0, 1), 0.0)
        if seep is not None:     # thin lava seams leaking out of each patch into the surrounding rock
            d1, d2, near, rnd = voronoi(ctx.mass.local(ctx.P), seep_size, edge_seed + 31)
            m = ((d2 - d1) < seep_width) & (best >= 1.0) & (best < seep_reach) & (rnd < 0.75)
            fade = np.clip((seep_reach - best) / (seep_reach - 1.0), 0, 1)
            out = np.where(m[..., None], mix(out, P[seep], 0.5 + 0.5 * fade), out)
            emis = np.where(m, np.maximum(emis, 0.6 * fade), emis)
        return out, emis

    return f


def cracks(P, key, size=6.0, width=0.35, seed=0, emissive=0.8):
    """Thin glowing seams along Voronoi cell edges (lava cracks between plates)."""

    def f(ctx, v, rgb):
        d1, d2, near, rnd = voronoi(ctx.mass.local(ctx.P), size, seed + 30)
        m = (d2 - d1) < width
        return np.where(m[..., None], P[key] * np.ones_like(rgb), rgb), np.where(m, emissive, 0.0)

    return f


# ====================================================================== the v3 material
def painted(P, keys, belly=None, belly_amt=0.75, values=(), overlays=(), gloss=None, gloss_size=(0.1, 0.2),
            gloss_dir=(-0.35, 0.8, 0.5), contrast=1.1, bias=0.0, rim=None, rim_amt=0.35, decorate=None, bands=None):
    """A v3 material. keys: palette keys of the hue-shifted ramp (deep shadow .. highlight). belly: a second ramp
    blended in where the surface faces down. values: value modifiers (scales, plates, speckles). overlays: colour
    passes (spots, bubbles, hot patches, cracks) that may also return an emissive mask. gloss: palette key of a crisp
    highlight spot (wet / jelly). rim: palette key of a light rim on the form's edges."""
    st = stops(P, keys)
    st_b = stops(P, belly) if belly else None
    H = np.array(gloss_dir, np.float32)
    H /= np.linalg.norm(H)

    def mat(ctx):
        v = (ctx.lum - 0.5) * contrast + 0.5 + bias
        for f in values:
            v = f(ctx, v)
        v = np.clip(v, 0, 1)
        if bands:                       # cel shading: a few flat value bands instead of a gradient
            v = (np.floor(np.clip(v, 0, 0.999) * bands) + 0.5) / bands
        rgb = ramp(st, v)
        if st_b is not None:
            b = smooth(-0.15, -0.7, ctx.ns[..., 1]) * belly_amt
            rgb = mix(rgb, ramp(st_b, v), b)
        if rim is not None:
            r = smooth(0.1, 0.45, ctx.edge) * rim_amt * smooth(-0.2, 0.4, ctx.ns[..., 1])
            rgb = mix(rgb, P[rim], r)
        if gloss is not None:
            import sculpt as S
            hp = S.highlight_point(ctx.mass, H)
            d = np.linalg.norm(ctx.P - hp, axis=-1)
            mh = float(min(ctx.mass.half))
            r1, r2 = max(0.7, gloss_size[0] * mh), max(1.3, gloss_size[1] * mh)
            rgb = np.where((d < r2)[..., None], mix(rgb, P[gloss], 0.35), rgb)
            rgb = np.where((d < r1)[..., None], mix(rgb, P[gloss], 0.85), rgb)
        emis = None
        for f in overlays:
            rgb, e = f(ctx, v, rgb)
            if e is not None:
                emis = e if emis is None else np.maximum(emis, e)
        if decorate is not None:
            for dec in (decorate if isinstance(decorate, (list, tuple)) else (decorate,)):
                rgb = dec(ctx, rgb)
        return (rgb, None, emis) if emis is not None else (rgb, None)

    mat.lit = True
    return mat


# ====================================================================== 2D painters at any size
# Small eyes drawn by hand (bible §6, "a small eye is mostly pupil"): at 2 to 6 px the procedural eye below reads as
# a ring or a "9". Rows top to bottom; the last column is the eye's front (toward the head) on the left face and is
# mirrored on the right. P pupil, H glint, d iris in shadow (top), e iris, l iris lit from below, . the socket.
SMALL_EYE_ART = {
    2: ["PH",
        "PP"],
    3: ["dPH",
        "ePP",
        ".l."],
    4: [".dd.",
        "ePPH",
        "ePPP",
        ".ll."],
    5: [".ddd.",
        "dPPHd",
        "ePPPe",
        "ePPPe",
        ".lll."],
    6: ["..dd..",
        ".dPPd.",
        "ePPPHe",
        "ePPPPe",
        ".lPPl.",
        "..ll.."],
}
# Off until Angel picks it (Oct 31 proposal board, out/fish/renders/small_eyes_board.png): when True, P3.eye draws round
# pupils at square sizes up to 6 from SMALL_EYE_ART.
SMALL_EYES = False


def eye(P, iris=("eye_dk", "eye", "eye_lt"), pupil="pupil", hi="eye_hi", ring="eye_ring", slit=False, look=0.18,
        pupil_r=0.42, sclera=None):
    """A procedural eye for a pop-out eye box: the ±X faces get the eye (iris ramp from a dark rim to a light centre,
    lit from below like a lens, a round or slit pupil set toward the front, one big and one small highlight), the
    other faces the socket rim colour. Works at any size from 4 px."""
    st = [(0.0, P[iris[2]]), (0.55, P[iris[1]]), (1.0, P[iris[0]])]

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w].astype(np.float32)
        if face not in ("left", "right"):
            rgb = np.broadcast_to(P[ring], (h, w, 3)).copy()
            return rgba(rgb)
        if SMALL_EYES and not slit and w == h and w in SMALL_EYE_ART:
            keys = {"P": pupil, "H": hi, "d": iris[0], "e": iris[1], "l": iris[2], ".": ring}
            rgb = np.empty((h, w, 3), np.float32)
            for i_, row in enumerate(SMALL_EYE_ART[w]):
                cols = row if face == "left" else row[::-1]
                for j_, ch in enumerate(cols):
                    rgb[i_, j_] = P[keys[ch]]
            return rgba(rgb)
        # u toward the creature's front: the right face (+X) runs back along u, the left face forward
        u = (j + 0.5) / w
        fwd = (1 - u) if face == "right" else u
        x = (fwd - 0.5) * 2                                            # -1 back .. 1 front
        y = ((i + 0.5) / h - 0.5) * 2                                  # -1 top .. 1 bottom
        r = np.hypot(x, y)
        rgb = ramp(st, np.clip(r * 0.85 + (-y) * 0.18 + 0.12, 0, 1))
        if sclera is not None:
            rgb = np.where((r > 0.86)[..., None], P[sclera], rgb)
        rgb = np.where(((r > 0.9) & (r <= 1.12))[..., None], P[ring], rgb)          # a thin dark ring
        rgb = np.where((r > 1.12)[..., None], mix(P[iris[0]], P[ring], 0.45), rgb)  # corners: dark amber, not black
        px = look * 1.0
        if slit:
            pm = (np.abs(x - px) < max(0.13, 1.2 / w)) & (np.abs(y) < 0.66)
        else:
            pm = np.hypot((x - px) / pupil_r, y / (pupil_r * 1.08)) <= 1.0
        rgb = np.where(pm[..., None], P[pupil], rgb)
        # highlights: a big one up-front, a small one low-back
        hx, hy = px + 0.32, -0.4
        big = np.hypot((x - hx) / max(0.2, 1.6 / w), (y - hy) / max(0.2, 1.6 / h)) <= 1.0
        sm = np.hypot((x - (px - 0.32)) / max(0.1, 0.9 / w), (y - 0.38) / max(0.1, 0.9 / h)) <= 1.0
        rgb = np.where(big[..., None], P[hi], rgb)
        rgb = np.where(sm[..., None], mix(rgb, P[hi], 0.7), rgb)
        return rgba(rgb)

    return paint


def plume(P, keys=("gill_lo", "gill_mid", "gill_hi", "gill_tip"), strands=5, seed=0, frame=None):
    """An axolotl gill plume (root at the bottom centre): a curved stalk with feathery filaments on both sides,
    coloured from the deep root to light tips. Binary alpha."""
    st = stops(P, keys)

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w].astype(np.float32)
        y = (h - 1 - i + 0.5) / h                                      # 0 root .. 1 tip
        cx = w / 2 + 0.6 * np.sin(y * 2.2) * (w / 8)                   # a gentle curve
        x = (j + 0.5 - cx)
        stalk = (np.abs(x) < max(0.7, w * 0.09)) & (y < 0.96)
        half = (w / 2 - 0.5) * np.clip(np.sin(np.pi * np.clip(y * 0.95 + 0.08, 0, 1)), 0, 1) ** 0.55
        k = (y * h - np.abs(x) * 0.75) / max(1.6, h / (strands * 2.2))
        fil = (k - np.floor(k)) < 0.5
        side = (np.abs(x) <= half) & fil & (y > 0.12)
        tipball = np.hypot(x / max(1.0, w * 0.22), (y - 0.93) * h / max(1.0, w * 0.22)) <= 1.0
        a = stalk | side | tipball
        t = np.clip(0.25 + 0.55 * y + 0.35 * np.abs(x) / max(1.0, w / 2), 0, 1)
        rgb = ramp(st, t)
        rgb = np.where(stalk[..., None], ramp(st, np.clip(y * 0.7, 0, 1)), rgb)
        return rgba(rgb, a.astype(np.float32))

    return paint


def flame(P, keys=("fl_0", "fl_1", "fl_2", "fl_3", "fl_4", "fl_5"), tongues=5, root=None, a0=20.0, a1=160.0,
          reach=None, sweep=0.0, body=0.62, flicker=0.08, seed=0, bands=None, spine_key=None):
    """A fin of living flame (fullbright, binary alpha): a solid fan whose edge breaks into pointed tongues; the
    tongues lean by `sweep` (in fan fractions, + toward a0) as they rise, and each frame moves their tips (3-frame
    flicker for the idle). Deep red at the root, through orange and gold to a pale yellow at the tips; hotter along
    each tongue's spine."""
    st = stops(P, keys)

    def paint(face, w, h, frame=None):
        fr = 1 if frame is None else frame
        i, j = np.mgrid[0:h, 0:w].astype(np.float32)
        rx, ry = root if root is not None else (w / 2, 0.4)
        x, y = j + 0.5 - rx, (h - 1 - i) + 0.5 - ry
        th = np.degrees(np.arctan2(y, x))
        t = (th - a0) / (a1 - a0)
        rho = np.hypot(x, y)
        R0 = reach(np.clip(t, 0, 1)) if reach is not None else np.full_like(t, max(w, h) * 0.9)
        k = (t + sweep * np.clip(rho / np.maximum(R0, 1e-3), 0, 1.2) ** 1.4) * tongues
        cell = np.floor(k)
        frc = k - cell
        tongue = 1 - np.abs(frc - 0.5) * 2                              # 1 on a tongue's spine, 0 between
        ph = cell * 1.7 + fr * 2.1 + seed
        R = R0 * (body + (1 - body) * tongue ** 0.9) * (1 + flicker * np.sin(ph))
        a = (rho <= R) & (t >= 0) & (t <= 1)
        u = np.clip(rho / np.maximum(R, 1e-3), 0, 1)
        heat = np.clip(0.12 + 0.62 * u + 0.3 * tongue * u, 0, 1)
        if bands:
            heat = (np.floor(np.clip(heat, 0, 0.999) * bands) + 0.5) / bands
        rgb = ramp(st, heat)
        if spine_key is not None:   # a thin bright spine up each tongue (gilded rays)
            cellw = np.maximum(rho * math.radians(abs(a1 - a0)) / max(1, tongues), 1e-3)
            sp = (np.abs(frc - 0.5) * cellw < 0.55) & (u > 0.18) & (u < 0.94)
            rgb = np.where(sp[..., None], mix(rgb, P[spine_key], 0.85), rgb)
        return rgba(rgb, a.astype(np.float32))

    return paint


def membrane(P, keys, rays=4, profile=None, root_y=0.0, both=False, slant=0.3, ray_key=None, edge_key=None, seed=0,
             bands=None):
    """A soft jelly fin membrane along an edge (crest, tail paddle) with a rich gradient root -> edge, a few
    faint rays and a light edge. profile(s) -> height in texels at s 0..1 along the width."""
    st = stops(P, keys)

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w].astype(np.float32)
        x, y = j + 0.5, (h - 1 - i) + 0.5
        s = x / w
        hh = profile(s) if profile is not None else h * np.clip(np.sin(np.pi * np.clip(s, 0, 1)), 0, 1) ** 0.7
        yy = y - root_y
        if both:
            yy = np.abs(yy)
        a = (yy >= 0) & (yy <= hh)
        u = np.clip(yy / np.maximum(hh, 1e-3), 0, 1)
        uq = ((np.floor(np.clip(u, 0, 0.999) * bands) + 0.5) / bands) if bands else u
        rgb = ramp(st, uq)
        if rays:
            xs = x - slant * yy
            period = w / max(1, rays)
            fr = xs / period - np.floor(xs / period)
            ln = (np.abs(fr - 0.5) * period < 0.5) & (u > 0.15) & (u < 0.85)
            rgb = np.where(ln[..., None], mix(rgb, P[ray_key or keys[0]], 0.45), rgb)
        if edge_key:
            inner = np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1)
            e = a & ~inner & (u > 0.5)
            rgb = np.where(e[..., None], mix(rgb, P[edge_key], 0.7), rgb)
        return rgba(rgb, a.astype(np.float32))

    return paint


def glow_seed(P, core="seed_core", glow="glow", halo="glow_dk", dither_halo=False):
    """The family seed (fullbright, 3 frames: pulse, rest, pulse): a faceted diamond with a white core and a
    dithered halo; scales with the face size."""

    def paint(face, w, h, frame=None):
        i, j = np.mgrid[0:h, 0:w].astype(np.float32)
        dx, dy = (j + 0.5 - w / 2) / (w / 2), (i + 0.5 - h / 2) / (h / 2)
        dia = np.abs(dx) + np.abs(dy)
        pulse = frame in (0, 2)
        r_core, r_seed = (0.34, 0.66) if pulse else (0.24, 0.56)
        facet = (dx > 0) ^ (dy > 0)
        seed_m = dia <= r_seed
        core_m = dia <= r_core
        halo_m = ((np.hypot(dx, dy) <= 1.0) & ~seed_m & (((i + j) % 2) == 0)) if dither_halo else (dia <= r_seed + 0.16) & ~seed_m
        rgb = np.where(core_m[..., None], P[core], np.where(seed_m[..., None], np.where(facet[..., None], P[glow], mix(P[glow], P[core], 0.35)), P[halo]))
        a = seed_m | halo_m
        return rgba(rgb, a.astype(np.float32))

    return paint


def face_outline(P, key, width=1, amt=1.0, faces=None):
    """Decorator: a dark line `width` texels wide round every face of the block (toon / print line weight)."""

    def deco(ctx, rgb):
        if faces is not None and ctx.face not in faces:
            return rgb
        h, w = rgb.shape[:2]
        i, j = np.mgrid[0:h, 0:w]
        m = (i < width) | (i >= h - width) | (j < width) | (j >= w - width)
        return np.where(m[..., None], mix(rgb, P[key], amt), rgb)

    return deco


def outlined(painter, P, key, width=1):
    """Wrap a cut-out painter: paint a dark line just inside its alpha edge (line weight for fins and quads)."""

    def paint(face, w, h, frame=None):
        img = painter(face, w, h, frame=frame) if frame is not None else painter(face, w, h)
        a = img[..., 3] > 0
        inner = a.copy()
        for _ in range(width):
            inner = inner & np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1)
        edge = a & ~inner
        out = img.copy()
        out[edge, :3] = P[key].astype(np.uint8)
        return out

    return paint
