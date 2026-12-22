"""Sets + story props for "The Four Colors" (In This Town, Your EYES Are Your Power; Roblox style, original, no text,
no logos, kid-safe magic: the fire is a glowing toy-bright fireball, never a burn).

    blender -b --factory-startup -P blender/build_colors.py                       # everything
    blender -b --factory-startup -P blender/build_colors.py -- square classroom   # only some
    (or bpyenv/bin/python blender/build_colors.py -- ...)

Built by REUSE (owner, Dec 22), two new builds only:
- square = the Honey square (build_honey.square = the Gold Door square layout: plaza, bunting, lamps, trees, the school
  at the back, the fountain, the goat garden, the building rows) re-dressed: the Honey Cup pavilion is swapped for the
  FOUNDER STATUE (new build 1): a stepped plinth with a blank bronze plaque (lines + four colour gems, no words), a
  2x-size blocky R6 founder in a long stone coat with up-swept hair, holding a bowl at his chest; a four-colour ring
  inlay round it (red / green / blue / gray quarters, softly glowing), four colour banners (an eye emblem, no text).
  The statue's eyes and the colour orb in his bowl are PROPS (statue_eyes_glow / statue_eyes_off, drop_glow / drop_off)
  so the shots can switch them off (the blackout) and on (the refill).
- classroom = the Honey cafeteria (build_honey.cafeteria = the Part 1 diner room) re-dressed as a classroom (new build 2):
  serving counter, pots, long tables, benches, bins and posters out; a plain green board (chalk shapes only), the
  teacher's desk, 3 rows x 4 kid desks with chairs, a low cabinet for the fish tank (the tank is a prop), a shelf.
Milo's porch + street = assets/biscuit/street.glb as is (the Small Box porch street); his room = assets/ggd/room.glb.

Sets (assets/colors/<set>.glb): square, classroom.
Props (assets/colors/<prop>.glb), all face +z, origin on the ground under their middle unless said:
  circle_red_glow, circle_green_glow, circle_blue_glow, circle_gray_glow, circle_white_glow   magic circles, r 2.6, flat (y 0.03)
  fireball_glow (r ~0.7 ball + flame lobes + a 3-stud trail towards -z; origin = ball centre; it flies towards +z)
  flame_glow (palm flame, origin at its base, ~1.1 tall), water_glow (water whip: S-curve from the origin up/out to +z, ~5 long)
  rocks (earth burst: a ring of rising rock spikes, green glow cracks, r ~2.2, ~3 tall), wind_glow (wind swirl: 3 spiral
  ribbons round the y axis, r 1.2-2.4, 0..5.5 tall; spin it with rot keys), wave_glow (the refill wave: a 70-wide wall of
  blue-white light streaks + crest, ~6 tall, origin at its base centre; move it along z)
  statue_eyes_glow, statue_eyes_off (two eye blocks; origin = between the eyes), drop_glow, drop_off (the colour orb in the
  founder's bowl, origin = orb centre), flower (Blokko's one flower, ~1.2 tall), flower_dead, flower_tree (~7 tall, the
  flower grown into a blossom tree), raincloud (Nova's own little cloud + rain, origin = under the rain), rainbow (arc,
  r 7, origin = arc foot centre), fish_tank, fish_tank_boil (bubbles + steam), win_pane (a classroom window pane, 4 x 4.4,
  origin = its centre, faces +z), band (Milo's eye band held in a hand, origin = grip).

Same conventions as build_honey.py: positions in THREE.JS coordinates through T(x, y, z); every set is built round the
origin with its own floor (shots: "ground": false).

Square (= honey square): plaza y 0. Founder statue at (0, 0, -12) facing +z: base step top y 0.6 (5.6 x 5.6), plinth
top y 4.0 (3.8 x 3.8, front face z -10.1), the founder stands on it: head centre (0, 13.6, -12), eyes at y 13.75, front
of the head z -10.75 (statue_eyes_* go at (0, 13.75, -10.7)); bowl centre (0, 10.5, -9.0) (drop_* at (0, 11.1, -9.0)).
Plaque (blank) on the plinth front: centre (0, 2.3, -10.05). Colour ring inlay r 6.5..8.0 round (0, -12). Banners on
poles at (+-9, -16) and (+-9, -6) (red -9/-16, green 9/-16, blue -9/-6, gray 9/-6). School front wall z -38. Fountain
(-22, 0, 14) r 3.2 (water top y 0.95, spray bowl y 3.6). Crowd / dodgeball area x -14..14, z -2..16.
Classroom (= honey cafeteria room): floor y 0, board wall z -14 (board x -13..1.5, y 3.4..8.4), teacher's desk centre
(-6, 0, -10.2) (top y 2.6), teacher stands at (-1.5, 0, -11.0). Kid desks (top y 2.2) at x -11, -5, 1, 7 and z -3.5,
2.5, 8.5; each chair is 1.6 behind its desk (seat top y 1.5, centre (x, z + 1.6)). Cabinet (14.6, 0, -9.0) top y 2.4
(fish_tank on it at (14.6, 2.4, -9.0)). Side windows at x +-17.95, z -9 / -2 / 5, centre y 8 (win_pane props at x +-17.6).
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
import build_p1v4 as bp  # noqa: E402  (town kit)
import build_sbx as bs  # noqa: E402  (cone)
import build_honey as bh  # noqa: E402  (the square + cafeteria this episode re-dresses)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "colors")
T, B, C = bp.T, bp.B, bp.C

COLS = {"red": ("#ff4a2a", "#ff3a1a"), "green": ("#46e06a", "#2fd85a"), "blue": ("#3fb8ff", "#2a9cff"), "gray": ("#e4e8f0", "#c8d0de"),
        "white": ("#bfe6ff", "#8fd4ff")}


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("fc_" + name, col, rough, metal, emit, es)


def G(name, col, es=3.0):
    """Glowing (emissive) material: magic, never a burn."""
    return M("glow_" + name, col, 0.4, 0.0, emit=col, es=es)


STONE = lambda: M("stone_statue", "#cfc8ba", 0.8)  # noqa: E731
STONE2 = lambda: M("stone_statue2", "#b4ac9c", 0.85)  # noqa: E731
BRONZE = lambda: M("bronze", "#a87a42", 0.4, 0.7)  # noqa: E731


def with_export_hook(build_fn, dress_fn, out_name, root_name, strip=()):
    """Run a build_honey set builder, but before it exports: delete the objects whose names start with `strip`, add our
    dressing (dress_fn(root)) to its root empty, and export to assets/colors/<out_name>.glb."""
    orig_export, orig_out = r6.export, bh.OUT

    def hooked(path, root_names=None):
        root = bpy.data.objects[root_name]
        kill = [o for o in bpy.data.objects if strip and o.name.startswith(tuple(strip))]
        for o in kill:
            bpy.data.objects.remove(o, do_unlink=True)
        dress_fn(root)
        orig_export(os.path.join(OUT, f"{out_name}.glb"), root_names)
    r6.export, bh.OUT = hooked, OUT
    try:
        build_fn(out_name)
    finally:
        r6.export, bh.OUT = orig_export, orig_out


def eye_emblem(root, nm, x, y, z, col, axis="z", face=1, s=1.0):
    """An eye shape (no text): a white almond + a coloured iris + a dark pupil, on a wall plane."""
    off = 0.06 * face
    if axis == "z":
        sphere(nm + "White", 0.95 * s, T(x, y, z + off), M("eye_white", "#f6f4ee", 0.5), root, scale=(1.0, 0.18, 0.5), segs=16)
        C_ = r6.cyl(nm + "Iris", 0.42 * s, 0.1, T(x, y, z + off * 2.2), G("iris_" + col.lstrip("#"), col, 1.6), root, segs=16, bevel=0.0)
        C_.rotation_euler = (math.radians(90), 0, 0)
        C2 = r6.cyl(nm + "Pupil", 0.18 * s, 0.1, T(x, y, z + off * 3.2), M("ink", "#1b1c22", 0.6), root, segs=12, bevel=0.0)
        C2.rotation_euler = (math.radians(90), 0, 0)


# ------------------------------------------------------------------ the square (honey square + the Founder statue)
def founder(root):
    """The Founder: a 2x blocky R6 figure in stone on a plinth, long coat, up-swept hair, a bowl held at the chest."""
    sx0, sz0 = 0.0, -12.0
    st, st2 = STONE(), STONE2()
    B("FdBase", (5.6, 0.6, 5.6), (sx0, 0.3, sz0), st2, root, bevel=0.08)
    B("FdPlinth", (3.8, 3.4, 3.8), (sx0, 2.3, sz0), st, root, bevel=0.1)
    B("FdCornice", (4.3, 0.4, 4.3), (sx0, 3.8, sz0), st2, root, bevel=0.08)
    # plaque: bronze plate, raised lines (no letters), four colour gems
    B("FdPlaque", (2.6, 1.5, 0.12), (sx0, 2.3, sz0 + 1.95), BRONZE(), root, bevel=0.03)
    for i, w in enumerate((1.9, 1.5, 1.7)):
        B(f"FdPlaqueLine{i}", (w, 0.1, 0.06), (sx0, 2.72 - i * 0.28, sz0 + 2.03), M("bronze_d", "#7a5428", 0.5, 0.6), root, bevel=0.0)
    for i, c in enumerate(("red", "green", "blue", "gray")):
        sphere(f"FdGem{i}", 0.12, T(sx0 - 0.54 + i * 0.36, 1.82, sz0 + 2.04), G("gem_" + c, COLS[c][0], 1.4), root, segs=8)
    # the figure (on the plinth top y 4.0): legs, long coat, torso, arms forward holding the bowl, head, hair
    y0 = 4.0
    for sx in (-1, 1):
        B(f"FdLeg{sx}", (1.85, 3.8, 1.9), (sx0 + sx * 0.97, y0 + 1.9, sz0), st, root, bevel=0.1)
        B(f"FdBoot{sx}", (1.95, 0.7, 2.2), (sx0 + sx * 0.97, y0 + 0.35, sz0 + 0.15), st2, root, bevel=0.1)
    B("FdCoatSkirt", (4.2, 2.6, 2.3), (sx0, y0 + 3.9, sz0 - 0.05), st2, root, bevel=0.1)
    B("FdTorso", (4.0, 3.9, 2.0), (sx0, y0 + 5.85, sz0), st, root, bevel=0.12)
    B("FdCollar", (2.6, 0.9, 2.2), (sx0, y0 + 7.8, sz0), st2, root, bevel=0.1)
    for sx in (-1, 1):
        B(f"FdLapel{sx}", (0.35, 3.6, 0.1), (sx0 + sx * 0.5, y0 + 5.9, sz0 + 1.03), st2, root, bevel=0.02)
        # arms reach forward and a little inward to hold the bowl (shoulder at (+-2.0, 11.6, -12))
        a = B(f"FdArm{sx}", (1.8, 3.8, 1.9), (sx0 + sx * 1.75, y0 + 6.2, sz0 + 1.6), st, root, bevel=0.1, rot=(-62, 0, sx * 8))
        a.name = f"FdArm{sx}"
    C("FdBowl", 1.35, 0.7, (sx0, y0 + 6.3, sz0 + 3.0), BRONZE(), root, segs=20, r2=0.8)
    C("FdBowlRim", 1.42, 0.12, (sx0, y0 + 6.66, sz0 + 3.0), M("bronze_d", "#7a5428", 0.5, 0.6), root, segs=20, bevel=0.0)
    B("FdHead", (2.4, 2.4, 2.4), (sx0, y0 + 9.6, sz0), st, root, bevel=0.35)
    # up-swept hair (rounded clumps swept up and back, like Milo's)
    rnd = random.Random(5)
    for i in range(11):
        a = -1.0 + i * 0.2
        x = sx0 + a * 1.2
        sphere(f"FdHair{i}", 0.62 + rnd.uniform(-0.08, 0.1), T(x, y0 + 11.0 + abs(math.cos(a * 1.4)) * 0.45, sz0 - 0.2 + rnd.uniform(-0.3, 0.3)),
               st2, root, scale=(0.75, 0.75, 1.5), segs=10)
    for i in range(5):
        sphere(f"FdHairB{i}", 0.7, T(sx0 - 1.0 + i * 0.5, y0 + 10.4, sz0 - 1.05), st2, root, scale=(0.8, 0.7, 1.2), segs=10)
    B("FdBrow", (1.9, 0.18, 0.12), (sx0, y0 + 10.15, sz0 + 1.22), st2, root, bevel=0.0)
    # four-colour ring inlay round the statue (quarters), soft glow
    n = 48
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c = ("red", "green", "blue", "gray")[int(k / (n / 4))]
        x, z = sx0 + math.cos(a) * 7.25, sz0 + math.sin(a) * 7.25
        B(f"FdRing{k}", (1.0, 0.05, 1.4), (x, 0.03, z), M("ring_" + c, COLS[c][0], 0.5, emit=COLS[c][1], es=0.45), root, bevel=0.0,
          rot=(0, 0, -math.degrees(a)))
    torus("FdRingIn", 6.45, 0.07, T(sx0, 0.04, sz0), M("bronze_flat", "#a87a42", 0.4, 0.7), root, segs=(64, 6))
    torus("FdRingOut", 8.05, 0.07, T(sx0, 0.04, sz0), M("bronze_flat", "#a87a42", 0.4, 0.7), root, segs=(64, 6))
    # four colour banners on poles, an eye emblem on each (no text)
    for (x, z), c in (((-9, -16), "red"), ((9, -16), "green"), ((-9, -6), "blue"), ((9, -6), "gray")):
        C(f"BanPole{c}", 0.16, 11.0, (x, 5.5, z), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)
        sphere(f"BanTop{c}", 0.3, T(x, 11.2, z), BRONZE(), root, segs=8)
        B(f"BanBar{c}", (2.6, 0.14, 0.14), (x, 10.5, z + 0.25), M("iron", "#2f3640", 0.5, 0.5), root, bevel=0.0)
        col = {"red": "#d8352a", "green": "#2f9e4a", "blue": "#2f7fd8", "gray": "#9aa2b0"}[c]
        B(f"Banner{c}", (2.4, 5.0, 0.1), (x, 7.9, z + 0.3), M("banner_" + c, col, 0.8), root, bevel=0.0)
        r6.tri(f"BannerTail{c}", 2.4, 0.9, 0.1, T(x, 5.4, z + 0.3), M("banner_" + c, col, 0.8), root)
        eye_emblem(root, f"BanEye{c}", x, 8.3, z + 0.35, COLS[c][0], s=0.95)
        B(f"BanStripe{c}", (2.4, 0.22, 0.12), (x, 10.1, z + 0.31), M("banner_trim", "#f4efe6", 0.6), root, bevel=0.0)


def square():
    strip = ("Cup", "ClothHex", "HoneyPot", "WaterJug", "Canopy", "Comb", "GPicket", "GRail", "Goat", "Hay", "Mayor")
    with_export_hook(bh.square, founder, "square", "honey_square", strip=strip)


# ------------------------------------------------------------------ the classroom (honey cafeteria re-dressed)
def class_dress(root):
    # the board (plain green, chalk tray, chalk shapes only: a circle, a triangle, wavy lines, four colour dots)
    B("BoardFrame", (14.9, 5.4, 0.3), (-5.75, 5.9, -13.9), M("boardframe", "#8a5a32", 0.7), root, bevel=0.06)
    B("Board", (14.3, 4.8, 0.2), (-5.75, 5.9, -13.78), M("board_green", "#2f5a48", 0.9), root, bevel=0.0)
    B("ChalkTray", (14.3, 0.2, 0.5), (-5.75, 3.4, -13.55), M("boardframe", "#8a5a32", 0.7), root, bevel=0.03)
    chalk = M("chalk", "#eef2ea", 0.9)
    torus("ChalkCircle", 0.9, 0.06, T(-10.0, 6.4, -13.66), chalk, root, rot=(90, 0, 0), segs=(32, 4))
    r6.tri("ChalkTri", 1.6, 1.4, 0.04, T(-6.6, 7.1, -13.66), chalk, root)
    for i in range(3):
        for k in range(6):
            B(f"ChalkWave{i}_{k}", (0.7, 0.08, 0.04), (-3.6 + k * 0.62, 6.9 - i * 0.6 + (0.12 if k % 2 else -0.12), -13.66), chalk, root, bevel=0.0,
              rot=(0, (20 if k % 2 else -20), 0))
    for i, c in enumerate(("red", "green", "blue", "gray")):
        sphere(f"ChalkDot{i}", 0.32, T(-11.2 + i * 1.0, 4.3, -13.66), M("chalk_" + c, COLS[c][0], 0.8), root, scale=(1, 0.2, 1), segs=10)
    for i, c in enumerate(("#f4efe6", "#ffd34d", "#6ad0ff")):
        B(f"ChalkStick{i}", (0.5, 0.14, 0.14), (-9 + i * 1.2, 3.58, -13.5), M("chalk_s" + str(i), c, 0.8), root, bevel=0.0)
    # teacher's desk + an apple, a mug
    wood = M("deskwood", "#b8875a", 0.7)
    B("TDesk", (6.0, 0.3, 2.8), (-6.0, 2.45, -10.2), wood, root, bevel=0.05)
    B("TDeskFront", (6.0, 2.3, 0.2), (-6.0, 1.15, -8.9), M("deskfront", "#8a5a32", 0.7), root, bevel=0.03)
    for sx in (-1, 1):
        B(f"TDeskSide{sx}", (0.25, 2.3, 2.6), (-6.0 + sx * 2.85, 1.15, -10.2), M("deskfront", "#8a5a32", 0.7), root, bevel=0.02)
    sphere("TApple", 0.32, T(-4.0, 2.92, -10.0), M("apple", "#e8302a", 0.5), root, segs=10)
    C("TMug", 0.25, 0.5, (-7.6, 2.85, -10.4), M("mug", "#3f8fd8", 0.5), root, segs=10)
    B("TBooks", (1.2, 0.5, 0.9), (-8.2, 2.85, -10.0), M("book_r", "#e05a5a", 0.7), root, bevel=0.03)
    # kid desks + chairs (rows facing the board)
    top, leg, seat = M("desktop", "#e8d6b0", 0.6), M("steel", "#d8dce2", 0.25, 0.8), M("chair_blue", "#3f6fd8", 0.5)
    for i, x in enumerate((-11, -5, 1, 7)):
        for j, z in enumerate((-3.5, 2.5, 8.5)):
            B(f"Desk{i}{j}", (3.2, 0.22, 1.9), (x, 2.1, z), top, root, bevel=0.04)
            for lx in (-1, 1):
                B(f"DeskLeg{i}{j}{lx}", (0.16, 2.0, 0.16), (x + lx * 1.4, 1.0, z), leg, root, bevel=0.0)
            B(f"DeskBox{i}{j}", (3.0, 0.5, 1.6), (x, 1.75, z), M("deskbox", "#c9b48a", 0.6), root, bevel=0.02)
            cz = z + 1.6
            B(f"Chair{i}{j}", (2.0, 0.22, 1.7), (x, 1.4, cz), seat, root, bevel=0.04)
            B(f"ChairBack{i}{j}", (2.0, 1.7, 0.22), (x, 2.4, cz + 0.85), seat, root, bevel=0.04)
            for lx in (-1, 1):
                for lz in (-1, 1):
                    B(f"ChairLeg{i}{j}{lx}{lz}", (0.14, 1.3, 0.14), (x + lx * 0.85, 0.65, cz + lz * 0.7), leg, root, bevel=0.0)
            # a pencil / notebook on some desks (plain colours, no text)
            if (i + j) % 2 == 0:
                B(f"Book{i}{j}", (1.1, 0.08, 0.8), (x - 0.6, 2.25, z), M("note_" + str((i + j) % 3), ["#ffd34d", "#6ad0ff", "#7affc8"][(i + j) % 3], 0.7), root, bevel=0.0)
            B(f"Pencil{i}{j}", (0.9, 0.08, 0.08), (x + 0.7, 2.25, z + 0.2), M("pencil", "#ffb020", 0.6), root, bevel=0.0, rot=(0, 0, 25))
    # the fish tank cabinet + a shelf with plain boxes and a globe
    B("Cabinet", (4.6, 2.4, 2.2), (14.6, 1.2, -9.0), M("cabinet", "#5a7a8a", 0.6), root, bevel=0.05)
    B("CabinetTop", (4.8, 0.12, 2.4), (14.6, 2.36, -9.0), M("cabtop", "#d8dce2", 0.4, 0.3), root, bevel=0.02)
    B("Shelf", (1.2, 6.0, 6.0), (17.2, 3.0, 9.0), M("shelf", "#b8875a", 0.7), root, bevel=0.05)
    for k in range(3):
        for i in range(3):
            c = ["#e05a5a", "#3f8fd8", "#5fbf6a", "#ffd34d"][(k + i) % 4]
            B(f"ShelfBox{k}{i}", (0.9, 1.2, 1.3), (16.9, 1.2 + k * 1.9, 6.8 + i * 1.8), M("box_" + c.lstrip("#"), c, 0.7), root, bevel=0.03)
    sphere("Globe", 0.9, T(-15.5, 3.6, -11.0), M("globe", "#3f8fd8", 0.5), root, segs=16)
    sphere("GlobeLand", 0.92, T(-15.5, 3.75, -10.95), M("globe_land", "#5fbf6a", 0.6), root, scale=(0.6, 0.35, 0.55), segs=10)
    C("GlobeStand", 0.5, 2.6, (-15.5, 1.3, -11.0), M("deskfront", "#8a5a32", 0.7), root, segs=10)


def classroom():
    strip = ("Counter", "SneezeGlass", "SneezePost", "Pot", "Tray", "Table", "Bench", "TTray", "TCart", "Bin", "Poster")
    with_export_hook(bh.cafeteria, class_dress, "classroom", "honey_cafeteria", strip=strip)


# ------------------------------------------------------------------ props
def props(only=None):
    def circle(col, r=2.6):
        def fn(root):
            c0, c1 = COLS[col]
            m, m2 = G("circ_" + col, c0, 4.0), G("circ2_" + col, c1, 2.2)
            y = 0.03
            torus("Ring0", r, 0.07, T(0, y, 0), m, root, segs=(72, 6))
            torus("Ring1", r * 0.86, 0.04, T(0, y, 0), m2, root, segs=(64, 5))
            torus("Ring2", r * 0.42, 0.05, T(0, y, 0), m, root, segs=(48, 5))
            # rune ticks between the two outer rings (shapes, no letters)
            for k in range(24):
                a = 2 * math.pi * k / 24
                rr = r * 0.93
                L = 0.26 if k % 3 else 0.42
                B(f"Tick{k}", (0.07, 0.04, L), (math.cos(a) * rr, y, math.sin(a) * rr), m2, root, bevel=0.0, rot=(0, 0, -math.degrees(a) + 90))
                if k % 3 == 0:
                    sphere(f"Dot{k}", 0.08, T(math.cos(a + 0.13) * rr, y, math.sin(a + 0.13) * rr), m, root, segs=6)
            # a six-point star from two triangles of lines
            for tri_ in (0, 1):
                pts = [(math.cos(a) * r * 0.84, math.sin(a) * r * 0.84) for a in [math.pi / 2 + tri_ * math.pi / 3 + k * 2 * math.pi / 3 for k in range(3)]]
                for k in range(3):
                    (x0, z0), (x1, z1) = pts[k], pts[(k + 1) % 3]
                    L = math.hypot(x1 - x0, z1 - z0)
                    ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
                    B(f"Star{tri_}{k}", (L, 0.04, 0.06), ((x0 + x1) / 2, y, (z0 + z1) / 2), m, root, bevel=0.0, rot=(0, 0, -ang))
            for k in range(6):
                a = math.pi / 2 + k * math.pi / 3
                torus(f"Node{k}", 0.2, 0.035, T(math.cos(a) * r * 0.84, y, math.sin(a) * r * 0.84), m2, root, segs=(16, 4))
            sphere("Core", 0.22, T(0, y + 0.02, 0), m, root, scale=(1, 1, 0.25), segs=10)
        return fn

    def fireball(root):
        sphere("Core", 0.42, T(0, 0, 0), G("fb_core", "#fff2b0", 6.0), root, segs=14)
        sphere("Mid", 0.64, T(0, 0, -0.08), G("fb_mid", "#ffa020", 4.0), root, segs=14)
        rnd = random.Random(2)
        for k in range(9):  # flame lobes licking back
            a = 2 * math.pi * k / 9
            sphere(f"Lobe{k}", 0.34, T(math.cos(a) * 0.42, math.sin(a) * 0.42, -0.45 - rnd.uniform(0, 0.25)), G("fb_lobe", "#ff6a1a", 3.4), root,
                   scale=(0.8, 1.8, 0.8), segs=8)
        for k, (zz, rr) in enumerate(((-1.1, 0.5), (-1.7, 0.4), (-2.3, 0.3), (-2.9, 0.2), (-3.4, 0.13))):  # the trail
            sphere(f"Trail{k}", rr, T(math.sin(k * 1.7) * 0.12, math.cos(k * 1.3) * 0.12, zz), G("fb_trail" + str(min(k, 2)), ["#ff8a2a", "#ff5a1a", "#e8401a"][min(k, 2)], 3.0 - k * 0.4),
                   root, scale=(1, 1.9, 1), segs=8)
        for k in range(6):
            sphere(f"Spark{k}", 0.07, T(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(-2.6, -0.6)), G("fb_core", "#fff2b0", 6.0), root, segs=4)

    def flame(root):
        sphere("Outer", 0.42, T(0, 0.5, 0), G("fl_outer", "#ff6a1a", 3.4), root, scale=(1, 1, 1.6), segs=12)
        sphere("Mid", 0.3, T(0, 0.42, 0.05), G("fb_mid", "#ffa020", 4.0), root, scale=(1, 1, 1.5), segs=10)
        sphere("Core", 0.17, T(0, 0.32, 0.08), G("fb_core", "#fff2b0", 6.0), root, scale=(1, 1, 1.4), segs=8)
        sphere("Tip", 0.14, T(0.05, 1.05, 0), G("fl_outer", "#ff6a1a", 3.4), root, scale=(1, 1, 1.8), segs=6)

    def water(root):
        m, m2, m3 = G("wt", "#3fb8ff", 2.4), G("wt_core", "#c8f0ff", 3.0), G("wt_deep", "#2a7fe0", 1.6)
        n = 34
        for k in range(n):  # an S-curve whip: up from the hand, out to +z, curling at the tip
            u = k / (n - 1)
            x = math.sin(u * 2 * math.pi) * 0.9
            y = 0.2 + math.sin(u * math.pi) * 2.6
            z = u * 5.2
            r = 0.42 * (1 - u * 0.65)
            sphere(f"W{k}", r, T(x, y, z), m if k % 3 else m3, root, segs=10)
            if k % 2 == 0:
                sphere(f"Wc{k}", r * 0.55, T(x, y + r * 0.35, z), m2, root, segs=8)
        rnd = random.Random(7)
        for k in range(14):  # droplets
            u = rnd.random()
            sphere(f"Drop{k}", rnd.uniform(0.06, 0.13), T(math.sin(u * 6.28) * 0.9 + rnd.uniform(-0.7, 0.7), 0.4 + math.sin(u * math.pi) * 2.6 + rnd.uniform(-0.6, 0.7),
                                                         u * 5.2 + rnd.uniform(-0.4, 0.4)), m2, root, segs=6)

    def rocks(root):
        rk, rk2 = M("rock", "#8a7a66", 0.9), M("rock2", "#6f6252", 0.9)
        gl = G("earth", "#46e06a", 3.2)
        rnd = random.Random(4)
        for k in range(9):
            a = 2 * math.pi * k / 9 + rnd.uniform(-0.15, 0.15)
            r = 1.5 + rnd.uniform(-0.2, 0.4)
            h = 1.8 + rnd.uniform(0, 1.4)
            B(f"Rock{k}", (0.9 + rnd.uniform(0, 0.4), h, 0.9 + rnd.uniform(0, 0.4)), (math.cos(a) * r, h / 2 - 0.2, math.sin(a) * r), rk if k % 2 else rk2,
              root, bevel=0.15, rot=(rnd.uniform(-1, 1) * 18 * math.sin(a), rnd.uniform(-1, 1) * 18 * math.cos(a), math.degrees(a)))
            B(f"Crack{k}", (0.1, h * 0.7, 0.06), (math.cos(a) * (r - 0.48), h / 2 - 0.1, math.sin(a) * (r - 0.48)), gl, root, bevel=0.0,
              rot=(0, 0, math.degrees(a)))
        B("Pillar", (1.0, 3.4, 1.0), (0, 1.5, 0), rk2, root, bevel=0.2, rot=(0, 0, 20))
        for k in range(6):
            a = rnd.uniform(0, 6.28)
            B(f"Chunk{k}", (0.4, 0.4, 0.4), (math.cos(a) * rnd.uniform(0.6, 2.6), rnd.uniform(3.0, 4.2), math.sin(a) * rnd.uniform(0.6, 2.6)), rk, root, bevel=0.1,
              rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
        torus("GlowRing", 2.3, 0.08, T(0, 0.05, 0), gl, root, segs=(48, 5))

    def wind(root):
        ms = [G("wind", "#eef2f8", 1.8), G("wind2", "#c8d0de", 1.2)]
        for s in range(3):
            n = 40
            for k in range(n):
                u = k / (n - 1)
                a = s * 2 * math.pi / 3 + u * 2.4 * math.pi
                r = 1.2 + u * 1.2
                y = 0.3 + u * 5.2
                w = 0.28 * (1 - abs(u - 0.5) * 1.2)
                B(f"Rib{s}_{k}", (0.55, w, 0.09), (math.cos(a) * r, y, math.sin(a) * r), ms[k % 2], root, bevel=0.0,
                  rot=(0, -12, -math.degrees(a) + 90))
        rnd = random.Random(9)
        for k in range(10):
            a = rnd.uniform(0, 6.28)
            sphere(f"Leaf{k}", 0.14, T(math.cos(a) * rnd.uniform(1.2, 2.6), rnd.uniform(0.5, 5), math.sin(a) * rnd.uniform(1.2, 2.6)),
                   M("leaf_w", ["#7cc860", "#ffd34d"][k % 2], 0.7), root, scale=(1, 0.3, 0.6), segs=6)

    def wave(root):
        m, m2, m3 = G("wave", "#bfe6ff", 3.4), G("wave_core", "#ffffff", 4.2), G("wave_blue", "#3fb8ff", 2.4)
        W = 70
        B("Base", (W, 0.6, 0.8), (0, 0.3, 0), m3, root, bevel=0.0)
        r6.cyl("Crest", 0.45, W, T(0, 5.2, 0), m2, root, axis="X", segs=10, bevel=0.0)
        r6.cyl("Crest2", 0.3, W, T(0, 4.4, -0.6), m, root, axis="X", segs=8, bevel=0.0)
        rnd = random.Random(12)
        for k in range(64):
            x = -W / 2 + (k + 0.5) * W / 64 + rnd.uniform(-0.3, 0.3)
            h = rnd.uniform(2.0, 5.2)
            B(f"Streak{k}", (0.22, h, 0.22), (x, h / 2, rnd.uniform(-0.5, 0.5)), m if k % 3 else m3, root, bevel=0.0)
        for k in range(50):
            sphere(f"Spark{k}", rnd.uniform(0.1, 0.22), T(rnd.uniform(-W / 2, W / 2), rnd.uniform(0.5, 6.5), rnd.uniform(-1.2, 1.2)), m2, root, segs=6)

    def statue_eyes(on):
        def fn(root):
            m = G("statue_eye", "#3fb8ff", 5.0) if on else M("statue_eye_off", "#7f8794", 0.8)
            for sx in (-1, 1):
                B(f"Eye{sx}", (0.5, 0.34, 0.12), (sx * 0.5, 0, 0), m, root, bevel=0.03)
                if on:
                    B(f"EyeCore{sx}", (0.24, 0.16, 0.08), (sx * 0.5, 0.02, 0.06), G("statue_eye_core", "#e8f8ff", 6.0), root, bevel=0.0)
        return fn

    def drop(on):
        def fn(root):
            if on:
                sphere("Orb", 0.62, T(0, 0, 0), G("drop_core", "#f0f8ff", 3.6), root, segs=16)
                for k, c in enumerate(("red", "green", "blue", "gray")):
                    a = k * math.pi / 2 + 0.4
                    sphere(f"Mote{k}", 0.24, T(math.cos(a) * 0.8, 0.15 * (k % 2), math.sin(a) * 0.8), G("mote_" + c, COLS[c][0], 4.0), root, segs=10)
            else:
                sphere("Orb", 0.62, T(0, 0, 0), M("drop_off", "#8d8f96", 0.85), root, segs=16)
                B("Crack", (0.06, 0.7, 0.05), (0.12, 0.05, 0.6), M("ink", "#1b1c22", 0.6), root, bevel=0.0, rot=(0, 20, 0))
        return fn

    def flower(state):
        def fn(root):
            if state == "dead":
                C("Stem", 0.06, 0.8, (0.12, 0.38, 0), M("stem_dead", "#8a7a4a", 0.9), root, segs=6, bevel=0.0)
                for k in range(5):
                    a = 2 * math.pi * k / 5
                    sphere(f"Pet{k}", 0.16, T(0.42 + math.cos(a) * 0.18, 0.62, math.sin(a) * 0.18), M("petal_dead", "#8a6a4a", 0.9), root, scale=(1, 0.4, 0.5), segs=6)
                sphere("Mid", 0.1, T(0.42, 0.62, 0), M("mid_dead", "#5a4a32", 0.9), root, segs=6)
            else:
                C("Stem", 0.06, 1.0, (0, 0.5, 0), M("stem", "#3f9e3e", 0.7), root, segs=6, bevel=0.0)
                for sx in (-1, 1):
                    sphere(f"Leaf{sx}", 0.16, T(sx * 0.16, 0.42, 0), M("leaf_g", "#4fbf4e", 0.7), root, scale=(1.6, 0.6, 0.3), segs=6)
                for k in range(6):
                    a = 2 * math.pi * k / 6
                    sphere(f"Pet{k}", 0.17, T(math.cos(a) * 0.2, 1.1 + math.sin(a) * 0.2, 0.02), M("petal", "#ffd34d", 0.5, emit="#ffc23a", es=0.6), root,
                           scale=(1, 0.35, 1), segs=8)
                sphere("Mid", 0.12, T(0, 1.1, 0.06), M("mid", "#ff8a2a", 0.5), root, segs=8)
        return fn

    def flower_tree(root):
        B("Trunk", (0.8, 4.0, 0.8), (0, 2.0, 0), M("trunk", "#7a5234", 0.9), root, bevel=0.15)
        for sx in (-1, 1):
            B(f"Branch{sx}", (0.4, 2.2, 0.4), (sx * 0.9, 4.2, 0), M("trunk", "#7a5234", 0.9), root, bevel=0.1, rot=(0, sx * 35, 0))
        lv = M("leaf_tree", "#5fbf4e", 0.8, emit="#3dbf4a", es=0.35)
        rnd = random.Random(6)
        for k, (x, y, z, r) in enumerate(((0, 5.6, 0, 2.0), (-1.6, 5.0, 0.4, 1.5), (1.6, 5.1, -0.3, 1.5), (0, 6.6, -0.6, 1.4), (0.4, 5.2, 1.4, 1.3))):
            sphere(f"Leaves{k}", r, T(x, y, z), lv, root, segs=12)
        for k in range(26):
            a, e = rnd.uniform(0, 6.28), rnd.uniform(-0.3, 1.0)
            sphere(f"Bloom{k}", 0.22, T(math.cos(a) * 2.0 * math.cos(e), 5.6 + math.sin(e) * 1.8, math.sin(a) * 1.8 * math.cos(e)),
                   M("bloom", "#ffd34d", 0.5, emit="#ffc23a", es=1.0) if k % 2 else M("bloom2", "#ffffff", 0.5, emit="#fff2c8", es=0.8), root, segs=6)
        torus("GlowRing", 1.6, 0.08, T(0, 0.05, 0), G("earth", "#46e06a", 3.2), root, segs=(40, 5))

    def raincloud(root):
        cm = M("raincloud", "#7f93b8", 0.9, emit="#9fb4d8", es=0.15)
        for k, (x, y, z, r) in enumerate(((0, 2.3, 0, 0.75), (-0.7, 2.1, 0.1, 0.55), (0.7, 2.1, -0.1, 0.6), (0.2, 2.6, -0.2, 0.55), (-0.3, 2.5, 0.3, 0.5))):
            sphere(f"Puff{k}", r, T(x, y, z), cm, root, scale=(1, 1, 0.7), segs=10)
        rnd = random.Random(3)
        dm = G("rain", "#8fd4ff", 1.6)
        for k in range(18):
            B(f"Rain{k}", (0.05, 0.45, 0.05), (rnd.uniform(-0.8, 0.8), rnd.uniform(0.2, 1.7), rnd.uniform(-0.4, 0.4)), dm, root, bevel=0.0)

    def rainbow(root):
        cols = ["#ff4a3a", "#ff9a2a", "#ffd34d", "#46e06a", "#3fb8ff", "#8a6aff"]
        for k, c in enumerate(cols):
            ob = torus(f"Band{k}", 7.0 - k * 0.32, 0.17, T(0, 0, 0), G("rb_" + c.lstrip("#"), c, 1.6), root, rot=(90, 0, 0), segs=(64, 5))
            me = ob.data   # keep the upper half only (verts below y 0 removed)
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.05], context="VERTS")
            bm.to_mesh(me)
            bm.free()

    def fish_tank(boil):
        def fn(root):
            fr = M("tankframe", "#2f3640", 0.4, 0.5)
            W, H, D = 4.0, 2.4, 1.8
            for sx in (-1, 1):
                for sz in (-1, 1):
                    B(f"Post{sx}{sz}", (0.14, H, 0.14), (sx * W / 2, H / 2, sz * D / 2), fr, root, bevel=0.0)
            B("Lid", (W + 0.2, 0.14, D + 0.2), (0, H + 0.07, 0), fr, root, bevel=0.02)
            B("Bottom", (W + 0.2, 0.14, D + 0.2), (0, 0.07, 0), fr, root, bevel=0.02)
            wcol = "#9fe0ff" if not boil else "#c8f0ff"
            B("Water", (W - 0.1, H * 0.82, D - 0.1), (0, 0.14 + H * 0.41, 0), M("tankwater" + ("_b" if boil else ""), wcol, 0.1, emit=wcol, es=0.35 if not boil else 0.8),
              root, bevel=0.0)
            B("Gravel", (W - 0.1, 0.25, D - 0.1), (0, 0.27, 0), M("gravel", "#d8a868", 0.9), root, bevel=0.0)
            for k, (x, y, c) in enumerate(((-1.0, 1.3, "#ff8a2a"), (0.8, 1.0, "#ffd34d"), (0.2, 1.7, "#ff6a5a"))):  # fish on the front glass
                sphere(f"Fish{k}", 0.22, T(x, y, D / 2 + 0.02), M("fish_" + c.lstrip("#"), c, 0.5), root, scale=(1.4, 0.3, 0.9), segs=8)
                r6.tri(f"FishTail{k}", 0.3, 0.3, 0.06, T(x - 0.35, y + 0.15, D / 2 + 0.02), M("fish_" + c.lstrip("#"), c, 0.5), root, rot=(0, 90, 0))
                sphere(f"FishEye{k}", 0.04, T(x + 0.17, y + 0.05, D / 2 + 0.09), M("ink", "#1b1c22", 0.6), root, segs=4)
            for k in range(3):  # weed
                C(f"Weed{k}", 0.08, 1.2, (-1.6 + k * 1.5, 0.9, -0.5), M("weed", "#3f9e3e", 0.7), root, segs=6, bevel=0.0)
            if boil:
                rnd = random.Random(8)
                bm_ = M("bubble", "#ffffff", 0.2, emit="#eaf8ff", es=1.2)
                for k in range(34):
                    sphere(f"Bub{k}", rnd.uniform(0.08, 0.2), T(rnd.uniform(-1.8, 1.8), rnd.uniform(0.5, 2.25), D / 2 + 0.03), bm_, root, segs=6)
                for k in range(8):
                    sphere(f"Top{k}", rnd.uniform(0.18, 0.3), T(rnd.uniform(-1.8, 1.8), H * 0.82 + 0.2, rnd.uniform(-0.6, 0.6)), bm_, root, segs=6)
                sm = M("steam", "#f4f8ff", 0.9, emit="#ffffff", es=0.4)
                for k in range(6):
                    sphere(f"Steam{k}", 0.5 + 0.1 * k, T(rnd.uniform(-1.4, 1.4), H + 0.6 + k * 0.35, rnd.uniform(-0.3, 0.3)), sm, root, scale=(1, 1, 0.7), segs=8)
        return fn

    def win_pane(root):
        fr = M("trim_w", "#f4efe6", 0.6)
        B("Glass", (3.8, 4.2, 0.08), (0, 0, 0), M("pane", "#cfe8ff", 0.2, emit="#dff0ff", es=0.7), root, bevel=0.0)
        for nm, sz, p in (("T", (4.0, 0.22, 0.2), (0, 2.1, 0.05)), ("Bm", (4.0, 0.22, 0.2), (0, -2.1, 0.05)), ("L", (0.22, 4.4, 0.2), (-1.9, 0, 0.05)),
                          ("R", (0.22, 4.4, 0.2), (1.9, 0, 0.05)), ("V", (0.14, 4.2, 0.16), (0, 0, 0.06)), ("H", (3.8, 0.14, 0.16), (0, 0.4, 0.06))):
            B("Frame" + nm, sz, p, fr, root, bevel=0.02)

    def band(root):
        bd = M("band", "#15161b", 0.75)
        for k in range(9):  # a loose dark cloth strip hanging from the grip, folded
            u = k / 8
            B(f"Seg{k}", (0.55, 0.36, 0.08), (math.sin(u * 3.0) * 0.3, -u * 1.9, math.cos(u * 2.2) * 0.15), bd, root, bevel=0.02, rot=(0, 0, math.degrees(math.sin(u * 3)) * 0.4))
        for sx in (-1, 1):
            B(f"Tail{sx}", (0.22, 0.9, 0.05), (sx * 0.25, 0.25, 0.05), bd, root, bevel=0.0, rot=(0, sx * 20, 0))
        B("Knot", (0.3, 0.3, 0.2), (0, 0.05, 0.05), bd, root, bevel=0.06)

    items = {"circle_red_glow": circle("red"), "circle_green_glow": circle("green"), "circle_blue_glow": circle("blue"), "circle_gray_glow": circle("gray"),
             "circle_white_glow": circle("white", 3.4), "fireball_glow": fireball, "flame_glow": flame, "water_glow": water, "rocks": rocks,
             "wind_glow": wind, "wave_glow": wave, "statue_eyes_glow": statue_eyes(True), "statue_eyes_off": statue_eyes(False),
             "drop_glow": drop(True), "drop_off": drop(False), "flower": flower("live"), "flower_dead": flower("dead"), "flower_tree": flower_tree,
             "raincloud": raincloud, "rainbow": rainbow, "fish_tank": fish_tank(False), "fish_tank_boil": fish_tank(True), "win_pane": win_pane,
             "band": band}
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
    sets = ("square", "classroom")
    if want("props"):
        props()
    elif [k for k in only if k not in sets]:
        props([k for k in only if k not in sets])
    for k, fn in (("square", square), ("classroom", classroom)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:24s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
