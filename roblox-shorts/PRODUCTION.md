# Daily Roblox-style Shorts: production runbook

One new episode per day: a 70–100 second vertical (1080×1920) story video, plus title, caption and hashtags.
Format: **"In this world, ___. But I ___."** Blocky toy-avatar characters, narrator voice (Liam, sped up and
pitched up), word-by-word captions, mellow music bed, faces that blink and change expression.

Read this whole file before doing anything. Follow it in order. Do not improvise extra steps.

---

## 0. Roles

- **Producer** (the session running this file): writes, generates and assembles.
- **Manager** (a separate reviewer subagent the producer must spawn with the Agent tool at each gate below):
  approves or rejects with specific fixes, and keeps the budget honest. The producer gives the manager
  the files to inspect, **not** its own opinion. The manager's decision is final for that gate.
- Each gate allows **at most one revision round**. If the second attempt still fails, ship the best
  version anyway and list the problem in the daily report. Never loop.

## 1. Budget (hard limits, per episode)

Owner feedback (Dec 16): **characters must move.** Graphics don't need to be perfect, but no more
all-still episodes. Simple movement (waving, walking, falling, turning, mouth opening) is enough.

| Resource | Limit | Notes |
|---|---|---|
| **Total Kling credits** | **≤ 80 per episode** | The owner can change this number here |
| Scene images | ≤ 12 images (≈ 24 credits) | `kling-image-v4_0`, 2k, 9:16, imageCount 1 |
| Thumbnail art | 1 image (2 credits) | see section 6 |
| **Motion clips** | **≤ 50 credits** (aim for 5–8 clips) | `image_to_video`, `kling-video-v3_0_turbo`, 720p, 5 s; see section 4b |
| Redos | ≤ 2 images + ≤ 1 clip per episode | Only when the manager rejects one |
| ElevenLabs TTS | 1 narration (≤ 2,600 chars) + at most 1 redo | Voice: Liam `TX3LPaxmHKxFdv7VOQHJ` |
| ElevenLabs music | **0** | Reuse `assets/music/` beds |

Rules:
1. First call: `query_membership_and_credits`. Decide the mode **once**, before any generation:
   - balance **≥ 80** → full episode with motion clips.
   - **30–79** → stills-only episode (no clips) and say "credits low, today's episode has no motion".
   - **< 30** → no Kling at all: write the script, make the audio and metadata, commit, and report
     "Kling credits low (N left): top up to get today's video".
2. Write every credit spent to `ledger.csv` (date, episode, item, credits, balance_after).
   After the **first** clip, read its `creditsConsumed` and work out how many clips fit in the 50-credit
   motion budget. Never go over it. Note the per-clip price in the daily report.
3. Never resubmit a failed Kling job automatically. One failure is noted, that shot falls back to the still.
4. If anything fails twice, stop that step, deliver what exists and report it. Never retry in a loop.

## 2. Story (new and engaging every day)

1. Read `episodes/LOG.md`. The new premise must be **different** from every previous one: different
   world rule, different twist, different setting. No reused main twist.
2. Pick a premise from `IDEAS.md` that is not marked used, or invent a better one. Mark it used.
3. Write `episodes/epNN/script.txt` (NN = next number):
   - **300–400 words** (this lands at 70–100 s at the narrator's speed).
   - Line 1 hook: "In this world, …" with a strange, specific rule.
   - 3–5 funny or vivid examples of how the world works (concrete, visual, a joke in each).
   - "And me?": what's different about the narrator.
   - Rising problem, a clear turning point, a **twist ending** that recontextualises the rule, last
     line punchy (ideally loops back to the first line).
   - Short sentences. Kid-friendly. No real brands, games, people, logos. No gore.
   - Recurring cast is allowed (narrator kid in the red hoodie, Rex, the sister), but the story is new.
4. **Manager gate 1 (script)**: manager checks novelty vs LOG.md, hook strength in first 2 seconds,
   escalation, twist, word count, kid-safety. Approve or one revision.

## 3. Audio

```bash
pip install -q opencv-python-headless scipy
pipeline/audio.sh episodes/epNN
```
Output: `narration.mp3`, `words.json`, `audio_mix.mp3`. Duration must be 70–100 s; if not, trim or
extend the script once and rerun (this is the 1 allowed TTS redo).

## 4. Visuals (≤ 12 images)

1. Plan **18–30 shots** from `words.json` timings: fast cuts, **1.5–4 s each**, cut on sentence starts
   (the genre cuts every 1–2 s). One image can serve several shots with different crops/zooms, and one
   motion clip can serve 2–3 shots (use the clip offset field). Mark which 5–8 beats get motion: the hook,
   the funniest action, the turning point, the climax, the ending.
2. Generate each image with Kling `image_to_image` (characters in the shot) or `text_to_image` (no recurring
   character). For recurring characters, upload `assets/characters/<name>.jpg` with `file_upload` once per
   day and pass it as `image_1` (and `image_2` for a second character). Prompt rules:
   - Start with "The exact same blocky toy avatar … from image 1 (describe outfit)".
   - End with "Glossy high-quality 3D game render, cinematic lighting, vivid colors. No text, no logos."
   - For an expression change on the same shot, use `image_to_image` on that shot's image with
     "Keep this exact scene … only change: the face now shows …" (this is how faces "move").
3. Download each image (watermark-free URL) to `episodes/epNN/images/<shot>.png` right away (URLs expire in 24 h).
4. Make a contact sheet and run **Manager gate 2 (visuals)**: same character design across shots, no
   text or logos (check shoes and shirts for brand marks), story readable from images alone.
   At most 2 redos total.

## 4b. Motion clips (the characters move)

1. For each motion beat, animate that beat's approved scene image with `image_to_video`,
   model `kling-video-v3_0_turbo`, `resolution` 720p, `duration` 5 (only use 10 if it costs the same per
   second and one clip will feed 2–3 shots). Input `first_image` = the scene image's Kling URL.
2. Prompt = **one or two simple, clear actions** in toy-avatar style, e.g. "The blocky toy kid waves both
   arms in excitement, then jumps once. His printed face switches to a big open-mouth smile. Stiff,
   bouncy, stylized toy-game animation, camera mostly still." Good actions: waving, pointing, walking
   toward camera, falling over, jumping, turning head, shaking, hugging, mouth opening (talking/shouting),
   crying, running. Keep the camera mostly still. No new characters appearing.
3. Download each clip immediately to `episodes/epNN/images/<shot_name>.mp4` (same name as its still).
   The renderer automatically plays the clip for any shot whose image has an `.mp4` next to it.
4. Manager gate 2 also covers clips: character stays recognizable, no melting/morphing faces, no text.
   A broken clip is simply dropped (the shot uses the still), no regeneration loops.

## 5. Assemble

1. Write `episodes/epNN/shots.json` (see `episodes/ep01/shots.json` for the exact format):
   `[start, end, image, blink, z0, z1, [cx0,cy0], [cx1,cy1], shake, fx]`; fx options:
   `punch:t1,t2` `shakefrom:t` `impact:t` `flicker:t` `glitch` `cold` `lightsup:t` `fadeout`.
   Use `"end"` as the last shot's end. Add `keywords` (yellow caption words).
   Optional 11th field = seconds into the motion clip to start from, e.g. reuse `s05_cake.mp4` at 0.0 for
   one shot and at 2.5 for a later shot. Stills still get blinks; clips already move.
2. Eyes for blinking: for each close-up with a clear face, find eye boxes with
   `python3 pipeline/find_eyes.py <image> x0 y0 x1 y1`, verify with a crop, add to `eyes`, then
   `python3 pipeline/blink.py episodes/epNN`. Set `blink` to 1 on those shots.
3. `python3 pipeline/render.py episodes/epNN` → `final.mp4` + `review_sheet.jpg`.
4. **Manager gate 3 (final)**: duration 70–100 s, captions in sync, every beat has a matching image, no
   black frames, metadata ready. Approve or one fix round.

## 6. Thumbnail (every episode)

1. Generate **one** thumbnail art image (2 credits) with `image_to_image` from the hero's character ref:
   the hero big, centered and close to camera with an **exaggerated** expression (shocked, terrified,
   amazed), the episode's key prop or power around them, background "explosive bright radial sunburst
   of saturated colors, sparkles, comic-style energy bursts", "empty clean space in the top third for a
   title", "hyper-saturated colors, high contrast, punchy cartoon 3D game render. No text, no letters, no logos."
2. Add the graphics:
   `python3 pipeline/thumbnail.py ART.png episodes/epNN/thumbnail.jpg --title "2-5 WORD HOOK" --sticker "1-3 WORD TWIST TEASE"`
   (optional `--arrow X,Y` pointing at something surprising, `--accent "#hex"` sticker colour).
   Title = the setup ("EVERYONE GOT POWERS…"), sticker = the twist tease ("EXCEPT ME!"). Never spoil the ending.
3. The Manager checks it at gate 3: readable at phone-thumbnail size, face not covered, no logos.
4. Commit `thumbnail.jpg` (it's small) and send it to the owner with the video.

## 7. Title, caption, hashtags

Write `episodes/epNN/metadata.md`:
- **Title** (≤ 60 chars, curiosity hook, e.g. "In This World, Everyone Gets a Power at 10… Except Me").
- **Caption** (1–2 short lines that tease the twist without spoiling it, plus a question to drive comments).
- **Hashtags**: 3 in the caption + up to 12 total, mixing broad and niche, e.g.
  `#shorts #roblox #robloxstory #inthisworld #animation #storytime` plus 3–5 specific to the episode.

## 8. Deliver

0. Shorts tip for the owner: in the YouTube app, pick a custom thumbnail for the Short with `thumbnail.jpg`, or use it as the cover for TikTok/Reels.
1. Append the episode to `episodes/LOG.md` (number, date, title, premise, twist) and update `ledger.csv`.
2. Commit **only** text files and the thumbnail (script, shots.json, words.json, metadata.md, thumbnail.jpg, LOG.md, IDEAS.md, ledger.csv).
   Images and mp4/mp3 files are git-ignored. Push to the branch named in the scheduled task.
3. Send `final.mp4`, `thumbnail.jpg` and `metadata.md` to the owner with SendUserFile, and finish with a short report:
   episode title, duration, credits spent today, credits left, anything the manager flagged.
4. Do not post to YouTube. The owner reviews and uploads.

Music note: default bed is `assets/music/bed_mellow_92bpm.mp3` (original, claim-free). The owner may swap
in their own track when uploading.
