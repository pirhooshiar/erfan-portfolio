"""Tiny bpy toolkit for Blokko R6-style assets.

Units are Roblox studs (1 Blender unit = 1 stud). Characters face -Y in Blender,
which the glTF exporter turns into +Z (towards a default Three.js camera).
"""
import math

import bpy  # noqa: F401  (must load before bmesh when bpy comes from pip)
import bmesh

BEVEL = 0.1  # stud radius on every block edge: soft plastic look


_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def mat(name, color, rough=0.55, metal=0.0, emit=None, emit_strength=1.0):
    """Principled material; colour is sRGB hex like '#d23b2c'."""
    key = (name, color, rough, metal, emit, emit_strength)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*srgb(color), 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*srgb(emit), 1)
        p.inputs["Emission Strength"].default_value = emit_strength
    _mats[key] = m
    return m


def srgb(hexstr):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def _obj(name, bm, material, parent=None, bevel=BEVEL, segs=3, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for poly in me.polygons:
            poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if material:
        me.materials.append(material)
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = segs
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        mod.harden_normals = True
    if parent:
        ob.parent = parent
    return ob


def box(name, size, center, material, parent=None, pivot=None, bevel=BEVEL, rot=None):
    """Bevelled block. `pivot` (world) becomes the object origin, so it can be posed."""
    sx, sy, sz = size
    piv = pivot or center
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    off = [center[i] - piv[i] for i in range(3)]
    for v in bm.verts:
        v.co.x = v.co.x * sx + off[0]
        v.co.y = v.co.y * sy + off[1]
        v.co.z = v.co.z * sz + off[2]
    ob = _obj(name, bm, material, None, bevel=min(bevel, min(size) * 0.45))
    ob.location = piv
    if rot:
        ob.rotation_euler = [math.radians(a) for a in rot]
    _parent_keep(ob, parent)
    return ob


def cyl(name, radius, depth, center, material, parent=None, axis="Z", segs=32, bevel=BEVEL, rot=None, radius2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth)
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=_rot(0, 90, 0))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=_rot(90, 0, 0))
    ob = _obj(name, bm, material, None, bevel=bevel, segs=4)
    ob.location = center
    if rot:
        ob.rotation_euler = [math.radians(a) for a in rot]
    _parent_keep(ob, parent)
    return ob


def sphere(name, radius, center, material, parent=None, scale=(1, 1, 1), segs=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(6, segs // 2), radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]; v.co.y *= scale[1]; v.co.z *= scale[2]
    ob = _obj(name, bm, material, None, bevel=0)
    ob.location = center
    _parent_keep(ob, parent)
    return ob


def torus(name, major, minor, center, material, parent=None, rot=(0, 0, 0), segs=(48, 10)):
    bm = bmesh.new()
    verts = []
    for i in range(segs[0]):
        a = 2 * math.pi * i / segs[0]
        ring = []
        for j in range(segs[1]):
            b = 2 * math.pi * j / segs[1]
            r = major + minor * math.cos(b)
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), minor * math.sin(b))))
        verts.append(ring)
    for i in range(segs[0]):
        for j in range(segs[1]):
            a, b = verts[i][j], verts[(i + 1) % segs[0]][j]
            c, d = verts[(i + 1) % segs[0]][(j + 1) % segs[1]], verts[i][(j + 1) % segs[1]]
            bm.faces.new((a, b, c, d))
    ob = _obj(name, bm, material, None, bevel=0)
    ob.location = center
    ob.rotation_euler = [math.radians(x) for x in rot]
    _parent_keep(ob, parent)
    return ob


def sculpt(name, shapes, material, parent=None, voxel=0.04, smooth=28, decimate=0.35):
    """Smooth 'sculpted' accessory (Roblox-style hair): union of rough shapes, voxel-remeshed and relaxed.

    shapes: list of ("box"|"ball", size(x,y,z), center(x,y,z), rot_deg(x,y,z) or None), world coords.
    The result is one watertight smooth mesh, origin at the parent's joint so it follows posing.
    """
    from mathutils import Euler, Matrix, Vector
    bm = bmesh.new()
    for kind, size, center, rot in shapes:
        tmp = bmesh.new()
        if kind == "box":
            bmesh.ops.create_cube(tmp, size=1.0)
        else:
            bmesh.ops.create_uvsphere(tmp, u_segments=20, v_segments=12, radius=0.5)
        m = (Matrix.Translation(Vector(center)) @ Euler([math.radians(a) for a in (rot or (0, 0, 0))]).to_matrix().to_4x4()
             @ Matrix.Diagonal(Vector((*size, 1))))
        bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
        me_tmp = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_tmp); tmp.free()
        bm.from_mesh(me_tmp); bpy.data.meshes.remove(me_tmp)
    ob = _obj(name, bm, material, None, bevel=0)
    rm = ob.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel
    sm = ob.modifiers.new("smooth", "LAPLACIANSMOOTH"); sm.iterations = smooth; sm.lambda_factor = 0.5
    sm.use_volume_preserve = True
    if decimate < 1:
        dc = ob.modifiers.new("decimate", "DECIMATE"); dc.ratio = decimate
    # bake modifiers so the origin can be moved onto the joint
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)
    for poly in me.polygons:
        poly.use_smooth = True
    if parent is not None:
        bpy.context.view_layer.update()
        piv = parent.matrix_world.translation.copy()
        me.transform(Matrix.Translation(-piv)); ob.location = piv
        _parent_keep(ob, parent)
    return ob


def strands(name, paths, material, parent=None, sides=10, center=(0, 0, 0)):
    """Hair locks: tapered tubes along smooth paths, flattened against the head (modern Roblox UGC look).

    paths: list of dict(pts=[(x,y,z), ...] root first, w=width, t=thickness, tip=0.04 tip radius factor).
    UVs run along each lock (Blender v=0 at the root, 1 at the tip; glTF flips it) so the painted strands follow the clump.
    """
    from mathutils import Matrix, Vector
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    C = Vector(center)
    for P in paths:
        pts = _catmull([Vector(p) for p in P["pts"]], P.get("n", 14))
        w, t, tip = P["w"], P.get("t", P["w"] * 0.55), P.get("tip", 0.04)
        rings, N = [], len(pts)
        for i, p in enumerate(pts):
            s = i / (N - 1)
            T = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
            O = p - C
            O = (O - O.dot(T) * T)
            O = O.normalized() if O.length > 1e-6 else Vector((0, 0, 1))
            S = T.cross(O).normalized()
            f = max(tip, (1 - s ** 1.6) * (1 + 0.12 * math.sin(math.pi * s)))
            ring = []
            for j in range(sides):
                q = 2 * math.pi * j / sides
                ring.append(bm.verts.new(p + S * (math.cos(q) * w / 2 * f) + O * (math.sin(q) * t / 2 * f)))
            rings.append((ring, s))
        for i in range(N - 1):
            (r0, s0), (r1, s1) = rings[i], rings[i + 1]
            for j in range(sides):
                k = (j + 1) % sides
                fc = bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
                for lp, (u, v) in zip(fc.loops, ((j / sides, s0), ((j + 1) / sides, s0), ((j + 1) / sides, s1), (j / sides, s1))):
                    lp[uvl].uv = (u, v)
        for (ring, s), endp in ((rings[0], pts[0]), (rings[-1], pts[-1])):
            c = bm.verts.new(endp)
            for j in range(sides):
                k = (j + 1) % sides
                fc = bm.faces.new((ring[k], ring[j], c) if s == 0 else (ring[j], ring[k], c))
                for lp in fc.loops:
                    lp[uvl].uv = (j / sides, s)
    bm.normal_update()
    ob = _obj(name, bm, material, None, bevel=0)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    if parent is not None:
        bpy.context.view_layer.update()
        piv = parent.matrix_world.translation.copy()
        ob.data.transform(Matrix.Translation(-piv)); ob.location = piv
        _parent_keep(ob, parent)
    return ob


def _catmull(P, n):
    """Resample a polyline as a Catmull-Rom spline with n points."""
    if len(P) < 3:
        return [P[0].lerp(P[-1], i / (n - 1)) for i in range(n)]
    Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    segs = len(P) - 1
    out = []
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1); t = u - k
        p0, p1, p2, p3 = Q[k], Q[k + 1], Q[k + 2], Q[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def star(name, r_out, r_in, depth, center, material, parent=None, rot=(90, 0, 0), points=5, bevel=0.06):
    """Extruded star, built flat in XY then rotated (default: facing -Y, i.e. the front)."""
    bm = bmesh.new()
    ring = []
    for i in range(points * 2):
        a = math.pi / 2 + math.pi * i / points
        r = r_out if i % 2 == 0 else r_in
        ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), -depth / 2)))
    f = bm.faces.new(ring)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, depth), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _obj(name, bm, material, None, bevel=bevel, segs=2)
    ob.location = center
    ob.rotation_euler = [math.radians(a) for a in rot]
    _parent_keep(ob, parent)
    return ob


def tri(name, w, h, d, center, material, parent=None, rot=None):
    """Pennant: a thin triangular prism pointing down (bunting flags)."""
    bm = bmesh.new()
    pts = [(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, -h)]
    a = [bm.verts.new((x, -d / 2, z)) for x, _, z in pts]
    b = [bm.verts.new((x, d / 2, z)) for x, _, z in pts]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _obj(name, bm, material, None, bevel=0, smooth=False)
    ob.location = center
    if rot:
        ob.rotation_euler = [math.radians(x) for x in rot]
    _parent_keep(ob, parent)
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    _parent_keep(ob, parent)
    return ob


def _parent_keep(ob, parent):
    if parent is None:
        return
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = parent
    ob.matrix_world = mw


def _rot(x, y, z):
    from mathutils import Euler
    return Euler([math.radians(x), math.radians(y), math.radians(z)]).to_matrix().to_4x4()


def export(path, root_names=None):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True,
                              export_yup=True, export_lights=False, export_cameras=False)
