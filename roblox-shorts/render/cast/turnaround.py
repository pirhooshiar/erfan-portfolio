#!/usr/bin/env python3
"""Turnaround stills for the cast library (front, 3/4, side, signature pose) + a face-set strip, rendered with the
house renderer (render.js, Three.js) so clothing paint, faces and hair look exactly as they will in a Short.

    python3 cast/turnaround.py [ids...] [--out DIR] [--workers 2]   # default: every id in assets/cast/index.json
    python3 cast/turnaround.py --sheet                             # only (re)build DIR/sheet.jpg from existing stills

Needs node + playwright (+ RENDER_NODE_MODULES pointing at three/postprocessing) and Pillow.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, "assets", "cast", "index.json")
args = sys.argv[1:]


def opt(k, d):
    return args[args.index(k) + 1] if k in args else d


OUT = opt("--out", "/tmp/claude-0/s/300375406314/scratchpad/cast_stills")
WORK = os.path.join(OUT, "_work")
NM = os.environ.get("RENDER_NODE_MODULES", "/tmp/claude-0/s/300375406314/scratchpad/render/node_modules")
W, H = 1800, 1000
ROWS, COLS = 2.6, 2.3
FACES9 = ["neutral", "happy", "laugh", "shocked", "sad", "angry", "smug", "scared", "determined"]


def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def shot_for(cid, e, scale):
    base = {"blink": False, "idle": 0, "wear": e["wear"]} if e.get("wear") else {"blink": False, "idle": 0}
    sig = e.get("signature") or {}
    actors = []
    sp = 4.3 * max(scale, 0.85)
    views = [(-1.5 * sp, 0, "neutral", "stand", []), (-0.5 * sp, -32, "happy", "stand", []), (0.5 * sp, -90, "neutral", "stand", []),
             (1.5 * sp, -14, sig.get("face", "happy"), sig.get("pose", "stand"), sig.get("props", []))]
    faces = e["faces"]
    for i, (x, ry, face, pose, props) in enumerate(views):
        face = faces.get(face, face)
        a = dict(base, id=f"{cid}_v{i}", asset=e["asset"], pos=[x, 0, 0], rotY=ry, poses=[{"t": 0, "pose": pose}],
                 faces=[{"t": 0, "face": face}], props=props)
        for k, v in (sig.get("actor") or {}).items() if i == 3 else []:
            a[k] = v
        actors.append(a)
    # face grid (3 x 3), off to the side, filmed on frame 1. Lower rows stand closer to the camera (covering the
    # bodies of the row above) and are scaled down to match, so every head reads the same size.
    D0 = 19.0
    fy0 = 4.62 * scale  # head centre height of an unscaled actor
    cy = fy0 + 0.25     # face camera height
    for i, f in enumerate(FACES9):
        r, c = divmod(i, 3)
        z = 2.0 * r
        k = (D0 - z) / D0
        hr = fy0 + (1 - r) * ROWS * scale
        Y = cy + (hr - cy) * k
        actors.append(dict(base, id=f"f{i}", asset=e["asset"], pos=[200 + (c - 1) * COLS * scale * k, Y - fy0 * k, z],
                           scale=k, rotY=0, poses=[{"t": 0, "pose": "stand"}], faces=[{"t": 0, "face": faces.get(f, f)}]))
    d = 18.5 * max(scale, 0.9)
    hy = 2.75 * scale
    fy = 4.62 * scale  # head centre height
    return {"name": f"ta_{cid}", "duration": 0.1, "fps": 30, "size": [W, H], "light": "sunny_day", "msaa": 4, "bokeh": 0,
            "props": [{"id": "cyc", "asset": "cast/props/backdrop", "pos": [0, 0, 0]}, {"id": "cyc2", "asset": "cast/props/backdrop", "pos": [200, 0, 0]}],
            "actors": actors,
            "camera": {"keys": [{"t": 0, "pos": [0, hy + 0.7, d], "target": [0, hy, 0], "fov": 30},
                                {"t": 1 / 30, "pos": [200, fy + 0.25, D0], "target": [200, fy, 0], "fov": 30, "cut": True}],
                       "handheld": 0, "bokeh": 0}}


def render(cid, e):
    os.makedirs(WORK, exist_ok=True)
    scale = e.get("scale", 1.0)
    sp = os.path.join(WORK, f"ta_{cid}.json")
    json.dump(shot_for(cid, e, scale), open(sp, "w"))
    mp4 = os.path.join(WORK, f"ta_{cid}.mp4")
    env = dict(os.environ, RENDER_NODE_MODULES=NM, NODE_PATH=os.environ.get("NODE_PATH", "/opt/node22/lib/node_modules"))
    r = subprocess.run(["node", os.path.join(ROOT, "render.js"), sp, "--out", mp4, "--frames", "0-1", "--stills", "0,1"],
                       capture_output=True, text=True, env=env)
    f0, f1 = mp4.replace(".mp4", "_f000.png"), mp4.replace(".mp4", "_f001.png")
    if r.returncode or not os.path.exists(f0):
        print("FAILED", cid, r.stdout[-800:], r.stderr[-800:])
        return
    compose(cid, e, f0, f1)
    print("ok", cid)


def compose(cid, e, f0, f1):
    a = Image.open(f0).convert("RGB")
    b = Image.open(f1).convert("RGB")
    gw = 760
    grid = b.crop(((W - gw) // 2, 0, (W + gw) // 2, H))
    img = Image.new("RGB", (W + gw, H + 70), "#e9eaed")
    img.paste(a, (0, 70))
    img.paste(grid, (W, 70))
    g = ImageDraw.Draw(img)
    g.text((24, 14), f"{e['name']}  ·  cast/{cid}", fill="#1b1d22", font=font(40))
    g.text((W - 700, 22), "front  ·  3/4  ·  side  ·  signature  |  face set", fill="#5a5e66", font=font(28))
    fx = font(22)
    for i, f in enumerate(FACES9):
        r, c = divmod(i, 3)
        tw = g.textlength(f, font=fx)
        vis = 2 * 19.0 * 0.26795  # visible height (studs) of the face camera
        x0 = W + gw / 2 + (c - 1) * COLS / vis * H - tw / 2
        y0 = 70 + H / 2 + (r - 1) * ROWS / vis * H + 0.62 / vis * H
        g.rounded_rectangle((x0 - 8, y0 - 2, x0 + tw + 8, y0 + 28), 8, fill="#ffffffd0")
        g.text((x0, y0), f, fill="#2a2d34", font=fx)
    img.save(os.path.join(OUT, f"{cid}.jpg"), quality=88)


def sheet():
    idx = json.load(open(INDEX))
    order = {"superhero": 0, "oneoff": 1, "oneoff+crew": 1, "crew": 2, "crowd": 3}
    ids = sorted((k for k in idx if os.path.exists(os.path.join(OUT, f"{k}.jpg"))), key=lambda k: (order.get(idx[k]["series"], 9), k != "kai", k))
    tw = 600
    cols = 5
    tiles = []
    for k in ids:
        im = Image.open(os.path.join(OUT, f"{k}.jpg"))
        im = im.resize((tw, int(im.height * tw / im.width)))
        tiles.append(im)
    th = tiles[0].height
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGB", (cols * tw, rows * th), "#ffffff")
    for i, t in enumerate(tiles):
        S.paste(t, ((i % cols) * tw, (i // cols) * th))
    S.save(os.path.join(OUT, "sheet.jpg"), quality=85)
    print("sheet", len(tiles), S.size)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--sheet" in args:
        sheet()
        sys.exit()
    idx = json.load(open(INDEX))
    ids = [a for a in args if not a.startswith("--") and a not in (opt("--out", None), opt("--workers", None))] or list(idx)
    with ThreadPoolExecutor(int(opt("--workers", "2"))) as ex:
        list(ex.map(lambda k: render(k, idx[k]), ids))
    sheet()
