# Handoff: Blokko Hero HQ (Roblox game) — Dec 20, 2026

Read this first in a new session.

## Status
- Roblox account **@heyitsblokko** is made, with email verified, 2-Step Verification on, and age/ID check done ("full access").
- An Open Cloud API key has been created with these permissions, applied to all of the account's experiences (no experience restriction):
  - universe-datastores.objects: read, create, update, list
  - universe-places: write
  - universe: write
  - assets: read and write (if the owner added them)
  - Expires 2/18/2027.
- The key is saved (by the owner) as a **Network secret**: host `apis.roblox.com`, header `x-api-key`. Clients that need a key value get a dummy; the proxy injects the real one. Never ask for the key in chat.
- Not done yet / unknown:
  - whether Blokko Hero HQ has been published from Studio (the owner must do New → Baseplate → Publish once)
  - Universe ID 10791657493, Place ID 139666384880541 ("Blokko Hero HQ", published 2026-12-20 as a private baseplate; Open Cloud key verified: universe read OK, datastore entry read OK, datastore list = scope not authorized, which is fine)
- The owner's PC is not connected via Remote Control yet. The owner may also run a local Claude with the Roblox Studio MCP.

## Plan (owner-approved direction)
- A small free game: hangout + code box + free item per code + "collect all 4" badge + progress saving. Codes stay free forever.
- Reward = the code shown at the END of the video. Never require subscribe/comment/share to get an item.
- First test: the 2026 Wrap (code in a pinned comment, e.g. "WRAP26", only after the code works in-game). Then one code per hero-series part.
- Build approach: write Luau in a Rojo project in the repo (roblox-shorts/roblox/hero_hq/), build the .rbxl with Rojo, publish via the Open Cloud Place Publishing API: `POST https://apis.roblox.com/universes/v1/{universeId}/places/{placeId}/versions?versionType=Published` with the .rbxl body. Store codes in a DataStore so new codes are added without republishing.
- Characters: Blokko (red hoodie, messy brown hair, peach skin, never yellow), and from the hero series Max Shine, Gloom and Kai. Original characters only.
- Kid-safe: no combat; no random/loot-box sales; fixed-price cosmetics only, later.

See also: ROBLOX_GAME_SETUP.md, research/2026-12-20_sanji_roblox_game_analysis.md, scripts/2026-12-20/series_hero/SERIES_FINAL.md.

## Direction update (Dec 20, later)
Hero HQ is BOTH the free-item game AND our film set. Build Brightville with 1–2 lively locations (the stadium/plaza and the school gym from the hero series) plus the hero-series characters as rigged NPCs. Record smooth in-engine shots there (walks, crowds, wide shots, 2-character shots). Use Higgsfield only for the big emotional or action moments, starting from in-game screenshots so the look matches. Every storyboard must pass the 6 checks in RETENTION_PLAYBOOK.md ("lessons from the laSenu breakdown").
First production: hero series Part 1 ("One Cheer"), with the end-of-video code reward.

## Publishing (works, 2026-12-20)
- `rojo build roblox-shorts/roblox/hero_hq/default.project.json -o hero_hq.rbxl`, then POST it to
  `https://apis.roblox.com/universes/v1/10791657493/places/139666384880541/versions?versionType=Published`
  (Content-Type application/octet-stream). First success: version 10.
- It fails with "Server is busy" while the place is open in Studio (Team Create session). Studio closed = it works.
- Shadow Bat mesh: asset 127603127312776 (uploaded via Open Cloud Assets API, approved). Loaded at runtime by InsertService.
- Codes live in the "Codes" DataStore; `tools/codes.sh` works (key has datastore control + objects scopes).

## Money plan (owner's vision, 2026-12-20)
- Weeks 1–2: everything free. Measure: visits from Shorts, code redemptions, session length, Day-1 return rate (Creator Dashboard).
- Free money first: Premium Payouts (Roblox pays for time Premium players spend in the game). Needs no paid items.
- Later, if engagement works: cosmetic-only paid items (pet skins, trails, glow colours), an optional VIP game pass, private servers.
- Hard rules: never pay-to-win, never paid random boxes, codes from videos always stay free, nothing the story needs is paid.
- DevEx (Robux to cash) needs 30,000 earned Robux, a verified 13+ account and an email.
