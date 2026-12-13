#!/usr/bin/env python3
"""
A standing idle of our own for a creature whose own idle does not stand (art after the game: a basic look, one pass).

The Ghoul's own Idle is a crawl, its hips pushed back and its hands on the ground, while the stage reckons with it
standing (its box, its hit at the chest) and the camera sees it from 33 degrees above: in the first d20 fights it read
as a small pale heap (Dec 12). Its other clips (Alerted, Hurt, Death, Run) are the game's and stay.

Writes, from the pose below:
  assets/Common/NPC/FragmentRPG/Ghoul/Stand.blockyanim   a hunched stand that breathes, 2.5 s a loop
  assets/Server/Models/Rpg_Ghoul.json                    Parent: the game's Ghoul; its Idle and IdlePassive are ours

A child model asset keeps every animation set of its parent and replaces the ones it names (0.8.1, read with javap:
ModelAsset's AnimationSets setter is MapUtil.combineUnmodifiable(parent's, child's), the child's put last). A fight
puts the model on the creature its role spawned, as the game's own /model set does (Battle.wear; clips.json "model").

The pose is ours: turns and shifts on the Ghoul's node names, which are facts read from its model; nothing of the
game's clips is in it. It was fitted in the PC's VM against the Ghoul's rest pose (a renderer of boxes, not kept):
feet flat at 0.4 px above the floor, 2.19 blocks tall, the hands hanging forward to the knees; at the breath's
deepest a claw touches the floor (0.8 px under it). Its box, for clips.json: nose 1.04, tail 0.38, half width 0.69.
A turn is in degrees about x, y and z, put together as y, then x, then z; a key is a change from the rest pose.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANIM = 'NPC/FragmentRPG/Ghoul/Stand.blockyanim'
LOOP = 150          # frames at 60 a second

# the pose at the start of the loop: [x, y, z] shifts in pixels (64 a block), [x, y, z] turns in degrees
POSE = {
    'Pelvis': {'p': [0, -8, -6], 'r': [10, 0, 0]},
    'Belly': {'r': [16, 0, 0]},
    'Chest': {'r': [18, 0, 0]},
    'Neck': {'r': [-30, 0, 0]},
    'Head': {'r': [-10, 0, 0]},
    'L-Arm': {'r': [-24, 0, 6]},
    'R-Arm': {'r': [-24, 0, -6]},
    'L-Forearm': {'r': [-30, 0, 0]},
    'R-Forearm': {'r': [-30, 0, 0]},
    'L-Hand': {'r': [-40, 0, 0]},
    'R-Hand': {'r': [-40, 0, 0]},
    'L-Thigh': {'r': [-36, 0, 0]},
    'R-Thigh': {'r': [-36, 0, 0]},
    'L-Knee': {'r': [30, 0, 0]},
    'R-Knee': {'r': [30, 0, 0]},
    'L-Foot': {'r': [-4, 0, 0]},
    'R-Foot': {'r': [-4, 0, 0]},
}
# the breath, at the middle of the loop: the chest sinks and leans, the head stays where it looks, the arms swing back a
# little (forward, the claws went 2 px under the floor with the lean)
BREATH = {
    'Pelvis': {'p': [0, -8.5, -6]},
    'Chest': {'r': [20.5, 0, 0]},
    'Neck': {'r': [-32.5, 0, 0]},
    'L-Arm': {'r': [-27, 0, 6]},
    'R-Arm': {'r': [-27, 0, -6]},
}


def quat(x=0.0, y=0.0, z=0.0):
    """Degrees about x, y and z as a quaternion (x, y, z, w): y, then x, then z."""
    def axis(a, v):
        h = math.radians(a) / 2
        s = math.sin(h)
        return v[0] * s, v[1] * s, v[2] * s, math.cos(h)

    def mul(a, b):
        ax, ay, az, aw = a
        bx, by, bz, bw = b
        return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
    return mul(mul(axis(y, (0, 1, 0)), axis(x, (1, 0, 0))), axis(z, (0, 0, 1)))


def key(t, v, turn):
    if turn:
        q = quat(*v)
        d = {'x': round(q[0], 6), 'y': round(q[1], 6), 'z': round(q[2], 6), 'w': round(q[3], 6)}
    else:
        d = {'x': v[0], 'y': v[1], 'z': v[2]}
    return {'time': t, 'delta': d, 'interpolationType': 'smooth'}


def clip():
    """The loop: every node of the pose keyed at its start; a breathing node again at the middle and the end."""
    nodes = {}
    for name, spec in POSE.items():
        e = {'position': [], 'orientation': [], 'shapeStretch': [], 'shapeVisible': [], 'shapeUvOffset': []}
        for kind, turn, field in (('p', False, 'position'), ('r', True, 'orientation')):
            if kind not in spec:
                continue
            e[field].append(key(0, spec[kind], turn))
            mid = BREATH.get(name, {}).get(kind)
            if mid is not None:
                e[field].append(key(LOOP // 2, mid, turn))
                e[field].append(key(LOOP, spec[kind], turn))     # a loop's last key is its first
        nodes[name] = e
    return {'formatVersion': 1, 'duration': LOOP, 'holdLastKeyframe': False, 'nodeAnimations': nodes}


def model():
    stand = {'Animations': [{'Animation': ANIM, 'Looping': True}]}
    return {'Parent': 'Ghoul', 'AnimationSets': {'Idle': stand, 'IdlePassive': stand}}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')
    print('wrote', os.path.relpath(path, ROOT))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT
    write(os.path.join(out, 'assets/Common', ANIM), clip())
    write(os.path.join(out, 'assets/Server/Models/Rpg_Ghoul.json'), model())
