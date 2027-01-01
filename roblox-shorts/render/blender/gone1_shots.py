# In this town, when you get embarrassed, you disappear: 99.4 s to the one Adam take (film times = words + the pauses of gone_mix.py); a cut about every second
import os, gone_world as GW, sold_new, sold_space, real_sets
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(sold_new.__file__)), "sold1_shots.py")).read(), "sold1_shots.py", "exec"), globals())
from gone_world import GX, GS, GL, van, whole
SHOTS.clear(); _E0 = EACH; _a0 = act
_F = _t("shout", "yell", "angry", "annoyed", "happy", "confused", "dead", "smile", "goofy") + ("scared", "panic", "awe", "grin", "blank", "sad")
for _k in ("mikey", "trevor", "franklin", "sophia"): FACES[_k] = _F
for _k in ("peterson", "gfinch", "gprin", "gmail", "glady", "gk1", "gk2", "gk3", "gk4", "gk5"): FACES[_k] = _t("happy", "goofy", "smile") + ("scared", "panic", "awe", "grin", "dead", "blank", "confused")
def act(who, x, y, rot, t, pose=None, face="neutral", **k):
    if isinstance(face, str) and face.endswith("+t") and face not in FACES[who]: face = face[:-2]
    return _a0(who, x, y, rot, t, pose, face, **k)
def EACH(*a):
    _E0(*a); whole(); bpy.context.scene.eevee.shadow_pool_size = os.environ.get("POOL", "512")
    if "gtab" in X: X["gtab"].location = (GX, -7, 0)
    if "gbd1" in X: X["gbd1"].location.z = -60; X["gbd0"].location.z = 7.0
    if "z_isl" in X:
        for n in ("bus", "zbench"):
            for o in bpy.data.objects:
                if o.name == n and o.parent is X["z_isl"]: o.location.z = -60
# ------------------------------------------------------------ gestures: what the hands do while somebody talks
S_ = lambda t, f, p=0: SN_(t * f + p)
G_ = dict(
 idle=lambda t: dict(aL=(12, 12, 0), aR=(12, 12, 0), head=(0, 0, 4 * S_(t, 5))), dead=lambda t: dict(aL=(6, 6, 0), aR=(6, 6, 0), head=(6, 0, 1.5 * S_(t, 38))),
 talk=lambda t: dict(aL=(52 + 16 * S_(t, 11), 26, 0), aR=(52 + 16 * S_(t, 11, 1.7), 26, 0), head=(0, 6 * S_(t, 5), 6 * S_(t, 8))), point=lambda t: dict(aR=(92 + 8 * S_(t, 15), 4, 0), aL=(16, 14, 0), head=(2, 0, 6 * S_(t, 9)), lean=(8, 0, 0)), pointL=lambda t: dict(aL=(92 + 8 * S_(t, 15), 4, 0), aR=(16, 14, 0), head=(2, 0, 6 * S_(t, 9)), lean=(8, 0, 0)),
 out=lambda t: dict(aL=(56, 46, 0), aR=(56, 46, 0), head=(-6, 0, 7 * S_(t, 22))), up=lambda t: dict(aL=(156 + 10 * S_(t, 25), 30, 0), aR=(156 - 10 * S_(t, 25), 30, 0), head=(-8, 0, 6 * S_(t, 32))), head=lambda t: dict(aL=(148, -14, 0), aR=(148, -14, 0), head=(4, 10 * S_(t, 13), 5 * S_(t, 17)), lean=(4, 0, 4 * S_(t, 11))),
 beg=lambda t: dict(aL=(84 + 6 * S_(t, 14), 0, 26), aR=(84 + 6 * S_(t, 14), 0, 26), head=(-8, 0, 6 * S_(t, 7)), lean=(10, 0, 0)), wave=lambda t: dict(aL=(150, 26 + 22 * S_(t, 16), 0), aR=(16, 12, 0), head=(0, 4, 9 * S_(t, 7))), waveR=lambda t: dict(aR=(150, 26 + 22 * S_(t, 16), 0), aL=(16, 12, 0), head=(0, -4, 9 * S_(t, 7))),
 think=lambda t: dict(aR=(118, 0, 24 + 4 * S_(t, 10)), aL=(24, 18, 0), head=(2, 10, 8 * S_(t, 3.5))), proud=lambda t: dict(aL=(30, 48, 0), aR=(30, 48, 0), head=(-8, 0, 6 * S_(t, 8)), lean=(-5, 0, 0)), show=lambda t: dict(aR=(100 + 6 * S_(t, 9), -6, 0), aL=(18, 12, 0), head=(0, -8, 8 * S_(t, 7))), both=lambda t: dict(aL=(70, 0, 20), aR=(70, 0, 20), head=(6, 0, 7 * S_(t, 7))),
 scare=lambda t: dict(aL=(74, -6, 14), aR=(74, -6, 14), head=(-4, 0, 4 * S_(t, 40)), lean=(-6, 0, 0), dx=.03 * S_(t, 44)), stomp=lambda t: dict(aL=(40 + 60 * abs(S_(t, 11)), 26, 0), aR=(40 + 60 * abs(S_(t, 11, 1.57)), 26, 0), lL=(26 * max(0, S_(t, 11)), 0, 0), lR=(26 * max(0, -S_(t, 11)), 0, 0), head=(-4, 0, 8 * S_(t, 11)), dz=.16 * abs(S_(t, 11))), jump=lambda t: dict(aL=(158, 26, 0), aR=(158, 26, 0), head=(-6, 0, 8 * S_(t, 12)), dz=.6 * abs(S_(t, 8.4))),
 bow=lambda t: dict(aL=(-16, 8, 0), aR=(70, 0, 34), lean=(30 * abs(S_(t, 6)), 0, 0), head=(12 * abs(S_(t, 6)), 0, 0)), hips=lambda t: dict(aL=(30, 52, 0), aR=(30, 52, 0), head=(4, 9 * S_(t, 8), 0), lean=(6, 0, 0)), low=lambda t: dict(aL=(26, -4, 14), aR=(26, -4, 14), head=(18, 0, 5 * S_(t, 8)), lean=(8, 0, 0)), look=lambda t: dict(aL=(10, 12, 0), aR=(128, 0, 20), head=(-16, 0, 6 * S_(t, 5))), belly=lambda t: dict(aR=(56 + 12 * abs(S_(t, 14)), -4, 34), aL=(12, 14, 0), head=(4, 0, 9 * S_(t, 6))))
LS = {"close": (8.6, .06), "mid": (12.0, -.12), "wide": (15.5, -.4), "tight": (6.6, .12), "full": (19.0, -1.1)}
BASE = dict(ztow=(KX, -6, 0), gcaf=(GX, -3, 0), gstage=(GS, -2.5, 0), gclass=(GL, -.5, 0), shall=(HX, 0, 0)); CAF, AUD = (GX - 2, -5.1, 0), (GS, -12.5, -3.3)
def yard(t): tow(h=0, hook=300, ship=-900); X["z_cat"].location = (5.0, -7.6, 0)
def cu(name, t0, set, cast_, size="mid", az=0, h=.4, look=0.0, ex=None, lens=50, fs=None, zoom=.88, key=None, c=None, pre=None, hit=None, side=-.35):
    """one shot. cast_: [(who, dx, dy, turn, gesture, face or (sec, face, face2), {z, scale, wear, van: (mode, f(t)), anything of the pose})] around a point c; the camera circles it by az degrees"""
    cx, cy, cz = c or BASE[set]; D, dz = LS[size]; ca, sa = CO_(rad_(az)), SN_(rad_(az)); zt = cz + 4.45 + dz + look
    def shot_(t, T, _w=eval("lambda: (" + "".join(repr(a[0]) + "," for a in cast_) + ")"), _x=ex, _p=pre):
        if set == "ztow": yard(t)
        if _p: _p(t, T)
        if key: X["key"] = key
        for i, a in enumerate(cast_):
            w, dx, dy, rot, g, f = a[:6]; p = dict(G_[g](t + i * .37)); q = dict(a[6]) if len(a) > 6 else {}
            if set == "gcaf" and "lL" in q: q["lL"] = q["lR"] = (34, 0, 0)
            z = q.pop("z", 0); sc_ = q.pop("scale", None); wr = q.pop("wear", ()); vn = q.pop("van", None); p["dz"] = p.get("dz", 0) + (pop(t) if i == 0 else 0); p.update(q)
            ff = f if isinstance(f, list) else tk(t + i * .06, *(f if isinstance(f, tuple) else (f,))) if isinstance(f, tuple) else f
            r = act(w, cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, rot + az, t, p, ff, z=cz + z, scale=sc_, wear=wr)
            if vn:
                k = vn[1](t) if callable(vn[1]) else vn[1]; van(w, k, vn[0])
                if vn[0] in ("up", "back") and 0 < k < 1: sparkle((r.root.location.x, r.root.location.y - .9, cz + z + 5.6 * k), t, 7, 1.5, 3, 1.2)
        if _x: _x(t, T)
        P = lambda k, s_: (cx + D * k * sa + s_ * ca, cy - D * k * ca + s_ * sa, zt + h)
        push(t, T, P(1.0, side), P(zoom, .0), (cx, cy, zt), lens, fstop=fs or (3 if size not in ("wide", "full") else 7), **(dict(hit=hit) if hit else {}))
    SHOTS.append(dict(name=name, t0=t0, set=set, mood=SETMOOD[set], f=shot_))
def many(*fs_): return lambda t, T: [f(t, T) for f in fs_]
def on(n, p, rot=(0, 0, 0), s=1.0): return lambda t, T: at(use(n), p, rot, s)
def hold_(n, who, side="R", off=(0, -.45, .2), rot=(0, 0, 0), s=1.0): return lambda t, T: grip(n, who, side, off, rot, s)
def go(t0=.1, d=.30): return lambda t: e01(t, t0, t0 + d)
def smoke(p, t0=.1, s=1.5): return lambda t, T: [puff((p[0] + dx, p[1] - .6, p[2] + dz), t - t0 - .03 * i, s) for i, (dx, dz) in enumerate(((0, 2.2), (-.9, 3.4), (.9, 3.2), (0, 4.6)))]
def notab(t, T): X["gtab"].location.z = -60
TR, GH = dict(wear=("tree",)), dict(van=("ghost", 1.0)); SIT_ = dict(lL=(86, 0, 0), lR=(86, 0, 0), z=-.05); SG = {**SIT_, **GH}
F_, T_, M_, S__ = "franklin", "trevor", "mikey", "sophia"
def others(face="awe", look=1):  # the lunch crowd at the other tables
    def f(t, T, _w=("gk1", "gk2", "gk3", "gk4", "gk5")):
        for i, (w, x, y, hy) in enumerate((("gk1", -8.4, 4.3, 34), ("gk2", 8.4, 4.3, -34), ("gk3", -11, 4.3, 40), ("gk4", 11, 4.3, -40), ("gk5", 13.6, 4.3, -44))): act(w, GX + x, y, 0, t, dict(lL=(86, 0, 0), lR=(86, 0, 0), aL=(50 + 8 * S_(t, 7, i), 10, 0), aR=(50, 10, 0), head=(0, hy * look, 4 * S_(t, 4, i))), face, z=-.05)
    return f
def crowd(f="happy", clap=1, skip=()):  # the first row of seats
    def g(t, T, _w=("gk1", "gk2", "gk3", "gk4", "gk5")):
        for i, (w, x) in enumerate((("gk1", 2.9), ("gk2", 5.8), ("gk3", -8.7), ("gk4", 8.7), ("gk5", 11.6))): w in skip or act(w, GS + x, -12.5, 180, t, dict(lL=(86, 0, 0), lR=(86, 0, 0), aL=(78, -4, 20 + 16 * clap * S_(t, 20, i)), aR=(78, -4, 20 + 16 * clap * S_(t, 20, i)), head=(-6, 0, 7 * S_(t, 9, i)), dz=.08 * abs(S_(t, 11, i)) * clap), f, z=-3.35)
    return g
# ============================================================ 1. the rule
STARE = [("gk1", -2.15, 3.0, 30, "scare", "awe"), ("gk3", -3.5, 5.6, 36, "point", "awe"), ("gk2", 2.15, 3.0, -30, "pointL", "goofy"), ("gk4", 3.5, 5.6, -36, "scare", "awe")]
cu("a_hook", 0.0, "gcaf", [(F_, 0, 0, 4, "out", ("panic",), dict(van=("side", lambda t: .46 + .03 * S_(t, 9))))] + STARE, "wide", -4, .9, -.55, notab, 54, 9, .86, 1.15)
cu("a_face", 0.76, "gcaf", [(F_, 0, 0, -8, "head", (.45, "scared", "panic"), dict(van=("side", lambda t: .34 + .10 * t)))] + STARE[:3], "close", 10, .3, 0, notab, 50, 3)
cu("a_gone", 1.62, "gcaf", [(F_, 0, 0, 0, "up", "panic", dict(van=("up", go(.12, .42))))] + [(w, x * 1.05, y, r, "scare", "awe") for w, x, y, r, g, f in STARE], "wide", 0, .6, -.5, many(notab, smoke((GX, -3, 0), .34)), 50, 8, .9)
cu("b_burp", 2.60, "gclass", [("peterson", 0, 2.6, 4, "belly", [(0, "goofy"), (.30, "panic"), (.62, "awe")], dict(lean=(-6, 0, 0)))], "mid", -8, .4, -.1, c=(GL, -.5, 0), hit=[(.32, .8)])
def desks(f): return lambda t, T, _w=("gk1", "gk2", "gk3", "gk4"): [act(w, GL + x, -7.7 + (0 if i % 2 else 0), 0, t, dict(lL=(86, 0, 0), lR=(86, 0, 0), aL=(90, 0, 20), aR=(90 + 30 * S_(t, 14, i), 0, 10), head=(-4, 14 * S_(t, 6, i), 8 * S_(t, 9, i)), dy=0), f, z=-.05) for i, (w, x) in enumerate((("gk1", -7.5), ("gk2", -2.5), ("gk3", 2.5), ("gk4", 7.5)))]
@shot("b_kids", 3.38, "gclass")
def _(t, T, _w=("gk2", "gk3")):
    for i, (w, x) in enumerate((("gk2", -1.6), ("gk3", 1.6))): act(w, GL + x, -3, (14, -14)[i], t, G_[("scare", "head")[i]](t), ("awe", "scared")[i])
    push(t, T, (GL - .6, -14.5, 5.2), (GL, -12.8, 5.0), (GL, -3, 4.3), 50, fstop=3)
cu("b_van", 3.92, "gclass", [("peterson", 0, 2.6, 0, "scare", "panic", dict(van=("up", go(.06, .30))))], "mid", 6, .4, -.3, smoke((GL, 2.1, 0), .22))
@shot("b_where", 4.40, "gclass")
def _(t, T, _w=("gk1", "gk2", "gk4")):
    for i, (w, x, y) in enumerate((("gk1", -3.0, 1.2), ("gk2", 0.3, .2), ("gk4", 3.4, 1.4))): act(w, GL + x, y, (30, 0, -30)[i] + 20 * S_(t, 7, i), t, G_[("look", "think", "low")[i]](t), ("confused", "blank", "confused")[i])
    push(t, T, (GL - 1.5, -15, 5.6), (GL - .6, -13.2, 5.4), (GL, 1, 4.6), 46, fstop=5)
def thu(t, T): X["gbd1"].location.z = 7.0; X["gbd0"].location.z = -60
cu("b_thu", 5.06, "gclass", [("peterson", 0, 2.6, 0, "waveR", "goofy", dict(van=("back", go(.10, .30))))], "mid", 0, .5, .15, thu, 46)
# ============================================================ 2. Mikey
cu("c_mikey", 5.96, "shall", [(M_, 0, 0, -6, "proud", [(0, "goofy"), (.5, "grin")]), (T_, -2.2, 3.2, 20, "hips", "annoyed"), (F_, 2.2, 3.2, -20, "think", "confused")], "mid", 8)
cu("c_never", 6.86, "shall", [(M_, 0, 0, 8, "jump", ("goofy",))], "wide", -10, .2, -.5, lens=46)
cu("c_once", 7.56, "shall", [(M_, 0, 0, 0, "dead", "grin", dict(head=(0, 0, 10)))], "tight", 4)
cu("c_call", 8.16, "shall", [("gprin", .9, .6, -16, "hips", "dead"), (M_, -2.0, -.4, 34, "waveR", ("happy",))], "mid", -6, .5, .1)
cu("c_mom", 8.90, "shall", [(M_, 0, 0, 16, "both", ("happy",), dict(aL=(86, 26, 0), aR=(86, 26, 0)))], "close", -12, key=1.1)
cu("c_twice", 9.44, "shall", [("gprin", .55, .6, 0, "dead", [(0, "blank"), (.3, "dead")]), (M_, -.75, -.25, 60, "beg", "happy", dict(aL=(88, -8, 20), aR=(88, -8, 20), lean=(4, 0, 0)))], "mid", 0, .5, .1, zoom=.72)
cu("c_stare", 10.02, "shall", [("gprin", 0, 0, 0, "dead", "dead", dict(head=(4, 0, 0)))], "tight", 0, .2, .55, zoom=.78)
cu("c_grin", 10.86, "shall", [(M_, 0, 0, 0, "dead", [(0, "goofy"), (.42, "grin")], dict(head=(0, 0, 14), aR=(150, 18, 0)))], "close", -6, zoom=.70)
# ============================================================ 3. Sophia
cu("d_me", 11.66, "shall", [(F_, 0, 0, 6, "point", ("annoyed",), dict(aR=(60, 0, 40)))], "close", -10)
cu("d_v1", 12.34, "shall", [(F_, 0, 0, -10, "scare", "panic", dict(van=("up", go(.14, .26))))], "mid", 14, ex=smoke((HX, 0, 0), .28))
cu("d_v2", 12.86, "gcaf", [(F_, 0, 0, 10, "head", "scared", dict(van=("up", go(.14, .26)))), ("gk1", 2.1, 3.0, -40, "point", "goofy")], "mid", -12, ex=many(notab, smoke((GX, -3, 0), .28)))
cu("d_soph", 13.44, "shall", [(S__, 0, 0, 8 , "idle", "smile", dict(aR=(20, 10, 0), aL=(24, 40, 0)))], "close", -8, .1, key=1.15, zoom=.80)
cu("e_wave", 14.42, "shall", [(S__, 0, 0, 0, "waveR", "happy")], "mid", 10)
cu("e_see", 15.06, "shall", [(F_, 0, 0, 0, "dead", [(0, "awe"), (.3, "smile")])], "tight", -6)
cu("e_back", 15.72, "shall", [(F_, 0, 0, 0, "waveR", ("happy",), dict(aR=(156, 34, 0), dz=.1))], "mid", 8)
cu("e_then", 16.56, "shall", [(F_, -1.2, 0, 10, "waveR", [(0, "happy"), (.34, "blank"), (.6, "scared")]), ("gk2", 1.9, 3.4, 0, "waveR", "grin")], "mid", -4, .6)
cu("e_guy", 17.34, "shall", [("gk2", 0, 0, 0, "wave", ("goofy",), dict(aR=(150, 30, 0)))], "close", 6)
cu("e_gone", 18.00, "shall", [(F_, 0, 0, 0, "dead", "dead", dict(van=("up", go(.16, .34)))), ("gk2", 2.1, 3.2, -20, "waveR", [(0, "grin"), (.55, "blank")])], "mid", 0, ex=smoke((HX, 0, 0), .30))
cu("f_tue", 19.02, "shall", [(F_, -1.7, 0, 44, "low", "scared"), (S__, 1.7, .4, -36, "idle", "smile")], "mid", 0, .5)
cu("f_hi", 19.96, "shall", [(F_, 0, 0, 20, "proud", ("grin",), dict(aR=(70, 0, 30)))], "close", -8, key=1.15)
cu("f_but", 21.08, "shall", [(F_, 0, 0, 20, "scare", [(0, "blank"), (.34, "scared")])], "tight", 12)
cu("f_lunch", 21.70, "shall", [(F_, -1.5, 0, 30, "show", ("goofy",), dict(aR=(84, 0, 0), aL=(84, 0, 0))), (S__, 1.9, .8, -36, "idle", "confused")], "mid", -4, .5, ex=lambda t, T: grip("gtray", "franklin", "R", (.55, -.55, .1), (0, 0, 10), .8))
@shot("f_gone", 22.56, "shall")
def _(t, T, _w=("franklin", "sophia")):
    k = e01(t, .14, .46); act("franklin", HX - 1.5, 0, 30, t, dict(aL=(84, 0, 0), aR=(84, 0, 0), head=(6, 0, 4 * S_(t, 30))), "panic"); van("franklin", k); act("sophia", HX + 1.9, .8, -36 + 10 * k, t, G_["idle"](t), "awe" if t > .4 else "confused"); q = max(0, t - .42); z = max(.02, 2.5 - 16 * q * q); at(use("gtray"), (HX - 1.1, -1.5, z + .25 * abs(S_(q, 16)) * math.exp(-5 * q) * (z < .1)), (0, 40 * min(1, q * 3) * (z > .1), 10), .8); smoke((HX - 1.5, 0, 0), .3)(t, T)
    push(t, T, (HX - .6, -12.5, 4.9), (HX, -11, 4.6), (HX, 0, 3.7), 50, fstop=5)
# ============================================================ 4. the empty chair, and Mr. Finch
cu("g_alone", 23.62, "gcaf", [(F_, 0, 0, 0, "low", "sad", {**SIT_, "aL": (64, 0, 14), "aR": (64, 0, 14)})], "wide", 0, 1.4, -.5, others("happy", 0), 44, 8, .86, c=(GX, -5.1, 0))
cu("g_chair", 24.90, "gcaf", [(F_, -2, 0, 24, "think", "sad", {**SIT_, "head": (4, 26, 0)})], "mid", 16, 1.1, -1.0, others("happy", 0), 50, 6, .80, c=(GX + .7, -5.1, 0))
@shot("h_cal", 26.34, "shall")
def _(t, T):
    at(use("gcal"), (HX, 0, 4.5), (0, 2 * S_(t, 3), 0)); n = min(6.99, t / .17)
    for i, D in enumerate(X["gx"]): D.scale = (max(.001, back(max(0, min(1, (t - .1 - .15 * i) / .14)))),) * 3
    push(t, T, (HX - 1.0, -12.4, 5.0), (HX + .2, -9.6, 4.5), (HX, 0, 4.4), 48, fstop=5)
cu("h_fear", 27.36, "shall", [(F_, 0, 0, 0, "head", "scared")], "close", -8)
def busy(x=-1.5, y=-.9): return on("gbus", (KX + x, y, 0))
cu("h_87", 28.10, "ztow", [("gfinch", 0, 0, 6, "proud", ("happy",))], "close", -14, .3, .1, busy(-1.5), 44, 4)
cu("h_pants", 29.16, "ztow", [("gfinch", 0, 0, 0, "dead", [(0, "smile"), (.28, "blank"), (.62, "panic")], dict(head=(26, 0, 0)))], "full", 0, .2, -.6, busy(), 52, 9, .74)
cu("h_hid", 30.40, "ztow", [("gfinch", 1.6, .6, 0, "scare", "panic", dict(van=("up", go(.60, .36))))], "wide", 6, .2, -1.0, many(busy(), on("gstop", (KX + 1.5, -6.6, 0)), smoke((KX + 1.5, -5.6, 0), .78)), 48, 8, c=(KX + 1, -6, 0))
@shot("h_never", 31.46, "ztow")
def _(t, T): yard(t); busy()(t, T); at(use("gstop"), (KX + 1.5, -6.6, 0)); X["z_cat"].location = (-1.1, -7.2, 0); X["wind"] = 20; push(t, T, (KX + 3.5, -20, 3.2), (KX + 2.6, -18, 3.0), (KX + 1.0, -5, 3.0), 44, fstop=9)
@shot("h_bus", 32.48, "ztow")
def _(t, T): yard(t); busy()(t, T); push(t, T, (KX + 2.4, -14.6, 4.6), (KX + 1.2, -10.2, 4.4), (KX + .7, -3, 4.3), 46, fstop=6)
# ============================================================ 5. the play
def trees(t, T, _w=("gk5", "gk3")): act("gk3", GS - 6.6, 1.8, 14, t, G_["waveR"](t), "happy"); act("gk5", GS + 6.6, 1.8, -14, t, G_["proud"](t), "grin")
@shot("i_play", 33.70, "gstage")
def _(t, T, _w=("franklin", "gk3", "gk5")): act("franklin", GS, 0, 0, t, G_["out"](t), "scared", wear=("tree",)); trees(t, T); crowd("happy", 0)(t, T); push(t, T, (GS - 2.5, -25.5, 6.4), (GS - 1.2, -22.5, 5.6), (GS, 0, 4.6), 36, fstop=11)
cu("i_tree", 34.88, "gstage", [(F_, 0, 0, 0, "dead", "dead", {**TR, "aL": (30, 70, 0), "aR": (30, 70, 0)})], "wide", 6, .1, -.6, trees, 46)
cu("i_line", 35.50, "gstage", [(F_, 0, 0, 6, "point", ("grin",), {**TR, "aR": (150, 10, 0)})], "close", -10)
cu("i_look", 36.44, "gstage", [(F_, 0, 0, 0, "look", "smile", {**TR, "head": (4, 14, 0)})], "close", 12)
ROW = [(M_, -2.9, 0, 0, "idle", "goofy", {**SIT_, "head": (6, 34, 0)}), (T_, -5.8, 0, 0, "idle", "annoyed", SIT_)]
ROW = [(w, -x, y, r, g, f, e) for w, x, y, r, g, f, e in ROW]
cu("i_seat", 37.20, "gstage", ROW, "mid", 180, .9, .1, crowd("happy", 0), 44, 6, .70, c=(GS, -12.5, -3.3))
cu("i_say", 38.06, "gstage", [(F_, 0, 0, 0, "scare", [(0, "scared"), (.30, "panic")], TR)], "close", 0, zoom=.8)
cu("i_iam", 38.76, "gstage", [(F_, 0, 0, 0, "out", ("scared",), TR)], "tight", -8)
cu("i_meat", 39.38, "gstage", [(F_, 0, 0, 0, "up", ("shout",), TR)], "mid", 6, hit=[(.05, .7)], zoom=.72)
cu("i_dead", 40.02, "gstage", [(T_, 1.45, 0, 0, "dead", "dead", SIT_), (M_, -1.45, 0, 0, "think", "blank", SIT_)], "mid", 180, .9, .1, crowd("blank", 0), 50, c=(GS - 4.35, -12.5, -3.3))
cu("i_laugh", 40.58, "gstage", [(w, x, y, r, "belly", f2, e) for (w, x, y, r, g, f, e), f2 in zip(ROW, (("happy",), ("goofy",)))], "mid", 180, .9, .3, crowd("happy", 1), 34, 8, c=(GS, -12.5, -3.3))
cu("i_laugh2", 41.22, "gstage", [(T_, 0, 0, 10, "point", ("happy",), SIT_)], "close", 170, .7, 0, crowd("happy", 1), 50, c=(GS - 5.8, -12.5, -3.3))
cu("j_hands", 41.86, "gstage", [(F_, 0, 0, 0, "both", [(0, "awe"), (.5, "panic")], {**TR, "aL": (74, 26, 0), "aR": (74, 26, 0), "head": (16, 0, 0), "van": ("hands", go(.25, .45))})], "close", 0, .5, -.5)
cu("j_arms", 42.94, "gstage", [(F_, 0, 0, 0, "out", "panic", {**TR, "aL": (60, 50, 0), "aR": (60, 50, 0), "van": ("arms", go(.20, .42))})], "mid", -8, .3, -.3)
cu("j_all", 43.84, "gstage", [(F_, 0, 0, 0, "dead", "scared", {**TR, "van": ("up", go(.16, .48))})], "wide", 0, .3, -.5, many(trees, smoke((GS, -2.5, 0), .45)), 46)
# ============================================================ 6. nobody can see him
@shot("k_one", 44.74, "shall")
def _(t, T, _w=("franklin", "gk1", "gk3")):
    act("franklin", HX, 0, 6 * S_(t, 6), t, G_["waveR"](t), "sad"); van("franklin", 1, "ghost")
    for w, x, p in (("gk1", -2.7, 0), ("gk3", 2.7, 1.4)): act(w, HX + x, 4 - 7 * t, 0, t, run(t * .6, p, .6), "happy")
    push(t, T, (HX - .5, -11.5, 5.0), (HX, -10.6, 4.9), (HX, 0, 4.0), 48, fstop=5)
cu("k_two", 45.42, "shall", [(F_, 0, 0, 0, "up", "yell", GH), (M_, -2.6, .6, -50, "think", "blank"), (S__, 9, 9, 0, "idle", "smile", dict(z=-50))], "mid", 8)
def bench(t, T): at(use("gbench"), (HX, .3, 0))
cu("k_sat", 46.02, "shall", [(F_, 0, .3, 0, "scare", [(0, "panic"), (.42, "dead")], SG), (T_, 0, -.5, 0, "proud", "smile", SIT_)], "mid", 12, .3, -.4, bench)
cu("k_sat2", 46.66, "shall", [(T_, 0, -.5, 0, "belly", ("goofy",), SIT_), (F_, 0, .3, 0, "dead", "dead", {**SG, "head": (0, 0, 24)})], "close", -14, .4, 0, bench)
cu("k_six", 47.24, "shall", [(F_, 0, 0, 0, "low", "sad", GH)], "wide", -10, .6, -.5, lens=46)
@shot("k_left", 47.96, "shall")
def _(t, T):
    at(use("gcal"), (HX, 0, 4.5), (0, 0, 0))
    for i, D in enumerate(X["gx"]): D.scale = (1.0 if i < 6 else .001,) * 3
    push(t, T, (HX + 1.2, -9.5, 4.4), (HX + 1.3, -6.6, 3.9), (HX + 1.1, 0, 3.6), 46, fstop=5)
cu("l_sit", 48.90, "gcaf", [(F_, 0, 0, 0, "low", "sad", SG)], "wide", -10, 1.2, -.7, lens=46, c=(GX, -5.1, 0), fs=7)
cu("l_cry", 50.14, "gcaf", [(F_, 0, 0, 0, "low", "sad", {**SG, "head": (14, 0, 6)})], "close", 6, .2, -.1, lambda t, T: sweat(R["franklin"], t, 0, 1, 3), c=CAF)
@shot("l_chair", 51.34, "gcaf")
def _(t, T): X["gcB"].rotation_euler = (0, 0, 0); push(t, T, (GX + 3.4, -14.6, 5.3), (GX + 2.5, -11.8, 4.6), (GX + 2.0, -5.1, 3.0), 50, fstop=5)
cu("l_ok", 51.96, "gcaf", [(F_, 0, 0, 0, "dead", [(0, "blank"), (.36, "awe")], {**SG, "head": (0, 40, 0)})], "close", 14, c=CAF)
cu("l_scr", 52.80, "gcaf", [(F_, 0, 0, 0, "up", ("panic",), SG)], "close", -4, c=CAF, hit=[(.06, 1.0)], zoom=.78)
@shot("l_scr2", 53.68, "gcaf")
def _(t, T):
    X["gcB"].location = (2.0 + .07 * S_(t, 52), 1.9, .34 * abs(S_(t, 12))); X["gcB"].rotation_euler = (0, .10 * S_(t, 44), .12 * S_(t, 37)); X["glB"].location.z = 2.96 + .22 * abs(S_(t, 12, .5)); push(t, T, (GX + 1.0, -14.2, 4.6), (GX + 1.7, -10.0, 3.9), (GX + 2.0, -5.1, 2.9), 48, fstop=5, hit=[(.05, 1.0)])
cu("l_hold", 54.50, "gcaf", [(F_, 0, 0, 0, "scare", [(0, "panic"), (.5, "blank")], {**SG, "head": (-4, 34, 0)})], "mid", 6, .8, -.2, c=(GX, -5.1, 0), lens=46, fs=6)
def soft(a, b): return lambda t: e01(t, a, b)
cu("l_sophia", 55.86, "gcaf", [(S__, 0, 0, 0, "waveR", ("smile",), {**SIT_, "van": ("ghost", 1.0)})], "close", 6, .3, 0, c=(GX + 2, -5.1, 0), zoom=.8, key=1.15)
cu("l_every", 57.06, "gcaf", [(S__, 2, 0, -10, "talk", ("smile",), SG), (F_, -2, 0, 10, "dead", "awe", {**SG, "head": (0, 30, 0)})], "mid", 0, .9, -.3, c=(GX, -5.1, 0), lens=44, fs=7)
cu("l_time", 57.98, "gcaf", [(F_, -2, 0, 0, "low", "sad", SIT_), (S__, 2, 0, -24, "idle", [(0, "smile"), (.45, "awe")], SIT_)], "mid", -8, .9, -.3, c=(GX, -5.1, 0), lens=44, fs=7)
cu("l_emb", 59.00, "gcaf", [(S__, 0, 0, -10, "head", [(0, "scared"), (.4, "panic")], {**SIT_, "aL": (128, -12, 0), "aR": (128, -12, 0)})], "close", -6, c=(GX + 2, -5.1, 0))
cu("l_dis", 59.92, "gcaf", [(S__, 2, 0, -10, "scare", "panic", {**SIT_, "van": ("up", go(.10, .36))}), (F_, -2, 0, 0, "low", "sad", SIT_)], "mid", 8, .9, -.5, smoke((GX + 2, -5.1, 0), .3), c=(GX, -5.1, 0), lens=44, fs=7)
cu("m_whole", 60.66, "gcaf", [(F_, 0, 0, 12, "head", ("awe",), SG)], "tight", 4, c=CAF)
cu("m_play", 61.26, "gstage", ROW + [(S__, 0, 0, 0, "waveR", "happy", SG)], "mid", 180, .9, .1, crowd("happy", 0), 44, 6, .8, c=(GS, -12.5, -3.3))
cu("m_wave", 62.06, "gcaf", [(S__, 0, 0, -14, "show", ("smile",), {**SG, "aR": (60, 0, 30)})], "close", -10, c=(GX + 2, -5.1, 0))
cu("m_you", 63.62, "shall", [(S__, 0, 0, 0, "waveR", ("happy",))], "close", 4, key=1.2, zoom=.74)
cu("m_awe", 64.04, "gcaf", [(F_, 0, 0, 14, "dead", [(0, "blank"), (.14, "awe")], SG)], "tight", -6, c=CAF)
# ============================================================ 7. Mikey's secret
cu("n_stuck", 64.42, "gcaf", [(F_, -1.4, 0, 20, "head", "panic", GH), (S__, 1.4, 0, -20, "out", "scared", GH)], "mid", 0, .5, ex=many(notab, others("happy", 0)), lens=46)
@shot("n_run", 65.86, "shall")
def _(t, T, _w=("franklin", "sophia")):
    for i, (w, x) in enumerate((("franklin", -1.5), ("sophia", 1.5))): act(w, HX + x, 15 - t * 9, 4 * S_(t, 9, i), t, run(t, i * 1.6), ("panic", "happy")[i]); van(w, 1, "ghost")
    X["key"] = 1.6; push(t, T, (HX - 1.0, -7.5, 4.6), (HX - .4, -9.0, 4.7), (HX, 8 - t * 5, 4.0), 52, fstop=6)
cu("n_kid", 66.92, "shall", [(M_, 0, 0, 0, "jump", ("goofy",), dict(aL=(150, 30, 0), aR=(40, 50, 0)))], "wide", 8, .3, -.4, lambda t, T: at(use("gmeat"), hp(R["mikey"], (0, .05, 5.78)), (4 * S_(t, 9), 0, 0), .8), 48)
meat = lambda t, T: at(use("gmeat"), hp(R["mikey"], (0, .05, 5.78)), (4 * S_(t, 9), 5 * S_(t, 7), 0), .8)
cu("n_mikey", 68.02, "shall", [(F_, -1.7, -.6, 30, "beg", "yell", GH), (M_, 1.0, .6, -14, "idle", "blank")], "mid", 4, .5, ex=meat)
cu("n_how", 68.52, "shall", [(S__, 2.15, -.2, -24, "beg", "scared", GH), (M_, 0, .8, 0, "idle", "confused"), (F_, -2.15, -.2, 24, "beg", ("scared",), GH)], "mid", 0, .6, ex=meat, lens=46)
cu("n_said", 69.70, "shall", [(M_, 0, 0, 0, "dead", [(0, "blank"), (.4, "smile")])], "close", -10, .5, .25, ex=meat, zoom=.94)
cu("n_ido", 70.42, "shall", [(M_, 0, 0, 0, "idle", ("smile",), dict(aL=(30, 30, 0), aR=(30, 30, 0)))], "close", 6, .5, .2, ex=meat)
@shot("n_going", 71.40, "shall")
def _(t, T, _w=("mikey", "franklin", "sophia")):
    act("mikey", HX + .2, 1 - 2.2 * t, 0, t, run(t * .55, 0, .6), "grin"); meat(t, T)
    for w, x, r in (("franklin", -2.9, 34), ("sophia", 2.9, -34)): act(w, HX + x, 2.4, r, t, G_["dead"](t), "awe"); van(w, 1, "ghost")
    push(t, T, (HX - .8, -12, 4.8), (HX - .3, -11.4, 4.8), (HX, 0, 4.3), 48, fstop=6)
# ============================================================ 8. day seven
@shot("o_walk", 72.24, "gstage")
def _(t, T, _w=("franklin",)): act("franklin", GS - 7 + 4.6 * t, -1.5, 72 - 50 * e01(t, .9, 1.3), t, run(t * .55, 0, .6), "scared", wear=("tree",)); van("franklin", 1, "ghost"); push(t, T, (GS - 2.5, -16.5, 5.2), (GS - .6, -14, 5.0), (GS - 1.5, -1.5, 4.0), 44, fstop=8)
cu("o_who", 73.40, "gstage", [(T_, 1.45, 0, 0, "think", "confused", SIT_), (M_, -1.45, 0, 0, "look", "goofy", SIT_)], "mid", 180, 1.0, 0, crowd("confused", 0), 46, 6, c=(GS - 4.35, -12.5, -3.3))
cu("o_breath", 74.38, "gstage", [(F_, 0, 0, 0, "low", "scared", {**TR, **GH})], "tight", -4, zoom=.8)
cu("o_hi", 74.94, "gstage", [(F_, 0, 0, 0, "waveR", ("yell",), {**TR, **GH})], "mid", 8, hit=[(.05, .6)])
cu("o_meat", 76.18, "gstage", [(F_, 0, 0, 0, "jump", ("shout",), {**TR, **GH})], "wide", -6, .3, -.3, trees, 48)
cu("o_like", 77.10, "gstage", [(F_, 0, 0, 0, "both", ("shout",), {**TR, **GH, "aL": (96, 20, 0), "aR": (96, 20, 0)})], "close", 4, hit=[(.5, .7)], zoom=.74)
BK = lambda a, b, t0=.05, d=.5: (lambda t: a + (b - a) * e01(t, t0, t0 + d))
@shot("p_shoes", 78.42, "gstage")
def _(t, T, _w=("franklin",)): act("franklin", GS, -2.5, 0, t, G_["low"](t), "awe", wear=("tree",)); van("franklin", BK(0.0, .17, .10, .45)(t), "back"); sparkle((GS, -3.6, .7), t, 9, 1.2, 2, 1.3); push(t, T, (GS - 1.6, -10.4, 1.5), (GS - .8, -8.6, 1.3), (GS, -2.5, .9), 46, fstop=4)
@shot("p_knees", 79.56, "gstage")
def _(t, T, _w=("franklin",)): act("franklin", GS, -2.5, 0, t, G_["low"](t), "awe", wear=("tree",)); van("franklin", BK(.17, .44, .06, .42)(t), "back"); sparkle((GS, -3.6, 1.6 + 1.6 * t), t, 9, 1.3, 2, 1.3); push(t, T, (GS + 1.8, -11.4, 2.5), (GS + 1.0, -10.2, 2.6), (GS, -2.5, 2.0), 46, fstop=5)
@shot("p_hand", 80.42, "gstage")
def _(t, T, _w=("franklin", "sophia")):
    act("franklin", GS - 1.75, -2.5, 8, t, dict(aL=(8, 30, 0), aR=(14, 10, 0), head=(12, 30, 0)), "awe", wear=("tree",)); van("franklin", BK(.44, 1.06, .1, .5)(t), "back"); act("sophia", GS + 1.75, -2.5, -8, t, dict(aR=(8, 30, 0), aL=(14, 10, 0)), "smile"); van("sophia", BK(0, .44, .35, .7)(t), "back"); sparkle((GS, -3.5, 2.3), t, 9, .9, 4, 1.3); push(t, T, (GS - .6, -11.6, 3.5), (GS, -10.0, 3.3), (GS, -2.5, 3.1), 46, fstop=5)
cu("p_there", 81.70, "gstage", [(S__, 1.5, 0, -14, "idle", [(0, "smile"), (.3, "happy")], dict(aR=(8, 24, 0), van=("back", BK(.5, 1.06, .0, .32)))), (F_, -1.5, 0, 14, "idle", "awe", {**TR, "aL": (8, 24, 0), "head": (0, 30, 0)})], "mid", 0, .4, .1, lambda t, T: confetti((GS, -4, 7), t, 26, 2, 5), key=1.15)
@shot("q_all", 82.66, "gstage")
def _(t, T, _w=("franklin", "sophia", "peterson", "gk2", "gk1", "gk3", "gk4")):
    act("franklin", GS - 1.6, -3, 6, t, {**G_["jump"](t), "aL": (12, 26, 0)}, "happy", wear=("tree",)); act("sophia", GS + 1.6, -3, -6, t, {**G_["jump"](t), "aR": (12, 26, 0)}, "happy")
    for i, (w, x, y) in enumerate((("peterson", -5.0, -.6), ("gk2", 5.0, -.6))): act(w, GS + x, y, 14 - 28 * i, t, G_["up"](t), "happy"); van(w, e01(t, .25 + .35 * i, .7 + .35 * i), "back"); smoke((GS + x, y, 0), .3 + .35 * i)(t, T)
    for i, (w, x, y) in enumerate((("gk1", -8.0, -2.6), ("gk3", -3.4, 2.2), ("gk4", 8.0, -2.4))): t > .55 + .28 * i and act(w, GS + x, y, 20 - 20 * i, t, G_["jump"](t + .2 * i), "happy"); smoke((GS + x, y, 0), .5 + .28 * i)(t, T)
    push(t, T, (GS - 2, -23, 6.4), (GS - .6, -19.5, 5.6), (GS, -1.5, 4.3), 38, fstop=11)
cu("q_mail", 84.68, "gstage", [("gmail", 0, 0, 0, "wave", ("happy",), dict(van=("back", go(.02, .26))))], "mid", 8, ex=smoke((GS, -2.5, 0), .08))
cu("q_lady", 85.56, "gstage", [("glady", 0, 0, 0, "up", ("happy",), dict(van=("back", go(.02, .26))))], "mid", -8, ex=many(smoke((GS, -2.5, 0), .08), lambda t, T: grip("gtray", "glady", "R", (-.1, -.3, .5), (0, 8 * S_(t, 11), 0), .7)))
cu("q_finch", 86.38, "gstage", [("gfinch", 0, 0, 0, "dead", [(0, "blank"), (.55, "awe")], dict(van=("back", go(.10, .44))))], "close", 6, .2, ex=smoke((GS, -2.5, 0), .2), zoom=.84)
cu("q_1987", 87.30, "gstage", [("gfinch", 0, 0, 0, "proud", ("happy",), {})], "close", -8, .2, .25, lambda t, T: confetti((GS, -3.5, 7), t, 22, 5, 4))
cu("r_clap", 88.14, "gstage", ROW[:1] + [(T_, 5.8, 0, 0, "up", "happy", SIT_)], "mid", 180, .9, .3, crowd("happy", 1), 34, 8, c=(GS, -12.5, -3.3))
LN = [(F_, -3.6, .8, 12, "jump", "happy", TR), (S__, 3.6, .8, -12, "both", "happy", dict(aL=(78, -4, 30), aR=(78, -4, 30)))]
cu("s_smile", 89.36, "gstage", [("gfinch", 0, 0, 0, "idle", "happy")], "close", 4, .2, .15, zoom=.84)
cu("s_wave", 90.08, "gstage", [("gfinch", 0, 0, 0, "waveR", "happy")] + LN, "close", -6, .3, .2, lens=40)
cu("s_down", 90.78, "gstage", [("gfinch", 0, 0, 0, "dead", [(0, "smile"), (.42, "blank"), (.95, "panic")], dict(head=(30, 0, 0)))], "close", 0, .3, .1, zoom=.94)
cu("s_boxers", 91.50, "gstage", [("gfinch", 0, 0, 0, "scare", "panic", dict(aL=(30, -14, 20), aR=(30, -14, 20), lL=(0, -4, 0)))] + [(w, x * 1.0, y + .6, r, "dead", "blank", e if w == F_ else {}) for w, x, y, r, g, f, e in LN], "wide", 0, .3, -.7, lens=38, zoom=.84)
# ============================================================ 9. like, comment, subscribe
stop = on("gstop", (KX, -7.0, 0))
cu("t_quick", 92.40, "ztow", [("gfinch", 0, .2, 0, "beg", ("panic",))], "wide", -6, .2, -1.3, many(busy(-3.5), stop), 46, 8, .84)
cu("t_pants", 93.68, "ztow", [(M_, 0, 0, 0, "up", ("happy",), dict(aL=(120, 10, 0), aR=(120, 10, 0)))], "mid", 8, .4, .05, lambda t, T: at(use("gpants"), (KX + .0, -7.55, 3.35 + .12 * S_(t, 12)), (8 * S_(t, 9), 7 * S_(t, 7), 0), .74), 46)
cu("t_comment", 94.92, "gstage", [(F_, 0, 0, 0, "point", ("happy",), dict(aR=(88, -10, 10)))], "close", -6, .3, key=1.1)
cu("t_ever", 95.92, "gstage", [(S__, 1.5, 0, -8, "talk", ("happy",), dict(aR=(10, 8, 0))), (F_, -1.5, 0, 10, "proud", "smile", dict(aL=(10, 8, 0)))], "mid", 4, .4, .15)
cu("t_sub", 96.98, "gstage", [(F_, -1.5, 0, 8, "jump", ("happy",), dict(aL=(12, 8, 0))), (S__, 1.5, 0, -8, "jump", "happy", dict(aR=(12, 8, 0)))], "mid", -6, .4, .1)
cu("t_dis", 97.94, "gstage", [(F_, 0, 0, 0, "head", [(0, "happy"), (.35, "scared")], dict(van=("up", lambda t: .42 * e01(t, .20, .8))))], "mid", 0, .3, -.3)
cu("t_loop", 98.84, "gcaf", [(F_, 0, 0, 4, "out", [(0, "scared"), (.3, "panic")], dict(van=("side", lambda t: .46 * e01(t, -.3, .35))))] + STARE, "wide", -4, .9, -.55, notab, 54, 9, .97, 1.15)
