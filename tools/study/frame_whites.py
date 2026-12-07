#!/usr/bin/env python3
"""frame_whites.py <video> <from s> <to s> [crop x0,y0,x1,y1 as shares of the picture]

Every frame between two times of a recording: its own timestamp, and how much of the crop is near white and how
much is bright. For finding the first frame of a hit's flash round a time tools/study/fight_flashes.py gave (the
creature turns white: the share jumps by several points, and stays for three frames on a light hit, for four or
five on one with a stop), and the frame at which the tint takes over.

It seeks near the time and keeps the file's own timestamps (-copyts), so a time printed here can be given to
tools/study/frame_strip.py or to a single-frame grab as it is (`-ss time - 0.012`).

Run it where the clip is (the PC's VM)."""
import subprocess, sys
import numpy as np

video, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
x0, y0, x1, y1 = [float(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "0,0,1,1").split(',')]
W, H = 160, 90
vf = "select='between(t\\,%f\\,%f)',crop=iw*%f:ih*%f:iw*%f:ih*%f,scale=%d:%d,format=gray,showinfo" % (a, b, x1 - x0, y1 - y0, x0, y0, W, H)
p = subprocess.run(["ffmpeg", "-v", "info", "-ss", "%f" % max(0, a - 2.0), "-copyts", "-i", video, "-vf", vf, "-vsync", "0",
                    "-f", "rawvideo", "-"], capture_output=True)
n = len(p.stdout) // (W * H)
f = np.frombuffer(p.stdout[:n * W * H], dtype=np.uint8).reshape(n, H, W)
ts = [float(line.split("pts_time:")[1].split()[0]) for line in p.stderr.decode(errors="ignore").splitlines() if "pts_time:" in line][:n]
for i in range(min(n, len(ts))):
    print("%2d  %.3f  white %5.1f%%  bright %5.1f%%" % (i, ts[i], 100.0 * (f[i] > 235).mean(), 100.0 * (f[i] > 200).mean()))
