"""Huss: one kid who tears through the picture and talks to you. World: the night town from villain_world.py + his hideout (set "hide"). Look: toon_look.py + real_sets.py textures."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sold_world, hair_mop, real_sets as RS, film as F, cast, toon_look, villain_world as VW
from film import box, cyl, light
from sold_world import P_
QX = 1700; X = VW.X
cast.CAST.update(hus=P_("#e9bd96", kind="hoodie", cloth="#b3241b", word="HUSS HUSS", wsize=305, wy=.60, cord=.34, num="1", trim="#3a0a08", ink="#fff0d2", legs="#23262f", shoe="#f2efe6", bands=((.60, .645, "#fff0d2"), (.67, .70, "#fff0d2"))))
_d0 = VW.dress
def dress(r):
    _d0(r)
    if r.who == "hus": hair_mop.mop(r)
VW.dress = dress
VW.MOOD["townnight"] = dict(hor="#31508f", top="#0c1638", amb=.62, sun=("#a8c4ff", 2.0, (.45, .45, -.7)), fog=("#2a4580", 50, 320, .5), key=("#fff0e0", 1.5), rim=("#7fb0ff", 2.8))
VW.MOOD["hide"] = dict(hor="#ffe0b0", top="#ffe0b0", amb=.62, sun=("#ffdca0", .0, (.2, .5, -.8)), fog=("#e8c890", 60, 260, .15), key=("#fff0dc", 2.3), rim=("#ffd49a", 2.6)); VW.SETMOOD["hide"] = "hide"
def build_hide():  # a storage room behind the picture: plank walls, a rug, shelves of boxes, a lamp on a wire, a door
    F.CUR[0] = "hide"; random.seed(8); wd, wb = RS.wood("hw", "#3f5a60", "#7fa3a0", planks=5, seed=12); fd, fb = RS.wood("hf", "#5a3216", "#b8763c", planks=6, seed=4); dd, db = RS.wood("dr", "#5c2c14", "#b06a34", seed=9)
    MT = dict(wall=RS.mat("hwall", wd, 4.2, wb, (.5, .7), .3), floor=RS.mat("hfloor", fd, 4.6, fb, (.2, .42), .25), wood=RS.mat("hwood", dd, 3.0, db, (.24, .40), .2), door=RS.mat("hdoor", dd, (3.2, 3.2, 6.4), db, (.24, .40), .2), trim=RS.solid("htrim", "#f1e6cc", .4, var=.05), brass=RS.solid("hbrass", "#d9a441", .25, metal=1, var=.05), card=RS.solid("hcard", "#c08a50", .85, var=.15, size=1.2), card2=RS.solid("hcard2", "#a87440", .85, var=.15, size=1.2), tape=RS.solid("htape", "#e8d6a8", .5), rug=RS.solid("hrug", "#c23b2c", .95, var=.18, size=.7), rug2=RS.solid("hrug2", "#f2c14e", .95, var=.15, size=.7), teal=RS.solid("hteal", "#2c8a80", .5), blue=RS.solid("hblue", "#2f62b8", .5), dark=RS.solid("hdark", "#22242c", .5))
    W, D, H = 9.0, 9.0, 11.0; box((QX, -2, -.1), (2 * W, 34, .2), MT["floor"], bevel=0); box((QX, D + .2, H / 2), (2 * W, .4, H), MT["wall"], bevel=0); [box((QX + s * (W + .2), -2, H / 2), (.4, 34, H), MT["wall"], bevel=0) for s in (-1, 1)]; box((QX, -2, H + .1), (2 * W, 34, .2), MT["wood"], bevel=0); [box((QX, y, H - .3), (2 * W, .5, .6), MT["wood"], bevel=.06) for y in (-9, -4, 1, 6)]
    box((QX, D - .1, .35), (2 * W, .2, .7), MT["trim"], bevel=.05); [box((QX + s * (W - .1), -2, .35), (.2, 34, .7), MT["trim"], bevel=.05) for s in (-1, 1)]
    cyl((QX, 0, 0), (QX, 0, .05), 5.2, 5.2, MT["rug"], 64); cyl((QX, 0, .05), (QX, 0, .07), 4.5, 4.5, MT["rug2"], 64); cyl((QX, 0, .07), (QX, 0, .09), 4.1, 4.1, MT["rug"], 64)
    # the door, back right: it falls flat when the cops come (an empty turns it)
    dx = QX + 4.6; [box((dx + s * 1.75, D - .12, 3.5), (.4, .34, 7.0), MT["trim"], bevel=.06) for s in (-1, 1)]; box((dx, D - .12, 7.1), (3.9, .34, .45), MT["trim"], bevel=.06); box((dx, D - .02, 3.4), (3.1, .12, 6.8), RS.glow("hout", "#1c2a5c", .5), bevel=0)
    P = F.empty("hdoorpiv", (dx, D - .2, .1)); F.link(P); X["hussdoor"] = P; box((0, 0, 3.35), (3.1, .24, 6.7), MT["door"], bevel=.05, parent=P); [box((q, -.14, z), (1.05, .1, h), MT["wood"], bevel=.05, parent=P) for q in (-.72, .72) for z, h in ((1.7, 2.3), (4.9, 2.6))]; F.blob((1.2, -.3, 3.3), (.17, .17, .17), MT["brass"], 2, P)
    # shelves with boxes, back left
    for z in (2.3, 4.7, 7.1): box((QX - 4.4, D - .9, z), (6.4, 1.6, .22), MT["wood"], bevel=.04)
    [box((QX - 4.4 + s * 3.2, D - .9, 4.0), (.24, 1.6, 8.0), MT["wood"], bevel=.04) for s in (-1, 1)]
    for z in (2.41, 4.81, 7.21, .7):
        x = -7.2
        while x < -2.2: w = random.uniform(.8, 1.5); h = random.uniform(.8, 1.7); m = random.choice(("card", "card", "card2", "teal", "blue", "rug", "rug2")); box((QX + x + w / 2, D - .9, z + h / 2), (w, 1.2, h), MT[m], bevel=.05); m.startswith("card") and box((QX + x + w / 2, D - 1.51, z + h / 2), (.16, .02, h), MT["tape"], bevel=0); x += w + .12
    # boxes stacked by the walls, two posters (a gray cat with a bandaid: Easter egg), a round window
    for x, y, z, w in ((-7.4, 2.5, 0, 2.2), (-7.5, 2.4, 2.2, 1.7), (-7.2, -1.4, 0, 1.9), (7.4, 1.0, 0, 2.3), (7.5, 1.2, 2.3, 1.6), (7.3, -3.2, 0, 1.9)): box((QX + x, y, z + w / 2), (w, w, w), MT["card"], rot=random.uniform(-12, 12), bevel=.05); box((QX + x, y, z + w + .01), (.26, w * .98, .02), MT["tape"], rot=0, bevel=0)
    box((QX + .55, D - .1, 6.4), (2.3, .12, 2.9), MT["wood"], bevel=.05); box((QX + .55, D - .18, 6.4), (2.0, .06, 2.6), MT["trim"], bevel=0); gy, dk, bn = RS.solid("hgray", "#8a8f98", .7), MT["dark"], RS.solid("hband", "#e8b080", .6)
    F.blob((QX + .55, D - .24, 6.2), (.62, .05, .56), gy, 3, None, .05, 4); [F.mesh([(QX + .55 + s * .55, D - .24, 6.5), (QX + .55 + s * .15, D - .24, 6.72), (QX + .55 + s * .52, D - .24, 7.05)], [(0, 1, 2)], gy) for s in (-1, 1)]; [F.blob((QX + .55 + s * .24, D - .29, 6.28), (.09, .03, .11), dk, 2) for s in (-1, 1)]; box((QX + .72, D - .3, 5.95), (.38, .03, .13), bn, bevel=.03); F.blob((QX + .55, D - .3, 6.1), (.05, .03, .04), RS.solid("hnose", "#d07a80", .5), 2)
    cyl((QX - .6, -1, H), (QX - .6, -1, 9.2), .03, .03, MT["dark"], 8); F.blob((QX - .6, -1, 8.9), (.34, .34, .40), RS.glow("hbulb", "#ffe2a0", 5.0), 3); light("POINT", (QX - .6, -1, 8.4), 480, "#ffd9a0", .5); light("AREA", (QX, 5.5, 10), 520, "#ffe0b0", 6, (QX, 7, 3)); light("AREA", (QX - 7, -8, 8), 420, "#a8c8ff", 5, (QX, 0, 4))
    F.CUR[0] = None
def build_grab():  # a giant gloved hand: the palm is behind him, four fingers close round him from the left, the thumb from the right; the arm runs back (+y)
    F.CUR[0] = "hide"; gl, dk, cf, gd = RS.solid("gglove", "#3a2c62", .55, var=.10, size=1.4), RS.solid("gsleeve", "#15161f", .7, var=.12, size=1.6), RS.solid("gcuff", "#f3ead6", .55, var=.05), RS.solid("gbtn", "#e0ac3c", .25, metal=1, var=.05)
    P = F.empty("grab", (QX, 0, -40)); F.link(P); X["grab"] = P; X["gfing"] = []; 
    for o_ in (box((0, 1.25, 0), (3.0, 1.10, 3.0), gl, bevel=.44, parent=P), box((0, 1.75, 0), (2.3, .7, 2.3), gl, bevel=.28, parent=P)): o_.modifiers["b"].segments = 8; o_.data.polygons.foreach_set("use_smooth", [True] * len(o_.data.polygons))
    cyl((0, 1.6, 0), (0, 2.6, 0), 1.0, 1.05, gl, 32, P); cyl((0, 2.5, 0), (0, 3.5, 0), 1.42, 1.42, cf, 40, P); cyl((0, 3.3, 0), (0, 18, 0), 1.30, 1.75, dk, 40, P); F.blob((-1.36, 3.0, .35), (.16, .16, .16), gd, 2, P, 0)
    def cap_(L, q, e): cyl((0, 0, 0), (0, -L, 0), q, q * .97, gl, 40, e); F.blob((0, 0, 0), (q, q, q), gl, 1, e, 0, 4); F.blob((0, -L, 0), (q * .97,) * 3, gl, 2, e, 0, 4)  # a smooth round finger piece
    for i, (sx, z, L1, L2, w) in enumerate([(-1, 1.12 - .74 * k, 2.15 + (.12, .24, .14, -.12)[k], 1.55 + (.0, .12, .04, -.18)[k], .68) for k in range(4)] + [(1, .30, 1.95, 1.05, .80)]):
        A = F.empty(f"gA{i}", (sx * 1.40, 1.05, z)); F.link(A); A.parent = P; cap_(L1, w * .52, A); B = F.empty(f"gB{i}", (0, -L1, 0)); F.link(B); B.parent = A; cap_(L2, w * .49, B); X["gfing"].append((sx, A, B, i))
    F.CUR[0] = None
def grab(x, y, z, rot=0, close=1.0, wob=0.0, sc=1.12):  # close 0 = wide open, 1 = shut round him
    P = X["grab"]; P.location = (x, y, z); P.rotation_euler = (0, 0, math.radians(rot)); P.scale = (sc, sc, sc)
    for sx, A, B, i in X["gfing"]: c = max(0, min(1.06, close * 1.25 - .06 * (i % 4))); A.rotation_euler = (0, 0, sx * math.radians(62 * (1 - c) + wob * math.sin(i * 1.7))); B.rotation_euler = (0, 0, -sx * math.radians(18 + 66 * c))
_hide = build_hide
def build_hide2(): _hide(); build_grab()
VW.SETS["hide"] = build_hide2
_town = VW.SETS["town"]
def build_town():  # the same street at night: a moon, lit street lamps, warm windows
    _town(); F.CUR[0] = "town"; T = VW.TX; gl, pole, moon, win = RS.glow("hlamp", "#ffd98a", 6.0), RS.solid("hpole", "#20242e", .5), RS.glow("hmoon", "#fff4d8", 1.6), RS.glow("hwin", "#ffc65a", 1.9); F.blob((T - 15, 120, 62), (7.5, .6, 7.5), moon, 3, None, 0, 4)
    for i, y in enumerate(range(-26, 60, 12)):
        for s in (-1, 1):
            x = T + s * 5.4; cyl((x, y, 0), (x, y, 6.6), .13, .09, pole, 12); cyl((x, y, 6.55), (x - s * 1.5, y, 6.9), .07, .06, pole, 10); F.blob((x - s * 1.5, y, 6.7), (.34, .34, .26), gl, 3, None, 0, 3); i < 5 and light("SPOT", (x - s * 1.5, y, 6.5), 1500, "#ffc87a", .4, (x - s * 1.7, y + .1, 0), spot=110)
    F.CUR[0] = None
VW.SETS["town"] = build_town
