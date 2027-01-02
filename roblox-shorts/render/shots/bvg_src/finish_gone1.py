#!/usr/bin/env python3
"""Fast finish for the disappearing story: the same picture work as assemble_gone1.py (real grade as a colour table, captions) from one film file.
finish_gone1.py film.mp4 caps.json out.mp4 k/n  (parts run side by side; join them with concat, then add the sound)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
film, cj, out, part = sys.argv[1:5]; H_ = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", "--frames", "", "--caps", cj, "--out", out, "--part", "0/1"]
S = open(os.path.join(H_, "assemble_gone1.py")).read().split("p, n = map(int")[0]; exec(S)
PLACE = json.loads(os.environ["PLACE"]) if "PLACE" in os.environ else [(26.34, 27.36, 1660), (29.16, 33.70, 1660), (47.96, 48.90, 1660), (51.34, 51.96, 1660), (53.68, 54.50, 1660), (78.42, 81.70, 1660), (91.50, 93.68, 1700)]  # shots where the usual place would cover a face or a sign
cube = out + ".cube"; n_ = 33; g = np.linspace(0, 255, n_).round().astype(np.uint8); b, gg, r = np.meshgrid(g, g, g, indexing="ij"); t = np.stack([r, gg, b], -1).reshape(1, -1, 3)
t = np.asarray(toon_look.real_grade(Image.fromarray(t)), np.float32).reshape(-1, 3) / 255; open(cube, "w").write(f"LUT_3D_SIZE {n_}\n" + "\n".join("%.5f %.5f %.5f" % tuple(v) for v in t))
def lift(f):  # LIFT="seconds|filter": a picture filter from that second on (the dark half)
    if "LIFT" not in os.environ: return ""
    s, q = os.environ["LIFT"].split("|"); return q + f":enable='gte(t,{float(s) - f / FPS:.4f})',"
def dec(t0, k): return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, t0 / FPS - .004):.4f}", "-i", film, "-frames:v", str(k), "-vf", lift(t0) + f"scale=in_color_matrix=bt709,format=rgb24,lut3d={cube}:interp=tetrahedral", "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-"], stdout=subprocess.PIPE)
p, n = map(int, part.split("/")); f0, f1 = p * N // n, (p + 1) * N // n
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "1", out], stdin=subprocess.PIPE)
def rd(d): b = d.stdout.read(W * H * 3); assert len(b) == W * H * 3, "film ended early"; return np.frombuffer(b, np.uint8).reshape(H, W, 3)
d = dec(f0, f1 - f0); j = 0
for fr in range(f0, f1):
    a_ = rd(d); t = fr / FPS
    while j < len(caps) and t >= caps[j][1] - .03: j += 1
    if j < len(caps) and caps[j][0] - .03 <= t:
        q = cap(j); s = .82 + .18 * min(1, (t - caps[j][0] + .03) / .09); q = q.resize((round(1080 * s), round(200 * s)), Image.LANCZOS) if s < 1 else q; y0 = next((y for u, v, y in PLACE if u <= t < v), 1400) - q.height // 2; a_ = a_.copy(); im = Image.fromarray(a_[y0:y0 + q.height]); im.paste(q, ((W - q.width) // 2, 0), q); a_[y0:y0 + q.height] = np.asarray(im)
    enc.stdin.write(a_.tobytes())
enc.stdin.close(); assert enc.wait() == 0; os.remove(cube); print("part", part, "done")
