# a short moving test of the Cashier, 10.2 s (times = the dialogue take)
import os, blind_world as BW
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(BW.__file__)), "gone1_shots.py")).read(), "gone1_shots.py", "exec"), globals())
SHOTS.clear(); BM, BX, FY = BW.BM, BW.BX, BW.FY; _E1 = EACH
HELP = {**globals().get("HELP", {}), "kid": ("mikey",)}
def EACH(*a):
    _E1(*a); e = bpy.context.scene.eevee; e.use_raytracing = os.environ.get("RT", "1") == "1"; e.ray_tracing_options.resolution_scale = "2"; e.fast_gi_method = "GLOBAL_ILLUMINATION"
def flick(t, seq): return [v for s, v in seq if t >= s][-1]
def dark(t, seq=((0, 1),)): k = flick(t, seq); BW.lamps("bmelt", k * 1.5); X["key"] = .35 + .65 * k if k > .5 else .10; X["rimk"] = 1.0 if k > .5 else .8
def mon(x, y, rot, t, p=None, reach=None, pole=None, palm=None, scale=1.0, talk=None, z=0, tilt=0):
    """his own way of standing: bent, long arms hanging, always a little sway; talk = [(t0, t1)] when the jaw goes"""
    use("mon"); w = lambda f, a, ph=0: a * S_(t, f, ph); j = 3
    for a, b in talk or (): j = 4 + 11 * abs(S_(t - a, 15)) * (.6 + .4 * S_(t, 7)) if a <= t <= b else j
    q = {"spine": (14 + w(1.3, 1.5), 0, w(.9, 1.2)), "chest": (20 + w(1.3, 2, .6), 0, 0), "neck": (-8, 0, 0), "head": (-20 + w(1.1, 2), tilt + w(.8, 2), w(.7, 3)), "jaw": (j, 0, 0), "armL": (0, 26, 0), "armR": (0, -26, 0), "foreL": (-14, 0, 0), "foreR": (-14, 0, 0)}
    for s in "LR":
        for i in range(1, 5): q[f"f{i}a{s}"] = (w(2.1, 5, i * .7), 0, 0); q[f"f{i}b{s}"] = (w(2.1, 7, i * .7 + .5), 0, 0)
    q.update(p or {}); X["mon"].pose(x, y, rot, q, z, scale, reach, pole, palm)
def stride(t, f=2.6, a=24): s = S_(t, f); return {"legL": (-a * s, 0, 0), "shinL": (a * max(0, S_(t, f, 1.2)), 0, 0), "legR": (a * s, 0, 0), "shinR": (a * max(0, -S_(t, f, 1.2)), 0, 0), "armL": (14 * s, 24, 0), "armR": (-14 * s, -24, 0), "hips": (0, 3 * s, 5 * s)}
ST = dict(aL=(6, 5, 0), aR=(6, 5, 0), head=(0, 0, 0))
def kid(t, face, x=0, y=-9.0, rot=0, sh=0, **k): return act("mikey", BM + x, y, rot, t, {**ST, "dx": sh * .02 * S_(t, 40), **k}, face)
@shot("t_write", 0.0, "bmelt")
def _(t, T): dark(t, ((0, 1), (.62, .06), (.90, 1))); kid(t, "blank", -2.35, -8.2, 176); BW.fridge("mfridge", BM); push(t, T, (BM + .1, -2.6, 5.9), (BM + .05, -3.9, 5.7), (BM - .05, FY, 5.15), 34, fstop=8)
@shot("t_notrev", 1.9, "bmelt")
def _(t, T): dark(t, ((0, 1), (.95, .06), (1.25, 1))); kid(t, [(0, "blank"), (.5, "scared")], -1.05, -9.4, 0, .6); mon(BM + 1.5, 5.0, 4, t, talk=[(.1, 1.5)], tilt=12 * min(1, t / 1.2)); push(t, T, (BM + .1, -19.6, 5.6), (BM + .2, -18.0, 5.7), (BM + .25, 0, 5.9), 38, fstop=11)
@shot("t_face", 3.7, "bmelt")
def _(t, T): dark(t); mon(BM + 1.6, 5.0, 0, t, talk=[(0, .5)], tilt=12 + 10 * min(1, t / .8)); push(t, T, (BM + .6, -3.4, 7.0), (BM + .9, -2.2, 7.3), (BM + 1.6, 3.6, 8.25), 50, fstop=4)
@shot("t_come", 4.9, "bmelt")
def _(t, T): dark(t, ((0, 1), (.9, .06), (1.2, 1), (1.9, .06), (2.2, 1))); kid(t, "scared", -.95, -9.6, 0, 1); st = 0 if t < .9 else 1 if t < 1.9 else 2; y = (1.0, -2.0, -4.4)[st] - 1.1 * (t - (0, .9, 1.9)[st]); mon(BM + (1.7, 1.6, 1.5)[st], y, 6, t, stride(t), talk=[(.1, 2.5)], tilt=10); push(t, T, (BM + .3, -20.2, 5.3), (BM + .25, -18.8, 5.6), (BM + .25, -8, 6.0), 42, fstop=8)
@shot("t_yeah", 7.7, "bmelt")
def _(t, T): dark(t); kid(t, [(0, "blank"), (.18, "scared")], 0, -9.6, 0, 1.4); mon(BM + .55, -6.0, 2, t, {"spine": (30, 0, 0), "chest": (34, 0, 0), "head": (-50, 14, 0)}, tilt=14); push(t, T, (BM - .2, -17.0, 5.0), (BM, -16.2, 5.2), (BM + .1, -9.6, 5.9), 48, fstop=4)
@shot("t_long", 8.6, "bmelt")
def _(t, T):
    dark(t, ((0, 1), (.75, .06), (1.05, 1))); e = F.ez(t / 2.0); kid(t, "scared", -1.0, -9.6, 0, 1.2)
    mon(BM + .75 - .1 * e, -6.3, 2, t, {"spine": (46 + 3 * e, 0, 0), "chest": (36, 0, 0), "neck": (4, 0, 0), "head": (-76 - 3 * e, 0, -20 - 16 * e), "armR": (-10, -40, 0), "armL": (-50, 20, 0)}, talk=[(.15, 2.0)], z=-.9); push(t, T, (BM + .2, -18.2, 5.1), (BM + .1, -17.0, 5.2), (BM + .1, -9.6, 5.1), 50, fstop=6)
@shot("t_hand", 10.8, "bmelt")
def _(t, T):
    dark(t); k = min(1, max(0, (t - .05) / .15)) ** 2; r = kid(t, [(0, "blank"), (.2, "scared")], -.75, -9.6, 0, 1.2, dz=-.16 * max(0, 1 - abs(t - .24) / .12)); p = bp(r, (1.22, .38, 2.16)) + V((0, 0, 2.4 * (1 - k))) if not X.get("pre") else V((BM + .6, -9, 4.6)); mon(BM + 2.0, -5.6, 8, t, {"spine": (36, 0, 0), "chest": (36, 0, 0), "head": (-62, 10, -14), "armR": (20, -20, 0), **{f"f{i}aL": (0, 0, 0) for i in range(1, 5)}, **{f"f{i}bL": (0, 0, 0) for i in range(1, 5)}}, z=-.6, reach=p, pole=V((BM + 7, -4, 9)), palm=((-.25, -1, -.12), (0, -.1, -1))); push(t, T, (BM + .2, -17.4, 5.3), (BM + .1, -16.6, 5.3), (BM + .1, -9.4, 5.0), 48, fstop=6, hit=[(.2, .8)])
@shot("t_warm", 11.9, "bstore")
def _(t, T, _w=("trevor", "mikey")): X["key"] = .8; BW.fridge("bfridge", BX); act("trevor", BX + .9, 4.6, -8, t, G_["wave"](t), "happy"); act("mikey", BX - 1.7, .2, 150, t, {**G_["idle"](t), "head": (0, -18, 0)}, "smile"); push(t, T, (BX - .4, -13.5, 5.6), (BX - .2, -12.0, 5.6), (BX + .3, 3, 5.5), 36, fstop=10)
@shot("t_fri", 12.9, "bstore")
def _(t, T, _w=("mikey",)): X["key"] = .8; BW.fridge("bfridge", BX); act("mikey", BX + 1.5, -9.4, 20, t, G_["waveR"](t), "happy"); push(t, T, (BX + .5, -1.0, 5.6), (BX + .3, -2.2, 5.6), (BX, FY, 5.0), 34, fstop=10)
