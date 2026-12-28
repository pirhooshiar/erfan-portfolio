# Ranked Villain, the hero story, Part 2: the shots, on the clock of the voice (135.42 s). t = seconds into the shot, T = its length. Loaded by hero2.py.
# The flashbacks (10.70 - 28.62 and three memories) are the real scenes of Part 1: hero1_shots.py is read first, its shots are kept in OLD, and old() puts one on the new clock.
exec(compile(open(PART1).read(), PART1, "exec"), globals()); OLD = {s["name"]: s for s in SHOTS}; SHOTS.clear(); CUTS.clear()
TK = lambda *e: tuple(f"{q}~{i}" for q in e for i in range(4))
FACES["bmilo"] = MF + TK("determined", "sad", "neutral", "grin"); FACES["dustin"] = FACES["dustin"] + TK("smile", "grin", "sly"); FACES["tiny"] = KID + TK("smile"); FACES["vmom"] = FACES["vmom"] + ("scared", "sad", "sad+tear"); FACES["vdad"] = FACES["vdad"] + ("scared",)
for w_ in ("kid2", "curly", "junie", "finn", "june", "ben", "pedA", "pedB", "pedC", "pedD", "cop1", "cop2"): FACES[w_] = KID + ("sad", "sly")
HELP.update(folk=("kid2", "curly", "june", "finn", "pedA", "pedC"), scream=("kid2", "curly", "june", "finn", "pedA", "pedC"), mi=("bmilo",), onroof=("bmilo",), dd=("dustin",), glass_=("bmilo",), small=("bmilo",), wr=("bmilo",))
class Old_:  # a Part 1 shot, `d` seconds in; it keeps its code object, so the runner still finds its cast
    def __init__(s, f, d): s.f, s.d, s.__code__ = f, d, f.__code__
    def __call__(s, t, T): return s.f(t + s.d, T + s.d)
def old(name, t0, new, d=0.0): o = OLD[name]; SHOTS.append(dict(name=new, t0=t0, set=o["set"], mood=o["mood"], f=Old_(o["f"], d)))
def talk(e):  # the mouth follows the narration, word by word
    a = X["abs"]; i = next((k for k, (s, q) in enumerate(WT) if s - .03 <= a < q + .05), None); return f"{e}~{(2, 1, 3, 1)[(i + int((a - WT[i][0]) / .14)) % 4]}" if i is not None else f"{e}~0"
def tw(a, b): return tuple(s for s, _ in WT if a - .02 <= s <= b)
def EACH(a):  # the city lights round the school lawn, in the scenes of the robot's night
    if 15.34 <= a < 16.68 or 20.06 <= a < 24.80: nightcity()
VT = lambda: X["abs"] if X["abs"] < 60 else X["abs"] - 109.5
def mi(x, y, rot, t, pose=None, face="determined", b=None, lv=5, cloak=False, **k): return vm(x, y, rot, t, pose, face, b=dict(dict(k=.66), **b) if b else (b if b is False else dict(k=.66)), lv=lv, cloak=cloak, **k)
def dd(x, y, rot, t, pose=None, face="smile", b=None, lv=1.4, **k): return du(x, y, rot, t, pose, face, b=dict(dict(k=.66), **b) if b else (b if b is False else dict(k=.66)), lv=lv, **k)
SPOTS = (("kid2", -4.6, 0), ("curly", -2.2, 1.7), ("june", 2.3, 1.5), ("finn", 4.7, -.2), ("pedA", -6.6, 2.6), ("pedC", 6.8, 2.4))
def folk(t, x, y, rot, face, *beats, dt=.06, skip=(), sp=1.0, head=0, **k): return [act(w, x + dx * sp, y + dy, rot + (0 if abs(rot) > 90 else -dx * 2), t, do(t, dict(head=(head, 0, 0)), *[(b[0] + dt * i,) + b[1:] for b in beats]), face, seed=i * 2, pw=dict(level=0) if w not in ("pedA", "pedC") else None, **k) for i, (w, dx, dy) in enumerate(SPOTS) if w not in skip]
def scream(t, x, y, away=1, s0=.0, sp=1.0):  # they see him, they jump, they run
    for i, (w, dx, dy) in enumerate(SPOTS):
        s = s0 + .05 * i; u = t - s - .3; kw = dict(pw=dict(level=0)) if w not in ("pedA", "pedC") else {}; d = 1 if dx > 0 else -1
        if u < 0: act(w, x + dx * sp, y + dy, -dx * 3, t, do(t, {}, (s, "flinch", dict(up=150, out=20))), "scared" if t < s else "shout", seed=i, **kw)
        else: act(w, x + dx * sp + d * 6.2 * u, y + dy + 1.0 * u, 72 * d, t, run(t + i * .2, 3.0, aL=(150, 24, 0), aR=(150, 24, 0)), "shout", live=False, seed=i, **kw)
# ================================================================= the red sky (0 - 10.70)
RZ = 7.0; RY_ = -6.0; HG = dict(aL=(8, 14, 0), aR=(8, 14, 0))
def onroof(t, rot=4, pose=None, face="determined", y=RY_, **k): roof(VX, RY_ - 1.0, RZ); X["wind"] = 24 + 8 * math.sin(X["abs"] * 4); return mi(VX, y, rot, t, dict(HG, **(pose or {})) if not callable(pose) else pose(), face, z=RZ, **k)
@shot("a01_red", 0.0, "vision")
def _(t, T):  # frame one: his face, the red sky, a hundred giants behind him
    march(VT(), y0=-26); X["key"] = 1.5; onroof(t, 4, do(t, HG, (.7, "pose", dict(head=(-5, 0, 0)))), talk("determined"), b=False, lv=4); push(t, T, (VX + .5, RY_ - 7.6, RZ + 4.5), (VX + .4, RY_ - 6.9, RZ + 4.5), (VX, RY_, RZ + 5.0), 27, fstop=9, hit=[(.6, .1)])
@shot("a02_coming", 1.48, "vision")
def _(t, T): march(VT(), y0=-20); [puff((VX + x, 54 - 3.2 * VT(), 1), (t * 1.25 + i * .3) % .8, 7) for i, x in enumerate((-33, -7, 19))]; push(t, T, (VX + 4.6, 4, 3.0), (VX + 4.2, 5.2, 3.2), (VX - 4, 56, 13), 23, fstop=11, hit=[(.3, .08), (1.1, .08)])
@shot("a03_glass", 3.64, "vision")
def _(t, T): march(VT(), y0=-24); onroof(t, 180, b=False, lv=6, cloak=True); push(t, T, (VX + 1.2, RY_ - 15, RZ + 6.2), (VX + 1.0, RY_ - 13.8, RZ + 6.0), (VX, 30, RZ + 5.6), 24, fstop=11)
@shot("a04_hiding", 4.84, "vision")
def _(t, T):  # the street: everybody ducks
    march(VT(), y0=-24); folk(t, VX, -14, 4, "scared", (.0, "tremble"), (.35, "cower"), sp=.72); act("vmom", VX - .1, -11.0, 0, t, do(t, {}, (.2, "flinch"), (.7, "cower")), "scared"); push(t, T, (VX + 1.0, -28.4, 4.4), (VX + .8, -27.4, 4.4), (VX, -10, 4.6), 26, fstop=9)
@shot("a05_from", 6.34, "vision")
def _(t, T):  # ... but they are looking up at the roof
    folk(t, VX, -14, 0, "scared", (.05, "flinch", dict(up=40, out=16)), (.5, "tremble"), sp=.62, head=-26); act("vmom", VX, -11.2, 0, t, do(t, dict(head=(-24, 0, 0))), "scared"); push(t, T, (VX + 1.2, -26.0, 11.0), (VX + 1.0, -25.4, 10.8), (VX, -13, 3.6), 27, fstop=9)
@shot("a06_me", 7.24, "vision")
def _(t, T): march(VT(), y0=-30); X["key"] = 1.4; onroof(t, 0, do(t, dict(HG, head=(14, 0, 0)), (.05, "pose", dict(head=(-2, 0, 0)))), "determined", b=False, lv=5); push(t, T, (VX + .2, RY_ - 5.6, RZ + 3.6), (VX + .1, RY_ - 5.1, RZ + 3.6), (VX, RY_, RZ + 4.6), 31, fstop=5)
@shot("a07_before", 7.84, "vision")
def _(t, T):  # he tells it to us
    march(VT(), y0=-30); X["key"] = 1.35; onroof(t, 10, say(do(t, HG, (1.0, "pose", dict(aL=(40, 24, 0), aR=(40, 24, 0)))), tw(7.84, 9.6)), talk("determined"), b=False, lv=4); push(t, T, (VX + 1.9, RY_ - 9.4, RZ + 4.7), (VX + 1.7, RY_ - 8.6, RZ + 4.7), (VX, RY_, RZ + 4.5), 30, fstop=7)
@shot("a08_milo", 9.86, "vision")
def _(t, T): march(VT(), y0=-32); X["key"] = 1.4; onroof(t, 2, do(t, HG, (.3, "nod", dict(a=6))), talk("determined"), b=dict(k=.62, age=t - .36) if t > .36 else False, lv=5); push(t, T, (VX + .3, RY_ - 9.6, RZ + 4.9), (VX + .3, RY_ - 9.0, RZ + 4.9), (VX, RY_, RZ + 5.2), 29, fstop=6, hit=[(.36, .08)])
# ================================================================= what happened in Part 1 (10.70 - 28.62)
old("a00_hero", 10.70, "b01_hero", .1); old("a01_one", 11.80, "b02_one"); old("c06_door", 12.90, "b03_door"); old("f02_helps", 14.16, "b04_dustin"); old("i01_night", 15.34, "b05_robot"); old("b05_9000", 16.68, "b06_rank"); old("b07_laugh", 18.26, "b07_laugh"); old("b08_evenme", 19.36, "b08_evenme")
old("j03_jump", 20.06, "b09_skye"); old("k02_dark", 21.10, "b10_dark"); old("l04_all", 22.06, "b11_all"); old("p04_back", 24.80, "b12_hand"); old("p05_make", 25.96, "b13_make"); old("q03_villain", 26.90, "b14_villain", .55)
NN = "nightx"; MOOD["nightx"] = dict(MOOD["hnight"], hor="#8a6cf0", top="#2a2a90", rim=("#c07aff", 1.4))
@shot("c00_ninety", 27.54, "cal")
def _(t, T): calendar(t, 90, 91); push(t, T, (KX2 + .8, -13.5, 7.4), (KX2 + .6, -12.7, 7.4), (KX2, 5, 7.6), 23, fstop=9, hit=[(.36, .06)])
@shot("c01_warning", 28.62, "hall", "hall_n")
def _(t, T): X["rimk"] = 1.4; wr(t, T, "EVERYONE YOU/ SAVE WILL BE/ AFRAID OF YOU", "red", (1.16, 1.60, 1.78, 2.06, 2.18, 2.32, 2.62, 2.74), -1.0, 6.0)
def small(t, y=-3.0, face=None, pose=None, lv=4): mi(0, y, 180, t, pose or dict(head=(-18, 0, 0), aL=(6, 10, 0), aR=(6, 10, 0)), "neutral", b=False, lv=lv)
@shot("c02_rest", 31.60, "hall", "hall_n")
def _(t, T): nob(); X["mood2"] = ("vision", .3); X["key"] = 1.3; mi(0, -4, 0, t, do(t, dict(head=(-8, 0, 0)), (.25, "pose", dict(head=(6, 10, 0)))), "worried", b=False, lv=3); med(t, T, 0, -4, 0, 5, d=6.4, inn=.6, tz=4.4, lens=35, fstop=3)
# ================================================================= day one: they scream (32.68 - 46.44)
@shot("d01_dayone", 32.68, "town")
def _(t, T):  # he walks down his old street, black cape and all; everybody freezes
    y = 13 - 2.0 * t; mi(TX, y, 0, t, walk(t, 1.6, 22, 10, 3), "smile", lv=3, live=False); [act(w, TX + sx * 4.9, y0, sx * -70, t, do(t, {}, (.3 + .1 * i, "flinch", dict(up=30, out=10)), (.9, "tremble")), [(0, "neutral"), (.35 + .1 * i, "scared")]) for i, (w, sx, y0) in enumerate((("pedA", -1, 12), ("pedC", 1, 13), ("pedB", -1, 7.5), ("curly", 1, 8)))]
    push(t, T, (TX + 1.0, -6.2, 3.4), (TX + .8, -5.6, 3.4), (TX, 11, 4.9), 28, fstop=6)
def busup(t, h, face, **k):  # the bus on one hand, just like before
    u = max(0, t - h); z = 5.05 + 7 * (1 - min(1, t / h)) + .1 * math.sin(u * 20) * math.exp(-u * 5); at(use("bus"), (TX - 1.15, 11.2, z), (0, 4 * math.exp(-u * 4) * math.sin(u * 14), 70), .92); r = mi(TX, 10.5, 0, t, do(t, dict(aR=(178, 0, 0), aL=(-10, 36, 0), sq=.12 * math.exp(-u * 7) if u else 0)), face, b=False, **k); return u
@shot("d02_bus", 34.38, "town")
def _(t, T):
    h = .42; busup(t, h, [(0, "determined"), (h, "shout"), (1.1, "smile")], lv=4); [puff((TX + s, 9.8, .3), t - h, 2.2) for s in (-1.8, 0, 1.8)]; burst((TX - .6, 9.4, 5.6), t - h, 10, 3, 1.5, False); [act(w, TX + x, y, r_, t, do(t, dict(head=(-14, 0, 0)), (.1, "cower", None, .5)), "scared") for w, x, y, r_ in (("pedA", -5, 9, 60), ("curly", 4.8, 8.6, -60), ("pedC", 6.2, 12, -60))]
    push(t, T, (TX + 1.0, -5.6, 2.4), (TX + .8, -4.8, 2.6), (TX, 10.8, 5.7), 24, fstop=8, hit=[(h, .1)])
old("e02_catch", 36.32, "d03_clap", .9)
@shot("d04_scream", 37.04, "town")
def _(t, T):  # this time, they scream
    X["mood2"] = ("dusk", .35); busup(t + 2, .4, [(0, "smile"), (.45, "worried"), (.75, "sad")], lv=4); scream(t, TX, 7.6, s0=.3, sp=.86); push(t, T, (TX + 1.0, -8.4, 3.0), (TX + .8, -7.6, 3.2), (TX, 9.6, 5.2), 24, fstop=8, hit=[(.36, .06)])
def power(t, T, x, y, rot, face, s=.3, lv0=3, lv1=8, **k):  # the smoke jumps up round him
    g = ez((t - s) / .3); X["wind"] = 26 * g; X["rimk"] = 1.3 + .6 * g; X["mood2"] = ("vision", .35 * g); r = mi(x, y, rot, t, do(t, dict(aL=(14, 10, 0), aR=(14, 10, 0), head=(10, 0, 0)), (s, "pose", dict(aL=(26, 38, 0), aR=(26, 38, 0), head=(-4, 0, 0)))), face, b=False, lv=lv0 + (lv1 - lv0) * g, pop=t - s if t > s else 9.0, cloak=True, **k); burst((x, y - .4, 1.4), t - s, 9, 3.4, 1.3, False); med(t, T, x, y, rot, 5, d=8.6, inn=.8, h=3.9, tz=4.4, lens=31, fstop=5, hit=[(s, .1)]); return r
@shot("d05_stronger", 38.22, "town")
def _(t, T): power(t, T, TX, 9, 0, [(0, "sad"), (.34, "awe")])
@shot("d06_car", 39.14, "town")
def _(t, T):  # a car with nobody in it rolls at Curly: one palm
    s = .5; cy = 24 - 13.4 * min(1, t / s) ** 1.3; at(X["mover"], (TX, cy, 0), (3 * math.exp(-max(0, t - s) * 6) if t > s else 0, 0, 0)); mi(TX, 7.0, 180, t, do(t, dict(lean=(4, 0, 0)), (s - .2, "pose", dict(aR=(92, 0, 0), aL=(10, 24, 0), lean=(9, 0, 0)))), "determined", lv=5, b=False); act("curly", TX + 2.0, 3.8, 24, t, do(t, {}, (.0, "cower")), "scared", pw=dict(level=0)); burst((TX, 8.2, 2.6), t - s, 9, 2.4, 1.2, False); [puff((TX + q, 8.4, .3), t - s, 1.8) for q in (-1.4, 1.4)]
    push(t, T, (TX + 5.2, -4.6, 4.2), (TX + 4.8, -4.0, 4.2), (TX + .3, 8, 3.6), 27, fstop=8, hit=[(s, .12)])
@shot("d07_again", 40.24, "town")
def _(t, T): X["mood2"] = ("dusk", .45); at(X["mover"], (TX, 10.6, 0), (0, 0, 0)); mi(TX, 6.4, 0, t, do(t, {}, (.1, "slump")), "sad", lv=5, b=False); scream(t, TX, 3.4, s0=.05, sp=.9); push(t, T, (TX - 1.0, -10.6, 3.4), (TX - .8, -10.0, 3.4), (TX, 5, 4.2), 25, fstop=8, hit=[(.1, .06)])
@shot("d08_more", 41.00, "town")
def _(t, T): power(t, T, TX, 9, -8, "determined", s=.04, lv0=6, lv1=10)
@shot("e01_tiny", 41.56, "town")
def _(t, T):  # everybody hides behind the bench ... one does not
    folk(t, TX, 13.5, 0, "scared", (.0, "cower"), sp=.8, skip=("june",)); act("tiny", TX, 7.0, 0, t, do(t, dict(head=(-8, 0, 0)), (.5, "look", dict(a=16, f=4), .7)), [(0, "neutral"), (.7, "smile")], b=None) if False else act("tiny", TX, 7.0, 0, t, do(t, dict(head=(-8, 0, 0)), (.5, "look", dict(a=16, f=4), .7)), [(0, "neutral"), (.7, "smile")]); push(t, T, (TX + .6, -4.6, 3.0), (TX + .5, -3.8, 3.0), (TX, 8, 3.2), 29, fstop=5)
@shot("e02_lookup", 42.98, "town")
def _(t, T):  # the smallest kid, the biggest villain
    mi(TX + 1.6, 9.4, -52, t, do(t, dict(head=(16, 0, 0)), (.4, "pose", dict(head=(22, 0, 0)))), "worried", lv=6, b=False); act("tiny", TX - 2.4, 6.6, 58 + 60, t, dict(head=(-24, 0, 0)), "smile"); push(t, T, (TX - 6.0, -1.8, 3.0), (TX - 5.6, -1.4, 3.0), (TX - .2, 8.4, 3.8), 29, fstop=8)
@shot("e03_thanks", 43.98, "town")
def _(t, T): act("tiny", TX, 7.0, 0, t, say(dict(head=(-12, 0, 0)), tw(44.0, 44.5), hand=False), talk("smile")); push(t, T, (TX + .4, 1.0, 3.7), (TX + .3, 1.5, 3.7), (TX, 7, 2.85), 32, fstop=3)
@shot("e04_out", 44.66, "town")
def _(t, T):  # his power goes out like a candle: one puff
    s = .62; k = 1 - ez((t - s) / .16); X["mood2"] = ("day", 1 - k); mi(TX, 9, 0, t, do(t, dict(aL=(20, 24, 0), aR=(20, 24, 0)), (s, "flinch", dict(up=34, out=16), .35), (s + .5, "pose", dict(aL=(60, -4, 0), aR=(60, -4, 0), head=(16, 0, 0)))), [(0, "worried"), (s, "awe"), (s + .55, "worried+d")], lv=max(.001, 6 * k), cloak=k > .5, b=False); [puff((TX + q, 8.6, 2 + 2.2 * i), t - s, 2.6) for i, q in enumerate((-1.2, 1.1, -.6))]; med(t, T, TX, 9, 0, -4, d=9.2, h=4.0, tz=4.1, lens=31, fstop=5)
@shot("e05_gotit", 46.44, "town")
def _(t, T): mi(TX, 9, 0, t, do(t, dict(head=(12, 0, 0)), (.3, "pose", dict(head=(-3, 0, 0)))), [(0, "worried+d"), (.34, "awe")], lv=.001, b=False); med(t, T, TX, 9, 0, 5, d=5.8, inn=.7, tz=4.35, lens=35, fstop=3)
old("c04_best", 47.26, "e06_love")
@shot("e07_fear", 48.84, "hall")
def _(t, T):  # the same hall, the same place, no light: they cower
    X["mood2"] = ("vision", .8); X["rimk"] = 1.7; screen("VILLAIN", "red"); X["wind"] = 24; vm(0, P[1], 0, t, dict(aL=(24, 40, 0), aR=(24, 40, 0), head=(-4, 0, 0)), "determined", z=P[2], b=False, lv=9, cloak=True); crowd(t, "scared", (.0, "cower"), y=-6, rot=0); push(t, T, (.8, -23, 8.2), (.7, -21.6, 7.8), (0, 2, 5.6), 25, fstop=7)
@shot("e08_cant", 50.32, "vision")
def _(t, T):  # with no power, in front of a hundred of them
    march(t + 4, y0=-30); mi(VX, -2, 180, t, do(t, dict(HG, head=(-10, 0, 0)), (.5, "flinch", dict(up=40, out=14, back_=.6))), "scared", lv=.001, b=False); push(t, T, (VX + 1.4, -13.6, 2.2), (VX + 1.2, -12.8, 2.3), (VX, 24, 8.6), 24, fstop=11, hit=[(.5, .07)])
old("p01_mom", 51.72, "e09_loves")
@shot("e10_half", 52.66, "inhome")
def _(t, T):  # his own half of the heart, in his black hand
    r = mi(IX - 3, -1, 0, t, do(t, dict(aR=(92, -30, 0), head=(14, 8, 0))), [(0, "sad"), (.35, "sad+tear")], b=False, lv=2); h = r.hand("R"); heart((h.x + .1, h.y - .35, h.z + .5), .1, 0, 1.5, l=False); med(t, T, IX - 3, -1, 0, -4, d=7.6, h=4.4, tz=4.4, lens=32, fstop=4)
# ================================================================= eighty days left: the clock tower (53.44 - 63.18)
@shot("f00_eighty", 53.44, "cal")
def _(t, T): calendar(t, 80, 81); push(t, T, (KX2 - .8, -13.5, 7.4), (KX2 - .6, -12.7, 7.4), (KX2, 5, 7.6), 23, fstop=9, hit=[(.36, .06)])
TWY = 37.0
@shot("f01_tower", 54.42, "town")
def _(t, T):  # it leans over the street
    k = ez((t - .3) / 1.1); tower(TX, TWY, 9 * k + .5 * math.sin(t * 24) * k, side=1.2 * math.sin(t * 9) * k); [puff((TX + q, TWY - 3.6, 1), (t * 1.6 + .2 * i) % .8, 4) for i, q in enumerate((-3, 3))]; [act(w, TX + dx, 15 + dy, 180, t, do(t, dict(head=(-20, 0, 0)), (.35 + .08 * i, "flinch", dict(up=120, out=24))), "scared") for i, (w, dx, dy) in enumerate((("kid2", -3.6, 0), ("pedC", 0, 1.6), ("finn", 3.6, .2)))]
    push(t, T, (TX + 1.4, -1.4, 2.6), (TX + 1.2, -.4, 2.7), (TX, 36, 14.4), 22, fstop=11, hit=[(.35, .08)])
@shot("f02_empty", 55.80, "town")
def _(t, T): tower(TX, TWY, 8.5 + .5 * math.sin(t * 24)); push(t, T, (TX + 2.6, 21, 3.4), (TX + 2.3, 21.8, 3.5), (TX, 33.4, 5.0), 30, fstop=8)
@shot("f03_lookme", 56.46, "town")
def _(t, T):  # every face turns to him, with hope
    tower(TX, TWY, 12 + 2 * t); folk(t, TX, 11, 0, [(0, "scared"), (.36, "happy")], (.0, "hop", dict(h=.12, n=1)), (.34, "armsup", dict(a=70, out=10)), sp=.8, head=-10); push(t, T, (TX + .6, -4.4, 7.0), (TX + .5, -3.6, 6.8), (TX, 15, 6.4), 25, fstop=9)
@shot("f04_waiting", 57.48, "town")
def _(t, T):  # his hand starts to come up
    tower(TX, TWY, 15 + 7 * t); folk(t, TX, 14.5, 0, "happy", (.0, "cheer", dict(h=.3, n=9)), sp=1.0); mi(TX, 4.2, 0, t, do(t, dict(aR=(8, 8, 0), aL=(8, 8, 0)), (.25, "pose", dict(aR=(84, 6, 0), head=(-8, 0, 0)), 1.1)), [(0, "neutral"), (.3, "worried"), (.95, "neutral")], lv=3, b=False); push(t, T, (TX + 1.6, -9.0, 3.6), (TX + 1.4, -8.2, 3.6), (TX, 8, 6.4), 25, fstop=9)
@shot("f05_pockets", 58.70, "town")
def _(t, T):  # and he puts his hands in his pockets
    s = .3; tower(TX, TWY, 24 + 15 * t); folk(t, TX, 14.5, 0, [(0, "happy"), (.75, "scared")], (.7, "flinch", dict(up=90, out=20), .9), sp=1.0); mi(TX, 4.2, 0, t, do(t, dict(aR=(60, 6, 0), aL=(8, 8, 0)), (s, "pose", dict(aR=(16, -7, -10), aL=(16, -7, 10), lean=(-3, 0, 0), head=(5, 0, 0)))), [(0, "neutral"), (.8, "determined")], lv=5, b=False); push(t, T, (TX - .9, -6.8, 4.0), (TX - .7, -6.1, 4.0), (TX, 5, 4.7), 27, fstop=8)
@shot("f06_boom", 60.12, "town")
def _(t, T):  # BOOM, behind him; he does not even turn round
    a = min(88, 45 + 43 * min(1, t / .1)); tower(TX, TWY, a, z=.25 * math.exp(-max(0, t - .1) * 6) * abs(math.sin((t - .1) * 22)) if t > .1 else 0); [puff((TX + q * 2.2, 8.4 + (abs(q) % 2) * 2, .8 + .6 * abs(q)), t - .1 - .02 * abs(q), 8) for q in range(-3, 4)]; [puff((TX + q * 3, 14, 3), t - .3, 9) for q in (-1, 0, 1)]; X["wind"] = 40 * math.exp(-max(0, t - .1) * 2.2); mi(TX, 1.6, 0, t, dict(aR=(16, -7, -10), aL=(16, -7, 10), lean=(-3, 0, 0), head=(8, 0, 0)), "determined", lv=8, b=False, cloak=True); push(t, T, (TX + .9, -11.8, 3.6), (TX + .8, -11.2, 3.6), (TX, 5, 5.0), 25, fstop=9, hit=[(.1, .28)])
@shot("f07_nobody", 61.00, "town")
def _(t, T):  # everybody is fine
    tower(TX, TWY, 88); folk(t, TX, 2.4, 0, "worried", (.0, "look", dict(a=26, f=5), .6), sp=.86); [puff((TX + q, 5, 1), t % .45, 2.6) for q in (-5, 5)]; push(t, T, (TX - .8, -13.2, 4.6), (TX - .6, -12.6, 4.6), (TX, 5, 4.6), 26, fstop=8)
@shot("f08_again", 61.66, "town")
def _(t, T):  # one after another they turn their backs on him
    X["mood2"] = ("dusk", .6); mi(TX, 3.0, 0, t, do(t, dict(aR=(16, -7, -10), aL=(16, -7, 10)), (.7, "pose", dict(head=(14, 0, 0)))), [(0, "determined"), (.8, "sad")], lv=4, b=False)
    for i, (w, dx, dy) in enumerate(SPOTS): u = max(0, t - .1 - .08 * i); act(w, TX + dx * .8, 8.4 + dy + 3.0 * u, 180 * ez(u / .3), t, walk(t + i * .2, 1.7, 22, 12, 2, head=(10, 0, 0)) if u > .2 else {}, "sad", live=False, seed=i, pw=dict(level=0) if w not in ("pedA", "pedC") else None)
    push(t, T, (TX + .7, -9.8, 4.4), (TX + .6, -9.0, 4.4), (TX, 6, 4.8), 27, fstop=8)
# ================================================================= seventy days left (63.18 - 78.48)
@shot("g00_seventy", 63.18, "cal")
def _(t, T): calendar(t, 70, 71); push(t, T, (KX2 + .8, -13.5, 7.4), (KX2 + .6, -12.7, 7.4), (KX2, 5, 7.6), 23, fstop=9, hit=[(.36, .06)])
@shot("g01_easy", 64.10, "town", NN)
def _(t, T): lamps(TX, 0); mi(TX, 6, 0, t, do(t, dict(aL=(8, 10, 0), aR=(8, 10, 0)), (.1, "pose", dict(head=(-3, 0, 6)))), [(0, "neutral"), (.2, "sly")], lv=6, b=False); med(t, T, TX, 6, 0, 5, d=7.2, h=4.3, tz=4.5, lens=32, fstop=5)
@shot("g02_lamps", 64.90, "town", NN)
def _(t, T):  # he lifts one hand; pair after pair the street lamps go out and fly into it
    r = mi(TX, 3.4, 0, t, do(t, dict(aL=(8, 14, 0)), (.05, "pose", dict(aR=(150, 24, 0), head=(-6, 0, 0)))), [(0, "sly"), (.5, "grin")], lv=6, b=False); h = r.hand("R"); lamps(TX, 0, t - .3, .12, (h.x, h.y, h.z + .4)); ball((h.x, h.y - .1, h.z + .4), .25 + .5 * ez((t - .6) / .8)); X["key"] = 1.1; X["amb_"] = 1; push(t, T, (TX + 1.6, -12.8, 4.4), (TX + 1.4, -12.0, 4.5), (TX, 14, 6.6), 25, fstop=9)
LK = DX + 4.5
@shot("g03_heroes", 66.42, "corr", NN)
def _(t, T):  # the heroes of the school, one by one: their power flies to him
    r = mi(LK - 4.6, 0, 70, t, do(t, dict(aL=(10, 14, 0)), (.0, "pose", dict(aL=(88, 6, 0)))), "sly", lv=7, b=False); h = r.hand("L")
    for i, (w, x) in enumerate((("kid2", 0), ("june", 2.9), ("curly", 5.6))):
        s = .3 + .44 * i; u = t - s; act(w, LK + x, .4 + (i % 2) * .8, -40, t, do(t, {}, (max(0, s - .1), "flinch", dict(up=50, out=20), .3), (s + .3, "slump")), [(0, "scared"), (s, "shout"), (s + .32, "sad")], pw=dict(level=1 - ez(u / .2)))
        if 0 < u < .4: ball(V((LK + x, -.6, 4)).lerp(V((h.x, h.y - .4, h.z)), ez(u / .4)), .6 * (1 - .4 * u))
    push(t, T, (LK + .4, -14.8, 4.6), (LK + .4, -14.0, 4.6), (LK + .3, 1, 4.3), 24, fstop=9)
@shot("g04_poster", 68.18, "corr", NN)
def _(t, T):  # the poster of the hero he was ... and he walks past it
    at(use("hposter"), (LK + 1.6, 4.7, 5.0), (0, 0, 0), 1.15); mi(LK - 3.4 + 1.9 * t, 1.6, 82 - 40 * ez((t - .7) / .4), t, walk(t, 1.5, 18, 8, 4, head=(8, -22 * ez((t - .5) / .4), 0)) if t < 1.1 else dict(head=(-6, -30, 0)), [(0, "neutral"), (.8, "sad")], lv=4, b=False, live=False); push(t, T, (LK + .4, -10.6, 4.5), (LK + .5, -10.0, 4.6), (LK + .6, 3, 4.9), 28, fstop=8)
STX, STY = TX, 17.0
def stage_(): at(use("dstage"), (STX, STY, 0))
@shot("h01_guess", 69.80, "town")
def _(t, T):  # a stage in the middle of the street, everybody waits in front of it
    stage_(); folk(t, TX, 7.2, 180, "happy", (.1, "hop", dict(h=.3)), sp=.82); [confetti((TX + q, 13, 11), t + .2, 24, i, 5, 1.5) for i, q in enumerate((-4, 4))]; push(t, T, (TX + 2.6, -8.4, 9.4), (TX + 2.2, -7.2, 9.0), (TX, 17, 5.8), 24, fstop=9)
@shot("h02_dustin", 71.72, "town")
def _(t, T):  # DUSTIN
    stage_(); s = .14; k = back(t / .3); dd(STX, STY - 1.4, 0, t, do(t, {}, (s, "armsup", dict(a=150, out=26))), "happy", z=1.4 + 3 * (1 - k) * (t < .3), b=dict(k=.8, age=t - s) if t > s else False, lv=1.8); [confetti((STX + sx * 4, STY - 2.4, 3), t - s, 30, 3 + sx, 2, 9) for sx in (-1, 1)]; push(t, T, (STX + .7, STY - 13.8, 5.0), (STX + .6, STY - 13.2, 5.0), (STX, STY, 6.6), 27, fstop=7, hit=[(s, .1)])
@shot("h03_remote", 72.48, "town")
def _(t, T):  # from behind: the remote is in the hand on his back
    stage_(); X["dstage"].location.y = STY - 5.6 + 0; r = dd(STX, STY - 4.6, 180, t, do(t, dict(aL=(20, 0, 0)), (.0, "wave", dict(side="R", f=9))), "smile", z=1.4, b=False, lv=1.2) if False else None
    q = dict(aL=(-38, -16, 0)); r = dd(STX, 9.0, 0, t, do(t, q, (.0, "wave", dict(side="R", f=9))), "smile", z=1.4, b=False, lv=1.2); at(X["dstage"], (STX, 60, -40)); box_ = None; h = r.hand("L"); at(use("remote"), (h.x - .1, h.y + .45, h.z - .1), (0, 0, 180), 1.0); folk(t, TX, 1.0, 180, "happy", (.0, "clap"), sp=.8); push(t, T, (STX + 2.9, 19.4, 5.7), (STX + 2.6, 18.6, 5.6), (STX + .1, 6, 4.4), 28, fstop=9)
@shot("h04_stands", 73.82, "town")
def _(t, T):  # warm hands, held out to everybody
    stage_(); dd(STX, STY - 1.4, 0, t, do(t, {}, (.1, "hips", None, .8), (1.05, "pose", dict(aL=(66, 26, 0), aR=(66, 26, 0), head=(-3, 0, 0)))), "smile", z=1.4, lv=1 + ez((t - 1) / .4)); folk(t, TX, 9.8, 180, "happy", (.0, "clap"), sp=.9); push(t, T, (STX - 1.0, 1.0, 5.4), (STX - .8, 1.8, 5.4), (STX, STY, 5.8), 27, fstop=8)
@shot("h05_protect", 75.72, "town")
def _(t, T):
    stage_(); dd(STX, STY - 1.4, 0, t, say(do(t, dict(aL=(10, 12, 0)), (.55, "pose", dict(aL=(74, -30, 0)), .9)), tw(76.2, 77.4)), talk("smile") if 76.2 < X["abs"] < 77.5 else "smile", z=1.4, lv=1.6); push(t, T, (STX + .6, STY - 9.2, 5.9), (STX + .5, STY - 8.4, 5.9), (STX, STY - 1.4, 6.2), 30, fstop=4)
@shot("h06_cheer", 77.62, "town")
def _(t, T): folk(t, TX, 8, 0, "happy", (.0, "cheer", dict(h=.8, n=9)), sp=.84); [confetti((TX + q, 6, 10), t + .3, 28, i, 5, 1.5) for i, q in enumerate((-4, 4))]; mi(TX + 7.6, 21, -20, t, dict(head=(10, 0, 0)), "sad", lv=2, b=False); push(t, T, (TX - .6, -7.6, 5.4), (TX - .5, -7.0, 5.4), (TX + .4, 10, 4.9), 25, fstop=9)
# ================================================================= sixty days left: home (78.48 - 92.36)
@shot("i00_sixty", 78.48, "cal")
def _(t, T): calendar(t, 60, 61); push(t, T, (KX2 - .8, -13.5, 7.4), (KX2 - .6, -12.7, 7.4), (KX2, 5, 7.6), 23, fstop=9, hit=[(.36, .06)])
@shot("i01_home", 79.40, "home", NN)
def _(t, T): mi(OX, -5.4 + 2.0 * t, 180, t, walk(t, 1.5, 20, 8, 4, head=(8, 0, 0)), "sad", lv=3, b=False, live=False); push(t, T, (OX + 2.2, -17.4, 4.6), (OX + 1.9, -16.4, 4.6), (OX, 2, 5.0), 25, fstop=9)
CATX = IX - 6.6
@shot("i02_cat", 80.06, "inhome")
def _(t, T):  # the cat, in his tiny cape
    kitty(CATX, -3.4, .07, 8, do=[(.3, "tilt"), (.95, "proud")], look=6, s=1.25); sparkle((CATX, -3.4, 1.6), max(0, t - .4), 4, 1.3, 2); push(t, T, (CATX + 1.0, -11.0, 2.4), (CATX + .9, -10.2, 2.3), (CATX, -2.6, 1.75), 30, fstop=6)
@shot("i03_looked", 81.70, "inhome")
def _(t, T):  # he looks up at the black boots ... and runs under the couch
    s = .78; k = ez((t - s) / .62); mi(CATX + 3.4, -6.0, 146, t, do(t, dict(head=(14, 0, 0)), (.2, "pose", dict(aR=(56, 10, 0), lean=(8, 0, 0)), .9)), "worried", lv=3, b=False); kitty(CATX - .4 * k, -3.4 + 7.0 * k, .07, -30 if t < s else 180, do=[(.1, "shake"), (.5, "duck")], look=-24 if t < s else 0, s=1.2 * (1 - .25 * k)); puff((CATX, -3.0, .2), t - s, 1.2); push(t, T, (CATX - 3.6, -14.6, 4.6), (CATX - 3.2, -13.8, 4.4), (CATX + .8, -1.0, 3.0), 28, fstop=9)
@shot("i04_mom", 83.40, "inhome")
def _(t, T):  # mom, at the counter, her back to him
    act("vmom", IX + 7.4, 3.2, 176, t, dict(aL=(56, -6, 0), aR=(56 + 8 * math.sin(t * 9), -6, 0), head=(10, 0, 0)), "neutral"); steam((IX + 5.4, 5.8, 4.4), t, .8); push(t, T, (IX + 5.4, -10.4, 4.8), (IX + 5.6, -9.6, 4.8), (IX + 7.6, 4, 4.9), 28, fstop=7)
@shot("i05_momq", 84.50, "inhome")
def _(t, T): mi(IX + 3.6, -2.4, 20, t, say(do(t, dict(aL=(6, 8, 0), aR=(6, 8, 0)), (.35, "pose", dict(aR=(44, 8, 0)))), tw(84.8, 85.1), hand=False), talk("sad") if 84.85 < X["abs"] < 85.3 else "sad", lv=2, b=False); med(t, T, IX + 3.6, -2.4, 20, -5, d=7.4, h=4.4, tz=4.5, lens=32, fstop=4)
MMX = IX + 7.6
@shot("i06_phone", 85.38, "inhome")
def _(t, T):  # she turns, sees him, picks up the phone
    s = .5; r = act("vmom", MMX, 2.0, -14, t, do(t, {}, (.0, "flinch", dict(up=50, out=14), .35), (s - .1, "pose", dict(aR=(128, 6, 8), aL=(40, -10, 0)))), "scared"); h = r.hand("R"); at(use("phone"), (h.x + .1, h.y - .1, h.z + .15), (0, 14, 0), 1.0); push(t, T, (MMX - .8, -8.6, 4.7), (MMX - .7, -8.0, 4.7), (MMX, 2, 4.7), 30, fstop=5)
@shot("i07_called", 86.48, "inhome")
def _(t, T):  # over his shoulder; she does not look at him any more
    r = act("vmom", MMX, 2.4, 30, t, do(t, dict(aR=(128, 6, 8), aL=(30, -10, 0), head=(12, 12, 0)), (.1, "tremble")), [(0, "sad"), (.45, "sad+tear")]); h = r.hand("R"); at(use("phone"), (h.x + .1, h.y - .1, h.z + .15), (0, 14, 0), 1.0); mi(IX + 4.0, -3.2, 150, t, do(t, dict(head=(6, 0, 0)), (.3, "slump")), "sad", lv=3, b=False); push(t, T, (IX + 2.2, -12.4, 5.2), (IX + 2.4, -11.8, 5.2), (IX + 6.4, 1.0, 4.5), 28, fstop=9)
@shot("i08_stronger", 87.62, "inhome")
def _(t, T): power(t, T, IX + 3.6, -2.4, 6, [(0, "sad+tear"), (.5, "sad+tear")], s=.2, lv0=3, lv1=10)
HDY = 2.0
@shot("j01_door", 88.72, "home", NN)
def _(t, T): mi(OX + .3, HDY - 1.4, 0, t, do(t, dict(head=(12, 0, 0), aR=(-34, 10, 0)), (.5, "pose", dict(aR=(4, 8, 0), head=(16, 0, 0)))), "sad", lv=5, b=False); push(t, T, (OX + 1.6, -13.0, 4.6), (OX + 1.5, -12.2, 4.6), (OX, 1.6, 4.9), 27, fstop=8)
@shot("j02_sorry", 90.34, "home", NN)
def _(t, T):  # he turns to the door, starts to bow, like he always did ... and stops halfway
    mi(OX + .2, HDY - 2.0, 180 - 40, t, do(t, {}, (.25, "bow", dict(a=20), .75), (1.0, "pose", dict(head=(16, 0, 0)))), [(0, "worried"), (1.0, "sad")], lv=5, b=False); push(t, T, (OX + 7.4, -9.4, 4.4), (OX + 7.0, -8.9, 4.4), (OX + .4, 1.0, 4.2), 29, fstop=7)
@shot("j03_couldnt", 91.66, "home", NN)
def _(t, T): mi(OX + .2, HDY - 1.6, 0, t, do(t, dict(head=(14, 0, 0)), (.2, "pose", dict(head=(1, 0, 0)))), [(0, "sad"), (.36, "determined")], lv=6, b=False); med(t, T, OX + .2, HDY - 1.6, 0, 4, d=6.0, h=4.3, tz=4.4, lens=34, fstop=3)
# ================================================================= the part he never told anybody (92.36 - 105.94)
NRY, NRZ = -36.0, 9.0
def nroof(t, rot=0, pose=None, face="determined", **k): roof(TX, NRY - 1, NRZ); X["wind"] = 16 + 5 * math.sin(X["abs"] * 3); return mi(TX, NRY, rot, t, pose or HG, face, z=NRZ, b=False, **k)
@shot("k01_secret", 92.36, "town", NN)
def _(t, T): nroof(t, 6, say(do(t, HG, (.1, "pose", dict(head=(8, 8, 0)), .8)), tw(92.3, 93.4), hand=False, amp=.6), talk("neutral"), lv=6); push(t, T, (TX + 1.0, NRY - 7.8, NRZ + 4.6), (TX + .9, NRY - 7.0, NRZ + 4.6), (TX, NRY, NRZ + 4.55), 31, fstop=5)
@shot("k02_screamnow", 93.80, "town", NN)
def _(t, T): lamps(TX, 0, 9); scream(t, TX, 6, s0=.1, sp=.86); push(t, T, (TX + .8, -8.8, 3.4), (TX + .7, -8.2, 3.4), (TX, 8, 4.4), 25, fstop=8, hit=[(.12, .08)])
@shot("k03_like", 94.86, "town", NN)
def _(t, T): X["key"] = 1.25; X["rimk"] = 1.8; nroof(t, 0, do(t, dict(HG, head=(12, 0, 0)), (.1, "pose", dict(head=(-2, 0, 5)))), [(0, "neutral"), (.24, "grin")], lv=9, cloak=True); push(t, T, (TX + .2, NRY - 6.2, NRZ + 4.4), (TX + .1, NRY - 5.4, NRZ + 4.4), (TX, NRY, NRZ + 4.6), 32, fstop=4)
@shot("l01_one", 95.56, "town", NN)
def _(t, T): lamps(TX, 0, 9); sk(TX, 4, 0, t, {}, "neutral", b=False, lv=0); push(t, T, (TX + 4.6, -26, 13.0), (TX + 4.2, -24.4, 12.4), (TX, 8, 3.8), 26, fstop=9)
@shot("l02_skye", 97.46, "town", NN)
def _(t, T): lamps(TX, 0, 9); X["key"] = 1.3; sk(TX, 4, 0, t, do(t, dict(head=(8, 0, 0)), (.05, "pose", dict(head=(-8, 0, 0)))), [(0, "neutral"), (.1, "awe+u"), (.45, "smile")], b=False, lv=0); med(t, T, TX, 4, 0, 4, d=6.4, h=4.3, tz=4.4, lens=34, fstop=4)
@shot("l03_nopower", 98.10, "town", NN)
def _(t, T):  # no power (an open, empty hand) ... no number (the plate goes out)
    lamps(TX, 0, 9); X["key"] = 1.2; s = .72; sk(TX, 4, 0, t, do(t, dict(aR=(60, 14, 0)), (.0, "shake", dict(a=10), .5)), "worried", b=dict(col="grey", k=.7) if t < s else False, lv=0); puff((TX, 3.6, 7.0), t - s, 1.6); push(t, T, (TX - 1.0, -7.4, 4.8), (TX - .9, -6.8, 4.8), (TX, 4, 5.0), 29, fstop=6)
@shot("l04_outside", 99.36, "town", NN)
def _(t, T): lamps(TX, 0, 9); X["key"] = 1.15; X["wind"] = 8; sk(TX + .6, 6, 6, t, do(t, dict(aL=(20, -8, 0), aR=(20, -8, 0)), (.3, "tremble", None, .9)), "neutral", b=False, lv=0); kitty(TX - 2.6, 4.6, 0, 20, look=16); push(t, T, (TX + .4, -11.6, 3.8), (TX + .4, -10.8, 3.8), (TX, 8, 5.4), 25, fstop=9)
def held(r, t, s=1.7): h = r.hand("L"); p = (h.x - .05, h.y - .35, h.z + .62); heart(p, .1, 0, s, r=False); return p
@shot("l05_heart", 101.06, "town", NN)
def _(t, T):  # her half goes up over her head: the only red thing in the dark
    lamps(TX, 0, 9); X["key"] = 1.3; r = sk(TX, 4, 0, t, do(t, dict(aL=(60, -10, 0)), (.12, "pose", dict(aL=(158, 6, 0), head=(-12, 0, 0)))), [(0, "worried"), (.5, "smile")], b=False, lv=0); p = held(r, t); sparkle(p, t, 5, 1.2, 3, .9); push(t, T, (TX + .7, -6.6, 4.4), (TX + .6, -5.9, 4.5), (TX, 4, 5.2), 29, fstop=6)
@shot("l06_seeit", 102.98, "town", NN)
def _(t, T):  # from the roof, past his cape: one small red light
    lamps(TX, 0, 9); r = sk(TX + 1.9, -8, 0, t, dict(aL=(158, 6, 0), head=(-16, 0, 0)), "smile", b=False, lv=0); p = held(r, t, 2.4); sparkle(p, t, 5, 2.0, 3, 1.2); nroof(t, 180, do(t, dict(HG, head=(12, 0, 0))), lv=5); push(t, T, (TX - 2.4, NRY - 10.6, NRZ + 8.6), (TX - 2.2, NRY - 9.8, NRZ + 8.2), (TX + .8, -14, 6.6), 29, fstop=11)
@shot("l07_weaker", 104.20, "town", NN)
def _(t, T):  # the smoke round him thins out
    k = 1 - ez((t - .5) / .9); X["key"] = 1.2; r = nroof(t, -6, do(t, dict(HG, aR=(88, -30, 0), head=(14, 6, 0)), (1.0, "slump", None, .4)), [(0, "sad"), (.9, "sad+tear")], lv=max(.001, 7 * k), cloak=k > .5); h = r.hand("R"); heart((h.x + .1, h.y - .35, h.z + .5), .1, 0, 1.5, l=False); push(t, T, (TX + .8, NRY - 9.2, NRZ + 4.4), (TX + .7, NRY - 8.5, NRZ + 4.4), (TX, NRY, NRZ + 4.4), 30, fstop=5)
# ================================================================= the glass, again (105.94 - 116.38)
@shot("m01_back", 105.94, "hall", "hall_n")
def _(t, T): nob(); screen("VILLAIN", "red"); mi(0, -15 + 3.0 * t, 180, t, walk(t, 1.6, 22, 8, 5), "determined", lv=6, live=False); push(t, T, (2.2, -27.5, 6.4), (1.9, -26, 6.2), (0, 4, 6.8), 25, fstop=9)
@shot("m02_hand", 107.20, "hall", "hall_n")
def _(t, T):  # the black glove on the glass; it lights up red this time
    nob(); screen("VILLAIN", "red"); at(use("glass"), (GL[0], GL[1], 0)); k = ez((t - .1) / .45); g = ez((t - .5) / .3); X["palm"].scale = (1.05 * g + .001, .3, 1.05 * g + .001); mi(1.75, GL[1] - 2.2, -152, t, dict(aL=(96 * k, 14, 0), head=(-2, 0, 0)), "determined", b=False, lv=5); burst((0, GL[1] - .5, 3.6), t - .52, 8, 2.0, 1.0, False); push(t, T, (-5.6, -9.4, 5.0), (-5.2, -8.8, 4.9), (.6, -3, 3.9), 28, fstop=8, hit=[(.52, .06)])
@shot("m03_enough", 108.50, "hall", "hall_n")
def _(t, T): nob(); screen("VILLAIN", "red"); X["key"] = 1.35; mi(0, -4, 0, t, do(t, dict(aL=(88, 0, 0), head=(6, 0, 0)), (.7, "pose", dict(aL=(88, 0, 0), head=(-4, 0, 0)))), [(0, "determined"), (.8, "worried")], b=False, lv=5); med(t, T, 0, -4, 0, 5, d=6.6, inn=.9, tz=4.35, lens=34, fstop=3)
@shot("n01_redsky", 110.10, "vision")
def _(t, T): march(VT(), y0=-6); push(t, T, (VX - 3, -40, 12), (VX - 2.6, -38, 11.6), (VX, 60, 17), 24, fstop=11)
@shot("n02_hundred", 111.94, "vision")
def _(t, T): march(VT(), y0=-14); [puff((VX + x, 58 - 3.2 * VT(), 1), (t * 1.25 + i * .3) % .8, 7) for i, x in enumerate((-33, -7, 19))]; push(t, T, (VX - 5.2, 8, 3.0), (VX - 4.7, 9.4, 3.2), (VX + 5, 70, 14), 24, fstop=11, hit=[(.3, .08)])
ST0 = 114.20 - 109.5
@shot("n03_me", 113.00, "vision")
def _(t, T): march(VT(), ST0, y0=-30); r = black(t, pose=do(t, HG, (.5, "pose", dict(aR=(106, 8, 0))))); [puff((VX + 13 * (i - 3) + 4, 28, 1.2), t - 1.2, 9) for i in range(7)]; push(t, T, (VX + 3.0, -12.0, 4.6), (VX + 2.8, -11.2, 4.6), (VX - .4, 14, 6.8), 25, fstop=9, hit=[(1.2, .12)])
@shot("n04_kept", 114.56, "hall", "hall_n")
def _(t, T):  # the light of the glass flickers over his face; he tries to pull his hand away
    nob(); screen("...", "red"); X["mood2"] = ("vision", .45); X["key"] = 1.25; mi(0, -4, 0, t, do(t, dict(aL=(88, 0, 0)), (.75, "flinch", dict(up=88, out=0, back_=.5), .3), (1.1, "tremble")), [(0, "determined"), (.7, "awe"), (1.2, "scared")], b=False, lv=4); med(t, T, 0, -4, 0, -5, d=6.6, inn=1.1, tz=4.35, lens=34, fstop=3)
WK = ST0
@shot("n05_next", 116.36, "vision")
def _(t, T): march(20, WK, y0=-26); black(t, pose=dict(HG, aR=(106, 8, 0))); push(t, T, (VX - 8.6, -19, 7.6), (VX - 8.2, -18.2, 7.6), (VX, 28, 8.2), 22, fstop=11)
@shot("n06_notscared", 117.68, "vision")
def _(t, T):  # their eyes: not one of them is afraid
    march(20, WK, y0=-30); black(t, 0, pose=do(t, dict(HG, head=(-2, 0, 0)), (.6, "look", dict(a=16, f=3), 1.2)), face="worried"); X["key"] = 1.2; push(t, T, (VX + 1.2, -10.4, 3.4), (VX + 1.0, -9.6, 3.4), (VX, 8, 7.4), 24, fstop=11)
@shot("n07_knee", 119.88, "vision")
def _(t, T):  # row after row, they kneel
    kneelall(t, .14, y0=-30, walked=WK); black(t, pose=do(t, dict(HG, aR=(106, 8, 0)), (.5, "pose", dict(aR=(20, 12, 0))))); [puff((VX + 13 * (i - 3) + 4, 26, 1.2), t - .55, 9) for i in range(7)]; push(t, T, (VX + 1.4, -20, 9.6), (VX + 1.2, -19, 9.4), (VX, 30, 7.6), 23, fstop=11, hit=[(.55, .16)])
@shot("n08_gone", 121.10, "gone")
def _(t, T):  # and behind him: nothing
    X["wind"] = 18; mi(GX, 0, 176 * (1 - ez((t - .1) / .4)) + 180 * 0, t, do(t, HG, (.55, "pose", dict(head=(4, 0, 0)))), [(0, "neutral"), (.5, "worried"), (.9, "scared")], b=False, lv=5) if False else mi(GX, -2, 0, t, do(t, HG, (.35, "take", dict(a=50))), [(0, "determined"), (.6, "worried"), (1.0, "scared")], b=False, lv=5); push(t, T, (GX + .9, -11.4, 4.6), (GX + .8, -13.0, 5.2), (GX, 6, 5.0), 25, fstop=9)
@shot("o01_wrote", 122.94, "hall", "hall_n")
def _(t, T): X["rimk"] = 1.5; nob(); screen(". . ." if t < 1.2 else "", "red", pop=None); X["mood2"] = ("vision", .3); small(t, -3); push(t, T, (3.4, -13.6, 4.4), (3.1, -12.8, 4.4), (0, 8.6, 7.6), 24, fstop=9)
@shot("o02_notfight", 124.52, "hall", "hall_n")
def _(t, T): X["rimk"] = 1.4; X["mood2"] = ("vision", .3); wr(t, T, "THEY ARE NOT/ COMING TO/ FIGHT YOU", "red", (.02, .18, .28, .50, .72, .86, 1.14), -3.4, 4.8)
@shot("o03_follow", 125.90, "hall", "hall_n")
def _(t, T): X["rimk"] = 1.6; X["mood2"] = ("vision", .4); wr(t, T, "THEY ARE/ COMING TO/ FOLLOW YOU", "red", (.02, .14, .26, .46, .62, .98), -1.0, 6.0)
# ================================================================= the door (127.18 - 135.40)
HM_ = lambda: X.__setitem__("mood2", ("vision", .22))
@shot("p01_door", 127.16, "hall", "hall_n")
def _(t, T):  # his face to the machine, and behind him the doors open on warm light
    at(use("hallback"), (0, 0, 0)); hdoor(ez((t - .5) / .6)); mi(0, -4, 180, t, do(t, HG, (.75, "pose", dict(head=(2, 26, 0)))), [(0, "scared"), (.5, "worried"), (.8, "worried+l")], b=False, lv=4); X["key"] = 1.2; push(t, T, (1.6, 5.2, 4.6), (1.4, 4.4, 4.6), (.2, -10, 5.0), 27, fstop=9)
@shot("p02_warm", 128.74, "hall", "hall_n")
def _(t, T):  # a shape in the light, two glowing hands
    at(use("hallback"), (0, 0, 0)); hdoor(1); X["rimc"] = ("#ffb060", 1.6); dd(0, -26.6 + 1.6 * t, 180, t, walk(t, 1.4, 16, 6, 2), "neutral", b=False, lv=2.4, live=False); push(t, T, (1.2, -12.6, 3.8), (1.0, -13.4, 3.8), (0, -26, 4.4), 28, fstop=8)
@shot("p03_smiled", 129.56, "hall", "hall_n")
def _(t, T): at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.15; dd(0, -14, 180, t, do(t, dict(aL=(12, 12, 0), aR=(12, 12, 0), head=(8, 0, 0)), (.25, "pose", dict(head=(-2, 0, 6)))), [(0, "neutral"), (.3, "smile")], b=dict(k=.66), lv=1.8); push(t, T, (.8, -5.8, 4.8), (.7, -6.4, 4.8), (0, -14, 4.9), 31, fstop=4)
@shot("p04_getit", 130.46, "hall", "hall_n")
def _(t, T):
    at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.2; dd(0, -10, 180, t, say(do(t, dict(aL=(12, 12, 0)), (.55, "pose", dict(aL=(70, 20, 0)))), tw(131.0, 131.8)), talk("smile") if 131.0 < X["abs"] < 131.95 else "smile", b=False, lv=1.8); push(t, T, (-1.0, -3.2, 4.4), (-.9, -3.8, 4.4), (0, -10, 4.45), 32, fstop=4)
@shot("p05_never", 132.04, "hall", "hall_n")
def _(t, T):  # he walks up to him, no hurry, a hand on his shoulder
    at(use("hallback"), (0, 0, 0)); hdoor(1); HM_(); mi(1.5, -4, 168, t, do(t, HG, (.3, "pose", dict(head=(10, 0, 0)))), "sad", b=False, lv=4); dd(-3.6 + 1.7 * ez(t / .7), -5.4, 160, t, say(walk(t, 1.5, 18, 6, 2) if t < .7 else dict(aL=(12, 10, 0)), tw(132.0, 133.2), hand=False), talk("smile"), b=False, lv=1.8, live=t > .7); push(t, T, (.2, 7.0, 4.7), (.1, 6.3, 4.7), (0, -5, 4.7), 28, fstop=8)
@shot("p06_become", 133.56, "hall", "hall_n")
def _(t, T):  # Milo's face; the sky outside turns red. And we are back at the first word
    k = ez((t - .3) / 1.1); X["mood2"] = ("vision", .25 + .75 * k); at(use("hallback"), (0, 0, 0)); hdoor(1); X["key"] = 1.35; X["wind"] = 22 * k; dd(-2.3, -7.4, 165, t, say(dict(aL=(12, 10, 0), aR=(12, 10, 0)), tw(133.5, 135.0), hand=False), talk("sly"), b=False, lv=1.8); mi(.6, -4, 180, t, do(t, dict(HG, head=(12, 0, 0)), (.55, "pose", dict(head=(-3, 0, 0)))), [(0, "sad"), (.6, "determined")], b=False, lv=4 + 6 * k, cloak=k > .3); push(t, T, (.4, 3.6, 4.5), (.3, 2.6, 4.5), (0, -4.6, 4.75), 32, fstop=6)
# ================================================================= second angles, on word starts
subshot("a02b_coming", 2.58, z=1.4, az=8); subshot("a07b_before", 8.92, z=1.25, az=-14); subshot("b11b_all", 23.78, z=1.35, az=-8); subshot("c01b_warning", 30.40, z=1.1, az=-12); subshot("d01b_dayone", 33.46, z=1.3, az=12); subshot("d02b_bus", 35.28, z=1.25, az=-14, dh=.4); subshot("e01b_tiny", 42.36, z=1.35, az=-10); subshot("e04b_out", 45.70, z=1.2, az=12)
subshot("e06b_love", 48.18, z=1.7, az=-10, dh=-2); subshot("e07b_fear", 49.72, z=1.5, az=10, dh=-1.5); subshot("e08b_cant", 51.08, z=1.3); subshot("f01b_tower", 55.26, z=1.3, az=-8); subshot("f05b_pockets", 59.42, z=1.35, az=14); subshot("f08b_again", 62.44, z=1.3, az=-12)
subshot("g02b_lamps", 65.82, z=1.2, az=-14); subshot("g03b_heroes", 67.48, z=1.25, az=10); subshot("g04b_poster", 69.12, z=1.4, az=-8); subshot("h01b_guess", 70.86, z=1.25, az=-16, dh=-1.5); subshot("h04b_stands", 74.98, z=1.3, az=12); subshot("h05b_protect", 76.80, z=1.15, az=-14)
subshot("i02b_cat", 80.90, z=1.3, az=-16); subshot("i03b_looked", 82.40, z=1.3, az=12, dh=-1); subshot("j01b_door", 89.64, z=1.35, az=-12); subshot("j02b_sorry", 91.04, z=1.2, az=-14); subshot("k01b_secret", 93.12, z=1.15, az=-14); subshot("l01b_one", 96.44, z=1.5, az=-8); subshot("l05b_heart", 102.10, z=1.25, az=-14); subshot("l07b_weaker", 105.26, z=1.15, az=14)
subshot("m03b_enough", 109.30, z=1.15, az=-14); subshot("n01b_redsky", 111.04, z=1.5); subshot("n03b_me", 113.90, z=1.3, az=12); subshot("n04b_kept", 115.44, z=1.15, az=14); subshot("n06b_notscared", 118.94, z=1.3, az=-10); subshot("n08b_gone", 122.12, z=.86, az=12, dh=1.4); subshot("o01b_wrote", 123.88, z=1.3, az=-10); subshot("p05b_never", 132.86, z=1.25, az=-10); subshot("p06b_become", 134.54, z=1.2, az=8)
