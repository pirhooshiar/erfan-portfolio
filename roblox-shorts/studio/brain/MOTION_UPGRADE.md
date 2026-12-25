# MOTION UPGRADE (owner request, Dec 25)
Owner's words: "Can we do even better animation, more detail, more motion, more movement, but still keeping it looking like the game, like the great channels."
The film you built is committed at HEAD (so the old version is always available with `git show HEAD:<path>`). Upgrade it in place. No commit, no push, no GPU, no credits, no outside tools.

## Fixed
- Voice clock, shot list and shot times stay as they are (captions depend on them). You may split a shot's action into more beats, not move its start.
- Do not edit cast.py or film.py. Put new helpers in your own film/world file. Another agent is upgrading a different film at the same time on this 4-CPU, 15 GB machine: run ONE render process at a time, keep it under about 4 GB, and expect slow frames.
- All house rules still hold: blocky game look (R6-style rigs, no smooth realism), bright frames, never yellow skin, no body cut at the neck, no clipping, real 3D text only, kid-safe, captions never over eyes/mouth, camera never still, nothing held longer than 2.5 s.
- Keep per-frame cost about the same: cheap procedural motion evaluated per frame. No physics sims, no heavy particle systems, no hundreds of new objects.
- The render box only gets render/blender/*.py and the texture folder. If you use word times from the words JSON, bake them into a .py file as constants.

## What to add, in priority order
A. ACTING. No main character holds one pose for a whole shot. Each does at least one clear action per shot with anticipation, action, overshoot, settle (2 to 4 frames of anticipation, an overshoot ease). Build a small gesture library and use it everywhere: wave, point, shrug, facepalm, hands on hips, jump-cheer with squash on landing, flinch, cower, slump, nod, head shake, double take, look around, laugh shake, sneak, stumble, clap, salute, and one or two game-style emote dances for jokes.
B. TALK ACTING. When the narrator quotes a character, that character head-bobs and gestures on the word beats of that line.
C. LIFE. Blinks and eye darts (face swaps), weight shifts, visible breathing, secondary bounce on hair, capes, tails, bags and held props where the rig allows. Walks get bounce, lean and a start and stop; runs get dust puffs.
D. WORLD. Something always moves in the background: drifting clouds, tree sway, bunting or flags, walk-by extras, a bird or a car pass, blinking lights, water ripples, falling leaves. Props react: doors swing with overshoot, things wobble when hit, counters tick.
E. CAMERA. More variety: whip pans between subjects, crash zooms on punchlines, shake on impacts, low and high angles, foreground objects passing the lens for parallax.
F. GAME-STYLE FX. Emote bubbles ("!", "?", "..."), sweat drops, sparkles, speed lines, dust puffs, confetti: simple bright meshes, readable on a phone, never over a face or a caption.
G. DETAIL. Five to ten more small props per set (grass tufts, flowers, bins, posters, lamps, benches, shelf clutter), never busy behind a face.

## Checking (stills are not enough for motion)
1. Motion strips: for at least 12 representative shots, render 8 frames spread over about 1 second at scale .25 and tile them in order. Look at them for pops, clipping (arms through bodies, props through heads), sliding feet, things crossing faces.
2. Whole film: 2 stills per shot, contact sheets, look, fix, repeat until a pass is clean. Re-run the caption check on any shot whose framing changed.
3. Proof clip for the owner: pick 2 light shots (about 2 s each, close enough to read the acting). Render them OLD (code from `git show HEAD:...` copied into a scratch folder) and NEW at scale .5, 30 fps, 12 samples, and make one side-by-side mp4 with ffmpeg (old left, new right, labels "BEFORE" and "AFTER" drawn with ffmpeg drawtext or PIL, no audio) at $S/<film>/motion_proof.mp4.

## Time
Aim to finish in about 2.5 hours. If time runs short, do A, B, E on every shot first, then C, D, F, G on the shots that are on screen longest.

## Report
What you added (by category), which shots got the most change, the motion-strip and sheet paths, the proof clip path, new frame-cost estimate versus before, and an honest list of what was not upgraded or not checked.

## Addendum, same day (owner asked to push further and about vibrant, busy cities)
- Wides and establishing shots: a lively, colorful town (shop fronts, signs, cars, walk-by extras, bunting, birds). Close and medium shots: clean, softly blurred background behind the face. Busy belongs in the far layer only.
- Richer color, natural skin, bright not neon.
- Sound: `render/shots/bvg_src/sfx_lib.py` adds 22 synthesized cartoon sounds (whoosh, pop, boing, thud, step, splash, sparkle, poof, sneeze, tada, cheer, ...). Builders list cues in `sfx_cues.txt`; the assemble pass places them under the voice.
- Honest note: "busy cities do better" is not proven by our data. It is a reasoned bet, tested by comparing stayed-to-watch on the upgraded videos with The Cutter (71.2 %).
