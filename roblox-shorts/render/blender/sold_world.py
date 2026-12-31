"""Mikey sold the Earth (Franklin, Trevor, Mikey). Look: toon_look.py. Places: the school from villain_world.py; the alien ship comes next."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import hero2_world, film as F, cast, powers, villain_world as VW, cine_look, toon_look
from film import M, box, cyl, blob, mesh
X = VW.X; tau = 2 * math.pi; C, SN = math.cos, math.sin
def P_(skin, **fit): return dict(skin=skin, hair=("#1a1014", "#3a2a28", "#5a4640"), style="messy", cloth=fit["cloth"], cloth2=fit["cloth"], glow="#ffffff", glow2="#ffffff", legs=fit["legs"], fit=fit)
cast.CAST.update(trevor=P_("#eccaa8", kind="jacket", cloth="#3c4454", tee="#b8431c", trim="#d8dce2", ink="#f6ead2", icon="stripes", legs="#2c3344", shoe="#d9452b"),
                 mikey=P_("#f0d4b8", kind="jacket", cloth="#472b80", tee="#cfccc6", trim="#f2b51f", ink="#f2a51f", icon="star", legs="#8d7350", shoe="#3a3f4a", bands=((.60, .645, "#f2b51f"), (.665, .69, "#f2b51f"))),
                 franklin=P_("#a97b5e", kind="hoodie", cloth="#0b5550", word="TURBO", num="88", trim="#0a2f2e", ink="#ffe9b0", legs="#20232c", shoe="#e9e6de", bands=((.62, .70, "#ffe9b0"),)))
HAIR = dict(trevor=(("#160907", "#4a2015", "#8a4428"), "crop"), mikey=(("#1e0f06", "#6e4018", "#c08a48"), "shag"), franklin=(("#020203", "#0c0c11", "#30303c"), "spikes"))
_d0 = VW.dress
def dress(r):
    _d0(r)
    if r.who in HAIR: toon_look.hair(r, *HAIR[r.who])
VW.dress = dress; toon_look.on()
VW.MOOD["sunny"] = dict(hor="#7cc9e6", top="#1479c4", amb=.86, sun=("#ffe4bf", 4.0, (.30, .62, -.86)), fog=("#8fc6e0", 90, 520, .4), key=("#fff0e0", .22), rim=("#ffe2b8", 1.8)); VW.SETMOOD["school"] = "sunny"
VW.GRASS = lambda: M("#5c8f3a", var=.16, scale=.5, rough=.95)
_school = VW.SETS["school"]
REMAP = {"#cf6a4e": "#a8543e", "#3f9a4a": "#4a7a30", "#4aa850": "#55883a", "#2f8a44": "#3c6a2c", "#6fa8d8": "#5f9ac8"}  # deeper, less candy
def build_school():
    M0 = VW.M; VW.M = lambda c, *a, **k: M0(REMAP.get(c, c), *a, **k)
    try: _school()
    finally: VW.M = M0
    SX = VW.SX
    for i, (x, y, z, s) in enumerate(((-34, 120, 46, 26), (22, 130, 60, 34), (60, 120, 38, 24), (-70, 130, 70, 32), (-4, 140, 82, 30), (-90, 70, 52, 26), (-120, 90, 80, 36), (-75, 95, 34, 22), (-105, 50, 30, 20))):
        me = mesh([(-s, 0, -s * .42), (s, 0, -s * .42), (s, 0, s * .42), (-s, 0, s * .42)], [(0, 1, 2, 3)], cine_look.cloud(i + 2), loc=(SX + x, y, z)); a = me.data.attributes.new("cp", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0])
VW.SETS["school"] = build_school

_common = VW.build_common
def build_common():  # the blue sky is only for the camera: the kids stand in warm, neutral shade
    _common(); t = VW.F.sc.world.node_tree; bg = t.nodes["Background"]; src = bg.inputs[0].links[0].from_socket; lp = t.nodes.new("ShaderNodeLightPath"); mx = t.nodes.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = (.40, .39, .41, 1); t.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); t.links.new(src, mx.inputs[2]); t.links.new(mx.outputs[0], bg.inputs[0])  # is_cam
VW.build_common = build_common
