# Hiring log

| Date | Hired / retired | Department | Why |
|---|---|---|---|
| 2026-12-16 | Head Writer, Art Director, Producer (first managers) | Writers' Room, Art, Operations | Owner asked for review gates |
| 2026-12-17 | Data Manager + Analyst | Audience & Growth | Owner wants decisions from data |
| 2026-12-17 | Comment Manager | Audience & Growth | Owner: comments drive engagement |
| 2026-12-17 | Studio Director | Top | Owner wants a studio with a big manager who hires and keeps everyone on track |
| 2026-12-17 | Animation Lead + Clip Animator + Motion QA | Animation (new department) | Fully animated format (Grok Video Lite) needs its own owner and quality gate |
| 2026-12-17 | Release Scheduler | Audience & Growth | Posting time was guessed; the Realtime chart showed a 9 AM–3 PM window |
| 2026-12-17 | Trend Scout / Hook Scout | Writers' Room | Type C needs a steady supply of proven hooks |
| 2026-12-17 | Pipeline Mechanic | Operations | The hook-card bug shipped once; someone must own tool bugs |
| 2026-12-17 | Packaging Lead | Packaging (new department) | Titles and thumbnails had no single owner; the title data says "In This World" wins |

## Dec 17, 11:55 AM ET: a Manager for every department (owner request)
| Hire | Department | Why |
|---|---|---|
| Animation Manager | Animation | Owner: every department needs a full manager. First rule owned: every paid clip plays in the cut (the Zack laugh was left out of ep06). |
| Sound & Edit Manager | Sound & Edit | Same; owns hook card, captions, checks. |
| Packaging Manager | Packaging | Same; owns title, thumbnail, caption. |
| Operations Manager (was Producer/Main Manager) | Operations | Same; does the pre-check, the Director now approves. |
| Ops Lead | Operations | Runs Budget Keeper, Pipeline Mechanic, Archivist day to day. |
| Renamed | | Story Manager → Writers' Room Manager; Visual Manager → Art Manager (Art Director → Art Lead); Data Manager → Growth Manager; Comment Manager → Community Lead. |
| Studio brain | Director | `studio/brain/`: LESSONS, DECISIONS (scored predictions), FEEDBACK (Director → one manager). |

## Dec 17, 12:05 PM ET: Strategy department (owner request)
| Hire | Department | Why |
|---|---|---|
| Strategy Manager | Strategy (new) | Owner wants someone thinking about where the channel goes next, not just today's Short. |
| Compilation Strategist | Strategy | Owner: 10–12 min "In This World" compilations from our Shorts. |
| Gameplay Strategist | Strategy | Owner: a gameplay strategy; the studio should come up with what that looks like. |

## Dec 17, 1:30 PM ET: Channel Researcher (owner request)
| Hire | Department | Why |
|---|---|---|
| Channel Researcher | Strategy (under Strategy Manager) | Owner asked to study the two fastest-growing rivals' storytelling (The Bloxy Productions, ~0→500K subs in ~2.5 months; Team Deam): how they keep viewers invested, keep a story going, and how fast they grew. Weekly Sunday pull; output `studio/research/rival_storytelling.md`. |

## Dec 17, evening: Hype Editor (owner request)
| Hire | Department | Why |
|---|---|---|
| Hype Editor | Writers' Room (under the Writers' Room Manager; also checks the Voice) | Owner: "monitors the script writer and the narrator to make sure the story is moving along… hook, what's going on, who's the bad guy, hype it up, boom, then the trade-off… making sure the CTA is in it." Our openings are strong but middles go dull. Tool: `pipeline/check_story.py`. Brief: `managers/hype_editor.md`. |

## Dec 17, night: Writers' Room upgrade (owner: "put more people on, create better agents… don't wait for me to approve")
| Hire | Department | Why |
|---|---|---|
| 5 genre desks (Comedy, Spooky, Heart, Superpower, Villain), 2 writers each | Writers' Room | Replaces the generalist pool, so scripts aren't one-dimensional. Each writer gets a forced constraint. |
| 5 Genre Critics (on call) | Writers' Room | One per desk; a weighted score + the 3 best fixes as rewritten lines. |
| Punch-up Writer | Writers' Room | One jokes-only pass: a joke every ≤ 10 s; the running gag pays off. |
| Kid Viewer 11–13, Comedy Scout | Audience Panel | A second age and a joke counter; every panelist names the swipe line and the sag. |
| Story Researcher | Writers' Room | Reads rival transcripts weekly; keeps `rival_playbook.md` (the 8-step engine) current. |
Tools: methods adapted from 4 vetted open-source repos (Dramatron, story-skills, claude-shorts-skills, DOC v2); credits are in `writers_engine.md`. Nothing downloaded or run. One repo was rejected (it uses a real creator's name and its stars came from an older project).

## Dec 17, night: Roblox Trend Researcher + villain variety (owner request)
| Hire | Department | Why |
|---|---|---|
| Roblox Trend Researcher | Strategy (under the Strategy Manager) | Owner: "Have a researcher that does themes on the game. What is the new gameplay stuff that's going on that's super popular? Maybe we could animate that stuff." Weekly pull to `studio/research/roblox_trends.md`; 3 of every 10 factory scripts are trend-based; mechanics only, no game names or characters. |

Plus the rule change: at most 1 school-bully villain per factory round, and a recurring main villain (`studio/strategy/main_villain.md`; the owner picks).

## Dec 17, evening: Test Planner (owner request)
| Hire | Department | Why |
|---|---|---|
| Test Planner | Audience & Growth (under the Growth Manager) | Owner: "a new agent that runs these A/B tests, comes up with little A/B tests, so I don't have to keep coming up with fresh new ideas based on stats and data." Owns `studio/brain/AB_TESTS.md` (rules + backlog; first backlog item: "In my town" opening, ep10+). |

## Dec 17, evening: the Script Factory (owner request)
| Hire | Department | Why |
|---|---|---|
| Writers' Pool (10 Script Writers) | Writers' Room | Owner: "instead of the writers sitting on their ass… create 10 scripts a day, just the script." |
| Audience Panel: Kid Viewer, Story Analyst, Retention Analyst, Production Analyst | Writers' Room | "Audience agents, like Rotten Tomatoes… check the flow, story, plot… feedback on what to switch." Different jobs so they don't just agree. |
| Shortlister | Writers' Room | "Another one decides which out of these 10 are the best… bring it down to 3." (`pipeline/tomatometer.py`) |
| Story Critic | Writers' Room | "Out of the 3… decide 2." |
| Script Editor | Writers' Room | "The editor will refine it again." |
| Head Critic | Writers' Room | "Thumbs up: great hook, great plot, great story building, great outcome, great finish"; ranks main vs backup, says if a 3rd post is worth it. |
| Slate Keeper | Writers' Room | "Next week's main plots, the first one for each day… and the second one as a backup." Owns `studio/scripts/SLATE.md`. |

## Dec 19: 1M-View Hit Lab (owner: "the Director is in charge… keep coming up with agents that make these videos better")
| Hire / change | Department | Why |
|---|---|---|
| Growth Desk: Channel Strategist (Strategy Lead), Performance Analyst, Ideas Strategist, Trend Spotter | Strategy | Owner: strategists who guide and calm, own "how is today's post doing" and "what next", and parody live trends. Brief: `studio/strategy/growth_desk.md`. Compilation and Gameplay Strategists move to on-call. |
| Beat Doctor | Writers' Room | Gap #2 in `research/hit_gap_2026-12-19.md`: rivals hit a beat every ~5 s, ours stall 30–70 s. Fresh-eyes gate, separate from the Hype Editor. 2-week scorecard. |
| Channel Researcher → Hit Breakdown Analyst | Director's office | Runs the weekly 1M gap report with the Director. Repurposed, not a new head (team stays small). |
| Compilation Strategist → Long-Form Specialist | Strategy | Owner (Dec 19): weekly Saturday compilations and "a specialist who knows the math" of how long videos pick up. Promoted, not a new head. Playbook: `strategy/longform_playbook.md`. 2-week scorecard: Vol 2 views vs Week 1. |
