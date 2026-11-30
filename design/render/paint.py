# Copied on 2026-11-30 from fragment-fishing, fishlab/paint.py, unchanged (sculpt.py and mat3.py use its helpers).
"""Procedural pixel-art painters for the leviathan texture (all return RGBA uint8 arrays of shape (h, w, 4))."""
import numpy as np


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


P = {
    "deep": hexc("0f3f45"), "dark": hexc("1a5c60"), "mid": hexc("26857f"), "light": hexc("3fb3a2"),
    "aqua": hexc("6fd6c2"), "pale": hexc("b6efe0"), "mint": hexc("e2fbf3"), "outline": hexc("0a2b30"),
    "gold": hexc("f0bd2e"), "gold_dk": hexc("a9781a"), "gold_lt": hexc("ffe27a"),
    "eye": hexc("ffe24a"), "pupil": hexc("2a1d00"), "mouth": hexc("123138"), "gum": hexc("2c5f63"),
    "tooth": hexc("f3f1e4"), "tooth_sh": hexc("c9d6cf"), "claw": hexc("e9f4ee"),
}


def rgba(rgb, alpha=None):
    h, w = rgb.shape[:2]
    a = np.full((h, w, 1), 255, np.float32) if alpha is None else alpha[..., None].astype(np.float32) * 255
    return np.clip(np.concatenate([rgb, a], axis=2), 0, 255).astype(np.uint8)


def noise(h, w, seed, amp=6.0):
    rng = np.random.default_rng(seed)
    return rng.uniform(-amp, amp, (h, w, 1)).astype(np.float32)


def vgrad(h, w, top, bottom):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return np.broadcast_to(top * (1 - t) + bottom * t, (h, w, 3)).copy()


def scale_masks(h, w, along="u", toward=1, L=7, A=6):
    """Fish-scale tiling. Returns (rim, highlight, gap) boolean masks."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    s, t = (j, i) if along == "u" else (i, j)
    c = np.floor(s / L)
    shift = (c % 2) * (A / 2)
    ls = s - c * L
    lt = (t + shift) - np.floor((t + shift) / A) * A
    if toward < 0:
        ls = L - 1 - ls
    d = (ls / L) ** 2 + ((lt - A / 2 + 0.5) / (A / 2)) ** 2
    rim = (d > 0.62) & (d <= 1.0)
    gap = d > 1.0
    hi = (d < 0.35) & (lt < A / 2)
    return rim, hi, gap


def body(face, w, h, seed=0, thickness_hint=1.0):
    """Body segment along local +Z. Side faces: u runs along the body (right: head->tail, left: tail->head)."""
    if face in ("left", "right"):
        rgb = vgrad(h, w, P["dark"], P["light"])
        rim, hi, gap = scale_masks(h, w, "u", 1 if face == "right" else -1, L=8, A=7)
        rgb[gap] = rgb[gap] * 0.78
        rgb[rim] = rgb[rim] * 0.82 + P["deep"] * 0.18
        rgb[hi] = rgb[hi] * 0.8 + P["aqua"] * 0.2
        # pale belly edge on the lowest rows
        k = max(2, h // 7)
        rgb[-k:] = rgb[-k:] * 0.4 + P["pale"] * 0.6
        rgb[-1] = P["mid"]
        rgb[0] = P["deep"]
        rgb += noise(h, w, seed, 4)
        return rgba(rgb)
    if face == "top":
        rgb = np.broadcast_to(P["dark"], (h, w, 3)).copy()
        rim, hi, gap = scale_masks(h, w, "v", -1, L=8, A=7)
        rgb[gap] = rgb[gap] * 0.75
        rgb[rim] = rgb[rim] * 0.8 + P["deep"] * 0.2
        rgb[hi] = rgb[hi] * 0.85 + P["mid"] * 0.15
        c0, c1 = w // 2 - 2, w // 2 + 2
        rgb[:, c0:c1] = P["deep"]  # dorsal ridge line where the spikes sit
        rgb += noise(h, w, seed + 1, 4)
        return rgba(rgb)
    if face == "bottom":
        rgb = np.broadcast_to(P["pale"] * 0.55 + P["aqua"] * 0.45, (h, w, 3)).copy()
        rows = np.arange(h)
        rgb[(rows % 7) == 0] = P["light"]
        rgb[(rows % 7) == 1] = rgb[(rows % 7) == 1] * 0.9
        rgb[(rows % 7) == 3] = rgb[(rows % 7) == 3] * 0.8 + P["mint"] * 0.2
        rgb[:, :2] = P["light"]
        rgb[:, -2:] = P["light"]
        rgb += noise(h, w, seed + 2, 3)
        return rgba(rgb)
    rgb = vgrad(h, w, P["dark"], P["mid"])  # end caps (mostly hidden inside the neighbour segment)
    rgb[-max(2, h // 6):] = P["pale"]
    return rgba(rgb + noise(h, w, seed + 3, 3))


def band(face, w, h, seed=0):
    rgb = np.broadcast_to(P["gold"], (h, w, 3)).copy()
    if face in ("left", "right", "top", "bottom"):
        rgb[:, :1] = P["gold_dk"]
        rgb[:, -1:] = P["gold_dk"]
        rgb[:, 1:2] = P["gold_lt"]
        mid = w // 2
        rgb[::5, mid] = P["gold_dk"]  # rivets
    else:
        rgb[:1] = P["gold_lt"]
        rgb[-1:] = P["gold_dk"]
    return rgba(rgb + noise(h, w, seed, 5))


def head(face, w, h, seed=7):
    if face == "top":
        rgb = np.broadcast_to(P["dark"], (h, w, 3)).copy()
        rim, hi, gap = scale_masks(h, w, "v", -1, L=6, A=6)
        rgb[gap] = rgb[gap] * 0.78
        rgb[rim] = rgb[rim] * 0.82
        rgb[:, w // 2 - 3:w // 2 + 3] = P["deep"]
    elif face in ("left", "right"):
        rgb = vgrad(h, w, P["dark"], P["aqua"])
        rgb[-3:] = P["pale"]
        # gill slashes toward the back of the head
        back_cols = range(w - 9, w - 3, 3) if face == "right" else range(3, 9, 3)
        for c in back_cols:
            rgb[h // 3:h - 6, c] = P["deep"]
    elif face == "front":
        rgb = vgrad(h, w, P["dark"], P["mid"])
    elif face == "bottom":
        rgb = np.broadcast_to(P["pale"], (h, w, 3)).copy()
        rgb[(np.arange(h) % 6) == 0] = P["aqua"]
    else:
        rgb = vgrad(h, w, P["dark"], P["mid"])
    return rgba(rgb + noise(h, w, seed, 4))


def snout(face, w, h, seed=8):
    if face == "bottom":
        rgb = np.broadcast_to(P["mouth"], (h, w, 3)).copy()
        rgb[:, :2] = P["gum"]
        rgb[:, -2:] = P["gum"]
        return rgba(rgb + noise(h, w, seed, 3))
    if face == "top":
        rgb = np.broadcast_to(P["dark"], (h, w, 3)).copy()
        rgb[:, w // 2 - 1:w // 2 + 1] = P["deep"]
        rgb[(np.arange(h) % 5) == 0] = rgb[(np.arange(h) % 5) == 0] * 0.85
        return rgba(rgb + noise(h, w, seed, 4))
    rgb = vgrad(h, w, P["dark"], P["light"])
    rgb[-2:] = P["gum"]
    if face == "front":
        rgb[2:5, 4:7] = P["deep"]
        rgb[2:5, w - 7:w - 4] = P["deep"]
    return rgba(rgb + noise(h, w, seed + 1, 4))


def jaw(face, w, h, seed=9):
    if face == "top":  # inside of the mouth
        rgb = np.broadcast_to(P["mouth"], (h, w, 3)).copy()
        rgb[:, w // 2 - 2:w // 2 + 2] = P["gum"] * 0.8  # tongue groove
        rgb[:, :2] = P["gum"]
        rgb[:, -2:] = P["gum"]
        return rgba(rgb + noise(h, w, seed, 3))
    if face == "bottom":
        rgb = np.broadcast_to(P["pale"], (h, w, 3)).copy()
        rgb[(np.arange(h) % 6) == 0] = P["aqua"]
        return rgba(rgb + noise(h, w, seed, 3))
    rgb = vgrad(h, w, P["mid"], P["pale"])
    rgb[:2] = P["gum"]
    return rgba(rgb + noise(h, w, seed + 1, 4))


def eye(face, w, h, seed=0):
    rgb = np.broadcast_to(P["eye"], (h, w, 3)).copy()
    if face in ("left", "right"):
        c = w // 2
        rgb[1:h - 1, c:c + 1] = P["pupil"]
        rgb[0] = P["gold"]
    return rgba(rgb)


def dark_box(face, w, h, seed=0):
    rgb = vgrad(h, w, P["deep"], P["dark"])
    return rgba(rgb + noise(h, w, seed, 3))


def tri_alpha(h, w, tip_x=0.5, base=1.0):
    """Triangle with the base along the bottom row and the tip at (tip_x * w, top)."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    y = (h - 1 - i) / max(1, h - 1)  # 0 at bottom, 1 at top
    half = (1 - y) * base * w / 2
    cx = (w - 1) / 2 + (tip_x - 0.5) * w * y
    return np.abs(j - cx) <= half + 0.3


def spike(face, w, h, seed=0, base_col="pale", tip_col="mint", lean=0.62):
    a = tri_alpha(h, w, tip_x=lean)
    rgb = vgrad(h, w, P[tip_col], P[base_col])
    # darker outline on the triangle edge
    edge = a & ~(np.roll(a, 1, 1) & np.roll(a, -1, 1) & np.roll(a, 1, 0))
    rgb[edge] = P["light"]
    return rgba(rgb, a)


def teeth(face, w, h, seed=0, count=None, down=True):
    n = count or max(3, w // 6)
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    cell = w / n
    lx = (j % cell) / cell  # 0..1 inside each tooth cell
    y = i / max(1, h - 1) if down else (h - 1 - i) / max(1, h - 1)  # 0 at the gum, 1 at the tip
    a = np.abs(lx - 0.5) <= (1 - y) * 0.5
    rgb = np.broadcast_to(P["tooth"], (h, w, 3)).copy()
    rgb[lx > 0.5] = P["tooth_sh"]
    return rgba(rgb, a)


def crest(face, w, h, seed=0, spikes=4):
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.zeros((h, w), bool)
    tips = np.zeros((h, w), bool)
    for k in range(spikes):
        cx = (k + 0.5) * w / spikes
        lean = (k - (spikes - 1) / 2) * 1.2
        y = (h - 1 - i) / (h - 1)
        hk = 1.0 - 0.18 * abs(k - (spikes - 1) / 2)
        half = np.clip((hk - y) / hk, 0, 1) * (w / spikes) * 0.55
        m = (np.abs(j - (cx + lean * y * w / spikes)) <= half) & (y <= hk)
        a |= m
        tips |= m & (y > hk * 0.72)
    rgb = vgrad(h, w, P["dark"], P["deep"])
    rgb[tips] = P["gold"]
    return rgba(rgb, a)


def fin(face, w, h, seed=0):
    """Tail fluke: two lobes spreading from the root at the bottom center."""
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    y = (h - 1 - i) / (h - 1)          # 0 at root, 1 at the far edge
    x = (j - (w - 1) / 2) / (w / 2)    # -1..1
    lobe = np.abs(x) <= 0.25 + 0.75 * y
    notch = (y > 0.7) & (np.abs(x) < (y - 0.7) * 1.2)
    a = lobe & ~notch
    rgb = vgrad(h, w, P["aqua"], P["mid"])
    ribs = (np.round(x * 6) == x * 6) | (np.abs((x * 5) % 1) < 0.08)
    rgb[ribs & a] = P["dark"]
    edge = a & ~(np.roll(a, 1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))
    rgb[edge] = P["mint"]
    return rgba(rgb, a)


def claws(face, w, h, seed=0):
    i, j = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.zeros((h, w), bool)
    for k in range(3):
        cx = (k + 0.5) * w / 3
        y = i / (h - 1)  # 0 at the root (top), 1 at the tip
        half = (1 - y) * (w / 3) * 0.4
        a |= np.abs(j - cx - y * 2) <= half
    rgb = vgrad(h, w, P["claw"], P["pale"])
    return rgba(rgb, a)


def claw_box(face, w, h, seed=0):
    if face in ("left", "right", "top", "bottom"):
        rgb = np.broadcast_to(P["claw"], (h, w, 3)).copy()
        # darker toward the knuckle end (low z = row/col 0 depending on face); keep it simple
        rgb[..., :] = rgb * 0.95
        return rgba(rgb)
    return rgba(np.broadcast_to(P["pale"], (h, w, 3)).copy())


def swirl_stage(size=512, seed=3):
    """Whirlpool disc for presentation renders only (not part of the model)."""
    i, j = np.mgrid[0:size, 0:size].astype(np.float32)
    x = (j - size / 2) / (size / 2)
    y = (i - size / 2) / (size / 2)
    r = np.sqrt(x * x + y * y)
    th = np.arctan2(y, x)
    swirl = np.sin(th * 2 + r * 9.0)
    rgb = np.empty((size, size, 3), np.float32)
    rgb[:] = P["mid"]
    rgb[swirl > 0.55] = P["mint"]
    rgb[(swirl > 0.2) & (swirl <= 0.55)] = P["aqua"]
    rgb[swirl < -0.6] = P["dark"]
    rim = (r > 0.93) & (r <= 1.0)
    rgb[rim] = P["pale"]
    rgb += noise(size, size, seed, 5)
    return rgba(rgb, r <= 1.0)
