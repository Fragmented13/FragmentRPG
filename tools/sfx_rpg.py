#!/usr/bin/env python3
"""
Every sound of ours, from recipe to pack: the .ogg files, the sound events that layer them with the game's own, the mix they
are routed through, and the list the plugin and the tests read (src/main/resources/rpg/sounds.json).

    python3 tools/sfx_rpg.py                    everything again (some minutes on a busy machine)
    python3 tools/sfx_rpg.py events             the events, the mix and the list from the files as they are
    python3 tools/sfx_rpg.py only Cut_Light Die some families again, then the events
    python3 tools/sfx_rpg.py table              the loudness table, from the list
    python3 tools/sfx_rpg.py page out.html      a page to listen to, ours only (nothing of the game's is in it)

The recipes are tools/sfx_recipes.py and what they are made with is tools/sfx_kit.py; both are numpy alone, no samples, and
every take has its own seed, so a build gives the same bytes. ffmpeg (libvorbis) writes the files and reads them back:
what the list says of a file was measured on the file, after encoding.

Loudness is LUFS, the loudest 0.4 s (BS.1770). A family's takes are made equally loud, as loud as their tops allow; how
loud a sound is in the game is set in its event alone (AIM below, reached by the event's Volume), and a hit's parts are
mixed to one sum while the fight runs (world/SoundBook). An event of ours may name the game's own files as a layer: they are
named, never copied, and how loud each is was measured in the game's Assets.zip (tools/sfx_game.json).
"""
import argparse
import base64
import hashlib
import html
import json
import math
import os
import re
import subprocess
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_kit as K          # noqa: E402
import sfx_recipes as R      # noqa: E402

REPO = os.path.dirname(HERE)
FILES = os.path.join(REPO, "assets", "Common", "Sounds", "FragmentRPG")
AUDIO = os.path.join(REPO, "assets", "Server", "Audio")
LIST = os.path.join(REPO, "src", "main", "resources", "rpg", "sounds.json")
GAME = os.path.join(HERE, "sfx_game.json")
QUALITY = "4"

# ------------------------------------------------------------------------------------------------ 1. the files
# stem: (recipe, what it is given, how many takes). A name that ends in a weight has it as its argument.
SOUNDS = {
    "Swing_Small": (R.swing_small, (), 4), "Swing_Blade": (R.swing_blade, (), 4), "Swing_Heavy": (R.swing_heavy, (), 4), "Miss": (R.miss, (), 4),
    "Body_Light": (R.body_light, (), 3), "Body_Heavy": (R.body_heavy, (), 3), "Crit": (R.crit, (), 3), "Kill": (R.kill, (), 3),
    "Loose_Light": (R.loose, (0,), 3), "Loose_Heavy": (R.loose, (1,), 2), "Run_Light": (R.run, (0,), 3), "Run_Heavy": (R.run, (1,), 2), "Down": (R.down, (), 3),
    "Die_Roll": (R.die_roll, (), 3), "Die_Land": (R.die, (), 4), "Die_Flip": (R.die_flip, (), 2), "Die_Twenty": (R.die_twenty, (), 1),
    "Die_Twenty_Foe": (R.die_twenty_foe, (), 1), "Die_One": (R.die_one, (), 1),
    "Ui_Move": (R.ui_move, (), 1), "Ui_Raise": (R.ui_raise, (), 1), "Ui_Choose": (R.ui_choose, (), 1), "Ui_No": (R.ui_no, (), 1), "Ui_Open": (R.ui_open, (), 1),
    "Ui_Close": (R.ui_close, (), 1), "Ui_Turn": (R.ui_turn, (), 1), "Ui_Round": (R.ui_round, (), 1), "Ui_Warn_Light": (R.ui_warn, (0,), 2),
    "Ui_Warn_Heavy": (R.ui_warn, (1,), 1), "Ui_Count": (R.ui_count, (), 3),
}
for _n, _f, _k in (("Cut", R.cut, (4, 3)), ("Chop", R.chop, (4, 3)), ("Thud", R.thud, (4, 3)), ("Claw", R.claw, (4, 3)), ("Bite", R.bite, (4, 3)),
                   ("Arrow", R.arrow, (4, 3)), ("Bash", R.bash, (3, 3))):
    SOUNDS[_n + "_Light"], SOUNDS[_n + "_Heavy"] = (_f, (0,), _k[0]), (_f, (1,), _k[1])

ELEMENTS = {"Fire": "fire", "Ice": "ice", "Arcane": "arcane", "Earth": "earth", "Wind": "wind", "Light": "light"}
for _n, _e in ELEMENTS.items():
    SOUNDS[_n + "_Cast"], SOUNDS[_n + "_Cast_Long"] = (getattr(R, "cast_" + _e), (.40,), 2), (getattr(R, "cast_" + _e), (1.10,), 1)
    SOUNDS[_n + "_Fly"] = (getattr(R, "fly_" + _e), (), 2)
    SOUNDS[_n + "_Land_Light"], SOUNDS[_n + "_Land_Heavy"] = (getattr(R, "land_" + _e), (0,), 3), (getattr(R, "land_" + _e), (1,), 3)
SOUNDS.update({
    "Burn_On": (R.burn_on, (), 2), "Burn_Tick": (R.burn_tick, (), 3), "Burn_Off": (R.burn_off, (), 1), "Chill_On": (R.chill_on, (), 2), "Chill_Off": (R.chill_off, (), 1),
    "Stagger_On": (R.stagger_on, (), 2), "Stagger_Off": (R.stagger_off, (), 1), "Buffet_On": (R.buffet_on, (), 2), "Buffet_Off": (R.buffet_off, (), 1),
    "Dazzle_On": (R.dazzle_on, (), 2), "Dazzle_Off": (R.dazzle_off, (), 1), "Numb_On": (R.numb_on, (), 2), "Numb_Off": (R.numb_off, (), 1), "Mark": (R.mark, (), 1),
    "Shield_Up": (R.shield_up, (), 2), "Shield_Hit": (R.shield_hit, (), 3), "Shield_Broken": (R.shield_broken, (), 2), "Guard": (R.guard, (), 3),
    "Heal": (R.heal, (), 2), "Heal_Big": (R.heal_big, (), 1), "Boost": (R.boost, (), 1),
    "Omen": (R.omen, (), 1), "Omen_Broken": (R.omen_broken, (), 1), "Won": (R.won, (), 1), "Lost": (R.lost, (), 1), "Evolution": (R.evolution, (), 1), "Level": (R.level, (), 1),
    "Card_Deal": (R.card_deal, (), 4), "Card_Turn": (R.card_turn, (), 3), "Card_Take": (R.card_take, (), 1), "Coin": (R.coin, (), 4), "Find": (R.find, (), 1),
    "Cook": (R.cook, (), 1), "Anvil": (R.anvil, (), 1), "Train": (R.train, (), 1), "Read": (R.read, (), 1), "Sleep": (R.sleep, (), 1), "Trade": (R.trade, (), 1),
    "Watch": (R.watch, (), 1), "Bond": (R.bond, (), 1),
    "Die_Pair": (R.die_pair, (), 1), "Die_Wins": (R.die_wins, (), 1), "Die_Fails": (R.die_fails, (), 1), "Die_Waits": (R.die_waits, (), 2), "Die_Taken": (R.die_taken, (), 1),
    "Boss_Enters": (R.boss_enters, (), 1), "Boss_Told": (R.boss_told, (), 1), "Boss_Half": (R.boss_half, (), 1), "Boss_Falls": (R.boss_falls, (), 1),
})
SOUNDS.update({"Fire_Far": (R.fire_far, (), 4), "Night": (R.night, (), 3), "Night_Call": (R.night_call, (), 3)})
SOUNDS.update({"Stone_Note_%d" % k: (R.stone_note, (k,), 1) for k in range(1, 6)})
SOUNDS.update({"Stone_All": (R.stone_all, (), 1), "Stone_Wrong": (R.stone_wrong, (), 1), "Stone_Rise": (R.stone_rise, (), 1), "Fox_Dig": (R.fox_dig, (), 2), "Fox_Gone": (R.fox_gone, (), 1)})
# what an evolution does: the word in tools/forms_rpg.py's rows, its takes, how loud, what it is
FORMS = {
    "fuse": (1, -29, "something is set down and waits"), "burst": (2, -24, "what waited goes off"), "sky": (2, -27, "it falls out of the sky"), "hole": (1, -25, "the ground falls in"),
    "swallow": (1, -25, "pulled in and gone"), "hawk": (2, -26, "the bird of fire"), "ember wolf": (2, -27, "the wolf out of the lava"), "ice up": (2, -27, "ice grows and shuts"),
    "ice down": (2, -25, "the ice bursts off it"), "wall up": (2, -27, "stone comes up and stands"), "wall down": (2, -24, "a wall comes down"), "giant": (1, -24, "he grows"),
    "float": (1, -27, "the ground lets go of them"), "dark": (1, -27, "the light goes"), "banner": (1, -26, "a banner is driven in"), "great die": (1, -26, "a great die comes down"),
    "thunder": (2, -23, "lightning strikes"), "rope": (1, -28, "a rope goes tight"), "rain": (2, -27, "arrows out of the sky"), "sun": (1, -26, "a sun comes up"),
    "shield flies": (2, -29, "a shield is thrown"), "spin": (2, -30, "he goes round once"), "undo": (1, -27, "the blow runs backwards"), "leap": (2, -30, "off the ground"),
    "firefly": (2, -31, "a small light darts"),
}
for _w, _f in FORMS.items():
    SOUNDS["Form_" + _w.title().replace(" ", "_")] = (getattr(R, "form_" + _w.replace(" ", "_")), (), _f[0])

# ------------------------------------------------------------------------------------------------ 2. the events
# name: group, what it is for, how loud (LUFS as played, volume 1), the mix it goes through, its layers, how much it is allowed
# to wander ((dB either way), (semitones either way)); pitch: the whole event, semitones. A layer: a family of ours, or "@" and the game's files by a pattern
# ({1-5} counts, two digits); how loud beside the first layer, dB; and when, s.
# PART is what the parts of a hit are written at: the fight mixes them down from there (world/SoundBook), never up.
PART = -22.0
EVENTS = {}


def event(name, group, what, aim, cat, layers, wander=(0.8, 0.7), **more):
    EVENTS["SFX_Rpg_" + name] = {"group": group, "what": what, "aim": aim, "cat": cat, "layers": layers, "wander": wander, **more}


HITS, DIE, UI, BIG = "AudioCat_Rpg_Hits", "AudioCat_Rpg_Die", "AudioCat_Rpg_Interface", "AudioCat_Rpg_Big"

for size, what in (("Small", "claws or a hand"), ("Blade", "a sword"), ("Heavy", "a great axe or a club")):
    event("Swing_" + size, "hits", what + (" swings" if size != "Small" else " swing"), PART, HITS, [("Swing_" + size, 0)], (1.0, 1.0))
event("Miss", "hits", "a blow goes past", PART, HITS, [("Miss", 0)], (0.8, 1.0))
GAMES = {       # what the game's own recordings add to a contact of ours: (light, heavy)
    "Cut": (None, ("@Weapons/Sword/T2/Impacts/Sword_T2_Impact_{1-3}", -7)),
    "Chop": (("@Weapons/Battleaxe/Impacts/Battleaxe_T2_Impact_{1-3}", -11), ("@Weapons/Battleaxe/Impacts/Battleaxe_T2_Impact_{1-3}", -5)),
    "Thud": (None, ("@Weapons/Mace/Impacts/Mace_T1_Impact_{1-5}", -7)),
    "Claw": (None, None), "Bite": (None, ("@Blocks/Bone/Bone_Hit_{1-5}", -8)), "Arrow": (None, None),
    "Bash": (("@Weapons/Shield/Shield_T1_Impact_{1-3}", -7), ("@Weapons/Shield/Shield_T1_Impact_{1-3}", -4)),
}
for kind, what in (("Cut", "a blade lands"), ("Chop", "an axe lands"), ("Thud", "a fist or a club lands"), ("Claw", "claws land"), ("Bite", "teeth land"),
                   ("Arrow", "an arrow lands"), ("Bash", "a shield lands")):
    for w, weight in enumerate(("Light", "Heavy")):
        extra = GAMES[kind][w]
        event("Hit_%s_%s" % (kind, weight), "hits", "%s, %s" % (what, "lightly" if w == 0 else "hard"), PART, HITS,
              [("%s_%s" % (kind, weight), 0)] + ([extra] if extra else []), (0.8, 1.2 if w == 0 else 0.8))
event("Body_Light", "hits", "the weight under a light hit", PART, HITS, [("Body_Light", 0)])
event("Body_Heavy", "hits", "the weight under a hard hit", PART, HITS, [("Body_Heavy", 0)])
event("Crit", "hits", "the ring of a critical", PART, HITS, [("Crit", 0)], (0.5, 0.0))
event("Kill", "hits", "the boom of the last blow", PART, HITS, [("Kill", 0)], (0.5, 0.5))
event("Loose_Light", "hits", "an arrow leaves the bow", PART, HITS, [("Loose_Light", 0)])
event("Loose_Heavy", "hits", "a fully drawn arrow leaves the bow", PART, HITS, [("Loose_Heavy", 0)])
event("Run_Light", "hits", "a dash: feet on earth", PART, HITS, [("Run_Light", 0)])
event("Run_Heavy", "hits", "a large thing's dash", PART, HITS, [("Run_Heavy", 0)])
event("Down", "hits", "a body goes down", -28.0, HITS, [("Down", 0)])

# what was hit: the game's own recordings, which are better than anything drawn
for stuff, what, layers in (
        ("Flesh", "skin and muscle", [("@Blocks/Mushroom/Mushroom_Hit_{1-5}", 0)]),
        ("Hide", "fur and leather", [("@Blocks/Grass/Grass_Hit_{1-5}", 0), ("@Blocks/Mushroom/Mushroom_Hit_{1-5}", -4)]),
        ("Bone", "a skeleton", [("@Blocks/Bone/Bone_Hit_{1-5}", 0)]),
        ("Rot", "the walking dead", [("@Blocks/Mushroom/Mushroom_Hit_{1-5}", 0), ("@Blocks/Spider_Web/Cocoon_Hit_{1-2}", -4)]),
        ("Plate", "iron", [("@Blocks/Metal/Metal_Hit_{1-3}", 0)]),
        ("Stone", "rock", [("@Blocks/Stone/Stone_Hit_{7-14}", 0), ("@Blocks/Stone/Stone_Hit_Debris_{1-4}", -5)]),
        ("Wood", "wood", [("@Blocks/Wood/Wood_Hit_{1-5}", 0)]),
        ("Shell", "a hard shell", [("@Blocks/Spider_Web/Cocoon_Hit_{1-2}", 0), ("@Blocks/Bone/Bone_Hit_{1-5}", -3)]),
        ("Ice", "ice", [("@Blocks/Ice/Ice_Hit_{1-5}", 0)])):
    event("Stuff_" + stuff, "hits", "what was hit: " + what, PART, HITS, layers, (1.0, 1.2), pitch={"Rot": -3, "Shell": 2}.get(stuff, 0))

event("Die_Roll", "die", "the d20 shaken in a hand", -34.0, DIE, [("Die_Roll", 0)], (0.8, 0.8))
event("Die_Land", "die", "the d20 lands on the table", -29.0, DIE, [("Die_Land", 0)], (0.6, 0.5))
event("Die_Flip", "die", "a die is turned over", -27.0, DIE, [("Die_Flip", 0)], (0.4, 0.3))
event("Die_Twenty", "die", "a natural 20 of the party's", -24.0, DIE, [("Die_Twenty", 0)], (0, 0))
event("Die_Twenty_Foe", "die", "a natural 20 against you", -25.0, DIE, [("Die_Twenty_Foe", 0)], (0, 0))
event("Die_One", "die", "a natural 1", -28.0, DIE, [("Die_One", 0)], (0, 0))

event("Die_Pair", "die", "two dice alike", -28.0, DIE, [("Die_Pair", 0)], (0, 0))
event("Die_Wins", "die", "it beats the last one", -29.0, DIE, [("Die_Wins", 0)], (0, 0))
event("Die_Fails", "die", "it does not beat it", -30.0, DIE, [("Die_Fails", 0)], (0, 0))
event("Die_Waits", "die", "a die lies and waits", -32.0, DIE, [("Die_Waits", 0)], (0.4, 0.2))
event("Die_Taken", "die", "that die is taken up", -31.0, DIE, [("Die_Taken", 0)], (0, 0))

event("Turn", "interface", "a hero's turn begins", -33.0, UI, [("Ui_Turn", 0)], (0, 0))
event("Round", "interface", "a new round", -36.0, UI, [("Ui_Round", 0)], (0, 0))
event("Warn_Light", "interface", "an enemy makes its move", -33.0, UI, [("Ui_Warn_Light", 0)], (0.4, 0.3))
event("Warn_Heavy", "interface", "an enemy makes a heavy move", -31.0, UI, [("Ui_Warn_Heavy", 0)], (0, 0))
event("Raise", "interface", "a move is picked up", -38.0, UI, [("Ui_Raise", 0)], (0, 0))
event("Choose", "interface", "the order is given", -35.0, UI, [("Ui_Choose", 0)], (0, 0))
event("No", "interface", "it cannot be done", -34.0, UI, [("Ui_No", 0)], (0, 0))
event("Move", "interface", "the eye goes to the next thing", -42.0, UI, [("Ui_Move", 0)], (0, 0))
event("Open", "interface", "a panel opens", -36.0, UI, [("Ui_Open", 0)], (0, 0))
event("Close", "interface", "a panel closes", -38.0, UI, [("Ui_Close", 0)], (0, 0))
event("Count", "interface", "one more is counted", -40.0, UI, [("Ui_Count", 0)], (0.5, 0.3))

SPELLS, STATUS = "AudioCat_Rpg_Spells", "AudioCat_Rpg_Status"
OWN = {         # what the game's recordings add to an element's landing: (light, heavy)
    "Ice": ([("@Blocks/Ice/Ice_Hit_{1-5}", -9)], [("@Blocks/Ice/Ice_Hit_{1-5}", -5)]),
    "Earth": ([("@Blocks/Stone/Stone_Hit_{7-14}", -7), ("@Blocks/Stone/Stone_Hit_Debris_{1-4}", -9)], [("@Blocks/Stone/Stone_Hit_{7-14}", -5), ("@Blocks/Stone/Stone_Hit_Debris_{1-4}", -6)]),
    "Arcane": ([("@Blocks/Crystal/Crystal_Magic_Sweetener_{1-5}", -13)], [("@Blocks/Crystal/Crystal_Magic_Sweetener_{1-5}", -11)]),
    "Light": ([("@Blocks/Crystal/Crystal_Magic_Sweetener_{1-5}", -14)], [("@Blocks/Crystal/Crystal_Magic_Sweetener_{1-5}", -12)]),
}
for n in ELEMENTS:
    low = "the storm" if n == "Wind" else n.lower()
    event(n + "_Cast", "spells", "%s gathers" % low, -31.0, SPELLS, [(n + "_Cast", 0)], (0.6, 0.4))
    event(n + "_Cast_Long", "spells", "%s gathers, slowly" % low, -28.0, SPELLS, [(n + "_Cast_Long", 0)], (0, 0))
    event(n + "_Fly", "spells", "%s flies" % low, -30.0, SPELLS, [(n + "_Fly", 0)], (0.6, 0.6))
    for w, weight in enumerate(("Light", "Heavy")):
        event("%s_Land_%s" % (n, weight), "spells", "%s lands%s" % (low, ", hard" if w else ""), PART, SPELLS,
              [("%s_Land_%s" % (n, weight), 0)] + (OWN[n][w] if n in OWN else []), (0.6, 0.8 if n not in ("Arcane", "Light") else 0.0))
for n, on, off in (("Burn", "it catches fire", "the fire goes out"), ("Chill", "frost closes on it", "it thaws"), ("Stagger", "it is knocked off its feet", "it finds its feet"),
                   ("Buffet", "the wind throws it about", "the wind lets go"), ("Dazzle", "light in its eyes", "it sees again"), ("Numb", "all feeling goes", "feeling comes back")):
    event(n + "_On", "status", on, -29.0, STATUS, [(n + "_On", 0)], (0.4, 0.4 if n not in ("Chill", "Dazzle") else 0))
    event(n + "_Off", "status", off, -35.0, STATUS, [(n + "_Off", 0)], (0.4, 0.4 if n not in ("Chill", "Dazzle") else 0))
event("Burn_Tick", "status", "the fire bites", -30.0, STATUS, [("Burn_Tick", 0)])
event("Mark", "status", "one is marked", -31.0, STATUS, [("Mark", 0)], (0, 0))
event("Shield_Up", "shields", "a shield of light goes up", -29.0, STATUS, [("Shield_Up", 0)], (0.3, 0))
event("Shield_Hit", "shields", "a shield takes the blow", PART, HITS, [("Shield_Hit", 0)], (0.6, 0.3))
event("Shield_Broken", "shields", "a shield breaks", -25.0, STATUS, [("Shield_Broken", 0), ("@Blocks/Glass/Glass_Break_{1-5}", -7)], (0.3, 0))
event("Guard", "shields", "a guard is set", -28.0, STATUS, [("Guard", 0), ("@Weapons/Shield/Shield_T1_Impact_{1-3}", -8, 0.03)], (0.5, 0.6))
event("Heal", "shields", "a wound closes", -28.0, STATUS, [("Heal", 0)], (0.3, 0))
event("Heal_Big", "shields", "a great mending", -26.0, STATUS, [("Heal_Big", 0)], (0, 0))
event("Boost", "shields", "a cry that lifts the band", -27.0, STATUS, [("Boost", 0)], (0, 0))
event("Omen", "moments", "a great blow is wound up", -25.0, BIG, [("Omen", 0)], (0, 0))
event("Omen_Broken", "moments", "it was stopped", -23.0, BIG, [("Omen_Broken", 0)], (0, 0))
event("Won", "moments", "the fight is won", -21.0, BIG, [("Won", 0)], (0, 0))
event("Lost", "moments", "the fight is lost", -23.0, BIG, [("Lost", 0)], (0, 0))
event("Evolution", "moments", "a spell evolves", -19.0, BIG, [("Evolution", 0)], (0, 0))
event("Level", "moments", "a level", -23.0, BIG, [("Level", 0)], (0, 0))
event("Card_Deal", "cards", "a card is dealt", -34.0, UI, [("Card_Deal", 0)])
event("Card_Turn", "cards", "a card is turned", -32.0, UI, [("Card_Turn", 0)])
event("Card_Take", "cards", "this card", -28.0, UI, [("Card_Take", 0)], (0, 0))
event("Coin", "cards", "a coin", -31.0, UI, [("Coin", 0), ("@Blocks/Coins/Coins_Hit_{1-5}", -5)])
event("Find", "cards", "something worth having", -26.0, UI, [("Find", 0)], (0, 0))
for n, aim, what in (("Enters", -21.0, "a boss comes"), ("Told", -24.0, "its great blow, told"), ("Half", -21.0, "half of it is gone"), ("Falls", -20.0, "a boss falls")):
    event("Boss_" + n, "moments", what, aim, BIG, [("Boss_" + n, 0)], (0, 0))
for w, (_, aim, what) in FORMS.items():
    n = w.title().replace(" ", "_")
    event("Form_" + n, "evolutions", what, float(aim), SPELLS, [("Form_" + n, 0)], (0.4, 0.3) if w not in ("sun", "undo", "giant", "dark", "float") else (0, 0))
for n, what in (("Cook", "the pot"), ("Anvil", "the anvil"), ("Train", "the training post"), ("Read", "a page is turned"), ("Sleep", "a hero lies down to sleep"),
                ("Trade", "the trader's purse"), ("Watch", "the lookout's horn"), ("Bond", "two talk by the fire")):
    event(n, "camp", what, -28.0, UI, [(n, 0)] + ([("@Blocks/Coins/Coins_Hit_{1-5}", -5)] if n == "Trade" else []), (0, 0))

PLACE = "AudioCat_Rpg_Place"        # the way on foot: under the player's slider for what surrounds him
event("Fire_Far", "way", "a fire, some way off", -36.0, PLACE, [("Fire_Far", 0)], (0.6, 0.5), most=4)
event("Night", "way", "the night round a camp", -40.0, PLACE, [("Night", 0)], (0.5, 0.3), most=3)
event("Night_Call", "way", "something calls, far off", -38.0, PLACE, [("Night_Call", 0)], (1.0, 0.8), most=1)
for _k in range(1, 6):                  # the Singing Stones: a tune is remembered by these, so none of them wanders
    event("Stone_Note_%d" % _k, "places", "the %s stone sings" % ("first", "second", "third", "fourth", "fifth")[_k - 1], -27.0, PLACE, [("Stone_Note_%d" % _k, 0)], (0, 0), most=4)
event("Stone_All", "places", "the tune was right: all five sing", -24.0, PLACE, [("Stone_All", 0)], (0, 0), most=2)
event("Stone_Wrong", "places", "the wrong stone: a low hum", -25.0, PLACE, [("Stone_Wrong", 0)], (0, 0), most=2)
event("Stone_Rise", "places", "something comes up out of the ground", -29.0, PLACE, [("Stone_Rise", 0)], (0, 0), most=2)
event("Fox_Dig", "places", "the fox digs", -32.0, PLACE, [("Fox_Dig", 0)], (0.5, 0.6), most=2)
event("Fox_Gone", "places", "the fox's light goes out", -29.0, PLACE, [("Fox_Gone", 0)], (0, 0), most=1)

# ------------------------------------------------------------------------------------------------ 3. the mix
# Channels of our own under the game's, so that the player's sliders hold and one number moves a whole group.
MIX = {
    HITS: {"Parent": "AudioCat_SFX", "Volume": 0},
    SPELLS: {"Parent": "AudioCat_SFX", "Volume": 0},
    STATUS: {"Parent": "AudioCat_SFX", "Volume": 0},
    DIE: {"Parent": "AudioCat_SFX", "Volume": 0},
    UI: {"Parent": "AudioCat_UI", "Volume": 0},
    PLACE: {"Parent": "AudioCat_Ambient", "Volume": 0},
    BIG: {"Parent": "AudioCat_SFX", "Volume": 0, "DuckingRules": [
        {"TargetCategory": "AudioCat_Music", "DuckingVolumeDb": -9, "AttackMs": 60, "HoldMs": 200, "ReleaseMs": 1400, "Curve": "SCurve", "ReleaseCurve": "SCurve"}]},
}


# ================================================================================================ making
def crc(name):
    return zlib.crc32(name.encode()) & 0x7FFFFFFF


def write_ogg(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(K.SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", QUALITY,
                    "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-serial_offset", str(crc(os.path.basename(path)) % 100000), path],
                   input=pcm, check=True)


def read_ogg(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(K.SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").astype(float)


def render(stem):
    """The takes of a family, equally loud, the loudest top at -1.5 dBFS."""
    fn, args, takes = SOUNDS[stem]
    out = []
    for i in range(1, takes + 1):
        K.seed("%s_%d" % (stem, i))
        out.append(K.finish(fn(*args)))
    lv = [K.loud(x) for x in out]
    out = [x * K.db(-24 - v) for x, v in zip(out, lv)]
    top = max(np.max(np.abs(x)) for x in out)
    return [x * (K.db(-1.5) / top) for x in out]


def look(path):
    with open(path, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    m = K.measure(read_ogg(path))
    return {"sha256": sha, "ms": m["ms"], "start": m["start"], "faint": m["faint"], "top": m["at"], "peak": m["top"], "lufs": m["lufs"], "gone": m["gone"],
            "middle": m["middle"], "bands": m["bands"]}


def make(stems):
    old = json.load(open(LIST))["files"] if os.path.exists(LIST) else {}
    files = {}
    for stem in SOUNDS:
        names = ["%s_%d" % (stem, i) for i in range(1, SOUNDS[stem][2] + 1)]
        if stem in stems or any(n not in old or not os.path.exists(os.path.join(FILES, n + ".ogg")) for n in names):
            for n, x in zip(names, render(stem)):
                write_ogg(os.path.join(FILES, n + ".ogg"), x)
                files[n] = look(os.path.join(FILES, n + ".ogg"))
            print("%-18s %d  %6.1f LUFS" % (stem, len(names), files[names[0]]["lufs"]), flush=True)
        else:
            for n in names:
                files[n] = old[n]
    for f in sorted(os.listdir(FILES)):         # a take that is not made any more goes
        if f.endswith(".ogg") and f[:-4] not in files:
            os.remove(os.path.join(FILES, f))
            print("gone:", f)
    return files


def spread(pattern):
    """'@Blocks/Bone/Bone_Hit_{1-5}' as the game's five paths."""
    m = re.match(r"@(.*)\{(\d+)-(\d+)\}$", pattern)
    if not m:
        return ["Sounds/" + pattern[1:] + ".ogg"]
    return ["Sounds/%s%02d.ogg" % (m.group(1), i) for i in range(int(m.group(2)), int(m.group(3)) + 1)]


def power(db):
    return 10 ** (db / 10)


def build_events(files):
    game = json.load(open(GAME))["files"]
    shutil_clean(os.path.join(AUDIO, "SoundEvents", "FragmentRPG"))
    shutil_clean(os.path.join(AUDIO, "AudioCategories", "FragmentRPG"))
    out = {}
    for name, e in EVENTS.items():
        layers, total, first, tops, ends, mine, theirs = [], 0.0, None, [], [], [], []
        for lay in e["layers"]:
            ref, rel = lay[0], lay[1]
            at = lay[2] if len(lay) > 2 else 0.0
            if ref.startswith("@"):
                paths = [p for p in spread(ref)]
                missing = [p for p in paths if p not in game]
                if missing:
                    raise SystemExit("%s: not measured in the game's files (tools/sfx_game.json): %s" % (name, ", ".join(missing)))
                got = [game[p] for p in paths]
                theirs += paths
            else:
                paths = ["Sounds/FragmentRPG/%s_%d.ogg" % (ref, i) for i in range(1, SOUNDS[ref][2] + 1)]
                got = [files["%s_%d" % (ref, i)] for i in range(1, SOUNDS[ref][2] + 1)]
                mine.append(ref)
            own = 10 * math.log10(sum(power(g["lufs"]) for g in got) / len(got))
            first = own if first is None else first
            layers.append({"at": at, "paths": paths, "gain": first + rel - own})
            total += power(first + rel)
            tops.append(at * 1000 + float(np.mean([g["top"] for g in got])))
            ends.append(at * 1000 + max(g["ms"] for g in got))
        volume = e["aim"] - 10 * math.log10(total)
        # what is over +10 or would lift a file's top far over full scale is a mistake in AIM or in a recipe
        if volume > 10 or any(volume + l["gain"] > 10 for l in layers):
            raise SystemExit("%s: would need %.1f dB" % (name, volume))
        wv, wp = e["wander"]
        js = {"Volume": round(volume, 1), "AudioCategory": e["cat"], "MaxInstance": e.get("most", 8), "StartAttenuationDistance": 24.0, "MaxDistance": 48.0, "Layers": []}
        if e.get("pitch"):
            js["Pitch"] = e["pitch"]
        for l in layers:
            j = {"Files": l["paths"]}
            if abs(l["gain"]) >= 0.05:
                j["Volume"] = round(l["gain"], 1)
            if l["at"]:
                j["StartDelay"] = l["at"]
            r = {}
            if wv:
                r["MinVolume"], r["MaxVolume"] = -wv, wv
            if wp:
                r["MinPitch"], r["MaxPitch"] = -wp, wp
            if r:
                j["RandomSettings"] = {k: round(v, 2) for k, v in r.items()}
            if len(l["paths"]) > 2:
                j["RoundRobinHistorySize"] = len(l["paths"]) - 2
            js["Layers"].append(j)
        save(os.path.join(AUDIO, "SoundEvents", "FragmentRPG", name + ".json"), js)
        out[name] = {"group": e["group"], "what": e["what"], "lufs": round(e["aim"], 1), "top": round(tops[0]), "ms": round(max(ends)), "mix": e["cat"], "ours": mine, "game": theirs}
    for name, js in MIX.items():
        save(os.path.join(AUDIO, "AudioCategories", "FragmentRPG", name + ".json"), js)
    return out


def shutil_clean(folder):
    if os.path.isdir(folder):
        for f in os.listdir(folder):
            if f.endswith(".json"):
                os.remove(os.path.join(folder, f))


def save(path, js):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(js, f, indent=1)
        f.write("\n")


def borrowed():
    """The game's own events that the fight's data names, as measured: how loud each is as played, when it tops, how long it is."""
    named = set()
    for top, ends in ((os.path.join(REPO, "src", "main", "resources", "rpg"), ".json"), (os.path.join(REPO, "src", "main", "java"), ".java")):
        for folder, _, files in os.walk(top):
            for f in files:
                if f.endswith(ends) and f != os.path.basename(LIST):
                    with open(os.path.join(folder, f), encoding="utf-8") as h:
                        named |= set(re.findall(r'"(SFX_[A-Za-z0-9_]+)"', h.read()))
    game = json.load(open(GAME))["events"]
    out = {}
    for n in sorted(named):
        if n.startswith("SFX_Rpg_"):
            continue
        if n not in game:
            raise SystemExit("the game has no sound event " + n)
        lufs, _, top, ms, loops = game[n]
        if loops:
            raise SystemExit("%s goes round for ever: nothing could stop it" % n)
        if lufs is None:
            print("not measured, and so not to be used: " + n)
            continue
        out[n] = {"lufs": lufs, "top": top, "ms": ms}
    return out


def write_list(files, events):
    about = ("Written by tools/sfx_rpg.py: do not edit. files: what each .ogg of ours is, measured on the file (start: ms to within 20 dB of its top; faint: to "
             "within 40; top: ms of its top; gone: ms after it until it is 20 dB down for good; lufs: its loudest 0.4 s; bands: % of its energy under 120, 500, "
             "2000, 6000 Hz and over). events: how loud each is as played at volume 1 (lufs), when its first layer tops (ms), what it is for, and the game's own "
             "files it names. borrowed: the game's own events that any file of the plugin or its code names, as measured. part: what the parts of a hit are written at.")
    js = {"files": files, "events": events, "borrowed": borrowed()}
    with open(LIST, "w") as f:
        f.write("{\n")
        f.write(' "about": %s,\n "game": "0.8.3",\n "part": %s,\n' % (json.dumps(about), PART))
        for key in js:
            f.write(' "%s": {\n' % key)
            f.write(",\n".join('  %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in js[key].items()))
            f.write("\n }%s\n" % ("" if key == "borrowed" else ","))
        f.write("}\n")


def table(js):
    group = None
    for n, e in js["events"].items():
        if e["group"] != group:
            group = e["group"]
            print("\n%s\n%-26s %6s %5s %5s  %s" % (group.upper(), "event", "LUFS", "top", "ms", "layers"))
        print("%-26s %6.1f %5d %5d  %s%s" % (n[8:], e["lufs"], e["top"], e["ms"], ", ".join(e["ours"]), (" + the game's " + ", ".join(sorted({p.split("/")[-1].rsplit("_", 1)[0] for p in e["game"]}))) if e["game"] else ""))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", nargs="?", default="all", choices=["all", "events", "only", "table", "page"])
    a.add_argument("names", nargs="*")
    o = a.parse_args()
    if o.what == "table":
        return table(json.load(open(LIST)))
    if o.what == "page":
        import sfx_page
        return sfx_page.write(o.names[0], json.load(open(LIST)), FILES)
    unknown = [n for n in o.names if n not in SOUNDS]
    if unknown:
        raise SystemExit("no such family: " + ", ".join(unknown))
    os.makedirs(FILES, exist_ok=True)
    files = make(set(SOUNDS) if o.what == "all" else set(o.names))
    events = build_events(files)
    write_list(files, events)
    size = sum(os.path.getsize(os.path.join(FILES, f)) for f in os.listdir(FILES))
    print("%d files, %.2f MB; %d events" % (len(files), size / 1e6, len(events)))


if __name__ == "__main__":
    main()
