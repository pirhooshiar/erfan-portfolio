"""City kit: builds a data-driven Blokko city set from a config JSON (cities/<name>.json), plus shared vehicles + props.

Run:  python blender/build_city.py cities/greywick.json            (set + vehicles + umbrella)
      python blender/build_city.py cities/greywick.json -- set      (only the set; or: car bus tram umbrella)

Writes assets/<name>.glb (the static set, merged per material at load) and assets/<name>.layout.json: every
dynamic thing web/city.js needs (lamp/neon/signal/beacon positions, steam vents, sign panels, billboard, holes in the
wet ground, lanes, walk lanes) plus the config's look / crowd / traffic sections, so one JSON drives both sides.

A new city = a new config: palette, grid, building mix (cells, floors, facades, probabilities), signage icons,
furniture cycle, skyline, look (sky, fog, weather, lights) and crowd/traffic. Modules here are the kit pieces:
street(), furniture(), lamp(), traffic_light(), tree(), bench(), building() (+ shop front, blade sign, fire escape,
balconies, AC units, rooftop()), alley(), subway(), street_life_static(), skyline(), car_body(), bus(), tram(), umbrella().

Coordinates here are THREE.JS world coords (x right, y up, z towards the default camera), converted with T().
The avenue runs along z; the camera usually looks down it towards -z.
Materials are keyed by name; web/city.js swaps many of them for code-drawn shaders:
  facade_*   -> window grid painted from world position (lit / unlit / curtains / blinds / TV glow, frames)
  asphalt, pavement -> wet ground under a planar reflection (puddles, rain ripples)
  neon_*     -> emissive tubes that flicker; shop_* lit glass; lamp, globe_*, signal_*, beacon -> emissive
No text anywhere: every sign is an icon, drawn in code on the Three.js side.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sphere  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
CFG = {}
L = {}
R = random.Random(7)


FLAT = [False]  # the set is merged per material at load anyway: skip parenting (each parent link forces a slow scene update)


def P(parent):
    return None if FLAT[0] else parent


def T(x, y, z):
    return (x, -z, y)


def B(name, size, center, m, parent, bevel=0.0, rotY=0.0):
    """Box in three.js coords: size (sx, sy, sz), center (x, y, z), optional yaw (deg) about the vertical."""
    return box(name, (size[0], size[2], size[1]), T(*center), m, P(parent), bevel=bevel, rot=(0, 0, rotY) if rotY else None)


def C(name, r, h, center, m, parent, segs=16, bevel=0.0, r2=None, axis="Y"):
    """Cylinder in three.js coords: axis 'Y' vertical (default), 'X' or 'Z' horizontal."""
    ax = {"Y": "Z", "X": "X", "Z": "Y"}[axis]
    return cyl(name, r, h, T(*center), m, P(parent), axis=ax, segs=segs, bevel=bevel, radius2=r2)


# ---------------------------------------------------------------- derived layout
def geo():
    lay = CFG["layout"]
    g = dict(ROAD=lay["road_half"], CURB=lay["road_half"] + lay["curb"])
    g["WALL"] = g["CURB"] + lay["sidewalk"]
    g["ZN"], g["ZF"] = lay["z_near"], lay["z_far"]
    g["CROSS"] = tuple(lay["cross_street"]) if lay.get("cross_street") else None
    g["ALLEY"] = lay.get("alley")
    g["PLAZA"] = tuple(lay["plaza"]["z"]) if lay.get("plaza") else None  # a car-free square across the avenue (fairs, markets)
    G = CFG["grid"]
    g["CELL"], g["FLOOR"], g["BASE"] = G["cell"], G["floor"], G["base"]
    return g


def mats():
    P, M = CFG["palette"], {}
    M["asphalt"] = mat("asphalt", P["asphalt"], 0.55)
    M["pavement"] = mat("pavement", P["pavement"], 0.6)
    M["curb"] = mat("curb", P["curb"], 0.6)
    M["concrete"] = mat("concrete", "#6b6e76", 0.7)
    M["paint"] = mat("paint_white", "#d9dbe0", 0.5)
    M["yellow"] = mat("paint_yellow", "#d8a93a", 0.5)
    M["rail"] = mat("rail_steel", "#9aa0aa", 0.3, 0.9)
    for k, c in P["facades"].items():
        M["facade_" + k] = mat("facade_" + k, c, 0.75)
    M["trim"] = mat("trim_stone", P["trim"], 0.7)
    M["trimd"] = mat("trim_dark", P["trim_dark"], 0.6)
    M["roof"] = mat("roof", P["roof"], 0.5)
    M["iron"] = mat("iron", "#24262c", 0.45, 0.6)
    M["metal"] = mat("metal", "#8b9099", 0.35, 0.7)
    M["glass"] = mat("glass_dark", "#121722", 0.08, 0.3)
    M["wood"] = mat("wood", "#5a4030", 0.7)
    M["tank"] = mat("tank_wood", "#6a5040", 0.8)
    M["leaf"] = mat("leaf", P["leaves"][0], 0.8)
    M["leaf2"] = mat("leaf2", P["leaves"][1], 0.8)
    M["trunk"] = mat("trunk", "#3a2a20", 0.8)
    M["red"] = mat("hydrant", "#b3262e", 0.5)
    M["bin"] = mat("bin_green", "#2e4a3a", 0.6)
    M["dumpster"] = mat("dumpster", "#2f5a44", 0.6)
    M["bag"] = mat("trashbag", "#15161a", 0.3)
    M["crate"] = mat("crate", "#7a5a3a", 0.8)
    M["ac"] = mat("ac_unit", "#a7abb2", 0.5, 0.3)
    M["awn"] = [mat(f"awning_{i}", c, 0.7) for i, c in enumerate(P["awnings"])]
    M["shop"] = {k: mat("shop_" + k, c, 0.3, emit=e, emit_strength=s) for k, c, e, s in
                 (("warm", "#ffcf8a", "#ffb35c", 2.2), ("cool", "#bfe6ff", "#8fd0ff", 2.0), ("pink", "#ffc0e0", "#ff7ac0", 2.0),
                  ("green", "#c8ffd8", "#7affb0", 1.8))}
    M["lamp"] = mat("lamp", "#ffe2b0", 0.3, emit="#ffc77a", emit_strength=8.0)
    M["neon"] = {k: mat("neon_" + k, c, 0.3, emit=c, emit_strength=7.0) for k, c in P["neon"].items()}
    M["globe"] = mat("globe_green", "#9dffc0", 0.3, emit="#4dff9a", emit_strength=5.0)
    M["sig"] = {k: mat("signal_" + k, c, 0.3, emit=c, emit_strength=9.0) for k, c in (("red", "#ff2a2a"), ("green", "#2aff8a"), ("amber", "#ffb02a"))}
    M["sigoff"] = mat("signal_off", "#1a1b20", 0.4)
    M["beacon"] = mat("beacon", "#ff3030", 0.3, emit="#ff2020", emit_strength=8.0)
    M["frame"] = mat("sign_frame", "#18191e", 0.5, 0.4)
    return M


# ---------------------------------------------------------------- street
def street(root, M, g):
    ROAD, CURB, WALL, ZN, ZF, CROSS = g["ROAD"], g["CURB"], g["WALL"], g["ZN"], g["ZF"], g["CROSS"]
    lay = CFG["layout"]
    zc, zl = (ZN + ZF) / 2, ZN - ZF
    PL = g["PLAZA"]
    cut = lambda spans: [(a, b) for z0, z1 in spans for a, b in ((z0, min(z1, PL[0])), (max(z0, PL[1]), z1)) if b - a > 0.01] if PL else spans  # noqa: E731
    for z0, z1 in cut([(ZF, ZN)]):
        B("Road", (2 * ROAD, 0.2, z1 - z0), (0, -0.1, (z0 + z1) / 2), M["asphalt"], root)
    if PL:  # the square: one paved floor wall to wall, bollards where the road meets it
        B("Plaza", (2 * WALL, 0.2, PL[1] - PL[0]), (0, -0.1, sum(PL) / 2), M["pavement"], root)
        for zb in PL:
            for k in range(9):
                x = -ROAD + 1 + k * (2 * ROAD - 2) / 8
                C("Bollard", 0.28, 1.2, (x, 0.6, zb), M["iron"], root, segs=10, bevel=0.06)
                C("BollardBand", 0.3, 0.14, (x, 0.95, zb), M["yellow"], root, segs=10)
    if CROSS:
        for sx in (-1, 1):
            B("CrossRoad", (120, 0.2, CROSS[1] - CROSS[0]), (sx * (ROAD + 60), -0.1, (CROSS[0] + CROSS[1]) / 2), M["asphalt"], root)
    sub = lay.get("subway")
    hole = (sub["x"][0], sub["x"][1], sub["z"][0], sub["z"][1]) if sub else None
    if hole:
        L["holes"].append(list(hole))
    spans = cut([(CROSS[1], ZN), (ZF, CROSS[0])] if CROSS else [(ZF, ZN)])
    for sx in (-1, 1):
        x0, x1 = (CURB, WALL) if sx > 0 else (-WALL, -CURB)
        for z0, z1 in spans:
            parts = [(x0, x1, z0, z1)]
            if hole and (sub["side"] == sx) and z0 <= hole[2] and hole[3] <= z1:  # cut the stair hole out of the sidewalk
                parts = [(x0, x1, z0, hole[2]), (x0, x1, hole[3], z1), (x0, hole[0], hole[2], hole[3]), (hole[1], x1, hole[2], hole[3])]
            for a0, a1, b0, b1 in parts:
                if a1 - a0 > 0.01 and b1 - b0 > 0.01:
                    B("Sidewalk", (a1 - a0, 0.2, b1 - b0), ((a0 + a1) / 2, -0.1, (b0 + b1) / 2), M["pavement"], root)
            B("Curb", (lay["curb"], 0.26, z1 - z0), (sx * (ROAD + lay["curb"] / 2), 0.03, (z0 + z1) / 2), M["curb"], root, bevel=0.06)
        if CROSS:
            for b0, b1 in ((CROSS[1], CROSS[1] + 0.4), (CROSS[0] - 0.4, CROSS[0])):
                B("CrossCurb", (120, 0.26, 0.4), (sx * (WALL + 60), 0.03, (b0 + b1) / 2), M["curb"], root)
    A = g["ALLEY"]
    if A:
        B("AlleyFloor", (A["depth"] + 2, 0.2, A["z"][1] - A["z"][0]), (A["side"] * (WALL + A["depth"] / 2 + 1), -0.1, sum(A["z"]) / 2), M["pavement"], root)
    for z0, z1 in cut([(ZF, ZN)]):
        for sx in (-1, 1):
            B("CenterLine", (0.14, 0.02, z1 - z0), (sx * 0.16, 0.012, (z0 + z1) / 2), M["yellow"], root)
    for x in (-ROAD / 2, ROAD / 2):
        z = ZN
        while z > ZF:
            if not (CROSS and CROSS[0] - 6 < z < CROSS[1] + 6) and not (PL and PL[0] - 3 < z < PL[1] + 6):
                B("Dash", (0.16, 0.02, 3.0), (x, 0.012, z - 1.5), M["paint"], root)
            z -= 7.0
    zebras = list(lay.get("mid_crosswalk_z", [])) + ([CROSS[1] + 3.2, CROSS[0] - 3.2] if CROSS else []) + ([PL[0] - 3.2, PL[1] + 3.2] if PL else [])
    for zz in zebras:
        n = int(2 * ROAD / 1.8)
        for i in range(n):
            B("Zebra", (1.0, 0.02, 4.2), (-ROAD + 1.0 + i * 1.8 + 0.5, 0.013, zz), M["paint"], root)
    if lay.get("tram"):
        for xc in (lay["lanes"]["tram_in"], lay["lanes"]["tram_out"]):
            for dx in (-0.75, 0.75):
                B("Rail", (0.14, 0.03, zl), (xc + dx, 0.015, zc), M["rail"], root)
    for mh in CFG["furniture"].get("manholes", []):
        C("Manhole", 0.9, 0.04, (mh[0], 0.02, mh[1]), M["iron"], root, segs=24)
        if len(mh) > 2:
            L["steam"].append([mh[0], 0.05, mh[1]])


def lamp(root, M, x, z, side):
    """Street lamp: base, pole, arm over the road, warm head + glow strip."""
    gp = empty("Lamp", T(x, 0, z), P(root))
    C("LampBase", 0.36, 0.8, (x, 0.4, z), M["iron"], gp, segs=12)
    C("LampPole", 0.18, 8.6, (x, 4.6, z), M["iron"], gp, segs=10)
    arm = -side * 2.2
    B("LampArm", (abs(arm) + 0.3, 0.18, 0.18), (x + arm / 2, 8.75, z), M["iron"], gp)
    B("LampHead", (1.3, 0.34, 0.7), (x + arm, 8.6, z), M["iron"], gp, bevel=0.08)
    B("LampGlow", (1.05, 0.1, 0.5), (x + arm, 8.4, z), M["lamp"], gp)
    L["lamps"].append([x + arm, 8.25, z])


def furniture(root, M, g):
    F, CROSS, CURB = CFG["furniture"], g["CROSS"], g["CURB"]
    PL = g["PLAZA"]
    inx = lambda z, pad: (CROSS and CROSS[0] - pad < z < CROSS[1] + pad) or (PL and PL[0] - pad < z < PL[1] + pad)  # noqa: E731
    if PL:  # lamps along the shop fronts around the square (the middle stays free for the event)
        for sx in (-1, 1):
            z = PL[1] - 5
            while z > PL[0] + 3:
                lamp(root, M, sx * (g["WALL"] - 2.2), z, sx)
                z -= F["lamp_spacing"]
    for sx in (-1, 1):
        x = sx * (CURB + 0.55)
        z, k = g["ZN"] - 6, 0
        while z > g["ZF"] + 6:
            if not inx(z, 3):
                lamp(root, M, x, z, sx)
                zz = z - F["lamp_spacing"] / 2
                if not inx(zz, 3):
                    kind = F["cycle"][k % len(F["cycle"])]
                    if kind == "tree":
                        tree(root, M, sx * (CURB + 0.6), zz)
                    elif kind == "hydrant_bin":
                        hydrant(root, M, sx * (CURB + 0.6), zz)
                        C("Bin", 0.55, 1.5, (sx * (CURB + 0.8), 0.75, zz - 3.0), M["bin"], root, segs=14, bevel=0.06)
                        C("BinLid", 0.6, 0.15, (sx * (CURB + 0.8), 1.55, zz - 3.0), M["iron"], root, segs=14)
                    elif kind == "bench":
                        bench(root, M, sx * (CURB + 0.9), zz, sx)
            z -= F["lamp_spacing"]
            k += 1
    if CROSS and F.get("traffic_lights"):
        for sx in (-1, 1):
            for zc in (CROSS[1] + 1.2, CROSS[0] - 1.2):
                facing = 1 if zc > CROSS[1] else -1
                traffic_light(root, M, sx * (CURB + 0.5), zc, sx, facing)
                if F.get("street_signs"):
                    sz = zc + facing * 1.6
                    C("SignPole", 0.1, 5.2, (sx * (CURB + 1.2), 2.6, sz), M["iron"], root, segs=8)
                    B("StreetSign", (0.08, 0.7, 2.6), (sx * (CURB + 1.2), 5.0, sz), mat("streetsign", "#1e5a3a", 0.5), root)
                    L["panels"].append({"kind": "arrow", "pos": [sx * (CURB + 1.2) - 0.06 * sx, 5.0, sz], "size": [2.4, 0.6], "normal": [-sx, 0, 0], "tint": "green"})


def hydrant(root, M, x, z):
    C("Hydrant", 0.32, 1.1, (x, 0.55, z), M["red"], root, segs=12, bevel=0.05)
    C("HydrantCap", 0.38, 0.22, (x, 1.15, z), M["red"], root, segs=12, bevel=0.05)
    C("HydrantNozzle", 0.14, 0.7, (x, 0.75, z), M["red"], root, segs=8, axis="X")


def traffic_light(root, M, x, z, side, facing):
    C("SigPole", 0.2, 7.2, (x, 3.6, z), M["iron"], root, segs=10)
    arm = -side * 5.0
    B("SigArm", (abs(arm), 0.22, 0.22), (x + arm / 2, 7.0, z), M["iron"], root)
    for ax in (x + arm, x + arm * 0.45):
        B("SigBox", (0.75, 2.2, 0.6), (ax, 6.0, z), M["iron"], root, bevel=0.06)
        state = "green" if facing > 0 else "red"
        for j, col in enumerate(("red", "amber", "green")):
            y = 6.65 - j * 0.66
            C("SigLamp", 0.22, 0.12, (ax, y, z + facing * 0.32), M["sig"][col] if col == state else M["sigoff"], root, segs=14, axis="Z")
            B("SigHood", (0.55, 0.06, 0.3), (ax, y + 0.26, z + facing * 0.45), M["iron"], root)
            if col == state:
                L["signals"].append([ax, y, z + facing * 0.4, col])


def tree(root, M, x, z):
    B("TreePit", (1.6, 0.12, 1.6), (x, 0.06, z), M["iron"], root)
    C("Trunk", 0.2, 3.6, (x, 1.8, z), M["trunk"], root, segs=8)
    for i, (dx, dy, dz, s) in enumerate([(0, 4.4, 0, 2.6), (0.7, 5.3, 0.3, 1.8), (-0.6, 5.1, -0.5, 1.9), (0.1, 6.1, 0.2, 1.4)]):
        B("Leaves", (s, s * 0.85, s), (x + dx, dy, z + dz), M["leaf"] if i % 2 else M["leaf2"], root, bevel=0.2, rotY=R.uniform(0, 40))
    L["trees"].append([x, z])


def bench(root, M, x, z, side):
    for k in range(3):
        B("BenchSlat", (0.35, 0.12, 3.4), (x + side * (k * 0.4 - 0.2), 1.1, z), M["wood"], root, bevel=0.03)
    B("BenchBack", (0.12, 0.9, 3.4), (x + side * 0.6, 1.7, z), M["wood"], root, bevel=0.03)
    for dz in (-1.4, 1.4):
        B("BenchLeg", (1.1, 1.1, 0.16), (x + side * 0.15, 0.55, z + dz), M["iron"], root)


# ---------------------------------------------------------------- buildings
def building(root, M, g, x_face, z0, z1, h, side, facade, rng, shop=True, depth=18.0, blade=None, fire=False, roof=True, name="Bldg"):
    """A city block building. x_face: street wall x; side: +1 right of the avenue (faces -x), -1 left (faces +x)."""
    BC, CELL, FLOOR, BASE = CFG["buildings"], g["CELL"], g["FLOOR"], g["BASE"]
    zc, w = (z0 + z1) / 2, abs(z1 - z0)
    xc = x_face + side * depth / 2
    gp = empty(name, T(xc, 0, zc), P(root))
    B("Mass", (depth, h, w), (xc, h / 2, zc), M[facade], gp)
    n = -side
    for y in (BASE,) + tuple(BASE + FLOOR * k for k in range(3, int((h - BASE) / FLOOR), 3)):
        B("Band", (0.3, 0.3, w + 0.1), (x_face + n * 0.12, y, zc), M["trim"], gp)
    B("Cornice", (0.8, 0.6, w + 0.4), (x_face + n * 0.3, h - 0.3, zc), M["trim"], gp)
    for zz in (min(z0, z1) + 0.2, max(z0, z1) - 0.2):
        B("Parapet", (depth, 1.0, 0.4), (xc, h + 0.5, zz), M["trim"], gp)
    B("Parapet", (0.4, 1.0, w), (x_face + side * 0.2, h + 0.5, zc), M["trim"], gp)
    nfl = int((h - BASE - 0.8) / FLOOR)
    zs, cells = min(z0, z1), int(round(w / CELL))
    for k in range(nfl):
        y = BASE + FLOOR * k + 0.75
        for c in range(1, cells - 1):
            cz = zs + CELL * (c + 0.5)
            B("Sill", (0.3, 0.14, 1.7), (x_face + n * 0.15, y - 0.05, cz), M["trim"], gp)
            B("Lintel", (0.22, 0.18, 1.6), (x_face + n * 0.1, y + 2.05, cz), M["trim"], gp)
            if rng.random() < BC["p_ac"]:
                B("AC", (0.9, 0.8, 1.2), (x_face + n * 0.45, y - 0.55, cz), M["ac"], gp, bevel=0.06)
                B("ACGrill", (0.05, 0.6, 0.9), (x_face + n * 0.92, y - 0.55, cz), M["iron"], gp)
            elif k > 0 and rng.random() < BC["p_balcony"]:
                B("Balcony", (1.6, 0.18, 2.4), (x_face + n * 0.8, y - 0.8, cz), M["trim"], gp)
                for dz in (-1.1, -0.55, 0, 0.55, 1.1):
                    B("Baluster", (0.08, 1.0, 0.08), (x_face + n * 1.5, y - 0.2, cz + dz), M["iron"], gp)
                B("BalRail", (0.1, 0.1, 2.4), (x_face + n * 1.5, y + 0.3, cz), M["iron"], gp)
                if rng.random() < 0.6:
                    B("Plant", (0.6, 0.6, 0.6), (x_face + n * 1.0, y - 0.4, cz + 0.6), M["leaf2"], gp, bevel=0.15)
    if shop:
        kind = rng.choice(BC["shop_glow"])
        sw = w - 1.6
        B("ShopGlass", (0.2, 3.4, sw), (x_face + n * 0.05, 2.05, zc), M["shop"][kind], gp)
        nm = max(1, int(sw / 2.4))
        for k in range(nm + 1):
            B("Mullion", (0.3, 3.6, 0.18), (x_face + n * 0.2, 2.05, zc - sw / 2 + k * sw / nm), M["iron"], gp)
        B("Kick", (0.4, 0.4, sw), (x_face + n * 0.2, 0.2, zc), M["trimd"], gp)
        B("ShopHead", (0.45, 0.4, sw), (x_face + n * 0.2, 3.9, zc), M["trimd"], gp)
        B("Door", (0.25, 3.3, 1.6), (x_face + n * 0.18, 1.65, zc + sw * 0.3), M["trimd"], gp)
        awn = rng.choice(M["awn"])
        a = box("Awning", (1.9, sw - 0.3, 0.16), T(x_face + n * 1.0, 4.75, zc), awn, P(gp), bevel=0.03)
        a.rotation_euler = (0, math.radians(18 * n), 0)  # slopes down towards the street
        B("Valance", (0.08, 0.45, sw - 0.3), (x_face + n * 1.95, 4.25, zc), awn, gp)
        sw2 = min(7.0, sw - 1)
        B("SignBoard", (0.3, 1.2, sw2), (x_face + n * 0.2, 5.55, zc), M["frame"], gp)
        L["panels"].append({"kind": rng.choice(CFG["signage"]["icons"]), "pos": [x_face + n * 0.37, 5.55, zc], "size": [sw2 - 0.3, 0.95],
                            "normal": [n, 0, 0], "tint": kind})
        L["shops"].append({"x": x_face, "z": zc, "w": sw, "kind": kind, "n": n})
    if blade:
        col, zb, y0 = blade
        bh = 6.0
        B("Blade", (2.0, bh, 0.4), (x_face + n * 1.3, y0 + bh / 2, zb), M["frame"], gp)
        nm = M["neon"][col]
        for dy in (0.15, bh - 0.15):
            for dzz in (0.24, -0.24):
                B("BladeNeon", (1.9, 0.1, 0.1), (x_face + n * 1.3, y0 + dy, zb + dzz), nm, gp)
        for dx in (-0.9, 0.9):
            for dzz in (0.24, -0.24):
                B("BladeNeon", (0.1, bh, 0.1), (x_face + n * (1.3 + dx), y0 + bh / 2, zb + dzz), nm, gp)
        B("BladeArm", (1.0, 0.15, 0.15), (x_face + n * 0.4, y0 + bh - 0.4, zb), M["iron"], gp)
        L["neon"].append({"pos": [x_face + n * 1.3, y0 + bh / 2, zb], "color": col, "size": [2.0, bh]})
        for s in (1, -1):
            L["panels"].append({"kind": "blade_" + rng.choice(CFG["signage"]["icons"]), "pos": [x_face + n * 1.3, y0 + bh / 2, zb + s * 0.21],
                                "size": [1.6, bh - 0.6], "normal": [0, 0, s], "tint": col})
    if fire:
        fz = zs + CELL * 2
        for k in range(1, nfl):
            y = BASE + FLOOR * k
            B("FEPlat", (1.6, 0.12, CELL * 2.2), (x_face + n * 0.85, y, fz + CELL * 0.6), M["iron"], gp)
            B("FERail", (0.08, 0.08, CELL * 2.2), (x_face + n * 1.6, y + 1.0, fz + CELL * 0.6), M["iron"], gp)
            for dz in range(6):
                B("FEBar", (0.06, 1.0, 0.06), (x_face + n * 1.6, y + 0.5, fz - CELL * 0.5 + dz * CELL * 0.44), M["iron"], gp)
            st = box("FEStair", (0.8, 4.6, 0.1), T(x_face + n * 1.0, y - FLOOR / 2, fz + CELL * 0.6), M["iron"], P(gp), bevel=0)
            st.rotation_euler = (math.radians(42), 0, 0)
    if roof:
        rooftop(gp, M, xc, zc, depth, w, h, rng)
    return gp


def rooftop(gp, M, xc, zc, d, w, h, rng):
    """Water tank, AC units, vents, antenna with a red beacon, stair hut on a flat roof."""
    RC = CFG["buildings"]["rooftop"]
    B("RoofSlab", (d - 0.4, 0.1, w - 0.4), (xc, h + 0.05, zc), M["roof"], gp)
    if rng.random() < RC["p_tank"]:
        tx, tz = xc + rng.uniform(-d / 4, d / 4), zc + rng.uniform(-w / 4, w / 4)
        for dx in (-1.2, 1.2):
            for dz in (-1.2, 1.2):
                B("TankLeg", (0.25, 3.0, 0.25), (tx + dx, h + 1.5, tz + dz), M["iron"], gp)
        B("TankDeck", (3.2, 0.2, 3.2), (tx, h + 3.0, tz), M["iron"], gp)
        C("Tank", 1.6, 3.4, (tx, h + 4.8, tz), M["tank"], gp, segs=20)
        for y in (h + 3.8, h + 5.6):
            C("TankHoop", 1.65, 0.12, (tx, y, tz), M["iron"], gp, segs=20)
        C("TankRoof", 1.75, 1.2, (tx, h + 7.1, tz), M["roof"], gp, segs=20, r2=0.15)
    for _ in range(rng.randint(*RC["ac"])):
        ax, az = xc + rng.uniform(-d / 3, d / 3), zc + rng.uniform(-w / 3, w / 3)
        B("RoofAC", (2.2, 1.4, 1.6), (ax, h + 0.7, az), M["ac"], gp, bevel=0.08)
        C("RoofFan", 0.55, 0.1, (ax, h + 1.42, az), M["iron"], gp, segs=14)
    for _ in range(rng.randint(*RC["vents"])):
        C("Vent", 0.3, 1.4, (xc + rng.uniform(-d / 3, d / 3), h + 0.7, zc + rng.uniform(-w / 3, w / 3)), M["metal"], gp, segs=10)
    if rng.random() < RC["p_hut"]:
        hx, hz = xc + rng.uniform(-d / 4, d / 4), zc + rng.uniform(-w / 4, w / 4)
        B("StairHut", (3.0, 2.8, 3.0), (hx, h + 1.4, hz), M["roof"], gp)
        B("HutDoor", (0.1, 2.0, 1.1), (hx - 1.52, h + 1.0, hz), M["trimd"], gp)
        B("HutLamp", (0.3, 0.15, 0.4), (hx - 1.6, h + 2.3, hz), M["shop"]["warm"], gp)
    if rng.random() < RC["p_antenna"]:
        ax, az = xc + rng.uniform(-d / 3, d / 3), zc + rng.uniform(-w / 3, w / 3)
        C("Antenna", 0.08, 6.0, (ax, h + 3.0, az), M["metal"], gp, segs=6)
        for y in (h + 3.5, h + 4.6):
            B("AntennaBar", (1.6, 0.06, 0.06), (ax, y, az), M["metal"], gp)
        sphere("Beacon", 0.16, T(ax, h + 6.1, az), M["beacon"], P(gp), segs=8)
        L["beacons"].append([ax, h + 6.1, az])


def blocks(root, M, g):
    BC = CFG["buildings"]
    CELL, FLOOR, BASE, WALL, CROSS, A = g["CELL"], g["FLOOR"], g["BASE"], g["WALL"], g["CROSS"], g["ALLEY"]
    facades = ["facade_" + f for f in BC["facades"]]
    blades = list(CFG["palette"]["neon"].keys())
    for side in (1, -1):
        rng = random.Random(CFG["seed"] * 3 + (11 if side > 0 else 23))
        x_face, z, i = side * WALL, g["ZN"], 0
        while z > g["ZF"]:
            w = rng.choice(BC["cells"]) * CELL
            z1 = z - w
            if CROSS and z1 < CROSS[1] and z > CROSS[0]:
                if z - CROSS[1] >= CELL * 3:
                    z1 = CROSS[1]
                else:
                    z = CROSS[0]
                    continue
            if A and A["side"] == side and z1 < A["z"][1] and z > A["z"][0]:
                if z - A["z"][1] >= CELL * 3:
                    z1 = A["z"][1]
                else:
                    z = A["z"][0]
                    continue
            w = z - z1
            floors = rng.choice(BC["floors"])
            for fx in BC.get("fixed_floors", []):
                if fx["side"] == side and fx["z"][0] <= z1 <= fx["z"][1]:
                    floors = fx["floors"]
            h = BASE + floors * FLOOR + 0.8
            blade = None
            if rng.random() < BC["p_blade_sign"]:
                blade = (blades[(i * 3 + (side > 0)) % len(blades)], z - w * rng.uniform(0.25, 0.75), BASE + FLOOR * rng.choice([0.4, 1.2, 2]))
            building(root, M, g, x_face, z, z1, h, side, rng.choice(facades), rng, depth=BC["depth"], blade=blade,
                     fire=rng.random() < BC["p_fire_escape"], name=f"Bldg{side}_{i}")
            if floors <= 4 and rng.random() < BC["p_roof_sign"]:
                col = rng.choice(blades)
                bw, bz, bx = min(w - 2, 9), (z + z1) / 2, x_face + side * 3
                B("RoofSignFrame", (0.3, 3.4, bw), (bx, h + 2.6, bz), M["frame"], root)
                for dz in (-bw / 2 + 0.5, bw / 2 - 0.5):
                    B("RoofLeg", (0.2, 2.6, 0.2), (bx + side * 0.3, h + 1.3, bz + dz), M["iron"], root)
                L["panels"].append({"kind": "roof_" + rng.choice(CFG["signage"]["icons"]), "pos": [bx - side * 0.17, h + 2.6, bz],
                                    "size": [bw - 0.4, 3.0], "normal": [-side, 0, 0], "tint": col})
                L["neon"].append({"pos": [bx - side * 0.2, h + 2.6, bz], "color": col, "size": [bw, 3.4]})
            z = z1 - (0.0 if rng.random() > BC["p_gap"] else CELL)
            i += 1


def alley(root, M, g):
    """Side alley: back wall, fire escapes, pipes, dumpsters, bags, crates, a hanging lamp, a lit back door, steam."""
    A, WALL, FLOOR, BASE = g["ALLEY"], g["WALL"], g["FLOOR"], g["BASE"]
    if not A:
        return
    s = A["side"]
    z0, z1 = A["z"]
    zc, X = (z0 + z1) / 2, (lambda d: s * (WALL + d))  # noqa: E731
    B("AlleyBackWall", (2, 30, z1 - z0 + 6), (X(A["depth"] + 2), 15, zc), M["facade_brick"], root)
    for zw, n in ((z1, -1), (z0, 1)):
        for k in range(1, 5):
            y = BASE + FLOOR * k - 1
            x = X(8 + (k % 2) * 6)
            B("AFEPlat", (5.0, 0.12, 1.5), (x, y, zw + n * 0.8), M["iron"], root)
            B("AFERail", (5.0, 0.08, 0.08), (x, y + 1.0, zw + n * 1.5), M["iron"], root)
            for dx in range(6):
                B("AFEBar", (0.06, 1.0, 0.06), (x - 2.4 + dx * 0.96, y + 0.5, zw + n * 1.5), M["iron"], root)
            if k < 4:
                st = box("AFEStair", (0.8, 4.6, 0.1), T(x + 1.5, y - FLOOR / 2 + 0.6, zw + n * 1.0), M["iron"], P(root), bevel=0)
                st.rotation_euler = (0, math.radians(45), 0)
        C("Pipe", 0.18, 20, (X(4.5), 10, zw + n * 0.25), M["metal"], root, segs=8)
        C("Pipe", 0.12, 26, (X(26), 13, zw + n * 0.2), M["metal"], root, segs=8)
        B("BackDoor", (1.6, 3.2, 0.2), (X(18), 1.6, zw + n * 0.05), M["trimd"], root)
        B("DoorLampBox", (0.4, 0.3, 0.5), (X(18), 3.6, zw + n * 0.3), M["iron"], root)
        B("DoorLamp", (0.3, 0.12, 0.35), (X(18), 3.45, zw + n * 0.38), M["shop"]["cool"], root)
        B("Vent", (1.4, 1.0, 0.5), (X(11), 6.5, zw + n * 0.25), M["metal"], root)
    for x, z, r in ((X(7), z1 - 1.6, 0), (X(21), z0 + 1.7, 8)):
        B("Dumpster", (4.2, 2.4, 2.2), (x, 1.3, z), M["dumpster"], root, bevel=0.08, rotY=r)
        lid = box("DumpLid", (4.3, 2.3, 0.14), T(x, 2.6, z), M["dumpster"], P(root), bevel=0.04)
        lid.rotation_euler = (math.radians(-8), 0, math.radians(r))
    for i in range(8):
        sphere("Bag", 0.55, T(X(10.5 + (i % 4) * 0.8), 0.45, z1 - 1.2 - (i // 4) * 0.9), M["bag"], P(root), scale=(1, 0.9, 0.8), segs=10)
    for i, (x, z) in enumerate(((X(13), z0 + 1.2), (X(13.9), z0 + 1.3), (X(13.4), z0 + 1.2))):
        B("Crate", (1.1, 1.1, 1.1), (x, 0.55 + (1.1 if i == 2 else 0), z), M["crate"], root, bevel=0.05, rotY=R.uniform(-10, 10))
    B("AlleyWire", (0.05, 0.05, z1 - z0), (X(15), 7.5, zc), M["iron"], root)
    B("AlleyLampShade", (0.9, 0.4, 0.9), (X(15), 6.9, zc), M["iron"], root, bevel=0.1)
    B("AlleyLampGlow", (0.6, 0.12, 0.6), (X(15), 6.68, zc), M["lamp"], root)
    L["lamps"].append([X(15), 6.5, zc])
    for k in range(4):  # laundry/cable lines across the alley
        B("Cable", (0.04, 0.04, z1 - z0), (X(6 + k * 6), 10 + k * 1.7, zc), M["iron"], root)
    L["panels"].append({"kind": "arrow_in", "pos": [X(0.45), 7.5, z1 + 0.3], "size": [3.6, 1.4], "normal": [0, 0, 1], "tint": "pink"})
    L["neon"].append({"pos": [X(0.45), 7.5, z1 + 0.3], "color": "pink", "size": [3.6, 1.4]})
    B("EndDoorFrame", (0.4, 3.8, 2.4), (X(A["depth"] + 0.9), 1.9, zc), M["trimd"], root)
    B("EndDoorGlow", (0.2, 3.2, 1.8), (X(A["depth"] + 0.7), 1.6, zc), M["shop"]["warm"], root)
    L["lamps"].append([X(A["depth"] - 0.5), 3.4, zc])
    L["steam"] += [[X(20), 0.05, z0 + 3.0], [X(6.0), 0.05, z0 + 2.5]]


def subway(root, M, g):
    """Subway entrance cut into the sidewalk: stairs down, railings, green globe lamps, a lit pictogram sign."""
    sub = CFG["layout"].get("subway")
    if not sub:
        return
    x0, x1 = sub["x"]
    z0, z1 = sub["z"]
    xc, zc, n = (x0 + x1) / 2, (z0 + z1) / 2, 12
    for k in range(n):
        y = -0.35 * (k + 1)
        B("Step", (x1 - x0, 0.35, (z1 - z0) / n), (xc, y + 0.175, z1 - (k + 0.5) * (z1 - z0) / n), M["concrete"], root)
    B("StairFloor", (x1 - x0, 0.2, 6), (xc, -4.3, z0 - 3), M["concrete"], root)
    for x in (x0 - 0.2, x1 + 0.2):
        B("StairWall", (0.4, 4.6, z1 - z0 + 6), (x, -2.1, zc - 3), M["trim"], root)
    B("StairBackWall", (x1 - x0 + 0.8, 4.6, 0.4), (xc, -2.1, z0 - 6), M["trim"], root)
    B("TunnelGlow", (x1 - x0 - 0.4, 3.2, 0.2), (xc, -2.8, z0 - 5.7), M["shop"]["cool"], root)
    for x in (x0 - 0.15, x1 + 0.15):
        B("Rail", (0.12, 0.12, z1 - z0), (x, 1.2, zc), M["iron"], root)
        for k in range(8):
            B("RailBar", (0.06, 1.2, 0.06), (x, 0.6, z0 + k * (z1 - z0) / 7), M["iron"], root)
        C("GlobePost", 0.14, 3.2, (x, 1.6, z1), M["iron"], root, segs=8)
        sphere("Globe", 0.42, T(x, 3.4, z1), M["globe"], P(root), segs=14)
        L["lamps"].append([x, 3.4, z1, "green"])
    B("Rail", (x1 - x0 + 0.3, 0.12, 0.12), (xc, 1.2, z0 - 0.1), M["iron"], root)
    sx = -1 if xc < 0 else 1
    px = x1 + 0.6 if sx < 0 else x0 - 0.6
    C("SignPost", 0.12, 4.6, (px, 2.3, z1 + 1.2), M["iron"], root, segs=8)
    B("SubwaySign", (0.2, 1.6, 1.6), (px, 5.2, z1 + 1.2), M["frame"], root)
    L["panels"].append({"kind": "train", "pos": [px - sx * 0.11, 5.2, z1 + 1.2], "size": [1.4, 1.4], "normal": [-sx, 0, 0], "tint": "green"})


def street_life_static(root, M, g):
    """Bus shelter (lit hero poster), vending machines, a news kiosk, parked scooters, power lines, tram catenary."""
    F, WALL, ROAD, CURB = CFG["furniture"], g["WALL"], g["ROAD"], g["CURB"]
    if F.get("bus_shelter"):
        sx, sz = F["bus_shelter"]
        side = 1 if sx > 0 else -1
        B("ShelterRoof", (3.0, 0.2, 7.0), (sx + side * 1.0, 4.4, sz), M["iron"], root, bevel=0.05)
        for dz in (-3.3, 3.3):
            for dx in (-0.3, 2.3):
                B("ShelterPost", (0.15, 4.3, 0.15), (sx + side * dx, 2.15, sz + dz), M["iron"], root)
        B("ShelterBack", (0.1, 3.2, 6.6), (sx + side * 2.35, 2.2, sz), M["glass"], root)
        B("ShelterAd", (1.9, 3.0, 0.3), (sx + side * 1.0, 2.1, sz + 3.3), M["frame"], root)
        L["panels"].append({"kind": "poster_halo", "pos": [sx + side * 1.0, 2.1, sz + 3.47], "size": [1.6, 2.7], "normal": [0, 0, 1], "tint": "warm", "lit": 1})
        B("ShelterBench", (1.0, 0.15, 4.0), (sx + side * 1.8, 1.0, sz), M["wood"], root)
    for z, col, glow in F.get("vending", []):
        B("Vending", (1.4, 3.2, 1.6), (WALL - 1.0, 1.6, z), mat("vend_" + col[1:], col, 0.5), root, bevel=0.06)
        B("VendFront", (0.1, 2.2, 1.2), (WALL - 1.75, 1.9, z), M["shop"][glow], root)
    for z in F.get("kiosk", []):
        B("Kiosk", (3.0, 3.2, 3.0), (-WALL + 2.2, 1.6, z), mat("kiosk", "#2f5a4a", 0.5), root, bevel=0.08)
        B("KioskRoof", (3.6, 0.3, 3.6), (-WALL + 2.2, 3.35, z), M["iron"], root, bevel=0.05)
        B("KioskWindow", (0.1, 1.4, 2.4), (-WALL + 3.72, 2.0, z), M["shop"]["warm"], root)
        for k in range(5):
            B("Paper", (0.3, 0.06, 0.6), (-WALL + 3.9, 1.0, z - 1.0 + k * 0.5), mat(f"paper{k % 3}", ["#d8d4c8", "#c9b9a0", "#b8c4cc"][k % 3], 0.8), root)
    for z in F.get("scooters", []):
        scooter(root, M, CURB + 2.0, z)
    for z in F.get("power_lines", []):
        for k, y in enumerate((15.5, 16.2)):
            for j in range(4):
                xa, xb = -WALL + j * WALL / 2, -WALL + (j + 1) * WALL / 2
                ya, yb = (y - 1.2 * (1 - (xx / WALL) ** 2) for xx in (xa, xb))
                o = box("Wire", (math.hypot(xb - xa, yb - ya), 0.05, 0.05), T((xa + xb) / 2, (ya + yb) / 2, z + k * 0.6), M["iron"], P(root), bevel=0)
                o.rotation_euler = (0, -math.atan2(yb - ya, xb - xa), 0)
    if CFG["layout"].get("tram"):
        for xc in (CFG["layout"]["lanes"]["tram_in"], CFG["layout"]["lanes"]["tram_out"]):
            B("Catenary", (0.05, 0.05, g["ZN"] - g["ZF"]), (xc, 11.0, (g["ZN"] + g["ZF"]) / 2), M["metal"], root)
        for z in range(int(g["ZN"]), int(g["ZF"]), -18):
            B("SpanWire", (2 * ROAD, 0.04, 0.04), (0, 11.2, z - 6), M["iron"], root)
    for k, z in enumerate(F.get("parked", [])):
        car_body(root, M, -(ROAD - 1.4), z, color=CFG["palette"]["parked_cars"][k % len(CFG["palette"]["parked_cars"])], parked=True)


def scooter(root, M, x, z):
    m = mat("scooter", R.choice(["#c8372d", "#2d6cc8", "#e0b030"]), 0.4)
    B("ScooterDeck", (0.6, 0.2, 2.2), (x, 0.5, z), m, root, bevel=0.06)
    for dz in (-1.0, 1.0):
        C("ScooterWheel", 0.32, 0.18, (x, 0.32, z + dz), M["iron"], root, segs=12, axis="X")
    B("ScooterStem", (0.14, 2.4, 0.14), (x, 1.6, z + 1.0), M["iron"], root)
    B("ScooterBar", (1.1, 0.12, 0.12), (x, 2.8, z + 1.0), M["iron"], root)


def skyline(root, M, g):
    """Background layers: towers beyond the side blocks and across the horizon, beacons, closing blocks, billboards."""
    S, WALL, ZN, ZF = CFG["skyline"], g["WALL"], g["ZN"], g["ZF"]
    rng = random.Random(CFG["seed"] + 99)
    facades = ["facade_" + f for f in CFG["buildings"]["facades"]]
    for side in (1, -1):
        z = ZN + 20
        while z > ZF - 60:
            w = rng.choice([14, 18, 22, 26])
            h = rng.choice(S["heights"])
            x = side * rng.uniform(*S["side_x"])
            B("Tower", (18, h, w), (x, h / 2, z - w / 2), M[rng.choice(facades)], root)
            B("TowerCrown", (18.6, 1.0, w + 0.6), (x, h + 0.5, z - w / 2), M["trim"], root)
            if rng.random() < S["p_beacon"]:
                C("TowerMast", 0.2, 8, (x, h + 4, z - w / 2), M["metal"], root, segs=6)
                sphere("Beacon", 0.4, T(x, h + 8.2, z - w / 2), M["beacon"], P(root), segs=8)
                L["beacons"].append([x, h + 8.2, z - w / 2])
            z -= w + rng.choice([0, 4, 8])
    for k in range(18):
        x = -110 + k * 13 + rng.uniform(-3, 3)
        h = rng.choice(S["far_heights"])
        w = rng.choice([10, 14, 18])
        zt = ZF - 40 - rng.uniform(0, 50)
        B("Tower", (w, h, 16), (x, h / 2, zt), M[rng.choice(facades)], root)
        if rng.random() < S["p_beacon"]:
            sphere("Beacon", 0.5, T(x, h + 1, zt), M["beacon"], P(root), segs=8)
            L["beacons"].append([x, h + 1, zt])
    B("FarBlock", (2 * WALL + 30, 38, 14), (0, 19, ZF - 14), M["facade_navy"], root)
    B("NearBlock", (2 * WALL + 30, 44, 14), (0, 22, ZN + 18), M["facade_dark"], root)
    bb = CFG["signage"].get("billboard")
    if bb:
        w, h = bb["size"]
        B("BillboardFrame", (w + 1, h + 1, 0.6), (0, bb["height"], ZN + 10.6), M["frame"], root)
        for dx in (-w * 0.4, w * 0.4):
            B("BillboardStrut", (0.4, 6, 0.4), (dx, bb["height"] - h / 2 - 3, ZN + 10.6), M["iron"], root)
        L["billboard"] = {"pos": [0, bb["height"], ZN + 10.25], "size": [w, h], "normal": [0, 0, -1]}
    if CFG["signage"].get("hero_poster"):
        B("FarBillboardFrame", (16, 9, 0.6), (0, 27, ZF - 6.6), M["frame"], root)
        L["panels"].append({"kind": "poster_halo_wide", "pos": [0, 27, ZF - 6.25], "size": [15, 8], "normal": [0, 0, 1], "tint": "warm", "lit": 1})


def build_set(path_cfg):
    r6.reset()
    FLAT[0] = True
    M = mats()
    g = geo()
    name = CFG["name"]
    root = empty(name)
    street(root, M, g)
    furniture(root, M, g)
    blocks(root, M, g)
    alley(root, M, g)
    subway(root, M, g)
    street_life_static(root, M, g)
    skyline(root, M, g)
    r6.export(os.path.join(OUT, f"{name}.glb"))
    FLAT[0] = False
    lay = CFG["layout"]
    L.update({"lanes": lay["lanes"], "road": g["ROAD"], "wall": g["WALL"], "curb": g["CURB"], "cross": g["CROSS"], "alley": g["ALLEY"],
              "zr": [g["ZF"], g["ZN"]], "walk": lay["walk_lanes"], "grid": CFG["grid"], "look": CFG["look"], "crowd": CFG["crowd"],
              "traffic": CFG["traffic"], "palette": CFG["palette"], "name": name, "tram": lay.get("tram", False),
              "plaza": g["PLAZA"], "traffic_z": [g["ZF"], (g["CROSS"][0] + g["CROSS"][1]) / 2 if g["CROSS"] and g["PLAZA"] else g["PLAZA"][0] - 2] if g["PLAZA"] else None})
    with open(os.path.join(OUT, f"{name}.layout.json"), "w") as f:
        json.dump(L, f, indent=0)
    print("layout:", {k: len(v) for k, v in L.items() if isinstance(v, list)})


# ---------------------------------------------------------------- vehicles + umbrella (shared by every city)
def car_body(root, M, x, z, color="#2a3a5a", parked=False, name="Car"):
    """Blocky sedan, nose towards +z. Paint material 'carpaint' is recoloured per instance in Three.js."""
    gp = empty(name, T(x, 0, z), P(root))
    paint = mat("carpaint", color, 0.3, 0.4) if not parked else mat(f"carpark_{color[1:]}", color, 0.3, 0.4)
    B("Body", (3.4, 1.4, 7.2), (x, 1.25, z), paint, gp, bevel=0.3)
    B("Cabin", (3.0, 1.2, 3.8), (x, 2.45, z - 0.5), paint, gp, bevel=0.3)
    B("Windows", (3.08, 0.9, 3.5), (x, 2.45, z - 0.5), M["glass"], gp, bevel=0.2)
    for dz in (3.6, -3.6):
        B("Bumper", (3.5, 0.45, 0.3), (x, 0.75, z + dz), M["iron"], gp, bevel=0.1)
    hl = mat("headlight", "#fff6dc", 0.2, emit="#fff1c8", emit_strength=10.0) if not parked else mat("headlight_off", "#b8bcc4", 0.2, 0.5)
    tl = mat("taillight", "#ff3030", 0.3, emit="#ff1a1a", emit_strength=6.0) if not parked else mat("taillight_off", "#5a1a1a", 0.3)
    for dx in (-1.2, 1.2):
        B("Headlight", (0.8, 0.35, 0.1), (x + dx, 1.45, z + 3.62), hl, gp, bevel=0.05)
        B("Taillight", (0.7, 0.3, 0.1), (x + dx, 1.5, z - 3.62), tl, gp, bevel=0.05)
    for dx in (-1.55, 1.55):
        for dz in (-2.3, 2.3):
            w = C("Wheel", 0.62, 0.5, (x + dx, 0.62, z + dz), M["iron"], gp, segs=16, axis="X")
            w.name = f"Wheel_{'L' if dx > 0 else 'R'}{'F' if dz > 0 else 'B'}"
    return gp


def car():
    r6.reset()
    M = mats()
    car_body(empty("car"), M, 0, 0)
    r6.export(os.path.join(OUT, "car.glb"))


def bus():
    r6.reset()
    M = mats()
    root = empty("bus")
    B("Body", (3.8, 4.2, 16.0), (0, 2.6, 0), mat("carpaint", "#2f6a8a", 0.35, 0.3), root, bevel=0.35)
    B("Stripe", (3.86, 0.4, 15.6), (0, 1.5, 0), mat("bus_stripe", "#e8c23a", 0.4), root, bevel=0.1)
    win = mat("buswindow", "#ffe6b0", 0.3, emit="#ffd28a", emit_strength=2.2)
    for sx in (-1, 1):
        for k in range(6):
            B("BusWin", (0.1, 1.5, 2.0), (sx * 1.92, 3.3, -6.2 + k * 2.3), win, root)
    B("Windshield", (3.3, 1.8, 0.1), (0, 3.4, 8.0), M["glass"], root)
    B("DestSign", (2.6, 0.45, 0.12), (0, 4.45, 8.0), mat("destsign", "#ffb03a", 0.3, emit="#ff9a1a", emit_strength=5.0), root)
    for dx in (-1.4, 1.4):
        B("Headlight", (0.7, 0.4, 0.1), (dx, 1.2, 8.02), mat("headlight", "#fff6dc", 0.2, emit="#fff1c8", emit_strength=10.0), root)
        B("Taillight", (0.6, 0.6, 0.1), (dx, 1.4, -8.02), mat("taillight", "#ff3030", 0.3, emit="#ff1a1a", emit_strength=6.0), root)
    for dz in (-5.5, 5.0):
        for dx in (-1.7, 1.7):
            C("Wheel", 0.8, 0.6, (dx, 0.8, dz), M["iron"], root, segs=16, axis="X").name = f"Wheel_{dx}_{dz}"
    r6.export(os.path.join(OUT, "bus.glb"))


def tram():
    r6.reset()
    M = mats()
    root = empty("tram")
    paint = mat("carpaint", "#8a2f36", 0.35, 0.3)
    win = mat("buswindow", "#ffe6b0", 0.3, emit="#ffd28a", emit_strength=2.2)
    for zc in (-7.2, 7.2):
        B("Car", (3.6, 3.8, 13.8), (0, 2.6, zc), paint, root, bevel=0.4)
        B("Skirt", (3.66, 0.6, 13.4), (0, 0.85, zc), mat("tram_skirt", "#e7dcc6", 0.5), root, bevel=0.1)
        for sx in (-1, 1):
            for j in range(5):
                B("TramWin", (0.1, 1.6, 2.1), (sx * 1.82, 3.2, zc - 5 + j * 2.5), win, root)
    B("Joint", (3.2, 3.2, 1.0), (0, 2.6, 0), M["iron"], root, bevel=0.2)
    for zc in (14.1, -14.1):
        B("Windshield", (3.0, 1.8, 0.1), (0, 3.3, zc), M["glass"], root)
    B("Pantograph", (0.1, 1.6, 2.0), (0, 5.4, 4.0), M["iron"], root)
    B("PantoBar", (1.6, 0.1, 0.1), (0, 6.2, 4.0), M["metal"], root)
    for dx in (-1.2, 1.2):
        B("Headlight", (0.6, 0.4, 0.1), (dx, 1.4, 14.12), mat("headlight", "#fff6dc", 0.2, emit="#fff1c8", emit_strength=10.0), root)
        B("Taillight", (0.5, 0.4, 0.1), (dx, 1.4, -14.12), mat("taillight", "#ff3030", 0.3, emit="#ff1a1a", emit_strength=6.0), root)
    r6.export(os.path.join(OUT, "tram.glb"))


def umbrella():
    """Held umbrella: shaft along +Y from the hand, 8-panel canopy. Canopy material 'canopy' is recoloured."""
    r6.reset()
    root = empty("umbrella")
    can = mat("canopy", "#2d6cdf", 0.5)
    iron = mat("iron", "#24262c", 0.45, 0.6)
    C("Shaft", 0.06, 3.4, (0, 1.6, 0), iron, root, segs=8)
    C("Canopy", 2.3, 1.0, (0, 3.4, 0), can, root, segs=8, r2=0.12)
    C("CanopyRim", 2.32, 0.08, (0, 2.9, 0), can, root, segs=8)
    C("Tip", 0.07, 0.5, (0, 4.1, 0), iron, root, segs=6)
    box("Handle", (0.14, 0.14, 0.4), T(0, -0.1, 0.12), iron, root, bevel=0.05)
    r6.export(os.path.join(OUT, "umbrella.glb"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    args = [a for a in sys.argv[1:] if a != "--"]
    cfgp = next((a for a in args if a.endswith(".json")), os.path.join(HERE, "..", "cities", "greywick.json"))
    only = [a for a in args if not a.endswith(".json")]
    CFG.update(json.load(open(cfgp)))
    R.seed(CFG["seed"])
    if CFG.get("style") == "seaside":  # daytime seaside town (blender/city_seaside.py): set + variants, real-geometry windows
        import city_seaside
        for v in [None] + list(CFG.get("variants", {})):
            city_seaside.build(CFG, OUT, v)
        sys.exit(0)
    L.update({"lamps": [], "neon": [], "signals": [], "steam": [], "panels": [], "billboard": None, "holes": [], "beacons": [], "trees": [], "shops": []})
    for name, fn in (("car", car), ("bus", bus), ("tram", tram), ("umbrella", umbrella), ("set", lambda: build_set(cfgp))):
        if not only or name in only:
            fn()
    for f in (f"{CFG['name']}.glb", "car.glb", "bus.glb", "tram.glb", "umbrella.glb"):
        p = os.path.join(OUT, f)
        if os.path.exists(p):
            print(f, os.path.getsize(p) // 1024, "KB")
