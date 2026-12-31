"""THE TOON LOOK (owner, Dec 31: big cartoon faces that change on every line, smooth sculpted hair, bright film light). Drawn by us.
face(kind): white eyes with a black ring and small pupils, loud brows, mouths with teeth and tongue. '+t' = the talking twin of a face (swap the two on the words), '+l' / '+r' look aside, '+blink'.
hair(r, cols, style): one smooth shell shaped like a real haircut: swoop, fringe, quiff."""
import math, os
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import cast
K = (16, 11, 14); W = (252, 252, 250)
#            eye rx, ry, pupil, lid top, lid tilt, brow y, brow tilt, brow bend, mouth
E = dict(neutral=(.072, .078, .020, .28, 0, .315, .0, .012, "flat"), smile=(.084, .092, .021, 0, 0, .285, -.01, .03, "smile"), grin=(.092, .100, .019, 0, 0, .262, -.015, .034, "teeth"),
    happy=(.088, .096, .021, 0, 0, .262, -.01, .034, "open"), goofy=(.100, .108, .015, 0, 0, .25, -.02, .034, "goofy"), shout=(.104, .108, .014, .16, .05, .30, .055, -.01, "scream"),
    angry=(.086, .080, .017, .34, .075, .335, .06, -.008, "snarl"), annoyed=(.082, .070, .019, .46, .03, .345, .03, 0, "side"), scared=(.104, .118, .012, 0, 0, .245, -.05, .02, "wobble"),
    panic=(.112, .126, .011, 0, 0, .232, -.055, .02, "scream"), awe=(.100, .112, .018, 0, 0, .242, -.02, .034, "o"), confused=(.082, .090, .020, .1, 0, .28, 0, .02, "wonky"), sad=(.082, .086, .021, .2, -.06, .30, -.055, .008, "frown"), dead=(.078, .064, .017, .5, 0, .335, 0, 0, "flat"))
def _fat(m, r): return m.filter(ImageFilter.GaussianBlur(r * .8)).point(lambda v: 0 if v < 28 else 255 if v > 48 else (v - 28) * 12)  # a fast, smooth grow
def face(kind="neutral"):
    f = cast.tex("toon_" + kind.replace("+", "_"))
    if os.path.exists(f): return f
    base, *mods = kind.split("+"); base = base if base in E else dict(worried="scared", determined="angry", sly="annoyed").get(base, "neutral"); N = 1536; sk = cast.rgb(cast.LOOK["skin"])[:3]; im = Image.new("RGB", (N, N), sk); d = ImageDraw.Draw(im)
    rx, ry, pu, lid, tilt, by, bt, bb, mo = E[base]; tk = "t" in mods; ox = .026 if "r" in mods else -.026 if "l" in mods else 0; P = lambda q: [(x * N, y * N) for x, y in q]
    def line(q, w, taper=False):  # a brush line, thinner at its ends
        q = P(q); n = len(q)
        for i in range(n - 1):
            for j in range(5): u = (i + j / 5) / (n - 1); r = w * N / 2 * (.45 + .55 * math.sin(math.pi * u) if taper else 1); x = q[i][0] + (q[i + 1][0] - q[i][0]) * j / 5; y = q[i][1] + (q[i + 1][1] - q[i][1]) * j / 5; d.ellipse((x - r, y - r, x + r, y + r), fill=K)
    arc = lambda cx, cy, a, b, s, e, n=30: [(cx + a * math.cos(math.radians(s + (e - s) * i / n)), cy + b * math.sin(math.radians(s + (e - s) * i / n))) for i in range(n + 1)]
    for m in (-1, 1):
        x, y = .5 + m * .132, .455; one = 1 if base != "confused" or m > 0 else .82
        if "blink" in mods: line(arc(x, y, rx, .02, 10, 170), .017, True)
        else:
            a, b = rx * one, ry * one; eye = Image.new("L", (N, N), 0); q = ImageDraw.Draw(eye); q.ellipse((N * (x - a), N * (y - b), N * (x + a), N * (y + b)), fill=255)
            ly = y - b + 2 * b * lid; (lid or tilt) and q.polygon(P([(x - .2, 0), (x + .2, 0), (x + .2, ly - m * tilt * .2 / rx * .5), (x - .2, ly + m * tilt * .2 / rx * .5)]), fill=0)
            im.paste(K, None, _fat(eye, 13)); inn = Image.new("RGB", (N, N), W); e = ImageDraw.Draw(inn); px, py = x + ox - m * .012, y + b * (.12 + .5 * lid); e.ellipse((N * (px - pu), N * (py - pu * 1.15), N * (px + pu), N * (py + pu * 1.15)), fill=K); im.paste(inn, None, eye)
            if base in ("shout", "panic", "angry", "scared"): line(arc(x, y + .006, a + .024, b + .022, 40 if m > 0 else 100, 80 if m > 0 else 140, 10), .007, True)
        u = m * .085; line([(x - u, by + bt + .004), (x - u * .1, by - bb + bt * .25), (x + u * 1.05, by - bt * .7 + bb * .25)] if False else [(x - u + 2 * u * k / 14, by + bt * (1 - 2 * k / 14) - bb * math.sin(math.pi * k / 14) - (.05 if base == "confused" and m > 0 else 0)) for k in range(15)], .026, True)
    if base in ("angry", "shout"): [line([(.5 + m * .018, .335), (.5 + m * .012, .375)], .008, True) for m in (-1, 1)]
    def mouth(shape, teeth=0, low=0, tongue=True):  # shape: an outline; teeth from above / below; tongue
        ma = Image.new("L", (N, N), 0); ImageDraw.Draw(ma).polygon(P(shape), fill=255); ma = ma.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 127 else 0); ys = [y for _, y in shape]; y0, y1 = min(ys), max(ys); xs = [x for x, _ in shape]; x0, x1 = min(xs), max(xs); h = y1 - y0
        inn = Image.new("RGB", (N, N), (58, 10, 18)); e = ImageDraw.Draw(inn); tongue and e.ellipse((N * (.5 - (x1 - x0) * .30), N * (y1 - h * .34), N * (.5 + (x1 - x0) * .30), N * (y1 + h * .4)), fill=(226, 92, 104))
        top = ma.copy(); top = ImageChops.subtract(ma, ImageChops.offset(ma, 0, int(N * h * teeth))) if teeth else None; top and inn.paste(W, None, top); bot = ImageChops.subtract(ma, ImageChops.offset(ma, 0, -int(N * h * low))) if low else None; bot and inn.paste(W, None, bot)
        im.paste(K, None, _fat(ma, 12)); im.paste(inn, None, ma.filter(ImageFilter.GaussianBlur(1)))
    D = lambda w, y0, h, up=0.0: [(.5 - w, y0 + up), (.5 - w * .5, y0 + up * .2), (.5, y0), (.5 + w * .5, y0 + up * .2), (.5 + w, y0 + up)] + arc(.5, y0 + up, w, h, 8, 172)
    trap = lambda a, b, y0, y1: [(.5 - a, y0 + .02), (.5 - a * .6, y0), (.5 + a * .6, y0), (.5 + a, y0 + .02), (.5 + b, y1 - .012), (.5 + b * .7, y1), (.5 - b * .7, y1), (.5 - b, y1 - .012)]
    if mo == "scream": mouth(trap(.098, .135, .60, .85 if not tk else .75), .2, .14); [line([(.5 + m * .155, .62), (.5 + m * .178, .72)], .008, True) for m in (-1, 1)]
    elif mo == "snarl": mouth(trap(.10, .12, .64, .72 if not tk else .79), .42 if not tk else .24, .4 if not tk else .14, tk)
    elif mo in ("open", "goofy"): mouth(D(.112 if mo == "goofy" else .10, .605, .19 if not tk else .10), .26)
    elif mo == "teeth": mouth(D(.125, .62, .085 if not tk else .16), .5 if not tk else .28, 0, tk)
    elif mo == "o" or (tk and mo in ("wobble", "wonky", "flat", "frown", "side")): r = .05 if mo != "o" else .058 if not tk else .036; mouth(arc(.5 + (.03 if mo in ("wonky", "side") else 0), .69, r * 1.05, r * (1.3 if mo == "o" else 1.05), 0, 360), .24)
    elif mo == "smile": mouth(D(.09, .62, .11), .28) if tk else line(arc(.5, .60, .10, .075, 18, 162), .021, True)
    elif mo == "wobble": line([(.40 + .2 * i / 28, .68 + .015 * math.sin(i / 28 * math.pi * 5)) for i in range(29)], .019)
    elif mo == "wonky": line([(.42 + .17 * i / 14, .69 - .035 * (i / 14) ** 2) for i in range(15)], .02, True)
    elif mo == "side": line([(.45 + .14 * i / 14, .69 - .02 * math.sin(math.pi * i / 14)) for i in range(15)], .02, True)
    elif mo == "frown": line(arc(.5, .73, .08, .055, 200, 340), .02, True)
    else: line([(.43, .69), (.5, .688), (.57, .69)], .019, True)
    q = .82; im.crop((int(N * (.5 - q / 2)), int(N * (.56 - q / 2)), int(N * (.5 + q / 2)), int(N * (.56 + q / 2)))).resize((1024, 1024), Image.LANCZOS).save(f); return f  # everything on the face a fifth bigger
def _ip(x, pts):
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if a <= x <= b: u = (x - a) / (b - a); u = u * u * (3 - 2 * u); return p + (q - p) * u
    return pts[-1][1]
def hair(r, cols, style="swoop"):
    HC = cast.HC; n, m = 220, 54; VS, FS, CO = [], [], []; H = [V(cast.lin(c)[:3]) for c in cols]; g = lambda a, c, w: math.exp(-(((a - c + 180) % 360 - 180) / w) ** 2)
    for i in range(n):
        az = 360 * i / n; a = az if az < 180 else 360 - az; sg = 1 if az < 180 else -1; x = az if az < 180 else az - 360
        e0 = _ip(a, [(0, .56), (46, .52), (60, .30), (70, -.22), (84, -.24), (94, -.02), (112, -.36), (180, -.52)])  # the hairline: forehead, sideburns, over the ears, neck
        if style == "fringe" and a < 66: e0 = .40 - .17 * abs(math.sin(math.radians(x * 2.9 + 24))) ** .7 - .05 * (x > 0)
        if style == "swoop" and a < 62: e0 = .60 - .26 * _ip(x + 62, [(0, 0), (124, 1)])
        for j in range(m + 1):
            v = j / m; el = e0 + (math.pi / 2 - e0) * v; lip = min(1, (v / .12)) ** .5; th = .085 + .10 * v
            st = math.sin(math.radians(az * 9 + 60 * math.sin(v * 3))) * .5 + math.sin(math.radians(az * 17 + 140 * v)) * .3; fr = g(x, 0, 62)
            if style == "quiff": th += .04 + .40 * fr * math.exp(-((v - .42) / .30) ** 2) * (.72 + .28 * abs(math.sin(math.radians(x * 4.2 + 20)))) + .05 * v
            elif style == "swoop": th += .06 + .27 * g(x, 22, 60) * math.exp(-((v - .30) / .30) ** 2) + .07 * v; st = math.sin(math.radians(x * 7 + 260 * v)) * .8
            else: th += .15 + .08 * math.sin(math.radians(az * 5 + 200 * v)) * (1 - v) + .05 * math.sin(math.radians(az * 8 - 170 * v)) * (1 - v)
            th = th * lip + .026 * st * lip * (1 - v ** 4); p = HC + V((0, .015, .03)) + V(cast.sup(math.radians(az), el, .62, .80)) * (.985 + th); VS.append(p)
            li = max(0, min(1, .26 + .20 * st + .5 * math.exp(-((v - .46) / .10) ** 2) * (.55 + .45 * st) + .1 * v)); CO.append((*(H[0].lerp(H[1], li * 2) if li < .5 else H[1].lerp(H[2], li * 2 - 1)), 1))
    FS = [(i * (m + 1) + j, ((i + 1) % n) * (m + 1) + j, ((i + 1) % n) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    me = bpy.data.meshes.new("thair"); me.from_pydata([tuple(v) for v in VS], [], FS); mt = cast.mat("thair_" + r.who, vcol=True, rough=.34); mt.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .04; me.materials.append(mt); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in CO for x in c])
    o = bpy.data.objects.new("thair", me); cast.sc.collection.objects.link(o); cast.hang(o, r.hairp, (0, 0, 4.97)); r.objs.append(o)
    for q in (r.hair, r.cap): q.hide_render = q.hide_viewport = True; q in r.objs and r.objs.remove(q)
    r.hair = o
