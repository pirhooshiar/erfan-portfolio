#!/usr/bin/env python3
"""Sandwich story, picture side: grade "real" + captions (only the key word red) + the loud ending made of flashes of the film in black and blue.
assemble_sold2.py --frames DIR (f_NNNNN.jpg at 60 fps) --caps caps.json --out part.mp4 [--part k/n]; no sound here (sold2_sound.py)"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "../../blender")]
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("frames", "caps", "out")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; TALK, END = 159.7, 162.45; N = round(END * FPS); K = W / 1080
import toon_look
caps = [c for c in json.load(open(a.caps))]; nx = [c[0] for c in caps[1:]] + [TALK]; caps = [[c[0], min(n, c[1] + .3, TALK)] + c[2:] for c, n in zip(caps, nx)]
F_ = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; F_ = F_ if os.path.exists(F_) else F_.replace("ExtraBold", "Bold")
def cap(i, C={}):
    if i in C: return C[i]
    ws, loud, key = caps[i][2:5]; ws = [w.upper() for w in ws] if loud else ws; z = 90 if loud else 78; f = ImageFont.truetype(F_, z); s = " ".join(ws)
    while f.getlength(s) > 930: z -= 4; f = ImageFont.truetype(F_, z)
    im = Image.new("RGBA", (1080, 200)); sh = im.copy(); ImageDraw.Draw(sh).text((540, 106), s, font=f, anchor="mm", fill=(0, 0, 0, 200), stroke_width=10, stroke_fill=(0, 0, 0, 200)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im); x = 540 - f.getlength(s) / 2
    for p in (0, 1):  # dark edges first, then the letters, so that no edge lies on a letter
        x = 540 - f.getlength(s) / 2
        for j, w in enumerate(ws): d.text((x, 100), w, font=f, anchor="lm", fill=(255, 70, 58) if j == key else (255, 255, 255), **(dict(stroke_width=6, stroke_fill=(18, 14, 16)) if p == 0 else {})); x += f.getlength(w + " ")
    C[i] = im; return im
# the loud ending: the wildest moments again, each .30 s or longer
FL = [8.95, 20.0, 30.1, 41.9, 65.7, 87.4, 117.2, 135.0, 158.7]; FD = (END - TALK) / len(FL)
def src(fr):
    t = fr / FPS
    if t < TALK - 1e-6: return fr, None
    k = min(len(FL) - 1, int((t - TALK) / FD)); return round((FL[k] + t - TALK - k * FD) * FPS), k
def duo(im, k, u):  # black and blue, a small zoom kick on each hit
    g = np.asarray(im.convert("L"), np.float32) / 255; g = np.clip((g - .12) * 1.45, 0, 1)[..., None]; lo, hi = np.array([2, 4, 14], np.float32), np.array([120, 190, 255], np.float32) if k % 2 == 0 else np.array([40, 105, 255], np.float32)
    im = Image.fromarray((lo + (hi - lo) * g).clip(0, 255).astype(np.uint8)); s = 1.10 - .08 * min(1, u / .12); w, h = W / s, H / s; return im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
p, n = map(int, a.part.split("/")); f0, f1 = p * N // n, (p + 1) * N // n
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "1", a.out], stdin=subprocess.PIPE)
def name(i): return os.path.join(a.frames, "f_%05d.jpg" % i)
for fr in range(f0, f1):
    i, k = src(fr); i = next(j for j in (i, i - 1, i + 1, i - 2) if os.path.exists(name(j))); t = fr / FPS; im = Image.open(name(i)).convert("RGB")
    if im.size != (W, H): im = im.resize((W, H), Image.BILINEAR)
    im = toon_look.real_grade(im)
    if k is not None: im = duo(im, k, (t - TALK) - k * FD)
    else:
        for j, c in enumerate(caps):
            if c[0] - .03 <= t < c[1] - .03: q = cap(j); s = (.82 + .18 * min(1, (t - c[0] + .03) / .09)) * K; r = q.resize((round(1080 * s), round(200 * s)), Image.LANCZOS) if s != 1 else q; im.paste(r, ((W - r.width) // 2, round(1400 * K) - r.height // 2), r); break
    enc.stdin.write(im.tobytes())
enc.stdin.close(); assert enc.wait() == 0; print("part", a.part, "done")
