#!/usr/bin/env python3
"""
The band's people as the game's own assets, made from rpg/heroes.json (Dec 21, 2026).

A person is Hytale's player body, dressed. The game makes such people two ways, both read in 0.8.3: a PlayerSkin put on
an entity (its own /npc spawn <role> --randomModel), and a model asset whose Parent is Player and whose DefaultAttachments
are the worn pieces (its Temple guard in mithril, its elves, its Santa). Ours are the second kind: the asset can wear
pieces of our own beside the game's, can carry animation sets of ours, and every path in it is checked when the server
loads it.

Writes, for every person P of heroes.json:
  assets/Server/Models/FragmentRPG/Heroes/Rpg_Hero.json              Parent: Player; the animation sets of "model.sets"
  assets/Server/Models/FragmentRPG/Heroes/Rpg_Hero_P.json            Parent: Rpg_Hero; skin tone and worn pieces
  assets/Server/NPC/Roles/FragmentRPG/Heroes/Rpg_Hero_P.json         a role with no mind of its own, the items in its hands
  ... Rpg_Hero_P_1.json, _2, _3 of both                              the same person in each step of what they hold and wear ("steps", Dec 24)
  assets/Server/Item/Items/FragmentRPG/<item>.json                   an item of ours somebody holds
  assets/Server/Languages/en-US/fragmentrpg.lang                     the block of names between the two marks

A worn piece's paths are facts of the game's character creator and armour items. They are kept in heroes_wardrobe.json,
one entry a piece and colour, so that this runs without the game's files; `read` fills that table from an Assets.zip.

  python3 tools/heroes_rpg.py                        writes the files
  python3 tools/heroes_rpg.py check                  says what differs from what would be written; exit 1 if anything does
  python3 tools/heroes_rpg.py read <Assets.zip>      fills heroes_wardrobe.json (on a machine that has the game)
"""
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'src/main/resources/rpg/heroes.json')
WARDROBE = os.path.join(ROOT, 'tools/heroes_wardrobe.json')
MODELS = 'assets/Server/Models/FragmentRPG/Heroes'
ROLES = 'assets/Server/NPC/Roles/FragmentRPG/Heroes'
LANG = 'assets/Server/Languages/en-US/fragmentrpg.lang'
OURS = 'NPC/FragmentRPG/Heroes'                 # under assets/Common: our own pieces and clips
ITEMS = 'assets/Server/Item/Items/FragmentRPG'
HELD = 'Items/FragmentRPG/Heroes'               # and what is ours in their hands
MARKS = ('# the band\'s people (written by tools/heroes_rpg.py from rpg/heroes.json)', '# end of the band\'s people')

# a PlayerSkin's fields, and the character creator's file that lists each one's parts (Cosmetics/CharacterCreator, 0.8.3);
# in the order the game's own dressed people have them: the body, the face, the clothes from the skin out
PARTS = {
    'bodyCharacteristic': 'BodyCharacteristics', 'face': 'Faces', 'ears': 'Ears', 'mouth': 'Mouths', 'eyes': 'Eyes', 'eyebrows': 'Eyebrows',
    'facialHair': 'FacialHair', 'haircut': 'Haircuts', 'undertop': 'Undertops', 'pants': 'Pants', 'overpants': 'Overpants', 'shoes': 'Shoes',
    'overtop': 'Overtops', 'gloves': 'Gloves', 'headAccessory': 'HeadAccessory', 'faceAccessory': 'FaceAccessory', 'earAccessory': 'EarAccessory',
    'cape': 'Capes',
}
SKIN_TONED = ('face', 'ears', 'mouth')           # written without a colour: they take the body's skin tone


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def people(data):
    """(class, person) in the file's order: the band, then those who are met in the world and are of no class."""
    for cls, h in list(data['heroes'].items()) + list(data.get('others', {}).items()):
        for p in h['people']:
            yield cls, p


def in_steps(data):
    """(person, step) for everyone of the band in each step of what they hold and wear: the person of the file with that step's things."""
    s = data.get('steps')
    if not s:
        return
    for cls, h in data['heroes'].items():
        for p in h['people']:
            holds, wears = s['holds'].get(p['name'], s['holds'][cls]), s['wears'][cls]
            for n in range(1, len(wears) + 1):
                q = dict(p, step=n, right='Rpg_Hand_%s_%d' % (holds[0], n))
                q.pop('left', None)
                if len(holds) > 1:
                    q['left'] = 'Rpg_Hand_%s_%d' % (holds[1], n)
                own = [('%s_%d' % (o, n) if o in s['grows'] else o) for o in p.get('ours', []) if isinstance(o, str)] + [o for o in p.get('ours', []) if isinstance(o, dict)]
                if any(isinstance(w, dict) for w in wears[:n]):             # one cape at a time
                    own = [o for o in own if isinstance(o, str)]
                    q.pop('back', None)
                q['ours'] = own + wears[:n]
                yield q, n


def known_as(person):
    """What its files are named after: a person, or a person in a step."""
    return person['name'] + ('_%d' % person['step'] if 'step' in person else '')


def tone(person):
    return person['skin']['bodyCharacteristic'].split('.')[1]


def wanted(data):
    """Every key of the wardrobe the people need: 'overtop MageShirt.Blue', 'armour Cobalt_Head', 'item Weapon_Sword_Cobalt'."""
    out = []
    for _cls, p in people(data):
        for field, spec in p['skin'].items():
            out.append('%s %s' % (field, spec + '.' + tone(p) if field in SKIN_TONED else spec))
        out += p.get('also', [])
        out += ['armour ' + a for a in p.get('armour', [])]
        out += ['back ' + p['back']] if 'back' in p else []
        out += ['back ' + o['on'] for o in p.get('ours', []) if isinstance(o, dict)]
        out += ['item ' + p[h] for h in ('right', 'left') if h in p and p[h] not in data.get('items', {})]
    return sorted(set(out))


# ---------------------------------------------------------------------------------------------- the game's own files

def read(zip_path, data):
    """The wardrobe: each piece's model, texture and tint as the game has them; refuses a part not everyone owns."""
    z = zipfile.ZipFile(zip_path)
    names = z.namelist()

    def js(name):
        return json.loads(z.read(name).decode('utf-8'))

    lists = {f: {e['Id']: e for e in js('Cosmetics/CharacterCreator/%s.json' % PARTS[f])} for f in PARTS}
    items = {n.split('/')[-1][:-5]: n for n in names if n.startswith('Server/Item/Items/') and n.endswith('.json')}

    def item(i):
        d = js(items[i])
        up = d.get('Parent')
        if up and up in items:
            d = dict(item(up), **d)
        return d

    tints = {(g['Id'], i) for g in js('Cosmetics/CharacterCreator/GradientSets.json') for i in g['Gradients']}
    def look_up(key):
        kind, spec = key.split(' ', 1)
        if kind == 'item':
            if spec not in items:
                raise KeyError('no such item')
            return {'set': item(spec).get('PlayerAnimationsId', 'Item')}
        if kind == 'armour':
            d = item('Armor_' + spec)
            e = {'Model': d['Model'], 'Texture': d['Texture']}
            e.update({k: d[k] for k in ('GradientSet', 'GradientId') if k in d})
        elif kind == 'back':                         # the game's capes and packs: models of their own, no item that players have
            own = 'Items/Back/%s_Texture.png' % spec
            e = {'Model': 'Items/Back/%s.blockymodel' % spec, 'Texture': own if 'Common/' + own in names else 'Items/Back/%s.png' % spec}
        else:
            b = spec.split('.')
            part, colour, variant = b[0], b[1], b[2] if len(b) > 2 else None
            src = lists[kind][part]
            locked = [x for x in src.get('Entitlements') or [] if x]
            if locked and 'game.base' not in locked:
                raise KeyError('not everyone owns it (%s)' % locked)
            if src.get('Variants'):
                src = dict(src, **src['Variants'][variant or next(iter(src['Variants']))])
            own = (src.get('Textures') or {}).get(colour)
            if own:
                e = {'Model': src['Model'], 'Texture': own['Texture']}
            elif src.get('GreyscaleTexture'):
                e = {'Model': src['Model'], 'Texture': src['GreyscaleTexture'], 'GradientSet': src['GradientSet'], 'GradientId': colour}
            else:
                raise KeyError('no such colour; it has %s' % ' '.join(src.get('Textures') or {}))
        for f in ('Model', 'Texture'):
            if 'Common/' + e[f] not in names:
                raise KeyError('the game has no ' + e[f])
        if 'GradientSet' in e and (e['GradientSet'], e['GradientId']) not in tints:
            raise KeyError('no tint %s; %s has %s' % (e['GradientId'], e['GradientSet'], ' '.join(sorted(i for g, i in tints if g == e['GradientSet']))))
        return e

    out, wrong = {}, []
    for key in wanted(data):
        try:
            out[key] = look_up(key)
        except KeyError as x:
            wrong.append('%s: %s' % (key, x.args[0]))
    if wrong:
        raise SystemExit('\n'.join(wrong))
    return {'about': 'The game\'s own pieces the band\'s people wear and hold, by the name heroes.json gives them: a piece\'s model, texture and tint as '
                     'a ModelAttachment has them, and the animation set of an item held. Facts read from Hytale\'s Assets.zip by tools/heroes_rpg.py read; '
                     'no file of the game\'s is copied.', 'pieces': out}


# ---------------------------------------------------------------------------------------------- our files

def attachments(person, wardrobe):
    pieces = wardrobe['pieces']
    out = []
    for field in PARTS:
        if field == 'bodyCharacteristic' or field not in person['skin']:
            continue
        spec = person['skin'][field]
        out.append(pieces['%s %s' % (field, spec + '.' + tone(person) if field in SKIN_TONED else spec)])
    out += [pieces[a] for a in person.get('also', [])]
    out += [pieces['armour ' + a] for a in person.get('armour', [])]
    if 'back' in person:
        out.append(pieces['back ' + person['back']])
    for o in person.get('ours', []):
        if isinstance(o, dict):                      # paint of ours on a model of the game's
            out.append({'Model': pieces['back ' + o['on']]['Model'], 'Texture': '%s/%s.png' % (OURS, o['paint'])})
        else:
            out.append({'Model': '%s/%s.blockymodel' % (OURS, o), 'Texture': '%s/%s.png' % (OURS, o)})
    return out


def parent_model(data):
    sets = {}
    for name, clips in data['model']['sets'].items():
        sets[name] = {'Animations': []}
        for c in clips:
            a = {'Animation': c['clip'] if '/' in c['clip'] else '%s/%s.blockyanim' % (OURS, c['clip'])}
            if 'speed' in c:
                a['Speed'] = c['speed']
            if 'blend' in c:
                a['BlendingDuration'] = c['blend']
            a['Looping'] = bool(c.get('loop', False))
            if 'sound' in c:
                a['SoundEventId'] = c['sound']
            sets[name]['Animations'].append(a)
    return {'Parent': 'Player', 'AnimationSets': sets}


def model(person, wardrobe):
    body = wardrobe['pieces']['bodyCharacteristic ' + person['skin']['bodyCharacteristic']]
    scale = person.get('scale', 1)
    return {'Parent': 'Rpg_Hero', 'Model': body['Model'], 'Texture': body['Texture'], 'GradientSet': body['GradientSet'], 'GradientId': body['GradientId'],
            'MinScale': scale, 'MaxScale': scale, 'DefaultAttachments': attachments(person, wardrobe)}


def role(person):
    """A role that does nothing of its own: a fight holds it and moves it. Its hands are what the client dresses it by."""
    r = {'Type': 'Generic', 'Appearance': 'Rpg_Hero_' + known_as(person), 'NameTranslationKey': 'fragmentrpg.hero.%s.name' % person['name'].lower(),
         'MaxHealth': 100, 'AttitudeGroup': 'Empty', 'DefaultPlayerAttitude': 'Ignore', 'DefaultNPCAttitude': 'Ignore',
         'DropList': 'Empty', 'KnockbackScale': 0.0, 'IsMemory': False, 'BreathesInWater': True}
    if 'right' in person:
        r['HotbarItems'] = [person['right']]
    if 'left' in person:
        r.update({'OffHandItems': [person['left']], 'OffHandSlots': 1, 'DefaultOffHandSlot': 0})
    r['MotionControllerList'] = [{'Type': 'Walk', 'MaxWalkSpeed': 5, 'Gravity': 10, 'MaxFallSpeed': 8, 'Acceleration': 10}]
    r['Instructions'] = [{}]
    return r


def own_items(data):
    return {i: o for i, o in data.get('items', {}).items() if i != 'about'}


def held(item, o):
    """An item of ours: the game's own of its kind (its set of clips, its sounds) with our model."""
    return {'Parent': o['like'], 'TranslationProperties': {'Name': 'fragmentrpg.item.%s.name' % item.lower()}, 'Quality': 'Common',
            'Model': '%s/%s.blockymodel' % (HELD, o['model']), 'Texture': '%s/%s.png' % (HELD, o['model'])}


def lang(data, old):
    """The language file with the block of names put in, or put in again."""
    block = [MARKS[0]] + ['hero.%s.name = %s' % (p['name'].lower(), p['name']) for _c, p in people(data)]
    block += ['item.%s.name = %s' % (i.lower(), o['name']) for i, o in own_items(data).items()]
    block += ['item.rpg_hand_%s_%d.name = %s' % (i.lower(), n + 1, name) for i, names in data.get('steps', {}).get('names', {}).items() for n, name in enumerate(names)] + [MARKS[1]]
    lines = old.rstrip('\n').split('\n')
    if MARKS[0] in lines:
        a, b = lines.index(MARKS[0]), lines.index(MARKS[1])
        lines[a:b + 1] = block
    else:
        lines += [''] + block
    return '\n'.join(lines) + '\n'


def files(data, wardrobe):
    """Every file of ours, its path to its text."""
    def text(o):
        return json.dumps(o, indent=2) + '\n'
    out = {MODELS + '/Rpg_Hero.json': text(parent_model(data))}
    for p in [p for _cls, p in people(data)] + [p for p, _n in in_steps(data)]:
        out['%s/Rpg_Hero_%s.json' % (MODELS, known_as(p))] = text(model(p, wardrobe))
        out['%s/Rpg_Hero_%s.json' % (ROLES, known_as(p))] = text(role(p))
    for i, o in own_items(data).items():
        out['%s/%s.json' % (ITEMS, i)] = text(held(i, o))
    with open(os.path.join(ROOT, LANG), encoding='utf-8') as f:
        out[LANG] = lang(data, f.read())
    return out


def main():
    data = load(DATA)
    if sys.argv[1:2] == ['read']:
        table = read(sys.argv[2], data)
        with open(WARDROBE, 'w', encoding='utf-8') as f:
            f.write(json.dumps(table, indent=1) + '\n')
        print('%d pieces in %s' % (len(table['pieces']), os.path.relpath(WARDROBE, ROOT)))
        return
    made = files(data, load(WARDROBE))
    stray = []
    for folder in (MODELS, ROLES):                  # (what lies with the items is other scripts' too)
        full = os.path.join(ROOT, folder)
        if os.path.isdir(full):
            stray += ['%s/%s' % (folder, n) for n in sorted(os.listdir(full)) if '%s/%s' % (folder, n) not in made
                      and n.endswith('.json') and (folder != ITEMS or n.startswith('Rpg_'))]          # the props and the Folk and Hands folders are others'
    if sys.argv[1:2] == ['check']:
        wrong = ['not made by this: ' + s for s in stray]
        for path, text in made.items():
            full = os.path.join(ROOT, path)
            if not os.path.exists(full):
                wrong.append('missing: ' + path)
            elif open(full, encoding='utf-8').read() != text:
                wrong.append('differs: ' + path)
        print('\n'.join(wrong) if wrong else '%d files as heroes.json has them' % len(made))
        sys.exit(1 if wrong else 0)
    for s in stray:                                  # a person who left the band, or was given another name
        os.remove(os.path.join(ROOT, s))
        print('removed', s)
    for path, text in made.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'w', encoding='utf-8') as f:
            f.write(text)
    print('%d files written' % len(made))


if __name__ == '__main__':
    main()
