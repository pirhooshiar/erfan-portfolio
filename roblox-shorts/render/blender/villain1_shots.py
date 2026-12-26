# Ranked Villain, Episode 1: the shots, on the clock of the voice (S/long/v1.words.json, 122.49 s). Each: t = seconds into the shot, T = its length. Loaded by villain1.py (villain_world.film).
# Sets: hall (the ranking machine), home (Milo's street), town (bank y 0, park y 6..22, jail y 28, post office y 56; the cameras look -x), school, bed (Milo's room), corr (hallway), lunch.
# The RANK over Milo's head ticks on the word: RANKS has the times. Captions sit at 70 % of the height (or lower, see Y in assemble_villain1.py): keep faces and the number above that.
# MOTION PASS: every main character acts in every shot with do(t, base, (t0, gesture), ...) from villain_world's motion kit (anticipation, overshoot, settle), quoted lines get say() (head-bob on the
# word times baked in Q), the cat reacts in every shot he is in (kitty(do=...)), the rank counts like a ticker (mrank passes the old number), cameras whip / crash-zoom / shake on the beats.
P = PLAT; DX = CX - 12.0; TN = (CX - 17.0, 3.0)  # the platform; the classroom door; where the first grader stands
RANKS = [(9.64, "#1000"), (42.72, "#800"), (46.60, "#500"), (50.84, "#400"), (56.78, "#350"), (62.88, "#300"), (113.28, "#299")]
LABELS = [(0, "VILLAIN"), (55.46, "BRIBING A SIDEKICK"), (58.54, "VILLAIN"), (62.02, "LYING LOW"), (63.56, "VILLAIN"), (112.36, "MIND GAMES"), (114.58, "VILLAIN")]
CAPE = [(22.42, 30.32), (97.04, 101.80), (102.90, 999)]  # when Milo wears the black cape
# the film-clock times of the words of every line the narrator quotes (from v1.words.json, baked here: the render box has no json)
Q = dict(vill=(8.76, 9.40, 9.64), hench=(20.70,), card=(28.12, 28.44, 28.62, 29.10, 29.40, 29.52, 29.66), mistake=(34.94, 35.10, 35.18, 35.24), good=(35.74, 35.86, 36.10, 36.26, 36.46, 36.64, 36.74, 37.08, 37.22, 37.36, 37.62),
         hi=(81.82,), sorry=(85.56,), best=(88.84, 89.00, 89.16, 89.46, 89.84), bribe=(55.46, 55.94, 56.06), low=(62.02, 62.48), mind=(112.36, 112.76))
KID = ("neutral", "neutral+blink", "smile", "smile+blink", "happy", "scared", "awe", "worried", "shout")
BIG = ("neutral", "neutral+blink", "sly", "grin", "scared", "scared+u", "worried", "sad", "smile")
PED = ("smile", "smile+blink", "happy", "awe")
FACES = dict(vmilo=("neutral", "neutral+blink", "neutral+u", "neutral+l", "neutral+r", "smile", "smile+blink", "smile+u", "smile+l", "smile+r", "happy", "worried", "worried+blink", "worried+u", "worried+l", "worried+r", "scared", "scared+u", "sad", "awe", "awe+u", "grin", "sly", "determined", "shout", "smile+tear"),
             vmom=("neutral", "smile", "cry", "worried"), vdad=("neutral", "neutral+blink", "smile", "grin"), skye=("neutral", "smile", "smile+blink", "happy", "awe", "awe+u"), dustin=("neutral", "smile", "happy", "grin"),
             tiny=("neutral", "worried", "worried+u", "sad", "sad+tear", "awe", "awe+u", "happy", "smile", "smile+blink"), big1=BIG, big2=BIG, big3=BIG, granny=("neutral", "sly", "smile", "grin", "worried"), cop1=("neutral", "shout", "determined", "smile"), cop2=("neutral", "shout", "determined"),
             crook1=("neutral", "smile", "grin", "sly", "happy"), crook2=("neutral", "smile", "grin", "sly", "happy"), crook3=("neutral", "smile", "grin", "sly", "happy"), principal=("neutral", "sad", "worried"), teacher=("neutral", "worried", "grin", "scared", "smile"),
             numberone=("neutral",), brick=("neutral", "sad", "sly"), kid2=KID, curly=KID, junie=KID, finn=KID, june=KID, ben=KID, pedA=PED, pedB=PED, pedC=PED, pedD=PED)
HELP = dict(milo=("vmilo",), hook=("vmilo",), queue=("vmilo", "dustin", "kid2", "curly"), folks=("vmom", "vdad"), bigs=("big1", "big2", "big3"), gang=("big1", "big2", "big3"), line=("kid2", "curly", "junie"), abed=("vmilo",), tiny=("tiny",))
def front(x, y, rot, d, ang=0, h=4.1): a = math.radians(rot + ang); return (x + d * math.sin(a), y - d * math.cos(a), h)  # a camera place d in front of someone who faces `rot`
def med(t, T, x, y, rot=0, ang=0, d=5.6, h=4.1, tz=4.2, lens=35, inn=.45, ang2=None, **k):
    """chest-up on someone at (x, y): the face sits just above the middle, the rank above it, the caption on the chest"""
    push(t, T, front(x, y, rot, d, ang, h), front(x, y, rot, d - inn, ang if ang2 is None else ang2, h), (x, y, tz), lens, **k)
def rank(a=None):
    a = X["abs"] if a is None else a; q = [(t0, s) for t0, s in RANKS if a >= t0]; return q[-1] if q else None
def mrank(r, **k):  # Milo's number: when it ticks it counts from the old one, pops, shakes and throws stars
    q = rank()
    if q: i = [x[0] for x in RANKS].index(q[0]); k.setdefault("label", [l for t0, l in LABELS if X["abs"] >= t0][-1]); badge(r, q[1], age=X["abs"] - q[0], prev=RANKS[i - 1][1] if i else "#0", **k)
def smoke(a, cape=False):  # Milo's purple smoke: one tiny sad puff when the screen says VILLAIN, bigger every time his number moves, a cloak with a cat in it at #299 with the cape on
    i = sum(1 for t0, _ in RANKS if a >= t0); t0 = RANKS[i - 1][0] if i else Q["vill"][0]; return dict(level=max(i, 1 if a >= Q["vill"][0] else 0), pop=a - t0, cloak=cape and i >= 7)
def milo(x, y, rot, t, pose=None, face="smile", b=None, **k):
    a = X["abs"]; k.setdefault("wear", ("cape",) if any(u <= a < v for u, v in CAPE) else ()); k.setdefault("pw", smoke(a, "cape" in k["wear"])); r = act("vmilo", x, y, rot, t, pose, face, **k)
    if b is not False: mrank(r, **(b or {}))
    return r
def EACH(a):  # every frame: the last row of the TOP VILLAINS board is Milo
    if "milorow" in X: X["milorow"].data.body = (rank(a) or (0, "#1000"))[1] + "  MILO"; X["milorow"].hide_render = a < 9.64
UP = dict(aL=(165, 22, 0), aR=(165, 22, 0)); OUT = dict(aL=(8, 24, 0), aR=(8, 24, 0)); HOLD = dict(aL=(55, -6, 0), aR=(55, -6, 0))
def dust(who, x, y, t, rate, s=.7):  # dust puffs under a runner who is not placed with rn()
    v = X["vel"].get(who)
    if v and not X.get("pre"): age = ((t * rate) % 1.0) / rate; puff((x - v[0] * age, y - v[1] * age, .1), age, s)
# ================================================================= after the dark opening (story clock -3 to 0; villain1_timemap.json fits this clock to the recorded voice)
@shot("s01_sun", -3.0, "town")
def _(t, T):  # "So. Three months ago," : hard cut from the night city to bright sunshine: he runs behind a cart down the sunny street, one arm up, people wave
    y = -31 + 6.6 * t; at(use("cart"), (TX - 7.4, y, .1), (2 * math.sin(t * 19), 0, 180)); r = rn("vmilo", TX - 7.4, y - 2.35, 180, t, face="happy", rate=2.4); r.pose(dict(F.run(t, 2.4), aL=(62, 4, 0), aR=(62, 4, 0)), t)
    act("pedA", TX - 10.6, -20.5, 60, t, do(t, {}, (.1, "wave", dict(side="R", hi=150))), "smile"); act("skye", TX - 10.4, -17.2, 70, t, do(t, {}, (.0, "cheer")), "happy"); sparkle((TX - 7.4, y - 1.5, 5.6), t, 5, 2.2, 3, .9); confetti((TX - 7.4, -19, 5), t, 20, 5)
    push(t, T, (TX - 5.4, -10.4, 3.9), (TX - 5.7, -11.2, 3.8), (TX - 7.5, -19.5, 3.6), 27, fstop=5)
@shot("s02_carts", -1.6, "town")
def _(t, T):  # "I returned shopping carts." : the cart bumps home, he lets go and nods, proud
    st = T * .52; u = max(0, t - st); y = -21.4 + 3.6 * ez(t / st); at(use("cart"), (TX - 7.4, y, .1), (4 * math.exp(-u * 9) * math.sin(u * 32) if u else 0, 0, 180))
    act("vmilo", TX - 7.4, y - 2.35, 180, t, walk(t, 1.9, 20, 0, 2, aL=(62, 4, 0), aR=(62, 4, 0)) if t < st else do(t, dict(aL=(62, 4, 0), aR=(62, 4, 0)), (st, "pose", dict(aL=(14, 22, 0), aR=(14, 22, 0))), (st + .04, "nod", dict(a=8))), "smile", live=False)
    if u: sparkle((TX - 7.4, y + .6, 3.2), u, 6, 1.7, 2, .9)
    push(t, T, (TX - .4, -11.8, 3.6), (TX - 1.0, -12.4, 3.5), (TX - 7.3, -18.4, 3.2), 24, fstop=4, hit=[(st, .04)])
# ================================================================= HOOK + the world (0 - 12.4): the ranking hall
def hook(t, T, face="scared", beats=((.06, "flinch"), (.0, "tremble")), slam=None, **k):  # frame 1 = the climax face: Milo, shocked, bright, the red VILLAIN screen behind him (every beat starts after frame 1). The last shot is the same camera
    screen("VILLAIN", "red", size=1.05, pop=slam); eyedown(); [setattr(o.location, "z", 60) for o in X["rday"]]; r = milo(0, P[1], 0, t, do(t, dict(head=(-4, 0, 0), aL=(8, 12, 0), aR=(8, 12, 0)), *beats), face, z=P[2], b=False); X["key"] = 1.7; X["rimk"] = .5
    push(t, T, (.3, .5, 3.3), (.3, 1.0, 3.35), (0, 4.6, 5.0), 30, **dict(dict(fstop=4, hit=[(.05, .05)]), **k)); return r  # (the RANKING DAY banner is lifted away: this close the top of the frame cut it in half)
@shot("v00_face", 0.0, "hall")
def _(t, T):  # THE HOOK: the word slams onto the screen and rings, the camera crashes in and shakes, his jaw drops, stars fly off the screen (frame 1 is still the shocked face in front of the red screen)
    r = hook(t, T, [(0, "scared"), (.16, "shout"), (.52, "scared")], ((.04, "flinch", dict(up=16, out=126, inn=0, back_=.5), .4), (.0, "tremble")), slam=t, hit=[(.0, .1), (.34, .07)], zoom=[(.04, .06)], tr=1.6, roll=2.5 * math.sin(t * 15) * math.exp(-t * 3.5))
    sweat(r, t, .2); burst((0, 8.6, 10.7), t - .02, 10, 4.2, 2.0, False); burst((0, 8.6, 10.7), t - .36, 8, 3.6, 1.6, False)
def vcam(t, T, sx=1, h=4.0, **k): push(t, T, (sx * 1.7, -2.5, h), (sx * 1.4, -1.9, h + .05), (0, 4.6, 5.15), 26, fstop=5, **k)  # a kid on the platform, the verdict on the screen over the head
def queue(t, skip=(), look=0, turn=False):  # the line of ten-year-olds on the red carpet (their backs to the wide cameras): one bounces, one looks about, one nods
    for i, (w, x, y) in enumerate((("dustin", .2, -1.6), ("vmilo", 0, -5.2), ("kid2", -.2, -8.8), ("curly", .15, -12.4))):
        if w in skip: continue
        if turn and i >= 2: act(w, x + (.5 if i == 2 else -.4), y, (104, -28)[i - 2], t, do(t, dict(head=(-8, (-20, 14)[i - 2], 0)), ((.1, "wave", dict(side="L", hi=140)), (.22, "wave", dict(side="R", hi=150)))[i - 2], (.3, "hop", dict(h=.14, n=2))), "happy"); continue
        act(w, x, y, 180, t, do(t, dict(head=(-6, look, 0)), (.08 + i * .17, ("hop", "look", "nod", "look")[i], None, .9)), "smile")
def folks(t, fm="smile", fd="smile"): act("vmom", 6.9, -2.2, -140, t, do(t, dict(head=(-6, 0, 0)), (.2, "wave", dict(side="L", hi=140))), fm); act("vdad", 8.6, -3.6, -140, t, do(t, dict(head=(-6, 0, 0)), (.3, "clap")), fd)
@shot("v01_hall", 0.74, "hall")
def _(t, T):  # the whole hall: the queue fidgets, the parents wave and clap, two more families watch from the side
    screen("NEXT", "grey"); queue(t, turn=True); folks(t); act("skye", 0, P[1], 0, t, do(t, {}, (.1, "look", dict(a=16, f=7))), "smile", z=P[2]); act("principal", -7.0, -1.2, 140, t, do(t, {}, (.3, "nod")), "neutral")
    act("pedA", -7.6, -4.6, 150, t, do(t, {}, (.15, "clap")), "happy"); act("pedC", -6.0, -6.6, 150, t, do(t, {}, (.1, "hop", dict(h=.2))), "happy"); push(t, T, (1.5, -27, 12.5), (1.2, -24.5, 11.5), (0, 3, 6.6), 22, fstop=6, whip=(0, 0, 4), tr=3.4, hit=[(.42, .08)]); confetti((-6, -6, 9), t + .5, 26, 5, 5.0, 2.0); confetti((6, -8, 9), t + .7, 26, 6, 5.0, 2.0)
@shot("v02_machine", 1.58, "hall")
def _(t, T):
    screen(". . .", "grey"); z = .7 + 4.6 * t / T; X["scan"].location.z = z; X["eye"].location.z = 5.6; act("skye", 0, P[1], 0, t, do(t, dict(head=(-10, 0, 0)), (.0, "tremble"), (.5, "look", dict(a=12, f=8), .45)), "awe+u", z=P[2])
    sparkle((0, P[1], z), t, 6, 3.0, 1); burst((0, P[1], z), (t % .34), 6, 2.6, 1.3, False); push(t, T, (3.4, -3.2, 2.0), (2.6, -2.4, 2.3), (0, 5.6, 6.6), 24, fstop=6, tr=3.2, zoom=[(.5, .08)], hit=[(.5, .06)])
@shot("v03_hero", 2.60, "hall")
def _(t, T):  # HERO: she jumps, confetti goes up behind her
    screen("HERO", "blue", pop=t - .02); r = act("skye", 0, P[1], 0, t, do(t, {}, (.03, "cheer", dict(h=.5))), [(0, "awe"), (.08, "happy")], z=P[2]); badge(r, "#212", "HERO", "blue", age=t, slot=1, prev="#0")
    confetti((-2.0, P[1] + 1.0, 4.4), t - .05, 30, 3, 1.5, 9.0); confetti((2.0, P[1] + 1.0, 4.4), t - .1, 30, 4, 1.5, 9.0); vcam(t, T, -1, hit=[(.03, .09)], zoom=[(.03, .09)])
@shot("v04_vill", 3.30, "hall")
def _(t, T):
    screen("VILLAIN", "red", pop=t - .02); r = act("big1", 0, P[1], 0, t, do(t, dict(aL=(10, 16, 0), aR=(10, 16, 0)), (.03, "hips"), (.22, "nod", dict(a=7), .28)), [(0, "neutral"), (.1, "sly")], z=P[2]); badge(r, "#640", age=t, slot=1, k=.5, dz=-.1, prev="#0")
    vcam(t, T, 1, h=4.9, hit=[(.03, .04)])  # he is taller: a smaller number and a higher camera keep it off the word on the screen
@shot("v05_milo", 3.82, "hall")
def _(t, T): screen("NEXT", "grey"); queue(t, ("vmilo", "kid2", "curly")); milo(0, -5.2, 0, t, do(t, {}, (.02, "pump"), (.02, "hop", dict(h=.16, n=2, per=.26))), "grin"); med(t, T, 0, -5.2, d=6.2, h=2.5, tz=4.5, lens=35, fstop=2)  # a fist pump and two hops, seen from low
@shot("v06_kind", 4.44, "corr")
def _(t, T):  # "A really good kid." : a jumping high five with a smaller kid in the school hallway
    k = ez((t - .1) / .3); m = milo(DX + 4.2, 1.2, -58, t, do(t, {}, (.05, "cheer"), (.5, "pose", dict(aR=(150, 10, 0)))), "happy"); act("junie", DX + 7.0 - .5 * k, 1.0, 58, t, do(t, {}, (.0, "cheer"), (.5, "pose", dict(aL=(150, 10, 0)))), "happy")
    burst((DX + 5.5, .8, 5.4), t - .42, 7, 1.5, .9, False); sparkle((DX + 5.5, .8, 5.0), t, 5, 2.4, 4, .9)
    push(t, T, (DX + 5.4, -9.4, 3.9), (DX + 5.4, -8.7, 3.9), (DX + 5.4, 1.2, 3.7), 30, fstop=4)
@shot("v07_door", 5.66, "corr")
def _(t, T):  # he pats the classroom door: sorry (the bandaid on it is his), with a small bow on the word
    milo(DX + 2.1, 3.3, 6, t, do(t, dict(head=(6, -32, 0), aR=(30 + 7 * math.sin(t * 9), 74, 0), lean=(2, 0, -6)), (.3, "bow", dict(a=13), .4)), "worried"); push(t, T, (DX + 2.2, -4.8, 3.8), (DX + 2.0, -4.0, 3.8), (DX + 1.25, 4.0, 3.7), 28, fstop=4)
@shot("v08_look", 6.84, "hall")
def _(t, T):
    screen(". . .", "grey"); X["scan"].location.z = 5.4 - 4.6 * t / T; X["eye"].location.z = 5.5; milo(0, P[1], 0, t, do(t, dict(head=(-3, 0, 0)), (.08, "salute"), (.6, "look", dict(a=14, f=8), .5)), [(0, "smile"), (.6, "smile+u")], z=P[2])
    push(t, T, (2.0, -2.6, 7.0), (1.5, -1.8, 6.6), (0, 4.8, 4.5), 28, fstop=5)  # he salutes the machine; seen from high, over the scan ring
@shot("v09_said", 8.20, "hall")
def _(t, T):  # the screen turns red on the word: the camera jolts back, he flinches
    v = t >= .56; screen("VILLAIN" if v else ". . .", "red" if v else "grey", pop=t - .56); mspeak(Q["vill"]); r = milo(0, P[1], 0, t, do(t, dict(head=(-4, 0, 0)), (.6, "flinch")), [(0, "smile"), (.46, "smile+blink"), (.58, "scared")], z=P[2]); bubble(r, "!", t, .74, side=-1)
    X["key"] = 1.4; vcam(t, T, .5, hit=[(.56, .1)], zoom=[(.56, -.07)])
@shot("v10_rank", 9.40, "hall")
def _(t, T):
    screen("VILLAIN", "red"); mspeak(Q["vill"]); milo(0, P[1], 0, t, do(t, dict(head=(-12, 0, 0), aL=(8, 14, 0), aR=(8, 14, 0)), (.25, "hop", dict(h=.14, n=1)), (.3, "tremble")), [(0, "scared"), (.14, "worried+blink"), (.24, "scared+u")], z=P[2]); X["key"] = 1.4
    push(t, T, (-.6, -.6, 3.9), (-.5, -.1, 3.95), (0, 4.6, 4.9), 30, fstop=4, hit=[(.24, .05)])
@shot("v11_last", 10.32, "hall")
def _(t, T): cam(t, [(0, (-23.2, -1.5, 8.5), (-25.5, 13.5, 10.6), 40), (T * .75, (-23.4, -.8, 7.2), (-25.5, 13.5, 6.5), 40), (T, (-23.4, -.6, 7.1), (-25.5, 13.5, 6.4), 40)], fstop=8, hit=[(T * .72, .07)])
@shot("v12_worst", 11.04, "hall")
def _(t, T):  # everybody stares; he gives a small polite wave (and one kid waves back)
    screen("VILLAIN", "red"); act("vmom", 3.5, -6.4, 170, t, do(t, dict(lean=(-5, 0, 0)), (.1, "flinch", None, .6)), [(0, "neutral"), (.1, "worried")]); act("vdad", 6.2, -4.2, 165, t, do(t, {}, (.3, "shake", dict(a=10, f=7))), "neutral")
    act("skye", -3.5, -6.4, -170, t, do(t, dict(lean=(-6, 0, 0)), (.18, "flinch", None, .6)), [(0, "smile"), (.18, "awe")]); act("dustin", -6.2, -4.2, -165, t, do(t, dict(lean=(-6, 0, 0)), (.6, "wave", dict(side="L"))), "smile")
    r = milo(0, P[1], 0, t, do(t, {}, (.42, "wave", dict(f=9, hi=120))), [(0, "scared"), (.3, "worried+blink"), (.42, "worried")], z=P[2]); sweat(r, t, .3); push(t, T, (.8, -16.5, 7.8), (.6, -15.3, 7.5), (0, 3.6, 5.3), 24, fstop=6)
# ================================================================= everybody else got HERO (12.4 - 21.3)
@shot("v13_class", 12.36, "hall")
def _(t, T):  # a blue number on each side of him, the red one in the middle; they bounce, he sags and looks from one to the other
    screen("VILLAIN", "red"); milo(0, -6.0, 0, t, do(t, dict(head=(8, 0, 0)), (.25, "pose", dict(head=(15, 0, 0), sq=.03)), (.7, "look", dict(a=26, f=4.4), .9)), [(0, "worried"), (.15, "worried+blink"), (.25, "sad")], b=dict(k=.5))
    for i, (w, n, x) in enumerate((("skye", "#212", -2.7), ("finn", "#19", 2.7))): r = act(w, x, .2, 0, t, do(t, {}, (-.3 - i * .2, "hop", dict(h=.16, per=.46)), (-1, "armsup", dict(a=160, out=12))), "happy", live=False); badge(r, n, "HERO", "blue", slot=1 + i, k=.5); confetti((x, 2.4, 5.6), t - .1 - i * .5, 14, 5 + i, 1.4, 4.5)
    push(t, T, (.5, -15.2, 4.4), (.4, -14.6, 4.4), (0, -6.0, 4.5), 35, fstop=6)
@shot("v14_dustin", 14.12, "hall")
def _(t, T):  # even Dustin: he does a little dance about it
    screen("HERO", "blue"); r = act("dustin", 0, P[1], 0, t, do(t, {}, (.06, "pump")), "grin", z=P[2], wear=("glue",)); badge(r, "#301", "HERO", "blue", age=t, slot=1, prev="#0"); confetti((0, P[1] + 2.4, 6.4), t - .1, 18, 9, 2.0, 5.0); vcam(t, T, -.6, hit=[(.03, .04)])
@shot("v15_glue", 15.04, "hall")
def _(t, T):  # glue round his mouth, the bottle in his hand: up it comes, with a happy nod
    screen("HERO", "blue"); r = act("dustin", 0, P[1], 0, t, do(t, dict(head=(0, 0, 4)), (.04, "pose", dict(aR=(104, 20, 0))), (.45, "nod", dict(a=8, f=13), .5)), "happy", z=P[2], wear=("glue",)); badge(r, "#301", "HERO", "blue", slot=1); hold("glue", r, "R", (0, 0, -.1), s=1.5)
    med(t, T, -.35, P[1], d=6.6, h=4.5, tz=4.6, lens=35, fstop=2.8, hit=[(.36, .04)])
@shot("v16_mom", 16.16, "hall")
def _(t, T):  # she sobs (tears fly), dad stands tall
    act("vdad", 4.6, -1.0, -8, t, do(t, {}, (.15, "hips")), "neutral"); m = act("vmom", 1.4, -2.2, 6, t, do(t, dict(aL=(46, -14, 0), aR=(46, -14, 0), head=(6, 0, 0)), (.0, "tremble"), (.15, "nod", dict(a=9, f=13), .65)), "cry"); sweat(m, t, .1, 1); sweat(m, t, .3, -1)
    med(t, T, 1.4, -2.2, 6, d=6.0, h=4.8, tz=4.9, lens=35, fstop=2, zoom=[(.4, .09)])
@shot("v17_dad", 17.00, "hall")
def _(t, T):  # the handshake (proud dad, confused son, who is shaken off his feet a little)
    s = 5 * math.sin(t * 15); r = milo(-1.5, -4.0, 90, t, dict(aR=(74 + s, 0, 0), head=(-8, -38, 0), dz=.05 * abs(math.sin(t * 15))), [(0, "smile"), (.3, "smile+blink"), (.4, "worried")], live=False, b=dict(off=(.2, 0, 0)))
    act("vdad", 1.45, -2.9, -90, t, dict(aL=(58 + s, 0, 0), head=(6 + 4 * math.sin(t * 7.5), 40, 0), lean=(4, 0, 0)), "grin", live=False); bubble(r, "?", t, .4, side=1, out=1.25); push(t, T, (0, -13.6, 3.7), (0, -12.9, 3.7), (0, -4.2, 3.75), 35, fstop=2.8)
@shot("v18_weird", 17.92, "hall")
def _(t, T):  # he looks at his hand, and shrugs; dad gives a thumbs-up arm
    act("vdad", 3.2, -2.4, -60, t, do(t, {}, (.1, "point", dict(up=118, inn=0))), "grin"); milo(-1.5, -4.0, 20, t, do(t, dict(head=(0, 16, 0), aR=(30, 8, 0)), (.16, "shrug", None, .45)), [(0, "worried"), (.12, "worried+blink"), (.22, "neutral")]); med(t, T, -1.5, -4.0, 20, d=5.2, lens=35, fstop=2)
@shot("v19_cat", 18.60, "home")
def _(t, T):  # the cat (the channel's gray cat with the bandaid) sits on the mailbox in his new cape: Milo does a double take and points; the cat tilts his head, then sits up proud
    milo(OX + 1.6, -4.4, 24, t, do(t, dict(head=(2, 0, 0)), (.15, "take", dict(a=22)), (.96, "point", dict(side="L", up=66, inn=0))), [(0, "neutral"), (.55, "neutral+blink"), (.65, "awe"), (1.0, "happy")]); kitty(OX + 4.9, -3.5, 3.72, -14, do=[(.3, "tilt"), (.96, "proud")], look=-22)
    sparkle((OX + 4.9, -3.5, 4.5), max(0, t - .9), 3, 1.5, 2); push(t, T, (OX + 2.6, -13.4, 3.9), (OX + 2.7, -12.6, 3.95), (OX + 2.8, -3.6, 4.15), 32, fstop=4, whip=(-5, 0, 0))
@shot("v20_hench", 20.28, "home")
def _(t, T):  # he turns his back: HENCHMAN (a wiggle, and chin up on the word)
    kitty(OX + 4.9, -3.3, 3.72, 180, do=[(.0, "wiggle"), (.42, "proud")]); push(t, T, (OX + 4.9, -7.0, 9.6), (OX + 4.9, -6.6, 9.3), (OX + 4.9, -3.1, 4.3), 40, fstop=8, hit=[(.42, .04)])
# ================================================================= the welcome kit (21.3 - 30.3)
@shot("v21_kit", 21.28, "home")
def _(t, T):
    milo(OX, -3.4, 0, t, do(t, dict(aL=(58, -4, 0), aR=(58, -4, 0), head=(10, 0, 0)), (.3, "nod", dict(a=8, f=12))), [(0, "awe"), (.3, "happy")], b=dict(k=.55, dz=-.2)); at(use("kit"), (OX, -4.75, 1.72)); kitty(OX + 4.9, -3.5, 3.72, 20, do=[(.5, "tilt", -1)], look=-28)
    [sparkle((OX + sx * 1.75, -4.75, 2.3), t, 2, .5, 3 + sx) for sx in (-1, 1)]; push(t, T, (OX + .5, -11.0, 4.7), (OX + .4, -10.2, 4.7), (OX, -3.9, 3.3), 32, fstop=5)
@shot("v22_cape", 22.42, "home")
def _(t, T):  # the cape goes on: a twist, a hop, it swings
    milo(OX, -3.4, -30, t, do(t, dict(aL=(8, 14, 0), aR=(8, 14, 0)), (.18, "pose", dict(aL=(12, 40, 0), aR=(12, 40, 0), head=(-8, 0, 0), yaw=22)), (.4, "hop", dict(h=.2, n=1))), [(0, "determined"), (.4, "grin")]); sparkle((OX, -3.4, 2.0), t, 4, 2.4, 0)
    push(t, T, (OX + 1.4, -11.6, 2.2), (OX + 1.2, -10.8, 2.3), (OX, -3.4, 3.7), 28, fstop=4)
@shot("v23_book", 23.22, "home")
def _(t, T):  # the title is real text; his eyes go along the lines, then come up over it
    milo(OX, -3.4, 0, t, do(t, dict(HOLD, head=(12, 0, 0)), (1.2, "pose", dict(head=(3, 0, 0)))), [(0, "neutral"), (.35, "neutral+l"), (.75, "neutral+r"), (1.2, "worried")], b=dict(k=.5, dz=-.3)); at(use("book"), (OX, -4.72, 2.42), (-6, 0, 0), 1.5)
    push(t, T, (OX - .5, -10.6, 3.0), (OX - .3, -9.9, 2.95), (OX, -4.4, 2.8), 35, fstop=6)
@shot("v24_try", 25.26, "home")
def _(t, T):  # the evil laugh: a big breath, arms up, head back ... and it fizzles (the narrator chuckles here). The cat jumps
    milo(OX, -3.4, 0, t, do(t, {}, (.0, "pose", dict(aL=(18, 30, 0), aR=(18, 30, 0), head=(10, 0, 0), sq=.07), .3), (.3, "armsup", dict(a=150, out=34)), (.3, "pose", dict(head=(-14, 0, 0))), (.3, "hop", dict(h=.22, n=1)), (.72, "pose", dict(aL=(96, 34, 0), aR=(96, 34, 0), head=(0, 0, 0)))), [(0, "determined"), (.3, "shout"), (.72, "happy")], live=False)
    kitty(OX + 4.9, -3.5, 3.72, 20, do=[(.34, "jump", .6)], look=-28); push(t, T, (OX - 1.2, -9.6, 1.6), (OX - 1.0, -9.0, 1.8), (OX, -3.4, 4.2), 26, fstop=4, hit=[(.32, .06)])
@shot("v25_giggle", 26.24, "home")
def _(t, T):  # ... a giggle: shoulders up, a hand to his mouth, his head wags; then a glance to see if anybody heard
    milo(OX, -3.4, 0, t, do(t, {}, (.0, "giggle"), (.62, "pose", dict(head=(2, 0, 0)), )), [(0, "happy"), (.64, "smile+l")]); med(t, T, OX, -3.4, 0, 10, d=5.4, lens=35, fstop=2, roll=1.4 * math.sin(t * 12) * max(0, 1 - t / .6))
@shot("v26_card", 27.16, "home")
def _(t, T): r = milo(OX, -3.4, 0, t, do(t, dict(head=(4, -16, 0)), (.03, "pose", dict(aR=(100, 4, 0)))), "neutral"); hold("card", r, "R", (-.1, -.1, .55), (0, 0, 0), 1.0); push(t, T, (OX - .5, -10.9, 3.9), (OX - .5, -10.2, 3.9), (OX - .55, -3.6, 4.2), 32, fstop=4)
@shot("v27_welcome", 28.12, "home")
def _(t, T):  # the card, readable; he reads it out (his head bobs on the words)
    milo(OX, -3.4, 0, t, say(dict(HOLD, head=(12, 0, 0)), Q["card"], .55, hand=False), [(0, "neutral"), (.5, "neutral+l"), (.98, "neutral+r"), (1.4, "worried")], b=dict(k=.5, dz=-.4)); at(use("card"), (OX, -4.72, 2.62), (-6, 0, 0), 1.55)
    push(t, T, (OX + .5, -9.9, 3.0), (OX + .3, -9.6, 2.95), (OX, -4.4, 2.85), 35, fstop=6)
# ================================================================= the number over his head (30.3 - 37.9)
@shot("v28_worst", 30.32, "home")
def _(t, T): r = milo(OX - 2.0, -4.1, 14, t, do(t, dict(head=(-12, 0, 0)), (.12, "point", dict(up=150, inn=0))), [(0, "worried"), (.12, "worried+u")]); sweat(r, t, .3); med(t, T, OX - 2.0, -4.1, 14, -8, d=5.8, lens=35, fstop=2)
@shot("v29_floats", 31.20, "home")
def _(t, T):  # he swats at it and jumps for it; it bobs out of reach
    x = OX - 3.0 + 2.6 * t; h = .5 * math.sin(math.pi * (t - .55) / .4) if .55 < t < .95 else 0; milo(x, -4.1, 62, t, walk(t, 1.8, 22, 10, 2, aR=(165, 16 + 12 * math.sin(t * 8), 0), head=(-14, 0, 0), dz=h), [(0, "worried+u"), (.5, "shout"), (.95, "worried+u")], live=False, b=dict(dz=.5 + .22 * math.sin(t * 8) + .5 * h))
    cam(t, [(0, (x + 6.6, -11.0, 3.0), (x + .1, -4.1, 4.6), 28), (T, (x + 6.8, -10.4, 3.1), (x + .1, -4.1, 4.6), 28)], fstop=4)
@shot("v30_every", 32.74, "home")
def _(t, T):  # the neighbours see it: one points, one jumps back
    milo(OX + 6.9 + .9 * t, -5.4, 90, t, walk(t, 1.7, 22, 16, 2), "worried", live=False); act("curly", OX + 13.8, -3.5, -112, t, do(t, dict(head=(-4, 0, 0)), (.12, "point", dict(up=84))), [(0, "smile"), (.12, "awe")])
    r = act("kid2", OX + 16.5, -3.4, -112, t, do(t, dict(lean=(-8, 0, 0)), (.28, "flinch", None, .5)), [(0, "smile"), (.28, "scared")]); bubble(r, "!", t, .3, side=-1); push(t, T, (OX + 1.5, -11.5, 4.2), (OX + 2.1, -11.1, 4.2), (OX + 10.5, -4.2, 4.3), 30, fstop=6)
def abed(t, face="neutral", cat=(1.5, 1.5, 150), b=None, pose=None, cdo=(), pw=None):  # Milo in his bed, the number over it, the cat on the blanket
    r = milo(BX, 2.3, 0, t, pose or {}, face, z=2.33, tilt=-90, live=False, b=b, wear=(), pw=pw or dict(level=1))  # (in bed only the one small puff: the full smoke lay on the blanket like spots)
    if cat: kitty(BX + cat[0], 2.3 + cat[1], 2.89, cat[2], do=cdo)
    return r
@shot("v31_allday", 33.66, "bed", "night")
def _(t, T):  # awake all night: he turns his head from side to side, the cat twitches, his small sad smoke glows purple over the bed
    r = abed(t, pose=dict(head=(0, 22 * math.sin(t * 5), 0)), cdo=[(.1, "jump", .5), (.5, "shake")], pw=dict(level=2.6, pop=t)); r.pw["lamp"].data.energy = 900 * (1 + .3 * math.sin(t * 9)); X["key"] = 1.6; X["rimk"] = 1.8
    push(t, T, (BX + 2.6, -4.4, 9.0), (BX + .6, -3.2, 7.8), (BX, 4.9, 3.5), 28, fstop=5, tr=1, hit=[(.1, .04)])
@shot("v32_mistake", 34.36, "bed")
def _(t, T):  # "This is a mistake": a finger goes up, his head bobs on the words; the cat looks up and nods
    X["blanket"].hide_render = False; kitty(BX + .9, 3.0, 2.89, 30, do=[(.55, "look", 22), (.8, "nod")])
    milo(BX + 3.2, -4.0, -8, t, say(do(t, {}, (.45, "point", dict(up=168, inn=0))), Q["mistake"], hand=False), [(0, "worried"), (.5, "determined")]); med(t, T, BX + 3.2, -4.0, -8, 10, d=6.4, lens=32, fstop=2.8)
@shot("v33_good", 35.74, "home")
def _(t, T):  # he marches out to do good, talking (head-bob on every word, a fist up on "so much good"); the cat trots after him
    y = 1.2 - 2.6 * t; milo(OX, y, 0, t, say(do(t, walk(t, 2.0, 30, 30, 3), (.4, "point", dict(up=150, inn=0), .7)), Q["good"], .6, hand=False), "determined", live=False); kitty(OX + 1.9, y + 3.2, 0, 0, do=[(0, "hop", 99)])
    cam(t, [(0, (OX + .8, y - 7.6, 2.6), (OX, y, 4.3), 28), (T, (OX + .5, y - 7.2, 2.8), (OX, y, 4.3), 28)], fstop=4)
# ================================================================= MONDAY: the old lady (37.9 - 43.1)
def granny(x, y, t, pose, face="sly"): r = act("granny", x, y, 90 if x != TX - 5.6 else 96, t, pose, face, live=False); hold("bag", r, "R", (.2, 0, -.9 + .06 * math.sin(t * 9)), (0, 0, 90), 1.15); return r
HELP["granny"] = ("granny",)
@shot("v34_monday", 37.88, "town")
def _(t, T):  # a car whooshes through the crossing in front of them (below their faces), then he offers his arm; she keeps looking over her shoulder
    at(X["mover"], (TX + 2.4, -9 + 34 * t, .0), (0, 0, 180)); milo(TX - 5.6, 2.3, 76, t, do(t, dict(head=(0, -18, 0)), (.5, "pose", dict(aR=(36, 34, 0))), (.62, "nod", dict(a=7))), [(0, "smile"), (.5, "happy")])
    granny(TX - 5.6, -1.5, t, dict(aR=(30, 0, 0), head=(0, 14 + 20 * math.sin(t * 5), 0))); push(t, T, (TX + 8.3, -1.2, 3.2), (TX + 7.8, .6, 3.3), (TX - 5.6, .4, 3.9), 30, fstop=6, tr=1, hit=[(.2, .04)])  # (tr=1 and no whip: the long travel started this camera inside the shop across the street, three blank frames)
@shot("v35_cross", 39.04, "town")
def _(t, T):
    x = TX - 2.6 + 2.4 * t; milo(x, 2.3, 90, t, walk(t, 1.8, 24, 14, 2, aL=(150, 28 + 10 * math.sin(t * 9), 0), head=(0, -16 * math.sin(t * 4), 0)), "smile", live=False); granny(x + .3, -1.5, t, walk(t + .3, 2.3, 20, 0, 4, aR=(30, 0, 0)))
    push(t, T, (TX + 8.8, -5.4, 9.0), (TX + 8.6, -4.8, 8.6), (TX - 1.4, .3, 2.6), 26, fstop=6)
@shot("v36_police", 39.68, "town")
def _(t, T):  # the hero police burst out of the bank behind her (dust, speed lines, a jolt)
    x = TX + .2 + 1.4 * t; granny(x, -1.1, t, walk(t + .3, 2.5, 22, 0, 5, aR=(30, 0, 0), head=(0, -30 * ez((t - .4) / .2), 0)), [(0, "sly"), (.42, "worried")])
    r = rn("cop1", TX - 8.4 + 2.4 * t, 2.2, 90, t, 0, "shout", aR=(92, 0, 0)); rn("cop2", TX - 12.4 + 2.4 * t, 3.6, 90, t, .4, "shout"); speed(r, t, 4); push(t, T, (TX + 8.9, 0, 2.8), (TX + 8.9, .3, 3.0), (TX - 1.0, .3, 4.2), 24, fstop=6, hit=[(.05, .07)])
@shot("v37_money", 41.14, "town")
def _(t, T):  # her own little evil laugh
    act("granny", TX + 1.6, -1.5, 90, t, do(t, dict(aL=(52, -8, 0), aR=(52, -8, 0), head=(4, 0, 0)), (.08, "laugh", dict(arms=False))), "grin"); at(use("bag"), (TX + 3.1, -1.5, 1.15 + .05 * abs(math.sin(t * 9.5))), (0, 0, 90), 1.15)
    med(t, T, TX + 1.6, -1.5, 90, -12, d=6.8, h=3.5, tz=3.2, lens=35, fstop=4, zoom=[(.3, .08)])
@shot("v38_800", 41.90, "town")
def _(t, T):  # hopeful little bounces ... then the number
    r = milo(TX + 1.6, 2.6, 90, t, do(t, dict(head=(-12, 0, 0)), (.1, "hop", dict(h=.1, n=2, per=.3)), (.84, "flinch", dict(up=70, out=0, inn=28), .3), (1.0, "slump")), [(0, "smile+u"), (.72, "smile+blink"), (.82, "scared+u"), (1.06, "worried+u")], b=dict(k=.5)); sweat(r, t, .95)
    med(t, T, TX + 1.6, 2.6, 90, 8, d=5.8, tz=4.35, lens=35, fstop=2, hit=[(.82, .03)])
# ================================================================= TUESDAY: the door (43.1 - 47.3)
JD = (TX - 5.7, 31.7)  # where he stands to hold the jail door
def jdoor(t, face="smile", beats=(), door=104, **k): X["jaildoor"].rotation_euler = (0, 0, math.radians(door)); return milo(JD[0], JD[1], 34, t, do(t, dict(aR=(26, 64, 0), head=(0, -14, 0)), *beats), face, **k)
HELP["jdoor"] = ("vmilo",)
@shot("v39_tuesday", 43.10, "town")
def _(t, T): jdoor(t, beats=((.5, "pose", dict(aL=(64, 16, 0)), .6), (.62, "nod", dict(a=8))), door=104 * back(t / .4)); med(t, T, JD[0] - .2, JD[1] - .15, 34, 14, d=7.8, lens=35, fstop=4)  # the door swings open (and a little too far, and back); "after you"
@shot("v40_polite", 44.34, "town")
def _(t, T):  # three very polite men in stripes tiptoe out; the first one salutes him, he nods back
    jdoor(t, [(0, "smile"), (.7, "happy")], ((.7, "nod", dict(a=8)),))
    for i, w in enumerate(("crook1", "crook2", "crook3")): act(w, TX - 6.4 - 2.6 * i + 1.3 * t, 27.8, 90, t, do(t + i * .3, dict(head=(-16, 20 if i == 0 else 0, 0)), (-9, "sneak"), *(((.35, "salute", None, .6),) if i == 0 else ())), ("grin", "smile", "sly")[i], live=False, scale=.8)
    push(t, T, (TX - 1.0, 21.6, 5.3), (TX - 1.5, 22.6, 5.0), (TX - 5.7, 29.8, 3.5), 30, fstop=8, tr=1)  # from the street side: the three pass in front, Milo and his number stay in view at the door behind them
@shot("v41_jail", 45.58, "town")
def _(t, T):  # the camera snaps back: JAIL. They run (dust, speed lines); a kid at the ice-cream cart turns to look
    jdoor(t, [(0, "smile"), (.3, "smile+blink"), (.4, "scared"), (.72, "worried")], ((.4, "flinch", None, .5),), door=104 + 4 * math.sin(t * 14) * max(0, 1 - t))
    for i, (w, y) in enumerate((("crook1", 26.6), ("crook2", 25.2), ("crook3", 28.8))): r = rn(w, TX - 2.4 - 2.2 * i + 4.4 * t, y - 1.5 * t, 76, t, i * .3, "grin", scale=.8); i == 0 and speed(r, t, 4)
    act("pedC", TX - 6.5, 36.6, -90, t, do(t, dict(aR=(70, 0, 0)), (.3, "pose", dict(head=(-4, 62, 0)))), [(0, "smile"), (.34, "awe")]); push(t, T, (TX + 6.6, 23.6, 3.4), (TX + 6.6, 23.0, 3.6), (TX - 9.0, 32.0, 5.4), 21, 19.5, fstop=8, zoom=[(.28, -.07)], hit=[(.28, .06)])  # (from the kerb: under the toy shop's awning one of its hanging brackets stood in front of the lens)
@shot("v42_500", 46.40, "town")
def _(t, T): r = jdoor(t, [(0, "worried"), (.1, "worried+blink"), (.2, "scared+u"), (.62, "worried+u")], ((.2, "flinch", dict(up=70, out=0, inn=28), .35),), b=dict(k=.5)); sweat(r, t, .45, -1); med(t, T, JD[0], JD[1], 34, 22, d=5.8, tz=4.35, lens=35, fstop=2.8, hit=[(.2, .03)])  # the face reacts on the same beat as the body: worried, a blink, scared on the pop, worried again (this camera had slipped into the comment: the 500 was shown from across the street)
# ================================================================= WEDNESDAY: the garden (47.3 - 51.4)
def hose(r, to, t, spray=1.0):  # the hose from the wall tap to his hand, and the water
    h = r.hand("R"); at(use("nozzle"), h, (0, 0, math.degrees(r.root.rotation_euler.z))); R["hose"].path([(SX - 5.2, 11.3, 2.0), (SX - 5.4, 10.4, .3), (SX - 7.6, 9.2, .12), (r.root.location.x + 1.6, r.root.location.y + 1.4, .12), (h.x + .3, h.y + .5, h.z - .9), (h.x, h.y + .25, h.z)])
    if spray: a, b = V(h) + V((0, -.6, 0)), V(to); R["jet"].path([a.lerp(b, k / 8) + V((0, 0, 1.6 * spray * 4 * (k / 8) * (1 - k / 8) + .05 * math.sin(t * 30 + k))) for k in range(9)]); at(use("splash"), to, (0, 0, t * 200), .8)
@shot("v43_wed", 47.26, "school")
def _(t, T):  # he hums along (a bounce, a nod) while he waters
    r = milo(SX - 11.5, 7.9, 0, t, do(t, dict(aR=(58, 4, 0), head=(8, 0, 0)), (.1, "hop", dict(h=.08, per=.5)), (.1, "nod", dict(a=6, f=6.3), 9)), "happy"); hose(r, (SX - 11.5 + 1.2 * math.sin(t * 3), 4.4, .9), t)
    push(t, T, (SX - 10.0, -1.0, 3.2), (SX - 10.3, -.4, 3.3), (SX - 11.4, 7.4, 3.9), 28, fstop=6, whip=(0, 0, 3))
@shot("v44_all", 48.40, "school")
def _(t, T):  # all of it: the flood
    X["water"].location.z = .7 + .5 * t / T; r = milo(SX - 11.5, 7.9, 0, t, do(t, dict(aR=(70, 4, 0)), (.1, "hop", dict(h=.08, per=.5))), "happy"); hose(r, (SX - 10 + 3 * math.sin(t * 3), -1.5, 1.2), t, 1.5)
    push(t, T, (SX - 3.6, -24, 9.6), (SX - 4.2, -22.6, 9.2), (SX - 9.0, 5.4, 3.4), 24, fstop=8, zoom=[(.05, -.06)], hit=[(.05, .08)])
@shot("v45_gym", 49.42, "school")
def _(t, T): X["water"].location.z = 1.3; push(t, T, (SX + 26.8, -11.0, 3.6), (SX + 27.4, -10.0, 3.7), (SX + 31, 8.4, 5.0), 26, fstop=8, whip=(-7, 0, 0))
@shot("v46_principal", 50.06, "school")
def _(t, T):  # the principal, up to his waist, a lily pad on his head: a slow facepalm
    X["water"].location.z = 1.7; r = act("principal", SX, 1.6, -6, t, do(t, dict(aL=(4, 14, 0), aR=(4, 14, 0)), (.12, "facepalm")), [(0, "neutral"), (.12, "sad")]); at(use("lily"), hp(r, (0, -.05, 5.34)), (0, 0, 30), .95); at(use("drips"), hp(r, (0, -.1, 5.0 - (t * 1.5) % .5)), (0, 0, 0), 1.0)
    med(t, T, SX, 1.6, -6, 6, d=7.2, h=4.7, tz=4.9, lens=35, fstop=4)  # right under the SCHOOL sign and the clock (off centre, the frame cut the sign); no water jet here: it was hidden behind his arm and its foam read as snowballs
@shot("v47_400", 50.70, "school")
def _(t, T):
    X["water"].location.z = 1.3; r = milo(SX - 11.5, 7.9, 0, t, do(t, dict(aR=(30, 6, 0), head=(-12, 0, 0)), (.14, "flinch", dict(up=70, out=0, inn=28), .3)), [(0, "smile"), (.04, "smile+blink"), (.14, "scared+u"), (.5, "worried+u")], b=dict(k=.5)); hose(r, (0, 0, 0), t, 0); sweat(r, t, .3)
    med(t, T, SX - 11.5, 7.9, 0, -10, d=6.0, tz=4.3, lens=35, fstop=4, hit=[(.14, .03)])
# ================================================================= THURSDAY: the dog (51.4 - 57.9)
MD = (TX - 6.2, 12.4); DG = (TX - 5.6, 14.9); MR = 120  # Milo and the dog, by the park
def dog(t, hop=0.0, wag=1.0): X["dogtail"].rotation_euler = (0, .5 * wag * math.sin(t * 15), 0); return at(use("dog"), (DG[0], DG[1], .24 + hop), (0, 0, 40), (1, 1, 1 - .25 * hop))
def cop(t, face="determined", pose=None, **k): r = act("cop1", TX - 8.7, 17.2, 62, t, pose or dict(aL=(34, 4, 0), head=(8, 10, 0)), face, **k); badge(r, "#40", "HERO", "blue", slot=1); R["leash"].tie(r.hand("L"), (DG[0] + .1, DG[1] + .2, 1.3), .25); return r
HELP["cop"] = ("cop1",)
@shot("v48_thu", 51.36, "town")
def _(t, T):
    y = MD[1] - 2.2 * (1 - ez(t / T)); r = milo(MD[0], y, MR, t, walk(t, 1.7, 20, 0, 2, aL=(56, 8, 0)) if t < T - .1 else dict(aL=(56, 8, 0)), "happy", live=False); hold("sandwich", r, "L", (0, 0, .05), s=1.3); dog(t, .1 * abs(math.sin(t * 8)), .6)
    push(t, T, (TX + 6.4, 10.6, 3.0), (TX + 5.6, 11.2, 3.1), (TX - 6.2, 13.2, 3.5), 32, fstop=5, whip=(0, -5, 0))
@shot("v49_give", 52.32, "town")
def _(t, T):
    r = milo(MD[0], MD[1], MR, t, do(t, dict(aL=(56, 8, 0)), (.42, "pose", dict(aL=(46, 30, 0), head=(12, 0, 0), lean=(8, 0, 0))), (.7, "nod", dict(a=6))), [(0, "smile"), (.42, "happy")]); hold("sandwich", r, "L", (0, 0, .05), s=1.3); dog(t, .18 * abs(math.sin(t * 7)))
    push(t, T, (TX + 3.0, 14.0, 3.0), (TX + 2.3, 13.9, 3.0), (TX - 6.2, 13.5, 3.5), 35, fstop=5)
@shot("v50_herodog", 53.48, "town")
def _(t, T):  # at the other end of the leash: a hero. Milo looks twice and jumps back
    r = milo(MD[0], MD[1], MR, t, do(t, dict(aL=(40, 8, 0), head=(-14, 0, 0)), (.05, "take", dict(a=16)), (.5, "flinch", None, .5)), [(0, "smile"), (.2, "neutral"), (.42, "neutral+blink"), (.52, "scared")]); bubble(r, "!", t, .55, side=-1); dog(t, .08 * abs(math.sin(t * 9)), 1.4); at(use("sandwich"), (DG[0] + .5, DG[1] - .62, 1.16), (0, 20, 40), 1.1)
    cop(t, pose=do(t, dict(aL=(34, 4, 0), head=(8, 10, 0)), (.3, "shake", dict(a=9, f=7)))); push(t, T, (TX + 7.4, 12.6, 2.8), (TX + 6.6, 13.0, 3.0), (TX - 7.0, 14.9, 4.4), 30, fstop=6, zoom=[(.3, -.06)], hit=[(.3, .05)])
def machine(t, T, txt, flip, a, b, tg, lens=24, words=()):  # "the machine called that ...": the words come up on its screen (with a thud), and swell as the narrator says them
    v = t >= flip; screen(txt if v else ". . .", "red" if v else "grey", pop=(t - flip) if v else None); X["eye"].location.x = .5 * math.sin(t * 5.2) * (1 - v); X["eye"].location.z = 5.75 - .1 * v; mspeak(words)
    burst((0, 8.6, 10.7), t - flip, 10, 4.2, 2.0, False); push(t, T, a, b, tg, lens, fstop=8, hit=[(flip, .09)], zoom=[(flip, .1)], tr=3.4)  # the eye darts while it thinks; the verdict slams on with stars, a jolt and a crash zoom
@shot("v51_bribe", 54.54, "hall")
def _(t, T): machine(t, T, "BRIBING\nA SIDEKICK", .92, (-5.4, -6.5, 2.4), (-4.4, -4.6, 2.8), (0, 8.6, 8.4), words=Q["bribe"])
@shot("v52_350", 56.60, "town")
def _(t, T):  # the number, a wince, then the sigh: everything sinks
    r = milo(MD[0], MD[1], 100, t, do(t, dict(head=(-12, 0, 0)), (.18, "flinch", dict(up=70, out=0, inn=28), .3), (.9, "pose", dict(head=(7, 0, 0), lean=(6, 0, 0), aL=(3, 11, 0), sq=.04))), [(0, "worried+u"), (.08, "worried+blink"), (.18, "scared+u"), (.5, "worried+u"), (.9, "sad")], b=dict(k=.5)); dog(t, 0, .5)
    cop(t, pose=do(t, dict(aL=(34, 4, 0), head=(8, 10, 0)), (.5, "nod", dict(a=6, f=8)))); med(t, T, MD[0], MD[1], 100, -14, d=6.0, tz=4.3, lens=35, fstop=2.8, hit=[(.18, .03)])
@shot("v53_gaveup", 57.94, "town")
def _(t, T): milo(TX - 6.2, 2.0 - 1.6 * t, 0, t, walk(t, 1.3, 16, 6, 8, head=(22, 6 * math.sin(t * 2.6), 0)), "sad", live=False); push(t, T, (TX - 5.0, -6.6, 2.4), (TX - 5.2, -6.2, 2.5), (TX - 6.2, 1.2, 4.0), 30, fstop=4)
# ================================================================= the weekend in bed (58.5 - 63.6)
@shot("v54_bed", 58.54, "bed")
def _(t, T): abed(t, [(0, "neutral"), (.8, "neutral+blink"), (.95, "neutral")], pose=dict(head=(0, 10 * ez((t - .3) / .5), 0)), cdo=[(.4, "tilt"), (.9, "look", -20)]); push(t, T, (BX + 2.4, -6.8, 10.4), (BX + 2.0, -6.0, 10.0), (BX, 4.2, 3.0), 28, fstop=5, whip=(0, 0, 4))
@shot("v55_nothing", 59.90, "bed")
def _(t, T):  # nothing at all: the window goes from day to night, the cat sleeps, a "..." hangs in the air
    X["mood2"] = ("night", ez(t / T)); abed(t, "neutral+u", cdo=[(-1, "duck", 9)]); bubble((BX + 2.6, 5.2, 4.3), ". . .", t, .25, out=0, up=0); push(t, T, (BX - .4, -1.9, 9.4), (BX - .2, -1.5, 9.0), (BX + .55, 5.2, 3.0), 32, fstop=5)
@shot("v56_low", 61.04, "hall")
def _(t, T): machine(t, T, "LYING LOW", .98, (5.0, -5.6, 3.0), (4.2, -4.0, 3.4), (0, 8.6, 8.6), words=Q["low"])
@shot("v57_300", 62.68, "bed")
def _(t, T): abed(t, [(0, "neutral"), (.1, "neutral+blink"), (.2, "scared+u")], pose=do(t, {}, (.2, "pose", dict(head=(-12, 0, 0)))), cdo=[(.2, "jump", 1.0), (.8, "shake")]); push(t, T, (BX + 1.4, -3.8, 8.6), (BX + 1.2, -3.2, 8.4), (BX, 5.0, 3.4), 32, fstop=5, hit=[(.2, .06), (.72, .05)])
# ================================================================= Monday at school (63.6 - 74.1)
TB = (LX - 9.0, -2.1)  # the far bench of the first table; sitting kids face the camera
SIT = dict(lL=(88, 0, 0), lR=(88, 0, 0)); sitz = lambda s: 1.39 - 1.5 * s
@shot("v58_lunch", 63.56, "lunch")
def _(t, T):  # he brings his tray to the seat between two classmates (who nudge each other)
    for i, (w, sx) in enumerate((("kid2", -1), ("curly", 1))): act(w, TB[0] + sx * 2.9, TB[1], 0, t, do(t, dict(SIT, head=(0, -24 * sx, 0)), (.3 + .2 * i, "take", dict(a=-18 * sx))), [(0, "smile"), (.8 + .2 * i, "worried")], z=sitz(.85))
    y = 3.4 - 2.4 * t; r = milo(TB[0], y, 0, t, walk(t, 1.7, 22, 0, 2, aL=(60, 0, 0), aR=(60, 0, 0)), "smile", live=False); at(use("tray"), (TB[0], y - 1.5, 2.55 * .86 + .32 + r.p.get("dz", 0)))
    push(t, T, (LX - 7.6, -12.2, 4.7), (LX - 7.9, -11.4, 4.6), (LX - 9, -1.0, 3.9), 26, fstop=6, whip=(6, 0, 0))
@shot("v59_scoot", 64.44, "lunch")
def _(t, T):  # he sits down; they slide away, one to each side, right out of the frame (stopping at its edge left two headless shoulders); he looks left, right, and sags
    k = ez((t - .15) / .7); milo(TB[0], TB[1], 0, t, do(t, dict(SIT), (.15, "look", dict(a=24, f=4.4), .7), (.8, "slump")), [(0, "smile"), (.2, "neutral"), (.7, "neutral+blink"), (.8, "sad")], z=sitz(.86)); at(use("tray"), (TB[0], TB[1] - 1.9, 2.6))
    for w, sx in (("kid2", -1), ("curly", 1)): act(w, TB[0] + sx * (2.9 + 2.9 * k), TB[1], 0, t, dict(SIT, head=(0, -34 * sx, 0), lean=(0, 0, -7 * k * sx)), "scared", z=sitz(.85)); puff((TB[0] + sx * 3.4, TB[1] - .3, 1.5), t - .2, .8)
    push(t, T, (TB[0] + 1.2, -10.0, 4.4), (TB[0] + .8, -9.4, 4.3), (TB[0], TB[1], 3.9), 24, fstop=6, hit=[(.16, .05)])
TC = (DX + 3.9, 2.2); MC = (DX + .2, 1.8)  # the teacher and Milo, by the classroom door
@shot("v60_teacher", 65.64, "corr")
def _(t, T):  # at arm's length, leaning away, shaking; he reaches for it politely
    milo(MC[0], MC[1], 62, t, do(t, dict(head=(-8, 0, 0)), (.25, "pose", dict(aR=(62, 0, 0)))), "smile"); r = act("teacher", TC[0], TC[1], -58, t, do(t, dict(aL=(54, 0, 0), lean=(-9, 0, 0), head=(-4, 26, 0)), (.0, "tremble")), "worried"); hold("paper", r, "L", (-.2, -.1, .1), (0, 0, 0), 1.15); sweat(r, t, .1)
    push(t, T, (DX + 2.7, -9.6, 4.2), (DX + 2.5, -8.9, 4.2), (DX + 2.2, 2.0, 4.5), 30, fstop=5)
@shot("v61_A", 66.48, "corr")
def _(t, T):  # the teacher backs away, thumbs up
    milo(MC[0], MC[1], 0, t, do(t, dict(HOLD, head=(12, 0, 0)), (.55, "pose", dict(head=(4, 0, 0)))), [(0, "neutral"), (.5, "worried")], b=dict(k=.5, dz=-.3)); at(use("paper"), (MC[0], MC[1] - 1.34, 2.5), (-6, 0, 0), 1.5)
    act("teacher", MC[0] + 5.4 + .7 * ez(t / .8), 3.0, -30, t, do(t, dict(lean=(-6, 0, 0)), (.2, "point", dict(up=120, inn=0))), "grin"); push(t, T, (MC[0] + .5, MC[1] - 6.6, 3.5), (MC[0] + .3, MC[1] - 6.0, 3.45), (MC[0], MC[1] - 1.0, 3.4), 35, fstop=5)
@shot("v62_nicest", 67.52, "corr")
def _(t, T):  # under the BE KIND banner; the hall gives him room (they shrink against the lockers)
    x = CX - 1.5; y = 2.6 - 1.0 * t; milo(x, y, 0, t, do(t, walk(t, 1.7, 22, 0, 2), (.05, "wave", dict(f=8))), "smile", live=False); r = act("junie", x - 3.7, 3.5, 32, t, do(t, dict(lean=(-8, 0, 0), aL=(20, 30, 0), aR=(20, 30, 0)), (.2, "cower")), [(0, "worried"), (.2, "scared")])
    f = act("finn", x + 3.8, 3.5, -32, t, do(t, dict(lean=(-8, 0, 0), aL=(20, 30, 0), aR=(20, 30, 0)), (.0, "tremble"), (.35, "flinch", None, .6)), [(0, "worried"), (.35, "scared")]); sweat(f, t, .35); push(t, T, (x + .6, -8.4, 4.0), (x + .5, -7.9, 4.0), (x, 2.0, 5.7), 22, fstop=8)
@shot("v63_danger", 69.00, "corr")
def _(t, T):  # the most dangerous smile in school (a small wave, a tilted camera)
    milo(CX - 1.5, -.6, 0, t, do(t, {}, (.2, "wave", dict(side="L", hi=118, f=8), .7), (.2, "hop", dict(h=.08, n=2, per=.3))), [(0, "smile"), (.2, "happy")], b=dict(k=.5)); cam(t, [(0, (CX - 1.2, -6.1, 4.3), (CX - 1.5, -.6, 4.3), 40), (T, (CX - 1.4, -5.5, 4.3), (CX - 1.5, -.6, 4.3), 40)], fstop=2.8, roll=4 * ez(t / .5))
@shot("v64_alive", 70.20, "corr")
def _(t, T):  # he waves; they run (dust, speed lines)
    # straight down the hall: Milo and his number on the left, far; the three run down the right side and leave past the camera (on a slant they ran in front of him and into the lens)
    milo(CX + 14.0, 2.2, -70, t, do(t, {}, (.03, "wave", dict(f=9))), "smile", b=dict(k=.8))  # (5 further down the hall than the BE KIND banner, which the frame cut in half)
    for i, (w, y) in enumerate((("junie", -2.0), ("finn", -2.7), ("june", -3.4))): r = rn(w, CX + 7.2 - 2.2 * i - 5.6 * t, y, -84, t, i * .37, "shout"); i == 2 and speed(r, t, 4)
    push(t, T, (CX - 7.5, -1.0, 3.4), (CX - 8.4, -1.0, 3.5), (CX + 7.0, -1.0, 4.3), 28, fstop=6, hit=[(.1, .06)])
WP = (TX - 9.26, 59.4)  # the wanted poster on the post office
def poster(t): X["wanted"].rotation_euler = (0, math.radians(1.6 * math.sin(t * 3.1)), math.radians(90))  # it swings a little on its nail
@shot("v65_poster", 71.44, "town")
def _(t, T):  # along the post office wall: the sign over the door, the poster under it, and Milo in front, who looks at it and then at us
    poster(X["abs"]); r = milo(TX - 5.8, 60.4, 185, t, [(0, dict(aL=(8, 22, 0), aR=(8, 12, 0), head=(-8, 12, 0))), (.85, dict(aL=(8, 22, 0), aR=(8, 12, 0), head=(-8, 12, 0))), (1.15, dict(aL=(8, 22, 0), aR=(8, 12, 0), head=(0, -24, 0)))], [(0, "worried"), (1.2, "worried+l")], b=dict(k=.5)); sweat(r, t, 1.2)
    push(t, T, (TX - 3.4, 68.6, 6.0), (TX - 3.0, 67.8, 6.0), (TX - 9.0, 58.8, 4.85), 24, fstop=8, whip=(0, 6, 0))  # a little above him: his number stays under the sign, his arm stays off the poster
@shot("v66_smiling", 73.20, "town")
def _(t, T): poster(X["abs"]); push(t, T, (TX - 1.6, 59.7, 3.4), (TX - 2.6, 59.5, 3.4), (TX - 9.26, 59.4, 3.3), 40, fstop=8, zoom=[(.18, -.05)])
# ================================================================= the hallway (74.1 - 93.2)
def tiny(t, pose=None, face="worried+u", rot=24, pack=False, **k):
    r = act("tiny", TN[0], TN[1], rot, t, pose or dict(head=(-18, 10, 0)), face, **k)
    if pack: at(use("pack"), (TN[0] + .1, TN[1] - .62, 1.05), (0, 0, rot), .62)
    return r
TOSS = .64  # seconds a throw takes
def toss():  # where the backpack is in its game of catch (film clock, so it carries on across the cuts): (who holds or throws: 0 = big1, 1 = big2; 0..1 along the flight)
    c = (X["abs"] - 75.88) / TOSS + .35; return int(c) % 2, c - int(c)
def reach(t, **k):  # the first grader under it: both arms up, his head follows the pack, he jumps as it goes over
    d, f = toss(); side = (f if d == 0 else 1 - f) * 2 - 1; j = math.sin(math.pi * f) ** 2; return dict(dict(aL=(160, 10 + 8 * side, 0), aR=(160, 10 - 8 * side, 0), head=(-24, -26 * side, 0), dz=.34 * j, sq=.05 * (1 - j) * abs(math.sin(math.pi * f * 2))), **k)
def gang(t, f1="sly", f2="grin", f3="sly", look=0, pack=True, up=1.0, three=True, catch=False):  # the three big kids round him, the backpack dangled high (it swings); the other two laugh. catch=True: two of them throw it to each other over his head
    X["key"] = .55; X["rimk"] = .6; d, f = toss() if catch else (0, 0.0); thr = lambda me: (158 - 46 * math.exp(-f * 9) if d == me else 150 + 14 * ez((f - .6) / .4)) if catch else 168  # the throwing arm snaps forward and comes back up; the catching arm reaches
    r1 = act("big1", TN[0] - 3.6, TN[1] - .5, 72, t, dict(aL=(thr(0) * up + 4 * math.sin(t * 5), 6, 0), head=(6 - 14 * catch, -look * 50, 0)), f1); p2 = do(t, dict(aL=(10, 14, 0), aR=(10, 14, 0), head=(8, -look * 40, 0)), (-9, "laugh", dict(arms=False), 9 + .7 - look))
    if catch: p2 = dict(p2, aR=(thr(1), 6, 0), head=(-8, 0, 0))
    r2 = act("big2", TN[0] + 3.6, TN[1] - .5, -72, t, p2, f2); three and act("big3", TN[0] + 2.2, TN[1] - 4.2, -160, t, do(t, dict(head=(6, -look * 50, 0)), (-9, "laugh", dict(arms=False))), f3)
    if pack and catch: a, b = r1.hand("L"), r2.hand("R"); a, b = (a, b) if d == 0 else (b, a); u = ez(f); q = a.lerp(b, u); at(use("pack"), (q.x, q.y, q.z - .15 + 1.5 * math.sin(math.pi * u)), (40 * math.sin(f * 6.3), 360 * u * (1 if d == 0 else -1), 72), .8)
    elif pack: h = r1.hand("L"); at(use("pack"), (h.x, h.y, h.z - .15), (9 * math.sin(t * 5), 0, 72), .8)
    return r1
K3 = (TN[0] + 3.6, TN[1] - 3.8); K1 = (K3[0] - 2.7, K3[1] + .9); K2 = (K3[0] - .1, K3[1] + 2.9); MH = (TN[0] + 8.6, TN[1] - 3.6)  # after "Hi": the three bunch up facing Milo (who stands at MH)
def bigs(t, face="scared+u", white=(9, 9, 9), look=-14, beats=lambda i: ()):  # white = when each one goes pale (big3, big1, big2)
    out = []
    for i, (w, (x, y)) in enumerate((("big3", K3), ("big1", K1), ("big2", K2))):
        r = act(w, x, y, 40, t, do(t, dict(head=(look, 0, 0), lean=(-5, 0, 0), aL=(6, 16, 0), aR=(6, 16, 0)), *beats(i)), face(i) if callable(face) else face, seed=x); out.append(r)
        if t >= white[i]: pale(r)
    return out
@shot("v67_hall", 74.10, "corr")
def _(t, T):  # past the WET FLOOR sign left over from Wednesday
    x = CX + 11.4 - 2.3 * t; milo(x, .2, -90, t, do(t, walk(t, 1.5, 20, 12, 9, .12, head=(7, 5 * math.sin(t * 2.2), 0)), (.95, "pose", dict(head=(8, -30, 0)), .5)), [(0, "sad"), (.9, "sad"), (1.0, "worried")], live=False)  # (the camera walks with him: the lockers slide by; near the end he hears them and looks over)
    cam(t, [(0, (x - 6.4, -3.6, 3.0), (x + .35, .2, 4.2), 26), (T, (x - 6.0, -3.9, 3.1), (x + .35, .2, 4.2), 26)], fstop=5)  # (aimed a little ahead of him and wide enough that the sign stays whole)
@shot("v68_saw", 75.88, "corr")
def _(t, T): gang(t, catch=True); tiny(t, reach(t), live=False); push(t, T, (TN[0] - 5.4, TN[1] - 14.6, 8.0), (TN[0] - 4.8, TN[1] - 13.6, 7.6), (TN[0], TN[1] - 1.0, 3.6), 28, fstop=6, whip=(5, 0, 0), tr=3.6)
@shot("v69_first", 77.08, "corr")
def _(t, T): gang(t, three=False, catch=True); r = tiny(t, do(t, dict(head=(-20, 0, 0)), (.0, "tremble"), (.3, "look", dict(a=16, f=7), .5)), [(0, "worried+u"), (.3, "worried")], rot=0); push(t, T, (TN[0] - .3, TN[1] - 6.4, 4.4), (TN[0] - .2, TN[1] - 5.8, 4.3), (TN[0], TN[1], 3.0), 40, fstop=2.8)
@shot("v70_pack", 77.92, "corr")
def _(t, T): gang(t, "grin", three=False, catch=True); tiny(t, reach(t), live=False); push(t, T, (TN[0] - .2, TN[1] - 7.0, 1.4), (TN[0] - .4, TN[1] - 6.4, 1.5), (TN[0] - 1.2, TN[1] - .5, 5.6), 24, fstop=5, tr=3.2)  # low, looking up: the pack sails over him from one big hand to the other
@shot("v71_cry", 78.80, "corr")
def _(t, T):  # trying not to: a wobble, two swallowed sobs, then the tear
    gang(t, three=False); tiny(t, do(t, dict(head=(4, 0, 0)), (.0, "tremble"), (.25, "nod", dict(a=7, f=12), .5), (.6, "pose", dict(head=(12, 0, 0), sq=.04))), [(0, "sad"), (.6, "sad+tear")], 0, live=False); med(t, T, TN[0], TN[1], 0, 6, d=4.4, h=2.9, tz=3.0, lens=40, fstop=2.8, zoom=[(.6, .08)])
@shot("v72_nothing", 79.92, "corr")
def _(t, T): milo(CX + 15.0, -.4, -62, t, do(t, dict(aL=(14, 30, 0), aR=(14, 30, 0), head=(0, 0, 5)), (.2, "shrug", None, .5)), [(0, "neutral"), (.5, "smile")]); med(t, T, CX + 15.0, -.4, -62, -8, d=5.8, lens=35, fstop=2.8)  # past the end of the BE KIND banner (half of it was in the frame)
@shot("v73_hi", 80.88, "corr")
def _(t, T):  # past the back of a big kid: Milo walks up, stops, and waves ("Hi": a little bob on the word)
    k = ez((t - .8) / .3); gang(t, [(0, "sly"), (.95, "neutral")], [(0, "grin"), (1.0, "neutral")], "sly", k, up=1 - .12 * k, three=False); act("big3", TN[0] + 1.6, TN[1] - 4.2, -160 + 60 * k, t, dict(head=(6, 0, 0)), "sly")
    x = MH[0] + 2.8 * (1 - ez(t / .85)); milo(x, MH[1], -62, t, say(do(t, walk(t, 1.7, 22, 14, 2) if t < .8 else {}, (.8, "wave", dict(side="L", f=9))), Q["hi"], 1.2, hand=False), [(0, "smile"), (.8, "happy")], live=t >= .8)
    push(t, T, (TN[0] - 1.2, TN[1] - 8.0, 4.4), (TN[0] - .7, TN[1] - 7.8, 4.4), (MH[0] - .6, MH[1], 4.5), 30, fstop=6, arc=0)  # (no swing here: it carried the big kid's head across Milo)
@shot("v74_looked", 82.32, "corr")
def _(t, T):  # the smirks hold for a beat; then three heads tip up to the number, one after the other; then they flinch (crash zoom, "!")
    rs = bigs(t, lambda i: [(0, "sly"), (.04 + i * .08, "neutral+blink"), (.12 + i * .08, "worried"), (.46 + i * .05, "scared+u")], look=-2, beats=lambda i: ((.12 + i * .08, "pose", dict(head=(-17, 0, 0))), (.46 + i * .05, "flinch", None, .6))); bubble(rs[1], "!", t, .5, side=-1, out=1.0, up=1.35); bubble(rs[2], "!", t, .58, side=1, out=.3, up=1.7)
    push(t, T, front(K3[0], K3[1], 40, 9.6, 6, 3.9), front(K3[0], K3[1], 40, 8.9, 6, 3.9), (K3[0] - .4, K3[1] + .5, 4.75), 35, fstop=5, zoom=[(.44, .1)], hit=[(.44, .05)])
@shot("v75_white", 83.18, "corr")
def _(t, T):  # they go white, one, two, three (a jolt each), and shake at the knees
    rs = bigs(t, lambda i: [(0, "scared+u"), ((.1, .24, .38)[i], "scared")], (.1, .24, .38), -4, beats=lambda i: ((.0, "tremble"), ((.1, .24, .38)[i], "pose", dict(sq=.06, lean=(-9, 0, 0))))); sweat(rs[1], t, .24, -1); sweat(rs[2], t, .38, 1)
    push(t, T, front(K3[0], K3[1], 40, 7.0, -4, 4.7), front(K3[0], K3[1], 40, 6.2, -4, 4.7), (K3[0], K3[1], 4.75), 33, fstop=4, hit=[(.1, .05), (.24, .05), (.38, .05)])  # (wide enough for all three heads)
@shot("v76_back", 83.84, "corr")
def _(t, T):  # very carefully (his arms shake); the little one bounces when he has it
    # side by side, both turned a little to the camera: the pack travels across the gap between them (before, the big kid's arms covered the little one)
    tiny(t, do(t, dict(aL=(60, 0, 0), aR=(60, 0, 0), head=(-14, -8, 0)), (.72, "hop", dict(h=.1, n=2, per=.24))), [(0, "awe"), (.72, "happy")], 45); b1 = act("big1", TN[0] + 4.0, TN[1], -62, t, do(t, dict(aL=(52, -6, 0), aR=(52, -6, 0), lean=(10, 0, 0), head=(-10, 24, 0)), (.0, "tremble")), "scared", live=False); pale(b1); sweat(b1, t, .1)
    k = ez(t / .7); at(use("pack"), (TN[0] + 2.35 - 1.2 * k, TN[1] - .9, 1.9 - .4 * k + .03 * math.sin(t * 34) * (1 - k)), (0, 0, 40), .7); push(t, T, (TN[0] + 2.3, TN[1] - 9.8, 3.6), (TN[0] + 2.1, TN[1] - 9.0, 3.6), (TN[0] + 2.0, TN[1] - .3, 3.3), 26, fstop=5)
@shot("v77_sorry", 85.00, "corr")
def _(t, T):  # one of them bows to Milo on "sorry" ...
    r = act("big3", MH[0] - 4.6, MH[1] + .6, 52, t, do(t, {}, (.4, "bow")), [(0, "scared"), (.4, "sad")], live=False); pale(r); m = milo(MH[0], MH[1], -52, t, do(t, dict(aL=(20, 20, 0), aR=(20, 20, 0)), (.62, "pose", dict(head=(-5, 12, 0), lean=(-5, 0, 0)))), [(0, "neutral"), (.52, "neutral+blink"), (.62, "awe")]); bubble(m, "?", t, .7); tiny(t, do(t, dict(head=(-18, 10, 0)), (.5, "hop", dict(h=.08, n=2, per=.25))), face=[(0, "smile"), (.5, "happy")], pack=True)
    push(t, T, (MH[0] - 1.8, MH[1] - 10.0, 3.9), (MH[0] - 1.7, MH[1] - 9.3, 3.9), (MH[0] - 1.6, MH[1] + .3, 4.2), 26, fstop=5)
@shot("v78_door", 86.20, "corr")
def _(t, T):  # ... and to the door (twice, to be safe)
    r = act("big3", DX + .3, 1.0, 180, t, do(t, {}, (.02, "bow", dict(a=50)), (.5, "nod", dict(a=10, f=12), .3)), "scared", live=False); pale(r); milo(DX + 3.3, -.6, -24, t, do(t, dict(head=(0, -30, 0)), (.5, "nod", dict(a=6))), [(0, "worried"), (.4, "worried+blink"), (.5, "smile")])
    push(t, T, (DX + 2.3, -8.8, 4.0), (DX + 2.1, -8.1, 4.0), (DX + 1.6, 2.0, 4.4), 24, fstop=6)
@shot("v79_up", 87.00, "corr")
def _(t, T):  # the first grader hugs his backpack, notices, and his head goes up ... and way up (on tiptoe, mouth open, stars round his head)
    tiny(t, do(t, dict(head=(10, 0, 0), aL=(40, -10, 0), aR=(40, -10, 0)), (.28, "pose", dict(head=(-9, 0, 0))), (.82, "pose", dict(head=(-30, 0, 0), lean=(-6, 0, 0), sq=-.04, aL=(26, 22, 0), aR=(26, 22, 0)))), [(0, "smile"), (.18, "smile+blink"), (.28, "awe"), (.82, "awe+u"), (1.5, "happy")], 0, pack=False)
    at(use("pack"), (TN[0], TN[1] - .95, 1.25), (0, 0, 0), .62); sparkle((TN[0], TN[1] - .4, 2.62), max(0, t - .9), 5 if t > .9 else 0, 1.5, 1, .8); push(t, T, (TN[0] + .4, TN[1] - 4.6, 5.4), (TN[0] + .3, TN[1] - 4.0, 5.2), (TN[0], TN[1], 2.75), 35, fstop=2.8, zoom=[(.84, .09)])
@shot("v80_best", 88.84, "corr")
def _(t, T):  # "You're the best villain ever": he bounces, arms up, and nods along with every word
    tiny(t, say(do(t, dict(head=(-22, 0, 0)), (.0, "armsup"), (.02, "hop", dict(h=.2, per=.36))), Q["best"], .9, hand=False), "happy", 0, live=False); at(use("pack"), (TN[0] + 1.6, TN[1] - .4, 0), (0, 0, -20), .62); sparkle((TN[0], TN[1] - .4, 2.9), t, 5, 2.0, 1, .8)
    push(t, T, (TN[0] + .5, TN[1] - 5.6, 4.9), (TN[0] + .4, TN[1] - 5.0, 4.7), (TN[0], TN[1], 3.0), 35, fstop=2.8)
@shot("v81_nobody", 90.26, "corr")
def _(t, T):  # it lands: his head comes up slowly, a blink, a small nod
    milo(TN[0] + .1, TN[1] - 3.2, 0, t, do(t, dict(head=(12, 0, 0)), (.25, "pose", dict(head=(3, 0, 0))), (1.15, "nod", dict(a=5, f=7), .6)), [(0, "awe"), (.62, "awe"), (1.1, "smile+tear")])
    push(t, T, front(TN[0] + .1, TN[1] - 3.2, 0, 5.6, 8, 2.9), front(TN[0] + .1, TN[1] - 3.2, 0, 4.9, 6, 3.0), (TN[0] + .1, TN[1] - 3.2, 4.3), 35, fstop=2.8)  # (clear of the ROOM 10 sign: the frame, then his number, cut it in half)
@shot("v82_gotit", 92.20, "corr")
def _(t, T):  # the idea: a hop, "!", a finger in the air
    r = milo(TN[0] + .1, TN[1] - 3.2, 0, t, do(t, dict(head=(-4, 0, 0)), (.3, "hop", dict(h=.14, n=1)), (.6, "point", dict(up=150, inn=0))), [(0, "smile"), (.2, "smile+blink"), (.3, "awe"), (.6, "grin")]); bubble(r, "!", t, .32, side=-1, out=1.1, up=1.3)
    med(t, T, TN[0] + .1, TN[1] - 3.2, 0, -10, d=6.0, inn=1.3, lens=35, fstop=2.8)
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
def _(t, T): pod(t, pose=do(t, dict(aL=(8, 20, 0), aR=(8, 20, 0)), (.5, "hips"), (1.1, "look", dict(a=14, f=2.4))), dz=.7); push(t, T, (3.0, -14.0, 1.6), (2.2, -12.6, 1.9), (0, -3, 6.2), 26, fstop=6, whip=(0, 0, 4))
@shot("v84_mean", 95.20, "hall", "night")
def _(t, T): pod(t, pose=do(t, dict(aL=(8, 20, 0), aR=(8, 20, 0)), (.05, "pose", dict(lean=(10, 0, 0), head=(8, 0, 0))), (.36, "point", dict(up=62, inn=0))), ); push(t, T, (-.6, -10.6, 7.0), (-.4, -9.0, 7.2), (0, -3, 7.9), 35, fstop=4)
@shot("v85_scary", 96.10, "hall", "night")
def _(t, T):  # he looms; two kids cower
    pod(t, pose=do(t, dict(aL=(8, 20, 0), aR=(8, 20, 0), lean=(8, 0, 0)), (.03, "armsup", dict(a=150, out=40))), dz=.6)
    for i, (w, x) in enumerate((("kid2", -1.7), ("curly", 1.9))): act(w, x, -9.6, 180, t, do(t, dict(lean=(-12, 0, 0), aL=(120, 30, 0), aR=(120, 30, 0), head=(-20, 0, 0)), (.0, "tremble"), (.2 + .12 * i, "pose", dict(sq=.1, lean=(-18, 0, 0)))), [(0, "worried"), (.2 + .12 * i, "scared")])
    push(t, T, (.4, -16.4, 2.2), (.3, -15.6, 2.4), (0, -3, 6.6), 24, fstop=6, hit=[(.06, .07)])
@shot("v86_me", 97.04, "hall", "night")
def _(t, T): pod(t, "vmilo", do(t, {}, (.03, "wave", dict(f=9)), (.03, "hop", dict(h=.1, n=2, per=.3))), "smile", ez(t / .35)); [setattr(o.location, "z", 60) for o in X["rday"]]; push(t, T, (1.4, -10.4, 4.6), (1.2, -9.6, 4.8), (0, -3, 6.6), 32, fstop=4)
@shot("v87_carts", 97.90, "town")
def _(t, T):  # the same cart, the same kid, now with a cape
    st = T - .3; u = max(0, t - st); y = -19.6 + 1.8 * ez(t / st); at(use("cart"), (TX - 7.4, y, .1), (4 * math.exp(-u * 9) * math.sin(u * 32) if u else 0, 0, 180))
    r = milo(TX - 7.4, y - 2.35, 180, t, walk(t, 1.9, 20, 0, 2, aL=(62, 4, 0), aR=(62, 4, 0), head=(0, 40, 0)) if t < st else do(t, dict(aL=(62, 4, 0), aR=(62, 4, 0), head=(0, 40, 0)), (st + .02, "nod", dict(a=8))), "grin", live=False, b=False); badge(r, "#1")
    push(t, T, (TX + 1.4, -12.4, 3.0), (TX + .8, -12.8, 3.1), (TX - 7.4, -19.4, 3.9), 24, fstop=5, whip=(0, 5, 0), hit=[(st, .04)])
@shot("v88_top", 99.36, "hall")
def _(t, T):  # at the top: he jumps, confetti; the scary ones look up and sag
    pod(t, "vmilo", do(t, {}, (.08, "cheer", dict(h=.5))), "happy", 1); act("numberone", -3.1, -8.4, 158, t, do(t, dict(head=(-20, 0, 0)), (.4, "slump")), "neutral"); act("brick", 3.2, -8.0, -158, t, do(t, dict(head=(-20, 0, 0)), (.3, "shake", dict(a=12, f=7))), [(0, "neutral"), (.3, "sad")])
    confetti((0, -1.2, 8.6), t - .2, 30, 5, 3.4, 5.0); push(t, T, (.6, -20.4, 8.8), (.5, -19.5, 8.6), (0, -4, 5.0), 26, fstop=6)
@shot("v89_scary2", 100.24, "hall")
def _(t, T):  # the scary ones leave (one looks back); he waves them off, nicely
    pod(t, "vmilo", do(t, {}, (.03, "wave", dict(f=7))), "smile", 1); act("numberone", -3.0, -9.6 - 1.1 * t, 0, t, walk(t, 1.2, 14, 6, 10, head=(24, 0, 0)), "neutral", live=False)
    act("brick", 3.1, -8.8 - 1.1 * t, 0, t, walk(t + .4, 1.2, 14, 6, 10, head=(24, 50 * ez((t - .5) / .3) * (1 - ez((t - 1.1) / .3)), 0)), "sad", live=False); push(t, T, (.5, -26.0, 3.6), (.4, -25.4, 3.8), (0, -7, 5.0), 28, fstop=6)
# ================================================================= home: the cape, the cat, the laugh (101.8 - 106.6)
@shot("v90_home", 101.80, "home")
def _(t, T): x = OX - 5.2 + 5.6 * t; r = milo(x, -4.1, 80, t, run(t, 2.9), "grin", live=False); dust("vmilo", x, -4.1, t, 2.9); speed(r, t, 4); push(t, T, (OX + 4.6, -15.2, 2.8), (OX + 4.2, -14.7, 2.9), (OX - 1.2, -3.4, 4.2), 22, fstop=5, whip=(6, 0, 0))
RM = (BX + 4.9, -3.2)  # where he stands in his room
def noposter(): X["poster"].location.z = 60  # the Captain Bright poster hangs right behind this spot: his number covered half of it, so these shots take it off the wall (it is in v32)
@shot("v91_cape", 102.52, "bed")
def _(t, T):  # the cape goes on with a twist and a hop
    noposter(); milo(RM[0], RM[1], -10, t, do(t, {}, (.3, "pose", dict(aL=(42, 42, 0), aR=(42, 42, 0), head=(-8, 0, 0), yaw=18)), (.42, "hop", dict(h=.2, n=1))), [(0, "determined"), (.38, "grin")]); push(t, T, (RM[0] - 1.0, RM[1] - 8.0, 3.0), (RM[0] - .8, RM[1] - 7.2, 3.1), (RM[0], RM[1], 4.4), 28, fstop=5)
@shot("v92_catcape", 103.28, "bed")
def _(t, T):  # the cat, from behind: HENCHMAN (a wiggle, then chin up); Milo claps
    noposter(); milo(RM[0], RM[1] + 1.4, 0, t, do(t, dict(head=(16, 0, 0)), (.3, "clap")), "happy", b=dict(k=.5, dz=-.25)); kitty(RM[0] - .1, RM[1] - 2.3, 0, 180, s=1.25, do=[(.0, "wiggle"), (.5, "proud")])
    push(t, T, (RM[0] + .2, RM[1] - 7.4, 4.9), (RM[0] + .1, RM[1] - 6.9, 4.7), (RM[0], RM[1] - 1.6, 2.45), 25, fstop=8)
@shot("v93_laugh", 104.34, "bed")
def _(t, T):  # the practice laugh, arms up, shaking with it; the cat joins in
    noposter(); milo(RM[0], RM[1], 0, t, do(t, {}, (.0, "armsup", dict(a=150, out=34)), (.04, "laugh", dict(arms=False))), "shout", live=False); kitty(RM[0] - 1.9, RM[1] - 1.4, 0, -30, s=1.25, do=[(.15, "jump", .45), (.7, "hop", 1)], look=20)
    push(t, T, (RM[0] - 1.6, RM[1] - 8.4, 1.5), (RM[0] - 1.4, RM[1] - 7.8, 1.7), (RM[0] - .4, RM[1], 4.3), 26, fstop=5)
@shot("v94_giggle", 105.32, "bed")
def _(t, T):  # still a giggle ... then a shrug: "we're working on it"
    noposter(); milo(RM[0], RM[1], 0, t, do(t, {}, (.0, "giggle", None, .6), (.66, "shrug", None, .5)), [(0, "happy"), (.62, "smile")]); med(t, T, RM[0], RM[1], 0, -10, d=5.6, lens=35, fstop=2.8, roll=1.4 * math.sin(t * 12) * max(0, 1 - t / .6))
# ================================================================= the first evil thing (106.6 - 114.6)
LQ = [("kid2", LX - 17.2), ("curly", LX - 13.8), ("junie", LX - 10.4)]; LY = 5.3; CUT = LX - 20.2; END_ = LX - 7.0  # the lunch line (its head is at the trays, left), where he cuts in, and its back
def line(t, face="smile", rot=-90, yaw=0, lean=0, beats=lambda i: ()):  # the lunch line
    for i, (w, x) in enumerate(LQ): act(w, x, LY, rot, t, do(t, dict(head=(0, yaw if not callable(yaw) else yaw(x), 0), lean=(lean, 0, 0)), *beats(i)), face, seed=i * 3)
@shot("v95_evil", 106.64, "lunch")
def _(t, T):  # he rubs his hands on the way
    line(t, beats=lambda i: ((.3 + .4 * i, "nod", dict(a=6)),)); y = 2.6 - 2.3 * t; milo(LX + 1.0, y, 14, t, do(t, walk(t, 1.8, 26, 22, 2), (.25, "clap", dict(f=5))), "sly", live=False)
    cam(t, [(0, (LX + 2.2, y - 12.5, 4.6), (LX + 1.0, y, 3.7), 50), (T, (LX + 1.8, y - 12.0, 4.6), (LX + 1.0, y, 3.7), 50)], fstop=4)  # long lens, level: the LUNCH sign stays above the frame (it sat half hidden behind the number)
@shot("v96_cut", 108.48, "lunch")
def _(t, T):  # he steps in at the front (a thud); the line rocks back
    k = ez(t / .45); line(t, [(0, "smile"), (.45, "awe")], lean=-6 * k, beats=lambda i: ((.45 + .06 * i, "flinch", None, .4),)); r = milo(CUT, LY - 3.2 * (1 - k), -90 + 60 * (1 - k), t, do(t, {}, (.47, "hips", None, .22)) if t > .45 else walk(t, 2.2, 22, 14, 2), [(0, "sly"), (.47, "grin"), (.72, "worried")], live=t > .45)
    push(t, T, (LX - 28.4, -3.0, 4.3), (LX - 27.8, -2.4, 4.3), (LX - 17.6, 5.0, 4.2), 28, fstop=6, hit=[(.45, .06)])
@shot("v97_bad", 109.44, "lunch")
def _(t, T):
    line(t, "awe"); r = milo(CUT, LY, -90, t, do(t, dict(head=(8, 0, 0), aL=(20, -10, 0), aR=(20, -10, 0)), (.05, "look", dict(a=28, f=5)), (.35, "pose", dict(head=(22, 0, 0), sq=.03))), [(0, "worried"), (.4, "sad")], b=dict(k=.5)); sweat(r, t, .15, -1)
    med(t, T, CUT + 1.2, LY, -90, 37, d=7.0, h=3.6, tz=4.0, lens=30, inn=.3, fstop=4)  # two heads: his, and the kid he cut in front of
@shot("v98_back", 110.22, "lunch")
def _(t, T):  # all the way to the back (the cape from behind; every head follows him)
    x = CUT + 1.4 + (END_ - CUT - 1.4) * ez(t / (T - .12)) ; u = max(0, min(1, t / (T - .12))); y = LY - ((2.9 * math.sin(math.pi * u) ** .5) if u < .5 else (1.1 + 1.8 * math.sin(math.pi * u) ** .5)); line(t, "awe", yaw=lambda q: max(0, min(75, 40 + (x - q) * 10)))
    milo(x, y, 90, t, walk(t, 2.4, 26, 18, 6, head=(14, 0, 0)), "sad", live=False); push(t, T, (LX - 27.2, -1.6, 4.6), (LX - 26.2, -1.2, 4.6), (LX - 13.5, 5.2, 4.3), 28, tg2=(LX - 12.6, 5.2, 4.3), fstop=6)  # (he stops a step outside the line, so the kids in front do not hide him)
@shot("v99_mind", 111.32, "hall")
def _(t, T): machine(t, T, "MIND GAMES", 1.04, (-.8, -7.6, 4.6), (-.5, -5.4, 5.2), (0, 8.6, 9.4), 26, words=Q["mind"])
@shot("v100_299", 113.10, "lunch")
def _(t, T):  # at the back of the line: 299. A look up, a slow grin, a fist in the air and two small hops
    line(t, "awe", 90, 0); milo(END_, LY, 40, t, do(t, dict(head=(-14, 0, 0)), (.5, "pose", dict(head=(-2, 0, 0), aR=(158, 24, 0))), (.56, "hop", dict(h=.1, n=2, per=.28))), [(0, "worried+u"), (.08, "worried+blink"), (.18, "awe+u"), (.56, "grin")], b=dict(k=.5))
    med(t, T, END_, LY, 40, -20, d=6.0, tz=4.3, lens=35, fstop=5, hit=[(.18, .03)])
# ================================================================= the villain (114.6 - 123)
@shot("v101_done", 114.58, "town")
def _(t, T):  # down the middle of a busy street: the cat trots beside him, people walk by far behind
    y = 21.0 - 3.0 * t; milo(TX, y, 0, t, walk(t, 1.9, 28, 24, 2), "smile", live=False); kitty(TX + 2.3, y + 1.0, 0, 0, s=1.2, do=[(0, "hop", 99)])
    wk("pedA", TX - 6.1, 44 - 2.3 * t, 0, t, 0, "smile"); wk("pedD", TX + 6.3, 38 + 2.0 * t, 180, t, .3, "smile"); wk("pedC", TX + 5.5, 41 + 2.0 * t, 180, t, .6, "happy")
    cam(t, [(0, (TX + .9, y - 8.6, 1.9), (TX + .3, y, 4.2), 28), (T, (TX + .7, y - 8.0, 2.0), (TX + .3, y, 4.2), 28)], fstop=6, whip=(0, 0, 3))
@shot("v102_greatest", 115.88, "town")
def _(t, T):  # low angle, cape in the wind, sky; the cat sits up proud
    X["wind"] = 20 + 7 * math.sin(t * 5.5); milo(TX, 12.0, 0, t, do(t, {}, (.08, "armsup", dict(a=160, out=28)), (.08, "pose", dict(head=(-10, 0, 0)))), [(0, "smile"), (.4, "grin")]); kitty(TX + 1.0, 10.2, 0, 10, s=1.2, do=[(.5, "proud")], look=-15)
    push(t, T, (TX - 1.6, 5.2, .8), (TX - .9, 5.6, .9), (TX + .2, 12.0, 4.6), 24, fstop=6)
@shot("v103_nice", 117.72, "town")
def _(t, T):  # really, really nice about it: lunch for the hero's dog, again (the cat tilts his head at it)
    r = milo(MD[0], MD[1], MR, t, do(t, dict(aL=(56, 8, 0)), (.55, "pose", dict(aL=(46, 30, 0), head=(12, 0, 0), lean=(8, 0, 0))), (.9, "nod", dict(a=6))), "happy"); hold("sandwich", r, "L", (0, 0, .05), s=1.3); dog(t, .18 * abs(math.sin(t * 7)))
    cop(t, "smile", pose=do(t, dict(aL=(34, 4, 0), head=(8, 10, 0)), (.8, "nod", dict(a=7)))); kitty(TX - 4.6, 11.0, 0, 110, s=1.2, do=[(.5, "tilt"), (1.2, "hop", 2)]); push(t, T, (TX + 7.4, 12.8, 2.8), (TX + 6.8, 13.2, 3.0), (TX - 7.0, 14.2, 4.4), 26, fstop=6)
@shot("v104_calls", 119.70, "hall")
def _(t, T):  # the next kid the machine calls a villain gets a welcome kit, from him
    screen("VILLAIN", "red"); [setattr(o.location, "z", 60) for o in X["rday"]]; r = act("june", 0, P[1], -8, t, do(t, dict(head=(4, 0, 0)), (.0, "tremble", None, .9), (.9, "pose", dict(head=(4, 26, 0)))), [(0, "scared"), (1.0, "awe")], z=P[2]); badge(r, "#1000", age=t + .4, slot=1, k=.6); bubble(r, "?", t, 1.05, side=-1)
    m = milo(2.9, 1.6, -28, t, do(t, dict(aL=(58, -4, 0), aR=(58, -4, 0), head=(-6, 0, 0)), (.6, "nod", dict(a=7))), "smile", b=dict(k=.55)); at(use("kit"), (2.9 - .62, 1.6 - 1.2, 1.72), (0, 0, -28))  # (no cat here: the caption needs the bottom of this frame, the kit needs the middle)
    push(t, T, (-1.6, -9.0, 4.4), (-1.3, -8.2, 4.5), (1.6, 3.4, 5.4), 26, fstop=6)
shot("v105_loop", 121.36, "hall")(lambda t, T: hook(t, T, [(0, "smile"), (.62, "grin")], ((.1, "nod", dict(a=7)), (.62, "hips"))))

# ================================================================= CUTS: a second angle inside every shot longer than about 1.2 s, on a word start (the film runs at about 75 cuts a minute; the action is untouched)
subshot("v07b_door", 6.26, dh=-1.4, z=1.25, az=14); subshot("v08b_look", 7.42, az=30, z=1.2); subshot("v09b_said", 8.76, az=-24, dh=-.7, z=1.08)
subshot("v12b_worst", 11.74, z=1.3, az=-14); subshot("v13b_class", 13.18, az=16, z=1.05, dh=-1.2); subshot("v19b_cat", 19.28, az=14, z=1.1); subshot("v23b_book", 23.72, az=24, z=1.0)
subshot("v23c_book", 24.54, az=-24, z=.95); subshot("v27b_welcome", 29.10, az=-24, z=.92); subshot("v27c_welcome", 29.66, az=22, z=.94); subshot("v29b_floats", 31.88, az=-34, z=1.05)
subshot("v32b_mistake", 34.94, az=-30, z=1.1); subshot("v33b_good", 36.46, az=34, z=1.05); subshot("v33c_good", 37.08, az=-20, z=1.25); subshot("v34b_monday", 38.44, az=-20, z=1.25)
subshot("v36b_police", 40.36, z=1.4); subshot("v38b_800", 42.38, first=True, az=-30, z=.82); subshot("v39b_tuesday", 43.72, first=True, az=26, z=.8); subshot("v40b_polite", 44.88, az=20, z=.95)
subshot("v49b_give", 52.80, az=-18, z=1.05); subshot("v51b_bribe", 55.46, z=1.35); subshot("v51c_bribe", 56.06, az=-26, z=1.1); subshot("v54b_bed", 59.30, z=1.5)
subshot("v56b_low", 62.02, z=1.35); subshot("v59b_scoot", 65.04, az=-28, z=1.15); subshot("v62b_nicest", 68.24, az=24, z=1.0); subshot("v64b_alive", 70.92, dh=.9, z=1.3)
subshot("v65b_poster", 72.50, az=12, z=.95); subshot("v67b_hall", 74.92, az=40, z=1.1); subshot("v68b_saw", 76.58, az=26, z=1.1); subshot("v73b_hi", 81.82, z=1.35)
subshot("v76b_back", 84.22, az=-26, z=1.1); subshot("v77b_sorry", 85.56, az=24, z=1.0); subshot("v79b_up", 87.86, az=-30, z=1.05); subshot("v80b_best", 89.46, az=28, z=1.15)
subshot("v81b_nobody", 90.98, az=-28, z=1.1); subshot("v81c_nobody", 91.62); subshot("v83b_number1", 93.84, az=32, z=1.1); subshot("v83c_number1", 94.58, z=1.35)
subshot("v87b_carts", 98.56, az=-22, z=1.25); subshot("v89b_scary2", 100.96, az=22, z=.9); subshot("v94b_giggle", 105.92, az=26, z=1.12); subshot("v95b_evil", 107.42, z=1.35)
subshot("v99b_mind", 112.36, z=1.35); subshot("v101b_done", 115.20, az=-34, z=1.05); subshot("v102b_greatest", 116.84, az=32, z=1.1); subshot("v103b_nice", 118.32, az=-20, z=1.15)
subshot("v103c_nice", 119.00, az=18, z=1.0); subshot("v104b_calls", 120.48, az=24, z=1.0); subshot("v105b_loop", 121.98, first=True, az=26, z=.88)
# the pace pass (about 100 cuts a minute): one more angle inside every shot that ran longer than about 0.9 s, on a word start or just after a number lands. Calm beats (the first grader, "nobody had ever told me", the giggle) keep their length
pacecut("v02b_machine", 2.06, az=-20, z=1.15); pacecut("v13c_class", 13.62, z=.95, dh=-1.2); pacecut("v15b_glue", 15.64, az=18, z=1.2); pacecut("v17b_dad", 17.50, az=14, z=1.0); pacecut("v19c_cat", 19.76, z=.92, az=8)
pacecut("v20b_hench", 20.70, az=20, z=1.15); pacecut("v21b_kit", 21.84, az=-22, z=1.08); pacecut("v24b_try", 25.68, az=20, z=1.1); pacecut("v25b_giggle", 26.62, az=-18, z=1.12); pacecut("v26b_card", 27.76, az=18, z=1.1)
pacecut("v27d_welcome", 28.62, az=16, z=1.1); pacecut("v28b_worst", 30.82, az=-20, z=1.15); pacecut("v30b_every", 33.22, az=-14, z=1.0)
pacecut("v42b_500", 46.84, az=-20, z=1.12); pacecut("v43b_wed", 47.88, az=24, z=1.05); pacecut("v44b_all", 48.98, az=-24, z=1.05); pacecut("v48b_thu", 51.94, az=22, z=1.08); pacecut("v50b_herodog", 54.12, az=-22, z=1.1)
pacecut("v52b_350", 57.10, az=20, z=1.12); pacecut("v52c_350", 57.52, az=-16, z=1.0); pacecut("v55b_nothing", 60.40, az=-20, z=1.1); pacecut("v56c_low", 61.46, az=22, z=1.05); pacecut("v57b_300", 63.10, az=-18, z=1.12); pacecut("v58b_lunch", 64.00, az=20, z=1.1)
pacecut("v61b_A", 66.90, az=-20, z=1.1); pacecut("v63b_danger", 69.60, az=14, z=1.0); pacecut("v65c_poster", 71.88, az=-14, z=1.05); pacecut("v67c_hall", 75.40, az=-24, z=1.05); pacecut("v70b_pack", 78.30, az=-22, z=1.05)
pacecut("v72b_nothing", 80.28, az=20, z=1.1); pacecut("v73c_hi", 81.30, z=1.12); pacecut("v82b_gotit", 92.64, az=22, z=1.03); pacecut("v84b_mean", 95.56, az=-16, z=.9); pacecut("v85b_scary", 96.48, az=22, z=1.08)
pacecut("v86b_me", 97.40, az=-20, z=1.12); pacecut("v88b_top", 99.78, az=20, z=1.08); pacecut("v92b_catcape", 103.78, az=-20, z=1.1); pacecut("v93b_laugh", 104.74, az=22, z=1.1); pacecut("v95c_evil", 107.86, az=-20, z=1.1)
pacecut("v96b_cut", 109.06, az=22, z=1.05); pacecut("v98b_back", 110.60, az=-24, z=1.05); pacecut("v99c_mind", 111.78, az=20, z=1.05); pacecut("v100b_299", 113.62, az=-20, z=1.12); pacecut("v100c_299", 114.14, az=18, z=1.0)
pacecut("v102c_greatest", 116.26, az=-22, z=1.08); pacecut("v102d_greatest", 117.28, z=1.2); pacecut("v104c_calls", 120.84, z=1.15)
