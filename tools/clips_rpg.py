#!/usr/bin/env python3
"""
Clips of our own for the creatures of a fight, and the item animation sets that carry them.

What a creature lacks for a beat of our fights gets a clip of ours; what the game has is played as it is, some of it under a
name of ours: each of a creature's hurts by itself, so that the stage takes them in turn and the same never plays twice
running (left to the client, which picks at random, it does), a clip at another speed or with a softer way into it, and for
the player's own body the clips the band's model has (heroes.json model.sets). The clips of ours are the Aberrant Brute's:
its belly swells while a Burst winds up, empties when it lands, and it sinks to its knees over it when the Burst is broken.
Writes, from the poses and names below:

  assets/Common/NPC/FragmentRPG/<Creature>/<Clip>.blockyanim          a clip of ours
  assets/Server/Item/Animations/FragmentRPG/Rpg_<Creature>.json       the set: Parent, one of the game's; our Animations

    python3 clips_rpg.py [root]          root: the repository (default), or a folder to look at them in

A set is played on a creature's Action slot by its id and the clip's name, as the game's creatures play their attacks; a
child set's Animations are combined over its Parent's, and its camera and wiggle come from there (0.8.3, read in the
server's sources). The poses are ours, on node names, which are facts read from the model: a turn is in degrees about x, y
and z, put together as y, then x, then z, and a key is a change from the rest pose. The game's models face +z and a
creature's left is +x: an arm at x -90 points ahead, a body at x +20 leans on. 'Node' is a turn, 'Node@' a shift in pixels
(64 a block), 'Node*' a stretch of its box. tools/clip_times.py measures when a blow of ours lands from the poses alone.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 60.0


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


def on(base, *changes):
    """A pose: a base with changes over it, one after another."""
    out = dict(base)
    for c in changes:
        out.update(c)
    return out


class Clip:
    """keys: (ms, pose) or (ms, pose, 'snap'), which leaves that key at one speed and not eased. loop: its last key is its first."""

    def __init__(self, ms, keys, loop=False, blend=0.15):
        self.ms, self.keys, self.loop, self.blend = ms, keys, loop, blend
        assert keys[0][0] == 0 and keys[-1][0] == ms, 'a clip is keyed from its start to its end'
        assert not loop or keys[-1][1] == keys[0][1], 'a loop ends where it begins'

    def json(self):
        nodes = {}
        for n in dict.fromkeys(n for k in self.keys for n in k[1]):
            kind = n[-1] if n[-1] in '@*' else ''
            e = nodes.setdefault(n.rstrip('@*'), {'position': [], 'orientation': [], 'shapeStretch': [], 'shapeVisible': [], 'shapeUvOffset': []})
            rest = (1, 1, 1) if kind == '*' else (0, 0, 0)
            for k in self.keys:
                v = k[1].get(n, rest)
                if kind:
                    d = {'x': v[0], 'y': v[1], 'z': v[2]}
                else:
                    d = {a: round(c, 6) for a, c in zip('xyzw', quat(*v))}
                e[{'': 'orientation', '@': 'position', '*': 'shapeStretch'}[kind]].append(
                    {'time': int(round(k[0] * FPS / 1000)), 'delta': d, 'interpolationType': 'linear' if len(k) > 2 else 'smooth'})
        return {'formatVersion': 1, 'duration': int(round(self.ms * FPS / 1000)), 'holdLastKeyframe': not self.loop, 'nodeAnimations': nodes}


# ---------------------------------------------------------------- the Aberrant Brute: one arm, and a belly
BRUTE = {'Pelvis': (0, 0, 0), 'Pelvis@': (0, -8, 0), 'Belly': (16, 0, -5), 'Chest': (28, 0, -3), 'Head': (12, 10, 8), 'Jaw': (6, 0, 0), 'L-Arm': (0, 4, 18), 'L-Forearm': (-52, 0, 0), 'L-Hand': (0, 0, 0),
         'L-Thigh': (-30, 14, 0), 'R-Thigh': (-30, -14, 0), 'L-Calf': (58, 0, 0), 'R-Calf': (58, 0, 0), 'L-Foot': (-28, 0, 0), 'R-Foot': (-28, 0, 0), 'Belly*': (1, 1, 1)}
# wound up: squat, the belly out in front of everything, the head pushed back, the hand laid to it
FULL = on(BRUTE, {'Pelvis@': (0, -14, -7), 'Pelvis': (-10, 0, 0), 'Belly': (-6, 0, -3), 'Chest': (2, 0, -2), 'Head': (-26, 6, 10), 'Jaw': (26, 0, 0), 'L-Arm': (-16, -10, 34), 'L-Forearm': (-74, -30, 0),
                  'L-Hand': (-10, 0, 0), 'L-Thigh': (-44, 34, 0), 'R-Thigh': (-44, -34, 0), 'L-Calf': (70, 0, 0), 'R-Calf': (70, 0, 0), 'L-Foot': (-16, 0, 0), 'R-Foot': (-16, 0, 0), 'Belly*': (1.16, 1.08, 1.22)})
BEAT = on(FULL, {'Belly*': (1.25, 1.14, 1.34), 'Chest': (-3, 0, -2), 'Head': (-32, 6, 12), 'L-Arm': (-16, -10, 40)})
# the last breath in, up on its legs, about to give
BRIM = on(FULL, {'Pelvis@': (0, -10, -11), 'Pelvis': (-15, 0, 0), 'Belly': (-14, 0, -3), 'Chest': (-12, 0, -2), 'Head': (-40, 0, 10), 'Jaw': (40, 0, 0), 'L-Arm': (-30, 6, 74), 'L-Forearm': (-40, 0, 0), 'Belly*': (1.3, 1.18, 1.3)})
BURST = on(BRUTE, {'Pelvis@': (0, -20, 6), 'Pelvis': (10, 0, 0), 'Belly': (34, 0, -4), 'Chest': (40, 0, -2), 'Head': (6, 0, 6), 'Jaw': (48, 0, 0), 'L-Arm': (-58, 0, 58), 'L-Forearm': (-10, 0, 0), 'L-Hand': (20, 0, 0),
                   'L-Thigh': (-58, 30, 0), 'R-Thigh': (-58, -30, 0), 'L-Calf': (84, 0, 0), 'R-Calf': (84, 0, 0), 'Belly*': (0.86, 0.86, 0.74)})
EMPTY = on(BRUTE, {'Pelvis@': (0, -18, 0), 'Belly': (30, 0, -5), 'Chest': (40, 0, -3), 'Head': (30, 8, 10), 'Jaw': (20, 0, 0), 'L-Arm': (-4, 0, 14), 'L-Forearm': (-26, 0, 0),
                   'L-Thigh': (-46, 18, 0), 'R-Thigh': (-46, -18, 0), 'L-Calf': (76, 0, 0), 'R-Calf': (76, 0, 0), 'Belly*': (0.88, 0.9, 0.8)})
# broken: on its knees over an empty belly, the fist on the ground holding it up
KNEES = on(BRUTE, {'Pelvis@': (0, -25, -4), 'Pelvis': (14, 0, 0), 'Belly': (34, 0, -6), 'Chest': (36, 0, -4), 'Head': (34, 6, 16), 'Jaw': (26, 0, 0), 'L-Arm': (-72, 0, 14), 'L-Forearm': (-90, 0, 0),
                   'L-Thigh': (-44, 20, 0), 'R-Thigh': (-44, -20, 0), 'L-Calf': (118, 0, 0), 'R-Calf': (118, 0, 0), 'L-Foot': (20, 0, 0), 'R-Foot': (20, 0, 0), 'Belly*': (0.9, 0.86, 0.74)})
PANT = on(KNEES, {'Chest': (32, 0, -4), 'Head': (38, 6, 18), 'Belly*': (0.95, 0.9, 0.82)})

BRUTE_CLIPS = {
    # two beats of a heart, then a wait: a pulse the eye finds from across the lane
    'Told': Clip(1000, [(0, FULL), (160, BEAT), (340, on(FULL, {'Belly*': (1.19, 1.1, 1.26)})), (480, BEAT), (1000, FULL)], loop=True, blend=0.4),
    # in for six tenths, still for nearly three, and out in one
    'Burst': Clip(2300, [(0, FULL), (620, BRIM), (900, BRIM, 'snap'), (1000, BURST), (1160, on(BURST, {'Pelvis@': (0, -24, 6), 'Belly*': (0.8, 0.84, 0.7)})), (1650, EMPTY), (2300, BRUTE)], blend=0.2),
    'HurtTold': Clip(420, [(0, FULL), (90, on(FULL, {'Belly*': (1.0, 1.2, 0.94), 'Chest': (10, 0, -2), 'Head': (-6, 0, 22), 'Pelvis@': (0, -15, -14)})), (220, on(FULL, {'Belly*': (1.28, 1.06, 1.3), 'Head': (-34, 6, 4)})), (420, FULL)], blend=0.1),
    'Break': Clip(800, [(0, on(FULL, {'Chest': (-16, 0, -2), 'Head': (-44, 0, 6)})), (220, on(EMPTY, {'Pelvis@': (0, -16, -4), 'Head': (10, 0, 0)})), (520, on(KNEES, {'Pelvis@': (0, -28, -4)})), (800, KNEES)], blend=0.1),
    'Broken': Clip(2000, [(0, KNEES), (900, PANT), (2000, KNEES)], loop=True, blend=0.1),
    'Rise': Clip(1200, [(0, KNEES), (300, on(KNEES, {'Head': (4, 6, 8), 'Chest': (26, 0, -4)})), (800, on(BRUTE, {'Pelvis@': (0, -13, 0), 'Chest': (34, 0, -3), 'Head': (0, 8, 6), 'Belly*': (0.95, 0.94, 0.9)})), (1200, BRUTE)], blend=0.1),
}



# ---------------------------------------------------------------- the game's own files under names of ours (read in Assets.zip 0.8.3)
def game(path, speed=1.0, loop=False, blend=0.1):
    return {'ThirdPerson': path + '.blockyanim', 'Looping': loop, 'Speed': speed, 'BlendingDuration': blend}


def row(name, path, many, speed=1.0):
    """The variants of one of the game's sets, each by itself: <name>1 from <path>, <name>2 from <path>2 ..."""
    return {'%s%d' % (name, i + 1): game(path + ('' if i == 0 else str(i + 1)), speed) for i in range(many)}


def band():
    """What the band's model adds to the player's (rpg/heroes.json model.sets), for the body of a player, which wears its own."""
    sets = json.load(open(os.path.join(ROOT, 'src/main/resources/rpg/heroes.json'), encoding='utf-8'))['model']['sets']
    out = {}
    for name, clips in sets.items():
        for i, c in enumerate(clips):
            out[name + (str(i + 1) if len(clips) > 1 else '')] = game(c['clip'][:-len('.blockyanim')], c.get('speed', 1.0), c.get('loop', False), c.get('blend', 0.2))
    return out


W, S = 'NPC/Beast/Wolf/Animations/Damage/', 'NPC/Undead/Skeleton/Animations/Damage/'
Z, A = 'NPC/Undead/Zombie/Animations/Damage/', 'NPC/Undead/Zombie_Aberrant_Big/Animations/'
T, P = 'NPC/Intelligent/Trork/Animations/Damage/', 'Characters/Animations/Damage/'

# the set: (the folder of its clips, the game's set it stands on, its clips of ours, the game's under a name of ours)
SETS = {
    'Rpg_Brute': ('Brute', 'Zombie_Default', BRUTE_CLIPS, {**row('Hurt', A + 'Damage/Hurt', 3), 'HurtHeavy': game(A + 'Damage/Hurt2', 0.7), 'Getup': game(A + 'Default/Spawn', 1.15, blend=0.3)}),
    'Rpg_Wolf': ('Wolf', 'Wolf_Black_Default', {}, {**row('Hurt', W + 'Hurt', 5), 'HurtHeavy': game(W + 'Hurt3', 0.7)}),
    'Rpg_Archer': ('Archer', 'Skeleton_Bow', {}, {**row('Hurt', S + 'Hurt', 4), **row('HurtHeavy', S + 'Hurt_Heavy', 4)}),
    'Rpg_Zombie': ('Zombie', 'Zombie_Default', {}, {**row('Hurt', Z + 'Hurt', 4), **row('HurtHeavy', Z + 'Hurt_Heavy', 4)}),
    'Rpg_Trork': ('Trork', 'Trork_Axe', {}, {**row('Hurt', T + 'Hurt', 2), **row('HurtHeavy', P + 'Fall/Hurt_Fall', 2, 0.85)}),
    'Rpg_Band': ('Band', 'Default', {}, {**row('Hurt', P + 'Default/Hurt', 4), **band()}),
}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1)
        f.write('\n')


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else ROOT
    for name, (folder, parent, clips, games) in SETS.items():
        a = {}
        for c, clip in clips.items():
            path = 'NPC/FragmentRPG/%s/%s.blockyanim' % (folder, c)
            write(os.path.join(root, 'assets/Common', path), clip.json())
            a[c] = {'ThirdPerson': path, 'Looping': clip.loop, 'Speed': 1.0, 'BlendingDuration': clip.blend}
        a.update(games)
        write(os.path.join(root, 'assets/Server/Item/Animations/FragmentRPG', name + '.json'), {'Parent': parent, 'Animations': a})
        print('%s: %d clips of ours, %d of the game\'s, Parent %s' % (name, len(clips), len(games), parent))


if __name__ == '__main__':
    main()
