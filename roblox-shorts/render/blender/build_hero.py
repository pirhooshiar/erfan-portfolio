"""Hero kit: a sealed outfit worn over any R6 body as held parts (so nothing underneath can poke through), blade-cut anime hair with coloured tips.
bpyenv python blender/build_hero.py -> assets/hero/<look>_{hair,torso,arm,leg}.glb. Every part's origin is the limb centre (hair: head centre); front is -y."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_titan as T, build_bvg as B, hair as H
from build_bvg import M, glow, r6
OUT = os.path.join(HERE, "..", "assets", "hero"); os.makedirs(OUT, exist_ok=True)
LOOKS = {  # last = hair style; hair, hair tip, jacket, panel, trim, pants, boots, sole, light
    "storm": ("#222c58", "#3a56a8", "#161b2e", "#27355f", "#dfe9ff", "#1d2438", "#e9eefb", "#1b2ad0", "#19d3ff", "swept"),
    "ember": ("#4a2a1e", "#8a4a2a", "#c81e2c", "#7d101f", "#fff3e0", "#20222c", "#f3efe8", "#c81e2c", "#ffb020", "wolf"),
}


def shell(nm, x, y, z0, z1, m, root, bevel=.09, taper=0.0, cx=0.0):
    T.hull(nm, [(cx + sx * (x - (taper if k else 0)), sy * y, z) for sx in (-1, 1) for sy in (-1, 1) for k, z in enumerate((z0, z1))], m, root, False, bevel)


def kit(L):
    c = LOOKS[L]; n = lambda k: (f"{L}{k}", c[k]); HAIR, TIP, JK, PN, TR, PT, BT, SO = (n(k) for k in range(8)); LI = glow(f"{L}li", c[8], 2.6)

    def hair(root): H.styled(root, M(HAIR[0], HAIR[1], .36), M(TIP[0], TIP[1], .36), c[9])

    def torso(root):  # body 1.8 x 0.9 x 1.8; one closed shell, details sit ON it
        shell("Coat", .98, .53, -.93, .94, JK, root, .1)
        T.hull("Yoke", [(0, -.6, .28), (.1, -.58, .96), (.99, -.5, .97), (1.02, -.5, .5), (.6, -.58, .42), (.6, -.3, .7)], PN, root, True, .04); T.hull("YokeB", [(-1.0, .5, .96), (1.0, .5, .96), (-1.0, .58, .45), (1.0, .58, .45), (0, .62, .1), (0, .3, .6)], PN, root, False, .04)
        T.hull("Side", [(.98, -.5, .3), (1.03, .4, .3), (.98, -.55, -.9), (1.02, .45, -.9), (.62, -.57, -.92), (.8, -.2, -.3)], PN, root, True, .04)
        B.box("Zip", (.07, .06, 1.75), (0, -.56, -.05), LI, root, bevel=0.0)
        for s in (-1, 1): B.box(f"Pk{s}", (.42, .05, .07), (s * .5, -.57, -.45), M(*TR, .5), root, bevel=.02, rot=(0, s * -24, 0)); B.box(f"Ln{s}", (.5, .04, .06), (s * .58, -.6, .47), LI, root, bevel=0.0, rot=(0, s * 10, 0))
        T.hull("Collar", [(-.7, .5, .85), (.7, .5, .85), (-.72, .56, 1.3), (.72, .56, 1.3), (-.6, .3, .85), (.6, .3, .85), (-.62, .4, 1.3), (.62, .4, 1.3)], JK, root, False, .05)
        T.hull("CollS", [(.62, .5, .85), (.82, .4, .85), (.7, .56, 1.3), (.86, .42, 1.3), (.8, -.42, .88), (.56, -.42, .88), (.78, -.5, 1.12), (.6, -.5, 1.1)], JK, root, True, .05); T.hull("CollT", [(.62, .58, 1.26), (.88, .44, 1.26), (.62, .58, 1.34), (.88, .44, 1.34), (.8, -.52, 1.1), (.6, -.54, 1.08), (.8, -.52, 1.17), (.6, -.54, 1.15)], TR, root, True, .02); B.box("CollTB", (1.36, .2, .08), (0, .5, 1.3), M(*TR, .5), root, bevel=.02)
        B.box("Hem", (2.04, 1.12, .2), (0, 0, -.86), M(*TR, .5), root, bevel=.05); B.box("Belt", (.4, .1, .24), (0, -.6, -.86), LI, root, bevel=.03)
        T.hull("Bolt1", [(-.02, .6, .75), (.34, .6, .75), (-.36, .6, -.08), (.06, .6, -.08), (0, .68, .3)], LI, root, False, 0.0); T.hull("Bolt2", [(-.08, .6, .1), (.36, .6, .1), (-.2, .6, -.78), (0, .68, -.2)], LI, root, False, 0.0)

    def arm(root):  # arm 0.9 x 0.9, z -0.9..0.9
        shell("Sl", .53, .53, -.42, .95, JK, root, .1); shell("ShP", .56, .56, .52, 1.0, PN, root, .09); shell("Cf", .57, .57, -.5, -.3, TR, root, .05); shell("Lt", .555, .555, .42, .49, LI, root, 0.0)
        shell("Gl", .5, .5, -.96, -.46, PT, root, .1); shell("Kn", .3, .1, -.86, -.62, PN, root, .04)
        for x in (-.28, 0, .28): B.box(f"Kb{x}", (.2, .12, .2), (x, -.5, -.76), M(*PN, .5), root, bevel=.04)

    def leg(root):  # leg 0.9 x 0.9, z -0.9..0.9
        shell("Pt", .475, .49, -.35, .93, PT, root, .08); shell("KnP", .36, .06, -.12, .3, PN, root, .04); T.hull("Kp", [(-.34, -.5, .28), (.34, -.5, .28), (-.3, -.5, -.14), (.3, -.5, -.14), (0, -.58, .1)], PN, root, False, .04)
        shell("Bt", .52, .54, -.8, -.22, BT, root, .1); T.hull("Toe", [(-.5, -.4, -.36), (.5, -.4, -.36), (-.5, -.78, -.6), (.5, -.78, -.6), (-.52, -.8, -.86), (.52, -.8, -.86), (-.5, .3, -.86), (.5, .3, -.86)], BT, root, False, .1); shell("Bc", .56, .57, -.3, -.16, PN, root, .04)
        T.hull("So", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.55, -.84, -.9), (.55, .56, -.9), (.55, -.86, -.76), (.55, .56, -.76))], SO, root, False, .04); B.box("BL", (1.1, .06, .07), (0, -.83, -.72), LI, root, bevel=0.0)
        for k in range(2): B.box(f"St{k}", (.6, .08, .1), (0, -.6 - k * .1, -.38 - k * .13), M(*SO, .5), root, bevel=.03, rot=(30, 0, 0))
    return {"hair": hair, "torso": torso, "arm": arm, "leg": leg}


if __name__ == "__main__":
    for L in LOOKS:
        for nm in ("hair", "torso", "arm", "leg"):
            r6.reset(); root = r6.empty(nm); kit(L)[nm](root)
            B.join_by_material(root); p = os.path.join(OUT, f"{L}_{nm}.glb"); r6.export(p); print(L, nm, os.path.getsize(p) // 1024, "KB")
