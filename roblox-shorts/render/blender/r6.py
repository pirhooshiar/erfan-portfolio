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
