"""Quick look at the alien without building the ship: zalien_view.py OUT.jpg who:face:turn[:armL:armR:leg],... [--w 420] [--close]"""
import sys, os, math, bpy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sold_world, sold_space, sold_real, sold_new, zalien, villain_world as VW, cast, film as F
from mathutils import Vector as V
out, L = sys.argv[1], [a.split(":") for a in sys.argv[2].split(",")]; w = int(sys.argv[sys.argv.index("--w") + 1]) if "--w" in sys.argv else 420; close = "--close" in sys.argv
F.init(); VW.sc = sc = F.sc; F.CUR[0] = None; R = {}
def area(p, e, s, c): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V((0, 0, 3)) - V(p)).to_track_quat("-Z", "Y").to_euler()
area((-6, -11, 10), 1500, 4, (1, .95, .88)); area((9, -8, 4), 450, 6, (.7, .8, 1)); area((5, 7, 9), 1600, 3, (1, .75, .5)); sc.world = bpy.data.worlds.new("v"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.30, .27, .34, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .7
g = cast.obj("floor", [(-40, -20, 0), (40, -20, 0), (40, 30, 0), (-40, 30, 0)], [(0, 1, 2, 3)], [cast.mat("fl", "#6a5f74", rough=.9)])
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.location = (0, -17, 5.6) if not close else (0, -10, 5.4); c.rotation_euler = (V((0, 0, 3.0 if not close else 4.9)) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 60; c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 24 if not close else 17
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.eevee.use_shadows = True; sc.render.resolution_x = w; sc.render.resolution_y = int(w * 1.25); sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; fs = []
for i, a in enumerate(L):
    who, k, rot = a[0], a[1], float(a[2]); q = [float(x) for x in a[3:]] + [0] * 3
    if who not in R: r = cast.make(sc, who, ("neutral",)); VW.dress(r); R[who] = r
    for x in R.values(): x.show(x is R[who])
    r = R[who]; r.pose(dict(aL=(q[0], 10, 0), aR=(q[1], 10, 0), lL=(q[2], 0, 0), lR=(q[2], 0, 0))); r.place(0, 0, rot, -1.3 if q[2] else 0); r.face(k); f = f"{out}.{i}.jpg"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); fs.append(f)
from PIL import Image
n = min(4, len(fs)); I = [Image.open(f) for f in fs]; W_, H_ = I[0].size; o = Image.new("RGB", (n * W_, -(-len(I) // n) * H_)); [o.paste(x, (i % n * W_, i // n * H_)) for i, x in enumerate(I)]; o.save(out, quality=92); [os.remove(f) for f in fs]
