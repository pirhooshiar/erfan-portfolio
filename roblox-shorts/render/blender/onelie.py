"""In This Town, Every Dad Gets One Lie a Year... Mine Never Used His. The whole film, in Blender (built like cutter.py).
Local CPU test renders (Mesa llvmpipe) leak one memfd mapping per GPU buffer per frame; raise `sysctl -w vm.max_map_count=4000000` or the process segfaults after ~8 frames (not seen with a real GPU).
python onelie.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--times 0.2,0.8] [--list]   (frames: DIR/f_00001.jpg, numbered on the film's own clock)
The gimmick: a flat soft shadow mesh under every person; spend your lie and it turns WHITE (sh=1 in act()). Characters cast no real shadow, the blob is the shadow."""
import argparse, math, random, os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector as V, noise
import film as F, cast
from film import M, box, cyl, blob, inst, light, aim, house, lamp, tree, cat, text, mesh, link, ez, back, keyed, walk, run, alive
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k, default=d) for k, d in (("out", "out/onelie"), ("shots", ""), ("part", "0/1"), ("times", ""))]; ap.add_argument("--fps", type=int, default=60); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--samples", type=int, default=24); ap.add_argument("--list", action="store_true"); A = ap.parse_args()
SHOTS = []; END = 130.74  # last word ("because...") ends at 130.24 + 0.5 s, so the end frame loops into frame 1
def shot(name, t0, set="home", mood="night"): return lambda f: SHOTS.append(dict(name=name, t0=t0, set=set, mood=mood, f=f)) or f
# ================================================================= helpers used by the shots
R = {}; X = {}; MV = {}; SH = {}
def act(who, x, y, rot, t, pose=None, face="neutral", z=0, scale=1, live=True, seed=None, sh=None, shd=None, shl=1.0, src=None):
    """place a rig; sh: None = no shadow blob, 0 = dark shadow, 1 = WHITE shadow (lie spent), 0..1 fades; shd = (dx, dy) direction the shadow falls, src = (lx, ly) light the shadow runs away from"""
    r = R[who]; r.show(True); p = keyed(pose, t) if isinstance(pose, list) else (pose or {}); p = alive(p, t, (seed if seed is not None else len(who))) if live else p
    r.pose(p, t); r.place(x, y, rot, z, scale); k = face if isinstance(face, str) else [v for a, v in face if t >= a][-1]
    if "+" not in k and (t + len(who) * .37) % 2.6 > 2.49 and k + "+blink" in r.faces: k += "+blink"
    r.face(k)
    if sh is not None:
        if src is not None: d = V((x - src[0], y - src[1], 0)); shd = (d.x, d.y) if d.length > .01 else (0, -1)
        shade(who, x, y, z, sh, shd or X.get("shdir", (0, -1)), shl * scale)
    return r
def shade(who, x, y, z, w, d, k=1.0):  # the shadow blob: a long body ellipse and a head disk, on the ground, running along d
    b, h = SH[who]; a = math.atan2(d[1], d[0]); c, s = math.cos(a), math.sin(a); L = 5.1 * k
    for o in (b, h): o.hide_render = False; o["white"] = float(w)
    b.location = (x + c * L * .44, y + s * L * .44, z + .05); b.rotation_euler = (0, 0, a); b.scale = (L * .5, 1.15 * k, 1)
    h.location = (x + c * L * .92, y + s * L * .92, z + .05); h.rotation_euler = (0, 0, a); h.scale = (.95 * k, .95 * k, 1)
def flick(t, t0, seq="0101", per=.3, before=1.0):  # white/dark flicker, every state >= 0.26 s (photosensitive kids); seq chars: 0 dark 1 white
    if t < t0: return before
    i = min(int((t - t0) / per), len(seq) - 1); return float(seq[i])
def cam(t, keys, tgt=None, shake=.012, linear=False, dof=None, roll=0):
    """keys: [(t, loc, target, lens)]"""
    f = (lambda k: max(0, min(1, k))) if linear else ez; c = R["cam"]; loc = V(keyed([(k[0], k[1]) for k in keys], t, f)); tg = V(tgt) if tgt is not None else V(keyed([(k[0], k[2]) for k in keys], t, f)); ln = keyed([(k[0], k[3]) for k in keys], t, f)
    j = lambda s: noise.noise((t * 1.4, s, 0)) * 2; loc += V((j(1), j(2), j(3))) * shake; tg += V((j(4), j(5), j(6))) * shake; aim(c, loc, tg); c.rotation_euler.rotate_axis("Z", math.radians(roll + j(7) * shake * 14)); c.data.lens = ln; c.data.dof.focus_distance = dof or (tg - loc).length; X["tg"] = tg; X["loc"] = loc
def use(n): F.COL[n].hide_render = False; return X.get(n)
def at(e, loc, rot=(0, 0, 0), s=1): e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (s,) * 3; return e
def lunch(r, side="R", rot=None):  # the lunch box hangs from Dad's hand
    h = r.hand(side); return at(use("lunch"), (h.x, h.y, h.z - .5), rot or (0, 0, math.degrees(r.root.rotation_euler.z)))
def torch(r, side="R", tgt=None, on=True):  # the flashlight in a fist, pointing where the arm points
    e = use("torch"); bpy.context.view_layer.update(); mw = (r.aL if side == "L" else r.aR).matrix_world; p = mw @ V((0, 0, -1.62)); q = mw @ V((0, 0, -3.5))
    aim(e, (p.x, p.y, p.z), (q.x, q.y, q.z) if tgt is None else tgt); X["torchlight"].data.energy = 900 if on else 0; return e
def hp(r, p): bpy.context.view_layer.update(); return r.head.matrix_world @ V(p)  # a point in character space on the head -> world
def bp(r, p): bpy.context.view_layer.update(); return r.body.matrix_world @ V(p)  # a point in body space (shoulders at z 1.8) -> world
# ================================================================= moods: sky, sun, fog, key and rim that ride with the camera
MOOD = {"night": dict(hor="#3b4d92", top="#0a1130", amb=.85, sun=("#9db4ff", 1.4, (-.45, .55, -.7)), fog=("#33437f", 26, 150, .9), key=("#ffe9d2", 1.0), rim=("#7fa2ff", 1.7), stars=1, lamps=1, shdir=(0, -1)),
 "day": dict(hor="#b7cde8", top="#3a74c9", amb=.8, sun=("#ffe4bc", 2.2, (.38, -.5, -.78)), fog=("#c6d6e8", 40, 230, .65), key=("#fff0d8", .45), rim=("#dfe9ff", .9), stars=0, lamps=0, shdir=(.6, -.8), exp=-.25, gamma=.9, shw=((.93, .9, .84, 1), .22, .1)),
 "dusk": dict(hor="#f2a878", top="#45609f", amb=.8, sun=("#ffb070", 2.4, (.5, -.5, -.42)), fog=("#e09a86", 34, 190, .8), key=("#fff0e0", .7), rim=("#ffb070", 1.4), stars=0, lamps=1, shdir=(.7, -.7), exp=-.15, gamma=.95, shw=((.97, .94, .9, 1), .6, .25)),
 "plant": dict(hor="#2c3a6e", top="#080c22", amb=.8, sun=("#9db4ff", 1.2, (-.45, .55, -.7)), fog=("#283462", 30, 170, .9), key=("#ffe4c4", 1.1), rim=("#8fb0ff", 1.8), stars=1, lamps=1, shdir=(-1, 0))}
def mood(m):
    d = MOOD[m]; F.fog(*d["fog"]); w = MV["world"]; w["hor"].color = cast.lin(d["hor"]); w["mid"].color = tuple((a + b) / 2 for a, b in zip(cast.lin(d["hor"]), cast.lin(d["top"]))); w["top"].color = cast.lin(d["top"]); MV["amb"].default_value = d["amb"]
    s = R["sun"]; s.data.color = cast.lin(d["sun"][0])[:3]; s.data.energy = d["sun"][1]; s.rotation_euler = V(d["sun"][2]).to_track_quat("-Z", "Y").to_euler(); F.COL["stars"].hide_render = not d["stars"]; X["shdir"] = d["shdir"]
    for l in R["lamps"]: l.hide_render = not d["lamps"]
    sc.view_settings.exposure = d.get("exp", 0); sc.view_settings.gamma = d.get("gamma", 1.0)  # day: darker sky, a little contrast, warm sun
    if "sh_white" in MV: wc, em, edge = d.get("shw", ((1, 1, 1, 1), 1.6, .36)); MV["sh_white"].default_value = wc; MV["sh_em"].default_value = em; MV["sh_edge"].position = edge  # white shadows: glowing at night, soft off-white with a feathered edge by day
    for o, lit, dark in X.get("winpanels", []): o.data.materials[0] = lit if d["lamps"] else dark
def rig(m, key=1, rim=1, side=-1):  # soft key up beside the camera, coloured rim behind the subject; sized by distance
    d = MOOD[m]; t, c = X["tg"], X["loc"]; v = (c - t); L = max(3.2, min(v.length, 13)); v.z = 0; v = v.normalized() if v.length > .01 else V((0, -1, 0)); s = V((-v.y, v.x, 0)) * side
    for o, pos, col, e, k in ((R["key"], t + v * L * .85 + s * L * .55 + V((0, 0, L * .55)), d["key"], key, 21), (R["rim"], t - v * L * .75 - s * L * .5 + V((0, 0, L * .7)), d["rim"], rim, 26)): aim(o, pos, t); o.data.color = cast.lin(col[0])[:3]; o.data.energy = col[1] * e * k * L ** 2 / 4; o.data.size = L * .42
# ================================================================= the places
SNOW = lambda: M("#d4dde8", var=.07, scale=.4, rough=.95); WOOD = lambda: M("#8a6a4a", var=.12, kind="siding"); TRIM = lambda: M("#f0ece4", var=.04)
def mound(x, y, r, seed=0): return blob((x, y, -.1), (r, r * .8, r * .45), SNOW(), seed, None, .35, 2)
def baretree(x, y, s=1, seed=0):
    P = F.empty("btree", (x, y, 0)); link(P); P.scale = (s,) * 3; B = M("#5a4334", kind="bark"); r = random.Random(seed); cyl((0, 0, -.2), (0, 0, 5.5), .45, .22, B, parent=P, wob=.4, seg=5, seed=seed)
    for i in range(7): a = i * .9 + r.random(); z0 = 3 + r.uniform(0, 2.2); L = r.uniform(2.0, 3.4); e = (math.cos(a) * L, math.sin(a) * L, z0 + r.uniform(1.0, 2.6)); cyl((0, 0, z0), e, .16, .05, B, 7, P, .3, 3, seed + i); cyl(e, (e[0] + math.cos(a + 1) * 1.2, e[1] + math.sin(a + 1) * 1.2, e[2] + .9), .06, .02, B, 6, P)
    blob((0, 0, 7.2), (.5, .5, .25), SNOW(), seed, P, .3, 1); return P
def porch(x, y0, c_post="#f0ece4", wood="#8a6a4a", light_on=True):
    """deck in front of the house wall at y0 (the door is at (x, y0)): floor top z .5, steps down to the path, posts, rails, roof, a porch lantern right of the door"""
    W, T = M(wood, var=.12, kind="siding"), M(c_post, var=.04); box((x, y0 - 2.3, .25), (8.4, 4.6, .5), W, bevel=0); box((x, y0 - 5.0, .17), (3.6, .9, .34), W, bevel=0); box((x, y0 - 5.6, .08), (3.6, .6, .16), W, bevel=0); box((x, y0 - 6.9, .02), (3.0, 2.2, .06), M("#b9bcc4", var=.08), bevel=0)
    for sx in (-1, 1):
        cyl((x + sx * 3.9, y0 - 4.3, .4), (x + sx * 3.9, y0 - 4.3, 7.0), .2, .2, T, 10); box((x + sx * 2.85, y0 - 4.3, 1.65), (2.1, .14, .12), T); box((x + sx * 2.85, y0 - 4.3, .95), (2.1, .14, .12), T); box((x + sx * 4.1, y0 - 2.1, 1.65), (.14, 4.4, .12), T); box((x + sx * 4.1, y0 - 2.1, .95), (.14, 4.4, .12), T)
        for i in range(4): box((x + sx * (2.0 + i * .55), y0 - 4.3, 1.3), (.08, .08, .8), T, bevel=0)
        for i in range(7): box((x + sx * 4.1, y0 - .2 - i * .62, 1.3), (.08, .08, .8), T, bevel=0)
    box((x, y0 - 2.2, 7.15), (9.2, 4.8, .3), M("#3b3f63", kind="tiles")); box((x, y0 - 4.55, 6.85), (9.2, .25, .5), T)
    box((x + 2.0, y0 - .17, 6.3), (.5, .3, .76), M("#2a2d38", metal=.4, rough=.5)); box((x + 2.0, y0 - .2, 6.3), (.36, .22, .52), M("#ffd79a", emit=2.5 if light_on else .4, fogon=False)); box((x + 2.0, y0 - .18, 6.75), (.6, .36, .1), M("#2a2d38", metal=.4, rough=.5))
    return light("POINT", (x + 2.0, y0 - .6, 6.1), 700 if light_on else 0, "#ffc27a", .4)
def winpanels(P, opens, y):  # a lit panel behind every window opening at night, dark glass by day
    lit, dark = M("#ffcf7a", emit=1.2, fogon=False), M("#26304f", rough=.2)
    for q in opens: o = box((P.location.x + (q[0] + q[2]) / 2, y + .12, (q[1] + q[3]) / 2), (q[2] - q[0] + .2, .08, q[3] - q[1] + .2), lit, bevel=0); X.setdefault("winpanels", []).append((o, lit, dark))
def mailbox(x, y, rot=0, c="#3f6fb0"):
    mb = F.empty("mail", (x, y, 0)); link(mb); mb.rotation_euler = (0, 0, math.radians(rot)); box((0, 0, 1.35), (.24, .24, 2.7), M("#6a4a34"), parent=mb); bx = M(c, rough=.45)
    [box(p, s, bx, parent=mb) for p, s in (((0, 0, 2.75), (1.1, 1.7, .1)), ((-.52, 0, 3.2), (.08, 1.7, .9)), ((.52, 0, 3.2), (.08, 1.7, .9)), ((0, 0, 3.65), (1.1, 1.7, .1)), ((0, .82, 3.2), (1.1, .08, .9)))]; box((.62, .2, 3.6), (.06, .14, .7), M("#d8483a"), parent=mb); return mb
def fence(x0, x1, y, c="#ece7dc"):
    x = x0
    while x < x1: box((x, y, .95), (.34, .12, 1.7), M(c)); x += .52
    box(((x0 + x1) / 2, y, 1.25), (x1 - x0, .1, .16), M("#dcd6ca")); box(((x0 + x1) / 2, y, .6), (x1 - x0, .1, .16), M("#dcd6ca"))
PX = 72.0  # the plant fence line; the road runs along x at y = -10 from Ben's house to the plant gate
def build_home():
    F.CUR[0] = "road"; random.seed(5); mesh([(-200, -150, 0), (260, -150, 0), (260, 200, 0), (-200, 200, 0)], [(0, 1, 2, 3)], SNOW(), loc=(0, 0, -.04)); AS = M("#474b5e", var=.14, scale=.8); box((-4, -10, 0), (190, 9.6, .06), AS, bevel=0)
    for s in (-1, 1): box((-4, -10 + s * 5.9, .1), (190, 2.4, .24), M("#b9bcc4", var=.1), bevel=0); box((-4, -10 + s * 4.85, .12), (190, .24, .3), M("#d0ccd2", var=.06), bevel=0)
    for i in range(40): box((-90 + i * 4.4, -10, .04), (2.0, .26, .02), M("#e8d9a0", rough=.7), bevel=0)
    R["lamps"] += [lamp(x, -4.2, -90) for x in (-12, 10, 32, 54)] + [lamp(x, -15.8, 90) for x in (-1, 21, 43, 65)]
    for i, (x, y) in enumerate([(-7.6, -1.5), (8.6, -.4), (-26, -2), (27, -1), (14, -18), (-12, -19), (38, -19), (48, -2), (44, -21), (-45, -1), (-9, -32), (24, -33)]): baretree(x, y, random.uniform(.9, 1.3), i)
    for i, (x, y, r) in enumerate([(-5, -5.2, 1.2), (6.2, -5.4, 1.0), (-11, -16, 1.4), (16, -15.5, 1.1), (30, -4.5, 1.3), (44, -16, 1.2), (-30, -5, 1.5), (60, -5, 1.1)]): mound(x, y, r, i)
    # bench on the far sidewalk, hydrant, a bus-stop sign (no words)
    box((26, -16, 1.1), (3.4, 1.0, .18), M("#8a6a4a")); box((26, -16.5, 1.7), (3.4, .16, .9), M("#8a6a4a")); [box((26 + sx * 1.4, -16, .55), (.16, 1.0, 1.1), M("#2a2d38")) for sx in (-1, 1)]; cyl((40, -4.6, 0), (40, -4.6, 1.5), .22, .22, M("#c8392b"), 10)
    # the houses across the road (behind the porch cameras) and down the street
    cols = [("#8a9c74", "#4a3a44"), ("#b97a7a", "#3c4460"), ("#d8c08a", "#6a4038"), ("#7a86b4", "#38304e"), ("#9ab0a8", "#4c3c38"), ("#c29a6a", "#3a4a5c")]
    for k, x in enumerate((-22, 0, 22, 44)): a, b = cols[k % 6]; house(x, -30, 180, a, b, w=11 + k % 3, d=9, h=8.8 + k % 3 * .8, seed=20 + k, door_c=("#7a2f2a", "#2f5a6a", "#6a4a8a", "#3a6a4a")[k % 4])
    for k, x in enumerate((-19, 19, 38, 56)): a, b = cols[(k + 3) % 6]; house(x, 9 + k % 2, 0, a, b, w=11 + k % 2, d=9, h=8.6 + k % 3 * .7, seed=30 + k, door_c=("#2f5a6a", "#6a4a8a", "#3a6a4a", "#7a2f2a")[k % 4])
    # far hills and a few far roofs so wide shots have a background
    for i, (x, y, r) in enumerate([(-60, 90, 40), (10, 110, 55), (80, 95, 45), (150, 80, 38), (-130, 70, 42), (120, -90, 44), (-40, -95, 40), (40, -110, 50)]): blob((x, y, -r * .55), (r, r * .9, r * .5), M("#cfd9e4", var=.1, scale=.2), i, None, .25, 2)
    F.CUR[0] = "home"; P = house(0, 8.0, 0, "#8aa7c8", "#3b3f63", w=13, d=10, h=9.5, opens=[(-4.3, 2.6, -1.9, 5.4, 1), (2.6, 2.6, 5.0, 5.4, 1)], seed=3, door="open", door_c="#b5513f", number="7"); winpanels(P, [(-4.3, 2.6, -1.9, 5.4), (2.6, 2.6, 5.0, 5.4)], 3.0)
    R["porch"] = porch(0, 3.0); mailbox(4.9, -3.4, 0); fence(-7.4, -2.4, -2.6); fence(2.4, 7.4, -2.6)
    # the front door swings inward (X["door"].rotation_euler.z); the house wall has the opening, a dark hall sits behind it
    D = F.empty("door", (-1.45, 2.98, 0)); link(D); X["door"] = D; dm = M("#b5513f", rough=.5); box((1.45, 0, 3.1), (2.9, .2, 6.2), dm, parent=D); [box((1.45 + sx * .62, -.12, z), (.95, .08, 2.1), M("#b5513f", rough=.5, var=.2), parent=D) for sx in (-1, 1) for z in (1.7, 4.4)]; box((2.5, -.24, 3.0), (.2, .24, .2), M("#e0b04a", rough=.3, metal=.7), parent=D)
    box((0, 6.6, 3.3), (3.4, .4, 6.6), M("#1a1410"), bevel=0); box((0, 5.0, .2), (3.4, 3.6, .4), M("#6a4a34", var=.1), bevel=0)  # the dark hall + its floor behind the open door
    R["cat"] = cat(3.4, -1.3, 1.71, 30)  # the gray cat with the bandaid sits on the right porch rail (a36 brings it onto the deck)
def build_plant():
    F.CUR[0] = "plant"; FM = M("#5a6068", rough=.6, metal=.3); BR = M("#7a5a52", kind="brick"); r = random.Random(7)
    for y in range(-34, 15, 3):
        if -16 < y < -4: continue
        cyl((PX, y, 0), (PX, y, 4.6), .13, .11, FM, 8); box((PX, y + 1.5, 2.4), (.06, 2.9, 4.2), M("#6c7480", rough=.7), bevel=0) if y + 1.5 < -16 or y + 1.5 > -4 else None
    for y in (-14.8, -5.2): box((PX, y, 3.2), (1.5, 1.5, 6.4), BR, bevel=0); box((PX, y, 6.6), (1.8, 1.8, .4), M("#d9d2c6"))
    box((PX, -10, 7.4), (1.0, 11.0, 1.3), M("#3a4050", rough=.5)); text("BOTTLE PLANT", (PX - .55, -10, 7.4), .9, M("#ffe7b0", emit=1.3, fogon=False), (90, 0, -90)); cyl((PX, -10, 8.1), (PX, -10, 11.2), 1.0, 1.0, M("#79c8a8", emit=.7, rough=.3), 20); cyl((PX, -10, 11.2), (PX, -10, 12.6), 1.0, .45, M("#79c8a8", emit=.7, rough=.3), 20); cyl((PX, -10, 12.6), (PX, -10, 13.2), .5, .5, M("#e04a3a"), 12)
    box((PX + .4, -7.2, 2.4), (.08, 3.6, 4.4), FM, rot=(0, 0, math.radians(62)), bevel=0); box((PX + .4, -12.8, 2.4), (.08, 3.6, 4.4), FM, rot=(0, 0, math.radians(-62)), bevel=0)  # gate leaves swung open
    box((PX + 27, -10, 7), (36, 46, 14), M("#6b7280", var=.1, kind="siding"), bevel=0); box((PX + 27, -10, 14.3), (37, 47, .6), M("#4a505c")); cyl((PX + 34, 4, 14), (PX + 34, 4, 32), 1.8, 1.4, BR, 16); box((PX + 15, -10, 16.5), (6, 6, 4), M("#4a505c"))
    for y in range(-30, 10, 5):
        for z in (4.2, 9.6): box((PX + 8.95, y, z), (.1, 2.6, 1.8), M("#ffd27a", emit=1.1 if r.random() < .7 else .15, fogon=False), bevel=0)
    for y in (-21, 1): cyl((PX + 2, y, 0), (PX + 2, y, 9.5), .2, .16, FM, 8); box((PX + 1.4, y, 9.3), (1.4, .7, .5), FM); box((PX + 1.2, y, 9.05), (.9, .5, .1), M("#e8f0ff", emit=4, fogon=False)); R["lamps"].append(light("SPOT", (PX + 1.3, y, 9.0), 2600, "#dfe8ff", .5, (PX - 6, -10, 0), spot=110))
    box((PX - 2.8, -3.2, 1.6), (2.6, 2.6, 3.2), M("#9aa0aa", var=.08)); box((PX - 2.8, -3.2, 3.35), (3.0, 3.0, .3), M("#4a505c")); box((PX - 4.12, -3.2, 2.0), (.1, 1.4, 1.0), M("#ffd27a", emit=1.0, fogon=False), bevel=0)  # guard hut
    E = F.empty("vend", (PX - 3.6, -17.0, 0)); link(E); X["vend"] = E; box((0, 0, 2.2), (1.7, 2.4, 4.4), M("#b8403c", rough=.4), parent=E); box((-.86, .25, 2.5), (.1, 1.6, 3.0), M("#9fd8ff", emit=1.6, fogon=False), parent=E, bevel=0); box((-.88, -.85, 3.3), (.08, .4, .5), M("#2a2d38"), parent=E, bevel=0); box((-.9, -.85, 3.3), (.04, .06, .16), M("#101010"), parent=E, bevel=0); box((-.88, -.85, 1.0), (.08, .5, .5), M("#2a2d38"), parent=E, bevel=0)
    for i in range(3):
        for j in range(3): box((-.92, -.2 + j * .45, 1.5 + i * .85), (.1, .32, .5), M(("#f2c14e", "#e05a3a", "#4aa3df", "#8fd36a", "#f08ab0", "#f7f0d0")[(i * 3 + j) % 6], rough=.5), parent=E, bevel=.02)
    box((-.95, .25, 3.95), (.06, 1.4, .18), M("#ffffff", emit=1.5, fogon=False), parent=E, bevel=0); box((-.9, -.85, 1.75), (.04, .5, .28), M("#f4efe2"), parent=E, bevel=0); text("STILL TAKES COINS", (-.93, -.85, 1.75), .07, M("#b8302a"), (90, 0, -90)).parent = E
    box((PX - 9, -20.5, .07), (5.4, .18, .02), M("#f4f4f4"), bevel=0); box((PX - 9, -25.5, .07), (5.4, .18, .02), M("#f4f4f4"), bevel=0); box((PX - 11.6, -23, .07), (.18, 5.0, .02), M("#f4f4f4"), bevel=0); text("9", (PX - 8.2, -23, .08), 1.6, M("#f4f4f4"), (0, 0, -90))
    C = F.empty("car", (PX - 9, -23, 0)); link(C); X["car"] = C; cb = M("#7a8f6a", rough=.4, var=.1); box((0, 0, 1.15), (5.4, 2.6, 1.1), cb, parent=C); box((.2, 0, 2.05), (3.2, 2.3, .95), M("#2a3448", rough=.2), parent=C); box((.2, 0, 2.55), (3.0, 2.2, .1), cb, parent=C)
    for sx in (-1.8, 1.8):
        for sy in (-1.35, 1.35): bpy.ops.mesh.primitive_cylinder_add(radius=.55, depth=.4, location=(sx, sy, .55), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.parent = C; o.data.materials.append(M("#16181f"))
    box((-2.72, .8, 1.2), (.1, .5, .3), M("#ffe9b0", emit=2, fogon=False), parent=C); box((-2.72, -.8, 1.2), (.1, .5, .3), M("#ffe9b0", emit=2, fogon=False), parent=C); blob((PX - 9, -23, 2.5), (1.4, 1.1, .3), SNOW(), 3, None, .3, 1)
    for i, (x, y) in enumerate([(PX + 3, -16), (PX + 3.2, -14.4), (PX + 4.4, -15.2), (PX + 3, -13), (PX + 6, -17)]): box((x, y, .6 + (i % 2) * 1.2), (1.4, 1.2, 1.1), M(("#b98a56", "#a87a48", "#c49a66")[i % 3]), rot=i * 9)
    for i, (x, y, r) in enumerate([(PX - 6, -1, 1.2), (PX - 14, -19, 1.3), (PX - 5, -30, 1.4), (PX - 20, -2, 1.1)]): mound(x, y, r, 40 + i)
SX = 300.0  # the town: shops along a street that runs along y
def shop(x, y, rot, wall_c, sign, sign_c, w=12, d=9, h=7.2, awn=None, seed=0, door_c="#5a3a34", trim="#f0ece4", win=((-4.6, 1.2, -1.9, 5.4, 1), (1.9, 1.2, 4.6, 5.4, 1))):
    P = house(x, y, rot, wall_c, "#000000", trim=trim, w=w, d=d, h=h, opens=list(win), seed=seed, door=True, door_c=door_c, roof=False); f = -d / 2; T = M(trim, var=.04)
    box((0, 0, h + .15), (w + .5, d + .5, .3), M("#4a505c"), parent=P); box((0, f - .2, h + .55), (w + .6, .3, .5), T, parent=P); box((0, f - .3, h + 1.5), (w * .78, .3, 1.5), M(sign_c, rough=.4), parent=P); text(sign, (0, f - .48, h + 1.5), .9, M("#fff8e8", emit=.3), (90, 0, 0)).parent = P
    for q in win: box(((q[0] + q[2]) / 2, f + .1, (q[1] + q[3]) / 2), (q[2] - q[0] + .2, .08, q[3] - q[1] + .2), M("#2a3448", rough=.15), parent=P, bevel=0)
    if awn: box((0, f - 1.3, 6.1), (w * .72, 2.6, .12), M(awn, rough=.6), rot=(math.radians(14), 0, 0), parent=P); [box((sx * w * .34, f - 2.4, 5.3), (.1, .1, 1.5), T, parent=P) for sx in (-1, 1)]
    return P
def build_town():
    F.CUR[0] = "town"; random.seed(11); mesh([(SX - 150, -120, 0), (SX + 150, -120, 0), (SX + 150, 190, 0), (SX - 150, 190, 0)], [(0, 1, 2, 3)], SNOW(), loc=(0, 0, -.04)); box((SX, 20, 0), (9.6, 240, .06), M("#474b5e", var=.14, scale=.8), bevel=0)
    for s in (-1, 1):
        box((SX + s * 6.1, 20, .1), (2.6, 240, .24), M("#b9bcc4", var=.1), bevel=0); box((SX + s * 4.85, 20, .12), (.24, 240, .3), M("#d0ccd2", var=.06), bevel=0)
        for i in range(60): box((SX + s * 6.1, -80 + i * 2.6, .225), (2.6, .06, .01), M("#8e8a94"), bevel=0)
    for i in range(40): box((SX, -70 + i * 4.4, .04), (.26, 2.0, .02), M("#e8d9a0", rough=.7), bevel=0)
    # right side (fronts face -x): the dentist, the town hall; left side (fronts face +x): the corner store, the pizza place, the fix-it shop (closed; behind the cameras until the reveal)
    P = shop(SX + 14, 0, -90, "#9fd3d8", "DENTIST", "#2f6f8a", seed=1, door_c="#2f6f8a"); tooth = M("#f7f7f2", var=.03); box((.0, -4.5 - .55, 10.4), (1.6, .6, 1.5), tooth, parent=P, bevel=.3); [box((sx * .45, -5.05, 9.3), (.5, .5, .9), tooth, parent=P, bevel=.2) for sx in (-1, 1)]
    th = house(SX + 15, 24, -90, "#d8d2c4", "#40506e", w=18, d=12, h=11, door="open", opens=[(-7.4, 2, -4.4, 7, 1), (4.4, 2, 7.4, 7, 1)], seed=8, trim="#f3efe6"); E = F.empty("hall", (SX + 15, 24, 0)); link(E); E.rotation_euler = (0, 0, math.radians(-90)); box((0, 0, 5.4), (17, .2, 10.6), M("#5c6c94"), parent=E); box((0, -3.2, .1), (17, 6.4, .2), M("#6f5a4c"), parent=E)
    for sx in (-3.1, 3.1): cyl((sx, -8.0, 0), (sx, -8.0, 9.4), .5, .42, M("#f0ebe0", var=.05), 20, E); box((sx, -8.0, .3), (1.5, 1.5, .6), M("#f0ebe0"), parent=E)
    box((0, -7.4, 9.7), (9, 3.4, .8), M("#f0ebe0", var=.05), parent=E); text("TOWN HALL", (0, -9.16, 9.7), .72, M("#30406a"), (90, 0, 0)).parent = E; box((0, -7.9, 11.6), (3, 2.8, 2.4), M("#f0ebe0"), parent=E); bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=.3, vertices=32, location=(0, -9.4, 11.6), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.parent = E; o.data.materials.append(M("#ffe7b0", emit=.6, fogon=False))
    shop(SX + 14, 46, -90, "#c9b58a", "CAFE", "#7a3a2a", seed=4, awn="#7a3a2a"); shop(SX + 14, -24, -90, "#b8a0c8", "BOOKS", "#4a3068", seed=5)
    P = shop(SX - 14, 0, 90, "#e0c070", "STORE", "#b8302a", seed=2, awn="#c8463a", door_c="#3a6a4a")
    for i, c in enumerate(("#e8842a", "#6ab04c", "#d8483a", "#f2c14e")): box((SX - 8.2, -4.6 + i * 1.35, .55), (1.1, 1.2, 1.1), M("#a87a48"), bevel=.04); [blob((SX - 8.2 + random.uniform(-.3, .3), -4.6 + i * 1.35 + random.uniform(-.3, .3), 1.15 + random.uniform(0, .15)), .26, M(c, var=.15), i * 4 + k, None, .15, 1) for k in range(4)]
    cat(SX - 8.2, 1.2, 1.1, 60)  # the gray cat with the bandaid sits on the store's fruit crates
    shop(SX - 14, 24, 90, "#d9a066", "PIZZA", "#8a2a2a", seed=3, awn="#2f7a4a"); shop(SX - 14, 46, 90, "#a8c0a0", "BAKERY", "#5a3a34", seed=6, awn="#d8a860")
    P = shop(SX - 14, -24, 90, "#7a86b4", "FIX-IT", "#38304e", seed=7, door_c="#38304e"); F.CUR[0] = "closed"; box((SX - 9.3, -24 - 3.2, 3.8), (.1, 2.4, 1.3), M("#f4efe2"), bevel=.02); text("CLOSED", (SX - 9.22, -24 - 3.2, 3.8), .55, M("#b8302a"), (90, 0, 90)); box((SX - 9.3, -24 - 3.2, 4.6), (.04, .04, .4), M("#5a4a3a")); [box((SX - 9.26, -24 + 2.9 + k * .7, 2.1 + k * .5), (.08, .9, 1.2 - k * .3), M("#b98a56", var=.2), rot=(0, 0, math.radians(-8 + k * 6)), bevel=.02) for k in range(3)]; blob((SX - 8.4, -24 + 4.4, .4), (.5, .5, .5), M("#6a5a40", var=.3), 9, None, .4, 2)
    F.CUR[0] = "town"
    for k, (x, y) in enumerate([(SX - 14, 70), (SX + 14, 70), (SX - 15, 92), (SX + 15, 94)]): house(x, y, 90 if x < SX else -90, ("#b97a7a", "#8a9c74", "#c29a6a", "#9ab0a8")[k], ("#3c4460", "#4a3a44", "#3a4a5c", "#4c3c38")[k], seed=50 + k)
    R["lamps"] += [lamp(SX + 5.6, -8, 180), lamp(SX - 5.6, 9, 0), lamp(SX + 5.6, 25, 180), lamp(SX - 5.6, 42, 0), lamp(SX - 5.6, -20, 0)]
    for i, (x, y) in enumerate([(7.7, 12), (-7.7, -17.5), (7.8, 36), (-7.8, 34), (7.8, 58), (-7.8, 60), (-7.7, 14)]): baretree(SX + x, y, random.uniform(.9, 1.2), 20 + i)
    for i, (x, y, r) in enumerate([(7.4, 6, 1.0), (-7.2, 8, .9), (7.5, 30, 1.1), (-7.5, 18, 1.0), (7.3, -14, 1.0), (-7.3, -6, .8), (7.6, 52, 1.2)]): mound(SX + x, y, r, 30 + i)
    box((SX + 7.6, 18, 1.1), (1.0, 3.4, .18), M("#8a6a4a")); box((SX + 8.1, 18, 1.7), (.16, 3.4, .9), M("#8a6a4a")); [box((SX + 7.6, 18 + sy * 1.4, .55), (1.0, .16, 1.1), M("#2a2d38")) for sy in (-1, 1)]; cyl((SX - 6.4, 30, 0), (SX - 6.4, 30, 1.5), .22, .22, M("#c8392b"), 10)
    # bunting + a banner across the street (New Year's Eve, no trees, no Santa)
    for k in range(18): x = -8.5 + k; z = 8.2 - 1.2 * math.sin(math.pi * (k + .5) / 18); mesh([(SX + x - .3, 12, z), (SX + x + .3, 12, z), (SX + x, 12.02, z - .9)], [(0, 1, 2)], M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a")[k % 4]))
    cyl((SX - 9, 12, 0), (SX - 9, 12, 8.4), .14, .1, M("#2a2d38"), 8); cyl((SX + 9, 12, 0), (SX + 9, 12, 8.4), .14, .1, M("#2a2d38"), 8); box((SX, 12.1, 9.5), (10, .12, 1.4), M("#f7f0d0"), bevel=.02); text("HAPPY NEW YEAR", (SX, 12.02, 9.5), .8, M("#b8302a"), (90, 0, 0))
    # the phone booth by the store
    B = F.empty("booth", (SX - 7.3, -7.5, 0)); link(B); bm = M("#2a4a8a", rough=.4); box((0, 0, .12), (3.4, 3.4, .24), bm, parent=B); box((0, 0, 6.4), (3.6, 3.6, .3), bm, parent=B); [box((sx * 1.6, sy * 1.6, 3.2), (.16, .16, 6.4), bm, parent=B, bevel=0) for sx in (-1, 1) for sy in (-1, 1)]
    [box((sx * 1.64, 0, 3.2), (.04, 3.0, 6.0), M("#9fd8ff", rough=.05), parent=B, bevel=0) for sx in (-1, 1)]; box((0, 1.64, 3.2), (3.0, .04, 6.0), M("#9fd8ff", rough=.05), parent=B, bevel=0); box((0, 1.5, 3.8), (.7, .3, 1.1), M("#1c1f2a", rough=.4), parent=B); box((0, 1.42, 3.6), (.2, .2, .18), M("#f2c14e", emit=.4), parent=B)
    for i, (x, y, r) in enumerate([(-60, 110, 40), (10, 140, 55), (70, 120, 45), (140, 90, 38), (-130, 90, 42)]): blob((SX + x, y, -r * .55), (r, r * .9, r * .5), M("#cfd9e4", var=.1, scale=.2), i, None, .25, 2)
GX = 200.0  # Grandpa's porch
def build_gp():
    F.CUR[0] = "gp"; random.seed(9); mesh([(GX - 90, -70, 0), (GX + 90, -70, 0), (GX + 90, 90, 0), (GX - 90, 90, 0)], [(0, 1, 2, 3)], SNOW(), loc=(0, 0, -.04)); P = house(GX, 8.0, 0, "#c9b58a", "#5a3a34", w=12, d=9, h=8.4, opens=[(1.6, 2.6, 4.4, 5.4, 1)], seed=9, door=True, door_c="#3a6a5c"); winpanels(P, [(1.6, 2.6, 4.4, 5.4)], 3.5)
    R["porch2"] = porch(GX, 3.5, "#e8e0cc", "#7a5a40", light_on=False); box((GX, -5.6, .02), (3, 3.6, .06), M("#b9bcc4", var=.08), bevel=0); box((GX, -9.2, .1), (80, 2.4, .24), M("#b9bcc4", var=.1), bevel=0); box((GX, -15, 0), (80, 9.6, .06), M("#474b5e", var=.14, scale=.8), bevel=0); box((GX - 1.7, -1.0, .85), (2.2, 1.0, .7), M("#6a4a34", rough=.5, var=.1))
    C = F.empty("chair", (GX - 1.7, 1.0, .5)); link(C); cm = M("#6a4a34", rough=.5, var=.1); box((0, 0, 1.3), (3.8, 2.4, .28), cm, parent=C); box((0, 1.75, 2.9), (3.8, .28, 3.0), cm, parent=C); [box((sx * 1.7, 0, .65), (.18, 2.2, 1.3), cm, parent=C) for sx in (-1, 1)]; [box((sx * 1.95, -.1, 2.1), (.2, 2.0, .18), cm, parent=C) for sx in (-1, 1)]; [box((sx * 1.95, .2, 1.8), (.14, .14, .6), cm, parent=C) for sx in (-1, 1)]
    [mesh([(sx * 1.8, -1.5, -.4), (sx * 1.8, 1.5, -.4), (sx * 1.8, 1.2, 0), (sx * 1.8, -1.2, 0)], [(0, 1, 2, 3)], cm, parent=C) for sx in (-1, 1)]; box((0, 1.58, 2.6), (3.4, .3, 1.6), M("#a84a3c", var=.2), parent=C)  # rockers + a cushion
    T = F.empty("table", (GX + 2.0, .6, .5)); link(T); box((0, 0, 1.55), (1.8, 1.8, .12), cm, parent=T); [box((sx * .7, sy * .7, .75), (.14, .14, 1.5), cm, parent=T) for sx in (-1, 1) for sy in (-1, 1)]
    cyl((0, 0, 1.62), (0, 0, 2.3), .72, .72, M("#f3c4cf", rough=.6), 24, T); cyl((0, 0, 2.3), (0, 0, 2.42), .78, .78, M("#fff6f0", rough=.5), 24, T); [blob((math.cos(a) * .6, math.sin(a) * .6, 2.45), .09, M("#e8405a"), int(a * 7), T, .2, 1) for a in np.linspace(0, 6.2, 8, endpoint=False)]
    text("60", (0, .3, 2.75), .62, M("#f2b430", rough=.4), (90, 0, 0), ext=.1).parent = T; [cyl((sx * .42, .25, 2.42), (sx * .42, .25, 3.1), .05, .05, M("#f4e8d0"), 8, T) for sx in (-1, 1)]; [blob((sx * .42, .25, 3.2), (.06, .06, .12), M("#ffb347", emit=4, fogon=False), 1, T, .1, 1) for sx in (-1, 1)]
    box((-.1, .9, 2.0), (.5, .3, .4), M("#8a4a2a", rough=.4), parent=T); box((-.1, .74, 2.05), (.3, .04, .2), M("#e8e0c0", emit=.3), parent=T)  # a little radio
    fence(GX - 7.4, GX - 1.2, 7.6); fence(GX + 1.2, GX + 7.4, 7.6); baretree(GX - 8.6, -2, 1.2, 60); baretree(GX + 9, -1, 1.0, 61); mailbox(GX + 4.9, -3.4, 0, "#8a3a3a"); [mound(GX + x, y, r, 70 + i) for i, (x, y, r) in enumerate([(-5.2, -5.4, 1.2), (6.4, -5.6, 1.0), (-9, 4, 1.5), (10, 5, 1.3)])]
    for k, x in enumerate((-20, 20)): house(GX + x, 9, 0, ("#8a9cc0", "#c08a78")[k], ("#4a3438", "#3a4460")[k], seed=80 + k)
    for i, (x, y, r) in enumerate([(-50, 70, 40), (20, 80, 50), (70, 60, 38)]): blob((GX + x, y, -r * .55), (r, r * .9, r * .5), M("#cfd9e4", var=.1, scale=.2), i, None, .25, 2)
def build_common():
    F.CUR[0] = "stars"; r = random.Random(1); vs, fs = [], []
    for i in range(420):
        a, e = r.uniform(0, 6.28), r.uniform(.06, 1.4); c = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 700; s = c.orthogonal().normalized(); u = s.cross(c.normalized()); q = r.uniform(.5, 1.5); b = len(vs); vs += [c + s * q, c + u * q, c - s * q, c - u * q]; fs.append((b, b + 1, b + 2, b + 3))
    X["stars"] = mesh(vs, fs, M("#e8eeff", emit=1.6, fogon=False)); bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24); o = bpy.context.object; link(o); o.data.materials.append(M("#fff3d2", emit=1.25, fogon=False)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); X["moon"] = o; F.CUR[0] = None
    sc = F.sc; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); rp = t.nodes.new("ShaderNodeValToRGB"); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[1].position = .62; m = e.new(.22); MV["world"] = dict(hor=e[0], mid=e[1], top=e[2]); MV["amb"] = bg.inputs[1]
    R["sun"] = light("SUN", (0, 0, 50), 2, "#ffffff"); R["sun"].data.angle = .05; R["key"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3); R["rim"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; c.clip_start = float(os.environ.get("CLIP", .05)); c.clip_end = 1500; c.dof.use_dof = True; c.dof.aperture_fstop = .5; R["cam"] = o
def shadow_mat():
    """one material for every shadow blob: soft radial edge; the object's 'white' property mixes dark -> glowing white"""
    m = bpy.data.materials.new("shadow"); m.use_nodes = True; m.surface_render_method = "BLENDED"; t = m.node_tree; b = t.nodes["Principled BSDF"]; N = t.nodes.new; L = t.links.new; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    tc = N("ShaderNodeTexCoord"); vm = N("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"; vm.inputs[1].default_value = (.5, .5, .5); L(tc.outputs["Generated"], vm.inputs[0]); fl = N("ShaderNodeVectorMath"); fl.operation = "MULTIPLY"; fl.inputs[1].default_value = (1, 1, 0); L(vm.outputs[0], fl.inputs[0]); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(fl.outputs[0], ln.inputs[0]); rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position = .36; e[1].position = .5; e[0].color = (1, 1, 1, 1); e[1].color = (0, 0, 0, 1); L(ln.outputs["Value"], rp.inputs[0])
    at_ = N("ShaderNodeAttribute"); at_.attribute_type = "OBJECT"; at_.attribute_name = "white"; mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.004, .005, .012, 1); mx.inputs[7].default_value = (1, 1, 1, 1); L(at_.outputs["Fac"], mx.inputs[0]); L(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1); es = N("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = 1.6; L(at_.outputs["Fac"], es.inputs[0]); L(es.outputs[0], b.inputs["Emission Strength"]); MV["sh_white"] = mx.inputs[7]; MV["sh_em"] = es.inputs[1]; MV["sh_edge"] = e[0]
    al = N("ShaderNodeMath"); al.operation = "MULTIPLY"; L(rp.outputs[0], al.inputs[0]); ao = N("ShaderNodeMapRange"); ao.inputs[1].default_value = 0; ao.inputs[2].default_value = 1; ao.inputs[3].default_value = .97; ao.inputs[4].default_value = 1.0; L(at_.outputs["Fac"], ao.inputs[0]); L(ao.outputs[0], al.inputs[1]); L(al.outputs[0], b.inputs["Alpha"]); return m
def build_shadows(whos):
    F.CUR[0] = "shadows"; m = shadow_mat()
    for w in whos:
        pair = []
        for k in range(2): bpy.ops.mesh.primitive_circle_add(vertices=40, radius=1, fill_type="NGON", location=(0, 0, -50)); o = bpy.context.object; link(o); o.data.materials.append(m); o.visible_shadow = False; o["white"] = 0.0; pair.append(o)
        SH[w] = pair
    F.CUR[0] = None
def build_props():
    def col(n):
        F.CUR[0] = n; e = F.empty(n, (0, 0, -60)); link(e); X[n] = e; return e
    e = col("lunch"); lm = M("#4a5260", rough=.4, metal=.5); box((0, 0, .45), (1.3, .7, .9), lm, parent=e); box((0, 0, .98), (.5, .14, .16), M("#2a2d38"), parent=e); box((0, -.36, .55), (.3, .04, .2), M("#d8c060", rough=.3, metal=.7), parent=e, bevel=.01); box((0, 0, .92), (1.3, .7, .06), M("#3a4050", rough=.4, metal=.5), parent=e, bevel=.02)
    e = col("torch"); cyl((0, 0, 0), (0, 0, -.45), .2, .2, M("#2a2d38", metal=.5, rough=.4), 12, e); cyl((0, 0, -.45), (0, 0, -.75), .2, .3, M("#9a9fa8", metal=.6, rough=.3), 12, e); bpy.ops.mesh.primitive_cylinder_add(radius=.28, depth=.06, location=(0, 0, -.78)); o = bpy.context.object; link(o); o.parent = e; o.data.materials.append(M("#fff2c8", emit=6, fogon=False)); cyl((0, 0, 0), (0, 0, .9), .2, .18, M("#2a2d38", metal=.5, rough=.4), 12, e)
    X["torchlight"] = light("SPOT", (0, 0, -.8), 900, "#ffe6b0", .25, (0, 0, -3), spot=50); X["torchlight"].parent = e
    e = col("toaster"); tm = M("#c8ccd4", rough=.25, metal=.7, var=.04); box((0, 0, .45), (1.2, .8, .9), tm, parent=e, bevel=.08); [box((sx * .18, 0, .9), (.1, .62, .04), M("#1a1a1f"), parent=e, bevel=0) for sx in (-1, 1)]; box((-.62, 0, .45), (.06, .18, .3), M("#1a1a1f"), parent=e); box((.0, -.42, .3), (.5, .04, .14), M("#2a2d38"), parent=e)
    e = col("pizza"); bpy.ops.mesh.primitive_cylinder_add(radius=.95, depth=.1, vertices=32, location=(0, 0, .05)); o = bpy.context.object; link(o); o.parent = e; o.data.materials.append(M("#e8b65a", rough=.7)); bpy.ops.mesh.primitive_cylinder_add(radius=.8, depth=.04, vertices=32, location=(0, 0, .12)); o = bpy.context.object; link(o); o.parent = e; o.data.materials.append(M("#f2d87a", rough=.6))
    for a in np.linspace(0, 6.2, 7, endpoint=False): bpy.ops.mesh.primitive_cylinder_add(radius=.14, depth=.04, vertices=12, location=(math.cos(a) * .5, math.sin(a) * .5, .16)); o = bpy.context.object; link(o); o.parent = e; o.data.materials.append(M("#c0392b", rough=.5))
    e = col("phone"); pm = M("#e6e1d6", rough=.5); dk = M("#2a2d38", rough=.4); box((0, 0, .5), (.24, .2, 1.0), pm, parent=e, bevel=.08); blob((0, -.1, 1.02), (.3, .24, .2), pm, 1, e, .05, 1); blob((0, -.1, -.02), (.3, .24, .2), pm, 2, e, .05, 1); box((0, -.2, 1.02), (.16, .04, .12), dk, parent=e, bevel=.02); box((0, -.2, -.02), (.16, .04, .12), dk, parent=e, bevel=.02)  # a small cream handset: earpiece and mouthpiece
    e = col("sign"); box((0, 0, .6), (2.6, .08, 1.3), M("#c9a46a", var=.12), parent=e, bevel=.02); text("PRESIDENT", (0, -.05, .6), .38, M("#2a1a10"), (90, 0, 0)).parent = e; box((0, 0, -.5), (.12, .12, 1.2), M("#8a6a4a"), parent=e)
    e = col("boxes"); [box((0, 0, .55 + k * 1.15), (1.6, 1.25, 1.1), M(("#b98a56", "#a87a48")[k], var=.15), parent=e, bevel=.03) for k in range(2)]; [box((0, 0, 1.1 + k * 1.15), (1.62, .3, .06), M("#d8c8a0"), parent=e, bevel=0) for k in range(2)]
    e = col("mous"); box((0, 0, 0), (.56, .08, .14), M("#141216"), parent=e, bevel=.03)
    e = col("paper"); box((0, 0, 0), (1.7, .04, 1.3), M("#efe9d8", var=.03), parent=e, bevel=0); [box((0, -.03, .45 - k * .3), (1.3, .01, .07), M("#8a8a8a"), parent=e, bevel=0) for k in range(4)]; box((0, -.03, -.3), (.9, .01, .4), M("#b0b0b0"), parent=e, bevel=0)
    e = col("cup"); cyl((0, 0, 0), (0, 0, .5), .2, .24, M("#f2b430", rough=.4), 12, e)
    F.CUR[0] = "dogs"; X["dogs"] = []; r = random.Random(3)
    for i in range(11):
        c = ("#8a6a4a", "#f2e6c8", "#3a2a22", "#c08a56", "#d8d8d8", "#5a4030", "#e8c090", "#2a2a2a", "#b89a7a", "#9a6a3a", "#f0d8b0")[i]; m = M(c, var=.12); e = F.empty("dog", (0, 0, -60)); link(e); s = r.uniform(.8, 1.3)
        blob((0, 0, .55), (.5, .36, .34), m, i, e, .12, 2); blob((0, -.62, .78), (.3, .3, .3), m, i + 20, e, .1, 2); [box((sx * .18, -.78, 1.02), (.14, .1, .28), m, rot=(0, math.radians(sx * 25), 0), parent=e) for sx in (-1, 1)]; [box((sx * .2, sy, .18), (.14, .14, .36), m, parent=e) for sx in (-1, 1) for sy in (-.35, .35)]
        box((0, -.93, .72), (.1, .06, .08), M("#1a1a1f"), parent=e, bevel=.02); [box((sx * .1, -.9, .84), (.06, .04, .06), M("#1a1a1f"), parent=e, bevel=0) for sx in (-1, 1)]; cyl((0, .45, .62), (.1, .8, 1.0), .05, .03, m, 6, e); e.scale = (s,) * 3; X["dogs"].append(e)
    F.CUR[0] = None
def dogs(t, cx, cy, rot=0, n=11, spread=2.6):  # the pack swarming round a point, every dog bobbing and bouncing
    F.COL["dogs"].hide_render = False; r = random.Random(5)
    for i, e in enumerate(X["dogs"][:n]):
        a = r.uniform(0, 6.28) + t * (.25 + .1 * (i % 3)) * (1 if i % 2 else -1); q = spread * (.45 + .55 * r.random()); e.location = (cx + math.cos(a) * q, cy + math.sin(a) * q, max(0, .55 * abs(math.sin(t * (5 + i % 4) + i)) - .3)); e.rotation_euler = (0, 0, a + math.pi / 2 + .6 * math.sin(t * 3 + i) + (1 if i % 2 else 0) * math.pi + math.radians(rot) * 0)
    for e in X["dogs"][n:]: e.location = (0, 0, -60)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "onelie_shots.py")).read())
# ================================================================= build once, then render
SHOTS.sort(key=lambda s: s["t0"])
for i, s in enumerate(SHOTS): s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else END
if A.list: [print(f'{s["t0"]:7.2f} {s["t1"] - s["t0"]:5.2f} {s["name"]:14s} {s["set"]} {s["mood"]}') for s in SHOTS]; print(f"{len(SHOTS)} shots, END {END}, {round(END * A.fps)} frames at {A.fps} fps"); sys.exit()
want = [s for s in SHOTS if not A.shots or s["name"] in A.shots.split(",")]; jobs = []
for s in want:
    f0, f1 = round(s["t0"] * A.fps), round(s["t1"] * A.fps)
    for f in range(f0, f1) if not A.times else [round((s["t0"] + float(x) * (s["t1"] - s["t0"])) * A.fps) for x in A.times.split(",")]: jobs.append((s, f))
k, n = map(int, A.part.split("/")); jobs = [j for i, j in enumerate(jobs) if (i // 30) % n == k] if not A.times else jobs[k::n]; os.makedirs(A.out, exist_ok=True); path = lambda f: os.path.join(os.path.abspath(A.out), f"f_{f:05d}.jpg"); jobs = [j for j in jobs if not os.path.exists(path(j[1]))]
if not jobs: print("nothing to do"); sys.exit()
SETS = {"home": ("home", "road"), "walk": ("home", "road", "plant"), "plant": ("plant", "road"), "town": ("town", "closed"), "gp": ("gp",)}; PROPS = ("lunch", "torch", "toaster", "pizza", "phone", "sign", "boxes", "mous", "paper", "cup", "dogs", "closed")
T0 = time.time(); sc = F.init(); build_common(); sets = {c for j in jobs for c in SETS[j[0]["set"]]}; R["lamps"] = []
if {"home", "road"} & sets: build_home()
if "plant" in sets: build_plant()
if "town" in sets: build_town()
if "gp" in sets: build_gp()
build_props(); R["cord"] = F.String("cord", .03, 40, "#1c1f2a", 0); F.CUR[0] = None
bl = lambda *f: tuple(x for k in f for x in ((k, k + "+blink") if k in ("neutral", "smile", "worried", "sad", "determined", "happy") else (k,)))
FACES = {"ben": bl("neutral", "smile", "worried", "sad", "determined", "happy") + ("scared", "awe", "grin", "sly", "neutral+l", "neutral+r", "neutral+d", "worried+u", "worried+d", "worried+l", "smile+tear", "sad+tear", "smile+r", "smile+l", "smile+d", "strain"),
 "hank": bl("neutral", "smile", "sad", "worried", "happy") + ("smile+tear", "neutral+d", "neutral+l", "neutral+r", "smile+d", "sad+d", "worried+d", "determined"), "gramps": bl("neutral", "smile", "happy") + ("grin", "sly", "neutral+d", "worried", "smile+d", "neutral+u"),
 "junie": bl("neutral", "smile", "happy") + ("grin", "worried", "sad", "scared", "sly", "determined", "neutral+l", "neutral+r")}
HELP = dict(two=("ben", "hank"), porch2=("ben", "hank"), walk2=("ben", "hank"), nwalk=("ben", "hank"), gate2=("ben", "hank"), gate_look=("ben", "hank"), ben_cu=("ben",), dad_cu=("hank",), gpshot=("gramps",), kids=("milo", "kid2", "curly"))
def who(c): return {x for x in c.co_consts if x in cast.CAST} | {w for n in c.co_names for w in HELP.get(n, ())} | {w for k in c.co_consts if hasattr(k, "co_consts") for w in who(k)}
NEED = set().union(*(who(s["f"].__code__) for s in {id(j[0]): j[0] for j in jobs}.values()))
for w in cast.CAST:
    if w not in NEED: continue
    r = cast.make(sc, w, FACES.get(w, bl("neutral", "smile", "happy") + ("worried", "grin", "sad", "sly", "determined", "awe", "shout", "neutral+l", "neutral+r", "neutral+d", "neutral+u", "smile+d", "scared"))); R[w] = r
    for o in r.objs:
        o.visible_shadow = False  # the shadow blob IS the shadow
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material and not sl.material.get("fg") and sl.material.name != "void": sl.material["fg"] = 1; F.fogged(sl.material)
    for m in r.faces.values():
        if not m.get("fg"): m["fg"] = 1; F.fogged(m)
RIGS = [R[w] for w in cast.CAST if w in R]; build_shadows([w for w in cast.CAST if w in R])
for e in X["dogs"]:
    for o in e.children: o.visible_shadow = False
sc.render.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = A.samples; e.use_raytracing = False; e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 4; e.shadow_resolution_scale = .6 if A.scale < .5 else 1; e.use_fast_gi = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = int(1080 * A.scale); sc.render.resolution_y = int(1920 * A.scale); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; print(f"BUILT {time.time() - T0:.0f}s", flush=True)
for s, f in jobs:
    t = max(0, f / A.fps - s["t0"]); X["key"] = X["rimk"] = 1; X["side"] = -1; X["shlen"] = 1.0
    for n, c in F.COL.items(): c.hide_render = n in PROPS or (n in ("home", "road", "plant", "town", "gp") and n not in SETS[s["set"]])
    for q in RIGS: q.show(False)
    for pr in SH.values():
        for o in pr: o.hide_render = True
    for e_ in X["dogs"]: e_.location = (0, 0, -60)
    X["torchlight"].data.energy = 0; R["cord"].o.hide_render = True
    if "door" in X: X["door"].rotation_euler = (0, 0, 0)
    R["cam"].data.dof.aperture_fstop = .5
    if "cat" in R: R["cat"].location = (3.4, -1.3, 1.71); R["cat"].rotation_euler = (0, 0, math.radians(30))
    if "porch" in R: R["porch"].data.energy = 700 if MOOD[s["mood"]]["lamps"] else 0
    mood(s["mood"]); s["f"](t, s["t1"] - s["t0"]); rig(s["mood"], X["key"], X["rimk"], X["side"]); c = X["loc"]; X["stars"].location = (c.x, c.y, 0); X["moon"].location = V((c.x, c.y, 0)) + V(X.get("moonat", (-150, 560, 235))); X["moon"].scale = (34,) * 3; X.pop("moonat", None); X["moon"].hide_render = s["mood"] in ("day", "dusk")
    sc.render.filepath = path(f); a = time.time(); bpy.ops.render.render(write_still=True); print(f"{s['name']} {f} {time.time() - a:.2f}", flush=True)
