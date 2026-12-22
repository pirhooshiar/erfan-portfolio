"""Sets + story props for "Short King" (In This Town, Eleven Makes You a GIANT; Roblox style, original, no logos).

    blender -b --factory-startup -P blender/build_king.py                      # everything
    blender -b --factory-startup -P blender/build_king.py -- square props      # only some
    (or bpyenv/bin/python blender/build_king.py -- ...)

Built by REUSE (owner, Dec 22), two new builds only (the bell tower interior, the tiny door):
- square = the Honey Cup square (build_honey.square = the Gold Door square re-dressed) re-dressed again: the Honey Cup
  pavilion and the old fog-bell tower are stripped and the bell tower is rebuilt over the school gate as a stone gate
  tower (same stone, bands, teal spire): a passage the school path runs through, the town bell (prop honey/bell) hanging
  LOW in the passage (lip at y ~6.4: every giant bonks it, Blokko walks under), a clock face (hands are props), an open
  belfry with a gear, the big door on the right leg, and the tiny door (prop) on the left leg. String lights, lanterns.
- street = the Small Box porch (honey/porch, the grass version) re-dressed as Blokko's street: road + sidewalks, Kai's
  cottage (a small orange house whose front roof middle "KaiRoofMid*" is stripped per shot for the roof burst), the
  low garden wall (sunset), a basketball hoop, mailbox, lamps.
- tower_in = NEW: the inside of the bell tower, built for a four-foot kid. Room A (origin): the tiny door from inside,
  tiny spiral stairs with tiny handrails, tiny sconces, a tiny chair. Room B (x 40): the top, the giant gear (prop),
  the crank at Blokko's height (prop), the crown wall: eleven little gold crowns on plaques, one empty glowing slot.

Props (assets/king/<prop>.glb): tiny_door, tiny_door_open (NEW: a four-foot door with frame, dark inside), gear, crank,
crown, ladder, brick, rubble, shingle, hoop, bus_seat, gold_wave, clock_min, clock_hr, milk, juice, bench, chalk,
chalk_up, bump, sign (plain, no words), long_arm, monkey_bars, bell_crack, nameplate (SHORT KING), letter_B, letter_L, letter_O, letter_K (real font Inter Black; not AI text).
Reused props (not built here): honey/bell (the bell), ggd/crack (the crack on the bell), cast/props/bus_town (size 2),
sbx/gold_rush (gold snow).

Conventions as build_honey.py: positions in THREE.JS coordinates through T(x, y, z); every set is built round the origin
with its own floor (shots: "ground": false). Props face +z, origin on the ground under their middle unless noted.

Square (Three coords): plaza y 0; school front wall z -38 (doors x +-1.15, top 5.4). Gate tower centred (0, -22),
z -26..-18 (front face z -18), legs x +-3.5..+-9 (height 9.5), passage x -3.5..3.5, soffit y 9.5; the bell hangs from
(0, 9.5, -22) (honey/bell, size 1.4: lip y ~6.4). Body y 12.5..24.5 (front z -18.5); clock centre (0, 19.0, -18.45);
belfry y 24.5..29.5; spire tip y ~37. Big door on the right leg (6.25, 0, -17.9) 3.4 x 6.8. Tiny door (prop) at
(-6.25, 0, -17.9), opening 4.0 x 4.6. Crowd area x -16..16, z -12..16 (benches at x +-20).
Street: = sbx porch (deck top y 0.6, x -7..7, z -5..3; door x -1.5..1.5 in the wall z -5, 3 x 5.4); fence z 12 (gate
|x| < 3); road z 15.4..27.6 (centre z 21.5), sidewalks either side; houses across z 34. Kai's cottage x 23..37,
front wall z 2.5 (door 3.4 x 3.8 open at x 30), walls 4.4 high, ridge y 7.0 at z -2 (along x); roof hole middle
x 27.4..32.6. Low garden wall x -22..-10, z 7, top y 1.3. Hoop prop goes at (-16, 0, 1) facing +z.
Tower_in: room A floor y 0, x -8..8, z -8..8, ceiling y 10; tiny door (inside face) at (0, 0, 7.9); spiral stairs
round (3.6, -3.2) r 2.7 up to y 7.6 (step rise 0.48); handrail top 1.8 above each step. Room B floor y 0,
x 30..50, z -9..9, walls 14: gear (prop) at (40, 7.6, -8.0) r 6; crank (prop) axle at (34.6, 2.9, -7.2) (pinion
meshes the gear); Blokko works it standing at (34.6, 0, -4.4) facing -z; crown wall on x 30.2 facing +x: crowns at
z -5.4 / -2.0 / 1.4 / 4.8, rows y 8.4 / 6.2 / 4.0; the empty slot is the bottom-right one, plaque centre (30.45, 3.3, 4.8).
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
from r6 import empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (town kit: building, tree, lamp, window_grid)
import build_sbx as bs  # noqa: E402  (cone, strand, mound)
import build_honey as bh  # noqa: E402  (square, porch: the sets this episode re-dresses)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "king")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("kg_" + name, col, rough, metal, emit, es)


STONE = lambda: M("stone", "#8a8f99", 0.9)  # noqa: E731   (the honey bell tower's stone)
STONE_D = lambda: M("stone_d", "#6f747e", 0.9)  # noqa: E731
STONE_L = lambda: M("stone_l", "#a9adb6", 0.9)  # noqa: E731
TEAL = lambda: M("roof_teal", "#3f8a8a", 0.7)  # noqa: E731
GOLD = lambda: M("gold", "#f0bd45", 0.28, 0.9)  # noqa: E731
GOLDGLOW = lambda: M("goldglow", "#ffe29a", 0.3, 0.2, emit="#ffc44a", es=2.6)  # noqa: E731
WOOD = lambda: M("wood", "#8a5a32", 0.7)  # noqa: E731
WOOD_D = lambda: M("wood_d", "#5e3c22", 0.75)  # noqa: E731
IRON = lambda: M("iron", "#2f3640", 0.5, 0.5)  # noqa: E731
INK = lambda: M("ink", "#1b1c22", 0.6)  # noqa: E731
DARK = lambda: M("dark_in", "#120e1c", 0.9)  # noqa: E731
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def with_export_hook(build_fn, dress_fn, out_name, root_name, strip=()):
    """Run a set builder from another episode, but before it exports: delete the objects whose names start with
    `strip`, add our dressing (dress_fn(root)) to its root empty, and export to assets/king/<out_name>.glb."""
    orig_export = r6.export

    def hooked(path, root_names=None):
        root = bpy.data.objects[root_name]
        kill = [o for o in bpy.data.objects if o.name.startswith(tuple(strip))] if strip else []
        for o in kill:
            bpy.data.objects.remove(o, do_unlink=True)
        dress_fn(root)
        orig_export(os.path.join(OUT, f"{out_name}.glb"), root_names)
    r6.export = hooked
    try:
        build_fn(out_name)
    finally:
        r6.export = orig_export


# ------------------------------------------------------------------ square (the Honey square, re-dressed)
def gate_tower(root):
    st, st2, st3 = STONE(), STONE_D(), STONE_L()
    z0 = -22.0
    for sx in (-1, 1):   # the two legs (the passage between them is the school gate)
        B(f"GateLeg{sx}", (5.5, 9.5, 8.0), (sx * 6.25, 4.75, z0), st, root, bevel=0.1)
        B(f"GateLegBase{sx}", (5.9, 0.8, 8.4), (sx * 6.25, 0.4, z0), st2, root, bevel=0.06)
        for k in range(3):
            B(f"GateLegBand{sx}{k}", (5.7, 0.3, 8.2), (sx * 6.25, 3.0 + k * 2.6, z0), st2, root, bevel=0.04)
        # pilaster caps at the passage edge
        B(f"GateJamb{sx}", (0.6, 9.5, 8.2), (sx * 3.65, 4.75, z0), st3, root, bevel=0.06)
    B("GateSpan", (18.0, 3.0, 8.0), (0, 11.0, z0), st, root, bevel=0.1)
    B("GateSoffit", (7.0, 0.3, 7.6), (0, 9.62, z0), M("soffit", "#5a5f69", 0.9), root, bevel=0.0)
    for k in range(7):   # arch voussoirs over the passage, front and back
        a = math.pi * (k + 0.5) / 7
        for sz in (-1, 1):
            B(f"Vous{k}{sz}", (1.0, 0.7, 0.3), (-3.3 * math.cos(a), 9.5 + 0.9 * math.sin(a), z0 + sz * 4.05), st3, root, bevel=0.04,
              rot=(0, -math.degrees(a) + 90, 0))
    B("BellYoke", (4.0, 0.5, 0.5), (0, 9.35, z0), WOOD_D(), root, bevel=0.05)
    # the body, bands, cornice
    B("GateBody", (15.0, 12.0, 7.0), (0, 18.5, z0), st, root, bevel=0.1)
    for k in range(3):
        B(f"GateBand{k}", (15.4, 0.4, 7.4), (0, 12.7 + k * 4.0, z0), st2, root, bevel=0.05)
    B("GateCornice", (16.0, 0.7, 8.0), (0, 24.6, z0), st2, root, bevel=0.08)
    # clock face (ticks only, no numbers; the hands are props clock_min / clock_hr at (0, 19.0, -18.3))
    cc = C("ClockFace", 2.6, 0.3, (0, 19.0, -18.55), M("clockface", "#fff6e2", 0.5, emit="#ffe8b0", es=0.6), root, segs=32)
    cc.rotation_euler = (math.radians(90), 0, 0)
    tr = torus("ClockRim", 2.65, 0.22, T(0, 19.0, -18.45), GOLD(), root, rot=(90, 0, 0), segs=(40, 6))  # noqa: F841
    for k in range(12):
        a = 2 * math.pi * k / 12
        B(f"ClockTick{k}", (0.16, 0.5 if k % 3 else 0.8, 0.06), (math.sin(a) * 2.1, 19.0 + math.cos(a) * 2.1, -18.38), INK(), root, bevel=0.0,
          rot=(0, math.degrees(a), 0))
    sphere("ClockPin", 0.18, T(0, 19.0, -18.3), GOLD(), root, segs=8)
    # lit slit windows on the body sides
    for sx in (-1, 1):
        for k in range(2):
            B(f"GateSlit{sx}{k}", (0.6, 1.8, 0.2), (sx * 5.2, 15.0 + k * 5.2, -18.45), M("slitlit", "#ffe2a0", 0.4, emit="#ffc56a", es=1.8), root, bevel=0.0)
    # the belfry: four pillars, a gear inside, the roof, a teal spire, a gold finial
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"BelfryPillar{sx}{sz}", (1.4, 5.0, 1.4), (sx * 6.2, 27.0, z0 + sz * 2.6), st, root, bevel=0.08)
    B("BelfryFloor", (14.0, 0.4, 6.4), (0, 24.9, z0), st2, root, bevel=0.0)
    bg = C("BelfryGear", 2.6, 0.6, (0, 27.2, z0), M("brass", "#c8963a", 0.35, 0.8), root, segs=20)
    bg.rotation_euler = (math.radians(90), 0, 0)
    for k in range(10):
        a = 2 * math.pi * k / 10
        B(f"BelfryTooth{k}", (0.7, 0.9, 0.6), (math.cos(a) * 2.9, 27.2 + math.sin(a) * 2.9, z0), M("brass", "#c8963a", 0.35, 0.8), root, bevel=0.03,
          rot=(0, -math.degrees(a), 0))
    B("BelfryRoof", (15.6, 0.8, 8.0), (0, 29.9, z0), st2, root, bevel=0.1)
    bs.cone("GateSpire", 6.8, 0.2, 7.0, (0, 33.8, z0), TEAL(), root, segs=4)
    sphere("GateFinial", 0.7, T(0, 37.6, z0), GOLDGLOW(), root, segs=10)
    # the big door (right leg): planks, iron bands, ring handle
    dx = 6.25
    B("BigDoor", (3.4, 6.8, 0.3), (dx, 3.4, -17.85), WOOD(), root, bevel=0.05)
    cy = C("BigDoorTop", 1.7, 0.3, (dx, 6.8, -17.85), WOOD(), root, segs=20)
    cy.rotation_euler = (math.radians(90), 0, 0)
    for k in range(3):
        B(f"BigDoorBand{k}", (3.5, 0.25, 0.1), (dx, 1.2 + k * 2.4, -17.66), IRON(), root, bevel=0.0)
    torus("BigDoorRing", 0.35, 0.07, T(dx + 1.0, 3.4, -17.6), IRON(), root, rot=(90, 0, 0), segs=(14, 4))
    B("BigDoorArch", (4.2, 0.5, 0.4), (dx, 8.7, -17.85), st3, root, bevel=0.05)
    # string lights across the gate front + lanterns either side of the passage
    bs.strand(root, "GateLights", (-9, 12.4, -17.7), (9, 12.4, -17.7), sag=0.9, step=0.9, r=0.13)
    for sx in (-1, 1):
        C(f"GateLantern{sx}", 0.45, 1.0, (sx * 3.6, 6.6, -17.5), M("lantern_glow", "#ffe0a0", 0.3, emit="#ffb040", es=3.5), root, segs=6)
        bs.cone(f"GateLanternCap{sx}", 0.6, 0.1, 0.5, (sx * 3.6, 7.35, -17.5), IRON(), root, segs=6)
    # the school path: a stone path from the plaza through the passage to the school steps
    B("SchoolPath", (6.0, 0.06, 26.0), (0, 0.03, -25.0), M("pathstone", "#c8b89a", 0.85), root, bevel=0.0)


def dress_square(root):
    gate_tower(root)
    # a few more plaza dressings where the Honey Cup stood: a ring of planters + a lamp pair
    for k, x in enumerate((-8, 8)):
        B(f"KPlanter{k}", (3.0, 1.0, 3.0), (x, 0.5, -8), bp.M("planter", "#b5a892", 0.7), root, bevel=0.15)
        bp.tree(root, f"KTree{k}", x, -8, h=7.5, r=2.3, col="#5fae4a")
    for k, x in enumerate((-12, 12)):
        bp.lamp(root, f"KLamp{k}", x, -14)


def square(name="square"):
    strip = ("Cup", "Canopy", "Comb", "HoneyPot", "WaterJug", "ClothHex", "Bell", "GPicket", "GRail", "Goat", "Hay", "Mayor")
    with_export_hook(bh.square, dress_square, name, "honey_square", strip=strip)


# ------------------------------------------------------------------ street (the Small Box porch, grass, re-dressed)
def cottage(root):
    """Kai's cottage: orange walls 4.4 high, gable roof along x (ridge y 7 at z -2), open front door; the front roof
    slope is three pieces (KaiRoofL / KaiRoofMid / KaiRoofR) so a shot can strip the middle (the roof burst)."""
    cx, zf, zb = 30.0, 2.5, -6.5
    wall = M("kai_wall", "#f08a3a", 0.8)
    trim = M("trim_w", "#f4f1ea", 0.6)
    B("KaiFloor", (14.0, 0.2, 9.0), (cx, 0.1, -2.0), M("kai_floor", "#c89a6a", 0.8), root, bevel=0.0)
    B("KaiWallB", (14.0, 4.4, 0.5), (cx, 2.2, zb), wall, root, bevel=0.05)
    for sx in (-1, 1):
        B(f"KaiWallS{sx}", (0.5, 4.4, 9.0), (cx + sx * 7.0, 2.2, -2.0), wall, root, bevel=0.05)
        # gable triangles (stepped blocks)
        for k in range(5):
            w = 9.0 * (1 - (k + 0.5) / 5)
            B(f"KaiGable{sx}{k}", (0.5, 0.52, w), (cx + sx * 7.0, 4.4 + 0.26 + k * 0.52, -2.0), wall, root, bevel=0.0)
    # front wall with an open doorway (x 28.3..31.7, up to 3.8) and two lit windows
    B("KaiWallFL", (5.3, 4.4, 0.5), (cx - 4.35, 2.2, zf), wall, root, bevel=0.05)
    B("KaiWallFR", (5.3, 4.4, 0.5), (cx + 4.35, 2.2, zf), wall, root, bevel=0.05)
    B("KaiWallFT", (3.4, 0.6, 0.5), (cx, 4.1, zf), wall, root, bevel=0.05)
    B("KaiDoorDark", (3.4, 3.8, 0.1), (cx, 1.9, zb + 0.3), DARK(), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"KaiDoorTrim{sx}", (0.3, 4.0, 0.6), (cx + sx * 1.85, 2.0, zf), trim, root, bevel=0.03)
        B(f"KaiWin{sx}", (2.0, 1.8, 0.2), (cx + sx * 4.4, 2.5, zf + 0.2), M("winlit", "#ffe2a8", 0.4, emit="#ffc870", es=1.4), root, bevel=0.0)
        B(f"KaiWinF{sx}", (2.4, 2.2, 0.15), (cx + sx * 4.4, 2.5, zf + 0.15), trim, root, bevel=0.03)
        bh.flower_box(root, f"KaiBox{sx}", cx + sx * 4.4, 1.3, zf + 0.6, w=2.2, seed=50 + sx)
    B("KaiDoorTop", (4.0, 0.3, 0.6), (cx, 4.0, zf + 0.05), trim, root, bevel=0.03)
    # roof: back slope one piece, front slope in three (the middle one is the burst hole)
    rf = M("kai_roof", "#5a6aa8", 0.75)
    slope = math.degrees(math.atan2(7.0 - 4.4, 4.5))
    L = math.hypot(4.5, 2.6) + 0.9
    B("KaiRoofBack", (15.0, 0.35, L), (cx, 5.7, -4.25 - 0.2), rf, root, bevel=0.04, rot=(-slope, 0, 0))
    for nm, x0, x1 in (("KaiRoofL", 22.5, 27.4), ("KaiRoofMid", 27.4, 32.6), ("KaiRoofR", 32.6, 37.5)):
        B(nm, (x1 - x0, 0.35, L), ((x0 + x1) / 2, 5.7, 0.25 + 0.2), rf, root, bevel=0.03, rot=(slope, 0, 0))
    for k in range(4):  # shingle rows on the middle piece (stripped with it)
        u = (k + 0.5) / 4
        B(f"KaiRoofMidRow{k}", (5.2, 0.1, 0.3), (cx, 4.4 + 2.6 * (1 - u) + 0.32, 2.75 - 4.5 * (1 - u) + 0.1), M("kai_roof_d", "#4a5a98", 0.75), root,
          bevel=0.0, rot=(slope, 0, 0))
    B("KaiRidge", (15.2, 0.4, 0.6), (cx, 7.15, -2.0), M("kai_roof_d", "#4a5a98", 0.75), root, bevel=0.05)
    B("KaiChimney", (1.2, 2.6, 1.2), (cx + 4.5, 7.0, -4.2), M("brick", "#c45a42", 0.85), root, bevel=0.05)
    # inside: a bed (where half of Kai sleeps), a rug
    B("KaiBed", (3.0, 0.8, 5.2), (cx - 3.5, 0.6, -3.5), M("bed_or", "#3fb8a8", 0.7), root, bevel=0.1)
    B("KaiRug", (4.0, 0.06, 3.0), (cx, 0.23, 0.0), M("rug_k", "#ffd34d", 0.8), root, bevel=0.0)


def dress_street(root):
    side, road = M("sidewalk", "#d8dee8", 0.85), M("road", "#5a6272", 0.9)
    B("WalkNear", (160, 0.12, 3.0), (0, 0.06, 13.9), side, root, bevel=0.0)
    B("Road", (160, 0.1, 12.2), (0, 0.05, 21.5), road, root, bevel=0.0)
    B("WalkFar", (160, 0.12, 3.0), (0, 0.06, 29.1), side, root, bevel=0.0)
    for i in range(14):
        B(f"Dash{i}", (3.0, 0.02, 0.3), (-65 + i * 10, 0.11, 21.5), M("dash", "#f4f1ea", 0.7), root, bevel=0.0)
    B("Path", (3.6, 0.1, 7.0), (0, 0.06, 8.5), M("pathstone", "#c4c8d2", 0.85), root, bevel=0.0)
    C("MailPost", 0.16, 2.4, (4.6, 1.2, 13.8), M("mailpost", "#6a4a32", 0.8), root, segs=8)
    B("MailBox", (1.0, 0.9, 1.6), (4.6, 2.75, 13.8), M("mailbox", "#3a6ad8", 0.45, 0.2), root, bevel=0.2)
    B("MailFlag", (0.08, 0.7, 0.35), (5.14, 3.2, 13.6), M("mailflag", "#e8352c", 0.5), root, bevel=0.0)
    for k, x in enumerate((-30, 30, 54, -54)):
        bp.lamp(root, f"StLamp{k}", x, 29.6)
    bp.lamp(root, "StLampN", 18.0, 14.6)
    bp.lamp(root, "StLampW", -26.0, 14.6)
    cottage(root)
    # the low garden wall (sunset): stone, a cap, flowers behind it
    B("LowWall", (12.0, 1.1, 1.0), (-16.0, 0.55, 7.0), M("lowwall", "#b8a88a", 0.85), root, bevel=0.08)
    B("LowWallCap", (12.4, 0.2, 1.3), (-16.0, 1.2, 7.0), M("lowcap", "#d8ccb4", 0.8), root, bevel=0.05)
    bh.flower_box(root, "LowWallFl", -16.0, 0.4, 5.6, w=11.0, seed=7)
    # driveway (hoop prop stands at its end) and a bike
    B("Drive", (6.0, 0.08, 10.0), (-16.0, 0.05, 0.0), M("drive", "#b8bcc6", 0.85), root, bevel=0.0)
    for k, (x, z, h) in enumerate(((-36, -6, 9), (44, -10, 10), (16, -12, 8))):
        bp.tree(root, f"StTree{k}", x, z, h=h, r=2.8, col=["#5fae4a", "#4f9e3e", "#6dbb52"][k])


def street(name="street"):
    with_export_hook(bh.porch, dress_street, name, "sbx_porch")


# ------------------------------------------------------------------ tower_in (NEW: the inside of the bell tower)
def tower_in(name="tower_in"):
    r6.reset()
    root = empty("kg_tower_in")
    brick, brick2 = M("in_brick", "#b8784a", 0.85), M("in_brick2", "#9a603a", 0.85)
    floor = M("in_floor", "#7a5236", 0.75)
    moon = M("moonwin", "#bfe0ff", 0.3, emit="#9fd0ff", es=1.6)
    sconce = M("sconce", "#ffe0a0", 0.3, emit="#ffb040", es=3.2)
    # ---- room A: the foyer (tiny door, tiny stairs)
    B("AFloor", (16.4, 0.3, 16.4), (0, -0.15, 0), floor, root, bevel=0.0)
    for i in range(8):
        B(f"AFloorBoard{i}", (0.06, 0.02, 16.0), (-7 + i * 2, 0.005, 0), M("in_floor_d", "#5e3c22", 0.8), root, bevel=0.0)
    B("AWallB", (16.4, 10.0, 0.5), (0, 5.0, -8.2), brick, root, bevel=0.05)
    for sx in (-1, 1):
        B(f"AWallS{sx}", (0.5, 10.0, 16.4), (sx * 8.2, 5.0, 0), brick, root, bevel=0.05)
    # front wall with the tiny door opening (x -2..2, y 0..4.6), moonlight beyond
    B("AWallFL", (6.2, 10.0, 0.5), (-5.1, 5.0, 8.2), brick, root, bevel=0.05)
    B("AWallFR", (6.2, 10.0, 0.5), (5.1, 5.0, 8.2), brick, root, bevel=0.05)
    B("AWallFT", (4.0, 5.4, 0.5), (0, 7.3, 8.2), brick, root, bevel=0.05)
    B("ADoorNight", (4.0, 4.6, 0.1), (0, 2.3, 8.9), moon, root, bevel=0.0)
    B("ADoorFrameT", (4.6, 0.4, 0.7), (0, 4.8, 8.0), WOOD_D(), root, bevel=0.04)
    for sx in (-1, 1):
        B(f"ADoorFrame{sx}", (0.35, 4.8, 0.7), (sx * 2.15, 2.4, 8.0), WOOD_D(), root, bevel=0.04)
    for k in range(5):  # brick courses (darker lines)
        for nm, sz, pos in (("B", (16.4, 0.12, 0.1), (0, 1.8 + k * 1.8, -7.92)),):
            B(f"ACourse{nm}{k}", sz, pos, brick2, root, bevel=0.0)
    B("ACeiling", (16.4, 0.4, 16.4), (0, 10.2, 0), WOOD_D(), root, bevel=0.0)
    for k in range(4):
        B(f"ABeam{k}", (16.4, 0.5, 0.6), (0, 9.8, -6 + k * 4), WOOD(), root, bevel=0.04)
    # tiny spiral stairs (rise 0.48, wedge treads) round a centre post, tiny handrail posts + rail balls
    sxc, szc, R = 3.6, -3.2, 2.7
    C("StairPost", 0.25, 8.0, (sxc, 4.0, szc), WOOD_D(), root, segs=10)
    stepm, railm = M("step", "#c8965a", 0.7), M("rail", "#ffcf6a", 0.4, 0.6)
    for k in range(16):
        a = math.radians(-90 + k * 24)
        y = 0.48 * (k + 1)
        cxk, czk = sxc + math.cos(a) * R * 0.55, szc + math.sin(a) * R * 0.55
        B(f"Step{k}", (R * 1.05, 0.22, 1.05), (cxk, y - 0.11, czk), stepm, root, bevel=0.03, rot=(0, 0, -math.degrees(a)))
        px, pz = sxc + math.cos(a) * R, szc + math.sin(a) * R
        C(f"Baluster{k}", 0.07, 1.8, (px, y + 0.9, pz), railm, root, segs=6, bevel=0.0)
        sphere(f"RailBall{k}", 0.13, T(px, y + 1.82, pz), railm, root, segs=8)
    B("StairHole", (4.6, 0.45, 4.6), (sxc, 10.2, szc), DARK(), root, bevel=0.0)
    # tiny things: sconces at Blokko's height, a tiny chair, a tiny shelf with tiny books (plain colours), a rug
    for k, (x, z) in enumerate(((-7.9, -3.0), (-7.9, 3.0))):
        B(f"SconceBack{k}", (0.1, 0.6, 0.4), (x, 3.0, z), IRON(), root, bevel=0.0)
        C(f"Sconce{k}", 0.22, 0.5, (x + 0.35, 3.3, z), sconce, root, segs=8)
    B("ChairSeat", (1.2, 0.15, 1.2), (-4.0, 1.0, -5.0), WOOD(), root, bevel=0.03)
    B("ChairBack", (1.2, 1.1, 0.15), (-4.0, 1.6, -5.55), WOOD(), root, bevel=0.03)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"ChairLeg{sx}{sz}", (0.12, 1.0, 0.12), (-4.0 + sx * 0.5, 0.5, -5.0 + sz * 0.5), WOOD(), root, bevel=0.0)
    B("Shelf", (3.0, 0.2, 0.7), (-3.5, 2.6, -7.6), WOOD(), root, bevel=0.03)
    for k in range(6):
        c = ["#e05a5a", "#3fb8a8", "#ffd34d", "#6a8ad8", "#b48aff", "#7aff6a"][k]
        B(f"Book{k}", (0.32, 0.7, 0.5), (-4.6 + k * 0.42, 3.05, -7.6), M("book_" + c.lstrip("#"), c, 0.7), root, bevel=0.02)
    B("ARug", (5.0, 0.05, 3.4), (-2.0, 0.03, 3.0), M("rug_r", "#c84a5a", 0.85), root, bevel=0.0)
    B("ARugIn", (4.2, 0.06, 2.6), (-2.0, 0.035, 3.0), M("rug_g", "#ffcf6a", 0.85), root, bevel=0.0)
    for k, (x, z) in enumerate(((-8.0, -6.0), (8.0, 4.5))):   # round moon windows
        c = C(f"AWin{k}", 0.9, 0.2, (x * 0.99, 6.5, z), moon, root, segs=16)
        c.rotation_euler = (0, math.radians(90), 0)

    # ---- room B: the top (the giant gear, the crank, the crown wall)
    ox = 40.0
    B("BFloor", (20.4, 0.3, 18.4), (ox, -0.15, 0), floor, root, bevel=0.0)
    for i in range(10):
        B(f"BFloorBoard{i}", (0.06, 0.02, 18.0), (ox - 9 + i * 2, 0.005, 0), M("in_floor_d", "#5e3c22", 0.8), root, bevel=0.0)
    B("BWallB", (20.4, 14.0, 0.5), (ox, 7.0, -9.2), brick, root, bevel=0.05)
    B("BWallF", (20.4, 14.0, 0.5), (ox, 7.0, 9.2), brick, root, bevel=0.05)
    B("BWallR", (0.5, 14.0, 18.4), (ox + 10.2, 7.0, 0), brick, root, bevel=0.05)
    B("BWallL", (0.5, 14.0, 18.4), (ox - 10.2, 7.0, 0), M("crownwall", "#7a3a4a", 0.8), root, bevel=0.05)   # the crown wall (deep red)
    for k in range(6):
        B(f"BCourse{k}", (20.4, 0.12, 0.1), (ox, 1.8 + k * 2.0, -8.92), brick2, root, bevel=0.0)
    B("BCeiling", (20.4, 0.4, 18.4), (ox, 14.2, 0), WOOD_D(), root, bevel=0.0)
    for k in range(4):
        B(f"BBeam{k}", (20.4, 0.6, 0.7), (ox, 13.7, -7 + k * 4.6), WOOD(), root, bevel=0.04)
    # the bell rope down through the floor (to the bell below), a gear axle block on the back wall
    C("BellRope", 0.12, 13.0, (ox + 6.5, 6.8, -4.0), M("rope", "#d8b878", 0.9), root, segs=6, bevel=0.0)
    B("AxleBlock", (2.6, 2.6, 0.8), (ox, 7.6, -8.6), IRON(), root, bevel=0.1)
    # crank pedestal (the crank prop's axle at (34.6, 2.9, -7.2)), the floor hole where the tiny stairs arrive
    B("CrankPost", (1.2, 2.4, 1.0), (34.6, 1.2, -8.2), IRON(), root, bevel=0.06)
    B("StairArrive", (4.4, 0.06, 4.4), (33.6, 0.02, 5.6), DARK(), root, bevel=0.0)
    for k in range(4):
        px, pz = 31.6 + (k % 2) * 4.0, 3.6 + (k // 2) * 4.0
        C(f"ArrivePost{k}", 0.08, 1.8, (px, 0.9, pz), M("rail", "#ffcf6a", 0.4, 0.6), root, segs=6, bevel=0.0)
    B("ArriveRail", (4.0, 0.12, 0.12), (33.6, 1.8, 3.6), M("rail", "#ffcf6a", 0.4, 0.6), root, bevel=0.0)
    # the crown wall: 12 plaques, 11 little gold crowns (plain, no names), the empty slot glows
    wx = ox - 9.95
    plaque = M("plaque", "#3a2418", 0.6)
    k = 0
    for r, y in enumerate((8.4, 6.2, 4.0)):
        for c_, z in enumerate((-5.4, -2.0, 1.4, 4.8)):
            empty_slot = (r == 2 and c_ == 3)
            B(f"Plaque{r}{c_}", (0.2, 0.75, 2.6), (wx + 0.15, y - 0.7, z), plaque, root, bevel=0.04)
            B(f"PlaqueRim{r}{c_}", (0.12, 0.95, 2.8), (wx + 0.05, y - 0.7, z), GOLD(), root, bevel=0.03)
            B(f"Shelf{r}{c_}", (0.9, 0.12, 1.6), (wx + 0.45, y - 0.12, z), WOOD(), root, bevel=0.02)
            if empty_slot:
                B("EmptySlotGlow", (0.1, 1.4, 1.6), (wx + 0.08, y + 0.6, z), M("slotglow", "#fff0c0", 0.4, emit="#ffc44a", es=1.2), root, bevel=0.0)
                continue
            crown_geo(root, f"WallCrown{k}", (wx + 0.45, y - 0.06, z), 0.55, yaw=90)
            k += 1
    # big round windows (moon), lanterns at Blokko's height, a tiny bench
    for k, z in enumerate((-5.0, 5.0)):
        c = C(f"BWin{k}", 1.6, 0.2, (ox + 10.0, 8.5, z), moon, root, segs=20)
        c.rotation_euler = (0, math.radians(90), 0)
        torus(f"BWinRim{k}", 1.65, 0.18, T(ox + 9.95, 8.5, z), WOOD_D(), root, rot=(0, 90, 0), segs=(24, 5))
    for k, (x, z) in enumerate(((ox + 9.9, -1.0), (ox + 9.9, 1.0))):
        C(f"BSconce{k}", 0.24, 0.55, (x - 0.35, 3.4, z), sconce, root, segs=8)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ props
def crown_geo(root, nm, pos, s=1.0, yaw=0, glow=False):
    """Little gold crown: a band, five points with gem tips (origin = bottom centre at pos)."""
    g = empty(nm)
    gm = GOLDGLOW() if glow else GOLD()
    C(nm + "Band", 0.62 * s, 0.42 * s, (0, 0.21 * s, 0), gm, g, segs=16, bevel=0.0)
    gems = ["#e8352c", "#3fb8ff", "#3dff7a", "#b48aff", "#e8352c"]
    for i in range(5):
        a = 2 * math.pi * i / 5
        x, z = math.sin(a) * 0.55 * s, math.cos(a) * 0.55 * s
        bs.cone(nm + f"Pt{i}", 0.2 * s, 0.03 * s, 0.5 * s, (x, 0.62 * s, z), gm, g, segs=4)
        sphere(nm + f"Gem{i}", 0.09 * s, T(x, 0.9 * s, z), M("gem_" + gems[i].lstrip("#"), gems[i], 0.2, emit=gems[i], es=1.5), g, segs=6)
        sphere(nm + f"BandGem{i}", 0.07 * s, T(math.sin(a + 0.6) * 0.63 * s, 0.22 * s, math.cos(a + 0.6) * 0.63 * s),
               M("gem_" + gems[(i + 2) % 5].lstrip("#"), gems[(i + 2) % 5], 0.2, emit=gems[(i + 2) % 5], es=1.2), g, segs=6)
    g.location = T(*pos)
    g.rotation_euler = (0, 0, math.radians(yaw))
    g.parent = root


def letter(root, ch):
    """One extruded letter in a real font (Inter Black, OFL; Blender's built-in font if it is missing), glowing gold,
    about 0.62 tall, facing +z, origin at the bottom centre."""
    cu = bpy.data.curves.new("L_" + ch, "FONT")
    cu.body = ch
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT)
    cu.size = 0.85
    cu.extrude = 0.06
    cu.align_x = "CENTER"
    ob = bpy.data.objects.new("Letter" + ch, cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.data.materials.append(M("letter_glow", "#fff0b0", 0.3, 0.2, emit="#ffc23a", es=3.4))
    ob.rotation_euler = (math.radians(90), 0, 0)   # stand the letter up, facing -Y (= +z in three)
    ob.location = (0, 0, 0)
    ob.parent = root


def props(only=None):
    def tiny_door_(root, open_=False):
        """The tiny door: frame 4.6 wide x 5.0 tall round a 4.0 x 4.6 opening, a dark inside, a round-top plank leaf
        hinged on the left (origin = the opening's bottom centre, on the wall face; the frame stands out +z)."""
        fr, leaf = M("tdframe", "#d8ccb4", 0.8), M("tdleaf", "#2f6fb8", 0.6)
        B("TDInside", (4.0, 4.6, 0.3), (0, 2.3, -0.12), DARK(), root, bevel=0.0)
        B("TDFrameT", (4.8, 0.5, 0.5), (0, 4.85, 0.15), fr, root, bevel=0.06)
        for sx in (-1, 1):
            B(f"TDFrame{sx}", (0.45, 4.9, 0.5), (sx * 2.2, 2.45, 0.15), fr, root, bevel=0.06)
        B("TDStep", (4.8, 0.25, 0.9), (0, 0.12, 0.5), fr, root, bevel=0.05)
        hinge = empty("TDHinge", T(-1.95, 0, 0.1), root)
        B("TDLeaf", (3.9, 4.5, 0.22), (0, 2.25, 0.1), leaf, hinge, bevel=0.05)
        for i in range(3):
            B(f"TDPlank{i}", (0.06, 4.3, 0.05), (-1.0 + i * 1.0, 2.25, 0.22), M("tdleaf_d", "#24589a", 0.6), hinge, bevel=0.0)
        sphere("TDKnob", 0.2, T(1.45, 2.2, 0.32), GOLD(), hinge, segs=10)
        sphere("TDDust", 0.24, T(1.45, 2.35, 0.36), M("dust", "#b8b0a0", 0.95), hinge, scale=(1, 0.5, 0.6), segs=8)
        if open_:
            hinge.rotation_euler = (0, 0, math.radians(-105))
        sphere("TDLamp", 0.3, T(0, 5.6, 0.4), M("lantern_glow", "#ffe0a0", 0.3, emit="#ffb040", es=3.5), root, segs=8)

    def tiny_door(root):
        tiny_door_(root)

    def tiny_door_open(root):
        tiny_door_(root, True)

    def gear_fixed(root):
        """Gear built in Three coords (facing +z)."""
        br, br2 = M("brass", "#c8963a", 0.35, 0.8), M("brass_d", "#9a6a22", 0.4, 0.8)
        r = 6.0
        torus("GearRim", r - 0.6, 0.55, T(0, 0, 0), br, root, rot=(90, 0, 0), segs=(48, 8))
        for k in range(16):
            a = 2 * math.pi * k / 16
            B(f"GearTooth{k}", (1.2, 1.1, 0.9), (math.cos(a) * r, math.sin(a) * r, 0), br, root, bevel=0.08, rot=(0, -(math.degrees(a) - 90), 0))
        for k in range(6):
            a = 2 * math.pi * k / 6
            B(f"GearSpoke{k}", (0.7, r - 1.0, 0.5), (math.cos(a) * (r - 1) / 2, math.sin(a) * (r - 1) / 2, 0), br2, root, bevel=0.05,
              rot=(0, -(math.degrees(a) - 90), 0))
        hub = C("GearHub", 1.3, 1.2, (0, 0, 0), br, root, segs=20)
        hub.rotation_euler = (math.radians(90), 0, 0)
        sphere("GearCap", 0.6, T(0, 0, 0.6), GOLD(), root, segs=10)
        for k in range(8):   # glowing gems round the hub (it lights up at midnight in the shot lights)
            a = 2 * math.pi * k / 8
            sphere(f"GearGem{k}", 0.22, T(math.cos(a) * 2.2, math.sin(a) * 2.2, 0.3), M("gem_gold", "#ffd34d", 0.2, emit="#ffb020", es=1.6), root, segs=6)

    def crank(root):
        """The crank: a pinion gear (r 1.1) on an axle along z at the origin, an arm (1.5) and a handle knob sticking
        out +z at the arm's end (the arm points up at rot 0). Rotate about z (three) to turn it."""
        br, wd = M("brass", "#c8963a", 0.35, 0.8), M("crank_red", "#d23a2e", 0.5)
        p = C("Pinion", 1.1, 0.6, (0, 0, -0.3), br, root, segs=16)
        p.rotation_euler = (math.radians(90), 0, 0)
        for k in range(10):
            a = 2 * math.pi * k / 10
            B(f"PinTooth{k}", (0.4, 0.4, 0.5), (math.cos(a) * 1.25, math.sin(a) * 1.25, -0.3), br, root, bevel=0.03, rot=(0, -(math.degrees(a) - 90), 0))
        ax = C("Axle", 0.22, 1.0, (0, 0, 0.3), IRON(), root, segs=10)
        ax.rotation_euler = (math.radians(90), 0, 0)
        B("CrankArm", (0.4, 1.7, 0.3), (0, 0.75, 0.75), IRON(), root, bevel=0.06)
        h = C("CrankHandle", 0.24, 1.1, (0, 1.5, 1.35), wd, root, segs=12)
        h.rotation_euler = (math.radians(90), 0, 0)
        sphere("CrankKnob", 0.3, T(0, 1.5, 1.95), wd, root, segs=10)

    def crown(root):
        crown_geo(root, "Crown", (0, 0, 0), 1.0, glow=True)

    def ladder(root):
        """Wooden step ladder, 6.4 tall, rails 1.8 apart, facing +z (climb side), origin on the floor at the middle;
        the top platform at y 5.6 (Blokko stands on it: high five height)."""
        w = M("ladder", "#c8963a", 0.7)
        for sx in (-1, 1):
            B(f"Rail{sx}", (0.3, 6.6, 0.3), (sx * 0.9, 3.2, 0.3), w, root, bevel=0.04, rot=(-8, 0, 0))
            B(f"BackLeg{sx}", (0.25, 6.2, 0.25), (sx * 0.9, 3.0, -1.0), w, root, bevel=0.04, rot=(12, 0, 0))
        for k in range(6):
            y = 0.9 + k * 0.95
            B(f"Rung{k}", (1.9, 0.18, 0.5), (0, y, 0.55 - k * 0.12), w, root, bevel=0.03)
        B("Top", (2.2, 0.25, 1.6), (0, 5.6, -0.25), M("ladder_top", "#e05a5a", 0.6), root, bevel=0.05)

    def brick(root):
        B("Brick", (1.2, 0.6, 0.7), (0, 0, 0), M("brick_g", "#8a8f99", 0.9), root, bevel=0.08)
        B("BrickChip", (0.5, 0.3, 0.3), (0.35, 0.25, 0.2), M("brick_g2", "#a9adb6", 0.9), root, bevel=0.05)

    def rubble(root):
        """Pile of tower stones in front of the big door (origin = the pile's middle on the ground), ~7 wide, ~4 tall."""
        rnd = random.Random(4)
        mats = [STONE(), STONE_D(), STONE_L()]
        for i in range(34):
            r = (1 - i / 34)
            x, z = rnd.uniform(-3.4, 3.4) * r + rnd.uniform(-0.4, 0.4), rnd.uniform(-1.6, 1.6) * r
            y = (1 - math.hypot(x / 3.6, z / 2.0)) * 3.0 + rnd.uniform(-0.2, 0.3)
            if y < 0.3:
                y = 0.3
            B(f"Rub{i}", (rnd.uniform(0.9, 1.7), rnd.uniform(0.5, 0.9), rnd.uniform(0.7, 1.2)), (x, y, z), mats[i % 3], root, bevel=0.08,
              rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 180)))
        B("RubBeam", (5.0, 0.5, 0.5), (0.4, 2.2, 0.5), WOOD_D(), root, bevel=0.05, rot=(0, 25, -10))

    def shingle(root):
        """A chunk of Kai's roof (blue shingles on a board), ~2 x 1.4."""
        B("ShBoard", (2.0, 0.2, 1.4), (0, 0, 0), M("kai_roof", "#5a6aa8", 0.75), root, bevel=0.04)
        for k in range(3):
            B(f"ShRow{k}", (2.0, 0.1, 0.3), (0, 0.14, -0.45 + k * 0.45), M("kai_roof_d", "#4a5a98", 0.75), root, bevel=0.0)

    def hoop(root):
        """Basketball hoop on a pole: rim at y 10 (giant height), backboard plain, facing +z (origin = pole foot)."""
        C("HoopPole", 0.25, 11.0, (0, 5.5, -1.2), IRON(), root, segs=10)
        B("HoopArm", (0.3, 0.3, 1.2), (0, 10.6, -0.6), IRON(), root, bevel=0.03)
        B("Backboard", (3.6, 2.4, 0.2), (0, 11.0, 0.0), M("board_w", "#f4f4f2", 0.4), root, bevel=0.05)
        B("BoardSq", (1.4, 1.0, 0.05), (0, 10.7, 0.12), M("board_r", "#e8352c", 0.5), root, bevel=0.0)
        torus("Rim", 0.75, 0.08, T(0, 10.0, 0.9), M("rim_o", "#ff7a2a", 0.4, 0.3), root, rot=(0, 0, 0), segs=(24, 5))
        for k in range(10):   # the net: a cone of thin strands
            a = 2 * math.pi * k / 10
            B(f"Net{k}", (0.05, 1.0, 0.05), (math.cos(a) * 0.6, 9.5, 0.9 + math.sin(a) * 0.6), M("net", "#ffffff", 0.6), root, bevel=0.0,
              rot=(math.sin(a) * 12, -math.cos(a) * 12, 0))
        sphere("Ball", 0.55, T(0.9, 0.55, 1.4), M("ball_o", "#e8762a", 0.6), root, segs=12)

    def bus_seat(root):
        """A giant's bus seat (the bus is built for giants): seat top y 3.0, back to 8.0, a seatbelt strap hanging at a
        giant's chest height (y ~4.4 .. 6.2) - across a short kid's forehead. Window panel behind, sky blue glass.
        Facing +z, origin on the floor under the seat front."""
        seat, belt = M("busseat", "#2f6fb8", 0.7), M("belt", "#2a2a30", 0.7)
        B("SeatBase", (6.0, 2.6, 4.0), (0, 1.3, -2.0), M("seatbase", "#3a3f4a", 0.6, 0.3), root, bevel=0.1)
        B("Seat", (6.2, 0.8, 4.4), (0, 3.0, -2.0), seat, root, bevel=0.3)
        B("SeatBack", (6.2, 5.8, 0.9), (0, 6.0, -4.2), seat, root, bevel=0.3)
        B("SeatTop", (6.4, 0.6, 1.1), (0, 9.0, -4.2), M("seattop", "#f4f4f2", 0.6), root, bevel=0.2)
        B("BeltA", (0.35, 3.0, 0.12), (1.9, 6.4, -3.6), belt, root, bevel=0.0, rot=(0, 55, 0))
        B("BeltBuckle", (0.6, 0.4, 0.15), (0.0, 5.2, -3.5), GOLD(), root, bevel=0.05)
        B("WinWall", (14.0, 12.0, 0.4), (0, 6.0, -6.2), M("buswall", "#ffcf3a", 0.6), root, bevel=0.05)
        for sx in (-1, 1):
            B(f"BusWin{sx}", (5.0, 4.0, 0.2), (sx * 3.2, 9.0, -5.95), M("buswin", "#a8dcff", 0.2, emit="#8fd0ff", es=0.8), root, bevel=0.0)
            B(f"BusWinF{sx}", (5.4, 4.4, 0.1), (sx * 3.2, 9.0, -6.0), M("seattop", "#f4f4f2", 0.6), root, bevel=0.03)

    def gold_wave(root):
        """The midnight gold wave: a 180-long glowing crest (stacked light bars, curling forward) with sparkle bits,
        rolling along +z; origin at its foot."""
        g1 = M("wave1", "#fff2b0", 0.3, emit="#ffd24a", es=4.0)
        g2 = M("wave2", "#ffd34d", 0.3, emit="#ffb020", es=3.0)
        g3 = M("wave3", "#ffe8a0", 0.3, emit="#ffe08a", es=2.0)
        for k, (y, z, h, d, m) in enumerate(((0.4, -2.0, 0.8, 3.0, g2), (1.6, -1.0, 0.5, 1.6, g1), (3.0, -0.2, 0.4, 1.2, g3),
                                            (4.6, 0.4, 0.35, 1.0, g2), (6.0, 1.2, 0.3, 0.8, g1), (7.0, 2.2, 0.25, 0.6, g3))):
            B(f"WaveBar{k}", (180.0, h, d), (0, y, z), m, root, bevel=0.0)
        rnd = random.Random(9)
        for i in range(160):
            x = rnd.uniform(-88, 88)
            y = rnd.uniform(0.5, 8.5)
            z = rnd.uniform(-3, 3)
            if i % 3 == 0:
                star(f"WaveStar{i}", 0.35, 0.15, 0.08, T(x, y, z), g1, root, rot=(90, 0, rnd.uniform(0, 70)))
            else:
                sphere(f"WaveDot{i}", rnd.uniform(0.1, 0.22), T(x, y, z), g3, root, segs=6)


    def milk(root):
        """Plain milk carton (white + blue band, gable top, no text), ~1.1 tall, origin at the bottom."""
        B("MilkBody", (0.6, 0.8, 0.6), (0, 0.4, 0), M("milk_w", "#f6f6f2", 0.5), root, bevel=0.04)
        B("MilkBand", (0.62, 0.25, 0.62), (0, 0.45, 0), M("milk_b", "#3a7ae0", 0.5), root, bevel=0.0)
        B("MilkTop", (0.6, 0.3, 0.42), (0, 0.95, 0), M("milk_w", "#f6f6f2", 0.5), root, bevel=0.05, rot=(0, 0, 0))
        B("MilkFin", (0.62, 0.12, 0.08), (0, 1.15, 0), M("milk_w", "#f6f6f2", 0.5), root, bevel=0.0)

    def juice(root):
        """A tiny juice box with a straw (plain orange), ~0.7 tall, origin at the middle (held in both hands)."""
        B("JuiceBody", (0.5, 0.7, 0.3), (0, 0, 0), M("juice_o", "#ff9a2a", 0.5), root, bevel=0.04)
        B("JuiceBand", (0.52, 0.18, 0.32), (0, -0.1, 0), M("juice_g", "#5ac84a", 0.5), root, bevel=0.0)
        C("Straw", 0.04, 0.5, (0.12, 0.55, 0), M("straw_w", "#ffffff", 0.5), root, segs=6, bevel=0.0)

    def bench(root):
        """Padded gym bench, pad top y 1.6, 6 long along z, origin on the floor at its middle."""
        B("Pad", (1.6, 0.5, 6.0), (0, 1.35, 0), M("pad_r", "#d23a2e", 0.6), root, bevel=0.2)
        for sz in (-1, 1):
            B(f"BLeg{sz}", (1.4, 1.1, 0.4), (0, 0.55, sz * 2.4), IRON(), root, bevel=0.05)
        B("RackPostL", (0.25, 4.0, 0.25), (-1.4, 2.0, -2.6), IRON(), root, bevel=0.03)
        B("RackPostR", (0.25, 4.0, 0.25), (1.4, 2.0, -2.6), IRON(), root, bevel=0.03)

    def chalk(root):
        """Chalk height marks on a door frame (white dashes, each lower than the last, the newest lowest; a few
        plain tally dots instead of words). Facing +z, origin at the floor under the marks, ~0.8 wide."""
        w = M("chalk", "#ffffff", 0.9, emit="#ffffff", es=0.15)
        for k, y in enumerate((4.4, 4.3, 4.18, 4.05, 3.9)):
            B(f"Mark{k}", (0.8 - k * 0.05, 0.07, 0.03), (0, y, 0), w, root, bevel=0.0)
            for j in range(k + 1):
                B(f"Dot{k}_{j}", (0.06, 0.06, 0.03), (0.5 + j * 0.1, y, 0), w, root, bevel=0.0)
        B("Arrow", (0.06, 0.5, 0.03), (-0.55, 4.0, 0), w, root, bevel=0.0)
        B("ArrowHeadA", (0.06, 0.25, 0.03), (-0.62, 3.82, 0), w, root, bevel=0.0, rot=(0, 35, 0))
        B("ArrowHeadB", (0.06, 0.25, 0.03), (-0.48, 3.82, 0), w, root, bevel=0.0, rot=(0, -35, 0))

    def chalk_up(root):
        """The last chalk mark goes UP half an inch (a gold-ish new mark above the others)."""
        chalk(root)
        B("MarkUp", (0.85, 0.08, 0.03), (0, 3.98, 0.01), M("chalk_g", "#ffe08a", 0.6, emit="#ffc23a", es=1.2), root, bevel=0.0)

    def bump(root):
        """The bump on a head (skin bump + three little stars round it), origin at the bump's base."""
        sphere("Bump", 0.32, T(0, 0.1, 0), M("bump_skin", "#e0a07a", 0.6), root, scale=(1, 1, 0.8), segs=10)
        for k in range(3):
            a = 2 * math.pi * k / 3
            star(f"BumpStar{k}", 0.2, 0.09, 0.05, T(math.cos(a) * 0.7, 0.6, math.sin(a) * 0.7), M("bstar", "#ffe08a", 0.4, emit="#ffc23a", es=2.0), root)

    def sign(root):
        """The tiny door's sign: a plain wooden plate with a crank icon (no words), origin at its centre, facing +z."""
        B("SignPlate", (2.4, 0.9, 0.12), (0, 0, 0), M("signwood", "#c8965a", 0.7), root, bevel=0.05)
        torus("SignGear", 0.25, 0.07, T(-0.5, 0, 0.08), GOLD(), root, rot=(90, 0, 0), segs=(14, 4))
        B("SignArm", (0.7, 0.1, 0.05), (0.05, 0.12, 0.08), GOLD(), root, bevel=0.0, rot=(0, -20, 0))
        sphere("SignKnob", 0.1, T(0.45, 0.25, 0.1), M("crank_red", "#d23a2e", 0.5), root, segs=8)

    def long_arm(root):
        """Leo's stretched arm (the monkey bars gag): a lime hoodie sleeve block + a brown block hand, hung under his
        own arm (actor prop on LeftArm / RightArm, offset [0, -2.0, 0]); origin at the top of the sleeve."""
        B("LongSleeve", (0.98, 2.4, 0.98), (0, -1.2, 0), M("leo_sleeve", "#8ad13a", 0.7), root, bevel=0.12)
        B("LongCuff", (1.0, 0.3, 1.0), (0, -2.3, 0), M("leo_cuff", "#79bd2f", 0.7), root, bevel=0.08)
        B("LongHand", (0.9, 0.8, 0.9), (0, -2.85, 0), M("leo_skin", "#8d5a3b", 0.6), root, bevel=0.2)

    def monkey_bars(root):
        """Playground monkey bars: two ladder ends (x +-4.2) joined by a row of rungs on top at y 6.2 (rungs run along
        z, the row along x), blue posts, yellow rungs. Origin on the ground at the middle; a hanging kid's hands at y 6.2."""
        post = M("mb_post", "#2f7be0", 0.5)
        rung = M("mb_rung", "#ffd21f", 0.45)
        for sx in (-1, 1):
            for sz in (-1, 1):
                C(f"MBPost{sx}{sz}", 0.14, 6.4, (sx * 4.2, 3.2, sz * 0.9), post, root, segs=10, bevel=0.0)
            for k in range(1, 6):
                r6.cyl(f"MBStep{sx}_{k}", 0.08, 1.8, T(sx * 4.2, k * 1.05, 0), rung, root, axis="Y", segs=8, bevel=0.0)
        for sz in (-1, 1):
            r6.cyl(f"MBRail{sz}", 0.12, 8.4, T(0, 6.25, sz * 0.9), post, root, axis="X", segs=10, bevel=0.0)
        for k in range(11):
            r6.cyl(f"MBRung{k}", 0.08, 1.8, T(-3.75 + k * 0.75, 6.25, 0), rung, root, axis="Y", segs=8, bevel=0.0)

    def bell_crack(root):
        """A dark zigzag crack (a few thin slabs), ~1.6 tall, facing +z, origin at its top; stuck on the bell's front."""
        dk = M("crack_dk", "#1a1208", 0.9)
        pts = [(0, 0), (0.25, -0.35), (-0.1, -0.7), (0.3, -1.05), (0.05, -1.35), (0.25, -1.6)]
        for k in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[k], pts[k + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            a = math.degrees(math.atan2(x1 - x0, y0 - y1))
            B(f"Crack{k}", (0.09, L + 0.06, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, 0), dk, root, bevel=0.0, rot=(0, -a, 0))
        B("CrackBranch", (0.07, 0.45, 0.05), (-0.2, -0.95, 0), dk, root, bevel=0.0, rot=(0, -40, 0))

    def clock_min(root):
        B("MinHand", (0.22, 2.1, 0.08), (0, 0.95, 0.0), INK(), root, bevel=0.0)

    def clock_hr(root):
        B("HrHand", (0.32, 1.4, 0.08), (0, 0.6, 0.0), INK(), root, bevel=0.0)

    items = {"tiny_door": tiny_door, "tiny_door_open": tiny_door_open, "gear": gear_fixed, "crank": crank, "crown": crown,
             "ladder": ladder, "brick": brick, "rubble": rubble, "shingle": shingle, "hoop": hoop, "bus_seat": bus_seat,
             "gold_wave": gold_wave, "clock_min": clock_min, "clock_hr": clock_hr, "milk": milk, "juice": juice, "bench": bench,
             "chalk": chalk, "chalk_up": chalk_up, "bump": bump, "sign": sign, "long_arm": long_arm, "monkey_bars": monkey_bars, "bell_crack": bell_crack}
    for ch in "BLOK":
        items[f"letter_{ch}"] = (lambda c_: (lambda root: letter(root, c_)))(ch)
    items["nameplate"] = lambda root: letter(root, "SHORT KING")   # the empty slot's plaque lights up (real font)
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))


SETS = ("square", "street", "tower_in")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = lambda k: not only or k in only  # noqa: E731
    if want("props"):
        props()
    elif [k for k in only if k not in SETS]:
        props([k for k in only if k not in SETS])
    for k, fn in (("square", square), ("street", street), ("tower_in", tower_in)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:22s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
