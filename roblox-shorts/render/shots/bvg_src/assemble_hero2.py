#!/usr/bin/env python3
"""Captions + sound for Ranked Villain, the hero story, Episode 2: assemble_hero2.py --film film.mp4 --voice v.mp3 --words w.json --music numbers.mp3 --out x.mp4 [--part k/n] [--fps 60] [--size 1080x1920]
(parts have no sound; join them, then --mux joined.mp4). Same system as assemble_onelie.py: one word at a time, the key word in gold, never over a face or the rank number.
The rank number floats ABOVE Milo's head, so the caption band is never in the top third; Y moves it per shot (fraction of the height) where a face or a sign sits at the usual .70."""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as AB
from assemble_bvg import build_audio, cap_img, place
GOLD, WHITE, ICE, RED = (255, 210, 58), (255, 255, 255), (150, 235, 255), (255, 96, 84)
KEY = {k: GOLD for k in "RED HUNDRED GIANTS TOWN MILO DUSTIN SKYE ROBOT DARK NINETY WARNING BUS CLAP STRONGER ELSE KID CANDLE LOVE LOVES EIGHTY TOWER EMPTY POCKETS SEVENTY LIGHT LAMP POWERS POSTER REMOTE STAGE WARM SIXTY HOME CAT CAPE HID MOM MOM? PHONE CALLED DOOR SORRY COULDN'T LIKE HEART ROOF WEAKER STRONG LIFTING GOING KNEE GONE FIGHT FOLLOW BECOME BECAUSE".split()}
KEY.update({"VILLAIN": RED, "FEAR": RED, "BOOM": RED, "SCREAMED": RED, "SCREAM": RED, "AFRAID": RED, "HERO": ICE, "9,000": GOLD})
SOFT = [(1.4, 5.7, "LIKE"), (35.6, 35.9, "LIKE"), (45.6, 45.9, "LIKE"), (58.0, 58.1, "HOME")]  # "like" is gold only when he says he likes it
PART3 = 1e9  # the end card is off: the last word runs into the first line, and a card over Dustin's face would break the loop
PUNCH = {"BOOM": .06, "WARM": .04, "VILLAIN": .04, "KNEE": .05, "GONE": .05, "BECAUSE": .05}
Y = {k: .80 for k in "a01 b05 b06 b07 b10 d04 d07 e06 e07 e07b e08 e08b f03 f04 f05 f05b f06 f08 g02 g02b h03 i02 i02b l06 n03 n03b n05 n06 n06b n07 n08 n08b o01 o01b o02 o03".split()}; Y["f05b"] = .78
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "music", "out", "mux", "sfx", "over")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--end", type=float, default=135.4); a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; END = round(a.end * FPS); AB.W, AB.H = W, H
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; total = END / FPS; caps = []  # audio_event entries ([chuckles], [sighs]) are not words
for k, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c in "'-").upper().strip("'"); t1 = ws[k + 1]["start"] if k + 1 < len(ws) else total
    x = {"9000": "9,000"}.get(x, x) if x != "SKY" or (k and ws[k - 1]["text"].lower().strip(",.") == "the") else "SKYE"; caps.append((max(0, w["start"] - .03), min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x))
caps[0] = (0.0,) + caps[0][1:]; hits = lambda x: [c[0] for c in caps if c[2] == x]
if a.mux:
    v = a.out[:-4] + "_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "44100", "-t", f"{total:.3f}", v], check=True)
    sfx = []
    if a.sfx: sfx = __import__("sfx_lib").cues(a.sfx)
    build_audio(v, None, total, sfx, a.out[:-4] + "_a.wav")
    if not a.music:  # TikTok version: narrator and effects only
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed, no music", a.out); sys.exit()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-stream_loop", "-1", "-i", a.music, "-filter_complex", f"[2:a]volume=0.70,atrim=0:{total}[m];[1:a][m]amix=2:duration=first:normalize=0,volume=0.9,alimiter=limit=0.94:level=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed", a.out); sys.exit()
_s = subprocess.run([sys.executable, "hero2.py", "--list"], cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blender"), capture_output=True, text=True, check=True).stdout
T0 = sorted((float(m[1]), m[2]) for m in re.finditer(r"^\s*([\d.]+)\s+[\d.]+\s+(\w+)\s+\w+ \w+$", _s, re.M)); assert len(T0) > 100, len(T0)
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
            big = x in KEY and not any(p <= c0 <= q and x == w for p, q, w in SOFT); size = int((158 if big else 124) * sz); m = cache.setdefault((x, size), cap_img(x, size, KEY[x] if big else WHITE)); g = t - c0; fr = im.convert("RGBA")
            place(fr, m, W / 2, Y.get(shot.split("_")[0], .70) * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0); im = fr.convert("RGB")
    if t >= PART3:  # the next part, in the empty red sky over the giants (the caption band stays free)
        g = t - PART3; fr = im.convert("RGBA")
        for txt, size, col, y, d in (("PART 3", 230, GOLD, .135, 0), ("COMING SOON", 112, WHITE, .222, .16)):
            if g >= d: m = cache.setdefault((txt, size), cap_img(txt, int(size * sz), col)); place(fr, m, W / 2, y * H, scale=min(1 + .35 * max(0, 1 - (g - d) / .12), W * .92 / m.width), rot=0)
        im = fr.convert("RGB")
    enc.stdin.write(im.tobytes())
if dec: dec.stdout.close()
enc.stdin.close(); enc.wait(); print("part", k, f1 - f0)
