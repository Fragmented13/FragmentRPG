#!/usr/bin/env python3
"""fight_flashes.py <video> [threshold] [gap s]

The times of the hits in a recording of a real fight. A fight's camera moves (a cast's shot, a melee's, the glide
back), so a fixed crop will not do, as it does for a check (tools/study/hit_times.py). What every hit has since
0.1.21 is its flash: the whole creature white for a tenth of a second. So this looks at the middle band of the
picture, 192 by 60, and prints each time at which near-white appears suddenly:

    [time, rise in white pixels, where across the picture (0 left to 1 right)]

The third number tells the sides apart: the party stands at the left of the overview, the enemies at the right. A
time is the file's own timestamp of the first frame with the rise; the flash may have begun a frame earlier, and
a bolt's own light can be first (tools/study/frame_whites.py gives every frame round a time). A miss has no flash
and is not found. Threshold: a rise of 25 pixels finds every hit by day; by night 14 (a dark creature's flash is
greyer in the recording).

Run it where the clip is (the PC's VM: ffmpeg, ffprobe and numpy are there)."""
import json, subprocess, sys
import numpy as np

video = sys.argv[1]
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 25
gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
W, H = 192, 60
vf = "crop=iw:ih*0.55:0:ih*0.22,scale=%d:%d,format=gray" % (W, H)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", vf, "-vsync", "0", "-f", "rawvideo", "-"],
                     capture_output=True, check=True).stdout
n = len(raw) // (W * H)
f = np.frombuffer(raw[:n * W * H], dtype=np.uint8).reshape(n, H, W)
ts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=best_effort_timestamp_time",
                     "-of", "csv=p=0", video], capture_output=True, text=True, check=True).stdout.split()
ts = np.array([float(t.strip(',')) for t in ts if t.strip(',')][:n])
white = (f > 235)
count = white.reshape(n, -1).sum(axis=1).astype(np.int32)
out, last = [], -9.0
for i in range(2, n):
    rise = int(count[i] - min(count[i - 1], count[i - 2]))
    if rise > thr and ts[i] - last > gap:
        new = white[i] & ~white[i - 1]
        xs = np.where(new.any(axis=0))[0]
        out.append([round(float(ts[i]), 3), rise, round(float(xs.mean() / W), 2) if len(xs) else None])
        last = float(ts[i])
print(n, "frames,", round(float(ts[-1]), 2), "s")
print(json.dumps(out))
