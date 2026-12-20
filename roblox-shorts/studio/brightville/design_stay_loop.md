# Brightville: the reason to stay (design doc)

Gameplay Designer, Dec 20, 2026. Design only. No code was changed.

**Problem.** Players type WRAP26, get the Shadow Bat and leave. There is nothing else to do.
**Fix.** Use the world's rule: cheering gives glow. The player spreads cheer around Brightville, and their pet glows brighter.

## 1. Core loop

**30 seconds.** Grab **Cheer Stars**: small spinning gold stars around the plaza and gym. Each gives +1 Glow, with a pop and a sparkle. Stars are per-player (no fighting over them) and respawn after about 45 seconds.

**5 minutes.** Do one **Glow Quest** for an NPC, for example Kai: "Max's fans dropped their foam fingers. Find 5!" On the way you spot **hidden things** (a gray star sticker, a loose Ferris bolt).

**Daily.** The first visit each day: talk to Blokko for a **Daily Cheer** (+25 Glow). A streak shows "Day 3". A missed day **pauses** the streak; it never resets to zero. Each new video adds a new code and new content.

**Pet Glow levels (the long goal).** A Glow bar fills on your pet:

| Level | Glow needed | Look |
|---|---|---|
| 1 | 0 | gray |
| 2 | 50 | faint gold edge |
| 3 | 150 | gold sparkles |
| 4 | 350 | gold trail |
| 5 | 700 | "Fully Cheered" aura |

Level 5 is about 2 to 3 hours over a week. It matches the story: Gloom's bat turns gold because *you* cheered.

## 2. Candidates

### A) Glow Quests

**What the player does.** An NPC with a quest gets a "!" overhead. Quests are find, deliver or visit:
- **Kai:** find 5 foam fingers around the stadium.
- **Gloom:** find 3 loose Ferris wheel bolts (mirrors Part 1).
- **Max Shine:** "Polish my star." Visit the giant screen and come back. The screen flickers a gray thread for one second, as a series easter egg.
- **Blokko:** show him your pet at the top of the gym rope.

**Rewards.** +30 Glow per quest. Each NPC's chain ends in a cosmetic: Kai's Foam Finger (held), Gloom's Gray Star badge, or a gold trail. The quest card shows the reward up front. There are no random rolls.

**How long.** 2 to 4 minutes per quest. Four quests are about 15 minutes, plus stars and the daily loop.

**Build cost.**
- Parts: about 40 (25 star spawn points cloned from one model, plus 5 fingers, 3 bolts and 1 trigger).
- Scripts: `StarService` and `QuestService` (server), `Quests.luau` (shared table), and a tracker panel in the HUD. Small additions to `NPCs.luau` (the "!" and dialog) and `PetService` (glow looks).
- About 1 agent-session.

**Filming.** `PlayerOTS` while sprinting between stars. `PetOrbit` as the bat levels up from gray to gold, which is the hero shot. The screen flicker is a "did you see that?" hook.

**Per-video drops.** Each Part's end code unlocks a **quest chapter** for that episode, plus +50 Glow right away. The chapter's final reward is the new pet or item. For example, Part 2 "The Click" adds "find Max's 3 hidden click-buttons", and its reward is a pet. A drop is mostly data, plus a small publish for the new props.

### B) Hero Obby: the Rooftop Run

**What the player does.** Start on the gym roof and jump about 12 rooftops, awnings, billboard ledges and a moving window-washer platform. Finish on the giant-screen roof, where Gloom says "Nobody's run that for me in three years. Thanks, kid." There are 4 checkpoints. A fall lands you on soft street pads and sends you back to the last checkpoint, with no damage.

**Rewards.** First clear: +100 Glow and a "Rooftop Runner" title. Daily clear: +20 Glow. A best-time board shows only you and your Roblox friends.

**How long.** 2 to 5 minutes per run, and it can be replayed.

**Build cost.**
- Parts: about 80 to 120 (roofs, ledges, signs, pads, flags). It needs new buildings between the gym and the stadium, so it changes the layout.
- Scripts: `ObbyService` (checkpoints, timer, finish), a platform tween and a timer HUD.
- About 1.5 to 2 agent-sessions, plus phone playtesting of jump gaps.

**Filming.** `PlayerFront` and `PlayerOTS` along the run, and a crane-up on Gloom at the top. It fits the Part 2 chase.

**Per-video drops.** A code unlocks a new route variant (for example a "Click route" where a platform cracks after you land) or a finish-roof cosmetic. Every new route needs new parts and a publish, so it ships slower than a quest.

## 3. Recommendation

**Build A first** (Cheer Stars, Glow levels and quests).
- It uses the map we already have.
- It is cheaper to build.
- The stars fix "grab and leave" in the first 30 seconds.
- Video drops are mostly data.

Build B next, as Part 2's set piece. Its rooftops can also be a film location.

**MVP (one agent, one go):**
1. `StarService`: 20 star spawn points (positions in `Layout.luau`), a per-player respawn, and +1 Glow each.
2. Glow levels 1 to 5 on the equipped pet, plus a HUD Glow bar.
3. `Quests.luau` with 3 quests (Kai, Gloom, Max), with "!" markers and a tracker.
4. A Daily Cheer from Blokko, with a pausing streak.
5. 2 hidden collectibles, each giving a one-time +20 Glow.
6. The new data fields below. Bump the schema to 2 and migrate old saves.

Out of scope: the obby, leaderboards, new pets and any shop.

## 4. Code mechanics

- Codes appear only at the **end of the video**. They go in the pinned comment only after they have been tested in the game.
- A code never asks the player to like, comment, subscribe or share.
- A `Codes` value becomes `{"itemId"?, "questId"?, "glow"?, "active"}`. An unknown `questId` gets "coming soon", the same as an unknown item today.
- Each player can use each code once (the existing `redeemed` field). Rate limiting stays.
- Codes are free forever.
- **No paid items now**: no Robux, no game passes and no developer products.

## 5. Kid-safety

- **No custom chat.** The only text input is the code box (A–Z and 0–9, 3 to 20 characters). No player-written signs and no pet names.
- **No personal info.** We save only game progress, keyed by UserId. Boards show friends only.
- **No loot boxes.** Every reward is visible before it's earned. No spins, no mystery eggs and no random drops.
- **No combat.** Falls send you back to a checkpoint. NPCs never boo the player; booing stays in the story.
- **Gentle hooks.** Streaks pause. There are no "come back or lose it" timers.
- Roblox's default chat and parental controls still apply.

## 6. Data and anti-exploit

**New `PlayerData` fields** (schema 2; merged the same way saves are merged today):

| Field | Type | Merge |
|---|---|---|
| `glow` | number, 0–100000 | max |
| `questsDone` | `{[questId]=true}` | union |
| `questStep` | `{[questId]=number}` | max |
| `found` | `{[secretId]=true}` | union |
| `daily` | `{day, streak}` (UTC day from the server's `os.time()`) | max |
| `obbyBest` | seconds (later, for B) | min |

The level is worked out from `glow` and never stored.

**Server checks:**
- **The client never sends amounts.** It sends only "touched star 7" or "talk to Kai". The server decides the reward.
- **Stars.** Each star must:
  - be in the server's per-player table,
  - be within 10 studs of the HumanoidRootPart,
  - have passed its respawn time.

  Each player gets at most 40 stars a minute. Extra pickups are ignored and logged.
- **Quests.** Steps go in order. The item must be in range. There is a minimum gap of 2 seconds between steps.
- **Daily.** It uses the server clock only, and can be claimed once per `day`.
- **Glow cap.** At most 1,500 Glow per session-hour. Clamp the value on save.
- **Obby (later).** Checkpoints go in order, each section has a minimum time, and the finish needs every checkpoint.
- **Remotes.** Every remote uses `RateLimiter`. Bad input is dropped quietly.
