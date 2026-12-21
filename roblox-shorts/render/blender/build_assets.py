"""Build Blokko R6 characters, props and the fair set, export .glb to ../assets.

Run:  python blender/build_assets.py            (needs `pip install bpy`, Python 3.13)
  or: blender -b -P blender/build_assets.py

Every character is a hierarchy the Three.js side can pose:
  <id> -> Torso -> Head, LeftArm, RightArm, LeftLeg, RightLeg
Each part's origin sits on its joint (neck, shoulder, hip). The face is NOT modelled:
Three.js paints it on a decal (web/faces.js) so expressions can switch per frame.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sphere, torus  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

# ---------------------------------------------------------------- characters
CHARACTERS = {
    "kai": dict(skin="#e9b48f", outfit="hoodie", top="#d8352f", trim="#a92320", pants="#3d5f9e",
                shoes="#f2f2f2", hair=("spiky", "#4a2c1d"), scale=0.92),
    "gloom": dict(skin="#b07a55", outfit="suit", top="#80848c", trim="#5b5f67", pants="#6a6e76",
                  shoes="#22232a", hair=("slick", "#1c1c22"), scarf="#2a2d3a", scale=1.06),
    "extra_a": dict(skin="#8d5a3b", outfit="tee", top="#3aa6a0", trim="#2c807b", pants="#4a4a58",
                    shoes="#e8e8e8", hair=("cap", "#e2b33a"), scale=1.0),
    "extra_b": dict(skin="#f0c7a6", outfit="tee", top="#e98fb5", trim="#c9729a", pants="#5c4d8a",
                    shoes="#ffffff", hair=("long", "#c7792e"), scale=0.95),
    "extra_c": dict(skin="#c68b62", outfit="hoodie", top="#7c5cc4", trim="#5e43a0", pants="#2f3542",
                    shoes="#d0d0d0", hair=("spiky", "#16161a"), scale=1.0),
}


def character(cid, s):
    r6.reset()
    skin = mat("skin", s["skin"], 0.5)
    top = mat("top", s["top"], 0.75)
    trim = mat("trim", s["trim"], 0.75)
    pants = mat("pants", s["pants"], 0.8)
    shoes = mat("shoes", s["shoes"], 0.6)
    hairm = mat("hair", s["hair"][1], 0.45)

    root = empty(cid)
    torso = box("Torso", (2, 1, 2), (0, 0, 3), top, root)
    head = empty("Head", (0, 0, 4.0), torso)  # neck joint; posed by Three.js
    cyl("HeadMesh", 0.62, 1.22, (0, 0, 4.62), skin, head, bevel=0.24)

    for side, x in (("Left", 1.5), ("Right", -1.5)):
        arm = box(f"{side}Arm", (1, 1, 1.62), (x, 0, 3.19), top, torso, pivot=(x, 0, 3.5))
        box(f"{side}Hand", (0.98, 0.98, 0.42), (x, 0, 2.2), skin, arm)
        box(f"{side}Cuff", (1.04, 1.04, 0.16), (x, 0, 2.43), trim, arm, bevel=0.05)
        lx = x / 3
        leg = box(f"{side}Leg", (1, 1, 1.66), (lx, 0, 1.17), pants, torso, pivot=(lx, 0, 2))
        box(f"{side}Shoe", (1.04, 1.18, 0.38), (lx, -0.08, 0.19), shoes, leg, bevel=0.12)

    o = s["outfit"]
    if o == "hoodie":
        box("Hood", (1.7, 0.55, 0.7), (0, 0.62, 3.85), trim, torso, bevel=0.22)
        box("Pocket", (1.3, 0.08, 0.55), (0, -0.52, 2.5), trim, torso, bevel=0.05)
        box("Hem", (2.04, 1.04, 0.2), (0, 0, 2.1), trim, torso, bevel=0.06)
        white = mat("string", "#f4f1ea", 0.6)
        for x in (-0.28, 0.28):
            box("String", (0.08, 0.06, 0.55), (x, -0.53, 3.55), white, torso, bevel=0.02)
    elif o == "suit":
        shirt = mat("shirt", "#eceae4", 0.6)
        box("Shirt", (0.6, 0.06, 0.9), (0, -0.51, 3.5), shirt, torso, bevel=0.02)
        box("Tie", (0.18, 0.08, 0.75), (0, -0.54, 3.42), mat("tie", "#2a2d3a", 0.5), torso, bevel=0.03)
        for sx in (-1, 1):
            box("Lapel", (0.32, 0.08, 1.05), (sx * 0.38, -0.53, 3.45), trim, torso, bevel=0.03, rot=(0, sx * 22, 0))
        dark = mat("button", "#3a3c44", 0.4)
        for z in (2.75, 2.4):
            cyl("Button", 0.07, 0.06, (0, -0.53, z), dark, torso, axis="Y", segs=12, bevel=0.01)
        box("Hem", (2.04, 1.04, 0.16), (0, 0, 2.08), trim, torso, bevel=0.05)
    else:  # tee
        box("Collar", (0.9, 0.06, 0.12), (0, -0.51, 3.92), trim, torso, bevel=0.03)
    if s.get("scarf"):
        sc = mat("scarf", s["scarf"], 0.85)
        box("ScarfWrap", (1.55, 1.2, 0.42), (0, -0.02, 4.08), sc, torso, bevel=0.18)
        box("ScarfTail", (0.42, 0.14, 1.15), (0.5, -0.6, 3.35), sc, torso, bevel=0.06, rot=(0, -6, 0))
        box("ScarfTail2", (0.4, 0.12, 0.8), (0.12, -0.66, 3.55), sc, torso, bevel=0.05, rot=(0, 8, 0))

    hair(s["hair"][0], hairm, head)
    root.scale = (s["scale"],) * 3
    r6.export(os.path.join(OUT, f"{cid}.glb"))


def hair(style, m, head):
    z = 4.62
    if style == "spiky":
        box("HairCap", (1.4, 1.42, 0.55), (0, 0.04, z + 0.52), m, head, bevel=0.2)
        box("HairBack", (1.4, 0.5, 1.0), (0, 0.48, z + 0.12), m, head, bevel=0.14)
        box("Fringe", (1.3, 0.3, 0.36), (0.04, -0.52, z + 0.42), m, head, bevel=0.14, rot=(-10, 0, -5))
        for x in (-0.68, 0.68):
            box("Side", (0.16, 0.9, 0.62), (x, 0.08, z + 0.24), m, head, bevel=0.06)
        for i, (x, y, rx, ry) in enumerate([(-0.38, -0.25, -28, -14), (0.05, -0.32, -34, 4), (0.42, -0.2, -26, 18),
                                            (-0.2, 0.25, 22, -10), (0.3, 0.3, 24, 12)]):
            box(f"Spike{i}", (0.5, 0.46, 0.5), (x, y, z + 0.82), m, head, bevel=0.1, rot=(rx, ry, 0))
    elif style == "slick":
        box("HairCap", (1.36, 1.36, 0.36), (0, 0.06, z + 0.5), m, head, bevel=0.17)
        box("HairBack", (1.34, 0.45, 0.8), (0, 0.48, z + 0.18), m, head, bevel=0.18)
        box("HairSweep", (1.0, 0.7, 0.3), (0.2, -0.25, z + 0.66), m, head, bevel=0.14, rot=(-12, 10, -8))
        for x in (-0.66, 0.66):
            box("Side", (0.14, 0.7, 0.45), (x, 0.1, z + 0.22), m, head, bevel=0.06)
    elif style == "cap":
        cm = mat("cap", "#e2b33a", 0.6)
        box("Cap", (1.36, 1.36, 0.42), (0, 0.02, z + 0.5), cm, head, bevel=0.2)
        box("Brim", (1.1, 0.7, 0.1), (0, -0.82, z + 0.36), cm, head, bevel=0.05)
        box("HairBack", (1.3, 0.4, 0.5), (0, 0.48, z + 0.05), mat("hair2", "#1a1410", 0.5), head, bevel=0.15)
    elif style == "long":
        box("HairCap", (1.4, 1.4, 0.4), (0, 0.04, z + 0.5), m, head, bevel=0.18)
        box("HairBack", (1.42, 0.55, 1.7), (0, 0.42, z - 0.25), m, head, bevel=0.22)
        for x in (-0.66, 0.66):
            box("Side", (0.2, 0.75, 1.3), (x, 0.05, z - 0.05), m, head, bevel=0.08)
        box("Bangs", (1.2, 0.3, 0.32), (0, -0.52, z + 0.42), m, head, bevel=0.12, rot=(-15, 0, 0))


# ------------------------------------------------------------------- props
def foam_finger():
    r6.reset()
    red = mat("foam", "#e0262a", 0.85)
    root = empty("foam_finger")
    box("Mitt", (1.25, 0.7, 1.3), (0, 0, 0.95), red, root, bevel=0.3)
    box("Finger", (0.48, 0.5, 1.55), (0.25, 0, 2.3), red, root, bevel=0.22)
    box("Thumb", (0.4, 0.45, 0.75), (-0.72, 0, 1.25), red, root, bevel=0.18, rot=(0, 25, 0))
    box("Cuff", (1.05, 0.62, 0.4), (0, 0, 0.2), mat("foamcuff", "#f3e6d0", 0.8), root, bevel=0.12)
    r6.export(os.path.join(OUT, "foam_finger.glb"))


# --------------------------------------------------------------------- set
WHEEL_C = (1.0, 22.0, 13.8)  # Ferris wheel hub (Blender coords, behind the actors)
WHEEL_R = 10.5


def fair_set():
    r6.reset()
    root = empty("fair_corner")
    pal = ["#e94b3c", "#f6b83c", "#39b6a6", "#4f7fe0", "#a45fd8", "#f17fb0"]
    pm = [mat(f"pal{i}", c, 0.45) for i, c in enumerate(pal)]
    white = mat("paintwhite", "#f4efe6", 0.5)
    steel = mat("steel", "#ece6dc", 0.35, 0.3)
    bulb = mat("bulb", "#ffd89a", 0.3, emit="#ffc46b", emit_strength=10)
    wire = mat("wire", "#2b2622", 0.6)

    # -- Ferris wheel
    cx, cy, cz = WHEEL_C
    wheel = empty("FerrisWheel", WHEEL_C, root)
    for k, dy in enumerate((-1.1, 1.1)):
        torus(f"Rim{k}", WHEEL_R, 0.28, (cx, cy + dy, cz), pm[3], wheel, rot=(90, 0, 0), segs=(96, 10))
        torus(f"RimIn{k}", WHEEL_R * 0.62, 0.18, (cx, cy + dy, cz), pm[1], wheel, rot=(90, 0, 0), segs=(72, 8))
        for i in range(16):
            a = 2 * math.pi * i / 16
            mx, mz = math.cos(a) * WHEEL_R / 2, math.sin(a) * WHEEL_R / 2
            box(f"Spoke{k}_{i}", (WHEEL_R, 0.22, 0.22), (cx + mx, cy + dy, cz + mz), pm[i % 2 * 2],
                wheel, bevel=0.06, rot=(0, -math.degrees(a), 0))
        for i in range(64):  # rim lights
            a = 2 * math.pi * i / 64
            sphere(f"RimBulb{k}_{i}", 0.2, (cx + math.cos(a) * (WHEEL_R + 0.35), cy + dy - 0.3 * (1 if dy < 0 else -1),
                                             cz + math.sin(a) * (WHEEL_R + 0.35)), bulb, wheel, segs=8)
    cyl("Hub", 1.3, 3.2, (cx, cy, cz), pm[1], wheel, axis="Y", bevel=0.25)
    cyl("HubCap", 0.8, 3.6, (cx, cy, cz), pm[0], wheel, axis="Y", bevel=0.2)
    for i in range(12):  # gondolas
        a = 2 * math.pi * i / 12 + 0.13
        gx, gz = cx + math.cos(a) * WHEEL_R, cz + math.sin(a) * WHEEL_R - 1.9
        c = pm[i % len(pm)]
        g = empty(f"Gondola{i}", (gx, cy, gz), wheel)
        box("Cab", (2.8, 2.4, 1.6), (gx, cy, gz - 0.2), c, g, bevel=0.3)
        box("Roof", (3.2, 2.8, 0.45), (gx, cy, gz + 1.25), white, g, bevel=0.2)
        for sx in (-1, 1):
            box("Post", (0.18, 0.18, 0.9), (gx + sx * 1.2, cy, gz + 0.6), steel, g, bevel=0.05)
    # A-frame legs
    for dy in (-2.4, 2.4):
        for sx in (-1, 1):
            foot = (cx + sx * 7.5, cy + dy, 0)
            mid = ((foot[0] + cx) / 2, cy + dy, cz / 2)
            length = math.dist((foot[0], foot[2]), (cx, cz))
            ang = math.degrees(math.atan2(cx - foot[0], cz))
            box("Leg", (0.9, 0.9, length), mid, pm[4], wheel, bevel=0.2, rot=(0, ang, 0))
        box("Brace", (15.5, 0.5, 0.5), (cx, cy + dy, 5.5), pm[1], wheel, bevel=0.12)
    # boarding platform
    box("Platform", (12, 9, 1.4), (cx, cy - 1, 0.7), pm[4], root, bevel=0.25)
    box("PlatformTop", (12.3, 9.3, 0.25), (cx, cy - 1, 1.45), white, root, bevel=0.1)
    for i in range(3):
        box(f"Step{i}", (4, 1.2, 0.47 * (i + 1)), (cx, cy - 6.0 - 1.2 * (2 - i) + 0.6, 0.235 * (i + 1)), pm[1], root, bevel=0.1)
    for sx in (-1, 1):  # railing with bulbs
        for i in range(6):
            x = cx + sx * 6
            y = cy - 5 + i * 1.6
            cyl("Rail", 0.1, 1.6, (x, y, 2.3), white, root, segs=10, bevel=0.03)
            sphere("RailBulb", 0.18, (x, y, 3.2), bulb, root, segs=8)

    # -- cotton candy stand (left, mid-ground)
    stand = empty("CottonCandyStand", (-6.0, 8, 0), root)
    sx, sy = -6.0, 8
    pink = mat("candypink", "#f59cc3", 0.6)
    blue = mat("candyblue", "#8fd3f4", 0.6)
    box("Counter", (5.5, 2.6, 2.8), (sx, sy, 1.4), white, stand, bevel=0.2)
    for i in range(5):
        box(f"CounterStripe{i}", (0.6, 2.64, 2.4), (sx - 2.2 + i * 1.1, sy, 1.4), pink, stand, bevel=0.06)
    box("CounterTop", (5.9, 3.0, 0.3), (sx, sy, 2.95), pm[1], stand, bevel=0.1)
    for px in (-2.6, 2.6):
        for py in (-1.2, 1.2):
            cyl("Pole", 0.13, 3.2, (sx + px, sy + py, 4.6), white, stand, segs=12, bevel=0.03)
    for i in range(8):  # striped awning, tilted
        box(f"Awning{i}", (0.78, 3.8, 0.25), (sx - 2.75 + i * 0.78 + 0.39, sy - 0.2, 6.35), pink if i % 2 else white,
            stand, bevel=0.06, rot=(-12, 0, 0))
    for i in range(8):
        box(f"Scallop{i}", (0.7, 0.2, 0.5), (sx - 2.75 + i * 0.78 + 0.39, sy - 2.15, 5.85), white if i % 2 else pink,
            stand, bevel=0.08)
    cone = mat("cone", "#f3ead8", 0.7)
    for i, (dx, c) in enumerate([(-1.8, pink), (-0.6, blue), (0.6, pink), (1.8, blue)]):
        cyl(f"Stick{i}", 0.12, 0.9, (sx + dx, sy - 0.6, 3.5), cone, stand, segs=10, radius2=0.04, bevel=0.0)
        sphere(f"Candy{i}", 0.6, (sx + dx, sy - 0.6, 4.3), c, stand, scale=(1, 1, 1.15), segs=18)
    cyl("Machine", 1.0, 0.8, (sx + 2.3, sy + 0.4, 3.5), mat("steel2", "#c9ced6", 0.3, 0.7), stand, bevel=0.1)
    sphere("CandyCloud", 1.0, (sx + 2.3, sy + 0.4, 4.1), pink, stand, scale=(1, 1, 0.6), segs=18)

    # -- string-light poles + catenary bulbs
    poles = [(-13, 3), (-4, 15), (9, 4), (14, 15), (-2, -3), (6, -4)]
    for i, (x, y) in enumerate(poles):
        cyl(f"LightPole{i}", 0.22, 9, (x, y, 4.5), mat("pole", "#3b3a44", 0.5), root, segs=12, bevel=0.05)
        sphere(f"PoleTop{i}", 0.35, (x, y, 9.1), pm[1], root, segs=10)
    spans = [(0, 1), (1, 3), (2, 3), (0, 4), (4, 5), (5, 2), (4, 1), (5, 3)]
    for si, (a, b) in enumerate(spans):
        (x0, y0), (x1, y1) = poles[a], poles[b]
        n = int(math.dist((x0, y0), (x1, y1)) / 1.1)
        prev = None
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            z = 8.8 - 1.6 * 4 * t * (1 - t)
            if prev:
                mx, my, mz = [(p + q) / 2 for p, q in zip(prev, (x, y, z))]
                seg = math.dist(prev, (x, y, z))
                dx, dy, dz = x - prev[0], y - prev[1], z - prev[2]
                yaw = math.degrees(math.atan2(dy, dx))
                pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
                box("Wire", (seg, 0.05, 0.05), (mx, my, mz), wire, root, bevel=0, rot=(0, -pitch, yaw))
            if 0 < k < n:
                sphere(f"Bulb{si}_{k}", 0.17, (x, y, z - 0.25), bulb, root, segs=8)
            prev = (x, y, z)

    # -- background dressing: tents, trees, balloons, fence
    for i, (x, y, c) in enumerate([(-20, 28, 0), (17, 26, 2), (-26, 14, 4), (24, 12, 5)]):
        tent(f"Tent{i}", x, y, pm[c], white, root)
    leaf = mat("leaf", "#5fae4b", 0.7)
    leaf2 = mat("leaf2", "#4a9440", 0.7)
    trunk = mat("trunk", "#7a5234", 0.8)
    for i, (x, y, h) in enumerate([(-30, 40, 7), (-14, 44, 8), (20, 42, 7.5), (32, 36, 6.5), (-36, 26, 6), (36, 24, 7)]):
        box("Trunk", (1.2, 1.2, h * 0.5), (x, y, h * 0.25), trunk, root, bevel=0.15)
        box("Crown", (h * 0.8, h * 0.8, h * 0.6), (x, y, h * 0.75), leaf if i % 2 else leaf2, root, bevel=0.6)
        box("Crown2", (h * 0.55, h * 0.55, h * 0.4), (x + 0.3, y - 0.2, h * 1.15), leaf2 if i % 2 else leaf, root, bevel=0.5)
    for i in range(7):  # balloon bunch at the stand
        a = i * 2.4
        c = pm[i % len(pm)]
        bx, by, bz = -9.2 + math.cos(a) * 0.7, 8 + math.sin(a) * 0.5, 8.0 + (i % 3) * 0.6
        sphere(f"Balloon{i}", 0.55, (bx, by, bz), c, root, scale=(1, 1, 1.2), segs=16)
        box(f"BalloonString{i}", (0.03, 0.03, bz - 3.0), (-8.7 + (bx + 8.7) * 0.5, 8 + (by - 8) * 0.5, (bz + 3.0) / 2),
            wire, root, bevel=0)
    for i in range(14):  # fence behind
        x = -28 + i * 4.3
        box("FencePost", (0.4, 0.4, 2.2), (x, 34, 1.1), white, root, bevel=0.08)
    box("FenceRail", (60, 0.25, 0.3), (2, 34, 1.7), white, root, bevel=0.06)
    box("FenceRail2", (60, 0.25, 0.3), (2, 34, 0.8), white, root, bevel=0.06)

    r6.export(os.path.join(OUT, "fair_corner.glb"))


def tent(name, x, y, color, white, root):
    t = empty(name, (x, y, 0), root)
    box("Base", (6, 5, 3.2), (x, y, 1.6), white, t, bevel=0.15)
    for i in range(6):
        box(f"Stripe{i}", (0.5, 5.04, 3.0), (x - 2.5 + i, y, 1.6), color, t, bevel=0.04)
    cyl("Roof", 4.3, 3.2, (x, y, 4.8), color, t, segs=8, radius2=0.2, bevel=0.1)
    sphere("Top", 0.35, (x, y, 6.5), white, t, segs=10)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for cid, spec in CHARACTERS.items():
        if not only or cid in only:
            character(cid, spec)
    if not only or "foam_finger" in only:
        foam_finger()
    if not only or "fair_corner" in only:
        fair_set()
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
