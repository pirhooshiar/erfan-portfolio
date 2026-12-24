"""Look-check of cast.py: python cast_preview.py out.png who[:face[:hoodup|hooddown]],... [--view front|side|back|three] [--w 1000]"""
import sys, math, os, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cast
from mathutils import Vector as V
out, names = sys.argv[1], sys.argv[2].split(","); view = sys.argv[sys.argv.index("--view") + 1] if "--view" in sys.argv else "three"; w = int(sys.argv[sys.argv.index("--w") + 1]) if "--w" in sys.argv else 1000
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for i, n in enumerate(names):
    p = n.split(":") + ["smile", ""]; r = cast.make(sc, p[0], (p[1],)); r.place((i - (len(names) - 1) / 2) * 5, 0, {"front": 0, "three": 24, "side": 80, "back": 160}[view])
    if hasattr(r, "hood"): r.hood(p[2] != "hooddown")
def area(p, e, s, c): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V((0, 0, 3)) - V(p)).to_track_quat("-Z", "Y").to_euler()
area((-5, -10, 9), 1500, 5, (1, .95, .88)); area((9, -7, 5), 500, 6, (.6, .7, 1)); area((5, 6, 8), 1800, 3, (1, .6, .35)); area((-7, 6, 7), 1200, 3, (.5, .6, 1))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.12, .13, .24, 1)
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; co.location = (0, -20, 4); co.rotation_euler = (V((0, 0, 2.8)) - co.location).to_track_quat("-Z", "Y").to_euler(); c.type = "ORTHO"; c.ortho_scale = max(5 * len(names), 6.6)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 12; sc.render.resolution_x = w; sc.render.resolution_y = int(w * 6.6 / c.ortho_scale) if len(names) > 1 else w; sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
