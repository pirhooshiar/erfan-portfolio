"""The most liked Roblox video of 2027. Same kids, sets and light as gone_world. New here: Grandma, Franklin's mom, the locked-in cat, a like counter, the big LIKE button, a locker with a door, a record, a trophy, a calculator, the HUSS sign, one golden like"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from PIL import Image, ImageDraw
import gone_world as GW, villain_world as VW, sold_world as SW, sold_space as SP, hair_ugc, hair_mop, cast, film as F
from gone_world import P_, jk, T, X, E, box, cyl, blob, mesh, picture, lathe, ring, FT, rad, C, SN, PI, sol, GX, GS, GL, KX, text, blob2, RS, V
GSK, MSK2 = "#efcfb6", "#7a4c34"
cast.CAST.update(
 ggran=P_(GSK, **jk, cloth="#a33a5c", tee="#f2e6d2", trim="#f4e9d2", ink="#3a7f8c", icon="star", legs="#55507a", shoe="#f2efe8", bands=((.60, .66, "#f4e9d2"),)),
 gmom=P_(MSK2, **jk, cloth="#d8952c", tee="#f6efe0", trim="#fff2d8", ink="#b8342a", icon="star", legs="#31507c", shoe="#f2efe8", bands=((.60, .66, "#fff2d8"),)))
VW.SCALE.update(ggran=.95, gmom=1.08)
SW.HAIR.update(ggran=(("#8e8a92", "#c4c0c8", "#f2f0f4"), "crop"), gmom=(("#0a0708", "#22171a", "#4a343a"), "crop"))
_bf = cast.block_face
def face(kind="smile"):
    if cast.LOOK.get("skin") not in (GSK, MSK2): return _bf(kind)
    cast.LOOK["girl"] = 1
    try: return GW.girlface(kind)
    finally: cast.LOOK.pop("girl", None)
cast.block_face = face
_dr = VW.dress
def dress(r):
    w = r.who; _dr(r)
    if w not in ("ggran", "gmom"): return
    F.CUR[0] = "grig"; before = set(bpy.data.objects); cm = lambda n, c, **k: cast.mat(w + n, c, **k); HP, NK = (0, 0, 4.97), (0, 0, 4.02)
    if w == "ggran":
        hair_mop.mop(r, SW.HAIR[w][0], tight=.5); cast.hang(blob2((0, .25, 6.02), (.44, .44, .36), cm("bun", "#d0ccd4", rough=.9), amp=.16), r.hairp, HP); g = cm("gl", "#7a2a44", rough=.3)
        for m in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.22, minor_radius=.03, major_segments=32, minor_segments=8, location=(m * .235, -.665, 4.74), rotation=(PI / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(g); cast.hang(o, r.neck, NK)
    else: hair_ugc.apply(r, "layers", None, SW.HAIR[w][0])
    r.objs += [o for o in bpy.data.objects if o not in before and o not in r.objs]; F.CUR[0] = None
VW.dress = dress
def thumb(d, x, y, s, c):  # our own thumb: a cuff, a fist with three finger gaps, a fat thumb
    R_ = lambda a, b, e, f, r, q=c: d.rounded_rectangle((x + a * s, y + b * s, x + e * s, y + f * s), r * s, fill=q)
    R_(-.52, -.06, -.28, .48, .06); R_(-.20, -.10, .50, .48, .14); d.polygon([(x + a * s, y + b * s) for a, b in ((-.20, .10), (-.06, -.16), (.00, -.42), (.06, -.52), (.18, -.50), (.23, -.38), (.20, -.20), (.16, -.02), (.0, .2))], fill=c)
COUNT = ("4", "37", "212", "640", "1,000", "5,208", "24,018", "61,774", "100,000", "999,999"); WAS = {}
def build_props():
    _p(); new = lambda n: (F.CUR.__setitem__(0, n), E(n, (0, 0, -80)))[1]; ink, st, br = T("ink"), T("steel"), T("brass"); red, wh, gold = sol("lkred", "#d8261e", .28, spec=.6), sol("lkwh", "#f6f2ea", .4), sol("lkgold", "#e0a92c", .22, metal=.75)
    # the counter: 8 x 4.6, the numbers are pictures that change places
    P = new("lboard"); box((0, .2, 0), (8.6, .5, 5.2), sol("lbf", "#2b3350", .5), bevel=.16, parent=P); [cyl((s * 3.4, .25, -9), (s * 3.4, .25, -2.4), .16, .16, st, 16, P) for s in (-1, 1)]; X["lnum"] = []
    for i, s in enumerate(COUNT):
        im = Image.new("RGB", (1200, 700), (14, 16, 30)); d = ImageDraw.Draw(im); thumb(d, 250, 180, 250, (255, 92, 74)); d.text((700, 176), "LIKES", font=FT(190), anchor="mm", fill=(255, 246, 226)); z = 330
        while FT(z).getlength(s) > 1080: z -= 8
        d.text((600, 480), s, font=FT(z), anchor="mm", fill=(255, 214, 70)); D = E(f"lnum{i}", (0, -.08, 0), P); picture(f"lnum{i}", im, 8.0, 4.66, D, (0, 0, 0), .75); X["lnum"].append(D)
    X["lbulb"] = [SP.blob((x, -.10, z), (.13, .13, .13), RS.glow("lk_b%d" % (i % 2), ("#ffd76a", "#ff7a5a")[i % 2], 2.2), 1, P, 0, 2) for i, (x, z) in enumerate([(-4.15 + .83 * k, s * 2.46) for k in range(11) for s in (-1, 1)])]
    # the button: a fat red cap that looks at the camera, white thumb on it
    P = new("lbtn"); box((0, 0, .45), (3.7, 2.6, .9), sol("lkbase", "#e8e0cf", .5), bevel=.16, parent=P); box((0, .2, 1.5), (2.7, 1.5, 1.6), sol("lkb2", "#cfc4ae", .5), bevel=.2, parent=P); H = E("lcap", (0, -.35, 2.5), P); H.rotation_euler = (rad(62), 0, 0); lathe([(0, -.3), (1.72, -.3), (1.84, -.18), (1.84, .1), (1.72, .2), (0, .2)], st, 72, H); Q = E("lpush", (0, 0, .2), H); lathe([(0, 0), (1.46, 0), (1.46, .34), (1.38, .46), (1.2, .52), (0, .54)], red, 72, Q)
    def flat(pts, z, m): mesh([(a, b, z) for a, b in pts], [tuple(range(len(pts)))], m, parent=Q)
    bx = lambda a, b, e, f, m=wh: box(((a + e) / 2, (b + f) / 2, .58), (e - a, f - b, .12), m, bevel=.05, parent=Q)
    bx(-.86, -.62, -.52, .16); [bx(-.38, -.62 + .2 * k, .70 - .05 * abs(k - 1), -.44 + .2 * k) for k in range(4)]; o = box((-.06, .40, .58), (.36, .86, .12), wh, bevel=.05, parent=Q); o.rotation_euler = (0, 0, rad(-14))
    # the locker: a blue box with a door on a hinge; the slats leave his eyes free
    P = new("llock"); bl, b2, dk = sol("lkbl", "#35599c", .38, metal=.25), sol("lkb3", "#284680", .4, metal=.25), sol("lkdk", "#10131c", .9); W, H, D = 4.1, 6.3, 2.5
    [box((s * W / 2, 0, H / 2), (.14, D, H), bl, bevel=.03, parent=P) for s in (-1, 1)]; box((0, 0, H), (W + .14, D, .14), bl, bevel=.03, parent=P); box((0, D / 2, H / 2), (W, .1, H), dk, bevel=.02, parent=P); box((0, 0, .1), (W, D, .2), bl, bevel=.03, parent=P)
    Q = E("ldoor", (-W / 2, -D / 2 - .06, 0), P); z0, z1 = 3.38, 4.82; c = W / 2
    box((c, 0, z0 / 2 + .05), (W, .12, z0 - .1), bl, bevel=.03, parent=Q); box((c, 0, (z1 + H) / 2), (W, .12, H - z1), bl, bevel=.03, parent=Q); [box((c + s * (W / 2 - .38), 0, (z0 + z1) / 2), (.76, .12, z1 - z0 + .04), bl, bevel=.02, parent=Q) for s in (-1, 1)]
    [box((c, -.02, z), (2.7, .07, .09), b2, bevel=.02, parent=Q) for z in (z0 + .06, z1 - .06)]; [box((c, -.08, 1.0 + .26 * k), (2.0, .06, .10), b2, bevel=.02, parent=Q) for k in range(4)]; [box((c, -.08, 5.45 + .22 * k), (1.7, .06, .09), b2, bevel=.02, parent=Q) for k in range(3)]; box((W - .42, -.12, 2.75), (.20, .14, .72), st, bevel=.05, parent=Q)
    n = E("ltag", (c, -.10, 2.75), Q); im = Image.new("RGB", (560, 240), (250, 242, 220)); d = ImageDraw.Draw(im); d.text((280, 120), "TREVOR", font=FT(112), anchor="mm", fill=(40, 60, 120)); picture("ltag1", im, 1.5, .64, n, (0, 0, 0), .1)
    # a record (he breaks it), in two halves
    for k, s in (("lrecL", -1), ("lrecR", 1)):
        P = new(k); m = sol("lkvin", "#15141a", .22, spec=.8); lb = sol("lklab", "#e2402e", .5)
        def half(r, y, m, a=90, jag=0):
            pts = [(s * r * C(rad(-90 + 180 * i / 30)), r * SN(rad(-90 + 180 * i / 30))) for i in range(31)] + ([(s * .10 * (1 if i % 2 else -1), r - (2 * r) * i / 9) for i in range(1, 9)] if jag else [])
            n = len(pts); vs = [(x, yy, z) for yy in (y, y + .07) for x, z in pts]; mesh(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, parent=P)
        half(1.55, 0, m, jag=1); half(.56, -.03, lb, jag=1)
        for r in (.8, 1.0, 1.2, 1.4): SP.tube([(s * r * C(rad(a)), -.012, r * SN(rad(a))) for a in (-82, -45, 0, 45, 82)], .012, sol("lkgr", "#3a3944", .3), P, 6)
    # the trophy, one golden like, the HUSS sign, the calculator and its desk
    P = new("lcup"); lathe([(0, 0), (.95, 0), (.95, .35), (.8, .42), (.8, .62), (.3, .75), (.2, 1.2), (.34, 1.5), (.85, 1.95), (1.12, 2.7), (1.16, 3.25), (1.05, 3.25), (.95, 2.7), (0, 2.1)], gold, 60, P); [ring(.5, .09, gold, (s * 1.22, 0, 2.55), (PI / 2, 0, 0), P) for s in (-1, 1)]; im = Image.new("RGB", (620, 300), (34, 40, 70)); d = ImageDraw.Draw(im); d.text((310, 86), "MOST LIKED", font=FT(84), anchor="mm", fill=(255, 246, 226)); d.text((310, 204), "2027", font=FT(140), anchor="mm", fill=(255, 214, 70)); picture("lcup1", im, 1.9, .92, P, (0, -1.06, .42), .3); box((0, 0, .3), (2.2, 2.0, .9), sol("lkb5", "#3a2c28", .5), bevel=.1, parent=P)
    P = new("lone"); [box(c, s, gold, r, .09, P) for c, s, r in (((-.62, 0, -.1), (.26, .5, .86), 0), ((.10, 0, -.12), (1.0, .56, .86), 0), ((-.02, 0, .62), (.36, .46, .9), (0, rad(12), 0)))]; [box((.16, -.29, -.33 + .21 * k), (.86, .06, .05), sol("lkg2", "#a87414", .4), bevel=.02, parent=P) for k in range(3)]
    P = new("lsign"); im = Image.new("RGB", (900, 480), (250, 240, 214)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 886, 466), outline=(200, 40, 32), width=18); d.text((450, 246), "HUSS!", font=FT(270), anchor="mm", fill=(200, 40, 32)); picture("lsign1", im, 3.4, 1.82, P, (0, -.07, 1.6), .12); box((0, 0, 1.6), (3.5, .1, 1.92), sol("lkcb", "#b08850", .9), bevel=.03, parent=P); cyl((0, .1, -1.4), (0, .1, 1.5), .08, .08, sol("lkst", "#a87c48", .8), 12, P)
    P = new("lcalc"); box((0, 0, 0), (2.5, .42, 3.4), sol("lkca", "#3c4458", .45), bevel=.14, parent=P); im = Image.new("RGB", (900, 330), (176, 204, 160)); d = ImageDraw.Draw(im); d.text((860, 165), "9999999", font=FT(186), anchor="rm", fill=(26, 40, 30)); picture("lcalc1", im, 2.1, .78, P, (0, -.225, 1.12), .35)
    for i in range(16): x, z = -.81 + .54 * (i % 4), .36 - .50 * (i // 4); box((x, -.25, z), (.44, .14, .38), sol("lkk%d" % (2 if i % 4 == 3 else i == 12), ("#eee8da", "#d8402e", "#e8963a")[2 if i % 4 == 3 else int(i == 12)], .4), bevel=.05, parent=P); text("789/456x123-C0=+"[i], (x, -.33, z), .26, ink, ext=.01).parent = P
    P = new("lfold"); im = Image.new("RGB", (1000, 430), (250, 240, 214)); d = ImageDraw.Draw(im); thumb(d, 170, 225, 190, (200, 40, 32)); [d.text((640, y), t_, font=FT(z), anchor="mm", fill=(40, 60, 150)) for t_, y, z in (("LIKE", 130, 190), ("BUTTON", 310, 150))]; picture("lfold1", im, 2.7, 1.16, P, (0, -.05, .62), .12); box((0, 0, .62), (2.8, .06, 1.26), sol("lkcb", "#b08850", .9), bevel=.02, parent=P)
    P = new("ldesk"); wd = GW.boards("tab", "#8a5a30", "#c89a62", 3.0, k=0); box((0, 0, 2.3), (4.4, 1.9, .2), wd, bevel=.06, parent=P); [cyl((a * 1.95, b * .75, 0), (a * 1.95, b * .75, 2.2), .08, .08, st, 12, P) for a in (-1, 1) for b in (-1, 1)]
    P = new("lkey"); ring(.42, .12, gold, (0, 0, .5), (PI / 2, 0, 0), P); box((0, 0, -.55), (.2, .18, 1.5), gold, bevel=.04, parent=P); [box((.24, 0, -1.1 + .32 * k), (.36, .18, .18), gold, bevel=.03, parent=P) for k in (0, 1)]
    # the gray cat with the bandaid, locked in: brows and a red headband
    P = new("lcat"); c = F.cat(0, 0, 0, 0, None); c.parent = P; c.location = (0, 0, 0); [box((s * .17, -.765, 1.065), (.20, .05, .05), ink, (0, rad(s * 24), 0), .01, P) for s in (-1, 1)]; box((0, -.42, 1.20), (.745, .625, .065), red, bevel=.02, parent=P); box((0, -.80, .885), (.10, .05, .06), sol("lknose", "#d9788a", .4), bevel=.02, parent=P)
    F.CUR[0] = None
_p = VW.build_props; VW.build_props = build_props
def count(i):  # show number i
    for k, D in enumerate(X["lnum"]): D.location.y = -.08 if k == i else 60
