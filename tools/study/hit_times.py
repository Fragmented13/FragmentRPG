#!/usr/bin/env python3
"""hit_times.py <video> [crop x0,y0,x1,y1 as shares of the picture] [threshold] [gap s]

The times at which the picture inside the crop changes suddenly: the first frame of each hit's picture in a
recording of /rpg check 17 or 18 (a prop is stood every three seconds; a creature's idle clip changes the crop by
less than 1, a hit's first frame by 1 to 15, the camera's cut at a check's start and end by 40 and more).

Prints the frame count and length, then a JSON list of [time, change]. A time is the file's own timestamp of the
first frame that differs, so tools/study/frame_strip.py and a single-frame grab can be given it as it is. To grab
the frame n hundredths later, ask ffmpeg for `-ss time + n/100 - 0.012`: it gives the first frame at or after the
time asked, and a Game Bar clip's frames lie on a 60-a-second grid with gaps.

By night a dark hit on a dark creature can stay under the threshold (the arcane hit on a black wolf: 0.2): lower
it, and read the list by its three-second rhythm.

Needs ffmpeg, ffprobe and numpy; run it where the clip is (the PC's VM: ~/mnt/Captures).
"""
import json
import subprocess
import sys

import numpy as np

video = sys.argv[1]
crop = [float(v) for v in (sys.argv[2] if len(sys.argv) > 2 else "0.05,0.25,0.5,0.75").split(",")]
threshold = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
gap = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
x0, y0, x1, y1 = crop
W, H = 96, 54
vf = "crop=iw*%f:ih*%f:iw*%f:ih*%f,scale=%d:%d,format=gray" % (x1 - x0, y1 - y0, x0, y0, W, H)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", vf, "-vsync", "0", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
n = len(raw) // (W * H)
frames = np.frombuffer(raw[:n * W * H], dtype=np.uint8).reshape(n, H, W).astype(np.float32)
stamps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=best_effort_timestamp_time",
                         "-of", "csv=p=0", video], capture_output=True, text=True, check=True).stdout.split()
stamps = np.array([float(t.strip(",")) for t in stamps if t.strip(",")][:n])
change = np.abs(frames[1:] - frames[:-1]).mean(axis=(1, 2))
found, last = [], -9.0
for i in range(min(len(change), len(stamps) - 1)):
    t = float(stamps[i + 1])
    if change[i] > threshold and t - last > gap:
        found.append([round(t, 3), round(float(change[i]), 2)])
        last = t
print(n, "frames,", round(float(stamps[-1]), 2), "s")
print(json.dumps(found))
