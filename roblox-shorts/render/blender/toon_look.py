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
BIGP = 0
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
VIS = dict(m0=(.066, 0, 0, .014, 0, 0), m1=(.058, .010, .016, .010, .010, 0), m2=(.066, .018, .036, .014, .018, 0), m3=(.074, .026, .066, .018, .024, .030), m4=(.080, .034, .104, .020, .028, .048), ee=(.084, .018, .024, .018, .026, 0), ff=(.056, .008, .010, .004, .012, 0), o1=(.030, .024, .030, 0, 0, 0), o2=(.042, .036, .050, 0, 0, .022))
def draw(kind, sk):
    """hand-inked: every line swells and thins, no two sides match, the lids and brows are cut in black"""
    base, *mods = kind.split("+"); base = base if base in FACES_ else dict(worried="scared", determined="angry", sly="annoyed").get(base, "neutral"); tk = "t" in mods; N = 1400; im = Image.new("RGB", (N, N), sk); d = ImageDraw.Draw(im); g = random.Random(base); J = lambda k=.004: g.uniform(-k, k); ox = .024 if "r" in mods else -.024 if "l" in mods else 0; P = lambda q: [(x * N, y * N) for x, y in q]
    def ink(q, w0, w1, w2=None):  # a pen line through points, its width at the start, the middle and the end
        c = _curve(q, 26); n = len(c); w2 = w1 if w2 is None else w2; ph = g.uniform(0, 6)
        for i, (x, y) in enumerate(c): u = i / (n - 1); w = (w0 + (w1 - w0) * u * 2 if u < .5 else w1 + (w2 - w1) * (u * 2 - 1)) * (1 + .07 * math.sin(u * 9 + ph)); r = max(1.3, w * N / 2 * .66); d.ellipse((x * N - r, y * N - r, x * N + r, y * N + r), fill=K)
    def blob_(q, col): d.polygon(P(_curve(q, 12, True)), fill=col)
    def ring(x, y, a, b, m, pu=.012, cut=None, thick=.020):
        thick *= .74; pu *= 1.15  # one eye: the black shape is a little bigger, lower and rounder than the white one, so the line is uneven
        el = lambda a, b, dx=0, dy=0, sq=1.0: [(x + dx + a * math.copysign(abs(math.cos(t)) ** sq, math.cos(t)), y + dy + b * math.copysign(abs(math.sin(t)) ** sq, math.sin(t))) for t in [2 * math.pi * i / 60 for i in range(60)]]
        ma = Image.new("L", (N, N), 0); e = ImageDraw.Draw(ma); e.polygon(P(el(a, b, sq=.92)), fill=255); bl = Image.new("L", (N, N), 0); ImageDraw.Draw(bl).polygon(P(el(a + thick * 1.05, b + thick, m * .003, .004, .94)), fill=255)
        if cut:  # the heavy lid: (height at the nose side, height at the outer side), 0 = top of the eye, 1 = bottom
            yi, yo = y - b + 2 * b * cut[0], y - b + 2 * b * cut[1]; q = P([(x - m * a * 1.6, yi), (x + m * a * 1.6, yo), (x + m * a * 1.6, 0), (x - m * a * 1.6, 0)]); e.polygon(q, fill=0); up = P([(x - m * a * 1.6, yi - .032), (x + m * a * 1.6, yo - .024), (x + m * a * 1.6, 0), (x - m * a * 1.6, 0)]); ImageDraw.Draw(bl).polygon(up, fill=0)
        im.paste(K, None, bl); wh = Image.new("RGB", (N, N), (240, 245, 248)); sh = ma.filter(ImageFilter.GaussianBlur(N * .016)).point(lambda v: 255 if v > 235 else int(v * .75 + 60)); wh = Image.composite(wh, Image.new("RGB", (N, N), (176, 192, 206)), sh); q = ImageDraw.Draw(wh); cy = y + (b * (cut[0] + cut[1]) * .42 if cut else 0)
        if BIGP: pu = max(pu, min(BIGP, min(a, b) * .48))  # a film can ask for bigger pupils
        if "b" in mods or "c" in mods:  # blind: a big milky iris with a pale, soft pupil and no black at all ("c" = just clearing up)
            R1 = max(.034, min(a, b) * .64); im2 = Image.new("RGB", (N, N), (168, 190, 206)); z2 = ImageDraw.Draw(im2)
            for k_ in range(24): u = 1 - k_ / 24; r_ = N * R1 * u; w_ = 1 - u; z2.ellipse((N * x - r_, N * cy - r_, N * x + r_, N * cy + r_), fill=tuple(int(p + (s - p) * min(1, w_ * 1.5)) for p, s in zip((150, 178, 198), (232, 240, 244))))
            mk = Image.new("L", (N, N), 0); ImageDraw.Draw(mk).ellipse((N * (x - R1), N * (cy - R1), N * (x + R1), N * (cy + R1)), fill=255); wh.paste(im2, None, mk.filter(ImageFilter.GaussianBlur(N * .0022))); q = ImageDraw.Draw(wh); q.ellipse((N * (x - R1), N * (cy - R1), N * (x + R1), N * (cy + R1)), outline=(112, 136, 156), width=int(N * .0035)); q.ellipse((N * (x - R1 * .62), N * (cy - R1 * .70), N * (x - R1 * .18), N * (cy - R1 * .30)), fill=(255, 255, 255))
            if "c" in mods: q.ellipse((N * (x - pu * .9), N * (cy - pu * .8), N * (x + pu * .9), N * (cy + pu * .8)), fill=(84, 98, 110))
            pu = 0
        pu and q.ellipse((N * (x + ox - pu * 1.2), N * (cy - pu), N * (x + ox + pu * 1.2), N * (cy + pu)), fill=K); im.paste(wh, None, ma)
    def mouth(q, teeth=None, low=None, tongue=None, line=.016):  # the black hole with a pen line round it, teeth drawn as their own shapes
        c = _curve(q, 60, True); line *= .8; ma = Image.new("L", (N, N), 0); ImageDraw.Draw(ma).polygon(P(c), fill=255); inn = Image.new("RGB", (N, N), K); e = ImageDraw.Draw(inn)
        if tongue: e.polygon(P(_curve(tongue, 10, True)), fill=(188, 96, 124))
        for t in (teeth, low):
            if t: e.polygon(P(_curve(t, 8, True)), fill=(238, 240, 242))
        n = len(c); [d.ellipse((x * N - r, y * N - r, x * N + r, y * N + r), fill=K) for i, (x, y) in enumerate(c) for r in [N * line * (.62 + .38 * math.sin(2 * math.pi * i / n * 2 + 1)) ]]; im.paste(inn, None, ma)
    for m in (-1, 1):
        L = m < 0; X_ = lambda v: .5 + m * v
        if "half" in mods: ring(X_(.105), .420, .078, .080, m, .012, (.60, .56)); ink([(X_(.022), .416), (X_(.105), .404), (X_(.190), .414)], .012, .020, .008); continue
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
    vis = next((m for m in mods if m in VIS), None)
    if vis:  # a mouth for lip sync: half width, upper lip, lower lip, corner lift, upper teeth, tongue
        w, u, l, c, te, to = VIS[vis]; sad = -1 if base in ("scared", "panic", "sad", "blank") else 1; c *= sad; x0, y0 = .505, .652
        if u + l < .012: ink([(x0 - w, y0 - c), (x0 - w * .4, y0 + c * .5), (x0 + w * .45, y0 + c * .45), (x0 + w, y0 - c * 1.15)], .010, .018, .010)
        else:
            q = [(x0 - w, y0 - c), (x0 - w * .55, y0 - u * .8 - c * .2), (x0, y0 - u), (x0 + w * .55, y0 - u * .85 - c * .2), (x0 + w, y0 - c * 1.15), (x0 + w * .72, y0 + l * .68), (x0 + w * .30, y0 + l), (x0 - w * .30, y0 + l * .98), (x0 - w * .74, y0 + l * .64)]
            T_ = [(x0 - w * .86, y0 - c * .9 - .002), (x0 - w * .5, y0 - u * .74), (x0, y0 - u * .92), (x0 + w * .5, y0 - u * .78), (x0 + w * .86, y0 - c), (x0 + w * .6, y0 - u + te), (x0, y0 - u + te * 1.15), (x0 - w * .6, y0 - u + te)] if te else None
            mouth(q, T_, None, [(x0 - w * .5, y0 + l), (x0 - w * .1, y0 + l - to), (x0 + w * .4, y0 + l - to * .9), (x0 + w * .6, y0 + l), (x0, y0 + l * 1.5)] if to else None, .010)
    elif base in ("shout", "panic"):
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
    qx, qy, cy = .63, .78, .500; return im.filter(ImageFilter.GaussianBlur(.6)).crop((int(N * (.5 - qx / 2)), int(N * (cy - qy / 2)), int(N * (.5 + qx / 2)), int(N * (cy + qy / 2)))).resize((1024, 1024), Image.LANCZOS)
# ---------------------------------------------------------------- clothes: flat paint, soft light, no bumps
_panel = cast.panel
def panel(part, side, seed):
    fit = cast.LOOK.get("fit")
    if not fit: return _panel(part, side, seed)
    f = cast.tex(f"t_{part}_{side}_{seed}")
    if os.path.exists(f): return f
    s = 2048; hx = lambda c: cast.rgb(c)[:3]; mul = lambda c, k: tuple(int(max(0, min(255, v * k))) for v in hx(c)); base = fit["legs"] if part == "leg" else fit["cloth"]; im = Image.new("RGB", (s, s), hx(base)); d = ImageDraw.Draw(im); R_ = lambda x0, y0, x1, y1, c: d.rectangle((x0 * s, y0 * s, x1 * s, y1 * s), fill=c); Q = lambda q, c: d.polygon([(x * s, y * s) for x, y in q], fill=c)
    if part == "torso":
        R_(0, .93, 1, 1, mul(base, .72))
        if side == "f" and fit["kind"] == "jacket":
            Q([(.34, 0), (.66, 0), (.70, 1), (.30, 1)], hx(fit["tee"])); d.pieslice((.385 * s, -.12 * s, .615 * s, .12 * s), 0, 180, fill=mul(cast.LOOK["skin"], .9)); d.arc((.375 * s, -.13 * s, .625 * s, .13 * s), 0, 180, fill=mul(fit["tee"], .72), width=28)
            Q([(.24, 0), (.36, 0), (.325, .17), (.27, .10)], mul(base, .62)); Q([(.76, 0), (.64, 0), (.675, .17), (.73, .10)], mul(base, .62)); [d.line([(x * s, 0), (y * s, s)], fill=hx(fit["trim"]), width=24) for x, y in ((.345, .305), (.655, .695))]
            icon(d, s, fit.get("icon"), hx(fit["ink"]))
        elif side == "f":
            Q([(.26, 0), (.74, 0), (.60, .13), (.5, .17), (.40, .13)], mul(base, .5)); Q([(.40, 0), (.60, 0), (.5, .07)], mul(cast.LOOK["skin"], .85)); [d.rounded_rectangle((x * s, .15 * s, (x + .028) * s, fit.get("cord", .44) * s), 24, fill=(238, 236, 230)) for x in (.435, .537)]
            t = ImageFont.truetype(FONT, fit.get("wsize", 296)); d.text((.5 * s, fit.get("wy", .60) * s), fit["word"], font=t, anchor="mm", fill=hx(fit["ink"]), stroke_width=18, stroke_fill=hx(fit["trim"]))
        elif side == "b" and fit["kind"] == "hoodie": d.text((.5 * s, .5 * s), fit.get("num", "7"), font=ImageFont.truetype(FONT, 840), anchor="mm", fill=hx(fit["ink"]), stroke_width=24, stroke_fill=hx(fit["trim"]))
        if side == "b": Q([(.2, 0), (.8, 0), (.66, .24), (.34, .24)], mul(base, .7))
    elif part == "arm":
        for a, b, c in fit.get("bands", ()): R_(0, a, 1, b, hx(c))
        R_(0, .74, 1, .80, mul(base, .68)); R_(0, .80, 1, 1, hx(cast.LOOK["skin"]))
    else: R_(0, .80, 1, .815, mul(base, .6)); side in "fb" and R_(.49, 0, .51, .80, mul(base, .82))
    im = im.resize((1024, 1024), Image.LANCZOS); s = 1024; a = np.asarray(im, np.float32); y = np.linspace(0, 1, s)[:, None, None]; x = np.abs(np.linspace(-1, 1, s))[None, :, None]; l = a.mean(2, keepdims=True) / 255; mx = a.max(2, keepdims=True) + 1; sat = 1 - a.min(2, keepdims=True) / mx; deep = np.clip(.55 + .5 * sat - .35 * np.clip(l - .6, 0, 1), 0, 1); k = 1.20 - (.78 * deep) * y ** .95; k = k * (1 - .22 * x ** 3); hue = np.clip(a / mx, .02, 1) ** (.55 * y * sat); a = a * k * hue; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f); return f
def icon(d, s, k, c):
    if k == "star": d.polygon([(s * (.5 + r * math.sin(i * math.pi / 5)), s * (.44 - r * math.cos(i * math.pi / 5))) for i in range(10) for r in [(.115, .048)[i % 2]]], fill=c)
    elif k == "stripes": [d.polygon([(s * (.325 - .02 * q), s * q), (s * (.675 + .02 * q), s * q), (s * (.676 + .02 * q), s * (q + .055)), (s * (.324 - .02 * q), s * (q + .055))], fill=c) for q in (.36, .48)]
# ---------------------------------------------------------------- hair: a dark shell with a cut hairline and sideburns, fine strands in the paint and in the light, tufts that break the outline
def _ip(x, pts):
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if a <= x <= b: return p + (q - p) * (x - a) / (b - a)
    return pts[-1][1]
HEAD = 1.0; HE, HH_ = .50, .86  # the classic round-sided head: a drum with soft top and bottom edges, .62 as wide as the body
def on_head(az, el, k=1.0): return cast.HC + V(cast.sup(az, el, HE, HH_)) * k
def gauge(v):  # how many head-sizes from the middle a point is, whatever its direction
    x, y, z = abs(v.x / cast.HW), abs(v.y / cast.HD), abs(v.z / cast.HH); return (((x ** (2 / HH_) + y ** (2 / HH_)) ** (HH_ / 2)) ** (2 / HE) + z ** (2 / HE)) ** (HE / 2)
def tint(m, dist=.55, ao=.75, attr="sh"):  # painted shade x soft contact shadow, on top of whatever colour the material has
    t = m.node_tree; b = t.nodes["Principled BSDF"]; i = b.inputs["Base Color"]; src = i.links[0].from_socket if i.links else None; col = tuple(i.default_value)
    def mul(f):
        nonlocal src; x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; A, B = [q for q in x.inputs if q.type == "RGBA"]; A.default_value = col
        if src: t.links.new(src, A)
        t.links.new(f, B); src = [q for q in x.outputs if q.type == "RGBA"][0]
    if attr: n = t.nodes.new("ShaderNodeVertexColor"); n.layer_name = attr; mul(n.outputs[0])
    if ao: n = t.nodes.new("ShaderNodeAmbientOcclusion"); n.inputs["Distance"].default_value = dist; r = t.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .15; e[1].position = .85; e[0].color = (1 - ao, (1 - ao) * .85, (1 - ao) * .8, 1); t.links.new(n.outputs["AO"], r.inputs[0]); mul(r.outputs[0])
    t.links.new(src, i)
def dress_up(r):  # what the painted block body cannot show: a leather belt with a buckle, and round sneakers
    fit = cast.LOOK.get("fit") or {}; skin = lambda n, c, rough=.55, metal=0: cast.mat(n + r.who, c, rough=rough, metal=metal); add = lambda o, e, at: (cast.hang(o, e, at), r.objs.append(o))
    def cube(c, s, m, b=.03): o = cast.limbbox(c, s, m, b); return o
    if fit.get("kind") == "jacket":
        lt, bk = skin("belt", "#4a2a16", .45), skin("buckle", "#d3d6da", .2, 1); add(cube((0, 0, 2.03), (2.10, 1.13, .22), lt, .02), r.body, (0, 0, 2)); [add(cube(c, q, bk, .012), r.body, (0, 0, 2)) for c, q in (((0, -.58, 2.115), (.30, .05, .045)), ((0, -.58, 1.945), (.30, .05, .045)), ((-.13, -.58, 2.03), (.045, .05, .21)), ((.13, -.58, 2.03), (.045, .05, .21)), ((.03, -.59, 2.03), (.17, .04, .035)))]
    up, so, tr = skin("shoe", fit.get("shoe", "#e8e4da"), .5), skin("sole", fit.get("sole", "#f4f0e6"), .6), skin("shoetrim", fit.get("lace", "#f4f0e6"), .6)
    def slab(z0, z1, gw, m, x0, toe=0.0):  # a rounded shoe outline, lofted between two heights, falling toward the toe
        n, k = 40, 7; vs = []
        for j in range(k + 1):
            v = j / k; z = z0 + (z1 - z0) * v; sh = 1 - .30 * max(0, v - .35) ** 1.6 * 2 if toe else 1
            for i in range(n):
                a = 2 * math.pi * i / n; c, q = math.cos(a), math.sin(a); g = lambda p, e: math.copysign(abs(p) ** e, p); y = -.26 - g(c, .62) * .84 * gw * (sh if c > 0 else 1); x = x0 + g(q, .62) * .53 * gw * (.94 + .06 * sh); zz = z - toe * v * max(0, min(1, (-y - .25) / .8)) ** 1.5; vs.append((x, y, zz))
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)] + [tuple(range(n))[::-1], tuple(k * n + i for i in range(n))]; o = cast.obj("shoe", vs, fs, [m], smooth=True); b = o.modifiers.new("b", "BEVEL"); b.width = .05; b.segments = 3; b.limit_method = "ANGLE"; return o
    for e, x in ((r.lL, .52), (r.lR, -.52)):
        at = (math.copysign(.5, x), 0, 2); add(slab(0, .15, 1.04, so, x), e, at); add(slab(.13, .56, 1.0, up, x, .20), e, at); [add(cube((x, y, z), (.52, .07, .05), tr, .02), e, at) for y, z in ((-.60, .535), (-.74, .485), (-.88, .425))]
def finish(r):
    for q in (r.cap, getattr(r, "collar", None)):
        if q: q.hide_render = q.hide_viewport = True; q in r.objs and r.objs.remove(q)
    me = r.head.data; n, k = 96, 48; off = r.head.location.copy()
    if len(me.vertices) == n * (k + 1):
        for j in range(k + 1):
            for i in range(n): me.vertices[j * n + i].co = on_head(2 * math.pi * i / n, -math.pi / 2 + math.pi * j / k)
        uv = me.uv_layers[0].data  # the face is painted from straight ahead
        for l in me.loops: c = me.vertices[l.vertex_index].co - cast.HC; uv[l.index].uv = ((c.x / cast.HW + 1) / 2, (c.z / cast.HH + 1) / 2)
        me.update()
    sh = me.color_attributes.new("sh", "FLOAT_COLOR", "POINT")  # painted shade on the skin: light in the middle of the face, warm and darker round the sides and under the jaw
    for v in me.vertices:
        c = v.co - cast.HC; z = c.z / cast.HH; q = abs(c.x) / cast.HW; d = .50 * max(0, min(1, (-z - .42) / .58)) ** 1.25 + .34 * max(0, (q - .45) / .55) ** 1.8 + .16 * max(0, (z - .35) / .65); k = max(.25, 1.06 - d); sh.data[v.index].color = (k ** .85, k ** 1.05, k ** 1.22, 1)
    for m in list(r.faces.values()) + [me.materials[1]]: tint(m)
    for m in list(r.faces.values()) + [me.materials[1]]: b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = .05; b.inputs["Roughness"].default_value = .8; b.inputs["Specular IOR Level"].default_value = .12
    r.neck.scale = (HEAD,) * 3; r.neck.location.z -= .05
    for o in r.objs:  # hard block edges and matte cloth
        for md in o.modifiers:
            if md.type == "BEVEL": md.width = .016; md.segments = 2
        for m in getattr(o.data, "materials", ()) or ():
            if m and m.use_nodes and o.name.split(".")[0] in ("torso", "arm", "leg"): b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = .03; b.inputs["Roughness"].default_value = .85; b.inputs["Specular IOR Level"].default_value = .12; m.get("done") or tint(m, attr=None); m["done"] = 1
    dress_up(r)
    bpy.ops.mesh.primitive_cylinder_add(radius=.40, depth=.30, location=(0, 0, 3.98), vertices=40); k = bpy.context.object; k.data.materials.append(cast.mat("neck_" + r.who, cast.LOOK["skin"], rough=.8)); [setattr(p, "use_smooth", True) for p in k.data.polygons]; cast.hang(k, r.body, (0, 0, 2)); r.objs.append(k)
STYLE = dict(  # hairline: (degrees from the nose, height); locks: (start az, tip az, tip height, width, lift, flick, start height)
    crop=dict(line=[(0, .40), (14, .50), (38, .54), (54, .48), (57, .10), (62, -.10), (72, -.14), (80, .04), (100, .04), (108, -.34), (180, -.55)], th=.06),
    shag=dict(line=[(0, .40), (52, .40), (60, .10), (65, -.10), (74, -.14), (82, .0), (100, .0), (108, -.42), (180, -.62)], th=.05),
    spikes=dict(line=[(0, .50), (36, .54), (52, .50), (56, .10), (62, -.06), (70, -.10), (78, .06), (100, .06), (108, -.30), (180, -.50)], th=.06))
def hair(r, cols, style="crop"):
    """low, chunky hair: a tight dark shell with a cut hairline, then big folded locks that run from the parting and flick out at the tips"""
    rnd = random.Random(style); U = rnd.uniform; H = [V(cast.lin(c)[:3]) for c in cols]; VS, FS, CO, SM = [], [], [], []; S = STYLE[style]; rd = math.radians; mix = lambda k: H[0].lerp(H[1], min(1, k * 2)) if k < .5 else H[1].lerp(H[2], min(1, k * 2 - 1))
    n, m = 180, 16
    for i in range(n):
        az = 360 * i / n; a = min(az, 360 - az); e0 = _ip(a, S["line"])
        for j in range(m + 1): v = j / m; VS.append(on_head(rd(az), e0 + (math.pi / 2 - e0) * v, 1.012 + S["th"] * min(1, v / .10) ** .6)); CO.append(mix(.02 + .16 * v))
    for i in range(n):
        for j in range(m): q = (i + 1) % n; FS.append((i * (m + 1) + j, q * (m + 1) + j, q * (m + 1) + j + 1, i * (m + 1) + j + 1)); SM.append(True)
    def lock(a0, a1, e1, w, lift, flick=0.0, e0=1.30, tone=0.0, L=14, out=0.0, thick=.09, curl=0.0, lay=0.0):
        """a folded strip along the head: a0 -> a1 around, e0 -> e1 down; it stands off the head by lift and its tip flicks out"""
        P, KS = [], []; wrap = lambda q, k: cast.HC + (q - cast.HC) * (k / max(.05, gauge(q - cast.HC)))
        for i in range(L + 1):
            u = i / L; az = a0 + (a1 - a0) * u ** .8; el = e0 + (e1 - e0) * u ** 1.15; k = 1.03 + S["th"] + lay + lift * math.sin(math.pi * min(1, u * .92 + .08)) ** .8 - .05 * u + flick * max(0, (u - .66) / .34) ** 2.2; p = on_head(rd(az), el, k); p.z += curl * max(0, (u - .6) / .4) ** 2 + out * u ** 2; P.append(p); KS.append(gauge(p - cast.HC))
        t0 = U(-.07, .07) + tone
        rows = []
        for i, p in enumerate(P):
            u = i / L; T = (P[min(L, i + 1)] - P[max(0, i - 1)]).normalized(); N = (p - cast.HC); N = (N - T * N.dot(T)).normalized(); B = T.cross(N); ww = w * min(1, .35 + u / .30) * (1 - max(0, (u - .45) / .55) ** 1.7) + .002; tt = thick * (1 - u ** 2.2); rows.append([wrap(p + B * x * ww, KS[i] + z * tt) if not out else p + B * x * ww + N * z * tt for x, z in ((-1, -.7), (-.45, .75), (.35, 1.0), (1, -.7))])
        for f, sh in ((0, -.08), (1, .10), (2, -.02)):  # three long facets, each its own tone, so the fold reads like the painted meshes
            b0 = len(VS)
            for i, q in enumerate(rows):
                u = i / L; li = .10 + t0 + sh + .62 * math.exp(-((u - .46) / .17) ** 2) + .10 * u
                for x in (q[f], q[f + 1]): VS.append(x); CO.append(mix(max(0, min(1, li))))
            for i in range(L): FS.append((b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2)); SM.append(True)
    def fan(a1, e1, w, lift=.08, flick=0.0, up=0.0, side=0.0, lay=0.0, thick=.05, tone=0.0, L=18, crown=(10, 1.18), tw=0.0):
        """a lock from the crown over the round of the head to its tip (the shortest way), tip flicked out, up and sideways"""
        d0, d1 = (on_head(rd(crown[0] + tw), crown[1]) - cast.HC).normalized(), (on_head(rd(a1), e1) - cast.HC).normalized(); th = d0.angle(d1); wrap = lambda q, k: cast.HC + (q - cast.HC) * (k / max(.05, gauge(q - cast.HC))); P, KS = [], []
        for i in range(L + 1):
            u = i / L; d = (d0 * math.sin((1 - u) * th) + d1 * math.sin(u * th)) / math.sin(th); kk = 1.03 + S["th"] + lay + lift * math.sin(math.pi * min(1, .12 + u * .86)) ** .9; p = wrap(cast.HC + d, kk); f = max(0, (u - .68) / .32) ** 1.9; o = V((d1.x, d1.y, 0)).normalized(); p = p + o * flick * f + V((0, 0, up * f)) + V((-o.y, o.x, 0)) * side * max(0, (u - .35) / .65) ** 1.6; P.append(p); KS.append(gauge(p - cast.HC))
        t0 = U(-.05, .05) + tone; rows = []
        for i, p in enumerate(P):
            u = i / L; T = (P[min(L, i + 1)] - P[max(0, i - 1)]).normalized(); N = p - cast.HC; N = (N - T * N.dot(T)).normalized(); B = T.cross(N); ww = w * (.30 + .70 * min(1, u / .5) ** .8) * (1 - max(0, (u - .60) / .40) ** 1.5) + .001; tt = thick * (1 - u ** 3); rows.append([wrap(p + B * x * ww, KS[i] + z * tt) for x, z in ((-1, -1.0), (-.72, .35), (-.15, .85), (.45, .75), (1, -1.0))])
        for f, sh in ((0, -.10), (1, .02), (2, .10), (3, -.04)):
            b0 = len(VS)
            for i, q in enumerate(rows):
                u = i / L; li = .12 + t0 + sh * .8 + .46 * math.exp(-((u - .50) / .17) ** 2) + .12 * u
                for x in (q[f], q[f + 1]): VS.append(x); CO.append(mix(max(0, min(1, li))))
            for i in range(L): FS.append((b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2)); SM.append(True)
    if style == "shag":  # a full mop: long locks fan out from the crown, a heavy fringe over the forehead, wild tips at the ears and the neck
        for q, (a, e, fl, up) in enumerate(((180, -.52, .10, 0), (150, -.48, .14, .02), (210, -.48, .14, .02), (122, -.30, .24, .06), (238, -.30, .24, .06), (100, -.12, .26, .08), (260, -.12, .26, .08))): fan(a, e, .36, .06, fl, up, lay=.02 * (q % 2))
        for q, (a, e, w, li, fl, up, sd) in enumerate(((80, .02, .25, .08, .26, .10, .02), (-80, .02, .25, .08, .26, .10, -.02), (68, .14, .24, .10, .22, .02, .05), (-68, .14, .24, .10, .22, .02, -.05), (54, .22, .24, .11, .08, -.02, .06), (-52, .20, .25, .11, .08, -.02, -.08), (38, .27, .24, .12, .05, 0, .08), (-35, .25, .26, .12, .05, 0, -.10), (21, .31, .23, .13, .04, 0, .07), (-16, .28, .27, .14, .05, 0, -.12), (4, .35, .20, .15, .04, 0, -.05))): fan(a, e, w, li, fl, up, sd, lay=.02 + .028 * (q // 2 % 2) + .010 * q, tone=.03 * (q % 2))
        for a, e, up, sd in ((92, .22, .16, .04), (-94, .20, .16, -.04), (108, .02, .12, .05), (-110, .02, .12, -.05), (74, .30, .14, .06)): fan(a, e, .11, .13, .24, up, sd, lay=.10, thick=.04, tone=.08)
        for a in (-30, 25, 160): fan(a, .95, .07, .16, .12, .16, .05, lay=.12, thick=.03, L=12)
    elif style == "crop":  # short sides, a long top swept up and over to one side
        for q, (a, e) in enumerate(((180, -.44), (148, -.38), (212, -.38), (120, -.14), (240, -.14), (98, .10), (262, .10))): fan(a, e, .36, .03, .02, 0, lay=.018 * (q % 2), thick=.04, crown=(180, 1.2))
        for q, (a, e, w, li, fl, up, sd) in enumerate(((84, .30, .22, .06, .04, .02, 0), (-84, .30, .22, .06, .06, .04, 0), (62, .36, .26, .10, .05, .01, .05), (-64, .36, .27, .10, .08, .03, -.06), (42, .43, .27, .13, .05, .02, -.06), (-46, .43, .28, .13, .08, .04, -.10), (22, .43, .28, .15, .06, .03, -.12), (-26, .43, .28, .15, .07, .04, -.14), (-2, .43, .29, .16, .06, .03, -.14))): fan(a, e, w, li, fl, up, sd, lay=.02 + .024 * (q // 2 % 2) + .010 * q, tone=.04 * (q % 2), crown=(170, 1.05))
        for a, e, up, sd in ((-72, .62, .16, -.06), (-36, .66, .18, -.10), (8, .66, .16, -.10)): fan(a, e, .10, .22, .14, up, sd, lay=.10, thick=.035, tone=.08, crown=(170, 1.05))
    else:  # short upright chunks in rows
        for e, k, w in ((.66, 9, .19), (.92, 8, .20), (1.16, 7, .21), (1.44, 4, .21)):
            for i in range(k): a = (-60 + 120 * i / (k - 1) + (7 if e == .92 else 0)) if e < 1.0 else 360 * i / k + 17; lock(a, a + U(-14, 14), e + U(.0, .10), w, .02, .04, e - .04, out=U(.15, .22), thick=.15, L=8, tone=U(-.05, .08))
        for i in range(8): a = 78 + 204 * i / 7; lock(a, a + U(-8, 8), .80, .20, .02, .05, .84, out=.13, thick=.12, L=8)
    me = bpy.data.meshes.new("thair"); me.from_pydata([tuple(v) for v in VS], [], FS); mt = cast.mat("thair_" + r.who, vcol=True, rough=.50); b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = .02; b.inputs["Specular IOR Level"].default_value = .30; tint(mt, .30, .7, None); me.materials.append(mt); me.polygons.foreach_set("use_smooth", SM); ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in CO for x in (*c, 1)])
    o = bpy.data.objects.new("thair", me); cast.sc.collection.objects.link(o); cast.hang(o, r.hairp, (0, 0, 4.97)); r.objs.append(o)
    r.hair.hide_render = r.hair.hide_viewport = True; r.hair in r.objs and r.objs.remove(r.hair); r.hair = o; finish(r)
_grade = cine_look.grade
def real_grade(im):  # photo light: open shadows, calm colour, a soft shoulder in the brights
    a = np.asarray(im, np.float32) / 255; l = (a @ np.array([.3, .59, .11], np.float32))[..., None]; a = l + (a - l) * .96; a = np.clip(a, 0, 1) ** .93; c = a * a * (3 - 2 * a); a = a * .58 + c * .42; k = np.clip(l * 1.5, 0, 1); a = a * (np.array([1.02, 1.0, .965], np.float32) * k + np.array([.98, 1.0, 1.05], np.float32) * (1 - k)) + .012; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def grade(im, mood="toon", seed=0):  # clean game light: deeper darks, warm brights, strong colour; no glow, no grain, no dark corners
    if mood == "real": return real_grade(im)
    if mood != "toon": return _grade(im, mood, seed)
    a = np.asarray(im, np.float32) / 255; l = (a @ np.array([.3, .59, .11], np.float32))[..., None]; a = np.clip(l + (a - l) * 1.10, 0, 1); a = np.clip((a - .035) / .93, 0, 1); c = a * a * (3 - 2 * a); a = a * .35 + c * .65; k = np.clip(l * 1.4, 0, 1); a = a * (np.array([1.04, 1.0, .94], np.float32) * k + np.array([.95, .98, 1.08], np.float32) * (1 - k)); return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
cine_look.grade = grade
def on(): cast.block_face = face; cast.panel = panel
