#!/usr/bin/env python3
"""Boys vs Girls FINAL RESULTS (Dec 26): three rounds, scores are the real comment counts. All existing clips, new voice, boards and graphics.
python3 shots/bvg_src/results.py <settle dir> <work dir with voice.wav + v.json> <out.mp4> [--nomusic]"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assemble_bvg as A
from assemble_bvg import W, H, cap_img, place, build_audio
S, V, OUT = sys.argv[1:4]; MUSIC = "--nomusic" not in sys.argv; FPS = 60
def run(*c): subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
s = open(HERE + "/deleted.py").read(); exec(s[s.index("B = 40;"):s.index("def fx(")])  # delete(), pick()
ROUNDS = {"r1": (10, 0), "r2": (9, 5), "r3": (19, 4)}  # r1 boys-girls, r2 is said girls first (girls 9, boys 5), r3 boys-girls
SCRIPT = "The votes are in! Boys versus girls! And the losing team turns into chickens! Round one! Boys, 10! Girls... 0! ZERO! Girls, where were you?! Round two! Oh, now the girls woke up! 9 to 5! Girls win! We're tied! It all comes down to the last round. 19... to 4! BOYS WIN! Girls, you know the deal! 3, 2, 1... CHICKENS! Wait. They're not even mad. They're coming for us! RUN! So, rematch! And this time, the losers get DELETED! Boys, comment B! Girls, comment G! And hurry, because...".split()
seg = json.load(open(V + "/v.json"))["segments"]; assert len(seg) == len(SCRIPT), (len(seg), len(SCRIPT))
a = [w["start"] for w in seg]; b = [max(w["end"], x + .1) for w, x in zip(seg, a)]
total = round((b[-1] + .1) * FPS) / FPS; END = round(total * FPS)
# name, start s, clip, skip frames, slow factor, zoom, zoom centre x y, caption height
C = [("cold", 0, "p3/ch14_chickens", 6, 1, 1, .5, .5, .84), ("open", a[2] - 0, "p3/ch17_zero", 60, 1, 1, .5, .5, .80), ("vs", a[4] - 0.04, "del/faceoff", 0, 1, 1, .5, .5, .84), ("lose", a[7] - 0.02, "del/losing", 0, 1, 1, .5, .5, .83),
 ("flock", a[12] - 0.02, "p3/ch16_whole_week", 0, 1, 1.18, .5, .56, .84), ("flock2", a[12] + .7, "p3/ch14_chickens", 6, 1, 1, .5, .5, .84), ("t1", a[14] - 0.04, "p3/ch09_charge", 0, 1, 1, .5, .5, .82), ("r1", a[16] - 0.04, "p3/ch17_zero", 0, 1, 1, .5, .5, .80), ("mia", a[20] - 0.03, "grade/mia", 0, 1, 1, .5, .5, .84),
 ("cage", a[23] - .03, "noob/caught", 6, 1, 1, .5, .5, .84), ("t2", a[25] - 0.04, "noob/heist", 4, 1, 1, .5, .5, .84), ("woke", a[27] - 0.04, "p3/ch08_snatch", 0, 1, 1, .5, .5, .84), ("r2", a[33] - 0.05, "p3/ch17_zero", 62, 1, 1, .5, .5, .80), ("gwin", a[36] - 0.04, "p3/ch11_g", 24, 1, 1, .5, .5, .56),
 ("tied", a[38] - 0.04, "p3/ch12_like", 6, 1, 1, .5, .5, .60), ("last", a[40] - 0.04, "p3/ch17_zero", 8, 1, 1, .5, .5, .80), ("r3", a[48] - 0.12, "p3/ch17_zero", 36, 1, 1, .5, .5, .80), ("bwin", a[51] - 0.04, "p3/ch10_b", 14, 1, 1, .5, .5, .56), ("deal", a[53] - 0.04, "p3/ch04_sneak", 8, 1, 1, .5, .5, .84),
 ("three", a[58] - 0.05, "del/losing", 4, 1, 1.75, .92, .80, .83), ("boom", a[61] - 0.02, "p3/ch02_girl_chicken", 0, 1, 1, .5, .5, .84), ("wait", a[61] + .58, "noob/boys", 0, 1, 1, .5, .5, .86), ("mad", a[63] - 0.02, "p3/ch02_girl_chicken", 14, 2.9, 1.9, .20, .40, .84), ("come", a[67] - 0.04, "p3/ch16_whole_week", 0, 1.1, 1.25, .5, .56, .84),
 ("run", a[71] - 0.03, "p3/ch07_heist", 2, 1, 1, .5, .5, .84), ("re", a[72] - 0.04, "p3/ch18_feathers", 8, 1, 1, .5, .5, .84), ("this", a[74] - 0.03, "del/losing", 0, 1, 1, .5, .5, .83), ("del", a[80] - 0.03, "del/faceoff", 20, 1, 1, .5, .5, .84), ("bsay", a[81] - .04, "noob/boys", 0, 1, 1, .5, .5, .86), ("b", a[82] - .04, "p3/ch10_b", 0, 1.12, 1, .5, .5, .56), ("g", a[84] - 0.04, "p3/ch11_g", 0, 1, 1, .5, .5, .56), ("like", a[87] - 0.03, "p3/ch12_like", 0, 1.14, 1, .5, .5, .60)]
F0 = [round(c[1] * FPS) for c in C] + [END]; at = {c[0]: c[1] for c in C}
for k, c in enumerate(C):  # a shot longer than its clip starts earlier in the clip, then plays a little slower
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f"{S}/{c[2]}.mp4"], capture_output=True, text=True).stdout.strip() or 80); L = F0[k + 1] - F0[k] + 2; sk = max(0, min(c[3], n - L)); slow = max(c[4], L / (n - sk)); C[k] = c[:3] + (sk, slow) + c[5:]
    if slow > 1.15 and __name__ == "__main__": print("slow", c[0], round(slow, 2), "frames", L)
GOLD, RED, BLUE, PINK, GREEN = (255, 210, 58), (255, 59, 59), (82, 158, 255), (255, 96, 178), (61, 255, 122); WHITE = (255, 255, 255)
KEY = {"VOTES": GOLD, "LOSING": RED, "CHICKENS": GOLD, "ZERO": RED, "BOYS": BLUE, "GIRLS": PINK, "TIED": GOLD, "LAST": GOLD, "WIN": GOLD, "3": GOLD, "2": GOLD, "1": RED, "RUN": RED, "REMATCH": GOLD, "DELETED": RED, "B": BLUE, "G": PINK, "HURRY": RED, "ROUND": GOLD, "ONE": GOLD, "TWO": GOLD, "MAD": RED, "19": BLUE, "10": BLUE}
PUNCH = {"CHICKENS": .13, "ZERO": .12, "WIN": .12, "3": .06, "2": .08, "1": .1, "RUN": .12, "DELETED": .12, "TIED": .08, "19": .12}
clean = lambda x: "".join(c for c in x if c.isalnum() or c == "'").upper()
caps = [(clean(x), max(0, a[i] - .03), (min(a[i + 1], max(b[i] + .3, a[i] + .35)) if i + 1 < len(a) else total + .03) - .03) for i, x in enumerate(SCRIPT)]
FN = lambda z: ImageFont.truetype(A.FONT, z)
def board(l, r, pl=1., pr=1., win=None, title="BOYS|GIRLS", dots=(0, 0)):  # neon board that covers the rendered zeros; two halves, big scores, round stars
    w, h = 1052, 792; g = np.zeros((h, w, 3), "uint8"); g[:, :w // 2] = (8, 18, 78) if win != "R" else (6, 10, 40); g[:, w // 2:] = (88, 8, 58) if win != "L" else (40, 6, 28)
    im = Image.fromarray(g).convert("RGBA"); gl = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(gl); cb, cg = (150, 205, 255, 255), (255, 176, 220, 255)
    d.rounded_rectangle((9, 9, w // 2 - 8, h - 10), 26, outline=GOLD + (255,) if win == "L" else cb, width=9); d.rounded_rectangle((w // 2 + 8, 9, w - 10, h - 10), 26, outline=GOLD + (255,) if win == "R" else cg, width=9)
    for x, n, col, v, p, k in ((w * .25, "BOYS", cb, l, pl, dots[0]), (w * .75, "GIRLS", cg, r, pr, dots[1])):
        d.text((x, 100), n, font=FN(100), fill=(255, 255, 255, 255), anchor="mm"); d.line((x - 215, 180, x + 215, 180), fill=col, width=6); d.text((x, 420), str(v), font=FN(int(340 * p)), fill=col, anchor="mm")
        for j in range(2): q = x - 55 + 110 * j; d.ellipse((q - 27, 690 - 27, q + 27, 690 + 27), outline=col, width=6, fill=GOLD + (255,) if j < k else None)
    for r_ in (22, 8): im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(r_)))
    im.alpha_composite(gl); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=255); im.putalpha(m); return im
def tag(txt, size, col, rot=0):
    f = FN(size); l, t, r, bb = f.getbbox(txt, anchor="lt"); w, h = r - l + int(size * .6), bb - t + int(size * .55); P = 70; im = Image.new("RGBA", (w + 2 * P, h + 2 * P)); d = ImageDraw.Draw(im); d.rounded_rectangle((P, P, P + w, P + h), int(size * .18), fill=(14, 8, 34, 240), outline=col + (255,), width=max(8, size // 14)); d.text((P + w / 2, P + h / 2), txt, font=f, fill=col + (255,), anchor="mm"); g = im.filter(ImageFilter.GaussianBlur(20)); g.alpha_composite(im); return g.rotate(rot, expand=True, resample=Image.BICUBIC)
pop = lambda g: 0 if g < 0 else (1.5 - .5 * min(1, g / .1)) + .05 * math.sin(min(1, g / .3) * math.pi)
bump = lambda g: 1 if g < 0 else 1 + .32 * math.exp(-g * 9)
roll = lambda t, k: [7, 12, 3, 18, 9, 14, 5, 16][(int(t / .1) * 3 + k) % 8]
def score(c, t):
    if c in ("open", "last"): return dict(l="?", r="?", pl=1 + .05 * math.sin(t * 9), pr=1 + .05 * math.sin(t * 9 + 3), dots=(1, 1) if c == "last" else (0, 0))
    if c == "r1": return dict(l=min(10, int(10 * min(1, (t - at["r1"]) / (a[17] + .05 - at["r1"])))), r="?" if t < a[19] else 0, pl=bump(t - a[17] - .05), pr=bump(t - a[19]), win="L" if t > a[19] else None, dots=(1, 0) if t > a[19] else (0, 0))
    if c == "r2": return dict(r=9 if t >= a[33] else roll(t, 0), l=5 if t >= a[35] else "?", pr=bump(t - a[33]), pl=bump(t - a[35]), win="R" if t > a[35] else None, dots=(1, 1) if t > a[35] else (1, 0))
    if c == "r3": return dict(l=19 if t >= a[48] + .1 else roll(t, 1), r=4 if t >= a[50] else "?", pl=bump(t - a[48] - .1), pr=bump(t - a[50]), win="L" if t > a[50] else None, dots=(2, 1) if t > a[50] else (1, 1))
def shot(k):
    c, _, clip, sk, slow, zm, zx, zy, Y = C[k]; f0, f1 = F0[k], F0[k + 1]; out = f"{V}/part{k:02d}.mp4"; cache = {}
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{S}/{clip}.mp4", "-vf", f"trim=start_frame={sk},setpts=(PTS-STARTPTS)*{slow}" + (f",minterpolate=fps=60:mi_mode=blend" if slow > 1 else ""), "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); last = None; held = 0
    for f in range(f0, f1):
        buf = p.stdout.read(W * H * 3)
        if len(buf) != W * H * 3: buf = last; held += 1
        last = buf; t = f / FPS; x = np.frombuffer(buf, "uint8").reshape(H, W, 3); u = (t - at[c])
        if c in ("lose", "this"): x = pick(x, "LR"[int(u / .28) % 2])
        if c == "del": x = delete(x, "L", (t - a[80] + .02) / .5)
        fr = Image.fromarray(x).convert("RGBA"); sc = score(c, t)
        z = zm * (1 + (.5 * (f - f0) / (f1 - f0) if c == "come" else .10 * (f - f0) / (f1 - f0) if c in ("last", "mad") else 0)) * max([1.0] + [1 + PUNCH[w] * math.exp(-(t - q) * 7) * min(1, (t - q) / .05) for w, q, _ in caps if w in PUNCH and 0 <= t - q < .6])
        if sc: place(fr, board(**sc), W / 2, 772 - 8 * (sk + f - f0) / 131, scale=1 + .02 * (sk + f - f0) / 131)
        if z > 1.001: cw, ch = W / z, H / z; x0 = min(max(0, zx * W - cw / 2), W - cw); y0 = min(max(0, zy * H - ch / 2), H - ch); fr = fr.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
        for nm, txt, size, col, t0, y, rot in (("t1", "ROUND 1", 190, GOLD, at["t1"], .24, 0), ("t2", "ROUND 2", 190, GOLD, at["t2"] - .3, .20, 0), ("last", "ROUND 3", 130, GOLD, a[46], .10, 0), ("cage", "0 VOTES", 170, RED, at["cage"], .24, 7), ("tied", "1 - 1", 230, GOLD, a[39] - .05, .20, 0)):
            if c == nm and t >= t0: place(fr, cache.setdefault(nm, tag(txt, size, col, rot)), W / 2, y * H, scale=pop(t - t0))
        for w, q, e in caps:
            if q <= t < e and not (sc and w in ("10", "0", "19", "4", "9", "5", "TO")) and c not in ("t1", "t2") and w != "TWO":
                big = w in KEY and not (w in ("ONE", "TWO")); size = 260 if c == "three" else 164 if big else 126; m = cache.setdefault((w, size), cap_img(w, size, KEY[w] if big else WHITE)); g = t - q; place(fr, m, W / 2, Y * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0)
        enc.stdin.write(fr.convert("RGB").tobytes())
    p.kill(); enc.stdin.close(); enc.wait(); return c, f0, f1, "HELD %d" % held if held else ""
if __name__ == "__main__":
    os.makedirs(S + "/grade", exist_ok=True); run("-i", S + "/got/settle/sa15_loser_mia.mp4", "-vf", "minterpolate=fps=60:mi_mode=blend,eq=saturation=1.55:contrast=1.14:brightness=0.02,format=yuv420p", "-crf", "12", S + "/grade/mia.mp4")
    X = lambda i: a[i]; sfx = [("chime", 0, .8), ("click", .55, .8)] + [("click", x, .45) for x in np.arange(at["lose"], at["flock"] - .1, .28)] + [("chime", X(13), .6), ("whoosh", at["t1"], .6), ("thud", at["t1"] + .08, .6)] + [("ting", x, .25) for x in np.arange(at["r1"], X(17), .09)] + [("chime", X(17), .6), ("thud", X(19), .8), ("thud", X(20), .9), ("boing", at["mia"], .5), ("click", at["cage"], .9), ("whoosh", at["t2"], .6), ("thud", at["t2"] + .08, .6), ("ting", at["woke"], .6), ("chime", X(33), .6), ("click", X(35), .8), ("chime", at["gwin"], .8), ("thud", X(39), .7), ("whoosh", at["last"], .5)]
    sfx += [("click", x, .35 + .1 * j) for j, x in enumerate(np.arange(at["last"] + .2, at["r3"] - .1, .38))] + [("chime", X(48) + .1, .9), ("thud", X(48) + .1, .8), ("click", X(50), .8), ("chime", at["bwin"], .9), ("ting", X(52), .6), ("boing", at["deal"], .4), ("click", X(58), .9), ("click", X(59), .9), ("click", X(60), 1), ("pop", at["boom"], 1), ("chime", at["boom"], .8), ("boing", at["mad"], .5)] + [("thud", x, .6) for x in np.arange(at["come"], at["run"], .2)] + [("whoosh", at["run"], .9), ("chime", X(73), .6)] + [("click", x, .45) for x in np.arange(at["this"], at["del"] - .1, .28)] + [("chime", X(80), .7), ("thud", X(80), .8), ("click", X(83), .9), ("click", X(86), .9)] + [("ting", x, .2) for x in np.arange(at["like"], total - .1, .27)]
    M = A.ROOT + "/../assets/music/private/numbers.mp3"; build_audio(V + "/voice.wav", None, total, sfx, V + "/a0.wav")
    if MUSIC: run("-i", V + "/a0.wav", "-i", M, "-filter_complex", f"[0]volume=1.6dB,alimiter=limit=0.84:level=0[v];[1]atrim=0:{total},volume=0.50[m];[v][m]amix=2:duration=first:normalize=0,volume=0.92,alimiter=limit=0.94:level=0", V + "/a.wav")
    else: run("-i", V + "/a0.wav", "-af", "volume=1.6dB,alimiter=limit=0.9:level=0", V + "/a.wav")
    if MUSIC or not os.path.exists(V + "/part00.mp4"):
        with Pool(3) as P: [print(*r) for r in P.imap(shot, range(len(C)), 1)]
    open(V + "/l.txt", "w").write("".join(f"file part{k:02d}.mp4\n" for k in range(len(C)))); run("-f", "concat", "-safe", "0", "-i", V + "/l.txt", "-i", V + "/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT); print("OK", OUT, total)
