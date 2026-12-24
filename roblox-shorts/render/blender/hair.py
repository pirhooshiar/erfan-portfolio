"""Styled hair: layered, overlapping locks that flow from one crown point and end in clean tips (one smooth silhouette, no loose spikes).
styled(root, mat, hi, style): head radius 0.59, z -0.58..0.58, face at -y."""
import math, random
import bmesh, r6

# style: per layer (locks, start, volume, ends(front, side, back) as z of the tips, phase); sweep = how far tips lean sideways; lift = crown height
STYLES = {  # low volume, no shelf: every layer reaches nearly the same hairline, so the hair reads as one shape
    "swept": dict(crown=(-.12, .16), sweep=.7, lift=.2, layers=((11, .0, .03, (.2, -.26, -.5), .0), (9, .0, .05, (.2, -.2, -.46), .5), (7, .0, .07, (.22, -.16, -.4), .0)), flare=.0),
    "curtain": dict(crown=(0, .02), sweep=.0, lift=.17, part=True, layers=((11, .0, .035, (.24, -.34, -.54), .0), (9, .0, .06, (.24, -.24, -.44), .5), (7, .0, .08, (.3, -.12, -.34), .0)), flare=.0),
    "bob": dict(crown=(.08, .06), sweep=.25, lift=.18, layers=((13, .0, .05, (.22, -.62, -.7), .0), (11, .0, .08, (.22, -.56, -.66), .5), (8, .0, .1, (.26, -.44, -.58), .0)), flare=.05),
    "wolf": dict(crown=(.1, .2), sweep=-.5, lift=.2, layers=((11, .0, .03, (.2, -.3, -.6), .0), (9, .0, .05, (.2, -.24, -.54), .5), (7, .0, .07, (.22, -.2, -.48), .5)), flare=.02),
}


def prof(s, lift, vol, zt):
    """Crown to tip along the head's side: s 0..1 -> (radius, z)."""
    top = .6 + lift; z_sh = .5; k = min(1, s / .5)
    if s < .5: a = k * math.pi / 2; return (.62 + vol) * math.sin(a) ** .62, z_sh + (top - z_sh) * math.cos(a) ** .62 if a < math.pi / 2 - 1e-6 else z_sh
    q = (s - .5) / .5; return .62 + vol * (1 - .85 * q) - .01 * q, z_sh + (zt - z_sh) * q


def styled(root, m, hi, style="swept", seed=1):
    S = STYLES[style]; cx, cy = S["crown"]; rng = random.Random(seed)
    for li, (n, s0, vol, (zf, zs, zb), ph) in enumerate(S["layers"]):
        for k in range(n):
            ac = 2 * math.pi * (k + ph) / n; f = math.cos(ac); w = math.pi / n * 1.32  # azimuth 0 = the face
            zt = (zf * max(0, f) + zb * max(0, -f) + zs * (1 - abs(f))) + rng.uniform(-.05, .05); vv = vol * rng.uniform(.88, 1.12); NU, NS = 6, 14; bm = bmesh.new(); O, I = [], []
            lean = S["sweep"] * (1 if not S.get("part") else 0) + (.5 * math.copysign(1, math.sin(ac) or 1) * max(0, f) if S.get("part") else 0)
            for j in range(NS + 1):
                s = s0 + (1 - s0) * j / NS; r, z = prof(s, S["lift"], vv, zt); q = max(0, (s - .45) / .55); narrow = (1 - q ** 1.6) * .98 + .02; ro, ri = [], []
                for i in range(NU + 1):
                    u = 2 * i / NU - 1; a = ac + u * w * narrow + lean * q ** 1.3 * .55 + lean * .35 * s; ridge = (.05, .055, .06)[li] * (1 - u * u) * min(1, s * 3) * (1 - .4 * q); rr = r + ridge + S["flare"] * q ** 2.5; c = max(0, 1 - s / .6)  # crown offset fades towards the hairline
                    for lst, d in ((ro, 0), (ri, .07 * (1 - q) + .02)): R = max(.001, rr - d); lst.append(bm.verts.new((R * math.sin(a) + cx * c, -R * math.cos(a) * 1.02 + cy * c + .05, z - (d * .8 if s < .4 else 0))))
                O.append(ro); I.append(ri)
            for j in range(NS):
                for i in range(NU): bm.faces.new((O[j][i], O[j + 1][i], O[j + 1][i + 1], O[j][i + 1])); bm.faces.new((I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]))
                bm.faces.new((O[j][0], I[j][0], I[j + 1][0], O[j + 1][0])); bm.faces.new((O[j][NU], O[j + 1][NU], I[j + 1][NU], I[j][NU]))
            for i in range(NU): bm.faces.new((O[NS][i], I[NS][i], I[NS][i + 1], O[NS][i + 1]))
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(f"Lock{li}_{k}", bm, m, root, bevel=0.0, smooth=True)
    r6.cyl("Cap", .62, .2, (0, .03, .56), m, root, bevel=.09)  # same shape as the head, a hair bigger: no skin can show between locks
    r6.sphere("Under", .61, (0, .16, .16), m, root, scale=(1.02, .96, .95), segs=20)
