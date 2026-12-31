"""Gus sold the Earth (Leo, Gus, Dex). Look: toon_look.py. Places: the school from villain_world.py; the alien ship comes next."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import hero2_world, film as F, cast, powers, villain_world as VW, cine_look, toon_look
from film import M, box, cyl, blob, mesh
X = VW.X; tau = 2 * math.pi; C, SN = math.cos, math.sin
def P_(skin, cloth, cloth2, legs, glow): return dict(skin=skin, hair=("#2a1a14", "#5a3a28", "#8a6048"), style="messy", cloth=cloth, cloth2=cloth2, glow=glow, glow2="#ffffff", legs=legs)
cast.CAST.update(leo=P_("#eec7a6", "#12a5a0", "#0d8481", "#33415e", "#eafffb"), gus=P_("#f3cfb4", "#7a4fe0", "#6440c0", "#e3dccb", "#ffd23a"), dex=P_("#c08a62", "#ef6a2c", "#cc5520", "#3a3f4c", "#2a2e3a"))
HAIR = dict(leo=(("#8a5a1c", "#d8a03c", "#ffe49a"), "swoop"), gus=(("#6a1c08", "#c04a16", "#ff9a4c"), "fringe"), dex=(("#07060a", "#1d1a24", "#6a6478"), "quiff"))
_d0 = VW.dress
def dress(r):
    _d0(r)
    if r.who in HAIR: toon_look.hair(r, *HAIR[r.who])
    for o in r.objs:
        if o.type == "MESH" and o is not r.hair and o.parent in (r.aR, r.aL, r.body, r.lL, r.lR): [cine_look.cloth(s.material) for s in o.material_slots]
VW.dress = dress; cast.block_face = toon_look.face
VW.MOOD["sunny"] = dict(hor="#a8e4f6", top="#1f86d6", amb=.62, sun=("#fff0d2", 5.0, (.5, .45, -.6)), fog=("#a8dcf0", 90, 480, .5), key=("#fff4e6", .55), rim=("#ffffff", 1.8)); VW.SETMOOD["school"] = "sunny"
