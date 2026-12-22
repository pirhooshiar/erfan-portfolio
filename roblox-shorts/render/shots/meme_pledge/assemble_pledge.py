#!/usr/bin/env python3
"""Assemble the "pledge" meme dub: rendered shots (edit_pledge.json order) + the original-audio cut + big captions.

    python3 shots/meme_pledge/assemble_pledge.py --shots <dir of g*.mp4> --audio <pledge_audio.wav> --out pledge_dub.mp4

Captions: one or two words at a time on the edit timeline (Scribe word timings), Inter Black, white with a black
stroke, a small pop-in scale; the held "PAKISTAAAN" is bigger and shakes. The audio file is built from the source
clip by the AUDIO table in make_pledge.py (never committed).
"""
import argparse
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
W, H, FPS = 1080, 1920, 30

CAPS = [  # (t0, t1, text, size)
    (0.05, 1.10, "PAKISTAAAN!", 136),
    (1.28, 1.88, "MY PLEDGE", 112), (1.88, 2.16, "IS THAT", 112), (2.16, 2.38, "I WILL", 112), (2.38, 3.25, "BE PILOT", 120),
    (3.48, 4.20, "WHEN I", 112), (4.20, 5.30, "GROW UP...", 112),
    (5.45, 5.89, "I LOVE", 112), (5.89, 6.51, "PAKISTAN", 120), (6.51, 6.79, "I WILL", 112), (6.79, 7.37, "SACRIFICE", 116),
    (7.37, 7.83, "MY LIFE", 112), (7.83, 8.05, "FOR", 112), (8.05, 9.75, "PAKISTAAAN", 146),
    (10.29, 11.11, "TO SACRIFICE", 104), (11.11, 11.65, "MY OWN", 112), (11.65, 12.21, "LIFE FOR", 112), (12.21, 13.00, "PAKISTAN", 120),
    (13.49, 14.01, "THAT'S THE", 108), (14.01, 14.39, "SPIRIT", 116), (14.39, 15.20, "GREAT.", 128),
    (15.36, 15.78, "MY PLEDGE", 112), (15.78, 16.04, "IS TO", 112), (16.04, 16.54, "MY COUNTRY", 108), (16.54, 16.84, "THAT I'LL", 108),
    (16.84, 17.20, "BECOME A", 112), (17.20, 17.66, "CRICKETER", 120), (17.66, 18.08, "AND I WILL", 108), (18.08, 18.42, "MAKE MY", 112),
    (18.42, 18.70, "COUNTRY", 116), (18.70, 19.30, "PROUD", 124), (19.42, 20.20, "WOW.", 150),
    (20.34, 20.80, "HE'S GOING", 108), (20.80, 21.26, "TO WIN THE", 108), (21.26, 21.74, "WORLD CUP", 120), (21.74, 22.00, "FOR THE", 112),
    (22.00, 22.75, "COUNTRY", 120),
]
SHAKE = {"PAKISTAAAN", "PAKISTAAAN!"}
Y = 0.625  # caption centre (fraction of H): clear of the Shorts UI band


def draw_caption(img, text, size, age, t):
    sc = 1.0 + 0.18 * max(0.0, 1 - age / 0.09)  # pop-in
    f = ImageFont.truetype(FONT, int(size * sc))
    d = ImageDraw.Draw(img)
    sw = max(6, int(size * 0.11 * sc))
    bb = d.textbbox((0, 0), text, font=f, stroke_width=sw)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if tw > W - 80:  # never wider than the frame
        f = ImageFont.truetype(FONT, int(size * sc * (W - 80) / tw))
        bb = d.textbbox((0, 0), text, font=f, stroke_width=sw)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dx = dy = 0
    if text in SHAKE:
        dx, dy = 7 * math.sin(t * 61), 6 * math.cos(t * 47)
    x = (W - tw) / 2 - bb[0] + dx
    y = H * Y - th / 2 - bb[1] + dy
    d.text((x + 4, y + 7), text, font=f, fill=(0, 0, 0, 150), stroke_width=sw, stroke_fill=(0, 0, 0, 150))  # soft drop
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ed = json.load(open(os.path.join(HERE, "edit_pledge.json")))
    total = sum(s["frames"] for s in ed["shots"])
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{total / FPS:.3f}", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    fi = 0
    for s in ed["shots"]:
        dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", os.path.join(a.shots, s["file"]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE)
        got, last = 0, None
        while got < s["frames"]:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                buf = last  # short render: hold the last frame
                if buf is None:
                    raise SystemExit(f"{s['file']}: no frames")
            last = buf
            t = fi / FPS
            im = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for c0, c1, text, size in CAPS:
                if c0 <= t < c1:
                    draw_caption(ov, text, size, t - c0, t)
            enc.stdin.write(np.asarray(Image.alpha_composite(im, ov).convert("RGB")).tobytes())
            got += 1
            fi += 1
        dec.stdout.close()
        dec.wait()
    enc.stdin.close()
    enc.wait()
    print(f"{fi} frames -> {a.out}")


if __name__ == "__main__":
    main()
