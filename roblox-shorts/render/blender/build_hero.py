"""Hero kit: a sealed outfit worn over any R6 body as held parts (so nothing underneath can poke through), blade-cut anime hair with coloured tips.
bpyenv python blender/build_hero.py -> assets/hero/<look>_{hair,torso,arm,leg}.glb. Every part's origin is the limb centre (hair: head centre); front is -y."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_titan as T, build_bvg as B, hair as H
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

    def hair(root): H.styled(root, M(HAIR[0], HAIR[1], .6), M(TIP[0], TIP[1], .36), c[9])

    # Limbs keep the body's own size and never share a face plane (torso y .50, arms .47, legs .46). Every detail is a closed band or a flat plate
    # that starts INSIDE its limb and ends .02-.05 outside it, away from the edges, so nothing can float, cross or poke out.
    def plate(nm, P, y, d, m, root):  # flat plate on the front (y < 0) or back (y > 0), mirrored on both sides
        for s in (-1, 1): prism(f"{nm}{s}", [(s * x, z) for x, z in P], y - .04 * (1 if y > 0 else -1), y + d * (1 if y > 0 else -1), m, root)

    def torso(root):
        shell("Coat", .885, .5, -.9, .9, JK, root, .1); shell("Hem", .9, .515, -.72, -.62, TR, root, .03); shell("Low", .893, .508, -.9, -.7, PN, root, .05)
        ring("Neck", .74, .5, .16, .84, 1.02, PN, root); ring("NeckT", .745, .505, .1, .99, 1.05, TR, root)
        P, W, G = M(*PN, .62), M(*TR, .5), LI
        plate("Yoke", [(.06, .8), (.8, .8), (.8, .42), (.42, .26), (.06, .42)], -.5, .02, P, root); plate("Chest", [(.2, .34), (.44, .18), (.78, .33), (.78, .27), (.44, .12), (.2, .28)], -.5, .035, G, root)
        plate("Pocket", [(.3, -.3), (.36, -.24), (.72, -.44), (.66, -.5)], -.5, .03, W, root); plate("Side", [(.8, .1), (.8, -.6), (.6, -.6), (.68, -.35)], -.5, .015, P, root)
        prism("Zip", [(-.035, -.62), (.035, -.62), (.035, .84), (-.035, .84)], -.46, -.54, G, root); prism("Buckle", [(-.17, -.78), (.17, -.78), (.17, -.56), (-.17, -.56)], -.46, -.56, G, root)
        plate("YokeB", [(0, .8), (.8, .8), (.8, .5), (0, .3)], .5, .02, P, root)
        for k, Q in enumerate(([(-.02, .75), (.34, .75), (.06, -.08), (-.36, -.08)], [(-.08, .1), (.36, .1), (-.2, -.62)])): prism(f"Bolt{k}", [(x * .85, z * .8) for x, z in Q], .46, .545 + k * .004, LI, root)

    def arm(root):
        shell("Sl", .44, .47, -.45, .9, JK, root, .1); shell("Cap", .452, .482, .5, .91, PN, root, .08); shell("Lt", .449, .479, .4, .47, LI, root, 0.0)
        shell("Cf", .455, .485, -.5, -.36, TR, root, .04); shell("Gl", .43, .46, -.9, -.46, PT, root, .1); plate("Kn", [(.05, -.8), (.33, -.8), (.33, -.6), (.05, -.6)], -.46, .035, M(*PN, .62), root)

    def leg(root):
        shell("Pt", .446, .46, -.5, .9, PT, root, .06); shell("Bc", .449, .475, -.42, -.32, PN, root, .03)
        prism("Knee", [(-.3, .28), (.3, .28), (.24, -.06), (0, -.14), (-.24, -.06)], -.42, -.49, M(*PN, .62), root); prism("KneeL", [(-.2, .16), (.2, .16), (.2, .1), (-.2, .1)], -.45, -.505, LI, root)
        T.hull("Shoe", [(sx * .447, y, z) for sx in (-1, 1) for y, z in ((-.47, -.4), (.47, -.4), (-.68, -.62), (-.7, -.84), (.47, -.84))], BT, root, False, .08)
        for k in range(2): B.box(f"St{k}", (.56, .1, .07), (0, -.545 - k * .1, -.47 - k * .1), M(*SO, .5), root, bevel=.02, rot=(45, 0, 0))
        T.hull("So", [(sx * .449, y, z) for sx in (-1, 1) for y in (-.73, .49) for z in (-.9, -.8)], SO, root, False, .03); T.hull("SoL", [(sx * .451, y, z) for sx in (-1, 1) for y in (-.735, .495) for z in (-.8, -.755)], LI, root, False, 0.0)
    return {"hair": hair, "torso": torso, "arm": arm, "leg": leg}


if __name__ == "__main__":
    for L in sys.argv[1:] or LOOKS:
        for nm in ("hair", "torso", "arm", "leg"):
            r6.reset(); root = r6.empty(nm); kit(L)[nm](root)
            B.join_by_material(root); p = os.path.join(OUT, f"{L}_{nm}.glb"); r6.export(p); print(L, nm, os.path.getsize(p) // 1024, "KB")
