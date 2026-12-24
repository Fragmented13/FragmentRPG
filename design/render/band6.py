"""The ten of the band on a body of our own, in the proportions of the game's (Dec 24, 2026): to look at what they carry and wear, and to show it.

The body's boxes and joints are measured numbers (lane folk, Dec 22: tech notes, "The player's body, for clips of our own"); the boxes are painted by
us, the heads are the band's portraits (faces5.py). A held thing hangs from the hand and a worn piece from the middle of the bone it names, as the client
hangs them, so what sits right here sits right there. Nothing of this goes into the pack.

    s = fast3.Scene(); stand(s, "Quince", 3, at=(0, 0, 0), yaw=90)          with what gear6 gives a Mage in his third step
"""
import math

import numpy as np

import blocky as B
import faces5
import fast3 as F3
import sculpt as S
from blocky import Node, Shape, q_axis, q_mul
from bust3 import folds, mottle, shade_of

PF = faces5.P
# bone: (its parent, the joint in its own box, the joint in the parent's box, its size)
BONES = {
    "Pelvis": (None, (0, 0, 0), (0, 50.8, 0), (26, 12, 18)), "Belly": ("Pelvis", (0, -8, 0), (0, 4, 0), (26, 16, 18)), "Chest": ("Belly", (0, -11, -3), (0, 5, -3), (27, 22, 19)),
    "Head": ("Chest", (0, -20, -2), (0, 8, -1), (30, 28, 28)),
    "R-Arm": ("Chest", (2, 8, 0), (-14, 7, 0), (8, 20, 12)), "L-Arm": ("Chest", (-2, 8, 0), (14, 7, 0), (8, 20, 12)), "R-Forearm": ("R-Arm", (0, 8, -1), (0, -10, -1), (8, 16, 12)),
    "L-Forearm": ("L-Arm", (0, 8, -1), (0, -10, -1), (8, 16, 12)), "R-Hand": ("R-Forearm", (0, 5, 0), (0, -8, 0), (10, 12, 14)), "L-Hand": ("L-Forearm", (0, 5, 0), (0, -8, 0), (10, 12, 14)),
    "R-Thigh": ("Pelvis", (0, 11, 0), (-7.5, -1, 1), (10, 20, 12)), "L-Thigh": ("Pelvis", (0, 11, 0), (7.5, -1, 1), (10, 20, 12)), "R-Calf": ("R-Thigh", (0, 12, 2), (0, -10, 2), (10, 24, 12)),
    "L-Calf": ("L-Thigh", (0, 12, 2), (0, -10, 2), (10, 24, 12)), "R-Foot": ("R-Calf", (0, 3, -6), (0, -10, -4), (13, 8, 19)), "L-Foot": ("L-Calf", (0, 3, -6), (0, -10, -4), (13, 8, 19)),
}
HIGH = 121.0                                                    # texels from the ground to the top of the head
CLASS = {"Quince": "Mage", "Yarrow": "Mage", "Barnaby": "Warrior", "Hester": "Warrior", "Linnet": "Healer", "Cobb": "Healer", "Nell": "Tank", "Otto": "Tank", "Kit": "Ranger", "Amos": "Ranger"}
FIRST = {"Mage": "Quince", "Warrior": "Barnaby", "Healer": "Linnet", "Tank": "Nell", "Ranger": "Kit"}
SCALE = {"Quince": 1.0, "Yarrow": 1.01, "Barnaby": 1.12, "Hester": 1.02, "Linnet": 0.98, "Cobb": 1.02, "Nell": 1.06, "Otto": 1.07, "Kit": 0.99, "Amos": 1.03}
# what each wears every day (heroes.json's words): coat, sleeves, trousers, boots, hands (None: bare), the trim, and a skirt or a coat's tails (its colour, how far down)
CLOTHES = {
    "Quince": ("plum", "plum", "plum", "hide", None, "gold", ("plum", 30)), "Yarrow": ("night", "night", "cobalt", "black", None, "gold", ("cobalt", 30)),
    "Barnaby": ("green", "green", "black", "wine", "wine", "gold", None), "Hester": ("wine", "wine", "black", "black", None, "black", ("wine", 26)),
    "Linnet": ("white", "white", "white", "cream", None, "gold", ("white", 32)), "Cobb": ("hide", "white", "black", "hide", None, "cream", None),
    "Nell": ("steel", "steel", "steel", "steel", "steel", "yellow", ("steel", 12)), "Otto": ("cobalt", "cobalt", "cobalt", "steel", "steel", "steel", ("cobalt", 12)),
    "Kit": ("orange", "green", "hide", "hide", None, "hide", None), "Amos": ("coat", "coat", "green", "hide", None, "hide", ("coat", 28)),
}
METAL = ("steel", "cobalt")


def _paint(key, seed=3, bias=0.0, dec=()):
    metal = key in METAL
    return faces5.M3.painted(PF, faces5.K6(key), contrast=1.6 if metal else 1.35, bias=bias - (0.18 if metal else 0.14), values=[mottle(8.0, 0.05, seed)] if metal else [folds(5.5, 0.14, seed)],
                             decorate=list(dec))


def _trim(key, foot=2, front=False):
    """A border along the foot of a piece, and down the middle of its front."""
    def f(ctx, c):
        if ctx.face in ("top", "bottom"):
            return c
        sh = shade_of(ctx)
        if foot:
            c[-foot:] = PF[key + "3"] * sh[-foot:]
            c[-foot - 1] = c[-foot - 1] * 0.6
        if front and ctx.face == "front":
            w = ctx.w // 2
            c[:, w - 2:w + 2] = PF[key + "3"] * sh[:, w - 2:w + 2]
            c[:, w - 1:w + 1] = PF[key + "1"] * sh[:, w - 1:w + 1]
        return c
    return f


_KEPT = {}


def person(name):
    """The body in its everyday clothes, and the head: two models, and where the head's box has its middle."""
    if name in _KEPT:
        return _KEPT[name]
    coat, sleeve, legs, boots, gloves, trim, tails = CLOTHES[name]
    sc = S.Sculpt(light=(-0.30, 0.78, 0.62), ambient=0.40, diffuse=0.40, noise_seed=7, noise_amp=0.0, spot=0.12, ao=0.40, ao_range=3.0)
    skin = faces5.PEOPLE[name]["skin"]
    nodes = {}
    for bone, (up, own, there, size) in BONES.items():
        n = Node(bone, pivot=(0, 50.8, 0) if up is None else tuple(there[i] - BONES[up][1][i] for i in range(3)), rot=q_axis("z", -5 if bone == "R-Arm" else 5) if bone in ("R-Arm", "L-Arm") else B.QI)
        nodes[bone] = n
        if up is not None:
            nodes[up].children.append(n)
        if bone == "Head":
            continue
        hand = "Hand" in bone
        key = coat if bone in ("Chest", "Belly") else sleeve if "rm" in bone else (gloves or skin) if hand else boots if "Foot" in bone or "Calf" in bone else legs
        dec = [_trim(trim, 0, True)] if bone in ("Chest", "Belly") and trim not in ("steel", "yellow", "cream") else [_trim(trim, 2)] if "Forearm" in bone and coat not in METAL else [_trim("gold" if boots == "wine" else boots, 0)] if "Calf" in bone else ()
        if hand and not gloves:
            m = faces5.M3.painted(PF, faces5.K6(skin), contrast=1.05, bias=0.02, values=[mottle(7.0, 0.05, 2)])
        else:
            m = _paint(key, 3 + len(nodes), 0.02, dec)
        mass = sc.mass(bone, n, tuple(-c for c in own), tuple(v / 2 for v in size), 3.4, m)
        n.shape = Shape("box", size, offset=tuple(-c for c in own), shading="flat")
        sc.bake_box(n, mass)

    def add(bone, at, size, key, rot=B.QI, off=(0, 0, 0), dec=(), bias=0.0, p=3.2):
        own = BONES[bone][1]
        q = sc.rounded(nodes[bone], "X%d" % len(sc.masses), tuple(at[i] - own[i] for i in range(3)), size, bevel=0, offset=off, rot=rot, p=p, material=_paint(key, len(sc.masses) + 3, bias, dec))
        q.shape.shading = "flat"
        return q
    if tails:                                                   # a skirt, a coat's tails, a tabard: four sides that hang from the hips
        key, far = tails
        border = [_trim("gold" if trim == "gold" else key, 3 if trim == "gold" else 0)]
        for z, lean in ((9.5, -7), (-9.5, 7)):
            add("Pelvis", (0, 3, z), (27, far + 8, 3), key, q_axis("x", lean), (0, -(far + 8) / 2, 0), border)
        for x, lean in ((13.5, 7), (-13.5, -7)):
            add("Pelvis", (x, 3, 0), (3, far + 7, 19), key, q_axis("z", lean), (0, -(far + 7) / 2, 0), border)
    add("Pelvis", (0, 5, 0), (28, 4, 20), "hide" if coat not in ("plum", "white", "night") else "gold", bias=0.02)
    if coat in METAL:
        for sx in (1, -1):
            add("L-Arm" if sx > 0 else "R-Arm", (sx * 1.5, 7, 0), (12, 9, 17), "steel", q_axis("z", sx * -10), bias=0.04, p=2.8)
    if name in ("Nell", "Cobb"):
        k = "yellow" if name == "Nell" else "cream"
        add("Chest", (0, 11, 1), (30, 7, 23), k, q_axis("x", 5), bias=0.04, p=2.6)
        add("Chest", (6, 8, 11), (8, 20, 3), k, q_axis("z", 6), (0, -9, 0), bias=0.04, p=3.0)
    if name == "Kit":
        add("Chest", (0, 7, 0), (38, 10, 23), "orange", dec=[_trim("hide", 2)], bias=0.05, p=3.0)
    if name == "Cobb":
        for sx in (1, -1):
            add("Chest", (sx * 9, -2, 0), (11, 23, 21), "hide", bias=0.02, p=4.0)
    roots = [nodes["Pelvis"]]
    sc.finalize(roots)
    atlas, _w, _h = B.pack_atlas(roots, width=256)
    body = F3.Model(B.to_json(roots), atlas)
    b = faces5.PEOPLE[name]["make"](faces5.PEOPLE[name])
    if name == "Quince":                                        # (the hat that is in the pack stands higher than the portrait's)
        pass
    b.sc.finalize([b.root])
    head = b.head
    b.chest.children = [head]
    b.chest.shape = Shape()
    atlas, _w, _h = B.pack_atlas([b.root], width=256)
    off = np.array(b.chest.pivot) + np.array(head.pivot) + np.array((0, 15.5, 1))
    _KEPT[name] = (body, F3.Model(B.to_json([b.root]), atlas), off, 30 / 32.0)
    return _KEPT[name]


# ------------------------------------------------------------------------------------------------ how they stand
def turn(x=0, y=0, z=0):
    return q_mul(q_mul(q_axis("z", z), q_axis("y", y)), q_axis("x", x))


def pose_of(cls, breath=0.0):
    """Each bone's turn on its rest, and how the held things lie in the body's frame: the game's idles by eye (the ten of Dec 21): the staff upright beside
    them, the axe across the body with its head at the right shoulder, the sword low and ahead, the bow in a straight arm."""
    b = breath
    if cls in ("Mage", "Healer"):
        return dict(turns={"R-Arm": turn(-24, 0, -16), "R-Forearm": turn(-62 + 1.5 * b, 0, 0), "L-Arm": turn(-6, 0, 6), "L-Forearm": turn(-16, 0, 0), "Chest": turn(1.0 * b), "Head": turn(-1.0 * b, 6)}, right=turn(4, 0, 2))
    if cls == "Warrior":
        return dict(turns={"R-Arm": turn(-36, 0, -14), "R-Forearm": turn(-66 + b, 0, 0), "L-Arm": turn(-34, 0, -8), "L-Forearm": turn(-44, 0, -24), "Chest": turn(3 + b, -10), "Head": turn(-3, 12), "R-Thigh": turn(-10, 0, -4),
                           "L-Thigh": turn(8, 0, 4)}, right=turn(34, 0, 6))
    if cls == "Tank":
        return dict(turns={"R-Arm": turn(-14, 0, -14), "R-Forearm": turn(-50 + b, 0, 0), "L-Arm": turn(-34, 0, 12), "L-Forearm": turn(-58, 0, -10), "Chest": turn(2 + b, 8), "Head": turn(-2, -4), "R-Thigh": turn(6, 0, -4),
                           "L-Thigh": turn(-10, 0, 4)}, right=turn(52, 0, 6), left=turn(4, -14, 0))
    return dict(turns={"R-Arm": turn(-64, 0, 44), "R-Forearm": turn(-96 + b, 0, 0), "L-Arm": turn(-8, 0, 82), "L-Forearm": turn(-4, 0, 0), "Chest": turn(0), "Head": turn(0, 52), "R-Thigh": turn(4, 0, -7), "L-Thigh": turn(-4, 0, 9)},
                left=turn(4, 0, 0), body=-62)


def stand(s, name, step=1, at=(0, 0, 0), yaw=90.0, ms=400, pose=None, gear=None, worn=None, tint=None, before=False):
    """One of the ten in a scene. step: what they carry and wear (gear6); gear and worn: other things in place of that, as gear6.GEAR and WEARS have them."""
    import gear6 as G
    cls = CLASS[name]
    body, head, off, k = person(name)
    p = pose or pose_of(cls, math.sin(ms / 1000 * 2.4 + len(name)))
    size, at = SCALE[name], np.asarray(at, float)
    lane = F3.turned(yaw)                                       # the way the lane runs: held things lie by it
    way = F3.turned(yaw + p.get("body", 0))
    faces = body.faces({b: ((0, 0, 0), q, {}) for b, q in p["turns"].items()})
    low = min(0.0, float(faces[0][..., 1].min()))
    s.faces(faces, body.atlas, way, size, at - (0, low * size / 64, 0), tint)
    base = at - np.array((0, low * size / 64, 0))

    def bone(n):
        """A bone's turn, and the middle of its box, in the body's frame."""
        r, t = body.node(n)
        return r, t + r @ -np.array(BONES[n][1], float)
    r, c = bone("Head")
    s.add(head, None, way @ r, k * size, base + way @ (c - r @ off * k) * size / 64, tint)
    for what, hand in ((G.OWN.get(name) or G.GEAR[cls](step)) if gear is None else gear):
        m = G.model_of(what, step) if isinstance(what, str) else what
        rh, ch = bone("R-Hand" if hand == "right" else "L-Hand")
        grip = ch + rh @ np.array((0, -1.0, 0))
        q = p.get(hand)
        lie = lane @ B.q_to_mat(q)[:3, :3] if q is not None else way @ rh @ F3.about("x", 90)
        s.add(m, m.pose("Loop", ms) if m.clips else None, lie, size, base + way @ grip * size / 64)
    for what in (G.WEARS[cls](step, name) if worn is None else worn):
        for m, node in G.worn_model(what):
            r, c = bone(node)
            s.add(m, m.pose("Loop", ms) if m.clips else None, way @ r, size, base + way @ c * size / 64, tint)


# ------------------------------------------------------------------------------------------------ pictures
def in_a_row(path, steps=(1, 2, 3), names=None, block=92.0, kind="meadow", yaw=90.0, cell=(214, 262), ssaa=3, hour=12, ms=400, title=True, eye=None):
    """The ten side by side in each step, each seen by the fight's eye."""
    import gear6 as G
    names = names or list(CLASS)
    board = G.Image.new("RGB", (cell[0] * len(names), cell[1] * len(steps)), (18, 20, 28))
    for y, step in enumerate(steps):
        for x, n in enumerate(names):
            s = F3.Scene()
            s.add(G.ground_model(kind))
            stand(s, n, step, yaw=yaw, ms=ms)
            board.paste(G.view(s, (0.12, 1.18, 0), None, block, (cell[0] - 2, cell[1] - 2), hour, ssaa), (x * cell[0], y * cell[1]))
            if title:
                G.text(board, (x * cell[0] + 6, y * cell[1] + 5), "%s %d" % (n, step), 13)
    board.save(path)
    print(path, board.size)


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    in_a_row(a[0] if a else "/tmp/band6.png", names=a[1].split(",") if len(a) > 1 else None)
