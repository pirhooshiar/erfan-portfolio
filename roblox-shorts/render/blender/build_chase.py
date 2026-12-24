"""Assets for "My House Fights Monsters" (Christmas Eve): bpyenv python blender/build_chase.py [city house titan bits]
-> assets/chase/city.glb (the titan city in snow, at night, every string of flags a string of bulbs), <v>_{head,torso,arm,leg}.glb (a house worn as
armour by a scaled R6 actor: gable head with window eyes, garage-door fists, chimney cannon; v = home, h1, h2, h3), ice_*.glb (the Big Cold), bits."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, r6
import build_titancity as C, build_titan as T, build_bvg as B
OUT = os.path.join(HERE, "..", "assets", "chase"); os.makedirs(OUT, exist_ok=True)
P = lambda **k: C.PAL.update({a: (b if isinstance(b, tuple) else (b,)) + ((.8, 0) if not isinstance(b, tuple) else (.8, 0)[len(b) - 1:]) for a, b in k.items()})
P(bred=("#ff3b30", .4, 3.2), bgrn=("#35e06a", .4, 2.6), bgold=("#ffc24a", .4, 3.4), bblu=("#3fa8ff", .4, 3.0), snowa="#c9dcfa", snowb="#b2caf0", snowc="#a0bbe8", icer="#9fb8d8", pine0="#23664e", pine1="#33815f", hglow=("#ffa62e", .4, 1.7))
CARS = []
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
    def car(g, x, z, yaw, col): CARS.append((x, z, yaw, col))
    def flags(g, p, q, sag, seed, n=13):
        g.at(); n = n * 2; Q = [tuple(a + (b - a) * k / n for a, b in zip(p, q)) for k in range(n + 1)]; Q = [(x, y - sag * 4 * (k / n) * (1 - k / n), z) for k, (x, y, z) in enumerate(Q)]
        for k in range(n):
            a, b = Q[k], Q[k + 1]; L = math.dist(a, b); c = tuple((u + v) / 2 for u, v in zip(a, b)); h = math.hypot(b[0] - a[0], b[2] - a[2]); yaw = math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0])); g.box("cdark", (L, .06, .06), c, rz=math.degrees(math.atan2(b[1] - a[1], h)), ry=yaw if abs(yaw) > 30 else 0); g.blob(BULB[(k + seed) % 4], .2, (a[0], a[1] - .22, a[2]), k)
    def ground(g):
        g.at(); rng = random.Random(2); from mathutils import noise as N
        def hgt(x, z):  # one drifted snow field: soft waves, tyre ruts down the street, trodden plaza
            y = .16 * N.noise((x * .11, z * .11, 0)) + .07 * N.noise((x * .4, z * .4, 3)) + .025 * N.noise((x * 1.5, z * 1.5, 7)); road = z < -11 and abs(x) < 6.3
            if road: y = y * .35 - .06 - .07 * max(0, 1 - min(abs(abs(x) - q) for q in (1.9, 4.1)) / .42)
            return y - .02
        nx, nz, x0, x1, z0, z1 = 190, 330, -34, 34, -78, 42; V = [(x0 + (x1 - x0) * i / nx, 0, z0 + (z1 - z0) * j / nz) for j in range(nz + 1) for i in range(nx + 1)]; g.add("snowa", [(x, hgt(x, z), z) for x, _, z in V], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]); g.box("snowc", (260, .4, 260), (0, -.62, -20))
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
    g.box("trim", (w + .16, h + .16, .1), (x, y, z), ch=.03); g.box(m, (w, h, .06), (x, y, z + .04)); g.box("trim", (.05, h, .05), (x, y, z + .075)); [g.box("cred", (w * .2, h * .98, .02), (x + q * w * .39, y, z + .055), ch=.008) for q in (-1, 1)] if h > .4 else None; g.box("trim", (w, .05, .05), (x, y + .02, z + .075)); g.box("snowa", (w + .26, .09, .18), (x, y - h / 2 - .08, z + .06), ch=.03)
def siding(g, w, y0, y1, d, step=.24):
    k = y0 + step
    while k < y1 + step * .5: q = min(step, y1 - k + step); [g.box("wall", (w + .03, q * 1.04, .05), (0, k - step + q / 2, s * (d / 2 + .012)), rx=-s * 7, ch=.012) for s in (-1, 1)]; [g.box("wall", (.05, q * 1.04, d + .03), (s * (w / 2 + .012), k - step + q / 2, 0), rz=s * 7, ch=.012) for s in (-1, 1)]; k += step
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
    for k in range(7): t = k / 6 * 2 - 1; bough(g, (t * .5, -.5 + .1 * t * t, .72), .1, k); 
    bulbs(g, -.4, .4, -.44, .82, 4, .05); g.box("trim", (1.8, .12, 1.4), (0, -.66, 0), ch=.03)


def h_torso(g):
    g.box("wall", (3.3, 2.5, 1.9), (0, .22, 0), ch=.05); siding(g, 3.3, -1.0, 1.4, 1.9, .24); [g.box("trim", (.22, 2.5, .22), (s * 1.58, .22, .9), ch=.04) for s in (-1, 1)]; g.box("trim", (3.5, .2, 2.1), (0, 1.5, 0), ch=.05); g.box("snowa", (3.44, .16, 2.04), (0, 1.64, 0), ch=.07); bulbs(g, -1.7, 1.7, 1.36, 1.1, 16)
    g.box("trim", (1.02, 1.62, .12), (0, .0, .97), ch=.04); g.box("door", (.8, 1.42, .12), (0, -.05, 1.02), ch=.03); [g.box("dark", (.28, .42, .04), (s * .19, -.4, 1.08), ch=.02) for s in (-1, 1)]; g.blob("bgold", .06, (.3, -.1, 1.12))
    for k in range(12): a = k * math.pi / 6; bough(g, (.25 * math.cos(a), .34 + .25 * math.sin(a), 1.13), .1, k)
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


def car_hd(root, col="#c8322c", tree=True, nm="fam"):
    """Family wagon: smooth lofted body, real glass cabin, chrome, spoked wheels, a Christmas tree tied on the roof. Front = -y, 1 unit = 1 stud."""
    import hd as H; M = lambda n, c, r=.5, m=0.0: r6.mat(n, c, r, m); PT = M("carpaint_" + nm, col, .3, .3); CH, GL, TI, BK = M("bvg_metal_chrome", "#dfe5ee", .18, 1), M("glass_car", "#0f1a2c", .05), M("bvg_rubber_tire", "#1a1b20", .8), M("bvg_rubber_black", "#22252d", .6)
    HL, TL, SN = r6.mat("glow_head", "#fff0c8", .3, 0, "#fff0c8", 7), r6.mat("glow_tail", "#ff2a22", .3, 0, "#ff2a22", 3.5), M("snowa", "#e4eefc", .8); box = lambda n, z, c, m, b=.04, rot=(0, 0, 0): r6.box(n, z, c, m, root, bevel=b, rot=rot)
    H.loft("Body", PT, root, [(-2.62, .95, .62, 1.02, .5), (-2.5, 1.12, .5, 1.16, .36), (-2.1, 1.2, .46, 1.3, .3), (-1.0, 1.24, .46, 1.42, .28), (.6, 1.25, .46, 1.46, .28), (2.0, 1.22, .46, 1.46, .28), (2.42, 1.16, .5, 1.42, .32), (2.56, 1.0, .6, 1.3, .45)])
    H.loft("Glass", GL, root, [(-1.12, .96, 1.36, 1.44, .3), (-.42, .97, 1.36, 2.16, .3), (.4, .98, 1.36, 2.24, .3), (1.8, .97, 1.36, 2.22, .3), (2.3, .94, 1.36, 1.7, .3)]); H.loft("Roof", PT, root, [(-.5, .86, 2.1, 2.2, .4), (-.3, .95, 2.1, 2.3, .4), (.6, .97, 2.12, 2.36, .4), (1.7, .95, 2.1, 2.32, .4), (1.95, .85, 2.06, 2.2, .4)])
    for s in (-1, 1):
        H.pipe(f"PA{s}", PT, root, [(s * .97, -1.06, 1.4), (s * .93, -.4, 2.16)], .06); [H.pipe(f"P{s}{y}", PT, root, [(s * 1.01, y, 1.4), (s * .95, y + .02, 2.2)], .055) for y in (.55, 1.55)]; H.pipe(f"PD{s}", PT, root, [(s * .95, 2.3, 1.42), (s * .9, 1.88, 2.18)], .065)
        H.pipe(f"Belt{s}", CH, root, [(s * 1.235, y, 1.3) for y in [-2.0 + .2 * k for k in range(22)]], .022); H.pipe(f"Sill{s}", BK, root, [(s * 1.2, y, .52) for y in (-1.0, 0, 1.0)], .09); [box(f"Hd{s}{y}", (.05, .26, .06), (s * 1.27, y, 1.18), CH, .02) for y in (.25, 1.25)]; [H.pipe(f"Dl{s}{y}", BK, root, [(s * 1.246, y, .6), (s * 1.25, y, 1.4)], .012) for y in (-.62, .5, 1.5)]
        box(f"Mir{s}", (.26, .14, .2), (s * 1.16, -.78, 1.58), PT, .06); r6.torus(f"HLr{s}", .235, .045, (s * .74, -2.53, .93), CH, root, rot=(90, 0, 0)); r6.cyl(f"HL{s}", .22, .12, (s * .74, -2.53, .93), HL, root, bevel=.03, rot=(90, 0, 0)); box(f"TL{s}", (.4, .16, .5), (s * .8, 2.56, 1.06), TL, .06); box(f"Fog{s}", (.24, .08, .12), (s * .8, -2.64, .56), HL, .04)
        for y in (-1.62, 1.55):
            r6.torus(f"Arch{s}{y}", .56, .07, (s * 1.2, y, .5), BK, root, rot=(0, 90, 0)); r6.torus(f"Ti{s}{y}", .37, .15, (s * 1.03, y, .5), TI, root, rot=(0, 90, 0)); r6.cyl(f"Rim{s}{y}", .29, .2, (s * 1.06, y, .5), CH, root, bevel=.03, rot=(0, 90, 0)); r6.cyl(f"Hole{s}{y}", .235, .03, (s * 1.165, y, .5), BK, root, bevel=0, rot=(0, 90, 0)); r6.cyl(f"Cap{s}{y}", .07, .05, (s * 1.18, y, .5), CH, root, bevel=.01, rot=(0, 90, 0))
            for k in range(5): a = k * 1.2566; H.pipe(f"Sp{s}{y}{k}", CH, root, [(s * 1.18, y, .5), (s * 1.18, y + .25 * math.cos(a), .5 + .25 * math.sin(a))], .033)
    box("BumpF", (2.2, .22, .2), (0, -2.6, .58), CH, .08); box("BumpR", (2.2, .22, .2), (0, 2.56, .6), CH, .08); box("Grille", (.98, .1, .34), (0, -2.57, .92), BK, .04); [box(f"Gr{k}", (.94, .04, .025), (0, -2.63, .8 + k * .08), CH, .008) for k in range(4)]; box("Plate", (.56, .04, .2), (0, 2.68, .86), M("bvg_leather_plate", "#f4f0e0", .5), .02); H.pipe("Wip", BK, root, [(-.5, -1.12, 1.44), (.1, -.86, 1.7)], .018)
    for k in range(18): a = k * .349; r6.sphere(f"Wr{k}", .085, (.24 * math.cos(a), -2.68, .92 + .24 * math.sin(a)), M("pine1", "#2a6e54", .8), root, segs=8); 
    [r6.sphere(f"Wb{k}", .045, (.24 * math.cos(k * 1.05), -2.76, .92 + .24 * math.sin(k * 1.05)), M("cred", "#e0473c", .4), root, segs=8) for k in range(6)]; H.loft("SnHood", SN, root, [(-2.3, .7, 1.2, 1.3, .6), (-1.9, .98, 1.26, 1.41, .5), (-1.3, .95, 1.32, 1.45, .5), (-1.12, .6, 1.36, 1.42, .6)])
    if tree:
        [H.pipe(f"Rk{y}", CH, root, [(-.88, y, 2.28), (-.86, y, 2.46), (.86, y, 2.46), (.88, y, 2.28)], .035) for y in (0, 1.35)]; rng = random.Random(5); g = C.Geo()
        for k in range(150):  # needles in overlapping rings, tip to the back
            t = k / 149; r_ = .68 * (1 - t) ** .75 + .05; a = k * 2.4; g.cyl(("pine0", "pine1")[k % 2], .16 * (1 - t * .5), .55, (r_ * .72 * math.cos(a), 2.94 + r_ * .6 * math.sin(a), 1.05 - t * 3.0), 6, .01, rx=-68 - 18 * math.sin(a), rz=-40 * math.cos(a))
        g.cyl("cwoodd", .12, .7, (0, 2.9, 1.35), 10, rx=90); g.build(root); [H.pipe(f"Rope{y}", M("cwood", "#c9a06a", .8), root, [(-.9, y, 2.3)] + [(.72 * math.cos(math.pi - a * .314), y, 2.9 + .55 * math.sin(a * .314)) for a in range(1, 10)] + [(.9, y, 2.3)], .025) for y in (-.35, .55)]
    else: H.loft("SnRoof", SN, root, [(-.4, .7, 2.2, 2.3, .6), (-.1, .92, 2.22, 2.46, .5), (1.5, .92, 2.22, 2.46, .5), (1.85, .7, 2.16, 2.3, .6)])


def ball(g, m, r, c, sq=(1, 1, 1), n=56, k=28):
    """Smooth round ball."""
    V = [(0, r, 0)] + [(r * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), r * math.cos(math.pi * j / k), r * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n)) for j in range(1, k) for i in range(n)] + [(0, -r, 0)]; q = lambda j, i: 1 + (j - 1) * n + i % n
    F = [(0, q(1, i + 1), q(1, i)) for i in range(n)] + [(q(j, i), q(j, i + 1), q(j + 1, i + 1), q(j + 1, i)) for j in range(1, k - 1) for i in range(n)] + [(len(V) - 1, q(k - 1, i), q(k - 1, i + 1)) for i in range(n)]
    g.add(m, [tuple(a * b + d for a, b, d in zip(v, sq, c)) for v in V], F)


def bough(g, c, r, seed, n=60):
    """A tuft of pine: thin needles pointing out all round, soft and full."""
    q = random.Random(seed); g.blob("pine1", r * .8, c, seed); n = max(n, 60)
    for k in range(n):
        rx, rz = q.uniform(0, 175), q.uniform(-80, 80); d = C.rot((0, 1, 0), rx, 0, rz); L = r * q.uniform(.95, 1.25)
        g.cyl(("pine0", "pine1")[k % 2], r * .17, L, tuple(a + b * L * .62 for a, b in zip(c, d)), 4, r * .02, rx=rx, rz=rz)


def bits(nm, root):
    g = C.Geo(); P(shade=("#f2b552", .5, 1.6), carrot="#ff8a2a", coal="#22252c")
    if nm == "roof_rip": o = G("h2"); o.at(yaw=0); s = 3.0; o2 = o.add; o.add = lambda m, V, F: o2(m, [tuple(a * s for a in v) for v in V], F); gable(o, 3.0, 2.6, 0, 1.4); g = o
    if nm == "tiny":  # what is left of the Big Cold
        ball(g, "snowa", .8, (0, .65, 0), (1, .9, 1)); ball(g, "snowa", .58, (0, 1.6, 0), (1, .95, 1)); g.cyl("carrot", .1, .5, (0, 1.62, .75), 20, .01, rx=90); [g.blob("coal", .07, (s * .2, 1.8, .5), 1) for s in (-1, 1)]; [g.blob("coal", .05, (x, 1.4 + abs(x) * .3 * -1 + .02, .53), 1) for x in (-.2, -.1, 0, .1, .2)]; [g.blob("coal", .07, (0, .5 + k * .3, .76 - k * .03), 1) for k in range(2)]
        g.cyl("shade", .75, .75, (0, 2.35, 0), 48, .42); g.cyl("cred", .77, .08, (0, 2.0, 0), 48); g.cyl("cred", .44, .06, (0, 2.72, 0), 48); [g.cyl("cwoodd", .05, 1.45, (s * .81, 1.14, 0), 8, rz=s * 60) for s in (-1, 1)]
    if nm == "beam":  # freeze breath: a jagged core of light with ice flying round it; tip at x 0, runs to x -12
        P(bcore=("#d8f8ff", .4, 5.0), bmid=("#5fd8ff", .4, 2.4)); rng = random.Random(4); g.cyl("bcore", .62, 12, (-6, 0, 0), 9, 1.0, rz=90)
        for k in range(26): x = -rng.random() * 11.5; a = rng.random() * 6.3; q = .8 + rng.random() * .75 - x * .05; g.cyl("bmid" if k % 3 else "snowa", .16 + .2 * rng.random(), 1.4 + 1.6 * rng.random(), (x, q * math.cos(a), q * math.sin(a)), 5, .01, rz=90 + rng.random() * 20 - 10)
    if nm == "foyer":  # the hall wall with the front doorway; night outside
        P(fwall="#f2dcb4", fwain="#2f6b52", ftrim=("#fff6e6", .5), fnight=("#2a48b0", .6, .8)); [g.box("fwall", (9, 14, .4), (s * 6.2, 7, 0)) for s in (-1, 1)]; g.box("fwall", (3.6, 7.2, .4), (0, 10.4, 0)); [g.box("fwain", (8.9, 3.2, .5), (s * 6.2, 1.6, 0)) for s in (-1, 1)]; [g.box("ftrim", (8.9, .3, .62), (s * 6.2, 3.3, 0), ch=.05) for s in (-1, 1)]
        [g.box("ftrim", (.45, 7.0, .7), (s * 1.9, 3.5, 0), ch=.06) for s in (-1, 1)]; g.box("ftrim", (4.7, .5, .8), (0, 7.1, 0), ch=.06); g.box("fnight", (5, 8, .1), (0, 3.6, -1.4)); g.box("snowa", (4.6, .5, 1.2), (0, .1, -.9), ch=.15)
        for k in range(40): x = -8 + k * .41; bough(g, (x, 7.62 if abs(x) < 2.5 else 8.9 - .5 * math.sin((abs(x) - 2.5) / 5.5 * 3.14), .3), .22, k, 34); g.blob(BULB[k % 4], .12, (x, (7.62 if abs(x) < 2.5 else 8.9 - .5 * math.sin((abs(x) - 2.5) / 5.5 * 3.14)) - .1, .56), k)
        for s, c in ((-1, "cred"), (1, "pine0")): g.box("ftrim", (1.9, 2.3, .16), (s * 4.3, 6.1, .26), ch=.05); g.box(c, (1.5, 1.9, .1), (s * 4.3, 6.1, .34)); g.cyl("bgold", .45, .1, (s * 4.3, 6.1, .4), 5, rx=90)
    if nm == "fdoor":  # hinge on the left edge
        P(fdr="#2f8f5a", fdd="#1f6b42"); g.box("fdr", (3.35, 6.7, .28), (1.68, 3.4, 0), ch=.05); [g.box("fdd", (1.1, 2.0, .36), (x, y, 0), ch=.05) for x in (.95, 2.4) for y in (1.7, 5.0)]; g.blob("bgold", .17, (3.0, 3.2, .25)); [bough(g, (1.68 + .62 * math.cos(k * .524), 4.9 + .62 * math.sin(k * .524), .28), .2, k, 40) for k in range(12)]; [g.blob("bred", .1, (1.68 + .62 * math.cos(a), 4.9 + .62 * math.sin(a), .48), 1) for a in (.4, 1.6, 2.8, 4, 5.2)]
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
            for k in range(0): a, e = rng.random() * 6.283, math.radians(9 + 62 * rng.random() ** 1.3); g.blob("cstar", rng.choice((.2, .26, .34, .5)), (170 * math.cos(e) * math.cos(a), 170 * math.sin(e), -20 + 170 * math.cos(e) * math.sin(a)), k)
            g.build(root); FP = {}
            for n, (x, z, yaw, col) in enumerate(CARS):
                e = r6.empty(f"PCar{n}"); car_hd(e, C.PAL[col][0], False, col); e.parent = root; e.location = (x, -z, 0); e.rotation_euler = (0, 0, math.radians(yaw)); e.scale = (.95, .95, .95)
        out("city", night)
    if "car" in want: out("car", lambda root: car_hd(root, "#1f6fb8"))
