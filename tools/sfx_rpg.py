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
import sfx_recipes6 as Q     # noqa: E402
import sfx_recipes7 as Z     # noqa: E402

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
    "swallow": (1, -25, "pulled in and gone"), "hawk": (2, -26, "the bird of fire"), "ice up": (2, -27, "ice grows and shuts"),
    "ice down": (2, -25, "the ice bursts off it"), "wall up": (2, -27, "stone comes up and stands"), "wall down": (2, -24, "a wall comes down"), "giant": (1, -24, "he grows"),
    "float": (1, -27, "the ground lets go of them"), "dark": (1, -27, "the light goes"), "banner": (1, -26, "a banner is driven in"), "great die": (1, -26, "a great die comes down"),
    "thunder": (2, -23, "lightning strikes"), "rope": (1, -28, "a rope goes tight"), "rain": (2, -27, "arrows out of the sky"), "sun": (1, -26, "a sun comes up"),
    "shield flies": (2, -29, "a shield is thrown"), "spin": (2, -30, "he goes round once"), "undo": (1, -27, "the blow runs backwards"), "leap": (2, -30, "off the ground"),
    "firefly": (2, -31, "a small light darts"),
}
for _w, _f in FORMS.items():
    SOUNDS["Form_" + _w.title().replace(" ", "_")] = (getattr(R, "form_" + _w.replace(" ", "_")), (), _f[0])

# ---- the art pass of Dec 24 (tools/sfx_recipes6.py). TIMED: made to a picture's own beats, so what finish() cuts away in front is given back as the event's delay.
TIMED = {}


def timed(stem, recipe, given, takes):
    SOUNDS[stem] = (recipe, given, takes)
    TIMED[stem] = True


for _n in [k for k in SOUNDS if re.match(r"(Fire|Ice|Arcane|Earth|Wind|Light)_(Cast|Fly)", k)] + ["Loose_Light", "Loose_Heavy", "Ice_Land_Light", "Ice_Land_Heavy", "Earth_Land_Light", "Earth_Land_Heavy", "Wind_Land_Light", "Wind_Land_Heavy",
           "Shield_Up", "Shield_Hit", "Shield_Broken", "Heal", "Heal_Big", "Guard", "Numb_On", "Numb_Off", "Die_Roll", "Die_Land", "Die_Twenty", "Die_One", "Won", "Evolution", "Level"]:
    del SOUNDS[_n]              # tonight's take their place
SOUNDS["Dice_Shaken"], SOUNDS["Dice_Fall"] = (R.die_roll, (), 2), (R.die, (), 3)          # the gamblers' two bones on their box keep the sounds the d20 had
SHORT, LONG = .40, 1.07         # how long a gathering is made: the fight plays it higher or lower to fit (world/SoundBook, STEPS)
CASTS = {                       # what gathers: its recipe, what it is given besides, takes of the short one and of the long, how loud each
    "Fire": (Q.gather_fire, (), 2, 1, -31, -28), "Ice": (Q.gather_ice, (), 2, 0, -31, 0), "Storm": (Q.gather_storm, (), 2, 0, -31, 0), "Arcane": (Q.gather_arcane, (), 2, 0, -31, 0), "Light": (Q.gather_light, (), 2, 1, -31, -28),
    "Earth": (Q.gather_earth, (), 2, 1, -31, -28), "Void": (Q.gather_void, (), 2, 1, -31, -28), "Mend": (Q.gather_mend, (), 2, 1, -32, -29), "Dusk": (Q.gather_dusk, (), 1, 0, -31, 0), "Steel": (Q.gather_steel, (), 3, 2, -36, -33),
    "Dig": (Q.gather_dig, (), 3, 1, -34, -31), "Arrow": (Q.gather_bow, (), 3, 1, -33, -31), "Arrow_Bone": (Q.gather_bow, (True,), 2, 0, -32, 0), "Spear": (Q.gather_spear, (), 0, 1, 0, -31), "Stone": (Q.gather_stone, (), 2, 0, -31, 0),
    "Bomb": (Q.gather_bomb, (), 1, 1, -31, -30), "Web": (Q.gather_web, (), 1, 0, -31, 0), "Spores": (Q.gather_spores, (), 1, 0, -31, 0), "Song": (Q.gather_song, (), 2, 1, -31, -29),
}
for _n, (_f, _g, _k, _l, _, _) in CASTS.items():
    if _k:
        timed("Gather_" + _n, _f, (SHORT,) + _g, _k)
    if _l:
        timed("Gather_%s_Long" % _n, _f, (LONG,) + _g, _l)
FLIES = {"Fire": (Q.fly_fire, (), 2), "Ice": (Q.fly_ice, (), 2), "Storm": (Q.fly_storm, (), 2), "Arcane": (Q.fly_arcane, (), 2), "Light": (Q.fly_light, (), 2), "Void": (Q.fly_void, (), 2), "Mend": (Q.fly_mend, (), 2), "Dusk": (Q.fly_dusk, (), 1),
         "Arrow": (Q.fly_arrow, (0,), 3), "Arrow_Heavy": (Q.fly_arrow, (1,), 2), "Arrow_Bone": (Q.fly_bone, (), 2), "Spear": (Q.fly_spear, (), 1), "Stone": (Q.fly_stone, (), 2), "Bomb": (Q.fly_bomb, (), 1), "Web": (Q.fly_web, (), 1), "Song": (Q.fly_song, (), 1)}
for _n, (_f, _g, _k) in FLIES.items():
    timed("Fly_" + _n, _f, _g, _k)
for _n, _f, _k in (("Slash", Q.slash, (3, 3)), ("Iron", Q.iron, (2, 3)), ("Pick", Q.pick, (2, 2)), ("Lash", Q.lash, (3, 2)), ("Splash", Q.splash, (2, 2)), ("Ice_Land", Q.ice, (3, 3)), ("Earth_Land", Q.earth, (3, 3)), ("Storm_Land", Q.storm, (3, 3)), ("Void_Land", Q.tear, (3, 3))):
    timed(_n + "_Light", _f, (0,), _k[0]), timed(_n + "_Heavy", _f, (1,), _k[1])
for _n, _f, _g, _k in (("Web", Q.web, (), 2), ("Venom", Q.venom, (), 2), ("Rime", Q.rime, (), 2), ("Hand", Q.hand, (), 3), ("Bones", Q.bones, (), 2), ("Sand", Q.sand, (), 2), ("Door", Q.door, (1,), 3), ("Ram", Q.ram, (1,), 3), ("Spear", Q.spear, (), 2),
                       ("Spray", Q.spray, (), 2), ("Blast", Q.blast, (1,), 3), ("Edge", Q.edge, (), 2), ("Eruption", Q.erupt, (), 2), ("Splat", Q.splat, (), 1)):
    timed(_n, _f, _g, _k)
GROUND = {"Quake": 2, "Furrow": 2, "Blaze": 2, "Rime": 1, "Void": 2, "Bog": 1, "Dust": 2, "Light": 1, "Signs": 1, "Forks": 1}
for _n, _k in GROUND.items():
    timed("Ground_" + _n, getattr(Q, "ground_" + _n.lower()), (), _k)
STUFFS = {"Ward": "light", "Iron": "iron", "Rock": "rock"}
for _n, _g in STUFFS.items():
    for _w, _f, _k in (("Up", Q.shield_on, 1), ("Hit", Q.shield_struck, 3), ("Cracks", Q.shield_cracks, 1), ("Broken", Q.shield_bursts, 1), ("Off", Q.shield_off, 1)):
        timed("Shield_%s_%s" % (_n, _w), _f, (_g,), _k)
MENDS = {"Mend": (Q.mend, 2), "Mend_Great": (Q.mend_great, 1), "Mend_Small": (Q.mend_small, 2), "Mend_Dark": (Q.mend_dark, 1), "Mend_Light": (Q.mend_light, 1), "Mend_Blood": (Q.mend_blood, 1), "Undo": (Q.undo, 1), "Rises": (Q.rises, 1)}
for _n, (_f, _k) in MENDS.items():
    timed(_n, _f, (), _k)
GIFTS = {               # what a friend gives, or he himself: what it is, how loud
    "Edge": ("a stronger blow to come: a burning sword", -28), "Shout": ("a cry that lifts the band", -27), "Howl": ("a howl", -28), "Fury": ("blood is up: great claws", -28), "Swift": ("a move for free: wind round the feet", -29),
    "Sidestep": ("a sidestep more: small wings", -31), "Song": ("a song: golden notes", -28), "Chant": ("a chant: signs on the ground", -28), "Taunt": ("here I am: a crest and two swords", -27), "Line": ("the line holds: a tower of iron", -27),
    "Bastion": ("the fortress: four towers", -25), "Sanctuary": ("shelter: a dome of light", -27), "Die": ("a die is added to his next roll", -30), "Keen": ("the better of two dice", -30), "Flip": ("a flip is given back", -30),
    "Mana": ("mana: blue drops", -30), "Charge": ("his great move fills", -30), "Aim": ("she has marked it", -30), "Guard": ("a guard is set", -28)}
for _n in GIFTS:
    timed("Gift_" + _n, Q.gift_wall if _n in ("Line", "Bastion") else getattr(Q, "gift_" + _n.lower()), {"Line": (0,), "Bastion": (1,)}.get(_n, ()), 3 if _n == "Guard" else 2 if _n == "Line" else 1)
for _n, _f, _k in (("Frozen_On", Q.frozen_on, 1), ("Frozen_Off", Q.frozen_off, 1), ("Numb_On", Q.chain_on, 2), ("Numb_Off", Q.chain_off, 1), ("Thorns_On", Q.thorns_on, 1), ("Thorns_Off", Q.thorns_off, 1), ("Stones_On", Q.stones_on, 1), ("Spores_On", Q.spores_on, 1),
                   ("Spores_Off", Q.spores_off, 1), ("Mist_On", Q.mist_on, 1), ("Ash_On", Q.ash_on, 1), ("Petals_On", Q.petals_on, 1), ("Bared", Q.bared, 1), ("Bleeds", Q.bleeds, 1), ("Turned", Q.turned, 1), ("Cowers", Q.cowers, 2), ("Rim_Tight", Q.rim_tightens, 2),
                   ("Rim_White", Q.rim_white, 1), ("Row_Fire", Q.row_fire, 4), ("Row_Ice", Q.row_ice, 3), ("Row_Earth", Q.row_earth, 3), ("Row_Storm", Q.row_storm, 4), ("Row_Arcane", Q.row_arcane, 2), ("Row_Light", Q.row_light, 2), ("Row_Void", Q.row_void, 3),
                   ("Row_Spores", Q.row_spores, 3), ("Row_Arrows", Q.row_arrows, 3), ("Whirls", Q.whirls, 2), ("Wave_Blast", Q.heart_blast, 2), ("Wave_Hole", Q.heart_hole, 1),
                   ("Die_Dish", Q.die_dish, 4), ("Die_Twenty", Q.die_best, 1), ("Die_One", Q.die_worst, 1), ("Victory_Small", Q.victory_small, 1), ("Victory_Great", Q.victory_great, 1), ("Victory_Land", Q.victory_land, 1), ("Victory_Die", Q.victory_die, 1), ("Journey_Won", Q.journey_won, 1), ("Gate_Opens", Q.gate_opens, 1), ("Standard_Falls", Q.standard_falls, 1), ("Fire_Wakes", Q.fire_wakes, 1), ("Lamp_Lit", Q.lamp_lit, 3),
                   ("Level", Q.level_up, 1), ("Boss_Tooth", Q.boss_tooth, 1), ("Map_Opens", Q.map_opens, 1), ("Map_Stone", Q.map_stone, 2), ("Map_Folds", Q.map_folds, 1), ("Way_Lifts", Q.way_lifts, 2), ("Found", Q.found_hops, 1),
                   ("Wolf_Climbs", Q.wolf_climbs, 1), ("Wolf_Bites", Q.wolf_bites, 2), ("Wolf_Sinks", Q.wolf_sinks, 1)):
    timed(_n, _f, (), _k)
timed("Die_Air", Q.die_air, (.20,), 3), timed("Die_Air_Long", Q.die_air, (.42,), 3)
GOES = {"Dust": 2, "Bone": 2, "Wood": 1, "Void": 2, "Ember": 1}
for _n, _k in GOES.items():
    timed("Goes_" + _n, Q.goes, (_n.lower(),), _k)
GREAT = {               # the great moves: as it gathers, as it strikes, what each is
    "Rift": (Q.rift_gathers, Q.rift, "Earthsplitter"), "Bile": (Q.bile_gathers, Q.bile, "the Burst"), "Roots": (Q.roots_gather, Q.roots, "the Shriek"), "Furnace": (Q.furnace_gathers, Q.furnace, "Furnace Spin"), "Belly": (Q.belly_gathers, Q.quake, "Belly Quake"),
    "Roar": (Q.void_gathers, Q.void_rips, "Rift Roar"), "Mountain": (Q.stones_rise, Q.mountain, "Mountain Slam"), "Stare": (Q.stare_gathers, Q.stare, "the Great Stare")}
for _n, (_a, _b, _) in GREAT.items():
    timed("Great_%s_Gathers" % _n, _a, (), 1), timed("Great_%s_Strikes" % _n, _b, (), 1)
for _n in Q.EVOLVES:
    timed("Evolve_" + _n.capitalize(), Q.evolves, (_n,), 1)
ENTERS = {"Wall": "through a wall", "Plates": "plate by plate", "Feast": "through his own table", "Air": "out of the torn air", "Stone": "a giant wakes", "Sky": "the sky opens", "Roots": "out of the roots"}
for _n in ENTERS:
    timed("Enters_" + _n, getattr(Q, "enters_" + _n.lower()), (), 1)

# ---- the night of Dec 24 (tools/sfx_recipes7.py): how the eight great ones fall
for _n, (_f, _, _) in Z.FALLS.items():
    timed("Falls_" + _n, _f, (), 1)
for _n, (_f, _g, _k, _, _, _, _, _) in Z.REST.items():             # and what was silent, or had somebody else's sound: the way, what was won, who speaks, what flies between two, three voices
    timed(_n, _f, _g, _k)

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

event("Die_Air", "die", "the d20 is thrown, and turns in the air", -35.0, DIE, [("Die_Air", 0)], (0.6, 0.6), go=.20)
event("Die_Air_Long", "die", "it is a while in the air", -34.0, DIE, [("Die_Air_Long", 0)], (0.6, 0.6), go=.42)
event("Die_Dish", "die", "it falls into its dish and lies", -28.0, DIE, [("Die_Dish", 0)], (0.6, 0.5))
event("Die_Flip", "die", "a die is turned over", -27.0, DIE, [("Die_Flip", 0)], (0.4, 0.3))
event("Die_Twenty", "die", "a natural 20 of the party's", -24.0, DIE, [("Die_Twenty", 0)], (0, 0))
event("Die_Twenty_Foe", "die", "a natural 20 against you", -25.0, DIE, [("Die_Twenty_Foe", 0)], (0, 0))
event("Die_One", "die", "a natural 1: the stone cracks", -27.0, DIE, [("Die_One", 0)], (0, 0))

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
for n in ("Fire", "Ice", "Arcane", "Earth", "Storm", "Light"):
    low = "the storm" if n == "Storm" else n.lower()
    for w, weight in enumerate(("Light", "Heavy")):
        event("%s_Land_%s" % (n, weight), "spells", "%s lands%s" % (low, ", hard" if w else ""), PART, SPELLS,
              [("%s_Land_%s" % (n, weight), 0)] + (OWN[n][w] if n in OWN else []), (0.6, 0.8 if n not in ("Arcane", "Light") else 0.0))
for n, on, off in (("Burn", "it catches fire", "the fire goes out"), ("Chill", "frost closes on it", "it thaws"), ("Stagger", "it is knocked off its feet", "it finds its feet"),
                   ("Buffet", "the wind throws it about", "the wind lets go"), ("Dazzle", "light in its eyes", "it sees again"), ("Numb", "all feeling goes", "feeling comes back")):
    event(n + "_On", "status", on, -29.0, STATUS, [(n + "_On", 0)], (0.4, 0.4 if n not in ("Chill", "Dazzle") else 0))
    event(n + "_Off", "status", off, -35.0, STATUS, [(n + "_Off", 0)], (0.4, 0.4 if n not in ("Chill", "Dazzle") else 0))
event("Burn_Tick", "status", "the fire bites", -30.0, STATUS, [("Burn_Tick", 0)])
event("Mark", "status", "one is marked", -31.0, STATUS, [("Mark", 0)], (0, 0))
event("Boost", "gifts", "a class power", -27.0, STATUS, [("Boost", 0)], (0, 0))
event("Omen", "moments", "a great blow is wound up", -25.0, BIG, [("Omen", 0)], (0, 0))
event("Omen_Broken", "moments", "it was stopped", -23.0, BIG, [("Omen_Broken", 0)], (0, 0))
event("Lost", "moments", "the fight is lost", -23.0, BIG, [("Lost", 0)], (0, 0))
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
event("Dice_Shaken", "places", "two bones shaken in a hand", -34.0, PLACE, [("Dice_Shaken", 0)], (0.8, 0.8), most=4)
event("Dice_Fall", "places", "bones fall on a box", -29.0, PLACE, [("Dice_Fall", 0)], (0.6, 0.5), most=4)
event("Fox_Dig", "places", "the fox digs", -32.0, PLACE, [("Fox_Dig", 0)], (0.5, 0.6), most=2)
event("Fox_Gone", "places", "the fox's light goes out", -29.0, PLACE, [("Fox_Gone", 0)], (0, 0), most=1)

# ---- the art pass of Dec 24: what each new look is heard as. look.json, sounds, says which look has which (casts, landings, ground, shields, pictures, waves ...).
CASTS_, FAR = "AudioCat_Rpg_Spells", 0.4
WHAT = {"Fire": "coals and flames", "Ice": "chips of ice", "Storm": "lightning between splinters of copper", "Arcane": "a gem in rings of marks", "Light": "petals that shut round a light", "Earth": "slabs the ground lets go of", "Void": "a hole the world falls into",
        "Mend": "a sprig that grows", "Dusk": "a withered sprig", "Steel": "a glint along a weapon", "Dig": "an animal that digs in", "Arrow": "a bow is drawn", "Arrow_Bone": "a dead archer's bow is drawn", "Spear": "a spear is drawn back", "Stone": "a boulder is lifted",
        "Bomb": "a fuse burns in the hand", "Web": "thread is wound", "Spores": "toadstools swell", "Song": "a hand on the strings"}
SINGS = ("Ice", "Arcane", "Light", "Mend", "Dusk", "Song")            # these have notes: none of them wanders
for _n, (_, _, _k, _l, _a, _b) in CASTS.items():
    if _k:
        event("Gather_" + _n, "casts", "gathers: " + WHAT[_n], float(_a), CASTS_, [("Gather_" + _n, 0)], (0.6, 0.0 if _n in SINGS else 0.4), go=SHORT)
    if _l:
        event("Gather_%s_Long" % _n, "casts", "gathers, slowly: " + WHAT[_n], float(_b), CASTS_, [("Gather_%s_Long" % _n, 0)], (0.3, 0.0 if _n in SINGS else 0.2), go=LONG)
for _n in ("Fire", "Ice", "Storm", "Light", "Arcane", "Earth", "Void"):         # an arrow that is also something else: the bow, and that
    event("Gather_Arrow_" + _n, "casts", "a bow is drawn, and on it: " + WHAT[_n], -31.0, CASTS_, [("Gather_Arrow", 0), ("Gather_" + _n, -2)], (0.4, 0.0), go=SHORT)
    if _n != "Earth":
        event("Fly_Arrow_" + _n, "flights", "an arrow of %s goes over" % ("lightning" if _n == "Storm" else _n.lower()), -29.0, CASTS_, [("Fly_Arrow", 0), ("Fly_" + _n, -2)], (0.4, 0.0))
event("Fly_Arrow_Earth", "flights", "an arrow of flint goes over", -29.0, CASTS_, [("Fly_Arrow_Heavy", 0), ("Fly_Stone", -5)], (0.4, 0.3))
event("Fly_Arrow_Long", "flights", "the long shaft goes over", -28.0, CASTS_, [("Fly_Arrow_Heavy", 0), ("Fly_Spear", -3)], (0.3, 0.2), pitch=-2)
for _n, _w in (("Fire", "a comet of coals goes over"), ("Ice", "a lance of ice goes over"), ("Storm", "a dart of lightning goes over in jumps"), ("Arcane", "the arcane bolt goes over"), ("Light", "a shaft of light goes over"), ("Void", "a hole goes over"), ("Mend", "a flower sails to a friend"), ("Dusk", "a withered one does"),
               ("Arrow", "an arrow leaves, and goes over"), ("Arrow_Heavy", "a fully drawn arrow does"), ("Arrow_Bone", "a crooked one does"), ("Spear", "a spear goes over"), ("Stone", "a boulder goes over"), ("Bomb", "a lit bomb goes over in a bow"), ("Web", "a net opens on its way"), ("Song", "notes fly")):
    event("Fly_" + _n, "flights", _w, -30.0, CASTS_, [("Fly_" + _n, 0)], (0.6, 0.0 if _n in ("Light", "Mend", "Dusk", "Song", "Arcane") else 0.5))


def lands(name, what, light, heavy=None, wander=(0.8, 1.0), **more):
    """A landing's contact, for a light blow and for a heavy one: layers of ours, and the game's own under them where they are better than anything drawn."""
    for weight, layers in (("Light", light), ("Heavy", heavy or light)):
        event("Hit_%s_%s" % (name, weight), "landings", what + (", hard" if weight == "Heavy" else ""), PART, HITS, layers, wander if weight == "Light" else (wander[0], wander[1] * .8), **more)


def both(stem, *more):
    return [(stem + "_Light", 0)] + list(more), [(stem + "_Heavy", 0)] + list(more)


IRON_, STONE_ = ("@Weapons/Shield/Shield_T1_Impact_{1-3}", -8), ("@Blocks/Stone/Stone_Hit_{7-14}", -8)
lands("Slash", "a great sword goes through", [("Slash_Light", 0)], [("Slash_Heavy", 0), ("@Weapons/Sword/T2/Impacts/Sword_T2_Impact_{1-3}", -8)])
lands("Great_Blade", "the executioner's cut", [("Slash_Heavy", 0), ("Pick_Heavy", -7, .067)], pitch=-2)
lands("Fiend", "the Fiend's sword", *both("Slash", ("Edge", -5)))
lands("Green_Blade", "the Fiend's executioner's cut", [("Slash_Heavy", 0), ("Edge", -4)], pitch=-3)
lands("Iron", "a mass of iron lands", *both("Iron", ("@Blocks/Metal/Metal_Hit_{1-3}", -9)))
lands("Iron_Fist", "a fist of iron lands", [("Thud_Light", 0), ("Iron_Light", -2)], [("Thud_Heavy", 0), ("Iron_Heavy", -2)])
lands("Pick", "a pick's point goes in", *both("Pick", STONE_))
lands("Lash", "a root or a tentacle cracks down", *both("Lash"))
lands("Void_Lash", "a tentacle of the void cracks down", *both("Lash", ("Edge", -4)))
lands("Tongue", "a long wet tongue slaps down", [("Lash_Light", 0), ("Splash_Light", -3)], [("Lash_Heavy", 0), ("Splash_Light", -3)])
lands("Web", "a net shuts", [("Web", 0)], wander=(0.6, 0.8))
lands("Venom", "fangs, and what they leave", [("Bite_Light", 0), ("Venom", -1)], [("Bite_Heavy", 0), ("Venom", -1)])
lands("Rot_Bite", "rotten teeth", [("Bite_Light", 0), ("Splash_Light", -5)], [("Bite_Heavy", 0), ("Splash_Light", -5)])
lands("Rot_Fist", "a rotten fist", [("Thud_Light", 0), ("Splash_Light", -3)], [("Thud_Heavy", 0), ("Splash_Heavy", -4)])
lands("Bile", "bile goes over him", [("Splash_Light", 0)], [("Splash_Heavy", 0)])
lands("Cold_Hand", "a hand of ice closes", [("Hand", 0), ("Rime", -1)])
lands("Grave_Hand", "a hand of bone closes", [("Hand", 0), ("Bones", -2)])
lands("Numb_Claw", "claws as cold as the moon", [("Claw_Light", 0), ("Rime", -3)], [("Claw_Heavy", 0), ("Rime", -3)])
lands("Void", "the air is slit and folds shut", *both("Void_Land"), wander=(0.6, 0.6))
lands("Void_Nip", "a small jaw of the void", [("Bite_Light", 0), ("Edge", -3)], [("Bite_Heavy", 0), ("Edge", -3)])
lands("Void_Claw", "claws of the void", [("Claw_Light", 0), ("Edge", -3)], [("Claw_Heavy", 0), ("Edge", -3)])
lands("Void_Club", "a club with something in it", [("Thud_Light", 0), ("Edge", -3)], [("Thud_Heavy", 0), ("Edge", -3)])
lands("Void_Stomp", "a stomp that burns violet", *both("Earth_Land", ("Edge", -3)))
lands("Stone", "stone lands, and its pieces come down", *both("Earth_Land", STONE_))
lands("Sand", "sand in the eyes", [("Sand", 0)], wander=(0.6, 1.0))
lands("Door", "a whole door", [("Door", 0), ("@Blocks/Wood/Wood_Hit_{1-5}", -7)])
lands("Ram", "a hard head at a run", [("Ram", 0)])
lands("Spear", "a spear goes in and stands", [("Spear", 0)], wander=(0.6, 0.8))
lands("Spray", "a stream of fire washes over him", [("Spray", 0)], wander=(0.6, 0.6))
lands("Blast", "a bomb of iron bursts", [("Blast", 0)], wander=(0.6, 0.8))
lands("Eruption", "it breaks out from below", [("Eruption", 0)], wander=(0.6, 0.6))
lands("Thorns", "thorned vines are dragged across him", [("Claw_Light", 0), ("Thorns_Off", -5)], [("Claw_Heavy", 0), ("Thorns_Off", -5)])
lands("Splat", "a goblin arrives", [("Splat", 0)], wander=(0.4, 0.6))
lands("Spores", "a puffball bursts on him", [("Row_Spores", 0)])
for _n, _w in (("Quake", "cracks, slabs, dust"), ("Furrow", "the cut runs on through the ground"), ("Blaze", "a ring of flames"), ("Rime", "ferns of rime"), ("Void", "it goes black, and shuts"), ("Bog", "a sour pool"), ("Dust", "a ring of dust"), ("Light", "plates of light"), ("Signs", "a circle of signs"), ("Forks", "lightning runs out")):
    event("Ground_" + _n, "ground", "under a heavy blow: " + _w, -32.0 if _n not in ("Light", "Signs") else -33.0, HITS, [("Ground_" + _n, 0)], (0.6, 0.0 if _n in ("Light", "Signs") else 0.6))
for _n, _w, _up, _hit, _broken in (("Ward", "a shield of light", [], [], [("@Blocks/Glass/Glass_Break_{1-5}", -8)]), ("Iron", "a shield of iron", [IRON_], [("@Weapons/Shield/Shield_T1_Impact_{1-3}", -6)], [("@Blocks/Metal/Metal_Hit_{1-3}", -8)]), ("Rock", "a shield of rock", [], [("@Blocks/Stone/Stone_Hit_{7-14}", -7)], [("@Blocks/Stone/Stone_Hit_Debris_{1-4}", -6)])):
    still = 0.0 if _n == "Ward" else 0.4
    event("Shield_%s_Up" % _n, "shields", _w + " locks round a body", -28.0, STATUS, [("Shield_%s_Up" % _n, 0)] + ([(_up[0][0], _up[0][1], .333)] if _up else []), (0.3, still))
    event("Shield_%s_Hit" % _n, "shields", _w + " takes a blow", PART, HITS, [("Shield_%s_Hit" % _n, 0)] + _hit, (0.6, 0.3 + still))
    event("Shield_%s_Cracks" % _n, "shields", _w + " is down to its last plate", -26.0, STATUS, [("Shield_%s_Cracks" % _n, 0)], (0.3, still))
    event("Shield_%s_Broken" % _n, "shields", _w + " bursts", -24.0, STATUS, [("Shield_%s_Broken" % _n, 0)] + _broken, (0.3, still))
    event("Shield_%s_Off" % _n, "shields", _w + " folds up", -35.0, STATUS, [("Shield_%s_Off" % _n, 0)], (0.3, still))
for _n, _a, _w in (("Mend", -28, "leaves wind up, two buds open"), ("Mend_Great", -26, "a mend for the whole band"), ("Mend_Small", -31, "a turn's drop of health"), ("Mend_Dark", -28, "a mend that is taken from somebody"), ("Mend_Light", -28, "a mend that comes as light"),
                   ("Mend_Blood", -28, "a wound closes with what was taken"), ("Undo", -27, "the last hit is taken back"), ("Rises", -22, "one of ours stands up again")):
    event(_n, "mends", _w, float(_a), BIG if _n == "Rises" else STATUS, [(_n, 0)], (0.3, 0))
for _n, (_w, _a) in GIFTS.items():
    event("Gift_" + _n, "gifts", _w, float(_a), STATUS, [("Gift_" + _n, 0)] + ([("@Weapons/Shield/Shield_T1_Impact_{1-3}", -8, {"Guard": .062, "Line": .15}[_n])] if _n in ("Guard", "Line") else []), (0.3, 0.5 if _n == "Guard" else 0))
for _n, _a, _w in (("Frozen_On", -28, "a wall of ice shuts round it"), ("Frozen_Off", -31, "the ice bursts off it"), ("Thorns_On", -30, "brambles arch out of the ground"), ("Thorns_Off", -35, "they draw back"), ("Stones_On", -31, "stones go round him"), ("Spores_On", -31, "puffballs come up"), ("Spores_Off", -36, "they are gone"),
                   ("Mist_On", -32, "mist rolls round it"), ("Ash_On", -32, "ash comes down on it"), ("Petals_On", -32, "roses open about it"), ("Bared", -29, "its armour is torn off"), ("Bleeds", -32, "it bleeds"), ("Turned", -30, "it is turned against its own"), ("Cowers", -33, "it dares not")):
    event(_n, "status", _w, float(_a), STATUS, [(_n, 0)], (0.4, 0.0 if _n in ("Petals_On", "Turned") else 0.4))
event("Rim_Tight", "status", "the rim round a told blow tightens", -36.0, STATUS, [("Rim_Tight", 0)], (0.5, 0.4))
event("Rim_White", "status", "the rim goes white: it comes now", -28.0, STATUS, [("Rim_White", 0)], (0, 0))
for _n, _w in (("Dust", "to dust"), ("Bone", "to bones"), ("Wood", "to wood and leaves"), ("Void", "to black glass"), ("Ember", "to coals")):
    event("Goes_" + _n, "ends", "a body breaks up %s, and a light leaves it" % _w, -33.0, STATUS, [("Goes_" + _n, 0)], (0.4, 0.4))
for _n, _w in (("Fire", "a row of flames"), ("Ice", "a row of spikes"), ("Earth", "a row of slabs"), ("Storm", "it strikes the ground"), ("Arcane", "a round of marks"), ("Light", "a flower of light"), ("Void", "the ground tears"), ("Spores", "a puffball"), ("Arrows", "arrows stand in the ground")):
    event("Row_" + _n, "waves", "a wave, step by step: " + _w, -29.0, SPELLS, [("Row_" + _n, 0)], (1.0, 0.0 if _n in ("Arcane", "Light") else 0.8), most=16)
event("Whirls", "waves", "whirls of wind run through them", -28.0, SPELLS, [("Whirls", 0)], (0.4, 0.4))
event("Wave_Blast", "waves", "the heart of an explosion", -24.0, SPELLS, [("Wave_Blast", 0)], (0.4, 0.4))
event("Wave_Hole", "waves", "a hole over the middle of them", -25.0, SPELLS, [("Wave_Hole", 0)], (0.3, 0))
for _n, (_, _, _w) in GREAT.items():
    event("Great_%s_Gathers" % _n, "great", _w + " gathers", -27.0, BIG, [("Great_%s_Gathers" % _n, 0)], (0, 0), most=2)
    event("Great_%s_Strikes" % _n, "great", _w + " strikes", -20.0, BIG, [("Great_%s_Strikes" % _n, 0)], (0, 0), most=2)
for _n, _a, _w in (("Small", -22, "a fight is won: the standard in the ground"), ("Great", -21, "a great one is down: his trophy"), ("Land", -20, "a land is free")):
    event("Victory_" + _n, "moments", _w, float(_a), BIG, [("Victory_" + _n, 0)], (0, 0), most=1)
event("Victory_Die", "moments", "a fight is won: the great die", -22.0, BIG, [("Victory_Die", 0)], (0, 0), most=1)
event("Journey_Won", "moments", "the whole way is walked: the gate, ten lights, the sun", -20.0, BIG, [("Journey_Won", 0)], (0, 0), most=1)
event("Gate_Opens", "moments", "the gate of a land opens before them", -26.0, BIG, [("Gate_Opens", 0)], (0, 0), most=1)
event("Standard_Falls", "moments", "nobody holds the standard up any more", -27.0, BIG, [("Standard_Falls", 0)], (0, 0), most=1)
event("Fire_Wakes", "camp", "the camp's fire is lit", -26.0, PLACE, [("Fire_Wakes", 0)], (0, 0), most=2)
event("Lamp_Lit", "camp", "one lamp more is lit", -36.0, PLACE, [("Lamp_Lit", 0)], (0.5, 0), most=9)
event("Level", "moments", "a level: rings of light run up them", -24.0, BIG, [("Level", 0)], (0, 0))
for _n in Q.EVOLVES:
    event("Evolve_" + _n.capitalize(), "moments", "a spell becomes another: " + _n, -21.0, BIG, [("Evolve_" + _n.capitalize(), 0)], (0, 0), most=2)
event("Boss_Tooth", "moments", "a tooth of his bar breaks: he has changed", -24.0, BIG, [("Boss_Tooth", 0)], (0, 0), most=2)
for _n, _w in ENTERS.items():
    event("Enters_" + _n, "moments", "a great one comes in: " + _w, -21.0, BIG, [("Enters_" + _n, 0)], (0, 0), most=1)
event("Map_Opens", "map", "the map is taken out, its clouds blow off", -31.0, UI, [("Map_Opens", 0)], (0, 0))
event("Map_Stone", "map", "a stone of the road is lit", -37.0, UI, [("Map_Stone", 0)], (0.3, 0), most=16)
event("Map_Folds", "map", "the map is folded", -34.0, UI, [("Map_Folds", 0)], (0, 0))
event("Way_Lifts", "map", "a way's sheet lifts", -35.0, UI, [("Way_Lifts", 0)], (0.3, 0))
event("Found", "map", "what is found hops up", -29.0, UI, [("Found", 0)], (0, 0))
for _n, _a, _w in (("Climbs", -26, "the lava wolf climbs out"), ("Bites", -25, "he runs, and bites"), ("Sinks", -30, "the lava takes him back")):
    event("Wolf_" + _n, "evolutions", _w, float(_a), SPELLS, [("Wolf_" + _n, 0)], (0.4, 0.3))

# ---- the night of Dec 24: how the eight great ones fall. moments.json, sounds, gives each its word. Where the game has a recording of the stuff itself, it lies under ours, softly.
STONES_, IRONS_, PLANKS_, GLASSES_ = "@Blocks/Stone/Stone_Hit_{7-14}", "@Blocks/Metal/Metal_Hit_{1-3}", "@Blocks/Wood/Wood_Hit_{1-5}", "@Blocks/Glass/Glass_Break_{1-5}"
UNDER = {"Bell": [(IRONS_, -13)], "Blades": [("@Weapons/Sword/T2/Impacts/Sword_T2_Impact_{1-3}", -11, .033)], "Plates": [(IRONS_, -9), (IRONS_, -13, .60)], "Table": [(PLANKS_, -8), (PLANKS_, -12, .55)], "Giant": [(STONES_, -8, .417), (STONES_, -7, .69), ("@Blocks/Stone/Stone_Hit_Debris_{1-4}", -10, .80)],
         "Sky": [(GLASSES_, -11, .53)], "Shuts": [(PLANKS_, -9, 1.033)], "Gap": [(GLASSES_, -14, .30)], "Withers": [("@Blocks/Wood/Branch_Break_{1-3}", -12, .23)], "Heart": [(STONES_, -8)]}
for _n, (_, _a, _w) in Z.FALLS.items():
    event("Falls_" + _n, "moments", _w, float(_a), BIG, [("Falls_" + _n, 0)] + UNDER.get(_n, []), (0, 0), most=2)
for _n, (_, _, _, _g, _c, _a, _r, _w) in Z.REST.items():
    event(_n, _g, _w, float(_a), "AudioCat_Rpg_" + _c, [(_n, 0)], _r, most=12 if _n == "Spoils_Coin" else 4)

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


CUT = {}


def render(stem):
    """The takes of a family, equally loud, the loudest top at -1.5 dBFS."""
    fn, args, takes = SOUNDS[stem]
    out, CUT[stem] = [], []
    for i in range(1, takes + 1):
        K.seed("%s_%d" % (stem, i))
        x = np.asarray(fn(*args), float)
        a = np.abs(K.high(x, 28.0))
        CUT[stem].append(max(0, int(np.argmax(a > np.max(a) * K.db(-36.0))) - 48) * 1000 / K.SR)       # as finish() cuts it
        out.append(K.finish(x))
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
            if stem in TIMED and max(CUT[stem]) >= 5:
                for n, c in zip(names, CUT[stem]):
                    files[n]["cut"] = round(c)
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
                at += round(float(np.mean([g.get("cut", 0) for g in got])) / 1000, 3)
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
        if "go" in e:
            out[name]["go"] = round(e["go"] * 1000)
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
             "files it names; go: when a gathering is let go of, ms. A file's cut: what was silent before it, ms, which its event waits. borrowed: the game's own events that any file of the plugin or its code names, as measured. part: what the parts of a hit are written at.")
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
