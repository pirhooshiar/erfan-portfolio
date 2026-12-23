"""Sets + story props for "The House Defends You" (Christmas Eve, Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_house.py                    # everything
    blender -b --factory-startup -P blender/build_house.py -- street props    # only some
    (or bpyenv/bin/python blender/build_house.py -- ...)

Built by REUSE (owner, Dec 22):
- living: Blokko's living room = the Gold Door / Part 1 bedroom box (build_p1v4.room shell: floorboards, wainscot,
  skirting, a back wall built round a window opening with frame, mullions and curtains) widened and re-dressed for
  Christmas with the diner's warm pendant-light palette: a stone fireplace with stockings and a garland, the tree
  (the Small Box giant-tree tiers at room size), a side window over the couch (open, so the couch can burp a
  Sneakling out of it), a floor lamp, the stairs up to the attic, presents, rug, pictures (no text).
- street: the hill street = the Small Box night town (snow, lamps with wreaths, strings of bulbs, snowbanks, pines,
  far town, Frost Peak) re-dressed as one street running DOWN a hill, lined with the Part 1 house (build_p1v4.house:
  gable roof, porch, shutters, fence, mailbox) in snow colours, Blokko's house at the top, the church at the bottom.
  Every street window is dark glass in the set; its lit panel is a prop (win_glow / bh_glow) the shots switch on.
- the porch is assets/sbx/porch.glb (the Small Box porch, as is); the attic is assets/ggd/room.glb (as is) + props;
  friends' windows are the Part 1 bedrooms (p1v4/room_kai, p1v4/room_theo) + the win_dress prop outside the window.

Sets (assets/house/<set>.glb): living, street (+ street.layout.json: house fronts for win_glow, the road heights).
Props (assets/house/<prop>.glb): sneak, sneak2, sneak_shade, sneak_burrito, fire, tree_on_a, tree_on_b, tree_on_c,
tree_off, strand, couch, lampshade, presents, present, blanket, blanket_tuck, fort, frost_wall, frost_win, heart,
big_cold, snowman, puddle, win_glow, bh_glow, bh_hearts, bh_roof, win_dress, walkie, cookie_tin, embers;
Home Alone nod traps: bucket (upside-down pail), paint_swing (paint can on a rope, pivot at the top), marbles (+ toy
cars, scattered), toy_car.

Same conventions as build_ggd.py: positions in THREE.JS coordinates through T(x, y, z); every set is built round the
origin with its own floor (shots: "ground": false). Props face +z, origin on the ground under their middle.

Living: floor y 0, room x -15..15, back wall inner face z -10, side walls x +-15. Fireplace centre x -5 (surround
x -8.6..-1.4, out to z -8.4; opening x -6.7..-3.3, y 0.3..3.6, back at z -9.7; FIRE prop at (-5, 0.3, -9.0); mantel top
y 7.4). Back window opening x 2.4..7.6, y 3.6..9.6 (frost_win / heart at z -9.9). Tree at (10.5, 0, -5.5) (tree_* props
at that point). Left side window (open) z -1.4..3.4, y 4.6..9.4 in the wall x -15; the couch (prop) at (-11.9, 0, 1.0)
rotY 90 under it. Floor lamp pole at (-12.8, 0, -4.2): lampshade prop at (-12.8, 7.1, -4.2). Stairs up the right wall
x 11.4..14.6 from z 9 (y 0) to z -1 (y 8.0). Open floor for the cast x -4..7, z -3..9.
Street: Blokko's house at the top: front wall z -6, x -9..9, porch, door x 0; yard y 0 to z 14; the road (x -6..6) runs
down the hill in +z: y = road_y(z) (0 to z 14, then -0.16 per stud to z 200, flat church plaza after). House lots
x +-25 every 20 from z 30 (front walls at x +-25, facing the road; yards to x +-16); church at (0, road_y(230), 236) facing -z.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402,F401
import bmesh  # noqa: E402
import r6  # noqa: E402
from r6 import cyl, empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (town kit: building, tree, lamp, window_grid)
import build_sbx as bs  # noqa: E402  (pine, mound, cone, strand, bulb, ribbon_box, mountain, the snow palette)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "house")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("hs_" + name, col, rough, metal, emit, es)


SNOW, SNOW2 = bs.SNOW, bs.SNOW2
GOLD = lambda: M("gold", "#e9b23c", 0.3, 0.9)  # noqa: E731
GOLDGLOW = lambda: M("goldglow", "#ffe29a", 0.3, 0.2, emit="#ffc44a", es=3.0)  # noqa: E731
LIT = lambda: M("winlit", "#ffe2a8", 0.4, emit="#ffbf62", es=2.2)  # noqa: E731
DARKGLASS = lambda: M("darkglass", "#22305e", 0.15, 0.1, emit="#1a2a5a", es=0.25)  # noqa: E731
TRIM = lambda: M("trim_w", "#f4f1ea", 0.6)  # noqa: E731
INK = lambda: M("ink", "#1b1c22", 0.5)  # noqa: E731
BULBS = bs.BULBS


def mesh(name, verts, faces, m, root):
    """A plain mesh from THREE.JS vertices (no bevel): ground and road strips."""
    bm = bmesh.new()
    vs = [bm.verts.new(T(*v)) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = r6._obj(name, bm, m, None, bevel=0, smooth=False)
    r6._parent_keep(ob, root)
    return ob


def heart_shape(root, nm, s, pos, m, axis="z"):
    """A flat heart (two balls + a turned square), s = width, facing +z (axis z) or +x (axis x)."""
    x, y, z = pos
    r = s * 0.28
    if axis == "z":
        for sx in (-1, 1):
            sphere(f"{nm}L{sx}", r, T(x + sx * r * 0.95, y + r * 0.55, z), m, root, scale=(1, 0.35, 1), segs=12)
        B(nm + "V", (r * 2.0, r * 2.0, r * 0.7), (x, y - r * 0.35, z), m, root, bevel=0.0, rot=(0, 45, 0))
    else:
        for sz in (-1, 1):
            sphere(f"{nm}L{sz}", r, T(x, y + r * 0.55, z + sz * r * 0.95), m, root, scale=(0.35, 1, 1), segs=12)
        B(nm + "V", (r * 0.7, r * 2.0, r * 2.0), (x, y - r * 0.35, z), m, root, bevel=0.0, rot=(45, 0, 0))


# ------------------------------------------------------------------ the living room (the bedroom box, re-dressed)
FIRE = (-5.0, 0.3, -9.0)
TREE = (10.5, 0.0, -5.5)
COUCH = (-11.9, 0.0, 1.0)
LAMP = (-12.8, 0.0, -4.2)
TREE_TIERS = [(3.4, 1.2, 4.2), (2.8, 3.8, 3.8), (2.2, 6.2, 3.4), (1.5, 8.4, 2.8), (0.8, 10.2, 2.0)]  # (r, y0, h) at room size


def tree_r(y):
    best = 0.0
    for r, y0, h in TREE_TIERS:
        if y0 <= y <= y0 + h:
            u = (y - y0) / h
            best = max(best, r * (1 - u) + 0.25 * u)
    return best


def tree_bulbs(n=66):
    """The garland spiral on the room tree, relative to the tree's foot: [(x, y, z)]."""
    out = []
    for i in range(n):
        u = i / n
        y = 11.0 - u * 9.6
        rr = tree_r(y) + 0.2
        a = u * 2 * math.pi * 5.0
        out.append((math.sin(a) * rr, y, math.cos(a) * rr))
    return out


def living(name="living"):
    r6.reset()
    root = empty("house_living")
    wall, wall2 = M("wallpaper", "#f2d6a2", 0.85), M("wainscot", "#2f6a4a", 0.7)
    trim = TRIM()
    H = 16.0
    B("Floor", (32, 0.3, 26), (0, -0.15, 0), M("floorwood", "#a8723e", 0.7), root, bevel=0.0)
    for i in range(-7, 8):
        B(f"Board{i}", (0.06, 0.02, 26), (i * 2.0, 0.005, 0), M("board", "#8a5a32", 0.8), root, bevel=0.0)
    # back wall (z -10) built round the window opening (x 2.4..7.6, y 3.6..9.6); the fireplace breast covers x -8.6..-1.4
    wz, wx0, wx1, wy0, wy1 = -10.0, 2.4, 7.6, 3.6, 9.6
    B("BackL", (wx0 + 15, H, 0.6), ((-15 + wx0) / 2, H / 2, wz - 0.3), wall, root, bevel=0.0)
    B("BackR", (15 - wx1, H, 0.6), ((15 + wx1) / 2, H / 2, wz - 0.3), wall, root, bevel=0.0)
    B("BackBot", (wx1 - wx0, wy0, 0.6), ((wx0 + wx1) / 2, wy0 / 2, wz - 0.3), wall, root, bevel=0.0)
    B("BackTop", (wx1 - wx0, H - wy1, 0.6), ((wx0 + wx1) / 2, (H + wy1) / 2, wz - 0.3), wall, root, bevel=0.0)
    for sx in (-1, 1):  # side walls; the left one has the open window over the couch (z -1.4..3.4, y 4.6..9.4)
        x = sx * 15.3
        if sx > 0:
            B("SideR", (0.6, H, 26), (x, H / 2, 0), wall, root, bevel=0.0)
        else:
            z0, z1, y0, y1 = -1.4, 3.4, 4.6, 9.4
            B("SideLa", (0.6, H, z0 + 13), (x, H / 2, (-13 + z0) / 2), wall, root, bevel=0.0)
            B("SideLb", (0.6, H, 13 - z1), (x, H / 2, (13 + z1) / 2), wall, root, bevel=0.0)
            B("SideLbot", (0.6, y0, z1 - z0), (x, y0 / 2, (z0 + z1) / 2), wall, root, bevel=0.0)
            B("SideLtop", (0.6, H - y1, z1 - z0), (x, (H + y1) / 2, (z0 + z1) / 2), wall, root, bevel=0.0)
            for nm, sz, p in (("SWinT", (0.9, 0.4, 5.6), (x + 0.15, y1 + 0.15, 1.0)), ("SWinB", (1.3, 0.4, 5.8), (x + 0.3, y0 - 0.15, 1.0)),
                              ("SWinL", (0.9, 5.6, 0.4), (x + 0.15, 7.0, z0 - 0.15)), ("SWinR", (0.9, 5.6, 0.4), (x + 0.15, 7.0, z1 + 0.15))):
                B(nm, sz, p, trim, root, bevel=0.04)
            for k, z in enumerate((z0 - 0.8, z1 + 0.8)):   # red curtains tied back
                B(f"SCurt{k}", (0.4, 6.6, 0.9), (x + 0.55, 7.6, z), M("curtain_red", "#c0352e", 0.9), root, bevel=0.15)
            # outside the side window: snow, a pine, the next house's lit window
            B("SOutSnow", (20, 0.4, 20), (-26, 0.0, 1.0), SNOW(), root, bevel=0.0)
            bs.pine(root, "SOutPine", -22, -1.0, h=13, r=3.2)
            B("SOutHouse", (0.6, 12, 14), (-34, 6, 4), M("nb_blue", "#4a6aa8", 0.85), root, bevel=0.0)
            B("SOutHouseWin", (0.1, 2.6, 2.4), (-33.6, 6.5, 2.0), LIT(), root, bevel=0.0)
        B(f"SideWain{sx}", (0.2, 3.4, 26), (sx * 15.0, 1.7, 0), wall2, root, bevel=0.0)
        B(f"SideRail{sx}", (0.3, 0.3, 26), (sx * 14.95, 3.45, 0), trim, root, bevel=0.0)
    B("Wainscot", (30, 3.4, 0.2), (0, 1.7, wz + 0.05), wall2, root, bevel=0.0)
    B("ChairRail", (30, 0.3, 0.3), (0, 3.45, wz + 0.1), trim, root, bevel=0.0)
    B("Skirting", (30, 0.4, 0.3), (0, 0.2, wz + 0.15), trim, root, bevel=0.02)
    B("Crown", (30, 0.5, 0.5), (0, H - 0.3, wz + 0.2), trim, root, bevel=0.05)
    # back window: frame, mullions, sill, red curtains, a garland swag; outside: snowy yard, neighbours, the moon
    wc = (wx0 + wx1) / 2
    for nm, sz, p in (("WinFrameT", (5.8, 0.4, 0.8), (wc, wy1 + 0.15, wz)), ("WinFrameB", (6.2, 0.4, 1.3), (wc, wy0 - 0.15, wz + 0.25)),
                      ("WinFrameL", (0.4, 6.4, 0.8), (wx0 - 0.15, (wy0 + wy1) / 2, wz)), ("WinFrameR", (0.4, 6.4, 0.8), (wx1 + 0.15, (wy0 + wy1) / 2, wz)),
                      ("WinMullV", (0.18, 6.0, 0.25), (wc, (wy0 + wy1) / 2, wz - 0.45)), ("WinMullH", (5.2, 0.18, 0.25), (wc, (wy0 + wy1) / 2 + 0.6, wz - 0.45))):
        B(nm, sz, p, trim, root, bevel=0.04)
    for sx, x in ((-1, wx0 - 1.0), (1, wx1 + 1.0)):
        for i in range(3):
            B(f"Curtain{sx}_{i}", (0.55, 8.4, 0.35), (x + sx * (i - 1) * 0.45, 7.4, wz + 0.5 + (i % 2) * 0.12), M("curtain_red", "#c0352e", 0.9), root, bevel=0.15)
    B("CurtainRod", (8.8, 0.18, 0.18), (wc, 11.6, wz + 0.55), M("iron", "#2f3640", 0.5, 0.5), root, bevel=0.03)
    bs.strand(root, "WinSwag", (wx0 - 0.6, 10.4, wz + 0.7), (wx1 + 0.6, 10.4, wz + 0.7), sag=0.8, step=0.55, r=0.12)
    B("OutYard", (80, 0.2, 50), (0, -1.0, -36), SNOW(), root, bevel=0.0)
    for i in range(4):
        hx = -14 + i * 11
        hh = 9 + (i % 2) * 3
        B(f"NbHouse{i}", (9, hh, 8), (hx, hh / 2 - 1.0, -44), M("nb_" + ["7f9cc8", "c8a07f", "9fc89a", "c89fb8"][i], "#" + ["7f9cc8", "c8a07f", "9fc89a", "c89fb8"][i], 0.85), root, bevel=0.0)
        B(f"NbRoof{i}", (10, 1.0, 9), (hx, hh - 0.6, -44), SNOW(), root, bevel=0.0)
        for j in range(2):
            B(f"WinLitNb{i}_{j}", (1.5, 1.8, 0.1), (hx - 2 + j * 4, hh * 0.5, -39.9), LIT(), root, bevel=0.0)
    bs.pine(root, "OutPine", 14, -26, h=12, r=3.0)
    sphere("Moon", 3.0, T(-6, 30, -120), M("moon", "#fff8e0", 0.5, emit="#fff4d0", es=2.5), root, segs=20)
    # ---- the fireplace (stone breast to the ceiling, opening, hearth, mantel with stockings + garland)
    fx = FIRE[0]
    stone, stone2 = M("stone", "#b9a690", 0.85), M("stone2", "#a8937c", 0.85)
    dark = M("firebox", "#2a1e18", 0.95)
    B("FireBackDark", (3.6, 3.6, 0.3), (fx, 1.95, -9.75), dark, root, bevel=0.0)
    B("FireFloor", (3.6, 0.3, 1.4), (fx, 0.15, -9.1), dark, root, bevel=0.0)
    B("FireSideL", (2.0, 3.6, 1.6), (fx - 2.6, 1.8, -9.2), stone, root, bevel=0.06)
    B("FireSideR", (2.0, 3.6, 1.6), (fx + 2.6, 1.8, -9.2), stone, root, bevel=0.06)
    B("FireLintel", (7.2, 1.2, 1.6), (fx, 4.2, -9.2), stone2, root, bevel=0.06)
    B("FireBreast", (6.4, H - 4.8, 1.2), (fx, 4.8 + (H - 4.8) / 2, -9.4), stone, root, bevel=0.06)
    rnd = random.Random(4)
    for i in range(18):  # a few raised stones for texture
        sx_ = fx + rnd.uniform(-2.9, 2.9)
        sy_ = rnd.uniform(8.4, 14.6)
        B(f"Stone{i}", (rnd.uniform(0.8, 1.4), rnd.uniform(0.5, 0.8), 0.2), (sx_, sy_, -8.72), stone2, root, bevel=0.08)
    B("Hearth", (8.2, 0.3, 1.8), (fx, 0.15, -7.5), stone2, root, bevel=0.06)
    wood = M("mantel", "#6a3e22", 0.6)
    B("Mantel", (8.0, 0.5, 1.6), (fx, 7.15, -8.2), wood, root, bevel=0.08)
    B("MantelUnder", (7.4, 0.5, 1.2), (fx, 6.7, -8.4), wood, root, bevel=0.05)
    for k, (dx, col, cuff) in enumerate(((-2.4, "#d42f3a", "#ffffff"), (0.0, "#2f8a4a", "#ffffff"), (2.4, "#d42f3a", "#ffd34d"))):
        sm, cm = M("stock_" + col.lstrip("#"), col, 0.8), M("cuff_" + cuff.lstrip("#"), cuff, 0.8)
        B(f"Stock{k}", (0.9, 1.8, 0.4), (fx + dx, 5.6, -7.45), sm, root, bevel=0.15)
        B(f"StockToe{k}", (1.0, 0.7, 0.4), (fx + dx + 0.35, 4.85, -7.45), sm, root, bevel=0.2)
        B(f"StockCuff{k}", (1.05, 0.5, 0.5), (fx + dx, 6.45, -7.45), cm, root, bevel=0.12)
    for i in range(14):  # pine garland on the mantel + bulbs
        sphere(f"Garland{i}", 0.45, T(fx - 3.6 + i * 0.55, 7.55, -7.7), M("garland", "#2e6e44", 0.85), root, segs=8)
    bs.strand(root, "MantelLights", (fx - 3.6, 7.5, -7.35), (fx + 3.6, 7.5, -7.35), sag=0.0, step=0.55, r=0.11)
    for k, (dx, h) in enumerate(((-3.2, 1.2), (3.2, 1.6))):  # candles (unlit) + a little toy house on the mantel
        C(f"Candle{k}", 0.2, h, (fx + dx, 7.4 + h / 2, -8.3), M("candle", "#fff4e6", 0.6), root, segs=10)
    B("ToyHouse", (1.2, 0.9, 0.9), (fx + 1.6, 7.85, -8.3), M("toyhouse", "#4f7aa0", 0.7), root, bevel=0.08)
    B("ToyHouseRoof", (1.4, 0.5, 1.0), (fx + 1.6, 8.5, -8.3), SNOW(), root, bevel=0.1)
    C("LogBasket", 0.9, 1.2, (fx + 4.6, 0.6, -7.6), M("basket", "#8a5a32", 0.8), root, segs=12)
    for k in range(3):
        cyl(f"BasketLog{k}", 0.22, 1.4, T(fx + 4.4 + k * 0.25, 1.4, -7.6), M("log", "#6a4a32", 0.9), root, axis="X", segs=8, bevel=0.0)
    # ---- the tree (the Small Box giant tree at room size): tiers, snow tips, ornaments, star; presents round it
    tx, _, tz = TREE
    B("TreeTrunk", (0.7, 1.4, 0.7), (tx, 0.7, tz), M("trunk", "#6a4a32", 0.9), root, bevel=0.1)
    C("TreeSkirt", 2.4, 0.12, (tx, 0.06, tz), M("skirt_red", "#c0352e", 0.9), root, segs=24, bevel=0.0)
    lv, lv2 = M("treegreen", "#2e7048", 0.8), M("treegreen2", "#286640", 0.8)
    for k, (r, y, h) in enumerate(TREE_TIERS):
        bs.cone(f"TreeTier{k}", r, 0.25, h, (tx, y + h / 2, tz), lv if k % 2 else lv2, root, segs=14)
    star("TreeStar", 0.9, 0.4, 0.3, T(tx, 12.6, tz), GOLDGLOW(), root)
    orn = ["#d42f3a", "#e9b23c", "#3a7ad8", "#f2f2f2", "#9a4ad8"]
    for i in range(22):
        y = rnd.uniform(1.8, 10.4)
        rr = tree_r(y) + 0.05
        a = rnd.uniform(-2.4, 2.4) + (math.pi if i % 5 == 4 else 0)
        c = orn[i % len(orn)]
        sphere(f"TreeOrn{i}", 0.26, T(tx + math.sin(a) * rr, y, tz + math.cos(a) * rr), M("orn_" + c.lstrip("#"), c, 0.15, 0.6), root, segs=10)
    cols = [("#d42f3a", "#ffd34d"), ("#2f8a4a", "#f2f2f2"), ("#3a7ad8", "#ffd34d"), ("#f2f2f2", "#d42f3a"), ("#9a4ad8", "#ffd34d")]
    for i, (gx, gz, w, h) in enumerate(((7.6, -7.2, 1.4, 1.1), (12.8, -3.0, 1.6, 1.3), (13.2, -7.8, 1.2, 1.6), (8.8, -9.0, 1.3, 0.9),
                                         (12.0, -9.2, 1.0, 0.8))):
        c, rb = cols[i % len(cols)]
        bs.ribbon_box(root, f"Gift{i}", w, h, w, (gx, 0.0, gz), c, rb)
    # ---- the couch corner: floor lamp (shade is a prop), side table, coffee table, rug
    iron = M("iron", "#2f3640", 0.5, 0.5)
    C("LampFoot", 0.6, 0.2, (LAMP[0], 0.1, LAMP[2]), iron, root, segs=12)
    C("LampPole", 0.1, 6.6, (LAMP[0], 3.4, LAMP[2]), iron, root, segs=8)
    B("SideTable", (1.6, 2.2, 1.6), (-12.6, 1.1, 5.4), wood, root, bevel=0.1)
    C("Mug", 0.25, 0.5, (-12.4, 2.45, 5.2), M("mug_red", "#c0352e", 0.5), root, segs=10)
    B("CoffeeTable", (2.4, 0.3, 4.4), (-7.6, 1.5, 1.0), wood, root, bevel=0.08)
    for dx in (-0.9, 0.9):
        for dz in (-1.8, 1.8):
            B(f"CTLeg{dx}{dz}", (0.25, 1.35, 0.25), (-7.6 + dx, 0.68, 1.0 + dz), wood, root, bevel=0.04)
    B("CookiePlate", (1.2, 0.08, 1.2), (-7.6, 1.7, 0.2), M("plate", "#f4f6fa", 0.4), root, bevel=0.03)
    for k in range(4):
        C(f"Cookie{k}", 0.22, 0.08, (-7.9 + (k % 2) * 0.55, 1.8, 0.0 + (k // 2) * 0.45), M("cookie", "#c9864a", 0.8), root, segs=10, bevel=0.0)
    C("MilkGlass", 0.22, 0.6, (-7.4, 1.95, 1.5), M("milk", "#f8f8f4", 0.3), root, segs=10)
    B("Rug", (11, 0.06, 8), (1.5, 0.03, 3.0), M("rug_red", "#b8302a", 0.95), root, bevel=0.0)
    B("RugIn", (9.4, 0.07, 6.4), (1.5, 0.035, 3.0), M("rug_in", "#f4efe6", 0.95), root, bevel=0.0)
    B("RugIn2", (8.4, 0.075, 5.4), (1.5, 0.04, 3.0), M("rug_green", "#2f6a4a", 0.95), root, bevel=0.0)
    # ---- the stairs up the right wall (to the attic) with a banister and a garland
    for i in range(10):
        z = 8.5 - i * 1.0
        B(f"Stair{i}", (3.2, 0.8 * (i + 1), 1.0), (13.0, 0.4 * (i + 1), z), M("stairwood", "#9a6a3e", 0.7), root, bevel=0.04)
        B(f"StairRun{i}", (2.2, 0.06, 1.02), (13.0, 0.8 * (i + 1) + 0.03, z), M("runner", "#b8302a", 0.9), root, bevel=0.0)
        C(f"Baluster{i}", 0.08, 2.4, (11.5, 0.8 * (i + 1) + 1.2, z), trim, root, segs=6, bevel=0.0)
    ang = math.degrees(math.atan2(8.0, 10.0))
    B("Banister", (0.25, 0.25, 13.0), (11.5, 6.0, 4.0), wood, root, bevel=0.05, rot=(-ang, 0, 0))
    C("NewelPost", 0.25, 3.4, (11.5, 1.7, 9.2), wood, root, segs=8)
    sphere("NewelCap", 0.35, T(11.5, 3.5, 9.2), wood, root, segs=8)
    bs.strand(root, "StairLights", (11.4, 3.6, 9.1), (11.4, 11.0, -0.9), sag=0.6, step=0.75, r=0.12)
    # ---- walls: pictures (a house, a snowflake, a sun), a wreath, garland swags along the crown, coat pegs
    fr = M("frame_d", "#3a2a1a", 0.6)
    for k, (x, y, col) in enumerate(((-12.0, 9.5, "#7fb6e0"), (1.2, 10.0, "#f2d36b"))):
        B(f"Pic{k}", (2.8, 2.4, 0.15), (x, y, wz + 0.1), fr, root, bevel=0.04)
        B(f"PicIn{k}", (2.4, 2.0, 0.05), (x, y, wz + 0.2), M("pic_" + col.lstrip("#"), col, 0.8), root, bevel=0.0)
    B("PicHouse", (1.0, 0.7, 0.05), (-12.0, 9.2, wz + 0.25), M("pic_red", "#d84a4a", 0.7), root, bevel=0.0)
    B("PicHouseRoof", (0.8, 0.8, 0.05), (-12.0, 9.75, wz + 0.25), M("pic_brown", "#6a3e22", 0.7), root, bevel=0.0, rot=(0, 0, 45))
    sphere("PicSun", 0.5, T(1.2, 10.1, wz + 0.25), M("pic_orange", "#ff9f43", 0.7), root, scale=(1, 0.15, 1), segs=10)
    torus("Wreath", 0.95, 0.32, T(13.0, 12.6, wz + 0.4), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(18, 6))
    sphere("WreathBow", 0.3, T(13.0, 11.7, wz + 0.6), M("bow_red", "#d42f3a", 0.5), root, segs=8)
    for k in range(5):
        x0 = -15 + k * 6.0
        bs.strand(root, f"CrownLights{k}", (x0, 15.0, wz + 0.5), (x0 + 6.0, 15.0, wz + 0.5), sag=1.0, step=0.8, r=0.12)
    for k in range(3):
        B(f"Peg{k}", (0.3, 0.3, 0.6), (14.8, 7.2, -8.0 + k * 1.2), wood, root, bevel=0.05)
    B("Scarf", (0.3, 2.2, 0.6), (14.6, 6.2, -8.0), M("scarf_g", "#2f8a4a", 0.9), root, bevel=0.1)
    B("Hat", (0.7, 0.8, 0.9), (14.6, 7.0, -6.8), M("hat_r", "#d42f3a", 0.9), root, bevel=0.2)
    # a ceiling with beams (wides never see sky over the walls), two warm pendant lamps (the diner's)
    B("Ceiling", (31.2, 0.4, 26), (0, H + 0.2, 0), M("ceiling", "#f4e6c8", 0.9), root, bevel=0.0)
    for k in range(5):
        B(f"Beam{k}", (31, 0.8, 0.9), (0, H - 0.4, -8 + k * 5.0), wood, root, bevel=0.05)
    for k, x in enumerate((-2.0, 6.0)):
        C(f"PendCord{k}", 0.05, 3.0, (x, H - 1.5, 2.0), iron, root, segs=6, bevel=0.0)
        C(f"PendShade{k}", 1.0, 0.8, (x, H - 3.2, 2.0), M("shade_green", "#2f6a4a", 0.5), root, segs=16, r2=0.3)
        sphere(f"PendBulb{k}", 0.32, T(x, H - 3.65, 2.0), M("bulb", "#fff1c9", 0.3, emit="#ffd98a", es=3.0), root, segs=10)
    C("Plant", 0.7, 1.2, (-13.5, 0.6, -8.4), M("terracotta", "#c8643a", 0.8), root, segs=12)
    sphere("PlantLeaf", 1.2, T(-13.5, 2.2, -8.4), M("leaf_g", "#4f9e3e", 0.85), root, segs=10)
    sphere("Poinsettia", 0.6, T(-13.5, 3.2, -8.4), M("poin", "#d42f3a", 0.7), root, segs=8)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the hill street (the Small Box town, re-dressed)
TOP_Z, SLOPE, BOTTOM_Z = 14.0, 0.16, 200.0


def road_y(z):
    return -SLOPE * (min(max(z, TOP_Z), BOTTOM_Z) - TOP_Z)


# one house template, local: front wall at z 0 facing +z, body x -7..7, z -12..0, 2 storeys; windows (centre x, y, w, h)
HWIN = [(-4.2, 3.6, 2.8, 2.8), (4.2, 3.6, 2.8, 2.8), (-4.2, 8.4, 2.6, 2.4), (0.0, 8.4, 2.6, 2.4), (4.2, 8.4, 2.6, 2.4)]
HCOLS = [("#c9554a", "#fff2dc"), ("#4a7aa8", "#f2f6fa"), ("#3f7a5a", "#f4faee"), ("#b8864a", "#fff6e8"), ("#7a5aa0", "#f8f0fc"),
         ("#d9a05a", "#fffaf0"), ("#4a8a8a", "#f0fbfa"), ("#a84a6a", "#fff2f8"), ("#e8a86a", "#fff2dc")]
# Blokko's house (front wall z -6 in world): windows relative to (0, 0, -6)
BWIN = [(-5.0, 4.2, 3.2, 3.2), (5.0, 4.2, 3.2, 3.2), (-5.0, 9.6, 2.8, 2.6), (0.0, 9.6, 2.8, 2.6), (5.0, 9.6, 2.8, 2.6)]


def street_house(root, nm, x, y, z, yaw, k):
    """One street house (the Part 1 house, in snow), no bevels (18 of them: keeps street.glb under 2 MB)."""
    global B
    B0 = B
    B = lambda *a_, **k_: B0(*a_, **dict(k_, bevel=0.0))  # noqa: E731
    try:
        _street_house(root, nm, x, y, z, yaw, k)
    finally:
        B = B0


def _street_house(root, nm, x, y, z, yaw, k):
    col, trim_c = HCOLS[k % len(HCOLS)]
    g = empty(nm)
    body = M("hb_" + col.lstrip("#"), col, 0.8)
    trim = M("trim_" + trim_c.lstrip("#"), trim_c, 0.6)
    B(nm + "Body", (14, 11, 12), (0, 5.5, -6), body, g, bevel=0.1)
    B(nm + "Base", (14.2, 0.6, 12.2), (0, 0.3, -6), M("stonebase", "#8a8f9a", 0.85), g, bevel=0.0)
    for sx in (-1, 1):
        B(nm + f"Roof{sx}", (15.4, 0.6, 7.6), (0, 13.0, -6 + sx * 3.1), M("roof_d", "#5a3a3a", 0.8), g, bevel=0.0, rot=(sx * 38, 0, 0))
        B(nm + f"RoofSnow{sx}", (15.6, 0.5, 7.4), (0, 13.45, -6 + sx * 3.0), SNOW(), g, bevel=0.0, rot=(sx * 38, 0, 0))
    B(nm + "Gable", (13.6, 4.0, 0.3), (0, 12.6, -0.2), body, g, bevel=0.0)
    B(nm + "Chimney", (1.6, 4.0, 1.6), (4.0, 15.0, -8.0), M("brick", "#a8553e", 0.8), g, bevel=0.06)
    B(nm + "ChimneySnow", (1.9, 0.4, 1.9), (4.0, 17.1, -8.0), SNOW(), g, bevel=0.1)
    for (cx, cy, w, h) in HWIN:
        B(nm + f"WF{cx}{cy}", (w + 0.5, h + 0.5, 0.2), (cx, cy, 0.08), trim, g, bevel=0.04)
        B(nm + f"WG{cx}{cy}", (w, h, 0.2), (cx, cy, 0.14), DARKGLASS(), g, bevel=0.0)
        B(nm + f"WS{cx}{cy}", (w + 0.8, 0.25, 0.5), (cx, cy - h / 2 - 0.2, 0.3), trim, g, bevel=0.03)
        B(nm + f"WSnow{cx}{cy}", (w + 0.7, 0.2, 0.45), (cx, cy - h / 2 - 0.0, 0.3), SNOW(), g, bevel=0.05)
    B(nm + "Door", (2.2, 3.8, 0.3), (0, 1.9 + 0.6, 0.12), M("door_" + ["d42f3a", "2f8a4a", "3a5a8a"][k % 3], "#" + ["d42f3a", "2f8a4a", "3a5a8a"][k % 3], 0.6), g, bevel=0.05)
    B(nm + "DoorF", (2.8, 4.3, 0.2), (0, 2.4, 0.06), trim, g, bevel=0.04)
    torus(nm + "Wreath", 0.6, 0.2, T(0, 3.6, 0.35), M("wreath", "#2e6e44", 0.8), g, rot=(90, 0, 0), segs=(10, 4))
    B(nm + "PorchRoof", (5.0, 0.3, 2.2), (0, 5.0, 1.1), trim, g, bevel=0.04)
    B(nm + "PorchSnow", (5.2, 0.3, 2.3), (0, 5.3, 1.1), SNOW(), g, bevel=0.06)
    B(nm + "Step", (3.0, 0.6, 1.2), (0, 0.3, 0.8), M("step", "#b8b0a6", 0.8), g, bevel=0.04)
    bs.strand(g, nm + "Eave", (-7.0, 10.9, 0.3), (7.0, 10.9, 0.3), sag=0.35, step=1.4, r=0.15)
    B(nm + "Yard", (16, 0.3, 9), (0, -0.05, 4.5), SNOW(), g, bevel=0.0)
    for i in range(9):   # picket fence with snow caps (gap at the path)
        fx = -7.2 + i * 1.8
        if abs(fx) < 1.6:
            continue
        B(nm + f"Pk{i}", (0.3, 1.8, 0.15), (fx, 0.9, 8.6), trim, g, bevel=0.0)
        B(nm + f"PkS{i}", (0.45, 0.25, 0.35), (fx, 1.9, 8.6), SNOW(), g, bevel=0.06)
    B(nm + "Rail", (14.4, 0.22, 0.12), (0, 1.3, 8.6), trim, g, bevel=0.0)
    B(nm + "MailPost", (0.25, 2.6, 0.25), (3.0, 1.3, 9.4), M("post", "#6a4a32", 0.8), g, bevel=0.0)
    B(nm + "Mailbox", (0.8, 0.8, 1.3), (3.0, 2.9, 9.4), M("mailbox", "#3f6b8e", 0.5, 0.3), g, bevel=0.2)
    bs.pine(g, nm + "Pine", -5.5 if k % 2 else 5.5, 4.0, h=7.5, r=1.9)
    bs.mound(g, nm + "Drift", 6.0 if k % 2 else -6.0, 6.0, 1.6, flat=0.4)
    B(nm + "Pad", (16, 12, 22), (0, -6.2, -2.0), SNOW2(), g, bevel=0.0)  # the lot terrace under the house (covers the slope)
    g.location = T(x, y, z)
    g.rotation_euler = (0, 0, math.radians(yaw))
    g.parent = root


def blokko_house(root):
    """Blokko's house at the top of the street (front wall z -6): sbx porch colours (blue siding, red door, wreath).
    The roof (+ chimney + eave lights) is the bh_roof prop, so the house can laugh and shiver."""
    wall, trim = M("siding", "#4f7aa0", 0.8), TRIM()
    B("BHBody", (18, 13, 14), (0, 6.5, -13), wall, root, bevel=0.1)
    for i in range(12):
        B(f"BHSiding{i}", (18.1, 0.08, 0.05), (0, 1.0 + i * 1.05, -5.97), M("siding_l", "#3f6588", 0.8), root, bevel=0.0)
    B("BHBase", (18.3, 0.8, 14.3), (0, 0.4, -13), M("stonebase", "#8a8f9a", 0.85), root, bevel=0.0)
    for (cx, cy, w, h) in BWIN:
        B(f"BHWF{cx}{cy}", (w + 0.5, h + 0.5, 0.2), (cx, cy, -5.9), trim, root, bevel=0.04)
        B(f"BHWG{cx}{cy}", (w, h, 0.2), (cx, cy, -5.84), DARKGLASS(), root, bevel=0.0)
        B(f"BHWM{cx}{cy}", (0.14, h, 0.1), (cx, cy, -5.72), trim, root, bevel=0.0)
        B(f"BHWS{cx}{cy}", (w + 0.8, 0.25, 0.5), (cx, cy - h / 2 - 0.2, -5.7), trim, root, bevel=0.03)
        B(f"BHWSnow{cx}{cy}", (w + 0.7, 0.2, 0.45), (cx, cy - h / 2 - 0.0, -5.7), SNOW(), root, bevel=0.05)
        for sx in (-1, 1):
            B(f"BHShut{cx}{cy}{sx}", (0.55, h + 0.2, 0.15), (cx + sx * (w / 2 + 0.55), cy, -5.85), M("shutter", "#2f4a6a", 0.6), root, bevel=0.04)
    B("BHDoor", (2.8, 5.0, 0.3), (0, 3.3, -5.82), M("door_red", "#a8323a", 0.55), root, bevel=0.06)
    B("BHDoorF", (3.5, 5.6, 0.2), (0, 3.4, -5.9), trim, root, bevel=0.04)
    sphere("BHKnob", 0.16, T(0.9, 3.2, -5.6), GOLD(), root, segs=8)
    torus("BHWreath", 0.8, 0.28, T(0, 4.6, -5.55), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(18, 6))
    sphere("BHWreathBow", 0.25, T(0, 3.8, -5.45), M("bow_red", "#d42f3a", 0.5), root, segs=8)
    B("BHPorch", (10, 0.8, 3.6), (0, 0.4, -4.2), M("deck", "#b07a4a", 0.75), root, bevel=0.04)
    B("BHPorchStep", (4.0, 0.4, 1.0), (0, 0.2, -1.9), M("deck", "#b07a4a", 0.75), root, bevel=0.04)
    B("BHPorchRoof", (11, 0.4, 4.0), (0, 7.0, -4.2), M("deck2", "#9a6a3e", 0.75), root, bevel=0.05)
    B("BHPorchRoofSnow", (11.2, 0.5, 4.1), (0, 7.4, -4.2), SNOW(), root, bevel=0.1)
    for sx in (-1, 1):
        B(f"BHPost{sx}", (0.4, 6.2, 0.4), (sx * 5.0, 3.9, -2.6), trim, root, bevel=0.05)
        bs.strand(root, f"BHPorchLights{sx}", (sx * 5.0, 6.7, -2.5), (0, 6.6, -2.5), sag=0.4, step=0.6, r=0.11)
    B("BHPath", (3.0, 0.08, 16), (0, 0.04, 6.0), M("path_c", "#b9b0a6", 0.85), root, bevel=0.0)
    for k in range(8):  # path lanterns
        z = 0.0 + k // 2 * 3.6
        sx = -1 if k % 2 else 1
        C(f"PathLamp{k}", 0.12, 1.0, (sx * 2.0, 0.5, z), M("iron", "#2f3640", 0.5, 0.5), root, segs=6)
        sphere(f"PathLampB{k}", 0.25, T(sx * 2.0, 1.1, z), M("bulb_warm", "#ffd36a", 0.3, emit="#ffc04a", es=3.0), root, segs=8)
    for sx in (-1, 1):  # shrubs with snow, pines either side of the house
        for k in range(3):
            x = sx * (6.0 + k * 2.0)
            sphere(f"BHShrub{sx}{k}", 1.2, T(x, 0.9, -3.4), M("shrub", "#2e6044", 0.85), root, segs=10)
            bs.mound(root, f"BHShrubSnow{sx}{k}", x, -3.4, 1.0, y=1.75, flat=0.5)
        bs.pine(root, f"BHPine{sx}", sx * 14.0, -10.0, h=16, r=3.6)
        bs.pine(root, f"BHPine2{sx}", sx * 17.5, -2.0, h=12, r=3.0)
    for i in range(14):   # front fence with snow caps (gap at the path)
        x = -13 + i * 2.0
        if abs(x) < 2.0:
            continue
        B(f"BHFence{i}", (0.3, 2.0, 0.3), (x, 1.0, 11.0), TRIM(), root, bevel=0.03)
        B(f"BHFenceCap{i}", (0.5, 0.3, 0.5), (x, 2.15, 11.0), SNOW(), root, bevel=0.06)
    B("BHFenceRail", (26, 0.25, 0.2), (0, 1.5, 11.0), TRIM(), root, bevel=0.0)
    B("BHMailPost", (0.25, 2.8, 0.25), (4.0, 1.4, 12.0), M("post", "#6a4a32", 0.8), root, bevel=0.0)
    B("BHMailbox", (0.9, 0.9, 1.4), (4.0, 3.1, 12.0), M("mailbox_r", "#c0352e", 0.5, 0.3), root, bevel=0.2)
    B("BHDrive", (6, 0.08, 18), (9.5, 0.04, 4.0), M("drive", "#8f96a3", 0.85), root, bevel=0.0)
    B("BHGarage", (8, 9, 10), (10.5, 4.5, -11), wall, root, bevel=0.1)
    B("BHGarageDoor", (6.4, 6.0, 0.3), (10.5, 3.0, -5.9), M("garagedoor", "#f4f1ea", 0.6), root, bevel=0.05)
    for i in range(5):
        B(f"BHGarageLine{i}", (6.4, 0.08, 0.05), (10.5, 0.8 + i * 1.2, -5.72), M("garageline", "#c8c4bc", 0.6), root, bevel=0.0)
    B("BHGarageRoof", (8.6, 0.6, 10.6), (10.5, 9.3, -11), SNOW(), root, bevel=0.1)


def church(root, x, y, z):
    """A white chapel at the bottom of the hill, facing -z (up the street): a tall steeple (no symbols), warm windows."""
    wall, roof = M("church_w", "#f2efe8", 0.8), M("church_roof", "#5a6a8a", 0.8)
    B("ChBody", (16, 12, 24), (x, y + 6, z + 10), wall, root, bevel=0.1)
    for sx in (-1, 1):
        B(f"ChRoof{sx}", (10.2, 0.6, 25), (x + sx * 4.2, y + 14.2, z + 10), roof, root, bevel=0.0, rot=(0, 0, -sx * 40))
        B(f"ChRoofSnow{sx}", (10.0, 0.4, 25.2), (x + sx * 4.2, y + 14.6, z + 10), SNOW(), root, bevel=0.0, rot=(0, 0, -sx * 40))
    B("ChTower", (6, 22, 6), (x, y + 11, z - 2), wall, root, bevel=0.1)
    bs.cone("ChSpire", 4.6, 0.2, 14, (x, y + 29, z - 2), roof, root, segs=4).rotation_euler = (0, 0, math.radians(45))
    for k in range(3):
        B(f"ChWin{k}", (1.6, 4.0, 0.2), (x - 4 + k * 4, y + 6.5, z - 2.05 + (3.0 if k != 1 else 0)), LIT(), root, bevel=0.0)
    B("ChBellOpen", (3.0, 3.4, 0.2), (x, y + 18.0, z - 5.05), M("bellopen", "#ffd88a", 0.4, emit="#ffbf62", es=1.8), root, bevel=0.0)
    B("ChDoor", (3.0, 5.0, 0.3), (x, y + 2.5, z - 5.1), M("door_wood", "#6a3e22", 0.6), root, bevel=0.06)
    bs.strand(root, "ChLights", (x - 8, y + 11.5, z - 2.2), (x + 8, y + 11.5, z - 2.2), sag=0.6, step=1.0, r=0.16)


def join_by_material(root, keep=None):
    """Join the set's meshes per material (2000+ nodes -> ~80: the glTF JSON was half the file). keep: names left alone
    (parts a shot strips by name with setStrip)."""
    import re as _re
    bpy.context.view_layer.update()
    groups = {}
    for o in list(root.children_recursive):
        if o.type != "MESH" or not o.data.materials or (keep and _re.match(keep, o.name)):
            continue
        groups.setdefault(o.data.materials[0].name, []).append(o)
    for mname, objs in groups.items():
        if len(objs) < 2:
            continue
        a = objs[0]
        with bpy.context.temp_override(active_object=a, object=a, selected_objects=objs, selected_editable_objects=objs):
            bpy.ops.object.join()
        a.name = "J_" + mname


def street(name="street"):
    r6.reset()
    root = empty("house_street")
    # ground: a height field (flat top yard, the hill, the flat church plaza), the road strip on top of it
    zs = [-80, -20, TOP_Z] + [TOP_Z + 8 * i for i in range(1, 24)] + [BOTTOM_Z, 260, 340]
    zs = sorted(set(round(z, 2) for z in zs))
    xs = [-140, -60, -30, -6, 6, 30, 60, 140]
    V, F = [], []
    for z in zs:
        for x in xs:
            V.append((x, road_y(z) - (0.0 if abs(x) <= 6 else 0.05), z))
    nx = len(xs)
    for j in range(len(zs) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F.append((a, a + 1, a + nx + 1, a + nx))
    mesh("Ground", V, F, SNOW(), root)
    V, F = [], []
    for z in zs[2:-1]:
        for x in (-6.0, 6.0):
            V.append((x, road_y(z) + 0.03, z))
    for j in range((len(V) // 2) - 1):
        a = 2 * j
        F.append((a, a + 1, a + 3, a + 2))
    mesh("Road", V, F, M("road_snow", "#c8d0dc", 0.9), root)
    for j in range(2, len(zs) - 2):   # tyre tracks in the road snow
        z0, z1 = zs[j], zs[j + 1]
        for x in (-2.6, -1.4, 1.4, 2.6):
            mesh(f"Track{j}_{x}", [(x - 0.25, road_y(z0) + 0.06, z0), (x + 0.25, road_y(z0) + 0.06, z0), (x + 0.25, road_y(z1) + 0.06, z1),
                                   (x - 0.25, road_y(z1) + 0.06, z1)], [(0, 1, 2, 3)], M("track", "#aeb8c8", 0.9), root)
    blokko_house(root)
    # the houses down the hill (both sides), lamps with wreaths, strings of bulbs over the road, banks, pines
    houses = []
    for i in range(9):
        z = 30 + i * 20
        for side in (-1, 1):
            k = i * 2 + (side > 0)
            x = side * 25.0
            y = road_y(z)
            yaw = -90 * side   # faces the road
            street_house(root, f"H{k}", x, y, z, yaw, k)
            # the house front origin (Three) = the group origin: front wall centre at x side*25 (yard to x side*16)
            houses.append(dict(id=f"H{k}", pos=[round(x, 3), round(y, 3), float(z)], rotY=yaw, side=side, row=i))
    wr, bow = M("wreath", "#2e6e44", 0.8), M("bow_red", "#d42f3a", 0.5)
    lamps = []
    for i in range(11):
        z = 20 + i * 18
        for side in (-1, 1):
            x = side * 8.0
            y = road_y(z)
            g = empty(f"Lamp{i}{side}")
            bp.lamp(g, f"Lamp{i}{side}", 0, 0)
            torus(f"LampWreath{i}{side}", 0.7, 0.22, T(0, 5.2, -side * 0.0 + 0.2), wr, g, rot=(90, 0, 0), segs=(14, 5))
            g.location = T(x, y, z)
            g.parent = root
            lamps.append([x, round(y + 7.9, 2), z])
        bs.strand(root, f"Over{i}", (-8.0, road_y(z) + 8.6, z), (8.0, road_y(z) + 8.6, z), sag=1.4, step=1.6, r=0.18)
    rnd = random.Random(12)
    for i in range(40):
        z = rnd.uniform(16, 198)
        side = rnd.choice((-1, 1))
        bs.mound(root, f"Bank{i}", side * rnd.uniform(6.8, 7.6), z, rnd.uniform(1.0, 1.8), y=road_y(z), flat=0.4)
    for i in range(18):   # pines behind and between the lots
        z = rnd.uniform(18, 220)
        side = rnd.choice((-1, 1))
        x = side * rnd.uniform(36, 70)
        bs.pine(root, f"BgPine{i}", x, z, h=rnd.uniform(10, 18), r=rnd.uniform(2.6, 3.8), y0=road_y(z) - 0.2)
    # the church at the bottom + its plaza tree, the town below (lit), Frost Peak far off
    cy = road_y(BOTTOM_Z)
    church(root, 0.0, cy, 236.0)
    for i in range(16):
        x = -150 + i * 20 + rnd.uniform(-3, 3)
        h = rnd.uniform(10, 22)
        z = rnd.uniform(270, 320)
        c = HCOLS[i % len(HCOLS)][0]
        B(f"Town{i}", (14, h, 12), (x, cy + h / 2, z), M("town_" + c.lstrip("#"), c, 0.85), root, bevel=0.0)
        B(f"TownRoof{i}", (15, 0.8, 13), (x, cy + h + 0.3, z), SNOW(), root, bevel=0.0)
        for j in range(int(h / 5)):
            if rnd.random() < 0.75:
                B(f"WinLitTown{i}_{j}", (9, 1.4, 0.1), (x, cy + 3 + j * 4.5, z - 6.05), LIT(), root, bevel=0.0)
    bs.mountain(root, "FrostPeak", 60, 520, 150, 190, "#6a7ab0")
    bs.mountain(root, "PeakL", -170, 560, 140, 160, "#4a5a8e")
    bs.mountain(root, "PeakR", 230, 600, 160, 200, "#4a5a8e")
    bs.mountain(root, "PeakBack", -40, -300, 160, 150, "#4a5a8e")
    join_by_material(root, keep=r"^Over\d+")
    r6.export(os.path.join(OUT, f"{name}.glb"))
    lay = dict(houses=houses, lamps=lamps, top_z=TOP_Z, slope=SLOPE, bottom_z=BOTTOM_Z, church=[0.0, round(cy, 3), 236.0],
               blokko_front=[0.0, 0.0, -6.0], hwin=HWIN, bwin=BWIN)
    json.dump(lay, open(os.path.join(OUT, f"{name}.layout.json"), "w"), indent=0)


# ------------------------------------------------------------------ props
def sneak_body(root, hat="#3a7ad8", sack=True, shade=False, arms_up=False):
    """A Sneakling: a small, round, cute snow goblin (~2.6 tall), facing +z, origin on the ground. Big shiny eyes, rosy
    cheeks, a little smile, pointy ears, a knit hat with a pompom (or our lampshade), mitten nubs, an empty sack."""
    snow, snow2 = M("sneak", "#eef6ff", 0.7), M("sneak_shade", "#d4e4f6", 0.7)
    sphere("SkBody", 0.8, T(0, 0.85, 0), snow, root, scale=(1, 0.95, 1.05), segs=16)
    sphere("SkHead", 0.72, T(0, 1.95, 0.05), snow, root, segs=16)
    for sx in (-1, 1):
        sphere(f"SkFoot{sx}", 0.28, T(sx * 0.35, 0.12, 0.25), snow2, root, scale=(1, 1.3, 0.6), segs=8)
        sphere(f"SkEye{sx}", 0.17, T(sx * 0.27, 2.05, 0.63), M("sneak_eye", "#1a2140", 0.2), root, scale=(0.9, 0.6, 1.15), segs=10)
        sphere(f"SkShine{sx}", 0.055, T(sx * 0.27 + 0.05, 2.12, 0.73), M("shine", "#ffffff", 0.3, emit="#ffffff", es=0.6), root, segs=6)
        sphere(f"SkCheek{sx}", 0.12, T(sx * 0.47, 1.83, 0.55), M("cheek", "#ffb0c0", 0.7), root, scale=(1, 0.4, 0.6), segs=8)
        r6.tri(f"SkEar{sx}", 0.36, 0.7, 0.12, T(sx * 0.78, 2.15, 0.0), snow2, root, rot=(0, 0, -sx * 70))
        if arms_up:
            sphere(f"SkArm{sx}", 0.24, T(sx * 0.82, 1.55, 0.15), snow2, root, scale=(0.9, 1.2, 0.9), segs=8)
        else:
            sphere(f"SkArm{sx}", 0.24, T(sx * 0.82, 0.95, 0.2), snow2, root, scale=(0.9, 1.2, 0.9), segs=8)
    for k in range(5):   # the smile
        a = math.radians(-50 + k * 25)
        sphere(f"SkSmile{k}", 0.045, T(math.sin(a) * 0.2, 1.72 - math.cos(a) * 0.06 + 0.06, 0.69), INK(), root, segs=6)
    if shade:
        bs.cone("SkShade", 0.85, 0.5, 0.95, (0, 2.85, 0.0), M("shade_cream", "#f4e2b8", 0.8), root, segs=14)
        for k in range(14):
            a = 2 * math.pi * k / 14
            sphere(f"SkFringe{k}", 0.06, T(math.sin(a) * 0.86, 2.36, math.cos(a) * 0.86), M("fringe", "#d4a84a", 0.7), root, segs=6)
    else:
        hm = M("sneak_hat_" + hat.lstrip("#"), hat, 0.85)
        bs.cone("SkHat", 0.62, 0.06, 1.1, (0, 2.85, -0.05), hm, root, segs=12).rotation_euler = (math.radians(-14), math.radians(10), 0)
        torus("SkHatBand", 0.6, 0.12, T(0, 2.4, -0.02), M("hatband", "#ffffff", 0.8), root, rot=(0, 0, 0), segs=(16, 5))
        sphere("SkPom", 0.2, T(0.18, 3.42, -0.25), M("hatband", "#ffffff", 0.8), root, segs=8)
    if sack:
        sk = M("sack", "#9a6a3e", 0.9)
        sphere("SkSack", 0.55, T(-0.55, 1.2, -0.75), sk, root, scale=(0.85, 0.8, 1.0), segs=10)
        C("SkSackNeck", 0.16, 0.4, (-0.5, 1.75, -0.6), sk, root, segs=8)
        torus("SkSackTie", 0.17, 0.05, T(-0.5, 1.75, -0.6), M("tie", "#d42f3a", 0.6), root, segs=(12, 4))


def big_cold_body(root):
    """The Big Cold: a giant grumpy (not scary) snowman ~33 tall, facing +z, origin on the ground. Built from the
    stolen Christmas: bulbs, ribbon boxes and a wreath stuck in its snow. Icy-blue snow, navy coal eyes, a carrot nose."""
    snow, snow2 = M("bc_snow", "#dceaff", 0.75), M("bc_snow2", "#c4d8f4", 0.75)
    sphere("BCBase", 9.0, T(0, 8.0, 0), snow, root, scale=(1, 0.9, 1), segs=24)
    sphere("BCMid", 6.6, T(0, 19.0, 0), snow, root, segs=24)
    sphere("BCHead", 4.7, T(0, 27.8, 0), snow, root, segs=24)
    for k in range(5):   # snow lumps so the balls read as packed snow
        a = k * 1.3
        sphere(f"BCLump{k}", 1.8, T(math.sin(a) * 8.0, 6.0 + (k % 3) * 2.0, math.cos(a) * 8.0), snow2, root, segs=10)
    coal = M("bc_coal", "#1a2140", 0.3)
    for sx in (-1, 1):
        sphere(f"BCEye{sx}", 0.75, T(sx * 1.7, 29.0, 4.15), coal, root, scale=(1, 0.6, 1.15), segs=12)
        sphere(f"BCEyeShine{sx}", 0.2, T(sx * 1.7 + 0.25, 29.35, 4.55), M("shine", "#ffffff", 0.3, emit="#ffffff", es=0.6), root, segs=6)
        B(f"BCBrow{sx}", (1.9, 0.4, 0.4), (sx * 1.8, 30.3, 4.05), coal, root, bevel=0.1, rot=(0, 0, sx * 14))
    for k in range(5):   # a pouty little mouth
        a = math.radians(-40 + k * 20)
        sphere(f"BCMouth{k}", 0.3, T(math.sin(a) * 1.3, 26.1 + math.cos(a) * 0.35, 4.4), coal, root, segs=8)
    nose = bs.cone("BCNose", 0.7, 0.05, 3.2, (0, 0, 0), M("carrot", "#ff8a2a", 0.6), root, segs=10)
    nose.rotation_euler = (math.radians(-90), 0, 0)
    nose.location = T(0, 27.9, 6.2)
    torus("BCScarf", 5.0, 1.0, T(0, 24.2, 0), M("bc_scarf", "#3a7ad8", 0.85), root, rot=(0, 0, 0), segs=(28, 8))
    B("BCScarfTail", (1.8, 5.0, 0.8), (2.8, 21.4, 4.6), M("bc_scarf", "#3a7ad8", 0.85), root, bevel=0.2, rot=(10, 0, -12))
    stick = M("bc_stick", "#5a3a22", 0.9)
    for sx in (-1, 1):   # stick arms (up and out), twig ends
        B(f"BCArm{sx}", (11.0, 0.7, 0.7), (sx * 11.0, 21.5, 0.5), stick, root, bevel=0.1, rot=(0, 0, sx * 28))
        B(f"BCTwig{sx}", (2.6, 0.45, 0.45), (sx * 15.8, 25.4, 0.5), stick, root, bevel=0.1, rot=(0, 0, sx * 70))
    # the stolen Christmas stuck in it: bulbs, gifts, a wreath, a candy-cane stripe stick
    rnd = random.Random(9)
    for i in range(36):
        ball = (0, 8.0, 0, 9.0, 0.9) if i < 18 else (0, 19.0, 0, 6.6, 1.0)
        a = rnd.uniform(-1.3, 1.3)
        e = rnd.uniform(-0.6, 0.7)
        cx, cy, cz, r, sq = ball
        p = (cx + math.sin(a) * math.cos(e) * r * 0.98, cy + math.sin(e) * r * sq * 0.98, cz + math.cos(a) * math.cos(e) * r * 0.98)
        bs.bulb(f"BCBulb{i}", p, BULBS[i % len(BULBS)], root, r=0.42)
    for i, (a, e, col, rib) in enumerate(((0.5, 0.2, "#d42f3a", "#ffd34d"), (-0.7, -0.1, "#2f8a4a", "#f2f2f2"), (0.1, -0.45, "#3a7ad8", "#ffd34d"),
                                          (-0.2, 0.45, "#9a4ad8", "#ffd34d"))):
        p = (math.sin(a) * 8.4, 8.0 + math.sin(e) * 8.0, math.cos(a) * 8.4)
        bs.ribbon_box(root, f"BCGift{i}", 2.0, 1.8, 2.0, (p[0], p[1] - 0.9, p[2]), col, rib)
    torus("BCWreath", 1.6, 0.5, T(-3.0, 20.0, 5.8), M("wreath", "#2e6e44", 0.8), root, rot=(70, -25, 0), segs=(18, 6))
    for k in range(6):
        sphere(f"BCSnowCap{k}", 1.2, T(math.sin(k) * 3.0, 32.0, math.cos(k) * 2.0), M("bc_frost", "#f4fbff", 0.5, emit="#cfe8ff", es=0.3), root, segs=8)


def props(only=None):
    def sneak(root):
        sneak_body(root)

    def sneak2(root):
        sneak_body(root, hat="#2fb0a8", sack=False, arms_up=True)

    def sneak_shade(root):
        sneak_body(root, sack=False, shade=True)

    def sneak_burrito(root):
        """A Sneakling rolled up in a string of tree lights like a burrito: lying along x (rolls round x), head out at +x."""
        wrap = M("burrito_wrap", "#2f6a4a", 0.8)
        cyl("BuRoll", 0.75, 2.0, T(-0.2, 0.75, 0), wrap, root, axis="X", segs=16, bevel=0.0)
        for i in range(5):   # the light string coiled round the roll
            x = -1.0 + i * 0.4
            for k in range(8):
                a = 2 * math.pi * k / 8 + i * 0.6
                bs.bulb(f"BuB{i}_{k}", (x, 0.75 + math.sin(a) * 0.8, math.cos(a) * 0.8), BULBS[(i + k) % len(BULBS)], root, r=0.13)
        snow = M("sneak", "#eef6ff", 0.7)
        sphere("BuHead", 0.6, T(1.15, 0.8, 0), snow, root, segs=14)
        for sz in (-1, 1):
            sphere(f"BuEye{sz}", 0.13, T(1.62, 0.9, sz * 0.22), M("sneak_eye", "#1a2140", 0.2), root, scale=(0.6, 0.9, 1.15), segs=8)
            r6.tri(f"BuEar{sz}", 0.3, 0.55, 0.1, T(1.15, 1.25, sz * 0.6), M("sneak_shade", "#d4e4f6", 0.7), root, rot=(sz * 60, 90, 0))
        sphere("BuMouth", 0.08, T(1.72, 0.66, 0), INK(), root, segs=6)
        sphere("BuFoot", 0.3, T(-1.35, 0.6, 0), snow, root, scale=(0.8, 1, 1), segs=8)

    def fire(root):
        """Logs + flames (emissive), centre of the hearth at the origin; ~2.6 tall."""
        log = M("log", "#6a4a32", 0.9)
        for k, a in enumerate((25, -25)):
            B(f"Log{k}", (2.8, 0.5, 0.5), (0, 0.3 + k * 0.3, 0), log, root, bevel=0.15, rot=(0, a, 0))
        for k, (x, z, h, r, col, emit) in enumerate(((0.0, 0.0, 2.4, 0.75, "#ffb030", "#ff8a10"), (-0.6, 0.1, 1.7, 0.55, "#ffd060", "#ffb020"),
                                                     (0.6, -0.1, 1.9, 0.55, "#ff7a2a", "#ff5a10"), (0.0, 0.25, 1.2, 0.45, "#fff0a0", "#ffe070"))):
            bs.cone(f"Flame{k}", r, 0.04, h, (x, 0.55 + h / 2, z), M(f"flame{k}", col, 0.4, emit=emit, es=6.0), root, segs=8)
        for k in range(6):
            sphere(f"Ember{k}", 0.12, T(-1.0 + k * 0.4, 0.12, 0.4 - (k % 2) * 0.6), M("ember", "#ff6a20", 0.5, emit="#ff4a10", es=4.0), root, segs=6)

    def embers(root):
        """A dead fire: logs + a few dim embers (after the Big Cold breathes on it)."""
        log = M("log_cold", "#4a3a32", 0.9)
        for k, a in enumerate((25, -25)):
            B(f"Log{k}", (2.8, 0.5, 0.5), (0, 0.3 + k * 0.3, 0), log, root, bevel=0.15, rot=(0, a, 0))
        for k in range(4):
            sphere(f"Ice{k}", 0.2, T(-0.8 + k * 0.5, 0.75, 0.2), M("icebit", "#cfe8ff", 0.2, emit="#9fd0ff", es=0.6), root, segs=6)

    def tree_lights(root, band, on=True):
        pts = tree_bulbs()
        for i, p in enumerate(pts):
            if band is not None and i % 3 != band:
                continue
            if on:
                bs.bulb(f"TB{i}", p, BULBS[i % len(BULBS)] if i % 3 else "#ffd36a", root, r=0.18)
            else:
                sphere(f"TBo{i}", 0.15, T(*p), M("bulb_off", "#6a7080", 0.4), root, segs=6)

    def strand(root):
        """A loose string of tree lights lying in waves on the floor, ~6 long along x, origin at its middle."""
        for i in range(24):
            x = -3.0 + i * 0.26
            bs.bulb(f"SB{i}", (x, 0.15 + abs(math.sin(i * 0.5)) * 0.25, math.sin(i * 0.7) * 0.6), BULBS[i % len(BULBS)], root, r=0.15)

    def couch(root):
        """Deep green couch with red pillows, facing +z, origin on the floor under its middle; seat top y 2.1, 7.6 wide."""
        fab, fab2 = M("couch", "#2f6a4a", 0.85), M("couch2", "#285c40", 0.85)
        B("CBase", (7.6, 1.3, 3.2), (0, 0.95, 0), fab2, root, bevel=0.2)
        for k in range(3):
            B(f"CSeat{k}", (2.3, 0.55, 2.7), (-2.4 + k * 2.4, 1.85, 0.2), fab, root, bevel=0.22)
        B("CBack", (7.6, 2.8, 0.9), (0, 2.6, -1.3), fab2, root, bevel=0.25)
        for k in range(3):
            B(f"CBackCush{k}", (2.3, 1.9, 0.6), (-2.4 + k * 2.4, 3.05, -0.75), fab, root, bevel=0.22)
        for sx in (-1, 1):
            B(f"CArm{sx}", (0.8, 2.4, 3.2), (sx * 3.6, 1.6, 0), fab2, root, bevel=0.3)
            B(f"CPillow{sx}", (1.3, 1.3, 0.5), (sx * 2.55, 2.8, -0.35), M("pillow_red", "#c0352e", 0.85), root, bevel=0.25, rot=(0, 0, sx * 12))
            for sz in (-1, 1):
                B(f"CLeg{sx}{sz}", (0.3, 0.3, 0.3), (sx * 3.5, 0.15, sz * 1.3), M("legwood", "#4a2e1a", 0.6), root, bevel=0.05)
        B("CThrow", (1.8, 0.1, 2.9), (2.4, 2.18, 0.25), M("throw_w", "#f4efe6", 0.9), root, bevel=0.04)

    def lampshade(root):
        """Our lampshade (cream, gold fringe), origin at its bottom centre; 1.2 tall."""
        bs.cone("Shade", 1.1, 0.65, 1.2, (0, 0.6, 0), M("shade_cream", "#f4e2b8", 0.8, emit="#ffd08a", es=0.5), root, segs=16)
        for k in range(16):
            a = 2 * math.pi * k / 16
            sphere(f"Fringe{k}", 0.07, T(math.sin(a) * 1.1, 0.02, math.cos(a) * 1.1), M("fringe", "#d4a84a", 0.7), root, segs=6)
        sphere("ShadeBulb", 0.3, T(0, 0.35, 0), M("bulb_warm", "#ffd36a", 0.3, emit="#ffc04a", es=3.0), root, segs=8)

    def presents(root):
        """Our presents pile (three boxes), origin on the floor under its middle."""
        bs.ribbon_box(root, "P0", 1.6, 1.3, 1.6, (-0.8, 0, 0), "#d42f3a", "#ffd34d")
        bs.ribbon_box(root, "P1", 1.3, 1.0, 1.3, (0.9, 0, 0.3), "#2f8a4a", "#f2f2f2")
        bs.ribbon_box(root, "P2", 1.0, 0.9, 1.0, (0.0, 1.3, 0.0), "#3a7ad8", "#ffd34d")

    def present(root):
        bs.ribbon_box(root, "P", 1.2, 1.0, 1.2, (0, 0, 0), "#d42f3a", "#ffd34d")

    def present_g(root):
        bs.ribbon_box(root, "P", 1.0, 1.0, 1.0, (0, 0, 0), "#2f8a4a", "#f2f2f2")

    def blanket(root):
        """A patchwork quilt lying flat (4 x 3), origin under its middle."""
        cols = ["#d42f3a", "#f4efe6", "#2f8a4a", "#e9b23c"]
        for i in range(4):
            for j in range(3):
                c = cols[(i + j) % 4]
                B(f"Q{i}{j}", (1.0, 0.18, 1.0), (-1.5 + i, 0.09, -1.0 + j), M("quilt_" + c.lstrip("#"), c, 0.9), root, bevel=0.04)

    def blanket_tuck(root):
        """The quilt tucked round a kid's feet: a soft ring (inner r 0.9), origin on the floor at the middle."""
        cols = ["#d42f3a", "#f4efe6", "#2f8a4a", "#e9b23c"]
        for k in range(10):
            a = 2 * math.pi * k / 10
            c = cols[k % 4]
            sphere(f"T{k}", 0.62, T(math.sin(a) * 1.25, 0.42, math.cos(a) * 1.25), M("quilt_" + c.lstrip("#"), c, 0.9), root, scale=(1.1, 1.0, 0.75), segs=10)

    def fort(root):
        """Blokko's attic blanket fort: two chairs, a draped blanket roof, pillows, a string of lights; ~5 wide, opens +z."""
        wood = M("fortwood", "#b07a48", 0.7)
        for sx in (-1, 1):
            B(f"FChair{sx}", (1.6, 0.3, 1.6), (sx * 2.4, 1.8, -0.6), wood, root, bevel=0.05)
            B(f"FChairBack{sx}", (1.6, 2.2, 0.3), (sx * 2.4, 3.0, -1.35), wood, root, bevel=0.05)
            for dx in (-0.6, 0.6):
                B(f"FChairLeg{sx}{dx}", (0.25, 1.7, 0.25), (sx * 2.4 + dx, 0.85, -0.6), wood, root, bevel=0.03)
        quilt = M("fortquilt", "#3a7ad8", 0.9)
        B("FRoof", (6.2, 0.15, 3.4), (0, 4.15, -0.6), quilt, root, bevel=0.06)
        for sx in (-1, 1):
            B(f"FDrape{sx}", (0.15, 3.0, 3.4), (sx * 3.1, 2.7, -0.6), quilt, root, bevel=0.06, rot=(0, 0, sx * 6))
        B("FBack", (6.2, 4.0, 0.15), (0, 2.1, -2.3), M("fortquilt2", "#e9b23c", 0.9), root, bevel=0.06)
        for k, (x, col) in enumerate(((-1.6, "#f4efe6"), (0.0, "#d42f3a"), (1.6, "#2f8a4a"))):
            B(f"FPillow{k}", (1.4, 0.7, 1.4), (x, 0.35, -0.8), M("fpillow_" + col.lstrip("#"), col, 0.85), root, bevel=0.25)
        bs.strand(root, "FLights", (-3.1, 4.3, 1.1), (3.1, 4.3, 1.1), sag=0.5, step=0.45, r=0.1)

    def frost_wall(root):
        """Frost creeping up a wall: an icy panel (12 wide, ~8 tall) with a jagged top and crystal spikes, facing +z,
        origin at its bottom middle. Key it up out of the floor."""
        ice, ice2 = M("frost", "#e4f2ff", 0.3, emit="#bfe2ff", es=0.35), M("frost2", "#cfe6ff", 0.25, emit="#9fd0ff", es=0.5)
        rnd = random.Random(5)
        for i in range(12):
            h = rnd.uniform(4.0, 8.0)
            B(f"FW{i}", (1.05, h, 0.12), (-5.5 + i, h / 2, 0), ice if i % 2 else ice2, root, bevel=0.0)
            r6.tri(f"FWTip{i}", 1.0, 1.0, 0.12, T(-5.5 + i, h + 0.5, 0), ice2, root)
        for i in range(10):
            sphere(f"FWC{i}", rnd.uniform(0.3, 0.6), T(rnd.uniform(-5.5, 5.5), rnd.uniform(0.5, 6.0), 0.12), ice2, root, scale=(1, 1, 0.3), segs=6)

    def frost_win(root):
        """A frosted window pane (5 x 6): pale ice from the edges in, facing +z, origin at its middle."""
        ice, ice2 = M("frost", "#e4f2ff", 0.3, emit="#bfe2ff", es=0.35), M("frost2", "#cfe6ff", 0.25, emit="#9fd0ff", es=0.5)
        B("FrPane", (5.0, 6.0, 0.05), (0, 0, 0), M("frostpane", "#b8d4ee", 0.3, emit="#8fb8e0", es=0.25), root, bevel=0.0)
        rnd = random.Random(8)
        for i in range(22):
            ex = rnd.choice((-1, 1))
            x = ex * rnd.uniform(1.6, 2.4)
            y = rnd.uniform(-2.8, 2.8)
            if i % 2:
                x, y = rnd.uniform(-2.4, 2.4), ex * rnd.uniform(2.0, 2.9)
            sphere(f"FrC{i}", rnd.uniform(0.35, 0.7), T(x, y, 0.04), ice if i % 3 else ice2, root, scale=(1, 1, 0.2), segs=8)

    def heart(root):
        """A glowing heart drawn on a frosty window (1.6 wide), facing +z, origin at its middle."""
        heart_shape(root, "H", 1.6, (0, 0, 0), M("heart", "#ff8aa0", 0.4, emit="#ff5a7a", es=3.0))

    def big_cold(root):
        big_cold_body(root)

    def snowman(root):
        """The Big Cold, shrunk to one normal snowman (~6.4 tall) wearing our lampshade; facing +z."""
        snow = M("sm_snow", "#eef6ff", 0.8)
        sphere("SmBase", 1.7, T(0, 1.55, 0), snow, root, segs=16)
        sphere("SmMid", 1.25, T(0, 3.75, 0), snow, root, segs=16)
        sphere("SmHead", 0.9, T(0, 5.35, 0), snow, root, segs=16)
        for sx in (-1, 1):
            sphere(f"SmEye{sx}", 0.13, T(sx * 0.32, 5.55, 0.82), M("bc_coal", "#1a2140", 0.3), root, segs=8)
            B(f"SmArm{sx}", (1.8, 0.14, 0.14), (sx * 2.0, 4.2, 0), M("bc_stick", "#5a3a22", 0.9), root, bevel=0.03, rot=(0, 0, sx * 25))
        for k in range(5):
            a = math.radians(-50 + k * 25)
            sphere(f"SmSmile{k}", 0.07, T(math.sin(a) * 0.35, 5.1 - math.cos(a) * 0.12 + 0.12, 0.85), M("bc_coal", "#1a2140", 0.3), root, segs=6)
        nose = bs.cone("SmNose", 0.16, 0.02, 0.8, (0, 0, 0), M("carrot", "#ff8a2a", 0.6), root, segs=8)
        nose.rotation_euler = (math.radians(-90), 0, 0)
        nose.location = T(0, 5.35, 1.25)
        torus("SmScarf", 0.95, 0.22, T(0, 4.55, 0), M("bc_scarf", "#3a7ad8", 0.85), root, segs=(18, 6))
        bs.cone("SmShade", 0.95, 0.6, 1.0, (0, 6.55, 0), M("shade_cream", "#f4e2b8", 0.8), root, segs=14)
        for k in range(14):
            a = 2 * math.pi * k / 14
            sphere(f"SmFringe{k}", 0.06, T(math.sin(a) * 0.95, 6.06, math.cos(a) * 0.95), M("fringe", "#d4a84a", 0.7), root, segs=6)

    def puddle(root):
        """Melt water + slush where the Big Cold stood (r ~9), flat, origin at its middle."""
        C("Pud", 9.0, 0.06, (0, 0.03, 0), M("puddle", "#9fc8f0", 0.05, 0.1, emit="#6a9ad8", es=0.3), root, segs=32, bevel=0.0)
        rnd = random.Random(2)
        for i in range(10):
            a = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(3, 8)
            sphere(f"Slush{i}", rnd.uniform(0.8, 1.6), T(math.sin(a) * d, 0.1, math.cos(a) * d), M("sm_snow", "#eef6ff", 0.8), root, scale=(1, 1, 0.3), segs=8)

    def win_glow(root):
        """Lit panels for a street house's five front windows (template HWIN), facing +z; place at the house front."""
        for (cx, cy, w, h) in HWIN:
            B(f"WinLit{cx}{cy}", (w * 0.98, h * 0.98, 0.05), (cx, cy, 0.3), LIT(), root, bevel=0.0)

    def bh_glow(root):
        """Lit panels for Blokko's house's five front windows (BWIN), facing +z; place at (0, 0, -6)."""
        for (cx, cy, w, h) in BWIN:
            B(f"WinLit{cx}{cy}", (w * 0.98, h * 0.98, 0.05), (cx, cy, 0.32), M("bh_lit", "#ffe8b0", 0.4, emit="#ffc060", es=3.2), root, bevel=0.0)

    def bh_hearts(root):
        """A glowing heart on each of Blokko's front windows (BWIN), facing +z; place at (0, 0, -6)."""
        for (cx, cy, w, h) in BWIN:
            heart_shape(root, f"BHH{cx}{cy}", 1.4, (cx, cy, 0.38), M("heart", "#ff8aa0", 0.4, emit="#ff5a7a", es=3.0))

    def bh_roof(root):
        """Blokko's roof (gable along x, snow, the chimney, eave lights); origin at the top of the walls (0, 13, -13)
        in the house, so place it at (0, 13, -13)."""
        roof, snow = M("roof_d", "#5a3a3a", 0.8), SNOW()
        for sx in (-1, 1):
            B(f"Roof{sx}", (19.6, 0.7, 9.6), (0, 2.9, sx * 3.85), roof, root, bevel=0.0, rot=(sx * 36, 0, 0))
            B(f"RoofSnow{sx}", (19.8, 0.55, 9.3), (0, 3.4, sx * 3.75), snow, root, bevel=0.0, rot=(sx * 36, 0, 0))
        B("Gable", (17.6, 5.4, 0.3), (0, 2.6, 6.85), M("siding", "#4f7aa0", 0.8), root, bevel=0.0)
        B("GableWin", (2.2, 2.2, 0.2), (0, 2.7, 7.0), DARKGLASS(), root, bevel=0.0)
        B("GableWinF", (2.6, 2.6, 0.15), (0, 2.7, 6.95), TRIM(), root, bevel=0.03)
        B("Chimney", (2.4, 7.0, 2.4), (-5.0, 5.0, 1.0), M("brick", "#a8553e", 0.8), root, bevel=0.06)
        B("ChimneyCap", (2.9, 0.5, 2.9), (-5.0, 8.7, 1.0), M("brick_d", "#8a4030", 0.8), root, bevel=0.06)
        B("ChimneySnow", (2.8, 0.4, 2.8), (-5.0, 9.05, 1.0), snow, root, bevel=0.1)
        B("ChimneyHole", (1.6, 0.1, 1.6), (-5.0, 9.27, 1.0), M("firebox", "#2a1e18", 0.95), root, bevel=0.0)
        bs.strand(root, "Eave", (-9.6, -0.2, 7.3), (9.6, -0.2, 7.3), sag=0.5, step=0.8, r=0.15)
        for k in range(10):
            r6.tri(f"Icicle{k}", 0.3, 0.9, 0.2, T(-8.6 + k * 1.9, -0.8, 7.2), M("icicle", "#e4f4ff", 0.2, emit="#bfe2ff", es=0.4), root, rot=(0, 0, 180))

    def win_dress(root):
        """Outside dressing round a friend's bedroom window (opening 5 x 5.6): a lights frame, a snowy sill, falling
        snow caught on the frame; facing -z (towards a camera outside the house), origin at the window middle."""
        for nm, p0, p1 in (("T", (-2.9, 3.0, -0.75), (2.9, 3.0, -0.75)), ("L", (-2.9, -2.9, -0.75), (-2.9, 3.0, -0.75)),
                           ("R", (2.9, -2.9, -0.75), (2.9, 3.0, -0.75))):
            bs.strand(root, "WD" + nm, p0, p1, sag=0.0, step=0.5, r=0.11)
        B("WDSill", (6.4, 0.5, 1.0), (0, -3.15, -0.9), SNOW(), root, bevel=0.12)
        for k in range(4):
            bs.mound(root, f"WDSnow{k}", -2.4 + k * 1.6, -0.9, 0.5, y=-2.9, flat=0.5)

    def walkie(root):
        """A walkie-talkie, grip at the origin (held in the hand), antenna up (+y)."""
        B("WBody", (0.5, 1.1, 0.3), (0, 0.3, 0), M("walkie", "#e9b23c", 0.5), root, bevel=0.08)
        C("WAnt", 0.05, 0.8, (0.14, 1.2, 0), INK(), root, segs=6)
        sphere("WLed", 0.06, T(-0.12, 0.75, 0.16), M("led", "#7aff6a", 0.3, emit="#5aff4a", es=3.0), root, segs=6)
        B("WGrille", (0.34, 0.34, 0.02), (0, 0.2, 0.16), INK(), root, bevel=0.0)

    def cookie_tin(root):
        """Dad's cookie tin (round, red with a star), lid off showing cookies; origin at the grip (centre)."""
        C("Tin", 0.7, 0.5, (0, 0, 0), M("tin_red", "#c0352e", 0.35, 0.5), root, segs=16)
        star("TinStar", 0.35, 0.15, 0.04, T(0, 0, 0.71), M("signstar", "#ffd34d", 0.5), root, rot=(90, 0, 0))
        for k in range(5):
            a = 2 * math.pi * k / 5
            C(f"TinCookie{k}", 0.2, 0.08, (math.sin(a) * 0.35, 0.28, math.cos(a) * 0.35), M("cookie", "#c9864a", 0.8), root, segs=10, bevel=0.0)

    # ---- Home Alone nod (kid-safe slapstick traps the HOUSE sets during the Sneakling invasion)
    def bucket(root):
        """A tin pail held UPSIDE DOWN (open rim at the origin, closed bottom up at y 1.5): drops over a Sneakling's
        head. Rim radius 0.95, so it swallows the head down to the eyes."""
        tin = M("bucket_metal", "#b9c2cc", 0.35, 0.8)
        C("BkBody", 0.95, 1.5, (0, 0.75, 0), tin, root, segs=24, bevel=0.03, r2=0.72)
        for k, y in enumerate((0.35, 1.15)):
            torus(f"BkRib{k}", 0.95 - y * 0.15, 0.05, T(0, y, 0), tin, root, segs=(24, 5))
        torus("BkRim", 0.95, 0.07, T(0, 0.02, 0), M("bucket_rim", "#8e98a4", 0.3, 0.9), root, segs=(28, 6))
        torus("BkHandle", 0.9, 0.04, T(0, 0.1, 0), M("iron", "#2f3640", 0.5, 0.5), root, rot=(0, 0, 90), segs=(24, 4))

    def paint_swing(root):
        """A paint can on a rope hung from the ceiling (living room ceiling y 16): origin = the knot at the top (pivot),
        the can hangs 13 below it (key the prop's rot z to swing it). Red paint drips round the lid."""
        L = 12.5
        C("PsRope", 0.06, L, (0, -L / 2, 0), M("rope", "#c9a46a", 0.9), root, segs=8, bevel=0.0)
        C("PsHook", 0.25, 0.15, (0, 0.0, 0), M("iron", "#2f3640", 0.5, 0.5), root, segs=10, bevel=0.0)
        y = -L - 0.55
        C("PsCan", 0.6, 1.0, (0, y, 0), M("paintcan_metal", "#c8ced6", 0.3, 0.8), root, segs=24, bevel=0.04)
        C("PsLabel", 0.615, 0.55, (0, y - 0.05, 0), M("paint_label", "#3a7ad8", 0.5), root, segs=24, bevel=0.0)
        C("PsLid", 0.62, 0.08, (0, y + 0.52, 0), M("paint_red", "#d42f3a", 0.25), root, segs=24, bevel=0.02)
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            C(f"PsDrip{k}", 0.08, 0.35 + (k % 3) * 0.12, (math.sin(a) * 0.6, y + 0.35 - (k % 3) * 0.06, math.cos(a) * 0.6),
              M("paint_red", "#d42f3a", 0.25), root, segs=6, bevel=0.0)
        torus("PsBail", 0.62, 0.035, T(0, y + 0.5, 0), M("iron", "#2f3640", 0.5, 0.5), root, rot=(0, 0, 90), segs=(20, 4))

    def marbles(root):
        """Marbles + two toy cars scattered on the floor (about 4 x 3), origin under the middle."""
        rnd = random.Random(31)
        cols = ["#ff5a4a", "#4ad0ff", "#7aff7a", "#ffcf5a", "#c87aff", "#ffffff"]
        for i in range(26):
            x, z = rnd.uniform(-2.0, 2.0), rnd.uniform(-1.4, 1.4)
            c = cols[i % len(cols)]
            sphere(f"Mb{i}", 0.17, T(x, 0.17, z), M("marble_" + c.lstrip("#"), c, 0.08, emit=c, es=0.15), root, segs=12)
        for k, (x, z, a, c) in enumerate(((-1.3, 0.6, 30, "#d42f3a"), (1.2, -0.5, -55, "#3a7ad8"))):
            car(root, f"Car{k}", x, z, a, c)

    def car(root, nm, x, z, a, c):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        P = lambda dx, dy, dz: (x + dx * ca + dz * sa, dy, z - dx * sa + dz * ca)  # noqa: E731
        B(nm + "Body", (1.1, 0.3, 0.55), P(0, 0.3, 0), M("toycar_" + c.lstrip("#"), c, 0.25), root, bevel=0.08, rot=(0, a, 0))
        B(nm + "Cab", (0.55, 0.25, 0.48), P(-0.05, 0.55, 0), M("toycar_glass", "#9fd8ff", 0.1, emit="#6ab8ff", es=0.2), root, bevel=0.06, rot=(0, a, 0))
        for sx in (-1, 1):
            for sz in (-1, 1):
                C(f"{nm}W{sx}{sz}", 0.14, 0.1, P(sx * 0.35, 0.14, sz * 0.3), INK(), root, segs=10, bevel=0.0)

    def toy_car(root):
        """One toy car (rolls along +x), origin on the floor under it."""
        car(root, "TC", 0, 0, 0, "#d42f3a")

    items = {"sneak": sneak, "sneak2": sneak2, "sneak_shade": sneak_shade, "sneak_burrito": sneak_burrito, "fire": fire, "embers": embers,
             "tree_on_a": lambda r: tree_lights(r, 0), "tree_on_b": lambda r: tree_lights(r, 1), "tree_on_c": lambda r: tree_lights(r, 2),
             "tree_off": lambda r: tree_lights(r, None, on=False), "strand": strand, "couch": couch, "lampshade": lampshade,
             "presents": presents, "present": present, "present_g": present_g, "blanket": blanket, "blanket_tuck": blanket_tuck, "fort": fort,
             "frost_wall": frost_wall, "frost_win": frost_win, "heart": heart, "big_cold": big_cold, "snowman": snowman, "puddle": puddle,
             "win_glow": win_glow, "bh_glow": bh_glow, "bh_hearts": bh_hearts, "bh_roof": bh_roof, "win_dress": win_dress, "walkie": walkie,
             "cookie_tin": cookie_tin, "bucket": bucket, "paint_swing": paint_swing, "marbles": marbles, "toy_car": toy_car}
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = lambda k: not only or k in only  # noqa: E731
    if want("props"):
        props()
    for k, fn in (("living", living), ("street", street)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:22s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
