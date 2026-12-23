"""Set + story props for "In This Town, the Lightest House Gets Blown Away" (New Year's Eve, Roblox style, original,
no logos; the only words are real-font Inter Black text: the scale's LIGHTEST / HEAVIEST zones, the doormat and the
bakery's sidewalk sign).

    python3 blender/build_lightest.py                 # everything (bpy as a module, or blender -b --factory-startup -P ...)
    python3 blender/build_lightest.py -- town         # only the set
    python3 blender/build_lightest.py -- scale needle # only some props

Built by REUSE (owner, Dec 22): the town kit (build_p1v4: building, lamp, window_grid), the Small Box snow kit
(build_sbx: pine, mound, mountain, strand, cone) and the Short King crown. Interiors are reused as they are
(house/living = our house, ggd/room = the bakery basement, p1v4/room_theo = Mr. Fig's room, king/square = school).

Set (assets/lightest/town.glb): one snowy street on New Year's Eve. Road along x (z 12..24, centre 18), sidewalks
z 9..12 and 24..27, lamps on both kerbs every 19 studs (x = +-9.5, +-28.5, +-47.5, +-66.5; bulb y ~8.4) with strings of
bulbs across the road. North side: five EMPTY lots for the story houses (props, front wall z ~2) at x -38 (bakery),
-19 (Mr. Fig), 0 (ours), 19 (Milo), 38 (the mayor); each lot has a path to the sidewalk (x +-1.6 round the lot
centre), a picket fence at z 7.5 with a gate gap. Fixed houses on the north row at x +-57 and +-76, a fixed row on the
south side (front wall z 33, facing -z) at x -57..57 every 19. Pines behind (z -20..-45), white hills at z ~-130 and
mountains at z ~-260 (the giant can peek over the hills). The weighing field: east end, x 80..150 (flat snow, no
houses); the scale (prop) stands at (104, 0, -6) facing +z (towards the camera), the giant kneels behind it.

Props (assets/lightest/<prop>.glb), Three.js coordinates, face +z, origin on the ground under the middle unless noted:
  tiny_house   our house: 11 x 9 footprint, walls 7, gable ridge along z at y 10.5; door OPENING x -3 (2.4 x 4.8; the
               door is the door_leaf prop, hinge at (-4.2, 0.2, 4.55)), window OPENING x 1.2..4.4, y 2.6..5.4 (front
               wall z 4.5; win_leaf props hinge at x 1.2 / 4.4), hollow lit interior (floor y 0.2), chimney x -3.2,
               z -1.2, top y 13 (open, the mayor goes in), snow on the roof, lights along the eaves.
  bakery       12 x 10, flat roof (parapet top y 9.6), awning, lit display window with loaves, a big loaf on the roof.
  fig_house    10 x 9, purple, gable ridge y 10, dark windows, round attic window, door built in (closed).
  milo_house   10 x 9, green, door OPENING x -2.6 (2.4 x 4.8, door_leaf hinge (-3.8, 0.2, 4.55)), lit windows,
               a sill on the right window (x 2.4, y 2.6, z 4.8) where a prop can sit.
  mayor_house  14 x 11, grey stone, flat roof + cornice (y 11.5), two columns, the front door SUNK: only its top 1.4
               shows above the snow, chimney x 4, z -1.5, top y 16.5 (open).
  old_house    10 x 9, the legend's weathered grey house (dark windows).
  door_leaf    2.4 x 4.8 door, origin at the hinge foot (left edge); rot y opens it.
  win_leaf     1.6 x 2.8 window sash, origin at the hinge foot (left edge).
  padlock      chunky gold padlock (~0.9 tall), origin at its centre.
  doormat      4.4 x 1.8 mat, "WELCOME, / EVERYONE" (twist clue), lies flat, origin at its centre.
  bread_sign   sidewalk A-frame chalkboard "BREAD: / NOW 90% / ROCK" (freeze-frame sign), origin on the ground.
  scale        the giant kitchen scale base: 20 x 13 x 16, dial (r 5.2) on the front face, centre (0, 6.4, 8.15):
               red zone + LIGHTEST at the start of the sweep (clockwise angle from up -135..-80), green zone +
               HEAVIEST at +140..+180 (straight down = the bottom). The tray (scale_top) sits on top at y 13.2.
  scale_top    the tray: 22 x 1 x 18 with a rim, origin at its top centre (y 0 = where a house stands).
  needle       red needle, origin at the pivot, points up (+y); prop rot z = -(clockwise angle).
  giant_arm    the giant's forearm hanging from above: a block hand (9 x 8 x 9) at the origin, cuff, navy sleeve up to
               y 46 (keep the top out of frame).
  piano        upright piano 4.6 x 4.4 x 2.2 (lid top y 4.4), on castors.
  bowling_ball r 0.6, origin at the centre (hold it on RightArm).
  bread_loaf   1.3 long loaf, origin at its centre (hold it on RightArm).
  bread_wall   8 x 5.4 wall of stacked old loaves, origin on the floor at the middle of its front.
  soup_tub     clawfoot tub full of soup (6 x 3 x 3), soup surface y 2.3.
  rock_sock    a striped sock stuffed with rocks (lying, 1.6 long).
  cat          the running mascot: a small grey cat sitting, a bandaid on its head (~1.3 tall).
  fry_suit     costume: red fry carton round the torso + gold fry sticks behind the head (actor prop on Torso).
  chef_hat     baker's hat (actor prop on Head).
  mayor_chain  gold chain of office + medallion (actor prop on Torso).
  curtain      red curtain panel 2.6 x 6, origin at its top middle (hangs down; rot x swings the bottom).
"""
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
from r6 import empty, mat, sphere, torus  # noqa: E402
import build_p1v4 as bp  # noqa: E402  (town kit)
import build_sbx as bs  # noqa: E402  (snow kit)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "lightest")
T, B, C = bp.T, bp.B, bp.C
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("lt_" + name, col, rough, metal, emit, es)


SNOW = bs.SNOW
TRIM = lambda: M("trim", "#f6f2ea", 0.6)  # noqa: E731
GOLD = lambda: M("gold", "#efbb3f", 0.3, 0.9)  # noqa: E731
LIT = lambda: M("winlit", "#ffe2a8", 0.4, emit="#ffbf62", es=2.0)  # noqa: E731
DARKGLASS = lambda: M("darkglass", "#22305e", 0.15, 0.1, emit="#1a2a5a", es=0.25)  # noqa: E731
INK = lambda: M("ink", "#1b1c22", 0.6)  # noqa: E731
BRICK = lambda: M("brick", "#a8553e", 0.85)  # noqa: E731
DARK = lambda: M("dark_in", "#120e1c", 0.9)  # noqa: E731


# ------------------------------------------------------------------ helpers
def text(root, body, size, pos, m, rot=(90, 0, 0), extrude=0.04, align="CENTER", name=None):
    """Real-font text (Inter Black, OFL). rot (Blender degrees): (90,0,0) stands it up facing +z (Three); (0,0,0) lies
    flat facing up, reading from +z. pos = Three position of the text's baseline centre."""
    cu = bpy.data.curves.new("TX_" + body[:8], "FONT")
    cu.body = body
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    ob = bpy.data.objects.new(name or ("Text" + body[:10]), cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.rotation_euler = [math.radians(a) for a in rot]
    ob.location = T(*pos)
    ob.parent = root
    return ob


def prism(name, w, rise, d, pos, m, root):
    """Gable triangle (base w along x, apex rise above, thickness d along z), base centre at the Three pos."""
    bm = bmesh.new()
    pts = [(-w / 2, 0.0), (w / 2, 0.0), (0.0, rise)]
    a = [bm.verts.new((x, -d / 2, y)) for x, y in pts]
    b = [bm.verts.new((x, d / 2, y)) for x, y in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = r6._obj(name, bm, m, None, bevel=0, smooth=False)
    ob.location = T(*pos)
    r6._parent_keep(ob, root)
    return ob


def wall(root, nm, x0, x1, y0, y1, z, th, m, holes=()):
    """A wall slab in the x-y plane at depth z with rectangular holes [(hx0, hx1, hy0, hy1)]."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    k = 0
    for xa, xb in zip(xs, xs[1:]):
        if xb - xa < 1e-3:
            continue
        mid = (xa + xb) / 2
        cut = sorted([(h[2], h[3]) for h in holes if h[0] <= mid <= h[1]])
        ys, y = [], y0
        for ha, hb in cut:
            if ha > y:
                ys.append((y, ha))
            y = max(y, hb)
        if y < y1:
            ys.append((y, y1))
        for ya, yb in ys:
            B(f"{nm}{k}", (xb - xa, yb - ya, th), (mid, (ya + yb) / 2, z), m, root, bevel=0.0)
            k += 1


def gable_house(root, nm, w, d, h, rise, body, roof, trim, front_holes=(), side_win=True, snow=True, lights=True, chimney=None):
    """A hollow gable house (ridge along z) centred on the origin: front wall z = d/2. Returns nothing."""
    th = 0.4
    wall(root, nm + "Front", -w / 2, w / 2, 0, h, d / 2 - th / 2, th, body, front_holes)
    B(nm + "Back", (w, h, th), (0, h / 2, -d / 2 + th / 2), body, root, bevel=0.0)
    for sx in (-1, 1):
        B(nm + f"Side{sx}", (th, h, d - 2 * th), (sx * (w / 2 - th / 2), h / 2, 0), body, root, bevel=0.0)
    B(nm + "Floor", (w - 2 * th, 0.2, d - 2 * th), (0, 0.1, 0), M("floor_in", "#a8784e", 0.8), root, bevel=0.0)
    B(nm + "Ceil", (w - 2 * th, 0.2, d - 2 * th), (0, h - 0.1, 0), M("ceil_in", "#efe2c8", 0.9), root, bevel=0.0)
    for sz in (-1, 1):
        prism(nm + f"Gable{sz}", w, rise, th, (0, h, sz * (d / 2 - th / 2)), body, root)
    a = math.degrees(math.atan2(rise, w / 2))
    ov = 0.7
    L = (w / 2 + ov) / math.cos(math.radians(a))
    for sx in (-1, 1):
        cx = sx * (w / 2 + ov) / 2
        cy = h + rise - (w / 2 + ov) / 2 * math.tan(math.radians(a)) + 0.3
        B(nm + f"Roof{sx}", (L, 0.5, d + 1.4), (cx, cy, 0), roof, root, bevel=0.08, rot=(0, sx * a, 0))
        if snow:
            B(nm + f"RoofSnow{sx}", (L * 0.92, 0.35, d + 1.5), (cx * 0.98, cy + 0.42, 0), SNOW(), root, bevel=0.12, rot=(0, sx * a, 0))
    # trim: corner boards, base board, eave strip
    for sx in (-1, 1):
        B(nm + f"Corner{sx}", (0.5, h, 0.5), (sx * (w / 2 - 0.05), h / 2, d / 2 - 0.05), trim, root, bevel=0.05)
    sb = M("stonebase", "#6f6a66", 0.9)
    B(nm + "BaseB", (w + 0.2, 0.5, 0.3), (0, 0.25, -d / 2 - 0.05), sb, root, bevel=0.04)
    for sx in (-1, 1):
        B(nm + f"BaseS{sx}", (0.3, 0.5, d + 0.2), (sx * (w / 2 + 0.05), 0.25, 0), sb, root, bevel=0.04)
    if lights:
        for sx in (-1, 1):
            bs.strand(root, nm + f"Eave{sx}", (sx * 0.2, h + rise - 0.2, d / 2 + 0.75), (sx * (w / 2 + 0.6), h + 0.1, d / 2 + 0.75), sag=0.25, step=0.7, r=0.13)
    if side_win:
        for sx in (-1, 1):
            B(nm + f"SideWin{sx}", (0.1, 2.2, 2.4), (sx * (w / 2 + 0.02), 3.8, 0), DARKGLASS(), root, bevel=0.0)
            B(nm + f"SideWinF{sx}", (0.12, 2.6, 2.8), (sx * (w / 2 + 0.0), 3.8, 0), trim, root, bevel=0.04)
    if chimney:
        cx, cz, top = chimney
        y0 = h - 1.0
        hh = top - y0
        for k, (ox, oz, sx_, sz_) in enumerate(((0, -0.8, 2.2, 0.4), (0, 0.8, 2.2, 0.4), (-0.9, 0, 0.4, 1.2), (0.9, 0, 0.4, 1.2))):
            B(nm + f"Chim{k}", (sx_, hh, sz_), (cx + ox, y0 + hh / 2, cz + oz), BRICK(), root, bevel=0.03)
        B(nm + "ChimIn", (1.4, 0.2, 1.2), (cx, top - 0.6, cz), DARK(), root, bevel=0.0)
        B(nm + "ChimCap", (2.6, 0.3, 2.2), (cx, top + 0.05, cz), M("chimcap", "#6a3a2a", 0.8), root, bevel=0.04)
        for k, (ox, oz) in enumerate(((0, -0.95), (0, 0.95))):
            B(nm + f"ChimCapR{k}", (2.6, 0.3, 0.3), (cx + ox, top + 0.05, cz + oz), M("chimcap", "#6a3a2a", 0.8), root, bevel=0.03)


def door_frame(root, nm, x, w, h, z, trim):
    for sx in (-1, 1):
        B(nm + f"F{sx}", (0.35, h + 0.2, 0.35), (x + sx * (w / 2 + 0.17), h / 2 + 0.1, z), trim, root, bevel=0.04)
    B(nm + "FT", (w + 0.9, 0.35, 0.35), (x, h + 0.25, z), trim, root, bevel=0.04)


def window(root, nm, x0, x1, y0, y1, z, trim, glass=None, bars=True):
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if glass is not None:
        B(nm + "G", (w, h, 0.1), (cx, cy, z - 0.05), glass, root, bevel=0.0)
    B(nm + "Sill", (w + 0.8, 0.25, 0.7), (cx, y0 - 0.12, z + 0.2), trim, root, bevel=0.04)
    for sx in (-1, 1):
        B(nm + f"F{sx}", (0.25, h + 0.3, 0.3), (cx + sx * (w / 2 + 0.12), cy, z + 0.05), trim, root, bevel=0.03)
    B(nm + "FT", (w + 0.5, 0.25, 0.3), (cx, y1 + 0.12, z + 0.05), trim, root, bevel=0.03)
    if bars and glass is not None:
        B(nm + "BV", (0.12, h, 0.06), (cx, cy, z + 0.02), trim, root, bevel=0.0)
        B(nm + "BH", (w, 0.12, 0.06), (cx, cy, z + 0.02), trim, root, bevel=0.0)


def wreath(root, nm, pos):
    torus(nm, 0.7, 0.26, T(*pos), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(18, 6))
    sphere(nm + "Bow", 0.22, T(pos[0], pos[1] - 0.65, pos[2] + 0.1), M("bow_red", "#d42f3a", 0.5), root, segs=8)


def loaf(root, nm, pos, rot=(0, 0, 0), s=1.0, stale=False):
    col = "#9a8a76" if stale else "#c8843e"
    B(nm, (1.3 * s, 0.62 * s, 0.66 * s), pos, M("loaf_" + col.lstrip("#"), col, 0.8), root, bevel=0.22 * s, rot=rot)
    for k in range(3):
        B(nm + f"Cut{k}", (0.08 * s, 0.05 * s, 0.5 * s), (pos[0] - 0.35 * s + k * 0.35 * s, pos[1] + 0.31 * s, pos[2]),
          M("loafcut", "#e8c890", 0.8), root, bevel=0.0, rot=rot)


# ------------------------------------------------------------------ the set
LOTS = {"bakery": -38.0, "fig": -19.0, "ours": 0.0, "milo": 19.0, "mayor": 38.0}


def town(name="town"):
    r6.reset()
    root = empty("lightest_town")
    rnd = random.Random(7)
    B("Ground", (700, 0.2, 700), (0, -0.1, -100), SNOW(), root, bevel=0.0)
    B("Road", (300, 0.12, 12), (0, 0.01, 18), M("asphalt", "#3e4250", 0.9), root, bevel=0.0)
    for i in range(-14, 15):
        B(f"Dash{i}", (2.6, 0.02, 0.3), (i * 7.0, 0.08, 18), M("paint", "#e8e4d6", 0.6), root, bevel=0.0)
    for sz in (-1, 1):
        B(f"Walk{sz}", (300, 0.3, 3), (0, 0.05, 18 + sz * 7.5), M("paving", "#c9c4bc", 0.85), root, bevel=0.0)
        B(f"Curb{sz}", (300, 0.36, 0.5), (0, 0.08, 18 + sz * 6.1), M("curb", "#a8a29a", 0.7), root, bevel=0.04)
        for k in range(-24, 25):   # snow piled along the kerb
            bs.mound(root, f"Bank{sz}_{k}", k * 6.2 + rnd.uniform(-1, 1), 18 + sz * 9.4, rnd.uniform(1.0, 1.6), y=0.1, flat=0.35)
    # the lots: paths + picket fences with gates; story houses are props (front wall z ~2)
    pk = M("picket", "#ffffff", 0.6)
    for nm, x in LOTS.items():
        B(f"Path{nm}", (3.0, 0.1, 7.0), (x - (3.0 if nm in ("ours", "milo") else 0.0), 0.05, 5.5), M("pathstone", "#b8b0a6", 0.85), root, bevel=0.0)
    for k in range(-60, 61):
        x = k * 0.8
        gx = min(LOTS.values(), key=lambda v: abs(v - x))
        door_x = gx - (3.0 if gx in (0.0, 19.0) else 0.0)
        if abs(x - door_x) < 1.8 or abs(x - (gx + 9.5)) < 0.05:
            continue
        B(f"Picket{k}", (0.3, 2.0, 0.14), (x, 1.0, 8.2), pk, root, bevel=0.04)
        bs.mound(root, f"PkSnow{k}", x, 8.2, 0.22, y=2.05, flat=0.7, segs=6)
    gates = sorted(v - (3.0 if v in (0.0, 19.0) else 0.0) for v in LOTS.values())
    edges = [-48.25] + [e for g in gates for e in (g - 1.8, g + 1.8)] + [48.25]
    for i in range(0, len(edges), 2):   # the rail stops at each gate (people walk through)
        x0, x1 = edges[i], edges[i + 1]
        B(f"FenceRail{i // 2}", (x1 - x0, 0.22, 0.1), ((x0 + x1) / 2, 1.4, 8.15), pk, root, bevel=0.0)
    # lamps on both kerbs + strings of bulbs over the road
    for i, x in enumerate((-66.5, -47.5, -28.5, -9.5, 9.5, 28.5, 47.5, 66.5)):
        for sz, z in ((-1, 10.6), (1, 25.4)):
            bp.lamp(root, f"Lamp{i}{sz}", x, z, h=7.6)
            torus(f"LampWreath{i}{sz}", 0.55, 0.18, T(x, 5.4, z + 0.2 * -sz), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(14, 5))
        bs.strand(root, f"Over{i}", (x, 8.3, 10.6), (x + (19 if i < 7 else 0), 8.3, 25.4) if i < 7 else (x, 8.3, 25.4), sag=1.4, step=1.3, r=0.16)
    # fixed houses: north row ends + the south row (facing -z)
    cols = [("#e8a8a0", "#8a3a3a"), ("#a8c8e8", "#5a3a3a"), ("#c9e0a0", "#6a4a8a"), ("#f2d36b", "#3f5a8e"), ("#d8b0e0", "#4a5a3a"),
            ("#f0c0a0", "#3a5a6a"), ("#b0d8d0", "#8a4a3a"), ("#e8d8b8", "#5a3a5a")]
    for k, x in enumerate((-76.0, -57.0, 57.0, 76.0)):
        g = empty(f"NHouse{k}")
        c, r = cols[k]
        gable_house(g, f"NH{k}", 11, 10, 7.5, 3.4, M("nb_" + c.lstrip("#"), c, 0.8), M("roof_" + r.lstrip("#"), r, 0.7), TRIM(), lights=(k % 2 == 0))
        B(f"NH{k}Door", (2.4, 4.6, 0.3), (-2.5, 2.4, 5.1), M("door_" + r.lstrip("#"), r, 0.6), g, bevel=0.05)
        window(g, f"NH{k}W", 0.8, 4.2, 2.8, 5.4, 5.02, TRIM(), LIT() if k % 2 else DARKGLASS())
        g.location = T(x, 0, -3.0)
        g.parent = root
    for k, x in enumerate((-57.0, -38.0, -19.0, 0.0, 19.0, 38.0, 57.0)):
        g = empty(f"SHouse{k}")
        c, r = cols[(k + 3) % len(cols)]
        h = 7.0 + (k % 3) * 1.2
        gable_house(g, f"SH{k}", 12, 10, h, 3.6, M("nb_" + c.lstrip("#"), c, 0.8), M("roof_" + r.lstrip("#"), r, 0.7), TRIM(), lights=(k % 2 == 1))
        B(f"SH{k}Door", (2.4, 4.6, 0.3), (0, 2.4, 5.1), M("door_" + r.lstrip("#"), r, 0.6), g, bevel=0.05)
        wreath(g, f"SH{k}Wreath", (0, 4.0, 5.3))
        for j, wx in enumerate((-3.6, 3.6)):
            window(g, f"SH{k}W{j}", wx - 1.5, wx + 1.5, 2.6, 5.2, 5.02, TRIM(), LIT() if (k + j) % 3 == 0 else DARKGLASS())
        g.location = T(x, 0, 38.0)
        g.rotation_euler = (0, 0, math.radians(180))
        g.parent = root
        B(f"SPath{k}", (3.0, 0.1, 6.0), (x, 0.05, 29.5), M("pathstone", "#b8b0a6", 0.85), root, bevel=0.0)
        for sx in (-1, 1):
            bs.pine(root, f"SPine{k}{sx}", x + sx * 7.8, 31.0, h=7.5, r=2.0)
    # pines behind the north row, the field round the scale, white hills, mountains
    for k in range(46):
        x = rnd.uniform(-90, 150)
        z = rnd.uniform(-48, -16)
        if 80 < x < 128 and z > -40:
            continue
        bs.pine(root, f"Pine{k}", x, z, h=rnd.uniform(9, 15), r=rnd.uniform(2.4, 3.6))
    for k in range(10):   # the weighing field: a ring of pines (open towards the town)
        a = math.radians(-30 - k * 22)
        bs.pine(root, f"FPine{k}", 104 + math.cos(a) * 34, -6 + math.sin(a) * 30, h=rnd.uniform(10, 14), r=3.0)
    for k in range(16):
        bs.mound(root, f"Hill{k}", -160 + k * 22 + rnd.uniform(-5, 5), -130 + rnd.uniform(-10, 10), rnd.uniform(26, 38), y=-6, flat=0.45, segs=14)
    for k in range(9):
        bs.mountain(root, f"Mtn{k}", -220 + k * 55, -260 + rnd.uniform(-20, 20), rnd.uniform(40, 60), rnd.uniform(60, 90), col="#4a5a8e")
    # a far town glow on the hills (tiny lit windows)
    for k in range(40):
        x, z = rnd.uniform(-150, 150), rnd.uniform(-118, -96)
        B(f"FarWin{k}", (0.8, 0.8, 0.2), (x, rnd.uniform(2, 9), z), LIT(), root, bevel=0.0)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ props
def props(only=None):
    def tiny_house(root):
        body, roof = M("ours_body", "#7fb2d8", 0.8), M("ours_roof", "#8a3a3a", 0.7)
        holes = [(-4.2, -1.8, 0.2, 5.0), (1.2, 4.4, 2.6, 5.4)]
        gable_house(root, "Ours", 11, 9, 7, 3.5, body, roof, TRIM(), holes, chimney=(-3.2, -1.2, 13.0))
        door_frame(root, "OursDoor", -3.0, 2.4, 4.8, 4.62, TRIM())
        window(root, "OursWin", 1.2, 4.4, 2.6, 5.4, 4.62, TRIM(), glass=None)
        wreath(root, "OursWreath", (-3.0, 6.0, 4.85))
        B("OursStep", (3.2, 0.3, 1.0), (-3.0, 0.15, 5.0), M("step", "#b8b0a6", 0.85), root, bevel=0.04)
        # inside: warm walls, curtains tied to the sides, a lamp, a picture, a partition with a doorway (two rooms)
        inner = M("ours_inner", "#f2d8a8", 0.9, emit="#ffb060", es=0.25)
        B("OursInBack", (10.1, 6.6, 0.1), (0, 3.4, -4.24), inner, root, bevel=0.0)
        for sx in (-1, 1):
            B(f"OursInSide{sx}", (0.1, 6.6, 8.1), (sx * 5.24, 3.4, 0), inner, root, bevel=0.0)
        wall(root, "OursPart", -5.2, 5.2, 0.2, 6.8, -1.6, 0.25, M("ours_part", "#e8c890", 0.9), [(-0.5, 1.9, 0.2, 5.0)])
        for sx in (-1, 1):
            B(f"OursCurt{sx}", (0.7, 3.4, 0.2), (2.8 + sx * 1.75, 3.95, 3.95), M("curtain_red", "#c23a3a", 0.8), root, bevel=0.06)
        sphere("OursLamp", 0.45, T(-3.5, 5.9, -1.2), M("lamp_glow", "#fff0c8", 0.3, emit="#ffc870", es=3.0), root, segs=10)
        B("OursPic", (1.6, 1.2, 0.08), (3.0, 4.8, -1.42), M("pic", "#6a9ad8", 0.6), root, bevel=0.0)
        B("OursPicF", (1.8, 1.4, 0.06), (3.0, 4.8, -1.46), GOLD(), root, bevel=0.0)
        B("OursHouseNo", (0.9, 0.9, 0.1), (-0.3, 5.6, 4.72), M("plaque", "#2a3a6a", 0.5), root, bevel=0.05)

    def bakery(root):
        body, trim = M("bk_body", "#f2d9a8", 0.8), M("bk_trim", "#7a4a2a", 0.7)
        w, d, h = 12.0, 10.0, 9.0
        B("BkBody", (w, h, d), (0, h / 2, 0), body, root, bevel=0.08)
        B("BkParapet", (w + 0.6, 0.6, d + 0.6), (0, h + 0.3, 0), trim, root, bevel=0.06)
        B("BkRoofSnow", (w - 0.4, 0.4, d - 0.4), (0, h + 0.2, 0), SNOW(), root, bevel=0.1)
        B("BkBase", (w + 0.2, 0.8, d + 0.2), (0, 0.4, 0), M("bk_base", "#8a5a3a", 0.85), root, bevel=0.04)
        B("BkDoor", (2.4, 4.6, 0.3), (-3.6, 2.4, d / 2 + 0.05), M("bk_door", "#5a3a22", 0.6), root, bevel=0.05)
        sphere("BkKnob", 0.15, T(-2.8, 2.4, d / 2 + 0.25), GOLD(), root, segs=8)
        door_frame(root, "BkDoorF", -3.6, 2.4, 4.6, d / 2 + 0.1, trim)
        B("BkShop", (5.4, 3.4, 0.1), (2.2, 3.0, d / 2 + 0.02), LIT(), root, bevel=0.0)
        window(root, "BkShopW", -0.5, 4.9, 1.3, 4.7, d / 2 + 0.05, trim, glass=None, bars=False)
        for k in range(5):   # loaves on the display shelf
            loaf(root, f"BkLoaf{k}", (0.3 + k * 1.05, 1.9, d / 2 + 0.45), rot=(0, 0, (k % 2) * 8))
        for i in range(8):
            c = ["#d84a3a", "#ffffff"][i % 2]
            B(f"BkAwn{i}", (12.0 / 8, 0.25, 2.6), (-6 + (i + 0.5) * 1.5, 5.6, d / 2 + 1.2), M("awn_" + c.lstrip("#"), c, 0.7), root, bevel=0.03, rot=(-20, 0, 0))
        window(root, "BkUp0", -4.6, -1.6, 6.4, 8.2, d / 2 + 0.02, trim, LIT())
        window(root, "BkUp1", 1.6, 4.6, 6.4, 8.2, d / 2 + 0.02, trim, DARKGLASS())
        # the big loaf on the roof (shop sign without words)
        loaf(root, "BkBigLoaf", (0, h + 1.6, 0.5), s=3.2)
        for sx in (-1, 1):
            B(f"BkPost{sx}", (0.3, 1.2, 0.3), (sx * 2.6, h + 0.8, 0.5), trim, root, bevel=0.03)
        wreath(root, "BkWreath", (-3.6, 5.9, d / 2 + 0.3))

    def fig_house(root):
        body, roof = M("fig_body", "#8a6ab8", 0.8), M("fig_roof", "#3a2a5a", 0.7)
        gable_house(root, "Fig", 10, 9, 7, 3.2, body, roof, TRIM(), [], chimney=(2.8, -1.0, 12.4))
        B("FigDoor", (2.4, 4.6, 0.3), (-2.4, 2.4, 4.55), M("fig_door", "#e8c040", 0.6), root, bevel=0.05)
        sphere("FigKnob", 0.15, T(-1.6, 2.4, 4.75), GOLD(), root, segs=8)
        door_frame(root, "FigDoorF", -2.4, 2.4, 4.6, 4.6, TRIM())
        window(root, "FigW", 1.0, 4.0, 2.6, 5.2, 4.55, TRIM(), DARKGLASS())
        C("FigRound", 0.9, 0.2, (0, 8.6, 4.6), DARKGLASS(), root, segs=20, bevel=0.0).rotation_euler = (math.radians(90), 0, 0)
        torus("FigRoundF", 0.95, 0.15, T(0, 8.6, 4.68), TRIM(), root, rot=(90, 0, 0), segs=(20, 5))

    def milo_house(root):
        body, roof = M("milo_body", "#6aa87a", 0.8), M("milo_roof", "#5a3a2a", 0.7)
        holes = [(-3.8, -1.4, 0.2, 5.0)]
        gable_house(root, "Milo", 10, 9, 7, 3.2, body, roof, TRIM(), holes)
        door_frame(root, "MiloDoorF", -2.6, 2.4, 4.8, 4.62, TRIM())
        inner = M("milo_inner", "#f0d0a0", 0.9, emit="#ffb060", es=0.3)
        B("MiloInBack", (9.1, 6.6, 0.1), (0, 3.4, -4.24), inner, root, bevel=0.0)
        window(root, "MiloW", 0.9, 3.9, 2.6, 5.2, 4.55, TRIM(), LIT())
        window(root, "MiloUp", -1.2, 1.2, 7.6, 9.0, 4.55, TRIM(), LIT(), bars=False)
        wreath(root, "MiloWreath", (-2.6, 6.0, 4.85))
        B("MiloStep", (3.2, 0.3, 1.0), (-2.6, 0.15, 5.0), M("step", "#b8b0a6", 0.85), root, bevel=0.04)

    def mayor_house(root):
        st, st2 = M("my_stone", "#9a9aa6", 0.9), M("my_stone_d", "#77778a", 0.9)
        w, d, h = 14.0, 11.0, 11.0
        B("MyBody", (w, h, d), (0, h / 2, 0), st, root, bevel=0.08)
        B("MyCornice", (w + 1.0, 0.8, d + 1.0), (0, h + 0.4, 0), st2, root, bevel=0.08)
        B("MyRoofSnow", (w, 0.5, d), (0, h + 0.9, 0), SNOW(), root, bevel=0.12)
        for k in range(3):
            B(f"MyBand{k}", (w + 0.2, 0.35, d + 0.2), (0, 1.0 + k * 3.6, 0), st2, root, bevel=0.04)
        for sx in (-1, 1):
            C(f"MyCol{sx}", 0.55, h - 0.6, (sx * 2.6, (h - 0.6) / 2, d / 2 + 1.2), M("my_col", "#e8e4dc", 0.7), root, segs=16)
            for j, wx in enumerate((4.8,)):
                window(root, f"MyW{sx}{j}", sx * wx - 1.2, sx * wx + 1.2, 2.2, 5.0, d / 2 + 0.02, M("my_trim", "#e8e4dc", 0.7), DARKGLASS())
                window(root, f"MyWu{sx}{j}", sx * wx - 1.2, sx * wx + 1.2, 6.6, 9.4, d / 2 + 0.02, M("my_trim", "#e8e4dc", 0.7), DARKGLASS())
        B("MyPortico", (7.0, 0.6, 2.8), (0, h - 0.9, d / 2 + 1.2), st2, root, bevel=0.06)
        # the sunk front door: only the top shows above the snow, the snow heaped round it
        B("MyDoorTop", (2.8, 1.4, 0.3), (0, 0.7, d / 2 + 0.06), M("my_door", "#5a2a2a", 0.6), root, bevel=0.05)
        B("MyDoorArch", (3.6, 0.5, 0.4), (0, 1.6, d / 2 + 0.1), M("my_trim", "#e8e4dc", 0.7), root, bevel=0.05)
        sphere("MyKnob", 0.16, T(0.9, 0.5, d / 2 + 0.25), GOLD(), root, segs=8)
        for k in range(5):
            bs.mound(root, f"MySnow{k}", -2.4 + k * 1.2, d / 2 + 0.9, 0.9, y=0.1, flat=0.6)
        # tall chimney (the mayor's way in)
        cx, cz, top = 4.0, -1.5, 16.5
        for k, (ox, oz, sx_, sz_) in enumerate(((0, -0.8, 2.2, 0.4), (0, 0.8, 2.2, 0.4), (-0.9, 0, 0.4, 1.2), (0.9, 0, 0.4, 1.2))):
            B(f"MyChim{k}", (sx_, top - h, sz_), (cx + ox, (top + h) / 2, cz + oz), BRICK(), root, bevel=0.03)
        B("MyChimIn", (1.4, 0.2, 1.2), (cx, top - 0.6, cz), DARK(), root, bevel=0.0)
        B("MyFlagPole", (0.2, 4.0, 0.2), (-5.0, h + 2.8, -3.0), GOLD(), root, bevel=0.0)
        B("MyFlag", (2.0, 1.2, 0.1), (-3.9, h + 4.0, -3.0), M("my_flag", "#3a6ad8", 0.6), root, bevel=0.0)
        star("MyFlagStar", 0.35, 0.15, 0.06, T(-3.9, h + 4.0, -2.92), GOLD(), root)

    def old_house(root):
        """The legend's house (the one that got blown away years ago): weathered grey-brown, dark windows."""
        body, roof = M("old_body", "#9a8a78", 0.9), M("old_roof", "#4a3a32", 0.8)
        gable_house(root, "Old", 10, 9, 7, 3.2, body, roof, M("old_trim", "#d8d0c0", 0.8), [], lights=False)
        B("OldDoor", (2.4, 4.6, 0.3), (-2.4, 2.4, 4.55), M("old_door", "#5a4a3a", 0.7), root, bevel=0.05)
        window(root, "OldW", 1.0, 4.0, 2.6, 5.2, 4.55, M("old_trim", "#d8d0c0", 0.8), DARKGLASS())

    def door_leaf(root):
        B("Leaf", (2.4, 4.8, 0.22), (1.2, 2.4, 0), M("door_red", "#b8323a", 0.55), root, bevel=0.06)
        for k in range(2):
            B(f"LeafPanel{k}", (1.7, 1.6, 0.05), (1.2, 1.4 + k * 2.1, 0.12), M("door_red_d", "#9a2a30", 0.55), root, bevel=0.02)
        sphere("LeafKnob", 0.16, T(2.0, 2.4, 0.2), GOLD(), root, segs=8)

    def win_leaf(root):
        fr = TRIM()
        B("SashG", (1.5, 2.7, 0.06), (0.8, 1.4, 0), M("glass", "#bfe0ff", 0.1, 0.1, emit="#6a8aff", es=0.2), root, bevel=0.0)
        for sx in (-1, 1):
            B(f"SashF{sx}", (0.16, 2.8, 0.14), (0.8 + sx * 0.72, 1.4, 0), fr, root, bevel=0.02)
            B(f"SashH{sx}", (1.6, 0.16, 0.14), (0.8, 1.4 + sx * 1.32, 0), fr, root, bevel=0.02)
        B("SashBar", (1.5, 0.1, 0.1), (0.8, 1.4, 0), fr, root, bevel=0.0)

    def padlock(root):
        B("LockBody", (0.9, 0.8, 0.36), (0, -0.15, 0), GOLD(), root, bevel=0.12)
        torus("LockShackle", 0.3, 0.09, T(0, 0.28, 0), M("steel", "#b8bcc6", 0.3, 0.9), root, rot=(90, 0, 0), segs=(16, 6))
        C("LockHole", 0.08, 0.1, (0, -0.15, 0.2), INK(), root, segs=8, bevel=0.0).rotation_euler = (math.radians(90), 0, 0)

    def doormat(root):
        B("Mat", (4.4, 0.08, 1.8), (0, 0.04, 0), M("coir", "#a8743e", 0.95), root, bevel=0.02)
        B("MatBorder", (4.2, 0.02, 1.6), (0, 0.085, 0), M("coir_d", "#7a4f26", 0.95), root, bevel=0.0)
        B("MatIn", (3.9, 0.02, 1.3), (0, 0.095, 0), M("coir", "#a8743e", 0.95), root, bevel=0.0)
        ink = M("mat_ink", "#2a1a10", 0.9)
        text(root, "WELCOME,", 0.5, (0, 0.11, -0.12), ink, rot=(0, 0, 0), extrude=0.01)
        text(root, "EVERYONE", 0.5, (0, 0.11, 0.5), ink, rot=(0, 0, 0), extrude=0.01)

    def bread_sign(root):
        wood = M("sign_wood", "#8a5a32", 0.7)
        for sz in (-1, 1):
            B(f"SgBoard{sz}", (2.2, 2.9, 0.12), (0, 1.5, sz * 0.42), wood, root, bevel=0.04, rot=(sz * -10, 0, 0))
        B("SgSlate", (1.9, 2.5, 0.04), (0, 1.55, 0.5), M("slate", "#23302a", 0.9), root, bevel=0.0, rot=(-10, 0, 0))
        chalk = M("chalk", "#f4f2ea", 0.9, emit="#ffffff", es=0.15)
        g = empty("SgText")
        text(g, "BREAD:", 0.42, (0, 0.42, 0), chalk, extrude=0.01)
        text(g, "NOW 90%", 0.36, (0, -0.16, 0), chalk, extrude=0.01)
        text(g, "ROCK", 0.42, (0, -0.76, 0), M("chalk_y", "#ffd86a", 0.9, emit="#ffd86a", es=0.2), extrude=0.01)
        g.location = T(0, 1.55, 0.55)   # the slate's centre: text tilts with it
        g.rotation_euler = (math.radians(-10), 0, 0)
        g.parent = root
        loaf(root, "SgLoaf", (0, 3.15, 0.0), s=0.7)

    def scale(root):
        body, body2 = M("sc_body", "#e8eef2", 0.45, 0.2), M("sc_red", "#d8343a", 0.5)
        B("ScBase", (20, 12.4, 16), (0, 6.2, 0), body, root, bevel=0.5)
        B("ScFoot", (21, 0.8, 17), (0, 0.4, 0), M("sc_foot", "#3a3f4a", 0.6), root, bevel=0.2)
        B("ScBand", (20.3, 1.0, 16.3), (0, 11.6, 0), body2, root, bevel=0.2)
        C("ScPost", 2.0, 1.0, (0, 12.7, 0), M("sc_steel", "#b8bcc6", 0.3, 0.9), root, segs=20)
        # the dial
        cx, cy, z = 0.0, 6.4, 8.0
        R = 5.2
        d = C("ScDialFace", R, 0.3, (cx, cy, z + 0.15), M("sc_dial", "#fffaf0", 0.5, emit="#fff2d0", es=0.35), root, segs=48, bevel=0.0)
        d.rotation_euler = (math.radians(90), 0, 0)
        torus("ScDialRim", R + 0.15, 0.35, T(cx, cy, z + 0.3), body2, root, rot=(90, 0, 0), segs=(48, 8))
        zf = z + 0.32

        def arc(nm, a0, a1, r0, r1, m):
            n = max(2, int(abs(a1 - a0) / 4))
            for k in range(n):
                a = math.radians(a0 + (k + 0.5) * (a1 - a0) / n)
                rm = (r0 + r1) / 2
                seg = (r1 - r0)
                wd = 2 * rm * math.sin(math.radians(abs(a1 - a0) / n) / 2) + 0.04
                B(f"{nm}{k}", (wd, seg, 0.04), (cx + math.sin(a) * rm, cy + math.cos(a) * rm, zf), m, root, bevel=0.0, rot=(0, math.degrees(a), 0))
        arc("ScRed", -135, -80, R * 0.62, R * 0.93, M("sc_zone_red", "#e8343a", 0.6, emit="#ff3a3a", es=0.35))
        arc("ScGreen", 140, 180, R * 0.62, R * 0.93, M("sc_zone_grn", "#2fb05a", 0.6, emit="#2fd06a", es=0.25))
        for k in range(0, 63):   # ticks every 5 degrees from -135 to +180
            a = -135 + k * 5
            r = math.radians(a)
            big = k % 3 == 0
            L = 0.7 if big else 0.4
            rm = R * 0.95 - L / 2
            B(f"ScTick{k}", (0.12 if big else 0.07, L, 0.03), (cx + math.sin(r) * rm, cy + math.cos(r) * rm, zf + 0.03), INK(), root, bevel=0.0,
              rot=(0, a, 0))
        white = M("sc_text_w", "#ffffff", 0.5, emit="#ffffff", es=0.3)
        text(root, "LIGHTEST", 0.95, (cx - 1.1, cy + 1.25, zf + 0.02), M("sc_text_r", "#e0202a", 0.5, emit="#ff2020", es=0.5), extrude=0.05)
        text(root, "HEAVIEST", 0.8, (cx + 0.9, cy - 2.3, zf + 0.02), M("sc_text_g", "#178a3c", 0.5, emit="#10a040", es=0.3), extrude=0.05)
        del white
        C("ScHubBack", 0.6, 0.2, (cx, cy, zf + 0.1), INK(), root, segs=16, bevel=0.0).rotation_euler = (math.radians(90), 0, 0)
        # cute feet + a red stripe round the bottom (retro kitchen scale)
        for sx in (-1, 1):
            for sz in (-1, 1):
                C(f"ScLeg{sx}{sz}", 1.0, 0.8, (sx * 8.6, 0.4, sz * 6.6), M("sc_foot", "#3a3f4a", 0.6), root, segs=12)

    def scale_top(root):
        st = M("sc_steel", "#b8bcc6", 0.3, 0.9)
        B("TrayPlate", (22, 0.8, 18), (0, -0.4, 0), st, root, bevel=0.2)
        for sx in (-1, 1):
            B(f"TrayRimX{sx}", (0.5, 0.6, 18), (sx * 10.8, 0.25, 0), st, root, bevel=0.1)
            B(f"TrayRimZ{sx}", (22, 0.6, 0.5), (0, 0.25, sx * 8.8), st, root, bevel=0.1)

    def needle(root):
        red = M("needle_red", "#e02a2a", 0.4, emit="#ff2a2a", es=0.4)
        bp_ = bmesh.new()
        pts = [(-0.22, -0.9), (0.22, -0.9), (0.08, 4.4), (0.0, 4.6), (-0.08, 4.4)]
        a = [bp_.verts.new((x, -0.04, y)) for x, y in pts]
        b = [bp_.verts.new((x, 0.04, y)) for x, y in pts]
        bp_.faces.new(a)
        bp_.faces.new(b[::-1])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bp_.faces.new((a[i], a[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bp_, faces=bp_.faces)
        ob = r6._obj("Needle", bp_, red, None, bevel=0, smooth=False)
        ob.location = (0, 0, 0)
        r6._parent_keep(ob, root)
        C("NeedleHub", 0.45, 0.3, (0, 0, 0.1), M("hub", "#2a2a30", 0.4, 0.6), root, segs=16, bevel=0.0).rotation_euler = (math.radians(90), 0, 0)
        sphere("NeedleCap", 0.25, T(0, 0, 0.25), GOLD(), root, segs=10)

    def giant_arm(root):
        skin = M("giant_skin", "#c68b62", 0.6)
        sl, cf = M("giant_sleeve", "#33417a", 0.75), M("giant_cuff", "#28335f", 0.75)
        B("GHand", (9.0, 8.0, 9.0), (0, 0, 0), skin, root, bevel=1.4)
        B("GCuff", (9.6, 2.4, 9.6), (0, 5.2, 0), cf, root, bevel=0.8)
        B("GSleeve", (9.4, 40.0, 9.4), (0, 26.2, 0), sl, root, bevel=0.9)

    def piano(root):
        wood, wood2 = M("piano", "#3a2418", 0.4, 0.1), M("piano2", "#2a1a10", 0.4, 0.1)
        B("PnBody", (4.6, 4.0, 1.6), (0, 2.4, -0.3), wood, root, bevel=0.12)
        B("PnLid", (4.8, 0.3, 2.0), (0, 4.45, -0.2), wood2, root, bevel=0.08)
        B("PnShelf", (4.6, 0.4, 1.0), (0, 2.6, 0.7), wood, root, bevel=0.06)
        B("PnKeys", (4.2, 0.12, 0.7), (0, 2.85, 0.75), M("keys_w", "#f6f2e8", 0.4), root, bevel=0.0)
        for k in range(14):
            if k % 7 in (2, 6):
                continue
            B(f"PnBk{k}", (0.14, 0.12, 0.42), (-1.95 + k * 0.3, 2.95, 0.6), INK(), root, bevel=0.0)
        for sx in (-1, 1):
            B(f"PnLeg{sx}", (0.4, 2.0, 0.4), (sx * 2.0, 1.2, 0.9), wood, root, bevel=0.06)
            for sz in (-1, 1):
                sphere(f"PnWheel{sx}{sz}", 0.2, T(sx * 2.0, 0.2, sz * 0.8), M("wheel", "#1a1a1a", 0.5), root, segs=8)
        C("PnCandle", 0.12, 0.6, (1.6, 4.9, -0.4), M("candle", "#f6f2e8", 0.6), root, segs=8)
        sphere("PnFlame", 0.1, T(1.6, 5.3, -0.4), M("flame", "#ffc040", 0.3, emit="#ffa020", es=4.0), root, segs=6)

    def bowling_ball(root):
        sphere("BBall", 0.6, T(0, 0, 0), M("bball", "#2a3a9a", 0.15, 0.3), root, segs=20)
        sphere("BBallSwirl", 0.605, T(0.1, 0.1, 0), M("bball2", "#5a3ab8", 0.2, 0.2), root, scale=(0.5, 0.9, 1.0), segs=14)
        for k, (x, y) in enumerate(((-0.13, 0.28), (0.13, 0.28), (0, 0.05))):
            sphere(f"BHole{k}", 0.09, T(x, y, 0.56), INK(), root, segs=8)

    def bread_loaf(root):
        loaf(root, "Loaf", (0, 0, 0))

    def bread_wall(root):
        rnd = random.Random(3)
        for row in range(8):
            for k in range(6):
                x = -3.3 + k * 1.32 + (0.66 if row % 2 else 0)
                if x > 3.6:
                    continue
                loaf(root, f"BW{row}_{k}", (x, 0.34 + row * 0.66, -0.4 + rnd.uniform(-0.05, 0.05)), stale=rnd.random() < 0.55)
        B("BWShelf", (8.6, 0.3, 1.2), (0, 5.5, -0.4), M("shelf", "#6a4a2a", 0.8), root, bevel=0.04)

    def soup_tub(root):
        white = M("tub", "#f4f6f8", 0.3, 0.05)
        B("TubBody", (6.0, 2.4, 3.0), (0, 1.6, 0), white, root, bevel=0.6)
        B("TubRim", (6.2, 0.3, 3.2), (0, 2.75, 0), white, root, bevel=0.15)
        B("TubSoup", (5.6, 0.12, 2.6), (0, 2.94, 0), M("soup", "#e0883a", 0.2, emit="#a04a10", es=0.25), root, bevel=0.1)
        rnd = random.Random(5)
        for k in range(14):
            c = ["#ff8a2a", "#7ad04a", "#f2e0a8"][k % 3]
            B(f"TubBit{k}", (0.3, 0.1, 0.3), (rnd.uniform(-2.4, 2.4), 3.02, rnd.uniform(-0.9, 0.9)), M("bit_" + c.lstrip("#"), c, 0.5), root, bevel=0.04)
        for sx in (-1, 1):
            for sz in (-1, 1):
                sphere(f"TubFoot{sx}{sz}", 0.35, T(sx * 2.4, 0.3, sz * 1.0), GOLD(), root, segs=8)
        C("TubTap", 0.15, 1.2, (-2.8, 3.4, -1.2), M("chrome", "#d8dce4", 0.2, 0.9), root, segs=8)

    def rock_sock(root):
        sock = M("sock", "#e8e4dc", 0.8)
        stripe = M("sock_s", "#d84a3a", 0.8)
        B("SockLeg", (0.8, 0.7, 1.4), (0, 0.4, -0.2), sock, root, bevel=0.3)
        B("SockFoot", (0.8, 0.6, 0.9), (0, 0.32, 0.6), sock, root, bevel=0.28)
        for k in range(3):
            B(f"SockStripe{k}", (0.84, 0.74, 0.12), (0, 0.4, -0.75 + k * 0.3), stripe, root, bevel=0.05)
        for k, (x, z) in enumerate(((0.1, -0.95), (-0.15, -1.0), (0.05, -1.1))):
            sphere(f"SockRock{k}", 0.28, T(x, 0.55, z), M("rock", "#7a7e86", 0.9), root, scale=(1, 1, 0.8), segs=8)

    def cat(root):
        fur, fur2 = M("cat", "#8e929a", 0.85), M("cat_d", "#6e727a", 0.85)
        sphere("CatBody", 0.55, T(0, 0.5, 0), fur, root, scale=(0.85, 0.9, 1.05), segs=12)
        sphere("CatHead", 0.42, T(0, 1.15, 0.22), fur, root, segs=12)
        for sx in (-1, 1):
            bs.cone(f"CatEar{sx}", 0.16, 0.02, 0.32, (sx * 0.22, 1.55, 0.2), fur2, root, segs=4)
            sphere(f"CatEye{sx}", 0.07, T(sx * 0.15, 1.2, 0.6), INK(), root, segs=8)
            sphere(f"CatPaw{sx}", 0.14, T(sx * 0.2, 0.1, 0.42), fur2, root, segs=8)
        sphere("CatNose", 0.05, T(0, 1.08, 0.64), M("cat_nose", "#e88a9a", 0.6), root, segs=6)
        for k in range(4):
            sphere(f"CatTail{k}", 0.1, T(0.35 + k * 0.1, 0.18 + k * 0.08, -0.45 - k * 0.12), fur2, root, segs=6)
        band = M("bandaid", "#f0c89a", 0.7)
        B("CatBandA", (0.42, 0.06, 0.12), (0.05, 1.56, 0.25), band, root, bevel=0.02, rot=(0, 0, 30))
        B("CatBandB", (0.42, 0.06, 0.12), (0.05, 1.565, 0.25), band, root, bevel=0.02, rot=(0, 0, -30))

    def fry_suit(root):
        red = M("fry_box", "#d8302a", 0.6)
        B("FryBox", (2.5, 2.3, 1.5), (0, -0.1, 0), red, root, bevel=0.2)
        B("FryStripe", (2.54, 0.35, 1.54), (0, 0.6, 0), M("fry_white", "#f6f2ea", 0.6), root, bevel=0.06)
        gold = M("fry_stick", "#f0b030", 0.7)
        for k, (x, z, h, tilt) in enumerate(((-1.0, -0.35, 3.0, -12), (-0.55, -0.5, 3.6, -5), (0.0, -0.6, 3.9, 0), (0.55, -0.5, 3.5, 6),
                                               (1.0, -0.35, 2.9, 12), (-0.8, 0.45, 1.6, -10), (0.8, 0.45, 1.5, 10))):
            B(f"Fry{k}", (0.34, h, 0.34), (x, 1.0 + h / 2 - 0.3, z), gold, root, bevel=0.06, rot=(0, -tilt, 0))

    def chef_hat(root):
        w = M("chef", "#ffffff", 0.8)
        C("ChefBand", 0.78, 0.6, (0, 0.3, 0), w, root, segs=16)
        for k, (x, z) in enumerate(((0, 0), (-0.45, 0.1), (0.45, 0.1), (0, -0.4), (0, 0.45))):
            sphere(f"ChefPuff{k}", 0.62, T(x, 1.0, z), w, root, segs=12)

    def mayor_chain(root):
        g = GOLD()
        for k in range(9):
            a = math.radians(-70 + k * 17.5)
            torus(f"Link{k}", 0.12, 0.05, T(math.sin(a) * 0.9, 0.55 - math.cos(a) * 0.55, 0), g, root, rot=(90, 0, 0), segs=(10, 4))
        C("Medal", 0.38, 0.12, (0, -0.15, 0.05), g, root, segs=16, bevel=0.0).rotation_euler = (math.radians(90), 0, 0)
        star("MedalStar", 0.22, 0.1, 0.06, T(0, -0.15, 0.13), M("medal_blue", "#3a6ad8", 0.4), root)

    def curtain(root):
        red = M("curtain", "#c23a3a", 0.85)
        for k in range(5):
            B(f"Fold{k}", (0.56, 6.0, 0.18 if k % 2 else 0.26), (-1.12 + k * 0.56, -3.0, 0), red, root, bevel=0.08)
        B("CurtTie", (2.7, 0.3, 0.3), (0, -0.2, 0), M("curtain_d", "#8a2a2a", 0.8), root, bevel=0.05)

    items = {"tiny_house": tiny_house, "bakery": bakery, "fig_house": fig_house, "milo_house": milo_house, "mayor_house": mayor_house, "old_house": old_house,
             "door_leaf": door_leaf, "win_leaf": win_leaf, "padlock": padlock, "doormat": doormat, "bread_sign": bread_sign,
             "scale": scale, "scale_top": scale_top, "needle": needle, "giant_arm": giant_arm, "piano": piano,
             "bowling_ball": bowling_ball, "bread_loaf": bread_loaf, "bread_wall": bread_wall, "soup_tub": soup_tub,
             "rock_sock": rock_sock, "cat": cat, "fry_suit": fry_suit, "chef_hat": chef_hat, "mayor_chain": mayor_chain,
             "curtain": curtain}
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))


def star(name, r_out, r_in, depth, center, m, root):
    return r6.star(name, r_out, r_in, depth, center, m, root)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not only or [k for k in only if k != "town"]:
        props([k for k in only if k != "town"] or None)
    if not only or "town" in only:
        town()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:22s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.3f} MB")
