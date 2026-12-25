#!/usr/bin/env python3
"""
What the player's own hero and the band's people hold while a fight lasts: assets/Server/Item/Items/FragmentRPG/Hands/Rpg_Hand_*.json;
and what the player carries on the road between fights, Rpg_Road_*.json.

Since Dec 24 every class has weapons of our own in three steps (rpg/heroes.json "steps"; the models, their pictures and the clips
they play by themselves are design/render/gear6.py's): Rpg_Hand_<name>_<step> can do nothing, as those before it; Rpg_Road_<name>_<step>
is a child of the game's weapon the road gave before (STRIKES), with our model and our picture, so that a first blow can be struck with it.
A child has everything of its parent but the recipe and the quality (Item's codec, 0.8.3), and the forge's weapons, which his client has
read, are made the same way. The rest of this file is what was held before, and still is with steps.on 0.

An item of ours for each weapon named below. It wears the game's own model and texture (names, read in Assets.zip 0.8.3 off
the weapon beside it) and moves as that weapon does (PlayerAnimationsId), and it is nothing else: no Parent, so none of the
weapon's interactions, damage or recipe come with it. The sword works beside a shield and the shield goes in the off hand,
as the game's do (Utility). Which class holds which is rpg/heroes.json hands; world/Hands puts them there and takes them
back. The band's own people hold the game's items themselves (tools/heroes_rpg.py).

    python3 hands_rpg.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets/Server/Item/Items/FragmentRPG/Hands')

# item: (model and texture without their endings, how it is held, what else)
HANDS = {
    # the flame the game's staff has with all its charges: small torch fires on its four turning crystals
    'Staff_Flame': ('Items/Weapons/Staff/Crystal_Flame', 'Items/Weapons/Staff/Crystal_Flame_Texture', 'Staff', 'Weapon_Staff_Crystal_Flame',
                    {'Particles': [{'SystemId': 'Torch_Fire', 'TargetNodeName': 'Attachment_Spin%d' % i, 'Scale': 0.2} for i in (1, 2, 3, 4)]}),
    'Battleaxe': ('Items/Weapons/Battleaxe/Adamantite', 'Items/Weapons/Battleaxe/Adamantite_Texture', 'Battleaxe', 'Weapon_Battleaxe_Adamantite', {}),
    'Staff_Winged': ('Items/Weapons/Staff/Mithril', 'Items/Weapons/Staff/Mithril_Texture', 'Staff', 'Weapon_Staff_Mithril', {}),
    'Sword': ('Items/Weapons/Sword/Steel', 'Items/Weapons/Sword/Steel_Texture', 'Sword', 'Weapon_Sword_Steel', {'Utility': {'Compatible': True}}),
    'Shield': ('NPC/Undead/Skeleton_Elite/Models/Weapons/Shield/Praetorian', 'NPC/Undead/Skeleton_Elite/Models/Weapons/Shield/Praetorian_Texture', 'Shield', 'Weapon_Shield_Praetorian',
               {'Utility': {'Usable': True}}),
    'Bow': ('Items/Weapons/Bow/Iron', 'Items/Weapons/Bow/Iron_Texture', 'Bow', 'Weapon_Bow_Iron', {}),
}

# What the Mage carried on the road before there were steps, where a first blow may be struck: the flame staff without its fires, which stood
# before the eyes of whoever walks (Dec 23: a third of the picture, all the way). A child of the staff the Healer carried there.
ROAD = {'Staff_Flame': 'Weapon_Staff_Mithril'}

HELD = 'Items/FragmentRPG/Heroes'                   # our weapons' models, under assets/Common
MORE = {'Sword': {'Utility': {'Compatible': True}}, 'Shield': {'Utility': {'Usable': True}}}
ICONS = {'Staff': 'Weapon_Staff_Mithril', 'Battleaxe': 'Weapon_Battleaxe_Adamantite', 'Longsword': 'Weapon_Longsword_Iron', 'Sword': 'Weapon_Sword_Steel', 'Shield': 'Weapon_Shield_Praetorian', 'Bow': 'Weapon_Bow_Iron'}
# the game's weapon each of ours is a child of on the road, by the set of clips it is held by; a bow is its short bow, whose rig ours has
# how large it is on the road, where he looks past it all day: the staff stood over an eighth of the picture (seen Dec 24)
SMALLER = {'Staff': 0.7, 'Battleaxe': 0.8}
STRIKES = {'Staff': 'Weapon_Staff_Mithril', 'Battleaxe': 'Weapon_Battleaxe_Adamantite', 'Sword': 'Weapon_Sword_Steel', 'Bow': 'Weapon_Shortbow_Combat'}


def in_steps():
    """Every item of the three steps: its name to what is in it."""
    with open(os.path.join(ROOT, 'src/main/resources/rpg/heroes.json'), encoding='utf-8') as f:
        s = json.load(f)['steps']
    classes = [s['holds'][c] for c in s['wears']]
    out = {}
    for name, called in s['names'].items():
        kind = name.split('_')[0]
        for n in range(1, len(called) + 1):
            def of(model):
                o = {'Model': '%s/%s_%d.blockymodel' % (HELD, model, n), 'Texture': '%s/%s_%d.png' % (HELD, model, n)}
                clip = '%s/%s_%d.blockyanim' % (HELD, model, n)
                return dict(o, Animation=clip) if os.path.exists(os.path.join(ROOT, 'assets/Common', clip)) else o
            words = {'Name': 'fragmentrpg.item.rpg_hand_%s_%d.name' % (name.lower(), n)}
            icon = 'Icons/ItemsGenerated/%s.png' % ICONS[kind]
            out['Hand_%s_%d' % (name, n)] = {'TranslationProperties': words, 'Quality': 'Common', 'MaxStack': 1, 'Icon': icon, **of(name), 'PlayerAnimationsId': kind, **MORE.get(kind, {})}
            if any(h[0] == name for h in classes):          # (a class's own weapon, in the right hand: what a player has)
                calm = name + '_Road' if os.path.exists(os.path.join(ROOT, 'assets/Common', HELD, '%s_Road_%d.blockymodel' % (name, n))) else name
                out['Road_%s_%d' % (name, n)] = {'Parent': STRIKES[kind], 'TranslationProperties': words, 'Quality': 'Common', 'Icon': icon, **of(calm), **({'Scale': SMALLER[kind]} if kind in SMALLER else {})}
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    made = {}
    for name, (model, texture, held, icon, more) in HANDS.items():
        o = {'TranslationProperties': {'Name': 'fragmentrpg.item.hand.name'}, 'Quality': 'Common', 'MaxStack': 1, 'Icon': 'Icons/ItemsGenerated/%s.png' % icon,
             'Model': model + '.blockymodel', 'Texture': texture + '.png'}
        made['Hand_' + name] = {**o, 'PlayerAnimationsId': held, **more}
        if name in ROAD:
            made['Road_' + name] = {'Parent': ROAD[name], **o}
    made.update(in_steps())
    for name, o in made.items():
        with open(os.path.join(OUT, 'Rpg_%s.json' % name), 'w') as f:
            json.dump(o, f, indent=1)
            f.write('\n')
    for f in set(os.listdir(OUT)) - {'Rpg_%s.json' % n for n in made}:              # made no more
        os.remove(os.path.join(OUT, f))
    print('%d items in %s' % (len(made), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()
