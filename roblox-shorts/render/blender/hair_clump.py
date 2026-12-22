"""Clump hair (cast v3 hair): Roblox catalog / UGC look, built from chunky sculpted locks instead of cone spikes.

A style is a thin shell that hugs the head (so the scalp never shows between locks) plus many clumps laid over it in
rows. A clump is a curved, flattened tube along a smooth path: it swells a little from the root, keeps its width, then
closes in a soft ROUNDED tip (an ellipse end, not a point). Clumps are NOT fused, so the crease between two locks
shades like the layered locks of avatar-shop hair.

Two meshes come out, both with the "hair" material (recoloured per wearer by web/scene.js):
    HairC      shell + scalp-hugging clumps: rigid on the head
    HairCFlow  the loose locks (bangs, face-framing side locks, nape flicks, buns, top tufts): its origin is the head
               centre, so web/hairmotion.js can rotate it a few degrees there for secondary motion (a rotation about
               the centre of the head slides the locks round the head instead of into the face)

UVs (Blender): u = around the clump, v = along it (0 at the root .. 1 at the tip); glTF flips v, so the web painter
(scene.js hairTexC) sees v=1 at the scalp. The shell sits at v=0.1 (it reads as the dark roots between clumps).
The texture paints a dark-root -> light-tip gradient (or the wearer's dyed `hairTip`), strand lines along each clump
and a soft sheen band.

Coordinates: head space of the unscaled R6 head (Blender, Z up, faces -Y, +X = character's left): cylinder r=0.62,
z 4.01..5.23, edge bevel 0.26, centre HZ=4.62. The meshes are parented in head space, so big-head characters
(body.head > 1) get hair that fits their head.
"""
import math
import random

import bpy  # noqa: F401
import bmesh
from mathutils import Matrix, Vector

import r6
from hair_natural import HZ, IR, C, ZT, surf, s_of_z, normal_at, attach

D = math.radians
HEAD_ORIGIN_Z = 4.0
HATS = {"cap2": "cap", "cap": "cap", "beanie2": "beanie", "beanie": "beanie", "wizard_hat": "wizard"}


def flat(p, off=0.035):
    """p pulled onto the scalp (head surface + off) along the head normal."""
    from hair_natural import ZB, RB
    r = math.hypot(p.x, p.y)
    rc = min(r, IR)
    cx, cy = (p.x / r * rc, p.y / r * rc) if r > 1e-6 else (0.0, 0.0)
    q = Vector((cx, cy, max(ZB, min(ZT, p.z))))
    return q + normal_at(p) * (RB + off)


def smooth01(a, b, x):
    u = max(0.0, min(1.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


class Clumps:
    def __init__(self, t_top=0.14, t_side=0.08, hl=(5.04, 4.56, 4.26), seed=1, temple=0.07, hat=None, hat_z=99.0, hat_vol=()):
        self.t_top, self.t_side, self.hl_z, self.temple = t_top, t_side, hl, temple
        self.rng = random.Random(seed)
        self.locks = []
        self.balls = []
        self.hat, self.hat_z, self.hat_vol = hat, hat_z, hat_vol
        if hat:  # under a hat the shell stays thin up top: the hat sits on it
            self.t_top = min(self.t_top, 0.05)

    # ------------------------------------------------------------------ head surface
    def t(self, s):
        k = max(0.0, min(1.0, 1 - (s - IR * 0.6) / (C + 0.25)))
        return self.t_side + (self.t_top - self.t_side) * k

    def hl(self, az):
        """Hairline height at azimuth: front -> temples (a touch higher) -> above the ears -> nape."""
        a = abs(((az + 180) % 360) - 180)
        f, sd, b = self.hl_z
        if a <= 90:
            return f + (sd - f) * (1 - math.cos(D(a))) + self.temple * math.sin(D(a * 2)) ** 2 * (a < 70)
        return sd + (b - sd) * (1 - math.cos(D(a - 90)))

    def P(self, az, s, lift=0.0):
        return surf(az, max(s, 1e-4), self.t(s) + lift)[0]

    def Z(self, az, z, lift=0.0):
        return self.P(az, s_of_z(min(z, ZT + 0.259)), lift)

    def jit(self, k):
        return (self.rng.random() * 2 - 1) * k

    def under_hat(self, p):
        if self.hat_vol:
            return any(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)) < 1.0 for c, r in self.hat_vol)
        return p.z > self.hat_z

    # ------------------------------------------------------------------ pieces
    def lock(self, pts, w=0.42, th=None, flow=False, tip=0.45, pw=0.6, root=0.72, n=12):
        """A clump along pts (root first). tip: fraction of the length that rounds off; pw: tip roundness
        (0.5 = round as a ball, 1 = soft point)."""
        P = [Vector(p) for p in pts]
        if self.hat:  # under a cap / beanie / hat: the part inside the hat is laid flat on the scalp (the hat sits on
            # it), so the lock comes out from under the rim instead of poking through the hat
            inside = [self.under_hat(p) for p in P]
            if all(inside[1:]):
                return
            if any(inside):
                P = [flat(p) if k else p for p, k in zip(P, inside)]
                th = min(th or w * 0.5, 0.14)
        self.locks.append(dict(pts=P, w=w, th=th or w * 0.5, flow=flow, tip=tip, pw=pw, root=root, n=n))

    def ball(self, c, r, sq=1.0, flow=False, v=0.45):
        self.balls.append((Vector(c), r, sq, flow, v))

    # ------------------------------------------------------------------ build
    def build(self, material, parent, name="HairC", shell=True):
        bms = {False: bmesh.new(), True: bmesh.new()}
        uvs = {k: b.loops.layers.uv.new("UVMap") for k, b in bms.items()}
        if shell:
            self._shell(bms[False], uvs[False])
        for L in self.locks:
            self._tube(bms[L["flow"]], uvs[L["flow"]], L)
        for c, r, sq, flow, v in self.balls:
            self._ball(bms[flow], uvs[flow], c, r, sq, v)
        out = []
        for flow, bm in bms.items():
            if not bm.faces:
                bm.free()
                continue
            bm.normal_update()
            ob = r6._obj(name + ("Flow" if flow else ""), bm, material, None, bevel=0)
            if parent is not None:
                attach(ob, parent, mesh=True)  # head space, origin at the head origin (the neck)
                if flow:  # origin -> the head centre: the pivot for secondary motion
                    k = HZ - HEAD_ORIGIN_Z
                    ob.data.transform(Matrix.Translation((0, 0, -k)))
                    ob.location = (0, 0, k)
            out.append(ob)
        return out

    def _shell(self, bm, uvl, NA=48, NS=14):
        """Open shell: offset t(s) over the scalp, tucking into the head at the hairline (no visible rim)."""
        rows = []
        for i in range(NA + 1):
            az = 360 * i / NA
            s1 = s_of_z(self.hl(az))
            col = []
            for j in range(NS + 1):
                u = j / NS
                s = s1 * u
                tuck = smooth01(0.82, 1.0, u)
                off = self.t(s) * (1 - tuck) - 0.05 * tuck
                col.append(bm.verts.new(surf(az, max(s, 1e-4), off)[0]))
            rows.append(col)
        for i in range(NA):
            for j in range(NS):
                f = bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
                for lp, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                    lp[uvl].uv = (a / NA * 6, 0.1)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)

    def _tube(self, bm, uvl, L, sides=8):
        n = L["n"]
        # denser rings towards the tip, where the rounded end needs them
        ss = [1 - (1 - i / (n - 1)) ** 1.35 for i in range(n)]
        pts = r6._catmull(L["pts"], 40)
        cum = [0.0]
        for i in range(1, len(pts)):
            cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
        tot = cum[-1] or 1.0

        def at(s):
            d = s * tot
            k = 0
            while k < len(cum) - 2 and cum[k + 1] < d:
                k += 1
            u = (d - cum[k]) / max(cum[k + 1] - cum[k], 1e-9)
            return pts[k].lerp(pts[k + 1], u), (pts[k + 1] - pts[k]).normalized()

        rings = []
        w, th, tipL, pw, root = L["w"], L["th"], L["tip"], L["pw"], L["root"]
        Op = None
        for s in ss:
            p, T = at(s)
            # frame: the head normal where it is well defined, else the previous ring's frame carried along (no twist
            # when a clump stands straight out from the head, e.g. Milo's swept-up locks)
            On = normal_at(p)
            On = On - On.dot(T) * T
            if Op is None:
                O = On if On.length > 1e-4 else Vector((0, -1, 0)) - Vector((0, -1, 0)).dot(T) * T
            else:
                O = Op - Op.dot(T) * T
                k = smooth01(0.25, 0.7, On.length)
                if k > 0:
                    O = O.normalized() * (1 - k) + On.normalized() * k
                    O = O - O.dot(T) * T
            O = O.normalized() if O.length > 1e-6 else Vector((0, 0, 1))
            Op = O
            S = T.cross(O).normalized()
            fr = root + (1 - root) * smooth01(0.0, 0.22, s)
            u = max(0.0, (s - (1 - tipL)) / tipL)
            ft = max(0.0, 1 - u * u) ** pw
            f = fr * ft * (1 + 0.07 * math.sin(math.pi * s))
            if s >= 1:
                ring = [bm.verts.new(p)]
            else:
                ring = []
                for j in range(sides):
                    q = 2 * math.pi * j / sides
                    # lens section, a little flatter on the scalp side; centre pushed outward so the clump sits ON the hair
                    so = math.sin(q)
                    ring.append(bm.verts.new(p + S * (math.cos(q) * w / 2 * f) + O * ((so * (1.0 if so > 0 else 0.7)) * th / 2 * f + th * 0.18 * f)))
            rings.append((ring, s))
        for i in range(len(rings) - 1):
            (r0, s0), (r1, s1) = rings[i], rings[i + 1]
            for j in range(sides):
                k = (j + 1) % sides
                if len(r1) == 1:
                    f = bm.faces.new((r0[j], r0[k], r1[0]))
                    for lp, uv in zip(f.loops, ((j / sides, s0), ((j + 1) / sides, s0), ((j + 0.5) / sides, 1.0))):
                        lp[uvl].uv = uv
                else:
                    f = bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
                    for lp, uv in zip(f.loops, ((j / sides, s0), ((j + 1) / sides, s0), ((j + 1) / sides, s1), (j / sides, s1))):
                        lp[uvl].uv = uv
        r0 = rings[0][0]
        c = bm.verts.new(sum((v.co for v in r0), Vector()) / len(r0))
        for j in range(sides):
            k = (j + 1) % sides
            f = bm.faces.new((r0[k], r0[j], c))
            for lp in f.loops:
                lp[uvl].uv = (j / sides, 0.0)

    def _ball(self, bm, uvl, c, r, sq, v):
        tmp = bmesh.new()
        bmesh.ops.create_uvsphere(tmp, u_segments=16, v_segments=10, radius=r)
        bmesh.ops.scale(tmp, vec=(1, 1, sq), verts=tmp.verts)
        bmesh.ops.translate(tmp, vec=c, verts=tmp.verts)
        me = bpy.data.meshes.new("tmp")
        tmp.to_mesh(me)
        tmp.free()
        n0 = len(bm.faces)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            for lp in f.loops:
                co = lp.vert.co - c
                lp[uvl].uv = (math.atan2(co.x, co.y) / (2 * math.pi) * 3, v + 0.25 * max(-1, min(1, co.z / (r * sq))))


# ====================================================================== building blocks
def layer(H, a0, a1, step, w, th, s_root=0.08, extra=0.06, lift=0.1, bend=10, mid=0.0, flow=False, jit_az=5, jit_z=0.06,
          tip=0.45, pw=0.6, n=12):
    """A row of clumps around the head from near the crown down to the hairline (-extra), tips lifting off by lift."""
    a, i = a0, 0
    while a <= a1 + 1e-6:
        az = a + H.jit(jit_az)
        b = bend * (1 if i % 2 else -1) * (0.6 + 0.4 * H.rng.random())
        ze = H.hl(az) - extra - H.rng.random() * jit_z
        s0 = s_root + H.rng.random() * 0.08
        se = s_of_z(ze)
        sm = s0 + (se - s0) * 0.55
        H.lock([H.P(az - b * 0.3, s0, 0.0), H.P(az, sm, mid), H.P(az + b * 0.6, se - 0.12, lift * 0.45), H.P(az + b, se, lift)],
               w=w * (1 + H.jit(0.1)), th=th, flow=flow, tip=tip, pw=pw, n=n)
        a += step
        i += 1


def tufts(H, azs, s_lo, s_hi, length=0.42, lift=0.2, w=0.4, th=0.22, flow=True, back=0.0):
    """Short fluffy locks on top, rising off the head and falling outward: break the helmet silhouette."""
    for az in azs:
        az = az + H.jit(8)
        s0 = H.rng.uniform(s_lo, s_hi)
        H.lock([H.P(az, s0, 0.0), H.P(az + H.jit(6), s0 + length * 0.5, lift * 0.7), H.P(az + H.jit(10) + back, s0 + length, lift)],
               w=w * (1 + H.jit(0.12)), th=th, flow=flow, tip=0.55, pw=0.65, n=11)


def bang(H, root_az, root_s, end_az, end_z, lift=0.06, w=0.42, th=0.2, flick=0.0, flow=True, mid_lift=0.06, pw=0.62, tip=0.5, n=16):
    """A fringe clump from the top of the head over the front edge, ending at end_z on the forehead; flick lifts the
    tip off the face (outward)."""
    p0 = H.P(root_az, root_s, 0.0)
    p1 = H.P((root_az * 0.4 + end_az * 0.6), s_of_z(ZT + 0.2), mid_lift)
    p2 = H.Z(end_az * 0.85 + root_az * 0.15, end_z + 0.2, lift * 0.8 + 0.02)
    p3 = H.Z(end_az, end_z, lift + flick)
    H.lock([p0, p1, p2, p3], w=w, th=th, flow=flow, tip=tip, pw=pw, n=n)


def side_lock(H, az, z_end, w=0.36, th=0.18, lift=0.06, fwd=0.0, flow=True, z0=None):
    """Face-framing lock falling down in front of the ear."""
    z0 = z0 if z0 is not None else ZT + 0.12
    sg = 1 if az > 0 else -1
    H.lock([H.Z(az + sg * 8, z0, 0.0), H.Z(az, ZT - 0.05, 0.04), H.Z(az - sg * fwd * 0.5, (z0 + z_end) / 2 - 0.15, lift * 0.7),
            H.Z(az - sg * fwd, z_end, lift)], w=w, th=th, flow=flow, tip=0.5, pw=0.62, n=14)


def coil(H, az, s, r=0.12, turns=0.8, h=0.1, w=0.17, flow=False):
    """A curl: a short tube coiling over the hair surface."""
    p, n = surf(az, s, H.t(s))
    t1 = n.cross(Vector((0, 0, 1)))
    if t1.length < 1e-3:
        t1 = Vector((1, 0, 0))
    t1.normalize()
    t2 = n.cross(t1).normalized()
    a0 = H.rng.random() * 2 * math.pi
    pts = []
    for k in range(7):
        a = a0 + turns * 2 * math.pi * k / 6
        pts.append(p + n * (h * k / 6 - 0.03) + (t1 * math.cos(a) + t2 * math.sin(a)) * r * (1 - 0.25 * k / 6))
    H.lock(pts, w=w, th=w * 0.8, flow=flow, tip=0.35, pw=0.55, root=0.85, n=10)


# ====================================================================== styles
def style(name, o):
    seed = o.get("seed", sum(map(ord, name)))
    hat = o.get("hat")
    hat_z = o.get("hat_z", 99.0)
    kw = dict(seed=seed, hat=hat, hat_z=hat_z, hat_vol=o.get("hat_vol", ()))
    hooded = o.get("hooded", False)

    if name == "fluffy_swept":  # Blokko: fluffy messy, side-swept bangs (from his left to his right), soft tufts
        H = Clumps(0.17, 0.1, (5.02, 4.52, 4.24), **kw)
        sw = o.get("sweep", -1)  # bangs sweep towards -X (his right)
        if hooded:  # just the fringe peeking out of the hood opening, rooted under its rim
            for i, (ra, ea, ez) in enumerate(((30, 10, 4.9), (14, -12, 4.86), (-4, -32, 4.9), (44, 30, 4.94), (-20, -48, 4.96))):
                H.lock([H.Z(ra * -sw, 5.06, -0.03), H.Z((ra * 0.4 + ea * 0.6) * -sw, 4.96, 0.03), H.Z(ea * -sw, ez - 0.06, 0.05)],
                       w=0.4, th=0.18, flow=True, tip=0.55, pw=0.62, n=12)
            return H
        for i, (ra, ea, ez, w) in enumerate(((40, 2, 4.9, 0.46), (60, 24, 4.95, 0.42), (18, -22, 4.86, 0.46), (0, -44, 4.9, 0.44),
                                             (-16, -62, 4.98, 0.4), (78, 48, 4.99, 0.38))):
            bang(H, ra * -sw * 0.6, 0.2 + 0.05 * (i % 2), ea * -sw, ez + H.jit(0.02), lift=0.07, w=w, th=0.24, flick=0.05 * (i % 2),
                 mid_lift=0.1)
        for az in (-80, 80):
            side_lock(H, az, 4.42, w=0.4, th=0.22, lift=0.08, fwd=10)
        layer(H, 60, 300, 20, 0.46, 0.24, extra=0.12, lift=0.12, bend=12)                       # inner row, to the hairline
        layer(H, 70, 290, 28, 0.44, 0.24, s_root=0.22, extra=-0.12, lift=0.2, bend=-14, mid=0.05)  # outer row: shorter, flicking out
        layer(H, 110, 250, 34, 0.4, 0.22, extra=0.2, lift=0.16, bend=16, flow=True, s_root=0.5)    # nape flicks
        if not hat:
            tufts(H, (0, 50, 100, 150, 200, 250, 300, 330), 0.02, 0.3, length=0.48, lift=0.24, w=0.44, th=0.24)
        return H

    if name == "space_buns":  # Mia: two buns up top, blunt-ish front bangs, face-framing tendrils
        H = Clumps(0.1, 0.07, (5.04, 4.55, 4.28), **kw)
        for i, a in enumerate((-48, -29, -10, 10, 29, 48)):
            bang(H, a * 0.4, 0.24, a, 4.9 + 0.03 * (i % 2) + H.jit(0.015), lift=0.06, w=0.38, th=0.2, flick=0.03, mid_lift=0.06)
        for az in (-74, 74):
            side_lock(H, az, 4.22, w=0.26, th=0.15, lift=0.08, fwd=14)
        buns = []
        for sx in (-1, 1):
            c = H.P(sx * 64, 0.5, 0.0) + Vector((sx * 0.06, 0.04, 0.2))
            buns.append(c)
            if not o.get("no_buns"):
                H.ball(c, 0.3, 0.95, flow=True)
                for k in range(5):  # locks coiled round the bun, like a twisted knot
                    a0 = 2 * math.pi * k / 5
                    pts = []
                    for j in range(6):
                        a = a0 + sx * 1.6 * j / 5
                        pts.append(c + Vector((math.cos(a) * 0.29, math.sin(a) * 0.29, -0.16 + 0.34 * j / 5)) * (1 - 0.35 * (j / 5) ** 2))
                    H.lock(pts, w=0.22, th=0.17, flow=True, tip=0.35, pw=0.6, root=0.9, n=12)
        # sleek locks combed up to the buns (sides/back) and a part down the middle
        for az in range(20, 181, 22):
            for sx in (-1, 1):
                a = sx * az
                c = buns[0 if sx < 0 else 1]
                p0 = H.Z(a, H.hl(a) + 0.03, 0.0)
                pm = H.P(a * 0.8 + sx * 5, max(0.3, s_of_z(H.hl(a)) * 0.45), 0.02)
                H.lock([p0, pm, c + (pm - c) * 0.35], w=0.42, th=0.14, tip=0.3, pw=0.8, root=1.0, n=12)
        return H

    if name == "curtain_cap":  # Kai: fluffy curtain bangs (parted in the middle) + fluffy sides, under a backwards cap
        H = Clumps(0.14, 0.1, (5.03, 4.52, 4.24), **kw)
        for sg in (-1, 1):
            for k, (ea, ez) in enumerate(((8, 4.84), (26, 4.76), (44, 4.66), (62, 4.56))):  # longer to the temples: out under the cap
                bang(H, sg * 4, 0.3, sg * ea, ez + H.jit(0.015), lift=0.08 + 0.02 * k, w=0.44, th=0.26, flick=0.05, mid_lift=0.1)
            side_lock(H, sg * 82, 4.38, w=0.42, th=0.24, lift=0.1, fwd=12)
        layer(H, 70, 290, 20, 0.46, 0.26, s_root=0.3, extra=0.12, lift=0.12, bend=12)
        layer(H, 80, 280, 30, 0.44, 0.26, s_root=0.5, extra=0.0, lift=0.22, bend=-14, flow=True)  # fluffy flicks under the cap
        if not hat:
            tufts(H, (20, 70, 120, 170, 220, 270, 320), 0.02, 0.3, length=0.46, lift=0.22, w=0.44, th=0.24)
        return H

    if name == "emo_swoop":  # Theo: long swoop of bangs over his right eye, choppy layered back, blue tips (hairTip)
        H = Clumps(0.15, 0.09, (5.04, 4.5, 4.18), **kw)
        sg = o.get("over", -1)  # -1: over the character's right eye (-X)
        for k, (ra, ea, ez, w) in enumerate(((60, 22, 4.86, 0.4), (40, -2, 4.62, 0.48), (22, -22, 4.46, 0.5), (6, -42, 4.42, 0.48),
                                             (-10, -60, 4.5, 0.42), (-26, -74, 4.6, 0.36))):
            bang(H, -sg * ra, 0.16 + 0.04 * (k % 2), -sg * ea, ez, lift=0.09, w=w, th=0.22, flick=0.0, mid_lift=0.1, tip=0.55, pw=0.75, n=18)
        side_lock(H, -sg * 80, 4.4, w=0.34, th=0.2, lift=0.08, fwd=8)
        layer(H, 70, 290, 18, 0.44, 0.22, extra=0.18, lift=0.14, bend=10, pw=0.8)
        layer(H, 80, 280, 26, 0.42, 0.22, s_root=0.24, extra=0.02, lift=0.22, bend=-12, flow=True, pw=0.8)   # choppy layer
        tufts(H, (140, 180, 220, 100, 260), 0.05, 0.3, length=0.4, lift=0.2, w=0.42, th=0.22)
        return H

    if name == "fluffy_curls":  # Leo: big soft curly top, short sides
        H = Clumps(0.2, 0.06, (5.06, 4.62, 4.32), **kw)
        n = int(o.get("n", 62))
        ga = math.pi * (3 - math.sqrt(5))
        for i in range(n):
            az = math.degrees(i * ga) % 360
            u = (i + 0.5) / n
            s_max = s_of_z(max(H.hl(az), 4.86))
            s = u ** 0.62 * s_max
            coil(H, az, s, r=0.13 + H.rng.random() * 0.05, turns=0.65 + H.rng.random() * 0.25, h=0.16, w=0.25, flow=False)
        for i, a in enumerate((-40, -20, 0, 20, 40)):  # a few curls tumbling onto the forehead
            coil(H, a, s_of_z(5.0), r=0.11, turns=0.8, h=0.08, w=0.2, flow=True)
        return H

    if name == "wolf_cut":  # Nova: shaggy layered wolf cut, curtain fringe, long flicky nape layers (purple tips)
        H = Clumps(0.15, 0.09, (5.04, 4.5, 4.2), **kw)
        for sg in (-1, 1):
            for k, (ea, ez) in enumerate(((8, 4.9), (26, 4.82), (44, 4.74))):
                bang(H, sg * 6, 0.3, sg * ea, ez + H.jit(0.02), lift=0.08 + 0.03 * k, w=0.38, th=0.2, flick=0.03, mid_lift=0.08, pw=0.75)
            for k, ze in enumerate((4.3, 4.12)):  # shaggy face-framing layers to the jaw
                side_lock(H, sg * (66 + 12 * k), ze, w=0.36, th=0.2, lift=0.1 + 0.06 * k, fwd=10)
        layer(H, 70, 290, 17, 0.42, 0.22, extra=0.18, lift=0.14, bend=10, pw=0.75)
        layer(H, 78, 282, 24, 0.4, 0.22, s_root=0.3, extra=0.0, lift=0.26, bend=-14, flow=True, pw=0.75)       # shag layer flicking out
        for k, az in enumerate(range(120, 241, 20)):  # the mullet: long nape layers resting on the back, flicking out
            p0 = H.Z(az, 4.75, 0.0)
            p1 = H.Z(az, 4.3, 0.06)
            p2 = Vector(H.Z(az, 4.05, 0.1))
            p2.y = max(p2.y, 0.72)
            p3 = Vector((p2.x * 1.1, max(p2.y + 0.12, 0.84), 3.9 + 0.05 * (k % 2)))
            H.lock([p0, p1, p2, p3], w=0.4, th=0.2, flow=True, tip=0.5, pw=0.75, n=14)
        if not hat:
            tufts(H, (0, 60, 120, 180, 240, 300), 0.02, 0.3, length=0.42, lift=0.2, w=0.42, th=0.22)
        return H

    if name == "anime_up":  # Milo: white hair swept up and back in big soft rounded clumps (one anime look in the crew)
        H = Clumps(0.1, 0.07, (5.0, 4.6, 4.36), **kw)
        sp = o.get("size", 1.0)
        rows = ((9, 4.92, 0.9, 0.3, 0.44, 0.36), (7, 5.14, 1.05, 0.2, 0.44, 0.38), (4, 5.24, 0.95, 0.05, 0.42, 0.36))
        for r, (cnt, z0, L, out, w, th) in enumerate(rows):
            for i in range(cnt):
                az = 360 * (i + 0.5 * (r % 2)) / cnt + H.jit(6)
                p0 = H.Z(az, z0, 0.0) if z0 < ZT + 0.2 else H.P(az, 0.25 + 0.1 * r, 0.0)
                nrm = normal_at(p0)
                d = (nrm * out * 0.7 + Vector((0, 0.55 + 0.1 * r, 1.0))).normalized()
                L = L * (0.85 + 0.3 * H.rng.random())
                bendv = Vector((-p0.x * 0.25, 0.4, -0.05))  # tips bend back and in: the clumps gather up, not a fan
                p1 = p0 + d * L * 0.35 * sp
                p2 = p0 + d * L * 0.7 * sp + bendv * 0.15
                p3 = p0 + d * L * sp + bendv * 0.4
                H.lock([p0 - nrm * 0.08, p1, p2, p3], w=w, th=th, flow=True, tip=0.6, pw=0.95, root=0.8, n=14)
        return H

    if name == "neat_part":  # Tim: neat side part, volume swept across the top, one cowlick at the crown
        H = Clumps(0.12, 0.06, (5.06, 4.6, 4.28), **kw)
        part = o.get("part", 1)  # +1: parted on his left
        pa = 50 * part
        for k in range(8):  # from the part line over the top, down the far side, neat
            a_root = pa + H.jit(3)
            s0 = 0.1 + 0.08 * k
            a_end = -part * (10 + 16 * k)
            H.lock([H.P(a_root, s0 * 0.6, 0.0), H.P((a_root + a_end) / 2, 0.42, 0.07), H.Z(a_end, 5.0 - 0.02 * k, 0.06),
                    H.Z(a_end - 6 * part, max(H.hl(a_end) - 0.02, 4.6), 0.05)], w=0.46, th=0.2, tip=0.4, pw=0.7, n=14,
                   flow=k < 3)
        for k in range(4):  # short neat side below the part
            a = pa + part * (18 + 22 * k)
            layer(H, a, a, 1, 0.4, 0.17, s_root=0.35, extra=0.04, lift=0.04, bend=4)
        layer(H, 110, 250, 20, 0.42, 0.18, extra=0.04, lift=0.05, bend=5)
        if not hat:
            c = H.P(175, 0.3, 0.0)
            H.lock([c + Vector((0, -0.04, -0.04)), c + Vector((0.0, 0.02, 0.16)), c + Vector((0.04, 0.14, 0.26)), c + Vector((0.08, 0.3, 0.24))],
                   w=0.3, th=0.14, flow=True, tip=0.6, pw=0.85, root=1.0, n=12)  # the cowlick: one lock sticking up and curling over
        return H

    if name == "fluffy_undercut":  # Zack: blond fluffy top flopping forward, short tight sides (undercut)
        H = Clumps(0.2, 0.035, (5.06, 4.68, 4.4), temple=0.04, **kw)
        for k, a in enumerate((-54, -32, -10, 12, 34, 56)):  # top clumps from the crown flopping forward over the front edge
            lf = 0.14 + 0.04 * (k % 2)
            H.lock([H.P(180 - a * 0.4, 0.34 + 0.1 * (k % 2), 0.0), H.P(180 - a * 0.2, 0.06, 0.2), H.P(a * 0.6, 0.18, 0.28),
                    H.P(a * 0.85, s_of_z(ZT + 0.16), 0.26), H.Z(a, 4.98 + 0.05 * (k % 2) + H.jit(0.02), lf)],
                   w=0.5, th=0.3, flow=True, tip=0.4, pw=0.6, n=16)
        for k, az in enumerate(range(60, 301, 30)):  # sides/back of the top: flowing out and down over the short sides
            sg = 1 if az < 180 else -1
            H.lock([H.P(az, 0.15, 0.0), H.P(az + 5 * sg, 0.5, 0.2), H.P(az + 10 * sg, s_of_z(5.02), 0.22)],
                   w=0.52, th=0.3, flow=True, tip=0.55, pw=0.6, n=12)
        return H

    if name == "slick_back":  # Rex: slicked back, a little volume on top, tips flicking out behind (crimson via hairTip)
        H = Clumps(0.14, 0.06, (5.12, 4.66, 4.3), **kw)
        for k, a in enumerate((-50, -30, -10, 10, 30, 50)):  # from the front hairline, up over the top, to the back
            p0 = H.Z(a, 5.12 + 0.0012 * abs(a), -0.03)
            p1 = H.P(a * 0.9, s_of_z(5.2), 0.34 - 0.003 * abs(a))
            p2 = H.P(a * 0.7, 0.16, 0.36 - 0.003 * abs(a))
            p3 = H.P(180 - a * 0.9, 0.4, 0.1)
            p4 = H.P(180 - a * 1.1, s_of_z(4.86), 0.18)
            p5 = H.P(180 - a * 1.25, s_of_z(4.62), 0.34)
            H.lock([p0, p1, p2, p3, p4, p5], w=0.36, th=0.24, flow=k in (0, 5), tip=0.35, pw=0.85, n=20)
        for a in (-70, 70, -95, 95, -120, 120, -145, 145):  # sides combed back, flicking out behind the ears
            sg = 1 if a > 0 else -1
            H.lock([H.Z(a, 5.05, 0.0), H.Z(a + sg * 25, 4.82, 0.05), H.Z(a + sg * 50, 4.62, 0.12), H.Z(a + sg * 62, 4.5, 0.24)],
                   w=0.42, th=0.18, flow=abs(a) > 100, tip=0.4, pw=0.85, n=14)
        layer(H, 150, 210, 30, 0.42, 0.18, s_root=0.6, extra=0.05, lift=0.2, bend=10, flow=True, pw=0.85)
        H.lock([H.P(14, 0.3, 0.08), H.Z(22, 5.08, 0.1), H.Z(30, 4.86, 0.08), H.Z(26, 4.74, 0.1)], w=0.24, th=0.14, flow=True, tip=0.5, pw=0.8)
        return H

    raise KeyError(name)


STYLES = ("fluffy_swept", "space_buns", "curtain_cap", "emo_swoop", "fluffy_curls", "wolf_cut", "anime_up", "neat_part",
          "fluffy_undercut", "slick_back")
# the v2 spike style names still resolve (to the new look) so an old spec keeps building
ALIASES = {"anime_spiky": "fluffy_swept", "cap_fringe": "curtain_cap", "emo_bangs": "emo_swoop", "curly_top": "fluffy_curls",
           "gravity_up": "anime_up", "neat_cowlick": "neat_part", "wild_spiky": "fluffy_undercut", "slick_spikes": "slick_back"}


# hat volumes (castlib_v2 a_cap_v2 / a_beanie_v2 / a_wizard_hat, world space of an unscaled head): ellipsoids
# (centre, radii), a touch smaller than the hat so the lock surfaces right at its rim
HAT_VOL = {"cap": [((0, 0.04, HZ + 0.62), (0.84, 0.87, 0.48))],
           "beanie": [((0, 0.08, HZ + 0.66), (0.84, 0.87, 0.58))],
           "wizard": [((0, 0.04, HZ + 1.0), (0.98, 0.98, 0.3))]}


def hat_of(build):
    """(hat kind, head-space z of its rim, head-space hat volumes) from a merged build. Hats are not scaled with a big
    head, so their volumes are mapped into the head's own (unscaled) space here."""
    hs = build.get("body", {}).get("head", 1.0)
    for a in build.get("accessories", []):
        k = HATS.get(a["type"])
        if k:
            rim = {"cap": HZ + 0.2, "beanie": HZ + 0.42, "wizard": HZ + 0.7}[k]
            m = lambda z: HEAD_ORIGIN_Z + (z - HEAD_ORIGIN_Z) / hs  # noqa: E731
            vols = [((c[0] / hs, c[1] / hs, m(c[2])), tuple(x / hs for x in r)) for c, r in HAT_VOL[k]]
            return k, m(rim), vols
    return None, 99.0, ()


def build(name, opts, material, parent):
    name = ALIASES.get(name, name)
    return style(name, opts or {}).build(material, parent)
