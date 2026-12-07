#!/usr/bin/env python3
"""sound_event.py <event> ...

A sound event of the game as it is written (its volume, its parent, each layer's files, volume and delay), and its
first two files measured: length, the length of the body (above a tenth of the peak), peak, loudness, and where
its weight lies (under 200 Hz, 200 Hz to 2 kHz, 2 to 8 kHz). Claude cannot hear: this is how a sound for a hit is
chosen by name and by its numbers (a blade wants weight low and high and a short body; an arrow a sharp peak and a
body of a tenth of a second), and Angel's ears decide.

It reads the game's Assets.zip in place (the PC's VM: ~/game/Assets.zip) and copies nothing out of it; a sound's
name that goes into look.json goes onto LookTest.HIT_SOUNDS with the version it was read in."""
import json, os, subprocess, sys, tempfile, zipfile
import numpy as np

z = zipfile.ZipFile(os.path.expanduser("~/game/Assets.zip"))
names = z.namelist()


def event(name):
    for n in names:
        if n.endswith("/" + name + ".json") and "/SoundEvents/" in n:
            return json.loads(z.read(n).decode("utf-8", "replace"))


def band(x, sr, lo, hi):
    s = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / sr)
    return 10 * np.log10(max(1e-12, s[(f >= lo) & (f < hi)].sum() / len(x)))


for name in sys.argv[1:]:
    o = event(name)
    if o is None:
        print(name, "NOT in Assets.zip")
        continue
    print("%s: volume %s, parent %s, %d layer(s)" % (name, o.get("Volume"), o.get("Parent"), len(o.get("Layers", []))))
    for k, layer in enumerate(o.get("Layers", [])):
        files = layer.get("Files", [])
        print("  layer %d: %d files, volume %s, delay %s" % (k, len(files), layer.get("Volume"), layer.get("StartDelay")))
        for f in files[:2]:
            found = [m for m in names if m.endswith("/" + f) or m.endswith(f)]
            if not found:
                print("    ", f, "no file")
                continue
            with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tf:
                tf.write(z.read(found[0]))
                path = tf.name
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "44100", "-f", "f32le", "-"], capture_output=True).stdout
            os.unlink(path)
            x, sr = np.frombuffer(raw, dtype=np.float32), 44100
            if len(x) < 100:
                print("    ", f, "unreadable")
                continue
            env = np.abs(x)
            peak = env.max()
            loud = np.where(env > peak * 0.1)[0]
            body = (loud[-1] - loud[0]) / sr if len(loud) else 0
            print("     %-34s %.2f s (body %.2f s)  peak %5.1f dB  rms %5.1f dB  low %5.1f  mid %5.1f  high %5.1f" % (
                f.split("/")[-1], len(x) / sr, body, 20 * np.log10(peak + 1e-9), 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9),
                band(x, sr, 20, 200), band(x, sr, 200, 2000), band(x, sr, 2000, 8000)))
