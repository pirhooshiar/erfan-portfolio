#!/usr/bin/env python3
"""Chicken video, new ending (Dec 24): "Voting closes in 24 hours! The losing team becomes chickens for an entire week!" with a countdown board.
python3 shots/bvg_src/chicken_24h.py <settle dir> <out.mp4>   (keeps the first 671 frames of the approved cut, builds the rest)"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import assemble_bvg as A
from assemble_bvg import W, H, cap_img, place, build_audio
S, OUT = sys.argv[1:3]; V = S + "/v24"; FPS = 60; KEEP = 671; TEMPO = 1.12; run = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
old = [w for w in json.load(open(S + "/ch/h3_stt.json"))["words"] if w["type"] == "word"]; fit = [w for w in json.load(open(S + "/ch/h3_fit.json"))["words"] if w["type"] == "word"]; new = [w for w in json.load(open(V + "/n.json"))["words"] if w["type"] == "word"]
TEMPO = (old[-1]["start"] - old[0]["start"]) / (fit[-1]["start"] - fit[0]["start"]); lead = old[0]["start"] - fit[0]["start"] * TEMPO; iv = next(i for i, w in enumerate(new) if w["text"] == "Voting"); cn = (new[iv - 1]["end"] + new[iv]["start"]) / 2; ia = next(i for i, w in enumerate(old) if w["text"] == "And"); co = (old[ia - 1]["end"] + old[ia]["start"]) / 2
run("-i", S + "/ch/h3.mp3", "-i", V + "/n.mp3", "-filter_complex", f"[0]atrim={lead:.3f}:{co:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={co - lead - .012:.3f}:d=0.012[a];[1]atrim={cn:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,volume=-0.6dB[b];[a][b]concat=n=2:v=0:a=1,atempo={TEMPO:.5f},acompressor=threshold=-20dB:ratio=3:attack=4:release=80:makeup=2,alimiter=limit=0.92", "-ar", "44100", V + "/voice.wav")
ws = [(w["text"], (w["start"] - cn + co - lead) / TEMPO, (w["end"] - cn + co - lead) / TEMPO) for w in new[iv:]]; at = lambda x: next(w[1] for w in ws if w[0].lower().startswith(x)); print([(a, round(b, 2)) for a, b, _ in ws], "tempo", round(TEMPO, 3))
cuts = [("ch17_zero", KEEP), ("ch13_losers", round((at("the") - .02) * FPS)), ("ch14_chickens", round((at("chick") - .03) * FPS)), ("ch16_whole_week", round((at("an") - .06) * FPS)), ("ch18_feathers", round((at("so") - .03) * FPS))]; need = {"ch17_zero": 131, "ch13_losers": 56, "ch14_chickens": 42, "ch16_whole_week": 56, "ch18_feathers": 82}
cuts = [list(c) for c in cuts]
for i in range(3, 0, -1): cuts[i][1] = max(cuts[i][1], cuts[i + 1][1] - need[cuts[i][0]])  # no shot runs longer than it was rendered
end = min(cuts[-1][1] + need["ch18_feathers"], round((ws[-1][2] + .3) * FPS)); total = end / FPS; print(cuts, end)
GOLD, RED = (255, 210, 58), (255, 59, 59); KEY = {"24": GOLD, "HOURS": GOLD, "CLOSES": RED, "LOSING": RED, "CHICKENS": GOLD, "ENTIRE": GOLD, "WEEK": GOLD, "FEATHERS": GOLD}; PUNCH = {"24": .1, "CHICKENS": .12, "WEEK": .1, "FEATHERS": .1}; Y = {"ch17_zero": .80, "ch13_losers": .83, "ch14_chickens": .82, "ch16_whole_week": .84, "ch18_feathers": .84}
def board(t):  # one opaque neon board over the old score
    s = 2; w, h = 1052, 792; im = Image.new("RGBA", (w * s // 2, h * s // 2)); g = np.linspace(0, 1, w)[None, :, None] * np.ones((h, 1, 1)); c = (np.array([14, 26, 84]) * (1 - g) + np.array([92, 10, 62]) * g).astype("uint8"); im = Image.fromarray(c).convert("RGBA"); mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=255); gl = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(gl)
    f1, f2 = ImageFont.truetype(A.FONT, 88), ImageFont.truetype(A.FONT, 214); left = 24 * 3600 - t * 1.0; q = int(left); cs = f"{q // 3600:02d}:{q // 60 % 60:02d}:{q % 60:02d}"
    d.rounded_rectangle((9, 9, w - 10, h - 10), 26, outline=(150, 200, 255, 255), width=9); d.text((w / 2, 200), "VOTING CLOSES", font=f1, fill=(255, 255, 255, 255), anchor="mm"); d.line((90, 290, w - 90, 290), fill=(255, 210, 90, 255), width=6); x = w / 2 - 418 + 0
    for i, ch in enumerate(cs): xx = w / 2 + (sum(66 if k == ":" else 142 for k in cs[:i]) + (33 if ch == ":" else 71) - (6 * 142 + 2 * 66) / 2); d.text((xx, 505), ch, font=f2, fill=(255, 214, 92, 255), anchor="mm")
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22))); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(gl); im.putalpha(mk); return im
caps = [("".join(c for c in x if c.isalnum() or c == "'").upper(), a - .03, (min(ws[i + 1][1], max(b + .3, a + .35)) if i + 1 < len(ws) else total) - .03) for i, (x, a, b) in enumerate(ws)]
t_of = lambda i: fit[i]["start"]; sfx = [("click", .03, .9), ("chime", .05, .5), ("ting", t_of(3), .6), ("click", t_of(13) + .02, .9), ("ting", t_of(18), .45), ("chime", t_of(25), .5), ("click", t_of(28), .9), ("click", t_of(34), .9)] + [("ting", x, .2) for x in np.arange(t_of(39), t_of(44), .27)]
sfx += [("chime", KEEP / FPS, .5), ("click", at("24"), .8), ("click", at("24") + .32, .5), ("ting", at("chick"), .7), ("ting", at("week"), .6), ("chime", at("feather"), .5)]
build_audio(V + "/voice.wav", A.ROOT + "/../assets/music/private/numbers.mp3", total, sfx, V + "/a0.wav"); run("-i", V + "/a0.wav", "-i", A.ROOT + "/../assets/music/private/numbers.mp3", "-filter_complex", f"[0]volume=1.6dB,alimiter=limit=0.84:level=0[v];[1]atrim=0:{total},volume=0.44[m];[v][m]amix=2:duration=first:normalize=0,volume=0.92,alimiter=limit=0.94:level=0", V + "/a.wav")
rd = lambda p: subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-i", V + "/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
p = rd(S + "/chicken_h3.mp4"); [enc.stdin.write(p.stdout.read(W * H * 3)) for _ in range(KEEP)]; p.kill(); cache = {}
for i, (c, f0) in enumerate(cuts):
    f1 = cuts[i + 1][1] if i + 1 < len(cuts) else end; p = rd(f"{S}/p3/{c}.mp4")
    for f in range(f0, f1):
        b = p.stdout.read(W * H * 3); assert len(b) == W * H * 3, (c, f - f0); fr = Image.frombytes("RGB", (W, H), b).convert("RGBA"); t = f / FPS
        if c == "ch17_zero": u = (f - f0) / 131; place(fr, board(t - f0 / FPS), W / 2, 772 - 8 * u, scale=1 + .02 * u)
        z = max([1.0] + [1 + PUNCH[x] * math.exp(-(t - a) * 7) * min(1, (t - a) / .05) for x, a, _ in caps if x in PUNCH and 0 <= t - a < .6]) * (1.18 if c.startswith("ch16") else 1); cy = .56 if c.startswith("ch16") else .5
        if z > 1.001: cw, ch = W / z, H / z; y0 = min(max(0, cy * H - ch / 2), H - ch); fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, y0, (W + cw) / 2, y0 + ch))
        for x, a, e in caps:
            if a <= t < e:
                big = x in KEY; size = 164 if big else 126; m = cache.setdefault((x, size), cap_img(x, size, KEY.get(x, (255, 255, 255)))); g = t - a; place(fr, m, W / 2, Y[c] * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0)
        enc.stdin.write(fr.convert("RGB").tobytes())
    p.kill()
enc.stdin.close(); enc.wait(); print("OK", OUT, round(total, 2))
