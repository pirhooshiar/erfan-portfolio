#!/usr/bin/env python3
"""Fast finish for the sandwich story: the same picture work as assemble_sold2.py (real grade as a colour table, captions, black and blue ending) from one film file.
finish_sold2.py film.mp4 caps.json out.mp4 k/n  (parts run side by side; join them with concat, then add the sound)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
film, cj, out, part = sys.argv[1:5]; H_ = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", "--frames", "", "--caps", cj, "--out", out, "--part", "0/1"]
S = open(os.path.join(H_, "assemble_sold2.py")).read().split("p, n = map(int")[0]; exec(S)
PLACE = [(0, 2.02, 1660), (3.2, 4.717, 1600), (54.417, 55.233, 1600), (59.683, 60.833, 1620), (74.067, 74.8, 1620), (109.017, 110.017, 1720), (127.017, 128.067, 1700), (128.067, 129.317, 1640), (130.683, 131.667, 1690), (132.733, 134.017, 1700), (134.85, 135.433, 140), (138.567, 139.7, 1740), (139.7, 140.683, 1620), (140.683, 141.617, 1720), (153.88, 155.42, 1730)]  # shots where the usual place would cover a face or a sign
cube = out + ".cube"; n_ = 33; g = np.linspace(0, 255, n_).round().astype(np.uint8); b, gg, r = np.meshgrid(g, g, g, indexing="ij"); t = np.stack([r, gg, b], -1).reshape(1, -1, 3)
t = np.asarray(toon_look.real_grade(Image.fromarray(t)), np.float32).reshape(-1, 3) / 255; open(cube, "w").write(f"LUT_3D_SIZE {n_}\n" + "\n".join("%.5f %.5f %.5f" % tuple(v) for v in t))
def dec(t0, k): return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, t0 / FPS - .004):.4f}", "-i", film, "-frames:v", str(k), "-vf", f"scale=in_color_matrix=bt709,format=rgb24,lut3d={cube}:interp=tetrahedral", "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-"], stdout=subprocess.PIPE)
p, n = map(int, part.split("/")); T_ = round(TALK * FPS); f0, f1 = (p * T_ // (n - 1), (p + 1) * T_ // (n - 1)) if p < n - 1 else (T_, N)  # the last part is the ending
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "1", out], stdin=subprocess.PIPE)
def rd(d): b = d.stdout.read(W * H * 3); assert len(b) == W * H * 3, "film ended early"; return np.frombuffer(b, np.uint8).reshape(H, W, 3)
if p < n - 1:
    d = dec(f0, f1 - f0); j = 0
    for fr in range(f0, f1):
        a_ = rd(d); t = fr / FPS
        while j < len(caps) and t >= caps[j][1] - .03: j += 1
        if j < len(caps) and caps[j][0] - .03 <= t:
            q = cap(j); s = .82 + .18 * min(1, (t - caps[j][0] + .03) / .09); q = q.resize((round(1080 * s), round(200 * s)), Image.LANCZOS) if s < 1 else q; y0 = next((y for u, v, y in PLACE if u <= t < v), 1400) - q.height // 2; a_ = a_.copy(); im = Image.fromarray(a_[y0:y0 + q.height]); im.paste(q, ((W - q.width) // 2, 0), q); a_[y0:y0 + q.height] = np.asarray(im)
        enc.stdin.write(a_.tobytes())
else:
    last = None; d = None
    for fr in range(f0, f1):
        i, k = src(fr)
        if k != last: d = dec(i, 30); last = k; u0 = fr
        enc.stdin.write(duo(Image.fromarray(rd(d)), k, (fr - u0) / FPS).tobytes())
enc.stdin.close(); assert enc.wait() == 0; os.remove(cube); print("part", part, "done")
