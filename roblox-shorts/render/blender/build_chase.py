"""Assets for "My House Fights Monsters" (Christmas Eve): bpyenv python blender/build_chase.py [city house titan bits]
-> assets/chase/city.glb (the titan city in snow, at night, every string of flags a string of bulbs), <v>_{head,torso,arm,leg}.glb (a house worn as
armour by a scaled R6 actor: gable head with window eyes, garage-door fists, chimney cannon; v = home, h1, h2, h3), ice_*.glb (the Big Cold), bits."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, r6
import build_titancity as C, build_titan as T, build_bvg as B
OUT = os.path.join(HERE, "..", "assets", "chase"); os.makedirs(OUT, exist_ok=True)
P = lambda **k: C.PAL.update({a: (b if isinstance(b, tuple) else (b,)) + ((.8, 0) if not isinstance(b, tuple) else (.8, 0)[len(b) - 1:]) for a, b in k.items()})
P(bred=("#ff3b30", .4, 3.2), bgrn=("#35e06a", .4, 2.6), bgold=("#ffc24a", .4, 3.4), bblu=("#3fa8ff", .4, 3.0), snowa="#c9dcfa", snowb="#b2caf0", snowc="#a0bbe8", icer="#9fb8d8", pine0="#1f5a48", pine1="#2a6e54", hglow=("#ffa62e", .4, 1.7))
BULB = ("bred", "bgold", "bgrn", "bblu")


def winter():
    P(cpave="#dfeaf8", cpaved="#c4d6ee", cpavel="#eef5ff", croad="#8ea4c4", cmount="#5f7fb8", cmountd="#4f6ca4", chill="#b9cdea", chilld="#a3bbdf", cleaf0="#2a6a50", cleaf1="#3a7e5c", cleaf2="#1f5644", cglass=("#3b5f96", .2),
      cglow=("#ffa838", .4, 1.4), cfara="#5b78ae", cfarb="#6d88ba", cfarc="#8a7fae", ctrim=("#e8eefb", .6), cstone="#a9b4c8", cstoned="#7685a2", cplas0="#e0b878", cplas3="#d8d0c8")
    o_win, o_roof, o_house, o_tree, o_car = C.window, C.roof, C.house, C.tree, C.car
    def window(g, x, y, z, w=1.3, h=1.7, shutter=None, flowers=False, lit=False, rng=random):
        o_win(g, x, y, z, w, h, shutter, False, lit or rng.random() < .62, rng); g.box("snowa", (w + .6, .2, .4), (x, y - h / 2 - .06, z + .16), ch=.08)
        if flowers: [g.blob("cleaf1", .24, (x - w / 2 + k * w / 4, y - h / 2 + .12, z + .35), k) for k in range(5)]; [g.blob(BULB[k % 4], .1, (x - w / 2 + .15 + k * w / 4, y - h / 2 + .2, z + .55), k) for k in range(4)]
    def roof(g, w, d, y, rise, tones, rng):
        o_roof(g, w, d, y, rise, ("snowa", "snowa", "snowb", "snowa", tones[0]), rng); n = int(w / .7)
        for sg in (1,): [g.blob(BULB[k % 4], .15, (-w / 2 + .3 + k * (w - .6) / n, y - .08, sg * (d / 2 + .62) + (C.roof_back[0])), k) for k in range(n + 1)]
        [g.cyl("bicicle", .1, .5 + .5 * rng.random(), (-w / 2 + .5 + k * (w - 1) / 9, y - .45, d / 2 + .5 + C.roof_back[0]), 5, .01) for k in range(0)]
    def tree(g, x, z, s=1.0, tones=None, seed=0):
        g.at(x, 0, z, seed * 40); g.cyl("cwoodd", .4 * s, 1.6 * s, (0, .8 * s, 0), 7)
        for k in range(4):
            r, y = (2.5 - k * .56) * s, (1.4 + k * 1.55) * s; g.cyl(("pine0", "pine1")[k % 2], r, 2.1 * s, (0, y + 1.05 * s, 0), 9, r * .22); g.cyl("snowa", r * .74, 1.25 * s, (0, y + 1.6 * s, 0), 9, r * .18)
            for q in range(7): a = q * .9 + k; g.blob(BULB[(q + k) % 4], .15 * s, (r * .96 * math.cos(a), y + .16 * s, r * .96 * math.sin(a)), q)
        g.cyl("bgold", .5 * s, .16, (0, 7.9 * s, 0), 5, rx=90)
    def car(g, x, z, yaw, col): o_car(g, x, z, yaw, col); g.box("snowa", (1.9, .3, 2.2), (0, 2.08, -.2), ch=.14); g.box("snowa", (2.1, .2, 1.1), (0, 1.32, 1.6), ch=.09)
    def flags(g, p, q, sag, seed, n=13):
        g.at(); n = n * 2; Q = [tuple(a + (b - a) * k / n for a, b in zip(p, q)) for k in range(n + 1)]; Q = [(x, y - sag * 4 * (k / n) * (1 - k / n), z) for k, (x, y, z) in enumerate(Q)]
        for k in range(n):
            a, b = Q[k], Q[k + 1]; L = math.dist(a, b); c = tuple((u + v) / 2 for u, v in zip(a, b)); h = math.hypot(b[0] - a[0], b[2] - a[2]); yaw = math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0])); g.box("cdark", (L, .06, .06), c, rz=math.degrees(math.atan2(b[1] - a[1], h)), ry=yaw if abs(yaw) > 30 else 0); g.blob(BULB[(k + seed) % 4], .2, (a[0], a[1] - .22, a[2]), k)
    def ground(g):
        g.at(); rng = random.Random(2); g.box("snowc", (240, .4, 240), (0, -.42, -20)); q = 3.6
        for i in range(-6, 7):  # soft snow plates, tiny height steps, so the light has something to catch
            for j in range(-20, 11):
                if abs(i) <= 1 and j < -3: continue
                g.box(rng.choice(("snowa", "snowb", "snowa")), (q + .3, .4, q + .3), (i * q + rng.random() * .4, -.2 + rng.random() * .05, j * q + rng.random() * .4), ch=.18, ry=rng.random() * 14 - 7)
        g.box("croad", (12.6, .3, 60), (0, -.17, -41)); [g.box("snowb", (1.0, .05, 60), (sx, .0, -41), ch=.02) for sx in (-3.4, -1.4, 1.4, 3.4)]
        for sx in (-1, 1):
            for k in range(22): g.blob("snowa", 1.0 + .5 * rng.random(), (sx * (6.7 + rng.random() * .4), .1, -13 - k * 2.4), k, (1, .55, 1.3), .1)
            for k in range(20): g.blob("snowa", 1.1 + .7 * rng.random(), (sx * (15.6 + rng.random() * .6), .1, 32 - k * 2.4), k + 50, (1, .6, 1.3), .1)
    C.window, C.roof, C.tree, C.car, C.flags, C.ground, C.balloon = window, roof, tree, car, flags, ground, (lambda *a: None)


class G(C.Geo):  # the house robot's own scale: everything is written in limb units
    def __init__(s, v): super().__init__(); s.v = v
    def add(s, m, V, F): super().add({"wall": s.v + "wall", "trim": s.v + "trim", "roof": s.v + "roof", "door": s.v + "door", "dark": s.v + "dark", "hglow": s.v + "glow", **({"cwood": "fz1", "cwoodd": "fz2", "cbrick0": "fz2", "cbrick2": "fz1", "cstone": "fz1", "cstoned": "fz2"} if s.v == "frzd" else {})}.get(m, m), V, F)

LOOK = {"home": ("#c8402c", "#fff1dc", "#5a2f33", "#2f8f5a"), "h1": ("#2f8f98", "#f4f0e4", "#2f4a66", "#e0a030"), "h2": ("#e2a93a", "#fff4dc", "#7a4a2a", "#3f6fd0"), "h3": ("#7a5bc0", "#efe8ff", "#3a2f5e", "#e0483c"),
        "h1d": ("#2f8f98", "#f4f0e4", "#2f4a66", "#e0a030"), "frzd": ("#6fa6dc", "#d6ecff", "#4f7fc0", "#5a94d0")}  # d = lights out; frz = frozen solid
P(fz1=("#9cc8f0", .3), fz2=("#6a9cd8", .3))
for v, c in LOOK.items(): P(**{v + "glow": ("#ffa62e", .4, 1.7) if v[-1] != "d" else ("#22335f", .3)}); P(**{v + "wall": c[0], v + "trim": (c[1], .6), v + "roof": c[2], v + "door": (c[3], .5), v + "dark": "#2a2f42"})


def bulbs(g, x0, x1, y, z, n, r=.055): [g.blob(BULB[k % 4], r, (x0 + (x1 - x0) * k / n, y - .03 * (k % 2), z), k) for k in range(n + 1)]
def win(g, x, y, z, w, h, m="hglow", yaw=0):
    g.box("trim", (w + .16, h + .16, .1), (x, y, z), ch=.03); g.box(m, (w, h, .06), (x, y, z + .04)); g.box("trim", (.05, h, .05), (x, y, z + .075)); g.box("trim", (w, .05, .05), (x, y + .02, z + .075)); g.box("snowa", (w + .26, .09, .18), (x, y - h / 2 - .08, z + .06), ch=.03)
def siding(g, w, y0, y1, d, step=.24):
    k = y0 + step
    while k < y1 - .05: g.box("dark", (w + .015, .02, d + .015), (0, k, 0)); k += step
def gable(g, w, d, y, rise, over=.16):
    """Front-facing gable: ridge runs front to back, snow on top, bulbs along both front edges."""
    run = w / 2 + over; ang = math.degrees(math.atan2(rise, run)); L = math.hypot(rise, run)
    g.add("wall", [(-w / 2, y, d / 2), (w / 2, y, d / 2), (0, y + rise * .96, d / 2), (-w / 2, y, -d / 2), (w / 2, y, -d / 2), (0, y + rise * .96, -d / 2)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    for s in (-1, 1):
        c = (s * run / 2, y + rise / 2, 0); g.box("roof", (L + .1, .12, d + .34), (c[0], c[1] + .04, 0), rz=-s * ang, ch=.03); g.box("snowa", (L - .02, .13, d + .26), (c[0] + s * math.sin(math.radians(ang)) * .1, c[1] + .04 + math.cos(math.radians(ang)) * .11, 0), rz=-s * ang, ch=.055); g.box("trim", (L + .08, .13, .06), (c[0], c[1] - .02, d / 2 + .17), rz=-s * ang)
        for k in range(8): t = (k + .5) / 8; g.blob(BULB[k % 4], .06, (s * run * t, y + rise * (1 - t) - .06, d / 2 + .24), k)
    g.box("snowa", (.3, .16, d + .3), (0, y + rise + .13, 0), ch=.07)


def h_head(g0): a = g0.add; g0.add = lambda m, V, F: a(m, [(x, y + .62, z + .1) for x, y, z in V], F); _h_head(g0); g0.add = a  # sits high, so the eyes clear the roofline


def _h_head(g):  # the attic: window eyes under angry shutters, a garland for a smile
    g.box("wall", (1.7, 1.02, 1.3), (0, -.14, 0), ch=.04); siding(g, 1.7, -.65, .37, 1.3, .2); [g.box("trim", (.16, 1.04, .16), (s * .8, -.14, .6), ch=.03) for s in (-1, 1)]; gable(g, 1.7, 1.3, .36, 1.0)
    for s in (-1, 1):
        win(g, s * .43, -.02, .68, .52, .5); g.box("dark", (.13, .13, .05), (s * .37, -.04, .77)); g.box("door", (.74, .17, .12), (s * .43, .31, .78), rz=s * 17, ch=.03)
    g.cyl("trim", .24, .12, (0, .82, .66), 12, rx=90); g.cyl("hglow", .18, .14, (0, .82, .67), 12, rx=90)
    for k in range(7): t = k / 6 * 2 - 1; g.blob("pine1", .1, (t * .5, -.5 + .1 * t * t, .72), k); 
    bulbs(g, -.4, .4, -.44, .82, 4, .05); g.box("trim", (1.8, .12, 1.4), (0, -.66, 0), ch=.03)


def h_torso(g):
    g.box("wall", (3.3, 2.5, 1.9), (0, .22, 0), ch=.05); siding(g, 3.3, -1.0, 1.4, 1.9, .24); [g.box("trim", (.22, 2.5, .22), (s * 1.58, .22, .9), ch=.04) for s in (-1, 1)]; g.box("trim", (3.5, .2, 2.1), (0, 1.5, 0), ch=.05); g.box("snowa", (3.44, .16, 2.04), (0, 1.64, 0), ch=.07); bulbs(g, -1.7, 1.7, 1.36, 1.1, 16)
    g.box("trim", (1.02, 1.62, .12), (0, .0, .97), ch=.04); g.box("door", (.8, 1.42, .12), (0, -.05, 1.02), ch=.03); [g.box("dark", (.28, .42, .04), (s * .19, -.4, 1.08), ch=.02) for s in (-1, 1)]; g.blob("bgold", .06, (.3, -.1, 1.12))
    for k in range(12): a = k * math.pi / 6; g.blob("pine1", .1, (.25 * math.cos(a), .34 + .25 * math.sin(a), 1.13), k)
    [g.blob("bred", .055, (.25 * math.cos(a), .34 + .25 * math.sin(a), 1.23), 1) for a in (.4, 1.6, 2.8, 4, 5.2)]; g.box("hglow", (.62, .2, .06), (0, .96, 1.0))
    for s in (-1, 1): win(g, s * 1.05, .62, .97, .56, .7); win(g, s * 1.05, -.42, .97, .56, .6)
    g.box("trim", (3.6, .3, 2.2), (0, -1.12, 0), ch=.06); g.box("roof", (2.9, .1, .7), (0, 1.12, 1.24), rx=16, ch=.03); g.box("snowa", (2.86, .12, .62), (0, 1.21, 1.24), rx=16, ch=.05); bulbs(g, -1.35, 1.35, .98, 1.56, 11)
    for s in (-1, 1):  # dormer shoulders
        o = g.o; g.o = (s * 2.05, -0, 1.18) if False else (s * 2.05, 0.0, 1.18); g.o = (s * 2.05, 0, 1.18); g.o = o
        g.box("roof", (1.35, .16, 1.7), (s * 2.1, 1.42, 0), rz=-s * 24, ch=.04); g.box("snowa", (1.3, .2, 1.64), (s * 2.15, 1.56, 0), rz=-s * 24, ch=.08); [g.blob(BULB[k % 4], .065, (s * 2.72, 1.06, -.75 + k * .25), k) for k in range(7)]
    g.box("cbrick0", (.72, 1.5, .72), (1.12, 2.2, -.4), ch=.04); [g.box("cbrick2", (.74, .03, .74), (1.12, 1.7 + k * .2, -.4)) for k in range(6)]; g.box("cstoned", (.92, .2, .92), (1.12, 3.0, -.4), ch=.05); g.box("snowa", (.9, .1, .9), (1.12, 3.13, -.4), ch=.04); g.cyl("dark", .26, .16, (1.12, 3.14, -.4), 10)


def h_arm(g):  # brick upper arm, a whole garage for a forearm, plank fingers
    g.box("cbrick0", (.72, 1.2, .72), (0, .35, 0), ch=.05); [g.box("cbrick2", (.74, .03, .74), (0, -.1 + k * .2, 0)) for k in range(6)]; g.box("trim", (.95, .16, .95), (0, -.22, 0), ch=.04)
    g.box("wall", (1.5, 1.35, 1.5), (0, -.92, 0), ch=.05); [g.box("trim", (.15, 1.36, .15), (a * .7, -.92, b * .7), ch=.03) for a in (-1, 1) for b in (-1, 1)]; g.box("roof", (1.66, .12, 1.66), (0, -.24, 0), ch=.04); g.box("snowa", (1.62, .14, 1.62), (0, -.13, 0), ch=.06)
    for b in (-1, 1): g.box("trim", (1.12, 1.02, .1), (0, -.96, b * .77), ch=.02); [g.box("dark", (1.1, .025, .02), (0, -1.36 + k * .22, b * .825)) for k in range(5)]; g.box("hglow", (.8, .14, .03), (0, -.58, b * .82))
    bulbs(g, -.72, .72, -.32, .86, 7); g.box("cwoodd", (1.3, .4, 1.2), (0, -1.75, 0), ch=.08)
    for k in range(4): x = -.5 + k * .333; g.box("cwood", (.29, .78, .42), (x, -2.0, .5), ch=.06, rx=14); g.box("cwood", (.29, .42, .6), (x, -2.32, .2), ch=.06)
    g.box("cwood", (.32, .7, .4), (-.72, -1.85, .25), ch=.06, rz=-18)


def h_leg(g):  # stone foundation, front steps for feet
    g.box("cstone", (.95, 1.6, .95), (0, .25, 0), ch=.07); rng = random.Random(3)
    for k in range(6):
        for q in range(2): [g.box(rng.choice(("cstone", "cstoned")), (.42, .22, .08), (-.24 + q * .48, -.38 + k * .25, b * .48), ch=.03) for b in (-1, 1)]
    g.box("trim", (1.12, .16, 1.12), (0, -.55, 0), ch=.04); g.box("cstoned", (1.24, .9, 1.2), (0, -1.1, 0), ch=.07); g.box("wall", (1.0, .5, .1), (0, -1.05, .62), ch=.03); win(g, 0, -1.02, .66, .5, .26)
    for k in range(3): g.box("cstone", (1.36, .2, 1.5 + k * .28), (0, -1.6 - k * .15, .1 + k * .14), ch=.04); g.box("snowa", (1.3, .06, .26), (0, -1.49 - k * .15, .78 + k * .28), ch=.02)


def bits(nm, root):
    g = C.Geo(); P(shade=("#f2b552", .5, 1.6), carrot="#ff8a2a", coal="#22252c")
    if nm == "roof_rip": o = G("h2"); o.at(yaw=0); s = 3.0; o2 = o.add; o.add = lambda m, V, F: o2(m, [tuple(a * s for a in v) for v in V], F); gable(o, 3.0, 2.6, 0, 1.4); g = o
    if nm == "tiny":  # what is left of the Big Cold
        g.blob("snowa", .8, (0, .65, 0), 1, (1, .9, 1), .03); g.blob("snowa", .58, (0, 1.6, 0), 2, (1, .95, 1), .03); g.cyl("carrot", .1, .5, (0, 1.62, .75), 7, .01, rx=90); [g.blob("coal", .07, (s * .2, 1.8, .5), 1) for s in (-1, 1)]; [g.blob("coal", .05, (x, 1.4 + abs(x) * .3 * -1 + .02, .53), 1) for x in (-.2, -.1, 0, .1, .2)]; [g.blob("coal", .07, (0, .5 + k * .3, .76 - k * .03), 1) for k in range(2)]
        g.cyl("shade", .75, .75, (0, 2.35, 0), 14, .42); g.cyl("cred", .77, .08, (0, 2.0, 0), 14); g.cyl("cred", .44, .06, (0, 2.72, 0), 14); [g.cyl("cwoodd", .05, .9, (s * 1.05, 1.0, 0), 5, rz=s * 60) for s in (-1, 1)]
    if nm == "beam":  # freeze breath: a jagged core of light with ice flying round it; tip at x 0, runs to x -12
        P(bcore=("#d8f8ff", .4, 5.0), bmid=("#5fd8ff", .4, 2.4)); rng = random.Random(4); g.cyl("bcore", .62, 12, (-6, 0, 0), 9, 1.0, rz=90)
        for k in range(26): x = -rng.random() * 11.5; a = rng.random() * 6.3; q = .8 + rng.random() * .75 - x * .05; g.cyl("bmid" if k % 3 else "snowa", .16 + .2 * rng.random(), 1.4 + 1.6 * rng.random(), (x, q * math.cos(a), q * math.sin(a)), 5, .01, rz=90 + rng.random() * 20 - 10)
    if nm == "foyer":  # the hall wall with the front doorway; night outside
        P(fwall="#f2dcb4", fwain="#2f6b52", ftrim=("#fff6e6", .5), fnight=("#2a48b0", .6, .8)); [g.box("fwall", (9, 14, .4), (s * 6.2, 7, 0)) for s in (-1, 1)]; g.box("fwall", (3.6, 7.2, .4), (0, 10.4, 0)); [g.box("fwain", (8.9, 3.2, .5), (s * 6.2, 1.6, 0)) for s in (-1, 1)]; [g.box("ftrim", (8.9, .3, .62), (s * 6.2, 3.3, 0), ch=.05) for s in (-1, 1)]
        [g.box("ftrim", (.45, 7.0, .7), (s * 1.9, 3.5, 0), ch=.06) for s in (-1, 1)]; g.box("ftrim", (4.7, .5, .8), (0, 7.1, 0), ch=.06); g.box("fnight", (5, 8, .1), (0, 3.6, -1.4)); g.box("snowa", (4.6, .5, 1.2), (0, .1, -.9), ch=.15)
        for k in range(40): x = -8 + k * .41; g.blob("pine1", .26, (x, 7.62 if abs(x) < 2.5 else 8.9 - .5 * math.sin((abs(x) - 2.5) / 5.5 * 3.14), .3), k); g.blob(BULB[k % 4], .12, (x, (7.62 if abs(x) < 2.5 else 8.9 - .5 * math.sin((abs(x) - 2.5) / 5.5 * 3.14)) - .1, .56), k)
        for s, c in ((-1, "cred"), (1, "pine0")): g.box("ftrim", (1.9, 2.3, .16), (s * 4.3, 6.1, .26), ch=.05); g.box(c, (1.5, 1.9, .1), (s * 4.3, 6.1, .34)); g.cyl("bgold", .45, .1, (s * 4.3, 6.1, .4), 5, rx=90)
    if nm == "fdoor":  # hinge on the left edge
        P(fdr="#2f8f5a", fdd="#1f6b42"); g.box("fdr", (3.35, 6.7, .28), (1.68, 3.4, 0), ch=.05); [g.box("fdd", (1.1, 2.0, .36), (x, y, 0), ch=.05) for x in (.95, 2.4) for y in (1.7, 5.0)]; g.blob("bgold", .17, (3.0, 3.2, .25)); [g.blob("pine1", .2, (1.68 + .62 * math.cos(k * .524), 4.9 + .62 * math.sin(k * .524), .3), k) for k in range(12)]; [g.blob("bred", .1, (1.68 + .62 * math.cos(a), 4.9 + .62 * math.sin(a), .48), 1) for a in (.4, 1.6, 2.8, 4, 5.2)]
    g.build(root)


if __name__ == "__main__":
    want = sys.argv[1:] or ["city", "house", "titan", "bits"]
    def out(n, fn): r6.reset(); root = r6.empty(n); fn(root); p = os.path.join(OUT, n + ".glb"); r6.export(p); print(n, os.path.getsize(p) // 1024, "KB", flush=True)
    if "house" in want or "frz" in want:
        for v in (["frzd"] if "frz" in want else LOOK):
            for n, fn in (("head", h_head), ("torso", h_torso), ("arm", h_arm), ("leg", h_leg)): out(f"{v}_{n}", lambda root: (lambda g: (fn(g), g.build(root)))(G(v)))
    if "bits" in want: [out(n, lambda root: bits(n, root)) for n in ("roof_rip", "tiny", "beam", "foyer", "fdoor")]
    if "titan" in want:
        T.PLATE, T.UNDER, T.EDGE, T.TIP = ("iceplate", "#a9d2f2"), ("iceunder", "#17305e"), ("iceedge", "#6fb2ea"), ("icetip", "#f2fbff"); T.ice = lambda: B.glow("icelight", "#1fe0ff", 3.2)
        def tor(root):
            T.torso(root); W = ("icescarf", "#d8262f"); T.hull("Scarf", [(x * math.cos(a), .1 + y * math.sin(a), z) for a in [k * math.pi / 8 for k in range(16)] for x, y, z in ((1.28, 1.12, 1.42), (1.12, 1.0, 1.82))], W, root, False, .08)
            T.hull("ScarfT", [(-1.05, -1.2, 1.6), (-.55, -1.3, 1.6), (-1.15, -1.46, -.2), (-.6, -1.5, -.25), (-.8, -1.1, .6), (-1.0, -1.25, .0)], W, root, False, .06); T.hull("ScarfE", [(-1.18, -1.5, -.18), (-.58, -1.54, -.22), (-1.18, -1.48, -.42), (-.58, -1.52, -.46), (-.9, -1.36, -.3)], ("icescarfw", "#fff4e4"), root, False, .04)
        for n, fn in (("ice_head", T.head), ("ice_torso", tor), ("ice_arm", T.arm), ("ice_leg", T.leg)): out(n, lambda root: (fn(root), B.join_by_material(root)))
    if "city" in want:
        winter(); P(cstar=("#f4f8ff", .4, 9.0))
        def night(root):
            C.city(root); g = C.Geo(); rng = random.Random(8)
            for k in range(230): a, e = rng.random() * 6.283, math.radians(9 + 62 * rng.random() ** 1.3); g.blob("cstar", rng.choice((.2, .26, .34, .5)), (170 * math.cos(e) * math.cos(a), 170 * math.sin(e), -20 + 170 * math.cos(e) * math.sin(a)), k)
            g.build(root)
        out("city", night)
