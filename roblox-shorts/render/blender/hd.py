"""High-detail building blocks (all our own shapes): quilted / ribbed / folded cloth tubes, fur, pipes, lofts. Blender axes: x right, -y front, z up."""
import math, random
import bmesh, r6
sq = lambda v, e: math.copysign(abs(v) ** e, v)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))


def tube(nm, m, root, R, z0, z1, nz=60, n=112, e=.3, caps=True, c=(0, 0)):
    """Closed rounded-square tube; R(t, a) -> (half width, half depth) with t 0..1 from z0 to z1, a = angle (front = -pi/2)."""
    bm = bmesh.new(); L = []
    for j in range(nz + 1):
        t = j / nz; L.append([bm.verts.new((c[0] + rx * sq(math.cos(a), e), c[1] + ry * sq(math.sin(a), e), z0 + (z1 - z0) * t)) for a in [2 * math.pi * (k + .5) / n for k in range(n)] for rx, ry in (R(t, a),)])
    for j in range(nz):
        for k in range(n): bm.faces.new((L[j][k], L[j][(k + 1) % n], L[j + 1][(k + 1) % n], L[j + 1][k]))
    if caps: bm.faces.new(L[0][::-1]); bm.faces.new(L[-1])
    return r6._obj(nm, bm, m, root, bevel=0.0, smooth=True)


def puffer(nm, m, root, x, y, z0, z1, rows, amp=.05, seed=1, end=.09, **k):
    """Quilted down jacket: fat rows, deep seams, little puckers running out of every seam."""
    rng = random.Random(seed); ph = [[(rng.randrange(17, 41), rng.random() * 6.28, rng.uniform(.5, 1)) for _ in range(3)] for _ in range(rows + 1)]
    def R(t, a):
        q = t * rows; i = min(rows - 1, int(q)); p = q - i; b = (4 * p * (1 - p)) ** .42; near = i if p < .5 else i + 1; d = min(p, 1 - p)
        pk = sum(w * math.sin(f * a + s) for f, s, w in ph[near]) / 3 * math.exp(-d * 5.5) * (1 - math.exp(-d * 26)); big = .012 * math.sin(3 * a + i * 2.1 + seed)
        o = amp * (b - 1) + .016 * pk + big * b - end * (1 - sm(0, .06, t)) * .6 - end * (1 - sm(0, .05, 1 - t)) * .8; return x + o, y + o
    return tube(nm, m, root, R, z0, z1, nz=rows * 18, **k)


def rib(nm, m, root, x, y, z0, z1, n=46, d=.012, **k):
    """Knitted cuff / hem."""
    def R(t, a): o = d * math.sin(n * a) - .035 * (1 - sm(0, .3, t)) - .035 * (1 - sm(0, .3, 1 - t)); return x + o, y + o
    return tube(nm, m, root, R, z0, z1, nz=14, n=n * 6, **k)


def cloth(nm, m, root, x, y, z0, z1, seed=1, fold=.022, bunch=.0, **k):
    """Trouser leg / sleeve: soft diagonal folds, heavier where it bunches at the bottom."""
    rng = random.Random(seed); W = [(rng.uniform(1, 3), rng.uniform(9, 22), rng.random() * 6.28, rng.random()) for _ in range(6)]
    def R(t, a):
        f = sum(w * abs(math.sin(ka * a * .5 + kz * t + s)) ** 1.6 for ka, kz, s, w in ((round(q[0]), *q[1:]) for q in W)) / 3; b = 1 + bunch * (1 - sm(0, .35, t)) * 3; o = fold * b * (f - .5) - .06 * (1 - sm(0, .05, 1 - t)) - .02 * (1 - sm(0, .03, t)); return x + o, y + o
    return tube(nm, m, root, R, z0, z1, nz=70, **k)


def pipe(nm, m, root, P, r=.02, n=8, closed=False):
    """Round cord through points."""
    from mathutils import Vector
    P = [Vector(p) for p in P]; bm = bmesh.new(); L = []; N = len(P)
    for i, p in enumerate(P):
        d = ((P[(i + 1) % N] if closed or i < N - 1 else p) - (P[i - 1] if closed or i else p)).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); v = d.cross(u)
        L.append([bm.verts.new(p + r * (math.cos(a) * u + math.sin(a) * v)) for a in [2 * math.pi * k / n for k in range(n)]])
    for i in range(N if closed else N - 1):
        for k in range(n): bm.faces.new((L[i][k], L[i][(k + 1) % n], L[(i + 1) % N][(k + 1) % n], L[(i + 1) % N][k]))
    if not closed: bm.faces.new(L[0]); bm.faces.new(L[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return r6._obj(nm, bm, m, root, bevel=0.0, smooth=True)


def fur(nm, m, root, P, r=.12, seed=1, closed=True, per=26):
    """Fluffy trim: hundreds of small tufts around a cord."""
    from mathutils import Vector
    rng = random.Random(seed); P = [Vector(p) for p in P]; pipe(nm + "C", m, root, P, r * .8, 10, closed); bm = bmesh.new(); N = len(P)
    for i in range(N if closed else N - 1):
        a, b = P[i], P[(i + 1) % N]; d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); v = d.cross(u)
        for _ in range(per):
            t, th = rng.random(), rng.random() * 6.28; o = math.cos(th) * u + math.sin(th) * v; s = a.lerp(b, t) + o * r * .62; tip = s + o * r * rng.uniform(.5, .85) + d * rng.uniform(-.5, .5) * r + Vector((0, 0, -.25 * r)); w = r * .26; c1 = d * w; c2 = d.cross(o) * w
            q = [bm.verts.new(s + c1), bm.verts.new(s + c2), bm.verts.new(s - c1), bm.verts.new(s - c2)]; T = bm.verts.new(tip)
            for k in range(4): bm.faces.new((q[k], q[(k + 1) % 4], T))
    return r6._obj(nm, bm, m, root, bevel=0.0, smooth=True)


def loft(nm, m, root, S, e=.35, n=64, cap=True):
    """Body along y from stations (y, half width, z bottom, z top[, shape e])."""
    bm = bmesh.new(); L = []; from_ = S; S = []
    for a, b in zip(from_, from_[1:]):  # smooth in-between stations
        for k in range(6): t = k / 6; S.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
    S.append(from_[-1])
    for s in S:
        ee = s[4] if len(s) > 4 else e; zc, zh = (s[2] + s[3]) / 2, (s[3] - s[2]) / 2; L.append([bm.verts.new((s[1] * sq(math.cos(a), ee), s[0], zc + zh * sq(math.sin(a), ee))) for a in [2 * math.pi * (k + .5) / n for k in range(n)]])
    for i in range(len(L) - 1):
        for k in range(n): bm.faces.new((L[i][k], L[i][(k + 1) % n], L[i + 1][(k + 1) % n], L[i + 1][k]))
    if cap: bm.faces.new(L[0]); bm.faces.new(L[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return r6._obj(nm, bm, m, root, bevel=0.0, smooth=True)
