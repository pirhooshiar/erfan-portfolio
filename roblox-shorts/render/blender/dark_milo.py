"""Look test: Milo as the number one villain (the opening of Ranked Villain). python3 dark_milo.py OUT.jpg W SAMPLES [full|close]"""
import sys, math, random
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw
out, W, SMP, view = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), (sys.argv[4:] or ["full"])[0]; sys.argv = sys.argv[:1]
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
[cast.hang(o, r.body, B) for o in VW.cape_mesh("#2a1250", 1.0, 4.4, 1.7, "dcape", collar="#6a1fd0")]
black = cast.mat("plate", "#3a3364", rough=.3, metal=.25, glow=.08); vio = powers.mat("#a24cff", 5.0); pale = powers.mat("#f0d4ff", 7.0)
for o in r.objs:
    if o.type == "MESH" and o.name.split(".")[0] in ("arm", "torso", "hood"):
        for i in range(4 if o.name[0] != "h" else 0, len(o.material_slots)): o.material_slots[i].material = black
for sx, e in ((1, r.aL), (-1, r.aR)):
    for k, (dx, dz, s) in enumerate(((1.62, 4.02, (1.4, 1.34, .34)), (1.78, 4.3, (1.0, 1.0, .24)))): cast.hang(cast.limbbox((sx * dx, 0, dz), s, black, bevel=.08), e, (sx * 1.5, 0, 3.8))
    cast.hang(cast.limbbox((sx * 1.62, 0, 3.83), (1.43, 1.37, .05), vio, bevel=.01), e, (sx * 1.5, 0, 3.8))
    sp = cast.obj("spike", [(sx * 1.5, -.3, 4.4), (sx * 2.1, -.3, 4.4), (sx * 2.1, .3, 4.4), (sx * 1.5, .3, 4.4), (sx * 2.35, 0, 5.15)], [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [black]); cast.hang(sp, e, (sx * 1.5, 0, 3.8))
powers.attach(r, "smoke"); r.place(0, 0, 14); r.aL.rotation_euler = (math.radians(4), math.radians(-14), 0); r.aR.rotation_euler = (math.radians(62), math.radians(26), 0); fl = [powers._obj("flame", *powers._tear(.3 + .05 * (q % 3), .9 + .35 * (q % 3), .16), powers.soft("#f3dcff", "#8a35ff", 3.2, 1.4, .95), None) for q in range(7)]
bpy.context.view_layer.update(); h = r.hand("R")
for q, o in enumerate(fl): a = q * 2 * math.pi / 7; o.location = (h.x + .34 * math.cos(a) * (q > 0), h.y + .3 * math.sin(a) * (q > 0) - .1, h.z - .15); o.scale = (1.25,) * 3
powers.animate(r, 2.3, 7.0, 9.0, cloak=True); r.pw["lamp"].data.energy = 260
# the glowing eyes: slanted, over the painted ones
bpy.context.view_layer.update(); hm = r.head.matrix_world
for sx in (-1, 1):
    y = -.655; vs = [(sx * .10, y, 4.70), (sx * .31, y, 4.84), (sx * .33, y, 4.70), (sx * .24, y, 4.62), (sx * .13, y, 4.62)]; o = cast.obj("eye", vs, [(0, 1, 2, 3, 4)], [pale]); cast.hang(o, r.neck, (0, 0, 4.02))
    b = cast.obj("brow", [(sx * .07, y - .01, 4.74), (sx * .36, y - .01, 4.93), (sx * .36, y - .01, 4.87), (sx * .07, y - .01, 4.67)], [(0, 1, 2, 3)], [cast.mat("browm", "#1a0f12", rough=.8)]); cast.hang(b, r.neck, (0, 0, 4.02))
def bx(c, s, m): return cast.limbbox(c, s, m, bevel=.05)
roof = cast.mat("roof", "#2a2540", rough=.7); edge = cast.mat("edge", "#4a3f78", rough=.6); bx((0, 1, -.5), (13, 9, 1), roof); bx((0, 1.5, -20), (12, 8, 38), cast.mat("tower", "#241c44", rough=.9)); bx((0, -3.3, .1), (13, .5, .5), edge)
g = random.Random(4); wm = [powers.mat(c, 2.2) for c in ("#ffb648", "#ff7a3a", "#c06bff")]; bm = [cast.mat("b%d" % i, c, rough=.9) for i, c in enumerate(("#1b1736", "#241c44", "#2d2150"))]
for i in range(46):
    x = g.uniform(-46, 46); y = g.uniform(24, 62); h = g.uniform(5, 17) + y * .12; w = g.uniform(4, 7); bx((x, y, h / 2 - 9), (w, 4, h + 10), g.choice(bm)); m = g.choice(wm)
    for zz in range(int(h / 2)):
        for k in range(3):
            if g.random() < .38: bx((x + (k - 1) * w * .28, y - 2.05, zz * 1.9 - 4), (.7, .06, .95), m)
def bolt(x, z0, z1, y, s):
    pts = [(x, z1)]; n = 9
    for i in range(1, n + 1): pts.append((x + g.uniform(-2, 2) * s + (x * .02) * i, z1 + (z0 - z1) * i / n))
    vs = []
    for i, (a, b) in enumerate(pts): q = .34 * s * (1 - .7 * i / n); vs += [(a - q, y, b), (a + q, y, b)]
    cast.obj("bolt", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [powers.mat("#f6dcff", 9.0)])
bolt(-13, 8, 40, 70, 1.3); bolt(19, 8, 42, 72, 1.0); moon = VW._sphere((3.5, 78, 27), 13, powers.mat("#ffb0c8", 1.25), 48)
def L(t, p, e, c, s, tg=(0, 0, 3)): l = bpy.data.lights.new("l", t); l.energy = e; l.color = c; l.shadow_soft_size = s; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V(tg) - V(p)).to_track_quat("-Z", "Y").to_euler(); (setattr(l, "size", s) if t == "AREA" else None)
L("AREA", (-4, -11, 7), 2300, (1, .9, .86), 5); L("AREA", (5, -10, 3), 700, (.75, .5, 1), 4); L("AREA", (8, 5, 8), 2600, (.66, .3, 1), 4); L("AREA", (-8, 5, 7), 2200, (1, .22, .3), 4)
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = cast.lin("#ff3a3a"); e[1].position = .75; e[1].color = cast.lin("#120a30"); m = e.new(.2); m.color = cast.lin("#7a1a7e"); bg.inputs[1].default_value = .75
from importlib import import_module
def tx(s, loc, size, m, ry=0): c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .03; c.materials.append(m); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); return o
red = powers.mat("#ff3048", 3.0); bx((0, 0, 7.5), (3.5, .16, 1.5), red); bx((0, -.06, 7.5), (3.28, .16, 1.28), cast.mat("plateb", "#0c0a14", rough=.5)); tx("#1", (0, -.2, 7.68), 1.0, red); tx("VILLAIN", (0, -.2, 7.07), .3, powers.mat("#ffffff", 2.0))
P_ = r.pw["cat"]; bpy.context.view_layer.update(); print("CAT", tuple(P_.matrix_world.translation), "HAND", tuple(r.hand("R")))
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co
loc, tg, c.lens = ((-1.6, -13.2, 1.7), (-.35, 0, 4.5), 27) if view == "full" else ((-1.6, -8.2, 4.1), (0, 0, 5.15), 40)
co.location = loc; co.rotation_euler = (V(tg) - V(loc)).to_track_quat("-Z", "Y").to_euler(); c.clip_end = 500
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = SMP; sc.render.resolution_x = W; sc.render.resolution_y = W * 16 // 9; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
