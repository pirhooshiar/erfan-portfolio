# Blokko render (house style)

Roblox-style 3D shots rendered fully on a Linux box: no Roblox, no paid AI.
The method is the one the "Roblox animations with Claude" tutorials use:
**Blender (bpy) builds the assets, Three.js animates and films them, ffmpeg encodes and edits them.**

```
blender/r6.py            tiny bpy toolkit: bevelled blocks, cylinders, sculpted (voxel-remeshed) hair, hair locks (tapered strands), stars, pennants, glTF export
blender/build_assets.py  R6 characters (leads, side cast, 7 crowd bodies; spiky lock hair), props (foam finger, gondola, sign, truck,
                         movie_screen, crosswalk, hand props: news_cam, bingo_card, fluff), fair_corner set
web/scene.js             loads a shot: looks, sky, crowd, props, actors, camera (orbit framing, handheld, shake), post FX, renderAt(t)
web/wardrobe.js          who wears what: skin, hair, clothing style + colours, face options; crowd randomiser (muted pastels)
web/clothes.js           Roblox-template clothing painted in code (box-projected 6-face atlas): seams, pockets, drawstrings, lapels, belts, laces
web/faces.js             face decals painted in code: 20 expressions, auto blink, brow lift, lip-flap visemes
web/poses.js             named R6 pose library (eased cross-fades, looping osc layers)
web/fx.js                gold sparkles, hero halo, boo puffs, one-shot bursts, gray-drain / gold-glow shader patch, glove counter (7-segment digits)
shots/*.json             one file per shot (format below); shots/part1/ = Part 1 lines 1-3 + edit_piece.json;
                         shots/part1_full/ = all 38 shots of Part 1, cut by shots/edit_part1_full.json
render.js                static server + headless Chromium + ffmpeg -> MP4 (+ optional stills); fails fast if the scene errors
parallel.js              N render.js workers over many shots (frame-chunk pool, then lossless concat per shot, mid-frame JPG stills)
edit.py                  edit layer: trims, cuts, whip pans, one-word captions, tightened narration, synthesised SFX, music bed
```

## Setup (once)
```
pip install bpy            # Python 3.13; or use a Blender binary: blender -b -P blender/build_assets.py
npm install                # three + postprocessing (playwright is already on the machine)
python blender/build_assets.py            # all assets (~45 s); or: ... -- kai max   (only some)
```

## Render
```
node render.js shots/part1/p1_s1_kai_hang.json --out out/s1.mp4 [--blur 2] [--stills 0,20] [--frames 20-20]
python3 edit.py shots/part1/edit_piece.json --shots out/part1 --voice narration.mp3 --words words.json \
    --music ../assets/music/private/numbers.mp3 --out out/part1_piece.mp4
```
- `--blur N` renders N sub-frames per frame over a 180-degree shutter and averages them (motion blur, N x cost).
- `--frames A-B` renders a range (one frame is the quickest look check).
- Many shots: `node parallel.js --workers 4 --chunk 400 --stills mid --out out/part1 shots/part1_full/*.json`.
  Scene start-up costs ~60 s per job, so use a big `--chunk` (one job per shot) unless a single shot is very long.
- Speed: DOF runs at half resolution, MSAA is off by default (`"msaa": 4` in a shot turns it on), `"bokeh": 0` skips the DOF pass.
- Set `RENDER_NODE_MODULES=/path/to/node_modules` if node_modules lives elsewhere.
- WebGL runs on SwiftShader (CPU). Measured on 4 vCPU at 1080x1920 with a crowd of ~20: ~3.5-4.5 s per frame,
  two shots in parallel give ~1.6x throughput.
- Narration: ElevenLabs Adam (eleven_multilingual_v2, stability 0.65, similarity 0.75, speed 1.0), then
  `silenceremove=start_periods=1:stop_periods=-1:stop_duration=0.12:stop_threshold=-40dB,asetrate=44100*1.259921,aresample=44100,atempo=1.031810`
  (+4 semitones, slightly faster); word times from Scribe on the processed audio (`words.json`). The edit tightens line gaps with `voice.segments` and re-times the captions to match.

## Shot format
```jsonc
{
  "name": "p1_s1_kai_hang", "duration": 1.4, "fps": 30, "size": [1080, 1920],
  "set": "fair_corner",                 // assets/<set>.glb (merged per material at load for speed)
  "setStrip": "^(LightPole4)",          // optional regex: set parts left out (daytime looks; city looks have their own)
  "light": "sunny_day",                 // look preset in web/scene.js LOOKS (sunny_day | golden_hour); camera-riding face fill included
  "props": [{ "id": "cart", "asset": "gondola", "pos": [x,y,z], "rot": [x,y,z], "tilt": [30,0,0],   // tilt: the prop only, not its children
              "size": 1.55,                                                                     // scales the prop mesh only (children keep scale)
              "swing": { "axis": "z", "amp": 5, "hz": 0.55, "decay": 0 }, "keys": [{ "t": 0, "pos": [...], "rot": [...] }] }],
  "actors": [{
    "id": "kai", "asset": "kai", "pos": [x, y, z], "rotY": 10, "scale": 1,
    "parent": "cart",                   // optional: ride a prop (pos is then local to it)
    "move":  [{ "t": 0, "pos": [...], "rotY": 0 }, { "t": 1, "pos": [...], "ease": "outCubic" }],
    "float": 0.2,                       // hover bob amplitude
    "wear":  { "top": { "color": "#ff9f43" } },          // deep-merged over web/wardrobe.js
    "props": [{ "asset": "foam_finger", "on": "LeftArm" }],
    "poses": [{ "t": 0, "pose": "hang" }, { "t": 2, "pose": "cheer", "blend": 0.35 }],   // eased cross-fade before each key
    "look":  [{ "t": 0, "yaw": -6, "pitch": -16, "roll": 0 }],                            // head, eased; +pitch looks down
    "faces": [{ "t": 0, "face": "scared", "lift": 0.5 }],    // expression swap at the key; lift = brow raise (eased)
    "talk":  [[0.4, 1.6]],              // mouth flaps (visemes) inside these ranges
    "blink": true, "idle": 1.0,         // auto blink; breathing + sway amount
    "gray":  [{ "t": 0, "v": 0 }, { "t": 1.6, "v": 1 }],     // boo drain to gray (0..1, eased)
    "glow":  0.3, "halo": 1, "sparkle": [{ "t": 0, "v": 0 }, { "t": 1, "v": 1 }],   // cheer power: gold rim glow, aura, sparkles
    "puffs": 0.2, "puffColor": "#8d8f96", // boo puffs over the head, starting at t (colour optional)
    "counter": { "from": 4812, "to": 4830, "t0": 0, "t1": 1, "ease": "inCubic" }   // Max's glove screen (digits only)
  }],
  "crowd": [{ "seed": 3, "n": 14, "area": [x0, z0, x1, z1], "face": [x, z], "spacing": 2.3,
              "poses": ["cheer", "clap"], "faces": ["cheering", "happy"], "pitch": -6, "talk": true, "puffs": 0 }],
  "bursts": [{ "t": 0.3, "pos": [x,y,z], "color": "#ff9ad5", "n": 40, "size": 0.6, "spread": 4, "life": 1.2 }],  // one-shot puff burst
  "camera": {
    "keys": [{ "t": 0, "pos": [...], "target": [...], "fov": 34 },                         // literal, or framed on an actor:
             { "t": 1, "look": "kai.Head", "off": [0, 0.4, 0], "orbit": [yaw, pitch, dist], "fov": 30, "ease": "outCubic" },
             { "t": 2, "pos": [...], "target": [...], "fov": 30, "cut": true }],           // cut: jump, no interpolation
    "handheld": 1.0,                    // slow drift amount (0 = locked off)
    "shake": [{ "t": 0.0, "amp": 0.18, "dur": 0.6 }],                                       // impact jolts
    "focus": "kai.Head", "focusKeys": [{ "t": 1, "focus": "max.GloveScreen" }], "bokeh": 5, "focusRange": 1.6   // bokeh 0 = no DOF pass
    // keys also take "roll": degrees (dutch angle)
  }
}
```
Coordinates: Three.js, Y up, studs. Actors face +Z (towards a camera at +Z). `look`/`focus` refs are `actor.Part`
(Head, Torso, LeftArm..., or any named node like `max.GloveScreen`).

Expressions: neutral happy awe shocked scared angry smug sad crying determined whisper cheering shouting confused
relieved gritted wink boo tired smile_small grin.
Poses: stand finger_up point_up point point_side point_down wave cheer cheer_one clap shout boo run jump hang hang_two
climb fall cross_arms hands_hips look_up recoil cower whisper sad shrug float float_cross check_glove dive
walk walk_finger sit sit_wave offer pat reach_down kneel_reach carry shrug_sad.

## Edit format (`edit.py`)
```jsonc
{ "fps": 30, "size": [1080, 1920],
  "voice": { "segments": [[0, 3.63], [3.91, 7.13]] },        // narration source ranges kept (tightens pauses)
  "shots": [{ "file": "p1_s1_kai_hang.mp4", "dur": 1.15, "in": "cut" }, { "file": "...", "dur": 1.22, "in": "whip" }],
  "tail": 0.2,                                                   // hold on the last shot (shots need >= 0.15 s handle)
  "sfx": [{ "kind": "whoosh", "t": 3.63 }, { "kind": "click", "t": 6.15 }, { "kind": "murmur", "t0": 0, "t1": 11, "vol": 0.16 }],
  "music": { "volume": 0.22, "start": 0 },                      // file passed with --music (git-ignored, never committed)
  "captions": { "y": 0.6, "size": 104 },                       // one bold word at a time, white + black outline, Inter Black (OFL)
  "card": { "t0": 89.7, "t1": 93, "y": 0.3,                      // end card (code-drawn text), fades in at t0, centred at y*H
            "lines": [{ "text": "SECRET CODE", "size": 64, "color": "#ffffff" }, { "text": "GOGLOOM", "size": 120, "color": "#ffcd40" }] } }
```
SFX kinds (synthesised in numpy, no sample files): whoosh, click, chime, thud, murmur, boo, puff, ting, creak, screech.
Shorts safe area: keep captions and cards out of the bottom 300-670 px band and away from the right edge (y 0.6 is safe).

## House-style rules (baked in)
- R6 bodies: separate bevelled blocks (Torso, Head, 2 arms, 2 legs), big block arms, block hands, no fingers, no studs.
- Natural skin tones only (peach, tan, brown). Never yellow. Gold glow is a rim light, it never tints skin.
- Clothing detail is painted, Roblox-template style; hair is sculpted smooth with painted strands and a sheen band.
- Faces are simple drawn decals; expression comes from face swaps, blinks, brows, lip flap, head turns and poses.
- No words anywhere in frame (signs, screens and props stay plain; the glove counter shows digits only). Captions come in the edit.
- Sunny Roblox daylight: blue sky with clouds and a sun disk, warm haze, warm key + rim + camera fill, soft shadows, ACES, DOF.
- Original characters and sets only.

## City kit (`cities/*.json` → `blender/build_city.py` → `web/city.js`)

A city is data. `cities/<name>.json` holds the theme, seed, layout (avenue width, sidewalks, cross street, alley,
subway, optional car-free `plaza`), grid (window cell / floor height), palette, building mix (cells, floors, facades,
probabilities for blade signs, fire escapes, AC units, balconies, rooftop tanks/huts/antennas), signage icons (code-drawn,
no text), furniture (lamp spacing, tree/hydrant/bench cycle, traffic lights, bus shelter, vending, kiosk, scooters,
power lines, manholes with steam, parked cars), skyline, look (sky colours, fog, weather, wet reflection, window glow,
rims, birds, point lights), crowd palette/bodies and traffic (cars, bus, tram).

    bpyenv/bin/python blender/build_city.py cities/fairground_city.json          # set + car/bus/tram/umbrella
    bpyenv/bin/python blender/build_city.py cities/fairground_city.json -- set   # just the set (~7 s)

This writes `assets/<name>.glb` (~4.5 MB, merged per material at load) and `assets/<name>.layout.json` (lamps, neon,
signals, steam, sign panels, lanes, walk lanes, plaza, traffic range + the config's look/crowd/traffic). A new city = copy
a config, change palette/mix/look/seed, build, and add a `LOOKS` entry in `web/scene.js` with `city: '<name>'`
(about an hour including look tuning).

Configs: `greywick.json` (rainy neon night avenue, Greywick series, on hold) and `fairground_city.json` (Part 1: a
car-free square at dusk, shopfronts all round, traffic beyond the cross street). Look `fair_dusk` drops the
`fair_corner` event set into the square: `setStrip` removes the set's old daytime backdrop (houses, hills, trees),
and `city.addSet()` gives every fair bulb a halo plus a few warm point lights.

Per-shot city options (`"city": {...}`): `lightsAt` (where the nearest lamps become real point lights), `pointLights`,
`fairLights`, `traffic: {seed}` or `false`, `rain: false`, `reflect`, `fog`, `birds`, `tramOffset`.
Background life per shot: `"walkers": [{seed, n, x, z:[z0,z1], dir, speed, umbrella, palette}]` (walk cycles along a
lane, wrapping) and `"crowd"` areas (`palette: "fair" | "rain"`).

## Motion system (`web/motion.js`) and QA (`qa_motion.js`)

Every actor is baked at 120 Hz at load (deterministic, so chunks render identically on any worker):
Hermite move keys (`stop: true` = come to rest, optional `rotY` keys for turns), per-joint springs (follow-through),
anticipation on pose changes (`antic`), eased look keys (`yaw/pitch` or `at: [x,y,z]`), eye darts, forced blinks on
face swaps, idle breathing and weight shifts. Walks use planted feet: a stance shoe is pinned to its world point, the
swing shoe eases in world space (lifts off and lands at rest), hips ride on the stance shoe, the swing leg tucks.
Cameras use a Hermite spline through keys and frame actors on their smooth track (no walk-bob jitter).

    node qa_motion.js shots/fair/fair_test.json [--json report.json] [--strict] [--dump <actorId>]

flags pops (part jumps / angular spikes), teleports, sinking feet, sliding planted feet, overlaps and camera jerks
without rendering. `parallel.js` staggers its Chromium launches (4 at once can stall start-up).

New Part 1 cast (Higgsfield-concept style, `blender/build_assets.py` + `web/wardrobe.js`): Kai = headphone guy (white
spiky hair, black zip jacket with orange stripes, headphones, baggy jeans, orange sneakers, red foam finger in the right
hand: poses `walk_finger_r`, `finger_up_r`); Max = gold suit, white armour, cape, gauntlet with button + counter, and
`gloveGlow` (0..1 track) that makes the glove glow brighter; Gloom = grey coat, scarf, black hair with blue tips.

### Pets and camera targets (Part 1 v2)
- `shadow_bat` (blender/build_assets.py `shadow_bat()`): original pet, no text. Wings `WingL`/`WingR` pivot at the shoulder.
  Prop spec: `{asset:'shadow_bat', keys:[...], bob:{amp,hz}, flap:{hz, amp, rest}}`. `bob` and `flap` work on any prop.
- Camera `look`/`focus` on a limb part (e.g. `max.GloveScreen`) uses the posed offset at t=0, not the rest pose.
- Actors parented to a moving prop (Kai on the cart): the camera target lives in the parent's space and follows the
  parent through a ±0.9 s moving average. That cancels the swing but follows big moves, and it is the same in every
  render chunk (this used to cause a camera jump at chunk boundaries).
- Crowd `avoid: [[x, z, r], ...]` keeps extras off the leads; an extra with no free spot is left out instead of overlapping.

## Glitch checker (`qc_check.py`) and motion polish

Run before every render (container or PC, no Blender needed; needs node + `npm install` + playwright's Chromium):

    python3 qc_check.py shots/honey            # report: shot, frames, issue, fix  -> out/qc/honey_report.json
    python3 qc_check.py shots/honey --static   # shot-JSON rules only (no browser, instant)

`qc_probe.js` opens each shot in `web/qc.html` (the same Three.js stage the renders and the Blender bake use, tiny size)
and measures camera vs set/props (BVH ray casts, `three-mesh-bvh`), body-part boxes vs each other and vs the set, feet vs
the floor, faces vs the camera, sky share and luminance. `qc_rules.json` holds the thresholds and plain JSON rules; new
glitches become new rules (how-to at the top of `qc_check.py`, list in `studio/brain/LESSONS.md` "Glitch log").
Per-shot waivers: `"qc": {"ignore": ["face_back"], "hug": [["blokko", "mom"]], "main": "kai"}`.

Motion polish (`web/motion.js` `polishOpts`, on for every shot, `"polish": false` = the old motion, or turn single
features off with `"polish": {"turnStep": false}`): linear keys inside the shot ease in/out (keys reaching past the shot
stay linear), big actions (jump, dive, cheer, fist_up...) get the strong wind-up and overshoot, a crouch + arms-back
wind-up before the root takes off, upper-body settle overshoot on stops (lean pivots at the hips, feet stay planted),
the head leads turns and the torso follows the look, a blink through big head turns, small steps when turning on the
spot, an idle floor (nobody frozen; `"freeze": true` opts out), and hand props left floating at a hand get attached
(`snap`; or say it: prop `"hold": "kai.RightArm"`, actor prop `"on": "RightHand"`). 
Roblox-style set (also polish, on by default; `"polish": {"roblox": false, "lookAround": false, "talkGestures": false}`
turns it off): walk = bigger bouncy arm swing with the opposite leg and a level head (the gait cycle owns the legs, a
walk pose standing still no longer swings its legs); run = arm pump + more lean; idle = breathing, sway and a weight
shift that holds a few seconds; jump = crouch, stretch, a hang at the apex (a key higher than both neighbours becomes a
stop), landing squash (hips drop, legs shorten, feet stay on the floor); talk = beat gestures on each talk phrase;
idle glances (+-10 deg) for leads with no look keys; emote poses `happy_bounce`, `facepalm`, `look_around`,
`talk_hands` (plus the existing `cheer`, `shrug`, `point`). Root motion stays matched to step length (planted feet).
`shots/qc_test/polish_test.json` shows all of it. Blender gets it for free (it replays the Three.js bake).
Already-rendered episodes: add `"polish": false` to their shot files before a re-render to keep the old motion exactly.

## Continuity lock (`continuity.py`): the same place always looks the same

    python3 continuity.py shots/forget            # what would change (edit order from shots/edit_<ep>.json)
    python3 continuity.py shots/forget --write    # lock it (run after writing the shots, before qc_check + render)
    python3 qc_check.py shots/forget --media out/forget   # after the render: flash / frozen / foreign last frames

Per episode, a scene = consecutive shots at one set with one look. Inside a scene: a 1-2 shot look insert between two
segments of one look (A B A) takes that look; saturation / lightScale / fog / ground / dress are locked; every practical
lamp (position + colour) gets one intensity / dist (animate inside a shot with its `keys`); a lamp missing for one shot
between shots that have it is put back; a lamp that only shows up in isolated shots becomes `"accent": true`, which the
Eevee render light-links to actors + props only (it never relights walls / floor). Crowd and walker `seed` / `palette`
are locked per set for the whole episode. Opt-outs on a shot: `"cont": {"break": true}` (a real time jump starts a new
scene), `{"keep": true}` (keep this shot's look), `{"free": true}` (skip the shot); on a lamp: `"accent": false`.
`qc_check.py` reports the same findings (`continuity_*`), so a flicker can't reach the PC.

## Blender Eevee path (GPU, higher quality look)

    node blender/bake_shot.js shots/part1_v2/l04p_bat_promo.json            # optional: eevee_shot.py bakes by itself
    blender -b --factory-startup -P blender/eevee_shot.py -- --shot shots/part1_v2/l04p_bat_promo.json --frames 0-115
    python blender/eevee_parallel.py --blender <blender.exe> --workers 2 --out out/eevee shots/part1_v2/*.json

Three.js stays the source of motion: `bake_shot.js` exports the dressed stage (GLB) + per-frame node matrices, camera,
face images and gray/glow to `out/bake/<shot>/`; `eevee_shot.py` replays it in Eevee with a sunny look (toon sky +
clouds, soft sun shadows, screen-space GI/AO, bloom, DOF, CC0 PBR detail from `blender/fetch_textures.py`).
Setup and options: `blender/WINDOWS_SETUP.md`; texture sources: `blender/CREDITS.md`. Sprite FX are not ported yet.

### Look v2 (`--look2`, `blender/look2.py`): "is this the real Roblox game?"

Opt-in cinematic look (old renders reproduce unchanged without the flag; `--quality pro` = `--look2`, `--quality fast` = `--fast`):

- **Roblox material library**: every set / prop material is matched by name (`RULES` in `look2.py`) to a Roblox
  material: Brick, WoodPlanks, lap Siding, Wood, RoofShingles, Slate, Concrete, Snow (with sparkle), Ice, leaves
  (pine / shrub / wreath), Fabric, Carpet, Metal, Glass, Neon, SmoothPlastic, Plaster, Wallpaper. Textures are painted
  in numpy on first use (`out/rbx_tex/`, git-ignored, deterministic, no downloads, no AI images), box-projected and
  multiplied over the part colour (the palette stays), with bump + roughness. Cast: fabric weave + sheen on clothes,
  coat sheen on hair, a whisper of subsurface on skin (colour untouched). Per-shot override:
  `"look2": {"mat": {"hs_couch": "fabric"}, "dof": false, "dofK": 1.5, "key": 0.85, "pools": false, "interior": true}`.
- **Geometry**: smooth-by-angle on set + props (no faceted moons / snowballs), falling-snow cubes become soft round
  glowing flakes, moon halo, snow caps on up-facing roofs / pines / rails outside, snowy-gully mountains, lit windows
  in the far town, emissive parts cast no shadow.
- **Future lighting**: raytraced reflections + GI, warm light pools spilling out of lit windows, small coloured pools
  under string lights, a camera-following rim light on the cast (cool outside, warm inside), the character key moved
  45 deg off the lens for modelling, a thin volume haze box (never a world volume: Eevee would black out the sky
  light), twinkling stars on night skies.
- **Camera / grade**: auto depth of field on close + medium shots (focus = the shot's focus point), motion blur,
  two-stage bloom, cool-shadow / warm-highlight balance, AgX Punchy, vignette.
- Speed knobs: `--look2-off haze,rt,gi,mb,pools,dof,rim`; `--no-motion-blur`. Measured in the 4-vCPU container
  (software GL, no GPU), xj03_not_this 1080x1920, 16 samples: `--fast` ~55 s/frame, `--look2` ~155 s/frame
  (about 2.8x).
