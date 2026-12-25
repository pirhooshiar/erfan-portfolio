# Ranked Villain, Episode 1: the shots, on the clock of the voice (S/long/v1.words.json, 122.49 s). Each: t = seconds into the shot, T = its length. Loaded by villain1.py (villain_world.film).
# Sets: hall (the ranking machine), home (Milo's street), town (bank y 0, park y 6..22, jail y 28, post office y 56; the cameras look -x), school, bed (Milo's room), corr (hallway), lunch.
# The RANK over Milo's head ticks on the word: RANKS has the times. Captions sit at 70 % of the height (or lower, see Y in assemble_villain1.py): keep faces and the number above that.
P = PLAT; DX = CX - 12.0; TN = (CX - 17.0, 3.0)  # the platform; the classroom door; where the first grader stands
RANKS = [(9.64, "#1000"), (42.72, "#800"), (46.60, "#500"), (50.84, "#400"), (56.78, "#350"), (62.88, "#300"), (113.28, "#299")]
LABELS = [(0, "VILLAIN"), (55.46, "BRIBING A SIDEKICK"), (58.54, "VILLAIN"), (62.02, "LYING LOW"), (63.56, "VILLAIN"), (112.36, "MIND GAMES"), (114.58, "VILLAIN")]
CAPE = [(22.42, 30.32), (97.04, 101.80), (102.90, 999)]  # when Milo wears the black cape
KID = ("neutral", "neutral+blink", "smile", "smile+blink", "happy", "scared", "awe", "worried", "shout")
BIG = ("neutral", "neutral+blink", "sly", "grin", "scared", "scared+u", "worried", "sad", "smile")
FACES = dict(vmilo=("neutral", "neutral+blink", "neutral+u", "smile", "smile+blink", "smile+u", "happy", "worried", "worried+u", "scared", "scared+u", "sad", "awe", "awe+u", "grin", "sly", "determined", "shout", "smile+tear"),
             vmom=("neutral", "smile", "cry", "worried"), vdad=("neutral", "neutral+blink", "smile", "grin"), skye=("neutral", "smile", "smile+blink", "happy", "awe", "awe+u"), dustin=("neutral", "smile", "happy", "grin"),
             tiny=("neutral", "worried", "worried+u", "sad", "sad+tear", "awe", "awe+u", "happy", "smile"), big1=BIG, big2=BIG, big3=BIG, granny=("neutral", "sly", "smile", "grin", "worried"), cop1=("neutral", "shout", "determined", "smile"), cop2=("neutral", "shout", "determined"),
             crook1=("neutral", "smile", "grin", "sly", "happy"), crook2=("neutral", "smile", "grin", "sly", "happy"), crook3=("neutral", "smile", "grin", "sly", "happy"), principal=("neutral", "sad", "worried"), teacher=("neutral", "worried", "grin", "scared", "smile"),
             numberone=("neutral",), brick=("neutral", "sad", "sly"), kid2=KID, curly=KID, junie=KID, finn=KID, june=KID, ben=KID)
HELP = dict(milo=("vmilo",), hook=("vmilo",), queue=("vmilo", "dustin", "kid2", "curly"), folks=("vmom", "vdad"), bigs=("big1", "big2", "big3"), gang=("big1", "big2", "big3"), line=("kid2", "curly", "junie"), abed=("vmilo",), tiny=("tiny",))
def front(x, y, rot, d, ang=0, h=4.1): a = math.radians(rot + ang); return (x + d * math.sin(a), y - d * math.cos(a), h)  # a camera place d in front of someone who faces `rot`
def med(t, T, x, y, rot=0, ang=0, d=5.6, h=4.1, tz=4.2, lens=35, inn=.45, ang2=None, **k):
    """chest-up on someone at (x, y): the face sits just above the middle, the rank above it, the caption on the chest"""
    push(t, T, front(x, y, rot, d, ang, h), front(x, y, rot, d - inn, ang if ang2 is None else ang2, h), (x, y, tz), lens, **k)
def rank(a=None):
    a = X["abs"] if a is None else a; q = [(t0, s) for t0, s in RANKS if a >= t0]; return q[-1] if q else None
def mrank(r, **k):  # Milo's number, with the pop when it ticks
    q = rank()
    if q: k.setdefault("label", [l for t0, l in LABELS if X["abs"] >= t0][-1]); badge(r, q[1], age=X["abs"] - q[0], **k)
def milo(x, y, rot, t, pose=None, face="smile", b=None, **k):
    a = X["abs"]; k.setdefault("wear", ("cape",) if any(u <= a < v for u, v in CAPE) else ()); r = act("vmilo", x, y, rot, t, pose, face, **k)
    if b is not False: mrank(r, **(b or {}))
    return r
def EACH(a):  # every frame: the last row of the TOP VILLAINS board is Milo
    if "milorow" in X: X["milorow"].data.body = (rank(a) or (0, "#1000"))[1] + "  MILO"; X["milorow"].hide_render = a < 9.64
UP = dict(aL=(165, 22, 0), aR=(165, 22, 0)); OUT = dict(aL=(8, 24, 0), aR=(8, 24, 0)); HOLD = dict(aL=(55, -6, 0), aR=(55, -6, 0))
def wave(t, side="R", f=11): return {"a" + side: (158, 26 + 14 * math.sin(t * f), 0)}
# ================================================================= HOOK + the world (0 - 12.4): the ranking hall
def hook(t, T, face="scared"):  # frame 1 = the climax face: Milo, shocked, bright, the red VILLAIN screen behind him. The last shot is the same camera
    screen("VILLAIN", "red"); [setattr(o.location, "z", 60) for o in X["rday"]]; r = milo(0, P[1], 0, t, dict(head=(-4, 0, 0), aL=(8, 12, 0), aR=(8, 12, 0)), face, z=P[2], b=False); X["key"] = 1.7; X["rimk"] = .5; push(t, T, (.3, .5, 3.3), (.3, 1.0, 3.35), (0, 4.6, 5.0), 30, fstop=4); return r  # (the RANKING DAY banner is lifted away: this close the top of the frame cut it in half)
shot("v00_face", 0.0, "hall")(lambda t, T: hook(t, T))
def vcam(t, T, sx=1, h=4.0, **k): push(t, T, (sx * 1.7, -2.5, h), (sx * 1.4, -1.9, h + .05), (0, 4.6, 5.15), 26, fstop=5, **k)  # a kid on the platform, the verdict on the screen over the head
def queue(t, skip=(), look=0):  # the line of ten-year-olds on the red carpet (their backs to the wide cameras)
    for w, x, y in (("dustin", .2, -1.6), ("vmilo", 0, -5.2), ("kid2", -.2, -8.8), ("curly", .15, -12.4)):
        if w not in skip: act(w, x, y, 180, t, dict(head=(-6, look, 0)), "smile")
def folks(t, fm="smile", fd="smile"): act("vmom", 6.9, -2.2, -140, t, dict(head=(-6, 0, 0)), fm); act("vdad", 9.6, -3.4, -140, t, dict(head=(-6, 0, 0)), fd)
@shot("v01_hall", 0.74, "hall")
def _(t, T): screen("NEXT", "grey"); queue(t); folks(t); act("skye", 0, P[1], 0, t, {}, "smile", z=P[2]); act("principal", -7.0, -1.2, 140, t, {}, "neutral"); push(t, T, (1.5, -27, 12.5), (1.2, -24.5, 11.5), (0, 3, 6.6), 22, fstop=6)
@shot("v02_machine", 1.58, "hall")
def _(t, T):
    screen(". . .", "grey"); X["scan"].location.z = .7 + 4.6 * t / T; X["eye"].location.z = 5.6; act("skye", 0, P[1], 0, t, dict(head=(-10, 0, 0)), "awe+u", z=P[2]); push(t, T, (3.4, -3.2, 2.0), (2.6, -2.4, 2.3), (0, 5.6, 6.6), 24, fstop=6)
@shot("v03_hero", 2.60, "hall")
def _(t, T):
    screen("HERO", "blue"); r = act("skye", 0, P[1], 0, t, [(0, {}), (.22, UP)], "happy", z=P[2]); badge(r, "#212", "HERO", "blue", age=t, slot=1); vcam(t, T, -1)
@shot("v04_vill", 3.30, "hall")
def _(t, T):
    screen("VILLAIN", "red"); r = act("big1", 0, P[1], 0, t, dict(aL=(10, 16, 0), aR=(10, 16, 0)), "sly", z=P[2]); badge(r, "#640", age=t, slot=1, k=.5, dz=-.1); vcam(t, T, 1, h=4.9)  # he is taller: a smaller number and a higher camera keep it off the word on the screen
@shot("v05_milo", 3.82, "hall")
def _(t, T): screen("NEXT", "grey"); queue(t, ("vmilo", "kid2", "curly")); milo(0, -5.2, 0, t, wave(t), "smile"); med(t, T, 0, -5.2, d=6.2, lens=35, fstop=2)
@shot("v06_carts", 4.44, "town")
def _(t, T):  # who he is: the kid who puts the cart back
    y = -21.4 + 3.6 * ez(t / (T - .25)); at(use("cart"), (TX - 7.4, y, .1), (0, 0, 180)); milo(TX - 7.4, y - 2.35, 180, t, walk(t, 1.9, 20, 0, 2, aL=(62, 4, 0), aR=(62, 4, 0)) if t < T - .25 else dict(aL=(62, 4, 0), aR=(62, 4, 0)), "smile", live=False)
    push(t, T, (TX - .4, -11.8, 3.6), (TX - 1.0, -12.4, 3.5), (TX - 7.3, -18.4, 3.2), 24, fstop=4)  # wide enough for the whole STORE sign
@shot("v07_door", 5.66, "corr")
def _(t, T):  # he pats the classroom door: sorry (the bandaid on it is his)
    milo(DX + 2.1, 3.3, 6, t, dict(head=(6, -32, 0), aR=(30 + 7 * math.sin(t * 9), 74, 0), lean=(2, 0, -6)), "worried"); push(t, T, (DX + 2.2, -4.8, 3.8), (DX + 2.0, -4.0, 3.8), (DX + 1.25, 4.0, 3.7), 28, fstop=4)
@shot("v08_look", 6.84, "hall")
def _(t, T):
    screen(". . .", "grey"); X["scan"].location.z = 5.4 - 4.6 * t / T; X["eye"].location.z = 5.5; milo(0, P[1], 0, t, dict(head=(-3, 0, 0)), [(0, "smile"), (.7, "smile+u")], z=P[2]); push(t, T, (-1.7, -2.6, 4.2), (-1.3, -1.8, 4.2), (0, 4.8, 5.0), 28, fstop=5)
@shot("v09_said", 8.20, "hall")
def _(t, T):  # the screen turns red on the word
    v = t >= .56; screen("VILLAIN" if v else ". . .", "red" if v else "grey"); milo(0, P[1], 0, t, dict(head=(-4, 0, 0)), [(0, "smile"), (.66, "scared")], z=P[2]); X["key"] = 1.4; vcam(t, T, .5)
@shot("v10_rank", 9.40, "hall")
def _(t, T): screen("VILLAIN", "red"); milo(0, P[1], 0, t, dict(head=(-12, 0, 0), aL=(8, 14, 0), aR=(8, 14, 0)), "scared+u", z=P[2]); X["key"] = 1.4; push(t, T, (-.6, -.6, 3.9), (-.5, -.1, 3.95), (0, 4.6, 4.9), 30, fstop=4)
@shot("v11_last", 10.32, "hall")
def _(t, T): cam(t, [(0, (-23.2, -1.5, 8.5), (-25.5, 13.5, 10.6), 40), (T * .75, (-23.4, -.8, 7.2), (-25.5, 13.5, 6.5), 40), (T, (-23.4, -.6, 7.1), (-25.5, 13.5, 6.4), 40)], fstop=8)
@shot("v12_worst", 11.04, "hall")
def _(t, T):  # everybody stares; he gives a small polite wave
    screen("VILLAIN", "red"); act("vmom", 3.5, -6.4, 170, t, dict(lean=(-5, 0, 0)), "worried"); act("vdad", 6.2, -4.2, 165, t, {}, "neutral"); act("skye", -3.5, -6.4, -170, t, dict(lean=(-6, 0, 0)), "awe"); act("dustin", -6.2, -4.2, -165, t, dict(lean=(-6, 0, 0)), "smile")
    milo(0, P[1], 0, t, [(0, {}), (.5, wave(t, "R", 9))], "worried", z=P[2]); push(t, T, (.8, -16.5, 7.8), (.6, -15.3, 7.5), (0, 3.6, 5.3), 24, fstop=6)
# ================================================================= everybody else got HERO (12.4 - 21.3)
@shot("v13_class", 12.36, "hall")
def _(t, T):  # a blue number on each side of him, the red one in the middle
    screen("VILLAIN", "red"); milo(0, -6.0, 0, t, dict(head=(8, 0, 0)), "sad", b=dict(k=.5))
    for i, (w, n, x) in enumerate((("skye", "#212", -2.7), ("finn", "#19", 2.7))): r = act(w, x, .2, 0, t, dict(aL=(160 + 8 * math.sin(t * 7 + i), 10, 0), aR=(160 + 8 * math.sin(t * 7 + i + 2), 10, 0), dz=.12 * abs(math.sin(t * 5 + i))), "happy", live=False); badge(r, n, "HERO", "blue", slot=1 + i, k=.5)
    push(t, T, (.5, -15.2, 4.4), (.4, -14.6, 4.4), (0, -6.0, 4.5), 35, fstop=6)
@shot("v14_dustin", 14.12, "hall")
def _(t, T):
    screen("HERO", "blue"); r = act("dustin", 0, P[1], 0, t, {}, "grin", z=P[2], wear=("glue",)); badge(r, "#301", "HERO", "blue", age=t, slot=1); vcam(t, T, -.6)
@shot("v15_glue", 15.04, "hall")
def _(t, T):  # glue round his mouth, the bottle in his hand
    screen("HERO", "blue"); r = act("dustin", 0, P[1], 0, t, dict(aR=(104 + 4 * math.sin(t * 6), 20, 0), head=(0, 0, 4)), "happy", z=P[2], wear=("glue",)); badge(r, "#301", "HERO", "blue", slot=1); hold("glue", r, "R", (0, 0, -.1), s=1.5)
    med(t, T, -.35, P[1], d=6.6, h=4.5, tz=4.6, lens=35, fstop=2.8)
@shot("v16_mom", 16.16, "hall")
def _(t, T): act("vdad", 4.6, -1.0, -8, t, {}, "neutral"); act("vmom", 1.4, -2.2, 6, t, dict(aL=(46, -14, 0), aR=(46, -14, 0), head=(6, 0, 3 * math.sin(t * 8))), "cry"); med(t, T, 1.4, -2.2, 6, d=6.0, h=4.8, tz=4.9, lens=35, fstop=2)
@shot("v17_dad", 17.00, "hall")
def _(t, T):  # the handshake (proud dad, confused son)
    s = 5 * math.sin(t * 15); milo(-1.5, -4.0, 90, t, dict(aR=(74 + s, 0, 0), head=(-8, -38, 0)), "worried", live=False, b=dict(off=(.2, 0, 0))); act("vdad", 1.45, -2.9, -90, t, dict(aL=(58 + s, 0, 0), head=(6, 40, 0)), "grin", live=False)
    push(t, T, (0, -13.6, 3.7), (0, -12.9, 3.7), (0, -4.2, 3.75), 35, fstop=2.8)
@shot("v18_weird", 17.92, "hall")
def _(t, T): act("vdad", 3.2, -2.4, -60, t, {}, "grin"); milo(-1.5, -4.0, 20, t, dict(head=(0, 16, 0), aR=(30, 8, 0)), "worried"); med(t, T, -1.5, -4.0, 20, d=5.2, lens=35, fstop=2)
@shot("v19_cat", 18.60, "home")
def _(t, T):  # the cat (the channel's gray cat with the bandaid) sits on the mailbox in his new cape
    milo(OX + 1.6, -4.4, 24, t, dict(head=(2, 20, 0)), "smile"); kitty(OX + 4.9, -3.5, 3.72, -14); push(t, T, (OX + 2.6, -13.4, 3.9), (OX + 2.7, -12.6, 3.95), (OX + 2.8, -3.6, 4.15), 32, fstop=4)
@shot("v20_hench", 20.28, "home")
def _(t, T):  # he turns his back: HENCHMAN
    kitty(OX + 4.9, -3.3, 3.72, 180 + 6 * math.sin(t * 4)); push(t, T, (OX + 4.9, -7.0, 9.6), (OX + 4.9, -6.6, 9.3), (OX + 4.9, -3.1, 4.3), 40, fstop=8)
# ================================================================= the welcome kit (21.3 - 30.3)
@shot("v21_kit", 21.28, "home")
def _(t, T): milo(OX, -3.4, 0, t, dict(aL=(58, -4, 0), aR=(58, -4, 0), head=(10, 0, 0)), "awe", b=dict(k=.55, dz=-.2)); at(use("kit"), (OX, -4.75, 1.72)); kitty(OX + 4.9, -3.5, 3.72, 20); push(t, T, (OX + .5, -11.0, 4.7), (OX + .4, -10.2, 4.7), (OX, -3.9, 3.3), 32, fstop=5)
@shot("v22_cape", 22.42, "home")
def _(t, T): milo(OX, -3.4, -30, t, [(0, dict(aL=(8, 14, 0), aR=(8, 14, 0))), (.3, dict(aL=(12, 34, 0), aR=(12, 34, 0), head=(-8, 0, 0)))], "grin"); push(t, T, (OX + 1.4, -11.6, 2.2), (OX + 1.2, -10.8, 2.3), (OX, -3.4, 3.7), 28, fstop=4)
@shot("v23_book", 23.22, "home")
def _(t, T):  # the title is real text; his eyes come up over it
    milo(OX, -3.4, 0, t, dict(HOLD, head=(12, 0, 0)), [(0, "neutral"), (1.2, "worried")], b=dict(k=.5, dz=-.3)); at(use("book"), (OX, -4.72, 2.42), (-6, 0, 0), 1.5); push(t, T, (OX - .5, -10.6, 3.0), (OX - .3, -9.9, 2.95), (OX, -4.4, 2.8), 35, fstop=6)
@shot("v24_try", 25.26, "home")
def _(t, T):  # the evil laugh: arms up, head back ... and a giggle (the narrator chuckles here)
    g = .05 * abs(math.sin(t * 9)); milo(OX, -3.4, 0, t, dict(aL=(150, 34, 0), aR=(150, 34, 0), head=(-14, 0, 0), dz=g), [(0, "shout"), (.34, "happy")], live=False); kitty(OX + 4.9, -3.5, 3.72, 20); push(t, T, (OX - 1.2, -9.6, 1.6), (OX - 1.0, -9.0, 1.8), (OX, -3.4, 4.2), 26, fstop=4)
@shot("v25_giggle", 26.24, "home")
def _(t, T): g = .06 * abs(math.sin(t * 9)); milo(OX, -3.4, 0, t, dict(aL=(40, -16, 0), aR=(40, -16, 0), head=(6, 0, 3 * math.sin(t * 9)), dz=g), "happy", live=False); med(t, T, OX, -3.4, 0, 10, d=5.4, lens=35, fstop=2)
@shot("v26_card", 27.16, "home")
def _(t, T): r = milo(OX, -3.4, 0, t, dict(aR=(100, 4, 0), head=(4, -16, 0)), "neutral"); hold("card", r, "R", (-.1, -.1, .55), (0, 0, 0), 1.0); push(t, T, (OX - .5, -10.9, 3.9), (OX - .5, -10.2, 3.9), (OX - .55, -3.6, 4.2), 32, fstop=4)
@shot("v27_welcome", 28.12, "home")
def _(t, T):  # the card, readable
    milo(OX, -3.4, 0, t, dict(HOLD, head=(12, 0, 0)), [(0, "neutral"), (1.1, "worried")], b=dict(k=.5, dz=-.3)); at(use("card"), (OX, -4.72, 2.62), (-6, 0, 0), 1.55); push(t, T, (OX + .5, -9.9, 3.0), (OX + .3, -9.4, 2.95), (OX, -4.4, 2.85), 35, fstop=6)
# ================================================================= the number over his head (30.3 - 37.9)
@shot("v28_worst", 30.32, "home")
def _(t, T): milo(OX - 2.0, -4.1, 14, t, dict(head=(-12, 0, 0)), "worried+u"); med(t, T, OX - 2.0, -4.1, 14, -8, d=5.8, lens=35, fstop=2)
@shot("v29_floats", 31.20, "home")
def _(t, T):  # he swats at it; it bobs out of reach
    x = OX - 3.0 + 2.6 * t; milo(x, -4.1, 62, t, walk(t, 1.8, 22, 10, 2, aR=(165, 16 + 12 * math.sin(t * 8), 0), head=(-14, 0, 0)), "worried+u", live=False, b=dict(dz=.5 + .22 * math.sin(t * 8)))
    cam(t, [(0, (x + 6.6, -11.0, 3.0), (x + .4, -4.1, 4.6), 28), (T, (x + 6.8, -10.4, 3.1), (x + .4, -4.1, 4.6), 28)], fstop=4)
@shot("v30_every", 32.74, "home")
def _(t, T):  # the neighbours see it
    milo(OX + 6.5 + 1.0 * t, -5.4, 90, t, walk(t, 1.7, 22, 16, 2), "worried", live=False); act("curly", OX + 13.8, -3.5, -112, t, dict(aR=(84, 6, 0), head=(-4, 0, 0)), "awe"); act("kid2", OX + 16.5, -3.4, -112, t, dict(lean=(-8, 0, 0)), "scared")
    push(t, T, (OX + 1.5, -11.5, 4.2), (OX + 2.1, -11.1, 4.2), (OX + 10.5, -4.2, 4.3), 30, fstop=6)
def abed(t, face="neutral", cat=(1.5, 1.5, 150), b=None, cz=0):  # Milo in his bed, the number over it, the cat on the blanket
    r = milo(BX, 2.3, 0, t, {}, face, z=2.33, tilt=-90, live=False, b=b, wear=())
    if cat: kitty(BX + cat[0], 2.3 + cat[1], 2.89 + cz, cat[2])
    return r
@shot("v31_allday", 33.66, "bed", "night")
def _(t, T): abed(t); X["key"] = 1.5; push(t, T, (BX + 1.3, -3.9, 8.4), (BX + 1.1, -3.4, 8.1), (BX, 4.9, 3.5), 28, fstop=5)
@shot("v32_mistake", 34.36, "bed")
def _(t, T): X["blanket"].hide_render = False; kitty(BX + .9, 3.0, 2.89, 30); milo(BX + 3.2, -4.0, -8, t, [(0, {}), (.5, dict(aR=(170, 8, 0), head=(-10, 0, 0)))], [(0, "worried"), (.5, "determined")]); med(t, T, BX + 3.2, -4.0, -8, 10, d=6.4, lens=32, fstop=2.8)
@shot("v33_good", 35.74, "home")
def _(t, T):  # he marches out to do good; the cat follows
    y = 1.2 - 2.6 * t; milo(OX, y, 0, t, walk(t, 2.0, 30, 30, 3), "determined", live=False); kitty(OX + 1.9, y + 3.2, 0, 0); cam(t, [(0, (OX + .8, y - 7.6, 2.6), (OX, y, 4.3), 28), (T, (OX + .5, y - 7.2, 2.8), (OX, y, 4.3), 28)], fstop=4)
# ================================================================= MONDAY: the old lady (37.9 - 43.1)
@shot("v34_monday", 37.88, "town")
def _(t, T):
    milo(TX - 5.6, 2.3, 76, t, dict(aR=(36, 34, 0), head=(0, -18, 0)), "smile"); r = act("granny", TX - 5.6, -1.5, 96, t, dict(aR=(30, 0, 0), head=(0, 14 + 20 * math.sin(t * 5), 0)), "sly"); hold("bag", r, "R", (.2, 0, -.9), (0, 0, 90), 1.15)
    push(t, T, (TX + 8.6, .6, 3.2), (TX + 7.8, .6, 3.3), (TX - 5.6, .4, 3.9), 30, fstop=6)
@shot("v35_cross", 39.04, "town")
def _(t, T):
    x = TX - 2.6 + 2.4 * t; milo(x, 2.3, 90, t, walk(t, 1.8, 24, 14, 2), "smile", live=False); r = act("granny", x + .3, -1.5, 90, t, walk(t + .3, 2.3, 20, 0, 4, aR=(30, 0, 0)), "sly", live=False); hold("bag", r, "R", (.2, 0, -.9), (0, 0, 90), 1.15)
    push(t, T, (TX + 8.8, -5.4, 9.0), (TX + 8.6, -4.8, 8.6), (TX - 1.4, .3, 2.6), 26, fstop=6)
@shot("v36_police", 39.68, "town")
def _(t, T):  # the hero police come out of the bank behind her
    x = TX + .2 + 1.4 * t; r = act("granny", x, -1.1, 90, t, walk(t + .3, 2.5, 22, 0, 5, aR=(30, 0, 0)), "sly", live=False); hold("bag", r, "R", (.2, 0, -.9), (0, 0, 90), 1.15)
    rn("cop1", TX - 8.4 + 2.4 * t, 2.2, 90, t, 0, "shout", aR=(92, 0, 0)); rn("cop2", TX - 12.4 + 2.4 * t, 3.6, 90, t, .4, "shout"); push(t, T, (TX + 8.9, 0, 2.8), (TX + 8.9, .3, 3.0), (TX - 1.0, .3, 4.2), 24, fstop=6)
@shot("v37_money", 41.14, "town")
def _(t, T): r = act("granny", TX + 1.6, -1.5, 90, t, dict(aL=(52, -8, 0), aR=(52, -8, 0), head=(4, 0, 0)), "grin"); at(use("bag"), (TX + 3.1, -1.5, 1.15), (0, 0, 90), 1.15); med(t, T, TX + 1.6, -1.5, 90, -12, d=6.8, h=3.5, tz=3.2, lens=35, fstop=4)
@shot("v38_800", 41.90, "town")
def _(t, T): milo(TX + 1.6, 2.6, 90, t, dict(head=(-12, 0, 0)), [(0, "smile+u"), (.92, "worried+u")]); med(t, T, TX + 1.6, 2.6, 90, 8, d=5.8, lens=35, fstop=2)
# ================================================================= TUESDAY: the door (43.1 - 47.3)
JD = (TX - 5.7, 31.7)  # where he stands to hold the jail door
def jdoor(t, face="smile", **k): X["jaildoor"].rotation_euler = (0, 0, math.radians(104)); return milo(JD[0], JD[1], 34, t, dict(aR=(26, 64, 0), head=(0, -14, 0)), face, **k)
HELP["jdoor"] = ("vmilo",)
@shot("v39_tuesday", 43.10, "town")
def _(t, T): jdoor(t); med(t, T, JD[0] - .2, JD[1] - .15, 34, 14, d=7.8, lens=35, fstop=4)
@shot("v40_polite", 44.34, "town")
def _(t, T):  # three very polite men in stripes tiptoe out
    jdoor(t)
    for i, (w, y) in enumerate((("crook1", 27.8), ("crook2", 27.8), ("crook3", 27.8))): act(w, TX - 6.4 - 2.6 * i + 1.3 * t, y, 90, t, walk(t + i * .3, 1.5, 16, 6, 2, head=(-16, 20 if i == 0 else 0, 0)), ("grin", "smile", "sly")[i], live=False, scale=.8)
    push(t, T, (TX + 1.6, 26.2, 6.6), (TX + 1.2, 26.4, 6.5), (TX - 6.2, 27.9, 2.9), 35, fstop=6)
@shot("v41_jail", 45.58, "town")
def _(t, T):  # pull back: JAIL
    jdoor(t, [(0, "smile"), (.45, "worried")])
    for i, (w, y) in enumerate((("crook1", 26.4), ("crook2", 24.0), ("crook3", 28.6))): rn(w, TX - 2.4 - 2.2 * i + 4.4 * t, y - 1.5 * t, 76, t, i * .3, "grin", scale=.8)
    push(t, T, (TX + 8.9, 23.6, 3.4), (TX + 8.9, 23.0, 3.6), (TX - 9.0, 29.8, 5.4), 24, 22, fstop=8)
@shot("v42_500", 46.40, "town")
def _(t, T): jdoor(t, [(0, "worried"), (.3, "worried+u")]); med(t, T, JD[0], JD[1], 34, 22, d=5.8, lens=35, fstop=2.8)
# ================================================================= WEDNESDAY: the garden (47.3 - 51.4)
def hose(r, to, t, spray=1.0):  # the hose from the wall tap to his hand, and the water
    h = r.hand("R"); at(use("nozzle"), h, (0, 0, math.degrees(r.root.rotation_euler.z))); R["hose"].path([(SX - 5.2, 11.3, 2.0), (SX - 5.4, 10.4, .3), (SX - 7.6, 9.2, .12), (r.root.location.x + 1.6, r.root.location.y + 1.4, .12), (h.x + .3, h.y + .5, h.z - .9), (h.x, h.y + .25, h.z)])
    if spray: a, b = V(h) + V((0, -.6, 0)), V(to); R["jet"].path([a.lerp(b, k / 8) + V((0, 0, 1.6 * spray * 4 * (k / 8) * (1 - k / 8) + .05 * math.sin(t * 30 + k))) for k in range(9)]); at(use("splash"), to, (0, 0, t * 200), .8)
@shot("v43_wed", 47.26, "school")
def _(t, T): r = milo(SX - 11.5, 7.9, 0, t, dict(aR=(58, 4, 0), head=(8, 0, 0)), "happy"); hose(r, (SX - 11.5 + 1.2 * math.sin(t * 3), 4.4, .9), t); push(t, T, (SX - 10.0, -1.0, 3.2), (SX - 10.3, -.4, 3.3), (SX - 11.4, 7.4, 3.9), 28, fstop=6)
@shot("v44_all", 48.40, "school")
def _(t, T):  # all of it: the flood
    X["water"].location.z = .7 + .5 * t / T; r = milo(SX - 11.5, 7.9, 0, t, dict(aR=(70, 4, 0)), "happy"); hose(r, (SX - 10 + 3 * math.sin(t * 3), -1.5, 1.2), t, 1.5); push(t, T, (SX - 3.6, -24, 9.6), (SX - 4.2, -22.6, 9.2), (SX - 9.0, 5.4, 3.4), 24, fstop=8)
@shot("v45_gym", 49.42, "school")
def _(t, T): X["water"].location.z = 1.3; push(t, T, (SX + 26.8, -11.0, 3.6), (SX + 27.4, -10.0, 3.7), (SX + 31, 8.4, 5.0), 26, fstop=8)
@shot("v46_principal", 50.06, "school")
def _(t, T):  # the principal, up to his waist, a lily pad on his head
    X["water"].location.z = 1.7; r = act("principal", SX, 1.6, -6, t, dict(aL=(4, 14, 0), aR=(4, 14, 0)), "sad"); at(use("lily"), hp(r, (0, -.05, 5.34)), (0, 0, 30), .95); at(use("drips"), hp(r, (0, -.1, 5.0 - (t * 1.5) % .5)), (0, 0, 0), 1.0)
    med(t, T, SX, 1.6, -6, 6, d=7.2, h=4.7, tz=4.9, lens=35, fstop=4)  # right under the SCHOOL sign and the clock (off centre, the frame cut the sign); no water jet here: it was hidden behind his arm and its foam read as snowballs
@shot("v47_400", 50.70, "school")
def _(t, T): X["water"].location.z = 1.3; r = milo(SX - 11.5, 7.9, 0, t, dict(aR=(30, 6, 0), head=(-12, 0, 0)), [(0, "smile"), (.2, "worried+u")]); hose(r, (0, 0, 0), t, 0); med(t, T, SX - 11.5, 7.9, 0, -10, d=6.0, lens=35, fstop=4)
# ================================================================= THURSDAY: the dog (51.4 - 57.9)
MD = (TX - 6.2, 12.4); DG = (TX - 5.6, 14.9); MR = 120  # Milo and the dog, by the park
def dog(t, hop=0.0, wag=1.0): X["dogtail"].rotation_euler = (0, .5 * wag * math.sin(t * 15), 0); return at(use("dog"), (DG[0], DG[1], .24 + hop), (0, 0, 40))
def cop(t, face="determined", **k): r = act("cop1", TX - 8.7, 17.2, 62, t, dict(aL=(34, 4, 0), head=(8, 10, 0)), face, **k); badge(r, "#40", "HERO", "blue", slot=1); R["leash"].tie(r.hand("L"), (DG[0] + .1, DG[1] + .2, 1.3), .25); return r
HELP["cop"] = ("cop1",)
@shot("v48_thu", 51.36, "town")
def _(t, T): y = MD[1] - 2.2 * (1 - ez(t / T)); r = milo(MD[0], y, MR, t, walk(t, 1.7, 20, 0, 2, aL=(56, 8, 0)) if t < T - .1 else dict(aL=(56, 8, 0)), "happy", live=False); hold("sandwich", r, "L", (0, 0, .05), s=1.3); dog(t, 0, .3); push(t, T, (TX + 6.4, 10.6, 3.0), (TX + 5.6, 11.2, 3.1), (TX - 6.2, 13.2, 3.5), 32, fstop=5)
@shot("v49_give", 52.32, "town")
def _(t, T):
    r = milo(MD[0], MD[1], MR, t, [(0, dict(aL=(56, 8, 0))), (.5, dict(aL=(46, 30, 0), head=(12, 0, 0), lean=(8, 0, 0)))], "smile"); hold("sandwich", r, "L", (0, 0, .05), s=1.3); dog(t, .18 * abs(math.sin(t * 7)))
    push(t, T, (TX + 3.0, 14.0, 3.0), (TX + 2.3, 13.9, 3.0), (TX - 6.2, 13.5, 3.5), 35, fstop=5)
@shot("v50_herodog", 53.48, "town")
def _(t, T):  # at the other end of the leash: a hero
    milo(MD[0], MD[1], MR, t, dict(aL=(40, 8, 0), head=(-14, 16, 0)), "scared"); dog(t); at(use("sandwich"), (DG[0] + .5, DG[1] - .62, 1.16), (0, 20, 40), 1.1); cop(t); push(t, T, (TX + 7.4, 12.6, 2.8), (TX + 6.6, 13.0, 3.0), (TX - 7.0, 14.9, 4.4), 30, fstop=6)
def machine(t, T, txt, flip, a, b, tg, lens=24):  # "the machine called that ...": the words come up on its screen
    v = t >= flip; screen(txt if v else ". . .", "red" if v else "grey"); X["eye"].location.x = .22 * math.sin(t * 2.6); X["eye"].location.z = 5.75 - .1 * v; push(t, T, a, b, tg, lens, fstop=8)
@shot("v51_bribe", 54.54, "hall")
def _(t, T): machine(t, T, "BRIBING\nA SIDEKICK", .92, (-5.4, -6.5, 2.4), (-4.4, -4.6, 2.8), (0, 8.6, 8.4))
@shot("v52_350", 56.60, "town")
def _(t, T):  # the sigh
    k = ez((t - .9) / .35); milo(MD[0], MD[1], 100, t, dict(head=(-12 + 30 * k, 0, 0), lean=(6 * k, 0, 0), aL=(3, 5 + 6 * k, 0)), [(0, "worried+u"), (.9, "sad")]); dog(t); cop(t); med(t, T, MD[0], MD[1], 100, -14, d=6.0, lens=35, fstop=2.8)
@shot("v53_gaveup", 57.94, "town")
def _(t, T): milo(TX - 6.2, 2.0 - 1.6 * t, 0, t, walk(t, 1.3, 16, 6, 8, head=(22, 0, 0)), "sad", live=False); push(t, T, (TX - 5.0, -6.6, 2.4), (TX - 5.2, -6.2, 2.5), (TX - 6.2, 1.2, 4.0), 30, fstop=4)
# ================================================================= the weekend in bed (58.5 - 63.6)
@shot("v54_bed", 58.54, "bed")
def _(t, T): abed(t, [(0, "neutral"), (.8, "neutral+blink"), (.95, "neutral")]); push(t, T, (BX + 2.4, -6.8, 10.4), (BX + 2.0, -6.0, 10.0), (BX, 4.2, 3.0), 28, fstop=5)
@shot("v55_nothing", 59.90, "bed")
def _(t, T):  # nothing at all: the window goes from day to night
    X["mood2"] = ("night", ez(t / T)); abed(t, "neutral+u"); push(t, T, (BX - .4, -1.9, 9.4), (BX - .2, -1.5, 9.0), (BX + .55, 5.2, 3.0), 32, fstop=5)
@shot("v56_low", 61.04, "hall")
def _(t, T): machine(t, T, "LYING LOW", .98, (5.0, -5.6, 3.0), (4.2, -4.0, 3.4), (0, 8.6, 8.6))
@shot("v57_300", 62.68, "bed")
def _(t, T): j = max(0, t - .2); abed(t, [(0, "neutral"), (.24, "scared+u")], cz=max(0, .9 * j - 2.6 * j * j)); push(t, T, (BX + 1.4, -3.8, 8.6), (BX + 1.2, -3.2, 8.4), (BX, 5.0, 3.4), 32, fstop=5)
# ================================================================= Monday at school (63.6 - 74.1)
TB = (LX - 9.0, -2.1)  # the far bench of the first table; sitting kids face the camera
SIT = dict(lL=(88, 0, 0), lR=(88, 0, 0)); sitz = lambda s: 1.39 - 1.5 * s
@shot("v58_lunch", 63.56, "lunch")
def _(t, T):  # he brings his tray to the seat between two classmates
    for w, sx in (("kid2", -1), ("curly", 1)): act(w, TB[0] + sx * 2.9, TB[1], 0, t, dict(SIT, head=(0, -24 * sx, 0)), "smile", z=sitz(.85))
    y = 3.4 - 2.4 * t; r = milo(TB[0], y, 0, t, walk(t, 1.7, 22, 0, 2, aL=(60, 0, 0), aR=(60, 0, 0)), "smile", live=False); at(use("tray"), (TB[0], y - 1.5, 2.55 * .86 + .32)); push(t, T, (LX - 7.6, -12.2, 4.7), (LX - 7.9, -11.4, 4.6), (LX - 9, -1.0, 3.9), 26, fstop=6)
@shot("v59_scoot", 64.44, "lunch")
def _(t, T):  # he sits down; they slide away, one to each side, right out of the frame (stopping at its edge left two headless shoulders)
    k = ez((t - .15) / .7); milo(TB[0], TB[1], 0, t, dict(SIT, head=(0, 22 * math.sin(t * 4.2) * k, 0)), [(0, "smile"), (.75, "sad")], z=sitz(.86)); at(use("tray"), (TB[0], TB[1] - 1.9, 2.6))
    for w, sx in (("kid2", -1), ("curly", 1)): act(w, TB[0] + sx * (2.9 + 2.9 * k), TB[1], 0, t, dict(SIT, head=(0, -34 * sx, 0), lean=(0, 0, -7 * k * sx)), "scared", z=sitz(.85))
    push(t, T, (TB[0] + 1.2, -10.0, 4.4), (TB[0] + .8, -9.4, 4.3), (TB[0], TB[1], 3.9), 24, fstop=6)
TC = (DX + 3.9, 2.2); MC = (DX + .2, 1.8)  # the teacher and Milo, by the classroom door
@shot("v60_teacher", 65.64, "corr")
def _(t, T):  # at arm's length, leaning away
    milo(MC[0], MC[1], 62, t, dict(head=(-8, 0, 0)), "smile"); r = act("teacher", TC[0], TC[1], -58, t, dict(aL=(54, 0, 0), lean=(-9, 0, 0), head=(-4, 26, 0)), "worried"); hold("paper", r, "L", (-.2, -.1, .1), (0, 0, 0), 1.15)
    push(t, T, (DX + 2.7, -9.6, 4.2), (DX + 2.5, -8.9, 4.2), (DX + 2.2, 2.0, 4.5), 30, fstop=5)
@shot("v61_A", 66.48, "corr")
def _(t, T): milo(MC[0], MC[1], 0, t, dict(HOLD, head=(12, 0, 0)), [(0, "neutral"), (.5, "worried")], b=dict(k=.5, dz=-.3)); at(use("paper"), (MC[0], MC[1] - 1.34, 2.5), (-6, 0, 0), 1.5); act("teacher", MC[0] + 5.4, 3.0, -30, t, dict(lean=(-6, 0, 0)), "grin"); push(t, T, (MC[0] + .5, MC[1] - 6.6, 3.5), (MC[0] + .3, MC[1] - 6.0, 3.45), (MC[0], MC[1] - 1.0, 3.4), 35, fstop=5)
@shot("v62_nicest", 67.52, "corr")
def _(t, T):  # under the BE KIND banner; the hall gives him room
    x = CX - 1.5; y = 2.6 - 1.0 * t; milo(x, y, 0, t, walk(t, 1.7, 22, 0, 2, **wave(t, "R", 8)), "smile", live=False); act("junie", x - 3.7, 3.5, 32, t, dict(lean=(-8, 0, 0), aL=(20, 30, 0), aR=(20, 30, 0)), "scared"); act("finn", x + 3.8, 3.5, -32, t, dict(lean=(-8, 0, 0), aL=(20, 30, 0), aR=(20, 30, 0)), "scared")
    push(t, T, (x + .6, -8.4, 4.0), (x + .5, -7.9, 4.0), (x, 2.0, 5.7), 22, fstop=8)
@shot("v63_danger", 69.00, "corr")
def _(t, T): milo(CX - 1.5, -.6, 0, t, {}, "smile"); cam(t, [(0, (CX - 1.2, -6.1, 4.3), (CX - 1.5, -.6, 4.3), 40), (T, (CX - 1.4, -5.5, 4.3), (CX - 1.5, -.6, 4.3), 40)], fstop=2.8)
@shot("v64_alive", 70.20, "corr")
def _(t, T):  # he waves; they run
    # straight down the hall: Milo and his number on the left, far; the three run down the right side and leave past the camera (on a slant they ran in front of him and into the lens)
    milo(CX + 14.0, 2.2, -70, t, wave(t, "R", 9), "smile", b=dict(k=.8))  # (5 further down the hall than the BE KIND banner, which the frame cut in half)
    for i, (w, y) in enumerate((("junie", -2.0), ("finn", -2.7), ("june", -3.4))): rn(w, CX + 7.2 - 2.2 * i - 5.6 * t, y, -84, t, i * .37, "shout")
    push(t, T, (CX - 7.5, -1.0, 3.4), (CX - 8.4, -1.0, 3.5), (CX + 7.0, -1.0, 4.3), 28, fstop=6)
WP = (TX - 9.26, 59.4)  # the wanted poster on the post office
@shot("v65_poster", 71.44, "town")
def _(t, T):  # along the post office wall: the sign over the door, the poster under it, and Milo in front, who looks at it and then at us
    milo(TX - 5.8, 60.4, 185, t, [(0, dict(aL=(8, 22, 0), aR=(8, 12, 0), head=(-8, 12, 0))), (.85, dict(aL=(8, 22, 0), aR=(8, 12, 0), head=(-8, 12, 0))), (1.15, dict(aL=(8, 22, 0), aR=(8, 12, 0), head=(0, -24, 0)))], "worried", b=dict(k=.5))
    push(t, T, (TX - 3.4, 68.6, 6.0), (TX - 3.0, 67.8, 6.0), (TX - 9.0, 58.8, 4.85), 24, fstop=8)  # a little above him: his number stays under the sign, his arm stays off the poster
@shot("v66_smiling", 73.20, "town")
def _(t, T): push(t, T, (TX - 1.6, 59.7, 3.4), (TX - 2.6, 59.5, 3.4), (TX - 9.26, 59.4, 3.3), 40, fstop=8)
# ================================================================= the hallway (74.1 - 93.2)
def tiny(t, pose=None, face="worried+u", rot=24, pack=False, **k):
    r = act("tiny", TN[0], TN[1], rot, t, pose or dict(head=(-18, 10, 0)), face, **k)
    if pack: at(use("pack"), (TN[0] + .1, TN[1] - .62, 1.05), (0, 0, rot), .62)
    return r
def gang(t, f1="sly", f2="grin", f3="sly", look=0, pack=True, up=1.0, three=True):  # the three big kids round him, the backpack held high
    r1 = act("big1", TN[0] - 3.6, TN[1] - .5, 72, t, dict(aL=(168 * up, 6, 0), head=(6, -look * 50, 0)), f1); act("big2", TN[0] + 3.6, TN[1] - .5, -72, t, dict(aL=(10, 14, 0), aR=(10, 14, 0), head=(8, -look * 40, 0)), f2); three and act("big3", TN[0] + 2.2, TN[1] - 4.2, -160, t, dict(head=(6, -look * 50, 0)), f3)
    if pack: h = r1.hand("L"); at(use("pack"), (h.x, h.y, h.z - .15), (0, 0, 72), .8)
    return r1
K3 = (TN[0] + 3.6, TN[1] - 3.8); K1 = (K3[0] - 2.7, K3[1] + .9); K2 = (K3[0] - .1, K3[1] + 2.9); MH = (TN[0] + 8.6, TN[1] - 3.6)  # after "Hi": the three bunch up facing Milo (who stands at MH)
def bigs(t, face="scared+u", white=False, look=-14):
    for w, (x, y) in (("big3", K3), ("big1", K1), ("big2", K2)):
        r = act(w, x, y, 40, t, dict(head=(look, 0, 0), lean=(-5, 0, 0), aL=(6, 16, 0), aR=(6, 16, 0)), face, seed=x)
        if white: pale(r)
@shot("v67_hall", 74.10, "corr")
def _(t, T):  # past the WET FLOOR sign left over from Wednesday
    x = CX + 9.6 - .7 * t; milo(x, .2, -90, t, walk(t, .8, 12, 6, 7, head=(20, 0, 0)), "sad", live=False); cam(t, [(0, (x - 6.4, -3.6, 3.0), (x + .35, .2, 4.2), 26), (T, (x - 6.0, -3.9, 3.1), (x + .35, .2, 4.2), 26)], fstop=5)  # (aimed a little ahead of him and wide enough that the sign stays whole)
@shot("v68_saw", 75.88, "corr")
def _(t, T): gang(t); tiny(t, dict(aL=(160, 10, 0), aR=(160, 10, 0), head=(-22, -20, 0), dz=.1 * abs(math.sin(t * 6))), live=False); push(t, T, (TN[0] - 5.4, TN[1] - 14.6, 8.0), (TN[0] - 4.8, TN[1] - 13.6, 7.6), (TN[0], TN[1] - 1.0, 3.3), 28, fstop=6)
@shot("v69_first", 77.08, "corr")
def _(t, T): gang(t, three=False); tiny(t, dict(head=(-20, 0, 0)), rot=0); push(t, T, (TN[0] - .3, TN[1] - 6.4, 4.4), (TN[0] - .2, TN[1] - 5.8, 4.3), (TN[0], TN[1], 3.0), 40, fstop=2.8)
@shot("v70_pack", 77.92, "corr")
def _(t, T): gang(t, "grin", three=False); tiny(t, dict(aL=(160, 10, 0), aR=(160, 10, 0), head=(-24, -24, 0), dz=.14 * abs(math.sin(t * 6))), live=False); push(t, T, (TN[0] - .2, TN[1] - 7.0, 1.4), (TN[0] - .4, TN[1] - 6.4, 1.5), (TN[0] - 2.6, TN[1] - .5, 5.3), 26, fstop=5)
@shot("v71_cry", 78.80, "corr")
def _(t, T): gang(t, three=False); tiny(t, dict(head=(4, 0, 1.5 * math.sin(t * 11))), [(0, "sad"), (.6, "sad+tear")], 0, live=False); med(t, T, TN[0], TN[1], 0, 6, d=4.4, h=2.9, tz=3.0, lens=40, fstop=2.8)
@shot("v72_nothing", 79.92, "corr")
def _(t, T): milo(CX + 15.0, -.4, -62, t, dict(aL=(14, 30, 0), aR=(14, 30, 0), head=(0, 0, 5)), [(0, "neutral"), (.5, "smile")]); med(t, T, CX + 15.0, -.4, -62, -8, d=5.8, lens=35, fstop=2.8)  # past the end of the BE KIND banner (half of it was in the frame)
@shot("v73_hi", 80.88, "corr")
def _(t, T):  # past the back of a big kid: Milo walks up, and waves
    k = ez((t - .8) / .3); gang(t, "sly", "grin", "sly", k, three=False); act("big3", TN[0] + 2.2, TN[1] - 4.2, -160 + 60 * k, t, dict(head=(6, 0, 0)), "sly")
    x = MH[0] + 2.8 * (1 - ez(t / .85)); milo(x, MH[1], -62, t, (walk(t, 1.7, 22, 14, 2) if t < .85 else wave(t - .85, "L", 9)), "smile", live=t >= .85)
    push(t, T, (TN[0] - 1.2, TN[1] - 8.0, 4.4), (TN[0] - .7, TN[1] - 7.8, 4.4), (MH[0] - .6, MH[1], 4.5), 30, fstop=6)
@shot("v74_looked", 82.32, "corr")
def _(t, T): bigs(t, [(0, "worried"), (.25, "scared+u")], look=-4 - 12 * ez((t - .2) / .3)); push(t, T, front(K3[0], K3[1], 40, 9.6, 6, 3.9), front(K3[0], K3[1], 40, 8.9, 6, 3.9), (K3[0] - .4, K3[1] + .5, 4.75), 35, fstop=5)
@shot("v75_white", 83.18, "corr")
def _(t, T): bigs(t, "scared", t >= .12, -4); push(t, T, front(K3[0], K3[1], 40, 7.0, -4, 4.7), front(K3[0], K3[1], 40, 6.2, -4, 4.7), (K3[0], K3[1], 4.75), 40, fstop=4)
@shot("v76_back", 83.84, "corr")
def _(t, T):  # very carefully
    # side by side, both turned a little to the camera: the pack travels across the gap between them (before, the big kid's arms covered the little one)
    tiny(t, dict(aL=(60, 0, 0), aR=(60, 0, 0), head=(-14, -8, 0)), "awe", 45); b1 = act("big1", TN[0] + 4.0, TN[1], -62, t, dict(aL=(52, -6, 0), aR=(52, -6, 0), lean=(10, 0, 0), head=(-10, 24, 0)), "scared", live=False); pale(b1)
    k = ez(t / .7); at(use("pack"), (TN[0] + 2.35 - 1.2 * k, TN[1] - .9, 1.9 - .4 * k), (0, 0, 40), .7); push(t, T, (TN[0] + 2.3, TN[1] - 9.8, 3.6), (TN[0] + 2.1, TN[1] - 9.0, 3.6), (TN[0] + 2.0, TN[1] - .3, 3.3), 26, fstop=5)
@shot("v77_sorry", 85.00, "corr")
def _(t, T):  # one of them bows to Milo ...
    k = ez(t / .5); r = act("big3", MH[0] - 4.6, MH[1] + .6, 52, t, dict(lean=(46 * k, 0, 0), head=(14 * k, 0, 0), aL=(-20 * k, 6, 0), aR=(-20 * k, 6, 0)), "scared", live=False); pale(r); milo(MH[0], MH[1], -52, t, dict(aL=(20, 20, 0), aR=(20, 20, 0)), "worried"); tiny(t, face="smile", pack=True)
    push(t, T, (MH[0] - 1.8, MH[1] - 10.0, 3.9), (MH[0] - 1.7, MH[1] - 9.3, 3.9), (MH[0] - 1.6, MH[1] + .3, 4.2), 26, fstop=5)
@shot("v78_door", 86.20, "corr")
def _(t, T):  # ... and to the door
    k = ez(t / .4); r = act("big3", DX + .3, 1.0, 180, t, dict(lean=(50 * k, 0, 0), aL=(-24 * k, 6, 0), aR=(-24 * k, 6, 0)), "scared", live=False); pale(r); milo(DX + 3.3, -.6, -24, t, dict(head=(0, -30, 0)), [(0, "worried"), (.4, "smile")])
    push(t, T, (DX + 2.3, -8.8, 4.0), (DX + 2.1, -8.1, 4.0), (DX + 1.6, 2.0, 4.4), 24, fstop=6)
@shot("v79_up", 87.00, "corr")
def _(t, T): r = tiny(t, dict(head=(-26, 0, 0), aL=(40, -10, 0), aR=(40, -10, 0)), "awe+u", 0, pack=False); at(use("pack"), (TN[0], TN[1] - .95, 1.25), (0, 0, 0), .62); push(t, T, (TN[0] + .4, TN[1] - 4.6, 5.4), (TN[0] + .3, TN[1] - 4.0, 5.2), (TN[0], TN[1], 2.75), 35, fstop=2.8)
@shot("v80_best", 88.84, "corr")
def _(t, T): tiny(t, dict(UP, head=(-22, 0, 0), dz=.16 * abs(math.sin(t * 6))), "happy", 0, live=False); at(use("pack"), (TN[0] + 1.6, TN[1] - .4, 0), (0, 0, -20), .62); push(t, T, (TN[0] + .5, TN[1] - 5.6, 4.9), (TN[0] + .4, TN[1] - 5.0, 4.7), (TN[0], TN[1], 3.0), 35, fstop=2.8)
@shot("v81_nobody", 90.26, "corr")
def _(t, T): milo(TN[0] + .1, TN[1] - 3.2, 0, t, dict(head=(10, 0, 0)), [(0, "awe"), (1.1, "smile+tear")]); push(t, T, front(TN[0] + .1, TN[1] - 3.2, 0, 5.6, 8, 2.9), front(TN[0] + .1, TN[1] - 3.2, 0, 4.9, 6, 3.0), (TN[0] + .1, TN[1] - 3.2, 4.3), 35, fstop=2.8)  # (clear of the ROOM 10 sign: the frame, then his number, cut it in half)
@shot("v82_gotit", 92.20, "corr")
def _(t, T): milo(TN[0] + .1, TN[1] - 3.2, 0, t, dict(head=(-4, 0, 0)), [(0, "smile"), (.3, "awe"), (.66, "grin")]); med(t, T, TN[0] + .1, TN[1] - 3.2, 0, -10, d=6.0, inn=1.3, lens=35, fstop=2.8)
# ================================================================= the idea (93.2 - 101.8): somebody is always number one
PD = (0, -3.0)  # the podium, in front of the machine
def pod(t, top="numberone", pose=None, face="neutral", k=0.0, dz=0.0):  # dz lifts the number: from a low camera the point of Number One's hood covers its label
    at(use("podium"), (PD[0], PD[1], 0)); screen("#1" if top != "vmilo" else "", "red"); X["mood2"] = ("hall", k)
    if top == "vmilo": r = milo(PD[0], PD[1], 0, t, pose, face, z=2.2, b=False, wear=("cape",))
    else:
        r = act(top, PD[0], PD[1], 0, t, pose or dict(aL=(8, 20, 0), aR=(8, 20, 0)), face, z=2.2)
        for o in X["rday"]: o.location.z = 60  # no banner behind Number One: from these low cameras it sat half hidden behind his number
    badge(r, "#1", slot=0, dz=dz); return r
HELP["pod"] = ("vmilo", "numberone")
@shot("v83_number1", 93.18, "hall", "night")
def _(t, T): pod(t, dz=.7); push(t, T, (3.0, -14.0, 1.6), (2.2, -12.6, 1.9), (0, -3, 6.2), 26, fstop=6)
@shot("v84_mean", 95.20, "hall", "night")
def _(t, T): pod(t, pose=dict(lean=(10, 0, 0), head=(8, 0, 0), aL=(8, 20, 0), aR=(8, 20, 0))); push(t, T, (-.6, -10.6, 7.0), (-.4, -9.0, 7.2), (0, -3, 7.9), 35, fstop=4)
@shot("v85_scary", 96.10, "hall", "night")
def _(t, T):
    pod(t, pose=dict(aL=(150, 40, 0), aR=(150, 40, 0), lean=(8, 0, 0)), dz=.6)
    for w, x in (("kid2", -2.9), ("curly", 2.9)): act(w, x, -9.6, 180, t, dict(lean=(-12, 0, 0), aL=(120, 30, 0), aR=(120, 30, 0), head=(-20, 0, 0)), "scared")
    push(t, T, (.4, -16.4, 2.2), (.3, -15.6, 2.4), (0, -3, 6.6), 24, fstop=6)
@shot("v86_me", 97.04, "hall", "night")
def _(t, T): pod(t, "vmilo", wave(t, "R", 9), "smile", ez(t / .35)); [setattr(o.location, "z", 60) for o in X["rday"]]; push(t, T, (1.4, -10.4, 4.6), (1.2, -9.6, 4.8), (0, -3, 6.6), 32, fstop=4)
@shot("v87_carts", 97.90, "town")
def _(t, T):  # the same cart, the same kid, now with a cape
    y = -19.6 + 1.8 * ez(t / (T - .3)); at(use("cart"), (TX - 7.4, y, .1), (0, 0, 180)); r = milo(TX - 7.4, y - 2.35, 180, t, walk(t, 1.9, 20, 0, 2, aL=(62, 4, 0), aR=(62, 4, 0), head=(0, 40, 0)) if t < T - .3 else dict(aL=(62, 4, 0), aR=(62, 4, 0), head=(0, 40, 0)), "grin", live=False, b=False); badge(r, "#1")
    push(t, T, (TX + 1.4, -12.4, 3.0), (TX + .8, -12.8, 3.1), (TX - 7.4, -19.4, 3.9), 24, fstop=5)
@shot("v88_top", 99.36, "hall")
def _(t, T):
    pod(t, "vmilo", dict(aL=(150, 30, 0), aR=(150, 30, 0)), "happy", 1); r = act("numberone", -4.9, -8.4, 158, t, dict(head=(-20, 0, 0)), "neutral"); act("brick", 5.2, -8.0, -158, t, dict(head=(-20, 0, 0)), "neutral")
    push(t, T, (.6, -20.4, 8.8), (.5, -19.5, 8.6), (0, -4, 5.0), 26, fstop=6)
@shot("v89_scary2", 100.24, "hall")
def _(t, T):  # the scary ones leave; he waves them off, nicely
    pod(t, "vmilo", wave(t, "R", 7), "smile", 1); act("numberone", -3.0, -9.6 - 1.1 * t, 0, t, walk(t, 1.2, 14, 6, 10, head=(24, 0, 0)), "neutral", live=False); act("brick", 3.1, -8.8 - 1.1 * t, 0, t, walk(t + .4, 1.2, 14, 6, 10, head=(24, 0, 0)), "sad", live=False)
    push(t, T, (.5, -26.0, 3.6), (.4, -25.4, 3.8), (0, -7, 5.0), 28, fstop=6)
# ================================================================= home: the cape, the cat, the laugh (101.8 - 106.6)
@shot("v90_home", 101.80, "home")
def _(t, T): x = OX - 5.2 + 5.6 * t; milo(x, -4.1, 80, t, run(t, 2.9), "grin", live=False); push(t, T, (OX + 4.6, -15.2, 2.8), (OX + 4.2, -14.7, 2.9), (OX - 1.2, -3.4, 4.2), 22, fstop=5)
RM = (BX + 4.9, -3.2)  # where he stands in his room
def noposter(): X["poster"].location.z = 60  # the Captain Bright poster hangs right behind this spot: his number covered half of it, so these shots take it off the wall (it is in v32)
@shot("v91_cape", 102.52, "bed")
def _(t, T): noposter(); k = ez((t - .38) / .25); milo(RM[0], RM[1], -10, t, dict(aL=(12 + 30 * k, 16 + 26 * k, 0), aR=(12 + 30 * k, 16 + 26 * k, 0), head=(-8 * k, 0, 0)), [(0, "determined"), (.38, "grin")]); push(t, T, (RM[0] - 1.0, RM[1] - 8.0, 3.0), (RM[0] - .8, RM[1] - 7.2, 3.1), (RM[0], RM[1], 4.4), 28, fstop=5)
@shot("v92_catcape", 103.28, "bed")
def _(t, T):  # the cat, from behind: HENCHMAN
    noposter(); milo(RM[0], RM[1] + 1.4, 0, t, dict(head=(16, 0, 0)), "happy", b=dict(k=.5, dz=-.25)); kitty(RM[0] - .1, RM[1] - 2.3, 0, 180, s=1.25); push(t, T, (RM[0] + .2, RM[1] - 7.4, 4.9), (RM[0] + .1, RM[1] - 6.9, 4.7), (RM[0], RM[1] - 1.6, 2.45), 25, fstop=8)
@shot("v93_laugh", 104.34, "bed")
def _(t, T): noposter(); g = .05 * abs(math.sin(t * 9)); milo(RM[0], RM[1], 0, t, dict(aL=(150, 34, 0), aR=(150, 34, 0), head=(-14, 0, 0), dz=g), "shout", live=False); kitty(RM[0] - 1.9, RM[1] - 1.4, 0, -30, s=1.25); push(t, T, (RM[0] - 1.6, RM[1] - 8.4, 1.5), (RM[0] - 1.4, RM[1] - 7.8, 1.7), (RM[0] - .4, RM[1], 4.3), 26, fstop=5)
@shot("v94_giggle", 105.32, "bed")
def _(t, T): noposter(); g = .06 * abs(math.sin(t * 9)); milo(RM[0], RM[1], 0, t, dict(aL=(40, -16, 0), aR=(40, -16, 0), head=(6, 0, 3 * math.sin(t * 9)), dz=g), "happy", live=False); med(t, T, RM[0], RM[1], 0, -10, d=5.6, lens=35, fstop=2.8)
# ================================================================= the first evil thing (106.6 - 114.6)
LQ = [("kid2", LX - 17.2), ("curly", LX - 13.8), ("junie", LX - 10.4)]; LY = 5.3; CUT = LX - 20.2; END_ = LX - 7.0  # the lunch line (its head is at the trays, left), where he cuts in, and its back
def line(t, face="smile", rot=-90, yaw=0, lean=0):
    for i, (w, x) in enumerate(LQ): act(w, x, LY, rot, t, dict(head=(0, yaw if not callable(yaw) else yaw(x), 0), lean=(lean, 0, 0)), face, seed=i * 3)
@shot("v95_evil", 106.64, "lunch")
def _(t, T): line(t); y = 2.6 - 2.3 * t; milo(LX + 1.0, y, 14, t, walk(t, 1.8, 26, 22, 2), "sly", live=False); cam(t, [(0, (LX + 2.2, y - 12.5, 4.6), (LX + 1.0, y, 3.7), 50), (T, (LX + 1.8, y - 12.0, 4.6), (LX + 1.0, y, 3.7), 50)], fstop=4)  # long lens, level: the LUNCH sign stays above the frame (it sat half hidden behind the number)
@shot("v96_cut", 108.48, "lunch")
def _(t, T):  # he steps in at the front
    k = ez(t / .45); line(t, [(0, "smile"), (.45, "awe")], lean=-6 * k); milo(CUT, LY - 3.2 * (1 - k), -90 + 60 * (1 - k), t, {} if t > .45 else walk(t, 2.2, 22, 14, 2), [(0, "sly"), (.6, "worried")], live=t > .45)
    push(t, T, (LX - 28.4, -3.0, 4.3), (LX - 27.8, -2.4, 4.3), (LX - 17.6, 5.0, 4.2), 28, fstop=6)
@shot("v97_bad", 109.44, "lunch")
def _(t, T): line(t, "awe"); milo(CUT, LY, -90, t, dict(head=(8, 30 * math.sin(t * 5), 0), aL=(20, -10, 0), aR=(20, -10, 0)), [(0, "worried"), (.4, "sad")], b=dict(k=.5)); med(t, T, CUT + 1.2, LY, -90, 37, d=7.0, tz=4.6, lens=30, inn=.3, fstop=4)  # two heads: his, and the kid he cut in front of
@shot("v98_back", 110.22, "lunch")
def _(t, T):  # all the way to the back (the cape from behind; every head follows him)
    x = CUT + 1.4 + (END_ - CUT - 1.4) * ez(t / (T - .12)) ; u = min(1, t / (T - .12)); y = LY - ((2.9 * math.sin(math.pi * u) ** .5) if u < .5 else (1.1 + 1.8 * math.sin(math.pi * u) ** .5)); line(t, "awe", yaw=lambda q: max(0, min(75, 40 + (x - q) * 10)))
    milo(x, y, 90, t, walk(t, 2.4, 26, 18, 6, head=(14, 0, 0)), "sad", live=False); push(t, T, (LX - 27.2, -1.6, 4.6), (LX - 26.2, -1.2, 4.6), (LX - 13.5, 5.2, 4.3), 28, fstop=6)  # (he stops a step outside the line, so the kids in front do not hide him)
@shot("v99_mind", 111.32, "hall")
def _(t, T): machine(t, T, "MIND GAMES", 1.04, (-.8, -7.6, 4.6), (-.5, -5.4, 5.2), (0, 8.6, 9.4), 26)
@shot("v100_299", 113.10, "lunch")
def _(t, T):  # at the back of the line: 299
    line(t, "awe", 90, 0); k = ez((t - .5) / .3); milo(END_, LY, 40, t, dict(head=(-14 + 12 * k, 0, 0), aR=(8 + 150 * k, 10 + 14 * k, 0)), [(0, "worried+u"), (.3, "awe+u"), (.62, "grin")]); med(t, T, END_, LY, 40, -20, d=6.0, lens=35, fstop=5)
# ================================================================= the villain (114.6 - 123)
@shot("v101_done", 114.58, "town")
def _(t, T): y = 21.0 - 3.0 * t; milo(TX, y, 0, t, walk(t, 1.9, 28, 24, 2), "smile", live=False); kitty(TX + 2.3, y + 1.0 + .1 * math.sin(t * 12), .05 * abs(math.sin(t * 12)), 0, s=1.2); cam(t, [(0, (TX + .9, y - 8.6, 1.9), (TX + .3, y, 4.2), 28), (T, (TX + .7, y - 8.0, 2.0), (TX + .3, y, 4.2), 28)], fstop=6)
@shot("v102_greatest", 115.88, "town")
def _(t, T):  # low angle, cape, sky
    k = ez(t / .5); milo(TX, 12.0, 0, t, dict(aL=(8 + 152 * k, 20 + 8 * k, 0), aR=(8 + 152 * k, 20 + 8 * k, 0), head=(-10 * k, 0, 0)), [(0, "smile"), (.4, "grin")]); kitty(TX + 1.0, 10.2, 0, 10, s=1.2); push(t, T, (TX - 1.6, 5.2, .8), (TX - .9, 5.6, .9), (TX + .2, 12.0, 4.6), 24, fstop=6)
@shot("v103_nice", 117.72, "town")
def _(t, T):  # really, really nice about it: lunch for the hero's dog, again
    r = milo(MD[0], MD[1], MR, t, [(0, dict(aL=(56, 8, 0))), (.6, dict(aL=(46, 30, 0), head=(12, 0, 0), lean=(8, 0, 0)))], "happy"); hold("sandwich", r, "L", (0, 0, .05), s=1.3); dog(t, .18 * abs(math.sin(t * 7))); cop(t, "smile"); kitty(TX - 4.6, 11.0, 0, 110, s=1.2)
    push(t, T, (TX + 7.4, 12.8, 2.8), (TX + 6.8, 13.2, 3.0), (TX - 7.0, 14.2, 4.4), 26, fstop=6)
@shot("v104_calls", 119.70, "hall")
def _(t, T):  # the next kid the machine calls a villain gets a welcome kit, from him
    screen("VILLAIN", "red"); [setattr(o.location, "z", 60) for o in X["rday"]]; r = act("june", 0, P[1], -8, t, dict(head=(4, 26 * ez((t - .9) / .3), 0)), [(0, "scared"), (1.0, "awe")], z=P[2]); badge(r, "#1000", age=t + .4, slot=1, k=.6); m = milo(2.9, 1.6, -28, t, dict(aL=(58, -4, 0), aR=(58, -4, 0), head=(-6, 0, 0)), "smile", b=dict(k=.55)); at(use("kit"), (2.9 - .62, 1.6 - 1.2, 1.72), (0, 0, -28))  # (no cat here: the caption needs the bottom of this frame, the kit needs the middle)
    push(t, T, (-1.6, -9.0, 4.4), (-1.3, -8.2, 4.5), (1.6, 3.4, 5.4), 26, fstop=6)
shot("v105_loop", 121.36, "hall")(lambda t, T: hook(t, T, [(0, "smile"), (.62, "grin")]))
