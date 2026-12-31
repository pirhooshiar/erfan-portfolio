# Gus sold the Earth: look test
import sold_world
FACES = dict(gus=("goofy", "happy"), leo=("shout", "dead"), dex=("angry", "yell"))
SH = dict(fstop=9)
@shot("a_three", 0.0, "school")
def _(t, T): act("gus", SX, -6.4, 0, t, dict(aL=(20, 12, 0), aR=(26, 12, 0)), "goofy"); act("leo", SX - 2.35, -4.0, 14, t, dict(aR=(10, 10, 0), aL=(10, 6, 0)), "shout"); act("dex", SX + 2.35, -4.0, -14, t, dict(aL=(10, 6, 0), aR=(8, 6, 0)), "angry"); push(t, T, (SX, -17.4, 5.8), (SX, -17.0, 5.8), (SX, -5, 3.6), 40, **SH)
@shot("b_gus", 2.0, "school")
def _(t, T): act("gus", SX, -6, -14, t, dict(aL=(70, 6, 0), aR=(12, 12, 0)), "happy"); push(t, T, (SX - 1.1, -12.4, 5.4), (SX - 1.0, -12.2, 5.4), (SX + .1, -6, 3.75), 40, fstop=4)
@shot("c_dex", 4.0, "school")
def _(t, T): act("dex", SX, -6, 6, t, dict(aL=(24, 34, 0), aR=(24, 34, 0)), "yell"); push(t, T, (SX + .6, -10.4, 5.3), (SX + .5, -10.2, 5.3), (SX, -6, 4.05), 42, fstop=4)
@shot("d_leo", 6.0, "school")
def _(t, T): act("leo", SX, -6, -4, t, dict(aL=(150, 22, 0), aR=(150, 22, 0)), "shout"); push(t, T, (SX - .3, -12.3, 5.5), (SX - .25, -12.1, 5.5), (SX, -6, 3.7), 40, fstop=4)
