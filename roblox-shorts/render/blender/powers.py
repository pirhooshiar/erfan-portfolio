"""powers.py: powers you can SEE on a cast.py rig, and the hero suit that goes with each (Ranked Villain; any film with cast.py rigs can use it).

    import powers
    powers.dress(r, "water", repaint, cast, cape_mesh)   once, after cast.make(): paints the two-colour hero suit over the clothes (chest symbol, belt, gloves, boots), adds shoulder pads or a short cape
    powers.attach(r, "water")                            once: builds the effect pieces as children of the rig (they join r.objs, so r.show() shows and hides them with the character)
    powers.animate(r, t, level=1.0)                      every frame the rig is on screen (t = film clock, seconds): everything moves, always

kinds: water (ribbons of water circling the body, droplets, little splashes at the feet), fire (tall flames on both hands and both shoulders, sparks), ice (big cyan crystals floating round the body, cold
mist), electric (yellow bolts with an orange edge that jump round the arms and the body, a spark at each hand), leaf (circling leaves, pebbles), glue (off-white blobs and long strings that stretch from
the hands to the body: Dustin), smoke (purple smoke: level 0 = nothing, 1 = one tiny sad puff, ... 7 = a big swirling cloak of smoke with a cat in it: Milo).
Rules built in: chunky stylized game shapes (no realism); nothing passes in front of the face (in front of the body only below the chin; higher up only out to the sides or behind); nothing in the
column over the head where a rank badge floats; every power throws a glow of its own colour on the ground at the feet and lights the character a little with one small shadowless lamp; states that
change last at least 0.3 s (a bolt holds its place for 0.3 s and grows / shrinks inside that time; nothing blinks). Cheap: about 20 to 35 small meshes per character, moved by a few lines of maths per
frame; no particles, no simulation.
Character space (cast.py): feet at z 0, shoulders 4, chin 4.05, head centre 4.66, top of the hair about 5.5; the character faces -y; its own left is +x."""
import bpy, math, random
from mathutils import Vector as V, Euler, noise
from PIL import ImageDraw
VERSION = "p4"  # part of the repainted texture's file name: bump it when the suit painting changes
#            suit main, suit second, symbol / effect light, effect dark (its colour edge), ground glow
PAL = dict(water=("#1b78e2", "#0c3c98", "#7fe0ff", "#2a8cf0", "#2a9cff"), fire=("#e2331f", "#ffb41f", "#fff0a0", "#ff6a1a", "#ff7a1a"), ice=("#9fdcff", "#2f7fd0", "#ffffff", "#3fc8ff", "#4fd8ff"),
           electric=("#ffd21f", "#27283a", "#fff8b0", "#ff9a14", "#ffd81f"), leaf=("#3fae4a", "#7a4a22", "#c8f08a", "#2c8a3a", "#6fe04a"), glue=("#2e8b3c", "#175c2a", "#fff0b8", "#c8963c", "#ffe08a"),
           smoke=(None, None, "#b88cff", "#6a34c0", "#9a52ff"))
CAPE = dict(electric=1, water=1)  # these suits get a short cape; the others get shoulder pads
def _lin(h): h = h.lstrip("#"); return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]) + (1,)
def _rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
_M = {}
def mat(col, emit=0.0, rough=.5, alpha=1.0, cull=False):
    k = (col, emit, rough, alpha, cull)
    if k not in _M:
        m = bpy.data.materials.new("pw" + col); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = _lin(col); b.inputs["Roughness"].default_value = rough
        b.inputs["Emission Color"].default_value = _lin(col); b.inputs["Emission Strength"].default_value = emit; b.inputs["Alpha"].default_value = alpha; m.use_backface_culling = cull; _M[k] = m
    return _M[k]
def soft(inner, edge, emit=.6, fade=1.6, alpha=.95, rim=False, cull=True, ramp=None):
    """a material with soft edges: the colour runs from `inner` (where the surface faces the camera) to `edge` (where it turns away from it), and there it fades to clear, so a lump reads as smoke, mist or flame and not as a
    rock. rim=True is the other way round (ice: clear in the middle, bright and solid at the rim). ramp = colours from the bottom of the shape to its top (a flame: pale yellow, orange, red) in place of inner / edge"""
    k = ("soft", inner, edge, emit, fade, alpha, rim, cull, ramp)
    if k not in _M:
        m = bpy.data.materials.new("pws" + inner); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new; lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5
        pw = N("ShaderNodeMath"); pw.operation = "POWER"; L(lw.outputs["Facing"], pw.inputs[0]); pw.inputs[1].default_value = fade; al = N("ShaderNodeMath"); al.operation = "MULTIPLY_ADD"; L(pw.outputs[0], al.inputs[0]); al.inputs[1].default_value = (1 - alpha) if rim else -alpha; al.inputs[2].default_value = alpha
        if ramp:
            tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); cr = N("ShaderNodeValToRGB"); L(sp.outputs["Z"], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = ramp[0][0]; e[0].color = _lin(ramp[0][1]); e[1].position = ramp[-1][0]; e[1].color = _lin(ramp[-1][1])
            for p_, c_ in ramp[1:-1]: e.new(p_).color = _lin(c_)
            col = cr.outputs[0]
        else: mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(pw.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = _lin(inner); mx.inputs[7].default_value = _lin(edge); col = mx.outputs[2]
        L(col, b.inputs["Base Color"]); L(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Roughness"].default_value = .7; L(al.outputs[0], b.inputs["Alpha"]); m.use_backface_culling = cull
        for a_, v_ in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_transparency_overlap", False), ("show_transparent_back", False)):
            try: setattr(m, a_, v_)
            except Exception: pass
        _M[k] = m
    return _M[k]
def _inst(o0, m, parent=None, loc=(0, 0, 0)):  # one more object of a mesh that exists (many puffs, four meshes)
    o = bpy.data.objects.new(o0.name, o0.data.copy() if m is not o0.data.materials[0] else o0.data); bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_mode = "XYZ"; return o
def _obj(name, vs, fs, m, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_mode = "XYZ"; return o
def _soft(o): o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o  # round shading: smoke, flames, water, glue (crystals, bolts and leaves stay faceted)
def _edge(o, col, k=.06, emit=.8):  # a clear colour edge round a shape: the same shape a little bigger and inside out, so that only its far side is drawn (the cartoon outline of games)
    me = o.data; return _obj("edge", [v.co + v.normal * k for v in me.vertices], [tuple(reversed(p.vertices)) for p in me.polygons], mat(col, emit, .8, 1.0, True), o)
def _empty(name, parent=None, loc=(0, 0, 0)): e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc; e.rotation_mode = "XYZ"; return e
# ---------------------------------------------------------------- shapes
def _ico(r=1.0, sq=(1, 1, 1), seed=None, amp=.0):  # an icosahedron: a pebble, a spark
    p = (1 + 5 ** .5) / 2; vs = [V(v).normalized() for v in ((-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1))]
    fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    g = random.Random(seed); return [V((v.x * sq[0], v.y * sq[1], v.z * sq[2])) * r * (1 + (g.uniform(-amp, amp) if seed is not None else 0)) for v in vs], fs
def _puff(r=1.0, seed=0, sq=(1, 1, 1)):  # a lumpy ball (one subdivision of the icosahedron, pushed in and out): a droplet, a blob of glue, a lump of smoke
    vs, fs = _ico(1.0); vs = [v.copy() for v in vs]; mid = {}; out = []
    def m(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: vs.append(((vs[a] + vs[b]) / 2).normalized()); mid[k] = len(vs) - 1
        return mid[k]
    for a, b, c in fs: ab, bc, ca = m(a, b), m(b, c), m(c, a); out += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    return [V((v.x * sq[0], v.y * sq[1], v.z * sq[2])) * r * (1 + .22 * noise.noise(v * 1.7 + V((seed * 3.1, 0, 0)))) for v in vs], out
def _cloud(r=1.0, seed=0):  # three lumps in one mesh
    g = random.Random(seed * 17 + 3); vs, fs = [], []
    for k_, (q, off) in enumerate(((1.0, V((0, 0, 0))), (.72, V((g.uniform(.5, .8) * g.choice((-1, 1)), g.uniform(-.3, .3), g.uniform(-.1, .45)))), (.6, V((g.uniform(-.4, .4), g.uniform(-.3, .3), g.uniform(.5, .8)))))):
        v2, f2 = _puff(q * r, seed * 5 + k_); b = len(vs); vs += [v + off * r for v in v2]; fs += [tuple(i + b for i in f) for f in f2]
    return vs, fs
def _tear(r=.3, h=1.0, lean=.14, n=7, m=9, curl=.1):  # one tongue of flame: wide at the base, thin and curling over at the tip
    cx = lambda u: lean * h * u ** 2 + curl * h * math.sin(u * 4.4) * u; vs = [V((0, 0, -.05 * h))]
    for j in range(m): u = j / m; w = r * (1 - u) ** .72 * (.8 + .2 * math.sin(math.pi * min(1, u * 2.4))); vs += [V((cx(u) + w * math.cos(2 * math.pi * i / n), w * math.sin(2 * math.pi * i / n), h * u)) for i in range(n)]
    vs.append(V((cx(1), 0, h))); L = len(vs) - 1; R_ = lambda j, i: 1 + j * n + i % n
    return vs, [(0, R_(0, i + 1), R_(0, i)) for i in range(n)] + [(R_(j, i), R_(j, i + 1), R_(j + 1, i + 1), R_(j + 1, i)) for j in range(m - 1) for i in range(n)] + [(L, R_(m - 1, i), R_(m - 1, i + 1)) for i in range(n)]
FLAME = ((0, "#fff0a0"), (.14, "#ffcc2a"), (.38, "#ff8612"), (.68, "#f03c0c"), (1, "#c4140a"))
def _fire(parent, loc, s=1.0):  # one fire: a cluster of seven thin tongues of different heights (pale yellow at the foot, orange, red at the tip; soft edges), in a soft glow
    out = []; g = random.Random(int(loc[0] * 10) + 7); m = soft("#ffd23a", "#f2400e", 1.5, 3.4, .98, ramp=FLAME)
    for q, (r_, h_) in enumerate(((.34, 1.7), (.28, 1.35), (.26, 1.15), (.25, 1.0), (.23, .85), (.21, .72), (.2, .6))):
        a = q * 2.4 + g.uniform(-.3, .3); d = 0 if q == 0 else .27 + .04 * q; o = _soft(_obj("flame", *_tear(r_ * s, h_ * s, .1 + .05 * (q % 3), curl=(.07 + .03 * (q % 3)) * (1 if q % 2 else -1)), m, parent, tuple(V(loc) + V((d * math.cos(a), d * math.sin(a), 0)) * s)))
        o["a"] = a; o.rotation_euler.z = a; out.append(o)
    return out
def _crystal(r=.22, h=.9, n=6, top=.62):  # an ice crystal with some body: a six-sided column, a short point below and a long point above (top = how far up its shoulder is)
    ring = lambda q, z: [V((q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z)) for i in range(n)]; vs = [V((0, 0, 0))] + ring(r, h * (1 - top) * .6) + ring(r * .9, h * top) + [V((0, 0, h))]
    return vs, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i) for i in range(n)] + [(2 * n + 1, 1 + n + i, 1 + n + (i + 1) % n) for i in range(n)]
def _zig(length=1.3, seed=0, w=.12):  # a zigzag bar (square in section, pointed at both ends)
    g = random.Random(seed); n = 5; pts = [V((g.uniform(.3, .5) * (-1) ** i * (0 < i < n), g.uniform(-.12, .12) * (0 < i < n), length * i / n)) for i in range(n + 1)]; vs = []
    for i, p in enumerate(pts): k = w * (.15 if i in (0, n) else 1); vs += [p + V((k, 0, 0)), p + V((0, k, 0)), p + V((-k, 0, 0)), p + V((0, -k, 0))]
    return vs, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n) for j in range(4)] + [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
def _bolt(parent, length, seed):  # a bright yellow bolt with an orange edge
    o = _obj("bolt", *_zig(length, seed, .13), mat("#fff25a", 3.8), parent); _edge(o, "#ff7a10", .1, 2.4); return o
def _ribbon(R=1.55, z0=1.0, z1=3.3, turns=1.15, w=.34, n=40, ph=0.0):  # a band that winds up round the body (tapers at both ends, a wave in its edge)
    vs = []
    for i in range(n + 1): u = i / n; a = ph + 2 * math.pi * turns * u; k = w * math.sin(math.pi * u) ** .6 * (1 + .25 * math.sin(u * 19)); c = V((R * math.cos(a), R * math.sin(a), z0 + (z1 - z0) * u)); vs += [c - V((0, 0, k)), c + V((0, 0, k))]
    return vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
def _leaf(s=.34): return [V((0, 0, -s)), V((s * .5, .08, 0)), V((0, 0, s)), V((-s * .5, .08, 0))], [(0, 1, 2), (0, 2, 3)]
def _disc(col, parent):  # the glow on the ground: three flat rings, fainter outward
    out = []
    for k, (r0, r1, a) in enumerate(((0, 1.3, .78), (1.3, 2.0, .5), (2.0, 2.7, .24))):
        n = 28; vs = [V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0)) for r in (max(r0, .01), r1) for i in range(n)]; out.append(_obj("glow", vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat(col, .4, .9, a), parent, (0, 0, .035 + .004 * k)))
    return out
def _cat(m, me):  # a cat's head made of smoke: a lumpy ball, two ears, two bright eyes, a nose
    vs, fs = _puff(.62, 7); vs = [V((v.x * 1.12, v.y * .8, v.z * .92)) for v in vs]
    for sx in (-1, 1): b = len(vs); vs += [V((sx * .2, 0, .42)), V((sx * .62, 0, .4)), V((sx * .5, 0, 1.0)), V((sx * .4, .22, .45)), V((sx * .4, -.22, .45))]; fs += [(b, b + 4, b + 2), (b + 4, b + 1, b + 2), (b + 1, b + 3, b + 2), (b + 3, b, b + 2)]
    o = _obj("smokecat", vs, fs, m); ev, ef = _ico(.13, (1.3, .5, .75)); [_obj("cateye", ev, ef, me, o, (sx * .27, -.52, .1)) for sx in (-1, 1)]; nv, nf = _ico(.07, (1, .6, .8)); _obj("catnose", nv, nf, me, o, (0, -.6, -.1)); return o
STR_N, STR_K = 12, 6
def _string(m, me_, parent):  # a string of glue between two points (and its darker edge): the vertices are moved every frame (thick at the ends, thinner and sagging in the middle)
    vs = [V((0, 0, 0))] * ((STR_N + 1) * STR_K); fs = [(j * STR_K + i, j * STR_K + (i + 1) % STR_K, (j + 1) * STR_K + (i + 1) % STR_K, (j + 1) * STR_K + i) for j in range(STR_N) for i in range(STR_K)]
    return _soft(_obj("string", vs, fs, m, parent)), _obj("stringedge", vs, [f[::-1] for f in fs], me_, parent)
def _stretch(pair, a, b, sag=.3, r=.11):
    a, b = V(a), V(b)
    for o, r_ in zip(pair, (r, r + .05)):
        co = []
        for j in range(STR_N + 1):
            u = j / STR_N; c = a.lerp(b, u) - V((0, 0, sag * math.sin(math.pi * u))); w = r_ * (1 - .5 * math.sin(math.pi * u) ** .7)
            for i in range(STR_K): q = 2 * math.pi * i / STR_K; co += [c.x + w * math.cos(q), c.y + w * math.sin(q), c.z + w * math.sin(q) * .5]
        o.data.vertices.foreach_set("co", co); o.data.update()
# ---------------------------------------------------------------- the suit
def _symbol(d, kind, cx, cy, r, col, dark):
    P = lambda pts: [(cx + x * r, cy + y * r) for x, y in pts]
    if kind == "water": d.polygon(P([(0, -1.05), (.52, -.2), (.7, .3), (.5, .78), (0, 1.0), (-.5, .78), (-.7, .3), (-.52, -.2)]), fill=col); d.polygon(P([(-.34, .2), (-.2, .56), (.02, .7), (-.3, .62)]), fill=(255, 255, 255))
    elif kind == "fire": d.polygon(P([(0, -1.08), (.32, -.42), (.56, -.62), (.74, .2), (.5, .82), (0, 1.0), (-.5, .82), (-.74, .2), (-.5, -.3), (-.24, -.1)]), fill=col); d.polygon(P([(0, -.1), (.3, .36), (.2, .8), (-.2, .8), (-.3, .36)]), fill=dark)
    elif kind == "ice":
        for k in range(3): a = math.pi * k / 3; d.line(P([(-math.sin(a), -math.cos(a)), (math.sin(a), math.cos(a))]), fill=col, width=int(r * .2))
        d.regular_polygon((cx, cy, r * .36), 6, fill=col); d.regular_polygon((cx, cy, r * .17), 6, fill=dark)
    elif kind == "electric": d.polygon(P([(.2, -1.08), (-.62, .12), (-.08, .12), (-.3, 1.08), (.64, -.26), (.08, -.26), (.48, -1.08)]), fill=col)
    elif kind == "leaf": d.polygon(P([(0, -1.05), (.62, -.3), (.56, .42), (0, 1.0), (-.56, .42), (-.62, -.3)]), fill=col); d.line(P([(0, -.8), (0, 1.25)]), fill=dark, width=int(r * .12)); [d.line(P([(0, y), (sx * .34, y - .3)]), fill=dark, width=int(r * .09)) for y in (-.1, .4) for sx in (-1, 1)]
    elif kind == "glue": d.ellipse((cx - r * .8, cy - r * .7, cx + r * .8, cy + r * .5), fill=col); [d.rounded_rectangle((cx + x * r - r * w, cy, cx + x * r + r * w, cy + r * h), int(r * w), fill=col) for x, w, h in ((-.5, .17, .95), (0, .2, 1.3), (.48, .15, .75))]
def suit(kind):
    """the paint function for villain_world.repaint(): a bold two-colour hero suit with our own chest symbol, a belt, gloves and boots (flat colour: no lines)"""
    A, B, S = _rgb(PAL[kind][0]), _rgb(PAL[kind][1]), _rgb(PAL[kind][2]); dk = lambda c, k=.8: tuple(int(v * k) for v in c)
    def paint(im, part, side):
        W, H = im.size; d = ImageDraw.Draw(im); d.rectangle((0, 0, W, H), fill=A)
        if part == "torso":
            d.polygon([(0, 0), (W, 0), (W, .1 * H), (W * .5, .26 * H), (0, .1 * H)] if side in "fb" else [(0, 0), (W, 0), (W, .1 * H), (0, .1 * H)], fill=B)  # a yoke over the shoulders
            if side in "lr": d.rectangle((W * .3, .1 * H, W * .7, .8 * H), fill=B)  # a stripe down each flank
            d.rectangle((0, .8 * H, W, .9 * H), fill=B); d.rectangle((0, .9 * H, W, H), fill=dk(A))  # belt, trunks
            if side == "f":
                cx, cy, r = W * .5, H * .5, W * .15; d.ellipse((cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5), fill=B); d.ellipse((cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy + r * 1.3), fill=dk(B, .72) if kind != "electric" else (60, 60, 84))
                _symbol(d, kind, cx, cy, r, S, B); d.rounded_rectangle((W * .43, .785 * H, W * .57, .915 * H), int(W * .02), fill=S)  # the symbol in its ring; the buckle
        elif part == "arm": d.rectangle((0, 0, W, .16 * H), fill=B); d.rectangle((0, .62 * H, W, H), fill=B); d.rectangle((0, .58 * H, W, .64 * H), fill=S)  # shoulder, glove with a bright cuff
        else: d.rectangle((0, 0, W, .1 * H), fill=dk(A)); d.rectangle((0, .56 * H, W, H), fill=B); d.rectangle((0, .52 * H, W, .58 * H), fill=S); d.rectangle((0, .95 * H, W, H), fill=dk(B, .6))  # trunks, boot with a bright top, sole
        return im
    paint.__name__ = f"hero_{kind}_{VERSION}"; return paint
def dress(r, kind, repaint, cast, cape_mesh=None):
    """paint the suit on a finished rig and add the solid pieces. repaint, cape_mesh: villain_world's; cast: the cast module (for its box and hang helpers)"""
    A, B, S = PAL[kind][:3]; fn = suit(kind); repaint(r, fn, fn.__name__); mb = cast.mat("suit2", B, rough=.6, glow=.1); ms = cast.mat("suit3", S, rough=.4, glow=.3)
    for o in r.objs:
        if o.type == "MESH" and o.name.split(".")[0] == "arm" and len(o.material_slots) > 5: o.material_slots[5].material = mb; o.material_slots[4].material = mb  # the fist is a glove
        if o.type == "MESH" and o.name.split(".")[0] == "torso" and len(o.material_slots) > 4: o.material_slots[4].material = mb
        if o.type == "MESH" and o.name.split(".")[0] == "hood": o.material_slots[0].material = mb  # the collar ring
    if CAPE.get(kind) and cape_mesh: [cast.hang(o, r.body, (0, 0, 2)) for o in cape_mesh(B, .1, 1.7, .9, "herocape")]
    else:
        for sx, e in ((1, r.aL), (-1, r.aR)): cast.hang(cast.limbbox((sx * 1.6, 0, 3.98), (1.26, 1.26, .3), mb, bevel=.08), e, (sx * 1.5, 0, 3.8)); cast.hang(cast.limbbox((sx * 1.66, 0, 4.16), (.9, .9, .16), ms, bevel=.06), e, (sx * 1.5, 0, 3.8))
# ---------------------------------------------------------------- the effects
def attach(r, kind):
    """build the effect under the rig (once). The pieces join r.objs, so they show and hide with the character"""
    before = set(bpy.data.objects); L, D, G = PAL[kind][2], PAL[kind][3], PAL[kind][4]; E = _empty("aura", r.root); P = dict(kind=kind, E=E); g = random.Random(len(r.who) * 7 + len(kind)); P["seed"] = g.uniform(0, 50)
    lamp = bpy.data.lights.new("pwl", "POINT"); lamp.color = _lin(G)[:3]; lamp.energy = 150; lamp.shadow_soft_size = .6; lamp.use_shadow = False; lo = bpy.data.objects.new("pwl", lamp); bpy.context.scene.collection.objects.link(lo); lo.parent = E; lo.location = (0, -2.0, 1.6); P["lamp"] = lo
    P["glow"] = _empty("glow", E); _disc(G, P["glow"])
    hand = lambda e, sx: _empty("hand", e, (sx * .04, 0, -1.95))  # (in the arm's own space: the fist)
    if kind == "water":
        P["spin"] = _empty("spin", E); [_obj("ribbon", *_ribbon(1.55 + .14 * k, .8 + .5 * k, 3.5 - .3 * k, 1.1, .42 - .12 * k, ph=math.pi * k * .9), (mat(D, 1.6), mat(L, 2.0), mat("#1a5ad0", 1.3))[k], P["spin"]) for k in range(3)]
        P["drops"] = [_soft(_obj("drop", *_puff(.26, i, (.8, .8, 1.25)), mat(L, 2.0) if i % 2 else mat(D, 1.6), E)) for i in range(9)]; P["splash"] = [_soft(_obj("splash", *_puff(.17, i + 9, (.8, .8, 1.2)), mat(L, 2.0), E)) for i in range(7)]
    elif kind == "fire":
        P["hands"] = []
        for sx, e in ((1, r.aL), (-1, r.aR)): h = hand(e, sx); P["hands"].append((h, e, _fire(h, (0, 0, -.25), 1.45)))
        P["sh"] = [_fire(r.body, (sx * 1.72, .14, 2.2), 1.2) for sx in (-1, 1)]; P["sparks"] = [_obj("spark", *_ico(.11 + .03 * (i % 3)), mat(("#fff08a", "#ffb01a", "#ff7a14")[i % 3], 5.0), E) for i in range(16)]
    elif kind == "ice":
        mi = soft("#7fdcff", "#ffffff", 1.15, 1.25, .42, rim=True, cull=False); P["cr"] = [_obj("crystal", *_crystal(.2 + .045 * (i % 3), .78 + .16 * (i % 4), 6, .62), mi, E) for i in range(12)]; [_edge(o, ("#12a8f0", "#1a86e4")[i % 2], .035, 1.4) for i, o in enumerate(P["cr"])]
        P["mist"] = [_soft(_obj("mist", *_cloud(.62, i), soft("#f2fbff", "#a8e6ff", .8, 1.5, .62), E)) for i in range(9)]; P["snow"] = [_obj("snow", *_crystal(.1, .22, 4, .5), mat("#7fe0ff", 2.4), E) for i in range(8)]
    elif kind == "electric":
        P["bolts"] = [[_bolt(E, 2.3 + .5 * (v % 2), i * 9 + v) for v in range(3)] for i in range(7)]; P["arm"] = []; P["stars"] = []
        for sx, e in ((1, r.aL), (-1, r.aR)):
            P["arm"].append([_bolt(e, 1.9, 60 + v + 5 * (sx > 0)) for v in range(3)]); h = hand(e, sx); vs, fs = _ico(.3); vs = [v * (2.1 if i % 3 == 0 else .8) for i, v in enumerate(vs)]; st = _obj("star", vs, fs, mat("#fff25a", 3.6), h); _edge(st, "#ff7a10", .09, 2.4); P["stars"].append(st)  # (orange spikes between the yellow ones)
    elif kind == "leaf":
        P["leaves"] = [_obj("leaf", *_leaf(.42 + .07 * (i % 3)), mat((L, D, "#7fd05a")[i % 3], .7, .7), E) for i in range(11)]; P["rocks"] = [_obj("rock", *_ico(.22 + .05 * i, (1, .8, .75), i, .2), mat("#8a6a4a", .15, .9), E) for i in range(4)]
    elif kind == "glue":  # warm cream, shiny, with a caramel edge
        mg = mat("#ffe2a0", .1, .1); ED = "#c08a34"; ge = mat(ED, .25, .8, 1.0, True); P["blobs"] = [_soft(_obj("glue", *_puff(.36 + .09 * (i % 3), i), mg, E)) for i in range(6)]; [_edge(o, ED, .05, .25) for o in P["blobs"]]; P["drips"] = []; P["str"] = [_string(mg, ge, E) for i in range(7)]; P["arms"] = (r.aL, r.aR)
        for sx, e in ((1, r.aL), (-1, r.aR)):
            h = hand(e, sx); _edge(_soft(_obj("gluefist", *_puff(.5, 3 + sx), mg, h, (0, 0, .05))), ED, .05, .25)
            for q in range(3): d = _soft(_obj("drip", *_puff(.15, 5 + sx + q), mg, h, ((q - 1) * .26, 0, 0))); _edge(d, ED, .03, .25); P["drips"].append((d, e, q))
        [_edge(_soft(_obj("gluespot", *_puff(s_, k), mg, r.body, p)), ED, .04, .25) for k, (p, s_) in enumerate((((.72, -.5, 1.62), .26), ((-.5, -.52, .6), .3), ((-1.0, .1, 2.02), .24), ((.2, .5, 1.0), .3)))]
        P["pud"] = _soft(_obj("puddle", *_puff(1.0, 9), mg, E)); _soft(_obj("puddleedge", *_puff(1.0, 9), mat(ED, .1, .5), P["pud"], (0, 0, -.4))).scale = (1.12, 1.12, .8)
    elif kind == "smoke":  # many small soft puffs (four meshes, three materials: dark inside, a lighter edge that fades out), and a cat's face of the same smoke with two glowing eyes
        ms = [soft(a_, b_, e_, 1.5, .93) for a_, b_, e_ in (("#3a1790", "#9a6cf0", .42), ("#4a20aa", "#a87cf6", .5), ("#2c1272", "#8656e0", .38))]; base = [_soft(_obj("smoke", *_puff(1.0, i), ms[i % 3], E)) for i in range(4)]
        P["puffs"] = base + [_inst(base[i % 4], ms[i % 3], E) for i in range(4, 120)]; P["cat"] = _cat(soft("#3a1790", "#a070f0", .5, 3.0, .97, cull=False), mat("#ffe24a", 4.5)); _soft(P["cat"]); P["cat"].parent = E
    r.pw = P; r.objs += [o for o in bpy.data.objects if o not in before]; animate(r, 0.0); return r
def _up(o, e, body=None):  # keep a piece that hangs under an arm pivot upright (undo the arm's own turn)
    q = e.rotation_euler.to_quaternion()
    if body is not None: q = body.rotation_euler.to_quaternion() @ q
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q.inverted()
def _fist(r, e, sx):  # where a fist is, in the character's own space (the body's lean included)
    return V((0, 0, 2)) + r.body.rotation_euler.to_matrix() @ (V((sx * 1.5, 0, 1.8)) + e.rotation_euler.to_matrix() @ V((sx * .04, 0, -1.9)))
def animate(r, t, level=1.0, pop=9.0, cloak=False):
    """every frame. level: how strong (smoke: 0..7, the others 0..1); pop = seconds since the level last went up (it jumps and settles); cloak: the smoke wraps him (cape on)"""
    P = getattr(r, "pw", None)
    if not P: return
    k = P["kind"]; s0 = P["seed"]; n = lambda a, b=0.0: noise.noise(V((a, s0 + b, 0))); tau = 2 * math.pi; kick = 1 + .35 * math.exp(-pop * 6) * math.cos(pop * 20) if pop < 1.2 else 1.0; lv = max(0.0, min(7.0, level)) / 7 if k == "smoke" else level
    P["lamp"].data.energy = 150 * lv * (1 + .18 * n(t * 3, 5)); gs = (.25 + .75 * lv) * (1 + .07 * math.sin(t * 3.3 + s0)) * kick * (lv > 0); P["glow"].scale = (gs, gs, 1); P["glow"].rotation_euler.z = t * .6
    if k == "water":
        P["spin"].rotation_euler.z = -t * 2.7; P["spin"].location.z = .12 * math.sin(t * 2.1); P["spin"].scale = (1 + .05 * math.sin(t * 3.1),) * 2 + (1,)
        for i, o in enumerate(P["drops"]): f = (t * .42 + i / 9) % 1; a = t * 1.9 + i * tau / 9; R = 2.0 + .2 * math.sin(t * 2 + i); o.location = (R * math.cos(a), R * math.sin(a), .9 + 2.7 * f); o.scale = (math.sin(math.pi * f) ** .5 * (1 + .2 * math.sin(t * 9 + i)),) * 3
        for i, o in enumerate(P["splash"]): f = (t * 1.5 + i * .37) % 1; a = i * tau / 7 + int(t * 1.5 + i * .37) * 2.4; R = .9 + .9 * f; o.location = (R * math.cos(a), R * math.sin(a), .12 + .95 * 4 * f * (1 - f)); o.scale = (1 - .6 * f,) * 3
    elif k == "fire":
        def lick(fl, j):  # every tongue stretches, sways and twists on its own beat
            for q, o in enumerate(fl): w = 1 + .3 * n(t * (4.4 + q * .6), j * 7 + q * 3); o.scale = (1 / w ** .5, 1 / w ** .5, w); o.rotation_euler = (.22 * n(t * 3.6, j + q * 5 + 40), .22 * n(t * 4.1, j + q * 5 + 60), o["a"] + .7 * n(t * 2.2, j + q * 5 + 80))
        for j, (h, e, fl) in enumerate(P["hands"]): _up(h, e, r.body); lick(fl, j)
        for j, fl in enumerate(P["sh"]): lick(fl, 2 + j)
        for i, o in enumerate(P["sparks"]): f = (t * (.45 + .06 * (i % 5)) + i * .31) % 1; sx = 1 if i % 2 else -1; o.location = (sx * (1.5 + .9 * abs(n(t * .5, i)) + .5 * f) + .15 * math.sin(t * 6 + i), .2 + .5 * n(t * .7, i + 9), 1.2 + 5.2 * f); o.scale = ((1 - f) ** .6 * (1.2 + .4 * math.sin(t * 11 + i)),) * 3; o.rotation_euler = (t * 3 + i, t * 2, 0)
    elif k == "ice":
        for i, o in enumerate(P["cr"]):
            a = t * .9 + i * tau / 10; R = 2.0 + .2 * math.sin(t * 1.3 + i * 2); z = 1.3 + 1.1 * math.sin(i * 2.4) + .25 * math.sin(t * 1.7 + i * 1.3)
            if i >= 10: sx = 1 if i % 2 else -1; o.location = (sx * (2.25 + .1 * math.sin(t * 1.2 + i)), .4, 3.9 + .3 * math.sin(t * 1.5 + i))  # two hover over the shoulders, out to the sides
            else: o.location = (R * math.cos(a), R * math.sin(a), z)
            o.rotation_euler = (.35 * math.sin(t * 1.1 + i), .35 * math.cos(t * .9 + i), t * 1.6 + i)
        for i, o in enumerate(P["mist"]): f = (t * .3 + i / 9) % 1; a = i * tau / 9 + .4 * math.sin(t * .5 + i); R = .7 + 2.0 * f; q = math.sin(math.pi * f) ** .5; o.location = (R * math.cos(a), R * math.sin(a), .32); o.scale = (1.2 * q, 1.2 * q, .5 * q); o.rotation_euler.z = t * .4 + i
        for i, o in enumerate(P["snow"]): f = (t * .4 + i * .23) % 1; sx = 1 if i % 2 else -1; o.location = (sx * (1.6 + .6 * n(t * .5, i)), .3 * n(t * .6, i + 5), 5.4 - 4.0 * f); o.rotation_euler = (t * 2 + i, t * 1.4, 0); o.scale = (math.sin(math.pi * f) ** .5,) * 3
    elif k == "electric":
        for i, vs_ in enumerate(P["bolts"]):
            c = t / .3 + i * .29; st = int(c); u = c - st; g = random.Random(st * 31 + i * 7 + int(s0)); pick = g.randrange(3); side = g.choice((-1, 1)); a = g.uniform(-.5, .5) + (0 if side > 0 else math.pi); R = g.uniform(1.7, 2.2); z = g.uniform(.2, 3.0); grow = math.sin(math.pi * u) ** .45
            for v, o in enumerate(vs_): o.scale = ((grow if v == pick else 0.0),) * 3; o.location = (R * math.cos(a), .25 + R * .45 * math.sin(a * 2 + i), z); o.rotation_euler = (g.uniform(-.7, .7), g.uniform(-.7, .7), g.uniform(0, 6))
        for j, vs_ in enumerate(P["arm"]):  # one bolt runs down each arm: every 0.3 s it jumps to another side of the arm
            c = t / .3 + .5 * j; st = int(c); u = c - st; g = random.Random(st * 17 + j * 3 + int(s0)); pick = g.randrange(3); q = g.uniform(0, tau); grow = .55 + .45 * math.sin(math.pi * u) ** .45
            for v, o in enumerate(vs_): o.scale = ((grow if v == pick else 0.0),) * 3; o.location = (.74 * math.cos(q), .74 * math.sin(q), -2.0); o.rotation_euler = (0, 0, q)
        for j, o in enumerate(P["stars"]): o.rotation_euler = (t * 5 + j, t * 3.7, t * 4.4); o.scale = (1.1 + .35 * n(t * 6, j * 5),) * 3
    elif k == "leaf":
        for i, o in enumerate(P["leaves"]): a = t * 1.5 + i * tau / 11; R = 1.9 + .2 * math.sin(t * 1.1 + i * 1.7); o.location = (R * math.cos(a), R * math.sin(a), 2.0 + .75 * math.sin(a + .6) + .5 * math.sin(i * 2.2) - .25); o.rotation_euler = (t * 2.4 + i, .6 * math.sin(t * 1.9 + i), a + 1.2)
        for i, o in enumerate(P["rocks"]): a = -t * 1.1 + i * tau / 4; o.location = (1.5 * math.cos(a), 1.5 * math.sin(a), .6 + .22 * math.sin(t * 2.3 + i * 2)); o.rotation_euler = (t * 1.2 + i, t * .9, 0)
    elif k == "glue":
        for i, o in enumerate(P["blobs"]): a = t * .7 + i * tau / 6; R = 1.75 + .25 * math.sin(t * 1.3 + i * 2.1); w = 1 + .35 * math.sin(t * 3.1 + i * 1.9); o.location = (R * math.cos(a), R * math.sin(a), .5 + .5 * i + .3 * math.sin(t * 1.6 + i)); o.scale = (1 / w ** .5, 1 / w ** .5, w); o.rotation_euler.z = a
        for j, (o, e, q_) in enumerate(P["drips"]): _up(o.parent, e, r.body); f = (t * (.5 + .08 * q_) + j * .37) % 1; ln = .3 + 2.3 * f ** 1.5 if f < .82 else .3 + 2.3 * .82 ** 1.5 * (1 - (f - .82) / .18); o.scale = (1.15 - .5 * f, 1.15 - .5 * f, ln * 3.2); o.location = (0, 0, -.2 - ln * .45)  # it stretches down slowly, then snaps back
        hl, hr = _fist(r, r.aL, 1), _fist(r, r.aR, -1); wob = lambda i: .22 + .1 * math.sin(t * 2.6 + i * 1.7)  # long strings: each hand to its hip and to the chest, and one from hand to hand; they sag and wobble
        for i, (a_, b_) in enumerate(((hl, (.8, -.5, 2.3)), (hr, (-.8, -.5, 2.3)), (hl, (.3, -.52, 3.3)), (hr, (-.3, -.52, 3.3)), (hl, hr if max(hl.z, hr.z) < 3.5 else hl), (hl, (1.25, -.1, .1)), (hr, (-1.25, -.1, .1)))): _stretch(P["str"][i], a_, b_, (wob(i) * (2.2 if i == 4 else 1)) if i < 5 else -.25 - .1 * math.sin(t * 2.1 + i), .2 if i < 4 else .17 if i == 4 else .09)
        P["pud"].location = (0, .1, .07); w = 1 + .08 * math.sin(t * 2.2); P["pud"].scale = (1.6 * w, 1.35 / w, .09)
    elif k == "smoke":
        lv = max(0.0, min(7.0, level)); N = len(P["puffs"]); full = cloak and lv >= 6.5; show = 0 if lv <= 0 else 1 if lv < 1.5 else N if full else min(N, int(8 + (lv - 2) * 13)); top = .5 + .5 * lv  # 1 puff, then 8, 21, 34, 47, 60, 73; all 120 for the cloak
        th = math.atan2(2.5, 3.0)
        for i, o in enumerate(P["puffs"]):
            if i >= show: o.scale = (0, 0, 0); continue
            g = random.Random(i * 13 + 5); q = g.uniform(.65, 1.45); jr, jz = g.uniform(-.28, .28), g.uniform(-.22, .22); o.rotation_euler = (.3 * math.sin(t * .7 + i), .3 * math.cos(t * .6 + i), t * (.9 if i % 2 else -1.1) + i)
            if lv < 1.5: f = (t / 2.4) % 1; o.location = (1.45 + .1 * math.sin(t * 2.2), .4, 4.25 + .4 * f); o.scale = (.2 * kick * (.6 + .4 * math.sin(math.pi * f) ** .5),) * 3; continue  # one tiny sad puff by his shoulder: it sighs up and comes back
            u = (i / show + t * .12) % 1  # every puff travels the same road: a spiral that starts at his feet and winds up round him ...
            if full and u > .6:  # ... and streams off both shoulders in long streaks, up, out and back, like a cloak in the wind
                w = (u - .6) / .4; sx = 1 if i % 2 else -1; k_ = kick * q * (.3 - .16 * w) * math.sin(math.pi / 2 * min(1, (1 - w) * 3 + .04)) ** .5
                o.location = (sx * (1.45 + 3.0 * w + .2 * math.sin(t * 1.7 + i)), .7 + 1.8 * w, 3.85 + 2.5 * w ** .9 + .22 * math.sin(t * 1.3 + i * .7)); o.rotation_euler = (0, -sx * th, 0); o.scale = (1.9 * k_, .85 * k_, .85 * k_); continue
            w = u / .6 if full else u; a = (i % 2) * math.pi + tau * 1.5 * w - t * .5; R = 1.3 + .45 * w + .1 * math.sin(t * 1.5 + i) + jr; z = max(.15, .2 + (3.6 if full else top) * w + jz); x, y = R * math.cos(a), R * math.sin(a)
            if z > 2.0 and y < .35: y = .35 + (.35 - y) * .4  # (his chest and face stay clear: above the belt the spiral folds round behind him)
            o.location = (x, y, z); o.scale = (kick * q * (.2 + .03 * lv ** .5) * math.sin(math.pi / 2 * min(1, w * 6 + .05)) ** .5 * (1 if full else math.sin(math.pi / 2 * min(1, (1 - w) * 4 + .05)) ** .5),) * 3
        c = P["cat"]; on = 1.0 if full else 0.0; c.scale = (on * 1.8 * kick * (1 + .05 * math.sin(t * 2.3)),) * 3; c.location = (-2.9 + .15 * math.sin(t * 1.1), 1.2, 6.1 + .22 * math.sin(t * 1.7)); c.rotation_euler = (0, .1 * math.sin(t * 1.3), .22 + .1 * math.sin(t * .9))
