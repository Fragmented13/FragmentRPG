#!/usr/bin/env python3
"""The frames round one moment of a recording, cropped and laid out in a sheet: what a hit looked like, frame by frame.

Made on Dec 5 for P3.3 (docs/tech-notes.md, "A hit's stop, the hero's shove"). Runs where the recording is: the PC's
VM has ffmpeg. The recording is a Game Bar clip (Win+Alt+R in the game's window).

  frame_strip.py <video> <t> <out.jpg> [x0,y0,x1,y1] [ms before] [ms after] [columns] [tile width]

t is the moment in seconds, as still_frames.py prints it; the crop is in shares of the picture (default: its middle).
It seeks to two seconds before the moment and keeps the file's own timestamps (-copyts), so the cut is by the frames'
true times and takes a few seconds wherever in the clip it is. A cut with select='between(n,a,b)' is as true and
decodes the whole clip up to the moment; a cut with -ss and no -copyts is up to a second off.

The sheet shows the game's own art: it goes to Angel in the chat, never into the repository or onto the canvas.
"""
import subprocess
import sys


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    video, t, out = argv[1], float(argv[2]), argv[3]
    crop = [float(v) for v in (argv[4] if len(argv) > 4 else "0.25,0.3,0.75,0.72").split(",")]
    before = float(argv[5]) if len(argv) > 5 else 40
    after = float(argv[6]) if len(argv) > 6 else 440
    cols = int(argv[7]) if len(argv) > 7 else 5
    width = int(argv[8]) if len(argv) > 8 else 496
    a, b = t - before / 1000.0 - 0.004, t + after / 1000.0 + 0.004
    x0, y0, x1, y1 = crop
    n = int(round((b - a) * 30)) + 2
    rows = (n + cols - 1) // cols
    vf = "select='between(t\\,%f\\,%f)',crop=iw*%f:ih*%f:iw*%f:ih*%f,scale=%d:-2,tile=%dx%d" % (
        a, b, x1 - x0, y1 - y0, x0, y0, width, cols, rows)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%f" % max(0, a - 2.0), "-copyts", "-i", video, "-vf", vf,
                    "-vsync", "0", "-frames:v", "1", "-q:v", "3", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv)
