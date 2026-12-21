# Roblox video tools: look and speed

Date: 2026-12-21. Research plus a small speed test on our cloud machine. No pipeline code was changed.
Owner notes: shots are too close on faces, and the hair is too blocky. He wants cooler, kid-friendly hair: spiky, white, blonde, orange, red, black with blue tips. Zoom out sometimes, not always.
Rules kept: original characters only. No other creator's assets, frames or transcripts saved here.

## 1. Do this first (ranked)

| # | Do this | Effort | Cost | Expected gain |
|---|---|---|---|---|
| 1 | **Render on a GPU.** Run the same `render.js` on a machine with a real GPU: the owner's PC in Chrome, or a rented GPU. | Half a day to set up | $0 on the PC. About $0.34/hr for a rented RTX 4090. That is cents per Short. | About 10x faster or more (estimate, not tested). This is the only step that gets us near "minutes per Short". |
| 2 | **Render at 720x1280, upscale to 1080x1920 in ffmpeg** (lanczos plus a light sharpen). Keep 1080 for hero close-ups only. | 1 hour | $0 | **Measured 1.8x faster** (0.91 to 0.50 s/frame with 4 workers). Slightly softer image. DOF and motion blur hide most of it. |
| 3 | **Make depth of field cheaper.** Set DOF `resolutionScale` to 0.5. Turn DOF off on wide shots. Drop MSAA from 4 to 0 or 2. | 1 hour | $0 | **Measured:** DOF costs about 0.7 s of 1.67 s per frame. Half-res DOF plus no MSAA cut render time 18% (1.67 to 1.37 s). DOF off cuts it 42%. |
| 4 | **Rebuild hair as spiky locks.** Build hair from separate tapered spikes and locks, not one sculpted cap. Add bangs over the forehead, more volume, and two-tone colour with a light tip. Make 5 original styles: white, blonde, orange, red, and black with blue tips. Round off the head edges a little. | 1 day | $0 | The biggest look gain. It fixes the "helmet" and blocky look the owner named. |
| 5 | **Camera kit with wider shots.** Use 3 presets: wide "player cam", medium two-shot (default), and reaction close-up (about 1 shot in 4). Use a wider lens and leave headroom above the hair. Keep captions out of the bottom UI zone. | 2 hours | $0 | Fixes "too close". Shows the hair and outfits, which is what kids look at. |

Steps 2 and 3 together should roughly halve render time today. Step 1 is the real fix for speed.

## 2. Speed: what I measured

Test: shot `p1_s3_wheel_wide` (big set and crowd), 1080x1920, frames 10 to 14, on 4 vCPU. I ran it on a copy of the renderer in the scratchpad. Numbers vary by about ±15% between runs.

| Setup | Time | Note |
|---|---|---|
| Baseline, 1 worker | 1.67 s render + 0.11 s PNG screenshot per frame | Almost all of the time is WebGL drawing, not the screenshot. |
| JPEG screenshot instead of PNG | Saves about 40 ms per frame | Too small to matter. |
| MSAA 4 to 0 | 1.49 s | About 10% faster. |
| Shadows: PCFSoft to PCF, or off | No clear change | Shadows are not the cost. |
| DOF at half res | 1.38 s | |
| DOF at half res + MSAA 0 | 1.37 s | |
| DOF off | 0.97 s | DOF is the biggest single cost. |
| 720x1280 | 1.02 s | 44% of the pixels, 61% of the time. Some cost does not scale with pixels. |
| 540x960 | 0.81 s | |
| 1 / 2 / 4 workers (throughput) | 2.42 / 1.33 / 0.91 s per frame | 4 workers are 2.6x faster than 1. Always use 4. |
| 4 workers, 720x1280 | **0.50 s per frame** | Best result we can get on CPU without changing the look. |
| 4 workers, 1080, half-res DOF + MSAA 0 | 0.79 s per frame | |
| Mesa llvmpipe instead of SwiftShader (`--use-angle=gl-egl`) | 2.55 s vs 1.95 s in the same run | **Slower.** Keep SwiftShader. |
| Blender EEVEE on CPU (llvmpipe), default scene, 1080x1920, 16 samples | 17.5 s for one frame | EEVEE now runs headless once `libegl1` is installed, but it is far too slow on CPU. |

What this means for a 60 s Short (1,800 frames): about 27 min now, about 15 min at 720p, and a few minutes on a GPU.

Why "people do it in 5 minutes": most creators record Roblox in real time. They pose in Studio and capture the screen with OBS, so there is no per-frame render ([our earlier study](2026-12-20_how_roblox_story_channels_film.md); [DevForum: making Roblox animations for YouTube](https://devforum.roblox.com/t/how-to-make-roblox-animations-for-trailersyoutube/2572053)). A GPU gives us the same real-time speed.

Machine changes for the test: I installed `libegl1`, `libegl-mesa0` and `mesa-vulkan-drivers` with apt, and put `bpy` 5.3.1 in a scratch venv. I did not change anything in the repo.

## 3. Tools: what creators use and what gives the "real Roblox" look

- **Moon Animator 2** is a Studio plugin with keyframes for rigs, props and the camera. It is the common tool for Roblox story animation. It costs $19.99 to $29.99 (sources disagree), publisher @xsixx. Avoid "free" copies. ([DevForum guide](https://devforum.roblox.com/t/getting-started-with-moon-animator-2-unofficial/476330), [Tripo guide](https://www.tripo3d.ai/blog/moon-animator-roblox), [price page](https://thetoolstrunk.com/how-much-is-moon-animator/)). It only helps if we film inside Roblox Studio.
- **Blender with Roblox rigs** is used for "GFX" and premium renders. Creators use EEVEE for a soft, cartoony look and Cycles for realism ([DevForum GFX tutorial](https://devforum.roblox.com/t/create-roblox-gfx-tutorial-blender-2881828329/890782), [render overview](https://devforum.roblox.com/t/blender-render-overview/881370), [Roblox to Blender rig pipeline](https://devforum.roblox.com/t/full-roblox-%E2%86%94-blender-rig-animation-pipeline-motor6d-bone-compatible-ikfk-ikfk-switching/4042154)). EEVEE needs a GPU to be fast. On CPU it needs software OpenGL and is slow ([Blender devtalk](https://devtalk.blender.org/t/blender-2-8-unable-to-open-a-display-by-the-rendering-on-the-background-eevee/1436)). Our own test gave 17.5 s per frame.
- **Roblox's own look** comes from Future lighting, Atmosphere, Bloom, ColorCorrection and light DOF ([Roblox post-processing docs](https://create.roblox.com/docs/environment/post-processing-effects)). Our three.js chain (soft shadows, bloom, ACES, vignette) already copies this. Toon shading and outlines ([three.js MeshToonMaterial](https://threejs.org/docs/api/en/materials/MeshToonMaterial.html), [OutlineEffect](https://threejs.org/docs/pages/OutlineEffect.html)) would make it look less like the real game. Skip them.
- **Editing:** CapCut or Premiere. Our ffmpeg and `edit.py` already cover this ([earlier study](2026-12-20_how_roblox_story_channels_film.md)). Remotion is not needed.
- **Faces:** Roblox has classic face decals and newer "dynamic heads" with facial rigs ([Roblox dynamic heads docs](https://create.roblox.com/docs/avatar/dynamic-heads.md)). Story Shorts mostly use classic decals with swapped expressions. Our 20 painted faces already match that.

## 4. Why their characters look better

- **Hair is a separate, smooth accessory mesh,** built from strands or locks with subdivision and smooth shading, not voxel blobs ([DevForum: easiest way to make hair](https://devforum.roblox.com/t/easiest-way-to-make-hair-in-blender/566473), [DevForum: UGC hair](https://devforum.roblox.com/t/how-do-you-make-ugc-hair/757456)). Smooth shading only works if the faces are connected. Low-poly hair shows sharp shading ([smooth shading thread](https://devforum.roblox.com/t/how-to-get-smooth-shading-on-an-roblox-object-in-blender/841715)). Accessory textures use baked lighting, not PBR ([same UGC thread](https://devforum.roblox.com/t/how-do-you-make-ugc-hair/757456)). Hair is limited to about 4,000 triangles and 2048px textures, so it stays light ([Nilo on limits](https://nilo.io/articles/roblox-accessory-performance-requirements), [Roblox accessory specs](https://create.roblox.com/docs/avatar/rigid-accessories/specifications)).
- **Spiky anime hair** is made from separate spikes or flat-modeled locks wrapped onto the head ([BlenderArtists: hair spikes](https://blenderartists.org/t/flat-modeling-anime-toon-hair/1204349), [BlenderNation: flat modeling anime hair](https://www.blendernation.com/2020/02/01/flat-modeling-anime-hair/)). Our `r6.py sculpt()` unions shapes and voxel-remeshes them into one cap. That is why our hair reads as a helmet (seen in our close-up render of `p1_s2`).
  - **Plan:** add a `spikes()` builder: 12 to 25 tapered, slightly curved cones in a fan from the crown, plus 3 to 5 bang locks over the forehead. Use subdivision level 1 and shade smooth. Give each style a gradient (dark root, light tip) and one hand-painted highlight band.
  - **5 original styles:** white swept spikes; blonde messy spikes; orange short spikes with an undercut; red long front fringe; black with blue tips. They are original designs, not copies of anime characters.
- **Free hair packs:** Quaternius models are CC0 ([license summary](https://licenseorg.com/guide/3d-assets/quaternius), check quaternius.com). OverScore's modular set on OpenGameArt is CC0 and includes hair ([OpenGameArt](https://opengameart.org/content/overscore-proxy-modular-low-poly-female-character-creation-set)). Both are generic low-poly hair, not Roblox-anime style. Our own builder is the better fit.
- **Camera:** Roblox's default field of view is 70° ([Roblox Camera docs](https://create.roblox.com/docs/workspace/camera)). Our renderer uses 36°, a long lens that pushes faces close. Rival channels shoot at chest-to-head height with 1 to 3 characters in frame ([earlier study](2026-12-20_how_roblox_story_channels_film.md)).
  - **Plan:** use 45 to 55° for medium and two-shots and 70° for the wide player cam. Leave headroom so the hair is never cut off.
  - **Captions:** keep captions and faces inside the centre safe area. Keep the bottom 300 to 670 px and the right 100 to 190 px clear of important things, because the Shorts UI covers them ([Kapwing safe zone](https://www.kapwing.com/video-editor/youtube-shorts/safe-zone), [Google safe-zone PDF](https://services.google.com/fh/files/misc/universalsafezones-youtube.pdf)).

## 5. Speed tools: honest view

- **SwiftShader vs llvmpipe:** online reports conflict ([SwiftShader group](https://groups.google.com/g/swiftshader/c/QKcxP0e-PTA/m/5mGeI7oJDAAJ)). On our box, SwiftShader won. Chrome is removing automatic SwiftShader fallback, so keep the explicit `--enable-unsafe-swiftshader` flag ([Chromium SwiftShader doc](https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/swiftshader.md), [blink-dev](https://groups.google.com/a/chromium.org/g/blink-dev/c/yhFguWS_3pM)).
- **Real-ESRGAN upscaler:** the anime-video model is small, but I found no CPU timings ([Real-ESRGAN](https://github.com/xinntao/real-esrgan), [anime video model](https://mintlify.com/xinntao/Real-ESRGAN/models/video-models)). On 4 CPU cores it would likely cost more time than it saves. This is an estimate, not tested. Use ffmpeg lanczos instead. Try Real-ESRGAN only on a GPU.
- **Postprocessing:** we already use pmndrs `postprocessing`. N8AO (ambient occlusion) would add depth but costs more per frame. Try it only on a GPU ([pmndrs/postprocessing](https://github.com/pmndrs/postprocessing), [N8AO](https://github.com/N8python/n8ao)).
- **GPU (the real fix):** headless Chrome can use an NVIDIA GPU on Linux with `--use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface` and the right drivers ([Chrome blog](https://developer.chrome.com/blog/supercharge-web-ai-testing), [Chromium doc](https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/server-side-headless-linux-chrome-with-gpus.md)). A RunPod RTX 4090 costs about $0.34/hr on community cloud, billed per second. Community pods can be reclaimed ([RunPod 4090](https://www.runpod.io/gpu-models/rtx-4090), [compute prices](https://computeprices.com/providers/runpod/gpus/rtx4090)).
  - With a GPU, the frame draw should take tens of ms, and the screenshot plus encode (about 0.1 s) becomes the limit. My estimate is 10 to 20x faster than now, or about 3 to 5 min per 60 s Short, at under $0.10 each. This is not tested yet.
  - The simplest first try is the owner's PC: run `node render.js` there with the swiftshader flags removed. It costs nothing.
