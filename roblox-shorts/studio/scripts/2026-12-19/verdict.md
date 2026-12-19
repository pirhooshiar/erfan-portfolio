# Verdict (Dec 19 factory round: 11 scripts, 7 analysts + Line Checker)

| Rank | Script | Tomatometer | Avg | Line Checker | Note |
|---|---|---|---|---|---|
| 1 | 01 Two of My Brother (spooky + heart) | 7/7 FRESH | 7.75 | 8 tight | **Monday main** (owner asked for horror, heart or funny) |
| 2 | 02 I Always Win (superpower) | 7/7 | 7.60 | 7 needs trim | backup: plug "why not rip the ticket?" |
| 3 | 05 Whoever Steals Keeps (villain) | 6/7 | 7.51 | 7 | best tell-a-friend twist; fix "Kai could steal it back" + 26-31 s stall |
| 4 | 09 Goat in Earmuffs (soccer, fictional) | 6/7 | 7.23 | 8 | bank |
| 5 | 04 Ducks Vote Tsunami | 5/7 | 7.07 | 7 | math 401 vs 400; "I Rig It" title risk |
| 6 | 03 Lunch Tastes Like | 5/7 | 6.99 | 8 | bank |
| 7 | 10 Locked In Friday | 4/7 | 7.06 | 8 | "keep my secret" deal + vent crawl: ad-safety risk |
| 8 | 06 One Wish Unicorn | 3/7 | 7.10 | 8 | most heart, low tell-a-friend |
| 9 | 08 Trending Dance | 1/7 | 6.87 | 7 | ending "hater?" never set up |
| 10 | 07 Worst Kid Grade | 0/7 | 6.64 | 8 | 28 s joke gap |
| 11 | 11 Messi Steals Gold (Part 2) | 0/7 | 6.04 | 6 | ROTTEN: needs Part 1 to follow; "the other half is still counting" next to a cartoon theft reads as a real player's real awards being stolen (all 7 flagged the guardrail) |

**Batch-wide finding:** 10 of 11 spoke the debate question aloud as the last line; every analyst wants it in the pinned comment only. `check_story.py` now accepts a `# Pinned comment:` header in place of a spoken question.

## 01 final edits (Editor)
- Cut: "So: Nice Cal and Mean Cal." (label), "It was always him." (over-explains the light), the spoken question.
- Fixed: "Real Cal calls me Shrimp" -> "Cal calls me Shrimp" (he can't know yet); where the parents are ("Mom and Dad slept in the car. In case.").
- Added: one dry joke in the 41-72 s gap ("Then he ate my cereal. Out of the box.").
- Production: clock times only in VO / edit captions, never AI-drawn; light switch as a medium shot, no hand close-up.
Final: `final/01_two_of_my_brother.txt`, ~300 words (~70 s). Pinned: "Real brother or better brother? 🔦 / 😇"
