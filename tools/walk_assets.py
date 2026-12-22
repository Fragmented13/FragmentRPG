#!/usr/bin/env python3
"""The asset files of the journey on foot: the lands' gameplay and movement rules, and the few blocks of ours that stand at
its sites. python3 tools/walk_assets.py writes them under assets/Server; tools/game_names.py checks the names of the game's
they use (the models, textures, sounds and particle systems below are the game's own, by name)."""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "Server")


def write(path, data):
    f = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as o:
        o.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


# a land of ours: nothing is broken, gathered, placed or lost, no bed is slept in, no world event starts
write("GameplayConfigs/Fragment_Rpg_Land.json", {
    "Parent": "Default",
    "World": {"AllowBlockBreaking": False, "AllowBlockGathering": False, "AllowBlockPlacement": False, "BlockedRootInteractionTags": ["Type=Bed"]},
    "Death": {"ItemsLossMode": "None", "RespawnController": {"Type": "WorldSpawnPoint"}},
    "Combat": {"DisableNPCIncomingDamage": False, "DisablePlayerIncomingDamage": True},
    "Player": {"MovementConfig": "Fragment_Rpg_Walk"},
    "Plugin": {"WorldEvents": {}},
})
# a brisker run than the game's (1.273), for long roads; the jump stays the game's own until one was measured
write("Entity/MovementConfig/Fragment_Rpg_Walk.json", {"Parent": "Default", "ForwardSprintSpeedMultiplier": 1.45})


def block(name, model, texture, title, light=None, particles=None, solid=True, hitbox=None, sound=None, extra=None, states=None):
    """A block of ours in one of the game's models, with nothing that happens on F: what a site's block does, the journey says."""
    b = {"Material": "Solid" if solid else "Empty", "DrawType": "Model", "Opacity": "Transparent", "CustomModel": model,
         "CustomModelTexture": [{"Texture": texture, "Weight": 1}], "VariantRotation": "NESW", "Flags": {"IsStackable": False}}
    if hitbox:
        b["HitboxType"] = hitbox
    if light:
        b["Light"] = light
    if particles:
        b["Particles"] = particles
    if sound:
        b["AmbientSoundEventId"] = sound
    b.update(extra or {})
    if states:
        b["State"] = {"Definitions": states}
    write("Item/Items/FragmentRPG/%s.json" % name, {
        "TranslationProperties": {"Name": "fragmentrpg.items.%s.name" % name}, "Icon": "Icons/ItemsGenerated/Furniture_Crude_Brazier.png",
        "Categories": ["Blocks.Deco"], "MaxStack": 1, "PlayerAnimationsId": "Block", "Interactions": {"Primary": "Block_Primary", "Secondary": "Block_Secondary"}, "BlockType": b})


BURN = {"CustomModelAnimation": "Blocks/Animations/Fire/Fire_Burn.blockyanim", "Looping": True, "BlockSoundSetId": "Campfire", "PhysicalMaterialId": "Wood", "BlockParticleSetId": "Dust"}
FLAME = [{"SystemId": "Campfire_New_Cartoon", "Scale": 0.9, "PositionOffset": {"Y": 0.25}}]
NOTHING = ("Items/Projectiles/Projectile.blockymodel", "Items/Projectiles/Tornado_Texture.png")       # what the game's own Deco_Fire hangs its flames on

# the camp's fire: the game's, without the burn on whoever steps into it, and a wider light
block("Fragment_Rpg_Fire", "Blocks/Benches/Campfire.blockymodel", "Blocks/Benches/Campfire_Texture.png", "Campfire", light={"Color": "#fc9", "Radius": 14},
      particles=FLAME, hitbox="Brazier_Small", sound="SFX_Campfire_Default_Loop", extra=BURN)
# the pot: cold until somebody cooks ("On")
block("Fragment_Rpg_Pot", "Blocks/Benches/Campfire_Billycan.blockymodel", "Blocks/Benches/Campfire_Billycan_Texture.png", "Pot", hitbox="Bench_Campfire",
      extra={"BlockSoundSetId": "Wood", "PhysicalMaterialId": "Wood", "BlockParticleSetId": "Wood"},
      states={"On": {"Light": {"Color": "#ecb"}, "Particles": [{"SystemId": "Campfire_New_Cartoon", "Scale": 1}], "AmbientSoundEventId": "SFX_Campfire_Processing",
                     "CustomModelAnimation": BURN["CustomModelAnimation"], "Looping": True}})
# a glow on the ground where one stands to use a station, and the glint of something worth a look; "Off" when it is done with
block("Fragment_Rpg_Glow", *NOTHING, "Glow", solid=False, light={"Color": "#432"}, particles=[{"SystemId": "Lore_Note_Glow", "Color": "#ffd890"}],
      states={"Off": {"Particles": [], "Light": {"Color": "#000"}}})
block("Fragment_Rpg_Glint", *NOTHING, "Glint", solid=False, particles=[{"SystemId": "Block_Treasure_Sparks", "Color": "#ffce76"}],
      states={"Off": {"Particles": []}})
