#!/usr/bin/env python3
"""Huss videos: the torn paper, red/blue siren light, captions, sirens and two songs. assemble_hus.py --film f.mp4 --voice v.mp3 --words w.json --lines lines.txt --out x.mp4 --part k/n ; join; then --mux joined.mp4 [--old numbers.mp3 --new song.mp3]
Sound: the old song under "In this town", the rip, then the new song from its quiet start; it climbs until the end. Without --old/--new: voice and effects only."""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "../../blender")]
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "lines", "old", "new", "sting", "intro", "mux", "out")]; ap.add_argument("--cut", help="A,B: seconds taken out of the film; film, voice, words and lines come in already cut"); ap.add_argument("--card", default="HE'S MISSING|SUBSCRIBE TO FIND HIM"); ap.add_argument("--name", default="hus1", help="which film: hus1 or hus2"); ap.add_argument("--part", default="0/1"); a = ap.parse_args(); W, H, FPS = 1080, 1920, 60
src = open(os.path.join(H_, f"../../blender/{a.name}_shots.py")).read(); ONE = a.name == "hus1"; T0 = {m[1]: float(m[2]) for m in re.finditer(r'\("([a-z]\d?_\w+)", ([\d.]+)', src)}; EF = float(re.search(r"END=([\d.]+)", open(os.path.join(H_, f"../../blender/{a.name}.py")).read())[1]); 
if a.cut: A_, B_ = map(float, a.cut.split(",")); T0 = {k: v if v < A_ else max(A_, v - (B_ - A_)) for k, v in T0.items() if not A_ <= v < B_ - .05}; EF -= B_ - A_
END = round(EF * FPS); TOTAL = END / FPS
RIP, CLOSE = T0["b_rip"], TOTAL - .42; GONE = T0["o_burst" if ONE else "o_shut"]; ORDER = sorted(T0.items(), key=lambda q: q[1]); SI0 = T0["i_wait"] + .55
if a.mux:
    SR = 44100; N = int(TOTAL * SR); rd = lambda f, ss=0: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); fit = lambda x: np.pad(x[:N], ((0, max(0, N - len(x))), (0, 0))); t = np.arange(N) / SR; rng = np.random.default_rng(4)
    v = fit(rd(a.voice)); out = v * 1.0; fx = np.zeros((N, 2), np.float32)
    def put(x, at, g):
        i = int(at * SR); n = min(len(x), N - i)
        if n > 0: fx[i:i + n] += (x[:n] * g)[:, None]
    lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
    def rip(d): n = int(d * SR); u = np.arange(n) / n; x = rng.standard_normal(n); x -= lp(x, 9); g = np.repeat(rng.random(n // 260 + 1) ** 2.2, 260)[:n]; return x * (.25 + g) * np.sin(math.pi * np.minimum(1, u * 1.02)) ** .5 * .5
    def thud(f=70, d=.35): n = int(d * SR); s = np.arange(n) / SR; return np.sin(2 * math.pi * f * s * (1 + .6 * np.exp(-s * 30))) * np.exp(-s * 13) + .35 * lp(rng.standard_normal(n), 12) * np.exp(-s * 32)
    def whoosh(d=.22): n = int(d * SR); return lp(rng.standard_normal(n), 14) * np.sin(math.pi * np.arange(n) / n) ** 2 * 1.6
    put(rip(.5), RIP - .06, .75); put(thud(60), RIP + .02, .7); [put(whoosh(), s - .06, .22) for n, s in ORDER[2:]]; [put(thud(80, .28), T0[f"d_hus{k}"], .5) for k in (1, 2, 3, 4)]; put(thud(55), T0["g3_abox" if ONE else "g3_me"], .6)
    [put(thud(64, .3), T0["j_door"] + k / 2.2, .8) for k in range(2)]; 
    if ONE: put(thud(48, .6), GONE + .22, 1.0); put(rip(.18), GONE + .18, .5); put(whoosh(.4), T0["n_go"] + .45, .5)
    else:  # the door bursts, the hand rushes in, shuts, then yanks him out; the door slams
        put(thud(46, .6), T0["l_hand"] + .02, 1.0); put(rip(.2), T0["l_hand"], .5); put(whoosh(.5), T0["l_hand"] + .05, 1.3); put(thud(58, .4), T0["m_grip"] + .10, 1.1); [put(thud(90, .16), T0["m_grip"] + .3 + .17 * k, .4) for k in range(4)]; put(whoosh(.42), T0["n_help"] + .44, 1.6); put(thud(42, .8), GONE + .11, 1.5)
    put(rip(.40), CLOSE, .55)
    if a.sting:  # the trend sound, once: three fast and one more
        h = rd(a.sting); h = h / np.abs(h).max(); q = int(.72 * SR); f = np.linspace(1, 0, 900)[:, None]; trio = h[:q].copy(); trio[-900:] *= f; one = h[int(.41 * SR):q].copy(); one[:200] *= np.linspace(0, 1, 200)[:, None]; one[-900:] *= f
        for x, d in ((trio, 0), (one, .97)): i = int((T0["d_hus1"] + .02 + d) * SR); out[i:i + len(x)] += 1.15 * x
    ph = 2 * math.pi * np.cumsum(860 + 330 * np.sin(2 * math.pi * .62 * (t - SI0) - 1.2)) / SR; si = (np.sin(ph) + .33 * np.sin(3 * ph) + .15 * np.sin(5 * ph)); env = np.interp(t, [SI0, SI0 + 1.2, T0["j_door"], T0["n_go" if ONE else "l_hand"], GONE, CLOSE, TOTAL], [0, .035, .075, .075, .125, .11, 0]) * (t > SI0); fx += np.stack([si * env, np.roll(si, 380) * env], 1).astype(np.float32); out = out + fx * .8
    if a.old:
        o = fit(rd(a.old)); n = fit(rd(a.new, .521)) if a.new else np.zeros((N, 2), np.float32); k = int(RIP * SR); m = np.zeros((N, 2), np.float32); rms = lambda x: float(np.sqrt((x ** 2).mean())) + 1e-6; o = o * (.11 / rms(o[:k])); m[:k] = o[:k] * np.interp(t[:k], [0, RIP - .02, RIP], [1, 1, 0])[:, None]; seg = n[:N - k].copy(); s = np.arange(len(seg)) / SR; w = 2 * SR
        lv = np.sqrt(np.convolve((seg ** 2).mean(1)[::441], np.ones(200) / 200, "same") + 1e-9); lv = np.interp(np.arange(len(seg)), np.arange(len(lv)) * 441, lv); want = np.interp(s, [0, 3, 14, len(seg) / SR], [.105, .115, .13, .15]); m[k:] = seg * np.clip(want / lv, .2, 4)[:, None]; out = out + m
    out = np.tanh(out * .95) ; wv = a.out[:-4] + "_a.wav"; from scipy.io import wavfile; wavfile.write(wv, SR, (np.clip(out, -1, 1) * 32000).astype(np.int16))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", wv, "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-14.5:TP=-1.2:LRA=11", "-ar", "44100", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.4f}", "-movflags", "+faststart", a.out], check=True); sys.exit()
import bpy, toon_look, cine_look
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; k = 0; caps = []
for who, tx in (l.rstrip("\n").split("|", 1) for l in open(a.lines)):
    tk = re.sub(r"\[[^\]]*\]", "", tx).split(); cur = []
    for j, w in enumerate(tk):
        cur.append((w, ws[k]["start"], ws[k]["end"])); k += 1; s = " ".join(x[0] for x in cur)
        if w[-1] in ".,!?" or len(cur) == 3 or len(s) > 11 or j == len(tk) - 1: caps.append([cur[0][1], cur[-1][2], s, "red" if s.isupper() and len(s) > 1 or who == "C" else "white"]); cur = []
assert k == len(ws), (k, len(ws))
for i, c in enumerate(caps): c[1] = min(caps[i + 1][0] if i + 1 < len(caps) else TOTAL, c[1] + .3)
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; FB = FB if os.path.exists(FB) else FB.replace("ExtraBold", "Bold")
CY = {"a_town": 1180 if not a.intro else 1640, "c_orig": 1130, "d_hus1": 1290, "f_town": 1120, "m3_top": 1290, "n_go": 1270, "g3_abox": 1560, "j_door": 420, "o_burst": 1480, "p_over": 1500, "m_grip": 330, "n_help": 330, "g3_me": 1560}
def cap(s, col, C={}, z=92, h=220):
    if (s, col, z) in C: return C[s, col, z]
    q = z; f = ImageFont.truetype(FB, q)
    while f.getlength(s) > 940: q -= 4; f = ImageFont.truetype(FB, q)
    im = Image.new("RGBA", (W, h)); ImageDraw.Draw(im).text((W / 2, h / 2 + 7), s, font=f, anchor="mm", fill=(0, 0, 0, 190), stroke_width=12, stroke_fill=(0, 0, 0, 190)); im = im.filter(ImageFilter.GaussianBlur(5)); ImageDraw.Draw(im).text((W / 2, h / 2), s, font=f, anchor="mm", fill=(255, 66, 54) if col == "red" else (255, 255, 255), stroke_width=8, stroke_fill=(16, 12, 14)); C[s, col, z] = im; return im
# the tear: one jagged line from top to bottom, a white torn paper edge on both halves
g = np.random.default_rng(12); yy = np.arange(H); edge = W / 2 + 60 * np.sin(yy / 260) + np.interp(yy, np.arange(0, H + 60, 46), g.uniform(-58, 58, len(np.arange(0, H + 60, 46)))) + np.interp(yy, np.arange(0, H + 20, 9), g.uniform(-9, 9, len(np.arange(0, H + 20, 9)))); lip = 20 + np.interp(yy, np.arange(0, H + 40, 23), g.uniform(-9, 22, len(np.arange(0, H + 40, 23)))); xx = np.arange(W)[None, :]
def halves(town):
    o = []
    for side in (-1, 1):
        d = (edge[:, None] - xx) * -side; rgb = np.asarray(town, np.float32).copy(); pap = (d < lip[:, None]) & (d >= 0); sh = 236 + 14 * np.sin(xx * .7 + yy[:, None] * .31); rgb[pap] = np.repeat(sh[:, :, None], 3, 2)[pap]; al = np.clip(d + .5, 0, 1); o.append(Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA"))
    return o
def tear(im, town, k):  # k 0 = whole picture, 1 = both halves gone
    L, R = halves_c or halves_set(town); s = max(0, k) ** 1.0 * 760; r = 9 * k
    for q, sd in ((L, -1), (R, 1)):
        z = q.rotate(sd * -r, Image.BICUBIC, center=(W / 2 + sd * W * .4, H * 1.0)); A = z.getchannel("A"); sh = Image.new("RGBA", (W, H)); sh.putalpha(A.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .5))); off = (int(sd * s), 0); k > .01 and im.paste(sh.convert("RGB"), (off[0], 14), sh.getchannel("A")); im.paste(z.convert("RGB"), off, A)
    return im
halves_c = None
def halves_set(town):
    global halves_c; halves_c = halves(town); return halves_c
gx = np.linspace(0, 1, W)[None, :, None].astype(np.float32); RED_, BLU = np.array([255, 30, 40], np.float32), np.array([40, 90, 255], np.float32)
def police(im, t):  # soft red from the left, blue from the right, one after the other (about .36 s each)
    s = min(1, max(0, (t - SI0) / 1.3)) * (.62 if t < GONE else .85); p = .5 + .5 * math.sin((t - SI0) * 2 * math.pi / .72); x = np.asarray(im, np.float32); l = .35 + .65 * x.mean(2, keepdims=True) / 255; add = RED_ * (1 - gx) ** 1.2 * p + BLU * gx ** 1.2 * (1 - p); wr, wb = p * (1 - gx) ** .8, (1 - p) * gx ** .8; tint = 1 + s * (wr * (np.array([1.25, .42, .46], np.float32) - 1) + wb * (np.array([.42, .62, 1.55], np.float32) - 1)); return Image.fromarray(np.clip(x * tint + add * l * s * .34, 0, 255).astype(np.uint8))
grab = lambda t: cine_look.grade(Image.frombytes("RGB", (W, H), subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", a.film, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout), "toon", 0).convert("RGB")
p, n = map(int, a.part.split("/")); f0, f1 = p * END // n, (p + 1) * END // n; INTRO = None
if a.intro:  # the opening is a finished shot from another video (already graded), torn away at the rip; its first frame closes the loop
    n_ = round(RIP * FPS) + 1; q = subprocess.run(["ffmpeg", "-v", "error", "-i", a.intro, "-frames:v", str(n_), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; INTRO = [Image.frombytes("RGB", (W, H), q[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(len(q) // (W * H * 3))]; last_town, first = INTRO[min(len(INTRO) - 1, math.ceil(RIP * FPS - 1e-6) - 1)], INTRO[0]
else: last_town = grab(RIP - .025); first = grab(0)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, f0 / FPS - .004):.4f}", "-i", a.film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", a.out], stdin=subprocess.PIPE); mode = None
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3); assert len(b) == W * H * 3, f"film ends early at {f}"; t = f / FPS; im = cine_look.grade(Image.frombytes("RGB", (W, H), b), "toon", f).convert("RGB"); shot = [s for s, u in ORDER if u <= t + 1e-6][-1]
    if INTRO and t < RIP: im = INTRO[min(f, len(INTRO) - 1)].copy()
    if t > SI0: im = police(im, t)
    if RIP <= t < RIP + .62:
        if mode != "o": halves_c = None; mode = "o"
        u = (t - RIP) / .62; im = tear(im, last_town, (.008 + .032 * (u / .16) if INTRO else .035 + .02 * math.sin(t * 90)) if u < .16 else .04 + .96 * ((u - .16) / .84) ** 1.7)
    if t > GONE + (.75 if ONE else .42) and t < CLOSE + .1:
        u = min(1, (t - GONE - (.75 if ONE else .42)) / .12)
        for s, y, z, c in ((a.card.split("|")[0], 560, 124, "red"), *((s_, 700 + 104 * i_, 84, "white") for i_, s_ in enumerate(a.card.split("|")[1:]))): q = cap(s, c, z=z); q = q.resize((round(W * (.7 + .3 * u)), round(220 * (.7 + .3 * u))), Image.LANCZOS) if u < 1 else q; im.paste(q, ((W - q.width) // 2, y - q.height // 2), q)
    if t >= CLOSE:
        if mode != "c": halves_c = None; mode = "c"
        im = tear(im, first, max(0, 1 - ((t - CLOSE) / (TOTAL - CLOSE - .03))) ** 1.6)
    for c in caps:
        if c[0] - .03 <= t < c[1] - .03: q = cap(c[2], c[3]); u = min(1, (t - c[0] + .03) / .09); s = .80 + .20 * u; r = q.resize((round(W * s), round(220 * s)), Image.LANCZOS) if s < 1 else q; im.paste(r, ((W - r.width) // 2, CY.get([s for s, u in ORDER if u <= c[0] + .06][-1], 1400) - r.height // 2), r); break
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); print("part", a.part, "done")
