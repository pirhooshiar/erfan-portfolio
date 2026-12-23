#!/usr/bin/env python3
"""Assemble the chicken version (60 fps): python3 shots/bvg_src/assemble_chicken.py --shots <dir> --voice <mp3> --music <mp3> --words <stt.json> --out <mp4>"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as A
from assemble_bvg import BLUE, H, PINK, W, bubble_img, build_audio, cap_img, place
FPS = 60
GOLD, RED, GREEN = (255, 210, 58), (255, 59, 59), (61, 255, 122)
KEY = {"LOSERS": RED, "CHICKENS": GOLD, "TRASH": RED, "CAUGHT": RED, "STEAL": GOLD, "AN": GOLD, "EGG": GOLD, "SETTLE": GOLD, "BOYS": BLUE, "GIRLS": PINK, "B": BLUE, "G": PINK, "EVERY": GREEN,
       "ANOTHER": GREEN, "VOTE": GREEN, "WHOLE": GOLD, "WEEK": GOLD, "ZERO": GOLD, "FEATHERS": GOLD}
CROP = {"ch01": (1.08, .47, .54), "ch02": (1.08, .47, .54), "ch15": (1.26, .4, .38), "ch16": (1.18, .5, .56)}  # zoom, centre x, centre y
PUNCH = {"CHICKENS": .12, "TRASH": .1, "CAUGHT": .12, "SETTLE": .08, "B": .1, "G": .1, "VOTE": .08, "LOSERS": .08, "WEEK": .1, "ZERO": .08, "FEATHERS": .1}
Y = {"ch01": .83, "ch02": .83, "ch03": .74, "ch04": .82, "ch05": .84, "ch06": .86, "ch07": .82, "ch08": .85, "ch09": .80, "ch10": .575, "ch11": .575, "ch12": .60, "ch13": .83, "ch14": .82, "ch15": .86, "ch16": .84, "ch17": .74, "ch18": .84}
ap = argparse.ArgumentParser()
for k in ("shots", "voice", "music", "out", "words"): ap.add_argument("--" + k)
a = ap.parse_args()
ed = json.load(open(os.path.join(A.ROOT, "shots", "edit_chicken.json")))["shots"]
ws = [w for w in json.load(open(a.words))["words"] if w["type"] == "word"]
total = sum(s["frames"] for s in ed) / FPS
caps = []
for i, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c == "'").upper(); t1 = ws[i + 1]["start"] if i + 1 < len(ws) else total
    caps.append((0.0 if i == 0 else w["start"] - .03, min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x, i))
t_of = lambda i: ws[i]["start"]
rng = random.Random(3); bub = []; t = t_of(39); tend = t_of(44) - .06; slots = [(x, y) for y in (.07, .15, .23) for x in (.13, .32, .68, .87)] + [(.5, .1), (.5, .2)]; rng.shuffle(slots); n = 0
while t < tend - .15:
    x, y = slots[n % len(slots)]; bub.append((t, min(tend, t + 1.0), x * W, y * H, n % 2, rng.uniform(-9, 9), rng.uniform(.95, 1.35))); t += .09; n += 1
bi = [bubble_img("B", BLUE), bubble_img("G", PINK)]
sfx = [("click", .03, .9), ("chime", .05, .5), ("ting", t_of(3), .6), ("click", t_of(13) + .02, .9), ("ting", t_of(18), .45), ("chime", t_of(25), .5), ("click", t_of(28), .9), ("click", t_of(34), .9), ("chime", t_of(47), .6), ("ting", t_of(54), .5), ("ting", t_of(58), .6), ("ting", t_of(60), .7), ("chime", t_of(64), .5)]
sfx += [("ting", b[0], .2) for b in bub[::3]]
wav = a.out[:-4] + "_a.wav"; build_audio(a.voice, a.music, total, sfx, wav)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "faster", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
cache, fi = {}, 0
for s in ed:
    y = Y[s["file"][:4]]; p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", os.path.join(a.shots, s["file"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for _ in range(s["frames"]):
        buf = p.stdout.read(W * H * 3); assert len(buf) == W * H * 3, s["file"] + " is short"
        t = fi / FPS; im = Image.frombytes("RGB", (W, H), buf); z = 1.0
        for c0, _, x, i in caps:
            u = t - c0
            if x in PUNCH and 0 <= u < .6: z = max(z, 1 + PUNCH[x] * math.exp(-u * 7) * min(1, u / .05 if i else 1))
        q, cx, cy = CROP.get(s["file"][:4], (1.0, .5, .5)); z *= q
        if z > 1.001:
            cw, ch = W / z, H / z; x0, y0 = min(max(0, cx * W - cw / 2), W - cw), min(max(0, cy * H - ch / 2), H - ch); im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        fr = im.convert("RGBA")
        for b0, b1, bx, by, side, rot, sc in bub:
            if b0 <= t < b1:
                g = t - b0; k = sc * (1 + .35 * math.exp(-g * 12) * math.cos(g * 28)) * min(1, .3 + g / .06) * min(1, (b1 - t) / .1 + .2); place(fr, bi[side], bx, by - 40 * g, scale=k, rot=rot)
        for c0, c1, x, i in caps:
            if c0 <= t < c1:
                big = x in KEY; size = 200 if x in ("B", "G") else 164 if big else 126
                if (x, size) not in cache: cache[(x, size)] = cap_img(x, size, KEY.get(x, (255, 255, 255)))
                g = t - c0; m = cache[(x, size)]; k = min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width)
                place(fr, m, W / 2, y * H, scale=k, rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0)
        enc.stdin.write(fr.convert("RGB").tobytes()); fi += 1
    p.stdout.close(); p.wait()
enc.stdin.close(); enc.wait(); print(fi, f"{total:.2f}", a.out)
