#!/usr/bin/env python3
"""Sounds as pictures, side by side, for one who cannot hear them: the wave with its strength, and what is in it over time.

    python3 tools/study/sound_sheet.py out.png file.ogg [file.ogg ...]      any files ffmpeg reads
    python3 tools/study/sound_sheet.py out.png --ours Cut_Light_1 ...       files of ours by name (assets/Common/Sounds/FragmentRPG)

Each cell: the name, then what sfx_kit.measure() reads (loudness in LUFS as it is on the disk, when it starts and tops, when it
is 20 dB down, how long it is, the middle of its weight), the wave (0.7 s wide unless it is longer) and the picture of its
heights from 60 Hz to 16 kHz, 70 dB from white to black. A mono mix is taken of a stereo file.
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import sfx_kit as K          # noqa: E402

OURS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "Common", "Sounds", "FragmentRPG")


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(K.SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").astype(float)


def spectrum(x, lo=60, hi=16000, rows=110):
    win, hop = 1024, 128
    y = np.r_[np.zeros(win // 2), x, np.zeros(win)]
    m = (len(y) - win) // hop
    fr = np.lib.stride_tricks.sliding_window_view(y, win)[::hop][:m] * np.hanning(win)
    s = np.abs(np.fft.rfft(fr, 4096, axis=1)) ** 2
    f = np.fft.rfftfreq(4096, 1 / K.SR)
    edge = np.geomspace(lo, hi, rows + 1)
    out = np.empty((rows, m))
    for i in range(rows):
        a, b = np.searchsorted(f, edge[i]), np.searchsorted(f, edge[i + 1])
        out[i] = s[:, a:max(b, a + 1)].mean(1) * np.sqrt(edge[i])
    return 10 * np.log10(out + 1e-12)


def sheet(out, items, wide=5, least=0.7):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = -(-len(items) // wide)
    fig, ax = plt.subplots(rows * 2, wide, figsize=(wide * 3.1, rows * 3.0), squeeze=False,
                           gridspec_kw={"height_ratios": [1, 2.1] * rows, "hspace": 0.12, "wspace": 0.08})
    for a in ax.flat:
        a.set_xticks([]), a.set_yticks([])
        for s in a.spines.values():
            s.set_linewidth(0.4)
    for i, (name, x) in enumerate(items):
        r, c = divmod(i, wide)
        m = K.measure(x)
        long = max(least, len(x) / K.SR * 1.02)
        w, p = ax[r * 2, c], ax[r * 2 + 1, c]
        t = np.arange(len(x)) / K.SR
        w.plot(t[::4], x[::4], lw=0.35, color="#1f3b57")
        w.set_xlim(0, long), w.set_ylim(-1.05, 1.05)
        w.set_title("%s\n%.0f LUFS, top %d ms, -20 dB +%d, %d ms, %d Hz" % (name, m["lufs"], m["at"], m["gone"], m["ms"], m["middle"]), fontsize=6.2, pad=2)
        s = spectrum(x)
        p.imshow(s, origin="lower", aspect="auto", cmap="magma", vmin=s.max() - 70, vmax=s.max(), extent=(0, len(x) / K.SR, 0, s.shape[0]))
        p.set_xlim(0, long), p.set_facecolor("black")
        for hz in (120, 500, 2000, 6000):
            y = np.log(hz / 60) / np.log(16000 / 60) * s.shape[0]
            p.axhline(y, color="white", lw=0.25, alpha=0.5)
            if c == 0:
                p.text(-0.01, y, str(hz), fontsize=5, ha="right", va="center", transform=p.get_yaxis_transform())
    fig.savefig(out, dpi=105, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    out, rest = sys.argv[1], sys.argv[2:]
    if rest and rest[0] == "--ours":
        rest = [os.path.join(OURS, n + ".ogg") for n in rest[1:]]
    sheet(out, [(os.path.splitext(os.path.basename(p))[0][-38:], read(p)) for p in rest])
