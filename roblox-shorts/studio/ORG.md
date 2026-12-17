# Blokko Studio: org chart

Owner (you) → **Studio Director** (`managers/studio_director.md`) → 7 departments, each with a lead.
Every agent is a Claude subagent run with its brief and file paths. Live roster and status:
`studio/agents.json` (shown on the Studio page). Hiring log: `studio/HIRING.md`.

| Department | Lead (brief) | Agents | Output |
|---|---|---|---|
| Writers' Room | Head Writer (`managers/story_manager.md`) | Hook Scout, Script Writer, Series Keeper | `script.txt`, HOOKS.md, BLOKKO_SERIES.md |
| Art | Art Director (`managers/visual_manager.md`) | Character Keeper, Scene Painter, Face Artist | images, character refs |
| Animation | Animation Lead (below) | Clip Animator, Motion QA | clips (`images/*.mp4`) |
| Sound & Edit | Post Lead (below) | Voice, Music Mixer, Editor | `audio_mix.mp3`, `final.mp4` |
| Packaging | Packaging Lead (below) | Title Writer, Thumbnail Designer | `metadata.md`, `thumbnail.jpg` |
| Audience & Growth | Data Manager (`managers/data_manager.md`) | Analyst, Comment Manager (`managers/comment_manager.md`), Trend Scout, Release Scheduler | reports, `comments.md`, post time |
| Operations | Producer (`managers/main_manager.md`) | Budget Keeper, Pipeline Mechanic, Archivist | ledger, fixes, commits |

## Daily flow
Director opens → Growth (Analyst report, Release Scheduler picks the post time) → Writers' Room →
Art (Gate A) → Animation (pilot, then batch) → Sound & Edit → Art (Gate B) → Packaging →
Comment Manager → Producer (SHIP/HOLD) → Director closes (agents.json, DAILY.md, Studio page).

## Briefs for agents without their own file
- **Hook Scout:** each Sunday runs `/yt-viral` on 5–10 rival "In this world" / Roblox story channels
  (public data via Apify), adds the top 3 outlier hooks to HOOKS.md with views and multiple.
- **Script Writer:** writes the script per PRODUCTION.md and voice.md; 205–240 words (60–70 s); hero
  acts at least every 5 s.
- **Series Keeper:** keeps BLOKKO_SERIES.md true (characters, looks, open threads, what Part 2 must pay off).
- **Character Keeper:** owns `assets/characters/*` and the character table; rejects any off-model,
  yellow-skin or LEGO image.
- **Scene Painter / Face Artist:** base scene images / face-swap variants (PRODUCTION.md 4c).
- **Animation Lead:** runs the 3-clip Grok Video Lite pilot, then the batch (PRODUCTION.md 4c); owns
  the motion score check (every clip ≥ 20) and the still fallback. Never auto-retries.
- **Clip Animator / Motion QA:** writes full-body action prompts with camera moves / scores and
  frame-checks every clip (hands, faces, on-model).
- **Post Lead (Voice, Music Mixer, Editor):** `pipeline/audio.sh`, `pipeline/mix.sh` ("Numbers" the
  whole way), `pipeline/render.py`, pacing check, hook card fully shown, captions spelled right.
- **Packaging Lead (Title Writer, Thumbnail Designer):** title starts "In This World, …" (data), under
  50 chars, emojis; thumbnail 2–4 words + sticker, new colour scheme, lint with `/yt-package` title.py.
- **Analyst:** the Data Manager's morning pull and report.
- **Release Scheduler:** gives ONE post time per episode (a clock time, not a range) and sticks to it.
  It changes only when new data arrives, and then says what changed and why. Recommends the post time from the Studio Realtime data (current window:
  8:30 AM–12:30 PM ET), logs actual post times in LOG.md, varies them on purpose to learn.
- **Budget Keeper:** Higgsfield balance before/after, ledger.csv, days of credits left.
- **Pipeline Mechanic:** fixes broken tools (example: the hook card that dropped "POWER.") and adds a
  check so it can't happen again.
- **Archivist:** commits text files and thumbnails only, never videos or the Numbers track; pushes.

## Studio page
Live view of this org chart as a spaceship studio floor (bridge + one module per department, every
agent with status light, task bubble and brief). Artifact slug: **`LhUNg5Wz4wYNU8Y1ko9L6D`**
(https://claude.ai/artifact/LhUNg5Wz4wYNU8Y1ko9L6D). Page source: `studio/page/index.html`; it
loads `agents.json` from beside itself by relative path, so the daily run only refreshes the data.

Daily run, at Director close, after writing `studio/agents.json` (patch mode: publish only
agents.json, which is served as `agents.json`; the page and its other files are kept):

```
Artifact({
  "action": "publish",
  "url": "https://claude.ai/artifact/LhUNg5Wz4wYNU8Y1ko9L6D",
  "file_path": "roblox-shorts/studio/page/index.html",
  "files": { "agents.json": "roblox-shorts/studio/agents.json" }
})
```
In a new conversation, first `Artifact({"action":"read","url":"https://claude.ai/artifact/LhUNg5Wz4wYNU8Y1ko9L6D"})`
(a publish to an artifact the conversation hasn't read is refused). Keep agents.json's shape: `today`,
`updated`, `credits`, `director`, `pipeline` (state: done / now / next / blocked), `departments`
(lead + agents, each with `status`, `task`, optional `"new": true`), `numbers`, `numbers_note`.
New hires added to HIRING.md also go in the `HIRES` list in `page/index.html` (then republish the page).
