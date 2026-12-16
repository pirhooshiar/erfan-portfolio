"""Make a loud, graphic Shorts thumbnail (1080x1920) from one Kling art image.

Usage:
  python3 pipeline/thumbnail.py ART.png OUT.jpg --title "EVERYONE GOT POWERS..." --sticker "EXCEPT ME!" \
      [--arrow X,Y] [--accent "#ff2d55"]

--title    2-6 words, shown huge at the top (auto-wrapped, alternating white / yellow lines).
--sticker  1-3 words on a tilted burst sticker near the bottom.
--arrow    optional point (fraction of width,height) the big arrow points at, e.g. 0.5,0.62 (the hero's face).
"""
import argparse, math
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
ap = argparse.ArgumentParser()
ap.add_argument('art'); ap.add_argument('out')
ap.add_argument('--title', required=True); ap.add_argument('--sticker', default='')
ap.add_argument('--arrow', default=''); ap.add_argument('--sticker-at', default='', help='center X,Y in px (default bottom center)'); ap.add_argument('--sticker-scale', type=float, default=1.0); ap.add_argument('--accent', default='#ff2d55')
a = ap.parse_args()

# --- art: crop to 9:16, punch up colour and contrast, vignette
im = Image.open(a.art).convert('RGB')
r = max(W / im.width, H / im.height)
im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.12)
vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse([-W * .35, -H * .2, W * 1.35, H * 1.2], fill=255)
im = Image.composite(im, Image.new('RGB', (W, H), (10, 0, 30)), vig.filter(ImageFilter.GaussianBlur(160)))
# darken the top so the title pops
grad = Image.new('L', (1, H)); [grad.putpixel((0, y), int(170 * max(0, 1 - y / (H * .38)))) for y in range(H)]
im = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, grad.resize((W, H)))
canvas = im.convert('RGBA')

def fit_lines(text, maxw, start=190):
    words = text.upper().split()
    for size in range(start, 60, -6):
        f = ImageFont.truetype(FONT, size); lines = [[]]
        for w in words:
            t = ' '.join(lines[-1] + [w])
            if f.getlength(t) > maxw and lines[-1]: lines.append([w])
            else: lines[-1].append(w)
        if len(lines) <= 3 and all(f.getlength(' '.join(l)) <= maxw for l in lines):
            return f, [' '.join(l) for l in lines]
    return f, [' '.join(l) for l in lines]

def text_layer(lines, f, colors, stroke, shadow):
    lh = int(f.size * 1.02); h = lh * len(lines) + 80
    L = Image.new('RGBA', (W + 200, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, ln in enumerate(lines):
        x = (L.width - f.getlength(ln)) / 2; y = 30 + i * lh
        d.text((x + 14, y + 16), ln, font=f, fill=shadow, stroke_width=stroke, stroke_fill=shadow)
        d.text((x, y), ln, font=f, fill=colors[i % len(colors)], stroke_width=stroke, stroke_fill=(0, 0, 0))
    return L

# --- title
f, lines = fit_lines(a.title, W - 110)
T = text_layer(lines, f, [(255, 255, 255), (255, 221, 0)], 18, (120, 40, 220)).rotate(3, resample=Image.BICUBIC, expand=True)
canvas.alpha_composite(T, ((W - T.width) // 2, 40)); title_bottom = 40 + T.height

# --- arrow pointing at the hero
if a.arrow:
    tx, ty = [float(v) for v in a.arrow.split(',')]; tx *= W; ty *= H
    sy = max(ty - 330, title_bottom + 20); sx = W * .86 if tx < W * .6 else W * .14
    ang = math.atan2(ty - sy, tx - sx); L = math.hypot(tx - sx, ty - sy) - 60
    A = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(A)
    def pt(dx, dy): return (sx + dx * math.cos(ang) - dy * math.sin(ang), sy + dx * math.sin(ang) + dy * math.cos(ang))
    shape = [pt(0, -28), pt(L - 110, -28), pt(L - 110, -80), pt(L, 0), pt(L - 110, 80), pt(L - 110, 28), pt(0, 28)]
    d.polygon([(x + 10, y + 12) for x, y in shape], fill=(0, 0, 0, 140))
    d.polygon(shape, fill=(255, 40, 60), outline=(255, 255, 255), width=12)
    canvas.alpha_composite(A)

# --- sticker: starburst + label
if a.sticker:
    sf, sl = fit_lines(a.sticker, 600, 118)
    S = Image.new("RGBA", (840, 440), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    cx, cy, n = 420, 220, 22
    burst = [(cx + (400 if i % 2 == 0 else 325) * math.cos(i * math.pi / n), cy + (210 if i % 2 == 0 else 170) * math.sin(i * math.pi / n)) for i in range(2 * n)]
    d.polygon([(x + 12, y + 14) for x, y in burst], fill=(0, 0, 0, 150))
    d.polygon(burst, fill=a.accent, outline=(255, 255, 255), width=14)
    lh = int(sf.size * 1.02); y0 = cy - lh * len(sl) / 2 - 10
    for i, ln in enumerate(sl):
        d.text((cx - sf.getlength(ln) / 2, y0 + i * lh), ln, font=sf, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0))
    S = S.rotate(-6, resample=Image.BICUBIC, expand=True)
    if a.sticker_scale != 1.0: S = S.resize((int(S.width * a.sticker_scale), int(S.height * a.sticker_scale)), Image.LANCZOS)
    if a.sticker_at:
        sx, sy = map(int, a.sticker_at.split(',')); pos = (sx - S.width // 2, sy - S.height // 2)
    else: pos = ((W - S.width) // 2, H - S.height - 70)
    canvas.alpha_composite(S, pos)

canvas.convert('RGB').save(a.out, quality=93)
print('thumbnail:', a.out)
