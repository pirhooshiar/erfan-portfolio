"""City kit, seaside style: a bright hillside beach town (cities/glimmer_bay.json -> assets/glimmer_bay.glb).

Called by build_city.py when the config says "style": "seaside". Unlike the avenue cities (night looks, windows painted
by web/city.js shaders) this set is a plain daytime set: every window, shutter, tile and plank is real geometry, so it
works as a shot "set" under the sunny_day look in Three.js AND in the Eevee path (bake_shot.js keeps the set).

The config's "variants" build extra sets from the same layout (e.g. "snow": the Big Freeze, same town under snow:
iced bay, snow caps on every roof / umbrella / palm, icicles, the fountain frozen mid-splash).

Coordinates are Three.js world coords (x right, y up, z towards the default camera); the sea lies towards -z, the hill
towards +z. Playing surfaces sit at y = 0 (crowds and walkers stand at y = 0); surfaces are lifted 0.03 above the
sunny look's own ground so nothing z-fights. Named anchors (where each scene happens) go to assets/<name>.layout.json.
No text anywhere: signs and screens carry code-built icons only.
"""
import json
import math
import os
import random

import r6
from r6 import box, cyl, empty, mat, sphere, tri

UP = 0.03  # every floor surface top sits this high (above the look's ground disc at y = 0)
CFG, A, M = {}, {}, {}
ROOFS, PALMS, UMBRELLAS, ICICLE_EDGES, TREES, LAMPS = [], [], [], [], [], []
SNOW = [False]
R = random.Random(1)


def T(x, y, z):
    return (x, -z, y)


def B(name, size, c, m, bevel=0.0, rotY=0.0):
    """Box in three coords (size x, y, z; centre), optional yaw in degrees."""
    return box(name, (size[0], size[2], size[1]), T(*c), m, None, bevel=bevel, rot=(0, 0, rotY) if rotY else None)


def C(name, r, h, c, m, segs=12, r2=None, axis="Y", bevel=0.0):
    ax = {"Y": "Z", "X": "X", "Z": "Y"}[axis]
    return cyl(name, r, h, T(*c), m, None, axis=ax, segs=segs, bevel=bevel, radius2=r2)


def S(name, r, c, m, segs=10, scale=(1, 1, 1)):
    return sphere(name, r, T(*c), m, None, scale=(scale[0], scale[2], scale[1]), segs=segs)


class Frame:
    """Local frame for a building: origin (x, z) at the middle of its front wall, front facing `yaw`
    (0 = front faces +z, 180 = faces -z, 90 = faces +x, -90 = faces -x). Local: u along the front (right), v up, w out."""

    def __init__(self, x, y, z, yaw):
        self.x, self.y, self.z, self.yaw = x, y, z, yaw
        a = math.radians(yaw)
        self.ex = (math.cos(a), -math.sin(a))  # local u -> world (x, z)
        self.ez = (math.sin(a), math.cos(a))   # local w (out of the front) -> world (x, z)

    def p(self, u, v, w):
        return (self.x + u * self.ex[0] + w * self.ez[0], self.y + v, self.z + u * self.ex[1] + w * self.ez[1])

    def box(self, name, su, sv, sw, u, v, w, m, bevel=0.0):
        return B(name, (su, sv, sw), self.p(u, v, w), m, bevel=bevel, rotY=self.yaw if self.yaw % 360 else 0.0)

    def cyl(self, name, r, h, u, v, w, m, segs=10, r2=None):
        return C(name, r, h, self.p(u, v, w), m, segs=segs, r2=r2)


# ================================================================== materials
def mats():
    P = CFG["palette"]
    snow = SNOW[0]
    sv = CFG.get("variants", {}).get("snow", {}) if snow else {}
    pick = lambda k: sv.get(k, P[k])  # noqa: E731
    M.update({
        "water": mat("water", pick("water"), 0.08, 0.0),
        "foam": mat("foam", pick("foam"), 0.5),
        "sand": mat("sand", pick("sand"), 0.95),
        "land": mat("hill", pick("land"), 0.95),           # 'hill' -> grass texture in the Eevee path
        "cobble": mat("cobble", pick("cobble"), 0.85),
        "road": mat("road", pick("road"), 0.8),
        "curb": mat("curb", pick("curb"), 0.7),
        "plaza": mat("plaza_tile", pick("plaza"), 0.8),
        "deck": mat("benchwood", P["deck"], 0.75),         # 'benchwood' -> wood texture in the Eevee path
        "wood": mat("planter", P["wood_dark"], 0.8),
        "trim": mat("trim_white", P["trim"], 0.6),
        "stone": mat("stone_wall", P["stone"], 0.9),
        "iron": mat("iron", "#2e3440", 0.45, 0.5),
        "metal": mat("metal", "#b8c0cc", 0.3, 0.7),
        "glass": mat("glass_blue", "#9fd4f0", 0.08, 0.2),
        "glass_dark": mat("glass_dark", "#2a4258", 0.1, 0.2),
        "leaf": mat("leaf", pick("leaf"), 0.8),
        "leaf2": mat("leaf2", pick("leaf2"), 0.8),
        "palm": mat("palm_leaf", pick("palm_leaf"), 0.75),
        "trunk": mat("palm_trunk", P["palm_trunk"], 0.85),
        "flower": [mat(f"flower_{i}", c, 0.7) for i, c in enumerate(P["flowers"])],
        "stucco": [mat(f"stucco_{i}", c, 0.85) for i, c in enumerate(P["stucco"])],
        "tile": [mat(f"tile_{i}", c, 0.7) for i, c in enumerate(P["roof_tiles"])],
        "shutter": [mat(f"shutter_{i}", c, 0.6) for i, c in enumerate(P["shutters"])],
        "awn": [mat(f"awning_{i}", c, 0.7) for i, c in enumerate(P["awnings"])],
        "umb": [mat(f"umbrella_{i}", c, 0.6) for i, c in enumerate(P["umbrellas"])],
        "white": mat("paint_white", "#f6f4ee", 0.55),
        "red": mat("paint_red", "#e0453a", 0.5),
        "pool_tile": mat("pool_tile", "#e9f4f7", 0.4),
        "pool_water": mat("pool_water", pick("pool_water"), 0.06),
        "rubber": mat("rubber_floor", pick("rubber"), 0.9),
        "court": mat("court", pick("court"), 0.8),
        "line": mat("court_line", "#f6f4ee", 0.6),
        "turf": mat("turf", pick("turf"), 0.95),
        "seat": [mat(f"seat_{i}", c, 0.55) for i, c in enumerate(P["seats"])],
        "screen": mat("screen", "#5aa8ff", 0.3, emit="#7cc0ff", emit_strength=1.6),
        "bulb": mat("bulb", "#fff1c8", 0.3, emit="#ffd98a", emit_strength=4.0),
        "lamp": mat("lamp", "#fff6dc", 0.3, emit="#ffe2a0", emit_strength=3.0),
        "snow": mat("snow", "#f7fbff", 0.7),
        "ice": mat("ice", "#cfeeff", 0.05, 0.0),
        "rock": mat("rock", "#8a8f96", 0.9),
        "sail": mat("sail", "#fbfaf5", 0.6),
        "hull": [mat(f"hull_{i}", c, 0.5) for i, c in enumerate(P["hulls"])],
        "clock": mat("clock_face", "#fbf7ea", 0.5),
        "gold": mat("gold", "#e8b84a", 0.3, 0.8),
        "black": mat("paint_black", "#1d2026", 0.5),
        "cone": mat("waffle", "#d9a35a", 0.8),
        "scoop": [mat(f"scoop_{i}", c, 0.6) for i, c in enumerate(["#fff3d6", "#8a5a3a", "#9be38a", "#ffd24a"])],
    })


# ================================================================== ground: sea, beach, boardwalk, roads, plaza
def ground():
    L = CFG["layout"]
    xw = L["x_half"]
    SZ, BZ, WZ, PZ, RZ, TZ = L["shore_z"], L["beach_z"], L["boardwalk_z"], L["promenade_z"], L["road_z"], L["town_z"]
    # sea: one big plane + gentle swell bands, foam lines along the shore
    B("Sea", (1400, 0.1, 700), (0, UP - 0.07, SZ - 350), M["water"])
    for k in range(6):
        B("Swell", (1400, 0.04, 1.2), (0, UP - 0.01, SZ - 8 - k * 17 - k * k * 2), M["foam"] if k < 2 else M["water"])
    B("Surf", (1400, 0.05, 2.2), (0, UP - 0.02, SZ - 0.6), M["foam"])
    # beach strip (raked sand), the boardwalk deck with planks, the palm promenade, the shore road, the sidewalk
    x0, x1 = -xw, L["stadium"]["x"][0] - 2
    B("Beach", (x1 - x0 + 300, 0.1, BZ - SZ), ((x0 - 300 + x1) / 2, UP - 0.05, (SZ + BZ) / 2), M["sand"])
    B("BeachFar", (xw * 2 + 600, 0.1, BZ - SZ), (x1 + xw, UP - 0.05, (SZ + BZ) / 2), M["sand"])
    B("Boardwalk", (2 * xw + 600, 0.12, WZ - BZ), (0, UP - 0.06 + 0.005, (BZ + WZ) / 2), M["deck"])
    for k in range(int(2 * xw / 6)):  # plank seams across the deck
        B("Seam", (0.08, 0.02, WZ - BZ), (-xw + 3 + k * 6, UP + 0.005, (BZ + WZ) / 2), M["wood"])
    for x in range(int(-xw) + 2, int(x1), 4):  # beach-side railing, gaps for the steps every 24
        if (x - int(-xw)) % 24 < 4:
            continue
        B("RailPost", (0.25, 1.4, 0.25), (x, 0.7, BZ + 0.2), M["white"])
        B("Rail", (4.0, 0.18, 0.18), (x + 2, 1.35, BZ + 0.2), M["white"])
    B("Promenade", (2 * xw + 600, 0.1, PZ - WZ), (0, UP - 0.05, (WZ + PZ) / 2), M["plaza"])
    B("ShoreRoad", (2 * xw + 600, 0.1, RZ[1] - RZ[0]), (0, UP - 0.05, sum(RZ) / 2), M["road"])
    for x in range(int(-xw), int(xw), 8):
        B("RoadDash", (3.0, 0.02, 0.2), (x + 1.5, UP + 0.005, sum(RZ) / 2), M["white"])
    for z in RZ:
        B("Curb", (2 * xw, 0.24, 0.35), (0, 0.12, z), M["curb"])
    B("Sidewalk", (2 * xw + 600, 0.1, TZ - RZ[1]), (0, UP - 0.05, (RZ[1] + TZ) / 2), M["cobble"])
    # land behind the waterfront: one big base (lawns) + the cobbled town floor
    B("Land", (2 * xw + 400, 0.1, 500), (0, UP - 0.055, TZ + 250), M["land"])
    for lx0, lx1, lz0, lz1 in L["cobble_areas"]:
        B("Cobbles", (lx1 - lx0, 0.1, lz1 - lz0), ((lx0 + lx1) / 2, UP - 0.045, (lz0 + lz1) / 2), M["cobble"])
    # cobble pattern: a few darker paving stripes so the lanes read as stone
    for lx0, lx1, lz0, lz1 in L["cobble_areas"]:
        z = lz0 + 1.5
        while z < lz1:
            B("CobbleRow", (lx1 - lx0, 0.02, 0.12), ((lx0 + lx1) / 2, UP + 0.01, z), M["curb"])
            z += 3.0
    A["zones"] = {"shore_z": SZ, "beach_z": [SZ, BZ], "boardwalk_z": [BZ, WZ], "promenade_z": [WZ, PZ], "road_z": RZ, "town_z": TZ}


# ================================================================== small kit pieces
def palm(x, z, h=None, lean=None):
    h = h or R.uniform(9, 12.5)
    lean = R.uniform(-12, 12) if lean is None else lean
    segs, px, pz = 6, x, z
    dx = math.sin(math.radians(lean)) * h / segs
    for k in range(segs):
        C("PalmTrunk", 0.42 - k * 0.04, h / segs + 0.1, (px + dx * (k + 0.5), h / segs * (k + 0.5), pz), M["trunk"], segs=8)
        C("PalmRing", 0.47 - k * 0.04, 0.12, (px + dx * (k + 1), h / segs * (k + 1), pz), M["wood"], segs=8)
    tx, ty = px + dx * segs, h
    S("PalmCrown", 0.6, (tx, ty, pz), M["trunk"], segs=8)
    for i in range(7):
        yaw = i * 360 / 7 + R.uniform(-12, 12)
        tilt = R.uniform(18, 34)
        ln = R.uniform(4.2, 5.2)
        d = (math.cos(math.radians(yaw)) * math.cos(math.radians(tilt)), math.sin(math.radians(yaw)) * math.cos(math.radians(tilt)),
             -math.sin(math.radians(tilt)))
        c = (tx + d[0] * ln / 2, -pz + d[1] * ln / 2, ty + d[2] * ln / 2)  # Blender coords
        box("PalmFrond", (ln, 1.3, 0.12), c, M["palm"], None, bevel=0.0, rot=(0, tilt, yaw))
        if SNOW[0]:
            box("FrondSnow", (ln * 0.8, 0.9, 0.1), (c[0], c[1], c[2] + 0.12), M["snow"], None, bevel=0.0, rot=(0, tilt, yaw))
            for f in (0.45, 0.8):  # icicles hanging off the frond
                q = (tx + d[0] * ln * f, -pz + d[1] * ln * f, ty + d[2] * ln * f - 0.35)
                cyl("Icicle", 0.09, 0.7, q, M["ice"], None, segs=5, bevel=0.0, radius2=0.0)
    for i in range(3):
        S("Coconut", 0.3, (tx + math.cos(i * 2.1) * 0.5, ty - 0.5, pz + math.sin(i * 2.1) * 0.5), M["wood"], segs=8)
    PALMS.append([x, z, h])


def round_tree(x, z, s=1.0, base_y=0.0):
    C("Trunk", 0.3 * s, 3.2 * s, (x, base_y + 1.6 * s, z), M["trunk"], segs=8)
    for i, (dx, dy, dz, r) in enumerate([(0, 4.2, 0, 2.2), (0.9, 4.8, 0.4, 1.6), (-0.8, 4.9, -0.3, 1.7), (0.1, 5.8, 0.1, 1.4)]):
        S("Leaves", r * s, (x + dx * s, base_y + dy * s, z + dz * s), M["leaf"] if i % 2 else M["leaf2"], segs=10)
        if SNOW[0] and i == 3:
            S("TreeSnow", r * s * 0.95, (x + dx * s, base_y + dy * s + 0.35 * s, z + dz * s), M["snow"], segs=10, scale=(1, 0.55, 1))
    TREES.append([x, z, round(2.4 * s, 2), base_y, round(base_y + 7.2 * s, 2)])   # x, z, crown radius, y0, y1 (shot occlusion checks)


def beach_umbrella(x, z, k):
    C("UmbPole", 0.08, 4.2, (x, 2.1, z), M["white"], segs=6)
    C("UmbCanopy", 2.6, 1.0, (x, 4.0, z), M["umb"][k % len(M["umb"])], segs=8, r2=0.25)
    C("UmbCanopyIn", 2.0, 0.5, (x, 4.35, z), M["umb"][(k + 1) % len(M["umb"])], segs=8, r2=0.6)
    C("UmbTip", 0.1, 0.5, (x, 4.7, z), M["white"], segs=6)
    if SNOW[0]:
        C("UmbSnow", 2.0, 0.5, (x, 4.6, z), M["snow"], segs=8, r2=0.3)
    UMBRELLAS.append([x, z])


def towel(x, z, k, yaw=0):
    B("Towel", (1.8, 0.05, 3.6), (x, UP + 0.03, z), M["awn"][k % len(M["awn"])], rotY=yaw)
    B("TowelStripe", (1.82, 0.06, 0.4), (x, UP + 0.035, z + 0.9), M["white"], rotY=yaw)


def bench(x, z, yaw):
    f = Frame(x, 0, z, yaw)
    f.box("BenchSeat", 3.4, 0.15, 1.0, 0, 1.05, 0, M["deck"])
    f.box("BenchBack", 3.4, 0.9, 0.15, 0, 1.6, -0.5, M["deck"])
    for u in (-1.4, 1.4):
        f.box("BenchLeg", 0.15, 1.0, 1.0, u, 0.5, 0, M["iron"])


def lamp_post(x, z, h=6.0):
    C("LampPost", 0.13, h, (x, h / 2, z), M["iron"], segs=8)
    C("LampBase", 0.3, 0.6, (x, 0.3, z), M["iron"], segs=8)
    S("LampGlobe", 0.42, (x, h + 0.3, z), M["lamp"], segs=10)
    C("LampCap", 0.45, 0.2, (x, h + 0.75, z), M["iron"], segs=8, r2=0.1)
    LAMPS.append([x, z, h])


def string_lights(p0, p1, n=12, sag=0.8):
    for i in range(n + 1):
        u = i / n
        x, z = p0[0] + (p1[0] - p0[0]) * u, p0[2] + (p1[2] - p0[2]) * u
        y = p0[1] + (p1[1] - p0[1]) * u - sag * 4 * u * (1 - u)
        B("Bulb", (0.22, 0.28, 0.22), (x, y, z), M["bulb"])


def planter(x, z, k):
    B("Planter", (1.4, 0.8, 1.4), (x, 0.4, z), M["wood"])
    for i in range(4):
        S("Bloom", 0.32, (x + (i % 2 - 0.5) * 0.6, 0.95, z + (i // 2 - 0.5) * 0.6), M["flower"][(k + i) % len(M["flower"])], segs=6)


# ================================================================== houses
def house(x, z, yaw, w, floors, rng, base_y=0.0, roof="tile", porch=False, shop=False, name="House", ident=None):
    """Pastel stucco house. (x, z) = middle of the front wall at street level, front faces yaw."""
    F = 3.6
    d = rng.choice([9.0, 10.0, 11.0])
    h = floors * F + 0.6
    f = Frame(x, base_y, z, yaw)
    col = rng.randrange(len(M["stucco"]))
    st, sh = M["stucco"][col], M["shutter"][rng.randrange(len(M["shutter"]))]
    f.box(name, w, h, d, 0, h / 2, -d / 2, st)
    f.box("Plinth", w + 0.2, 0.6, d + 0.2, 0, 0.3, -d / 2, M["stone"])
    f.box("Cornice", w + 0.6, 0.35, d + 0.6, 0, h, -d / 2, M["trim"])
    # windows: frame, glass, shutters, sill with a flower box
    nwin = max(1, int((w - 1.6) / 3.0))
    for k in range(floors):
        y = 0.6 + k * F + 1.9
        for i in range(nwin):
            u = -w / 2 + (i + 0.5) * w / nwin
            if k == 0 and (shop or (porch and abs(u) < 1.8) or (i == nwin // 2 and not shop)):
                continue
            f.box("WinFrame", 1.5, 2.0, 0.2, u, y, 0.02, M["trim"])
            f.box("WinGlass", 1.2, 1.7, 0.1, u, y, 0.1, M["glass"])
            f.box("WinBar", 0.08, 1.7, 0.14, u, y, 0.13, M["trim"])
            f.box("Shutter", 0.65, 1.9, 0.12, u - 1.1, y, 0.08, sh)
            f.box("Shutter", 0.65, 1.9, 0.12, u + 1.1, y, 0.08, sh)
            if rng.random() < 0.55:
                f.box("FlowerBox", 1.6, 0.35, 0.5, u, y - 1.15, 0.3, M["wood"])
                for j in range(3):
                    f.box("Bloom", 0.38, 0.38, 0.38, u - 0.5 + j * 0.5, y - 0.85, 0.3, M["flower"][(col + j + i) % len(M["flower"])])
        if k > 0 and rng.random() < 0.3:  # balcony
            f.box("Balcony", min(w - 1, 4.4), 0.2, 1.4, 0, 0.6 + k * F + 0.1, 0.7, M["trim"])
            for j in range(7):
                f.box("Baluster", 0.1, 1.0, 0.1, -2.0 + j * 0.66, 0.6 + k * F + 0.7, 1.35, M["white"])
            f.box("BalRail", min(w - 1, 4.4), 0.12, 0.14, 0, 0.6 + k * F + 1.25, 1.35, M["white"])
    # door (+ shop window and awning)
    du = 0 if not shop else -w / 2 + 1.6
    f.box("DoorFrame", 1.9, 3.1, 0.2, du, 1.6 + 0.0, 0.03, M["trim"])
    f.box("Door", 1.5, 2.8, 0.14, du, 1.5, 0.1, sh)
    f.box("DoorKnob", 0.15, 0.15, 0.15, du + 0.5, 1.4, 0.2, M["gold"])
    if shop:
        sw = w - 4.0
        f.box("ShopWin", sw, 2.6, 0.12, du + 1.4 + sw / 2, 1.9, 0.08, M["glass"])
        f.box("ShopFrame", sw + 0.3, 0.25, 0.25, du + 1.4 + sw / 2, 3.3, 0.1, M["trim"])
    if shop or rng.random() < 0.5:
        awn = M["awn"][rng.randrange(len(M["awn"]))]
        aw = w - 1.0 if shop else 2.6
        au = (du + 1.4 + (w - 4.0) / 2) if shop else du
        for s in range(5):  # striped awning from alternating bands
            f.box("Awning", aw, 0.12, 0.42, au, 3.65 - s * 0.18, 0.2 + s * 0.42, awn if s % 2 == 0 else M["white"])
    if porch:  # raised porch deck with steps, posts, a little roof and a railing
        pw, pd, ph = min(w - 0.6, 7.0), 3.4, 0.5
        f.box("PorchDeck", pw, ph, pd, 0, ph / 2, pd / 2, M["deck"])
        f.box("PorchStep", 2.2, 0.25, 0.7, 0, 0.125, pd + 0.35, M["deck"])
        for u in (-pw / 2 + 0.2, pw / 2 - 0.2):
            f.box("PorchPost", 0.25, 3.2, 0.25, u, ph + 1.6, pd - 0.2, M["white"])
            f.box("PorchRail", 0.12, 0.12, pd - 0.4, u, ph + 1.0, pd / 2, M["white"])
        f.box("PorchRoof", pw + 0.6, 0.25, pd + 0.4, 0, ph + 3.3, pd / 2, M["tile"][col % len(M["tile"])])
        f.box("Doormat", 1.4, 0.04, 0.8, 0, ph + 0.02, 0.6, M["awn"][2])
        f.box("Mailbox", 0.5, 0.6, 0.8, pw / 2 + 1.2, 1.3, pd + 0.6, M["shutter"][0])
        f.box("MailPost", 0.15, 1.0, 0.15, pw / 2 + 1.2, 0.5, pd + 0.6, M["wood"])
        planter(*f.p(-pw / 2 - 1.0, 0, pd - 0.5)[::2], col)
    # roof: stepped terracotta tiles (Roblox-blocky hip roof), or a flat roof terrace
    tm = M["tile"][rng.randrange(len(M["tile"]))]
    top = h + 0.2
    if roof == "tile":
        for s in range(4):
            sw_, sd_ = w + 0.8 - s * (w * 0.22), d + 0.8 - s * (d * 0.22)
            f.box("RoofTile", max(sw_, 0.8), 0.55, max(sd_, 0.8), 0, h + 0.45 + s * 0.55, -d / 2, tm)
            if s == 0:
                f.box("RoofEave", sw_ + 0.1, 0.12, sd_ + 0.1, 0, h + 0.2, -d / 2, M["trim"])
        top = h + 0.45 + 3 * 0.55 + 0.28
        if SNOW[0]:
            for s in range(4):
                sw_, sd_ = w + 0.8 - s * (w * 0.22), d + 0.8 - s * (d * 0.22)
                f.box("RoofSnow", max(sw_ - 0.2, 0.6), 0.2, max(sd_ - 0.2, 0.6), 0, h + 0.8 + s * 0.55, -d / 2, M["snow"])
        if rng.random() < 0.6:
            f.box("Chimney", 1.0, 2.2, 1.0, w / 4, h + 1.6, -d * 0.7, M["stucco"][(col + 2) % len(M["stucco"])])
    else:
        f.box("Parapet", w + 0.2, 0.9, 0.3, 0, h + 0.45, 0.0, M["trim"])
        f.box("Parapet", w + 0.2, 0.9, 0.3, 0, h + 0.45, -d, M["trim"])
        f.box("Parapet", 0.3, 0.9, d, -w / 2, h + 0.45, -d / 2, M["trim"])
        f.box("Parapet", 0.3, 0.9, d, w / 2, h + 0.45, -d / 2, M["trim"])
        f.box("RoofDeck", w - 0.4, 0.12, d - 0.4, 0, h + 0.06, -d / 2, M["deck"])
        if SNOW[0]:
            f.box("RoofSnow", w - 0.5, 0.3, d - 0.5, 0, h + 0.25, -d / 2, M["snow"])
        planter(*f.p(-w / 2 + 1.2, 0, -d + 1.2)[::2], col)
    # icicles along the front eave in the snow variant
    if SNOW[0]:
        for i in range(int(w / 0.9)):
            px, py, pz = f.p(-w / 2 + 0.45 + i * 0.9, h - 0.2, 0.15)
            C("Icicle", 0.1, 0.6 + 0.5 * ((i * 7) % 3) / 2, (px, py - 0.3, pz), M["ice"], segs=5, r2=0.0)
    ROOFS.append({"name": ident or name, "front": [x, base_y, z], "yaw": yaw, "w": w, "d": d, "h": h, "top": base_y + top, "flat": roof != "tile"})
    return f, h, d


def row(x0, x1, z, yaw, rng, base_y=0.0, floors=(2, 3), skip=(), name="House", shop_p=0.0):
    """A row of houses with small gaps along x (fronts on z)."""
    x = x0
    while x < x1 - 6:
        w = rng.choice([7.0, 8.0, 9.0, 10.0])
        if any(a <= x + w / 2 <= b for a, b in skip):
            x += w + 1.0
            continue
        house(x + w / 2, z, yaw, w, rng.choice(floors), rng, base_y=base_y, roof=rng.choice(["tile", "tile", "tile", "flat"]),
              shop=rng.random() < shop_p, name=name)
        x += w + rng.choice([0.6, 1.2, 2.0])


# ================================================================== landmarks
def school():
    S_ = CFG["layout"]["school"]
    x, z, w = S_["x"], S_["z"], S_["w"]
    d, h = 18.0, 10.0
    f = Frame(x, 0, z, 180)  # front faces -z (towards the plaza and the sea)
    wall = mat("school_wall", CFG["palette"]["school"], 0.8)
    f.box("School", w, h, d, 0, h / 2, -d / 2, wall)
    f.box("SchoolPlinth", w + 0.3, 0.8, d + 0.3, 0, 0.4, -d / 2, M["stone"])
    f.box("SchoolCornice", w + 0.8, 0.5, d + 0.8, 0, h, -d / 2, M["trim"])
    roofm = mat("school_roof", CFG["palette"]["school_roof"], 0.6)
    for s in range(3):
        f.box("SchoolRoof", w + 0.8 - s * 4, 0.7, d + 0.8 - s * 5, 0, h + 0.55 + s * 0.7, -d / 2, roofm)
        if SNOW[0]:
            f.box("RoofSnow", w + 0.4 - s * 4, 0.2, d + 0.4 - s * 5, 0, h + 0.98 + s * 0.7, -d / 2, M["snow"])
    for k in range(2):
        for i in range(10):
            u = -w / 2 + 2.5 + i * (w - 5) / 9
            if k == 0 and abs(u) < 4:
                continue
            f.box("SchoolWin", 1.8, 2.4, 0.15, u, 2.4 + k * 4.4, 0.05, M["glass"])
            f.box("SchoolWinFrame", 2.1, 0.2, 0.3, u, 1.1 + k * 4.4, 0.1, M["trim"])
    # front steps + double doors under a portico with columns
    f.box("Steps", 10, 0.3, 3.0, 0, 0.15, 1.5, M["stone"])
    f.box("Steps", 8, 0.3, 2.0, 0, 0.45, 1.0, M["stone"])
    f.box("Portico", 10, 0.6, 4.0, 0, 5.2, 1.6, M["trim"])
    for u in (-4.2, -1.6, 1.6, 4.2):
        f.cyl("Column", 0.35, 4.6, u, 2.9, 3.2, M["white"], segs=10)
    f.box("SchoolDoor", 2.0, 3.6, 0.15, -1.05, 2.4, 0.08, M["shutter"][1])
    f.box("SchoolDoor", 2.0, 3.6, 0.15, 1.05, 2.4, 0.08, M["shutter"][1])
    # clock tower with a weathervane fish
    tx, tz = f.p(0, 0, -d / 2)[0], f.p(0, 0, -d / 2)[2]
    th = 26.0
    B("ClockTower", (5.4, th, 5.4), (tx, th / 2, tz), wall)
    B("TowerBand", (5.8, 0.4, 5.8), (tx, h + 2, tz), M["trim"])
    B("TowerTop", (6.2, 0.6, 6.2), (tx, th, tz), M["trim"])
    for s in range(4):
        B("TowerRoof", (5.8 - s * 1.4, 1.0, 5.8 - s * 1.4), (tx, th + 0.8 + s * 1.0, tz), roofm)
    B("Belfry", (3.4, 2.4, 3.4), (tx, th - 2.2, tz), M["black"])
    for (ox, oz, ry) in ((0, -2.76, 0), (0, 2.76, 180)):  # clock faces front + back: hands + 12 tick marks, no numbers
        C("ClockFace", 1.9, 0.2, (tx + ox, th - 6, tz + oz), M["clock"], segs=24, axis="Z")
        C("ClockRim", 2.05, 0.15, (tx + ox, th - 6, tz + oz * 1.01), M["gold"], segs=24, axis="Z")
        sgn = -1 if oz < 0 else 1
        for i in range(12):
            a = i * math.pi / 6
            B("ClockTick", (0.14, 0.35, 0.08), (tx + ox + math.sin(a) * 1.55, th - 6 + math.cos(a) * 1.55, tz + oz + sgn * 0.12), M["black"],
              rotY=0)
        B("HourHand", (0.16, 0.95, 0.08), (tx + ox, th - 6 + 0.45, tz + oz + sgn * 0.16), M["black"])
        B("MinHand", (1.25, 0.12, 0.08), (tx + ox + 0.6, th - 6, tz + oz + sgn * 0.18), M["black"])
    vy = th + 5.0
    C("VaneRod", 0.07, 2.4, (tx, vy, tz), M["gold"], segs=6)
    S("VaneFish", 0.55, (tx, vy + 1.1, tz), M["gold"], segs=10, scale=(2.0, 0.8, 0.25))
    box("VaneTail", (0.2, 0.7, 0.9), T(tx - 1.3, vy + 1.1, tz), M["gold"], None, bevel=0.0, rot=(45, 0, 0))
    A["school"] = {"door": list(f.p(0, 0, 3.6)), "front_z": z, "x": x, "tower": [tx, th, tz], "clock": [tx, th - 6, tz - 2.8]}


def fountain(x, z):
    C("FountainBasin", 4.2, 0.9, (x, 0.45, z), M["stone"], segs=24)
    C("FountainWater", 3.8, 0.1, (x, 0.86, z), M["ice"] if SNOW[0] else M["pool_water"], segs=24)
    C("FountainColumn", 0.6, 2.6, (x, 1.6, z), M["stone"], segs=12)
    C("FountainBowl", 1.7, 0.4, (x, 2.9, z), M["stone"], segs=16, r2=1.0)
    if SNOW[0]:  # frozen mid-splash: ice spikes, a frozen arc ring, icicles off the bowl
        for i in range(8):
            a = i * math.pi / 4
            C("IceSplash", 0.22, 2.4, (x + math.cos(a) * 1.0, 3.6, z + math.sin(a) * 1.0), M["ice"], segs=5, r2=0.04)
            C("Icicle", 0.12, 0.9, (x + math.cos(a) * 1.55, 2.4, z + math.sin(a) * 1.55), M["ice"], segs=5, r2=0.0)
        C("IceSpout", 0.35, 3.0, (x, 4.3, z), M["ice"], segs=6, r2=0.08)
        S("IceCap", 1.3, (x, 3.2, z), M["snow"], segs=10, scale=(1, 0.3, 1))
    else:
        C("Spout", 0.18, 1.6, (x, 3.8, z), M["pool_water"], segs=8, r2=0.05)
        for i in range(8):
            a = i * math.pi / 4
            S("Splash", 0.22, (x + math.cos(a) * 1.9, 1.05, z + math.sin(a) * 1.9), M["foam"], segs=6)
    A["fountain"] = [x, 0, z]


def pool():
    P_ = CFG["layout"]["pool"]
    x0, x1, z0, z1 = P_["area"]
    wall_h = 1.0
    B("PoolDeck", (x1 - x0 + 6, 0.1, z1 - z0 + 6), ((x0 + x1) / 2, UP - 0.04, (z0 + z1) / 2), M["pool_tile"])
    for (cx, cz, sx, sz) in (((x0 + x1) / 2, z0, x1 - x0 + 1.2, 0.6), ((x0 + x1) / 2, z1, x1 - x0 + 1.2, 0.6),
                             (x0, (z0 + z1) / 2, 0.6, z1 - z0), (x1, (z0 + z1) / 2, 0.6, z1 - z0)):
        B("PoolWall", (sx, wall_h + 0.2, sz), (cx, (wall_h + 0.2) / 2, cz), M["pool_tile"])
        B("PoolCoping", (sx + 0.2, 0.15, sz + 0.2), (cx, wall_h + 0.25, cz), M["white"])
    B("PoolWater", (x1 - x0 - 0.6, 0.1, z1 - z0 - 0.6), ((x0 + x1) / 2, P_["water_y"] - 0.05, (z0 + z1) / 2), M["ice"] if SNOW[0] else M["pool_water"])
    for k in range(1, 4):  # lane ropes (floats) across the pool
        zz = z0 + k * (z1 - z0) / 4
        for i in range(int((x1 - x0) / 1.2)):
            S("LaneFloat", 0.18, (x0 + 0.8 + i * 1.2, P_["water_y"] + 0.05, zz), M["red"] if i % 2 else M["white"], segs=6)
    # ladder, lifeguard chair, diving board, loungers with umbrellas
    for dz in (-0.5, 0.5):
        B("Ladder", (0.1, 1.8, 0.1), (x1 - 1.0, 1.2, z0 + 3 + dz), M["metal"])
    B("GuardSeat", (1.4, 0.2, 1.2), (x0 - 1.8, 3.2, (z0 + z1) / 2), M["white"])
    for dx in (-0.6, 0.6):
        for dz in (-0.5, 0.5):
            B("GuardLeg", (0.15, 3.2, 0.15), (x0 - 1.8 + dx, 1.6, (z0 + z1) / 2 + dz), M["white"])
    B("DiveBoard", (1.2, 0.18, 4.5), ((x0 + x1) / 2, 1.6, z1 + 0.8), M["white"])
    B("DiveBase", (1.4, 1.5, 1.2), ((x0 + x1) / 2, 0.75, z1 + 2.8), M["stone"])
    for i in range(4):
        lx = x0 + 2 + i * (x1 - x0 - 4) / 3
        B("Lounger", (1.2, 0.4, 3.4), (lx, 0.45, z0 - 3.0), M["white"])
        if i % 2 == 0:
            beach_umbrella(lx + 1.4, z0 - 3.5, i + 2)
    A["pool"] = {"area": P_["area"], "water_y": P_["water_y"]}


def playground():
    P_ = CFG["layout"]["playground"]
    x0, x1, z0, z1 = P_["area"]
    B("PlayFloor", (x1 - x0, 0.1, z1 - z0), ((x0 + x1) / 2, UP - 0.03, (z0 + z1) / 2), M["rubber"])
    # slide tower
    sx, sz = x1 - 5, z0 + 5
    for dx in (-1.2, 1.2):
        for dz in (-1.2, 1.2):
            B("SlidePost", (0.3, 4.6, 0.3), (sx + dx, 2.3, sz + dz), M["red"])
    B("SlideDeck", (2.8, 0.25, 2.8), (sx, 3.0, sz), M["deck"])
    B("SlideRoof", (3.2, 0.4, 3.2), (sx, 4.8, sz), M["awn"][1])
    box("Slide", (5.2, 1.3, 0.2), T(sx - 3.2, 1.55, sz), M["awn"][3], None, bevel=0.0, rot=(0, -33, 0))
    # swings
    wx, wz = x0 + 5, z1 - 5
    for dx in (-3.5, 3.5):
        for dz in (-1.0, 1.0):
            B("SwingLeg", (0.25, 5.0, 0.25), (wx + dx, 2.5, wz + dz * 0.9), M["iron"])
    B("SwingBar", (7.4, 0.3, 0.3), (wx, 5.0, wz), M["iron"])
    for dx in (-1.6, 1.6):
        for dd in (-0.35, 0.35):
            B("SwingChain", (0.05, 3.2, 0.05), (wx + dx + dd, 3.3, wz), M["metal"])
        B("SwingSeat", (1.0, 0.12, 0.5), (wx + dx, 1.7, wz), M["awn"][0])
    # sandbox + low fence
    B("Sandbox", (4.0, 0.5, 4.0), (x0 + 5, 0.25, z0 + 5), M["wood"])
    B("SandboxSand", (3.6, 0.1, 3.6), (x0 + 5, 0.5, z0 + 5), M["sand"])
    for i in range(int((x1 - x0) / 2)):
        B("FencePost", (0.15, 1.0, 0.15), (x0 + i * 2, 0.5, z0), M["white"])
        B("FencePost", (0.15, 1.0, 0.15), (x0 + i * 2, 0.5, z1), M["white"])
    for z in (z0, z1):
        B("FenceRail", (x1 - x0, 0.12, 0.12), ((x0 + x1) / 2, 0.9, z), M["white"])
    A["playground"] = {"area": P_["area"], "gym_spot": [(x0 + x1) / 2, 0, (z0 + z1) / 2]}


def court():
    P_ = CFG["layout"]["court"]
    x0, x1, z0, z1 = P_["area"]
    B("Court", (x1 - x0, 0.1, z1 - z0), ((x0 + x1) / 2, UP - 0.02, (z0 + z1) / 2), M["court"])
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    B("CourtLine", (x1 - x0 - 2, 0.02, 0.2), (xm, UP + 0.04, zm), M["line"])
    for z in (z0 + 1, z1 - 1):
        B("CourtLine", (x1 - x0 - 2, 0.02, 0.2), (xm, UP + 0.04, z), M["line"])
    for x in (x0 + 1, x1 - 1):
        B("CourtLine", (0.2, 0.02, z1 - z0 - 2), (x, UP + 0.04, zm), M["line"])
    C("CourtCircle", 3.0, 0.03, (xm, UP + 0.03, zm), M["line"], segs=24)
    C("CourtCircleIn", 2.8, 0.04, (xm, UP + 0.04, zm), M["court"], segs=24)
    for i in range(int((x1 - x0) / 3) + 1):  # tall mesh fence (posts + rails), the camera side left open
        x = x0 + i * 3
        B("CourtPost", (0.18, 4.5, 0.18), (x, 2.25, z1), M["metal"])
    for y in (1.5, 3.0, 4.4):
        B("CourtRail", (x1 - x0, 0.1, 0.1), (xm, y, z1), M["metal"])
    for x in (x0, x1):
        for i in range(int((z1 - z0) / 3) + 1):
            B("CourtPost", (0.18, 4.5, 0.18), (x, 2.25, z0 + i * 3), M["metal"])
        for y in (1.5, 3.0, 4.4):
            B("CourtRail", (0.1, 0.1, z1 - z0), (x, y, zm), M["metal"])
    A["court"] = {"area": P_["area"], "center": [xm, 0, zm]}


def boardwalk_life():
    """Cafe kiosk with tables, a forecast TV (icon only), ice-cream cart, benches, lamps, string lights, bins."""
    L = CFG["layout"]
    BZ, WZ = L["beach_z"], L["boardwalk_z"]
    cafe = L["cafe"]
    cx, cz = cafe["x"], (BZ + WZ) / 2 + 1.5
    f = Frame(cx, 0, WZ - 0.2, 180)  # kiosk on the inland edge, counter facing the sea (-z)
    f.box("Kiosk", 8.0, 4.0, 4.5, 0, 2.0, -2.25, M["stucco"][3])
    f.box("KioskCounter", 7.0, 1.2, 0.8, 0, 1.4, 0.3, M["wood"])
    f.box("KioskOpening", 6.4, 1.6, 0.1, 0, 2.9, 0.02, M["glass_dark"])
    for s in range(5):
        f.box("KioskAwning", 8.6, 0.12, 0.45, 0, 4.3 - s * 0.18, 0.2 + s * 0.45, M["awn"][0] if s % 2 == 0 else M["white"])
    f.box("KioskRoof", 8.4, 0.4, 4.9, 0, 4.2, -2.25, M["tile"][0])
    if SNOW[0]:
        f.box("RoofSnow", 8.2, 0.3, 4.7, 0, 4.55, -2.25, M["snow"])
    # forecast TV on a pole: blank blue screen with a little cloud icon (easter egg), no text
    tvx, tvz = cx + 6.0, WZ - 1.0
    B("TVPole", (0.2, 4.2, 0.2), (tvx, 2.1, tvz), M["iron"])
    B("TVFrame", (3.2, 2.0, 0.3), (tvx, 4.4, tvz), M["black"])
    B("TVScreen", (2.9, 1.7, 0.1), (tvx, 4.4, tvz - 0.17), M["screen"])
    for dx, dy, r in ((-0.3, 0.0, 0.32), (0.15, 0.12, 0.4), (0.55, -0.02, 0.28)):
        S("TVCloud", r, (tvx + dx, 4.45 + dy, tvz - 0.25), M["white"], segs=8, scale=(1, 0.8, 0.3))
    for dx in (-0.2, 0.2, 0.6):
        B("TVDrop", (0.1, 0.25, 0.05), (tvx + dx, 3.95, tvz - 0.25), M["white"])
    A["tv"] = [tvx, 4.4, tvz]
    # cafe tables with little umbrellas
    for i, (dx, dz) in enumerate(((-6, 3.5), (-2, 4.5), (2.5, 3.8), (-4, 6.5))):
        tx, tz = cx + dx, WZ - dz
        C("CafeTable", 0.9, 0.12, (tx, 1.2, tz), M["white"], segs=12)
        C("CafeLeg", 0.1, 1.2, (tx, 0.6, tz), M["iron"], segs=6)
        for a in (0, math.pi):
            B("CafeStool", (0.7, 0.8, 0.7), (tx + math.cos(a) * 1.3, 0.4, tz + math.sin(a) * 0.4), M["wood"])
        C("CafeUmbPole", 0.06, 2.6, (tx, 2.4, tz), M["white"], segs=6)
        C("CafeUmb", 1.6, 0.6, (tx, 3.6, tz), M["umb"][i % len(M["umb"])], segs=8, r2=0.15)
        if SNOW[0]:
            C("UmbSnow", 1.2, 0.3, (tx, 3.85, tz), M["snow"], segs=8, r2=0.2)
    A["cafe"] = {"kiosk": [cx, 0, WZ - 0.2], "tables": [[cx - 6, 0, WZ - 3.5], [cx - 2, 0, WZ - 4.5], [cx + 2.5, 0, WZ - 3.8]]}
    # ice-cream cart
    ix, iz = L["icecream_x"], WZ - 3
    B("CartBody", (3.2, 1.6, 1.6), (ix, 1.3, iz), M["white"], bevel=0.1)
    B("CartTrim", (3.25, 0.3, 1.65), (ix, 1.6, iz), M["awn"][1])
    for dx in (-1.1, 1.1):
        C("CartWheel", 0.5, 0.25, (ix + dx, 0.5, iz + 0.85), M["black"], segs=12, axis="Z")
    C("CartUmbPole", 0.06, 2.2, (ix, 3.2, iz), M["white"], segs=6)
    C("CartUmb", 1.9, 0.7, (ix, 4.2, iz), M["umb"][2], segs=8, r2=0.2)
    for k, dx in enumerate((-0.8, 0.0, 0.8)):
        C("Cone", 0.22, 0.6, (ix + dx, 2.4, iz), M["cone"], segs=8, r2=0.03)
        S("Scoop", 0.27, (ix + dx, 2.75, iz), M["scoop"][k], segs=8)
    # benches facing the sea, lamps with string lights between them, bins
    xw = L["x_half"]
    for x in range(int(-xw) + 10, int(L["stadium"]["x"][0]) - 6, 18):
        if abs(x - cx) < 11 or abs(x - ix) < 4:
            continue
        bench(x, WZ - 1.2, 180)
    lamps = []
    for x in range(int(-xw) + 4, int(xw) - 4, 16):
        if L["stadium"]["x"][0] - 2 < x < L["stadium"]["x"][1] + 2:
            continue
        lamp_post(x, WZ - 0.4)
        lamps.append([x, 6.3, WZ - 0.4])
    for a, b in zip(lamps, lamps[1:]):
        if b[0] - a[0] < 17:
            string_lights(a, b, 10, 0.9)
    # palm promenade
    PZ = L["promenade_z"]
    for x in range(int(-xw) + 6, int(xw) - 4, 12):
        if L["stadium"]["x"][0] - 4 < x < L["stadium"]["x"][1] + 4 or abs(x - cx) < 6:
            continue
        palm(x + R.uniform(-1.5, 1.5), (WZ + PZ) / 2 + R.uniform(-1, 1))


def beach():
    L = CFG["layout"]
    SZ, BZ = L["shore_z"], L["beach_z"]
    x1 = L["stadium"]["x"][0] - 4
    k = 0
    for x in range(int(-L["x_half"]) + 8, int(x1), 9):
        z = SZ + 7 + (k % 3) * 4.5 + R.uniform(-1, 1)
        if abs(x - L["beach_spot"][0]) < 5 and abs(z - L["beach_spot"][2]) < 6:
            k += 1
            continue
        if k % 2 == 0:
            beach_umbrella(x, z, k)
        towel(x + 2.0, z + 0.8, k, R.uniform(-15, 15))
        k += 1
    # the hero spot (Benji's umbrella, beach shot + the snowman a year later): an umbrella and two towels kept clear
    hx, _, hz = L["beach_spot"]
    beach_umbrella(hx, hz - 1.5, 0)
    towel(hx - 2.2, hz + 1.0, 1)
    towel(hx + 2.4, hz + 1.0, 3)
    A["beach_spot"] = L["beach_spot"]
    # lifeguard tower, sandcastles, a beach ball, the pier with posts, a lighthouse on a rock, sailboats, buoys
    gx = L["lifeguard_x"]
    for dx in (-1, 1):
        for dz in (-1, 1):
            B("LGLeg", (0.25, 4.0, 0.25), (gx + dx, 2.0, SZ + 12 + dz), M["white"])
    B("LGHut", (3.0, 2.2, 3.0), (gx, 5.1, SZ + 12), M["red"])
    B("LGRoof", (3.6, 0.3, 3.6), (gx, 6.4, SZ + 12), M["white"])
    box("LGRamp", (0.8, 5.0, 0.15), T(gx, 2.0, SZ + 15.2), M["deck"], None, bevel=0.0, rot=(-50, 0, 0))
    for i, x in enumerate((-30, 18, 52)):
        z = SZ + 4 + i
        B("Castle", (1.6, 1.0, 1.6), (x, 0.5, z), M["sand"])
        for dx in (-0.6, 0.6):
            C("CastleTower", 0.4, 1.6, (x + dx, 0.8, z + 0.6), M["sand"], segs=8)
    px = L["pier_x"]
    B("PierDeck", (6, 0.4, 70), (px, 1.5, SZ - 34), M["deck"])
    for z in range(int(SZ) + 2, int(SZ) - 70, -6):
        for dx in (-2.6, 2.6):
            C("PierPost", 0.3, 3.2, (px + dx, 0.2, z), M["wood"], segs=8)
        B("PierRail", (0.15, 1.0, 6), (px - 2.9, 2.2, z - 3), M["white"])
        B("PierRail", (0.15, 1.0, 6), (px + 2.9, 2.2, z - 3), M["white"])
    box("PierRamp", (6, 6.0, 0.3), T(px, 0.8, SZ + 1.5), M["deck"], None, bevel=0.0, rot=(-14, 0, 0))
    lx, lz = L["lighthouse"]
    C("Rock", 9, 3, (lx, 0.6, lz), M["rock"], segs=9, r2=6)
    for k in range(7):
        C("Lighthouse", 2.6 - k * 0.15, 3.2, (lx, 2.1 + 1.6 + k * 3.2, lz), M["white"] if k % 2 == 0 else M["red"], segs=16)
    C("LHGallery", 2.4, 0.4, (lx, 25.6, lz), M["black"], segs=16)
    C("LHLamp", 1.4, 2.2, (lx, 27.0, lz), M["lamp"], segs=12)
    C("LHCap", 1.8, 1.6, (lx, 28.9, lz), M["red"], segs=12, r2=0.2)
    for i, (bx, bz) in enumerate(L["sailboats"]):
        B("Hull", (2.6, 1.2, 7.0), (bx, 0.4, bz), M["hull"][i % len(M["hull"])], bevel=0.3)
        B("Mast", (0.18, 9.0, 0.18), (bx, 5.0, bz), M["wood"])
        tri("Sail", 4.0, 7.5, 0.1, T(bx, 9.4, bz - 2.2), M["sail"], None, rot=(0, 0, 90))
    for i in range(8):
        x = -80 + i * 22
        S("Buoy", 0.6, (x, 0.3, SZ - 26 - (i % 3) * 7), M["red"] if i % 2 else M["white"], segs=8)
    for x, z, w, h in ((180, -340, 160, 40), (-220, -380, 220, 55), (30, -470, 260, 70)):  # far headlands
        S("Headland", 1.0, (x, -h * 0.25, z), M["land"], segs=16, scale=(w / 2, h, 30))


def stadium():
    """Power Day stadium on the waterfront: a stage with the bay behind it, bleachers on three sides, pennants, a screen."""
    St = CFG["layout"]["stadium"]
    x0, x1 = St["x"]
    z0, z1 = St["z"]
    xm = (x0 + x1) / 2
    B("Field", (x1 - x0, 0.1, z1 - z0), (xm, UP - 0.02, (z0 + z1) / 2), M["turf"])
    # stage at the sea end
    sz = z0 + 6
    B("Stage", (24, 1.6, 9), (xm, 0.8, sz), M["deck"])
    B("StageSkirt", (24.2, 1.5, 0.2), (xm, 0.75, sz + 4.55), M["awn"][4])
    for dx in (-5, 0, 5):
        B("StageStep", (3.0, 0.5, 1.0), (xm + dx, 0.25, sz + 5.0), M["deck"])
    for dx in (-12, 12):
        B("Truss", (0.6, 12, 0.6), (xm + dx, 6, sz - 3.5), M["metal"])
    B("TrussTop", (24.6, 0.6, 0.6), (xm, 12, sz - 3.5), M["metal"])
    for i in range(9):  # spotlights along the truss
        C("Spot", 0.35, 0.7, (xm - 10 + i * 2.5, 11.4, sz - 3.2), M["black"], segs=8)
        C("SpotLens", 0.28, 0.05, (xm - 10 + i * 2.5, 11.05, sz - 3.2), M["lamp"], segs=8)
    # big screen on the left of the stage: blank sky blue with a cloud icon (the FORECAST easter egg), no text
    scx = x0 + 6
    B("ScreenLeg", (0.5, 8, 0.5), (scx, 4, sz - 1), M["metal"])
    B("ScreenFrame", (9.0, 5.4, 0.5), (scx, 10, sz - 1), M["black"])
    B("Screen", (8.4, 4.8, 0.1), (scx, 10, sz - 0.72), M["screen"])
    for dx, dy, r in ((-1.0, 0.0, 0.9), (0.4, 0.4, 1.1), (1.5, -0.1, 0.8)):
        S("ScreenCloud", r, (scx + dx, 10.2 + dy, sz - 0.6), M["white"], segs=8, scale=(1, 0.75, 0.25))
    A["stadium"] = {"stage": [xm, 1.6, sz], "stage_front_z": sz + 4.5, "field": [xm, 0, (z0 + z1) / 2], "screen": [scx, 10, sz - 0.7]}
    # bleachers: back stand (facing the sea) + two side stands
    nrow = 8
    for r_ in range(nrow):
        y, dz = 0.6 + r_ * 0.9, r_ * 1.4
        B("Bleacher", (x1 - x0 - 8, 0.9, 1.4), (xm, y - 0.45 + 0.45, z1 - 4 + dz), M["seat"][r_ % len(M["seat"])])
        B("BleacherRiser", (x1 - x0 - 8, y + 0.45, 0.2), (xm, (y + 0.45) / 2, z1 - 4 + dz + 0.7), M["stone"])
        for sx, xe in ((-1, x0), (1, x1)):
            B("SideBleacher", (1.4, 0.9, z1 - z0 - 22), (xe - sx * (2 + r_ * 1.4) + sx * 0.0 - sx * 0.0, y, (z0 + z1) / 2 + 6),
              M["seat"][(r_ + 2) % len(M["seat"])])
    A["stadium"]["stands_y"] = [0.6 + r_ * 0.9 + 0.45 for r_ in range(nrow)]
    A["stadium"]["back_row_z"] = [z1 - 4 + r_ * 1.4 for r_ in range(nrow)]
    # pennant strings over the field
    for k in range(3):
        zz = z0 + 14 + k * 8
        for i in range(16):
            tri("Pennant", 1.0, 1.3, 0.05, T(x0 + 4 + i * (x1 - x0 - 8) / 15, 13.5 - 1.0 * math.sin(math.pi * i / 15), zz),
                M["awn"][i % len(M["awn"])], None)
    for x in (x0 + 1, x1 - 1):
        B("FlagPole", (0.25, 15, 0.25), (x, 7.5, z0 + 14), M["metal"])


def terraces():
    """The hill: retaining walls stepping up, a row of houses on each terrace, stairs, a funicular, trees, far hills."""
    L = CFG["layout"]
    rng = random.Random(CFG["seed"] + 5)
    xw = L["x_half"]
    for i, t in enumerate(L["terraces"]):
        z, y = t["z"], t["y"]
        B("TerraceWall", (2 * xw + 80, y, 1.2), (0, y / 2, z), M["stone"])
        B("TerraceTop", (2 * xw + 80, 0.12, 30), (0, y + 0.06, z + 15), M["land"])
        B("TerraceRail", (2 * xw + 80, 0.15, 0.15), (0, y + 1.0, z - 0.4), M["white"])
        row(-xw - 30, xw + 30, z + 8 + i * 0.5, 180, rng, base_y=y, floors=(2, 3), skip=[(L["funicular_x"] - 4, L["funicular_x"] + 4),
                                                                                    (L["stairs_x"] - 3, L["stairs_x"] + 3)])
        for x in range(int(-xw) - 20, int(xw) + 20, 26):
            round_tree(x + rng.uniform(-4, 4), z + 24, rng.uniform(0.9, 1.3), base_y=y)
    # funicular: inclined track from the town up the terraces + a little car
    fx = L["funicular_x"]
    zt, yt = L["terraces"][-1]["z"] + 4, L["terraces"][-1]["y"]
    zb = L["terraces"][0]["z"] - 12
    ln = math.hypot(zt - zb, yt)
    ang = math.degrees(math.atan2(yt, zt - zb))
    for dx in (-1.1, 1.1):
        box("FuniRail", (0.2, ln, 0.25), T(fx + dx, yt / 2 + 0.3, (zb + zt) / 2), M["metal"], None, bevel=0.0, rot=(ang, 0, 0))
    box("FuniBed", (3.2, ln, 0.3), T(fx, yt / 2, (zb + zt) / 2), M["stone"], None, bevel=0.0, rot=(ang, 0, 0))
    u = 0.35
    cz, cy = zb + (zt - zb) * u, yt * u
    car = mat("funicular_car", CFG["palette"]["funicular"], 0.5)
    box("FuniCar", (3.0, 4.6, 3.4), T(fx, cy + 2.2, cz), car, None, bevel=0.2, rot=(ang * 0.0, 0, 0))
    box("FuniWin", (3.05, 3.6, 1.4), T(fx, cy + 2.8, cz), M["glass"], None, bevel=0.0)
    # stairs: a straight run of steps up each wall next to the houses
    sx = L["stairs_x"]
    prev = 0.0
    for t in L["terraces"]:
        n = int((t["y"] - prev) / 0.5)
        for s in range(n):
            B("Stair", (3.0, 0.5, 0.7), (sx, prev + 0.25 + s * 0.5, t["z"] - 0.6 - (n - s) * 0.7), M["stone"])
        B("StairWall", (0.4, t["y"] - prev + 1.0, n * 0.7), (sx + 1.7, (t["y"] + prev) / 2, t["z"] - 0.6 - n * 0.35), M["stone"])
        prev = t["y"]
    # far green hills with a few blobby trees on top
    for x, z, w, h in ((-180, 260, 260, 60), (60, 300, 320, 85), (260, 240, 240, 55), (-40, 360, 300, 110)):
        S("FarHill", 1.0, (x, -h * 0.3, z), M["land"], segs=18, scale=(w / 2, h, 60))
    A["terraces"] = L["terraces"]
    A["funicular"] = {"x": fx, "car": [fx, cy, cz], "bottom": [fx, 0, zb], "top": [fx, yt, zt]}


def town():
    """Plaza with the fountain, rows of houses and shops round the square, Shell Lane with Benji's house, the pool,
    the playground, the dodgeball court, the shore-road houses, lamps, planters, string lights, the town sign."""
    L = CFG["layout"]
    rng = random.Random(CFG["seed"])
    TZ = L["town_z"]
    xw = L["x_half"]
    fountain(L["fountain"][0], L["fountain"][2])
    pz0, pz1 = L["plaza"]["z"]
    px0, px1 = L["plaza"]["x"]
    B("PlazaFloor", (px1 - px0, 0.1, pz1 - pz0), ((px0 + px1) / 2, UP - 0.035, (pz0 + pz1) / 2), M["plaza"])
    for i in range(int((px1 - px0) / 4)):
        B("PlazaInlay", (0.25, 0.02, pz1 - pz0), (px0 + 2 + i * 4, UP + 0.02, (pz0 + pz1) / 2), M["cobble"])
    for x in (px0 + 3, px1 - 3):
        for z in (pz0 + 4, pz1 - 4):
            lamp_post(x, z, 5.5)
            planter(x + (2 if x < 0 else -2), z, int(x + z))
    string_lights((px0 + 3, 5.8, pz0 + 4), (px1 - 3, 5.8, pz1 - 4), 22, 1.4)
    string_lights((px1 - 3, 5.8, pz0 + 4), (px0 + 3, 5.8, pz1 - 4), 22, 1.4)
    for x in (px0 + 6, px1 - 6):
        bench(x, (pz0 + pz1) / 2, 90 if x < 0 else -90)
    # lunch yard: picnic tables in front of the school
    for i, x in enumerate((-12, -4, 4, 12)):
        z = pz1 - 5
        B("PicnicTop", (5.0, 0.2, 2.0), (x, 1.5, z), M["deck"])
        for dz in (-1.6, 1.6):
            B("PicnicSeat", (5.0, 0.15, 0.7), (x, 0.9, z + dz), M["deck"])
        for dx in (-2, 2):
            B("PicnicLeg", (0.2, 1.5, 3.6), (x + dx, 0.75, z), M["wood"])
    A["lunch_tables"] = [[x, 0, pz1 - 5] for x in (-12, -4, 4, 12)]
    # shore-road houses (fronts facing the sea) on both sides of the plaza, skipping pool / playground frontages
    row(-xw, L["pool"]["area"][0] - 4, TZ + 0.5, 180, rng, floors=(2, 3, 3), shop_p=0.5)
    row(L["playground"]["area"][1] + 4, L["stadium"]["x"][0] - 2, TZ + 0.5, 180, rng, floors=(2, 3), shop_p=0.5)
    row(L["stadium"]["x"][1] + 4, xw, TZ + 0.5, 180, rng, floors=(2, 3), shop_p=0.3)
    # Shell Lane: a cobbled lane behind the pool/playground; houses on its north side face the lane (-z)
    lz = L["shell_lane_z"]
    sx_, sw_ = L["benji_house"]["x"], 10.0
    row(-xw, sx_ - sw_ / 2 - 1.2, lz + 3, 180, rng, floors=(2, 3), skip=[])
    f, h, d = house(sx_, lz + 3, 180, sw_, 2, random.Random(CFG["seed"] + 77), roof="flat", porch=True, name="BenjiHouse", ident="benji_house")
    A["benji_house"] = {"front": [sx_, 0, lz + 3], "porch": list(f.p(0, 0.5, 1.7)), "door": list(f.p(0, 0, 0.3)), "roof_y": h + 0.12,
                        "roof_center": list(f.p(0, h + 0.12, -d / 2)), "roof_front_z": lz + 3, "depth": d}
    row(sx_ + sw_ / 2 + 1.2, px0 - 12, lz + 3, 180, rng, floors=(2, 3))
    row(px1 + 12, xw, lz + 3, 180, rng, floors=(2, 3))
    # plaza sides: shops facing the square
    for z in L["plaza"]["shops_z"]:
        house(px0 - 0.2, z, 90, 10, rng.choice((2, 3)), rng, shop=True, roof="tile")
        house(px1 + 0.2, z, -90, 10, rng.choice((2, 3)), rng, shop=True, roof="tile")
    # trees + lamps along the lane and the sidewalk
    for x in range(int(-xw) + 6, int(xw), 20):
        if not (px0 - 2 < x < px1 + 2) and abs(x - sx_) > 9:   # Benji's front yard stays open (the camera looks at his porch)
            round_tree(x, lz - 1.5, 0.85)
        lamp_post(x + 10, L["road_z"][1] + 1.2, 5.5)
    # town sign at the west end of the shore road (icon only: sun over waves, no text)
    sxx = L["town_sign_x"]
    sz = L["road_z"][1] + 2.5
    for dx in (-1.6, 1.6):
        B("SignPost", (0.25, 3.6, 0.25), (sxx + dx, 1.8, sz), M["wood"])
    B("SignBoard", (4.2, 2.4, 0.3), (sxx, 3.2, sz), M["white"])
    for side in (1, -1):  # icon on both faces: a sun over three waves
        C("SignSun", 0.6, 0.1, (sxx - 0.6, 3.6, sz + side * 0.2), M["gold"], segs=12, axis="Z")
        for k in range(3):
            B("SignWave", (3.4 - k * 0.5, 0.18, 0.1), (sxx, 2.9 - k * 0.35, sz + side * 0.2), M["screen"])
    A["town_sign"] = [sxx, 0, sz]
    A["shell_lane_z"] = lz
    A["plaza"] = L["plaza"]


def build(cfg, out_dir, variant=None):
    """Build the set (and its layout json). variant: None (summer) or "snow"."""
    CFG.clear(); CFG.update(cfg)
    A.clear()
    del ROOFS[:], PALMS[:], UMBRELLAS[:], TREES[:], LAMPS[:]
    SNOW[0] = variant == "snow"
    R.seed(cfg["seed"])
    r6.reset()
    mats()
    ground()
    beach()
    boardwalk_life()
    town()
    school()
    pool()
    playground()
    court()
    stadium()
    terraces()
    name = cfg["name"] + ("" if not variant else "_" + variant)
    r6.export(os.path.join(out_dir, f"{name}.glb"))
    lay = {"name": name, "style": "seaside", "variant": variant or "summer", "anchors": A, "roofs": ROOFS, "palms": PALMS,
           "umbrellas": UMBRELLAS, "trees": TREES, "lamps": LAMPS, "look": cfg.get("look"), "crowd": cfg.get("crowd")}
    with open(os.path.join(out_dir, f"{name}.layout.json"), "w") as f:
        json.dump(lay, f, indent=0)
    print(f"{name}: {os.path.getsize(os.path.join(out_dir, name + '.glb')) // 1024} KB, {len(ROOFS)} houses, {len(PALMS)} palms")
