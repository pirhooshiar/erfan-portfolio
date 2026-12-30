#!/usr/bin/env python3
"""Captions + sound for One Day Off (the \"I quit\" story): assemble_quit.py --film film.mp4 --voice v.mp3 --words w.json --music numbers.mp3 --out x.mp4 [--part k/n] (parts have no sound; join them, then --mux joined.mp4; without --music = the TikTok version; --shots quit2_shots.py --musicend 6.5 = the beep version, where he stops the music). Same system as assemble_hero1.py: one word at a time, never over a mouth or eyes; Y moves the band per shot."""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_bvg as AB
from assemble_bvg import build_audio, cap_img, place
GOLD, WHITE, ICE, RED = (255, 210, 58), (255, 255, 255), (150, 235, 255), (255, 96, 84)
KEY = {k: GOLD for k in "WORLD CAMERA 34 MORTGAGE X TAPE 11 SURPRISED SAME MATTRESSES 41 PIGEONS TRAILER CARL LAMP APRIL BIRTHDAY 10 CAKE CHAIR MARCH DENTIST VACATION BEACH NORMAL EPISODE FILMING PAINTED NINE YOU SUBSCRIBE BUTTON PLEASE BEAUTIFUL MOP".split()}
KEY.update({"NOPE": RED, "SCARED": RED, "SICK": RED, "ALIVE": RED, "MORE": RED, "WAIT": RED, "GLOWING": ICE, "OFF": GOLD, "TIRED": ICE})
KEY.update({"#@$%!": RED, "MUSIC": GOLD}); PUNCH = {"#@$%!": .06, "NOPE": .05, "34": .05, "MOP": .06, "MORE": .06, "PAINTED": .05, "SUBSCRIBE": .05}
Y = {k: .80 for k in "a03 a05 d01 d02 e03 e04 f02 h01 h02 h03 i01 i02 i03 q02 q03 q04 q07 s02 s07 t02 c04 u03 k03".split()}; Y.update({k: .85 for k in "b02 g02 h04 m05 n02 n03 o01x o04 o05 p04 m06 m07 s08 t04 l03 m03 l02 l04".split()})
Y.update({"b05": .91, "j01x": .12, "c02x": .30, "s04": .91, "s05": .91, "s06": .91})
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k) for k in ("film", "voice", "words", "music", "out", "mux", "sfx", "over")]; ap.add_argument("--shots", default="quit1_shots.py"); ap.add_argument("--musicend", type=float, default=0); ap.add_argument("--part", default="0/1"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--fps", type=int, default=60); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--end", type=float, default=127.2); a = ap.parse_args()
if a.shots.startswith("listener"):  # The Listener (--shots listener1_shots.py): its own key words and caption heights; the film is 134.0 s
    KEY = {k: GOLD for k in "LISTENER DOOR EARS EYES SMILE LIGHT LAMPS FLASHLIGHT MARCH REPEATS FRIDAY HOME CORNER MAILBOX INSIDE WINDOW PORCH GLASS SATURDAY SUNDAY MONDAY KITCHEN HALLWAY BAKERY OVEN BREAD GOODNIGHT 40 HAND".split()}
    KEY.update({k: RED for k in "DARK SMILING FEET CLICK STEP RUN RAN BIGGER OFF NOTHING SHAKING THING 39 BEHIND BECAUSE".split()}); KEY.update({k: ICE for k in "ON SCARED HIDING FIRST".split()})
    PUNCH = {"SMILING": .05, "RUN": .05, "BIGGER": .05, "THING": .06, "39": .06, "BECAUSE": .05}
    Y = {k: float(v) for g in ".86: a01 a02 e02 e02b f05 l05 c04b d02 e03 e04 b08 n04 n05 n06 n07 g09 i03 i06 i12 k06 l01 l02 m05 b06; .9: f05b a05 b04 g06b j01 j02 j03 j05 k02 k04 k05 m07; .92: j04 j07; .1: b05; .64: n08".split("; ") for v, ks in [g.split(": ")] for k in ks.split()}  # LISTENER_Y (filled from the contact sheets: .72 unless a face sits there)
    a.end = 134.0 if a.end == 127.2 else a.end
if a.shots.startswith("quit6"):  # stuck in your phone
    KEY = {k: GOLD for k in "WORLD PHONE KID 34 NINE SKY THUMB GLASS CRACKED TABLE REAL BIG BURGER BITE NAPKIN DAY FOUR KITCHEN LIGHT CARL BOSS BACK SUBSCRIBE BUTTON ONE UNLOCKED".split()}
    KEY.update({k: RED for k in "NO SWIPE STUCK FOAM SET EAT ACTION WAIT #@$%!".split()}); KEY.update({k: ICE for k in "CRIED SURPRISED PLEASE".split()}); PUNCH = {"#@$%!": .06, "THUMB": .06, "CRACKED": .06, "CARL": .06, "SUBSCRIBE": .05, "SET": .04}
    Y = {"x0f": .84, "g01": .84, "h02": .89, "h04": .89, "e01": .84, "c02": .80, "f04": .60, "f04b": .82, "h04b": .66, "f02": .80}
if a.shots.startswith("quit7"):  # I tried to escape your phone
    KEY = {k: GOLD for k in "WORLD PHONE KID 34 NINE SKY THUMB GLASS CRACKED JUMPED MATTRESSES SAME 41 DOOR BOSS'S LIVE VACATION BEACH CARL EPISODE LAMP SUBSCRIBE BUTTON ONE CHAIR NORMAL".split()}
    KEY.update({k: RED for k in "NO SWIPE STUCK PAINTED ALIVE SICK WAIT FILMING OFF #@$%!".split()}); KEY.update({k: ICE for k in "PLEASE WHERE THUMBS".split()}); PUNCH = {"#@$%!": .06, "THUMB": .06, "CRACKED": .06, "PAINTED": .06, "ALIVE": .06, "41": .05, "SUBSCRIBE": .05}
    Y = {"h02": .89, "c02": .80, "y04": .80, "m01x": .84, "m05": .86, "n02": .86, "o05": .84, "s07": .84, "n03": .84}
W, H = map(int, a.size.split("x")); FPS = a.fps; END = round(a.end * FPS); AB.W, AB.H = W, H
ws = [w for w in json.load(open(a.words))["words"] if w.get("type", "word") == "word"]; total = END / FPS; caps = []  # audio_event entries ([chuckles], [sighs]) are not words
for k, w in enumerate(ws):
    x = "".join(c for c in w["text"] if c.isalnum() or c in "'-:").upper().strip("'"); t1 = ws[k + 1]["start"] if k + 1 < len(ws) else total
    x = "#@$%!" if x.startswith("FREAK") else x; caps.append((max(0, w["start"] - .03), min(t1, max(w["end"] + .3, w["start"] + .35)) - .03, x))
caps[0] = (0.0,) + caps[0][1:]; hits = lambda x: [c[0] for c in caps if c[2] == x]
if a.mux:
    v = a.out[:-4] + "_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "44100", "-t", f"{total:.3f}", v], check=True)
    sfx = []
    if a.sfx: sfx = __import__("sfx_lib").cues(a.sfx)
    build_audio(v, None, total, sfx, a.out[:-4] + "_a.wav")
    if not a.music:  # TikTok version: narrator and effects only
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed, no music", a.out); sys.exit()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.mux, "-i", a.out[:-4] + "_a.wav", "-stream_loop", "-1", "-i", a.music, "-filter_complex", f"[2:a]volume=0.70,atrim=0:{a.musicend or total}{f",afade=t=out:st={a.musicend - .05}:d=0.05" if a.musicend else ""}[m];[1:a][m]amix=2:duration=first:normalize=0,volume=0.9,alimiter=limit=0.94:level=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], check=True); print("muxed", a.out); sys.exit()
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blender/" + a.shots)).read(); T0 = sorted((float(t), n) for n, t in re.findall(r'shot\("(\w+)", ([\d.]+)', src))
if a.shots.startswith("quit7"):  # (its shots are borrowed ones: ask the film itself)
    T0 = sorted((float(m[1]), m[2]) for m in re.finditer(r"^\s*([\d.]+)\s+[\d.]+\s+(\w+)\s+\w+ \w+$", subprocess.run([sys.executable, "quit7.py", "--list"], cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../blender"), capture_output=True, text=True, check=True).stdout, re.M)); assert len(T0) == 50, len(T0)
YS = lambda s: Y.get(s.split("_")[0], Y.get(re.sub(r"(?<=\d)[b-e]$", "", s.split("_")[0]), .72))
k, n = map(int, a.part.split("/")); f0, f1 = k * END // n, (k + 1) * END // n; cache = {}; sz = W / 1080
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, (f0 - a.start) / FPS - .004):.4f}", "-i", a.film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE) if a.film else None
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "60", "-pix_fmt", "yuv420p", "-threads", "2", a.out], stdin=subprocess.PIPE); last = bytes(W * H * 3)
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3) if dec else b""; last = b if len(b) == W * H * 3 else last; t = f / FPS; im = Image.frombytes("RGB", (W, H), last); o = f"{a.over}/f_{f:05d}.jpg"; im = Image.open(o).convert("RGB").resize((W, H)) if a.over and os.path.exists(o) else im; shot = [s for u, s in T0 if u <= t + 1e-6][-1]; z = 1.0
    if dec and len(b) != W * H * 3: print("missing film frame", f)
    for c0, _, x in caps:
        if x in PUNCH and 0 <= t - c0 < .5: z = max(z, 1 + PUNCH[x] * math.exp(-(t - c0) * 8) * min(1, .5 + (t - c0) / .05))
    if z > 1.002: cw, ch = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    for c0, c1, x in caps:
        if c0 <= t < c1:
            big = x in KEY; size = int((158 if big else 124) * sz); m = cache.setdefault((x, size), cap_img(x, size, KEY.get(x, WHITE))); g = t - c0; fr = im.convert("RGBA")
            place(fr, m, W / 2, YS(shot) * H, scale=min(1 + (.3 if big else .14) * max(0, 1 - g / .09), W * .94 / m.width), rot=3 * math.sin(g * 20) * math.exp(-g * 6) if big else 0); im = fr.convert("RGB")
    enc.stdin.write(im.tobytes())
if dec: dec.stdout.close()
enc.stdin.close(); enc.wait(); print("part", k, f1 - f0)
