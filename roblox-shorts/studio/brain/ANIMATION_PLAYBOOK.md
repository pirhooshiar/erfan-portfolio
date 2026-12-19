# Animation Playbook (taught by the Animation R&D Researcher; animators read before every batch)

## Goal (owner, Dec 18)
Real Roblox cartoons: a proper ~1-minute production with characters who stay on-model, act, talk and move
through scenes. Not a slideshow of separate clips. Better and cheaper every week.

## Skills ladder
| Level | What it looks like | Status |
|---|---|---|
| 1 | Stills + Ken Burns moves | passed (ep01–ep05) |
| 2 | One AI clip per shot from a still (Grok Video Lite, 3 s / 5 s), cut to narration | **we are here** (ep07, ep09: ~1.6–2 credits per finished second) |
| 3 | Characters stay on-model across every shot (reference images fed to the VIDEO model, not only to the still), camera moves planned per scene | **next unlock** |
| 4 | Multi-shot scenes: start/end-frame control so shots flow into each other; actions continue across cuts | |
| 5 | Characters talk: lip sync on dialogue lines, reaction shots | |
| 6 | Roblox-native production: real Roblox Studio scenes + rigs + keyframed animation (owner's computer), AI for the hard shots | |
| 7 | Proper Roblox cartoon: a 1-minute+ episode with acting, dialogue, consistent world, at or below today's cost | |

**Next unlock (2 -> 3), spelled out (Dec 18):** pass Test A below. Level 3 is reached when one ~13 s
scene is made as ONE multi-shot generation from our character references (Kling 3.0 Omni, std, sound off),
the same character reads as the same avatar in every cut (Motion QA: on-model in 5/5 cuts, R6 block arms,
natural skin, no fingers), and it costs <= 1.3 credits per finished second (today: 2.0). Then the next
episode plans its clip list as scenes (4–6 cuts each, <= 15 s) instead of single shots. Test B (start/end
frames) is the first step of Level 4.

## Cost per finished second (tracked)
| Date | Episode | Method | Credits | Seconds | Credits/s |
|---|---|---|---|---|---|
| Dec 18 | ep09 Sneeze | 40 Grok Lite clips + 42 stills | 178 | 88.8 | 2.0 |

## What works / what failed
(The researcher fills this in every Monday. Prices are Higgsfield quotes from `estimate_video_cost`, Dec 18 2026,
9:16, no audio unless noted. "cr/s" = credits per generated second; finished cost is higher when clips are trimmed.)

### Scan, Dec 18 2026 (0 credits spent)
| Option (Higgsfield model id) | What it adds | Quote | cr/s |
|---|---|---|---|
| **Today:** `grok_video_v15_lite` 720p | start frame only; no refs, no end frame | 3 s = 3, 5 s = 5 (480p is the same price) | 1.0 |
| `kling_o3_image_reference` (Kling 3.0 Omni) std | up to 7 reference images, **multi-shot: up to 6 cuts in one clip with per-shot prompts**, 3–15 s | 10 s = 10; 13 s / 5 cuts = 13; 15 s / 3 cuts = 15; sound on = 12.5 per 10 s; pro = 15 per 10 s | **1.0** |
| `kling_o3_flf` (Kling 3.0 Omni) std | start AND end frame: shot A's still -> shot B's still, so cuts flow | 5 s = 5 | 1.0 |
| `kling_4_0_flash` 720p | refs (10) + Kling element ids, 3–20 s | 10 s = 15 | 1.5 |
| `seedance_2_0_mini` 480p | refs, cheapest | 10 s = 5 | 0.5 (480p: upscale + quality risk) |
| `seedance_2_5_flash` | omni refs, extension | 10 s = 20 (480p) / 50 (720p) | 2.0–5.0 too dear |
| `wan3_0` / `happy_wan` 720p | refs, first/last frame | 10 s = 15 / 20 | 1.5–2.0 |
| `magi_2` 1080p | refs, cheap-ish 1080p | 10 s = 25 | 2.5 |
| `grok_video_v15` (full) 720p | 7 refs + audio ref | 5 s = 22.5 | 4.5 too dear |
| `kling3_0_motion_control` std | a driving video moves our character | 5 s = 10 | 2.0 |
| `hf_mult_motion_control_flash` (Genjutsu Lite) 720p | same idea, motion transfer | 8 per 5 s clip | ~1.6 |
| `sync_so` (Sync Lipsync 3) | lip sync any clip to a voice line | ~11 per 5 s clip | ~2.2 on top of the clip |
| `intone` (Higgsfield Intone) | 1–2 characters talk to camera or each other, up to 5 shots | could not quote without an uploaded voice file | ? |

### What works (keep doing)
- Grok Lite 3 s clips for 1.5–3 s shots (LESSONS, Dec 17): still our proven, safe default until a test beats it.
- Character references in every still prompt + the pure Roblox look block (34/34 ep07 clips on-model).

### What we found (Dec 18) — sources
1. **Multi-shot with references costs the same per second as Grok Lite, with no stills.** Kling 3.0 Omni on
   Higgsfield: 1 cr/s std, 7 refs, up to 6 cuts per generation (Higgsfield quotes). Today a 5-shot, ~13 s stretch
   costs ~5 stills + 5 clips ≈ 20 cr; one 13 s multi-shot clip = 13 cr, and the refs travel INTO the video model,
   which is our drift fix. Episode estimate: ~1.0–1.3 cr per finished second (vs 2.0). Risks: vendor claims only,
   no independent tests; multi-shot briefs sometimes merge cuts; std output resolution not stated.
   Sources: kling.ai/blog/kling-video-3-omni-multi-shot-native-audio-guide, predis.ai/resources/kling-3-character-consistency/,
   kling.ai/blog/kling-3-subject-binding-character-consistency.
2. **Start/end-frame clips give continuity at today's price.** `kling_o3_flf` std 5 s = 5 cr, same as a Grok 5 s.
   Use the next shot's still as the end frame so the action carries over the cut (Level 4).
3. **Lip sync exists but costs ~2.2 cr/s on top of the clip** (`sync_so` quote). Use it only on 1–3 hero dialogue
   lines per episode. R6 avatars have flat face decals: a decal mouth may not sync well (untested).
   Roblox's own face capture is R15/dynamic-head only, beta. Source: create.roblox.com/docs/animation/capture.
4. **Roblox-native is the real "proper cartoon" path and costs 0 credits per second** (owner's computer):
   Roblox Studio Animation Editor (free) or Moon Animator 2 (Creator Store, reported US$19.99, unverified) keyframes
   R6 rigs, props and cameras; record the viewport. Perfect on-model, real Roblox look, any length. Cost is owner
   time. The built-in video-to-animation upload does NOT support R6 (DevForum report). A middle path: record a rough
   Roblox Studio move and use it as the driving video for motion control (2 cr/s). Sources:
   create.roblox.com/docs/tutorials/curriculums/animator/work-with-the-animation-editor,
   devforum.roblox.com/t/getting-started-with-moon-animator-2-unofficial/476330, devforum.roblox.com/t/live-animation-creator-beta/1908284.
5. **Things that do NOT save money:** Grok Lite at 480p costs the same as 720p; Seedance 2.5 Flash (2–5 cr/s),
   full Grok 1.5 (4.5 cr/s) and Magi-2 (2.5 cr/s) are dearer. Seedance 2.0 Mini 480p (0.5 cr/s) is the cheapest
   ref model but 480p; park until a 1080p upscale route is priced.
6. **Account facts:** the Kling direct account (Kling MCP) has 0 credits, so all Kling models run through
   Higgsfield credits. Our Higgsfield Elements library is empty; on Higgsfield, Kling 3.0 (`kling3_0`) only honors
   an element when a start_image is also passed. ep09 did not save image job ids (no jobs.json): always save them.

### What failed (and why)
- Separate clip per shot: every clip re-guesses the character from one still, so faces and arms drift
  between shots and actions never continue across cuts (ep07–ep09).
- Hand close-ups and shove actions (see LESSONS, Dec 17).

## Tests proposed (Dec 18, for the Animation Manager; none run)
**Test A — Kling 3.0 Omni multi-shot scene (13 credits, quoted).** Remake ep09 s08–s12 (16.4–29.1 s:
"allergic to dust" -> "made me promise") as ONE clip: `kling_o3_image_reference`, mode std, sound off,
9:16, duration 13, `multi_shots: true`, 5 shot prompts of 2/2/3/3/3 s taken from ep09's image prompts, refs =
Max a45e841f…, Gary ada9cbeb…, Pip 14a1df61… (role image_references), plus the pure Roblox look block in each
shot prompt. Why: tests refs-in-video (drift) and continuity in one go, at 1 cr/s. Judge: render the 12.7 s
side by side with ep09's cut of the same stretch (~20 cr spent there). Pass = on-model in 5/5 cuts, R6 big block
arms, natural skin, no fingers or LEGO, motion score >= 20 per cut, 5 distinct cuts (not merged).
**Test B — start/end-frame transition (5 credits, quoted).** `kling_o3_flf`, std, 5 s, sound off: start =
s08_dust.png, end = s09_farm.png (upload both with media_upload, free), prompt: Max sneezes with eyes shut and
teleports in a sparkle burst, landing on the llama farm. Judge: side by side with ep09's s08 -> s09 hard cut.
Pass = both ends match the stills, the action reads as one move, on-model, no morph mush in the middle.
Total 18 credits (over 15: needs the owner's OK). Owner (0 credits, his computer): try one 5 s Roblox Studio
scene with an R6 rig in the free Animation Editor and send the recording; we judge it against Test A.

## Test results
**Test A (Dec 18): Kling 3.0 Omni multi-shot, 13 credits, job c19459b0. Verdict: PASS on the main question, with 3 prompt fixes.**
- PASS: 5 separate cuts (not merged); Max, Pip and Gary stay on-model in every cut; big block R6 arms, natural skin, no fingers, no LEGO; real action (dust cloud, sneeze burst, teleport sparkle); 13 credits vs ~20 for the same 13 s today (~35% cheaper); no stills needed.
- FIX 1: Max's red nose came back (it's on his reference); a clean-nose reference is needed, prompt text alone didn't override it.
- FIX 2: gibberish text on the magic-show flyer (text rule); prompt "blank flyer, only a drawn top hat" or avoid paper props.
- FIX 3: cut 2 landed him in a hay pile in the classroom, not on the farm: one location per cut; put the teleport in its own cut.
- Side by side: `studio/rnd/testA/side_by_side.mp4` (not in git). Next in the queue: Test B (start/end-frame transition, 5 credits), only on the owner's OK.

## Hybrid rule: pick the method scene by scene (owner + Director, Dec 18, after Test A)
Owner: "Can we do it scene by scene, making sure some scenes are that and some scenes are this? It's a mix of both, so it's a little bit cheaper."
Owner's read of Test A (matches the Director's): the dust and sneeze-teleport cuts are better in Kling multi-shot (K);
the llama-farm landing and Pip's party are better as still + Grok clip (G); the Gary close-up works either way.
Every storyboard row gets a **method column (K or G)**, shown to the owner at the storyboard gate:
- **K (Kling multi-shot, ~1 cr/s):** action and transformation moments (sneeze, teleport, shrink, fights, chases),
  the same characters across 2–6 quick cuts in one place, anything where continuity across the cut matters.
- **G (still + Grok Lite, 4 cr per 3 s shot):** a NEW location or establishing shot the joke depends on, shots
  where one exact picture must read instantly (story clarity), props with drawings/signs, emotional beats.
- Either: close-up reaction gags; pick K if it sits inside a K run (cheaper), else G.
- Blend: pass the scene's approved still as an extra K reference so locations match; one location per K cut;
  color-match K clips to the G shots in render.
Open question for the next test: do K and G clips cut together without looking like two different shows?

**VAR pilot (Dec 18): ep11 s05 booth, Kling 3.0 Omni multi-shot 9 s / 3 cuts, 9 credits, job bf7df161. Verdict: PASS with 1 edit fix.**
- PASS: 3 clean cuts; booth on the halfway line matches the G still; Ref Rewind on-model in every cut (grey hair, red headset, black kit); bored chin-on-fist to smirk reads well; R6 block arms, natural skin, no fingers or LEGO; the banner drawing ref carried into the door sticker exactly.
- FAIL (fixed free in edit): cut 3's "hand sets a soda can down" invented a can with fake brand writing. Trimmed at 6.4 s and held a slow push-in on a clean sticker frame for the last 2 s.
- Lesson: never ask Kling for a packaged prop (can, box, bottle, poster): it prints fake labels. Use plain shapes ("plain silver cup") or no prop.
- Lesson: pass the approved G still + the character sheet + any drawing as refs (3 refs): the K clip matched all three.

**ep11 VAR full batch (Dec 18): 14 G + 4 K + 1 K reroll, 110.25 credits actual (estimate ~102: Kling multi-shot ran a little over 1 cr/s). First mixed episode, 89.1 s, ~1.6 cr per finished second.**
- K got 13 of 16 cuts usable. Misses: crowd "grows beards" ignored twice (Kling won't do gag transformations; put the gag in a G still instead); kick cut turned into Theo jumping INTO the booth; stadium ad boards got fake writing (say "plain solid-colour boards, nothing written").
- Fix pattern that worked: reroll only the bad cuts as a short K clip (6 s) and splice with the good half of the old clip (free in ffmpeg).
- G: 13 of 14 clean on first try; one camera drift trimmed + slowed in edit.

**ep11 owner review (Dec 18): the owner found glitches I had passed. Root cause: I checked clips at 1 frame/sec for looks only, not for what the action does.**
- Misses: header and bicycle kick done with HANDS (a handball, in a VAR video); goals never shown going in; penalty was a 20 m dribble and the keeper split into two; final kick had two balls and the goal hidden behind the booth; a splice left 1.5 s of fake ad-board text; the "rewind" showed nothing rewinding; beards never appeared.
- Fix: 7 still + Grok 3 s shots (29 credits) and free edits (reversed footage with a VHS rewind look, re-timed splices). Every replacement passed a 4 fps check.
- RULE: football actions (header, volley, bicycle kick, penalty, save, goal) are G, never K. The still must already show the contact moment: right body part on the ball, exactly one ball, exactly one keeper, goal in frame. Grok only finishes the motion.
- RULE: Kling multi-shot is for people standing, talking, reacting and camera moves, not ball physics.
- RULE (Frame Checker): before anything goes to the owner, run `python3 pipeline/qc_sheets.py episodes/epNN` and check every sheet at 4 fps against its line: ball count, which body part touches the ball, goal visible when a goal is scored, keeper count, fake text on boards/screens/props, fingers, skin. Owner should never be the one to find these.
- Frame Checker first run (fresh agent, 30 sheets): caught 4 more big issues that I had passed: a cloned Theo in a Kling wide shot, the penalty ball drifting to the keeper before the kick, the kick ball re-bouncing at the booth, and a #9 shirt turning into #11 when Grok rotated him. Lesson: Grok can't keep a ball still before contact. Cut around it: show the step-up on a still ball, then cut to the follow-through with the ball in the net.

## Re-cutting an animated episode for free (Dec 18, ep08 / Sneeze / VAR)
- `pipeline/recut.py EP EP/recut.json`: cut, reorder or swap narrated lines; the pictures follow their audio. Keep the edit list in the episode (`recut.json`); old narration and shots go in `EP/v_before/`.
- `pipeline/line_tts.py out.wav "line"` records one line in Liam's voice and prints what Scribe heard. Re-record until Scribe hears it right.
- Cut points go in the silence between lines; find them in words.json, and check the loudness when Scribe's word ends look stretched.
- Shots that were cut go to `images/cut/`, so check_assets still passes.
- After every re-cut: re-scribe words.json, rebuild line_times.json, run mix.sh, render.py and check_assets.py, then a fresh Frame Checker + Story Manager agent before the owner sees it.
- Watch for: slivers under 0.45 s, merged Kling sub-shots (the punch-in is lost), a pause under ~0.3 s that makes two lines run together ("At home, I ran home"), and the same word in back-to-back lines.

## Face close-ups to save credits (owner, Dec 19)
Owner: "For the longer stories, zoom on the person's face for some of the scenes, their facial expressions, so we don't use a lot of credits."
- **Rule:** in every long story (~2 min, ~40 shots), about 40% of shots are **face close-up stills**: one still per emotion (shock, crush-stare, embarrassed, heartbroken, smug, hopeful). render.py animates them for free: slow push-in (z0 1.0 → z1 1.12), the blink flag on, a short shake on shock lines.
- **Clips only for action:** falls, dumps, crowds laughing, the big reveal. Talking, thinking and reacting lines get a face.
- **Hold:** a face still stays on screen ≤ 2 s (frame checks flag anything frozen longer). Cut between two faces (him, then her) on dialogue for a free back-and-forth.
- **Expression-grid test (next episode, 1 credit):** one image with a 2×2 grid of the same character showing 4 expressions, cropped into 4 shots. If the faces match, that's 4 shots for 1 credit. Never AI text in it.
- **Cost (from the ledger):** still ≈ 1 credit; Grok Lite 3 s clip = 3; Kling = 1 per second. 40 shots all clips ≈ 120–150 credits. With 16 face stills + 24 action clips ≈ 16 + 72 = **~90 credits, about a third cheaper**.
- **Look:** big expressive Roblox face decals (wide eyes, tears, blush stickers), same R6 style, natural skin, never yellow, never LEGO. Close-ups hide hands, which is where LEGO claws show up.
