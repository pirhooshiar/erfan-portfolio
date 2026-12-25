# Lessons (the studio's memory)

Each lesson: **rule**, then source and date, then the check that enforces it (if any). Agents read
their department's section and "Whole studio" before they start. Managers add lessons; only the
owner or the Director's weekly review removes one.

## Whole studio
- **Never go back and forth on an answer.** One answer, with evidence; change it only on new data and
  say what changed. *(owner, Dec 17, post-time mix-up)*
- **Owner corrections are permanent rules** and go here the same hour. *(owner, Dec 17)*
- **Tell the owner when they are wrong**, with the number that shows it. Agreeing to be nice wastes
  their money. *(owner, Dec 17: "Don't just agree with me")*

## Writers' Room
- **Comments and shares: "a little controversial", the safe way (owner ask + panel, Dec 18).** Data: the only two-sided ending ("A or a Z?") got 5 comments on 86 views (about 58 per 1k). Open questions ("Which pet would YOU get?") got about 2 per 1k, and no question got 0–1. That's a small sample, so test it.
  Rules:
  - End the story on a **debatable call** said in the narrator's voice (e.g. ep08: "I still haven't decided if that's enough."). Never say "comment below".
  - The pinned comment asks the **same two-sided question**, answerable in 1–3 words or one emoji (🧁 / 🔒), and the title and caption point at it too.
  - Give the hero one call half the viewers would make differently, and give the villain a point.
  - Use GOAT or rule debates (VAR, Ronaldo vs Messi) as side questions.
  - The owner replies to the first 10 comments within the hour, kindly arguing the other side, and posts a +24 h "Team 🧁 is winning 62–38" update.
  - Spicy, never mean: argue about characters, rules and calls only. Never real people, looks, families, politics, religion or nationality. No unlock-bait, fake accounts, giveaways, unsafe dares or personal info.
  - Full list: `studio/scripts/2026-12-18/reedits/panel/comment_share_analyst.json` and `production_analyst.json`. *(owner + panel)*
- **Discover the weakness at the climax (owner, Dec 18, VAR review).** Never explain a rule, catch or weakness early "so
  it makes sense later"; reveal it when it's used. A clue shown as an odd detail is fine (ep07's tucked-in blanket);
  dramatic irony is fine. Also: no line contradicts the line before it, and the hero's entry line must be strong.
  The panel's "state the rule where it's planted" note (soccer verdict) caused the VAR problem; it's withdrawn.
  Enforced by the panel's story rules (`managers/script_factory.md`). *(owner)*
- **What actually keeps viewers (scoreboard data, Dec 18):** across 72 blind ratings, "I'd watch to the end" followed
  **clarity (+0.75)** and **makes sense (+0.71)**, then tell-a-friend and hook (+0.59). Jokes +0.22, villain −0.02.
  Write for FLOW first: one clear rule, every beat causes the next, nothing a kid can't follow. Jokes are seasoning. *(data)*
- **Don't force the Rulemaker (or any recurring villain) into a story that doesn't need him (Dec 18).** The ep01 remake with
  the Rulemaker bolted on scored 6.47 vs the original's 7.0; all 6 panelists swiped at his first line ("two competing
  mechanics, a random pen guy"). One rule, one problem. The rival's "call someone mom" hit has almost no villain
  (4.5) and still scores 7.4 on heart and twist. *(data)*
- **Advertiser-safe, not babyish** (owner, Dec 18: "don't make it super kid-friendly… just make sure it doesn't swear… beep it out… we don't want to get demonetized… don't make it dumb"). Real stakes, scares and sadness are in; swearing (beep it), gore and anything that gets the video demonetized are out. *(owner)*
- **Our panel was grading the wrong things (blind test, Dec 18).** Mixed blind with our scripts, the rival's 11M–15M-view
  hits scored 6.47 vs our 7.22. The rubric rewarded jokes, villains and production fit, and had no score for
  **heart** or **a premise you'd tell a friend about**, which is what the rival wins on. Rubric v2 adds both, plus rival
  anchors in every round. Don't chase panel decimals under ~0.4; that's noise. *(data)*
- **Pace comes from the voice too (Dec 17 voice note test).** At speed 1.1, with a blank line after every line,
  Liam ran ~3.2 words/s and the parts came out 107–121 s. At speed **1.2 (now the `audio.sh` default)** with
  blank lines dropped: 3.6–4.1 words/s, 91–100 s, the rival's pace. Write flowing lines, not 3-word fragments. *(data)*
- **Owner, Dec 17 night: series + two lanes.** Good long ideas become 2–3 part series with a "Part 2… tomorrow"
  ending. Blokko = horror mystery (a forbidden house, friends knock, monsters, a friend taken to another dimension).
  The other lane is dumb-funny stories that make no sense on purpose, with kid-meme energy. *(owner)*
- **The rival's engine (Story Researcher, Dec 17, from 5 transcripts with 11M–15M views):** rule + 3 joke examples →
  the catch → "everyone except [hero]" → try/fail ladder → heart person → the fall → the catch pays off + a callback →
  the rule flipped in the last line. ~4 words/s, ~7-word sentences, 600+ words, 2:30–2:50. Ours: 3.0–3.2 words/s,
  200–290 words. Use `managers/writers_engine.md`. *(data)*
- **Stop defaulting to the school bully (owner, Dec 17 evening): "the school bully is overdone… don't be
  so one-dimensional… bring an evil guy."** In each Script Factory round of 10, at most 1 school-bully
  villain. Rotate villain types: a greedy mayor, a rogue robot or AI, a hacker who rewrites the rules,
  a witch or wizard, a sneaky shopkeeper, a monster with a rule, a pirate or space captain, a cursed toy,
  a copy of someone you love, the hero's own clone, the weather itself, a rival family. Plus a recurring
  main villain across episodes (see `studio/strategy/main_villain.md`). Every villain wants something
  specific, so the stakes are clear. *(owner)*
- **Use what kids are playing now (owner, Dec 17).** 3 of every 10 factory scripts are built on a current
  Roblox trend from `studio/research/roblox_trends.md` (the mechanic or feeling, never a game's name or
  characters). *(owner)*
- **The opening must match the picture, in order (owner, Dec 17: "the unibrow part makes no sense… the
  beginning is shit").** ep08 said "woke up with a unibrow" over a shot with no unibrow, before the viewer
  knew he had swapped. State the rule plainly first ("on your birthday, you swap bodies with another
  kid"), then show what the hero sees, in the order the clips show it. Never reference a detail the
  picture doesn't show. Hype Editor: watch the first 10 s muted, then with sound. **Enforced by the storyboard gate** (`pipeline/storyboard.py`) before any clip is ordered. *(owner)*
- **Dumb jokes kids like, all the way through (owner, Dec 17 evening).** The rival's stories are
  "jokes, dumb jokes that kids like" and they never stall. Aim for a joke or a silly picture at least
  every ~10 s, in the middle too, not only in the first 30 s (ep08 v1 stopped joking at 28 s). *(owner)*
- **KEEP IT MOVING (owner, Dec 17, top rule for the middle).** Our openings are strong, then the
  middle (~30 s to 1:10) goes dull: build-up, going back and forth, repeating, filler. Fix:
  1. The hero needs a clear stake before the middle (ep07 v2: "Nightmare Night. My last chance.").
  2. Every line must move the story forward, so a reader can't cut it without losing a plot step.
  3. No repeats ("closer. And closer.", "Breathing. The same breathing."), no "Then I remembered…"
     recaps, no rule explanations longer than one line.
  4. Middle check: read 0:30–1:10 out loud; if any line only adds mood, cut it or merge it.
  5. Keep the pace the same from start to end; the middle should feel as fast as the hook.
  *(owner, Dec 17; ep07 narration rewritten 87.7 s → 83.3 s, visuals kept)*
- **Hide the call to action in the story.** Owner (Dec 17): "The whole video's purpose needs to be a
  reason for them to do something… through emotion, connection, a reward, a challenge, a part two… not
  just because they've been asked to." One action per video, chosen before writing; the last line triggers
  it; never say like/subscribe/comment/follow. Evidence: both fastest-growing rivals end this way
  (studio/research/rival_storytelling.md). *(owner, Dec 17)*
- **Lean into superpowers + horror.** Owner (Dec 17): "scary and horror does really well… let's go a
  little bit more horror-themed." ep03 (shadow) was our spookiest and one of our two best. Guardrails:
  spooky and suspenseful, never gory. Monsters, haunted places, creepy rules, dark-but-lit scenes, one
  jump-scare-style reveal. NO blood, gore, injury close-ups, death of kids, real-world violence or weapons
  used on people. The hero always wins or escapes with his power; the scare stays fun, not traumatic. *(owner, Dec 17)*
- **Get to the main conflict faster.** Owner: "In future story Shorts, try trimming a few seconds of
  setup so you get to the main conflict (like Zack breaking the Power Tower) even faster." Check: after
  the hook line, at most 2 short setup lines; the main conflict is on screen by ~8–10 s (check the timed
  script). *(owner, Dec 17, about ep06)*
- Short hooky lines (≤ 12 words), boy lead, the story must make sense. *(owner)*
- Never a passive list of chaos in the middle: ep03 lost viewers at 44–56 s there. Keep the hero
  acting every 5 s. *(data, Dec 17 report)*
- No "Part 1" anywhere; Part 1 ends with "Part two is coming." *(owner)*
- Character names are spelled one way, set in the script and used everywhere (Zack, not Zach).
  *(ep06 caption bug, Dec 17)*

## Art
- **DEFAULT LOOK = PURE ROBLOX (owner, Dec 17 evening, after seeing the horror ep07):** "I like this
  visualization more. Make it as Robloxy as we can… the Pixar thing is a whole other genre." Every
  episode uses the ep07 horror look: real Roblox in-game screenshot, R6 avatars, flat decal faces,
  simple Roblox maps, default Roblox lighting (night scenes add fog + moonlight). End every image
  prompt with the style line in PRODUCTION §4c. Refs: `episodes/ep07/jobs.json` REF_hero / REF_jax /
  REF_monster. Grok Lite keeps this look on-model (34/34 clips, Dec 17).
- **BIG BLOCKY ARMS (owner, Dec 17 evening): "the arms need to be a lot bigger."** Real Roblox R6:
  each arm is a wide rectangular block, as wide as a leg and as long as the torso; hands are flat
  blocks with no fingers. Even pointing is done with the whole arm, never a finger. Our scenes drift
  to thinner arms and finger-pointing; rival frames (Bloxy) show huge block arms. Use the hero ref
  v2 (job f1696a3b-fb2e-4398-99bf-849c59a7a3bf) and put the arm line in every prompt (PRODUCTION §4c).
  Test Dec 17: v2 arms are clearly wider than the ep07 scenes, still a bit slimmer than the rival's. *(owner)*
- Look C ("Roblox + cinematic", Pixar-ish light) is **parked**: ep08 (birthday swap) is the last one.
  The owner may test it again later, once the channel picks up; not before. *(owner, Dec 17)*
- Modern Roblox look of ep02/ep03 with **natural skin tones. Never yellow skin. Never LEGO** (studs,
  claw hands, knights, castle sets). *(owner, repeated many times; Dec 17 "yellow is Lego, man")*
- Frame 1 is bright, faces to camera, the world's rule visible. ep04 (dark, backs to camera, text
  block) got 27 views. *(data, Dec 17)*
- Thumbnail stickers never cover a face. *(ep06, Dec 17)*

## Animation
- **Pure Roblox horror look works on Grok Lite:** 34/34 clips came back on-model, none blocked
  (night fog + friendly monster, no violence). Start the first clip at the moment it moves most:
  s01 eyes scored 15.3 at offset 0 and 29.8 at offset 0.8. Score offsets before rendering. *(ep07 horror, Dec 17)*
- **Order clips by shot length:** Grok Lite 3 s = 3 credits, 5 s = 5 credits. Most shots are 1.5–3 s, so 3 s clips cut ~40% of clip cost. The art style doesn't change the price; the number of generations does. *(Dec 17, owner asked about cost)*
- **Animate the reaction, not the shove.** Clip prompts showing kids pushing a kid into a locker get
  safety-blocked (birthday swap, now ep08, s11). Show laughing, a swinging door, the aftermath. *(birthday swap ep08, Dec 17)*
- **No hand-only close-ups.** They come out with human fingers; use medium shots with "mitten hands,
  no fingers". *(birthday swap ep08, Dec 17)*
- **Put the references in the video model, not only the still.** Kling 3.0 Omni multi-shot (std) takes 7 character refs and up to 6 cuts for 1 credit/s, the same as Grok Lite, and needs no stills; test it before planning shots as single clips again (Test A, ANIMATION_PLAYBOOK). *(R&D scan, Dec 18)*
- **Every clip we pay for plays in the final cut**, at the moment the narration describes it.
  A test clip is not a test: if it passes, it replaces the still. *(owner, Dec 17, Zack laugh;
  enforced by `pipeline/check_assets.py`)*
- No fake motion on stills (2.5D parallax): "quality dropped". *(owner, Dec 17)*
- Fully animated from ep07: Grok Video Lite, max 2 calm stills ≤ 2.5 s, pilot 3 clips first.
  *(owner, Dec 17)*
- Never auto-retry a failed generation. *(owner)*
- Cut each clip to its best moment for the line (the laugh lands on "laughs so hard he cries"
  with the tears, not before). *(Dec 17)*

- **Mouths stay still by default (owner, Dec 22, after Gold Door).** Use expression faces instead: smile, mad, scared, crying, shocked. Animate the mouth only a few times per video: on the big, important lines (the heart-to-heart, a scream, a serious reveal) and now and then on a punch-in/zoom close-up, for variety. Not on every line. Lip-flap on every line costs fix-up time and looks busy. Put that time into the sets instead.
- **Keep space between characters (owner, Dec 22).** Two-shots and crowds must not overlap or intertwine; arms, hair and bodies don't touch or cross unless it's a hug. Leave at least a body-width gap, and check every two-shot in the contact sheet. Even small overlaps read as glitches.
- **More detail in the places, built by reuse (owner, Dec 22).** Mix and match: reuse earlier sets (Brightville streets, the Gold Door square, the sky city, bedrooms, the Small Box town and mountain) and dress them up with new props, color and lights instead of building every place from scratch. Spend the saved time on city detail (signs without text, windows, lamps, plants, people in the background).

## Glitch log (Blender / Three.js renders)
Every glitch the owner or QC finds goes here the same day: **glitch, cause, fix rule**, and the check that now catches
it. Before every render: `python3 render/qc_check.py render/shots/<episode>` (run from `roblox-shorts/`, or
`python3 qc_check.py shots/<episode>` from `render/`), fix every ERROR. After every episode: add new glitches here AND as a rule in
`render/qc_rules.json` (how-to at the top of `render/qc_check.py`). Motion polish (`web/motion.js`, on by default)
fixes the motion side automatically.

| Glitch | Cause | Fix rule | Check |
|---|---|---|---|
| Characters walk through benches and props (Part 1 v4, Dec 21; dad out of the car in House x1b) | move keys drawn straight across the set; actor spawned at the car's position | Route walks around furniture (benches out of walking lanes); start an actor beside a vehicle, not inside it | `walk_through`, `actor_in_geometry` |
| Camera inside walls | camera key placed behind/inside set geometry, or a set part between camera and face | Keep the lens 0.5+ studs from any surface; `setStrip` the part or move the key | `cam_inside_mesh`, `cam_too_close`, `face_blocked` |
| Overlapping / intertwined bodies (owner, Dec 22) | two-shots and line-ups placed less than a body-width apart (R6 + arms is ~4 studs wide) | Leave a body-width gap (about 2.5 studs between roots side by side, more with arms out); touching only in a marked hug: `"qc": {"hug": [[a, b]]}` | `actor_overlap` |
| Headphones looked glitchy (Kai, owner) | neck headphones clip through the collar/torso when the head turns | Cast versions have no neck headphones; never use the core `kai`/`niko` assets | pattern `headphones_core_kai` |
| Mouths moving constantly (owner, Dec 22) | lip-flap on every line, crowd `talk: true` | Mouths still by default; talk on at most ~6 shots per episode (big lines, a few zoom close-ups) | pattern `mouth_budget`, `crowd_lip_flap`, `talk_constant` |
| Megaphone floating instead of gripped (Honey hb01-hb03) | megaphone placed as a free prop at a world point next to the hand; the arm moves, the prop doesn't | Hand props are attached to the hand: actor `"props": [{"asset", "on": "RightArm"}]` or prop `"hold": "kai.RightArm"`; polish auto-attaches a grip prop left at a hand | `prop_not_held`, `prop_in_body`, polish `snap` |
| Characters seen from behind (Honey hq01 Kai's head filling the foreground, hm01, sbx a01/c02/d08) | camera placed behind the hero, or the hero turned to face someone off-axis | The main face stays within ~60 deg of the camera on every emotional or spoken beat; over-the-shoulder heads stay small and to one side | `face_back`, `back_of_head_fg` |
| Blank or empty shots | the edit cuts to a shot with no shot JSON / failed render; camera aimed at sky | Every edit entry has a shot; frames are not mostly sky or flat colour | `edit_missing_shot`, `empty_frame`, `probe_failed` |
| Renders stalling partway (owner's PC) | a Blender job hangs (no crash, so the old retry never fired) | `eevee_parallel.py` kills a job that writes no new frame for `--stall` s (600, 3x for the first frame) and resumes it at the first missing frame | watchdog in `eevee_parallel.py` |
| Tiny faces on emotional lines | wide shots on the heart lines | Push in: the main head at least ~8% of frame height on emotional or spoken beats | `face_tiny` |
| Shots too dark on a phone | night looks without practical lights near faces | Raise `lightScale` / exposure, add a point light near the faces | `too_dark` |
| Shots under 0.5 s | over-cut edit | Merge with a neighbour | `too_short` |
| Feet sliding, floating or sinking | `"gait": false` on a moving actor; y not set to the floor height (rugs, roofs, upstairs windows) | Let the walk cycle drive moving actors; set y to the floor under them | `glide`, `foot_slide`, `foot_float`, `foot_sink` |
| Robotic starts and stops | `"ease": "linear"` keys | No linear keys inside a shot (polish eases them automatically) | patterns `linear_move`, `linear_camera`, polish `ease` |
| Feet skate at the start of a walk (polish test, Dec 22) | the `walk` pose's own leg swing runs at full strength while the actor is still standing | The gait cycle owns walking legs; a walk pose standing still doesn't swing its legs (polish) | `foot_slide`, `qa_motion.js` |
| Movement not Roblox-like (owner, Dec 22: "more natural, like how Roblox characters move") | small arm swing, nodding head, no squash on jumps, frozen talkers | Roblox set in polish: bouncy walk arms with a level head, run pump, held weight shifts, jump crouch/stretch/hang/squash, talk beat gestures, idle glances, emotes | polish `roblox`, `talkGestures`, `lookAround` |
| Walls, doors and sky switching colour between shots of one place (owner, Dec 22: "a door that keeps switching colours") | look preset flipped for 1-2 shots inside a run (ggd square sunny/golden, honey woods night/storm); the same door lamp at a new intensity every shot (ggd gold door 8..96); per-shot hero lights relighting the set (sbx d02-d04 floor); new crowd seed every shot | Same place = same look, lamp levels and extras: `python3 render/continuity.py render/shots/<ep> --write` before the render; hero lights are `"accent": true` (Eevee lights actors + props only); a real time jump gets `"cont": {"break": true}` | `continuity_look`, `continuity_lights`, `continuity_grade`, `continuity_extras` |
| Picture slowly late on the voice, cuts after the word, ending chopped (all edits so far) | edit.py trimmed each shot to `dur` seconds; 0.8334 s keeps 26 frames, so ~30 extra frames built up over an episode | edit.py cuts on whole frames, rounded on the running time (drift < half a frame) | edit.py itself |
| Fixed shot re-rendered with the OLD motion (House fix list, Dec 22: caught before the render) | `eevee_parallel.py` reuses `out/bake/<shot>` unless its frame range or look changed; a JSON edit (new positions) does not make the bake stale | A re-render of edited shots deletes `out/bake/<shot>` + the old frames and passes `--rebake` (see `out_templates/start_house_fix.ps1`); already-rendered episodes also get `"polish": false` on the re-rendered shots | start script |
| One-frame white flash mid-shot (sbx j01, a snowflake at the lens) and a foreign last frame in most shot MP4s (= next shot's first frame) | FX quads drifting through the camera; shot MP4s assembled one frame long | Eevee skips FX quads at the lens; edit.py never shows a shot's last frame; check rendered shots with `qc_check.py shots/<ep> --media out/<ep>` | `flash_frame`, `foreign_last_frame`, `frozen` |

## Sound & Edit
- **No hook card.** Captions reveal "in this world" alone, then the rule word by word (how Shadow and Snail opened). Leave `hook` out of shots.json. *(owner, Dec 17, 2 PM)*
- "Numbers" the whole video, never switched. *(owner)*
- The hook card shows the whole "In this world, ___" line; never drop words. *(ep06 bug, fixed in
  render.py)*

## Packaging
- Titles start "In This World, …": all 3 videos with real views do. *(data, Dec 17)*
- Under 50 characters, emojis, new colour scheme each time. *(owner + LOG.md)*

- **Higgsfield thumbnails must look like Roblox, not LEGO (owner, Dec 22).** Use our own render frames as the style reference, and prompt for Roblox avatars: smooth matte plastic, simple blocky R15 bodies, flat 2D decal faces, Roblox Studio lighting. No LEGO minifigure look (no claw/C-shaped hands, no studs, no glossy toy plastic, no pale "white LEGO" skin). Never put the code on the thumbnail.

## Audience & Growth
- **Length isn't the problem, stalling is (owner read of the stats, Dec 17 evening).** Our two big
  ones (Shadow, Snail) kept 70–80% of viewers past the opening, then lost ~40% after 30–40 s, where
  the story stalls. The rival's 2:30 stories keep people because they keep moving, with dumb jokes kids
  like. So up to ~90 s is fine; every second after 0:30 has to earn its place (Hype Editor, check_story.py).
  Possible second cause: characters changing look between shots (keep refs locked). *(owner)*
- **Early read, 6 Shorts (Dec 17, 2 PM ET; small sample, treat as hints):** Shadow 1,285 views / 6.3% likes,
  Snail 1,165 / 4.2%, Power-at-10 371, Lies Pt 1 260, Mirror 33, Last names (2 h old) 6. 44 subs.
  1. **The two winners never showed the whole hook at once.** Captions said "in this world" alone,
     then the rule word by word, so the viewer has to keep watching to hear it. ep04 onward show the full
     sentence as a card in second 1. *(owner spotted it)* Test: reveal it in pieces again.
  2. **Wholesome everyday magic (pets, shadows) beats dark/sad premises.** Mirror ("no future") is the worst
     at 33 views. Horror must stay fun-spooky, with a kid-wish feeling, not bleak.
  3. **Titles that start "In This World, …" did better;** Mirror's title didn't and flopped.
  4. **Part 1 of a series does mid (260):** a cliffhanger alone doesn't pull strangers in.
  5. **Shares are still 0 everywhere**: the hidden-CTA rule targets this.
- ONE post time per episode, a clock time. Current window 8:30 AM–12:30 PM ET; evenings are dead
  (Mirror, 6:43 PM, 32 views). *(Realtime 48 h, Dec 17)*
- Never post publicly, never fake accounts or viewer comments, no links or giveaways, never ask kids
  for personal info. *(owner + YouTube rules)*

- Shadow (ep03), from Studio on Dec 17: 822 engaged views, **71.3% stayed to watch / 28.7% swiped**,
  81 likes (9.9%), 22 subscribers, **0 shares**, 55 s average view of 86 s (64%). Its views flattened
  about 6 h after posting (around 3 PM on posting day) and never came back. Swiping was NOT the main
  problem. The weak numbers are shares (0) and finishing: at 86 s few people reach the end or loop it.
  Fix: 60–70 s episodes, an ending worth sharing, and a share/tag-a-friend line in the pinned comment.
  *(owner data, Dec 17)*
- "Views minus engaged views" is not the swipe rate. Read "Stayed to watch" in Studio → Engagement
  → "How viewers engaged". *(Director's mistake, Dec 17)*

## Operations
- Never commit videos or the Numbers track (the repo is public). *(owner)*
- A bug found once gets a check so it can't happen twice. *(Dec 17)*
- Animation (Dec 18): Kling never gets a packaged prop (can/box/bottle/poster) - it prints fake labels. Plain shapes only.
- Animation (Dec 18): Kling ignores gag transformations (beards growing etc.) - put sight gags in a G still. Say 'plain solid-colour ad boards' or it writes fake text.
- QC (Dec 18): check every clip at 4 fps against its LINE (ball count, body part on ball, goal visible, keeper count, fake text) with pipeline/qc_sheets.py before sending. 1 fps looks-only checks missed handballs and two keepers.
- Retention (Dec 18, ep03 first full curve + ep07 early, owner's Studio numbers; Writers' Room + Retention Analyst): (1) we lose a third of viewers by 0:30 (ep03 67.4% still watching), so the intro must hit the conflict by 8–10 s; (2) the end drops to ~35–40% instead of looping, so the last line should lead back into the first; (3) ep03 had zero shares, so the hidden CTA should more often be a share reason ("send this to the friend who…"); (4) both ep03 (85 s) and ep07 (~70 s) sit at ~63–64% average viewed, so aim for 80%+ by cutting slow lines, not by shortening. Compare ep07's 0:30 mark when its curve lands.
- Voice (Dec 18, owner caught it in ep11 at 1:12): tongue-twister lines (repeated words like "check it, VAR had to check VAR") slur at our 1.2 speed + 1.26 pitch-up. Re-record such a line alone at speed 1.0 and splice it in; check every line with repeated words by ear-proxy: Scribe re-transcribe + ~0.12 s per short word minimum.
- Naming (Dec 18, owner, ep11; updated same day): don't stick a gimmick name on the villain or his place ("Ref Rewind's booth", "rewind room" sound off). Call him "the ref" and the place "the VAR room" (owner: "say var room"). Never "ref's room". Plain real-world names over invented ones. Tip: TTS can blur "VAR room" into "VR room" at speed 1.1, so record that line at 1.0 and check it with Scribe.
- Frame Checker (Dec 19, owner caught 3 in ep13 after the look pass): watch every clip for PROP CONTINUITY, not just look rules: (1) a ball already at someone's feet plus a second ball rolling in = duplicate; prompt "exactly ONE ball" in the still AND the motion; (2) a ball "scoring" by appearing from inside a foreground net reads as a glitch: shoot goals from behind the striker toward a far goal with no net near camera; (3) story props must match the line (the shirt Tyler returns is the United one, so put the kit reference on that prop). Also: bronze statues default to realistic humans with fingers; say "a blocky Roblox avatar cast in bronze, flat square block ends, no hands" and give it blocky hair.
- Clarity (Dec 19, owner on VAR): "it gets confusing in the middle." Every turn in the middle needs its WHY said out loud in plain words: what was lost ("VAR took the goal"), what a visual gag means ("'MY BRO' = she'd stopped believing"), why the villain does it, tied back to his stated motive ("He wanted a bigger highlight"), and the hero's plan before he acts ("So if my goal went through VAR, no one could check it"). Cut side gags that interrupt the build. Shots may run longer; never make the video shorter to fix clarity. Names must survive TTS: "Ivy" didn't, "Ruby" does. Check names with Scribe.
- **Cast sheets: match style with a reference, and count the arms (owner, Dec 19, ep14).** An "anime-style" prompt drifted the hero into a detailed anime figure (thin rounded arms) next to blocky R6 cast-mates; a hugging pose gave the sister 4 arms (hoodie sleeves + hugging arms). Fix: pass an approved cast member as `image_references` with "EXACTLY the same Roblox style as the reference", keep anime touches to hair and face decal, pose arms at the sides, and Frame Checker counts arms and hands on every sheet. *(owner)*
- **Names stay simple, everyday English names (owner, Dec 19).** Anime inspiration goes in the look (hair, eyes, jackets), not the names. *(owner)*

## Dec 19: Kling multi-shot via Higgsfield (lengthen batch)
- Each `multi_prompt` cut prompt must stay under ~500 characters, or the job fails with a generic "Something went wrong" (no charge). Put the full look block once in the main `prompt`.
- Put "natural skin tones, NOT yellow, not LEGO minifigures" in EVERY cut prompt that has background extras (crowds, cafeteria, gym, mailman). The main-prompt look block alone did not stop yellow LEGO extras.
- Kling drew a pizza for "dinosaur-shaped pancake"; reuse an approved still/clip for story-critical props instead of rerolling.
- Cut boundaries drift from the requested durations: detect them with ffmpeg `select='gt(scene,0.2)'` before splicing.

## Owner rule (Dec 22): fan-art homage is fine
- The owner runs a fan-art account. Story ideas that look like or nod to famous anime/cartoon characters are fine. Build the owner's pitch as given, and don't redesign it for "originality".
- Still don't use real names, logos or exact lines from other shows.
- Owner rule (Dec 22): every title starts with "In This Town,".

## Owner rule (Dec 22): the hook frame
- Shot 1 (0–1 s) is ONE big, striking frame: the strangest or most spectacular image of the story, big and centered, held about 0.8–1 s with a slow push-in, before any setup. Then line 1.
- **Cold open on the big outcome (owner, Dec 23):** open on the craziest scene from the CLIMAX (flash-forward), then rewind to the setup. Shots 1–3 (about 0–3 s) are climax footage running under line 1 (the rule), so viewers see where it's heading and stay to find out how. Then cut (a whip or flash) back to the start.
  - Show the peak tension, NOT the answer. Don't reveal the twist or who did it (Two Giants: the kid at the lock, both giants towering, the town chanting, the countdown. Secret Role: chalk floating up and drawing a giant arrow across the street, the whole town frozen, with the target off-frame).
  - The loop still works: the last shot returns to that same climax camera.
- **First words are always "In this town" (owner, Dec 23).** The climax cold open plays under that line; the rule line comes first, never a teaser line.
- **Closer, busier, more alive (owner refs, Dec 23).** Most shots are chest-up or waist-up so the face AND the outfit show; face-only close-ups are for the biggest emotion only; wides are quick. The camera moves (low tracking, whip pans, slight handheld). Faces change with every beat. Fill the frame with props, warm lamps and background people. Make the rule visible as a glow or object on screen.

## Owner rule (Dec 22): voiceover approval first
- The owner hears and approves every story's voiceover (and the one-paragraph story) BEFORE any shot is rendered. No render starts on an unapproved voiceover.
- Honey Cup was rejected after the edit: "makes no sense". The story must be clear to a 9-year-old on one watch, with one simple rule, clear cause and effect, and no side gags that don't move the story.

## Owner rule (Dec 22): stop putting Blokko in everything
- No "I'm Blokko" line and no Blokko-as-hero by default. The narrator is "I"; the main kid gets a name and look that fit the story (cast v2). Blokko appears only if the owner asks.

## Owner reference (Dec 22): the "I'm locked in. HUSS HUSS HUSS" bit
- Narrator says "I'm locked in." then breathes "Huss. Huss. Huss." in the same voice (a workout-grunt meme). Visual: the kid doing push-ups alone while everyone else is out. Caption: "HUSS x3".
- Make Adam say it with a separate take (stability 0.4, style 0.3, speed 1.1, same pitch chain) and splice it in after the line.

## Owner rule (Dec 22): every story loops into its own first line
- The last line ends mid-thought and is completed by line 1, so viewers roll into a rewatch without noticing (Short King: "So when new kids ask me why I wear a crown, I just tell them," → "In this town, on your eleventh birthday…"). No dead air at the end.
- Escalate: each beat raises the stakes or adds a layer; no wind-down after the climax (end within ~5 s of the payoff, then the loop line).
- Engagement: one easy either/or question per video (pinned comment + a caption beat near the end, e.g. "👑 or 📏?"). No "comment to unlock", no asking kids for personal info.

## Owner decision (Dec 22): no character voices
- Tried a special-character voice for one line (House); the owner scrapped the idea. Every line stays the narrator (Adam). Don't bring it back unless asked.

## Easter eggs in every story (owner, Dec 22)
Every episode hides 3-5 Easter eggs that make kids pause, rewatch and comment. Mix:
- **Twist clue**: one background detail early that secretly gives away the twist (seen only on rewatch). Hold it 0.5-1 s, never pointed at.
- **Look-alike extra**: one background extra who looks like a famous character doing a "side quest" (fan-art homage, no logos). Top comments on hits are about these.
- **Running gag across episodes**: the same tiny hidden mascot (a gray cat with a bandaid) hides in EVERY episode. Never mentioned. Fans hunt for it.
- **Crossover**: a prop or character from another of our episodes (crown from Short King, a honey cup, the GRAAAPE teacher on a poster).
- **Freeze-frame sign**: a sign or note readable only when paused (real font, kid-safe joke).
Log every egg per episode in the shots folder as EASTER_EGGS.md. Never reveal them in the video. Pinned comment can hint: "Did anyone spot the cat? 👀"

## Owner rule (Dec 23): zero glitches
Every video gets this check BEFORE it is sent. No exceptions, even when rushing.
1. `python3 render/glitch_check.py final.mp4 --sheet out.jpg`: flashes, black frames, freezes. Look at every suspect (camera shake on punch words and intended flicker are fine).
2. `python3 render/qc_check.py render/shots/<ep> --media <rendered shots>`: fix every ERROR.
3. Look at the finished video at 2+ frames per second (contact sheets), then zoom in on anything odd. The scripts miss looks problems.
4. Captions never cover a mouth or eyes. Battle videos: `Y_CAP_FACE`. Stories: `captions.y_at` in the edit file.
5. Scribe re-transcribes the final voice and it must match the script.
Found this way on day one: caption over the mouth in close-ups (Boys vs Girls), a white frost sheet inside the fireplace that looked like a hole (House).

## Every-frame rule (owner, Dec 23)
- Check EVERY frame of a rendered scene, not samples: full-frame contact sheets at the native frame rate plus glitch_check. Anything off gets fixed and re-rendered before the owner sees it.
- Never send a picture with a known fault "to clean later". The owner found arms through each other, jagged jacket panels, floating collar pieces and beret hair in a sheet that was already sent.
- Characters are minimal: one closed jacket, no stuck-on panels, no hats on main characters, one smooth hair shape. Limbs never share a face plane.
- Before any character is shown: `turn_<look>` shots in make_titan_test.py (close-up full turn, arms and legs through their whole range), all sides looked at.
- Story first, then character pictures, then render. Daytime cities use light `city_day` + polish `city`; never put a sun disc behind the subject.

## Character look, music (owner, Dec 24)
- **Faces: simple Roblox-style faces only** (flat black eyes, a line mouth). No anime eyes, no odd eye colours.
- **Hair: natural and fluffy for every character**: `render/blender/soft_hair.py` (hundreds of thin wavy strand locks). No chunky solid spikes.
- **Bodies: the painted clothes in `render/blender/anime_look.py` are approved.**
- **Music: always "Numbers", loud like the hit videos: gaps about 8–10 dB under the voice (0.70 for stories, 0.60 total for challenges); check the words with Scribe.** Do not swap it, even for creepy stories.
- Owner likes these two references: "ask the moon one question" (a clock, kind details that turn creepy on the last line) and "the lonelier you are, the stronger you get" (a funny rule, then the sad reason behind it).

## Titles from real search words (Dec 24, YouTube Studio)
- People found the challenge videos by typing "boys vs girls" (70 views), "roblox boys vs girls war", "roblox boys vs girls battle". Put those words first in challenge titles. Never add words that are not in the video (mcdonald, cocomelon).

## Dec 24: Challenge stakes must feel grown-up (owner)
- "Losers turn into chickens": owner first called it a miss, then it "kinda took off" the same day. Give a Short a full day before judging or hiding it. Owner still finds the costume idea too childish; kids want to feel older. Use stakes about winning, power or being wiped out (deleted, banned, taken over), not silly costumes.
- Side-to-side flicker stays at 0.26 s or slower per side: faster flashing is not safe for some kids.
- Boys vs girls trash talk is about Roblox skill (noob, rage quit, skill issue) and hits both teams equally.
- Slowing fast shots with frame blending smears them. Use fast clips at normal speed and move the cuts.
- Voice mood is set per story, not one setting for all (owner, Dec 25: "the voice is just depressed, make it excited"). Default story voice is now lively: v3 with mood tags per beat (excited open and jokes, hushed reveal, warm end) or multilingual_v2 at stability 0.35 / style 0.55. The flat 0.65 / 0.0 setting is only for horror.
