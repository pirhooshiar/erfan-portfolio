"""THE CINE LOOK (owner, Dec 30: smooth chunky hair, big simple eyes, deep film colours, foamy water, cloth you can feel). A layer over any film: import it before the world is built.
hair: apply(r, cols, seed) = big smooth clumps; faces: replaces cast.block_face; cloth(): a soft weave; seamat(): dark water with white foam veins; grade(img, mood): the film colours, used on finished frames."""
import math, os, random
import bpy, numpy as np
from mathutils import Vector as V
from PIL import Image, ImageDraw, ImageFilter
import cast
# ---------------------------------------------------------------- faces: big solid oval eyes, thick simple mouths
def face(kind="smile"):
    f = cast.tex("cface_" + kind)
    if os.path.exists(f): return f
    base, _, mod = kind.partition("+"); N = 1536; sk = cast.rgb(cast.LOOK["skin"])[:3]; im = Image.new("RGB", (N, N), sk); d = ImageDraw.Draw(im); k = (14, 10, 12); P = lambda q: [(x * N, y * N) for x, y in q]
    def line(q, w): q = P(q); r = w * N / 2; d.line(q, fill=k, width=int(w * N), joint="curve"); [d.ellipse((x - r, y - r, x + r, y + r), fill=k) for x, y in q]
    arc = lambda cx, cy, rx, ry, a, b, n=24: [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    ox = {"l": -.02, "r": .02}.get(mod, 0); big = {"scared": 1.12, "awe": 1.15, "shout": 1.0}.get(base, 1)
    for m in (-1, 1):
        x = .5 + m * .15 + ox; y = .455
        if mod == "blink": line(arc(x, y - .01, .052, .03, 20, 160), .02)
        elif base in ("happy", "grin"): line(arc(x, y + .035, .058, .07, 200, 340), .024)
        else:
            rx, ry = .046 * big, .078 * big; d.ellipse((N * (x - rx), N * (y - ry), N * (x + rx), N * (y + ry)), fill=k); d.ellipse((N * (x + .004), N * (y - ry * .72), N * (x + .026), N * (y - ry * .72 + .03)), fill=(250, 250, 250))
            if base in ("determined", "sly"): d.polygon(P([(x - m * .09, y - .13), (x + m * .09, y - .13), (x + m * .09, y - .062), (x - m * .09, y - .012)]), fill=sk)
        a, b = {"smile": (0, 0), "worried": (-.045, .02), "sad": (-.05, .025), "scared": (-.06, .0), "awe": (-.05, -.03), "shout": (-.05, .01), "determined": (.045, -.02), "sly": (.045, -.03)}.get(base, (0, 0)); yb = .325 if base not in ("determined", "sly") else .36
        line([(.5 + m * .095, yb + a), (.5 + m * .15, yb - .012 + (a + b) / 2), (.5 + m * .205, yb + b)], .02)
        if mod == "tear": d.ellipse((N * (x - .02), N * .56, N * (x + .02), N * .615), fill=(120, 205, 255)); d.polygon(P([(x - .016, .575), (x, .525), (x + .016, .575)]), fill=(120, 205, 255))
    if base in ("smile", "sly"): line(arc(.5, .625, .085, .07, 15, 165), .022)
    elif base in ("happy", "grin", "shout"):
        w, h = (.1, .13) if base != "shout" else (.095, .17); y0 = .60; m = Image.new("L", (N, N), 0); q = ImageDraw.Draw(m)
        (q.chord((N * (.5 - w), N * (y0 - h), N * (.5 + w), N * (y0 + h)), 0, 180, fill=255) if base != "shout" else q.ellipse((N * (.5 - w), N * (y0 - .02), N * (.5 + w), N * (y0 + h)), fill=255)); mo = Image.new("RGB", (N, N), (92, 18, 26)); e = ImageDraw.Draw(mo); e.ellipse((N * .43, N * (y0 + h * .55), N * .57, N * (y0 + h * 1.4)), fill=(232, 88, 96)); e.rectangle((0, 0, N, N * (y0 + (.028 if base != "shout" else .012))), fill=(252, 250, 246)); im.paste(k, None, m.filter(ImageFilter.MaxFilter(25))); im.paste(mo, None, m)
    elif base in ("worried", "scared"): line([(.41 + .18 * i / 28, .665 + .016 * math.sin(i / 28 * math.pi * 5)) for i in range(29)], .02)
    elif base in ("sad", "cry"): line(arc(.5, .705, .075, .055, 200, 340), .022)
    elif base == "awe": d.ellipse((N * .468, N * .63, N * .532, N * .71), fill=(60, 14, 20), outline=k, width=14)
    else: line([(.44, .66), (.56, .66)], .02)
    if cast.LOOK.get("stubble"): d.line(P([(.3, .86), (.7, .86)]), fill=sk, width=1)
    im.resize((1024, 1024), Image.LANCZOS).save(f); return f
# ---------------------------------------------------------------- hair: about 60 big smooth clumps with pointed ends (one mesh, one soft sheen)
def hair(r, cols, seed=1, long=False, side=14):
    g = random.Random(seed); U = g.uniform; HC = cast.HC; VS, FS, CO = [], [], []; H = [V(cast.lin(c)[:3]) for c in cols]; P = lambda az, el, s: HC + V((0, .02, .04)) + V(cast.sup(math.radians(az), el, .7, .85)) * s
    def bez(p, n): m = len(p) - 1; return [sum((p[i] * (math.comb(m, i) * u ** i * (1 - u) ** (m - i)) for i in range(m + 1)), V()) for u in (k / n for k in range(n + 1))]
    def clump(pts, w, th, N=16, K=10, tone=0.0):
        q = bez(pts, N); b0 = len(VS); s0 = None
        for i, p in enumerate(q):
            u = i / N; t = (q[min(i + 1, N)] - q[max(i - 1, 0)]).normalized(); n = p - HC; n = (n - t * n.dot(t)).normalized(); s = t.cross(n).normalized(); s = s if s0 is None or s.dot(s0) > 0 else -s; s0 = s; n = s.cross(t).normalized(); n = n if n.dot(p - HC) > 0 else -n
            k = min(1, .55 + 1.6 * u) * (1 if u < .5 else math.cos((u - .5) / .5 * math.pi / 2) ** .72)
            for j in range(K): a = 2 * math.pi * j / K; c_, s_ = math.cos(a), math.sin(a); VS.append(p + s * (w * k * .5 * c_) + n * (th * k * (s_ if s_ > 0 else s_ * .4))); li = max(0, min(1, .30 + tone + .34 * math.exp(-((u - .42) / .17) ** 2) * max(0, s_) - .22 * (s_ < .1) + .10 * u)); CO.append((*(H[0].lerp(H[1], li * 2) if li < .5 else H[1].lerp(H[2], li * 2 - 1)), 1))
        FS.extend((b0 + i * K + j, b0 + i * K + (j + 1) % K, b0 + (i + 1) * K + (j + 1) % K, b0 + (i + 1) * K + j) for i in range(N) for j in range(K)); FS.append(tuple(b0 + N * K + j for j in range(K)))
    n, rows = 32, 12; b0 = len(VS); vs = [P(360 * i / n, -.5 + (math.pi / 2 + .5) * j / rows, 1.1) for j in range(rows + 1) for i in range(n)]; VS.extend(vs); CO.extend([(*(H[0] * .8), 1)] * len(vs)); FS.extend(f for f in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)) if not (sum(vs[q].y for q in f) / 4 < HC.y - .15 and sum(vs[q].z for q in f) / 4 < HC.z + .55))
    out = lambda p: V((p.x, p.y - HC.y, 0)).normalized(); top = lambda a, s=1.2: P(side + (a - side) * .2, 1.38, s)
    for ring, (e, L, w, m, fl) in enumerate(((-.42, 1.16, .50, 13, .10), (-.08, 1.25, .54, 13, .17), (.28, 1.33, .56, 11, .22))):  # back and sides, three layers
        for i in range(m):
            a = 74 + 212 * (i + U(.25, .75)) / m; p = P(a, e + U(-.16, .16), L * U(.98, 1.06)); o = out(p); sw = V((-o.y, o.x, 0)) * U(-.16, .16)
            tail = [p + o * fl * .5 + sw * .5 + V((0, 0, -.14)), p + o * fl * U(1.4, 2.8) + sw * 1.6 + V((0, 0, U(-.16, .14)))] if not long or ring > 1 else [V((p.x * 1.05, max(p.y, .45) + .1, 3.6)), V((p.x * 1.08 + sw.x, max(p.y, .45) + .16, 2.9 + .22 * ring + U(-.1, .1)))]
            clump([top(a, 1.12), P(a, 1.0, L + .14), P(a, e + .5, L + .1), p, *tail], w * U(.85, 1.15), .15, tone=U(-.05, .05))
    for d, a, e, w in ((-1, 84, -.34, .24), (1, 84, -.34, .24), (-1, 72, -.10, .30), (1, 72, -.10, .30)): clump([top(d * a), P(d * a * .8, .95, 1.42), P(d * a, .5, 1.32), P(d * a, e + .25, 1.24), P(d * (a + 3), e, 1.21)], w if not long else w * 1.2, .10)
    for a, e, w, t_ in ((-64, .02, .36, 0), (-47, .14, .48, .04), (-27, .26, .50, 0), (-6, .10, .44, .05), (9, .27, .40, 0), (30, .30, .50, .05), (46, .12, .46, 0), (64, .0, .36, 0)): clump([top(a, 1.16), P(side + (a - side) * .55, 1.12, 1.46), P(a, .72, 1.42), P(a, e + .24, 1.33), P(a + (16 if a > side else -15), e, 1.24)], w, .17, tone=t_)
    for a, s in ((14, .5), (-48, .3), (80, .45), (150, .5), (215, .4), (-110, .5), (-20, .25)): p = P(a, 1.2, 1.36); o = out(p); clump([P(a, 1.4, 1.2), p + V((0, 0, .04)), p + o * .22 + V((0, 0, .10)), p + o * .42 + V((0, 0, .02 + s * .3))], .34, .10, N=10)
    me = bpy.data.meshes.new("chair"); me.from_pydata([tuple(v) for v in VS], [], FS); m = cast.mat("chair_" + r.who, vcol=True, rough=.42); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .05; me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in CO for x in c])
    o = bpy.data.objects.new("chair", me); cast.sc.collection.objects.link(o); cast.hang(o, r.hairp, (0, 0, 4.97)); r.objs.append(o)
    for q in (r.hair, r.cap): q.hide_render = q.hide_viewport = True; q in r.objs and r.objs.remove(q)
    r.hair = o
# ---------------------------------------------------------------- cloth and water
def cloth(m):  # a soft weave and soft light falloff (no wrinkle or pocket lines)
    if not m or not m.use_nodes or m.get("cl") or "Principled BSDF" not in m.node_tree.nodes: return
    m["cl"] = 1; t = m.node_tree; b = t.nodes["Principled BSDF"]
    if b.inputs["Normal"].is_linked: return
    tc = t.nodes.new("ShaderNodeTexCoord"); hs = []
    for s_, k in ((95, .5), (2.2, 1.0)): n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s_; n.inputs["Detail"].default_value = 3; t.links.new(tc.outputs["Object"], n.inputs[0]); hs.append((n, k))
    b1 = t.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = .28; b1.inputs["Distance"].default_value = .02; b2 = t.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .22; b2.inputs["Distance"].default_value = .25
    t.links.new(hs[0][0].outputs[0], b1.inputs["Height"]); t.links.new(hs[1][0].outputs[0], b2.inputs["Height"]); t.links.new(b2.outputs[0], b1.inputs["Normal"]); t.links.new(b1.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = .85; b.inputs["Emission Strength"].default_value = min(.03, b.inputs["Emission Strength"].default_value)
def foamnet(t, src, sc_, lo, hi):  # white foam that runs in veins: two warped ridges, one big and one fine
    N, L = t.nodes.new, t.links.new; out = None
    for s_, w in ((1.0, 1.0), (2.7, .6)):
        n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s_ * sc_; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .62; n.inputs["Distortion"].default_value = 1.1; L(src, n.inputs[0]); a = N("ShaderNodeMath"); a.operation = "SUBTRACT"; L(n.outputs[0], a.inputs[0]); a.inputs[1].default_value = .5; b = N("ShaderNodeMath"); b.operation = "ABSOLUTE"; L(a.outputs[0], b.inputs[0]); r = N("ShaderNodeMapRange"); L(b.outputs[0], r.inputs[0]); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; r.inputs[3].default_value = w; r.inputs[4].default_value = 0
        if out is None: out = r.outputs[0]
        else: q = N("ShaderNodeMath"); q.operation = "MAXIMUM"; L(out, q.inputs[0]); L(r.outputs[0], q.inputs[1]); out = q.outputs[0]
    g = N("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = .42 * sc_; g.inputs["Detail"].default_value = 3; L(src, g.inputs[0]); r = N("ShaderNodeMapRange"); L(g.outputs[0], r.inputs[0]); r.inputs[1].default_value = .42; r.inputs[2].default_value = .64; q = N("ShaderNodeMath"); q.operation = "MULTIPLY"; L(out, q.inputs[0]); L(r.outputs[0], q.inputs[1]); return q.outputs[0]
def cloud(seed):  # a painted, misty cloud on a card: noise that fades to nothing toward the card's edge, lighter on top
    m = bpy.data.materials.new("cloud"); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; b = t.nodes["Principled BSDF"]; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); ob = N("ShaderNodeUVMap"); at = N("ShaderNodeAttribute"); at.attribute_name = "cp"; L(at.outputs["Vector"], sp.inputs[0])
    def mth(op, x, y=None):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((x, y)):
            if v is not None: (setattr(n.inputs[i], "default_value", v) if isinstance(v, (int, float)) else L(v, n.inputs[i]))
        return n.outputs[0]
    n = N("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["W"].default_value = seed * 3.7; n.inputs["Scale"].default_value = 2.1; n.inputs["Detail"].default_value = 7; n.inputs["Roughness"].default_value = .56; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.5, .8, 1); L(at.outputs["Vector"], mp.inputs[0]); L(mp.outputs[0], n.inputs[0])
    r2 = mth("ADD", mth("POWER", mth("ABSOLUTE", sp.outputs[0]), 2.0), mth("POWER", mth("ABSOLUTE", sp.outputs[1]), 2.0)); d = mth("SUBTRACT", mth("ADD", mth("MULTIPLY", mth("SUBTRACT", n.outputs[0], .5), 2.4), .62), r2); r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; L(d, r.inputs[0]); r.inputs[1].default_value = .06; r.inputs[2].default_value = .60; r.inputs[4].default_value = .72
    L(r.outputs[0], b.inputs["Alpha"]); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (.86, .9, .96, 1); L(mth("ADD", mth("MULTIPLY", sp.outputs[1], .22), .62), b.inputs["Emission Strength"]); b.inputs["Specular IOR Level"].default_value = 0; m.surface_render_method = "BLENDED"; return m
# ---------------------------------------------------------------- the film colours: shadows and lights each get their own tint, deep blacks, glow, dark corners, fine grain
GRADE = dict(storm=((8, 40, 44), (232, 246, 214), 1.0), dusk=((48, 10, 44), (255, 244, 230), .74), night=((8, 14, 58), (212, 230, 255), 1.0), day2=((4, 30, 66), (255, 250, 230), 1.06), gloom=((8, 38, 48), (246, 250, 240), .78), cabin=((30, 16, 28), (255, 240, 208), 1.0), cabinw=((44, 14, 20), (255, 244, 220), .82))
_V = {}
def grade(im, mood="storm", seed=0):
    sh, hi, sat = GRADE.get(mood, GRADE["storm"]); w, h = im.size; a = np.asarray(im, np.float32) / 255; l = a @ np.array([.3, .59, .11], np.float32); l = l[..., None]
    a = l + (a - l) * 1.18 * sat; c = np.clip(a, 0, 1); a = c * c * (3 - 2 * c) * .62 + c * .38; k = np.clip(l * 1.5, 0, 1); a = a * (.90 + .10 * k) + (1 - k) ** 2 * np.array(sh, np.float32) / 255 * .55; a *= 1 + (np.array(hi, np.float32) / 255 - 1) * k * .75
    g = Image.fromarray((np.clip(a - .62, 0, 1) * 255).astype(np.uint8)).resize((w // 8, h // 8)).filter(ImageFilter.GaussianBlur(w / 8 / 26)).resize((w, h), Image.BICUBIC); a += np.asarray(g, np.float32) / 255 * .75
    if (w, h) not in _V: y, x = np.mgrid[0:h, 0:w].astype(np.float32); _V[w, h] = (1 - .34 * np.clip((((x / w - .5) / .62) ** 2 + ((y / h - .5) / .66) ** 2) - .28, 0, 1))[..., None], np.random.default_rng(3).normal(0, .007, (h + 64, w + 64, 1)).astype(np.float32)
    v, n = _V[w, h]; i, j = (seed * 17) % 64, (seed * 29) % 64; return Image.fromarray((np.clip(a * v + n[i:i + h, j:j + w], 0, 1) * 255).astype(np.uint8))
