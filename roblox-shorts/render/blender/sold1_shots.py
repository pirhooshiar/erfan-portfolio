# Gus sold the Earth: look test in the school hallway
import sold_world, real_sets
from real_sets import HX
FACES = dict(gus=("goofy", "happy"), leo=("shout", "dead"), dex=("angry", "yell"))
EACH = lambda *a: real_sets.shine()
@shot("a_three", 0.0, "shall")
def _(t, T): X["key"] = 1.9; act("gus", HX, -.6, 0, t, dict(aL=(20, 12, 0), aR=(14, 14, 0)), "goofy"); act("leo", HX - 2.7, 1.0, 12, t, dict(aR=(150, 16, 0), aL=(10, 6, 0), lL=(18, 0, 0), lR=(-14, 0, 0)), "shout"); act("dex", HX + 2.7, 1.0, -14, t, dict(aL=(10, 6, 0), aR=(14, 10, 0)), "angry"); push(t, T, (HX - 1.2, -17.2, 6.3), (HX - 1.1, -17.0, 6.3), (HX, 0, 3.8), 58, fstop=5)
@shot("b_gus", 2.0, "shall")
def _(t, T): act("gus", HX, 0, -10, t, dict(aL=(84, 8, 0), aR=(12, 12, 0)), "goofy"); push(t, T, (HX - 2.2, -8.6, 5.0), (HX - 2.1, -8.5, 5.0), (HX + .2, 0, 4.4), 56, fstop=2)
@shot("c_dex", 4.0, "shall")
def _(t, T): act("dex", HX, 0, 6, t, dict(aL=(24, 20, 0), aR=(24, 20, 0)), "yell"); push(t, T, (HX + 1.4, -6.6, 5.3), (HX + 1.3, -6.5, 5.3), (HX, 0, 4.4), 54, fstop=2)
@shot("d_leo", 6.0, "shall")
def _(t, T): act("leo", HX, 0, -4, t, dict(aL=(150, 22, 0), aR=(150, 22, 0)), "shout"); push(t, T, (HX - 1.2, -9.0, 5.2), (HX - 1.1, -8.9, 5.2), (HX, 0, 4.2), 56, fstop=2)
