#!/usr/bin/env python3
"""Which frames of a recording stand still: how a hit's stop is measured, frame by frame.

Made on Dec 5 for P3.3 (docs/tech-notes.md, "A hit's stop, the hero's shove"). Runs where the recording is: the PC's
VM has ffmpeg and numpy. The recording is a Game Bar clip (Win+Alt+R in the game's window), about 30 frames a second.

  still_frames.py <video> <t0> <t1> [name=x0,y0,x1,y1 ...]   check 18 stop: the frames round every hit
  still_frames.py <video> <t0> <t1> series                    a fight: how much the whole picture changes, frame by frame

The first form is for a camera that holds still (/rpg check 18 stop still). It reads three regions, as shares of the
picture: L, the creature that strikes; R, the one that is struck; far, the trees at the left. A hit is the frame in
which R turns white (its mean brightness jumps by 35 or more). Round each hit it prints, for 20 frames, the time from
the hit in ms and how much L and R changed from the frame before (the mean difference of their pixels, 0 to 255). A
creature in its clip changes by 3 to 12 a frame; in a stop it changes by under 1; the flash going on or off is 80.

The second form is for a fight, whose camera moves: it prints the change of the picture's middle (no interface) for
every frame, 15 to a line. A glide is 5 to 25 a frame and dies away; a stop is two to four frames under 1.5 right
after a hit's frame; an idle picture is 0.1 to 0.3.

Frame times are ffprobe's best_effort_timestamp_time: with these clips, asking it for pts_time alone printed nothing.
"""
import subprocess
import sys

import numpy as np

W, H = 1240, 720
REGIONS = {"L": (0.27, 0.40, 0.50, 0.63), "R": (0.51, 0.40, 0.70, 0.63), "far": (0.0, 0.20, 0.25, 0.36)}
MIDDLE = (0.02, 0.12, 0.98, 0.72)


def frames(video, t0, t1):
    """The frames between two times as arrays, with their times."""
    ts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "frame=best_effort_timestamp_time", "-of", "csv=p=0", "-read_intervals",
                         "%f%%%f" % (max(0, t0 - 2), t1 + 0.5), video], capture_output=True, text=True).stdout.split()
    ts = [float(t.strip(",")) for t in ts if t.strip(",")]
    ts = [t for t in ts if t0 <= t <= t1]
    p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", "%f" % max(0, t0 - 2), "-copyts", "-i", video, "-vf",
                          "select='between(t\\,%f\\,%f)',scale=%d:%d,format=gray" % (t0, t1, W, H), "-vsync", "0",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    i = 0
    while True:
        raw = p.stdout.read(W * H)
        if len(raw) < W * H:
            break
        yield (ts[i] if i < len(ts) else t0 + i / 30.0), np.frombuffer(raw, dtype=np.uint8).reshape(H, W).astype(np.float32)
        i += 1


def cut(f, box):
    x0, y0, x1, y1 = box
    return f[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    video, t0, t1 = argv[1], float(argv[2]), float(argv[3])
    if len(argv) > 4 and argv[4] == "series":
        prev, line = None, []
        for t, f in frames(video, t0, t1):
            c = cut(f, MIDDLE)
            if not line:
                start = t
            line.append(float(np.abs(c - prev).mean()) if prev is not None else 0.0)
            prev = c
            if len(line) == 15:
                print("%.2f: " % start + " ".join("%5.2f" % v for v in line))
                line = []
        if line:
            print("%.2f: " % start + " ".join("%5.2f" % v for v in line))
        return
    regions = dict(REGIONS)
    for spec in argv[4:]:
        k, v = spec.split("=")
        regions[k] = tuple(float(x) for x in v.split(","))
    rows, prev = [], None
    for t, f in frames(video, t0, t1):
        row = {"t": t}
        for k, box in regions.items():
            c = cut(f, box)
            row[k] = float(np.abs(c - cut(prev, box)).mean()) if prev is not None else 0.0
            row[k + "_bright"] = float(c.mean())
        rows.append(row)
        prev = f
    hits = [i for i in range(2, len(rows)) if rows[i]["R_bright"] - rows[i - 1]["R_bright"] > 35
            and not rows[i - 1]["R_bright"] - rows[i - 2]["R_bright"] > 35]
    print(len(hits), "hits at", " ".join("%.2f" % rows[i]["t"] for i in hits))
    for i in hits:
        print("hit at %.3f | ms:L/R  " % rows[i]["t"] + " ".join(
            "%d:%.1f/%.1f" % (round((r["t"] - rows[i]["t"]) * 1000), r["L"], r["R"]) for r in rows[i:i + 20]))


if __name__ == "__main__":
    main(sys.argv)
