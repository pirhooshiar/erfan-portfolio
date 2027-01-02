"""The Cashier: our own realistic monster (model in MON_BLEND, kept out of the repo) with a skeleton, real teeth and wet skin. He faces -y, 10 units tall. X["mon"] = Monster"""
import bpy, math, os, random
import numpy as np
from mathutils import Vector as V, Matrix, Euler
import film as F, villain_world as VW
BONES = [("hips", None, (0, .12, 4.5), (0, .12, 5.5)), ("spine", "hips", (0, .12, 5.5), (0, .18, 6.7)), ("chest", "spine", (0, .18, 6.7), (0, .30, 8.1)), ("neck", "chest", (0, .24, 8.25), (0, -.02, 8.9)), ("head", "neck", (0, -.02, 8.95), (0, -.15, 9.95))]
ARM = [("clav", "chest", (.25, .25, 8.15), (1.0, .42, 8.10)), ("arm", "clav", (1.05, .42, 8.05), (1.66, .62, 6.45)), ("fore", "arm", (1.66, .62, 6.45), (2.60, -.16, 5.22)), ("hand", "fore", (2.60, -.16, 5.22), (2.88, -.48, 4.72))]
FIN = [("th", (2.45, -.55, 4.95), (2.42, -.92, 4.62), (2.42, -.97, 4.28)), ("f1", (3.02, -.70, 4.68), (3.25, -.82, 4.42), (3.30, -.87, 3.82)), ("f2", (2.96, -.50, 4.62), (3.10, -.54, 4.30), (2.98, -.55, 3.78)), ("f3", (2.90, -.32, 4.58), (3.02, -.30, 4.26), (2.79, -.27, 3.91)), ("f4", (2.86, -.13, 4.52), (2.92, -.10, 4.32), (2.72, -.06, 4.11))]
LEG = [("leg", "hips", (.55, .08, 4.4), (.60, .05, 3.0)), ("shin", "leg", (.60, .05, 3.0), (.70, .48, .55)), ("foot", "shin", (.70, .48, .55), (.80, -.60, .12))]
def bones():
    B = list(BONES)
    for s, m in (("L", 1), ("R", -1)):  # L = the +x hand (his left)
        q = lambda p: (p[0] * m, p[1], p[2]); B += [(n + s, (p + s) if p not in ("chest", "hips") else p, q(a), q(b)) for n, p, a, b in ARM + LEG]
        for n, a, b, c in FIN: B += [(n + "a" + s, "hand" + s, q(a), q(b)), (n + "b" + s, n + "a" + s, q(b), q(c))]
    return B
ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def tooth(w, h, d):  # one long tooth, root at z 0, pointing down
    vs, fs = [], []; n = 10; pr = [(0, .9), (-.25, 1.0), (-.6, .98), (-.85, .80), (-1.0, .45)]
    for z, r in pr: vs += [(w / 2 * r * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), d / 2 * r * math.sin(a), z * h) for a in [2 * math.pi * k / n for k in range(n)]]
    for j in range(len(pr) - 1): fs += [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for k in range(n)]
    return vs, fs + [tuple(range(len(vs) - n, len(vs)))]
def material(m):
    t = m.node_tree; b = t.nodes["Principled BSDF"]; [t.links.remove(l) for l in list(b.inputs["Metallic"].links)]; b.inputs["Metallic"].default_value = 0
    i = b.inputs["Base Color"]; src = i.links[0].from_socket; h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 1.25; h.inputs["Value"].default_value = .80; t.links.new(src, h.inputs["Color"]); t.links.new(h.outputs[0], i)
    r = b.inputs["Roughness"]; l = r.links[0].from_socket if r.links else None
    if l: k = t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; t.links.new(l, k.inputs[0]); k.inputs[1].default_value = .55; k.inputs[2].default_value = .08; t.links.new(k.outputs[0], r)
    b.inputs["Specular IOR Level"].default_value = .7; b.inputs["Coat Weight"].default_value = .45; b.inputs["Coat Roughness"].default_value = .12; b.inputs["Subsurface Weight"].default_value = .18; b.inputs["Subsurface Radius"].default_value = (.30, .10, .07); b.inputs["Subsurface Scale"].default_value = .5
def prepare(path, out):  # once: bones, weights, teeth -> a ready file
    bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.context.scene; o = bpy.data.objects["cashier"]; a = bpy.data.armatures.new("monrig"); A = bpy.data.objects.new("monrig", a); sc.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT")
    for n, p, h, t in bones(): e = a.edit_bones.new(n); e.head, e.tail = h, t; e.parent = a.edit_bones.get(p) if p else None; e.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT"); px = o.copy(); px.data = o.data.copy(); sc.collection.objects.link(px); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = px; px.select_set(True); m = px.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .055; bpy.ops.object.modifier_apply(modifier="r"); m = px.modifiers.new("d", "DECIMATE"); m.ratio = min(1, 40000 / len(px.data.polygons)); bpy.ops.object.modifier_apply(modifier="d")
    A.select_set(True); bpy.context.view_layer.objects.active = A; bpy.ops.object.parent_set(type="ARMATURE_AUTO"); W = np.zeros((len(px.data.vertices), len(a.bones)), np.float32); names = [b.name for b in a.bones]; gi = {g.index: names.index(g.name) for g in px.vertex_groups if g.name in names}
    for v in px.data.vertices:
        for g in v.groups: W[v.index, gi[g.group]] = g.weight
    print("unweighted", int((W.sum(1) < .01).sum()), "of", len(W))
    from mathutils.kdtree import KDTree
    k = KDTree(len(px.data.vertices)); [k.insert(v.co, v.index) for v in px.data.vertices]; k.balance(); N = len(o.data.vertices); P = np.empty(N * 3, np.float32); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); Q = np.zeros((N, len(names)), np.float32)
    for i in range(N):
        z = k.find_n(P[i], 5); d = np.array([1 / (q[2] + .004) ** 2 for q in z]); Q[i] = (W[[q[1] for q in z]] * d[:, None]).sum(0) / d.sum()
    # the jaw: everything under the line of the mouth, soft towards the ears and the throat
    y, z = P[:, 1], P[:, 2]; hd = names.index("head"); ln = 8.965 + (y + .58) * .42; jw = ss(.0, .06, ln - z) * ss(.10, -.38, y) * ss(8.25, 8.50, z) * (np.abs(P[:, 0]) < .5); jw = np.where(y > -.56, ss(-.04, .34, ln - z) * ss(.05, -.45, y) * ss(8.25, 8.50, z) * (np.abs(P[:, 0]) < .5), jw)
    top = (z > 8.9) & (np.abs(P[:, 0]) < .62); Q[top] = 0; Q[top, hd] = 1  # the head is one hard piece
    nk = (z > 8.45) & (z <= 8.9) & (np.abs(P[:, 0]) < .5) & (y < -.25); Q[nk] = 0; Q[nk, hd] = 1
    Q /= np.maximum(Q.sum(1, keepdims=True), 1e-6); Q *= (1 - jw)[:, None]; [o.vertex_groups.remove(g) for g in list(o.vertex_groups)]
    bpy.data.objects.remove(px)
    for j, n in enumerate(names):
        g = o.vertex_groups.new(name=n); w = Q[:, j]; ix = np.nonzero(w > .01)[0]; q = np.round(w[ix], 2)
        for u in np.unique(q): g.add(ix[q == u].tolist(), float(u), "REPLACE")
    g = o.vertex_groups.new(name="jaw"); ix = np.nonzero(jw > .01)[0]; q = np.round(jw[ix], 2); [g.add(ix[q == u].tolist(), float(u), "REPLACE") for u in np.unique(q)]
    bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT"); e = a.edit_bones.new("jaw"); e.head, e.tail, e.parent = (0, -.15, 8.95), (0, -.68, 8.56), a.edit_bones["head"]; bpy.ops.object.mode_set(mode="OBJECT")
    o.parent = A; o.modifiers.new("arm", "ARMATURE").object = A; material(o.data.materials[0])
    # teeth: two full rows, a little uneven, long
    r = random.Random(5); tm = bpy.data.materials.new("monteeth"); tm.use_nodes = True; b = tm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.56, .47, .30, 1); b.inputs["Roughness"].default_value = .14; b.inputs["Coat Weight"].default_value = .8; gm = bpy.data.materials.new("mongum"); gm.use_nodes = True; b = gm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.05, .012, .014, 1); b.inputs["Roughness"].default_value = .15
    for nm, bone, up, a_, yf, z0, z1, n, h in (("tup", "head", 1, .305, -.845, 8.925, 9.01, 18, .125), ("tlo", "jaw", -1, .270, -.745, 8.715, 8.90, 16, .11)):
        vs, fs = [], []
        for i in range(n):
            u = -1 + 2 * (i + .5) / n; th = u * math.pi * .47; x, y_ = a_ * math.sin(th), -.42 + (yf + .42) * math.cos(th); zz = z0 + (z1 - z0) * abs(u) ** 2.2; w = .062 * r.uniform(.9, 1.1); hh = h * r.uniform(.82, 1.15) * (1 - .35 * abs(u)); tv, tf = tooth(w, hh, .05); R_ = Matrix.Rotation(th, 3, "Z") @ Matrix.Rotation(r.uniform(-.12, .12), 3, "Y"); k0 = len(vs)
            for p in tv: p = V(p); p.z *= up; q = R_ @ p; vs.append((x + q.x, y_ + q.y, zz + q.z))
            fs += [tuple(k0 + c for c in f) for f in tf]
        me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.materials.append(tm); t = bpy.data.objects.new(nm, me); sc.collection.objects.link(t); t.parent = A; g = t.vertex_groups.new(name=bone); g.add(list(range(len(vs))), 1, "REPLACE"); t.modifiers.new("arm", "ARMATURE").object = A
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("saved", out)
class Monster:
    def __init__(s, path):
        with bpy.data.libraries.load(path) as (src, dst): dst.objects = ["monrig", "cashier", "tup", "tlo"]
        s.A = bpy.data.objects["monrig"]; s.objs = [bpy.data.objects[n] for n in ("monrig", "cashier", "tup", "tlo")]; s.E = bpy.data.objects.new("monik", None); s.P = bpy.data.objects.new("monpole", None)
        for o in s.objs + [s.E, s.P]: F.sc.collection.objects.link(o); F.link(o)
        for b in s.A.pose.bones: b.rotation_mode = "QUATERNION"
        s.ik = c = s.A.pose.bones["foreL"].constraints.new("IK"); c.target = s.E; c.chain_count = 2; c.pole_target = s.P; c.pole_angle = math.radians(-90); c.influence = 0
        s.H = bpy.data.objects.new("monhand", None); F.sc.collection.objects.link(s.H); F.link(s.H); s.hc = h = s.A.pose.bones["handL"].constraints.new("COPY_ROTATION"); h.target = s.H; h.influence = 0
        s.rest = {b.name: b.bone.matrix_local.to_3x3() for b in s.A.pose.bones}
    def pose(s, x, y, rot=0, p=None, z=0, scale=1.0, reach=None, pole=None, palm=None):
        """p: bone -> (rx, ry, rz) degrees about his own axes (x right of the picture, y into it, z up); rx + = nods forward / jaw opens.  reach: a world point for his +x wrist; palm: (where the fingers point, where the palm looks) in the world"""
        s.A.location = (x, y, z); s.A.rotation_euler = (0, 0, math.radians(rot)); s.A.scale = (scale,) * 3; p = p or {}
        for b in s.A.pose.bones:
            e = p.get(b.name); q = s.rest[b.name]
            b.rotation_quaternion = (q.inverted() @ Euler([math.radians(v) for v in e], "XYZ").to_matrix() @ q).to_quaternion() if e else (1, 0, 0, 0); b.location = (0, 0, 0)
        s.hc.influence = 1 if palm else 0
        if palm:
            def fr(a, b): a = V(a).normalized(); b = V(b); b = (b - a * a.dot(b)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
            s.H.rotation_euler = (fr(*palm) @ fr(V((2.88, -.48, 4.72)) - V((2.60, -.16, 5.22)), (-.75, .0, -.45)).inverted() @ s.rest["handL"]).to_euler()
        s.ik.influence = 1 if reach is not None else 0
        if reach is not None: s.E.location = reach; s.P.location = pole or V(reach) + V((3, 3, 1))
if __name__ == "__main__":
    import sys; prepare(sys.argv[1], sys.argv[2])
