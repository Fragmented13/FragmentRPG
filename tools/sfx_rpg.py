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

for size, what in (("Small", "claws, a knife, a hand"), ("Blade", "a sword, a hatchet"), ("Heavy", "a great axe, a club, a slam")):
    event("Swing_" + size, "hits", "swung past, before it lands: " + what, PART, HITS, [("Swing_" + size, 0)], (1.0, 1.0))
event("Miss", "hits", "it goes past: the blow that hits nothing", PART, HITS, [("Miss", 0)], (0.8, 1.0))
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
event("Body_Light", "hits", "under a light hit: a short knock of its weight", PART, HITS, [("Body_Light", 0)])
event("Body_Heavy", "hits", "under a heavy hit: low, up to half a second", PART, HITS, [("Body_Heavy", 0)])
event("Crit", "hits", "over a critical: a crack and a ring", PART, HITS, [("Crit", 0)], (0.5, 0.0))
event("Kill", "hits", "under the blow that ends it", PART, HITS, [("Kill", 0)], (0.5, 0.5))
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
        ("Rot", "a dead thing that walks", [("@Blocks/Mushroom/Mushroom_Hit_{1-5}", 0), ("@Blocks/Spider_Web/Cocoon_Hit_{1-2}", -4)]),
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

event("Turn", "interface", "a hero's turn: one warm note, its height by the seat (D, F, G, A)", -33.0, UI, [("Ui_Turn", 0)], (0, 0))
event("Round", "interface", "a new round: a skin drum, softly", -36.0, UI, [("Ui_Round", 0)], (0, 0))
event("Warn_Light", "interface", "an enemy makes the move it told", -33.0, UI, [("Ui_Warn_Light", 0)], (0.4, 0.3))
event("Warn_Heavy", "interface", "an enemy makes a heavy move it told", -31.0, UI, [("Ui_Warn_Heavy", 0)], (0, 0))
event("Raise", "interface", "a move is picked up from the bar", -38.0, UI, [("Ui_Raise", 0)], (0, 0))
event("Choose", "interface", "the order is given", -35.0, UI, [("Ui_Choose", 0)], (0, 0))
event("No", "interface", "it cannot be done", -34.0, UI, [("Ui_No", 0)], (0, 0))
event("Move", "interface", "the eye goes to the next thing", -42.0, UI, [("Ui_Move", 0)], (0, 0))
event("Open", "interface", "a panel opens", -36.0, UI, [("Ui_Open", 0)], (0, 0))
event("Close", "interface", "a panel closes", -38.0, UI, [("Ui_Close", 0)], (0, 0))
event("Count", "interface", "one more is counted", -40.0, UI, [("Ui_Count", 0)], (0.5, 0.3))

# ------------------------------------------------------------------------------------------------ 3. the mix
# Our own four channels under the game's, so that the player's sliders hold and one number moves a whole group.
MIX = {
    HITS: {"Parent": "AudioCat_SFX", "Volume": 0},
    DIE: {"Parent": "AudioCat_SFX", "Volume": 0},
    UI: {"Parent": "AudioCat_UI", "Volume": 0},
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
    for f in ("look.json", "clips.json", "heroes.json"):
        with open(os.path.join(REPO, "src", "main", "resources", "rpg", f)) as h:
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
        if lufs is not None:
            out[n] = {"lufs": lufs, "top": top, "ms": ms}
    return out


def write_list(files, events):
    about = ("Written by tools/sfx_rpg.py: do not edit. files: what each .ogg of ours is, measured on the file (start: ms to within 20 dB of its top; faint: to "
             "within 40; top: ms of its top; gone: ms after it until it is 20 dB down for good; lufs: its loudest 0.4 s; bands: % of its energy under 120, 500, "
             "2000, 6000 Hz and over). events: how loud each is as played at volume 1 (lufs), when its first layer tops (ms), what it is for, and the game's own "
             "files it names. borrowed: the game's own events that look.json, clips.json and heroes.json name, as measured. part: what the parts of a hit are written at.")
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
