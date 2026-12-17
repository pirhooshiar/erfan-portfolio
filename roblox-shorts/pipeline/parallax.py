"""Free 2.5D "living still": turns a still into a moving camera shot with depth parallax.
No credits. Runs on CPU. Depth from Depth-Anything-V2-small (ONNX, downloaded once from Hugging Face).

Usage: python3 pipeline/parallax.py IN.png OUT.mp4 [--secs 5] [--move orbit|push|rise|drift] [--amp 1.0]
Writes a 1080x1920 30 fps clip. render.py plays images/<name>.mp4 automatically, so writing
images/<name>.mp4 turns that still into a moving shot.
"""
import argparse, os, urllib.request, numpy as np, cv2

MODEL = os.path.expanduser('~/.cache/blokko/depth_anything_v2_small.onnx')
URL = 'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx'
W, H, FPS = 1080, 1920, 30

def depth(img):
    import onnxruntime as ort
    if not os.path.exists(MODEL):
        os.makedirs(os.path.dirname(MODEL), exist_ok=True); urllib.request.urlretrieve(URL, MODEL)
    s = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
    x = cv2.resize(img, (518, 518))[:, :, ::-1].astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0].squeeze()
    d = cv2.resize(d, (img.shape[1], img.shape[0]))
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)          # 1 = near, 0 = far
    return cv2.GaussianBlur(d.astype(np.float32), (0, 0), 6)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--secs', type=float, default=5); ap.add_argument('--move', default='orbit')
    ap.add_argument('--amp', type=float, default=1.0); a = ap.parse_args()
    img = cv2.imread(a.inp)
    # cover-crop to 9:16 at a margin so edges never show
    M = 1.12; tw, th = int(W * M), int(H * M)
    sc = max(tw / img.shape[1], th / img.shape[0]); img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
    y0 = (img.shape[0] - th) // 2; x0 = (img.shape[1] - tw) // 2; img = img[y0:y0 + th, x0:x0 + tw]
    d = depth(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = int(a.secs * FPS)
    vw = cv2.VideoWriter(a.out + '.tmp.mp4', cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
    for i in range(n):
        t = i / max(1, n - 1); e = 0.5 - 0.5 * np.cos(np.pi * t)   # ease in-out
        A = 55 * a.amp
        if a.move == 'orbit':  dx, dy, z = A * (e - 0.5) * 2, 0, 1.0 + 0.04 * e
        elif a.move == 'push': dx, dy, z = 0, -A * 0.25 * e, 1.0 + 0.10 * e
        elif a.move == 'rise': dx, dy, z = 0, A * (e - 0.5) * 1.6, 1.03
        else:                  dx, dy, z = A * 0.6 * np.sin(2 * np.pi * t), A * 0.3 * np.sin(np.pi * t), 1.02 + 0.03 * e
        cx, cy = tw / 2, th / 2
        dz = d[(yy * (th / H)).astype(int).clip(0, th - 1), (xx * (tw / W)).astype(int).clip(0, tw - 1)]
        par = dz - 0.5                                          # near moves more, far moves opposite a little
        zz = z * (1 + 0.06 * (z - 1) / 0.1 * par) if a.move == 'push' else z
        mx = cx + (xx - W / 2) / zz * (tw / W) / M * 1.0 - dx * par
        my = cy + (yy - H / 2) / zz * (th / H) / M * 1.0 - dy * par
        vw.write(cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
    vw.release()
    os.system(f'ffmpeg -v error -y -i "{a.out}.tmp.mp4" -c:v libx264 -pix_fmt yuv420p -crf 18 "{a.out}" && rm "{a.out}.tmp.mp4"')
    print('parallax:', a.out, f'{a.secs}s', a.move)

if __name__ == '__main__':
    main()
