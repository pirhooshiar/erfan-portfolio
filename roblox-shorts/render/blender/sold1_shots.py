# Gus sold the Earth: look test
import sold_world
FACES = dict(gus=("goofy", "happy", "confused"), leo=("shout", "panic", "dead"), dex=("angry", "shout", "annoyed"))
SH = dict(fstop=9)
@shot("a_three", 0.0, "school")
def _(t, T): act("gus", SX, -6.4, 0, t, dict(aL=(24, 30, 0), aR=(74, 0, 6)), "goofy"); act("leo", SX - 2.9, -4.6, 24, t, dict(aR=(20, 24, 0), aL=(96, 0, 10)), "shout"); act("dex", SX + 2.9, -4.4, -24, t, dict(aL=(20, 26, 0), aR=(130, 0, 22)), "angry"); push(t, T, (SX, -15.8, 4.6), (SX, -15.2, 4.6), (SX, -4, 4.0), 34, **SH)
@shot("b_gus", 2.0, "school")
def _(t, T): act("gus", SX, -6, -8, t, dict(aL=(60, 36, 0), aR=(120, 20, 0)), "happy" if t < 1 else "confused"); push(t, T, (SX - .5, -11.9, 4.5), (SX - .4, -11.5, 4.5), (SX, -6, 4.35), 32, fstop=5)
@shot("c_dex", 4.0, "school")
def _(t, T): act("dex", SX, -6, 8, t, dict(aL=(74, 36, 0), aR=(74, 36, 0)), "shout" if t < 1 else "annoyed"); push(t, T, (SX + .4, -11.7, 4.4), (SX + .3, -11.4, 4.4), (SX, -6, 4.35), 32, fstop=5)
@shot("d_leo", 6.0, "school")
def _(t, T): act("leo", SX, -6, -6, t, dict(aL=(120, 10, 14), aR=(120, 10, 14)) if t < 1 else {}, "panic" if t < 1 else "dead"); push(t, T, (SX - .4, -11.7, 4.4), (SX - .3, -11.4, 4.4), (SX, -6, 4.35), 32, fstop=5)
