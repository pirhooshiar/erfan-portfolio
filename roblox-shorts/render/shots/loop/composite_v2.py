# Droste composite + grade for blender/loop_city.py: level L+1 goes into the opening (alpha 0) of level L, deepest
# first, in scene-linear light (premultiplied EXRs), then one tone map for the whole frame (so every level is graded
# identically and the seam stays exact).
#   python shots/loop/composite_v2.py RAW_DIR OUT_DIR [--exp 1.0] [--sat 1.1] [--flat #6f8a5c] [--scale 1080x1920]
import json, os, sys
import bpy  # only to read EXR
import cv2, numpy as np
raw, out = sys.argv[1], sys.argv[2]
opt = lambda k, d: sys.argv[sys.argv.index('--' + k) + 1] if '--' + k in sys.argv else d
exp, sat, flat = float(opt('exp', 1.0)), float(opt('sat', 1.1)), opt('flat', '#6f8a5c')
scale = opt('scale', None)
only = opt('frames', None)
os.makedirs(out, exist_ok=True)
meta = json.load(open(os.path.join(raw, 'meta.json')))
srgb2lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
fc = np.array([srgb2lin(int(flat[i:i + 2], 16) / 255) for i in (1, 3, 5)], np.float32)


def load(p):
    im = bpy.data.images.load(p)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1]  # Blender rows are bottom-up


def tonemap(x):
    """ACES filmic fit (Narkowicz), per channel: punchy, saturated, soft shoulder (no clipped whites)."""
    x = x * exp
    y = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    if sat != 1.0:
        l = (y @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        y = np.clip(l + (y - l) * sat, 0, 1)
    return np.where(y <= 0.0031308, y * 12.92, 1.055 * np.power(y, 1 / 2.4) - 0.055)


frames = sorted(meta, key=int)
if only:
    a_, b_ = map(int, only.split('-')); frames = [f for f in frames if a_ <= int(f) <= b_]
for f in frames:
    levels = meta[f]['levels']
    acc = None
    for L in reversed(range(len(levels))):
        p = os.path.join(raw, f'L{L}_{int(f):04d}.exr')
        if levels[L]['empty'] or not os.path.exists(p):
            continue
        im = load(p)
        under = acc if acc is not None else fc  # deepest level: its opening is under a pixel -> flat colour
        acc = im[..., :3] + under * (1 - im[..., 3:4])  # premultiplied over
    img = tonemap(acc)
    img = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)[..., ::-1]
    if scale:
        W, H = map(int, scale.split('x'))
        if img.shape[1] != W:
            img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(os.path.join(out, f'f{int(f):04d}.png'), img)
print('composited', len(frames))
