# Gameplay strategy (Gameplay Strategist, Blokko Studio, 2026-12-17)

## Proposal in 5 lines
1. "Gameplay" for us means: **our "In this world" stories, narrated by Liam, over real Roblox obby gameplay** played by a Blokko-looking avatar.
2. It costs **0 Higgsfield credits** per Short. AI episodes cost ~150 each, and we have ~2,368 left (about 15 episodes).
3. The owner records **about 1.5 hours a week**. The studio writes, voices, cuts, captions and packages everything else.
4. Test it for 2 weeks: **6 gameplay Shorts**, posted next to the normal AI episodes.
5. The number that decides it: **the median 48-hour views of the gameplay Shorts compared with the AI episodes posted in the same 2 weeks.**

---

## What "gameplay" could mean here (6 options)

Our channel today: 6 AI-animated story Shorts, 43 subscribers, about 3,100 views in 48 h. ep02 (1,163) and ep03 (1,282) are the hits. The money problem is real. AI episodes cost 120–157 credits each (ledger.csv), and the plan gives about 100 a day.

### (a) Story over real gameplay ("Gameplay Stories")
The owner plays an obby or parkour game as a Blokko avatar (red hoodie, brown hair). Liam tells a new "In this world" story over it, with word-by-word captions and "Numbers". The hook card shows the rule.
- **Owner's time:** about 1.5 h/week. One-time: dress the avatar as Blokko (30 min). Then record 2–3 runs of 15–20 min a week. One recording can feed 3–4 Shorts.
- **What the AI studio does:** script (from IDEAS.md), narration, picking the best 60–70 s of footage, captions, hook card, music, title, thumbnail, post time. The Pipeline Mechanic adds a "gameplay" mode to `render.py` (footage instead of clips).
- **Cost:** 0 Higgsfield credits. One ElevenLabs narration per Short (we already pay for this). A thumbnail can be a frame from the footage (0 credits), or one image (about 2.5 credits). A free screen recorder (OBS, or Roblox's own recorder). Avatar clothes: free items, or a few Robux (unverified price).
- **Rights risk:** Low to medium. Roblox gameplay videos are everywhere on YouTube (YouTube says Roblox content passed 1 trillion views). But I could **not** read Roblox's current Terms, including the new "Screen Recording Additional Terms" (added in 2025). The help site was blocked here. So: "allowed" is my belief, not a checked fact. YouTube says pure gameplay with nothing added may not be monetizable. Our original story and voice on top is the "added value". Each game belongs to its own maker. We should credit the game in the description.
- **Kid-safety risk:** Other players' usernames and the chat can appear on screen. They may be kids. Fix: play in an empty or private server, hide the chat, and blur or cut any other player's name.
- **Upside (evidence):** "Story or rant over Roblox gameplay" is the most common Roblox Shorts format right now, according to several guides (ghostshorts, clippie, eklipse). These are tool sellers, so treat it as **unverified**. One French report says US channels in this trend get videos up to **9.7M views** (no channel named, unverified). The channel "Lana 100K" (Roblox stories) is listed at **533K subscribers and 220M total views** on a third-party tracker (nexlev, Nov 2026, an estimate). One guide claims the choice of background gameplay changes views by 40% or more (unverified).
- **Downside:** Our proven strength is "the rule is visible in frame 1" (ep02, ep03 vs ep04). Gameplay does not show the rule. The hook card has to do that job. The test will show if that is enough. It may also look like many other channels, so the story and Liam's voice must carry it.

### (b) Our own "In This World" obby in Roblox Studio
Each world rule is one level (the Lie level shrinks you; the Shadow level has a shadow that copies you). Story Shorts point to the game, and gameplay videos promote it.
- **Owner's time:** 20–40 h to build a first small version (my estimate; Roblox's own lesson covers the first stages of an obby in 1 hour). Then 2–4 h/week to fix and update.
- **What the AI studio does:** level design, Luau scripts, level text, store page text, a trailer. Someone still has to place the parts in Roblox Studio. That is the owner. (Roblox has AI and MCP tools for Studio. I believe we could connect them later, but I did not check it.)
- **Cost:** Roblox Studio and publishing are free. Ads inside Roblox cost Robux (optional). 0 credits.
- **Rights and safety risk:** Medium. Roblox does not allow "Roblox", "Blox" or a similar name in a game's title. "Blokko" may count as similar, so the game needs a different name (owner's call). A public game has chat and other kids. We would need the maturity questionnaire, moderation and safe settings. Our channel handle has "Roblox" in it, so we must say "not affiliated with Roblox" (Roblox asks this of channels that use the name).
- **Upside (evidence):** Big when it works. "Adley's YouTube Cartoon Obby" shows about **13.6M visits** (rotrends; the link to the channel's promotion is unconfirmed). But small creators report their promo videos get about **800–1,000 views** each (Roblox DevForum). With 43 subscribers we have no audience to send to a game yet. **Right idea, wrong time.**

### (c) "Play the episode"
After each AI episode, the owner plays an existing Roblox game that matches the rule (a shrinking game after "Every Lie"; a pet game after "Snail").
- **Owner's time:** 3–5 h/week (find a matching game each time, play, record).
- **What the AI studio does:** find candidate games, write a short story link-up, edit.
- **Cost:** 0 credits.
- **Risk:** Same as (a). Plus: a matching game will not exist for most of our rules, and popular games change and get taken down.
- **Upside:** It ties gameplay to our series. But it is harder and slower than (a), with no extra proof that it works.

### (d) Gameplay-style AI clips (no real game)
AI makes clips that look like gameplay (HUD, obby, first-person jumps).
- **Owner's time:** 0.
- **Cost:** Like a normal episode, 100+ credits. This does not fix the budget problem.
- **Risk:** It looks fake. Showing fake "gameplay" as real gameplay could mislead kids. AI is weak at steady game cameras and UI.
- **Upside:** None we can see that our current AI episodes do not already give us. **Not recommended.**

### (e) My addition: split screen, story on top, gameplay below
Top half: one AI still or a clip we already have. Bottom half: obby gameplay. This is the classic "story plus satisfying background" layout.
- **Owner's time:** the same recordings as (a).
- **Cost:** 0 credits if we reuse art we already have.
- **Use:** run it as a **variant inside the test of (a)**, not as a separate option. It lets us put a visible rule picture in frame 1.

### (f) My addition: "Which world would you survive?" gameplay polls
Blokko runs an obby while the narration lists 3 worlds. The caption asks "Which one would you pick?" The comment question is about the story, never about the viewer (no names, ages, schools or locations).
- Cheap comment bait (our comments are near zero). Fold into (a) as the end question, not its own format.

---

## Recommendation: (a) Gameplay Stories, with (e) as one variant

Why:
- It is the **only option that cuts the credit burn**. ~2,368 credits is about 15 AI episodes. Gameplay Shorts cost 0 credits.
- It is the format the niche says works best (unverified, but it shows up everywhere).
- The owner's time stays small (about 1.5 h/week).
- It keeps what makes us *us*: "In this world" stories, Liam, "Numbers", a boy lead.
- (b), our own game, is the later prize. If gameplay Shorts work and the channel grows past ~1,000 subscribers, the Studio writes the game plan.

### 2-week test plan
**Week 1 (Dec 18–24)**
- Day 1, owner (45 min): dress a Roblox avatar as Blokko (red hoodie, messy brown hair, normal skin, never yellow). Record **3 runs of 15–20 min** of one popular, colourful obby in an **empty or private server, chat hidden**. Drop the files in `episodes/gp01/raw/` (never committed).
- Studio: the Pipeline Mechanic adds a gameplay mode to `render.py` (footage, captions, hook card, "Numbers"). Plus a check: no other player's username on screen (a manual frame check by Motion QA for now).
- Writers' Room: 3 new stories from IDEAS.md (for example: "every lie grows your nose a block", "your height is how many people believe in you", "gravity switches off every Tuesday"). Same rules as always: hook ≤ 12 words, hero acts every 5 s, a twist.
- Post 3 gameplay Shorts: **2 full-screen gameplay, 1 split screen (e)**. Same posting window as AI episodes (8:30 AM–12:30 PM ET). The owner posts; we never post.

**Week 2 (Dec 25–31)**
- Owner: one more recording session (45 min). Keep the same game, or try a second one to see if the background matters.
- Post 3 more, using whichever layout did better in week 1.
- The Analyst logs each Short's views at 48 h, likes per 1k, and (if the owner sends Studio data) "viewed vs swiped away".

**The deciding number**
**Median views at 48 h of the 6 gameplay Shorts ÷ median views at 48 h of the AI episodes posted in the same 2 weeks.**
- **0.5 or more → keep it.** At 0 credits, half the views is a great deal. Run 3 a week as a second lane and slow AI episodes to save credits.
- **1.0 or more → make gameplay the main lane.** AI episodes become the special "big" episodes (the Blokko door series).
- **Under 0.25 → stop.** Write down why in LESSONS.md.
- Between 0.25 and 0.5: run one more week with the better layout and a new game, then decide. No longer.
(Six videos is a small sample. One viral Short can swing a median a lot, so we use the median, not the average.)

### Kid-safety and rules for this lane
- Empty or private servers only. Chat hidden. No other player's name or face shown.
- No asking viewers for any personal info. Comment questions are about the story ("A or Z?").
- No other brands in the stories. Name the game's maker in the description only.
- Add "Not affiliated with Roblox" to the channel description (Roblox's guidance for channels that use the name).
- Never post, never fake comments or accounts.

---

## Decisions only the owner can make
1. **Will you play and record about 1.5 hours a week for 2 weeks?** The test cannot run without this. It also uses your own Roblox account, so you are the one who agrees to Roblox's terms. Please glance at the "Screen Recording" part of Roblox's Terms of Use (I could not open it from here).
2. **Which game to record?** We can suggest bright, popular obbies, but you know what is fun to play and what looks good.
3. **Gameplay on this channel, or on a second channel?** My advice is the **same channel**, because 43 subscribers is too few to split. But it changes how Blokko looks to viewers, so it is your call.

## Sources (fetched 2026-12-17)
- YouTube blog, Roblox passes 1 trillion views: https://blog.youtube/culture-and-trends/roblox-1-trillion/
- Story/rant over Roblox gameplay as the top Shorts format (tool sellers, unverified): https://ghostshorts.com/blog/how-to-make-roblox-content-videos-tiktok-youtube-shorts-2026 , https://clippie.ai/blog/create-roblox-rant-videos-clippie-beginner-guide , https://ghostshorts.com/blog/best-roblox-gameplay-for-viral-backgrounds-2026
- French report on the Roblox story trend (9.7M views, unverified): https://www.ladn.eu/?p=641271
- "Lana 100K" tracker numbers (estimate): https://www.nexlev.io/youtube-stats/@lana100k
- YouTube, monetizing video game content: https://support.google.com/youtube/answer/138161
- Roblox Terms of Use (could not open; screen-recording terms exist): https://en.help.roblox.com/hc/articles/115004647846 and the DevForum update thread https://devforum.roblox.com/t/updates-to-the-roblox-terms-of-use-november-2026/4907620
- Roblox name/brand guidelines and "not affiliated" note: https://en.help.roblox.com/hc/articles/115001708126 , https://devforum.roblox.com/t/update-to-roblox-licensing-program-brand-guidelines/1843674
- Adley's YouTube Cartoon Obby visits: https://rotrends.com/game/5700197010
- Small-creator promo views (800–1,000): https://devforum.roblox.com/t/how-to-promote-game-on-social-media-better/3810383
- Roblox Studio is free; obby lesson: https://create.roblox.com/docs/education/lesson-plans/build-an-obby-lesson


---
## Director's verdict (Dec 17): PARTLY RIGHT, approved as a smaller test
- RIGHT: the money argument. AI episodes cost ~150 credits, gameplay Shorts cost ~0, and we have
  ~15 episodes of credits left. A cheap second lane is worth testing.
- RIGHT: option (a) over our own game (parked) and fake "AI gameplay" (rejected).
- WRONG to start at 6 in 2 weeks: our edge is the rule visible in frame 1, and gameplay can't show
  it. Start with **3 gameplay Shorts in week 1**; if the ratio is ≥ 0.5, do 3 more in week 2.
- Needs the owner first: will they record ~1.5 h/week, and read Roblox's screen-recording terms
  (we couldn't open them from here).
- Logged as D6 in DECISIONS.md.
