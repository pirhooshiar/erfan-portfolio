#!/usr/bin/env python3
"""You disappear when you are embarrassed, picture side: grade "real" + captions (only the key word red); ends on the shot that loops into the first frame.
assemble_gone1.py --frames DIR (f_NNNNN.jpg at 60 fps) --caps caps.json --out part.mp4 [--part k/n]; no sound here (sold2_sound.py)"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "../../blender")]
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("frames", "caps", "out")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; TALK = END = float(os.environ.get("END", 99.405)); N = round(END * FPS); K = W / 1080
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
def src(fr): return fr, None
p, n = map(int, a.part.split("/")); f0, f1 = p * N // n, (p + 1) * N // n
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "1", a.out], stdin=subprocess.PIPE)
def name(i): return os.path.join(a.frames, "f_%05d.jpg" % i)
for fr in range(f0, f1):
    i, k = src(fr); i = next(j for j in (i, i - 1, i + 1, i - 2) if os.path.exists(name(j))); t = fr / FPS; im = Image.open(name(i)).convert("RGB")
    if im.size != (W, H): im = im.resize((W, H), Image.BILINEAR)
    im = toon_look.real_grade(im)
    for j, c in enumerate(caps):
        if c[0] - .03 <= t < c[1] - .03: q = cap(j); s = (.82 + .18 * min(1, (t - c[0] + .03) / .09)) * K; r = q.resize((round(1080 * s), round(200 * s)), Image.LANCZOS) if s != 1 else q; im.paste(r, ((W - r.width) // 2, round(1400 * K) - r.height // 2), r); break
    enc.stdin.write(im.tobytes())
enc.stdin.close(); assert enc.wait() == 0; print("part", a.part, "done")
