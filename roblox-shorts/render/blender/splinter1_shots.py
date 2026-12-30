import splinter_world
# The Splinter: look test shots (style check before the film)
FACES = {k: ("neutral", "smile", "grin", "shout", "scared", "determined", "awe", "sly") for k in ("kip", "rory")}
@shot("a_fist", 0.0, "arena")
def _(t, T): r = act("kip", 1.0, -14, 8, t, dict(aR=(150, 22, 6), aL=(10, 12, 0)), "determined"); at(use("splint"), r.hand("R")); k = min(1, t / 1.2); at(use("wfist"), (3, 15, -30 + 34 * back(k)), (0, 0, 6)); at(use("rubble"), (3, 13, 0)); at(use("dust"), (3, 13, 0), (0, 0, t * 6), 1.1); push(t, T, (-2.6, -27, 1.9), (-2.3, -25.8, 1.9), (1.4, -10, 8.0), 24, fstop=11)
@shot("b_rival", 3.0, "arena")
def _(t, T): r = act("rory", 1.4, -8, 16, t, dict(aR=(64, 46, 0), aL=(52, 40, 0)), "grin"); splinter_world.fire(r); act("kip", -3.6, -13.6, 205, t, None, "neutral"); push(t, T, (-1.6, -17.6, 4.9), (-1.3, -16.9, 4.8), (.6, -8, 4.2), 30, fstop=6)
@shot("c_jack", 6.0, "arena")
def _(t, T): at(use("jack"), (1.0, 4, 0), (0, 0, 24), 1.7); X["saw"].rotation_euler = (t * 14, 0, 0); act("kip", -4.4, -12, 200, t, dict(aL=(30, 30, 0), aR=(30, 30, 0)), "neutral"); push(t, T, (-3.4, -25, 2.4), (-3.0, -23.8, 2.4), (.6, 0, 8.0), 25, fstop=10)
@shot("d_titan", 9.0, "arena", "doom")
def _(t, T): at(use("titan"), (0, 150, -44 + 12 * t / T), (0, 0, 0), 2.05); [setattr(h.rotation_euler, "y", math.radians(sx * (28 + 23 * k + 4 * math.sin(t * 1.6 + k)))) for h, sx, k in X["tarms"]]; act("kip", 0, -16, 180, t, dict(aL=(40, 40, 0), aR=(40, 40, 0)), "neutral"); push(t, T, (1.6, -29, 2.0), (1.3, -27.6, 2.0), (0, 20, 24), 19, fstop=16)
@shot("e_grab", 12.0, "arena")
def _(t, T): [at(use(f"warm{k}"), p, r, s) for k, (p, r, s) in enumerate((((-3.0, -5, 0), (0, 24, -70), 1.0), ((4.6, -4.6, 0), (0, -26, 70), 1.0), ((1.2, -1, 0), (8, 0, 0), 1.25)))]; act("rory", .8, -5.4, 4, t, dict(aL=(120, 40, 0), aR=(130, 44, 0), lL=(20, 10, 0), lR=(-20, 10, 0)), "shout", z=3.4); push(t, T, (-2.2, -21, 3.4), (-2, -20, 3.4), (.8, -5, 6.0), 27, fstop=9)
