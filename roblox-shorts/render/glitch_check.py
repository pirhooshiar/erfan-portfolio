#!/usr/bin/env python3
"""Frame-by-frame glitch check on a finished video (or a single rendered shot).
  python3 glitch_check.py video.mp4 [--sheet out.jpg]
Flags: FLASH  one or two frames unlike both sides (bad render, flicker)
       BLACK  near-black / near-flat frame
       FREEZE identical frames for 8+ frames
       JUMP   big change inside a shot is listed as a cut; compare the list with the edit's cut times.
The sheet shows before / glitch / after for every FLASH, so a person can judge it."""
import argparse, subprocess, sys
import numpy as np
from PIL import Image
W, H = 108, 192
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--sheet'); a = ap.parse_args()
FPS = eval((subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', a.video], capture_output=True, text=True).stdout.strip() or '30').split(',')[0])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'scale={W}:{H}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.int16); n = len(F)
d = lambda i, j: float(np.abs(F[i] - F[j]).mean())
d1 = np.array([d(i, i + 1) for i in range(n - 1)])
bad = []
for i in range(1, n - 1):
    for k in (1, 2):
        if i + k < n and d1[i - 1] > 6 and d1[i + k - 1] > 6 and d(i - 1, i + k) < 0.45 * min(d1[i - 1], d1[i + k - 1]):
            bad.append((i, 'FLASH')); break
for i in range(n):
    if F[i].mean() < 6 or F[i].std() < 5: bad.append((i, 'BLACK'))
run = 0
for i in range(n - 1):
    run = run + 1 if d1[i] < 0.02 else 0
    if run == 8: bad.append((i - 7, 'FREEZE'))
cuts = [i + 1 for i in range(n - 1) if d1[i] > 25]
print(f'{a.video}: {n} frames, {len(cuts)} hard cuts, {len(bad)} suspects')
for i, k in bad: print(f'  {k} frame {i} t={i / FPS:.2f}s')
if a.sheet and bad:
    rows = bad[:14]; o = Image.new('RGB', (5 * W * 2, len(rows) * H * 2))
    for r, (i, k) in enumerate(rows):
        for c, j in enumerate(range(i - 2, i + 3)):
            if 0 <= j < n: o.paste(Image.fromarray(F[j].astype(np.uint8)).resize((W * 2, H * 2)), (c * W * 2, r * H * 2))
    o.save(a.sheet)
