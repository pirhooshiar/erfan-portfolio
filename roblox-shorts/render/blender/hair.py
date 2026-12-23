"""Styled hair: layered, overlapping locks that flow from one crown point and end in clean tips (one smooth silhouette, no loose spikes).
styled(root, mat, hi, style): head radius 0.59, z -0.58..0.58, face at -y."""
import math, random
import bmesh, r6

# style: per layer (locks, start, volume, ends(front, side, back) as z of the tips, phase); sweep = how far tips lean sideways; lift = crown height
STYLES = {
    "swept": dict(crown=(-.14, .2), sweep=.75, lift=.3, layers=((13, .0, .06, (.2, -.3, -.56), .0), (12, .0, .1, (.24, -.1, -.34), .5), (9, .0, .135, (.33, .06, -.12), .2)), flare=.07),
    "curtain": dict(crown=(0, .02), sweep=.0, lift=.26, part=True, layers=((14, .0, .06, (.24, -.4, -.6), .0), (11, .0, .1, (.24, -.2, -.42), .5), (9, .0, .13, (.32, .02, -.16), .0)), flare=.04),
    "wolf": dict(crown=(.1, .26), sweep=-.5, lift=.38, layers=((15, .0, .06, (.22, -.36, -.72), .0), (12, .0, .11, (.26, -.14, -.46), .5), (9, .0, .15, (.36, .08, -.14), .3)), flare=.13),
}


def prof(s, lift, vol, zt):
    """Crown to tip along the head's side: s 0..1 -> (radius, z)."""
    top = .6 + lift; z_sh = .34 + vol * .4; k = min(1, s / .5)
    if s < .5: a = k * math.pi / 2; return (.6 + vol) * math.sin(a), z_sh + (top - z_sh) * math.cos(a) if a < math.pi / 2 - 1e-6 else z_sh
    q = (s - .5) / .5; return .6 + vol - .03 * q, z_sh + (zt - z_sh) * q


def styled(root, m, hi, style="swept", seed=1):
    S = STYLES[style]; cx, cy = S["crown"]; rng = random.Random(seed)
    for li, (n, s0, vol, (zf, zs, zb), ph) in enumerate(S["layers"]):
        for k in range(n):
            ac = 2 * math.pi * (k + ph) / n; f = math.cos(ac); w = math.pi / n * 1.32  # azimuth 0 = the face
            zt = (zf * max(0, f) + zb * max(0, -f) + zs * (1 - abs(f))) + rng.uniform(-.05, .05); vv = vol * rng.uniform(.88, 1.12); NU, NS = 6, 14; bm = bmesh.new(); O, I = [], []
            lean = S["sweep"] * (1 if not S.get("part") else 0) + (.5 * math.copysign(1, math.sin(ac) or 1) * max(0, f) if S.get("part") else 0)
            for j in range(NS + 1):
                s = s0 + (1 - s0) * j / NS; r, z = prof(s, S["lift"], vv, zt); q = max(0, (s - .45) / .55); narrow = (1 - q ** 2.2) * .98 + .02; ro, ri = [], []
                for i in range(NU + 1):
                    u = 2 * i / NU - 1; a = ac + u * w * narrow + lean * q ** 1.3 * .55 + lean * .35 * s; ridge = (.075, .085, .1)[li] * (1 - u * u) * min(1, s * 3) * (1 - .4 * q); rr = r + ridge + S["flare"] * q ** 2.5; c = max(0, 1 - s / .6)  # crown offset fades towards the hairline
                    for lst, d in ((ro, 0), (ri, .07 * (1 - q) + .02)): R = max(.001, rr - d); lst.append(bm.verts.new((R * math.sin(a) + cx * c, -R * math.cos(a) * 1.02 + cy * c + .05, z - (d * .8 if s < .4 else 0))))
                O.append(ro); I.append(ri)
            for j in range(NS):
                for i in range(NU): bm.faces.new((O[j][i], O[j + 1][i], O[j + 1][i + 1], O[j][i + 1])); bm.faces.new((I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]))
                bm.faces.new((O[j][0], I[j][0], I[j + 1][0], O[j + 1][0])); bm.faces.new((O[j][NU], O[j + 1][NU], I[j + 1][NU], I[j][NU]))
            for i in range(NU): bm.faces.new((O[NS][i], I[NS][i], I[NS][i + 1], O[NS][i + 1]))
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); r6._obj(f"Lock{li}_{k}", bm, m, root, bevel=0.0, smooth=True)
    r6.sphere("Under", .61, (0, .16, .16), m, root, scale=(1.02, .96, .95), segs=20)
