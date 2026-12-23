"""Story props + episode cast for "In This Town, If You Shiver, the Frost Man Hears You" (Roblox style, original, no text,
no logos, kid-safe: the Frost Man is a gentle giant made of snow, never scary-gory).

    bpyenv/bin/python blender/build_frost.py                  # everything (props + cast)
    bpyenv/bin/python blender/build_frost.py -- frost_man igloo  # only some
    bpyenv/bin/python blender/build_frost.py -- cast             # only the cast

Built by REUSE (owner, Dec 22): the places are existing sets, re-dressed with these props in the shots:
house/street (the snowy hill street, church at the bottom, Kai's house at the top), sbx/square (town square = the
heater + school yard), ggd/room (Kai's bedroom: the hook window), sbx/porch (Theo's mom at the door).

Props (assets/frost/<prop>.glb), Three coords via T(x, y, z), facing +z, origin on the ground under their middle unless
noted:
- frost_man: the Frost Man, ~46 tall (taller than the church steeple), a blocky R6-proportioned snow giant: packed-snow
  body with blue-shaded lumps, an ice crown and an icicle beard, two big "frozen lake" eyes (glowing ice-blue irises).
- frost_head: his head alone (origin = head centre, ~12 wide), for the hook frame and the close-ups.
- frost_rim: frost crystals round a window opening (5 x 5.6, NO pane, so the face behind it shows), origin = middle.
- heater / heater_off: the town's big heater (a red boiler tower with a glowing orange grille / the grille dead).
- igloo: Grandpa's snow-block igloo (r 4.6, entrance tunnel toward +z).
- ice_dome: a glowing ice dome (r 5.2): rings of ice blocks with thickness, so the inside reads from inside too.
- bus_stop: a shelter (posts, roof, back panel, bench) + a blank round sign on a pole; snow on the roof.
- flashlight (worn on the hand: on RightArm, offset [0, -2.0, 0.3]) and beam (glowing rays, same mount).
- letter (an envelope, no writing; on Head at the mouth), baby_bag (a baby in a puffy sleeping bag),
  pickles (Pickles the dog in two puffers), dog_puffer (a dog in one puffer), snowball (a big rolled snowball),
  brow_frost (frost crystals for Grandpa's eyebrows; on Head), footprint (a giant footprint pressed in the snow),
  shadow (the Frost Man's shadow: a flat dark shape on the snow, ~40 long toward +z).
Cast (assets/frost/<id>.glb, built with cast/castlib_v2.py; wear + faces in assets/frost/cast.json):
  kai_puffer (Kai in his big black puffer with orange stripes), kai_tee (Kai with the puffer off), theo_beach (Theo
  in a thin beach jacket), theo_wrapped (Theo in Kai's puffer over the beach jacket), grandpa_frost (Grandpa, no
  jacket: rolled-up flannel shirt, white hair + moustache), theo_mom_puffer (Theo's mom in a puffer),
  mailman (a mailman in four stacked jackets, arms forced out), parka_kid (the fan-art cameo: an orange parka with the
  hood pulled shut so only the eyes show, doing side quests in the background).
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
import r6  # noqa: E402
from r6 import box, empty, mat, sphere, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (T, B, C)


def sphere(name, radius, center, material, parent=None, scale=(1, 1, 1), segs=16):
    """r6.sphere with the scale given in Three axes (x, y up, z depth), like every size in this file."""
    return r6.sphere(name, radius, center, material, parent, (scale[0], scale[2], scale[1]), segs)
import build_sbx as bs  # noqa: E402  (cone)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "frost")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("fr_" + name, col, rough, metal, emit, es)


SNOW = lambda: M("snow", "#f4f8ff", 0.85, emit="#cfe4ff", es=0.04)  # noqa: E731
SNOW2 = lambda: M("snow2", "#d6e4f6", 0.85)  # noqa: E731
ICE = lambda: M("ice", "#bfe9ff", 0.25, emit="#6fcfff", es=0.35)  # noqa: E731
ICE_GLOW = lambda: M("ice_glow", "#bfeeff", 0.2, emit="#5fd0ff", es=0.7)  # noqa: E731
LAKE = lambda: M("lake", "#2fa8ff", 0.15, emit="#1f9cff", es=1.1)  # noqa: E731
NAVY = lambda: M("navy", "#16203a", 0.4)  # noqa: E731


def rbox(name, size, pos, m, root, a=0.0, th=0.0, bevel=0.08):
    """A block (w, h, t: tangent, meridian, radial) at Three pos, turned to face outward at elevation a, azimuth th (deg)."""
    w, h, t = size
    return box(name, (w, t, h), T(*pos), m, root, bevel=bevel, rot=(-a, 0, th))


# ------------------------------------------------------------------ the Frost Man
def frost_head_geo(root, c=(0.0, 0.0, 0.0)):
    """Head centred at Three point c: 12 x 11 x 10 snow block, ice crown, brows, frozen-lake eyes, ice nose, beard."""
    x0, y0, z0 = c
    snow, snow2, ice = SNOW(), SNOW2(), ICE()
    B("FHead", (12, 11, 10), (x0, y0, z0), snow, root, bevel=1.8)
    rnd = random.Random(4)
    for k in range(9):   # packed-snow lumps on the cheeks / crown so it reads as snow, not plastic
        ax = rnd.choice((-1, 1)) * rnd.uniform(4.6, 5.9)
        sphere(f"FHLump{k}", rnd.uniform(0.9, 1.6), T(x0 + ax, y0 + rnd.uniform(-4.0, 4.5), z0 + rnd.uniform(-3.5, 3.0)), snow2, root, scale=(0.7, 1, 1), segs=10)
    for k in range(7):   # ice crown: spikes standing up on top
        x = -4.8 + k * 1.6
        h = 2.6 + (3.4 if k == 3 else 2.0 if k in (2, 4) else 0.9 * (k % 2))
        bs.cone(f"FHCrown{k}", 0.75, 0.04, h, (x0 + x, y0 + 5.3 + h / 2, z0 - 1.0 + 0.4 * (k % 2)), ice, root, segs=6)
    for sx in (-1, 1):
        # brows: icy ridges (a gentle, slightly sad tilt)
        B(f"FHBrow{sx}", (3.6, 0.7, 0.9), (x0 + sx * 2.7, y0 + 2.75, z0 + 5.1), ice, root, bevel=0.3, rot=(0, sx * 8, 0))
        # eyes: a white-blue ring, a frozen-lake iris (glows), a navy pupil, a catch-light
        sphere(f"FHEyeW{sx}", 1.75, T(x0 + sx * 2.7, y0 + 0.6, z0 + 4.95), M("eyewhite", "#eef8ff", 0.3), root, scale=(1, 1.15, 0.28), segs=48)
        sphere(f"FHEyeI{sx}", 1.3, T(x0 + sx * 2.7, y0 + 0.5, z0 + 5.32), LAKE(), root, scale=(1, 1.12, 0.22), segs=48)
        sphere(f"FHEyeR{sx}", 0.85, T(x0 + sx * 2.7, y0 + 0.45, z0 + 5.48), M("lake_deep", "#1a5ac8", 0.15, emit="#1450c0", es=0.8), root, scale=(1, 1.1, 0.2), segs=48)
        sphere(f"FHEyeP{sx}", 0.42, T(x0 + sx * 2.7, y0 + 0.4, z0 + 5.6), NAVY(), root, scale=(1, 1.1, 0.2), segs=32)
        sphere(f"FHEyeH{sx}", 0.22, T(x0 + sx * 2.7 + 0.42, y0 + 0.95, z0 + 5.68), M("catch", "#ffffff", 0.2, emit="#ffffff", es=1.5), root, scale=(1, 1, 0.3), segs=32)
    nose = bs.cone("FHNose", 0.75, 0.1, 2.4, (0, 0, 0), ice, root, segs=8)
    nose.rotation_euler = (math.radians(90), 0, 0)       # pointing out of the face (+z three = -y blender)
    nose.location = T(x0, y0 - 1.3, z0 + 6.1)
    for k in range(5):   # a small calm mouth of ice pebbles
        a = math.radians(-36 + k * 18)
        sphere(f"FHMouth{k}", 0.28, T(x0 + math.sin(a) * 1.9, y0 - 3.2 - math.cos(a) * 0.35 + 0.35, z0 + 5.05), M("pebble", "#5a7ab0", 0.4), root, segs=8)
    for k in range(9):   # icicle beard under the chin
        x = -4.2 + k * 1.05
        h = 2.0 + 1.6 * math.cos((k - 4) / 4 * 1.3)
        bs.cone(f"FHBeard{k}", 0.5, 0.03, h, (0, 0, 0), ice, root, segs=6).location = T(x0 + x, y0 - 5.4 - h / 2, z0 + 3.6 - 0.25 * abs(k - 4))
        bpy.context.view_layer.update()
    for k in range(9):   # flip the beard cones to point down
        o = bpy.data.objects[f"FHBeard{k}"]
        o.rotation_euler = (math.radians(180), 0, 0)


def frost_man(root):
    snow, snow2, ice = SNOW(), SNOW2(), ICE()
    rnd = random.Random(9)
    for sx in (-1, 1):
        B(f"FLeg{sx}", (6.2, 14.5, 6.4), (sx * 3.5, 7.25, 0), snow, root, bevel=1.2)
        B(f"FBoot{sx}", (7.0, 2.6, 8.0), (sx * 3.5, 1.3, 0.6), snow2, root, bevel=1.0)
    B("FTorso", (16.5, 16.5, 9.5), (0, 22.2, 0), snow, root, bevel=2.0)
    B("FBelt", (16.8, 1.6, 9.8), (0, 15.4, 0), snow2, root, bevel=0.6)
    for k in range(10):
        sphere(f"FTLump{k}", rnd.uniform(1.2, 2.2), T(rnd.uniform(-7.5, 7.5), rnd.uniform(15.5, 29.5), rnd.choice((-1, 1)) * 4.6), snow2, root, scale=(1, 1, 0.45), segs=10)
    for k in range(4):   # snowball "buttons" down the front
        sphere(f"FButton{k}", 0.9, T(0, 27.0 - k * 3.2, 4.95), M("pebble", "#5a7ab0", 0.4), root, scale=(1, 1, 0.5), segs=10)
    for sx in (-1, 1):
        sh = empty(f"FShoulder{sx}", T(sx * 10.9, 29.0, 0), root)
        B(f"FArm{sx}", (5.6, 17.0, 5.8), (sx * 11.1, 20.8, 0), snow, root, bevel=1.1)
        B(f"FMitt{sx}", (6.4, 4.4, 6.6), (sx * 11.2, 11.0, 0.2), snow2, root, bevel=1.2)
        for k in range(4):   # ice spikes on the shoulders
            bs.cone(f"FShSpike{sx}{k}", 0.7, 0.04, 2.6 + (k % 2) * 1.4, (sx * (9.0 + k * 1.3), 31.2 + (k % 2) * 0.7, -1.0 + (k % 3) * 0.8), ice, root, segs=6)
        del sh
    frost_head_geo(root, (0.0, 36.6, 0.2))
    # a few loose snow chunks at his feet + a faint frost ring on the ground
    for k in range(8):
        a = k * 0.8
        sphere(f"FFoot{k}", rnd.uniform(0.7, 1.3), T(math.sin(a) * 8.0, 0.2, math.cos(a) * 6.0 + 1.0), snow, root, scale=(1, 0.5, 1), segs=8)


def frost_head(root):
    frost_head_geo(root, (0.0, 0.0, 0.0))


def frost_rim(root):
    """Frost shards growing in from the edges of a 5 x 5.6 window opening (no pane), facing +z, origin = middle.
    Short and pointed, hugging the frame, so whatever is behind the window stays readable."""
    ice, ice2 = M("rim", "#a9d4f2", 0.3), M("rim2", "#6fb4e6", 0.25)
    rnd = random.Random(12)
    n = 64
    for i in range(n):
        side = i % 4
        k = (i // 4 + rnd.uniform(0.1, 0.9)) / (n / 4) * 2 - 1       # -1..1 along the edge
        edge = 0.55 + 0.9 * abs(k) ** 2                               # longer in the corners
        L = edge * rnd.uniform(0.6, 1.1)
        if side < 2:
            sx = -1 if side == 0 else 1
            x, y, ang = sx * 2.62, k * 2.8, (0 if sx < 0 else 180)
        else:
            sy = -1 if side == 2 else 1
            x, y, ang = k * 2.5, sy * 2.92, (90 if sy < 0 else -90)
        ang += rnd.uniform(-24, 24)
        r = math.radians(ang)
        c = bs.cone(f"Rim{i}", rnd.uniform(0.13, 0.24), 0.01, L, (0, 0, 0), ice if i % 3 else ice2, root, segs=6)
        c.rotation_euler = (0, math.radians(90 - ang), 0)
        c.location = T(x + math.cos(r) * L / 2, y + math.sin(r) * L / 2, rnd.uniform(-0.05, 0.05))


# ------------------------------------------------------------------ the town heater
def heater_geo(root, on=True):
    red, red_d = M("boiler", "#c8402e", 0.45, 0.35), M("boiler_d", "#8a2a1e", 0.5, 0.3)
    iron = M("iron", "#2f3640", 0.5, 0.5)
    brass = M("brass", "#d0a044", 0.35, 0.8)
    C("HBase", 4.6, 1.2, (0, 0.6, 0), M("stone", "#8a8f99", 0.9), root, segs=24)
    C("HTank", 3.6, 9.0, (0, 5.7, 0), red, root, segs=24)
    for y in (2.2, 5.7, 9.2):
        C(f"HBand{y}", 3.75, 0.4, (0, y, 0), iron, root, segs=24)
    C("HDome", 3.6, 1.6, (0, 11.0, 0), red_d, root, segs=24, r2=1.4)
    C("HStack", 0.9, 7.0, (1.2, 14.5, -0.6), iron, root, segs=14)
    C("HStackCap", 1.3, 0.5, (1.2, 18.1, -0.6), iron, root, segs=14)
    # the grille on the front: five bars, glowing orange when on
    gl = M("grille_on", "#ffb24a", 0.3, emit="#ff7a1a", es=4.0) if on else M("grille_off", "#3a3f48", 0.6)
    B("HGrilleFrame", (4.2, 4.6, 0.4), (0, 5.4, 3.45), iron, root, bevel=0.1)
    for k in range(5):
        B(f"HGrille{k}", (3.5, 0.42, 0.3), (0, 3.6 + k * 0.9, 3.7), gl, root, bevel=0.06)
    for sx in (-1, 1):   # gauges (no numbers) + pipes into the ground
        C(f"HGauge{sx}", 0.6, 0.25, (0, 0, 0), brass, root, segs=16).location = T(sx * 1.6, 8.6, 3.55)
        bpy.data.objects[f"HGauge{sx}"].rotation_euler = (math.radians(90), 0, 0)
        B(f"HNeedle{sx}", (0.08, 0.5, 0.05), (sx * 1.6, 8.75, 3.72), M("needle", "#1b1c22", 0.5), root, bevel=0.0, rot=(0, (35 if on else -60) * sx, 0))
        B(f"HPipe{sx}", (0.8, 0.8, 5.0), (sx * 3.6, 1.2, -2.0), iron, root, bevel=0.15)
    B("HSnowCap", (5.0, 0.5, 5.0), (0, 11.95, 0), SNOW(), root, bevel=0.2) if not on else None
    if on:
        sphere("HGlow", 0.8, T(0, 5.4, 3.95), M("grille_core", "#ffe0a0", 0.3, emit="#ff9a30", es=5.0), root, scale=(2.0, 2.4, 0.2), segs=10)


def heater(root):
    heater_geo(root, True)


def heater_off(root):
    heater_geo(root, False)


# ------------------------------------------------------------------ igloo + ice dome
def dome_rings(root, nm, R, m, m2, door=True, thick=0.7, rings=6, bh=None):
    """Rings of blocks on a hemisphere of radius R (blocks have thickness, so they read from inside too)."""
    bh = bh or (math.pi / 2 * R) / rings
    for i in range(rings):
        a = (i + 0.5) / rings * 86.0
        rr = R * math.cos(math.radians(a))
        n = max(4, int(2 * math.pi * rr / (bh * 1.15)))
        for j in range(n):
            th = (j + 0.5 * (i % 2)) / n * 360.0
            if door and i < 2 and abs(((th + 180) % 360) - 180) < 24:
                continue   # the doorway (toward +z)
            p = (math.sin(math.radians(th)) * rr, R * math.sin(math.radians(a)), math.cos(math.radians(th)) * rr)
            w = 2 * math.pi * rr / n * 0.94
            rbox(f"{nm}{i}_{j}", (w, bh * 0.92, thick), p, m if (i + j) % 3 else m2, root, a=a, th=th, bevel=0.12)
    sphere(f"{nm}Cap", R * 0.2, T(0, R - 0.1, 0), m, root, scale=(1, 0.45, 1), segs=12)


def igloo(root):
    snow, snow2 = SNOW(), M("snowblock", "#e4eefa", 0.8)
    dome_rings(root, "Ig", 4.6, snow, snow2, door=True, thick=0.7, rings=6)
    # entrance tunnel toward +z
    for sx in (-1, 1):
        B(f"IgTun{sx}", (0.7, 2.8, 2.6), (sx * 1.35, 1.4, 4.8), snow2, root, bevel=0.12)
    B("IgTunTop", (3.4, 0.7, 2.6), (0, 3.0, 4.8), snow, root, bevel=0.12)
    B("IgDark", (2.0, 2.6, 0.1), (0, 1.3, 3.7), M("igdark", "#2a3450", 0.9), root, bevel=0.0)
    sphere("IgLamp", 0.35, T(1.9, 0.35, 6.4), M("lantern", "#ffe0a0", 0.3, emit="#ffb040", es=3.0), root, segs=8)


def ice_dome(root):
    """Deep-blue ice blocks over a glowing inner shell (the seams glow): faces inside keep their colours."""
    ice = M("dome", "#2e78b4", 0.3)
    ice2 = M("dome2", "#4a96cc", 0.3)
    seam = M("domeseam", "#7fdcff", 0.4, emit="#4fc8ff", es=0.45)
    dome_rings(root, "Dm", 5.2, ice, ice2, door=False, thick=0.45, rings=6)
    sphere("DmShell", 5.2, T(0, 0, 0), seam, root, segs=40)
    torus("DmRing", 5.2, 0.35, T(0, 0.15, 0), ice2, root, rot=(0, 0, 0), segs=(40, 8))


# ------------------------------------------------------------------ bus stop
def bus_stop(root):
    post, roof = M("bs_post", "#3a4a6a", 0.5, 0.4), M("bs_roof", "#2f6f8f", 0.5)
    panel = M("bs_panel", "#9fc8e0", 0.15, emit="#4a7a9a", es=0.25)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"BsPost{sx}{sz}", (0.3, 7.0, 0.3), (sx * 4.2, 3.5, sz * 1.3), post, root, bevel=0.05)
    B("BsRoof", (9.4, 0.4, 3.6), (0, 7.1, 0), roof, root, bevel=0.1)
    B("BsRoofSnow", (9.6, 0.5, 3.8), (0, 7.5, 0), SNOW(), root, bevel=0.2)
    B("BsBack", (8.4, 5.0, 0.12), (0, 3.6, -1.3), panel, root, bevel=0.0)
    B("BsSide", (0.12, 5.0, 2.4), (4.2, 3.6, 0), panel, root, bevel=0.0)
    B("BsBench", (6.0, 0.3, 1.1), (0, 1.75, -0.6), M("bs_wood", "#8a5a32", 0.7), root, bevel=0.06)
    for sx in (-1, 1):
        B(f"BsBenchLeg{sx}", (0.25, 1.6, 0.9), (sx * 2.6, 0.8, -0.6), post, root, bevel=0.04)
    C("BsPole", 0.15, 9.0, (-5.4, 4.5, 1.4), post, root, segs=10)
    disc = C("BsSign", 1.0, 0.15, (0, 0, 0), M("bs_sign", "#e8eef4", 0.4), root, segs=24)
    disc.rotation_euler = (math.radians(90), 0, 0)
    disc.location = T(-5.4, 8.6, 1.5)
    ring = C("BsSignRim", 1.1, 0.12, (0, 0, 0), M("bs_signrim", "#2f6f8f", 0.4), root, segs=24)
    ring.rotation_euler = (math.radians(90), 0, 0)
    ring.location = T(-5.4, 8.6, 1.42)
    # a little bus silhouette icon (shapes only, no text)
    B("BsIcon", (1.0, 0.6, 0.05), (-5.4, 8.65, 1.6), M("bs_icon", "#2f6f8f", 0.4), root, bevel=0.0)
    for sx in (-1, 1):
        sphere(f"BsSnowBank{sx}", 1.4, T(sx * 5.2, 0.0, 1.6), SNOW(), root, scale=(1.4, 0.45, 1), segs=10)


# ------------------------------------------------------------------ hand props
def flashlight(root):
    body = M("fl_body", "#ffb020", 0.45)
    C("FlBody", 0.22, 1.2, (0, 0, 0), body, root, segs=12).rotation_euler = (math.radians(90), 0, 0)
    C("FlHead", 0.36, 0.45, (0, 0, 0), M("fl_head", "#2f3640", 0.4, 0.5), root, segs=14).rotation_euler = (math.radians(90), 0, 0)
    bpy.data.objects["FlHead"].location = T(0, 0, 0.75)
    C("FlLens", 0.3, 0.06, (0, 0, 0), M("fl_lens", "#fff8d8", 0.2, emit="#fff2c0", es=6.0), root, segs=14).rotation_euler = (math.radians(90), 0, 0)
    bpy.data.objects["FlLens"].location = T(0, 0, 1.0)


def beam(root):
    """Flashlight beam: a fan of glowing rays from the lens (origin) out along +z, ~11 long, ~4.5 across at the end."""
    rnd = random.Random(3)
    for k in range(14):
        a = k / 14 * 2 * math.pi
        rr = rnd.uniform(0.5, 1.0)
        L = rnd.uniform(9.0, 12.0)
        ex, ey = math.cos(a) * 2.2 * rr, math.sin(a) * 1.8 * rr
        yaw = math.degrees(math.atan2(ex, L))
        pit = math.degrees(math.atan2(ey, L))
        m = M(f"ray{k % 3}", "#fff6d0", 0.3, emit=("#fff0b0", "#ffe9a0", "#fffbe0")[k % 3], es=(0.9, 1.3, 0.7)[k % 3])
        b = box(f"Ray{k}", (0.07, L, 0.07), T(0, 0, L / 2), m, root, bevel=0.0)
        b.location = T(0, 0, 0)
        # rebuild the ray as pivoting at the lens: offset the mesh along its length
        for v in b.data.vertices:
            v.co.y -= L / 2
        b.rotation_euler = (math.radians(pit), 0, math.radians(-yaw))
    C("BeamCore", 0.25, 6.0, (0, 0, 0), M("beamcore", "#fffbe8", 0.3, emit="#fff6c8", es=1.6), root, segs=10, r2=1.1).rotation_euler = (math.radians(90), 0, 0)
    bpy.data.objects["BeamCore"].location = T(0, 0, 3.0)


def letter(root):
    B("Env", (1.3, 0.85, 0.06), (0, 0, 0), M("env", "#f6f2e6", 0.7), root, bevel=0.02)
    for sx in (-1, 1):
        B(f"EnvFlap{sx}", (0.78, 0.05, 0.02), (sx * 0.3, 0.16, 0.04), M("env_line", "#d8d0bc", 0.7), root, bevel=0.0, rot=(0, sx * 30, 0))
    B("EnvStamp", (0.22, 0.26, 0.02), (0.45, 0.22, 0.04), M("stamp", "#d23a2e", 0.6), root, bevel=0.0)


def baby_bag(root):
    """A baby in a puffy sleeping bag, standing up like a caterpillar: ~3.2 tall, face window toward +z."""
    bag, bag2 = M("bb_bag", "#7ac8ff", 0.5), M("bb_bag2", "#5aa8e8", 0.5)
    for k in range(5):
        sphere(f"BbPuff{k}", 1.05 - 0.04 * k, T(0, 0.55 + k * 0.52, 0), bag if k % 2 else bag2, root, scale=(1, 0.55, 0.9), segs=14)
    sphere("BbHood", 0.95, T(0, 3.05, -0.05), bag, root, segs=14)
    sphere("BbFace", 0.6, T(0, 3.0, 0.45), M("bb_skin", "#f0c4a0", 0.5), root, scale=(1, 1, 0.6), segs=14)
    for sx in (-1, 1):
        sphere(f"BbEye{sx}", 0.08, T(sx * 0.2, 3.08, 0.8), NAVY(), root, segs=8)
        sphere(f"BbCheek{sx}", 0.1, T(sx * 0.34, 2.9, 0.76), M("bb_cheek", "#f29a9a", 0.6), root, scale=(1, 0.7, 0.4), segs=8)
    sphere("BbPom", 0.24, T(0, 4.0, -0.1), M("bb_pom", "#ffffff", 0.9), root, segs=8)


def dog_geo(root, layers):
    """A blocky Roblox dog (~2.6 long, ~2.2 tall), facing +z, wearing puffers: layers = [(colour, grow)]."""
    fur, fur2 = M("dog_fur", "#c88a4a", 0.8), M("dog_fur2", "#f2e2c8", 0.8)
    B("DogBody", (1.3, 1.1, 2.2), (0, 1.25, 0), fur, root, bevel=0.2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"DogLeg{sx}{sz}", (0.38, 0.8, 0.38), (sx * 0.42, 0.4, sz * 0.75), fur, root, bevel=0.08)
            B(f"DogPaw{sx}{sz}", (0.42, 0.18, 0.5), (sx * 0.42, 0.09, sz * 0.75 + 0.05), fur2, root, bevel=0.06)
    B("DogHead", (1.1, 1.0, 1.0), (0, 2.05, 1.25), fur, root, bevel=0.22)
    B("DogSnout", (0.62, 0.45, 0.5), (0, 1.85, 1.9), fur2, root, bevel=0.14)
    sphere("DogNose", 0.13, T(0, 2.0, 2.16), NAVY(), root, segs=8)
    for sx in (-1, 1):
        sphere(f"DogEye{sx}", 0.11, T(sx * 0.27, 2.25, 1.76), NAVY(), root, segs=8)
        sphere(f"DogEyeH{sx}", 0.035, T(sx * 0.27 + 0.03, 2.29, 1.85), M("catch", "#ffffff", 0.2, emit="#ffffff", es=2.0), root, segs=6)
        B(f"DogEar{sx}", (0.3, 0.6, 0.18), (sx * 0.52, 2.2, 1.1), M("dog_ear", "#8a5a30", 0.8), root, bevel=0.08, rot=(0, -sx * 18, 0))
    B("DogTail", (0.18, 0.18, 0.7), (0, 1.75, -1.35), fur, root, bevel=0.06, rot=(-40, 0, 0))
    for li, (col, g) in enumerate(layers):   # puffer bands round the body (each layer bigger)
        pm = M(f"dogpuff_{col.lstrip('#')}", col, 0.45)
        for k in range(4):
            B(f"DogPuff{li}_{k}", (1.45 + g, 1.25 + g, 0.5), (0, 1.3, -0.75 + k * 0.5), pm, root, bevel=0.22)
        B(f"DogCollar{li}", (1.2 + g * 0.6, 0.3, 0.5), (0, 1.95 + li * 0.18, 0.72), pm, root, bevel=0.12)


def pickles(root):
    dog_geo(root, [("#2f8cff", 0.0), ("#e8352c", 0.45)])


def dog_puffer(root):
    dog_geo(root, [("#7affc8", 0.0)])


def snowball(root):
    sphere("Ball", 1.6, T(0, 1.55, 0), SNOW(), root, segs=18)
    for k in range(5):
        a = k * 1.25
        sphere(f"BallLump{k}", 0.5, T(math.sin(a) * 1.35, 1.55 + math.cos(a * 1.7) * 0.9, math.cos(a) * 1.35), SNOW2(), root, segs=8)


def brow_frost(root):
    """Frost crystals for Grandpa's eyebrows (mount on Head; origin = the brow line, ~0.6 above the head node)."""
    ice = M("browice", "#eaf8ff", 0.3, emit="#cfeeff", es=0.5)
    for sx in (-1, 1):
        for k in range(4):
            sphere(f"Brow{sx}{k}", 0.12 + 0.03 * (k % 2), T(sx * (0.2 + k * 0.13), 0.04 * (k % 2), 0.0), ice, root, segs=8)
            bs.cone(f"BrowSpike{sx}{k}", 0.05, 0.005, 0.22, (sx * (0.22 + k * 0.13), 0.14, 0.0), ice, root, segs=5)


def footprint(root):
    """A giant footprint pressed into the snow (7 x 9), slightly glowing blue at the bottom."""
    B("FpDent", (6.6, 0.06, 8.6), (0, 0.03, 0), M("fp_shadow", "#4a62a0", 0.9, emit="#2a4a9a", es=0.3), root, bevel=0.0)
    B("FpRimL", (0.5, 0.35, 8.8), (-3.5, 0.15, 0), SNOW(), root, bevel=0.15)
    B("FpRimR", (0.5, 0.35, 8.8), (3.5, 0.15, 0), SNOW(), root, bevel=0.15)
    B("FpRimF", (7.4, 0.35, 0.5), (0, 0.15, 4.5), SNOW(), root, bevel=0.15)
    B("FpRimB", (7.4, 0.35, 0.5), (0, 0.15, -4.5), SNOW(), root, bevel=0.15)
    for k in range(3):
        B(f"FpIce{k}", (1.6, 0.04, 0.8), (-1.6 + k * 1.6, 0.07, 2.8), M("fp_ice", "#8fd8ff", 0.2, emit="#4fc0ff", es=1.2), root, bevel=0.0)
    for k in range(4):   # four big round toes past the front rim (so it reads as a FOOTprint)
        x = -2.6 + k * 1.75
        B(f"FpToe{k}", (1.4, 0.06, 1.5), (x, 0.03, 5.9 - 0.25 * abs(k - 1.5)), M("fp_shadow", "#4a62a0", 0.9, emit="#2a4a9a", es=0.3), root, bevel=0.0)
        B(f"FpToeRim{k}", (1.7, 0.3, 0.4), (x, 0.13, 6.8 - 0.25 * abs(k - 1.5)), SNOW(), root, bevel=0.12)


def shadow(root):
    """The Frost Man's shadow on the snow: a flat dark-blue giant shape lying toward +z (~44 long), origin at his feet."""
    sh = M("shadow", "#1a2650", 0.95)
    y = 0.08
    B("ShLegs", (13, 0.02, 14), (0, y, 7), sh, root, bevel=0.0)
    B("ShTorso", (17, 0.02, 16), (0, y, 22), sh, root, bevel=0.0)
    for sx in (-1, 1):
        B(f"ShArm{sx}", (5.6, 0.02, 17), (sx * 11.2, y, 20), sh, root, bevel=0.0)
    B("ShHead", (12, 0.02, 11), (0, y, 36), sh, root, bevel=0.0)


PROPS = {"frost_man": frost_man, "frost_head": frost_head, "frost_rim": frost_rim, "heater": heater, "heater_off": heater_off,
         "igloo": igloo, "ice_dome": ice_dome, "bus_stop": bus_stop, "flashlight": flashlight, "beam": beam, "letter": letter,
         "baby_bag": baby_bag, "pickles": pickles, "dog_puffer": dog_puffer, "snowball": snowball, "brow_frost": brow_frost,
         "footprint": footprint, "shadow": shadow}


# ------------------------------------------------------------------ Easter eggs (owner, Dec 22)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def text_line(root, nm, txt, size, pos, m):
    """A line of real-font text (Inter Black, OFL), flat, facing +z, centred at the Three point pos."""
    cu = bpy.data.curves.new("T_" + nm, "FONT")
    cu.body = txt
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT)
    cu.size = size
    cu.extrude = 0.01
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new("Text" + nm, cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.data.materials.append(m)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = T(*pos)
    ob.parent = root
    ob.select_set(False)


def poster_lost(root):
    """Freeze-frame sign: a paper poster (2.0 x 2.6, origin = middle, facing +z): LOST: ONE CARROT NOSE / REWARD: HUGS."""
    paper = M("poster", "#fff6dc", 0.8, emit="#fff0c8", es=0.25)
    ink, red = M("ink", "#1b1c22", 0.6), M("ink_red", "#d23a2e", 0.6)
    B("PosterPaper", (2.0, 2.6, 0.04), (0, 0, 0), paper, root, bevel=0.0)
    for sx in (-1, 1):
        sphere(f"PosterTape{sx}", 0.09, T(sx * 0.85, 1.2, 0.04), M("tape", "#cfd6de", 0.5), root, scale=(1.6, 0.8, 0.3), segs=6)
    text_line(root, "L1", "LOST:", 0.42, (0, 0.92, 0.035), red)
    text_line(root, "L2", "ONE CARROT", 0.25, (0, 0.5, 0.035), ink)
    text_line(root, "L3", "NOSE", 0.25, (0, 0.22, 0.035), ink)
    nose = bs.cone("PosterCarrot", 0.16, 0.02, 0.9, (0, 0, 0), M("carrot", "#ff8a2a", 0.6), root, segs=8)
    nose.rotation_euler = (0, math.radians(90), 0)
    nose.location = T(0, -0.25, 0.06)
    text_line(root, "L4", "REWARD:", 0.24, (0, -0.68, 0.035), red)
    text_line(root, "L5", "HUGS", 0.34, (0, -1.0, 0.035), ink)


def cat_band(root):
    """The running mascot: a small gray blocky cat with a bandaid on its head, sitting, facing +z (~1.3 tall)."""
    fur, fur2 = M("cat", "#8a8f99", 0.8), M("cat2", "#b8bcc4", 0.8)
    B("CatBody", (0.8, 0.8, 1.0), (0, 0.4, -0.1), fur, root, bevel=0.15)
    B("CatHead", (0.8, 0.7, 0.7), (0, 1.05, 0.2), fur, root, bevel=0.15)
    B("CatMuzzle", (0.36, 0.22, 0.1), (0, 0.92, 0.58), fur2, root, bevel=0.05)
    for sx in (-1, 1):
        r6.tri(f"CatEar{sx}", 0.28, 0.3, 0.12, T(sx * 0.25, 1.52, 0.15), fur, root)
        sphere(f"CatEye{sx}", 0.07, T(sx * 0.18, 1.12, 0.56), M("cateye", "#2a3a1a", 0.3), root, segs=8)
        B(f"CatPaw{sx}", (0.22, 0.16, 0.3), (sx * 0.2, 0.08, 0.45), fur2, root, bevel=0.05)
    B("CatTail", (0.14, 0.14, 0.8), (0.35, 0.25, -0.5), fur, root, bevel=0.05, rot=(0, 0, 30))
    band = M("bandaid", "#e8b48a", 0.7)
    B("CatBandA", (0.5, 0.04, 0.14), (0.08, 1.41, 0.25), band, root, bevel=0.02, rot=(0, 30, 0))
    B("CatBandB", (0.5, 0.04, 0.14), (0.08, 1.42, 0.25), band, root, bevel=0.02, rot=(0, -30, 0))


def poster_stake(root):
    """The LOST poster stapled to a wooden stake stuck in the snow (origin at the ground; poster middle 3.2 up)."""
    B("StakePole", (0.22, 3.4, 0.22), (0, 1.7, -0.14), M("stake", "#8a5a32", 0.8), root, bevel=0.03)
    sub = empty("PosterOnStake", (0, 0, 0), root)
    poster_lost(sub)          # built round the origin, then the whole poster is moved up the stake and shrunk
    sub.location = T(0, 3.2, 0)
    sub.scale = (0.62, 0.62, 0.62)


PROPS.update(poster_lost=poster_lost, cat_band=cat_band, poster_stake=poster_stake)


# ------------------------------------------------------------------ cast (castlib_v2 on the same R6 rig)
def cast_specs():
    V2 = os.path.join(ROOT, "cast", "v2")
    V1 = os.path.join(ROOT, "cast")
    kai = json.load(open(os.path.join(V2, "kai.json")))
    theo = json.load(open(os.path.join(V2, "theo.json")))
    gp = json.load(open(os.path.join(V1, "grandpa.json")))
    tm = json.load(open(os.path.join(V1, "theo_mom.json")))
    out = {}

    def base(d, nid, name):
        s = copy.deepcopy({k: v for k, v in d.items() if k != "variants"})
        s["id"], s["name"] = nid, name
        return s

    PUFF = {"type": "puffer", "color": "#1c1d24", "collars": [["#f08a1e", 0.3]]}
    STRIPES = {"type": "puff_stripes", "color": "#f08a1e"}
    s = base(kai, "kai_puffer", "Kai")
    s["build"]["garments"] = [g for g in s["build"]["garments"] if g["type"] != "jacket"] + [PUFF, STRIPES]
    s["wear"]["top"] = {"style": "tee", "color": "#f4f4f2", "trim": "#e6e6e2"}
    out[s["id"]] = s
    s = base(kai, "kai_tee", "Kai")
    s["build"]["garments"] = [g for g in s["build"]["garments"] if g["type"] != "jacket"]
    out[s["id"]] = s
    BEACH = {"type": "jacket", "color": "#3fd0c0", "gap": 0.7, "sleeve": 0.9, "stripes": ["#ffd34d"], "cuff": "#ff8a5a", "rough": 0.55}
    s = base(theo, "theo_beach", "Theo")
    s["build"]["garments"] = [g for g in s["build"]["garments"] if g["type"] not in ("chain",)] + [BEACH]
    s["build"]["accessories"] = [a for a in s["build"]["accessories"] if a["type"] != "wrist_string"]
    s["wear"]["top"] = {"style": "tee", "color": "#ffffff", "trim": "#f2f2f2"}
    s["wear"]["pants"] = {"style": "cargo", "color": "#e9c98a"}
    out[s["id"]] = s
    s = base(theo, "theo_wrapped", "Theo")
    s["build"]["garments"] = [g for g in s["build"]["garments"] if g["type"] not in ("chain", "striped_sleeves")] + [PUFF, STRIPES]
    s["build"]["accessories"] = [a for a in s["build"]["accessories"] if a["type"] != "wrist_string"]
    s["wear"]["top"] = {"style": "tee", "color": "#ffffff", "trim": "#f2f2f2"}
    s["wear"]["pants"] = {"style": "cargo", "color": "#e9c98a"}
    out[s["id"]] = s
    s = base(gp, "grandpa_frost", "Grandpa")
    s["build"]["accessories"] = [a for a in s["build"]["accessories"] if a["type"] != "cap"]
    s["build"]["hair"] = {"style": "bald_sides"}
    s["wear"]["top"] = {"style": "tee", "color": "#b8443a", "trim": "#9a3a30"}
    s["wear"]["face"] = dict(s["wear"]["face"], glasses=False)
    s["build"]["garments"] = s["build"]["garments"] + [{"type": "flannel_rolled", "color": "#b8443a", "check": "#7a2a24"}]
    out[s["id"]] = s
    s = base(tm, "theo_mom_puffer", "Theo's Mom")
    s["build"]["garments"] = [{"type": "puffer", "color": "#e8a33a", "collars": [["#9db89a", 0.3]]}]
    out[s["id"]] = s
    mm = base(tm, "mailman", "Mailman")
    mm["build"]["hair"] = {"style": "short"}
    mm["build"]["garments"] = [{"type": "stack", "colors": ["#2a4f9e", "#e8352c", "#3fb07a", "#f2c23a"]}]
    mm["build"]["accessories"] = [{"type": "cap2", "color": "#2a4f9e", "brim": "#1a2f6e", "backwards": False}, {"type": "satchel"}]
    mm["wear"] = dict(mm["wear"], skin="#a8704a", hair="#2a1c14", top={"style": "tee", "color": "#2a4f9e"}, pants={"style": "slacks", "color": "#2a3a5e"},
                      face={"freckles": False, "lashes": False, "mustache": "#2a1c14"})
    out["mailman"] = mm
    pk = base(tm, "parka_kid", "Parka Kid")
    pk["build"]["scale"] = 0.88
    pk["build"]["hair"] = {"style": "short"}
    pk["build"]["garments"] = [{"type": "puffer", "color": "#f07a1e", "collars": []}]
    pk["build"]["accessories"] = [{"type": "parka_hood", "color": "#f07a1e", "fur": "#7a4a2a"}]
    pk["wear"] = dict(pk["wear"], skin="#f0c4a0", hair="#e8b84a", top={"style": "tee", "color": "#f07a1e"},
                      pants={"style": "slacks", "color": "#f07a1e"}, shoes={"color": "#2a1c14", "sole": "#1b1c22", "toe": "#2a1c14", "stripe": "#2a1c14", "lace": "#2a1c14"},
                      face={"freckles": False, "lashes": False})
    out["parka_kid"] = pk
    for tid, (skin, hair, hs, puff, coll, hat, pants) in {
            "town_a": ("#c68b62", "#3a2216", "short", "#d23a2e", [["#f2f2f2", 0.3]], {"type": "beanie2", "color": "#f2f2f2", "pom": "#d23a2e"}, "#3f4a63"),
            "town_b": ("#8a5a3c", "#1d1a18", "ponytail", "#7a4fb8", [["#ffd34d", 0.3]], {"type": "scarf_long", "color": "#ffd34d", "stripe": "#7a4fb8", "fringe_color": "#7a4fb8"}, "#2a2f3a"),
            "town_c": ("#f0c4a0", "#e8b84a", "short", "#2f9a6a", [["#e8352c", 0.3], ["#2f8cff", 0.3]], {"type": "beanie2", "color": "#f08a1e", "pom": "#ffffff"}, "#4a3a2e")}.items():
        t = base(tm, tid, "Townsperson")
        t["build"]["hair"] = {"style": hs} if hs != "ponytail" else dict(tm["build"]["hair"])
        t["build"]["garments"] = [{"type": "puffer", "color": puff, "collars": coll}]
        t["build"]["accessories"] = [hat]
        t["wear"] = dict(t["wear"], skin=skin, hair=hair, top={"style": "tee", "color": puff}, pants={"style": "jeans", "color": pants},
                         face={"freckles": False, "lashes": tid == "town_b"})
        out[tid] = t
    return out


def register_garments():
    import castlib
    import castlib_v2
    from castlib import M as CM, fixed
    from r6 import box as rb

    def g_stack(P, a):
        """Four jackets stacked: each puffy layer wider than the last, each collar peeking out (the mailman)."""
        t = P["torso"]
        cols = a["colors"]
        for li, col in enumerate(cols):
            c = fixed(f"stack{li}", col, 0.45)
            g = li * 0.32
            for i, z in enumerate((2.0, 2.5, 3.0)):
                rb(f"Stack{li}_{i}", (2.2 + g, 1.2 + g, 0.56), (0, 0, z + li * 0.03), c, t, bevel=0.24)
            rb(f"StackCollar{li}", (1.6 + g * 0.8, 1.05 + g * 0.7, 0.2), (0, 0.04, 3.42 + li * 0.07), c, t, bevel=0.08)
            for side, x in (("Left", 1.5), ("Right", -1.5)):
                arm = P[side + "Arm"]
                for i, z in enumerate((3.7, 3.2, 2.7)):
                    if li <= 2:
                        rb(f"{side}Stack{li}_{i}", (1.14 + g * 0.6, 1.14 + g * 0.6, 0.52), (x, 0, z), c, arm, bevel=0.22)

    def g_puff_stripes(P, a):
        """Orange stripes down the outer puffer sleeves (Kai's jacket, so Theo wearing it reads as Kai's)."""
        c = fixed("puffstripe", a["color"], 0.5)
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            sx = 1 if x > 0 else -1
            rb(f"{side}PuffStripe", (0.05, 0.16, 1.5), (x + sx * 0.6, -0.1, 3.25), c, P[side + "Arm"], bevel=0.0)
        rb("PuffChestStripe", (2.24, 0.05, 0.14), (0, -0.62, 3.47), c, P["torso"], bevel=0.0)

    def g_flannel_rolled(P, a):
        """Grandpa's shirt, sleeves rolled to the elbow (no jacket): rolled cuffs + a collar."""
        c = fixed("flannel", a["color"], 0.8)
        ck = fixed("flannel_check", a["check"], 0.8)
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            rb(f"{side}Roll", (1.12, 1.12, 0.28), (x, 0, 3.05), ck, P[side + "Arm"], bevel=0.1)
        for sx in (-1, 1):
            rb(f"FlCollar{sx}", (0.55, 0.5, 0.2), (sx * 0.4, -0.35, 4.02), c, P["torso"], bevel=0.06, rot=(0, 0, sx * 20))
        for k in range(3):
            rb(f"FlCheck{k}", (2.04, 0.04, 0.07), (0, -0.52, 2.5 + k * 0.6), ck, P["torso"], bevel=0.0)

    def a_parka_hood(P, a):
        """A parka hood pulled shut: an orange shell round the head, a fur-trimmed oval opening that shows only the eyes."""
        from castlib import HZ
        h = P["head"]
        c = fixed("parka", a["color"], 0.55)
        fur = fixed("parkafur", a["fur"], 0.95)
        rb("PkHoodBack", (1.9, 1.0, 1.9), (0, 0.45, HZ + 0.1), c, h, bevel=0.45)
        rb("PkHoodTop", (1.9, 1.9, 0.55), (0, 0.0, HZ + 0.95), c, h, bevel=0.25)
        for sx in (-1, 1):
            rb(f"PkHoodSide{sx}", (0.45, 1.9, 1.9), (sx * 0.86, 0.0, HZ + 0.1), c, h, bevel=0.2)
        rb("PkHoodChin", (1.9, 0.5, 0.9), (0, -0.72, HZ - 0.58), c, h, bevel=0.25)   # covers the mouth
        rb("PkFurTop", (1.3, 0.24, 0.22), (0, -0.96, HZ + 0.5), fur, h, bevel=0.1)
        rb("PkFurBot", (1.3, 0.24, 0.22), (0, -0.96, HZ - 0.12), fur, h, bevel=0.1)
        for sx in (-1, 1):
            rb(f"PkFur{sx}", (0.22, 0.24, 0.84), (sx * 0.66, -0.96, HZ + 0.19), fur, h, bevel=0.1)
        rb("PkDraw", (0.05, 0.05, 0.5), (0.2, -0.99, HZ - 0.5), fixed("parkadraw", "#2a1c14", 0.8), h, bevel=0.0)

    castlib_v2.GARMENTS.update(stack=g_stack, puff_stripes=g_puff_stripes, flannel_rolled=g_flannel_rolled)
    castlib_v2.ACCESSORIES.update(parka_hood=a_parka_hood)
    return castlib_v2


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
        idx[cid] = {"name": s.get("name", cid), "asset": f"frost/{cid}", "wear": s["wear"], "faces": s.get("faces", {}),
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
