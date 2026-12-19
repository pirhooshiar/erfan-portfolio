# Script Factory: 10 scripts a day → 1 main + 1 backup, always a week ahead

**Owner, Dec 17:** "Instead of the writers sitting on their ass, let them create 10 scripts a day… just the
script, no voiceover. A bunch of audience agents, like Rotten Tomatoes, check flow, story, plot… and give
feedback on what to switch. Another one picks the best: 10 down to 3. A story critic takes 3 to 2, another
critic decides, the editor refines, and the critic gives the thumbs up: great hook, great plot, great story
building, great outcome, great finish. So we always have scripts ready: next week's main plot for every day,
plus a backup for the days we post 2. All the managers make sure it happens; the boss motivates everyone."

**Cost: 0 credits** (text only). Voice, images and clips are made only for a script on the slate, on its day.

**Dec 17 upgrade (owner: "put more people on, create better agents, make the story flow… don't wait for me"):**
every writer, critic and editor works from **`managers/writers_engine.md`** (the 8-step engine, outline first,
try/fail ladder, but/so lines, joke kit). The Writers' Pool is now **5 genre desks × 2 writers**, and the
Story Critic step uses **the genre critic for each script**.

## The genre desks (10 writers, 2 per desk; each writer gets a different forced constraint)
| Desk | Writes | Genre critic (on call) |
|---|---|---|
| Meme Comedy | dumb-funny worlds that make no sense, told dead serious; sound gags, number jokes, ragdoll-style chaos; our own silly characters, never famous meme characters; at most 1 slang word per script (`studio/strategy/series_plan.md` Lane B) | Comedy Critic: joke every ≤ 10 s? does the running gag pay off? |
| Spooky | real horror (advertiser-safe, not babyish), "something in the house isn't right" | Spooky Critic: scary but safe? a fair-play twist? |
| Heart | sibling / friend / lonely-kid stories with a twist | Heart Critic: is the loss real? is the ending earned, not sappy? |
| Superpower | powers with a price, trend mechanics (grow, steal, escape) | Power Critic: are the rules of the power clear? does the price bite? |
| Meme Comedy: **Roast lane** (D15, owner Dec 18) | "In this town, everybody ___. Except ___." with a CURRENT target: a team in a slump, an overhyped movie or game, a trend, new slang. Teen energy that kids get and a 20-year-old smirks at. 1 roast script per round (2 max). Title short with 1 emoji. **Guardrails:** roast the THING (a team's form, a movie, a trend), never a real person; no player/celebrity likeness, logos, crests, kits or real footage (team or movie names in jokes as parody only, art stays generic); no politics, tragedies or real crimes; no famous meme characters; kid-safe words ([BEEP] rule). The Trend Scout supplies 3 live targets a week (web search) | Comedy Critic + Teen Viewer: is the target current and would a 15-year-old quote the burn? |
| **Soccer** (D16, owner Dec 18) | Football/soccer comedy from **this week's real news** (a big club losing, a transfer saga, a derby, a record) plus the **Ronaldo vs Messi series**: "In this world, Ronaldo is the best player alive… and Messi wants him gone": a cartoon rivalry where Messi is a comic-book schemer, never accused of anything real. Also "In this town, everybody wins. Except [club in a slump]." **Guardrails (monetization is the line, D16):** parody of public figures only, clearly fictional "In this world" framing; **no sexual rumors, cheating, crimes, injuries, drugs, gambling or anything a real player could call defamatory**; no real club crests, league logos, sponsors or match footage (generic kits in club colors, shirt numbers OK); no hate, slurs or nationality jokes; roast results and form, not people's bodies or families. The Trend Scout (web search) brings 3 live soccer stories a week | Soccer Critic (fan of the game, 15–20): is the news current and is the joke one real fans would repost? Production Analyst signs off the guardrails |
| Villain | **The Rulemaker** episodes; the hero-is-the-problem arcs | Villain Critic: does he want something specific and get cleverer each move? |
Desks rotate who takes the 3 trend-based slots. **Series (D13):** the Spooky + Villain desks also write the Blokko
horror-mystery arcs (3 parts, back-to-back days; `series_plan.md`). The Head Critic may mark any great script
"series" if it can't fit in ~90 s; all its parts must be Certified Fresh before Part 1 gets credits. Max 1 school-bully villain across all 10.

## The line (runs every day in the 7:41 AM run, before production)
| Step | Who | Does | Output |
|---|---|---|---|
| 1 | **Writers' Pool** (5 genre desks × 2, one script each) | **Outline table first** (`writers_engine.md` §1), then the narration. 10 new scripts. Each starts with `# Action: ___ (lever: ___)`, ~200–300 words, follows the beat map (`managers/hype_editor.md`) and LESSONS → Writers' Room. **Variety rule:** the 10 cover at least 5 themes (funny, spooky, heart, superpower, school, family, mystery…), no premise from `IDEAS.md [used]` or past episodes, at least 3 from the IDEAS bank and at least 3 brand new. **At least 3 built on a current trend** from `studio/research/roblox_trends.md` (mechanic, never a game's name). **At most 1 school-bully villain**; rotate villain types (LESSONS → Writers' Room); 1–2 feature the recurring main villain, **The Rulemaker** (D12; BLOKKO_SERIES.md). | `studio/scripts/<date>/drafts/NN_slug.txt` |
| 2 | **`check_story.py`** | Filler, repeats, CTA rules. A FAIL goes back to its writer once, then is dropped. | — |
| 3 | **Audience Panel** (6 Script Analysts, plus the Soccer Critic on the soccer desk, each in its **own subagent with only its brief, the story rules below + the scripts, no other notes**: Kid Viewer 10–12, Teen Viewer 13–15, Story Analyst, Retention Analyst, Production Analyst, Comedy Scout) | Each scores every script on the 10-point rubric below, votes **FRESH or ROTTEN**, names the **swipe line** (the exact line where they'd leave, or "none") and **the sag** (where it stops changing and where it picks up), and writes the top 3 "switch this" notes. | `studio/scripts/<date>/panel/<analyst>.json` |
| 4 | **Shortlister** | `python3 pipeline/tomatometer.py studio/scripts/<date>` ranks by Tomatometer (% FRESH), then average score; keeps the **top 3** (breaks ties for variety: not 3 of one theme). | `shortlist.md` |
| 5 | **Genre Critics** (the one for each script's desk) + **Story Critic** | Each genre critic answers with the **weighted table + total + the 3 most valuable fixes as rewritten lines** (never a whole rewrite). Weights: Hook ×2, Momentum ×2, Jokes ×1.5, Finish ×1.5, rest ×1. The Story Critic compares and picks **2**. | `critic.md` |
| 6 | **Script Editor** + **Punch-up Writer** | Editor: applies the critic fixes; rewrites every join to But / So / Except; fills a sag with an inserted beat (`writers_engine.md` §4); checks each outline row really happens. Punch-up Writer: one pass for jokes only (≤ 10 s apart, running gag pays off). Runs `check_story.py`. | `final/<slug>.txt` |
| 7 | **Head Critic** | Final read. **Certified Fresh** only if the weighted total ≥ 8.0, no line below 6, and all 9 story criteria score ≥ 8 (great hook, great plot, great story building, great outcome, great finish). Otherwise back to the Editor (max 2 rounds; then the script goes to the bank as "almost"). Ranks the 2: **main** vs **backup**, and says whether a 3rd post that day is worth it. | `verdict.md` |
| 8 | **Slate Keeper** | Puts Certified Fresh scripts on `studio/scripts/SLATE.md`: next 7 days, each day **main + backup**. Best ones first; spreads themes across the week; keeps the A/B test plan (`AB_TESTS.md`) in mind. | `SLATE.md` |

**Owner rules for jokes and story (Dec 19, after ep13 United):**
- **Every fact gets a punchline right after it.** A fact on its own ("Kickoff ran an hour and a half late") is dead air. Turn it into a joke ("Our own fans blocked our bus. Best defending we'd seen all season."), the way "Como's on a lake. We sank." works.
- **Call back to an early line near the end** ("He'd been waiting since black and white").
- **Remind the viewer of the stake once in the middle**, just before the climax ("Grandpa's one loss from switching").
- **The hero does something in the last 10 seconds.** Never just narrate the ending ("I've been practising my throw.").
- No filler side-character setups; get to the point (owner).
The Punch-up Writer (step 6) checks these four for every final script.

Critics run as local background subagents (Agent tool), never as separate sessions — the owner sees every session in their sidebar.

When the slate is full 7 days ahead, the pool still writes 10 a day; new winners replace weaker slate
entries or go to the bank (`studio/scripts/BANK.md`). Unused Certified Fresh scripts never expire.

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

## The panel (different jobs on purpose, so they don't just agree)
- **Kid Viewer 10–12 and Teen Viewer 13–15 (play Roblox every day; D14, core audience 10–14 that must also work for 15):** where would I swipe away? What's funny? What's confusing? The younger one flags words that are too hard; the teen flags anything "cringe", babyish or lovey-dovey (cute endings, "tell me your fears" CTAs) and asks "would I send this to a friend?"
- **Comment & Share Analyst (added Dec 18):** scores comment_pull and share_pull (1–10): does the ending leave a two-sided debatable call kids can answer in 1–3 words? Is there a "that's so you" line worth sending to a friend? Writes the pinned comment (same question as the ending). Guardrails as in LESSONS ("a little controversial, the safe way").
- **Comedy Scout:** quotes every joke with its second-mark; flags any gap over 10 s.
- **Story Analyst:** plot logic, beat map timing, setup → payoff.
- **Retention Analyst:** first 3 s, the hero's problem plus stake by ~10 s, the 30–40 s danger zone (where ep01–06 lost ~40%),
  pace, slow lines, the ending loop. Never asks a writer to "state the rule where it's planted": a catch explained early
  is a slow line and spoils the climax (it broke VAR, Dec 18). Ask for a clue instead.
- **Soccer Critic (soccer desk only, D16):** football fan, 15–20: is the news current, would real fans repost the joke,
  is every football action stageable; flags invented quotes or stats in a real player's mouth.
- **Production Analyst:** can we animate it in the pure Roblox look on budget; storyboard risks (lines that
  name details a picture must show).

## Keeping the critics honest
Every Sunday the Test Planner compares each posted script's panel scores with its real numbers (retention
at 40 s, average % viewed, comments per 1k). If the critics loved a script that viewers left, the rubric
weights change and the lesson goes into LESSONS.md (Writers' Room).

## Who's in charge
- **Writers' Room Manager:** owns the line; the 10 drafts must exist by the end of each run.
- **Growth Manager:** owns the Test Planner's calibration and the slate's test slots.
- **Operations Manager:** checks the folders and SLATE.md exist each day; flags a missed day.
- **Studio Director ("the boss"):** reads the verdict, approves the slate, and calls out good work by name
  in DAILY.md (best writer of the day, sharpest analyst note) to keep the bar high.
