#!/usr/bin/env python3
"""How a recording's picture moves, frame by frame: a camera's glides, and the throw and swing of a hit's shake.

Made on Dec 5 for P3.3 (docs/tech-notes.md, "How a hit feels"). Runs where the recording is: the PC's VM has
ffmpeg and numpy. The recording is a Game Bar clip (Win+Alt+R in the game's window), about 30 frames a second.

  camera_motion.py <video> [band]            every stretch in which the picture moves, with its steps in px
  camera_motion.py <video> [band] at <t> ... the steps round each time, in px

It reads the picture's shift from one frame to the next off a band of it, by phase correlation, and prints the
shift in px of the full picture: dx to the right, dy down (a dip of the camera moves the picture up: dy below 0).

The band decides what is read. It must hold far, still things with no pattern that repeats, and nothing of the
interface: the fight's turn rail and the ribbon with the move's name do not move with the camera, and they appear
and go; a lawn of tiles repeats, so the peak jumps by a tile. The default is the far trees at the left of a fight's
picture (as shares of the picture: x 0 to 0.34, y 0.07 to 0.31), which also suits check 18's. Give another as
x0,y0,x1,y1 in shares of the picture. Far things show a camera's turning and almost nothing of its travel.

Times are the frames' own (ffprobe's best_effort_timestamp_time: with the clips of Dec 5 late, asking for pts_time
alone printed nothing), and so are ffmpeg's when a cut is made by frame number
(select='between(n,a,b)'); a cut with -ss before -i is up to a second off, so the frame numbers are printed too.
"""
import subprocess
import sys

import numpy as np

W, H = 992, 576
BAND = (0.0, 0.07, 0.34, 0.31)


def shifts(video, band):
    x0, y0, x1, y1 = band
    rows, cols = slice(int(y0 * H), int(y1 * H)), slice(int(x0 * W), int(x1 * W))
    ts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=best_effort_timestamp_time", "-of",
                         "csv=p=0", video], capture_output=True, text=True).stdout.split()
    ts = [float(t) for t in ts if t.strip()]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", "scale=%d:%d,format=gray" % (W, H), "-f",
                          "rawvideo", "-"], stdout=subprocess.PIPE)
    window = None
    prev = None
    out = []
    i = 0
    while True:
        raw = p.stdout.read(W * H)
        if len(raw) < W * H:
            break
        f = np.frombuffer(raw, dtype=np.uint8).reshape(H, W).astype(np.float64)[rows, cols]
        if window is None:
            window = np.hanning(f.shape[0])[:, None] * np.hanning(f.shape[1])[None, :]
        if prev is not None:
            fa = np.fft.fft2((f - f.mean()) * window)
            fb = np.fft.fft2((prev - prev.mean()) * window)
            r = fa * np.conj(fb)
            r /= np.abs(r) + 1e-9
            c = np.fft.ifft2(r).real
            py, px = np.unravel_index(np.argmax(c), c.shape)

            def sub(v, q, n):
                lo, mid, hi = v[(q - 1) % n], v[q], v[(q + 1) % n]
                d = lo - 2 * mid + hi
                return 0.0 if abs(d) < 1e-12 else 0.5 * (lo - hi) / d

            dy = py + sub(c[:, px], py, c.shape[0])
            dx = px + sub(c[py, :], px, c.shape[1])
            if dy > c.shape[0] / 2:
                dy -= c.shape[0]
            if dx > c.shape[1] / 2:
                dx -= c.shape[1]
            out.append((i, ts[i] if i < len(ts) else i / 30.0, dx, dy))
        prev = f
        i += 1
    return out, i


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    video = argv[1]
    rest = argv[2:]
    band = BAND
    if rest and "," in rest[0]:
        band = tuple(float(v) for v in rest[0].split(","))
        rest = rest[1:]
    out, frames = shifts(video, band)
    # the picture's own width and height, to print px of the recording
    size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                           "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
    kx, ky = int(size[0]) / W, int(size[1]) / H
    n = np.array([o[0] for o in out])
    t = np.array([o[1] for o in out])
    dx = np.array([o[2] for o in out]) * kx
    dy = np.array([o[3] for o in out]) * ky
    print("%d frames, %s by %s px; the band is x %.2f to %.2f, y %.2f to %.2f of the picture" % (
        frames, size[0], size[1], band[0], band[2], band[1], band[3]))

    def show(a, b):
        m = (t >= a) & (t <= b)
        if not m.any():
            return
        print("%.2f to %.2f s, frames %d to %d" % (t[m][0], t[m][-1], n[m][0], n[m][-1]))
        print("   dx:", " ".join("%+.0f" % v for v in dx[m]))
        print("   dy:", " ".join("%+.0f" % v for v in dy[m]))

    if rest and rest[0] == "at":
        for v in rest[1:]:
            show(float(v) - 0.3, float(v) + 0.9)
        return
    big = [k for k in range(len(t)) if abs(dy[k]) > 6 or abs(dx[k]) > 25]
    spans = []
    for k in big:
        if spans and t[k] - spans[-1][1] < 0.5:
            spans[-1][1] = t[k]
        else:
            spans.append([t[k], t[k]])
    for a, b in spans:
        show(a - 0.1, b + 0.25)


if __name__ == "__main__":
    main(sys.argv)
