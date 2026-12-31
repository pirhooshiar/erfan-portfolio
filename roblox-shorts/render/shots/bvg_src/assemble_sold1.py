#!/usr/bin/env python3
"""Captions + grade + sound for the three-friends stories: assemble_sold1.py --film film.mp4 --voice v.mp3 --words w.json --lines lines.txt [--music m.mp3] --cues cues.txt --end 8.2 --out x.mp4 [--part k/n]
Captions: one short phrase at a time, white with a dark edge, below the chin; shouted lines are CAPS, the loudest red. (parts have no sound; join them, then --mux joined.mp4)"""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "../../blender")]
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "lines", "music", "cues", "mux", "out")]; ap.add_argument("--part", default="0/1"); ap.add_argument("--end", type=float, default=8.2); ap.add_argument("--vol", type=float, default=.42); a = ap.parse_args(); W, H, FPS = 1080, 1920, 60; END = round(a.end * FPS)
if a.mux:
    import assemble_bvg as AB, sfx_lib
    v = a.out[:-4] + "_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "44100", "-t", str(a.end), v], check=True); AB.build_audio(v, None, a.end, sfx_lib.cues(a.cues) if a.cues else [], a.out[:-4] + "_a.wav")
    f = f"[2:a]volume={a.vol},atrim=0:{a.end}[m];[1:a][m]amix=2:duration=first:normalize=0,volume=.95,alimiter=limit=.94:level=0[a]" if a.music else "[1:a]alimiter=limit=.94:level=0[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav"] + (["-i", a.music] if a.music else []) + ["-filter_complex", f, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(a.end), "-movflags", "+faststart", a.out], check=True); sys.exit()
import bpy, toon_look, cine_look  # the clean game grade
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; L = [l.rstrip("\n").split("|", 1) for l in open(a.lines)]; k = 0; caps = []
for who, tx in L:  # words come from the script (right spelling), times from the transcript
    loud = bool(re.search(r"\[[^\]]*(scream|shout)", tx)); tk = re.sub(r"\[[^\]]*\]", "", tx).split(); cur = []
    for j, w in enumerate(tk):
        if k >= len(ws): break
        cur.append((w, ws[k]["start"], ws[k]["end"])); k += 1; n = len(" ".join(x[0] for x in cur))
        if w[-1] in ".,!?" or len(cur) == 4 or n > 13 or j == len(tk) - 1: s = " ".join(x[0] for x in cur); caps.append([cur[0][1], cur[-1][2], s.upper() if loud else s, loud]); cur = []
for i, c in enumerate(caps): c[1] = min(caps[i + 1][0] if i + 1 < len(caps) else a.end, c[1] + .35)
F_ = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; F_ = F_ if os.path.exists(F_) else F_.replace("ExtraBold", "Bold")
def cap(s, red, C={}):
    if (s, red) in C: return C[s, red]
    z = 92 if red else 78; f = ImageFont.truetype(F_, z)
    while f.getlength(s) > 920: z -= 4; f = ImageFont.truetype(F_, z)
    im = Image.new("RGBA", (W, 200)); sh = Image.new("RGBA", (W, 200)); ImageDraw.Draw(sh).text((W / 2, 106), s, font=f, anchor="mm", fill=(0, 0, 0, 200), stroke_width=10, stroke_fill=(0, 0, 0, 200)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); ImageDraw.Draw(im).text((W / 2, 100), s, font=f, anchor="mm", fill=(255, 70, 58) if red else (255, 255, 255), stroke_width=6, stroke_fill=(18, 14, 16)); C[s, red] = im; return im
p, n = map(int, a.part.split("/")); f0, f1 = p * END // n, (p + 1) * END // n
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, f0 / FPS - .004):.4f}", "-i", a.film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", a.out], stdin=subprocess.PIPE)
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3); assert len(b) == W * H * 3, f"film ends early at frame {f}"; t = f / FPS; im = cine_look.grade(Image.frombytes("RGB", (W, H), b), "toon", f).convert("RGB")
    for c in caps:
        if c[0] - .03 <= t < c[1] - .03: q = cap(c[2], c[3]); u = min(1, (t - c[0] + .03) / .09); s = .82 + .18 * u; r = q.resize((round(W * s), round(200 * s)), Image.LANCZOS) if s < 1 else q; im.paste(r, ((W - r.width) // 2, 1400 - r.height // 2), r); break
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); print("part", a.part, "done")
