"""The Blokko cast in the approved look (Dec 24): painted clothes, simple block faces, soft fluffy hair, as posable rigs.
make(sc, who, faces) -> Rig. Rig.pose(dict) in degrees; Rig.face(kind). Characters face -Y, feet at z=0, about 5.4 tall."""
import bpy, math, random, os, sys, tempfile, hashlib, json
from mathutils import Vector as V, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft_hair
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
CAST = {
 "nobody": dict(skin="#e9b48f", style="choppy", hair=("#14121c", "#2c2838", "#e86a24"), cloth="#17161f", cloth2="#22202e", glow="#ff7a2e", glow2="#ffb36b", trim="#3a3648", hot=1),
 "milo": dict(skin="#efc3a0", hair=("#3a2016", "#7d482d", "#b87646"), style="messy", cloth="#1f8f8a", cloth2="#1a7b78", glow="#f4ead8", glow2="#ffffff", legs="#33507e"),
 "dad": dict(skin="#e8b893", hair=("#241711", "#4e3222", "#7d5436"), style="short", cloth="#a63a32", cloth2="#8c2f2a", glow="#2a2a36", glow2="#e9ddc6", legs="#4a4438", plaid=1, stubble=1),
 "june": dict(skin="#c98d62", hair=("#1c1110", "#46281f", "#744534"), style="long", cloth="#e8b23a", cloth2="#d39c2c", glow="#5a3a8a", glow2="#8a66c4", legs="#3a3550"),
 "kid2": dict(skin="#f0c8a6", hair=("#111118", "#262633", "#454559"), style="choppy", cloth="#3a3d4c", cloth2="#30333f", glow="#c7f04a", glow2="#ecffb0", legs="#23242c"),
 "curly": dict(skin="#8a5a3c", hair=("#140c08", "#33201a", "#5a3a2a"), style="curly", cloth="#e6e2d8", cloth2="#d4cfc2", glow="#d8483a", glow2="#ff8a70", legs="#5a6e8c"),
 # The Cutter
 "finn": dict(skin="#eebf9c", hair=("#2a1812", "#5f3826", "#96613c"), style="messy", cloth="#e2972e", cloth2="#c97f22", glow="#fbf1dc", glow2="#fffaf0", legs="#3a4f78"),
 "sam": dict(skin="#f1c9a8", hair=("#7a5528", "#c4934a", "#ecc67c"), style="messy", cloth="#3f8f5a", cloth2="#35794c", glow="#f4ead8", glow2="#ffffff", legs="#5a4a3c", ears=1),
 "cutter": dict(skin="#f1c9a8", hair=("#7a5528", "#c4934a", "#ecc67c"), style="messy", cloth="#16151d", cloth2="#1f1d28", glow="#2b2836", glow2="#3a3646", legs="#121118", ears=1, coat=1, gloves=1),
 "grandpa": dict(skin="#ecc0a0", hair=("#8d8d96", "#c9c9d0", "#f0f0f4"), style="short", cloth="#4c7a5c", cloth2="#3f664c", glow="#26382e", glow2="#d8d2a8", legs="#6a5a48", plaid=1),
 "grandpal": dict(skin="#8d5f42", hair=("#8a8a92", "#c4c4cc", "#eeeef2"), style="curly", cloth="#6a4a86", cloth2="#573c70", glow="#30233c", glow2="#d6c6e6", legs="#4a4a58", plaid=1),
 "mayor": dict(skin="#e2ab84", hair=("#2a1e1a", "#5c463a", "#8a6e5a"), style="short", cloth="#2c3f78", cloth2="#243564", glow="#e8b84a", glow2="#ffe08a", legs="#24305a", suit=1),
 # One Lie (Dec 25): Ben, his dad Hank, June, Grandpa, the dentist dad, the mayor, June's dad
 "ben": dict(skin="#eec0a0", hair=("#3a1c12", "#7a3a22", "#b8603a"), style="choppy", cloth="#3f7fd0", cloth2="#356cb4", glow="#f4c54a", glow2="#fff0b0", legs="#2e3a52"),
 "hank": dict(skin="#e4b48e", hair=("#33281f", "#5d4a3b", "#8a7868"), style="short", cloth="#56657a", cloth2="#475568", glow="#c9b48a", glow2="#e8dcc2", legs="#3b3a36", plaid=1, stubble=1),
 "junie": dict(skin="#b97a52", hair=("#1a100c", "#3d251c", "#6a4432"), style="curly", cloth="#8c4ab0", cloth2="#773d98", glow="#ffd166", glow2="#fff2c8", legs="#2f3a4a"),
 "gramps": dict(skin="#e9c0a0", hair=("#9a9aa2", "#d0d0d6", "#f2f2f6"), style="short", cloth="#8a5a3a", cloth2="#75492c", glow="#3a2a22", glow2="#e8d8b8", legs="#5c5a62", plaid=1),
 "dent": dict(skin="#f0c8a8", hair=("#6a4a2a", "#a8783e", "#d8a860"), style="short", cloth="#f2f4f6", cloth2="#dfe3e8", glow="#5ab0e0", glow2="#bfe6ff", legs="#55606e"),
 "themayor": dict(skin="#d9a07a", hair=("#1a1412", "#3a2e2a", "#5c4a44"), style="curly", cloth="#6a2238", cloth2="#56192c", glow="#e8b84a", glow2="#ffe08a", legs="#3a1a24", suit=1),
 "jdad": dict(skin="#b06a44", hair=("#120c0a", "#2a1c16", "#4a3028"), style="messy", cloth="#c0442e", cloth2="#a53a28", glow="#2a1a1a", glow2="#f0d0a0", legs="#3a4a6a", plaid=1),
 # Sneeze (Dec 25): Max, his little brother Pip (the magician), Mom, Dad (half a haircut, cut in sneeze.py), the mailman
 "max": dict(skin="#edbd9c", hair=("#3b2416", "#7a4a2a", "#b9804a"), style="messy", cloth="#f0642c", cloth2="#d4531f", glow="#ffd84a", glow2="#fff3b8", legs="#34508a"),
 "pip": dict(skin="#efc2a2", hair=("#3b2416", "#7a4a2a", "#b9804a"), style="curly", cloth="#5b3fb0", cloth2="#4a3296", glow="#f2c14e", glow2="#fff0b0", legs="#2a2440", suit=1),
 "maxmom": dict(skin="#ecba98", hair=("#2e1a10", "#6a3f24", "#a8703c"), style="long", cloth="#3fa392", cloth2="#348a7c", glow="#f7efe0", glow2="#ffffff", legs="#4a4f6a"),
 "maxdad": dict(skin="#e6b28c", hair=("#2a1a12", "#5a3a26", "#8a6040"), style="messy", cloth="#4f8a5c", cloth2="#42754d", glow="#22352a", glow2="#e6dcc0", legs="#5a5348", plaid=1, stubble=1),
 "mailman": dict(skin="#d9a47c", hair=("#4a4640", "#8a857c", "#c4beb2"), style="short", cloth="#4f79c4", cloth2="#4267aa", glow="#f4f1ea", glow2="#d8483a", legs="#2a3558"),
}
LOOK = {}; HOT = False; TMP = os.environ.get("CAST_TEX") or os.path.join(tempfile.gettempdir(), "cast_tex"); os.makedirs(TMP, exist_ok=True)
sc = None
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

def tex(k): h = hashlib.md5(json.dumps(LOOK, sort_keys=True).encode()).hexdigest()[:8]; return f"{TMP}/{h}_{k}.png"
def panel(part, side, seed):
    """one painted face of the outfit; coordinates are 0..1 across, 0..1 down"""
    f = tex(f"{part}_{side}_{seed}")
    if os.path.exists(f): return f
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
    shade(im.resize((W // 2, H // 2), Image.LANCZOS)).save(f); return f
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
    sf = tuple(int(v) for v in np.clip(b * .91, 0, 255))  # fold shade: a whisper darker than the cloth. The old 3-layer dark strokes read as cracks (owner, Dec 25)
    def f(pts, w): q = P(*pts); stroke(d, q, w * k * 1.8, sf, peak=.3)
    for _ in range(3): x, y = r.random(), r.random() * .8; stroke(d, P((x, y), (x + .1, y + .12), (x - .1, y + .28)), .10 * k, sf)
    if part == "torso":
        f([(.03, .2), (.16, .27), (.3, .22)], .026); f([(.97, .24), (.86, .3), (.74, .24)], .026); f([(.04, .62), (.16, .7), (.3, .66)], .03); f([(.96, .6), (.84, .72), (.7, .68)], .03); f([(.1, .84), (.3, .78), (.46, .83)], .022); f([(.9, .85), (.72, .8), (.58, .84)], .022)
        if LOOK.get("suit") and side == "f":  # white shirt, tie, lapels, gold sash
            d.polygon(P((.3, 0), (.7, 0), (.5, .46)), fill=(244, 242, 238)); d.polygon(P((.46, 0), (.54, 0), (.56, .3), (.5, .4), (.44, .3)), fill=(176, 40, 44))
            d.polygon(P((.22, 0), (.33, 0), (.52, .5), (.44, .52), (.2, .2)), fill=dk); d.polygon(P((.78, 0), (.67, 0), (.5, .5), (.56, .52), (.8, .2)), fill=dk); d.line(P((.5, .5), (.5, 1)), fill=ink, width=12)
            d.polygon(P((0, .02), (0, .2), (.98, .93), (1, .93), (1, .78)), fill=acc); d.line(P((0, .2), (.98, .93)), fill=acc2, width=10); d.line(P((0, .02), (1, .78)), fill=acc2, width=10)
        if side == "f" and not LOOK.get("plaid") and not LOOK.get("suit") and not LOOK.get("coat"):  # hoodie: neck, strings, kangaroo pocket, chest stripe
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
        if not (LOOK.get("plaid") or LOOK.get("suit") or LOOK.get("coat")): d.rectangle((0, .3 * H, W, .335 * H), fill=acc); d.rectangle((0, .3375 * H, W, .345 * H), fill=acc2)
        d.rectangle((0, .74 * H, W, .81 * H), fill=dk); [d.line((x, .74 * H, x, .81 * H), fill=ink, width=5) for x in range(0, W, 34)]; d.rectangle((0, .81 * H, W, H), fill=(30, 28, 36) if LOOK.get("gloves") else rgb(LOOK["skin"])[:3]); d.rectangle((0, .81 * H, W, .825 * H), fill=(14, 13, 18) if LOOK.get("gloves") else tuple(int(v * .72) for v in rgb(LOOK["skin"])[:3]))
    else:
        for _ in range(420): x, y = r.random() * W, r.random() * H; d.line((x, y, x + r.uniform(-4, 4), y + r.uniform(14, 40)), fill=lt if r.random() < .5 else md, width=2)
        f([(.16, .06), (.3, .18), (.14, .3)], .036); f([(.86, .1), (.64, .22), (.8, .36)], .032); f([(.2, .48), (.5, .42), (.82, .5)], .034); f([(.22, .58), (.5, .53), (.76, .6)], .026); f([(.12, .73), (.45, .78), (.9, .73)], .036)
        if LOOK.get("coat"): d.rectangle((0, .8 * H, W, H), fill=(12, 11, 16)); d.rectangle((0, .95 * H, W, H), fill=(34, 32, 42)); return im
        d.rectangle((0, .8 * H, W, .82 * H), fill=ink); d.rectangle((0, .82 * H, W, H), fill=(240, 236, 228)); d.polygon(P((0, .87), (.3, .84), (.7, .84), (1, .87), (1, .95), (0, .95)), fill=acc if not LOOK.get("plaid") else (96, 62, 40)); d.rectangle((0, .95 * H, W, H), fill=(250, 248, 242)); d.line((0, .95 * H, W, .95 * H), fill=ink, width=9)
        if side == "f": [d.line((W * .32, y * H, W * .68, y * H), fill=(250, 248, 242), width=18) for y in (.865, .895, .925)]
    return im
def block_face(kind="smile"):
    """Simple block face: flat black eyes, a line for a mouth. Drawn by us. '+blink' closes the eyes; '-l' / '-r' / '-u' move the eyes."""
    f = tex("face_" + kind)
    if os.path.exists(f): return f
    base, _, mod = kind.partition("+"); N = 2048; im = Image.new("RGB", (N, N), rgb(LOOK["skin"])[:3]); d = ImageDraw.Draw(im); k = (18, 14, 16); W = lambda p: [(x * N, y * N) for x, y in p]
    dx, dy = {"l": (-.022, 0), "r": (.022, 0), "u": (0, -.02), "d": (0, .02)}.get(mod, (0, 0)); big = {"scared": 1.28, "shout": 1.12, "awe": 1.18}.get(base, 1)
    for m in (-1, 1):
        x = .5 + m * .135 + dx; y = .455 + dy
        if mod == "blink": stroke(d, W([(x - .055, .462), (x, .478), (x + .055, .462)]), 34, k, .6, .6)
        elif base == "happy": stroke(d, W([(x - .06, .47), (x, .39), (x + .06, .47)]), 40, k, .5, .5)
        elif base == "achoo": [stroke(d, W([(x + m * .062, yy), (x - m * .05, .458)]), 34, k, .7, .7) for yy in (.405, .51)]  # eyes squeezed shut: > <
        elif base == "tickle": d.chord((N * (x - .044), N * (y - .052), N * (x + .044), N * (y + .052)), 0, 180, fill=k); stroke(d, W([(x - .06, y), (x + .06, y)]), 14, k, .3, .3)  # heavy lids, about to go
        else:
            a, b = .036 * big, .06 * big
            if base in ("scared", "awe"): d.ellipse((N * (x - .066), N * (y - .088), N * (x + .066), N * (y + .088)), fill=(252, 252, 252), outline=k, width=16); a, b = .03, .046
            if base in ("wide", "achoo2", "tape"):  # eyes held wide open: big whites, small pupils, red veins when they burn
                d.ellipse((N * (x - .08), N * (y - .104), N * (x + .08), N * (y + .104)), fill=(252, 252, 252), outline=k, width=16); a, b = .027, .04
                if base == "wide": [stroke(d, W([(x + .074 * math.cos(q), y + .096 * math.sin(q)), (x + .05 * math.cos(q + .25), y + .066 * math.sin(q + .25)), (x + .034 * math.cos(q - .1), y + .05 * math.sin(q - .1))]), 9, (222, 62, 62), .8, .2) for q in (.5, 1.3, 2.2, 2.9, 3.8, 4.5, 5.3, 6.0)]
                if base == "tape": d.polygon(W([(x - .05 + m * .012, y - .09), (x + .05 + m * .012, y - .09), (x + .056 + m * .05, y - .29), (x - .044 + m * .05, y - .29)]), fill=(240, 228, 176), outline=(176, 158, 104), width=8)
            d.ellipse((N * (x - a), N * (y - b), N * (x + a), N * (y + b)), fill=k); d.ellipse((N * (x - a * .55), N * (y - b * .7), N * (x + a * .1), N * (y - b * .18)), fill=(255, 255, 255))
        a, b = {"smile": (.012, .012), "worried": (-.03, .02), "sad": (-.035, .025), "scared": (-.055, -.02), "awe": (-.05, -.045), "shout": (-.02, .01), "determined": (.05, -.012), "sly": (.05, -.012), "strain": (.055, -.005), "wide": (-.062, -.05), "achoo2": (-.062, -.05), "achoo": (.05, -.03), "tickle": (-.045, .0), "tape": (-.062, -.05)}.get(base, (0, 0))
        if mod != "nb" and base != "tape": stroke(d, W([(.5 + m * .135 - m * .055, .345 + a), (.5 + m * .135, .322 + a * .55), (.5 + m * .135 + m * .06, .345 + b)]), 25, k, .5, .3)
        if base == "cry" or mod == "tear": d.ellipse((N * (x + m * .02 - .014), N * .55, N * (x + m * .02 + .014), N * .6), fill=(150, 210, 250)); d.polygon(W([(x + m * .02 - .012, .565), (x + m * .02, .53), (x + m * .02 + .012, .565)]), fill=(150, 210, 250))
    if base in ("smile", "happy"): stroke(d, W([(.39, .635), (.5, .745), (.61, .635)]), 27, k, .6, .6)
    elif base == "grin": d.chord((N * .39, N * .56, N * .61, N * .74), 0, 180, fill=(70, 24, 28), outline=k, width=16); d.rectangle((N * .415, N * .652, N * .585, N * .676), fill=(250, 250, 250))
    elif base in ("worried", "strain"): stroke(d, W([(.41, .67), (.47, .63), (.53, .70), (.59, .655)]), 26, k, .6, .6)
    elif base in ("sad", "cry"): stroke(d, W([(.42, .69), (.5, .62), (.58, .69)]), 26, k, .6, .6)
    elif base == "sly": stroke(d, W([(.40, .655), (.52, .665), (.62, .605)]), 28, k, .4, .3, .7)
    elif base == "scared": d.ellipse((N * .468, N * .635, N * .532, N * .715), fill=(60, 20, 26), outline=k, width=14)
    elif base == "awe": d.ellipse((N * .475, N * .64, N * .525, N * .695), fill=(60, 20, 26), outline=k, width=14)
    elif base == "shout": d.ellipse((N * .42, N * .59, N * .58, N * .77), fill=(70, 24, 28), outline=k, width=16); d.chord((N * .45, N * .69, N * .55, N * .79), 180, 360, fill=(214, 96, 96))
    elif base in ("neutral", "determined"): stroke(d, W([(.43, .665), (.5, .668), (.57, .665)]), 24, k, .6, .6)
    elif base in ("achoo", "achoo2"): d.ellipse((N * .4, N * .585, N * .6, N * .8), fill=(70, 24, 28), outline=k, width=16); d.chord((N * .44, N * .7, N * .56, N * .81), 180, 360, fill=(214, 96, 96))
    elif base == "tickle": d.ellipse((N * .458, N * .63, N * .542, N * .715), fill=(70, 24, 28), outline=k, width=14)
    elif base == "wide": d.rounded_rectangle((N * .405, N * .632, N * .595, N * .71), 30, fill=(250, 250, 250), outline=k, width=15); [d.line((N * q, N * .64, N * q, N * .702), fill=k, width=9) for q in (.452, .5, .548)]; d.line((N * .415, N * .671, N * .585, N * .671), fill=k, width=9)
    elif base == "tape": d.chord((N * .39, N * .56, N * .61, N * .74), 0, 180, fill=(70, 24, 28), outline=k, width=16); d.rectangle((N * .415, N * .652, N * .585, N * .676), fill=(250, 250, 250))
    if LOOK.get("ears"):  # freckles for Sam
        for m in (-1, 1):
            for a, b in ((.2, .575), (.235, .6), (.265, .572)): x = .5 + m * a; d.ellipse((N * (x - .009), N * (b - .009), N * (x + .009), N * (b + .009)), fill=tuple(int(v * .74) for v in rgb(LOOK["skin"])[:3]))
    if LOOK.get("stubble"): im = stubble(im, 2)
    im.resize((1024, 1024), Image.LANCZOS).save(f); return f
def stubble(im, u):
    r = random.Random(2); lay = Image.new("L", im.size, 0); q = ImageDraw.Draw(lay)
    for _ in range(16000):
        x, y = r.uniform(0, 1024), r.uniform(560, 1024)
        if y > 740 + 60 * (1 - min(1, abs(x - 512) / 420) ** 1.5) - 200 * max(0, abs(x - 512) / 420 - .55): q.line((x * u, y * u, (x + 1) * u, (y + 6) * u), fill=120, width=int(2 * u))
    fx = Image.fromarray((np.clip((1 - np.abs(np.linspace(-1, 1, im.size[0]))) / .34, 0, 1)[None, :].repeat(im.size[1], 0) * 255).astype('uint8')); lay = ImageChops.multiply(lay, fx)
    lay = ImageChops.lighter(lay.filter(ImageFilter.GaussianBlur(1.2 * u)), lay.filter(ImageFilter.GaussianBlur(26 * u))); return Image.composite(Image.new("RGB", im.size, rgb(LOOK["hair"][1])[:3]), im, lay)
def mat(n, col=None, img=None, rough=.75, vcol=False, emit=None, es=1, glow=0, metal=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .3; t = m.node_tree
    if col: b.inputs["Base Color"].default_value = lin(col)
    if img: i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(img); i.extension = "EXTEND"; t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16
    if vcol: a = t.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; t.links.new(a.outputs[0], b.inputs["Base Color"]); t.links.new(a.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .14
    if glow and col: b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = glow
    if metal: b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = lin(emit); b.inputs["Emission Strength"].default_value = es
    return m
def obj(n, vs, fs, mats, idx=None, uv=None, smooth=False, bevel=0):
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    if idx: [setattr(p, "material_index", idx[i]) for i, p in enumerate(me.polygons)]
    if uv: l = me.uv_layers.new(); [setattr(l.data[i], "uv", uv[i]) for i in range(len(l.data))]
    if smooth: [setattr(p, "use_smooth", True) for p in me.polygons]
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o
# high split collar: taller on one side
def collar(r0, r1, z0, zh, m, a0, a1, th=.05):
    vs, fs = [], []; N = 48
    for i in range(N + 1):
        a = a0 + (a1 - a0) * i / N; s = lambda v: math.copysign(abs(v) ** .55, v); dx, dy = s(math.sin(a)), -s(math.cos(a)); h = zh(i / N)
        zb = z0(i / N) if callable(z0) else z0; vs += [(dx * r0 * 1.12, dy * r0 * .82, zb), (dx * r1 * 1.12, dy * r1 * .86, zb + h), (dx * (r1 - th) * 1.12, dy * (r1 - th) * .86, zb + h), (dx * (r0 - th) * 1.12, dy * (r0 - th) * .82, zb)]
    for i in range(N): fs += [(4 * i + q, 4 * i + 4 + q, 4 * i + 4 + (q + 1) % 4, 4 * i + (q + 1) % 4) for q in range(4)]
    fs += [(0, 1, 2, 3), (4 * N + 3, 4 * N + 2, 4 * N + 1, 4 * N)]; return obj("collar", vs, fs, [m], smooth=False)

HC = V((0, -.02, 4.66)); HW, HD, HH = .62, .58, .62
def sup(a, b, e=.42, h=.72):
    s = lambda v: math.copysign(abs(v) ** e, v); return V((HW * s(math.cos(b)) * math.copysign(abs(math.sin(a)) ** h, math.sin(a)), -HD * s(math.cos(b)) * math.copysign(abs(math.cos(a)) ** h, math.cos(a)), HH * s(math.sin(b))))
def limb(part, c, w, d, h, taper=(1, 1), seed=1):  # box with a painting on every side; taper = bottom width/depth scale
    x, y = w / 2, d / 2; tx, ty = x * taper[0], y * taper[1]; vs = [V(p) + V(c) for p in [(-tx, -ty, -h / 2), (tx, -ty, -h / 2), (tx, ty, -h / 2), (-tx, ty, -h / 2), (-x, -y, h / 2), (x, -y, h / 2), (x, y, h / 2), (-x, y, h / 2)]]
    fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)] * 6
    bot = LOOK["skin"] if part == "arm" and not (LOOK.get("gloves") or HOT) else "#f4f1ea" if part == "leg" and not (HOT or LOOK.get("coat")) else LOOK["cloth2"]
    m = [mat(f"{part}{s}{seed}", img=panel(part, s, seed + i)) for i, s in enumerate("fblr")] + [mat("top", LOOK["cloth2"]), mat("bot", bot)]
    return obj(part, vs, fs, m, [0, 1, 2, 3, 4, 5], uv, bevel=.045)
def empty(n, loc=(0, 0, 0), parent=None): e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); e.location = loc; e.parent = parent; e.rotation_mode = "XYZ"; return e
def hang(o, e, world):  # parent o (built in character space) under pivot e, whose character-space position is world
    o.parent = e; o.location = V(o.location) - V(world); return o
REST = dict(aL=(3, 5, 0), aR=(-3, 5, 0), lL=(0, 0, 0), lR=(0, 0, 0), lean=(0, 0, 0), head=(0, 0, 0), dz=0, hoodz=0)
class Rig:
    def __init__(s, who):
        s.who = who; s.root = empty(who); s.body = empty("body", (0, 0, 2), s.root); s.neck = empty("neck", (0, 0, 2.02), s.body); s.hairp = empty("hairp", (0, 0, .95), s.neck); s.objs = []
        s.aL = empty("aL", (1.5, 0, 1.8), s.body); s.aR = empty("aR", (-1.5, 0, 1.8), s.body); s.lL = empty("lL", (.5, 0, 2), s.root); s.lR = empty("lR", (-.5, 0, 2), s.root); s.p = {}; s.lag = 0
    def pose(s, p, sway=0.0):
        q = dict(REST); q.update(p); s.p = q; r = math.radians
        for k, m in (("aL", 1), ("aR", -1), ("lL", 1), ("lR", -1)): a = q[k]; getattr(s, k).rotation_euler = (r(-a[0]), r(-m * a[1] * max(-1, min(1, 3 * math.cos(r(a[0]))))), r(-m * a[2]))  # 'out' stays outward when the arm is up
        a = q["lean"]; s.body.rotation_euler = (r(a[0]), r(a[1]), r(a[2])); s.body.location.z = 2 + 0; h = q["head"]; s.neck.rotation_euler = (r(h[0]), r(h[2]), r(h[1])); s.hairp.rotation_euler = (r(1.6 * math.sin(sway * 2.1)) , r(1.4 * math.sin(sway * 1.7 + 1)), 0)
    def place(s, x, y, rot=0, z=0, scale=1): s.root.location = (x, y, z + s.p.get("dz", 0)); s.root.rotation_euler = (0, 0, math.radians(rot)); s.root.scale = (scale,) * 3
    def face(s, kind):
        if kind in s.faces: s.head.material_slots[0].material = s.faces[kind]
        else: raise KeyError((s.who, kind))
    def hand(s, side, d=1.72): bpy.context.view_layer.update(); return (s.aL if side == "L" else s.aR).matrix_world @ V((.04 if side == "L" else -.04, -.0, -d))
    def show(s, on):
        for o in s.objs: o.hide_render = not on
def make(scene, who, faces=("smile", "smile+blink")):
    global LOOK, HOT, sc; sc = scene; LOOK = {"trim": "#3a3648", **CAST[who]}; HOT = bool(LOOK.get("hot")); before = set(bpy.data.objects); R = Rig(who); B = (0, 0, 2); sd = 1
    hang(limb("torso", (0, 0, 3), 2, 1, 2, (.94, 1), 11), R.body, B)
    hang(limb("arm", (1.54, 0, 3), 1.02, 1.04, 2, (1.12, 1.08), 21), R.aL, (1.5, 0, 3.8)); hang(limb("arm", (-1.54, 0, 3), 1.02, 1.04, 2, (1.12, 1.08), 31), R.aR, (-1.5, 0, 3.8))
    hang(limb("leg", (.51, 0, 1), .98, 1, 2, (1.06, 1.1), 41), R.lL, (.5, 0, 2)); hang(limb("leg", (-.51, 0, 1), .98, 1, 2, (1.06, 1.1), 51), R.lR, (-.5, 0, 2))
    NK = (0, 0, 4.02); n, k = 96, 48; vs = [HC + sup(2 * math.pi * i / n, -math.pi / 2 + math.pi * j / k) for j in range(k + 1) for i in range(n)]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
    uv = [((vs[q].x / HW + 1) / 2, ((vs[q].z - HC.z) / HH + 1) / 2) for f in fs for q in f]; idx = [0 if sum(vs[q].y for q in f) / 4 - HC.y < -.3 else 1 for f in fs]
    R.faces = {x: mat(f"face_{who}_{x}", img=block_face(x), rough=.6) for x in faces}; R.head = hang(obj("head", vs, fs, [R.faces[faces[0]], mat("skin", LOOK["skin"], rough=.6, glow=.16)], idx, uv, smooth=True), R.neck, NK)
    if LOOK.get("ears"):  # big ears that stick out through the hair
        sk = mat("ear", LOOK["skin"], rough=.6, glow=.16); inn = mat("earin", "#d98f78", rough=.7, glow=.1)
        for m in (-1, 1):
            for r, mt, dx, dy in ((.2, sk, 0, 0), (.12, inn, .04, -.06)):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=(0, 0, 0)); o = bpy.context.object; o.scale = (r * .95, r * .38, r * 1.2); o.rotation_euler = (0, math.radians(m * 14), math.radians(m * 24)); o.location = (m * (.77 + dx), -.10 + dy, 4.60); o.data.materials.append(mt); [setattr(p, "use_smooth", True) for p in o.data.polygons]; hang(o, R.neck, NK)
    if HOT:
        cm = mat("col", LOOK["cloth2"]); gm = mat("glow", LOOK["glow"], emit=LOOK["glow"], es=1.6); zh = lambda t: .20 + .12 * t
        hang(collar(.60, .74, 3.97, zh, cm, .3, 2 * math.pi - .1), R.body, B); hang(collar(.738, .772, lambda t: 3.975 + zh(t) - .035, lambda t: .037, gm, .3, 2 * math.pi - .1, .055), R.body, B)
    else:  # the hood lying on the shoulders / a shirt collar
        bm = mat("hood", LOOK["cloth2"]); N, M = 48, 12; rr = .07 if LOOK.get("plaid") or LOOK.get("suit") else .085; vs = []; big = 1.9 if LOOK.get("coat") else 1
        for i in range(N):
            a = 2 * math.pi * i / N; bk = (1 - math.cos(a)) / 2; R0 = .60 + .06 * bk; g = lambda v: math.copysign(abs(v) ** .7, v); c = V((g(math.sin(a)) * R0 * 1.12, -g(math.cos(a)) * R0 * .86, 4.0 + .05 * bk)); o = V((c.x, c.y, 0)).normalized()
            for j in range(M): t = 2 * math.pi * j / M; vs.append(c + o * math.cos(t) * rr * (1 + .7 * big * bk) + V((0, 0, 1)) * math.sin(t) * rr * (1 + .5 * big * bk))
        fs = [(i * M + j, ((i + 1) % N) * M + j, ((i + 1) % N) * M + (j + 1) % M, i * M + (j + 1) % M) for i in range(N) for j in range(M)]; R.collar = hang(obj("hood", vs, fs, [bm], smooth=True), R.body, B)
    h = soft_hair.build(bpy, sc, HC, sup, HH, LOOK["style"], [V(lin(c)[:3]) for c in LOOK["hair"]], 5); hang(h, R.hairp, (0, 0, 4.97)); R.hair = h
    cap = [HC + V((0, .03, .05)) + sup(2 * math.pi * i / 48, -.25 + (math.pi / 2 + .25) * j / 16, .5) * 1.035 for j in range(17) for i in range(48)]; cf = [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in range(16) for i in range(48)]
    av = lambda f, a: sum(cap[q][a] for q in f) / 4; cf = [f for f in cf if not (av(f, 1) < HC.y - .2 and av(f, 2) < HC.z + .47) and av(f, 2) > HC.z + (.1 if av(f, 1) < HC.y + .35 else -.2)]; R.cap = hang(obj("cap", cap, cf, [mat("capm", LOOK["hair"][0], rough=.6)], smooth=True), R.neck, NK)
    if LOOK.get("coat"): coat(R)
    R.objs = [o for o in bpy.data.objects if o not in before]; R.pose({}); return R
CN, CM = 72, 16
def coat_verts(t, wind=1.0, stride=0.0, fade=0.0):
    """the long skirt of the coat: hangs from the belt to the ankles, flares and ripples"""
    out = np.zeros((CN * (CM + 1), 3), np.float32); gap = .16
    for j in range(CM + 1):
        v = j / CM; z = 2.5 - 2.34 * v; w = 1.06 + .52 * v ** 1.2; d = .60 + .50 * v ** 1.1
        for i in range(CN):
            a = gap * (1 - .2 * v) + (2 * math.pi - 2 * gap * (1 - .2 * v)) * i / (CN - 1); g = lambda x: math.copysign(abs(x) ** .55, x); r = 1 + v ** 1.4 * (.055 * math.sin(a * 7 + t * 3.1) + .04 * math.sin(a * 11 - t * 2.3)) * (1 + .5 * wind)
            x = g(math.sin(a)) * w * r; y = -g(math.cos(a)) * d * r; y += v ** 1.6 * (.16 * wind * (1 + math.sin(t * 2.6 + x)) ) * (1 if y > 0 else .25) + v ** 1.5 * stride * (.22 * math.sin(a)); out[j * CN + i] = (x, y, z + (.05 * math.sin(a * 5 + t * 2) if j == CM else 0))
    return out
def coat(R):
    m = mat("coat", LOOK["cloth"], rough=.8, glow=.05); m2 = mat("coatin", "#3a1218", rough=.9)
    vs = coat_verts(0); fs = [(j * CN + i, (j + 1) * CN + i, (j + 1) * CN + i + 1, j * CN + i + 1) for j in range(CM) for i in range(CN - 1)]; o = obj("coat", [tuple(v) for v in vs], fs, [m, m2], smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .06; s.material_offset = 1; o.parent = R.root; R.coat = o
    # belt, buttons, and the shoulder cape
    for z, r, h in ((2.5, 1.03, .2),): b = limbbox((0, 0, z), (2.12, 1.14, h), mat("belt", "#2c2430", rough=.5)); hang(b, R.body, (0, 0, 2)); b = limbbox((0, -.59, z), (.34, .06, .26), mat("buckle", "#b9bcc8", rough=.3, metal=.8)); hang(b, R.body, (0, 0, 2))
    for z in (2.95, 3.3, 3.62):
        for x in (-.26, .26): bpy.ops.mesh.primitive_cylinder_add(radius=.07, depth=.05, location=(x, -.52, z), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(mat("btn", "#9a9cab", rough=.35, metal=.7)); hang(o, R.body, (0, 0, 2))
    # the hood, up: a deep cowl with a shadowed inside
    N, K = 40, 16; vs, fs = [], []
    for j in range(K + 1):
        v = j / K  # 0 = front rim, 1 = back of the head
        for i in range(N + 1):
            a = -math.pi * .5 - .55 + (math.pi + 1.10) * i / N; g = lambda x, e=.8: math.copysign(abs(x) ** e, x); rad = .98 - .62 * v ** 2.6; peak = .2 * max(0, math.sin(a)) ** 6 * (1 - .4 * v)
            x = g(math.cos(a)) * rad * .98; z = 4.66 + g(math.sin(a)) * rad * 1.0 + peak; y = -.80 + 1.62 * v - .18 * max(0, math.sin(a)) * (1 - v); z = max(z, 3.98); vs.append((x, y, z))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)]
    cap = [(K * (N + 1) + i) for i in range(N + 1)]; fs.append(tuple(cap[::-1])); o = obj("hoodup", vs, fs, [m, mat("hoodin", "#08070c", rough=1)], smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .07; s.offset = 1; s.material_offset = 1; s.material_offset_rim = 0; hang(o, R.neck, (0, 0, 4.02)); R.hoodup = o
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=(0, .02, 4.68)); v = bpy.context.object; v.scale = (.83, .60, .84); dk = bpy.data.materials.new("void"); dk.use_nodes = True; b = dk.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.002, .002, .004, 1); b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0; v.data.materials.append(dk); [setattr(p, "use_smooth", True) for p in v.data.polygons]; hang(v, R.neck, (0, 0, 4.02)); R.void = v
    def hood(up):  # up: only darkness inside; down: Sam's head shows
        for o in [R.hoodup, R.void]: o.hide_render = not up
        for o in [R.hair, R.cap, R.head] + [c for c in R.neck.children if c.name.startswith("Sphere") and c is not R.void]: o.hide_render = up
        R.collar.hide_render = False
    R.hood = hood
def limbbox(c, s, m, bevel=.03): x, y, z = [q / 2 for q in s]; o = obj("bx", [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [m], bevel=bevel); o.location = c; return o
