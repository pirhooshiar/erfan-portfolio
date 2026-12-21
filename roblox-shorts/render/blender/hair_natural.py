"""Natural Roblox-style hair (v2): avatar-shop look instead of cone spikes.

Every style is ONE sculpted mesh ("HairN"): a shell that hugs the head (an offset of the rounded head cylinder, so the
hairline always meets the skin: no gaps, no floating), plus many soft, flattened clumps laid over it, all fused by a
voxel remesh and lightly relaxed. Clump tips run past the hairline, which gives the messy, uneven edges and the layered
tufts of real UGC hair.

UVs are not a texture layout: u = azimuth, v = "how far along a lock" (glTF v=1 at the scalp, 0 at a lock tip). The
web renderer (web/scene.js hairTexN) paints a matte solid colour, a touch darker at the scalp (fake AO between clumps)
and, if the wearer has `hairTip`, a soft dyed-end gradient on the last part of every lock.

Coordinates: Blender, Z up, the character faces -Y, +X is the character's LEFT. Head: cylinder r=0.62, z 4.01..5.23,
edge bevel 0.26 (HZ = 4.62 is the head centre). Face decal covers z 4.17..5.03 over +-66 deg of the front.
"""
import math
import random

import bpy  # noqa: F401
import bmesh
from mathutils import Matrix, Vector, kdtree

import r6

HZ = 4.62
IR, ZT, ZB, RB = 0.36, 4.97, 4.27, 0.26   # head = points within RB of the inner cylinder (r<=IR, ZB<=z<=ZT)
C = math.pi / 2 * 0.36                      # meridian arc of the rounded top edge (parameter space)
D = math.radians


def s_of_z(z):
    """Meridian parameter (0 = crown centre) of a point on the side of the head at height z."""
    if z >= ZT:  # on the rounded edge: invert the corner angle
        th = math.acos(max(-1, min(1, (z - ZT) / RB)))
        return IR + th / (math.pi / 2) * C
    return IR + C + (ZT - z)


def surf(az, s, off):
    """Point + outward normal on the head offset by `off`, at azimuth az (deg, 0 = front, +90 = character's left)."""
    R = RB + off
    if s <= IR:
        r, z, nr, nz = s, ZT + R, 0.0, 1.0
    elif s <= IR + C:
        th = (s - IR) / C * math.pi / 2
        r, z, nr, nz = IR + R * math.sin(th), ZT + R * math.cos(th), math.sin(th), math.cos(th)
    else:
        r, z, nr, nz = IR + R, ZT - (s - IR - C), 1.0, 0.0
    a = D(az)
    sx, sy = math.sin(a), -math.cos(a)
    return Vector((sx * r, sy * r, z)), Vector((sx * nr, sy * nr, nz)).normalized()


def normal_at(p):
    """Outward direction from the head core at any point (also used for free-hanging tails)."""
    r = math.hypot(p.x, p.y)
    rc = min(r, IR)
    cx, cy = (p.x / r * rc, p.y / r * rc) if r > 1e-6 else (0.0, 0.0)
    q = Vector((cx, cy, max(ZB, min(ZT, p.z))))
    n = p - q
    return n.normalized() if n.length > 1e-6 else Vector((0, 0, 1))


def attach(ob, parent, mesh=False):
    """Parent in head space: the hair is designed for an unscaled head, so it follows the head's own scale (big-head
    characters) instead of keeping its world size the way r6._parent_keep would."""
    bpy.context.view_layer.update()
    piv = parent.matrix_world.translation.copy()
    if mesh:
        ob.data.transform(Matrix.Translation(-piv))
        ob.location = (0, 0, 0)
    else:
        ob.location = ob.location - piv
    ob.parent = parent
    ob.matrix_parent_inverse.identity()


class Hair:
    def __init__(self, t_top=0.1, t_side=0.06, hl=(5.05, 4.58, 4.28), seed=1, temple=0.08):
        self.t_top, self.t_side, self.hl_z, self.temple = t_top, t_side, hl, temple
        self.rng = random.Random(seed)
        self.locks, self.balls, self.s_min = [], [], None
        self.taper = 0.42  # fraction of a lock's length that tapers to the point (long hair: blunt cut ends)

    # -------------------------------------------------------------- shell
    def t(self, s):
        k = max(0.0, min(1.0, 1 - (s - IR * 0.6) / (C + 0.25)))
        return self.t_side + (self.t_top - self.t_side) * k

    def hl(self, az):
        """Hairline height at azimuth: front -> temples (a little higher) -> above the ears -> nape."""
        a = abs(((az + 180) % 360) - 180)
        f, sd, b = self.hl_z
        if a <= 90:
            z = f + (sd - f) * (1 - math.cos(D(a))) + self.temple * math.sin(D(a * 2)) ** 2 * (a < 70)
        else:
            z = sd + (b - sd) * (1 - math.cos(D(a - 90)))
        return z

    def P(self, az, s, lift=0.0):
        p, n = surf(az, s, self.t(s) + lift)
        return p

    def Z(self, az, z, lift=0.0):
        return self.P(az, s_of_z(z), lift)

    # -------------------------------------------------------------- pieces
    def lock(self, pts, w=0.36, th=None, tip=0.05, n=12, root=0.75, taper=None):
        """pts: Vectors (root first). A flattened clump, widest a third of the way, tapering to a soft point."""
        self.locks.append(dict(pts=[Vector(p) for p in pts], w=w, th=th or w * 0.48, tip=tip, n=n, root=root,
                               taper=taper or self.taper))

    def jit(self, k):
        return (self.rng.random() * 2 - 1) * k

    def ball(self, c, r, sq=1.0):
        self.balls.append((Vector(c), r, sq))

    # -------------------------------------------------------------- build
    def build(self, name, material, parent, voxel=0.024, smooth=3, decimate=0.25):
        bm = bmesh.new()
        samples = []  # (point, along-lock value)
        self._shell(bm, samples)
        for L in self.locks:
            self._tube(bm, L, samples)
        for c, r, sq in self.balls:
            tmp = bmesh.new()
            bmesh.ops.create_uvsphere(tmp, u_segments=12, v_segments=8, radius=r)
            bmesh.ops.scale(tmp, vec=(1, 1, sq), verts=tmp.verts)
            bmesh.ops.translate(tmp, vec=c, verts=tmp.verts)
            me_tmp = bpy.data.meshes.new("tmp"); tmp.to_mesh(me_tmp); tmp.free()
            bm.from_mesh(me_tmp); bpy.data.meshes.remove(me_tmp)
            samples.append((c, 0.15))
        ob = r6._obj(name, bm, material, None, bevel=0)
        rm = ob.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel
        sm = ob.modifiers.new("smooth", "LAPLACIANSMOOTH"); sm.iterations = smooth; sm.lambda_factor = 0.5
        sm.use_volume_preserve = True
        dc = ob.modifiers.new("decimate", "DECIMATE"); dc.ratio = decimate
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)
        for poly in me.polygons:
            poly.use_smooth = True
        # UVs: u = azimuth, v = along-lock (0 scalp .. 1 tip), from the nearest construction samples
        kd = kdtree.KDTree(len(samples))
        for i, (p, _) in enumerate(samples):
            kd.insert(p, i)
        kd.balance()
        val = []
        for v in me.vertices:
            acc = wsum = 0.0
            for co, i, d in kd.find_n(v.co, 4):
                wt = 1 / (d + 0.02)
                acc += samples[i][1] * wt; wsum += wt
            val.append(acc / wsum)
        uvl = me.uv_layers.new(name="UVMap")
        for lp in me.loops:
            co = me.vertices[lp.vertex_index].co
            uvl.data[lp.index].uv = (math.atan2(co.x, -co.y) / (2 * math.pi) + 0.5, val[lp.vertex_index])
        if parent is not None:
            attach(ob, parent, mesh=True)
        return ob

    def _shell(self, bm, samples, NA=72, NS=22):
        """Closed solid: outer skin at offset t(s), inner skin inside the head, joined at the hairline rim."""
        rows_o, rows_i = [], []
        for i in range(NA):
            az = 360 * i / NA
            s1 = s_of_z(self.hl(az))
            s0 = self.s_min(az) if self.s_min else 0.0
            col_o, col_i = [], []
            for j in range(NS + 1):
                s = s0 + (s1 - s0) * j / NS
                po, _ = surf(az, max(s, 1e-4), self.t(s))
                pi, _ = surf(az, max(s, 1e-4), -0.09)
                col_o.append(bm.verts.new(po)); col_i.append(bm.verts.new(pi))
                samples.append((po, 0.0))
            rows_o.append(col_o); rows_i.append(col_i)
        for i in range(NA):
            k = (i + 1) % NA
            for j in range(NS):
                bm.faces.new((rows_o[i][j], rows_o[k][j], rows_o[k][j + 1], rows_o[i][j + 1]))
                bm.faces.new((rows_i[i][j + 1], rows_i[k][j + 1], rows_i[k][j], rows_i[i][j]))
            bm.faces.new((rows_o[i][NS], rows_o[k][NS], rows_i[k][NS], rows_i[i][NS]))
            if self.s_min:  # open top (bald patch): close the inner rim too
                bm.faces.new((rows_i[i][0], rows_i[k][0], rows_o[k][0], rows_o[i][0]))

    def _tube(self, bm, L, samples, sides=8):
        pts = r6._catmull(L["pts"], L["n"])
        N = len(pts)
        rings = []
        for i, p in enumerate(pts):
            s = i / (N - 1)
            T = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
            O = normal_at(p)
            O = O - O.dot(T) * T
            O = O.normalized() if O.length > 1e-6 else Vector((0, 0, 1))
            S = T.cross(O).normalized()
            f = max(L["tip"], min(1.0, (1 - s) / L["taper"]) ** 0.85 * (L["root"] + (1 - L["root"]) * min(1, s * 3)))
            ring = [bm.verts.new(p + S * (math.cos(2 * math.pi * j / sides) * L["w"] / 2 * f)
                                 + O * (math.sin(2 * math.pi * j / sides) * L["th"] / 2 * f)) for j in range(sides)]
            rings.append(ring)
            samples.append((p, s))
        for i in range(N - 1):
            for j in range(sides):
                k = (j + 1) % sides
                bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
        for ring, endp, flip in ((rings[0], pts[0], False), (rings[-1], pts[-1], True)):
            c = bm.verts.new(endp)
            for j in range(sides):
                k = (j + 1) % sides
                bm.faces.new((ring[j], ring[k], c) if flip else (ring[k], ring[j], c))


# ====================================================================== styles
def _crown_flow(H, az, s_end, lift_end, w, th, s_root=0.06, bend=0.0, mid_lift=0.0, n=12, tip=0.05):
    """A clump from near the crown, flowing down the head along azimuth az to s_end, tip lifting off by lift_end."""
    s_mid = s_root + (s_end - s_root) * 0.55
    H.lock([H.P(az - bend * 0.3, s_root, 0.0), H.P(az, s_mid, mid_lift), H.P(az + bend * 0.6, s_end - 0.08, lift_end * 0.5),
            H.P(az + bend, s_end, lift_end)], w=w, th=th, n=n, tip=tip)


def _fringe(H, azs, z_end, w=0.34, th=0.15, flick=10, lift=0.05, root_s=0.14, jit=0.04, side=0.0):
    """Front clumps combed forward from the top over the forehead, ending at z_end (+- jitter), tips flicking."""
    for i, a in enumerate(azs):
        sgn = 1 if i % 2 else -1
        ze = z_end + H.jit(jit)
        H.lock([H.P(a * 0.35 + side * 0.5, root_s, 0.0), H.P(a + side * 0.6, s_of_z(5.2), 0.02 + lift * 0.3),
                H.P(a + side + sgn * flick * 0.5, s_of_z(ze + 0.1), lift * 0.6), H.P(a + side + sgn * flick, s_of_z(ze), lift)],
               w=w * (1 + H.jit(0.12)), th=th, n=12, tip=0.05)


def _around(H, a0, a1, step, w, th, extra=0.1, lift=0.06, bend=8, root=0.06, jit_az=6, mid_lift=0.0):
    a = a0
    i = 0
    while a <= a1 + 1e-6:
        az = a + H.jit(jit_az)
        se = s_of_z(H.hl(az) - extra - H.rng.random() * 0.06)
        _crown_flow(H, az, se, lift + H.jit(0.03), w * (1 + H.jit(0.12)), th, s_root=root + H.rng.random() * 0.1,
                    bend=bend * (1 if i % 2 else -1), mid_lift=mid_lift)
        a += step
        i += 1


def _tufts(H, n, s_lo, s_hi, length=0.4, lift=0.16, w=0.3, th=0.14, avoid_front=40):
    """Short messy tufts on top, pointing outward and back a little: break up the silhouette."""
    for _ in range(n):
        az = H.rng.uniform(avoid_front, 360 - avoid_front) if avoid_front else H.rng.uniform(0, 360)
        s0 = H.rng.uniform(s_lo, s_hi)
        H.lock([H.P(az, s0, 0.0), H.P(az + H.jit(8), s0 + length * 0.5, lift * 0.45), H.P(az + H.jit(14), s0 + length, lift)],
               w=w * (1 + H.jit(0.15)), th=th, n=9, tip=0.06)


def _tail(H, tie, L=1.0, spread=0.09, n=6, w=0.34, th=0.3, back=0.45, sway=0.0):
    """Free-hanging ponytail from tie (Vector), falling behind the back."""
    for k in range(n):
        dx = (k - (n - 1) / 2) / max(1, (n - 1) / 2) * spread
        dy = H.jit(0.06)
        H.lock([tie + Vector((dx * 0.3, -0.1, 0.02)), tie + Vector((dx, 0.28 + dy, 0.12)),
                tie + Vector((dx * 1.3 + sway * 0.3, back + 0.1 + dy, -0.35 * L)),
                tie + Vector((dx * 1.5 + sway * 0.7, back + 0.12 + dy, -0.9 * L)),
                tie + Vector((dx * 1.4 + sway, back + 0.02 + dy, -1.35 * L + H.jit(0.08)))], w=w, th=th, n=16, tip=0.12, root=0.9, taper=0.3)


def _combed_to(H, target, azs, w=0.4, th=0.12, z_from=None):
    """Sleek locks from the hairline combed to a point (pony tie / bun), lying flat on the head."""
    for az in azs:
        z0 = (z_from if z_from is not None else H.hl(az)) + 0.04
        p0 = H.Z(az, z0, 0.0)
        mid = (p0 + target) / 2
        mid = mid + normal_at(mid) * 0.0
        pm, _ = surf(math.degrees(math.atan2(mid.x, -mid.y)), _s_of_point(mid), H.t(_s_of_point(mid)))
        H.lock([p0, pm, target], w=w, th=th, n=12, tip=0.4, root=1.0)


def _s_of_point(p):
    r = math.hypot(p.x, p.y)
    if r <= IR and p.z > ZT:
        return r
    if p.z >= ZT:
        th = math.atan2(r - IR, p.z - ZT)
        return IR + th / (math.pi / 2) * C
    return IR + C + (ZT - p.z)


def style(name, o):
    """Return a Hair recipe for a style name + options."""
    seed = o.get("seed", sum(map(ord, name)))
    part = o.get("part", 1)  # +1: parted on the character's left, -1: right

    if name == "messy_fluffy":  # ref: messy red hair; soft clumps everywhere, tufts on top, uneven edges
        H = Hair(0.15, 0.09, (5.05, 4.55, 4.22), seed)
        _fringe(H, (-52, -32, -12, 8, 28, 48), 4.92, w=0.36, th=0.17, flick=14, lift=0.07)
        _around(H, 55, 305, 19, 0.38, 0.17, extra=0.1, lift=0.09, bend=12)
        _around(H, 70, 290, 36, 0.34, 0.16, extra=-0.15, lift=0.13, bend=-10, root=0.25, mid_lift=0.03)
        _tufts(H, 11, 0.05, 0.45, length=0.42, lift=0.17, w=0.32, th=0.15, avoid_front=0)
        return H

    if name == "messy_fringe":  # heavy textured fringe over the brow, flatter top, tapered sides
        H = Hair(0.11, 0.06, (5.06, 4.55, 4.25), seed)
        _fringe(H, (-55, -38, -20, -3, 14, 31, 48), 4.87, w=0.33, th=0.16, flick=8, lift=0.05, root_s=0.3, side=8 * part)
        _around(H, 62, 298, 20, 0.36, 0.15, extra=0.08, lift=0.06, bend=8)
        _tufts(H, 7, 0.08, 0.4, length=0.36, lift=0.12, w=0.3, th=0.14)
        return H

    if name == "hero_messy":  # popular anime-ish UGC hair, but natural: short soft pointed clumps on the head
        sweep = o.get("sweep", "fringe")  # fringe (Kai) | back (Max, Jax) | up (Benji)
        H = Hair(0.15, 0.08, (4.99, 4.48, 4.28), seed)
        sp = o.get("spike", 1.0)
        if sweep == "fringe":
            for i, a in enumerate((-56, -34, -12, 10, 32, 54)):  # pointed fringe pieces over the brow, flicking to alternate sides
                sg = 1 if i % 2 else -1
                ze = 4.8 + 0.06 * (i % 2) + H.jit(0.025)
                H.lock([H.P(a * 0.3 + 180, 0.12, 0.0), H.P(a * 0.8, 0.26, 0.07), H.P(a, s_of_z(5.14), 0.07),
                        H.P(a + sg * 7, s_of_z(ze + 0.1), 0.06), H.P(a + sg * 13, s_of_z(ze), 0.08)], w=0.4, th=0.22, n=14, tip=0.03)
            tops = (-40, 40, 82, -82, 125, -125, 165, -165, 0)
            for k, a in enumerate(tops):  # top clumps flowing back, tips lifting off: soft short spikes
                s0 = 0.06 + 0.06 * (k % 3)
                H.lock([H.P(a, s0, 0.0), H.P(a + H.jit(5), s0 + 0.26, 0.09 * sp), H.P(a + H.jit(8), s0 + 0.5, 0.22 * sp)],
                       w=0.42, th=0.24, n=12, tip=0.03)
            _around(H, 62, 298, 15, 0.4, 0.22, extra=0.0, lift=0.15, bend=14, root=0.25)
            _around(H, 75, 285, 30, 0.38, 0.22, extra=0.12, lift=0.2, bend=-12, root=0.3, mid_lift=0.05)
        elif sweep == "back":  # swept-back quiff: front pieces rise off the brow and flow over the top to the crown
            for i, a in enumerate((-48, -24, 0, 24, 48)):  # front pieces rise off the brow (visible from the front)
                H.lock([H.Z(a, 4.98, 0.0), H.P(a * 0.95, s_of_z(5.16), 0.16 * sp), H.P(a * 0.85, 0.3, 0.3 * sp),
                        H.P(a * 0.5, 0.05, 0.3 * sp), H.P(180 - a * 0.7, 0.3, 0.3 * sp), H.P(180 - a * 0.9, 0.55, 0.36 * sp)],
                       w=0.44, th=0.24, n=18, tip=0.03)
            for a in (-30, 26):  # two loose strands falling over the brow
                H.lock([H.P(a * 0.4, 0.3, 0.2 * sp), H.P(a, s_of_z(5.15), 0.12), H.P(a * 1.3, s_of_z(4.86), 0.07)], w=0.26, th=0.14, n=10, tip=0.03)
            for a in (-70, 70, -110, 110, 150, -150, 180):
                H.lock([H.P(a, 0.15, 0.02), H.P(a, 0.5, 0.1 * sp), H.P(a + (12 if a > 0 else -12), 0.8, 0.26 * sp)],
                       w=0.42, th=0.2, n=12, tip=0.03)
            _around(H, 65, 295, 22, 0.38, 0.16, extra=0.08, lift=0.1, bend=-12 * part, root=0.3)
        else:  # up: soft faux-hawk, top clumps standing up and forward, short sides
            for k, (a, s0) in enumerate(((0, 0.5), (-30, 0.42), (30, 0.42), (180, 0.3), (150, 0.4), (-150, 0.4),
                                         (90, 0.35), (-90, 0.35), (60, 0.45), (-60, 0.45), (120, 0.3), (-120, 0.3))):
                H.lock([H.P(a, s0, 0.0), H.P(a + H.jit(6), s0 * 0.55, 0.16 * sp), H.P(a * 0.6 + H.jit(10), 0.05, 0.36 * sp + H.jit(0.04))],
                       w=0.44, th=0.21, n=12, tip=0.03)
            _fringe(H, (-30, -8, 14, 36), 5.0, w=0.34, th=0.15, flick=14, lift=0.08, root_s=0.3)
            _around(H, 70, 290, 22, 0.36, 0.14, extra=0.05, lift=0.06, bend=10, root=0.35)
        _tufts(H, 5, 0.1, 0.45, length=0.36, lift=0.16 * sp, w=0.32, th=0.15)
        return H

    if name == "short_crop":  # short fade / crop: tight, small textured clumps, short front
        t = o.get("t", 1.0)
        H = Hair(0.08 * t, 0.035 * t, (5.08, 4.62, 4.3), seed)
        if not o.get("no_fringe"):
            _fringe(H, (-40, -20, 0, 20, 40), 5.0, w=0.28, th=0.1, flick=10, lift=0.03, root_s=0.3)
        _around(H, 50, 310, 26, 0.28, 0.1, extra=0.04, lift=0.03, bend=6, root=0.12)
        _tufts(H, 6, 0.05, 0.4, length=0.28, lift=0.07, w=0.26, th=0.1, avoid_front=0)
        return H

    if name == "side_part":  # neat side part, volume swept across the top to the other side
        H = Hair(0.12, 0.055, (5.07, 4.6, 4.28), seed)
        pa = -45 * part  # part line azimuth
        for k in range(7):  # from the part over the top, down the far side
            s0 = 0.12 + 0.07 * k
            a_end = pa + 180 * (1 if part < 0 else -1) * 0.55 + H.jit(8) - k * 6 * part
            H.lock([H.P(pa, s0, 0.0), H.P((pa + a_end) / 2 - 20 * part, 0.15 + 0.04 * k, 0.07), H.P(a_end, s_of_z(5.1 - 0.06 * k), 0.06),
                    H.P(a_end - 8 * part, s_of_z(H.hl(a_end) - 0.06), 0.06)], w=0.4, th=0.16, n=14)
        for k in range(3):  # short side under the part
            a = pa - 30 * part * (k + 1)
            _crown_flow(H, a, s_of_z(H.hl(a) - 0.05), 0.04, 0.34, 0.12, s_root=0.3)
        _around(H, 100, 260, 22, 0.34, 0.13, extra=0.06, lift=0.05, bend=6, root=0.2)
        return H

    if name in ("wavy_medium", "long_straight", "bob"):
        long_ = name == "long_straight"
        bob = name == "bob"
        H = Hair(0.12, 0.07, (5.07, 4.55, 4.3), seed)
        H.taper = 0.2
        pa = 25 * part if not bob else 0
        z_end = o.get("end", 3.62 if long_ else (4.3 if bob else 4.18))
        wave = 0 if long_ else (0.06 if bob else 0.12)
        if bob:  # heavy straight fringe
            _fringe(H, (-48, -30, -12, 6, 24, 42), 4.9, w=0.34, th=0.15, flick=3, lift=0.03, root_s=0.2)
        else:  # parted front, falling to frame the face
            for sgn in (-1, 1):
                for k in range(3):
                    a = pa + sgn * (14 + 16 * k)
                    a1 = sgn * (62 + 6 * k)
                    H.lock([H.P(pa, 0.15 + 0.06 * k, 0.0), H.P(a, s_of_z(5.17), 0.05), H.P(a1, s_of_z(4.9), 0.05),
                            H.P(a1 + sgn * 6, s_of_z(4.6), 0.05 + wave * 0.4), H.P(a1 + sgn * 12, s_of_z(max(z_end, 4.0) + 0.1), 0.08)],
                           w=0.42, th=0.17, n=16)
        for k, a in enumerate(range(70, 295, 16)):  # sides + back hanging
            az = a + H.jit(5)
            back = abs(((az + 180) % 360) - 180) > 140
            sh = abs(((az + 180) % 360) - 180) > 92  # over the shoulders: rest on them (no clipping)
            ze = z_end if (back or not long_) else 4.04
            if long_ and sh and not back:
                ze = 4.04
            wv = wave * (1 if k % 2 else -1)
            pts = [H.P(az, 0.1 + 0.08 * (k % 3), 0.0), H.Z(az, 5.0, 0.03), H.Z(az + wv * 60, 4.6, 0.05 + abs(wv) * 0.3),
                   H.Z(az - wv * 60, max(ze, 4.0) + 0.2, 0.06), H.Z(az + wv * 40, max(ze, 4.02), 0.08 + abs(wv))]
            if ze < 4.0:  # hang free below the head, falling down the back, clear of the torso
                p = H.Z(az, 4.0, 0.08)
                p.y = max(p.y, 0.62)
                pts[-1] = p
                q = Vector((p.x * 0.95, max(p.y + 0.06, 0.64), ze))
                pts.append(q)
            H.lock(pts, w=0.44 * (1 + H.jit(0.1)), th=0.2, n=18, tip=0.3, root=0.9)
        _tufts(H, 4, 0.05, 0.3, length=0.3, lift=0.08, w=0.3, th=0.12)
        return H

    if name == "curly_afro":  # ref: curly afro; many small round curls over a big soft volume
        big = o.get("size", 1.0)
        H = Hair(0.2 * big, 0.13 * big, (5.09, 4.55, 4.25), seed)
        n = int(150 * big)
        ga = math.pi * (3 - math.sqrt(5))
        for i in range(n * 2):
            az = math.degrees(i * ga) % 360
            u = (i + 0.5) / (n * 2)
            s = u ** 0.6 * (s_of_z(H.hl(az)) + 0.04)
            if s > s_of_z(H.hl(az)) + 0.03:
                continue
            p, nn = surf(az, s, H.t(s) - 0.03)
            H.ball(p + nn * H.jit(0.02), (0.13 + H.rng.random() * 0.06) * (0.9 + 0.2 * big))
        return H

    if name in ("bun", "ponytail", "pigtails", "buzz_pony", "topknot"):
        sleek = name in ("bun", "ponytail", "pigtails")
        H = Hair(0.07, 0.05, (5.07, 4.55, 4.28), seed)
        if name in ("buzz_pony", "topknot"):
            H = Hair(0.05, 0.03, (5.1, 4.62, 4.3), seed)
            _around(H, 0, 359, 24, 0.26, 0.09, extra=0.03, lift=0.02, bend=4, root=0.1)
        if name == "bun" or name == "topknot":
            az_b, s_b = o.get("bun_at", (180, 0.3 if name == "bun" else 0.0))
            p, nn = surf(az_b, s_b, H.t(s_b))
            c = p + nn * (0.2 if name == "bun" else 0.14)
            r = 0.26 * o.get("bun", 1.0) * (0.75 if name == "topknot" else 1.0)
            for k in range(6):  # coiled bun: a ring of fat clumps + a top
                a = 2 * math.pi * k / 6
                d = Vector((math.cos(a), math.sin(a), 0)) * r * 0.65
                H.ball(c + d + nn * H.jit(0.03), r * 0.62)
            H.ball(c + nn * r * 0.45, r * 0.7)
            if sleek:
                _combed_to(H, c, range(0, 360, 24), w=0.42, th=0.13)
            if o.get("wisps", True) and name == "bun":  # loose face-framing strands: natural, not helmet
                for sgn in (-1, 1):
                    a = sgn * 64
                    H.lock([H.Z(a, 5.12, 0.02), H.Z(a + sgn * 4, 4.85, 0.04), H.Z(a + sgn * 8, 4.55, 0.06)], w=0.2, th=0.08, n=10)
        if name == "ponytail" or name == "buzz_pony":
            hi = o.get("high", 1.0) if name == "ponytail" else 0.0
            zt = 4.55 + 0.55 * hi
            tie = H.Z(180, zt, 0.04) if zt < ZT else H.P(180, s_of_z(zt), 0.04)
            if name == "ponytail":
                _combed_to(H, tie, range(0, 360, 20), w=0.42, th=0.13)
                _tail(H, tie, L=o.get("length", 1.0), n=7, back=0.4)
                if o.get("bangs"):
                    _fringe(H, (-36, -14, 8, 30), 4.95, w=0.32, th=0.13, flick=12, lift=0.04, root_s=0.3, side=10 * part)
            else:
                _tail(H, tie, L=0.45, spread=0.06, n=3, w=0.26, th=0.2, back=0.25)
            H.tie = (tie, normal_at(tie))
        if name == "pigtails":
            _fringe(H, (-36, -14, 8, 30), 4.95, w=0.32, th=0.13, flick=12, lift=0.04, root_s=0.3)
            for sgn in (-1, 1):
                tie = H.Z(sgn * 105, 4.62, 0.05)
                _combed_to(H, tie, [sgn * a for a in range(70, 175, 20)], w=0.4, th=0.12, z_from=5.3)
                for k in range(4):
                    dx = sgn * (0.12 + 0.04 * k)
                    H.lock([tie, tie + Vector((dx + sgn * 0.15, 0.05 * k, -0.05)), tie + Vector((dx + sgn * 0.25, 0.08 * k, -0.45)),
                            tie + Vector((dx + sgn * 0.2, 0.06 * k, -0.8 + H.jit(0.06)))], w=0.3, th=0.22, n=12, root=0.9)
            _around(H, 100, 260, 30, 0.36, 0.12, extra=0.02, lift=0.03, bend=0, root=0.2)
        return H

    if name == "braids":  # two long braids behind the shoulders
        H = Hair(0.08, 0.05, (5.07, 4.55, 4.3), seed)
        _fringe(H, (-30, -10, 10, 30), 5.02, w=0.3, th=0.12, flick=6, lift=0.03, root_s=0.3)
        _around(H, 60, 300, 24, 0.36, 0.12, extra=0.03, lift=0.03, bend=0, root=0.15)
        for sgn in (-1, 1):
            base = H.Z(sgn * 150, 4.45, 0.04)
            for k in range(7):
                H.ball(base + Vector((sgn * 0.02 * k, 0.08 + 0.03 * k, -0.2 * k)), 0.17 - 0.008 * k, 1.25)
        return H

    if name == "bald_sides":  # grandpa: soft tufts round the sides and back only
        H = Hair(0.07, 0.07, (4.9, 4.5, 4.3), seed, temple=0)
        H.s_min = lambda az: s_of_z(5.02) if abs(((az + 180) % 360) - 180) > 60 else s_of_z(4.7)
        for a in list(range(70, 291, 22)):
            H.lock([H.Z(a, 5.0, 0.02), H.Z(a + 6, 4.7, 0.05), H.Z(a + 10, H.hl(a) - 0.05, 0.08)], w=0.34, th=0.14, n=10)
        return H

    if name == "cloud":  # Wren: fluffy cloud hair (big soft puffs)
        H = style("curly_afro", dict(o, size=1.25))
        return H

    if name == "tuft":  # Pip: crop + one soft clumped tuft standing up on top
        H = style("short_crop", dict(o, no_fringe=False))
        hgt = o.get("height", 1.0)
        top = H.P(0, 0.12, 0.0)
        for k, (dx, dy) in enumerate(((0, 0), (-0.13, 0.08), (0.13, 0.06), (0.0, 0.16))):
            b = top + Vector((dx, dy, -0.05))
            H.lock([b, b + Vector((dx * 0.3, 0.02, 0.28 * hgt)), b + Vector((dx * 0.8 + 0.04, 0.08, 0.55 * hgt)),
                    b + Vector((dx * 1.3 + 0.1, 0.16, (0.78 - 0.1 * k) * hgt))], w=0.36 - 0.04 * k, th=0.26, n=12, tip=0.04, root=1)
        return H

    raise KeyError(name)


def build(name, opts, material, parent, obj_name="HairN"):
    H = style(name, opts or {})
    if (opts or {}).get("under_hat"):  # flatter on top, nothing poking up through a cap / hat crown
        H.t_top = min(H.t_top, 0.06)
        keep = []
        for L in H.locks:  # keep the part of each clump that hangs below the crown of the hat
            pts = [p for p in L["pts"] if p.z < 5.3]
            if len(pts) >= 2:
                L["pts"] = pts
                keep.append(L)
        H.locks = keep
    ob = H.build(obj_name, material, parent, voxel=(opts or {}).get("voxel", 0.024))
    if getattr(H, "tie", None) is not None:  # scrunchie on ponytails
        tie, nn = H.tie
        q = nn.to_track_quat("Z", "Y").to_euler()
        tob = r6.torus("HairTie", 0.15, 0.06, tuple(tie + nn * 0.06), r6.mat("c_hairtie", opts.get("tie_color", "#2a2b33"), 0.6),
                       None, rot=tuple(math.degrees(v) for v in q), segs=(20, 6))
        attach(tob, parent)
    return ob


STYLES = ["messy_fluffy", "messy_fringe", "hero_messy", "short_crop", "side_part", "wavy_medium", "long_straight", "bob",
          "curly_afro", "bun", "ponytail", "pigtails", "buzz_pony", "topknot", "braids", "bald_sides", "cloud", "tuft"]
