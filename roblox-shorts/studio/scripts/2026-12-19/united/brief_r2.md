# Panel brief (2026-12-19 round, cold read)

You are scoring 2 short-form scripts (about 55-60 s YouTube Shorts narrated by a boy, shown in a pure Roblox cartoon look; ages 10–14 that must also work for 15). Each script file has hidden `#` header lines (outline, `# Action:` with the intended viewer action, title, pinned comment). Header lines are NOT narrated: score only the narration lines, but read the header to know the intent. The engagement question goes in the pinned comment, not spoken.

**The owner's notes for this round (weigh them hard):** our stories ramble and over-explain; rivals with worse animation win on story. Every sentence must earn its place (moves the hero's problem, lands a joke, or pays off a plant). Nothing may contradict the line before it or the villain's motive. No explaining rules early, no explaining the moral at the end. The ending should spark a two-sided argument in the comments (safe controversy: moral grey, never hate, politics, real people accused of anything, or unsafe dares). Engagement every second is the most important thing.

## The rubric (each 1–10, every analyst)
1. **Hook:** the first 3 s make a kid stop scrolling ("In this world…" rule, instantly clear).
2. **Clarity:** a new viewer understands the rule, the hero and his problem **plus the stake** within 10 s. No recap needed. (The world's rule, yes; its catch, no: see the story rules below.)
3. **Bad guy:** a clear villain (or problem with a face) by 20 s.
4. **Momentum:** from 0:30 to 1:10 every line moves the plot. No stalling, repeating, mood-only lines.
5. **Jokes:** dumb jokes kids like, about one every 10 s, in the middle too.
6. **BOOM:** a twist/reveal that surprises but makes sense.
7. **Outcome:** the trade-off/payoff feels earned; the hero wins with something only he has.
8. **Finish:** the last line triggers the hidden CTA (never asks for likes/subs/comments/follows).
9. **Makes sense:** no logic holes a 10-year-old would call out in the comments.
10. **Can we make it:** pure Roblox look, ≤ 4 main characters, no hand close-ups, advertiser-safe (no swearing, no gore or
    blood close-ups; real danger, sadness and loss are fine), ~30 shots, no real brands. *(Production Analyst weighs this most.)*

11. **Heart:** did I feel something (sad, warm, proud)? Is there someone the hero could lose? *(rubric v2, Dec 18)*
12. **Tell a friend:** is the premise so twisty or ironic I'd explain it at recess? *(rubric v2, Dec 18)*

**Story rules every analyst scores against (owner, Dec 18; `studio/research/retention_audit_2026-12-18.md`).** A break
caps **makes sense** (and, for the Retention Analyst, **momentum**) at 6 and goes in the switch notes with the exact line:
- **Discover the weakness at the climax.** Never explain a rule, catch or weakness early "so it makes sense later"; reveal it
  at the moment it's used. A **clue** shown early as an odd detail is fine (ep07's tucked-in blanket paying off at 49 s);
  an **explained** rule early is not (VAR's tiny print, Sneeze's "the catch: keep your eyes open"). Dramatic irony
  (the viewer knows, a character doesn't) is fine.
- **No line contradicts the line before it** (VAR's "he wants a highlight" / "a goal that counts is boring").
- **The hero's entry line is strong**: his first line says who he is and what's wrong, with a joke or a sting.
- **The hero's problem plus stake by ~10 s.** World gags and side characters don't count.
- **Cut slow lines.** A slow line moves the hero's problem, lands a joke that pays off, or pays off a plant, or it goes.
- **No one-off side characters** (used once, never back), unless it's the best joke in the script.

**Tone rule:** **Advertiser-safe, not babyish** (owner, Dec 18: "don't make it super kid-friendly… just make sure it doesn't swear… beep it out… we don't want to get demonetized… don't make it dumb"). Score down anything babyish or "dumb" as hard as anything unsafe. **Audience: kids AND teens (D14, Dec 18):** write so a 15-year-old would send it to a friend: dry, quick, a little dark, self-aware; fewer emoji; no "tucks me in"-style baby beats.

**Scoring v3 (Dec 18, from data):** the headline score is **weighted**: clarity, makes sense, tell-a-friend and hook ×2;
heart and momentum ×1.5; jokes, BOOM, outcome, finish and can-make ×1; bad guy ×0.5. Across 72 blind ratings, clarity
(+0.75) and makes sense (+0.71) predicted "I'd watch to the end" most; jokes (+0.22) and the villain (−0.02) barely did.
Jokes keep it fun, but **a story that's easy to follow and makes sense beats a funny one**. Report **Flow** = average of
clarity, makes sense and momentum on every scoreboard.

**FRESH** = the analyst would watch to the end, the average is ≥ 7, **heart ≥ 6 and tell-a-friend ≥ 7**.
**Anchors (rubric v2):** every panel round also scores 2 of the rival's hits blind, shuffled in. If they don't land
in the top half, the panel is miscalibrated: fix the rubric, not the scripts (`studio/research/panel_calibration.md`). **Tomatometer** = % of the panel voting FRESH.



## Output (JSON, one file per analyst)
Write `/home/user/erfan-portfolio/roblox-shorts/studio/scripts/2026-12-19/united/panel_r2/<your_role_slug>.json`:
```
{"analyst": "<role>", "scripts": {"<file stem, e.g. 01_two_of_my_brother>": {
  "scores": {"hook":0,"clarity":0,"bad_guy":0,"momentum":0,"jokes":0,"boom":0,"outcome":0,"finish":0,"makes_sense":0,"can_make":0,"heart":0,"tell_a_friend":0},
  "watch_to_end": true, "verdict": "FRESH or ROTTEN",
  "swipe_line": "exact line where you'd leave, or none",
  "sag": "where it stops changing / where it picks up",
  "switch": ["top 3 'switch this' notes, each quoting the exact line"],
  "why": "one sentence"}}}
```
Score both scripts (file stems B_red_devils_v2 and B_red_devils_v3). Be honest and specific; quote lines.

**Soccer guardrails (09 and 11 only):** parody of public figures is allowed inside an obviously fictional "In this world" story; no invented real quotes, stats or claims of real misconduct (rigging, bribes, crimes); fan-opinion lines ("half the internet says…") are fine. Flag anything that crosses the line.


## This round: Red Devils FC roast (D16 soccer)
Scripts: `united/drafts/A_red_devils.txt` and `united/drafts/B_red_devils.txt`. Owner ask: roast Manchester United's real 2026-27 slump (cartoon parody "Red Devils FC", red kit), controversial enough to get comments from every club's fans, never naming or accusing real people. The beats come from real news this season (loss to a promoted side on opening day, 4-1 to a lake-town club in Europe, manager fired, 4-0 home loss, fans blocking the bus and a 95-minute late kick-off, one league win treated like a trophy, then 19th). Also judge: would a football fan aged 12-15 recognise the club instantly and comment? Would a United fan want to argue back? Any line that crosses from roasting results into accusing real people is a hard fail (Production Analyst).

## Round 2 (owner notes)
Scripts: `united/final/B_red_devils_v2.txt` and `united/final/B_red_devils_v3.txt` (round 1's winner, B, rewritten two ways). The owner now NAMES the real club and the real opponents (his call: every line is about this season's real results, which is allowed; still no real people named or accused). v3 also tries to rhyme more and keeps B's original scene order, because the owner felt v2 "moved parts around way too much". Tell us: which order flows better, do the rhymes help or feel forced (quote them), do the real team names make it hit harder, and any line that still sags. Add a field "prefer": "v2" or "v3" with one sentence why.
