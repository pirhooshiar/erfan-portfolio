# Eevee render path on the Windows PC

Target: Blender 5.3 (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`), AMD Radeon RX 6600 XT (8 GB),
repo at `C:\Users\epirh\Blokko\repo\roblox-shorts\render`. Commands below are for **Git Bash**; PowerShell
versions use the same arguments (`&` before the quoted blender path, backtick for line breaks).

## How it works
1. `blender/bake_shot.js` runs the normal Three.js stage (same motion, poses, walks, faces, camera as `render.js`)
   in headless Chromium and writes `out/bake/<shot>/` (scene.glb + frames.json + face images). Seconds, no GPU needed.
   Kai and other core actors are swapped for their `assets/cast/` versions (Kai without headphones); `--no-cast` keeps the core ones.
2. `blender/eevee_shot.py` imports the bake and renders it in Eevee with a sunny look: toon sky with puffy clouds,
   soft sun shadows, screen-space GI/AO, bloom, DOF (optional distance haze) from the shot's `bokeh`, CC0 PBR detail on
   grass, paving, brick and wood. `eevee_shot.py` bakes by itself if the bake is missing.

## One-time setup
```bash
cd /c/Users/epirh/Blokko/repo/roblox-shorts/render
npm install                        # three + postprocessing (package.json)
npm install --no-save playwright   # + its Chromium:
npx playwright install chromium
python blender/fetch_textures.py   # CC0 textures -> blender/textures/ (git-ignored), ~40 MB at 1k; --res 2k for sharper
export BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
```
Without `fetch_textures.py` everything still renders with procedural stand-in materials.
If node_modules lives elsewhere: `export RENDER_NODE_MODULES=/path/to/node_modules`. Node must be on PATH
(or `export NODE=/c/Program\ Files/nodejs/node.exe`).

## Render one test frame (look check)
```bash
"$BLENDER" -b --factory-startup -P blender/eevee_shot.py -- \
  --shot shots/part1_v2/l04p_bat_promo.json --frames 40-40 --samples 32 --out out/eevee/test
```
-> `out/eevee/test/l04p_bat_promo_0040.png`. The first frame includes the shader compile (~10-20 s); the log prints
`s/frame` for the rest. Add `--res 0.5` (540x960) for quick looks, `--jpg` for small files,
`--save-blend out/check.blend` to open the built scene in the Blender UI.

## Render a whole shot / a range on the GPU
```bash
"$BLENDER" -b --factory-startup -P blender/eevee_shot.py -- \
  --shot shots/part1_v2/l04p_bat_promo.json --frames 0-115 --samples 64 --out out/eevee/l04p_bat_promo
ffmpeg -y -framerate 30 -i out/eevee/l04p_bat_promo/l04p_bat_promo_%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p out/eevee/l04p_bat_promo.mp4
```
(The frame numbers in the file names are the shot's own frames; add `-start_number A` to ffmpeg when the range starts at A.)

## Many shots (batch, MP4 per shot)
```bash
python blender/eevee_parallel.py --blender "$BLENDER" --workers 2 --out out/eevee shots/part1_v2/*.json -- --samples 64
```
Bakes each shot once, splits frames over 2 Blender processes (one compiles/loads while the other renders; 3+ just
fights over the 8 GB of VRAM), writes PNGs + `out/eevee/<shot>.mp4`. Logs: `out/eevee/<shot>/log_*.txt`.
Then cut as before: `python3 edit.py shots/edit_part1_v2.json --shots out/eevee ...` (same file names as `parallel.js`).

## Options (`eevee_shot.py -- ...`)
| option | what |
|---|---|
| `--samples N` | Eevee TAA samples (32 drafts, 64 finals; more = smoother shadows/DOF, linear cost) |
| `--res 540x960` or `--res 0.5` | output size (default: shot `size`, 1080x1920) |
| `--fstop F` | DOF strength (default 5.6 / shot bokeh; lower = blurrier background, 0 = off) |
| `--motion-blur` | Eevee motion blur (sub-frames replay the bake, so walks blur correctly) |
| `--sky physical` / `--hdri file.hdr` | Blender physical sky, or an HDRI (`fetch_textures.py --hdri` -> `blender/textures/sky.hdr`) |
| `--haze` / `--no-bloom` | distance haze from the mist pass (off by default) / no bloom |
| `--no-textures` | procedural materials even if textures exist |
| `--rebake` | re-run the Three.js bake (after editing the shot JSON) |
| `--no-powers` | plain port of the Three.js sprite FX, without the cinematic power FX (web/powers.js) |
| `--engine cycles --device HIP --samples 64` | Cycles fallback on the Radeon (HIP), slower but path traced |

## Notes / troubleshooting
- Blender crashed mid-range? Re-run the same command with `--skip-existing`: it resumes at the first missing frame.
  `eevee_parallel.py` does this by itself (`--retries 5`). On the Linux CPU box (software OpenGL) Eevee segfaulted on
  every 2nd frame at 32 samples; the resume loop rendered the range anyway. Not seen on a real GPU so far.
- AMD card: Eevee runs on it directly (OpenGL/Vulkan). For the Cycles fallback use `--device HIP` (not CUDA/OPTIX).
- Always pass `--factory-startup`: user prefs/add-ons can change colour management and the engine.
- Exposure: AgX "Medium High Contrast", sun 4.2 + rim 1.6, toon sky ~1.0. If it looks washed out, the usual cause is
  a different view transform; check the log line `scene built ... f/...` and do not raise sky strength.
- Edited a shot JSON? Use `--rebake` (the bake is cached in `out/bake/<shot>/` and reused while it covers the range).
- FX: every Three.js sprite/point (sparkles, halo, boo puffs, candy bursts, embers, aura, glove glow sprite) is baked per
  frame by `web/bake.html` (positions, sizes, colours, opacity from the same fx.js code) and replayed as camera-facing
  emissive quads (pooled objects, bloom). On top, `web/powers.js` adds the cinematic powers (default on; `--no-powers`
  for the plain port): Max gold aura + light rays + rising wisps + swirling glints, flight trail, landing shockwave +
  dust, crackling glove arcs; Gloom smoke tendrils, shadow aura, violet eyes, ash falling off while he grays, gold chest
  spark when cheered; boo puffs as dark toon clouds that pop. Gray drain, gold rim glow and glove emission are material
  nodes. Strength knobs: `FX_GAIN_ADD`, `FX_TINT`, `FX_GAIN_PUFF` at the top of the FX section in `eevee_shot.py`.
- Edit: `edit.py` concats the shot MP4s as they are, so render the finals at full size (no `--res`) to match parallel.js.
- Shots lit `snow_day` (Big Freeze, Glimmer Bay snow set) get the Eevee snow look automatically: ice-blue sky, cool
  white sun, snow-field ground, exposure -0.12. Everything else gets the sunny look.
- The city looks (`fair_dusk`, `rain_night`) are replaced by the sunny look (`--look sunny_day`):
  the fair set keeps its daytime backdrop (houses, hills, trees). `--look keep` bakes the city too, but lighting stays daytime.
