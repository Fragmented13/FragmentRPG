#!/usr/bin/env python3
"""
A fight one can listen to outside the game: every sound of ours at the moment, the loudness and the pitch the plugin would
play it with, mixed into one file.

    mvn -o -q test -Dtest=SoundTest -Dsounds.fight=/tmp/fight.json      a whole fight of the rules, as world/SoundSheet writes it
    python3 tools/sfx_mix.py /tmp/fight.json fight.ogg                   mixes it, and prints what the file measures

What is in it and what is not: a layer of an event of ours that is one of the game's own files is not here (nothing of the
game's is in this repository), so the creatures' cries are missing, and what was hit (bone, hide, iron) is a stand-in of ours,
a plain knock of that stuff, marked in the printed table. The game's own mixer (its categories, the player's sliders, music)
is not here either. One gain is put on the whole so that a phone plays it loud enough, and printed; the steps between the
sounds are the game's.
"""
import collections
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_kit as K          # noqa: E402

REPO = os.path.dirname(HERE)
EVENTS = os.path.join(REPO, "assets", "Server", "Audio", "SoundEvents", "FragmentRPG")
SOUNDS = os.path.join(REPO, "assets", "Common")
LOUD = -11.0        # what the loudest 0.4 s of the file is brought to, LUFS
CEILING = -1.2      # no sample above this, dBFS

# a stand-in for what was hit: matter's lowest and highest height (Hz), how many, tilt, how long (s)
STUFF = {"Mushroom": (110, 900, 40, -4, (.035, .010)), "Grass": (300, 4200, 50, -2, (.015, .006)), "Bone": (620, 5200, 22, -1.5, (.040, .010)), "Cocoon": (260, 2600, 34, -3, (.030, .008)),
         "Metal": (900, 9000, 16, -1, (.16, .05)), "Stone": (240, 3400, 70, -3, (.045, .009)), "Wood": (230, 3000, 30, -2.5, (.060, .010)), "Ice": (1100, 9000, 40, -1, (.06, .02))}


def read(path, cache={}):
    if path not in cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(K.SR), "-"], capture_output=True, check=True).stdout
        cache[path] = np.frombuffer(raw, "<f4").astype(float)
    return cache[path]


def stand_in(path, game, cache={}):
    """What was hit, as a plain knock of ours at the loudness the game's file has; None for any other file of the game's."""
    m = re.match(r"Sounds/Blocks/[A-Za-z_]+/([A-Za-z]+)_Hit", path)
    if not m or m.group(1) not in STUFF:
        return None
    if path not in cache:
        K.seed("stand-in " + path)
        x = K.finish(K.hit(.45, K.touches(5, .02, .02, .0008), K.matter(*STUFF[m.group(1)][:4], STUFF[m.group(1)][4])))
        cache[path] = x * K.db(game[path]["lufs"] - K.loud(x))
    return cache[path]


def bend(x, by):
    if abs(by - 1) < 1e-4:
        return x
    return np.interp(np.arange(0, len(x) - 1, by), np.arange(len(x)), x)


def mix(fight):
    rng = np.random.default_rng(20261222)
    game = json.load(open(os.path.join(HERE, "sfx_game.json")))["files"]
    out = np.zeros(int(fight["ms"] * K.SR / 1000) + K.SR)
    events, last = {}, collections.defaultdict(collections.deque)
    left, stood, played = collections.Counter(), collections.Counter(), 0
    for n in fight["notes"]:
        name = n["event"]
        if not name.startswith("SFX_Rpg_"):
            left[name] += 1
            continue
        if name not in events:
            events[name] = json.load(open(os.path.join(EVENTS, name + ".json")))
        e = events[name]
        for i, layer in enumerate(e["Layers"]):
            files, seen = layer["Files"], last[name, i]
            pick = [f for f in files if f not in seen] or files
            path = pick[int(rng.integers(len(pick)))]
            seen.append(path)
            while len(seen) > layer.get("RoundRobinHistorySize", 0):
                seen.popleft()
            if path.startswith("Sounds/FragmentRPG/"):
                x = read(os.path.join(SOUNDS, path))
            else:
                x = stand_in(path, game)
                if x is None:
                    left[path.split("/")[-1].rsplit("_", 1)[0]] += 1
                    continue
                stood[path.split("/")[-1].rsplit("_", 1)[0]] += 1
            r = layer.get("RandomSettings", {})
            gain = e.get("Volume", 0) + layer.get("Volume", 0) + rng.uniform(r.get("MinVolume", 0), r.get("MaxVolume", 0)) + 20 * np.log10(max(1e-4, n["volume"]))
            half = e.get("Pitch", 0) + rng.uniform(r.get("MinPitch", 0), r.get("MaxPitch", 0))
            x = bend(x, n["pitch"] * 2 ** (half / 12)) * K.db(gain)
            at = int((n["at"] + 1000 * layer.get("StartDelay", 0)) * K.SR / 1000)
            x = x[:max(0, len(out) - at)]
            out[at:at + len(x)] += x
            played += 1
    return out, played, stood, left


def loudness(x):
    """The loudest 0.4 s of a long sound, LUFS: a second at a time, half a second apart."""
    step, size = K.SR // 2, K.SR
    return max(K.loud(x[i:i + size]) for i in range(0, max(1, len(x) - size), step) if np.max(np.abs(x[i:i + size])) > 1e-4)


def limit(x, ceiling):
    """No sample over the ceiling: turned down within 3 ms before it, let go over 80 ms after. Reckoned a millisecond at a time."""
    ms = K.SR // 1000
    top = np.abs(np.r_[x, np.zeros(-len(x) % ms)]).reshape(-1, ms).max(1)
    want = np.minimum(1, K.db(ceiling) / np.maximum(top, 1e-9))
    if want.min() >= 1:
        return x, 0.0
    ahead = np.lib.stride_tricks.sliding_window_view(np.r_[1, 1, 1, want, 1, 1, 1], 7).min(1)
    down, go, cur = np.empty(len(ahead)), 1 - np.exp(-1 / 80), 1.0
    for i, w in enumerate(ahead):
        cur = min(w, cur + (1 - cur) * go)
        down[i] = cur
    g = np.interp(np.arange(len(x)), (np.arange(len(down)) + .5) * ms, down)
    y = x * g
    return y * min(1, K.db(ceiling) / np.max(np.abs(y))), 20 * np.log10(down.min())


def main():
    src, dst = sys.argv[1], sys.argv[2]
    fight = json.load(open(src))
    x, played, stood, left = mix(fight)
    x = x[:np.flatnonzero(np.abs(x) > K.db(-60))[-1] + K.SR // 2]          # the last picture stands there a while after the last sound
    before = loudness(x)
    x = x * K.db(LOUD - before)
    x, down = limit(x, CEILING)
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(K.SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", "-map_metadata", "-1", dst], input=pcm, check=True)
    print("%s: %s" % (dst, fight["fight"]))
    print("%d sounds asked for, %d files of ours laid in; %.1f s; one gain of %+.1f dB on the whole, the tallest tops brought down by %.1f dB at most" % (len(fight["notes"]), played - sum(stood.values()), len(x) / K.SR, LOUD - before, -down))
    print("stand-ins of ours for the game's own files (what was hit):", ", ".join("%s %d" % kv for kv in stood.most_common()) or "none")
    print("left out, the game's own:", ", ".join("%s %d" % kv for kv in left.most_common()) or "none")
    y = read(dst)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", dst, "-af", "ebur128=peak=true,silencedetect=noise=-55dB:d=2", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = err[err.rfind("Summary:"):]
    got = {k: float(v) for k, v in re.findall(r"(I|LRA|Peak):\s+(-?[\d.]+)", s)}
    silent = [float(v) for v in re.findall(r"silence_duration: ([\d.]+)", err)]
    print("read back: %.1f s, integrated %.1f LUFS, range %.1f LU, true peak %.1f dBFS, samples at full scale %d, silences over 2 s: %s, %.0f kB" % (
        len(y) / K.SR, got.get("I", 0), got.get("LRA", 0), got.get("Peak", 0), int(np.sum(np.abs(y) >= .9999)), silent or "none", os.path.getsize(dst) / 1000))


if __name__ == "__main__":
    main()
