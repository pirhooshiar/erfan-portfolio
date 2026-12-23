"""Meme-dub cast: one-off characters for Blokko meme dubs (not the recurring crew).

    python3 cast/meme/build_meme.py                 # every cast/meme/*.json -> assets/cast/meme/<id>.glb
    python3 cast/meme/build_meme.py -- pledge_teacher

Same R6 rig + castlib_v2 builder as cast v2 (every pose / face / shot feature works). Adds a few pieces the v2 library
does not have yet: a hijab (head scarf that frames the face and drapes over the shoulders), an abaya skirt, a toy pilot
cap and painted cheek stripes. Specs: cast/meme/<id>.json (same format as cast/v2). Use in a shot:
{"asset": "cast/meme/<id>", "wear": <the spec's wear>}; meme_wear.json holds every wear block.
"""
import json
import glob
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import castlib  # noqa: E402
import castlib_v2  # noqa: E402
import hair_clump  # noqa: E402
from castlib import fixed  # noqa: E402
from r6 import box, cyl, sculpt, sphere, star, torus  # noqa: E402
from build_assets import HZ  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "assets", "cast", "meme")
hair_clump.HATS.setdefault("pilot_cap", "cap")  # hair under the pilot cap lies flat like under a cap


def g_hijab(P, a):
    """Head scarf: snug over the crown, back and sides of the head, a soft rim framing the face (the face stays clear),
    wrapped under the chin and draped over the shoulders, with a pointed drape down the chest and back."""
    c = fixed("hijab", a["color"], a.get("rough", 0.85))
    h = P["head"]
    sculpt("Hijab", [("ball", (1.56, 1.62, 1.08), (0, 0.12, HZ + 0.4), None),          # crown
                     ("ball", (1.46, 1.3, 0.62), (0, -0.2, HZ + 0.66), None),          # over the forehead
                     ("ball", (1.5, 1.1, 1.5), (0, 0.42, HZ + 0.02), None),            # back of the head
                     ("ball", (0.34, 1.18, 1.42), (0.74, 0.06, HZ + 0.0), None),       # sides, just outside the cheeks
                     ("ball", (0.34, 1.18, 1.42), (-0.74, 0.06, HZ + 0.0), None),
                     ("ball", (1.5, 1.3, 0.56), (0, 0.12, HZ - 0.74), None)],          # wrap under the chin / round the neck
           c, h, voxel=0.035, smooth=10, decimate=0.5)
    torus("HijabRim", 0.69, 0.1, (0, -0.5, HZ + 0.06), c, h, rot=(90, 0, 0), segs=(36, 8))
    t = P["torso"]
    sculpt("HijabDrape", [("ball", (2.3, 1.36, 0.52), (0, 0.04, 3.98), None),
                          ("box", (1.3, 0.16, 0.9), (0, -0.58, 3.5), None),
                          ("box", (0.7, 0.16, 0.6), (0, -0.6, 3.05), (0, 45, 0)),
                          ("box", (1.7, 0.16, 1.0), (0, 0.6, 3.45), (6, 0, 0))],
           c, t, voxel=0.04, smooth=6, decimate=0.5)
    if a.get("pin"):
        sphere("HijabPin", 0.07, (0.42, -0.62, HZ - 0.62), fixed("hijabpin", a["pin"], 0.3, 0.6), h, segs=8)


def g_hijab_soft(P, a):
    """Softer hijab (grape dub): hugs the skull instead of a round shell, comes down to just above the brows, wraps the
    cheeks and passes under the chin (so it frames the face from the front), then falls in a soft cowl over the
    shoulders and down the chest. Reads as cloth, not a helmet. Head: cylinder r 0.62, h 1.22 round HZ."""
    c = fixed("hijab", a["color"], a.get("rough", 0.9))
    h = P["head"]
    sculpt("Hijab", [("ball", (1.44, 1.46, 0.92), (0, 0.1, HZ + 0.5), None),           # crown, close to the skull
                     ("ball", (1.34, 0.9, 0.42), (0, -0.2, HZ + 0.5), None),           # band over the hairline
                     ("ball", (1.42, 1.0, 1.5), (0, 0.4, HZ - 0.02), None),            # back of the head + nape
                     ("ball", (0.34, 0.9, 1.22), (0.58, -0.24, HZ - 0.1), None),       # cheeks: frames the face
                     ("ball", (0.34, 0.9, 1.22), (-0.58, -0.24, HZ - 0.1), None),
                     ("ball", (1.24, 1.06, 0.44), (0, -0.18, HZ - 0.66), None)],        # wrapped under the chin
           c, h, voxel=0.03, smooth=12, decimate=0.5)
    t = P["torso"]
    sculpt("HijabDrape", [("ball", (2.2, 1.3, 0.5), (0, 0.06, 4.0), None),               # over the shoulders
                          ("ball", (1.5, 0.3, 1.3), (0, -0.56, 3.45), None),            # cowl down the chest
                          ("ball", (0.8, 0.26, 0.7), (0, -0.58, 2.85), None),           # soft point
                          ("ball", (1.8, 0.3, 1.3), (0, 0.6, 3.4), None)],              # back panel
           c, t, voxel=0.04, smooth=8, decimate=0.5)


def g_abaya(P, a):
    """Long loose dress to the ankles: a skirt round each leg (no trim), a front seam line."""
    c = fixed("abaya", a["color"], 0.8)
    for side, x in (("Left", 0.5), ("Right", -0.5)):
        leg = P[side + "Leg"]
        box(f"{side}AbayaSkirt", (1.2, 1.2, 1.7), (x, 0.03, 1.2), c, leg, bevel=0.1)
    if a.get("trim"):
        tm = fixed("abayatrim", a["trim"], 0.6)
        for side, x in (("Left", 0.5), ("Right", -0.5)):
            box(f"{side}AbayaHem", (1.23, 1.23, 0.1), (x, 0.03, 0.42), tm, P[side + "Leg"], bevel=0.04)


def a_pilot_cap(P, a):
    """Toy pilot / captain cap: navy crown flaring to a white top, shiny black peak, gold band and a gold wing badge."""
    h = P["head"]
    navy = fixed("pilotcap", a.get("color", "#1f2a4a"), 0.55)
    top = fixed("pilottop", a.get("top", "#f4f4f2"), 0.5)
    peak = fixed("pilotpeak", "#111216", 0.25, 0.2)
    gold = fixed("pilotgold", "#e8b84a", 0.3, 0.8)
    cyl("PilotCrown", 0.68, 0.42, (0, 0.04, HZ + 0.7), navy, h, bevel=0.1, radius2=0.82)
    cyl("PilotTop", 0.86, 0.14, (0, 0.06, HZ + 0.96), top, h, bevel=0.05)
    cyl("PilotBand", 0.71, 0.12, (0, 0.04, HZ + 0.55), peak, h, bevel=0.03)
    box("PilotPeak", (1.2, 0.62, 0.08), (0, -0.82, HZ + 0.47), peak, h, bevel=0.03, rot=(-14, 0, 0))
    box("PilotCord", (1.06, 0.06, 0.06), (0, -0.74, HZ + 0.6), gold, h, bevel=0.0)
    sphere("PilotBadge", 0.12, (0, -0.78, HZ + 0.76), gold, h, scale=(1, 0.5, 1), segs=10)
    for sx in (-1, 1):
        box(f"PilotWing{sx}", (0.3, 0.05, 0.08), (sx * 0.2, -0.79, HZ + 0.78), gold, h, bevel=0.0, rot=(0, sx * -12, 0))


def a_cheek_stripes(P, a):
    """Face paint: two stripes on each cheek (e.g. green + white), below the eyes."""
    h = P["head"]
    cols = a.get("colors", ["#1f8a4c", "#ffffff"])
    for sx in (-1, 1):
        for i, col in enumerate(cols):
            az = math.radians(sx * (40 + i * 9))
            r = 0.655
            box(f"Cheek{sx}_{i}", (0.1, 0.05, 0.32), (math.sin(az) * r, -math.cos(az) * r, HZ - 0.22),
                fixed("paint_" + col.lstrip("#"), col, 0.5), h, bevel=0.0, rot=(0, 0, -math.degrees(az)))


def a_cap_fwd(P, a):
    """School cap with a short curved brim to the FRONT (the v2 cap's long brim is made to stick out behind)."""
    h = P["head"]
    c = fixed("capfwd", a["color"], 0.6)
    dk = fixed("capfwdbrim", a.get("brim", a["color"]), 0.6)
    sculpt("CapCrown", [("ball", (1.74, 1.8, 1.0), (0, 0.04, HZ + 0.62), None)], c, h, voxel=0.035, smooth=5, decimate=0.5)
    sphere("CapButton", 0.12, (0, 0.04, HZ + 1.12), dk, h)
    sculpt("CapBrim", [("box", (1.3, 0.62, 0.09), (0, -0.98, HZ + 0.5), (-12, 0, 0))], dk, h, voxel=0.03, smooth=3, decimate=0.6)


castlib_v2.GARMENTS.update({"hijab": g_hijab, "hijab_soft": g_hijab_soft, "abaya": g_abaya})
castlib_v2.ACCESSORIES.update({"pilot_cap": a_pilot_cap, "cheek_stripes": a_cheek_stripes, "cap_fwd": a_cap_fwd})
hair_clump.HATS.setdefault("cap_fwd", "cap")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    wear = {}
    for f in sorted(glob.glob(os.path.join(HERE, "*.json"))):
        if os.path.basename(f) == "meme_wear.json":
            continue
        s = json.load(open(f))
        wear[s["id"]] = {"asset": f"cast/meme/{s['id']}", "wear": s["wear"], "scale": s["build"].get("scale", 1.0)}
        if only and s["id"] not in only:
            continue
        p = os.path.join(OUT, f"{s['id']}.glb")
        castlib_v2.build(s, p)
        kb = os.path.getsize(p) // 1024
        print(f"{s['id']:24s} {kb} KB")
        assert kb < 2048
    json.dump(wear, open(os.path.join(HERE, "meme_wear.json"), "w"), indent=1)
