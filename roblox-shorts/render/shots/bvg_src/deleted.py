#!/usr/bin/env python3
"""Boys vs Girls "One team is getting DELETED!" (Dec 24): new first line and ending, the battle in the middle is the approved cut.
python3 shots/bvg_src/deleted.py <settle dir> <out.mp4>"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "chicken_24h.py")).read(); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as A
from assemble_bvg import W, H, cap_img, place, build_audio
from PIL import ImageDraw, ImageFilter, ImageFont
S, OUT = sys.argv[1:3]; V = S + "/del"; FPS = 60; M0, M1 = 89, 671; run = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
exec(src[src.index("def board(t)"):src.index("caps = [")])
ld = lambda p: [w for w in json.load(open(p))["words"] if w["type"] == "word"]; old, fit, new = ld(S + "/ch/h3_stt.json"), ld(S + "/ch/h3_fit.json"), ld(V + "/n.json")
TEMPO = (old[-1]["start"] - old[0]["start"]) / (fit[-1]["start"] - fit[0]["start"]); lead = old[0]["start"] - fit[0]["start"] * TEMPO
ib = next(i for i, w in enumerate(new) if w["text"] == "Boys"); iv = next(i for i, w in enumerate(new) if w["text"] == "Voting"); ia = next(i for i, w in enumerate(old) if w["text"] == "And"); co = (old[ia - 1]["end"] + old[ia]["start"]) / 2; mid = lambda a, b: (a["end"] + b["start"]) / 2
h0, h1 = new[0]["start"] - .06, mid(new[ib - 1], new[ib]); HK = round((h1 - h0) / TEMPO * FPS); h1 = h0 + HK / FPS * TEMPO; b0 = lead + M0 / FPS * TEMPO; b1 = lead + M1 / FPS * TEMPO; cn = mid(new[iv - 1], new[iv])
seg = lambda i, a, b, l, g: f"[{i}]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,volume={g}dB,afade=t=in:d=0.01,afade=t=out:st={b - a - .01:.4f}:d=0.01[{l}]"
end_v = new[-1]["end"] + .3; b1 = min(b1, co + .12) if co < b1 else b1; E0 = (b1 - b0) / TEMPO + HK / FPS
run("-i", V + "/n.mp3", "-i", S + "/ch/h3.mp3", "-filter_complex", seg("0", h0, h1, "a", -.7).replace("[0]", "[0]asplit[n1][n2];[n1]", 1) + ";" + seg(1, b0, b1, "b", 0) + ";" + seg("n2", cn, end_v, "c", -.7) + f";[a][b][c]concat=n=3:v=0:a=1,atempo={TEMPO:.5f},acompressor=threshold=-20dB:ratio=3:attack=4:release=80:makeup=2,alimiter=limit=0.92", "-ar", "44100", V + "/voice.wav")
sh = (HK - M0) / FPS; KEEP = HK + M1 - M0
hw = [(w["text"], (w["start"] - h0) / TEMPO, (w["end"] - h0) / TEMPO) for w in new[:ib]]; ew = [(w["text"], (w["start"] - cn) / TEMPO + E0, (w["end"] - cn) / TEMPO + E0) for w in new[iv:]]
at = lambda x, L=ew: next(w[1] for w in L if w[0].lower().startswith(x)); print("tempo", round(TEMPO, 3), "hook", HK, "middle ends", KEEP, "end voice", round(E0, 2), [(a, round(b, 2)) for a, b, _ in hw + ew])
cuts = [["hook", 0, "p3/ch17_zero", 54], ["mid", HK, None, 0], ["count", KEEP, "p3/ch17_zero", 0], ["losing", round((at("the") - .02) * FPS), "del/losing", 0], ["who", round((at("so") - .05) * FPS), "del/faceoff", 0]]
d2 = at("deleted"); dl = [w[1] for w in ew if w[0].lower().startswith("deleted")][1]; end = round((ew[-1][2] + .22) * FPS); total = end / FPS; print(cuts, end)
GOLD, RED = (255, 210, 58), (255, 59, 59); KEY = {"24": GOLD, "HOURS": GOLD, "CLOSES": RED, "LOSING": RED, "DELETED": RED, "TEAM": GOLD}; PUNCH = {"24": .1, "DELETED": .12}; Y = {"hook": .80, "count": .80, "losing": .83, "who": .84}
clean = lambda x: "".join(c for c in x if c.isalnum() or c == "'").upper()
caps = []
for L, last in ((hw, HK / FPS), (ew, total)): caps += [(clean(x), max(0, a - .03), (min(L[i + 1][1], max(b + .3, a + .35)) if i + 1 < len(L) else last + .03) - .03) for i, (x, a, b) in enumerate(L)]
caps[0] = (caps[0][0], 0.0, caps[0][2])
# ---- deleting: a half of the picture breaks into blocks that turn red, float up and leave an empty grid
B = 40; nx, ny = W // B, H // B; r = np.random.default_rng(4); TH = (1 - (np.arange(ny)[:, None] + .5) / ny) * .62 + r.random((ny, nx)) * .38; DR = r.random((ny, nx))
yy, xx = np.mgrid[0:H, 0:W]; VOID = np.zeros((H, W, 3), "uint8"); VOID[:] = (10, 6, 16); VOID[((xx // B + yy // B) % 2) == 0] = (17, 11, 26); VOID[(xx % B < 2) | (yy % B < 2)] = (74, 14, 34)
def delete(a, side, p):
    if p <= 0: return a
    o = a.copy(); c0, c1 = (0, nx // 2) if side == "L" else ((nx + 1) // 2, nx); fly = []; mx = W // 2
    for j in range(ny):
        for i in range(c0 if side == "L" else nx // 2, (nx + 1) // 2 if side == "L" else c1):
            q = (p * 1.35 - TH[j, i]) / .3; x0, x1 = i * B, (i + 1) * B; x0, x1 = (x0, min(x1, mx)) if side == "L" else (max(x0, mx), x1)
            if q <= 0 or x1 <= x0: continue
            y0 = j * B; bl = a[y0:y0 + B, x0:x1]; o[y0:y0 + B, x0:x1] = VOID[y0:y0 + B, x0:x1]
            if q < 1: fly.append((q, x0, x1, y0, i, j, bl))
    for q, x0, x1, y0, i, j, bl in fly:
        k = 1 - q; s = max(2, int(B * k)); yq = int(y0 - 150 * q * q * (.4 + DR[j, i])); xq = x0 + (B - s) // 2 + int(24 * q * (DR[j, i] - .5)); lo, hi = (0, mx) if side == "L" else (mx, W); ya, xa, xb = max(0, yq), max(lo, xq), min(hi, xq + min(s, x1 - x0)); m = bl[:s, :max(0, xb - xa)].astype(float); g = min(1, q * 2.2); m = m * (1 - g) + np.array([255, 60, 78]) * g
        if yq >= 0 and m.shape[1] and yq + m.shape[0] <= H: o[yq:yq + m.shape[0], xa:xa + m.shape[1]] = m.astype("uint8")
    return o
def pick(a, side):  # red "selected" frame on one team, the other one dimmed
    o = a.astype(float); L, R = (slice(0, W // 2), slice(W // 2, W)); s, n = (L, R) if side == "L" else (R, L); o[:, n] *= .5; x0 = 0 if side == "L" else W // 2; e = 14; red = np.array([255, 40, 60])
    o[:, x0:x0 + e] = red; o[:, x0 + W // 2 - e:x0 + W // 2] = red; o[:e, s] = red; o[-e:, s] = red; return o.astype("uint8")
def fx(c, a, t):
    if c == "hook":
        d = at("deleted", hw)
        if t < d - .02: return pick(a, "LR"[int(t / .26) % 2])
        return delete(a, "L", (t - d + .02) / .42)
    if c == "losing":
        t0 = at("the")
        return pick(a, "LR"[int((t - t0) / .26) % 2]) if t < d2 - .02 else delete(a, "R", (t - d2 + .02) / .42)
    if c == "who": return a if t < at("who") - .02 else pick(a, "LR"[int((t - at("who")) / .26) % 2])
    return a
t_of = lambda i: fit[i]["start"] + sh; sfx = [("click", x, .5) for x in np.arange(.02, at("deleted", hw) - .05, .26)] + [("chime", at("deleted", hw), .7), ("click", at("deleted", hw), .9), ("click", t_of(13) + .02, .9), ("ting", t_of(18), .45), ("chime", t_of(25), .5), ("click", t_of(28), .9), ("click", t_of(34), .9)] + [("ting", x, .2) for x in np.arange(t_of(39), t_of(44), .27)]
sfx += [("chime", KEEP / FPS, .5), ("click", at("24"), .8), ("click", at("24") + .32, .5), ("chime", d2, .7), ("click", d2, .9)] + [("click", x, .45) for x in np.arange(at("who"), dl + .3, .26)] + [("ting", dl, .6)]
M = A.ROOT + "/../assets/music/private/numbers.mp3"; build_audio(V + "/voice.wav", M, total, sfx, V + "/a0.wav"); run("-i", V + "/a0.wav", "-i", M, "-filter_complex", f"[0]volume=1.6dB,alimiter=limit=0.84:level=0[v];[1]atrim=0:{total},volume=0.44[m];[v][m]amix=2:duration=first:normalize=0,volume=0.92,alimiter=limit=0.94:level=0", V + "/a.wav")
rd = lambda p, n=0: subprocess.Popen(["ffmpeg", "-v", "error", "-i", p] + (["-vf", f"trim=start_frame={n},setpts=PTS-STARTPTS"] if n else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-i", V + "/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE); cache = {}
for i, (c, f0, clip, sk) in enumerate(cuts):
    f1 = cuts[i + 1][1] if i + 1 < len(cuts) else end; p = rd(f"{S}/{clip}.mp4" if clip else S + "/chicken_h3.mp4", sk if clip else M0)
    for f in range(f0, f1):
        b = p.stdout.read(W * H * 3); assert len(b) == W * H * 3, (c, f - f0, f1 - f0)
        if c == "mid": enc.stdin.write(b); continue
        t = f / FPS; fr = Image.frombytes("RGB", (W, H), b)
        if c == "count": u = (f - f0) / 131; fr = fr.convert("RGBA"); place(fr, board(t - f0 / FPS), W / 2, 772 - 8 * u, scale=1 + .02 * u)
        else: fr = Image.fromarray(fx(c, np.asarray(fr), t)).convert("RGBA")
        z = max([1.0] + [1 + PUNCH[x] * math.exp(-(t - a) * 7) * min(1, (t - a) / .05) for x, a, _ in caps if x in PUNCH and 0 <= t - a < .6])
        if z > 1.001: cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        for x, a, e in caps:
            if a <= t < e:
                big = x in KEY; size = 164 if big else 126; m = cache.setdefault((x, size), cap_img(x, size, KEY.get(x, (255, 255, 255)))); g = t - a; place(fr, m, W / 2, Y[c] * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0)
        enc.stdin.write(fr.convert("RGB").tobytes())
    p.kill()
enc.stdin.close(); enc.wait(); print("OK", OUT, round(total, 2))
