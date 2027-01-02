"""In this world, everyone went blind: the gray cat (soft fur, real cat eyes, the bandaid), white canes, soda bottles to hold, and one bottle with something in it"""
import bpy, math, random, numpy as np
import blind_world as BW, sold_real as SR, real_sets as RS, villain_world as VW, film as F
from blind_world import E, X, box, cyl, blob, tube, sol, put, turned, bottles, rad, C, SN, PI
lin3 = lambda c: (np.array(BW.hx(c)) / 255) ** 2.2
def fur(name, B, n, parent, seed=1):  # B: (x, y, z, rx, ry, rz) soft balls; hair lies back and down; tabby stripes, pale belly
    r = np.random.default_rng(seed); B = np.array(B, float); A = B[:, 3] * B[:, 4] + B[:, 4] * B[:, 5] + B[:, 3] * B[:, 5]; k = r.choice(len(B), n, p=A / A.sum()); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = B[k, :3] + d * B[k, 3:]; keep = np.ones(n, bool)
    for b in B: keep &= (((p - b[:3]) / b[3:]) ** 2).sum(1) > .93
    p, k, d = p[keep], k[keep], d[keep]; n = len(p); nn = d / B[k, 3:]; nn /= np.linalg.norm(nn, axis=1)[:, None]; l = nn * .55 + np.array([0, .75, -.25]) + r.normal(0, .22, (n, 3)); l /= np.linalg.norm(l, axis=1)[:, None]; L = r.uniform(.07, .15, n)[:, None]; s = np.cross(l, nn + r.normal(0, .2, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-6; w = r.uniform(.010, .018, n)[:, None]
    V_ = np.stack([p - s * w, p + s * w, p + l * L], 1).reshape(-1, 3); st = np.clip(np.sin(p[:, 1] * 13 + 2.2 * np.sin(p[:, 0] * 5) + p[:, 2] * 2.5) * 2.2 - .7, 0, 1)[:, None] * (nn[:, 2:3] > -.2); col = lin3("#8d929e") * (1 - st) + lin3("#4d515c") * st; bl = np.clip(-nn[:, 2:3] * 1.6 - .3, 0, 1); col = col * (1 - bl) + lin3("#dfe1e6") * bl; return SR.soup_mesh(name, V_, 3, col * r.uniform(.8, 1.2, (n, 1)), SR.leafmat("leafm"), parent)
def cat(name, hiss=False):
    F.CUR[0] = name; P = E(name, (0, 0, -80)); g = sol("kfur", "#7d828e", .9, var=.10); wh = sol("kwh", "#eceef2", .85, var=.05); pk = sol("kpk", "#e59aa0", .5, var=.03); bk = sol("kbk", "#0a0b0d", .05, var=.01); a = .42 if hiss else 0; hz = 1.35 if hiss else 1.72
    B = [(0, .25, .98 + a, .44, .62, .46), (0, .85, .88 + a * .5, .46, .50, .46), (0, -.25, .96 + a * .4, .38, .42, .46), (0, -.66, hz, .47, .42, .42)] + [(s * .25, y, .42, .13, .15, .44) for s in (-1, 1) for y in (-.40, 1.0)] + [(s * .25, y - .06, .09, .15, .21, .10) for s in (-1, 1) for y in (-.42, .98)]
    tl = [(0, 1.2, 1.0), (.05, 1.5, 1.3), (.1, 1.58, 1.8), (.1, 1.5, 2.3), (.06, 1.44, 2.7)] if hiss else [(0, 1.2, .8), (.3, 1.55, .55), (.75, 1.5, .5), (.95, 1.15, .62), (.9, .9, .85)]
    for p, q in zip(tl, tl[1:]): B += [tuple(p[i] + (q[i] - p[i]) * u for i in range(3)) + ((.19 if hiss else .12),) * 3 for u in (0, .33, .66)]
    for b in B: blob(b[:3], tuple(v * .97 for v in b[3:]), g, 1, P, 0, 3)
    for s in (-1, 1):
        cyl((s * .27, -.62, hz + .28), (s * .38, -.60, hz + .70 - .16 * hiss), .19, .015, g, 20, P); cyl((s * .275, -.69, hz + .30), (s * .375, -.645, hz + .62 - .16 * hiss), .12, .01, pk, 20, P); B.append((s * .31, -.60, hz + .42, .12, .08, .16))
        blob((s * .12, -1.02, hz - .13), (.14, .10, .10), wh, 1, P, 0, 3); e = blob((s * .20, -.985, hz + .07), (.135, .085, .135), RS.solid("keye", "#b6d832", .04, var=.05), 1, P, 0, 4); e.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.45, .75, .05, 1); e.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .22
        blob((s * .20, -1.045, hz + .07), (.032 if not hiss else .06, .03, .105), bk, 1, P, 0, 3); blob((s * .20 - .04, -1.072, hz + .12), .018, RS.glow("kgl", "#ffffff", 1.0), 1, P, 0, 2); [tube([(s * .16, -1.08, hz - .12 - .03 * j), (s * .40, -1.06, hz - .08 - .07 * j), (s * .66, -.98, hz - .06 - .11 * j)], .006, wh, P) for j in range(3)]
    blob((0, -1.10, hz - .05), (.055, .04, .04), pk, 1, P, 0, 3)
    if hiss: blob((0, -1.03, hz - .27), (.13, .09, .11), sol("kmo", "#5a1420", .4, var=.03), 1, P, 0, 3); [cyl((s * .07, -1.09, hz - .19), (s * .07, -1.10, hz - .29), .022, .003, wh, 8, P) for s in (-1, 1)]; B[2] = B[2]
    b = E(name + "_bd", (.20, -.93, hz + .29), P); b.rotation_euler = (rad(-38), 0, rad(24)); t = sol("kbd", "#e8b48c", .6, var=.03); box((0, -.07, 0), (.36, .03, .12), t, bevel=.012, parent=b); box((0, -.085, 0), (.12, .03, .10), sol("kbd2", "#f6d2b0", .7, var=.02), bevel=.01, parent=b)
    for s, z in ((1, 1), (-1, 1)): pass
    fu = [q for q in B]; o = fur(name + "_f", fu, 60000, P, 3 + hiss); me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3, 3); c0 = co[:, 0]; bad = (c0[:, 1] < -.90) & (np.abs(c0[:, 0]) < .40) & (c0[:, 2] < hz + .24) & (c0[:, 2] > hz - .40); co[bad] = 0; me.vertices.foreach_set("co", co.ravel()); F.CUR[0] = None; return P
def props():
    _b0(); cat("kcat"); cat("khiss", True); B = bottles(); w, rd = sol("canew", "#f6f4ee", .3, var=.02), sol("caner", "#d8281c", .35, var=.03); bk = sol("canek", "#23262c", .5, var=.05)
    for i in range(3): F.CUR[0] = f"cane{i}"; P = E(f"cane{i}", (0, 0, -80)); cyl((0, 0, .55), (0, 0, -3.1), .055, .05, w, 14, P); cyl((0, 0, .6), (0, 0, .05), .085, .085, bk, 14, P); cyl((0, 0, -3.1), (0, 0, -3.9), .05, .045, rd, 14, P)
    for i in range(8): F.CUR[0] = f"gb{i}"; P = E(f"gb{i}", (0, 0, -80)); [put(me, (0, 0, 0), -90, 1, P) for me in B[i % 4][:3]]
    F.CUR[0] = "ebot"; P = E("ebot", (0, 0, -80)); L = [put(me, (0, 0, 0), 0, 1, P) for me in B[0][:3]]; bpy.data.objects.remove(L[1]); L[0].data = L[0].data.copy(); L[0].data.materials[0] = BW.sold_new.glass("n_glass"); put(turned("liq", [(0, .03), (.24, .03), (.27, .08), (.25, .3), (.25, .9), (0, .92)], RS.glow("b_liq2", "#3a1206", .5), 20), (0, 0, 0), 0, 1, P); e = BW.eyeball(.24); e.parent = P; e.location = (0, -.13, .52); X["ebot_e"] = e
    F.CUR[0] = "pile"; P = E("pile", (0, 0, -80)); r = random.Random(5)
    for k in range(64):
        a, q = r.uniform(0, 6.3), 2.3 * r.random() ** .6; h = max(0, 1.5 - q * .62); o = E("pb%d" % k, (q * C(a), q * SN(a), .3 + h * r.random()), P); o.rotation_euler = (rad(r.uniform(60, 120)), rad(r.uniform(-30, 30)), r.uniform(0, 6.3)); [put(me, (0, 0, -.7), 0, 1, o) for me in B[k % 4][:3]]
    F.CUR[0] = None
_b0 = VW.build_props; VW.build_props = props
