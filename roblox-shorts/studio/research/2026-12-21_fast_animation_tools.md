# Fast, high-quality Roblox-style animation: research (2026-12-21)

## How the popular creators work (evidence is thin, mostly forums)
- Most use **Roblox Studio + Moon Animator** (now paid) to pose and key R6 rigs in ready-made maps, then screen-record or export. Studio is called much faster than Blender for simple acting. [DevForum](https://devforum.roblox.com/t/making-animation-videos-moon-animator-or-blender/2588304), [DevForum](https://devforum.roblox.com/t/how-to-make-roblox-animations-for-trailersyoutube/2572053)
- Higher-end channels **pose in Studio, export, and render in Blender** (Eevee/Cycles) for sunlight, DOF and soft shadows.
- They are fast because they reuse maps, characters and animation clips, edit in a timeline tool, and render on a desktop GPU. Many outsource on Fiverr. Note: YouTube's inauthentic-content policy targets templated, repeated stories, so each episode needs a distinct story.

## Top 5 actions (ranked)

**1. Render in Blender Eevee on a rented GPU instead of Three.js on CPU**
- Cost: about $0.30-0.90/h for an RTX 4090 on Vast.ai/RunPod ([Vast](https://vast.ai/blog/how-much-does-it-cost-to-rent-a-gpu-in-the-cloud), [RunPod](https://www.runpod.io/gpu-cloud/pricing)). Managed farms cost $4-8/h ([iRender](https://irendering.net/cloud-render-farm-pricing/)). Expect about $0.50-1 per Short.
- Speed: Eevee runs near real time on a mid-range GPU ([iRender](https://irendering.net/cloud-rendering-for-blender/)). 2,940 frames at 1080x1920 should take roughly 10-25 min. This is an estimate; benchmark one frame first.
- Quality: very high (soft shadows, AO, bloom, DOF, PBR materials).
- Risk: medium. It needs headless EGL rendering (Blender 3.4+ on Linux). Eevee without a GPU falls back to llvmpipe, which is slow or crashes ([Blender commit](https://lists.blender.org/pipermail/bf-blender-cvs/2022-August/176810.html)). Community hosts can drop mid-render.

**2. Build a reusable kit: sets, poses, and a clip library**
- Cost: one-time build effort. Then about 70% of each episode is assembly, not new work.
- Approach: make 5-8 lit sets (park, school, house, street) with CC0 PBR textures and HDRIs from [Poly Haven](https://polyhaven.com), plus an Action library of walk, talk, point, shrug, cry and similar clips.
- Speed: large. Quality: consistent.
- Risk: low.

**3. Get free mocap and retarget it to R6**
- Use the **CMU mocap** BVH files (2,548 clips, "free for any project"; [cgspeed](https://www.sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-daz-friendly-bvh-release-of-cmus-motion-capture-database), [CMU](https://mocap.cs.cmu.edu/resources.php)) and retarget them to an R6 rig ([community R6 IK+FK rig](https://devforum.roblox.com/t/r6-ik-fk-blender-rig/3586405)).
- Avoid the Bandai Namco dataset (3.4k stars): it is CC BY-NC 4.0, which does not allow monetized use ([repo](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset)).
- Quality: more natural body acting. Exaggerate the poses by hand so the motion reads as "Roblox".
- Risk: low-medium. Retargeting to R6's 6 rigid parts needs a bpy script.

**4. Automate face swaps with lip sync**
- Run [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) (2.9k stars, CLI) on the voiceover to get mouth-shape timings, then key face-decal texture swaps. Blender add-on: [Rhubarb Lipsync NG](https://github.com/Premik/blender_rhubarb_lipsync_ng) (Blender 4.2+). We could also simply parse Rhubarb's JSON in our own pipeline.
- Cost: $0. Speed: removes manual mouth keys.
- Quality: big expressive faces that stay in sync with the voice.
- Risk: low.

**5. If we stay CPU-only, upgrade Three.js (cheap stopgap)**
- Bake lighting and AO in Blender Cycles (CPU is fine because it is a one-time bake per set) and store it in the glTF emissive slot, then swap it to `.lightMap` after loading ([forum](https://discourse.threejs.org/t/ambient-oclusion-vs-lightmaps/31333/6.md)).
- Add an HDRI environment, PBR textures, [N8AO](https://github.com/N8python/n8ao) with [pmndrs/postprocessing](https://github.com/pmndrs/postprocessing) (DOF, bloom, tone mapping), PCF soft shadows, and supersampled output (no TAA needed for offline rendering).
- Cost: $0. Quality: noticeably better, but below Eevee.
- Speed: slower per frame under SwiftShader (SSAO and DOF are expensive). Bakes do most of the work.
- Risk: low.

## Other tools checked
- [Roblox/roblox-blender-plugin](https://github.com/Roblox/roblox-blender-plugin): 273 stars, MIT. It only uploads assets to Roblox.
- [Cautioned/Blender-Animations-Plugin](https://github.com/Cautioned/Blender-Animations-Plugin): 142 stars, GPL-3.0. Live sync between Studio and Blender rigs; needs a Studio desktop.
- [three-gpu-pathtracer](https://github.com/gkjohnson/three-gpu-pathtracer): path tracer, needs a GPU, too slow for 2,940 frames on CPU.

GitHub's API was blocked for this session, so last-update dates were not verified. Check them before adopting any tool.
