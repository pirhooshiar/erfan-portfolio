# Script Factory: 10 scripts a day → 1 main + 1 backup, always a week ahead

**Owner, Dec 17:** "Instead of the writers sitting on their ass, let them create 10 scripts a day… just the
script, no voiceover. A bunch of audience agents, like Rotten Tomatoes, check flow, story, plot… and give
feedback on what to switch. Another one picks the best: 10 down to 3. A story critic takes 3 to 2, another
critic decides, the editor refines, and the critic gives the thumbs up: great hook, great plot, great story
building, great outcome, great finish. So we always have scripts ready: next week's main plot for every day,
plus a backup for the days we post 2. All the managers make sure it happens; the boss motivates everyone."

**Cost: 0 credits** (text only). Voice, images and clips are made only for a script on the slate, on its day.

## The line (runs every day in the 7:41 AM run, before production)
| Step | Who | Does | Output |
|---|---|---|---|
| 1 | **Writers' Pool** (10 Script Writers, one script each) | 10 new scripts. Each starts with `# Action: ___ (lever: ___)`, ~200–300 words, follows the beat map (`managers/hype_editor.md`) and LESSONS → Writers' Room. **Variety rule:** the 10 cover at least 5 themes (funny, spooky, heart, superpower, school, family, mystery…), no premise from `IDEAS.md [used]` or past episodes, at least 3 from the IDEAS bank and at least 3 brand new. **At least 3 built on a current trend** from `studio/research/roblox_trends.md` (mechanic, never a game's name). **At most 1 school-bully villain**; rotate villain types (LESSONS → Writers' Room); 1–2 feature the recurring main villain, **The Rulemaker** (D12; BLOKKO_SERIES.md). | `studio/scripts/<date>/drafts/NN_slug.txt` |
| 2 | **`check_story.py`** | Filler, repeats, CTA rules. A FAIL goes back to its writer once, then is dropped. | — |
| 3 | **Audience Panel** (4 Script Analysts: Kid Viewer, Story Analyst, Retention Analyst, Production Analyst) | Each scores every script on the 10-point rubric below, votes **FRESH or ROTTEN**, and writes the top 3 "switch this" notes. | `studio/scripts/<date>/panel/<analyst>.json` |
| 4 | **Shortlister** | `python3 pipeline/tomatometer.py studio/scripts/<date>` ranks by Tomatometer (% FRESH), then average score; keeps the **top 3** (breaks ties for variety: not 3 of one theme). | `shortlist.md` |
| 5 | **Story Critic** | Deep review of the 3: what's best, what's weak, line by line. Picks **2**. | `critic.md` |
| 6 | **Script Editor** | Rewrites the 2 with every critic note + the panel's "switch" notes. Runs `check_story.py`. | `final/<slug>.txt` |
| 7 | **Head Critic** | Final read. **Certified Fresh** only if all 9 story criteria score ≥ 8 (great hook, great plot, great story building, great outcome, great finish). Otherwise back to the Editor (max 2 rounds; then the script goes to the bank as "almost"). Ranks the 2: **main** vs **backup**, and says whether a 3rd post that day is worth it. | `verdict.md` |
| 8 | **Slate Keeper** | Puts Certified Fresh scripts on `studio/scripts/SLATE.md`: next 7 days, each day **main + backup**. Best ones first; spreads themes across the week; keeps the A/B test plan (`AB_TESTS.md`) in mind. | `SLATE.md` |

When the slate is full 7 days ahead, the pool still writes 10 a day; new winners replace weaker slate
entries or go to the bank (`studio/scripts/BANK.md`). Unused Certified Fresh scripts never expire.

## The rubric (each 1–10, every analyst)
1. **Hook:** the first 3 s make a kid stop scrolling ("In this world…" rule, instantly clear).
2. **Clarity:** a new viewer understands the rule, the hero and his problem within 10 s. No recap needed.
3. **Bad guy:** a clear villain (or problem with a face) by 20 s.
4. **Momentum:** from 0:30 to 1:10 every line moves the plot. No stalling, repeating, mood-only lines.
5. **Jokes:** dumb jokes kids like, about one every 10 s, in the middle too.
6. **BOOM:** a twist/reveal that surprises but makes sense.
7. **Outcome:** the trade-off/payoff feels earned; the hero wins with something only he has.
8. **Finish:** the last line triggers the hidden CTA (never asks for likes/subs/comments/follows).
9. **Makes sense:** no logic holes a 10-year-old would call out in the comments.
10. **Can we make it:** pure Roblox look, ≤ 4 main characters, no hand close-ups, kid-safe (no gore, no
    injury or death of kids), ~30 shots, no real brands. *(Production Analyst weighs this most.)*

**FRESH** = the analyst would watch to the end and the average is ≥ 7. **Tomatometer** = % of the panel voting FRESH.

## The panel (different jobs on purpose, so they don't just agree)
- **Kid Viewer (age 9–12, plays Roblox every day):** where would I swipe away? What's funny? What's confusing?
- **Story Analyst:** plot logic, beat map timing, setup → payoff.
- **Retention Analyst:** first 3 s, the 30–40 s danger zone (where ep01–06 lost ~40%), pace, the ending loop.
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
