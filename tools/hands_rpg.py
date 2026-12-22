#!/usr/bin/env python3
"""
What the player's own hero holds while a fight lasts: assets/Server/Item/Items/FragmentRPG/Hands/Rpg_Hand_*.json.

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


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (model, texture, held, icon, more) in HANDS.items():
        o = {'TranslationProperties': {'Name': 'fragmentrpg.item.hand.name'}, 'Quality': 'Common', 'MaxStack': 1, 'Icon': 'Icons/ItemsGenerated/%s.png' % icon,
             'Model': model + '.blockymodel', 'Texture': texture + '.png', 'PlayerAnimationsId': held, **more}
        with open(os.path.join(OUT, 'Rpg_Hand_%s.json' % name), 'w') as f:
            json.dump(o, f, indent=1)
            f.write('\n')
    print('%d items in %s' % (len(HANDS), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()
