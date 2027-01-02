# A short moving test for version 4 of the blind story, 9.4 s: people at human size, one voice for Mikey, mouths on the words, a street in low golden sun, a car that really skids, two friends at a counter
import os, blind_town as TN
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(TN.__file__)), "blind2_shots.py")).read(), "blind2_shots.py", "exec"), globals())
import cartoon as CT; from cartoon import spring, e_, chain, go
SHOTS.clear(); CT.voice(os.environ["VOICE"]); CT.J_STY = STY; SIZE0 = dict(VW.SCALE); HS = .62
FACES["mikey"] = tuple(dict.fromkeys(FACES["mikey"] + CT.kinds("happy+b") + ("happy", "smile", "happy+m3", "happy+m4"))); FACES["trevor"] = tuple(dict.fromkeys(FACES["trevor"] + CT.kinds("happy+b")))
for k in ("gk1", "gk2", "glady", "tkid", "tgran"): FACES[k] = tuple(dict.fromkeys(FACES[k] + ("happy+m3", "happy+m4")))
VW.MOOD["tgold"] = dict(hor="#ffd6a0", top="#3f93ee", amb=.86, sun=("#ffc172", 6.6, (.58, -.52, -.46)), fog=("#ffd9a6", 30, 230, .62), key=("#fff0dc", 1.0), rim=("#ffc878", 2.6))
VW.MOOD["tgold2"] = dict(hor="#ffd6a0", top="#3f93ee", amb=.90, sun=("#ffc172", 6.0, (.72, .46, -.50)), fog=("#ffd9a6", 30, 230, .58), key=("#fff0dc", .8), rim=("#ffc878", 2.4))
_bp3 = VW.build_props
def bp3():
    _bp3()
    if "mvc" not in X: return
    F.CUR[0] = "mvcar"; dk = TN.sol("tcspk", "#3a3f47", .4, metal=.6, var=.05)
    for P in X["mvc"]:
        for w in CT.wheels(P):
            s = 1 if w.location.x > 0 else -1
            for k in range(5): o = TN.box((s * .222, .17 * math.cos(k * 1.2566), .17 * math.sin(k * 1.2566)), (.03, .24, .085), dk, bevel=.01, parent=w); o.rotation_euler = (k * 1.2566, 0, 0)
    F.CUR[0] = None
VW.build_props = bp3
def size(k): [VW.SCALE.__setitem__(w, SIZE0.get(w, 1) * k) for w in list(R)]
def G3(who, x, y, t, v, f="smile", sty="bounce", up=1, ph=None, dx=0.0, **k):  # walks or runs at human size
    s = VW.SCALE.get(who, 1); p = go(abs(v) * t / s, sty, (len(who) * 3 + ord(who[-1])) * .137 % 1 if ph is None else ph); p.update({q: (z(t) if callable(z) else z) for q, z in k.items()}); p["dz"] = p["dz"] * s
    return act(who, TC + x + dx * t, y - up * v * t, (0 if up > 0 else 180) + math.degrees(math.atan2(dx, v)) * up, t, p, f, z=KH if abs(x) > TN.RD else 0, live=False)
def N3(who, x, y, rot, t, p, f): q = {**p}; q["dz"] = q.get("dz", 0) * VW.SCALE.get(who, 1); return act(who, TC + x, y, rot, t, q, f, z=KH if abs(x) > TN.RD else 0)
def C3(t, T, a, b, tg, l0, l1=None, tg2=None, fs=5.6, ez_=True, **k):
    u = CT.ease(.12 + .76 * t / T) if ez_ else t / T; w = lambda p, q: tuple(x + (y - x) * u for x, y in zip(p, q)); p, g = w(a, b), w(tg, tg2 or tg); cam(0, [(0, (TC + p[0], *p[1:]), (TC + g[0], *g[1:]), l0 + ((l1 or l0) - l0) * u)], fstop=fs, arc=0, **k)
def town3(): st8("ok"); size(HS)
# ------------------------------------------------ 1: a perfect morning; from his face out to the whole street
@shot("t_open", 0.0, "btown", "tgold")
def _(t, T):
    town3(); X["key"] = 1.0; h = spring(t, .50, .26) - e_(t, 1.02, 1.35)
    G3("mikey", 8.7, -4.4, t, 1.9, [(0, "happy"), (.74, "happy+m4"), (1.15, "happy+m3")], "bounce", ph=.1, aL=(150 * h + 20 * (1 - h), 8, 0), eL=34 - 20 * h, head=(-3, 26 * e_(t, .35, .6) * (1 - e_(t, 1.1, 1.4)), 0))
    G3("gk1", 11.15, -8.6, t, 2.5, "happy", "bounce", -1, ph=.35, aL=(150 * h + 20 * (1 - h), 8, 0), eL=34 - 20 * h)
    G3("tgran", 11.6, 2.4, t, 1.1, "smile", "old", **ARM["bag"]); hl("h_bag", "tgran", "L", (-.34, -.16, .30), d=1.5); G3("tkid", 9.3, 2.4, t, 3.0, "happy+m3", "sprint", **ARM["ball"]); hl("h_ball", "tkid", "L", (0, -.1, 0), (18, 6 * S_(t, 1.7), 0), 1.3)
    G3("tbiz", 12.9, 6.5, t, 2.1, "neutral", "brisk", **ARM["case"]); hl("h_case", "tbiz", "R", (0, 0, -.06)); G3("glady", 8.9, 9.5, t, 1.7, "happy", "walk", **ARM["cup"]); hl("h_cup", "glady", "R", (0, -.20, .16), s=.95); G3("gk5", 11.0, 13, t, 1.8, "smile", "bounce", aR=ARM["wave"]["aR"]); G3("gk2", -9.5, 3, t, 2.0, "happy", "bounce"); G3("sophia", -11, 8, t, 1.8, "smile", "walk")
    use("mvcar"); CT.drive(X["mvc"][1], lambda u: (2.1, -13 + 15 * u), t, TN.CS, x0=TC); CT.drive(X["mvc"][2], lambda u: (-2.1, 34 - 12 * u), t, TN.CS, x0=TC)
    C3(t, T, (8.5, -8.9, 2.9), (5.4, -20.5, 6.4), (8.7, -4.4, 2.75), 34, 27, (6.6, 0, 3.6), 4)
# ------------------------------------------------ 2: it comes down the street, one after the other, until it reaches him
@shot("t_wave", 1.70, "btown", "tgold")
def _(t, T):
    town3(); X["key"] = 1.0; X["mood2"] = ("tsun", .25 * e_(t, .7, 1.7))
    idle = dict(aL=(14, 8, 0), aR=(14, 8, 0), eL=22, eR=22); grope = lambda a: dict(aL=(76 + 9 * S_(t, 6, a), 6, 0), aR=(70 + 9 * S_(t, 5.1, a), 6, 0), eL=20, eR=26, head=(-8, 16 * S_(t, 3.1, a), 0), lean=(5, 0, 0))
    for i, (w, x, y, r, t0) in enumerate((("gk5", 11.5, 10.5, -10, .34), ("tbiz", 13.0, 6.6, -16, .56), ("glady", 11.0, 3.6, -8, .78), ("gk1", 12.5, .2, -18, 1.0), ("tkid", 10.75, -2.6, -12, 1.20))):
        k = spring(t, t0, .20, .2); N3(w, x, y, r, t, chain((1, idle), (k, dict(head=(-16, 0, 0), lean=(-9, 0, 0), aL=(40, 46, 0), aR=(40, 46, 0), eL=40, eR=40, dz=.10)), (e_(t, t0 + .26, t0 + .5), {**grope(i), "dz": 0})), [(0, "happy"), (t0, "blank"), (t0 + .09, "awe+b"), (t0 + .5, "scared+b")])
    k = spring(t, .62, .26, .1, .2) - e_(t, 1.14, 1.36); j = spring(t, 1.50, .18, .25); g = e_(t, 1.76, 2.0)
    N3("mikey", 8.55, -6.2, 10, t, chain((1, idle), (k, dict(head=(0, 62, 0), lean=(0, 0, 24))), (j, dict(head=(-14, 0, 0), lean=(-8, 0, 0), aL=(34, 50, 0), aR=(34, 50, 0), eL=46, eR=46, dz=.12)), (g, dict(aL=(64, 10, 0), aR=(56, 10, 0), eL=60, eR=60, lean=(2, 0, 0), dz=0))), [(0, "happy"), (.66, "confused+b" if 0 else "blank"), (1.50, "blank"), (1.58, "awe+b")])
    C3(t, T, (9.75, -13.9, 3.9), (9.35, -10.0, 3.25), (9.75, -4.5, 2.45), 36, 42, (8.95, -6.0, 2.85), 5)
# ------------------------------------------------ 3: nobody is steering
def skid(u): k = min(1, u / .86); s = 1 - (1 - k) ** 2.1; return (-2.1 + 5.0 * CT.ease(k * 1.02) + .5 * math.sin(math.pi * k), 15.5 - 20.5 * s)
@shot("t_car", 3.78, "btown", "tgold2")
def _(t, T):
    town3(); X["key"] = .9; use("mvcar"); sl = 34 * e_(t, .22, .62) - 5 * math.exp(-max(0, t - .86) * 7) * math.sin(max(0, t - .86) * 20); p, sp, a = CT.drive(X["mvc"][0], skid, t, TN.CS, slide=sl, x0=TC); P = X["mvc"][0]
    if t > .8: P.rotation_euler.y += math.radians(4.5 * math.exp(-(t - .8) * 6) * math.cos((t - .8) * 19))
    CT.drive(X["mvc"][1], lambda u: (1.9, 30 - 9 * u), t, TN.CS, x0=TC)
    for n in range(14):
        t0 = .22 + n * .05; ag = t - t0
        if 0 <= ag < .45: q, q2 = skid(t0), skid(t0 + .02); h = math.atan2(q2[0] - q[0], q[1] - q2[1]) + math.radians(34 * e_(t0, .22, .62)); u, v = -1.25 * (1 if n % 2 else -1), 3.3; puff((TC + q[0] + u * math.cos(h) - v * math.sin(h), q[1] + u * math.sin(h) + v * math.cos(h), .5), ag, 2.8)
    G3("gk2", 3.3, -9.3, t, .9, "scared+b", "sprint", dx=-4.6, aL=(64, 24, 0), aR=(64, 24, 0), eL=24, eR=24, head=(0, 46, 0)); G3("glady", -7.6, 7.5, t, 2.2, "scared+b", "stagger", **ARM["grope"]); G3("sophia", 8.4, 9.5, t, 2.2, "scared+b", "stagger", **ARM["grope"]); G3("gk4", -4.6, 4.0, t, 3.0, "awe+b", "stagger", dx=-1.6, **ARM["grope"]); G3("gk5", 8.3, 15.0, t, 2.0, "scared+b", "stagger", **ARM["grope"])
    C3(t, T, (-.6, -14.6, 1.7), (.2, -13.6, 2.0), (-.6, 4, 2.3), 27, 27, (1.9, -3, 1.9), 9, hit=[(.84, .35)])
HELP["counter"] = ("trevor", "mikey")
# ------------------------------------------------ 4: two friends at the counter; one action, two cameras
def counter(f):
    size(1); X["key"] = .9; BW.fridge("bfridge", BX); SZ = VW.SCALE; tk, mk = CT.talk("trevor", f), CT.talk("mikey", f)
    wv, dn = spring(f, 4.92, .24), e_(f, 5.52, 5.80); gr, pu, rl = e_(f, 5.60, 5.86), spring(f, 6.00, .22, .12, .35), e_(f, 6.55, 7.0); nod = spring(f, 7.55, .2) - e_(f, 7.8, 8.0)
    act("trevor", BX - 1.25, 4.4, 26, f, chain((1, dict(aL=(40, 14, 0), aR=(12, 8, 0), eL=44, eR=18, head=(tk["h"] * .9, 10, tk["r"]), lean=(4, 0, 2 * S_(f, 1.6)), dz=tk["dz"])), (wv * (1 - dn), dict(aR=(152, 16 + 22 * S_(f, 15), 0), eR=18 + 18 * S_(f, 15, 1), lean=(-3, 0, -5))), (gr * (1 - rl), dict(aR=(64, -4, 18), eR=42, aL=(30, 16, 0), eL=52, lean=(8, 0, 8))), (pu * (1 - rl), dict(aR=(70, 34, 0), eR=6, lean=(13, 0, -20), head=(tk["h"] - 4, 20, 7))), (rl, dict(aL=(46, 20, 0), aR=(46, 20, 0), eL=62, eR=62, lean=(10 + 5 * nod, 0, 0), head=(-8 + 10 * nod, 12, 8)))), CT.face("trevor", "happy+b", f, m=("m3" if 7.75 < f < 8.5 and int(f * 9) % 2 else "m2") if 7.75 < f < 8.5 else None), live=True)
    ct, up, ch = spring(f, 6.34, .24, .10), spring(f, 6.84, .34, .12, .12), spring(f, 8.05, .30, .10)
    m = act("mikey", BX + 1.95, .55, -40, f, chain((1, dict(aR=(36, 20, 0), eR=44, aL=(8, 8, 0), eL=16, head=(mk["h"], -20, mk["r"]), lean=(3, 0, -4 + 2 * S_(f, 1.9, 1)), dz=mk["dz"])), (spring(f, 5.02, .22) - e_(f, 5.5, 5.8), dict(aL=(118, 22 + 16 * S_(f, 14), 0), eL=44, head=(-5, -26, -6))), (ct, dict(aR=(58, 34, 0), eR=8, lean=(8, 0, 12), head=(8, -34, 4))), (up, dict(aR=(66, 20, 10), eR=58, lean=(-4, 0, 2), head=(mk["h"] * 1.3 - 4, -14, mk["r"] + 5))), (ch, dict(aR=(92, 22, 4), eR=44, lean=(-7, 0, 0), head=(-9, -24, 8)))), CT.face("mikey", "happy+b", f, m=("m4" if int(f * 9) % 2 else "m3") if 8.0 < f < 8.75 else None), live=True)
    b0, b1 = V((BX - .55, 2.3, 3.16)), V((BX + .72, 1.9, 3.16)); u = max(0, min(1, (f - 6.02) / .58)); s = 1 - (1 - u) ** 2.4; loc = b0 + (b1 - b0) * s; rz = 200 * s; tl = 9 * math.sin(s * 9) * (1 - s)
    if not X.get("pre"):
        k = e_(f, 6.60, 6.74); h = m.hand("R", 1.62); q = V((-.06, -.66, -.66)); at(use("gb0"), loc + (h + q - loc) * k, (tl + 6 * up * k, 0, rz), .92)
@shot("t_two", 4.80, "bstore")
def _(t, T, _w=("trevor", "mikey")): counter(4.80 + t); u = CT.ease(.1 + .8 * t / T); cam(0, [(0, (BX + .5 - .3 * u, -9.9 + 1.2 * u, 5.6), (BX + .42, 2.6, 4.3), 30 + 2 * u)], fstop=6, arc=0)
@shot("t_mike", 6.56, "bstore")
def _(t, T, _w=("trevor", "mikey")): counter(6.56 + t); u = CT.ease(.1 + .8 * t / T); cam(0, [(0, (BX - .7 + .5 * u, -7.6 + .7 * u, 5.35), (BX + 1.35, .9, 4.5), 38 + 3 * u)], fstop=5, arc=0)
