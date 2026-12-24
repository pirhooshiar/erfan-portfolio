"""Look v2 ("pro"): a Roblox-Future-lighting cinematic look for blender/eevee_shot.py (--look2).

Everything here is opt-in: eevee_shot.py only calls it with --look2, so old renders reproduce unchanged.

  materials  Roblox material library (Brick, WoodPlanks, Wood, RoofShingles, Slate, Concrete, Snow, Ice, Grass/leaves,
             Fabric, Metal, Glass, Neon, SmoothPlastic, Plaster, Wallpaper, Carpet): small tileable textures painted in
             numpy on first use (out/rbx_tex/, git-ignored, deterministic; no downloaded or AI images), box-projected in
             object space (the sets have no UVs), multiplied over each part's own colour (the Roblox way: the texture is
             grey detail, the part colour stays), with a bump + roughness map. Set parts are matched by material name
             (RULES below); a shot can override with "look2": {"mat": {"<material base name>": "<kind>"}}.
  snow cover exterior winter looks: up-facing faces of roofs, trees, rocks, rails get a noisy snow cap.
  geometry   smooth shading by angle (no more faceted moons / snowballs), falling-snow cubes -> soft round glowing
             flakes, moon halo, emissive bits never cast shadows (a window pane is a light, not a wall).
  lights     "Future lighting": raytraced shadows + GI (render preset), warm light pools spilling from lit windows,
             small coloured pools under string lights, a camera-following rim light on the cast (cool outside, warm
             inside), the character key moved to the side for modelling, world volume haze (god rays where lights
             have shadows), stars with twinkle on night skies.
  camera     depth of field on medium/close shots even when the shot JSON has none, motion blur.
  grade      bloom, teal-shadow / warm-highlight colour balance, contrast, vignette.
"""
import math
import os
import random
import re

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
TEXDIR = os.path.join(ROOT, "out", "rbx_tex")
N = 512  # texture size (px)


def _srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def _setp(obj, **kw):
    for k, v in kw.items():
        if hasattr(obj, k):
            try:
                setattr(obj, k, v)
            except Exception:  # noqa: BLE001
                pass


# ------------------------------------------------------------------ texture painting (numpy, tileable)
def _fnoise(beta, seed, ax=1.0, ay=1.0, n=N):
    """Tileable fractal noise (FFT filtered white noise, spectrum 1/f^beta), zero mean, unit std.
    ax > ay stretches the features along x (wood grain)."""
    rng = np.random.default_rng(seed)
    F = np.fft.fft2(rng.standard_normal((n, n)))
    fy = np.fft.fftfreq(n)[:, None] * ay
    fx = np.fft.fftfreq(n)[None, :] * ax
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    F *= f ** (-beta)
    F[0, 0] = 0
    r = np.real(np.fft.ifft2(F))
    return (r - r.mean()) / (r.std() + 1e-9)


def _cells(npts, seed, n=N):
    """Tileable Voronoi: (F1, F2, cell id) arrays, distances in px."""
    rng = np.random.default_rng(seed)
    pts = rng.uniform(0, n, (npts, 2))
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    f1 = np.full((n, n), 1e9, np.float32)
    f2 = np.full((n, n), 1e9, np.float32)
    cid = np.zeros((n, n), np.int32)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xx - px); dx = np.minimum(dx, n - dx)
        dy = np.abs(yy - py); dy = np.minimum(dy, n - dy)
        d = np.sqrt(dx * dx + dy * dy)
        closer = d < f1
        f2 = np.where(closer, f1, np.minimum(f2, d))
        cid = np.where(closer, i, cid)
        f1 = np.where(closer, d, f1)
    return f1, f2, cid


def _rand_per(ids, seed):
    rng = np.random.default_rng(seed)
    lut = rng.uniform(-1, 1, int(ids.max()) + 1)
    return lut[ids]


def _bricks(rows, cols, mortar, seed, offset=0.5, bevel=6.0, n=N):
    """Running-bond blocks: returns (edge distance px, block id). rows/cols per tile."""
    yy, xx = np.mgrid[0:n, 0:n]
    rh, cw = n / rows, n / cols
    row = (yy // rh).astype(int)
    sx = xx + (row % 2) * cw * offset
    col = (sx // cw).astype(int) % cols
    lx, ly = sx % cw, yy % rh
    edge = np.minimum(np.minimum(lx, cw - lx), np.minimum(ly, rh - ly))
    return edge, row * cols + col, ly / rh


def _paint(kind):
    """-> (detail, height, rough) float arrays in 0..1 (detail averages ~0.5: multiplied over the part colour)."""
    if kind == "brick":
        edge, bid, _ = _bricks(8, 4, 4, 1)
        mort = np.clip((edge - 2.5) / 2.0, 0, 1)
        tint = _rand_per(bid, 2) * 0.10
        nz = _fnoise(1.1, 3) * 0.05 + _fnoise(0.3, 4) * 0.03
        d = 0.5 + tint + nz
        d = d * mort + (1 - mort) * 0.78  # light mortar
        h = np.clip(edge / 7.0, 0, 1) * 0.8 + 0.2 * (_fnoise(1.0, 5) * 0.5 + 0.5) * mort
        r = 0.5 + 0.3 * (1 - mort) + nz
    elif kind in ("woodplanks", "siding"):
        rows = 4 if kind == "woodplanks" else 8
        rh = N / rows
        yy, xx = np.mgrid[0:N, 0:N]
        row = (yy // rh).astype(int)
        rng = np.random.default_rng(7)
        offs = rng.uniform(0, N, rows)
        lx = (xx + offs[row]) % (N / (1 if kind == "siding" else 2))
        ly = yy % rh
        seam_x = np.minimum(lx, N / (1 if kind == "siding" else 2) - lx)
        grain = _fnoise(1.6, 8, ax=10.0, ay=1.0)
        rings = np.sin(grain * 3.0 + _fnoise(1.8, 9, ax=6.0) * 2.0)
        tint = _rand_per(row + 0, 10) * 0.09
        d = 0.5 + tint + 0.07 * rings + 0.04 * _fnoise(0.6, 11)
        if kind == "siding":  # lap siding: each board darker under the one above, a crisp shadow line at its top
            lap = ly / rh
            d = d - 0.10 * (lap ** 3) * 0  # keep flat colour, the bump does the lap
            h = 0.15 + 0.85 * lap
            gap = np.clip((rh - ly) / 2.5, 0, 1)
            d = d * (0.55 + 0.45 * gap)
            r = 0.55 + 0.1 * grain * 0.2
        else:
            seam = np.clip(np.minimum(ly, rh - ly) / 2.0, 0, 1) * np.clip(seam_x / 2.0, 0, 1)
            d = d * (0.45 + 0.55 * seam)
            h = 0.25 + 0.6 * seam + 0.06 * rings
            r = 0.5 + 0.12 * rings
    elif kind == "wood":
        grain = _fnoise(1.6, 12, ax=12.0, ay=1.0)
        rings = np.sin(grain * 4.0 + _fnoise(1.8, 13, ax=6.0) * 2.5)
        d = 0.5 + 0.09 * rings + 0.04 * _fnoise(0.7, 14)
        h = 0.5 + 0.25 * rings
        r = 0.5 + 0.15 * rings
    elif kind == "shingles":
        edge, bid, v = _bricks(8, 8, 3, 15, offset=0.5)
        yy, xx = np.mgrid[0:N, 0:N]
        rh = N / 8
        ly = yy % rh
        tab = np.clip(np.minimum(edge, 999) / 2.0, 0, 1)
        tint = _rand_per(bid, 16) * 0.12
        grit = _fnoise(0.2, 17) * 0.06
        shade = 0.75 + 0.35 * (ly / rh)  # tab bottom edge (low v) darker: shadow of the overlap
        d = (0.5 + tint + grit) * shade * (0.5 + 0.5 * tab)
        h = (ly / rh) * tab
        r = 0.6 + 0.4 * (grit + 0.5)
    elif kind == "mountain":  # distant rock: big soft strata + streaks, no busy detail
        strata = np.sin(_fnoise(1.8, 40, ax=1.0, ay=4.0) * 2.5)
        d = 0.5 + 0.08 * strata + 0.05 * _fnoise(1.5, 41)
        h = 0.5 + 0.2 * strata
        r = 0.9 + 0.0 * strata
    elif kind in ("slate", "cobble", "ice"):
        f1, f2, cid = _cells(26 if kind != "cobble" else 60, 18 if kind != "ice" else 19)
        e = f2 - f1
        if kind == "ice":
            crack = 1 - np.clip(e / 2.0, 0, 1)
            cloud = _fnoise(1.3, 20)
            d = 0.5 + 0.06 * cloud + 0.22 * crack
            h = 0.6 - 0.4 * crack
            r = 0.15 + 0.6 * crack
        else:
            gap = np.clip((e - 1.5) / 3.0, 0, 1)
            tint = _rand_per(cid, 21) * 0.12
            nz = _fnoise(0.8, 22) * 0.05
            dome = np.clip(e / 18.0, 0, 1) ** 0.5
            d = (0.5 + tint + nz) * (0.55 + 0.45 * gap)
            h = dome * gap
            r = 0.7 + 0.3 * nz
    elif kind == "concrete":
        nz = _fnoise(0.9, 23) * 0.05 + _fnoise(0.1, 24) * 0.04
        pits = (_fnoise(0.0, 25) > 2.6).astype(float)
        d = 0.5 + nz - 0.12 * pits
        h = 0.5 + nz - 0.3 * pits
        r = 0.8 + nz
    elif kind == "snow":
        soft = _fnoise(1.4, 26)
        fine = _fnoise(0.3, 27)
        spark = (fine > 2.9).astype(float)
        d = 0.5 + 0.035 * soft + 0.02 * fine + 0.12 * spark
        h = 0.5 + 0.25 * soft + 0.05 * fine
        r = 0.75 - 0.55 * spark
    elif kind == "leaves":  # pine needles / shrubs / wreaths: Roblox "Grass/LeafyGrass" read
        a = _fnoise(1.0, 28, ax=1.0, ay=5.0)
        b = _fnoise(1.0, 29, ax=5.0, ay=1.0)
        lo = _fnoise(1.5, 30)
        d = 0.5 + 0.10 * np.maximum(a, b) * 0.6 + 0.06 * lo
        h = 0.5 + 0.3 * np.maximum(a, b) * 0.3
        r = 0.8 + 0.05 * a
    elif kind in ("fabric", "carpet"):
        yy, xx = np.mgrid[0:N, 0:N].astype(float)
        th = 64 if kind == "fabric" else 128  # threads per tile
        u, v = xx / N * th * 2 * math.pi, yy / N * th * 2 * math.pi
        warp = np.sin(u) * np.sign(np.sin(v / 2 + 0.5))
        weave = 0.5 + 0.5 * np.where(np.sin(u / 2) * np.sin(v / 2) > 0, np.cos(v), np.cos(u))
        fuzz = _fnoise(0.4, 31)
        d = 0.5 + 0.06 * (weave - 0.5) + 0.03 * fuzz + 0.03 * _fnoise(1.3, 32)
        h = 0.5 + 0.35 * (weave - 0.5) + 0.1 * fuzz + 0.0 * warp
        r = 0.9 + 0.05 * fuzz
    elif kind == "metal":
        brush = _fnoise(1.2, 33, ax=20.0, ay=1.0)
        scr = (np.abs(_fnoise(1.6, 34, ax=1.0, ay=14.0)) < 0.02).astype(float)
        d = 0.5 + 0.04 * brush + 0.08 * scr
        h = 0.5 + 0.1 * brush
        r = 0.35 + 0.08 * brush - 0.1 * scr
    elif kind == "plaster":
        nz = _fnoise(1.2, 35) * 0.04 + _fnoise(0.4, 36) * 0.02
        d = 0.5 + nz
        h = 0.5 + nz * 3
        r = 0.85 + nz
    elif kind == "wallpaper":
        yy, xx = np.mgrid[0:N, 0:N].astype(float)
        stripe = (np.sin(xx / N * 8 * 2 * math.pi) > 0.6).astype(float)
        dots = ((np.sin(xx / N * 16 * 2 * math.pi) * np.sin(yy / N * 16 * 2 * math.pi)) > 0.85).astype(float)
        nz = _fnoise(1.0, 37) * 0.02
        d = 0.5 + 0.05 * stripe + 0.04 * dots * (1 - stripe) + nz
        h = 0.5 + 0.1 * stripe
        r = 0.8 + nz
    else:  # smooth plastic: almost clean, a whisper of noise so big flat areas are not dead
        nz = _fnoise(1.4, 38) * 0.015
        d = 0.5 + nz
        h = 0.5 + nz
        r = 0.5 + nz
    return np.clip(d, 0, 1), np.clip(h, 0, 1), np.clip(r, 0, 1)


ALIAS = {"leather": "plaster", "rubber": "concrete", "paint": "wood"}


def texture(kind):
    kind = ALIAS.get(kind, kind)
    """out/rbx_tex/<kind>.png: R detail, G height, B roughness (painted once, reused)."""
    os.makedirs(TEXDIR, exist_ok=True)
    path = os.path.join(TEXDIR, f"{kind}_v1.png")
    img = bpy.data.images.get(f"rbx_{kind}")
    if img is not None:
        return img
    if not os.path.exists(path):
        d, h, r = _paint(kind)
        rgba = np.stack([d, h, r, np.ones_like(d)], -1).astype(np.float32)
        im = bpy.data.images.new(f"rbx_{kind}_paint", N, N, alpha=False)
        im.pixels.foreach_set(rgba.ravel())
        tmp = f"{path[:-4]}.{os.getpid()}.png"  # parallel workers: write aside, then swap in atomically
        im.filepath_raw = tmp
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
        os.replace(tmp, path)
    img = bpy.data.images.load(path, check_existing=True)
    img.name = f"rbx_{kind}"
    img.colorspace_settings.name = "Non-Color"
    return img


# ------------------------------------------------------------------ material library
# kind -> (tile size studs, detail strength, base roughness, bump strength, extra BSDF settings)
KINDS = {
    "brick": (4.0, 0.9, 0.85, 0.45, {}),
    "woodplanks": (4.0, 0.9, 0.62, 0.35, {}),
    "siding": (4.0, 0.7, 0.6, 0.55, {}),
    "wood": (3.0, 0.9, 0.55, 0.2, {}),
    "shingles": (4.0, 1.0, 0.8, 0.5, {}),
    "slate": (8.0, 0.9, 0.8, 0.45, {}),
    "mountain": (60.0, 0.7, 0.9, 0.3, {}),
    "cobble": (6.0, 0.9, 0.85, 0.5, {}),
    "concrete": (6.0, 1.0, 0.85, 0.25, {}),
    "snow": (10.0, 1.0, 0.7, 0.35, {"Subsurface Weight": 0.15, "Subsurface Radius": (1.0, 1.0, 1.2), "Subsurface Scale": 0.3}),
    "ice": (6.0, 1.3, 0.14, 0.4, {"Coat Weight": 0.5, "Coat Roughness": 0.05}),
    "leaves": (2.5, 1.2, 0.85, 0.4, {"Sheen Weight": 0.3}),
    "fabric": (1.0, 0.8, 0.92, 0.2, {"Sheen Weight": 0.5, "Sheen Roughness": 0.4}),
    "carpet": (1.5, 0.9, 0.95, 0.3, {"Sheen Weight": 0.6}),
    "metal": (3.0, 0.8, 0.35, 0.1, {"Metallic": 0.75}),
    "plaster": (6.0, 1.0, 0.85, 0.2, {}),
    "wallpaper": (3.0, 1.0, 0.75, 0.1, {}),
    "plastic": (6.0, 1.0, 0.35, 0.05, {"Coat Weight": 0.15, "Coat Roughness": 0.2}),
    "leather": (1.2, 0.5, 0.45, 0.12, {"Coat Weight": 0.25, "Coat Roughness": 0.3}),
    "rubber": (1.5, 0.5, 0.6, 0.08, {}),
    "paint": (5.0, 0.6, 0.42, 0.12, {"Coat Weight": 0.2, "Coat Roughness": 0.25}),
    "glass": (6.0, 0.0, 0.04, 0.0, {"Coat Weight": 0.6, "Coat Roughness": 0.02}),
}
# (regex on the material base name without its set prefix (hs_, sb_, p4_ ...), kind). First match wins.
RULES = [
    (r"^flame", "flame"),
    (r"bulb|ember|goldglow|bellopen|^heart|beacon|neon|glow|shine", "neon"),
    (r"winlit|bh_lit", "window"),
    (r"darkglass|frostpane|glass|screen", "glass"),
    (r"icicle|^frost|^ice", "ice"),
    (r"moon", "moon"),
    (r"brick|chimney", "brick"),
    (r"^town_", "town"),
    (r"siding|toyhouse|^hb_|^nb_", "siding"),
    (r"deck|floor|stair|board|plank|wainscot", "woodplanks"),
    (r"wood|post|trunk|log|mantel|frame_d|basket|cookie|legwood", "wood"),
    (r"roof", "shingles"),
    (r"^rock_", "mountain"),
    (r"stonebase|^stone|church_roof", "slate"),
    (r"step|path|drive|church_w|terracotta|cobble", "concrete"),
    (r"snow|track|sneak$|sneak_shade", "snow"),
    (r"pine|shrub|treegreen|wreath|garland|leaf|poin|grass|hedge", "leaves"),
    (r"iron|lamppole|pole|metal|gold|mailbox$|mailbox_r|aglet", "metal"),
    (r"rug|runner|carpet", "carpet"),
    (r"couch|pillow|curtain|throw|blanket|sack|scarf|stock|skirt|hat_r|cuff|shade_green|ribbon|tie|bow", "fabric"),
    (r"wallpaper", "wallpaper"),
    (r"ceiling|plaster|wall", "plaster"),
    (r"trim|shutter|garage|door|gift|plate|mug|milk|candle|orn_|pic_|present|lampshade|shade", "plastic"),
]
CLOTH = re.compile(r"__(Torso|LeftArm|RightArm|LeftLeg|RightLeg|c_.*|.*Cuff|Hat.*|band|Coat.*|Scarf.*|Hood.*)$")
SKIN = re.compile(r"__(HeadMesh|LeftHand|RightHand|Head)$")
HAIR = re.compile(r"__Hair")
SHOE = re.compile(r"__(LeftShoe|RightShoe|LeftSole|RightSole)$")


ACT = [(r"^snow[abc]$", "snow"), (r"^bgold$|^shade$", None)]
GIANT = re.compile(r"__(home|h1|h2|h3|h1d|frzd|cbrick|cstone|cwood|snow|pine|bvg_ice|croof|cglow|fz)")  # drawn at body size, scaled up ~8x
CITY = [  # the dense city, house fighters, hero kits (material names "bvg_..." / "c...", "home...")
    (r"^bvg_hairm", "strand"), (r"^bvg_cloth_|^bvg_fur|icescarf", "cloth"), (r"^bvg_leather", "leather"), (r"^bvg_rubber", "rubber"), (r"^bvg_metal", "metal"), (r"^carpaint", "carpaint"),
    (r"^(home|h1|h2|h3|h1d|frzd)wall$", "siding"), (r"^(home|h1|h2|h3|h1d|frzd)(trim|door)$", "paint"), (r"^(home|h1|h2|h3|h1d|frzd)glow$|^cglow$|^hglow$", "pane"), (r"^cplas|^cfar|^chill", "plaster"), (r"^cstone", "slate"), (r"^croof|roof$", "shingles"), (r"^c?wood|^cwood", "wood"),
    (r"^iceplate|^bvg_ice(plate|under|edge|tip)|^fz", "ice"), (r"^pine|^cleaf", "leaves"), (r"^croad", "snow"), (r"^cmetal|^cgold", "metal"), (r"^cmount", "slate"), (r"^cstar", None)]


def _bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None


def _base(name):
    b = name.split(".")[0]
    return re.sub(r"^(hs|sb|p4|gg|bh|sbx|ggd|hn|kg)_", "", b)


def classify(m, overrides):
    b = m.name.split(".")[0]
    if b in overrides:
        return overrides[b]
    if b.startswith("act_"):
        tail = b.split("__", 1)[-1]  # kits worn by an actor (hero outfits, house fighters, ice titan) keep their own surfaces
        if re.match(r"(home|h1|h2|h3|h1d|frzd)wall$", tail):
            return "paint"  # the boards are real geometry
        for rx, kind in ACT + CITY:
            if re.search(rx, tail):
                return kind
        if CLOTH.search(b):
            return "cloth"
        if SKIN.search(b):
            return "skin"
        if HAIR.search(b):
            return "hair"
        if SHOE.search(b):
            return "shoe"
        return None
    if b.startswith(("dyn_", "fx_")):
        return None
    for rx, kind in CITY:
        if re.search(rx, b):
            return kind
    base = _base(b)
    for rx, kind in RULES:
        if re.search(rx, base):
            return kind
    bs = _bsdf(m)
    if bs is not None and bs.inputs["Emission Strength"].default_value > 0.5:
        return "neon"
    return "plastic"


def _coords(nt, scale):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _tex_rgb(nt, kind, vec):
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = texture(kind)
    tx.projection = "BOX"
    tx.projection_blend = 0.3
    nt.links.new(vec, tx.inputs["Vector"])
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tx.outputs["Color"], sp.inputs["Color"])
    return sp.outputs[0], sp.outputs[1], sp.outputs[2]


def _math(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _set_input(b, name, v):
    if name in b.inputs:
        try:
            b.inputs[name].default_value = v
        except (TypeError, ValueError):
            pass


def surface(m, kind, snow_cover=False):
    """Roblox material on m, keeping its colour (or colour texture)."""
    nt = m.node_tree
    b = _bsdf(m)
    if b is None:
        return
    tile, k, rough, bump, extra = KINDS[kind]
    if GIANT.search(m.name):
        tile *= 0.25
    vec = _coords(nt, tile)
    d, h, r = _tex_rgb(nt, kind, vec)
    # colour: part colour x (1 + k * (detail - 0.5) * 2)
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    fac = _math(nt, "MULTIPLY_ADD", _math(nt, "SUBTRACT", d, 0.5), 2.0 * k, 1.0)
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    if src is not None:
        nt.links.new(src, mul.inputs[6])
    else:
        mul.inputs[6].default_value = b.inputs["Base Color"].default_value
    cv = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(fac, cv.inputs[i])
    nt.links.new(cv.outputs[0], mul.inputs[7])
    col = mul.outputs[2]
    rgh = _math(nt, "MULTIPLY_ADD", _math(nt, "SUBTRACT", r, 0.5), 0.6, rough)
    hgt = h
    if snow_cover:  # noisy snow cap on up-facing faces (world normal), blended into colour, roughness and height
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 4
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        s = _math(nt, "MULTIPLY_ADD", nz.outputs["Fac"], 0.5, sep.outputs["Z"])  # z + 0.5 * noise
        mask = nt.nodes.new("ShaderNodeMapRange"); mask.interpolation_type = "SMOOTHSTEP"
        mask.inputs["From Min"].default_value, mask.inputs["From Max"].default_value = 0.88, 1.02
        nt.links.new(s, mask.inputs["Value"])
        sm = nt.nodes.new("ShaderNodeMix"); sm.data_type = "RGBA"
        nt.links.new(mask.outputs[0], sm.inputs["Factor"]); nt.links.new(col, sm.inputs[6])
        sm.inputs[7].default_value = (*_srgb("#e8f0fa"), 1)
        col = sm.outputs[2]
        rm = nt.nodes.new("ShaderNodeMix"); rm.data_type = "FLOAT"
        nt.links.new(mask.outputs[0], rm.inputs["Factor"]); nt.links.new(rgh, rm.inputs[2]); rm.inputs[3].default_value = 0.7
        rgh = rm.outputs[0]
        hgt = _math(nt, "ADD", h, _math(nt, "MULTIPLY", mask.outputs[0], 0.6))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(rgh, b.inputs["Roughness"])
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.04 * tile / 4 * (4 if GIANT.search(m.name) else 1)
        nt.links.new(hgt, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _set_input(b, "Specular IOR Level", 0.5 if kind in ("plastic", "ice", "glass", "metal") else 0.35)
    for kk, v in extra.items():
        _set_input(b, kk, v)


def mountain(m):
    """Big distant peaks: blue-grey rock with snow gullies streaking down the slopes, more snow higher up, soft ridges
    (world space, so the plain cone reads as a real mountain through the haze)."""
    nt = m.node_tree
    b = _bsdf(m)
    rock = tuple(b.inputs["Base Color"].default_value)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.09, 0.09, 0.01)  # stretched down the slope: gullies
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    hgt = nt.nodes.new("ShaderNodeMapRange"); hgt.inputs["From Min"].default_value, hgt.inputs["From Max"].default_value = 10.0, 140.0
    hgt.inputs["To Min"].default_value, hgt.inputs["To Max"].default_value = -0.12, 0.22
    nt.links.new(sep.outputs["Z"], hgt.inputs["Value"])
    s = _math(nt, "ADD", nz.outputs["Fac"], hgt.outputs[0])
    mask = nt.nodes.new("ShaderNodeMapRange"); mask.interpolation_type = "SMOOTHSTEP"
    mask.inputs["From Min"].default_value, mask.inputs["From Max"].default_value = 0.42, 0.5
    nt.links.new(s, mask.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(mask.outputs[0], mx.inputs["Factor"])
    mx.inputs[6].default_value = (rock[0] * 0.7, rock[1] * 0.75, rock[2] * 0.85, 1)
    mx.inputs[7].default_value = (*_srgb("#c4d0e6"), 1)
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 2.0
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85


def flame(m):
    """Fire cones: hot yellow core at the base -> saturated orange -> red tips that fade out (alpha), instead of
    white-hot plastic cones."""
    nt = m.node_tree
    b = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    h = _math(nt, "MULTIPLY_ADD", nz.outputs["Fac"], 0.25, _math(nt, "SUBTRACT", sep.outputs["Z"], 0.12))
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*_srgb("#ffd25a"), 1)
    els[1].position, els[1].color = 0.75, (*_srgb("#ff5a00"), 1)
    e = els.new(0.35); e.color = (*_srgb("#ff8c14"), 1)
    nt.links.new(h, cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    st = nt.nodes.new("ShaderNodeMapRange")
    st.inputs["From Min"].default_value, st.inputs["From Max"].default_value = 0.0, 1.0
    st.inputs["To Min"].default_value, st.inputs["To Max"].default_value = 2.2, 0.9
    nt.links.new(h, st.inputs["Value"])
    nt.links.new(st.outputs[0], b.inputs["Emission Strength"])
    al = nt.nodes.new("ShaderNodeMapRange")
    al.inputs["From Min"].default_value, al.inputs["From Max"].default_value = 0.55, 0.95
    al.inputs["To Min"].default_value, al.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(h, al.inputs["Value"])
    nt.links.new(al.outputs[0], b.inputs["Alpha"])
    _setp(m, surface_render_method="DITHERED")


def town_windows(m):
    """Far town blocks: a grid of windows, about a third of them lit warm (random per window): distant town lights."""
    nt = m.node_tree
    b = _bsdf(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_math(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]), cmb.inputs["X"])
    nt.links.new(sep.outputs["Z"], cmb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (0, 0, 0, 1)
    br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Scale"].default_value = 0.35
    br.inputs["Mortar Size"].default_value = 0.6
    br.inputs["Brick Width"].default_value = 2.0
    br.inputs["Row Height"].default_value = 2.6
    br.inputs["Bias"].default_value = 0.0
    nt.links.new(cmb.outputs[0], br.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(br.outputs["Color"], bw.inputs[0])
    lit = nt.nodes.new("ShaderNodeMapRange"); lit.inputs["From Min"].default_value, lit.inputs["From Max"].default_value = 0.62, 0.66
    nt.links.new(bw.outputs[0], lit.inputs["Value"])
    nt.links.new(_math(nt, "MULTIPLY", lit.outputs[0], 3.0), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*_srgb("#ffb15a"), 1)


def style_materials(overrides, winter_ext):
    """Apply the library to every material; returns {kind: count} for the log."""
    stats = {}
    snowy = {"shingles", "leaves", "slate", "plastic", "wood", "woodplanks", "metal", "concrete", "brick", "siding"}
    for m in list(bpy.data.materials):
        b = _bsdf(m)
        if b is None:
            continue
        if m.name.startswith("dyn_") and b.inputs["Base Color"].links and not b.inputs["Emission Color"].links:  # drawn faces: whites stay white at night
            m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .45
        kind = classify(m, overrides)
        if kind is None:
            continue
        stats[kind] = stats.get(kind, 0) + 1
        if os.environ.get("L2DEBUG"): print("MAT", m.name, kind)
        if kind == "neon":  # Roblox Neon: the colour IS the light; a touch hotter so bloom picks it up
            es = b.inputs["Emission Strength"]
            if not es.links:
                es.default_value = max(es.default_value, 2.0) * 1.6
            if not b.inputs["Emission Color"].links and not b.inputs["Base Color"].links:
                b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
        elif kind == "window":  # lit window: warm interior with a vertical falloff + mullion-free glow
            nt = m.node_tree
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            g = _math(nt, "MULTIPLY_ADD", nz.outputs["Fac"], 0.9, 0.55)
            nt.links.new(_math(nt, "MULTIPLY", g, 1.1), b.inputs["Emission Strength"])
            cr = nt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].color = (*_srgb("#ff8a30"), 1)
            cr.color_ramp.elements[1].color = (*_srgb("#ffd890"), 1)
            cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.35, 0.7
            nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
            nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"])
            dim = nt.nodes.new("ShaderNodeMix"); dim.data_type = "RGBA"; dim.blend_type = "MULTIPLY"
            dim.inputs["Factor"].default_value = 1.0; dim.inputs[7].default_value = (0.25, 0.25, 0.25, 1)
            nt.links.new(cr.outputs["Color"], dim.inputs[6])
            nt.links.new(dim.outputs[2], b.inputs["Base Color"])
        elif kind == "pane":  # window with a room behind it: brighter low down, soft per-window variation, never flat yellow
            nt = m.node_tree; geo = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sp.inputs[0])
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .22; nz.inputs["Detail"].default_value = 0; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
            lit = b.inputs["Emission Strength"].default_value > .5
            E[0].position, E[1].position = .3, .7; E[0].color = (*_srgb("#ffa640" if lit else "#14224a"), 1); E[1].color = (*_srgb("#ffdc98" if lit else "#2c4478"), 1)
            nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); b.inputs["Emission Strength"].default_value = 1.35 if lit else .05
            _set_input(b, "Roughness", .08); _set_input(b, "Coat Weight", .8); _set_input(b, "Coat Roughness", .03)
        elif kind == "strand":  # hair: fine strands running down the locks (bump + tone), satin sheen
            nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (26, 26, 1.6); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
            nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4; nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
            c0 = tuple(b.inputs["Base Color"].default_value)[:3]; mx = nt.nodes.new("ShaderNodeValToRGB"); mx.color_ramp.elements[0].position, mx.color_ramp.elements[1].position = .3, .72
            mx.color_ramp.elements[0].color = (*[v * .55 for v in c0], 1); mx.color_ramp.elements[1].color = (*[min(1, v * 1.7 + .01) for v in c0], 1); nt.links.new(nz.outputs["Fac"], mx.inputs["Fac"]); nt.links.new(mx.outputs["Color"], b.inputs["Base Color"])
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .02; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
            _set_input(b, "Roughness", .5); _set_input(b, "Coat Weight", .12); _set_input(b, "Coat Roughness", .3)
        elif kind == "carpaint":
            _set_input(b, "Metallic", .35); _set_input(b, "Roughness", .32); _set_input(b, "Coat Weight", 1.0); _set_input(b, "Coat Roughness", .04)
        elif kind == "flame":
            flame(m)
        elif kind == "mountain":
            mountain(m)
        elif kind == "town":
            surface(m, "siding")
            town_windows(m)
        elif kind == "moon":
            b.inputs["Emission Strength"].default_value = 6.0
        elif kind == "cloth":
            surface(m, "fabric")
        elif kind == "skin":  # soft skin: a whisper of subsurface, satin roughness (colour untouched: never yellow)
            _set_input(b, "Subsurface Weight", 0.12)
            _set_input(b, "Subsurface Radius", (1.0, 0.45, 0.3))
            _set_input(b, "Subsurface Scale", 0.08)
            _set_input(b, "Roughness", 0.5)
            _set_input(b, "Specular IOR Level", 0.4)
        elif kind == "hair":  # sculpted hair: a soft sheen band (coat) like Roblox's shiny hair accessories
            _set_input(b, "Roughness", 0.42)
            _set_input(b, "Coat Weight", 0.35)
            _set_input(b, "Coat Roughness", 0.25)
            _set_input(b, "Sheen Weight", 0.3)
        elif kind == "shoe":
            _set_input(b, "Roughness", 0.45)
            _set_input(b, "Coat Weight", 0.2)
        elif kind in KINDS:
            surface(m, kind, snow_cover=winter_ext and kind in snowy and not m.name.startswith("act_"))
    return stats


# ------------------------------------------------------------------ geometry
def smooth_and_flag(data):
    """Smooth-by-angle on set + prop meshes (faceted spheres / cones go round, blocks keep their bevels), emissive-only
    objects stop casting shadows, returns objects whose materials are all emissive (lights)."""
    import bmesh
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.data.users > 1 and o.data.get("_l2"):
            continue
        mats = [m for m in o.data.materials if m]
        names = [m.name for m in mats]
        if any(x.startswith(("act_", "dyn_", "fx_")) for x in names):
            continue
        me = o.data
        if me.get("_l2"):
            continue
        me["_l2"] = 1
        if "custom_normal" in me.attributes:
            me.attributes.remove(me.attributes["custom_normal"])
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(42))
        n += 1
        emis = mats and all((_bsdf(m) is not None and _bsdf(m).inputs["Emission Strength"].default_value > 0.5) for m in mats)
        if emis:
            _setp(o, visible_shadow=False)
    print(f"look2: smoothed {n} meshes")


def soften_flakes():
    """Falling-snow cubes (sbx snow_rush / storm_rush / gold_rush: materials *flake) -> round soft glowing flakes:
    every cube island becomes a small smooth sphere with a soft-edged emissive material."""
    import bmesh
    mats = [m for m in bpy.data.materials if re.search(r"(^|_)s?g?flake$", m.name.split(".")[0])]
    if not mats:
        return
    for m in mats:
        b = _bsdf(m)
        col = tuple(b.inputs["Base Color"].default_value)[:3] if b else (1, 1, 1)
        gold = "gflake" in m.name
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
        fac = _math(nt, "POWER", _math(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), 2.5)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*col, 1)
        em.inputs["Strength"].default_value = 3.0 if gold else 1.6
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fac, mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        _setp(m, surface_render_method="BLENDED", use_transparent_shadow=True)
    done = set()
    for o in bpy.data.objects:
        if o.type != "MESH" or o.data.name in done or not any(m in mats for m in o.data.materials):
            continue
        done.add(o.data.name)
        me = o.data
        if "custom_normal" in me.attributes:
            me.attributes.remove(me.attributes["custom_normal"])
        pos = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", pos)
        pos = pos.reshape(-1, 3)
        # cluster corners into flakes (each cube = 8..24 corners within ~0.4 studs)
        kd = KDTree(len(pos))
        for i, p in enumerate(pos):
            kd.insert(p, i)
        kd.balance()
        seen = np.zeros(len(pos), bool)
        cubes = []
        for i in range(len(pos)):
            if seen[i]:
                continue
            idx = [j for _, j, _ in kd.find_range(pos[i], 0.42)]
            idx = [j for j in idx if not seen[j]]
            seen[idx] = True
            pts = pos[idx]
            c = pts.mean(0)
            r = float(np.max(np.linalg.norm(pts - c, axis=1))) if len(pts) > 1 else 0.08
            cubes.append((c, max(0.05, r * 0.75)))
        bm = bmesh.new()
        for c, r in cubes:
            ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
            bmesh.ops.translate(bm, verts=ret["verts"], vec=Vector(c.tolist()))
        for f in bm.faces:
            f.smooth = True
        bm.to_mesh(me)
        bm.free()
        _setp(o, visible_shadow=False)
        nfl = getattr(soften_flakes, "n", 0) + len(cubes)
        soften_flakes.n = nfl
    print(f"look2: {getattr(soften_flakes, 'n', 0)} snow cubes -> soft flakes")


def moon_halo():
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not any(m and "moon" in m.name for m in o.data.materials):
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        c = sum(bb, Vector()) / 8
        r = max((p - c).length for p in bb) * 0.6
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r * 3.2, location=c)
        h = bpy.context.object
        h.name = "MoonHalo"
        m = bpy.data.materials.new("l2_moonhalo")
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
        fac = _math(nt, "POWER", lw.outputs["Facing"], 6.0)
        inv = _math(nt, "SUBTRACT", 1.0, fac)
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*_srgb("#cfdcff"), 1); em.inputs["Strength"].default_value = 1.2
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        add = nt.nodes.new("ShaderNodeAddShader")
        sc = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(_math(nt, "MULTIPLY", inv, 0.5), sc.inputs["Fac"])
        nt.links.new(tr.outputs[0], sc.inputs[1]); nt.links.new(em.outputs[0], sc.inputs[2])
        nt.links.new(sc.outputs[0], add.inputs[0]); nt.links.new(tr.outputs[0], add.inputs[1])
        nt.links.new(sc.outputs[0], out.inputs["Surface"])
        _setp(m, surface_render_method="BLENDED")
        h.data.materials.append(m)
        _setp(h, visible_shadow=False)
        h.visible_camera = True
        h.visible_diffuse = h.visible_glossy = False


# ------------------------------------------------------------------ lights
def _clusters(objs, radius, key):
    """World-space centres of emissive pieces (window panes, bulbs): greedy clustering of the centres of the polygons
    whose material name contains key."""
    pts = []
    for o in objs:
        M = o.matrix_world
        idx = {i for i, m in enumerate(o.data.materials) if m and key(m.name)}
        for p in o.data.polygons:
            if p.material_index in idx:
                pts.append(M @ p.center)
    if not pts:
        return []
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    seen = set()
    out = []
    for i, p in enumerate(pts):
        if i in seen:
            continue
        grp = [j for _, j, _ in kd.find_range(p, radius) if j not in seen]
        seen.update(grp)
        out.append(sum((pts[j] for j in grp), Vector()) / len(grp))
    return out


def _in_view(cam, p, margin=0.15, far=80.0):
    ci = cam.matrix_world.inverted()
    q = ci @ p
    if q.z > -0.5 or -q.z > far:
        return False
    th = math.atan(12.0 / cam.data.lens)  # vertical half fov (sensor 24 mm)
    r = bpy.context.scene.render
    asp = r.resolution_x / r.resolution_y
    return abs(q.y / -q.z) < math.tan(th) * (1 + margin) and abs(q.x / -q.z) < math.tan(th) * asp * (1 + margin) + 0.3


def practical_pools(cam, winter_ext):
    """Warm light spilling out of lit windows + small coloured pools under string lights (only the ones the camera can
    see at the first frame, nearest first; cheap: short cutoff, bulbs without shadows)."""
    wins, bulbs = [], {}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.startswith(("MoonHalo",)):
            continue
        for m in o.data.materials:
            if not m:
                continue
            b = m.name.split(".")[0]
            if "winlit" in b or "bh_lit" in b:
                wins.append(o)
            elif "bulb" in b and "off" not in b:
                bs = _bsdf(m)
                col = tuple(bs.inputs["Emission Color"].default_value)[:3] if bs else (1, 0.8, 0.5)
                if sum(col) < 0.3 and bs:
                    col = tuple(bs.inputs["Base Color"].default_value)[:3]
                bulbs.setdefault(b, (col, []))[1].append(o)
    cp = cam.matrix_world.translation
    made = 0
    wc = _clusters(wins, 1.6, lambda n: "winlit" in n or "bh_lit" in n)
    print(f"look2: {len(wins)} window objects, {len(wc)} panes, {sum(_in_view(cam, p, 0.5, 120) for p in wc)} in view")
    for p in sorted([p for p in wc if _in_view(cam, p, 0.5, 120)], key=lambda p: (p - cp).length)[:10 if winter_ext else 0]:
        ld = bpy.data.lights.new("L2Win", "POINT")
        ld.color = _srgb("#ffb066")
        ld.energy = 420.0
        _setp(ld, shadow_soft_size=0.9, use_custom_distance=True, cutoff_distance=16.0, volume_factor=1.5)
        ob = bpy.data.objects.new("L2Win", ld)
        bpy.context.scene.collection.objects.link(ob)
        out = cp - p
        out.z = 0
        ob.location = p + (out.normalized() * 2.2 if out.length > 1e-3 else Vector()) - Vector((0, 0, 1.2))  # outside, low
        made += 1
    pool = []
    for bname, (col, objs) in bulbs.items():
        for p in _clusters(objs, 0.9, lambda n, bname=bname: n.split(".")[0] == bname):
            if _in_view(cam, p, 0.3, 45):
                pool.append((p, col))
    random.Random(4).shuffle(pool)
    pool.sort(key=lambda t: (t[0] - cp).length)
    nb = 0
    for p, col in pool[:18]:
        ld = bpy.data.lights.new("L2Bulb", "POINT")
        ld.color = tuple(min(1.0, c / max(col) if max(col) > 0 else 1) for c in col)
        ld.energy = 25.0
        _setp(ld, shadow_soft_size=0.05, use_shadow=False, use_custom_distance=True, cutoff_distance=4.5, volume_factor=0.5)
        ob = bpy.data.objects.new("L2Bulb", ld)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = p
        nb += 1
    print(f"look2: {made} window light pools, {nb} string-light pools")


def char_rim(look, winter_ext):
    """Rim light on the cast from behind / above, re-aimed at the camera every frame (light-linked to the actors)."""
    actors = [o for o in bpy.data.objects if o.type == "MESH" and any(m and m.name.startswith("act_") for m in o.data.materials)]
    if not actors:
        return None
    ld = bpy.data.lights.new("L2Rim", "SUN")
    ld.color = _srgb("#9cc4ff") if winter_ext else _srgb("#ffc78a")
    ld.energy = 4.0 if winter_ext else 3.0
    ld.angle = math.radians(8.0)
    _setp(ld, use_shadow=False)
    ob = bpy.data.objects.new("L2Rim", ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    col = bpy.data.collections.get("CharFillReceivers")
    if col is None:
        col = bpy.data.collections.new("L2RimReceivers")
        for o in actors:
            col.objects.link(o)
    ob.light_linking.receiver_collection = col
    return ob


def aim_rim(ob, cam):
    R = cam.matrix_world.to_3x3()
    fwd, right, up = R @ Vector((0, 0, -1)), R @ Vector((1, 0, 0)), R @ Vector((0, 1, 0))
    d = (-fwd * 1.0 - right * 0.7 - up * 0.9).normalized()  # from behind-right-above the subject towards the lens
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")


def aim_key(ob, cam):
    """The look's character fill, moved off the lens axis (45 deg to the side, higher): faces get modelling."""
    R = cam.matrix_world.to_3x3()
    fwd, right, up = R @ Vector((0, 0, -1)), R @ Vector((1, 0, 0)), R @ Vector((0, 1, 0))
    d = (fwd * 1.0 + right * 0.85 - up * 0.65).normalized()
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")


# ------------------------------------------------------------------ world: haze, stars
def world_extras(look, winter_ext, interior, night, haze=True):
    w = bpy.context.scene.world
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    twinkle = None
    if night and not interior:  # stars: tiny voronoi points on the upper dome, twinkling (noise in W = time)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "3D"; vo.inputs["Scale"].default_value = 260.0
        nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
        st = nt.nodes.new("ShaderNodeMapRange")
        st.inputs["From Min"].default_value, st.inputs["From Max"].default_value = 0.09, 0.02
        nt.links.new(vo.outputs["Distance"], st.inputs["Value"])
        tw = nt.nodes.new("ShaderNodeTexNoise"); tw.noise_dimensions = "4D"; tw.inputs["Scale"].default_value = 90.0
        nt.links.new(tc.outputs["Generated"], tw.inputs["Vector"])
        twinkle = tw.inputs["W"]
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        upm = nt.nodes.new("ShaderNodeMapRange"); upm.inputs["From Min"].default_value, upm.inputs["From Max"].default_value = 0.08, 0.35
        nt.links.new(sep.outputs["Z"], upm.inputs["Value"])
        k = _math(nt, "MULTIPLY", st.outputs[0], _math(nt, "MULTIPLY", upm.outputs[0], _math(nt, "MULTIPLY_ADD", tw.outputs["Fac"], 4.0, -0.9)))
        k = _math(nt, "MAXIMUM", k, 0.0)
        lp = nt.nodes.new("ShaderNodeLightPath")
        k = _math(nt, "MULTIPLY", k, lp.outputs["Is Camera Ray"])
        src = bg.inputs["Color"].links[0].from_socket
        add = nt.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"
        nt.links.new(k, add.inputs["Factor"]); nt.links.new(src, add.inputs[6]); add.inputs[7].default_value = (2.2, 2.3, 2.6, 1)
        nt.links.new(add.outputs[2], bg.inputs["Color"])
    if not haze:
        return twinkle
    # volume haze: a big volume box round the set (a WORLD volume in Eevee blocks all sky light, so never that):
    # thin outside (mountains fade, lamps and windows glow, god rays from shadowed lights), a breath of dust inside
    size = 70.0 if interior else 420.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, size * 0.25 if not interior else 10))
    box = bpy.context.object
    box.name = "L2Haze"
    box.scale = (size, size, size * 0.5 if not interior else 40)
    m = bpy.data.materials.new("l2_haze")
    mnt = m.node_tree
    mnt.nodes.clear()
    mo = mnt.nodes.new("ShaderNodeOutputMaterial")
    vol = mnt.nodes.new("ShaderNodeVolumePrincipled")
    fog = look.get("fog", "#2a2f66")
    vol.inputs["Color"].default_value = (*[min(1, c * 1.2 + 0.12) for c in _srgb(fog)], 1)
    vol.inputs["Density"].default_value = 0.0025 if not interior else 0.0015
    vol.inputs["Anisotropy"].default_value = 0.5
    mnt.links.new(vol.outputs[0], mo.inputs["Volume"])
    box.data.materials.append(m)
    _setp(box, visible_shadow=False)
    sc = bpy.context.scene.eevee
    _setp(sc, volumetric_start=0.5, volumetric_end=260.0 if not interior else 60.0, volumetric_tile_size="8",
          volumetric_samples=32, volumetric_sample_distribution=0.85, use_volumetric_shadows=False, volumetric_light_clamp=0.0)
    return twinkle


# ------------------------------------------------------------------ render preset + grade
def render_preset(scene, a, off=()):
    e = scene.eevee
    _setp(e, use_raytracing="rt" not in off, ray_tracing_method="SCREEN", use_fast_gi=True, fast_gi_method="GLOBAL_ILLUMINATION",
          fast_gi_distance=6.0, fast_gi_quality=0.5, fast_gi_resolution="2", shadow_ray_count=2, shadow_step_count=8,
          shadow_resolution_scale=1.0, use_shadows=True, use_overscan=True, overscan_size=3.0, motion_blur_steps=1,
          gi_diffuse_bounces=2, bokeh_max_size=60.0, use_bokeh_jittered=False)
    rto = getattr(e, "ray_tracing_options", None)
    if rto:
        _setp(rto, resolution_scale="2", use_denoise=True, screen_trace_quality=0.4, screen_trace_thickness=0.4)
    r = scene.render
    _setp(r, use_motion_blur=not getattr(a, "no_motion_blur", False) and "mb" not in off, motion_blur_shutter=0.28)
    if "gi" in off:
        _setp(e, use_fast_gi=False)


def _vignette_img(W, H, strength=0.42):
    path = os.path.join(TEXDIR, f"vignette_{W}x{H}.png")
    os.makedirs(TEXDIR, exist_ok=True)
    if not os.path.exists(path):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = (xx / W - 0.5) * 2, (yy / H - 0.5) * 2 * (H / W) ** 0.5 * 0.75
        r2 = u * u * 0.9 + v * v
        val = 1 - strength * np.clip(r2 / 1.6, 0, 1) ** 1.5
        rgba = np.stack([val, val, val, np.ones_like(val)], -1)
        im = bpy.data.images.new("l2_vig_paint", W, H, alpha=False, float_buffer=True)
        im.pixels.foreach_set(rgba.ravel())
        tmp = f"{path[:-4]}.{os.getpid()}.png"
        im.filepath_raw = tmp
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
        os.replace(tmp, path)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = "Non-Color"
    return img


def compositor(scene, W, H, night):
    """Bloom (wide + tight), colour balance (cool shadows, warm highlights), vignette. 5.x compositor node group."""
    nt = bpy.data.node_groups.new("PostL2", "CompositorNodeTree")
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = nt
    out_in = nt.nodes.new("NodeGroupOutput").inputs[0]
    rl = nt.nodes.new("CompositorNodeRLayers")
    last = rl.outputs["Image"]
    for thr, strength, size in ((1.2, 0.3, 0.8), (2.5, 0.55, 0.5)):
        g = nt.nodes.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        g.inputs["Quality"].default_value = "High"
        g.inputs["Threshold"].default_value = thr
        g.inputs["Strength"].default_value = strength
        g.inputs["Size"].default_value = size
        nt.links.new(last, g.inputs["Image"])
        last = g.outputs["Image"]
    cb = nt.nodes.new("CompositorNodeColorBalance")
    cb.inputs["Factor"].default_value = 1.0
    ins = list(cb.inputs)
    lift = next(s for s in ins if s.name == "Lift" and s.type == "RGBA")
    gain = next(s for s in ins if s.name == "Gain" and s.type == "RGBA")
    gamma = next(s for s in ins if s.name == "Gamma" and s.type == "RGBA")
    lift.default_value = (0.985, 1.0, 1.03, 1) if night else (0.99, 1.0, 1.02, 1)
    gamma.default_value = (1.0, 1.0, 1.0, 1)
    gain.default_value = (1.06, 1.02, 0.96, 1)
    nt.links.new(last, cb.inputs["Image"])
    last = cb.outputs["Image"]
    vi = nt.nodes.new("CompositorNodeImage")
    vi.image = _vignette_img(W, H)
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(last, mul.inputs[6]); nt.links.new(vi.outputs["Image"], mul.inputs[7])
    last = mul.outputs[2]
    nt.links.new(last, out_in)
    vs = scene.view_settings
    for vt, lk in (("AgX", "AgX - Punchy"), ("AgX", "AgX - Medium High Contrast")):
        try:
            vs.view_transform, vs.look = vt, lk
            break
        except TypeError:
            continue


# ------------------------------------------------------------------ entry points
EXTERIOR_LOOKS = ("xmas_night", "xmas_city", "city_day", "snow_day", "frost_dusk", "frost_night", "frost_storm", "frost_runway", "frost_aurora", "night_town")
NIGHT_LOOKS = ("xmas_night", "xmas_city", "night_town", "night_room", "frost_night", "frost_runway", "frost_aurora", "sky_storm", "lair")


class Look2:
    def __init__(self, scene, shot, look_name, look, cam, a, size):
        cfg = shot.get("look2") or {}
        off = set((getattr(a, "look2_off", "") or "").split(",")) - {""}  # --look2-off haze,rt,mb,gi,pools,dof,rim
        self.cam = cam
        self.shot = shot
        winter = any(m.name.startswith("sb_snow") for m in bpy.data.materials) or look.get("snow")
        self.interior = look_name not in EXTERIOR_LOOKS or cfg.get("interior", False)
        self.winter_ext = bool(winter) and not self.interior
        self.night = look_name in NIGHT_LOOKS
        stats = style_materials(cfg.get("mat", {}), self.winter_ext)
        print("look2 materials:", ", ".join(f"{k} {v}" for k, v in sorted(stats.items())))
        smooth_and_flag(None)
        soften_flakes()
        moon_halo()
        self.rim = char_rim(look, self.winter_ext) if "rim" not in off else None
        self.key = bpy.data.objects.get("CharFill")
        if self.key is not None:
            self.key.data.energy *= cfg.get("key", 1.0)
            self.key.data.angle = math.radians(35)
        self.twinkle = world_extras(look, self.winter_ext, self.interior, self.night, haze="haze" not in off)
        render_preset(scene, a, off)
        compositor(scene, size[0], size[1], self.night)
        scene.view_settings.exposure += cfg.get("exposure", 0.25)  # the grade (vignette, punchy contrast) eats ~1/4 stop
        self.auto_dof = cfg.get("dof", True) and a.fstop is None and "dof" not in off
        self.dof_k = cfg.get("dofK", 1.0)
        self.no_pools = cfg.get("pools") is False or "pools" in off

    def setup_lights(self):
        """After the camera sits at the first frame: light pools for what it can see."""
        if not self.no_pools:
            practical_pools(self.cam, self.winter_ext)

    def frame(self, sc):
        cam = self.cam
        if self.rim is not None:
            aim_rim(self.rim, cam)
        if self.key is not None:
            aim_key(self.key, cam)
        if self.twinkle is not None:
            self.twinkle.default_value = (sc.frame_current + sc.frame_subframe) * 0.08
        if self.auto_dof:  # close / medium shots get a soft background; wide shots stay sharp
            fd = cam.data.dof.focus_distance
            if fd <= 0.01 or fd > 40:
                cam.data.dof.use_dof = False
            else:
                cam.data.dof.use_dof = True
                cam.data.dof.aperture_fstop = max(0.35, min(2.5, fd * 0.09)) / self.dof_k
