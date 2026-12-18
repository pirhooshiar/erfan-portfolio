# How the top "In this world" channel writes (Story Researcher, Dec 17)

**Source:** transcripts of 5 of the rival's top Shorts (11M–15M views each), pulled through Apify.
The transcripts stay out of the repo. This page describes their **structure** in our words. We never
copy their premises, lines or characters.

## The hard numbers
| | Rival top 5 | Blokko ep01–08 |
|---|---|---|
| Length | **2:30–2:50** | 64–92 s |
| Words | **600–690** | 200–290 |
| Speed | **~4.1 words/s** | ~3.1 words/s |
| Average sentence | ~7 words | ~10 words |
| "Beats" (something changes) | about every 5 s | about every 10 s, with stalls 30–70 s |

They tell **twice the story in a bit less than twice the time**. That's why nothing stalls: there is no room to.

## The engine: the same 8 steps in all 5 stories
| # | Time | Beat | What it does |
|---|---|---|---|
| 1 | 0–10 s | **Rule + 3 rapid examples**, each a joke that escalates ("…make a kid cry, 500. Cut the line at the bank, you just bought a boat.") | The world is clear and funny in 10 s. The examples ARE the jokes. |
| 2 | 10–20 s | **The catch**: the rule's fine print ("it only works by accident", "it works both ways", "once it's gone you never get it back") | Plants the thing that will pay off at the end. |
| 3 | 15–25 s | **"Everyone… except [hero]."** The hero breaks the norm: the nicest kid in a mean town, the one who abuses the rule, the one who doesn't believe. | In all 5. The hero is defined by how he's DIFFERENT from his world. |
| 4 | 25–60 s | **The ladder**: 4–6 quick mini-scenes, each one line plus a punchline, stakes rising (+$12 → +100 → +500 → +10,000 → owns the moon). Often a running device: timestamps ("Monday, 9:14 a.m."), a counter, a phone buzz. | No middle stall: every line is a new mini-event. |
| 5 | ~40–60 s | **The heart person**: someone small and real (a 6–7-year-old little sister in 3 of 5, a lonely teacher, the new kid). | Gives the story something to lose. |
| 6 | 60–100 s | **The rule backfires**: the world misreads him, he loses the heart person, and tries the WRONG fix (turns mean, gives up). | The middle is the **fall**, not a pause. |
| 7 | 100–140 s | **Realization + the catch pays off** (the fine print from beat 2 decides the ending: an "accident" that wasn't, the power given away). A **callback line** from earlier comes back with a new meaning. | The twist feels earned because it was planted. |
| 8 | last 5 s | **The rule restated, flipped**: "…in an evil world, being good is the most evil thing you can do." / "…it didn't need to be an accident." | The share line. It makes kids rewatch and comment. |

## What this teaches us about villains (owner: "don't be one-dimensional")
- In 2 of 5 the **hero IS the problem at first** (a prank king, a rumor king) and changes. That's the
  non-one-dimensional villain: a kid who's bad for a reason and learns.
- Bullies only appear as **side characters for one line**, never the main plot.
- They have a **recurring adult** (a rich, mean man) across episodes, the same idea as our Rulemaker.
- The real antagonist is often **the rule itself** and how the world misreads it.

## Heart beats jokes, but they use both
Every story is funny for 30 s, then turns emotional (lonely kids, a little sister, an orphan, a friend
who lets go). The jokes keep kids watching; the heart makes them share. Ours have had jokes or heart, rarely both.

## What we change (applies from the next Script Factory round)
1. **Writers use the 8-step engine** as the default beat map (see `managers/hype_editor.md`).
2. **Speed: ~3.8–4.2 words/s**, sentences ≤ 10 words. Liam can do it; `check_story.py` will measure it.
3. **"Everyone except ___"** by 25 s. **A plant in the first 20 s that pays off at the end.** A **callback line**.
4. **The middle is a ladder or a fall**, never a mood. 4–6 mini-beats, each with a punchline or a number.
5. **Heart person** in every story. A **one-line bully at most**; main conflicts come from the rule, the
   Rulemaker, or the hero's own flaw.
6. **Length test (needs owner OK: costs credits):** one 2:00–2:30 episode built on this engine vs our
   ~85 s. At 4 words/s a 2:20 story is ~560 words and ~45 shots, roughly 200–230 credits in pure Roblox.
