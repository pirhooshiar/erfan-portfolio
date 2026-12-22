#!/usr/bin/env python3
"""Cast v2 previews with the house renderer (render.js / Three.js, no Blender):
    python3 cast/v2/lineup.py lineup [ids...]   -> OUT/lineup.png   (the cast side by side, signature faces)
    python3 cast/v2/lineup.py faces [id]        -> OUT/faces.png    (face-pack grid on one head)
    python3 cast/v2/lineup.py kits              -> OUT/kits.png     (outfit-kit + variant row)
    python3 cast/v2/lineup.py one <id>          -> OUT/<id>.png     (front, 3/4, side, back)
Env: RENDER_NODE_MODULES (three + postprocessing), NODE_PATH (playwright). OUT defaults to the scratchpad cast_v2 folder.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INDEX = json.load(open(os.path.join(ROOT, "assets", "cast", "v2", "index.json")))
OUT = os.environ.get("CAST_V2_OUT", "/tmp/claude-0/s/300375406314/scratchpad/cast_v2")
NM = os.environ.get("RENDER_NODE_MODULES", "/tmp/claude-0/s/300375406314/scratchpad/render/node_modules")
CREW = ["blokko", "mia", "kai", "theo", "leo", "nova", "milo", "tim", "zack", "rex"]
PACK = ["neutral", "happy", "huge_shock", "squint_laugh", "skeptical", "teary", "fired_up", "smirk_cool", "sweat_nervous", "starry",
        "rage", "sleepy_z", "sob", "evil_grin", "chill_smirk", "blush_shy", "sparkle_eyes", "glow_red", "glow_green", "glow_blue", "glow_gray"]


def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def actor(cid, x, z=0, rot=0, face=None, pose=None, props=None, extra=None):
    e = INDEX[cid]
    sig = e.get("signature") or {}
    a = {"id": f"{cid}_{x}_{z}_{rot}", "asset": e["asset"], "wear": e["wear"], "pos": [x, 0, z], "rotY": rot, "blink": False, "idle": 0,
         "poses": [{"t": 0, "pose": pose or sig.get("pose", "stand")}], "faces": [{"t": 0, "face": face or sig.get("face", "happy")}],
         "props": props or []}
    a.update(extra or {})
    return a


def render(name, shot):
    os.makedirs(os.path.join(OUT, "_work"), exist_ok=True)
    sp = os.path.join(OUT, "_work", f"{name}.json")
    json.dump(shot, open(sp, "w"))
    mp4 = sp.replace(".json", ".mp4")
    env = dict(os.environ, RENDER_NODE_MODULES=NM, NODE_PATH=os.environ.get("NODE_PATH", "/opt/node-tools/node_modules"))
    r = subprocess.run(["node", os.path.join(ROOT, "render.js"), sp, "--out", mp4, "--frames", "0-0", "--stills", "0"],
                       capture_output=True, text=True, env=env)
    png = mp4.replace(".mp4", "_f000.png")
    if r.returncode or not os.path.exists(png):
        print(r.stdout[-1500:], r.stderr[-1500:])
        sys.exit(1)
    return png


def base(size, actors, cam_pos, target, fov=30, props=None):
    return {"name": "v2", "duration": 0.1, "fps": 30, "size": size, "light": "sunny_day", "msaa": 4, "bokeh": 0,
            "props": props or [{"id": f"cyc{i}", "asset": "cast/props/backdrop", "pos": [x, 0, 0]} for i, x in enumerate((-16, 0, 16))],
            "actors": actors, "camera": {"keys": [{"t": 0, "pos": cam_pos, "target": target, "fov": fov}], "handheld": 0, "bokeh": 0}}


def label(png, out, title, names, xs, W, y_lab):
    im = Image.open(png).convert("RGB")
    top = 80
    img = Image.new("RGB", (im.width, im.height + top), "#e9eaed")
    img.paste(im, (0, top))
    g = ImageDraw.Draw(img)
    g.text((28, 18), title, fill="#1b1d22", font=font(42))
    f = font(30)
    for n, x in zip(names, xs):
        tw = g.textlength(n, font=f)
        g.rounded_rectangle((x - tw / 2 - 12, top + y_lab - 4, x + tw / 2 + 12, top + y_lab + 38), 10, fill="#ffffffe0")
        g.text((x - tw / 2, top + y_lab), n, fill="#22252c", font=f)
    img.save(out, optimize=True)
    print("wrote", out, img.size, os.path.getsize(out) // 1024, "KB")


def lineup(ids, name="lineup", title="Blokko cast v2", rot=0, pose=None):
    sp = 4.6
    n = len(ids)
    xs = [(i - (n - 1) / 2) * sp for i in range(n)]
    acts = []
    for cid, x in zip(ids, xs):
        e = INDEX[cid]
        extra = {}
        if e["signature"].get("face", "").startswith("glow"):
            extra = {"eyeGlow": 1, "eyeGlowColor": "#3fb8ff" if "blue" in e["signature"]["face"] else "#ff3b3b", "eyeGlowKeys": []}
        acts.append(actor(cid, x, 0, rot, pose=pose, extra=extra))
    W, H = (3600, 1150) if n > 6 else (2400 if n <= 5 else 2800, 1100)
    half_w = (n * sp) / 2 + 0.6
    import math
    fov_h = 2 * math.degrees(math.atan(half_w / 40.0))
    fov = 2 * math.degrees(math.atan(math.tan(math.radians(fov_h / 2)) * H / W))
    png = render(name, base([W, H], acts, [0, 3.6, 40], [0, 3.6, 0], fov))
    # project x positions to pixels for labels
    k = W / 2 / half_w
    label(png, os.path.join(OUT, f"{name}.png"), title, [INDEX[c]["name"] for c in ids], [W / 2 + x * k for x in xs], W, H - 60)


def faces(cid="blokko", name="faces"):
    cols = 7
    rows = (len(PACK) + cols - 1) // cols
    dx, dy = 2.2, 2.55
    acts = []
    fy0 = 4.62 * INDEX[cid]["scale"]
    D0 = 20.0
    pts = []
    for i, f in enumerate(PACK):
        r, c = divmod(i, cols)
        z = 2.0 * r
        k = (D0 - z) / D0
        x = (c - (cols - 1) / 2) * dx * k
        Y = fy0 + 0.25 + ((rows - 1) / 2 - r) * dy * k - 0.25 * k
        a = actor(cid, x, z, 0, face=f, pose="stand", extra={"scale": k})
        a["pos"] = [x, Y - fy0 * k, z]
        acts.append(a)
        pts.append((f, c, r))
    W, H = 2600, 1250
    import math
    vis_h = rows * dy + 0.6
    fov = 2 * math.degrees(math.atan(vis_h / 2 / D0))
    png = render(name, base([W, H], acts, [0, fy0 + 0.25, D0], [0, fy0 + 0.25, 0], fov,
                            props=[{"id": "cyc", "asset": "cast/props/backdrop", "pos": [0, 0, -2]}]))
    ppu = H / vis_h
    xs = [W / 2 + (c - (cols - 1) / 2) * dx * ppu for (_, c, _) in pts]
    im = Image.open(png).convert("RGB")
    top = 80
    img = Image.new("RGB", (W, H + top), "#e9eaed")
    img.paste(im, (0, top))
    g = ImageDraw.Draw(img)
    g.text((28, 18), f"Face pack v3 ({len(PACK)} faces) on {INDEX[cid]['name']}", fill="#1b1d22", font=font(42))
    f = font(24)
    for (fname, c, r), x in zip(pts, xs):
        y = top + H / 2 + (r - (rows - 1) / 2) * dy * ppu + 0.78 * ppu
        tw = g.textlength(fname, font=f)
        g.rounded_rectangle((x - tw / 2 - 8, y - 2, x + tw / 2 + 8, y + 30), 8, fill="#ffffffe0")
        g.text((x - tw / 2, y), fname, fill="#22252c", font=f)
    out = os.path.join(OUT, f"{name}.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size, os.path.getsize(out) // 1024, "KB")


def heads_row(ids, rot, name, size=(2600, 760)):
    """Close-up head row: every head centred at the same height (actor y shifted by its scale)."""
    sp, Y = 2.75, 5.0
    n = len(ids)
    xs = [(i - (n - 1) / 2) * sp for i in range(n)]
    acts = []
    for cid, x in zip(ids, xs):
        e = INDEX[cid]
        hs = json.load(open(os.path.join(HERE, (e.get("variant_of") or cid) + ".json")))["build"].get("body", {}).get("head", 1.0)
        sc = json.load(open(os.path.join(HERE, (e.get("variant_of") or cid) + ".json")))["build"].get("scale", 1.0)
        hy = (4.0 + 0.62 * hs) * sc
        extra = {"scale": sc} if False else {}
        a = actor(cid, x, 0, rot, pose="stand", extra=extra)
        a["pos"] = [x, Y - hy, 0]
        acts.append(a)
    import math
    W, H = size
    half_w = n * sp / 2
    fov_h = 2 * math.degrees(math.atan(half_w / 18.0))
    fov = 2 * math.degrees(math.atan(math.tan(math.radians(fov_h / 2)) * H / W))
    return render(name, base([W, H], acts, [0, Y + 0.25, 18], [0, Y + 0.15, 0], fov)), xs, half_w


def heads(ids=None):
    """Close-up grid of the crew's heads: front row and 3/4 row for each half of the cast."""
    ids = ids or CREW
    rows = []
    for k in range(0, len(ids), 5):
        grp = ids[k:k + 5]
        for rot, tag in ((0, "front"), (-38, "3/4")):
            png, xs, half_w = heads_row(grp, rot, f"_heads_{k}_{tag.replace('/', '')}")
            im = Image.open(png).convert("RGB")
            g = ImageDraw.Draw(im)
            f = font(30)
            kpx = im.width / 2 / half_w
            for cid, x in zip(grp, xs):
                nm = INDEX[cid]["name"] + ("" if tag == "front" else " 3/4")
                tw = g.textlength(nm, font=f)
                cx = im.width / 2 + x * kpx
                g.rounded_rectangle((cx - tw / 2 - 10, im.height - 54, cx + tw / 2 + 10, im.height - 14), 10, fill="#ffffff")
                g.text((cx - tw / 2, im.height - 50), nm, fill="#22252c", font=f)
            rows.append(im)
    top = 80
    img = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + top), "#e9eaed")
    ImageDraw.Draw(img).text((28, 18), "Cast v3 hair: close-ups", fill="#1b1d22", font=font(42))
    y = top
    for r in rows:
        img.paste(r, (0, y)); y += r.height
    out = os.path.join(OUT, "heads.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size)


def one(cid):
    sp = 4.2
    views = [(-1.5 * sp, 0), (-0.5 * sp, -35), (0.5 * sp, -90), (1.5 * sp, 180)]
    acts = [actor(cid, x, 0, r, pose="stand", face=INDEX[cid]["signature"].get("face")) for x, r in views]
    png = render(f"one_{cid}", base([1800, 1000], acts, [0, 3.3, 22], [0, 3.0, 0], 32))
    Image.open(png).convert("RGB").save(os.path.join(OUT, f"{cid}.png"), optimize=True)
    print("wrote", os.path.join(OUT, f"{cid}.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "lineup"
    rest = sys.argv[2:]
    if cmd == "lineup":
        if rest:
            lineup(rest)
        else:  # two rows of five, stacked into one image
            lineup(CREW[:5], name="_row1", title="Blokko cast v2")
            lineup(CREW[5:], name="_row2", title=" ")
            a, b = Image.open(os.path.join(OUT, "_row1.png")), Image.open(os.path.join(OUT, "_row2.png"))
            img = Image.new("RGB", (a.width, a.height + b.height - 80), "#e9eaed")
            img.paste(a, (0, 0)); img.paste(b.crop((0, 80, b.width, b.height)), (0, a.height))
            img.save(os.path.join(OUT, "lineup.png"), optimize=True)
            print("wrote lineup.png", img.size, os.path.getsize(os.path.join(OUT, "lineup.png")) // 1024, "KB")
    elif cmd == "faces":
        faces(*(rest or ["blokko"]))
    elif cmd == "kits":  # two rows
        ids = rest or ["blokko_hood", "blokko_knight", "blokko_winter", "mia_winter", "theo_adventure", "leo_school", "nova_royal",
                       "tim_scholar", "zack_power", "rex_power", "milo_eyes", "kai"]
        lineup(ids[:6], name="_k1", title="Variants + outfit kits (medieval, winter, school, adventure, power)")
        lineup(ids[6:], name="_k2", title=" ")
        a, b = Image.open(os.path.join(OUT, "_k1.png")), Image.open(os.path.join(OUT, "_k2.png"))
        img = Image.new("RGB", (a.width, a.height + b.height - 80), "#e9eaed")
        img.paste(a, (0, 0)); img.paste(b.crop((0, 80, b.width, b.height)), (0, a.height))
        img.save(os.path.join(OUT, "kits.png"), optimize=True)
        print("wrote kits.png", img.size)
    elif cmd == "lineup3":  # v3 hair: front row + 3/4 row of the crew
        parts = []
        for k, (grp, rot, tag) in enumerate(((CREW[:5], 0, "front"), (CREW[5:], 0, "front"), (CREW[:5], -35, "3/4"), (CREW[5:], -35, "3/4"))):
            lineup(grp, name=f"_l3_{k}", title=f"Blokko cast v3 hair ({tag})" if k in (0, 2) else " ", rot=rot)
            parts.append(Image.open(os.path.join(OUT, f"_l3_{k}.png")))
        img = Image.new("RGB", (parts[0].width, sum(p.height for p in parts) - 80 * 2), "#e9eaed")
        y = 0
        for k, p in enumerate(parts):
            if k in (1, 3):
                p = p.crop((0, 80, p.width, p.height))
            img.paste(p, (0, y)); y += p.height
        img.save(os.path.join(OUT, "lineup.png"), optimize=True)
        print("wrote", os.path.join(OUT, "lineup.png"), img.size)
    elif cmd == "heads":
        heads(rest or None)
    elif cmd == "one":
        for c in rest:
            one(c)
