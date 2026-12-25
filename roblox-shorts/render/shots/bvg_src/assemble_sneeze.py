#!/usr/bin/env python3
"""Captions + sound for Sneeze: assemble_sneeze.py --film film.mp4 --voice v.mp3 --words w.json --music numbers.mp3 --out x.mp4 [--part k/n] [--fps 60] [--size 1080x1920]
(parts have no sound; join them, then --mux joined.mp4). Same system as assemble_onelie.py: one word at a time, the stressed word in gold, never over a face.
Check mode: --stills DIR --out DIR2 [--size 270x480] draws the caption of its moment on every test frame f_NNNNN.jpg in DIR (frame numbers on the --fps clock)."""
import argparse, glob, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as AB
from assemble_bvg import build_audio, cap_img, place
GOLD, WHITE, ICE = (255, 210, 58), (255, 255, 255), (150, 235, 255)
KEY = {"TELEPORT": GOLD, "40": GOLD, "MAX": GOLD, "SANDWICH": GOLD, "FREEZER": ICE, "ROOF": GOLD, "HAIRCUT": GOLD, "SEA": ICE, "SPOT": GOLD, "LLAMA": GOLD, "GARY": GOLD, "SPITS": GOLD, "SPAT": GOLD, "SPIT": GOLD, "EVERYTHING": GOLD, "PIP": GOLD, "CHAIR": GOLD, "MAGIC": GOLD,
       "PROMISE": GOLD, "PROMISED": GOLD, "ONCE": GOLD, "TRICK": GOLD, "OPEN": GOLD, "LOOKING": GOLD, "CAN'T": GOLD, "TEACHER": GOLD, "EYEBROWS": GOLD, "200": GOLD, "ZERO": GOLD, "MINUTE": GOLD, "PROUD": GOLD, "PACKED": GOLD, "WAND": GOLD, "NOTHING": GOLD, "QUIET": ICE, "TICKLE": GOLD,
       "GONE": GOLD, "BOX": GOLD, "BURNING": GOLD, "ACHOO": GOLD, "DARK": ICE, "RABBIT": GOLD, "CRAZY": GOLD, "BEST": GOLD, "BLESS": GOLD, "HERE": GOLD, "DISAPPEARS": GOLD, "SHOW": GOLD, "BECAUSE": GOLD}
PUNCH = {"TELEPORT": .07, "ACHOO": .08, "SPITS": .06, "200": .06, "EYEBROWS": .05, "CRAZY": .06, "BECAUSE": .05}
Y = {}  # caption height (fraction of H) per shot prefix, where the default band (.70) would cover a face
Y.update({"a04": .86, "a09": .86, "a16": .86, "a57": .86, "a12": .88, "a20": .14, "a51": .88, "a52": .86, "a60": .90, "a69": .11, "a82": .88, "a83": .88, "a84": .88, "a86": .88, "b00": .86, "b04": .84, "b05": .12, "b09": .82, "a41": .12, "a81": .24, "a96": .80, "b01": .13})
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "music", "out", "mux", "sfx", "over", "stills")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--end", type=float, default=111.25); a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; END = round(a.end * FPS); AB.W, AB.H = W, H
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; total = END / FPS; caps = []
for k, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c in "'-:").upper().strip("'"); t1 = ws[k + 1]["start"] if k + 1 < len(ws) else total
    caps.append((max(0, w["start"] - .03), min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x))
caps[0] = (0.0,) + caps[0][1:]; hits = lambda x: [c[0] for c in caps if c[2] == x]
if a.mux:
    v = a.out[:-4] + "_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "44100", "-t", f"{total:.3f}", v], check=True)
    sfx = [("click", 0.02, .5)] + [("ting", t + .05, .5) for t in hits("TELEPORT")] + [("chime", t + .2, .5) for t in hits("ACHOO")] + [("click", t, .6) for t in hits("SPITS") + hits("SPIT")] + [("ting", t, .5) for t in hits("LID")] + [("click", t, .6) for t in hits("TAPPED")]
    if a.sfx: sfx = [x for x in sfx if x[0] != "click"] + __import__("sfx_lib").cues(a.sfx)
    build_audio(v, None, total, sfx, a.out[:-4] + "_a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-stream_loop", "-1", "-i", a.music, "-filter_complex", f"[2:a]volume=0.70,atrim=0:{total}[m];[1:a][m]amix=2:duration=first:normalize=0,volume=0.9,alimiter=limit=0.94:level=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed", a.out); sys.exit()
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blender/sneeze_shots.py")).read(); T0 = sorted((float(t), n) for n, t in re.findall(r'shot\("(\w+)", ([\d.]+)', src)); cache = {}; sz = W / 1080
def frame(im, t, tc=None):
    """the film frame at time t with its punch zoom and its caption (tc: show the caption of another moment, for the stills check)"""
    shot = [s for u, s in T0 if u <= t + 1e-6][-1]; z = 1.0
    for c0, _, x in caps:
        if x in PUNCH and 0 <= t - c0 < .5: z = max(z, 1 + PUNCH[x] * math.exp(-(t - c0) * 8) * min(1, .5 + (t - c0) / .05))
    if z > 1.002: cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    tc = t if tc is None else tc
    for c0, c1, x in caps:
        if c0 <= tc < c1:
            big = x in KEY; size = int((158 if big else 124) * sz); m = cache.setdefault((x, size), cap_img(x, size, KEY.get(x, WHITE))); g = tc - c0; fr = im.convert("RGBA")
            place(fr, m, W / 2, Y.get(shot[:3], .70) * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0); im = fr.convert("RGB")
    return im
if a.stills:
    os.makedirs(a.out, exist_ok=True); fs = sorted(glob.glob(os.path.join(a.stills, "f_*.jpg")))
    for p in fs:  # a frame that falls in a pause borrows the nearest word, so that every still shows where its band sits
        f = int(os.path.basename(p)[2:7]); t = f / FPS; c = min(caps, key=lambda c: 0 if c[0] <= t < c[1] else min(abs(t - c[0]), abs(t - c[1]))); frame(Image.open(p).convert("RGB").resize((W, H)), t, t if c[0] <= t < c[1] else c[0] + .15).save(os.path.join(a.out, os.path.basename(p)), quality=92)
    print("stills", len(fs)); sys.exit()
k, n = map(int, a.part.split("/")); f0, f1 = k * END // n, (k + 1) * END // n
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, (f0 - a.start) / FPS - .004):.4f}", "-i", a.film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "60", "-pix_fmt", "yuv420p", "-threads", "2", a.out], stdin=subprocess.PIPE); last = None
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3); last = b if len(b) == W * H * 3 else last; t = f / FPS; im = Image.frombytes("RGB", (W, H), last); o = f"{a.over}/f_{f:05d}.jpg"; im = Image.open(o).convert("RGB").resize((W, H)) if a.over and os.path.exists(o) else im
    if len(b) != W * H * 3: print("missing film frame", f)
    enc.stdin.write(frame(im, t).tobytes())
dec.stdout.close(); enc.stdin.close(); enc.wait(); print("part", k, f1 - f0)
