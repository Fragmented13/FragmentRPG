#!/usr/bin/env python3
"""The asset files of the journey on foot: the lands' gameplay and movement rules. python3 tools/walk_assets.py writes them
under assets/Server; tools/game_names.py checks the names of the game's they use."""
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
