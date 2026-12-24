"""Anime-style Blokko character: painted outfit, detailed eyes, layered blade hair. Our own designs only (never a show's character).
python anime_look.py out.png [--view front|three|back|face] [--w 720] [--spp 24] [--who nobody]"""
import bpy, math, random, argparse, os, sys, tempfile
from mathutils import Vector as V, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft_hair
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--view", default="three"); ap.add_argument("--w", type=int, default=720)
ap.add_argument("--spp", type=int, default=24); ap.add_argument("--who", default="nobody"); ap.add_argument("--face", default="smile"); A = ap.parse_args()
LOOK = {"nobody": dict(skin="#e9b48f", style="choppy", hair=("#14121c", "#2c2838", "#e86a24"), cloth="#17161f", cloth2="#22202e", glow="#ff7a2e", glow2="#ffb36b", iris=("#ffcf5a", "#e2531c", "#5a1408"), trim="#3a3648"),
 "milo": dict(skin="#efc3a0", hair=("#3a2016", "#7d482d", "#b87646"), style="messy", cloth="#1f8f8a", cloth2="#1a7b78", glow="#f4ead8", glow2="#ffffff", iris=("#a8e07a", "#3f8f4a", "#143a1c"), trim="#12605f", legs="#33507e", brow=0, lash=0),
 "dad": dict(skin="#e8b893", hair=("#241711", "#4e3222", "#7d5436"), style="short", cloth="#a63a32", cloth2="#8c2f2a", glow="#2a2a36", glow2="#e9ddc6", iris=("#c79a5e", "#7a4a22", "#2e1808"), trim="#6d211f", legs="#4a4438", plaid=1, stubble=1, brow=0, lash=0),
 "june": dict(skin="#c98d62", hair=("#1c1110", "#46281f", "#744534"), style="long", cloth="#e8b23a", cloth2="#d39c2c", glow="#5a3a8a", glow2="#8a66c4", iris=("#b98a5a", "#5e3a1e", "#22120a"), trim="#a8781c", legs="#3a3550", brow=0),
 "kid2": dict(skin="#f0c8a6", hair=("#111118", "#262633", "#454559"), style="choppy", cloth="#3a3d4c", cloth2="#30333f", glow="#c7f04a", glow2="#ecffb0", iris=("#9ad0ff", "#3a7ac8", "#122a55"), trim="#22242e", legs="#23242c", brow=1, lash=0),
 "curly": dict(skin="#8a5a3c", hair=("#140c08", "#33201a", "#5a3a2a"), style="curly", cloth="#e6e2d8", cloth2="#d4cfc2", glow="#d8483a", glow2="#ff8a70", iris=("#c08a4a", "#6a3e1c", "#241006"), trim="#a8a294", legs="#5a6e8c", brow=0, lash=0)}[A.who]
HOT = A.who == "nobody"; ANIME = A.face == "anime"  # the anime version was dropped by the owner on Dec 24; block faces + soft hair are the standard
TMP = tempfile.mkdtemp()
def rgb(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def lin(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in [x / 255 for x in rgb(h)[:3]]) + (1,)
def bez(p, n=40):
    out = []
    for i in range(n + 1):
        q = [V((*x, 0)) if len(x) == 2 else V(x) for x in p]; t = i / n
        while len(q) > 1: q = [q[k].lerp(q[k + 1], t) for k in range(len(q) - 1)]
        out.append(q[0])
    return out
def stroke(d, p, w, col, a=.0, b=.0, peak=.4):  # a brush stroke that tapers at both ends
    c = bez(p); L, R = [], []
    for i, q in enumerate(c):
        t = i / (len(c) - 1); r = w * ((t / peak) ** .7 if t < peak else ((1 - t) / (1 - peak)) ** .8); r = max(r, w * (a if t < peak else b)) / 2
        u = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); L.append((q.x - u.y * r, q.y + u.x * r)); R.append((q.x + u.y * r, q.y - u.x * r))
    d.polygon(L + R[::-1], fill=col)
def shade(im, top=1.12, bot=.72):
    x = np.asarray(im.convert("RGB")).astype(float); g = np.linspace(top, bot, x.shape[0])[:, None, None]; return Image.fromarray(np.clip(x * g, 0, 255).astype("uint8"))
def panel(part, side, seed):
    """one painted face of the outfit; coordinates are 0..1 across, 0..1 down"""
    tall = 2 if part != "foot" else 1; W, H = (1024 if part == "torso" and side in "fb" else 512) * 2, 512 * 2 * tall; r = random.Random(seed)
    im = Image.new("RGB", (W, H), rgb(LOOK["cloth"])[:3]); d = ImageDraw.Draw(im); P = lambda *a: [(x * W, y * H) for x, y in a]; k = 1024
    line = (6, 5, 10); g, g2, c2 = rgb(LOOK["glow"])[:3], rgb(LOOK["glow2"])[:3], rgb(LOOK["cloth2"])[:3]
    def fold(pts, w, hot=True):  # dark crease, colour ridge, hot core
        q = P(*pts); stroke(d, [(x + 9, y + 12) for x, y in q], w * k * 1.5, line); stroke(d, q, w * k, g if hot else rgb(LOOK["trim"])[:3])
        if hot: stroke(d, q, w * k * .38, g2, peak=.35)
    for _ in range(5): x, y = r.random(), r.random(); stroke(d, P((x, y), (x + r.uniform(-.2, .2), y + .12), (x + r.uniform(-.3, .3), y + .3)), .09 * k, c2)
    if part == "torso" and side == "f":
        d.polygon(P((.0, 0), (.36, 0), (.62, .52), (.55, 1), (0, 1)), fill=c2); stroke(d, P((.36, -.02), (.64, .5), (.55, 1.03)), .022 * k, line, 1, 1); stroke(d, P((.385, -.02), (.665, .5), (.575, 1.03)), .016 * k, g, 1, 1)
        fold([(.06, .16), (.2, .24), (.38, .2)], .035); fold([(.08, .5), (.24, .46), (.4, .56)], .03); fold([(.94, .3), (.86, .42), (.74, .44)], .034); fold([(.95, .62), (.84, .6), (.74, .68)], .026)
        fold([(.04, .66), (.18, .74), (.3, .68)], .03); fold([(.4, .3), (.46, .46), (.38, .62)], .036); fold([(.97, .16), (.84, .2), (.78, .3)], .03); fold([(.7, .72), (.8, .8), (.93, .78)], .026); fold([(.12, .78), (.26, .7), (.42, .74)], .02, 0); fold([(.9, .12), (.8, .2), (.68, .18)], .02, 0)
        cx, cy, R = .8, .3, .0  # chest badge: a broken ring (a zero, for Doctor Nobody)
        for a0, a1 in ((200, 340), (20, 160)): d.arc([W * .2 - 78, H * .345 - 78, W * .2 + 78, H * .345 + 78], a0, a1, fill=g2, width=20)
        d.rectangle(P((0, .87), (1, .95))[0] + P((0, .87), (1, .95))[1], fill=(12, 11, 17)); d.rectangle((0, .87 * H, W, .87 * H + 7), fill=g); d.rounded_rectangle((W * .52, .855 * H, W * .64, .965 * H), 22, fill=g, outline=line, width=10); d.rounded_rectangle((W * .55, .885 * H, W * .61, .935 * H), 10, fill=(16, 14, 22))
    elif part == "torso" and side == "b":
        for a0, a1 in ((205, 345), (25, 165)): d.arc([W * .5 - 330, H * .4 - 330, W * .5 + 330, H * .4 + 330], a0, a1, fill=line, width=92); d.arc([W * .5 - 320, H * .4 - 320, W * .5 + 320, H * .4 + 320], a0, a1, fill=g, width=64); d.arc([W * .5 - 300, H * .4 - 300, W * .5 + 300, H * .4 + 300], a0, a1, fill=g2, width=18)
        stroke(d, P((.86, .08), (.5, .4), (.14, .72)), .05 * k, g, .3, .0); d.rectangle((0, .87 * H, W, .95 * H), fill=(12, 11, 17)); d.rectangle((0, .87 * H, W, .87 * H + 7), fill=g)
    elif part == "torso": fold([(.5, .1), (.3, .35), (.62, .6)], .03); d.rectangle((0, .87 * H, W, .95 * H), fill=(12, 11, 17)); d.rectangle((0, .87 * H, W, .87 * H + 7), fill=g)
    elif part == "arm":
        for y in (.2, .29): stroke(d, P((.12, y), (.5, y + .13), (.88, y)), .05 * k, line, .5, .5); stroke(d, P((.14, y), (.5, y + .125), (.86, y)), .03 * k, g if y < .25 else rgb(LOOK["trim"])[:3], .5, .5)
        fold([(.16, .5), (.4, .5), (.78, .62)], .05); fold([(.86, .44), (.7, .6), (.82, .78)], .04); fold([(.2, .74), (.42, .67), (.6, .76)], .028, 0)
        d.rectangle((0, .8 * H, W, .87 * H), fill=(12, 11, 17)); d.rectangle((0, .8 * H, W, .8 * H + 9), fill=g); d.rectangle((0, .87 * H, W, H), fill=(28, 26, 36))
        for i in range(1, 4): d.line((W * i / 4, .91 * H, W * i / 4, H), fill=line, width=12)
    elif part == "leg":
        fold([(.2, .08), (.3, .22), (.16, .36)], .045); fold([(.8, .16), (.6, .3), (.72, .46)], .034); fold([(.24, .56), (.5, .5), (.8, .6)], .03, 0); fold([(.2, .7), (.5, .62), (.74, .72)], .03)
        d.rectangle((0, .8 * H, W, H), fill=(14, 13, 19)); d.rectangle((0, .8 * H, W, .8 * H + 12), fill=rgb(LOOK["trim"])[:3]); d.rectangle((0, .95 * H, W, H), fill=g); d.rectangle((0, .95 * H, W, .95 * H + 10), fill=g2)
        for y in (.84, .88, .92): d.line((W * .3, y * H, W * .7, y * H), fill=rgb(LOOK["trim"])[:3], width=16)
    if not HOT: im = casual(part, side, seed, W, H, fold_seed=seed)
    f = f"{TMP}/{part}_{side}_{seed}.png"; shade(im.resize((W // 2, H // 2), Image.LANCZOS)).save(f); return f
def casual(part, side, seed, W, H, fold_seed):
    r = random.Random(fold_seed); base = LOOK["legs"] if part == "leg" else LOOK["cloth"]; b = np.array(rgb(base)[:3], float); dk, md, lt = [tuple(int(v) for v in np.clip(b * k, 0, 255)) for k in (.62, .82, 1.2)]
    im = Image.new("RGB", (W, H), rgb(base)[:3]); d = ImageDraw.Draw(im); P = lambda *a: [(x * W, y * H) for x, y in a]; k = 1024; ink = tuple(int(v) for v in b * .42); acc, acc2 = rgb(LOOK["glow"])[:3], rgb(LOOK["glow2"])[:3]
    if LOOK.get("plaid") and part != "leg":
        g = 150
        for x in range(0, W, g): d.rectangle((x, 0, x + g * .42, H), fill=md)
        ov = Image.new("L", im.size, 0); o = ImageDraw.Draw(ov)
        for y in range(0, H, g): o.rectangle((0, y, W, y + g * .42), fill=120)
        im.paste(Image.new("RGB", im.size, ink), (0, 0), ov); d = ImageDraw.Draw(im)
        for x in range(int(g * .7), W, g): d.line((x, 0, x, H), fill=acc2, width=5)
        for y in range(int(g * .7), H, g): d.line((0, y, W, y), fill=acc2, width=5)
    def f(pts, w): q = P(*pts); stroke(d, [(x - 8, y - 12) for x, y in q], w * k * .8, lt); stroke(d, q, w * k, dk); stroke(d, q, w * k * .35, ink)
    for _ in range(3): x, y = r.random(), r.random() * .8; stroke(d, P((x, y), (x + .1, y + .12), (x - .1, y + .28)), .10 * k, md)
    if part == "torso":
        f([(.03, .2), (.16, .27), (.3, .22)], .026); f([(.97, .24), (.86, .3), (.74, .24)], .026); f([(.04, .62), (.16, .7), (.3, .66)], .03); f([(.96, .6), (.84, .72), (.7, .68)], .03); f([(.1, .84), (.3, .78), (.46, .83)], .022); f([(.9, .85), (.72, .8), (.58, .84)], .022)
        if side == "f" and not LOOK.get("plaid"):  # hoodie: neck, strings, kangaroo pocket, chest stripe
            d.rectangle((0, .3 * H, W, .37 * H), fill=acc); d.rectangle((0, .375 * H, W, .39 * H), fill=acc2)
            d.line(P((.24, .9), (.31, .6), (.69, .6), (.76, .9)), fill=ink, width=12, joint="curve"); d.line(P((.27, .9), (.33, .625), (.67, .625), (.73, .9)), fill=lt, width=5)
            for x, y in ((.41, .27), (.59, .31)): d.line(P((x, 0), (x + (.012 if x < .5 else -.012), y)), fill=(250, 246, 238), width=17); d.rounded_rectangle((x * W - 12, y * H - 6, x * W + 14, y * H + 44), 8, fill=ink)
        if side == "f" and LOOK.get("plaid"):  # open shirt collar and buttons over a tee
            d.polygon(P((.36, 0), (.64, 0), (.5, .22)), fill=(238, 232, 220)); d.line(P((.36, 0), (.5, .22), (.64, 0)), fill=ink, width=14); d.line(P((.5, .22), (.5, 1)), fill=ink, width=12)
            for y in (.32, .5, .68, .84): d.ellipse((W * .525 - 17, y * H - 17, W * .525 + 17, y * H + 17), fill=acc2, outline=ink, width=5)
            d.rectangle((W * .68, H * .3, W * .9, H * .32), fill=ink); d.line(P((.68, .3), (.68, .5), (.79, .55), (.9, .5), (.9, .3)), fill=ink, width=8)
        d.rectangle((0, .93 * H, W, H), fill=dk)
        for x in range(0, W, 34): d.line((x, .93 * H, x, H), fill=ink, width=5)
    elif part == "arm":
        f([(.1, .16), (.45, .27), (.85, .18)], .04); f([(.14, .42), (.45, .43), (.8, .54)], .042); f([(.88, .36), (.7, .5), (.8, .66)], .034); f([(.18, .63), (.42, .58), (.62, .66)], .03)
        if not LOOK.get("plaid"): d.rectangle((0, .3 * H, W, .335 * H), fill=acc); d.rectangle((0, .3375 * H, W, .345 * H), fill=acc2)
        d.rectangle((0, .74 * H, W, .81 * H), fill=dk); [d.line((x, .74 * H, x, .81 * H), fill=ink, width=5) for x in range(0, W, 34)]; d.rectangle((0, .81 * H, W, H), fill=rgb(LOOK["skin"])[:3]); d.rectangle((0, .81 * H, W, .825 * H), fill=tuple(int(v * .72) for v in rgb(LOOK["skin"])[:3]))
    else:
        for _ in range(420): x, y = r.random() * W, r.random() * H; d.line((x, y, x + r.uniform(-4, 4), y + r.uniform(14, 40)), fill=lt if r.random() < .5 else md, width=2)
        f([(.16, .06), (.3, .18), (.14, .3)], .036); f([(.86, .1), (.64, .22), (.8, .36)], .032); f([(.2, .48), (.5, .42), (.82, .5)], .034); f([(.22, .58), (.5, .53), (.76, .6)], .026); f([(.12, .73), (.45, .78), (.9, .73)], .036)
        d.rectangle((0, .8 * H, W, .82 * H), fill=ink); d.rectangle((0, .82 * H, W, H), fill=(240, 236, 228)); d.polygon(P((0, .87), (.3, .84), (.7, .84), (1, .87), (1, .95), (0, .95)), fill=acc if not LOOK.get("plaid") else (96, 62, 40)); d.rectangle((0, .95 * H, W, H), fill=(250, 248, 242)); d.line((0, .95 * H, W, .95 * H), fill=ink, width=9)
        if side == "f": [d.line((W * .32, y * H, W * .68, y * H), fill=(250, 248, 242), width=18) for y in (.865, .895, .925)]
    return im
def block_face(kind="smile"):
    """The simple block face: flat black eyes, a line for a mouth. Drawn by us, nothing copied from the platform."""
    N = 2048; im = Image.new("RGB", (N, N), rgb(LOOK["skin"])[:3]); d = ImageDraw.Draw(im); k = (18, 14, 16); W = lambda p: [(x * N, y * N) for x, y in p]
    for m in (-1, 1):
        x = .5 + m * .135
        if kind == "happy": stroke(d, W([(x - .06, .47), (x, .39), (x + .06, .47)]), 40, k, .5, .5)
        else: d.ellipse((N * (x - .036), N * .395, N * (x + .036), N * .515), fill=k); d.ellipse((N * (x - .02), N * .412, N * (x + .003), N * .442), fill=(255, 255, 255))
        a, b = {"smile": (.012, .012), "worried": (-.03, .02), "angry": (.05, -.012)}.get(kind, (0, 0)); stroke(d, W([(x - m * .055, .345 + a), (x, .322 + a * .55), (x + m * .06, .345 + b)]), 25, k, .5, .3)
    if kind == "angry": stroke(d, W([(.40, .655), (.52, .665), (.62, .605)]), 28, k, .4, .3, .7)  # a sneaky half smile
    if kind in ("smile", "happy"): c = .055; stroke(d, W([(.39, .635), (.5, .635 + c * 2), (.61, .635)]), 27, k, .6, .6)
    elif kind == "worried": stroke(d, W([(.41, .67), (.47, .63), (.53, .70), (.59, .655)]), 26, k, .6, .6)
    if LOOK.get("stubble"): im = stubble(im, 2)
    f = f"{TMP}/face.png"; im.resize((1024, 1024), Image.LANCZOS).save(f); return f
def stubble(im, u):
    r = random.Random(2); lay = Image.new("L", im.size, 0); q = ImageDraw.Draw(lay)
    for _ in range(16000):
        x, y = r.uniform(0, 1024), r.uniform(560, 1024)
        if y > 740 + 60 * (1 - min(1, abs(x - 512) / 420) ** 1.5) - 200 * max(0, abs(x - 512) / 420 - .55): q.line((x * u, y * u, (x + 1) * u, (y + 6) * u), fill=120, width=int(2 * u))
    fx = Image.fromarray((np.clip((1 - np.abs(np.linspace(-1, 1, im.size[0]))) / .34, 0, 1)[None, :].repeat(im.size[1], 0) * 255).astype('uint8')); lay = ImageChops.multiply(lay, fx)
    lay = ImageChops.lighter(lay.filter(ImageFilter.GaussianBlur(1.2 * u)), lay.filter(ImageFilter.GaussianBlur(26 * u))); return Image.composite(Image.new("RGB", im.size, rgb(LOOK["hair"][1])[:3]), im, lay)
def face_png():
    if A.face != "anime": return block_face(A.face)
    S = 2; N = 1024 * S; im = Image.new("RGB", (N, N), rgb(LOOK["skin"])[:3]); u = N / 1024
    sh = Image.new("L", (N, N), 0); q = ImageDraw.Draw(sh); q.polygon([(0, 0), (N, 0), (N, 400 * u)] + [(x * u, (430 + (70 if i % 2 else 0)) * u) for i, x in enumerate(range(960, 40, -70))] + [(0, 400 * u)], fill=150)
    sk = np.array(rgb(LOOK["skin"])[:3]) * np.array([.72, .58, .60]); im = Image.composite(Image.new("RGB", im.size, tuple(int(c) for c in sk)), im, sh.filter(ImageFilter.GaussianBlur(5 * u)))
    for m in (1, -1):
        X = lambda x: (512 + m * x) * u; pt = lambda L: [(X(x), y * u) for x, y in L]
        top = [(62, 566), (110, 488), (215, 470), (286, 512)]; bot = [(286, 512), (262, 600), (150, 632), (62, 566)]
        shape = [(p.x, p.y) for p in bez(pt(top)) + bez(pt(bot))]; mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).polygon(shape, fill=255)
        e = Image.new("RGB", im.size, (246, 243, 246)); d = ImageDraw.Draw(e); cx, cy, rx, ry = 172, 545, 62, 74
        el = lambda x, y, a, b, c: d.ellipse((X(x) - a * u, (y - b) * u, X(x) + a * u, (y + b) * u), fill=c)
        i0, i1, i2 = [np.array(rgb(c)[:3]) for c in LOOK["iris"]]; el(cx, cy, rx + 6, ry + 6, (30, 10, 10))
        for t in np.linspace(0, 1, 60): el(cx, cy + 10 * t, rx * (1 - t * .75), ry * (1 - t * .75), tuple(int(v) for v in i2 * (1 - t) ** 2 + i1 * 2 * t * (1 - t) + i0 * t * t))
        for a in range(0, 360, 14): r0, r1 = .5, .93; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); d.line((X(cx) + ca * rx * r0 * u, (cy + sa * ry * r0) * u, X(cx) + ca * rx * r1 * u, (cy + sa * ry * r1) * u), fill=tuple(int(v) for v in i0 * .55 + i1 * .45), width=int(4 * u))
        el(cx, cy + 2, 17, 29, (20, 6, 8)); d.ellipse((X(cx) - 42 * u, 497 * u, X(cx) - 10 * u, 533 * u), fill=(255, 255, 255)); d.ellipse((X(cx) + 16 * u, 574 * u, X(cx) + 32 * u, 590 * u), fill=(255, 240, 215))
        s2 = Image.new("L", im.size, 0); ImageDraw.Draw(s2).polygon([(x, y + 26 * u) for x, y in shape], fill=255); lid = ImageChops.subtract(mk, s2).filter(ImageFilter.GaussianBlur(3 * u)); e = Image.composite(Image.blend(e, Image.new("RGB", im.size, (70, 40, 70)), .62), e, lid)
        im.paste(e, (0, 0), mk); d = ImageDraw.Draw(im); ink = (22, 14, 22)
        lash = LOOK.get('lash', 1); stroke(d, pt([(52, 580), (104, 482), (215, 456), (318 if lash else 298, 506 if lash else 524)]), (30 if lash else 23) * u, ink, .12, 0, .72)
        if lash: stroke(d, pt([(270, 482), (318, 478), (344, 452)]), 15 * u, ink); stroke(d, pt([(276, 500), (322, 508), (344, 494)]), 12 * u, ink)
        stroke(d, pt([(100, 620), (175, 648), (262, 598)]), 8 * u, ink); stroke(d, pt([(96, 460), (190, 428), (290, 462)]), 6 * u, (120, 66, 58))
        stroke(d, pt([(50, 452), (150, 400), (312, 366)] if m == 1 else [(50, 462), (150, 420), (312, 402)]) if LOOK.get("brow", 1) else pt([(56, 392), (170, 352), (308, 392)]), 27 * u, (24, 20, 34), .35, 0, .3)
    d = ImageDraw.Draw(im); stroke(d, [(520 * u, 640 * u), (536 * u, 694 * u), (508 * u, 706 * u)], 11 * u, (150, 84, 68)); stroke(d, [(430 * u, 800 * u), (520 * u, 806 * u), (622 * u, 772 * u)], 11 * u, (84, 34, 36), 0, .1, .6); stroke(d, [(480 * u, 836 * u), (520 * u, 842 * u), (560 * u, 834 * u)], 6 * u, (176, 110, 88))
    if LOOK.get("stubble"):
        r = random.Random(2); lay = Image.new("L", im.size, 0); q = ImageDraw.Draw(lay)
        for _ in range(16000):
            x, y = r.uniform(0, 1024), r.uniform(690, 1024)
            if y > 760 + 190 * (1 - min(1, abs(x - 512) / 420) ** 1.5) or (abs(x - 512) < 170 and 722 < y < 768): q.line((x * u, y * u, (x + 1) * u, (y + 6) * u), fill=120, width=int(2 * u))
        lay = ImageChops.lighter(lay.filter(ImageFilter.GaussianBlur(1.2 * u)), lay.filter(ImageFilter.GaussianBlur(26 * u))); im = Image.composite(Image.new("RGB", im.size, rgb(LOOK["hair"][1])[:3]), im, lay)
    f = f"{TMP}/face.png"; im.resize((1024, 1024), Image.LANCZOS).save(f); return f
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col=None, img=None, rough=.75, vcol=False, emit=None, es=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .3; t = m.node_tree
    if col: b.inputs["Base Color"].default_value = lin(col)
    if img: i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(img); i.extension = "EXTEND"; t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16
    if vcol: a = t.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; t.links.new(a.outputs[0], b.inputs["Base Color"]); t.links.new(a.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .14
    if emit: b.inputs["Emission Color"].default_value = lin(emit); b.inputs["Emission Strength"].default_value = es
    return m
def obj(n, vs, fs, mats, idx=None, uv=None, smooth=False, bevel=0):
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    if idx: [setattr(p, "material_index", idx[i]) for i, p in enumerate(me.polygons)]
    if uv: l = me.uv_layers.new(); [setattr(l.data[i], "uv", uv[i]) for i in range(len(l.data))]
    if smooth: [setattr(p, "use_smooth", True) for p in me.polygons]
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o
def limb(part, c, w, d, h, taper=(1, 1), seed=1, piv=None, rot=(0, 0, 0)):  # box with a painting on every side; taper = bottom width/depth scale
    x, y = w / 2, d / 2; tx, ty = x * taper[0], y * taper[1]; vs = [(-tx, -ty, -h / 2), (tx, -ty, -h / 2), (tx, ty, -h / 2), (-tx, ty, -h / 2), (-x, -y, h / 2), (x, -y, h / 2), (x, y, h / 2), (-x, y, h / 2)]
    fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)] * 6
    m = [mat(f"{part}{s}{seed}", img=panel(part, s, seed + i)) for i, s in enumerate("fblr")] + [mat("top", LOOK["cloth2"])]
    o = obj(part, vs, fs, m, [0, 1, 2, 3, 4, 4], uv, bevel=.045); o.location = c
    if piv: e = bpy.data.objects.new("p", None); sc.collection.objects.link(e); e.location = piv; o.parent = e; o.location = V(c) - V(piv); e.rotation_euler = rot
    return o
limb("torso", (0, 0, 3), 2, 1, 2, (.94, 1), 11)
limb("arm", (1.54, 0, 3), 1.02, 1.04, 2, (1.12, 1.08), 21, (1.5, 0, 3.8), (math.radians(-6), math.radians(-7), 0)); limb("arm", (-1.54, 0, 3), 1.02, 1.04, 2, (1.12, 1.08), 31, (-1.5, 0, 3.8), (math.radians(10), math.radians(7), 0))
limb("leg", (.51, 0, 1), .98, 1, 2, (1.06, 1.1), 41, (.5, 0, 2), (math.radians(4), 0, 0)); limb("leg", (-.51, 0, 1), .98, 1, 2, (1.06, 1.1), 51, (-.5, 0, 2), (math.radians(-5), 0, 0))
# head: rounded block, the face painted flat on its front
HC = V((0, -.02, 4.66)); HW, HD, HH = .62, .58, .62
def sup(a, b, e=.42, h=None):
    h = h or (.42 if ANIME else .72)  # everyday cast: the classic rounder block head
    s = lambda v: math.copysign(abs(v) ** e, v); return V((HW * s(math.cos(b)) * math.copysign(abs(math.sin(a)) ** h, math.sin(a)), -HD * s(math.cos(b)) * math.copysign(abs(math.cos(a)) ** h, math.cos(a)), HH * s(math.sin(b))))
n, k = 96, 48; vs = [HC + sup(2 * math.pi * i / n, -math.pi / 2 + math.pi * j / k) for j in range(k + 1) for i in range(n)]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
uv = [((vs[q].x / HW + 1) / 2, ((vs[q].z - HC.z) / HH + 1) / 2) for f in fs for q in f]; idx = [0 if sum(vs[q].y for q in f) / 4 - HC.y < -.3 else 1 for f in fs]
fm = mat("face", img=face_png(), rough=.6); obj("head", vs, fs, [fm, mat("skin", LOOK["skin"], rough=.6)], idx, uv, smooth=True)
if HOT:
    # high split collar: taller on one side
    def collar(r0, r1, z0, zh, m, a0, a1, th=.05):
        vs, fs = [], []; N = 48
        for i in range(N + 1):
            a = a0 + (a1 - a0) * i / N; s = lambda v: math.copysign(abs(v) ** .55, v); dx, dy = s(math.sin(a)), -s(math.cos(a)); h = zh(i / N)
            zb = z0(i / N) if callable(z0) else z0; vs += [(dx * r0 * 1.12, dy * r0 * .82, zb), (dx * r1 * 1.12, dy * r1 * .86, zb + h), (dx * (r1 - th) * 1.12, dy * (r1 - th) * .86, zb + h), (dx * (r0 - th) * 1.12, dy * (r0 - th) * .82, zb)]
        for i in range(N): fs += [(4 * i + q, 4 * i + 4 + q, 4 * i + 4 + (q + 1) % 4, 4 * i + (q + 1) % 4) for q in range(4)]
        fs += [(0, 1, 2, 3), (4 * N + 3, 4 * N + 2, 4 * N + 1, 4 * N)]; return obj("collar", vs, fs, [m], smooth=False)
    cm = mat("col", LOOK["cloth2"]); gm = mat("glow", LOOK["glow"], emit=LOOK["glow"], es=1.6)
    zh = lambda t: .20 + .12 * t; collar(.60, .74, 3.97, zh, cm, .3, 2 * math.pi - .1); collar(.738, .772, lambda t: 3.975 + zh(t) - .035, lambda t: .037, gm, .3, 2 * math.pi - .1, .055)
else:  # the hood lying on the shoulders / a shirt collar
    bm = mat('hood', LOOK['cloth2']); N, M = 48, 12; rr = .085 if not LOOK.get('plaid') else .07; vs, fs = [], []
    for i in range(N):
        a = 2 * math.pi * i / N; bk = (1 - math.cos(a)) / 2; R0 = .60 + .06 * bk; g = lambda v: math.copysign(abs(v) ** .7, v); c = V((g(math.sin(a)) * R0 * 1.12, -g(math.cos(a)) * R0 * .86, 4.0 + .05 * bk)); o = V((c.x, c.y, 0)).normalized()
        for j in range(M): t = 2 * math.pi * j / M; vs.append(c + o * math.cos(t) * rr * (1 + .7 * bk) + V((0, 0, 1)) * math.sin(t) * rr * (1 + .5 * bk))
    fs = [(i * M + j, ((i + 1) % N) * M + j, ((i + 1) % N) * M + (j + 1) % M, i * M + (j + 1) % M) for i in range(N) for j in range(M)]; obj('hood', vs, fs, [bm], smooth=True)
# hair: every lock is a ridged blade that tapers to a point
HV, HF, HCOL = [], [], []; c0, c1, c2 = [V(lin(c)[:3]) for c in LOOK["hair"]]; R = random.Random(4)
def lock(root, d1, d2, L, w, th=.32, tip=0, seed=0, n=20):
    root = V(root); d1, d2 = V(d1).normalized(), V(d2).normalized(); P = bez([root, root + d1 * L * .45, root + d1 * L * .5 + d2 * L * .55], n); out0 = (root - HC).normalized(); b = len(HV); sd = R.uniform(-.1, .1)
    for i, p in enumerate(P):
        t = i / n; tan = (P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized(); side = tan.cross(out0).normalized(); up = side.cross(tan).normalized(); r = w * (.55 + .45 * min(1, t / .25)) * (1 - max(0, (t - .22) / .78) ** 1.5) + .002; h = r * th * 2
        ring = [side * -r, side * -r * .5 + up * h * .7, up * h * .55, side * r * .5 + up * h * .78, side * r, -up * h * .45]; HV.extend(p + ring[(j + e) % 6] for j in range(6) for e in (0, 1))  # each side has its own edge, so ridges stay sharp and lengths stay smooth
        for j in [(j + e) % 6 for j in range(6) for e in (0, 1)]:
            q = c0.lerp(c1, min(1, .25 + t * 1.1 + sd)) if j in (1, 3) else c0.lerp(c1, .12 + .4 * t) if j != 2 else c0 * .55
            if tip and t > 1 - tip: q = q.lerp(c2, min(1, (t - (1 - tip)) / tip * 1.5))
            HCOL.append(q)
    for i in range(n): HF.extend((b + 12 * i + 2 * j, b + 12 * i + 2 * j + 1, b + 12 * (i + 1) + 2 * j + 1, b + 12 * (i + 1) + 2 * j) for j in range(6))
def at(az, el, k=1.0): a, e = math.radians(az), math.radians(el); return HC + sup(a, e, .55) * k
def dr(az, el): a, e = math.radians(az), math.radians(el); return V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
if ANIME:
    # back + sides: overlapping layers that hang, then flick out
    for el, L, w, dn, a0, a1, cnt in [(-7, .5, .17, -80, 88, 272, 15), (2, .72, .18, -70, 82, 278, 16), (9, .88, .2, -58, 76, 284, 16), (24, .98, .21, -40, 70, 290, 16), (44, 1.0, .21, -44, 64, 296, 15)]:
        for i in range(cnt): az = a0 + (a1 - a0) * i / (cnt - 1) + R.uniform(-4, 4); lock(at(az, el, .96), dr(az, el * 1.1 - 34), dr(az + R.uniform(-16, 16), dn + R.uniform(-10, 10)), L * R.uniform(.88, 1.15), w, tip=.3 if R.random() < .22 else 0)
    # side locks framing the face down to the jaw
    for m in (1, -1):
        for y, L, tp in [(-.36, 1.05, .3), (-.2, 1.22, 0), (0, 1.1, 0)]: lock((m * (HW - .04), HC.y + y, HC.z + .5), (m * .5, -.2, -.35), (m * .1, -.14, -1), L * (1 if m > 0 else 1.1), .19, tip=tp)
    # crown: long spikes swept to one side, layered over each other
    for i in range(26): az = 360 * i / 26 + R.uniform(-8, 8); el = R.uniform(50, 80); lock(at(az, el, .94), dr(az, 58), dr(az * .3 + 80 * .7 + R.uniform(-34, 34), R.uniform(8, 44)), R.uniform(.8, 1.1), R.uniform(.17, .22), tip=.34 if i % 5 == 0 else 0)
    for az, L, l2 in [(10, 1.2, 40), (60, 1.32, 26), (120, 1.2, 22), (285, 1.05, 58), (235, 1.0, 40), (330, 1.1, 62)]: lock(at(az, 66, .94), dr(az, 66), dr(az * .4 + 50, l2), L, .23, tip=.36)
    # top layer that falls forward and joins the crown to the fringe
    for i in range(9): x = -.52 + 1.04 * i / 8; lock((x * .9, HC.y - .22, HC.z + .6), (x * .5, -.62, .5), (x * .5 + .3, -.45, -.85), R.uniform(.88, 1.02), .19, tip=.3 if i in (2, 6) else 0)
    # fringe: long uneven locks to the brows, a few between the eyes
    for x, L, lean, w, tp in [(-.56, 1.14, -.10, .16, 0), (-.42, .86, -.16, .16, .34), (-.28, .74, -.06, .155, 0), (-.14, .84, .04, .15, 0), (-.02, 1.0, -.03, .12, .36), (.12, .78, .14, .15, 0), (.26, .72, .2, .16, 0), (.40, .78, .22, .16, .34), (.55, 1.12, .12, .16, 0)]:
        for lay in (0, 1): xx = x + (.06 if lay else 0); lock((xx * .95, HC.y - .44 - .03 * lay, HC.z + .56 - abs(x) * .06 + .05 * lay), (lean * .9, -.5, -.12 - .1 * lay), (lean, .02, -1), L * (.98 if lay else .82), w, tip=tp if lay else 0)
    o = obj("hair", HV, HF, [mat("hair", rough=.42, vcol=True)], smooth=True); ca = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); [setattr(ca.data[i], "color", (*q, 1)) for i, q in enumerate(HCOL)]
else: soft_hair.build(bpy, sc, HC, sup, HH, LOOK['style'], [V(lin(c)[:3]) for c in LOOK['hair']], 5)
cap = [HC + V((0, .03, .05)) + sup(2 * math.pi * i / 48, -.25 + (math.pi / 2 + .25) * j / 16, .5) * 1.035 for j in range(17) for i in range(48)]; cf = [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in range(16) for i in range(48)]
cf = [f for f in cf if not (sum(cap[q].y for q in f) / 4 < HC.y - .2 and sum(cap[q].z for q in f) / 4 < HC.z + .47) and (ANIME or sum(cap[q].z for q in f) / 4 > HC.z + (.1 if sum(cap[q].y for q in f) / 4 < HC.y + .35 else -.2))]; obj("cap", cap, cf, [mat("capm", LOOK["hair"][0], rough=.6)], smooth=True)
# stage: moody room, warm rim from behind, cool fill
def plane(vs, m): obj("pl", vs, [(0, 1, 2, 3)], [m])
plane([(-14, -9, 0), (14, -9, 0), (14, 7, 0), (-14, 7, 0)], mat("fl", "#3a3550", rough=.35)); plane([(-14, 7, 0), (14, 7, 0), (14, 7, 16), (-14, 7, 16)], mat("bk", "#4a4a78", rough=.9))
def area(p, tgt, e, size, col): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = lin(col)[:3]; ob = bpy.data.objects.new("a", l); sc.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (V(tgt) - V(p)).to_track_quat("-Z", "Y").to_euler()
area((-4, -7, 8), (0, 0, 3.6), 620, 3.5, "#fff1e0"); area((6, -5, 4), (0, 0, 3), 200, 5, "#8fa8ff"); area((4, 4.5, 7), (0, 0, 4), 900, 1.6, "#ff9a55"); area((-5, 4.5, 6), (0, 0, 4), 620, 1.6, "#7d8cff"); area((0, 3, 1), (0, 7, 5), 260, 3, "#6a6cff")
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .11, .2, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
loc, tgt, lens = {"front": ((0, -13, 3.6), (0, 0, 2.75), 58), "three": ((-4.6, -11.8, 3.5), (0, 0, 2.8), 58), "back": ((4.5, 5.6, 4.2), (0, 0, 2.8), 28), "face": ((-1.3, -5.2, 4.75), (0, 0, 4.62), 62)}[A.view]
co.location = loc; co.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); cam.lens = lens
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = A.spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 16; sc.render.resolution_x = A.w; sc.render.resolution_y = int(A.w * 1.5); sc.view_settings.view_transform = "Standard"
sc.render.filepath = os.path.abspath(A.out); bpy.ops.render.render(write_still=True)
