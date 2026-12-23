"""Set props + episode cast for "In This Town, Two Giants Knock on New Year's. Pick the Wrong One..." (Roblox style,
original, no logos; the only words are real-font Inter text: the gate banner, the flip calendar, the cake's number
candles and the baby's sash).

    python3 blender/build_giants.py                  # everything (bpy as a module, or blender -b --factory-startup -P ...)
    python3 blender/build_giants.py -- gate cake      # only some props
    python3 blender/build_giants.py -- cast           # only the cast

Built by REUSE (owner, Dec 22): the town is lightest/town (the same snowy street on New Year's Eve; the gate stands at
its east end, across the road), the story houses are the lightest props (bakery, Mr. Fig's house, the mayor's house),
our living room is house/living, Grandpa is Frost Man's Grandpa wearing Kai's black puffer with the orange stripes
(build_frost garments), the mascot cat is frost/cat_band (+ a tiny party hat here), the padlock is lightest/padlock.

Props (assets/giants/<prop>.glb), Three.js coordinates, face +z, origin on the ground under the middle unless noted:
  gate        the town wall + gateway, built facing +z (the town side); place it with rot y -90 so it faces -x (the
              town). Wall along x (-70..70), 4 thick (z -2..2), 8 tall with crenels; gateway opening x -7..7, 18.6 tall;
              two towers (x +-7..+-13) to y 16.6 with lanterns; slim posts carry the arch beam y 18.6..22. Snow on the tops.
  gate_leaf   one iron-bar gate leaf 7 wide x 7.5 tall (the giants show over it); origin at the hinge foot, the leaf runs toward +x. The latch
              plate is on its free end at y 3.2 (the lock sits there, on the +z face).
  banner      the freeze-frame sign: red cloth 15 x 4.6 with a gold rim, "WELCOME NEW YEAR!" / "(THE REAL ONE THIS
              TIME)" + small print "Gate closes at 12:00. No cake refunds."; origin at its middle, facing +z.
  cal_dec31 / cal_jan1   the big flip calendar on its stand (on top of the arch): 7 x 8 page, red header DEC / JAN,
              number 31 / 1; origin at the bottom middle.  cal_page: the DEC 31 page alone (origin at its top edge:
              rot x flips it up and over).
  cake        (ACTOR prop, cake giant's Torso, giant-local units) three-tier party cake, frosting drips, sprinkles,
              sparkler number candles "12" "31" on top; origin = the torso centre (it sits in front of the belly).
  hat_wig     (ACTOR prop, cake giant's Head) shiny gold party hat + pompom over a rainbow curly party wig.
  hat_free    the same hat + wig alone (falls off in the reveal), origin at the hat's base centre, giant-local size.
  broom       (ACTOR prop, RightArm) a big straw broom, origin at the grip, handle along y.
  blanket_heap the fallen gray blanket (world size for a scale-7 giant), origin on the ground.
  ballot_box  the ice-dress lady's two-slot ballot box on a little table, a 3D cake icon over one slot and a broom
              icon over the other (no text).
  trumpet     a gold trumpet (dropped), lying on its side.
  cat_hat     a tiny party hat for the mascot cat (put it at the cat's head, ~ +1.55 y).
  snack_table party snacks left over: a table with bowls of chips, popcorn, cupcakes, a sagging balloon.
  bday_cake   a small birthday cake with unlit candles.  beach_ball: a striped beach ball.
Cast (assets/giants/<id>.glb + cast.json; castlib_v2 on the R6 rig):
  grandpa_puff (Grandpa in Kai's black puffer with orange stripes: the Frost Man jacket), cake_giant (party tux, no
  hair under the hat), old_year (the same tux: bald, white tufts, wrinkles, droopy white brows, a white moustache),
  blanket_giant (a giant baby wrapped in an old gray blanket, the hood pulled over the face, duck socks peeking out),
  baby_new (a giant baby in a diaper, a sash reading NEW, the same duck socks), ice_lady (fan-art look-alike: a
  platinum braid and an icy dress with a sheer cape), gi_guy (fan-art look-alike: spiky black hair, an orange
  martial-arts outfit with a blue belt and wristbands).
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402,F401
import r6  # noqa: E402
from r6 import empty, mat, torus  # noqa: E402
import build_p1v4 as bp  # noqa: E402
import build_sbx as bs  # noqa: E402
import build_lightest as bl  # noqa: E402  (text, sphere helpers)
import build_frost as bf  # noqa: E402  (Grandpa + Kai's puffer garments, the cat)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "giants")
T, B, C = bp.T, bp.B, bp.C
text = bl.text
sphere = bf.sphere
FONT_REG = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("gi_" + name, col, rough, metal, emit, es)


STONE = lambda: M("stonebase", "#8a8f9c", 0.9)  # noqa: E731
STONE2 = lambda: M("stonebase_d", "#6c7180", 0.9)  # noqa: E731
SNOW = lambda: M("snow", "#f4f8ff", 0.85, emit="#cfe4ff", es=0.04)  # noqa: E731
IRON = lambda: M("iron", "#2a2c34", 0.45, 0.7)  # noqa: E731
GOLD = lambda: M("gold", "#efbb3f", 0.3, 0.9)  # noqa: E731
WOOD = lambda: M("wood", "#7a4f2c", 0.75)  # noqa: E731
INK = lambda: M("ink", "#1b1c22", 0.6)  # noqa: E731
BULB = lambda: M("bulb_warm", "#ffe2a8", 0.4, emit="#ffbf62", es=3.0)  # noqa: E731


# ------------------------------------------------------------------ the gate
def gate(root, arch=True):
    st, st2, sn = STONE(), STONE2(), SNOW()
    # the wall (with the gateway gap) + crenels + snow caps
    for sx in (-1, 1):
        x0, x1 = 13 * sx, 70 * sx
        cx, w = (x0 + x1) / 2, abs(x1 - x0)
        B(f"Wall{sx}", (w, 8.0, 4.0), (cx, 4.0, 0), st, root, bevel=0.1)
        B(f"WallBase{sx}", (w, 1.2, 4.6), (cx, 0.6, 0), st2, root, bevel=0.1)
        B(f"WallSnow{sx}", (w, 0.35, 4.3), (cx, 8.15, 0), sn, root, bevel=0.15)
        n = int(w // 4)
        for k in range(n):
            x = min(x0, x1) + 2 + k * 4
            B(f"Crenel{sx}_{k}", (2.0, 1.6, 4.0), (x, 8.8, 0), st, root, bevel=0.1)
            B(f"CrenelSnow{sx}_{k}", (2.1, 0.3, 4.1), (x, 9.7, 0), sn, root, bevel=0.12)
        for k in range(int(w // 6)):       # stone courses (darker blocks) on the town face
            x = min(x0, x1) + 3 + k * 6 + (k % 2) * 1.5
            B(f"Course{sx}_{k}", (2.6, 1.1, 0.12), (x, 2.2 + (k % 3) * 2.2, 2.02), st2, root, bevel=0.03)
        # the towers either side of the gateway
        tx = 10.0 * sx
        B(f"Tower{sx}", (6.0, 15.0, 6.0), (tx, 7.5, 0), st, root, bevel=0.12)
        B(f"TowerTop{sx}", (7.0, 1.0, 7.0), (tx, 15.4, 0), st2, root, bevel=0.1)
        for cx2 in (-2.4, 0.0, 2.4):
            for cz in (-2.4, 2.4):
                B(f"TCren{sx}_{cx2}_{cz}", (1.4, 1.4, 1.4), (tx + cx2, 16.6, cz), st, root, bevel=0.08)
        B(f"TowerSnow{sx}", (6.6, 0.3, 6.6), (tx, 16.05, 0), sn, root, bevel=0.12)
        for fz in (3.05, -3.05):            # lanterns on both faces of each tower (town side + outside)
            B(f"LanternBox{sx}{fz}", (1.1, 1.6, 0.9), (tx, 9.0, fz + (0.5 if fz > 0 else -0.5)), IRON(), root, bevel=0.05)
            B(f"LanternGlow{sx}{fz}", (0.8, 1.2, 0.95), (tx, 9.0, fz + (0.5 if fz > 0 else -0.5)), BULB(), root, bevel=0.04)
        for k in range(3):                  # tower stone courses
            B(f"TCourse{sx}_{k}", (2.2, 1.0, 0.12), (tx + (-1.2 if k % 2 else 1.2), 2.5 + k * 3.8, 3.02), st2, root, bevel=0.03)
    # slim posts carry the high arch beam above the tower tops (the giants' faces show under it)
    for sx in (-1, 1) if arch else ():
        B(f"ArchPost{sx}", (1.2, 3.4, 3.6), (sx * 7.6, 17.3, 0), st, root, bevel=0.08)
    # the arch beam over the gateway (the banner hangs on its town face, the calendar stands on top)
    if arch:
        B("ArchBeam", (14.0, 3.4, 5.0), (0, 20.3, 0), st, root, bevel=0.12)
        B("ArchSnow", (14.4, 0.35, 5.2), (0, 22.15, 0), sn, root, bevel=0.15)
    for k in range(7 if arch else 0):                      # voussoir blocks under the beam
        B(f"Vous{k}", (1.9, 0.6, 5.1), (-6 + k * 2, 18.45, 0), st2, root, bevel=0.06)

    # string lights draped along the wall top on the town side
    for sx in (-1, 1):
        for k in range(24):
            x = sx * (14 + k * 2.3)
            y = 7.2 - 0.55 * math.sin((k % 4) / 4 * math.pi)
            cols = ["#ff4a6a", "#ffd34d", "#4ad0ff", "#7aff7a"]
            c = cols[k % 4]
            sphere(f"Bulb{sx}_{k}", 0.22, T(x, y, 2.3), M("bulb_" + c[1:], c, 0.3, emit=c, es=2.5), root, segs=8)


def gate_open(root):
    """The gate without the arch beam (hook/loop low camera only: the beam would read as a ceiling)."""
    gate(root, arch=False)


def gate_leaf(root):
    ir = IRON()
    B("LeafFrameT", (7.0, 0.5, 0.5), (3.5, 7.2, 0), ir, root, bevel=0.06)
    B("LeafFrameB", (7.0, 0.5, 0.5), (3.5, 0.35, 0), ir, root, bevel=0.06)
    B("LeafFrameM", (7.0, 0.4, 0.4), (3.5, 4.4, 0), ir, root, bevel=0.05)
    B("LeafHinge", (0.6, 7.5, 0.6), (0.3, 3.75, 0), ir, root, bevel=0.06)
    B("LeafEdge", (0.5, 7.5, 0.5), (6.75, 3.75, 0), ir, root, bevel=0.06)
    for k in range(6):
        x = 1.2 + k * 0.95
        B(f"Bar{k}", (0.22, 7.0, 0.22), (x, 3.75, 0), ir, root, bevel=0.04)
        C(f"Spike{k}", 0.2, 0.7, (x, 7.8, 0), GOLD(), root, segs=8, bevel=0.0, r2=0.02)
    for k in range(3):                      # gold scroll rings in the middle band
        torus(f"Scroll{k}", 0.55, 0.08, T(1.6 + k * 2.0, 5.8, 0), GOLD(), root, rot=(90, 0, 0), segs=(18, 6))
    B("LatchPlate", (0.9, 1.4, 0.3), (6.4, 3.2, 0.32), GOLD(), root, bevel=0.06)
    B("LatchBar", (1.6, 0.25, 0.25), (6.9, 3.2, 0.5), M("steel", "#b8bcc6", 0.3, 0.9), root, bevel=0.04)


def banner(root):
    red, rim = M("banner_cloth_red", "#c8243a", 0.85), M("gold_trim", "#f0c24a", 0.5, 0.6)
    B("BannerCloth", (15.0, 4.6, 0.12), (0, 0, 0), red, root, bevel=0.03)
    for y in (2.2, -2.2):
        B(f"BannerRim{y}", (15.2, 0.22, 0.16), (0, y, 0.02), rim, root, bevel=0.02)
    for x in (-7.5, 7.5):
        B(f"BannerRimS{x}", (0.22, 4.6, 0.16), (x, 0, 0.02), rim, root, bevel=0.02)
    for k in range(9):                      # little gold tassels hanging off the bottom
        C(f"Tassel{k}", 0.08, 0.5, (-6.8 + k * 1.7, -2.6, 0), rim, root, segs=6, bevel=0.0)
    white, gold = M("banner_ink_w", "#fff6e0", 0.6), M("banner_ink_y", "#ffd34d", 0.5)
    text(root, "WELCOME NEW YEAR!", 1.45, (0, 0.65, 0.08), white, extrude=0.03)
    text(root, "(THE REAL ONE THIS TIME)", 0.78, (0, -0.65, 0.08), gold, extrude=0.03)
    text(root, "Gate closes at 12:00. No cake refunds.", 0.36, (0, -1.72, 0.08), white, extrude=0.015)


def calendar(root, month, day, page_only=False):
    wood, paper = WOOD(), M("calpaper", "#fbf7ee", 0.8, emit="#fff4dc", es=0.25)
    red = M("calred", "#d8263a", 0.6, emit="#a8141f", es=0.15)
    if not page_only:
        B("CalBack", (7.6, 9.2, 0.5), (0, 5.4, -0.3), wood, root, bevel=0.1)
        for sx in (-1, 1):
            B(f"CalLeg{sx}", (0.6, 2.0, 0.6), (sx * 2.8, 1.0, -0.3), wood, root, bevel=0.06)
        for k in range(5):
            torus(f"CalRing{k}", 0.25, 0.06, T(-2.4 + k * 1.2, 9.6, 0.05), M("steel", "#b8bcc6", 0.3, 0.9), root, rot=(0, 0, 0), segs=(12, 5))
        y0 = 1.4
    else:
        y0 = -8.0                         # page_only: origin at the top edge (rot x flips it up and over)
    B("CalPage", (7.0, 8.0, 0.1), (0, y0 + 4.0, 0), paper, root, bevel=0.02)
    B("CalHead", (7.0, 2.2, 0.12), (0, y0 + 6.9, 0.02), red, root, bevel=0.02)
    text(root, month, 1.45, (0, y0 + 6.35, 0.1), M("calink_w", "#ffffff", 0.6), extrude=0.03)
    text(root, day, 4.2, (0, y0 + 1.0, 0.07), M("calink", "#1b1c22", 0.6), extrude=0.04)


def cal_dec31(root):
    calendar(root, "DEC", "31")


def cal_jan1(root):
    calendar(root, "JAN", "1")


def cal_page(root):
    """Built already turned to face the town (-x), so the prop's rot z (world) flips it about its top edge."""
    import mathutils
    calendar(root, "DEC", "31", page_only=True)
    R = mathutils.Matrix.Rotation(math.radians(-90), 4, "Z")
    for o in list(root.children_recursive):
        if o.parent is root:
            o.matrix_world = R @ o.matrix_world


# ------------------------------------------------------------------ the cake giant's props (giant-local units)
def cake(root):
    """Three tiers in front of the belly: bottom 3.6 x 0.72 x 1.5, middle 2.7 x 0.58, top 1.8 x 0.48 (top y -0.17 = chest);
    number candles 12 31 (tips at y ~1.0)."""
    z0 = 1.3                                        # cake centre, in front of the torso (front face z 0.5)
    y0 = -1.95                                      # bottom of the cake (the hands hold the middle tier)
    tiers = [(3.6, 0.72, 1.5, "#f7b8d0"), (2.7, 0.58, 1.2, "#bfe8ff"), (1.8, 0.48, 0.9, "#fff2b0")]
    y = y0
    B("CakePlate", (3.9, 0.12, 1.8), (0, y0 - 0.06, z0), M("cakeplate_gold", "#f0c24a", 0.3, 0.8), root, bevel=0.04)
    for i, (w, h, d, col) in enumerate(tiers):
        B(f"Tier{i}", (w, h, d), (0, y + h / 2, z0), M(f"cake{i}", col, 0.55), root, bevel=0.12)
        B(f"Icing{i}", (w + 0.06, 0.14, d + 0.06), (0, y + h - 0.02, z0), M("icing", "#ffffff", 0.45), root, bevel=0.06)
        n = int(w / 0.35)
        for k in range(n):                          # frosting drips down the front
            x = -w / 2 + 0.2 + k * (w - 0.4) / max(1, n - 1)
            B(f"Drip{i}_{k}", (0.16, 0.18 + 0.12 * ((k * 7) % 3), 0.06), (x, y + h - 0.14 - 0.06 * ((k * 7) % 3), z0 + d / 2 + 0.02),
              M("icing", "#ffffff", 0.45), root, bevel=0.03)
        for k in range(int(w * 3)):                 # sprinkles
            cs = ["#ff4a6a", "#4ad0ff", "#7aff7a", "#ffd34d", "#d48aff"]
            x = -w / 2 + 0.15 + ((k * 0.37) % 1.0) * (w - 0.3)
            yy = y + 0.15 + ((k * 0.61) % 1.0) * (h - 0.35)
            B(f"Spr{i}_{k}", (0.1, 0.04, 0.03), (x, yy, z0 + d / 2 + 0.01), M("spr_" + cs[k % 5][1:], cs[k % 5], 0.4), root, bevel=0.0,
              rot=(0, 0, (k * 47) % 180))
        y += h
    # number candles "12" "31" on the top tier, facing front, each with a sparkler wire + a glowing tip
    top = y + 0.0
    for nm, digit, x, col in (("c1", "1", -0.62, "#4ad0ff"), ("c2", "2", -0.3, "#ff6a9a"), ("c3", "3", 0.3, "#7aff7a"), ("c4", "1", 0.62, "#ffd34d")):
        text(root, digit, 0.62, (x, top + 0.03, z0 + 0.15), M("candle_" + col[1:], col, 0.4, emit=col, es=0.25), extrude=0.06, name="Candle" + nm)
        C(f"Wire{nm}", 0.012, 0.32, (x, top + 0.8, z0 + 0.15), M("steel", "#b8bcc6", 0.3, 0.9), root, segs=6, bevel=0.0)
        sphere(f"Spark{nm}", 0.07, T(x, top + 0.98, z0 + 0.15), M("sparkglow", "#fff2c0", 0.3, emit="#ffd060", es=6.0), root, segs=8)


def hat_geo(root, y0=0.0):
    gold = M("hat_r_gold", "#f2c23a", 0.2, 0.85)
    pink = M("hat_r_pink", "#ff4a9a", 0.3, 0.4)
    C("HatCone", 0.55, 1.35, (0, y0 + 0.675, 0), gold, root, segs=24, bevel=0.0, r2=0.04)
    for k in range(3):                                  # pink rings round the cone
        r = 0.55 - (0.51 * (0.2 + k * 0.27))
        torus(f"HatRing{k}", r + 0.01, 0.035, T(0, y0 + 0.27 + k * 0.365, 0), pink, root, rot=(0, 0, 0), segs=(24, 6))
    sphere("HatPom", 0.18, T(0, y0 + 1.42, 0), M("hat_r_pom", "#ff4a9a", 0.8), root, segs=12)
    torus("HatRim", 0.56, 0.06, T(0, y0 + 0.02, 0), pink, root, segs=(28, 6))


def wig_geo(root, y0=0.0):
    cols = ["#ff4a6a", "#ffd34d", "#4ad0ff", "#7aff7a", "#d48aff", "#ff9a3a"]
    k = 0
    for ang in range(0, 360, 30):                       # curly puffs all round under the hat
        a = math.radians(ang)
        x, z = 0.62 * math.sin(a), 0.62 * math.cos(a)
        dy = -0.18 if z > 0.3 else -0.38               # the fringe sits higher at the front (the face shows)
        c = cols[k % len(cols)]
        sphere(f"Curl{ang}", 0.22, T(x, y0 + dy, z), M("hair_curl_" + c[1:], c, 0.85), root, segs=10)
        k += 1
    for ang in range(15, 360, 30):
        a = math.radians(ang)
        x, z = 0.5 * math.sin(a), 0.5 * math.cos(a)
        c = cols[k % len(cols)]
        sphere(f"CurlB{ang}", 0.2, T(x, y0 - 0.02, z), M("hair_curl_" + c[1:], c, 0.85), root, segs=10)
        k += 1


def hat_wig(root):
    """On the giant's Head node (head centre y 0.62, top y 1.23): the wig ring round the crown, the hat on top."""
    wig_geo(root, 1.12)
    hat_geo(root, 1.12)


def hat_free(root):
    wig_geo(root, 0.0)
    hat_geo(root, 0.0)


def broom(root):
    """Origin at the grip; the handle runs up 1.4 and down 2.2 to a fat straw head (giant-local units)."""
    C("BroomHandle", 0.09, 3.8, (0, -0.4, 0), WOOD(), root, segs=10, bevel=0.0)
    C("BroomBind", 0.2, 0.25, (0, -2.25, 0), M("broom_band_red", "#c8243a", 0.7), root, segs=12, bevel=0.0)
    C("BroomStraw", 0.22, 1.1, (0, -2.9, 0), M("broom_straw", "#e0b860", 0.95), root, segs=14, bevel=0.0, r2=0.55)
    for k in range(10):
        a = math.radians(k * 36)
        B(f"Straw{k}", (0.05, 0.4, 0.05), (0.45 * math.sin(a), -3.5, 0.45 * math.cos(a)), M("broom_straw_d", "#c89a44", 0.95), root, bevel=0.0)


def blanket_heap(root):
    g, g2 = M("blanket_gray", "#8a8d96", 0.95), M("blanket_gray_d", "#6c6f78", 0.95)
    r6.sculpt("Heap", [("ball", (16.0, 7.0, 3.2), (0, 0, 1.4), None), ("ball", (9.0, 6.0, 4.2), (-2.5, 1.0, 2.2), None),
                       ("ball", (6.0, 5.0, 3.0), (4.5, -1.6, 2.0), None), ("ball", (5.0, 4.0, 2.4), (-6.0, -2.4, 1.2), None)],
              g, root, voxel=0.25, smooth=8, decimate=0.5)
    for k in range(4):                                  # darker patches (old, patched)
        B(f"Patch{k}", (1.8, 0.1, 1.6), (-4 + k * 2.8, 3.3 + (k % 2) * 0.6, -0.5 + k), g2, root, bevel=0.05, rot=(0, k * 30, 0))


# ------------------------------------------------------------------ small props (world size)
def ballot_box(root):
    wood, top = WOOD(), M("ballot_white", "#f4f2ec", 0.6)
    B("TableTop", (3.2, 0.2, 2.0), (0, 2.6, 0), wood, root, bevel=0.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"TLeg{sx}{sz}", (0.2, 2.5, 0.2), (sx * 1.4, 1.25, sz * 0.8), wood, root, bevel=0.03)
    B("Box", (2.6, 1.6, 1.5), (0, 3.5, 0), top, root, bevel=0.08)
    B("BoxLid", (2.7, 0.14, 1.6), (0, 4.35, 0), M("ballot_blue", "#3f6fd8", 0.5), root, bevel=0.04)
    for sx in (-1, 1):
        B(f"Slot{sx}", (0.8, 0.06, 0.16), (sx * 0.65, 4.43, 0), INK(), root, bevel=0.0)
    # 3D icons on the front: a little cake (left) and a little broom (right)
    B("IconCake0", (0.6, 0.25, 0.08), (-0.65, 3.3, 0.78), M("cake0", "#f7b8d0", 0.55), root, bevel=0.04)
    B("IconCake1", (0.42, 0.2, 0.08), (-0.65, 3.52, 0.78), M("cake1", "#bfe8ff", 0.55), root, bevel=0.04)
    C("IconCandle", 0.03, 0.18, (-0.65, 3.71, 0.78), M("candle_ffd34d", "#ffd34d", 0.4), root, segs=6, bevel=0.0)
    sphere("IconFlame", 0.05, T(-0.65, 3.83, 0.78), M("sparkglow", "#fff2c0", 0.3, emit="#ffd060", es=6.0), root, segs=6)
    B("IconBroomH", (0.06, 0.7, 0.06), (0.65, 3.55, 0.78), WOOD(), root, bevel=0.0, rot=(0, 0, -20))
    C("IconBroomS", 0.06, 0.28, (0.53, 3.14, 0.78), M("broom_straw", "#e0b860", 0.95), root, segs=8, bevel=0.0, r2=0.17)
    B("Divider", (0.05, 1.2, 0.05), (0, 3.5, 0.78), INK(), root, bevel=0.0)


def trumpet(root):
    g = GOLD()
    C("TrBell", 0.32, 0.6, (0, 0.32, 0.0), g, root, segs=16, bevel=0.0, r2=0.06).rotation_euler = (0, math.radians(90), 0)
    C("TrTube", 0.06, 1.2, (-0.85, 0.32, 0.0), g, root, segs=8, bevel=0.0).rotation_euler = (0, math.radians(90), 0)
    for k in range(3):
        C(f"TrValve{k}", 0.07, 0.3, (-0.85 + k * 0.18, 0.5, 0), g, root, segs=8, bevel=0.0)
    torus("TrLoop", 0.18, 0.05, T(-0.9, 0.32, 0.12), g, root, rot=(90, 0, 0), segs=(14, 5))


def cat_hat(root):
    hat_geo(root, 0.0)
    for o in list(root.children):
        o.scale = (0.32, 0.32, 0.32)
        o.location = (o.location[0] * 0.32, o.location[1] * 0.32, o.location[2] * 0.32)


def snack_table(root):
    wood, cloth = WOOD(), M("tablecloth", "#e8e2f6", 0.9)
    B("STop", (6.0, 0.24, 3.0), (0, 2.6, 0), wood, root, bevel=0.06)
    B("SCloth", (6.2, 0.06, 3.2), (0, 2.75, 0), cloth, root, bevel=0.03)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"SLeg{sx}{sz}", (0.25, 2.5, 0.25), (sx * 2.7, 1.25, sz * 1.25), wood, root, bevel=0.04)
    bowl = M("bowl_plate", "#5fb8e8", 0.4)
    for i, (x, z, col) in enumerate(((-1.9, -0.4, "#f2c94a"), (0.0, 0.3, "#fff6dc"), (1.9, -0.4, "#e8963a"))):
        C(f"Bowl{i}", 0.75, 0.45, (x, 3.0, z), bowl, root, segs=20, bevel=0.0, r2=0.5)
        for k in range(9):                              # chips / popcorn heaped in the bowl
            a = k * 2.4
            sphere(f"Snack{i}_{k}", 0.2, T(x + 0.38 * math.sin(a) * (k % 3) / 2, 3.28 + 0.1 * (k % 2), z + 0.38 * math.cos(a) * (k % 3) / 2),
                   M("snack_" + col[1:], col, 0.8), root, scale=(1.2, 0.5, 1.0), segs=6)
    for k in range(3):                                  # stale cupcakes
        x = -0.9 + k * 0.9
        C(f"Cup{k}", 0.2, 0.25, (x, 2.92, 1.0), M("cup_blue", "#6fb8ff", 0.6), root, segs=10, bevel=0.0, r2=0.25)
        sphere(f"Frost{k}", 0.24, T(x, 3.1, 1.0), M("icing", "#ffffff", 0.45), root, scale=(1, 0.7, 1), segs=10)
    C("BalloonString", 0.015, 2.2, (2.6, 3.8, 1.0), INK(), root, segs=4, bevel=0.0)
    sphere("Balloon", 0.55, T(2.75, 4.8, 1.0), M("balloon_pink", "#ff6a9a", 0.3), root, scale=(0.9, 0.7, 0.9), segs=14)


def bday_cake(root):
    B("BPlate", (1.8, 0.08, 1.8), (0, 0.04, 0), M("cakeplate_gold", "#f0c24a", 0.3, 0.8), root, bevel=0.03)
    C("BCake", 0.75, 0.7, (0, 0.43, 0), M("cake0", "#f7b8d0", 0.55), root, segs=24, bevel=0.0)
    C("BIcing", 0.78, 0.1, (0, 0.8, 0), M("icing", "#ffffff", 0.45), root, segs=24, bevel=0.0)
    for k in range(6):
        a = math.radians(k * 60)
        C(f"BCandle{k}", 0.04, 0.32, (0.45 * math.sin(a), 1.0, 0.45 * math.cos(a)), M("candle_" + "4ad0ff", "#4ad0ff", 0.4), root, segs=6, bevel=0.0)


def beach_ball(root):
    cols = ["#ff4a6a", "#ffffff", "#4ad0ff", "#ffd34d", "#ffffff", "#7aff7a"]
    for k in range(6):
        o = sphere(f"BB{k}", 0.8, T(0, 0.8, 0), M("ball_" + cols[k][1:], cols[k], 0.35), root, scale=(1, 1, 1), segs=16)
        bpy.context.view_layer.objects.active = o
    # stripes as thin wedges are overkill: six slightly rotated squashed spheres read as a striped ball
    for k, o in enumerate([c for c in root.children if c.name.startswith("BB")]):
        o.scale = (1.0 - 0.02 * k, 1.0 - 0.02 * k, 0.35 + 0.13 * k) if k else (1, 1, 1)
        o.rotation_euler = (0, 0, math.radians(k * 30))


PROPS = {"gate": gate, "gate_open": gate_open, "gate_leaf": gate_leaf, "banner": banner, "cal_dec31": cal_dec31, "cal_jan1": cal_jan1, "cal_page": cal_page,
         "cake": cake, "hat_wig": hat_wig, "hat_free": hat_free, "broom": broom, "blanket_heap": blanket_heap, "ballot_box": ballot_box,
         "trumpet": trumpet, "cat_hat": cat_hat, "snack_table": snack_table, "bday_cake": bday_cake, "beach_ball": beach_ball}


# ------------------------------------------------------------------ cast
def register_garments():
    cl = bf.register_garments()
    import castlib
    from castlib import fixed
    from r6 import box as rb, sculpt
    HZ = castlib.HZ

    def g_blanket(P, a):
        """An old gray blanket wrapped round the whole body: soft vertical folds, a darker stitched border, mended patches,
        and a draped, scalloped hem that stops above the ankles so the duck socks peek out underneath."""
        c, d = fixed("blanket_gray", a.get("color", "#8a8d96"), 0.95), fixed("blanket_gray_d", "#62656e", 0.95)
        pt = fixed("blanket_patch", "#7a7464", 0.95)
        t = P["torso"]
        folds = [("ball", (0.24, 0.3, 1.7), (x, -0.74, 2.9 + dz), None) for x, dz in ((-0.85, 0.1), (-0.3, -0.1), (0.3, 0.05), (0.85, -0.05))]
        sculpt("BlanketBody", [("box", (2.5, 1.5, 2.3), (0, 0.02, 3.0), None), ("ball", (2.8, 1.75, 0.95), (0, 0.0, 3.85), None),
                               ("ball", (2.6, 1.0, 1.6), (0, 0.55, 3.2), None)] + folds, c, t, voxel=0.05, smooth=6, decimate=0.5)
        rb("BlanketBorderT", (2.7, 0.12, 0.2), (0, -0.82, 2.05), d, t, bevel=0.05)
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            arm = P[side + "Arm"]
            sculpt(f"{side}BlanketSleeve", [("box", (1.3, 1.3, 1.5), (x, 0, 3.05), None), ("ball", (1.45, 1.45, 0.7), (x, 0.0, 2.45), None)],
                   c, arm, voxel=0.05, smooth=6, decimate=0.5)
            rb(f"{side}SleeveCuff", (1.5, 1.5, 0.16), (x, 0.0, 2.18), d, arm, bevel=0.06)
            leg = P[side + "Leg"]
            lx = x / 3
            hem = [("box", (1.34, 1.42, 1.2), (lx, 0.02, 1.45), None)]
            for hx, hy, dz in ((-0.45, -0.66, 0.0), (0.0, -0.7, -0.12), (0.45, -0.66, 0.02), (0.64, 0.0, -0.08), (-0.64, 0.0, 0.0),
                               (0.45, 0.66, -0.05), (-0.45, 0.66, 0.02)):
                hem.append(("ball", (0.62, 0.42, 0.5), (lx + hx, hy, 0.86 + dz), None))
            sculpt(f"{side}BlanketSkirt", hem, c, leg, voxel=0.05, smooth=6, decimate=0.5)
            rb(f"{side}HemBorder", (1.46, 1.54, 0.14), (lx, 0.02, 1.02), d, leg, bevel=0.05)
        for k, (x, z) in enumerate(((0.55, 3.3), (-0.6, 2.45))):
            rb(f"BlanketPatch{k}", (0.6, 0.05, 0.5), (x, -0.8, z), pt, t, bevel=0.04)
        rb("BlanketPatch2", (0.5, 0.05, 0.42), (0.2, -0.76, 1.6), pt, P["LeftLeg"], bevel=0.04)

    def a_blanket_hood(P, a):
        """The old blanket pulled up over the head like a hood: soft folds over the crown, a thick rolled edge round a dark
        face opening with two small glowing eyes, and the cloth draping down over the shoulders and back."""
        h = P["head"]
        c = fixed("blanket_gray", "#8a8d96", 0.95)
        d = fixed("blanket_gray_d", "#62656e", 0.95)
        dark = fixed("hood_dark", "#15151b", 0.95)
        folds = [("ball", (0.22, 1.5, 0.3), (x, 0.0, HZ + 1.1 - abs(x) * 0.25), None) for x in (-0.55, 0.0, 0.55)]
        sculpt("BHood", [("ball", (2.15, 2.15, 2.15), (0, 0.12, HZ + 0.08), None), ("ball", (1.7, 1.2, 0.9), (0, -0.35, HZ + 0.92), None),
                         ("ball", (2.9, 2.2, 1.2), (0, 0.2, HZ - 0.8), None), ("ball", (2.2, 1.0, 1.9), (0, 0.85, HZ - 0.6), None)] + folds,
               c, h, voxel=0.04, smooth=10, decimate=0.5)
        ring = []
        for k in range(14):
            ang = 2 * math.pi * k / 14
            ring.append(("ball", (0.34, 0.36, 0.34), (0.66 * math.cos(ang), -1.0, HZ - 0.1 + 0.68 * math.sin(ang)), None))
        sculpt("BHoodEdge", ring, d, h, voxel=0.03, smooth=6, decimate=0.6)
        sculpt("BHoodHollow", [("ball", (1.12, 0.5, 1.16), (0, -0.97, HZ - 0.1), None)], dark, h, voxel=0.03, smooth=6, decimate=0.6)
        eye = M("hood_eye_glow", "#fff1b8", 0.4, emit="#ffe48a", es=4.0)
        for sx in (-1, 1):
            sculpt(f"BHoodEye{sx}", [("ball", (0.2, 0.08, 0.13), (sx * 0.24, -1.16, HZ + 0.02), None)], eye, h, voxel=0.015, smooth=4, decimate=0.8)

    def g_duck_socks(P, a):
        """Pale blue socks with a little yellow duck on the outside of each ankle (orange beak)."""
        s = fixed("sock_blue", "#a8dcff", 0.85)
        y, o = fixed("duck_yellow", "#ffd23a", 0.6), fixed("duck_beak", "#ff8a1e", 0.6)
        for side, x in (("Left", 0.5), ("Right", -0.5)):
            leg = P[side + "Leg"]
            sx = 1 if x > 0 else -1
            rb(f"{side}DSock", (1.16, 1.34, 0.62), (x, -0.08, 0.33), s, leg, bevel=0.2)
            for k, (dx, dz) in enumerate(((0.0, 0.0), (0.0, 0.0))):
                if k:
                    continue
                rb(f"{side}DuckBody", (0.05, 0.42, 0.26), (x + sx * 0.6, -0.15, 0.36), y, leg, bevel=0.08)
                rb(f"{side}DuckHead", (0.05, 0.2, 0.2), (x + sx * 0.6, -0.36, 0.55), y, leg, bevel=0.06)
                rb(f"{side}DuckBeak", (0.05, 0.12, 0.07), (x + sx * 0.6, -0.5, 0.53), o, leg, bevel=0.02)
            rb(f"{side}DuckF", (0.42, 0.05, 0.26), (x, -0.76, 0.36), y, leg, bevel=0.08)       # one on the front too
            rb(f"{side}DuckFH", (0.2, 0.05, 0.2), (x - sx * 0.12, -0.76, 0.56), y, leg, bevel=0.06)
            rb(f"{side}DuckFB", (0.12, 0.05, 0.07), (x - sx * 0.26, -0.77, 0.54), o, leg, bevel=0.02)

    def g_diaper(P, a):
        w = fixed("diaper_white", "#f8f8f6", 0.8)
        for side, x in (("Left", 0.5), ("Right", -0.5)):
            rb(f"{side}Diaper", (1.22, 1.22, 0.75), (x, 0, 1.68), w, P[side + "Leg"], bevel=0.3)
        rb("DiaperBand", (2.18, 1.18, 0.4), (0, 0, 2.12), w, P["torso"], bevel=0.18)
        for sx in (-1, 1):
            rb(f"DiaperTab{sx}", (0.3, 0.06, 0.24), (sx * 0.7, -0.6, 2.15), fixed("diaper_tab", "#7ac8ff", 0.6), P["torso"], bevel=0.04)

    def g_sash_new(P, a):
        """A satin sash over the right shoulder with NEW in real-font letters."""
        c = fixed("sash_satin", "#2f6fe0", 0.35)
        t = P["torso"]
        rb("SashNew", (0.6, 1.1, 2.7), (0, 0, 3.0), c, t, bevel=0.05, rot=(0, -38, 0))
        cu = bpy.data.curves.new("TX_NEW", "FONT")
        cu.body = "NEW"
        if os.path.exists(bl.FONT):
            cu.font = bpy.data.fonts.load(bl.FONT)
        cu.size = 0.42
        cu.extrude = 0.02
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        ob = bpy.data.objects.new("SashText", cu)
        bpy.context.scene.collection.objects.link(ob)
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.convert(target="MESH")
        ob = bpy.context.view_layer.objects.active
        ob.data.materials.clear()
        ob.data.materials.append(fixed("sash_ink", "#ffe27a", 0.4, 0.3))
        ob.rotation_euler = (math.radians(90), math.radians(-38), 0)
        ob.location = (0.0, -0.6, 3.0)
        r6._parent_keep(ob, t) if hasattr(r6, "_parent_keep") else setattr(ob, "parent", t)

    def a_wrinkles(P, a):
        """Old: forehead lines, crow's feet, droopy white brows (geometry over the face decal)."""
        h = P["head"]
        ln = fixed("wrinkle", "#9a6a4e", 0.8)
        for k in range(3):
            rb(f"Wrinkle{k}", (0.62 - k * 0.1, 0.04, 0.035), (0, -0.635, HZ + 0.5 - k * 0.09), ln, h, bevel=0.01)
        for sx in (-1, 1):
            for k in range(2):
                rb(f"Crow{sx}{k}", (0.12, 0.04, 0.03), (sx * 0.5, -0.6, HZ + 0.12 - k * 0.07), ln, h, bevel=0.01, rot=(0, sx * (20 - 40 * k), 0))
            rb(f"OldBrow{sx}", (0.36, 0.1, 0.12), (sx * 0.25, -0.64, HZ + 0.33), fixed("brow_white", "#f2f2f2", 0.9), h, bevel=0.04,
               rot=(0, sx * -18, 0))
            rb(f"Bag{sx}", (0.22, 0.04, 0.03), (sx * 0.24, -0.635, HZ - 0.02), ln, h, bevel=0.01)

    def g_tux(P, a):
        """The party tux: gold lapels + bow tie + sequin dots."""
        t = P["torso"]
        g = fixed("tux_gold", "#f2c23a", 0.3, 0.7)
        for sx in (-1, 1):
            rb(f"Lapel{sx}", (0.42, 0.06, 1.5), (sx * 0.38, -0.53, 3.3), g, t, bevel=0.03, rot=(0, sx * 14, 0))
        rb("BowL", (0.34, 0.1, 0.26), (0.2, -0.58, 3.86), fixed("bow_pink", "#ff4a9a", 0.4), t, bevel=0.06, rot=(0, 15, 0))
        rb("BowR", (0.34, 0.1, 0.26), (-0.2, -0.58, 3.86), fixed("bow_pink", "#ff4a9a", 0.4), t, bevel=0.06, rot=(0, -15, 0))
        rb("BowK", (0.12, 0.12, 0.14), (0, -0.6, 3.86), fixed("bow_pink", "#ff4a9a", 0.4), t, bevel=0.03)
        for k in range(10):
            x = -0.85 + (k % 5) * 0.42
            z = 2.4 + (k // 5) * 0.9 + (k % 2) * 0.2
            r6.sphere(f"Sequin{k}", 0.05, (x, -0.52, z), fixed("sequin", "#fff0a0", 0.2, 0.9, emit="#ffd060", es=0.6), t, segs=6)

    def g_gown(P, a):
        """Ice-princess dress: long flared skirt to the floor + a sparkly bodice + a sheer cape."""
        c = fixed("gown_ice", a.get("color", "#8fd3f5"), 0.4)
        sh = fixed("gown_sparkle", "#e8f8ff", 0.2, 0.3, emit="#bfeaff", es=0.5)
        t = P["torso"]
        for side, x in (("Left", 0.5), ("Right", -0.5)):
            leg = P[side + "Leg"]
            rb(f"{side}Skirt", (1.35, 1.6, 1.9), (x * 1.1, 0.05, 1.0), c, leg, bevel=0.2)
        for k in range(8):
            r6.sphere(f"GownFlake{k}", 0.05, ((k % 4) * 0.5 - 0.75, -0.55, 2.4 + (k // 4) * 0.8), sh, t, segs=6)
        cape = fixed("cape_sheer", "#cfeeff", 0.2, emit="#9fdcff", es=0.25)
        sculpt("IceCape", [("box", (2.2, 0.08, 3.4), (0, 0.72, 2.4), (8, 0, 0)), ("box", (2.6, 0.08, 1.2), (0, 0.95, 0.8), (14, 0, 0))], cape, t,
               voxel=0.04, smooth=8, decimate=0.5)

    cl.GARMENTS.update(blanket=g_blanket, duck_socks=g_duck_socks, diaper=g_diaper, sash_new=g_sash_new, tux=g_tux, gown=g_gown)
    cl.ACCESSORIES.update(blanket_hood=a_blanket_hood, wrinkles=a_wrinkles)
    return cl


GS = 6.0      # the giants' scale


def cast_specs():
    V1 = os.path.join(ROOT, "cast")
    gp = json.load(open(os.path.join(V1, "grandpa.json")))
    lulu = json.load(open(os.path.join(V1, "lulu.json")))
    tm = json.load(open(os.path.join(V1, "theo_mom.json")))
    fr = bf.cast_specs()
    out = {}

    def base(d, nid, name):
        s = copy.deepcopy({k: v for k, v in d.items() if k != "variants"})
        s["id"], s["name"] = nid, name
        return s

    s = base(fr["grandpa_frost"], "grandpa_puff", "Grandpa")
    s["build"]["garments"] = [g for g in s["build"]["garments"] if g["type"] != "flannel_rolled"] + [
        {"type": "puffer", "color": "#1c1d24", "collars": [["#f08a1e", 0.3]]}, {"type": "puff_stripes", "color": "#f08a1e"}]
    s["wear"] = dict(s["wear"], skin="#b98058", top={"style": "tee", "color": "#b8443a", "trim": "#9a3a30"})
    out[s["id"]] = s

    TUX = {"style": "tee", "color": "#4a2a7a", "trim": "#3a1f62", "cuff": "#f2c23a"}
    for nid, old in (("cake_giant", False), ("old_year", True)):
        s = base(gp, nid, "The Old Year" if old else "Cake Giant")
        s["build"]["scale"] = 1.0
        s["build"]["accessories"] = [{"type": "wrinkles"}] if old else []
        s["build"]["hair"] = {"style": "bald_sides"} if old else {"style": "bald"}
        s["build"]["garments"] = [{"type": "tux"}, {"type": "belt", "color": "#f2c23a", "buckle": "#fff0a0"}]
        s["wear"] = dict(s["wear"], skin="#e8b896", hair="#f2f2f2", top=TUX, pants={"style": "slacks", "color": "#3a1f62"},
                         shoes={"color": "#f2c23a", "sole": "#c98f2a", "toe": "#f2c23a", "stripe": "#c98f2a", "lace": "#c98f2a"},
                         face=dict(s["wear"]["face"], glasses=False, **({} if old else {"mustache": None})))
        if not old:
            s["wear"]["face"].pop("mustache", None)
        out[nid] = s

    for nid, wrapped in (("blanket_giant", True), ("baby_new", False)):
        s = base(lulu, nid, "Blanket Giant" if wrapped else "Baby New Year")
        s["build"]["scale"] = 1.0
        s["build"]["body"] = dict(s["build"]["body"], shoes="booties", bootie="#a8dcff")
        s["build"]["hair"] = {"style": "bald"} if wrapped else {"style": "topknot"}
        s["build"]["accessories"] = [{"type": "blanket_hood"}] if wrapped else []
        s["build"]["garments"] = ([{"type": "blanket"}] if wrapped else [{"type": "diaper"}, {"type": "sash_new"}]) + [{"type": "duck_socks"}]
        s["wear"] = dict(s["wear"], skin="#d9a07a", hair="#6a4428", hairTip=None,
                         top={"style": "tee", "color": "#8a8d96" if wrapped else "#d9a07a", "trim": "#8a8d96" if wrapped else "#d9a07a",
                              "cuff": "#8a8d96" if wrapped else "#d9a07a"},
                         pants={"style": "slacks", "color": "#8a8d96" if wrapped else "#f8f8f6"})
        out[nid] = s

    s = base(tm, "ice_lady", "Ice Dress Lady")
    s["build"]["hair"] = {"style": "braids"}
    s["build"]["garments"] = [{"type": "gown", "color": "#8fd3f5"}]
    s["wear"] = dict(s["wear"], skin="#f0c4a0", hair="#f4f1e6", hairTip="#dfe8f5", top={"style": "tee", "color": "#8fd3f5", "trim": "#bfeaff", "cuff": "#bfeaff"},
                     pants={"style": "slacks", "color": "#8fd3f5"}, shoes={"color": "#cfeeff", "sole": "#a8dcff", "toe": "#cfeeff", "stripe": "#a8dcff", "lace": "#a8dcff"},
                     face={"freckles": False, "lashes": True})
    out["ice_lady"] = s

    s = base(tm, "gi_guy", "Orange Gi Guy")
    s["build"]["hair"] = {"style": "spiky_hero"}
    s["build"]["body"] = dict(s["build"]["body"], shoes="boots")
    s["build"]["garments"] = [{"type": "belt", "color": "#2848a8", "buckle": "#2848a8"},
                              {"type": "collar", "color": "#2848a8", "tag": "gi", "h": 0.3, "z": 4.1}]
    s["wear"] = dict(s["wear"], skin="#f0c4a0", hair="#16171c", hairTip=None, top={"style": "tee", "color": "#f2762e", "trim": "#2848a8", "cuff": "#2848a8"},
                     pants={"style": "slacks", "color": "#f2762e"}, shoes={"color": "#2848a8", "sole": "#c8243a", "toe": "#2848a8", "stripe": "#c8243a", "lace": "#c8243a"},
                     face={"freckles": False, "lashes": False})
    out["gi_guy"] = s
    return out


def build_cast(only=None):
    cl = register_garments()
    specs = cast_specs()
    idx = {}
    for cid, s in specs.items():
        if only and cid not in only and "cast" not in only:
            continue
        p = os.path.join(OUT, f"{cid}.glb")
        cl.build(s, p)
        print(f"{cid:18s} {os.path.getsize(p) // 1024} KB")
    for cid, s in specs.items():
        idx[cid] = {"name": s.get("name", cid), "asset": f"giants/{cid}", "wear": s["wear"], "faces": s.get("faces", {}),
                    "scale": s["build"].get("scale", 1.0)}
    json.dump(idx, open(os.path.join(OUT, "cast.json"), "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for nm, fn in PROPS.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))
        print(f"{nm:18s} {os.path.getsize(os.path.join(OUT, nm + '.glb')) // 1024} KB")
    cast_ids = set(cast_specs())
    if not only or "cast" in only or cast_ids & set(only):
        build_cast(only)
