"""Seamless city zoom loop ("in this town there's a town"), Blender version of web/droste.js + web/loopcity.js.

The camera dives into the yellow hydrant; the hydrant's opening shows the SAME city at 1/k scale, and the dive ends
exactly on the start frame, so the clip loops forever with no cut.

How the miniature is made: the opening is a holdout disc (alpha 0). Each frame is rendered at three levels, deepest
first: level L uses the camera c_L = Minv^L(c0), where M(x) = T + x / k is the similarity that maps the full city onto
the opening (T = centre of the opening) and Minv(x) = (x - T) k. A render of the full-size city from c_L looks exactly
like the 1/k copy seen from c_{L-1} (same sun direction, same sky, path-traced light and shadows are scale-free), so
level L is pasted into the hole of level L-1 pixel for pixel (border renders: only the hole's box is rendered).
Level 2's opening is always under a pixel, so it shows a flat fallback colour.

Camera path: c0(u) = F + (P0 - F) k^-u, u in [0, 1], fixed orientation, F = T k / (k - 1) the fixed point of M.
Then c0(u + 1) = M(c0(u)): constant zoom speed, and c0(1) = M(P0) gives the start frame again.

The kid (cast v2) and the crowd come from the Three.js bake (blender/bake_shot.js) of shots/loop/city_loop_v2.json;
the city and hydrant are built here (Three.js layout coordinates, converted (x, y, z) -> (x, -z, y)).

  python blender/loop_city.py --shot shots/loop/city_loop_v2.json --out DIR [--frames 0-52] [--res 0.5]
         [--samples 48] [--engine cycles|eevee] [--save-blend FILE]
Writes DIR/L{0,1,2}_{frame:04d}.exr (RGBA half float, scene-linear, premultiplied; aerial haze from the mist pass) +
DIR/meta.json (per frame: level borders, depth normalisation). shots/loop/composite_v2.py does the rest.
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import eevee_shot as ES  # noqa: E402  (helpers: hexrgb, use_nodes, setp, Replay, C)

hexrgb, setp, use_nodes = ES.hexrgb, ES.setp, ES.use_nodes
C = ES.C

# ------------------------------------------------------------------ layout (same grid as web/loopcity.js)
ROAD_W, PITCH = 12.0, 50.0
XROADS = [-8.5 + (i - 5) * PITCH for i in range(11)]
ZROADS = [22 - (i - 5) * PITCH for i in range(11)]
TOP, HOLE = 3.7, 1.5


# ------------------------------------------------------------------ geometry kit (Three.js coords, y up)
def _cube():
    v = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], float)
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, np.array(f)


CUBE_V, CUBE_F = _cube()


def euler_xyz(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rx @ Ry @ Rz  # Three.js Euler order 'XYZ'


class Kit:
    """Collects geometry per material key; one merged mesh object per material at the end."""

    def __init__(self):
        self.parts = {}  # key -> [ (V (n,3), F (m,k)) ]

    def mesh(self, key, V, F):
        self.parts.setdefault(key, []).append((np.asarray(V, float), F if isinstance(F, np.ndarray) else list(F)))

    def box(self, key, x0, y0, z0, x1, y1, z1):
        lo, hi = np.minimum([x0, y0, z0], [x1, y1, z1]), np.maximum([x0, y0, z0], [x1, y1, z1])
        self.mesh(key, (CUBE_V + 0.5) * (hi - lo) + lo, CUBE_F)

    def rbox(self, key, pos, rot, scale):
        V = (CUBE_V * np.asarray(scale)) @ euler_xyz(*rot).T + np.asarray(pos)
        self.mesh(key, V, CUBE_F)

    def cyl(self, key, x, y0, z, r, h, n=16, r2=None):
        r2 = r if r2 is None else r2
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        bot = np.stack([x + r * np.cos(a), np.full(n, y0), z + r * np.sin(a)], 1)
        top = np.stack([x + r2 * np.cos(a), np.full(n, y0 + h), z + r2 * np.sin(a)], 1)
        V = np.concatenate([bot, top])
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.mesh(key, V, F + [tuple(range(n))[::-1], tuple(range(n, 2 * n))])

    def lathe(self, key, prof, n=96):
        """Surface of revolution round the y axis, prof = [(r, y), ...] bottom to top."""
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        V, F = [], []
        for r, y in prof:
            V += [(r * math.cos(t), y, r * math.sin(t)) for t in a]
        for j in range(len(prof) - 1):
            for i in range(n):
                p, q = j * n + i, j * n + (i + 1) % n
                F.append((p, p + n, q + n, q))
        self.mesh(key, V, F)

    def ico(self, key, x, y, z, r, sub=1, sy=1.0):
        V, F = ico_sphere(sub)
        self.mesh(key, V * [r, r * sy, r] + [x, y, z], F)

    def prism(self, key, x0, x1, z0, z1, y0, rise, along_x, over=0.5):
        """Gable roof volume (triangular prism) over [x0,x1]x[z0,z1] at eave height y0; ridge along x or z."""
        if along_x:
            x0, x1, zc = x0 - over, x1 + over, (z0 + z1) / 2
            z0, z1 = z0 - over, z1 + over
            V = [(x0, y0, z0), (x0, y0, z1), (x0, y0 + rise, zc), (x1, y0, z0), (x1, y0, z1), (x1, y0 + rise, zc)]
        else:
            z0, z1, xc = z0 - over, z1 + over, (x0 + x1) / 2
            x0, x1 = x0 - over, x1 + over
            V = [(x0, y0, z0), (x1, y0, z0), (xc, y0 + rise, z0), (x0, y0, z1), (x1, y0, z1), (xc, y0 + rise, z1)]
        F = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
        self.mesh(key, V, F)

    def build(self, coll, mats, smooth=()):
        objs = []
        for key, parts in self.parts.items():
            Vs, Fs, off = [], [], 0
            loops, starts, totals = [], [], []
            for V, F in parts:
                Vs.append(V)
                for f in F:
                    starts.append(len(loops)); totals.append(len(f)); loops.extend(int(i) + off for i in f)
                off += len(V)
            V = np.concatenate(Vs)
            Vb = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)  # Three -> Blender
            me = bpy.data.meshes.new(key)
            me.vertices.add(len(Vb)); me.vertices.foreach_set("co", Vb.astype(np.float32).ravel())
            me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", np.array(loops, np.int32))
            me.polygons.add(len(starts))
            me.polygons.foreach_set("loop_start", np.array(starts, np.int32))
            me.update(calc_edges=True)
            me.validate(clean_customdata=False)
            sm = any(key.startswith(s) for s in smooth)
            me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), sm, bool))
            me.materials.append(mats(key))
            ob = bpy.data.objects.new(key, me)
            coll.objects.link(ob)
            objs.append(ob)
        return objs


def ico_sphere(sub):
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    for _ in range(sub):
        mid, F2 = {}, []

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                p = V[a] + V[b]; V.append(p / np.linalg.norm(p)); mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F:
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    return np.array(V), np.array(F)


# ------------------------------------------------------------------ materials
def _nodes(m):
    use_nodes(m)
    nt = m.node_tree
    return nt, ES.bsdf_of(m)


def link(nt, a, b):
    nt.links.new(a, b)


def mix_rgb(nt, fac, a, b, blend="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
    if isinstance(fac, float):
        n.inputs["Factor"].default_value = fac
    else:
        link(nt, fac, n.inputs["Factor"])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, tuple):
            n.inputs[i].default_value = v
        else:
            link(nt, v, n.inputs[i])
    return n.outputs[2]


def math_n(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in ((0, a), (1, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            link(nt, v, n.inputs[i])
    return n.outputs[0]


def wall_uv(nt):
    """(x + y, z) in Blender coords: a running coordinate along any axis-aligned wall, and height."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); link(nt, tc.outputs["Object"], sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    link(nt, math_n(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]), comb.inputs[0])
    link(nt, sep.outputs["Z"], comb.inputs[1])
    return comb.outputs[0], tc, sep


def noise(nt, vec, scale, detail=4, rough=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    link(nt, vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def bump(nt, b, h, strength, dist=0.05):
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    link(nt, h, bp.inputs["Height"]); link(nt, bp.outputs["Normal"], b.inputs["Normal"])


def ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); cr = r.color_ramp
    while len(cr.elements) < len(stops):
        cr.elements.new(0.5)
    for e, (p, c) in zip(cr.elements, stops):
        e.position = p; e.color = hexrgb(c) if isinstance(c, str) else c
    link(nt, fac, r.inputs["Fac"])
    return r.outputs["Color"]


MATS = {}


def mat_for(key):
    if key in MATS:
        return MATS[key]
    kind, _, arg = key.partition(":")
    m = bpy.data.materials.new(key)
    nt, b = _nodes(m)
    setp(b.inputs["Specular IOR Level"], default_value=0.4)
    b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    if kind == "p":  # Roblox smooth plastic
        b.inputs["Base Color"].default_value = hexrgb(arg)
        b.inputs["Roughness"].default_value = 0.5
        bump(nt, b, noise(nt, obj, 9.0, 3), 0.04)
    elif kind == "pg":  # glossy plastic (car paint, signs)
        b.inputs["Base Color"].default_value = hexrgb(arg)
        b.inputs["Roughness"].default_value = 0.22
        setp(b.inputs["Coat Weight"], default_value=0.5)
        setp(b.inputs["Coat Roughness"], default_value=0.08)
    elif kind == "glow":
        b.inputs["Base Color"].default_value = hexrgb(arg)
        b.inputs["Emission Color"].default_value = hexrgb(arg)
        b.inputs["Emission Strength"].default_value = 1.5
    elif kind == "glass":  # windows: deep blue glass reflecting the sky, a little per-pane variation
        wv, _, _ = wall_uv(nt)
        v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 0.6; link(nt, wv, v.inputs["Vector"])
        col = ramp(nt, v.outputs["Color"], [(0.0, arg or "#2c4d78"), (1.0, "#5d8fc4")])
        link(nt, col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.08
        setp(b.inputs["Specular IOR Level"], default_value=0.9)
        setp(b.inputs["Coat Weight"], default_value=0.6)
        setp(b.inputs["Coat Roughness"], default_value=0.03)
    elif kind == "wall":  # painted render with a faint mottling
        n = noise(nt, obj, 0.35, 4)
        c0 = hexrgb(arg)
        link(nt, mix_rgb(nt, math_n(nt, "MULTIPLY", n, 0.25), c0, tuple(x * 0.82 for x in c0[:3]) + (1,)), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.8
        bump(nt, b, noise(nt, obj, 6.0, 5), 0.06)
    elif kind == "brickwall":  # brick facade in the palette colour (mortar lighter), varied bricks
        wv, _, _ = wall_uv(nt)
        br = nt.nodes.new("ShaderNodeTexBrick")
        c0 = hexrgb(arg)
        br.inputs["Color1"].default_value = c0
        br.inputs["Color2"].default_value = tuple(x * 0.72 for x in c0[:3]) + (1,)
        br.inputs["Mortar"].default_value = hexrgb("#d8d2c8")
        br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.035
        br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 0.42
        br.inputs["Bias"].default_value = 0.0
        link(nt, wv, br.inputs["Vector"])
        link(nt, br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
        bump(nt, b, math_n(nt, "SUBTRACT", 1.0, br.outputs["Fac"]), -0.35, 0.04)
    elif kind == "grass":  # lawn: two greens, patchy variation, fine speckle, mown stripes
        big = noise(nt, obj, 0.025, 5, 0.6)
        mid = noise(nt, obj, 0.12, 4)
        fine = noise(nt, obj, 2.2, 6, 0.7)
        blade = noise(nt, obj, 14.0, 3, 0.8)
        f = math_n(nt, "ADD", math_n(nt, "MULTIPLY", big, 0.7), math_n(nt, "MULTIPLY", mid, 0.5))
        f = math_n(nt, "ADD", f, math_n(nt, "MULTIPLY", fine, 0.35))
        f = math_n(nt, "ADD", f, math_n(nt, "MULTIPLY", math_n(nt, "SUBTRACT", blade, 0.5), 0.45))
        col = ramp(nt, math_n(nt, "SUBTRACT", f, 0.35), [(0.20, "#285e1a"), (0.48, "#387e25"), (0.70, "#48932d"), (0.88, "#68a83c")])
        dots = nt.nodes.new("ShaderNodeTexVoronoi"); dots.inputs["Scale"].default_value = 0.9; link(nt, obj, dots.inputs["Vector"])
        spot = math_n(nt, "LESS_THAN", dots.outputs["Distance"], 0.06)
        col = mix_rgb(nt, math_n(nt, "MULTIPLY", spot, 0.7), col, hexrgb("#24551a"))
        link(nt, col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.95
        setp(b.inputs["Specular IOR Level"], default_value=0.25)
        bump(nt, b, math_n(nt, "ADD", fine, math_n(nt, "MULTIPLY", blade, 0.6)), 0.45, 0.06)
    elif kind == "asphalt":
        n1 = noise(nt, obj, 0.06, 4); n2 = noise(nt, obj, 3.5, 6, 0.8)
        f = math_n(nt, "ADD", math_n(nt, "MULTIPLY", n1, 0.6), math_n(nt, "MULTIPLY", n2, 0.4))
        link(nt, ramp(nt, f, [(0.3, "#3a3b41"), (0.55, "#47484f"), (0.75, "#55565d")]), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.88
        bump(nt, b, n2, 0.25, 0.05)
    elif kind == "pavers":  # sidewalk: warm-grey brick pavers, dark joints, a few darker stones
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Color1"].default_value = hexrgb("#b4aea3"); br.inputs["Color2"].default_value = hexrgb("#968f84")
        br.inputs["Mortar"].default_value = hexrgb("#57514a")
        br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.05
        br.inputs["Brick Width"].default_value = 1.1; br.inputs["Row Height"].default_value = 0.55
        link(nt, obj, br.inputs["Vector"])
        n = noise(nt, obj, 0.5, 3)
        col = mix_rgb(nt, math_n(nt, "MULTIPLY", n, 0.3), br.outputs["Color"], hexrgb("#8f877c"))
        link(nt, col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
        bump(nt, b, math_n(nt, "SUBTRACT", 1.0, br.outputs["Fac"]), -0.5, 0.04)
    elif kind == "concrete":
        n = noise(nt, obj, 1.5, 5)
        link(nt, mix_rgb(nt, math_n(nt, "MULTIPLY", n, 0.35), hexrgb(arg or "#cfccc4"), hexrgb("#a8a49c")), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.8
        bump(nt, b, n, 0.1)
    elif kind == "roofmem":  # flat roof membrane with seams
        wv, tcn, sep = wall_uv(nt)
        wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 0.12
        wave.wave_profile = "SAW"; link(nt, obj, wave.inputs["Vector"])
        n = noise(nt, obj, 0.4, 4)
        c0 = hexrgb(arg or "#b8bcc4")
        col = mix_rgb(nt, math_n(nt, "MULTIPLY", n, 0.3), c0, tuple(x * 0.8 for x in c0[:3]) + (1,))
        link(nt, col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.75
        bump(nt, b, wave.outputs["Fac"], 0.05)
    elif kind == "shingle":  # gable roof tiles: rows of shingles in the roof colour
        br = nt.nodes.new("ShaderNodeTexBrick")
        c0 = hexrgb(arg)
        br.inputs["Color1"].default_value = c0; br.inputs["Color2"].default_value = tuple(x * 0.8 for x in c0[:3]) + (1,)
        br.inputs["Mortar"].default_value = tuple(x * 0.55 for x in c0[:3]) + (1,)
        br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.04
        br.inputs["Brick Width"].default_value = 1.2; br.inputs["Row Height"].default_value = 0.5
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); link(nt, obj, sep.inputs[0])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        link(nt, math_n(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]), comb.inputs[0]); link(nt, sep.outputs["Z"], comb.inputs[1])
        link(nt, comb.outputs[0], br.inputs["Vector"])
        link(nt, br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.7
        bump(nt, b, br.outputs["Fac"], 0.3, 0.05)
    elif kind == "leaf":  # foliage: colour + clumpy noise, darker inside
        n = noise(nt, obj, 1.6, 4)
        c0 = hexrgb(arg)
        link(nt, mix_rgb(nt, n, tuple(x * 0.7 for x in c0[:3]) + (1,), tuple(min(1, x * 1.25) for x in c0[:3]) + (1,)), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.75
        bump(nt, b, noise(nt, obj, 5.0, 3), 0.3)
    elif kind == "water":
        b.inputs["Base Color"].default_value = hexrgb("#1f7fc0")
        b.inputs["Roughness"].default_value = 0.05
        setp(b.inputs["Coat Weight"], default_value=1.0)
        bump(nt, b, noise(nt, obj, 1.2, 3), 0.15)
    elif kind == "hydrant":  # glossy yellow plastic, clear coat
        b.inputs["Base Color"].default_value = hexrgb(arg or "#ffc417")
        b.inputs["Roughness"].default_value = 0.3
        setp(b.inputs["Specular IOR Level"], default_value=0.6)
        setp(b.inputs["Coat Weight"], default_value=0.8)
        setp(b.inputs["Coat Roughness"], default_value=0.05)
        setp(b.inputs["Subsurface Weight"], default_value=0.05)
    elif kind == "portal":  # the opening: holdout (alpha 0), filled by the next level in compositing
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        link(nt, nt.nodes.new("ShaderNodeHoldout").outputs[0], out.inputs["Surface"])
    elif kind == "flat":  # deepest level's opening (always under a pixel): plain average city colour
        b.inputs["Base Color"].default_value = hexrgb(arg)
        b.inputs["Roughness"].default_value = 0.9
    MATS[key] = m
    return m


# ------------------------------------------------------------------ the city
def build_city(seed=7):
    R = random.Random(seed)
    pick = R.choice
    K = Kit()
    XR, ZR, half, SW = XROADS, ZROADS, ROAD_W / 2, 3.5
    xLo, xHi, zLo, zHi = XR[0] - 30, XR[-1] + 30, ZR[-1] - 30, ZR[0] + 30
    # ---- ground
    K.box("grass", -1400, -0.4, -1400, 1400, 0.0, 1400)
    for x in XR:
        K.box("asphalt", x - half, -0.04, zLo, x + half, 0.06, zHi)
    for z in ZR:
        K.box("asphalt", xLo, -0.03, z - half, xHi, 0.07, z + half)
    xs, zs = [xLo - half, *XR, xHi + half], [zHi + half, *ZR, zLo - half]
    KH = 0.3  # kerb height

    def walk(x0, z0, x1, z1):  # sidewalk slab with a concrete kerb on the road side(s)
        K.box("pavers", x0, 0.0, z0, x1, KH, z1)
    for i in range(len(xs) - 1):
        for z in ZR:
            for s in (-1, 1):
                a, b = (z - half - SW, z - half) if s < 0 else (z + half, z + half + SW)
                walk(xs[i] + half, a, xs[i + 1] - half, b)
                kz = z - half if s < 0 else z + half
                K.box("concrete:#d9d6cf", xs[i] + half, 0.0, kz - 0.35 if s < 0 else kz, xs[i + 1] - half, KH + 0.02, kz if s < 0 else kz + 0.35)
    for j in range(len(zs) - 1):
        for x in XR:
            for s in (-1, 1):
                a, b = (x - half - SW, x - half) if s < 0 else (x + half, x + half + SW)
                walk(a, zs[j + 1] + half + SW, b, zs[j] - half - SW)
                kx = x - half if s < 0 else x + half
                K.box("concrete:#d9d6cf", kx - 0.35 if s < 0 else kx, 0.0, zs[j + 1] + half + SW, kx if s < 0 else kx + 0.35, KH + 0.02, zs[j] - half - SW)
        # corner squares where walks meet
    for x in XR:
        for z in ZR:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    ax, bx = (x - half - SW, x - half) if sx < 0 else (x + half, x + half + SW)
                    az, bz = (z - half - SW, z - half) if sz < 0 else (z + half, z + half + SW)
    # ---- road markings: double yellow centre lines, white dashes, zebra crossings, stop bars
    Wm = "p:#f2efe6"
    Ym = "p:#f2c230"
    for x in XR:
        z = zLo
        while z < zHi:
            if not any(abs(z + 2 - zz) < half + 5 for zz in ZR):
                for dx in (-3.0, 3.0):
                    K.box(Wm, x + dx - 0.15, 0.06, z, x + dx + 0.15, 0.09, z + 3.5)
            z += 7
        for zz0, zz1 in zip([zLo, *[zz + half + 4.2 for zz in sorted(ZR)]], [*[zz - half - 4.2 for zz in sorted(ZR)], zHi]):
            if zz1 > zz0:
                for dx in (-0.32, 0.32):
                    K.box(Ym, x + dx - 0.12, 0.06, zz0, x + dx + 0.12, 0.095, zz1)
    for z in ZR:
        x = xLo
        while x < xHi:
            if not any(abs(x + 2 - xx) < half + 5 for xx in XR):
                for dz in (-3.0, 3.0):
                    K.box(Wm, x, 0.07, z + dz - 0.15, x + 3.5, 0.1, z + dz + 0.15)
            x += 7
        for xx0, xx1 in zip([xLo, *[xx + half + 4.2 for xx in XR]], [*[xx - half - 4.2 for xx in XR], xHi]):
            if xx1 > xx0:
                for dz in (-0.32, 0.32):
                    K.box(Ym, xx0, 0.07, z + dz - 0.12, xx1, 0.105, z + dz + 0.12)
    for x in XR:
        for z in ZR:
            for i in range(-4, 5):  # zebra crossings on all four sides of the junction
                for s in (-1, 1):
                    K.box(Wm, x + i * 1.3 - 0.42, 0.07, z + s * (half + 0.5), x + i * 1.3 + 0.42, 0.115, z + s * (half + 3.7))
                    K.box(Wm, x + s * (half + 0.5), 0.07, z + i * 1.3 - 0.42, x + s * (half + 3.7), 0.115, z + i * 1.3 + 0.42)

    # ---- props
    TREE_G = ["#3f9a35", "#4caf3c", "#2f8a3a", "#5cb848", "#3a8f2a"]

    def tree(x, z, s=1.0, kind=None, y0=0.0):
        kind = kind or pick(["round", "round", "pine", "block"])
        c = "leaf:" + pick(TREE_G)
        K.cyl("p:#6e4a2c", x, y0, z, 0.38 * s, 3.4 * s, 8, 0.3 * s)
        if kind == "round":
            K.ico(c, x, y0 + 4.9 * s, z, 2.5 * s, 2)
            K.ico(c, x + 1.1 * s, y0 + 4.1 * s, z + 0.7 * s, 1.7 * s, 2)
            K.ico(c, x - 0.9 * s, y0 + 5.9 * s, z - 0.5 * s, 1.5 * s, 2)
        elif kind == "pine":
            for k, (r, y, h) in enumerate([(2.6, 2.2, 3.0), (2.0, 4.2, 2.8), (1.3, 6.0, 2.4)]):
                K.cyl(c, x, y0 + y * s, z, r * s, h * s, 10, 0.1 * s)
        else:
            K.box(c, x - 2.3 * s, y0 + 2.8 * s, z - 2.3 * s, x + 2.3 * s, y0 + 5.6 * s, z + 2.3 * s)
            K.box(c, x - 1.5 * s, y0 + 5.6 * s, z - 1.5 * s, x + 1.5 * s, y0 + 7.0 * s, z + 1.5 * s)

    def bush(x, z, s=1.0, y0=0.0):
        K.ico("leaf:" + pick(TREE_G), x, y0 + 0.7 * s, z, 1.1 * s, 1, 0.75)

    def lamp(x, z, y0=KH, arm=1):
        K.cyl("p:#2b3a35", x, y0, z, 0.2, 7.0, 8, 0.14)
        K.box("p:#2b3a35", x - 0.12 if arm > 0 else x - 1.4, y0 + 6.8, z - 0.12, x + 1.4 if arm > 0 else x + 0.12, y0 + 7.05, z + 0.12)
        hx = x + 1.25 * arm
        K.box("p:#2b3a35", hx - 0.45, y0 + 6.55, z - 0.32, hx + 0.45, y0 + 6.85, z + 0.32)
        K.box("glow:#fff1c2", hx - 0.35, y0 + 6.5, z - 0.24, hx + 0.35, y0 + 6.56, z + 0.24)

    def bench(x, z, along_z):
        w, d = (0.9, 3.0) if along_z else (3.0, 0.9)
        K.box("p:#a0643a", x - w / 2, KH + 0.55, z - d / 2, x + w / 2, KH + 0.75, z + d / 2)
        if along_z:
            K.box("p:#a0643a", x + w / 2 - 0.15, KH + 0.75, z - d / 2, x + w / 2, KH + 1.5, z + d / 2)
        else:
            K.box("p:#a0643a", x - w / 2, KH + 0.75, z + d / 2 - 0.15, x + w / 2, KH + 1.5, z + d / 2)
        for a in (-1, 1):
            if along_z:
                K.box("p:#2d3038", x - w / 2, KH, z + a * (d / 2 - 0.3) - 0.1, x + w / 2, KH + 0.55, z + a * (d / 2 - 0.3) + 0.1)
            else:
                K.box("p:#2d3038", x + a * (w / 2 - 0.3) - 0.1, KH, z - d / 2, x + a * (w / 2 - 0.3) + 0.1, KH + 0.55, z + d / 2)

    CAR = ["#e2402e", "#2f6fd6", "#f2c230", "#f4f4f2", "#2b2f38", "#38b36a", "#ff8a1e", "#8b5cf6", "#22a8c8"]

    def car(x, z, along_z):
        c = "pg:" + pick(CAR)
        w, l = (2.4, 4.8) if along_z else (4.8, 2.4)
        K.box(c, x - w / 2, 0.5, z - l / 2, x + w / 2, 1.5, z + l / 2)
        cw, cl = (2.1, 2.6) if along_z else (2.6, 2.1)
        sh = 0.25
        cz = z + (sh if along_z else 0); cx = x + (0 if along_z else sh)
        K.box("glass:#203650", cx - cw / 2, 1.5, cz - cl / 2, cx + cw / 2, 2.35, cz + cl / 2)
        K.box(c, cx - cw / 2 + 0.05, 2.35, cz - cl / 2 + 0.05, cx + cw / 2 - 0.05, 2.5, cz + cl / 2 - 0.05)
        for a in (-1, 1):  # head / tail lights
            if along_z:
                K.box("glow:#fff6d0", x + a * 0.75 - 0.3, 1.0, z - l / 2 - 0.05, x + a * 0.75 + 0.3, 1.3, z - l / 2 + 0.02)
                K.box("p:#c41e1e", x + a * 0.75 - 0.3, 1.0, z + l / 2 - 0.02, x + a * 0.75 + 0.3, 1.3, z + l / 2 + 0.05)
            else:
                K.box("glow:#fff6d0", x - w / 2 - 0.05, 1.0, z + a * 0.75 - 0.3, x - w / 2 + 0.02, 1.3, z + a * 0.75 + 0.3)
                K.box("p:#c41e1e", x + w / 2 - 0.02, 1.0, z + a * 0.75 - 0.3, x + w / 2 + 0.05, 1.3, z + a * 0.75 + 0.3)
        for a in (-1, 1):
            for b in (-1, 1):
                wx, wz = (x + a * (w / 2), z + b * 1.5) if along_z else (x + b * 1.5, z + a * (l / 2))
                if along_z:
                    K.rbox("p:#1b1c22", (wx, 0.5, wz), (0, 0, math.pi / 2), (1.0, 0.36, 1.0))
                else:
                    K.rbox("p:#1b1c22", (wx, 0.5, wz), (math.pi / 2, 0, 0), (1.0, 0.36, 1.0))

    def windows(face, x0, z0, x1, z1, y0, y1, fh=3.2, pitch=3.0, ww=1.5, wh=1.7, glass="glass:", sill=None, frame=None):
        """Window grid on one facade (face n/s/e/w of the footprint), centred, whole windows only."""
        L = (x1 - x0) if face in "ns" else (z1 - z0)
        n = int((L - 1.0) // pitch)
        if n < 1:
            return
        start = (L - n * pitch) / 2 + pitch / 2
        y = y0
        while y + wh + 0.4 <= y1:
            for i in range(n):
                c = start + i * pitch
                if face in "ns":
                    zf = z0 if face == "n" else z1
                    sg = -1 if face == "n" else 1
                    xa, xb = x0 + c - ww / 2, x0 + c + ww / 2
                    if frame:
                        K.box(frame, xa - 0.18, y - 0.18, zf, xb + 0.18, y + wh + 0.18, zf + sg * 0.07)
                    K.box(glass, xa, y, zf, xb, y + wh, zf + sg * 0.1)
                    if sill:
                        K.box(sill, xa - 0.2, y - 0.2, zf, xb + 0.2, y, zf + sg * 0.3)
                else:
                    xf = x0 if face == "w" else x1
                    sg = -1 if face == "w" else 1
                    za, zb = z0 + c - ww / 2, z0 + c + ww / 2
                    if frame:
                        K.box(frame, xf, y - 0.18, za - 0.18, xf + sg * 0.07, y + wh + 0.18, zb + 0.18)
                    K.box(glass, xf, y, za, xf + sg * 0.1, y + wh, zb)
                    if sill:
                        K.box(sill, xf, y - 0.2, za - 0.2, xf + sg * 0.3, y, zb + 0.2)
            y += fh

    def parapet(x0, z0, x1, z1, h, ph, key, t=0.45):  # a ring, so the roof inside shows
        K.box(key, x0 - 0.25, h - 0.2, z0 - 0.25, x1 + 0.25, h + ph, z0 + t)
        K.box(key, x0 - 0.25, h - 0.2, z1 - t, x1 + 0.25, h + ph, z1 + 0.25)
        K.box(key, x0 - 0.25, h - 0.2, z0 + t, x0 + t, h + ph, z1 - t)
        K.box(key, x1 - t, h - 0.2, z0 + t, x1 + 0.25, h + ph, z1 - t)

    def ac_units(x0, z0, x1, z1, h, n):
        for _ in range(n):
            ax = R.uniform(x0 + 2, x1 - 2); az = R.uniform(z0 + 2, z1 - 2)
            K.box("p:#c4c8ce", ax - 1.1, h, az - 0.9, ax + 1.1, h + 1.3, az + 0.9)
            K.cyl("p:#4a4f57", ax, h + 1.3, az, 0.6, 0.06, 12)
            K.box("p:#9aa0a8", ax - 1.1, h, az + 0.9, ax - 0.7, h + 0.25, az + 2.0)

    AWN = [("#e2402e", "#ffffff"), ("#2f6fd6", "#ffffff"), ("#38b36a", "#ffffff"), ("#f2c230", "#ffffff"), ("#8b5cf6", "#ffffff"),
           ("#ff8a1e", "#ffffff"), ("#e2402e", "#f2c230"), ("#1f9a8a", "#ffffff")]
    FRONT = ["#e2402e", "#2f6fd6", "#38b36a", "#f2c230", "#ff8a1e", "#8b5cf6", "#22a8c8", "#e85aa0"]
    SHOPWALL = ["brickwall:#b5523b", "brickwall:#c4683f", "brickwall:#9b4a3a", "wall:#efe3c8", "wall:#f2efe6", "brickwall:#d9b48a",
                "wall:#dfe9f2", "wall:#f6dede"]

    def shop(x0, z0, x1, z1, face):
        two = R.random() < 0.55
        h = (9.5 + R.random() * 2) if two else (6.2 + R.random() * 1.5)
        a, b = pick(AWN)
        front, wall = pick(FRONT), pick(SHOPWALL)
        K.box(wall, x0, KH, z0, x1, h, z1)
        parapet(x0, z0, x1, z1, h, 0.7, "concrete:#d6d2ca")
        K.box("roofmem:" + pick(["#8e939b", "#8e939b", "#c8352b", "#2f5fae", "#3a8a4a", "#e0a43a", "#6d727c", "#b0603a"]), x0 + 0.3, h - 0.1, z0 + 0.3, x1 - 0.3, h + 0.15, z1 - 0.3)
        ac_units(x0, z0, x1, z1, h + 0.15, 1 + R.randrange(3))
        if R.random() < 0.3:
            K.cyl("p:#8a6a4a", R.uniform(x0 + 3, x1 - 3), h + 0.15, R.uniform(z0 + 3, z1 - 3), 1.3, 2.4, 14)
        # storefront on the street face: glass, mullions, door, sign band, striped awning; upper windows
        if face in "ns":
            zf, sg = (z0, -1) if face == "n" else (z1, 1)
            L = x1 - x0
            K.box("p:" + front, x0, 5.2, zf, x1, 6.3, zf + sg * 0.35)
            K.box("glass:#2a4a70", x0 + 0.8, KH + 0.6, zf, x1 - 0.8, 4.0, zf + sg * 0.12)
            K.box("p:#2b2f38", x0 + 0.6, KH, zf, x1 - 0.6, KH + 0.6, zf + sg * 0.18)
            nm = max(2, int(L // 3.2))
            for i in range(nm + 1):
                xm = x0 + 0.8 + i * (L - 1.6) / nm
                K.box("p:#2b2f38", xm - 0.1, KH + 0.6, zf, xm + 0.1, 4.0, zf + sg * 0.2)
            dx = x0 + L * (0.25 + 0.5 * R.random())
            K.box("p:#5a3a26", dx - 0.8, KH, zf, dx + 0.8, 3.6, zf + sg * 0.22)
            n = 8; w = L / n; D = 2.2
            for i in range(n):
                K.rbox("p:" + (b if i % 2 else a), (x0 + (i + 0.5) * w, 4.75, zf + sg * D / 2), (sg * -0.42, 0, 0), (w, 0.2, D + 0.4))
            K.rbox("p:" + a, (x0 + L / 2, 4.27, zf + sg * (D + 0.15)), (0, 0, 0), (L, 0.5, 0.12))
            if two:
                windows(face, x0, z0, x1, z1, 7.0, h - 0.4, fh=3.0, pitch=3.2, ww=1.6, wh=1.7, sill="concrete:#e9e6df", frame="p:#f4f2ee")
        else:
            xf, sg = (x0, -1) if face == "w" else (x1, 1)
            L = z1 - z0
            K.box("p:" + front, xf, 5.2, z0, xf + sg * 0.35, 6.3, z1)
            K.box("glass:#2a4a70", xf, KH + 0.6, z0 + 0.8, xf + sg * 0.12, 4.0, z1 - 0.8)
            n = 8; w = L / n; D = 2.2
            for i in range(n):
                K.rbox("p:" + (b if i % 2 else a), (xf + sg * D / 2, 4.75, z0 + (i + 0.5) * w), (0, 0, sg * 0.42), (D + 0.4, 0.2, w))
            if two:
                windows(face, x0, z0, x1, z1, 7.0, h - 0.4, fh=3.0, pitch=3.2, ww=1.6, wh=1.7, sill="concrete:#e9e6df", frame="p:#f4f2ee")
        # side and back walls: a few windows
        for f in ("e", "w") if face in "ns" else ("n", "s"):
            if R.random() < 0.6:
                windows(f, x0, z0, x1, z1, 2.0 if not two else 2.0, h - 0.6, fh=3.0, pitch=4.5, ww=1.4, wh=1.5, frame="p:#f4f2ee")

    ROOF = ["#c8352b", "#2f5fae", "#3a8a4a", "#6b4426", "#3b3f48", "#d2632a", "#7a3b8f"]
    HWALL = ["wall:#f4f2ee", "wall:#f2e6cf", "wall:#dfe9f2", "wall:#f6dede", "wall:#e8f0dc", "wall:#fff3c8", "brickwall:#b5523b", "brickwall:#c98a5a"]

    def house(cx, cz, w, d, ridge_x):
        h = 5.0 + R.random() * 1.2
        roof, wall = pick(ROOF), pick(HWALL)
        x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2
        K.box("concrete:#bdb8ae", x0 - 0.2, 0, z0 - 0.2, x1 + 0.2, 0.5, z1 + 0.2)  # plinth
        K.box(wall, x0, 0.5, z0, x1, h, z1)
        span = d if ridge_x else w
        rise = span * 0.42
        K.prism(wall, x0, x1, z0, z1, h, rise, ridge_x, over=0.0)  # gable fill
        K.prism("shingle:" + roof, x0, x1, z0, z1, h - 0.05, rise + 0.35, ridge_x, over=0.55)
        if R.random() < 0.6:
            K.box("brickwall:#9a5a3a", cx + w / 4 - 0.6, h, cz - 0.6, cx + w / 4 + 0.6, h + rise + 1.3, cz + 0.6)
            K.box("concrete:#6a6560", cx + w / 4 - 0.75, h + rise + 1.3, cz - 0.75, cx + w / 4 + 0.75, h + rise + 1.5, cz + 0.75)
        # front (south) door with a little porch roof, windows with white frames and shutters
        K.box("p:" + pick(["#5a3a26", "#2f5fae", "#c8352b", "#2b6b4a"]), cx - 0.75, 0.5, z1, cx + 0.75, 3.2, z1 + 0.14)
        K.box("concrete:#d8d3c8", cx - 1.4, 0, z1, cx + 1.4, 0.45, z1 + 1.6)
        K.rbox("shingle:" + roof, (cx, 3.75, z1 + 0.7), (0.35, 0, 0), (3.0, 0.18, 1.7))
        for s in (-1, 1):
            wx = cx + s * w / 4 + s * 0.3
            K.box("p:#ffffff", wx - 0.95, 1.55, z1, wx + 0.95, 3.45, z1 + 0.08)
            K.box("glass:#2f5a86", wx - 0.75, 1.75, z1, wx + 0.75, 3.25, z1 + 0.13)
            K.box("p:#ffffff", wx - 0.05, 1.75, z1, wx + 0.05, 3.25, z1 + 0.16)
        windows("n", x0, z0, x1, z1, 1.8, h - 0.4, fh=3.0, pitch=3.4, ww=1.4, wh=1.4, frame="p:#ffffff")
        windows("e", x0, z0, x1, z1, 1.8, h - 0.4, fh=3.0, pitch=3.4, ww=1.4, wh=1.4, frame="p:#ffffff")
        windows("w", x0, z0, x1, z1, 1.8, h - 0.4, fh=3.0, pitch=3.4, ww=1.4, wh=1.4, frame="p:#ffffff")
        # path to the street, bushes by the door
        K.box("concrete:#d8d3c8", cx - 0.8, 0, z1 + 1.6, cx + 0.8, 0.12, z1 + 4.0)
        for s in (-1, 1):
            bush(cx + s * 2.2, z1 + 0.9, 0.8)

    TOWER = ["wall:#e8dcc0", "wall:#a9c8e4", "wall:#7fb0d8", "brickwall:#b5674a", "brickwall:#a8452f", "brickwall:#c9a27a",
             "wall:#e0b57a", "wall:#f0c94a", "wall:#8fd0b4", "wall:#e89a84", "brickwall:#8c3a2a", "wall:#b8a4d8"]

    def tower(x0, z0, x1, z1, h):
        c = pick(TOWER)
        glass = "glass:" + pick(["#2c4d78", "#284868", "#335a86", "#1f3f66", "#3b6690"])
        K.box(c, x0, 0, z0, x1, h, z1)
        K.box("glass:#203650", x0 - 0.05, 0.3, z0 - 0.05, x1 + 0.05, 3.6, z1 + 0.05)  # lobby glass band
        K.box("concrete:#dcd9d2", x0 - 0.25, 3.6, z0 - 0.25, x1 + 0.25, 4.1, z1 + 0.25)
        style = R.random()
        if style < 0.6:
            for f in "nsew":
                windows(f, x0, z0, x1, z1, 5.0, h - 0.5, fh=3.2, pitch=2.6, ww=1.6, wh=2.0, glass=glass, sill="concrete:#e9e6df")
        else:  # ribbon windows
            y = 5.0
            while y + 2.0 < h - 0.5:
                K.box(glass, x0 - 0.1, y, z0 - 0.1, x1 + 0.1, y + 1.9, z1 + 0.1)
                y += 3.2
        parapet(x0, z0, x1, z1, h, 0.9, "concrete:#d6d2ca")
        K.box("roofmem:" + pick(["#8e939b", "#80858e", "#b8402f", "#3f7fbf", "#d9a441", "#5c6470", "#3a8a4a"]), x0 + 0.3, h - 0.1, z0 + 0.3, x1 - 0.3, h + 0.15, z1 - 0.3)
        if R.random() < 0.25 and x1 - x0 > 9:  # roof garden
            K.box("grass", x0 + 1.5, h + 0.15, z0 + 1.5, x0 + (x1 - x0) * 0.5, h + 0.35, z1 - 1.5)
            tree((x0 * 3 + x1) / 4, (z0 + z1) / 2, 0.5, "round", h + 0.35)
        ac_units(x0, z0, x1, z1, h + 0.15, 1 + R.randrange(3))
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if R.random() < 0.5:
            K.box("wall:#c9ccd2", cx - 2, h + 0.15, cz - 2, cx + 2, h + 3, cz + 2)
        if R.random() < 0.3:
            K.cyl("p:#9aa3ad", cx + 1, h + 3, cz, 0.15, 6, 6)

    # ---- blocks
    IN = half + SW
    for i in range(len(XR) - 1):
        for j in range(len(ZR) - 1):
            x0 = XR[i] + IN; x1 = XR[i + 1] - IN; z1 = ZR[j] - IN; z0 = ZR[j + 1] + IN
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            bid = f"{i - 5},{j - 5}"
            if bid == "0,0":  # the hydrant's block: a wide brick walk (hydrant + kid), lawn, trees, a house
                K.box("pavers", x0 - 0.01, 0.0, z0, x0 + 4.5, KH, z1)
                x0 += 4.5
                house(cx + 4, z0 + 9, 12, 9, True)
                for tx, tz in [(x1 - 6, z1 - 6), (x1 - 5, z0 + 6)]:
                    tree(tx, tz, 1.0, "round")
                bench(x0 + 1.2, -16, True)
                for z in (12, 18):
                    bush(x0 + 1.4, z, 0.9)
                continue
            if (abs(cx) > 45 and cz < 20) or cz < -70 or cz > 70:  # outskirts: towers, taller further out
                far = max(abs(cx) - 45, -70 - cz, cz - 70, 0)
                roll = R.random()
                if far > 30 and roll < 0.4:  # mixed outskirts: neighbourhoods and parks between the towers
                    for a in range(2):
                        for b in range(2):
                            hx = x0 + (a + 0.5) * (x1 - x0) / 2; hz = z0 + (b + 0.5) * (z1 - z0) / 2
                            house(hx, hz - 1, 8 + R.random() * 2, 7 + R.random() * 1.5, R.random() < 0.5)
                            tree(hx + (5.5 if a else -5.5), hz + (-5 if b else 5), 0.7, "round")
                    continue
                if far > 30 and roll < 0.55:
                    for _ in range(10):
                        tree(R.uniform(x0 + 3, x1 - 3), R.uniform(z0 + 3, z1 - 3), 0.9 + R.random() * 0.5)
                    K.cyl("water", cx, 0, cz, 7.0, 0.35, 32)
                    continue
                for a in range(2):
                    for b in range(2):
                        w, d = (x1 - x0) / 2, (z1 - z0) / 2
                        px, pz = x0 + a * w, z0 + b * d
                        if R.random() < 0.15:
                            K.box("grass", px + 1, 0, pz + 1, px + w - 1, 0.05, pz + d - 1)
                            tree(px + w / 2, pz + d / 2, 1.0)
                            continue
                        tower(px + 1.5, pz + 1.5, px + w - 1.5, pz + d - 1.5, 14 + R.random() * 22 + far * 0.3)
                continue
            if bid == "-1,1":
                for a, b in [(0, 0), (1, 0), (0, 1)]:
                    w, d = (x1 - x0) / 2, (z1 - z0) / 2
                    tower(x0 + a * w + 1.5, z0 + b * d + 1.5, x0 + (a + 1) * w - 1.5, z0 + (b + 1) * d - 1.5, 18 + R.random() * 16)
                shop(x1 - 14, z1 - 12, x1 - 1, z1 - 1, "s")
                continue
            typ = {"-1,0": "park", "1,0": "shops", "0,1": "shops", "1,1": "houses", "0,2": "houses", "-1,2": "shops",
                   "1,2": "park", "0,-1": "shops", "-1,-1": "houses", "1,-1": "shops", "0,3": "shops", "-1,3": "houses", "1,3": "houses"}.get(bid) \
                or pick(["houses", "shops", "houses"])
            if typ == "shops":
                n = 2; w = (x1 - x0) / n
                for a in range(n):
                    shop(x0 + a * w + 0.6, z1 - 10, x0 + (a + 1) * w - 0.6, z1 - 0.5, "s")
                    shop(x0 + a * w + 0.6, z0 + 0.5, x0 + (a + 1) * w - 0.6, z0 + 10, "n")
                K.box("asphalt", x0 + 1, 0.0, z0 + 11.5, x1 - 1, 0.1, z1 - 11.5)  # parking strip
                for a in range(9):
                    K.box(Wm, x0 + 2 + a * ((x1 - x0 - 4) / 8) - 0.1, 0.1, cz - 2.6, x0 + 2 + a * ((x1 - x0 - 4) / 8) + 0.1, 0.13, cz + 2.6)
                for a in range(8):
                    if R.random() < 0.6:
                        car(x0 + 2 + (a + 0.5) * ((x1 - x0 - 4) / 8), cz, True)
            elif typ == "park":
                K.box("concrete:#d8c9a8", cx - 1.5, 0.0, z0, cx + 1.5, 0.12, z1)
                K.box("concrete:#d8c9a8", x0, 0.0, cz - 1.5, x1, 0.12, cz + 1.5)
                K.cyl("concrete:#c9c6c0", cx, 0, cz, 7.0, 0.55, 40)
                K.cyl("water", cx, 0, cz, 6.2, 0.45, 40)
                K.cyl("concrete:#e1ddd5", cx, 0, cz, 1.2, 1.6, 16, 0.9)
                for a in range(16):
                    tx, tz = x0 + 3 + R.random() * (x1 - x0 - 6), z0 + 3 + R.random() * (z1 - z0 - 6)
                    if abs(tx - cx) < 4 or abs(tz - cz) < 4 or math.hypot(tx - cx, tz - cz) < 10:
                        continue
                    tree(tx, tz, 0.9 + R.random() * 0.4)
                for s in (-1, 1):
                    K.box("p:#a0643a", cx + s * 9 - 1.5, 0, cz + 3, cx + s * 9 + 1.5, 0.9, cz + 3.8)
            else:
                for a in range(2):
                    for b in range(2):
                        hx = x0 + (a + 0.5) * (x1 - x0) / 2; hz = z0 + (b + 0.5) * (z1 - z0) / 2
                        house(hx + (R.random() - 0.5) * 1.5, hz - 1 + (R.random() - 0.5) * 1.5, 8 + R.random() * 2, 7 + R.random() * 1.5, R.random() < 0.5)
                        if R.random() < 0.7:
                            tree(hx + (5.5 if a else -5.5), hz + (-5 if b else 5), 0.6 + R.random() * 0.2, "round")
                # hedges between the lots
                K.box("leaf:#3f8f2f", cx - 0.5, 0, z0 + 1, cx + 0.5, 1.2, z1 - 1)
                K.box("leaf:#3f8f2f", x0 + 1, 0, cz - 0.5, x1 - 1, 1.2, cz + 0.5)
    # ---- the hydrant's walk: lamps
    for z in (-12, 9):
        lamp(-1.6, z, KH, 1)
    # street trees (in square pits), lamps, benches along the walks
    for x in XR:
        z = zLo + 10
        while z < zHi:
            near_x = any(abs(z - zz) < half + SW + 2 for zz in ZR)
            skip = abs(x + 8.5) < 1 and abs(z) < 20
            if not near_x and not skip:
                if R.random() < 0.45:
                    tx = x + half + SW - 1.5
                    K.box("p:#5a4a3a", tx - 0.9, KH, z - 0.9, tx + 0.9, KH + 0.04, z + 0.9)
                    tree(tx, z, 0.6, "round", KH)
                if R.random() < 0.3:
                    lamp(x - half - 1, z, KH, 1)
            z += 18
    # parked cars along the curbs, cars in the lanes
    for x in XR:
        z = zLo + 14
        while z < zHi:
            if not any(abs(z - zz) < half + 6 for zz in ZR) and not (abs(x + 8.5) < 1 and abs(z) < 20):
                if R.random() < 0.25:
                    car(x + (-3 if R.random() < 0.5 else 3), z, True)
            z += 11
    for z in ZR:
        x = xLo + 14
        while x < xHi:
            if not any(abs(x - xx) < half + 6 for xx in XR):
                if R.random() < 0.22:
                    car(x, z + (-3 if R.random() < 0.5 else 3), False)
            x += 11
    # countryside round the town (seen inside the opening mid-dive): tree clumps, fields
    for _ in range(420):
        a = R.uniform(0, 2 * math.pi); r = R.uniform(300, 700)
        x, z = math.cos(a) * r, math.sin(a) * r
        if abs(x) < xHi + 10 and abs(z - (zLo + zHi) / 2) < (zHi - zLo) / 2 + 10:
            continue
        tree(x, z, 1.2 + R.random() * 0.8, pick(["round", "pine"]))
    return K


def build_hydrant(K):
    prof = [(1.95, 0.3), (1.95, 0.62), (1.62, 0.72), (1.5, 0.9), (1.5, 2.2), (1.72, 2.3), (1.72, 2.62), (1.55, 2.72), (1.62, 2.85),
            (1.98, 3.05), (2.08, 3.3), (2.06, 3.52), (1.96, 3.66), (1.82, TOP), (HOLE, TOP)]
    # bottom cap so nothing shows under it
    K.lathe("hydrant:#f5c000", [(0.0, 0.3)] + prof, 128)
    for i in range(8):
        a = i / 8 * 2 * math.pi + 0.2
        K.cyl("hydrant:#d99a00", math.cos(a) * 1.78, 0.62, math.sin(a) * 1.78, 0.16, 0.22, 12)

    def noz(ang, r, ln):
        R3 = euler_xyz(0, ang, 0)

        def put(V):
            return V @ R3.T + [0, 1.6, 0]
        for key, rr, x0, x1, n in (("hydrant:#f5c000", r, 1.3, 1.4 + ln, 32), ("hydrant:#f5c000", r * 1.18, 1.4 + ln - 0.05, 1.4 + ln + 0.3, 6),
                                   ("hydrant:#d99a00", r * 0.45, 1.4 + ln + 0.3, 1.4 + ln + 0.52, 5)):
            a = np.linspace(0, 2 * np.pi, n, endpoint=False)
            ring0 = np.stack([np.full(n, x0), rr * np.cos(a), rr * np.sin(a)], 1)
            ring1 = np.stack([np.full(n, x1), rr * np.cos(a), rr * np.sin(a)], 1)
            V = put(np.concatenate([ring0, ring1]))
            F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
            K.mesh(key, V, F)
    noz(0, 0.55, 0.7)
    noz(math.pi, 0.55, 0.7)
    noz(-math.pi / 2, 0.75, 0.55)


# ------------------------------------------------------------------ camera maths (Three.js coords)
def droste_cam(o, fov, W, H):
    k = o.get("k", 140)
    T = np.array([0, TOP, 0.0])
    F = T * k / (k - 1)
    pitch, yaw = math.radians(o.get("pitch", 47)), math.radians(o.get("yaw", 0))
    q = Euler((-pitch, yaw, 0), "YXZ").to_quaternion()
    tv = math.tan(math.radians(fov / 2))
    fx, fy = o.get("foe", [0, -0.1])
    d = q @ Vector((fx * tv * W / H, fy * tv, -1)).normalized()
    P0 = F - np.array(d) * o.get("dist", 185)
    return k, T, F, P0, q


def three_to_bl(p):
    return Vector((p[0], -p[2], p[1]))


def project(cam_pos3, q3, fov, W, H, pts3):
    """Three.js world points -> pixel coords (x right, y down) for a camera at cam_pos3 with orientation q3."""
    qi = q3.inverted()
    tv = math.tan(math.radians(fov / 2))
    out = []
    for p in pts3:
        v = qi @ Vector((p[0] - cam_pos3[0], p[1] - cam_pos3[1], p[2] - cam_pos3[2]))
        if v.z > -1e-6:
            return None  # behind the camera: treat as covering the frame
        nx, ny = v.x / (-v.z) / (tv * W / H), v.y / (-v.z) / tv
        out.append(((nx + 1) / 2 * W, (1 - ny) / 2 * H))
    return out


# ------------------------------------------------------------------ compositor: aerial haze from the mist pass
def haze_comp(scene, o):
    """rgb += f * mist * (haze * alpha - rgb): premultiplied, so the holdout opening (alpha 0) stays exactly empty.
    Mist start/depth are set per level in units of that level's viewing distance, so the haze is scale-free too."""
    nt = bpy.data.node_groups.new("Haze", "CompositorNodeTree")
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = nt
    out_in = nt.nodes.new("NodeGroupOutput").inputs[0]
    rl = nt.nodes.new("CompositorNodeRLayers")
    hz = nt.nodes.new("ShaderNodeMix"); hz.data_type = "RGBA"
    link(nt, rl.outputs["Alpha"], hz.inputs["Factor"])
    hz.inputs[6].default_value = (0, 0, 0, 0)
    hz.inputs[7].default_value = hexrgb(o.get("haze", "#cfe2f4"))
    fk = nt.nodes.new("ShaderNodeMath"); fk.operation = "MULTIPLY"; fk.inputs[1].default_value = o.get("haze_k", 0.45)
    link(nt, rl.outputs["Mist"], fk.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    link(nt, fk.outputs[0], mx.inputs["Factor"])
    link(nt, rl.outputs["Image"], mx.inputs[6]); link(nt, hz.outputs[2], mx.inputs[7])
    sa = nt.nodes.new("CompositorNodeSetAlpha")
    link(nt, mx.outputs[2], sa.inputs["Image"]); link(nt, rl.outputs["Alpha"], sa.inputs["Alpha"])
    if "Type" in sa.inputs:
        try:
            sa.inputs["Type"].default_value = "Replace Alpha"
        except Exception:  # noqa: BLE001
            pass
    else:
        setp(sa, mode="REPLACE_ALPHA")
    link(nt, sa.outputs["Image"], out_in)


# ------------------------------------------------------------------ main
def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--shot", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--frames", default="0-52")
    p.add_argument("--res", default=None)
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
    p.add_argument("--levels", type=int, default=3)
    p.add_argument("--save-blend", default=None)
    p.add_argument("--skip-existing", action="store_true")
    p.add_argument("--exposure", type=float, default=0.0)
    return p.parse_args(argv)


def main():
    a = parse()
    t0 = time.time()
    shot = json.load(open(a.shot))
    o = shot["droste"]
    W, H = shot["size"]
    if a.res:
        W, H = round(W * float(a.res)), round(H * float(a.res))
    os.makedirs(a.out, exist_ok=True)
    bdir = os.path.join(ROOT, "out", "bake", shot["name"])
    data = json.load(open(os.path.join(bdir, "frames.json")))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.join(bdir, "scene.glb"))
    for ob in list(bpy.data.objects):
        if ob.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(ob)
    ES.style_materials(False)
    # actors posed at the bake time; extras lifted onto the kerb-high walks (droste.js liftCrowd)
    cam = ES.make_camera(shot, 0)
    rp = ES.Replay(bdir, data, cam, 0)
    rp.apply(data["frames"][0]["f"])
    meta = data["meta"]
    roots = {}
    for name, m in meta.items():
        if m["actor"] and m["orig"] == "Scene":
            pass
    for ob in bpy.data.objects:
        m = meta.get(ob.name)
        if m and m["actor"] and m["actor"].startswith("crowd") and (ob.parent is None or meta.get(ob.parent.name, {}).get("actor") != m["actor"]):
            ob.location.z += o.get("liftCrowd", 0)
    arm = next((bpy.data.objects.get(n) for n, m in meta.items() if m["actor"] == o.get("actor", "kai") and m["orig"] == "RightArm"), None)
    head = next((bpy.data.objects.get(n) for n, m in meta.items() if m["actor"] == o.get("actor", "kai") and m["orig"] == "Head"), None)
    arm0 = arm.matrix_basis.copy() if arm else None
    head0 = head.matrix_basis.copy() if head else None

    coll = bpy.data.collections.new("City"); scene.collection.children.link(coll)
    t = time.time()
    K = build_city(o.get("seed", 7))
    build_hydrant(K)
    K.box("portal", -HOLE, TOP - 0.001, -HOLE, HOLE, TOP, HOLE)  # replaced below by a disc
    del K.parts["portal"]
    disc = Kit()
    n = 128
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    disc.mesh("portal", np.concatenate([[[0, TOP, 0]], np.stack([HOLE * np.cos(ang), np.full(n, TOP), HOLE * np.sin(ang)], 1)]),
              [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)])
    objs = K.build(coll, mat_for, smooth=("hydrant", "leaf", "water"))
    portal = disc.build(coll, mat_for)[0]
    flat = mat_for("flat:" + o.get("fallback", "#6f8a5c"))
    portal_mat = portal.data.materials[0]
    nv = sum(len(ob.data.vertices) for ob in objs)
    print(f"city: {len(objs)} meshes, {nv} verts in {time.time() - t:.1f} s")

    # ---- world + sun (scale-free: directional light + sky only)
    look = dict(ES.LOOKS["sunny_day"])
    look.update(o.get("look", {}))
    ES.build_world(look, None, "toon")
    sun_d = ES.three_dir(look["sun_dir"])
    ld = bpy.data.lights.new("Sun", "SUN"); ld.color = hexrgb(look["sun_col"])[:3]; ld.energy = o.get("sun_w", 4.6)
    ld.angle = math.radians(1.2)
    sun = bpy.data.objects.new("Sun", ld); scene.collection.objects.link(sun)
    sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = (-sun_d).to_track_quat("-Z", "Y")
    bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Strength"].default_value = o.get("sky_w", 1.0)

    # ---- render settings
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.film_transparent = True
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
    setp(r.image_settings, exr_codec="ZIP")
    vs = scene.view_settings
    try:
        vs.view_transform = "Standard"  # EXR is scene-linear anyway: tone mapping is done in shots/loop/composite_v2.py
    except TypeError:
        pass
    vs.exposure = a.exposure
    if a.engine == "cycles":
        r.engine = "CYCLES"
        cy = scene.cycles
        cy.device = "CPU"; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = o.get("adaptive", 0.03)
        cy.use_denoising = True
        setp(cy, denoiser="OPENIMAGEDENOISE", denoising_input_passes="RGB_ALBEDO_NORMAL", denoising_prefilter="ACCURATE")
        cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
        setp(cy, use_light_tree=True, seed=1)
        cy.blur_glossy = 0.5
        r.threads_mode = "AUTO"
        setp(r, use_persistent_data=True)
    else:
        r.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in r.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
        e = scene.eevee
        setp(e, taa_render_samples=a.samples, use_shadows=True, shadow_ray_count=2, shadow_step_count=8, use_raytracing=True,
             ray_tracing_method="SCREEN", use_fast_gi=True, fast_gi_method="GLOBAL_ILLUMINATION", use_gtao=True)
    scene.view_layers[0].use_pass_mist = True
    haze_comp(scene, o)
    cd = cam.data
    cd.dof.use_dof = False
    fov = shot["camera"]["keys"][0].get("fov", 44)
    cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24.0; cd.lens = 12.0 / math.tan(math.radians(fov / 2))

    k, T, F, P0, q3 = droste_cam(o, fov, W, H)
    fwd = q3 @ Vector((0, 0, -1))
    hole_pts = [(HOLE * math.cos(t), TOP, HOLE * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 72, endpoint=False)]
    period = o.get("period", shot["duration"])
    fps = shot["fps"]
    mist = scene.world.mist_settings
    mist.falloff = "LINEAR"

    def place(p3):
        cam.matrix_world = C @ Matrix.LocRotScale(Vector(p3), q3, Vector((1, 1, 1)))
        d = max(p3[1], 0.05) / max(-fwd.y, 0.2)
        cd.clip_start, cd.clip_end = d * 0.003, d * 40
        mist.start, mist.depth = d * 0.6, d * 4.0  # haze: in units of this level's viewing distance (scale-free)
        return d

    if a.save_blend:
        place(P0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save_blend))
    print(f"scene built in {time.time() - t0:.1f} s; {W}x{H} {a.engine} {a.samples} spp")
    f0, f1 = (int(v) for v in a.frames.split("-"))
    metas = {}
    mp = os.path.join(a.out, "meta.json")
    if os.path.exists(mp):
        metas = json.load(open(mp))
    for f in range(f0, f1 + 1):
        u = f / fps / period
        # periodic wave (two per dive), the same at every level
        if arm is not None and o.get("wave"):
            s = math.sin(2 * math.pi * u * o["wave"])
            # Three local z rotation -> Blender local (-y) axis
            arm.matrix_basis = arm0 @ Matrix.Rotation(math.radians(18 * s), 4, Vector((0, -1, 0)))
            if head is not None:
                head.matrix_basis = head0 @ Matrix.Rotation(math.radians(5 * s), 4, Vector((0, 0, 1)))
        c = [F + (P0 - F) * k ** -u]
        for L in range(1, a.levels):
            c.append((c[-1] - T) * k)
        fm = {"u": u, "levels": []}
        box_prev = (0, 0, W, H)
        boxes = [box_prev]
        for L in range(1, a.levels):  # the region level L must cover = the hole of level L-1 on screen
            pts = project(c[L - 1], q3, fov, W, H, hole_pts)
            if pts is None:
                bx = (0, 0, W, H)
            else:
                xs_, ys_ = [p[0] for p in pts], [p[1] for p in pts]
                bx = (max(0, math.floor(min(xs_)) - 3), max(0, math.floor(min(ys_)) - 3), min(W, math.ceil(max(xs_)) + 3), min(H, math.ceil(max(ys_)) + 3))
            boxes.append(bx)
        for L in reversed(range(a.levels)):
            path = os.path.join(a.out, f"L{L}_{f:04d}.exr")
            bx = boxes[L]
            empty = bx[2] - bx[0] < 1 or bx[3] - bx[1] < 1
            fm["levels"].insert(0, {"box": bx, "dist": None, "empty": empty})
            if empty or (a.skip_existing and os.path.exists(path)):
                continue
            d = place(c[L])
            fm["levels"][0]["dist"] = d
            portal.data.materials[0] = flat if L == a.levels - 1 else portal_mat
            full = bx == (0, 0, W, H)
            r.use_border = not full
            r.use_crop_to_border = False
            if not full:  # Blender border: fractions, y from the bottom
                r.border_min_x, r.border_max_x = bx[0] / W, bx[2] / W
                r.border_min_y, r.border_max_y = 1 - bx[3] / H, 1 - bx[1] / H
            r.filepath = path
            tt = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"frame {f} L{L} box {bx}: {time.time() - tt:.1f} s", flush=True)
        metas[str(f)] = fm
        json.dump(metas, open(mp, "w"))
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
