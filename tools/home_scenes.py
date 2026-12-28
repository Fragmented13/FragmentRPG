#!/usr/bin/env python3
"""
What he sees as he comes home (Dec 25, 2026): silent scenes of about five seconds, on the lawn between the gate's steps and the fire, seen in passing. No word is said, nothing
waits for him, and none comes twice before he has seen every one that can come (world/HomeScenes.java plays them).

  python3 tools/home_scenes.py         writes src/main/resources/rpg/home_scenes.json
  python3 tools/home_scenes.py check   says whether it is as written

A scene: when it may come (won, lost, any, first), from which stage of the home on (somebody in it has to live there), how long it lasts, and its cast. Everybody has keys:
at so many ms they are at x, z (the way he comes runs along x 0.5 from z -19 down to the fire at z -3; east, +x, is on his left hand), so high over the ground, looking at a
place or along their way, in a motion (tools/base_clips.py's by its bare name, Rpg_Folk's or a hero's own by role), holding something. Between two keys they walk or run in a
straight line, or fly in an arc. Whoever rides somebody goes where they go.
"""
import json
import math
import os
import sys

import base_clips
import folk_clips

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources', 'rpg')
OWN = ('sit', 'watch', 'talk', 'victory', 'idle')             # a hero's own, by role
HIM = 'him'                                                   # to look at: wherever he is
FIRE = (.5, -2.5)
SCENES = []
CHEER = 'SFX_Rpg_Victory_Small'


def scene(key, when, ms, cast, since=1, pieces=(), sounds=()):
    """pieces: (ms, model, clip, how long it stays, x, z, height, on whom or None); sounds: (ms, event, x, z)."""
    for who, keys in cast.items():
        assert keys[0]['t'] == 0 and all(a['t'] < b['t'] for a, b in zip(keys, keys[1:])), (key, who, 'keys out of order')
    SCENES.append({'key': key, 'when': when, 'since': since, 'ms': ms, 'cast': cast,
                   'pieces': [dict({'t': p[0], 'model': p[1], 'clip': p[2], 'ms': p[3], 'x': p[4], 'z': p[5], 'y': p[6]}, **({'on': p[7]} if len(p) > 7 else {})) for p in pieces],
                   'sounds': [{'t': s[0], 'sound': s[1], 'x': s[2], 'z': s[3]} for s in sounds]})


def at(t, x, z, look=None, clip=None, holds=None, y=None, arc=None, rides=None):
    """One key. look: a place or HIM; None: along the way they go (or as they stood). clip None: goes on with the last, '' : on their own feet."""
    k = {'t': t, 'x': round(x, 2), 'z': round(z, 2)}
    if look is not None:
        k['look'] = look if look == HIM else [round(look[0], 2), round(look[1], 2)]
    if clip is not None:
        k['clip'] = clip if clip == '' or clip in OWN else 'Rpg_Base:' + clip if clip in base_clips.CLIPS else 'Rpg_Folk:' + clip
        assert clip == '' or clip in OWN or clip in base_clips.CLIPS or clip in folk_clips.CLIPS, clip
    for n, v in (('holds', holds), ('y', y), ('arc', arc), ('rides', rides)):
        if v is not None:
            k[n] = v
    return k


def stands(x, z, look, clip, holds=''):
    return [at(0, x, z, look, clip, holds)]


# ================================================================ after a land that was won

# Barnaby runs round the lawn with Linnet on his shoulders
scene('shoulders', ['won'], 5400, {
    'Barnaby': [at(0, 6.6, -10.0, None, 'Bears', ''), at(1250, 1.6, -7.4), at(2400, -3.6, -7.6), at(3800, -7.2, -9.8), at(4500, -5.4, -10.0), at(4700, -5.4, -10.0, HIM, 'watch')],
    'Linnet': [at(0, 6.6, -10.0, None, 'Rides', '', rides='Barnaby'), at(4500, -4.4, -10.2, HIM, 'Clap', y=0)],
    'Cobb': stands(-3.0, -9.4, (0, -8), 'Clap'), 'Nell': stands(3.4, -9.6, (1, -8), 'Hop')}, sounds=[(300, CHEER, 0, -9)])

# four of them throw Quince into the air, three times
T, CX, CZ = 900, 4.4, -9.6
scene('toss', ['won'], 5200, {
    **{w: [at(0, CX + 1.25 * math.cos(a), CZ + 1.25 * math.sin(a), (CX, CZ), 'Heave', ''), at(3 * T + 150, CX + 1.25 * math.cos(a), CZ + 1.25 * math.sin(a), HIM, 'Clap')]
       for w, a in (('Barnaby', .8), ('Hester', 2.35), ('Otto', 3.9), ('Nell', 5.5))},
    'Quince': [at(0, CX, CZ, (CX, 9), 'Flung', '', y=.9)] + [k for n in range(3) for k in (at(n * T + 240, CX, CZ, None, None, y=.9), at(n * T + T - 20, CX, CZ, None, None, y=.9 if n < 2 else 0, arc=1.7))][:-1]
              + [at(3 * T - 20, CX, CZ, None, None, y=0, arc=1.7), at(3 * T + 60, CX, CZ, HIM, 'Nods'), at(3 * T + 1500, CX, CZ, HIM, 'Bow')]},
    pieces=[(3 * T + 60, 'Rpg_Worn_Dizzy', 'Loop', 1500, CX, CZ, 1.75, 'Quince')], sounds=[(200, CHEER, CX, CZ)] + [(240 + n * T, 'SFX_Rpg_Form_Leap', CX, CZ) for n in range(3)])


def ring(who, cx, cz, r, ms, turns, clip='Ring'):
    out = {}
    for k, w in enumerate(who):
        keys = []
        n = int(ms / 350)
        for i in range(n + 1):
            a = 2 * math.pi * (k / len(who) + turns * i / n)
            keys.append(at(int(i * ms / n), cx + r * math.cos(a), cz + r * math.sin(a), (cx, cz), clip if i == 0 else None, '' if i == 0 else None))
        out[w] = keys + [at(ms + 200, keys[-1]['x'], keys[-1]['z'], HIM, 'Clap')]
    return out


# hand in hand round nothing at all
scene('ring', ['won'], 5600, ring(['Nell', 'Cobb', 'Linnet', 'Hester', 'Barnaby'], -4.8, -9.6, 1.55, 4200, .75), sounds=[(200, CHEER, -4.8, -9.6)])

# two rows at the foot of the steps, and he walks through between them
scene('rows', ['won'], 6500, {w: [at(0, x, z, (0.5, z), 'Clap', ''), at(5200, x, z, HIM, 'watch')] for w, x, z in (('Otto', 2.7, -12.0), ('Hester', 2.7, -10.6), ('Cobb', 2.7, -9.2), ('Nell', -1.7, -12.0), ('Barnaby', -1.7, -10.6), ('Linnet', -1.7, -9.2))},
      sounds=[(100, CHEER, .5, -11)])

# they bow, one after another, and the last goes too deep
scene('bows', ['won'], 5600, {
    **{w: [at(0, x, -8.6, HIM, 'watch', ''), at(300 + 420 * k, x, -8.6, HIM, 'Bow'), at(300 + 420 * k + 2350, x, -8.6, HIM, 'watch')] for k, (w, x) in enumerate((('Otto', 5.6), ('Hester', 4.4), ('Cobb', 3.2), ('Linnet', -2.2), ('Quince', -3.4)))},
    'Barnaby': [at(0, -4.8, -8.6, HIM, 'watch', ''), at(2400, -4.8, -8.6, HIM, 'Bow'), at(3300, -4.8, -8.6, HIM, 'Tumble'), at(4700, -4.8, -8.6, HIM, 'Sat')]}, sounds=[(3750, 'SFX_Rpg_Stuff_Wood', -4.8, -8.6)])

# Quince sends three lights up, and Nell jumps after each
scene('lights', ['won'], 5400, {
    'Quince': [at(0, -3.6, -9.4, (-5.5, -11), 'victory', 'own'), at(4600, -3.6, -9.4, HIM, 'Bow')],
    'Nell': [at(0, -6.8, -8.6, (-5.2, -10.4), 'Hop', ''), at(4200, -6.8, -8.6, (-5.2, -10.4), 'Yawn')], 'Cobb': stands(-7.8, -10.2, (-5, -10.4), 'Clap')},
    pieces=[(300, 'Rpg_Moment_Level_Mage', 'Play', 2200, -5.2, -10.8, 0), (1500, 'Rpg_Moment_Level_Healer', 'Play', 2200, -6.2, -11.6, 0), (2700, 'Rpg_Moment_Level_Warrior', 'Play', 2200, -4.6, -11.9, 0)],
    sounds=[(300, 'SFX_Rpg_Level', -5, -11), (1500, 'SFX_Rpg_Level', -6, -11), (2700, 'SFX_Rpg_Level', -5, -12)])

# Amos lays the run's stone, and the others look on
scene('stone', ['won'], 5200, {
    'Amos': [at(0, 2.4, -11.4, (1.2, -11.2), 'watch', ''), at(500, 2.4, -11.4, (1.2, -11.2), 'Kneel'), at(3100, 2.4, -11.4, HIM, 'Nod'), at(4600, 2.4, -11.4, HIM, 'watch')],
    'Otto': [at(0, 3.8, -10.4, (1.4, -11.2), 'watch', 'own'), at(3200, 3.8, -10.4, HIM, 'Nod')], 'Linnet': [at(0, 3.4, -12.6, (1.4, -11.2), 'watch', ''), at(3300, 3.4, -12.6, HIM, 'Clap')]}, sounds=[(1500, 'SFX_Rpg_Map_Stone', 1.4, -11.2)])

# Hester runs a round of the lawn with a banner over her head, two behind her
scene('banner', ['won'], 5400, {
    'Hester': [at(0, 7.0, -6.2, None, 'Haul', ''), at(1050, 3.2, -6.8), at(2200, 2.8, -10.6), at(3000, 5.4, -11.4), at(3900, 7.0, -9.4), at(4200, 6.4, -8.8, HIM, 'victory', 'own')],
    'Nell': [at(0, 8.0, -5.8, None, '', ''), at(300, 8.0, -5.8), at(1500, 3.6, -6.0), at(2700, 3.0, -10.0), at(3500, 5.0, -11.4), at(3700, 5.0, -11.4, HIM, 'Hop')],
    'Barnaby': [at(0, 8.2, -7.0, None, '', ''), at(600, 8.2, -7.0), at(1900, 4.4, -6.6), at(3100, 3.6, -9.6), at(3300, 3.6, -9.6, HIM, 'Clap')]},
    pieces=[(0, 'Rpg_Moment_Standard', 'Loop', 5300, 0, 0, .55, 'Hester')], sounds=[(400, CHEER, 4, -9)])

# Barnaby tells how large it was, and nobody believes him
scene('large', ['won', 'any'], 5600, {
    'Barnaby': [at(0, 4.2, -9.2, (3.0, -8.2), 'watch', ''), at(300, 4.2, -9.2, (3.0, -8.2), 'Wide'), at(3600, 4.2, -9.2, HIM, 'Wide')],
    'Cobb': [at(0, 2.6, -8.6, (4.2, -9.2), 'watch', ''), at(2200, 2.6, -8.6, (4.2, -9.2), 'Sigh')], 'Hester': [at(0, 3.6, -7.4, (4.2, -9.2), 'watch', 'own'), at(2700, 3.6, -7.4, (4.2, -9.2), 'Sigh')]})

# ================================================================ after a land that was lost

# Cobb comes to meet him with a bowl
scene('bowl', ['lost'], 6200, {'Cobb': [at(0, -6.4, -6.2, None, 'Tray', 'Rpg_Base_Bowl'), at(200, -6.4, -6.2), at(2100, -1.7, -9.0), at(2200, -1.7, -9.0, HIM, 'Offer')]})

# at the fire they move closer together, and one of them shows him the place
scene('room', ['lost'], 5600, {
    'Hester': [at(0, 3.7, -5.0, FIRE, 'sit', ''), at(1200, 3.7, -5.0, FIRE, 'watch'), at(1500, 3.7, -5.0), at(2300, 3.2, -6.6, HIM, 'Give'), at(4300, 3.2, -6.6, FIRE, 'watch')],
    'Otto': [at(0, -2.7, -5.0, FIRE, 'sit', ''), at(1700, -2.7, -5.0, HIM, 'sit')], 'Nell': [at(0, -2.7, -2.0, FIRE, 'sit', ''), at(2000, -2.7, -2.0, HIM, 'sit')]})

# a log for the fire, and it catches
scene('log', ['lost'], 5600, {
    'Barnaby': [at(0, 6.4, -7.2, None, 'Haul', ''), at(1900, 2.0, -4.6), at(2000, 2.0, -4.6, FIRE, 'Kneel'), at(4600, 2.0, -4.6, HIM, 'Nod')], 'Quince': [at(0, -2.7, -5.0, FIRE, 'sit', '')]},
    pieces=[(0, 'Rpg_Base_Log', 'Idle', 2500, 0, 0, 1.42, 'Barnaby'), (2900, 'Rpg_Moment_Is_Embers', 'Loop', 2600, .5, -2.5, .5)], sounds=[(2900, 'SFX_Rpg_Burn_On', .5, -2.5)])

# a hand on a shoulder
scene('hand', ['lost'], 5600, {
    'Hester': [at(0, 4.4, -8.4, (5.5, -14), 'Sigh', ''), at(2300, 4.4, -8.4, None, 'watch'), at(4300, 4.4, -8.4, HIM, 'Nod')],
    'Otto': [at(0, 6.6, -6.2, None, '', ''), at(1300, 5.35, -8.3, (4.4, -8.4), ''), at(1450, 5.35, -8.3, (5.4, -14), 'Pat'), at(4400, 5.35, -8.3, HIM, 'watch')]})

# Otto walks down beside him, the shield toward the dark
scene('beside', ['lost'], 6400, {'Otto': [at(0, 2.9, -12.6, (20, -12), 'watch', 'own'), at(1500, 2.9, -12.6, None, ''), at(5300, 2.9, -5.6), at(5400, 2.9, -5.6, HIM, 'Nod')], 'Nell': [at(0, -2.4, -12.4, (-20, -12), 'watch', 'own'), at(1700, -2.4, -12.4, None, ''), at(5500, -2.4, -6.6), at(5600, -2.4, -6.6, HIM, 'watch')]})

# four of them, arm in arm
scene('arms', ['lost'], 6000, {w: stands(x, -8.2, HIM, 'Sway') for w, x in (('Cobb', -5.7), ('Linnet', -4.85), ('Nell', -4.0), ('Barnaby', -3.15))})

# Linnet sets a light down for everybody who went out
scene('candles', ['lost'], 6400, {
    'Linnet': [at(0, 2.2, -12.2, (1.6, -12.4), 'Kneel', ''), at(1500, 2.2, -12.2, None, ''), at(2100, 2.2, -10.4, (1.6, -10.6), 'Kneel'), at(3600, 2.2, -10.4, None, ''), at(4200, 2.2, -8.6, (1.6, -8.8), 'Kneel'), at(6100, 2.2, -8.6, HIM, 'watch')]},
    pieces=[(700, 'Rpg_Moment_Lamplight', 'Loop', 5600, 1.5, -12.4, 0), (2900, 'Rpg_Moment_Lamplight', 'Loop', 3400, 1.5, -10.6, 0), (5000, 'Rpg_Moment_Lamplight', 'Loop', 1400, 1.5, -8.8, 0)])

# Quince reads the end aloud, does not like it, and turns back a page
scene('page', ['lost', 'any'], 5600, {
    'Quince': [at(0, -3.6, -8.6, (-4.6, -7.6), 'Read', 'Rpg_Base_Book'), at(2300, -3.6, -8.6, (-4.6, -7.6), 'Sigh'), at(4600, -3.6, -8.6, (-4.6, -7.6), 'Read')],
    'Amos': [at(0, -5.4, -7.8, (-3.6, -8.6), 'Cross', '')], 'Nell': [at(0, -5.0, -6.6, (-3.6, -8.6), 'Cross', '')]})

# ================================================================ any time

# Kit has the book, and Quince wants it back
scene('chase', ['any', 'won'], 5400, {
    'Kit': [at(0, 5.6, -7.4, None, '', 'Rpg_Base_Book'), at(1100, 5.2, -11.2), at(2300, -.2, -10.4), at(3700, -6.4, -9.2), at(4400, -7.2, -6.8, HIM, 'Bow')],
    'Quince': [at(0, 7.2, -6.2, None, '', ''), at(300, 7.2, -6.2), at(1500, 5.8, -10.6), at(2800, .4, -9.8), at(4300, -5.6, -9.6), at(4400, -5.6, -9.6, None, 'Sigh')]}, since=2)

# Yarrow is asleep on her feet, and Linnet is there in time
scene('asleep', ['any', 'lost'], 5600, {
    'Yarrow': [at(0, 4.4, -9.0, HIM, 'Nods', '')],
    'Linnet': [at(0, 7.4, -7.4, (4.4, -9.0), 'watch', ''), at(900, 7.4, -7.4, None, ''), at(2000, 5.35, -8.9), at(2100, 5.35, -8.9, HIM, 'Pat')]}, since=3)

# a loaf goes from hand to hand
LOAF = 'Rpg_Moment_Loot_Bread'
scene('loaf', ['any', 'won'], 5200, {
    'Hester': [at(0, 6.2, -9.2, (3.2, -10.4), 'watch', 'Rpg_Base_Bread'), at(400, 6.2, -9.2, (3.2, -10.4), 'Throw'), at(960, 6.2, -9.2, None, None, ''), at(1500, 6.2, -9.2, (3.2, -10.4), 'watch')],
    'Nell': [at(0, 3.2, -10.4, (6.2, -9.2), 'watch', ''), at(1000, 3.2, -10.4, (6.2, -9.2), 'Catch'), at(1560, 3.2, -10.4, None, None, 'Rpg_Base_Bread'), at(2300, 3.2, -10.4, (-3.4, -9.4), 'Throw'), at(2860, 3.2, -10.4, None, None, ''), at(3500, 3.2, -10.4, HIM, 'watch')],
    'Barnaby': [at(0, -3.4, -9.4, (3.2, -10.4), 'watch', ''), at(3100, -3.4, -9.4, (3.2, -10.4), 'Catch'), at(3660, -3.4, -9.4, None, None, 'Rpg_Base_Bread'), at(4500, -3.4, -9.4, HIM, 'watch')]},
    sounds=[(960, 'SFX_Rpg_Form_Leap', 6.2, -9.2), (2860, 'SFX_Rpg_Form_Leap', 3.2, -10.4)])

# they hide, and he is not surprised at all
scene('boo', ['any', 'won'], 5200, {w: [at(0, x, z, HIM, 'Duck', ''), at(1700 + d, x, z, HIM, 'Boo'), at(3400 + d, x, z, HIM, 'Clap')] for w, x, z, d in (('Nell', 5.6, -6.6, 0), ('Barnaby', -6.0, -6.4, 160), ('Cobb', 2.4, -7.0, 60), ('Linnet', -2.0, -7.2, 260))},
      sounds=[(1800, CHEER, 1, -7)])

# Nell shows Otto the blow he taught her, and it takes her along
scene('lesson', ['any', 'won', 'lost'], 6400, {
    'Nell': [at(0, 4.4, -9.8, (4.4, -14), 'Drill', 'own'), at(2050, 4.4, -9.8, (4.4, -14), 'Tumble'), at(3500, 4.4, -9.8, (4.4, -14), 'Sat', ''), at(5000, 4.4, -9.8, HIM, 'Hop')],
    'Otto': [at(0, 6.2, -9.0, (4.4, -9.8), 'watch', 'own'), at(3100, 6.2, -9.0, None, ''), at(3700, 5.3, -9.5, (4.4, -9.8), 'Give'), at(5200, 5.3, -9.5, HIM, 'Nod')]}, sounds=[(2650, 'SFX_Rpg_Stuff_Wood', 4.4, -9.8)])

# two carry a trunk across the lawn, and Cobb is in the way
scene('trunk', ['any', 'lost', 'won'], 5600, {
    'Barnaby': [at(0, 7.2, -7.8, None, 'Haul', ''), at(4800, -6.6, -7.6), at(4900, -6.6, -7.6, None, 'Haul')],
    'Otto': [at(0, 9.6, -8.0, None, 'Haul', ''), at(4800, -4.2, -7.7), at(4900, -4.2, -7.7, (-9, -7.6), 'Haul')],
    'Cobb': [at(0, 3.4, -6.9, (3.4, -2), 'watch', ''), at(900, 3.4, -6.9, (8, -7.8), 'watch'), at(1250, 3.4, -6.9, None, 'Duck'), at(2800, 3.4, -6.9, (-3, -7.6), 'Sigh')]},
    pieces=[(0, 'Rpg_Base_Trunk', 'Idle', 5600, 0, 0, 1.42, 'Barnaby')])

# he tastes, and it was the pepper
scene('pepper', ['any', 'lost'], 5200, {
    'Cobb': [at(0, -4.4, -8.4, (-3.4, -9.2), 'Offer', 'Rpg_Base_Ladle'), at(900, -4.4, -8.4, (-3.4, -9.6), 'Sneeze'), at(3300, -4.4, -8.4, HIM, 'Sigh')],
    'Quince': [at(0, -2.8, -9.8, (-4.4, -8.4), 'Read', 'Rpg_Base_Book'), at(2000, -2.8, -9.8, (-4.4, -8.4), 'Duck', ''), at(3300, -2.8, -9.8, (-4.4, -8.4), 'Sigh')]},
    pieces=[(1950, 'Rpg_Base_Papers', 'Play', 2600, -2.9, -9.7, 0)], sounds=[(1950, 'SFX_Rpg_Form_Leap', -4, -9)])

# one yawns, and then the next
scene('yawns', ['any', 'lost'], 5800, {w: [at(0, x, z, HIM, 'watch', ''), at(400 + 1100 * k, x, z, HIM, 'Yawn'), at(3100 + 1100 * k, x, z, HIM, 'Nods')] for k, (w, x, z) in enumerate((('Amos', 5.4, -8.8), ('Nell', 4.0, -8.2), ('Barnaby', 2.7, -8.8)))})

# ================================================================ the first time of all

scene('first', ['first'], 6200, {w: [at(0, x, z, HIM, 'watch', ''), at(500 + 450 * k, x, z, HIM, 'Wave'), at(500 + 450 * k + 2200, x, z, HIM, 'watch')] for k, (w, x, z) in enumerate((('Otto', 2.6, -11.4), ('Barnaby', -1.8, -10.8), ('Cobb', 3.6, -8.6), ('Quince', -3.4, -8.2), ('Nell', 5.4, -7.4)))})


def text():
    head = "What he sees as he comes home, silent, about five seconds each: written by tools/home_scenes.py (its description says what the words mean); change that and run it again."
    return '{\n  "about": %s,\n  "scenes": [\n    %s\n  ]\n}\n' % (json.dumps(head), ',\n    '.join(json.dumps(s, separators=(', ', ': ')) for s in SCENES))


if __name__ == '__main__':
    f = os.path.join(ROOT, 'home_scenes.json')
    if sys.argv[1:] == ['check']:
        same = os.path.exists(f) and open(f, encoding='utf-8').read() == text()
        print('the scenes at home: ' + ('as written' if same else 'home_scenes.json differs from what tools/home_scenes.py writes'))
        sys.exit(0 if same else 1)
    with open(f, 'w', encoding='utf-8', newline='\n') as o:
        o.write(text())
    print(len(SCENES), 'scenes:', {w: sum(w in s['when'] for s in SCENES) for w in ('won', 'lost', 'any', 'first')}, os.path.getsize(f), 'bytes')
