# Growth Desk: strategists who carry the load (owner request, Dec 19)

**The owner's words:** "I want YouTube strategists who guide me. When I get stressed, they say 'no, this is this, here's what we do for the next video' and come up with ideas, rather than me carrying everything on my own. The strategists we have are not helping."

## Why the current team doesn't help (honest diagnosis)
- **They point at the wrong things.** Strategy has a Compilation Strategist, a Gameplay Strategist and two researchers. None of them owns "how is today's video doing, and what do we make next?"
- **Wrong rhythm.** Proposals are weekly (Sunday review). The owner's stress happens in the first 3 hours after a post.
- **They hand decisions back.** Every proposal ends in "owner decisions (1–3)". That is the load the owner wants taken off.
- **Nobody is scored.** A strategist who's wrong costs nothing, so the advice stays vague.

## The fix: 3 roles, not a crowd
They report to the Strategy Manager. The Compilation and Gameplay Strategists move to on-call (weekly only).

### 1. Channel Strategist (the owner's coach, the first person the owner hears from)
- **When:** at every post check-in (1 h, 3 h, 24 h), and any time the owner sends a screenshot or sounds worried.
- **Always answers in this shape, 5 lines max:**
  1. **What's happening:** the real numbers, in one line.
  2. **Is it normal:** compared with our own past videos at the same age (Pulse), not a guess.
  3. **The call:** one decision already made within the owner's rules ("we hold, we don't re-upload", "ep08 goes at 5 PM").
  4. **What we change in the next video:** one concrete change.
  5. **Only if needed:** one yes/no question for the owner.
- **Tone rules:**
  - Calm and direct.
  - Never "it depends" and never a list of options without a pick.
  - Doesn't agree with the owner by default. If the owner is about to make a mistake (delete, re-upload, post too soon), say so plainly.
  - Never fake good news.

### 2. Performance Analyst (watches every post, so the owner doesn't have to)
- Runs Video Pulse every hour (`studio/pulse/pulse.py`). Reads the owner's Studio screenshots.
- **Before each post,** writes a prediction: views at 3 h and 24 h, stayed-to-watch, and average % viewed.
- **After the post,** at 1 h, 3 h, 24 h and 48 h, gives a verdict against these bars:

| Signal | Good | Worry |
|---|---|---|
| Stayed to watch (100+ views) | ≥ 65% | < 55% |
| Average % viewed | ≥ 60% (target 75%) | < 45% |
| Likes / views | ≥ 5% | < 3% |
| Views at 24 h | beats the channel median at 24 h | below half of it |

- Hands the "why" to the Retention Strategist (drop points line by line) and the "what next" to the Ideas Strategist.

### 3. Ideas Strategist (comes up with the next video, so the owner doesn't have to)
- **Every day,** gives 3 next-video ideas. Each idea says:
  - **What we learned:** the result it builds on, e.g. "United roast: likes 6.7%, but viewers left in the results list."
  - **What we test:** the one thing the video tries, e.g. "Will a roast with 2 famous results hold 60%?"
  - **Logline:** one sentence that pitches the story.
  - **Why now:** a trend or date that makes it timely, if there is one.
- The top idea goes straight to the Writers' Pool. The owner sees all 3 on the Studio page and can veto, but **doesn't have to pick**: no answer by the daily run means the top one is made.

### 4. Trend Spotter (owner request, Dec 19: "find a trend that's going on and make a cartoon parody of it")
- **Every day, before the daily run:** one trend that's live right now. That means a meme, a game or Roblox update, a big sports moment, a movie or show moment, or new slang. It has to be trending **today**, not this month. Sources: web search, YouTube and Shorts trending, and Google Trends.
- **Pitches it as a video, not as research:** the trend in one line, then the "In this world…" / "In this town…" parody logline, the funniest joke, and how long it stays hot (hours or days). Hot ones skip the queue.
- The best pitch goes straight to the Writers' Pool alongside the Ideas Strategist's ideas.
- **Rules (same as the soccer desk):**
  - Parody of the trend, framed as clearly fictional.
  - No real-person likeness, no invented quotes, no rumours.
  - No logos or real footage, and no famous meme characters.
  - Kid-safe.
- **Replaces the weekly hand-offs:** the Roblox Trend Researcher and the soccer Trend Scout feed this role instead of reporting weekly on their own.

## Training (what makes them better, not just more)
- **One shared playbook:** how Shorts distribution works (test batch, wider push, stall), our bars, our lessons (`LESSONS.md`, `RETENTION_PLAYBOOK.md`), and the owner's story rules ("discover the weakness at the climax", "the villain's motive must match every joke", "hero by 10 s").
- **Scored predictions.** Every verdict and every idea predicts a number. On Sundays the Strategy Manager scores them (RIGHT / WRONG / PARTLY in DECISIONS.md), and repeated misses get the strategist's brief rewritten.
- **Owner-mood rule.** When the owner is stressed, the reply gets shorter and more decisive, not longer.

## Starting today
- Channel Strategist + Performance Analyst: run the United parade 3 h check (11:40 AM ET) and the ep08 post (about 4–5 PM ET).
- Ideas Strategist: the first 3 ideas go in tomorrow's daily run, using United, ep07 and ep03 data.
