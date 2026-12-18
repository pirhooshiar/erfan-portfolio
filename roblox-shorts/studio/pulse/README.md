# Video Pulse: are we going up or down?

`pulse.py` runs every hour (in the Community Watch) and writes `pulse.json`, which the Studio page's
**Pulse** tab shows. Source: YouTube's public RSS feed (free, no key, no Apify): views + likes of the
last 15 uploads. `history.csv` keeps every hourly snapshot, so we can see direction, not just totals.

## Signals (per video)
| Signal | Means | Good or bad |
|---|---|---|
| **Breakout** | ≥ 1.5× our usual views at the same age (once enough hourly history exists) | Very good: YouTube is widening the audience |
| **Climbing** | Views per hour went up ≥ 30% vs the window before | Good: it passed a test round |
| **Second wave** | Older than 36 h and views per hour jumped 3×+ | Very good: YouTube re-pushed it (often after a newer video did well) |
| **Steady** | Views per hour about the same | Neutral |
| **Slowing** | Views per hour dropped by half or more | Bad if under 24 h old (failed a test round); normal after day 2 |
| **Stalled** | Under 1 view an hour | Bad if under 24 h old; normal after day 2 |

Engagement: like rate vs our channel median ("above" / "normal" / "below").

## What only YouTube Studio knows (owner screenshots)
The feed can't see these, and they're what YouTube uses most to decide whether to keep pushing a Short:
| Metric (YouTube Studio → the Short → Analytics) | Good sign | Bad sign |
|---|---|---|
| **Viewed vs swiped away** | Higher than our average; rising video to video | Lower than our average (the first second lost them) |
| **Average % viewed** | Near or over 100% (people rewatch / loop) | Under ~50% (story stalls; check the retention graph) |
| **Average view duration** | Going up across episodes at the same length | Going down |
| **Retention graph** | Flat line, bumps at re-hooks | A cliff in the first 3 s, or a slide at 30–40 s |
| **Subscribers per 1,000 views** | Going up | Going down |

These are general guidelines, not YouTube-published thresholds; the real benchmark is **our own average**.

## Alerts (pushed to the owner by the run that calls pulse.py)
`pulse.py` prints `ALERT …` lines only when a signal changes: any breakout or second wave, and
climbing / slowing / stalled on a video under 24 h old. The calling run sends those lines to the owner's
phone (PushNotification / SendUserFile summary), nothing else.
