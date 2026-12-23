# Blind panel: Challenge #1 "Track the Golden Egg" (v1), Dec 23

**Script:** `01_track_the_egg.md` (v1). **Goal:** a video with no weak metric (stayed 70%+, watched 95%+, lots of comments) to get past the ~1,200-view wall.
**Rubric (1–10):** (a) first-second stop power, sound off · (b) clarity for a 10-year-old · (c) watch-to-end / rewatch pull · (d) comment pull · (e) subscribe pull · (f) fairness/honesty · (g) production risk (10 = safe to build in Blender in ~18 s).
**Calibration warning** (`research/panel_calibration.md`): this panel has over-scored our own scripts before, and differences under ~0.4 are noise. Treat a PASS as "safe to build", not "will hit".

## v1 scores
| Judge | a | b | c | d | e | f | g | Avg |
|---|---|---|---|---|---|---|---|---|
| 1. Kid Viewer 10–12 | 8 | 6 | 8 | 8 | 5 | 5 | 7 | 6.71 |
| 2. Teen Viewer 13–15 | 7 | 7 | 7 | 7 | 4 | 4 | 7 | 6.14 |
| 3. Retention Analyst | 8 | 6 | 8 | 7 | 5 | 5 | 7 | 6.57 |
| 4. Comedy/Engagement Scout | 7 | 7 | 7 | 8 | 5 | 6 | 7 | 6.71 |
| 5. Production Analyst | 7 | 7 | 7 | 7 | 5 | 4 | 5 | 6.00 |
| 6. Head Critic | 7 | 6 | 8 | 8 | 5 | 4 | 6 | 6.29 |
| **Panel** | 7.33 | 6.50 | 7.50 | 7.50 | 4.83 | 4.67 | 6.50 | **6.40** |

**Lowest single score: 4** (Teen subscribe; Teen, Production and Head fairness). **Verdict: FIX.**

The format is right: no gender gate on watching, the answer needs the whole video, and the comment ask is built in. The execution breaks the one promise a tracking challenge makes: **you can actually track it.**

## Judge 1: Kid Viewer (10–12)
- **Swipe moment: 1.8 s.** "It cut to Kai and Mia's faces while the nests were moving. I lost the egg already, so why keep going?"
- Also: "If the egg sits in an open nest I can just see it. What am I tracking?" And at 16.5, "Wrong? Watch it again": "How do I know I'm wrong? You never told me."
- **Best fix (replacement lines):**
  - 1.8 | Kai and Mia shrink into the bottom corners; the nests stay full screen | "Boys versus girls. Who tracks better?"

## Judge 2: Teen Viewer (13–15)
- **Swipe moment: 0.0 s.** "ONLY 1% CAN TRACK IT" is the oldest bait on Shorts. I'm 14; I know it's made up. And at 8.0 the "whip blur" means it *can't* be tracked, so the 1% is rigged. I'd comment "rigged" and leave."
- Subscribe 4: "Nothing in the video tells me why I'd follow. The 'answer tomorrow' is only in a pinned comment I'll never open."
- **Best fix (replacement lines):**
  - 0.0 | Dome 2 lifted, egg glowing, big arrow. Caption: **TRACK THE EGG 🥚** | "The egg is under TWO. Don't lose it."
  - 14.5 | add under the comment caption: **ANSWER TOMORROW 🔔** | "…Answer tomorrow!"

## Judge 3: Retention Analyst
- **Swipe moment: 1.8 s.** The split screen pulls the nests off screen during the first swaps. Anyone who loses the egg in the first 3 s has no reason to stay, and that's the exact window where stayed-to-watch is decided (our BvG pair lost half the feed there).
- At 0.0 the nests are "ALREADY sliding" as the egg drops. On the first play nobody has their eyes set yet, so they miss the start: an unfair start costs stayed % *and* makes the loop feel like a trick. Stop power comes from the arrow and the challenge, not from skipping the setup.
- "Faster!" at 8.0 with blur sets up a rewatch that won't help (you can't track blur on a rewatch either), so watched % past 100 depends on the shuffle being genuinely trackable.
- **Best fix (replacement lines):**
  - 0.0 | Dome 2 lifted for 1 s, egg visible, arrow | "The egg is under TWO. Don't lose it."
  - 1.0 | Dome slams shut; shuffle starts at once | "Boys versus girls. Who tracks better?"

## Judge 4: Comedy/Engagement Scout
- **Swipe moment: 12.0 s** (a dip, not a swipe): Kai and Mia point at different nests, but nobody says which, so it's a missed debate. Name their picks and make both of them wrong: viewers who tracked it will pile in with "they're BOTH wrong 💀 it's 3", which is the best comment bait there is.
- The thief has no beat: "did he just take it?!" and then he… puts it back. No payoff, and it reads as a cheat.
- **Best fix (replacement lines):**
  - 6.0 | The thief's gloved hand swaps two domes himself, fully visible, then wags a finger | "The thief moved one! Did you see it?"
  - 12.0 | Kai points at 1, Mia at 2 (both wrong) | "Kai says one. Mia says two. Who's right?"

## Judge 5: Production Analyst
- **Swipe moment: 8.0 s.** "A whip blur, but every move visible" is a contradiction the renderer will settle the wrong way. Motion blur on identical gold objects merges them; at 5 swaps in 4 s, two domes cross and overlap.
- **Biggest build bug:** an egg *in* an open nest is visible from a 3/4 camera. Either the egg shows (no challenge) or the camera has to be side-on (nests become flat lines). Use closed domes.
- The thief "lifts a nest… puts it back" needs a hand rig plus an egg reveal decision (does the egg show when lifted? If yes, it's free info; if no, it's an empty nest and "did he take it?" is a lie).
- Split screen + 3 animated nests + thief hand in 18 s is doable, but the split screen is the costliest part and the part that hurts the video, so cut it.
- **Best fix (replacement lines):**
  - 8.0 | Swaps 7–10, fastest, each a clean curved slide ≥ 0.35 s, no blur, no overlap, no camera cut | "Fastest round!"
  - Build rule: closed dome covers; a fixed swap table with the final position checked frame by frame.

## Judge 6: Head Critic
- **Swipe moment: 1.8 s** (agrees with Kid and Retention): the nests leave the screen.
- **Fairness is the killer (panel 4.67).** A tracking challenge lives on trust. Today's version has: a fake "1%" stat; a planned fake "7% of boys" stat in the pinned reply; an untrackable blur; open nests; a hidden lift; and "Wrong?" when nobody can know. Kids who feel tricked comment "rigged", don't subscribe, and don't come back tomorrow, which kills the one sub hook we have.
- **Subscribe pull is the weak metric (4.83).** "Answer drops tomorrow" is a real reason to follow, but it's hidden in a pinned comment. Say it on screen.
- **Best fix (replacement lines):**
  - 14.5 | **COMMENT: number + B or G** ("3 G 💖") + **ANSWER TOMORROW 🔔** | "Comment your number, and B or G. Answer tomorrow!"
  - 16.5 | Thief drums on the domes; hard cut to frame 1 | "Not sure? Watch it again."
  - Pinned answer: real counts only, never invented percentages.

## Head Critic verdict on v1
- **Average 6.40, lowest 4. FIX.**
- **Top 3 fixes:**
  1. **Make it actually trackable:** closed domes, nests on screen the whole time (Kai and Mia as corner reactions, no split screen), a 1-second "egg is under TWO" start, no blur.
  2. **Kill the fake bits:** no "Only 1%", no invented percentages, the thief's move is a visible swap (not a hidden lift), "Not sure?" instead of "Wrong?".
  3. **Put the follow hook and the debate in the video:** "Kai says one, Mia says two" (both wrong), and "ANSWER TOMORROW 🔔" on screen.

## v2 script (clean copy in `01_track_the_egg_v2.md`)
| Time | Picture | VO / on-screen |
|---|---|---|
| 0.0 | Close on 3 gold domes. Dome 2 lifted, egg glowing, big arrow. Caption **TRACK THE EGG 🥚** | "The egg is under TWO. Don't lose it." |
| 1.0 | Dome 2 slams shut; swaps 1–3, slow and clean | "Boys versus girls. Who tracks better?" |
| 3.5 | Swaps 4–5, faster; Kai and Mia's eyes follow in their corners | "Faster…" |
| 6.0 | The thief's gloved hand swaps two domes (swap 6, visible), wags a finger | "The thief moved one! Did you see it?" |
| 8.0 | Swaps 7–10, fastest, clean slides, no blur or cut | "Fastest round!" |
| 12.0 | Stop. Domes glow 1, 2, 3. Kai points at 1, Mia at 2. **WHICH DOME? 1, 2 or 3** | "Kai says one. Mia says two. Who's right?" |
| 14.5 | **COMMENT: number + B or G** ("3 G 💖") + **ANSWER TOMORROW 🔔** | "Comment your number, and B or G. Answer tomorrow!" |
| 16.5 | Thief drums on the domes; hard cut to frame 1 (loop) | "Not sure? Watch it again." |
Answer (build only): dome 3. Every line is also a burned caption.

## v2 quick re-score
| Judge | a | b | c | d | e | f | g | Avg |
|---|---|---|---|---|---|---|---|---|
| Kid Viewer | 8 | 9 | 9 | 9 | 7 | 9 | 8 | 8.43 |
| Teen Viewer | 8 | 8 | 8 | 8 | 6 | 8 | 8 | 7.71 |
| Retention Analyst | 9 | 9 | 9 | 8 | 6 | 9 | 8 | 8.29 |
| Comedy/Engagement Scout | 8 | 9 | 8 | 9 | 7 | 8 | 8 | 8.14 |
| Production Analyst | 8 | 9 | 8 | 8 | 6 | 9 | 8 | 8.00 |
| Head Critic | 8 | 9 | 9 | 9 | 6 | 9 | 8 | 8.29 |
| **Panel** | 8.17 | 8.83 | 8.50 | 8.50 | **6.33** | 8.67 | 8.00 | **8.14** |

**v2: average 8.14, lowest 6 (subscribe, three judges). Final verdict: PASS**, but only just.
- **Remaining weak spot: subscribe pull (6.33).** A one-off shell game is a reason to comment, not to follow. It only turns into subs if "answer tomorrow" really happens: post the answer Short (or the pinned reply plus Challenge #2) within 24 h, every time, so the promise is kept.
- **Build gate before posting:** a 10-year-old who hasn't seen it watches once at full speed. If they can't track it, slow swaps 7–10. Fairness is what this video stands on.
- Calibration note: 8.14 is within noise of 8.0 on a panel known to flatter our scripts. The real test is stayed % at 240 views (target 70%+).
