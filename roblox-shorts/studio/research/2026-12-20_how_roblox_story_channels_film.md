# How Roblox story channels film their Shorts, and how we should

Date: 2026-12-20. Research only. No game code was changed.
Evidence: web search, our rival frame sheets (Xenost, Custki, Bloxy, TeamDeam), the laSenu transcript, and a Blender install test on our cloud machine.
Limits: devforum.roblox.com and create.roblox.com are blocked from the cloud machine. I could only read their search snippets, not the full pages. YouTube was not used.

## 1. The short answer

Top channels do not build a new town for each video. They reuse a few small sets, such as a bedroom, a classroom, a street corner or a kitchen table. They put the camera close, show 1 to 3 posed characters with swapped faces and a prop, and cut on almost every line.
Our mistake was filming wide shots of one big code-built town. The fix is a small library of reusable "sound stage" sets, plus one standard camera and lighting kit.

## 2. What the rival frames show

- **Xenost, TeamDeam and Bloxy** look like Roblox Studio or Player renders: Roblox materials, Roblox shadows and Toolbox-style buildings. The same rooms come back across videos: a bedroom, a living room, a kitchen table, a classroom, a cafeteria and a suburban street.
- The camera is at chest-to-head height. One to three characters fill the frame, and extras stand in the background.
- Faces are custom expression decals: angry, crying, sweating, heart-eyes. Props carry the jokes: hand-held signs, phones, food trays.
- Most shots look posed, not fully animated. This matches laSenu: "The pros barely animate. They pose characters and swap faces."
- **Custki** looks different. It has soft shadows, strong depth of field and rounded, beveled parts. This is probably a Blender render, but I have not confirmed it.
- laSenu's own finding was that shots felt lifeless when only one person was in frame (66% of shots). A "player camera" (wide, above head height, place and people visible) raised shots with 2+ people from 0% to 44%.
- laSenu's later test was 74 s long, with 4 locations and 46 shots, made in 76 minutes with Claude driving Studio. That is about one shot every 1.6 s.

## 3. Tools: how each works and what it costs

| Tool | What it does | Cost |
|---|---|---|
| Moon Animator 2 | A Studio plugin with a keyframe timeline for rigs, props and the camera. It is the most common tool for Roblox story animation. | Paid. Sources disagree: $19.99 or $29.99, about 1,700 Robux. Check the official listing (asset 4725618216, publisher @xsixx). Avoid "free" copies. |
| Studio Animation Editor | The built-in keyframe editor. It has a face-capture beta (webcam) and body capture from video (R15, under 15 s clips). | Free. |
| Recording | The Roblox Player has a built-in "Captures" recorder. Creators mostly use OBS. One guide sets Studio Editor Quality to 21 and records with OBS (MKV, then remux to MP4). | Free. |
| Camera | Creators script the camera themselves (Camera CFrame tweens), keyframe it in Moon Animator, or animate it in Blender. | Free, or included with Moon Animator. |
| Blender + Roblox rigs | Community add-ons: "Blender rig exporter/animation importer" and an "R6 IK+FK Blender Rig" (works with Blender 3.6 to 5). Creators render "GFX" in Cycles or EEVEE. | Free. It takes a lot of skill and time. |
| Sets | Free Toolbox kits, kitbashed. Warning: Toolbox models can contain hidden backdoor scripts (a café kit was a known example). Roblox says its moderation does not catch them all. | Free. Every script must be stripped. |
| Look | Lighting.Technology = Future, plus Atmosphere, ColorCorrection, Bloom and DepthOfField (all official Roblox features). | Free. |
| Editing | CapCut or Premiere. CapCut Pro is about $19.99/mo in the US (prices vary by country). Premiere is about $22.99/mo on an annual plan. We already use ffmpeg, which is free. | See left. |

## 4. Typical workflow for one Short (from sources plus the frames)

1. Write the script, about 10 to 15 sentences. Plan one shot per line.
2. Pick a set from the library. Add props and extras.
3. Pose the characters. Swap face decals each line. Add simple moves (walk, point, jump), not full animation.
4. Set the camera. Most shots are close or medium. A few wide "player cam" shots set the place.
5. Record each shot as a short clip.
6. Edit: add AI or human voiceover, word-by-word captions, music, sound effects and zoom punch-ins.

Time per Short: I found no reliable figure for human creators, so this is uncertain. laSenu's AI-driven pipeline took 76 minutes for 74 s.

## 5. Which parts we can automate

Tested today on the cloud machine:
- `pip install bpy` works (bpy 5.3.1, 428 MB, Python 3.13).
- Cycles on the CPU renders headless. A test frame at 540x960 rendered in 1.8 s.
- EEVEE fails because the machine has no GPU and no libEGL.
- The machine has 4 CPU cores and 15 GB RAM.
- Render time for full scenes is not measured. My estimate is several hours of CPU per 70 s Short (about 2,100 frames).

On the owner's PC:
- The official Studio MCP lets a Claude on that PC build sets, place rigs, set faces and lighting, and run camera scripts. Roblox warns that it should only be connected to trusted clients.
- ffmpeg can record the Studio or Player window (gdigrab). SendKeys can start Play mode.
- Editing (voice, captions, music) already runs through ffmpeg.

| Option | Quality | Effort | Cost | Roblox-native to kids |
|---|---|---|---|---|
| **A. Reusable mini-sets in Roblox, recorded on PC** | Good. It matches Xenost, TeamDeam and Bloxy. | Medium once, then low. The sets are built once and reused. | ~$0 (Moon Animator optional) | Highest. It is real Roblox. |
| **B. Full Blender pipeline in the cloud** | Can look premium (Custki-style). | High. We would have to rebuild avatars, hair, faces and sets as Roblox-style assets. Rendering is slow on CPU. | $0 in money, many hours of compute | Medium. It looks "rendered", not "in the game". |
| **C. Hybrid: A, plus Higgsfield or Blender for 1 to 3 hero shots** | Best ceiling | A plus a little | A few Higgsfield credits per video | High, as long as the hero shots stay rare. |

## 6. Recommendation

**Use Option A as a reusable sound-stage library.** Add Higgsfield only for 1 or 2 hero moments per episode (Option C), after A is proven. Do not use Blender for now.

**The library: 6 sets, built once in one Studio place, each in its own folder, never rebuilt.**
1. Hero city: fair and plaza corner (stalls, banners, crowd extras)
2. Bedroom (bed, desk, poster wall, window)
3. School gym (bleachers, hoops, mats)
4. Suburban street corner (2 house fronts, sidewalk, lamp post, mailbox)
5. Stadium edge (railing, seats, a field glimpse, crowd)
6. Spare interior, kitchen or living room, for home scenes

Each set only needs to look right from 2 or 3 camera angles. They are film sets, not playable maps.

**Camera kit (3 presets, the same in every video):**
- *Player cam:* wide, above head height, place and people in frame. Use it to open each location.
- *Two-shot:* chest height, two characters filling the frame.
- *Reaction close-up:* head and shoulders. Show the face decal and the prop.

Add slow dolly or push-ins. One continuous move per beat is better than many cuts. Aim for two or more people in at least 40% of shots.

**Lighting kit (one preset per set):**
- Lighting.Technology = Future, Studio Editor Quality 21.
- Atmosphere on.
- Mild ColorCorrection. A community starting point is about +0.1 contrast and +0.1 saturation. Test it.
- Low Bloom.
- DepthOfField only on close-ups. Strong blur looks bad.
- A daytime ClockTime for each outdoor set.

**Safety (the owner asked to avoid getting hacked):**
- Any Toolbox kit gets all of its Scripts, LocalScripts and ModuleScripts deleted before use. laSenu stripped 50 scripts from one café.
- Never enable HTTP requests in a set place.
- Use a separate "film" place, not our live game.
- Only the official Studio MCP and official plugins.

**First 3 steps:**
1. Make a new Studio place called "Blokko Sound Stage". Write the camera and lighting kits as one module.
2. Build sets 2 (bedroom) and 4 (street corner) using Claude via the Studio MCP on the PC. Use stripped Toolbox kits plus code.
3. Make 10 to 12 expression face decals and 5 props (sign, phone, cape, trophy, food). Make a shot-runner script that poses rigs, swaps faces and moves the camera per shot.

**1-day look test:**
Film one 15 s scene (about 8 shots, 2 sets, 3 characters plus 2 extras). Record it on the PC with ffmpeg at 1080x1920 and add a quick voiceover. Then put 6 of our frames next to `sheet_xenost.jpg` and `sheet_teamdeam.jpg`.
- **Pass:** the owner can't tell which frames are ours.
- **Fail:** fix the lighting and props first. Only consider Blender after a second failure.

## Sources

- laSenu transcript, `/home/user/lasenu/transcript.txt` (local)
- Rival frame sheets, `/home/user/rivals_study/sheet_*.jpg` (local, do not commit)
- https://devforum.roblox.com/t/how-to-make-roblox-animations-for-trailersyoutube/2572053
- https://allthings.how/how-to-get-moon-animator-2-free-in-roblox-studio-local-plugin-install/
- https://thetoolstrunk.com/how-much-is-moon-animator/
- https://create.roblox.com/docs/animation/capture
- https://devforum.roblox.com/t/live-animation-creator-beta/1908284
- https://en.help.roblox.com/hc/en-us/articles/203314190
- https://devforum.roblox.com/t/tips-for-capturing-high-quality-screenshots-and-videos-in-studio/2723897
- https://devforum.roblox.com/t/blender-rig-exporteranimation-importer/34729
- https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v221/3586405
- https://devforum.roblox.com/t/create-roblox-gfx-tutorial-blender-2881828329/890782
- https://create.roblox.com/docs/tutorials/3D-art/enhancing-outdoor-environments-with-future-lighting
- https://create.roblox.com/docs/environment/post-processing-effects
- https://create.roblox.com/docs/scripting/security/third-party-vulnerabilities
- https://devforum.roblox.com/t/malicious-scripts-inside-cafe-models/3887121
- https://create.roblox.com/docs/studio/mcp
- https://www.capcut.com/help/how-much-does-capcut-pro-cost
- https://costbench.com/compare/adobe-premiere-pro-vs-capcut/
