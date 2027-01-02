"""Real knees, ankles and elbows for the block people, and a walk whose feet stay where they land.
up(r) turns the four stiff limbs of a rig into ones that bend (same outfit, same pictures). Extra pose keys, degrees: kL kR knee (the foot goes back), fL fR foot (toes up +), eL eR elbow (the forearm comes forward).
gait(d, ...) = the pose after walking d units (divide by the person's size): nothing slides, because the step is driven by the distance and not by the clock."""
import bpy, bmesh, math, numpy as np
import cast
KEYS = ("kL", "kR", "fL", "fR", "eL", "eR"); L1, L2, AN = .95, .67, .38  # thigh, shin, ankle above the sole
for k in KEYS: cast.REST.setdefault(k, 0.0)
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0, 1))
def _sub(o, e, cuts):  # bake the soft edges, cut rings where it bends, keep the picture on every side
    bv = next((m for m in o.modifiers if m.type == "BEVEL"), None); w_ = bv.width if bv else .045; o.modifiers.clear(); me = o.data; dz = o.location.z; b = bmesh.new(); b.from_mesh(me); bmesh.ops.bevel(b, geom=b.edges[:], offset=w_, offset_type="OFFSET", segments=3, profile=.5, affect="EDGES", clamp_overlap=True, material=-1, loop_slide=True)  # (no scene update here: with a whole town in the scene each one takes seconds)
    for z in cuts: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z - dz), plane_no=(0, 0, 1), dist=1e-4)
    for f in b.faces: f.smooth = True
    b.to_mesh(me); b.free()
    w = o.modifiers.new("wn", "WEIGHTED_NORMAL"); w.keep_sharp = False; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); return co.reshape(-1, 3) + np.array(o.location)
def world(o):  # where it is right now, without updating the whole scene (that costs half a second in the town)
    m = o.matrix_basis.copy()
    while o.parent: m = o.parent.matrix_basis @ o.matrix_parent_inverse @ m; o = o.parent
    return m
def up(r):
    if hasattr(r, "jt"): return r
    r.jt = {}; r.jlast = {}; ring = lambda z, b, n: [z + b * (2 * i / n - 1) for i in range(n + 1)]
    for k in ("aL", "aR", "lL", "lR"):
        e = getattr(r, k); o = next(c for c in e.children if c.type == "MESH" and c.name.split(".")[0] == ("arm" if k[0] == "a" else "leg")); r.jt[k] = (o, _sub(o, e, ring(-.80, .18, 8) if k[0] == "a" else ring(-L1, .17, 8) + ring(-L1 - L2, .13, 4)))
    p0 = r.pose
    def pose(p, sway=0.0): p0(p, sway); bend(r, r.p)
    r.pose = pose
    def hand(side, d=1.72):
        import villain_world as VW
        if VW.X.get("pre"): return cast.V((0, 0, 0))
        a = math.radians(r.p.get("e" + side, 0)); q = d - .80; return world(r.aL if side == "L" else r.aR) @ cast.V((.04 if side == "L" else -.04, -q * math.sin(a), -.80 - q * math.cos(a)))
    r.hand = hand; return r
def _rot(c, zc, a, b):  # everything below zc turns by a (radians, about x), eased over the band b
    w = a * sm((zc + b - c[:, 2]) / (2 * b)); y, z = c[:, 1], c[:, 2] - zc; return np.column_stack([c[:, 0], y * np.cos(w) - z * np.sin(w), zc + y * np.sin(w) + z * np.cos(w)])
def bend(r, p):
    for k, (o, c0) in r.jt.items():
        s = k[1]; v = (p.get("e" + s, 0), 0) if k[0] == "a" else (p.get("k" + s, 0), p.get("f" + s, 0))
        if r.jlast.get(k) == v: continue
        r.jlast[k] = v; c = c0
        if k[0] == "a": c = _rot(c, -.80, -math.radians(v[0]), .18)
        else: c = _rot(_rot(c, -L1 - L2, -math.radians(v[1]), .13), -L1, math.radians(v[0]), .17)
        o.data.vertices.foreach_set("co", (c - np.array(o.location)).astype(np.float32).ravel()); o.data.update()
def leg(fwd, upw, P, H):  # hip, knee and foot angles that put the ankle at (fwd, upw) with the sole pitched P
    y = H - upw; D = min(math.hypot(fwd, y), (L1 + L2) * .9995); k = math.pi - math.acos(max(-1, min(1, (L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2)))); a = math.atan2(fwd, y) + math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))); a, k = math.degrees(a), math.degrees(k); return a, k, P - a + k
def gait(d, half=.66, st=.62, lift=.13, H=1.895, bob=.04, arms=28, elbow=15, toe=27, lean=2, ph=0.0, **k):
    """d = distance walked / size; half = half a step; st = how much of the cycle a foot is down (under .5 = a run)"""
    cyc = d / (2 * half / st) + ph; p = {}; ss = {}
    def foot(u):
        pv = lambda x, P: (lambda c, s, h: (x + h - (h * c) - AN * s, -h * s + AN * c))(math.cos(math.radians(P)), math.sin(math.radians(P)), .5 if P < 0 else -.5)
        if u < st: q = u / st; P = 15 * (1 - sm(q / .16)) - toe * sm((q - .60) / .40) ** 1.4; f, h = pv(half - 2 * half * q, P); return f, h, P
        q = (u - st) / (1 - st); a, b = pv(-half, -toe), pv(half, 15); e = q * q * (3 - 2 * q) * .75 + q * .25; P = -toe * (1 - sm(q / .55)) + 15 * sm((q - .45) / .5); return a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e + lift * math.sin(math.pi * q) ** 1.2, P
    w = 2 * math.pi * cyc; h = H - bob * math.cos(2 * w - .5)
    for s, o in (("L", 0), ("R", .5)): f, z, P = foot((cyc + o) % 1); a, kn, ft = leg(f, z, P, h); p["l" + s] = (float(a), 0, 0); p["k" + s] = float(kn); p["f" + s] = float(ft)
    c = math.cos(w + .25)  # + = the left foot is in front
    p.update(aL=(-arms * c + 3, 6, 0), aR=(arms * c + 3, 6, 0), eL=elbow * (1 - .7 * c), eR=elbow * (1 + .7 * c), lean=(lean, 1.6 * math.sin(w), -5 * c), head=(0, 4 * c, -1.2 * math.sin(w)), dz=h - 2, dx=.05 * math.sin(w)); p.update(k); return p
