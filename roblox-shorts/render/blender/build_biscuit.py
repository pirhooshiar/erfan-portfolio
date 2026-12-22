"""Sets + story props for "Biscuit Got Big" (the Small Box sequel; Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_biscuit.py                     # everything
    blender -b --factory-startup -P blender/build_biscuit.py -- street props     # only some
    (or bpyenv/bin/python blender/build_biscuit.py -- ...)

Built by REUSE (owner, Dec 22):
- street = the Small Box porch (build_sbx.porch: Blokko's porch, yard, fence, the houses across) re-dressed as a whole
  snowy street: road + sidewalks, the mailbox, a very skinny lamppost, street lamps, two neighbour houses, a side
  window on Blokko's house (his room), pines, a shovelled path, lights on the fence, a sled, a bird house.
- square = the Small Box town square (build_sbx.square: snow plaza, giant tree, lamps, buildings, Frost Peak) re-dressed
  as the New Year's Sky Fair: the Dragon Keeper's cookie booth, the balloon launch pad, striped fair tents, bunting,
  a skinny lamppost (the finale), benches, snowmen-free plaza for the crowd.
- sky = new and cheap: the snowy town far below (plain blocks, lit window strips) and storm-cloud banks round a clear
  flight lane (|x| < 22, |y| < 14 round the z axis).
Props reuse sbx/smoke_box (the closed box on the porch, Christmas morning).

Sets (assets/biscuit/<set>.glb): street, square, sky.
Props (assets/biscuit/<prop>.glb):
  dragon_baby, dragon_baby_scared, dragon_baby_sleep, dragon_baby_open           (Biscuit, unit size: ~1.7 long, ~1.6 tall)
  dragon_big, dragon_big_scared, dragon_big_sleep, dragon_big_open               (the same model + Blokko's red hoodie as a hat)
  pd_teal_glasses, pd_teal, pd_purple, pd_green, pd_blue                         (pocket dragons: recoloured Biscuit; Theo's = teal)
  big_teal, big_purple, big_green, big_blue                                      (the finale's other giant dragons, scared faces)
  sunglasses, butterfly, box_open, cookie_tray, cookie_gold, cookie_blue, snowman, snowman_melt, bed, bed_flat,
  balloon, bolt, sock, balloons
Every dragon is ONE model (dragon()): scale it with the shot's prop "size" (baby 0.7-1, dog 3, bus 6). WingL / WingR
have their origin at the shoulder (prop spec "flap"); the butterfly too. Kid-safe: big eyes, smile, blush, small
wings, no teeth, no claws, fire only as a sparkle burst in the shot.

Same conventions as build_honey.py: positions in THREE.JS coordinates through T(x, y, z); every set is built round the
origin with its own floor (shots: "ground": false). Props face +z, origin on the ground under their middle.

Street: = sbx porch (deck top y 0.6, x -7..7, z -5..3; door x -1.5..1.5 in the wall z -5; steps z 3..5; fence z 12,
gate gap |x| < 3). Sidewalk z 12.4..15.4, road z 15.4..27.6, far sidewalk z 27.6..30.6, houses across z 34.
Mailbox at (4.6, 0, 13.8), box top y 3.2. Skinny lamppost at (-7.0, 0, 14.4), 9.6 tall. Blokko's side window on the
east wall x 7.5, centre (7.5, 4.6, -10.5), facing +x; the side yard x 9..27, z -18..10 is clear (Biscuit sits there).
Square: = sbx square (snow plaza y 0, giant tree (0, 0, -16) r 9.5 at the bottom, lamps (+-12, -2), (+-14, 12),
(+-22, -14)). Cookie booth: counter x -3.5..3.5, z -2.5..-0.5, top y 2.5; the Keeper stands at (0, 0, -3.6).
Balloon pad (22, 0, 4) r 4.2, top y 0.5. Skinny lamppost (-9, 0, 19). Crowd area x -16..16, z 2..18.
Sky: flight lane round the z axis; the town floor y -140; cloud banks outside the lane.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402,F401
import r6  # noqa: E402
from r6 import box, empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (town kit: building, tree, lamp, window_grid)
import build_sbx as bs  # noqa: E402  (porch, square, pine, mound, cone, strand, ribbon_box)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "biscuit")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("bq_" + name, col, rough, metal, emit, es)


SNOW = bs.SNOW
INK = lambda: M("ink", "#1b1c22", 0.6)  # noqa: E731
GOLDC = lambda: M("cookie_gold", "#ffcf4a", 0.35, 0.2, emit="#ffb020", es=2.2)  # noqa: E731
BLUEC = lambda: M("cookie_blue", "#6ad0ff", 0.35, 0.1, emit="#3aa8ff", es=1.6)  # noqa: E731
FLAGS = ["#ff6a3a", "#ffffff", "#3fb8a8", "#ffd34d", "#6a8ad8", "#e05a5a"]


def with_export_hook(build_fn, dress_fn, out_name, root_name, strip=()):
    """Run a build_sbx set builder, but before it exports: delete the objects whose names start with `strip`, add our
    dressing (dress_fn(root)) to its root empty, and export to assets/biscuit/<out_name>.glb."""
    orig_export, orig_out = r6.export, bs.OUT

    def hooked(path, root_names=None):
        root = bpy.data.objects[root_name]
        kill = [o for o in bpy.data.objects if o.name.startswith(tuple(strip))] if strip else []
        for o in kill:
            bpy.data.objects.remove(o, do_unlink=True)
        dress_fn(root)
        orig_export(os.path.join(OUT, f"{out_name}.glb"), root_names)
    r6.export, bs.OUT = hooked, OUT
    try:
        build_fn(out_name)
    finally:
        r6.export, bs.OUT = orig_export, orig_out


def house(root, nm, x, zf, w, h, col, face=1, roof="#7a3a3a", seed=0):
    """A small snowy house whose front wall is at depth zf facing +z*face: door, two lit windows, a wreath, a snow roof
    and a string of lights under the eave."""
    d = 12.0
    zc = zf - face * d / 2
    B(nm, (w, h, d), (x, h / 2, zc), M("house_" + col.lstrip("#"), col, 0.8), root, bevel=0.08)
    B(nm + "Roof", (w + 1.2, 0.8, d + 1.2), (x, h + 0.4, zc), M("roof_" + roof.lstrip("#"), roof, 0.8), root, bevel=0.05)
    B(nm + "RoofSnow", (w + 1.4, 0.6, d + 1.4), (x, h + 1.0, zc), SNOW(), root, bevel=0.1)
    trim = M("trim_w", "#f4f1ea", 0.6)
    B(nm + "Door", (2.6, 4.6, 0.3), (x, 2.3, zf + face * 0.1), M("door_" + ["2f6ad8", "3f8a5a", "a8323a"][seed % 3], "#" + ["2f6ad8", "3f8a5a", "a8323a"][seed % 3], 0.55), root, bevel=0.05)
    B(nm + "DoorTrim", (3.2, 5.0, 0.2), (x, 2.5, zf + face * 0.02), trim, root, bevel=0.03)
    torus(nm + "Wreath", 0.7, 0.24, T(x, 3.6, zf + face * 0.3), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(16, 6))
    sphere(nm + "WreathBow", 0.2, T(x, 2.95, zf + face * 0.4), M("bow_red", "#d42f3a", 0.5), root, segs=8)
    lit = M("winlit", "#ffe2a8", 0.4, emit="#ffc870", es=1.4)
    for sx in (-1, 1):
        wx = x + sx * (w / 2 - 2.4)
        B(nm + f"Win{sx}", (2.4, 2.4, 0.2), (wx, 4.4, zf + face * 0.05), lit, root, bevel=0.0)
        B(nm + f"WinF{sx}", (2.8, 2.8, 0.15), (wx, 4.4, zf + face * 0.0), trim, root, bevel=0.03)
        B(nm + f"WinBar{sx}", (0.12, 2.4, 0.06), (wx, 4.4, zf + face * 0.17), trim, root, bevel=0.0)
        B(nm + f"Sill{sx}", (3.0, 0.4, 0.5), (wx, 3.0, zf + face * 0.3), SNOW(), root, bevel=0.06)
    bs.strand(root, nm + "Eave", (x - w / 2, h - 0.4, zf + face * 0.4), (x + w / 2, h - 0.4, zf + face * 0.4), sag=0.5, step=1.0, r=0.12)


def skinny_lamp(root, nm, x, z, h=9.6):
    """The very skinny lamppost (the hide-behind gag): a thin green pole, a little lantern head with a wreath."""
    pole = M("skinnypole", "#2f5a48", 0.45, 0.5)
    C(nm + "Pole", 0.13, h, (x, h / 2, z), pole, root, segs=10)
    C(nm + "Foot", 0.32, 0.5, (x, 0.25, z), pole, root, segs=10)
    C(nm + "Head", 0.42, 0.9, (x, h + 0.45, z), M("bulb", "#fff1c9", 0.3, emit="#ffd98a", es=3.0), root, segs=10)
    bs.cone(nm + "Cap", 0.62, 0.08, 0.6, (x, h + 1.2, z), pole, root, segs=10)
    torus(nm + "Wreath", 0.42, 0.14, T(x, h - 1.4, z + 0.16), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(14, 5))
    sphere(nm + "Bow", 0.16, T(x, h - 1.85, z + 0.3), M("bow_red", "#d42f3a", 0.5), root, segs=8)


def tent(root, nm, x, z, col, yaw=0):
    """Fair tent: a counter box under a striped four-sided roof (alternating colour slices), a ball on top."""
    g = empty(nm)
    B(nm + "Counter", (5.0, 2.2, 1.6), (0, 1.1, 1.6), M("tentcounter", "#f4efe6", 0.6), g, bevel=0.06)
    B(nm + "Back", (5.4, 4.2, 0.3), (0, 2.1, -1.4), M("tent_" + col.lstrip("#"), col, 0.7), g, bevel=0.04)
    for sx in (-1, 1):
        for sz in (-1, 1):
            C(nm + f"Post{sx}{sz}", 0.14, 5.0, (sx * 2.5, 2.5, sz * 1.6 + 0.2), M("post_w", "#fff6e6", 0.6), g, segs=8)
    for k in range(6):  # striped roof: 6 slices in two colours
        c = col if k % 2 == 0 else "#ffffff"
        B(nm + f"Roof{k}", (5.6 / 6, 0.25, 4.4), (-2.8 + 5.6 / 12 + k * 5.6 / 6, 5.3, 0.2), M("tent_" + c.lstrip("#"), c, 0.7), g, bevel=0.0, rot=(10, 0, 0))
    for k in range(9):
        sphere(nm + f"Scal{k}", 0.3, T(-2.6 + k * 0.65, 4.95, 2.4), M("tent_" + col.lstrip("#"), col, 0.7), g, segs=6)
    sphere(nm + "Ball", 0.35, T(0, 6.0, 0.2), M("tentball", "#ffd34d", 0.4), g, segs=8)
    for k in range(4):  # plain round treats on the counter (no labels)
        c = ["#ff9a3a", "#7affc8", "#ffd34d", "#e05a5a"][k]
        sphere(nm + f"Treat{k}", 0.32, T(-1.6 + k * 1.05, 2.5, 1.6), M("treat_" + c.lstrip("#"), c, 0.5), g, scale=(1, 1, 0.6), segs=8)
    g.location = T(x, 0, z)
    g.rotation_euler = (0, 0, math.radians(yaw))
    g.parent = root


def bunting(root, nm, p0, p1, n=None, y=None):
    n = n or max(6, int(math.dist(p0, p1) / 1.2))
    for i in range(n):
        u = (i + 0.5) / n
        x, yy, z = (p0[k] + (p1[k] - p0[k]) * u for k in range(3))
        yy -= math.sin(u * math.pi) * 0.7
        c = FLAGS[i % len(FLAGS)]
        r6.tri(f"{nm}{i}", 0.75, 0.95, 0.04, T(x, yy, z), M("flag_" + c.lstrip("#"), c, 0.7), root,
               rot=(0, 0, math.degrees(math.atan2(-(p1[2] - p0[2]), p1[0] - p0[0]))))


# ------------------------------------------------------------------ street (the Small Box porch, re-dressed)
def dress_street(root):
    side, side2 = M("sidewalk", "#d8dee8", 0.85), M("road", "#5a6272", 0.9)
    B("WalkNear", (160, 0.12, 3.0), (0, 0.06, 13.9), side, root, bevel=0.0)
    B("Road", (160, 0.1, 12.2), (0, 0.05, 21.5), side2, root, bevel=0.0)
    B("WalkFar", (160, 0.12, 3.0), (0, 0.06, 29.1), side, root, bevel=0.0)
    for sz in (15.6, 27.4):   # snow banks along the kerbs
        for i in range(22):
            bs.mound(root, f"Kerb{sz:.0f}_{i}", -70 + i * 6.6 + (i % 3), sz, 1.5, y=0.0, flat=0.3)
    for i in range(14):        # lane dashes (plain white)
        B(f"Dash{i}", (3.0, 0.02, 0.3), (-65 + i * 10, 0.11, 21.5), M("dash", "#f4f1ea", 0.7), root, bevel=0.0)
    B("Path", (3.6, 0.1, 7.0), (0, 0.06, 8.5), M("pathstone", "#c4c8d2", 0.85), root, bevel=0.0)
    for i in range(6):         # path lanterns
        x = -2.4 if i % 2 else 2.4
        z = 6.0 + (i // 2) * 2.4
        C(f"PathLamp{i}", 0.14, 1.0, (x, 0.5, z), M("lamppole", "#2f3640", 0.4, 0.6), root, segs=8)
        sphere(f"PathLampB{i}", 0.22, T(x, 1.1, z), M("bulb_warm", "#ffd890", 0.3, emit="#ffb84a", es=3.0), root, segs=8)
    # the mailbox (blue, red flag up)
    C("MailPost", 0.16, 2.4, (4.6, 1.2, 13.8), M("mailpost", "#6a4a32", 0.8), root, segs=8)
    B("MailBox", (1.0, 0.9, 1.6), (4.6, 2.75, 13.8), M("mailbox", "#3a6ad8", 0.45, 0.2), root, bevel=0.2)
    B("MailFlag", (0.08, 0.7, 0.35), (5.14, 3.2, 13.6), M("mailflag", "#e8352c", 0.5), root, bevel=0.0)
    B("MailSnow", (1.05, 0.2, 1.65), (4.6, 3.25, 13.8), SNOW(), root, bevel=0.08)
    skinny_lamp(root, "SkinnyLamp", -7.0, 14.4)
    for k, x in enumerate((-30, 30, 54, -54)):
        bp.lamp(root, f"StLamp{k}", x, 29.6)
        torus(f"StLampWreath{k}", 0.7, 0.22, T(x, 5.2, 29.4), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(14, 5))
    bp.lamp(root, "StLampN", 24.0, 14.6)
    # neighbour houses either side of Blokko's
    house(root, "NbL", -22.0, -5.0, 13.0, 10.0, "#f2d36b", roof="#5a3a3a", seed=0)
    house(root, "NbR", 36.0, -5.0, 13.0, 11.0, "#86d0c8", roof="#3a4a6a", seed=1)
    house(root, "NbL2", -42.0, -5.0, 13.0, 12.0, "#c9a3e0", roof="#5a3a5a", seed=2)
    # Blokko's side window (his room) on the east wall, lit; curtains, a little star lamp inside
    trim = M("trim_w", "#f4f1ea", 0.6)
    B("SideWin", (0.2, 3.0, 3.4), (7.52, 4.6, -10.5), M("winlit_room", "#ffe8b8", 0.4, emit="#ffcf80", es=1.6), root, bevel=0.0)
    B("SideWinF", (0.15, 3.5, 3.9), (7.5, 4.6, -10.5), trim, root, bevel=0.03)
    B("SideWinBar", (0.06, 3.0, 0.12), (7.64, 4.6, -10.5), trim, root, bevel=0.0)
    for sz in (-1, 1):
        B(f"Curtain{sz}", (0.08, 3.0, 0.7), (7.6, 4.6, -10.5 + sz * 1.35), M("curtain", "#3fb8a8", 0.8), root, bevel=0.0)
    B("SideSill", (0.9, 0.35, 4.0), (7.9, 2.95, -10.5), SNOW(), root, bevel=0.06)
    star("SideWinStar", 0.4, 0.18, 0.06, T(7.66, 5.4, -10.5), M("winstar", "#ffd34d", 0.4, emit="#ffc84a", es=2.0), root, rot=(90, 0, 90))
    # pines, a sled, a bird house, lights on the fence, a snow fort
    for k, (x, z, h) in enumerate(((-14, -9, 13), (-31, 7, 11), (44, 6, 12), (14, -24, 14), (-11, -26, 12), (26, -22, 13), (-58, 8, 12), (60, -4, 13))):
        bs.pine(root, f"StPine{k}", x, z, h=h, r=3.2, snowy=True)
    B("Sled", (1.4, 0.3, 3.2), (-9.5, 1.4, 10.6), M("sled", "#e8352c", 0.5), root, bevel=0.1, rot=(-60, 0, 0))
    C("BirdPole", 0.12, 4.0, (-12.5, 2.0, 2.5), M("mailpost", "#6a4a32", 0.8), root, segs=8)
    B("BirdHouse", (1.2, 1.1, 1.2), (-12.5, 4.5, 2.5), M("birdhouse", "#e8352c", 0.6), root, bevel=0.1)
    B("BirdRoof", (1.6, 0.25, 1.6), (-12.5, 5.15, 2.5), SNOW(), root, bevel=0.06)
    sphere("BirdHole", 0.18, T(-12.5, 4.6, 3.11), INK(), root, scale=(1, 0.3, 1), segs=8)
    for sx in (-1, 1):
        bs.strand(root, f"FenceLights{sx}", (sx * 3.4, 2.5, 12.1), (sx * 24.0, 2.5, 12.1), sag=0.25, step=1.1, r=0.12)
    for k in range(5):        # a little snow fort by the fence (left)
        B(f"Fort{k}", (1.4, 1.2, 1.4), (-18 + k * 1.5, 0.6, 9.6), SNOW(), root, bevel=0.2)
        if k % 2 == 0:
            B(f"FortTop{k}", (1.2, 1.0, 1.2), (-18 + k * 1.5, 1.7, 9.6), SNOW(), root, bevel=0.2)
    for k, (x, z) in enumerate(((-36, 31), (-8, 31.5), (40, 31))):  # shovels + gift boxes on the far side porches
        bs.ribbon_box(root, f"FarGift{k}", 1.4, 1.2, 1.4, (x, 0.1, z + 1.4), ["#d42f3a", "#2f6ad8", "#3f8a5a"][k], "#ffd34d")


def street(name="street"):
    with_export_hook(bs.porch, dress_street, name, "sbx_porch")


# ------------------------------------------------------------------ square (the Small Box square = the Sky Fair)
def dress_square(root):
    # the Dragon Keeper's cookie booth (front of the giant tree)
    wood = M("boothwood", "#8a5a32", 0.7)
    B("BoothCounter", (7.0, 2.3, 2.0), (0, 1.15, -1.5), M("boothfront", "#3fb8a8", 0.6), root, bevel=0.06)
    B("BoothTop", (7.4, 0.25, 2.4), (0, 2.42, -1.5), wood, root, bevel=0.05)
    for i in range(6):  # scallops of gold "cookie" circles on the counter front (plain discs)
        c = C(f"BoothDot{i}", 0.38, 0.06, (-2.9 + i * 1.16, 1.25, -0.47), GOLDC() if i % 2 else BLUEC(), root, segs=16, bevel=0.0)
        c.rotation_euler = (math.radians(90), 0, 0)
    for sx in (-1, 1):
        C(f"BoothPost{sx}", 0.16, 7.0, (sx * 3.4, 3.5, -2.4), M("post_w", "#fff6e6", 0.6), root, segs=10)
        C(f"BoothPostF{sx}", 0.16, 7.0, (sx * 3.4, 3.5, -0.6), M("post_w", "#fff6e6", 0.6), root, segs=10)
    for k in range(8):
        c = "#ff7a3a" if k % 2 == 0 else "#fff2dc"
        B(f"BoothRoof{k}", (7.6 / 8, 0.25, 3.4), (-3.8 + 7.6 / 16 + k * 7.6 / 8, 7.2, -1.5), M("booth_" + c.lstrip("#"), c, 0.7), root, bevel=0.0, rot=(-8, 0, 0))
    for k in range(12):
        sphere(f"BoothScal{k}", 0.32, T(-3.6 + k * 0.65, 6.8, 0.15), M("booth_ff7a3a", "#ff7a3a", 0.7), root, segs=6)
    C("BoothSign", 1.1, 0.2, (0, 8.6, -1.6), GOLDC(), root, segs=20).rotation_euler = (math.radians(90), 0, 0)  # a big gold cookie, no words
    for k in range(5):
        sphere(f"BoothSignChip{k}", 0.14, T(-0.5 + k * 0.25, 8.6 + (0.3 if k % 2 else -0.25), -1.45), M("chip", "#8a4a1a", 0.7), root, segs=6)
    for sx in (-1, 1):  # jars of blue / gold cookies (plain glass, no labels)
        C(f"Jar{sx}", 0.5, 1.0, (sx * 2.4, 3.05, -2.0), M("jar", "#e8f6ff", 0.08), root, segs=14)
        for k in range(3):
            C(f"JarCookie{sx}{k}", 0.38, 0.12, (sx * 2.4, 2.7 + k * 0.22, -2.0), GOLDC() if sx > 0 else BLUEC(), root, segs=12, bevel=0.0)
    # dragon nests either side (round straw beds for pocket dragons)
    for sx in (-1, 1):
        C(f"Nest{sx}", 1.2, 0.5, (sx * 5.2, 0.25, -0.8), M("straw", "#e8c45a", 0.9), root, segs=12)
        torus(f"NestRim{sx}", 1.1, 0.25, T(sx * 5.2, 0.5, -0.8), M("straw", "#e8c45a", 0.9), root, rot=(0, 0, 0), segs=(16, 5))
    # the balloon launch pad (the balloon itself is a prop)
    C("Pad", 4.2, 0.5, (22.0, 0.25, 4.0), wood, root, segs=20)
    C("PadRing", 4.4, 0.2, (22.0, 0.45, 4.0), M("padring", "#ffd34d", 0.5), root, segs=20, bevel=0.0)
    for k in range(10):
        a = 2 * math.pi * k / 10
        B(f"Sandbag{k}", (1.0, 0.6, 0.7), (22 + math.cos(a) * 5.0, 0.3, 4 + math.sin(a) * 5.0), M("sandbag", "#c8a878", 0.9), root, bevel=0.2,
          rot=(0, 0, -math.degrees(a)))
    C("TetherPost", 0.3, 2.4, (26.6, 1.2, 4.0), wood, root, segs=10)
    torus("TetherRing", 0.32, 0.08, T(26.6, 2.3, 4.0), M("iron", "#2f3640", 0.5, 0.5), root, rot=(0, 90, 0), segs=(12, 4))
    # fair tents, bunting from the booth to the lamps, benches, flags
    for k, (x, z, col, yaw) in enumerate(((-25, 0, "#e05a5a", -90), (-25, 13, "#6a8ad8", -90), (26, 16, "#3fb8a8", 90),
                                          (-12, 24, "#ffb020", 180), (12, 25, "#b48aff", 180))):
        tent(root, f"Tent{k}", x, z, col, yaw)
    for k, (a_, b_) in enumerate((((-3.4, 7.0, -0.6), (-12, 8.2, -2)), ((3.4, 7.0, -0.6), (12, 8.2, -2)),
                                   ((-12, 8.2, -2), (-14, 8.2, 12)), ((12, 8.2, -2), (14, 8.2, 12)), ((-14, 8.2, 12), (14, 8.2, 12)))):
        bunting(root, f"BQFlag{k}_", a_, b_)
    for k, (x, z, yaw) in enumerate(((-19, 6, 90), (19, -4, -90), (-6, 28, 180), (6, 28, 180))):
        g = empty(f"BBench{k}")
        B(f"BBench{k}Seat", (4.0, 0.25, 1.2), (0, 1.3, 0), M("benchwood", "#b8743e", 0.7), g, bevel=0.05)
        B(f"BBench{k}Back", (4.0, 1.0, 0.2), (0, 2.1, -0.6), M("benchwood", "#b8743e", 0.7), g, bevel=0.05)
        B(f"BBench{k}Snow", (4.0, 0.2, 1.1), (0, 1.5, 0.05), SNOW(), g, bevel=0.06)
        for sx in (-1, 1):
            B(f"BBench{k}Leg{sx}", (0.2, 1.2, 1.1), (sx * 1.7, 0.6, 0), M("iron", "#2f3640", 0.5, 0.5), g, bevel=0.0)
        g.location = T(x, 0, z)
        g.rotation_euler = (0, 0, math.radians(yaw))
        g.parent = root
    skinny_lamp(root, "SkinnyLamp", -9.0, 19.0)
    for k, (x, z) in enumerate(((-30, -20), (30, -20), (-32, 26), (32, 28))):  # tall flag poles with plain pennants
        C(f"FlagPole{k}", 0.15, 12.0, (x, 6.0, z), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)
        c = FLAGS[k % len(FLAGS)]
        r6.tri(f"FlagPen{k}", 1.6, 2.6, 0.06, T(x + 0.9, 11.2, z), M("flag_" + c.lstrip("#"), c, 0.7), root, rot=(0, -90, 0))


def square(name="square"):
    # strip the snowbank ring (the fair needs the plaza edges) and the far tree strands that would cross the booth roof
    with_export_hook(bs.square, dress_square, name, "sbx_square", strip=("Bank", "Str", "Lmp"))


# ------------------------------------------------------------------ sky (the flight: storm clouds, the town far below)
def sky(name="sky"):
    r6.reset()
    root = empty("bq_sky")
    B("Ground", (2400, 0.4, 2400), (0, -140, 0), M("farsnow", "#d6e0ee", 0.9), root, bevel=0.0)
    rnd = random.Random(21)
    lit = M("farlit", "#ffe0a0", 0.5, emit="#ffc56a", es=2.0)
    cols = ["#6a7ab0", "#8a6aa8", "#5a8aa0", "#9a7a6a", "#6a9a7a"]
    for i in range(90):   # the town far below: plain blocks, one lit strip each
        x, z = rnd.uniform(-260, 260), rnd.uniform(-420, 160)
        w, h, d = rnd.uniform(8, 18), rnd.uniform(6, 20), rnd.uniform(8, 16)
        c = cols[i % len(cols)]
        B(f"TownB{i}", (w, h, d), (x, -140 + h / 2, z), M("townb_" + c.lstrip("#"), c, 0.85), root, bevel=0.0)
        B(f"TownR{i}", (w + 0.6, 0.6, d + 0.6), (x, -140 + h + 0.3, z), SNOW(), root, bevel=0.0)
        B(f"TownL{i}", (w * 0.7, 1.2, 0.1), (x, -140 + h * 0.6, z + d / 2 + 0.06), lit, root, bevel=0.0)
    cl = [M("cloud_a", "#5a5a9a", 0.95), M("cloud_b", "#7a78b8", 0.95), M("cloud_c", "#4a4a80", 0.95),
          M("cloud_rim", "#a89ae8", 0.9, emit="#8a7ae0", es=0.45)]
    n = 0
    for i in range(260):  # storm-cloud banks round the flight lane (the lane: |x| < 22 and |y| < 14)
        z = rnd.uniform(-420, 140)
        side = rnd.choice((-1, 1))
        if rnd.random() < 0.6:
            x, y = side * rnd.uniform(28, 160), rnd.uniform(-40, 50)
        else:
            x, y = rnd.uniform(-140, 140), rnd.choice((-1, 1)) * rnd.uniform(20, 60)
        r = rnd.uniform(7, 18)
        if abs(x) - r < 22 and abs(y) - r * 0.55 < 14:
            continue
        sphere(f"Cloud{n}", r, T(x, y, z), cl[n % 4], root, scale=(1.4, 1.0, 0.55), segs=10)
        n += 1
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the dragon (one model; Biscuit + recolours)
PAL = {  # body, belly, spikes/horns, wing, snout
    "orange": ("#ff8a2a", "#ffe0a8", "#ffd34d", "#ff6a3a", "#ffa85a"),
    "teal": ("#2fc0b0", "#d8fff4", "#ffffff", "#1f9a9a", "#5ad8c8"),
    "purple": ("#9a6ae8", "#f0e2ff", "#ffd34d", "#7a4ad0", "#b48aff"),
    "green": ("#5ac84a", "#eaffd8", "#ffd34d", "#3a9a3a", "#7ae06a"),
    "blue": ("#4a8ae8", "#dceaff", "#ffffff", "#2f6ad8", "#6aa8ff"),
}


def dragon(root, col="orange", face="happy", hat=False, glasses=False):
    """Chunky Roblox-block baby dragon facing +z, origin on the ground under the body. ~1.7 long, head top y ~1.62.
    face: happy | scared | sleep | open. Wings WingL (+x) / WingR (-x), origin at the shoulder."""
    body_c, belly_c, spike_c, wing_c, snout_c = PAL[col]
    body, belly = M("dr_body_" + col, body_c, 0.55), M("dr_belly_" + col, belly_c, 0.6)
    spike, wingm, snout = M("dr_spike_" + col, spike_c, 0.5), M("dr_wing_" + col, wing_c, 0.55), M("dr_snout_" + col, snout_c, 0.55)
    ink, white = INK(), M("dr_white", "#ffffff", 0.3)
    # body + belly + legs (feet a shade darker)
    B("DBody", (1.0, 0.86, 1.05), (0, 0.66, -0.05), body, root, bevel=0.22)
    B("DBelly", (0.66, 0.6, 0.1), (0, 0.6, 0.48), belly, root, bevel=0.04)
    for k in range(3):
        B(f"DBellyLine{k}", (0.6, 0.03, 0.02), (0, 0.42 + k * 0.17, 0.535), M("dr_bline_" + col, spike_c, 0.6), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"DLegB{sx}", (0.34, 0.4, 0.4), (sx * 0.34, 0.2, -0.32), body, root, bevel=0.1)
        B(f"DFootB{sx}", (0.36, 0.12, 0.46), (sx * 0.34, 0.06, -0.28), belly, root, bevel=0.04)
        B(f"DArm{sx}", (0.24, 0.36, 0.26), (sx * 0.42, 0.42, 0.3), body, root, bevel=0.09)
        B(f"DPaw{sx}", (0.26, 0.12, 0.3), (sx * 0.42, 0.24, 0.36), belly, root, bevel=0.04)
    # head (big, chibi), snout, nostrils, cheeks, horns, ear fins
    B("DHead", (0.98, 0.78, 0.84), (0, 1.22, 0.3), body, root, bevel=0.24)
    B("DSnout", (0.62, 0.34, 0.3), (0, 1.06, 0.8), snout, root, bevel=0.12)
    for sx in (-1, 1):
        sphere(f"DNostril{sx}", 0.04, T(sx * 0.13, 1.14, 0.955), ink, root, scale=(1, 0.5, 1), segs=6)
        sphere(f"DCheek{sx}", 0.11, T(sx * 0.36, 1.06, 0.71), M("dr_blush", "#ff9aa8", 0.6), root, scale=(1, 0.3, 0.7), segs=8)
        B(f"DHorn{sx}", (0.13, 0.26, 0.13), (sx * 0.24, 1.7, 0.18), spike, root, bevel=0.05, rot=(-15, 0, -sx * 12))
        r6.tri(f"DEar{sx}", 0.3, 0.34, 0.05, T(sx * 0.53, 1.42, 0.14), wingm, root, rot=(0, 90 + sx * 10, sx * 60))
    # face decal: flat shapes on the head's front plane (z 0.725) and the snout front (z 0.955)
    fz = 0.73
    if face in ("happy", "open"):
        for sx in (-1, 1):
            sphere(f"DEye{sx}", 0.15, T(sx * 0.24, 1.34, fz), ink, root, scale=(0.85, 0.2, 1.15), segs=12)
            sphere(f"DShine{sx}", 0.05, T(sx * 0.24 - 0.05, 1.41, fz + 0.03), white, root, scale=(1, 0.3, 1), segs=8)
    elif face == "scared":
        for sx in (-1, 1):
            sphere(f"DEyeW{sx}", 0.17, T(sx * 0.24, 1.34, fz), white, root, scale=(1, 0.2, 1.1), segs=12)
            sphere(f"DEye{sx}", 0.07, T(sx * 0.24, 1.32, fz + 0.03), ink, root, scale=(1, 0.3, 1), segs=8)
            B(f"DBrow{sx}", (0.2, 0.045, 0.03), (sx * 0.24, 1.58, fz + 0.01), ink, root, bevel=0.0, rot=(0, -sx * 18, 0))
        sphere("DSweat", 0.06, T(0.44, 1.5, fz - 0.05), M("dr_sweat", "#8fd8ff", 0.2, emit="#6ac8ff", es=0.6), root, scale=(0.8, 0.5, 1.3), segs=8)
    elif face == "sleep":
        for sx in (-1, 1):
            for k in range(3):   # closed eyes: little upside-down arcs of three dashes
                B(f"DLid{sx}{k}", (0.09, 0.035, 0.03), (sx * 0.24 + (k - 1) * 0.08, 1.33 + (0.03 if k == 1 else 0), fz + 0.01), ink, root, bevel=0.0,
                  rot=(0, (k - 1) * -25, 0))
    # mouth on the snout front
    mz = 0.957
    if face == "open":
        B("DMouth", (0.34, 0.12, 0.03), (0, 0.97, mz), M("dr_mouth", "#7a2a3a", 0.6), root, bevel=0.0)
        B("DTongue", (0.18, 0.05, 0.035), (0, 0.935, mz + 0.002), M("dr_tongue", "#ff8aa0", 0.5), root, bevel=0.0)
    elif face == "scared":
        for k in range(4):   # wobbly mouth
            B(f"DMouthW{k}", (0.075, 0.03, 0.025), (-0.12 + k * 0.08, 0.97 + (0.02 if k % 2 else -0.01), mz), ink, root, bevel=0.0,
              rot=(0, 30 if k % 2 else -30, 0))
    else:
        B("DSmile", (0.16, 0.03, 0.025), (0, 0.955, mz), ink, root, bevel=0.0)
        for sx in (-1, 1):
            B(f"DSmileC{sx}", (0.08, 0.03, 0.025), (sx * 0.1, 0.975, mz), ink, root, bevel=0.0, rot=(0, -sx * 35, 0))
    # back spikes + tail (three blocks to a spade tip)
    for k in range(4):
        B(f"DSpike{k}", (0.13, 0.13, 0.13), (0, 1.12 - k * 0.07, -0.08 - k * 0.2), spike, root, bevel=0.03, rot=(45, 0, 0))
    for k, (w, z, y) in enumerate(((0.42, -0.66, 0.42), (0.3, -0.96, 0.34), (0.2, -1.18, 0.3))):
        B(f"DTail{k}", (w, w * 0.9, 0.36), (0, y, z), body, root, bevel=w * 0.25)
    B("DTailTip", (0.26, 0.26, 0.08), (0, 0.32, -1.36), spike, root, bevel=0.03, rot=(0, 45, 0))
    # small wings (origin at the shoulder so the renderer can flap them): a bone along the top, a membrane below it
    # with three scallops, tilted up 25 deg at rest
    for sx in (-1, 1):
        nm = "WingL" if sx > 0 else "WingR"
        w = box(nm, (0.62, 0.42, 0.05), T(sx * 0.78, 1.02, -0.24), wingm, root, pivot=T(sx * 0.46, 1.02, -0.2), bevel=0.02)
        for k in range(3):
            r6.tri(f"{nm}Tip{k}", 0.2, 0.18, 0.05, T(sx * (0.58 + k * 0.17), 1.02, -0.45), wingm, w, rot=(0, 0, 0))
        box(f"{nm}Bone", (0.7, 0.08, 0.09), T(sx * 0.8, 1.04, -0.04), spike, w, bevel=0.03)
        w.rotation_euler = (0, math.radians(-sx * 25), 0)
    if hat:   # Blokko's red hoodie, worn as a hat: the hood over the head top, the drawstrings, the pocket on the back
        red, red2 = M("dr_hood", "#d23a2e", 0.75), M("dr_hood_cuff", "#b83026", 0.75)
        B("HoodCap", (1.08, 0.34, 0.92), (0, 1.66, 0.26), red, root, bevel=0.14)
        B("HoodBack", (1.06, 0.5, 0.3), (0, 1.48, -0.08), red, root, bevel=0.12)
        B("HoodRim", (1.1, 0.12, 0.14), (0, 1.56, 0.72), red2, root, bevel=0.05)
        for sx in (-1, 1):
            C(f"HoodString{sx}", 0.025, 0.24, (sx * 0.47, 1.42, 0.74), M("dr_string", "#f4f4f2", 0.6), root, segs=6, bevel=0.0)
            sphere(f"HoodTip{sx}", 0.035, T(sx * 0.47, 1.29, 0.74), M("dr_string", "#f4f4f2", 0.6), root, segs=6)
            B(f"HoodSleeve{sx}", (0.18, 0.5, 0.2), (sx * 0.58, 1.38, 0.0), red, root, bevel=0.06, rot=(0, 0, sx * 20))
        for sx in (-1, 1):  # the horns poke out through the hood (holes = horn caps on top)
            B(f"HoodHorn{sx}", (0.13, 0.12, 0.13), (sx * 0.24, 1.86, 0.18), spike, root, bevel=0.04)
    if glasses:  # Theo's dragon: cool sunglasses (no brand)
        sg = M("dr_shades", "#16171d", 0.15, 0.3)
        for sx in (-1, 1):
            B(f"Shade{sx}", (0.3, 0.2, 0.04), (sx * 0.24, 1.35, fz + 0.04), sg, root, bevel=0.03)
        B("ShadeBridge", (0.2, 0.04, 0.04), (0, 1.4, fz + 0.04), sg, root, bevel=0.0)


# ------------------------------------------------------------------ props
def props(only=None):
    def mk(col="orange", face="happy", hat=False, glasses=False):
        return lambda root: dragon(root, col, face, hat, glasses)

    def sunglasses(root):
        sg = M("dr_shades", "#16171d", 0.15, 0.3)
        for sx in (-1, 1):
            B(f"Shade{sx}", (0.3, 0.2, 0.04), (sx * 0.17, 0.1, 0), sg, root, bevel=0.03)
        B("ShadeBridge", (0.06, 0.04, 0.04), (0, 0.15, 0), sg, root, bevel=0.0)

    def butterfly(root):
        """Friendly butterfly ~0.9 wide, facing +z, origin under the body; WingL / WingR flap (prop spec flap)."""
        bodym = M("bf_body", "#2a2440", 0.5)
        B("BFBody", (0.1, 0.1, 0.5), (0, 0.1, 0), bodym, root, bevel=0.04)
        sphere("BFHead", 0.08, T(0, 0.12, 0.28), bodym, root, segs=8)
        for sx in (-1, 1):
            B(f"BFAnt{sx}", (0.02, 0.02, 0.22), (sx * 0.05, 0.22, 0.38), bodym, root, bevel=0.0, rot=(-35, 0, sx * 20))
            sphere(f"BFAntTip{sx}", 0.03, T(sx * 0.09, 0.3, 0.47), M("bf_tip", "#ffd34d", 0.4), root, segs=6)
        for sx in (-1, 1):
            nm = "WingL" if sx > 0 else "WingR"
            w = sphere(nm, 0.36, T(sx * 0.36, 0.12, 0.1), M("bf_wing", "#3fd0e0", 0.4, emit="#2ab0d0", es=0.4), root, scale=(1.0, 1.1, 0.12), segs=12)
            w_loc = T(sx * 0.05, 0.12, 0.05)   # re-pivot at the body
            off = [w.location[i] - w_loc[i] for i in range(3)]
            for v in w.data.vertices:
                v.co.x += off[0]
                v.co.y += off[1]
                v.co.z += off[2]
            w.location = w_loc
            sphere(f"{nm}Low", 0.24, T(sx * 0.28, 0.1, -0.22), M("bf_wing2", "#ffcf3a", 0.4, emit="#ffb020", es=0.3), w, scale=(1.0, 1.0, 0.12), segs=10)
            # dark rims so the wings read as two lobes (not one flat disc) at any size
            sphere(f"{nm}Rim", 0.41, T(sx * 0.36, 0.105, 0.1), bodym, w, scale=(1.0, 1.1, 0.08), segs=12)
            sphere(f"{nm}LowRim", 0.28, T(sx * 0.28, 0.085, -0.22), bodym, w, scale=(1.0, 1.0, 0.08), segs=10)
            sphere(f"{nm}Dot", 0.1, T(sx * 0.4, 0.13, 0.14), M("bf_dot", "#ffffff", 0.4), w, scale=(1, 1, 0.14), segs=8)

    def box_open(root):
        """The bigger Small Box from the Small Box ending, opened: no lid (it leans against the side), warm glow inside,
        the last curls of smoke. 3 x 2.4 x 3, walls 0.12; origin on the ground under the middle."""
        kraft, inner = M("kraft", "#c99a5e", 0.8), M("kraft_in", "#8a6438", 0.9)
        t = 0.12
        B("OBFloor", (3.0, 0.12, 3.0), (0, 0.06, 0), kraft, root, bevel=0.0)
        for sz in (-1, 1):
            B(f"OBWallZ{sz}", (3.0, 2.4, t), (0, 1.2, sz * (1.5 - t / 2)), kraft, root, bevel=0.03)
            B(f"OBWallX{sz}", (t, 2.4, 3.0 - 2 * t), (sz * (1.5 - t / 2), 1.2, 0), kraft, root, bevel=0.03)
        B("OBInside", (2.7, 0.05, 2.7), (0, 0.15, 0), M("kraft_glow", "#ffcf80", 0.6, emit="#ff9a40", es=1.4), root, bevel=0.0)
        hot = M("airhole_hot", "#ff8a2a", 0.5, emit="#ff6a10", es=3.0)
        for sz in (-1, 1):
            for gx in (-0.75, 0.75):
                for gy in (1.6, 0.9):
                    c = C(f"OBHole{sz}{gx}{gy}", 0.15, 0.04, (gx, gy, sz * 1.505), hot, root, segs=10, bevel=0.0)
                    c.rotation_euler = (math.radians(90), 0, 0)
        tw = M("twine", "#7a2a2a", 0.7)
        B("OBLid", (3.25, 0.5, 3.25), (2.0, 1.6, 0.2), M("kraft_lid", "#b8894f", 0.8), root, bevel=0.08, rot=(0, 70, 0))
        B("OBLidTw", (3.3, 0.52, 0.16), (2.0, 1.6, 0.2), tw, root, bevel=0.0, rot=(0, 70, 0))
        for k in range(4):
            sphere(f"OBSmoke{k}", 0.25 + k * 0.08, T(-0.4 + math.sin(k) * 0.3, 2.7 + k * 0.5, -0.2), M("smoke_l", "#c2c6ce", 0.95), root, segs=8)

    def cookie(root, gold=True):
        c = C("Cookie", 0.32, 0.1, (0, 0.05, 0), GOLDC() if gold else BLUEC(), root, segs=16, bevel=0.0)
        for k in range(4):
            sphere(f"Chip{k}", 0.05, T(math.cos(k * 1.7) * 0.17, 0.1, math.sin(k * 1.7) * 0.17), M("chip", "#8a4a1a", 0.7), root, segs=6)
        return c

    def cookie_gold(root):
        cookie(root, True)
        sphere("Glow", 0.55, T(0, 0.05, 0), M("cglow", "#ffd060", 0.5, emit="#ffb030", es=0.6), root, scale=(1, 1, 0.25), segs=12)

    def cookie_blue(root):
        cookie(root, False)

    def cookie_tray(root):
        """A round silver tray with the two cookies: blue (left, -x) and gold (right, +x). Origin under the tray."""
        C("Tray", 0.9, 0.08, (0, 0.04, 0), M("steel", "#d8dce2", 0.25, 0.8), root, segs=20)
        for sx, gold in ((-1, False), (1, True)):
            g = empty(f"TC{sx}")
            cookie(g, gold)
            g.location = T(sx * 0.42, 0.08, 0)
            g.parent = root
        sphere("TrayGlow", 0.5, T(0.42, 0.2, 0), M("cglow", "#ffd060", 0.5, emit="#ffb030", es=0.6), root, scale=(1, 1, 0.3), segs=12)

    def snowman(root):
        s = SNOW()
        sphere("SM0", 1.1, T(0, 1.0, 0), s, root, segs=12)
        sphere("SM1", 0.8, T(0, 2.5, 0), s, root, segs=12)
        sphere("SM2", 0.58, T(0, 3.6, 0), s, root, segs=12)
        for sx in (-1, 1):
            sphere(f"SMEye{sx}", 0.07, T(sx * 0.2, 3.75, 0.52), INK(), root, segs=6)
            B(f"SMArm{sx}", (1.1, 0.08, 0.08), (sx * 1.2, 2.7, 0), M("twig", "#6a4a32", 0.8), root, bevel=0.0, rot=(0, -sx * 25, 0))
        bs.cone("SMNose", 0.1, 0.0, 0.5, (0, 3.6, 0.75), M("carrot", "#ff8a2a", 0.6), root, segs=8).rotation_euler = (math.radians(90), 0, 0)
        torus("SMScarf", 0.55, 0.14, T(0, 3.1, 0), M("scarf", "#e8352c", 0.7), root, rot=(0, 0, 0), segs=(16, 5))
        C("SMHat", 0.4, 0.5, (0, 4.3, 0), M("hat_blue", "#2f5fa8", 0.6), root, segs=12)
        C("SMHatBrim", 0.6, 0.08, (0, 4.05, 0), M("hat_blue", "#2f5fa8", 0.6), root, segs=12)
        for k in range(3):
            sphere(f"SMBtn{k}", 0.07, T(0, 2.2 + k * 0.3, 0.78 - abs(k - 1) * 0.04), INK(), root, segs=6)

    def snowman_melt(root):
        """What is left: a slushy puddle, the scarf, the hat, the carrot, two twigs."""
        sphere("Puddle", 1.5, T(0, 0.02, 0), M("slush", "#bfe0f6", 0.15, emit="#9fd0f0", es=0.2), root, scale=(1, 1, 0.06), segs=14)
        sphere("Slush", 0.7, T(0.2, 0.1, -0.2), SNOW(), root, scale=(1, 1, 0.35), segs=10)
        torus("SMScarf", 0.5, 0.14, T(-0.4, 0.12, 0.3), M("scarf", "#e8352c", 0.7), root, rot=(0, 0, 0), segs=(16, 5))
        C("SMHat", 0.4, 0.5, (0.6, 0.25, 0.4), M("hat_blue", "#2f5fa8", 0.6), root, segs=12)
        B("SMNose", (0.12, 0.12, 0.5), (-0.2, 0.08, 0.9), M("carrot", "#ff8a2a", 0.6), root, bevel=0.04)
        for sx in (-1, 1):
            B(f"SMArm{sx}", (1.1, 0.08, 0.08), (sx * 0.9, 0.06, -0.6), M("twig", "#6a4a32", 0.8), root, bevel=0.0, rot=(0, 0, sx * 30))

    def bed_(root, flat=False):
        """Blokko's bed (dragged into the yard): wood frame, mattress, a blue star blanket, a pillow. 3 x 1.6 x 5.4.
        flat: squashed flat by a sleeping dragon (bent legs, a dip in the middle)."""
        wood, k = M("bedwood", "#a8703e", 0.7), (0.4 if flat else 1.0)
        B("BedFrame", (3.0, 0.5 * k, 5.4), (0, 0.6 * k, 0), wood, root, bevel=0.06)
        B("BedHead", (3.0, 2.0 * k, 0.3), (0, 1.2 * k, -2.6), wood, root, bevel=0.08, rot=(-40 if flat else 0, 0, 0))
        B("BedMat", (2.8, 0.45 * k, 5.1), (0, 1.05 * k, 0), M("mattress", "#f4f4f2", 0.7), root, bevel=0.12)
        B("Blanket", (2.9, 0.2, 3.4), (0, 1.35 * k, 0.8), M("blanket", "#3f6fd8", 0.75), root, bevel=0.08)
        for i in range(5):
            star(f"BStar{i}", 0.25, 0.11, 0.04, T(-0.9 + (i % 3) * 0.9, 1.47 * k, -0.2 + i * 0.6), M("bstar", "#ffd34d", 0.6), root, rot=(0, 0, 0))
        B("Pillow", (2.0, 0.45 * k, 0.9), (0, 1.45 * k, -1.9), M("pillow", "#ffffff", 0.7), root, bevel=0.18)
        for sx in (-1, 1):
            for sz in (-1, 1):
                B(f"BedLeg{sx}{sz}", (0.3, 0.4 * k, 0.3), (sx * 1.3, 0.2 * k, sz * 2.5), wood, root, bevel=0.03, rot=(0, (sx * 25 if flat else 0), 0))

    def bed(root):
        bed_(root)

    def bed_flat(root):
        bed_(root, flat=True)

    def balloon(root):
        """The Sky Fair balloon: a wicker basket (3.2 x 1.8 x 3.2, floor y 0.2, rim y 2.0) under a striped envelope
        (centre y 13, r 7), ropes from the rim to the envelope skirt, a burner, a snapped tether hanging off the side.
        Origin on the ground under the basket; kids stand inside on y 0.25 (parent actors to the prop)."""
        wick, wick2 = M("wicker", "#c8945a", 0.85), M("wicker_d", "#9a6a3a", 0.85)
        B("BasketFloor", (3.2, 0.2, 3.2), (0, 0.1, 0), wick2, root, bevel=0.03)
        for sz in (-1, 1):
            B(f"BasketZ{sz}", (3.2, 1.8, 0.18), (0, 1.1, sz * 1.52), wick, root, bevel=0.05)
            B(f"BasketX{sz}", (0.18, 1.8, 2.9), (sz * 1.52, 1.1, 0), wick, root, bevel=0.05)
        for sz in (-1, 1):
            for k in range(3):
                B(f"BasketBand{sz}{k}", (3.24, 0.08, 0.2), (0, 0.5 + k * 0.6, sz * 1.53), wick2, root, bevel=0.0)
                B(f"BasketBandX{sz}{k}", (0.2, 0.08, 2.94), (sz * 1.53, 0.5 + k * 0.6, 0), wick2, root, bevel=0.0)
        B("BasketRimZ0", (3.4, 0.24, 0.3), (0, 2.05, -1.52), M("rimleather", "#7a3a22", 0.7), root, bevel=0.06)
        B("BasketRimZ1", (3.4, 0.24, 0.3), (0, 2.05, 1.52), M("rimleather", "#7a3a22", 0.7), root, bevel=0.06)
        B("BasketRimX0", (0.3, 0.24, 3.0), (-1.52, 2.05, 0), M("rimleather", "#7a3a22", 0.7), root, bevel=0.06)
        B("BasketRimX1", (0.3, 0.24, 3.0), (1.52, 2.05, 0), M("rimleather", "#7a3a22", 0.7), root, bevel=0.06)
        rope = M("rope", "#e8d8b0", 0.8)
        for sx in (-1, 1):
            for sz in (-1, 1):
                p0 = (sx * 1.5, 2.1, sz * 1.5)
                p1 = (sx * 3.2, 6.6, sz * 3.2)
                L = math.dist(p0, p1)
                ob = C(f"Rope{sx}{sz}", 0.05, L, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2), rope, root, segs=6, bevel=0.0)
                from mathutils import Vector
                dv = Vector(T(*p1)) - Vector(T(*p0))
                ob.rotation_mode = "QUATERNION"
                ob.rotation_quaternion = dv.to_track_quat("Z", "Y")
        C("Burner", 0.4, 0.6, (0, 4.6, 0), M("steel", "#d8dce2", 0.25, 0.8), root, segs=12)
        sphere("Flame", 0.32, T(0, 5.1, 0), M("flame", "#ffb040", 0.4, emit="#ff8a20", es=4.0), root, scale=(1, 1, 1.4), segs=8)
        cols = ["#e8352c", "#ffd34d", "#3fb8a8", "#ffffff", "#6a8ad8", "#ff8a2a"]
        for k in range(12):  # envelope: 12 vertical gores, each a stretched slice
            a = 2 * math.pi * (k + 0.5) / 12
            s = sphere(f"Gore{k}", 7.0, T(0, 13.0, 0), M("gore_" + cols[k % 6].lstrip("#"), cols[k % 6], 0.55), root, scale=(1, 1, 1.12), segs=24)
            me = s.data   # keep only the slice of this gore (the verts are on a sphere round the object origin)
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            a0, a1 = a - math.pi / 12, a + math.pi / 12
            kill = []
            for f in bm.faces:
                cx = sum(v.co.x for v in f.verts) / len(f.verts)
                cy = sum(v.co.y for v in f.verts) / len(f.verts)
                ang = math.atan2(cy, cx) % (2 * math.pi)
                lo, hi = a0 % (2 * math.pi), a1 % (2 * math.pi)
                inside = lo <= ang < hi if lo < hi else (ang >= lo or ang < hi)
                if not inside:
                    kill.append(f)
            bmesh.ops.delete(bm, geom=kill, context="FACES")
            bm.to_mesh(me)
            bm.free()
        C("Skirt", 3.4, 1.4, (0, 6.9, 0), M("gore_e8352c", "#e8352c", 0.55), root, segs=16, r2=4.6, bevel=0.0)
        sphere("Crown", 1.2, T(0, 20.7, 0), M("gore_ffd34d", "#ffd34d", 0.55), root, scale=(1, 1, 0.4), segs=12)
        for k in range(8):   # a ring of little flags round the envelope's belly
            a = 2 * math.pi * k / 8
            c = cols[(k + 2) % 6]
            r6.tri(f"BFlag{k}", 0.9, 1.1, 0.05, T(math.cos(a) * 7.05, 12.4, math.sin(a) * 7.05), M("flag_" + c.lstrip("#"), c, 0.7), root,
                   rot=(0, 0, -math.degrees(a) + 90))
        B("TetherEnd", (0.1, 2.6, 0.1), (1.75, 0.8, 0.0), rope, root, bevel=0.0, rot=(0, 25, 0))

    def bolt(root):
        """Cartoon lightning bolt (glowing yellow zigzag), ~9 tall, origin at the bottom tip."""
        m = M("bolt", "#fff4a0", 0.3, emit="#ffe060", es=6.0)
        pts = [(0, 0), (1.2, 2.6), (0.2, 3.2), (1.6, 6.0), (0.5, 6.4), (1.8, 9.0)]
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            ang = math.degrees(math.atan2(x1 - x0, y1 - y0))
            B(f"Bolt{i}", (0.45, L + 0.3, 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, 0), m, root, bevel=0.0, rot=(0, -ang, 0))

    def sock(root):
        """A striped kid's sock (Blokko's), lying flat, ~1.1 long. Origin under its middle."""
        for k in range(4):
            c = "#e8352c" if k % 2 == 0 else "#ffffff"
            B(f"SockBand{k}", (0.32, 0.18, 0.18), (0, 0.09, -0.36 + k * 0.18), M("sock_" + c.lstrip("#"), c, 0.8), root, bevel=0.04)
        B("SockFoot", (0.32, 0.18, 0.4), (0.12, 0.09, 0.32), M("sock_e8352c", "#e8352c", 0.8), root, bevel=0.06, rot=(0, 0, -30))

    def balloons(root):
        """Three party balloons on strings (plain colours), grip (string ends) at the origin, ~3.4 tall."""
        for k, (x, z, c) in enumerate(((-0.35, 0.0, "#e8352c"), (0.3, 0.1, "#3fb8a8"), (0.0, -0.3, "#ffd34d"))):
            top = (x, 2.9 + (k % 2) * 0.4, z)
            sphere(f"Bal{k}", 0.42, T(*top), M("bal_" + c.lstrip("#"), c, 0.3), root, scale=(1, 1, 1.2), segs=12)
            B(f"BalKnot{k}", (0.1, 0.12, 0.1), (top[0], top[1] - 0.52, top[2]), M("bal_" + c.lstrip("#"), c, 0.3), root, bevel=0.02)
            L = math.dist((0, 0, 0), (top[0], top[1] - 0.55, top[2]))
            from mathutils import Vector
            ob = C(f"BalStr{k}", 0.012, L, (top[0] / 2, (top[1] - 0.55) / 2, top[2] / 2), M("string", "#f4f4f2", 0.6), root, segs=4, bevel=0.0)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = Vector(T(top[0], top[1] - 0.55, top[2])).to_track_quat("Z", "Y")

    items = {"dragon_baby": mk(), "dragon_baby_scared": mk(face="scared"), "dragon_baby_sleep": mk(face="sleep"), "dragon_baby_open": mk(face="open"),
             "dragon_big": mk(hat=True), "dragon_big_scared": mk(face="scared", hat=True), "dragon_big_sleep": mk(face="sleep", hat=True),
             "dragon_big_open": mk(face="open", hat=True),
             "pd_teal_glasses": mk("teal", glasses=True), "pd_teal": mk("teal"), "pd_purple": mk("purple"), "pd_green": mk("green"), "pd_blue": mk("blue"),
             "big_teal": mk("teal", "scared"), "big_purple": mk("purple", "scared"), "big_green": mk("green", "scared"), "big_blue": mk("blue", "scared"),
             "sunglasses": sunglasses, "butterfly": butterfly, "box_open": box_open, "cookie_tray": cookie_tray, "cookie_gold": cookie_gold,
             "cookie_blue": cookie_blue, "snowman": snowman, "snowman_melt": snowman_melt, "bed": bed, "bed_flat": bed_flat, "balloon": balloon, "bolt": bolt, "sock": sock, "balloons": balloons}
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
    elif [k for k in only if k not in ("street", "square", "sky")]:
        props([k for k in only if k not in ("street", "square", "sky")])
    for k, fn in (("street", street), ("square", square), ("sky", sky)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:22s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
