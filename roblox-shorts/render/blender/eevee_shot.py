"""Render a Blokko shot JSON in Blender Eevee (GPU) with a sunny daytime look.

Route: the Three.js stage stays the single source of motion. blender/bake_shot.js runs it headless and bakes
  out/bake/<shot>/scene.glb + frames.json + images/   (dressed cast, set, props, crowd; per-frame node matrices,
                                                       camera, face swaps, gray/glow)
and this script replays that bake in Blender with its own sky, sun, ground, PBR materials, AO, bloom and DOF.
So poses, walks, face swaps, blinks, lip flap and camera moves match the Three.js render frame for frame.

  blender -b -P blender/eevee_shot.py -- --shot shots/part1_v2/l04p_bat_promo.json --frames 0-115 --out out/eevee/l04p
  python blender/eevee_shot.py --shot ... (pip bpy works too)

Options: --frames a-b | --out DIR | --samples N (Eevee TAA samples, default 64) | --res 540x960 or 0.5
         --engine eevee|cycles (cycles = fallback, e.g. no GPU) --device CPU|CUDA|OPTIX|HIP (cycles only)
         --bake DIR (default out/bake/<name>) --rebake | --look sunny_day | --fstop F (default from shot bokeh)
         --motion-blur | --hdri FILE.hdr/.exr (instead of the procedural sky) | --no-textures (procedural materials)
         --jpg (write JPG instead of PNG) | --save-blend FILE (save the built scene for a look in the Blender UI)
Textures: blender/textures/ (git-ignored), filled by `python blender/fetch_textures.py` (Poly Haven, CC0).
Without them every surface falls back to procedural Blender materials (same layout, less detail).
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
TEXDIR = os.path.join(HERE, "textures")
C = Matrix.Rotation(math.pi / 2, 4, "X")  # Three.js (Y up) -> Blender (Z up): (x, y, z) -> (x, -z, y)
CI = C.inverted()


def hexrgb(h, a=None):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]  # sRGB -> linear
    return (*c, 1.0) if a is None else (*c, a)


def three_dir(v):
    """Three.js direction -> Blender direction."""
    return Vector((v[0], -v[2], v[1])).normalized()


def use_nodes(idb):
    """Node trees exist by default in Blender 5.x (use_nodes is deprecated there); 4.x needs the switch."""
    if getattr(idb, "node_tree", None) is None or (bpy.app.version < (5, 0, 0) and hasattr(idb, "use_nodes")):
        idb.use_nodes = True


def setp(obj, **kw):
    """Set attributes that exist in this Blender version, ignore the rest (4.2 LTS .. 5.x)."""
    for k, v in kw.items():
        if hasattr(obj, k):
            try:
                setattr(obj, k, v)
            except Exception as e:  # noqa: BLE001
                print(f"  (skip {k}: {e})")


# ------------------------------------------------------------------ args
def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--shot", required=True)
    p.add_argument("--frames", default=None)
    p.add_argument("--out", default=None)
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--res", default=None)
    p.add_argument("--engine", default="eevee", choices=["eevee", "cycles"])
    p.add_argument("--device", default="CPU")
    p.add_argument("--bake", default=None)
    p.add_argument("--rebake", action="store_true")
    p.add_argument("--look", default=None, help="sunny_day (default) | snow_day (default for shots lit snow_day)")
    p.add_argument("--fstop", type=float, default=None)
    p.add_argument("--motion-blur", action="store_true")
    p.add_argument("--hdri", default=None)
    p.add_argument("--sky", default="toon", choices=["toon", "physical"])
    p.add_argument("--no-cast", action="store_true")
    p.add_argument("--no-powers", action="store_true", help="plain Three.js sprite FX, no cinematic powers (web/powers.js)")
    p.add_argument("--haze", action="store_true")
    p.add_argument("--skip-existing", action="store_true", help="keep frames already rendered (resume after a crash)")
    p.add_argument("--no-bloom", action="store_true")
    p.add_argument("--no-textures", action="store_true")
    p.add_argument("--jpg", action="store_true")
    p.add_argument("--save-blend", default=None)
    p.add_argument("--fast", action="store_true", help="daily preset: no raytracing/fast GI, smaller shadow maps, no overscan")
    p.add_argument("--no-dress", action="store_true", help="skip blender/set_dress.py (town + extra fair dressing)")
    p.add_argument("--look2", action="store_true", help="Look v2 (blender/look2.py): Roblox material library, raytraced "
                   "'Future lighting', light pools, rim light, haze, auto DOF, motion blur, grade. Overrides --fast's quality cuts")
    p.add_argument("--quality", default=None, choices=["fast", "std", "pro"], help="fast = --fast, pro = --look2")
    p.add_argument("--no-motion-blur", action="store_true", help="look2: no motion blur")
    p.add_argument("--look2-off", default="", help="look2: comma list of parts to skip (haze,rt,gi,mb,pools,dof,rim) for speed")
    return p.parse_args(argv)


# ------------------------------------------------------------------ bake (Three.js -> glb + frames.json)
def ensure_bake(a, shot, f0, f1):
    bdir = os.path.abspath(a.bake or os.path.join(ROOT, "out", "bake", shot["name"]))
    fj = os.path.join(bdir, "frames.json")
    ok = os.path.exists(fj) and not a.rebake
    if ok:
        with open(fj, encoding="utf-8") as fh:
            head = json.load(fh)
        ok = head["f0"] <= f0 and head["f1"] >= f1 and head.get("look") == a.look and head.get("cast", False) == (not a.no_cast) \
            and "fxTex" in head and head.get("powers", True) == (not a.no_powers)  # older bakes (no FX) get redone
    if not ok:
        node = os.environ.get("NODE", shutil.which("node") or "node")
        cmd = [node, os.path.join(HERE, "bake_shot.js"), os.path.abspath(a.shot), "--frames", f"{f0}-{f1}",
               "--look", a.look, "--out", bdir] + (["--no-cast"] if a.no_cast else []) + (["--no-powers"] if a.no_powers else [])
        print("baking:", " ".join(cmd))
        subprocess.run(cmd, check=True, cwd=ROOT)
    with open(fj, encoding="utf-8") as fh:
        return bdir, json.load(fh)


# ------------------------------------------------------------------ materials
def tex_set(name):
    """Downloaded PBR set blender/textures/<name>/{diff,rough,disp}.(jpg|png) or None."""
    d = os.path.join(TEXDIR, name)
    if not os.path.isdir(d):
        return None
    out = {}
    for k in ("diff", "rough", "disp", "nor_gl"):
        for ext in (".jpg", ".png"):
            f = os.path.join(d, k + ext)
            if os.path.exists(f):
                out[k] = f
    return out if "diff" in out else None


def img_node(nt, path, non_color=False, box=True):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(path, check_existing=True)
    if non_color:
        n.image.colorspace_settings.name = "Non-Color"
    if box:
        n.projection = "BOX"
        n.projection_blend = 0.25
    return n


def bsdf_of(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def pbr_surface(m, kind, scale, tint=None, overlay=None, use_tex=True, bump=0.35, rough=None):
    """Give material m a textured surface in world/object space (box projection: the merged set has no UVs).
    kind: grass | paving | brick | wood. tint: flat colour multiplied in. overlay: keep this flat colour and only
    overlay the texture's light/dark detail (keeps the Roblox palette)."""
    use_nodes(m)
    nt = m.node_tree
    b = bsdf_of(m)
    if b is None:
        return
    for l in list(b.inputs["Base Color"].links) + list(b.inputs["Roughness"].links) + list(b.inputs["Normal"].links):
        nt.links.remove(l)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1 / scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    T = tex_set(kind) if use_tex else None
    if T:
        col = img_node(nt, T["diff"])
        nt.links.new(mp.outputs["Vector"], col.inputs["Vector"])
        col_out = col.outputs["Color"]
        height = None
        if "disp" in T:
            hd = img_node(nt, T["disp"], True)
            nt.links.new(mp.outputs["Vector"], hd.inputs["Vector"])
            height = hd.outputs["Color"]
        if "rough" in T:
            rn = img_node(nt, T["rough"], True)
            nt.links.new(mp.outputs["Vector"], rn.inputs["Vector"])
            nt.links.new(rn.outputs["Color"], b.inputs["Roughness"])
        if height is None:
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(col_out, bw.inputs[0])
            height = bw.outputs[0]
    else:
        col_out, height = procedural(nt, mp.outputs["Vector"], kind)
    if overlay is not None:  # flat palette colour + texture detail
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(col_out, bw.inputs[0])
        lv = nt.nodes.new("ShaderNodeMapRange")  # normalise detail around mid grey
        lv.inputs["From Min"].default_value, lv.inputs["From Max"].default_value = (0.05, 0.6) if T else (0.0, 1.0)
        lv.inputs["To Min"].default_value, lv.inputs["To Max"].default_value = 0.2, 0.8
        nt.links.new(bw.outputs[0], lv.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "OVERLAY"
        mix.inputs["Factor"].default_value = 0.55
        mix.inputs[6].default_value = overlay
        nt.links.new(lv.outputs["Result"], mix.inputs[7])
        col_out = mix.outputs[2]
    elif tint is not None:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(col_out, mix.inputs[6])
        mix.inputs[7].default_value = tint
        col_out = mix.outputs[2]
    nt.links.new(col_out, b.inputs["Base Color"])
    if rough is not None and not b.inputs["Roughness"].links:
        b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(height, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    setp(b.inputs["Specular IOR Level"], default_value=0.35)


def procedural(nt, vec, kind):
    """No downloaded textures: Blender procedural stand-ins. Returns (colour socket, height socket)."""
    N = nt.nodes.new
    ramp_col = N("ShaderNodeValToRGB")
    cr = ramp_col.color_ramp
    if kind == "grass":
        nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
        fine = N("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 60.0; fine.inputs["Detail"].default_value = 4
        nt.links.new(vec, nz.inputs["Vector"]); nt.links.new(vec, fine.inputs["Vector"])
        mx = N("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"
        nt.links.new(nz.outputs["Fac"], mx.inputs[0]); mx.inputs[1].default_value = 0.6
        add = N("ShaderNodeMath"); add.operation = "MULTIPLY"; add.inputs[1].default_value = 0.4
        nt.links.new(fine.outputs["Fac"], add.inputs[0]); nt.links.new(add.outputs[0], mx.inputs[2])
        cr.elements[0].color, cr.elements[1].color = hexrgb("#4f9a35"), hexrgb("#a3d46a")
        cr.elements[0].position, cr.elements[1].position = 0.3, 0.75
        nt.links.new(mx.outputs[0], ramp_col.inputs["Fac"])
        return ramp_col.outputs["Color"], fine.outputs["Fac"]
    if kind == "paving":
        vo = N("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.6
        vc = N("ShaderNodeTexVoronoi"); vc.inputs["Scale"].default_value = 1.6
        nt.links.new(vec, vo.inputs["Vector"]); nt.links.new(vec, vc.inputs["Vector"])
        gap = N("ShaderNodeMapRange"); gap.inputs["From Min"].default_value = 0.0; gap.inputs["From Max"].default_value = 0.08
        nt.links.new(vo.outputs["Distance"], gap.inputs["Value"])
        stone = N("ShaderNodeValToRGB"); stone.color_ramp.elements[0].color = hexrgb("#a89a86"); stone.color_ramp.elements[1].color = hexrgb("#d9ccb6")
        nt.links.new(vc.outputs["Color"], stone.inputs["Fac"])
        mix = N("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(gap.outputs["Result"], mix.inputs["Factor"])
        mix.inputs[6].default_value = hexrgb("#6e6458")
        nt.links.new(stone.outputs["Color"], mix.inputs[7])
        return mix.outputs[2], gap.outputs["Result"]
    if kind == "brick":
        br = N("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.025; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.2
        br.inputs["Color1"].default_value = hexrgb("#b5b5b5"); br.inputs["Color2"].default_value = hexrgb("#8e8e8e")
        br.inputs["Mortar"].default_value = hexrgb("#e6e6e6")
        nt.links.new(vec, br.inputs["Vector"])
        return br.outputs["Color"], br.outputs["Fac"]
    # wood
    wv = N("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.inputs["Scale"].default_value = 2.0
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 4
    nt.links.new(vec, wv.inputs["Vector"])
    cr.elements[0].color, cr.elements[1].color = hexrgb("#5a5a5a"), hexrgb("#a0a0a0")
    nt.links.new(wv.outputs["Fac"], ramp_col.inputs["Fac"])
    return ramp_col.outputs["Color"], wv.outputs["Fac"]


SET_SURF = {  # set material name -> (kind, texture size in studs)
    "benchwood": ("wood", 3.0), "planter": ("wood", 3.0), "hay": ("wood", 4.0),
    "bld0": ("brick", 3.0), "bld1": ("brick", 3.0), "bld2": ("brick", 3.0), "bld3": ("brick", 3.0), "bld4": ("brick", 3.0),
    "hill": ("grass", 10.0), "wbrick0": ("brick", 3.0), "wbrick1": ("brick", 3.0), "wbrick2": ("brick", 3.0),
}


EXTRA_SURF = {}


def style_materials(use_tex):
    for m in bpy.data.materials:
        if m.node_tree is None:
            continue
        base = m.name.split(".")[0]
        b = bsdf_of(m)
        if b is None:
            continue
        if base in SET_SURF or base in EXTRA_SURF:
            kind, sc = SET_SURF.get(base) or EXTRA_SURF[base]
            col = tuple(b.inputs["Base Color"].default_value)
            pbr_surface(m, kind, sc, overlay=col, use_tex=use_tex, bump=0.25 if kind != "grass" else 0.4)
        elif base.startswith("act_"):
            # Roblox plastic: a touch more specular sheen; skin stays matte-ish (never yellow: colours come from the bake)
            setp(b.inputs["Specular IOR Level"], default_value=0.45)
        if m.blend_method == "BLEND" or base.startswith("dyn_"):
            setp(m, surface_render_method="DITHERED", use_transparent_shadow=True)
            if base.startswith("dyn_"):  # face decals / screens: no shadow of their own
                setp(m, shadow_method="NONE")


def add_ground(use_tex, snow=False):
    """Plaza disc (paving) + grass field, like web/scene.js ground(); snow: one bright snow field instead."""
    if snow:
        bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -0.01))
        g = bpy.context.object; g.name = "Snow"
        m = bpy.data.materials.new("snow"); use_nodes(m)
        b = bsdf_of(m); b.inputs["Base Color"].default_value = hexrgb("#f2f6fb"); b.inputs["Roughness"].default_value = 0.8
        setp(b.inputs["Specular IOR Level"], default_value=0.3)
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        g.data.materials.append(m)
        return
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=60, fill_type="NGON", location=(0, 0, 0.0))
    plaza = bpy.context.object; plaza.name = "Plaza"
    mp = bpy.data.materials.new("plaza"); use_nodes(mp)
    pbr_surface(mp, "paving", 5.0, tint=hexrgb("#f0e2cc"), use_tex=use_tex, bump=0.5, rough=0.85)
    plaza.data.materials.append(mp)
    bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -0.02))
    grass = bpy.context.object; grass.name = "Grass"
    mg = bpy.data.materials.new("grass"); use_nodes(mg)
    pbr_surface(mg, "grass", 6.0, tint=hexrgb("#c8f0a0"), use_tex=use_tex, bump=0.5, rough=0.95)
    grass.data.materials.append(mg)


# ------------------------------------------------------------------ world / light / camera
LOOKS = {  # mirrors web/scene.js LOOKS.sunny_day (Three.js directions)
    "sunny_day": {"sun_dir": [-0.5, 0.8, 0.55], "sun_col": "#fff2e0", "sun_w": 4.2, "sky_w": 0.32,
                  "rim_dir": [0.55, 0.45, -0.7], "rim_col": "#ffe0b0", "rim_w": 1.6,
                  "fog": "#f1e4cf", "fog_range": [120, 420], "cloud": "#ffffff", "cloud_shadow": "#b9c9de", "cloud_k": 1.6,
                  "sky_top": "#2f7fe0", "sky_hor": "#bfe0fb", "sky_k": 1.0, "amb_neutral": 0.55, "amb_col": "#e8e2d8"},
    # dense city: lower side sun and less fill, so every window, balcony and slab gets a shadow; cool, deeper distance
    "city_day": {"sun_dir": [-0.75, 0.62, 0.42], "sun_col": "#ffe9cc", "sun_w": 4.0, "sky_w": 0.3,
                 "rim_dir": [0.55, 0.45, -0.7], "rim_col": "#ffe0b0", "rim_w": 1.2,
                 "fog": "#a8c8e8", "fog_range": [110, 480], "cloud": "#ffffff", "cloud_shadow": "#a9bdd8", "cloud_k": 1.5,
                 "sky_top": "#1f6fd6", "sky_hor": "#8fc4f0", "sky_k": 1.0, "amb_neutral": 0.34, "amb_col": "#dde4f0", "exposure": -0.08},
    # the Big Freeze (web/scene.js LOOKS.snow_day): ice-blue sky, cool white sun (Three 3.4 vs 3.9 sunny), pale haze;
    # a touch less exposure so snow stays white (not clipped) and never goes grey: ground is a bright snow field
    "snow_day": {"sun_dir": [-0.5, 0.8, 0.55], "sun_col": "#eef5ff", "sun_w": 3.7, "sky_w": 0.32,
                 "rim_dir": [0.55, 0.45, -0.7], "rim_col": "#cfe6ff", "rim_w": 1.5,
                 "fog": "#e4eef8", "fog_range": [90, 360], "cloud": "#f4f8fc", "cloud_shadow": "#c4d2e2", "cloud_k": 1.5,
                 "sky_top": "#6fa8e0", "sky_hor": "#e6f2fc", "sky_k": 1.0, "amb_neutral": 0.5, "amb_col": "#e4ecf6",
                 "exposure": -0.12, "snow": True},
    # Part 1 v4 "Channel Nine" (web/scene.js LOOKS of the same names): moonlit town square, kid's bedroom at night,
    # Max's gold lair (indoor: dark sky, warm key), golden hour street. Practical lamps come from shot["lights"].
    # night looks: "fill_w"/"fill_col" = a soft, shadowless key that rides with the camera (up-left of it) and is
    # light-linked to the characters only (falls back to lighting everything if light linking is missing), so faces
    # and outfits read while the set keeps its night mood (the same trick as a studio "character light")
    "night_town": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#9fb4ff", "sun_w": 1.4, "sky_w": 0.1,
                   "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#ffb36a", "rim_w": 1.1,
                   "fog": "#1c2850", "fog_range": [50, 260], "cloud": "#2a3a66", "cloud_shadow": "#1a2448", "cloud_k": 0.7,
                   "sky_top": "#0b1636", "sky_hor": "#2c3f78", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#4a5488",
                   "fill_w": 1.6, "fill_col": "#c8d4ff"},
    # moonlight blue key through the window (from behind-left, high), the warm bedside lamp comes from shot["lights"],
    # cool ambient lifted, a lavender character fill from the camera side and a blue moon rim
    "night_room": {"sun_dir": [-0.3, 0.75, -0.6], "sun_col": "#9fb2ff", "sun_w": 1.5, "sky_w": 0.1,
                   "rim_dir": [-0.45, 0.45, -0.75], "rim_col": "#9fc0ff", "rim_w": 1.4,
                   "fog": "#1c2850", "fog_range": [60, 300], "cloud": "#2a3a66", "cloud_shadow": "#1a2448", "cloud_k": 0.7,
                   "sky_top": "#0b1636", "sky_hor": "#2c3f78", "sky_k": 1.0, "amb_neutral": 0.5, "amb_col": "#56609a",
                   "fill_w": 2.2, "fill_col": "#d6dcff"},
    "lair": {"sun_dir": [-0.3, 0.9, 0.3], "sun_col": "#ffe2b8", "sun_w": 1.0, "sky_w": 0.1,
             "rim_dir": [0.55, 0.45, -0.7], "rim_col": "#ffc46a", "rim_w": 0.8,
             "fog": "#2a1e0c", "fog_range": [60, 220], "cloud": "#2a1e0c", "cloud_shadow": "#1a1206", "cloud_k": 0.3,
             "sky_top": "#1a1206", "sky_hor": "#3a2a10", "sky_k": 1.0, "amb_neutral": 0.6, "amb_col": "#8a6a46"},
    "golden_hour": {"sun_dir": [-0.62, 0.38, 0.68], "sun_col": "#ffb06a", "sun_w": 3.8, "sky_w": 0.3,
                    "rim_dir": [0.6, 0.35, -0.75], "rim_col": "#ff9447", "rim_w": 2.2,
                    "fog": "#e9a878", "fog_range": [45, 220], "cloud": "#ffe2c6", "cloud_shadow": "#c58c8c", "cloud_k": 1.4,
                    "sky_top": "#3a5cb4", "sky_hor": "#ffb27a", "sky_k": 1.0, "amb_neutral": 0.55, "amb_col": "#f0d8c0"},
    # Gold Door, Gray Door (web/scene.js LOOKS of the same names): pastel sky city, day-50 storm, falling-up rain, cracking dusk
    "sky_day": {"sun_dir": [-0.5, 0.8, 0.55], "sun_col": "#fff1e2", "sun_w": 3.9, "sky_w": 0.32,
                "rim_dir": [0.55, 0.45, -0.7], "rim_col": "#ffd6f0", "rim_w": 1.6,
                "fog": "#f6e6f2", "fog_range": [110, 460], "cloud": "#ffffff", "cloud_shadow": "#e2cdf2", "cloud_k": 1.5,
                "sky_top": "#6fa0ee", "sky_hor": "#ffd9ea", "sky_k": 1.0, "amb_neutral": 0.55, "amb_col": "#f2e6f0"},
    "sky_storm": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#9f90ff", "sun_w": 1.5, "sky_w": 0.1,
                  "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#c7a6ff", "rim_w": 1.4,
                  "fog": "#2c2660", "fog_range": [40, 240], "cloud": "#3c3678", "cloud_shadow": "#1e1a46", "cloud_k": 0.8,
                  "sky_top": "#15123a", "sky_hor": "#4b3f8c", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#5a50a0",
                  "fill_w": 1.8, "fill_col": "#d8d0ff"},
    "sky_rain": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#dfe6f4", "sun_w": 2.4, "sky_w": 0.2,
                 "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#b8c8e8", "rim_w": 1.2,
                 "fog": "#8f9ab0", "fog_range": [40, 260], "cloud": "#c9d0dc", "cloud_shadow": "#7d889c", "cloud_k": 1.1,
                 "sky_top": "#4a5878", "sky_hor": "#a3b0c6", "sky_k": 1.0, "amb_neutral": 0.5, "amb_col": "#b4bccc",
                 "fill_w": 1.0, "fill_col": "#eef2ff"},
    "sky_dusk": {"sun_dir": [-0.6, 0.42, 0.66], "sun_col": "#ffc49a", "sun_w": 3.6, "sky_w": 0.3,
                 "rim_dir": [0.6, 0.35, -0.75], "rim_col": "#ff9fc0", "rim_w": 2.0,
                 "fog": "#e8a8a8", "fog_range": [70, 320], "cloud": "#ffe2d4", "cloud_shadow": "#a984b0", "cloud_k": 1.4,
                 "sky_top": "#3a46a0", "sky_hor": "#ffb49e", "sky_k": 1.0, "amb_neutral": 0.55, "amb_col": "#f0d4d0"},
    # The Small Box (web/scene.js LOOKS of the same names): bold colour at night, never just dark. Night looks keep a
    # strong character fill (light-linked to the cast) so faces read; snow (white) carries the colour of the key.
    "xmas_city": {"sun_dir": [-0.7, 0.66, 0.45], "sun_col": "#e4ebff", "sun_w": 2.3, "sky_w": 0.16,
                  "rim_dir": [0.6, 0.4, -0.7], "rim_col": "#ffb45c", "rim_w": 1.9,
                  "fog": "#33447e", "fog_range": [80, 380], "cloud": "#3a4c98", "cloud_shadow": "#22306c", "cloud_k": 0.8,
                  "sky_top": "#0b1846", "sky_hor": "#46589c", "sky_k": 1.0, "amb_neutral": 0.42, "amb_col": "#b4bede",
                  "fill_w": 2.7, "fill_col": "#fff0dc"},
    "xmas_night": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#a8bcff", "sun_w": 1.6, "sky_w": 0.12,
                   "rim_dir": [0.5, 0.4, -0.75], "rim_col": "#ffbe62", "rim_w": 2.0,
                   "fog": "#2a2f66", "fog_range": [60, 320], "cloud": "#2a3a70", "cloud_shadow": "#1a2450", "cloud_k": 0.7,
                   "sky_top": "#0d1a48", "sky_hor": "#3a3f8e", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#6a6aa0",
                   "fill_w": 2.0, "fill_col": "#ffe8cc"},
    "frost_dusk": {"sun_dir": [-0.55, 0.4, 0.7], "sun_col": "#ffb898", "sun_w": 3.0, "sky_w": 0.28,
                   "rim_dir": [0.6, 0.35, -0.75], "rim_col": "#8fb4ff", "rim_w": 1.8,
                   "fog": "#c88aa8", "fog_range": [70, 330], "cloud": "#e0a0c0", "cloud_shadow": "#7a6aa8", "cloud_k": 1.2,
                   "sky_top": "#2a2c78", "sky_hor": "#ff9a84", "sky_k": 1.0, "amb_neutral": 0.5, "amb_col": "#d0b0d0",
                   "fill_w": 1.0, "fill_col": "#ffe4dc"},
    "frost_night": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#aed8ff", "sun_w": 2.1, "sky_w": 0.14,
                    "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#6fe4ff", "rim_w": 1.8,
                    "fog": "#1f4a7a", "fog_range": [60, 300], "cloud": "#2a4a78", "cloud_shadow": "#13284c", "cloud_k": 0.8,
                    "sky_top": "#071a40", "sky_hor": "#1f5c94", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#5a80b8",
                    "fill_w": 2.0, "fill_col": "#dcefff"},
    "frost_storm": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#d2e4ff", "sun_w": 2.6, "sky_w": 0.22,
                    "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#7fbcff", "rim_w": 1.8,
                    "fog": "#8aa8dc", "fog_range": [26, 150], "cloud": "#a8bce4", "cloud_shadow": "#5a70a8", "cloud_k": 1.0,
                    "sky_top": "#2c4282", "sky_hor": "#86a6dc", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#8aa0d4",
                    "fill_w": 2.4, "fill_col": "#e4eeff"},
    "frost_runway": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#9aa8ff", "sun_w": 1.6, "sky_w": 0.12,
                     "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#ff5adc", "rim_w": 2.2,
                     "fog": "#2a2460", "fog_range": [60, 300], "cloud": "#2a2a66", "cloud_shadow": "#161640", "cloud_k": 0.7,
                     "sky_top": "#0a1036", "sky_hor": "#40307a", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#6a60b0",
                     "fill_w": 2.2, "fill_col": "#f0e8ff"},
    "frost_aurora": {"sun_dir": [-0.45, 0.8, 0.4], "sun_col": "#b4f0e0", "sun_w": 2.0, "sky_w": 0.14,
                     "rim_dir": [0.6, 0.35, -0.7], "rim_col": "#7affc8", "rim_w": 2.2,
                     "fog": "#1a4a6a", "fog_range": [60, 320], "cloud": "#1a4a5a", "cloud_shadow": "#0e2a3a", "cloud_k": 0.7,
                     "sky_top": "#06183e", "sky_hor": "#1f9a8a", "sky_k": 1.0, "amb_neutral": 0.45, "amb_col": "#4a90a8",
                     "fill_w": 2.0, "fill_col": "#e0fff4"},
}
P1V4_SURF = {  # p1v4 set material names -> (kind, size); only for shots on assets/p1v4/* sets (other shots unchanged)
    "paving": ("paving", 5.0), "paving2": ("paving", 5.0), "wood": ("wood", 3.0), "grass": ("grass", 6.0),
}


def light_key_at(keys, t):
    """web/scene.js lightKeyAt: smoothstep multiplier from [{t, v}] (1 when no keys)."""
    if not keys:
        return 1.0
    if t <= keys[0]["t"]:
        return keys[0]["v"]
    for a, b in zip(keys, keys[1:]):
        if t <= b["t"]:
            u = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
            return a["v"] + (b["v"] - a["v"]) * (u * u * (3 - 2 * u))
    return keys[-1]["v"]


def add_practicals(shot):
    """shot["lights"] (lamps, cage glow, walkie light) as Eevee point lights; Three (x, y, z) -> Blender (x, -z, y).
    Returns [(light data, base energy, keys)] for per-frame keys."""
    out = []
    for i, l in enumerate(shot.get("lights") or []):
        ld = bpy.data.lights.new(f"Practical{i}", "POINT")
        ld.color = hexrgb(l.get("color", "#ffc878"))[:3]
        base = 40.0 * l.get("intensity", 40)  # Three candela-ish intensity -> Eevee watts (eyeballed against the stills)
        ld.energy = base
        setp(ld, shadow_soft_size=0.4, use_custom_distance=True, cutoff_distance=float(l.get("dist", 24)) * 1.3)
        ob = bpy.data.objects.new(f"Practical{i}", ld)
        bpy.context.scene.collection.objects.link(ob)
        x, y, z = l["pos"]
        ob.location = (x, -z, y)
        out.append((ld, base, l.get("keys")))
        ob["accent"] = bool(l.get("accent"))
    return out


def link_accents(data):
    """Practical lights marked "accent" (continuity.py: a hero light that only some shots of a scene have) light the
    actors and props only, never the set / ground / set dressing: otherwise every new accent relights the walls and the
    floor, and the same place changes colour from shot to shot. Blender light linking (works in Eevee)."""
    acc = [o for o in bpy.data.objects if o.type == "LIGHT" and o.get("accent")]
    if not acc:
        return
    meta = data.get("meta") or {}
    set_nodes = [bpy.data.objects.get(n) for n, m in meta.items() if m.get("orig") == "set" and not m.get("actor")]
    in_set = set()
    for o in set_nodes:
        if o is not None:
            in_set.add(o.name)
            in_set.update(c.name for c in o.children_recursive)
    coll = bpy.data.collections.new("accent_receivers")
    n = 0
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in in_set and o.name.startswith("N"):  # bake nodes only (actors, props)
            coll.objects.link(o)
            n += 1
    for L in acc:
        L.light_linking.receiver_collection = coll
    print(f"accent lights: {len(acc)} light {n} actor/prop objects only (set: {len(in_set)} objects excluded)")


def build_world(look, hdri, mode="toon"):
    w = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    use_nodes(w)
    nt = w.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out = N("ShaderNodeOutputWorld")
    bg = N("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    if hdri:
        tc = N("ShaderNodeTexCoord")
        env = N("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(os.path.abspath(hdri))
        nt.links.new(tc.outputs["Generated"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.0
        return
    d = three_dir(look["sun_dir"])
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    if mode == "physical":  # Blender's physical sky (5.x multiple scattering / Nishita), dimmed to sit under the sun lamp
        sky = N("ShaderNodeTexSky")
        for t in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
            try:
                sky.sky_type = t
                break
            except TypeError:
                continue
        setp(sky, sun_disc=False, sun_elevation=math.asin(d.z), sun_rotation=math.atan2(d.x, d.y) % (2 * math.pi),
             altitude=200.0, air_density=1.0, aerosol_density=0.6, ozone_density=1.0, sun_direction=d)
        skyk = N("ShaderNodeMixRGB"); skyk.blend_type = "MULTIPLY"; skyk.inputs[0].default_value = 1.0
        nt.links.new(sky.outputs["Color"], skyk.inputs[1]); skyk.inputs[2].default_value = (look["sky_w"],) * 3 + (1,)
        sky_col = skyk.outputs[0]
    else:  # toon sky like the Three.js dome: saturated horizon -> zenith gradient + a warm glow round the sun
        up = N("ShaderNodeMath"); up.operation = "MAXIMUM"; up.inputs[1].default_value = 0.0
        nt.links.new(sep.outputs["Z"], up.inputs[0])
        pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 0.6
        nt.links.new(up.outputs[0], pw.inputs[0])
        grad = N("ShaderNodeValToRGB")
        k = look["sky_k"]
        grad.color_ramp.elements[0].color = (*[v * k for v in hexrgb(look["sky_hor"])[:3]], 1)
        grad.color_ramp.elements[1].color = (*[v * k for v in hexrgb(look["sky_top"])[:3]], 1)
        nt.links.new(pw.outputs[0], grad.inputs["Fac"])
        dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = d
        nt.links.new(tc.outputs["Generated"], dot.inputs[0])
        sd = N("ShaderNodeMath"); sd.operation = "MAXIMUM"; sd.inputs[1].default_value = 0.0
        nt.links.new(dot.outputs["Value"], sd.inputs[0])
        sp = N("ShaderNodeMath"); sp.operation = "POWER"; sp.inputs[1].default_value = 6.0
        nt.links.new(sd.outputs[0], sp.inputs[0])
        glow = N("ShaderNodeMixRGB"); glow.blend_type = "ADD"
        nt.links.new(sp.outputs[0], glow.inputs[0]); nt.links.new(grad.outputs["Color"], glow.inputs[1])
        glow.inputs[2].default_value = (*[v * 0.35 * k for v in hexrgb(look["sun_col"])[:3]], 1)
        sky_col = glow.outputs[0]
    # puffy Roblox clouds: noise on the dome, like the Three.js sky shader (direction -> planar uv over the horizon)
    hz = N("ShaderNodeMath"); hz.operation = "ADD"; hz.inputs[1].default_value = 0.12
    nt.links.new(sep.outputs["Z"], hz.inputs[0])
    comb = N("ShaderNodeCombineXYZ")
    for i, ax in enumerate("XY"):
        dv = N("ShaderNodeMath"); dv.operation = "DIVIDE"
        nt.links.new(sep.outputs[ax], dv.inputs[0]); nt.links.new(hz.outputs[0], dv.inputs[1])
        nt.links.new(dv.outputs[0], comb.inputs[i])
    nz = N("ShaderNodeTexNoise"); nz.noise_dimensions = "2D"
    nz.inputs["Scale"].default_value = 1.1; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(comb.outputs[0], nz.inputs["Vector"])
    puff = N("ShaderNodeMapRange"); puff.interpolation_type = "SMOOTHSTEP"
    puff.inputs["From Min"].default_value, puff.inputs["From Max"].default_value = 0.53, 0.66
    nt.links.new(nz.outputs["Fac"], puff.inputs["Value"])
    lo = N("ShaderNodeMapRange"); lo.interpolation_type = "SMOOTHSTEP"  # fade in above the horizon
    lo.inputs["From Min"].default_value, lo.inputs["From Max"].default_value = 0.0, 0.12
    nt.links.new(sep.outputs["Z"], lo.inputs["Value"])
    hi = N("ShaderNodeMapRange"); hi.interpolation_type = "SMOOTHSTEP"  # and out towards the zenith
    hi.inputs["From Min"].default_value, hi.inputs["From Max"].default_value = 0.9, 0.55
    nt.links.new(sep.outputs["Z"], hi.inputs["Value"])
    m1 = N("ShaderNodeMath"); m1.operation = "MULTIPLY"
    nt.links.new(puff.outputs[0], m1.inputs[0]); nt.links.new(lo.outputs[0], m1.inputs[1])
    m2 = N("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(hi.outputs[0], m2.inputs[1])
    # cloud colour: lit white with a blue-grey underside (second noise sample shifted towards the sun)
    nz2 = N("ShaderNodeTexNoise"); nz2.noise_dimensions = "2D"
    nz2.inputs["Scale"].default_value = 1.1; nz2.inputs["Detail"].default_value = 6; nz2.inputs["Roughness"].default_value = 0.55
    off = N("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (d.x * 0.12, d.y * 0.12, 0)
    nt.links.new(comb.outputs[0], off.inputs[0]); nt.links.new(off.outputs[0], nz2.inputs["Vector"])
    shade = N("ShaderNodeValToRGB")
    shade.color_ramp.elements[0].position, shade.color_ramp.elements[1].position = 0.5, 0.7
    shade.color_ramp.elements[0].color = (*[v * look["cloud_k"] for v in hexrgb(look["cloud"])[:3]], 1)
    shade.color_ramp.elements[1].color = (*[v * look["cloud_k"] * 0.8 for v in hexrgb(look["cloud_shadow"])[:3]], 1)
    nt.links.new(nz2.outputs["Fac"], shade.inputs["Fac"])
    mix = N("ShaderNodeMixRGB")
    nt.links.new(m2.outputs[0], mix.inputs[0]); nt.links.new(sky_col, mix.inputs[1]); nt.links.new(shade.outputs[0], mix.inputs[2])
    # the camera sees the saturated sky; the light it throws on the scene is half neutral warm white, so white hair
    # and shirts stay white instead of going blue (Three.js uses a pale hemisphere light for the same job)
    amb = N("ShaderNodeMixRGB"); amb.inputs[0].default_value = look["amb_neutral"]
    nt.links.new(mix.outputs[0], amb.inputs[1]); amb.inputs[2].default_value = hexrgb(look["amb_col"])
    lp = N("ShaderNodeLightPath")
    cam = N("ShaderNodeMixRGB")
    nt.links.new(lp.outputs["Is Camera Ray"], cam.inputs[0])
    nt.links.new(amb.outputs[0], cam.inputs[1]); nt.links.new(mix.outputs[0], cam.inputs[2])
    nt.links.new(cam.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0


def add_lights(look):
    def sun(name, d3, col, w, angle, shadow=True):
        ld = bpy.data.lights.new(name, "SUN")
        ld.color = hexrgb(col)[:3]
        ld.energy = w
        ld.angle = math.radians(angle)
        setp(ld, use_shadow=shadow, shadow_cascade_max_distance=120.0, shadow_maximum_resolution=0.01,
             use_shadow_jitter=True, shadow_jitter_overblur=10.0, shadow_filter_radius=1.5)
        ob = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(ob)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (-three_dir(d3)).to_track_quat("-Z", "Y")
        return ob
    sun("Sun", look["sun_dir"], look["sun_col"], look["sun_w"], 2.5)
    sun("Rim", look["rim_dir"], look["rim_col"], look["rim_w"], 6.0, shadow=False)


def add_char_fill(look, shot):
    """Character fill (night / dark looks): shadowless sun aimed along the camera from up-left of it (re-aimed every
    frame in main()), light-linked to the actors (materials act_<id>__*). shot["fill"] = {"w", "color"} overrides
    the look (e.g. one dark lair shot). Returns the light object or None."""
    f = shot.get("fill") or {}
    w = f.get("w", look.get("fill_w", 0.0))
    if w <= 0:
        return None
    ld = bpy.data.lights.new("CharFill", "SUN")
    ld.color = hexrgb(f.get("color", look.get("fill_col", "#ffffff")))[:3]
    ld.energy = w
    ld.angle = math.radians(20.0)
    setp(ld, use_shadow=False)
    ob = bpy.data.objects.new("CharFill", ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    actors = [o for o in bpy.data.objects if o.type == "MESH" and any(m and m.name.startswith("act_") for m in o.data.materials)]
    ll = getattr(ob, "light_linking", None)
    if ll is not None and actors:
        col = bpy.data.collections.new("CharFillReceivers")
        for o in actors:
            col.objects.link(o)
        ll.receiver_collection = col
        print(f"character fill {w} light-linked to {len(actors)} actor meshes")
    else:
        print(f"character fill {w} (no light linking: lights everything)")
    return ob


def aim_char_fill(ob, cam):
    """Point the fill along the camera view from 1.5 left / 2 up of the lens (like web/scene.js lights.fill)."""
    R = cam.matrix_world.to_3x3()
    fwd, right, up = R @ Vector((0, 0, -1)), R @ Vector((1, 0, 0)), R @ Vector((0, 1, 0))
    d = (fwd * 8.0 + right * 1.5 - up * 2.0).normalized()
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")


def make_camera(shot, fstop):
    cd = bpy.data.cameras.new("Cam")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24.0
    cd.clip_start, cd.clip_end = 0.1, 1200
    cd.dof.use_dof = fstop > 0
    cd.dof.aperture_fstop = max(fstop, 0.1)
    cd.dof.aperture_blades = 0
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def compositor(scene, look, bloom=True, haze=False):
    """Bloom on bright bits (bulbs, glints) + optional distance haze from the mist pass (--haze; off by default: the
    sets sit well inside the haze range, and the mist maths + glare crashed bpy 5.3 on CPU on the 2nd frame here).
    Blender 5.x compositor node group, with a 4.x fallback (scene.node_tree)."""
    if hasattr(scene, "compositing_node_group"):
        nt = bpy.data.node_groups.new("Post", "CompositorNodeTree")
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scene.compositing_node_group = nt
        out_in = nt.nodes.new("NodeGroupOutput").inputs[0]
        math_id, mix_id = "ShaderNodeMath", "ShaderNodeMix"
    else:
        scene.use_nodes = True
        nt = scene.node_tree
        nt.nodes.clear()
        out_in = nt.nodes.new("CompositorNodeComposite").inputs["Image"]
        math_id, mix_id = "CompositorNodeMath", "CompositorNodeMixRGB"
    rl = nt.nodes.new("CompositorNodeRLayers")
    last = rl.outputs["Image"]
    if haze:
        scene.view_layers[0].use_pass_mist = True
        ms = scene.world.mist_settings
        ms.start, ms.depth, ms.falloff = look["fog_range"][0], look["fog_range"][1] - look["fog_range"][0], "LINEAR"
        fog = nt.nodes.new(mix_id)
        if mix_id == "ShaderNodeMix":
            fog.data_type = "RGBA"
            a_in, b_in, f_in, f_out = fog.inputs[6], fog.inputs[7], fog.inputs["Factor"], fog.outputs[2]
        else:
            a_in, b_in, f_in, f_out = fog.inputs[1], fog.inputs[2], fog.inputs[0], fog.outputs[0]
        fm = nt.nodes.new(math_id); fm.operation = "MULTIPLY"; fm.inputs[1].default_value = 0.55
        sk = nt.nodes.new(math_id); sk.operation = "LESS_THAN"; sk.inputs[1].default_value = 0.999  # no haze on the sky
        fk = nt.nodes.new(math_id); fk.operation = "MULTIPLY"
        nt.links.new(rl.outputs["Mist"], fm.inputs[0]); nt.links.new(rl.outputs["Mist"], sk.inputs[0])
        nt.links.new(fm.outputs[0], fk.inputs[0]); nt.links.new(sk.outputs[0], fk.inputs[1]); nt.links.new(fk.outputs[0], f_in)
        nt.links.new(last, a_in)
        b_in.default_value = (*[v * 1.6 for v in hexrgb(look["fog"])[:3]], 1)
        last = f_out
    if bloom:
        g = nt.nodes.new("CompositorNodeGlare")
        if "Type" in g.inputs:
            g.inputs["Type"].default_value = "Bloom"
            g.inputs["Quality"].default_value = "High"
            g.inputs["Threshold"].default_value = 0.85
            g.inputs["Strength"].default_value = 0.75
            g.inputs["Size"].default_value = 0.7
        else:
            setp(g, glare_type="BLOOM", quality="HIGH", threshold=1.0, mix=-0.65, size=7)
        nt.links.new(last, g.inputs["Image"])
        last = g.outputs["Image"]
    nt.links.new(last, out_in)


def setup_render(scene, a, shot, size):
    r = scene.render
    r.resolution_x, r.resolution_y = size
    r.resolution_percentage = 100
    if os.environ.get("BORDER"):  # "x0,x1,y0,y1" (0-1, y from the bottom): draw only this part, for patching one spot
        r.use_border, r.use_crop_to_border = True, False
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ["BORDER"].split(","))
    r.fps = shot.get("fps", 30)
    r.image_settings.file_format = "JPEG" if a.jpg else "PNG"
    if a.jpg:
        r.image_settings.quality = 95
    r.film_transparent = False
    setp(r, use_motion_blur=a.motion_blur, motion_blur_shutter=0.5)
    vs = scene.view_settings
    for vt, lk in (("AgX", "AgX - Punchy"), ("AgX", "AgX - Medium High Contrast"), ("Filmic", "Medium High Contrast")):
        try:
            vs.view_transform = vt
            vs.look = lk
            break
        except TypeError:
            continue
    vs.exposure = 0.0
    if a.engine == "cycles":
        r.engine = "CYCLES"
        cy = scene.cycles
        cy.samples = a.samples
        cy.use_denoising = True
        cy.device = "GPU" if a.device.upper() != "CPU" else "CPU"
        if cy.device == "GPU":
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = a.device.upper()
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type != "CPU"
        cy.max_bounces = 4
        return
    r.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in r.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    e = scene.eevee
    setp(e, taa_render_samples=a.samples, use_shadows=True, shadow_ray_count=2, shadow_step_count=8,
         use_raytracing=True, ray_tracing_method="SCREEN", fast_gi_method="GLOBAL_ILLUMINATION", use_fast_gi=True,
         fast_gi_distance=4.0, fast_gi_quality=0.5, fast_gi_resolution="2", gi_diffuse_bounces=2,
         use_gtao=True, gtao_distance=2.0, use_bloom=False, use_soft_shadows=True, shadow_cube_size="1024",
         shadow_cascade_size="4096", bokeh_max_size=60.0, motion_blur_steps=2, use_overscan=True, overscan_size=3.0,
         shadow_resolution_scale=1.0)
    if a.fast:
        setp(e, use_raytracing=False, use_fast_gi=False, shadow_cube_size="512", shadow_cascade_size="2048",
             use_overscan=False, shadow_ray_count=1, shadow_step_count=4)
    rto = getattr(e, "ray_tracing_options", None)
    if rto:
        setp(rto, resolution_scale="2", use_denoise=True, screen_trace_quality=0.5)


# ------------------------------------------------------------------ replay
def mat3(e):
    """12 numbers (Three.js column-major affine) -> Blender local matrix."""
    M = Matrix(((e[0], e[3], e[6], e[9]), (e[1], e[4], e[7], e[10]), (e[2], e[5], e[8], e[11]), (0, 0, 0, 1)))
    return C @ M @ CI


def actor_fx_nodes(actor_id):
    """Gray drain + gold rim glow on every material of one actor (like fx.js patchMaterial)."""
    hooks = []
    for m in bpy.data.materials:
        if not m.name.startswith("act_" + actor_id + "__") or m.node_tree is None:
            continue
        nt = m.node_tree
        b = bsdf_of(m)
        if not b:
            continue
        src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        if src:
            nt.links.new(src, hsv.inputs["Color"])
        else:
            hsv.inputs["Color"].default_value = b.inputs["Base Color"].default_value
        nt.links.new(hsv.outputs[0], b.inputs["Base Color"])
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.0
        nt.links.new(lw.outputs["Facing"], pw.inputs[0])
        base = nt.nodes.new("ShaderNodeMath"); base.operation = "ADD"; base.inputs[1].default_value = 0.2  # whole-body glow + rim
        nt.links.new(pw.outputs[0], base.inputs[0])
        gm = nt.nodes.new("ShaderNodeMath"); gm.operation = "MULTIPLY"; gm.inputs[1].default_value = 0.0
        nt.links.new(base.outputs[0], gm.inputs[0])
        b.inputs["Emission Color"].default_value = hexrgb("#ffb000")
        nt.links.new(gm.outputs[0], b.inputs["Emission Strength"])
        hooks.append((hsv, gm))
    return hooks


FX_GAIN_ADD = 1.8   # additive sprites (sparkles, halo, aura, glove glow): a bit stronger than Three.js so they read in sun
FX_TINT = 1.0       # share of a glow sprite that is laid over (not added): keeps its colour saturated in sunlight
FX_GAIN_PUFF = 1.0  # normal-blend sprites (boo puffs, candy bursts): unlit colour, like SpriteMaterial


def fx_material(name, img, additive):
    """Unlit sprite material driven by the object colour (rgb = tint, alpha = opacity), like a Three.js SpriteMaterial.
    additive: Transparent + Emission (adds light, order-free); else alpha-over of the unlit colour."""
    m = bpy.data.materials.new(name)
    use_nodes(m)
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out = N("ShaderNodeOutputMaterial")
    tx = N("ShaderNodeTexImage"); tx.image = img; tx.extension = "CLIP"
    ob = N("ShaderNodeObjectInfo")
    al = N("ShaderNodeMath"); al.operation = "MULTIPLY"
    nt.links.new(tx.outputs["Alpha"], al.inputs[0]); nt.links.new(ob.outputs["Alpha"], al.inputs[1])
    col = N("ShaderNodeVectorMath"); col.operation = "MULTIPLY"
    nt.links.new(tx.outputs["Color"], col.inputs[0]); nt.links.new(ob.outputs["Color"], col.inputs[1])
    em = N("ShaderNodeEmission")
    tr = N("ShaderNodeBsdfTransparent")
    if additive:  # "glow": additive light + a little alpha-over tint so gold stays gold on a bright daylight background
        pm = N("ShaderNodeVectorMath"); pm.operation = "SCALE"
        nt.links.new(col.outputs[0], pm.inputs[0]); nt.links.new(al.outputs[0], pm.inputs["Scale"])
        nt.links.new(pm.outputs[0], em.inputs["Color"])
        em.inputs["Strength"].default_value = FX_GAIN_ADD
        tf = N("ShaderNodeMath"); tf.operation = "MULTIPLY"; tf.inputs[1].default_value = FX_TINT
        nt.links.new(al.outputs[0], tf.inputs[0])
        et = N("ShaderNodeEmission"); nt.links.new(col.outputs[0], et.inputs["Color"])
        tint = N("ShaderNodeMixShader")
        nt.links.new(tf.outputs[0], tint.inputs["Fac"])
        nt.links.new(tr.outputs[0], tint.inputs[1]); nt.links.new(et.outputs[0], tint.inputs[2])
        sh = N("ShaderNodeAddShader")
        nt.links.new(tint.outputs[0], sh.inputs[0]); nt.links.new(em.outputs[0], sh.inputs[1])
    else:
        nt.links.new(col.outputs[0], em.inputs["Color"])
        em.inputs["Strength"].default_value = FX_GAIN_PUFF
        sh = N("ShaderNodeMixShader")
        nt.links.new(al.outputs[0], sh.inputs["Fac"])
        nt.links.new(tr.outputs[0], sh.inputs[1]); nt.links.new(em.outputs[0], sh.inputs[2])
    nt.links.new(sh.outputs[0], out.inputs["Surface"])
    setp(m, surface_render_method="BLENDED", blend_method="BLEND", use_transparent_shadow=True, shadow_method="NONE",
         use_backface_culling=False, show_transparent_back=True, use_transparency_overlap=True)
    return m


class SpriteFX:
    """Three.js sprites/points (sparkles, halo, boo puffs, bursts, aura, embers, glove glow) baked per frame by
    bake.html as rows [tex, additive, x, y, z, sx, sy, r, g, b, opacity]; replayed as camera-facing quads from a
    pool per (texture, blend), so timing and placement are the Three.js code's own."""

    def __init__(self, bdir, data, frames):
        self.pools = {}
        tex = data.get("fxTex") or {}
        if not tex:
            return
        need = {}
        for F in frames:
            cnt = {}
            for r in F.get("sprites", []):
                k = (r[0], r[1]); cnt[k] = cnt.get(k, 0) + 1
            for k, v in cnt.items():
                need[k] = max(need.get(k, 0), v)
        if not need:
            return
        me = bpy.data.meshes.new("fx_quad")
        me.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = c
        col = bpy.data.collections.new("FX")
        bpy.context.scene.collection.children.link(col)
        for (tid, add), n in need.items():
            img = bpy.data.images.load(os.path.join(bdir, tex[tid]), check_existing=True)
            img.alpha_mode = "STRAIGHT"
            mat = fx_material(f"fx_{tid}_{'add' if add else 'over'}", img, add)
            if not me.materials:
                me.materials.append(None)  # one slot, filled per object (shared quad mesh)
            pool = []
            for i in range(n):
                o = bpy.data.objects.new(f"fx_{tid}_{add}_{i}", me)
                col.objects.link(o)
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = mat
                setp(o, visible_shadow=False)
                o.rotation_mode = "QUATERNION"
                o.scale = (0, 0, 0)
                pool.append(o)
            self.pools[(tid, add)] = pool
        print(f"FX: {sum(len(p) for p in self.pools.values())} sprite quads in {len(self.pools)} pools")

    def apply(self, F, cam_q, cam_pos=None, tan_half=None):
        if not self.pools:
            return
        used = {k: 0 for k in self.pools}
        cam_i = cam_q.inverted()
        for row in F.get("sprites", []):
            tid, add, x, y, z, sx, sy, r, g, b, op = row[:11]
            k = (tid, add)
            pool = self.pools.get(k)
            if pool is None or used[k] >= len(pool):
                continue
            if cam_pos is not None and tan_half and len(row) < 17:
                # a snowflake / sparkle that drifts right past the lens fills the frame for a frame or two (a white
                # flash in the edit): skip quads closer than 0.25 or taller than 45% of the frame
                depth = -(cam_i @ (Vector((x, -z, y)) - cam_pos)).z
                if depth < 0.25 or max(sx, sy) / (2 * depth * tan_half) > 0.45:
                    continue
            o = pool[used[k]]; used[k] += 1
            o.location = (x, -z, y)
            if len(row) > 11:  # orient: 0 camera-facing rotated, 1 flat with normal d, 2 camera-facing along d
                mode, dx, dy, dz, rot = row[11:16]
                d = Vector((dx, -dz, dy))
                if mode == 1:
                    o.rotation_quaternion = d.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), rot)
                elif mode == 2:
                    dc = cam_i @ d
                    o.rotation_quaternion = cam_q @ Quaternion((0, 0, 1), math.atan2(-dc.x, dc.y))
                else:
                    o.rotation_quaternion = cam_q @ Quaternion((0, 0, 1), rot)
            else:
                o.rotation_quaternion = cam_q
            o.scale = (sx, sy, 1)
            o.color = (r, g, b, min(1.0, op))
        for k, pool in self.pools.items():
            for o in pool[used[k]:]:
                if o.scale[0] != 0:
                    o.scale = (0, 0, 0)
                    o.color = (0, 0, 0, 0)


NONSOLID_DEFAULT = "glow|embers|fire|aura|beacon|_rush$|storm|hearts?$|puddle|sparkle|halo|smoke|steam|snow_fx|frost_win|win_glow|strand"


def lens_cull_objects(data):
    """Meshes of see-through FX props (storm_rush flakes, snow_rush, embers...: qc_rules.json probe.nonsolid) as
    [(object, local centre, radius)]. The camera may fly through these on purpose; a flake that passes right at the lens
    fills the frame for one frame (a white flash in sbx j01), so those get hidden for that frame (cull_at_lens)."""
    import re
    pat = NONSOLID_DEFAULT
    try:
        with open(os.path.join(ROOT, "qc_rules.json"), encoding="utf-8") as fh:
            pat = json.load(fh).get("probe", {}).get("nonsolid", pat) or pat
    except (OSError, ValueError):
        pass
    rx = re.compile(pat)
    roots = [bpy.data.objects.get(n) for n, m in (data.get("meta") or {}).items()
             if not m.get("actor") and m.get("orig") not in ("set", "Mesh", "Object3D", "Group", "Scene") and rx.search(m.get("orig", ""))]
    out, seen = [], set()
    for r in roots:
        if r is None:
            continue
        for o in [r] + list(r.children_recursive):
            if o.type != "MESH" or o.name in seen:
                continue
            seen.add(o.name)
            bb = [Vector(c) for c in o.bound_box]
            ctr = sum(bb, Vector()) / 8
            out.append((o, ctr, max((c - ctr).length for c in bb)))
    if out:
        print(f"lens cull: {len(out)} FX meshes")
    return out


def cull_at_lens(objs, M, tan_half):
    bpy.context.view_layer.update()
    cam_i = M.inverted()
    for o, ctr, rad in objs:
        sc = max(o.matrix_world.to_scale())
        p = cam_i @ (o.matrix_world @ ctr)
        depth, r = -p.z, rad * sc
        # at the lens, or a small piece (flake, ember) that would cover most of the frame height
        near = p.length - r < 0.35 or (rad < 0.6 and depth > 0 and r / (depth * tan_half) > 0.8)
        if o.hide_render != near:
            o.hide_render = near


class Replay:
    def __init__(self, bdir, data, cam, fstop):
        self.d = data
        self.cam = cam
        self.fstop = fstop
        self.frames = {round(F["f"]): F for F in data["frames"]}
        self.keys = sorted(self.frames)
        objs = {o.name: o for o in bpy.data.objects}
        self.moving = [objs.get(n) for n in data["moving"]]
        miss = sum(o is None for o in self.moving)
        if miss:
            print(f"warning: {miss} moving nodes not found in the imported scene")
        for o in self.moving:
            if o is not None:
                o.matrix_parent_inverse = Matrix.Identity(4)
        for F in data["frames"]:  # decompose once
            F["_m"] = [mat3(e).decompose() for e in F["m"]]
        self.images = {k: bpy.data.images.load(os.path.join(bdir, v), check_existing=True) for k, v in data["images"].items()}
        self.dyn = {}
        for name in (data["frames"][0]["dyn"] if data["frames"] else {}):
            m = bpy.data.materials.get("dyn_" + name)
            n = m and next((x for x in m.node_tree.nodes if x.type == "TEX_IMAGE"), None)
            if n:
                self.dyn[name] = n
        fx_ids = {k for F in data["frames"] for k in F["fx"]}
        self.fx = {aid: actor_fx_nodes(aid) for aid in fx_ids}
        self.sprites = SpriteFX(bdir, data, data["frames"])
        self.lens_cull = lens_cull_objects(data)
        # Max's glove: emissive gold that grows with gloveGlow (glove_gold / button_gold materials of that actor)
        self.glove = {}
        for aid in {k for F in data["frames"] for k in F.get("glove", {})}:
            ms = [m for m in bpy.data.materials if m.node_tree and m.name.startswith("act_" + aid + "__")
                  and m.name.split("__", 1)[1].startswith(("glove_gold", "button_gold"))]
            bs = [b for b in (bsdf_of(m) for m in ms) if b]
            for b in bs:
                for l in list(b.inputs["Emission Strength"].links):
                    m_nt = l.id_data; m_nt.links.remove(l)
                b.inputs["Emission Color"].default_value = hexrgb("#ffb52e")
            self.glove[aid] = bs
            print(f"glove glow: {aid} {len(bs)} materials")

    def apply(self, fr):
        k = self.keys
        f = min(max(fr, k[0]), k[-1])
        i0 = max(x for x in k if x <= f)
        i1 = min(x for x in k if x >= f)
        A, B = self.frames[i0], self.frames[i1]
        x = 0.0 if i1 == i0 else (f - i0) / (i1 - i0)
        for o, (la, qa, sa), (lb, qb, sb) in zip(self.moving, A["_m"], B["_m"]):
            if o is None:
                continue
            o.matrix_basis = Matrix.LocRotScale(la.lerp(lb, x), qa.slerp(qb, x), sa.lerp(sb, x))
        ca, cb = A["cam"], B["cam"]
        pos = Vector(ca["pos"]).lerp(Vector(cb["pos"]), x)
        q = Quaternion((ca["quat"][3], *ca["quat"][:3])).slerp(Quaternion((cb["quat"][3], *cb["quat"][:3])), x)
        M = C @ Matrix.LocRotScale(pos, q, Vector((1, 1, 1)))
        self.cam.matrix_world = M
        fov = math.radians(ca["fov"] + (cb["fov"] - ca["fov"]) * x)
        self.cam.data.lens = 12.0 / math.tan(fov / 2)
        self.cam.data.dof.focus_distance = ca["focus"] + (cb["focus"] - ca["focus"]) * x
        F = A if x < 0.5 else B
        for name, node in self.dyn.items():
            img = self.images.get(F["dyn"].get(name))
            if img is not None and node.image != img:
                node.image = img
        for aid, hooks in self.fx.items():
            gray, glow = F["fx"].get(aid, [0, 0])
            for hsv, gm in hooks:
                hsv.inputs["Saturation"].default_value = (1 - gray) * (1 + 0.45 * glow)
                hsv.inputs["Value"].default_value = 1 - 0.15 * gray
                gm.inputs[1].default_value = glow * 4.0
        for aid, bs in self.glove.items():
            v = F.get("glove", {}).get(aid, 0.2)
            for b in bs:
                b.inputs["Emission Strength"].default_value = v
        self.sprites.apply(F, M.to_quaternion(), M.to_translation(), math.tan(fov / 2))
        if self.lens_cull:
            cull_at_lens(self.lens_cull, M, math.tan(fov / 2))


# ------------------------------------------------------------------ main
def default_look(shot):
    """The shot's own light when Blender has it (snow_day, the Part 1 v4 night / lair / golden looks), else sunny_day
    (the city looks fair_dusk / rain_night have no Blender version: the Eevee path renders those shots in daylight)."""
    return shot.get("light") if shot.get("light") in LOOKS else "sunny_day"


def main():
    a = parse()
    if a.quality == "fast":
        a.fast = True
    elif a.quality == "pro":
        a.look2 = True
    t_start = time.time()
    with open(a.shot, encoding="utf-8") as fh:
        shot = json.load(fh)
    total = round(shot["duration"] * shot["fps"])
    f0, f1 = (int(v) for v in (a.frames or f"0-{total - 1}").split("-"))
    a.look = a.look or default_look(shot)
    bdir, data = ensure_bake(a, shot, f0, f1)
    W, H = shot.get("size", [1080, 1920])
    if a.res:
        if "x" in a.res:
            W, H = (int(v) for v in a.res.split("x"))
        else:
            W, H = round(W * float(a.res)), round(H * float(a.res))
    out = os.path.abspath(a.out or os.path.join(ROOT, "out", "eevee", shot["name"]))
    os.makedirs(out, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    t = time.time()
    bpy.ops.import_scene.gltf(filepath=os.path.join(bdir, "scene.glb"))
    print(f"imported bake in {time.time() - t:.1f} s ({len(bpy.data.objects)} objects)")
    for o in list(bpy.data.objects):  # importer may add a camera / lights from the bake: drop them
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    no_shadow = tuple(f"act_{x['id']}__" for x in shot.get("actors", []) if x.get("shadow") is False)
    if no_shadow:  # actors flagged "shadow": false (a story clue: the one who casts no shadow)
        for o in bpy.data.objects:
            if o.type == "MESH" and any(m and m.name.startswith(no_shadow) for m in o.data.materials):
                setp(o, visible_shadow=False)
    look = LOOKS.get(a.look, LOOKS["sunny_day"])
    use_tex = not a.no_textures
    if use_tex and not os.path.isdir(TEXDIR):
        print("note: blender/textures/ missing (run blender/fetch_textures.py); using procedural materials")
    if str(shot.get("set", "")).startswith(("p1v4/", "ggd/", "sbx/")):
        EXTRA_SURF.update(P1V4_SURF)
    style_materials(use_tex)
    if shot.get("ground") is not False:  # sets with their own floor (p1v4 rooms, lair, square) skip the plaza + grass
        add_ground(use_tex, snow=look.get("snow", False))
    build_world(look, a.hdri, a.sky)
    add_lights(look)
    char_fill = add_char_fill(look, shot)
    practicals = add_practicals(shot)
    link_accents(data)  # before set dressing / FX quads exist, so those are never receivers
    sun_ob, rim_ob = bpy.data.objects.get("Sun"), bpy.data.objects.get("Rim")
    base_w = {"sun": sun_ob.data.energy, "rim": rim_ob.data.energy}
    bg_node = next((n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
    bokeh = data.get("camera", {}).get("bokeh", 4)
    fstop = a.fstop if a.fstop is not None else (0 if bokeh <= 0 else max(0.5, 5.6 / bokeh))
    cam = make_camera(shot, fstop)
    setup_render(scene, a, shot, (W, H))
    if not a.look2:
        compositor(scene, look, bloom=not a.no_bloom, haze=a.haze)
    scene.view_settings.exposure = look.get("exposure", 0.0)
    rp = Replay(bdir, data, cam, fstop)
    if not a.no_dress and shot.get("dress") is not False:  # town round the fair + more fair life (blender/set_dress.py)
        sys.path.insert(0, HERE); __import__("set_dress").dress(scene, data, a)
    l2 = None
    if a.look2:  # Look v2 (blender/look2.py), after the dressing so its materials get the library too
        sys.path.insert(0, HERE)
        import look2
        l2 = look2.Look2(scene, shot, a.look, look, cam, a, (W, H))
        rp.apply(f0)
        bpy.context.view_layer.update()
        if char_fill is not None:
            aim_char_fill(char_fill, cam)
        l2.setup_lights()
    scene.frame_start, scene.frame_end = f0, f1

    fps = shot.get("fps", 30)

    def on_frame(sc, *_):
        rp.apply(sc.frame_current + sc.frame_subframe)
        if char_fill is not None:
            aim_char_fill(char_fill, cam)
        if l2 is not None:
            l2.frame(sc)
        tt = (sc.frame_current + sc.frame_subframe) / fps
        for ld, base, keys in practicals:  # practical lamps switching / flickering (shot["lights"][i]["keys"])
            ld.energy = base * light_key_at(keys, tt)
        if shot.get("lightScale") is not None or shot.get("lightKeys"):  # whole-look dimmer (the lair's lights coming on)
            k = shot.get("lightScale", 1.0) * light_key_at(shot.get("lightKeys"), tt)
            sun_ob.data.energy, rim_ob.data.energy = base_w["sun"] * k, base_w["rim"] * k
            if bg_node is not None:
                bg_node.inputs["Strength"].default_value = 0.35 + 0.65 * k
    bpy.app.handlers.frame_change_pre.append(on_frame)
    if a.save_blend:
        scene.frame_set(f0)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save_blend))
    print(f"scene built in {time.time() - t_start:.1f} s; rendering {f0}-{f1} at {W}x{H}, {a.engine}, {a.samples} samples, f/{fstop:.2f}"
          + (", look2" if a.look2 else ""))
    times = []
    ext = ".jpg" if a.jpg else ".png"
    for f in range(f0, f1 + 1):
        t = time.time()
        path = os.path.join(out, f"{shot['name']}_{f:04d}{ext}")
        if a.skip_existing and os.path.exists(path):
            continue
        scene.frame_set(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        times.append(time.time() - t)
        print(f"frame {f}: {times[-1]:.1f} s")
    if not times:
        print("done: nothing to render (all frames exist)")
        return
    steady = times[1:] or times
    print(f"done: {len(times)} frames, first {times[0]:.1f} s (includes shader compile), "
          f"then {sum(steady) / len(steady):.1f} s/frame -> {out}")


if __name__ == "__main__":
    main()
