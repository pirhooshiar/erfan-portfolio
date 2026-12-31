# Huss, video 2: locked in, found, and a giant hand takes him (23.6 s). A cut on nearly every phrase, a new face every half second. The torn paper, red/blue police light and captions come later (assemble_hus.py).
import hus_world, real_sets
from hus_world import QX, grab
TX_ = TX
FACES = dict(hus=("angry", "shout", "shout+t", "yell", "yell+t", "panic", "panic+t", "scared", "scared+t", "grin", "smile", "goofy", "goofy+t", "blank", "awe", "sad", "sad+t", "happy", "happy+t", "confused", "confused+t", "scared+l", "scared+r", "dead"))
SN_ = math.sin
def EACH(*a): real_sets.shine(); grab(QX, 0, -40)
def pop(t, a=.18, d=.16): return a * math.exp(-t / d) * math.cos(t * 26)
def talk(t, *seq):
    for u, a in seq:
        if t < u: break
    return a if int(t * 8.5) % 2 == 0 else (a + "+t" if a in ("shout", "yell", "panic", "scared", "goofy", "sad", "happy", "confused") else a)
def H_(t, pose, face, x=0, y=0, rot=0, z=0): X["hussdoor"].rotation_euler = (0, 0, 0); act("hus", QX + x, y, rot, t, pose, face, z=z)
def near(t, T, dx=0, dz=0, d0=8.0, d1=6.8, tz=4.45, lens=54, tx=0): push(t, T, (QX + dx, -d0, 5.0 + dz), (QX + dx * .6, -d1, 4.95 + dz * .7), (QX + tx, 0, tz), lens, fstop=2.5)
HELP = dict(H_=("hus",))
def TALK(name, t0, pose, faces, cam, rot=0):  # one plain talking shot: pose(t) -> dict, faces as in talk(), cam = arguments of near()
    def f(t, T): p = dict(pose(t)); p["dz"] = p.get("dz", 0) + pop(t); H_(t, p, talk(t, *faces), rot=rot); near(t, T, *cam)
    shot(name, t0, "hide")(f)
def wig(t, w, a, k=0): return a * SN_(t * w + k)
@shot("a_town", 0.00, "hide")
def _(t, T): H_(t, {}, "blank"); near(t, T)  # never seen: the city loop is laid over it in assemble_hus.py
@shot("b_rip", 1.24, "hide")
def _(t, T):  # he pulls the paper apart
    k = ez(min(1, t / .42)); s = SN_(t * 46) * (1 - k); H_(t, dict(aL=(92 + 4 * s, -34 + 92 * k, 0), aR=(92 - 4 * s, -34 + 92 * k, 0), lean=(10 - 12 * k, 0, 3 * s), head=(-6 * k, 0, 4 * SN_(t * 17)), dz=.06 * SN_(t * 40)), "angry" if t < .14 else "yell" if t < .46 else talk(t, (9, "shout"))); near(t, T, .3, .1, 7.4, 6.6)
TALK("b2_here", 2.10, lambda t: dict(aL=(160 + wig(t, 20, 14), 26, 0), aR=(20, 12, 0), head=(0, 0, wig(t, 10, 8))), ((.3, "happy"), (9, "goofy")), (-1.4, .2, 7.6, 7.0), rot=-10)
@shot("c_orig", 2.74, "hide")
def _(t, T): k = ez(min(1, t / .22)); H_(t, dict(aL=(74 * k, -46 * k, 0), aR=(74 * k, -46 * k, 0), lean=(-5, 0, 0), head=(-8, 0, 5 * SN_(t * 8)), dz=pop(t)), "grin" if t < .26 else talk(t, (9, "shout"))); push(t, T, (QX + 1.0, -8.2, 4.4), (QX + .4, -5.9, 4.2), (QX, 0, 3.9), 54, fstop=2.5)
for i_, (n_, t_, f_, dx_, a_) in enumerate((("d_hus1", 3.60, "yell", -1.6, 14), ("d_hus2", 3.82, "goofy", 1.7, -14), ("d_hus3", 4.02, "panic", -.6, 10), ("d_hus4", 4.57, "shout", 0, 0))):
    def _f(t, T, f=f_, dx=dx_, a=a_, i=i_): s = 1 if i % 2 else -1; H_(t, dict(aL=(150 if s > 0 or i == 3 else 40, 26, 0), aR=(150 if s < 0 or i == 3 else 40, 26, 0), head=(-8, 0, a), lean=(0, 0, a * .4), dz=pop(t, .3)), f if t < .26 else "smile" if i == 3 and t > .36 else f); near(t, T, dx, -.2 * i, 7.2 - i * .75, 6.6 - i * .8, 4.5)
    shot(n_, t_, "hide")(_f)
# he tells it straight
TALK("e_listen", 5.02, lambda t: dict(aR=(70, -30, 0), aL=(24, 10, 0), lean=(12, 0, 0), head=(4, wig(t, 5, 8), 4)), ((.36, "shout"), (9, "scared")), (1.0, .1, 7.2, 6.6))
TALK("e1_locked", 5.56, lambda t: dict(aL=(60, 40, 0), aR=(60, 40, 0), head=(0, 26 if t < .3 else -26, 0), dz=.04 * abs(SN_(t * 18))), ((9, "scared"),), (-1.2, .3, 8.4, 7.8))
TALK("e2_twenty", 6.22, lambda t: dict(aL=(118 + wig(t, 24, 12), 8, 0), aR=(118 - wig(t, 24, 12), 8, 0), head=(0, 0, wig(t, 14, 6))), ((9, "panic"),), (-.8, 0, 6.2, 5.6))
TALK("f_first", 7.34, lambda t: dict(aR=(76, -48, 0), aL=(76, -48, 0), lean=(-3, 0, 0), head=(-5, 0, wig(t, 9, 5))), ((.42, "sad"), (9, "shout")), (1.0, 0, 7.0, 6.2))
TALK("f2_town", 8.26, lambda t: dict(aL=(100, 60 + wig(t, 12, 12), 0), aR=(100, 60 - wig(t, 12, 12), 0), head=(0, 0, wig(t, 11, 8)), lean=(4, 0, wig(t, 11, 4))), ((.7, "confused"), (9, "goofy")), (-1.3, .2, 8.0, 7.4))
TALK("f3_copy", 9.00, lambda t: dict(aL=(70, 20, 0), aR=(70, 20, 0), lean=(9, 0, 0), head=(5, 0, wig(t, 32, 4))), ((9, "yell"),), (.6, -.1, 6.4, 5.2))
TALK("g_rid", 10.24, lambda t: dict(aL=(64, -28 + wig(t, 14, 8), 0), aR=(64, -28 - wig(t, 14, 8), 0), head=(4, wig(t, 6, 8), 0), lean=(6, 0, 0)), ((.6, "scared"), (9, "panic")), (-1.0, .1, 7.2, 6.4))
TALK("g2_real", 11.02, lambda t: dict(aL=(20, 10, 0), aR=(78, -44, 0), head=(-4, 0, wig(t, 10, 5))), ((.35, "shout"), (9, "sad")), (.9, 0, 6.8, 6.2))
TALK("g3_me", 11.64, lambda t: dict(aL=(156, 30, 0), aR=(156, 30, 0), head=(-10, 0, wig(t, 44, 3)), dz=pop(t, .14)), ((9, "yell"),), (0, -.3, 5.4, 4.3, 4.6, 56))
TALK("h_please", 12.42, lambda t: dict(aL=(88, -42, 0), aR=(88, -42, 0), head=(4, 0, wig(t, 4, 9)), lean=(8, 0, 0)), ((.5, "sad"), (9, "scared")), (-1.0, .2, 7.6, 6.8))
TALK("h2_only", 13.66, lambda t: dict(aR=(92 + wig(t, 12, 4), -6, 0), aL=(40, 20, 0), head=(2, 0, wig(t, 7, 6)), lean=(6, 0, 0)), ((.45, "happy"), (.9, "sad"), (9, "sad")), (.8, 0, 6.6, 5.4))
@shot("i_wait", 15.10, "hide")
def _(t, T): k = ez(min(1, max(0, t - .3) / .25)); H_(t, dict(aL=(70, 14, 0), aR=(70, 14, 0), head=(0, -34 * k, 0)), "blank" if t < .3 else "scared+r"); push(t, T, (QX - .4, -7.6, 5.0), (QX - .1, -6.4, 4.9), (QX + .3, 0, 4.4), 54, fstop=3)
@shot("j_door", 16.14, "hide")
def _(t, T):  # the door jumps on its hinges
    k = abs(SN_(t * 23)) * math.exp(-((t * 2.2) % 1) * 3); X["hussdoor"].rotation_euler = (math.radians(3.6) * k, 0, math.radians(1.8) * k * SN_(t * 60)); push(t, T, (QX + 1.6, -4.4, 4.3), (QX + 3.0, .6, 4.2), (QX + 4.4, 9, 3.7), 52, fstop=4)
TALK("j2_turn", 16.80, lambda t: dict(aL=(100, 4, 0), aR=(100, 4, 0), head=(2, -34 * (1 - ez(min(1, t / .3))), wig(t, 38, 4))), ((.22, "scared+r"), (.5, "awe"), (9, "scared+r")), (.2, -.1, 6.8, 5.6))
TALK("k_ohno", 17.62, lambda t: dict(aL=(74, -18, 0), aR=(74, -18, 0), head=(4, 0, wig(t, 5, 6))), ((.42, "sad"), (9, "scared")), (-.9, 0, 6.6, 6.0))
TALK("k2_found", 18.20, lambda t: dict(aL=(156 + wig(t, 34, 8), 30, 0), aR=(156 - wig(t, 34, 8), 30, 0), head=(-8, 0, wig(t, 40, 3))), ((9, "panic"),), (.3, -.2, 6.6, 5.0, 4.5, 56))
UP = lambda t, w=20: dict(aL=(158 + wig(t, w, 12), 26, 0), aR=(158 - wig(t, w, 12), 26, 0))
GX, GY = -.5, .5  # where he stands when it takes him
RT = math.degrees(math.atan2(-(4.6 - GX), 9 - GY))  # the arm points back at the door
def OPEN(): X["hussdoor"].rotation_euler = (math.radians(88), 0, 0)
@shot("l_hand", 19.04, "hide")
def _(t, T):  # the door is gone; the hand shoots out of the dark, over his head, wide open
    k = min(1, t / .50) ** 1.3; bx, by = QX + 4.6, 9.0; s = SN_(t * 26); H_(t, dict(aL=(70 + 34 * s, 40, 0), aR=(70 - 34 * s, 40, 0), lL=(26 * s, 0, 0), lR=(-26 * s, 0, 0), head=(-4, -16 * min(1, t / .2), 6 * s), lean=(8, 0, 0)), "scared+l" if t < .16 else talk(t, (9, "panic")), x=GX - .3, y=GY - .4); OPEN()
    grab(bx + (QX + GX + .3 - bx) * k, by + (GY + 1.2 - by) * k, 3.4 + 3.6 * k ** .8, RT * .9, .02 + .10 * SN_(t * 16) ** 2, .12, 1.25); push(t, T, (QX - 1.2, -12.2, 5.0), (QX - 1.0, -11.2, 4.9), (QX + .3, 2, 4.9), 58, fstop=8)
@shot("m_grip", 19.56, "hide")
def _(t, T):  # it closes round him and lifts him off the floor
    c = min(1, t / .13); u = ez(min(1, max(0, t - .12) / .4)); sh = .10 * SN_(t * 44) * (t > .13); H_(t, dict(UP(t, 26), lL=(24 * SN_(t * 24), 0, 0), lR=(-24 * SN_(t * 24), 0, 0), head=(-8, 0, 8 * SN_(t * 30))), "yell" if t < .5 else talk(t, (9, "shout")), x=GX + sh, y=GY, z=1.1 * u)
    OPEN(); grab(QX + GX + sh, GY + .05, 2.42 + 1.1 * u, RT * .35, .25 + .75 * c); push(t, T, (QX - 1.2, -9.8, 4.9), (QX - .8, -8.6, 5.1), (QX + GX + .2, 0, 3.9 + .7 * u), 57, fstop=4)
@shot("n_help", 20.44, "hide")
def _(t, T):  # he reaches for us, then it rips him away through the door
    u = max(0, t - .44) / .40; k = min(1, u) ** 2.1; x, y = GX + (4.55 - GX) * k, GY - .8 + (12.0 - GY + .8) * k; z = 1.1 - .7 * k; sh = .06 * SN_(t * 50); a = 8 * SN_(t * 22); H_(t, dict(aL=(104 + a, 24, 0), aR=(104 - a, 24, 0), lL=(30 * SN_(t * 20), 0, 0), lR=(-30 * SN_(t * 20), 0, 0), head=(-6, 0, 5 * SN_(t * 34))), "yell", x=x + sh, y=y, rot=RT * k * .6, z=z)
    OPEN(); grab(QX + x + sh, y + .05, 2.42 + z, RT * (.35 + .65 * k), 1.0); push(t, T, (QX - .8, -8.8, 5.2), (QX - .3, -8.4, 5.0), (QX + GX + .3 + 2.6 * k, 0, 4.7 - .8 * k), 59, fstop=5)
@shot("o_shut", 21.34, "hide")
def _(t, T):  # the door slams shut behind them; nobody here
    k = min(1, (t / .12)) ** 2; X["hussdoor"].rotation_euler = (0, 0, 0) if t > .12 else (0, 0, math.radians(-70 * (1 - k))); w = .09 * math.exp(-max(0, t - .12) * 9) * SN_(t * 70) * (t > .12); push(t, T, (QX - 1.0 + w, -10.6, 5.3 + w), (QX - .2 + w, -8.6, 5.1 + w), (QX + 2.4, 3, 4.0), 58, fstop=5)
