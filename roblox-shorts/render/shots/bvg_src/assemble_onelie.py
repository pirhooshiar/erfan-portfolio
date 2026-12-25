#!/usr/bin/env python3
"""Captions + sound for One Lie: assemble_onelie.py --film film.mp4 --voice v.mp3 --words w.json --music numbers.mp3 --out x.mp4 [--part k/n] [--fps 60] [--size 1080x1920]
(parts have no sound; join them, then --mux joined.mp4). Same system as assemble_cutter.py: one or two words at a time, the stressed word in yellow, never over a face."""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as AB
from assemble_bvg import build_audio, cap_img, place
GOLD, WHITE, ICE = (255, 210, 58), (255, 255, 255), (150, 235, 255)
KEY = {"LIE": GOLD, "WHITE": GOLD, "BEST": GOLD, "DAY": GOLD, "MINE": GOLD, "TOO": GOLD, "NOT": GOLD, "TIRED": GOLD, "SHADOW": ICE, "NEVER": GOLD, "365": GOLD, "11": GOLD, "DOGS": GOLD, "60": GOLD, "90": GOLD, "PIZZA": GOLD, "HURT": GOLD,
       "HONEST": GOLD, "HANK": GOLD, "TOASTERS": GOLD, "PRESIDENT": GOLD, "BROKEN": GOLD, "SAVING": GOLD, "FLICKERED": GOLD, "CLOSED": GOLD, "FLASHLIGHT": GOLD, "CHECK": GOLD, "NOTHING": GOLD, "LYING": GOLD, "FREE": GOLD, "TWICE": GOLD, "DRAGON": GOLD, "BOXES": GOLD, "GATE": GOLD, "BECAUSE": GOLD}
PUNCH = {"WHITE": .07, "365": .08, "FLICKERED": .07, "TIRED": .06, "DOGS": .06, "PIZZA": .05, "BECAUSE": .05}
Y = {"a02": .62, "a12": .62, "a50": .40, "a67": .40, "a75": .40, "a81": .40, "a94": .40, "a99": .40, "a22": .40}  # caption height (fraction of H) per shot prefix: lower band over shadow shots, else .70
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "music", "out", "mux", "over")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--end", type=float, default=130.74); a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; END = round(a.end * FPS); AB.W, AB.H = W, H
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; total = END / FPS; caps = []
for k, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c in "'-:").upper().strip("'"); t1 = ws[k + 1]["start"] if k + 1 < len(ws) else total
    caps.append((max(0, w["start"] - .03), min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x))
caps[0] = (0.0,) + caps[0][1:]; hits = lambda x: [c[0] for c in caps if c[2] == x]
if a.mux:
    v = a.out[:-4] + "_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "44100", "-t", f"{total:.3f}", v], check=True)
    sfx = [("click", 0.02, .5)] + [("ting", t + .05, .5) for t in hits("WHITE")] + [("chime", t, .5) for t in hits("FLICKERED")] + [("click", t, .6) for t in hits("HUNG")] + [("click", t, .7) for t in hits("VENDING")]
    build_audio(v, None, total, sfx, a.out[:-4] + "_a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-stream_loop", "-1", "-i", a.music, "-filter_complex", f"[2:a]volume=0.70,atrim=0:{total}[m];[1:a][m]amix=2:duration=first:normalize=0,volume=0.9,alimiter=limit=0.94:level=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed", a.out); sys.exit()
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blender/onelie_shots.py")).read(); T0 = sorted((float(t), n) for n, t in re.findall(r'shot\("(\w+)", ([\d.]+)', src))
k, n = map(int, a.part.split("/")); f0, f1 = k * END // n, (k + 1) * END // n; cache = {}; sz = W / 1080
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, (f0 - a.start) / FPS - .004):.4f}", "-i", a.film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "60", "-pix_fmt", "yuv420p", "-threads", "2", a.out], stdin=subprocess.PIPE); last = None
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3); last = b if len(b) == W * H * 3 else last; t = f / FPS; im = Image.frombytes("RGB", (W, H), last); o = f"{a.over}/f_{f:05d}.jpg"; im = Image.open(o).convert("RGB").resize((W, H)) if a.over and os.path.exists(o) else im; shot = [s for u, s in T0 if u <= t + 1e-6][-1]; z = 1.0
    if len(b) != W * H * 3: print("missing film frame", f)
    for c0, _, x in caps:
        if x in PUNCH and 0 <= t - c0 < .5: z = max(z, 1 + PUNCH[x] * math.exp(-(t - c0) * 8) * min(1, .5 + (t - c0) / .05))
    if z > 1.002: cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    for c0, c1, x in caps:
        if c0 <= t < c1:
            big = x in KEY; size = int((158 if big else 124) * sz); m = cache.setdefault((x, size), cap_img(x, size, KEY.get(x, WHITE))); g = t - c0; fr = im.convert("RGBA")
            place(fr, m, W / 2, Y.get(shot[:3], .70) * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0); im = fr.convert("RGB")
    enc.stdin.write(im.tobytes())
dec.stdout.close(); enc.stdin.close(); enc.wait(); print("part", k, f1 - f0)
