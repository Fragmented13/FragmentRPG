#!/usr/bin/env python3
"""
What the people of the road do with their hands: clips of our own for the player's body, and those of the hand under the Bone
Heap (Dec 22, 2026). The game's own people talk, watch, sit on the ground and cheer; nobody in it sits on a stool, leans on a
stick, shoves a cart, swings a pick at a wall or hands something over, and that is what somebody is known by from afar.

Written by tools/folk_rpg.py to assets/Common/NPC/FragmentRPG/Folk/Clips/<Clip>.blockyanim, carried by the item animation set
Rpg_Folk (assets/Server/Item/Animations/FragmentRPG), as the band's hurts are by Rpg_Band (clips_rpg.py says how a clip is
written: turns in degrees about x, y and z from the rest pose, on the node names of the player's body; the body faces +z, its
left is +x; an arm at x -90 points ahead).

Two things are worked out and not written: a hand that holds a stick is turned so that the stick stands upright ('R-Hand': UP),
and a foot lies flat ('R-Foot': FLAT). The joints' places were read off the posed people of Dec 21 (swarm folder, folk/tools).
"""
import math

from clips_rpg import Clip, on, quat

UP, FLAT = 'up', 'flat'
MINE = ('Belly', 'Chest', 'Head', 'L-Arm', 'L-Forearm', 'L-Hand')
REST = {'R-Arm': (0, 0, -5), 'L-Arm': (0, 0, 5)}                    # the arms rest five degrees out
CHAIN = {'R-Hand': ('Pelvis', 'Belly', 'Chest', 'R-Arm', 'R-Forearm'), 'L-Hand': ('Pelvis', 'Belly', 'Chest', 'L-Arm', 'L-Forearm'),
         'R-Foot': ('Pelvis', 'R-Thigh', 'R-Calf'), 'L-Foot': ('Pelvis', 'L-Thigh', 'L-Calf')}


def mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def solved(pose):
    """The pose with its worked-out turns: quaternions of four numbers where it said UP or FLAT."""
    out = dict(pose)
    for node, v in pose.items():
        how = v if isinstance(v, str) else v[0] if isinstance(v, tuple) and isinstance(v[0], str) else None
        if how is None:
            continue
        w = (0.0, 0.0, 0.0, 1.0)
        for n in CHAIN[node]:
            q = quat(*pose.get(n, (0, 0, 0)))
            w = mul(w, mul(quat(*REST[n]), q) if n in REST else q)
        lean = v[1] if isinstance(v, tuple) else (0, 0, 0)
        want = mul(quat(*lean), quat(-90, 0, 0)) if how == UP else quat(*lean)
        out[node] = mul((-w[0], -w[1], -w[2], w[3]), want)
    return out


class Body(Clip):
    """A clip whose poses may ask for an upright stick and flat feet."""

    def __init__(self, ms, keys, loop=False, blend=0.25):
        super().__init__(ms, [(k[0], solved(k[1])) + tuple(k[2:]) for k in keys], loop, blend)

    def json(self):
        four = [(k[0], {n: v for n, v in k[1].items() if len(v) == 4}) for k in self.keys]
        plain = [(k[0], {n: v if len(v) == 3 else (0, 0, 0) for n, v in k[1].items()}) + tuple(k[2:]) for k in self.keys]
        kept, self.keys = self.keys, plain
        out = super().json()
        self.keys = kept
        for i, (_t, turns) in enumerate(four):
            for n, q in turns.items():
                out['nodeAnimations'][n]['orientation'][i]['delta'] = {a: round(c, 6) for a, c in zip('xyzw', q)}
        return out


def light(ms, keys, blend=0.25):
    """A gesture: the back, the head and the left arm. The legs and the right arm go on as they were, and what it holds stands."""
    return Body(ms, [(k[0], {n: v for n, v in k[1].items() if n in MINE}) + tuple(k[2:]) for k in keys], False, blend)


def crossed(side, x, out, knee):
    """A leg folded in under the other: the thigh forward and out, turned over on itself so that the shin lies flat."""
    s = -1 if side == 'R' else 1
    return {side + '-Thigh': mul(quat(x, s * out, 0), quat(0, s * 90, 0)), side + '-Calf': (knee, 0, 0), side + '-Foot': (36, 0, 0)}


def arms(side, x, y=0, z=0, fore=0, hand=(0, 0, 0), turn=0):
    """An arm: how it points, how far the elbow bends (fore: 0 straight, 90 a right angle), what the hand does. z: out from the body."""
    s = -1 if side == 'R' else 1
    return {side + '-Arm': (x, s * -y, s * z), side + '-Forearm': (-fore, s * -turn, 0), side + '-Hand': hand}


def legs(side, x, knee, out=0, foot=FLAT):
    s = -1 if side == 'R' else 1
    return {side + '-Thigh': (x, s * out, 0), side + '-Calf': (knee, 0, 0), side + '-Foot': foot}


def body(shift=(0, 0, 0), hips=(0, 0, 0), belly=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0)):
    return {'Pelvis@': shift, 'Pelvis': hips, 'Belly': belly, 'Chest': chest, 'Head': head}


# ---------------------------------------------------------------- standing
STAND = on({}, body(), arms('R', 2, 0, 5, 16), arms('L', 2, 0, 5, 16), legs('R', 0, 0, 4), legs('L', 0, 0, 4))
# weight on the stick: a bent back, the head up
LEAN = on(STAND, body((1, -2.5, 0), (0, 0, 2), (9, 4, 0), (11, 5, -2), (-15, -6, 0)), arms('R', -30, -2, 12, 34, UP), arms('L', -6, 0, 9, 34, (0, 0, 0), 8), legs('R', -5, 9, 8), legs('L', 3, 7, 6))
LEAN2 = on(LEAN, body((1, -3.4, 0), (0, 0, 2), (10.5, 4, 0), (13, 5, -2), (-17, -4, 1)))
AWAY = on(LEAN, body((1.5, -2.5, 0), (0, 0, 3), (9, 9, 0), (10, 12, -2), (-11, 22, -3)))

WAVE_UP = on(STAND, body((0, 0, 0), (0, 0, 0), (-2, 0, -2), (-3, 4, -3), (-4, 0, -4)), arms('L', -166, 0, 22, 26, (0, 0, 0)))

GIVE = on(STAND, body((0, -1, 2), (0, 0, 0), (8, -4, 0), (9, -8, 0), (-10, 5, 0)), arms('L', -58, -4, 2, 26, (-62, 0, 0)), legs('L', -14, 12, 4), legs('R', 6, 2, 4))
GIVE_IN = on(STAND, body((0, -1, 0), (0, 0, 0), (4, 5, 0), (6, 10, 0), (6, 6, 0)), arms('L', -20, -30, 0, 92, (0, 0, 0)))

FIST = on(STAND, body((0, 0, 1), (0, 0, 0), (4, 0, 0), (6, -6, 0), (-6, 4, 0)), arms('L', -118, -8, 18, 72))
FIST_ON = on(FIST, body((0, 0, 1), (0, 0, 0), (7, 0, 0), (10, -8, 0), (-10, 5, 0)), arms('L', -92, -8, 14, 58))
SIGH = on(STAND, body((0, -1.5, 0), (0, 0, 0), (10, 0, 0), (14, 0, 0), (22, 0, 0)), arms('R', 4, 0, 3, 8), arms('L', 4, 0, 3, 8), legs('R', -4, 8, 4), legs('L', -4, 8, 4))
OUT = on(STAND, body((0, 0, 0), (0, 0, 0), (-2, 0, 0), (-2, 0, 0), (-2, 0, 7)), arms('R', -24, 26, 24, 66, (-40, 0, 0)), arms('L', -24, 26, 24, 66, (-40, 0, 0)))

CLAP = on(STAND, body((0, 0, 1), (0, 0, 0), (2, 0, 0), (4, 0, 0), (-8, 0, 0)), arms('R', -50, -14, 6, 62), arms('L', -50, -14, 6, 62))
CLAP_IN = on(CLAP, body((0, -1, 1), (0, 0, 0), (3, 0, 0), (6, 0, 0), (-10, 0, 3)), arms('R', -52, 21, 0, 58), arms('L', -52, 21, 0, 58))

NOD = on(STAND, body((0, -1, -1), (0, 0, 0), (10, 0, 0), (12, 0, 0), (22, 0, 0)), arms('L', -34, 38, 0, 98, (0, 0, 0)), legs('R', -5, 9, 4), legs('L', -5, 9, 4))

# with a stick in the right hand, straight and cross: up, and down on the ground
STAFF = on(STAND, arms('R', -8, 0, 13, 30, UP))
THUMP_UP = on(STAND, body((0, 1, 0), (0, 0, 0), (-3, 0, 0), (-5, 6, 0), (-4, -4, 0)), arms('R', -52, 0, 14, 62, UP), arms('L', -8, 0, 22, 60))
THUMP = on(STAND, body((0, -3, 1), (0, 0, 0), (9, 0, 0), (10, -3, 0), (-12, 2, 0)), arms('R', -24, 0, 12, 26, UP), arms('L', 10, 0, 26, 50), legs('R', -8, 14, 6), legs('L', -8, 14, 6))

# ---------------------------------------------------------------- on a stool or a chair, the seat half a block up
SEAT = on({}, body((0, -15, -2), (-4, 0, 0), (7, 0, 0), (8, 0, 0), (-10, 0, 0)), arms('R', -34, 2, 8, 36, (-14, 0, 0)), arms('L', -34, 2, 8, 36, (-14, 0, 0)), legs('R', -74, 76, 10), legs('L', -74, 76, 10),
          {'Front_Cloth_1': (-68, 0, 0), 'Back_Cloth_1': (10, 0, 0)})
SEAT2 = on(SEAT, body((0, -15.4, -2), (-4, 0, 0), (9, 0, 0), (10, 0, 0), (-12, 0, 0)))
# the keeper's: the stick upright beside him, the odd glove on his jar of dice, his eyes on the fire
KEEP = on(SEAT, body((0, -15, -3), (-8, 0, 0), (5, -3, 0), (6, -5, 2), (4, 4, 0)), arms('R', -46, 6, 16, 32, UP), arms('L', -30, 24, 6, 62, (0, 0, 0)), legs('R', -76, 82, 12), legs('L', -70, 62, 14))
KEEP2 = on(KEEP, body((0, -15.4, -3), (-8, 0, 0), (7, -3, 0), (8, -5, 2), (7, 4, 0)))
# he looks along the notches
COUNT = on(KEEP, body((0, -15, -3), (-8, 0, 0), (4, -8, 0), (3, -14, 2), (-16, -22, -4)), arms('R', -52, 4, 20, 40, (UP, (6, 0, -8))))
HAIL = on(KEEP, body((0, -15, -3), (-8, 0, 0), (3, 2, 0), (3, 4, 0), (-6, 2, 0)), arms('L', -118, 10, 24, 96, (0, 0, 0)))
KEEP_OUT = on(KEEP, body((0, -15, -1), (-6, 0, 0), (10, 2, 0), (12, 5, 0), (-8, 0, 0)), arms('L', -64, -4, 6, 30, (-60, 0, 0)))
# the smith's: his arms on his knees, his head hanging
SLUMP = on(SEAT, body((0, -15.5, -4), (6, 0, 0), (20, 0, 0), (22, 0, 0), (18, 0, 0)), arms('R', -56, 6, 8, 34, (8, 0, 0)), arms('L', -56, 6, 8, 34, (8, 0, 0)), legs('R', -76, 78, 16), legs('L', -76, 78, 16))
SLUMP2 = on(SLUMP, body((0, -15.9, -4), (6, 0, 0), (22, 0, 0), (25, 0, 0), (21, 3, 0)))
RAISED = on(SLUMP, body((0, -15, -4), (4, 0, 0), (13, 0, 0), (13, 0, 0), (-20, 0, 0)))

# on the ground, his legs crossed under him, his hands on his knees
CROSS = on({}, body((0, -44, -4), (-4, 0, 0), (8, 0, 0), (8, 0, 0), (-8, 0, 0)), arms('R', -20, 0, 10, 60, (10, 0, 0), 40), arms('L', -20, 0, 10, 60, (10, 0, 0), 40),       # the hands in the lap,
           crossed('R', -86, 74, 140), crossed('L', -78, 74, 140))                                                                                                # the knees well out
CROSS2 = on(CROSS, body((0, -44.4, -4), (-4, 0, 0), (10, 0, 0), (11, 0, 0), (-9, 0, 0)))
FINGER = on(CROSS, body((0, -44, -4), (-4, 0, 0), (9, 3, 0), (10, 6, 0), (-12, -2, 0)), arms('L', -98, -6, 14, 78, (-10, 0, 0)))
SHOO = on(CROSS, body((0, -44, -4), (-4, 0, 0), (4, -4, 0), (2, -10, 0), (-2, 22, 0)), arms('L', -66, 20, 8, 70, (30, 0, 0)))
SHOO_ON = on(SHOO, arms('L', -72, -10, 22, 24, (-40, 0, 0)))

# ---------------------------------------------------------------- at work
HAMMER_UP = on(STAND, body((0, 0, 0), (0, 0, 0), (-4, 6, 0), (-8, 12, 0), (10, -8, 0)), arms('R', -150, 0, 16, 74, (18, 0, 0)), arms('L', -36, 6, 8, 52), legs('R', 8, 4, 8), legs('L', -14, 10, 6))
HAMMER_ON = on(STAND, body((0, -4, 3), (0, 0, 0), (16, -4, 0), (20, -10, 0), (4, 6, 0)), arms('R', -54, 6, 2, 22, (26, 0, 0)), arms('L', -44, 8, 6, 44), legs('R', 6, 14, 8), legs('L', -24, 24, 6))
PICK_UP = on(STAND, body((0, 1, -2), (0, 0, 0), (-8, 0, 0), (-14, 0, 0), (12, 0, 0)), arms('R', -158, -4, 4, 60, (-10, 0, 0)), arms('L', -150, 22, 0, 66), legs('R', 12, 4, 8), legs('L', -14, 10, 8))
PICK_ON = on(STAND, body((0, -7, 4), (0, 0, 0), (26, 0, 0), (28, 0, 0), (-18, 0, 0)), arms('R', -66, 14, 0, 10, (34, 0, 0)), arms('L', -62, 26, 0, 16), legs('R', 4, 24, 10), legs('L', -36, 40, 10))
PUSH = on(STAND, body((0, -10, 0), (20, 0, 0), (12, 0, 0), (8, 0, 0), (-22, 0, 0)), arms('R', -88, -4, 8, 44, (-48, 0, 0)), arms('L', -88, -4, 8, 44, (-48, 0, 0)), legs('R', 6, 22, 6, (FLAT, (24, 0, 0))), legs('L', -58, 62, 6))
PUSH_ON = on(PUSH, body((0, -8, 7), (28, 0, 0), (12, 0, 0), (6, 0, 0), (-14, 0, 0)), arms('R', -92, -4, 8, 18, (-52, 0, 0)), arms('L', -92, -4, 8, 18, (-52, 0, 0)), legs('R', 22, 4, 6, (FLAT, (34, 0, 0))), legs('L', -50, 64, 6))

# ---------------------------------------------------------------- on the ground for good, his arms as they fell
LAID = on({}, body((0, -38, 0), (-90, 0, 0), (0, 0, 2), (0, 0, 3), (0, 0, -9)), arms('R', 0, 0, 52, 18), arms('L', 0, 0, 26, 40, (0, 0, 0), 30), legs('R', 0, 0, 8, (0, -14, 0)), legs('L', -8, 22, 10, (0, 14, 0)))

CLIPS = {
    'Lean': Body(5200, [(0, LEAN), (1400, LEAN2), (2600, LEAN), (3400, AWAY), (4300, AWAY), (5200, LEAN)], loop=True, blend=0.35),
    'Sit': Body(4400, [(0, SEAT), (2200, SEAT2), (4400, SEAT)], loop=True, blend=0.3),
    'Keep': Body(9000, [(0, KEEP), (1500, KEEP2), (3000, KEEP), (4500, KEEP2), (5600, KEEP), (6300, COUNT), (7900, COUNT), (9000, KEEP)], loop=True, blend=0.35),
    'KeepHail': Body(1900, [(0, KEEP), (420, HAIL), (700, on(HAIL, arms('L', -126, 10, 26, 92))), (1300, HAIL), (1900, KEEP)]),
    'KeepOut': Body(2000, [(0, KEEP), (520, KEEP_OUT), (1350, on(KEEP_OUT, body((0, -15, -1), (-6, 0, 0), (11, 2, 0), (13, 5, 0), (-9, 0, 4)))), (2000, KEEP)]),
    'KeepThump': Body(1500, [(0, KEEP), (380, on(KEEP, arms('R', -66, 6, 18, 58, UP), body((0, -14, -3), (-8, 0, 0), (0, 0, 0), (-2, 4, 0), (-4, 0, 0)))), (560, on(KEEP, arms('R', -40, 6, 14, 26, UP), body((0, -16, -2), (-4, 0, 0), (12, 0, 0), (12, -4, 0), (-6, 0, 0)))),
                              (900, on(KEEP, body((0, -15, -3), (-8, 0, 0), (6, 0, 0), (8, 0, 0), (0, 0, 0)))), (1500, KEEP)]),
    'Cross': Body(6000, [(0, CROSS), (3000, CROSS2), (6000, CROSS)], loop=True, blend=0.4),
    'CrossTell': Body(3200, [(0, CROSS), (460, FINGER), (900, on(FINGER, arms('L', -106, -6, 16, 84, (-10, 0, 0)))), (1300, FINGER), (1800, on(FINGER, arms('L', -108, -6, 10, 80, (-10, 0, 0)))), (2400, FINGER), (3200, CROSS)], loop=True),
    'CrossShoo': Body(2000, [(0, CROSS), (300, SHOO), (560, SHOO_ON), (820, SHOO), (1080, SHOO_ON), (1340, SHOO), (2000, CROSS)]),
    'CrossNod': Body(1700, [(0, CROSS), (520, on(CROSS, body((0, -44, -4), (-4, 0, 0), (15, 0, 0), (16, 0, 0), (20, 0, 0)))), (950, on(CROSS, body((0, -44, -4), (-4, 0, 0), (15, 0, 0), (16, 0, 0), (20, 0, 0)))), (1700, CROSS)]),
    'Slump': Body(5200, [(0, SLUMP), (2600, SLUMP2), (5200, SLUMP)], loop=True, blend=0.4),
    'SlumpUp': Body(2600, [(0, SLUMP), (600, RAISED), (2600, RAISED)], blend=0.3),
    'Wave': light(2100, [(0, STAND), (360, WAVE_UP), (620, on(WAVE_UP, arms('L', -160, 0, 44, 20))), (880, on(WAVE_UP, arms('L', -168, 0, 12, 38))), (1140, on(WAVE_UP, arms('L', -160, 0, 44, 20))),
                         (1400, on(WAVE_UP, arms('L', -168, 0, 12, 38))), (2100, STAND)]),
    'Give': light(1900, [(0, STAND), (420, GIVE_IN), (800, GIVE), (1350, on(GIVE, body((0, -1, 2), (0, 0, 0), (9, -4, 0), (10, -8, 0), (-14, 5, 4)))), (1900, STAND)]),
    'Scold': light(1900, [(0, STAND), (320, FIST), (480, FIST_ON), (640, FIST), (800, FIST_ON), (960, FIST), (1120, FIST_ON), (1900, STAND)]),
    'Sigh': light(2300, [(0, STAND), (380, OUT), (760, OUT), (1200, SIGH), (1500, on(SIGH, {'Head': (22, 12, 0)})), (1750, on(SIGH, {'Head': (22, -12, 0)})), (2300, STAND)]),
    'Clap': Body(720, [(0, CLAP), (180, CLAP_IN), (360, CLAP), (540, CLAP_IN), (720, CLAP)], loop=True),
    'Nod': light(1500, [(0, STAND), (480, NOD), (850, NOD), (1500, STAND)]),
    'Thump': Body(1700, [(0, STAFF), (420, THUMP_UP), (590, THUMP), (900, THUMP), (1700, STAFF)]),
    'Hammer': Body(1500, [(0, HAMMER_UP), (300, HAMMER_UP), (460, HAMMER_ON), (620, on(HAMMER_ON, arms('R', -66, 6, 4, 32, (22, 0, 0)))), (760, HAMMER_ON), (1500, HAMMER_UP)], loop=True),
    'Pick': Body(1900, [(0, PICK_UP), (260, PICK_UP), (460, PICK_ON), (820, on(PICK_ON, body((0, -8, 3), (0, 0, 0), (28, 0, 0), (30, 0, 0), (-20, 0, 0)))), (1900, PICK_UP)], loop=True),
    'Push': Body(2200, [(0, PUSH), (500, PUSH_ON), (1150, on(PUSH_ON, body((0, -7, 9), (30, 0, 0), (12, 0, 0), (6, 0, 0), (-10, 0, 6)))), (1500, PUSH), (2200, PUSH)], loop=True),
    'Laid': Body(4000, [(0, LAID), (4000, LAID)], loop=True, blend=0.01),
}


# ---------------------------------------------------------------- the hand under the heap (design/render/folk3.py, bone_hand)
def fingers(curl, tip, thumb=(0, 0, 0)):
    out = {}
    for n, c in zip(('Index', 'Middle', 'Ring', 'Little'), curl):
        out[n] = (c, 0, 0)
        out[n + 'Tip'] = (tip, 0, 0)
    out['Thumb'] = thumb
    return out


# out of the ground to the wrist, the hand bent over and its fingertips on what lies before it
DRUM = on({'Arm': (12, 0, 0), 'Arm@': (0, -8, 0), 'Hand': (20, 0, 0)}, fingers((4, 4, 4, 4), 14))
HARK = on({'Arm': (-6, 10, 0), 'Arm@': (0, 2, 0), 'Hand': (-46, 6, 0)}, fingers((-10, -14, -14, -8), 6, (0, 16, 0)))
CLAW = on({'Arm': (26, 0, 0), 'Arm@': (0, 6, 4), 'Hand': (10, 0, 0)}, fingers((-30, -34, -32, -26), 58, (0, 30, 0)))
SHUT = on({'Arm': (34, 0, 0), 'Arm@': (0, 0, 6), 'Hand': (34, 0, 0)}, fingers((62, 64, 62, 58), 74, (0, -38, 0)))
UNDER = on({'Arm': (0, 0, 0), 'Arm@': (0, -46, 0), 'Hand': (-50, 0, 0)}, fingers((10, 10, 10, 10), 20))
THUMB = on({'Arm': (-4, 0, 0), 'Arm@': (0, 4, 0), 'Hand': (-12, 0, 84)}, fingers((78, 80, 80, 76), 84, (0, 74, 0)))


def drum(finger):
    """One finger lifted."""
    return on(DRUM, {finger: (-26, 0, 0)})


HAND = {
    'Idle': Clip(2400, [(0, DRUM), (110, drum('Little')), (220, drum('Ring')), (330, drum('Middle')), (440, drum('Index')), (560, DRUM), (1000, DRUM), (1110, drum('Little')), (1220, drum('Ring')), (1330, drum('Middle')), (1440, drum('Index')), (1560, DRUM), (2400, DRUM)], loop=True, blend=0.2),
    'Hark': Clip(1500, [(0, DRUM), (120, on(DRUM, fingers((-16, -18, -18, -14), 4))), (520, HARK), (1000, on(HARK, {'Hand': (-46, -26, 0)})), (1500, HARK)], blend=0.1),
    'Listen': Clip(3000, [(0, HARK), (900, on(HARK, {'Hand': (-46, -26, 0)})), (1500, on(HARK, {'Hand': (-46, -26, 0)})), (2400, HARK), (3000, HARK)], loop=True, blend=0.2),
    'Snatch': Clip(900, [(0, HARK), (260, CLAW), (420, CLAW, 'snap'), (520, SHUT), (900, on(SHUT, {'Arm@': (0, -30, 2)}))], blend=0.1),
    'Thumb': Clip(1800, [(0, HARK), (400, THUMB), (1400, THUMB), (1800, HARK)], blend=0.15),
    'Under': Clip(700, [(0, HARK), (160, on(HARK, {'Arm@': (0, 8, 0)})), (700, UNDER)], blend=0.1),
}


# ---------------------------------------------------------------- the Trorks' pair of dice (bone_dice)
def tumble(high, a, b, far):
    """Both thrown up out of a cup, turning whole turns, so that they lie as they lay; one of them hops twice."""
    def die(t, y, turn, x=0):
        return {'DieA@': (x, y, 0), 'DieA': tuple(turn * c for c in a), 'DieB@': (-x, y * 0.8, x), 'DieB': tuple(turn * c for c in b)}
    keys = [(0, die(0, 0, 0)), (140, die(0, high * 0.7, 0.12, far * 0.3), 'snap'), (300, die(0, high, 0.30, far * 0.6), 'snap'), (520, die(0, high * 0.35, 0.52, far), 'snap'), (620, die(0, 0, 0.64, far), 'snap'),
            (760, die(0, high * 0.26, 0.80, far * 0.6), 'snap'), (900, die(0, 0, 0.93, far * 0.2), 'snap'), (1000, die(0, high * 0.07, 0.98, 0), 'snap'), (1100, die(0, 0, 1, 0))]
    # quarter steps, so that a whole turn is not read as none
    return Clip(1100, keys, blend=0.02)


DICE = {'Idle': Clip(1000, [(0, {'DieA': (0, 0, 0)}), (1000, {'DieA': (0, 0, 0)})], loop=True, blend=0.02), 'Roll': tumble(30, (360, 0, 360), (-360, 0, 360), 3)}


# ---------------------------------------------------------------- the bridge keeper's rope (toll_rope)
HUNG, LONG, TIED = (-12, -9.3, -6.7, -4, -1.3, 1.3, 4, 6.7, 9.3, 12), 37.4, 86.0           # how each length hangs, how long it is, how high it is tied
RAGS = ('Rag2', 'Rag4', 'Rag7', 'Rag8')


def hung(turns, rags=0.0, bell=(0, 0, 0), swing=0.0):
    """The rope as its lengths point (degrees above level): each is hung from the last, and a key is what changed since it was tied."""
    pose, was, rest = {}, 0.0, 0.0
    for i, a in enumerate(turns):
        pose['Seg%d' % i] = (0, 0, round((a - was) - (HUNG[i] - rest), 2))
        was, rest = a, HUNG[i]
    pose['Root'] = (0, 0, 0)
    pose.update({r: (rags * (1 if i % 2 else 0.9) + swing * (1 + 0.3 * i), 0, 0) for i, r in enumerate(RAGS)})
    pose['Bell'] = bell
    return pose


def fall(ms=1300, step=100):
    """What the rope does when its far end is let go: eleven points on ten lengths, their weight, the road under them."""
    down, dt = -627.0, 1 / 480
    p = [[0.0, TIED]]
    for a in HUNG:
        p.append([p[-1][0] + LONG * math.cos(math.radians(a)), p[-1][1] + LONG * math.sin(math.radians(a))])
    was = [list(q) for q in p]
    out = [(0, HUNG)]
    for n in range(1, int(ms / 1000 / dt) + 1):
        for i in range(1, len(p)):
            x, y = p[i]
            grip = 0.90 if y < 3.2 else 0.9985
            p[i] = [x + (x - was[i][0]) * grip, max(2.6, y + (y - was[i][1]) * 0.9985 + down * dt * dt)]
            was[i] = [x, y]
        for _ in range(40):
            for i in range(len(p) - 1):
                (ax, ay), (bx, by) = p[i], p[i + 1]
                far = math.hypot(bx - ax, by - ay)
                k = (far - LONG) / far
                a = 0.0 if i == 0 else 0.5
                p[i] = [ax + (bx - ax) * k * a, max(2.6, ay + (by - ay) * k * a)] if i else p[0]
                p[i + 1] = [bx - (bx - ax) * k * (1 - a), max(2.6, by - (by - ay) * k * (1 - a))]
        t = n * dt * 1000
        if t >= out[-1][0] + step - 0.01 and t <= ms + 0.01:
            out.append((int(round(t)), tuple(math.degrees(math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0])) for i in range(10))))
    return out


FALL = fall()
LIES = hung(FALL[-1][1], 88, (0, 0, 78))
ROPE = {
    'Idle': Clip(4000, [(0, hung(HUNG)), (1000, hung(HUNG, swing=5)), (2000, hung(HUNG)), (3000, hung(HUNG, swing=-5)), (4000, hung(HUNG))], loop=True, blend=0.1),
    'Shake': Clip(900, [(0, hung(HUNG)), (110, hung([a - 7 + 1.4 * i for i, a in enumerate(HUNG)], swing=9, bell=(24, 0, 10))), (260, hung([a + 5 - i for i, a in enumerate(HUNG)], swing=-9, bell=(-20, 0, -8))),
                        (430, hung([a - 3 + 0.6 * i for i, a in enumerate(HUNG)], swing=6, bell=(14, 0, 4))), (640, hung(HUNG, swing=-3, bell=(-7, 0, 0))), (900, hung(HUNG))], blend=0.05),
    'Drop': Clip(1300, [(t, hung(a, 88 * min(1, (t / 600) ** 2), (0, 0, 78 * min(1, t / 700))), 'snap') for t, a in FALL], blend=0.02),
    'Down': Clip(1000, [(0, LIES), (1000, LIES)], loop=True, blend=0.02),
}
