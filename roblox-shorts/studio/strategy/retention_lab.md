# Retention Lab: a standing test loop for average view duration (owner, Dec 22)

**The owner's words:** "How can we improve view duration? The strategist and researcher should be proactive and find things to test to make that number improve."

**Owns it:** the Retention Strategist (runs the tests). The **Hit Breakdown Analyst** and **Trend Spotter** bring the ideas. The **Performance Analyst** reads the results. The Channel Strategist reports to the owner.
**The number:** average percentage viewed (APV). Today we sit at ~40–64%. **Target: 75% by Jan 15, 85% by Feb 1** (NORTH_STAR rung 2). Second number: % still watching at 0:30.

The RETENTION_PLAYBOOK says what we believe. This file is the **loop that proves or kills it.**

## The weekly loop (nobody waits to be asked)
| Day | Who | Output |
|---|---|---|
| Mon | Hit Breakdown Analyst | 3 Shorts in our niche with 1M+ views from the last 14 days. For each: a beat map of the first 15 s (what changes every second), the shot length, where the hook lands, and how it ends (loop or not). **One testable hypothesis each.** Public pages only; never commit rivals' video, images or full transcripts. |
| Mon | Retention Strategist | Turns the best hypothesis into a test card at the top of the backlog below. Retires tests that already have a verdict. |
| Every episode | Writers + Hype Editor | Each episode carries **exactly one test** (its metadata says `Test: T#, arm A/B`). Everything else follows the playbook. |
| 24 h after each post | Performance Analyst | Reads APV, 0:30 and stayed-to-watch from the owner's export, logs it in `AB_TESTS.md` next to the test arm. |
| Sun | Retention Strategist + Channel Strategist | **Verdict:** a test with 3+ episodes per arm and an APV gap of 8+ points becomes a playbook rule. Under that, it keeps running. Anything else is noise. The owner gets 3 lines: what we tested, what won, what changes. |

## Data: one export a week from the owner, not screenshots
The free API key can't see watch time; only Studio can. To keep it light, **once a week (Sunday)**:
- Go to YouTube Studio → **Analytics → Advanced mode → Content**, filter **Shorts**, last 28 days.
- Add the columns **Average percentage viewed**, **Stayed to watch** and **Average view duration**.
- **Export** to CSV and drop the file in the chat.

That single file gives the lab every video's numbers. Retention curves for the two newest videos still need a screenshot.

## Test backlog (one variable each, 0 extra credits unless noted)
| # | Test | Arm A vs arm B | Why we think it works |
|---|---|---|---|
| T1 | **Loop ending** | The last line flows into line 1 vs an ending question | Viral Shorts get past 100% APV through rewatches; our ends drop to 35–40% |
| T2 | **Cold open** | Open on 2 s of the climax ("…and that's how I ended up in the fridge"), then the rule, vs rule-first | It opens a question the viewer must stay to close; common in 1M+ story Shorts |
| T3 | **Cut speed** | A new shot every ≤ 1.5 s vs ~2.5 s (same narration, re-edit only) | Visual change holds the eye in the 0:03–0:30 leak |
| T4 | **Mid-video re-hook** | A twist line at 45–55% of the runtime ("But that wasn't even the worst part.") vs none | Our curve sags in the middle; a promise resets attention |
| T5 | **Length band** | 55–65 s vs 80–90 s (alternate episodes; the same writer pool) | APV is a percentage, so shorter is easier, but the rivals' 2:30 videos prove story can carry length. Find our sweet spot |
| T6 | **Hook form** | "In this world, [rule]" vs a question ("What if every sneeze teleported you?") | Our two best open on the rule; test whether a question stops more swipes |
| T7 | **Captions** | Big centered word-by-word captions (current) vs 2–3 words with one key word coloured | Readable captions hold silent viewers |
| T8 | **Topic with a fanbase** | A named, followed topic (a club, a Roblox game update, a trend) vs a pure invented world | United and today's "Kids Keep Disappearing" kept getting pushed; possibly a clearer audience match, not only APV |

**Right now:** T1 and T8 first. T1 because it costs nothing and has the biggest ceiling (rewatches). T8 because two of our three longest pushes were topic-led.

## The rules that keep it honest
- **One change per episode.** Two changes at once mean we learn nothing.
- **No result from under ~500 views** counts as more than a hint.
- **Write the prediction before posting** (the Performance Analyst's job). A miss is logged, not hidden.
- **Winning tests become playbook rules within 24 hours,** and the Beat Doctor and Hype Editor check them on every script.
