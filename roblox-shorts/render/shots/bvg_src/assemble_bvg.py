#!/usr/bin/env python3
"""Assemble a Boys vs Girls battle Short: rendered b*.mp4 shots + the approved voice + music + captions + bubbles.

    python3 shots/bvg_src/assemble_bvg.py girls --shots <dir of bg*.mp4> --voice girls_vo_v5.mp3 \
        --music ../assets/music/private/numbers.mp3 --out girls_battle.mp4 [--contact girls_battle_contact.jpg]
    python3 shots/bvg_src/assemble_bvg.py girls --thumb girls_thumb.png --shots <dir>

Edit (shots/edit_bvg_<v>.json, written by make_bvg.py): hard cuts on words, a whip pan INTO the "DELETED" shot,
zoom punches + a white pop on the impact words, word-by-word captions (Inter Black, white + black stroke, key words
coloured), "girls" / "boys" comment bubbles popping in from the word "comment" to the end.
Audio: the approved voice untouched (incl. its boosted last line), music at 0.16 under it, SFX click (buttons),
chime (WINS), ting (bubbles). The music file is the owner's (git-ignored, never committed).
"""
import argparse
import json
import math
import os
import random
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
import edit as E  # noqa: E402  (SFX synths + emoji line renderer)

W, H, FPS, SR = 1080, 1920, 30, 44100
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
Y_CAP = 0.655
Y_CAP_FACE = 0.775  # face close-ups: the caption goes under the mouth, never over it
PINK, BLUE = (255, 79, 174), (63, 134, 255)
KEY = {"BATTLE": (255, 210, 58), "BAD": (255, 59, 59), "PROVE": (255, 138, 30), "WINS": (61, 255, 122), "DELETED": (255, 48, 48),
       "GIRLS": PINK, "BOYS": BLUE, "GO": (255, 210, 58)}
PUNCH = ("BATTLE", "BAD", "PROVE", "WINS", "DELETED", "GO")


def clean(w):
    t = re.sub(r"[^A-Za-z']", "", w).upper()
    return "LOSERS'" if t == "LOSER'S" else t


def cap_img(word, size, color):
    f = ImageFont.truetype(FONT, size)
    sw = max(6, int(size * 0.11))
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    l, t, r, b = d0.textbbox((0, 0), word, font=f, stroke_width=sw)
    im = Image.new("RGBA", (r - l + 20, b - t + 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((10 - l + 4, 10 - t + 8), word, font=f, fill=(0, 0, 0, 150), stroke_width=sw, stroke_fill=(0, 0, 0, 150))
    d.text((10 - l, 10 - t), word, font=f, fill=(*color, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    if im.width > W - 80:
        k = (W - 80) / im.width
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im


def bubble_img(text, col):
    f = ImageFont.truetype(FONT_B, 62)
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    l, t, r, b = d0.textbbox((0, 0), text, font=f)
    w, h = r - l + 64, b - t + 40
    im = Image.new("RGBA", (w + 12, h + 34), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 10, w + 6, h + 10], 22, fill=(0, 0, 0, 70))
    d.rounded_rectangle([0, 0, w, h], 22, fill=(255, 255, 255, 255), outline=(*col, 255), width=5)
    d.polygon([(26, h - 2), (58, h - 2), (30, h + 26)], fill=(255, 255, 255, 255))
    d.line([(26, h), (30, h + 26), (58, h)], fill=(*col, 255), width=5)
    d.text((32 - l, 20 - t), text, font=f, fill=(*col, 255))
    return im


def place(fr, img, cx, cy, scale=1.0, rot=0.0):
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def build_audio(voice, music, total, sfx, out, music_vol=0.16, music_fade=0.5, voice_fade=0.0):
    tmp = out + ".tmp.wav"

    def load(src, vol=1.0, fade=0.0):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-t", f"{total:.3f}", tmp], check=True)
        sr, a = wavfile.read(tmp)
        a = a.astype(np.float32) / 32768.0
        y = np.zeros(int(total * SR), np.float32)
        y[:min(len(a), len(y))] = a[:len(y)] * vol
        if fade:
            n = int(fade * SR)
            y[-n:] *= np.linspace(1, 0, n)
        return y

    mix = load(voice, 1.0, voice_fade)
    if music:
        mix += load(music, music_vol, music_fade)
    rng = np.random.default_rng(3)
    for kind, t, vol in sfx:
        old = {"click": E.sfx_click, "chime": E.sfx_chime, "ting": E.sfx_ting}  # anything else comes from sfx_lib (whoosh, pop, boing, thud, ...)
        snd = (old[kind](rng) if kind in old else __import__("sfx_lib").make(kind, rng)).astype(np.float32)
        i = int(t * SR)
        snd = snd[: max(0, len(mix) - i)]
        mix[i:i + len(snd)] += snd * vol
    peak = np.abs(mix).max()
    if peak > 0.98:
        mix *= 0.98 / peak
    wavfile.write(out, SR, (mix * 32767).astype(np.int16))
    os.remove(tmp)


def frames_of(path, n):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out, last = [], None
    for _ in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            if last is None:
                raise SystemExit(f"{path}: no frames")
            buf = last
        last = buf
        out.append(np.frombuffer(buf, np.uint8).reshape(H, W, 3))
    p.stdout.close()
    p.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("version", choices=["girls", "boys"])
    ap.add_argument("--shots", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--out")
    ap.add_argument("--contact")
    ap.add_argument("--thumb")
    a = ap.parse_args()
    ed = json.load(open(os.path.join(ROOT, "shots", f"edit_bvg_{a.version}.json")))
    words = json.load(open(os.path.join(HERE, f"words_{a.version}.json")))
    S = ed["side"]
    mine, theirs = ("GIRLS", "BOYS") if S > 0 else ("BOYS", "GIRLS")
    hero_col = PINK if S > 0 else BLUE
    KEY["GO"] = hero_col
    if a.thumb:
        return thumb(a, ed, S, hero_col)
    total_f = sum(s["frames"] for s in ed["shots"])
    total = total_f / FPS

    # ---- captions: one word on screen from its start to the next word's start
    caps = []
    for i, w in enumerate(words):
        t0 = w["t"][0]
        t1 = words[i + 1]["t"][0] if i + 1 < len(words) else min(total, w["t"][1] + 0.6)
        if t1 - t0 > 0.7:
            t1 = max(w["t"][1] + 0.25, t0 + 0.35)
        txt = clean(w["text"])
        caps.append((t0 - 0.03, t1 - 0.03, txt))
    cache = {}
    punch_t = [c[0] for c in caps if c[2] in PUNCH]
    flash_t = [c[0] for c in caps if c[2] in ("DELETED", "GO")]
    # ---- bubbles: from "comment" to the end
    ci = next(i for i, w in enumerate(words) if w["text"].lower().startswith("comment"))
    b0 = words[ci]["t"][0]
    rng = random.Random(5)
    bubbles, t = [], b0 + 0.05
    btxt = mine.lower()
    bimg = bubble_img(btxt, hero_col)
    # around the hero, never on her/his face: two side columns + a top row
    slots = [(x, y) for y in (0.14, 0.24, 0.34, 0.44, 0.53) for x in (0.15, 0.85)] + [(0.5, 0.075), (0.3, 0.1), (0.7, 0.1)]
    rng.shuffle(slots)
    k = 0
    while t < total - 0.1 and k < 13:
        sx, sy = slots[k % len(slots)]
        bubbles.append((t, sx * W + rng.uniform(-25, 25), sy * H + rng.uniform(-20, 20), rng.uniform(-8, 8), rng.uniform(0.8, 1.15)))
        t += 0.11 if k < 10 else 0.16
        k += 1
    # ---- sfx
    sfx = []
    by = {clean(w["text"]): w["t"][0] for w in words}
    hit = next(i for i, w in enumerate(words) if w["text"].lower().startswith("hit"))
    sfx += [("click", words[hit + 1]["t"][0] + 0.02, 0.9), ("click", words[hit + 2]["t"][0] + 0.02, 0.9)]
    sfx += [("chime", by["WINS"], 0.7)]
    sfx += [("ting", bt[0], 0.35) for bt in bubbles[::3]]
    wav = os.path.splitext(a.out)[0] + "_audio.wav"
    build_audio(a.voice, a.music, total, sfx, wav)
    json.dump({"captions": caps, "bubbles": bubbles, "sfx": sfx}, open(os.path.splitext(a.out)[0] + "_overlay.json", "w"), indent=1)

    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    whip_at = None
    fi = 0
    shots = ed["shots"]
    for si, s in enumerate(shots):
        if "deleted" in s["file"]:
            whip_at = sum(x["frames"] for x in shots[:si])
    sheet = []
    for si, s in enumerate(shots):
        fr_list = frames_of(os.path.join(a.shots, s["file"]), s["frames"])
        for j, arr in enumerate(fr_list):
            t = fi / FPS
            im = Image.fromarray(arr)
            # zoom punch on impact words
            z = 1.0
            for pt in punch_t:
                u = t - pt
                if 0 <= u < 0.35:
                    z = max(z, 1.0 + 0.07 * math.exp(-u * 9) * (1 if u > 0.02 else u / 0.02))
            if z > 1.001:
                cw, ch = int(W / z), int(H / z)
                im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.LANCZOS)
            # whip pan into "DELETED": a horizontal smear over 3 frames each side of the cut
            if whip_at is not None and abs(fi - whip_at + 0.5) < 3.5:
                d = 3.5 - abs(fi - whip_at + 0.5)
                sh = int(90 * d)
                arr2 = np.asarray(im).astype(np.float32)
                acc = np.zeros_like(arr2)
                for q in range(8):
                    acc += np.roll(arr2, int((q - 3.5) / 3.5 * sh) + (-1 if fi < whip_at else 1) * sh // 2, axis=1)
                im = Image.fromarray(np.clip(acc / 8, 0, 255).astype(np.uint8))
            arr2 = None
            for ft in flash_t:
                u = t - ft
                if 0 <= u < 0.1:
                    k_ = 0.45 * (1 - u / 0.1)
                    arr2 = np.asarray(im).astype(np.float32) * (1 - k_) + 255 * k_
                    im = Image.fromarray(arr2.astype(np.uint8))
            fr = im.convert("RGBA")
            for (bt, bx, by_, br, bs) in bubbles:
                age = t - bt
                if age >= 0:
                    sc = bs * (1.0 + 0.35 * math.exp(-age * 12) * math.cos(age * 28)) * min(1.0, 0.3 + age / 0.06)
                    place(fr, bimg, bx, by_ + 4 * math.sin(age * 5 + bx), scale=sc, rot=br)
            for c0, c1, txt in caps:
                if c0 <= t < c1:
                    col = KEY.get(txt, (255, 255, 255))
                    big = txt in KEY
                    key = (txt, big)
                    if key not in cache:
                        cache[key] = cap_img(txt, 150 if big else 124, col)
                    age = t - c0
                    sc = 1.0 + (0.3 if big else 0.14) * max(0.0, 1 - age / 0.09)
                    place(fr, cache[key], W / 2, (Y_CAP_FACE if "_prove" in s["file"] else Y_CAP) * H, scale=sc, rot=(3 * math.sin(age * 20) * math.exp(-age * 6) if big else 0))
            out = fr.convert("RGB")
            enc.stdin.write(np.asarray(out).tobytes())
            if a.contact and (fi % 12 == 6):
                sheet.append((fi, out.resize((216, 384), Image.LANCZOS)))
            fi += 1
    enc.stdin.close()
    enc.wait()
    print(f"{fi} frames ({total:.2f} s) -> {a.out}")
    if a.contact:
        cols = 9
        rows = (len(sheet) + cols - 1) // cols
        cs = Image.new("RGB", (cols * 216, rows * 404), (18, 18, 22))
        d = ImageDraw.Draw(cs)
        for i, (f_, im) in enumerate(sheet):
            cs.paste(im, ((i % cols) * 216, (i // cols) * 404))
            d.text(((i % cols) * 216 + 4, (i // cols) * 404 + 386), f"{f_ / FPS:5.2f}s", fill=(255, 220, 0))
        cs.save(a.contact, quality=88)
        print("contact", a.contact)


def thumb(a, ed, S, hero_col):
    """Thumbnail: the hero big from the 'go' shot (last frame), real-font title with colour emoji."""
    go = [s for s in ed["shots"] if s["file"].endswith("_go.mp4")][0]
    arr = frames_of(os.path.join(a.shots, go["file"]), go["frames"])[-1]
    im = Image.fromarray(arr).convert("RGBA")
    z = 1.12
    cw, ch = int(W / z), int(H / z)
    im = im.crop(((W - cw) // 2, int((H - ch) * 0.55), (W - cw) // 2 + cw, int((H - ch) * 0.55) + ch)).resize((W, H), Image.LANCZOS)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(ov)
    for y in range(0, 560):
        g.line([(0, y), (W, y)], fill=(10, 6, 30, int(170 * (1 - y / 560))))
    im.alpha_composite(ov)
    l1 = E.line_img({"text": "GIRLS \U0001F496 vs BOYS \U0001F4AA", "size": 104, "color": "#ffffff"})
    l1 = l1.resize((int(l1.width * min(1.0, (W - 60) / l1.width)), int(l1.height * min(1.0, (W - 60) / l1.width))), Image.LANCZOS)
    place(im, l1, W / 2, 210)
    l2 = cap_img("WHO WINS?", 150, (255, 210, 58))
    place(im, l2, W / 2, 380, rot=-3)
    im.convert("RGB").save(a.thumb)
    print("thumb", a.thumb)


if __name__ == "__main__":
    main()
