# Our ocean story: look test (style check before the film)
FACES = {k: ("neutral", "smile", "awe", "scared", "worried", "determined", "shout") for k in ("cove", "cove1", "cove2")}
PZ = 3.2
@shot("a_arm", 0.0, "harbor", "dusk")
def _(t, T): r = act("cove1", 0, -20, 10, t, dict(aR=(84, 40, 0), aL=(20, 16, 0), head=(4, -16, 0)), "awe", z=PZ); at(use("drips"), r.hand("R")); push(t, T, (-1.6, -28.6, 7.8), (-1.3, -27.8, 7.7), (-.2, -20, 7.1), 28, fstop=6)
@shot("b_ship", 3.0, "harbor")
def _(t, T): at(use("column"), (6, 46, -3), (0, 0, t * 20)); at(use("ship"), (6, 46, 28), (6, -8, 24), 1.75); act("cove1", -.6, -12, 184, t, dict(aL=(158, 26, 0), aR=(158, 26, 0)), "neutral", z=PZ); at(use("rain"), (0, -16, 0)); push(t, T, (-2.4, -26, 5.2), (-2.1, -25, 5.2), (3.0, 20, 18), 21, fstop=14)
@shot("c_body", 6.0, "harbor")
def _(t, T): r = act("cove2", 0, -20, 6, t, dict(aL=(52, 34, 0), aR=(52, 34, 0), head=(-2, 6, 0)), "worried", z=PZ); at(use("drips"), r.hand("L")); at(use("rain"), (0, -24, 0)); push(t, T, (-1.2, -30, 7.0), (-1.0, -29, 7.0), (.1, -20, 6.4), 28, fstop=6)
@shot("d_wall", 9.0, "harbor")
def _(t, T): at(use("wall"), (0, 165, -8), (0, 0, 0), (1.15, 1, 1.95)); act("cove1", 0, -10, 180, t, dict(aL=(70, 60, 0), aR=(70, 60, 0)), "neutral", z=PZ); at(use("rain"), (0, -16, 0)); push(t, T, (1.6, -29, 5.6), (1.3, -27.6, 5.6), (0, 20, 21), 19, fstop=16)
