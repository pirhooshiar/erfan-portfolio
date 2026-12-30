# One Day Off, "stuck in your phone": the shots on the clock of the voice (50.7 s). The x-shots are the generated kitchen clip (the frames here are only a stand-in).
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(VWF)), "quit2_shots.py")).read(), "quit2_shots.py", "exec")); OLD2 = {s["name"]: s for s in SHOTS}; SHOTS.clear(); CUTS.clear(); BEEPS[:] = BP6; HELP["glassme"] = ("otis",)
def old2(n, t0, new, d=0.0): o = OLD2[n]; SHOTS.append(dict(name=new, t0=t0, set=o["set"], mood=o["mood"], f=(lambda t, T, f=o["f"]: me and f(t + d, T + d))))
GY = -3.2  # the glass; he stands behind it
def glass(k1=0.0, k2=0.0, at_=(.3, 5.2)):
    if k1 > 0: at(use("crack1"), (A0 + at_[0], GY - .02, at_[1]), (0, 0, 0), k1)
    if k2 > 0: at(use("crack2"), (A0 + at_[0], GY - .04, at_[1]), (0, 40, 0), k2)
def kit(): at(use("kwall"), (A0, 2.9, G - 1.05))
def thumb(x, z, tilt=-28, n="thumb", y=GY - 1.3, s=1.0): at(use(n), (A0 + x, y, z), (0, tilt, 0), s)
def glassme(t, pose, e, y=-1.55, rot=0, x=0.0, z=G, **k): return me(A0 + x, y, rot, t, pose, e, z=z, **k)
PALM = dict(aL=(112, 12, 0), aR=(112, 12, 0))
def bang(t, per=.24): a = 10 * abs(math.sin(math.pi * t / per)); return dict(aL=(104 + a, 10, 0), aR=(114 - a, 10, 0), head=(-2, 3 * math.sin(t * 13), 0))
@shot("a01_in", 0.00, "studio")
def _(t, T):  # frame one: his face, squashed up against the inside of your screen
    town(t); at(use("sunlamp"), SUN); glass(); glassme(t, dict(aL=(122, 26, 0), aR=(122, 26, 0), lean=(6, 0, 0), head=(2, 0, 0)), "scared" if t < .1 else "shout", y=-2.05); push(t, T, (A0 + .1, GY - 4.6, 4.6), (A0 + .1, GY - 4.2, 4.6), (A0, -2, 4.7), 33, fstop=9, hit=[(.9, .1)])
@shot("a02_swipe", 1.64, "studio")
def _(t, T):  # a giant thumb comes in
    town(t, "worried"); at(use("sunlamp"), SUN); glass(); glassme(t, bang(t), "shout", y=-1.9); k = ez(t / .5); thumb(3.4 - 1.5 * k, 1.2 + 1.2 * k + .2 * math.sin(t * 9)); push(t, T, (A0 + .2, GY - 9.4, 4.8), (A0 + .2, GY - 8.8, 4.8), (A0, -2, 4.5), 30, fstop=11, hit=[(.12, .06), (.36, .06), (.6, .06), (.84, .06)])
@shot("a03_stuck", 2.93, "studio")
def _(t, T):  # assemble_phone.py puts this picture on a real phone on the kitchen table
    town(t, "worried"); at(use("sunlamp"), SUN); glass(); glassme(t, bang(t, .3), "shout", y=-1.8); push(t, T, (A0 + .3, GY - 8.8, 4.8), (A0 + .2, GY - 8.4, 4.8), (A0, -2, 4.6), 30, fstop=11)
@shot("b01_hi", 4.32, "studio")
def _(t, T): town(t); at(use("sunlamp"), SUN); glass(); glassme(t, do(t, {}, (.0, "wave", dict(hi=130), .8), (.9, "slump")), "tired"); push(t, T, (A0 + .9, GY - 8.6, 4.4), (A0 + .8, GY - 8.0, 4.4), (A0, -2, 4.4), 31, fstop=8)
@shot("b02_34", 6.78, "studio")
def _(t, T): glass(); glassme(t, do(t, {}, (.1, "nod", dict(a=6))), "annoyed", y=-2.0); push(t, T, (A0 - .5, GY - 5.6, 4.6), (A0 - .4, GY - 5.2, 4.6), (A0, -2, 4.6), 33, fstop=5)
@shot("b03_live", 7.54, "studio")
def _(t, T):  # he knocks on the edge of the phone
    town(t, "neutral"); glass(); glassme(t, do(t, {}, (.1, "point", dict(side="L", up=104, inn=-40)), (.9, "shrug")), "annoyed", x=.5, rot=-14); push(t, T, (A0 - 1.8, GY - 10.4, 5.0), (A0 - 1.6, GY - 9.8, 5.0), (A0 + .2, -2, 5.0), 28, fstop=11)
@shot("c01_sky", 9.20, "studio")
def _(t, T):  # he looks at his pretty pink sky
    glass(); glassme(t, do(t, dict(head=(-24, 0, 0)), (.1, "point", dict(up=150))), "smile"); k = ez(t / 1.2); at(use("thumb"), (A0 - 2.6 + k * 1.2, GY - 1.2, 10.4), (0, 100, 0), 1.25); push(t, T, (A0 + 1.3, GY - 9.6, 2.6), (A0 + 1.2, GY - 9.0, 2.6), (A0, -2, 6.4), 27, fstop=11)
@shot("c02_thumb", 11.16, "studio")
def _(t, T):  # it is your thumb
    glass(); k = ez(t / .28); glassme(t, do(t, {}, (.2, "flinch", dict(up=120, out=20))), "shout", x=.8); thumb(-.9, 2.0 + 3.9 * k, 10, s=1.15); push(t, T, (A0 + .3, GY - 11.0, 5.0), (A0 + .3, GY - 10.4, 5.0), (A0, -2, 4.9), 29, fstop=16, hit=[(.28, .2)])
@shot("d01_hit", 12.16, "studio")
def _(t, T):  # he hits it
    s = .42; glass(back((t - s) / .12) if t > s else 0); glassme(t, do(t, dict(aR=(30, 24, 0), lean=(-6, 0, 0)), (s - .12, "pose", dict(aR=(112, -6, 0), lean=(12, 0, 0)))), "annoyed", y=-2.0); burst((A0 + .3, GY - .4, 5.2), t - s, 9, 2.0, 1.0, False); push(t, T, (A0 + 1.2, GY - 8.2, 4.7), (A0 + 1.1, GY - 7.7, 4.7), (A0, -2, 4.6), 30, fstop=9, hit=[(s, .16)])
@shot("d02_again", 13.14, "studio")
def _(t, T):
    s = .16; glass(1, ez((t - s) / .14) if t > s else 0); glassme(t, do(t, dict(aR=(30, 24, 0), lean=(-6, 0, 0)), (s - .1, "pose", dict(aR=(112, -6, 0), lean=(14, 0, 0)))), "shout", y=-2.0); burst((A0 + .3, GY - .4, 5.2), t - s, 12, 3.0, 1.3, False); push(t, T, (A0 - .6, GY - 6.8, 4.9), (A0 - .5, GY - 6.4, 4.9), (A0, -2, 4.8), 30, fstop=9, hit=[(s, .24)])
@shot("d03_cracked", 13.90, "studio")
def _(t, T):  # it gives way: he comes out through it
    k = ez(t / .6); glass(1, 1); glassme(t, dict(aL=(150, 30, 0), aR=(150, 30, 0), lean=(40 * k, 0, 0)), "scared", y=-2.2 - 4.6 * k, z=G + 1.2 * math.sin(math.pi * min(1, t / .62)) + .3); burst((A0, GY - .5, 5), t, 16, 6, 2.0, False); [sparkle((A0 + sx * 2, GY - 1.4, 5 + sx), t, 9, 2.4, i, 1.4) for i, sx in enumerate((-1, 1))]; push(t, T, (A0 + .2, GY - 13.0, 4.6), (A0 + .2, GY - 13.4, 4.6), (A0, -2, 4.8), 29, fstop=12, hit=[(.02, .3)])
@shot("x01_ai", 14.50, "studio")
def _(t, T): push(t, T, (A0, -12, 4), (A0, -12, 4), (A0, 0, 4), 30)
@shot("x0f_foam", 20.24, "studio")
def _(t, T):  # the burgers at work: he knocks on one
    a = 12 * abs(math.sin(math.pi * t / .3)); town(t); me(A0 - .6, -3.4, -8, t, dict(aL=(30, 6, 0), aR=(52 + a, 0, -4), head=(10, -10, 0)), "annoyed"); at(use("foam"), (A0 + .5, -5.5, 2.3 - .05 * abs(math.sin(math.pi * t / .3))), (0, 0, 0), .72); push(t, T, (A0 + .4, -13.0, 4.6), (A0 + .3, -12.2, 4.6), (A0, -5, 3.9), 30, fstop=9)
@shot("x01b_ai", 22.04, "studio")
def _(t, T): push(t, T, (A0, -12, 4), (A0, -12, 4), (A0, 0, 4), 30)
old2("c02x_feet", 23.56, "e01_tape")
old2("d01_surp", 24.74, "e02_surp")
@shot("x02_ai", 26.20, "studio")
def _(t, T): push(t, T, (A0, -12, 4), (A0, -12, 4), (A0, 0, 4), 30)
@shot("f02_action", 31.24, "studio")
def _(t, T):  # SNAP
    s = .98; glass_ = 0; clap(A0, -6.0, 4.6, t, s, 0, 1.25, "KITCHEN", "TAKE 1"); at(use("sunlamp"), SUN); kit(); burst((A0, -6.6, 5.6), t - s, 10, 2.6, 1.4); push(t, T, (A0 + .3, -13.0, 4.7), (A0 + .2, -12.2, 4.7), (A0, -5, 4.7), 30, fstop=6, hit=[(s, .14)])
@shot("f03_up", 32.36, "studio")
def _(t, T): kit(); me(A0 + .6, -1, 10, t, do(t, dict(head=(4, 0, 0)), (.1, "pose", dict(head=(-22, 12, 0)))), "worried", z=G); push(t, T, (A0 + .8, -7.8, 3.8), (A0 + .8, -7.2, 3.8), (A0 + .6, -1, 4.9), 32, fstop=5)
@shot("f04_light", 33.44, "studio")
def _(t, T): kit(); at(use("sunlamp"), (SUN[0], SUN[1], SUN[2] + .04 * math.sin(t * 9)), (0, 3 * math.sin(t * 3), 0)); push(t, T, (SUN[0] + .3, SUN[1] - 9.4, SUN[2] - .4), (SUN[0] + .3, SUN[1] - 8.6, SUN[2] - .4), (SUN[0], SUN[1], SUN[2]), 31, fstop=8)
@shot("f04b_carl", 34.13, "studio")
def _(t, T): kit(); carl(t, (.2, "tremble"), face="smile", wob=.12, sag=.2); push(t, T, (SUN[0] + .8, SUN[1] - 10.4, 7.2), (SUN[0] + .7, SUN[1] - 9.6, 7.3), (SUN[0], SUN[1], 8.7), 29, fstop=8, hit=[(.2, .14)])
@shot("f05_set", 34.84, "studio")
def _(t, T):  # cameras. Everywhere
    kit(); carl(t); team(t, 0, face="smile"); me(A0, -3.0, 0, t, do(t, {}, (.0, "armsup", dict(a=100, out=40))), "shout"); push(t, T, (A0 + 1.0, -13.4, 5.2), (A0 + .9, -14.6, 5.4), (A0, -2, 5.0), 27, fstop=9, hit=[(.1, .12)])
@shot("f07_eat", 36.48, "studio")
def _(t, T): kit(); me(A0, -4, 0, t, do(t, {}, (.2, "take", dict(a=30))), "scared" if t > .7 else "worried"); med(t, T, A0, -4, 0, 5, d=6.0, h=4.2, tz=4.3)
@shot("g01_foam", 37.44, "studio")
def _(t, T): kit(); r = me(A0, -4, 0, t, dict(aL=(62, 0, 24), aR=(62, 0, 24), head=(14, 0, 0)), "sad"); at(use("foam"), (A0, -5.75, 2.55), (0, 0, 0), .74); push(t, T, (A0 + .6, -13.0, 4.6), (A0 + .5, -12.2, 4.5), (A0, -5, 3.9), 31, fstop=9)
@shot("g02_pick", 39.09, "studio")
def _(t, T):  # two giant fingers: up he goes
    k = ez(t / .35); u = ez((t - .55) / .8); z = 5.6 * u; kit(); me(A0, -4, 0, t, dict(aL=(40 + 30 * math.sin(t * 16), 40, 0), aR=(40 - 30 * math.sin(t * 16), 40, 0), lL=(24 * math.sin(t * 15) * min(1, u * 4), 0, 0), lR=(-24 * math.sin(t * 15) * min(1, u * 4), 0, 0)), "shout", z=z)
    for n, sx in (("thumb", -1), ("finger", 1)): at(use(n), (A0 + sx * (4.4 - 2.75 * k), -4.1, 4.0 + z + 3 * (1 - k)), (0, sx * -124, 0), .8)
    push(t, T, (A0 + .5, -16.0, 5.2), (A0 + .4, -15.2, 7.0), (A0, -4, 5.0 + 2.0 * u), 28, fstop=11, hit=[(.36, .08)])
@shot("g03_back", 40.44, "studio")
def _(t, T):  # plop: back behind the glass
    s = .34; u = max(0, 1 - (t / s) ** 2) if t < s else 0; town(t); at(use("sunlamp"), SUN); glass(); glassme(t, do(t, dict(aL=(120, 40, 0), aR=(120, 40, 0)), (s, "slump")), "shout" if t < s else "annoyed", z=G + 7 * u); puff((A0, -2, .7), t - s, 2.4); push(t, T, (A0 + .4, GY - 11.0, 4.8), (A0 + .3, GY - 10.4, 4.8), (A0, -2, 4.7), 28, fstop=11, hit=[(s, .14)])
@shot("h01_listen", 41.88, "studio")
def _(t, T): glass(); glassme(t, dict(PALM, head=(4, 0, 0)), "worried", y=-1.9); push(t, T, (A0 + .4, GY - 6.6, 4.6), (A0 + .3, GY - 6.2, 4.6), (A0, -2, 4.6), 32, fstop=6)
def sub(t, s=9): k = .09 * math.exp(-max(0, t - s) * 5) * (t > s); at(use("btn"), (A0, GY - .8, 1.5), (-4, 0, 0), .56 * (1 + .04 * math.sin(X["abs"] * 6)) * (1 - k))
@shot("h02_button", 42.40, "studio")
def _(t, T):
    s = .8; town(t); at(use("sunlamp"), SUN); glass(); sub(t, s); glassme(t, do(t, {}, (.05, "point", dict(up=50)), (s - .1, "cheer", dict(h=.4, n=2, per=.4))), "worried" if t < s else "smile"); burst((A0, GY - 1.2, 3.0), t - s, 9, 2.8, 1.3); confetti((A0, GY - .8, 2.4), t - s, 26, 3, 3, 5); push(t, T, (A0 + .2, GY - 11.0, 4.6), (A0 + .1, GY - 10.4, 4.5), (A0, -2, 4.2), 29, fstop=11, hit=[(s, .06)])
@shot("h03_boss", 43.86, "studio")
def _(t, T): boss_(t, (.1, "nod", dict(a=6)), (.8, "shrug")); push(t, T, (OF - 3.0, -4.4, 4.8), (OF - 3.0, -3.8, 4.8), (OF - 3.6, 5.5, 4.9), 30, fstop=6)
@shot("h04_oneday", 46.56, "studio")
def _(t, T): glass(); sub(t); glassme(t, do(t, {}, (.0, "armsup", dict(a=80, out=30)), (.85, "tremble")), "shout"); push(t, T, (A0 - .4, GY - 9.4, 4.6), (A0 - .3, GY - 8.8, 4.6), (A0, -2, 4.4), 30, fstop=9)
@shot("i01_please", 48.70, "studio")
def _(t, T): glass(); glassme(t, dict(PALM, head=(3, 0, 0)), "sad", y=-2.0); push(t, T, (A0 + .2, GY - 6.0, 4.8), (A0 + .1, GY - 5.6, 4.8), (A0, -2, 4.7), 31, fstop=6)
@shot("i02_wait", 50.04, "studio")
def _(t, T):  # the thumb is back
    glass(); k = ez((t - .1) / 1.0); glassme(t, do(t, dict(PALM), (.25, "flinch", dict(up=100, out=14))), "scared" if t < .3 else "worried", y=-2.0); thumb(3.6 - 2.0 * k, 1.0 + 1.9 * k, -28); push(t, T, (A0 + .1, GY - 8.0, 4.8), (A0 + .1, GY - 6.4, 4.8), (A0, -2, 4.6), 30, fstop=11)
subshot("b01b_hi", 5.45, z=1.3, az=-10); subshot("c01b_sky", 10.24, z=1.25, az=8); subshot("f05b_set", 35.65, z=1.4, az=-10); subshot("g01b_foam", 38.24, z=1.3, az=10); subshot("h03b_boss", 45.24, z=1.25, az=-10); subshot("h04b_oneday", 47.53, z=1.3, az=10)
