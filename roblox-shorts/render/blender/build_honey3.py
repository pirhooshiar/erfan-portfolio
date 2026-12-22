"""Set + story props for "Honey Cup" v3 (Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_honey3.py                    # everything
    blender -b --factory-startup -P blender/build_honey3.py -- canyon props    # only some
    (or bpyenv/bin/python blender/build_honey3.py -- ...)

Built by REUSE (owner, Dec 22): the cup table + chant + birthday are the Honey square (honey/square), the dare is the
Honey cafeteria (honey/cafeteria), the sleepless night is the Gold Door room (ggd/room), the high dive is the Glimmer Bay
pool (glimmer_bay: pool x -64..-40, z -6..12, water y 0.9) with a new high-dive tower prop, the kiddie slide is the
Glimmer Bay playground slide (deck (57, 3.0, -1)), the coaster and the haunted house are props dropped into the fair
square (fair_corner + fair_dusk), the water tower is a prop behind the Honey square.
NEW BUILD: Thunder Canyon (set) + the Broken Bridge (props: whole, and three segments that twist/flip/fall).

Sets (assets/honey3/<set>.glb): canyon.
Props (assets/honey3/<prop>.glb): bridge, bridge_near, bridge_mid, bridge_far, rope_snap, bolt, high_dive, coaster,
coaster_car, hot_dog, haunted, ghost, ghost_scared, water_tower, board_rotten.

Conventions as build_honey.py: positions in THREE.JS coordinates through T(x, y, z); the set is built round the origin
with its own floor (shots: "ground": false). Props face +z, origin on the ground under their middle (hand props: the grip).

CANYON: the gap runs along x; near rim (the school side) z >= 20, far rim z <= -20, both tops y 0; canyon floor y -70
(a river); the rock gets darker and more purple with depth. The bridge crosses on x = 0 from z 20 to z -20:
deck y(z) = -1.6 * (1 - (z / 20)^2) (0 at the rims, -1.6 in the middle), deck 3.6 wide (x -1.8..1.8), handrail ropes at
x +-1.9, 2.4 above the deck; ~42% of the boards missing, ~20% rotten (dark, cracked). Anchor posts at (+-2.3, 0, +-20.6).
Warning sign (blank red board with a white X) at (-5.5, 0, 22.5). Crowd area on the near rim x -14..14, z 23..40 (keep
x -3..3, z 20..24 clear: the bridge head). Pines + rocks on both rims; mesas far off.
BRIDGE SEGMENTS (for the flip): near z 20..7, mid 7..-7, far -7..-20. Each one's origin is its pivot on the LEFT handrail
(x -1.9, rail y at the segment's centre zc) so rotating the prop about z (negative = the right side drops) swings it down
under the left rope, like a door: place it at (-1.9, railY(zc), zc) with rot [0, 0, -angle].
railY(z) = deck(z) + 2.4. zc: near 13.5, mid 0, far -13.5.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
import r6  # noqa: E402
from r6 import cyl, empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (T, B, C)
import build_sbx as bs  # noqa: E402  (pine, mound, cone)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "honey3")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("h3_" + name, col, rough, metal, emit, es)


ROCK = [lambda: M("rock_a", "#a2563e", 0.9), lambda: M("rock_b", "#b8704c", 0.9), lambda: M("rock_c", "#86443a", 0.9),
        lambda: M("rock_d", "#c48a5e", 0.9), lambda: M("rock_e", "#6e3a34", 0.9)]
DEEP = ["#7a3e3a", "#683444", "#562c48", "#46264a", "#3a2248", "#2e1c42", "#261838", "#201430", "#1c122a", "#180f24"]
DIRT = lambda: M("dirt", "#9c6a52", 0.95)  # noqa: E731
G = 20.0   # half the gap: rims at z +-G
GRASS = lambda: M("grass_dry", "#7f9a4a", 0.95)  # noqa: E731
WOOD = lambda: M("plank", "#a8743e", 0.8)  # noqa: E731
WOOD2 = lambda: M("plank2", "#8c5c30", 0.8)  # noqa: E731
ROT = lambda: M("plank_rot", "#4f4a2a", 0.95)  # noqa: E731
ROPE = lambda: M("rope", "#d8b878", 0.9)  # noqa: E731
POST = lambda: M("post", "#6b4426", 0.85)  # noqa: E731


def deck_y(z):
    return -1.6 * (1 - (z / G) ** 2)


def rail_y(z):
    return deck_y(z) + 2.4


def rod(nm, p0, p1, r, m, root, segs=6):
    """A round rod (rope, pole) between two THREE.JS points."""
    a, b = Vector(T(*p0)), Vector(T(*p1))
    d = b - a
    o = cyl(nm, r, max(d.length, 0.01), (a + b) / 2, m, root, segs=segs, bevel=0.0)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return o


def rope_line(nm, p0, p1, sag, root, n=8, r=0.09, m=None):
    m = m or ROPE()
    pts = []
    for i in range(n + 1):
        f = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f - sag * 4 * f * (1 - f), p0[2] + (p1[2] - p0[2]) * f))
    for i in range(n):
        rod(f"{nm}{i}", pts[i], pts[i + 1], r, m, root)
    return pts


# ------------------------------------------------------------------ the bridge
BOARD_STATE = {}  # z -> 'ok' | 'rot' | 'gone'


def board_states():
    rnd = random.Random(31)
    zs = [G - 0.55 - k * 0.95 for k in range(42)]
    out = {}
    for k, z in enumerate(zs):
        if k < 2 or k > 39:
            out[z] = 'ok'
        else:
            r = rnd.random()
            out[z] = 'gone' if r < 0.42 else ('rot' if r < 0.62 else 'ok')
    return out


def bridge_part(root, z0, z1, origin, nm):
    """Boards + both handrails + hangers of the bridge between z0 > z1, in coordinates relative to `origin` (world - origin)."""
    ox, oy, oz = origin
    ok, rot = WOOD(), ROT()
    for k, (z, st) in enumerate(sorted(board_states().items(), reverse=True)):
        if not (z1 <= z < z0) or st == 'gone':
            continue
        y = deck_y(z)
        m = ok if st == 'ok' else rot
        tilt = 0 if st == 'ok' else (4 if k % 2 else -5)
        B(f"{nm}Board{k}", (3.6 if st == 'ok' else 3.3, 0.22, 0.62), (0 - ox, y - oy, z - oz), m, root, bevel=0.03, rot=(tilt, 0, 0))
        if st == 'rot':  # a crack notch
            B(f"{nm}Crack{k}", (0.5, 0.24, 0.64), (0.6 - ox, y - oy + 0.01, z - oz), M("crack", "#2a2618", 0.95), root, bevel=0.0)
    # bottom ropes (under the board ends) and handrails, following the sag
    n = max(2, int((z0 - z1) / 1.0))
    for side in (-1, 1):
        bot, top = [], []
        for i in range(n + 1):
            z = z0 - (z0 - z1) * i / n
            bot.append((side * 1.75 - ox, deck_y(z) - 0.16 - oy, z - oz))
            top.append((side * 1.9 - ox, rail_y(z) - oy, z - oz))
        for i in range(n):
            rod(f"{nm}Bot{side}{i}", bot[i], bot[i + 1], 0.08, ROPE(), root)
            rod(f"{nm}Rail{side}{i}", top[i], top[i + 1], 0.1, ROPE(), root)
        for i in range(0, n + 1, 2):  # hangers
            rod(f"{nm}Hang{side}{i}", bot[i], top[i], 0.05, ROPE(), root)


def bridge(root):
    bridge_part(root, G, -G, (0, 0, 0), "Br")


def seg_maker(z0, z1, zc):
    def f(root):
        bridge_part(root, z0, z1, (-1.9, rail_y(zc), zc), "Sg")
    return f


def rope_snap(root):
    """The snapped right handrail: a frayed end hanging from an anchor (origin = the anchor tie point, rope hangs down -y)."""
    pts = [(0, 0, 0), (0.1, -1.4, -0.6), (0.15, -2.8, -0.8), (0.1, -4.0, -0.6)]
    for i in range(3):
        rod(f"Snap{i}", pts[i], pts[i + 1], 0.1, ROPE(), root)
    for k in range(5):  # frayed strands
        a = k * 1.25
        rod(f"Fray{k}", pts[-1], (0.1 + 0.35 * math.cos(a), -4.6, -0.6 + 0.35 * math.sin(a)), 0.035, ROPE(), root)


def board_rotten(root):
    """One rotten board (for the hand-test insert), origin at its centre."""
    B("RBoard", (3.3, 0.22, 0.62), (0, 0, 0), ROT(), root, bevel=0.03)
    B("RCrack", (0.5, 0.24, 0.64), (0.6, 0.01, 0), M("crack", "#2a2618", 0.95), root, bevel=0.0)
    for k in range(4):
        sphere(f"RMoss{k}", 0.12, T(-1.2 + k * 0.7, 0.12, 0.15 * (k % 2)), M("moss", "#5a7a2a", 0.9), root, segs=6)


def bolt(root):
    """A lightning bolt (glowing zigzag), origin at the strike point (bottom); 44 studs tall, flat in x-y."""
    hot = M("bolt", "#f4ecff", 0.2, emit="#e0c8ff", es=14.0)
    pts = [(0, 0, 0), (1.6, 6, 0), (-0.8, 12, 0), (2.0, 19, 0), (-0.5, 26, 0), (1.8, 34, 0), (0.4, 44, 0)]
    for i in range(len(pts) - 1):
        rod(f"Bolt{i}", pts[i], pts[i + 1], 0.42 - i * 0.03, hot, root)
    br = [(2.0, 19, 0), (5.0, 15, 0), (6.5, 11, 0)]
    for i in range(2):
        rod(f"BoltB{i}", br[i], br[i + 1], 0.22, hot, root)
    br2 = [(-0.5, 26, 0), (-4.0, 23, 0), (-5.0, 20, 0)]
    for i in range(2):
        rod(f"BoltC{i}", br2[i], br2[i + 1], 0.18, hot, root)


# ------------------------------------------------------------------ Thunder Canyon (set)
def canyon(name="canyon"):
    r6.reset()
    root = empty(name)
    rnd = random.Random(7)
    # rims: big rock blocks; near (z G..100) and far (z -100..-G), tops y 0, down to y -70
    for side, (za, zb) in (("N", (G, 100)), ("F", (-100, -G))):
        zc, zl = (za + zb) / 2, zb - za
        B(f"Rim{side}", (240, 70, zl), (0, -35, zc), ROCK[1](), root, bevel=0.0)
        B(f"Top{side}", (240, 0.3, zl), (0, -0.15, zc), DIRT(), root, bevel=0.0)
        face = G if side == "N" else -G
        sgn = 1 if side == "N" else -1
        # strata bands on the canyon face + chunky ledges (irregular face)
        for k, y in enumerate(range(-6, -70, -6)):
            B(f"Band{side}{k}", (240, 3.0, 0.6), (0, y, face - sgn * 0.2), M(f"deep{k}", DEEP[min(k, 9)], 0.9), root, bevel=0.0)
        for k in range(40):
            x = rnd.uniform(-110, 110)
            y = rnd.uniform(-66, -4)
            w, h, d = rnd.uniform(4, 14), rnd.uniform(3, 9), rnd.uniform(1.5, 4.5)
            if abs(x) < 6 and y > -14:
                continue
            dk = min(9, int(-y / 7))
            B(f"Ledge{side}{k}", (w, h, d), (x, y, face - sgn * d / 2 + sgn * 0.4), ROCK[rnd.randrange(5)]() if y > -14 else M(f"deep{dk}", DEEP[dk], 0.9), root, bevel=0.25)
        # rim grass patches, rocks, pines (keep the bridge head and the crowd area clear)
        for k in range(26):
            x = rnd.uniform(-90, 90)
            z = sgn * rnd.uniform(G + 2, G + 58)
            if abs(x) < 16 and sgn > 0 and z < G + 22:
                continue
            if abs(x) < 6 and abs(z) < G + 6:
                continue
            bs.pine(root, f"Pine{side}{k}", x, z, h=rnd.uniform(7, 12), r=rnd.uniform(2.0, 3.0), col="#2f5a3a", snowy=False)
        for k in range(30):
            x = rnd.uniform(-80, 80)
            z = sgn * rnd.uniform(G + 1.5, G + 48)
            if abs(x) < 4 and abs(z) < G + 5:
                continue
            s = rnd.uniform(0.8, 2.6)
            sphere(f"Rock{side}{k}", s, T(x, s * 0.35, z), ROCK[rnd.randrange(5)](), root, scale=(1, 0.8, 0.6), segs=7)
        for k in range(14):
            x = rnd.uniform(-60, 60)
            z = sgn * rnd.uniform(G + 4, G + 38)
            if abs(x) < 16 and sgn > 0 and z < G + 22:
                continue
            B(f"Grass{side}{k}", (rnd.uniform(4, 9), 0.1, rnd.uniform(3, 7)), (x, 0.05, z), GRASS(), root, bevel=0.0)
        # bridge anchor posts + a short fence along the rim (gap at the bridge)
        for sx in (-1, 1):
            C(f"Anchor{side}{sx}", 0.35, 4.2, (sx * 2.3, 2.1, sgn * (G + 0.6)), POST(), root, segs=8)
            sphere(f"AnchorCap{side}{sx}", 0.4, T(sx * 2.3, 4.25, sgn * (G + 0.6)), POST(), root, segs=8)
            rod(f"AnchorTie{side}{sx}", (sx * 2.3, 2.4, sgn * (G + 0.6)), (sx * 1.9, 2.4, sgn * G), 0.1, ROPE(), root)
            for k in range(1, 9):
                x = sx * (2.3 + k * 2.6)
                C(f"Fence{side}{sx}{k}", 0.15, 2.2, (x, 1.1, sgn * (G + 0.8)), POST(), root, segs=6)
            rod(f"FenceRail{side}{sx}", (sx * 2.3, 1.8, sgn * (G + 0.8)), (sx * 23.1, 1.8, sgn * (G + 0.8)), 0.08, POST(), root)
    # canyon floor + river
    B("Floor", (240, 1, 2 * G), (0, -70.5, 0), ROCK[4](), root, bevel=0.0)
    B("River", (240, 0.2, 7), (0, -69.9, 0.5), M("river", "#3a5aa8", 0.2, emit="#2a3a88", es=0.4), root, bevel=0.0)
    # far mesas (silhouettes against the storm)
    for k in range(12):
        x = rnd.uniform(-180, 180)
        z = rnd.choice([-1, 1]) * rnd.uniform(110, 200) if k % 3 else rnd.uniform(-200, -120)
        h = rnd.uniform(18, 46)
        w = rnd.uniform(20, 50)
        B(f"Mesa{k}", (w, h, w * 0.7), (x, h / 2 - 6, z), ROCK[rnd.randrange(5)](), root, bevel=0.6)
        B(f"MesaTop{k}", (w * 1.05, 1.2, w * 0.74), (x, h - 6 + 0.6, z), ROCK[(k + 2) % 5](), root, bevel=0.3)
    # the warning sign: two posts, a red-and-white board with a big X (no words)
    sx, sz = -5.5, G + 2.5
    for dx in (-1.2, 1.2):
        C(f"SignPost{dx}", 0.15, 3.6, (sx + dx, 1.8, sz), POST(), root, segs=6)
    B("SignBoard", (3.2, 2.0, 0.2), (sx, 3.0, sz), M("sign_red", "#d8322a", 0.5), root, bevel=0.06)
    for a in (45, -45):
        B(f"SignX{a}", (2.1, 0.36, 0.06), (sx, 3.0, sz - 0.13), M("sign_white", "#f8f6f0", 0.5), root, bevel=0.02, rot=(0, a, 0))
    for a in (45, -45):
        B(f"SignXb{a}", (2.1, 0.36, 0.06), (sx, 3.0, sz + 0.13), M("sign_white", "#f8f6f0", 0.5), root, bevel=0.02, rot=(0, a, 0))
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ other new props
def high_dive(root):
    """High-dive tower: 4 legs, ladder at the back (-z), platform top y 14 with rails, board out to z 6 (top y 14.25)."""
    white, blue = M("hd_white", "#f2f4f8", 0.4), M("hd_blue", "#2f86d8", 0.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"HdLeg{sx}{sz}", (0.5, 14, 0.5), (sx * 1.6, 7, sz * 1.6), white, root, bevel=0.05)
    for y in (4.5, 9.0):
        for sz in (-1, 1):
            B(f"HdBrace{y}{sz}", (3.6, 0.3, 0.3), (0, y, sz * 1.6), blue, root, bevel=0.03)
    B("HdDeck", (4.2, 0.4, 4.2), (0, 13.8, 0), blue, root, bevel=0.05)
    for sx in (-1, 1):
        B(f"HdRail{sx}", (0.2, 0.2, 4.2), (sx * 2.0, 15.2, 0), white, root, bevel=0.02)
        for sz in (-1, 0, 1):
            B(f"HdRailPost{sx}{sz}", (0.18, 1.4, 0.18), (sx * 2.0, 14.5, sz * 2.0), white, root, bevel=0.02)
    for k in range(16):  # ladder at the back
        B(f"HdRung{k}", (1.4, 0.15, 0.15), (0, 0.8 + k * 0.85, -2.3), white, root, bevel=0.02)
    for sx in (-1, 1):
        B(f"HdLadder{sx}", (0.18, 14, 0.18), (sx * 0.75, 7, -2.3), white, root, bevel=0.02)
    B("HdBoard", (1.4, 0.25, 6.0), (0, 14.12, 3.8), M("hd_board", "#3ab0e0", 0.4), root, bevel=0.05)


def coaster_curve(x):
    """Track height (track top) along x: lift hill from x -30 to the crest at x 0 (y 18), drop to y 2 at x 16, flat to 34."""
    if x <= 0:
        f = max(-1.0, x / 30.0)
        return 2 + 16 * (1 - f * f) ** 2
    f = min(1.0, x / 16.0)
    return 2 + 16 * (1 - f * f) ** 2


def coaster(root):
    """Coaster track (runs along x, x -30..34, two rails z +-0.9), white lattice supports, red rails. Origin under x 0."""
    red, white = M("co_red", "#e83a3a", 0.35, 0.3), M("co_white", "#f0f0ea", 0.5)
    xs = [x * 0.5 for x in range(-60, 69)]
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        for sz in (-0.9, 0.9):
            rod(f"CoRail{sz}_{i}", (x0, coaster_curve(x0), sz), (x1, coaster_curve(x1), sz), 0.14, red, root)
        if i % 2 == 0:
            B(f"CoTie{i}", (0.25, 0.14, 2.2), (x0, coaster_curve(x0) - 0.15, 0), white, root, bevel=0.0)
    for x in range(-28, 35, 4):
        y = coaster_curve(x) - 0.25
        for sz in (-1.1, 1.1):
            B(f"CoLeg{x}{sz}", (0.35, y, 0.35), (x, y / 2, sz), white, root, bevel=0.03)
        for yy in range(3, int(y), 4):
            B(f"CoX{x}_{yy}", (0.18, 0.18, 2.4), (x, yy, 0), white, root, bevel=0.0)


def coaster_car(root):
    """A two-seat coaster car (front +z), origin at the wheels' bottom centre. Seat tops y 0.9 (a rider sits at y ~0.3)."""
    red, yel = M("car_red", "#e83a3a", 0.35, 0.2), M("car_yel", "#ffd23a", 0.4)
    B("CarBody", (2.2, 0.9, 3.6), (0, 0.75, 0), red, root, bevel=0.15)
    B("CarNose", (2.0, 1.4, 0.5), (0, 1.0, 1.95), yel, root, bevel=0.15)
    for z in (-0.8, 0.9):
        B(f"CarSeatBack{z}", (2.0, 1.3, 0.25), (0, 1.5, z - 0.75), yel, root, bevel=0.08)
    for sx in (-1, 1):
        for z in (-1.2, 1.2):
            C(f"CarWheel{sx}{z}", 0.3, 0.2, (sx * 1.15, 0.3, z), M("wheel", "#2a2a2e", 0.6), root, segs=10).rotation_euler = (0, math.radians(90), 0)


def hot_dog(root):
    """Hot dog held in a hand (origin at the grip, the middle of the bun), along x."""
    C("Bun", 0.22, 1.3, (0, 0, 0), M("bun", "#e0a45a", 0.8), root, segs=10).rotation_euler = (0, math.radians(90), 0)
    C("Sausage", 0.14, 1.55, (0, 0.14, 0), M("sausage", "#c4482e", 0.5), root, segs=8).rotation_euler = (0, math.radians(90), 0)
    B("Mustard", (1.1, 0.05, 0.06), (0, 0.29, 0), M("mustard", "#ffd21f", 0.4), root, bevel=0.0)


def haunted(root):
    """A crooked haunted house (front +z, door at z 5): dark purple walls, crooked roof, green glowing windows, open door."""
    wall, roof = M("hh_wall", "#4a3a6a", 0.8), M("hh_roof", "#2a2238", 0.8)
    glow = M("hh_glow", "#9aff7a", 0.4, emit="#6aff4a", es=2.6)
    B("HhBody", (12, 10, 10), (0, 5, 0), wall, root, bevel=0.1, rot=(0, 0, 2))
    B("HhTop", (8, 6, 8), (0.6, 12.6, -0.5), wall, root, bevel=0.1, rot=(0, 0, -4))
    bs.cone("HhRoof", 7.4, 0.3, 6.5, (0.8, 18.8, -0.5), roof, root, segs=4)
    bs.cone("HhRoofL", 8.8, 0.4, 3.0, (0, 11.2, 0), roof, root, segs=4)
    B("HhDoorway", (2.6, 4.2, 0.3), (0, 2.1, 5.05), glow, root, bevel=0.0)
    B("HhDoor", (0.3, 4.2, 2.4), (1.5, 2.1, 6.2), M("hh_door", "#2e2416", 0.8), root, bevel=0.04, rot=(0, -60, 0))
    for x, y in ((-3.6, 6.5), (3.6, 6.5), (-3.6, 2.6), (3.6, 2.6), (0.6, 13.0)):
        B(f"HhWin{x}{y}", (1.8, 2.0, 0.2), (x, y, 5.05 if y < 10 else 3.6), glow, root, bevel=0.0)
        B(f"HhBoard{x}{y}", (2.3, 0.3, 0.1), (x, y + 0.2, 5.2 if y < 10 else 3.75), M("hh_plank", "#5a4630", 0.8), root, bevel=0.0, rot=(0, 18, 0))
    for k in range(7):  # broken fence
        x = -7 + k * 2.3
        if k == 3:
            continue
        B(f"HhFence{k}", (0.3, 1.8 - 0.3 * (k % 2), 0.3), (x, 0.9, 9.5), M("hh_fence", "#3a3048", 0.8), root, bevel=0.03, rot=(0, 0, 6 * ((k % 3) - 1)))
    # a dead tree
    C("HhTree", 0.5, 8, (-9.5, 4, 3), M("hh_bark", "#3a2e2a", 0.9), root, segs=6)
    for k, (a, L) in enumerate(((40, 3.5), (-35, 3.0), (70, 2.4))):
        rod(f"HhBranch{k}", (-9.5, 6 + k, 3), (-9.5 + L * math.sin(math.radians(a)), 6 + k + L * 0.7, 3 + 0.4 * k), 0.18, M("hh_bark", "#3a2e2a", 0.9), root)


def ghost_body(root, scared=False):
    sheet = M("ghost", "#f4f6ff", 0.4, emit="#cfd8ff", es=0.6)
    eye = M("ghost_eye", "#15151c", 0.4)
    sphere("GhHead", 1.3, T(0, 3.0, 0), sheet, root, segs=14)
    bs.cone("GhBody", 1.3, 1.7, 2.4, (0, 1.6, 0), sheet, root, segs=14)
    for k in range(6):  # wavy hem
        a = 2 * math.pi * k / 6
        sphere(f"GhHem{k}", 0.45, T(math.sin(a) * 1.45, 0.45, math.cos(a) * 1.45), sheet, root, segs=8)
    for sx in (-1, 1):
        sphere(f"GhEye{sx}", 0.24 if scared else 0.2, T(sx * 0.45, 3.2, 1.15), eye, root, scale=(1, 1.5 if scared else 1.3, 0.4), segs=8)
        sphere(f"GhArm{sx}", 0.4, T(sx * 1.45, 2.4 if not scared else 3.1, 0.3), sheet, root, segs=8)
    if scared:
        sphere("GhMouth", 0.28, T(0, 2.55, 1.2), eye, root, scale=(0.9, 1.2, 0.4), segs=8)


def ghost(root):
    ghost_body(root, False)


def ghost_scared(root):
    ghost_body(root, True)


def water_tower(root):
    """Water tower: 4 legs, catwalk ring at y 14 (r 6.2, rail 1.2), tank y 14..21 (r 3.4), cone roof, ladder (+z side)."""
    steel, tank = M("wt_steel", "#6f7a8a", 0.5, 0.4), M("wt_tank", "#5aa0d8", 0.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"WtLeg{sx}{sz}", (0.5, 14, 0.5), (sx * 2.6, 7, sz * 2.6), steel, root, bevel=0.04)
    for y in (4.0, 8.5):
        for a in range(4):
            B(f"WtBrace{y}{a}", (5.4, 0.25, 0.25), (0, y, 0), steel, root, bevel=0.02, rot=(0, 0, 90 * a))
    C("WtWalk", 6.2, 0.3, (0, 14.0, 0), steel, root, segs=24)
    torus("WtRail", 6.2, 0.08, T(0, 15.2, 0), steel, root, segs=(32, 4))
    for k in range(12):
        a = 2 * math.pi * k / 12
        C(f"WtRailPost{k}", 0.07, 1.2, (math.sin(a) * 6.2, 14.6, math.cos(a) * 6.2), steel, root, segs=4)
    C("WtTank", 3.4, 7.0, (0, 17.65, 0), tank, root, segs=24)
    torus("WtBand", 3.45, 0.12, T(0, 19.5, 0), M("wt_white", "#f2f4f8", 0.4), root, segs=(32, 4))
    bs.cone("WtRoof", 3.7, 0.3, 2.4, (0, 22.35, 0), M("wt_roof", "#3a6aa8", 0.5), root, segs=24)
    for k in range(16):
        B(f"WtRung{k}", (1.0, 0.12, 0.12), (0, 0.6 + k * 0.85, 2.9), steel, root, bevel=0.0)


def props(only=None):
    items = {"bridge": bridge, "bridge_near": seg_maker(G, 7.0, 13.5), "bridge_mid": seg_maker(7.0, -7.0, 0.0),
             "bridge_far": seg_maker(-7.0, -G, -13.5), "rope_snap": rope_snap, "board_rotten": board_rotten, "bolt": bolt,
             "high_dive": high_dive, "coaster": coaster, "coaster_car": coaster_car, "hot_dog": hot_dog, "haunted": haunted,
             "ghost": ghost, "ghost_scared": ghost_scared, "water_tower": water_tower}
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
    sets = ("canyon",)
    if want("props"):
        props()
    elif [k for k in only if k not in sets]:
        props([k for k in only if k not in sets])
    if want("canyon"):
        canyon()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:24s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
