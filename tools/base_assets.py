#!/usr/bin/env python3
"""
What the base needs of the game's own kinds of files (Dec 25, 2026), beside its blocks (design/render/base7.py) and what is held (design/render/base7_hands.py):

  assets/Server/Item/Animations/FragmentRPG/Rpg_Base.json      its people's motions, as an item's set (base_clips.py)
  assets/Common/NPC/FragmentRPG/Base/Clips/<Clip>.blockyanim   the motions
  assets/Server/Item/Items/FragmentRPG/Base/Rpg_Base_*.json    what they hold
  assets/Server/NPC/Roles/FragmentRPG/Base/Rpg_Base_Dummy.json the dummy of the yard
  assets/Server/Particles/FragmentRPG/Rpg_Base_Dust.*          the dust where something goes up
  assets/Server/Languages/en-US/fragmentrpg.lang               their names, between two marks

  python3 tools/base_assets.py          writes them
  python3 tools/base_assets.py check    says what differs; exit 1 if anything does
"""
import json
import os
import sys

import base_clips as C

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SET = 'assets/Server/Item/Animations/FragmentRPG/Rpg_Base.json'
CLIPS = 'NPC/FragmentRPG/Base/Clips'
ITEMS = 'assets/Server/Item/Items/FragmentRPG/Base'
LANG = 'assets/Server/Languages/en-US/fragmentrpg.lang'
MARKS = ('# the people of the base (written by tools/base_assets.py)', '# end of the people of the base')
# what is held: our model, a thing of the game's whose icon and way of being carried it has, its name
HELD = {'Book': ('Weapon_Staff_Wood', 'Staff', 'An open book'), 'Ladle': ('Weapon_Club_Cobalt', 'Club', 'A ladle'), 'Bowl': ('Weapon_Club_Cobalt', 'Club', 'A bowl of soup'), 'Bread': ('Weapon_Club_Cobalt', 'Club', 'A heel of bread'),
        'Flask': ('Weapon_Club_Cobalt', 'Club', 'A flask'), 'Rod': ('Weapon_Staff_Wood', 'Staff', 'A fishing rod')}


def text(o):
    return json.dumps(o, indent=2) + '\n'


def dust():
    """A puff where a layer is laid: eleven tufts thrown up and out, sand and chalk, gone within a second. The wisp is the chimneys' own (walk_assets.py)."""
    puff = {'Shape': 'Sphere', 'EmitOffset': {'X': {'Min': 0.0, 'Max': 0.5}, 'Y': {'Min': 0.0, 'Max': 0.3}, 'Z': {'Min': 0.0, 'Max': 0.5}}, 'TotalParticles': {'Min': 9, 'Max': 11}, 'MaxConcurrentParticles': 12,
            'ParticleLifeSpan': {'Min': 0.55, 'Max': 1.0}, 'SpawnRate': {'Min': 200.0, 'Max': 200.0}, 'SpawnBurst': True,
            'InitialVelocity': {'Yaw': {'Min': 0.0, 'Max': 360.0}, 'Pitch': {'Min': 8.0, 'Max': 62.0}, 'Speed': {'Min': 1.4, 'Max': 3.0}}, 'ParticleRotationInfluence': 'Billboard',
            'Attractors': [{'LinearAcceleration': {'X': 0.0, 'Y': -1.6, 'Z': 0.0}}, {'DampingMultiplier': {'X': 0.93, 'Y': 0.93, 'Z': 0.93}}], 'RenderMode': 'BlendLinear', 'LightInfluence': 1.0, 'LinearFiltering': True,
            'Particle': {'Texture': 'Particles/FragmentRPG/Rpg_Wisp.png', 'SoftParticles': 'Enable', 'UVOption': 'RandomFlipU', 'ScaleRatioConstraint': 'OneToOne', 'FrameSize': {'Width': 32, 'Height': 32},
                         'InitialAnimationFrame': {'Scale': {'X': {'Min': 0.35, 'Max': 0.6}}, 'Rotation': {'Z': {'Min': 0.0, 'Max': 360.0}}, 'Color': '#d9c39a', 'Opacity': 0.0, 'FrameIndex': {'Min': 0, 'Max': 1}},
                         'Animation': {'0': {'Scale': {'X': {'Min': 0.5, 'Max': 0.5}}, 'Opacity': 0.0}, '12': {'Scale': {'X': {'Min': 1.0, 'Max': 1.0}}, 'Opacity': 0.75}, '50': {'Scale': {'X': {'Min': 1.7, 'Max': 1.7}}, 'Opacity': 0.5},
                                       '100': {'Scale': {'X': {'Min': 2.4, 'Max': 2.4}}, 'Opacity': 0.0}}}}
    system = {'Spawners': [{'SpawnerId': 'Rpg_Base_Dust'}], 'LifeSpan': 1.4, 'CullDistance': 90, 'BoundingRadius': 4.0, 'IsImportant': False}
    return {'assets/Server/Particles/FragmentRPG/Rpg_Base_Dust.particlespawner': text(puff), 'assets/Server/Particles/FragmentRPG/Rpg_Base_Dust.particlesystem': text(system)}


def files():
    out = {}
    for n, c in C.CLIPS.items():
        out['assets/Common/%s/%s.blockyanim' % (CLIPS, n)] = json.dumps(c.json()) + '\n'
    out[SET] = text({'Parent': 'Default', 'Animations': {n: {'ThirdPerson': '%s/%s.blockyanim' % (CLIPS, n), 'Looping': c.loop, 'Speed': 1.0, 'BlendingDuration': c.blend} for n, c in C.CLIPS.items()}})
    for n, (like, moves, _name) in HELD.items():
        out['%s/Rpg_Base_%s.json' % (ITEMS, n)] = text({'TranslationProperties': {'Name': 'fragmentrpg.item.rpg_base_%s.name' % n.lower()}, 'Quality': 'Common', 'MaxStack': 1, 'Icon': 'Icons/ItemsGenerated/%s.png' % like,
                                                        'Model': 'Items/FragmentRPG/Base/%s.blockymodel' % n, 'Texture': 'Items/FragmentRPG/Base/%s.png' % n, 'PlayerAnimationsId': moves})
    out['assets/Server/NPC/Roles/FragmentRPG/Base/Rpg_Base_Dummy.json'] = text(
        {'Type': 'Generic', 'Appearance': 'Rpg_Base_Dummy', 'NameTranslationKey': 'fragmentrpg.base.dummy.name', 'MaxHealth': 100, 'AttitudeGroup': 'Empty', 'DefaultPlayerAttitude': 'Ignore', 'DefaultNPCAttitude': 'Ignore', 'DropList': 'Empty',
         'KnockbackScale': 0.0, 'IsMemory': False, 'BreathesInWater': True, 'MotionControllerList': [{'Type': 'Walk', 'MaxWalkSpeed': 5, 'Gravity': 10, 'MaxFallSpeed': 8, 'Acceleration': 10}], 'Instructions': [{}]})
    out.update(dust())
    with open(os.path.join(ROOT, LANG), encoding='utf-8') as f:
        lines = f.read().rstrip('\n').split('\n')
    block = [MARKS[0], 'base.dummy.name = A dummy'] + ['item.rpg_base_%s.name = %s' % (n.lower(), h[2]) for n, h in HELD.items()] + [MARKS[1]]
    if MARKS[0] in lines:
        a, b = lines.index(MARKS[0]), lines.index(MARKS[1])
        lines[a:b + 1] = block
    else:
        lines += [''] + block
    out[LANG] = '\n'.join(lines) + '\n'
    return out


if __name__ == '__main__':
    made = files()
    stray = []
    folder = 'assets/Common/' + CLIPS
    if os.path.isdir(os.path.join(ROOT, folder)):
        stray = ['%s/%s' % (folder, n) for n in sorted(os.listdir(os.path.join(ROOT, folder))) if '%s/%s' % (folder, n) not in made]
    if sys.argv[1:] == ['check']:
        wrong = ['not made by this: ' + s for s in stray]
        for path, t in made.items():
            full = os.path.join(ROOT, path)
            if not os.path.exists(full) or open(full, encoding='utf-8').read() != t:
                wrong.append('differs: ' + path)
        print('\n'.join(wrong) if wrong else '%d files as they are written' % len(made))
        sys.exit(1 if wrong else 0)
    for s in stray:
        os.remove(os.path.join(ROOT, s))
    for path, t in made.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'w', encoding='utf-8', newline='\n') as f:
            f.write(t)
    print('%d files written' % len(made))
