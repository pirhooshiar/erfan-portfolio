# How Roblox story creators go fast, and what we should copy

Date: 2026-12-21. Research only. No pipeline code was changed.
Builds on: [fast animation tools](2026-12-21_fast_animation_tools.md), [video tools](2026-12-21_roblox_video_tools.md), [how story channels film](2026-12-20_how_roblox_story_channels_film.md). I do not repeat those here.
Limits: devforum.roblox.com, patreon.com, studio.blender.org and most blogs could not be opened from this machine. I used search snippets for them. YouTube was not watched. Tags: **[sourced]** = a link backs it. **[guess]** = my estimate, not tested.

## 1. The short answer

- They are not faster at rendering. They are faster because **most of each video is already built**. The same 5-10 sets, the same rigs, the same poses, the same camera spots. A new episode is a new script dropped into old parts. [sourced for sets, see the 2026-12-20 study; guess for the exact share]
- They **pose, they do not animate**. Most shots are a held pose plus a face swap. Moon Animator users say simple scenes are "a lot quicker in Studio than Blender" ([DevForum](https://devforum.roblox.com/t/making-animation-videos-moon-animator-or-blender/2588304)). [sourced]
- Many of them **never render frame by frame**. Story channels in Brookhaven-style games record in real time with OBS ([guide](https://makeahitsong.com/blog/roblox-brookhaven-imovies-and-film), [OBS how-to](https://recorder.easeus.com/screen-recording-tips/how-to-record-roblox-with-obs.html)). Blender channels render, but usually short clips and low samples. [sourced, weak sources]
- Paid help is common and slow too. Fiverr Roblox animators charge about $10-20 per second, or $50-200 a gig, with 3 days to 4 weeks delivery ([gig 1](https://www.fiverr.com/abrar3d/make-cool-roblox-animation), [gig 2](https://fiverr.com/andreadzn/create-roblox-animations-for-you), [gig 3](https://www.fiverr.com/rubarbulut/do-a-professional-minecraft-animation-intro)). So nobody hand-animates a 1:45 Short in a day. [sourced]
- Our slow part is different from theirs. Our render is about 2.1 h (3,150 frames x 2.4 s). Our prep is 1-2 h because an AI agent builds new sets and shot JSONs for every story. **Fix the prep first.** It is the part that breaks.

## 2. Named workflows I could find

Evidence about named story channels is thin. Creators rarely post their pipeline. What exists is mostly DevForum threads.

| Who / what | Tools | What they do | Source |
|---|---|---|---|
| J-Bug (YouTube, cited on DevForum) | Moon Animator in Studio | Smooth Studio-only animation. Used as the example of a "good" Moon Animator workflow. | [DevForum](https://devforum.roblox.com/t/how-to-use-blender-for-animation/2658373) [sourced, snippet] |
| ZebraRBLX (YouTube) | Blender | Recommended on DevForum for Roblox-in-Blender tutorials. | same thread [sourced, snippet] |
| Santa_Root tutorial | "Blender rig exporter/animation importer" plugin + add-on | Export the Roblox rig from Studio into Blender, animate, send back. Breaks across Blender versions; check the first post for current files. | [DevForum thread](https://devforum.roblox.com/t/blender-rig-exporteranimation-importer/34729) [sourced] |
| R6 IK+FK Blender Rig (v2.2x) | Blender 4.3+ rig, uses Cautioned's Blender-Animations-Plugin | Export character OBJ from Studio with "Split by group", snap onto the rig. Has a Live Sync server to Studio. | [DevForum](https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v222/3586405) [sourced] |
| RBX Toolbox (free Blender add-on) | Blender | Imports a Roblox avatar and accessories straight into Blender. Rig templates come from Roblox's avatar repo. | [DevForum](https://devforum.roblox.com/t/rbx-toolbox-free-blender-addon/2170259) [sourced, snippet] |
| "Importing Roblox Rigs to Blender – Easy Mode" | Studio OBJ export | Manual route when add-ons break: export OBJ, parent parts to bones. | [DevForum](https://devforum.roblox.com/t/importing-roblox-rigs-to-blender-easy-mode/3121523) [sourced, title only] |
| Maps into Blender | Studio OBJ export, or build in Blender | Big maps export badly. Forum advice: export objects one by one, or build the set in Blender. | [DevForum](https://devforum.roblox.com/t/how-do-i-import-my-map-into-blender/1767638) [sourced] |
| Brookhaven story channels | Game + friends as actors + OBS + CapCut | Write lines, grab props from the in-game inventory, film several angles, edit. Real time, no render. | [guide](https://makeahitsong.com/blog/roblox-brookhaven-imovies-and-film) [sourced, low quality] |
| Fiverr Blender sellers | Blender Cycles, Studio | Hand-made Roblox clips, days to weeks per clip. | [Fiverr](https://www.fiverr.com/bayu_arfan) [sourced] |

Render times found:
- A first Blender Roblox animation took about 2 hours just to render ([DevForum](https://devforum.roblox.com/t/feedback-of-my-first-roblox-animation-in-blender/2657856)). [sourced, snippet]
- Roblox GFX artists say Eevee above 256 samples is overkill (a low-quality blog). Story animators use far fewer. [weak source]
- I found **no reliable minutes-per-Short figure** for any named story channel. Anyone who claims one is guessing.

What this means for us: these importers are for bringing **real Roblox avatars and maps** into Blender. We use original characters on our own rig, so we do not need them. They are also a licensing risk (section 5).

## 3. Speed tricks, with what each would save us

Base: 1:45 at 30 fps = 3,150 frames. At 2.4 s per frame that is about 2 h 6 min on the RX 6600 XT.
Our current Eevee settings (from `render/blender/eevee_shot.py`): 64 samples, screen-space raytracing on, fast GI on, AO on, soft shadows, 4096 shadow cascade, overscan on, motion blur optional, 30 fps.

| Trick | How | Est. render time | Notes |
|---|---|---|---|
| 24 fps instead of 30 | Set `fps` to 24 in shot JSONs and `edit.py` | 2,520 frames, about -25 min | [guess, simple math] Roblox clips look fine at 24. |
| 16 samples instead of 64 | `-- --samples 16` | Likely 1.5-2.5x faster | [guess, test it] TAA samples drive cost ([manual](https://docs.blender.org/manual/en/4.5/render/eevee/render_settings/sampling.html)). Noise mainly shows in soft shadows and DOF. |
| Raytracing off, keep AO | `use_raytracing=False` for most shots | Unknown, maybe 10-30% | [guess] Users report raytracing and new shadows are the big Eevee Next costs ([devtalk](https://devtalk.blender.org/t/blender-4-2-eevee-next-feedback/31813?page=19), [issue](https://projects.blender.org/blender/blender/issues/120829)). Keep it for hero shots. |
| Lower shadow resolution, no soft-shadow jitter | Shadow resolution limit on lights, smaller cascades | Small to medium | [sourced] Manual: a higher limit "speeds up rendering of heavy scenes"; jitter "has a high performance cost" ([light settings](https://docs.blender.org/manual/en/dev/render/eevee/light_settings.html)). |
| Render at 2/3 res, upscale | `--res 0.667` then ffmpeg lanczos, or Real-ESRGAN anime model | About 40-60% of full-res time | [measured in three.js, guess for Eevee]. The ncnn-vulkan build of Real-ESRGAN runs on AMD GPUs ([Real-ESRGAN ncnn](https://mintlify.com/xinntao/Real-ESRGAN/guides/ncnn-executable)). Licence BSD-3 / MIT, check the repo. |
| Animate "on twos" | Render every 2nd frame on held/dialogue shots, duplicate in ffmpeg | Halves those shots | [sourced method, guess on look] Stepped modifier or "render with a step of two" ([BlenderArtists](https://blenderartists.org/t/i-want-to-truly-animate-on-2s-anyone-know-how/1287638), [Stop Motion Style add-on](https://extensions.blender.org/add-ons/stop-motion-style-animator/)). Fits the posed Roblox look. Keep action shots on ones. |
| One frame + camera move for static shots | Render 1 still, add slow push-in with ffmpeg `zoompan` | 1 frame instead of 50-100 | [guess] Many story shots are a held pose plus a face. A still with a push-in and a face pop reads the same on a phone. Use for 20-30% of shots. |
| Multiple Blender instances on one GPU | We already do 2 workers | - | [sourced] Eevee gains from several instances on one card ([BlenderNation](https://www.blendernation.com/2020/01/20/using-multiple-gpu-to-render-an-eevee-animation-in-blender/), [BlenderArtists](https://blenderartists.org/t/eevee-renders-faster-with-multiple-sessions-open-on-the-same-pc-cant-it-be-a-feature/1380613)). Keep 2 on 8 GB. |
| Shader cache warm-up | Render shots that share a set in one batch | Saves first-frame compile per process | [sourced] Eevee compiles shaders first; a one-time cost once cached ([devtalk](https://devtalk.blender.org/t/blender-4-2-eevee-next-feedback/31813?page=20)). |

Combined target [guess]: 24 fps + 16 samples + raytracing off on most shots + 2/3 res + on-twos for dialogue + stills for 20% of shots. That should land around **20-40 min of unattended render per Short**, down from about 2 h. Test on one shot before trusting it.

Prep tricks (where most of our hands-on time goes):
- **Pose library in Blender's Asset Browser.** Save poses as assets, apply by double-click or drag to blend, mirror left/right ([manual](https://docs.blender.org/manual/en/4.4/animation/armatures/posing/editing/pose_library.html)). [sourced] A script can apply the same assets by name, so a shotlist can say `pose: point_angry`.
- **Linked sets with library overrides.** Keep each set in its own .blend and link it into shots. Changes to the set file flow into every shot ([manual](https://docs.blender.org/manual/en/4.5/files/linked_libraries/library_overrides.html)). [sourced]
- **Clip library from royalty-free mocap.** Mixamo clips are royalty-free for commercial use; only redistributing raw files is banned ([Adobe FAQ](https://helpx.adobe.com/ca/creative-cloud/faq/mixamo-faq.html)). CMU mocap is free for any use (see earlier report). Retarget once to our R6 rig, save as Actions: walk, run, idle-talk, point, shrug, cry, laugh, sit, wave, jump.
- **AI video-to-mocap** for one-off moves you act out on a phone. Rokoko Vision is free to start, about 30 s/month free processing; commercial terms unclear ([Rokoko](https://rokoko.com/products/video), [pricing](https://rokoko.com/pricing/)). Move One free/Personal is reported non-commercial ([Move pricing](https://docs.move.ai/knowledge/move-one-pricing)). Roblox's own video capture is R15-only, under 15 s, inside Studio ([Roblox docs](https://create.roblox.com/docs/animation/capture)). [sourced] Honest view: low value for us. Posed shots do not need mocap.
- **Lip sync from the voiceover.** Rhubarb gives mouth-shape timings; add-ons map them to a pose library or 2D image planes ([scaredyfish add-on](https://github.com/scaredyfish/blender-rhubarb-lipsync), [Rhubarb NG](https://github.com/Premik/blender_rhubarb_lipsync_ng)). [sourced] For us: parse Rhubarb JSON in our own compiler and swap face textures. No add-on needed.

## 4. Licensing and safety

| Item | Monetized YouTube OK? | Source |
|---|---|---|
| Blender, Eevee output | Yes. Output is yours. | Blender is GPL; renders are not covered [common knowledge, not re-checked] |
| Mixamo animations | Yes, royalty-free. Do not share raw files. | [Adobe FAQ](https://helpx.adobe.com/ca/creative-cloud/faq/mixamo-faq.html) |
| CMU mocap | Yes | earlier report |
| Bandai Namco motion set | **No** (CC BY-NC) | earlier report |
| Cascadeur Free | **No** commercial use. Indie plan needs under $100k/yr revenue. | [Cascadeur plans](https://cascadeur.com/plans) |
| Move One free / Personal | Reported **non-commercial** | [aggregator summary via search](https://docs.move.ai/knowledge/move-one-pricing) |
| Rokoko Vision free | Unclear. Read their terms before use. | [Rokoko pricing](https://rokoko.com/pricing/) |
| Poly Haven HDRIs and textures | Yes (CC0) | earlier report |
| Rhubarb Lip Sync | Yes (MIT) [not re-checked] | [repo](https://github.com/DanielSWolf/rhubarb-lip-sync) |
| Roblox importers (RBX Toolbox etc.) | Tool is fine. **What you import is not.** Other people's avatars, UGC items and maps belong to them or Roblox. | [Roblox ToU via DevForum](https://devforum.roblox.com/t/roblox-terms-of-use-update/1623290) [sourced, secondhand] |
| Roblox name and logo | Do not put the Roblox logo in thumbnails. Commercial use of the name/logo/avatars is under the Name and Logo guidelines; commercial uses may need approval. Using "Roblox" in a YouTube title is common but I found no clear rule. [partly guess] | [Roblox help](https://en.help.roblox.com/hc/articles/115001708126), [request approval](https://about.roblox.com/request-approval) |
| Toolbox models | Avoid. Can hide backdoor scripts; also not our IP. | earlier report |

YouTube rules:
- **Inauthentic content** (renamed from "repetitious" in July 2025): mass-produced, template-based videos with only small differences are not monetizable. It applies "regardless of how the content was made" ([YouTube help](https://support.google.com/youtube/answer/1311392), [TechCrunch 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows), [TechCrunch 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)). [sourced]
  - Reusing **our own sets, rigs and camera spots is fine**. Every TV cartoon does it.
  - What gets flagged is the **same story, same narration, same structure** with names swapped. Each Short needs a new plot, new jokes and a new twist. Do not reuse whole shots across episodes, only parts.
- **AI disclosure label**: not needed for clearly animated, unrealistic content ([YouTube help](https://support.google.com/youtube/answer/14328491)). [sourced]

## 5. Do this next (ranked for us)

| # | Action | Setup | Time saved per Short |
|---|---|---|---|
| 1 | **Fixed set kit with camera and actor marks.** Make 6-8 permanent sets (bedroom, classroom, kitchen, street, park, shop, gym, cafeteria). In each, save named cameras (`wide_player`, `two_shot_L`, `two_shot_R`, `cu_A`, `cu_B`, `ots_A`, `ots_B`) and named floor marks. Freeze them. The agent never builds a set again. | 1-2 days | **60-90 min of prep**, and far fewer broken shots [guess] |
| 2 | **Shotlist compiler instead of hand-made shot JSONs.** The agent writes one short YAML per Short: `set, camera, actors at marks, pose, face, line, hold/move`. A plain Python script turns it into shot JSONs. Poses and clips come from a pose library and clip library by name. Rhubarb timings fill mouth swaps. | 1-2 days (after #1) | 30-60 min more of prep. Prep becomes 10-20 min of script writing [guess] |
| 3 | **"Daily" render preset.** 24 fps, 16 samples, raytracing off except hero shots, motion blur off, smaller shadow maps, 2/3 res + upscale. Keep the current preset as "hero". A/B one shot first. | 2-3 hours incl. test | About **60-90 min of render** (unattended) [guess] |
| 4 | **Pose, don't animate. Render less.** Dialogue shots: held pose, on twos, small body sway. Static reaction shots: render 1 frame and add a push-in in ffmpeg. Full motion only for 3-5 action beats per Short. | Half a day (edit.py + compiler flags) | Another 30-50% off the remaining render [guess] |
| 5 | **Batch days.** Write 3-5 scripts in one sitting, compile them, queue all renders overnight on the PC. Check stills in the morning. One daily upload, but production in weekly batches. | 1 hour | Removes waiting; hands-on time per Short drops to about 30-45 min total [guess] |

Expected result [guess]: hands-on time from about 2.5 h to about 30-45 min per Short. Render from about 2 h to about 20-40 min, run unattended.

## 6. Stop doing

- **Stop building new sets per story.** It is the slowest and most fragile step.
- **Stop authoring motion per frame in Three.js for simple shots.** Long term, pose and clip directly in Blender and drop the Three.js bake for posed shots. Keep it only where it already works for action or powers.
- **Stop rendering every shot at hero quality.** 64 samples, raytracing and 30 fps on a 2-second reaction cut is wasted.
- **Stop chasing real-Roblox importers and Toolbox assets.** We do not need them, and they carry IP and malware risk.
- **Do not buy mocap tools yet.** Posed story shots do not need them. Mixamo + CMU cover the few moves we need.
- **Do not reuse whole scenes between episodes.** Reuse parts, never the story.

## 7. Open questions to test

- Real Eevee speed of 16 vs 64 samples and raytracing on vs off on the RX 6600 XT. One 48-frame shot each. About 20 min of testing.
- Does on-twos look good or "laggy" on phones? Show the owner a 10 s A/B.
- Lanczos vs Real-ESRGAN (ncnn-vulkan, AMD) upscale quality at 720 to 1080.
- Pages I could not open (devforum, patreon, studio.blender.org) may hold better numbers. Allow them in network settings if we need more.
