#!/usr/bin/env python3
"""Assemble "Let's Settle This": rendered + polished shots, approved voice, music, captions, vote bubbles, zoom punches.
    python3 shots/bvg_src/assemble_settle.py --shots <dir> --voice <mp3> --music <mp3> --out <mp4>"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as A
from assemble_bvg import BLUE, FPS, H, PINK, W, bubble_img, build_audio, cap_img, frames_of, place
GOLD, RED, GREEN = (255, 210, 58), (255, 59, 59), (61, 255, 122)
KEY = {"TRASH": RED, "CAUGHT": RED, "NO": RED, "STEAL": GOLD, "AN": GOLD, "EGG": GOLD, "SETTLE": GOLD, "ALL": GOLD, "BOYS": BLUE, "GIRLS": PINK, "B": BLUE, "G": PINK,
       "EVERY": GREEN, "ANOTHER": GREEN, "VOTE": GREEN, "LOSERS": RED, "LOUD": GOLD, "ZERO": GOLD, "WHO'S": GOLD, "BETTER": GREEN}
PUNCH = {"TRASH": .12, "EGG": .08, "CAUGHT": .14, "NO": .1, "SETTLE": .1, "ALL": .12, "B": .12, "G": .12, "COMMENT": .06, "VOTE": .1, "LOSERS": .1, "LOUD": .1, "ZERO": .1, "BETTER": .08}
Y = {"sa01": .80, "sa02": .84, "sa03": .86, "sa04": .72, "sa05": .80, "sa06": .82, "sa07": .74, "sa08": .80, "sa09": .74, "sa10": .575, "sa11": .575, "sa12": .74, "sa13": .60, "sa14": .74, "sa15": .74, "sa16": .74, "sa17": .88}
ap = argparse.ArgumentParser()
for k in ("shots", "voice", "music", "out", "words"): ap.add_argument("--" + k)
ap.add_argument("--hook", default="a", choices=["a", "b"], help="b = opens on the cage slam and the girls-get-caught line")
a = ap.parse_args()
ed = json.load(open(os.path.join(A.ROOT, "shots", "edit_settle.json")))["shots"]
ws = [w for w in json.load(open(a.words))["words"] if w["type"] == "word"]
SEG = [(0, 561)]  # voice frames, in play order
if a.hook == "b":  # same take, new order: "Girls can't ... caught! That's what the boys said. Boys are TRASH ... the girls said. Oh no."
    SEG = [(112, 173), (66, 73), (95, 110), (0, 91), (173, 561)]
    by = {s["file"][:4]: s for s in ed}
    cut = lambda k, f0, n, zoom=1: dict(by[k], skip=f0, frames=n, zoom=zoom)
    ed = [cut("sa06", 8, 12, 1.4), cut("sa05", 12, 29), by["sa06"], cut("sa04", 0, 22), by["sa01"], by["sa02"], by["sa03"]] + ed[6:]
total = sum(s["frames"] for s in ed) / FPS
new, at, parts = [], 0, []
for f0, f1 in SEG:
    parts.append((f0 / FPS, f1 / FPS))
    new += [dict(w, i=i, start=w["start"] - f0 / FPS + at / FPS, end=w["end"] - f0 / FPS + at / FPS) for i, w in enumerate(ws) if f0 / FPS - .02 <= w["start"] < f1 / FPS - .02]
    at += f1 - f0
assert at == round(total * FPS), (at, total * FPS)
if a.hook == "b":
    v = a.out[:-4] + "_v.wav"
    fc = ";".join(f"[0]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,apad=whole_dur={y - x},atrim=0:{y - x},afade=t=out:st={y - x - .008}:d=0.008[p{k}]" for k, (x, y) in enumerate(parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.voice, "-filter_complex", fc + ";" + "".join(f"[p{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[o]", "-map", "[o]", v], check=True)
    a.voice = v
fix = {5: "AN"}  # Scribe writes "steal and egg"
caps = []
for k, w in enumerate(new):
    i = w["i"]
    x = fix.get(i) or "".join(c for c in w["text"] if c.isalnum() or c == "'").upper()
    t1 = new[k + 1]["start"] if k + 1 < len(new) else total
    caps.append((w["start"] - .03, min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x, i))
caps[0] = (0.0,) + caps[0][1:]
t_of = lambda i: [w["start"] for w in new if w["i"] == i][-1]
# vote bubbles: a storm of B and G while he counts (index 45 "I'm" .. 56 "vote"), kept off the faces and the caption
rng = random.Random(3); bub = []; t = t_of(45); slots = [(x, y) for y in (.07, .15, .23, .31) for x in (.13, .32, .68, .87)] + [(.5, .1), (.5, .2)]
rng.shuffle(slots); n = 0; tend = t_of(57) - .04
while t < tend - .15:
    x, y = slots[n % len(slots)]; bub.append((t, min(tend, t + 1.0), x * W, y * H, n % 2, rng.uniform(-9, 9), rng.uniform(.95, 1.35))); t += .1; n += 1
bi = [bubble_img("B", BLUE), bubble_img("G", PINK)]
sfx = [("ting", t_of(6), .45), ("click", t_of(23) + .02, .9), ("chime", t_of(28), .5), ("click", t_of(34), .9), ("click", t_of(40), .9), ("ting", t_of(72), .6), ("ting", t_of(74), .7), ("ting", t_of(76) + .3, .4)]
sfx += [("click", .06, .9)] if a.hook == "b" else []
sfx += [("ting", b[0], .22) for b in bub[::3]]
wav = a.out[:-4] + "_a.wav"; build_audio(a.voice, a.music, total, sfx, wav)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
cache, fi = {}, 0
for s in ed:
    y = Y[s["file"][:4]]
    k0 = s.get("skip", 0)
    for arr in frames_of(os.path.join(a.shots, s["file"]), k0 + s["frames"])[k0:]:
        t = fi / FPS; im = Image.fromarray(arr); z = 1.0
        if s.get("zoom", 1) > 1:
            q = s["zoom"]; cw, ch = W / q, H / q; x0, y0 = min(W - cw, .6 * W - cw / 2), min(H - ch, .6 * H - ch / 2); im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
        for c0, _, x, i in caps:
            u = t - c0
            if x in PUNCH and 0 <= u < .4: z = max(z, 1 + PUNCH[x] * math.exp(-u * 8) * min(1, .5 + u / .05))
        if z > 1.002:
            cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        fr = im.convert("RGBA")
        for b0, b1, bx, by, side, rot, sc in bub:
            if b0 <= t < b1:
                g = t - b0; k = sc * (1 + .35 * math.exp(-g * 12) * math.cos(g * 28)) * min(1, .3 + g / .06) * min(1, (b1 - t) / .1 + .2); place(fr, bi[side], bx, by - 40 * g, scale=k, rot=rot)
        for c0, c1, x, i in caps:
            if c0 <= t < c1:
                col, big = KEY.get(x, (255, 255, 255)), x in KEY; giant = x in ("B", "G") and i in (34, 40)
                size = 200 if giant else 164 if big else 126
                if (x, size) not in cache: cache[(x, size)] = cap_img(x, size, col)
                g = t - c0; m = cache[(x, size)]; k = 1 + (.3 if big else .14) * max(0, 1 - g / .09); k = min(k, W * .94 / m.width)
                place(fr, m, W / 2, y * H, scale=k, rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0)
        enc.stdin.write(np.asarray(fr.convert("RGB")).tobytes()); fi += 1
enc.stdin.close(); enc.wait(); print(fi, f"{total:.2f}", a.out)
