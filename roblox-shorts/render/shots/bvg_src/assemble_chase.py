#!/usr/bin/env python3
"""Assemble "My House Fights Monsters": python3 shots/bvg_src/assemble_chase.py --shots <dir> --voice <mp3> --words <json> --music <mp3> --out <mp4> [--fps 60] [--scale 1]"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as A
from assemble_bvg import build_audio, cap_img, place
W, H = 1080, 1920; GOLD, RED, GREEN, ICE = (255, 210, 58), (255, 59, 59), (61, 255, 122), (120, 225, 255)
KEY = {"MONSTER": RED, "CHASES": RED, "HOUSE": GOLD, "FIGHTS": GOLD, "BACK": GOLD, "WITHOUT": RED, "BIG": ICE, "COLD": ICE, "ICE": ICE, "ROOF": GOLD, "ME": RED, "RAN": RED, "SLAMMED": GOLD, "FISTS": GOLD, "CANNON": GOLD, "STOOD": GOLD, "PUNCH": RED, "BOOM": GOLD, "FROZE": ICE, "SOLID": ICE,
       "EVERYBODY": GOLD, "NOW": RED, "EVERY": GREEN, "ONE": RED, "TINY": ICE, "LAMPSHADE": GOLD, "WAVED": GOLD, "MERRY": GREEN, "CHRISTMAS": GREEN, "NICE": GREEN}
PUNCH = {"BACK": .1, "ICE": .07, "RAN": .1, "SLAMMED": .1, "FISTS": .1, "CANNON": .1, "BOOM": .14, "SOLID": .08, "NOW": .1}
Y = {"c34b_shade": .12, "c34_clears": .9, "c15_fists": .85, "c18_inside": .84, "c10_shock": .8, "c21_mayor": .8, "c36_mom": .82, "c37_wave": .86, "c06_arrives": .86, "c03_catch": .84, "c01_chase": .8, "c14_said": .86, "c14b_nottonight": .86, "c24_cold": .86}
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("shots", "voice", "music", "out", "words")]; ap.add_argument("--part", default="0/1", help="k/n: only that slice of the shots, no sound (then join)"); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--scale", type=float, default=1); a = ap.parse_args()
FPS = a.fps; tl = json.load(open(os.path.join(A.ROOT, "shots/chase/_timeline.json"))); tl[-2]["end"] = tl[-1]["start"] = 3404 / 60; tl[-1]["end"] = 3432 / 60; SKIP = {"c39_again": 5}  # stops on "because", so the replay carries on with "In this town"
total = tl[-1]["end"]
ws = [w for w in json.load(open(a.words))["words"] if w["start"] < total - .02]; caps = []
for k, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c in "'-").upper(); t1 = ws[k + 1]["start"] if k + 1 < len(ws) else total
    caps.append((max(0, w["start"] - .03), min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x))
caps[0] = (0.0,) + caps[0][1:]; at = lambda x, n=0: [c[0] for c in caps if c[2] == x][n]
sfx = [("click", at("BACK") + .02, .9), ("ting", at("ICE"), .4), ("click", at("SLAMMED") + .1, 1.0), ("chime", caps[68][0], .4), ("ting", at("FISTS"), .5), ("click", at("CANNON"), .9), ("ting", at("STOOD"), .6), ("click", caps[96][0], 1.0), ("click", caps[99][0], 1.0), ("ting", at("SOLID"), .6), ("click", at("WALKIE-TALKIE"), .6), ("ting", caps[138][0], .7), ("chime", at("STOOD", 1), .5), ("click", caps[163][0], 1.0), ("ting", at("LAMPSHADE"), .5), ("chime", at("WAVED"), .4)]
wav = a.out[:-4] + "_a.wav"; PK, PN = map(int, a.part.split("/")); build_audio(a.voice, a.music, total, sfx, wav, .24, .02, .015) if PK == 0 else None; ow, oh = int(W * a.scale), int(H * a.scale)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}", "-r", str(FPS), "-i", "-"] + (["-i", wav, "-map", "0:v", "-map", "1:a"] if PN == 1 else []) + [ "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
cache = {}; tl = [s for s in tl if PK * total / PN <= s["start"] < (PK + 1) * total / PN]; fi = round(tl[0]["start"] * FPS)
for s in tl:
    n = round(s["end"] * FPS) - round(s["start"] * FPS); y = Y.get(s["shot"], .8); got = 0
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", os.path.join(a.shots, s["shot"] + ".mp4"), "-vf", f"fps={FPS}:round=down,trim=start_frame={SKIP.get(s['shot'], 0)},setpts=PTS-STARTPTS,scale={W}:{H}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while got < n:
        b = dec.stdout.read(W * H * 3)
        if len(b) == W * H * 3: arr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        elif not got: raise SystemExit("no frames: " + s["shot"])
        else: print("short", s["shot"], got, n)
        t = fi / FPS; im = Image.fromarray(arr); z = 1.0
        for c0, _, x in caps:
            if x in PUNCH and 0 <= t - c0 < .4: z = max(z, 1 + PUNCH[x] * math.exp(-(t - c0) * 8) * min(1, .5 + (t - c0) / .05))
        if z > 1.002: cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        for c0, c1, x in caps:
            if c0 <= t < c1:
                big = x in KEY; size = 164 if big else 126
                if (x, size) not in cache: cache[(x, size)] = cap_img(x, size, KEY.get(x, (255, 255, 255)))
                g = t - c0; m = cache[(x, size)]; k = min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width); fr = im.convert("RGBA"); place(fr, m, W / 2, y * H, scale=k, rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0); im = fr.convert("RGB")
        enc.stdin.write((im if a.scale == 1 else im.resize((ow, oh), Image.LANCZOS)).tobytes()); fi += 1; got += 1
    dec.stdout.close(); dec.wait()
enc.stdin.close(); enc.wait(); print(fi, f"{total:.2f}", a.out)
