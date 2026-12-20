# Two "Roblox animations with Claude" tutorials — what they actually do (2026-12-20)

Sources: two tutorial videos the owner uploaded (local only, not committed):
"How to Make Roblox Animations in 5 Minutes Using Claude (Free Skill)" and
"How to Make Viral 'In This Town' Roblox Animations With Claude AI".

## The key finding
Neither records Roblox. Both RENDER Roblox-style 3D animation from code, fully on the computer:
- **Blender** (driven by Claude) makes the assets: R6-style characters, houses, rooms, props.
- **Three.js** (driven by Claude) does the animation and camera (moves, zoom-ins) and renders the frames.
  Blender-only took 3–4 h render + 2 h animation per minute; Blender assets + Three.js animation took ~30 min + ~30 min.
- **Remotion** (or similar) for the animated word captions.
- Voice: ElevenLabs, sped up and pitched up with ffmpeg (the "Roblox voice" — same as our Liam ×1.2 speed, ×1.26 pitch).
- SFX and music: generated in code by Claude (we keep "Numbers").
- "Without ever opening Roblox Studio."

## The look (from frames)
- Small, dense, warm sets per beat: classroom, kitchen at night, school hallway, street corner, castle plaza.
- Close camera, one or two characters filling the frame, extras softly blurred behind (depth of field).
- Blocky R6 characters with simple faces; expression comes from faces, eye glows, poses.
- Speech shown as small sign/caption cards ("A DOG ATE MY HOMEWORK!"), one big bold word caption at a time.
- Warm cinematic light, soft shadows, strong background blur.

## How they got quality
Upload screenshots of the target style, ask for a 4-second test scene, then iterate "a couple of hours"
until it matches, then save the settings as the house style. After that it runs on autopilot.

## What this means for Blokko
- This fits our setup better than filming in Roblox: it runs fully in our cloud machine
  (bpy works here; headless Chromium + Three.js is available; ffmpeg + our pipeline already exist).
  No PC, no recording, no owner steps, 0 Higgsfield credits.
- Plan: 4-second look test (one set, two characters, a push-in, DOF) → compare with rival frames →
  iterate → save house style → Part 1.
- Keep the Roblox game (Blokko Hero HQ) for the free-pet codes; it no longer has to be the film set.
- Kid-safe + original characters only; never copy another channel's characters or sets.
