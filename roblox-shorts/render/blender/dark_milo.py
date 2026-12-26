"""The dark opening of Ranked Villain: Milo as the number one villain.
still:  dark_milo.py OUT.jpg W SAMPLES [full|close]
film:   dark_milo.py OUTDIR W SAMPLES film FPS k/n   (frames f_NNNNN.jpg; existing frames are skipped)"""
import sys, math, random
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw
out, W, SMP, view, ARGS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), (sys.argv[4:] or ["full"])[0], sys.argv[5:]; sys.argv = sys.argv[:1]
import cast, powers, villain_world as VW
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; print("torso", 1)
D = (34, 31, 54); D2 = (62, 54, 98); P = (168, 84, 255); P2 = (226, 178, 255)
def armor(im, part, side):  # flat black plates with glowing seams (no scratch lines)
    w, h = im.size; d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h), fill=D)
    if part == "torso":
        d.polygon([(0, 0), (w, 0), (w, .3 * h), (.5 * w, .48 * h), (0, .3 * h)], fill=D2); d.rectangle((0, .8 * h, w, .9 * h), fill=(14, 13, 22))
        if side == "f":
            for m in (-1, 1): d.line([(.5 * w, .48 * h), (.5 * w + m * .5 * w, .3 * h)], fill=P, width=int(.022 * w))
            d.polygon([(.5 * w, .34 * h), (.6 * w, .48 * h), (.5 * w, .64 * h), (.4 * w, .48 * h)], fill=P); d.polygon([(.5 * w, .4 * h), (.55 * w, .48 * h), (.5 * w, .57 * h), (.45 * w, .48 * h)], fill=P2); d.rectangle((.42 * w, .79 * h, .58 * w, .91 * h), fill=P)
    elif part == "arm": d.rectangle((0, 0, w, .2 * h), fill=D2); d.rectangle((0, .56 * h, w, h), fill=(14, 13, 22)); d.rectangle((0, .54 * h, w, .585 * h), fill=P)
    else: d.rectangle((0, .55 * h, w, h), fill=(14, 13, 22)); d.rectangle((0, .53 * h, w, .575 * h), fill=P)
    return im
armor.__name__ = "darkmilo"
cast.CAST["dm"] = dict(cast.CAST["vmilo"], cloth="#18162a", cloth2="#120f20", legs="#141220", glow="#a854ff", glow2="#e2b2ff", hair=tuple(cast.CAST["vmilo"]["hair"][:3]) + ("#a24cff",)); cast.CAST["dm"].pop("lace", None)
r = cast.make(sc, "dm", ("neutral",)); VW.repaint(r, armor, "darkmilo"); B = (0, 0, 2)
CP = cast.empty("capep", (0, .5, 2.0), r.body); [cast.hang(o, CP, (0, .5, 4.0)) for o in VW.cape_mesh("#2a1250", 1.0, 4.4, 1.7, "dcape", collar="#6a1fd0")]
black = cast.mat("plate", "#3a3364", rough=.3, metal=.25, glow=.08); vio = powers.mat("#a24cff", 5.0); pale = powers.mat("#f0d4ff", 7.0)
for o in r.objs:
    if o.type == "MESH" and o.name.split(".")[0] in ("arm", "torso", "hood"):
        for i in range(4 if o.name[0] != "h" else 0, len(o.material_slots)): o.material_slots[i].material = black
for sx, e in ((1, r.aL), (-1, r.aR)):
    for k, (dx, dz, s) in enumerate(((1.62, 4.02, (1.4, 1.34, .34)), (1.78, 4.3, (1.0, 1.0, .24)))): cast.hang(cast.limbbox((sx * dx, 0, dz), s, black, bevel=.08), e, (sx * 1.5, 0, 3.8))
    cast.hang(cast.limbbox((sx * 1.62, 0, 3.83), (1.43, 1.37, .05), vio, bevel=.01), e, (sx * 1.5, 0, 3.8))
    sp = cast.obj("spike", [(sx * 1.5, -.3, 4.4), (sx * 2.1, -.3, 4.4), (sx * 2.1, .3, 4.4), (sx * 1.5, .3, 4.4), (sx * 2.35, 0, 5.15)], [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [black]); cast.hang(sp, e, (sx * 1.5, 0, 3.8))
powers.attach(r, "smoke"); r.place(0, 0, 14); r.aL.rotation_euler = (math.radians(4), math.radians(-14), 0); r.aR.rotation_euler = (math.radians(62), math.radians(26), 0); fl = [powers._obj("flame", *powers._tear(.3 + .05 * (q % 3), .9 + .35 * (q % 3), .16), powers.soft("#b060ff", "#5a14e0", 1.15, 1.4, .95), None) for q in range(7)]
bpy.context.view_layer.update(); h = HAND0 = r.hand("R")
for q, o in enumerate(fl): a = q * 2 * math.pi / 7; o.location = (h.x + .34 * math.cos(a) * (q > 0), h.y + .3 * math.sin(a) * (q > 0) - .1, h.z - .15); o.scale = (1.25,) * 3
powers.animate(r, 2.3, 7.0, 9.0, cloak=True); r.pw["lamp"].data.energy = 260
# the glowing eyes: slanted, over the painted ones
r.neck.rotation_euler.x -= math.radians(6); bpy.context.view_layer.update()
BROW = []
for sx in (-1, 1):
    y = -.655; vs = [(sx * .10, y, 4.70), (sx * .31, y, 4.84), (sx * .33, y, 4.70), (sx * .24, y, 4.62), (sx * .13, y, 4.62)]; o = cast.obj("eye", vs, [(0, 1, 2, 3, 4)], [pale]); cast.hang(o, r.neck, (0, 0, 4.02))
    b = cast.obj("brow", [(sx * .07, y - .01, 4.74), (sx * .36, y - .01, 4.93), (sx * .36, y - .01, 4.87), (sx * .07, y - .01, 4.67)], [(0, 1, 2, 3)], [cast.mat("browm", "#1a0f12", rough=.8)]); be = cast.empty("browe", (sx * .215, y - .01, .78), r.neck); cast.hang(b, be, (sx * .215, y - .01, 4.80)); BROW.append((be, sx))
def bx(c, s, m): return cast.limbbox(c, s, m, bevel=.05)
roof = cast.mat("roof", "#2a2540", rough=.7); edge = cast.mat("edge", "#4a3f78", rough=.6)
bx((0, 1, -.5), (6.6, 7, 1), roof); bx((0, -2.35, .1), (6.6, .4, .4), edge); bx((0, 1, -20), (6.2, 6.4, 38), cast.mat("tower", "#241c44", rough=.9)); bx((0, -2.6, -.75), (6.6, .12, .14), powers.mat("#a24cff", 3.0))
g = random.Random(11); C = cast.mat; E_ = powers.mat
LAY = [(26, 34, 8, (4.5, 6.5), (7, 15), ("#2a2150", "#33265c", "#241c48"), 1.0), (44, 54, 11, (5, 8), (14, 27), ("#3a2560", "#452a66", "#33225a"), .8), (74, 88, 16, (6, 10), (20, 44), ("#6a2f6e", "#7a3468", "#5a2c6c"), .55)]  # near, middle, far: farther = lighter and pinker (the air between)
WIN = ("#ffc458", "#ffc458", "#ff9a3c", "#ffe6a0", "#c98bff", "#5ad0ff"); quads = {}
def win(x, z, y, w, h, c, e):  # all windows of one colour go into one mesh (fast)
    q = quads.setdefault((c, e), []); q.append([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)])
for li, (y0, y1, n, ww, hh, cols, lit) in enumerate(LAY):
    span = y1 * .62 + 4
    for i in range(n):
        x = -span + 2 * span * (i + .5) / n + g.uniform(-1, 1); y = g.uniform(y0, y1); w = g.uniform(*ww); h = g.uniform(*hh)
        if li == 0 and abs(abs(x) - 11) < 5.5: continue  # the two streets stay open
        if abs(x) < (6, 15, 24)[li]: h *= (.6, .52, .5)[li]  # a gap in the skyline: the moon stands behind him
        m = E_(cols[i % 3], (.35, .5, .8)[li], .85); tr = E_(("#6a50b0", "#7c4c98", "#a85088")[li], (.4, .5, .7)[li], .7); d = 4.0; f = y - d / 2
        bx((x, y, h / 2 - 20), (w, d, h + 40), m); kind = g.randrange(4); top = h
        if kind == 0: bx((x, y, h + 1.4), (w * .68, d * .7, 2.8), m); bx((x, y, h + 3.6), (w * .4, d * .5, 1.8), m); top = h + 4.5
        elif kind == 1: bx((x, y, h + .15), (w + .5, d + .5, .5), tr); [bx((x + k * w * .25, y - .6, h + .75), (w * .2, 1, .8), tr) for k in (-1, 1)]; top = h + 1
        elif kind == 2:  # a water tank on legs
            [bx((x - w * .2 + a * .7, y - .4, h + .7), (.16, .16, 1.4), tr) for a in (-1, 1)]; o = bpy.ops.mesh.primitive_cylinder_add(radius=1.05, depth=1.7, location=(x - w * .2, y - .4, h + 2.2)); bpy.context.object.data.materials.append(tr); bpy.ops.mesh.primitive_cone_add(radius1=1.2, depth=.8, location=(x - w * .2, y - .4, h + 3.4)); bpy.context.object.data.materials.append(m); top = h + .2
        if kind in (0, 3): bx((x + w * .1, y, top + 2), (.14, .14, 4), tr); bx((x + w * .1, y - .1, top + 4), (.36, .3, .36), E_("#ff3040", 6.0))  # an antenna with a red light
        for zz in range(1, 4): bx((x, f - .05, h * zz / 4 + .1), (w + .14, .2, .16), tr)  # ledges
        nc = max(3, int(w / 1.05)); st = w / nc; z = h - 1.0; r_ = 0
        while z > -9:
            band = g.random() < .05
            for k in range(nc):
                if band or g.random() < .34 * lit + .06: win(x - w / 2 + st * (k + .5), z, f - .02, st * (.86 if band else .55), .78, "#fff0c0" if band else g.choice(WIN), (1.25, .95, .8)[li])
                elif li < 2: win(x - w / 2 + st * (k + .5), z, f - .02, st * .55, .78, ("#1a1436", "#251a44")[li], 0)
            z -= 1.35; r_ += 1
for (c_, e_), qs in quads.items(): vs = [v for q in qs for v in q]; cast.obj("win", vs, [tuple(range(4 * i, 4 * i + 4)) for i in range(len(qs))], [E_(c_, e_)])
def neon(s, x, z, y, size, c, vert=False):  # our own made-up signs
    t = "\n".join(s) if vert else s; w = size * (1.25 if vert else .72 * len(s) + .5); h = size * (1.02 * len(s) + .5 if vert else 1.5); bx((x, y, z), (w + .3, .2, h + .3), E_(c, 3.0)); bx((x, y - .08, z), (w, .2, h), C("signb", "#0d0a1c", rough=.5)); cu = bpy.data.curves.new("n", "FONT"); cu.body = t; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_line = .82; cu.extrude = .02; cu.materials.append(E_(c, 4.0)); o = bpy.data.objects.new("n", cu); sc.collection.objects.link(o); o.location = (x, y - .22, z); o.rotation_euler = (math.pi / 2, 0, 0)
neon("ARCADE", -8.6, 5.2, 24, 1.2, "#ff4fa0", True); neon("NOODLE", 10.2, 5.0, 24, 1.2, "#35e0ff", True); neon("HERO TV", -15.5, 15.5, 40, 1.7, "#ffc23a"); neon("DINER", 13, -2.5, 30, 1.3, "#5affa0")
# the street far below on both sides: a glowing road, car lights, lamps
CARS = []
for sx in (-1, 1):
    bx((sx * 11, 16, -14), (12, 90, .3), C("road", "#2c2148", rough=.6))
    for i in range(26): y = 2 + i * 2.6 + g.uniform(-.6, .6); ln = g.choice((-1, 1)); had = set(bpy.data.objects); bx((sx * 11 + ln * 1.7, y, -13.5), (1.3, 1.9, .5), C("car%d" % (i % 3), ("#8a3050", "#30508a", "#c8a040")[i % 3], rough=.4)); [bx((sx * 11 + ln * 1.7 + a * .4, y - .98, -13.4), (.32, .08, .26), E_("#ff3040" if ln > 0 else "#fff4d0", 6.0)) for a in (-1, 1)]; CARS += [(o, o.location.y, ln, sx) for o in bpy.data.objects if o not in had]
    for i in range(9): bx((sx * 11 - 4.4, 4 + i * 7, -11), (.18, .18, 6), C("post", "#3a2f60")); bx((sx * 11 - 4.4, 4 + i * 7, -7.9), (.7, .7, .4), E_("#ffd890", 5.0))
def beam(x, y, ang, L_=60):  # a searchlight: a soft see-through cone
    o = cast.obj("beam", [(-.4, 0, 0), (.4, 0, 0), (4.2, 0, L_), (-4.2, 0, L_)], [(0, 1, 2, 3)], [BM]); o.location = (x, y, 0); o.rotation_euler = (0, math.radians(ang), 0)
BM = E_("#ffb8f0", .9, .5, .13);
for i in range(22): VW._sphere((g.uniform(-60, 60), 96, g.choice((g.uniform(22, 30), g.uniform(46, 62)))), (g.uniform(6, 13), 1, g.uniform(1.0, 2.2)), E_(("#8a3080", "#a83a78", "#5a2878")[i % 3], .55), 16)  # flat cloud streaks
for i in range(40): x = g.uniform(-45, 45); bx((x, 98, g.uniform(48, 88)), (.22, .1, .22), E_("#ffffff", 2.0))
# things on his own roof: an air unit, a vent, a little dish, the gray cat's box
bx((2.3, 3.4, .8), (1.7, 1.4, 1.6), C("ac", "#5a4f8c", rough=.6)); bx((2.3, 2.66, .85), (1.2, .06, .95), C("ac2", "#1c1732")); [bx((2.3, 2.6, .5 + .18 * k), (1.2, .06, .05), edge) for k in range(5)]; bx((-2.6, 3.4, .6), (.9, .9, 1.2), edge); bx((-2.6, 3.4, 1.3), (1.2, 1.2, .2), C("ac", "#5a4f8c"))
BOLTS = []
def bolt(x, z0, z1, y, s):
    pts = [(x, z1)]; n = 9
    for i in range(1, n + 1): pts.append((x + g.uniform(-2, 2) * s + (x * .02) * i, z1 + (z0 - z1) * i / n))
    vs = []
    for i, (a, b) in enumerate(pts): q = .34 * s * (1 - .7 * i / n); vs += [(a - q, y, b), (a + q, y, b)]
    o = cast.obj("bolt", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [powers.mat("#f6dcff", 9.0)]); BOLTS.append(o)
bolt(-27, 26, 66, 94, 1.5); bolt(30, 24, 66, 94, 1.3); moon = VW._sphere((7, 120, 33), 25, powers.mat("#ffb0c8", 1.25), 48)
def L(t, p, e, c, s, tg=(0, 0, 3)): l = bpy.data.lights.new("l", t); l.energy = e; l.color = c; l.shadow_soft_size = s; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V(tg) - V(p)).to_track_quat("-Z", "Y").to_euler(); (setattr(l, "size", s) if t == "AREA" else None)
L("AREA", (-4, -11, 7), 1500, (1, .84, .78), 5); L("AREA", (5, -10, 3), 800, (.75, .5, 1), 4); L("AREA", (8, 5, 8), 2600, (.66, .3, 1), 4); L("AREA", (-8, 5, 7), 2200, (1, .22, .3), 4)
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = cast.lin("#ff3a3a"); e[1].position = .75; e[1].color = cast.lin("#120a30"); m = e.new(.2); m.color = cast.lin("#7a1a7e"); bg.inputs[1].default_value = .75
from importlib import import_module
def tx(s, loc, size, m, ry=0): c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .03; c.materials.append(m); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); return o
had = set(bpy.data.objects); red = powers.mat("#ff3048", 3.0); bx((0, 0, 7.5), (3.5, .16, 1.5), red); bx((0, -.06, 7.5), (3.28, .16, 1.28), cast.mat("plateb", "#0c0a14", rough=.5)); tx("#1", (0, -.2, 7.68), 1.0, red); tx("VILLAIN", (0, -.2, 7.07), .3, powers.mat("#ffffff", 2.0)); SIGN = [(o, o.location.z) for o in bpy.data.objects if o not in had]
P_ = r.pw["cat"]; bpy.context.view_layer.update(); print("CAT", tuple(P_.matrix_world.translation), "HAND", tuple(r.hand("R")))
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co
loc, tg, c.lens = ((-1.7, -13.4, 5.0), (-.3, 0, 4.0), 27) if view == "full" else ((-1.6, -8.2, 4.1), (0, 0, 5.15), 40)
co.location = loc; co.rotation_euler = (V(tg) - V(loc)).to_track_quat("-Z", "Y").to_euler(); c.clip_end = 500
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = SMP; sc.render.resolution_x = W; sc.render.resolution_y = W * 16 // 9; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94; sc.render.filepath = out
if view != "film": bpy.ops.render.render(write_still=True); sys.exit()
# ================================================================= the moving opening
import os, film as F
FPS = int(ARGS[0]); k_, n_ = [int(q) for q in ARGS[1].split("/")]; os.makedirs(out, exist_ok=True)
CUT = [0.0, 1.76, 2.64, 4.32, 6.42, 7.6]; KIND = (1, 0, 2, 3, 4)  # "In this town, I'm the number one villain." / "My name's Milo." / "Heroes see my number, and they run." / "I didn't want this. Somebody broke my heart." / "And this is my story."
HERO_EP = os.environ.get("EP") == "hero"  # the hero story: same rooftop on the new voice, plus the ending (118.44 to 121.92 s), when the sky turns red and the giants come up behind the city
if HERO_EP: CUT = [0.0, 1.72, 2.58, 4.20, 6.34, 7.94, 118.44, 119.48, 121.92]; KIND = (1, 0, 2, 3, 4, 9, 5, 6)
BREAK = 5.62; SLAM = .62  # "broke"; the sign starts to fall, it lands on "number one" (0.9)
ez, back = F.ez, F.back; mix = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
# embers that drift up round the tower (always something moving)
EM = [cast.obj("ember", *(lambda vf: (vf[0], vf[1]))(powers._ico(.05 + .02 * (i % 3))), [E_(("#ff8a3a", "#ff4fa0", "#c06bff")[i % 3], 5.0)]) for i in range(46)]; ES = [(g.uniform(-5.5, 5.5), g.uniform(-4, 6), g.uniform(0, 12), g.uniform(.9, 2.2)) for _ in EM]
# the paper heart over his palm: two halves that split along a zigzag
HP = [(math.sin(a) ** 3 * .5, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 32) for a in [math.pi * i / 20 for i in range(21)]]; ZZ = [(-.07, -.36), (.08, -.2), (-.08, -.03), (.06, .08)]; HT = cast.empty("heart"); HH_ = []
for sx in (-1, 1):
    ring = [(sx * x, z) for x, z in HP] + (ZZ if sx > 0 else ZZ); m = len(ring); vs = [(x, y, z) for y in (-.05, .05) for x, z in ring]; fs = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
    o = cast.obj("half", vs, fs, [E_("#ff1438", .75)]); o.parent = HT; HH_.append((o, sx))
BITS = [cast.obj("bit", *powers._ico(.055), [E_("#ff3a5c", 2.2)]) for _ in range(18)]; BV = [(g.uniform(-2, 2), g.uniform(-1.5, .3), g.uniform(.6, 3)) for _ in BITS]
# the heroes on the street
HERO = []
for w, x, y, ph in (("skye", -13.2, 3, 0), ("kid2", -10.6, .6, .4), ("june", -8.8, 5.0, .7), ("curly", -12.0, 7.5, .2)):
    h_ = cast.make(sc, w, ("scared", "shout")); VW.dress(h_); HERO.append((h_, x, y, ph))
had = set(bpy.data.objects); L("AREA", (-15, -16, -6), 1500, (1, .85, .8), 4, (-11, -2, -11)); L("AREA", (-5, 6, -5), 1500, (.7, .3, 1), 4, (-11, 0, -11)); HL = [o for o in bpy.data.objects if o not in had]
FL0 = [(o, V((o.location.x - HAND0.x, o.location.y - HAND0.y, 0))) for o in fl]
GI = []; CPY = CP.location.y
if HERO_EP:
    BREAK = 999.0; import hero_world as HW
    gm = dict(a=E_("#3a1c4e", .5, .8), b=E_("#2c143e", .5, .8), c=E_("#7a2a40", .6, .8), d=E_("#160a20", .3), e=E_("#5a3468", .5), y=E_("#ffc030", 7.0)); ey = [((sx * .98, -2.15, 14.4), (1.3, .1, 1.3), "y") for sx in (-1, 1)] + [((0, -2.35, 9.9), (1.6, .1, 1.6), "y")]
    gme = HW._boxmesh("giant", sum((HW.SPEC[k] for k in ("body", "head", "aL", "aR", "lL", "lR")), []) + ey, (0, 0, 0), gm); HW.VW.F.CUR[0] = None
    for k, (x, y, s) in enumerate(((-21, 66, 2.7), (20, 68, 2.8), (-2, 92, 3.5), (-44, 90, 3.3), (43, 90, 3.3), (-9.5, 62, 2.2), (31, 60, 2.2))): o = bpy.data.objects.new("giant", gme); sc.collection.objects.link(o); o.location = (x, y, -90); o.scale = (s,) * 3; GI.append((o, s, .1 * k))
RAMP = [tuple(q.color) for q in (e[0], e[1], m)] if False else [tuple(rp.color_ramp.elements[k].color) for k in range(3)]; NIGHT = [cast.lin(q) for q in ("#4a5ac8", "#4a3aa8", "#0c0c34")]; REDS = [cast.lin(q) for q in ("#ff5a2a", "#d81e34", "#5a0a22")]; MOONM = moon.data.materials[0]
def frame(t):
    i = max(i for i in range(len(CUT) - 1) if t >= CUT[i]); u = (t - CUT[i]) / (CUT[i + 1] - CUT[i]); q = t - CUT[i]; n = KIND[i]; w = math.sin
    br = .8 * w(t * 2.4); arm = (62, 26, 0) if n != 3 else (74, -14, 0)
    lean = (0, 0, 0); head = (0, 0, 0); sad = 0; aL = (4 + 2 * w(t * 2), 14, 0); aR = (6 + 2 * w(t * 2 + 1), 14, 0)
    if n == 0: head = (10 - 14 * ez(q / .5), 0, 10 - 10 * ez(q / .6)); lean = (6 - 6 * ez(q / .6), 0, 0)
    if n == 1: a = back((q - .25) / .45) if q > .25 else 0; aR = (6 + 62 * a, 14 + 10 * a, 0); aL = (4 + 40 * a, 14 + 22 * a, 0); head = (-6 * a, 0, 0); lean = (-5 * a, 0, 0)
    if n == 3: sad = ez(q / .6) * (1 - ez((t - BREAK - .55) / .3)); aR = (64, -30, 0); head = (14 * sad, 0, -6 * sad); lean = (3 * sad, 0, 0)
    if n == 4: head = (12 - 14 * ez(q / .5), 0, 0)
    if n == 5: head = (13 - 15 * ez((q - .1) / .6), 0, 0)
    if n == 6: a = ez((q - 1.5) / .5); aR = (6 + 20 * a, 16 + 22 * a, 0); aL = (4 + 20 * a, 16 + 22 * a, 0); head = (-10 * ez(q / .8), 0, 0)
    red_ = 1.0 if n < 5 else 0.0 if n == 5 else ez((q - .85) / .7); [setattr(rp.color_ramp.elements[k], "color", tuple(x + (y - x) * red_ for x, y in zip(NIGHT[k], (REDS if n == 6 else RAMP)[k]))) for k in range(3)] if HERO_EP else None
    CP.location.y = CPY + (.45 if n == 6 else 0)
    for o, s, d_ in GI: o.hide_render = n != 6; o.location.z = -12 - 16.5 * s * (1 - ez((q - .7 - d_) / 1.0)) if n == 6 else -200
    r.pose(dict(aL=aL, aR=aR, head=(head[0] - 5, head[1], head[2]), lean=(lean[0] + br, 0, 0)), t); r.place(0, 0, 14 if n == 1 else 180 if n == 6 else 4)
    for be, sx in BROW: be.rotation_euler.y = sx * math.radians(46) * sad; be.location.z = .78 + .03 * sad
    CP.rotation_euler = (math.radians(-10 + 5 * w(t * 3.1) + 3 * w(t * 5.3 + 1)), math.radians(3 * w(t * 2.2)), 0)
    powers.animate(r, 2.3 + t, 7.0, max(0, q - .3) if n == 1 else 9.0, cloak=True); r.pw["lamp"].data.energy = 200
    r.pw["cat"].hide_render = n in (0, 3, 4, 5, 6)
    bpy.context.view_layer.update(); hp = r.hand("R", 2.1)
    for i, (o, d) in enumerate(FL0): o.hide_render = n != 1 or q < .35; o.location = hp + V((d.x, d.y - .35, .1)); z_ = 1.25 * (1 + .3 * w(t * 13 + i * 2)); o.scale = (1.1, 1.1, z_ * ez((q - .35) / .3)) if n == 1 else (1, 1, 1)
    # the sign slams down on "number one"
    for o, z0 in SIGN: o.hide_render = n not in (1, 2) or (n == 1 and q < SLAM); o.location.z = z0 + (5 * (1 - back((q - SLAM) / .28)) if n == 1 and q < SLAM + .28 else .08 * w(t * 2.2))
    lit = any(a <= t < a + .32 for a in ((.9, 3.4, 6.6, 120.6) if HERO_EP else (.9, 3.5, BREAK, 6.7))); [setattr(o, "hide_render", not lit) for o in BOLTS]; bg.inputs[1].default_value = 1.05 if lit else .75
    for o, y0, ln, sx in CARS: o.location.y = 2 + (y0 - 2 + ln * 9 * t) % 67.6; o.hide_render = n == 2 and sx < 0 and o.location.y < 20
    for o, (x, y, z, v) in zip(EM, ES): zz = (z + v * t) % 12; o.location = (x + .5 * w(t * 1.3 + z), y, zz - .5); o.scale = ((1 - zz / 12) ** .5,) * 3; o.rotation_euler = (t * 3 + x, t * 2, 0)
    # the heart
    k = max(0, t - BREAK); on = n == 3; HT.location = hp + V((.12, -.45, .78 + .06 * w(t * 3))); HT.scale = (1.0 * (1 + .07 * w(t * 7) * (k == 0)) * ez(q / .3) if on else 1,) * 3
    for o, sx in HH_: o.hide_render = not on or k > 1.0; o.location = (sx * (.05 * back(k / .12) if k else 0) + sx * .35 * k, 0, -1.9 * max(0, k - .25) ** 2); o.rotation_euler.y = sx * (.12 * back(k / .12) if k else 0) + sx * 1.1 * max(0, k - .2)
    for o, v in zip(BITS, BV): o.hide_render = not (on and 0 < k < .8); o.location = HT.location + V(v) * k - V((0, 0, 3 * k * k)); o.scale = (1.2 * max(.01, 1 - k / .8),) * 3
    # the heroes run at the camera and look back up
    for h_, x, y, ph in HERO:
        h_.show(n == 2)
        if n == 2: p = F.run(t + ph, 2.9); p["head"] = (-4, 0, 26 * w(t * 3 + ph * 5)); h_.pose(p, t); h_.place(x, y - 5.2 * q, 4, -13.85, .9); h_.face("scared" if (t + ph) % .8 < .45 else "shout"); powers.animate(h_, t, 1.0)
    [setattr(o, "hide_render", n != 2) for o in HL]
    e_ = ez(u)
    cam_ = [((-.5, -7.4, 4.5), (-.4, -6.7, 4.55), (0, 0, 4.75), 40), ((-.7, -7.6, 4.7), (-1.65, -13.6, 4.9), (-.3, 0, 4.0), 27), ((-13.6, -13.6, -12.2), (-13.4, -14.4, -12.0), (-8.4, 2, -6.6), 20), ((-.9, -7.0, 4.5), (-.8, -6.3, 4.45), (-.45, 0, 4.2), 33), ((-.3, -6.6, 4.7), (0, -3.2, 4.8), (.05, 0, 4.78), 42), ((.6, -7.2, 4.5), (.4, -6.6, 4.5), (.05, 0, 4.75), 38), ((.8, -21, 6.6), (.6, -19, 6.8), (0, 4, 8.4), 27)][n]
    kk = ez(q / .8) if n == 1 else e_ if n != 4 else ez(u) ** 2; p_ = V(mix(cam_[0], cam_[1], kk))  # the first shot starts close on his face and pulls back once
    hit = .1 * math.exp(-(q - SLAM - .25) * 9) * w(q * 60) if n == 1 and q > SLAM + .25 else 0; p_.z += hit; co.location = p_; look_ = V(cam_[2]) + V((.3, 0, .75)) * (1 - kk) if n == 1 else V(cam_[2]); co.rotation_euler = (look_ - p_).to_track_quat("-Z", "Y").to_euler(); c.lens = cam_[3]
for i in range(round(CUT[-1] * FPS)):
    f_ = f"{out}/f_{i:05d}.jpg"
    if i % n_ != k_ or os.path.exists(f_): continue
    if HERO_EP and (4.2 <= i / FPS < 6.34 or 7.94 <= i / FPS < 118.44): continue  # (hero1.py makes these)
    if os.environ.get("AT") and i not in [round(float(q) * FPS) for q in os.environ["AT"].split(",")]: continue
    frame(i / FPS); sc.render.filepath = f_; bpy.ops.render.render(write_still=True)
