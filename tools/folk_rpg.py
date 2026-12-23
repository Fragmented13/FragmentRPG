#!/usr/bin/env python3
"""
The people of the road as the game's own assets, made from rpg/folk.json (Dec 22, 2026).

A person is made as the band's are (heroes_rpg.py): a model asset whose Parent is Rpg_Hero, which is the player's body with the
clips of talk and rest added, dressed in the game's pieces and ours, and a role that has no mind of its own. A creature is a role
of the same kind that wears a model of the game's, or one of ours (the hand under the Bone Heap, the Trorks' dice, the bridge keeper's rope).

Writes, and nothing else in these folders is anybody else's:
  assets/Server/Models/FragmentRPG/Folk/Rpg_Folk_<Who>.json           a person's model, a creature's of ours
  assets/Server/NPC/Roles/FragmentRPG/Folk/Rpg_Folk_<Who>.json        everybody's role
  assets/Server/Item/Items/FragmentRPG/Folk/<item>.json               what they hold that is ours
  assets/Server/Item/Animations/FragmentRPG/Rpg_Folk.json             our clips for the player's body, as an item's set (folk_clips.py)
  assets/Common/NPC/FragmentRPG/Folk/Clips/<Clip>.blockyanim          the clips
  assets/Server/Languages/en-US/fragmentrpg.lang                      the block of names between the two marks

Which files of the game's a worn piece is: tools/heroes_wardrobe.json, and for what the band does not wear tools/folk_wardrobe.json,
which `known` fills from the lists read out of Assets.zip on Dec 21 (a piece read in one colour is there in every colour of its
set that was read), and `read` asks a real Assets.zip about on a machine that has the game.

  python3 tools/folk_rpg.py                     writes the files
  python3 tools/folk_rpg.py check               says what differs from what would be written; exit 1 if anything does
  python3 tools/folk_rpg.py known <pieces.json> fills folk_wardrobe.json from pieces read before
  python3 tools/folk_rpg.py read <Assets.zip>   the same from the game itself; refuses a piece it does not have
"""
import json
import os
import sys

import folk_clips as C
import heroes_rpg as H

ROOT = H.ROOT
DATA = os.path.join(ROOT, 'src/main/resources/rpg/folk.json')
EXTRA = os.path.join(ROOT, 'tools/folk_wardrobe.json')
MODELS = 'assets/Server/Models/FragmentRPG/Folk'
ROLES = 'assets/Server/NPC/Roles/FragmentRPG/Folk'
ITEMS = 'assets/Server/Item/Items/FragmentRPG/Folk'
SET = 'assets/Server/Item/Animations/FragmentRPG/Rpg_Folk.json'
WORN = 'NPC/FragmentRPG/Folk'                   # under assets/Common
CLIPS = WORN + '/Clips'
HELD = 'Items/FragmentRPG/Folk'
MARKS = ('# the people of the road (written by tools/folk_rpg.py from rpg/folk.json)', '# end of the people of the road')


def text(o):
    return json.dumps(o, indent=2) + '\n'


def wanted(data):
    """Every key of the wardrobes the people need, as heroes_rpg.wanted has them."""
    out = []
    for p in data['people'].values():
        for field, spec in p['skin'].items():
            out.append('%s %s' % (field, spec + '.' + H.tone(p) if field in H.SKIN_TONED else spec))
        out += p.get('also', []) + ['back ' + o['on'] for o in p.get('ours', []) if isinstance(o, dict)]
    return sorted(set(out))


def pieces():
    out = dict(H.load(H.WARDROBE)['pieces'])
    if os.path.exists(EXTRA):
        out.update({k: {a: b for a, b in v.items() if a != 'from'} for k, v in H.load(EXTRA)['pieces'].items()})
    return out


def known(path, data):
    """The pieces the band does not wear, from a list read before: as it was read, or, a piece read in one colour, in another colour of the same set."""
    had, read = H.load(H.WARDROBE)['pieces'], H.load(path)
    tints = {}
    for v in read.values():
        if 'GradientSet' in v:
            tints.setdefault(v['GradientSet'], set()).add(v['GradientId'])
    out, wrong = {}, []
    for key in wanted(data):
        if key in had:
            continue
        if key in read:
            out[key] = dict(read[key], **{'from': 'read'})
            continue
        kind, spec = key.split(' ', 1)
        part, colour = spec.split('.')[:2]
        like = [v for k, v in sorted(read.items()) if k.startswith('%s %s.' % (kind, part)) and colour in tints.get(v.get('GradientSet'), ())]
        if like:
            out[key] = dict(like[0], GradientId=colour, **{'from': 'the piece read in another colour'})
        else:
            wrong.append(key)
    if wrong:
        raise SystemExit('never read: ' + ', '.join(wrong))
    return out


def attachments(person, table):
    out = []
    for field in H.PARTS:
        if field == 'bodyCharacteristic' or field not in person['skin']:
            continue
        spec = person['skin'][field]
        out.append(table['%s %s' % (field, spec + '.' + H.tone(person) if field in H.SKIN_TONED else spec)])
    out += [table[a] for a in person.get('also', [])]
    for o in person.get('ours', []):
        if isinstance(o, dict):                      # paint of ours on a model of the game's
            out.append({'Model': table['back ' + o['on']]['Model'], 'Texture': '%s/%s.png' % (WORN, o['paint'])})
        else:
            out.append({'Model': '%s/%s.blockymodel' % (WORN, o), 'Texture': '%s/%s.png' % (WORN, o)})
    return out


def person_model(p, table):
    body, scale = table['bodyCharacteristic ' + p['skin']['bodyCharacteristic']], p.get('scale', 1)
    m = {'Parent': 'Rpg_Hero', 'Model': body['Model'], 'Texture': body['Texture'], 'GradientSet': body['GradientSet'], 'GradientId': body['GradientId'],
         'MinScale': scale, 'MaxScale': scale, 'DefaultAttachments': attachments(p, table)}
    if 'light' in p:
        m['Light'] = p['light']
    return m


def creature_model(who, c):
    """A creature of ours: its model, its box and its own clips."""
    nose, wide, tall = c['box']
    sets = {}
    for name, clip in getattr(C, c['clips']).items():
        sets[name] = {'Animations': [{'Animation': '%s/%s_%s.blockyanim' % (CLIPS, who, name), 'BlendingDuration': clip.blend, 'Looping': clip.loop}]}
    return {'Model': '%s/%s.blockymodel' % (WORN, c['ours']), 'Texture': '%s/%s.png' % (WORN, c['ours']), 'EyeHeight': round(tall * 0.8, 2), 'MinScale': c.get('scale', 1.0), 'MaxScale': c.get('scale', 1.0),
            'HitBox': {'Min': {'X': -wide, 'Y': 0.0, 'Z': -nose}, 'Max': {'X': wide, 'Y': tall, 'Z': nose}}, 'AnimationSets': sets}


def role(who, appearance, hold=None):
    """A role that does nothing of its own: world/Folk.java holds it and moves it."""
    r = {'Type': 'Generic', 'Appearance': appearance, 'NameTranslationKey': 'fragmentrpg.folk.%s.name' % who.lower(), 'MaxHealth': 100, 'AttitudeGroup': 'Empty', 'DefaultPlayerAttitude': 'Ignore',
         'DefaultNPCAttitude': 'Ignore', 'DropList': 'Empty', 'KnockbackScale': 0.0, 'IsMemory': False, 'BreathesInWater': True}
    if hold:
        r['HotbarItems'] = [hold]
    r['MotionControllerList'] = [{'Type': 'Walk', 'MaxWalkSpeed': 5, 'Gravity': 10, 'MaxFallSpeed': 8, 'Acceleration': 10}]
    r['Instructions'] = [{}]
    return r


def held(item, o):
    """As tools/hands_rpg.py makes the player's own: our model, moved as one of the game's kinds, and none of a weapon's doings."""
    return {'TranslationProperties': {'Name': 'fragmentrpg.item.%s.name' % item.lower()}, 'Quality': 'Common', 'MaxStack': 1, 'Icon': 'Icons/ItemsGenerated/%s.png' % o['like'],
            'Model': '%s/%s.blockymodel' % (HELD, o['model']), 'Texture': '%s/%s.png' % (HELD, o['model']), 'PlayerAnimationsId': o['moves']}


def clip_set():
    return {'Parent': 'Default', 'Animations': {n: {'ThirdPerson': '%s/%s.blockyanim' % (CLIPS, n), 'Looping': c.loop, 'Speed': 1.0, 'BlendingDuration': c.blend} for n, c in C.CLIPS.items()}}


TITLE = {'Tally': 'Tally', 'Pockets': 'Pockets', 'Smith': 'An old smith', 'Hermit': 'A hermit', 'Carter': 'A carter', 'Toll': 'A bridge keeper', 'Miner': 'A miner', 'Shepherd': 'A shepherd', 'Water': 'A water seller',
         'Climber': 'A climber', 'Dicer1': 'A Trork dicer', 'Dicer2': 'A Trork dicer', 'Dicer3': 'A Trork dicer', 'Runaway': 'A Trork runaway', 'Owl': 'A caged owl', 'Raven': "A climber's raven", 'Frog': 'A frog',
         'Wolf': 'A sleeping wolf', 'Hand': 'A hand', 'Dice': 'A pair of dice', 'Rope': 'A rope'}


def lang(data, old):
    block = [MARKS[0]] + ['folk.%s.name = %s' % (w.lower(), TITLE[w]) for w in list(data['people']) + list(data['creatures'])]
    block += ['item.%s.name = %s' % (i.lower(), o['name']) for i, o in data['held'].items()] + [MARKS[1]]
    lines = old.rstrip('\n').split('\n')
    if MARKS[0] in lines:
        a, b = lines.index(MARKS[0]), lines.index(MARKS[1])
        lines[a:b + 1] = block
    else:
        lines += [''] + block
    return '\n'.join(lines) + '\n'


def files(data, table):
    out = {}
    for w, p in data['people'].items():
        out['%s/Rpg_Folk_%s.json' % (MODELS, w)] = text(person_model(p, table))
        out['%s/Rpg_Folk_%s.json' % (ROLES, w)] = text(role(w, 'Rpg_Folk_' + w, p.get('right')))
    for w, c in data['creatures'].items():
        if 'ours' in c:
            out['%s/Rpg_Folk_%s.json' % (MODELS, w)] = text(creature_model(w, c))
            for n, clip in getattr(C, c['clips']).items():
                out['assets/Common/%s/%s_%s.blockyanim' % (CLIPS, w, n)] = json.dumps(clip.json()) + '\n'
        out['%s/Rpg_Folk_%s.json' % (ROLES, w)] = text(role(w, c.get('model', 'Rpg_Folk_' + w)))
    for i, o in data['held'].items():
        out['%s/%s.json' % (ITEMS, i)] = text(held(i, o))
    for n, clip in C.CLIPS.items():
        out['assets/Common/%s/%s.blockyanim' % (CLIPS, n)] = json.dumps(clip.json()) + '\n'
    out[SET] = text(clip_set())
    with open(os.path.join(ROOT, H.LANG), encoding='utf-8') as f:
        out[H.LANG] = lang(data, f.read())
    return out


def main():
    data = H.load(DATA)
    if sys.argv[1:2] == ['known']:
        got = known(sys.argv[2], data)
        with open(EXTRA, 'w', encoding='utf-8') as f:
            f.write('{\n "about": %s,\n "pieces": {\n' % json.dumps("The game's own pieces the people of the road wear and the band does not (heroes_wardrobe.json has those), by the name folk.json gives them. Facts read out of Hytale 0.8.3's "
                    "Assets.zip on Dec 21, 2026 by tools/heroes_rpg.py read, kept from its earlier runs; from: how a piece is known. No file of the game's is copied."))
            f.write(',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in sorted(got.items())) + '\n }\n}\n')
        print('%d pieces in %s' % (len(got), os.path.relpath(EXTRA, ROOT)))
        return
    if sys.argv[1:2] == ['read']:                    # the band's own reader, asked about these people
        table = H.read(sys.argv[2], {'heroes': {'x': {'people': [{k: v for k, v in p.items() if k != 'right'} for p in data['people'].values()]}}, 'items': {}})
        mine = pieces()
        wrong = [k for k, v in table['pieces'].items() if mine.get(k) != v]
        print('\n'.join('differs: ' + k for k in wrong) if wrong else '%d pieces as the game has them' % len(table['pieces']))
        sys.exit(1 if wrong else 0)
    made = files(data, pieces())
    stray = []
    for folder in (MODELS, ROLES, ITEMS, 'assets/Common/' + CLIPS):
        full = os.path.join(ROOT, folder)
        if os.path.isdir(full):
            stray += ['%s/%s' % (folder, n) for n in sorted(os.listdir(full)) if '%s/%s' % (folder, n) not in made]
    if sys.argv[1:2] == ['check']:
        wrong = ['not made by this: ' + s for s in stray]
        for path, t in made.items():
            full = os.path.join(ROOT, path)
            if not os.path.exists(full):
                wrong.append('missing: ' + path)
            elif open(full, encoding='utf-8').read() != t:
                wrong.append('differs: ' + path)
        print('\n'.join(wrong) if wrong else '%d files as folk.json has them' % len(made))
        sys.exit(1 if wrong else 0)
    for s in stray:
        os.remove(os.path.join(ROOT, s))
        print('removed', s)
    for path, t in made.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'w', encoding='utf-8') as f:
            f.write(t)
    print('%d files written' % len(made))


if __name__ == '__main__':
    main()
