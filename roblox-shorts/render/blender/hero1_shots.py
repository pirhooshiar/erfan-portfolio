# Ranked Villain, the hero story, Episode 1: the shots, on the clock of the voice (S/ep1d/p0.words.json, 121.88 s). t = seconds into the shot, T = its length. Loaded by hero1.py.
# Calm camera (CALM .35): the energy is in the acting, the powers, the robot. Faces and numbers stay above 65 % of the height (captions sit below).
P = PLAT; DX = CX - 12.0
KID = ("neutral", "neutral+blink", "smile", "smile+blink", "happy", "scared", "awe", "worried", "shout", "grin")
MF = ("neutral", "neutral+blink", "neutral+u", "neutral+l", "neutral+r", "smile", "smile+blink", "smile+u", "smile+l", "smile+r", "happy", "worried", "worried+blink", "worried+u", "worried+d", "worried+l", "worried+r", "scared", "scared+u", "sad", "sad+tear", "awe", "awe+u", "grin", "sly", "determined", "determined+u", "shout", "smile+tear")
FACES = dict(vmilo=MF, hmilo=MF, bmilo=MF, vmom=("neutral", "smile", "smile+tear", "worried", "happy"), vdad=("neutral", "neutral+blink", "smile", "grin", "happy"),
             skye=("neutral", "neutral+blink", "smile", "smile+blink", "smile+l", "happy", "awe", "awe+u", "worried", "worried+u", "sad", "sad+tear", "determined", "shout", "scared", "grin"),
             dustin=("neutral", "neutral+blink", "smile", "smile+blink", "happy", "grin", "worried", "sad", "sly", "determined", "awe", "neutral+d", "sad+blink"),
             kid2=KID, curly=KID, junie=KID, finn=KID, june=KID, ben=KID, tiny=KID, pedA=KID, pedB=KID, pedC=KID, pedD=KID, cop1=KID, cop2=KID, principal=("neutral", "smile", "awe", "happy"))
def front(x, y, rot, d, ang=0, h=4.1): a = math.radians(rot + ang); return (x + d * math.sin(a), y - d * math.cos(a), h)
def med(t, T, x, y, rot=0, ang=0, d=5.6, h=4.1, tz=4.2, lens=35, inn=.45, **k): push(t, T, front(x, y, rot, d, ang, h), front(x, y, rot, d - inn, ang, h), (x, y, tz), lens, **k)
def hm(x, y, rot, t, pose=None, face="smile", b=None, lv=1.0, **k):  # Milo the hero: white and gold, light in both hands, #1 HERO over his head
    r = act("hmilo", x, y, rot, t, pose, face, pw=dict(level=lv), **k)
    if b is not False: badge(r, "#1", **dict(dict(label="HERO", col="blue", slot=0), **(b or {})))
    return r
def km(x, y, rot, t, pose=None, face="smile", **k): return act("vmilo", x, y, rot, t, pose, face, wear=(), pw=dict(level=0), **k)  # Milo before the machine: no number, no power
def vm(x, y, rot, t, pose=None, face="determined", b=None, lv=5, **k):  # Milo the villain
    r = act("bmilo", x, y, rot, t, pose, face, wear=("cape",), pw=dict(level=lv, pop=k.pop("pop", 9.0), cloak=k.pop("cloak", False)), **k)
    if b is not False: badge(r, "#1", **dict(dict(label="VILLAIN", col="red", slot=0), **(b or {})))
    return r
def sk(x, y, rot, t, pose=None, face="smile", b=None, lv=1.0, **k):
    r = act("skye", x, y, rot, t, pose, face, pw=dict(level=lv), **k)
    if b is not False: badge(r, "#2", **dict(dict(label="HERO", col="blue", slot=1), **(b or {})))
    return r
def du(x, y, rot, t, pose=None, face="neutral", b=None, lv=1.0, **k):
    r = act("dustin", x, y, rot, t, pose, face, pw=dict(level=lv), **k)
    if b is not False: badge(r, "#9000", **dict(dict(label="HERO", col="blue", slot=2), **(b or {})))
    return r
HELP = dict(black=("bmilo",), dst=("dustin",), small=("hmilo",), wr=("hmilo",), two=("hmilo", "skye"), lying=("skye",), kneel=("hmilo",), hm=("hmilo",), km=("vmilo",), vm=("bmilo",), sk=("skye",), du=("dustin",), crowd=("kid2", "curly", "junie", "finn", "june", "principal"), cheerers=("kid2", "curly", "june", "finn"), folks=("vmom", "vdad"))
def line_(words, t0): return tuple(words)
FLY = dict(aL=(170, 6, 0), aR=(170, 6, 0), lL=(-8, 0, 0), lR=(-14, 0, 0), head=(-24, 0, 0))
def crowd(t, face="smile", *beats, y=-6.5, rot=180, skip=()):  # the hall's onlookers, seen from the machine
    at(use("hallback"), (0, 0, 0))
    for i, (w, x, dy) in enumerate((("kid2", -4.6, 0), ("curly", -2.0, -1.6), ("junie", 1.6, -1.4), ("finn", 4.6, 0), ("june", 7.2, -1.8), ("principal", -7.6, -2.2))):
        if w not in skip: act(w, x, y + dy, rot + (-x * 2), t, do(t, dict(head=(-6, 0, 0)), *[(b[0] + .07 * i,) + b[1:] for b in beats]), face, seed=i * 2, pw=dict(level=0))
def cheerers(t, x, y, rot, face="happy", sp=3.0, dy=0): [act(w, x + (i - 1.5) * sp, y + (.8 if i % 2 else 0) + dy, rot, t, do(t, {}, (.05 * i, "cheer", dict(h=.7, n=9, per=.62))) if i % 2 else do(t, {}, (.05 * i, "wave", dict(side="R")), (.05 * i, "wave", dict(side="L")), (.05 * i, "hop", dict(h=.35))), face, seed=i) for i, w in enumerate(("kid2", "curly", "june", "finn"))]
def folks(t, x=6.9, y=-1.6, rot=-140, fm="smile", fd="smile", bm=(), bd=()): act("vmom", x, y, rot, t, do(t, dict(head=(-6, 0, 0)), *bm), fm); act("vdad", x + 2.4, y - .9, rot, t, do(t, dict(head=(-6, 0, 0)), *bd), fd)
nob = lambda: [setattr(o.location, "z", 60) for o in X["rday"]]
def vcam(t, T, sx=1, h=4.0, **k): push(t, T, (sx * 1.7, -2.5, h), (sx * 1.4, -1.9, h + .05), (0, 4.6, 5.15), 26, fstop=5, **k)
KN = dict(lL=(0, 0, 0), lR=(0, 0, 0))
def EACH(a):  # the city lights stand round the school lawn on the night of the robot
    if (45.32 <= a < 64.72 or 67.36 <= a < 69.56 or 70.46 <= a < 76.70): nightcity()
# ================================================================= the number one HERO (4.20 - 6.34), after the dark rooftop
@shot("a00_hero", 4.20, "town")
def _(t, T):  # hard cut from the night to bright sunshine: he shoots down the street over the cheering town, light trailing from his hands
    y = 30 - 13 * t; z = 5.2 + .4 * math.sin(t * 5); r = hm(TX, y, 0, t, dict(FLY, lean=(38, 0, 0), head=(-34, 0, 0), aR=(172, 4, 0), aL=(20, 24, 0)), "happy", b=dict(age=t - 1.1, prev="#0") if t > 1.1 else dict(k=.9), z=z, live=False); X["wind"] = 30
    for i in range(5): sparkle((TX + (-1) ** i * .7, y + 2.0 + i * .9, z + 1.5), t + i * .2, 3, .8, i, .9)
    for i, (w, sx) in enumerate((("pedA", -1), ("pedB", 1), ("pedC", -1), ("pedD", 1), ("kid2", -1), ("curly", 1))): act(w, TX + sx * 5.6, 31 - i * 4.6, sx * -100, t, do(t, dict(head=(-14, 0, 0)), (.03 * i, "cheer", dict(h=.6, n=9))), "happy")
    confetti((TX - 4, 8, 7), t, 26, 5, 4, 3); confetti((TX + 4, 0, 7), t - .3, 26, 6, 4, 3); cam(t, [(0, (TX + 1.8, y - 12.5, 5.4), (TX, y, z + 1.7), 22), (T, (TX + 1.2, y - 11.4, 5.4), (TX, y, z + 1.9), 22)], fstop=6)
@shot("a01_one", 5.30, "town")
def _(t, T):  # he lands in the middle of them: fists on his hips, the number slams on
    r = hm(TX, 8, 0, t, do(t, dict(sq=.1 * math.exp(-t * 8)), (.12, "hips"), (.5, "nod", dict(a=6))), [(0, "determined"), (.2, "grin")], b=dict(age=t, prev="#0")); X["wind"] = 14; puff((TX - 1, 7.4, .3), t, 1.6); puff((TX + 1, 7.4, .3), t, 1.6)
    for i, (w, x, y) in enumerate((("pedA", -4.4, 11), ("pedB", 4.2, 11.4), ("kid2", -2.8, 13), ("curly", 2.9, 13.2))): act(w, TX + x, y, -x * 5, t, do(t, {}, (.05 * i, "cheer", dict(h=.6, n=9))), "happy")
    confetti((TX, 11, 8), t, 34, 7, 5, 3); push(t, T, (TX + .8, -1.0, 2.6), (TX + .5, -.2, 2.8), (TX, 8, 4.9), 30, fstop=5, hit=[(0, .06)])
@shot("zz_dark", 6.34, "town")
def _(t, T): push(t, T, (TX, -10, 5), (TX, -9, 5), (TX, 8, 5), 30)  # (dark_milo.py makes these frames)
# ================================================================= this world (7.94 - 17.28)
@shot("b01_world", 7.94, "hall")
def _(t, T):
    screen("NEXT", "grey"); folks(t, bm=((.1, "wave", dict(side="L", hi=140)),), bd=((.2, "clap"),))
    for i, (w, x, y) in enumerate((("dustin", .2, -1.6), ("vmilo", 0, -5.2), ("kid2", -.2, -8.8), ("curly", .15, -12.4))): act(w, x, y, 180, t, do(t, dict(head=(-6, 0, 0)), (.08 + i * .17, ("hop", "look", "nod", "look")[i], None, .9)), "smile", pw=dict(level=0))
    act("pedA", -7.6, -4.6, 150, t, do(t, {}, (.15, "clap")), "happy"); act("pedC", -6.0, -6.6, 150, t, do(t, {}, (.1, "hop", dict(h=.2))), "happy"); act("june", 0, P[1], 0, t, do(t, {}, (.1, "wave")), "happy", z=P[2], pw=dict(level=0)); confetti((-6, -6, 9), t + .5, 26, 5, 5, 2); confetti((6, -8, 9), t + .7, 26, 6, 5, 2)
    push(t, T, (1.5, -26, 12.0), (1.2, -24, 11.2), (0, 3, 6.4), 22, fstop=6)
@shot("b02_ten", 8.76, "hall")
def _(t, T):  # the scan ring runs up a ten-year-old with a birthday balloon mood
    screen(". . .", "grey"); X["scan"].location.z = .7 + 4.6 * t / T; X["eye"].location.z = 5.6; act("june", 0, P[1], 0, t, do(t, dict(head=(-10, 0, 0)), (.0, "tremble"), (.4, "look", dict(a=12, f=8), .5)), "awe+u" if False else "awe", z=P[2], pw=dict(level=0)); sparkle((0, P[1], X["scan"].location.z), t, 6, 3.0, 1)
    push(t, T, (3.4, -3.2, 2.6), (2.8, -2.6, 2.8), (0, 5.4, 6.3), 24, fstop=6)
@shot("b03_power", 10.28, "hall")
def _(t, T):  # a power (bolts jump out of her) ... and a rank (the number slams on)
    on = ez(t / .2); screen("HERO" if t > 1.02 else "POWER!", "blue", pop=t if t < 1.02 else t - 1.02); r = act("june", 0, P[1], 0, t, do(t, {}, (.03, "armsup", dict(a=140, out=40), .8), (1.0, "cheer", dict(h=.5))), [(0, "shout"), (.4, "happy")], z=P[2], pw=dict(level=on)); burst((0, P[1] - 1, 3), t, 9, 3, 1.4, False)
    if t > .95: badge(r, "#41", "HERO", "blue", age=t - .95, slot=1, prev="#0")
    confetti((-2, P[1] + 1, 4.4), t - .95, 28, 3, 1.5, 9); vcam(t, T, -1, hit=[(.03, .06), (1.0, .05)])
@shot("b04_dustin", 11.76, "hall")
def _(t, T):  # Dustin steps up, waving to Milo (who waves back from the front of the line)
    screen("NEXT", "grey"); y = P[1] - 2.2 * (1 - ez(t / .5)); act("dustin", 0, y, 0, t, do(t, walk(t, 2, 20, 10, 2) if t < .5 else {}, (.5, "wave", dict(f=10))), "happy", z=P[2] * ez(t / .4), pw=dict(level=0)); km(-3.0, -1.6, 160, t, do(t, {}, (.3, "wave", dict(side="L")), (.3, "hop", dict(h=.15))), "happy")
    push(t, T, (3.2, -5.6, 4.6), (2.7, -4.8, 4.6), (-.5, 4.0, 4.5), 26, fstop=6)
@shot("b05_9000", 12.64, "hall")
def _(t, T):  # RANK 9000: the number is so long it falls on him
    s = .42; screen("#9000" if t > s else ". . .", "blue" if t > s else "grey", pop=t - s if t > s else None); r = act("dustin", 0, P[1], 0, t, do(t, {}, (.0, "tremble", None, s), (s, "flinch", dict(up=30, out=20), .35), (s + .1, "slump")), [(0, "smile"), (s, "awe"), (s + .4, "worried")], z=P[2], pw=dict(level=0))
    if t > s: badge(r, "#9000", "HERO", "blue", age=t - s, slot=1, prev="#0")
    vcam(t, T, 1, hit=[(s, .06)])
@shot("b06_warm", 13.84, "hall")
def _(t, T):  # his power: he looks at his hands, they glow like toast; steam
    du(0, P[1], 0, t, do(t, dict(aL=(62, -6, 0), aR=(62, -6, 0), head=(16, 0, 0)), (1.0, "pose", dict(aL=(70, 14, 0), aR=(70, 14, 0), head=(-3, 0, 0))), (1.15, "nod", dict(a=6))), [(0, "awe"), (.55, "neutral+d"), (1.0, "smile")], z=P[2], lv=ez((t - .1) / .4), b=False); screen("WARM\nHANDS", "blue", size=1.3, pop=t - .64 if t > .64 else None)
    push(t, T, (1.4, -4.8, 4.3), (1.2, -4.2, 4.3), (0, 4.6, 5.9), 25, fstop=5)
@shot("b07_laugh", 15.94, "hall")
def _(t, T):  # everybody laughs: seen past Dustin's shoulder
    du(0, P[1], 180 - 180, t, dict(aL=(20, 0, 0), aR=(20, 0, 0)), "worried", z=P[2], b=False); [crowd(t, "happy", (.0, "laugh"), y=-2.6, skip=("kid2", "curly"))]; km(1.0, -2.0, 176, t, do(t, {}, (.1, "laugh")), "happy"); act("kid2", 4.4, -3.0, 196, t, do(t, {}, (.02, "point", dict(up=80)), (.02, "hop", dict(h=.12))), "happy")
    push(t, T, (2.5, 8.2, 6.5), (2.5, 7.9, 6.4), (.6, -3.0, 3.6), 22, fstop=9)
@shot("b08_evenme", 16.74, "hall")
def _(t, T):  # even Milo ... and behind him Dustin stops smiling
    nob(); km(-1.3, -4.6, 8, t, do(t, {}, (.0, "laugh", dict(arms=True))), "happy"); du(1.55, 1.4, -6, t, do(t, dict(head=(-4, 0, 0)), (.1, "pose", dict(lean=(7, 0, 0), head=(6, 0, 0), aL=(2, 3, 0), aR=(2, 3, 0)))), [(0, "worried"), (.12, "sad")], b=dict(k=.7)); push(t, T, (.2, -11.6, 4.3), (.2, -11.2, 4.3), (.1, -2, 4.2), 34, fstop=9)
# ================================================================= his turn (17.28 - 27.72)
@shot("c01_turn", 17.28, "hall")
def _(t, T):
    screen("NEXT", "grey"); y = P[1] - 3.4 * (1 - ez(t / .7)); km(0, y, 0, t, do(t, walk(t, 2.1, 24, 14, 2) if t < .7 else {}, (.68, "pose", dict(aL=(6, 12, 0), aR=(6, 12, 0)))), [(0, "worried"), (.6, "smile")], z=P[2] * ez((t - .3) / .3)); push(t, T, (2.6, -4.6, 3.6), (2.2, -4.0, 3.7), (0, 3.6, 4.6), 27, fstop=5)
@shot("c02_light", 18.22, "hall")
def _(t, T):  # his hands start to glow ... and light shoots out of them, both ways across the hall
    s = .76; g = ez(t / s); k = ez((t - s) / .16); nob(); screen(". . ." if t < s else "!!!", "grey" if t < s else "gold", pop=t - s if t > s else None); r = hm(0, P[1], 0, t, do(t, dict(aL=(26, 10, 0), aR=(26, 10, 0), head=(12, 0, 0)), (s - .05, "pose", dict(aL=(20, 88, 0), aR=(20, 88, 0), head=(-10, 0, 0)))), [(0, "neutral"), (.3, "awe"), (s, "shout")], z=P[2], lv=.3 + g + .6 * k, b=False)
    X["key"] = 1 + .7 * k
    if t > s: beam((-28 * k, P[1] - .4, 3.75), (28 * k, P[1] - .4, 3.75), .42, t); burst((-3, 3.4, 4), t - s, 9, 3, 1.4, False); burst((3, 3.4, 4), t - s, 9, 3, 1.4, False)
    push(t, T, (.9, -6.4, 4.0), (.7, -7.6, 4.2), (0, 4.6, 4.9), 25, fstop=6, hit=[(s, .1)])
@shot("c03_rank1", 20.22, "hall")
def _(t, T):  # RANK ONE
    screen("RANK #1", "gold", pop=t); r = hm(0, P[1], 0, t, do(t, {}, (.05, "flinch", dict(up=30, out=30), .3), (.4, "armsup", dict(a=150, out=30))), [(0, "awe"), (.42, "happy")], z=P[2], b=dict(age=t - .3, prev="#0") if t > .3 else False); [confetti((sx * 2.4, P[1] + 1, 4.4), t - .1, 30, 3 + sx, 1.5, 9) for sx in (-1, 1)]; vcam(t, T, -1, hit=[(.02, .09)])
@shot("c04_best", 21.16, "hall")
def _(t, T):  # the hall goes wild
    screen("RANK #1", "gold"); r = hm(0, P[1], 0, t, do(t, {}, (.0, "cheer", dict(h=1.1, n=9))), "happy", z=P[2]); folks(t, 5.2, .2, -150, "happy", "happy", ((.0, "cheer", dict(h=.4, n=9)),), ((.1, "clap"),)); du(-4.8, .4, 150, t, do(t, {}, (.1, "clap", dict(f=6))), "smile"); crowd(t, "happy", (.0, "cheer", dict(h=.7, n=9)), y=-7)
    [confetti((x, -3, 11), t + .2 + .1 * i, 30, i, 5, 1.5) for i, x in enumerate((-7, 0, 7))]; push(t, T, (.8, -23, 9.4), (.7, -21.6, 9.0), (0, 2, 6.0), 24, fstop=6)
@shot("c05_me", 22.90, "hall")
def _(t, T): nob(); hm(0, P[1], 0, t, do(t, {}, (.02, "pose", dict(aL=(112, -26, 0), aR=(112, -26, 0), head=(-4, 0, 6)))), [(0, "awe"), (.2, "grin")], z=P[2], lv=.8); push(t, T, (.5, -.6, 4.9), (.4, -.3, 4.9), (0, 4.6, 5.0), 32, fstop=3)
@shot("c06_door", 23.38, "corr")
def _(t, T):  # he bumps the door, bows to it: sorry
    hm(DX + 2.0, 2.9, 16, t, do(t, dict(head=(4, -40, 0), aR=(30, 74, 0)), (.18, "flinch", dict(up=34, out=30), .3), (.44, "bow", dict(a=26), .6)), [(0, "smile"), (.18, "scared"), (.44, "worried")], b=dict(k=.7), lv=.6); burst((DX + .8, 3.6, 4.0), t - .16, 6, 1.4, .8, False); push(t, T, (DX + 2.4, -7.6, 4.0), (DX + 2.2, -7.0, 4.0), (DX + 1.2, 4.0, 4.3), 29, fstop=5)
@shot("c07_mom", 24.98, "hall")
def _(t, T):  # mom cries (happy), dad pats her back; Milo hugs in
    screen("RANK #1", "gold"); act("vmom", 5.6, -1.2, -14, t, do(t, dict(aL=(104, 0, 22), aR=(104, 0, 22), head=(6, 0, 0)), (.0, "giggle", dict(f=9))), "smile+tear"); act("vdad", 8.5, -1.0, -28, t, do(t, dict(aR=(60, 30, 0)), (.1, "nod", dict(a=6))), "happy"); hm(2.6, -1.5, 26, t, do(t, {}, (.1, "hop", dict(h=.12))), "happy", b=dict(k=.62), lv=.7)
    push(t, T, (5.2, -13.4, 4.5), (5.2, -12.6, 4.5), (5.3, -1.2, 4.6), 28, fstop=6)
@shot("c08_cat", 26.40, "home")
def _(t, T):  # the cat (gray, bandaid) on the mailbox in his cape
    hm(OX + 1.9, -4.0, 24, t, do(t, {}, (.2, "clap"), (.2, "hop", dict(h=.12))), "happy", b=dict(k=.62), lv=.7); kitty(OX + 4.9, -3.5, 3.72, -14, do=[(.3, "tilt"), (.7, "proud")], look=-22); sparkle((OX + 4.9, -3.5, 4.5), max(0, t - .5), 4, 1.5, 2); push(t, T, (OX + 3.2, -13.4, 4.2), (OX + 3.2, -12.7, 4.2), (OX + 3.2, -3.7, 4.5), 29, fstop=5)
# ================================================================= training (27.72 - 35.96)
WL = (SX - 14, -18)
@shot("d01_wall", 27.72, "school")
def _(t, T):  # day one: he flies straight into the wall, sticks, slides down
    h = .98; k = min(1, t / h); u = max(0, t - h); wx = SX + 4; VW_ = at(use("wall"), (wx, -8, 0), (3 * math.exp(-u * 7) * math.sin(u * 30) if u else 0, 0, 90)); x = wx - 19 + 17.6 * k; z = 1.9 - 1.8 * ez((u - .3) / .35)
    hm(x, -8, 90, t, dict(FLY, lean=(56, 0, 0), head=(-40, 0, 0)) if not u else dict(aL=(150, 50, 0), aR=(150, 50, 0), lL=(0, 0, 0), lR=(0, 0, 0), head=(-6, 0, 0)), "grin" if not u else "scared", z=z, live=False, b=dict(k=.8)); burst((wx - .8, -8.6, 5), t - h, 10, 3, 1.6, False); [puff((wx - 1, -8 + s, 4), t - h, 1.8) for s in (-1.6, 1.6)]; [sparkle((x - 1.4 - i, -8, z + 2.6), t + i * .2, 3, .6, i, .9) for i in range(3) if not u]
    push(t, T, (wx - 5.4, -26.5, 5.6), (wx - 5.0, -25.8, 5.6), (wx - 3.2, -8, 4.5), 27, fstop=6, hit=[(h, .12)])
@shot("d02_moved", 29.44, "school")
def _(t, T):  # day two: two helpers carry the wall away; he flies through where it stood and straight out of the picture
    wx = SX + 4; c = wx + 1.5 + 2.4 * t; at(use("wall"), (c, -3.6, 1.7), (0, 2 * math.sin(t * 9), 0), .72); [act(w, c + sx * 2.9, -4.7, 90, t, walk(t + sx * .2, 1.9, 22, 0, 2, aL=(96, 0, 0), aR=(96, 0, 0)), "worried" if sx < 0 else "smile", live=False) for w, sx in (("cop1", -1), ("cop2", 1))]
    x = wx - 24 + 21 * t; hm(x, -9.5, 90, t, dict(FLY, lean=(60, 0, 0), head=(-44, 0, 0)), "happy", z=2.4, live=False, b=dict(k=.8)); [sparkle((x - 1.6 - i * 1.1, -9.5, 5), t + i * .2, 3, .7, i, .9) for i in range(4)]; push(t, T, (wx - 1, -27.5, 6.2), (wx - .6, -26.8, 6.2), (wx - 1.4, -7, 4.6), 26, fstop=6)
@shot("e01_bus", 30.88, "town")
def _(t, T):  # day ten: a bus falls out of the sky; people duck
    z = 24 - 14 * (t / T) ** 1.6; at(use("bus"), (TX, 12, z), (16 * math.sin(t * 5), 12 * math.sin(t * 4), 12), 1); [act(w, TX + x, y, r_, t, do(t, dict(head=(-26, 0, 0)), (.1, "cower")), "scared") for w, x, y, r_ in (("pedA", -4, 9, 30), ("curly", 3.6, 8.6, -30), ("pedC", 5.6, 13, -60))]; hm(TX - .2, 10.5, 0, t, do(t, dict(head=(-30, 0, 0)), (.3, "pose", dict(aR=(172, 6, 0)))), "determined+u", b=False)
    push(t, T, (TX + 1.6, -8.4, 1.5), (TX + 1.4, -7.6, 1.6), (TX, 12, 8.4), 20, fstop=8)
@shot("e02_catch", 31.72, "town")
def _(t, T):  # caught, on one hand; he yawns with the other
    h = .32; u = max(0, t - h); z = 5.05 + 6 * (1 - min(1, t / h)) + .1 * math.sin(u * 20) * math.exp(-u * 5) if True else 0; at(use("bus"), (TX - 1.15, 11.2, z), (0, 4 * math.exp(-u * 4) * math.sin(u * 14), 70), .92)
    r = hm(TX, 10.5, 0, t, do(t, dict(aR=(178, 0, 0), sq=.12 * math.exp(-u * 7) if u else 0), (1.05, "hips") if False else (1.05, "pose", dict(aL=(-10, 36, 0), aR=(178, 0, 0), head=(-2, 0, 5)))), [(0, "determined"), (h, "strain") if False else (h, "shout"), (1.0, "grin")], lv=1.5, b=False); [puff((TX + s, 9.8, .3), t - h, 2.2) for s in (-1.8, 0, 1.8)]; burst((TX - .6, 9.4, 5.6), t - h, 10, 3, 1.5, False)
    [act(w, TX + x, y, r_, t, do(t, dict(head=(-10, 0, 0)), (h + .25, "cheer", dict(h=.6, n=9))), [(0, "scared"), (h + .3, "happy")]) for w, x, y, r_ in (("pedA", -5, 9, 60), ("curly", 4.8, 8.6, -60), ("pedC", 6.2, 12, -60))]; push(t, T, (TX + 1.0, -5.6, 2.4), (TX + .8, -4.8, 2.6), (TX, 10.8, 5.7), 24, fstop=8, hit=[(h, .1)])
@shot("f01_sandwich", 33.64, "school")
def _(t, T):  # Dustin warms up a sandwich, very serious work
    r = du(SX - 1.5, 2.4, 0, t, do(t, dict(aL=(64, -10, 0), aR=(64, -10, 0), head=(12, 0, 0)), (.0, "tremble", None, .8), (.82, "pose", dict(aL=(82, -6, 0), aR=(82, -6, 0), head=(-4, 0, 0)))), [(0, "determined"), (.85, "happy")], lv=1.3); h = r.hand("L"); g = r.hand("R"); p = (h + g) / 2; at(use("sandwich"), (p.x, p.y - .3, p.z - .35), (0, 0, 20), 1.5); steam((p.x, p.y - .3, p.z), t, .42); med(t, T, SX - 1.5, 2.4, 0, 8, d=8.2, h=4.4, tz=4.3, lens=35, fstop=4)
@shot("f02_helps", 35.06, "school")
def _(t, T):  # Milo eats it: thumbs up; Dustin looks at him ... a bit too long
    r = hm(SX + .7, 2.2, 14, t, do(t, dict(aL=(88, -16, 0)), (.0, "nod", dict(a=8)), (.3, "pose", dict(aR=(100, 20, 0)))), "happy", b=dict(k=.66)); hold("sandwich", r, "L", (0, -.3, .1), s=1.1); du(SX - 2.6, 2.6, 30, t, dict(head=(0, 12, 0)), [(0, "smile"), (.45, "neutral")], b=dict(k=.66)); push(t, T, (SX - .8, -8.4, 4.3), (SX - .8, -8.0, 4.3), (SX - .9, 2.4, 4.4), 32, fstop=5)
# ================================================================= Skye (35.96 - 45.32)
KX, KY = TX - .4, 12.0
@shot("g01_skye", 35.96, "town")
def _(t, T):  # she comes down on a ribbon of water; Milo forgets how to stand
    k = back(t / .55); sk(TX, 11, 0, t, do(t, dict(aL=(30, 40, 0), aR=(30, 40, 0)), (.55, "hips")), [(0, "determined"), (.6, "smile")], z=5 * (1 - k), b=dict(age=t - 1.14, prev="#0") if t > 1.14 else False, lv=1.1); [puff((TX + s, 10.4, .3), t - .5, 1.6) for s in (-1.4, 1.4)]; X["wind"] = 12
    push(t, T, (TX + 1.0, 1.0, 2.6), (TX + .7, 1.6, 2.8), (TX, 11, 4.7), 31, fstop=4)
@shot("g02_rain", 37.94, "town")
def _(t, T):  # it rains; she lifts one finger; every drop stops in the air and waits
    s = .62; X["mood2"] = ("dusk", .0); rain(TX, 9.0, t + 3, s + 3); sk(TX, 11, 0, t, do(t, dict(head=(-6, 0, 0)), (s - .12, "point", dict(side="R", up=150, inn=0)), (s + .35, "nod", dict(a=6))), [(0, "neutral"), (s, "grin")], b=dict(k=.8)); act("pedB", TX + 4.6, 14, -30, t, do(t, dict(head=(-14, 0, 0)), (s + .1, "flinch", dict(up=30))), [(0, "worried"), (s + .1, "awe")]); act("curly", TX - 4.4, 13.4, 30, t, do(t, dict(head=(-14, 0, 0)), (s + .2, "hop", dict(h=.2))), [(0, "worried"), (s + .2, "awe")])
    push(t, T, (TX - .8, -.6, 3.6), (TX - .6, .2, 3.6), (TX, 11, 4.7), 30, fstop=8)
HB = (SX - 11.5, 8.0)  # by the garden
def two(t, pm, fm_, ps, fs, **k): m = hm(HB[0] - 1.75, HB[1], 34, t, pm, fm_, b=dict(k=.6), lv=.55, **k); s = sk(HB[0] + 1.75, HB[1], -34, t, ps, fs, b=dict(k=.6), lv=.55); return m, s
HC_ = (HB[0], HB[1] - 1.75, 3.45)
@shot("h01_heart", 39.62, "school")
def _(t, T):  # she shows him a paper heart
    two(t, do(t, {}, (.2, "pose", dict(head=(6, 0, 0)))), [(0, "smile"), (.3, "awe")], do(t, dict(aL=(74, -22, 0), aR=(74, -22, 0)), (.1, "nod", dict(a=6))), "smile"); heart(HC_, 0, 4 * math.sin(t * 4), 1.7); sparkle(HC_, t, 5, 1.6, 2, .9); push(t, T, (HB[0], -2.6, 4.2), (HB[0], -1.9, 4.2), (HB[0], HB[1], 4.35), 31, fstop=8)
@shot("h02_rip", 40.64, "school")
def _(t, T):  # riiip: the two halves come apart; one goes to him
    s = .12; k = back((t - s) / .2); g = ez((t - .7) / .45); two(t, do(t, {}, (s, "flinch", dict(up=20, out=16), .3), (.8, "pose", dict(aL=(64, -10, 0), head=(12, 0, 0)))), [(0, "awe"), (s, "scared"), (.7, "awe"), (1.2, "smile")], do(t, dict(aL=(74, -16, 0), aR=(74, -16, 0)), (.7, "pose", dict(aR=(78, -30, 0)))), [(0, "grin"), (.6, "smile")])
    heart(HC_, .12 + .42 * max(0, k) + .3 * g if t > s else 0, 0, 1.7); burst(HC_, t - s, 7, 1.5, .8, False); push(t, T, (HB[0], -.6, 4.0), (HB[0], .0, 4.0), (HB[0], HB[1], 4.1), 33, fstop=8)
@shot("h03_partners", 42.46, "school")
def _(t, T):  # "Partners": her half held up beside her smile
    r = sk(HB[0] + 1.75, HB[1], -16, t, do(t, dict(aL=(100, -22, 0)), (.05, "nod", dict(a=8), .6)), [(0, "smile"), (.7, "happy")], b=dict(k=.66), lv=.6); h = r.hand("L"); heart((h.x - .1, h.y - .4, h.z + .55), .1, 0, 1.5, r=False); med(t, T, HB[0] + 1.75, HB[1], -16, 8, d=8.6, h=4.4, tz=4.7, lens=32, fstop=3.5)
@shot("h04_cool", 43.68, "school")
def _(t, T):  # "Cool": finger guns ... then his voice cracks and he dies inside
    s = .78; r = hm(HB[0] - 1.75, HB[1], 14, t, do(t, {}, (.24, "pose", dict(aL=(84, 0, 0), aR=(84, 0, 0), head=(-2, 0, 7)), .5), (s, "facepalm")), [(0, "smile"), (.24, "sly"), (.5, "grin"), (s - .1, "scared"), (s + .3, "worried")], b=dict(k=.66), lv=.6); sweat(r, t, s); med(t, T, HB[0] - 1.75, HB[1], 14, -6, d=7.4, h=4.4, tz=4.6, lens=35, fstop=3.5)
# ================================================================= the robot (45.32 - 54.72)
RX, RY = SX + 3, -22.0; NT = "hnight"
@shot("i01_night", 45.32, "school", NT)
def _(t, T):  # night: over the roof of the bank ... it comes, taller than everything
    rb(RX - 1.5, RY - 17 + 5.2 * t, 180, t, walk=1.3); hm(SX - 3.4, 2.6, -8, t, do(t, dict(head=(-10, 0, 0)), (.4, "flinch")), "scared", b=False) if False else None; [puff((RX - 1.5 + s * 1.7, RY - 18 + 5.2 * t, .4), (t * 1.3 + (s > 0) * .5) % .77, 5) for s in (-1, 1)]
    for i, (w, x) in enumerate((("kid2", -5.5), ("curly", -2.4), ("finn", 6.4))): act(w, SX + x, -3 - (i % 2) * 1.6, 0 + 0, t, do(t, dict(head=(-22, 0, 0)), (.0, "tremble"), (.7, "flinch")), "scared")
    push(t, T, (SX - 6.6, 8.0, 5.6), (SX - 6.0, 7.4, 5.4), (RX - 2.4, -30, 9.4), 22, fstop=9, hit=[(.38, .08), (1.15, .1)])
@shot("i02_step", 47.34, "school", NT)
def _(t, T):  # the feet come down behind the running kids; the school in the back
    y = RY - 14 + 6 * t; rb(RX, y, 180, t, walk=1.5); [puff((RX + s * 2, y + 1, .4), (t * 1.5 + (s > 0) * .5) % .67, 5) for s in (-1, 1)]; [rn(w, SX + x, -18 + 5.0 * t - i * 1.5, 180, t, i * .3, "shout") for i, (w, x) in enumerate((("kid2", -6.0), ("curly", -3.2), ("june", 6.8)))]
    push(t, T, (SX - 1.4, -.6, 2.0), (SX - 1.2, -1.0, 2.1), (RX - 1.4, -28, 7.6), 21, fstop=9, hit=[(.1, .1), (.75, .1)])
@shot("i03_wave", 48.86, "school", NT)
def _(t, T):  # Skye throws both arms: a giant wave rolls in and takes its legs
    s = .3; k = ez((t - s) / 1.05); hitk = ez((t - 1.25) / .5); wave(SX + 1.0, -9 - 13 * k, t, 0, 1.0, ez((t - s) / .3)) if t > s else None; rb(RX - 1, RY - 5, 180, t, lL=(-34 * hitk, 0, 0), lR=(20 * hitk, 0, 0), body=(-16 * hitk, 0, 10 * hitk), aL=(60 * hitk, 30 * hitk, 0), aR=(90 * hitk, -30 * hitk, 0)); sk(SX - 5.4, -7.0, -14, t, do(t, dict(aL=(30, 20, 0), aR=(30, 20, 0)), (.0, "pose", dict(aL=(-30, 30, 0), aR=(-30, 30, 0), lean=(-10, 0, 0)), .3), (s, "pose", dict(aL=(100, 10, 0), aR=(100, 10, 0), lean=(14, 0, 0)))), [(0, "determined"), (s, "shout")], lv=1.5, b=False)
    push(t, T, (SX - 18.5, 2.6, 4.6), (SX - 17.8, 2.0, 4.8), (SX - 2.6, -16, 6.4), 21, fstop=9, hit=[(1.25, .12)])
@shot("i04_beam", 50.96, "school", NT)
def _(t, T):  # Milo, in the air, both hands: everything he has
    s = .34; z = 5.5 + 1.0 * ez(t / .4); r = hm(SX - 5.5, -5.0, -16, t, do(t, dict(aL=(40, 10, 0), aR=(40, 10, 0), lL=(-14, 0, 0), lR=(-26, 0, 0)), (s - .06, "pose", dict(aL=(92, -12, 0), aR=(92, -12, 0), lean=(-6, 0, 0)))), [(0, "determined"), (s, "shout")], z=z, lv=1.6, b=False); lean = -14 * ez((t - s) / .8); rb(RX - 1, RY - 7, 180, t, body=(lean, 0, 0), head=(-10 * ez((t - s) / .3), 0, 0), aL=(70, 40, 0), aR=(70, -40, 0), lL=(-20, 0, 0), eyes="on")
    if t > s: h = (r.hand("L") + r.hand("R")) / 2; b = V((RX - 1, RY - 4.6, 10.2)); a = V((h.x, h.y - .6, h.z)); beam(a, a.lerp(b, min(1, (t - s) / .1)), 1.15, t); ball(b, 2.4 + .5 * math.sin(t * 19)); ball(a, 1.0); burst(b, (t - s) % .4, 10, 5, 2.4, False)
    X["key"] = 1.3; push(t, T, (SX - 17.0, 2.0, 7.6), (SX - 16.4, 1.4, 7.6), (SX - 1.8, -15, 9.0), 23, fstop=9, hit=[(s, .12)])
@shot("i05_down", 52.24, "school", NT)
def _(t, T):  # and it goes DOWN
    k = min(1, t / .42) ** 2; u = max(0, t - .42); rb(RX - 1, RY - 6, 180, t, z=2.1 * k + .5 * math.sin(math.pi * min(1, u / .25)) * (u > 0), tilt=-88 * k, aL=(150 * k, 40, 0), aR=(150 * k, -40, 0), eyes="on" if u < .15 else "off"); [puff((RX + x, RY - 10 - 4 * i, .6), t - .42, 7) for i, x in enumerate((-6, 5, -5, 6))]; hm(SX - 3.4, -8, -170, t, do(t, {}, (.5, "armsup")), [(0, "shout"), (.5, "happy")], b=False); sk(SX - 6.6, -8.4, -170, t, do(t, {}, (.5, "armsup")), [(0, "awe"), (.5, "happy")], b=False)
    push(t, T, (SX - 1.6, 5.6, 8.0), (SX - 1.5, 4.6, 8.0), (SX - 3.0, -30, 3.6), 25, fstop=9, hit=[(.42, .2)])
@shot("i06_did", 53.16, "school", NT)
def _(t, T):  # we did it: a jumping high five, everybody pours out of the school
    hm(SX - 1.7, -6, 40, t, do(t, {}, (.03, "cheer", dict(h=.9, n=9))), "happy", b=dict(k=.7)); sk(SX + 1.7, -6, -40, t, do(t, {}, (.03, "cheer", dict(h=.9, n=9))), "happy", b=dict(k=.7)); cheerers(t, SX, 1.8, 0, sp=4.0); [confetti((SX + x, -2, 9), t + .1, 30, i, 5, 2) for i, x in enumerate((-5, 5))]; burst((SX, -6.6, 5.6), t - .3, 8, 2.0, 1.1, False); push(t, T, (SX + .6, -18.6, 4.6), (SX + .5, -17.8, 4.6), (SX, -5, 4.8), 27, fstop=7)
@shot("j01_eyes", 54.72, "school", NT)
def _(t, T):  # behind them, in the grass, two eyes switch back on; it sits up
    s = .54; k = ez((t - s) / .8); rb(RX - 1, RY - 6 - 2.3 * k, 180, t, z=2.1 - 6.1 * k, tilt=-88 + 50 * k, eyes="on" if t > s else "off", head=(26 * k, 0, 0), lL=(-50 * k, 0, 0), lR=(-50 * k, 0, 0)); X["key"] = 1.2; push(t, T, (RX - 5.4, -11.6, 6.2), (RX - 5.0, -12.4, 6.0), (RX - 1, -36, 4.2 + 2.4 * k), 25, fstop=9)
@shot("j02_aim", 56.02, "school", NT)
def _(t, T):  # its arm comes up: right at me (we stand where Milo stands)
    k = back(t / .4); rb(RX - 3, RY, 180, t, aR=(88 * k, 0, 0), body=(4, 0, -8), head=(6, 0, 0), eyes="red", gun=1.5 * ez((t - .3) / .6)); hm(SX - .6, -7.0, 0, t, dict(aL=(30, 20, 0), aR=(30, 20, 0), head=(-16, 0, 0)), "scared", b=False, lv=.6); push(t, T, (SX + 1.2, -1.2, 5.2), (SX + 1.1, -1.8, 5.2), (RX - 3.4, RY, 9.2), 23, fstop=9)
@shot("j03_jump", 57.02, "school", NT)
def _(t, T):  # Skye jumps in front: the shot hits her water and bursts
    s = .5; k = ez(t / .42); hm(SX - .4, -4.6, 0, t, do(t, {}, (.1, "flinch")), "scared", b=dict(k=.6), lv=.5); sk(SX - 6 + 5.8 * k, -7.4, 0 + 30 * (1 - k), t, do(t, dict(aL=(60, 60, 0), aR=(60, 60, 0), lL=(-20, 10, 0), lR=(-20, 10, 0)), (s, "pose", dict(aL=(90, 70, 0), aR=(90, 70, 0), lean=(-12, 0, 0)))), [(0, "determined"), (s, "shout")], z=1.8 * math.sin(math.pi * min(1, t / .8)), lv=1.6, b=False, live=False)
    if t < s: ball((SX - .4 + 2 * (1 - t / s), -22 + 13 * t / s, 4.4 + 2 * (1 - t / s)), .9, "oball")
    else: ball((SX - .4, -9.4, 4.0), .8 + 5.5 * (t - s), "oball") if t < s + .22 else None; burst((SX - .4, -9.0, 4.2), t - s, 10, 4, 2.0, False)
    push(t, T, (SX + 1.6, -19.4, 4.4), (SX + 1.3, -18.8, 4.4), (SX - .5, -6, 4.4), 28, fstop=8, hit=[(s, .16)])
# ================================================================= the warm remote (58.24 - 71.10)
LYE = (SX - 1.2, -7.0)
def lying(t, face="neutral+blink", col="blue", age=9.0, b=True):  # Skye out cold on the grass, on her back, her head to the left
    r = act("skye", LYE[0], LYE[1], 90, t, dict(aL=(6, 26, 0), aR=(6, 26, 0)), face, z=.52, tilt=-90, live=False, pw=dict(level=0))
    return r
def kneel(x, y, rot, t, face, pose=None, **k): return hm(x, y, rot, t, dict(dict(lL=(86, 0, 0), lR=(-6, 0, 0), lean=(14, 0, 0), head=(18, 0, 0), aL=(40, 0, 0), aR=(30, 0, 0)), **(pose or {})), face, z=-.72, **k)
@shot("k01_okay", 58.24, "school", NT)
def _(t, T):  # Milo on his knees beside her; she breathes, eyes closed
    lying(t); kneel(LYE[0] - 2.4, LYE[1] + 1.9, -18, t, [(0, "scared"), (.6, "worried")], dict(head=(20, 6 * math.sin(t * 2), 0), aR=(46, -10, 0)), b=dict(k=.6), lv=.5); at(use("grass"), (SX - 1, -9.6, 0)); push(t, T, (SX - 2.2, -18.2, 6.0), (SX - 2.3, -17.4, 5.8), (SX - 3.0, -6.0, 2.5), 29, fstop=8)
@shot("k02_dark", 59.88, "school", NT)
def _(t, T):  # the number over her goes dark
    s = .5; r = lying(t); on = t < s; badge(None, "#2", "HERO", "blue" if on else "grey", slot=1, k=.8, off=(LYE[0] - 3.0, LYE[1] + .4, 3.4), age=9); kneel(LYE[0] + .6, LYE[1] + 2.2, 20, t, [(0, "worried"), (s, "sad")], b=False, lv=.4); push(t, T, (SX - 4.6, -17.0, 4.6), (SX - 4.6, -16.6, 4.6), (SX - 3.6, -6.4, 2.6), 29, fstop=8)
RG = (SX + 2.4, -11.0)
@shot("k03_remote", 60.94, "school", NT)
def _(t, T):  # something blinks in the grass; he sees it
    at(use("grass"), (RG[0], RG[1] - .2, 0)); at(use("remote"), (RG[0], RG[1], .62), (-28, 18, 14), 1.0); steam((RG[0] - .1, RG[1] - .1, 1.0), t, .55); hm(RG[0] - 2.4, RG[1] + 6.4, 14, t, do(t, dict(head=(8, 0, 0)), (.3, "take", dict(a=20)), (.7, "pose", dict(head=(18, -8, 0), lean=(8, 0, 0)))), [(0, "sad"), (.35, "worried"), (.8, "worried+d")], b=dict(k=.6), lv=.4); push(t, T, (RG[0] + .7, RG[1] - 7.0, 1.7), (RG[0] + .6, RG[1] - 6.4, 1.7), (RG[0] - .8, RG[1] + 2, 2.5), 28, fstop=9)
def hands_remote(r, t, s=1.0): h = (r.hand("L") + r.hand("R")) / 2; at(use("remote"), (h.x, h.y - .35, h.z - .25), (-8, 0, 8), s); steam((h.x - .75, h.y - .4, h.z - .1), t, .42)
@shot("k04_pick", 62.74, "school", NT)
def _(t, T):  # he turns it over; steam comes off it
    r = hm(RG[0], RG[1], 0, t, do(t, dict(aL=(72, -18, 0), aR=(72, -18, 0), head=(18, 0, 0)), (.75, "flinch", dict(up=74, out=-14, back_=.5), .3)), [(0, "worried+d"), (.7, "awe")], b=False, lv=.3); hands_remote(r, t, .95); med(t, T, RG[0], RG[1], 0, -5, d=7.4, h=4.4, tz=4.3, lens=35, fstop=4)
@shot("k05_dustin", 64.18, "school", NT)
def _(t, T):  # Dustin steps out of the dark: his hands are glowing. The robot stands behind him
    rb(SX + 6, -34, 0 + 0, t, eyes="on", s=1); du(SX + 1.4, -17.0 - .0, 0, t, do(t, walk(t, 1.2, 14, 0, 1) if t < .3 else {}, (.0, "pose", dict(aL=(10, 14, 0), aR=(10, 14, 0), head=(8, 0, 0)))), "neutral", lv=1.6) if False else None
    rb(SX + 1.5, -8, 0, t, eyes="on", aL=(6, 0, 0), aR=(6, 0, 0)); du(SX + .5, -14.5, 0, t, dict(aL=(10, 16, 0), aR=(10, 16, 0), head=(8, 0, 0)), "neutral", lv=1.7, b=dict(k=.7)); push(t, T, (SX - .2, -24.0, 3.0), (SX - .1, -23.4, 3.0), (SX + .7, -12, 5.6), 24, fstop=9)
@shot("k06_glue", 64.72, "school")
def _(t, T):  # kindergarten: two tiny boys at a sunny flower bed; one shares his glue
    s = .55; a = act("vmilo", SX - 10.4, 7.8, 24, t, do(t, dict(aR=(56, 0, 0)), (1.75, "pose", dict(aR=(92, -14, 0))), (1.0, "hop", dict(h=.1, n=3))), [(0, "smile"), (1.7, "happy")], scale=s, pw=dict(level=0)); b = act("dustin", SX - 12.6, 7.8, -24, t, do(t, dict(aL=(70, 0, 0)), (1.55, "pose", dict(aL=(86, -24, 0))), (1.7, "nod", dict(a=8))), "happy", scale=s, pw=dict(level=0)); h = b.hand("L"); at(use("glue"), (h.x + .1, h.y - .25, h.z - .55), (0, 8, 0), 1.0)
    sparkle((SX - 11.5, 7.0, 2.6), t, 5, 2.0, 4, .8); push(t, T, (SX - 11.5, -1.2, 4.4), (SX - 11.5, -.4, 4.2), (SX - 11.5, 7.8, 2.3), 30, fstop=6)
def dst(t, pose, face, **k): rb(SX + 2.0, -5, 0, t, eyes="on", aL=(6, 0, 0), aR=(6, 0, 0), head=(14, 0, 0)); return du(SX + .5, -14.5, 0, t, pose, face, lv=1.6, **k)
@shot("k07_nosmile", 67.36, "school", NT)
def _(t, T): dst(t, dict(head=(6, 0, 0)), "neutral", b=dict(k=.66)); med(t, T, SX + .5, -14.5, 0, 7, d=6.6, h=4.5, tz=4.6, lens=35, fstop=4)
@shot("k08_9000", 68.20, "school", NT)
def _(t, T):  # "Rank nine thousand, Milo": he looks up at his own number
    dst(t, do(t, dict(head=(4, 0, 0)), (.05, "pose", dict(head=(-16, 0, 0))), (.85, "pose", dict(head=(4, 0, 0), aR=(70, 10, 0)))), [(0, "neutral"), (.86, "sad")], b=dict(k=.85)); med(t, T, SX + .5, -14.5, 0, -10, d=7.6, h=3.9, tz=4.9, lens=35, fstop=5)
@shot("k09_memory", 69.56, "hall")
def _(t, T):  # the laugh again, the way he saw it
    X["key"] = .8; nob(); crowd(t, "happy", (.0, "laugh"), y=-2.0, skip=("kid2", "principal")); km(-3.8, -.6, 176, t, do(t, {}, (.0, "laugh")), "happy"); push(t, T, (.4, 8.2, 5.0), (.3, 7.6, 5.0), (-.6, -2, 4.0), 24, fstop=8, roll=8)
@shot("k10_you", 70.46, "school", NT)
def _(t, T): r = hm(SX + .5, -8, 0, t, do(t, dict(aL=(20, 0, 0), aR=(20, 0, 0)), (.05, "flinch", dict(up=26, out=10, back_=.7))), [(0, "worried"), (.12, "sad")], b=False, lv=.4); med(t, T, SX + .5, -8, 0, 5, d=5.6, h=4.3, tz=4.3, lens=36, fstop=3)
# ================================================================= not enough (71.10 - 76.70)
@shot("l01_all", 71.10, "school", NT)
def _(t, T):  # all his light ...
    s = .12; r = hm(SX - 6, -6.0, -20, t, do(t, dict(aL=(60, 0, 0), aR=(60, 0, 0)), (.0, "pose", dict(aL=(94, -12, 0), aR=(94, -12, 0), lean=(12, 0, 0)))), "shout", lv=1.9, b=False); rb(RX - 1, RY - 4, 180, t, eyes="red"); h = (r.hand("L") + r.hand("R")) / 2; a = V((h.x, h.y - .6, h.z)); b = V((RX - 1, RY - 1.6, 9.4))
    if t > s: beam(a, a.lerp(b, min(1, (t - s) / .1)), 1.5, t); ball(b, 3.0 + .6 * math.sin(t * 19)); ball(a, 1.3); burst(b, t % .4, 10, 6, 2.6, False)
    X["key"] = 1.3; push(t, T, (SX - 20.5, -1.0, 4.6), (SX - 19.8, -1.4, 4.6), (SX - 3.6, -13.4, 7.2), 21, fstop=9, hit=[(s, .12)])
@shot("l02_nothing", 72.64, "school", NT)
def _(t, T):  # ... and it didn't even move: it wipes its chest
    rb(RX - 1, RY - 4, 180, t, eyes="red", aL=(74 * ez(t / .3), 0, -34 * ez(t / .3) + 9 * math.sin(t * 13)), head=(12, 0, 6)); [puff((RX - 1 + s, RY - 1, 9), t, 3) for s in (-2, 2)]; hm(SX - 1, -10, 0, t, do(t, dict(head=(-20, 0, 0)), (.1, "slump")), "scared", b=False, lv=.25); push(t, T, (SX - 6.4, -3.4, 3.4), (SX - 6.2, -3.8, 3.4), (RX - 2, RY, 8.2), 22, fstop=9)
@shot("l03_small", 73.70, "school", NT)
def _(t, T):  # "This is the small one": Dustin under its knee, a thumb over his shoulder
    dst(t, do(t, {}, (.05, "pose", dict(aR=(150, 34, 0), head=(-4, 8, 0)))), [(0, "neutral"), (.3, "sly")], b=False); push(t, T, (SX - 2.4, -24.6, 1.6), (SX - 2.2, -24.0, 1.7), (SX + 1.3, -10, 7.4), 21, fstop=9)
@shot("l04_all", 75.12, "school", NT)
def _(t, T):  # "in three months I'm bringing all of them": it walks off with him standing on its shoulder
    k = ez(t / .5); rb(RX, -10 - 2.0 * t, 0, t, walk=1.1); r = du(RX + 3.9, -10.0 - 2.0 * t, 0, t, do(t, {}, (.1, "point", dict(up=70)), (1.0, "hips")), [(0, "sly"), (.9, "grin")], z=12.6 + .35 * abs(math.sin(t * 1.1 * math.pi)), lv=1.6, b=dict(k=1.0)); push(t, T, (RX - .6, -31, 7.4), (RX - .4, -30.4, 7.8), (RX + 1.3, -11, 13.2), 25, fstop=9)
# ================================================================= the glass (76.70 - 79.90)
GL = (0, -2.6)
@shot("m01_run", 76.70, "town", NT)
def _(t, T): y = 24 - 9 * t; r = act("hmilo", TX, y, 0, t, run(t, 2.9), "worried", live=False, pw=dict(level=.4)); speed(r, t, 4); X["wind"] = 24; cam(t, [(0, (TX + 2.2, y - 10.4, 3.4), (TX, y, 4.2), 28), (T, (TX + 1.8, y - 9.8, 3.5), (TX, y, 4.2), 28)], fstop=5)
@shot("m02_hand", 78.02, "hall", "hall_n")
def _(t, T):  # his hand goes to the glass; it lights up under his palm
    nob(); screen("HERO", "blue"); at(use("glass"), (GL[0], GL[1], 0), (0, 0, 0), 1); k = ez((t - .1) / .45); g = ez((t - .5) / .3); X["palm"].scale = (.9 * g + .001, .3, .9 * g + .001); hm(1.75, GL[1] - 2.2, -152 , t, dict(aL=(96 * k, 14, 0), head=(-4, 0, 0)), "neutral", b=False, lv=.4); push(t, T, (-5.6, -9.4, 5.0), (-5.2, -8.8, 4.9), (.6, -3, 3.9), 28, fstop=8)
@shot("m03_saw", 79.24, "hall", "hall_n")
def _(t, T):  # and I saw it: the light of the glass on his face, his eyes go wide
    nob(); screen("HERO", "blue"); X["key"] = 1.5; hm(0, -4, 0, t, do(t, dict(aL=(88, 0, 0)), (.02, "flinch", dict(up=88, out=0, back_=.6))), "awe", b=False, lv=.3); ball((0, -10 + 1.2 * t, 4.4), .001 + .0 * t); med(t, T, 0, -4, 0, 3, d=5.2, inn=1.0, tz=4.3, lens=36, fstop=3)
# ================================================================= the vision (79.90 - 91.98)
VT = lambda: X["abs"] - 79.90
def black(t, rot=180, pose=None, face="determined", y=0.0, lv=7, **k): X["wind"] = 26 + 8 * math.sin(t * 4); return vm(VX, y, rot, t, pose, face, b=False, lv=lv, cloak=True, **k)
@shot("n01_red", 79.90, "vision")
def _(t, T): march(VT()); push(t, T, (VX - 3, -40, 12), (VX - 2.6, -38, 11.6), (VX, 60, 17), 24, fstop=11)
@shot("n02_hundred", 80.86, "vision")
def _(t, T): march(VT()); [puff((VX + x, 70 - 3.2 * VT(), 1), (t * 1.25 + i * .3) % .8, 7) for i, x in enumerate((-33, -7, 19))]; push(t, T, (VX + 9.5, 14, 3.0), (VX + 9.0, 15.4, 3.2), (VX - 5, 78, 14), 24, fstop=11, hit=[(.3, .08), (1.1, .08)])
@shot("n03_one", 82.66, "vision")
def _(t, T): march(VT(), y0=-14); black(t, pose=dict(aL=(8, 14, 0), aR=(8, 14, 0))); push(t, T, (VX + .8, -19, 7.6), (VX + .6, -17.4, 7.0), (VX, 30, 7.6), 24, fstop=11)
@shot("n04_black", 84.56, "vision")
def _(t, T): march(VT(), y0=-20); black(t, pose=do(t, dict(aL=(8, 14, 0), aR=(8, 14, 0)), (.4, "pose", dict(head=(-6, 0, 0))))); push(t, T, (VX + 3.8, -9.4, 2.4), (VX + 3.2, -8.6, 2.6), (VX, 4, 5.4), 26, fstop=9)
@shot("n05_hand", 85.54, "vision")
def _(t, T): march(VT(), 7.06, y0=-24); r = black(t, pose=do(t, dict(aL=(8, 14, 0), aR=(8, 14, 0)), (.1, "pose", dict(aR=(106, 8, 0))))); push(t, T, (VX + 2.6, -10.6, 4.6), (VX + 2.4, -10.0, 4.6), (VX - .4, 14, 6.6), 26, fstop=9)
@shot("n06_stop", 86.56, "vision")
def _(t, T):  # every giant stops: a ring of dust, the ground jumps
    s = .5; march(VT(), 7.16, y0=-26); black(t, pose=dict(aL=(8, 14, 0), aR=(106, 8, 0))); [puff((VX + 13 * (i - 3) + 4, 25, 1.2), t - s, 9) for i in range(7)]; push(t, T, (VX - 9, -20, 9.6), (VX - 8.6, -19.4, 9.6), (VX, 26, 8.6), 22, fstop=11, hit=[(s, .16)])
@shot("n07_strong", 88.04, "vision")
def _(t, T): march(VT(), 7.16, y0=-26); X["key"] = .8; black(t, 180, dict(aL=(20, 34, 0), aR=(20, 34, 0), head=(-8, 0, 0)), z=.6 + .15 * math.sin(t * 3)); burst((VX, 0, 1), t % .5, 9, 5, 1.6, False); push(t, T, (VX - 1.2, -11.8, 1.4), (VX - 1.0, -10.8, 1.5), (VX, 6, 6.2), 22, fstop=9)
@shot("n08_turn", 89.98, "vision")
def _(t, T):  # he turns around
    march(VT(), 7.16, y0=-26); k = ez((t - .15) / .75); black(t, 180 - 178 * k, dict(aL=(10, 16, 0), aR=(10, 16, 0), head=(8, 0, 0))); push(t, T, (VX + .3, -10.0, 4.4), (VX + .2, -8.6, 4.4), (VX, 0, 4.9), 30, fstop=7)
@shot("n09_face", 90.92, "vision")
def _(t, T): march(VT(), 7.16, y0=-26); X["key"] = 1.5; black(t, 2, do(t, dict(head=(10, 0, 0)), (.05, "pose", dict(head=(-2, 0, 0)))), "determined"); push(t, T, (VX + .2, -6.6, 4.4), (VX + .1, -5.5, 4.4), (VX, 0, 4.75), 34, fstop=5)
# ================================================================= the machine's offer (91.98 - 107.34)
def small(t, y=-3.0, face=None, pose=None, lv=.5): hm(0, y, 180, t, pose or dict(head=(-18, 0, 0), aL=(6, 10, 0), aR=(6, 10, 0)), "neutral", b=False, lv=lv)
def wr(t, T, txt, col, s0, dx=0, z=5.2):  # the machine writes: one word at a time
    ws = txt.split(" "); nob(); n = sum(1 for q in s0 if t >= q); full = txt.replace("_", " "); parts = "".join((w if i < n else "") + (" " if "/" not in w else "") for i, w in enumerate(ws)).replace("/", "\n"); screen(parts.strip() or ". . .", col if n else "grey", size=1.12); mspeak(tuple(q + X["abs"] - t for q in s0)); small(t); push(t, T, (2.0 + dx, -12.6, z), (1.8 + dx, -11.8, z + .1), (0, 8.6, 8.4), 25, fstop=9)
@shot("o01_limit", 91.98, "hall", "hall_n")
def _(t, T): wr(t, T, "HERO POWER/ HAS A/ LIMIT", "blue", (1.26, 1.60, 1.92, 2.06, 2.12))
@shot("o02_not", 94.52, "hall", "hall_n")
def _(t, T): X["rimk"] = 1.4; wr(t, T, "VILLAIN/ POWER/ DOES NOT", "red", (.0, .3, .6, .78), -3.4, 4.6)
@shot("o03_afraid", 96.36, "hall", "hall_n")
def _(t, T): X["rimk"] = 1.4; wr(t, T, "EVERYONE YOU/ SAVE WILL BE/ AFRAID OF YOU", "red", (.16, .52, .70, 1.0, 1.14, 1.26, 1.54, 1.68), -1.0, 6.0)
@shot("p01_mom", 98.28, "home")
def _(t, T):  # mom, waving from the front door
    act("vmom", OX, -1.6, 0, t, do(t, {}, (.0, "wave", dict(f=8))), "happy"); act("vdad", OX + 2.8, -1.2, -8, t, do(t, {}, (.1, "clap", dict(f=6))), "smile"); push(t, T, (OX + .6, -12.6, 4.4), (OX + .6, -12.0, 4.4), (OX + .6, -1.4, 4.6), 29, fstop=5)
@shot("p02_cat", 99.28, "home")
def _(t, T): kitty(OX + 4.9, -3.5, 3.72, -6, do=[(.1, "tilt")], look=0); push(t, T, (OX + 4.7, -8.6, 5.0), (OX + 4.7, -8.2, 5.0), (OX + 4.9, -3.5, 4.55), 34, fstop=4)
@shot("p03_half", 99.90, "hall", "hall_n")
def _(t, T):  # his half of the heart
    nob(); screen("HERO", "blue"); r = hm(0, -4, 0, t, do(t, dict(aR=(92, -30, 0), head=(14, 8, 0)), (.7, "pose", dict(head=(6, 4, 0)))), [(0, "sad"), (.8, "sad+tear")], b=False, lv=.4); h = r.hand("R"); heart((h.x + .1, h.y - .35, h.z + .5), .1, 0, 1.5, l=False); med(t, T, 0, -4, 0, -4, d=8.0, h=4.4, tz=4.4, lens=32, fstop=4)
@shot("p04_back", 101.10, "hall", "hall_n")
def _(t, T):
    nob(); screen("HERO", "blue"); at(use("glass"), (GL[0], GL[1], 0)); k = ez((t - .2) / .5); g = ez((t - .6) / .25); X["palm"].scale = (1.05 * g + .001, .3, 1.05 * g + .001); burst((0, GL[1] - .5, 3.6), t - .62, 8, 2.0, 1.0, False); hm(1.75, GL[1] - 2.2, -152, t, dict(aL=(96 * k, 14, 0), head=(2, 0, 0)), "determined", b=False, lv=.6); push(t, T, (-5.6, -9.0, 4.4), (-5.2, -8.4, 4.4), (.6, -3, 3.9), 30, fstop=8, hit=[(.62, .06)])
@shot("p05_make", 102.72, "hall", "hall_n")
def _(t, T):  # "Then make me the villain"
    nob(); screen("VILLAIN?", "red"); X["key"] = 1.3; hm(0, -4, 0, t, do(t, dict(aL=(88, 0, 0), head=(12, 0, 0)), (.03, "pose", dict(aL=(88, 0, 0), head=(-2, 0, 0)))), [(0, "sad"), (.12, "determined")], b=False, lv=.8); med(t, T, 0, -4, 0, 2, d=5.6, inn=.8, tz=4.3, lens=36, fstop=3)
@shot("q01_out", 103.84, "hall", "hall_n")
def _(t, T):  # the light in his hands goes out
    nob(); screen("HERO" if t < .5 else "...", "blue" if t < .5 else "grey"); k = 1 - ez((t - .15) / .5); X["key"] = .75 + .4 * k; hm(0, P[1], 0, t, do(t, dict(aL=(56, 16, 0), aR=(56, 16, 0), head=(14, 0, 0)), (.5, "slump")), [(0, "worried+d"), (.5, "sad")], z=P[2], b=False, lv=max(.001, 1.3 * k)); push(t, T, (.6, -4.0, 4.4), (.5, -3.4, 4.4), (0, 4.6, 4.6), 28, fstop=5)
@shot("q02_dark", 104.66, "hall", "hall_n")
def _(t, T):  # something darker comes on: the smoke climbs, the cape falls
    nob(); k = ez(t / 1.0); X["mood2"] = ("vision", .35 * k); X["rimk"] = 1.6; screen("???", "red"); X["wind"] = 22 * k; vm(0, P[1], 0, t, do(t, dict(head=(20, 0, 0), aL=(8, 10, 0), aR=(8, 10, 0)), (.5, "pose", dict(aL=(24, 40, 0), aR=(24, 40, 0), head=(4, 0, 0)))), [(0, "sad"), (.55, "determined")], z=P[2], b=False, lv=1 + 6 * k, pop=t, cloak=True); push(t, T, (.4, -6.6, 2.6), (.3, -7.2, 2.8), (0, 4.6, 5.0), 26, fstop=6)
@shot("q03_villain", 106.10, "hall", "hall_n")
def _(t, T):  # NUMBER ONE. VILLAIN.
    s = .78; v = t > s; nob(); X["mood2"] = ("vision", .35); X["rimk"] = 1.8; screen("VILLAIN" if v else "#1", "red", pop=t - s if v else t); vm(0, P[1], 0, t, do(t, dict(aL=(12, 22, 0), aR=(12, 22, 0)), (s, "pose", dict(head=(-4, 0, 0)))), "determined", z=P[2], b=dict(age=t) if not v else dict(age=t - s), lv=7, cloak=True); X["wind"] = 24; vcam(t, T, 1, h=3.6, hit=[(.02, .06), (s, .12)])
# ================================================================= goodbye (107.34 - 118.44)
WY = 1.4; MX = DX + 1.0; KX_ = DX + 6.6
@shot("r01_out", 107.34, "corr", NT)
def _(t, T):  # he walks out; she is there
    x = MX - 3.6 + 3.2 * ez(t / 1.1); vm(x, WY, 74, t, walk(t, 1.6, 20, 8, 5, head=(12, 0, 0)) if t < 1.05 else dict(head=(-2, 0, 0)), [(0, "sad"), (1.0, "awe")], b=dict(k=.7), lv=4, live=False); sk(KX_, WY, -74, t, do(t, {}, (.9, "wave", dict(side="R", hi=120))), [(0, "worried"), (.9, "smile")], lv=0, b=dict(col="grey", k=.7)); push(t, T, (DX + 3.1, -13.2, 4.4), (DX + 3.1, -12.6, 4.4), (DX + 3.1, 2, 4.7), 26, fstop=8)
@shot("r02_saw", 109.28, "corr", NT)
def _(t, T):  # her eyes go up to the number ... one step back
    s = .82; k = ez((t - s - .1) / .4); sk(KX_ + 1.3 * k, WY, -50, t, do(t, dict(head=(-14, 0, 0)), (s, "flinch", dict(up=34, out=10)), (s + .3, "pose", dict(lL=(-16, 0, 0)), .4)), [(0, "smile"), (.3, "worried+u"), (s, "scared")], b=False, lv=0); push(t, T, front(KX_, WY, -50, 8.2, 10, 4.3), front(KX_, WY, -50, 7.8, 10, 4.3), (KX_ + .4, WY, 4.3), 32, fstop=4)
@shot("r03_what", 111.26, "corr", NT)
def _(t, T):  # "Milo? What did you do?" : over his dark shoulder
    vm(MX - .2, WY - 1.0, 90, t, dict(head=(6, 0, 0)), "sad", b=False, lv=4); sk(KX_ + 1.3, WY + .4, -78, t, do(t, dict(head=(-3, 0, 0)), (.05, "nod", dict(a=5, f=6), .4), (.55, "pose", dict(aL=(46, 24, 0), aR=(46, 24, 0)))), [(0, "worried"), (1.0, "sad")], b=dict(col="grey", k=.6), lv=0); push(t, T, (MX - 3.0, WY - 5.6, 5.3), (MX - 2.6, WY - 5.4, 5.3), (KX_ + .3, WY + .2, 4.3), 36, fstop=7)
@shot("r04_tell", 112.58, "corr", NT)
def _(t, T):  # he almost says it
    vm(MX, WY, 30, t, do(t, dict(head=(12, 0, 0)), (.05, "pose", dict(aL=(40, 0, 0), head=(2, 0, 0)), .9), (1.0, "pose", dict(head=(18, -14, 0)))), [(0, "worried"), (.9, "sad"), (1.5, "sad+tear")], b=dict(k=.62), lv=3); med(t, T, MX, WY, 30, -8, d=6.6, h=4.4, tz=4.5, lens=35, fstop=3.5)
@shot("r05_away", 114.72, "corr", NT)
def _(t, T): X["wind"] = 14; X["rimk"] = 1.6; vm(MX, WY, 34, t, do(t, dict(head=(10, -6, 0)), (.02, "pose", dict(head=(-3, 0, 0)))), "determined", b=False, lv=6, pop=t); med(t, T, MX, WY, 34, -4, d=5.2, h=4.3, tz=4.35, lens=36, fstop=3)
@shot("r06_leave", 115.54, "corr", NT)
def _(t, T):  # he walks past her and down the hall; she holds her half of the heart
    x = MX + 2 + 3.3 * t; vm(x, WY - 2.4, 90, t, walk(t, 1.6, 24, 10, 5, head=(12, 0, 0)), "sad", b=dict(k=.62), lv=5, live=False); r = sk(KX_ + 3.4, WY + .8, -30, t, do(t, dict(aL=(74, -14, 0), head=(14, 0, 0)), (.7, "pose", dict(aL=(74, -14, 0), head=(4, 34, 0)))), "sad", b=dict(col="grey", k=.62), lv=0); h = r.hand("L"); heart((h.x, h.y - .35, h.z + .45), .1, 0, 1.3, r=False)
    push(t, T, (KX_ + 1.6, -13.0, 4.6), (KX_ + 1.6, -12.4, 4.6), (KX_ + 1.3, WY, 4.4), 27, fstop=8)
@shot("r07_door", 116.94, "corr", NT)
def _(t, T):  # past the door, his shoulder bangs it: it shakes. He does not look back
    s = .3; vm(DX + 2.4 + 1.9 * t, 2.5, 80, t, walk(t, 1.5, 22, 8, 5, head=(12, 0, 0)), "sad", b=dict(k=.66), lv=5, live=False); burst((DX + 1.0, 3.7, 4.4), t - s, 7, 1.8, 1.0, False); puff((DX + .4, 3.6, 3.4), t - s, 1.6); push(t, T, (DX + 3.0, -9.4, 4.2), (DX + 3.0, -8.9, 4.2), (DX + 2.6, 3.0, 4.5), 28, fstop=6, hit=[(s, .1)])
# ================================================================= second angles, on word starts
subshot("b01b_world", 8.40, az=24, z=1.35) if False else None
subshot("b02b_ten", 9.46, az=-26, z=1.2); subshot("b03b_power", 11.30, z=1.2, az=12); subshot("b06b_warm", 14.82, z=1.3, az=-12, dh=.3); subshot("c02b_light", 19.38, z=.9, az=18); subshot("c04b_best", 21.92, z=1.7, az=-10, dh=-2); subshot("c07b_mom", 25.70, z=1.15, az=-10)
subshot("d01b_wall", 28.90, z=1.12, az=-14); subshot("e02b_catch", 32.78, z=1.25, az=-14, dh=.4); subshot("f01b_sandwich", 34.34, z=1.15, az=-18); subshot("g01b_skye", 37.10, z=1.2, az=-12, dh=.8); subshot("g02b_rain", 38.92, z=1.15, az=14)
subshot("h02b_rip", 41.64, z=1.1, az=-10); subshot("i01b_night", 46.54, z=1.3, az=6); subshot("i03b_wave", 49.90, z=.95, az=-16, dh=1.5); subshot("i04b_beam", 51.74, z=.86, az=-10); subshot("i06b_did", 53.88, z=1.25, az=-14); subshot("k01b_okay", 59.16, z=1.3, az=14)
subshot("k03b_remote", 61.82, z=1.4, az=-10); subshot("k06b_glue", 66.28, z=1.2, az=12); subshot("k08b_9000", 69.06, z=1.25, az=14); subshot("n02b_hundred", 81.70, z=1.5); subshot("n03b_one", 83.68, z=1.35); subshot("n06b_stop", 87.54, z=1.35, az=10); subshot("n07b_strong", 89.20, z=1.25, az=16)
subshot("o01b_limit", 93.24, z=1.12, az=-14); subshot("p03b_half", 100.62, z=.92, az=-12); subshot("p04b_back", 102.00, z=1.35, az=8); subshot("q02b_dark", 105.48, z=1.2, az=-12); subshot("r01b_out", 108.22, z=1.0, az=9); subshot("r02b_saw", 110.10, z=.9, az=-16); subshot("r04b_tell", 113.68, z=1.15, az=16); subshot("r06b_leave", 116.36, z=1.15, az=-12)
