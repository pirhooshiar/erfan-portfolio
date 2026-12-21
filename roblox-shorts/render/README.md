# Blokko render (house style)

Roblox-style 3D shots rendered fully on a Linux box: no Roblox, no paid AI.
The method is the one the "Roblox animations with Claude" tutorials use:
**Blender (bpy) builds the assets, Three.js animates and films them, ffmpeg encodes them.**

```
blender/r6.py            tiny bpy toolkit: bevelled blocks, cylinders, glTF export
blender/build_assets.py  R6 characters (kai, gloom, extras), foam finger, fair_corner set -> assets/*.glb
web/scene.js             loads a shot, lights it (look presets), poses actors, camera, post FX, renderAt(t)
web/poses.js             named R6 poses (joint -> degrees)
web/faces.js             face decals painted in code (happy, awe, shocked, neutral, tired, smile_small)
shots/*.json             one file per shot (format below)
render.js                static server + headless Chromium + ffmpeg -> MP4 (+ optional stills)
```

## Setup (once)
```
pip install bpy            # Python 3.13; or use a Blender binary: blender -b -P blender/build_assets.py
npm install                # three + postprocessing (playwright is already on the machine)
python blender/build_assets.py            # all assets; or: ... -- kai gloom   (only some)
```

## Render
```
node render.js shots/test_fair_pushin.json --out out/test.mp4 --blur 2 --stills 0,60,119
```
- `--blur N` renders N sub-frames per frame over a 180-degree shutter and averages them (motion blur, N x cost).
- `--frames A-B` renders a range (good for checking one frame quickly).
- Set `RENDER_NODE_MODULES=/path/to/node_modules` if node_modules lives elsewhere.
- WebGL runs on SwiftShader (CPU). Measured on 4 vCPU: ~1.9 s per 1080x1920 frame, ~3.8 s with `--blur 2`.

## Shot format
```jsonc
{
  "name": "test_fair_pushin", "duration": 4.0, "fps": 30, "size": [1080, 1920],
  "set": "fair_corner",            // assets/<set>.glb
  "light": "golden_hour",          // look preset in web/scene.js (LOOKS)
  "actors": [{
    "id": "kai", "asset": "kai", "pos": [x, y, z], "rotY": 10,
    "props": [{ "asset": "foam_finger", "on": "LeftArm" }],
    "poses": [{ "t": 0, "pose": "finger_up" }, { "t": 2, "pose": "shrug", "blend": 0.35 }],  // eased cross-fade before each key
    "look":  [{ "t": 0, "yaw": -6, "pitch": -16 }, { "t": 2.75, "yaw": 6, "pitch": -8 }],       // head, eased between keys
    "faces": [{ "t": 0, "face": "awe" }, { "t": 2.5, "face": "shocked" }],                      // decal swap at the key
    "idle": 1.0                                                                                 // breathing + sway amount
  }],
  "camera": {
    "ease": "inOutSine",
    "keys": [{ "t": 0, "pos": [...], "target": [...], "fov": 34 }, { "t": 4, "pos": [...], "target": [...], "fov": 30 }],
    "focus": "kai.Head", "bokeh": 6.0, "focusRange": 2.6
  }
}
```
Coordinates: Three.js, Y up, studs. Actors face +Z (towards a camera at +Z).

## House-style rules (baked in)
- R6 bodies: separate bevelled blocks (Torso, Head, 2 arms, 2 legs), big block arms, block hands, no fingers, no studs.
- Natural skin tones only (peach, tan, brown). Never yellow.
- Faces are simple drawn decals; expression comes from face swaps, head turns and poses.
- No text anywhere in frame (signs, screens and props stay plain). Captions come later, in the edit.
- Warm key + warm rim + cool sky fill, soft shadows, ACES, bloom on string lights, strong DOF on the background.
- Original characters and sets only.
