"""Gus sold the Earth (Leo, Gus, Dex). Look: toon_look.py. Places: the school from villain_world.py; the alien ship comes next."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import hero2_world, film as F, cast, powers, villain_world as VW, cine_look, toon_look
from film import M, box, cyl, blob, mesh
X = VW.X; tau = 2 * math.pi; C, SN = math.cos, math.sin
def P_(skin, **fit): return dict(skin=skin, hair=("#1a1014", "#3a2a28", "#5a4640"), style="messy", cloth=fit["cloth"], cloth2=fit["cloth"], glow="#ffffff", glow2="#ffffff", legs=fit["legs"], fit=fit)
cast.CAST.update(leo=P_("#dba886", kind="jacket", cloth="#3c4454", tee="#b8431c", trim="#d8dce2", ink="#f6ead2", icon="stripes", legs="#2c3344", shoe="#d9452b"),
                 gus=P_("#dfad90", kind="jacket", cloth="#472b80", tee="#cfccc6", trim="#f2b51f", ink="#f2a51f", icon="star", legs="#8d7350", shoe="#3a3f4a", bands=((.60, .645, "#f2b51f"), (.665, .69, "#f2b51f"))),
                 dex=P_("#96634a", kind="hoodie", cloth="#0b5550", word="TURBO", num="88", trim="#0a2f2e", ink="#ffe9b0", legs="#20232c", shoe="#e9e6de", bands=((.62, .70, "#ffe9b0"),)))
HAIR = dict(leo=(("#090403", "#381810", "#a85838"), "crop"), gus=(("#3a1c08", "#96581c", "#e8ac58"), "shag"), dex=(("#030304", "#0d0d12", "#3a3a48"), "spikes"))
_d0 = VW.dress
def dress(r):
    _d0(r)
    if r.who in HAIR: toon_look.hair(r, *HAIR[r.who])
VW.dress = dress; toon_look.on()
VW.MOOD["sunny"] = dict(hor="#8fd4e8", top="#2f9ccc", amb=.66, sun=("#ffeed6", 3.0, (.34, .72, -.6)), fog=("#9cd0de", 60, 420, .55), key=("#fff0e4", .42), rim=("#fff0d8", 1.3)); VW.SETMOOD["school"] = "sunny"
_school = VW.SETS["school"]
def build_school():
    _school(); SX = VW.SX
    for i, (x, y, z, s) in enumerate(((-34, 120, 46, 26), (22, 130, 60, 34), (60, 120, 38, 24), (-70, 130, 70, 32), (-4, 140, 82, 30))):
        me = mesh([(-s, 0, -s * .42), (s, 0, -s * .42), (s, 0, s * .42), (-s, 0, s * .42)], [(0, 1, 2, 3)], cine_look.cloud(i + 2), loc=(SX + x, y, z)); a = me.data.attributes.new("cp", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0])
VW.SETS["school"] = build_school
