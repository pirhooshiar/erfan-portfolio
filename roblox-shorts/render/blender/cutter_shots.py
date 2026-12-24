# The shots of The Cutter, on the clock of the approved voice. Each: t = seconds into the shot, T = its length. Loaded by cutter.py.
def st(i=1): n = ("string", "string2", "string3")[i - 1]; F.COL[n].hide_render = False; return R[("str", "str2", "str3")[i - 1]]
def hands(h, m): X["hands"][0].rotation_euler = (0, h, 0); X["hands"][1].rotation_euler = (0, m, 0)
W0 = WX  # woods origin
def two(t, y=0, fa="smile", fb="smile", pa=None, pb=None, gap=2.6, x=0, ra=20, rb=-20, sc_=1): a = act("finn", x - gap, y, ra, t, pa, fa, scale=sc_); b = act("sam", x + gap, y, rb, t, pb, fb, scale=sc_, seed=2.4); return a, b
# ---------------- "In this town, if you don't see your best friend for four years, the Cutter comes."
@shot("a01_hook", 0.0)
def _(t, T):
    r = cutwalk(0, 9.2, 2.6, t, op=snip(t, .74, 2, 24)); X["rimk"] = 1.6; cam(t, [(0, (1.7, -2.6, .7), (.1, 6, 3.9), 27), (T, (1.2, -3.4, .8), (0, 4, 4.0), 29)], roll=-3)
@shot("a02_friends", 1.36, mood="back")
def _(t, T):
    a, b = two(t, 4, "happy", "happy", dict(aL=(20, 34, 0), aR=(3, 6, 0)), dict(aR=(20, 34, 0), aL=(3, 6, 0)), 3.0, ra=8, rb=-8); st().tie(a.hand("L"), b.hand("R"), .3, .05, t); cam(t, [(0, (0, -8.4, 4.2), (0, 4, 3.7), 28), (T, (0, -7.2, 4.2), (0, 4, 3.8), 28)])
@shot("a03_comes", 2.28)
def _(t, T):
    r = cutwalk(0, 12.4, 2.4, t + .5, op=6); X["rimk"] = 1.8; X["moonat"] = (30, 560, 150); cam(t, [(0, (0, .9, 4.6), (0, 11, 4.4), 38), (T, (0, 1.6, 4.7), (0, 9, 4.6), 44)])
# ---------------- "He walks at midnight in a long black coat"
@shot("a04_boots", 3.10)
def _(t, T):
    y = 14 - 2.4 * t; r = cutwalk(0, 14, 2.4, t); cam(t, [(0, (3.6, y - 3.4, .75), (0, y, 1.35), 32), (T, (3.4, y - 3.2, .8), (0, y, 1.6), 32)], linear=True)
@shot("a05_coat", 4.02)
def _(t, T):
    y = 6 - 2.4 * t; r = cutwalk(-1.2, 6, 2.4, t + .3); cam(t, [(0, (6.6, y - 7.6, 2.6), (-.6, y, 3.3), 33), (T, (5.2, y - 8.2, 2.4), (-.6, y, 3.4), 33)], linear=True)
@shot("a06_door", 5.02)
def _(t, T):
    r = act("cutter", 6.7, -1.9, -62, t, dict(aR=(58, 26, 0), head=(-2, 0, 0)), live=True); d = 1 - back(t / .3) if t < .3 else 0; scis((5.1, .35, 2.75 + 1.4 * max(0, d)), (0, 0, -78), 5); cam(t, [(0, (-5.6, -3.2, 2.5), (8, .1, 3.5), 31), (T, (-4.6, -2.6, 2.3), (8, .1, 3.6), 31)])
@shot("a07_blades", 6.34)
def _(t, T):
    k = ez((t - .62) / .16); scis((-2.6, 15, 4), (0, 90, 0), 24 * (1 - k) + 1.2, 1); s = st(); g = k * .5 + max(0, t - .72) * 3; X["rimk"] = 1.6
    if k < .6: s.path([(.2, 9, 4.1), (.2, 13, 4.02), (.2, 15, 4), (.2, 17, 4.02), (.2, 22, 4.3)], .9)
    else: s.path([(.2, 9 - g, 3.9), (.2, 12, 3.9 - g * .3), (.25, 14.85 - g, 3.95 - g * .9)], .9); st(2).path([(.25, 15.15 + g, 3.95 - g * .9), (.2, 18, 3.9 - g * .3), (.2, 22 + g, 4.1)], .9)
    cam(t, [(0, (-1.9, 8.6, 5.3), (-.1, 15, 4), 40), (T, (-1.5, 9.4, 5.0), (.1, 15, 4), 44)], shake=.02)
# ---------------- "Everybody has one. A thin red string that goes from you to your best friend."
@shot("a08_everybody", 7.74, mood="dusk")
def _(t, T):
    w = lambda who, x, y, rot, s, f="smile", **k: act(who, x, y, rot, t, walk(t + s, 1.7, 24, 18, 2, **k), f, live=False)
    a, b = w("june", -2.6, 9 - t * 1.6, 0, 0, "happy", aL=(20, 25, 0)), w("milo", 2.4, 9.6 - t * 1.6, 0, .4, aR=(20, 25, 0)); st().tie(a.hand("L"), b.hand("R"), .7, .03, t)
    c, d = w("curly", -6.4, 14 + t * 1.0, 30, .2, "happy"), w("kid2", 6.3, 17 - t * 1.4, -20, .7, "smile"); st(2).tie(c.hand("L"), d.hand("R"), 1.1, .03, t + 1)
    e, g = act("grandpa", -6.6, 2.6, 60, t, dict(aL=(60, 20, 0)), "happy"), act("grandpal", 6.2, 5, -60, t, dict(aR=(150, 14 + 14 * math.sin(t * 9), 0)), "grin"); st(3).tie(e.hand("L"), g.hand("L"), 1.9, .03, t + 2); cam(t, [(0, (.8, -8.6, 6.6), (0, 8, 3.2), 27), (T, (.2, -7.0, 5.4), (0, 8, 3.3), 27)])
@shot("a09_string", 9.16, mood="dusk")
def _(t, T):
    a, b = two(t, 2, "smile", [(0, "smile"), (1.0, "happy")], dict(aL=(62, 6, 14), head=(6, -14, 0)), dict(aR=(62, 6, 14), head=(6, 14, 0)), 3.6, ra=48, rb=-48); s = st(); s.tie(a.hand("L"), b.hand("R"), .35, .05, t); k = ez(t / T); x = -3.3 + 6.4 * k; cam(t, [(0, (x - .3, -7.0, 4.3), (x, 2, 4.0), 33), (T, (x + .3, -7.0, 4.4), (x, 2, 4.1), 33)], linear=True)
# ---------------- "One snip, and you two forget each other. Forever."
@shot("a10_snip", 11.06)
def _(t, T):
    k = ez((t - .3) / .14); X["rimk"] = 1.8; scis((2.7, 16, 3.6), (0, -90, 0), 22 * (1 - k) + 1.2); g = k * .4 + max(0, t - .4) * 3.4
    if k < .6: st().path([(0, 10, 3.7), (0, 14, 3.62), (0, 16, 3.6), (0, 19, 3.65), (0, 24, 3.9)], .9)
    else: st().path([(0, 10 - g, 3.6), (0, 13, 3.5 - g * .3), (0, 15.85 - g, 3.55 - g)], .9); st(2).path([(0, 16.15 + g, 3.55 - g), (0, 19, 3.5 - g * .3), (0, 24 + g, 3.8)], .9)
    cam(t, [(0, (1.9, 9.8, 4.7), (.3, 16, 3.6), 42), (T, (1.6, 10.5, 4.4), (.2, 16, 3.6), 46)], shake=.03)
@shot("a11_forget", 11.98, mood="dusk")
def _(t, T):
    f = [(0, "happy"), (.22, "neutral")]; a = act("milo", -2.5, 3, 38, t, [(0, dict(aL=(120, 20, 0))), (.3, dict(aL=(20, 8, 0), head=(0, 0, 9)))], f); a.root.rotation_euler.z = math.radians(38 - 100 * ez((t - .62) / .5)); b = act("june", 2.5, 3, -38, t, [(0, dict(aR=(120, 20, 0))), (.3, dict(aR=(20, 8, 0), head=(0, 0, -9)))], f); b.root.rotation_euler.z = math.radians(-38 + 100 * ez((t - .62) / .5)); cam(t, [(0, (0, -8.2, 4.4), (0, 3, 3.7), 28), (T, (0, -9.2, 4.5), (0, 3, 3.6), 28)])
# ---------------- "So people here do anything to stay in touch."
@shot("a12_anything", 13.10, mood="dusk")
def _(t, T):
    h = abs(math.sin(t * 6.4)) * .9; p = dict(aL=(158, 12, 0), aR=(158, 12, 0), lL=(12 * h, 4, 0), lR=(-12 * h, 4, 0), dz=h); a = act("curly", -2.1, 4, 14, t, p, "happy", live=False); b = act("kid2", 2.1, 4, -14, t, p, "happy", live=False); st().tie(a.hand("L"), b.hand("R"), .25, .04, t); act("june", -5.9, 11, 10, t, dict(aL=(100 + 20 * math.sin(t * 9), 20, 0)), "happy"); act("milo", 5.9, 12, -14, t, dict(aR=(150, 12 + 16 * math.sin(t * 9), 0)), "smile"); cam(t, [(0, (-1.2, -5.6, 3.3), (0, 4, 4.2), 31), (T, (1.2, -5.2, 3.0), (0, 4, 4.3), 31)])
# ---------------- grandpa and his friend: one house, two windows
def olds(t): wv = lambda s: (152, 16 + 17 * math.sin(t * 9.5 + s), 0); a = act("grandpa", -10.7, -4.3, 90, t, dict(aL=wv(0), head=(0, 16, 0)), "happy", z=.2); b = act("grandpal", -10.7, 4.3, 90, t, dict(aR=wv(1), head=(0, -16, 0)), "grin", z=.2); return a, b
@shot("a13_grandpa", 15.16, mood="morn")
def _(t, T): olds(t); cam(t, [(0, (-1.6, -5.4, 4.5), (-9.6, -4.3, 4.3), 38), (T, (-2.6, -4.8, 4.5), (-9.6, -4.3, 4.4), 38)])
@shot("a14_friend", 16.62, mood="morn")
def _(t, T): olds(t); cam(t, [(0, (-2.0, 5.2, 4.5), (-9.6, 4.3, 4.4), 38), (T, (-2.4, 4.8, 4.5), (-9.6, 4.3, 4.4), 38)])
@shot("a15_samehouse", 17.80, mood="morn")
def _(t, T):
    a, b = olds(t); s = st(); s.path([a.hand("L"), (-8.4, -2.6, 4.2), (-7.9, 0, 3.6), (-8.4, 2.6, 4.2), b.hand("R")], .9); k = back(t / .5); cam(t, [(0, (.5 + 6.6 * k, 0, 4.4 + .8 * k), (-9, 0, 4.4 + .4 * k), 22.5), (T, (.5 + 6.8 * k, 0, 4.4 + .8 * k), (-9, 0, 4.4 + .4 * k), 22.5)], linear=True)
# ---------------- the mayor and his nine hundred best friends
def mayor_strings(r, t, jam=0):
    F.COL["many"].hide_render = False; h = V((r.root.location.x, r.root.location.y, 3.3 + r.root.location.z))
    for i, (s, a, e, L, q) in enumerate(X["many"]):
        if jam: u = 1 if i % 2 else -1; d = V((1.5 + 5 * q, u * L * .8, L * e * .4 + .5))
        else: b = abs(a - math.pi) / math.pi * 1.15; d = V(((1 if i % 2 else -1) * math.cos(b) * L, math.sin(b) * L * .9 + 1, L * max(-.05, e) * .4))
        p = h + V((0, 0, -.35)) + (V((.1, (1 if i % 2 else -1) * .95, .75 * math.sin(i))) if jam else V(((1 if i % 2 else -1) * .9, .45, .75 * math.sin(i)))); s.tie(p, h + d, .9 + q * 1.5, .05, t + i)
@shot("a16_mayor", 18.92, mood="morn")
def _(t, T): r = act("mayor", 0, -21 - t * 1.1, 0, t, walk(t, 1.6, 20, 14, -3, aL=(40, 50, 0), aR=(40, 50, 0)), [(0, "grin"), (1.0, "worried")], live=False); mayor_strings(r, t); cam(t, [(0, (1.5, -33.5, 3.2), (0, -22, 3.9), 33), (T, (.6, -34.0, 5.2), (0, -22.5, 3.9), 31)])
@shot("a17_doors", 20.62, mood="morn")
def _(t, T):
    b = abs(math.sin(t * 8)); r = act("mayor", -7.7 - .6 * b, -30, -90, t, dict(lean=(16 + 8 * b, 0, 0), aL=(70, 30, 0), aR=(70, 30, 0), lL=(28 * math.sin(t * 16), 0, 0), lR=(-28 * math.sin(t * 16), 0, 0), head=(-6, 28, 0)), "strain", z=.2, live=False); mayor_strings(r, t, 1); cam(t, [(0, (1.8, -33.6, 4.0), (-8.4, -30, 3.7), 32), (T, (.9, -33.2, 3.8), (-8.4, -30, 3.7), 33)], shake=.03)
# ---------------- "I only have one. His name is Sam."
@shot("a18_onlyone", 21.74, mood="back")
def _(t, T): r = act("finn", 0, 3, 0, t, dict(aL=(52, 0, 20), aR=(44, 0, 18), head=(8, 0, 0)), [(0, "neutral+d"), (.45, "smile")]); st().path([r.hand("L") + V((-.1, -.2, .12)), (2.6, 1.6, 3.3), (4.2, 6, 2.9), (4.6, 20, 3.6)], .95); cam(t, [(0, (-.8, -3.4, 4.5), (.1, 3, 4.1), 40), (T, (-.6, -2.9, 4.5), (.1, 3, 4.2), 40)])
@shot("a19_sam", 22.54, mood="dusk")
def _(t, T): act("sam", 0, 3, 0, t, [(0, dict(aR=(20, 8, 0), head=(0, -20, 0))), (.3, dict(aR=(156, 22, 0), head=(0, 0, 6))), (T, dict(aR=(156, 10, 0), head=(0, 0, 4)))], [(0, "smile"), (.3, "happy"), (.72, "smile")]); cam(t, [(0, (.7, -2.4, 4.6), (0, 3, 4.5), 42), (T, (.4, -1.9, 4.6), (0, 3, 4.55), 42)])
# ---------------- the code: two tugs
@shot("a20_eight", 23.38, mood="dusk")
def _(t, T):
    s = .74; a = act("finn", -3.0, 3, 62, t, dict(aL=(70, 4, 10), aR=(60, 4, 10), lL=(4, 0, 0), head=(2, 0, 0)), "smile", scale=s); b = act("sam", 3.0, 3, -62, t, dict(aL=(60, 4, 10), aR=(70, 4, 10), head=(2, 0, 0)), "happy", scale=s); st().tie(a.hand("L"), b.hand("R"), .4, .03, t); cam(t, [(0, (-.8, -7.4, 3.0), (0, 3, 2.6), 33), (T, (.3, -6.4, 3.0), (0, 3, 2.7), 33)])
def tugk(t, a, b): return max(math.exp(-(t - x) * 5) * min(1, (t - x) / .05) if t >= x else 0 for x in (a, b))
@shot("a21_tugs", 24.80, mood="dusk")
def _(t, T): k = tugk(t, .12, .5); a = act("finn", -2.6, 3, 78, t, dict(aL=(78 - 6 * k, 0, 10), aR=(70 + 26 * k, 4, 14), lean=(-5 * k, 0, 0)), "sly", scale=.74, live=False); st().tie(a.hand("R") + V((.1, 0, .1)), (6, 3, 2.7), .3 * (1 - k), .22 * k, t); cam(t, [(0, (-.3, -2.6, 3.1), (-1.3, 3, 2.75), 42), (T, (.2, -2.5, 3.0), (-1.0, 3, 2.7), 42)], shake=.016)
@shot("a22_imhere", 25.86, mood="dusk")
def _(t, T): k = tugk(t, .02, .3); b = act("sam", 2.6, 3, -50, t, dict(aR=(74 - 10 * k, 2, 10), aL=(60, 2, 10), lean=(3 * k, 0, 0)), [(0, "neutral"), (.2, "smile"), (.42, "happy")], scale=.74); st().tie((-6, 3, 2.7), b.hand("R"), .3 * (1 - k), .2 * k, t); cam(t, [(0, (-.5, -1.8, 3.4), (2.3, 3, 3.2), 42), (T, (-.2, -1.4, 3.4), (2.3, 3, 3.25), 42)])
# ---------------- "Then his family moved away. He never called. He never wrote."
@shot("a23_moved", 26.74, mood="dusk")
def _(t, T):
    y = 9 + t * 5.2 + t * t * 1.4; F.COL["van"].hide_render = False; X["van"].location = (0, y, 0); b = act("sam", .2, y + .9, 0, t, dict(aR=(150, 16 + 14 * math.sin(t * 9), 0)), "sad", z=2.85, scale=.62); a = act("finn", -.9, -.6, 180, t, dict(aL=(20, 6, 0), aR=(80, 20, 0)), "sad", scale=.8); st().tie(a.hand("R"), b.hand("L"), 1.2 - .5 * t, .04, t); cam(t, [(0, (1.5, -7.4, 4.4), (0, 8, 3.7), 34), (T, (1.6, -7.0, 4.6), (0, 11, 3.8), 34)])
@shot("a24_called", 27.92, mood="morn")
def _(t, T): F.COL["street"].hide_render = False; r = act("finn", 4.9, -4.8, 122, t, [(0, dict(aR=(40, 6, 0), aL=(4, 5, 0), head=(-4, 0, 0))), (.35, dict(lean=(17, 0, 0), head=(3, 0, 0), aR=(80, 30, 0), aL=(6, 5, 0))), (.95, dict(lean=(17, 0, 0), head=(3, 0, 0), aR=(80, 30, 0), aL=(6, 5, 0))), (T, dict(lean=(2, 0, 0), head=(20, 0, 0), aR=(8, 5, 0), aL=(5, 5, 0)))], [(0, "smile"), (.55, "worried"), (.95, "sad")]); cam(t, [(0, (5.0, 3.6, 4.5), (5.7, -4.8, 3.7), 37), (T, (5.4, 3.0, 4.4), (5.7, -4.8, 3.7), 37)])
@shot("a25_everybody", 29.26, mood="morn")
def _(t, T):
    n = lambda s: (22, 11 * math.sin(t * 8.5 + s), 0); act("mayor", 0, 4.2, 0, t, dict(head=n(0), lean=(13, 0, 0), aL=(30, 6, 0)), "sad"); act("grandpa", -3.0, 3.2, 26, t, dict(head=n(1), lean=(14, 0, 0), aL=(66, 0, 10)), "sad"); act("june", 3.0, 3.2, -26, t, dict(head=n(2), lean=(14, 0, 0), aR=(60, 0, 10)), "sad"); act("grandpal", -4.4, 6.4, 24, t, dict(head=n(3), lean=(10, 0, 0)), "worried"); act("kid2", 4.4, 6.4, -24, t, dict(head=n(4), lean=(10, 0, 0)), "worried"); cam(t, [(0, (0, -5.6, 2.6), (0, 4, 4.0), 27), (T, (0, -4.8, 2.6), (0, 4, 4.1), 28)])
@shot("a26_forgot", 30.62, mood="morn")
def _(t, T): act("finn", 0, 2, 0, t, [(0, dict(head=(-10, 0, 0))), (.6, dict(head=(9, 0, 0), lean=(4, 0, 0)))], [(0, "worried+blink"), (.12, "worried"), (.55, "sad+blink"), (.72, "sad")]); cam(t, [(0, (.5, -3.6, 4.8), (0, 2, 4.2), 40), (T, (.5, -4.4, 5.0), (0, 2, 4.1), 40)])
# ---------------- "But my string never went loose. Not once."
@shot("a27_tight", 31.68)
def _(t, T):
    r = act("finn", 0, 1, 180, t, dict(aL=(16, 6, 0), aR=(86, 0, 8), head=(-3, 0, 0)), "neutral"); h = r.hand("R"); st().path([h, (1.0, 10, 3.5), (.4, 30, 3.8), (0, 80, 5)], 1.0); cam(t, [(0, (3.6, -7.6, 5.0), (.7, 6, 3.7), 32), (T, (3.2, -5.4, 4.7), (.7, 7, 3.7), 32)])
@shot("a28_notonce", 32.92)
def _(t, T): r = act("finn", 0, 1, 0, t, dict(aL=(80, 0, 18), aR=(76, 0, 18), head=(8, 0, 0)), "determined"); st().path([r.hand("L") + V((0, -.3, .1)), (3.0, -2.2, 3.2), (6, -6, 3.0)], 1.0); cam(t, [(0, (-1.0, -4.8, 4.0), (.2, 1, 3.9), 42), (T, (-.8, -4.3, 4.0), (.2, 1, 4.0), 42)])
# ---------------- "And there was one more weird thing." The Cutter under the window, every night.
def inwin(t, face="neutral", pose=None, dx=0, y=1.5): return act("finn", 10.55 + dx, y, -90, t, pose or {}, face, z=6)
@shot("a29_weird", 33.76)
def _(t, T): inwin(t, [(0, "neutral"), (.35, "worried+l"), (.95, "worried+r")], [(0, dict(aL=(30, 5, 0), aR=(30, 5, 0))), (.5, dict(lean=(15, 0, 0), aL=(48, 6, 0), aR=(48, 6, 0), head=(4, 0, 0)))]); cam(t, [(0, (2.6, -1.0, 10.7), (9.8, 1.5, 10.2), 40), (T, (4.0, -.4, 10.7), (9.8, 1.5, 10.3), 42)])
@shot("a30_under", 35.30)
def _(t, T): inwin(t, "worried", dict(aL=(40, 8, 0), aR=(40, 8, 0), head=(12, 0, 0), lean=(6, 0, 0)), dx=.1, y=3.3); y = 8.5 - 2.4 * min(t, 1.9); r = act("cutter", 1.6, y - .6, 0 if t < 1.7 else 86 * ez((t - 1.7) / .4), t, walk(t, 1.15, 20, 10, 2, .06, aR=(52, 8, 0)) if t < 1.9 else dict(aR=(52, 8, 0)), "sad", live=False); carry(t, r, 6); X["rimk"] = 1.3; cam(t, [(0, (12.6, -2.2, 12.6), (4.4, 3.2, 4.6), 27), (T, (12.2, -2.0, 12.2), (3.6, 3.2, 4.0), 29)])
@shot("a31_everynight", 37.02)
def _(t, T): r = act("cutter", 2.0, 2.4, 84, t, dict(aR=(52, 8, 0), head=(2, 0, 0)), "sad"); carry(t, r, 6, tilt=(0, 0, 84)); X["rimk"] = 1.7; inwin(t, "worried"); cam(t, [(0, (-7.0, -3.6, 1.5), (4.8, 2.2, 6.0), 24), (T, (-6.2, -2.8, 1.4), (4.8, 2.2, 6.4), 24)])
@shot("a32_lookedup", 38.18)
def _(t, T): r = act("cutter", 2.0, 2.4, 60, t, [(0, dict(aR=(52, 8, 0), head=(14, 0, 0))), (.55, dict(aR=(52, 8, 0), head=(-20, 0, 0)))], "sad"); carry(t, r, 6, tilt=(0, 0, 60)); X["rimk"] = 1.9; cam(t, [(0, (6.2, -1.6, 6.6), (2.1, 2.3, 4.7), 40), (T, (5.8, -1.2, 6.9), (2.1, 2.3, 4.8), 42)])
@shot("a33_walkedaway", 38.96)
def _(t, T): r = act("cutter", .6, 4 + 2.5 * t, 180, t, walk(t, 1.15, 20, 10, 2, .06, aR=(52, 8, 0), head=(8, 0, 0)), "sad", live=False); carry(t, r, 6, tilt=(0, 0, 180)); X["moonat"] = (30, 560, 170); cam(t, [(0, (2.2, -5.0, 3.2), (.6, 8, 4.3), 31), (T, (2.2, -4.6, 3.2), (.5, 9, 4.3), 31)])
# ---------------- "I figured he was counting down. Because tonight, at midnight, it's been four years."
@shot("a34_counting", 39.90)
def _(t, T): act("finn", 13.0, 2.3, 74, t, dict(aL=(100 + 4 * math.sin(t * 16) * (t < .8), -4, 0), head=(-4, 20, 0)), "worried", z=6); X["key"] = 2.4; cam(t, [(0, (9.3, 5.0, 11.3), (15.6, 3.9, 9.7), 25), (T, (9.7, 5.1, 11.2), (15.6, 4.0, 9.6), 27)])
@shot("a35_clock", 41.26)
def _(t, T): X["moonat"] = (120, 560, 330); hands(-.0436 - .06, -.55 - .02 * (1 - ez(t / .3))); cam(t, [(0, (-3, 48, 13), (0, 86, 26.5), 38), (T, (-1.5, 52, 15), (0, 86, 27), 38)])
@shot("a36_four", 42.42)
def _(t, T): inwin(t, [(0, "worried"), (.5, "worried+blink"), (.6, "worried")], dict(aL=(74, 0, 20), aR=(70, 0, 20), head=(8, 0, 0))); st().path([(9.0, 1.4, 8.95), (7.5, 2.0, 8.3), (4, 5, 6), (0, 14, 3.6)], .95); cam(t, [(0, (3.0, 1.0, 10.5), (9.8, 1.5, 10.0), 40), (T, (3.8, 1.1, 10.5), (9.8, 1.5, 10.1), 40)])
# ---------------- "At eleven thirty, I heard it. Snip. Snip."
@shot("a37_heard", 43.64)
def _(t, T): inwin(t, [(0, "neutral"), (.82, "scared")], [(0, dict(head=(4, 10, 0), aL=(30, 5, 0), aR=(30, 5, 0))), (.82, dict(head=(4, 10, 0), aL=(30, 5, 0), aR=(30, 5, 0))), (1.0, dict(head=(-6, -22, 0), lean=(-7, 0, 0), aL=(60, 22, 0), aR=(60, 22, 0)))]); cam(t, [(0, (4.6, 2.6, 10.6), (9.8, 1.5, 10.2), 40), (T, (5.6, 2.3, 10.6), (9.8, 1.5, 10.3), 41)])
@shot("a38_snipsnip", 44.92)
def _(t, T): r = cutwalk(0, 13.5, 1.5, t, op=snip(t + .02, .38, 2, 26)); X["rimk"] = 2; cam(t, [(0, (-2.7, 6.2, 5.4), (-1.0, 12.6, 5.2), 38), (T, (-2.5, 6.0, 5.4), (-1.0, 12, 5.3), 40)], shake=.025)
@shot("a39_street", 45.72)
def _(t, T): r = cutwalk(0, 22, 4.4, t, op=snip(t, .6, 3, 22), rate=1.7); X["rimk"] = 1.8; X["moonat"] = (-20, 560, 170); cam(t, [(0, (-1.6, -2.4, 1.4), (0, 20, 5.6), 30), (T, (-1.4, 2.4, 1.3), (0, 15, 5.0), 32)])
@shot("a40_nowalk", 47.02)
def _(t, T): r = act("cutter", 2.6, 1.6, 90, t, [(0, dict(aR=(52, 8, 0), head=(10, 0, 0))), (.45, dict(aR=(52, 8, 0), head=(-24, 0, 0)))], "sad"); carry(t, r, 4 + 26 * ez((t - .55) / .35), tilt=(0, 0, 90)); X["rimk"] = 2; cam(t, [(0, (8.7, 1.4, 10.6), (2.4, 1.6, 3.9), 26), (T, (8.4, 1.5, 9.4), (2.4, 1.6, 4.3), 29)], roll=4)
# ---------------- "So I did the dumbest thing I've ever done."
@shot("a41_dumbest", 48.34)
def _(t, T): inwin(t, [(0, "scared"), (.55, "determined")], [(0, dict(lean=(-5, 0, 0), aL=(50, 14, 0), aR=(50, 14, 0))), (.6, dict(lean=(8, 0, 0), aL=(80, 0, 20), aR=(74, 0, 20), head=(2, 0, 0)))]); st().path([(8.75, 1.5, 9.0), (7.3, 1.0, 8.4), (3, -4, 5), (0, -14, 3)], .95) if t > .55 else None; cam(t, [(0, (3.6, .2, 10.3), (9.8, 1.5, 10.1), 40), (T, (5.0, .7, 10.3), (9.8, 1.5, 10.2), 42)])
@shot("a42_climb", 50.14)
def _(t, T):
    k = ez((t - .1) / .5); z = 6.6 * (1 - max(0, min(1, (t - .42) / .42)) ** 2); x = 10 - 3.4 * k; air = 0 < z < 6.5; r = act("finn", x, 1.5, -90, t, dict(aL=(70, 60, 0), aR=(70, 60, 0), lL=(50, 0, 0), lR=(-10, 0, 0), lean=(8, 0, 0)) if t < .84 else keyed([(0, dict(lL=(60, 6, 0), lR=(-30, 6, 0), lean=(30, 0, 0), dz=-.5, aL=(40, 40, 0), aR=(40, 40, 0))), (.3, dict(lean=(6, 0, 0)))], t - .84), "scared" if t < .84 else "determined", z=max(z, .2) + (1.6 * math.sin(math.pi * min(1, t / .55)) if t < .55 else 0), live=False); cam(t, [(0, (-3.6, -6.4, 3.4), (8, 1.5, 7.2), 27), (.85, (-3.4, -6.2, 2.8), (7, 1.5, 3.4), 27), (T, (-3.2, -6.0, 2.8), (6.6, 1.5, 3.3), 28)], shake=.03)
@shot("a43_grabbed", 51.52)
def _(t, T): y = -4 - 7.2 * t; r = act("finn", 0, y, 0, t, run(t, 3.2, aR=(78, 0, 16)), "determined", live=False); st().path([(-2.4, y + 14, 1.2), (-1.6, y + 5, 1.9), r.hand("R"), (-.4, y - 6, 2.9), (.6, y - 16, 2.6)], .95); cam(t, [(0, (1.9, y - 7.6, 2.4), (0, y, 3.5), 31), (T, (1.2, y - 7.2, 2.2), (0, y, 3.6), 31)], linear=True, shake=.05)
@shot("a44_findsam", 52.78)
def _(t, T): y = -14 - 7.2 * t; r = act("finn", 0, y, 0, t, run(t + .4, 3.2, aR=(78, 0, 16)), "strain", live=False); h = r.hand("R"); st().path([h, (0, y - 6, 2.8), (.8, y - 22, 2.6)], 1); cam(t, [(0, (3.4, y + 5.6, 5.4), (-.3, y - 3.4, 3.0), 29), (T, (3.0, y + 5.2, 5.0), (-.3, y - 3.6, 3.0), 29)], linear=True, shake=.05)
@shot("a45_foundme", 53.42)
def _(t, T): r = act("cutter", 0, 5 - 5.2 * t, 0, t, walk(t, 1.9, 28, 12, 9, .08, aR=(62, 8, 0)), "sad", live=False); carry(t, r, snip(t, .36, 3, 30), tilt=(12, 0, 0)); X["rimk"] = 2; y = 5 - 5.2 * t; cam(t, [(0, (-1.4, y - 6.2, 1.3), (0, y, 4.3), 29), (T, (-1.0, y - 5.6, 1.2), (0, y, 4.5), 30)], linear=True, shake=.04, roll=-5)
@shot("a46_school", 54.16, set="school")
def _(t, T): x = SX - 6 + 8.4 * t; r = act("finn", x, 0, 90, t, run(t, 3.2, aL=(78, 0, 16)), "strain", live=False); h = r.hand("L"); st().path([(x - 16, .4, 1.6), (x - 5, .2, 2.0), h, (x + 8, .3, 2.8), (x + 26, .5, 2.6)], 1); X["moonat"] = (240, 560, 210); cam(t, [(0, (x + 1.6, -15, 3.2), (x + 1.4, 3, 6.0), 25), (T, (x + 1.8, -14.4, 3.2), (x + 1.4, 3, 6.0), 25)], linear=True, shake=.04)
# ---------------- the woods
@shot("a47_woods", 55.02, set="woods", mood="woods")
def _(t, T): y = -14 + 7.4 * t; r = act("finn", W0, y, 180, t, run(t, 3.2, aR=(78, 0, 16)), "strain", live=False); st().path([r.hand("R"), (W0 + .5, y + 7, 2.4), (W0 - .3, y + 18, 2.2), (W0, y + 34, 2.4)], 1); cam(t, [(0, (W0 + 1.6, y - 7.4, 3.3), (W0, y + 2, 3.7), 28), (T, (W0 + 1.2, y - 6.8, 2.8), (W0, y + 2, 3.8), 28)], linear=True, shake=.05)
def chase(t, y0, gap, v=7.0, face="scared"):
    y = y0 - v * t; r = act("finn", W0 - .9, y, 0, t, run(t, 3.3, aR=(70, 0, 16), head=(-4, -26 * ez((t - .3) / .2) * (t < .95), 0)), face, live=False); st().path([(W0 - 1.6, y + 9, 1.0), (W0 - 1.7, y + 3, 1.7), r.hand("R"), (W0 - 1.1, y - 7, 2.4), (W0, y - 18, 2.4)], .95); c = act("cutter", W0 + 1.2, y + gap, 0, t, walk(t, 2.4, 34, 12, 14, .1, aR=(66, 6, 0)), "sad", live=False); carry(t, c, snip(t + .02, .36, 3, 30), tilt=(16, 0, 0)); return y
@shot("a48_behind", 55.82, set="woods", mood="red")
def _(t, T): y = chase(t, -8, 5.4 - .8 * t); cam(t, [(0, (W0 - .2, y - 6.4, 3.2), (W0 + .1, y, 4.2), 28), (T, (W0 + .1, y - 6.0, 2.8), (W0 + .1, y, 4.3), 28)], linear=True, shake=.06)
@shot("a49_faster", 57.24, set="woods", mood="red")
def _(t, T): y = chase(t + 1.2, -8, 4.2, 7.6, "strain"); cam(t, [(0, (W0 - 4.4, y - 1.6, 1.2), (W0 - .5, y + 1.0, 2.6), 26), (T, (W0 - 4.4, y - 2.0, 1.1), (W0 - .5, y + .9, 2.6), 26)], linear=True, shake=.07)
TX, TY = W0, 5.2  # the tree the string goes around
def loop(s, y0=-13, top=2.2, back_=-14): s.path([(W0 - 1.3, y0, 2.4), (W0 - 1.5, -4, 2.2), (W0 - 1.5, 3.2, top), (TX - 1.15, TY + .4, top), (TX, TY + 1.35, top), (TX + 1.15, TY + .4, top), (W0 + 1.6, 3.2, top), (W0 + 1.7, -4, 2.3), (W0 + 1.6, back_, 2.6)], 1.15)
@shot("a50_tree", 58.04, set="woods", mood="woods")
def _(t, T): loop(st()); a = -1.15 + 1.25 * ez(t / T); cam(t, [(0, (W0 + 6.4 * math.sin(a), TY - 6.4 * math.cos(a), 4.0), (W0, TY - .4, 2.5), 28), (T, (W0 + 6.6 * math.sin(a), TY - 6.6 * math.cos(a), 4.6), (W0, TY - .6, 2.4), 28)], linear=True)
@shot("a51_turned", 59.36, set="woods", mood="woods")
def _(t, T): loop(st(), -5.4, back_=-22); r = act("finn", W0 - .3, -5.6, 180, t, [(0, dict(aL=(20, 6, 0), aR=(74, 0, 12), lean=(8, 0, 0))), (.6, dict(aL=(20, 6, 0), aR=(74, 0, 12), head=(8, -40, 0)))], "worried"); cam(t, [(0, (W0 + .5, -11.4, 11.2), (W0 + .2, 0, 2.0), 27), (T, (W0 + .9, -13.4, 9.6), (W0 + .4, -2, 2.0), 27)])
@shot("a52_sense", 61.20, set="woods", mood="woods")
def _(t, T): r = act("finn", W0, -5, 0, t, [(0, dict(aR=(74, 0, 18), aL=(10, 6, 0))), (.4, dict(aR=(74, 0, 18), aL=(28, 34, 0), head=(4, 14, 12)))], [(0, "neutral+d"), (.35, "worried+l"), (.75, "worried+r")]); st().path([r.hand("R") + V((0, -.2, .1)), (W0 - 2.6, -8, 2.6), (W0 - 4, -14, 2.6)], 1); cam(t, [(0, (W0 + .8, -11.2, 4.5), (W0, -5, 4.2), 40), (T, (W0 + .6, -10.6, 4.5), (W0, -5, 4.3), 40)])
@shot("a53_felt", 62.20, set="woods", mood="woods")
def _(t, T): k = tugk(t, .66, 1.0); r = act("finn", W0, -5, 0, t, dict(aR=(80 + 8 * k, 0, 20 - 6 * k), aL=(20, 8, 0), lean=(4 * k, 0, 0), head=(14, 0, 0)), "neutral+d" if t < .7 else "awe", live=False); h = r.hand("R") + V((.05, -.25, .1)); s = st(); s.tie(h, (W0 + 3.4, -14, 2.9), .5 * (1 - k), .16 * k, t); cam(t, [(0, (W0 - 2.3, -9.4, 4.0), (W0 + .2, -6.0, 3.3), 40), (T, (W0 - 2.0, -9.4, 4.1), (W0 + .2, -5.8, 3.5), 40)])
@shot("a54_imhere", 63.60, set="woods", mood="woods")
def _(t, T): act("finn", W0, -5, 0, t, dict(aR=(80, 0, 20), head=(0, 0, 0)), "awe"); cam(t, [(0, (W0 + .3, -9.6, 4.7), (W0, -5, 4.6), 44), (T, (W0 + .3, -9.1, 4.7), (W0, -5, 4.65), 46)])
@shot("a55_shout", 64.18, set="woods", mood="woods")
def _(t, T): a = 60 * math.sin(t * 2.2 + .3); r = act("finn", W0, -5, a, t, dict(aR=(26, 34, 0), aL=(26, 34, 0), lean=(-6, 0, 0), head=(-10, 0, 0)), [(0, "shout"), (.42, "worried"), (.9, "shout"), (1.38, "worried")]); st().path([(W0 - 1, -5.6, .3), (W0 + 2, -9, .6), (W0 + 5, -14, 1.4)], .9); cam(t, [(0, (W0 - 2.2, -13.4, 3.0), (W0, -5, 3.9), 34), (T, (W0 + 2.0, -13.2, 3.0), (W0, -5, 3.9), 34)])
@shot("a56_nobody", 65.70, set="woods", mood="woods")
def _(t, T): act("finn", W0, 1, 180, t, dict(head=(0, 24 * math.sin(t * 3), 0)), "worried"); st().path([(W0 + .8, 1, 2.3), (W0 + 1.6, -5, 1.2), (W0 + 2.4, -14, 2), (W0 + 3, -26, 3)], 1); cam(t, [(0, (W0 - 1.0, -17.5, 9.0), (W0, 3, 3.8), 26), (T, (W0 - .8, -19.5, 10.0), (W0, 3, 3.8), 26)])
@shot("a57_pulled", 66.42, set="woods", mood="woods")
def _(t, T): k = ez((t - .1) / .5); r = act("finn", W0, -5, 180, t, dict(aL=(86 - 20 * k, 0, 18), aR=(86 - 30 * k, 0, 18), lean=(12 - 30 * k, 0, 0), lL=(22 * k, 4, 0), lR=(-26 * k, 4, 0), head=(4, 0, 0)), "strain", live=False); h = r.hand("R"); st().path([h + V((0, .3, 0)), (W0 + .5, -2.4, 2.9), (W0 + 1.15, TY + .2, 2.3), (W0 + .3, TY + 1.4, 2.3)], 1.15); X["side"] = 1; cam(t, [(0, (W0 + 5.6, -2.0, 3.6), (W0 + .1, -4.7, 3.4), 33), (T, (W0 + 4.8, -1.2, 3.8), (W0 + .1, -5.0, 3.6), 34)], shake=.03)
@shot("a58_around", 67.90, set="woods", mood="red")
def _(t, T): k = ez((t - .1) / .5); r = act("finn", W0 - 1.1, -5, 180 - 172 * k, t, dict(aR=(70, 0, 14), aL=(24, 10, 0), head=(-2, -8, 0)), "worried" if t < .55 else "scared"); X["rimk"] = 1.5; cam(t, [(0, (W0 - .6, -11.0, 4.5), (W0 - .9, -5, 4.2), 38), (T, (W0 - .6, -10.2, 4.6), (W0 - 1, -5, 4.5), 41)])
# ---------------- "It went straight to the Cutter. Up his sleeve. Around his finger. And he was shaking."
CY = -16.0
def cutstand(t, pose=None, shake=0.0, face="sad", rot=180, x=0, op=6, sciss=True, hood=True, y=CY):
    q = dict(aR=(52, 8, 0), aL=(48, 6, 4), head=(8, 0, 0)); q.update(keyed(pose, t) if isinstance(pose, list) else pose or {}); j = shake * math.sin(t * 47); r = act("cutter", W0 + x + j * .02, y, rot + j * .5, t, {**q, "aL": (q["aL"][0] + j, q["aL"][1], q["aL"][2]), "head": (q["head"][0], q["head"][1] + j * .5, q["head"][2])}, face); r.hood(hood)
    if sciss: carry(t, r, op, tilt=(0, 0, rot))
    return r
@shot("a59_straight", 68.94, set="woods", mood="red")
def _(t, T): c = cutstand(t); h = c.hand("L"); st().path([(W0 - 1.8, -5.4, 2.4), (W0 - 1.5, -9, 2.1), h + V((0, .4, -.1)), h], 1.1); X["rimk"] = 1.9; cam(t, [(0, (W0 + .7, -4.4, 4.0), (W0 - .4, CY, 3.7), 30), (T, (W0 + .2, -8.0, 3.8), (W0 - .1, CY, 4.0), 32)])
@shot("a60_sleeve", 70.08, set="woods", mood="red")
def _(t, T):
    c = cutstand(t, dict(aL=(72, 2, 10)), .8); bpy.context.view_layer.update(); mw = c.aL.matrix_world; k = ez(t / .9); ring = [mw @ V((math.cos(a) * .66, math.sin(a) * .66, -1.52 + .012 * i)) for i, a in enumerate(np.linspace(-1.5, 11.0, 26))]; up = [mw @ V((math.cos(a) * .68, math.sin(a) * .68, -1.2 + .085 * i)) for i, a in enumerate(np.linspace(11, 17.5, 14))]
    st().path([(W0 - 1.8, -6, 2.0), (W0 - 1.7, -10.5, 2.3)] + ring + up, 1.0); cam(t, [(0, (W0 - 3.6, -10.6, 4.9), (W0 - 1.5, CY + 1.4, 3.3), 42), (T, (W0 - 3.2, -11.4, 4.6), (W0 - 1.5, CY + 1.2, 3.5), 42)])
@shot("a61_shaking", 71.24, set="woods", mood="red")
def _(t, T): c = cutstand(t, dict(aL=(60, 0, 22), aR=(56, 0, 6), lean=(6, 0, 0), head=(14, 0, 0)), 3.2, op=6 + 2 * math.sin(t * 50)); st().path([(W0 - 1.8, -6, 2.0), (W0 - 1.7, -10.5, 2.3), c.hand("L")], 1); cam(t, [(0, (W0 - .4, -9.2, 4.3), (W0, CY, 4.2), 40), (T, (W0 - .3, -9.8, 4.4), (W0, CY, 4.3), 40)])
@shot("a62_dontlook", 72.12, set="woods", mood="woods")
def _(t, T): c = cutstand(t, [(0, dict(aL=(60, 4, 10), head=(8, 0, 0))), (.3, dict(aL=(112, 0, 30), head=(18, 36, 0), lean=(4, 0, 26)))], .8); X["key"] = 2.2; X["rimk"] = 2.2; cam(t, [(0, (W0 - 1.2, -10.4, 4.7), (W0, CY, 4.5), 42), (T, (W0 - 1.0, -10.8, 4.7), (W0, CY, 4.5), 42)])
@shot("a63_voice", 72.82, set="woods", mood="woods")
def _(t, T): act("finn", W0, -7, 0, t, [(0, dict(aL=(20, 8, 0), aR=(20, 8, 0), lean=(-3, 0, 0))), (.8, dict(aL=(12, 8, 0), aR=(34, 8, 0), lean=(5, 0, 0), head=(-2, 0, 5)))], [(0, "scared"), (.55, "awe"), (1.05, "worried")]); cam(t, [(0, (W0 - .5, -12.4, 4.6), (W0, -7, 4.4), 42), (T, (W0 - .4, -11.5, 4.7), (W0, -7, 4.55), 44)])
# ---------------- how Sam became the Cutter
@shot("a64_cameback", 74.30, mood="back")
def _(t, T): y = 9 - 2.6 * t; r = act("sam", 0, y, 0, t, walk(t, 2.0, 30, 22, 2, aR=(76, 0, 16)), "smile", live=False); st().path([r.hand("R") + V((.1, -.3, .1)), (1.4, y - 4, 2.8), (4, -2, 4.6), (9, 1.5, 9)], .95); X["rimk"] = 1.5; cam(t, [(0, (1.9, y - 7.2, 3.6), (0, y, 4.0), 33), (T, (1.5, y - 6.8, 3.4), (0, y, 4.1), 33)], linear=True)
@shot("a65_caught", 75.44, mood="night")
def _(t, T): k = back(t / .35); r = act("sam", 0, 3, 0, t, [(0, dict(aR=(40, 6, 0))), (.45, dict(aR=(40, 20, 0), aL=(40, 20, 0), lean=(-4, 0, 0), head=(-10, 24, 0)))], [(0, "smile"), (.35, "scared")]); c = act("cutter", .5, 6.4, 0, t, dict(lean=(8, 0, 0), aL=(96, 30, 0), aR=(70, 30, 0), head=(18, 0, 0)), "sad", z=-3.2 + 3.2 * k, scale=1.42, live=False); X["rimk"] = 2.1; scis((-3.0, 4.0, 4.4), (12, 0, 0), 16, 1.2); cam(t, [(0, (.4, -4.8, 2.6), (.1, 4, 5.0), 28), (T, (.3, -4.2, 2.3), (.1, 4, 5.3), 28)], shake=.02)
@shot("a66_takejob", 76.74, mood="night")
def _(t, T): c = act("cutter", 3.6, 4, -70, t, dict(aR=(78, 0, 4), aL=(6, 6, 0), head=(16, 0, 0), lean=(5, 0, 0)), "sad", scale=1.42); s = act("sam", -2.6, 3.2, 72, t, dict(aL=(24, 8, 0), aR=(24, 8, 0), head=(-14, 0, 0), lean=(-5, 0, 0)), "worried+u"); h = c.hand("R", 1.7); scis((h.x - .3, h.y - .3, 3.0), (0, 0, 8), 5, 1.15); X["rimk"] = 1.7; cam(t, [(0, (-1.2, -8.4, 3.4), (.4, 3.6, 4.3), 28), (T, (-.8, -7.8, 3.3), (.4, 3.6, 4.4), 29)])
@shot("a67_orcut", 77.82, mood="night")
def _(t, T): s = act("sam", -1.5, 6.4, 30, t, dict(aR=(64, 0, 20), aL=(74, 0, 20), lean=(-3, 0, 0)), "scared"); h = s.hand("L"); st().path([h + V((.1, -.2, .1)), (.7, 3.2, 3.5), (3.4, -1.0, 3.2)], 1); k = min(1, t / 1.0); scis((-2.7, 1.8, 2.75), (0, 90, 25), 24 - 11 * k); X["rimk"] = 1.7; cam(t, [(0, (.6, -5.6, 5.2), (-.4, 4.4, 4.0), 33), (T, (.4, -5.0, 4.9), (-.4, 4.4, 4.0), 35)])
# ---------------- "Why didn't you tell me?"
@shot("a68_why", 79.00, set="woods", mood="woods")
def _(t, T): act("finn", W0, -9, 0, t, dict(aL=(34, 26, 0), aR=(34, 26, 0), lean=(6, 0, 0), head=(-2, 0, -5)), "worried"); cam(t, [(0, (W0 + .6, -14.6, 4.5), (W0, -9, 4.3), 41), (T, (W0 + .5, -14.2, 4.5), (W0, -9, 4.35), 41)])
@shot("a69_allowed", 79.84, set="woods", mood="woods")
def _(t, T): c = cutstand(t, [(0, dict(head=(6, 30, 0), aL=(60, 0, 20))), (.7, dict(head=(12, 0, 0), aL=(112, 0, 34), lean=(5, 0, 0)))], .8); X["rimk"] = 1.6; X["key"] = 2.4; X["rimk"] = 2.2; cam(t, [(0, (W0 + 1.0, -10.0, 4.2), (W0, CY, 4.5), 41), (T, (W0 + .8, -10.4, 4.3), (W0, CY, 4.6), 43)])
@shot("a70_checked", 81.34)
def _(t, T): r = act("cutter", 3.4, 1.7, 90, t, [(0, dict(aR=(52, 8, 0), head=(-20, 0, 0))), (.4, dict(aR=(52, 8, 0), head=(-20, 0, 0), aL=(140, 14, 0))), (T, dict(aR=(52, 8, 0), head=(-20, 0, 0), aL=(140, 26, 0)))], "sad"); carry(t, r, 5, tilt=(0, 0, 90)); act("finn", 11.4, 1.5, -10, t, dict(head=(14, 0, 14)), "neutral+blink", z=5.6); X["rimk"] = 1.6; cam(t, [(0, (-5.6, -2.8, 2.6), (6.4, 1.6, 7.2), 25), (T, (-4.8, -2.4, 2.4), (6.4, 1.6, 7.5), 25)])
# ---------------- midnight
@shot("a71_tower", 82.78)
def _(t, T): X["moonat"] = (110, 560, 330); hands(-.004, -.13 * (1 - ez((t - .5) / .2))); X["bell"].rotation_euler = (0, .5 * math.sin(t * 5.2), 0); cam(t, [(0, (-4, 58, 17), (0, 87, 29), 34), (T, (-3, 61, 19), (0, 87, 30), 34)], shake=.05)
@shot("a72_open", 84.62, set="woods", mood="red")
def _(t, T): k = ez((t - .55) / .7); c = cutstand(t, [(0, {}), (.6, dict(aR=(70, 16, 0), head=(4, -30, 0))), (1.0, dict(aR=(80, 34, 0), aL=(60, 26, 0), head=(-10, -30, 0), lean=(-7, 0, 0)))], 1.0, sciss=False); h = c.hand("R"); glow(.9 * k); X["rimk"] = 2; scis((h.x + .5 * k, h.y + .4, h.z + 1.5 * k), (0, 0, 180), 5 + 25 * k + 1.5 * math.sin(t * 40) * k); cam(t, [(0, (W0 + 1.7, -7.4, 3.3), (W0 + .7, CY, 4.6), 31), (T, (W0 + 1.6, -8.4, 2.8), (W0 + .7, CY, 5.2), 31)], shake=.03)
FY = -8.0  # Finn's end; the string hangs between them along y, the scissors come in from the side
def fight(t, prog, finn=None, face="scared", hold=True, op=26, hood=True, cf="cry", pose=None):
    """Finn (y -8) and Sam (y -16), string between, scissors pointing across it. prog 0..1 = how far the blades have closed"""
    a = act("finn", W0 - .4, FY, 0, t, finn or dict(aL=(72, 0, 14), aR=(20, 14, 0), lean=(-5, 0, 0)), face); c = cutstand(t, pose or dict(aL=(74, 0, 16), aR=(74, 20, -6), lean=(-12, 0, 0), head=(4, -10, 0)), 2.5, cf, sciss=False, hood=hood); ha, hc = a.hand("L"), c.hand("L"); mid = (ha + hc) / 2; s = st(); s.tie(ha, hc, .12, .03, t, 1.15); o = 1.4 + op * (1 - prog) + .6 * math.sin(t * 44); glow(1.0); scis((mid.x + 3.3, mid.y, mid.z), (0, -90, 0), o); return a, c, mid
@shot("a73_turned", 86.74, set="woods", mood="red")
def _(t, T):
    a = act("finn", W0 - .4, FY, 0, t, [(0, dict(aL=(72, 0, 14))), (.5, dict(aL=(72, 0, 14), aR=(50, 30, 0), lean=(-9, 0, 0)))], "scared"); c = cutstand(t, dict(aL=(74, 0, 16), aR=(80, 30, 0), head=(0, -20, 0)), 1.5, sciss=False); ha, hc = a.hand("L"), c.hand("L"); mid = (ha + hc) / 2; st().tie(ha, hc, .12, .03, t, 1.15); k = ez(t / .8); p = V((W0 - 2.2, CY + 1.4, 5.6)).lerp(mid + V((3.3, 0, 0)), k); glow(1); scis(p, (0, -90 * k, 180 * (1 - k)), 27); X["side"] = 1; cam(t, [(0, (W0 + 9.2, -9.0, 4.6), (W0 + .3, -12, 3.9), 27), (T, (W0 + 8.6, -9.6, 4.2), (W0 + .3, -12, 3.7), 28)], shake=.03)
@shot("a74_holding", 87.98, set="woods", mood="red")
def _(t, T):
    c = act("cutter", W0 + 1.2, -15.2, 180, t, dict(aL=(78, 0, 6), aR=(78, 0, 6), lean=(-14 + 2 * math.sin(t * 30), 0, 0), lL=(26, 6, 0), lR=(-18, 6, 0), head=(6, 0, 0)), "cry"); st().path([(W0 - 3.6, -8.8, 3.6), (W0 - .5, -11.6, 3.15), (W0 + 4, -14.6, 3.0)], 1.15); glow(1); scis((W0 + 1.3, -13.3, 3.1), (-82, 0, 0), 25 - 6 * t / T + math.sin(t * 40)); cam(t, [(0, (W0 - 1.6, -6.6, 5.7), (W0 + .9, -14, 3.6), 30), (T, (W0 - 1.2, -7.4, 5.6), (W0 + .9, -14, 3.8), 31)], shake=.04)
@shot("a75_cantstop", 89.56, set="woods", mood="red")
def _(t, T): j = math.sin(t * 40); c = act("cutter", W0, -15, 180, t, dict(aL=(86 + j, 0, 8), aR=(86 - j, 0, 8), lean=(4, 0, 0), head=(-4 + j, 6 * math.sin(t * 7), 0)), "cry"); glow(1.1); scis((W0, -13.2, 2.9), (-80, 0, 0), 17 - 3 * t); X["key"] = 2.0; X["rimk"] = 2.2; cam(t, [(0, (W0 + .4, -8.2, 5.2), (W0, -15, 4.4), 41), (T, (W0 + .3, -9.0, 5.1), (W0, -15, 4.6), 41)], shake=.05, roll=3)
@shot("a76_closing", 91.38, set="woods", mood="red")
def _(t, T): a, c, m = fight(t, .1 + .45 * t / T); X["side"] = 1; cam(t, [(0, (m.x - 2.2, m.y + 4.6, m.z + 1.9), (m.x + .7, m.y, m.z), 38), (T, (m.x - 1.9, m.y + 3.9, m.z + 1.6), (m.x + .5, m.y, m.z), 41)], shake=.03)
@shot("a77_fouryears", 92.40, set="woods", mood="red")
def _(t, T): act("finn", W0, FY, 0, t, dict(aL=(72, 0, 14), aR=(20, 14, 0), head=(0, 12 * math.sin(t * 5), 0)), "worried"); cam(t, [(0, (W0 - .8, -13.6, 4.5), (W0, FY, 4.4), 41), (T, (W0 - .6, -13.0, 4.5), (W0, FY, 4.5), 41)])
@shot("a78_gotit", 93.62, set="woods", mood="red")
def _(t, T): act("finn", W0, FY, 0, t, dict(aL=(72, 0, 14), aR=(20, 14, 0), head=(-3, 0, 0)), [(0, "worried"), (.36, "awe")]); k = back((t - .3) / .3) if t > .3 else 0; cam(t, [(0, (W0 - .4, -13.0 + 1.9 * k, 4.6), (W0, FY, 4.55), 41), (T, (W0 - .3, -12.7 + 1.9 * k, 4.6), (W0, FY, 4.6), 41)], linear=True)
@shot("a79_seenme", 94.66)
def _(t, T): r = act("cutter", 4.2, 1.6, 90, t, dict(aR=(20, 8, 0), head=(-26, 0, 0)), "sad"); inwin(t, "neutral+r", dict(aL=(30, 6, 0), aR=(30, 6, 0))); X["rimk"] = 1.6; cam(t, [(0, (.6, .2, 4.9), (9.4, 1.5, 9.4), 25), (T, (1.2, .3, 5.0), (9.4, 1.5, 9.6), 27)])
@shot("a80_neversaw", 95.62, set="woods", mood="red")
def _(t, T): c = cutstand(t, dict(aL=(74, 0, 16), aR=(74, 20, 0), head=(-2, 0, 0)), 1.2, sciss=False); X["rimk"] = 1.8; X["key"] = 2.0; X["rimk"] = 2.2; cam(t, [(0, (W0, -11.0, 4.7), (W0, CY, 4.65), 42), (T, (W0, -12.0, 4.7), (W0, CY, 4.68), 44)])
@shot("a81_grabbed", 96.60, set="woods", mood="red")
def _(t, T):
    k = ez(t / .5); d = ez((t - 1.12) / .3); y = -11.4 - 1.5 * k; a = act("finn", W0 - .7, y, 6, t, [(0, dict(aL=(40, 10, 0), aR=(40, 10, 0), lean=(12, 0, 0), lL=(26, 0, 0), lR=(-26, 0, 0))), (.5, dict(aL=(124, 0, 8), aR=(124, 0, 8), lean=(7, 0, 0))), (1.12, dict(aL=(126, 0, 8), aR=(126, 0, 8), lean=(5, 0, 0))), (1.45, dict(aL=(66, 6, 4), aR=(66, 6, 4), lean=(6, 0, 0)))], "determined", live=False)
    c = cutstand(t, dict(aL=(40, 16, 0), aR=(40, 16, 0), head=(6 - 6 * d, 0, 0)), 1.0, "worried", sciss=False, hood=d < .62)
    if d < .62: c.hoodup.rotation_euler = (math.radians(58 * d), 0, 0)
    else: c.hoodup.rotation_euler = (0, 0, 0)
    X["side"] = 1; cam(t, [(0, (W0 + 6.6, -11.4, 4.7), (W0 - .1, -14.3, 4.3), 32), (T, (W0 + 5.6, -10.4, 4.8), (W0 + .1, -14.9, 4.5), 34)], shake=.02)
# ---------------- "Same messy hair. Same big ears." "Hi, Sam. I see you."
@shot("a82_same", 98.40, set="woods", mood="woods")
def _(t, T): c = cutstand(t, [(0, dict(head=(16, 0, 0), aL=(20, 8, 0), aR=(20, 8, 0))), (.7, dict(head=(0, 0, 0), aL=(16, 8, 0), aR=(16, 8, 0)))], .3, [(0, "worried"), (.95, "smile+tear")], sciss=False, hood=False); X["rimk"] = 1.4; cam(t, [(0, (W0 - .6, -10.4, 4.8), (W0, CY, 4.6), 42), (T, (W0 - .4, -11.4, 4.8), (W0, CY, 4.65), 42)])
@shot("a83_hisam", 100.22, set="woods", mood="woods")
def _(t, T): act("finn", W0, -12, 0, t, [(0, dict(aL=(20, 8, 0), aR=(20, 8, 0))), (.3, dict(aL=(16, 6, 0), aR=(140, 16, 0), head=(0, 0, 6))), (T, dict(aL=(16, 6, 0), aR=(140, 30, 0), head=(0, 0, 3)))], [(0, "smile"), (1.0, "smile+tear")]); cam(t, [(0, (W0 + .5, -17.8, 4.6), (W0, -12, 4.35), 41), (T, (W0 + .4, -17.2, 4.6), (W0, -12, 4.45), 41)])
# ---------------- "The scissors stopped, one inch from the string. And they fell."
@shot("a84_inch", 101.84, set="woods", mood="woods")
def _(t, T): k = ez(t / .4); st().path([(W0 - .3, -4, 3.3), (W0, -11.4, 3.2), (W0 - .3, -18, 3.3)], 1.3); glow(1.0 * (1 - ez((t - .6) / .5))); scis((W0 + 3.3, -11.4, 3.2), (0, -90, 0), 12 - 7.6 * k); cam(t, [(0, (W0 - 2.0, -7.6, 4.8), (W0 + .5, -11.4, 3.2), 42), (T, (W0 - 1.5, -8.2, 4.4), (W0 + .3, -11.4, 3.2), 46)])
@shot("a85_fell", 103.32, set="woods", mood="woods")
def _(t, T): k = min(1, max(0, t - .08) / .42); z = 3.2 - 3.0 * k * k + (.35 * abs(math.sin((t - .5) * 12)) * math.exp(-(t - .5) * 6) if t > .5 else 0); st().path([(W0 - .3, -4, 3.3), (W0, -11.4, 3.2), (W0 - .3, -18, 3.3)], 1.1); scis((W0 + 1.6, -11.4, z), (78 * k, -90 + 10 * k, 0), 4.4 + 9 * k); cam(t, [(0, (W0 - 4.4, -5.8, 3.4), (W0 + .3, -11.4, 2.2), 32), (T, (W0 - 4.2, -6.2, 3.0), (W0 + .3, -11.4, 1.3), 32)], shake=.03)
# ---------------- "The black coat turned to dust. And my best friend was just a kid again."
@shot("a86_dust", 104.32, set="woods", mood="woods")
def _(t, T):
    b = .5; dust(max(0, t - b + .28), W0, CY, 180) if t > b - .28 else None
    if t < b: cutstand(t, dict(aL=(20, 14 + 30 * ez(t / b), 0), aR=(20, 14 + 30 * ez(t / b), 0), head=(10, 0, 0)), .6, "worried", sciss=False, hood=False)
    else: act("sam", W0, CY, 180, t, [(b, dict(aL=(20, 44, 0), aR=(20, 44, 0), head=(16, 0, 0))), (b + .5, dict(aL=(44, 10, 0), aR=(44, 10, 0), head=(18, 0, 0))), (T, dict(aL=(30, 10, 0), aR=(30, 10, 0), head=(0, 0, 0)))], [(0, "worried"), (.95, "smile")])
    X["rimk"] = 1.6; cam(t, [(0, (W0 - 1.5, -7.6, 3.6), (W0, CY, 3.7), 32), (T, (W0 + .6, -7.9, 3.6), (W0, CY, 3.8), 32)])
@shot("a87_kid", 105.72, set="woods", mood="woods")
def _(t, T): h = ez((t - .35) / .4); a = act("finn", W0 - 2.8 + .3 * h, -13, 24, t, [(0, dict(aL=(14, 8, 0), head=(0, 14, 0))), (.6, dict(aL=(64, 4, 12), head=(0, 14, 0)))], "happy"); b = act("sam", W0 + 2.8 - .3 * h, -13, -24, t, [(0, dict(aR=(14, 8, 0), head=(0, -14, 0))), (.6, dict(aR=(64, 4, 12), head=(0, -14, 0)))], [(0, "smile"), (.5, "happy")], seed=2); st().tie(a.hand("L"), b.hand("R"), .3, .03, t); cam(t, [(0, (W0, -22.4, 4.2), (W0, -13, 3.9), 34), (T, (W0, -21.4, 4.3), (W0, -13, 4.0), 34)])
# ---------------- walking home; the bike
def home(t, fa="smile", fb="smile", ha=(0, -4, 0), hb=(0, 4, 0)): y = 24 - 2.7 * t; a = act("finn", -2.4, y, 0, t, walk(t, 1.9, 26, 18, 2, head=ha), fa, live=False); b = act("sam", 2.4, y + .2, 0, t, walk(t + .35, 1.9, 26, 18, 2, head=hb), fb, live=False); st().tie(a.hand("L"), b.hand("R"), .45, .03, t); return y
@shot("a88_home", 107.26, mood="back")
def _(t, T): y = home(t); cam(t, [(0, (.3, y - 11.5, 3.4), (0, y, 4.3), 32), (T, (.3, y - 11, 3.4), (0, y, 4.3), 32)], linear=True)
@shot("a89_bike", 107.92, mood="back")
def _(t, T): y = home(t + .66, "smile", "grin", (0, 18, 0), (0, -30, 0)); cam(t, [(0, (-.2, y - 7.4, 4.4), (1.3, y, 4.2), 38), (T, (.1, y - 7.0, 4.4), (1.3, y, 4.3), 38)], linear=True)
@shot("a90_sold", 109.22, mood="back")
def _(t, T): y = home(t + 1.96, "sly" if t < .45 else "worried+l" if t < .95 else "worried+r", "smile", (3, -12, 0), (0, -26, 0)); cam(t, [(0, (-2.5, y - 6.6, 4.5), (-1.9, y, 4.35), 41), (T, (-2.3, y - 5.6, 4.5), (-1.9, y, 4.45), 42)], linear=True)
# ---------------- morning: the scissors are gone
def digm(t, k=0): F.COL["shovel"].hide_render = False
@shot("a91_morning", 110.74, set="woods", mood="morn")
def _(t, T):
    y = 9 - 2.8 * t; a = act("finn", W0 - 1.9, y, 0, t, walk(t, 1.9, 26, 18, 2, aR=(40, 14, 0)), "smile", live=False); act("sam", W0 + 1.9, y + .3, 0, t, walk(t + .3, 1.9, 26, 18, 2), "happy", live=False); digm(t); h = a.hand("R"); X["shovel"].location = (h.x - .1, h.y, h.z + .4); X["shovel"].rotation_euler = (.25, 0, 0); X["side"] = 1; cam(t, [(0, (W0 + .6, y - 10.6, 3.2), (W0, y, 4.0), 30), (T, (W0 + .4, y - 9.6, 3.2), (W0, y, 4.0), 30)], linear=True)
@shot("a92_bury", 112.06, set="woods", mood="morn")
def _(t, T): digm(t); X["shovel"].location = (W0 - 3.2, 1.2, 2.1); X["shovel"].rotation_euler = (0, 0, .3); a = act("finn", W0 - 1.7, 2.6, 0, t, [(0, dict(head=(4, 0, 0))), (.55, dict(head=(24, 0, 0), lean=(10, 0, 0)))], [(0, "smile"), (.6, "worried")]); b = act("sam", W0 + 1.7, 2.6, 0, t, [(0, dict(head=(4, 0, 0))), (.65, dict(head=(24, 0, 0), lean=(10, 0, 0)))], [(0, "smile"), (.7, "scared")]); X["side"] = 1; cam(t, [(0, (W0, -5.2, 3.2), (W0, 2.6, 3.9), 30), (T, (W0, -4.8, 3.0), (W0, 2.6, 4.0), 31)])
@shot("a93_gone", 113.04, set="woods", mood="morn")
def _(t, T): F.COL["dig"].hide_render = False; X["side"] = 1; cam(t, [(0, (W0 + .3, -8.0, 7.6), (W0, -2.2, .1), 30), (T, (W0 + .3, -7.0, 6.2), (W0, -2.2, .1), 32)])
# ---------------- "So if there's a friend you haven't seen in a long time, go see them, because"
@shot("a94_friend", 113.72, mood="back")
def _(t, T): a, b = two(t, 3.4, "smile", "happy", dict(aL=(64, 4, 12), head=(0, 14, 0)), dict(aR=(64, 4, 12), head=(0, -14, 0)), 2.5, ra=24, rb=-24); st().tie(a.hand("L"), b.hand("R"), .3, .04, t); cam(t, [(0, (-.5, -5.6, 4.3), (0, 3.4, 4.0), 36), (T, (.4, -5.1, 4.3), (0, 3.4, 4.1), 36)])
@shot("a95_goseethem", 115.12, mood="night")
def _(t, T):
    a = act("finn", -2.4, -2, 176, t, dict(aL=(14, 8, 0), aR=(8, 5, 0)), "smile"); b = act("sam", 2.4, -2, 184, t, {}, "smile"); st().tie(a.hand("R") * .0 + a.hand("L") * 1.0, b.hand("R") * 1.0, 1.0, .02, t) if False else None; r = cutwalk(0, 30, 2.4, t, op=snip(t, .74, 2, 24)); X["rimk"] = 1.7; X["moonat"] = (-20, 560, 170); cam(t, [(0, (0, -12, 5.6), (0, 10, 4.6), 34), (T, (0, -6.5, 5.4), (0, 20, 4.4), 40)])
