"""Small film kit on top of cast.py: fogged materials, a night town, woods, scissors, string, poses, camera, frame loop."""
import bpy, math, random, os, sys, time
from mathutils import Vector as V, Matrix, Euler, noise
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cast
from cast import lin, empty
sc = None; _M = {}; FOG = None; COL = {}
def init():
    global sc, FOG; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; cast.sc = sc
    g = bpy.data.node_groups.new("Fog", "ShaderNodeTree"); g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader"); n = g.nodes
    i, o, cd, mr, em, mx = n.new("NodeGroupInput"), n.new("NodeGroupOutput"), n.new("ShaderNodeCameraData"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeEmission"), n.new("ShaderNodeMixShader"); mr.name = "mr"; em.name = "em"
    g.links.new(cd.outputs["View Z Depth"], mr.inputs[0]); g.links.new(mr.outputs[0], mx.inputs[0]); g.links.new(i.outputs[0], mx.inputs[1]); g.links.new(em.outputs[0], mx.inputs[2]); g.links.new(mx.outputs[0], o.inputs[0]); FOG = g; return sc
def fogged(m):
    t = m.node_tree; o = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL"); l = o.inputs[0].links[0]; src = l.from_socket; g = t.nodes.new("ShaderNodeGroup"); g.node_tree = FOG; t.links.new(src, g.inputs[0]); t.links.new(g.outputs[0], o.inputs[0]); return m
def fog(col, a, b, k): FOG.nodes["em"].inputs[0].default_value = lin(col); r = FOG.nodes["mr"].inputs; r[1].default_value = a; r[2].default_value = b; r[3].default_value = 0; r[4].default_value = k
def M(col, rough=.85, var=.12, scale=1.2, emit=0, metal=0, fogon=True, kind=None, col2=None):
    """matte material with a soft painterly colour variation; kind: siding | brick | bark | tiles"""
    k = (col, rough, var, scale, emit, metal, fogon, kind, col2)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(col); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = .5 if metal else .25; c = lin(col); L = t.links.new; N = t.nodes.new
    if emit: b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    else:
        tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], nz.inputs[0]); r = N("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
        r.color_ramp.elements[0].color = tuple(x * (1 - var * 1.8) for x in c[:3]) + (1,); r.color_ramp.elements[1].color = lin(col2) if col2 else tuple(min(1, x * (1 + var * 1.6)) for x in c[:3]) + (1,); L(nz.outputs[0], r.inputs[0]); out = r.outputs[0]
        h = None
        if kind == "siding":
            w = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], w.inputs[0]); f = N("ShaderNodeMath"); f.operation = "MULTIPLY"; f.inputs[1].default_value = 1.7; L(w.outputs[2], f.inputs[0]); q = N("ShaderNodeMath"); q.operation = "FRACT"; L(f.outputs[0], q.inputs[0]); rr = N("ShaderNodeMapRange"); rr.inputs[1].default_value = .0; rr.inputs[2].default_value = .16; rr.inputs[3].default_value = .52; rr.inputs[4].default_value = 1; L(q.outputs[0], rr.inputs[0]); h = rr.outputs[0]
        elif kind in ("brick", "tiles"):
            br = N("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1; br.inputs["Brick Width"].default_value = 1.1 if kind == "brick" else 1.0; br.inputs["Row Height"].default_value = .42 if kind == "brick" else .7; br.inputs["Mortar Size"].default_value = .035; br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (.72, .72, .72, 1); br.inputs["Mortar"].default_value = (.35, .35, .35, 1)
            mp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], mp.inputs[0]); ad = N("ShaderNodeMath"); L(mp.outputs[0], ad.inputs[0]); L(mp.outputs[1], ad.inputs[1]); cb = N("ShaderNodeCombineXYZ"); L(ad.outputs[0], cb.inputs[0]); L(mp.outputs[2], cb.inputs[1]); L(cb.outputs[0], br.inputs[0]); h = br.outputs[0]
        elif kind == "bark":
            wv = N("ShaderNodeTexNoise"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 4, .5); L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], wv.inputs[0]); wv.inputs["Scale"].default_value = 1.6; wv.inputs["Detail"].default_value = 6; rr = N("ShaderNodeMapRange"); rr.inputs[1].default_value = .36; rr.inputs[2].default_value = .6; rr.inputs[3].default_value = .35; rr.inputs[4].default_value = 1.15; L(wv.outputs[0], rr.inputs[0]); h = rr.outputs[0]
        if h is not None: mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L(out, mu.inputs[6]); L(h, mu.inputs[7]); out = mu.outputs[2]
        L(out, b.inputs["Base Color"])
    if fogon: fogged(m)
    _M[k] = m; return m
def into(name):
    if name not in COL: c = bpy.data.collections.new(name); sc.collection.children.link(c); COL[name] = c
    return COL[name]
CUR = [None]
def link(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    into(CUR[0]).objects.link(o); return o
def box(c, s, m, rot=0, bevel=.05, parent=None):
    x, y, z = [q / 2 for q in s]; me = bpy.data.meshes.new("b"); me.from_pydata([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(m); o = bpy.data.objects.new("b", me); o.location = c; o.rotation_euler = rot if hasattr(rot, "__len__") else (0, 0, math.radians(rot)); sc.collection.objects.link(o); link(o)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = min(bevel, min(s) * .4); b.segments = 2
    if parent: o.parent = parent
    return o
def mesh(vs, fs, m, smooth=False, loc=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new("m"); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(m); o = bpy.data.objects.new("m", me); o.location = loc; sc.collection.objects.link(o); link(o)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if parent: o.parent = parent
    return o
def cyl(a, b, r0, r1, m, n=14, parent=None, wob=0, seg=1, seed=0):  # tapered tube a -> b
    a, b = V(a), V(b); d = (b - a).normalized(); s = d.orthogonal().normalized(); u = d.cross(s); vs = []
    for j in range(seg + 1):
        t = j / seg; c = a.lerp(b, t) + (s * noise.noise((t * 2.2, seed, 0)) + u * noise.noise((t * 2.2, seed, 9))) * wob
        for i in range(n): q = 2 * math.pi * i / n; r = (r0 + (r1 - r0) * t) * (1 + .1 * (wob > 0) * math.sin(q * 3 + t * 3)); vs.append(c + s * math.cos(q) * r + u * math.sin(q) * r)
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(seg) for i in range(n)] + [tuple(range(n))[::-1], tuple(seg * n + i for i in range(n))]; return mesh(vs, fs, m, True, parent=parent)
def prim(kind, a, b):  # a unit ball without bpy.ops (every operator call updates the whole scene: with thousands of objects that is minutes)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=a, radius=1) if kind == "ico" else bmesh.ops.create_uvsphere(bm, u_segments=a, v_segments=b, radius=1)
    me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("Icosphere" if kind == "ico" else "Sphere", me); bpy.context.scene.collection.objects.link(o); return o
def blob(c, r, m, seed=0, parent=None, amp=.28, sub=3):
    o = prim("ico", sub, 0); o.location = c; link(o); r = V(r) if hasattr(r, "__len__") else V((r,) * 3)
    for v in o.data.vertices: n = v.co.normalized(); v.co = V((n.x * r.x, n.y * r.y, n.z * r.z)) * (1 + amp * noise.noise(n * 2.3 + V((seed, 0, 0))) + amp * .5 * noise.noise(n * 6 + V((seed, 5, 0))))
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def inst(o, loc, rot=0, s=1): k = o.copy(); k.location = loc; k.rotation_euler = (0, 0, rot); k.scale = (s,) * 3 if not hasattr(s, "__len__") else s; sc.collection.objects.link(k); link(k); return k
def light(kind, loc, e, col, size=.5, tgt=None, shadow=True, spot=60):
    l = bpy.data.lights.new("l", kind); l.energy = e; l.color = lin(col)[:3]; l.use_shadow = shadow
    if kind == "AREA": l.size = size
    elif kind in ("POINT", "SPOT"): l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size = math.radians(spot); l.spot_blend = .8
    o = bpy.data.objects.new("l", l); o.location = loc; sc.collection.objects.link(o); link(o) if CUR[0] else None
    if tgt is not None: aim(o, loc, tgt)
    return o
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
def text(s, loc, size, m, rot=(90, 0, 0), ext=.06):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.extrude = ext; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(m); o = bpy.data.objects.new("t", c); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(o); return link(o)
# ---------------------------------------------------------------- town pieces
def wall(w, h, holes, m, P, t=.35, y=0):  # a wall in XZ with rectangular openings [(x0, z0, x1, z1)]
    xs = sorted({-w / 2, w / 2, *[a for q in holes for a in (q[0], q[2])]}); zs = sorted({0, h, *[a for q in holes for a in (q[1], q[3])]}); vs, fs = [], []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(q[0] < cx < q[2] and q[1] < cz < q[3] for q in holes): continue
            b = len(vs); x0, x1, z0, z1 = xs[i], xs[i + 1], zs[j], zs[j + 1]; vs += [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1), (x0, t, z0), (x1, t, z0), (x1, t, z1), (x0, t, z1)]; fs += [tuple(b + q for q in f) for f in [(0, 1, 2, 3), (5, 4, 7, 6), (4, 5, 1, 0), (3, 2, 6, 7), (4, 0, 3, 7), (1, 5, 6, 2)]]
    return mesh(vs, fs, m, loc=(0, y, 0), parent=P)
def frame(x0, z0, x1, z1, m, P, y=0, w=.22, bars=True, sill=True):
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for a in ((x0, cz, w, z1 - z0 + w), (x1, cz, w, z1 - z0 + w)): box((a[0], y - .04, a[1]), (a[2], .42, a[3]), m, parent=P)
    box((cx, y - .04, z1), (x1 - x0 + w * 2, .46, w), m, parent=P)
    if sill: box((cx, y - .16, z0), (x1 - x0 + w * 3, .7, w), m, parent=P)
    if bars: box((cx, y + .1, cz), (.1, .1, z1 - z0), m, parent=P); box((cx, y + .1, cz), (x1 - x0, .1, .1), m, parent=P)
def house(x, y, rot, wall_c, roof_c, trim="#e9e4d8", w=11, d=9, h=9.5, opens=(), lit=(0, 1, 1), seed=0, door_c="#7a2f2a", door=True, roof=True, number=None):
    P = empty("house", (x, y, 0)); link(P); P.rotation_euler = (0, 0, math.radians(rot)); r = random.Random(seed); W = M(wall_c, kind="siding"); T = M(trim, var=.05); f = -d / 2; dz = [] if not door else [(-1.45, 0, 1.45, 6.3)]
    holes = [q[:4] for q in opens]; wall(w, h, holes + ([(-1.45, 0, 1.45, 6.3)] if door == "open" else []), W, P, y=f); box((0, .35 / 2, h / 2), (w, d - .5, h), W, parent=P, bevel=0) if not opens and door != "open" else [box((s * (w / 2 - .15), 0, h / 2), (.3, d, h), W, parent=P, bevel=0) for s in (-1, 1)] + [box((0, d / 2, h / 2), (w, .3, h), M("#c9a877"), parent=P, bevel=0)]
    for s in (-1, 1): box((s * (w / 2), f, h / 2), (.42, .42, h), T, parent=P)
    if roof:
        ov = .8; rh = w * .42; x0 = w / 2 + ov; vs = [(-x0, f - ov, h - .1), (x0, f - ov, h - .1), (0, f - ov, h + rh), (-x0, -f + ov, h - .1), (x0, -f + ov, h - .1), (0, -f + ov, h + rh)]; o = mesh(vs, [(0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)], M(roof_c, kind="tiles"), parent=P); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .3
        mesh([(-w / 2, f, h), (w / 2, f, h), (0, f, h + w * .40)], [(0, 1, 2)], W, parent=P); box((w * .28, 1, h + rh * .72), (1.1, 1.1, 3.2), M("#8a4a3c", kind="brick"), parent=P)
        bpy.ops.mesh.primitive_cylinder_add(radius=.75, depth=.2, location=(0, f - .05, h + 1.7), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.parent = P; o.data.materials.append(M("#ffc46a", emit=1.3))
    if door:
        if door is True: box((0, f - .02, 3.1), (2.8, .2, 6.2), M(door_c, rough=.5), parent=P); [box((sx * .62, f - .14, z), (.95, .08, 2.1), M(door_c, rough=.5, var=.2), parent=P) for sx in (-1, 1) for z in (1.7, 4.4)]; box((1.05, f - .26, 3.0), (.2, .24, .2), M("#e0b04a", rough=.3, metal=.7), parent=P)
        frame(-1.5, 0, 1.5, 6.35, T, P, f, bars=False, sill=False); box((0, f - 1.2, .15), (4.4, 2.4, .3), M("#8d8a92"), parent=P)
        if number: text(number, (2.15, f - .12, 5.2), .9, M("#f0c860", rough=.4), (90, 0, 0)).parent = P
    for q in opens: frame(*q[:4], T, P, f, bars=len(q) < 5)
    if not opens:
        for i, (wx, wz) in enumerate([(-w * .33, 3.4), (w * .33, 3.4), (-w * .3, 7.4), (w * .3, 7.4)]):
            if h < 8 and wz > 6: continue
            on = r.random() < .62; frame(wx - .85, wz - 1.1, wx + .85, wz + 1.1, T, P, f); box((wx, f - .0, wz), (1.7, .06, 2.2), M("#ffcf7a", emit=1.5) if on else M("#26304f", rough=.2), parent=P, bevel=0)
            [box((wx + s * 1.3, f - .08, wz), (.55, .12, 2.4), M(door_c), parent=P) for s in (-1, 1)]
    for i in range(5): blob(((-1 if i % 2 else 1) * r.uniform(2.6, w / 2), f - r.uniform(.8, 1.4), .6), (r.uniform(.8, 1.2), .8, r.uniform(.7, 1.1)), M("#2f5a3c", var=.25), i + seed, P)
    return P
def lamp(x, y, rot=0, e=620):
    P = empty("lamp", (x, y, 0)); link(P); P.rotation_euler = (0, 0, math.radians(rot)); k = M("#23262f", rough=.45, metal=.4); cyl((0, 0, 0), (0, 0, .7), .3, .22, k, parent=P); cyl((0, 0, .6), (0, 0, 8.6), .12, .09, k, parent=P); cyl((0, 0, 8.5), (1.5, 0, 9.0), .08, .07, k, parent=P); box((1.7, 0, 8.95), (.95, .7, .2), k, parent=P); box((1.7, 0, 8.66), (.7, .5, .4), M("#ffd089", emit=7, fogon=False), parent=P, bevel=.1)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return light("SPOT", (x + 1.7 * c, y + 1.7 * s, 8.3), e * 6, "#ffbf74", .3, (x + 1.9 * c, y + 1.9 * s, 0), spot=128)
def tree(x, y, s=1, leaf="#2c5a44", seed=0, h=5):
    P = empty("tree", (x, y, 0)); link(P); P.scale = (s,) * 3; cyl((0, 0, -.2), (0, 0, h), .5, .3, M("#5a4334", kind="bark"), parent=P, wob=.5, seg=6, seed=seed); r = random.Random(seed)
    for i in range(6): a = i * 1.05 + r.random(); q = 1.5 if i else 0; blob((math.cos(a) * q, math.sin(a) * q, h + 1.0 + r.uniform(-.4, 1.3) + (1.2 if not i else 0)), r.uniform(1.5, 2.1), M(leaf, var=.3, scale=2), seed * 7 + i, P)
    return P
def cat(x, y, z, rot=0, P=None):  # the gray cat with the bandaid
    P = empty("cat", (x, y, z)); link(P); P.rotation_euler = (0, 0, math.radians(rot)); g, d, w = M("#8f939e"), M("#6c707b"), M("#eceef2"); box((0, .25, .42), (.62, 1.0, .6), g, bevel=.14, parent=P); box((0, -.42, .92), (.72, .6, .6), g, bevel=.13, parent=P); box((0, -.73, .8), (.3, .06, .2), w, bevel=.02, parent=P)
    for s in (-1, 1): mesh([(s * .32, -.5, 1.18), (s * .1, -.5, 1.18), (s * .24, -.45, 1.44), (s * .32, -.3, 1.18), (s * .1, -.3, 1.18)], [(0, 1, 2), (3, 2, 4), (0, 2, 3), (1, 4, 2)], d, parent=P); box((s * .17, -.73, .98), (.1, .04, .14), M("#14161c", rough=.2), bevel=.02, parent=P); box((s * .2, -.1, .12), (.17, .2, .3), g, parent=P); box((s * .2, .6, .12), (.17, .2, .3), g, parent=P)
    cyl((0, .7, .5), (.25, 1.1, 1.3), .09, .06, d, parent=P); box((.2, -.735, 1.12), (.26, .04, .1), M("#f0c49c"), (0, math.radians(24), 0), .02, P); return P
# ---------------------------------------------------------------- props
class Scissors:
    def __init__(s, name="scissors"):
        CUR[0] = name; s.P = empty(name); link(s.P); s.h = []; st = M("#c3cad8", rough=.24, metal=.75, var=.05); ed = M("#f4f8ff", rough=.12, metal=.6, var=.02, emit=0); hd = M("#7c1d22", rough=.4, var=.1); s.edge = ed
        for k in (1, -1):
            e = empty("half", (0, k * .07, 0), s.P); link(e); s.h.append(e); L = 4.1; n = 16; vs = []; fs = []
            for i in range(n + 1): t = i / n; z = -.35 + (L + .35) * t; w = .46 * (1 - t ** 2.4) + .02; bk = -k * w * .95; vs += [(k * .04, -.07 * (1 - t), z), (bk, 0, z), (k * .04, .07 * (1 - t), z)]
            for i in range(n): fs += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4), (3 * i + 2, 3 * i, 3 * i + 3, 3 * i + 5)]
            mesh(vs, fs, st, parent=e); vs = [(k * .05, 0, -.2 + (L + .15) * i / n) for i in range(n + 1)]; cyl((k * .05, 0, -.1), (k * .03, 0, L - .06), .045, .015, ed, 8, e)
            cyl((0, 0, .1), (k * .42, 0, -1.25), .2, .15, hd, parent=e); bpy.ops.mesh.primitive_torus_add(major_radius=.56, minor_radius=.135, major_segments=36, minor_segments=12, location=(k * .62, 0, -1.78), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.parent = e; o.scale = (1, 1.25, 1); o.data.materials.append(hd); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        bpy.ops.mesh.primitive_cylinder_add(radius=.17, depth=.36, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.parent = s.P; o.data.materials.append(M("#e6bd5a", rough=.3, metal=.8)); CUR[0] = None
    def at(s, loc, rot=(0, 0, 0), op=0, scale=1): s.P.location = loc; s.P.rotation_mode = "XYZ"; s.P.rotation_euler = [math.radians(a) for a in rot]; s.P.scale = (scale,) * 3; [setattr(e, "rotation_euler", (0, math.radians(-k * op), 0)) for e, k in zip(s.h, (1, -1))]
class String:
    def __init__(s, name="string", r=.036, n=64, col="#ff1a2a", es=2.6):
        CUR[0] = name; c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; sp = c.splines.new("POLY"); sp.points.add(n - 1); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(col); b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = es; c.materials.append(m); s.o = bpy.data.objects.new(name, c); sc.collection.objects.link(s.o); link(s.o); s.n = n; s.c = c; s.b = b; CUR[0] = None
    def path(s, pts, r=1.0):  # smooth curve through pts, evenly spread
        P = [V(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; q = []
        for i in range(1, len(P) - 2):
            for k in range(24): t = k / 24; a, b, c, d = P[i - 1:i + 3]; q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        q.append(P[-2]); D = [0]; [D.append(D[-1] + (q[i] - q[i - 1]).length) for i in range(1, len(q))]; X = np.linspace(0, D[-1], s.n); co = np.ones((s.n, 4), np.float32)
        for a in range(3): co[:, a] = np.interp(X, D, [p[a] for p in q])
        s.c.splines[0].points.foreach_set("co", co.ravel()); s.c.splines[0].points.foreach_set("radius", [r] * s.n); s.c.update_tag(); s.o.hide_render = False
    def tie(s, a, b, sag=.5, tug=0.0, t=0.0, r=1.0):  # a -> b, hanging; tug sends a travelling ripple
        a, b = V(a), V(b); s.path([a.lerp(b, k / 14) + V((0, 0, -sag * 4 * (k / 14) * (1 - k / 14) + tug * math.sin(k * 1.15 - t * 26) * math.sin(math.pi * k / 14)))for k in range(15)], r)
# ---------------------------------------------------------------- acting
def ez(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def back(t): t = max(0, min(1, t)); return 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2
def mixp(a, b, k):
    o = {}
    for q in cast.REST: x, y = a.get(q, cast.REST[q]), b.get(q, cast.REST[q]); o[q] = tuple(u + (v - u) * k for u, v in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * k
    return o
def keyed(keys, t, f=ez):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            k = f((t - t0) / (t1 - t0)); return mixp(a, b, k) if isinstance(a, dict) else tuple(x + (y - x) * k for x, y in zip(a, b)) if hasattr(a, "__len__") else a + (b - a) * k
    return keys[-1][1]
def walk(t, rate=1.9, amp=30, arms=26, lean=3, bob=.09, **k):
    w = t * rate * math.pi; s = math.sin(w); p = dict(lL=(amp * s, 0, 0), lR=(-amp * s, 0, 0), aL=(-arms * s, 6, 0), aR=(arms * s, 6, 0), lean=(lean, 0, 3 * s), dz=bob * abs(math.cos(w)) - bob * .4, head=(0, -2 * s, 0)); p.update(k); return p
def run(t, rate=3.0, **k): p = walk(t, rate, 54, 62, 13, .24, head=(-6, 0, 3 * math.sin(t * rate * math.pi))); p.update(k); return p
def alive(p, t, seed=0):  # breathing and tiny head drift so nobody freezes
    q = dict(cast.REST); q.update(p); b = math.sin(t * 2.3 + seed); q["lean"] = (q["lean"][0] + .7 * b, q["lean"][1], q["lean"][2] + .5 * math.sin(t * 1.3 + seed)); q["head"] = (q["head"][0] - .9 * b, q["head"][1] + 1.3 * math.sin(t * 1.1 + seed * 2), q["head"][2] + .8 * math.sin(t * .9 + seed)); q["aL"] = (q["aL"][0] + 1.2 * b, q["aL"][1] + .8 * b, q["aL"][2]); q["aR"] = (q["aR"][0] - 1.0 * b, q["aR"][1] + .8 * b, q["aR"][2]); return q
