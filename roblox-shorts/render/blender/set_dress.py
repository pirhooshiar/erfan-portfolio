"""Set dressing for the Eevee render of the Part 1 fair (fair_corner set, sunny_day look).

Called once by eevee_shot.py after the scene is built:  set_dress.dress(scene, bake_data, args)   (--no-dress skips it)

Adds, in the Roblox blocky-but-detailed style (bevelled parts, soft plastic, no studs, no text):
  * a town round the fair: rows of houses / shops (windows with frames, sills, shutters, flower boxes, awnings, doors,
    balconies, gable roofs + chimneys, flat roofs with tanks / AC), taller buildings further back, a back street with
    curbs, sidewalks, lamps, benches, bins, planters, street trees; garden bands with hedges, flower beds, fences, trees
  * more fair life: extra stalls (popcorn, balloons, prizes, candy) with striped canopies, string lights + bunting,
    flag poles, a carousel and a swing ride behind the wheel, picnic tables, balloon bunches, hay bales and crates
  * ground variety: lawns, paths, a fountain, a pond; a ring of distant trees and hills (the sky clouds stay)
  * replaces the old flat backdrop houses (bld0..4 + windows) and the stadium, pushes the hills back

Everything is built from a few prefab meshes shared by linked duplicates (per-object colour / random drive the
material variation), placement is seeded (deterministic) and avoids the actors' marks, crowd areas, walker lanes and
prop paths of every shot in the shot's folder. Last, for THIS shot, any dressing object that would sit between the
camera and an actor / moving prop in any baked frame (sampled) is removed, so the foreground stays clear.
"""
import glob
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

SEED = 1207
C = Matrix.Rotation(math.pi / 2, 4, "X")  # Three.js (Y up) -> Blender (Z up)
CI = C.inverted()


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------ materials
_MATS = {}


def _bsdf(m):
    if m.node_tree is None:
        m.use_nodes = True
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _set(sock_owner, name, v):
    if name in sock_owner.inputs:
        sock_owner.inputs[name].default_value = v


def mat(name, col=None, rough=0.55, spec=0.35, emit=None, emit_k=0.0, metal=0.0, ramp=None, objcol=False):
    """Soft plastic. ramp: list of hex colours picked per object (Object Info Random, constant steps).
    objcol: base colour = object colour (per-instance tint on a shared mesh)."""
    key = "dr_" + name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    b = _bsdf(m)
    nt = m.node_tree
    if col:
        b.inputs["Base Color"].default_value = (*srgb(col), 1)
    _set(b, "Roughness", rough)
    _set(b, "Specular IOR Level", spec)
    _set(b, "Metallic", metal)
    if ramp:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "CONSTANT"
        els = cr.color_ramp.elements
        n = len(ramp)
        while len(els) < n:
            els.new(0.5)
        for i, h in enumerate(ramp):
            els[i].position = i / n
            els[i].color = (*srgb(h), 1)
        nt.links.new(oi.outputs["Random"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    elif objcol:
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1)
        b.inputs["Emission Strength"].default_value = emit_k
    _MATS[key] = m
    return m


def reuse(name, fallback):
    """A material of the imported set / ground (keeps their textures) or a fallback."""
    m = bpy.data.materials.get(name)
    return m if m is not None else fallback


def materials():
    M = {}
    M["facade"] = mat("facade", objcol=True, rough=0.62, spec=0.3)
    M["trim"] = mat("trim", "#f4efe6", 0.5)
    M["trimdark"] = mat("trimdark", "#55505a", 0.6)
    M["roof"] = mat("roof", ramp=["#c0503e", "#3f6f8f", "#5b5f6b", "#8a5a3c", "#2f7a5a", "#a0443a", "#4a4f7a"], rough=0.6)
    M["glass"] = mat("glass", "#86bfe6", 0.1, 0.7)
    M["glass_shop"] = mat("glass_shop", "#a9d6f0", 0.08, 0.7, emit="#fff1d0", emit_k=0.25)
    M["door"] = mat("door", ramp=["#7a4a2c", "#2f5f8f", "#a33b3b", "#2f6b4a", "#5a3d6b"], rough=0.5)
    M["awning"] = mat("awning", ramp=["#e94b3c", "#39b6a6", "#4f7fe0", "#f6b83c", "#a45fd8", "#f17fb0", "#3aa35a"], rough=0.6)
    M["white"] = mat("white", "#fbf8f2", 0.55)
    M["wood"] = reuse("benchwood", mat("wood", "#9a6a43", 0.7))
    M["wood2"] = mat("wood2", "#b07a4a", 0.75)
    M["metal"] = mat("metal", "#3b3a44", 0.45, metal=0.2)
    M["steel"] = mat("steel", "#c9ced6", 0.35, metal=0.4)
    M["lamp"] = mat("lamp", "#fff3d6", 0.3, emit="#ffd08a", emit_k=2.5)
    M["bulb"] = mat("bulb", "#ffe2a8", 0.3, emit="#ffc46b", emit_k=4.0)
    M["leaf"] = mat("leaf", ramp=["#5fae4b", "#4a9440", "#6cbc55", "#3f8a3c", "#7cc25e"], rough=0.8, spec=0.2)
    M["leafdark"] = mat("leafdark", ramp=["#2f6e3a", "#3a7d40", "#2a6034"], rough=0.8, spec=0.2)
    M["hedge"] = mat("hedge", "#4f9a40", 0.85, 0.2)
    M["trunk"] = reuse("trunk", mat("trunkf", "#7a5234", 0.8))
    M["fl_p"] = mat("fl_p", "#ff8fb8", 0.6)
    M["fl_y"] = mat("fl_y", "#ffd45a", 0.6)
    M["fl_r"] = mat("fl_r", "#ff5a4a", 0.6)
    M["fl_w"] = mat("fl_w", "#ffffff", 0.6)
    M["fl_v"] = mat("fl_v", "#a77bff", 0.6)
    M["soil"] = mat("soil", "#6b4a33", 0.9, 0.1)
    M["stone"] = mat("stone", "#cfc6b8", 0.8, 0.25)
    M["stone2"] = mat("stone2", "#a9a196", 0.85, 0.2)
    M["asphalt"] = mat("asphalt", "#5a5c63", 0.9, 0.2)
    M["curb"] = mat("curb", "#c9c3b8", 0.8, 0.25)
    M["pave"] = reuse("plaza", mat("pave", "#e6dccb", 0.85))
    M["sidewalk"] = mat("sidewalk", "#d9d2c6", 0.85, 0.25)
    M["grass"] = reuse("grass", mat("grassf", "#7cc25e", 0.95))
    M["path"] = mat("path", "#d8b98a", 0.9, 0.2)
    M["water"] = mat("water", "#4fb6ea", 0.04, 0.8)
    M["hay"] = reuse("hay", mat("hayf", "#e5bf5c", 0.9))
    M["crate"] = mat("crate", "#c8925a", 0.75)
    M["pal"] = [mat(f"pal{i}", c, 0.45) for i, c in enumerate(["#e94b3c", "#f6b83c", "#39b6a6", "#4f7fe0", "#a45fd8", "#f17fb0"])]
    M["balloon"] = [mat(f"balloon{i}", c, 0.25, 0.6) for i, c in enumerate(["#ff5a6e", "#ffd23f", "#3fb8ff", "#8f6bff", "#3ad08a", "#ff8fd0"])]
    M["gold"] = mat("gold", "#f2c14e", 0.3, 0.5, metal=0.6)
    M["cream"] = mat("cream", "#fff2c8", 0.7)
    M["hill"] = reuse("hill", mat("hillf", "#7cc25e", 0.9))
    return M


# ------------------------------------------------------------------ prefab mesh kit
PARTS = {}  # mesh name -> [(lo, hi)] local part boxes


def world_aabb_pts(pts):
    return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))


def merge_parts(parts, cell=1.5):
    """Many tiny parts (bulbs, pickets...) -> merged per coarse cell, so the test stays cheap."""
    big, small = [], {}
    for lo, hi in parts:
        if (hi - lo).length > cell:
            big.append((lo, hi))
        else:
            k = tuple(int(math.floor(v / cell)) for v in (lo + hi) / 2)
            if k in small:
                a, b = small[k]
                small[k] = (Vector(map(min, a, lo)), Vector(map(max, b, hi)))
            else:
                small[k] = (lo.copy(), hi.copy())
    return big + list(small.values())

class Kit:
    """Collects bevelled boxes, cylinders, spheres, cones, prisms into ONE mesh with material slots."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []
        self.parts = []  # local AABB per primitive (fine-grained sightline test)

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _put(self, tmp, m, mx, smooth):
        tmp.transform(mx)
        mi = self._mi(m) if m is not None else None
        self._copy(tmp, mi, smooth)

    def _copy(self, tmp, mi=None, smooth=True):
        tmp.verts.index_update()
        vm = [self.bm.verts.new(v.co) for v in tmp.verts]
        if vm:
            self.parts.append(world_aabb_pts([v.co for v in vm]))
        for f in tmp.faces:
            nf = self.bm.faces.new([vm[v.index] for v in f.verts])
            nf.material_index = f.material_index if mi is None else mi
            nf.smooth = smooth
        tmp.free()

    @staticmethod
    def _mx(center, rot, scale=(1, 1, 1)):
        r = Matrix.Identity(4)
        if rot:
            from mathutils import Euler
            r = Euler([math.radians(a) for a in rot], "XYZ").to_matrix().to_4x4()
        return Matrix.Translation(center) @ r @ Matrix.Diagonal((*scale, 1))

    def box(self, size, center, m, bevel=0.06, rot=None):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0)
        for v in t.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        b = min(bevel, min(size) * 0.45)
        if b >= 0.035:  # small parts: one chamfer; big parts: rounded (2 segments)
            bmesh.ops.bevel(t, geom=list(t.edges), offset=b, segments=1 if b < 0.09 else 2, affect="EDGES", profile=0.5,
                            clamp_overlap=True)
        self._put(t, m, self._mx(center, rot), False)

    def cyl(self, r, h, center, m, segs=12, r2=None, rot=None, cap=True):
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=cap, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
        self._put(t, m, self._mx(center, rot), True)

    def sphere(self, r, center, m, scale=(1, 1, 1), sub=2, rot=None):
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=sub, radius=r)
        self._put(t, m, self._mx(center, rot, scale), True)

    def cone(self, r, h, center, m, segs=10, rot=None):
        self.cyl(r, h, center, m, segs=segs, r2=0.0, rot=rot)

    def prism(self, w, d, h, center, m, rot=None):
        """Gable roof: ridge along X, triangle in YZ, base at center.z."""
        t = bmesh.new()
        x, y = w / 2, d / 2
        vs = [t.verts.new(p) for p in ((-x, -y, 0), (-x, y, 0), (-x, 0, h), (x, -y, 0), (x, y, 0), (x, 0, h))]
        for f in ((0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)):
            t.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._put(t, m, self._mx(center, rot), False)

    def striped_cone(self, r, h, center, ma, mb, segs=16, z0r=None):
        """Carousel / ride canopy: cone with alternating coloured segments + a short skirt."""
        t = bmesh.new()
        top = t.verts.new((0, 0, h))
        ring = [t.verts.new((math.cos(2 * math.pi * i / segs) * r, math.sin(2 * math.pi * i / segs) * r, 0)) for i in range(segs)]
        low = [t.verts.new((v.co.x, v.co.y, -0.6)) for v in ring]
        ia, ib = self._mi(ma), self._mi(mb)
        for i in range(segs):
            j = (i + 1) % segs
            f = t.faces.new((ring[i], ring[j], top)); f.material_index = ia if i % 2 else ib
            g = t.faces.new((low[i], low[j], ring[j], ring[i])); g.material_index = ib if i % 2 else ia
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        t.transform(Matrix.Translation(center))
        self._copy(t, None, False)

    def tri(self, w, h, center, m, yaw=0):
        """Pennant flag: thin downward triangle, in the plane of its string."""
        t = bmesh.new()
        a = t.verts.new((-w / 2, 0, 0)); b = t.verts.new((w / 2, 0, 0)); c = t.verts.new((0, 0, -h))
        a2 = t.verts.new((-w / 2, 0.04, 0)); b2 = t.verts.new((w / 2, 0.04, 0)); c2 = t.verts.new((0, 0.04, -h))
        for f in ((a, b, c), (a2, c2, b2), (a, a2, b2, b), (b, b2, c2, c), (c, c2, a2, a)):
            t.faces.new(f)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._put(t, m, self._mx(center, (0, 0, yaw)), False)

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        PARTS[me.name] = merge_parts(self.parts)
        return me


# ------------------------------------------------------------------ prefabs (front faces -Y, origin at ground centre)
FH = 3.2  # floor height


def window(k, M, x, y, z, w=1.15, h=1.6, face=-1, shutters=False, box=False, axis="y"):
    """Window on a wall at y (front, face=-1) or on a side wall at x (axis='x')."""
    def B(size, c, m, bev=0.05):
        if axis == "y":
            k.box(size, c, m, bev)
        else:  # side wall: swap x/y
            k.box((size[1], size[0], size[2]), (c[1], c[0], c[2]), m, bev)
    if axis == "x":
        x, y = y, x  # work in (along, out) = (y, x)
    o = face
    B((w + 0.3, 0.22, h + 0.3), (x, y + o * 0.06, z), M["trim"])
    B((w, 0.12, h), (x, y + o * 0.12, z), M["glass"], 0.02)
    B((0.08, 0.1, h), (x, y + o * 0.19, z), M["trim"], 0.0)
    B((w, 0.1, 0.08), (x, y + o * 0.19, z + h * 0.15), M["trim"], 0.0)
    B((w + 0.55, 0.42, 0.14), (x, y + o * 0.2, z - h / 2 - 0.15), M["trim"], 0.04)
    if shutters:
        for s in (-1, 1):
            B((0.42, 0.1, h), (x + s * (w / 2 + 0.38), y + o * 0.1, z), M["door"], 0.04)
    if box:
        B((w + 0.2, 0.45, 0.38), (x, y + o * 0.42, z - h / 2 - 0.4), M["wood2"], 0.06)
        for i in range(4):
            fx = x - w / 2 + 0.1 + i * (w / 3)
            fm = (M["fl_p"], M["fl_y"], M["fl_r"], M["fl_w"], M["fl_v"])[(i + int(abs(x) * 3)) % 5]
            if axis == "y":
                k.sphere(0.2, (fx, y + o * 0.42, z - h / 2 - 0.12), fm, sub=1)
            else:
                k.sphere(0.2, (y + o * 0.42, fx, z - h / 2 - 0.12), fm, sub=1)


def house(M, w, d, floors, kind, rnd):
    """kind: gable | gable_balcony | shop | tall"""
    k = Kit()
    H = floors * FH + 0.5
    fy = -d / 2
    k.box((w, d, H), (0, 0, H / 2), M["facade"], 0.12)
    k.box((w + 0.25, d + 0.25, 0.6), (0, 0, 0.3), M["trimdark"], 0.08)
    for f in range(1, floors):
        k.box((w + 0.16, d + 0.16, 0.22), (0, 0, f * FH + 0.35), M["trim"], 0.05)
    for sx in (-1, 1):
        k.box((0.5, 0.5, H), (sx * (w / 2 - 0.1), fy + 0.1, H / 2), M["trim"], 0.08)
    nwin = max(2, int((w - 1.2) / 2.5))
    xs = [-(w - 2.2) / 2 + i * (w - 2.2) / (nwin - 1) for i in range(nwin)]
    shut = kind in ("gable", "gable_balcony") and rnd.random() < 0.6
    for f in range(floors):
        zc = f * FH + 0.5 + FH * 0.55
        if f == 0:
            if kind == "shop":
                dw = w - 3.4
                k.box((dw + 0.3, 0.25, 2.5), (-0.9, fy - 0.05, 1.85), M["trim"])
                k.box((dw, 0.14, 2.2), (-0.9, fy - 0.12, 1.85), M["glass_shop"], 0.02)
                k.box((dw, 0.6, 0.3), (-0.9, fy - 0.25, 0.75), M["wood2"], 0.05)  # sill / display shelf
                k.box((1.3, 0.3, 2.6), (w / 2 - 1.3, fy - 0.05, 1.9), M["trim"])
                k.box((1.0, 0.16, 2.35), (w / 2 - 1.3, fy - 0.14, 1.78), M["door"], 0.04)
                # striped awning (sloped) + scallops
                n = max(5, int(w / 0.9))
                for i in range(n):
                    m = M["awning"] if i % 2 else M["white"]
                    xx = -w / 2 + 0.2 + (i + 0.5) * (w - 0.4) / n
                    k.box(((w - 0.4) / n + 0.01, 1.9, 0.14), (xx, fy - 0.85, 3.65), m, 0.03, rot=(-20, 0, 0))
                    k.sphere(0.22, (xx, fy - 1.75, 3.2), M["white"] if i % 2 else M["awning"], scale=(1.0, 0.5, 0.8), sub=1)
                # sign board above (blank colour panel with a round emblem, no text)
                k.box((w * 0.55, 0.2, 0.8), (0, fy - 0.15, 4.35), M["awning"], 0.08)
                k.cyl(0.3, 0.12, (w * 0.18, fy - 0.27, 4.35), M["white"], segs=14, rot=(90, 0, 0))
            elif kind == "tall":
                k.box((w - 2.0, 0.2, 2.6), (0, fy - 0.08, 1.9), M["glass_shop"], 0.03)
                k.box((w - 1.6, 1.4, 0.2), (0, fy - 0.7, 3.4), M["trimdark"], 0.05)
                for i in range(int(w / 2.4)):
                    k.box((0.12, 0.12, 2.6), (-(w - 2.0) / 2 + 0.3 + i * 2.4, fy - 0.15, 1.9), M["trim"], 0.0)
            else:
                k.box((1.7, 0.3, 2.85), (0, fy - 0.05, 1.95), M["trim"])
                k.box((1.15, 0.16, 2.45), (0, fy - 0.14, 1.85), M["door"], 0.04)
                k.box((2.2, 0.9, 0.25), (0, fy - 0.45, 0.62), M["stone"], 0.05)
                k.box((2.2, 1.0, 0.15), (0, fy - 0.55, 3.6), M["roof"], 0.04, rot=(-12, 0, 0))
                for x in xs:
                    if abs(x) > 1.4:
                        window(k, M, x, fy, 0.5 + 1.75, shutters=shut, box=rnd.random() < 0.5)
            continue
        for i, x in enumerate(xs):
            if kind == "tall":
                window(k, M, x, fy, zc, w=1.3, h=1.8)
            else:
                window(k, M, x, fy, zc, shutters=shut, box=(f == 1 and kind != "shop") or (kind == "shop" and i % 2 == 0))
        # side windows (seen at an angle)
        for sx in (-1, 1):
            window(k, M, 0, sx * w / 2, zc, w=1.0, h=1.4, face=sx, axis="x")
    if kind == "gable_balcony" and floors >= 2:
        zb = FH + 0.5
        bw = min(w - 1.6, 4.4)
        k.box((bw, 1.3, 0.22), (0, fy - 0.6, zb), M["trim"], 0.06)
        for i in range(int(bw / 0.45) + 1):
            k.box((0.09, 0.09, 1.0), (-bw / 2 + 0.1 + i * (bw - 0.2) / int(bw / 0.45), fy - 1.15, zb + 0.6), M["metal"], 0.0)
        k.box((bw, 0.12, 0.12), (0, fy - 1.15, zb + 1.1), M["metal"], 0.03)
        k.box((bw - 0.1, 0.4, 0.35), (0, fy - 1.0, zb + 0.3), M["wood2"], 0.05)
        for i in range(5):
            k.sphere(0.22, (-bw / 2 + 0.5 + i * (bw - 1) / 4, fy - 1.0, zb + 0.6), (M["fl_p"], M["fl_r"], M["fl_w"], M["fl_y"], M["fl_v"])[i], sub=1)
    # roof
    if kind in ("gable", "gable_balcony"):
        rh = min(w, d) * 0.42
        k.prism(w + 0.9, d + 1.0, rh, (0, 0, H), M["roof"])
        k.box((w + 1.0, 0.35, 0.3), (0, 0, H + rh), M["roof"], 0.1)
        cx = (rnd.random() - 0.5) * w * 0.5
        k.box((0.95, 0.95, rh + 1.2), (cx, d * 0.18, H + rh * 0.4 + 0.6), M["facade"], 0.1)
        k.box((1.15, 1.15, 0.25), (cx, d * 0.18, H + rh + 1.25), M["trim"], 0.06)
        if rnd.random() < 0.5:  # dormer
            k.box((1.8, 1.6, 1.6), (-cx * 0.5, -d * 0.2, H + rh * 0.35), M["facade"], 0.08)
            k.prism(2.2, 2.0, 0.8, (-cx * 0.5, -d * 0.2, H + rh * 0.35 + 0.8), M["roof"], rot=(0, 0, 90))
            window(k, M, -cx * 0.5, -d * 0.2 - 0.8, H + rh * 0.35, w=0.9, h=1.0)
    else:
        k.box((w + 0.4, d + 0.4, 0.4), (0, 0, H + 0.2), M["trim"], 0.08)
        for sx in (-1, 1):
            k.box((0.3, d, 0.7), (sx * (w / 2 - 0.15), 0, H + 0.6), M["trim"], 0.06)
        k.box((w, 0.3, 0.7), (0, -d / 2 + 0.15, H + 0.6), M["trim"], 0.06)
        k.box((w, 0.3, 0.7), (0, d / 2 - 0.15, H + 0.6), M["trim"], 0.06)
        for i in range(1 + int(rnd.random() * 2)):
            k.box((1.4, 1.1, 0.9), (-w / 4 + i * w / 2.5, d * 0.1, H + 0.85), M["steel"], 0.1)
        if kind == "tall":
            tx = (rnd.random() - 0.5) * w * 0.4
            k.cyl(1.3, 2.2, (tx, d * 0.15, H + 2.6), M["wood2"], segs=12)
            k.cone(1.45, 0.8, (tx, d * 0.15, H + 4.1), M["roof"], segs=12)
            for s in (-1, 1):
                for t in (-1, 1):
                    k.box((0.18, 0.18, 1.6), (tx + s * 0.9, d * 0.15 + t * 0.9, H + 1.2), M["metal"], 0.0)
            k.box((2.2, 2.0, 2.2), (-tx, -d * 0.1, H + 1.1), M["facade"], 0.1)
    return k


def tree_round(M, h, sub=2):
    k = Kit()
    k.cyl(0.32, h * 0.5, (0, 0, h * 0.25), M["trunk"], segs=8)
    for ox, oy, oz, rr in ((0, 0, 0.7, 0.36), (-0.22, 0.1, 0.62, 0.26), (0.24, -0.06, 0.64, 0.25), (0.05, 0.12, 0.88, 0.24)):
        k.sphere(h * rr, (ox * h, oy * h, oz * h), M["leaf"], sub=sub)
    return k


def tree_pine(M, h):
    k = Kit()
    k.cyl(0.3, h * 0.3, (0, 0, h * 0.15), M["trunk"], segs=8)
    for i, (r, z) in enumerate(((0.32, 0.25), (0.25, 0.48), (0.17, 0.7))):
        k.cone(h * r, h * 0.38, (0, 0, h * z + h * 0.19), M["leafdark"], segs=10)
    return k


def bush(M):
    k = Kit()
    for ox, oy, r in ((0, 0, 0.75), (0.6, 0.2, 0.55), (-0.55, 0.15, 0.55)):
        k.sphere(r, (ox, oy, r * 0.75), M["leaf"], scale=(1, 1, 0.85), sub=2)
    for i in range(3):
        k.sphere(0.14, (-0.4 + i * 0.45, -0.55, 0.9), (M["fl_p"], M["fl_w"], M["fl_y"])[i], sub=1)
    return k


def hedge(M, L):
    k = Kit()
    k.box((L, 1.0, 1.15), (0, 0, 0.58), M["hedge"], 0.3)
    return k


def flowerbed(M, L, W=1.3):
    k = Kit()
    k.box((L, W, 0.35), (0, 0, 0.17), M["stone"], 0.08)
    k.box((L - 0.3, W - 0.3, 0.1), (0, 0, 0.36), M["soil"], 0.03)
    n = int(L / 0.45)
    fl = (M["fl_p"], M["fl_y"], M["fl_r"], M["fl_w"], M["fl_v"])
    for i in range(n):
        for j in range(2):
            x = -L / 2 + 0.35 + i * (L - 0.7) / max(1, n - 1)
            y = (j - 0.5) * (W - 0.7)
            k.sphere(0.13, (x, y, 0.65), M["hedge"], scale=(1, 1, 1.6), sub=1)
            k.sphere(0.17, (x + 0.05, y, 0.85), fl[(i + j * 2) % 5], sub=1)
    return k


def lamp(M):
    k = Kit()
    k.cyl(0.32, 0.5, (0, 0, 0.25), M["metal"], segs=10)
    k.cyl(0.11, 4.6, (0, 0, 2.6), M["metal"], segs=8)
    k.cyl(0.2, 0.25, (0, 0, 4.9), M["metal"], segs=10)
    k.sphere(0.38, (0, 0, 5.3), M["lamp"], sub=2)
    k.cone(0.34, 0.35, (0, 0, 5.75), M["metal"], segs=10)
    return k


def bench(M):
    k = Kit()
    for i in range(3):
        k.box((2.2, 0.17, 0.1), (0, -0.25 + i * 0.22, 0.62), M["wood"], 0.03)
    for i in range(2):
        k.box((2.2, 0.08, 0.17), (0, 0.32, 0.86 + i * 0.25), M["wood"], 0.03)
    for sx in (-0.9, 0.9):
        k.box((0.12, 0.65, 0.6), (sx, 0, 0.3), M["metal"], 0.03)
        k.box((0.1, 0.1, 0.65), (sx, 0.34, 0.95), M["metal"], 0.02)
    return k


def bin_(M):
    k = Kit()
    k.cyl(0.42, 1.05, (0, 0, 0.53), M["leafdark"], segs=12)
    k.cyl(0.47, 0.14, (0, 0, 1.1), M["metal"], segs=12)
    return k


def planter(M):
    k = Kit()
    k.box((1.4, 1.4, 0.9), (0, 0, 0.45), M["wood2"], 0.1)
    k.box((1.15, 1.15, 0.1), (0, 0, 0.9), M["soil"], 0.02)
    k.cyl(0.12, 1.0, (0, 0, 1.3), M["trunk"], segs=6)
    k.sphere(0.85, (0, 0, 2.1), M["leaf"], sub=2)
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        k.sphere(0.16, (math.cos(a) * 0.45, math.sin(a) * 0.45, 1.05), (M["fl_p"], M["fl_y"], M["fl_r"], M["fl_w"])[i], sub=1)
    return k


def fence(M, L):
    k = Kit()
    n = int(L / 0.55)
    for i in range(n + 1):
        x = -L / 2 + i * L / n
        k.box((0.16, 0.09, 1.05), (x, 0, 0.53), M["white"], 0.03)
        k.box((0.12, 0.08, 0.12), (x, 0, 1.08), M["white"], 0.03, rot=(0, 45, 0))
    for z in (0.35, 0.8):
        k.box((L, 0.07, 0.12), (0, 0.06, z), M["white"], 0.02)
    return k


def stall(M, kind):
    """Fair stall, front -Y: striped counter, posts, striped sloped canopy with scallops, goods."""
    k = Kit()
    W, D = 4.6, 2.6
    k.box((W, D, 1.15), (0, 0, 0.58), M["white"], 0.1)
    for i in range(5):
        k.box((0.5, 0.06, 0.95), (-W / 2 + 0.5 + i * (W - 1) / 4, -D / 2 - 0.02, 0.58), M["awning"], 0.03)
    k.box((W + 0.3, D + 0.3, 0.18), (0, 0, 1.24), M["wood"], 0.05)
    k.box((W, 0.25, 2.4), (0, D / 2 - 0.12, 2.5), M["awning"], 0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.09, 2.6, (sx * (W / 2 - 0.1), sy * (D / 2 - 0.1), 2.6), M["white"], segs=8)
    n = 8
    for i in range(n):
        xx = -W / 2 - 0.15 + (i + 0.5) * (W + 0.3) / n
        m = M["awning"] if i % 2 else M["white"]
        k.box(((W + 0.3) / n + 0.01, D + 0.8, 0.14), (xx, -0.15, 4.0), m, 0.03, rot=(-14, 0, 0))
        k.sphere(0.24, (xx, -D / 2 - 0.65, 3.62), M["white"] if i % 2 else M["awning"], scale=(1, 0.45, 0.75), sub=1)
    k.box((2.2, 0.18, 0.75), (0, -D / 2 - 0.5, 4.6), M["white"], 0.08, rot=(-14, 0, 0))  # blank crest
    k.sphere(0.28, (0, -D / 2 - 0.62, 4.6), M["awning"], scale=(1, 0.4, 1), sub=1)
    top = 1.33
    if kind == "popcorn":
        for i in range(4):
            x = -1.5 + i
            k.cyl(0.3, 0.6, (x, -0.4, top + 0.3), M["pal"][0] if i % 2 else M["white"], segs=10, r2=0.36)
            for j in range(3):
                k.sphere(0.15, (x + (j - 1) * 0.14, -0.4 + (j % 2) * 0.1, top + 0.66), M["cream"], sub=1)
        k.box((1.1, 0.9, 1.4), (1.5, 0.6, top + 0.7), M["glass"], 0.05)
        for j in range(8):
            k.sphere(0.14, (1.2 + (j % 3) * 0.3, 0.45 + (j // 3) * 0.2, top + 0.3 + (j % 2) * 0.15), M["cream"], sub=1)
    elif kind == "balloons":
        for i in range(9):
            a = i * 2.4
            bx, bz = math.cos(a) * 0.9, top + 2.0 + (i % 3) * 0.45
            k.sphere(0.4, (bx, -0.3 + math.sin(a) * 0.35, bz), M["balloon"][i % 6], scale=(1, 1, 1.2), sub=2)
            k.box((0.025, 0.025, bz - top - 0.4), (bx * 0.5, -0.3, (bz + top) / 2 - 0.2), M["metal"], 0.0)
    elif kind == "prizes":
        for j in range(2):
            k.box((W - 0.6, 0.5, 0.12), (0, D / 2 - 0.5, 1.9 + j * 0.9), M["wood"], 0.03)
            for i in range(6):
                x = -W / 2 + 0.7 + i * 0.65
                c = M["pal"][(i + j * 3) % 6]
                z = 2.0 + j * 0.9
                k.box((0.42, 0.36, 0.4), (x, D / 2 - 0.5, z + 0.2), c, 0.12)
                k.box((0.34, 0.3, 0.3), (x, D / 2 - 0.5, z + 0.55), c, 0.1)
                for s in (-1, 1):
                    k.sphere(0.09, (x + s * 0.12, D / 2 - 0.5, z + 0.75), c, sub=1)
        for i in range(5):
            k.cyl(0.1, 0.35, (-1.6 + i * 0.8, -0.5, top + 0.18), M["glass"], segs=8)
    else:  # candy
        for i in range(5):
            x = -1.8 + i * 0.9
            k.cyl(0.035, 0.7, (x, -0.5, top + 0.35), M["white"], segs=6)
            k.cyl(0.3, 0.1, (x, -0.5, top + 0.85), M["pal"][i % 6], segs=16, rot=(90, 0, 0))
        for i in range(3):
            x = -1.0 + i
            k.cyl(0.28, 0.6, (x, 0.5, top + 0.3), M["glass"], segs=12)
            k.cyl(0.3, 0.1, (x, 0.5, top + 0.65), M["pal"][(i + 3) % 6], segs=12)
            for j in range(4):
                k.sphere(0.09, (x + (j - 1.5) * 0.11, 0.5, top + 0.2 + (j % 2) * 0.15), M["pal"][(i + j) % 6], sub=1)
    return k


def balloon_bunch(M, n=6):
    k = Kit()
    k.cyl(0.25, 0.25, (0, 0, 0.12), M["metal"], segs=8)
    for i in range(n):
        a = i * 2.4
        bx, by, bz = math.cos(a) * 0.55, math.sin(a) * 0.4, 3.0 + (i % 3) * 0.45
        k.sphere(0.42, (bx, by, bz), M["balloon"][i % 6], scale=(1, 1, 1.2), sub=2)
        k.box((0.025, 0.025, bz - 0.5), (bx * 0.5, by * 0.5, bz / 2 - 0.15), M["metal"], 0.0)
    return k


def picnic(M):
    k = Kit()
    k.box((2.6, 1.1, 0.12), (0, 0, 1.0), M["wood"], 0.04)
    for sy in (-1, 1):
        k.box((2.6, 0.4, 0.1), (0, sy * 0.95, 0.58), M["wood"], 0.03)
        for sx in (-1, 1):
            k.box((0.12, 0.12, 1.15), (sx * 0.95, sy * 0.45, 0.55), M["wood2"], 0.02, rot=(sy * 30, 0, 0))
    k.cyl(0.12, 0.4, (0.6, 0, 1.25), M["pal"][2], segs=8)
    k.sphere(0.2, (-0.5, 0.1, 1.15), M["pal"][1], scale=(1, 1, 0.5), sub=1)
    return k


def hay(M):
    k = Kit()
    k.box((1.9, 1.15, 1.0), (0, 0, 0.5), M["hay"], 0.18)
    for sx in (-0.5, 0.5):
        k.box((0.08, 1.2, 1.05), (sx, 0, 0.5), M["wood2"], 0.02)
    return k


def crates(M):
    k = Kit()
    for (x, y, z, r) in ((0, 0, 0.45, 0), (1.0, 0.1, 0.45, 8), (0.45, 0.05, 1.35, -6)):
        k.box((0.9, 0.9, 0.9), (x, y, z), M["crate"], 0.06, rot=(0, 0, r))
        for dz in (-0.25, 0.25):
            k.box((0.94, 0.94, 0.1), (x, y, z + dz), M["wood2"], 0.02, rot=(0, 0, r))
    return k


def flagpole(M):
    k = Kit()
    k.cyl(0.08, 6.0, (0, 0, 3.0), M["white"], segs=8)
    k.sphere(0.16, (0, 0, 6.05), M["gold"], sub=1)
    k.box((1.4, 0.05, 0.9), (0.72, 0, 5.4), M["awning"], 0.02)
    return k


def carousel(M):
    k = Kit()
    R = 4.4
    k.cyl(R, 0.55, (0, 0, 0.28), M["pal"][4], segs=24)
    k.cyl(R + 0.15, 0.12, (0, 0, 0.6), M["white"], segs=24)
    k.cyl(1.0, 4.2, (0, 0, 2.7), M["pal"][1], segs=14)
    for i in range(6):  # mirror panels on the core
        a = i * math.pi / 3
        k.box((0.8, 0.12, 2.2), (math.cos(a) * 1.02, math.sin(a) * 1.02, 2.6), M["glass"], 0.04, rot=(0, 0, math.degrees(a) + 90))
    n = 8
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a) * (R - 1.0), math.sin(a) * (R - 1.0)
        yaw = math.degrees(a) + 90
        k.cyl(0.07, 4.4, (x, y, 2.8), M["gold"], segs=8)
        c = (M["white"], M["pal"][5], M["pal"][3], M["cream"])[i % 4]
        hz = 1.5 + (i % 2) * 0.35
        fwd = Vector((math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0))
        k.box((1.3, 0.5, 0.55), (x, y, hz), c, 0.18, rot=(0, 0, yaw - 90))
        hx, hy = x + fwd.x * 0.6, y + fwd.y * 0.6
        k.box((0.32, 0.36, 0.7), (hx, hy, hz + 0.4), c, 0.12, rot=(0, 0, yaw - 90))
        k.box((0.5, 0.3, 0.3), (hx + fwd.x * 0.18, hy + fwd.y * 0.18, hz + 0.75), c, 0.1, rot=(0, 0, yaw - 90))
        k.box((0.12, 0.34, 0.25), (hx - fwd.x * 0.05, hy - fwd.y * 0.05, hz + 0.6), M["pal"][1], 0.03, rot=(0, 0, yaw - 90))
        for s in (-0.4, 0.4):
            k.box((0.13, 0.13, 0.6), (x + fwd.x * s, y + fwd.y * s, hz - 0.45), c, 0.04)
        k.box((0.45, 0.54, 0.12), (x, y, hz + 0.32), M["pal"][0], 0.04, rot=(0, 0, yaw - 90))
    k.cyl(R + 0.3, 0.4, (0, 0, 5.05), M["white"], segs=24)
    k.striped_cone(R + 0.5, 1.9, (0, 0, 5.3), M["pal"][0], M["white"], segs=16)
    k.sphere(0.35, (0, 0, 7.35), M["gold"], sub=2)
    k.cyl(0.05, 1.3, (0, 0, 7.9), M["white"], segs=6)
    k.tri(0.9, 0.55, (0.45, 0, 8.5), M["pal"][3], yaw=0)
    for i in range(24):
        a = 2 * math.pi * i / 24
        k.sphere(0.13, (math.cos(a) * (R + 0.55), math.sin(a) * (R + 0.55), 4.65), M["bulb"], sub=1)
    return k


def swing_ride(M):
    k = Kit()
    k.cyl(2.2, 0.5, (0, 0, 0.25), M["pal"][3], segs=16)
    k.cyl(0.55, 9.0, (0, 0, 4.9), M["white"], segs=12)
    for i in range(6):
        k.cyl(0.6, 0.18, (0, 0, 1.5 + i * 1.4), M["pal"][i % 2], segs=12)
    k.cyl(4.6, 0.45, (0, 0, 9.4), M["pal"][1], segs=20)
    k.striped_cone(4.9, 1.6, (0, 0, 9.65), M["pal"][3], M["white"], segs=16)
    k.sphere(0.32, (0, 0, 11.35), M["gold"], sub=2)
    n = 12
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a) * 4.2, math.sin(a) * 4.2
        k.box((0.04, 0.04, 4.2), (x * 1.06, y * 1.06, 7.1), M["metal"], 0.0, rot=(0, 0, 0))
        k.box((0.55, 0.5, 0.12), (x * 1.12, y * 1.12, 4.95), M["pal"][i % 6], 0.05, rot=(0, 0, math.degrees(a)))
        k.box((0.12, 0.5, 0.45), (x * 1.18, y * 1.18, 5.2), M["pal"][i % 6], 0.04, rot=(0, 0, math.degrees(a)))
        k.sphere(0.12, (math.cos(a) * 4.7, math.sin(a) * 4.7, 9.1), M["bulb"], sub=1)
    k.box((5.0, 0.12, 1.0), (0, -3.2, 0.5), M["white"], 0.04)  # low fence in front
    return k


def string_lights(M, p0, p1, sag=1.2, bunting=False):
    k = Kit()
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    n = max(4, int(L / 1.0))
    yaw = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))
    prev = None
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        if prev is not None:
            mid = (prev + p) / 2
            seg = (p - prev).length
            pitch = math.degrees(math.atan2(p.z - prev.z, math.hypot(p.x - prev.x, p.y - prev.y)))
            k.box((seg, 0.05, 0.05), mid, M["metal"], 0.0, rot=(0, -pitch, yaw))
        if 0 < i < n:
            if bunting:
                k.tri(0.7, 0.85, (p.x, p.y, p.z - 0.03), M["pal"][i % 6], yaw=yaw)
            else:
                k.sphere(0.16, (p.x, p.y, p.z - 0.22), M["bulb"], sub=1)
        prev = p
    return k


def light_pole(M, h=8.0):
    k = Kit()
    k.cyl(0.2, h, (0, 0, h / 2), M["metal"], segs=10)
    k.sphere(0.32, (0, 0, h + 0.1), M["pal"][1], sub=1)
    return k


def fountain(M):
    k = Kit()
    k.cyl(3.4, 0.75, (0, 0, 0.38), M["stone"], segs=24)
    k.cyl(3.55, 0.2, (0, 0, 0.82), M["stone2"], segs=24)
    k.cyl(3.0, 0.1, (0, 0, 0.7), M["water"], segs=24)
    k.cyl(0.6, 2.0, (0, 0, 1.5), M["stone"], segs=12)
    k.cyl(1.5, 0.35, (0, 0, 2.6), M["stone"], segs=16, r2=0.9)
    k.cyl(1.35, 0.06, (0, 0, 2.78), M["water"], segs=16)
    k.cyl(0.3, 1.0, (0, 0, 3.2), M["stone"], segs=10)
    k.sphere(0.45, (0, 0, 3.85), M["water"], scale=(1, 1, 1.3), sub=2)
    k.cyl(1.45, 1.9, (0, 0, 1.75), M["water"], segs=16, r2=1.2, cap=False)  # falling sheet from the bowl
    for i in range(8):
        a = i * math.pi / 4
        k.sphere(0.22, (math.cos(a) * 3.45, math.sin(a) * 3.45, 1.0), M["stone2"], sub=1)
    return k


def pond(M):
    k = Kit()
    k.cyl(3.4, 0.08, (0, 0, 0.06), M["water"], segs=28)
    rnd = random.Random(5)
    for i in range(22):
        a = 2 * math.pi * i / 22
        r = 3.5 + rnd.random() * 0.2
        k.sphere(0.4 + rnd.random() * 0.2, (math.cos(a) * r, math.sin(a) * r * 0.9, 0.12), M["stone2"], scale=(1.2, 1, 0.6), sub=1)
    for i in range(4):
        a = i * 1.7
        k.cyl(0.45, 0.04, (math.cos(a) * 1.8, math.sin(a) * 1.4, 0.12), M["hedge"], segs=10)
    k.sphere(0.12, (math.cos(1.7) * 1.8, math.sin(1.7) * 1.4, 0.2), M["fl_p"], sub=1)
    for i in range(7):
        a = 3.6 + i * 0.12
        k.cyl(0.05, 1.3, (math.cos(a) * 3.0, math.sin(a) * 2.7, 0.65), M["leafdark"], segs=5)
    return k


def slab(M, sx, sy, h, m, bevel=0.06):
    k = Kit()
    k.box((sx, sy, h), (0, 0, h / 2), m, bevel)
    return k


def road_markings(M, L):
    k = Kit()
    n = int(L / 6)
    for i in range(n):
        k.box((2.6, 0.22, 0.02), (-L / 2 + 3 + i * 6, 0, 0.01), M["white"], 0.0)
    return k


def hill_dome(M):
    k = Kit()
    k.sphere(1.0, (0, 0, 0), M["hill"], scale=(1, 1, 1), sub=3)
    return k


# ------------------------------------------------------------------ placement
class Placer:
    def __init__(self, coll, blocked):
        self.coll = coll
        self.blocked = blocked  # list of (kind, data)
        self.meshes = {}
        self.objs = []

    def proto(self, key, fn):
        if key not in self.meshes:
            self.meshes[key] = fn().mesh("dress_" + key)
        return self.meshes[key]

    def free(self, x, y, r):
        for kind, d in self.blocked:
            if kind == "circle":
                cx, cy, cr = d
                if (x - cx) ** 2 + (y - cy) ** 2 < (r + cr) ** 2:
                    return False
            elif kind == "box":
                x0, y0, x1, y1 = d
                if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                    return False
            elif kind == "xlane":
                lx, half = d
                if abs(x - lx) < half + r:
                    return False
        return True

    def add(self, mesh, loc, yaw=0.0, scale=1.0, color=None, flat=False, r=None, check=True, tag=""):
        x, y = loc[0], loc[1]
        if check:
            rr = r if r is not None else max(mesh_radius(mesh) * (scale if isinstance(scale, (int, float)) else max(scale)), 0.3)
            if not self.free(x, y, rr):
                return None
        o = bpy.data.objects.new(f"dr_{tag or mesh.name}", mesh)
        self.coll.objects.link(o)
        o.location = (x, y, loc[2] if len(loc) > 2 else 0.0)
        o.rotation_euler = (0, 0, math.radians(yaw))
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        if color:
            o.color = (*srgb(color), 1)
        o["dress_flat"] = bool(flat)  # flat on the ground or far away: never in front of an actor
        self.objs.append(o)
        return o


_RAD = {}


def mesh_radius(me):
    if me.name not in _RAD:
        xs = [v.co for v in me.vertices]
        _RAD[me.name] = max((math.hypot(v.x, v.y) for v in xs), default=0.5)
    return _RAD[me.name]


def shot_blockers(args):
    """Actor marks, prop keys and crowd areas of EVERY shot next to this one (Three.js -> Blender: (x, -z))."""
    out = []
    d = os.path.dirname(os.path.abspath(args.shot))
    for f in sorted(glob.glob(os.path.join(d, "*.json"))):
        try:
            with open(f, encoding="utf-8") as fh:
                s = json.load(fh)
        except Exception:  # noqa: BLE001
            continue
        if not isinstance(s, dict) or "actors" not in s:
            continue
        for a in s.get("actors", []) + s.get("props", []):
            pts = [a.get("pos")] + [k.get("pos") for k in a.get("keys", []) if isinstance(k, dict)]
            for p in pts:
                if p and len(p) == 3:
                    out.append(("circle", (p[0], -p[2], 2.2)))
            pts = [p for p in pts if p and len(p) == 3]
            for p, q in zip(pts, pts[1:]):  # paths between keys
                n = int(math.dist((p[0], p[2]), (q[0], q[2])) / 1.5)
                for i in range(1, n):
                    t = i / n
                    out.append(("circle", (p[0] + (q[0] - p[0]) * t, -(p[2] + (q[2] - p[2]) * t), 2.2)))
        for c in s.get("crowd", []):
            if "area" in c:
                x0, z0, x1, z1 = c["area"]
                out.append(("box", (min(x0, x1) - 1, -max(z0, z1) - 1, max(x0, x1) + 1, -min(z0, z1) + 1)))
        for w in s.get("walkers", []):
            out.append(("xlane", (w["x"], 1.4 + w.get("jitter", 0.6) / 2)))
    return out


def existing_set_blockers():
    """The fair_corner set's own furniture (Blender coords, from build_assets.fair_set)."""
    b = []
    for x, y, h in [(-30, 40, 7), (-14, 44, 8), (20, 42, 7.5), (32, 36, 6.5), (-36, 26, 6), (36, 24, 7),
                    (-24, 46, 6), (8, 48, 8), (28, 50, 7), (-40, 40, 8), (42, 40, 7)]:
        b.append(("circle", (x, y, h * 0.45)))
    b.append(("box", (-26, -12, 26, 23)))          # stalls, wheel, plaza furniture, crowd
    b.append(("box", (-28.5, 33.4, 32.5, 34.6)))   # fence
    b.append(("box", (-9.5, 15.5, 11.5, 28.5)))    # wheel + platform
    b.append(("box", (-42, 0, -30, 12)))           # movie screen (l06)
    b.append(("box", (-4, -19, 40, -12)))          # truck road (l05)
    b.append(("circle", (-22, 6, 1.6))); b.append(("circle", (22, 7, 1.6))); b.append(("circle", (-21, 20, 1.6)))
    for x, y in PART1_CAMS:  # camera spots of the Part 1 shots outside the plaza (from their bakes): keep them free
        b.append(("circle", (x, y, 3.0)))
    return b


PART1_CAMS = [(-24, -18), (-24, -16), (-24, -14), (-24, -12), (-22, -20), (-22, -18), (-22, -16), (-22, -14), (-22, -12),
              (-4, -16), (-4, -14), (-4, -12), (0, -24), (0, -20), (0, -18), (0, -16), (0, -14), (0, -12), (2, -24),
              (2, -22), (2, -20), (2, -18), (2, -16), (2, -14), (4, -36), (4, -22), (4, -20), (4, -18), (4, -16),
              (6, -38), (6, -36), (14, 28), (16, -12), (18, -14), (18, -12)]


def build(M, P, rnd):
    stats = {}

    def cnt(k):
        stats[k] = stats.get(k, 0) + 1

    facade_cols = ["#f2d9b0", "#9fc3e8", "#f0b49a", "#c9d6c0", "#f2d27a", "#e8a9b8", "#b9e0d2", "#f5ecd9", "#d9c2e8",
                   "#f7c59f", "#a8d5a2", "#e6e0f8"]
    tall_cols = ["#e8916f", "#6fa3dc", "#f2cc8f", "#8cc5a5", "#a98ad8", "#f4a261", "#d9dde6", "#e6b8c8", "#7fc2c9"]

    def house_mesh(kind, w, d, fl, var):
        return P.proto(f"h_{kind}_{w}_{fl}_{var}", lambda: house(M, w, d, fl, kind, random.Random(f"{kind}/{w}/{fl}/{var}")))

    def row(x0, x1, ybase, yaw, kinds, depth=8, floors=(2, 3), gap=(0.4, 1.6), cols=facade_cols, along="x", tag="house"):
        """A row of houses along X (or Y) from x0 to x1; facade on the line ybase, front facing yaw."""
        x = x0
        while True:
            kind = rnd.choice(kinds)
            w = rnd.choice((7, 8, 9, 10)) if kind != "tall" else rnd.choice((10, 12, 14))
            fl = rnd.choice(floors) if kind != "tall" else rnd.choice((5, 6, 7, 8))
            if x + w > x1:
                break
            var = rnd.randrange(2)
            me = house_mesh(kind, w, depth, fl, var)
            cx = x + w / 2
            fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))))  # local -Y after yaw
            c = Vector((cx, ybase)) if along == "x" else Vector((ybase, cx))
            c = c - fwd * (depth / 2)
            col = rnd.choice(cols)
            if P.free(c.x, c.y, 1.0) and P.add(me, (c.x, c.y, 0), yaw=yaw, color=col, check=False, tag=tag):
                cnt(tag)
            x += w + rnd.uniform(*gap)

    # --- back street (behind the fence, past the old backdrop trees): road + curbs + sidewalks + markings
    road_y0, road_y1 = 52.0, 58.5
    for (x0, x1) in ((-130, 130),):
        L = x1 - x0
        P.add(P.proto("road_back", lambda: slab(M, L, road_y1 - road_y0, 0.05, M["asphalt"], 0.0)), ((x0 + x1) / 2, (road_y0 + road_y1) / 2, 0.0), flat=True, check=False, tag="road")
        P.add(P.proto("mark_back", lambda: road_markings(M, L)), ((x0 + x1) / 2, (road_y0 + road_y1) / 2, 0.05), flat=True, check=False, tag="mark")
        for yy, w in ((road_y0 - 1.6, 3.0), (road_y1 + 1.6, 3.0)):
            P.add(P.proto(f"walk_back_{w}", lambda: slab(M, L, w, 0.16, M["sidewalk"], 0.04)), ((x0 + x1) / 2, yy, 0), flat=True, check=False, tag="sidewalk")
        for yy in (road_y0 - 0.05, road_y1 + 0.05):
            P.add(P.proto("curb_back", lambda: slab(M, L, 0.3, 0.22, M["curb"], 0.05)), ((x0 + x1) / 2, yy, 0), flat=True, check=False, tag="curb")
    # side sidewalks along the walker lanes (x = +-27.7) and front street
    for sx in (-1, 1):
        P.add(P.proto("walk_side", lambda: slab(M, 3.6, 95, 0.12, M["sidewalk"], 0.04)), (sx * 27.8, 1.5, 0), flat=True, check=False, tag="sidewalk")
        P.add(P.proto("curb_side", lambda: slab(M, 0.3, 95, 0.2, M["curb"], 0.05)), (sx * 29.75, 1.5, 0), flat=True, check=False, tag="curb")
        P.add(P.proto("curb_side", lambda: slab(M, 0.3, 95, 0.2, M["curb"], 0.05)), (sx * 25.85, 1.5, 0), flat=True, check=False, tag="curb")
        # garden band between the lane and the side houses
        P.add(P.proto("lawn_side", lambda: slab(M, 13.0, 94, 0.07, M["grass"], 0.04)), (sx * 36.6, -1, 0), flat=True, check=False, tag="lawn")
    # back lawn between fence and street; front street
    P.add(P.proto("lawn_back", lambda: slab(M, 50, 14.0, 0.06, M["grass"], 0.04)), (0, 42.2, 0), flat=True, check=False, tag="lawn")
    for sx in (-1, 1):
        P.add(P.proto("lawn_back2", lambda: slab(M, 22, 14.0, 0.06, M["grass"], 0.04)), (sx * 41.5, 42.2, 0), flat=True, check=False, tag="lawn")
    P.add(P.proto("path_back", lambda: slab(M, 2.4, 14.6, 0.09, M["path"], 0.05)), (-2.0, 42.0, 0), flat=True, check=False, tag="path")
    fy0, fy1 = -54.0, -48.0
    P.add(P.proto("road_front", lambda: slab(M, 260, fy1 - fy0, 0.05, M["asphalt"], 0.0)), (0, (fy0 + fy1) / 2, 0), flat=True, check=False, tag="road")
    P.add(P.proto("mark_front", lambda: road_markings(M, 260)), (0, (fy0 + fy1) / 2, 0.05), flat=True, check=False, tag="mark")
    for yy in (fy0 - 1.6, fy1 + 1.6):
        P.add(P.proto("walk_back_3.0", lambda: slab(M, 260, 3.0, 0.16, M["sidewalk"], 0.04)), (0, yy, 0), flat=True, check=False, tag="sidewalk")
    for yy in (fy0 - 0.05, fy1 + 0.05):
        P.add(P.proto("curb_back", lambda: slab(M, 260, 0.3, 0.22, M["curb"], 0.05)), (0, yy, 0), flat=True, check=False, tag="curb")

    # --- house rows
    lane_gaps = [(-31.5, -24.0), (24.0, 31.5)]

    def segments(a, b):
        segs, cur = [], a
        for g0, g1 in lane_gaps:
            if g1 <= a or g0 >= b:
                continue
            if g0 > cur:
                segs.append((cur, g0))
            cur = max(cur, g1)
        if cur < b:
            segs.append((cur, b))
        return segs

    for a, b in segments(-100, 100):
        row(a + 0.5, b - 0.5, road_y1 + 3.4, 0, ["gable", "gable", "gable_balcony", "shop", "shop"], tag="house_back")
    for a, b in segments(-120, 120):
        row(a + 1, b - 1, 80.0, 0, ["tall", "tall", "shop", "gable_balcony"], depth=10, floors=(3, 4), cols=tall_cols, gap=(1.0, 3.0), tag="tall_back")
    for a, b in segments(-100, 100):
        row(a + 0.5, b - 0.5, fy0 - 3.4, 180, ["gable", "shop", "shop", "gable_balcony"], tag="house_front")
    for a, b in segments(-120, 120):
        row(a + 1, b - 1, -78.0, 180, ["tall", "tall", "gable_balcony"], depth=10, cols=tall_cols, gap=(1.0, 3.0), tag="tall_front")
    # side rows (facing the fair), between front street and back street
    row(-44, 46, 44.0, -90, ["gable", "gable_balcony", "shop"], along="y", tag="house_side")   # right side: x = 44, faces -x
    row(-44, 46, -44.0, 90, ["gable", "gable_balcony", "shop"], along="y", tag="house_side")   # left side
    row(-70, 46, 62.0, -90, ["tall", "tall", "gable_balcony"], depth=10, cols=tall_cols, gap=(1.0, 4.0), along="y", tag="tall_side")
    row(-70, 46, -62.0, 90, ["tall", "tall", "gable_balcony"], depth=10, cols=tall_cols, gap=(1.0, 4.0), along="y", tag="tall_side")

    # --- street furniture
    lampm = P.proto("lamp", lambda: lamp(M))
    benchm = P.proto("bench", lambda: bench(M))
    binm = P.proto("bin", lambda: bin_(M))
    planm = P.proto("planter", lambda: planter(M))
    for x in range(-96, 97, 14):
        for yy, yaw in ((road_y0 - 2.6, 0), (road_y1 + 2.6, 180)):
            P.add(lampm, (x + 0.5, yy, 0), tag="lamp") and cnt("lamp")
        if P.add(benchm, (x + 7.5, road_y0 - 2.4, 0), yaw=180, tag="bench"):
            cnt("bench")
            P.add(binm, (x + 9.4, road_y0 - 2.6, 0), tag="bin")
        P.add(planm, (x + 4.0, road_y1 + 2.4, 0), tag="planter") and cnt("planter")
    for x in range(-96, 97, 14):
        for yy in (fy0 - 2.6, fy1 + 2.6):
            P.add(lampm, (x + 3.5, yy, 0), tag="lamp") and cnt("lamp")
        P.add(benchm, (x + 10.5, fy1 + 2.4, 0), yaw=0, tag="bench") and cnt("bench")
        P.add(planm, (x + 7.0, fy0 - 2.4, 0), tag="planter")
    for sx in (-1, 1):  # side garden bands
        for y in range(-40, 48, 12):
            P.add(lampm, (sx * 30.4, y + 2, 0), tag="lamp") and cnt("lamp")
            if P.add(benchm, (sx * 31.2, y + 6.5, 0), yaw=sx * 90, tag="bench"):
                cnt("bench")
                P.add(binm, (sx * 31.0, y + 8.6, 0), tag="bin")

    # --- trees, hedges, flower beds, fences in the garden bands, back lawn, sidewalks
    trm = [P.proto(f"tree_r{h}", lambda h=h: tree_round(M, h)) for h in (6, 7.5, 9)]
    pim = [P.proto(f"tree_p{h}", lambda h=h: tree_pine(M, h)) for h in (7, 9)]
    bushm = P.proto("bush", lambda: bush(M))
    for x in range(-98, 99, 9):  # street trees on the back sidewalks (between the lamps)
        if abs(x) < 33 and abs(x) > 23:
            continue
        P.add(rnd.choice(trm), (x + rnd.uniform(-0.6, 0.6), road_y1 + 2.5, 0), yaw=rnd.uniform(0, 360), r=1.0, tag="tree") and cnt("tree")
    for sx in (-1, 1):
        for i in range(16):
            x = sx * rnd.uniform(32.5, 40.5)
            y = rnd.uniform(-46, 48)
            m = rnd.choice(trm + pim)
            P.add(m, (x, y, 0), yaw=rnd.uniform(0, 360), scale=rnd.uniform(0.85, 1.15), r=2.4, tag="tree") and cnt("tree")
        for i in range(14):
            P.add(bushm, (sx * rnd.uniform(31.5, 41.5), rnd.uniform(-46, 48), 0), yaw=rnd.uniform(0, 360), scale=rnd.uniform(0.8, 1.3), tag="bush") and cnt("bush")
        hm = P.proto("hedge6", lambda: hedge(M, 6.0))
        for y in range(-42, 46, 8):  # hedges in front of the side houses (gaps for paths)
            P.add(hm, (sx * 42.4, y + 3, 0), yaw=90, r=0.6, tag="hedge") and cnt("hedge")
        fbm = P.proto("flowerbed5", lambda: flowerbed(M, 5.0))
        for y in range(-38, 46, 16):
            P.add(fbm, (sx * 34.5, y + rnd.uniform(-2, 2), 0), yaw=90, r=1.2, tag="flowerbed") and cnt("flowerbed")
    fm = P.proto("fence8", lambda: fence(M, 8.0))
    for x in range(-60, 61, 8):  # picket fence along the back sidewalk (lawn side), gap at the path
        if -6 < x < 2 or 22 < abs(x) < 34:
            continue
        P.add(fm, (x, 49.0, 0), r=0.3, tag="fence") and cnt("fence")
    for (x, y) in [(-8, 38), (-20, 41), (2, 45), (15, 47), (-27, 48), (24, 38), (38, 46), (-46, 44), (46, 37)]:
        P.add(bushm, (x, y, 0), yaw=rnd.uniform(0, 360), scale=1.1, r=0.9, tag="bush") and cnt("bush")
    for (x, y) in [(-17, 37.5), (-5, 46), (5, 37.5), (16, 46.5), (-38, 36), (44, 44)]:
        P.add(rnd.choice(trm + pim), (x, y, 0), yaw=rnd.uniform(0, 360), r=1.6, tag="tree") and cnt("tree")
    P.add(P.proto("pond", lambda: pond(M)), (12.5, 40.0, 0), r=2.5, tag="pond") and cnt("pond")
    P.add(P.proto("flowerbed8", lambda: flowerbed(M, 8.0)), (-11, 36.2, 0), r=0.8, tag="flowerbed") and cnt("flowerbed")
    # front plaza: fountain + beds + benches
    P.add(P.proto("fountain", lambda: fountain(M)), (-15.0, -33.0, 0), r=3.6, tag="fountain") and cnt("fountain")
    for a in range(0, 360, 90):
        x, y = -15 + math.cos(math.radians(a + 45)) * 6.0, -33 + math.sin(math.radians(a + 45)) * 6.0
        P.add(P.proto("flowerbed3", lambda: flowerbed(M, 3.0)), (x, y, 0), yaw=a - 45, r=0.6, tag="flowerbed")
    for a in (0, 180):
        P.add(benchm, (-15 + math.cos(math.radians(a)) * 6.3, -33, 0), yaw=a + 90, r=0.6, tag="bench")
    P.add(P.proto("lawn_front", lambda: slab(M, 16, 10, 0.07, M["grass"], 0.04)), (14, -34, 0), flat=True, check=False, tag="lawn")
    for (x, y) in [(18, -30), (21, -37), (11, -38.5)]:
        P.add(rnd.choice(trm), (x, y, 0), yaw=rnd.uniform(0, 360), r=1.6, tag="tree")
    for (x, y) in [(-4, -38), (4, -40), (-24, -40), (22, -42)]:
        P.add(planm, (x, y, 0), tag="planter")

    # --- fair life (outside the crowd / action box)
    st = {kd: P.proto(f"stall_{kd}", lambda kd=kd: stall(M, kd)) for kd in ("popcorn", "balloons", "prizes", "candy")}
    for (x, y, yaw, kd, col) in [(-3.0, 30.5, 0, "popcorn", "#e94b3c"), (5.2, 30.5, 0, "balloons", "#39b6a6"),
                                 (-10.8, 31.0, 0, "candy", "#f17fb0"), (-5.0, -31.0, 180, "prizes", "#4f7fe0")]:
        if P.add(st[kd], (x, y, 0), yaw=yaw, color=col, r=1.8, tag="stall_" + kd):
            cnt("stall")
            P.add(P.proto("balloons6", lambda: balloon_bunch(M)), (x + 2.6, y - 1.6 if yaw == 0 else y + 1.6, 0), r=0.4, tag="balloons")
    P.add(P.proto("carousel", lambda: carousel(M)), (-19.2, 28.0, 0), yaw=15, r=4.6, tag="carousel") and cnt("carousel")
    P.add(P.proto("swing", lambda: swing_ride(M)), (21.0, 29.2, 0), yaw=-20, r=3.8, tag="swing") and cnt("swing")
    for (x, y, yaw) in [(-24.5, 31.5, 10), (-23.5, 25.0, -30), (24.8, 32.0, 80), (17.0, 32.6, 0), (-7.6, 32.6, 0)]:
        P.add(P.proto("hay", lambda: hay(M)), (x, y, 0), yaw=yaw, r=0.5, tag="hay") and cnt("hay")
    for (x, y, yaw) in [(9.0, 32.4, 10), (-15.0, 32.4, -15), (-25.0, 28.0, 40)]:
        P.add(P.proto("crates", lambda: crates(M)), (x, y, 0), yaw=yaw, r=0.6, tag="crates") and cnt("crates")
    for (x, y) in [(-16, -22), (-9, -24.5), (16, -23), (22, -26), (-22, -27)]:
        P.add(P.proto("picnic", lambda: picnic(M)), (x, y, 0), yaw=rnd.uniform(-20, 20), r=1.4, tag="picnic") and cnt("picnic")
    for (x, y) in [(-12.5, -21.0), (19.0, -21.5)]:
        P.add(P.proto("balloons6", lambda: balloon_bunch(M)), (x, y, 0), r=0.4, tag="balloons")
    fp = P.proto("flagpole", lambda: flagpole(M))
    for (x, y, col) in [(-25.0, 23.8, "#e94b3c"), (-14.0, 32.8, "#f6b83c"), (25.0, 24.0, "#4f7fe0"), (0.8, 32.8, "#a45fd8"), (-20, -19, "#39b6a6"), (20, -19.5, "#f17fb0")]:
        P.add(fp, (x, y, 0), yaw=rnd.uniform(0, 360), color=None, r=0.3, tag="flag") and cnt("flagpole")
    # string lights + bunting over the back stall row (high, behind the wheel)
    poles = [(-24.0, 22.8), (-8.0, 33.2), (9.5, 33.2), (24.5, 22.8)]
    lp = P.proto("lightpole", lambda: light_pole(M, 7.5))
    for (x, y) in poles:
        P.add(lp, (x, y, 0), r=0.3, check=False, tag="lightpole")
    for i, (a, b) in enumerate(zip(poles, poles[1:])):
        for bunt in (False, True):
            p0 = (a[0], a[1], 7.4 if not bunt else 6.9)
            p1 = (b[0], b[1], 7.4 if not bunt else 6.9)
            me = P.proto(f"lights_{i}_{bunt}", lambda p0=p0, p1=p1, bunt=bunt: string_lights(M, p0, p1, 1.3, bunt))
            P.add(me, (0, 0, 0), r=0.1, check=False, tag="stringlights")
            cnt("string")

    # --- far: ring of trees and hills all round (behind every street)
    rf = random.Random(SEED + 9)
    far = [P.proto(f"tree_far{h}", lambda h=h: tree_round(M, h, sub=1)) for h in (6, 8)] + pim + pim
    for i in range(150):
        a = rf.uniform(0, 2 * math.pi)
        r = rf.uniform(105, 170)
        x, y = math.cos(a) * r, math.sin(a) * r + 10
        m = rf.choice(far)
        P.add(m, (x, y, 0), yaw=rf.uniform(0, 360), scale=rf.uniform(1.4, 2.4), check=False, flat=True, tag="tree_far")
    hd = P.proto("hill", lambda: hill_dome(M))
    for i in range(9):
        a = math.radians(-90 + i * 40 + rf.uniform(-8, 8))
        r = rf.uniform(220, 260)
        P.add(hd, (math.cos(a) * r, math.sin(a) * r + 20, -8), yaw=rf.uniform(0, 360),
              scale=(rf.uniform(70, 110), rf.uniform(55, 80), rf.uniform(22, 34)), check=False, flat=True, tag="hill_far")
    return stats


# ------------------------------------------------------------------ keep the view to the actors clear
def mat3(e):
    M = Matrix(((e[0], e[3], e[6], e[9]), (e[1], e[4], e[7], e[10]), (e[2], e[5], e[8], e[11]), (0, 0, 0, 1)))
    return C @ M @ CI


def world_aabb(o, M=None):
    M = M or o.matrix_world
    pts = [M @ Vector(c) for c in o.bound_box]
    return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))


def corners(lo, hi):
    return [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]


def clear_sightlines(scene, data, dress_objs, set_root_names, step=4):
    """Remove dressing that sits between the camera and any actor / moving prop in any sampled baked frame."""
    meta = data.get("meta", {})
    objs = {o.name: o for o in bpy.data.objects}
    moving = [objs.get(n) for n in data["moving"]]
    dress = set(o.name for o in dress_objs)
    mov_names = set(data["moving"])

    def in_set(o):
        while o is not None:
            if o.name in set_root_names:
                return True
            o = o.parent
        return False
    groups = {}  # subject id -> [mesh objects]
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name in dress or o.name in ("Plaza", "Grass") or o.name.startswith("fx_") or in_set(o):
            continue
        aid = (meta.get(o.name) or {}).get("actor")
        if aid is None:  # a prop: group by its nearest moving ancestor (static non-set meshes are skipped)
            p = o
            while p is not None and p.name not in mov_names:
                p = p.parent
            if p is None:
                continue
            aid = "prop:" + p.name
        groups.setdefault(aid, []).append(o)
    W, H = scene.render.resolution_x, scene.render.resolution_y
    asp = W / H
    frames = data["frames"]
    idx = list(range(0, len(frames), step))
    if frames and idx[-1] != len(frames) - 1:
        idx.append(len(frames) - 1)
    boxes = {o.name: (world_aabb(o, o.matrix_basis), o) for o in dress_objs if not o.get("dress_flat")}
    kill = {}
    for fi in idx:
        F = frames[fi]
        for o, e in zip(moving, F["m"]):
            if o is not None:
                o.matrix_basis = mat3(e)
        bpy.context.view_layer.update()
        cam = F["cam"]
        q = Quaternion((cam["quat"][3], *cam["quat"][:3]))
        Mc = C @ Matrix.LocRotScale(Vector(cam["pos"]), q, Vector((1, 1, 1)))
        V = Mc.inverted()
        ty = math.tan(math.radians(cam["fov"]) / 2)
        tx = ty * asp

        def proj(p):
            c = V @ p
            d = -c.z
            return d, (c.x / (d * tx) if d > 1e-3 else 0), (c.y / (d * ty) if d > 1e-3 else 0)
        subj = []
        for aid, parts in groups.items():
            lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
            for o in parts:
                a, b = world_aabb(o)
                lo = Vector(map(min, lo, a)); hi = Vector(map(max, hi, b))
            if (hi - lo).length > 30 or (hi - lo).length < 0.05:
                continue
            ps = [proj(p) for p in corners(lo, hi)]
            if min(p[0] for p in ps) < 0.2:
                continue
            x0, x1 = min(p[1] for p in ps), max(p[1] for p in ps)
            y0, y1 = min(p[2] for p in ps), max(p[2] for p in ps)
            if x1 < -1 or x0 > 1 or y1 < -1 or y0 > 1:
                continue
            dmax = max(p[0] for p in ps)
            is_walker = aid.startswith("walk")
            if is_walker and dmax > 22:
                continue
            if aid.startswith("crowd") and dmax > 45:
                continue
            # in the way = nearer than the subject's near side (main actors / props: with a margin into their box)
            dmin_s = min(p[0] for p in ps)
            dlim = dmin_s if (is_walker or aid.startswith("crowd")) else dmin_s + 0.35 * (dmax - dmin_s)
            subj.append((max(x0, -1), min(x1, 1), max(y0, -1), min(y1, 1), dlim, aid))
        if not subj:
            continue
        def test(lo, hi):
            """(reason, depth) if this box is in front of the lens or in front of a subject, else None."""
            cs = [V @ p for p in corners(lo, hi)]
            # outside the view frustum (all corners beyond one of its planes)?
            if all(-c.z < 0.05 for c in cs) or all(c.x < c.z * tx for c in cs) or all(c.x > -c.z * tx for c in cs) \
                    or all(c.y < c.z * ty for c in cs) or all(c.y > -c.z * ty for c in cs):
                return None
            ps = [proj(p) for p in corners(lo, hi)]
            if any(p[0] <= 0.05 for p in ps):  # visible and reaching behind the lens: it is in the foreground
                x0, x1, y0, y1, dmin = -2, 2, -2, 2, 0.0
            else:
                x0, x1 = min(p[1] for p in ps), max(p[1] for p in ps)
                y0, y1 = min(p[2] for p in ps), max(p[2] for p in ps)
                dmin = min(p[0] for p in ps)
            if x1 < -1 or x0 > 1 or y1 < -1 or y0 > 1:
                return None
            if dmin < 4.0:  # anything right in front of the lens
                return ("lens", dmin)
            m = 0.04
            for sx0, sx1, sy0, sy1, dlim, aid in subj:
                if dmin < dlim and x0 < sx1 + m and x1 > sx0 - m and y0 < sy1 + m and y1 > sy0 - m:
                    return (aid, dmin)
            return None

        for name, ((lo, hi), o) in boxes.items():
            if name in kill or test(lo, hi) is None:
                continue
            # the whole object's box is in the way: check its parts' boxes (a ride's box is mostly air)
            parts = PARTS.get(o.data.name)
            Mo = o.matrix_basis
            for plo, phi in (parts or [(lo, hi)]):
                if parts:
                    plo, phi = world_aabb_pts([Mo @ c for c in corners(plo, phi)])
                hit = test(plo, phi)
                if hit:
                    kill[name] = (hit[0], F["f"], round(hit[1], 1))
                    break
    return kill


# ------------------------------------------------------------------ entry point
def dress(scene, data, args):
    import time
    t0 = time.time()
    rnd = random.Random(SEED)
    _MATS.clear()
    PARTS.clear()
    M = materials()
    coll = bpy.data.collections.new("SetDress")
    scene.collection.children.link(coll)
    meta = data.get("meta", {})
    set_roots = {n for n, v in meta.items() if v.get("orig") == "set"}
    # old flat backdrop houses + window grid + stadium go (the new town replaces them); hills move back
    removed = []
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.data.materials:
            continue
        mn = o.data.materials[0].name.split(".")[0] if o.data.materials[0] else ""
        if mn in ("bld0", "bld1", "bld2", "bld3", "bld4", "window", "stadium"):
            removed.append(mn)
            bpy.data.objects.remove(o)
        elif mn == "hill":
            o.location.y += 45.0
            o.scale.x *= 1.25
    blocked = existing_set_blockers() + shot_blockers(args)
    P = Placer(coll, blocked)
    stats = build(M, P, rnd)
    kill = clear_sightlines(scene, data, P.objs, set_roots)
    for name, why in sorted(kill.items()):
        o = bpy.data.objects.get(name)
        if o is not None:
            bpy.data.objects.remove(o)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects)
    print(f"set dress: {len(coll.objects)} objects ({len(P.meshes)} prefab meshes, {tris / 1e3:.0f}k tris), "
          f"replaced {sorted(set(removed))}, {stats}; built in {time.time() - t0:.1f} s")
    if kill:
        print(f"set dress: removed {len(kill)} in the camera's way: "
              + ", ".join(f"{n}({w[0]}@f{w[1]:.0f})" for n, w in sorted(kill.items())))
    return kill
