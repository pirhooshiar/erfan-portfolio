"""Download the CC0 PBR textures (and an optional CC0 sky HDRI) the Eevee path uses, from Poly Haven.

    python blender/fetch_textures.py            # 1k maps (fast, enough for 1080x1920 Shorts)
    python blender/fetch_textures.py --res 2k   # sharper close-ups

Writes blender/textures/<slot>/{diff,rough,disp}.jpg (git-ignored) and blender/textures/CREDITS.txt with the exact
asset pages used. Every Poly Haven asset is CC0 (https://polyhaven.com/license). Plain Python 3, no extra packages.
Each slot lists candidate asset ids; the first one that exists is used (falls back to a keyword search).
"""
import argparse
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
API = "https://api.polyhaven.com"
UA = {"User-Agent": "blokko-render-texture-fetch"}

SLOTS = {  # slot -> (candidate ids, search keywords)
    "grass": (["aerial_grass_rock", "leafy_grass", "forrest_ground_01"], ["grass"]),
    "paving": (["cobblestone_floor_001", "cobblestone_floor_03", "cobblestone_square_01", "patterned_paving_02"],
               ["cobble", "paving"]),
    "brick": (["red_brick_03", "red_bricks_04", "brick_wall_001"], ["brick"]),
    "wood": (["wood_table_001", "wood_floor_deck", "brown_planks_03"], ["plank", "wood"]),
}
HDRI = ["kloofendal_48d_partly_cloudy_puresky", "kloppenheim_06_puresky"]
MAPS = {"diff": ["Diffuse", "diff"], "rough": ["Rough", "rough"], "disp": ["Displacement", "disp"]}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def files(aid):
    try:
        return json.loads(get(f"{API}/files/{aid}"))
    except Exception:  # noqa: BLE001
        return None


def pick(cands, words, catalog):
    for aid in cands:
        f = files(aid)
        if f:
            return aid, f
    for aid in sorted(catalog):
        if any(w in aid for w in words):
            f = files(aid)
            if f:
                return aid, f
    raise SystemExit(f"no Poly Haven asset found for {words}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="1k")
    ap.add_argument("--hdri", action="store_true", help="also fetch a CC0 sky HDRI (use with eevee_shot.py --hdri)")
    a = ap.parse_args()
    catalog = json.loads(get(f"{API}/assets?t=textures"))
    credits = ["Textures from Poly Haven (CC0, https://polyhaven.com/license):"]
    for slot, (cands, words) in SLOTS.items():
        aid, f = pick(cands, words, catalog)
        os.makedirs(os.path.join(OUT, slot), exist_ok=True)
        for key, names in MAPS.items():
            m = next((f[n] for n in names if n in f), None)
            if not m:
                continue
            res = m.get(a.res) or m[sorted(m)[0]]
            src = res.get("jpg") or res.get("png")
            ext = ".jpg" if "jpg" in res else ".png"
            dst = os.path.join(OUT, slot, key + ext)
            if not os.path.exists(dst):
                with open(dst, "wb") as fh:
                    fh.write(get(src["url"]))
            print(f"{slot}: {aid} {key} -> {dst}")
        credits.append(f"  {slot}: {aid}  https://polyhaven.com/a/{aid}")
    if a.hdri:
        for hid in HDRI:
            f = files(hid)
            if f:
                url = f["hdri"]["2k"]["hdr"]["url"]
                dst = os.path.join(OUT, "sky.hdr")
                with open(dst, "wb") as fh:
                    fh.write(get(url))
                credits.append(f"  hdri: {hid}  https://polyhaven.com/a/{hid}")
                print("hdri:", hid, "->", dst)
                break
    with open(os.path.join(OUT, "CREDITS.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(credits) + "\n")
    print("\n".join(credits))


if __name__ == "__main__":
    main()
