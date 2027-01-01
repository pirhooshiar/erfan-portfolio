# The most liked Roblox video of 2027: 31.4 s to the one Adam take (film times = words + the pauses of the mix); a cut about every second
import os, like_world as LW, sold_new, gone_world
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(LW.__file__)), "gone1_shots.py")).read(), "gone1_shots.py", "exec"), globals())
SHOTS.clear(); Y_ = (KX, -6, 0)
for _k in ("ggran", "gmom"): FACES[_k] = _F
def board(i, p=(KX, 3.0, 8.6), s=.86):  # the counter; i = a number or i(t)
    def f(t, T): LW.count(i(t) if callable(i) else i); at(use("lboard"), (p[0], p[1], p[2] + .05 * S_(t, 21)), (0, 0, 0), s)
    return f
def roll(a, b, t0, d): return lambda t: a + int(round((b - a) * min(1, max(0, (t - t0) / d))))
def lock(x=HX, y=0, op=lambda t: 0, sh=0, s=1.0):
    def f(t, T): j = sh * (1 if sh else 0); at(use("llock"), (x + .07 * j * S_(t, 47), y, .10 * j * abs(S_(t, 23))), (0, 1.6 * j * S_(t, 39), 1.5 * j * S_(t, 31)), s); X["ldoor"].rotation_euler = (0, 0, rad_(-op(t)))
    return f
INL = dict(aL=(4, 2, 0), aR=(4, 2, 0), scale=.86)
def hsign(who="franklin", side="R"): return lambda t, T: grip("lsign", who, side, (.1, -.25, 1.2), (0, 7 * S_(t, 14), 0), .82)
def conf(p, n=26, seed=2, sp=5, t0=0): return lambda t, T: confetti(p, t + t0, n, seed, sp)
# ============================================================ 1. the record
J_ = dict(aL=(26, 34, 0), aR=(26, 34, 0))
HOOK = [(F_, 0, -.6, 0, "out", ("shout",)), (M_, -2.5, 1.7, 14, "jump", ("goofy",), J_), (T_, 2.5, 1.7, -14, "jump", ("yell",), J_)]
cu("a_hook", 0.0, "ztow", HOOK, "wide", -4, .6, .1, board(0), 48, 9, .84, 1.15)
@shot("a_break", 1.06, "ztow")
def _(t, T):
    yard(t); k = e01(t, .16, .24); act("trevor", KX, -6, 0, t, dict(aL=(96 - 20 * k, 6 + 34 * k, 0), aR=(96 - 20 * k, 6 + 34 * k, 0), head=(4 - 10 * k, 0, 6 * S_(t, 30)), lean=(6, 0, 0), dz=.2 * k * math.exp(-max(0, t - .24) * 5)), "angry" if t < .18 else ("shout" if S_(t, 30) > -.3 else "yell"))
    for s, n in ((-1, "lrecL"), (1, "lrecR")): at(use(n), (KX + s * (.02 + 1.15 * k), -8.3, 3.55 + .25 * k), (0, s * 26 * k, 0), .92)
    if k > .1: sparkle((KX, -8.9, 2.9), t, 7, 1.1, 3, 1.1)
    push(t, T, (KX - 1.2, -18.4, 5.2), (KX - .4, -16.0, 4.9), (KX, -6, 4.1), 50, fstop=5, hit=[(.18, 1.1)])
cu("a_most", 1.80, "gstage", [(S__, -2.5, .2, 22, "show", ("happy",), dict(aR=(20, 12, 0), aL=(86, 20, 0))), (M_, 2.5, .2, -22, "both", ("goofy",))], "wide", 0, .4, -.6, many(on("lcup", (GS, -3.0, 0), s=1.25), conf((GS, -4, 8))), 46, 9, .80)
@shot("a_2027", 3.16, "gstage")
def _(t, T): at(use("lcup"), (GS, -3, 0), (0, 0, -14 + 12 * t), 1.25); confetti((GS, -3, 7), t + .5, 26, 3, 5); sparkle((GS, -4.4, 3.2), t, 10, 1.5, 3, 1.5); push(t, T, (GS - 2.2, -11.2, 3.0), (GS - .5, -9.0, 2.4), (GS, -3, 1.55), 46, fstop=6)
cu("a_this", 4.14, "ztow", [(F_, 0, 0, 0, "point", ("shout",), dict(aR=(92, -6, 8), aL=(92, -6, 8)))], "close", 6, .2, .05, hit=[(.06, .9)], zoom=.74)
# ============================================================ 2. four likes
cu("b_four", 4.82, "ztow", [(F_, 0, -1.0, 180, "idle", "smile", dict(head=(-16, 0, 0))), (M_, -2.4, -.6, 168, "think", "smile", dict(head=(-16, 0, 0)))], "wide", 0, .2, 1.1, board(0, (KX, 2.0, 8.2), .92), 44, 9, .80)
cu("b_mom", 6.00, "ztow", [("gmom", 0, 0, 0, "waveR", ("happy",), dict(aL=(74, 12, 0)))], "close", -8, .3, 0, lambda t, T: grip("lone", "gmom", "L", (.1, -.45, .7), (0, 10 * S_(t, 9), 0), .62), key=1.1, zoom=.84)
cu("b_dead", 7.05, "ztow", [(F_, -.5, -1.2, 0, "dead", [(0, "dead"), (.95, "blank"), (1.1, "dead")]), ("gmom", 1.9, 2.6, -8, "waveR", "happy")], "mid", 0, .4, .1, zoom=.72)
# ============================================================ 3. LOCK IN
RW = [(S__, 0, 0, 0, "dead", [(0, "smile"), (.36, "annoyed")], SIT_), (M_, 2.9, 0, 0, "dead", [(0, "goofy"), (.42, "angry")], SIT_), (T_, 5.8, 0, 0, "dead", [(0, "happy"), (.3, "angry")], SIT_)]
cu("c_so", 8.66, "gstage", RW + [(k, 9, 9, 0, "idle", "happy", dict(z=-60)) for k in ("gk1", "gk2", "gk3", "gk4", "gk5")],  # (the front row: crowd() seats them)
    "mid", 180, .9, .2, lambda t, T: crowd("happy" if t < .45 else "dead", 0)(t, T), 36, 8, .78, c=(GS, -12.5, -3.3))
cu("c_lock", 9.45, "ztow", [(F_, 0, 0, 0, "stomp", ("shout",), dict(aL=(60, 40, 0), aR=(60, 40, 0)))], "tight", -6, .1, 0, hit=[(.06, 1.0), (.30, .8)], zoom=.72)
ALL = [(F_, 0, -1.6, 0, "jump", ("shout",), dict(aR=(150, 8, 0))), (M_, -2.6, -.2, 12, "jump", "goofy", J_), (T_, 2.7, -.2, -12, "jump", "yell", J_), (S__, -4.9, 1.8, 18, "jump", "happy", J_), ("gk2", 5.0, 1.8, -18, "jump", "happy", J_), ("gk1", -1.5, 3.2, 6, "jump", "happy", J_), ("gk3", 1.6, 3.2, -6, "jump", "happy", J_)]
cu("c_huss", 10.17, "ztow", ALL, "full", 0, .6, 1.0, hsign(), 46, 11, .90, hit=[(.06, 1.0)])
cu("d_trev", 10.80, "shall", [(T_, 0, 0, 0, "scare", "angry", dict(head=(8, 0, 2 * S_(1, 1))))], "tight", 4, .1, 0, lambda t, T: sweat(R["trevor"], t, 0, 1, 2), zoom=.68)
@shot("d_lock", 11.95, "shall")
def _(t, T): act("trevor", HX, -.2, 0, t, {**{k: v for k, v in INL.items() if k != "scale"}, "head": (4, 0, 0)}, "angry" if t < .36 else "blank", scale=.86); lock(op=lambda t: 100 * (1 - min(1, max(0, t - .20) / .14)) if t < .36 else 0, sh=math.exp(-max(0, t - .34) * 9) * (t >= .34))(t, T); push(t, T, (HX - 2.2, -15.0, 5.0), (HX - .8, -13.4, 4.6), (HX, 0, 3.6), 48, fstop=7, hit=[(.34, 1.1)])
@shot("d_rattle", 12.75, "shall")
def _(t, T): act("trevor", HX, -.2, 0, t, dict(aL=(4, 2, 0), aR=(4, 2, 0), head=(0, 18 * S_(t, 13), 0)), [(0, "blank"), (.16, "panic")], scale=.86); lock(sh=1)(t, T); push(t, T, (HX + .8, -8.4, 4.4), (HX + .2, -6.4, 4.3), (HX, 0, 4.15), 46, fstop=4)
# ============================================================ 4. Mikey's calculator
def desk(t, T): at(use("ldesk"), (GL, -2.2, 0))
def flat(t, T): desk(t, T); at(use("lfold"), (GL, -3.0 - .03 * abs(S_(t, 30)), 2.42), (-8 + 2 * S_(t, 30), 0, 0), 1.0)  # (his own sign hides what he is hitting)
HAM = lambda t: dict(aL=(64 + 44 * max(0, S_(t, 30)), 2, 14), aR=(64 + 44 * max(0, -S_(t, 30)), 2, 14), head=(10, 0, 9 * S_(t, 30)), lean=(8, 0, 3 * S_(t, 30)), dz=.06 * abs(S_(t, 30)))
def smash(f, z): return lambda t, T, _w=("mikey",): (act("mikey", GL, 0, 0, t, HAM(t), tk(t, f)), flat(t, T), sweat(R["mikey"], t, 0, 1, 3))
@shot("e_smash", 13.33, "gclass")
def _(t, T, _w=("mikey", "franklin")): smash("goofy", 0)(t, T); act("franklin", GL + 3.4, 2.4, -28, t, G_["proud"](t), "happy"); push(t, T, (GL - 2.4, -12.6, 4.5), (GL - 1.2, -10.8, 4.3), (GL + .3, 0, 4.0), 46, fstop=6)
@shot("e_hour", 14.20, "gclass")
def _(t, T, _w=("mikey",)): smash("happy", 0)(t, T); push(t, T, (GL + 1.6, -8.4, 4.6), (GL + .8, -6.8, 4.7), (GL, 0, 4.5), 44, fstop=3)
cu("e_mikey", 14.84, "gclass", [(F_, 0, 0, -12, "low", ("confused",), dict(head=(16, 0, 10)))], "close", 8, zoom=.84)
@shot("e_calc", 15.25, "gclass")
def _(t, T, _w=("mikey",)): act("mikey", GL, 0, 0, t, dict(aL=(74, 0, 20), aR=(74, 0, 20), head=(0, 0, 8 * S_(t, 7))), "grin"); at(use("lcalc"), (GL, -2.5, 2.55 + .05 * S_(t, 13)), (-8, 3 * S_(t, 9), 0), .66); push(t, T, (GL - .9, -11.6, 4.1), (GL - .2, -9.4, 3.8), (GL, -1, 3.6), 44, fstop=6)
cu("e_grin", 16.04, "gclass", [(M_, -.9, -.6, 4, "dead", [(0, "blank"), (.24, "grin")]), (F_, 1.7, 1.2, -14, "head", "dead")], "mid", 0, .4, .25, zoom=.76)
# ============================================================ 5. everybody is locked in
cu("f_gran", 16.58, "shall", [("ggran", 0, 0, 0, "stomp", ("angry", ))], "mid", 8, .2, .05, hit=[(.10, .7), (.40, .7)], zoom=.66, key=1.1)
@shot("f_cat", 17.50, "shall")
def _(t, T): at(use("lcat"), (HX, -3, .05 * abs(S_(t, 15))), (0, 0, 10 - 14 * t), 1.9); push(t, T, (HX - 1.4, -10.2, 1.6), (HX - .6, -8.4, 1.7), (HX, -3.4, 1.75), 46, fstop=4)
@shot("f_cat2", 18.16, "shall")
def _(t, T): at(use("lcat"), (HX, -3, .03 * S_(t, 50)), (0, 0, 0), 1.9); push(t, T, (HX + .1, -8.0, 2.1), (HX, -7.0, 2.0), (HX, -3.6, 1.88), 46, fstop=3, hit=[(.04, .8)])
cu("g_one", 18.83, "gstage", [(S__, 0, 0, 0, "both", ("smile",), dict(aL=(78, 0, 20), aR=(78, 0, 20)))], "close", -4, .3, -.35, lambda t, T: (at(use("lone"), (GS, -4.9, 3.05 + .08 * S_(t, 7)), (0, 0, 40 * S_(t, 2.4)), .74), sparkle((GS, -5.3, 2.9), t, 6, .9, 3, 1.0)), key=1.1, zoom=.82)
cu("g_count", 19.95, "ztow", [(F_, 0, 0, 0, "point", ("shout",)), ("ggran", -2.5, 2.2, 14, "stomp", "angry"), (T_, 9, 9, 0, "idle", "smile", dict(z=-60))], "mid", 4, .2, .1, zoom=.72, hit=[(.30, .8)])
# ============================================================ 6. the promises
cu("h_1k", 20.71, "ztow", [(F_, -1.9, -1.0, 168, "jump", "happy"), (S__, 1.9, -1.0, 192, "jump", "happy")], "wide", 0, .2, 1.1, board(roll(0, 4, .1, .5), (KX, 2.0, 8.2), .92), 44, 9, .84)
def btn(p, k=0, s=1.0): return lambda t, T: (at(use("lbtn"), p, (0, 0, 0), s), setattr(X["lpush"], "location", (0, 0, .2 - .26 * (k(t) if callable(k) else k))))
cu("h_real", 21.60, "gstage", [(M_, -2.7, .6, 34, "scare", [(0, "blank"), (.35, "awe"), (.8, "goofy")], dict(head=(6, 24, 0)))], "mid", 4, .4, -.9, many(btn((GS + 1.05, -3.4, 0), s=.88), lambda t, T: sparkle((GS + 1.05, -5.0, 2.9), t, 7, 1.3, 3, 1.2)), 38, 8, .90)
cu("h_100k", 22.77, "ztow", [(M_, 0, -1.0, 180, "jump", "happy"), (F_, -2.6, -.6, 168, "jump", "happy"), (S__, 2.6, -.6, 192, "jump", "happy")], "wide", 0, .2, 1.1, many(board(roll(4, 8, .05, .5), (KX, 2.0, 8.9), .92), conf((KX, -2, 12), 30, 4, 6, .1)), 44, 9, .84, hit=[(.56, .8)])
@shot("h_out", 23.76, "shall")
def _(t, T, _w=("trevor", "franklin")):
    act("trevor", HX + 1.5, -.2, 0, t, dict(aL=(4, 2, 0), aR=(4, 2, 0), head=(0, -20, 4 * S_(t, 9))), ("happy", "smile")[int(t * 7) % 2] if t < .9 else "sad", scale=.86); lock(HX + 1.5, 0, sh=.25)(t, T)
    act("franklin", HX - 2.5, -1.2, 20, t, dict(aR=(20, 10, 0), aL=(112 + 6 * S_(t, 11), 10, 0), head=(0, 14, 7 * S_(t, 6))), tk(t, "smile")); grip("lkey", "franklin", "L", (-.1, -.3, .60), (0, 14 * S_(t, 8), 20), .5); push(t, T, (HX - 1.0, -16.0, 4.9), (HX - .5, -14.2, 4.6), (HX - .3, 0, 3.9), 44, fstop=8)
@shot("h_dark", 25.14, "shall")
def _(t, T): X["key"] = .35; act("trevor", HX, -.2, 0, t, dict(aL=(4, 2, 0), aR=(4, 2, 0), head=(0, 20 * S_(t, 7), 0)), ("scared", "sad")[int(t * 7) % 2], scale=.86); lock()(t, T); push(t, T, (HX - .5, -5.6, 4.3), (HX - .1, -4.6, 4.25), (HX, 0, 4.2), 44, fstop=3)
@shot("h_alone", 25.80, "shall")
def _(t, T, _w=("trevor",)): act("trevor", HX + .4, 4.8, 0, t, dict(aL=(4, 2, 0), aR=(4, 2, 0), head=(0, 16 * S_(t, 6), 0)), "sad", scale=.86); lock(HX + .4, 5, sh=.5 * (S_(t, 9) > .5))(t, T); at(use("lcat"), (HX - 2.6, 1.4, 0), (0, 0, 24 + 150 * e01(t, .45, .62)), 1.25); push(t, T, (HX - 1.4, -16.5, 4.2), (HX - .9, -15.2, 4.1), (HX - .2, 4, 3.5), 42, fstop=11)
# ============================================================ 7. like, comment, subscribe
cu("i_come", 26.80, "ztow", [(F_, 0, -1.2, 0, "beg", ("shout",)), ("gmom", -2.9, 1.8, 14, "jump", "happy", J_), ("ggran", 2.8, 1.8, -14, "stomp", "angry"), (S__, 0, 9, 0, "idle", "smile", dict(z=-60))], "wide", -4, .4, -.3, lens=46, zoom=.80)
@shot("i_smash", 27.58, "gstage")
def _(t, T, _w=("mikey",)):
    k = e01(t, .0, .20); d = 1 if t > .22 else 0; act("mikey", GS, -.9, 0, t, dict(aL=(170 - 92 * k, 2, 12), aR=(170 - 92 * k, 2, 12), lean=(4 + 16 * k, 0, 0), head=(6, 0, 7 * S_(t, 20)), dz=1.6 * (1 - k) + .25), "shout" if t < .3 else ("goofy", "happy")[int(t * 8) % 2]); btn((GS, -3.6, 0), d * math.exp(-max(0, t - .3) * 4), .95)(t, T)
    if d: sparkle((GS, -5.4, 3.0), t, 14, 2.0, 3, 1.5); confetti((GS, -4, 6), t - .2, 30, 6, 5)
    push(t, T, (GS - 1.8, -15.4, 5.0), (GS - .6, -13.4, 4.6), (GS, -2, 3.7), 46, fstop=8, hit=[(.22, 1.2)])
cu("i_huss", 28.28, "ztow", [(F_, 0, -.6, 0, "jump", ("shout",), dict(aR=(150, 8, 0))), (M_, -2.4, 1.2, 12, "jump", "goofy", J_), ("gk2", 2.9, 1.6, -12, "jump", "happy", J_)], "full", 4, .6, .9, hsign(), 44, 9, .90, c=(KX - .7, -6, 0))
@shot("i_lock", 29.11, "shall")
def _(t, T, _w=("ggran", "trevor")): act("trevor", HX + 1.9, 1.0, 0, t, dict(aL=(4, 2, 0), aR=(4, 2, 0), head=(0, 0, 8 * S_(t, 11))), ("happy", "smile")[int(t * 7) % 2], scale=.86); lock(HX + 1.9, 1.2, sh=.4)(t, T); act("ggran", HX - 2.0, -.6, 14, t, G_["hips"](t), "angry"); at(use("lcat"), (HX - .1, -3.2, 0), (0, 0, -4), 1.35); push(t, T, (HX - .8, -15.4, 4.4), (HX - .3, -13.4, 4.0), (HX, 0, 3.5), 44, fstop=9)
cu("i_sub", 29.87, "gstage", [(F_, -1.6, 0, 8, "jump", ("happy",), dict(aL=(14, 12, 0))), (S__, 1.6, 0, -8, "jump", "happy", dict(aR=(14, 12, 0)))], "mid", -4, .4, .1, conf((GS, -4, 7), 30, 7, 5, .2), zoom=.84)
cu("i_loop", 30.76, "ztow", HOOK, "wide", 4, .6, .1, board(0), 48, 9, .97, 1.15)
