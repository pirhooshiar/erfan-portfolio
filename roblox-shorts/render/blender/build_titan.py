"""Our own rock titan, worn as armour on a scaled-up R6 actor (held parts): bpyenv python blender/build_titan.py -> assets/titan/<part>.glb
Mossy granite, a warm gold core and gold seams: friendly face, huge fists. Also a breakable brick wall."""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
import build_bvg as B
from build_bvg import M, glow, r6
OUT = os.path.join(HERE, "..", "assets", "titan"); os.makedirs(OUT, exist_ok=True)
STONE, DARK, MOSS = ("titanstone", "#6f86b8"), ("titandark", "#3f4c78"), ("titanmoss", "#7ed04e")


def rock(name, size, c, m, root, seed=0, rot=(0, 0, 0), cut=0.26, jit=0.09):
    """A cut-stone block: box with wide single-segment chamfers and nudged corners, flat shaded."""
    from mathutils import Euler, Vector
    import math
    rng = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=cut, segments=1, affect="EDGES", profile=0.5)
    e = Euler([math.radians(a) for a in rot])
    for v in bm.verts:
        p = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) * 1.0
        p += Vector([(rng.random() - 0.5) * 2 * jit * s for s in size]); p.rotate(e); v.co = p + Vector(c)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return r6._obj(name, bm, M(*m, 0.9) if isinstance(m, tuple) else m, root, bevel=0.03, segs=1, smooth=False)


def gold(): return glow("titangold", "#ff9420", 2.2)


# Sleek storm titan: long glossy armour blades over a dark core, cyan light in the gaps. Few big shapes, sharp points, no pebbles.
PLATE, UNDER, EDGE, TIP = ("titanplate", "#23346e"), ("titanunder", "#0d1226"), ("titanedge", "#3f66c8"), ("titantip", "#bfeeff")


def ice(): return glow("titanice", "#19d3ff", 3.0)


def hull(nm, pts, m, root, mirror=False, bevel=0.05):
    """Smooth-edged convex plate through the given points; mirror=True adds the left/right twin."""
    for sx in ((1, -1) if mirror else (1,)):
        bm = bmesh.new(); [bm.verts.new((x * sx, y, z)) for x, y, z in pts]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=0.05, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(f"{nm}{sx}", bm, M(m[0], m[1], 0.32) if isinstance(m, tuple) else m, root, bevel=bevel, segs=3)


def blade(nm, path, w, th, m, root, mirror=False, tip=True, tipat=.68):
    """A curved, tapering blade along a path (diamond section); the last third is ice coloured."""
    from mathutils import Vector
    P = [Vector(p) for p in path]; R = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; n = 0
    Q = [0.5 * ((2 * R[i]) + (R[i + 1] - R[i - 1]) * u + (2 * R[i - 1] - 5 * R[i] + 4 * R[i + 1] - R[i + 2]) * u * u + (3 * R[i] - R[i - 1] - 3 * R[i + 1] + R[i + 2]) * u ** 3) for i in range(1, len(R) - 2) for u in [k / 5 for k in range(5)]] + [P[-1]]; n = len(Q)
    for sx in ((1, -1) if mirror else (1,)):
        for part in ((0, 1) if tip else (0,)):
            a, b = ((0, int(n * tipat) + 1) if part == 0 else (int(n * tipat), n)) if tip else (0, n); bm = bmesh.new(); rings = []
            for i in range(a, b):
                d = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized(); s = d.cross(Vector((0, 1, 0))); s = s.normalized() if s.length > .1 else Vector((1, 0, 0)); u = s.cross(d); k = max(0.03, (1 - i / (n - 1)) ** .75); rings.append([bm.verts.new(((c.x) * sx, c.y, c.z)) for c in (Q[i] + s * w * k, Q[i] + u * th * k, Q[i] - s * w * k, Q[i] - u * th * k)])
            for r0, r1 in zip(rings, rings[1:]): [bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j])) for j in range(4)]
            bm.faces.new(rings[0]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(f"{nm}{sx}{part}", bm, M(*(TIP if part else m), 0.3), root, bevel=0.045 if tipat > .7 else 0.02, segs=3)


def head(root):  # origin = head centre, faces -y
    hull("Skull", [(sx * .62, y, z) for sx in (-1, 1) for y, z in ((-.35, .62), (.6, .55), (.62, -.3), (-.5, -.45))] + [(0, -.55, .78), (0, .7, .7)], UNDER, root)
    hull("Face", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.55, -.62, .1), (.5, -.72, -.25), (.2, -.98, -.78), (.12, -1.0, -.1), (.5, -.3, -.5))], UNDER, root)
    hull("Brow", [(0, -1.14, -.04), (0, -1.0, .5), (.86, -.62, .62), (.94, -.5, .36), (.3, -1.02, .12), (.5, -.2, .8)], PLATE, root, True); hull("Crest", [(0, -1.2, .06), (.14, -.98, .55), (-.14, -.98, .55), (0, -.5, 1.0), (.1, .5, .95), (-.1, .5, .95), (0, -1.02, .28)], EDGE, root)
    hull("Eye", [(.12, -1.03, -.12), (.2, -1.03, .02), (.64, -.76, .24), (.6, -.78, .04), (.3, -.7, .0)], ice(), root, True, 0.0)
    hull("Cheek", [(.2, -1.04, -.3), (.62, -.78, -.02), (.82, -.4, .1), (.78, -.3, -.5), (.3, -.98, -.86), (.46, -.7, -.72)], PLATE, root, True); hull("Chin", [(-.2, -1.0, -.5), (.2, -1.0, -.5), (0, -1.16, -.98), (.16, -.8, -.9), (-.16, -.8, -.9), (0, -1.1, -.44)], EDGE, root)
    blade("Horn", [(.6, -.1, .55), (1.15, .1, .85), (1.5, .15, 1.45), (1.38, -.15, 2.15)], .3, .26, PLATE, root, True); blade("Horn2", [(.4, .3, .7), (.72, .6, 1.2), (.8, .95, 1.75)], .22, .2, PLATE, root, True); blade("Jawb", [(.72, -.1, -.3), (1.05, .1, -.5), (1.35, .45, -.42)], .2, .14, EDGE, root, True, False)


def torso(root):  # origin = torso centre (2 x 1 x 2 body inside)
    hull("Core0", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.7, -.55, 1.1), (1.7, .7, 1.1), (.72, -.5, -.3), (.72, .6, -.3), (1.5, -.7, .5))], UNDER, root); hull("Waist", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.72, -.5, -.2), (.72, .5, -.2), (.62, -.42, -.9), (.62, .45, -.9))], UNDER, root)
    hull("Pec", [(.1, -1.12, .72), (.16, -1.05, 1.18), (1.5, -.8, 1.42), (1.92, -.55, 1.0), (1.5, -.75, .34), (.36, -1.06, .12), (.9, -.4, .7)], PLATE, root, True); hull("PecEdge", [(.24, -1.2, .98), (.2, -1.08, 1.24), (1.5, -.86, 1.5), (1.6, -.8, 1.3), (1.0, -.5, 1.4)], EDGE, root, True, 0.03)
    hull("Rib", [(.3, -.98, .0), (1.36, -.68, .24), (1.15, -.55, -.12), (.26, -.86, -.34), (.8, -.3, .0)], PLATE, root, True); hull("Rib2", [(.24, -.84, -.42), (.98, -.52, -.2), (.86, -.45, -.5), (.2, -.72, -.76), (.5, -.3, -.4)], PLATE, root, True)
    hull("CoreGem", [(0, -1.32, .5), (0, -1.12, 1.02), (.26, -1.08, .56), (-.26, -1.08, .56), (0, -1.02, -.12), (0, -.8, .5)], ice(), root, False, 0.0)
    for x0, z0, x1, z1 in ((.3, .06, 1.42, .3), (.24, -.38, 1.02, -.16)): hull(f"Vein{z0}", [(x0, -.9, z0 + .06), (x0, -.9, z0 - .04), (x1, -.58, z1 + .05), (x1, -.58, z1 - .03), (x0, -.6, z0), (x1, -.4, z1)], ice(), root, True, 0.0)
    hull("Belt", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.05, -.62, -.72), (.95, .6, -.75), (.66, -.6, -1.1), (.6, .5, -1.1))], PLATE, root); hull("Tass", [(-.36, -.76, -.78), (.36, -.76, -.78), (0, -.86, -1.75), (0, -.95, -.9), (.2, -.55, -.9), (-.2, -.55, -.9)], EDGE, root); hull("TassS", [(.5, -.7, -.8), (1.12, -.5, -.76), (1.05, -.5, -1.5), (.7, -.62, -1.2), (.9, -.2, -.8)], PLATE, root, True)
    hull("Pauld", [(1.25, -.85, 1.5), (1.25, .85, 1.5), (1.3, -.8, .85), (2.35, -.8, .5), (2.35, .8, .5), (2.85, 0, 1.05), (2.3, -.7, 1.62), (2.3, .7, 1.62), (1.7, 0, 1.95)], PLATE, root, True, 0.08); hull("PauldE", [(1.5, -.7, 1.72), (1.5, .7, 1.72), (2.5, -.6, 1.6), (2.5, .6, 1.6), (2.0, 0, 2.12), (3.0, 0, 1.3)], EDGE, root, True, 0.05); hull("PauldV", [(1.4, -.9, 1.02), (2.5, -.8, .92), (2.5, -.8, .82), (1.4, -.9, .9), (1.9, -.3, .9)], ice(), root, True, 0.0)
    blade("ShSpike", [(2.3, .1, 1.6), (2.85, .2, 2.2), (2.95, .1, 3.0)], .4, .3, PLATE, root, True); blade("ShSpike2", [(1.75, .4, 1.7), (2.05, .7, 2.3), (2.0, .85, 2.9)], .3, .24, PLATE, root, True); hull("Trap", [(.3, .1, 1.1), (1.4, -.3, 1.5), (1.4, .7, 1.5), (.4, .8, 1.5), (.4, -.6, 1.2)], UNDER, root, True)
    hull("Back", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.5, .6, 1.4), (1.2, 1.05, .9), (.4, .9, -.6), (.8, .5, -.2))], PLATE, root)
    for k, (z, l) in enumerate(((1.2, 1.3), (.5, 1.1), (-.1, .8))): blade(f"BackB{k}", [(.45, .9, z), (.75, 1.4, z + l * .45), (.85, 1.6, z + l)], .26, .2, PLATE, root, True)


def ringp(r0, r1, z0, z1, n=8, y=1.0):
    import math
    return [(r * math.cos((k + .5) * 2 * math.pi / n), r * y * math.sin((k + .5) * 2 * math.pi / n), z) for r, z in ((r0, z0), (r1, z1)) for k in range(n)]


def arm(root):  # origin = limb centre, shoulder at +1, hand at -1 (same mesh both sides)
    hull("Up", ringp(.5, .42, .9, -.1), UNDER, root); hull("UpF", [(-.42, -.52, .8), (.42, -.52, .8), (0, -.72, .1), (.5, -.2, .3), (-.5, -.2, .3), (0, -.7, .6)], PLATE, root); hull("Fore", ringp(.42, .62, -.05, -1.25), UNDER, root)
    hull("GaF", [(-.5, -.45, -.1), (.5, -.45, -.1), (-.82, -.6, -1.35), (.82, -.6, -1.35), (0, -.86, -1.42), (0, -.72, .22), (-.6, .1, -.5), (.6, .1, -.5), (-.8, .1, -1.3), (.8, .1, -1.3)], PLATE, root, False, .07); hull("GaB", [(-.5, .4, .0), (.5, .4, .0), (-.72, .7, -1.3), (.72, .7, -1.3), (0, .8, -.6), (-.6, .1, -1.2), (.6, .1, -1.2)], PLATE, root); hull("GaR", [(-.12, -.8, -.1), (.12, -.8, -.1), (0, -1.0, -1.3), (0, -.74, .34), (.2, -.75, -1.38), (-.2, -.75, -1.38)], EDGE, root)
    hull("Cuff", ringp(.84, .84, -1.36, -1.46), ice(), root, False, 0.0); blade("Elb", [(0, .5, -.5), (0, 1.05, .05), (0, 1.2, .75)], .26, .24, PLATE, root)
    hull("Fist", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.72, -.72, -1.5), (.72, .55, -1.5), (.8, -.85, -2.0), (.7, .45, -2.2), (.62, -.6, -2.4))], UNDER, root, False, .1); hull("FistP", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.8, -.3, -1.48), (.76, .6, -1.48), (.9, -.4, -2.05), (.76, .55, -2.2), (.5, .75, -1.6))], PLATE, root, False, .07)
    for k in range(4):
        x = -.57 + k * .38; hull(f"Fin{k}", [(x + a, y, z) for a in (-.16, .16) for y, z in ((-.78, -1.62), (-1.02, -1.78), (-1.0, -2.18), (-.7, -2.5), (-.4, -2.4))], EDGE, root, False, .05); hull(f"Claw{k}", [(x - .1, -.98, -1.72), (x + .1, -.98, -1.72), (x, -1.32, -1.86), (x, -1.0, -2.0)], TIP, root, False, .02)


def leg(root):  # foot at -1 (origin = limb centre)
    hull("Th", ringp(.52, .42, 1.0, -.3), UNDER, root); hull("ThF", [(-.52, -.45, .85), (.52, -.45, .85), (-.42, -.55, -.1), (.42, -.55, -.1), (0, -.8, .5), (.62, .1, .5), (-.62, .1, .5)], PLATE, root, False, .06); hull("Shin", ringp(.4, .56, -.2, -1.7), UNDER, root)
    hull("Knee", [(-.4, -.6, -.4), (.4, -.6, -.4), (0, -.85, .18), (0, -.98, -.42), (0, -.72, -.85), (.35, -.35, -.2), (-.35, -.35, -.2)], EDGE, root, False, .04); hull("KneeV", [(-.44, -.55, -.62), (.44, -.55, -.62), (-.5, -.55, -.72), (.5, -.55, -.72), (0, -.86, -.98), (0, -.86, -.88), (0, -.3, -.7)], ice(), root, False, 0.0)
    hull("Greave", [(-.5, -.5, -.72), (.5, -.5, -.72), (0, -.82, -1.0), (0, -.9, -1.75), (-.74, -.45, -1.7), (.74, -.45, -1.7), (.66, .3, -.8), (-.66, .3, -.8), (.7, .5, -1.7), (-.7, .5, -1.7)], PLATE, root, False, .07); blade("Calf", [(0, .4, -1.1), (0, .9, -.7), (0, 1.1, -.1)], .24, .22, PLATE, root)
    hull("Foot", [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.7, .75, -2.0), (.6, .6, -1.5), (.78, -.9, -2.0), (.6, -.6, -1.55), (.6, -1.1, -1.75))], PLATE, root, False, .06)
    for k in range(3): x = -.5 + k * .5; hull(f"Toe{k}", [(x - .2, -.95, -2.0), (x + .2, -.95, -2.0), (x - .17, -.95, -1.62), (x + .17, -.95, -1.62), (x, -1.62, -1.98), (x, -1.3, -1.72)], TIP, root, False, .03)


def wall(root):  # 9 wide, 6 tall brick wall, centre at the floor
    ms = [M(f"tbrick{i}", c, 0.85) for i, c in enumerate(("#c4573c", "#b34a33", "#d0694a"))]; rng = random.Random(4)
    for j in range(8):
        for i in range(-3, 4):
            x = i * 1.5 + (0.75 if j % 2 else 0)
            if abs(x) > 4.6: continue
            B.box(f"Br{j}{i}", (1.42, 0.8, 0.67), (x, (rng.random() - 0.5) * 0.06, 0.36 + j * 0.74), rng.choice(ms), root, bevel=0.06)
    B.box("Mortar", (9.4, 0.6, 5.85), (0.3, 0.05, 2.95), M("mortar", "#d9cbb4", 0.95), root, bevel=0.0)


if __name__ == "__main__":
    for nm, fn in {"head": head, "torso": torso, "arm": arm, "leg": leg, "wall": wall}.items():
        r6.reset(); root = r6.empty(nm); fn(root); B.join_by_material(root); r6.export(os.path.join(OUT, nm + ".glb")); print(nm, os.path.getsize(os.path.join(OUT, nm + ".glb")) // 1024, "KB")
