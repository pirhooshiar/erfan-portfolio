"""In This World, Every Sneeze Teleports You... I Sneeze 40 Times a Day. The whole film, in Blender (built like onelie.py).
Local CPU test renders (Mesa llvmpipe) leak one memfd mapping per GPU buffer per frame; raise `sysctl -w vm.max_map_count=4000000` or the process segfaults after ~8 frames (not seen with a real GPU).
python sneeze.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--times 0.2,0.8] [--list]   (frames: DIR/f_00001.jpg, numbered on the film's own clock)
The gimmick: a sneeze is a white puff (puff()) and the person is gone. Every set is built at the origin; only the set of the current shot renders.
Main rigs (max, pip, maxmom, maxdad, mailman) are placed with act(); everyone else is an instanced extra placed with ext() (one posed source rig per name, any number of copies)."""
import argparse, math, random, os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector as V, Matrix, Euler, noise
import film as F, cast
from film import M, box, cyl, blob, inst, light, aim, house, lamp, tree, cat, text, mesh, link, ez, back, keyed, walk, run, alive
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k, default=d) for k, d in (("out", "out/sneeze"), ("shots", ""), ("part", "0/1"), ("times", ""))]; ap.add_argument("--fps", type=int, default=60); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--samples", type=int, default=24); ap.add_argument("--list", action="store_true"); A = ap.parse_args()
SHOTS = []; END = 111.25  # the voice is 110.73 s (last word "because..." ends at 110.64) + ~0.5 s, so the end frame loops into frame 1
def shot(name, t0, set="street", mood="day"): return lambda f: SHOTS.append(dict(name=name, t0=t0, set=set, mood=mood, f=f)) or f
# ================================================================= helpers used by the shots
R = {}; X = {}; MV = {}; SRC = {}; INST = {}; FULL = {}; LITE = {}
MAIN = ("max", "pip", "maxmom", "maxdad", "mailman"); SCALE = dict(max=.88, pip=.72, finn=.86, sam=.84, june=.86, curly=.84, junie=.86, milo=.85, kid2=.85)
KIDS = ("finn", "sam", "june", "curly", "junie", "milo", "kid2"); GROWN = ("grandpa", "grandpal", "dent", "jdad", "themayor", "gramps"); EXTRAS = KIDS + GROWN
def _pose(r, who, t, pose, face, live, seed, g=None):
    p = keyed(pose, t) if isinstance(pose, list) else (pose or {}); p = gmix(p, g) if g else p; sd = seed if seed is not None else len(who); p = alive(p, t, sd) if live else p
    if live: p["chest"] = p.get("chest", 0) + .3 * (.5 + .5 * math.sin(t * 2.8 + sd)); l = p["lean"]; p["lean"] = (l[0], l[1], l[2] + 1.0 * math.sin(t * 1.0 + sd * 1.3))  # breathing you can see, and a slow shift of weight
    r.pose(p, t); k = face if isinstance(face, str) else [v for a, v in face if t >= a][-1]
    q = p.get("sq", 1.0); c = p.get("chest", 0.0); r.body.scale = ((1 + .04 * c) / q ** .5, (1 + .14 * c) / q ** .5, q * (1 + .05 * c))  # squash and stretch about the hips; chest = a breath held in
    if "+" not in k and (t + len(who) * .37) % 2.6 > 2.49 and k + "+blink" in r.faces: k += "+blink"
    r.face(k)
def act(who, x, y, rot, t, pose=None, face="neutral", z=0, scale=None, live=True, seed=None, g=None):
    """place a main rig (feet at z, facing -y at rot 0). g: gestures from sneeze_motion.py laid over the pose"""
    r = R[who]; r.show(True); _pose(r, who, t, pose, face, live, seed, g); k = SCALE.get(who, 1) if scale is None else scale; r.place(x, y, rot, z, k); eyesafe(r, who, x, y, z + r.p.get("dz", 0), rot, k)
    if who == "max" and X.get("set") == "field": facelit((x, y, z + 4.1 * k), 105); later(lambda: setattr(X["flit"].data, "color", (1, .74, .52)))  # in the open field the hair and the tree throw grey blotches on his face: a soft key from the lens keeps it peach
    return r
def eyesafe(r, who, x, y, z, rot, k):
    """both eyes stay visible: if the lens looks at this face from in front and from above its own line of sight by more than the fringe allows, the head comes up just enough.
    (The camera of this very frame is known because every frame's shot code runs twice: see the driver.)"""
    c = X.get("eye")
    if c is None: return
    h = r.p["head"]; l = r.p["lean"]; v = V(c) - V((x, y, z + 4.3 * k)); d = math.hypot(v.x, v.y); a = math.radians(rot + h[1] + l[1])
    if d < .5 or (v.x * math.sin(a) - v.y * math.cos(a)) / d < .5: return  # seen from the side or from behind: the fringe hides nothing
    over = math.degrees(math.atan2(v.z, d)) + h[0] + l[0] - EYELIM.get(who, 13)
    if over > 0: r.neck.rotation_euler[0] = math.radians(h[0] - min(over, 24))
EYELIM = dict(max=11, pip=6)  # how far from above (degrees) a face can be seen before the hair covers the eyes
def ext(who, x, y, rot, t, pose=None, face="neutral", z=0, scale=None, live=True, seed=None, i=0, g=None):
    """place copy i of an extra: the source rig is posed at the origin, the copy is an instance of it (every copy of one name shares pose and face)"""
    r = SRC[who]; _pose(r, who, t, pose, face, live, seed, g); r.place(0, 0, 0, 0, 1); e = INST[who][i]; e.instance_collection = FULL[who]; e.location = (x, y, z + r.p.get("dz", 0) * 0); e.rotation_euler = (0, 0, math.radians(rot)); e.scale = (SCALE.get(who, 1) if scale is None else scale,) * 3; return e
def chain(o):  # world matrix of a source-rig part from its own transforms (the source lives outside the scene)
    m = o.matrix_basis.copy()
    while o.parent: o = o.parent; m = o.matrix_basis @ m
    return m
def ehand(who, side="R", d=1.72, i=0): r = SRC[who]; return INST[who][i].matrix_basis @ chain(r.aL if side == "L" else r.aR) @ V((0, 0, -d))
def cam(t, keys, tgt=None, shake=.012, linear=False, dof=None, roll=0, whip=0, out=0, crash=(), hit=(), sway=0, travel=None, cut=None):
    """keys: [(t, loc, target, lens)]. whip: the frame slides in sideways (metres, + from the right) and settles; out: it whips away over the last 0.1 s;
    crash: [(t0, k)] crash zooms (lens * (1 + k), with overshoot); hit: [(t0, amp)] impact shakes that die away; sway: handheld roll in degrees.
    travel: the camera never only drifts: it arcs round its target at a steady 9 degrees a second and creeps in (1 = full, 0 = off; default per set, see TRAV).
    cut: [(t0, mode[, sign])] second angles inside the shot (default from CUT2 by shot name): in = punch in, out = wider, side = 26 degrees round, low = down by the floor looking up"""
    if CALM < 1: shake *= CALM; roll *= CALM; sway *= CALM; whip = out = 0; crash = [(q[0], q[1] * (.3 + .7 * CALM)) + tuple(q[2:]) for q in crash]; hit = [(q[0], q[1] * CALM) for q in hit]
    f = (lambda k: max(0, min(1, k))) if linear else ez; c = R["cam"]; loc = V(keyed([(k[0], k[1]) for k in keys], t, f)); tg = V(tgt) if tgt is not None else V(keyed([(k[0], k[2]) for k in keys], t, f)); ln = keyed([(k[0], k[3]) for k in keys], t, f)
    T_ = max(.3, X.get("T", keys[-1][0])); tv = (X.get("trav", 1) if travel is None else travel) * min(1, CALM); dr = X.get("dir", 1); ang = tv * dr * min(16, 12 * T_) * (t / T_ - .5); kin = 1 - .07 * tv * t / T_
    cc = [q for q in ((X.get("cut") or ()) if cut is None else (cut or ())) if t >= q[0]]
    if cc:
        q = cc[-1]; m = q[1]; d2 = q[2] if len(q) > 2 else -dr; ln *= 1 + .06 * min(1, CALM) * math.exp(-(t - q[0]) * 9)  # every new angle lands with a small zoom kick
        if m == "in": ln *= 1.38; ang += 5 * d2
        elif m == "out": ln *= .7; ang += 6 * d2
        elif m == "side": ln *= 1.12; ang += 26 * d2
        elif m == "low": loc.z = max(.5, tg.z - .3 * (loc - tg).length); ln *= 1.1; ang += 10 * d2
    v = loc - tg; a_ = math.radians(ang); loc = tg + V((v.x * math.cos(a_) - v.y * math.sin(a_), v.x * math.sin(a_) + v.y * math.cos(a_), v.z)) * kin
    j = lambda s: noise.noise((t * 1.4, s, 0)) * 2; loc += V((j(1), j(2), j(3))) * shake; tg += V((j(4), j(5), j(6))) * shake
    if whip or out: rt = (tg - loc).cross(V((0, 0, 1))).normalized(); w = rt * (whip * (1 - ov(t / .17, 1.2)) + out * ez((t - keys[-1][0] + .1) / .1) ** 2); tg += w; loc += w * .3
    for q in crash: ln *= 1 + q[1] * (ov((t - q[0]) / (q[2] if len(q) > 2 else .15)) if t >= q[0] else 0)
    hs = sum(a * math.exp(-(t - h0) * 9) for h0, a in hit if t >= h0); j2 = lambda s: noise.noise((t * 23, s, 5)) * 2; loc += V((j2(1), j2(2), j2(3))) * hs; tg += V((j2(4), j2(5), j2(6))) * hs * .6
    aim(c, loc, tg); c.rotation_euler.rotate_axis("Z", math.radians(roll + j(7) * shake * 14 + sway * math.sin(t * 2.3) + j2(7) * hs * 9)); c.data.lens = ln; c.data.dof.focus_distance = dof or (tg - loc).length; X["tg"] = tg; X["loc"] = loc
def use(n): F.COL[n].hide_render = False; return X.get(n)
def at(e, loc, rot=(0, 0, 0), s=1): e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (s,) * 3 if not hasattr(s, "__len__") else s; return e
def hold(n, r, side="R", d=1.72, rot=(0, 0, 0), s=1, off=(0, 0, 0)):  # a prop in a fist: rides with the arm (prop +z runs up the arm)
    e = use(n); bpy.context.view_layer.update(); mw = (r.aL if side == "L" else r.aR).matrix_world; e.matrix_world = mw @ Matrix.Translation((off[0], off[1], off[2] - d)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Scale(s, 4); return e
def stick(n, r, p, rot=(0, 0, 0), s=1, part="head"):  # a prop stuck to the head (or body): p in character space
    e = use(n); bpy.context.view_layer.update(); e.matrix_world = getattr(r, part).matrix_world @ Matrix.Translation(p) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Scale(s, 4); return e
def hp(r, p): bpy.context.view_layer.update(); return r.head.matrix_world @ V(p)  # a point in character space on the head -> world
def bp(r, p): bpy.context.view_layer.update(); return r.body.matrix_world @ V(p)  # a point in body space (shoulders at z 1.8) -> world
# ---------------- the sneeze: wind-up, ACHOO, a white puff, gone
VAN = .07  # how long after the ACHOO the sneezer is still there (the burst opens round them before they are gone)
def puff(i, t, t0, loc, s=1.0, dur=.78, kind="puff", drift=(.22, 0, 1.0), col=None, flat=False, hold=0, white=True):
    """teleport burst number i (0..3) at loc from time t0, in the sneezer's own power colours (col = (a, b); Max: blue and purple). Just before t0 small pieces spin IN at the waist;
    at t0 two swirling rings of light snap out and a flash opens BEHIND the sneezer; hold seconds later (when they are gone) chunky sparkles and the pieces fly and a small pale
    cloud of the same colour drifts off and thins. While the sneezer is still there nothing of the burst is in front of the head.
    kind: puff | dust (a low grey scuff, no sparks, no light) | spark (stars only)"""
    u = (t - t0 - hold) / dur; col = col or POW["max"]
    if u >= 1 or t - t0 < (-.16 if kind == "puff" else 0): return False
    F.COL[f"puff{i}"].hide_render = False; e, parts, sparks, lt, ring = X[f"puff{i}"]; e.location = loc; e.scale = (s,) * 3; e.rotation_euler = (0, 0, i * 1.3); pfx(i, t, t0, s, kind, col, flat, hold, white); lt.data.energy = 0
    if os.environ.get("DRY") and kind == "puff": X.setdefault("blog", set()).add((round(X["now"] - (t - t0), 2), X["name"], i, "arrive" if flat else "sneeze", "white" if white and not flat else "colour"))
    if u < 0: [setattr(o, "scale", (.001,) * 3) for o, d, r in parts]; spk(sparks, t, t0, dur, kind, hold); ring.scale = (.001,) * 3; return True  # the pieces are still spinning in / the sneezer is still there
    g = 1 - (1 - u) ** 4; dr = V(drift) * u ** 1.4; fl = .35 if kind == "dust" else 1
    for n, (o, d, r) in enumerate(parts):
        o.location = V((d.x, d.y, d.z * fl)) * (.2 + 1.55 * g) + dr * (.5 + .7 * r) + V((.14 * math.sin(u * 7 + n), 0, .1 * math.sin(u * 9 + n * 2))) * u
        k = r * math.sin(math.pi * min(1, u * 1.4) ** .5) * (1 + .45 * max(0, 1 - u * 7)) * (.36 if kind == "dust" else 0); o.scale = (max(k, .001),) * 3  # (the grey-blue cloud in the middle of a teleport burst read as a stone: only dust keeps a cloud, a small one)
    spk(sparks, t, t0, dur, kind, hold)
    v = min(1, (t - t0 - hold) / .22); q = 1 - (1 - v) ** 3; ring.scale = (.001,) * 3  # (the old white ring: the coloured rings of pfx() took its place)
    lt.data.energy = 600 * s * s * max(0, 1 - (t - t0 - hold) / .19) if kind == "puff" else 0; lt.data.color = cast.lin(pale(col[0], .7))[:3]; return True  # soft and nearly white: a stronger or bluer pulse would discolour the faces of whoever stands next to the sneezer
def spk(sparks, t, t0, dur, kind, hold):
    """the chunky sparkles of a burst fly from t0; while the sneezer is still there (hold) the ones that would rise through the head's column are not shown"""
    u = (t - t0) / dur; g = 1 - (1 - max(0, u)) ** 4
    for o, d in sparks: ok = u >= 0 and kind != "dust" and not (t - t0 < hold and d.z > .3 and abs(d.x) < .8); o.location = d * (.6 + 3.6 * g) + V((0, 0, -1.2 * u * u)); o.scale = (max(.001, (.5 if kind == "puff" else .34) * (1 - u) * min(1, u * 14)) if ok else .001,) * 3; o.rotation_euler = (0, u * 5, u * 3)
def sneeze(t, ts, pose=None, face="neutral", f2="achoo", f1="tickle", back_=34, arms=1.0, sniff=.16):
    """acting for a sneeze at ts: (pose, face). Big enough to read on a phone in half a second: a sniff, then the wind-up in three gasps (head far back, chest and shoulders up, both arms
    rising, the mouth opening wider each time), a tremble at the top, the fast snap forward on the CHOO (squash, knees, arms thrown back) and the recoil as the puff bursts; gone a moment
    later (see gone()). arms=0 for somebody holding a prop the sneeze must not throw."""
    p = dict(keyed(pose, t) if isinstance(pose, list) else (pose or {})); w0 = ts - .62; sit = abs(p.get("lL", (0, 0, 0))[0]) > 30
    s1 = ov((t - w0) / .13, 1.5) if t > w0 else 0; s2 = ov((t - (ts - .43)) / .13, 1.5) if t > ts - .43 else 0; s3 = ov((t - (ts - .25)) / .09, 1.5) if t > ts - .25 else 0
    rel = 1 - ez((t - (ts - .13)) / .06); a2 = (.34 * s1 + .36 * s2 + .30 * s3) * rel; tr = s3 * rel * math.sin(t * 48); nz = bump(t, w0 - sniff, .05, sniff - .05) if sniff else 0
    b = ov((t - (ts - .13)) / .09) if t > ts - .13 else 0; rc = ez((t - (ts - .03)) / .08)
    p = gmix(p, [({"aL": (160, 30, 0), "aR": (160, 30, 0)}, a2 * arms), {"aL": (7 * tr * arms, 0, 0), "aR": (-7 * tr * arms, 0, 0)}, ({"aL": (-48, 30, 0), "aR": (-48, 30, 0)}, min(1.12, b) * arms * (1 - .4 * rc)), None if sit else crouch(.75 * min(1.1, b) * (1 - rc))])
    h = p["head"]; l = p["lean"]
    p["head"] = (h[0] - back_ * a2 - 2 * b - 4 * nz, h[1], h[2] + 4 * tr + 4 * nz * math.sin(t * 50))  # (the snap goes through the body: the head itself stays up enough that the hair never hides the ACHOO face)
    p["lean"] = (l[0] - (7 if sit else 13) * a2 + (12 if sit else 15) * b - 5 * rc, l[1], l[2] + 1.5 * tr)
    p["chest"] = p.get("chest", 0) + 1.3 * a2; p["sq"] = p.get("sq", 1) * (1 + .09 * a2 - .14 * min(1.1, b) * (1 - rc))
    fc = face if isinstance(face, str) else [v for q, v in face if t >= q][-1]
    if f1 != "tickle": return p, (fc if t < w0 else f1 if t < ts - .1 else f2)  # eyes held open (tape, wide): one face all the way up
    return p, (fc if t < w0 - sniff else "worried" if t < w0 else "tickle" if t < ts - .43 else "shout" if t < ts - .11 else f2)  # sniff, lids drop, mouth wide, ACHOO
def gone(t, ts): return t >= ts + VAN
def pop(t, t0): return 0 if t < t0 + .04 else .55 + .45 * back((t - t0 - .04) / .22)  # scale of somebody arriving out of a puff
def spit(t, ts, a, b, dur=.17):
    """Gary's spit: a blob from a to b, launched at ts. True once it has landed."""
    u = (t - ts) / dur
    if u < 0: return False
    if u >= 1: return True
    e = use("spit"); a, b = V(a), V(b); p = a.lerp(b, u) + V((0, 0, .5 * math.sin(math.pi * u))); e.location = p; d = (b - a).normalized(); e.rotation_euler = d.to_track_quat("-Y", "Z").to_euler(); e.scale = (1, 1.5, 1); return False
SPL = [((.3, -.58, 5.08), (0, 14, 0), 1.0), ((-.34, -.3, 5.34), (-40, -20, 60), .8), ((.52, -.52, 4.3), (0, 80, 0), .55)]  # on the hair above the left eye, on top of the head, on the cheek
def splat(r, n=1, t=0, t0=-9):  # n spit splats on the head; the newest one wobbles in from t0
    for i in range(n): p, rot, s = SPL[i]; k = s * (1 if i < n - 1 else min(1, .4 + .6 * back((t - t0) / .18))); stick(f"splat{i}", r, p, rot, k)
def sight(t, a, b, k=1.0):  # the glowing dotted line from the eyes to where you are looking, and a ring on the spot
    use("sight"); a, b = V(a), V(b); dots, ring = X["sight"]; n = len(dots)
    for i, o in enumerate(dots): u = ((i + (t * 2.2) % 1) / n); o.location = a.lerp(b, u) + V((0, 0, .9 * math.sin(math.pi * u))) if u <= k else (0, 0, -90); o.scale = (.09 * (.8 + .4 * math.sin(u * 40 + t * 9)),) * 3
    ring.location = b if k >= 1 else (0, 0, -90); ring.rotation_euler = ((b - a).to_track_quat("Z", "Y").to_euler()); ring.scale = (1 + .12 * math.sin(t * 9),) * 3
# ================================================================= moods: sky, sun, fog, key and rim that ride with the camera
MOOD = {"day": dict(hor="#bfe3ff", top="#2a7cf0", amb=1.0, sun=("#fff0d4", 3.0, (.36, .52, -.77)), fog=("#cfe2f5", 70, 380, .55), key=("#fff4e0", .5), rim=("#ffffff", .8), win=1),
 "dusk": dict(hor="#ffc089", top="#5a6fc0", amb=.95, sun=("#ffb070", 2.8, (-.6, .45, -.42)), fog=("#f0b090", 50, 300, .6), key=("#fff0e0", .7), rim=("#ffb070", 1.3), win=1),
 "grey": dict(hor="#c4ccd6", top="#7f8ea6", amb=1.15, sun=("#e8eef8", 1.2, (.3, .5, -.8)), fog=("#c0c8d4", 40, 240, .7), key=("#f4f6ff", .7), rim=("#e8f0ff", .8), win=1),
 "sea": dict(hor="#c8ecff", top="#2a84f0", amb=1.05, sun=("#fff4dc", 3.0, (.3, .55, -.78)), fog=("#d4e8f8", 90, 420, .7), key=("#fff4e0", .5), rim=("#ffffff", .9), win=1),
 "store": dict(hor="#cfe4f4", top="#cfe4f4", amb=.8, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#dfe8ee", 60, 300, .0), key=("#f4f8ff", 1.0), rim=("#bfe4ff", 1.2), win=1),
 "home": dict(hor="#e8d4b8", top="#e8d4b8", amb=.85, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#e8d4b8", 60, 300, .0), key=("#fff0dc", 1.1), rim=("#ffe0b0", 1.2), win=1),
 "gym": dict(hor="#d8c4a4", top="#d8c4a4", amb=.8, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#d8c4a4", 60, 300, .0), key=("#fff0dc", 1.25), rim=("#ffd9a0", 1.3), win=0),
 "gymday": dict(hor="#dcd0b8", top="#dcd0b8", amb=1.0, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#dcd0b8", 60, 300, .0), key=("#fff6ea", 1.0), rim=("#ffffff", 1.0), win=1),
 "gymif": dict(hor="#b8c0d8", top="#b8c0d8", amb=.62, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#b8c0d8", 60, 300, .0), key=("#cfe0ff", 1.15), rim=("#9fb8ff", 1.3), win=0),
 "box": dict(hor="#0a0c18", top="#0a0c18", amb=.22, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#0a0c18", 60, 300, .0), key=("#8fa8ff", .34), rim=("#ffd08a", .5), win=0),
 "lid": dict(hor="#f2e2c0", top="#f2e2c0", amb=.9, sun=("#ffffff", 0, (0, .4, -.9)), fog=("#f2e2c0", 60, 300, .0), key=("#fff0dc", 1.0), rim=("#ffd9a0", 1.0), win=0)}
def mood(m):
    d = MOOD[m]; F.fog(*d["fog"]); w = MV["world"]; w["hor"].color = cast.lin(d["hor"]); w["mid"].color = tuple((a + b) / 2 for a, b in zip(cast.lin(d["hor"]), cast.lin(d["top"]))); w["top"].color = cast.lin(d["top"]); MV["amb"].default_value = d["amb"]
    s = R["sun"]; s.data.color = cast.lin(d["sun"][0])[:3]; s.data.energy = d["sun"][1]; s.rotation_euler = V(d["sun"][2]).to_track_quat("-Z", "Y").to_euler(); sc.view_settings.exposure = d.get("exp", 0); sc.view_settings.gamma = d.get("gamma", 1.0)
    for o, lit, dark in X.get("winpanels", []): o.data.materials[0] = lit if d["win"] else dark
def rig(m, key=1, rim=1, side=-1):  # soft key up beside the camera, coloured rim behind the subject; sized by distance
    d = MOOD[m]; t, c = X["tg"], X["loc"]; v = (c - t); L = max(3.2, min(v.length, 13)); v.z = 0; v = v.normalized() if v.length > .01 else V((0, -1, 0)); s = V((-v.y, v.x, 0)) * side
    for o, pos, col, e, k in ((R["key"], t + v * L * .85 + s * L * .55 + V((0, 0, L * .55)), d["key"], key, 21), (R["rim"], t - v * L * .75 - s * L * .5 + V((0, 0, L * .7)), d["rim"], rim, 26)): aim(o, pos, t); o.data.color = cast.lin(col[0])[:3]; o.data.energy = col[1] * e * k * L ** 2 / 4; o.data.size = L * .42
# ================================================================= small builders
GRASS = lambda: M("#5cbf3e", var=.14, scale=.3, rough=.95); ASPH = lambda: M("#5a5e70", var=.12, scale=.8); WALK = lambda: M("#c9c7c0", var=.08); WOODM = lambda: M("#9a7450", var=.14, kind="siding")
def boxes(lst, m, parent=None, loc=(0, 0, 0)):
    """many plain boxes [(centre, size)] as ONE mesh"""
    vs, fs = [], []
    for c, s in lst: x, y, z = [q / 2 for q in s]; b = len(vs); vs += [(c[0] + i, c[1] + j, c[2] + k) for i, j, k in ((-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))]; fs += [tuple(b + q for q in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh(vs, fs, m, loc=loc, parent=parent)
def ball(c, r, m, parent=None, seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=c); o = bpy.context.object; link(o); o.scale = r if hasattr(r, "__len__") else (r,) * 3; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.parent = parent; return o
def disc(c, r, m, rot=(0, 0, 0), depth=.06, parent=None, n=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=n, location=c, rotation=[math.radians(a) for a in rot]); o = bpy.context.object; link(o); o.data.materials.append(m); o.parent = parent; return o
def E(n, loc=(0, 0, 0), parent=None): e = F.empty(n, loc, parent); link(e); return e
def glass(a=.16, col="#cfeeff"):
    m = bpy.data.materials.new("glass"); m.use_nodes = True; m.surface_render_method = "BLENDED"; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = cast.lin(col); b.inputs["Alpha"].default_value = a; b.inputs["Roughness"].default_value = .1; b.inputs["Emission Color"].default_value = cast.lin(col); b.inputs["Emission Strength"].default_value = .25; return m
def fence(x0, x1, y, c="#ece7dc"):
    n = int((x1 - x0) / .52); boxes([((x0 + i * .52, y, .95), (.34, .12, 1.7)) for i in range(n + 1)] + [(((x0 + x1) / 2, y, 1.25), (x1 - x0, .1, .16)), (((x0 + x1) / 2, y, .6), (x1 - x0, .1, .16))], M(c))
def rails(x0, x1, y, m, h=3.2, step=4.0, parent=None):  # a farm fence along x
    n = int((x1 - x0) / step); boxes([((x0 + i * step, y, h / 2), (.36, .36, h)) for i in range(n + 1)] + [(((x0 + x1) / 2, y - .2, z), (x1 - x0, .12, .34)) for z in (h * .42, h * .82)], m, parent)
def cloud(x, y, z, s, seed): [blob((x + (i - 1.5) * s * .8, y, z + (i % 2) * s * .25), (s * (1 + .3 * (i % 2)), s * .7, s * .55), M("#ffffff", emit=1.0, fogon=False), seed + i, None, .22, 2) for i in range(4)]
def hills(lst, c="#6cc448"): [blob((x, y, -r * .3), (r, r * .9, r * .5), M(c, var=.12, scale=.15), i, None, .16, 3) for i, (x, y, r) in enumerate(lst)]
def mailbox(x, y, rot=0, c="#3f6fb0"):
    mb = E("mail", (x, y, 0)); mb.rotation_euler = (0, 0, math.radians(rot)); box((0, 0, 1.35), (.24, .24, 2.7), M("#6a4a34"), parent=mb); bx = M(c, rough=.45)
    [box(p, s, bx, parent=mb) for p, s in (((0, 0, 2.75), (1.1, 1.7, .1)), ((-.52, 0, 3.2), (.08, 1.7, .9)), ((.52, 0, 3.2), (.08, 1.7, .9)), ((0, 0, 3.65), (1.1, 1.7, .1)), ((0, .82, 3.2), (1.1, .08, .9)))]; box((.62, .2, 3.6), (.06, .14, .7), M("#d8483a"), parent=mb); return mb
def shop(x, y, rot, wall_c, sign, sign_c, w=12, d=9, h=7.2, awn=None, seed=0, door_c="#5a3a34", trim="#f0ece4", win=((-4.6, 1.2, -1.9, 5.4, 1), (1.9, 1.2, 4.6, 5.4, 1))):
    P = house(x, y, rot, wall_c, "#000000", trim=trim, w=w, d=d, h=h, opens=list(win), seed=seed, door=True, door_c=door_c, roof=False); f = -d / 2; T = M(trim, var=.04)
    box((0, 0, h + .15), (w + .5, d + .5, .3), M("#4a505c"), parent=P); box((0, f - .2, h + .55), (w + .6, .3, .5), T, parent=P); box((0, f - .3, h + 1.5), (w * .78, .3, 1.5), M(sign_c, rough=.4), parent=P); text(sign, (0, f - .48, h + 1.5), .9, M("#fff8e8", emit=.3), (90, 0, 0)).parent = P
    for q in win: box(((q[0] + q[2]) / 2, f + .1, (q[1] + q[3]) / 2), (q[2] - q[0] + .2, .08, q[3] - q[1] + .2), M("#2a3448", rough=.15), parent=P, bevel=0)
    if awn: box((0, f - 1.3, 6.1), (w * .72, 2.6, .12), M(awn, rough=.6), rot=(math.radians(14), 0, 0), parent=P); [box((sx * w * .34, f - 2.4, 5.3), (.1, .1, 1.5), T, parent=P) for sx in (-1, 1)]
    return P
def chairmesh(c="#8a6a4a", seat=1.6, w=2.0, hb=3.6):  # a simple chair facing -y, origin on the floor under the seat centre
    return boxes([((0, 0, seat - .1), (w, 1.9, .2)), ((0, .9, (seat + hb) / 2 + .2), (w, .16, hb - seat))] + [((sx * (w / 2 - .1), sy, (seat - .2) / 2), (.14, .14, seat - .2)) for sx in (-1, 1) for sy in (-.8, .85)], M(c, var=.1))
def curtain(x0, x1, y, z0, z1, m, amp=.28, k=2.6, n=None, parent=None):  # a hanging cloth with vertical folds
    n = n or max(8, int((x1 - x0) * 6)); vs = []
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; d = amp * math.sin(x * k) + amp * .4 * math.sin(x * k * 2.3 + 1); vs += [(x, y + d, z0), (x, y + d * .6, z1)]
    o = mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m, True, parent=parent); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .08; return o
def star(c, r, m, rot=(0, 0, 0), parent=None, depth=.05):  # a five-point star standing in the XZ plane, facing -y
    vs = [(math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .45), 0, math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .45)) for i in range(10)]; vs = [(x, -depth, z) for x, _, z in vs] + [(x, depth, z) for x, _, z in vs]
    o = mesh(vs, [tuple(range(10)), tuple(range(10, 20))[::-1]] + [(i, 10 + i, 10 + (i + 1) % 10, (i + 1) % 10) for i in range(10)], m, loc=c, parent=parent); o.rotation_euler = [math.radians(a) for a in rot]; return o
# ================================================================= the places (every one at the origin; the camera looks +y at most of them)
def build_sky():
    F.CUR[0] = "sky"; b4 = set(bpy.data.objects); X["clouds"] = E("clouds"); [cloud(x, y, z, s, i * 9) for i, (x, y, z, s) in enumerate([(-150, 420, 120, 26), (60, 460, 150, 34), (230, 380, 105, 22), (-300, 300, 140, 30), (340, 200, 130, 28), (-60, -420, 130, 30), (200, -380, 150, 26), (-260, -300, 110, 24), (420, -60, 120, 26), (-430, 40, 135, 30)])]; [setattr(o, "parent", X["clouds"]) for o in set(bpy.data.objects) - b4 if o is not X["clouds"]]  # the whole sky drifts (life())
def build_street():
    """Max's street: his house (number 40) on the north side, the STORE and the BARBER across the road (fronts face +y)"""
    F.CUR[0] = "street"; random.seed(5); mesh([(-260, -200, 0), (260, -200, 0), (260, 220, 0), (-260, 220, 0)], [(0, 1, 2, 3)], GRASS(), loc=(0, 0, -.04)); box((0, -10, 0), (300, 9.6, .06), ASPH(), bevel=0)
    for s in (-1, 1): box((0, -10 + s * 5.9, .1), (300, 2.4, .24), WALK(), bevel=0); box((0, -10 + s * 4.85, .12), (300, .24, .3), M("#dcd8d2", var=.06), bevel=0)
    boxes([((-140 + i * 4.4, -10, .04), (2.0, .26, .02)) for i in range(64)], M("#f0e2a8", rough=.7)); boxes([((-150 + i * 2.6, -10 + s * 5.9, .225), (.06, 2.4, .01)) for i in range(116) for s in (-1, 1)], M("#a8a49c"))
    house(0, 8.0, 0, "#f3d9a2", "#b5513f", w=13, d=10, h=9.5, seed=3, door=True, door_c="#3f7fd0", number="40"); box((0, -.6, .03), (3.0, 4.8, .06), WALK(), bevel=0); fence(-7.4, -2.4, -2.6); fence(2.4, 7.4, -2.6); mailbox(4.9, -3.4, 0)
    cols = [("#86d69a", "#4a3a44"), ("#f4a07c", "#3c4460"), ("#8fb8f4", "#6a4038"), ("#f6d466", "#38304e"), ("#cc9cec", "#4c3c38")]
    for k, x in enumerate((-44, -22, 22, 44, 66)): a, b = cols[k % 5]; house(x, 9 + k % 2, 0, a, b, w=11 + k % 2, d=9, h=8.6 + k % 3 * .7, seed=30 + k, door_c=("#2f5a6a", "#6a4a8a", "#3a6a4a", "#7a2f2a", "#b5513f")[k])
    # the garden table where Max never finishes a sandwich
    T = E("gtable", (-4.6, .2, 0)); wd = M("#b98a56", var=.12); disc((0, 0, 2.5), 1.5, wd, depth=.16, parent=T); cyl((0, 0, 0), (0, 0, 2.45), .16, .16, wd, 10, T); disc((0, 0, .06), .8, wd, depth=.12, parent=T); disc((0, .1, 2.62), .62, M("#f6f2ea", rough=.4), depth=.06, parent=T)
    box((.95, -.35, 2.85), (.34, .34, .5), M("#9fd8ff", rough=.2), parent=T, bevel=.06); box((.95, -.35, 3.0), (.26, .26, .2), M("#f2a23a"), parent=T, bevel=0)  # a glass of juice
    # across the road: the store (flat roof, awning, fruit crates) and the barber (gable roof for Dad to land on)
    shop(-14, -25, 180, "#e0c070", "STORE", "#b8302a", seed=2, awn="#c8463a", door_c="#3a6a4a")
    for i, c in enumerate(("#e8842a", "#6ab04c", "#d8483a", "#f2c14e")): box((-19.2 + i * 1.35, -19.2, .55), (1.2, 1.1, 1.1), M("#a87a48"), bevel=.04); [blob((-19.2 + i * 1.35 + random.uniform(-.3, .3), -19.2 + random.uniform(-.3, .3), 1.15 + random.uniform(0, .15)), .26, M(c, var=.15), i * 4 + k, None, .15, 1) for k in range(4)]
    P = house(BX, -25, 180, "#a8cfd8", "#4a5a8a", w=11, d=9, h=7.0, opens=[(-5.0, 1.0, -1.7, 6.0, 1)], seed=6, door=True, door_c="#b8302a"); f = -4.5; box((0, f - .25, 8.7), (6.6, .3, 1.8), M("#f4efe2", var=.03), parent=P); text("BARBER", (0, f - .43, 8.7), 1.05, M("#b8302a"), (90, 0, 0)).parent = P
    for k in range(7): cyl((3.4, f - .5, 1.6 + k * .5), (3.4, f - .5, 2.1 + k * .5), .3, .3, M(("#d8483a", "#f6f2ea", "#3f6fb0")[k % 3], rough=.4), 14, P)  # the striped pole
    [cyl((3.4, f - .5, z), (3.4, f - .5, z + .28), .38, .38, M("#c8ccd4", rough=.3, metal=.6), 14, P) for z in (1.3, 5.1)]; box((3.4, f - .25, 3.3), (.2, .5, .2), M("#c8ccd4", metal=.6, rough=.3), parent=P)
    box((-3.0, 1.3, 3.4), (5.2, .2, 6.8), M("#e8dcc8", var=.05), parent=P, bevel=0); box((-3.0, -1.4, .08), (5.0, 5.4, .16), M("#d8d0c0", var=.1), parent=P, bevel=0); R["barberlight"] = light("POINT", (BX + 3.2, -22.4, 6.3), 1400, "#fff0d8", .6)  # inside the barber's window: a back wall, a floor, a lamp
    ch = E("bchair", (-3.1, -1.9, 0), P); rd = M("#b8302a", rough=.5); box((0, .1, 1.25), (2.3, 2.1, .5), rd, parent=ch, bevel=.1); box((0, 1.0, 3.0), (2.3, .4, 3.2), rd, parent=ch, bevel=.1); cyl((0, 0, 0), (0, 0, 1.05), .3, .3, M("#c8ccd4", metal=.6, rough=.3), 12, ch); disc((0, 0, .08), 1.0, M("#c8ccd4", metal=.6, rough=.3), depth=.14, parent=ch); 
    box((-3.3, 1.14, 4.4), (2.2, .1, 2.6), M("#bfe0f0", rough=.08, metal=.5), parent=P, bevel=0); box((-3.3, 1.17, 4.4), (2.5, .08, 2.9), M("#8a6a4a"), parent=P, bevel=.02)  # the mirror
    shop(36, -25, 180, "#d9a066", "BAKERY", "#5a3a34", seed=3, awn="#d8a860"); shop(-38, -25, 180, "#b8a0c8", "BOOKS", "#4a3068", seed=5)
    R["lamps"] += [lamp(x, -4.2, -90) for x in (-14, 14, 42)] + [lamp(x, -15.8, 90) for x in (0, 26, -28)]
    for i, (x, y, s) in enumerate([(-9.5, 1.0, 1.1), (10.4, 2.0, 1.0), (-31, -1, 1.2), (31, -.5, 1.1), (TRX, TRY, 1.15), (-4, -19.5, 1.0), (54, -1, 1.2), (-55, -1, 1.1), (61, -19.5, 1.0), (-24, 26, 1.4), (14, 30, 1.5)]): tree(x, y, s, ("#3f8a4a", "#4c9a52", "#35803f")[i % 3], i)
    box((-26, -16.4, 1.1), (3.4, 1.0, .18), M("#8a6a4a")); box((-26, -16.9, 1.7), (3.4, .16, .9), M("#8a6a4a")); [box((-26 + sx * 1.4, -16.4, .55), (.16, 1.0, 1.1), M("#2a2d38")) for sx in (-1, 1)]; cyl((16, -4.6, 0), (16, -4.6, 1.5), .22, .22, M("#c8392b"), 10)
    for i in range(26): x, y = random.uniform(-9, 9), random.uniform(-2.2, 2.4); blob((x, y, .12), .16, M(("#f2c14e", "#f08ab0", "#ffffff", "#e05a3a")[i % 4], var=.1), i, None, .2, 1) if abs(x) > 2 and not (-6.6 < x < -2.8) else None
    hills([(-90, 120, 50), (10, 150, 70), (110, 130, 55), (200, 110, 48), (-190, 100, 52), (150, -140, 54), (-60, -150, 50), (40, -170, 62), (-170, -120, 50)])
    R["catS"] = cat(-3.1, -2.6, 1.8, 0)
BX, TRX, TRY = 11.0, 20.5, -16.6  # the barber shop's x; the tree a kid lands in
def build_store():
    """the freezer aisle: three glass-door freezers along the back wall (y 5.6..8), shelves left and right"""
    F.CUR[0] = "store"; random.seed(8); box((0, -6, -.1), (44, 34, .2), M("#bfe9dc", var=.05), bevel=0); boxes([((-22 + i * 2.2, -6, .005), (.06, 34, .01)) for i in range(21)] + [((0, -23 + j * 2.2, .005), (44, .06, .01)) for j in range(16)], M("#8fcfc0")); box((0, 8.2, 6), (44, .4, 12), M("#8fc4ee", var=.05), bevel=0); [box((sx * 14.2, -6, 6), (.4, 34, 12), M("#8fc4ee", var=.05), bevel=0) for sx in (-1, 1)]; box((0, 7.95, 9.3), (44, .2, 1.5), M("#ff8a3c", var=.04), bevel=0); box((0, 7.9, 8.35), (44, .2, .3), M("#ffd23f"), bevel=0)
    wm = M("#f4f6f8", var=.03, rough=.4); ice = M("#7cc6ff", emit=.7, fogon=False); gl = glass(.06)
    for k, x in enumerate((-4.8, 0, 4.8)):
        boxes([((x, 6.9, .15), (4.8, 2.6, .3)), ((x, 6.9, 7.75), (4.8, 2.6, .3)), ((x - 2.3, 6.9, 3.95), (.2, 2.6, 7.6)), ((x + 2.3, 6.9, 3.95), (.2, 2.6, 7.6))], wm); box((x, 8.0, 3.95), (4.4, .1, 7.3), ice, bevel=0)
        boxes([((x - 2.14, 5.62, 3.95), (.16, .12, 7.3)), ((x + 2.14, 5.62, 3.95), (.16, .12, 7.3)), ((x, 5.62, .42), (4.4, .12, .24)), ((x, 5.62, 7.5), (4.4, .12, .2))], M("#c8ccd4", metal=.5, rough=.3)); box((x, 5.6, 3.95), (4.2, .04, 6.9), gl, bevel=0); box((x + 1.86, 5.5, 3.6), (.12, .14, 1.6), M("#3a4050", metal=.5, rough=.3))
        if k != 1:
            for j in range(4):
                z = .6 + j * 1.75; box((x, 7.0, z), (4.3, 2.0, .1), wm, bevel=0)
                for i in range(4): c = ("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a", "#f08ab0", "#f7f0d0", "#8c4ab0")[(i + j * 3 + k) % 7]; box((x - 1.5 + i * 1.0, 6.9, z + .55 + .1 * ((i + j) % 2)), (.8, 1.2, 1.0 + .2 * ((i + j) % 2)), M(c, var=.08), bevel=.04)
        else: [blob((x + sx * 1.7, 7.6, z), (.5, .3, .4), M("#f4fbff", emit=.5), int(z * 3 + sx), None, .3, 1) for sx in (-1, 1) for z in (.7, 7.0)]; [box((x + sx * 1.9, 5.56, z), (.5, .03, .5), M("#f4fbff", emit=.6), rot=(0, math.radians(45), 0), bevel=0) for sx in (-1, 1) for z in (.9, 7.0)]  # Mom's freezer: no shelves, frost in the corners
    box((0, 6.9, 8.6), (14.4, 2.6, 1.4), M("#3f6fb0", rough=.4)); text("FROZEN", (0, 5.55, 8.6), .95, M("#ffffff", emit=.6), (90, 0, 0))
    for sx in (-1, 1):  # side shelves
        for j in range(4):
            z = .3 + j * 2.0; box((sx * 11.2, -3, z), (4.4, 15, .14), M("#c8ccd4", var=.04), bevel=0)
            for i in range(11): c = ("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a", "#f08ab0", "#f7f0d0", "#e8842a")[(i * 2 + j * 3) % 7]; box((sx * 11.2, -10 + i * 1.4, z + .6 + .12 * ((i + j) % 3)), (2.6, 1.1, 1.0 + .24 * ((i + j) % 3)), M(c, var=.08), bevel=.04)
        box((sx * 13.2, -3, 4.4), (.4, 15.4, 8.8), M("#c8ccd4", var=.04), bevel=0)
    box((0, -6, 12.2), (44, 34, .3), M("#f4f6f8"), bevel=0).visible_shadow = False; [box((x, y, 11.9), (6, 1.0, .12), M("#ffffff", emit=3, fogon=False), bevel=0) for x in (-7, 7) for y in (-12, -2)]
    [light("AREA", (x, -2, 11.5), 2600, "#f4f8ff", 9, (x, -2, 0)) for x in (-5, 5)]; light("AREA", (0, 6.9, 7.4), 420, "#bfe6ff", 3, (0, 6.9, 0))
def build_sea():
    F.CUR[0] = "sea"; n = 120; S = 900; wv = lambda x, y: .22 * math.sin(x * .33 + y * .11) + .16 * math.sin(y * .41 - x * .07 + 1) + .08 * math.sin(x * .9 + y * .7); vs = []
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n - .5, j / n - .5; x, y = S * u * abs(u * 2) ** 1.2, S * v * abs(v * 2) ** 1.2; vs.append((x, y, wv(x, y) * (1 if abs(x) < 60 and abs(y) < 60 else .4)))
    mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], M("#2f95d8", rough=.3, var=.22, scale=.12, col2="#7fd0f2"), True)
    r = random.Random(4); boxes([((r.uniform(-60, 60), r.uniform(-20, 120), .3), (r.uniform(.8, 2.6), .22, .05)) for _ in range(150)], M("#ffffff", emit=.9, fogon=False))  # foam flecks
    Rf = E("raft"); X["raft"] = Rf; lg = M("#a87a48", var=.16, kind="bark"); [cyl((x, -3.4, .1), (x, 3.4, .1), .48, .46, lg, 12, Rf, seed=i) for i, x in enumerate((-2.4, -1.44, -.48, .48, 1.44, 2.4))]; [cyl((-2.9, y, .55), (2.9, y, .55), .1, .1, M("#d8c8a0"), 8, Rf) for y in (-2.4, 2.4)]
    cyl((2.1, 2.0, .3), (2.1, 2.0, 7.2), .13, .1, M("#8a6a4a"), 8, Rf); box((1.2, 2.0, 6.5), (1.6, .06, 1.0), M("#fbf8f0", rough=.6), parent=Rf, bevel=.02); mesh([(.42, 1.96, 6.98), (1.98, 1.96, 6.98), (1.2, 1.96, 6.45)], [(0, 1, 2)], M("#d8d2c4"), parent=Rf); box((1.75, 1.96, 6.2), (.3, .02, .26), M("#d8483a"), parent=Rf, bevel=0)  # the mast flies a letter
    mb = mailbox(-2.0, 2.3, 0); mb.parent = Rf; mb.scale = (.8,) * 3; mb.location.z = .4
    g = M("#e8c98a", var=.1); blob((-150, 380, -3), (40, 30, 8), g, 2, None, .2, 2); cyl((-150, 380, 3), (-146, 380, 22), 1.2, .8, M("#8a6a4a", kind="bark"), 8); [blob((-146 + math.cos(a) * 6, 380 + math.sin(a) * 6, 21), (6, 2.4, 1.6), M("#3f9a4a"), int(a * 5), None, .2, 2).rotation_euler.__setitem__(2, a) for a in np.linspace(0, 6.28, 7, endpoint=False)]
    f = E("fin"); X["fin"] = f; mesh([(0, -1.0, 0), (0, 1.0, 0), (0, .7, 1.7)], [(0, 1, 2), (2, 1, 0)], M("#6a7686", rough=.4), parent=f); bt = E("bottle", (5.4, -2.6, .25)); cyl((0, 0, 0), (0, 0, .9), .26, .26, M("#7fd0a0", rough=.15), 10, bt); cyl((0, 0, .9), (0, 0, 1.3), .12, .1, M("#7fd0a0", rough=.15), 10, bt); bt.rotation_euler = (1.2, 0, .6)
def build_field():
    """Gary's field: Max always lands on the worn patch at (-2.6, 2); Gary stands at (2.6, 2). The fence runs behind them, the town is two miles off."""
    F.CUR[0] = "field"; random.seed(12); mesh([(-400, -300, 0), (400, -300, 0), (400, 500, 0), (-400, 500, 0)], [(0, 1, 2, 3)], M("#62c440", var=.16, scale=.22, rough=.95), loc=(0, 0, -.04))
    wd = M("#a88258", var=.16, kind="bark"); rails(-62, -9.2, 7.2, wd); rails(-4.8, 62, 7.2, wd); [box((x, 7.2, 1.9), (.5, .5, 3.8), wd) for x in (-9.2, -4.8)]  # a gap in the fence where the road leaves for town
    dirt = M("#d2b07c", var=.12, scale=.6, rough=.95); [box((-7 + math.sin(i * .5) * 3.2, 7 + i * 6, .0), (4.2 - i * .03, 7.4, .05), dirt, rot=math.degrees(-math.cos(i * .5) * .26), bevel=0) for i in range(34)]; box((-7, -12, .0), (4.2, 38, .05), dirt, bevel=0)
    blob((-2.6, 2, -.42), (1.5, 1.2, .5), dirt, 1, None, .12, 2); [box((-2.6 + sx * .42, 1.9, .095), (.5, .9, .02), M("#a8875a"), bevel=.2) for sx in (-1, 1)]  # the exact same spot: bare earth and two footprints
    hay = M("#e6c860", var=.2, scale=3); [cyl((x, y, z), (x + 2.6, y, z), 1.25, 1.25, hay, 18) for x, y, z in ((9.5, 4.6, 1.25), (12.3, 4.4, 1.25), (10.9, 4.5, 3.4))]; [disc((x, y, z), 1.0, M("#d2b048"), (0, 90, 0), .04) for x, y, z in ((9.48, 4.6, 1.25), (12.28, 4.4, 1.25), (10.88, 4.5, 3.4))]
    tw = M("#8a6a4a", var=.12); boxes([((8.4, -2.0, .9), (3.4, 1.5, .2)), ((8.4, -2.7, 1.3), (3.4, .16, 1.0)), ((8.4, -1.3, 1.3), (3.4, .16, 1.0)), ((6.75, -2.0, 1.3), (.16, 1.5, 1.0)), ((10.05, -2.0, 1.3), (.16, 1.5, 1.0))] + [((8.4 + sx * 1.5, -2.0 + sy * .6, .45), (.2, .2, .9)) for sx in (-1, 1) for sy in (-1, 1)], tw); box((8.4, -2.0, 1.6), (3.1, 1.2, .06), M("#6fc4e8", rough=.1), bevel=0)  # the water trough
    tree(-15, 10.5, 1.5, "#3f8a4a", 4, 6); tree(22, 14, 1.3, "#4c9a52", 7); tree(-34, 24, 1.6, "#35803f", 9); tree(40, 40, 1.8, "#3f8a4a", 11)
    S = E("townsign", (-11.2, 5.6, 0)); cyl((0, 0, 0), (0, 0, 5.2), .16, .14, wd, 8, S); box((.3, -.14, 4.5), (4.4, .16, 1.3), M("#f4ead0", var=.04), parent=S, bevel=.04); mesh([(2.5, -.14, 5.15), (2.5, -.14, 3.85), (3.3, -.14, 4.5), (2.5, .02, 5.15), (2.5, .02, 3.85), (3.3, .02, 4.5)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], M("#f4ead0", var=.04), parent=S); text("TOWN 2 MI", (.3, -.24, 4.5), .62, M("#3a2a1a"), (90, 0, 0)).parent = S; text("TOWN 2 MI", (.3, .1, 4.5), .62, M("#3a2a1a"), (90, 0, 180)).parent = S
    F.CUR[0] = "field"
    for i in range(60): x, y = random.uniform(-30, 30), random.uniform(-14, 6); blob((x, y, .14), .17, M(("#f2c14e", "#ffffff", "#f08ab0", "#e86a4a")[i % 4], var=.1), i, None, .2, 1) if not (-5 < x < 6 and -1 < y < 5) and not (-9.4 < x < -4.6) else None
    for i in range(46): x, y = random.uniform(-36, 36), random.uniform(-16, 6.4); boxes([((x + k * .12, y, .3 + .06 * (k % 2)), (.05, .05, .6 + .12 * (k % 2))) for k in range(-2, 3)], M("#5fa83e", var=.2)) if not (-5.5 < x < 6.5 and -1.5 < y < 5.5) and not (-9.4 < x < -4.6) else None
    [blob((x, y, .1), (r, r * .8, r * .6), M("#9a9a9e", var=.12), i, None, .25, 2) for i, (x, y, r) in enumerate([(-6.2, -1.6, .5), (5.6, -3.4, .4), (14, 1, .7), (-13, -4, .6)])]
    hills([(-170, 210, 70), (160, 230, 80), (10, 360, 120), (290, 160, 60), (-290, 150, 64), (-120, 330, 90), (150, 340, 90)], "#74cc50")
    T = E("fartown", (-8, 232, 0)); r = random.Random(3)  # the town, two miles off: little roofs and a tower on the horizon
    for i in range(22):
        x = -44 + i * 4.2 + r.uniform(-1, 1); h = r.uniform(5, 10); w = r.uniform(4, 6); y = r.uniform(-8, 8); box((x, y, h / 2), (w, 5, h), M(("#f3d9a2", "#e0a890", "#a9bfe0", "#c8b0d8", "#9ec4a0", "#f4efe2")[i % 6], var=.05), parent=T, bevel=0); mesh([(x - w / 2 - .4, y - 2.9, h), (x + w / 2 + .4, y - 2.9, h), (x, y - 2.9, h + w * .5), (x - w / 2 - .4, y + 2.9, h), (x + w / 2 + .4, y + 2.9, h), (x, y + 2.9, h + w * .5)], [(0, 1, 2), (0, 3, 5, 2), (1, 2, 5, 4), (3, 4, 5)], M(("#b5513f", "#4a5a8a", "#6a4038")[i % 3]), parent=T)
    box((6, 0, 11), (4, 4, 22), M("#f4efe2"), parent=T, bevel=0); mesh([(3.6, -2.4, 22), (8.4, -2.4, 22), (8.4, 2.4, 22), (3.6, 2.4, 22), (6, 0, 30)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M("#b5513f"), parent=T)
    R["catF"] = cat(-9.2, 7.2, 3.8, 20)  # the gray cat with the bandaid sits on the gate post
    # the scoreboard on the fence behind them (a prop: it goes up on Monday). Rows: the day card, GARY, his wins, MAX, 0
    F.CUR[0] = "board"; B = E("board", (-2.0, 6.86, 1.0)); X["board"] = B; box((0, 0, 7.25), (4.4, .16, 5.5), M("#2f4a3a", var=.06), parent=B, bevel=.04); boxes([((0, -.02, 10.06), (4.7, .24, .16)), ((0, -.02, 4.44), (4.7, .24, .16)), ((-2.27, -.02, 7.25), (.16, .24, 5.8)), ((2.27, -.02, 7.25), (.16, .24, 5.8))] + [((sx * 1.9, .1, 1.8), (.3, .3, 5.6)) for sx in (-1, 1)], wd, B); ch = M("#f4f4ee", emit=.35)
    text("GARY", (0, -.1, 8.3), .62, ch).parent = B; text("MAX", (0, -.1, 6.0), .62, ch).parent = B; box((0, -.1, 6.62), (3.8, .02, .05), ch, parent=B, bevel=0); text("0", (0, -.1, 5.1), 1.0, ch).parent = B
def build_home():
    """the dining room: the table runs along x, Pip's chair behind it in the middle, Max's chair at (-4.3, 3.3)"""
    F.CUR[0] = "home"; random.seed(14); box((0, -4, -.1), (30, 26, .2), M("#d98c3e", var=.1, kind="siding"), bevel=0); box((0, 9.2, 6), (30, .4, 12), M("#3fbfb4", var=.05), bevel=0); [box((sx * 14.2, -4, 6), (.4, 26, 12), M("#38b3a8", var=.05), bevel=0) for sx in (-1, 1)]; box((0, 8.96, 1.7), (30, .12, 3.4), M("#f7f1e4", var=.03), bevel=0); box((0, 8.9, 3.45), (30, .2, .18), M("#f7f1e4"), bevel=.04)
    boxes([((-13.5 + i * 1.5, 8.98, 7.8), (.5, .04, 8.2)) for i in range(19)], M("#64d2c6", var=.04))  # wallpaper stripes
    wt = M("#f7f1e4", var=.03); boxes([((8.2, 8.9, 9.0), (5.0, .3, .3)), ((8.2, 8.9, 4.3), (5.4, .5, .3)), ((5.85, 8.9, 6.65), (.3, .3, 5.0)), ((10.55, 8.9, 6.65), (.3, .3, 5.0)), ((8.2, 8.9, 6.65), (.16, .2, 4.6)), ((8.2, 8.9, 6.65), (4.6, .2, .16))], wt); o = box((8.2, 8.98, 6.65), (4.6, .06, 4.6), M("#bfe0ff", emit=1.5, fogon=False), bevel=0); X.setdefault("winpanels", []).append((o, o.data.materials[0], M("#26304f", rough=.2)))
    curtain(5.0, 6.2, 8.6, 3.9, 9.3, M("#d8584a", var=.08), .16, 9); curtain(10.2, 11.4, 8.6, 3.9, 9.3, M("#d8584a", var=.08), .16, 9); cyl((4.7, 8.6, 9.4), (11.7, 8.6, 9.4), .08, .08, M("#8a6a4a"), 8)
    for x, z, w, h, c in ((-8.6, 7.4, 2.2, 2.8, "#7fb0d8"), (-5.6, 6.6, 1.6, 1.6, "#e8b23a"), (-10.9, 5.6, 1.4, 1.8, "#8fd36a"), (-6.0, 8.6, 1.3, 1.0, "#f08ab0")): box((x, 8.9, z), (w + .3, .12, h + .3), M("#8a6a4a"), bevel=.03); box((x, 8.82, z), (w, .06, h), M(c, var=.2, scale=3), bevel=0)  # family pictures (plain colour)
    box((-8.6, 8.78, 7.0), (.9, .04, 1.2), M("#f4f1ea", emit=.3), bevel=.3)  # in the big family picture: a white puff where Max should be
    wd = M("#8a5a3a", var=.14); box((0, 1.2, 2.8), (9.6, 3.6, .2), wd, bevel=.06); [box((sx * 4.3, 1.2 + sy * 1.4, 1.35), (.3, .3, 2.7), wd) for sx in (-1, 1) for sy in (-1, 1)]; box((0, 1.2, 2.93), (6.4, 1.6, .04), M("#f4ead0", var=.05), bevel=0)
    X["hchair"] = [chairmesh("#a8683a", 1.75, 2.1, 4.4)]; ch = X["hchair"][0]; ch.location = (-3.4, 3.02, 0); [X["hchair"].append(inst(ch, (x, 3.12, 0), 0, 1)) for x in (0, 4.3)]
    box((0, -1, .02), (15, 11, .05), M("#c8584a", var=.1, scale=3), bevel=0); box((0, -1, .03), (13.6, 9.6, .05), M("#e8c890", var=.08, scale=3), bevel=0)
    sb = M("#7a4f32", var=.12); box((-11.6, 7.4, 1.7), (4.2, 2.0, 3.4), sb, bevel=.06); [box((-11.6 + sx * 1.0, 6.36, 1.8), (1.7, .08, 2.6), M("#8a5a3a", var=.2), bevel=.04) for sx in (-1, 1)]; cyl((-12.3, 7.4, 3.4), (-12.3, 7.4, 4.2), .5, .36, M("#c86a4a"), 14); [blob((-12.3 + math.cos(a) * .5, 7.4 + math.sin(a) * .5, 4.9 + .3 * math.sin(a * 3)), (.5, .5, .8), M("#3f8a4a", var=.2), int(a * 9), None, .3, 2) for a in np.linspace(0, 6.28, 5, endpoint=False)]
    cyl((12.2, 7.6, 0), (12.2, 7.6, 7.0), .12, .12, M("#2a2d38", metal=.4), 8); disc((12.2, 7.6, .1), .9, M("#2a2d38", metal=.4), depth=.16); cyl((12.2, 7.6, 6.6), (12.2, 7.6, 8.2), 1.3, .7, M("#ffe6b0", emit=1.6, fogon=False), 18)  # a floor lamp
    light("AREA", (0, 0, 11.5), 2200, "#fff0d8", 10, (0, 1, 0)); light("POINT", (12.2, 6.8, 7.2), 500, "#ffd9a0", .6)
    R["catH"] = cat(-11.2, 7.2, 3.4, 20)
    # birthday dressing: cake with seven candles, balloons, bunting
    F.CUR[0] = "bday"; C = E("cake", (2.1, 1.0, 2.95)); cyl((0, 0, 0), (0, 0, .1), 1.3, 1.3, M("#f6f2ea", rough=.4), 28, C); cyl((0, 0, .1), (0, 0, .8), 1.05, 1.05, M("#f3b4c8", rough=.6), 28, C); cyl((0, 0, .8), (0, 0, .95), 1.1, 1.08, M("#fff6f0", rough=.5), 28, C); [blob((math.cos(a) * 1.02, math.sin(a) * 1.02, .82), .13, M("#e8405a"), int(a * 7), C, .2, 1) for a in np.linspace(0, 6.2, 12, endpoint=False)]
    X["flames"] = []
    for i in range(7): a = i * 6.283 / 7; x, y = math.cos(a) * .62, math.sin(a) * .62; cyl((x, y, .95), (x, y, 1.6), .06, .06, M(("#4aa3df", "#f2c14e", "#8fd36a", "#f08ab0")[i % 4]), 8, C); X["flames"].append(blob((x, y, 1.76), (.09, .09, .18), M("#ffb347", emit=5, fogon=False), i, C, .1, 1))
    X["cakelight"] = light("POINT", (2.1, .4, 5.3), 260, "#ffb060", .4)
    for i, (x, y, z, c) in enumerate([(-11.2, 6.6, 8.6, "#e8405a"), (-10.2, 7.4, 9.5, "#4aa3df"), (11.6, 4.6, 8.9, "#f2c14e"), (12.4, 5.6, 9.8, "#8fd36a"), (10.9, 5.8, 10.3, "#b06ad8")]): ball((x, y, z), (.85, .85, 1.05), M(c, rough=.25, var=.04)); cyl((x, y, z - 1.05), (x + .2, y, 3.2 if x < 0 else 0), .02, .02, M("#f4f1ea"), 5)
    for k in range(20): x = -9.5 + k; z = 10.6 - 1.3 * math.sin(math.pi * (k + .5) / 20); mesh([(x - .34, 8.7, z), (x + .34, 8.7, z), (x, 8.7, z - 1.0)], [(0, 1, 2)], M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a")[k % 4]))
    for x, y, c in ((-2.45, .5, "#4aa3df"), (-1.55, .15, "#f2c14e"), (4.2, .4, "#e05a3a")): box((x, y, 3.25), (.9, .9, .6), M(c, var=.06), bevel=.05); box((x, y, 3.25), (.92, .2, .62), M("#fff6f0"), bevel=0)  # presents on the table
    F.CUR[0] = "magic"; text("MAGIC", (-.4, 8.7, 7.9), 1.15, M("#f2c14e", emit=.3), (90, 0, 0)); box((-.4, 8.86, 7.6), (5.6, .1, 3.4), M("#4a3296", var=.08), bevel=.05); text("SHOW", (-.4, 8.7, 6.6), 1.15, M("#f2c14e", emit=.3), (90, 0, 0)); [star((x, 8.72, z), .32, M("#fff0b0", emit=.8)) for x, z in ((-2.7, 8.6), (2.0, 8.7), (-2.6, 6.4), (2.0, 6.3))]  # Pip's hand-made poster on the dining room wall
SEATS = [(sx * (2.3 + 4.6 * i), -7 - 4.6 * r, max(0, r - 1) * .5) for r in range(6) for i in range(5) for sx in (-1, 1)]; MAXSEAT = (-2.3, -7.0); MOMSEAT = (2.3, -7.0); DADSEAT = (-6.9, -7.0); CATSEAT = (.1, -5.6); LAUGH = (11.5, -7.0); PBX, PBY = 4.6, 5.4  # the gym: seats (x, y, floor z), the magic box
def build_gym():
    """the school gym: the stage is y 0..17 (floor z 2.6), the seats face it (people sit at rot 180), the back wall is y -40"""
    F.CUR[0] = "gym"; random.seed(21); fl = M("#eea244", var=.1, kind="siding", rough=.5); box((0, -20, -.1), (68, 44, .2), fl, bevel=0); boxes([((0, -20, .005), (.3, 40, .012)), ((0, -12, .005), (50, .3, .012)), ((0, -34, .005), (50, .3, .012)), ((-25, -23, .005), (.3, 22, .012)), ((25, -23, .005), (.3, 22, .012))], M("#3f6fb0", rough=.5))
    wl = M("#3fb77c", var=.09, scale=.5); wb = M("#2f6fe0", var=.06); box((0, -40.2, 10), (68, .4, 20), wl, bevel=0); box((0, -39.96, 2), (68, .1, 4), wb, bevel=0)
    for sx in (-1, 1): box((sx * 33.2, -11, 10), (.4, 60, 20), wl, bevel=0); box((sx * 32.96, -11, 2), (.1, 60, 4), wb, bevel=0)
    cr_ = M("#fff3d6", var=.03); dg = M("#2c9a66", var=.06); boxes([((0, -39.94, 6.8), (68, .1, 2.0))] + [((sx * 32.94, -11, 6.8), (.1, 60, 2.0)) for sx in (-1, 1)], cr_); boxes([((0, -39.9, 6.8), (68, .1, 1.3))] + [((sx * 32.9, -11, 6.8), (.1, 60, 1.3)) for sx in (-1, 1)], dg)  # painted stripes round the hall (cream, deep green, cream) over the blue band
    for x, tx, c in ((-11.5, "GO", "#e5533c"), (11.5, "LLAMAS", "#2f6fe0")): box((x, -39.9, 16.6), (9.5, .16, 2.8), M(c, var=.05), bevel=.05); mesh([(x - 4.75, -39.9, 15.2), (x + 4.75, -39.9, 15.2), (x, -39.9, 13.9)], [(0, 1, 2), (2, 1, 0)], M(c, var=.05)); text(tx, (x, -39.78, 16.6), 1.7, M("#fff3d6", emit=.25), (90, 0, 180))  # the school team's banners
    lit, dark = M("#bfe0ff", emit=1.6, fogon=False), M("#1c2a5c", emit=.25, fogon=False)
    for sx in (-1, 1):
        for y in (-32, -22, -12): o = box((sx * 32.94, y, 13.2), (.1, 6, 4.4), lit, bevel=0); X.setdefault("winpanels", []).append((o, lit, dark)); boxes([((sx * 32.9, y, 13.2), (.16, .2, 4.6)), ((sx * 32.9, y, 13.2), (.16, 6.2, .2)), ((sx * 32.9, y, 15.5), (.2, 6.5, .26)), ((sx * 32.9, y, 10.9), (.2, 6.5, .26)), ((sx * 32.9, y - 3.1, 13.2), (.2, .26, 4.8)), ((sx * 32.9, y + 3.1, 13.2), (.2, .26, 4.8))], M("#f7f1e4"))
        for k in range(12): y = -37 + k * 2.6; mesh([(sx * 32.8, y - 1.0, 9.6), (sx * 32.8, y + 1.0, 9.6), (sx * 32.8, y, 7.9)], [(0, 1, 2), (2, 1, 0)], M(("#e05a3a", "#f2c14e", "#3f6fb0", "#8fd36a")[k % 4]))
    for k in range(22): x = -28 + k * 2.6; mesh([(x - 1.0, -39.9, 10.0), (x + 1.0, -39.9, 10.0), (x, -39.9, 8.3)], [(0, 1, 2), (2, 1, 0)], M(("#e05a3a", "#f2c14e", "#3f6fb0", "#8fd36a")[k % 4]))
    H = E("hoop", (0, -39.7, 0)); box((0, 0, 13.6), (6.4, .2, 4.2), M("#f7f7f2", var=.02), parent=H, bevel=.04); boxes([((0, -.12, 12.9), (2.2, .06, .14)), ((0, -.12, 14.5), (2.2, .06, .14)), ((-1.1, -.12, 13.7), (.14, .06, 1.7)), ((1.1, -.12, 13.7), (.14, .06, 1.7))], M("#d8483a"), H); bpy.ops.mesh.primitive_torus_add(major_radius=.95, minor_radius=.07, location=(0, 1.15, 12.4)); o = bpy.context.object; link(o); o.parent = H; o.data.materials.append(M("#e8842a", rough=.4))
    net = M("#f4f4f4"); [cyl((math.cos(a) * .95, 1.15 + math.sin(a) * .95, 12.4), (math.cos(a + .5) * .6, 1.15 + math.sin(a + .5) * .6, 10.9), .03, .03, net, 4, H) for a in np.linspace(0, 6.28, 12, endpoint=False)]; X["hoop"] = H
    disc((-20, -39.9, 14.2), 1.5, M("#f7f7f2"), (90, 0, 0), .16); disc((-20, -39.8, 14.2), 1.3, M("#2a2d38"), (90, 0, 0), .04); disc((-20, -39.74, 14.2), 1.2, M("#f7f7f2", emit=.3), (90, 0, 0), .04); box((-20, -39.68, 14.7), (.1, .04, 1.0), M("#2a2d38"), bevel=0); box((-19.7, -39.68, 14.2), (.7, .04, .1), M("#2a2d38"), bevel=0)  # the wall clock: seven sharp
    box((20, -39.9, 13.5), (5.2, .2, 2.0), M("#3a8a4a", rough=.5)); text("EXIT", (20, -39.78, 13.5), 1.2, M("#f4fff0", emit=1.2, fogon=False), (90, 0, 180))
    cl = box((0, -11, 20.2), (68, 60, .4), M("#e8dcc4"), bevel=0); cl.visible_shadow = False; [box((x, y, 19.7), (7, 2.2, .3), M("#fff6e0", emit=4, fogon=False), bevel=0) for x in (-18, 0, 18) for y in (-30, -16)]
    [light("AREA", (x, y, 19.2), 6500, "#fff0d8", 14, (x, y, 0), False) for x in (-14, 14) for y in (-26, -8)]  # (9000 burned every upturned face and the floor to pale yellow)
    # the stage
    st = M("#dba05c", var=.1, kind="siding", rough=.55); box((0, 8.6, 1.3), (68, 17.2, 2.6), st, bevel=0); box((0, -.06, 1.3), (68, .14, 2.6), M("#5a3a2a", var=.1), bevel=0); box((0, -.1, 2.5), (68, .3, .22), M("#f2c14e", rough=.4), bevel=.04)
    [box((x, -.3, 2.8), (.5, .3, .3), M("#ffe2a0", emit=3, fogon=False), bevel=.06) for x in np.linspace(-15, 15, 11)]  # footlights
    boxes([((-21, -.6, .86), (5, 1.1, 1.72)), ((-21, -1.7, .43), (5, 1.1, .86))], st)  # steps up, stage left
    box((0, 17.4, 10), (68, .4, 20), M("#3a2a4a"), bevel=0); pm = M("#e5533c", var=.05); [box((sx * 26, .3, 10), (14.4, 1.0, 20), pm, bevel=0) for sx in (-1, 1)]; box((0, .3, 17.6), (68, 1.0, 5.2), pm, bevel=0); [box((sx * 18.6, -.3, 8.8), (.6, .4, 12.4), M("#f2c14e", rough=.4), bevel=.08) for sx in (-1, 1)]; box((0, -.3, 15.1), (37.8, .4, .6), M("#f2c14e", rough=.4), bevel=.08)
    cm = M("#2f78ee", var=.1, scale=2.5, rough=.8); cm2 = M("#2b6ce0", var=.1, scale=2.5, rough=.8); curtain(-19, 19, 15.6, 2.6, 15.2, cm2, .34, 1.9); curtain(-19, -13.2, 1.6, 2.6, 15.2, cm, .3, 4.2); curtain(13.2, 19, 1.6, 2.6, 15.2, cm, .3, 4.2)
    for i in range(9): x = -16.9 + i * 4.22; mesh([(x - 2.11, .9, 15.2), (x + 2.11, .9, 15.2), (x + 2.11, .9, 13.4), (x, 1.0, 12.3), (x - 2.11, .9, 13.4)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], cm); mesh([(x - 2.11, .86, 13.5), (x, .96, 12.4), (x + 2.11, .86, 13.5), (x + 2.11, .86, 13.2), (x, .96, 12.06), (x - 2.11, .86, 13.2)], [(0, 1, 4, 5), (1, 2, 3, 4)], M("#f2c14e", rough=.4))
    F.CUR[0] = "show"  # show-night dressing: the banner and the magic box (not there on school days)
    text("MAGIC SHOW", (0, -.56, 17.3), 2.5, M("#f2c14e", emit=.35, rough=.4), (90, 0, 0), .12); [star((x, -.5, 17.3), .9, M("#fff0b0", emit=.7)) for x in (-12.4, 12.4)]
    [light("SPOT", (x, -16, 19), 3000, "#fff2d8", 1.0, (tx, 6, 3), spot=38) for x, tx in ((-9, -1), (9, 3))]
    # the magic box (lid hinged at the back), on a low stand
    B = E("mbox", (PBX, PBY, 2.6)); pm_ = M("#6a3fc0", var=.08, rough=.5); gd = M("#f2c14e", rough=.35, metal=.3); box((0, 0, .15), (3.3, 2.9, .3), M("#2a2440"), parent=B, bevel=.04)
    boxes([((0, -1.25, 1.3), (3.0, .12, 2.0)), ((0, 1.25, 1.3), (3.0, .12, 2.0)), ((-1.44, 0, 1.3), (.12, 2.5, 2.0)), ((1.44, 0, 1.3), (.12, 2.5, 2.0)), ((0, 0, .36), (3.0, 2.6, .12))], pm_, B); boxes([((0, 0, .42), (2.76, 2.38, .02)), ((0, 1.18, 1.3), (2.76, .02, 1.9)), ((-1.37, 0, 1.3), (.02, 2.38, 1.9)), ((1.37, 0, 1.3), (.02, 2.38, 1.9)), ((0, -1.18, 1.3), (2.76, .02, 1.9))], M("#1a1030"), B)
    boxes([((sx * 1.47, sy * 1.28, 1.3), (.16, .16, 2.06)) for sx in (-1, 1) for sy in (-1, 1)] + [((0, sy * 1.28, z), (3.1, .16, .14)) for sy in (-1, 1) for z in (.36, 2.28)] + [((sx * 1.47, 0, z), (.16, 2.7, .14)) for sx in (-1, 1) for z in (.36, 2.28)], gd, B)
    [star((x, -1.33, z), r, M("#fff0b0", emit=.6), parent=B) for x, z, r in ((-.85, 1.6, .3), (.9, 1.0, .24), (.75, 1.85, .16), (-.7, .8, .16))]; text("?", (0, -1.33, 1.3), 1.1, M("#fff0b0", emit=.6), (90, 0, 0), .04).parent = B
    L = E("mlid", (0, 1.31, 2.32), B); X["lid"] = L; box((0, -1.31, .07), (3.2, 2.8, .14), pm_, parent=L, bevel=.03); boxes([((0, -1.31 + sy * 1.34, .07), (3.24, .14, .18)) for sy in (-1, 1)] + [((sx * 1.56, -1.31, .07), (.14, 2.8, .18)) for sx in (-1, 1)], gd, L); box((0, -2.74, .0), (.5, .1, .3), gd, parent=L, bevel=.03)
    cr = E("carrot", (PBX + 2.5, PBY - 1.5, 2.72)); cyl((0, 0, 0), (.9, 0, 0), .16, .03, M("#f08a2a", var=.1), 8, cr); [box((-.14, 0, .04 * k), (.34, .05, .05), M("#4c9a52"), rot=(0, math.radians(-20 + k * 20), 0), parent=cr, bevel=0) for k in range(3)]; cr.rotation_euler = (0, 0, .5)  # twist clue: a carrot by the "empty" box
    F.CUR[0] = "gym"; R["catG"] = cat(CATSEAT[0], CATSEAT[1], 0, 170)  # the gray cat with the bandaid watches from the aisle
    # the poster by the stage steps
    P = E("poster", (-27, -.26, 0)); box((0, 0, 6.6), (6.2, .14, 7.4), M("#f7f0d0", var=.04), parent=P, bevel=.03); box((0, -.06, 6.6), (5.6, .06, 6.8), M("#4a3296", var=.08), parent=P, bevel=0); ym = M("#f2c14e", emit=.3); text("MAGIC", (0, -.14, 8.6), 1.25, ym).parent = P; text("SHOW", (0, -.14, 7.1), 1.25, ym).parent = P; text("FRIDAY", (0, -.14, 4.7), 1.0, M("#ffffff", emit=.4)).parent = P; [star((x, -.12, z), .34, M("#fff0b0", emit=.8), parent=P) for x, z in ((-2.2, 5.9), (2.2, 5.9), (-2.3, 9.5), (2.3, 9.5))]
    # seats: one chair mesh, copied; risers under the back rows; Max's chair has his name on it
    F.CUR[0] = "seats"; c0 = chairmesh("#2a86e6", 1.6, 2.2, 3.7); c0.location = (SEATS[0][0], SEATS[0][1] + .28, SEATS[0][2]); c0.rotation_euler = (0, 0, math.pi); [inst(c0, (x, y + .28, z), math.pi) for x, y, z in SEATS[1:]]
    [box((0, -7 - 4.6 * r - .2, max(0, r - 1) * .25 - .001), (50, 4.6, max(0, r - 1) * .5), M("#8a6a4a", var=.1), bevel=0) for r in range(2, 6)]
    N = E("namecard", (MAXSEAT[0], MAXSEAT[1] - .51, 0)); X["namecard"] = N; box((0, 0, 2.9), (1.7, .05, 1.2), M("#fbf8f0", rough=.6), parent=N, bevel=.02); text("MAX", (0, .05, 2.86), .62, M("#d8483a"), (90, 0, 180), .02).parent = N; star((.0, .05, 3.36), .12, M("#f2c14e"), (0, 0, 180), N); [box((sx * .7, .03, 3.44), (.36, .03, .16), M("#f0e4b0"), rot=(0, math.radians(sx * 20), 0), parent=N, bevel=0) for sx in (-1, 1)]
    # day dressing: lunch tables (pizza day) and the photo camera
    F.CUR[0] = "lunch"; tb = M("#5f7fb4", var=.04); box((0, -12, 2.7), (16, 3.6, .2), tb, bevel=.05); boxes([((sx * 7, -12 + sy * 1.3, 1.3), (.2, .2, 2.6)) for sx in (-1, 1) for sy in (-1, 1)], M("#7a8296")); [box((0, -12 + sy * 2.9, 1.5), (16, 1.5, .18), M("#3f6fb0", var=.06), bevel=.04) for sy in (-1, 1)]; boxes([((sx * 7, -12 + sy * 2.9, .7), (.2, 1.2, 1.4)) for sx in (-1, 1) for sy in (-1, 1)], M("#7a8296"))
    for x in (-5.4, -.6, 1.8, 4.6): box((x, -11.3, 2.84), (2.0, 1.4, .08), M(("#e05a3a", "#4aa3df", "#8fd36a", "#f2c14e")[int(x + 6) % 4], var=.05), bevel=.03)  # trays
    F.CUR[0] = "photo"; T = E("tripod", (0, -13, 0)); [cyl((0, 0, 4.2), (math.cos(a) * 1.5, math.sin(a) * 1.5, 0), .08, .06, M("#2a2d38", metal=.4), 6, T) for a in (.5, 2.6, 4.7)]; box((0, 0, 4.6), (1.5, 1.0, 1.0), M("#2a2d38", rough=.4), parent=T, bevel=.08); cyl((0, .5, 4.6), (0, 1.0, 4.6), .34, .4, M("#3a3d48", metal=.5, rough=.3), 16, T); X["flashbulb"] = box((.4, .2, 5.3), (.5, .3, .4), M("#ffffff", emit=6, fogon=False), parent=T, bevel=.05)
def build_box():
    """inside the magic box: dark, tiny, and there is a rabbit"""
    F.CUR[0] = "box"; dk = M("#3a2466", var=.1, rough=.9); boxes([((0, 2.05, 2.5), (6, .3, 5)), ((-2.65, 0, 2.5), (.3, 5, 5)), ((2.65, 0, 2.5), (.3, 5, 5)), ((0, 0, -.1), (6, 5, .2))], dk); box((0, .2, 3.62), (6, 4.6, .2), dk, bevel=0); box((1.25, 1.4, .875), (2.0, 1.2, 1.75), M("#4a3080", var=.1), bevel=.05)  # a little shelf for the rabbit
    X["slit"] = box((0, -1.9, 3.56), (4.8, .12, .1), M("#ffe6b0", emit=6, fogon=False), bevel=0); X["slitlight"] = light("AREA", (0, -1.7, 3.4), 60, "#ffd9a0", 2.5, (0, .6, 2.0)); [star((x, 1.88, z), r, M("#f2c14e", emit=.25)) for x, z, r in ((-1.9, 2.9, .28), (-.9, 3.2, .16), (.3, 2.7, .13))]
    F.CUR[0] = "lid"; dk2 = M("#2a1a4a", var=.1, rough=.9); boxes([((0, 1.6, 1.5), (3.4, .2, 3.0)), ((0, -1.6, 1.5), (3.4, .2, 3.0)), ((-1.6, 0, 1.5), (.2, 3.4, 3.0)), ((1.6, 0, 1.5), (.2, 3.4, 3.0))], dk2); boxes([((0, sy * 1.6, 3.05), (3.5, .26, .12)) for sy in (-1, 1)] + [((sx * 1.6, 0, 3.05), (.26, 3.5, .12)) for sx in (-1, 1)], M("#f2c14e", rough=.35, metal=.3))
    L = E("lid2", (0, 1.6, 3.1)); X["lid2"] = L; box((0, -1.6, .06), (3.5, 3.5, .12), M("#6a3fc0", var=.08), parent=L, bevel=0); box((0, -1.6, -.02), (3.3, 3.3, .04), M("#1a1030"), parent=L, bevel=0)
    box((0, 0, 30), (120, 120, .4), M("#ecdcc0", var=.04), bevel=0).visible_shadow = False; [box((x, y, 29.5), (10, 3.4, .3), M("#fff6e0", emit=5, fogon=False), bevel=0) for x in (-16, 0, 16) for y in (-14, 8)]; curtain(-30, 30, 12, 0, 29.6, M("#2a58b0", var=.1, scale=2.5), .5, 1.2)
    light("AREA", (0, -3, 14), 2500, "#fff0d8", 8, (0, 0, 3)); light("SPOT", (0, -9, 22), 30000, "#fff2d8", 1.0, (0, 0, 3), spot=40)
def build_common():
    sc = F.sc; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); rp = t.nodes.new("ShaderNodeValToRGB"); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[1].position = .62; m = e.new(.22); MV["world"] = dict(hor=e[0], mid=e[1], top=e[2]); MV["amb"] = bg.inputs[1]
    F.CUR[0] = None; R["sun"] = light("SUN", (0, 0, 50), 2, "#ffffff"); R["sun"].data.angle = .05; R["key"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3); R["rim"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; c.clip_start = float(os.environ.get("CLIP", .05)); c.clip_end = 1500; c.dof.use_dof = True; c.dof.aperture_fstop = .5; R["cam"] = o
# ================================================================= Gary, the rabbit, the props
class Llama:
    """Gary: blocky, woolly, a long neck, big eyes that never blink. Faces -y, feet at z 0, about 6.9 tall."""
    def __init__(s):
        F.CUR[0] = "gary"; W = M("#f6eedf", var=.07, scale=2.6, rough=.95); T = M("#cfa57a", var=.07, rough=.8); D = M("#5a4334", rough=.6); K = M("#141216", rough=.25); s.root = P = E("gary")
        blob((0, .25, 3.2), (1.16, 2.0, 1.1), W, 3, P, .13, 3); blob((0, -1.2, 3.3), (1.0, .9, 1.1), W, 8, P, .16, 3); s.tail = blob((0, 2.25, 3.65), .4, W, 5, P, .22, 2); s.tail0 = s.tail.location.copy()
        for sx in (-1, 1):
            for sy in (-1.05, 1.45): box((sx * .58, sy, 1.2), (.52, .52, 2.4), T, parent=P, bevel=.1); box((sx * .58, sy, .16), (.58, .58, .32), D, parent=P, bevel=.06); blob((sx * .58, sy, 2.2), (.42, .42, .5), W, int(sy * 3 + sx), P, .2, 2)
        s.neck = E("gneck", (0, -1.3, 3.75), P); blob((0, 0, 1.25), (.6, .6, 1.6), W, 11, s.neck, .12, 3); blob((0, .05, .2), (.78, .74, .6), W, 12, s.neck, .18, 2)
        s.head = H = E("ghead", (0, 0, 2.7), s.neck); box((0, -.15, .3), (1.2, 1.5, 1.12), T, parent=H, bevel=.16); box((0, -1.0, .06), (.82, .8, .62), M("#f4e6cf", var=.05), parent=H, bevel=.14); blob((0, .05, .98), (.56, .6, .36), W, 14, H, .28, 2); blob((0, .62, .5), (.5, .3, .5), W, 15, H, .22, 2)
        [box((sx * .15, -1.405, .2), (.1, .04, .07), K, parent=H, bevel=.02) for sx in (-1, 1)]; box((0, -1.405, -.02), (.4, .03, .045), K, parent=H, bevel=0)
        for sx in (-1, 1): ball((sx * .34, -.86, .5), (.29, .1, .31), M("#fbfbfb", rough=.3), H); ball((sx * .34, -.93, .5), (.16, .07, .19), K, H); ball((sx * .28, -.985, .59), (.05, .03, .05), M("#ffffff", emit=1.5), H); box((sx * .34, -.9, .83), (.62, .12, .07), M("#a8855f"), rot=(0, math.radians(-sx * 4), 0), parent=H, bevel=.02)  # the eyes: wide open, a flat deadpan lid line, no blink, ever
        s.jaw = E("gjaw", (0, -.95, -.2), H); box((0, -.05, -.1), (.7, .7, .2), M("#ead8bc", var=.05), parent=s.jaw, bevel=.08); s.smile = [box((sx * .3, -1.39, .06), (.14, .03, .045), K, rot=(0, math.radians(sx * 38), 0), parent=H, bevel=0) for sx in (-1, 1)]
        s.ears = []
        for sx in (-1, 1): e = E("gear", (sx * .42, .2, .82), H); mesh([(-.16, -.06, 0), (.16, -.06, 0), (.16, .06, 0), (-.16, .06, 0), (0, 0, .8)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], T, parent=e); mesh([(-.09, -.07, .08), (.09, -.07, .08), (0, -.03, .62)], [(0, 1, 2)], M("#e8b8a0"), parent=e); s.ears.append((e, sx))
        F.CUR[0] = None
    def set(s, x, y, rot, t, z=0, scale=.9, neck=10, head=(0, 0, 0), chew=1, mouth=0, ears=0, smile=0, live=True, flick=None):
        """never blinks. Alive anyway: he chews (jaw round and round, the head rocks with it), the ears flick one after the other (flick = a time for both to snap), the tail swishes, the long neck sways"""
        F.COL["gary"].hide_render = False; b = math.sin(t * 2.1) if live else 0; s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, math.radians(rot)); s.root.scale = (scale,) * 3; c = math.sin(t * 9.5) * chew * (1 - mouth); c2 = math.cos(t * 9.5) * chew * (1 - mouth)
        s.neck.rotation_euler = (math.radians(neck + 1.6 * b), 0, math.radians(1.2 * math.sin(t * 1.3) if live else 0)); s.head.rotation_euler = (math.radians(-neck + head[0] - 1.0 * b + 1.2 * abs(c)), math.radians(head[2] + 1.8 * c), math.radians(head[1])); s.jaw.location = (.11 * c, -.95, -.2 - .05 * (.5 + .5 * c2) * abs(chew) - .2 * mouth)
        for e, sx in s.ears: f = max(0, math.sin(t * 5.6 + sx * 1.4)) ** 10 + (bump(t, flick, .04, .14) if flick is not None else 0); e.rotation_euler = (math.radians(-8 - ears * 30 + 10 * f), math.radians(sx * (18 - 34 * f - ears * 10)), 0)
        s.tail.location = s.tail0 + V((.2 * math.sin(t * 6.5), 0, .05 * math.sin(t * 13))) if live else s.tail0
        for o in s.smile: o.hide_render = not smile
        return s
    def mouth(s): bpy.context.view_layer.update(); return s.head.matrix_world @ V((0, -1.5, -.02))
    def eyes(s): bpy.context.view_layer.update(); return s.head.matrix_world @ V((0, -1.0, .5))
def build_props():
    def col(n):
        F.CUR[0] = n; e = E(n, (0, 0, -60)); X[n] = e; return e
    wh, wh2 = M("#ffffff", emit=.86, fogon=False, var=0), M("#eaf2ff", emit=.8, fogon=False, var=0); r = random.Random(2)
    for i in range(4):
        e = col(f"puff{i}"); parts = []; sparks = []
        for k in range(11): d = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.7, 1))).normalized() * r.uniform(.5, 1); parts.append((blob((0, 0, 0), 1, wh if k % 3 else wh2, i * 20 + k, e, .16, 3), d, r.uniform(.55, .95)))
        for k in range(7): a = k * .9 + i; d = V((math.cos(a), r.uniform(-.4, .4), math.sin(a) * .9 + .2)); sparks.append((star((0, 0, 0), 1, M("#ffe36a", emit=2.5, fogon=False), parent=e), d))
        lt = light("POINT", (0, -.6, 0), 0, "#ffffff", .8, shadow=False); lt.parent = e; bpy.ops.mesh.primitive_torus_add(major_radius=.6, minor_radius=.07, major_segments=24, minor_segments=6, location=(0, 0, 0)); rg = bpy.context.object; link(rg); rg.data.materials.append(wh); rg.parent = e; X[f"puff{i}"] = (e, parts, sparks, lt, rg)
    F.CUR[0] = "sight"; gm = M("#ffe36a", emit=3, fogon=False); dots = [ball((0, 0, -90), .09, gm, seg=10) for _ in range(16)]; bpy.ops.mesh.primitive_torus_add(major_radius=.7, minor_radius=.06, location=(0, 0, -90)); o = bpy.context.object; link(o); o.data.materials.append(gm); X["sight"] = (dots, o)
    sp = M("#d6f0a8", rough=.15, var=.05)
    e = col("spit"); blob((0, 0, 0), (.2, .26, .2), sp, 1, e, .2, 2); blob((0, .34, .02), .1, sp, 2, e, .2, 1); blob((0, .56, 0), .06, sp, 3, e, .2, 1)
    for i in range(3): e = col(f"splat{i}"); blob((0, 0, 0), (.3, .09, .24), sp, 4 + i, e, .3, 2); [blob((dx, -.02, dz), (r_, .06, r_ * 1.1), sp, 9 + i + k, e, .25, 1) for k, (dx, dz, r_) in enumerate(((.3, .08, .1), (-.28, -.12, .09), (.12, -.28, .08)))]; cyl((.16, -.02, -.1), (.2, -.02, -.62), .055, .03, sp, 7, e); blob((.2, -.02, -.66), .06, sp, 30 + i, e, .1, 1)
    e = col("sandwich"); br = M("#e8c48a", var=.1); box((0, 0, 0), (.9, .9, .12), br, parent=e, bevel=.05); box((0, 0, .1), (.96, .96, .06), M("#6ab04c"), parent=e, bevel=.02); box((0, 0, .16), (.9, .9, .06), M("#f2d05a"), parent=e, bevel=.02); box((0, 0, .22), (.92, .92, .06), M("#d8584a"), parent=e, bevel=.02); box((0, 0, .31), (.9, .9, .12), br, parent=e, bevel=.05)
    e = col("basket"); bm = M("#d8483a", rough=.5); boxes([((0, 0, .06), (1.5, 1.0, .12)), ((0, -.5, .45), (1.5, .08, .8)), ((0, .5, .45), (1.5, .08, .8)), ((-.75, 0, .45), (.08, 1.0, .8)), ((.75, 0, .45), (.08, 1.0, .8))], bm, e); [box((x, y, .7), (.4, .4, .7), M(c, var=.08), parent=e, bevel=.04) for x, y, c in ((-.4, -.1, "#4aa3df"), (.1, .15, "#f2c14e"), (.45, -.2, "#8fd36a"))]; cyl((-.7, 0, .85), (0, 0, 1.5), .04, .04, M("#2a2d38"), 6, e); cyl((.7, 0, .85), (0, 0, 1.5), .04, .04, M("#2a2d38"), 6, e)
    for i in range(3): e = col(f"letter{i}"); box((0, 0, 0), (.9, .04, .6), M("#fbf8f0", rough=.6), parent=e, bevel=.01); mesh([(-.45, -.03, .3), (.45, -.03, .3), (0, -.03, -.02)], [(0, 1, 2)], M("#d8d2c4"), parent=e); box((.3, -.03, .17), (.16, .02, .16), M("#d8483a"), parent=e, bevel=0)
    e = col("bag"); bg = M("#8a5a3a", var=.14); box((0, 0, 0), (1.3, .6, 1.2), bg, parent=e, bevel=.1); box((0, -.05, .45), (1.36, .66, .4), M("#7a4a2c", var=.1), parent=e, bevel=.08); box((0, -.36, .3), (.24, .04, .2), M("#d8c060", metal=.6, rough=.3), parent=e, bevel=.01); [box((-.3 + k * .3, .05, .7), (.24, .04, .5), M("#fbf8f0"), rot=(0, math.radians(-8 + 8 * k), 0), parent=e, bevel=0) for k in range(3)]
    e = col("beard"); gh = M("#b8b2a6", var=.14, scale=4); blob((0, 0, 0), (.56, .26, .4), gh, 2, e, .22, 2); blob((0, .02, -.62), (.4, .22, .6), gh, 3, e, .28, 2)
    e = col("bcape"); cw = M("#f6f2ea", var=.03); mesh([(-1.1, -.64, 2.02), (1.1, -.64, 2.02), (1.1, .64, 2.02), (-1.1, .64, 2.02), (-2.0, -1.45, .15), (2.0, -1.45, .15), (2.0, .95, .15), (-2.0, .95, .15)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)], cw, parent=e); [box((sx, -1.07, 1.085), (.16, .04, 1.9), M("#d8483a"), rot=(math.radians(-23.4), 0, 0), parent=e, bevel=0) for sx in (-.75, 0, .75)]; box((0, 0, 2.05), (1.56, 1.34, .14), M("#3f6fb0"), parent=e, bevel=.04)  # the barber's cape: hangs from the neck (the arms are hidden under it, see caped())
    e = col("wand"); cyl((0, 0, -.25), (0, 0, 1.25), .055, .055, M("#16141c", rough=.4), 8, e); [cyl((0, 0, a), (0, 0, b), .06, .06, M("#fbfbfb", rough=.4), 8, e) for a, b in ((-.25, -.02), (1.02, 1.25))]
    e = col("card"); box((0, 0, 0), (1.5, .05, 1.0), M("#fbf8f0", rough=.6), parent=e, bevel=.02); text("MAX", (0, -.05, -.03), .54, M("#d8483a"), (90, 0, 0), .02).parent = e; star((0, -.05, .4), .1, M("#f2c14e"), parent=e)
    e = col("pizza"); mesh([(0, -.75, 0), (.55, .55, 0), (-.55, .55, 0), (0, -.75, .08), (.55, .55, .08), (-.55, .55, .08)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], M("#f2d87a", rough=.6), parent=e); box((0, .55, .07), (1.16, .2, .18), M("#e0a85a"), parent=e, bevel=.06); [disc((x, y, .1), .13, M("#c0392b"), depth=.04, parent=e, n=12) for x, y in ((0, 0), (.2, .32), (-.22, .28), (0, -.38))]
    e = col("ballp"); ball((0, 0, 0), .62, M("#e8842a", rough=.5, var=.06), e); [disc((0, 0, 0), .625, M("#2a2018"), rot, .04, e) for rot in ((0, 0, 0), (90, 0, 0), (0, 90, 0))]
    e = col("fchair"); o = chairmesh("#2a86e6", 1.6, 2.0, 3.6); o.parent = e
    e = col("tape"); disc((0, 0, 0), .34, M("#f0e4b0", rough=.4), (90, 0, 0), .22, e); disc((0, 0, 0), .2, M("#8a6a4a"), (90, 0, 0), .24, e)
    for i in range(2): e = col(f"strip{i}"); box((0, 0, 0), (.16, .02, .34), M("#f0e4b0", rough=.4), parent=e, bevel=0)
    for i in range(2): e = col(f"brow{i}"); box((0, 0, 0), (.28, .04, .08), M("#141216"), parent=e, bevel=.02)
    for n in ("1", "37", "112", "200"): e = col("g" + n); text(n, (0, 0, 0), 1.0, M("#f4f4ee", emit=.35)).parent = e
    for n in ("MON", "TUE", "WED", "THU"): e = col("d" + n); box((0, 0, 0), (2.6, .1, 1.3), M("#fbf8f0", rough=.6), parent=e, bevel=.03); text(n, (0, -.08, -.03), .74, M("#d8483a"), (90, 0, 0), .02).parent = e; box((0, .0, .7), (.3, .14, .3), M("#d8483a"), parent=e, bevel=.03)
    e = col("tally"); boxes([((-2.3 + (k + k // 5) * .19, 0, 0), (.05, .02, .5)) for k in range(20)], M("#f4f4ee", emit=.35), e); [box((-2.3 + (g * 6 + 2) * .19, -.01, 0), (.9, .02, .05), M("#f4f4ee", emit=.35), rot=(0, math.radians(24), 0), parent=e, bevel=0) for g in range(4)]
    e = col("watch"); disc((0, 0, 0), 1.0, M("#c8ccd4", metal=.6, rough=.3), (90, 0, 0), .24, e); disc((0, -.1, 0), .86, M("#fbfbf6", emit=.25), (90, 0, 0), .08, e); boxes([((math.sin(a) * .72, -.15, math.cos(a) * .72), (.06, .02, .06)) for a in np.linspace(0, 6.28, 12, endpoint=False)], M("#2a2d38"), e); cyl((0, 0, 1.0), (0, 0, 1.3), .12, .12, M("#c8ccd4", metal=.6, rough=.3), 10, e); text("60", (0, -.16, .34), .3, M("#d8483a"), (90, 0, 0), .01).parent = e
    h = E("whand", (0, -.17, 0), e); box((0, 0, .34), (.07, .03, .72), M("#d8483a"), parent=h, bevel=0); X["whand"] = h
    e = col("rabbit"); rw = M("#fbfbf8", var=.04, rough=.9); blob((0, .1, .5), (.5, .62, .5), rw, 1, e, .1, 2); blob((0, -.3, 1.05), (.4, .4, .38), rw, 2, e, .08, 2); blob((0, .7, .45), .2, rw, 3, e, .2, 1); X["rear"] = []
    for sx in (-1, 1): q = E("rear", (sx * .17, -.22, 1.34), e); box((0, 0, .45), (.17, .09, .9), rw, parent=q, bevel=.06); box((0, -.05, .45), (.08, .02, .66), M("#f3b4c8"), parent=q, bevel=0); X["rear"].append((q, sx)); ball((sx * .16, -.64, 1.12), (.06, .04, .075), M("#141216", rough=.2), e); box((sx * .2, -.5, .12), (.2, .34, .22), rw, parent=e, bevel=.08)
    box((0, -.7, 1.0), (.09, .04, .06), M("#f08ab0"), parent=e, bevel=.02)
    e = col("carrots"); [(cyl((x, y, .1), (x + .8, y + .1, .1), .15, .03, M("#f08a2a", var=.1), 8, e), box((x - .12, y, .12), (.3, .05, .05), M("#4c9a52"), parent=e, bevel=0)) for x, y in ((0, 0), (.1, .34))]
    e = col("confetti"); X["confetti_e"] = e; X["confetti"] = [(box((0, 0, 0), (.22, .02, .32), M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a", "#f08ab0", "#ffffff")[k % 6], emit=.5), parent=e, bevel=0), r.uniform(-1, 1), r.uniform(-1, 1), r.random(), r.uniform(.6, 1.4)) for k in range(90)]
    e = col("sweat"); [blob((sx * .78, -.4, 4.9 + k * .0), (.07, .05, .13), M("#bfe6ff", emit=.5, rough=.1), k + int(sx), e, .1, 1) for k, sx in enumerate((-1, 1))]
    F.CUR[0] = None
def confetti(t, cx, cy, top=16, w=18, d=10):
    F.COL["confetti"].hide_render = False; X["confetti_e"].location = (0, 0, 0)
    for o, a, b, ph, v in X["confetti"]: z = top - ((t * 4.2 * v + ph * top) % top); o.location = (cx + a * w + .6 * math.sin(t * 3 * v + ph * 9), cy + b * d, z); o.rotation_euler = (t * 5 * v + ph * 6, t * 3 + ph * 4, ph * 6)
def halfcut(o):
    """Dad's half haircut: drop every lock of hair on his left (x > 0); the dark scalp cap underneath reads as the clipped side"""
    me = o.data; n = len(me.vertices); par = list(range(n))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for p in me.polygons:
        v = p.vertices; a = find(v[0])
        for q in v[1:]: par[find(q)] = a
    co = np.zeros(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); root = np.array([find(i) for i in range(n)]); sx = {}; cnt = {}
    for i in range(n): sx[root[i]] = sx.get(root[i], 0) + co[i, 0]; cnt[root[i]] = cnt.get(root[i], 0) + 1
    kill = {k for k in sx if sx[k] / cnt[k] > .03}; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(n) if root[i] in kill], context="VERTS"); bm.to_mesh(me); bm.free()
def cape(r):
    """Pip's magician cape: hangs from the back of his shoulders (red outside, gold lining), a gold clasp at the neck"""
    vs = []; N, K = 12, 8
    for j in range(K + 1):
        v = j / K; z = 3.98 - 2.75 * v; w = 1.0 + .62 * v ** .8; y = .56 + .5 * v ** 1.3
        for i in range(N + 1): u = i / N * 2 - 1; vs.append((u * w, y + .1 * v * math.sin(u * 6), z))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)]; o = cast.obj("cape", vs, fs, [cast.mat("cape", "#d8323c", rough=.7, glow=.12), cast.mat("capein", "#f2c14e", rough=.6, glow=.1)], smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .07; s.material_offset = 1; cast.hang(o, r.body, (0, 0, 2))
    c = cast.limbbox((0, .5, 4.03), (2.06, .2, .16), cast.mat("capec", "#d8323c", rough=.7, glow=.12)); cast.hang(c, r.body, (0, 0, 2)); b = cast.limbbox((0, -.56, 3.86), (.26, .08, .26), cast.mat("clasp", "#f2c14e", rough=.3, metal=.6, glow=.2), .06); cast.hang(b, r.body, (0, 0, 2)); return [o, c, b]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sneeze_motion.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sneeze_shots.py")).read())
# ================================================================= build once, then render
SHOTS.sort(key=lambda s: s["t0"])
for i, s in enumerate(SHOTS): s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else END; s["i"] = i
if A.list: [print(f'{s["t0"]:7.2f} {s["t1"] - s["t0"]:5.2f} {s["name"]:14s} {s["set"]} {s["mood"]}') for s in SHOTS]; print(f"{len(SHOTS)} shots, END {END}, {round(END * A.fps)} frames at {A.fps} fps"); sys.exit()
want = [s for s in SHOTS if not A.shots or s["name"] in A.shots.split(",")]; jobs = []
for s in want:
    f0, f1 = round(s["t0"] * A.fps), round(s["t1"] * A.fps)
    tm = A.times if A.times != "cut" else ",".join(["0.12", "0.88"] + [f"{(q[0] + d) / (s['t1'] - s['t0']):.3f}" for q in CUT2.get(s["name"][:3], ()) for d in (-.05, .05)])  # --times cut: both ends of each shot and either side of each second angle
    for f in range(f0, f1) if not A.times else sorted(set(round((s["t0"] + float(x) * (s["t1"] - s["t0"])) * A.fps) for x in tm.split(","))): jobs.append((s, f))
jobs = [j for j in jobs if j[1] / A.fps < float(os.environ.get("TMAX", 1e9))]  # TMAX=3: only frames before 3 s (for test clips of the hook, whose shot comes back twice)
k, n = map(int, A.part.split("/")); jobs = [j for i, j in enumerate(jobs) if (i // 30) % n == k] if not A.times else jobs[k::n]; os.makedirs(A.out, exist_ok=True); path = lambda f: os.path.join(os.path.abspath(A.out), f"f_{f:05d}.jpg"); jobs = [j for j in jobs if not os.path.exists(path(j[1]))]
if not jobs: print("nothing to do"); sys.exit()
SETS = {"street": ("street", "sky"), "store": ("store",), "sea": ("sea", "sky"), "field": ("field", "sky"), "home": ("home",), "bday": ("home", "bday"), "magic": ("home", "magic"), "gym": ("gym", "seats", "show"), "gymprep": ("gym", "seats"), "gymday": ("gym",), "box": ("box",), "lid": ("lid",)}; PLACES = ("street", "sky", "store", "sea", "field", "home", "bday", "magic", "gym", "seats", "show", "box", "lid")
T0 = time.time(); sc = F.init(); build_common(); sets = {c for j in jobs for c in SETS[j[0]["set"]]}; R["lamps"] = []
if "sky" in sets: build_sky()
if "street" in sets: build_street(); build_town()
if "store" in sets: build_store()
if "sea" in sets: build_sea()
if "field" in sets: build_field()
if "home" in sets: build_home()
if "gym" in sets: build_gym(); build_gymdeco()
if {"box", "lid"} & sets: build_box()
for l in R["lamps"]: l.hide_render = True  # daytime: the street lamps are off
build_props(); build_fx(); G = Llama(); R["scis"] = F.Scissors(); F.CUR[0] = None; PROPS = [n for n in F.COL if n not in PLACES]
bl = lambda *f: tuple(x for k in f for x in ((k, k + "+blink") if k in ("neutral", "smile", "worried", "sad", "determined", "happy") else (k,)))
FACES = {"max": bl("neutral", "smile", "worried", "sad", "determined", "happy") + ("grin", "sly", "awe", "scared", "shout", "strain", "tickle", "achoo", "achoo2", "wide", "wide+tear", "tape", "neutral+l", "neutral+r", "neutral+u", "neutral+d", "smile+tear", "happy+tear", "awe+nb", "neutral+nb", "sad+nb", "wide+nb", "strain+nb", "worried+nb", "tickle+nb", "achoo+nb", "smile+l", "smile+r", "worried+u", "sad+d"),
 "pip": bl("neutral", "smile", "worried", "sad", "happy") + ("grin", "awe", "scared", "determined", "neutral+l", "neutral+r", "neutral+d", "smile+l", "smile+r", "smile+tear", "happy+tear", "sad+tear", "worried+d", "worried+l", "worried+r", "sad+d", "smile+d"),
 "maxmom": bl("neutral", "smile", "worried", "happy") + ("tickle", "achoo", "shout", "scared", "awe", "grin", "neutral+l", "neutral+r", "smile+tear"), "maxdad": bl("neutral", "smile", "worried", "happy") + ("tickle", "achoo", "shout", "scared", "awe", "grin", "neutral+l", "neutral+u", "sad"), "mailman": bl("neutral", "smile", "worried", "sad") + ("tickle", "achoo", "shout", "scared", "neutral+l", "neutral+d")}
XF = bl("neutral", "smile", "happy", "worried") + ("grin", "sad", "sly", "awe", "scared", "shout", "strain", "tickle", "achoo", "wide", "neutral+l", "neutral+r", "neutral+u", "smile+l", "smile+r")
HELP = dict(mx=("max",), pp=("pip",), crowd=EXTRAS)
def who(c, seen=None):  # the cast a shot needs: names in its code, and in the helpers it calls
    flat = lambda k: [y for x in k for y in flat(x)] if isinstance(k, tuple) else [k]
    seen = set() if seen is None else seen; out = {x for x in flat(c.co_consts) if isinstance(x, str) and x in cast.CAST} | {w for n in c.co_names for w in HELP.get(n, ())}
    for k in c.co_consts:
        if hasattr(k, "co_consts"): out |= who(k, seen)
    for n in c.co_names:
        f = globals().get(n)
        if isinstance(f, type(who)) and n not in seen and f.__module__ == __name__: seen.add(n); out |= who(f.__code__, seen)
    return out
NEED = set().union(*(who(s["f"].__code__) for s in {id(j[0]): j[0] for j in jobs}.values()))
def fogit(r):
    for o in r.objs:
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material and not sl.material.get("fg") and sl.material.name != "void": sl.material["fg"] = 1; F.fogged(sl.material)
    for m in r.faces.values():
        if not m.get("fg"): m["fg"] = 1; F.fogged(m)
F.CUR[0] = "crowd"; F.into("crowd"); PROPS.append("crowd")
for w in cast.CAST:
    if w not in NEED or w not in MAIN + EXTRAS: continue
    before = set(bpy.data.objects); r = cast.make(sc, w, FACES.get(w, XF))
    if w == "maxdad": halfcut(r.hair)
    if w == "pip": r.cape = cape(r)
    r.objs = [o for o in bpy.data.objects if o not in before]; fogit(r)
    if w in MAIN: R[w] = r; continue
    c = bpy.data.collections.new("src_" + w); lc = bpy.data.collections.new("lite_" + w); SRC[w] = r; INST[w] = []; FULL[w] = c; LITE[w] = lc  # an extra: the posed source rig lives in its own collection outside the scene; the scene holds instances of it
    h = r.hair.copy(); h.data = r.hair.data.copy(); sc.collection.objects.link(h); md = h.modifiers.new("d", "DECIMATE"); md.ratio = .14; me = bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get())); h.modifiers.remove(md); h.data = me; sc.collection.objects.unlink(h)  # the seated crowd wears a light copy of the hair
    for o in r.objs: [u.objects.unlink(o) for u in list(o.users_collection)]; c.objects.link(o); lc.objects.link(o) if o is not r.hair else lc.objects.link(h)
    for i in range(8): e = bpy.data.objects.new(f"{w}{i}", None); e.instance_type = "COLLECTION"; e.instance_collection = c; e.location = (0, 0, -500); F.into("crowd").objects.link(e); INST[w].append(e)
F.CUR[0] = None; RIGS = [R[w] for w in MAIN if w in R]
sc.render.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = A.samples; e.use_raytracing = False; e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 4; e.shadow_resolution_scale = .6 if A.scale < .5 else 1; e.use_fast_gi = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = int(1080 * A.scale); sc.render.resolution_y = int(1920 * A.scale); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; print(f"BUILT {time.time() - T0:.0f}s", flush=True)
for s, f in jobs:
    t = max(0, f / A.fps - s["t0"]); X["key"] = X["rimk"] = 1; X["side"] = -1; X["now"] = f / A.fps; X["post"] = []; X["name"] = s["name"]; X["set"] = s["set"]; X["T"] = s["t1"] - s["t0"]; X["dir"] = 1 if s["i"] % 2 else -1; X["trav"] = TRAV.get(s["set"], 1); X["cut"] = CUT2.get(s["name"][:3])
    X["eye"] = None
    for ps in (0, 1):  # every frame's shot code runs twice: the first pass finds where the camera is, the second poses the faces knowing it (eyesafe) and hides trail motes in front of a head
        X["key"] = X["rimk"] = 1; X["side"] = -1; X["post"] = []
        for n, c in F.COL.items(): c.hide_render = n in PROPS or (n in PLACES and n not in SETS[s["set"]])
        F.COL["crowd"].hide_render = False
        for q in RIGS: q.show(False)
        for es in INST.values():
            for e_ in es: e_.location = (0, 0, -500)
        R["cam"].data.dof.aperture_fstop = .5
        if "lid" in X: X["lid"].rotation_euler = (0, 0, 0); X["lid"].location.z = 2.32; X["namecard"].location = (MAXSEAT[0], MAXSEAT[1] - .51, 0); X["namecard"].rotation_euler = (0, 0, 0); R["catG"].location = (CATSEAT[0], CATSEAT[1], 0); R["catG"].rotation_euler = (0, 0, math.radians(170))  # the gray cat watches the show from the aisle floor, by the front row
        if "flames" in X: [setattr(o, "hide_render", False) for o in X["flames"]]; X["cakelight"].data.energy = 260
        if "hchair" in X: X["hchair"][0].rotation_euler = (0, 0, 0)
        if "catF" in R: R["catF"].location = (-9.2, 7.2, 3.8); R["catF"].rotation_euler = (0, 0, math.radians(20))
        if "slit" in X: X["slit"].hide_render = False; X["slitlight"].data.energy = 60
        if "flashbulb" in X: X["flashbulb"].hide_render = True
        mood(s["mood"]); life(X["now"], s["set"]); s["f"](t, s["t1"] - s["t0"]); X["eye"] = V(R["cam"].location)
    [q() for q in X["post"]]; rig(s["mood"], X["key"], X["rimk"], X["side"])
    if os.environ.get("DRY"): continue  # DRY=1: run every shot's code without rendering (a quick check for errors)
    sc.render.filepath = path(f); a = time.time(); bpy.ops.render.render(write_still=True); print(f"{s['name']} {f} {time.time() - a:.2f}", flush=True)

if os.environ.get("DRY"): [print("BURST %7.2f %-14s %d %s %s" % b) for b in sorted(X.get("blog", ()))]
