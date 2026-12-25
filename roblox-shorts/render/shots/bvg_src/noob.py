#!/usr/bin/env python3
"""Boys vs Girls "One team is getting DELETED!" + noob / rage quit trash talk (Dec 24). All existing clips, new voice and graphics.
python3 shots/bvg_src/noob.py <settle dir> <out.mp4>"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assemble_bvg as A
from assemble_bvg import W, H, cap_img, place, build_audio
S, OUT = sys.argv[1:3]; V = S + "/noob"; FPS = 60; TEMPO = 1.12; run = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
s1 = open(HERE + "/chicken_24h.py").read(); exec(s1[s1.index("def board(t)"):s1.index("caps = [")])
s2 = open(HERE + "/deleted.py").read(); exec(s2[s2.index("B = 40;"):s2.index("def fx(")])
new = [w for w in json.load(open(V + "/n.json"))["words"] if w["type"] == "word"]; h0 = new[0]["start"] - .06
OFF = .45  # cold open: frame 1 is the climax (a face getting deleted) before the voice starts
ws = [(w["text"], (w["start"] - h0) / TEMPO + OFF, (w["end"] - h0) / TEMPO + OFF) for w in new]; total = round((ws[-1][2] + .25) * FPS) / FPS; END = round(total * FPS); T = lambda i: ws[i][1]
ix = lambda x, n=0: [i for i, w in enumerate(ws) if w[0].lower().strip(".,?!") == x][n]
D1, D2, NB, RQ, WHO, LOS = T(ix("deleted")), T(ix("deleted", 1)), T(ix("noobs")), T(ix("rage")), T(ix("who's")), T(ix("losing") - 1); F = lambda t, e=.03: round((t - e) * FPS)
cuts = [("cold", 0, "del/faceoff", 0), ("hook", F(OFF), "p3/ch17_zero", 45), ("boys", F(T(ix("boys"))), "p3/ch03_boys_say", 0), ("sneak", F(T(ix("girls"))), "p3/ch04_sneak", 8), ("caught", F(T(ix("girls", 1))) - 70, "p3/ch05_caught", 0), ("heist", F(T(ix("girls", 1))) - 40, "p3/ch07_heist", 0), ("girls", F(T(ix("girls", 1))), "noob/girls", 0), ("kai", F(T(ix("boys", 1))), "noob/kai", 0), ("laugh", F(T(ix("after"))), "p3/ch08_snatch", 20), ("lying", F(T(ix("somebody's"))), "p3/ch09_charge", 0), ("b", F(T(ix("comment"))), "p3/ch10_b", 0), ("g", F(T(ix("comment", 1))), "p3/ch11_g", 0), ("like", F(T(ix("every"))) + 3, "p3/ch12_like", 0), ("count", F(T(ix("voting"))) - 2, "p3/ch17_zero", 0), ("losing", F(LOS), "del/losing", 0), ("who", F(T(ix("so"))), "del/faceoff", 0)]
GOLD, RED, BLUE, PINK, GREEN = (255, 210, 58), (255, 59, 59), (82, 158, 255), (255, 96, 178), (61, 255, 122)
KEY = {"24": GOLD, "HOURS": GOLD, "CLOSES": RED, "LOSING": RED, "DELETED": RED, "TEAM": GOLD, "NOOBS": RED, "NOOB": RED, "RAGE": RED, "QUIT": RED, "ONE": GOLD, "DEATH": RED, "LYING": GOLD, "BOYS": BLUE, "GIRLS": PINK, "B": BLUE, "G": PINK, "LIKE": GREEN, "VOTE": GREEN, "ROBLOX": GOLD}
PUNCH = {"24": .1, "DELETED": .12, "NOOBS": .12, "NOOB": .12, "QUIT": .1, "LYING": .1, "DEATH": .08}; Y = {"cold": .84, "hook": .80, "count": .80, "losing": .83, "who": .84, "boys": .73, "girls": .86, "b": .56, "g": .56, "like": .60, "kai": .84, "heist": .82, "laugh": .84, "lying": .80, "caught": .84, "sneak": .84}
clean = lambda x: "".join(c for c in x if c.isalnum() or c == "'").upper()
caps = [(clean(x), max(0, a - .03), (min(ws[i + 1][1], max(b + .3, a + .35)) if i + 1 < len(ws) else total + .03) - .03) for i, (x, a, b) in enumerate(ws)]
def stamp(txt, size, rot):  # red rubber-stamp / neon tag
    f = ImageFont.truetype(A.FONT, size); l, t, r, b = f.getbbox(txt, anchor="lt"); w, h = r - l + int(size * .5), b - t + int(size * .5); P = 70; im = Image.new("RGBA", (w + 2 * P, h + 2 * P)); d = ImageDraw.Draw(im); d.rounded_rectangle((P, P, P + w, P + h), int(size * .16), fill=(40, 0, 10, 235), outline=(255, 48, 66, 255), width=max(8, size // 14)); d.text((P + w / 2, P + h / 2), txt, font=f, fill=(255, 62, 78, 255), anchor="mm"); g = im.filter(ImageFilter.GaussianBlur(20)); g.alpha_composite(im); return g.rotate(rot, expand=True, resample=Image.BICUBIC)
def dialog():
    w, h = 940, 600; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(A.FONT, s); d.rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=(24, 22, 38, 255), outline=(255, 60, 78, 255), width=8); d.text((w / 2, 110), "DISCONNECTED", font=f(98), fill=(255, 72, 88, 255), anchor="mm"); d.line((70, 195, w - 70, 195), fill=(90, 84, 120, 255), width=5); d.text((w / 2, 270), "This player rage quit", font=f(66), fill=(255, 255, 255, 255), anchor="mm"); d.text((w / 2, 355), "after 1 death", font=f(66), fill=(255, 210, 58, 255), anchor="mm"); d.rounded_rectangle((w / 2 - 210, 432, w / 2 + 210, 546), 26, fill=(255, 60, 78, 255)); d.text((w / 2, 489), "SKILL ISSUE", font=f(58), fill=(255, 255, 255, 255), anchor="mm"); return im
pop = lambda g: (1.5 - .5 * min(1, g / .1)) + .05 * math.sin(min(1, g / .3) * math.pi)
def shot(k):
    c, f0, clip, sk = cuts[k]; f1 = cuts[k + 1][1] if k + 1 < len(cuts) else END; out = f"{V}/part{k:02d}.mp4"; cache = {}; ST = stamp("NOOB", 250, 9); Q = stamp("NOOB?", 120, 0); DG = dialog()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{S}/{clip}.mp4"] + (["-vf", f"trim=start_frame={sk},setpts=PTS-STARTPTS"] if sk else []) + ["-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        b = p.stdout.read(W * H * 3); assert len(b) == W * H * 3, ("clip too short", c, f - f0, f1 - f0); t = f / FPS; a = np.frombuffer(b, "uint8").reshape(H, W, 3); side = None
        if c == "cold": a = delete(a, "R", .25 + .65 * t / OFF)
        if c == "hook": a = pick(a, "LR"[int(t / .26) % 2]) if t < D1 - .02 else delete(a, "L", (t - D1 + .02) / .42)
        if c == "losing": a = pick(a, "LR"[int((t - LOS) / .26) % 2]) if t < D2 - .02 else delete(a, "R", (t - D2 + .02) / .42)
        if c == "who" and t >= WHO - .02: side = "LR"[int((t - WHO + .02) / .26) % 2]; a = pick(a, side)
        fr = Image.fromarray(a).convert("RGBA")
        if c == "cold": m = cache.setdefault(("DELETED", 164), cap_img("DELETED", 164, KEY["DELETED"])); place(fr, m, W / 2, Y[c] * H, scale=min(1.3, 1 + .3 * max(0, 1 - t / .09)))
        if c == "count": u = (f - f0) / 131; place(fr, board(t - f0 / FPS), W / 2, 772 - 8 * u, scale=1 + .02 * u)
        if c in ("sneak", "caught") and t >= NB - .02: place(fr, ST, W / 2, .27 * H, scale=pop(t - NB + .02))
        if c == "kai" and t >= RQ - .02:
            g = t - RQ + .02; m = min(1, g / .08); x = np.asarray(fr.convert("RGB")).astype(float); gr = x.mean(2, keepdims=True); fr = Image.fromarray(((x * (1 - m) + gr * m) * (1 - .45 * m)).astype("uint8")).filter(ImageFilter.GaussianBlur(10 * m)).convert("RGBA"); place(fr, DG, W / 2, .44 * H, scale=min(1.04, .7 + .34 * min(1, g / .07)) - .04 * min(1, max(0, g - .07) / .08))
        if side: place(fr, Q, W * (.25 if side == "L" else .75), .47 * H)
        z = max([1.0] + [1 + PUNCH[x] * math.exp(-(t - q) * 7) * min(1, (t - q) / .05) for x, q, _ in caps if x in PUNCH and 0 <= t - q < .6])
        if z > 1.001: cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        for x, q, e in caps:
            if q <= t < e:
                big = x in KEY and not (x == "ONE" and t < OFF + 1); size = 164 if big else 126; m = cache.setdefault((x, size), cap_img(x, size, KEY[x] if big else (255, 255, 255))); g = t - q; place(fr, m, W / 2, Y[c] * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0)
        enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); p.wait(); return c, f0, f1
if __name__ == "__main__":
    print("total", total, [(c, a) for c, a, *_ in cuts])
    run("-i", V + "/n.mp3", "-af", f"atrim=start={h0:.4f},asetpts=PTS-STARTPTS,volume=-0.7dB,atempo={TEMPO},acompressor=threshold=-20dB:ratio=3:attack=4:release=80:makeup=2,alimiter=limit=0.92,adelay={int(OFF * 1000)}:all=1", "-ar", "44100", V + "/voice.wav")
    C = {c: a / FPS for c, a, *_ in cuts}; sfx = [("chime", 0.0, .8), ("click", 0.0, .9)] + [("click", x, .5) for x in np.arange(OFF + .02, D1 - .05, .26)] + [("chime", D1, .7), ("click", D1, .9), ("click", NB, .9), ("chime", NB, .4), ("click", RQ, .9), ("ting", RQ + .05, .6), ("chime", C["lying"], .5), ("click", T(ix("b")), .9), ("click", T(ix("g")), .9)] + [("ting", x, .2) for x in np.arange(C["like"] + .05, C["count"] - .1, .27)] + [("chime", C["count"], .5), ("click", T(ix("24")), .8), ("click", T(ix("24")) + .32, .5), ("chime", D2, .7), ("click", D2, .9)] + [("click", x, .45) for x in np.arange(WHO, total - .1, .26)] + [("ting", T(ix("noob")), .6)]
    M = A.ROOT + "/../assets/music/private/numbers.mp3"; build_audio(V + "/voice.wav", M, total, sfx, V + "/a0.wav"); run("-i", V + "/a0.wav", "-i", M, "-filter_complex", f"[0]volume=1.6dB,alimiter=limit=0.84:level=0[v];[1]atrim=0:{total},volume=0.44[m];[v][m]amix=2:duration=first:normalize=0,volume=0.92,alimiter=limit=0.94:level=0", V + "/a.wav")
    with Pool(3) as P: [print(*r) for r in P.imap(shot, range(len(cuts)), 1)]
    open(V + "/l.txt", "w").write("".join(f"file part{k:02d}.mp4\n" for k in range(len(cuts)))); run("-f", "concat", "-safe", "0", "-i", V + "/l.txt", "-i", V + "/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT); print("OK", OUT)
