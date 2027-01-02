# In this world, everyone went blind, Part 1, second version: 62.1 s. A normal day -> everybody goes blind -> the town falls apart -> a year later everybody lives blind. From 14 s on it is the first version 5.2 s later, with the moment he sees staged again
import os, blind_town as TN, blind_folk as FK, joints as J, villain_world as VW
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(TN.__file__)), "blind1_shots.py")).read(), "blind1_shots.py", "exec"), globals())
TC, KH = TN.TC, TN.KH; LATE = 5.2
SHOTS[:] = [s for s in SHOTS if s["t0"] >= 14.0 and s["name"] not in ("d_real", "d_before", "d_glass", "d_write", "f_ahead")]
for s in SHOTS: s["t0"] = round(s["t0"] + LATE, 3)
NEWP = ("tbiz", "tgran", "tjog", "tbak", "tkid"); _F2 = ("neutral", "happy", "smile", "awe", "blank", "goofy", "grin", "scared") + b_("smile", "happy", "grin", "awe", "blank", "confused", "scared", "goofy")
for k in NEWP + ("gfinch", "gprin", "gmail", "glady", "gk1", "gk2", "gk3", "gk4", "gk5", "sophia", "franklin", "peterson"): FACES[k] = tuple(dict.fromkeys(tuple(FACES.get(k, ())) + _F2))
HELP.update(eyes=("mikey",))
_E3 = EACH
def EACH(*a):
    _E3(*a); vis = [n for n in VW.SETS if n in F.COL and not F.COL[n].hide_render]
    if vis and "btown" not in vis: only(vis)  # (nothing on show yet: leave it, switching places off and on every frame crashed Blender)
    [J.up(r) for r in R.values() if hasattr(r, "faces") and hasattr(r, "lL")]; [setattr(o, "location", (0, 0, -80)) for o in X.get("mvc", ())]
# speed: no scene update for a hand or a mouth, none for the (unused) rank badges, and the places a shot does not show are left out of the scene
hp = lambda r, p: J.world(r.head) @ V(p); bp = lambda r, p: J.world(r.body) @ V(p); VW.hp, VW.bp = hp, bp
_bd = VW._badges
def _nobadge():
    if X["badges"] or X["fxq"]: return _bd()
    F.COL["ranks"].hide_render = True
VW._badges = _nobadge
def only(cur):
    for c in bpy.context.view_layer.layer_collection.children:
        n = c.name.split(".")[0]
        if (n in VW.SETS or n in ("tn_ok", "tn_bad", "tn_new")) and c.exclude != (n not in cur): c.exclude = n not in cur
def st8(n): X.get("pre") or only(("btown", "tn_" + n)); use("tn_" + n)  # which life of the town
sx = lambda x: x + (1.8 if x > 5.2 else -1.8 if x < -5.2 else 0)  # (the road got wider after the shots were blocked)
def near(x): return KH if abs(x) > 5.2 else 0
STY = dict(walk={}, stroll=dict(half=.56, lift=.10, arms=18, toe=20), brisk=dict(half=.76, arms=36, elbow=24, lean=4), old=dict(half=.36, st=.68, lift=.07, arms=10, elbow=30, toe=12, lean=10, H=1.90), skip=dict(half=.80, st=.52, lift=.30, arms=46, elbow=30, bob=.13), jog=dict(half=.95, st=.40, lift=.42, arms=46, elbow=84, lean=10, bob=.10, toe=40),
 feel=dict(half=.34, st=.70, lift=.07, toe=8, bob=.02, H=1.91, lean=6), blind=dict(half=.50, st=.64, lift=.09, arms=12, toe=18), panic=dict(half=.72, st=.50, lift=.22, arms=10, toe=26, lean=8))
def W(who, x, y, t, v, f="smile", sty="walk", up=1, head=None, ph=None, drift=0, **k):
    """somebody walking: toward the camera (up=1) or away (-1); the feet follow the ground covered. k: pose keys that replace the swing (a bag in the arm, a wave)"""
    sc_ = VW.SCALE.get(who, 1); p = J.gait(v * t / sc_, ph=(len(who) * 3 + ord(who[-1])) * .137 % 1 if ph is None else ph, **STY[sty]); k = {q: (z(t) if callable(z) else z) for q, z in k.items()}; p.update(k)
    if head: p["head"] = tuple(a + b for a, b in zip(p["head"], head(t) if callable(head) else head))
    p["dz"] *= sc_; return act(who, TC + sx(x) + drift * t, y - up * v * t, (0 if up > 0 else 180) + math.degrees(math.atan2(drift, v)) * up, t, p, f, z=near(x), live=False)
def S2(who, x, y, rot, g, f, t, **k): p = dict(GR[g](t)) if isinstance(g, str) else dict(g); p.update(k); return act(who, TC + sx(x), y, rot, t, p, f, z=near(x))  # somebody standing
def hl(n, who, side="R", off=(0, 0, 0), rot=(0, 0, 0), s=1.0, d=1.7):  # a thing in a hand; off is in the person's own directions
    r = R[who]; a = r.root.rotation_euler.z; h = r.hand(side, d); q = r.root.scale.x * s; at(use(n), (h.x + (off[0] * math.cos(a) - off[1] * math.sin(a)) * q, h.y + (off[0] * math.sin(a) + off[1] * math.cos(a)) * q, h.z + off[2] * q), (rot[0], rot[1], rot[2] + math.degrees(a)), q)
def tc(t, T, a, b, tg, lens, fs=8, tg2=None, **k): push(t, T, (TC + sx(a[0]), *a[1:]), (TC + sx(b[0]), *b[1:]), (TC + sx(tg[0]), *tg[1:]), lens, tg2=(TC + sx(tg2[0]), *tg2[1:]) if tg2 else None, fstop=fs, tr=1, **k)
def drive(i, x, y, rz=0): use("mvcar"); X["mvc"][i].location = (TC + x, y, 0); X["mvc"][i].rotation_euler = (0, 0, math.radians(rz))
ARM = dict(bag=dict(aL=(58, -6, 22), eL=62), case=dict(aR=(4, 9, 0), eR=6), news=dict(aL=(52, 2, 16), eL=34, aR=(52, 2, 16), eR=34), cup=dict(aR=(44, 4, 6), eR=72), ball=dict(aL=(34, 12, 0), eL=70), wave=dict(aR=lambda t: (150, 20 + 18 * S_(t, 13), 0), eR=lambda t: 14 + 12 * S_(t, 13, 1)), mail=dict(aR=(56, 4, 6), eR=40), grope=dict(aL=lambda t: (74 + 9 * S_(t, 6), -2 + 9 * S_(t, 4.3), 0), aR=lambda t: (74 - 9 * S_(t, 6), -2 + 9 * S_(t, 5.1), 0), eL=18, eR=18), cane=dict(aR=lambda t: (34, -2 + 11 * S_(t, 6), 0), eR=24), rope=dict(aL=(26, 34, 0), eL=26))
def things(t, w):  # puts the carried things into the hands that hold them
    for q, who in w:
        if q == "bag": hl("h_bag", who, "L", (-.34, -.16, .30), d=1.5)
        elif q == "case": hl("h_case", who, "R", (0, 0, -.06))
        elif q == "news": hl("h_news", who, "L", (-.95, -.25, .45), (-8, 0, 0), 1.05)
        elif q == "cup": hl("h_cup", who, "R", (0, -.20, .16), s=.95)
        elif q == "ball": hl("h_ball", who, "L", (0, -.1, 0), (4 * S_(t, 2.2), 6 * S_(t, 1.7), 0), 1.2)
        elif q == "mail": hl("h_mail", who, "R", (0, -.35, .18), (-20, 0, 0))
def tcane(i, who): a = R[who].root.rotation_euler.z; h = R[who].hand("R", 1.66); at(use(f"cane{i}"), h, (-38, 13 * S_(X.get("abs", 0), 6), math.degrees(a)), .84)
def people(t, f=None):  # the pavement on a normal morning: nine people, nine lives
    g = lambda d: f or d; W("tgran", 7.7, -2.6, t, 1.3, g("smile"), "old", **ARM["bag"]); W("tbiz", 11.3, 1.4, t, 2.6, g("neutral"), "brisk", **ARM["case"]); W("tkid", 9.5, 4.0, t, 2.5, g("happy"), "skip", **ARM["ball"]); W("gk5", 11.2, 8.0, t, 2.0, g("goofy"), "stroll", **ARM["news"]); W("glady", 8.3, 9.0, t, 2.3, g("happy"), "walk", **ARM["cup"])
    W("tjog", 6.9 + 1.0, 21, t, 5.6, g("grin"), "jog"); W("gk2", 10.4, 15.0, t, 2.3, g("smile"), "walk", **ARM["wave"]); things(t, (("bag", "tgran"), ("case", "tbiz"), ("ball", "tkid"), ("news", "gk5"), ("cup", "glady")))
HELP["people"] = ("tgran", "tbiz", "tkid", "gk5", "glady", "tjog", "gk2")
# ------------------------------------------------ a normal day
@shot("a_eyes", 0.0, "btown", "tnew")
def _(t, T): st8("new"); day(.9); W("mikey", 9.4, -3.0, t, .7, [(0, "awe+b"), (.45, "scared+b")], "feel", **ARM["grope"]); tc(t, T, (9.0, -9.6, 5.7), (9.2, -9.0, 5.6), (9.4, -3.4, 5.0), 48, 4)
@shot("a_town", 0.80, "btown")
def _(t, T): st8("ok"); day(.5); people(t); W("sophia", -9.0, 3.0, t, 2.2, "happy", "walk"); W("gk4", -10.8, 9, t, 2.4, "smile", "walk", -1); W("gmail", -8.8, 14, t, 2.1, "smile", "walk"); drive(0, 1.8, -9 + 7 * t, 180); drive(1, -1.8, 30 - 7 * t); tc(t, T, (6.0, -24.5, 10.2), (6.6, -21.0, 8.2), (6.3, 6, 5.4), 29, 12)
@shot("a_walk", 2.05, "btown")
def _(t, T): st8("ok"); day(.7); people(t + 1.0); drive(1, -1.8, 22 - 7 * t); tc(t, T, (9.0, -16.4, 5.2), (9.2, -17.4, 5.0), (9.5, 2, 4.2), 36, 8)
@shot("a_human", 3.46, "btown")
def _(t, T):
    st8("ok"); day(.8); W("gk1", 8.5, -1.4, t, 2.2, "happy", "walk", head=(0, 0, 0), ph=.1, **ARM["wave"]); W("gk3", 11.0, 1.2, t, 2.2, "happy", "walk", ph=.6); W("gmail", 9.3, 6.0, t, 2.3, "smile", "walk", **ARM["mail"]); things(t, (("mail", "gmail"),)); W("gprin", 8.2, 10, t, 2.5, "smile", "brisk"); S2("tbak", 12.3, 4.6, -50, "wave", "happy", t); drive(2, -1.8, 16 - 8 * t); tc(t, T, (9.3, -10.9, 5.1), (9.5, -12.2, 5.0), (9.5, -1, 4.35), 42, 6)
# ------------------------------------------------ and then
@shot("a_blind", 4.60, "btown")
def _(t, T): st8("ok"); day(.9); q = min(t, .42); r = W("franklin", 9.4, -3.4, q, 2.2, [(0, "happy"), (.20, "blank"), (.36, "awe+b")], "walk", **(dict(aL=(20 + 50 * e01(t, .4, .7), 10, 0), aR=(20 + 50 * e01(t, .46, .76), 10, 0)) if t > .4 else {})); W("gk2", 11.2, 3.5, t, 2.1, "smile", "walk"); tc(t, T, (9.9, -10.6, 5.5), (9.6, -10.2, 5.4), (9.4, -4.2, 4.9), 50, 4)
@shot("a_once", 5.50, "btown")
def _(t, T):
    st8("ok"); day(.8)
    for i, (w, x, y, s, a) in enumerate((("tgran", 7.7, -1.8, "old", "bag"), ("tbiz", 11.5, -1.4, "brisk", "case"), ("tkid", 9.7, -4.2, "skip", "ball"), ("glady", 9.3, 3.0, "walk", "cup"), ("gk5", 11.3, 3.4, "walk", None))): h = .12 + .07 * i; W(w, x, y, min(t, h + .1), 2.0, [(0, "smile"), (h, "blank+b"), (h + .26, "scared+b")], s, head=lambda u: (0, 14 * S_(t, 5, i) * (t > h + .2), 0), **(ARM[a] if a else {}))
    things(t, (("bag", "tgran"), ("case", "tbiz"), ("ball", "tkid"), ("cup", "glady"))); tc(t, T, (9.2, -14.2, 5.0), (9.3, -13.2, 4.9), (9.6, -2, 4.0), 41, 7)
@shot("x_car", 6.30, "btown")
def _(t, T):  # nobody is steering any more
    st8("ok"); day(.7); k = min(1, t / .46); drive(0, -1.8 - 3.8 * k ** 1.6, 7.6 - 9.6 * k + .5 * math.exp(-max(0, t - .46) * 9) * (t > .46) , -26 * k)
    if t > .46: X["mvc"][0].rotation_euler = (math.radians(5 * math.exp(-(t - .46) * 7) * math.cos((t - .46) * 22)), 0, math.radians(-26))
    if t > .46: TN_burst(t - .46)
    W("sophia", -9.6, -2.0, t, 1.2, "scared+b", "feel", **ARM["grope"]); W("gk4", -10.4, 5, t, 1.2, "scared+b", "feel", **ARM["grope"]); drive(1, 1.7, 15 - 7 * (1 - math.exp(-t * 2.2)), 14 * e01(t, .1, .7)); tc(t, T, (-1.6, -18.6, 4.0), (-2.2, -17.6, 3.8), (-5.0, -5.0, 2.9), 36, 9, hit=[(.46, .5)])
def TN_burst(t):
    for i, d in enumerate(X["burst"]): a, v, u = i * 2.4, .6 + (i * 37 % 17) / 9, 9 + (i * 53 % 13) / 4; q = t - (i % 24) * .018; z = u * q - 5.6 * q * q if q > 0 else -9; d.location = (TC - 7.9 + v * q * math.cos(a), -5.4 + v * q * SN_(a), KH + z); d.scale = (1, 1, 1.8)
    use("burst")
@shot("x_fall", 7.20, "btown")
def _(t, T):  # everybody walks into everybody
    st8("ok"); day(.75); k = e01(t, .30, .44); u = min(t, .36); W("tbiz", 8.2 + 1.4 * u, -2.2, u, 1.6, "scared+b", "feel", drift=0, **{"aL": (40, 24 + 30 * k, 0), "aR": (40, 24 + 30 * k, 0), "lean": (6 - 22 * k, 0, 0)}); W("gk2", 10.9 - 1.4 * u, -2.5, u, 1.6, "awe+b", "feel", **{"aL": (40, 24 + 30 * k, 0), "aR": (40, 24 + 30 * k, 0), "lean": (6 - 22 * k, 0, 0)})
    W("tkid", 9.5, 2.6, t, 1.0, "scared+b", "feel", **ARM["grope"]); W("glady", 11.2, 5.5, t, 1.1, "scared+b", "feel", **ARM["grope"]); W("gprin", 8.4, 7.5, t, 1.2, "scared+b", "feel", **ARM["grope"]); W("gk1", 10.0, 11, t, 2.4, "scared+b", "panic", **ARM["grope"]); b = max(0, t - .1); at(use("h_ball"), (TC + 11.0 - .5 * b, 2.0, KH + 2.5 + 3.4 * b), (6 * S_(t, 4), 8 * S_(t, 3), 0), .9)
    c = max(0, t - .36); [at(use(n), (TC + sx(x) + vx * c, -3.2 - 1.2 * c, KH + max(.3, 3.0 + 3 * c - 9 * c * c)), (90 * min(1, c * 2), 200 * min(.5, c), 60 * c), 1.1) for n, x, vx in (("h_bag", 9.3, -.6), ("h_case", 9.9, 1.0))]; tc(t, T, (9.3, -14.0, 5.1), (9.5, -12.6, 5.0), (9.6, 0, 4.1), 38, 7)
# ------------------------------------------------ the town falls apart
@shot("a_why", 8.46, "btown", "truin")
def _(t, T): st8("bad"); day(.5); W("gk1", -2.0, -4.6, t, 1.0, "scared+b", "feel", **ARM["grope"]); W("tgran", 8.6, -3.0, t, .8, "scared+b", "feel", **ARM["grope"]); W("gk4", 9.4, 5, t, 1.0, "scared+b", "feel", -1, **ARM["grope"]); W("tbiz", -8.8, 2.5, t, 1.0, "scared+b", "feel", **ARM["grope"]); W("gprin", 1.2, 10.5, t, 1.0, "scared+b", "feel", **ARM["grope"]); tc(t, T, (6.0, -24.5, 10.2), (6.6, -21.0, 8.2), (6.3, 6, 5.4), 29, 12)
@shot("a_part", 9.44, "btown", "truin")
def _(t, T): st8("bad"); day(.95); W("mikey", 9.0, -6.4, t, .9, "confused+b", "feel", **ARM["grope"]); W("sophia", 10.9, 1.0, t, .9, "scared+b", "feel", **ARM["grope"]); tc(t, T, (9.8, -13.6, 5.3), (9.5, -13.6, 5.2), (9.0, -6.8, 4.6), 46, 6)
@shot("a_cat", 10.28, "btown", "truin")
def _(t, T): st8("bad"); day(.95); kat("kcat", (TC + .6, -8.0, .0), -14 + 8 * S_(t, 2.4), 1.35); W("gk2", -2.4, -1.4, t, 1.0, "scared+b", "feel", **ARM["grope"]); W("glady", 3.0, 4.5, t, 1.0, "awe+b", "feel", -1, **ARM["grope"]); tc(t, T, (-1.0, -15.4, 2.5), (-.3, -14.0, 2.3), (.4, -8.0, 2.55), 44, 6)
@shot("x_fix", 11.68, "btown", "tnew")
def _(t, T):  # they start to put it back together, by hand
    X["mood2"] = ("truin", .45); st8("bad"); day(.85); h = 62 + 46 * abs(S_(t, 9)); S2("tbak", 10.6, 4.4, 62, "idle", "smile+b", t, aR=(h + 14, 2, 0), eR=36, aL=(70, 4, 0), eL=10); hl("h_ham", "tbak", "R", (0, -.1, .1), (h - 84, 0, 0))
    W("gmail", 11.6, -2.2, t, 1.0, "smile+b", "blind", aR=(36, 0, 10), eR=54, aL=lambda u: (66 + 7 * S_(u, 5), 6, 0), eL=16); hl("h_rope", "gmail", "R", (-.1, -.45, -.35), (0, 0, 0), 1.35)
    s = 22 * S_(t, 7); S2("sophia", 8.0, -4.0, 8, "idle", "happy+b", t, aL=(44, 2, 20), aR=(34, 0, 14), eL=34, eR=24, lean=(8, 0, s * .3)); hl("h_broom", "sophia", "R", (.2, -.45, .5), (-16, s, 0), .8); tc(t, T, (9.2, -15.6, 5.4), (9.4, -14.2, 5.3), (9.6, -2, 4.0), 37, 7)
# ------------------------------------------------ a year later
def blinds(t): W("tgran", 8.5, -3.4, t, 1.2, "smile+b", "blind", **ARM["rope"]); W("tbiz", 8.5, 1.8, t, 1.5, "smile+b", "blind", **{**ARM["cane"]}); W("glady", 10.6, -.5, t, 1.5, "happy+b", "blind", **ARM["cane"]); W("tkid", 8.5, 6.4, t, 1.6, "happy+b", "blind", **ARM["rope"]); W("gk5", 10.6, 7.5, t, 1.4, "smile+b", "blind", -1, **ARM["cane"]); W("gk2", 8.5, 12, t, 1.5, "smile+b", "blind", **ARM["rope"]); tcane(0, "tbiz"); tcane(1, "glady"); tcane(2, "gk5")
HELP["blinds"] = ("tgran", "tbiz", "glady", "tkid", "gk5", "gk2")
@shot("b_used", 12.98, "btown", "tnew")
def _(t, T): st8("new"); day(.5); blinds(t); W("sophia", -8.5, 0, t, 1.5, "happy+b", "blind", **ARM["cane"]); W("gk4", -8.5, 7, t, 1.5, "smile+b", "blind", **ARM["rope"]); tc(t, T, (6.0, -24.5, 10.2), (6.6, -21.0, 8.2), (6.3, 6, 5.4), 29, 12)
@shot("b_year", 14.12, "btown", "tnew")
def _(t, T): st8("new"); day(.8); blinds(t + .8); tc(t, T, (9.5, -14.0, 4.6), (9.6, -14.9, 4.5), (9.4, 0, 3.8), 37, 7)
@shot("b_normal", 14.90, "btown", "tnew")
def _(t, T):
    st8("new"); day(.85); k = e01(t, .25, .55); h = 60 + 92 * e01(t, 0, .22) - 70 * e01(t, .42, .7); S2("franklin", 8.0 + .6 * k, -2.6, 58, "idle", [(0, "happy+b"), (.85, "confused+b")], t, aL=(h, 0, 0), eL=20, lean=(12 * k, 0, 0)); S2("gk1", 11.6 - .6 * k, -4.8, -58, "idle", [(0, "happy+b"), (.95, "goofy+b")], t, aR=(h, 0, 0), eR=20, lean=(12 * k, 0, 0)); W("gk4", 9.9, 4, t, 1.4, "smile+b", "blind", **ARM["cane"]); tcane(0, "gk4"); tc(t, T, (9.9, -14.8, 5.3), (9.8, -13.8, 5.2), (9.8, -3.4, 4.5), 42, 7)
@shot("b_one", 16.26, "btown", "tnew")
def _(t, T): st8("new"); day(.9); S2("mikey", 9.5, -4, 0, "idle", "smile+b", t, aR=(104, 2, 0), eR=62); W("gprin", 11.3, 5, t, 1.4, "smile+b", "blind", -1, **ARM["cane"]); tcane(0, "gprin"); tc(t, T, (9.0, -11.0, 5.5), (9.3, -10.1, 5.4), (9.5, -4, 4.85), 48, 5)
@shot("b_every", 17.26, "btown", "tnew")
def _(t, T):
    st8("new"); day(.7)
    for i, (w, x, y, r) in enumerate((("tkid", 9.7, -5.8, 0), ("tgran", 7.5, -2.6, 10), ("gmail", 12.0, -2.6, -10), ("gk5", 9.7, .6, 2), ("glady", 12.2, 4.4, -6), ("tbiz", 8.0, 5.6, 4))): S2(w, x, y, r, "drink", "blank+b", t + i * .3); soda(i, w)
    tc(t, T, (9.6, -18.0, 7.4), (9.7, -16.4, 7.1), (9.8, -1, 4.0), 40, 9)
@shot("b_soda", 18.14, "btown", "tnew")
def _(t, T): st8("new"); day(.85); at(use("pile"), (TC + 11.3, -5.2, KH + .02), (0, 0, 20), 1.0); S2("peterson", 9.5, -4.0, 0, "drink", "happy+b", t, lL=(84, -8, 0), lR=(84, -8, 0), dz=-1.15); soda(5, "peterson"); tc(t, T, (10.3, -15.4, 4.9), (9.9, -13.8, 4.6), (9.5, -4.6, 2.9), 43, 7)
# ------------------------------------------------ he sees: the fridge is in front of him the whole time, and so is the writing
@shot("d_real", 29.26, "bmelt")
def _(t, T):  # out of the dark: the real store behind him, empty
    dark(t, ((0, 1), (.66, .06), (.95, 1))); kid(t, [(0, "awe"), (.9, "grin")], -.2, -8.6, 0, 0, head=(-7 * e01(t, 0, .5), 26 * S_(t, 3.1), 3 * S_(t, 2)), aL=(8 + 22 * e01(t, .2, .8), 24, 0), aR=(8 + 22 * e01(t, .3, .9), 24, 0), eL=24, eR=24); push(t, T, (BM - .9, -14.9, 5.3), (BM - .4, -15.4, 5.3), (BM - .05, -8.6, 4.9), 40, fstop=7, tr=1)
@shot("d_before", 30.50, "bmelt")
def _(t, T):  # he starts to cheer, looks up at the glass, and his arms come down by themselves
    dark(t); k = e01(t, .62, 1.05); j = (1 - e01(t, .55, .7)) * abs(S_(t, 10.5)); kid(t, [(0, "grin"), (.60, "blank"), (.95, "scared")], 0, -9.2, 0, 0, aL=(152 - 142 * k, 22 - 14 * k, 0), aR=(152 - 142 * k, 22 - 14 * k, 0), eL=22 * (1 - k), eR=22 * (1 - k), dz=.30 * j, lL=(10 * j, 0, 0), kL=34 * j, kR=34 * j, lR=(10 * j, 0, 0), head=(-4, 0, 7 * S_(t, 10) * (1 - k))); push(t, T, (BM + .2, -16.5, 5.3), (BM + .05, -15.0, 5.15), (BM, -9.2, 4.85), 42, fstop=5, tr=1)
@shot("d_glass", 31.64, "bmelt")
def _(t, T): dark(t); BW.fridge("mfridge", BM); kid(t, "blank", 2.5, -7.6, 0, 0, head=(-4, 12, 0)); push(t, T, (BM + .9, 2.4, 6.3), (BM + .4, .2, 6.0), (BM - .1, FY, 5.0), 36, fstop=11, tr=1)
@shot("d_write", 32.82, "bmelt")
def _(t, T): dark(t, ((0, 1), (.95, .06), (1.25, 1))); BW.fridge("mfridge", BM); push(t, T, (BM + .1, -3.4, 5.8), (BM + .0, -5.0, 5.6), (BM - .05, FY, 5.15), 34, fstop=8)
@shot("f_ahead", 41.92, "bmelt")
def _(t, T): dark(t); BW.fridge("mfridge", BM); kid(t, "blank", -2.05, -7.5, 0, .8); push(t, T, (BM - .2, 1.6, 6.0), (BM + .2, .2, 5.8), (BM + .6, FY, 4.9), 38, fstop=10)
SHOTS.sort(key=lambda s: s["t0"])
