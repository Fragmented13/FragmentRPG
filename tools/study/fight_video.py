#!/usr/bin/env python3
"""Study a recorded fight: when each move ran, what it looked like frame by frame, what it sounded like.

Made on Nov 29 for the P3 plan (docs/design/p3-plan.md). Runs where the recording is: the PC's VM has ffmpeg,
tesseract, numpy and cv2. The recording is a Game Bar clip (Win+Alt+R in the game's window, 1920x1080, about 30
frames a second) in Videos\\Captures, which the VM sees as ~/mnt/Captures once the folder is connected.

  fight_video.py timeline <video> <from s> <length s>      the banner's words and when they showed
  fight_video.py sheet <video> <out.jpg> <from s> <fps> [x y w h] [cols rows]
                                                           a contact sheet, cropped if a box is given
  fight_video.py sound <video> <t0> [<t0> ...]             the level in 0.1 s steps around each time

Sheets are for looking at, never for the repository or the canvas: they show Hytale's own art.
The banner sits at x 460..1460, y 98..174 of a 1920x1080 frame (0.1.2's HUD); change BANNER when the HUD moves.
"""
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

BANNER = (460, 98, 1000, 76)
MOVES = ["Bite", "Shot", "Fireball", "Maul", "Potion", "Frost Bolt", "Roar", "Strike", "Guard", "INFERNO", "Victory",
         "Defeat", "Heavy Swing", "Howl", "Rend", "Hex", "Dark Mend", "Sweep", "Crush", "Explosion", "Lava Wave",
         "Earth Armor", "Black Hole", "Heavy Blow", "Cleave", "Shatter", "Rally", "Sunder", "Execute", "Mend",
         "Smite", "Circle", "Ward", "Sanctuary", "Revival", "Shield Bash", "Taunt", "Bulwark", "Slam",
         "Hold the Line", "Bastion", "Gust", "Soothe", "Chop"]


def timeline(video, start, length, fps=5):
    """White banner text on the sky: threshold, read each frame's line with tesseract, group equal readings."""
    x, y, w, h = BANNER
    with tempfile.TemporaryDirectory() as d:
        vf = (f"fps={fps},crop={w}:{h}:{x}:{y},format=gray,scale=iw*1.5:ih*1.5:flags=bicubic,"
              "lut=y='if(gt(val,222),0,255)'")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(length), "-i", video,
                        "-vf", vf, os.path.join(d, "%05d.png")], check=True)
        names = sorted(n for n in os.listdir(d) if n.endswith(".png"))
        with open(os.path.join(d, "list.txt"), "w") as f:
            f.write("\n".join(os.path.join(d, n) for n in names))
        subprocess.run(["tesseract", os.path.join(d, "list.txt"), os.path.join(d, "out"), "--psm", "7", "-c",
                        "tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "],
                       check=True, stderr=subprocess.DEVNULL)
        pages = open(os.path.join(d, "out.txt"), encoding="utf8", errors="ignore").read().split("\f")
    last, began, t = None, None, start
    for i, page in enumerate(pages):
        t = start + i / fps
        text = "".join(page.split()).lower()
        hit = next((m for m in MOVES if m.lower().replace(" ", "") in text), None)
        if hit != last:
            if last is not None:
                print(f"{began:8.1f} {t:8.1f} {t - began:5.1f}  {last}")
            last, began = hit, t
    if last is not None:
        print(f"{began:8.1f} {t:8.1f} {t - began:5.1f}  {last}")


def sheet(video, out, t0, fps, crop=None, cols=3, rows=3, cell=(640, 360), label0=None):
    """cols x rows frames from t0 at fps, each cropped to (x, y, w, h) and scaled to cell, stamped with its time."""
    import cv2
    cw, ch = cell
    n = cols * rows
    vf = f"fps={fps}"
    if crop:
        x, y, w, h = crop
        vf += f",crop={w}:{h}:{x}:{y}"
    vf += f",scale={cw}:{ch}:flags=area"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(n / fps + 0.05), "-i", video, "-vf", vf,
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8)
    k = len(frames) // (cw * ch * 3)
    frames = frames[:k * cw * ch * 3].reshape(k, ch, cw, 3)
    img = np.zeros((rows * ch, cols * cw, 3), np.uint8)
    for i in range(k):
        f = frames[i].copy()
        t = t0 + i / fps
        text = f"{t:.2f}" if label0 is None else f"{t - label0:+.2f}"
        for colour, thick in (((0, 0, 0), 3), ((255, 255, 255), 1)):
            cv2.putText(f, text, (4, ch - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, colour, thick, cv2.LINE_AA)
        r, c = divmod(i, cols)
        img[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = f
    cv2.imwrite(out, img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(out, k, "frames")


def sound(video, times, before=0.5, after=2.6, step=0.1):
    """The level (dB, full scale) in steps around each time: where a move is loud, and whether a hit has an accent."""
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000",
                        "-c:a", "pcm_s16le", wav], check=True)
        w = wave.open(wav)
        rate = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    steps = np.arange(-before, after, step)
    print(" " * 9 + "".join(f"{k:5.1f}" for k in steps))
    for t0 in times:
        row = []
        for k in steps:
            part = x[int((t0 + k) * rate):int((t0 + k + step) * rate)]
            row.append(20 * np.log10(np.sqrt((part ** 2).mean() + 1e-12)))
        print(f"{t0:8.1f} " + "".join(f"{v:5.0f}" for v in row))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 4 and a[0] == "timeline":
        timeline(a[1], float(a[2]), float(a[3]))
    elif len(a) >= 5 and a[0] == "sheet":
        box = tuple(int(v) for v in a[5:9]) if len(a) >= 9 else None
        grid = (int(a[9]), int(a[10])) if len(a) >= 11 else (3, 3)
        sheet(a[1], a[2], float(a[3]), float(a[4]), crop=box, cols=grid[0], rows=grid[1])
    elif len(a) >= 3 and a[0] == "sound":
        sound(a[1], [float(v) for v in a[2:]])
    else:
        print(__doc__)
