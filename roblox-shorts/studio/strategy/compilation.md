# Compilation strategy: "In This World" long videos (10–12 min)

Owner: Compilation Strategist · Status: **draft** (goes to the Strategy Manager, then the Director, then the owner) · Written Dec 17, 2026

## Proposal in 5 lines
1. **Vol 1 is ready to build on Tue Dec 22** (after ep11) and can go up **Wed Dec 23**: 9 Shorts, about **11.5 min**.
2. **Format: the finished Shorts, centred in a 16:9 frame on a blurred copy of themselves.** Our sources are all 9:16, so a true 16:9 re-render would crop away heads or cost credits.
3. **Cost: 0 credits.** One new script (`pipeline/compile.py`), about 20 min of render time, about 15 min of the owner's time to check and upload.
4. **Biggest risk is music, not format.** "Numbers" is burned into every file, so the Shorts music allowance does not cover us. Test with a **private** upload first; YouTube's copyright check runs before anything is public.
5. **Why:** long videos are the only way our watch time counts toward the 4,000-hour YPP path. Shorts views do not count there. It is a cheap test, not a sure win.

**Owner decisions (details in section 7):** (1) music for long videos, (2) yes/no to Vol 1 on Dec 23 without ep01 and ep04, (3) confirm the channel's "made for kids" setting.

---

## 1. How much footage we have, and when we reach 10–12 min

Measured with ffprobe on each `final.mp4` (ep01 has no `final.mp4`; its finished files are `EP01_Powerless_numbers.mp4` and `EP01_Powerless_original_music.mp4`, 90.2 s each).

| ep | Length | Views (Dec 17) | In Vol 1? |
|---|---|---|---|
| 01 Powers at 10 | 90.2 s | 353–387 | **No.** Stills only, rough graphics, no source images left to fix it. |
| 02 Snail | 91.8 s | 1,163 | Yes |
| 03 Shadow | 85.8 s | 1,282 | Yes (opens the video) |
| 04 Mirror | 89.8 s | 27–32 | **No.** Girl lead, LEGO look the owner rejected, our worst video. |
| 05 Every Lie (Blokko, first half) | 76.2 s (74.2 s without the "Part 2 is coming" end card) | 73–236 | Yes, paired with ep07 |
| 06 Last names | 90.5 s | not out at report time | Yes |

- **All footage today: 524 s = 8 min 44 s** (6 episodes).
- **Footage good enough to use today: 342 s = 5 min 42 s** (ep02, 03, 05 trimmed, 06).
- From ep07 we add about 65 s a day (60–70 s each, per the calendar in PRODUCTION.md sec. 2).

**When we reach 10–12 min (good footage only):**
| Day | New episode | Running total |
|---|---|---|
| Fri Dec 18 | ep07 (Blokko second half, finishes ep05) | ~6.8 min |
| Sat Dec 19 | ep08 (A) | ~7.9 min |
| Sun Dec 20 | ep09 (Blokko first half) | ~9.0 min, but ep09 can't go in without its ending |
| Mon Dec 21 | ep10 (C) | ~10.1 min, still waiting on ep09's ending |
| **Tue Dec 22** | **ep11 (Blokko second half, finishes ep09)** | **~11.1 min of stories** |

Vol 1 = ep03, ep02, ep06, ep05+ep07, ep08, ep10, ep09+ep11.
Stories ~667 s (642–692 s, depending on ep07–ep11 lengths) + 8 transitions of 0.5 s + a 20 s end screen = **~11.5 min (11.1–11.9 min)**.

**First compilation: build Tue Dec 22, owner uploads Wed Dec 23.** US schools are on winter break that week (more viewing time; a hunch, not our data).

Faster option, not recommended: include ep01 and ep04 and Vol 1 is 10+ min on Sat Dec 19. That puts our worst-looking 3 minutes into a video where the first minutes decide everything.

## 2. Format

### 16:9 frame: pillarbox, not a re-render
Checked every source file in `episodes/epNN/images/`:
- Stills: 752×1344 (ep02, 03), 1530×2720 (ep04), 1152×2048 (ep05, 06). **All 9:16.**
- Clips: 720×1280, all 9:16. ep01 has no images folder at all.

A 16:9 re-render from these would show only the middle **32%** of each image's height (a 1080×608 band out of 1080×1920). That cuts off faces or feet in most shots. Fixing that means outpainting ~40 stills and regenerating ~10 clips per episode: hundreds of credits for Vol 1. Not worth it.

**Pillarbox works.** Tested today on ep02 (test file deleted): the Short is scaled to 1080 high (608 wide) and centred; the sides are the same video, zoomed, blurred and darkened. It looks clean. Burned-in captions stay readable (they shrink from 96 px to 54 px, about 5% of screen height). Render time on this machine: **2 min 18 s for 92 s of video**, so about 1.5× real time.

Later upgrade (not for Vol 1): a `LANDSCAPE=1` mode in `render.py` that draws captions larger across the full 1920 width instead of inside the narrow centre. Possible for ep02–ep06 and onward because `shots.json`, `words.json`, images and clips are all on disk. Still 0 credits.

### Order
- **Open with the strongest Short we have.** Today that is ep03 (most views, best like rate: 63 per 1k). Then ep02, then the rest by Shorts views at build time.
- **Blokko halves always back to back, first half then second half.** Cut the first half at its `endcard.from` time (ep05: 74.16 s) so "Part two is coming" never plays when the answer is 1 second away. The second half opens with its own fresh hook, so the join works without a recap.
- **Never end on a first half.** A cliffhanger at the end of a compilation reads as a cheat.
- **End on a strong standalone**, then the end screen.
- Owner rule applies here too: no "Part 1" text anywhere, including chapter names.

### First 15 s
- **Start straight into ep03's own opening.** Every Short already opens with a moving hook and the "In this world, ___" card, and the voice starts at frame 0. That is a proven 15-s hook. No logo, no intro card.
- Add one small overlay for the first ~8 s, top corner, outside the centre frame: "9 WEIRD WORLDS". It tells a long-form viewer what kind of video this is.
- Possible test for Vol 2: a 10-s teaser montage (three hook cards from later stories) before the first story. Not for Vol 1; one change at a time.

### Chapters
- One chapter per story, named after its world: "0:00 Your Shadow Does What You Secretly Want", "1:26 Your Pet Matches You", etc.
- A Blokko pair gets two chapters, each named after its world line, never "Part 1/2".
- YouTube's chapter rules (as we understand them; check before upload): first chapter at 0:00, at least 3 chapters, each at least 10 s. Ours are 60–92 s each, so fine. The script writes them from the real cut times.

### Between stories
- **0.5 s transition, no bumper card.** A quick white flash plus a whoosh, then the next hook. Every pause is a place to leave; the next "In this world…" line is the bumper.
- The whoosh is made locally with ffmpeg (filtered noise sweep). 0 credits, no rights question.

### End screen
- **Last 20 s:** the final frame of the last story, blurred, with two empty boxes laid out for YouTube's end-screen elements (one "best for viewer" video, one subscribe). The owner adds the elements in Studio.
- Audio under the end screen: a quiet fade of the last story's mix. No new music.
- **Caveat:** if the channel is set "made for kids", YouTube does not allow end screens or cards (as far as we know; please check in Studio). Then we cut the end screen to 3 s.

## 3. Music and rights risk

**What we know:**
- `pipeline/mix.sh` burns "Numbers" into every episode's audio file. We do **not** add it from YouTube's Shorts audio library.
- So the Shorts music allowance does not cover our Shorts. A song burned into the file is matched by Content ID the same way on a Short and on a long video. The risk is the same for both, not new for compilations.
- Our files disagree about the song. PRODUCTION.md sec. 3 calls it "the owner's original song"; the same file calls it "copyrighted" and says it "may get a Content ID claim (the owner knows and chose it)". This brief calls it a commercial track. **We need the owner to say who owns "Numbers".**

**What we don't know (not guessing):**
- Whether "Numbers" is registered in Content ID.
- What the rights holder would choose if it is: track, take the ad money, or block.
- I believe YouTube said in Oct 2024 that Shorts longer than 1 minute with a Content ID claim get blocked. All our Shorts are 76–92 s and they are getting views, which hints that no claim has landed. This is a hint, not proof. Please check the current rule in YouTube Help.

**What a claim would mean on a long video (general YouTube behaviour, check before relying on it):** a claim is not a strike. But the video can be blocked in some or all countries, or the ad money goes to the claimant instead of us. Either one kills the point of a compilation.

**What we do (free, no risk):**
1. **Owner checks today:** Studio → Content → Shorts → "Restrictions" column for ep01–ep06. Any "Copyright claim"? Click it to see who claimed and what they chose.
2. **Vol 1 goes up as Private first.** The upload screen's "Checks" step scans for copyright before anything is public. Wait for it to finish.
   - No claim: publish.
   - Claim: do not publish. Switch to the backup audio (below) and upload again.
3. **Backup audio, ready at 0 credits:** we keep each episode's clean `narration.mp3` (ep02–ep06 and onward), so `mix.sh` can rebuild any episode's audio with a different track in seconds, and `compile.py` swaps it in without re-rendering the picture. **ep01 has no `narration.mp3`** (another reason it is out of Vol 1).
   - We do not pick that track ourselves. Owner rule: "The owner picks the music." We have `assets/music/bed_mellow_92bpm.mp3` and `bed_playful_100bpm.mp3` from setup (identical files by size; the ledger says the setup music came from ElevenLabs). Whether those are cleared for a monetised YouTube video depends on the ElevenLabs plan terms. The owner should confirm.

## 4. Why compilations (honest version)

**Likely true:**
- **Shorts views do not count toward the 4,000-hour path.** As we understand YPP: 1,000 subscribers plus either 4,000 public long-form watch hours in 12 months or 10 million public Shorts views in 90 days. Check the current numbers in YouTube Help; they have changed before.
- **Shorts route maths:** we did 3,104 views in 48 h, about 1,550/day. 90 days at that pace = ~140,000. Even 10× better is 1.4 M. 10 M is far away.
- **Long-form route maths:** 4,000 h = 240,000 minutes. If a viewer watches ~3 of 11.5 min (26%, a guess until we have data), that is ~80,000 views. Also far, but every compilation keeps adding hours for months, and it reuses work we already paid for.
- **It costs nothing to make.** 0 credits; all the paid images and clips get a second life.
- **Shorts can point to it.** In Studio, each Short has a "Related video" field. Link every Short in Vol 1 to Vol 1. That is the cleanest path from Shorts viewers to long-form.

**Uncertain:**
- Whether YouTube shows a long video from a 43-subscriber channel to anyone. The first one may get under 200 views. That is normal and not a verdict.
- Whether people who swiped past a Short on their phone will sit through it again on TV or a tablet. Binge viewing of story compilations is common on kids' YouTube (an outside observation, not checked for our niche).
- Whether "made for kids" applies. If it does, there are no comments, no end screens and lower ad rates. That is the owner's call under YouTube's rules, not something we tune for views.
- YPP review: YouTube's "inauthentic content" policy (formerly "repetitious content") targets mass-produced, repetitive uploads. A compilation of our own original stories should be fine. Chapters, curation and an order chosen with intent help show it is made with care. Uncertain until a reviewer looks at it.

## 5. Cadence, title and thumbnail

### Cadence
- **One compilation per ~10 new episodes** (about every 10 days at 1 Short a day). Vol 2 ≈ ep12–ep21, around Jan 1.
- Each Short appears in **at most 2** compilations: its first numbered volume, and later one themed mix (e.g. "every Blokko door world", once there are 4+ Blokko pairs, around mid-January).
- Re-check the cadence after Vol 1's 14-day numbers.

### Title formula (long-form)
`In This World, <best story's hook>… + <N> More Roblox Stories <emoji>`
- Example for Vol 1: **"In This World, Your Shadow Comes Alive… + 8 More Roblox Stories 😱"** (~60 characters).
- How it differs from Shorts: long videos are found in Browse, Suggested and Search, so the title has to do more work. Keep "In This World" (our data, D3). Add "Roblox Stories" for search. Up to ~60 characters (Shorts: under 50). Never "Part 1".

### Thumbnail (16:9, 1280×720)
- How it differs from Shorts: Shorts are mostly watched from the swipe feed, where the cover barely matters. Long videos live and die by thumbnail click-through.
- Formula: **three heroes side by side** (the three best stories), faces big and to camera, bright, one line of text across the top: "9 WEIRD WORLDS". Same rules as ours: no sticker on faces, no logos, new colour scheme.
- **0 credits:** three 9:16 panels at 720 high are 405 px wide each, so three fit in 1280 with room for thin dividers. Cut them from our existing thumbnail art and stills. A new 16:9 art image (~2.5 credits) is optional, only if the triptych looks weak.

## 6. Production plan

### New: `pipeline/compile.py compilations/vol01.json`
`vol01.json` lists episodes in order, plus optional trims, chapter names and an optional audio override.

Steps:
1. **Check inputs:** each `final.mp4` exists; Blokko first halves are followed by their second half; total length is 10–12 min; no "Part 1" in any chapter name.
2. **Trim:** a first half that is followed by its second half is cut at its `shots.json` `endcard.from`.
3. **Audio:** default is the episode's own `audio_mix.mp3`. If the owner picks backup music, rebuild with `mix.sh` from `narration.mp3` into a separate file. Never overwrite the Short's own mix.
4. **Pillarbox** each episode to 1920×1080, 30 fps (the ffmpeg filter tested today: centre scaled to 1080 high, blurred and darkened side fill), audio at −14 LUFS.
5. **Transitions:** 0.5 s white flash plus a local whoosh between stories.
6. **Overlay:** "N WEIRD WORLDS" in a top corner for the first 8 s.
7. **End screen:** 20 s (3 s if "made for kids").
8. **One encode** to `compilations/vol01/final.mp4` (git-ignored like all videos).
9. **Write** `chapters.txt` from the real cut times, `metadata.md` (title, description with chapters, tags), and a `review_sheet.jpg`.
10. **`pipeline/thumbnail_169.py`:** the triptych thumbnail, 1280×720.

### Cost and time
| Item | Credits | Time |
|---|---|---|
| Write `compile.py` + `thumbnail_169.py` | 0 | ~2 h of agent time, once |
| Render Vol 1 (~11.5 min at ~1.5× real time, 4 cores) | 0 | ~17–20 min |
| Studio Director review of the cut | 0 | ~15 min |
| Owner: private upload, wait for Checks, chapters, related-video links on 9 Shorts | 0 | ~15–20 min |
| Optional 16:9 thumbnail art | ~2.5 | 5 min |
| Backup music remix, only if a claim shows up | 0 | ~5 min plus a re-encode |

Each later volume: 0 credits, ~20 min render, ~30 min total of review and upload.

## 7. Recommendation and owner decisions

**ONE recommendation:** Build **Vol 1** (ep03, ep02, ep06, ep05+ep07, ep08, ep10, ep09+ep11; ~11.5 min) as a pillarboxed 16:9 compilation with chapters, 0 credits, on **Tue Dec 22**. The owner uploads it **Private** on **Wed Dec 23** and publishes only if the copyright check is clean.
- **Prediction for DECISIONS.md:** in its first 14 days (check **Jan 6**), Vol 1 gets **≥ 25 watch hours** and an **average view duration ≥ 2:30**. If both hit, keep the ~10-day cadence. If it gets under 5 hours, pause compilations until we have 1,000 subscribers and put the time back into Shorts.

**Owner decisions:**
1. **Music for long videos (pick one):** (a) keep "Numbers" and publish only if the private upload's copyright check is clean, or (b) use a different track on compilations only. And please tell us: is "Numbers" yours, or someone else's track? Also check the "Restrictions" column on ep01–ep06 today.
2. **Vol 1 on Wed Dec 23 without ep01 and ep04: yes / no.** (No means waiting for more episodes, or adding them back in.)
3. **Audience setting:** is the channel or these videos set to "made for kids"? It changes end screens, comments and ad rates. This is your call under YouTube's rules; we build to whatever you pick.


---
## Director's verdict (Dec 17): RIGHT, approved to go to the owner
- Footage math checks out: 5:42 of good footage today, Vol 1 (~11.5 min) buildable Tue Dec 22.
- Leaving out ep01 and ep04 is right: they're our weakest openings and ep04 has the rejected look.
- Blurred-pillarbox 16:9 is the only 0-credit option; the ep02 test looked clean.
- Biggest risk is the music: until the owner confirms the rights to "Numbers", Vol 1 goes up
  **Private first** so YouTube's copyright check runs before anyone sees it.
- Logged as D5 in DECISIONS.md.
