"""Sculpt + bake: rounder blocky creatures with textures painted from 3D.

(Copied on 2026-11-30 from fragment-fishing, fishlab/sculpt.py, unchanged: the craft that project's creatures
are painted with, light baked from 3D into hue-shifted ramps. Here it paints a hero's bust.)

Hytale models are boxes and flat quads, so a creature can only look round through two things:

  1. Silhouette. Bodies are *masses*: a box plus inset boxes so every edge is stepped (`rounded`), or a stack of
     slabs (`slabs`). Masses taper from head to tail and are tilted against each other, never lined up like crates.
  2. Paint. Every texel is coloured from its 3D position, not from its face. A mass made of several boxes then
     shades as ONE smooth body:
       - light from a smooth normal (a superellipsoid envelope), applied as a ratio to the flat face light the
         engine already gives, so the two don't double up;
       - contact shadow where one mass meets another;
       - glow scattered from inside (the seed seen through jelly);
       - patterns (spots, bands, highlights, a mouth line) that wrap across faces and boxes.
     Vanilla Hytale artists paint this by hand; we bake it.

The painters for thin parts (fins, gills, eyes, decals) stay 2D: `fan_fin`, `leaf_fin`, `feather`, `round_eye`,
`seed_decal`. Every texel's alpha is 0 or 255 (binary alpha, see the creature bible).
"""
import math
from functools import partial

import numpy as np

import blocky as B
from blocky import Node, Shape, mat_r, mat_s, mat_t, q_axis, q_mul
from paint import hexc, rgba

QI = B.QI


def pal(**kw):
    return {k: hexc(v) for k, v in kw.items()}


def mix(a, b, t):
    """Lerp colours; t may be a scalar or a per-texel map (h, w) against (h, w, 3) / (3,) colours."""
    t = np.asarray(t, np.float32)
    nd = max(np.ndim(a), np.ndim(b))
    if t.ndim and (t.ndim == nd - 1 or nd == 1):
        t = t[..., None]
    return a * (1 - t) + b * t


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(stops, t):
    """Piecewise-linear colour ramp: stops = [(pos, rgb), ...] sorted by pos; t any shape -> (..., 3)."""
    t = np.clip(np.asarray(t, np.float32), stops[0][0], stops[-1][0])
    out = np.zeros(t.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (t >= p0) & (t <= p1)
        k = ((t - p0) / max(1e-6, p1 - p0))[..., None]
        out[m] = (c0 * (1 - k) + c1 * k)[m]
    return out


# ====================================================================== 3D noise
class Noise3:
    """Smooth value noise in world space (so a pattern continues across faces and boxes)."""

    def __init__(self, seed=0, cell=3.0):
        self.cell = cell
        self.lat = np.random.default_rng(seed).uniform(-1, 1, (24, 24, 24)).astype(np.float32)

    def __call__(self, P):
        q = np.asarray(P, np.float32) / self.cell + 100.0
        i0 = np.floor(q).astype(np.int64)
        f = q - i0
        f = f * f * (3 - 2 * f)
        out = np.zeros(q.shape[:-1], np.float32)
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = ((f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) *
                         (f[..., 2] if dz else 1 - f[..., 2]))
                    out += w * self.lat[(i0[..., 0] + dx) % 24, (i0[..., 1] + dy) % 24, (i0[..., 2] + dz) % 24]
        return out


# ====================================================================== masses
class Mass:
    """A smooth volume (superellipsoid) in a node's frame: the shape the bake shades, whatever boxes approximate it.
    p ~ 2.5 blobby, 4 soft box, 8 nearly square."""

    def __init__(self, name, node, center, half, p=4.0, material=None, cast_ao=True, receive_ao=True, light_amt=1.0):
        self.name = name
        self.light_amt = light_amt
        self.node = node
        self.center = np.array(center, np.float32)
        self.half = np.array(half, np.float32)
        self.p = float(p)
        self.material = material
        self.cast_ao = cast_ao
        self.receive_ao = receive_ao
        self.box_nodes = []
        self.M = None
        self.inv = None

    def local(self, Pw):
        return Pw @ self.inv[:3, :3].T + self.inv[:3, 3]

    def coords(self, Pw):
        """Normalized local coordinates: -1..1 across the envelope on each axis."""
        return (self.local(Pw) - self.center) / self.half

    def smooth_normal(self, Pw):
        l = self.coords(Pw)
        g = np.sign(l) * np.abs(l) ** (self.p - 1) / self.half
        g = g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)
        n = g @ self.M[:3, :3].T
        return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)

    def sdf(self, Pw):
        """Distance outside the envelope (rounded box, radius a third of the smallest half extent)."""
        pl = self.local(Pw) - self.center
        r = float(min(self.half)) * 0.35
        q = np.abs(pl) - (self.half - r)
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(axis=-1), 0) - r


class Ctx:
    """Everything a material needs about a face being painted."""

    def __init__(self, **kw):
        self.__dict__.update(kw)


# ====================================================================== the sculpt
class Sculpt:
    def __init__(self, light=(-0.45, 0.85, 0.5), ambient=0.62, diffuse=0.42, strength=1.0, ao=0.42, ao_range=2.6,
                 noise_seed=0, noise_amp=5.0, engine="flat", flat_ref=0.97, spot=0.1, shadow_tint=(0.9, 0.86, 1.08),
                 tint_amt=0.7):
        """engine='flat': the model uses Hytale's flat shading (no side shading), so the texture carries all the form
        light; 'standard': the engine shades faces by normal and the texture only adds the smooth/flat difference.
        spot: the imaginary spotlight above (Hytale art guide): tops a little lighter, bottoms a little darker.
        shadow_tint: shadows lean cool/purple instead of going grey (Hytale art guide)."""
        L = np.array(light, np.float32)
        self.L = L / np.linalg.norm(L)
        self.amb, self.dif, self.strength = ambient, diffuse, strength
        self.ao, self.ao_range = ao, ao_range
        self.engine, self.flat_ref, self.spot = engine, flat_ref, spot
        self.shadow_tint = np.array(shadow_tint, np.float32)
        self.tint_amt = tint_amt
        self.masses = []
        self.glows = []      # (node, local pos, rgb, radius, strength)
        self.noise = Noise3(noise_seed, 2.2)
        self.noise2 = Noise3(noise_seed + 1, 6.0)
        self.noise_amp = noise_amp
        self._mats = None

    # ---------------------------------------------------------------- building
    def mass(self, name, node, center=(0, 0, 0), half=(1, 1, 1), p=4.0, material=None, **kw):
        m = Mass(name, node, center, half, p, material, **kw)
        self.masses.append(m)
        return m

    def glow(self, node, pos, rgb, radius, strength=0.55):
        """Light scattered from inside: tints the surface around a point (the seed seen through jelly)."""
        self.glows.append((node, np.array(pos, np.float32), np.asarray(rgb, np.float32), float(radius), float(strength)))

    def bake_box(self, node, mass):
        node.shape.painter = partial(self._paint, node, mass)
        mass.box_nodes.append(node)
        return node

    def rounded(self, parent, name, pivot, size, bevel=2.0, offset=(0, 0, 0), rot=QI, axes="xyz", p=4.0,
                material=None, mass=None, stretch=(1, 1, 1)):
        """A rounded mass: a main box plus inset boxes so the chosen edges are stepped.
        axes='xyz' steps all 12 edges (3 boxes); 'z' only the edges along z (2 boxes, round in cross-section);
        'x' / 'y' likewise. Returns the node (its shape is the main box; the inset boxes are children
        named <name>_b1, <name>_b2 that share its centre, so stretch them together when animating)."""
        W, H, L = size
        if isinstance(bevel, (tuple, list)):          # two-step bevel (b1 small, b2 big): one more box fills the corners
            b1, c = float(bevel[0]), float(bevel[1])
        else:
            b1, c = None, float(bevel)
        if not c:                                      # one block: the roundness is painted, not stepped (Hytale guide)
            node = Node(name, pivot=pivot, rot=rot, shape=Shape("box", (W, H, L), offset=offset, stretch=stretch))
            parent.add(node)
            if mass is None:
                mass = self.mass(name, node, offset, (W / 2 * stretch[0], H / 2 * stretch[1], L / 2 * stretch[2]), p,
                                 material)
            self.bake_box(node, mass)
            node.mass = mass
            return node
        sizes = {
            "xyz": [(W, H - 2 * c, L - 2 * c), (W - 2 * c, H, L - 2 * c), (W - 2 * c, H - 2 * c, L)],
            "z": [(W, H - 2 * c, L), (W - 2 * c, H, L)],
            "x": [(W, H - 2 * c, L), (W, H, L - 2 * c)],
            "y": [(W - 2 * c, H, L), (W, H, L - 2 * c)],
        }[axes]
        if b1 is not None:
            sizes.append({"xyz": (W - 2 * b1, H - 2 * b1, L - 2 * b1), "z": (W - 2 * b1, H - 2 * b1, L),
                          "x": (W, H - 2 * b1, L - 2 * b1), "y": (W - 2 * b1, H, L - 2 * b1)}[axes])
        for s in sizes:
            for v in s:
                if abs(v - round(v)) > 1e-6 or v <= 0:
                    raise ValueError(f"{name}: bevel {bevel} makes a non-integer or empty box {s}")
        node = Node(name, pivot=pivot, rot=rot, shape=Shape("box", sizes[0], offset=offset, stretch=stretch))
        parent.add(node)
        if mass is None:
            mass = self.mass(name, node, offset, (W / 2 * stretch[0], H / 2 * stretch[1], L / 2 * stretch[2]), p,
                             material)
        self.bake_box(node, mass)
        for k, s in enumerate(sizes[1:]):
            child = Node(f"{name}_b{k + 1}", pivot=(0, 0, 0), shape=Shape("box", s, offset=offset, stretch=stretch))
            node.add(child)
            self.bake_box(child, mass)
        node.mass = mass
        return node

    def slabs(self, parent, name, pivot, layers, rot=QI, p=3.0, material=None, center_y=None, notch=0.0, half=None):
        """A mass stacked from horizontal slabs (a dome, a bell, a lozenge): layers = [(y0, y1, w, d), ...] in the
        node frame (y up). notch > 0 cuts each layer's vertical corners (two boxes per layer, the notch a fraction
        of the width), so the plan is rounder. The first box is the node's own shape; the rest are children
        <name>_s2, ... The envelope spans all layers (or `half`)."""
        ys = [v for lay in layers for v in lay[:2]]
        y_lo, y_hi = min(ys), max(ys)
        wmax = max(lay[2] for lay in layers)
        dmax = max(lay[3] for lay in layers)
        cy = (y_lo + y_hi) / 2 if center_y is None else center_y
        boxes = []
        for lay in layers:
            y0, y1, w, d = lay[:4]
            nt = lay[4] if len(lay) > 4 else notch          # a layer may override the notch (0: one box)
            n = int(round(w * nt)) if nt else 0
            if n and w - 2 * n > 0 and d - 2 * n > 0:
                boxes.append(((w, y1 - y0, d - 2 * n), (y0 + y1) / 2))
                boxes.append(((w - 2 * n, y1 - y0, d), (y0 + y1) / 2))
            else:
                boxes.append(((w, y1 - y0, d), (y0 + y1) / 2))
        node = None
        mass = None
        for k, (size, yc) in enumerate(boxes):
            shp = Shape("box", size, offset=(0, yc, 0))
            if k == 0:
                node = Node(name, pivot=pivot, rot=rot, shape=shp)
                parent.add(node)
                hf = half or (wmax / 2, (y_hi - y_lo) / 2, dmax / 2)
                mass = self.mass(name, node, (0, cy, 0), hf, p, material)
                self.bake_box(node, mass)
            else:
                child = Node(f"{name}_s{k + 1}", pivot=(0, 0, 0), shape=shp)
                node.add(child)
                self.bake_box(child, mass)
        node.mass = mass
        return node

    # ---------------------------------------------------------------- baking
    def finalize(self, roots):
        """Compute bind-pose world matrices (call after the tree is complete, before pack_atlas)."""
        mats = {}

        def visit(n, Mp):
            M = Mp @ mat_t(n.pivot) @ mat_r(n.rot)
            mats[id(n)] = M
            for c in n.children:
                visit(c, M)

        for r in roots:
            visit(r, np.eye(4))
        self._mats = mats
        for m in self.masses:
            m.M = mats[id(m.node)].astype(np.float32)
            m.inv = np.linalg.inv(m.M).astype(np.float32)
        self._glow_world = [((mats[id(n)] @ np.r_[p, 1.0])[:3].astype(np.float32), c, r, s) for (n, p, c, r, s) in self.glows]

    def world(self, node):
        return self._mats[id(node)]

    def face_points(self, node, face, w, h):
        s = node.shape
        F = self.world(node) @ mat_t(s.offset) @ mat_s(s.stretch)
        nrm, corners = B._BOX_FACES[face]
        c = np.array(corners, np.float32) * (np.array(s.size, np.float32) / 2)
        bl, br, tr, tl = c
        u = ((np.arange(w) + 0.5) / w).astype(np.float32)
        v = ((np.arange(h) + 0.5) / h).astype(np.float32)
        P = tl[None, None, :] + u[None, :, None] * (tr - tl)[None, None, :] + v[:, None, None] * (bl - tl)[None, None, :]
        Pw = P @ F[:3, :3].T.astype(np.float32) + F[:3, 3].astype(np.float32)
        nw = F[:3, :3] @ (np.array(nrm, np.float64) / np.array(s.stretch, np.float64))
        nw = (nw / np.linalg.norm(nw)).astype(np.float32)
        return Pw, nw

    def light(self, n):
        """The engine-like light for a normal (used as smooth/flat ratio)."""
        return self.amb + self.dif * np.clip(n @ self.L, 0, None)

    def occlusion(self, mass, P):
        """Contact shadow from the other masses (1 = open, lower = tucked against another part)."""
        occ = np.ones(P.shape[:2], np.float32)
        if mass.receive_ao and self.ao > 0:
            for o in self.masses:
                if o is mass or not o.cast_ao:
                    continue
                d = o.sdf(P)
                s = np.clip(1 - d / self.ao_range, 0, 1) ** 2
                occ *= 1 - self.ao * s
        return occ

    def _paint(self, node, mass, face, w, h, frame=None):
        P, nf = self.face_points(node, face, w, h)
        ns = mass.smooth_normal(P)
        l = mass.coords(P)
        occ = self.occlusion(mass, P)
        ndl = ns @ self.L
        # painter's light value 0..1: half-lambert form light, the top spotlight, contact shadow
        lum = (0.5 + 0.5 * ndl) * (1 + self.spot * np.clip(l[..., 1], -1, 1)) * occ
        ctx = Ctx(P=P, nf=nf, ns=ns, l=l, face=face, w=w, h=h, mass=mass, node=node, sc=self, frame=frame,
                  edge=1.0 - np.clip(ns @ nf, 0, 1), occ=occ, ndl=ndl, lum=np.clip(lum, 0, 1))
        res = mass.material(ctx)
        rgb, alpha = res[0], res[1]
        emis = res[2] if len(res) > 2 else None          # texels that make their own light (keep them unshaded)
        rgb = np.asarray(rgb, np.float32)
        if getattr(mass.material, "lit", False):
            # v3 materials shade themselves through hue-shifted ramps (ctx.lum); only the inner glow is added here
            for gp, gc, gr, gs in self._glow_world:
                d = np.linalg.norm(P - gp, axis=-1)
                g = gs * np.exp(-(d / gr) ** 2)
                if emis is not None:
                    g = g * (1 - np.clip(np.asarray(emis, np.float32), 0, 1))
                rgb = rgb * (1 - g[..., None]) + gc * g[..., None]
            if self.noise_amp:
                rgb = rgb + (self.noise(P) * self.noise_amp + self.noise2(P) * self.noise_amp * 0.8)[..., None]
            return rgba(rgb, alpha)
        unlit = rgb.copy()
        # glow scattered from inside (before light: the jelly is lit from within as well as from above)
        for gp, gc, gr, gs in self._glow_world:
            d = np.linalg.norm(P - gp, axis=-1)
            g = gs * np.exp(-(d / gr) ** 2)
            rgb = rgb * (1 - g[..., None]) + gc * g[..., None]
        # form light from the smooth normal, relative to what the engine itself will apply to this face
        Ls = self.light(ns)
        if self.engine == "flat":
            ratio = Ls / self.flat_ref
        else:
            ratio = Ls / max(1e-3, float(self.light(nf[None])[0]))
        ratio = ratio * (1 + self.spot * np.clip(l[..., 1], -1, 1))
        ratio = 1 + self.strength * mass.light_amt * (ratio - 1)
        # contact shadow from other masses
        if mass.receive_ao and self.ao > 0:
            occ = np.ones(P.shape[:2], np.float32)
            for o in self.masses:
                if o is mass or not o.cast_ao:
                    continue
                d = o.sdf(P)
                s = np.clip(1 - d / self.ao_range, 0, 1) ** 2
                occ *= 1 - self.ao * s
            ratio = ratio * occ
        rgb = rgb * ratio[..., None]
        # shadows lean cool instead of grey
        dark = np.clip((1 - ratio) / 0.35, 0, 1)[..., None] * self.tint_amt
        rgb = rgb * (1 - dark) + rgb * self.shadow_tint * dark
        if emis is not None:
            e = np.clip(np.asarray(emis, np.float32), 0, 1)[..., None]
            rgb = rgb * (1 - e) + unlit * e
        # hand-painted wobble: fine + broad value noise in world space
        if self.noise_amp:
            rgb = rgb + (self.noise(P) * self.noise_amp + self.noise2(P) * self.noise_amp * 0.8)[..., None]
        return rgba(rgb, alpha)


# ====================================================================== materials
def highlight_point(mass, H):
    """Where on a mass's envelope the smooth normal looks most like H (cached): the spot a gloss highlight sits on."""
    key = tuple(np.round(H, 3))
    cache = mass.__dict__.setdefault("_hl", {})
    if key not in cache:
        rng = np.random.default_rng(0)
        u = rng.normal(size=(4000, 3)).astype(np.float32)
        l = u / (np.sum(np.abs(u) ** mass.p, axis=1, keepdims=True) ** (1 / mass.p))
        loc = mass.center + l * mass.half
        world = loc @ mass.M[:3, :3].T + mass.M[:3, 3]
        n = mass.smooth_normal(world)
        cache[key] = world[int(np.argmax(n @ H))]
    return cache[key]


def gel_material(P, top="gel_hi", mid="gel_mid", low="gel_lo", rim="rim", belly=None, gloss="spec", gloss_dir=(-0.35, 0.8, 0.5),
                 gloss_cut=(0.955, 0.985), gloss_mode="spot", spot_size=(0.13, 0.26), rim_amt=0.15, belly_amt=0.65,
                 bubbles=6, bubble_seed=0, spots=(), spot_col="spot", spot_amt=0.5, decorate=None):
    """A gummy jelly: a top-light ramp, a lighter belly where the surface faces down, slightly lighter rims where
    the gel thins, a crisp glossy highlight band, a few bubbles near the surface, optional spots (local centre,
    radius). decorate(ctx, rgb) -> rgb paints features (mouth, markings) in the mass's normalized coordinates."""
    H = np.array(gloss_dir, np.float32)
    H /= np.linalg.norm(H)
    rng = np.random.default_rng(bubble_seed)
    bub = rng.uniform(-0.8, 0.8, (bubbles, 3)).astype(np.float32)

    def mat(ctx):
        l = ctx.l
        y = l[..., 1]
        rgb = ramp([(-1.0, P[low]), (0.0, P[mid]), (1.0, P[top])], y)
        if belly is not None:
            b = smooth(-0.25, -0.75, ctx.ns[..., 1])
            rgb = mix(rgb, P[belly], b * belly_amt)
        if rim_amt:
            r = smooth(0.04, 0.32, ctx.edge)
            rgb = mix(rgb, P[rim], r * rim_amt)
        if gloss_mode == "band":
            hd = ctx.ns @ H
            rgb = np.where((hd > gloss_cut[0])[..., None], mix(rgb, P[gloss], 0.4), rgb)
            rgb = np.where((hd > gloss_cut[1])[..., None], mix(rgb, P[gloss], 0.8), rgb)
        elif gloss_mode == "spot":
            hp = highlight_point(ctx.mass, H)
            d = np.linalg.norm(ctx.P - hp, axis=-1)
            mh = float(min(ctx.mass.half))
            r1, r2 = max(0.6, spot_size[0] * mh), max(1.1, spot_size[1] * mh)
            rgb = np.where((d < r2)[..., None], mix(rgb, P[gloss], 0.35), rgb)
            rgb = np.where((d < r1)[..., None], mix(rgb, P[gloss], 0.85), rgb)
        for (c, rad) in spots:
            d = np.linalg.norm((l - np.array(c, np.float32)), axis=-1)
            rgb = np.where((d < rad)[..., None], mix(rgb, P[spot_col], spot_amt), rgb)
        if bubbles:
            for b in bub:
                d = np.linalg.norm((l - b) * ctx.mass.half, axis=-1)
                rgb = np.where((d < 0.62)[..., None], mix(rgb, P[gloss], 0.45), rgb)
        if decorate is not None:
            for dec in (decorate if isinstance(decorate, (list, tuple)) else (decorate,)):
                rgb = dec(ctx, rgb)
        return rgb, None

    return mat


def capsule(a, b, r):
    return ("cap", np.array(a, np.float32), np.array(b, np.float32), float(r))


def blob(c, half):
    return ("ell", np.array(c, np.float32), np.array(half, np.float32))


def art_decal(P, rows, keys, axis=0, u_range=(-8, 8), v_range=(-4, 5), amt=0.65, outline=None, outline_amt=0.35,
              faces_sign=(1, -1), fade_other=0.0, mirror_u=False):
    """Paint pixel art onto a mass's faces that look along `axis` (0 = the ±X sides), in the mass node's local
    units: the art spans u_range along the next axis (z for x, x for z...) and v_range up y, column 0 at the high
    end of u (the front, so a head drawn on the left faces +Z on both sides). One art pixel per unit; `outline`
    rings it in a darker colour. Other faces get the art at `fade_other` strength (0 = only the chosen sides)."""
    art = np.array([[c for c in r.ljust(max(len(x) for x in rows), ".")] for r in rows])
    hgt, wid = art.shape
    on = art != "."
    ring = np.zeros_like(on)
    if outline:
        pad = np.pad(on, 1)
        dil = pad[1:-1, 1:-1] | pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        ring = dil & ~on
    cols = np.zeros((hgt, wid, 3), np.float32)
    for ch, key in keys.items():
        cols[art == ch] = P[key]
    u_ax = {0: 2, 1: 0, 2: 0}[axis]

    def deco(ctx, rgb):
        m = ctx.mass
        pl = m.local(ctx.P)
        nl = m.inv[:3, :3] @ ctx.nf
        ax = int(np.argmax(np.abs(nl)))
        if ax != axis or (1 if nl[ax] > 0 else -1) not in faces_sign:
            if not fade_other:
                return rgb
            k_face = fade_other
        else:
            k_face = 1.0
        if mirror_u:
            u = (pl[..., u_ax] - u_range[0]) / (u_range[1] - u_range[0]) * wid
        else:
            u = (u_range[1] - pl[..., u_ax]) / (u_range[1] - u_range[0]) * wid
        v = (v_range[1] - pl[..., 1]) / (v_range[1] - v_range[0]) * hgt
        ci, ri = np.floor(u).astype(int), np.floor(v).astype(int)
        inside = (ci >= 0) & (ci < wid) & (ri >= 0) & (ri < hgt)
        ci, ri = np.clip(ci, 0, wid - 1), np.clip(ri, 0, hgt - 1)
        hit = inside & on[ri, ci]
        out = rgb
        if outline:
            rh = inside & ring[ri, ci]
            out = np.where(rh[..., None], mix(out, P[outline], outline_amt * k_face), out)
        return np.where(hit[..., None], mix(out, cols[ri, ci], amt * k_face), out)

    return deco


def xray(P, parts, col="skel", amt=0.55, halo=0.22, soft=0.9, fade=7.0, halo_col=None):
    """Paint things inside the jelly as seen through it: each part (capsule / blob, in the mass node's local units)
    is projected along the face's axis; nearer parts are crisper and darker (depth fade), with a soft halo."""

    def deco(ctx, rgb):
        m = ctx.mass
        pl = m.local(ctx.P)
        nl = m.inv[:3, :3] @ ctx.nf
        ax = int(np.argmax(np.abs(nl)))
        keep = [k for k in range(3) if k != ax]
        out = rgb
        best = np.full(pl.shape[:2], np.inf, np.float32)
        depth = np.zeros(pl.shape[:2], np.float32)
        for part in parts:
            if part[0] == "cap":
                _, a, b, r = part
                a2, b2 = a[keep], b[keep]
                q = pl[..., keep]
                ab = b2 - a2
                t = np.clip(((q - a2) @ ab) / max(1e-6, float(ab @ ab)), 0, 1)
                closest = a2 + t[..., None] * ab
                d = np.linalg.norm(q - closest, axis=-1) - r
                za = a[ax] + t * (b[ax] - a[ax])
            else:
                _, c, hf = part
                q = (pl[..., keep] - c[keep]) / hf[keep]
                d = (np.linalg.norm(q, axis=-1) - 1) * float(min(hf[keep]))
                za = np.full(d.shape, c[ax], np.float32)
            dep = np.abs(pl[..., ax] - za)
            better = d < best
            best = np.where(better, d, best)
            depth = np.where(better, dep, depth)
        f = np.exp(-depth / fade)
        core = (best < 0) * amt * f
        hal = ((best >= 0) & (best < soft)) * halo * f
        out = mix(out, P[halo_col or col], hal)
        return mix(out, P[col], core)

    return deco


def flat_material(P, col, low=None, top=None):
    """A plain ramp material (inner parts, legs, bones)."""

    def mat(ctx):
        y = ctx.l[..., 1]
        a = P[low] if low else P[col] * 0.85
        b = P[top] if top else P[col] * 1.08
        return ramp([(-1.0, a), (1.0, b)], y), None

    return mat


# ====================================================================== 2D painters (thin parts)
def _edge_mask(a):
    return a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))


def fan_fin(P, face, w, h, root=(0.0, 0.0), a0=0.0, a1=90.0, rays=5, reach=None, scallop=0.3,
            base="fin_lo", tip="fin_hi", ray="fin_ray", edge="fin_edge", ray_w=0.85, seed=0, frame=None):
    """A fan of rays from a root point (texel coords, y up from the bottom row), drawn the way vanilla fins are:
    bright ray streaks that lighten toward pointed tips, darker membrane between them, an outline that dips between
    rays. reach(t) -> radius in texels along the fan (t 0..1 from a0 to a1)."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = j + 0.5, (h - 1 - i) + 0.5
    dx, dy = x - root[0], y - root[1]
    th = np.degrees(np.arctan2(dy, dx))
    t = (th - a0) / (a1 - a0)
    rho = np.hypot(dx, dy)
    if reach is None:
        R0 = max(w, h)

        def reach(tt):
            return R0 * (0.75 + 0.25 * np.clip(np.sin(np.pi * np.clip(tt, 0, 1)), 0, 1))
    k = t * rays
    fr = k - np.floor(k)                                 # 0.5 = the centre of a ray
    between = 0.5 + 0.5 * np.cos(2 * np.pi * fr)         # 0 on a ray centre, 1 midway between two rays
    R = reach(t) * (1 - scallop * between ** 1.5)
    a = (rho <= R) & (t >= 0) & (t <= 1)
    u = np.clip(rho / np.maximum(R, 1e-3), 0, 1)
    cell_px = np.maximum(rho * math.radians(abs(a1 - a0)) / rays, 1e-3)
    on_ray = (np.abs(fr - 0.5) * cell_px < ray_w) | (rho < 1.6)
    membrane = mix(P[base], P[ray], 0.25 + 0.35 * u)
    streak = mix(P[ray], P[tip], np.clip(u * 1.15 - 0.1, 0, 1))
    rgb = np.where(on_ray[..., None], streak, membrane)
    rng = np.random.default_rng(seed)
    rgb = rgb + rng.uniform(-2, 2, (h, w, 1))
    return rgba(rgb, a.astype(np.float32))


def paddle_fin(P, face, w, h, lean=0.0, rays=3, root_w=0.35, tip_round=0.6, base="fin_lo", mid="fin_ray", tip="fin_hi",
               line="fin_lo", edge="fin_edge", fringe=False, seed=0, frame=None):
    """A rounded jelly paddle (root at the bottom centre, growing up): narrow at the root, round at the tip, leaning
    sideways by `lean` (texels per row, + = right). A few darker ray lines run from the root toward the tip;
    one-texel light edge on the upper half. Reads as a soft fin at any size from 4x6 up."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    y = (h - 1 - i) + 0.5
    v = np.clip(y / h, 0, 1)
    cx = w / 2 + lean * (y - h * 0.15)
    x = j + 0.5 - cx
    hw = (w / 2) * (root_w + (1 - root_w) * np.clip(np.sin(np.pi * np.clip(0.5 * v / tip_round, 0, 0.5)), 0, 1))
    tipcut = v > 1 - 0.32 * (np.abs(x) / np.maximum(hw, 1e-3)) ** 2   # round the tip
    a = (np.abs(x) <= hw) & ~tipcut
    if fringe:   # a fluffy edge: every other row loses its outermost texel on the upper part
        inner_a = np.abs(x) <= hw - 1.0
        a = a & (inner_a | ((i.astype(int) % 2) == 0) | (v < 0.3))
    u = np.clip(v, 0, 1)
    rgb = ramp([(0.0, P[base]), (0.45, P[mid]), (1.0, P[tip])], u)
    if rays:
        xn = x / np.maximum(hw, 1e-3)
        for k in range(rays):
            c = -0.55 + 1.1 * k / max(1, rays - 1) if rays > 1 else 0.0
            ln = (np.abs(xn - c * np.clip(v * 1.4, 0, 1)) * hw < 0.5) & (v > 0.15) & (v < 0.85)
            rgb = np.where(ln[..., None], mix(rgb, P[line], 0.5), rgb)
    inner = np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1)
    rim = a & ~inner & (v > 0.45)
    rgb = np.where(rim[..., None], mix(rgb, P[edge], 0.75), rgb)
    rng = np.random.default_rng(seed)
    rgb = rgb + rng.uniform(-2, 2, (h, w, 1))
    return rgba(rgb, a.astype(np.float32))


def leaf_fin(P, face, w, h, profile=None, root_y=0.0, rays=7, slant=0.35, base="fin_lo", tip="fin_hi", ray="fin_ray",
             edge="fin_edge", wave=0.0, both=False, ray_w=0.8, style="lines", seed=0, frame=None):
    """A membrane along an edge (dorsal crest, tail paddle): profile(s) -> height in texels at s in 0..1 along the
    width (left to right). both=True mirrors it about root_y (a fin above and below a tail running through the
    middle). Bright ray streaks lean back by `slant` and lighten toward the edge; darker membrane between."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = j + 0.5, (h - 1 - i) + 0.5
    s = x / w
    if profile is None:
        def profile(ss):
            return h * np.clip(np.sin(np.pi * np.clip(ss, 0, 1)), 0, 1) ** 0.7
    hh = profile(s) * (1 + wave * np.sin(s * np.pi * 6 + seed))
    yy = (y - root_y)
    if both:
        yy = np.abs(yy)
    xs = x - slant * yy
    period = w / max(1, rays)
    fr = (xs / period) - np.floor(xs / period)
    between = 0.5 + 0.5 * np.cos(2 * np.pi * fr)
    hh2 = hh * (1 - 0.12 * between)
    a = (yy >= 0) & (yy <= hh2)
    u = np.clip(yy / np.maximum(hh2, 1e-3), 0, 1)
    if style == "streak":
        on_ray = np.abs(fr - 0.5) * period < ray_w
        membrane = mix(P[base], P[ray], 0.25 + 0.35 * u)
        streak = mix(P[ray], P[tip], np.clip(u * 1.15 - 0.1, 0, 1))
        rgb = np.where(on_ray[..., None], streak, membrane)
    else:   # jelly: a soft ramp, thin darker ray lines, a light rim
        rgb = ramp([(0.0, P[base]), (0.45, P[ray]), (1.0, P[tip])], u)
        ln = (np.abs(fr - 0.5) * period < 0.5) & (u > 0.18) & (u < 0.82)
        rgb = np.where(ln[..., None], mix(rgb, P[base], 0.5), rgb)
        inner = np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1)
        rim = a & ~inner & (u > 0.45)
        rgb = np.where(rim[..., None], mix(rgb, P[edge], 0.75), rgb)
    rng = np.random.default_rng(seed)
    rgb = rgb + rng.uniform(-2, 2, (h, w, 1))
    return rgba(rgb, a.astype(np.float32))


def feather(P, face, w, h, stalk="gill_lo", frond="gill_hi", tip="gill_tip", fronds=4, seed=0, frame=None):
    """An axolotl gill: a stalk up the middle with fronds angled up on both sides, rounded tip (root at bottom)."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = j + 0.5 - w / 2, (h - 1 - i) + 0.5
    v = y / h
    half = (w / 2) * (0.35 + 0.65 * np.clip(np.sin(np.pi * np.clip(v * 0.95 + 0.05, 0, 1)), 0, 1) ** 0.6)
    stalk_m = np.abs(x) < max(0.6, w * 0.12)
    # fronds: diagonal stripes rising outward
    k = (y - np.abs(x) * 0.9) / max(1.0, h / (fronds * 1.6))
    fr = k - np.floor(k)
    frond_m = (np.abs(x) <= half) & (fr < 0.55) & (v > 0.12)
    a = stalk_m | frond_m
    a &= (v < 0.98)
    rgb = mix(P[stalk], P[frond], np.clip(np.abs(x) / max(1e-3, w / 2), 0, 1) * 0.6 + v * 0.4)
    rgb = np.where(stalk_m[..., None], P[stalk] * 0.9, rgb)
    rgb = np.where((v > 0.8)[..., None] & a[..., None], mix(rgb, P[tip], 0.6), rgb)
    rng = np.random.default_rng(seed)
    rgb = rgb + rng.uniform(-3, 3, (h, w, 1))
    return rgba(rgb, a.astype(np.float32))


def frill(P, face, w, h, stalk="gill_lo", body="gill_mid", tip="gill_tip", strands=0.38, angle=35.0, seed=0, frame=None):
    """A feathery gill plume (root at the bottom centre): a rounded paddle whose outer part is combed into fine
    strands angled up and outward, a darker stalk up the middle, colour from the root to light tips."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = j + 0.5 - w / 2, (h - 1 - i) + 0.5
    v = np.clip(y / h, 0, 1)
    hw = (w / 2) * (0.3 + 0.7 * np.clip(np.sin(np.pi * np.clip(v * 0.85 + 0.12, 0, 1)), 0, 1) ** 0.7)
    inside = (np.abs(x) <= hw) & (v < 0.99)
    ax = np.abs(x) / np.maximum(hw, 1e-3)
    outer = (ax > 0.42) | (v > 0.78)
    ang = math.radians(angle)
    k = (np.abs(x) * math.sin(ang) - y * math.cos(ang)) / 1.6
    combed = (k - np.floor(k)) < (1 - strands)
    a = inside & (~outer | combed)
    t = np.clip(0.55 * v + 0.45 * ax, 0, 1)
    rgb = ramp([(0.0, P[stalk]), (0.45, P[body]), (1.0, P[tip])], t)
    stalk_m = (np.abs(x) < 0.75) & (v < 0.85)
    rgb = np.where(stalk_m[..., None], mix(rgb, P[stalk], 0.7), rgb)
    rng = np.random.default_rng(seed)
    rgb = rgb + rng.uniform(-3, 3, (h, w, 1))
    return rgba(rgb, a.astype(np.float32))


def round_eye(P, face, w, h, iris="eye", iris_dk="eye_dk", pupil="pupil", hi="eye_hi", ring="eye_ring", look=(0.12, 0.0),
              pupil_shape="round", seed=0, frame=None):
    """A round eye (alpha-cut circle): an iris lighter at the bottom (light through it), a dark ring, a pupil set
    toward the front (`look`, fraction of the radius), a 2-texel highlight up-front. Mirror the quad for the other side."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    dx, dy = (j + 0.5 - cx) / (w / 2), (i + 0.5 - cy) / (h / 2)
    d = np.hypot(dx, dy)
    a = d <= 1.0 + 0.5 / max(w, h)
    rgb = mix(P[iris_dk], P[iris], np.clip(0.5 + 0.6 * dy, 0, 1))
    rgb = np.where((d > 0.78)[..., None], P[ring], rgb)
    px, py = look
    if pupil_shape == "slit":
        pm = (np.abs(dx - px) < 0.2) & (np.abs(dy - py) < 0.62)
    else:
        pm = np.hypot((dx - px) / 0.48, (dy - py) / 0.52) <= 1.0
    rgb = np.where(pm[..., None], P[pupil], rgb)
    # highlight: the texel(s) up and toward the front
    hx, hy = int(round(cx + (px + 0.25) * w / 2 - 1)), int(round(cy - 0.45 * h / 2 - 1))
    hx, hy = int(np.clip(hx, 0, w - 2)), int(np.clip(hy, 0, h - 2))
    rgb[hy:hy + 2, hx:hx + 2] = P[hi] if w >= 6 else rgb[hy:hy + 2, hx:hx + 2]
    if w < 6:
        rgb[hy, hx] = P[hi]
    return rgba(rgb, a.astype(np.float32))


def seed_decal(P, face, w, h, core="seed_core", glow="glow", halo="glow_dk", frame=None, seed=0):
    """The family tell: a small diamond seed with a dithered halo (fullbright). Frames: 0/2 pulse, 1 rest."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (j + 0.5 - w / 2) / (w / 2), (i + 0.5 - h / 2) / (h / 2)
    dia = np.abs(dx) + np.abs(dy)
    pulse = frame in (0, 2)
    r_core = 0.42 if pulse else 0.34
    r_seed = 0.72 if pulse else 0.62
    r_halo = 1.0
    core_m = dia <= r_core
    seed_m = dia <= r_seed
    circ = np.hypot(dx, dy)
    dither = ((i + j) % 2 == 0)
    halo_m = (circ <= r_halo) & ~seed_m & dither
    a = seed_m | halo_m
    rgb = np.where(core_m[..., None], P[core], np.where(seed_m[..., None], P[glow], P[halo]))
    return rgba(rgb, a.astype(np.float32))


# ====================================================================== node helpers
def quad(name, pivot, w, h, painter, rot=QI, offset=(0, 0, 0), shading="flat", frames=1, stretch=(1, 1, 1)):
    return Node(name, pivot=pivot, rot=rot, shape=Shape("quad", (w, h, 0), offset=offset, double_sided=True,
                                                        transparent=True, painter=painter, shading=shading,
                                                        frames=frames, stretch=stretch))


def thicken(node, depth=1, rim=0.8):
    """A painted quad fin given thickness (bible: fins with depth, Angel: flat fins "feel like 1 by 1 pixel"): the
    node's quad becomes a box `depth` units thick, centred on the quad's plane. Every texel of every face is sampled
    from where it lies on the quad's own painting, so both broad faces carry the fin as it was drawn (the back one
    mirrored as it should be) and its cutout outline; the rim faces take the colour and cut of the nearest edge texel,
    a little darker (`rim`). Returns the node."""
    sh = node.shape
    assert sh is not None and sh.kind == "quad", node.name
    w, h = int(sh.size[0]), int(sh.size[1])
    paint2d, frames = sh.painter, sh.frames
    tl = np.array((-w / 2.0, h / 2.0, 0.0), np.float32)
    eu = np.array((float(w), 0.0, 0.0), np.float32)
    ev = np.array((0.0, -float(h), 0.0), np.float32)
    cache = {}

    def src(frame):
        if frame not in cache:
            cache[frame] = paint2d("front", w, h, frame) if frames > 1 else paint2d("front", w, h)
        return cache[frame]

    def paint(face, fw, fh, frame=None):
        img = src(frame)
        _, corners = B._BOX_FACES[face]
        c = np.array(corners, np.float32) * (np.array((w, h, depth), np.float32) / 2)
        fbl, _, ftr, ftl = c[0], c[1], c[2], c[3]
        u = ((np.arange(fw) + 0.5) / fw).astype(np.float32)
        v = ((np.arange(fh) + 0.5) / fh).astype(np.float32)
        Pp = ftl[None, None, :] + u[None, :, None] * (ftr - ftl)[None, None, :] + v[:, None, None] * (fbl - ftl)[None, None, :]
        uu = ((Pp - tl) @ eu) / float(eu @ eu)
        vv = ((Pp - tl) @ ev) / float(ev @ ev)
        jj = np.clip((uu * w).astype(int), 0, w - 1)
        ii = np.clip((vv * h).astype(int), 0, h - 1)
        out = img[ii, jj].copy()
        if face not in ("front", "back"):
            out[..., :3] = (out[..., :3].astype(np.float32) * rim).astype(out.dtype)
        return out

    node.shape = Shape("box", (w, h, depth), offset=sh.offset, stretch=sh.stretch, painter=paint, shading=sh.shading,
                       transparent=True, frames=frames)
    return node


def face_x(side):
    """Rotation that turns a +Z quad to face +X (side=1) or -X (side=-1)."""
    return q_axis("y", 90 * side)


def euler(x=0.0, y=0.0, z=0.0):
    return B.q_euler(x, y, z)


def mass_nodes(node):
    """Names of every box of a mass node (stretch them together)."""
    names = [node.name]
    for c in node.children:
        if c.name.startswith(node.name + "_b") or c.name.startswith(node.name + "_s"):
            names.append(c.name)
    return names


def wobble(anim, node, frame, sy, sx=None, riders=True):
    """Squash and stretch a whole mass (volume-preserving unless sx is given). Everything attached to it (eyes,
    decals, fins, limbs: the node's other children) rides the moving surface: each child is moved by
    (scale - 1) x its offset from the mass centre, so nothing sinks into the body or floats off it."""
    if sx is None:
        sx = 1 / math.sqrt(sy)
    own = set(mass_nodes(node))
    for n in own:
        anim.stretch(n, frame, (sx, sy, sx))
    if riders:
        c = np.array(node.shape.offset, float)
        sc = np.array([sx, sy, sx], float)
        for ch in node.children:
            if ch.name in own:
                continue
            d = (sc - 1.0) * (np.array(ch.pivot, float) - c)
            tr = anim._tr(ch.name)
            keys = [k for k in tr["position"] if k[0] == int(frame)]
            if keys:          # already has a position key at this frame: add to it
                t, v, sm = keys[0]
                tr["position"].remove(keys[0])
                anim.pos(ch.name, frame, tuple(float(a + b) for a, b in zip(v, d)), sm)
            else:
                anim.pos(ch.name, frame, tuple(float(x) for x in d))


# ====================================================================== hand-drawn pixel parts
def pix(rows, keys, P, frame=None):
    """Pixel art from strings: each character maps (through `keys`) to a palette key; '.' is transparent.
    rows[0] is the top row of the texture. Returns RGBA uint8 (h, w, 4)."""
    h, w = len(rows), max(len(r) for r in rows)
    rgb = np.zeros((h, w, 3), np.float32)
    a = np.zeros((h, w), np.float32)
    for i, r in enumerate(rows):
        for j, ch in enumerate(r):
            if ch == "." or ch == " ":
                continue
            rgb[i, j] = P[keys[ch]]
            a[i, j] = 1.0
    return rgba(rgb, a)


def pix_painter(rows, keys, P, flip=False):
    """A painter that returns fixed pixel art (checks the requested size matches the drawing)."""
    art = pix(rows, keys, P)
    if flip:
        art = art[:, ::-1].copy()

    def paint(face, w, h, frame=None):
        assert (h, w) == art.shape[:2], f"pixel art is {art.shape[1]}x{art.shape[0]}, face wants {w}x{h}"
        return art

    return paint


def pix_frames(frames_rows, keys, P):
    """A flipbook painter: frames_rows[k] is the art for frame k."""
    arts = [pix(r, keys, P) for r in frames_rows]

    def paint(face, w, h, frame=None):
        art = arts[frame if frame is not None else 1]
        assert (h, w) == art.shape[:2]
        return art

    return paint
