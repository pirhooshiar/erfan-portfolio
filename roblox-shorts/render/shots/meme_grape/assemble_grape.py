#!/usr/bin/env python3
"""Assemble the "grape" meme dub: rendered j*.mp4 shots + the original audio (cut) + captions.

    python3 shots/meme_grape/assemble_grape.py --shots <dir of j*.mp4> --src <source audio .wav> --out grape_dub.mp4

Audio: the source clip's own track only (no music), cut by AUDIO in edit_grape.json (15 ms fades at every join),
low-passed at 11 kHz: the source is band-limited to ~10.8 kHz, so this removes the iPhone control-centre UI clicks of
the screen recording (broadband spikes, src ~21.2 / 21.4 s) without touching the voices.
Captions (Inter Black, white, black stroke):
  * a permanent header "🍇 GRAAAAPEE 🍇" (colour emoji from Noto Color Emoji),
  * lower-third words, 1-2 at a time, from Scribe timings (words_grape.json); every teacher "Great" is a big
    purple "GRAAAPE 🍇" that pops and wobbles,
  * the final laugh: red tint + a punch-in pulse on the last shot.
"""
import argparse
import json
import math
import os
import subprocess

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H, FPS = 1080, 1920, 30
GRAPE = "\U0001F347"
HEADER = f"{GRAPE} GRAAAAPEE {GRAPE}"
Y_HEAD, Y_CAP = 0.155, 0.615   # centres (fraction of H): header under the Shorts top bar, words above the UI band


# ------------------------------------------------------------------ audio
def build_audio(src, table, end, out):
    a, sr = sf.read(src)
    if a.ndim > 1:
        a = a.mean(1)
    a = sosfiltfilt(butter(8, 11000, "lp", fs=sr, output="sos"), a)
    n_out = int(round(end * sr))
    y = np.zeros(n_out)
    f = int(0.015 * sr)
    for s0, s1, e0 in table:
        seg = a[int(s0 * sr):int(s1 * sr)].copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        i = int(round(e0 * sr))
        k = min(len(seg), n_out - i)
        y[i:i + k] += seg[:k]
    t = int(0.25 * sr)
    y[-t:] *= np.linspace(1, 0, t) ** 2
    sf.write(out, y.astype(np.float32), sr)


# ------------------------------------------------------------------ text
def emoji_img(ch, size):
    ef = ImageFont.truetype(EMOJI, 109)
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    l, t, r, b = d.textbbox((0, 0), ch, font=ef, embedded_color=True)
    im = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2 - t), ch, font=ef, embedded_color=True)
    k = size * 1.08 / 109
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)


def text_img(text, size, fill=(255, 255, 255, 255), stroke=None):
    """Inter Black + black stroke + soft drop; the grape emoji is drawn in colour."""
    sw = stroke or max(6, int(size * 0.11))
    f = ImageFont.truetype(FONT, size)
    parts = []
    for i, run in enumerate(text.split(GRAPE)):
        if i:
            parts.append(emoji_img(GRAPE, size))
        if run.strip():
            run = run.strip()
            d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
            l, t, r, b = d.textbbox((0, 0), run, font=f, stroke_width=sw)
            im = Image.new("RGBA", (r - l + 12, b - t + 14), (0, 0, 0, 0))
            g = ImageDraw.Draw(im)
            g.text((6 - l + 4, 6 - t + 6), run, font=f, fill=(0, 0, 0, 140), stroke_width=sw, stroke_fill=(0, 0, 0, 140))
            g.text((6 - l, 6 - t), run, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0, 255))
            parts.append(im)
    gap = int(size * 0.04)
    w = sum(p.width for p in parts) + gap * (len(parts) - 1)
    h = max(p.height for p in parts)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for p in parts:
        out.alpha_composite(p, (x, (h - p.height) // 2))
        x += p.width + gap
    if out.width > W - 70:
        k = (W - 70) / out.width
        out = out.resize((int(out.width * k), int(out.height * k)), Image.LANCZOS)
    return out


def captions(words, end):
    """[(t0, t1, text, kind)] - 1-2 words per caption; a teacher "Great" is its own GRAPE caption."""
    caps, cur = [], []

    def flush(nxt):
        if not cur:
            return
        t0, t1 = cur[0]["t"][0], cur[-1]["t"][1]
        txt = " ".join(w["text"] for w in cur).upper().replace(".", "").replace(",", "")
        caps.append([t0, t1 + (0.35 if nxt is not None and nxt["who"] == cur[-1]["who"] else 0.08), txt, "word"])
        cur.clear()

    for i, w in enumerate(words):
        is_grape = w["who"] == "teacher" and w["text"].lower().startswith("great")
        if is_grape:
            flush(w)
            caps.append([w["t"][0] - 0.03, w["t"][1] + 0.55, f"GRAAAPE {GRAPE}", "grape"])
            continue
        if cur and (w["who"] != cur[-1]["who"] or w["t"][0] - cur[-1]["t"][1] > 0.3 or len(cur) == 2
                    or cur[-1]["text"][-1] in ".,!?"):
            flush(w)
        cur.append(w)
    flush(None)
    for a, b in zip(caps, caps[1:]):  # never overlap: a caption ends when the next one starts
        a[1] = min(a[1], b[0])
    caps[-1][1] = min(caps[-1][1], end)
    return caps


def place(frame, img, cy, scale=1.0, dx=0, dy=0, rot=0):
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(img, (int((W - img.width) / 2 + dx), int(H * cy - img.height / 2 + dy)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--src", required=True, help="source audio (wav) of the reference clip")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ed = json.load(open(os.path.join(HERE, "edit_grape.json")))
    words = json.load(open(os.path.join(HERE, "words_grape.json")))
    total = sum(s["frames"] for s in ed["shots"])
    end = total / FPS
    wav = os.path.splitext(a.out)[0] + "_audio.wav"
    build_audio(a.src, ed["audio"], end, wav)
    caps = captions(words, end)
    json.dump(caps, open(os.path.splitext(a.out)[0] + "_captions.json", "w"), indent=1)
    head = text_img(HEADER, 92, stroke=9)
    cache = {}
    laugh_t0 = ed["shots"][-1]["t0"]
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{end:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    fi = 0
    for s in ed["shots"]:
        dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", os.path.join(a.shots, s["file"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        got, last = 0, None
        while got < s["frames"]:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                buf = last
                if buf is None:
                    raise SystemExit(f"{s['file']}: no frames")
            last = buf
            t = fi / FPS
            im = Image.frombuffer("RGB", (W, H), buf)
            if t >= laugh_t0 + 0.04:  # the break: red punch-in on her laugh
                u = t - laugh_t0
                z = 1.0 + 0.1 * min(1.0, u / 0.12) + 0.025 * math.sin(u * 22) * math.exp(-u * 1.5)
                cw, ch = int(W / z), int(H / z)
                im = im.crop(((W - cw) // 2, (H - ch) // 2 - 40, (W - cw) // 2 + cw, (H - ch) // 2 - 40 + ch)).resize((W, H), Image.LANCZOS)
                arr = np.asarray(im).astype(np.float32)
                k = min(1.0, u / 0.1) * 0.62
                red = np.array([255, 40, 30], np.float32)
                lum = arr.mean(2, keepdims=True)
                arr = arr * (1 - k) + (lum / 255.0 * red * 1.15 + 18) * k
                im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
            fr = im.convert("RGBA")
            place(fr, head, Y_HEAD, scale=1.0 + 0.02 * math.sin(t * 3.0))
            for c0, c1, text, kind in caps:
                if c0 <= t < c1:
                    key = (text, kind)
                    if key not in cache:
                        cache[key] = text_img(text, 160, fill=(201, 140, 255, 255), stroke=14) if kind == "grape" else text_img(text, 104)
                    age = t - c0
                    if kind == "grape":
                        sc = 1.0 + 0.35 * math.exp(-age * 14) * math.cos(age * 30)
                        place(fr, cache[key], Y_CAP - 0.01, scale=sc, rot=4 * math.sin(age * 9) * math.exp(-age * 2), dy=-6 * math.sin(age * 18) * math.exp(-age * 4))
                    else:
                        place(fr, cache[key], Y_CAP, scale=1.0 + 0.16 * max(0.0, 1 - age / 0.08))
            enc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
            got += 1
            fi += 1
        dec.stdout.close()
        dec.wait()
    enc.stdin.close()
    enc.wait()
    print(f"{fi} frames ({end:.2f} s) -> {a.out}")


if __name__ == "__main__":
    main()
