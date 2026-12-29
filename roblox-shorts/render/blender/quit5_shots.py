# One Day Off, "power at 10" opening: one new shot; everything else is cut from the finished film (scenes and helpers: quit2_shots.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(VWF)), "quit2_shots.py")).read().split("# ======")[0])
BEEPS = []
@shot("z01_ten", 0, "studio")
def _(t, T):  # his tenth birthday: he floats up behind the cake, glowing
    town(t, "happy"); at(use("sunlamp"), SUN); lift = .9 * ez(t / .7)
    me(A0, 0, 0, t, do(t, dict(lL=(6, 9, 0), lR=(-8, 9, 0)), (.0, "armsup", dict(a=140, out=44))), "happy", z=G + .5 + lift)
    at(use("cake"), (A0, -2.6, .75), (0, 0, 0), 1.0)
    for i, s in enumerate((-1, 1)): sparkle((A0 + s * 2.5, -.6, 6.6 + lift), t + i * .4, 7, 1.1, i, 1.7)
    sparkle((A0, .8, 4.2 + lift), t, 9, 3.4, 5, 1.4); burst((A0, -.4, 8.2 + lift), t - .05, 10, 2.6, 1.5); confetti((A0 - 3.6, 1.5, 7.4), t + .35, 30, 1, 3.6, 3); confetti((A0 + 3.6, 1.5, 7.4), t + .25, 30, 2, 3.6, 3)
    push(t, T, (A0 + .2, -11.4, 4.3), (A0 + .1, -10.5, 4.5), (A0, 0, 4.9), 29, fstop=8)
