"""In This Town, the Cutter Stops at My Window Every Night. The whole film, in Blender.
python cutter.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--times 0.2,0.8]   (frames: DIR/f_00001.jpg, numbered on the film's own clock)"""
import argparse, math, random, os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector as V, noise
import film as F, cast
from film import M, box, cyl, blob, inst, light, aim, house, lamp, tree, cat, text, mesh, link, ez, back, keyed, walk, run, alive
ap = argparse.ArgumentParser(); [ap.add_argument("--" + k, default=d) for k, d in (("out", "out/cutter"), ("shots", ""), ("part", "0/1"), ("times", ""))]; ap.add_argument("--fps", type=int, default=60); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--samples", type=int, default=24); ap.add_argument("--list", action="store_true"); A = ap.parse_args()
SHOTS = []; END = 116.70
def shot(name, t0, set="street", mood="night"): return lambda f: SHOTS.append(dict(name=name, t0=t0, set=set, mood=mood, f=f)) or f
# ================================================================= helpers used by the shots
R = {}; X = {}; MV = {}
def act(who, x, y, rot, t, pose=None, face="neutral", z=0, scale=1, live=True, seed=None):
    r = R[who]; r.show(True); p = keyed(pose, t) if isinstance(pose, list) else (pose or {}); p = alive(p, t, (seed if seed is not None else len(who))) if live else p
    r.pose(p, t); r.place(x, y, rot, z, scale); k = face if isinstance(face, str) else [v for a, v in face if t >= a][-1]
    if "+" not in k and (t + len(who) * .37) % 2.6 > 2.49 and k + "+blink" in r.faces: k += "+blink"
    r.face(k)
    if hasattr(r, "coat"): r.coat.data.vertices.foreach_set("co", cast.coat_verts(t + 3, 1.0, math.sin(math.radians(p.get("lL", (0,))[0]))).ravel()); r.coat.data.update(); r.hood(True)
    return r
def cam(t, keys, tgt=None, shake=.012, linear=False, dof=None, roll=0):
    """keys: [(t, loc, target, lens)]"""
    f = (lambda k: max(0, min(1, k))) if linear else ez; c = R["cam"]; loc = V(keyed([(k[0], k[1]) for k in keys], t, f)); tg = V(tgt) if tgt is not None else V(keyed([(k[0], k[2]) for k in keys], t, f)); ln = keyed([(k[0], k[3]) for k in keys], t, f)
    j = lambda s: noise.noise((t * 1.4, s, 0)) * 2; loc += V((j(1), j(2), j(3))) * shake; tg += V((j(4), j(5), j(6))) * shake; aim(c, loc, tg); c.rotation_euler.rotate_axis("Z", math.radians(roll + j(7) * shake * 14)); c.data.lens = ln; c.data.dof.focus_distance = dof or (tg - loc).length; X["tg"] = tg; X["loc"] = loc
def scis(loc, rot=(0, 0, 0), op=0, s=1): F.COL["scissors"].hide_render = False; R["sc"].at(loc, rot, op, s)
def glow(k): MV["edge"].inputs["Emission Color"].default_value = (1, .12, .12, 1); MV["edge"].inputs["Emission Strength"].default_value = k
def carry(t, r, op=8, lift=.0, tilt=(0, 0, 0), s=1.0):  # the scissors stand upright in his right fist
    h = r.hand("R"); scis((h.x, h.y, h.z + lift), tilt, op, s); return h
def snip(t, period=.62, lo=3, hi=26): k = (t % period) / period; return lo + (hi - lo) * (ez(k / .55) if k < .55 else 1 - ez((k - .55) / .16))
def cutwalk(x, y0, v, t, rot=0, op=8, rate=1.15, y=None): r = act("cutter", x, y0 - v * t if y is None else y, rot, t, walk(t, rate, 20, 10, 2, .06, aR=(52, 8, 0), head=(4, 0, 0)), live=False); carry(t, r, op); return r
# ================================================================= moods: sky, sun, fog, key and rim that ride with the camera
MOOD = {"night": dict(hor="#3b4d92", top="#0a1130", amb=.85, sun=("#9db4ff", 1.5, (-.45, .55, -.7)), fog=("#33437f", 26, 150, .9), key=("#ffe9d2", 1.0), rim=("#7fa2ff", 1.7), stars=1, lamps=1),
 "woods": dict(hor="#31477a", top="#0a1230", amb=.8, sun=("#a9c0ff", 1.9, (.5, .45, -.72)), fog=("#2f4a78", 13, 62, .97), key=("#e6ecff", .95), rim=("#8fb4ff", 2.1), stars=1, lamps=0),
 "red": dict(hor="#5a3264", top="#160a2c", amb=.7, sun=("#c39cff", 1.4, (.5, .45, -.72)), fog=("#4c2c5c", 13, 62, .96), key=("#ffe2dc", .95), rim=("#ff5a5a", 2.4), stars=1, lamps=0),
 "dusk": dict(hor="#ffb27e", top="#4a63b8", amb=.95, sun=("#ffb070", 3.2, (-.55, .62, -.42)), fog=("#eaa58c", 34, 190, .85), key=("#fff0e0", .8), rim=("#ffb070", 1.6), stars=0, lamps=1),
 "morn": dict(hor="#ffe3bd", top="#7db4ea", amb=1.0, sun=("#ffe0b0", 3.0, (.5, .45, -.6)), fog=("#f0dcc0", 18, 90, .85), key=("#fff4e6", .7), rim=("#ffe0a8", 1.5), stars=0, lamps=0)}
MOOD["back"] = dict(MOOD["night"], hor="#7a5a9c", top="#241a4a", fog=("#6a4f92", 24, 140, .9), key=("#ffe6cc", 1.1), rim=("#ffb27a", 1.7))
def mood(m):
    d = MOOD[m]; F.fog(*d["fog"]); w = MV["world"]; w["hor"].color = cast.lin(d["hor"]); w["mid"].color = tuple((a + b) / 2 for a, b in zip(cast.lin(d["hor"]), cast.lin(d["top"]))); w["top"].color = cast.lin(d["top"]); MV["amb"].default_value = d["amb"]
    s = R["sun"]; s.data.color = cast.lin(d["sun"][0])[:3]; s.data.energy = d["sun"][1]; s.rotation_euler = V(d["sun"][2]).to_track_quat("-Z", "Y").to_euler(); F.COL["stars"].hide_render = not d["stars"]
    for l in R["lamps"]: l.hide_render = not d["lamps"]
def rig(m, key=1, rim=1, side=-1):  # soft key up beside the camera, coloured rim behind the subject; sized by distance
    d = MOOD[m]; t, c = X["tg"], X["loc"]; v = (c - t); L = max(3.2, min(v.length, 13)); v.z = 0; v = v.normalized() if v.length > .01 else V((0, -1, 0)); s = V((-v.y, v.x, 0)) * side
    for o, pos, col, e, k in ((R["key"], t + v * L * .85 + s * L * .55 + V((0, 0, L * .55)), d["key"], key, 21), (R["rim"], t - v * L * .75 - s * L * .5 + V((0, 0, L * .7)), d["rim"], rim, 26)): aim(o, pos, t); o.data.color = cast.lin(col[0])[:3]; o.data.energy = col[1] * e * k * L ** 2 / 4; o.data.size = L * .42
# ================================================================= the places
HX = 9.0  # house fronts sit at x = +-9; the road runs along y
def build_street():
    F.CUR[0] = "street"; random.seed(5); G = M("#3d6a48", var=.3, scale=.5); mesh([(-150, -120, 0), (150, -120, 0), (150, 190, 0), (-150, 190, 0)], [(0, 1, 2, 3)], G, loc=(0, 0, -.04)); box((0, 30, 0), (9.6, 300, .06), M("#474b5e", var=.14, scale=.8), bevel=0)
    for s in (-1, 1):
        box((s * 6.1, 30, .1), (2.6, 300, .24), M("#9c98a4", var=.1), bevel=0); box((s * 4.85, 30, .12), (.24, 300, .3), M("#c4c0c8", var=.06), bevel=0)
        for i in range(70): box((s * 6.1, -60 + i * 2.6, .225), (2.6, .06, .01), M("#77737f"), bevel=0)
    for i in range(44): box((0, -60 + i * 4.4, .04), (.26, 2.0, .02), M("#e8d9a0", rough=.7), bevel=0)
    # hero house (right side, y 0): a big bedroom window upstairs. Its front faces the road.
    house(HX + 5, 0, -90, "#6f8fb8", "#3b3f63", w=13, d=10, h=13.6, opens=[(-4.1, 7.7, 1.1, 12.5, 1), (3, 8.6, 5, 11.6, 1)], seed=3, door=True, door_c="#a8483a", number="9")
    rm = F.empty("room", (HX + 5, 0, 0)); link(rm); rm.rotation_euler = (0, 0, math.radians(-90)); wp, wd = M("#d9a66a", var=.08), M("#8a5a3a", var=.18)
    box((-1.5, .1, 5.85), (12.2, 9.4, .3), wd, parent=rm); box((-1.5, 2.2, 9.7), (12, .2, 7.6), wp, parent=rm); box((-1.5, -.4, 13.4), (12, 9, .2), M("#e8d8bc"), parent=rm); box((-1.4, 2.0, 10.9), (4.6, .5, .18), wd, parent=rm); box((-1.0, 2.05, 8.6), (.12, .12, 5), wd, parent=rm)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.42, location=(.2, 1.9, 11.5)); o = bpy.context.object; link(o); o.parent = rm; o.scale = (.8, .8, 1.05); o.data.materials.append(M("#f2b430", rough=.25, metal=.6)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))  # the golden egg
    for i, c in enumerate(("#b8433c", "#3c7a8a", "#e0c060", "#5a4a8a", "#4c8a58")): box((-3.3 + i * .34, 1.95, 11.45), (.26, .4, .9 + .12 * (i % 3)), M(c), parent=rm)
    box((-4.6, 1.6, 9.3), (1.6, .1, 2.0), M("#f0ead8"), parent=rm); X["cal"] = [box((-5.15 + .36 * (k % 4), 1.52, 9.85 - .42 * (k // 4)), (.24, .04, .26), M("#c23a34"), parent=rm, bevel=0) for k in range(15)]
    lp = light("POINT", (HX + 1.8, 0.6, 12.4), 420, "#ffc27a", .5); R["room"] = lp
    # grandpa's house, one house with two windows
    house(-HX - 5, 0, 90, "#c98f6a", "#5a3a34", w=15, d=10, h=8.6, opens=[(-6.7, 1.9, -1.9, 6.7, 1), (1.9, 1.9, 6.7, 6.7, 1)], door=True, seed=2, door_c="#3a6a5c")
    r2 = F.empty("room2", (-HX - 5, 0, 0)); link(r2); r2.rotation_euler = (0, 0, math.radians(90)); box((0, 1.0, 4.2), (14.4, .2, 8.4), M("#8fae9a", var=.08), parent=r2); box((0, -1.5, .1), (14.4, 7, .2), wd, parent=r2); box((0, -1.6, 4.2), (.3, 5.4, 8.4), M("#8fae9a", var=.08), parent=r2)
    for yy in (-4.3, 4.3): R.setdefault("inlight", []).append(light("POINT", (-HX - 1.8, yy, 7.4), 260, "#ffcf8f", .5)); box(((1 if yy > 0 else -1) * 4.3, .8, 5.0), (1.3, .1, 1.0), M("#6a4a38"), parent=r2); box(((1 if yy > 0 else -1) * 4.3, .74, 5.0), (1.05, .04, .76), M("#e6d9b8" if yy > 0 else "#9ac0c8"), parent=r2)
    # town hall with the door the mayor cannot get through
    house(-HX - 6, -30, 90, "#d8d2c4", "#40506e", w=18, d=12, h=11, door="open", opens=[(-7.4, 2, -4.4, 7, 1), (4.4, 2, 7.4, 7, 1)], seed=8, trim="#f3efe6"); th = F.empty("hall", (-HX - 6, -30, 0)); link(th); th.rotation_euler = (0, 0, math.radians(90)); box((0, 0, 5.4), (17, .2, 10.6), M("#5c6c94"), parent=th); box((0, -3.2, .1), (17, 6.4, .2), M("#6f5a4c"), parent=th)
    for sx in (-3.1, 3.1): cyl((sx, -8.0, 0), (sx, -8.0, 9.4), .5, .42, M("#f0ebe0", var=.05), 20, th); box((sx, -8.0, .3), (1.5, 1.5, .6), M("#f0ebe0"), parent=th)
    box((0, -7.4, 9.7), (9, 3.4, .8), M("#f0ebe0", var=.05), parent=th); text("TOWN HALL", (0, -9.16, 9.7), .72, M("#30406a"), (90, 0, 0)).parent = th; light("POINT", (-HX - 4.4, -30, 8.6), 300, "#ffd49a", .6)
    cols = [("#8a9c74", "#4a3a44"), ("#b97a7a", "#3c4460"), ("#d8c08a", "#6a4038"), ("#7a86b4", "#38304e"), ("#9ab0a8", "#4c3c38"), ("#c29a6a", "#3a4a5c")]
    for k, y in enumerate((-17, 17, 34, 52, 70)):
        for s in (-1, 1):
            if (s, y) in ((-1, -17),): continue
            a, b = cols[(k * 2 + (s > 0)) % 6]; house(s * (HX + 5.2 + (k % 2)), y, -90 * s, a, b, w=11 + k % 3, d=9, h=8.8 + (k * 3 + s) % 4 * .8, seed=20 + k * 2 + s, door_c=("#7a2f2a", "#2f5a6a", "#6a4a8a", "#3a6a4a")[(k + s) % 4])
    house(HX + 6, -34, -90, "#a8b48a", "#44384e", seed=61); house(HX + 6, -52, -90, "#c08a78", "#3a4460", seed=62); house(-HX - 6, -52, 90, "#8a9cc0", "#4a3438", seed=63)
    R["lamps"] = [lamp(5.6, -8, 180), lamp(-5.6, 9, 0), lamp(5.6, 25, 180), lamp(-5.6, 42, 0), lamp(-5.6, -20, 0), lamp(5.6, 60, 180)]
    for i, (x, y) in enumerate([(7.6, 9.5), (-7.7, -10.5), (7.8, 26), (-7.8, 25.5), (7.8, 43), (-7.8, 60), (7.7, -23), (-7.8, -42), (20, 9), (-22, 10), (23, 26), (-24, 44)]): tree(x, y, random.uniform(.9, 1.25), random.choice(("#2f5f49", "#3a6a4a", "#29524a")), i, 4.6)
    for s, y0, y1 in ((1, 8.5, 12.5), (-1, 9, 13), (1, -13, -8.5), (-1, 21, 25)):
        y = y0
        while y < y1: box((s * 7.6, y, .95), (.12, .34, 1.7), M("#ece7dc")); y += .52
        box((s * 7.68, (y0 + y1) / 2, 1.25), (.1, y1 - y0, .16), M("#dcd6ca")); box((s * 7.68, (y0 + y1) / 2, .6), (.1, y1 - y0, .16), M("#dcd6ca"))
    cat(7.6, 10.4, 1.78, -70)
    mb = F.empty("mail", (7.3, -4.8, 0)); link(mb); mb.rotation_euler = (0, 0, math.radians(-90)); X["mail"] = mb; box((0, 0, 1.35), (.24, .24, 2.7), M("#6a4a34"), parent=mb); bx = M("#3f6fb0", rough=.45); [box(p, s, bx, parent=mb) for p, s in (((0, 0, 2.75), (1.1, 1.7, .1)), ((-.52, 0, 3.2), (.08, 1.7, .9)), ((.52, 0, 3.2), (.08, 1.7, .9)), ((0, 0, 3.65), (1.1, 1.7, .1)), ((0, .82, 3.2), (1.1, .08, .9)))]; box((.62, .2, 3.6), (.06, .14, .7), M("#d8483a"), parent=mb); box((0, 0, 3.2), (1.0, 1.55, .84), M("#10131c"), parent=mb, bevel=0).location.y = .3
    # clock tower at the end of the street
    tw = M("#8a7a86", kind="brick"); tr = M("#d9d2c6", var=.05); box((0, 92, 17), (11, 11, 34), tw, bevel=0); box((0, 92, 34.4), (12.6, 12.6, .9), tr); box((0, 92, 38.5), (9.4, 9.4, 1), tr); [box((sx * 4, 92 + sy * 4, 36.6), (1.2, 1.2, 3.8), tr) for sx in (-1, 1) for sy in (-1, 1)]; mesh([(-6, 86, 39), (6, 86, 39), (6, 98, 39), (-6, 98, 39), (0, 92, 50)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], M("#3a3f63", kind="tiles"))
    bpy.ops.mesh.primitive_cylinder_add(radius=4.3, depth=.5, vertices=64, location=(0, 86.4, 27), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.data.materials.append(tr); bpy.ops.mesh.primitive_cylinder_add(radius=3.8, depth=.6, vertices=64, location=(0, 86.3, 27), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; link(o); o.data.materials.append(M("#ffe7b0", emit=1.25, fogon=False)); ik = M("#1b1822", fogon=False)
    for h in range(12): a = h * math.pi / 6; box((math.sin(a) * 3.2, 85.93, 27 + math.cos(a) * 3.2), (.24, .1, .8 if h % 3 == 0 else .5), ik, (0, a, 0), 0)
    X["hands"] = []
    for L, w in ((2.0, .34), (2.95, .22)): e = F.empty("hand", (0, 85.85, 27)); link(e); X["hands"].append(e); box((0, 0, L / 2 - .25), (w, .1, L), ik, parent=e, bevel=.02)
    bl = F.empty("bell", (0, 92, 37.8)); link(bl); X["bell"] = bl; cyl((0, 0, -.3), (0, 0, -2.5), .8, 1.6, M("#d8a24a", rough=.3, metal=.8), 28, bl); F.CUR[0] = "van"; vp = F.empty("van", (0, 0, 0)); link(vp); X["van"] = vp; vw, dk = M("#e8e4da", rough=.5, var=.04), M("#16181f")
    [box(p, s, m, parent=vp) for p, s, m in (((0, 2.0, 2.75), (4.0, 6.4, .2), vw), ((-1.95, 2, 3.6), (.16, 6.4, 5), vw), ((1.95, 2, 3.6), (.16, 6.4, 5), vw), ((0, 2, 6.1), (4.05, 6.4, .2), vw), ((0, 5.1, 3.6), (4, .16, 5), vw), ((0, 2, 1.2), (4.0, 6.4, .3), dk), ((0, 6.7, 2.5), (3.8, 3, 3), M("#c8503c", rough=.4)), ((0, 6.6, 4.4), (3.5, 2.2, 1.4), M("#3a4a6a", rough=.2)), ((-1.6, -1.3, 1.6), (.4, .1, .3), M("#ff4030", emit=3)), ((1.6, -1.3, 1.6), (.4, .1, .3), M("#ff4030", emit=3)), ((-1.2, 3.9, 2.1), (1.2, 1.4, 1.5), M("#b98a56")), ((1.0, 4.0, 2.4), (1.4, 1.2, 2.1), M("#a87a48")), ((-1.1, 3.9, 3.4), (1, 1, 1), M("#c49a66")))]
    for sx in (-1.8, 1.8):
        for y in (.4, 6.4): bpy.ops.mesh.primitive_cylinder_add(radius=.8, depth=.6, location=(sx, y, .8), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; link(o); o.parent = vp; o.data.materials.append(dk)
SX = 300; WX = 600
def build_school():
    F.CUR[0] = "school"; mesh([(SX - 90, -60, 0), (SX + 90, -60, 0), (SX + 90, 90, 0), (SX - 90, 90, 0)], [(0, 1, 2, 3)], M("#3d6a48", var=.3, scale=.5)); box((SX, 0, .05), (160, 7, .1), M("#8f8b98", var=.1), bevel=0); b = M("#a8584a", kind="brick"); box((SX, 22, 7), (46, 12, 14), b, bevel=0); box((SX, 15.6, 8), (12, 2, 16), b, bevel=0); box((SX, 15.5, 16.3), (13, 3, .7), M("#e6dfd2")); box((SX, 22, 14.2), (47, 13, .6), M("#e6dfd2")); text("SCHOOL", (SX, 14.5, 12.6), 1.9, M("#fff2d0", emit=.7)); box((SX, 14.5, 3), (4.6, .3, 6), M("#3c5a7a", rough=.4)); box((SX, 13.2, .3), (7, 3, .6), M("#c4beb4"))
    r = random.Random(3)
    for i in range(6):
        for z in (4, 10): x = SX + (-20 + i * 4.4 if i < 3 else 7.4 + (i - 3) * 4.4 + 3.4); frame = F.frame(x - 1.3, z - 1.5, x + 1.3, z + 1.5, M("#e6dfd2", var=.05), None, 16); box((x, 15.96, z), (2.6, .1, 3), M("#ffcf7a", emit=1.2) if r.random() < .25 else M("#2a3658", rough=.2), bevel=0)
    for i, (x, y) in enumerate([(-26, 8), (-13, 10), (13, 9), (25, 7), (34, 11), (-36, 12)]): tree(SX + x, y, 1.2, "#2f5f49", 40 + i)
    for i in range(60): box((SX - 40 + i * 1.35, 4.6, 1.2), (.12, .12, 2.4), M("#2a2d38", metal=.4, rough=.5), bevel=0)
    box((SX, 4.6, 2.2), (82, .1, .12), M("#2a2d38", metal=.4, rough=.5), bevel=0)
def gh(x, y): return .5 * noise.noise((x * .09, y * .09, 1)) + .16 * noise.noise((x * .4, y * .4, 2)) if abs(x) > 2.6 else .1 * noise.noise((x * .4, y * .4, 2)) + .5 * noise.noise((x * .09, y * .09, 1)) * max(0, (abs(x) - 1) / 1.6)
def build_woods():
    F.CUR[0] = "woods"; N = 110; S = 1.3; vs = [(WX + (i - N / 2) * S, (j - N / 2) * S, gh((i - N / 2) * S, (j - N / 2) * S)) for j in range(N + 1) for i in range(N + 1)]; mesh(vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)], M("#4a4a3a", var=.4, scale=.7, col2="#3f6a46"), True)
    r = random.Random(11); B = M("#5b4638", kind="bark", var=.2); lf = [M(c, var=.35, scale=2) for c in ("#2d5c4a", "#376a4c", "#2a5058")]; T = []
    for k in range(5): T.append([cyl((0, 0, -1), (r.uniform(-1, 1), r.uniform(-1, 1), 17), .72, .42, B, 14, None, 1.1, 9, k)] + [cyl((0, 0, z), (math.cos(a) * 3, math.sin(a) * 3, z + 1.8), .2, .05, B, 7, None, .5, 3, k + z) for z, a in ((6.5, r.uniform(0, 6)), (9, r.uniform(0, 6)), (11, r.uniform(0, 6)))] + [blob((math.cos(a) * 2.6, math.sin(a) * 2.6, 14 + r.uniform(0, 3)), r.uniform(2.4, 3.3), lf[k % 3], k * 5 + int(a), None, .3, 3) for a in (0, 1.6, 3.2, 4.8)])
    for t in T:
        for o in t: o.location.z += -200
    spots = [(0, 5.2)]
    for _ in range(4000):
        x, y = r.uniform(-52, 52), r.uniform(-50, 55)
        if abs(x) < 3.4 + (abs(y) > 25) * 0 or (abs(x) < 8.5 and -12 < y < 7) or any((x - a) ** 2 + (y - b) ** 2 < 17 for a, b in spots): continue
        spots.append((x, y))
        if len(spots) > 135: break
    for x, y in spots:
        t = r.choice(T); a = r.uniform(0, 6.28); s = r.uniform(.85, 1.35) if (x, y) != (0, 5.2) else 1.15; c, q = math.cos(a), math.sin(a)
        for o in t: L = o.location.copy(); L.z += 200; inst(o, (WX + x + (L.x * c - L.y * q) * s, y + (L.x * q + L.y * c) * s, L.z * s + gh(x, y) - .1), a, s)
    vs, fs = [], []; gm = M("#4c7d50", var=.4, scale=3)
    for i in range(9): a = r.uniform(0, 6.28); q = r.uniform(0, .3); x, y = math.cos(a) * q, math.sin(a) * q; b = len(vs); h = r.uniform(.4, .9); vs += [(x - .05, y, 0), (x + .05, y, 0), (x + math.cos(a) * .3, y + math.sin(a) * .3, h)]; fs.append((b, b + 1, b + 2))
    g = mesh(vs, fs, gm, loc=(WX, 0, -90)); fern = blob((WX, 0, -90), (.9, .9, .6), lf[1], 77, None, .5, 2); rk = blob((WX, 0, -90), (.7, .55, .45), M("#6d7486", var=.2), 31, None, .4, 2); mu = [cyl((WX, 0, -90), (WX, 0, -89.7), .06, .05, M("#e8e0d0"))]
    for i in range(1100):
        x, y = r.uniform(-24, 24), r.uniform(-24, 30)
        if abs(x) < 1.5 and r.random() < .8: continue
        o = g if i < 860 else fern if i < 1030 else rk
        if o is not g and abs(x) < 3: continue
        inst(o, (WX + x, y, gh(x, y) + .02), r.uniform(0, 6), r.uniform(.6, 1.3))
    lv = [mesh([(-.16, 0, .0), (0, -.09, .03), (.18, 0, .0), (0, .09, .03)], [(0, 1, 2, 3)], M(c, var=.2), loc=(WX, 0, -90)) for c in ("#a8683a", "#c08a3c", "#7c4a34")]
    for i in range(700): x, y = r.uniform(-9, 9), r.uniform(-14, 12); inst(lv[i % 3], (WX + x, y, gh(x, y) + .04), r.uniform(0, 6), r.uniform(.7, 1.5))
    cat(WX + 4.4, 3.0, gh(4.4, 3) - .02, 20); F.CUR[0] = "dig"; dt = M("#4a3526", var=.35, scale=3)
    for i in range(26): a = i / 26 * 6.283; blob((WX + math.cos(a) * 1.5, -2 + math.sin(a) * 2.9, .12), (.55, .5, .3), dt, i, None, .5, 2)
    box((WX, -2, .06), (2.4, 5.0, .1), M("#241812", var=.3, scale=3)); sh = M("#120b08")
    for k in (1, -1): F.box((WX + k * .22, -.8, .125), (.34, 3.2, .02), sh, -k * 7, 0); bpy.ops.mesh.primitive_torus_add(major_radius=.42, minor_radius=.1, location=(WX + k * .5, -3.6, .11)); o = bpy.context.object; link(o); o.scale.z = .15; o.data.materials.append(sh)
    F.CUR[0] = "shovel"; e = F.empty("shovel", (0, 0, 0)); link(e); X["shovel"] = e; cyl((0, 0, -1.4), (0, 0, 2.2), .09, .09, M("#9a6a3c"), parent=e); box((0, 0, -2.0), (.8, .1, 1.3), M("#9aa3b5", metal=.6, rough=.35), parent=e); box((0, 0, 2.3), (.7, .16, .16), M("#9a6a3c"), parent=e)
def build_common():
    F.CUR[0] = "stars"; r = random.Random(1); vs, fs = [], []
    for i in range(420):
        a, e = r.uniform(0, 6.28), r.uniform(.06, 1.4); c = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 700; s = c.orthogonal().normalized(); u = s.cross(c.normalized()); q = r.uniform(.5, 1.5); b = len(vs); vs += [c + s * q, c + u * q, c - s * q, c - u * q]; fs.append((b, b + 1, b + 2, b + 3))
    X["stars"] = mesh(vs, fs, M("#e8eeff", emit=1.6, fogon=False)); bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24); o = bpy.context.object; link(o); o.data.materials.append(M("#fff3d2", emit=1.25, fogon=False)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); X["moon"] = o; F.CUR[0] = None
    sc = F.sc; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); rp = t.nodes.new("ShaderNodeValToRGB"); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[1].position = .62; m = e.new(.22); MV["world"] = dict(hor=e[0], mid=e[1], top=e[2]); MV["amb"] = bg.inputs[1]
    R["sun"] = light("SUN", (0, 0, 50), 2, "#ffffff"); R["sun"].data.angle = .05; R["key"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3); R["rim"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; c.clip_start = float(os.environ.get("CLIP", .05)); c.clip_end = 1500; c.dof.use_dof = True; c.dof.aperture_fstop = .5; R["cam"] = o
def build_dust():
    F.CUR[0] = "dust"; n = 1500; vs, fs = [], []
    for i in range(n): b = len(vs); vs += [(0, 0, 0)] * 4; fs += [(b, b + 1, b + 2), (b, b + 3, b + 1), (b + 1, b + 3, b + 2), (b, b + 2, b + 3)]
    X["dust"] = mesh(vs, fs, M("#1d1b27", emit=0, rough=.9, fogon=False)); r = np.random.default_rng(4); c = cast.coat_verts(0); X["dseed"] = (np.concatenate([c[r.integers(0, len(c), n - 700)], np.stack([r.uniform(-2, 2, 700), r.uniform(-.55, .55, 700), r.uniform(2, 5.4, 700)], 1)]), r.normal(size=(n, 3)), r.uniform(.03, .1, n), r.uniform(0, 1, n))
def dust(t, x, y, rot=0):  # k: seconds after the coat bursts
    F.COL["dust"].hide_render = False; p, v, s, d = X["dseed"]; k = np.clip(t - d * .25, 0, 9)[:, None]; c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = p + v * .5 * (1 - np.exp(-3 * k)) + np.array([1.6, .3, 1.5]) * k ** 1.5; P = np.stack([P[:, 0] * c - P[:, 1] * q + x, P[:, 0] * q + P[:, 1] * c + y, P[:, 2]], 1); sz = (s * np.clip(1.25 - k[:, 0], 0, 1))[:, None]; w = np.stack([np.cos(t * 5 + d * 40), np.sin(t * 4 + d * 60), np.sin(t * 6 + d * 20)], 1)
    T = np.stack([P + sz * w, P - sz * w[:, [1, 0, 2]], P + sz * w[:, [2, 0, 1]], P - sz * w[:, [2, 1, 0]]], 1).reshape(-1, 3).astype(np.float32); X["dust"].data.vertices.foreach_set("co", T.ravel()); X["dust"].data.update()
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cutter_shots.py")).read())
# ================================================================= build once, then render
SHOTS.sort(key=lambda s: s["t0"])
for i, s in enumerate(SHOTS): s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else END
if A.list: [print(f'{s["t0"]:7.2f} {s["t1"] - s["t0"]:5.2f} {s["name"]:14s} {s["set"]} {s["mood"]}') for s in SHOTS]; sys.exit()
want = [s for s in SHOTS if not A.shots or s["name"] in A.shots.split(",")]; jobs = []
for s in want:
    f0, f1 = round(s["t0"] * A.fps), round(s["t1"] * A.fps)
    for f in range(f0, f1) if not A.times else [round((s["t0"] + float(x) * (s["t1"] - s["t0"])) * A.fps) for x in A.times.split(",")]: jobs.append((s, f))
k, n = map(int, A.part.split("/")); jobs = [j for i, j in enumerate(jobs) if (i // 30) % n == k] if not A.times else jobs[k::n]; os.makedirs(A.out, exist_ok=True); path = lambda f: os.path.join(os.path.abspath(A.out), f"f_{f:05d}.jpg"); jobs = [j for j in jobs if not os.path.exists(path(j[1]))]
if not jobs: print("nothing to do"); sys.exit()
T0 = time.time(); sc = F.init(); build_common(); sets = {j[0]["set"] for j in jobs}; F.COL.setdefault("x", None); F.COL.pop("x")
R["lamps"] = []; R["scis"] = None
if "street" in sets: build_street()
if "school" in sets: build_school()
if "woods" in sets: build_woods()
build_dust(); R["sc"] = F.Scissors(); MV["edge"] = R["sc"].edge.node_tree.nodes["Principled BSDF"]; R["str"] = F.String(); R["str2"] = F.String("string2"); R["str3"] = F.String("string3")
F.CUR[0] = "many"; X["many"] = []; r = random.Random(2)
if "street" in sets:
    for i in range(90):
        ms = F.String(f"m{i}", .015, 20, es=2.0); c0 = F.COL.pop(f"m{i}"); F.CUR[0] = "many"; link(ms.o); F.sc.collection.children.unlink(c0); X["many"].append((ms, r.uniform(0, 6.283), r.uniform(-.25, .9), r.uniform(12, 30), r.random()))
F.CUR[0] = None; bl = lambda *f: tuple(x for k in f for x in ((k, k + "+blink") if k in ("neutral", "smile", "worried", "sad", "determined") else (k,)))
FACES = {"finn": bl("neutral", "smile", "worried", "sad", "determined", "happy", "scared", "awe", "shout", "grin", "neutral+l", "neutral+r", "worried+l", "worried+r", "smile+tear", "strain", "neutral+d", "sly", "smile+r", "smile+l"), "sam": bl("neutral", "smile", "happy", "scared", "sad", "worried", "grin", "smile+l", "smile+r", "worried+u", "smile+tear"), "cutter": bl("neutral", "sad", "smile", "worried", "cry", "smile+tear")}
HELP = dict(two=("finn", "sam"), olds=("grandpa", "grandpal"), cutwalk=("cutter",), cutstand=("cutter",), fight=("finn", "cutter"), chase=("finn", "cutter"), inwin=("finn",), home=("finn", "sam"))
def who(c): return {x for x in c.co_consts if x in cast.CAST} | {w for n in c.co_names for w in HELP.get(n, ())} | {w for k in c.co_consts if hasattr(k, "co_consts") for w in who(k)}
NEED = set().union(*(who(s["f"].__code__) for s in {id(j[0]): j[0] for j in jobs}.values()))
for w in cast.CAST:
    if w not in NEED: continue
    r = cast.make(sc, w, FACES.get(w, bl("neutral", "smile") + ("happy", "worried", "worried+blink", "strain", "grin", "sad", "sad+blink", "neutral+l", "neutral+r"))); R[w] = r
    for o in r.objs:
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material and not sl.material.get("fg") and sl.material.name != "void": sl.material["fg"] = 1; F.fogged(sl.material)
    for m in r.faces.values():
        if not m.get("fg"): m["fg"] = 1; F.fogged(m)
RIGS = [R[w] for w in cast.CAST if w in R]
sc.render.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = A.samples; e.use_raytracing = False; e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 4; e.shadow_resolution_scale = .6 if A.scale < .5 else 1; e.use_fast_gi = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = int(1080 * A.scale); sc.render.resolution_y = int(1920 * A.scale); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; print(f"BUILT {time.time() - T0:.0f}s", flush=True)
for s, f in jobs:
    t = max(0, f / A.fps - s["t0"]); X["key"] = X["rimk"] = 1; X["side"] = -1
    for n, c in F.COL.items(): c.hide_render = n in ("many",) and s["set"] != "street" or n in ("street", "school", "woods") and n != s["set"] or n in ("scissors", "dust", "van", "many", "dig", "shovel", "string", "string2", "string3")
    for q in RIGS: q.show(False)
    mood(s["mood"]); glow(0); [setattr(h, "rotation_euler", (0, a, 0)) for h, a in zip(X.get("hands", []), (3.44, 3.4) if s["mood"] == "dusk" else (4.28, 1.05) if s["mood"] == "morn" else (.13, 1.55) if s["t0"] > 106 else (-.02, -.26))]
    s["f"](t, s["t1"] - s["t0"]); rig(s["mood"], X["key"], X["rimk"], X["side"]); c = X["loc"]; X["stars"].location = (c.x, c.y, 0); X["moon"].location = V((c.x, c.y, 0)) + V(X.get("moonat", (-150, 560, 235))); X["moon"].scale = (34,) * 3; X.pop("moonat", None); X["moon"].hide_render = s["mood"] in ("dusk", "morn")
    sc.render.filepath = path(f); a = time.time(); bpy.ops.render.render(write_still=True); print(f"{s['name']} {f} {time.time() - a:.2f}", flush=True)
