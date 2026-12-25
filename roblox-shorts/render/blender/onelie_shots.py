# The shots of One Lie, on the clock of the approved voice (S/long/onelie_final.words.json). Each: t = seconds into the shot, T = its length. Loaded by onelie.py.
# Sets: home (Ben's porch, origin; the road along x at y -10), walk (home + road + plant), plant (gate at x 72), town (shops at x 300), gp (Grandpa's porch at x 200).
PL = (2.0, 2.4)  # the porch light (shadows run away from it)
BZ = .5  # porch deck height
def push(t, T, a, b, tg, l0, l1=None, tg2=None, **k): cam(t, [(0, a, tg, l0), (T, b, tg2 or tg, l1 or l0)], **k)
def wk(who, x, y, rot, t, s=0, face="smile", rate=1.7, amp=24, arms=18, sh=None, z=0, scale=1, shd=None, src=None, **k): return act(who, x, y, rot, t, walk(t + s, rate, amp, arms, 2, **k), face, z=z, scale=scale, live=False, sh=sh, shd=shd, src=src)
# ---------------- the porch two-shot: Ben left (x -1.5), Dad right (x 1.5), both on the deck under the porch light
def two(t, fa="neutral", fb="neutral", pa=None, pb=None, sha=None, shb=None, bx=-1.5, dx=1.5, ra=16, rb=-16, by=1.4, dy=1.6, box_=True, da=None, db=None, la=.55, lb=.55):
    a = act("ben", bx, by, ra, t, pa or dict(head=(-8, 0, 0)), fa, z=BZ, scale=.88, sh=sha, src=None if da else PL, shd=da, shl=la); b = act("hank", dx, dy, rb, t, pb or dict(head=(10, 0, 0)), fb, z=BZ, sh=shb, src=None if db else PL, shd=db, shl=lb)
    if box_: lunch(b, "R")
    return a, b
def ben_cu(t, T, face="neutral", pose=None, dy=0, push_=.5, lens=42, sh=None, x=-1.5, y=1.4, rot=16, **k):
    a = act("ben", x, y, rot, t, pose or dict(head=(-8, 0, 0)), face, z=BZ, scale=.88, sh=sh, src=PL); push(t, T, (x - .1, y - 5.3 - dy, 4.4), (x - .1, y - 5.3 - dy + push_, 4.45), (x, y, 4.55), lens, **k); return a
def dad_cu(t, T, face="neutral", pose=None, dy=0, push_=.5, lens=42, sh=None, x=1.5, y=1.6, rot=-16, box_=True, **k):
    b = act("hank", x, y, rot, t, pose or dict(head=(10, 0, 0)), face, z=BZ, sh=sh, src=PL); push(t, T, (x + .1, y - 5.7 - dy, 5.0), (x + .1, y - 5.7 - dy + push_, 5.0), (x, y, 5.05), lens, **k)
    if box_: lunch(b, "R")
    return b
# ---------------- the plant gate: Ben right (y -11.6), Dad left (y -8), both facing -x, the floodlights behind them
GX0, GY = 66.6, -10.0; FL = (74, -10)
def gate2(t, fa="neutral", fb="neutral", pa=None, pb=None, sha=1, shb=0, box_=True, bx=GX0 - .4, by=-12.8, dx=GX0 + .3, dy=-7.6, ra=-90, rb=-90, la=.5, lb=1.25, sda=(-.9, -.45), sdb=(-.8, -.6)):  # the gate floodlight is behind them: shadows run out toward the camera
    a = act("ben", bx, by, ra, t, pa or dict(head=(-6, 0, 0)), fa, scale=.88, sh=sha, shd=sda, shl=la); b = act("hank", dx, dy, rb, t, pb or dict(head=(8, 0, 0)), fb, sh=shb, shd=sdb, shl=lb)
    if box_: lunch(b, "R")
    return a, b
# ================================================================= HOOK: frame 1 is the climax face, flat-lit, and the same shot comes back at the climax
def gate_look(t, T):
    a, b = gate2(t, "worried+d", "neutral", dict(head=(10, -26, 0), aL=(6, 6, 0), aR=(4, 6, 0)), dict(head=(2, 22, 0)), bx=66.0, by=-13.0, dx=69.0, dy=-11.1); X["key"] = 2.6; X["rimk"] = .6; push(t, T, (63.0, -13.1, 4.3), (63.1, -13.1, 4.3), (66.0, -12.7, 3.9), 40, 42)  # face first: eye level, 40 mm, head ~38 % of the frame, push-in 1.05x  # wide lens, close: the face fills the top, the two shadows sit on the road below
shot("a00_gate", 0.0, "plant", "plant")(gate_look)
@shot("a01_town", 1.22, "town", "day")
def _(t, T):
    wk("dent", SX - 2.2, 3 - 1.5 * t, 0, t, 0, "smile", sh=1); wk("themayor", SX + 2.6, 8 - 1.3 * t, 10, t, .4, "grin", sh=1); wk("jdad", SX - 1.0, 15 - 1.6 * t, -8, t, .8, "happy", sh=1); dogs(t, SX - 1.0, 13.5 - 1.6 * t, n=4, spread=2.2)
    wk("milo", SX + 5.5, 9 + t, 180, t, .2, "smile", z=.22, scale=.85, sh=None); push(t, T, (SX + .4, -9.5, 5.2), (SX + .2, -8.2, 4.8), (SX, 6, 3.4), 28)
@shot("a02_spend", 2.54, "town", "day")
def _(t, T):
    w = 1 if t > 1.2 else 0; b = act("dent", SX - 1.2, 1.0, 8, t, [(0, dict(aR=(60, 20, 0), head=(0, 0, 0))), (1.0, dict(aR=(60, 20, 0), head=(14, 0, 0)))], [(0, "smile"), (1.1, "worried")], sh=w); cam(t, [(0, (SX - 2.6, -11.5, 3.6), (SX - .4, -1.0, 2.4), 30), (T, (SX - 1.8, -10.6, 3.4), (SX - .2, -1.0, 2.3), 31)])
@shot("a03_see", 4.78, "town", "day")
def _(t, T):
    act("dent", SX - 1.2, 1.0, 180, t, dict(head=(4, 0, 0)), "worried", sh=1, shd=(.6, -.8)); act("junie", SX + 3.2, -4.6, -24, t, dict(aR=(70, 0, 0), head=(6, -10, 0)), "grin", scale=.86, sh=0); act("milo", SX + 4.2, -3.4, -34, t, dict(aL=(50, 20, 0), head=(4, 0, 0)), "happy", scale=.85, sh=0)
    act("kid2", SX - 4.8, -4.2, 26, t, dict(aR=(90, -10, 0), head=(8, 10, 0)), "grin", scale=.85, sh=0); push(t, T, (SX + .6, -12.4, 4.2), (SX + .2, -11.4, 3.9), (SX, -2, 2.2), 28)
# ---------------- "My dad has never used his. Not once in my whole life. I get him ten minutes a day, and I thought he was boring."
@shot("a04_dad", 5.84)
def _(t, T): two(t, "neutral", "neutral", dict(head=(-10, 6, 0)), dict(head=(8, -4, 0))); push(t, T, (1.6, -4.6, 5.0), (1.5, -4.0, 5.0), (1.4, 1.6, 5.0), 40)
@shot("a05_notonce", 7.08)
def _(t, T): ben_cu(t, T, [(0, "neutral"), (.5, "neutral+l")], dict(head=(-12, 10, 0)), push_=.4)
@shot("a06_ten", 8.20)
def _(t, T): two(t, "smile", "smile", dict(head=(-8, 8, 0), aL=(20, 10, 0)), dict(head=(10, -8, 0))); push(t, T, (0, -7.3, 4.2), (0, -6.3, 4.1), (0, 1.5, 4.2), 30)
@shot("a07_boring", 9.34)
def _(t, T): ben_cu(t, T, [(0, "neutral"), (.3, "neutral+r"), (.8, "neutral")], dict(head=(-2, 0, 4)), push_=.3)
@shot("a08_wrong", 10.40, "plant", "plant")
def _(t, T): a, b = gate2(t, [(0, "neutral+d"), (.5, "sad")], "neutral", dict(head=(22, -30, 0), aL=(6, 6, 0)), dict(head=(2, 18, 0))); X["key"] = 2.2; X["rimk"] = .8; push(t, T, (62.4, -12.0, 3.6), (63.2, -11.9, 3.5), (66.4, -11.4, 3.7), 40)
# ================================================================= THE DUMB LIES
@shot("a09_dads", 11.98, "town", "day")
def _(t, T):
    wk("themayor", SX + 1.6, 6 - 1.4 * t, 4, t, 0, "grin", sh=1); wk("dent", SX - 2.6, 10 - 1.5 * t, -6, t, .5, "smile", sh=1); wk("jdad", SX - .2, 17 - 1.5 * t, 6, t, .9, "happy", sh=1); dogs(t, SX - .2, 15.6 - 1.5 * t, n=6, spread=2.4)
    push(t, T, (SX - .6, -7.4, 3.2), (SX + .4, -6.6, 3.4), (SX, 6, 3.6), 30)
@shot("a10_dumbest", 13.66, "town", "day")
def _(t, T): act("ben", SX - 4.4, -5.2, 30, t, dict(head=(-4, 0, 10 * math.sin(t * 7)), aL=(30, 20, 0)), "grin", z=0, scale=.88, sh=0); push(t, T, (SX - 4.8, -9.6, 4.3), (SX - 4.6, -9.1, 4.35), (SX - 4.4, -5.2, 4.2), 42)
@shot("a11_dentist", 14.52, "town", "day")
def _(t, T): act("dent", SX + 6.4, -1.0, -60, t, dict(aR=(40, 30, 0), head=(4, 0, 0)), "happy", z=.22, sh=1, shd=(-.1, -1)); push(t, T, (SX + 1.0, -8.0, 4.4), (SX + 2.0, -7.4, 4.5), (SX + 6.0, -1.0, 4.8), 34, tg2=(SX + 6.0, -.4, 4.9))
@shot("a12_wonthurt", 16.76, "town", "day")
def _(t, T):
    k = ez((t - .95) / .5); w = 1 if t > .88 else 0; act("dent", SX + 6.4, -1.0, -40, t, dict(aR=(120, 20, 0), head=(2 + 8 * k, 0, 0)), [(0, "grin"), (.95, "worried")], z=.22, sh=w, shd=(-.2, -.98))
    cam(t, [(0, (SX + 7.6, -9.8, 3.2), (SX + 6.3, -2.0, 2.5), 30), (T, (SX + 7.2, -9.0, 3.0), (SX + 6.2, -2.3, 2.4), 31)])
@shot("a13_mayor", 18.72, "town", "day")
def _(t, T):
    b = act("themayor", SX + 2.6, 14, -20, t, dict(aR=(78, 4, 0), aL=(30, 24, 0), head=(-4, 0, 6), lean=(-4, 0, 0)), [(0, "grin"), (.9, "happy"), (1.7, "grin")], sh=1, shd=(.5, -.86)); h = b.hand("R"); at(use("pizza"), (h.x, h.y - .35, h.z + .15), (0, 0, 0)); push(t, T, (SX + 1.0, 6.0, 5.4), (SX + 1.4, 7.2, 4.8), (SX + 2.6, 14, 4.6), 32, tg2=(SX + 2.6, 14, 4.2))
@shot("a14_junedad", 20.88, "town", "day")
def _(t, T): y = 7 - 1.4 * t; wk("jdad", SX - .6, y, 6, t, 0, "happy", sh=1, shd=(.6, -.8), aL=(40, 30, 0)); dogs(t, SX - .6, y - 1.0, n=11, spread=3.2); push(t, T, (SX + .8, y - 9.0, 3.0), (SX + .8, y - 8.0, 2.8), (SX - .6, y, 3.0), 30, linear=True)
@shot("a15_lastdog", 23.28, "town", "day")
def _(t, T):
    b = act("jdad", SX - .4, 1.0, 10, t, dict(aL=(84, -14, 0), aR=(84, 14, 0), head=(6, 0, 0)), "happy", sh=1); e = X["dogs"][1]; F.COL["dogs"].hide_render = False; h = bp(b, (0, -1.5, .9)); e.location = (h.x, h.y, h.z - .4); e.rotation_euler = (0, 0, math.radians(10 + 5 * math.sin(t * 8))); e.scale = (.8,) * 3
    act("junie", SX + 3.0, 1.6, -14, t, dict(head=(0, -10, 0), aL=(6, 6, 0)), [(0, "neutral"), (.6, "neutral+l")], scale=.86, sh=0); push(t, T, (SX + .9, -5.0, 4.6), (SX + .7, -4.5, 4.6), (SX + .9, 1.0, 4.4), 36)
@shot("a16_eleven", 24.66, "town", "day")
def _(t, T): act("jdad", SX - .4, 2.0, 0, t, dict(aL=(30, 40, 0), aR=(30, 40, 0), head=(16, 0, 0)), "worried", sh=1); dogs(t * 1.3, SX - .4, -.4, n=11, spread=3.0); push(t, T, (SX + .4, -5.6, 1.4), (SX + .2, -4.9, 1.5), (SX - .4, -.4, 1.2), 30, tg2=(SX - .4, .2, 1.6))
@shot("a17_rule", 25.84, "town", "day")
def _(t, T): act("ben", SX - 4.2, -5.6, 20, t, [(0, dict(aR=(120, 10, 0), head=(-4, 0, 0))), (.4, dict(aR=(150, 0, 0), head=(-6, 0, 0)))], [(0, "smile"), (.4, "sly")], scale=.88, sh=0); push(t, T, (SX - 4.4, -10.4, 4.5), (SX - 4.2, -9.8, 4.4), (SX - 4.2, -5.6, 4.3), 40)
@shot("a18_twice", 27.24, "town", "day")
def _(t, T): act("jdad", SX - .4, 2.0, 6, t, dict(aR=(150, 0, 0), head=(0, 0, 0)), [(0, "happy"), (1.0, "grin")], sh=1); dogs(t + 2, SX - .4, -.2, n=3, spread=2.0); push(t, T, (SX - .2, -3.2, 4.8), (SX + .2, -3.6, 4.7), (SX - .4, 2.0, 4.8), 40)
@shot("a19_one", 28.92, "town", "day")
def _(t, T): act("ben", SX - 4.2, -5.6, 20, t, dict(aR=(150, 0, 0), head=(-6, 0, 0)), [(0, "neutral"), (.3, "sly")], scale=.88, sh=0); push(t, T, (SX - 4.0, -9.2, 4.5), (SX - 4.0, -8.8, 4.45), (SX - 4.2, -5.6, 4.3), 44)
# ---------------- Grandpa: "I'm sixty" for thirty years. One lie. He's ninety.
def gpshot(t, face="smile", pose=None, paper=True):
    r = act("gramps", GX - 1.7, 1.0, 0, t, pose or dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(60, 8, 0), head=(14, 0, 0)), face, z=-.06, sh=1, shd=(.7, -.7), shl=.7); at(use("cup"), (GX + 2.7, -.1, 2.11))
    if paper: h = bp(r, (0, -1.5, .5)); at(use("paper"), (h.x, h.y, h.z), (-20, 0, 0))
    return r
@shot("a20_grandpa", 29.92, "gp", "day")
def _(t, T): gpshot(t); push(t, T, (GX + .6, -9.0, 4.2), (GX + .4, -7.8, 4.0), (GX - .4, .8, 3.0), 30)
@shot("a21_thirty", 31.58, "gp", "day")
def _(t, T): gpshot(t, [(0, "smile"), (.5, "grin")], dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(120, 20, 0), head=(4, 0, 0)), paper=False); push(t, T, (GX - 1.6, -4.0, 4.6), (GX - 1.5, -3.6, 4.6), (GX - 1.7, 1.0, 4.5), 42)
@shot("a22_onelie", 32.54, "gp", "day")
def _(t, T): gpshot(t, "grin", dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(150, 0, 0), head=(6, 0, 0)), paper=False); push(t, T, (GX - 1.0, -3.8, 4.0), (GX - .8, -3.3, 3.95), (GX - 1.7, 1.0, 3.9), 40)
@shot("a23_ninety", 33.14, "gp", "day")
def _(t, T): gpshot(t, "smile+blink", dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(40, -8, 0), aR=(40, 8, 0), head=(22, 0, 0)), paper=False); push(t, T, (GX + 1.4, -2.6, 3.0), (GX + 1.6, -2.2, 2.9), (GX + 2.0, .6, 2.6), 40)
# ================================================================= BEN AND DAD, EVERY NIGHT AT NINE
@shot("a24_ben", 33.82, "home", "day")
def _(t, T): act("ben", -1.2, -1.2, 0, t, [(0, dict(aR=(20, 10, 0))), (.3, dict(aR=(150, 14 + 10 * math.sin(t * 9), 0), head=(-4, 0, 4)))], [(0, "neutral"), (.3, "smile")], z=BZ, scale=.88, sh=0, shd=(.6, -.8)); push(t, T, (-1.0, -7.2, 4.2), (-1.0, -6.4, 4.3), (-1.2, -1.2, 4.3), 36)
@shot("a25_nights", 35.36, "walk", "night")
def _(t, T): x = 11 - 2.2 * t; r = wk("hank", x, -8.2, -90, t, 0, "neutral", 1.6, 22, 14, head=(6, 0, 0)); lunch(r, "R"); X["moonat"] = (420, 360, 200); push(t, T, (x - 6.8, -9.2, 3.4), (x - 7.2, -9.4, 3.3), (x, -8.2, 4.2), 32, linear=True, tg2=(x + 2, -8.2, 4.6))
@shot("a26_nine", 36.10)
def _(t, T): act("ben", -1.5, .6, 8, t, dict(head=(-6, -20 + 24 * ez((t - .6) / .5), 0)), [(0, "neutral"), (.8, "smile")], z=BZ, scale=.88, sh=None); push(t, T, (1.4, -11.5, 2.4), (1.0, -10.1, 2.6), (0, 1.1, 4.0), 28, tg2=(0, 1.5, 4.3))
@shot("a27_door", 37.72)
def _(t, T):
    k = ez(t / .7); X["door"].rotation_euler = (0, 0, math.radians(84 * k)); y = 2.75 - 1.15 * ez((t - .4) / .9); b = act("hank", 1.4, y, -10, t, walk(t, 1.4, 14, 8, 2, head=(8, -6, 0)) if t < 1.3 else dict(head=(10, -8, 0)), "smile", z=BZ, live=False); lunch(b, "R")
    act("ben", -1.5, 1.0, 16, t, dict(head=(-10, 8, 0)), [(0, "neutral"), (.4, "happy")], z=BZ, scale=.88); push(t, T, (-.4, -5.9, 4.6), (-.2, -5.1, 4.4), (.4, 2.0, 4.4), 32)
@shot("a28_everynight", 39.24)
def _(t, T): two(t, "smile", "smile", dict(head=(-8, 10, 0)), dict(head=(10, -10, 0))); push(t, T, (-5.6, -10.4, 3.0), (-4.6, -9.3, 3.1), (0, 1.5, 4.2), 30)
@shot("a29_goodday", 40.90)
def _(t, T): ben_cu(t, T, "smile", dict(head=(-10, 8, 0)), push_=.3, lens=44)
@shot("a30_bestday", 41.46)
def _(t, T): dad_cu(t, T, [(0, "neutral"), (.2, "smile")], dict(head=(10, -8, 0)), push_=.3, lens=44)
@shot("a31_minetoo", 42.06)
def _(t, T): ben_cu(t, T, "happy", dict(head=(-8, 6, 0)), push_=.3, lens=44)
@shot("a32_gone", 42.74, "walk", "night")
def _(t, T):
    y = 1.2 - 2.6 * t; b = wk("hank", 1.6, y, 0, t, 0, "neutral", 1.6, 22, 14, z=BZ if y > -1.8 else max(0, .5 - (-1.8 - y) * .5)); lunch(b, "R"); act("ben", -1.5, 1.4, 10, t, dict(aR=(150, 10 + 8 * math.sin(t * 8), 0), head=(-6, 4, 0)), "smile", z=BZ, scale=.88)
    push(t, T, (3.6, -13.6, 2.6), (3.0, -12.4, 2.8), (0, -.4, 3.8), 30, tg2=(0, -1.6, 3.6))
@shot("a33_townknows", 43.38, "town", "day")
def _(t, T):
    act("themayor", SX - 2.6, 2.4, 40, t, dict(aR=(40, 30, 0), head=(0, 20, 0)), "smile", sh=1); act("dent", SX + 1.2, 3.6, -30, t, dict(aL=(50, 10, 0), head=(2, -10, 0)), "happy", sh=1); act("jdad", SX - .6, 6.6, 6, t, dict(aL=(20, 20, 0), aR=(20, 20, 0), head=(4, 0, 0)), "grin", sh=1); dogs(t + 4, SX - .6, 8.6, n=3, spread=1.8)
    act("junie", SX + 4.6, -1.0, -40, t, dict(head=(0, -16, 0)), "smile", scale=.86, sh=0); push(t, T, (SX - .4, -6.8, 4.6), (SX + .4, -6.0, 4.4), (SX - .4, 3.0, 4.2), 32)
@shot("a34_honest", 44.84)
def _(t, T): dad_cu(t, T, [(0, "neutral"), (.5, "smile")], dict(head=(6, 0, 0), aL=(10, 8, 0)), push_=.4, lens=40)
# ================================================================= THE MISSION
@shot("a35_mission", 46.04, "home", "day")
def _(t, T): act("ben", -1.2, -1.0, 0, t, [(0, dict(aR=(60, 10, 0), head=(-4, 0, 0))), (.5, dict(aR=(110, -20, 0), lean=(-4, 0, 0), head=(-8, 0, 0)))], [(0, "neutral"), (.5, "determined")], z=BZ, scale=.88, sh=0, shd=(.6, -.8)); push(t, T, (-1.1, -5.4, 4.5), (-1.1, -4.9, 4.5), (-1.2, -1.0, 4.4), 42)
@shot("a36_plan", 47.60, "home", "day")
def _(t, T):
    act("ben", -2.2, -.8, 30, t, [(0, dict(aR=(90, 0, 0), head=(-2, 20, 0))), (.6, dict(aR=(90, 30, 0), head=(-2, 10, 0))), (1.2, dict(aR=(90, -20, 0), head=(-4, 24, 0)))], "sly", z=BZ, scale=.88, sh=0, shd=(.6, -.8)); act("junie", 1.6, -.6, -30, t, dict(head=(2, -20, 0), aL=(20, 20, 0)), [(0, "neutral"), (.7, "grin")], z=BZ, scale=.86, sh=0, shd=(.6, -.8))
    R["cat"].location = (-.2, .9, BZ); R["cat"].rotation_euler = (0, 0, math.radians(-10)); push(t, T, (-.4, -7.2, 4.4), (-.2, -6.4, 4.3), (-.3, -.7, 4.3), 32)  # the cat with the bandaid sits between them, listening to the plan
@shot("a37_normal", 49.30, "town", "day")
def _(t, T):
    b = act("themayor", SX + 1.8, 2.0, -10, t, dict(aR=(78, 4, 0), aL=(140, 30 + 20 * math.sin(t * 8), 0), head=(-8, 0, 8), lean=(-6, 0, 0)), "happy", sh=1); h = b.hand("R"); at(use("pizza"), (h.x, h.y - .35, h.z + .15)); act("dent", SX - 2.6, 3.0, 20, t, dict(aL=(60, 20, 0), head=(0, 10, 0)), "grin", sh=1)
    push(t, T, (SX - .2, -5.4, 4.4), (SX + .4, -4.8, 4.2), (SX, 2.6, 4.2), 32)
@shot("a38_dragon", 51.46)
def _(t, T): two(t, [(0, "grin"), (.9, "happy")], "neutral", dict(aL=(90, 50, 0), aR=(90, 50, 0), head=(-12, 10, 0), lean=(-4, 0, 0)), dict(head=(10, -10, 0))); push(t, T, (-.6, -5.5, 4.4), (-.6, -4.9, 4.4), (-.4, 1.5, 4.4), 34)
@shot("a39_toaster", 52.88)
def _(t, T):
    b = act("hank", 1.5, 1.6, -10, t, dict(aL=(80, -6, 0), head=(4, -4, 0)), "neutral", z=BZ); lunch(b, "R"); h = b.hand("L"); at(use("toaster"), (h.x, h.y - .2, h.z - .45), (0, 0, -10)); act("ben", -1.9, 1.4, 24, t, dict(head=(-8, 14, 0)), [(0, "grin"), (.8, "neutral")], z=BZ, scale=.88)
    push(t, T, (.6, -3.9, 4.9), (.8, -3.5, 4.8), (1.1, 1.5, 4.6), 38)
@shot("a40_junecall", 54.88, "town", "dusk")
def _(t, T):
    r = act("junie", SX - 7.3, -7.5, 0, t, dict(aR=(122, -30, 0), aL=(150, 8, 0), head=(-2, 0, 4 * math.sin(t * 5))), [(0, "grin"), (1.0, "happy")], z=.24, scale=.86, sh=0); h = r.hand("R"); at(use("phone"), (h.x + .05, h.y + .1, h.z - .35), (10, 0, 0), .75); R["cord"].tie((h.x, h.y - .1, h.z - .5), (SX - 7.3, -6.1, 3.3), .7, .02, t)
    h2 = r.hand("L"); at(use("sign"), (h2.x, h2.y - .2, h2.z + .6), (0, 0, -8)); m = hp(r, (0, -.63, 4.5)); at(use("mous"), m, (0, 0, math.degrees(r.root.rotation_euler.z))); push(t, T, (SX - 7.3, -14.0, 4.8), (SX - 7.3, -13.4, 4.7), (SX - 7.3, -7.5, 4.8), 40)
@shot("a41_yourejune", 56.76)
def _(t, T):
    b = act("hank", .2, 2.3, -4, t, dict(aL=(88, -72, 0), head=(0, 10, 8)), "neutral", z=BZ); X["door"].rotation_euler = (0, 0, math.radians(80)); h = hp(b, (1.1, -.1, 4.2)); at(use("phone"), (h.x, h.y, h.z), (0, 90, 6), .7); R["cord"].tie((h.x, h.y - .1, h.z - .5), (1.4, 2.95, 3.4), .6, .02, t)  # handset at the ear, arm up beside the head so nothing crosses the face
    push(t, T, (.3, -3.4, 5.1), (.2, -3.0, 5.0), (.2, 2.3, 5.0), 42)
@shot("a42_hungup", 58.10, "town", "dusk")
def _(t, T):
    k = ez(t / .4); r = act("junie", SX - 7.3, -7.5, 0, t, dict(aR=(122 - 40 * k, -30 - 4 * k, 0), aL=(150 - 40 * k, 8, 0), head=(6 * k, 0, 0)), [(0, "grin"), (.15, "worried")], z=.24, scale=.86, sh=0); h = r.hand("R"); at(use("phone"), (h.x + .05, h.y + .1, h.z - .35), (10, 0, 0), .75); R["cord"].tie((h.x, h.y - .1, h.z - .5), (SX - 7.3, -6.1, 3.3), .7, .02, t)
    h2 = r.hand("L"); at(use("sign"), (h2.x, h2.y - .2, h2.z + .9), (0, 0, -8)); m = hp(r, (0, -.63, 4.5)); at(use("mous"), m, (0, 0, 0)); push(t, T, (SX - 7.3, -13.2, 4.7), (SX - 7.3, -12.8, 4.65), (SX - 7.3, -7.5, 4.6), 42)
@shot("a43_broken", 58.66)
def _(t, T): ben_cu(t, T, "worried", dict(head=(-12, 6, 0), aR=(30, 20, 0)), push_=.3)
@shot("a44_kids", 59.26, "town", "day")
def _(t, T):
    act("kid2", SX + 4.8, 2.0, 30, t, dict(aR=(90, -20, 0), head=(0, 14, 0)), "grin", z=.22, scale=.85); act("curly", SX + 7.0, 2.4, -20, t, dict(aL=(60, 30, 0), head=(0, -20, 0)), "sly", z=.22, scale=.85); act("milo", SX + 6.0, 4.2, 0, t, dict(head=(-4, 0, 0), aL=(20, 20, 0)), "happy", z=.22, scale=.85)
    push(t, T, (SX + 5.6, -3.6, 4.2), (SX + 5.8, -3.0, 4.1), (SX + 5.8, 2.6, 3.9), 34)
@shot("a45_smiled", 60.56)
def _(t, T): dad_cu(t, T, [(0, "neutral"), (.3, "smile")], dict(head=(12, -6, 0)), push_=.3)
@shot("a46_saving", 61.30)
def _(t, T): dad_cu(t, T, "smile", [(0, dict(head=(12, -6, 0))), (.6, dict(head=(6, 0, 0), lean=(0, 0, 3)))], push_=.6, lens=46)
# ================================================================= NEW YEAR'S EVE: the walk to the store, the white shadow
def walk2(t, y0=14, v=1.6, fa="smile", fb="smile", ha=(-6, 0, 0), hb=(6, 0, 0), shb=1, sha=0, bx=SX - 1.6, dx=SX + 1.4):
    y = y0 - v * t; a = wk("ben", bx, y, 4, t, 0, fa, 1.8, 24, 18, sh=sha, scale=.88, head=ha); b = wk("hank", dx, y + .3, -4, t, .4, fb, 1.6, 22, 14, sh=shb, head=hb); return y, a, b
@shot("a47_nye", 63.04, "town", "day")
def _(t, T): y, a, b = walk2(t, 16, 1.6, shb=None, sha=None); wk("themayor", SX + 3.6, 20 + t * 1.2, 180, t, .3, "grin", sh=1); wk("kid2", SX - 5.8, 24 + t, 180, t, .6, "smile", z=.22, scale=.85); push(t, T, (SX - .4, y - 12, 5.6), (SX - .2, y - 11, 5.2), (SX, y + 2, 3.8), 28, linear=True)
@shot("a48_walk", 65.10, "town", "day")
def _(t, T): y, a, b = walk2(t, 12.7, 1.6, "happy", "smile", (-10, 20, 0), (8, -16, 0), shb=None, sha=None); push(t, T, (SX - .4, y - 7.0, 4.4), (SX - .2, y - 6.6, 4.3), (SX, y, 4.3), 34, linear=True)
@shot("a49_lookdown", 66.46, "town", "day")
def _(t, T): y, a, b = walk2(t, 10.5, 1.6, [(0, "happy"), (.3, "neutral+d")], "smile", (-10 + 36 * ez((t - .2) / .4), 14 - 14 * ez((t - .2) / .4), 0), (8, -16, 0), shb=None, sha=None); push(t, T, (SX - 1.8, y - 4.6, 4.4), (SX - 1.8, y - 4.3, 4.2), (SX - 1.6, y, 4.3), 42, linear=True)
@shot("a50_white", 67.16, "town", "day")
def _(t, T): y, a, b = walk2(t, 9.4, 1.6, "neutral+d", "smile", (26, 0, 0), (8, -16, 0), shb=1, sha=0); push(t, T, (SX + .2, y - 6.8, 1.3), (SX + .3, y - 6.3, 1.25), (SX - .1, y + .3, 2.75), 26, linear=True); R["cam"].data.dof.aperture_fstop = 4  # full-body wide from the road, both shadows running toward the lens
@shot("a51_when", 68.18, "town", "day")
def _(t, T): act("ben", SX - 1.6, 7.4, 4, t, [(0, dict(head=(26, 0, 0), aL=(10, 6, 0))), (.3, dict(head=(-6, 0, 0), aL=(40, 20, 0), aR=(40, 20, 0), lean=(-6, 0, 0)))], [(0, "neutral+d"), (.25, "scared")], scale=.88, sh=0); push(t, T, (SX - 1.7, 2.6, 4.5), (SX - 1.7, 3.1, 4.4), (SX - 1.6, 7.4, 4.4), 44)
@shot("a52_never", 69.36, "town", "day")
def _(t, T): y = 7.7 - 1.6 * t; wk("hank", SX + 1.4, y, -4, t, .4, "smile", 1.6, 22, 14, sh=1, head=(6, 0, 0)); push(t, T, (SX + 1.2, y - 5.2, 4.8), (SX + 1.0, y - 4.8, 4.7), (SX + 1.4, y, 4.9), 40, linear=True)
@shot("a53_sun", 70.42, "town", "day")
def _(t, T): y = 6.0 - 1.6 * t; wk("hank", SX + 1.4, y, -4, t, .4, "smile", 1.6, 22, 14, sh=1, head=(6, 0, 0), shd=(.75, -.66)); act("ben", SX - 1.6, 5.6, 4, t, dict(head=(20, 10, 0)), "worried", scale=.88, sh=0, shd=(.75, -.66)); push(t, T, (SX - 4.8, y - 12, 5.4), (SX - 4.0, y - 11, 5.0), (SX + .2, y - 1, 2.6), 30, linear=True)
@shot("a54_whatspend", 72.12, "town", "day")
def _(t, T): act("ben", SX - 1.6, 5.6, 14, t, dict(head=(-16, 12, 0), aR=(50, 10, 0)), "worried", scale=.88, sh=0); push(t, T, (SX - 1.5, 1.2, 4.5), (SX - 1.5, 1.6, 4.45), (SX - 1.6, 5.6, 4.4), 44)
@shot("a55_nothing", 73.02, "town", "day")
def _(t, T): act("hank", SX + 1.2, 5.4, -14, t, dict(head=(14, -14, 0)), [(0, "neutral"), (.25, "sad+d")], sh=1); push(t, T, (SX + 1.1, .6, 5.0), (SX + 1.0, 1.0, 4.95), (SX + 1.2, 5.4, 5.0), 46)
@shot("a56_firsttime", 73.68, "town", "day")
def _(t, T): act("ben", SX - 1.6, 5.6, 14, t, [(0, dict(head=(-14, 12, 0))), (.8, dict(head=(4, 0, 0), lean=(2, 0, 0)))], [(0, "worried"), (.7, "sad")], scale=.88, sh=0); push(t, T, (SX - 1.5, 1.0, 4.5), (SX - 1.5, 1.8, 4.4), (SX - 1.6, 5.6, 4.4), 44)
@shot("a57_lying", 75.04, "town", "day")
def _(t, T): y = 4.6 - 1.4 * t; wk("hank", SX + 1.4, y, -4, t, .4, "neutral", 1.5, 20, 12, sh=1, head=(8, 0, 0)); act("ben", SX - 1.6, 5.6, 4, t, dict(head=(10, 10, 0)), "sad", scale=.88, sh=0); push(t, T, (SX - 1.0, y - 7.0, 3.0), (SX - .6, y - 6.4, 2.9), (SX + .6, y, 3.2), 32, linear=True)
# ================================================================= GRANDPA, THE EXPERT
@shot("a58_gp", 76.22, "gp", "day")
def _(t, T): x = GX - 7.6 + 5.0 * min(t, 1.2); gpshot(t); wk("ben", x, -3.6, 90, t, 0, "worried", 2.6, 40, 40, sh=0, shd=(.7, -.7), scale=.88, head=(-4, -20, 0)); push(t, T, (GX - 2.6, -13.0, 4.0), (GX - 2.0, -12.0, 3.9), (GX - 2.4, -1.6, 3.4), 28)
@shot("a59_notlook", 77.78, "gp", "day")
def _(t, T): gpshot(t, "neutral+d", dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(60, 8, 0), head=(24, 0, 0))); act("ben", GX - 3.4, -.2, 60, t, dict(head=(-10, 20, 0), aR=(40, 10, 0)), "worried", z=BZ, scale=.88, sh=0, shd=(.7, -.7), shl=.5); push(t, T, (GX - 2.6, -5.6, 4.2), (GX - 2.4, -5.0, 4.1), (GX - 2.6, .4, 3.8), 36)
@shot("a60_samelie", 78.58, "gp", "day")
def _(t, T): gpshot(t, [(0, "neutral+d"), (.3, "neutral")], [(0, dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(60, 8, 0), head=(24, 0, 0))), (.5, dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(130, 20, 0), head=(2, 14, 0)))]); push(t, T, (GX - 1.5, -3.6, 4.4), (GX - 1.4, -3.2, 4.4), (GX - 1.7, 1.0, 4.4), 42)
@shot("a61_dontask", 80.32, "gp", "day")
def _(t, T): act("ben", GX - 3.4, -.2, 60, t, dict(head=(-6, 14, 0)), [(0, "worried"), (.5, "worried+u")], z=BZ, scale=.88, sh=0, shd=(.7, -.7), shl=.5); push(t, T, (GX - 2.6, -4.4, 4.4), (GX - 2.5, -4.0, 4.4), (GX - 3.4, -.2, 4.4), 44)
@shot("a62_everyday", 81.48, "gp", "day")
def _(t, T): gpshot(t, [(0, "neutral"), (.9, "smile")], dict(lL=(70, 0, 0), lR=(70, 0, 0), aL=(60, -8, 0), aR=(100, 30, 0), head=(0, 26, 0))); push(t, T, (GX - 2.4, -3.4, 4.4), (GX - 2.2, -2.9, 4.45), (GX - 1.7, 1.0, 4.45), 44)
# ================================================================= NINE O'CLOCK, THE PORCH LIGHT: the flicker on "too"
@shot("a63_nine", 83.18)
def _(t, T): on = t > 1.4; R["porch"].data.energy = 700 if on else 60; a, b = two(t, "neutral", "neutral", dict(head=(-8, 0, 0)), dict(head=(8, 0, 0))); push(t, T, (3.4, -9.9, 2.8), (2.6, -8.5, 3.0), (0, 1.5, 4.2), 30)
@shot("a64_goodday2", 85.10)
def _(t, T): dad_cu(t, T, "neutral", dict(head=(10, -8, 0)), push_=.25, lens=44)
@shot("a65_bestday2", 85.68)
def _(t, T): ben_cu(t, T, [(0, "neutral"), (.5, "determined")], dict(head=(-10, 8, 0)), push_=.3, lens=44)
@shot("a66_minetoo2", 86.90)
def _(t, T): dad_cu(t, T, "smile", dict(head=(10, -8, 0)), push_=.25, lens=44)
@shot("a67_flicker", 87.58)
def _(t, T):
    w = flick(t, .55, "1010101", .3, 1.0); a, b = two(t, "neutral+d", "smile", dict(head=(24, 10, 0)), dict(head=(10, -8, 0)), sha=None, shb=w, db=(-.23, -.97), lb=.5); cam(t, [(0, (.5, -2.9, 2.6), (1.5, 1.6, 2.4), 15), (T, (.6, -2.8, 2.6), (1.5, 1.6, 2.4), 15.6)], shake=.006); R["cam"].data.dof.aperture_fstop = 4  # full-body from the top step: Dad on the deck under the porch light, the shadow flickering out toward the lens
@shot("a68_that", 89.78)
def _(t, T): ben_cu(t, T, [(0, "neutral+d"), (.4, "awe"), (1.1, "sad")], [(0, dict(head=(24, 10, 0))), (.5, dict(head=(-2, 4, 0)))], push_=.5, lens=46)
# ================================================================= THE TRUTH: the fix-it shop, the bottle plant, 365 times
@shot("a69_fixit", 91.46, "town", "day")
def _(t, T): use("closed"); push(t, T, (SX - 1.0, -24, 4.0), (SX - 4.2, -25.8, 3.6), (SX - 9.5, -25.6, 3.6), 34, tg2=(SX - 9.3, -27.2, 3.8))
@shot("a70_boxes", 93.36, "plant", "plant")
def _(t, T):
    x = PX - 7.5 + 1.6 * t; b = wk("hank", x, -10.4, 90, t, 0, "neutral", 1.5, 18, 0, aL=(80, -8, 0), aR=(80, 8, 0), head=(6, 0, 0), sh=0, src=(x - 8, -10)); h = bp(b, (0, -1.5, .2)); at(use("boxes"), (h.x, h.y, h.z - .3), (0, 0, 90)); X["moonat"] = (-120, 560, 230)
    push(t, T, (x + 2.6, -14.9, 3.0), (x + 3.0, -14.6, 3.1), (x + .4, -10.4, 3.2), 26, linear=True)
@shot("a71_everynight", 95.16, "plant", "plant")
def _(t, T):
    x = PX + 1.0 + 1.6 * t; b = wk("hank", x, -9.0, 90, t, .3, [(0, "neutral"), (.8, "worried")], 1.5, 18, 0, aL=(80, -8, 0), aR=(80, 8, 0), head=(10, 0, 0), sh=0, src=(x - 8, -9)); h = bp(b, (0, -1.5, .2)); at(use("boxes"), (h.x, h.y, h.z - .3), (0, 0, 90))
    push(t, T, (x + 3.6, -9.6, 5.4), (x + 3.4, -9.4, 5.3), (x, -9.0, 5.0), 40, linear=True)
@shot("a72_sleeping", 96.40, "home", "day")
def _(t, T):
    b = act("hank", 1.4, -1.5, -8, t, dict(lL=(88, 0, 0), lR=(88, 0, 0), aL=(30, -8, 0), aR=(30, 8, 0), head=(14, 0, 8), lean=(8, 0, 0)), "neutral+blink", z=-1.5, sh=0, shd=(.6, -.8), shl=.5); at(use("lunch"), (3.2, -1.2, .95), (0, 0, 20)); push(t, T, (1.0, -7.4, 3.0), (1.2, -6.6, 2.9), (1.4, -1.5, 2.6), 36)
@shot("a73_onelie", 97.76)
def _(t, T): ben_cu(t, T, [(0, "sad"), (.7, "neutral")], dict(head=(-6, 4, 0)), push_=.4, lens=44)
@shot("a74_spent", 98.98)
def _(t, T): dad_cu(t, T, "smile", dict(head=(8, -6, 0)), push_=.4, lens=44)
@shot("a75_365", 100.48)
def _(t, T): a, b = two(t, "neutral", "smile", dict(head=(-8, 8, 0)), dict(head=(10, -8, 0)), sha=None, shb=1, db=(-.12, -.99), lb=.5); push(t, T, (1.0, -2.8, 2.6), (.9, -2.9, 2.6), (1.5, 1.6, 2.4), 15.5); R["cam"].data.dof.aperture_fstop = 4
@shot("a76_lunchbox", 101.56)
def _(t, T):
    k = ez((t - .1) / .5); b = act("hank", 1.5, 1.6, -16, t, dict(aR=(60 - 56 * k, 8, 0), lean=(16 - 14 * k, 0, 0), head=(16 - 6 * k, -6, 0)), "neutral", z=BZ, sh=None, live=False); h = b.hand("R"); at(use("lunch"), (h.x, h.y, h.z - .5) if k > .9 else (1.6 + (h.x - 1.6) * k, 2.3 + (h.y - 2.3) * k, .95 + (h.z - .5 - .95) * k), (0, 0, -16))
    act("ben", -1.5, 1.4, 16, t, dict(head=(-8, 8, 0)), "neutral", z=BZ, scale=.88); push(t, T, (.2, -5.3, 3.6), (.4, -4.8, 3.8), (.8, 1.5, 3.4), 34, tg2=(.9, 1.5, 3.8))
@shot("a77_gotobed", 102.66)
def _(t, T): dad_cu(t, T, [(0, "neutral"), (.3, "smile")], dict(head=(12, -8, 0)), push_=.3, lens=44)
# ================================================================= BEN SPENDS HIS LIE
@shot("a78_saving", 103.44)
def _(t, T): ben_cu(t, T, [(0, "neutral+d"), (.9, "worried")], [(0, dict(head=(16, 0, 0), aL=(50, 10, 0))), (.8, dict(head=(4, 0, 0), aL=(50, 10, 0)))], push_=.5, lens=44)
@shot("a79_funny", 105.14)
def _(t, T): ben_cu(t, T, [(0, "worried"), (.4, "determined")], [(0, dict(head=(0, 0, 0))), (.4, dict(head=(-12, 8, 0), lean=(-3, 0, 0)))], push_=.3, lens=46)
@shot("a80_nottired", 105.92)
def _(t, T): ben_cu(t, T, [(0, "determined"), (.5, "neutral")], dict(head=(-10, 8, 0), lean=(-2, 0, 0)), push_=.25, lens=48)
@shot("a81_benwhite", 106.70)
def _(t, T): w = 1 if t > .55 else 0; a, b = two(t, "neutral", "neutral", dict(head=(20, 0, 0)), dict(head=(12, -8, 0)), sha=w, shb=None, da=(.24, -.97), la=.5); cam(t, [(0, (-.5, -2.9, 2.5), (-1.5, 1.4, 2.2), 15), (T, (-.6, -2.8, 2.5), (-1.5, 1.4, 2.2), 15.6)]); R["cam"].data.dof.aperture_fstop = 4
@shot("a82_looked", 107.66)
def _(t, T): a, b = two(t, "neutral+d", "neutral+d", dict(head=(16, 0, 0)), dict(head=(26, 4, 0)), sha=1, shb=None); push(t, T, (0, -6.3, 4.4), (0, -5.3, 4.0), (0, 1.5, 4.0), 30, tg2=(0, 1.3, 3.8))
@shot("a83_flashlight", 109.06)
def _(t, T):
    k = ez((t - .1) / .6); a, b = two(t, [(0, "neutral"), (.6, "smile")], "smile", dict(head=(-10, 10, 0), aL=(70 * k, 0, 0)), dict(head=(12, -10, 0), aL=(90, 20 * k, 0)), sha=1, shb=None); h = b.hand("L"); torch(b, "L", on=False); push(t, T, (-.2, -4.5, 4.0), (-.1, -3.9, 3.9), (0, 1.5, 4.0), 36)
# ================================================================= THE WALK TO THE PLANT: the parking spot, the vending machine, the gate
def nwalk(t, x0, v=2.2, fa="smile", fb="smile", ha=(-6, 0, 0), hb=(6, 0, 0), sha=1, shb=0, lit=True):
    x = x0 + v * t; a = wk("ben", x, -8.4, 90, t, 0, fa, 1.9, 26, 18, sh=sha, scale=.88, head=ha, aR=(70, -4, 0), shd=(1, .1)); b = wk("hank", x + .2, -11.6, 90, t, .4, fb, 1.6, 22, 14, sh=shb, head=hb, shd=(1, -.1)); lunch(b, "R"); torch(a, "R", on=lit); return x, a, b
@shot("a84_walk", 110.32, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 24, 2.2, "smile", "smile", (-10, 20, 0), (6, -16, 0)); X["moonat"] = (-200, 420, 220); push(t, T, (x + 8.6, -10.6, 2.6), (x + 8.2, -10.4, 2.5), (x + 1, -10, 3.0), 28, linear=True)
@shot("a85_parks", 111.46, "plant", "plant")
def _(t, T):
    a = act("ben", PX - 11.8, -16.6, -20, t, dict(head=(6, 40, 0), aR=(60, -30, 0)), "smile", scale=.88, sh=1, src=FL); torch(a, "R", tgt=(PX - 9, -23, 1)); b = act("hank", PX - 14.6, -17.4, -30, t, dict(aL=(50, 60, 0), head=(2, 36, 0)), "smile", sh=0, src=FL); lunch(b, "R")
    push(t, T, (PX - 19.5, -27.0, 4.2), (PX - 19.0, -26.4, 4.0), (PX - 12.8, -19.6, 3.4), 30)
@shot("a86_vending", 112.58, "plant", "plant")
def _(t, T):
    k = max(0, math.sin(t * 7)) * ez((t - .5) / .2) * (1 - ez((t - 1.5) / .3)); b = act("hank", PX - 6.0, -16.2, 6, t, dict(aL=(16, 62 + 26 * k, 0), lean=(0, 0, -4 * k), head=(6, 10, 0)), [(0, "neutral"), (.5, "determined"), (1.6, "smile")], sh=0, src=FL, live=False); lunch(b, "R"); X["vend"].rotation_euler = (0, 0, math.radians(90 + 2 * k))
    a = act("ben", PX - 9.4, -15.4, 14, t, dict(head=(2, 22, 0), aR=(60, -24, 0)), [(0, "smile"), (.7, "happy")], scale=.88, sh=1, src=FL); torch(a, "R", tgt=(PX - 3.4, -17.6, 3)); push(t, T, (PX - 8.2, -23.6, 4.0), (PX - 7.8, -23.0, 3.8), (PX - 7.4, -16.4, 3.3), 28)
@shot("a87_gate", 114.52, "plant", "plant")
def _(t, T): a, b = gate2(t, "smile", "smile", dict(head=(-8, -20, 0), aR=(70, -4, 0)), dict(head=(6, 20, 0))); torch(a, "R", tgt=(60, -10, 0)); X["moonat"] = (-150, 560, 235); push(t, T, (56.0, -11.6, 3.2), (57.2, -11.4, 3.4), (67, -10, 5.0), 26, tg2=(67, -10, 4.6))
@shot("a88_askfirst", 115.24, "plant", "plant")
def _(t, T): a, b = gate2(t, [(0, "neutral"), (.5, "smile")], "neutral", dict(head=(-10, -24, 0), aR=(70, -4, 0)), dict(head=(6, 20, 0))); torch(a, "R", tgt=(60, -10, 0)); push(t, T, (62.0, -12.2, 4.2), (62.5, -12.0, 4.2), (66.6, -11.6, 4.5), 44)
@shot("a89_lookedatme", 116.54, "plant", "plant")
def _(t, T): a, b = gate2(t, "smile", [(0, "neutral"), (.3, "smile")], dict(head=(-10, -24, 0), aR=(70, -4, 0)), [(0, dict(head=(8, 4, 0))), (.3, dict(head=(8, 24, 0)))]); torch(a, "R", tgt=(60, -10, 0)); push(t, T, (62.2, -7.6, 4.8), (62.6, -7.8, 4.8), (66.9, -8.0, 5.1), 44)
shot("a00_gate", 117.12, "plant", "plant")(gate_look)
@shot("a90_bestday3", 118.18, "plant", "plant")
def _(t, T): a, b = gate2(t, "smile", "smile", dict(head=(-10, -24, 0), aR=(70, -4, 0)), dict(head=(8, 24, 0))); torch(a, "R", tgt=(60, -10, 0)); push(t, T, (62.4, -7.8, 4.9), (62.8, -7.9, 4.9), (66.9, -8.0, 5.1), 46)
@shot("a91_minetoo3", 118.88, "plant", "plant")
def _(t, T): a, b = gate2(t, [(0, "smile"), (.4, "smile+tear")], "smile", dict(head=(-10, -24, 0), aR=(70, -4, 0)), dict(head=(8, 24, 0))); torch(a, "R", tgt=(60, -10, 0)); push(t, T, (62.2, -12.0, 4.3), (62.6, -11.9, 4.3), (66.6, -11.6, 4.5), 46)
@shot("a92_neither", 119.62, "plant", "plant")
def _(t, T): a, b = gate2(t, "smile", "smile", dict(head=(-6, -16, 0), aR=(70, -4, 0)), dict(head=(6, 16, 0))); torch(a, "R", tgt=(60, -10, 0)); push(t, T, (58.4, -10.6, 1.6), (59.4, -10.4, 1.7), (66, -10, 2.4), 28, tg2=(66, -10, 2.8))
# ================================================================= "Now I walk him to work every night." The loop: check his shadow, because
@shot("a93_nowwalk", 120.76, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 30, 2.2, "smile", "smile", (-8, 14, 0), (6, -12, 0)); X["moonat"] = (-200, 420, 220); push(t, T, (x + 9.0, -9.2, 2.4), (x + 8.4, -9.4, 2.4), (x + 1, -10, 3.0), 28, linear=True)
@shot("a94_whitesince", 122.08, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 34, 2.2, "smile", "smile", (-8, 14, 0), (6, -12, 0)); push(t, T, (x + 9.2, -10.0, 2.2), (x + 8.8, -10.0, 2.1), (x + 1.6, -10.0, 2.2), 24, linear=True)
@shot("a95_samelie", 123.92, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 38, 2.2, [(0, "smile"), (.6, "grin")], "smile", (-8, -6, 0), (6, -12, 0)); push(t, T, (x + 4.8, -8.0, 4.4), (x + 4.5, -8.1, 4.4), (x, -8.4, 4.4), 42, linear=True)
@shot("a96_one", 125.16, "walk", "night")
def _(t, T): x = 41 + 2.2 * t; a = wk("ben", x, -8.4, 90, t, 0, "sly", 1.9, 26, 18, sh=1, scale=.88, head=(-8, -4, 0), aR=(70, -4, 0), aL=(150, 0, 0), shd=(1, .1)); b = wk("hank", x + .2, -11.6, 90, t, .4, "smile", 1.6, 22, 14, sh=0, head=(6, -12, 0), shd=(1, -.1)); lunch(b, "R"); torch(a, "R"); push(t, T, (x + 4.6, -8.2, 4.5), (x + 4.3, -8.2, 4.5), (x, -8.4, 4.5), 44, linear=True)
@shot("a97_yourdad", 126.28, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 44, 2.2, "smile", [(0, "neutral"), (.8, "smile")], (-8, 14, 0), (8, 0, 0)); push(t, T, (x + 5.0, -11.4, 5.0), (x + 4.7, -11.5, 5.0), (x + .2, -11.6, 5.0), 42, linear=True)
@shot("a98_dontask", 128.08, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 48, 2.2, "sly", "smile", (-10, -2, 0), (6, -12, 0)); push(t, T, (x + 4.6, -8.6, 4.4), (x + 4.4, -8.6, 4.4), (x, -8.4, 4.4), 44, linear=True)
@shot("a99_check", 129.14, "walk", "night")
def _(t, T): x, a, b = nwalk(t, 50.5, 2.2, "smile", "smile", (-8, 10, 0), (6, -12, 0)); cam(t, [(0, (x + 9.0, -12.2, 3.3), (x + 1.2, -9.8, 2.3), 26), (T, (x + 8.4, -12.6, 3.1), (x + 1.6, -9.9, 2.3), 26)], linear=True)
