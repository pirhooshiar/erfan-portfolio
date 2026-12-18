# Daily Roblox-style Shorts: production runbook

One or two episodes per day (see the calendar in section 2): **up to ~90 s is fine (owner, Dec 17 evening: "1.5 shouldn't be an issue… it's the storytelling")**; the story sets the length (ep08 66 s, Part 2 59 s, ep07 84 s). FULLY ANIMATED vertical (1080×1920) story video, plus title, caption and hashtags.
Format: **"In this world, ___. But I ___."** Blocky toy-avatar characters, narrator voice (Liam, sped up and
pitched up), word-by-word captions, the "Numbers" song the whole way, faces that blink and change expression.

Read this whole file before doing anything. Follow it in order. Do not improvise extra steps.

---

## 0. Roles (owner, Dec 17)

- **Producer** (the session running this file): writes the script, plans shots, generates and edits.
- **The studio** (`studio/ORG.md`): the **Studio Director** (`managers/studio_director.md`) runs the day
  and gives the final APPROVE / SEND BACK. Under it, 7 **Department Managers**, each with a Lead and
  agents. Every reviewer is a separate subagent given only file paths, its brief (`managers/*.md`) and
  its department's lessons in `studio/brain/LESSONS.md`, **never** your own opinion of the work.
  - **Growth Manager** (`managers/data_manager.md`): every morning, BEFORE the script: numbers, comments,
    any Studio export, the ONE change for today, the post time (Release Scheduler).
  - **Writers' Room Manager** (`managers/story_manager.md`): reviews the script BEFORE credits are spent.
  - **Art Manager** (`managers/visual_manager.md`): Gate A (shot plan + credit quote) and Gate B (render).
  - **Animation Manager** (`managers/animation_manager.md`): pilot, batch, motion scores, every paid clip
    in the cut (`pipeline/check_assets.py`).
  - **Sound & Edit Manager** (`managers/post_manager.md`): narration, "Numbers", render, captions, checks.
  - **Packaging Manager** (`managers/packaging_manager.md`): title, thumbnail, caption.
  - **Community Lead** (`managers/comment_manager.md`, under Growth): `episodes/epNN/comments.md`. The
    owner posts; Claude never posts.
  - **Operations Manager** (`managers/main_manager.md`): calendar, budget, rules pre-check before the
    Director's final review.
- Order per episode: Growth → script → Writers' Room → shot plan → Art A → Animation (pilot, batch) →
  render → Sound & Edit → Art B → Packaging → Community → Operations pre-check → **Director final
  review** → feedback to managers (`studio/brain/FEEDBACK.md` → `LESSONS.md`) → deliver.
- Each manager allows **at most one rewrite/fix round**. After that the Studio Director decides: ship and list
  the problem, or cut the weak part. Never loop. Managers cost no credits (they only read).

## 1. Budget (hard limits, per episode)

Generator: **Higgsfield** (MCP connector `Higgsfield`, Ultra plan, 3,000 credits/month ≈ 100/day). At ~100–140 per
episode and two on some days, this runs over the plan: the Operations Manager reports days of credits left.
Kling is retired (0 credits). Owner feedback (Dec 16): **characters must move.** Graphics don't need
to be perfect, but no more all-still episodes. Simple movement (waving, walking, falling, turning,
mouth opening) is enough.

| Resource | Limit | Notes |
|---|---|---|
| **Total Higgsfield credits** | **≤ 160 per episode** | Raised Dec 17 for more motion (sec. 4c). ~4,800/month at one a day: watch the balance |
| Scene images | **≈ 14 base images** + **≈ 16 face-swap variants** (sec. 4c) + up to 2 character refs; nothing > 4 s on screen | `generate_image_batch` (max 12 per call, so 2 calls), model `auto`, 9:16, ≈ 1.5 each. Owner data: ep03 lost viewers where one image was held 11 s |
| Thumbnail art | 1 image (≈ 2.5 credits) | see section 6 |
| **Motion clips** | **~22 Grok Lite clips**: **every shot** (see 4c, from ep07). **Cost saver (Dec 17): order 3 s clips (3 credits) for shots ≤ 3 s, 5 s clips (5 credits) only for longer shots.** A 60–70 s episode then costs ~100–110 instead of ~150 | max 2 calm stills; failed clips fall back to still + face swaps |
| Redos | ≤ 2 images + ≤ 1 clip per episode | Only when the manager rejects one |
| ElevenLabs TTS | 1 narration (≤ 2,600 chars) + at most 1 redo | Voice: Liam `TX3LPaxmHKxFdv7VOQHJ` |
| ElevenLabs music | **0** | Reuse `assets/music/` beds |

Rules:
1. First call: Higgsfield `balance`. Before submitting anything, quote the plan with
   `estimate_image_cost` / `estimate_video_cost` (free). Decide the mode **once**:
   - balance **≥ 160** → full episode: ~22 images + ~22 Grok Lite clips (4c).
   - **100–159** → same images + 6–8 clips (the whole first 15 s first, then the biggest moment).
   - **20–99** → stills-only episode (no clips) and say "Higgsfield credits low, today's episode has no motion".
   - **< 20** → no generation: write the script, make the audio and metadata, commit, and report
     "Higgsfield credits low (N left): top up to get today's video".
   - If the Higgsfield tools are missing in this session, report "Higgsfield connector not attached to the
     scheduled task" and do the < 20 path.
   - **Two-episode day:** decide each episode's mode from the balance left when that episode starts.
     Balance ≥ 320: each gets up to 160. 160–319: episode 1 gets a full 160, episode 2 gets the mode of
     what is left. Under 140: episode 1 only, episode 2 = script + audio + metadata.
2. Write every credit spent to `ledger.csv` (date, episode, item, credits, balance_after). Check
   `balance` after the images and after the clips. Never go over the budget.
3. Never resubmit a failed job automatically. One failure is noted, that shot falls back to the still.
4. If anything fails twice, stop that step, deliver what exists and report it. Never retry in a loop.
5. Always pass `max_credits` equal to the quote when a tool accepts it.

## 2. Story — SCRIPT RULES FOR THE BLOKKO CHANNEL (owner, Dec 16–17; replaces all earlier story rules)

The Writers' Room Manager checks every story rule before credits are spent; Operations re-checks and the Studio Director approves.

**Hide the call to action in the story (owner, Dec 17).** Owner: "we need to create a call to action…
disguise the call to action in the whole video story. The whole video's purpose needs to be a reason for
them to do something, and use human psychology to make them do it… through emotion, through connection,
through a reward, through a challenge, through a part two… not just because they've been asked to."
1. Pick ONE viewer action **before** writing: share, comment, follow or rewatch. Write it at the top of the script file as `# Action: ___ (lever: emotion / connection / challenge / reward / part two)`.
2. The whole story builds the reason; the **last line** triggers it (e.g. turn the feeling into a real-life
   action, a rule the viewer can test on themselves, a hidden clue a character asks about, or for Part 1 an
   open loop + the hero's promise). Playbook: `studio/research/rival_storytelling.md`.
3. Never say "like", "subscribe", "comment" or "follow"; never fake or bait-and-switch (kid audience).
4. The Community Lead's pinned comment continues the same action.

**Lean into superpowers + horror (owner, Dec 17).** Owner: "Implementing more superpowers, scary stuff.
I think scary and horror does really well… Let's go a little bit more horror-themed… We haven't tried
horror." ep03 (shadow), one of our two best, was already the spookiest. Most new stories (Type A and C)
should mix a superpower with a spooky world rule. **Dec 18 owner update: advertiser-safe, not babyish** (see
`managers/writers_engine.md`: no swearing (beep it), no gore; real danger and sadness are fine). Older guardrails below:
  spooky and suspenseful, never gory. Monsters, haunted places, creepy rules, dark-but-lit scenes, one
  jump-scare-style reveal. NO blood, gore, injury close-ups, death of kids, real-world violence or weapons
  used on people. The hero always wins or escapes with his power; the scare stays fun, not traumatic.
Look: same modern Roblox look and natural skin, just a darker palette and fog; the captions stay bright
and readable. Length: owner decided Dec 17 evening: up to ~90 s is fine; the problem is stalling, not length.

**Schedule (owner, Dec 17; replaces the A/B alternation).** Four kinds of video, in a repeating cycle
**A → B Part 1 → C → B Part 2** (a different video always sits between the two Blokko parts):
1. **Type A, original:** our own new world and hook (rules 1–4).
2. **Type B, Blokko Part 1:** opens one Blokko story, ends on a cliffhanger.
3. **Type C, borrowed hook:** take a proven hook/premise from a top Roblox-story Short (see
   `HOOKS.md`, built from the hook research), then tell a **completely different story** with our own
   characters, twist and ending. Never reuse their plot beats, names, lines or visuals. Same rules as Type A.
4. **Type B, Blokko Part 2:** finishes that story with its own hook (no recap) and a full payoff.

Calendar (dates are US Eastern; the daily run makes EVERY episode listed for its date):
| Date | Episodes |
|---|---|
| (done) | ep04 = A (the empty mirror) |
| Thu Dec 17 | ep05 = Blokko Part 1, then ep06 = Type C (borrowed hook) |
| Fri Dec 18 | **SWAP (owner, Dec 17 ~2:30 PM):** **ep07 = horror + superpower 90 s TEST in pure Roblox look** ("In this world, your worst nightmare becomes your superpower."), made Thu evening with every new rule (no hook card, hidden CTA, rivals' engine; D9); owner posts **10:00 AM ET**. **ep08 = birthday swap** (made Thu, look C matte, re-rendered without the hook card; folder renamed ep07 → ep08), posts after ep07. **Blokko Part 2:** the Fri 7:41 AM run makes it (reuse script + audio from `episodes/parked_blokko_part2/`, pure Roblox look, all gates), deliver by ~11:30 AM; the owner posts it sometime Friday; number it when it ships. Length 60–70 s except the ep07 test. |
| Sat Dec 19 onward | one per day, cycling **A → B1 → C → B2** (after ep07 horror, ep08 birthday swap and Blokko Part 2: keep cycling, leaning into superpowers + horror) |

Two episodes on one day: make them one after the other, fully finishing and delivering the first before
starting the second, each within its own budget. If credits run short, finish the first one well.
After ep13, give the owner a summary table (episode, type, title, hook line, cover colours) to compare
with YouTube stats.

**Owner rules (Dec 17):**
- **The main character is a boy/guy** (most viewers are guys and want to relate). Girls appear when the
  story is about a group of friends, or as side characters. Blokko stays the lead of Type B.
- **Stories must be interesting AND make sense.** The world rule should make a viewer think "oh, that's
  pretty cool" in one line, have clear logic (a ranking, a cost, a limit), and a payoff that follows
  from that logic. Curious, open, clean. Owner's example of the bar: "Everyone in this town has powers
  based on the first letter of their last name. Z is the strongest. A is the weakest." (see IDEAS.md).
- **Animation: smooth and clean over busy.** No jittery or warping motion; if a clip warps faces or
  hands, use the still with a slow, eased camera move instead. Fewer, cleaner movements beat many messy ones.
- **Look: PURE ROBLOX (owner, Dec 17 evening; see §4c, overrides the line below).**
- *(older)* **Look: the ep02 look, colourful** (see sec. 4): blocky toy avatars with NORMAL skin tones (never yellow:
  owner rejected yellow on Dec 17 as "LEGO"), expressive faces, bright colourful outfits and worlds.

**What our own numbers say (owner's YouTube stats, Dec 17). Read before writing any episode.**
- Best: **ep02 (snail) and ep03 (shadow)**. Both had a strong hook AND moving clips.
- ep01 (powerless kid) was a funny, good story, but stills only and rough graphics: people dropped off. **Motion is required.**
- **Worst: ep04 (mirror)**, despite the most motion: girl lead, a wall of hook text, a still first second,
  LEGO look, no jokes, soft ending. **Motion does not save a weak story.**
- Formula: **ep02's energy (funny underdog, jokes, mockers get paid back) + ep03's hook strength and one
  huge visual moment**, in short punchy lines, with smooth motion and a moving opening.
- Hits from the hook research (HOOKS.md) share: jokes every few seconds, an underdog or secret power that
  wins, school/home settings, a family member, a guy lead, a bully or rude adult getting payback.
  The Story Manager scores each script on these (6+ of 8: jokes, underdog wins, school/home, family,
  guy lead, payback, short sharp first line, ending that pops); the producer does its one rewrite.
- **ep03 lost viewers at ~50 s** (owner's retention graph). Cause: from 0:45 to 0:56 the SAME image
  (s08_chaos) was on screen for 11 s while the narration described lots of action, and the big moment
  (the shadow moves) only came at 0:56. Rules from this:
  - **Never show the same image or clip for more than ~4 s in a row**, even with different crops. In the
    climax, every sentence gets a new picture showing exactly what is said.
  - **Re-hook every ~15 s**: a new reveal, joke, threat or twist at about 0:15, 0:30, 0:45 and 1:00, so
    there is never a stretch of plain setup. The 45–60 s stretch is the danger zone: put the biggest
    action there, not a build-up.
  - **Get to the big moment by ~0:40–0:45**, then pay off fast. Top Xenost hits are only 35–61 s long;
    ours are 60–70 s by owner choice (Dec 17), so the middle must be packed.
  - `pipeline/check_pacing.py episodes/epNN` flags any image held over 4 s (run before rendering).
- Remake idea: ep01's story with the new look, short lines, Rex as a real threat and a payback beat,
  posted fresh in an "original" (Type A) slot. Ask the owner before using it.

### Type A: standalone
1. A new main character and a new world in every video (make a new character reference first, see sec. 4).
2. Open with "In this world," followed straight away by the rule of that world.
3. The rule must be strange or unsettling enough to make people curious.
   Good: "In this world, your shadow does what you secretly want." Weak: "In this world, everyone gets a power."
4. The story is complete in one video.

### Type B: Blokko series (two-part stories)
5. Blokko is the main character in every episode. Same look (`assets/characters/kid.jpg`,
   the original skin-tone Blokko from ep02 and the profile picture), same voice, same personality.
6. Told by Blokko in first person, present tense.
7. Blokko is on screen in the first frame.
8. Each Blokko story comes in **Part 1 and Part 2** on back-to-back days (read and update
   `BLOKKO_SERIES.md`). Part 1 ends on a strong cliffhanger (this replaces the loop line). Part 2 opens
   with its own fresh hook, never a recap or "last time", makes sense alone, and ends with the full payoff.
9. Never open with a recap or "last time."
10. **Never show or say "Part 1" (owner rule, Dec 17: "dont put the part 1… we only say it at the end…
    and tell them part 2 is coming").** No corner tag, no thumbnail sticker, no "Part 1" in title or caption.
    Part 1 ends with Liam saying "Part two is coming." (TTS that line alone, same voice settings, append it
    0.6 s after the last word plus 1 s of hold, add its words to words.json) and a big end card:
    shots.json `"endcard": {"text": "PART 2 IS COMING", "from": <start of that line>}`. Put a different
    still behind the card (e.g. a teaser of the missing character) so no image runs over 4 s. Caption may
    end with "Part 2 is coming 👀". Part 2: no part label at all.

### Both types
**Hook**
11. The first line creates a mystery or a problem. It never explains the whole story up front.
12. The voice starts immediately. No intro, logo, fade or pause.
13. **Opening animation (owner rule, Dec 17): the first second must grab people with a BIG, cool motion
    tied to the story**: the camera rushing in, something exploding, cracking or transforming, the hero
    running or falling toward the camera, powers bursting out. It must be moving from frame 0, never a
    near-still picture. Make a dedicated hook clip for it, and write its prompt so the action starts
    immediately ("from the very first frame, …"). `render.py` prints an `opening motion score` for
    shot 1: it must be ≥ 20 (ep04's still opening scored 11; good action clips score ~30). If it is
    lower, use a later clip offset where the action is happening, or redo the hook clip (the 1 allowed
    clip redo). Visual Manager B checks this.
14. **NO hook card (owner, Dec 17, 2 PM; replaces the earlier hook-card rule).** Our two best Shorts
    (Shadow 1,285 views, Snail 1,165) never showed the whole hook at once: the captions said "in this world"
    alone, then revealed the rule word by word, so the viewer must keep watching to hear it. From ep04 we
    flashed the full sentence as a card in second 1 and the views dropped. So: **leave `"hook"` out of
    shots.json**; the normal word captions reveal the line. The script still opens "In this world, <rule>."
    Preview the opening with `PREVIEW=3 python3 pipeline/render.py episodes/epNN` (writes `preview.mp4`, cheap).

**Get to the conflict fast (owner, Dec 17):** "trim a few seconds of setup so you get to the main
conflict (like Zack breaking the Power Tower) even faster." After the hook line, at most 2 short setup
lines; the main conflict is on screen by ~8–10 s.

**Stakes**
15. Right after the hook, state what the main character wants or stands to lose.

**Body**
16. Visuals and beats change constantly: shots 1.5–4 s, about 25–30 shots, and never the same image or clip
    on screen for more than 4 s in a row (`pipeline/check_pacing.py`).
17. **Every sentence is hooky and short (owner rule, Dec 17). Nothing long.** Max ~10 words per sentence,
    most 4–8. Each line should make people want the next one: a surprise, a danger, a question, a reveal.
    Cut filler ("and then", "you see", "basically"). Hook line ≤ 8 words. The Story Manager rejects any
    sentence over 12 words and flags flat lines; the producer rewrites them.
18. Raise one question early and don't answer it until the end.
19. Tone leans dramatic and suspenseful, not just cute (advertiser-safe: no swearing, no gore, no real brands/people; not babyish).
20. Burned-in captions on every line (the renderer does this).

**Ending**
21. The payoff or twist lands at the very end.
22. The last line leads back into the first line so the video loops (never use the `fadeout` fx).
23. No outro and no "like and subscribe" (in the video or the caption).
24. Type B episodes may end on a cliffhanger (then the cliffhanger replaces the loop line). Type A never does.

**Title and cover**
25. Title under 50 characters, built around the hook.
26. Each video gets a different cover colour scheme (`--accent` plus a different palette in the thumbnail
    art prompt; check the Cover colours column in `episodes/LOG.md` so none repeats).
27. Type B covers always show Blokko clearly.

**Still applies:** about 200–300 words (60–90 s; Liam reads ~3.3 words/s; story sets the length, owner Dec 17), Liam's voice for every video, never repeat a premise or twist
from `episodes/LOG.md`. Write `episodes/epNN/script.txt`; mark the idea used in `IDEAS.md` / `HOOKS.md`.
Then send it to the **Story Manager** (section 0) before spending any credits.

## 3. Audio

```bash
pip install -q opencv-python-headless scipy
pipeline/audio.sh episodes/epNN
```
Output: `narration.mp3`, `words.json`, `audio_mix.mp3`. Duration 55–90 s (owner, Dec 17); if over, trim or
extend the script once and rerun (this is the 1 allowed TTS redo).

**Music (owner rule, Dec 16): EVERY episode uses "Numbers", the owner's original song, from start
to finish. Never the piano, never alternate, never switch halfway.** (The owner rejected the piano.) **The owner picks the music.** Never choose,
generate or swap in a different song on your own; keep "Numbers" until the owner names a new one.
Music must be clearly audible and
energetic, a bit louder than a normal background bed, but the voice must always stay easy to understand.
```bash
pipeline/mix.sh episodes/epNN        # always "Numbers", sets the levels
```
This overwrites `audio_mix.mp3`. "Numbers" lives at `assets/music/private/numbers.mp3`, which is
git-ignored (copyrighted, the repo is public). If it is missing, `mix.sh` copies it from the owner's upload in
`/root/.claude/uploads/` if that is there; otherwise it **stops with an error** (no piano fallback). Then HOLD
the audio step and tell the owner to re-upload the song. Never generate or swap in other music.

## 4. Visuals (~22 images + 5–7 clips)

Character references are already uploaded to Higgsfield (reuse these media IDs, no re-upload needed):

| Character | File | Higgsfield media_id or job_id (both work as `image_references`) |
|---|---|---|
| **Blokko (USE THIS: original, skin-tone, ep02 look)** | `assets/characters/kid.jpg` | `be51d10a-aac7-4717-b570-b19c80aa427b` |
| Yellow Blokko (REJECTED by owner Dec 17: looks LEGO, never use) | `assets/characters/blokko_yellow.png` | job `8bd2ba9c-8db6-4e6f-8d8a-fee3c04bec4c` |
| **Mia** (Blokko's little sister: pigtails, yellow scarf, purple tee) | `assets/characters/mia.png` | job `d501e55c-768d-48fd-a8a4-06cada58c85c` |
| **Tim** (bully: black hair, white shirt, brown suspenders, name badge) | `assets/characters/tim.png` | job `0453e386-275f-42d0-add5-03e0bba6e7f6` |
| Kai (ep03 hero) | `assets/characters/kai.png` | job `54e94523-e961-49d0-8ccb-993c65eabc15` (ep02/03 look, OK to reuse) |
| Leo Abbott (ep06 hero) | `assets/characters/leo.png` | job `3625a10c-9297-492d-b6e0-bceea3b0b93c` (lime-green power-button hoodie, curly dark hair) |
| Zack Zimmerman (ep06 bully) | `assets/characters/zack.png` | job `d356839f-b071-49d7-ad0d-03c95a5dc2d1` (spiky blond hair, red/gold track jacket) |
| Leo's dad (ep06) | `assets/characters/leo_dad.png` | job `bf219e95-0aa6-43ca-977a-02c84896eda4` (glasses, beard, green overalls, tool belt) |
| Nova, Theo (ep04) | `assets/characters/nova.png`, `theo.png` | jobs `13e1cbb0-aedc-4972-bdcb-41c9f3b7e445`, `473a6867-a9c9-4dfc-80a3-979211e3fa4e` (LEGO-ish, retired) |
| Rex (old style, retired) | `assets/characters/rex.jpg` | `f28120e4-8d27-4e53-8795-3a038bd7657f` |
| Old sister (retired: NOT Mia, wrong style) | `assets/characters/sister.jpg` | `2e06bfa5-3d08-4b0f-bb25-7f7ceadf7cd3` |

If an ID stops working, re-upload: `media_upload` → curl PUT (headers `Content-Type` and
`If-None-Match: *`) → `media_confirm`, and update this table. New recurring characters: generate a
reference once, save it in `assets/characters/`, upload it and add it here.

1. Plan **25–30 shots** from `words.json` timings: **1.5–4 s each**, cut on sentence starts, and never the
   same image or clip on screen for more than 4 s in a row. Use ~22 images. A clip can be reused across
   2–3 non-adjacent shots via the offset field. Mark which 5–7 beats get motion: the opening, the re-hooks,
   the climax, the ending. Run `python3 pipeline/check_pacing.py episodes/epNN`, then **Visual Manager A**.
2. Generate the scene images in **two** `generate_image_batch` calls (max 12 per call): model `auto`, aspect ratio 9:16,
   `medias: [{value: <character media_id>, role: "image_references"}]` for each recurring character in the
   shot (none for scenes without them). Prompt rules:
   - Start with "The exact same blocky toy avatar from the reference image (describe outfit) …".
   - **Look: the ep02 look (owner rule, Dec 17).** ep02 (snail) is the reference: blocky toy avatars with
     NORMAL skin tones, expressive faces with eyebrows, colourful blocky worlds. **Never yellow skin**: the
     owner rejected yellow avatars twice as "LEGO" ("I told you don't make it look like lego", "Nooo it's
     yellow", "like how we had it before"). Attach `kid.jpg` (be51d10a…) even to shots without Blokko, as
     the style reference for crowds, kings and giants. Put this in every prompt:
     "All characters are blocky toy avatars like the reference image: natural skin tone (not yellow), simple
     friendly printed faces with eyebrows. Vertical composition." Visual Manager B rejects any yellow-skinned
     or LEGO-looking shot (studs, C-claw hands).
   - End with "Glossy high-quality 3D game render, cinematic lighting, vivid colors. No text, no logos."
   - For an expression change on the same shot, pass that shot's image job as a reference with
     "Keep this exact scene … only change: the face now shows …".
3. `jobs_wait` (timeout ≤ 15 s per call, repeat until done; give up on a job after ~10 minutes). Download
   each result URL to `episodes/epNN/images/<shot>.png` right away with curl. Keep each image's **job_id**
   in `episodes/epNN/jobs.json` (`{"shot_name": "job_id"}`): clips need it.
4. Make a contact sheet and check it yourself: same character design across shots, no text or logos
   (shoes and shirts too), story readable from images alone. At most 2 image redos total.

## 4c. Look and life (owner rules, Dec 17 afternoon) — READ BEFORE PLANNING SHOTS
- **STORYBOARD GATE before any animation credits (owner, Dec 17: "that was a big slip… we don't want
  anything like that again").** After the scene images and narration: `python3 pipeline/storyboard.py
  episodes/epNN` prints every narration line under its picture. Hype Editor + Art Manager check that each
  line matches its picture, in order. A mismatch is fixed by changing the line (free) or remaking that one
  image (1 credit). No clip is ordered until the storyboard says PASS. (It would have caught ep08's unibrow line.)
- **LOOK = PURE ROBLOX, the default for every episode (owner, Dec 17 evening).** "Make it as Robloxy as
  we can." Overrides the older "ep02 look" and look C notes below and in §2. End every image prompt with:
  "Real Roblox in-game screenshot: classic blocky R6 avatars like the references, flat drawn-on Roblox face decals, natural skin tones, smooth Roblox plastic, simple Roblox map, default Roblox lighting. 9:16. Not cinematic, not Pixar, not LEGO, no studs, no fingers, no yellow skin, no text, no logos, no blood."
  Every prompt with a character also adds (owner, Dec 17: "the arms need to be a lot bigger"): "Classic
  Roblox R6 bodies: BIG wide rectangular block arms, each as wide as a leg and as long as the torso, square
  torso, flat blocky hands with no fingers; point with the whole arm." Hero ref: f1696a3b… (v2, bigger arms).
  Night/horror scenes add: "Spooky night: dark blue-purple palette, light fog, moonlight, still clearly lit."
  Look C (cinematic/Pixar-ish) is parked; ep08 is the last one; maybe a test later once the channel picks up.
- **FULLY ANIMATED, Grok Video Lite (owner approved Dec 17, from ep07).** Every shot is a real AI clip:
  model `grok_video_v15_lite`, 720p, duration 5, 9:16, role `start_image` = the shot's image job_id
  (5 credits per clip). ~22 clips for 65 s (~3 s per shot, 4–5 cuts per 10 s). Max 2 calm stills
  (≤ 2.5 s each). Wan (`happy_wan`) only for the opening shot if it beats Grok in the pilot.
  Budget for 65 s: ~22 images + ~110 clips + 5 refs/thumb + 10 spare ≈ 152 (cap 160).
- **Pilot first, every new episode type until proven:** submit 3 Grok clips (the opening action, a
  two-character shot with hands, the hero close-up vs his reference). If 2+ pass (motion ≥ 20, on-model,
  no broken hands/faces) batch the rest in Grok. Else fall back to the old setup (Wan for the first 15 s
  and the action beats, stills + face swaps). A failed clip becomes its still + face swaps; no auto-retry.
- A hero action at least every 5 s (no passive stretch: ep03 lost viewers at ~50 s).
- **No fake motion on stills** (owner, Dec 17): no 2.5D parallax / depth-warp, no auto effects that
  stretch or bend our images. It made the quality look cheap. Movement comes from real AI clips only.

**1. Roblox, like ep02 and ep03 — not LEGO.** The owner: "episodes 2 and 3 were more like Roblox-looking…
let's stay to the Roblox theme." What made ep02/03 Roblox and ep05 feel LEGO:
- ep02/03: **modern Roblox avatars** with real hair accessories (spiky, ponytails, white hair), modern
  clothes (hoodies, track suits, bomber jackets, cargo pants, sneakers), **big expressive cartoon faces**
  (angry eyebrows, open mouths, tears), worlds that look like a **Roblox game map** (school, town, voxel
  trees, obby mountains, neon).
- ep05: medieval castle, knights in plate armour, a king, cobblestones = a LEGO Castle set; calm dot-eye faces.
- So: worlds are Roblox game maps (even fantasy ones: "a Roblox castle roleplay map", bright, blocky
  parts, voxel trees), side characters are Roblox avatars in modern or costume-shop outfits (a guard is
  a big avatar in a simple guard costume, not a plate-armour knight figure). Every prompt says
  "modern Roblox avatar style like ep02, expressive cartoon face". Never: plate armour knights,
  cobblestone LEGO towns, minifigure hands, studs, yellow skin.

**2. Nothing sits still.** "They get mad, or they're confused, like their face switches around… We
could keep them still for very boring scenes, but that's about it."
- **First 15 s: every shot is its own clip** (no stills, no reusing the same clip twice). The opening
  check measures ALL of 0–15 s, not just second one.
- After 15 s: every action line (slam, fall, run, grab, explode, scream…) gets a clip.
- **Every still with a character gets face swaps:** generate 1–2 variants of the same image with a
  different expression (pass the base image's job_id as reference: "Keep this exact image, same pose,
  same scene, same camera. Only change the face: now FURIOUS / CONFUSED / SHOCKED / CRYING / SMUG.").
  ≈ 1 credit each. In shots.json cut between base and variant on the word that changes the feeling,
  keeping the camera move continuous (variant shot starts at the zoom the base shot ended on).
  A still with a character never holds the same face more than ~1.5 s.
- Only truly calm shots (an empty hallway, a sign) may be plain stills, max 2.5 s.
- Clip prompts: full-body action + camera moving with it; never "slowly leans", "gentle push-in" alone.
- Visual Manager B scores the motion of EVERY clip (same method as the opening score); a clip under 20
  is replaced by its still + face swaps, not regenerated.

## 4b. Motion clips (the characters move)

**Owner rules (Dec 16–17): movement, but smooth and clean.** 11–13 clips: every shot of the first 15 s,
then every action beat (sec. 4c); every other image moves with a slow eased camera move. Clip prompts ask for BIG, clear actions
(jumping, running, pointing, gasping, things exploding, cracking, flying) plus ONE smooth camera move
(push-in or slow track; the opening clip may rush in). No shaky handheld. One or two actions per clip.

1. Animate the approved images of the motion beats in **one** `generate_video_batch` call: model
   `happy_wan`, resolution 720p, duration 5, aspect 9:16, `generate_audio: false`,
   `medias: [{value: <scene image job_id>, role: "start_image"}]`. Quote first with `estimate_video_cost`.
2. Prompt = **one or two simple, clear actions** in toy-avatar style, e.g. "The blocky toy kid waves both
   arms in excitement, then jumps once. His printed face switches to a big open-mouth smile. Stiff,
   bouncy, stylized toy-game animation, camera mostly still." Good actions: waving, pointing, walking
   toward camera, falling over, jumping, turning head, shaking, hugging, mouth opening (talking/shouting),
   crying, running. One smooth camera move at most. No new characters appearing.
3. `jobs_wait`, then download each clip immediately to `episodes/epNN/images/<shot_name>.mp4` (same name
   as its still). The renderer automatically plays the clip for any shot whose image has an `.mp4` next to it.
4. Visual Manager B also covers clips: character stays recognizable, no melting/morphing faces, no text.
   Any shot whose image has an `.mp4` plays the clip (from the offset, else 0), so reuse clips freely across shots.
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
4. **Art Manager B**, Operations pre-check, then the **Studio Director's final review** (section 0): `check_assets.py` passes (every paid clip in the cut), duration 60–70 s, every shot a real clip (max 2 calm stills ≤ 2.5 s), captions in sync, every
   beat has a matching image, no black frames, metadata ready. One fix round each.

## 6. Thumbnail (every episode)

1. Generate **one** thumbnail art image (≈ 2.5 credits) with Higgsfield `generate_image` (model `auto`, 9:16,
   the hero's media_id as `image_references`):
   the hero big, centered and close to camera with an **exaggerated** expression (shocked, terrified,
   amazed), the episode's key prop or power around them, background "explosive bright radial sunburst
   of saturated colors, sparkles, comic-style energy bursts", "empty clean space in the top third for a
   title", "hyper-saturated colors, high contrast, punchy cartoon 3D game render. No text, no letters, no logos."
2. Add the graphics:
   `python3 pipeline/thumbnail.py ART.png episodes/epNN/thumbnail.jpg --title "2-5 WORD HOOK" --sticker "1-3 WORD TWIST TEASE"`
   (optional `--arrow X,Y` pointing at something surprising, `--accent "#hex"` sticker colour,
   `--sticker-at X,Y --sticker-scale 0.7` to move the sticker off the key prop: never cover the face or the prop).
   Title = the setup ("EVERYONE GOT POWERS…"), sticker = the twist tease ("EXCEPT ME!"). Never spoil the ending.
3. Visual Manager B checks it: readable at phone-thumbnail size, face not covered, no logos.
4. Commit `thumbnail.jpg` (it's small) and send it to the owner with the video.

## 7. Title, caption, hashtags

Write `episodes/epNN/metadata.md`:
- **Emojis (owner rule, Dec 17): the title AND the caption each include at least one emoji** that fits
  the story (🪞 mirror, 🔥 power, 😱 shock, 👀 mystery, ⚡ energy). Title: 1–2 emojis, ideally at the end;
  they count toward the 50 characters. Caption: 1–3 emojis. Never a wall of emojis.
- **Title**: rule 25 in section 2 (under 50 chars, built around the hook; never "Part 1/2").
- **Caption** (1–2 short lines that tease the twist without spoiling it, no "like/subscribe/follow" line; Type B Part 1 may end with "Part 2 is coming 👀"; never "Part 1").
- **Hashtags**: 3 in the caption + up to 12 total, mixing broad and niche, e.g.
  `#shorts #roblox #robloxstory #blokko #animation #storytime` plus 3–5 specific to the episode.

## 8. Deliver

0. Shorts tip for the owner: in the YouTube app, pick a custom thumbnail for the Short with `thumbnail.jpg`, or use it as the cover for TikTok/Reels.
1. Before the Director's APPROVE: append the episode to `episodes/LOG.md` (number, date, title, world rule,
   twist, cover colours), update `ledger.csv`, and for Blokko episodes the `BLOKKO_SERIES.md` table.
2. Commit **only** text files and the thumbnail (script, shots.json, words.json, jobs.json, metadata.md, thumbnail.jpg, LOG.md, IDEAS.md, HOOKS.md,
   BLOKKO_SERIES.md, ledger.csv).
   Images and mp4/mp3 files are git-ignored. Push to the branch named in the scheduled task.
3. Send `final.mp4`, `thumbnail.jpg` and `metadata.md` to the owner with SendUserFile, and finish with a short report:
   the Studio Director's daily report (with the Director's call) (title, type, duration, clips, hit-point score, opening motion score,
   cover colours, credits spent and left, days of credits left at this pace, anything flagged).
4. Do not post to YouTube. The owner reviews and uploads.

Music note: see section 3. "Numbers" may get a Content ID claim (the owner knows and chose it).
