# Ranked Villain, the hero story, Part 3: the shots, on the clock of the voice (143.0 s). t = seconds into the shot, T = its length. Loaded by hero3.py.
# Part 1 and Part 2 shot files are read first (their helpers and scenes); OLD1 keeps the scenes of Part 1, old() puts one on the new clock.
exec(compile(open(PART2).read(), PART2, "exec"), globals()); OLD1 = OLD; SHOTS.clear(); CUTS.clear()
def old(name, t0, new, d=0.0): o = OLD1[name]; SHOTS.append(dict(name=new, t0=t0, set=o["set"], mood=o["mood"], f=Old_(o["f"], d)))
FACES["skye"] = FACES["skye"] + TK("determined", "smile", "sad", "neutral"); FACES["bmilo"] = FACES["bmilo"] + TK("shout"); FACES["dustin"] = FACES["dustin"] + TK("sad", "determined") + ("sad+tear", "scared", "neutral+blink"); FACES["hmilo"] = MF; FACES["vmom"] = FACES["vmom"] + ("shout",)
HELP.update(pair=("bmilo", "dustin"), face_off=("bmilo", "skye"), face_off2=("bmilo", "skye"), hero=("skye",), atglass=("skye", "dustin"), onroof=("bmilo",), nroof=("bmilo",))
def EACH(a):
    if 37.70 <= a < 39.80: nightcity()
def cal_(t, T, n, prev, sx=1): calendar(t, n, prev); push(t, T, (KX2 + .8 * sx, -13.5, 7.4), (KX2 + .6 * sx, -12.7, 7.4), (KX2, 5, 7.6), 23, fstop=9, hit=[(.36, .06)])
def says(e, a, b, rest=None): return talk(e) if a - .04 <= X["abs"] <= b + .06 else (rest or e)
def hand(r, s="R", dy=-.35, dz=.5): h = r.hand(s); return (h.x + (.1 if s == "R" else -.05), h.y + dy, h.z + dz)
def eyeglow(r, k=1.0):  # his eyes burn purple: two small lights sit on the painted eyes
    for n, sx in (("eyeL", 1), ("eyeR", -1)): use(n); p = hp(r, (sx * .185, -.635, 4.72)); at(X[n], tuple(p), tuple(math.degrees(q) for q in r.head.matrix_world.to_euler()), max(.001, k))
WY = 60.0  # the wall stands across the end of the street
ARMS = dict(aL=(8, 14, 0), aR=(8, 14, 0))
# ================================================================= the giants listen to him (0 - 8.54)
@shot("a01_giants", 0.0, "vision")
def _(t, T):  # frame one: his face, big and bright; a giant behind him goes down on one knee
    X["key"] = 1.9; X["rimk"] = 1.5; giant(VX + .6, RY_ + 17, 0, t, s=1.5, kneel=ez((t - .42) / .6), which="g1", head=(16, 0, 0)); march(3 + .2 * t, y0=0); r = onroof(t, 3, do(t, dict(ARMS, head=(2, 0, 0)), (.5, "pose", dict(head=(-3, 0, 4)))), talk("determined"), b=False, lv=5)
    eyeglow(r, 1.15); push(t, T, (VX + .3, RY_ - 5.2, RZ + 4.0), (VX + .2, RY_ - 4.7, RZ + 4.0), (VX + .1, RY_, RZ + 4.85), 25, fstop=11, hit=[(.95, .14)], tr=1)
@shot("a02_listen", 1.56, "vision")
def _(t, T):  # every one of them, on one knee, in front of one kid
    kneelall(t, -.6, y0=-50, walked=0); X["key"] = 1.2; X["wind"] = 24; mi(VX, 4, 180, t, dict(ARMS, head=(-10, 0, 0)), lv=7, b=False, cloak=True); push(t, T, (VX + 1.8, -13, 4.2), (VX + 1.6, -12, 4.4), (VX, 24, 7.4), 23, fstop=11)
@shot("a03_scariest", 2.32, "vision")
def _(t, T): folk(t, VX, -14, 0, "scared", (.0, "tremble"), (.4, "cower"), sp=.66, head=-16); act("vmom", VX, -11.2, 0, t, do(t, dict(head=(-20, 0, 0)), (.5, "flinch")), "scared"); push(t, T, (VX + 1.0, -26.6, 7.4), (VX + .9, -26.0, 7.3), (VX, -13, 3.9), 27, fstop=9)
@shot("a04_me", 3.76, "vision")
def _(t, T):  # that's me
    s = 1.18; X["key"] = 1.8; march(4 + .2 * t, y0=-14); r = onroof(t, 0, do(t, dict(ARMS, head=(14, 0, 0)), (.12, "pose", dict(head=(-2, 0, 0))), (s, "nod", dict(a=5))), [(0, talk("determined")), (s + .1, "grin")], b=dict(k=.62, age=t - s) if t > s else False, lv=6); eyeglow(r); push(t, T, (VX + .3, RY_ - 7.4, RZ + 4.6), (VX + .3, RY_ - 6.7, RZ + 4.6), (VX, RY_, RZ + 5.1), 28, fstop=7, hit=[(s, .09)])
@shot("a05_hundred", 5.34, "vision")
def _(t, T): march(t + 3, y0=-46); push(t, T, (VX - 3, -44, 13), (VX - 2.6, -42, 12.6), (VX, 60, 17), 24, fstop=11)
@shot("a06_bank", 6.06, "vision")
def _(t, T):  # taller than the houses: one of them walks past, seen from the ground
    giant(VX + 2.5, 26 - 7 * t, 0, t + .3, s=1.75, walk=1.5); march(t + 5, y0=-4); [puff((VX + 2 + q, 22 - 7 * t, .4), (t + .3) % .66, 4) for q in (-3, 3)]; push(t, T, (VX - 3.4, -10, 1.8), (VX - 3.2, -9.2, 1.9), (VX + 1.4, 22, 14.5), 21, fstop=11, hit=[(.35, .2)])
@shot("a07_sixty", 6.98, "cal")
def _(t, T): cal_(max(0, t - .3), T, 60, 61)
# ================================================================= who he was, who he is (8.54 - 16.90)
@shot("b01_milo", 8.54, "vision")
def _(t, T): X["key"] = 1.7; march(6 + .2 * t, y0=-22); onroof(t, 8, say(do(t, ARMS), tw(8.5, 9.4)), talk("neutral"), b=False, lv=4); push(t, T, (VX + 1.6, RY_ - 8.2, RZ + 4.5), (VX + 1.5, RY_ - 7.6, RZ + 4.5), (VX, RY_, RZ + 4.6), 32, fstop=6)
old("a01_one", 9.50, "b02_hero")
old("q03_villain", 11.00, "b03_villain", .5)
@shot("b04_screams", 12.40, "town")
def _(t, T):  # they scream ... and the smoke jumps up
    X["mood2"] = ("dusk", .5); s = 1.38; g = ez((t - s) / .3); mi(TX, 9.6, 0, t, do(t, ARMS, (s, "pose", dict(aL=(34, 44, 0), aR=(34, 44, 0), head=(-6, 0, 0)))), [(0, "neutral"), (s, "grin")], lv=3 + 7 * g, pop=t - s if t > s else 9.0, cloak=True, b=False); X["wind"] = 26 * g; scream(t, TX, 5.4, s0=.9, sp=.86); push(t, T, (TX + .9, -8.6, 3.6), (TX + .8, -7.8, 3.7), (TX, 8, 4.7), 25, fstop=8, hit=[(s, .1)])
@shot("b05_guy", 14.42, "hall", "hall_n")
def _(t, T):  # a shape in the warm light of the door
    at(use("hallback"), (0, 0, 0)); hdoor(1); X["rimc"] = ("#ffb060", 1.6); dd(0, -25 + 2.0 * t, 180, t, walk(t, 1.4, 16, 6, 2), "neutral", b=False, lv=1.4, live=False); push(t, T, (1.2, -10.6, 3.8), (1.0, -11.4, 3.8), (0, -24, 4.4), 28, fstop=8)
@shot("b06_friend", 15.82, "hall", "hall_n")
def _(t, T): at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.25; dd(0, -14, 180, t, do(t, dict(ARMS, head=(8, 0, 0)), (.2, "pose", dict(head=(-2, 0, 6)))), [(0, "neutral"), (.25, "smile")], b=dict(k=.66, age=t - .36) if t > .36 else False, lv=1.05); push(t, T, (.8, -6.4, 4.8), (.7, -7.0, 4.8), (0, -14, 5.0), 31, fstop=4)
# ================================================================= why he did it (16.90 - 48.36)
def pair(t, pm, fm_, pd, fd, dx=0.0, lm=4): at(use("hallback"), (0, 0, 0)); hdoor(1); return mi(1.7, -4, 158, t, pm, fm_, b=False, lv=lm), dd(-1.7 + dx, -4.6, -158, t, pd, fd, b=False, lv=1.05)
@shot("c01_why", 16.90, "hall", "hall_n")
def _(t, T): X["key"] = 1.2; pair(t, dict(ARMS, head=(4, 18, 0)), "worried", say(do(t, ARMS), tw(16.9, 17.6)), says("smile", 16.9, 17.6)); push(t, T, (.4, 6.4, 4.7), (.3, 5.7, 4.7), (0, -5, 4.75), 29, fstop=8)
old("b05_9000", 18.50, "c02_ten", -.02)
@shot("c03_warm", 22.00, "hall")
def _(t, T):  # he holds them out, proud, for one second
    screen("WARM\nHANDS", "blue", size=1.3); du(0, P[1], 0, t, do(t, dict(aL=(62, -6, 0), aR=(62, -6, 0), head=(16, 0, 0)), (.4, "pose", dict(aL=(72, 18, 0), aR=(72, 18, 0), head=(-3, 0, 0)))), [(0, "neutral+d"), (.4, "smile")], z=P[2], lv=1.3, b=False); push(t, T, (1.0, -3.6, 4.4), (.9, -3.1, 4.4), (0, 4.6, 5.0), 30, fstop=5)
old("b07_laugh", 23.00, "c04_laugh")
SKYRED = lambda k: X.__setitem__("mood2", ("vision", k))
@shot("c05_showed", 24.10, "hall")
def _(t, T):  # everybody left. Only he saw the screen turn red
    SKYRED(.75 * ez(t / .5)); screen("...", "red", pop=t - .2 if t > .2 else None); du(0, -1.0, 180, t, do(t, dict(head=(-12, 0, 0)), (.9, "flinch", dict(up=40, out=20), .4), (1.35, "tremble")), "awe", b=False, lv=.6); X["rimk"] = 1.8; push(t, T, (2.6, -11.6, 3.4), (2.3, -10.8, 3.4), (0, 5, 6.4), 25, fstop=9, hit=[(.9, .05)])
@shot("c06_redsky", 25.76, "vision")
def _(t, T): march(t + 2, y0=-30); push(t, T, (VX + 5.2, 6, 3.0), (VX + 4.8, 7.2, 3.2), (VX - 4, 62, 14), 24, fstop=11, hit=[(.4, .1)])
@shot("c07_giants", 26.62, "hall")
def _(t, T): SKYRED(.7); X["key"] = 1.4; du(0, 0, 0, t, do(t, dict(head=(-8, 0, 0)), (.0, "tremble")), [(0, "awe"), (.4, "scared")], b=False, lv=.4); X["wind"] = 10; med(t, T, 0, 0, 0, 4, d=5.8, h=4.2, tz=4.3, lens=34, fstop=3)
@shot("c08_told", 27.40, "corr")
def _(t, T):  # he told Milo. Milo grins at him
    du(DX - 1.7, 0, 52, t, say(do(t, dict(aL=(30, 20, 0)), (.15, "pose", dict(aR=(96, 30, 0), aL=(96, 30, 0)))), tw(27.5, 28.3), hand=False), says("sad", 27.4, 28.4, "worried"), b=False, lv=.3); hm(DX + 1.7, 0, -52, t, do(t, {}, (.3, "laugh")), [(0, "smile"), (.3, "happy")], b=False, lv=.25); push(t, T, (DX - .6, -9.6, 4.4), (DX - .5, -9.0, 4.4), (DX, 0, 4.3), 30, fstop=7)
@shot("c09_everybody", 28.50, "hall")
def _(t, T):  # he told everybody
    crowd(t, "happy", (.1, "laugh"), y=-4.6, rot=180); du(0, -11.4, 180 - 180, t, do(t, {}, (.0, "armsup", dict(a=110, out=40))), "worried", b=False, lv=.6) if False else du(0, P[1], 0, t, do(t, {}, (.0, "armsup", dict(a=112, out=40))), says("sad", 28.5, 29.2, "worried"), z=P[2], b=False, lv=.6); push(t, T, (1.2, -17.6, 7.2), (1.1, -16.8, 7.0), (0, 2, 5.0), 27, fstop=9)
@shot("c10_remembered", 29.36, "hall", "hall_n")
def _(t, T): at(use("hallback"), (0, 0, 0)); X["key"] = 1.3; mi(0, -4, 180, t, do(t, dict(ARMS, head=(8, 0, 0)), (.3, "pose", dict(head=(-4, 0, 0)))), [(0, "neutral"), (.3, "awe"), (1.0, "sad")], b=False, lv=3); push(t, T, (.6, 2.0, 4.4), (.5, 1.4, 4.4), (0, -4, 4.45), 33, fstop=3)
@shot("c11_laughed", 30.94, "corr")
def _(t, T):  # the hero with the light in his hands, laughing the loudest
    X['key'] = .8; hm(DX, 0, 0, t, do(t, {}, (.0, "laugh")), "happy", b=dict(k=.6), lv=.3); [act(w, DX + x, 1.8, -x * 8, t, do(t, {}, (.04 * i, "laugh")), "happy", pw=dict(level=0)) for i, (w, x) in enumerate((("kid2", -2.9), ("june", 2.9)))]; push(t, T, (DX + .5, -8.2, 4.5), (DX + .4, -7.6, 4.5), (DX, 0, 4.7), 31, fstop=6)
@shot("d01_always", 31.90, "hall", "hall_n")
def _(t, T): at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.25; dd(-.6, -5, 172, t, say(do(t, dict(ARMS, head=(6, 0, 0)), (.3, "pose", dict(head=(-2, 8, 0)))), tw(31.9, 32.9)), says("determined", 31.9, 32.95), b=False, lv=1.05); push(t, T, (.6, 2.2, 4.5), (.5, 1.6, 4.5), (-.5, -5, 4.5), 32, fstop=4)
@shot("d02_onlysaid", 33.42, "hall", "hall_n")
def _(t, T): X["key"] = 1.2; pair(t, do(t, dict(ARMS, head=(4, 18, 0)), (.3, "flinch", dict(up=20, out=14), .4)), [(0, "worried"), (.3, "awe")], do(t, ARMS, (.1, "shrug", None, .8)), says("sly", 33.4, 34.4, "smile")); push(t, T, (-1.6, 6.2, 4.7), (-1.5, 5.6, 4.7), (0, -5, 4.7), 29, fstop=8)
@shot("d03_somebody", 34.48, "hall", "hall_n")
def _(t, T):  # he points at Milo
    at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.25; mi(2.0, -1.2, 192, t, ARMS, "worried", b=False, lv=4); dd(-.9, -6.4, 160, t, do(t, ARMS, (.25, "point", dict(side="L", up=88, inn=-14))), says("determined", 34.5, 35.95), b=False, lv=1.05); push(t, T, (1.0, 5.6, 5.4), (.9, 5.0, 5.4), (-.5, -6, 4.4), 31, fstop=9)
@shot("d04_warmhands", 36.00, "hall", "hall_n")
def _(t, T):  # two warm hands, open, nobody's afraid of them
    at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.3; r = dd(0, -5, 180, t, do(t, ARMS, (.1, "pose", dict(aL=(76, 2, 0), aR=(76, 2, 0), head=(18, 0, 0))), (1.05, "pose", dict(head=(2, 0, 0)))), [(0, "neutral+d"), (1.0, says("sad", 36.0, 37.6))], b=False, lv=.9); push(t, T, (.6, 2.6, 5.4), (.5, 2.0, 5.3), (0, -4.6, 4.1), 31, fstop=5)
old("i01_night", 37.68, "d05_robot", .5)
old("j03_jump", 38.72, "d06_skye", .15)
old("p04_back", 39.78, "d07_angry", .3)
old("p05_make", 40.80, "d08_glass", .1)
@shot("d09_here", 41.74, "hall", "hall_n")
def _(t, T):  # a whisper at his ear
    at(use("hallback"), (0, 0, 0)); hdoor(1); SKYRED(.25); X["key"] = 1.3; dd(-1.35, -5.6, 170, t, do(t, dict(ARMS, lean=(0, 0, -6), head=(0, -16, 0))), says("sly", 41.7, 43.5), b=False, lv=1.05); mi(.55, -4, 180, t, dict(ARMS, head=(4, 0, 0)), "neutral", b=False, lv=5); push(t, T, (.2, 2.8, 4.5), (.1, 2.2, 4.5), (-.2, -4.6, 4.55), 31, fstop=7)
@shot("d10_kneel", 42.56, "vision")
def _(t, T): kneelall(t, .1, y0=-38, walked=0); X["key"] = 1.2; mi(VX - 2.4, 2, 180, t, dict(ARMS, head=(-10, 0, 0)), lv=7, b=False, cloak=True); X["wind"] = 24; push(t, T, (VX + 2.2, -14, 8.4), (VX + 2.0, -13, 8.2), (VX + .4, 30, 8.0), 22, fstop=11, hit=[(.5, .14)])
@shot("d11_nobody", 43.60, "hall", "hall_n")
def _(t, T):  # it still hurts him
    at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.3; dd(0, -5, 176, t, do(t, dict(ARMS, head=(12, 0, 0)), (1.0, "pose", dict(head=(0, 0, 0)))), says("sad", 43.6, 46.2) if t < 2.0 else "sad+tear", b=False, lv=.9); push(t, T, (.5, 1.6, 4.4), (.4, .8, 4.4), (0, -5, 4.45), 34, fstop=3)
@shot("d12_no", 46.26, "hall", "hall_n")
def _(t, T): at(use("hallback"), (0, 0, 0)); X["key"] = 1.3; mi(0, -4, 180, t, do(t, dict(ARMS, head=(14, 0, 0)), (.1, "shake", dict(a=8, f=9), .6)), [(0, "sad"), (.6, "worried")], b=False, lv=5); push(t, T, (-.6, 1.9, 4.4), (-.5, 1.4, 4.4), (0, -4, 4.45), 33, fstop=3)
@shot("d13_need", 47.18, "hall", "hall_n")
def _(t, T): X["key"] = 1.2; SKYRED(.3 * ez(t)); pair(t, do(t, dict(ARMS, head=(12, 18, 0)), (.3, "pose", dict(head=(-3, 18, 0)))), says("determined", 47.6, 48.3), dict(ARMS), [(0, "neutral"), (.9, "sly")], lm=6); push(t, T, (.5, 6.0, 4.7), (.4, 5.3, 4.7), (0, -5, 4.7), 30, fstop=8)
# ================================================================= fifty: the sun (48.36 - 54.20)
@shot("e01_fifty", 48.36, "cal")
def _(t, T): cal_(t, T, 50, 51)
@shot("e02_sun", 49.30, "town")
def _(t, T):  # one hand up: the sun goes black
    k = ez((t - .3) / .85); X["mood2"] = ("eclipse", k); sun3((TX + 1.5, 72, 34), k, 1.35); X["key"] = 1.1; r = mi(TX - 1.0, 6, 0, t, do(t, ARMS, (.05, "pose", dict(aR=(166, 10, 0), head=(-8, 0, 0)))), [(0, "determined"), (.9, "grin")], lv=5 + 4 * k, b=False, cloak=True); X["wind"] = 22 * k; push(t, T, (TX + .4, -8.0, 2.4), (TX + .3, -7.4, 2.4), (TX, 14, 8.6), 23, fstop=11, hit=[(.9, .08)])
@shot("e03_screamed", 50.90, "town", "eclipse")
def _(t, T): sun3((TX + 1.5, 72, 34), 1, 1.35); X["key"] = 1.15; scream(t, TX, 7, s0=.3, sp=.9); act("vmom", TX, 9.4, 0, t, do(t, {}, (.3, "flinch", dict(up=120, out=20))), "scared"); push(t, T, (TX + .9, -9.6, 3.2), (TX + .8, -8.9, 3.2), (TX, 12, 7.2), 23, fstop=11, hit=[(.7, .07)])
@shot("e04_fire", 52.18, "town", "eclipse")
def _(t, T):  # it burns in his hands
    s = .55; k = ez((t - s) / .25); X["key"] = 1.35; r = mi(TX, 6, 0, t, do(t, dict(aL=(30, 10, 0), aR=(30, 10, 0), head=(18, 0, 0)), (.1, "pose", dict(aL=(80, 6, 0), aR=(80, 6, 0))), (1.2, "pose", dict(head=(2, 0, 0)))), [(0, "neutral"), (s, "awe"), (1.2, "grin")], lv=8, b=False); h = r.hand("R"); fire((h.x, h.y - .1, h.z + .2), t, 1.25 * k); h = r.hand("L"); fire((h.x, h.y - .1, h.z + .2), t + .4, 1.25 * k, "fire2") if "fire2" in X else None; push(t, T, (TX + .5, -1.4, 5.0), (TX + .4, -2.0, 5.0), (TX, 6, 4.4), 31, fstop=6, hit=[(s, .06)])
# ================================================================= forty: the wall (54.20 - 59.90)
@shot("f01_forty", 54.20, "cal")
def _(t, T): cal_(t, T, 40, 41, -1)
@shot("f02_wall", 55.18, "town")
def _(t, T):  # it comes up out of the ground
    k = ez((t - .05) / .8); X["mood2"] = ("dusk", .6); bigwall(TX, 46, k); [puff((TX + q, 43, 1), (t * 1.5 + .2 * i) % .9, 6) for i, q in enumerate((-8, -3, 3, 8))] if t < 1.15 else None; mi(TX - 1.5, 24, 180, t, do(t, ARMS, (.0, "armsup", dict(a=140, out=30))), "determined", lv=3, b=False); X["wind"] = 16; push(t, T, (TX + 1.6, 8, 3.4), (TX + 1.5, 8.8, 3.5), (TX, 46, 9.4), 24, fstop=11, hit=[(.2, .1), (.85, .14)], tr=1)
@shot("f03_safe", 56.46, "town")
def _(t, T):  # Dustin explains it to everybody
    X["mood2"] = ("dusk", .6); bigwall(TX, WY); dd(TX, 47, 0, t, do(t, {}, (.1, "pose", dict(aL=(60, 40, 0), aR=(60, 40, 0)))), says("smile", 56.9, 57.9), b=False, lv=1.05); folk(t, TX, 41, 180, "worried", (.1, "nod"), sp=.8); push(t, T, (TX + .8, 32.4, 6.4), (TX + .7, 33.2, 6.3), (TX, 49, 5.8), 28, fstop=9)
@shot("f04_door", 58.00, "town")
def _(t, T):  # the gate: a kid pushes and pushes; the only handle is on Milo's side
    X["mood2"] = ("dusk", .7); bigwall(TX, WY, rot=180); act("tiny", TX - .8, WY - 1.7, 180, t, do(t, dict(aL=(84, 0, 0), aR=(84, 0, 0), lean=(10 + 4 * math.sin(t * 14), 0, 0))), "worried"); act("kid2", TX + 1.6, WY - 1.8, 180, t, do(t, dict(aL=(84, 0, 0), aR=(84, 0, 0), lean=(12 + 4 * math.sin(t * 14 + 2), 0, 0))), "worried", pw=dict(level=0)); push(t, T, (TX + 2.0, WY - 14, 4.4), (TX + 1.8, WY - 13.2, 4.4), (TX, WY, 5.0), 27, fstop=9)
@shot("f05_myside", 59.06, "town")
def _(t, T):  # the other side: him, and the golden handle
    X["mood2"] = ("dusk", .8); bigwall(TX, WY); r = mi(TX + .4, WY - 3.4, 20, t, do(t, dict(aL=(60, 40, 0)), (.1, "pose", dict(head=(0, 0, 4)))), "neutral", lv=5, b=False); push(t, T, (TX + .6, WY - 12.4, 4.6), (TX + .5, WY - 11.8, 4.6), (TX + .8, WY - 2, 4.8), 30, fstop=7)
# ================================================================= thirty: the mirror (59.90 - 64.56)
@shot("g01_thirty", 59.90, "cal")
def _(t, T): cal_(t, T, 30, 31)
MXX = DX + 4.5
@shot("g02_walked", 60.84, "corr", NN)
def _(t, T): mirror((MXX + 1.4, 2.9, 0), 0, False); mi(MXX - 4.6 + 2.6 * t, .4, 88, t, walk(t, 1.5, 20, 10, 4), "neutral", lv=4, b=False, live=False); push(t, T, (MXX + .2, -12.6, 4.8), (MXX + .3, -12.0, 4.8), (MXX + .2, 2, 4.9), 25, fstop=9)
@shot("g03_nobody", 61.88, "corr", NN)
def _(t, T):  # he stops, turns to it: empty
    mirror((MXX + 1.4, 2.9, 0), 0, False); mi(MXX - .9, .2, 88 + 62 * ez((t - .1) / .3), t, do(t, ARMS, (.4, "take", dict(a=40))), [(0, "neutral"), (.4, "awe")], lv=4, b=False); push(t, T, (MXX + 2.4, -8.6, 4.8), (MXX + 2.2, -8.1, 4.8), (MXX + .5, 2, 4.8), 28, fstop=9)
@shot("g04_shadow", 62.76, "corr", NN)
def _(t, T):  # a shadow, with his number over its head
    k = ez(t / .35); X["key"] = 1.1; mirror((MXX + 1.4, 2.9, 0), 0, t > .06, 1.0); mi(MXX - 1.7, -1.4, 142, t, do(t, dict(ARMS, head=(2, 0, 0)), (.3, "flinch", dict(up=30, out=14), .5)), "awe", lv=5, b=False); push(t, T, (MXX + 1.2, -7.8, 5.4), (MXX + 1.2, -6.8, 5.4), (MXX + 1.2, 2.9, 5.5), 29, fstop=9, hit=[(.1, .06)])
# ================================================================= every night, she is still out there (64.56 - 76.86)
NRY2 = NRY
@shot("h01_night", 64.56, "town", NN)
def _(t, T): lamps(TX, 0, 9); r = sk(TX, 4, 0, t, dict(aL=(158, 6, 0), head=(-10, 0, 0)), "neutral", b=False, lv=0); held(r, t, 2.4); push(t, T, (TX + 4.0, -24, 12.0), (TX + 3.6, -22.6, 11.6), (TX, 8, 4.0), 27, fstop=9)
@shot("h02_skye", 66.10, "town", NN)
def _(t, T): lamps(TX, 0, 9); X["key"] = 1.35; X["wind"] = 6; sk(TX, 4, 4, t, do(t, dict(head=(10, 0, 0)), (.05, "pose", dict(head=(-6, 0, 0)))), [(0, "neutral"), (.15, "determined")], b=False, lv=0); med(t, T, TX, 4, 4, 4, d=6.4, h=4.3, tz=4.4, lens=34, fstop=4)
@shot("h03_none", 66.72, "town", NN)
def _(t, T): lamps(TX, 0, 9); X["key"] = 1.25; s = .72; sk(TX, 4, 0, t, do(t, dict(aR=(60, 14, 0)), (.0, "shake", dict(a=9), .5)), "sad", b=dict(col="grey", k=.7) if t < s else False, lv=0); push(t, T, (TX - 1.0, -7.4, 4.8), (TX - .9, -6.8, 4.8), (TX, 4, 5.0), 29, fstop=6)
@shot("h04_half", 67.96, "town", NN)
def _(t, T): lamps(TX, 0, 9); X["key"] = 1.35; r = sk(TX, 4, 0, t, do(t, dict(aL=(60, -10, 0)), (.08, "pose", dict(aL=(158, 6, 0), head=(-12, 0, 0)))), [(0, "neutral"), (.4, "smile")], b=False, lv=0); p = held(r, t); sparkle(p, t, 5, 1.2, 3, .9); push(t, T, (TX + .7, -6.6, 4.4), (TX + .6, -5.9, 4.5), (TX, 4, 5.2), 29, fstop=6)
@shot("h05_weaker", 69.60, "town", NN)
def _(t, T): k = 1 - .8 * ez((t - .4) / .9); X["key"] = 1.3; nroof(t, -4, do(t, dict(HG, head=(4, 0, 0)), (.5, "pose", dict(head=(9, 0, 0)))), [(0, "sad"), (.9, "sad+tear")], lv=max(.001, 7 * k), cloak=k > .5); push(t, T, (TX - .4, NRY - 9.0, NRZ + 4.4), (TX - .4, NRY - 8.4, NRZ + 4.4), (TX, NRY, NRZ + 4.5), 30, fstop=5)
@shot("h06_saw", 71.10, "town", NN)
def _(t, T):  # Dustin, behind him on the roof
    X["key"] = 1.3; nroof(t, 0, dict(HG, head=(6, 0, 0)), "sad", lv=2); dd(TX - 2.5, NRY + 2.6, 8, t, do(t, dict(ARMS, head=(0, 0, 0)), (.3, "look", dict(a=18, f=3), .8)), [(0, "neutral"), (.7, "sly")], z=NRZ, b=False, lv=1.0); push(t, T, (TX - .6, NRY - 9.6, NRZ + 4.9), (TX - .6, NRY - 9.0, NRZ + 4.9), (TX - .9, NRY, NRZ + 4.5), 28, fstop=8)
@shot("h07_pick", 72.38, "town", NN)
def _(t, T): X["key"] = 1.35; roof(TX, NRY - 1, NRZ); dd(TX, NRY, 4, t, say(do(t, ARMS, (1.35, "nod", dict(a=8))), tw(72.4, 74.0)), says("determined", 72.4, 74.1), z=NRZ, b=False, lv=1.05); push(t, T, (TX + .5, NRY - 7.2, NRZ + 4.5), (TX + .4, NRY - 6.2, NRZ + 4.5), (TX, NRY, NRZ + 4.5), 33, fstop=4)
@shot("h08_stopped", 74.18, "town", NN)
def _(t, T):  # he turns his back; her little red light stays down there
    lamps(TX, 0, 9); r = sk(TX + 2.6, -2, 0, t, dict(aL=(158, 6, 0), head=(-16, 0, 0)), "neutral", b=False, lv=0); p = held(r, t, 3.0); sparkle(p, t, 5, 2.4, 3, 1.4); X["key"] = 1.2; nroof(t, 180 - 176 * ez((t - .15) / .5), do(t, dict(HG, head=(2, 0, 0))), "sad", lv=5); push(t, T, (TX + 1.6, NRY - 9.4, NRZ + 8.6), (TX + 1.5, NRY - 8.8, NRZ + 8.4), (TX + .8, -2, 5.6), 34, fstop=14)
@shot("h09_machine", 75.22, "hall", "hall_n")
def _(t, T): nob(); screen("...", "grey"); sk(0, -13 + 3.0 * t, 180, t, walk(t, 1.6, 22, 12, 4), "determined", b=False, lv=0, live=False); push(t, T, (2.2, -25.5, 6.0), (1.9, -24, 5.8), (0, 4, 6.8), 25, fstop=9)
def sk1(x, y, rot, t, pose=None, face="smile", b=None, lv=1.0, **k):  # after the machine she is #1 too
    r = act("skye", x, y, rot, t, pose, face, pw=dict(level=lv), **k); badge(r, "#1", **dict(dict(label="HERO", col="blue", slot=1), **(b or {}))); return r
HELP["sk1"] = ("skye",)
# ================================================================= rank one: HERO (76.86 - 84.04)
@shot("i01_power", 76.86, "hall", "hall_n")
def _(t, T): nob(); X["key"] = 1.3; sk(0, -3.4, 0, t, do(t, dict(head=(4, 0, 0)), (.15, "shake", dict(a=10, f=10), .7)), "determined", b=False, lv=0); med(t, T, 0, -3.4, 0, 5, d=6.0, h=4.3, tz=4.35, lens=34, fstop=3)
@shot("i02_hand", 78.00, "hall", "hall_n")
def _(t, T):  # her hand on the glass
    nob(); screen("...", "blue"); at(use("glass"), (GL[0], GL[1], 0)); k = ez((t - .1) / .35); g = ez((t - .5) / .3); X["palm"].scale = (1.05 * g + .001, .3, 1.05 * g + .001); sk(1.75, GL[1] - 2.2, -152, t, dict(aL=(96 * k, 14, 0), head=(-2, 0, 0)), "determined", b=False, lv=0); burst((0, GL[1] - .5, 3.6), t - .52, 8, 2.0, 1.0, False); push(t, T, (-5.6, -9.4, 5.0), (-5.2, -8.8, 4.9), (.6, -3, 3.9), 28, fstop=8, hit=[(.52, .05)])
@shot("i03_bring", 79.56, "hall", "hall_n")
def _(t, T): nob(); X["key"] = 1.4; sk(0, -4, 0, t, dict(aL=(88, 0, 0), head=(-2, 0, 0)), says("sad", 79.5, 80.65), b=False, lv=0); med(t, T, 0, -4, 0, 4, d=5.8, inn=.7, h=4.3, tz=4.4, lens=35, fstop=3)
@shot("i04_rain", 80.66, "hall", "hall_n")
def _(t, T):  # it rains indoors; she lifts off the floor
    k = ez((t - .5) / 1.2); screen("...", "blue"); X["rimk"] = 1.8; [rain(0, -3, t)]; X["wind"] = 14; sk(0, -1, 0, t, do(t, dict(head=(-6, 0, 0)), (.4, "pose", dict(aL=(40, 60, 0), aR=(40, 60, 0), head=(-16, 0, 0)))), [(0, "awe"), (.9, "awe+u")], z=1.9 * k, b=False, lv=.85 * k + .001); push(t, T, (1.4, -14.6, 3.4), (1.2, -13.8, 3.5), (0, 0, 5.6), 25, fstop=9, hit=[(.5, .08)])
@shot("i05_rankone", 82.68, "hall", "hall_n")
def _(t, T):  # RANK ONE ... HERO
    s = .74; screen("RANK #1" if t < s else "HERO", "gold" if t < s else "blue", pop=t if t < s else t - s); rain(0, 1, t + 2); X["rimk"] = 1.8; X["key"] = 1.2; hero(t, s); [confetti((sx * 2.6, P[1] - 1, 4), t - s, 26, 3 + sx, 1.5, 9) for sx in (-1, 1)]; vcam(t, T, -1, hit=[(.02, .08), (s, .1)])
def hero(t, s): return sk1(0, P[1], 0, t, do(t, dict(head=(8, 0, 0)), (s, "pose", dict(aL=(36, 50, 0), aR=(36, 50, 0), head=(-4, 0, 0)))), [(0, "neutral"), (s, "determined")], z=P[2], b=dict(age=t, prev="#9"), lv=.8)
# ================================================================= ten: she comes for him (84.04 - 97.98)
@shot("j01_ten", 84.04, "cal")
def _(t, T): cal_(t, T, 10, 11, -1)
@shot("j02_came", 84.90, "town", "duel")
def _(t, T): bigwall(TX, WY); rain(TX, 22, t); X["key"] = 1.25; X["wind"] = 14; sk1(TX, 24 - 3 * t, 0, t, walk(t, 1.7, 24, 14, 5), "determined", b=dict(k=.7), lv=.8, live=False); push(t, T, (TX + .8, 9, 3.0), (TX + .7, 9.4, 3.1), (TX, 24, 4.9), 29, fstop=6) if False else push(t, T, (TX + .8, 10.6, 3.0), (TX + .7, 11.0, 3.1), (TX, 24, 5.0), 29, fstop=6)
@shot("j03_through", 85.62, "town", "duel")
def _(t, T):  # right through the wall, like a puddle
    s = .5; bigwall(TX, WY); X["key"] = 1.25; w = ez((t - s + .25) / .3) * (1 - ez((t - 1.6) / .5)); splash((TX - 6.4, WY - 1.7, 3.4), t, .8 * w); y = WY + 1.4 - 4.0 * max(0, t - s); [burst((TX - 6.4, WY - 2.4, 4), t - s, 12, 4.4, 1.5, False)]
    if t > s - .05: sk(TX - 6.4, y, 8, t, walk(t, 1.6, 24, 14, 5), "determined", b=False, lv=.75, live=False)
    push(t, T, (TX - 4.2, WY - 13.5, 4.6), (TX - 4.4, WY - 12.8, 4.6), (TX - 6.0, WY, 5.0), 26, fstop=9, hit=[(s, .08)])
def face_off(t, pm, fm_, ps, fs, lm=7, ls=1.5, cloak=True): bigwall(TX, WY); lamps(TX, 0, 9); return mi(TX + 1.9, 4, 138, t, pm, fm_, b=False, lv=lm, cloak=cloak), sk(TX - 2.4, 13, -28, t, ps, fs, b=False, lv=ls)
def face_off2(t, pm, fm_, ps, fs, lm=2, ls=.8): bigwall(TX, WY); lamps(TX, 0, 9); return mi(TX + 2.0, 6.6, 24, t, pm, fm_, b=False, lv=lm), sk(TX - 2.2, 13, -12, t, ps, fs, b=False, lv=ls)
@shot("j04_home", 87.54, "town", "duel")
def _(t, T): bigwall(TX, WY); X["key"] = 1.35; rain(TX, 16, t); sk(TX, 12, 0, t, do(t, dict(head=(4, 0, 0)), (.4, "pose", dict(aR=(70, 14, 0), head=(-2, 0, 5)))), says("sad", 87.95, 88.6, "sad"), b=False, lv=.7); push(t, T, (TX + .6, 4.6, 4.4), (TX + .5, 5.1, 4.4), (TX, 12, 4.45), 32, fstop=4)
@shot("j05_none", 88.62, "town", "duel")
def _(t, T): X["key"] = 1.35; X["wind"] = 18; mi(TX, 6, 0, t, do(t, dict(ARMS, head=(12, 0, 0)), (.3, "pose", dict(head=(0, 0, 0)))), says("sad", 88.95, 89.7, "sad"), b=False, lv=6, cloak=True); push(t, T, (TX - .5, -.8, 4.4), (TX - .4, -.2, 4.4), (TX, 6, 4.45), 33, fstop=4)
@shot("k01_fought", 89.74, "town", "duel")
def _(t, T):  # they run at each other
    bigwall(TX, WY); lamps(TX, 0, 9); X["wind"] = 40; u = min(t, .62); mi(TX + 2.2, 21 - 8 * u, 6, t, run(t, 3.2), "shout", live=False, lv=4, b=False); sk(TX - 1.8, 21 - 8 * u, -6, t, run(t + .2, 3.2), "shout", live=False, lv=.8, b=False); push(t, T, (TX + .8, 1.6, 3.2), (TX + .7, 2.0, 3.2), (TX, 17, 4.9), 25, fstop=9)
@shot("k02_river", 90.54, "town", "duel")
def _(t, T):  # a whole river: it goes past him, by a hand
    s = .28; k = ez((t - s) / .35); X["key"] = 1.15; m, q = face_off2(t, do(t, ARMS, (s + .15, "flinch", dict(up=110, out=10), .7)), [(0, "determined"), (s + .15, "shout")], do(t, dict(aL=(-20, 20, 0), aR=(-20, 20, 0)), (s, "pose", dict(aL=(94, 6, 0), aR=(94, 6, 0), lean=(12, 0, 0)))), [(0, "determined"), (s, "shout")], ls=.8, lm=2); river((TX - 2.2, 11.4, 3.6), (TX - 3.4, -14, 5.0), t, 1.35, k, 1.6) if t > s else None; X["wind"] = 30 * k; push(t, T, (TX + 1.6, -4.4, 4.8), (TX + 1.5, -3.8, 4.8), (TX - .3, 9, 4.7), 25, fstop=11, hit=[(s + .1, .16)])
@shot("k03_night", 91.92, "town", "duel")
def _(t, T):  # and he throws the night back; it goes past her, by a hand
    s = .22; k = ez((t - s) / .3); X["key"] = 1.15; bigwall(TX, WY); r = mi(TX - 1.9, 13, 24, t, do(t, dict(aL=(-20, 20, 0), aR=(-20, 20, 0)), (s, "pose", dict(aL=(94, 6, 0), aR=(94, 6, 0), lean=(12, 0, 0)))), [(0, "determined"), (s, "shout")], b=False, lv=3); sk(TX + 2.0, 6.6, 24, t, do(t, {}, (s + .15, "flinch", dict(up=110, out=10), .7)), "shout", b=False, lv=.6); nbeam((TX - 1.8, 11.4, 3.6), (TX - 3.6, -14, 5.2), t, 1.4, k) if t > s else None; X["wind"] = 26 * k; push(t, T, (TX + 1.6, -4.4, 4.8), (TX + 1.5, -3.8, 4.8), (TX - .3, 9, 4.7), 25, fstop=11, hit=[(s + .1, .16)])
@shot("k04_windows", 93.10, "town", "duel")
def _(t, T):  # every window in town
    s = .4; bigwall(TX, WY); shards(TX, 4, t - s); u = min(1, t / s); [burst((TX, 16, 7), t - s, 14, 7, 3, False)]; ball((TX, 16, 7), (1.8 * math.exp(-max(0, t - s) * 3.5) + .4) if t > s - .1 else .001); mi(TX + 2.7, 16, 70, t, dict(aL=(94, 6, 0), aR=(94, 6, 0)), "shout", z=1.8, b=False, lv=3); sk(TX - 2.7, 16, -70, t, dict(aL=(94, 6, 0), aR=(94, 6, 0)), "shout", z=1.8, b=False, lv=.7); X["wind"] = 34; push(t, T, (TX + .6, .4, 3.8), (TX + .5, 1.0, 3.8), (TX, 16, 6.4), 23, fstop=11, hit=[(s, .26)])
@shot("k05_never", 94.60, "town", "duel")
def _(t, T):  # both streams fly, and cross, and hit nothing but the street
    bigwall(TX, WY); X["wind"] = 28; X["key"] = 1.15; mi(TX + 2.6, 15, 20, t, dict(aL=(96, 4, 0), aR=(96, 4, 0), lean=(8, 0, 0)), "shout", b=False, lv=3); sk(TX - 2.6, 15, -20, t, dict(aL=(96, 4, 0), aR=(96, 4, 0), lean=(8, 0, 0)), "shout", b=False, lv=.7); river((TX - 2.2, 13.4, 3.6), (TX + 4.6, 6, .6), t, .55, 1, .8); nbeam((TX + 2.2, 13.4, 3.6), (TX - 4.6, 6, .6), t, .55, 1, .8); push(t, T, (TX + .4, .4, 6.4), (TX + .3, 1.0, 6.4), (TX, 13, 4.4), 25, fstop=11, hit=[(.1, .08)])
@shot("k06_missing", 96.22, "town", "duel")
def _(t, T):  # she aims ... and moves her hands a little to the side
    s = .4; X["key"] = 1.35; bigwall(TX, WY); sk(TX, 12, 0, t, do(t, dict(aL=(92, 0, 0), aR=(92, 0, 0), head=(4, 0, 0)), (s, "pose", dict(aL=(92, 34, 0), aR=(92, -34, 0)))), [(0, "determined"), (s, "sad")], b=False, lv=.7); push(t, T, (TX + .4, 3.0, 5.4), (TX + .3, 3.4, 5.3), (TX, 12, 4.5), 30, fstop=6)
@shot("k07_sodidi", 97.22, "town", "duel")
def _(t, T): X["key"] = 1.35; X["wind"] = 14; mi(TX, 6, 0, t, do(t, dict(aL=(92, 0, 0), aR=(92, 0, 0), head=(4, 0, 0)), (.12, "pose", dict(aL=(92, -34, 0), aR=(92, 34, 0)))), [(0, "determined"), (.15, "sad")], b=False, lv=6); push(t, T, (TX - .4, -3.0, 5.4), (TX - .3, -2.6, 5.3), (TX, 6, 4.5), 30, fstop=6)
# ================================================================= she stops (97.98 - 108.06)
@shot("l01_stopped", 98.00, "town", "duel")
def _(t, T):  # her hands go down; the water falls off her
    k = 1 - ez((t - .7) / .5); X["key"] = 1.3; bigwall(TX, WY); sk(TX, 12, 0, t, do(t, dict(aL=(92, 10, 0), aR=(92, 10, 0)), (.75, "pose", dict(aL=(6, 6, 0), aR=(6, 6, 0), head=(2, 0, 0)))), [(0, "determined"), (.4, "sad")], b=False, lv=max(.001, .8 * k)); push(t, T, (TX + .9, 1.4, 4.0), (TX + .8, 2.2, 4.0), (TX, 12, 4.5), 29, fstop=6)
@shot("l02_held", 99.64, "town", "duel")
def _(t, T): X["key"] = 1.4; bigwall(TX, WY); r = sk(TX, 12, 0, t, do(t, dict(aL=(6, 6, 0)), (.1, "pose", dict(aL=(98, -8, 0), head=(-2, 0, 5)))), [(0, "sad"), (.7, "smile")], b=False, lv=.001); p = held(r, t, 1.7); sparkle(p, t, 5, 1.1, 3, .9); push(t, T, (TX + .7, 4.0, 4.6), (TX + .6, 4.6, 4.6), (TX + .1, 12, 4.6), 30, fstop=6)
@shot("l03_notscared", 101.24, "town", "duel")
def _(t, T): X["key"] = 1.45; bigwall(TX, WY); sk(TX, 12, 0, t, do(t, dict(head=(2, 0, 0)), (.1, "shake", dict(a=5, f=8), .5)), says("smile", 101.2, 102.4), b=False, lv=.001); push(t, T, (TX + .3, 6.0, 4.4), (TX + .2, 6.5, 4.4), (TX, 12, 4.4), 34, fstop=3)
@shot("l04_goout", 102.46, "town", "duel")
def _(t, T):  # like a candle
    k = (1 - ez((t - .3) / 1.3)) * (.75 + .25 * math.sin(t * 30)); X["key"] = 1.35; r = mi(TX, 6, 0, t, do(t, dict(aL=(70, 6, 0), aR=(70, 6, 0), head=(16, 0, 0)), (1.35, "pose", dict(head=(-2, 0, 0)))), [(0, "worried+d"), (.5, "awe"), (1.4, "sad")], b=False, lv=max(.001, 6 * k), cloak=k > .5); h = r.hand("R"); fire((h.x, h.y - .1, h.z + .2), t, max(.001, 1.1 * k)); [puff((TX + q, 5.6, 2 + 2 * i), t - 1.5, .35) for i, q in enumerate((-1.2, 1.1))]; push(t, T, (TX + .6, -2.0, 4.8), (TX + .5, -1.4, 4.7), (TX, 6, 4.4), 31, fstop=5)
@shot("l05_behind", 104.54, "town", "duel")
def _(t, T):  # past her, past the wall: the sky is red out there
    k = ez(t / 1.6); X["mood2"] = ("vision", .15 + .45 * k); X["key"] = 1.2; bigwall(TX, WY); r = sk(TX - 1.6, 12, 0, t, dict(aL=(98, -8, 0), head=(-2, 0, 5)), "smile", b=False, lv=.001); held(r, t, 1.7); push(t, T, (TX + 1.4, 1.0, 5.0), (TX + 1.4, 3.2, 5.6), (TX + .4, 40, 9.5), 25, fstop=11, tr=1)
@shot("l06_heard", 106.88, "town", "duel")
def _(t, T): X["mood2"] = ("vision", .55); X["key"] = 1.4; mi(TX, 6, 0, t, do(t, dict(ARMS, head=(4, 0, 0)), (.35, "take", dict(a=14))), [(0, "sad"), (.5, "awe"), (.95, "scared")], b=False, lv=.001); push(t, T, (TX + .4, .0, 4.4), (TX + .3, .6, 4.4), (TX, 6, 4.45), 34, fstop=3)
@shot("l07_boom", 108.06, "town", "duel")
def _(t, T):  # BOOM: a head and two yellow eyes over the wall
    X["mood2"] = ("vision", .65); s = .04; bigwall(TX, WY); giant(TX + 1.5, WY + 9, 0, t, z=2.5 * back(min(1, t / .25)) - 1.5, s=2.5, head=(14, 0, 0)); [puff((TX + q, WY - 3, 1), t - s, 7) for q in (-9, -4, 4, 9)]; sk(TX - 2.4, 26, 180, t, do(t, {}, (.05, "flinch", dict(up=50, out=20), .4)), "scared", b=False, lv=.001); push(t, T, (TX + .8, 12, 3.4), (TX + .7, 12.6, 3.5), (TX, WY, 15.0), 23, fstop=11, hit=[(s, .5)], tr=1)
# ================================================================= what he is afraid of (108.70 - 113.66)
@shot("m01_stop", 108.70, "vision")
def _(t, T): march(t + 4, y0=-26); X["key"] = 1.6; mi(VX, -6, 0, t, do(t, HG, (.3, "take", dict(a=60)), (1.0, "slump")), "scared", lv=.001, b=False); push(t, T, (VX + 1.0, -17.0, 2.6), (VX + .9, -16.4, 2.7), (VX, 2, 6.6), 23, fstop=11, hit=[(.5, .07)])
@shot("m02_over", 110.72, "vision")
def _(t, T):  # right over all of it: a foot comes down on the street
    giant(VX - 1.5, 7 - 5 * t, 0, t + .1, s=1.6, walk=1.35); march(t + 6, y0=-14); [puff((VX + q, 2 - 5 * t, .4), (t + .1) % .74, 2.6) for q in (-5, 5)]; push(t, T, (VX + 3.4, -17, 1.7), (VX + 3.2, -16.6, 1.8), (VX - .6, 8, 9.0), 21, fstop=11, hit=[(.3, .2), (1.04, .2)], tr=1)
@shot("m03_mom", 112.00, "inhome", "nroom")
def _(t, T): SKYRED(.55); X["key"] = 1.3; act("vmom", IX + 6.4, 1.0, -8, t, do(t, {}, (.05, "flinch", dict(up=50, out=14))), "scared"); push(t, T, (IX + 6.0, -7.0, 4.6), (IX + 6.0, -6.5, 4.6), (IX + 6.4, 1, 4.55), 31, fstop=5)
@shot("m04_cat", 112.62, "inhome", "nroom")
def _(t, T): SKYRED(.55); X["key"] = 1.3; kitty(CATX, -3.4, .07, 8, do=[(.05, "shake")], look=6, s=1.3); push(t, T, (CATX + .9, -10.0, 2.3), (CATX + .8, -9.4, 2.3), (CATX, -2.6, 1.75), 31, fstop=6)
@shot("m05_her", 113.26, "town", "duel")
def _(t, T): X["mood2"] = ("vision", .6); X["key"] = 1.45; bigwall(TX, WY); sk(TX, 12, 0, t, dict(head=(0, 0, 4)), "smile", b=False, lv=.001); push(t, T, (TX + .3, 6.2, 4.4), (TX + .2, 6.6, 4.4), (TX, 12, 4.4), 34, fstop=3)
# ================================================================= the paper heart (113.66 - 127.06)
NIGHTRED = lambda k=.5: X.__setitem__("mood2", ("vision", k))
def mine(r, s=1.6): p = hand(r); heart(p, .1, 0, s, l=False); return p
@shot("n01_took", 113.66, "town", "duel")
def _(t, T): NIGHTRED(); X["key"] = 1.4; r = mi(TX, 6, 0, t, do(t, dict(aR=(6, 0, 0), head=(16, 0, 0)), (.1, "pose", dict(aR=(92, -30, 0)))), "sad", b=False, lv=.001); mine(r); push(t, T, (TX - .6, -2.4, 4.7), (TX - .6, -1.8, 4.7), (TX - .3, 6, 4.4), 31, fstop=5)
@shot("n02_carried", 114.78, "town", "duel")
def _(t, T): NIGHTRED(); X["key"] = 1.45; r = mi(TX, 6, 0, t, dict(aR=(92, -38, 0), head=(18, 8, 0)), [(0, "sad"), (.6, "sad+tear")], b=False, lv=.001); p = mine(r, 1.35); push(t, T, (TX - .8, -1.8, 4.6), (TX - .8, -1.3, 4.6), (TX - .55, 6, 4.4), 34, fstop=4)
@shot("n03_writing", 116.14, "town", "duel")
def _(t, T):  # the paper, close: her handwriting
    NIGHTRED(.35); X["key"] = 1.5; w = .03 * math.sin(t * 3); at(use("hbig"), (TX + 1.05, 4 + w, 4.6), (0, 3 * math.sin(t * 2), 0), 1.0); push(t, T, (TX + .2, -2.6, 4.7), (TX + .1, -2.2, 4.7), (TX, 4, 4.5), 33, fstop=8)
@shot("n04_burned", 118.06, "town", "duel")
def _(t, T):  # and he burned it
    s = .12; k = ez((t - s) / .5); NIGHTRED(.5); X["key"] = 1.35; r = mi(TX, 6, 0, t, dict(aR=(96, -26, 0), head=(6, 0, 0)), [(0, "sad"), (.35, "determined")], b=False, lv=.001 + 5 * k); p = hand(r); heart(p, .1, 0, 1.7 * (1 - .55 * k), l=False); fire((p[0] - .3, p[1] - .15, p[2] - .5), t, 1.15 * ez((t - s) / .15) if t > s else .001, "ofire", .5); embers((p[0] - .2, p[1], p[2]), t, 1.0) if t > .2 else None; push(t, T, (TX - .7, -2.6, 4.8), (TX - .7, -2.1, 4.8), (TX - .6, 6, 4.7), 31, fstop=6)
@shot("n05_noscream", 118.80, "town", "duel")
def _(t, T):  # over his burning hand: her face
    NIGHTRED(.5); X["key"] = 1.35; bigwall(TX, WY); r = mi(TX + 2.0, 4.4, 176, t, dict(aL=(98, 6, 0)), "determined", b=False, lv=2); h = r.hand("L"); fire((h.x, h.y, h.z + .3), t, 1.0 * (1 - .3 * t / T), "ofire", .4); embers((h.x, h.y, h.z + .3), t, .9); sk(TX - 1.0, 12, 0, t, dict(aL=(8, 6, 0), aR=(8, 6, 0)), [(0, "awe"), (.9, "sad")], b=False, lv=.001); push(t, T, (TX + 1.0, -4.0, 5.2), (TX + .9, -3.4, 5.2), (TX - .2, 10, 4.5), 30, fstop=11)
@shot("n06_looked", 120.40, "town", "duel")
def _(t, T): NIGHTRED(.45); X["key"] = 1.45; bigwall(TX, WY); sk(TX, 12, 0, t, do(t, dict(head=(0, 0, 0)), (.8, "pose", dict(head=(4, 0, -5)))), [(0, "awe"), (.7, "sad"), (1.4, "sad+tear")], b=False, lv=.001); push(t, T, (TX + .3, 5.6, 4.4), (TX + .2, 6.3, 4.4), (TX, 12, 4.4), 34, fstop=3)
@shot("n07_scared", 122.46, "town", "duel")
def _(t, T):  # one step back
    s = 1.1; k = ez((t - s) / .45); NIGHTRED(.6); X["key"] = 1.3; bigwall(TX, WY); mi(TX + 2.2, 4, 172, t, ARMS, "determined", b=False, lv=3 + 2 * k); X["wind"] = 20; sk(TX - .9, 12 + 1.6 * k, 0, t, do(t, {}, (s, "flinch", dict(up=54, out=8)), (s + .5, "tremble")), [(0, "sad"), (s, "scared")], b=False, lv=.001); push(t, T, (TX + 1.2, -4.4, 4.9), (TX + 1.1, -3.8, 4.9), (TX - .1, 11, 4.5), 29, fstop=11)
@shot("n08_strong", 124.74, "town", "duel")
def _(t, T):  # he has never been this strong
    s = .2; g = ez((t - s) / .5); NIGHTRED(.55 + .3 * g); X["rimk"] = 1.8; X["key"] = 1.25; X["wind"] = 44 * g; lamps(TX, 0, 9); r = mi(TX, 8, 0, t, do(t, dict(ARMS, head=(12, 0, 0)), (s, "pose", dict(aL=(40, 56, 0), aR=(40, 56, 0), head=(-8, 0, 0)))), [(0, "sad"), (s, "shout"), (1.2, "determined")], z=1.6 * g, b=False, lv=3 + 4 * g, pop=t - s if t > s else 9.0, cloak=False); burst((TX, 7.4, 3), t - s, 14, 5, 2.4, False); embers((TX, 11, 1), t, 3.0); eyeglow(r, 1.3 * g); push(t, T, (TX + .9, -3.4, 3.4), (TX + .8, -2.6, 3.5), (TX, 8, 6.2), 25, fstop=9, hit=[(s, .2)])
# ================================================================= one day (127.06 - 142.98)
@shot("o01_one", 127.06, "cal")
def _(t, T): cal_(t, T, 1, 2)
@shot("o02_red", 127.82, "town", "duel")
def _(t, T): k = ez((t - .1) / .7); NIGHTRED(k); bigwall(TX, WY); lamps(TX, 0, 9); folk(t, TX, 12, 0, "scared", (.3, "flinch"), (.7, "tremble"), sp=.9, head=-14); push(t, T, (TX + 1.0, -7.4, 4.2), (TX + .9, -6.8, 4.2), (TX, 24, 9.0), 23, fstop=11)
@shot("o03_roof", 128.90, "vision")
def _(t, T): X["key"] = 1.3; X["wind"] = 26; bigwall(VX, 34); march(3 + .4 * t, y0=0); onroof(t, 180, HG, lv=4, b=False); push(t, T, (VX + 1.6, RY_ - 15.5, RZ + 6.4), (VX + 1.5, RY_ - 14.6, RZ + 6.3), (VX, 30, RZ + 5.0), 25, fstop=11)
@shot("o04_stepped", 130.46, "vision")
def _(t, T):  # one leg over the wall, then the other
    y = 46 - 17 * ez(t / 1.7); lift = math.sin(math.pi * min(1, max(0, (t - .3) / 1.0))); bigwall(VX, 34); march(3.6 + .3 * t, y0=0); giant(VX + .5, y, 0, t, s=2.2, lL=(-78 * lift, 0, 0), body=(6, 0, 0), head=(8, 0, 0)); [puff((VX + q, 26, .5), t - 1.35, 4) for q in (-7, 7)]; push(t, T, (VX - 5.6, -8, 2.4), (VX - 5.3, -7.2, 2.5), (VX, 34, 17), 20, fstop=11, hit=[(1.35, .4)], tr=1)
@shot("o05_down", 132.24, "vision")
def _(t, T):  # eye to eye
    X["key"] = 1.5; bigwall(VX, 34); giant(VX, 13, 0, t, s=1.7, head=(8 + 14 * ez((t - .1) / .5), 0, 0), kneel=.0); onroof(t, 180, dict(HG, head=(-22, 0, 0)), lv=3, b=False); push(t, T, (VX + 2.6, RY_ - 9.4, RZ + 3.4), (VX + 2.4, RY_ - 8.8, RZ + 3.4), (VX, 8, RZ + 9.6), 24, fstop=11)
@shot("o06_knee", 133.10, "vision")
def _(t, T): bigwall(VX, 34); giant(VX, 13, 0, t, s=1.7, kneel=ez((t - .2) / .5), head=(20, 0, 0)); [puff((VX + q, 8, .5), t - .66, 6) for q in (-4, 4)]; X["key"] = 1.4; onroof(t, 180, dict(HG, head=(-8, 0, 0)), lv=3, b=False); push(t, T, (VX - 3.4, RY_ - 12.0, RZ + 6.0), (VX - 3.2, RY_ - 11.4, RZ + 6.0), (VX, 8, RZ + 4.4), 24, fstop=11, hit=[(.66, .3)])
@shot("o07_all", 134.14, "vision")
def _(t, T): kneelall(t, .05, y0=-46, walked=0, wave_=.16); giant(VX, 13, 0, t, s=1.7, kneel=1, head=(20, 0, 0)); X["key"] = 1.2; X["wind"] = 24; onroof(t, 180, HG, lv=9, b=False, cloak=True); push(t, T, (VX + 5.0, RY_ - 20, RZ + 14), (VX + 4.6, RY_ - 18.6, RZ + 13.4), (VX, 34, 6.0), 23, fstop=11, hit=[(.6, .16), (1.0, .12)])
@shot("p01_sorry", 135.66, "vision")
def _(t, T):  # he waits for it. It does not come
    X["key"] = 1.75; march(3, 0, y0=-6); kneelall(5, 0, y0=-20, walked=0); onroof(t, 0, do(t, dict(HG, head=(14, 0, 0)), (1.5, "pose", dict(head=(-1, 0, 0)))), [(0, "sad"), (1.3, "neutral")], b=False, lv=6); push(t, T, (VX + .4, RY_ - 6.8, RZ + 4.4), (VX + .3, RY_ - 5.8, RZ + 4.4), (VX, RY_, RZ + 4.6), 32, fstop=5)
@shot("p02_dustin", 138.00, "vision")
def _(t, T):  # Dustin steps up beside him
    X["key"] = 1.7; kneelall(5, 0, y0=-20, walked=0); onroof(t, 0, HG, "neutral", b=False, lv=6); k = ez(t / .6); dd(VX - 2.7 - 1.6 * (1 - k), RY_ + .9, 14, t, walk(t, 1.5, 16, 6, 2) if t < .6 else dict(ARMS), [(0, "neutral"), (.8, "sly")], z=RZ, b=False, lv=1.0, live=t > .6); push(t, T, (VX - 1.4, RY_ - 9.6, RZ + 4.7), (VX - 1.4, RY_ - 9.0, RZ + 4.7), (VX - 1.4, RY_, RZ + 4.6), 28, fstop=8)
@shot("p03_tell", 139.88, "vision")
def _(t, T): X["key"] = 1.75; kneelall(5, 0, y0=-20, walked=0); onroof(t, 0, dict(HG, head=(3, 0, 0)), [(0, "neutral"), (.9, "determined")], b=False, lv=7); dd(VX - 2.3, RY_ - .9, 30, t, dict(aL=(4, 5, 0), aR=(4, 5, 0), lean=(0, 0, -5), head=(0, 22, 0)), says("sly", 139.9, 141.2), z=RZ, b=False, lv=1.0); push(t, T, (VX - 1.0, RY_ - 8.0, RZ + 4.6), (VX - 1.0, RY_ - 7.4, RZ + 4.6), (VX - 1.05, RY_, RZ + 4.6), 30, fstop=8)
@shot("p04_said", 141.30, "vision")
def _(t, T):  # his face, bigger and bigger. He opens his mouth
    X["key"] = 1.9; X["rimk"] = 1.6; X["wind"] = 30; giant(VX + .6, RY_ + 17, 0, t, s=1.5, kneel=1, head=(10, 0, 0)); kneelall(5, 0, y0=-6, walked=0); r = onroof(t, 0, do(t, dict(HG, head=(6, 0, 0)), (.3, "pose", dict(head=(-3, 0, 0)))), [(0, "determined"), (.55, "determined~2"), (.8, "determined~1"), (1.18, "determined~3")], b=False, lv=4); eyeglow(r, 1.15 * ez(t / .4)); push(t, T, (VX + .3, RY_ - 7.2, RZ + 4.3), (VX + .1, RY_ - 5.2, RZ + 4.3), (VX, RY_, RZ + 4.8), 27, fstop=7, tr=1)
# ================================================================= second angles, on word starts
subshot("a03b_scariest", 2.90, z=1.35, az=12); subshot("b04b_screams", 13.46, z=1.3, az=-12); subshot("c01b_why", 17.24, z=1.3, az=-14); subshot("c02b_ten", 19.68, z=1.25, az=-14); subshot("c02c_ten", 20.88, z=1.0, az=14); subshot("c05b_showed", 25.08, z=1.35, az=-10); subshot("c10b_remembered", 30.12, z=1.15, az=-16)
subshot("d01b_always", 32.62, z=1.15, az=14); subshot("d03b_somebody", 35.28, z=1.25, az=-10); subshot("d04b_warmhands", 36.86, z=1.2, az=14); subshot("d11b_nobody", 44.88, z=1.15, az=-16); subshot("e02b_sun", 50.30, z=1.3, az=10); subshot("e04b_fire", 53.44, z=1.25, az=-14); subshot("f03b_safe", 57.26, z=1.3, az=-12)
subshot("g04b_shadow", 63.70, z=1.3, az=-6); subshot("h01b_night", 65.48, z=1.6, az=-10, dh=-3); subshot("h03b_none", 67.40, z=1.2, az=16); subshot("h04b_half", 68.92, z=1.25, az=-14); subshot("h05b_weaker", 70.44, z=1.15, az=14); subshot("h07b_pick", 73.78, z=1.2, az=-10); subshot("i02b_hand", 79.00, z=1.3, az=10); subshot("i04b_rain", 81.60, z=1.3, az=-12); subshot("j03b_through", 86.76, z=1.3, az=10)
subshot("k04b_windows", 94.00, z=1.3, az=-10); subshot("k05b_never", 95.44, z=1.25, az=12, dh=-2); subshot("l01b_stopped", 98.88, z=1.25, az=-12); subshot("l02b_held", 100.46, z=1.2, az=12); subshot("l04b_goout", 103.80, z=1.2, az=-12); subshot("m01b_stop", 109.70, z=1.35, az=-10)
subshot("n02b_carried", 115.54, z=1.1, az=-12); subshot("n03b_writing", 117.46, z=1.12, az=8); subshot("n05b_noscream", 119.80, z=1.3, az=-6); subshot("n06b_looked", 121.42, z=1.15, az=-14); subshot("n07b_scared", 123.54, z=1.3, az=-6); subshot("n08b_strong", 125.90, z=1.35, az=10); subshot("o03b_roof", 129.80, z=1.25, az=0, dh=-2); subshot("o04b_stepped", 131.58, z=1.2, az=8); subshot("o07b_all", 134.90, z=1.2, az=-4, dh=-3); subshot("p01b_sorry", 137.10, z=1.15, az=-14)
