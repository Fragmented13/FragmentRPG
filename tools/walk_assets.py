#!/usr/bin/env python3
"""The asset files of the journey on foot: the lands' gameplay and movement rules, and the few blocks of ours that stand at
its sites. python3 tools/walk_assets.py writes them under assets/Server; tools/game_names.py checks the names of the game's
they use (the models, textures, sounds and particle systems below are the game's own, by name)."""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "Server")
OFF = {"Particles": [], "Light": {"Color": "#000"}}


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
# an enemy's fire: the same with a cold flame, for gold means "come here" in every land and nothing else may say it
block("Fragment_Rpg_Coldfire", "Blocks/Benches/Campfire.blockymodel", "Blocks/Benches/Campfire_Texture.png", "Cold fire", light={"Color": "#4ac", "Radius": 9},
      particles=[{"SystemId": "Fire_Teal", "Scale": 0.8, "PositionOffset": {"Y": 0.25}}], hitbox="Brazier_Small", sound="SFX_Campfire_Default_Loop", extra=BURN)
# the pot: cold until somebody cooks ("On")
block("Fragment_Rpg_Pot", "Blocks/Benches/Campfire_Billycan.blockymodel", "Blocks/Benches/Campfire_Billycan_Texture.png", "Pot", hitbox="Bench_Campfire",
      extra={"BlockSoundSetId": "Wood", "PhysicalMaterialId": "Wood", "BlockParticleSetId": "Wood"},
      states={"On": {"Light": {"Color": "#ecb"}, "Particles": [{"SystemId": "Campfire_New_Cartoon", "Scale": 1}], "AmbientSoundEventId": "SFX_Campfire_Processing",
                     "CustomModelAnimation": BURN["CustomModelAnimation"], "Looping": True}})
# a glow on the ground where one stands to use a station, and the glint of something worth a look; "Off" when it is done with
block("Fragment_Rpg_Glow", *NOTHING, "Glow", solid=False, light={"Color": "#432"}, particles=[{"SystemId": "Lore_Note_Glow", "Color": "#ffd890"}],
      states={"Off": OFF})
block("Fragment_Rpg_Glint", *NOTHING, "Glint", solid=False, particles=[{"SystemId": "Block_Treasure_Sparks", "Color": "#ffce76"}],
      states={"Off": {"Particles": []}})

# what is seen from far: the smoke over a beacon by day, and the mist in the mouth of a way that is not open yet
block("Fragment_Rpg_Smoke", *NOTHING, "Smoke", solid=False, particles=[{"SystemId": "Rpg_Way_Smoke"}])
block("Fragment_Rpg_Mist", *NOTHING, "Mist", solid=False, particles=[{"SystemId": "Rpg_Way_Mist"}])


def wisps(name, life, rate, speed, emit, scale, grow, opacity, colour, cull, bound, pull):
    """A system of slow wisps, written as the fishing plugin's chimney is (Fragment_Sig_Chimney, seen in his game): one spawner without end.
    scale: blocks across at birth; grow: how many times that at the end; pull: what lifts it and carries it off, blocks a second a second."""
    r = lambda a, b: {"Min": float(a), "Max": float(b)}
    key = lambda k, o: {"Scale": {"X": r(k, k)}, "Opacity": o}
    write("Particles/FragmentRPG/%s.particlespawner" % name, {
        "Shape": "Sphere", "EmitOffset": {k: r(*v) for k, v in emit.items()}, "MaxConcurrentParticles": int(life[1] * rate[1]) + 8,
        "ParticleLifeSpan": r(*life), "SpawnRate": r(*rate), "InitialVelocity": {"Yaw": r(0, 360), "Pitch": r(80, 90), "Speed": r(*speed)},
        "ParticleRotationInfluence": "Billboard", "TrailSpawnerPositionMultiplier": 1.0, "TrailSpawnerRotationMultiplier": 1.0,
        "Attractors": [{"LinearAcceleration": dict(zip("XYZ", map(float, pull)))}, {"DampingMultiplier": {"X": 0.98, "Y": 0.98, "Z": 0.98}}],
        "RenderMode": "BlendLinear", "LightInfluence": 1.0, "LinearFiltering": True,
        "Particle": {"Texture": "Particles/FragmentRPG/Rpg_Wisp.png", "SoftParticles": "Enable", "UVOption": "RandomFlipU", "ScaleRatioConstraint": "OneToOne",
                     "FrameSize": {"Width": 32, "Height": 32},
                     "InitialAnimationFrame": {"Scale": {"X": r(scale[0], scale[1])}, "Rotation": {"Z": r(0, 360)}, "Color": colour, "Opacity": 0.0, "FrameIndex": {"Min": 0, "Max": 1}},
                     "Animation": {"0": key(0.6, 0.0), "15": key(1.0, opacity), "60": key((1 + grow) / 2, opacity * 0.8), "100": key(grow, 0.0)}}})
    write("Particles/FragmentRPG/%s.particlesystem" % name, {"Spawners": [{"SpawnerId": name}], "LifeSpan": 0.0, "CullDistance": cull, "BoundingRadius": float(bound), "IsImportant": False})


# the smoke over a camp's beacon: some twenty blocks of it, leaning with the wind, drawn from far off
wisps("Rpg_Way_Smoke", (8, 11), (2.0, 2.6), (1.2, 1.7), {"X": (0, 0.3), "Z": (0, 0.3)}, (0.9, 1.3), 4.5, 0.5, "#b9b2a8", 170, 26, (0.05, 0.12, 0.03))
# low mist in the mouth of a way that is not open yet
wisps("Rpg_Way_Mist", (5, 7), (1.0, 1.4), (0.02, 0.06), {"X": (0, 1.6), "Y": (0, 0.4), "Z": (0, 2.2)}, (1.6, 2.4), 1.6, 0.32, "#c9d3d8", 60, 6, (0.01, 0.0, 0.01))
