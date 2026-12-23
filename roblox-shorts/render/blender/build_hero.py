"""Hero kit: a sealed outfit worn over any R6 body as held parts (so nothing underneath can poke through), blade-cut anime hair with coloured tips.
bpyenv python blender/build_hero.py -> assets/hero/<look>_{hair,torso,arm,leg}.glb. Every part's origin is the limb centre (hair: head centre); front is -y."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_titan as T, build_bvg as B, hair as H
from build_bvg import M, glow, r6
import bmesh
OUT = os.path.join(HERE, "..", "assets", "hero"); os.makedirs(OUT, exist_ok=True)
LOOKS = {  # last = hair style; hair, hair tip, jacket, panel, trim, pants, boots, sole, light
    "storm": ("#222c58", "#3a56a8", "#2b3f86", "#1a2654", "#dfe9ff", "#1d2438", "#e9eefb", "#1b2ad0", "#19d3ff", "swept"),
    "ember": ("#4a2a1e", "#8a4a2a", "#c81e2c", "#7d101f", "#fff3e0", "#20222c", "#f3efe8", "#c81e2c", "#ffb020", "wolf"),
}


def shell(nm, x, y, z0, z1, m, root, bevel=.09, taper=0.0, cx=0.0):
    T.hull(nm, [(cx + sx * (x - (taper if k else 0)), sy * y, z) for sx in (-1, 1) for sy in (-1, 1) for k, z in enumerate((z0, z1))], m, root, False, bevel)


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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(nm, bm, m, root, bevel=0.0, smooth=False)


def kit(L):
    c = LOOKS[L]; n = lambda k: (f"{L}{k}", c[k]); HAIR, TIP, JK, PN, TR, PT, BT, SO = (n(k) for k in range(8)); LI = glow(f"{L}li", c[8], 2.6)

    def hair(root): H.styled(root, M(HAIR[0], HAIR[1], .6), M(TIP[0], TIP[1], .36), c[9])

    # Minimal on purpose: limbs keep the body's own size and never share a face plane (torso y .50, arms .47, legs .46), so nothing flickers or pokes out
    def torso(root):  # one closed jacket: zip, hem, neck ring, bolt on the back
        shell("Coat", .885, .5, -.9, .9, JK, root, .1); shell("Hem", .9, .515, -.9, -.72, PN, root, .05)
        shell("Zip", .035, .02, -.72, .88, TR, root, 0.0); root.children[-1].location.y = -.5
        ring("Neck", .7, .47, .13, .84, 1.0, TR, root)
        for k, P in enumerate(([(-.02, .75), (.34, .75), (.06, -.08), (-.36, -.08)], [(-.08, .1), (.36, .1), (-.2, -.62)])): prism(f"Bolt{k}", [(x * .85, z * .85) for x, z in P], .46, .53 + k * .004, LI, root)

        prism("Badge", [(x * .3 + .45, z * .3 + .35) for x, z in ((.1, .75), (.45, .75), (.2, .15), (.42, .15), (-.25, -.75), (-.05, -.1), (-.3, -.1))], -.52, -.46, LI, root)

    def arm(root):  # sleeve, cuff, hand
        shell("Sl", .44, .47, -.45, .9, JK, root, .1); shell("Cf", .452, .482, -.55, -.38, TR, root, .04); shell("Hd", .425, .455, -.9, -.5, PT, root, .1)

    def leg(root):  # trousers, shoe, sole
        shell("Pt", .435, .46, -.5, .9, PT, root, .06)
        T.hull("Shoe", [(sx * .44, y, z) for sx in (-1, 1) for y, z in ((-.47, -.42), (.47, -.42), (-.64, -.62), (-.66, -.84), (.47, -.84))], BT, root, False, .08)
        T.hull("So", [(sx * .445, y, z) for sx in (-1, 1) for y in (-.69, .49) for z in (-.9, -.78)], SO, root, False, .03)
    return {"hair": hair, "torso": torso, "arm": arm, "leg": leg}


if __name__ == "__main__":
    for L in LOOKS:
        for nm in ("hair", "torso", "arm", "leg"):
            r6.reset(); root = r6.empty(nm); kit(L)[nm](root)
            B.join_by_material(root); p = os.path.join(OUT, f"{L}_{nm}.glb"); r6.export(p); print(L, nm, os.path.getsize(p) // 1024, "KB")
