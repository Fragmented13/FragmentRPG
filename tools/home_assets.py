#!/usr/bin/env python3
"""Home's own world for the game: an empty world to put the island in, its sky, and the eleven lost things that stand on its shelf as
blocks of ours (their models and pictures: python3 design/render/lost3.py export assets). python3 tools/home_assets.py writes them
under assets/Server. The cloud, star and moon pictures it names are the game's own."""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'Server')


def write(path, data):
    f = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w', encoding='utf-8', newline='\n') as o:
        o.write(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def by_hour(kind, **at):
    """h7='#aabbcc' becomes {"Hour": 7, kind: "#aabbcc"}."""
    return [{'Hour': int(k[1:]), kind: v} for k, v in sorted(at.items(), key=lambda q: int(q[0][1:]))]


# An empty world. The plugin sets the rules of a land of ours, the hour and the sky when it opens one (world/Home).
write('Instances/Fragment_Rpg_Home/instance.bson', {
    'Version': 4,
    'DisplayName': 'fragmentrpg.home.name',
    'RequiredPlugins': {},
    'ChunkStorage': {'Type': 'Empty'},
    'WorldGen': {'Type': 'Void', 'Tint': '#6b9c36', 'Environment': 'Default'},
    'SpawnProvider': {'Id': 'Global', 'SpawnPoint': {'X': 0.5, 'Y': 101, 'Z': -14.5, 'Pitch': 0, 'Yaw': 180, 'Roll': 0}},
    'GameMode': 'Adventure',
    'GameplayConfig': 'Fragment_Rpg_Land',
    'GameTime': '0001-01-01T17:40:00Z',
    'IsGameTimePaused': True,
    'ForcedWeather': 'Fragment_Rpg_Home',
    'IsPvpEnabled': False,
    'IsFallDamageEnabled': False,
    'IsSpawningNPC': False,
    'IsSpawnMarkersEnabled': False,
    'IsObjectiveMarkersEnabled': False,
    'IsBlockTicking': False,
    'IsCompassUpdating': False,
    'IsSavingPlayers': True,
    'IsSavingChunks': False,
    'SaveNewChunks': False,
    'DeleteOnUniverseStart': True,
    'DeleteOnRemove': True,
})

# The sky: clear above, haze all round, so that what drifts in is a shape first and a ship later. Hours 7 to 16 are day,
# 18 is the hour one comes home at after a won run, 21 to 4 are night.
write('Weathers/Fragment/Fragment_Rpg_Home.json', {
    'Stars': 'Sky/Stars.png',
    'Moons': [{'Day': d, 'Texture': 'Sky/MoonCycle/Moon_%s.png' % n} for d, n in enumerate(('Full', 'Gibbous', 'Half', 'Crescent', 'New'))],
    'Clouds': [
        {'Texture': 'Sky/Clouds/Fluffy_Base.png', 'Colors': by_hour('Color', h4='#1b2546b0', h6='#d98f8a90', h8='#ffffffc8', h16='#fff4e6c8', h18='#ffb08ec0', h20='#5a3f6cb0', h22='#1b2546b0'),
         'Speeds': by_hour('Value', h0=0.6)},
        {'Texture': 'Sky/Clouds/Fluffy_Highlights.png', 'Colors': by_hour('Color', h4='#2b3a6a90', h6='#ffc9a8c0', h8='#ffffffe0', h16='#fffaf0e0', h18='#ffd9a8e0', h20='#8a5f8490', h22='#2b3a6a90'),
         'Speeds': by_hour('Value', h0=0.6)},
    ],
    'SkyTopColors': by_hour('Color', h4='#070d24ff', h6='#4a5a98ff', h8='#2f74c4ff', h16='#3d7cc6ff', h18='#565f9eff', h20='#1a2050ff', h22='#070d24ff'),
    'SkyBottomColors': by_hour('Color', h4='#1a2a55ff', h6='#e0a49aff', h8='#a9d2eaff', h16='#c4d6e4ff', h18='#f0ad8cff', h20='#4a3f72ff', h22='#1a2a55ff'),
    'SkySunsetColors': by_hour('Color', h4='#e0705000', h6='#ff8d62ff', h8='#ffb95100', h16='#ffb95100', h18='#ff8d5aff', h20='#c0506080', h22='#e0705000'),
    'FogColors': by_hour('Color', h4='#16244a', h6='#cf9a98', h8='#a4cde6', h16='#bcd0e0', h18='#dba090', h20='#40386a', h22='#16244a'),
    'SunlightColors': by_hour('Color', h4='#6d86c4', h6='#ffc9a0', h8='#fffaf2', h16='#fff2dc', h18='#ffc48e', h20='#8a7cb4', h22='#6d86c4'),
    'SunColors': by_hour('Color', h6='#ffd9a8', h8='#ffffff', h18='#ffd08a'),
    'SunGlowColors': by_hour('Color', h6='#ff9a62ff', h8='#fff3c8ff', h16='#ffe9b8ff', h18='#ff9a58ff'),
    'MoonColors': by_hour('Color', h20='#fff0d0ff'),
    'MoonGlowColors': by_hour('Color', h20='#9fb4ffc0'),
    'SunScales': by_hour('Value', h0=1.2),
    'MoonScales': by_hour('Value', h0=2.2),
    'FogDistance': [-6, 170],
    'FogDensities': by_hour('Value', h0=0.55),
    'FogHeightFalloffs': by_hour('Value', h0=2.5),
    'FogOptions': {'IgnoreFogLimits': True, 'FogHeightCameraFixed': 0.04},
    'Particle': {'SystemId': 'Fireflies_GS', 'OvergroundOnly': True, 'Color': '#ffc64a'},
})
# The eleven lost things, each as the story has it (design/story/scenes.txt). They are looked at, never taken. Two of them shine.
LOST = {'Otto': None, 'Cobb': None, 'Barnaby': {'Color': '#842', 'Radius': 4}, 'Quince': None, 'Kit': None, 'Hester': None, 'Yarrow': None, 'Amos': None, 'Nell': None, 'Linnet': {'Color': '#fd8', 'Radius': 7}, 'Tally': None}
for who, light in LOST.items():
    block = {'Material': 'Solid', 'DrawType': 'Model', 'Opacity': 'Transparent', 'CustomModel': 'Blocks/FragmentRPG/Lost/%s.blockymodel' % who,
             'CustomModelTexture': [{'Texture': 'Blocks/FragmentRPG/Lost/%s.png' % who, 'Weight': 1}], 'VariantRotation': 'NESW', 'Flags': {'IsStackable': False},
             'HitboxType': 'Pumpkin', 'BlockSoundSetId': 'Wood', 'PhysicalMaterialId': 'Wood', 'BlockParticleSetId': 'Wood'}
    if light:
        block['Light'] = light
    name = 'Fragment_Rpg_Lost_' + who
    write('Item/Items/FragmentRPG/Lost/%s.json' % name, {
        'TranslationProperties': {'Name': 'fragmentrpg.items.%s.name' % name}, 'Icon': 'Icons/ItemsGenerated/Furniture_Crude_Brazier.png', 'Categories': ['Blocks.Deco'], 'MaxStack': 1,
        'PlayerAnimationsId': 'Block', 'Interactions': {'Primary': 'Block_Primary', 'Secondary': 'Block_Secondary'}, 'BlockType': block})

print('home assets written')
