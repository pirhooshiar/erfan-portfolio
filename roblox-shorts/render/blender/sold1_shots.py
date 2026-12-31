# Mikey sold the Earth: the first eight seconds, moving (fast cuts, a new face every few words)
import sold_world, real_sets
from real_sets import HX
FACES = dict(mikey=("goofy", "happy", "goofy+t", "happy+t", "smile", "grin", "awe", "blank"), trevor=("shout", "yell", "angry", "shout+t", "yell+t", "panic", "scared"), franklin=("shout", "shout+t", "yell", "yell+t", "scared", "panic", "annoyed", "dead"))
SN_ = math.sin
def EACH(*a): real_sets.shine(); X["sand"].location = (HX, 0, -40)
def talk(t, *seq):  # (until, open face, closed face) ...: the mouth opens and shuts about eight times a second, the face itself changes with the words
    for u, a, b in seq:
        if t < u: return a if int(t * 8.5) % 2 == 0 else b
    return seq[-1][1]
def run(t, ph=0, k=1.0): s = SN_(t * 15 + ph); return dict(lL=(46 * s * k, 0, 0), lR=(-46 * s * k, 0, 0), aL=(158 + 16 * s, 46, 0), aR=(158 - 16 * s, 46, 0), dz=.30 * abs(SN_(t * 15 + ph + .8)), lean=(6, 3 * s, 0), head=(0, 0, 7 * s))
def pop(t, a=.16, d=.18): return a * math.exp(-t / d) * math.cos(t * 26)  # a quick bounce on the cut
def hold(who, side="R"): h = R[who].hand(side); X["sand"].location = (h.x, h.y - .35, h.z + .15); X["sand"].rotation_euler = (.25, .12, .15)
@shot("a_hook", 0.0, "shall")
def _(t, T): act("franklin", HX, 0, 4 * SN_(t * 7), t, dict(aL=(150 + 14 * SN_(t * 17), 24, 0), aR=(150 - 14 * SN_(t * 17), 24, 0), dz=.1 * abs(SN_(t * 12)), head=(-6, 0, 5 * SN_(t * 11))), talk(t, (9, "shout", "shout+t"))); act("mikey", HX + 2.7, 3.4, -16, t, dict(aR=(110 + 25 * SN_(t * 13), 10, 0)), "goofy"); act("trevor", HX - 2.8, 3.4, 16, t, dict(aL=(120, 20, 0), aR=(120, 20, 0), dz=.2 * abs(SN_(t * 14))), "yell"); push(t, T, (HX - .7, -8.6, 5.2), (HX - .4, -7.2, 5.1), (HX, 0, 4.35), 56, fstop=3)
@shot("b_run", 0.82, "shall")
def _(t, T):
    for i, (w, x, f) in enumerate((("trevor", -2.9, "shout"), ("franklin", 0, "panic"), ("mikey", 2.9, "happy"))): act(w, HX + x, 17 - t * 7.4 + (i == 1) * 2.0, 3 * SN_(t * 9 + i), t, run(t, i * 2.0), talk(t + i * .06, (9, f, f if w == "franklin" else f + "+t")))
    X["key"] = 1.7; push(t, T, (HX - 1.2, -6.5, 4.4), (HX - .5, -8.5, 4.6), (HX, 9 - t * 3, 4.0), 56, fstop=5)
@shot("c_mikey", 2.2, "shall")
def _(t, T): act("mikey", HX, 0, -10 + 5 * SN_(t * 5), t, dict(aR=(118 + 24 * SN_(t * 14), 14, 0), aL=(18, 12, 0), dz=.08 * abs(SN_(t * 9)) + pop(t), head=(0, 6, 8 * SN_(t * 6))), [(0, "smile"), (.45, "goofy"), (.95, "grin")]); push(t, T, (HX - 2.0, -8.4, 5.1), (HX - 1.2, -7.0, 5.0), (HX + .1, 0, 4.4), 54, fstop=2)
@shot("d_earth", 3.42, "shall")
def _(t, T): act("franklin", HX, 0, 5, t, dict(aL=(60, 40, 0), aR=(60, 40, 0), head=(-8, 0, 4 * SN_(t * 34)), dz=pop(t)), "yell"); push(t, T, (HX + .8, -5.6, 5.4), (HX + .4, -3.9, 5.1), (HX, 0, 4.7), 56, fstop=2)
@shot("e_sand", 4.0, "shall")
def _(t, T): act("mikey", HX, 0, 6, t, dict(aR=(92 + 6 * SN_(t * 8), -8, 0), aL=(16, 12, 0), head=(4, -8, 5 * SN_(t * 7)), dz=pop(t)), [(0, "awe"), (.5, "goofy")]); hold("mikey"); push(t, T, (HX - 1.3, -8.6, 5.2), (HX - 1.5, -7.6, 5.1), (HX - .75, -.6, 4.2), 56, fstop=3)
@shot("f_cheese", 5.14, "shall")
def _(t, T): act("mikey", HX, 0, -6, t, dict(aR=(104 + 8 * SN_(t * 12), 4, 0), aL=(70, 26, 0), lean=(8, 0, 4 * SN_(t * 7)), head=(0, 0, 9 * SN_(t * 7)), dz=pop(t)), talk(t, (.5, "happy", "happy+t"), (9, "goofy", "goofy+t"))); hold("mikey"); push(t, T, (HX + .6, -8.2, 5.1), (HX + .2, -7.0, 5.1), (HX - .7, 0, 4.4), 56, fstop=2.5)
@shot("g_planet", 6.16, "shall")
def _(t, T): act("trevor", HX, 0, -3, t, dict(aL=(158 + 10 * SN_(t * 30), 26, 0), aR=(158 - 10 * SN_(t * 30), 26, 0), head=(-8, 0, 4 * SN_(t * 40)), dz=pop(t) + .05 * SN_(t * 38)), talk(t, (.5, "yell", "yell+t"), (9, "shout", "shout"))); act("franklin", HX + 3.0, 3.6, -14, t, dict(aL=(120, -20, 0)), "dead"); push(t, T, (HX - .6, -8.0, 5.2), (HX - .2, -4.6, 5.0), (HX, 0, 4.5), 56, fstop=2.5)
@shot("h_please", 7.2, "shall")
def _(t, T): act("mikey", HX + .3, 0, 8, t, dict(aL=(40 + 20 * min(1, t * 6), 34, 0), aR=(40 + 20 * min(1, t * 6), 34, 0), head=(0, 10, 10 * SN_(t * 5)), dz=pop(t)), talk(t, (.8, "happy", "smile"), (9, "grin", "grin"))); act("trevor", HX - 2.5, 1.6, 34, t, dict(aL=(30, 10, 0), aR=(70, 10, 0), head=(0, 0, 3 * SN_(t * 30))), "angry"); push(t, T, (HX - .6, -9.8, 5.2), (HX - .4, -8.8, 5.1), (HX - .25, 0, 4.3), 56, fstop=3)
