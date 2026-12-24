"""Hero kit: a sealed outfit worn over any R6 body as held parts (so nothing underneath can poke through), blade-cut anime hair with coloured tips.
bpyenv python blender/build_hero.py -> assets/hero/<look>_{hair,torso,arm,leg}.glb. Every part's origin is the limb centre (hair: head centre); front is -y."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_titan as T, build_bvg as B, hair as H, hd as H2
from build_bvg import M, glow, r6
import bmesh
OUT = os.path.join(HERE, "..", "assets", "hero"); os.makedirs(OUT, exist_ok=True)
LOOKS = {  # last = hair style; hair, hair tip, jacket, panel, trim, pants, boots, sole, light
    "storm": ("#222c58", "#3a56a8", "#1d2747", "#2f4a9c", "#dfe9ff", "#1d2438", "#e9eefb", "#1b2ad0", "#19d3ff", "swept"),
    "ember": ("#4a2a1e", "#8a4a2a", "#c81e2c", "#6e0f1c", "#fff3e0", "#20222c", "#f3efe8", "#c81e2c", "#ffb020", "wolf"),
    "mayor": ("#c9cfdb", "#f2f5fb", "#22306e", "#16204a", "#ffd98a", "#1b2036", "#2a2430", "#c9962e", "#ffc13a", "swept"),
    "dad": ("#5b3a24", "#8a5c38", "#1f6b4a", "#12442f", "#fff3e0", "#3a3028", "#efe6d6", "#8a5a34", "#7dff9a", "swept"),
    "mom": ("#1c1a26", "#4a3f66", "#f0e4d2", "#1f8f94", "#1f8f94", "#26344e", "#f3efe8", "#1f8f94", "#35e6e0", "bob"),
    "mia": ("#6a3320", "#a85a34", "#7a3fd0", "#4a2290", "#f3eaff", "#252038", "#f3efe8", "#7a3fd0", "#d28aff", "bob"),
    "theo": ("#1d2130", "#3a4668", "#e88a1e", "#8a4a10", "#fff3e0", "#2a2e3c", "#f3efe8", "#e88a1e", "#ffe04a", "wolf"),
}


def shell(nm, x, y, z0, z1, m, root, bevel=.09, taper=0.0, cx=0.0):
    T.hull(nm, [(cx + sx * (x - (taper if k else 0)), sy * y, z) for sx in (-1, 1) for sy in (-1, 1) for k, z in enumerate((z0, z1))], M(m[0] + "s", m[1], .62) if isinstance(m, tuple) else m, root, False, bevel)


def ring(nm, rx, ry, w, z0, z1, m, root, n=40):
    """Rounded-square ring (a neck band) as one closed mesh."""
    bm = bmesh.new(); sq = lambda v: math.copysign(abs(v) ** .6, v); R = []
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = sq(math.cos(a)), sq(math.sin(a)); R.append([bm.verts.new((c * (rx - d), s * (ry - d), z)) for d, z in ((0, z0), (0, z1), (w, z1), (w, z0))])
    for k in range(n):
        for i in range(4): bm.faces.new((R[k][i], R[(k + 1) % n][i], R[(k + 1) % n][(i + 1) % 4], R[k][(i + 1) % 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(nm, bm, m if not isinstance(m, tuple) else M(*m, .5), root, bevel=.03)


def prism(nm, P, y0, y1, m, root):
    """Flat shape in x/z pushed from y0 to y1."""
    bm = bmesh.new(); A, C = ([bm.verts.new((x, y, z)) for x, z in P] for y in (y0, y1)); n = len(P); bm.faces.new(A); bm.faces.new(C)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(nm, bm, m if not isinstance(m, tuple) else M(*m, .5), root, bevel=0.0, smooth=False)


def kit(L):
    c = LOOKS[L]; n = lambda k: (f"{L}{k}", c[k]); HAIR, TIP, JK, PN, TR, PT, BT, SO = (n(k) for k in range(8)); LI = glow(f"{L}li", c[8], 2.6)

    def hair(root): H.styled(root, M("hairm_" + HAIR[0], HAIR[1], .6), M("hairm_" + TIP[0], TIP[1], .36), c[9])

    F = lambda k, r=.7: M(f"cloth_{L}{k}", c[k], r); LN = glow(f"{L}li", c[8], 3.0); ST = M("metal_zip", "#c9ced8", .3, .8); FU = M("furwhite", c[4], .9)
    side = lambda fn: [fn(s) for s in (-1, 1)]

    def torso(root):  # quilted down jacket: knit hem, zip with teeth, flap pockets, glowing piping, fur-trimmed hood lying on the back
        H2.puffer("Coat", F(2), root, .9, .53, -.7, .36, 3, .06, seed=3); H2.rib("Hem", F(3), root, .87, .5, -.92, -.66)
        H2.puffer("Yoke", F(3), root, .9, .53, .25, .96, 2, .055, seed=5)
        H2.pipe("PipeF", LN, root, [(x, -.545 - .012 * (abs(x) < .5), .3 - .0 * abs(x)) for x in [-.84 + .07 * k for k in range(25)]], .021); H2.pipe("PipeB", LN, root, [(x, .55, .3) for x in [-.84 + .07 * k for k in range(25)]], .021)
        B.box("Placket", (.2, .09, 1.6), (0, -.525, .1), F(3), root, bevel=.03); B.box("ZipT", (.075, .05, 1.56), (0, -.57, .1), M("rubber_zip", "#15171d", .6), root, bevel=.01)
        for k in range(37): B.box(f"Zt{k}", (.042, .03, .018), ((-1) ** k * .013, -.6, -.66 + k * .042), ST, root, bevel=.004)
        B.box("Pull", (.05, .03, .13), (0, -.615, .72), LN, root, bevel=.012)
        def pk(s):
            B.box(f"Pk{s}", (.42, .08, .36), (s * .48, -.535, -.34), F(2), root, bevel=.05, rot=(0, s * 5, 0)); B.box(f"Fl{s}", (.46, .07, .15), (s * .48, -.575, -.19), F(3), root, bevel=.035, rot=(0, s * 5, 0)); r6.sphere(f"Sn{s}", .032, (s * .48, -.62, -.2), ST, root, segs=12)
        side(pk); B.box("Badge", (.2, .03, .2), (.52, -.6, .62), F(4), root, bevel=.03); prism("BadgeB", [(-.02 + .52, .69), (.07 + .52, .69), (.01 + .52, .61), (.06 + .52, .61), (-.05 + .52, .53), (-.01 + .52, .6), (-.06 + .52, .6)], -.6, -.632, LN, root)
        pts = [(.6 * H2.sq(math.cos(a), .55), .47 * H2.sq(math.sin(a), .55), 1.0) for a in [2 * math.pi * k / 40 for k in range(40)]]; H2.fur("Fur", FU, root, pts, .125, 4)
        H2.puffer("Hood", F(2), root, .56, .2, .34, .98, 2, .05, seed=8, c=(0, .62)); H2.fur("FurH", FU, root, [(-.52 + .052 * k, .66 + .13 * math.sin(k / 20 * math.pi), .98 - .06 * math.sin(k / 20 * math.pi)) for k in range(21)], .09, 6, closed=False)
        for k, Q in enumerate(([(-.02, .24), (.3, .24), (.06, -.2), (-.3, -.2)], [(-.08, -.1), (.3, -.1), (-.2, -.6)])): prism(f"Bolt{k}", Q, .5, .575 + k * .004, LN, root)

    def arm(root):  # padded sleeve, knit cuff, leather glove with stitched knuckles
        H2.puffer("Sl", F(2), root, .465, .49, -.36, .66, 3, .055, seed=11); H2.puffer("Cap", F(3), root, .47, .495, .55, .945, 1, .045, seed=12)
        H2.pipe("Lt", LN, root, [(.452 * H2.sq(math.cos(a), .3), .478 * H2.sq(math.sin(a), .3), .6) for a in [2 * math.pi * k / 72 for k in range(72)]], .024, closed=True); H2.rib("Cf", F(3), root, .43, .455, -.53, -.33)
        H2.tube("Gl", M("leather_gl", "#2a2c35", .5), root, lambda t, a: ((.415 - .05 * (1 - H2.sm(0, .2, t))), (.445 - .05 * (1 - H2.sm(0, .2, t)))), -.93, -.48, nz=24, e=.36); side(lambda s: B.box(f"Th{s}", (.16, .2, .3), (s * .36, -.3, -.66), M("leather_gl", "#2a2c35", .5), root, bevel=.07))
        side(lambda s: [B.box(f"Kn{s}{k}", (.15, .06, .16), (-.27 + .18 * k, s * .45, -.77), F(3, .5), root, bevel=.03) for k in range(4)]); H2.pipe("GlS", F(4), root, [(.42 * H2.sq(math.cos(a), .34), .45 * H2.sq(math.sin(a), .34), -.6) for a in [2 * math.pi * k / 60 for k in range(60)]], .012, closed=True)

    def leg(root):  # cargo trousers with folds, padded high-top sneaker with laces
        H2.cloth("Pt", F(5, .85), root, .452, .468, -.5, .94, seed=21, bunch=.5); side(lambda s: (B.box(f"Cg{s}", (.09, .5, .4), (s * .45, .02, .1), F(5, .85), root, bevel=.035), B.box(f"Cf{s}", (.1, .54, .13), (s * .46, .02, .27), F(3), root, bevel=.03), r6.sphere(f"Cs{s}", .03, (s * .515, .02, .25), ST, root, segs=10)))
        side(lambda s: H2.pipe(f"Seam{s}", LN, root, [(s * .2, -.478, .8 - .1 * k) for k in range(5)], .014)); H2.rib("An", F(3), root, .425, .44, -.56, -.42)
        SH, SOL = M("leather_shoe", c[6], .42), M("rubber_sole", "#f6f4ee", .6)
        H2.loft("Shoe", SH, root, [(-.7, .3, -.82, -.66, .5), (-.64, .4, -.84, -.6, .42), (-.45, .435, -.84, -.55, .36), (-.2, .44, -.84, -.42, .33), (.1, .44, -.84, -.38, .33), (.4, .43, -.84, -.38, .36), (.5, .36, -.82, -.42, .45)]); H2.loft("Toe", F(7, .5), root, [(-.72, .27, -.81, -.7, .5), (-.66, .405, -.82, -.655, .42), (-.5, .444, -.82, -.7, .36)])
        H2.loft("Sole", SOL, root, [(-.76, .3, -.93, -.8, .5), (-.68, .43, -.94, -.79, .4), (-.4, .462, -.94, -.79, .3), (.3, .462, -.94, -.79, .3), (.5, .42, -.94, -.79, .4), (.56, .3, -.93, -.8, .5)]); H2.loft("Out", F(7, .6), root, [(-.77, .3, -.965, -.91, .5), (-.69, .435, -.97, -.905, .4), (-.4, .468, -.97, -.905, .3), (.3, .468, -.97, -.905, .3), (.5, .425, -.97, -.905, .4), (.57, .3, -.965, -.91, .5)])
        H2.loft("Tongue", F(3), root, [(-.56, .19, -.62, -.5, .5), (-.42, .2, -.55, -.38, .45), (-.36, .2, -.5, -.32, .45)])
        for k in range(4): y, z = -.6 + k * .062, -.555 + k * .055; H2.pipe(f"La{k}", F(4), root, [(-.24, y + .03, z - .03), (-.12, y - .015, z + .03), (.12, y - .015 + .02, z + .035), (.24, y + .03, z - .03)], .026)
        side(lambda s: H2.pipe(f"Bz{s}", LN, root, [(s * .452, .3, -.5), (s * .457, .02, -.7), (s * .457, .1, -.55), (s * .457, -.3, -.74)], .022)); B.box("Heel", (.3, .06, .26), (0, .5, -.6), LN, root, bevel=.02)
    return {"hair": hair, "torso": torso, "arm": arm, "leg": leg}


if __name__ == "__main__":
    for L in sys.argv[1:] or LOOKS:
        for nm in ("hair", "torso", "arm", "leg"):
            r6.reset(); root = r6.empty(nm); kit(L)[nm](root)
            B.join_by_material(root); p = os.path.join(OUT, f"{L}_{nm}.glb"); r6.export(p); print(L, nm, os.path.getsize(p) // 1024, "KB")
