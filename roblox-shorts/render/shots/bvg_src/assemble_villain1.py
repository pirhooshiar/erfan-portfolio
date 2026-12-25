#!/usr/bin/env python3
"""Captions + sound for Ranked Villain, Episode 1: assemble_villain1.py --film film.mp4 --voice v.mp3 --words w.json --music numbers.mp3 --out x.mp4 [--part k/n] [--fps 60] [--size 1080x1920]
(parts have no sound; join them, then --mux joined.mp4). Same system as assemble_onelie.py: one word at a time, the key word in gold, never over a face or the rank number.
The rank number floats ABOVE Milo's head, so the caption band is never in the top third; Y moves it per shot (fraction of the height) where a face or a sign sits at the usual .70."""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as AB
from assemble_bvg import build_audio, cap_img, place
GOLD, WHITE, ICE, RED = (255, 210, 58), (255, 255, 255), (150, 235, 255), (255, 96, 84)
KEY = {k: GOLD for k in "MILO 1000 800 500 400 350 300 299 300TH HENCHMAN GLUE GIGGLE EVIL TUESDAYS MISTAKE MONEY JAIL PRINCIPAL SIDEKICK LOW A SMILING HI WHITE DOOR DOORS BEST GAMES NICE GREATEST CARTS WEIRD DANGEROUS NUMBER BECAUSE".split()}
KEY.update({"VILLAIN": RED, "HERO": ICE})
PUNCH = {"1000": .05, "800": .04, "500": .04, "400": .04, "350": .04, "300": .04, "299": .05, "GIGGLE": .05, "HI": .05, "BECAUSE": .05}  # small on the numbers: the rank plate pops at the same moment and must stay inside the frame
Y = {}  # caption height (fraction of H) per shot ("v23"); default .70
Y.update({k: .84 for k in "v00 v10 v17 v21 v48 v50 v61 v63 v66 v103 v104 v105".split()})  # a close face, a handshake, a sign or a prop at 70 %: the word goes lower, on the chest or the ground
Y.update({k: .86 for k in "v11 v23 v27 v92".split()}); Y["v16"] = .80; Y["v18"] = .76; Y["v49"] = .66; Y["v62"] = .76; Y["v64"] = .80; Y["v74"] = Y["v75"] = Y["v81"] = Y["v100"] = .76; Y["v82"] = .78; Y["v65"] = .77  # .86: under the book, the card, the cat's cape. the rest: under a chin (v49: between his chin and the dog), under the poster's last line (v65)
Y.update({k + c: v for k, v in list(Y.items()) for c in "bcd"})  # a cut inside a shot (subshot("v23b_book", ...)) keeps its shot's caption height
Y.update({"v02b": .84, "v25b": .78, "v28b": .78})  # these cut angles are closer: at their shot's height the word sat on a face
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "music", "out", "mux", "sfx", "over")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--end", type=float, default=123.0); a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; END = round(a.end * FPS); AB.W, AB.H = W, H
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; total = END / FPS; caps = []  # audio_event entries ([chuckles], [sighs]) are not words
for k, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c in "'-:").upper().strip("'"); t1 = ws[k + 1]["start"] if k + 1 < len(ws) else total
    caps.append((max(0, w["start"] - .03), min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x))
caps[0] = (0.0,) + caps[0][1:]; hits = lambda x: [c[0] for c in caps if c[2] == x]
if a.mux:
    v = a.out[:-4] + "_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "44100", "-t", f"{total:.3f}", v], check=True)
    sfx = [("click", 0.02, .5)] + [("ting", t + .05, .5) for n in ("1000", "800", "500", "400", "350", "300", "299") for t in hits(n)] + [("chime", t, .5) for t in hits("BEST")[:1]] + [("click", t, .6) for t in hits("HI")]
    if a.sfx: sfx = [x for x in sfx if x[0] != "click"] + __import__("sfx_lib").cues(a.sfx)
    build_audio(v, None, total, sfx, a.out[:-4] + "_a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-stream_loop", "-1", "-i", a.music, "-filter_complex", f"[2:a]volume=0.70,atrim=0:{total}[m];[1:a][m]amix=2:duration=first:normalize=0,volume=0.9,alimiter=limit=0.94:level=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed", a.out); sys.exit()
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blender/villain1_shots.py")).read(); T0 = sorted((float(t), n) for n, t in re.findall(r'shot\("(\w+)", ([\d.]+)', src))
k, n = map(int, a.part.split("/")); f0, f1 = k * END // n, (k + 1) * END // n; cache = {}; sz = W / 1080
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, (f0 - a.start) / FPS - .004):.4f}", "-i", a.film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE) if a.film else None
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "60", "-pix_fmt", "yuv420p", "-threads", "2", a.out], stdin=subprocess.PIPE); last = bytes(W * H * 3)
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3) if dec else b""; last = b if len(b) == W * H * 3 else last; t = f / FPS; im = Image.frombytes("RGB", (W, H), last); o = f"{a.over}/f_{f:05d}.jpg"; im = Image.open(o).convert("RGB").resize((W, H)) if a.over and os.path.exists(o) else im; shot = [s for u, s in T0 if u <= t + 1e-6][-1]; z = 1.0
    if dec and len(b) != W * H * 3: print("missing film frame", f)
    for c0, _, x in caps:
        if x in PUNCH and 0 <= t - c0 < .5: z = max(z, 1 + PUNCH[x] * math.exp(-(t - c0) * 8) * min(1, .5 + (t - c0) / .05))
    if z > 1.002: cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    for c0, c1, x in caps:
        if c0 <= t < c1:
            big = x in KEY; size = int((158 if big else 124) * sz); m = cache.setdefault((x, size), cap_img(x, size, KEY.get(x, WHITE))); g = t - c0; fr = im.convert("RGBA")
            place(fr, m, W / 2, Y.get(shot.split("_")[0], .70) * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0); im = fr.convert("RGB")
    enc.stdin.write(im.tobytes())
if dec: dec.stdout.close()
enc.stdin.close(); enc.wait(); print("part", k, f1 - f0)
