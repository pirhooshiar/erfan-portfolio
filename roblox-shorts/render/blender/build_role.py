"""Set, story props and episode cast for "In This Town, Every Morning, One Kid Is Secretly the Thief" (Roblox style,
original, no logos; the only words are real-font Inter Black text on the school chalkboard (the freeze-frame sign)).

    python3 blender/build_role.py                     # everything (bpy as a module, or blender -b --factory-startup -P ...)
    python3 blender/build_role.py -- town             # only the set
    python3 blender/build_role.py -- card_star noodle # only some props
    python3 blender/build_role.py -- cast             # only the episode cast (assets/role/<id>.glb + cast.json)

Built by REUSE (owner, Dec 22): the Lightest House street kit (build_lightest: gable_house, wall, window, door_frame,
text), the town kit (build_p1v4: tree, lamp), the snow kit's mounds/mountains in summer colours (build_sbx), the cast v2
rig (castlib_v2, like build_frost's episode cast). Interiors are reused as they are: p1v4/room_kai (my bedroom),
colors/classroom (school, + the chalkboard prop). Mr. Fig's piano is lightest/piano, the cat is lightest/cat, the
baker's hat band is the Lightest chef hat made tall.

Set (assets/role/town.glb): one summer street (no snow). Road along x (z 12..24, centre 18), sidewalks z 9..12 (north,
the chalk-arrow sidewalk) and 24..27 (south), top y 0.08. Lamps on both kerbs. North row (front walls z 2.5, facing
+z), lot centres: bakery -57, Danny -38 (dog house in the yard at (-32.5, 0, 5.5)), Ruby -19, OURS 0, Owen 19 + his
GARAGE (x 26.2..34.8, opening x 27.3..33.7, y 0..5.0; the garage_door prop hangs from (30.5, 5.0, 2.62)), 42, 60.
South row (front walls z 36, facing -z) at x -57..57 every 19; Mr. Fig's house is x -19 south, his big tree stands on
his front lawn (trunk at (-13.5, 0, 31.0)), the piano (prop) goes at (-17.6, 0, 30.6) rotY 180.
Our house (x 0): 12 x 10, walls 8, ridge y 11.9, HOLLOW + lit inside (floor y 0.2): door OPENING x -4.2..-1.8 (front
wall z 2.5; lightest/door_leaf hinge at (-4.2, 0.2, 2.55)), window OPENING x 1.4..4.8, y 2.4..5.6 (a kid inside at
(3.1, 0.2, 1.2) faces +z and fills it). Porch deck x -6..0.6, z 2.5..5.0, top y 0.45; one step z 5.0..6.2, top 0.22.
Owen's house (x 19): door x 16.5. Driveway x 27.2..33.8 from the garage to the road.

Props (assets/role/<prop>.glb), Three coords, face +z, origin on the ground under the middle unless noted:
  card_star, card_mask, card_ghost, card_blank: the role cards, 1.0 x 1.4 x 0.06, origin at the centre, front = +z
               (gold star / black card, red glowing rim + a big black eye-mask with glowing red eye holes / see-through glowing frame / plain white), the shared
               back (-z) is navy with a gold border and diamonds. Big hook versions = the same prop at "size" 7-8.
  arrow        a chalk arrow on the sidewalk (3.4 long, points +x), flat, origin at its centre (y 0 = on the surface).
  arrow_seg    one chalk stroke 1.0 long x 0.6 wide (the giant arrow is drawn from these, size 2.4), points +x.
  arrow_head   a chalk arrow head 1.6 wide x 1.2 long, its back edge at x 0, tip at +x.
  chalk        a white chalk stick 0.7 long, origin at its centre, along x.
  bone         Noodle's red squeaky bone, 0.9 long, origin at its centre, along x.
  garage_door  6.4 x 5.0 panel, origin at its TOP middle (hinge); rot x -80 flips it up and out.
  dog_bed      round dog bed (r 1.3), origin on the floor.
  noodle       Noodle: a long brown dachshund (2.4 long, 1.2 tall), big friendly eyes, origin on the ground under the middle.
  donut_hat    the baker's tall chef hat (origin = its bottom, wear on Head offset [0, 0.7, 0]).
  donuts       a stack of five donuts (origin = its bottom, wear on Head offset [0, 0.62, 0]).
  magnifier    magnifying glass (hand prop: on RightArm, offset [0, -2.0, 0.3]).
  trash_can    metal can (r 0.75, 1.7 tall), trash_lid its lid (origin at the lid's back edge = the hinge, y 0).
  bike         a light-blue bike (3.4 long along x, origin on the ground), bike_rack (a hoop rack, 6 long along x).
  ice_block    a frosty block of ice (1.6 cube-ish), origin on the ground.
  chain        a heavy chain loop + padlock (wrap: 5 long along x, origin on the ground), ties the piano to the trunk.
  board_text   the classroom chalkboard sign: "TODAY'S LUNCH: FISH STICKS / TODAY'S THIEF: NOT TELLING" (Inter Black,
               chalk white on a plain green panel 14 x 4.6), origin at the panel centre: put it at (-5.75, 5.9, -13.6).
  ripple       the dent in the air: three faint glowing rings (r 0.35..1.0), facing +z, origin at the centre.
  footprint    a dusty shoe print (0.5 x 1.0), flat, toe toward +z.
  balloon      a round red balloon on a string (origin = the string's bottom end, ~4 tall).
Cast (assets/role/<id>.glb + cast.json, castlib_v2 on the same R6 rig): owen (gray hoodie with the hood DOWN, where
the bone hides), danny (Tim v2 + dog hair everywhere), sponge_guy (fan-art cameo: a yellow square sponge costume,
white collar, red tie, brown shorts), ice_lady (fan-art cameo: an ice-blue princess gown, platinum braid),
gi_guy (fan-art cameo: orange martial-arts suit, blue undershirt + belt, spiky black hair).
"""
import copy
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
from r6 import empty, mat, sphere, torus  # noqa: E402
import build_p1v4 as bp  # noqa: E402  (town kit)
import build_sbx as bs  # noqa: E402  (mounds, mountains, cones)
import build_lightest as bl  # noqa: E402  (street kit: gable_house, wall, window, door_frame, text)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "role")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("rl_" + name, col, rough, metal, emit, es)


TRIM = lambda: M("trim", "#f6f2ea", 0.6)  # noqa: E731
GOLD = lambda: M("gold", "#efbb3f", 0.3, 0.9)  # noqa: E731
INK = lambda: M("ink", "#1b1c22", 0.6)  # noqa: E731
DARKGLASS = lambda: M("darkglass", "#3a5a86", 0.15, 0.1, emit="#22406a", es=0.2)  # noqa: E731
CHALK = lambda: M("chalk", "#3fd4ff", 0.95, emit="#3fd4ff", es=0.25)  # noqa: E731   (bright blue sidewalk chalk: reads on concrete and asphalt)
GRASS = lambda: M("grass", "#7cc45a", 0.95)  # noqa: E731

LOTS_N = {"bakery": -57.0, "danny": -38.0, "ruby": -19.0, "ours": 0.0, "owen": 19.0, "n42": 42.0, "n60": 60.0}
SOUTH = (-57.0, -38.0, -19.0, 0.0, 19.0, 38.0, 57.0)
FIG_X = -19.0


def plain_house(root, nm, x, z, face, body, roof, w=12, d=10, h=7.5, rise=3.6, door_x=-2.5, wins=(3.6,), lit=False, rotY=0):
    g = empty(nm)
    bl.gable_house(g, nm + "H", w, d, h, rise, M("nb_" + body.lstrip("#"), body, 0.8), M("roof_" + roof.lstrip("#"), roof, 0.7), TRIM(),
                   snow=False, lights=False)
    B(nm + "Door", (2.4, 4.6, 0.3), (door_x, 2.4, d / 2 + 0.1), M("door_" + roof.lstrip("#"), roof, 0.6), g, bevel=0.05)
    bl.door_frame(g, nm + "DoorF", door_x, 2.4, 4.6, d / 2 + 0.12, TRIM())
    sphere(nm + "Knob", 0.15, T(door_x + 0.8, 2.4, d / 2 + 0.3), GOLD(), g, segs=8)
    for j, wx in enumerate(wins):
        bl.window(g, f"{nm}W{j}", wx - 1.6, wx + 1.6, 2.6, 5.4, d / 2 + 0.02, TRIM(),
                  M("winlit", "#ffe2a8", 0.4, emit="#ffbf62", es=1.2) if lit and j == 0 else DARKGLASS())
        B(f"{nm}Box{j}", (3.4, 0.6, 0.7), (wx, 2.1, d / 2 + 0.5), M("planter", "#8a5a3a", 0.8), g, bevel=0.05)
        for k in range(4):
            sphere(f"{nm}Fl{j}{k}", 0.3, T(wx - 1.2 + k * 0.8, 2.6, d / 2 + 0.5), M("flower_" + str(k % 3), ["#ff6a8a", "#ffd34d", "#ffffff"][k % 3], 0.7), g, segs=8)
    g.location = T(x, 0, z)
    g.rotation_euler = (0, 0, math.radians(rotY))
    g.parent = root
    return g


# ------------------------------------------------------------------ the set
def town(name="town"):
    r6.reset()
    root = empty("role_town")
    rnd = random.Random(11)
    B("Ground", (700, 0.2, 700), (0, -0.1, -80), GRASS(), root, bevel=0.0)
    B("Road", (300, 0.08, 12), (0, 0.0, 18), M("asphalt", "#4a4d57", 0.9), root, bevel=0.0)
    for i in range(-20, 21):
        B(f"Dash{i}", (2.6, 0.02, 0.3), (i * 7.0, 0.05, 18), M("paint", "#f0ecdc", 0.6), root, bevel=0.0)
    for sz in (-1, 1):
        B(f"Walk{sz}", (300, 0.16, 3), (0, 0.0, 18 + sz * 7.5), M("sidewalk_path", "#a8a39a", 0.85), root, bevel=0.0)
        for k in range(-75, 76):
            B(f"WalkJ{sz}_{k}", (0.07, 0.02, 3), (k * 2.0, 0.08, 18 + sz * 7.5), M("walkjoint", "#8f8a82", 0.85), root, bevel=0.0)
        B(f"Curb{sz}", (300, 0.2, 0.4), (0, 0.04, 18 + sz * 6.2), M("curb", "#c4beb4", 0.7), root, bevel=0.04)
    # north lots: paths, hedges with gate gaps, the story houses
    doors = {"danny": -40.5, "ruby": -21.5, "ours": -3.0, "owen": 16.5, "n42": 39.5, "n60": 57.5, "bakery": -60.6}
    for nm, x in LOTS_N.items():
        B(f"Path{nm}", (2.8, 0.06, 6.5), (doors[nm], 0.03, 5.75), M("pathstone", "#c8c0b4", 0.85), root, bevel=0.0)
    hedge = M("hedge", "#3f8f3a", 0.9)
    gaps = sorted(list(doors.values()) + [30.5])
    x = -70.0
    k = 0
    while x < 70:
        if all(abs(x - g) > (2.0 if g != 30.5 else 3.8) for g in gaps):
            B(f"Hedge{k}", (1.0, 1.1, 0.9), (x, 0.55, 8.2), hedge, root, bevel=0.3)
            k += 1
        x += 0.95
    # the bakery (flat roof shop, striped awning, donuts in the window)
    g = empty("Bakery")
    bw, bd, bh = 12.0, 10.0, 9.0
    B("BkBody", (bw, bh, bd), (0, bh / 2, 0), M("bk_body", "#f6d8c8", 0.8), g, bevel=0.08)
    B("BkParapet", (bw + 0.6, 0.6, bd + 0.6), (0, bh + 0.3, 0), M("bk_trim", "#a8503a", 0.7), g, bevel=0.06)
    B("BkBase", (bw + 0.2, 0.8, bd + 0.2), (0, 0.4, 0), M("bk_base", "#8a5a3a", 0.85), g, bevel=0.04)
    B("BkDoor", (2.4, 4.6, 0.3), (-3.6, 2.4, bd / 2 + 0.05), M("bk_door", "#5a3a22", 0.6), g, bevel=0.05)
    bl.door_frame(g, "BkDoorF", -3.6, 2.4, 4.6, bd / 2 + 0.1, TRIM())
    B("BkShop", (5.4, 3.4, 0.1), (2.2, 3.0, bd / 2 + 0.02), M("winlit", "#ffe8c0", 0.4, emit="#ffcf8a", es=1.0), g, bevel=0.0)
    bl.window(g, "BkShopW", -0.5, 4.9, 1.3, 4.7, bd / 2 + 0.05, TRIM(), glass=None, bars=False)
    for k in range(6):
        torus(f"BkDonut{k}", 0.38, 0.17, T(-0.2 + k * 0.9, 1.75, bd / 2 + 0.4), M("donut_" + str(k % 3), ["#f08ab0", "#7a4a2a", "#f6e6c8"][k % 3], 0.6),
              g, rot=(90, 0, 0), segs=(16, 8))
    for k in range(7):   # striped awning
        B(f"BkAwn{k}", (bw / 7, 0.2, 2.4), (-bw / 2 + bw / 14 + k * bw / 7, 6.6, bd / 2 + 1.1), M("awn_" + str(k % 2), ["#e8505a", "#ffffff"][k % 2], 0.8),
          g, bevel=0.03, rot=(-18, 0, 0))
    torus("BkSignDonut", 1.3, 0.55, T(0, 8.0, bd / 2 + 0.4), M("donut_0", "#f08ab0", 0.6), g, rot=(90, 0, 0), segs=(24, 10))
    g.location = T(LOTS_N["bakery"], 0, -2.5)
    g.parent = root
    # Danny (blue) + his dog house and bowls
    plain_house(root, "Danny", LOTS_N["danny"], -2.5, 1, "#8fb4e0", "#3a4a6a", door_x=-2.5, wins=(3.4,))
    dh = empty("DogHouse")
    red = M("doghouse", "#c84a3a", 0.8)
    B("DhBody", (3.0, 2.4, 3.0), (0, 1.2, 0), red, dh, bevel=0.08)
    B("DhDoor", (1.3, 1.6, 0.1), (0, 0.8, 1.52), M("dark_in", "#1a1418", 0.9), dh, bevel=0.0)
    for sx in (-1, 1):
        B(f"DhRoof{sx}", (2.3, 0.25, 3.6), (sx * 0.85, 3.0, 0), M("dh_roof", "#5a3a2a", 0.7), dh, bevel=0.05, rot=(0, 0, -sx * 35))
    dh.location = T(-32.5, 0, 4.5)
    dh.parent = root
    for k in range(3):
        C(f"Bowl{k}", 0.45, 0.3, (-35.5 + k * 1.1, 0.15, 6.6), M("bowl_" + str(k), ["#3f8fd8", "#e8505a", "#5fbf6a"][k], 0.5), root, segs=12)
    plain_house(root, "Ruby", LOTS_N["ruby"], -2.5, 1, "#c9b4e2", "#5a3a6a", door_x=-2.5, wins=(3.4,))
    # OURS: hollow, door + window openings, lit inside, porch
    g = empty("Ours")
    body, roof = M("ours_body", "#f3e2b8", 0.8), M("ours_roof", "#c0503a", 0.7)
    holes = [(-4.2, -1.8, 0.2, 5.0), (1.4, 4.8, 2.4, 5.6)]
    bl.gable_house(g, "Ours", 12, 10, 8, 3.9, body, roof, TRIM(), holes, snow=False, lights=False, chimney=(-3.5, -1.5, 14.0))
    bl.door_frame(g, "OursDoor", -3.0, 2.4, 4.8, 5.12, TRIM())
    bl.window(g, "OursWin", 1.4, 4.8, 2.4, 5.6, 5.12, TRIM(), glass=None)
    inner = M("ours_inner", "#f6dcb0", 0.9, emit="#ffb060", es=0.22)
    B("OursInBack", (11.1, 7.6, 0.1), (0, 3.9, -4.74), inner, g, bevel=0.0)
    for sx in (-1, 1):
        B(f"OursInSide{sx}", (0.1, 7.6, 9.1), (sx * 5.74, 3.9, 0), inner, g, bevel=0.0)
    for sx in (-1, 1):
        B(f"OursCurt{sx}", (0.7, 3.6, 0.2), (3.1 + sx * 2.05, 4.0, 4.55), M("curtain_teal", "#2fa89a", 0.8), g, bevel=0.06)
    sphere("OursLamp", 0.45, T(-1.0, 6.9, -1.6), M("lamp_glow", "#fff0c8", 0.3, emit="#ffc870", es=3.0), g, segs=10)
    B("OursPic", (1.6, 1.2, 0.08), (-0.6, 4.6, -4.62), M("pic", "#6a9ad8", 0.6), g, bevel=0.0)
    B("OursShelf", (3.0, 3.6, 1.2), (3.6, 1.8, -4.0), M("shelf_wood", "#b8875a", 0.7), g, bevel=0.05)
    deck = M("porch_deck", "#c89a6a", 0.8)
    B("OursDeck", (6.6, 0.45, 2.5), (-2.7, 0.225, 6.25), deck, g, bevel=0.03)
    B("OursStep", (6.6, 0.22, 1.2), (-2.7, 0.11, 8.1), M("step", "#b8b0a6", 0.85), g, bevel=0.03)
    for sx in (-6.0, 0.6):
        C(f"OursPost{sx}", 0.16, 4.8, (sx, 2.85, 7.3), TRIM(), g, segs=10)
    B("OursPorchRoof", (7.2, 0.3, 3.0), (-2.7, 5.4, 6.5), roof, g, bevel=0.06)
    B("OursMailbox", (0.7, 0.8, 1.2), (5.4, 3.3, 11.0), M("mailbox", "#3f6fd8", 0.5), g, bevel=0.1)
    C("OursMailPost", 0.12, 2.9, (5.4, 1.45, 11.0), M("post_wood", "#8a5a3a", 0.8), g, segs=8)
    g.location = T(0, 0, -2.5)
    g.parent = root
    # OWEN: house + the garage
    plain_house(root, "Owen", LOTS_N["owen"], -2.5, 1, "#a8d0a0", "#4a5a3a", door_x=-2.5, wins=(3.4,))
    gg = empty("Garage")
    gw, gd, gh = 8.6, 9.0, 6.2
    gm = M("garage_body", "#a8d0a0", 0.8)
    bl.wall(gg, "GarFront", -gw / 2, gw / 2, 0, gh, gd / 2 - 0.2, 0.4, gm, [(-3.2, 3.2, 0.0, 5.0)])
    B("GarBack", (gw, gh, 0.4), (0, gh / 2, -gd / 2 + 0.2), gm, gg, bevel=0.0)
    B("GarSideR", (0.4, gh, gd), (gw / 2 - 0.2, gh / 2, 0), gm, gg, bevel=0.0)
    B("GarRoof", (gw + 0.6, 0.5, gd + 0.6), (0, gh + 0.25, 0), M("garage_roof", "#4a5a3a", 0.7), gg, bevel=0.06)
    dark = M("dark_in", "#1a1820", 0.95)
    B("GarIn", (gw - 0.8, gh - 0.4, 0.1), (0, gh / 2, -gd / 2 + 0.45), dark, gg, bevel=0.0)
    B("GarInL", (0.1, gh - 0.4, gd - 0.8), (-gw / 2 + 0.25, gh / 2, 0), dark, gg, bevel=0.0)
    B("GarInR", (0.1, gh - 0.4, gd - 0.8), (gw / 2 - 0.45, gh / 2, 0), dark, gg, bevel=0.0)
    B("GarCeil", (gw - 0.4, 0.1, gd - 0.4), (0, gh - 0.15, 0), dark, gg, bevel=0.0)
    B("GarFloor", (gw - 0.4, 0.06, gd - 0.4), (0, 0.03, 0), M("drive", "#9a958c", 0.85), gg, bevel=0.0)
    for k in range(3):
        B(f"GarBox{k}", (1.4, 1.2, 1.2), (-2.6 + k * 0.3, 0.6 + k * 1.2, -3.2), M("box_" + str(k), ["#c9a06a", "#b8905a", "#d8b07a"][k], 0.8), gg, bevel=0.05)
    B("GarLight", (0.8, 0.3, 0.5), (0, 5.6, gd / 2 + 0.3), M("lamp_glow", "#fff0c8", 0.3, emit="#ffc870", es=3.0), gg, bevel=0.05)
    gg.location = T(30.5, 0, -2.0)
    gg.parent = root
    B("Driveway", (6.6, 0.05, 7.0), (30.5, 0.025, 5.5), M("drive", "#9a958c", 0.85), root, bevel=0.0)
    plain_house(root, "N42", 42.0, -2.5, 1, "#f2c4a4", "#6a3a3a", door_x=-2.5, wins=(3.4,))
    plain_house(root, "N60", 60.0, -2.5, 1, "#b4dcd2", "#8a4a3a", door_x=-2.5, wins=(3.4,))
    for k, x in enumerate((-78.0, 80.0)):
        plain_house(root, f"NE{k}", x, -2.5, 1, ["#e8d8b8", "#d8b0e0"][k], ["#5a3a5a", "#4a5a3a"][k])
    # south row (facing -z); Mr. Fig = x -19 (purple), his tree + lawn
    cols = [("#e8a8a0", "#8a3a3a"), ("#c9e0a0", "#6a4a8a"), ("#8a6ab8", "#3a2a5a"), ("#f2d36b", "#3f5a8e"), ("#a8c8e8", "#5a3a3a"),
            ("#d8b0e0", "#4a5a3a"), ("#f0c0a0", "#3a5a6a")]
    for k, x in enumerate(SOUTH):
        c, r = cols[k]
        plain_house(root, f"S{k}", x, 41.0, -1, c, r, door_x=0.0, wins=(-3.6, 3.6), rotY=180, h=7.0 + (k % 3) * 1.0)
        B(f"SPath{k}", (2.8, 0.06, 9.0), (x, 0.03, 31.5), M("pathstone", "#c8c0b4", 0.85), root, bevel=0.0)
        if x != FIG_X:
            for sx in (-1, 1):
                bp.tree(root, f"STree{k}{sx}", x + sx * 7.2, 33.0, h=7.0 + (k % 2), r=2.3)
    bp.tree(root, "FigTree", -13.5, 31.0, h=12.0, r=3.4, col="#4f9e44")
    # lamps on both kerbs
    for i, x in enumerate((-66.5, -47.5, -28.5, -9.5, 9.5, 38.0, 57.0)):
        for sz, z in ((-1, 9.6), (1, 26.4)):
            bp.lamp(root, f"Lamp{i}{sz}", x, z, h=7.6)
    # trees between / behind the north row, the far hills, a far town, mountains
    for k, (x, z) in enumerate(((-47.5, -4.0), (-28.5, -6.0), (-9.4, -9.0), (9.5, -9.0), (36.8, -8.0), (51.0, -4.0), (69.0, -4.0))):
        bp.tree(root, f"NTree{k}", x, z, h=8.0 + (k % 3), r=2.6)
    for k in range(40):
        x, z = rnd.uniform(-95, 95), rnd.uniform(-46, -16)
        bp.tree(root, f"BTree{k}", x, z, h=rnd.uniform(8, 13), r=rnd.uniform(2.6, 3.8), col=["#5fae4a", "#4f9e44", "#6fbf55"][k % 3])
    for k in range(40):
        x, z = rnd.uniform(-95, 95), rnd.uniform(52, 80)
        bp.tree(root, f"FTree{k}", x, z, h=rnd.uniform(8, 12), r=rnd.uniform(2.6, 3.6), col=["#5fae4a", "#4f9e44", "#6fbf55"][k % 3])
    hill = M("grass_hill", "#6aae4e", 0.95)
    for k in range(16):
        bs.mound(root, f"Hill{k}", -160 + k * 22 + rnd.uniform(-5, 5), -130 + rnd.uniform(-10, 10), rnd.uniform(26, 38), y=-6, flat=0.45, m=hill, segs=14)
        bs.mound(root, f"HillS{k}", -160 + k * 22 + rnd.uniform(-5, 5), 170 + rnd.uniform(-10, 10), rnd.uniform(26, 38), y=-6, flat=0.45, m=hill, segs=14)
    for k in range(9):
        bs.mountain(root, f"Mtn{k}", -220 + k * 55, -260 + rnd.uniform(-20, 20), rnd.uniform(40, 60), rnd.uniform(60, 90), col="#6a7aae", cap=False)
    for k in range(36):
        x, z = rnd.uniform(-150, 150), rnd.uniform(-118, -96)
        hh = rnd.uniform(5, 12)
        B(f"FarHouse{k}", (rnd.uniform(6, 10), hh, 6), (x, hh / 2, z), M("far_" + str(k % 4), ["#e8c8a8", "#c8d8e8", "#e8d0e0", "#d8e8c0"][k % 4], 0.9), root, bevel=0.1)
        B(f"FarRoof{k}", (9, 1.2, 7), (x, hh + 0.4, z), M("far_roof", "#b8604a", 0.8), root, bevel=0.2)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ props
def card_back(root, w=1.0, h=1.4, th=0.06):
    navy = M("card_back", "#25306e", 0.5)
    B("CardBack", (w, h, th * 0.5), (0, 0, -th * 0.25), navy, root, bevel=0.0)
    g = GOLD()
    for sx in (-1, 1):
        B(f"CbEdgeV{sx}", (0.06, h - 0.12, 0.02), (sx * (w / 2 - 0.1), 0, -th * 0.5 - 0.01), g, root, bevel=0.0)
    for sy in (-1, 1):
        B(f"CbEdgeH{sy}", (w - 0.2, 0.06, 0.02), (0, sy * (h / 2 - 0.1), -th * 0.5 - 0.01), g, root, bevel=0.0)
    for k, (x, y) in enumerate(((0, 0), (0, 0.38), (0, -0.38), (0.24, 0.19), (-0.24, 0.19), (0.24, -0.19), (-0.24, -0.19))):
        B(f"CbDiam{k}", (0.16, 0.16, 0.02), (x, y, -th * 0.5 - 0.01), M("card_diam", "#7a8ae8", 0.4, emit="#5a6ad8", es=0.6), root, bevel=0.0, rot=(0, 0, 45))


def props(only=None):
    def card_star(root):
        card_back(root)
        B("CardFront", (1.0, 1.4, 0.03), (0, 0, 0.015), M("card_gold", "#e8960a", 0.3, 0.5, emit="#ff9000", es=0.4), root, bevel=0.0)
        for sx in (-1, 1):
            B(f"CfEdgeV{sx}", (0.06, 1.28, 0.02), (sx * 0.4, 0, 0.04), M("card_white", "#fff6dc", 0.4, emit="#ffe6a0", es=1.2), root, bevel=0.0)
        bl.star("CardStar", 0.36, 0.15, 0.08, T(0, 0, 0.06), M("star_glow", "#ffe070", 0.3, emit="#ffd040", es=2.0), root)

    def card_mask(root):
        """Black card, hot red glowing rim, a big black domino eye-mask (pointed wings, two slanted eye holes that glow
        red, side ties) on a red glow plate in the same shape, so it reads as a MASK at any size (not sunglasses)."""
        card_back(root)
        B("CardFront", (1.0, 1.4, 0.03), (0, 0, 0.015), M("card_blackm", "#121216", 0.9), root, bevel=0.0)
        red = M("card_redglow", "#ff1a0a", 0.3, emit="#ff1a0a", es=0.5)   # <= 0.5: look2 keeps it a solid red glow (no neon haze over the card)
        for sx in (-1, 1):
            B(f"CfEdgeV{sx}", (0.07, 1.32, 0.03), (sx * 0.43, 0, 0.045), red, root, bevel=0.0)
        for sy in (-1, 1):
            B(f"CfEdgeH{sy}", (0.86, 0.07, 0.03), (0, sy * 0.63, 0.045), red, root, bevel=0.0)
        half = [(0.0, 0.11), (0.1, 0.17), (0.24, 0.19), (0.34, 0.17), (0.41, 0.24), (0.45, 0.12), (0.42, 0.0), (0.34, -0.1),
                (0.21, -0.14), (0.09, -0.1), (0.0, -0.03)]
        outline = half + [(-x, y) for x, y in reversed(half[1:-1])]
        def flat(nm, pts, z0, z1, m, sc=1.0, dy=0.0):
            bm = bmesh.new()
            a = [bm.verts.new((x * sc, -z0, y * sc + dy)) for x, y in pts]
            b = [bm.verts.new((x * sc, -z1, y * sc + dy)) for x, y in pts]
            bm.faces.new(a)
            bm.faces.new(b[::-1])
            n = len(pts)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((a[i], a[j], b[j], b[i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ob = r6._obj(nm, bm, m, None, bevel=0, smooth=False)
            r6._parent_keep(ob, root)
            return ob
        # left/right halves are convex-ish fans: split the outline into two polygons at x = 0 so faces stay valid
        right = [(0.0, 0.11)] + half[1:-1] + [(0.0, -0.03)]
        left = [(-x, y) for x, y in reversed(right)]
        for sd, poly in (("R", right), ("L", left)):
            flat(f"MaskGlow{sd}", poly, 0.035, 0.045, red, sc=1.18, dy=0.06)
            flat(f"MaskBody{sd}", poly, 0.05, 0.09, M("mask_black", "#0a0a0d", 0.85), sc=1.05, dy=0.06)
        eye = [(0.07, 0.07), (0.15, 0.11), (0.27, 0.1), (0.33, 0.05), (0.26, 0.0), (0.13, 0.01)]
        eyem = M("mask_eyeglow", "#ff3010", 0.3, emit="#ff3010", es=1.0)
        flat("MaskEyeR", eye, 0.092, 0.1, eyem, sc=1.05, dy=0.06)
        flat("MaskEyeL", [(-x, y) for x, y in reversed(eye)], 0.092, 0.1, eyem, sc=1.05, dy=0.06)
        for sx in (-1, 1):
            B(f"MaskTie{sx}", (0.1, 0.035, 0.02), (sx * 0.49, 0.15, 0.06), M("mask_black", "#0a0a0d", 0.85), root, bevel=0.0, rot=(0, 0, sx * -30))
            B(f"MaskTieB{sx}", (0.035, 0.18, 0.02), (sx * 0.47, 0.02, 0.06), M("mask_black", "#0a0a0d", 0.85), root, bevel=0.0, rot=(0, 0, sx * 12))
        B("MaskHalo", (0.84, 0.62, 0.01), (0, 0.1, 0.032), M("card_halo", "#3a0606", 0.7, emit="#a01008", es=0.35), root, bevel=0.0)
        B("MaskQ", (0.1, 0.1, 0.02), (0, -0.4, 0.045), red, root, bevel=0.0, rot=(0, 0, 45))

    def card_ghost(root):
        glow = M("ghost_glow", "#cff4ff", 0.2, emit="#9ae8ff", es=4.0)
        th = 0.06
        for sx in (-1, 1):
            B(f"GhV{sx}", (0.09, 1.4, th), (sx * 0.455, 0, 0), glow, root, bevel=0.0)
        for sy in (-1, 1):
            B(f"GhH{sy}", (0.82, 0.09, th), (0, sy * 0.655, 0), glow, root, bevel=0.0)
        for k in range(8):   # a faint dotted ghost-sheet outline in the empty middle
            a = math.radians(180 - k * 22.5)
            sphere(f"GhDot{k}", 0.035, T(math.cos(a) * 0.2, 0.12 + math.sin(a) * 0.2, 0), glow, root, segs=6)
        for k in range(5):
            sphere(f"GhSide{k}", 0.035, T(-0.2 + k * 0.1, -0.24 + (0.04 if k % 2 else 0), 0), glow, root, segs=6)
        for sy in (0.12, -0.08):
            for sx in (-1, 1):
                sphere(f"GhSideV{sx}{sy}", 0.035, T(sx * 0.2, sy, 0), glow, root, segs=6)

    def card_blank(root):
        card_back(root)
        B("CardFront", (1.0, 1.4, 0.03), (0, 0, 0.015), M("card_plain", "#f6f4ee", 0.6), root, bevel=0.0)

    def arrow(root):
        c = CHALK()
        B("ArShaft", (2.3, 0.02, 0.42), (-0.55, 0.01, 0), c, root, bevel=0.0)
        for s in (-1, 1):
            B(f"ArHead{s}", (1.25, 0.02, 0.4), (0.75, 0.01, s * 0.4), c, root, bevel=0.0, rot=(0, s * 38, 0))
        for k in range(6):   # chalk smudge
            B(f"ArDust{k}", (0.3, 0.01, 0.12), (-1.5 + k * 0.45, 0.005, 0.3 * (1 if k % 2 else -1)), M("chalk_dust", "#9fe6ff", 0.95), root, bevel=0.0)

    def arrow_seg(root):
        B("Seg", (1.04, 0.03, 0.6), (0, 0.015, 0), CHALK(), root, bevel=0.0)

    def arrow_head(root):
        for s in (-1, 1):
            B(f"Head{s}", (1.5, 0.03, 0.6), (0.6, 0.015, s * 0.45), CHALK(), root, bevel=0.0, rot=(0, s * 37, 0))

    def chalk(root):
        C("Chalk", 0.12, 0.7, (0, 0, 0), CHALK(), root, segs=10).rotation_euler = (0, math.radians(90), 0)

    def bone(root):
        red = M("bone_red", "#e8302e", 0.35)
        B("BoneShaft", (0.6, 0.16, 0.16), (0, 0, 0), red, root, bevel=0.06)
        for sx in (-1, 1):
            for sz in (-1, 1):
                sphere(f"BoneKnob{sx}{sz}", 0.14, T(sx * 0.34, 0, sz * 0.1), red, root, segs=10)

    def garage_door(root):
        wh = M("garage_door", "#f2f0ea", 0.6)
        for k in range(4):
            B(f"GdPanel{k}", (6.4, 1.2, 0.15), (0, -0.62 - k * 1.25, 0), wh, root, bevel=0.04)
        for k in range(3):
            B(f"GdWin{k}", (1.6, 0.5, 0.05), (-2.2 + k * 2.2, -0.65, 0.09), DARKGLASS(), root, bevel=0.0)
        B("GdHandle", (0.8, 0.12, 0.12), (0, -4.6, 0.12), M("metal", "#7a7f88", 0.3, 0.8), root, bevel=0.03)

    def dog_bed(root):
        torus("BedRim", 1.05, 0.38, T(0, 0.38, 0), M("bed_fabric", "#d8504a", 0.8), root, rot=(0, 0, 0), segs=(28, 10))
        C("BedCushion", 1.05, 0.3, (0, 0.2, 0), M("bed_cushion", "#f2e0c0", 0.85), root, segs=24)
        for k in range(5):
            a = math.radians(k * 72 + 20)
            sphere(f"BedPaw{k}", 0.08, T(math.cos(a) * 0.45, 0.36, math.sin(a) * 0.45), M("bed_paw", "#c8a880", 0.8), root, scale=(1, 1, 0.3), segs=6)

    def noodle(root):
        fur, belly, dark = M("noodle", "#a8622e", 0.8), M("noodle_belly", "#e8c08a", 0.8), M("noodle_d", "#6a3a1a", 0.8)
        sphere("NBody", 0.55, T(0, 0.75, 0), fur, root, scale=(1.0, 2.2, 0.85), segs=16)
        sphere("NBelly", 0.45, T(0, 0.6, 0.0), belly, root, scale=(0.95, 2.0, 0.7), segs=12)
        sphere("NHead", 0.46, T(0, 1.3, 1.25), fur, root, segs=14)
        sphere("NSnout", 0.28, T(0, 1.18, 1.68), belly, root, scale=(0.9, 1.1, 0.75), segs=12)
        sphere("NNose", 0.1, T(0, 1.26, 1.95), INK(), root, segs=8)
        for sx in (-1, 1):
            sphere(f"NEye{sx}", 0.11, T(sx * 0.2, 1.42, 1.6), INK(), root, segs=10)
            sphere(f"NEyeHi{sx}", 0.04, T(sx * 0.17, 1.47, 1.69), M("eye_hi", "#ffffff", 0.3, emit="#ffffff", es=0.6), root, segs=6)
            sphere(f"NEar{sx}", 0.24, T(sx * 0.42, 1.12, 1.15), dark, root, scale=(0.4, 0.9, 1.4), segs=10)
            for k, z in enumerate((0.8, -0.8)):
                B(f"NLeg{sx}{k}", (0.24, 0.5, 0.26), (sx * 0.3, 0.25, z), fur, root, bevel=0.08)
                sphere(f"NPaw{sx}{k}", 0.14, T(sx * 0.3, 0.06, z + 0.06), belly, root, scale=(1, 1.2, 0.6), segs=8)
        for k in range(4):
            sphere(f"NTail{k}", 0.1 - k * 0.012, T(0, 0.95 + k * 0.14, -1.18 - k * 0.14), fur, root, segs=8)
        B("NCollar", (0.66, 0.14, 0.5), (0, 1.0, 0.98), M("collar_blue", "#2f6fd8", 0.5), root, bevel=0.05, rot=(-30, 0, 0))
        sphere("NTag", 0.08, T(0, 0.88, 1.2), GOLD(), root, segs=8)

    def donut_hat(root):
        w = M("chef", "#ffffff", 0.8)
        C("ChefBand", 0.78, 1.6, (0, 0.8, 0), w, root, segs=18)
        for k, (x, z) in enumerate(((0, 0), (-0.45, 0.1), (0.45, 0.1), (0, -0.4), (0, 0.45))):
            sphere(f"ChefPuff{k}", 0.66, T(x, 1.95, z), w, root, segs=12)

    def donuts(root):
        cols = ["#f08ab0", "#7a4a2a", "#f6e6c8", "#8ad8f0", "#f08ab0"]
        for k in range(5):
            torus(f"Donut{k}", 0.42, 0.2, T(0, 0.2 + k * 0.34, 0), M("dough", "#d89a5a", 0.7), root, rot=(0, 0, 0), segs=(18, 8))
            torus(f"Icing{k}", 0.42, 0.17, T(0, 0.27 + k * 0.34, 0), M("icing_" + str(k), cols[k], 0.5), root, rot=(0, 0, 0), segs=(18, 8))
            for j in range(4):
                a = math.radians(j * 90 + k * 30)
                B(f"Spr{k}{j}", (0.12, 0.04, 0.04), (math.cos(a) * 0.42, 0.42 + k * 0.34, math.sin(a) * 0.42),
                  M("sprinkle_" + str(j), ["#ff4a4a", "#4ad0ff", "#ffd34d", "#7aff7a"][j], 0.5), root, bevel=0.0, rot=(0, j * 40, 0))

    def magnifier(root):
        C("MgHandle", 0.11, 0.9, (0, 0, 0), M("mg_handle", "#6a3a1a", 0.6), root, segs=10)
        torus("MgRing", 0.42, 0.07, T(0, 0.85, 0), M("metal", "#7a7f88", 0.3, 0.8), root, rot=(90, 0, 0), segs=(24, 8))
        C("MgGlass", 0.4, 0.04, (0, 0.85, 0), M("glass_lens", "#cfeaff", 0.05, 0.0, emit="#a8d8ff", es=0.3), root, segs=20).rotation_euler = (math.radians(90), 0, 0)

    def trash_can(root):
        mt = M("metal_can", "#8e959e", 0.35, 0.7)
        C("CanBody", 0.75, 1.6, (0, 0.8, 0), mt, root, segs=18, r2=0.68)
        for k in range(3):
            torus(f"CanRib{k}", 0.74, 0.04, T(0, 0.35 + k * 0.5, 0), mt, root, segs=(24, 6))

    def trash_lid(root):
        mt = M("metal_can", "#8e959e", 0.35, 0.7)
        C("Lid", 0.82, 0.12, (0, 0.06, 0.8), mt, root, segs=18)
        C("LidTop", 0.4, 0.14, (0, 0.18, 0.8), mt, root, segs=14)
        torus("LidHandle", 0.22, 0.05, T(0, 0.3, 0.8), M("metal", "#7a7f88", 0.3, 0.8), root, rot=(90, 0, 0), segs=(14, 6))

    def bike(root):
        frm, tire = M("bike_frame", "#7ac8e8", 0.35, 0.3), M("tire", "#1e1e22", 0.7)
        for k, x in enumerate((-1.2, 1.2)):
            torus(f"Wheel{k}", 0.75, 0.09, T(x, 0.8, 0), tire, root, rot=(90, 0, 0), segs=(24, 6))
            C(f"Hub{k}", 0.12, 0.2, (x, 0.8, 0), M("metal", "#7a7f88", 0.3, 0.8), root, segs=8).rotation_euler = (math.radians(90), 0, 0)
        for k, (a, b) in enumerate((((-1.2, 0.8), (0.0, 0.8)), ((0.0, 0.8), (0.9, 1.9)), ((-0.4, 1.9), (0.9, 1.9)), ((-1.2, 0.8), (-0.4, 1.9)),
                                    ((0.0, 0.8), (-0.4, 1.9)), ((1.2, 0.8), (0.9, 1.9)))):
            L = math.dist(a, b)
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            B(f"Bar{k}", (L, 0.13, 0.13), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), frm, root, bevel=0.04, rot=(0, 0, ang))
        B("Seat", (0.7, 0.18, 0.35), (-0.45, 2.1, 0), M("seat", "#2a2a30", 0.6), root, bevel=0.08)
        B("Handle", (0.12, 0.12, 1.1), (0.95, 2.2, 0), M("metal", "#7a7f88", 0.3, 0.8), root, bevel=0.03)
        B("Basket", (0.6, 0.45, 0.7), (1.45, 1.95, 0), M("basket_wood", "#c8a06a", 0.8), root, bevel=0.06)

    def bike_rack(root):
        mt = M("metal", "#7a7f88", 0.3, 0.8)
        for k in range(4):
            torus(f"Hoop{k}", 0.8, 0.07, T(-2.4 + k * 1.6, 0.8, 0), mt, root, rot=(90, 0, 0), segs=(20, 6))
        B("RackBase", (6.0, 0.1, 0.3), (0, 0.05, 0), mt, root, bevel=0.02)

    def ice_block(root):
        ice = M("ice_block", "#bfe8ff", 0.08, 0.0, emit="#8ad0ff", es=0.35)
        B("Ice", (1.4, 1.5, 1.3), (0, 0.75, 0), ice, root, bevel=0.18)
        for k, (x, y, z) in enumerate(((0.5, 1.4, 0.3), (-0.5, 1.2, -0.3), (0.2, 0.3, 0.6))):
            B(f"IceChip{k}", (0.5, 0.5, 0.5), (x, y, z), ice, root, bevel=0.12, rot=(20 * k, 30 + k * 15, 10))
        for k in range(5):
            bs.cone(f"Icicle{k}", 0.12, 0.01, 0.6, (-0.6 + k * 0.3, -0.0 + 0.3, 0.68), ice, root, segs=5)

    def chain(root):
        mt = M("metal_chain", "#9aa2ac", 0.3, 0.85)
        n = 22
        for k in range(n):   # a loop round the trunk (x 0) to the piano (x -4)
            a = 2 * math.pi * k / n
            x, z = -2.0 + math.cos(a) * 2.3, math.sin(a) * 0.75
            torus(f"Link{k}", 0.16, 0.05, T(x, 2.6 + 0.12 * math.sin(a * 2), z), mt, root, rot=(90 if k % 2 else 0, math.degrees(a), 0), segs=(10, 5))
        g = GOLD()
        B("Lock", (0.55, 0.6, 0.3), (0.15, 2.2, 0.9), g, root, bevel=0.08)
        torus("LockLoop", 0.2, 0.06, T(0.15, 2.55, 0.9), M("metal", "#7a7f88", 0.3, 0.8), root, rot=(90, 0, 0), segs=(12, 5))

    def board_text(root):
        B("Panel", (14.0, 4.6, 0.04), (0, 0, 0), M("board_green", "#2f5a48", 0.9), root, bevel=0.0)
        ch = M("chalk_text", "#eef2ea", 0.9, emit="#ffffff", es=0.15)
        bl.text(root, "TODAY'S LUNCH: FISH STICKS", 0.78, (0, 0.65, 0.03), ch, extrude=0.01)
        bl.text(root, "TODAY'S THIEF: NOT TELLING", 0.78, (0, -0.95, 0.03), ch, extrude=0.01)
        for k in range(10):
            B(f"Smudge{k}", (0.9, 0.08, 0.01), (-6.0 + k * 1.3, -1.9 + (k % 3) * 0.05, 0.025), M("chalk_dust", "#7a9a88", 0.95), root, bevel=0.0)

    def ripple(root):
        for k, r in enumerate((0.35, 0.65, 0.98)):
            torus(f"Ring{k}", r, 0.035 - k * 0.006, T(0, 0, 0), M("ripple_glow", "#dff6ff", 0.2, emit="#bfeeff", es=1.6 - k * 0.4), root, rot=(90, 0, 0), segs=(32, 5))

    def footprint(root):
        d = M("print_dust", "#5e5a54", 0.95)
        sphere("Sole", 0.25, T(0, 0.012, 0.15), d, root, scale=(0.9, 1.3, 0.05), segs=10)
        sphere("Heel", 0.2, T(0, 0.012, -0.3), d, root, scale=(0.9, 1.0, 0.05), segs=10)

    def balloon(root):
        red = M("balloon_red", "#e8303a", 0.25)
        sphere("Ball", 0.75, T(0, 3.6, 0), red, root, scale=(1, 1, 1.15), segs=18)
        bs.cone("Knot", 0.12, 0.03, 0.25, (0, 2.68, 0), red, root, segs=8)
        C("String", 0.02, 2.6, (0, 1.3, 0), M("string", "#f2f2f2", 0.6), root, segs=5, bevel=0.0)

    items = {"card_star": card_star, "card_mask": card_mask, "card_ghost": card_ghost, "card_blank": card_blank, "arrow": arrow,
             "arrow_seg": arrow_seg, "arrow_head": arrow_head, "chalk": chalk, "bone": bone, "garage_door": garage_door,
             "dog_bed": dog_bed, "noodle": noodle, "donut_hat": donut_hat, "donuts": donuts, "magnifier": magnifier,
             "trash_can": trash_can, "trash_lid": trash_lid, "bike": bike, "bike_rack": bike_rack, "ice_block": ice_block,
             "chain": chain, "board_text": board_text, "ripple": ripple, "footprint": footprint, "balloon": balloon}
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))


PROP_NAMES = ["card_star", "card_mask", "card_ghost", "card_blank", "arrow", "arrow_seg", "arrow_head", "chalk", "bone", "garage_door",
              "dog_bed", "noodle", "donut_hat", "donuts", "magnifier", "trash_can", "trash_lid", "bike", "bike_rack", "ice_block",
              "chain", "board_text", "ripple", "footprint", "balloon"]


# ------------------------------------------------------------------ cast (castlib_v2 on the same R6 rig)
def cast_specs():
    V2 = os.path.join(ROOT, "cast", "v2")
    V1 = os.path.join(ROOT, "cast")
    zack = json.load(open(os.path.join(V2, "zack.json")))
    tim = json.load(open(os.path.join(V2, "tim.json")))
    jm = json.load(open(os.path.join(V1, "jax_mom.json")))
    bm = json.load(open(os.path.join(V1, "booed_man.json")))
    out = {}

    def base(d, nid, name):
        s = copy.deepcopy({k: v for k, v in d.items() if k != "variants"})
        s["id"], s["name"] = nid, name
        return s

    s = base(zack, "owen", "Owen")
    s["build"]["garments"] = [{"type": "hood_down", "color": "#5a6070"}]
    s["wear"] = dict(s["wear"], hair="#5a3a22", hairTip="#8a5a32", top={"style": "hoodie", "color": "#5a6070", "string": "#f3efe6", "cuff": "#4a505e"},
                     pants={"style": "jeans", "color": "#2f4a7a"},
                     shoes={"color": "#f2f2f2", "sole": "#ffffff", "toe": "#e8e8e8", "stripe": "#e8302e", "lace": "#ffffff"},
                     face=dict(s["wear"]["face"], iris="#6a4a2a"))
    s["build"]["body"] = dict(s["build"]["body"], shoe_colors={"outsole": "#1d1e24", "tongue": "#ffffff", "heel": "#e8302e"})
    out["owen"] = s
    s = base(tim, "danny", "Danny")
    s["build"]["garments"] = s["build"].get("garments", []) + [{"type": "dog_hair", "colors": ["#f2e6d0", "#a8743e", "#3a2a1e", "#d8c8b0"]}]
    s["wear"] = dict(s["wear"], skin="#8a5a3c")
    out["danny"] = s
    sg = base(bm, "sponge_guy", "Sponge Guy")
    sg["build"]["hair"] = {"style": "short_crop", "t": 0.6}
    sg["build"]["garments"] = [{"type": "sponge_box"}]
    sg["build"]["accessories"] = []
    sg["build"]["body"] = dict(sg["build"]["body"], legs="shorts", socks="#ffffff", shoes="flat")
    sg["wear"] = dict(sg["wear"], skin="#d9a27a", hair="#4a2c1a", top={"style": "tee", "color": "#ffffff"}, pants={"style": "slacks", "color": "#8a5a2a"},
                      shoes={"color": "#1e1e22", "sole": "#111111", "toe": "#2a2a30", "stripe": "#111111", "lace": "#333333"},
                      face={"freckles": False, "lashes": False})
    out["sponge_guy"] = sg
    il = base(jm, "ice_lady", "Ice Lady")
    il["build"]["garments"] = [{"type": "ice_gown"}]
    il["build"]["accessories"] = [{"type": "braid", "color": "#f2ead2"}]
    il["wear"] = dict(il["wear"], skin="#f1cdb0", hair="#f2ead2", top={"style": "tee", "color": "#9ad8f2", "trim": "#cfeeff"},
                      pants={"style": "slacks", "color": "#7ac0e8"}, face=dict(il["wear"].get("face", {}), lashes=True, freckles=False))
    out["ice_lady"] = il
    gi = base(bm, "gi_guy", "Gi Guy")
    gi["build"]["hair"] = {"style": "bald"}
    gi["build"]["garments"] = [{"type": "gi"}]
    gi["build"]["accessories"] = [{"type": "spiky_hair", "color": "#16161c"}]
    gi["wear"] = dict(gi["wear"], skin="#e8b48c", hair="#16161c", top={"style": "tee", "color": "#f07a1e"}, pants={"style": "slacks", "color": "#f07a1e"},
                      shoes={"color": "#2a4ab8", "sole": "#1a2a6a", "toe": "#2a4ab8", "stripe": "#1a2a6a", "lace": "#1a2a6a"},
                      face={"freckles": False, "lashes": False})
    out["gi_guy"] = gi
    return out


def register_garments():
    import castlib
    import castlib_v2
    from castlib import fixed, HZ
    from r6 import box as rb, sculpt, strands

    def g_hood_down(P, a):
        """A hoodie hood pulled DOWN: a soft fabric lump on the upper back + a rim (the bone hides in it)."""
        c = fixed("hood", a["color"], 0.8)
        t = P["torso"]
        sculpt("HoodDown", [("ball", (1.55, 0.7, 0.62), (0, 0.66, 3.92), None), ("ball", (1.3, 0.55, 0.55), (0, 0.78, 3.55), None),
                            ("ball", (0.4, 0.6, 0.45), (0.72, 0.35, 3.98), None), ("ball", (0.4, 0.6, 0.45), (-0.72, 0.35, 3.98), None)],
               c, t, voxel=0.035, smooth=10, decimate=0.5)
        rb("HoodRim", (1.5, 0.22, 0.16), (0, 0.98, 4.2), fixed("hoodrim", castlib.shade(a["color"], -0.18), 0.8), t, bevel=0.07)
        sm = fixed("string", "#f3efe6", 0.6)
        for sx in (-1, 1):
            rb(f"HoodString{sx}", (0.07, 0.07, 0.7), (sx * 0.28, -0.57, 3.62), sm, t, bevel=0.02)
        rb("HoodPocket", (1.4, 0.06, 0.6), (0, -0.53, 2.45), fixed("hoodpocket", castlib.shade(a["color"], -0.1), 0.8), t, bevel=0.04)

    def g_dog_hair(P, a):
        """Dog hair everywhere: little tufts in four dog colours on the torso, arms and legs."""
        rnd = random.Random(5)
        cols = [fixed(f"doghair{i}", c, 0.95) for i, c in enumerate(a["colors"])]
        t = P["torso"]
        for k in range(26):
            side = rnd.choice((-1, 1))
            x, z = rnd.uniform(-0.9, 0.9), rnd.uniform(2.15, 3.9)
            rb(f"Tuft{k}", (rnd.uniform(0.14, 0.26), 0.06, rnd.uniform(0.08, 0.16)), (x, side * 0.56, z), cols[k % 4], t, bevel=0.02,
               rot=(0, rnd.uniform(-60, 60), 0))
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            for k in range(6):
                rb(f"{side}Tuft{k}", (0.16, 0.06, 0.12), (x + rnd.uniform(-0.4, 0.4), rnd.choice((-0.53, 0.53)), rnd.uniform(2.5, 3.9)), cols[k % 4],
                   P[side + "Arm"], bevel=0.02, rot=(0, rnd.uniform(-60, 60), 0))
        for side, x in (("Left", 0.5), ("Right", -0.5)):
            for k in range(5):
                rb(f"{side}LegTuft{k}", (0.16, 0.06, 0.12), (x + rnd.uniform(-0.35, 0.35), -0.53, rnd.uniform(0.9, 1.9)), cols[(k + 1) % 4],
                   P[side + "Leg"], bevel=0.02, rot=(0, rnd.uniform(-60, 60), 0))

    def g_sponge_box(P, a):
        """The fan-art cameo: a yellow square sponge costume round the torso, pores, a white collar and a red tie."""
        t = P["torso"]
        y = fixed("sponge", "#f4d838", 0.85)
        pore = fixed("sponge_pore", "#c8a820", 0.9)
        rb("SpongeBox", (2.3, 1.7, 2.35), (0, 0, 3.0), y, t, bevel=0.12)
        rnd = random.Random(3)
        for k in range(14):
            rb(f"Pore{k}", (rnd.uniform(0.14, 0.26),) * 2 + (0.05,), (rnd.uniform(-0.95, 0.95), -0.86, rnd.uniform(2.0, 3.95)), pore, t, bevel=0.02, rot=(90, 0, 0))
        for k in range(6):
            rb(f"PoreB{k}", (0.2, 0.2, 0.05), (rnd.uniform(-0.95, 0.95), 0.86, rnd.uniform(2.0, 3.95)), pore, t, bevel=0.02, rot=(90, 0, 0))
        wh = fixed("collar_white", "#ffffff", 0.7)
        for sx in (-1, 1):
            rb(f"SgCollar{sx}", (0.5, 0.1, 0.3), (sx * 0.3, -0.88, 4.0), wh, t, bevel=0.03, rot=(0, sx * 18, 0))
        rb("SgTie", (0.24, 0.08, 0.7), (0, -0.9, 3.55), fixed("tie_red", "#d8302a", 0.6), t, bevel=0.04)
        rb("SgBelt", (2.32, 1.72, 0.22), (0, 0, 1.9), fixed("sponge_belt", "#2a2a30", 0.6), t, bevel=0.04)

    def g_ice_gown(P, a):
        """The fan-art cameo: an ice-blue princess gown (bodice + a long skirt to the floor), sheer cape, snowflake sparkles."""
        t = P["torso"]
        blue = fixed("gown", "#8fd0f0", 0.35)
        light = fixed("gown_light", "#cfeeff", 0.3)
        rb("Bodice", (2.08, 1.1, 1.3), (0, 0, 3.4), blue, t, bevel=0.1)
        for k, (w, z) in enumerate(((2.3, 2.5), (2.6, 1.8), (2.9, 1.1), (3.1, 0.45))):
            rb(f"Skirt{k}", (w, w * 0.62, 0.72), (0, 0, z), blue if k % 2 == 0 else light, t, bevel=0.25)
        rb("Cape", (2.2, 0.08, 3.7), (0, 0.62, 2.3), fixed("gown_cape", "#e6f8ff", 0.2), t, bevel=0.03)
        for k in range(8):
            rb(f"Flake{k}", (0.12, 0.04, 0.12), (-0.9 + (k % 4) * 0.6, -0.6 - (k // 4) * 0.4, 2.6 - (k // 4) * 1.2), fixed("snowflake", "#ffffff", 0.3), t,
               bevel=0.0, rot=(0, 45, 0))

    def a_braid(P, a):
        h = P["head"]
        c = fixed("braid", a["color"], 0.5)
        for k in range(6):
            r = 0.3 - k * 0.025
            rb(f"Braid{k}", (r * 2, r * 2, 0.42), (0.55, 0.55 + k * 0.05, HZ - 0.4 - k * 0.38), c, h, bevel=r * 0.9)
        rb("BraidTie", (0.3, 0.3, 0.12), (0.55, 0.85, HZ - 2.7), fixed("braid_tie", "#8fd0f0", 0.4), h, bevel=0.05)

    def g_gi(P, a):
        """The fan-art cameo: an orange martial-arts suit, crossed front, blue undershirt at the neck, blue belt, blue wristbands."""
        t = P["torso"]
        orange = fixed("gi", "#f07a1e", 0.75)
        blue = fixed("gi_blue", "#2a4ab8", 0.6)
        rb("GiUnder", (0.7, 0.08, 0.7), (0, -0.53, 3.6), blue, t, bevel=0.03)
        for sx in (-1, 1):
            rb(f"GiLapel{sx}", (0.22, 0.06, 1.5), (sx * 0.28, -0.56, 3.35), orange, t, bevel=0.03, rot=(0, -sx * 28, 0))
        rb("GiBelt", (2.08, 1.08, 0.28), (0, 0, 2.2), blue, t, bevel=0.05)
        for sx in (-1, 1):
            rb(f"GiBeltTail{sx}", (0.18, 0.06, 0.55), (sx * 0.3, -0.58, 1.85), blue, t, bevel=0.02, rot=(0, sx * 12, 0))
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            rb(f"{side}Wrist", (1.08, 1.08, 0.24), (x, 0, 2.55), blue, P[side + "Arm"], bevel=0.06)

    def a_spiky_hair(P, a):
        """Big wild black spikes (the old v2 spike builder, so it really is spiky)."""
        h = P["head"]
        c = fixed("hair_spiky", a["color"], 0.5)
        L, Bs = castlib_v2.hair_v2("wild_spiky", {"size": 1.15})
        sculpt("Hair", Bs, c, h, voxel=0.035, smooth=10)
        strands("HairLocks", L, c, h, sides=8, center=(0, 0.1, HZ + 0.2))

    castlib_v2.GARMENTS.update(hood_down=g_hood_down, dog_hair=g_dog_hair, sponge_box=g_sponge_box, ice_gown=g_ice_gown, gi=g_gi)
    castlib_v2.ACCESSORIES.update(braid=a_braid, spiky_hair=a_spiky_hair)
    return castlib_v2


def build_cast(only=None):
    cl = register_garments()
    specs = cast_specs()
    for cid, s in specs.items():
        if only and cid not in only and "cast" not in only:
            continue
        p = os.path.join(OUT, f"{cid}.glb")
        cl.build(s, p)
        print(f"{cid:18s} {os.path.getsize(p) // 1024} KB")
    idx = {cid: {"name": s.get("name", cid), "asset": f"role/{cid}", "wear": s["wear"], "faces": s.get("faces", {}),
                 "scale": s["build"].get("scale", 1.0)} for cid, s in specs.items()}
    json.dump(idx, open(os.path.join(OUT, "cast.json"), "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want_props = [k for k in only if k in PROP_NAMES]
    if not only or want_props:
        props(want_props or None)
    if not only or "town" in only:
        town()
    cast_ids = set(cast_specs())
    if not only or "cast" in only or cast_ids & set(only):
        build_cast(only)
    for f in sorted(os.listdir(OUT)):
        print(f"{f:22s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.3f} MB")
