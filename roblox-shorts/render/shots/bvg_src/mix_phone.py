#!/usr/bin/env python3
"""The picture of "stuck in your phone": the Blender film (quit6.py) + the generated kitchen clip + the shots seen from outside, on a phone on the kitchen table.
mix_phone.py film.mp4 kitchen.mp4 out.mp4 [k/n] [quit7]   (quit7 = the cut without the kitchen: only the phone on the table)   (parts: join them with ffmpeg concat)"""
import subprocess, sys
import cv2
import numpy as np
W, H, FPS, END = 1080, 1920, 60, 3089
film, ai, out = sys.argv[1:4]; k, n = map(int, (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/")); f0, f1 = k * END // n, (k + 1) * END // n
A = []; c = cv2.VideoCapture(ai)
while True:
    ok, f = c.read()
    if not ok: break
    A.append(f)
ez = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
# time on the film, clip from-to (s), zoom from-to, centre x, y (fractions)
CUT = [(14.50, 17.10, .06, 1.74, 1.0, 1.14, .50, .52), (17.10, 18.30, 2.52, 3.94, 1.55, 1.7, .66, .58), (18.30, 19.10, 4.04, 4.86, 1.0, 1.0, .5, .5), (19.10, 20.24, 4.90, 5.75, 1.05, 1.25, .5, .56), (22.04, 23.56, 5.35, 6.33, 1.75, 2.0, .42, .52), (26.20, 27.68, 6.42, 7.0, 1.0, 1.12, .5, .5), (27.68, 29.22, 7.0, 7.5, 2.0, 2.15, .37, .50), (29.22, 30.38, 7.5, 7.8, 1.0, 1.0, .5, .5), (30.38, 31.24, 7.8, 8.0, 1.5, 1.9, .37, .50)]
Q7 = "quit7" in sys.argv
if Q7: CUT = []; END = 3212; f0, f1 = k * END // n, (k + 1) * END // n
FLOW = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); G = {}
def clip(t):  # the clip at any time, in between its 24 pictures a second (each half moves towards the other)
    x = min(t * 24, len(A) - 1.001); i = int(x); a = x - i; p, q = A[i], A[i + 1]
    if a < .04: return p
    if i not in G:
        g0, g1 = (cv2.cvtColor(z, cv2.COLOR_BGR2GRAY) for z in (p, q)); G.clear(); G[i] = FLOW.calc(g0, g1, None), FLOW.calc(g1, g0, None)
    u, v = G[i]; h, w = p.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    m = cv2.remap(p, X - u[..., 0] * a, Y - u[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); r = cv2.remap(q, X - v[..., 0] * (1 - a), Y - v[..., 1] * (1 - a), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(m, 1 - a, r, a, 0)
def crop(im, z, cx, cy, size=(W, H)):
    h, w = im.shape[:2]; cw, ch = w / z, h / z; x = min(max(cx * w - cw / 2, 0), w - cw); y = min(max(cy * h - ch / 2, 0), h - ch); s = size[0] / cw
    return cv2.warpAffine(im, np.float32([[s, 0, -x * s], [0, s, -y * s]]), size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
wood = A[12][860:1270, 60:290]; WOOD = cv2.GaussianBlur(cv2.resize(wood, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 9)  # the real table, out of focus
def rr(w, h, r):  # a mask with round corners
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1); [cv2.circle(m, p, r, 255, -1, cv2.LINE_AA) for p in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1))]; return m
B = 34; BODY = rr(W + 2 * B, H + 2 * B, 150); SCR = rr(W, H, 116)
def phone(im, z, rot):  # the film's own picture on a phone screen: z = 1 the screen fills the frame, .7 = the whole phone on the table
    ph = np.full((H + 2 * B, W + 2 * B, 3), (26, 20, 18), np.uint8); e = cv2.erode(BODY, np.ones((9, 9), np.uint8)); ph[(BODY > 0) & (e == 0)] = (150, 140, 134); s = SCR[..., None] / 255.; ph[B:B + H, B:B + W] = (im * s + ph[B:B + H, B:B + W] * (1 - s)).astype(np.uint8); cv2.circle(ph, (W // 2 + B, B + 62), 24, (14, 10, 10), -1, cv2.LINE_AA)
    M = cv2.getRotationMatrix2D((W / 2 + B, H / 2 + B), rot, z); M[:, 2] += (-B, -B); o = lambda x, d=0, i=cv2.INTER_AREA: cv2.warpAffine(x, M + np.float32([[0, 0, d], [0, 0, d * 1.4]]), (W, H), flags=cv2.INTER_LINEAR)
    sh = cv2.GaussianBlur(o(BODY, 26), (0, 0), 22)[..., None] / 255. * .6; m = o(BODY)[..., None] / 255.; bg = crop(WOOD, 1 + .25 * z, .5, .5) * (1 - sh); return (bg * (1 - m) + o(ph) * m).astype(np.uint8)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, f0 / FPS - .004):.4f}", "-i", film, "-frames:v", str(f1 - f0), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-threads", "2", out], stdin=subprocess.PIPE)
for f in range(f0, f1):
    b = dec.stdout.read(W * H * 3); im = np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == W * H * 3 and not (Q7 and f in (2039, 2040, 2063, 2064)) else im; t = f / FPS + 1e-6
    for a, e, c0, c1, z0, z1, cx, cy in CUT:
        if a <= t < e:
            u = (t - a) / (e - a); im = crop(clip(c0 + (c1 - c0) * u), z0 + (z1 - z0) * ez(u), cx, cy); im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 2.2), -.35, 0)
    if not Q7:
        if 2.93 <= t < 4.32: u = t - 2.93; im = phone(im, 1.12 - .42 * ez(u / .5) - .02 * u, 5 * ez(u / .5))
        if 40.44 <= t < 41.88: u = t - 40.44; im = phone(im, .70 + .02 * u + .4 * ez((u - 1.0) / .44), 5 - 5 * ez((u - 1.0) / .44))
    else:
        if 2.36 <= t < 3.78: u = t - 2.36; im = phone(im, 1.12 - .42 * ez(u / .5) - .02 * u, 5 * ez(u / .5))
        if 47.94 <= t < 49.26:  # she turns the phone off: the screen goes dark, then he is back
            u = t - 47.94; k_ = ez((u - .52) / .06) * (1 - ez((u - 1.12) / .1)); im = phone((im * (1 - .93 * k_)).astype(np.uint8), .74 - .02 * u, 4)
    enc.stdin.write(im.tobytes())
dec.stdout.close(); enc.stdin.close(); enc.wait(); print("mix part", k, f1 - f0)
