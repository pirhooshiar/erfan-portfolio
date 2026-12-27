"""One Day Off (the "I quit" story): one giant film studio with every stage side by side, so the tired actor can walk from one to the next. Import before VW.film().
Stages along x (S(i)): 0 the town, 1 mattresses + green screen, 2 trailers, 3 birthday, 4 basement, 5 the chair, 6 dentist, 7 the boss's office, 8 beach, 9 the wall with the painted door. The aisle is y -11 .. -5; every set faces -y."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw, ImageFont
import film as F, cast, soft_hair, villain_world as VW
from film import M, box, cyl, blob, mesh, link, text
X, R = VW.X, VW.R; U0 = 3000.0; S = lambda i: U0 + 27.0 * i; sign = VW.sign; T_ = soft_hair.TINT
FONT = next((p for p in ("/usr/share/fonts/opentype/inter/Inter-Black.otf", os.path.join(os.path.dirname(os.path.abspath(__file__)), "Inter-Black.otf"), "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p)), None)
# ---------------------------------------------------------------- the cast
C = dict(glow="#ffffff", glow2="#ffffff")
cast.CAST.update({
 "otis": dict(skin="#edbd98", hair=T_["teal"], style="spiky", cloth="#ff5a3c", cloth2="#e0452a", legs="#2f4fb8", stubble=1, **C),
 "carl": dict(skin="#c98d62", hair=T_["silver"], style="waves", cloth="#2c3150", cloth2="#232742", legs="#4a5272", stubble=1, **C),
 "boss": dict(skin="#e2ab84", hair=T_["purple"], style="bob", cloth="#12a08c", cloth2="#0d8674", legs="#0f6f62", suit=1, glow="#ffd24a", glow2="#fff0b0"),
 "crewA": dict(skin="#8a5a3c", hair=T_["black"] + ("#4fb0ff",), style="afro", cloth="#2c3150", cloth2="#232742", legs="#4a5272", **C),
 "crewB": dict(skin="#f0c8a8", hair=T_["red"], style="buns", cloth="#2c3150", cloth2="#232742", legs="#4a5272", **C),
 "crewC": dict(skin="#d9a47c", hair=T_["blonde"], style="swoop", cloth="#2c3150", cloth2="#232742", legs="#4a5272", **C),
 "crewD": dict(skin="#b06a44", hair=T_["green"], style="hawk", cloth="#2c3150", cloth2="#232742", legs="#4a5272", **C),
 "doorguy": dict(skin="#e6b28c", hair=T_["copper"], style="swoop", cloth="#3f7fd0", cloth2="#356cb4", legs="#2e3a52", **C)})
VW.SCALE.update(otis=.92, carl=.96, boss=.98, crewA=.94, crewB=.9, crewC=.95, crewD=.94, doorguy=1.0, dent=1.0)
def _word(txt, col, y=.34, size=.3):
    def f(im, part, side):
        if part != "torso" or side not in "fb": return im
        d = ImageDraw.Draw(im); W, H = im.size; c = im.getpixel((int(W * .08), int(H * (y - .16)))); d.rectangle((0, H * (y - .13), W, H * (y + .13)), fill=c); ft = ImageFont.truetype(FONT, int(W * size)); b = d.textbbox((0, 0), txt, font=ft); d.text(((W - b[2] - b[0]) / 2, H * y - (b[3] + b[1]) / 2), txt, font=ft, fill=col); return im
    f.__name__ = "word_" + "".join(c for c in txt if c.isalnum()).lower(); return f
VW.KIT["otis"] = dict(paint=_word("WOW!", (255, 246, 214), .36, .29)); VW.KIT["doorguy"] = dict(paint=_word("DOORS", (255, 246, 214), .36, .24)); VW.KIT["boss"] = dict(glasses=1)
for k in ("carl", "crewA", "crewB", "crewC", "crewD"): VW.KIT[k] = dict(paint=_word("CREW", (255, 210, 58), .32, .25))
# ---------------------------------------------------------------- faces that talk: "eyes~mouth" (mouth 0 shut, 1 small, 2 open, 3 wide). New eyes: tired, annoyed, spots
_bf0 = cast.block_face
def block_face(kind="smile"):
    if "~" not in kind: return _bf0(kind)
    f = cast.tex("face_" + kind.replace("~", "_m"))
    if os.path.exists(f): return f
    base, _, mod = kind.partition("+"); eyes, m = base.split("~"); m = int(m); keep = cast.LOOK; cast.LOOK = {k: v for k, v in keep.items() if k not in ("stubble", "ears")}; k = (18, 14, 16)
    src = {"tired": "neutral", "annoyed": "determined", "spots": "sad", "happy": "happy"}.get(eyes, eyes); im = Image.open(_bf0(src + ("+" + mod if mod else ""))).convert("RGB").resize((2048, 2048), Image.LANCZOS); cast.LOOK = keep; N = 2048; d = ImageDraw.Draw(im); sk = cast.rgb(keep["skin"])[:3]; dk = tuple(int(c * .74) for c in sk)
    d.rectangle((N * .33, N * .555, N * .67, N * .83), fill=sk); W = lambda p: [(x * N, y * N) for x, y in p]
    if eyes in ("tired", "annoyed", "spots") and mod != "blink":
        for s in (-1, 1):
            x = .5 + s * .135; cut = .452 if eyes == "tired" else .428
            d.rectangle((N * (x - .066), N * .372, N * (x + .066), N * cut), fill=sk); cast.stroke(d, W([(x - .062, cut), (x + .062, cut)]), 30, k, .3, .3)
            if eyes != "annoyed": cast.stroke(d, W([(x - .05, .545), (x, .565), (x + .05, .545)]), 17, dk, .5, .5)
    if eyes == "spots": [d.ellipse((N * (x - r), N * (y - r), N * (x + r), N * (y + r)), fill=(232, 92, 78)) for x, y, r in ((.2, .52, .026), (.26, .62, .02), (.17, .66, .018), (.79, .5, .024), (.74, .6, .02), (.83, .64, .022), (.5, .27, .022), (.38, .2, .018), (.63, .22, .02), (.5, .87, .02), (.36, .85, .016), (.68, .84, .018))]
    up = eyes in ("happy", "smile", "grin")
    if m == 0:
        if up: cast.stroke(d, W([(.39, .635), (.5, .745), (.61, .635)]), 27, k, .6, .6)
        elif eyes in ("annoyed", "shout", "determined"): cast.stroke(d, W([(.425, .69), (.5, .635), (.575, .69)]), 26, k, .6, .6)
        else: cast.stroke(d, W([(.425, .675), (.5, .655), (.575, .675)]), 25, k, .6, .6)
    else:
        w, h = {1: (.052, .034), 2: (.07, .062), 3: (.088, .1)}[m]; cy = .675; box_ = (N * (.5 - w), N * (cy - h), N * (.5 + w), N * (cy + h))
        if up: d.chord((N * (.5 - w * 1.3), N * (cy - h * 1.7), N * (.5 + w * 1.3), N * (cy + h)), 0, 180, fill=(70, 24, 28), outline=k, width=16)
        else: d.ellipse(box_, fill=(70, 24, 28), outline=k, width=16)
        if m > 1 and not up: d.chord((N * (.5 - w * .62), N * (cy + h * .1), N * (.5 + w * .62), N * (cy + h * 1.0)), 180, 360, fill=(214, 96, 96))
    if keep.get("stubble"): im = cast.stubble(im, 2)
    im.resize((1024, 1024), Image.LANCZOS).save(f); return f
_save0 = Image.Image.save
def _save(self, fp, *a, **k):  # several Blender processes share the picture cache: a picture appears there only when it is finished
    if not (isinstance(fp, str) and fp.startswith(cast.TMP)): return _save0(self, fp, *a, **k)
    q = f"{fp[:-4]}.{os.getpid()}{fp[-4:]}"; _save0(self, q, *a, **k); os.replace(q, fp)
Image.Image.save = _save; cast.block_face = block_face
# ---------------------------------------------------------------- moods
VW.MOOD["studio"] = dict(hor="#ffe6cc", top="#8f8cff", amb=.92, sun=("#fff4e4", 2.7, (.25, .55, -.79)), fog=("#c8b8ff", 60, 300, .25), key=("#fff4e6", .85), rim=("#ffd08a", .9))
VW.MOOD["studio_dim"] = dict(hor="#a8a8f0", top="#6a66d0", amb=.95, sun=("#d8dcff", 1.9, (.25, .55, -.79)), fog=("#7a70d0", 60, 300, .25), key=("#fff0dc", 1.0), rim=("#8affc8", 1.2))
VW.SETMOOD["studio"] = "studio"
# ---------------------------------------------------------------- the studio
def stage(i, col, name, floor, w=21, h=12.5, y=9.0, side=None):
    x = S(i); wd = M("#c98f52", var=.12); box((x, 3.6, .12), (w + .8, 12.2, .24), M("#8a5a34", var=.08), bevel=.04); box((x, 3.6, .27), (w, 11.6, .08), M(floor, var=.05), bevel=0)
    box((x, y, h / 2), (w, .3, h), M(col, var=.05, scale=.25), bevel=.03)
    for sx in (-1, 1): box((x + sx * w / 2, y - 2.6, h / 2 - .6), (.3, 5.2, h - 1.2), M(side or col, var=.05, scale=.25), bevel=.03); box((x + sx * (w / 2 + .2), y - 5.0, h / 2 - .6), (.2, .3, h - 1.2), wd, bevel=0); box((x + sx * (w / 2 + .9), y - 3.4, 3.6), (.2, .3, 8.4), wd, rot=(0, math.radians(-sx * 13), 0), bevel=0)
    s = sign(f"STAGE {i + 1}", (x - w / 2 + 2.6, -2.4, 10.6), .82, 0, (4.6, 1.5), "#ffd23a", "#2a1a30"); [box((x - w / 2 + 2.6 + q * 1.9, -2.3, 13.6), (.06, .06, 4.6), M("#2a2d38"), bevel=0) for q in (-1, 1)]; return x
def cloud(x, y, z, s=1.0, k=0): m = M("#ffffff", emit=.92, fogon=False); [blob((x + dx * s, y, z + dz * s), (r * s, .1, r * .8 * s), m, k + q, None, .04, 2) for q, (dx, dz, r) in enumerate(((0, 0, 1.0), (1.1, -.1, .8), (-1.1, -.15, .75), (.4, .5, .8), (-.5, .45, .65)))]
def flat_house(x, z0, w, h, c, roof, d_, y=6.6, name=None):
    """a painted cardboard house front: clearly a flat, with a wooden prop behind it"""
    tr = M("#fff6e6", var=.03); box((x, y, z0 + h / 2), (w, .22, h), M(c, var=.05), bevel=.03); mesh([(x - w / 2 - .4, y - .12, z0 + h), (x + w / 2 + .4, y - .12, z0 + h), (x, y - .12, z0 + h + 2.3), (x - w / 2 - .4, y + .12, z0 + h), (x + w / 2 + .4, y + .12, z0 + h), (x, y + .12, z0 + h + 2.3)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M(roof, var=.06))
    box((x, y - .16, z0 + 1.6), (1.5, .1, 3.2), M(d_, var=.05), bevel=.02); box((x + .5, y - .24, z0 + 1.6), (.16, .1, .16), M("#ffd23a"), bevel=.02)
    for sx in (-1, 1): box((x + sx * w * .31, y - .16, z0 + h - 1.7), (1.35, .08, 1.5), tr, bevel=.02); box((x + sx * w * .31, y - .2, z0 + h - 1.7), (1.1, .06, 1.25), M("#7fd8ff", emit=.55, rough=.2), bevel=0); box((x + sx * w * .31, y - .25, z0 + h - 1.7), (.08, .04, 1.25), tr, bevel=0)
    if name: box((x, y - .2, z0 + 3.75), (w * .8, .14, .9), tr, bevel=.03); text(name, (x, y - .3, z0 + 3.75), .55, M(roof, var=.02), ext=.02)
def build_studio():
    F.CUR[0] = "studio"; g = random.Random(5); x0, x1 = S(0) - 34, S(9) + 24; xc, L = (x0 + x1) / 2, x1 - x0; wallc = M("#6a5be0", var=.05, scale=.2); wd = M("#c98f52", var=.12); dk = M("#2a2d42", var=.05); wh = M("#fff6e6", var=.03)
    box((xc, -12, -.1), (L, 70, .2), M("#e39a58", var=.08, scale=.5), bevel=0); [box((xc, y, .012), (L, .06, .02), M("#c47c40"), bevel=0) for y in range(-44, 22, 3)]
    box((xc, 17, 12), (L, .6, 24), wallc, bevel=0); box((xc, 16.6, 1.4), (L, .3, 2.8), M("#ff8a3a", var=.05), bevel=0); box((xc, 16.5, 2.9), (L, .4, .3), M("#ffd23a"), bevel=0); box((x0, -12, 12), (.6, 70, 24), wallc, bevel=0); box((x1, -12, 12), (.6, 70, 24), wallc, bevel=0)
    box((xc, -45, 12), (L, .6, 24), M("#4a8ae8", var=.05, scale=.2), bevel=0); box((xc, -44.6, 1.4), (L, .3, 2.8), M("#ff8a3a", var=.05), bevel=0); [box((x0 + 12 + 22 * i, -44.5, 5), (8, .3, 10), M(("#ff5a4a", "#ffc62a", "#22b8a8")[i % 3], var=.05), bevel=.05) for i in range(int(L // 22))]
    [box((x0 + 5 + 9.2 * i, 16.6, 17.2 + 1.2 * (i % 2)), (7.6, .3, 5.4), M(("#ff8a3a", "#2fc4b0", "#ffcf3a", "#4f9cff", "#ff6a4a")[i % 5], var=.05), bevel=.12) for i in range(int(L // 9.2))]
    n0 = set(bpy.data.objects)
    for y in (-13, 1.5):  # the lighting truss: two rails, cross bars, hanging lamps
        zt = 17 if y < 0 else 15.4
        for dy, dz in ((-.35, 0), (.35, 0), (0, .6)): cyl((x0, y + dy, zt + dz), (x1, y + dy, zt + dz), .09, .09, dk, 6)
        for i in range(int(L // 6.5)):
            x = x0 + 3 + i * 6.5; c = ("#fff2c0", "#ffd0a0", "#c8f0ff")[i % 3]; cyl((x, y, zt), (x, y, zt - 1.1), .06, .06, dk, 6); cyl((x, y, zt - 1.1), (x, y - .5, zt - 2.1), .42, .62, M(("#ff5a4a", "#2a2d42", "#ffc62a", "#22b8a8")[i % 4], rough=.4), 14); cyl((x, y - .5, zt - 2.1), (x, y - .53, zt - 2.16), .56, .56, M(c, emit=2.4, fogon=False), 14)
    for o in set(bpy.data.objects) - n0: o.visible_shadow = False  # no stripes of the truss over the sets and faces
    # 1 the town: painted sky, three cardboard houses, a path, bushes, and the X
    x = stage(0, "#4fb8ff", "TOWN", "#7ade5a", w=25, h=19.5); [cloud(x + a, 8.75, b, s, k) for k, (a, b, s) in enumerate(((-7.5, 11.4, 1.1), (6.5, 12.2, 1.0), (.6, 12.0, .8), (-3.6, 15.6, 1.2), (4.6, 16.4, 1.1), (9.6, 14.6, .9)))]
    flat_house(x - 7.0, .3, 5.6, 6.0, "#ffb03a", "#e8483a", "#22b8a8", name="DONUTS"); flat_house(x, .3, 6.0, 6.8, "#ff7a8a" if 0 else "#b58aff", "#5a3ac8", "#ffd23a", y=7.4, name="TOYS"); flat_house(x + 7.2, .3, 5.6, 6.0, "#58dcc0", "#1f7fc8", "#ff6a3a", name="BOOKS")
    box((x, 1.2, .33), (5.0, 7.2, .05), M("#ffe2a8", var=.05), bevel=0); [box((x, .0, .372), (2.7, .3, .012), M("#ff2a2a", emit=.35), rot=a, bevel=0) for a in (45, -45)]; [VW.bush(x + a, b, s, k, "#38b84a") for k, (a, b, s) in enumerate(((-9.6, 4.6, 1.0), (-3.6, 5.6, .7), (3.6, 5.6, .7), (9.8, 4.4, 1.0)))]
    for k in range(12): VW.flower(x + (-1) ** k * (3.0 + (k % 3) * .55), .2 + k * .42, ("#ff5a4a", "#ffffff", "#ffd23a", "#8a5ae0")[k % 4], .3)
    cyl((x - 4.0, 6.0, .3), (x - 4.0, 6.0, 7.2), .1, .08, dk, 8); blob((x - 4.0, 6.0, 7.5), .42, M("#fff2b0", emit=1.2, fogon=False), 1, None, .02, 2)
    # 2 the green screen and the mattresses
    x = stage(1, "#2ee06a", "GREEN", "#2ee06a", w=22, h=14)
    for k, (c, dx, r) in enumerate((("#5ab8ff", 0, 2), ("#ffffff", .2, -3), ("#ff9a4a", -.2, 4), ("#b58aff", .1, -2), ("#ffffff", -.1, 2))): b = box((x + 2.6 + dx, 3.4, .7 + k * .78), (7.0, 5.0, .7), M(c, var=.04), rot=r, bevel=.22); [box((x + 2.6 + dx + q * 1.3, .86 + abs(q) * .02, .7 + k * .78), (.16, .06, .5), M("#e8ecf6" if c != "#ffffff" else "#8fc8ff"), rot=r, bevel=0) for q in (-2, -1, 0, 1, 2)]
    X["mattz"] = .7 + 4 * .78 + .35; X["mattx"] = x + 2.6
    # 3 the trailers: the pigeon's (huge, gold, a star) and his (a shed)
    x = S(2); gold = M("#ffc62a", rough=.3, metal=.15, var=.03); box((x + 3.2, 6.6, 5.2), (15.5, 6.4, 8.6), gold, bevel=.5); box((x + 3.2, 3.36, 2.3), (15.2, .1, .9), M("#8a4ae8"), bevel=.03); box((x + 3.2, 3.36, 8.6), (15.2, .1, .5), M("#8a4ae8"), bevel=.03)
    [cyl((x + 3.2 + q, 3.6, .95), (x + 3.2 + q, 2.9, .95), .95, .95, dk, 20) for q in (-5.2, 5.2)]; [cyl((x + 3.2 + q, 2.95, .95), (x + 3.2 + q, 2.86, .95), .5, .5, M("#dfe6f2", metal=.6, rough=.3), 16) for q in (-5.2, 5.2)]; box((x + 1.6, 3.32, 4.4), (2.7, .14, 6.0), M("#8a4ae8", var=.04), bevel=.05); sign("PIGEON", (x + 6.6, 3.2, 6.6), 1.1, 0, (5.4, 1.8), "#fff6e6", "#8a4ae8")
    st = [(1.0 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), 1.0 * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)]; mesh([(x + 1.6 + a * 1.0, 3.2, 5.9 + b) for a, b in st], [tuple(range(10))[::-1]], M("#fff2b0", emit=1.0, fogon=False)); [box((x + 6.6 + q, 3.3, 3.9), (2.0, .1, 1.6), M("#9fe8ff", emit=.6), bevel=.05) for q in (-1.5, 1.5)]
    box((x + 1.6, 1.2, .5), (3.2, 3.6, .1), M("#e8283a", var=.05), bevel=0); box((x + 1.6, 2.4, .7), (3.0, 1.0, .5), M("#e8283a", var=.05)); [cyl((x + 1.6 + q, -.4, 0), (x + 1.6 + q, -.4, 1.7), .09, .09, gold, 8) for q in (-1.9, 1.9)]
    box((x - 7.8, 5.0, 1.7), (3.0, 2.6, 2.8), M("#a8a49a", var=.14), rot=4, bevel=.06); box((x - 7.9, 3.6, 1.35), (1.1, .12, 2.0), M("#6a625a", var=.1), rot=4, bevel=.02); sign("KID", (x - 7.85, 3.55, 3.4), .5, 4, (1.6, .74), "#e8dcc0", "#4a3a30"); [cyl((x - 7.8 + q, 3.9, .3), (x - 7.8 + q, 3.6, .3), .32, .32, dk, 12) for q in (-1, 1)]
    # 4 the birthday
    x = stage(3, "#ffd23a", "PARTY", "#ff8a5a", side="#ff9a3a"); sign("HAPPY BIRTHDAY", (x, 8.6, 9.0), 1.2, 0, (12.6, 1.9), "#ff5a3c", "#fff6e6"); sign("10", (x, 8.6, 6.5), 1.9, 0, (3.4, 2.6), "#8a4ae8", "#fff6e6"); [VW.balloons(x + a, 6.6, ("#ff5a4a", "#3f8fff", "#58dcc0", "#b58aff"), k, 6.0) for k, a in enumerate((-7.6, 7.6))]
    for k in range(20): u = (k + .5) / 20; mesh([(-.36, 0, 0), (.36, 0, 0), (0, .02, -.95)], [(0, 1, 2)], M(("#ff5a4a", "#3f8fff", "#58dcc0", "#ffffff")[k % 4]), loc=(x - 9.6 + 19.2 * u, 8.0, 12.2 - 1.2 * math.sin(math.pi * u)))
    # 5 the basement with the glowing door
    x = stage(4, "#4a58b8", "BASEMENT", "#6a78c8", side="#414fa8"); [box((x + a, 8.8, b), (2.2, .1, .9), M(c, var=.08), bevel=.05) for a, b, c in ((-8, 2, "#5a68c8"), (-5.8, 4.4, "#3f4ca0"), (7.6, 3, "#5a68c8"), (6.2, 6.4, "#3f4ca0"), (-7, 8, "#5a68c8"), (8, 9.4, "#5a68c8"))]
    box((x, 8.7, 4.2), (5.0, .3, 7.8), M("#2a2d5a"), bevel=.05); box((x, 8.5, 4.0), (4.0, .2, 7.2), M("#5affa8", emit=2.2, fogon=False), bevel=.04); [box((x + sx * .95, 8.36, z), (1.5, .08, 2.6), M("#a8ffd8", emit=2.6, fogon=False), bevel=.03) for sx in (-1, 1) for z in (2.2, 5.6)]; cyl((x + 1.5, 8.3, 3.8), (x + 1.5, 8.1, 3.8), .2, .2, M("#ffd23a"), 12); [box((x + a, 6.8, .3 + s / 2), (s, s, s), wd, rot=r, bevel=.05) for a, s, r in ((-7.6, 2.2, 8), (-5.4, 1.5, -12), (7.4, 2.4, -6))]
    # 6 one chair, behind a rope
    x = stage(5, "#ff9a7a", "CHAIR", "#ffd8a0", side="#ff8a6a"); box((x - 5.6, 8.75, 6.4), (5.0, .14, 5.0), wh, bevel=.03); box((x - 5.6, 8.66, 6.4), (4.4, .08, 4.4), M("#8fe0ff", emit=.9, fogon=False), bevel=0); box((x - 5.6, 8.6, 6.4), (.2, .06, 4.4), wh, bevel=0); box((x - 5.6, 8.6, 6.4), (4.4, .06, .2), wh, bevel=0); VW.potplant(x + 6.6, 6.4, 1.5, "#38b84a")
    cyl((x, 4.2, .31), (x, 4.2, .36), 4.2, 4.2, M("#58c8c0", var=.05), 32); cyl((x, 4.2, .36), (x, 4.2, .38), 3.3, 3.3, M("#fff0d0", var=.03), 32); box((x + 5.0, 8.7, 7.4), (3.0, .12, 2.4), M("#8a4ae8"), bevel=.04); box((x + 5.0, 8.62, 7.4), (2.5, .06, 1.9), M("#ffe08a"), bevel=0)
    # 7 the dentist
    x = stage(6, "#8ff0e0", "DENTIST", "#a8dcf4", side="#6ae0d0"); sign("SMILE!", (x + 5.4, 8.7, 9.2), 1.1, 0, (5.4, 1.9), "#ffffff", "#1f9fd8"); E = F.empty("dchair", (x, 4.0, .3)); link(E); cm = M("#3f8fff", rough=.45, var=.04); cyl((0, 0, 0), (0, 0, 1.3), .9, .4, M("#dfe6f2", metal=.5, rough=.3), 16, E); box((0, -.4, 1.5), (2.4, 2.8, .5), cm, parent=E, bevel=.18); box((0, 1.35, 3.1), (2.4, .5, 3.6), cm, rot=(math.radians(-16), 0, 0), parent=E, bevel=.18); [box((sx * 1.35, -.2, 2.2), (.32, 2.0, .24), M("#ffffff"), parent=E, bevel=.08) for sx in (-1, 1)]
    cyl((x + 3.4, 5.4, .3), (x + 3.4, 5.4, 8.6), .12, .12, wh, 10); cyl((x + 3.4, 5.4, 8.6), (x + .9, 3.4, 8.2), .1, .1, wh, 10); cyl((x + .9, 3.4, 8.2), (x + .8, 3.2, 7.7), .4, .9, wh, 18); cyl((x + .8, 3.2, 7.7), (x + .79, 3.18, 7.66), .8, .8, M("#fff8d8", emit=2.0, fogon=False), 18); box((x - 7.4, 7.6, 2.2), (4.4, 1.8, 3.8), wh, bevel=.08); [box((x - 7.4 + q, 6.65, 2.4), (1.9, .08, 1.4), M("#6ae0d0"), bevel=.04) for q in (-1.05, 1.05)]
    # 8 the boss's office: desk, whiteboard, awards, posters of ideas
    x = stage(7, "#8a4ae8", "OFFICE", "#ffb84a", w=23, side="#7a3ad8"); box((x + 5.4, 8.7, 6.6), (9.2, .16, 6.0), M("#2a2d42"), bevel=.05); box((x + 5.4, 8.6, 6.6), (8.8, .08, 5.6), M("#ffffff", emit=.95), bevel=0)
    d_ = M("#ff6a3a", var=.06); box((x - 3.6, 3.6, 2.7), (6.4, 2.6, .3), d_, bevel=.08); box((x - 3.6, 2.5, 1.5), (6.0, .3, 2.2), M("#e0502a", var=.05), bevel=.04); [box((x - 3.6 + sx * 2.9, 3.6, 1.5), (.3, 2.4, 2.2), M("#e0502a", var=.05), bevel=.04) for sx in (-1, 1)]; sign("THE BOSS", (x - 3.6, 2.28, 1.6), .55, 0, (3.4, .95), "#ffd23a", "#2a1a30")
    X["posters"] = [sign(s, (x - 9.0 + 4.2 * (k % 2), 8.72, 9.8 - 2.3 * (k // 2)), .44, 0, (3.9, 1.9), bc, "#2a1a30") for k, (s, bc) in enumerate((("SNEEZE\nTELEPORTS", "#58dcc0"), ("PIGEON\nTALK", "#ffd23a"), ("BIRTHDAY\nNO. 412", "#ff9a7a"), ("GLOWING\nDOOR", "#8fe0ff")))]
    # 9 the beach
    x = stage(8, "#5ad0ff", "BEACH", "#ffe09a", w=23, h=14); [cloud(x + a, 8.75, b, s, 30 + k) for k, (a, b, s) in enumerate(((-6.5, 12, 1.0), (4.0, 12.3, .9)))]; sea = M("#1f8fe8", emit=.25, rough=.3, var=.05); box((x, 8.4, 2.4), (22.4, .4, 4.4), sea, bevel=.05); X["waves"] = []
    for r_ in range(2): o = mesh([(-12 + k * .5, 0, .5 + .45 * math.sin(k * 1.0 + r_)) for k in range(49)] + [(-12 + k * .5, 0, -3) for k in range(49)], [(k, 49 + k, 50 + k, k + 1) for k in range(48)], M(("#4fc0ff", "#1f8fe8")[r_], emit=.3, rough=.3), loc=(x, 7.9 - r_ * .7, 4.2 - r_ * 1.1)); X["waves"].append(o)
    VW.wm(lambda t: [setattr(o.location, "x", S(8) + .8 * math.sin(t * 1.4 + k * 2)) for k, o in enumerate(X["waves"])])
    for k in range(5): cyl((x + 8.0 + .12 * k * k * .5, 5.4, .3 + k * 1.5), (x + 8.0 + .12 * (k + 1) ** 2 * .5, 5.4, .3 + (k + 1) * 1.5), .4 - .03 * k, .37 - .03 * k, M("#b87a42", var=.1), 10)
    for k in range(7): a = k * 2 * math.pi / 7; mesh([(0, 0, 0), (1.4 * math.cos(a) - .4 * math.sin(a), 1.4 * math.sin(a) + .4 * math.cos(a), .5), (3.2 * math.cos(a), 3.2 * math.sin(a), -.7), (1.4 * math.cos(a) + .4 * math.sin(a), 1.4 * math.sin(a) - .4 * math.cos(a), .5)], [(0, 1, 2, 3)], M("#38b84a", var=.12), loc=(x + 9.5, 5.4, 7.8))
    # 10 the end wall and the door that is only paint: wobbly brush strokes on the bricks
    x = S(9); box((x, 5, 8), (20, .5, 16), M("#ffb84a", kind="brick", var=.05), bevel=0); r = random.Random(2)
    def paint(pts, c, y): mesh([(x + a, y, b) for a, b in pts], [tuple(range(len(pts)))], M(c, var=.04, rough=.35))
    paint([(-1.98, .1), (1.9, .0), (2.05, 6.9), (-1.85, 7.05)], "#fff6e6", 4.72); paint([(-1.6, .1), (1.55, .05), (1.68, 6.5), (-1.5, 6.62)], "#e8283a", 4.70); [paint([(a - .52, b), (a + .5, b + .04), (a + .55, b + 2.3), (a - .5, b + 2.22)], "#b81e30", 4.68) for a in (-.75, .78) for b in (.6, 3.6)]; paint([(1.1 + .16 * math.cos(q), 3.3 + .17 * math.sin(q)) for q in [k * .628 for k in range(10)]], "#ffd23a", 4.67); [box((x + a, 4.7, -l / 2 + .15), (.09, .02, l), M("#e8283a", rough=.35), bevel=0) for a, l in ((-1.2, .1), (.3, .1))]
    for a, z0, l in ((-1.3, .1, 0),): pass
    cyl((x + 3.4, 3.9, 0), (x + 3.4, 3.9, 1.1), .55, .62, M("#dfe6f2", metal=.4, rough=.35), 16); cyl((x + 3.4, 3.9, 1.1), (x + 3.4, 3.9, 1.13), .52, .52, M("#e8283a", rough=.3), 16); sign("EXIT", (x, 4.6, 8.4), .95, 0, (3.4, 1.5), "#38b84a", "#ffffff")
    # what stands about in the aisle: crates, cables, softboxes, clothes rack
    for i in range(9):
        x = S(i) + 13.5; box((x + .2, 1.5, .8), (1.7, 1.4, 1.6), M(("#ff5a4a", "#3f8fff", "#22b8a8", "#ffc62a")[i % 4], var=.06), rot=8 * (-1) ** i, bevel=.07); box((x - .1, 1.6, 2.1), (1.2, 1.1, .9), dk, rot=-12, bevel=.06)
        softbox(S(i) + 10.4, -3.0, 30); softbox(S(i) - 10.8, -3.4, -30)
        pts = [(S(i) - 12 + k * 1.3, -4.2 + .8 * math.sin(k * .9 + i)) for k in range(20)]; [cyl((*pts[k], .07), (*pts[k + 1], .07), .07, .07, dk, 6) for k in range(19)]
def softbox(x, y, rz):
    E = F.empty("soft", (x, y, 0)); link(E); E.rotation_euler = (0, 0, math.radians(rz)); dk = M("#2a2d42", var=.05); cyl((0, 0, 1.0), (0, 0, 7.2), .09, .07, dk, 8, E); [cyl((0, 0, 1.4), (1.0 * math.cos(a), 1.0 * math.sin(a), 0), .06, .06, dk, 6, E) for a in (0, 2.1, 4.2)]
    box((0, .3, 7.8), (2.2, .8, 2.2), M("#ffb52e", var=.05), rot=(math.radians(-16), 0, 0), parent=E, bevel=.1); box((0, .74, 7.68), (2.0, .06, 2.0), M("#fff8e0", emit=1.7, fogon=False), rot=(math.radians(-16), 0, 0), parent=E, bevel=0)
VW.SETS["studio"] = build_studio
# ---------------------------------------------------------------- props
_props0 = VW.build_props
def build_props():
    _props0(); dk = M("#2a2d42", var=.05); wh = M("#fff6e6", var=.03); ink = M("#1c1a22", var=.02)
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -60)); link(e); X[n] = e; return e
    def tx(s, loc, size, c, e, rot=(90, 0, 0), emit=0): o = text(s, loc, size, M(c, emit=emit, fogon=False) if emit else M(c, var=.02), rot, ext=.015); o.parent = e; return o
    for n in ("fcam", "fcam2"):  # a film camera on a tripod; the lens looks to -y
        e = col(n); [cyl((0, 0, 3.6), (1.5 * math.cos(a), 1.5 * math.sin(a), 0), .1, .08, dk, 8, e) for a in (1.57, 3.67, 5.76)]; box((0, 0, 4.5), (1.3, 2.4, 1.5), M("#3a3f5e", rough=.4), parent=e, bevel=.12); cyl((0, -1.2, 4.5), (0, -2.1, 4.5), .5, .62, dk, 20, e); cyl((0, -2.1, 4.5), (0, -2.13, 4.5), .5, .5, M("#5ad8ff", emit=.8, rough=.1), 20, e); [cyl((-.2, y, 5.75), (.2, y, 5.75), .55, .55, M("#ff5a3c", rough=.4), 22, e) for y in (-.05, 1.05)]; X[n + "_rec"] = VW._sphere((.4, -1.1, 5.42), .24, M("#ff2020", emit=4.0, fogon=False), 12); link(X[n + "_rec"]); X[n + "_rec"].parent = e
    e = col("dchairs"); [box((sx * .9, 0, 1.6), (.12, 1.3, .12), M("#c98f52"), parent=e, bevel=0) for sx in (-1, 1)]; [cyl((sx * .9, -.6 * q, 1.6), (sx * .9, .6 * q, 0), .06, .06, M("#c98f52"), 6, e) for sx in (-1, 1) for q in (-1, 1)]; box((0, 0, 1.6), (1.8, 1.1, .1), M("#ff5a3c"), parent=e, bevel=.02); box((0, .6, 3.0), (1.9, .08, .9), M("#ff5a3c"), parent=e, bevel=.02); tx("BOSS", (0, .54, 3.0), .5, "#ffffff", e)
    e = col("clap"); box((0, 0, 0), (3.0, .14, 2.0), M("#22253a"), parent=e, bevel=.03); X["clapt"] = tx("IN THIS WORLD", (0, -.1, .42), .32, "#ffffff", e); X["clapb"] = tx("TAKE 412", (0, -.1, -.35), .42, "#ffd23a", e); a_ = F.empty("claparm", (-1.45, 0, 1.12)); link(a_); a_.parent = e; X["claparm"] = a_; box((1.45, 0, .14), (3.0, .14, .34), wh, parent=a_, bevel=.02); [box((.35 + k * .62, -.02, .14), (.3, .14, .34), M("#22253a"), rot=(0, math.radians(25), 0), parent=a_, bevel=0) for k in range(5)]
    e = col("ladder"); [cyl((sx * .8, -.9 * q, 5.0), (sx * 1.1, q * -1.7, .3), .1, .1, M("#ffc62a"), 8, e) for sx in (-1, 1) for q in (-1, 1)]; [box((0, -.9 - .16 * k, 4.4 - .95 * k), (1.9, .34, .12), M("#ffc62a"), parent=e, bevel=.02) for k in range(5)]; box((0, 0, 5.05), (2.2, 2.0, .16), M("#ff8a3a"), parent=e, bevel=.03)
    e = col("sunlamp"); sm = M("#ffd21f", emit=1.15, fogon=False); cyl((0, .12, 0), (0, -.12, 0), 1.55, 1.55, sm, 36, e); [mesh([(1.75 * math.cos(q - .13), 0, 1.75 * math.sin(q - .13)), (1.75 * math.cos(q + .13), 0, 1.75 * math.sin(q + .13)), (2.5 * math.cos(q), 0, 2.5 * math.sin(q))], [(0, 1, 2)], M("#ff9f1f", emit=1.0, fogon=False), parent=e) for q in [k * math.pi / 6 for k in range(12)]]; cyl((0, .14, 0), (0, .5, 0), .7, .5, dk, 16, e); [box((sx * .75, .2, -1.9), (.1, .1, 1.2), dk, parent=e, bevel=0) for sx in (-1, 1)]
    e = col("mop"); cyl((0, 0, .5), (0, 0, 5.4), .1, .1, M("#d8a050"), 10, e); [cyl((.34 * math.cos(q), .3 * math.sin(q), 5.5), (.72 * math.cos(q) * (1 + .2 * (k % 3)), .55 * math.sin(q), 4.1 - .35 * (k % 3)), .13, .08, M("#fff2d0" if k % 2 else "#ffe2a0", var=.05), 7, e, .15, 4, k) for k, q in enumerate([k * .33 for k in range(19)]) if not 4.1 < q % 6.283 < 5.35]
    blob((0, 0, 5.55), (.55, .5, .36), M("#fff2d0", var=.05), 1, e, .06, 2); cyl((0, -.24, 4.75), (0, -.34, 4.75), .72, .72, M("#ffe6c0", var=.02), 26, e); [cyl((sx * .24, -.34, 4.88), (sx * .24, -.38, 4.88), .16, .16, M("#ffffff"), 16, e) for sx in (-1, 1)]; [cyl((sx * .24 + .03, -.38, 4.86), (sx * .24 + .03, -.4, 4.86), .08, .08, ink, 12, e) for sx in (-1, 1)]; [box((.3 * math.sin(q), -.37, 4.68 - .3 * math.cos(q)), (.13, .03, .06), ink, rot=(0, -q, 0), parent=e, bevel=0) for q in (-.8, -.5, -.2, .1, .4, .7)]
    sh = M("#3f8fff", var=.04); box((0, 0, 3.0), (1.7, .8, 1.9), sh, parent=e, bevel=.12); [box((sx * 1.15, 0, 3.35), (.8, .62, .75), sh, parent=e, bevel=.1) for sx in (-1, 1)]; tx("BFF", (0, -.43, 3.1), .62, "#ffd23a", e); cyl((0, 0, .3), (0, 0, 1.1), .72, .85, M("#ff5a3c", rough=.4), 20, e)
    e = col("pigeon"); g_ = M("#8f9cc8", var=.06); blob((0, .1, .75), (.62, .85, .6), g_, 2, e, .04, 3); h_ = F.empty("ph", (0, -.55, 1.45)); link(h_); h_.parent = e; X["phead"] = h_; blob((0, 0, .1), (.4, .4, .42), M("#5a78d8", var=.06), 3, h_, .03, 3); cyl((0, .05, -.55), (0, .02, -.1), .42, .34, M("#58c0a8", var=.08, rough=.4), 16, h_); cyl((0, -.34, .02), (0, -.72, -.06), .13, .02, M("#ffb03a"), 10, h_)
    [VW.link(VW._sphere((sx * .2, -.32, .2), .12, M("#ffffff"), 14)) for sx in ()]; 
    for sx in (-1, 1): o = VW._sphere((sx * .22, -.28, .2), .13, M("#ff9a2a"), 14); link(o); o.parent = h_; o = VW._sphere((sx * .24, -.385, .2), .06, ink, 10); link(o); o.parent = h_; box((sx * .22, -.31, .325), (.28, .14, .06), M("#5a78d8"), rot=(0, sx * .2, 0), parent=h_, bevel=.02); blob((sx * .6, .2, .82), (.16, .7, .42), M("#7484b8", var=.05), 5, e, .05, 2); cyl((sx * .24, 0, .3), (sx * .24, 0, 0), .05, .05, M("#ff7a4a"), 6, e); box((sx * .24, -.1, .03), (.26, .36, .06), M("#ff7a4a"), parent=e, bevel=.01)
    box((0, 1.0, .72), (.6, .7, .1), M("#7484b8"), parent=e, bevel=.03)
    e = col("wig"); [cyl((0, 0, .1), (.62 * math.cos(q) * (1 - .5 * (k % 2)), .55 * math.sin(q) * (1 - .5 * (k % 2)), .75 + .35 * (k % 2)), .3, .03, M(("#16a0a6", "#3fc8c4")[k % 2], var=.1), 8, e) for k, q in enumerate([k * .45 for k in range(14)])]; blob((0, 0, .15), (.75, .66, .32), M("#16a0a6", var=.12), 2, e, .1, 2)
    e = col("mort"); box((0, 0, 0), (1.9, .04, 2.4), M("#ffffff", var=.01), parent=e, bevel=0); tx("MORTGAGE", (0, -.035, .82), .3, "#e8283a", e); tx("$$$$$$$$", (0, -.035, .28), .32, "#1c1a22", e); [box((0, -.03, -.15 - .2 * k), (1.4 - .3 * (k % 2), .01, .06), M("#9aa2b8"), parent=e, bevel=0) for k in range(4)]; box((.55, -.035, -.95), (.6, .01, .22), M("#e8283a"), parent=e, bevel=0)
    e = col("clock"); cyl((0, .15, 0), (0, -.1, 0), 1.9, 1.9, M("#ff5a3c", rough=.4), 36, e); cyl((0, -.1, 0), (0, -.13, 0), 1.65, 1.65, M("#ffffff", emit=.4), 36, e); [box((1.35 * math.sin(k * math.pi / 6), -.15, 1.35 * math.cos(k * math.pi / 6)), (.12, .03, .28), ink, rot=(0, k * math.pi / 6, 0), parent=e, bevel=0) for k in range(12)]; X["hands"] = []
    for l, w in ((1.25, .1), (.85, .16)): h = F.empty("hand", (0, -.18, 0)); link(h); h.parent = e; box((0, 0, l / 2), (w, .03, l), ink, parent=h, bevel=0); X["hands"].append(h)
    e = col("tally"); box((0, 0, 0), (5.6, .2, 3.6), M("#c98f52"), parent=e, bevel=.05); box((0, -.1, 0), (5.1, .06, 3.1), M("#1f6a50", var=.05), parent=e, bevel=0); tx("THROWS", (0, -.16, 1.1), .5, "#ffffff", e); X["tallyn"] = tx("41", (0, -.16, -.3), 1.7, "#ffd23a", e)
    e = col("cake"); [cyl((0, 0, z), (0, 0, z + .5), r, r, M(c, var=.03), 28, e) for z, r, c in ((0, 1.2, "#fff2e0"), (.5, .85, "#8fe0ff"))]; [blob((1.2 * math.cos(q), 1.2 * math.sin(q), .48), .15, M("#ff5a3c"), k, e, .02, 1) for k, q in enumerate([k * .524 for k in range(12)])]; tx("10", (0, -.2, 1.42), .8, "#8a4ae8", e); [cyl((sx * .55, 0, 1.0), (sx * .55, 0, 1.5), .05, .05, M("#ffffff"), 6, e) for sx in (-1, 1)]; [blob((sx * .55, 0, 1.62), (.08, .08, .14), M("#ffb03a", emit=2.5, fogon=False), 1, e, .05, 1) for sx in (-1, 1)]
    e = col("cakes"); g = random.Random(3)
    for k in range(26): x_, y_ = (k % 9 - 4) * 2.3 + g.uniform(-.2, .2), (k // 9) * 2.3; c = ("#fff2e0", "#8fe0ff", "#ffb88a", "#c8a8ff")[k % 4]; cyl((x_, y_, 0), (x_, y_, .9), 1.0, 1.0, M(c, var=.03), 20, e); cyl((x_, y_, .9), (x_, y_, 1.4), .65, .65, M(("#ff5a3c", "#ffffff", "#8a4ae8")[k % 3], var=.03), 18, e); tx("10", (x_, y_ - .1, 1.8), .7, "#ffd23a", e, emit=.7)
    e = col("script"); box((0, 0, 0), (2.4, .06, 3.0), M("#ffffff", var=.01), parent=e, bevel=0); tx("SCENE 9", (0, -.045, 1.12), .36, "#e8283a", e); tx("GLOWING DOOR.\nHE ASKS\nZERO\nQUESTIONS.", (0, -.045, -.1), .31, "#1c1a22", e)
    e = col("chair"); w_ = M("#ffc62a", var=.05, rough=.5); box((0, 0, 1.7), (2.1, 1.9, .26), w_, parent=e, bevel=.06); box((0, .85, 3.3), (2.1, .22, 1.2), w_, parent=e, bevel=.06); [box((sx * .9, sy * .8, .8 if sy < 0 else 2.0), (.24, .24, 1.6 if sy < 0 else 4.0), w_, parent=e, bevel=.03) for sx in (-1, 1) for sy in (-1, 1)]; box((0, 0, 1.92), (1.8, 1.6, .22), M("#ff5a3c", var=.05), parent=e, bevel=.1)
    e = col("rope"); [cyl((q, 0, 0), (q, 0, 2.4), .1, .1, M("#ffd23a", metal=.4, rough=.3), 10, e) for q in (-3, 3)]; [VW.link if 0 else blob((q, 0, 2.5), .22, M("#ffd23a", metal=.4, rough=.3), 1, e, .0, 2) for q in (-3, 3)]; pr = [(-3 + 6 * k / 14, 2.2 - 1.0 * math.sin(math.pi * k / 14)) for k in range(15)]; [cyl((pr[k][0], 0, pr[k][1]), (pr[k + 1][0], 0, pr[k + 1][1]), .13, .13, M("#e8283a"), 8, e) for k in range(14)]; box((0, -.16, 1.2), (3.0, .08, 1.0), M("#ffffff"), parent=e, bevel=.03); tx("NOT TODAY", (0, -.22, 1.2), .42, "#e8283a", e)
    e = col("cal"); box((0, 0, 0), (3.0, .1, 3.2), M("#ffffff"), parent=e, bevel=.02); box((0, -.04, 1.2), (3.0, .1, .8), M("#e8283a"), parent=e, bevel=.02); X["calt"] = tx("APRIL", (0, -.11, 1.2), .52, "#ffffff", e); [box((-1.05 + .42 * (k % 6), -.07, .45 - .42 * (k // 6)), (.3, .02, .3), M("#d8deea" if k != 15 else "#ffd23a"), parent=e, bevel=0) for k in range(24)]
    e = col("phone"); box((0, 0, 0), (.5, .12, 1.0), M("#22253a", rough=.3), parent=e, bevel=.06); box((0, -.07, .02), (.42, .02, .82), M("#5ad8ff", emit=1.2, fogon=False), parent=e, bevel=.02)
    e = col("pad"); box((0, 0, 0), (1.3, .1, 1.7), M("#ffd23a"), parent=e, bevel=.03); box((0, -.06, -.06), (1.14, .02, 1.42), M("#ffffff"), parent=e, bevel=0); tx("IDEAS", (0, -.08, .48), .26, "#e8283a", e); [box((0, -.075, .2 - .2 * k), (.8, .01, .05), M("#5a6480"), parent=e, bevel=0) for k in range(4)]
    e = col("padback"); box((0, 0, 0), (1.3, .1, 1.7), M("#ffd23a"), parent=e, bevel=.03); tx("IDEAS", (0, -.07, 0), .3, "#e8283a", e)
    e = col("pen"); cyl((0, 0, -.35), (0, 0, .35), .05, .05, M("#e8283a"), 8, e)
    e = col("thermo"); cyl((0, 0, 0), (0, -.9, .1), .05, .05, M("#ffffff"), 8, e); blob((0, -.95, .1), .1, M("#ff2020", emit=.8, fogon=False), 1, e, 0, 1)
    X["thermos"] = []
    for k in range(5): e = col(f"th{k}"); cyl((0, 0, 0), (0, -.7, .08), .05, .05, M("#ffffff"), 8, e); blob((0, -.74, .08), .1, M("#ff2020", emit=.8, fogon=False), 1, e, 0, 1)
    e = col("ring"); bpy.ops.mesh.primitive_torus_add(major_radius=1.35, minor_radius=.34, major_segments=32, minor_segments=12); o = bpy.context.object; link(o); o.data.materials.append(M("#ffffff", rough=.4)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.parent = e
    for k in range(4): bpy.ops.mesh.primitive_torus_add(major_radius=1.35, minor_radius=.36, major_segments=48, minor_segments=12); o = bpy.context.object; link(o); o.data.materials.append(M("#ff5a3c", rough=.4)); o.parent = e; bm = o.data; keep = [p.index for p in bm.polygons if (math.atan2(p.center.y, p.center.x) + math.pi) % (math.pi / 2) < math.pi / 4 and int((math.atan2(p.center.y, p.center.x) + math.pi) // (math.pi / 2)) == k]; vs = [v.co[:] for v in bm.vertices]; fs = [tuple(bm.polygons[i].vertices) for i in keep]; bpy.data.objects.remove(o); mesh(vs, fs, M("#ff5a3c", rough=.4), True, parent=e)
    e = col("sandy"); sm = M("#ffcf70", var=.08); blob((0, 0, 0), (3.6, 2.4, 4.6), sm, 4, e, .06, 4); [cyl((sx * 3.0, -.3, 1.4), (sx * 5.2, -.8, 3.6), .7, .45, sm, 14, e) for sx in (-1, 1)]; [blob((sx * 5.4, -.8, 3.9), .75, sm, 3, e, .08, 2) for sx in (-1, 1)]
    for sx in (-1, 1): o = VW._sphere((sx * 1.1, -2.05, 2.2), (.75, .4, .85), M("#ffffff"), 20); link(o); o.parent = e; o = VW._sphere((sx * 1.05, -2.44, 2.15), (.3, .14, .36), ink, 14); link(o); o.parent = e
    mesh([(1.6 * math.cos(q), -2.38 + .14 * abs(math.cos(q)), .7 + 1.1 * math.sin(q) * (1 if math.sin(q) < 0 else .1)) for q in [k * math.pi / 14 for k in range(28)]], [tuple(range(28))], M("#8a2a2a"), parent=e); [cyl((sx * 1.7, -2.0, 3.1), (sx * .7, -2.25, 3.35), .1, .1, ink, 8, e) for sx in (-1, 1)]; o = blob((.4, -.6, 4.5), (1.0, 1.0, .3), M("#ff5a3c"), 2, e, .1, 2)
    e = col("btn"); box((0, 0, 0), (8.4, 1.2, 2.5), M("#ff1f2f", rough=.35, var=.02), parent=e, bevel=.5); tx("SUBSCRIBE", (0, -.64, 0), 1.25, "#ffffff", e, emit=.8); box((0, .2, 0), (8.9, .9, 3.0), wh, parent=e, bevel=.5)
    e = col("bell"); bm_ = M("#ffd23a", rough=.3, metal=.2); cyl((0, 0, -.6), (0, 0, .5), .95, .5, bm_, 24, e); blob((0, 0, .5), (.5, .5, .4), bm_, 1, e, 0, 2); blob((0, 0, -.72), .22, M("#ff8a1f"), 1, e, 0, 2)
    e = col("board"); X["btx"] = [tx(s, (0, -.02, z), q, c, e) for s, z, q, c in (("1 DAY OFF", 1.5, 1.15, "#e8283a"), ("WHEN ENOUGH", .1, .72, "#1c1a22"), ("PEOPLE SUBSCRIBE", -1.1, .72, "#1c1a22"))]
    e = col("zzz"); X["zs"] = [tx("Z", (0, 0, 0), .7 + .2 * k, "#8fe0ff", e, emit=1.2) for k in range(3)]
    e = col("ep"); box((0, 0, 0), (7.4, .2, 2.6), M("#22253a"), parent=e, bevel=.06); tx("TODAY'S EPISODE", (0, -.13, .62), .52, "#ffd23a", e); tx("THE TIRED KID", (0, -.13, -.38), .84, "#ffffff", e); [box((sx * 3.0, 0, 3.4), (.08, .08, 4.4), dk, parent=e, bevel=0) for sx in (-1, 1)]
    e = col("tool"); box((0, 0, 0), (1.7, .8, .9), M("#e8283a", rough=.4), parent=e, bevel=.08); cyl((-.5, 0, .6), (.5, 0, .6), .08, .08, dk, 8, e)
    e = col("wpaint"); r = random.Random(1); mesh([(-1.3, 0, .1), (-.3, 0, 0), (1.2, 0, .15), (1.35, 0, 5.4), (.2, 0, 5.7), (-1.2, 0, 5.4)], [(0, 1, 2, 3, 4, 5)], M("#fff6e6"), parent=e)
    F.CUR[0] = None
VW.build_props = build_props
