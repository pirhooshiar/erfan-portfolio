"""THE TOON LOOK (owner, Dec 31: "identical style" to the friends clips): flat painted clothes, dark real-looking hair with sideburns, rough inked cartoon faces, tan skin, deep film contrast. Our own drawings and characters.
face(kind): '+t' = the talking twin of a face (swap the two on the words), '+l' / '+r' look aside, '+blink'.   hair(r, cols, style): crop, shag, spikes.   panel(): clothes from LOOK['fit'].   GRADE: see cine_look.grade(im, 'toon')."""
import math, os, random
import bpy, numpy as np
from mathutils import Vector as V
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import cast, cine_look
cine_look.GRADE["toon"] = ((6, 16, 34), (255, 250, 242), .92)
K = (12, 8, 10); W = (222, 232, 240); FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
def _fat(m, r): return m.filter(ImageFilter.GaussianBlur(r * .8)).point(lambda v: 0 if v < 28 else 255 if v > 48 else (v - 28) * 12)
FACES_ = ("neutral", "dead", "annoyed", "smile", "happy", "goofy", "grin", "angry", "shout", "yell", "scared", "panic", "awe", "blank", "confused", "sad")
def _curve(q, n=14, shut=False):  # a smooth line through points
    q = [V((*p, 0)) for p in q]; m = len(q); g = (lambda i: q[i % m]) if shut else (lambda i: q[max(0, min(m - 1, i))]); out = []
    for i in range(m if shut else m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n): t = k / n; p = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); out.append((p.x, p.y))
    return out if shut else out + [(q[-1].x, q[-1].y)]
def face(kind="neutral"):
    f = cast.tex("toon_" + kind.replace("+", "_"))
    if os.path.exists(f): return f
    draw(kind, cast.rgb(cast.LOOK["skin"])[:3]).save(f); return f
def draw(kind, sk):
    """hand-inked: every line swells and thins, no two sides match, the lids and brows are cut in black"""
    base, *mods = kind.split("+"); base = base if base in FACES_ else dict(worried="scared", determined="angry", sly="annoyed").get(base, "neutral"); tk = "t" in mods; N = 1400; im = Image.new("RGB", (N, N), sk); d = ImageDraw.Draw(im); g = random.Random(base); J = lambda k=.004: g.uniform(-k, k); ox = .024 if "r" in mods else -.024 if "l" in mods else 0; P = lambda q: [(x * N, y * N) for x, y in q]
    def ink(q, w0, w1, w2=None):  # a pen line through points, its width at the start, the middle and the end
        c = _curve(q, 26); n = len(c); w2 = w1 if w2 is None else w2; ph = g.uniform(0, 6)
        for i, (x, y) in enumerate(c): u = i / (n - 1); w = (w0 + (w1 - w0) * u * 2 if u < .5 else w1 + (w2 - w1) * (u * 2 - 1)) * (1 + .07 * math.sin(u * 9 + ph)); r = max(1.5, w * N / 2); d.ellipse((x * N - r, y * N - r, x * N + r, y * N + r), fill=K)
    def blob_(q, col): d.polygon(P(_curve(q, 12, True)), fill=col)
    def ring(x, y, a, b, m, pu=.012, cut=None, thick=.020):  # one eye: the black shape is a little bigger, lower and rounder than the white one, so the line is uneven
        el = lambda a, b, dx=0, dy=0, sq=1.0: [(x + dx + a * math.copysign(abs(math.cos(t)) ** sq, math.cos(t)), y + dy + b * math.copysign(abs(math.sin(t)) ** sq, math.sin(t))) for t in [2 * math.pi * i / 60 for i in range(60)]]
        ma = Image.new("L", (N, N), 0); e = ImageDraw.Draw(ma); e.polygon(P(el(a, b, sq=.92)), fill=255); bl = Image.new("L", (N, N), 0); ImageDraw.Draw(bl).polygon(P(el(a + thick * 1.05, b + thick, m * .003, .004, .94)), fill=255)
        if cut:  # the heavy lid: (height at the nose side, height at the outer side), 0 = top of the eye, 1 = bottom
            yi, yo = y - b + 2 * b * cut[0], y - b + 2 * b * cut[1]; q = P([(x - m * a * 1.6, yi), (x + m * a * 1.6, yo), (x + m * a * 1.6, 0), (x - m * a * 1.6, 0)]); e.polygon(q, fill=0); up = P([(x - m * a * 1.6, yi - .032), (x + m * a * 1.6, yo - .024), (x + m * a * 1.6, 0), (x - m * a * 1.6, 0)]); ImageDraw.Draw(bl).polygon(up, fill=0)
        im.paste(K, None, bl); wh = Image.new("RGB", (N, N), (240, 245, 248)); sh = ma.filter(ImageFilter.GaussianBlur(N * .016)).point(lambda v: 255 if v > 235 else int(v * .75 + 60)); wh = Image.composite(wh, Image.new("RGB", (N, N), (176, 192, 206)), sh); q = ImageDraw.Draw(wh); cy = y + (b * (cut[0] + cut[1]) * .42 if cut else 0); pu and q.ellipse((N * (x + ox - pu * 1.2), N * (cy - pu), N * (x + ox + pu * 1.2), N * (cy + pu)), fill=K); im.paste(wh, None, ma)
    def mouth(q, teeth=None, low=None, tongue=None, line=.016):  # the black hole with a pen line round it, teeth drawn as their own shapes
        c = _curve(q, 10, True); ma = Image.new("L", (N, N), 0); ImageDraw.Draw(ma).polygon(P(c), fill=255); inn = Image.new("RGB", (N, N), K); e = ImageDraw.Draw(inn)
        if tongue: e.polygon(P(_curve(tongue, 10, True)), fill=(188, 96, 124))
        for t in (teeth, low):
            if t: e.polygon(P(_curve(t, 8, True)), fill=(238, 240, 242))
        n = len(c); [d.ellipse((x * N - r, y * N - r, x * N + r, y * N + r), fill=K) for i, (x, y) in enumerate(c) for r in [N * line * (.62 + .38 * math.sin(2 * math.pi * i / n * 2 + 1)) ]]; im.paste(inn, None, ma)
    for m in (-1, 1):
        L = m < 0; X_ = lambda v: .5 + m * v
        if "blink" in mods: ink([(X_(.03), .425), (X_(.11), .455), (X_(.20), .43)], .012, .022, .008); continue
        if base in ("shout", "panic"):
            ring(X_(.108), .395 + (.006 if L else 0), .088 if L else .084, .088 if L else .092, m, .008, (.13, -.1) if base == "shout" else None)
            if base == "shout": ink([(X_(.012), .352), (X_(.050), .318), (X_(.130), .290), (X_(.205), .292)], .034, .026, .006); ink([(X_(.010), .350), (X_(.018), .378), (X_(.008), .400)], .012, .009, .004)
            else: ink([(X_(.050), .262), (X_(.110), .238), (X_(.175), .258)], .010, .018, .005)
            ink([(X_(.040), .492), (X_(.10), .512), (X_(.160), .492)], .005, .009, .004); ink([(X_(.205), .440), (X_(.224), .462), (X_(.218), .488)], .008, .007, .003)
        elif base == "yell":
            ring(X_(.105), .430 + (.004 if L else -.004), .044, .050, m, 0, None, .017); ink([(X_(.030), .372), (X_(.050), .330), (X_(.100), .292), (X_(.150), .272)], .030, .022, .005); ink([(X_(.030), .372), (X_(.020), .350), (X_(.026), .325)], .016, .010, .004)
            ink([(X_(.080), .508), (X_(.115), .518), (X_(.150), .500)], .004, .010, .004); ink([(X_(.168), .452), (X_(.182), .474)], .008, .004)
        elif base == "angry":
            ring(X_(.108), .420, .080, .078, m, .011, (.36, .10)); ink([(X_(.014), .400), (X_(.060), .366), (X_(.140), .336), (X_(.215), .322)], .036, .028, .006); ink([(X_(.012), .398), (X_(.022), .425), (X_(.010), .452)], .013, .009, .004); ink([(X_(.045), .512), (X_(.105), .530), (X_(.165), .505)], .005, .010, .004); ink([(X_(.200), .452), (X_(.216), .476)], .009, .004)
        elif base in ("annoyed", "dead", "neutral"):
            c = dict(annoyed=(.60, .36), dead=(.50, .46), neutral=(.36, .30))[base]; ring(X_(.110), .420, .086, .066, m, .017, c); y0, y1 = .354 + .132 * c[0], .354 + .132 * c[1]; ink([(X_(.018), y0 - .008), (X_(.105), (y0 + y1) / 2 - .020), (X_(.212), y1 - .006)], .020, .026, .008)
            ink([(X_(.030), .492), (X_(.095), .520), (X_(.165), .500)], .004, .010, .003); base != "neutral" and ink([(X_(.055), .518), (X_(.100), .540), (X_(.140), .530)], .003, .008, .003); ink([(X_(.206), .430), (X_(.228), .446)], .010, .004)
            if base == "annoyed": ink([(X_(.012), .335 + J()), (X_(.026), .372), (X_(.010), .410)], .009, .014, .004)
        elif base in ("scared", "awe", "goofy", "happy", "smile", "blank", "grin"):
            k = dict(scared=(.090, .100, .007), awe=(.078, .088, .016), goofy=(.086, .090, .011), happy=(.078, .082, .013), smile=(.072, .076, .013), blank=(.050, .056, 0), grin=(.074, .072, .013))[base]; ring(X_(.100 if base != "blank" else .098), .418 + (.006 if L else -.004), k[0], k[1] * (1.04 if L else .97), m, k[2], None, .018 if k[0] > .06 else .015)
            if base in ("scared", "awe"): ink([(X_(.050), .268), (X_(.110), .250), (X_(.170), .280)], .009, .018, .005); ink([(X_(.060), .536), (X_(.105), .548), (X_(.150), .534)], .003, .008, .003)
            elif base in ("happy", "smile", "grin"): ink([(X_(.060), .302), (X_(.115), .282), (X_(.172), .302)], .008, .017, .005)
            if base in ("goofy", "blank"): ink([(X_(.175), .490), (X_(.196), .474)], .004, .008)
        elif base == "confused": ring(X_(.105), .42, .078 if L else .070, .080 if L else .056, m, .014, None if L else (.30, .22)); ink([(X_(.050), .285 if L else .345), (X_(.11), .262 if L else .334), (X_(.18), .290 if L else .322)], .010, .020, .005); ink([(X_(.05), .515), (X_(.10), .527), (X_(.15), .512)], .003, .008, .003)
        else: ring(X_(.105), .425, .076, .080, m, .017, (.06, .34)); ink([(X_(.045), .296), (X_(.105), .300), (X_(.180), .345)], .010, .020, .006); ink([(X_(.05), .520), (X_(.105), .535), (X_(.16), .516)], .003, .009, .003)
    if base in ("shout", "panic"):
        o = 0 if not tk else -.055; w = 0 if not tk else -.012
        mouth([(.405, .600), (.450, .560), (.505, .572), (.560, .556), (.605, .590), (.632 + w, .680 + o * .5), (.668 + w, .780 + o), (.640 + w, .826 + o), (.560, .800 + o), (.480, .808 + o), (.400, .838 + o), (.352 - w, .800 + o), (.372 - w, .700 + o * .5)], [(.408, .610), (.440, .572), (.470, .580), (.505, .574), (.540, .580), (.572, .566), (.602, .600), (.590, .634), (.560, .622), (.530, .642), (.500, .628), (.470, .645), (.440, .628), (.420, .646)], [(.390, .826 + o), (.440, .790 + o), (.500, .778 + o), (.560, .782 + o), (.625, .815 + o), (.600, .850 + o), (.420, .860 + o)], [(.440, .800 + o), (.500, .735 + o), (.570, .790 + o), (.500, .84 + o)], .013)
        for m in (-1, 1): ink([(.5 + m * .128, .590), (.5 + m * .168, .660), (.5 + m * .186, .745)], .013, .009, .003); ink([(.5 + m * .165, .610), (.5 + m * .192, .655), (.5 + m * .200, .700)], .007, .006, .002)
    elif base == "yell" or (tk and base in ("angry", "annoyed", "dead", "neutral", "confused")):
        k = 1.0 if base == "yell" and not tk else .62; y = .640; q = lambda x, v: (.505 + (x - .5) * (.75 + .25 * k), y + v * k); mouth([q(.432, .000), q(.470, -.030), q(.540, -.028), q(.592, -.004), q(.600, .060), q(.588, .150), q(.552, .176), q(.450, .172), q(.414, .150), q(.418, .070)], [q(.438, .012), q(.475, -.018), q(.540, -.016), q(.585, .006), q(.580, .030), q(.540, .020), q(.480, .020), q(.440, .036)], None, None, .014)
    elif base == "angry": mouth([(.420, .672), (.470, .644), (.545, .642), (.592, .664), (.606, .708), (.560, .700), (.470, .704), (.408, .722)], [(.430, .674), (.475, .655), (.545, .653), (.582, .670), (.570, .684), (.505, .678), (.440, .690)], None, None, .012); ink([(.624, .650), (.640, .690), (.632, .728)], .004, .008, .003); ink([(.388, .656), (.372, .694), (.380, .732)], .004, .008, .003)
    elif base in ("goofy", "happy"):
        k = (1.0 if base == "goofy" else .86) * (.62 if tk else 1); mouth([(.430, .612), (.475, .634), (.525, .626), (.580, .596), (.592, .625), (.566, .612 + .125 * k), (.530, .612 + .172 * k), (.492, .612 + .160 * k), (.452, .612 + .095 * k)], [(.440, .618), (.478, .638), (.525, .632), (.574, .606), (.570, .640), (.525, .660), (.476, .660), (.448, .644)], None, [(.476, .612 + .165 * k), (.520, .612 + .105 * k), (.560, .612 + .165 * k), (.52, .82)] if not tk else None, .010); ink([(.590, .580), (.606, .594), (.604, .616)], .008, .010, .003)
    elif base == "smile": mouth([(.440, .640), (.500, .662), (.575, .632), (.560, .690), (.505, .712), (.456, .684)], [(.446, .644), (.5, .666), (.568, .640), (.55, .672), (.5, .684), (.46, .670)], None, None, .008) if tk else (ink([(.430, .640), (.495, .686), (.580, .628)], .010, .018, .010), ink([(.572, .614), (.592, .628)], .010, .005))
    elif base == "grin": mouth([(.400, .620), (.500, .652), (.610, .612), (.598, .672), (.505, .706 + (.03 if tk else 0)), (.412, .678)], [(.406, .627), (.5, .659), (.602, .620), (.590, .666), (.505, .696), (.420, .672)], None, None, .009)
    elif base in ("awe", "blank") or tk: r = (.040 if base == "awe" else .016) + (.012 if tk else 0); mouth([(.5 + r * 1.0 * math.cos(t), .672 + r * 1.2 * math.sin(t)) for t in [i * math.pi / 4 for i in range(8)]], None, None, None, .010)
    elif base == "scared": mouth([(.425, .684), (.455, .656), (.485, .672), (.515, .654), (.545, .670), (.580, .656), (.598, .690), (.565, .716), (.530, .704), (.500, .720), (.465, .706), (.436, .718)], [(.436, .684), (.458, .666), (.485, .681), (.515, .664), (.545, .680), (.578, .667), (.586, .690), (.562, .704), (.53, .692), (.5, .707), (.466, .694), (.442, .705)], None, None, .009)
    elif base == "sad": ink([(.440, .704), (.500, .668), (.572, .700)], .009, .018, .008); ink([(.478, .728), (.51, .722), (.54, .729)], .003, .008, .003)
    elif base == "confused": ink([(.455, .690), (.510, .680), (.560, .660), (.590, .668)], .010, .018, .006)
    else: mouth([(.470, .676), (.505, .660), (.545, .664), (.562, .682), (.520, .680), (.480, .690)], None, None, None, .007); base != "neutral" and ink([(.485, .712), (.515, .718), (.545, .710)], .003, .008, .003)
    q = .72; im = im.filter(ImageFilter.GaussianBlur(.7)).crop((int(N * (.5 - q / 2)), int(N * (.535 - q / 2)), int(N * (.5 + q / 2)), int(N * (.535 + q / 2)))).resize((1024, 1024), Image.LANCZOS); a = np.asarray(im, np.float32); y = np.linspace(0, 1, 1024)[:, None, None]; return Image.fromarray(np.clip(a * (1 - .16 * np.clip((y - .55) / .45, 0, 1) ** 1.6), 0, 255).astype(np.uint8))  # the jaw falls into shade
# ---------------------------------------------------------------- clothes: flat paint, soft light, no bumps
_panel = cast.panel
def panel(part, side, seed):
    fit = cast.LOOK.get("fit")
    if not fit: return _panel(part, side, seed)
    f = cast.tex(f"t_{part}_{side}_{seed}")
    if os.path.exists(f): return f
    s = 1024; hx = lambda c: cast.rgb(c)[:3]; mul = lambda c, k: tuple(int(max(0, min(255, v * k))) for v in hx(c)); base = fit["legs"] if part == "leg" else fit["cloth"]; im = Image.new("RGB", (s, s), hx(base)); d = ImageDraw.Draw(im); R_ = lambda x0, y0, x1, y1, c: d.rectangle((x0 * s, y0 * s, x1 * s, y1 * s), fill=c); Q = lambda q, c: d.polygon([(x * s, y * s) for x, y in q], fill=c)
    if part == "torso":
        R_(0, .93, 1, 1, mul(base, .72))
        if side == "f" and fit["kind"] == "jacket":
            Q([(.34, 0), (.66, 0), (.70, 1), (.30, 1)], hx(fit["tee"])); d.pieslice((.385 * s, -.12 * s, .615 * s, .12 * s), 0, 180, fill=mul(cast.LOOK["skin"], .9)); d.arc((.375 * s, -.13 * s, .625 * s, .13 * s), 0, 180, fill=mul(fit["tee"], .72), width=14)
            Q([(.24, 0), (.36, 0), (.325, .17), (.27, .10)], mul(base, .62)); Q([(.76, 0), (.64, 0), (.675, .17), (.73, .10)], mul(base, .62)); [d.line([(x * s, 0), (y * s, s)], fill=hx(fit["trim"]), width=13) for x, y in ((.345, .305), (.655, .695))]
            icon(d, s, fit.get("icon"), hx(fit["ink"]))
        elif side == "f":
            Q([(.26, 0), (.74, 0), (.60, .13), (.5, .17), (.40, .13)], mul(base, .5)); Q([(.40, 0), (.60, 0), (.5, .07)], mul(cast.LOOK["skin"], .85)); [d.rounded_rectangle((x * s, .15 * s, (x + .028) * s, .44 * s), 12, fill=(238, 236, 230)) for x in (.435, .537)]
            t = ImageFont.truetype(FONT, 148); d.text((.5 * s, .60 * s), fit["word"], font=t, anchor="mm", fill=hx(fit["ink"]), stroke_width=9, stroke_fill=hx(fit["trim"]))
        elif side == "b" and fit["kind"] == "hoodie": d.text((.5 * s, .5 * s), fit.get("num", "7"), font=ImageFont.truetype(FONT, 420), anchor="mm", fill=hx(fit["ink"]), stroke_width=12, stroke_fill=hx(fit["trim"]))
        if side == "b": Q([(.2, 0), (.8, 0), (.66, .24), (.34, .24)], mul(base, .7))
    elif part == "arm":
        for a, b, c in fit.get("bands", ()): R_(0, a, 1, b, hx(c))
        R_(0, .74, 1, .80, mul(base, .68)); R_(0, .80, 1, 1, hx(cast.LOOK["skin"]))
    else: R_(0, .84, 1, 1, hx(fit["shoe"])); R_(0, .84, 1, .855, mul(base, .5)); R_(0, .95, 1, 1, hx(fit.get("sole", "#f2efe8")))
    a = np.asarray(im, np.float32); y = np.linspace(0, 1, s)[:, None, None]; x = np.abs(np.linspace(-1, 1, s))[None, :, None]; a = a * (1.0 - .26 * y) * (1 - .12 * x ** 3); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f); return f
def icon(d, s, k, c):
    if k == "star": d.polygon([(s * (.5 + r * math.sin(i * math.pi / 5)), s * (.44 - r * math.cos(i * math.pi / 5))) for i in range(10) for r in [(.115, .048)[i % 2]]], fill=c)
    elif k == "stripes": [d.polygon([(s * (.325 - .02 * q), s * q), (s * (.675 + .02 * q), s * q), (s * (.676 + .02 * q), s * (q + .055)), (s * (.324 - .02 * q), s * (q + .055))], fill=c) for q in (.36, .48)]
# ---------------------------------------------------------------- hair: a dark shell with a cut hairline and sideburns, fine strands in the paint and in the light, tufts that break the outline
def _ip(x, pts):
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if a <= x <= b: return p + (q - p) * (x - a) / (b - a)
    return pts[-1][1]
HEAD = 1.13  # the head is this much bigger than on our older films, and sits lower, into the shirt
def finish(r):
    for q in (r.cap, getattr(r, "collar", None)):
        if q: q.hide_render = q.hide_viewport = True; q in r.objs and r.objs.remove(q)
    r.neck.scale = (HEAD,) * 3; r.neck.location.z -= .06
    bpy.ops.mesh.primitive_cylinder_add(radius=.42, depth=.30, location=(0, 0, 4.0), vertices=40); k = bpy.context.object; k.data.materials.append(cast.mat("neck_" + r.who, cast.LOOK["skin"], rough=.6)); [setattr(p, "use_smooth", True) for p in k.data.polygons]; cast.hang(k, r.body, (0, 0, 2)); r.objs.append(k)
def hair(r, cols, style="crop"):
    if style == "locks":  # big overlapping locks with a wavy fringe
        cine_look.hair(r, cols, seed=7, side=22); m = r.hair.data.materials[0].node_tree.nodes["Principled BSDF"]; m.inputs["Roughness"].default_value = .55; m.inputs["Emission Strength"].default_value = 0; return finish(r)
    rnd = random.Random(style); HC = cast.HC; n, m = 420, 60; VS, FS, CO = [], [], []; H = [V(cast.lin(c)[:3]) for c in cols]; no = [rnd.random() for _ in range(n)]; no2 = [rnd.random() for _ in range(n // 7)]; nz = lambda a: (lambda q, u: no2[int(q) % 60] * (1 - u) + no2[(int(q) + 1) % 60] * u)(a / 6, a / 6 % 1)
    line_ = dict(crop=[(0, .46), (10, .50), (26, .58), (40, .52), (48, .44), (52, .05), (58, -.20), (74, -.24), (80, .0), (96, .02), (106, -.30), (180, -.50)], spikes=[(0, .50), (30, .56), (44, .54), (50, .46), (54, .10), (60, -.10), (74, -.14), (80, .05), (96, .04), (106, -.30), (180, -.48)], shag=[(0, .30), (46, .30), (52, .05), (60, -.22), (76, -.30), (84, -.12), (98, -.12), (108, -.42), (180, -.62)])[style]
    def rad(x, az, v):
        fr = math.exp(-(x / 66) ** 2); lip = min(1, v / .05) ** .5; t = .055 + .075 * min(1, v / .3)
        if style == "crop": t += .36 * math.exp(-((x + 8) / 62) ** 2) * math.exp(-((v - .46) / .34) ** 2) + .07 * v
        elif style == "spikes": t += .12 * fr * math.exp(-((v - .45) / .4) ** 2) + .05 * v
        else: t += .10 + .10 * math.exp(-((v - .5) / .35) ** 2) + .045 * abs(math.sin(math.radians(az * 5.5 + 150 * v))) * (1 - v ** 3)
        return .99 + t * lip
    sw = dict(crop=46, spikes=0, shag=70)[style]
    for i in range(n):
        az = 360 * i / n; a = min(az, 360 - az); x = az if az < 180 else az - 360; e0 = _ip(a, line_)
        if style == "shag" and a < 56: q = (x + 56) / 112; e0 = .50 - .17 * abs(math.sin(math.pi * (q * 3.2 + .15))) ** .7 - .10 * q
        for j in range(m + 1):
            v = j / m; el = e0 + (math.pi / 2 - e0) * v; s1 = nz(az + sw * v + 360); s2 = no[int(i + sw * v * n / 360) % n]; p = HC + V((0, .015, .02)) + V(cast.sup(math.radians(az), el, .5, .74)) * (rad(x, az, v) + (.030 * (s1 - .5) + .006 * (s2 - .5)) * min(1, v / .1) * (1 - v ** 6)); VS.append(p)
            li = max(0, min(1, 0.0 + .26 * s1 + .20 * s2 + .50 * math.exp(-((v - (.40 + .08 * s1)) / .13) ** 2) * (.35 + .65 * s1))); CO.append((*(H[0].lerp(H[1], li * 2) if li < .5 else H[1].lerp(H[2], li * 2 - 1)), 1))
    FS = [(i * (m + 1) + j, ((i + 1) % n) * (m + 1) + j, ((i + 1) % n) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    def tuft(az, el, L, w, up, sd, bend=.0):  # a flat pointed lock that grows out of the shell
        b0 = len(VS); q0 = HC + V(cast.sup(math.radians(az), el, .5, .74)) * (rad(az, az, max(.05, (el - .4) / 1.17)) - .05); o = (q0 - HC).normalized(); s = V((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)); u_ = (o * (1 - up) + V((0, 0, 1)) * up).normalized()
        for i in range(9):
            u = i / 8; c = q0 + u_ * L * u + s * (sd * u * u) + V((0, 0, -bend * u * u)); k = w * (1 - u) ** .75 * (.8 + .5 * u)
            for j in range(6): t = tau * j / 6; VS.append(c + s * math.cos(t) * k + o.cross(s).normalized() * math.sin(t) * k * .45); li = .12 + .45 * u * max(0, math.sin(t)); CO.append((*H[0].lerp(H[1], min(1, li * 1.6)), 1))
        FS.extend((b0 + i * 6 + j, b0 + i * 6 + (j + 1) % 6, b0 + (i + 1) * 6 + (j + 1) % 6, b0 + (i + 1) * 6 + j) for i in range(8) for j in range(6))
    tau = 2 * math.pi; U = rnd.uniform
    if style == "spikes": [tuft(a + U(-6, 6), e + U(-.05, .05), U(.10, .20), U(.16, .22), .62, U(-.14, .14), 0) for e in (.72, .95, 1.2) for a in range(-56, 57, 16)] + [tuft(a, U(.9, 1.2), U(.2, .3), .13, .5, U(-.1, .1)) for a in range(70, 300, 26)]
    me = bpy.data.meshes.new("thair"); me.from_pydata([tuple(v) for v in VS], [], FS); mt = cast.mat("thair_" + r.who, vcol=True, rough=.52); mt.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0; me.materials.append(mt); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in CO for x in c])
    o = bpy.data.objects.new("thair", me); cast.sc.collection.objects.link(o); cast.hang(o, r.hairp, (0, 0, 4.97)); r.objs.append(o)
    r.hair.hide_render = r.hair.hide_viewport = True; r.hair in r.objs and r.objs.remove(r.hair); r.hair = o; finish(r)
def on(): cast.block_face = face; cast.panel = panel
