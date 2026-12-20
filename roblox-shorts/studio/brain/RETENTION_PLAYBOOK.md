# Retention Playbook (owner: Retention Strategist). v1, Dec 19, 2026

One number: **average % viewed (APV)** and the shape of the curve. Targets: ≥ 80% at 0:03, ≥ 65% at 0:30, APV ≥ 75%.
We sit at ~63–64% (ep03, ep07); ep13 United is at ~33% (19 s of 58 s) in its first hours.

**Evidence labels:** **[YT]** YouTube's own word · **[DATA]** a large dataset · **[OURS]** our own Studio numbers and
panel · **[PRO]** a proven creator's method · **[BLOG]** vendor or creator blog (a hunch with numbers). No source
publishes an official "good APV". Always compare against our own Shorts of the same length (ByteCap, 1of10).

---

## 1. Top 12 rules (ranked by evidence strength × how much of our curve it explains)

**1. The seed batch decides everything, and it's decided early.** [YT][OURS] YouTube tests each Short on a small group
first and widens it only if that group watches (Todd Sherman: "the audience is the algorithm"; Shorts can get a few
hundred or thousand views and then stall). That's our "stuck at ~1.2K". TikTok: 63% of its top-CTR videos land the key
message in the first 3 s. *Check:* the rule happens in frame 1, and the hero's problem plus stake is said by **8–10 s** in `line_times.json`. Hype Editor marks the time.

**2. Clear beats clever. A lost viewer isn't curious, he's gone.** [DATA][OURS] Curiosity is an inverted U: people are
least curious when they understand too little or too much (Loewenstein's information-gap research). In our 72 blind
ratings, clarity (+0.75) and makes-sense (+0.71) predicted "I'd watch to the end" most; jokes only +0.22. Jenny Hoyos
writes at a 5th-grade reading level or below. *Check:* every turn in the middle has its **why** said in plain words
(LESSONS → Clarity, Dec 19). Use the panel's Retell test (§3).

**3. One spine: problem → try → fail → fix. No lists.** [PRO][OURS] For a 30–60 s story, cut it down to "an obstacle,
then a solution", and keep the loop simple enough for a layperson or it never opens (Social Media Examiner). Both our
known drops sit on lists where the hero does nothing: ep03 at 44–56 s (a list of monster chaos) and ep13 at 11–30 s (a
list of results). *Check:* in `line_times.json`, never more than **3 lines in a row** without the hero wanting, trying,
losing or deciding something.

**4. Every line is caused by the one before it ("but / therefore").** [PRO] Hoyos's core method (and our
`writers_engine.md`). *Check:* Script Editor reads only the first word of
each join. Two "Then…" joins in a row is a FIX.

**5. Remind the stake just before the climax, and put a "wow" in the danger zone.** [PRO][OURS] The MrBeast production
memo plans a "re-engagement" (the most exciting but **very simple** thing) at set points so the middle doesn't sag.
Our curve loses most between 0:03 and 0:30, then holds. *Check:* one stake line plus the biggest picture fall at
**45–60% of the runtime** (`shots.json`: mark it).

**6. A new question or turn roughly every 5–7 seconds.** [BLOG] Story Shorts need "a new visual or story beat every
5–7 s" (Opus Clip). Our median shot is already ~2 s (ep11 1.9 s, ep13 2.2 s), so **pictures are not our problem. Story
beats are.** *Check:* slide a 7 s window over `line_times.json`. Each window needs a new question, a turn or a
punchline that changes the situation, not just a new fact.

**7. Write the ending first, and make it loop.** [PRO][BLOG] Hoyos writes the hook and the last line before anything
else. Replays count toward APV, which is how a Short goes over 100% (vidIQ: one animator went from 96.8% to 187.1%
APV after looping). Our ends fall to 35–40% with no rewatch. *Check:* read the last line, then the first line aloud. It
should sound like one sentence. A sports-prediction question (ep13) or a fresh fact doesn't loop.

**8. Slow the voice down to the speed of understanding.** [BLOG][OURS] No study fixes an ideal speed. Guides cluster
at 140–180 words per minute for Shorts (FluxNote, FlowShorts, Syllaby). **We run at 210 wpm (ep11) and 243 wpm
(ep13)**, to 10–12-year-olds, with real club names. *Check:* `check_story.py` already warns above 3.6 words/s. New target:
**≤ 3.2 w/s overall, ≤ 3.0 in the middle**. That makes the video longer, not shorter (owner's rule holds).

**9. Name budget: at most 3 new names after the hook.** [OURS][DATA] Kids' comprehension of complex cause-and-effect
stays low even after rewatching (repeated-viewing study, Essex). Load, not edit speed, is what tires them: a 2025
analysis found fantastical content, not pace, lowered kids' scores (PsyPost). ep13 asks a 12-year-old to track **9
names in 55 s** (United, Hull, Como, Tyler, Brentford, Coventry, Grandpa, Palace, Arsenal). *Check:* count capitalised
names in `script.txt`. More than 3 after 0:10 is a FIX.

**10. A spike on the curve can mean confusion, not love.** [YT] YouTube's help says a spike means a section was watched
more than the ones before it, which can mean it **wasn't clear and people rewound**. Read a spike against its line.
*Check:* post-mortem at 24 h. Write which line from `line_times.json` sits under each dip and each spike.

**11. Read the right number.** [YT] "Viewed vs swiped away" is the hook metric (ours: a healthy 71–73%); APV and the
curve are the flow metric. Since Aug 24, 2026, public views count from the first frame; **engaged views** are the old
count. Benchmarks: quso.ai median ~45% view-through (top 10% ~91%); vidIQ Shorts average ~73.6% APV; EMARKETER
84.6%. Our 63% is mid-pack. *Check:* log engaged views, stayed %, APV and 0:30 % per episode.

**12. Captions: burned-in, one line, the key word lit.** [BLOG] Vendors estimate 40–55% of Shorts viewers watch muted,
and claim +10–15% watch time on YouTube from word-by-word highlight (unverified). *Check:* the stake word and the twist word get the highlight
color; proper nouns are spelled the way the voice says them.

---

## 2. Where our videos fall off and why

- **The hook works.** 71–73% stay (ep03, ep07). The first second isn't the leak, except ep04 (a 4-line text card, dark,
  backs to camera, 27 views).
- **The leak is 0:03 → 0:30.** ep03 keeps 67% at 0:30, ~50% at 0:45, then holds flat to 1:15. Viewers who get past the
  setup stay. What fills 3–30 s: world gags, one-off side characters, and **a stake that lands late** (ep07's "last
  chance" at 25 s; real conflict at 40 s).
- **The middle loses people when it turns into a list or a jump nobody explains.** ep03 44–56 s is a list of chaos with
  no hero. ep11 VAR (unpublished, owner's notes): bicycle kick, yellow card and the folded "MY BRO" banner come in 10 s
  (34.8–44.6) with no why; the rewind section (47–55 s) says *what* happens, not *why* it's bad for the hero.
- **The end doesn't loop.** 35–40% at the end, no rewatch spike, 0–1 shares.
- **ep13 United (19 s average view). Hypothesis until its curve lands:**
  1. **11–30 s is a list of results** (Hull, Como, Brentford, the bus). The hero narrates, he doesn't play. An
     average of 19 s means most viewers leave inside this stretch.
  2. **243 wpm with 9 names.** The jokes ("Como's on a lake. We sank.") need football knowledge *and* time to land.
     A 10–12-year-old who doesn't know Como swipes.
  3. **The stake goes nowhere.** "If we go down, Grandpa switches" never pays off. They win, get a parade, then lose,
     and the end asks about Arsenal. No loop back to "every team gets a parade".
  4. **The hero acts once (33 s)**, and the action ("I threw it back") is the slowest kind of payoff.
  *Fix without shortening:* one spine (the ball boy has to save Grandpa's loyalty), results cut to **2** with a punchline
  each, the voice at ~3.0 w/s, a stake reminder at ~30 s, a hero action in the last 10 s, and a last line that leads back
  into "every team gets a parade."

**In one line:** we catch viewers, then make them work. Lists, late stakes, fast dense narration and unexplained jumps
cost a third by 0:30; endings that don't loop cost the rest.

---

## 3. Feeds

**Writers' Pool + Script Editor**
- Stake (the hero's problem plus what he loses) by **8–10 s**. World gags only after it, or inside it.
- Write the **last line first**, and it must loop into line 1. Then write the middle to earn it.
- Max **3 lines** without the hero acting. No lists of events: keep the best one, give it a punchline, cut the rest.
- Every middle turn gets a plain **why** line (LESSONS → Clarity).
- **Name budget ≤ 3** after the hook. Real-world names need a joke a 10-year-old gets without the news.
- Stake reminder plus the biggest picture at **45–60%** of the runtime.

**Audience Panel + Head Critic: 3 new rubric items (1–10 each, Retention Analyst weighs them most)**
1. **Retell test:** after one read, write the middle in one sentence ("he wanted X, but Y, so he Z"). If you can't, or
   you need two "and thens", Clarity is capped at 6. Name the line where you got lost.
2. **Hero-on-screen:** the longest run of lines where the hero only narrates. More than 3 lines is ≤ 6.
3. **Loop-back:** does the last line flow into the first? Score 9–10 only if a viewer could rewatch without noticing
   the seam.

**Hype Editor + Animators**
- Cut rate is fine (median ~2 s). **Spend effort on meaning, not more cuts.** The picture must *show* the why (the
  folded banner, readable; the rewind as the clock spinning back to 0:00).
- At every turn line, let the shot hold **0.3–0.5 s** past the word so the meaning lands. Longer shots are OK (owner).
- The biggest visual goes at 45–60% of the runtime, not only at the climax.
- Captions: one line, the key word lit. Never show a name the voice doesn't say.
- The last shot mirrors the first frame, so the loop is visual too.

**Voice**
- Target **≤ 3.2 words/s overall, ≤ 3.0 in the middle** (now 3.5–4.05). Speed 1.0–1.1 for any line with a name or a
  number.
- Leave a **0.4–0.6 s** beat before each turn ("But…", "So…") and after a punchline. Keep dead air under 1.3 s.
- Stress the stake word and the twist word. Re-check names with Scribe (Ivy → Ruby).

---

## 4. Experiments (0 credits)

| # | Test | How | Watch |
|---|---|---|---|
| A | **Slower voice + why lines** | The next 2 eps at ≤ 3.0 w/s with explicit why lines, vs the last 2 at 3.5+. Voice-only re-record, same pictures. | APV and % still watching at 0:30 (target ≥ 65%), at 24 h |
| B | **Loop end vs question end** | Alternate across the next 4 eps: the last line flows into line 1, or ends on a question. | The end-of-curve % (now 35–40%), any spike past 100%, APV |
| C | **Retell test calibration** | Run the Retell test blind on ep03, ep07 and ep13 (known APV) and on each new ep before posting. | Does the retell score rank them the way real APV does? If yes, make it a hard gate |

Change **one** thing per test. Log it in `AB_TESTS.md`. Our sample is tiny: treat any result under ~1K engaged views
as a hint, not a rule.

---

## 5. Sources (fetched Dec 19, 2026, via web search; YouTube Help pages could not be opened directly)

- TechCrunch, YouTube on the Shorts algorithm (Todd Sherman, Aug 2023): https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/
- YouTube Help, content performance ("viewed vs swiped away"): https://support.google.com/youtube/answer/12220281
- YouTube Help, key moments for audience retention (spikes = rewatch or unclear): https://support.google.com/youtube/answer/9314415
- View counting, Aug 24, 2026 (TechCrunch): https://techcrunch.com/2026/08/17/youtube-will-now-count-a-view-as-soon-as-a-video-starts-playing/
- Shorts view counting, Mar 31, 2025 (TechCrunch): https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted
- vidIQ, looping Shorts (96.8% → 187.1% APV): https://vidiq.com/blog/post/double-youtube-watch-time-looping-shorts
- vidIQ, retention benchmarks (Shorts ~73.6% APV): https://vidiq.com/blog/post/increase-audience-retention-youtube/
- quso.ai retention benchmarks (median ~45%, top 10% ~91%): https://quso.ai/research/video-retention-benchmarks
- quso.ai, Shorts length (108K Shorts): https://quso.ai/research/youtube-shorts-length
- EMARKETER, Shorts APV by industry (84.6%): https://www.emarketer.com/content/emarketer-exclusive-data-shows-wellness-brands-dominate-youtube-shorts-engagement
- ByteCap (no official benchmarks; compare against your own): https://www.bytecap.io/research/youtube-shorts-retention-benchmarks
- 1of10, Shorts analytics: https://1of10.com/blog/youtube-shorts-analytics/
- Social Media Examiner, hooks and curiosity loops: https://www.socialmediaexaminer.com/youtube-shorts-hooks-and-curiosity-loops-that-explode-your-views/
- Opus Clip, Shorts length and format (beat every 5–7 s): https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention
- Jenny Hoyos (Creator Science podcast; playbook summary): https://podcast.creatorscience.com/jenny-hoyos/ · https://marketing-examined.beehiiv.com/p/jenny-hoyos-shortform-video-playbook
- MrBeast production memo, coverage: https://www.tubefilter.com/2024/09/17/mrbeast-internal-production-guide-leaked-key-points/ · https://gigazine.net/gsc_news/en/20240917-mrbeast-youtube-production
- Golman & Loewenstein, information gaps and curiosity: https://www.cmu.edu/dietrich/sds/docs/golman/golman_loewenstein_curiosity.pdf
- Kids' comprehension of causal sequences (Essex): https://repository.essex.ac.uk/24124/
- PsyPost, fantastical content vs editing speed (Dec 2025): https://www.psypost.org/fantastical-content-not-editing-speed-depletes-childrens-cognitive-resources/
- Narration speed guides: https://fluxnote.io/guides/faceless-shorts-retention-tips-2026 · https://flowshorts.app/blog/words-per-minute-speaking · https://syllaby.io/blog/voiceover-pacing-silence-trimming-retention-editing/
- Captions and sound-off: https://kapwing.com/resources/subtitle-statistics · https://www.opus.pro/blog/youtube-shorts-caption-subtitle-best-practices
- TikTok creative tips (key message in first 3 s, 63%): https://ads.tiktok.com/business/library/Auction_Ads_Creative_Tips.pdf

## Narration voice test (Dec 19, owner: "smoother, high-pitched but soothing, like the rivals")
- Current: Liam (premade) at speed 1.2, pitch x1.26 = ~4.4 words/s on the United lines. Over the 3.2 w/s target.
- Same lines at speed 1.05: Liam 3.1 w/s, Will 2.9, Charlie 3.3, Harry 2.9, Eric 3.2, Erfan v3 clone 3.8. Owner: "it's none of these".
- Rivals' sound is most likely a popular Voice Library voice pitched up. Most-cloned young-American Shorts voices auditioned (previews, x1.15):
  Alex yl2ZDV1MzN4HbQJbMihG, Dan 9F4C8ztpNUmXkdDDbz3J, Ryan Kurk rU18Fk3uSDhmg5Xh41o4, Adam (bright) s3TPKV1kjDlVtZbl4Ksh,
  Finn vBKc2FfBKJfcZNyEt1n6, Aidan EOVAuWqgSZN2Oel78Psj, Lowy 24EI9FmmGvJruwUi7TJM, Patrick IoYPiP0wwoQzmraBbiju,
  Anatoly UgMQ92GJ3C3bUAtHUKyd, Liam "Viral" VCgLBmBjldJmfphyB8sZ.
- Next: owner picks 1-2; add to the account's library; re-sample our lines at speed ~1.05; then switch VOICE in line_tts.py / audio.sh.
- Fallback: owner uploads a rival Short's audio; ElevenLabs Voice Design can make a similar (not cloned) voice from a description.

## Correction (Director, Dec 19, gap report #1): speed is not the problem
The rival Shorts at 11–15M views run at **~4.1 words/s** with ~7-word sentences (`research/rival_playbook.md`). The earlier "≤ 3.2 words/s" target is withdrawn.
New rule:
- Narration at **3.8–4.2 words/s**.
- **Sentences ≤ 8 words.**
- **A new event or punchline every ≤ 5 s** (Beat Doctor checks).
- **A smoother voice** (voice test running).

What lost viewers on United was long sentences, insider jokes and a results list, not the pace.

---

## Owner rule (Dec 20): hype the ending on every video
Every Short and long video tells the viewer early that the ending is worth staying for.
- **Shorts (owner, Dec 20: say it more than once):** `pipeline/end_tease.py final.mp4 final_tease.mp4` burns "WAIT FOR THE ENDING 😳" over 0–3 s
  plus one reminder "THE ENDING THOUGH… 👀" for 2.5 s at the middle (`--mid SECONDS` to move it off a key caption). Upload `final_tease.mp4`.
  Not every 20 s on a 60–90 s Short: more than twice covers the captions and reads as spam.
  Writers also plant a spoken or visual hint that a turn is coming (rule 7: the ending loops back to the start).
- **Long videos and countdowns (owner asked for ~every 20 s):** the intro promises the #1. Between every spot, a 2 s "STAY FOR #1 😳"
  bumper with a glimpse of the #1 clip. Inside the spots, a small corner pill "#1 IS CRAZY 👀" pops for 2 s about every 60 s, never over
  a punchline (code-made, 0 credits). Every 20 s would stack 60 pop-ups on a 20-min video and bury the clips' own jokes.
  Glimpses of #1 must not show blood or violence: graphic game violence early in a video limits ads (YouTube gaming ad rules).
- **Honesty gate:** only promise what the video delivers. The ending must hold a real twist or reveal; Story Critic v3
  Gate 4 (the ending lands in one listen) must pass. No fake "you won't believe" on a flat ending, and never "comment to unlock part 2".

## Added Dec 20, 2026: lessons from the laSenu breakdown (research/2026-12-20_lasenu_viral_roblox_shorts.md)
Every storyboard must pass these before any credits are spent:
1. **Face in frame 1.** The first shot shows a character's face big and readable at 0.0 s, not a wide establishing shot.
2. **1–2 lively locations per Short.** Fewer places, more life in them (crowds, background action), instead of many empty sets.
3. **≥40% of shots have 2+ characters interacting** (a "player camera": over-the-shoulder, two-shots, reactions). Count them on the shot list.
4. **Side characters get one job and one signature colour**, so a viewer can tell them apart in under a second.
5. **Specifics beat vague lines:** at least one exact number and one real spoken line of dialogue per Short.
6. **Comments come from the story, never from bait:** a character asks a real question near the end, about something planted in the first 10 s.
Research habit: when studying a rival, compare their flops against their hits, not just the hits.
