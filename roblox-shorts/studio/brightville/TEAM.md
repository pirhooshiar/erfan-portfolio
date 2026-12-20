# Brightville Studio — the team

Goal: make Blokko Hero HQ (Brightville) a place kids want to come to, hang out in and come back to.
It doubles as the film set for the Shorts.

## Team (local background agents; the lead session reviews, merges and publishes)
| Role | Job | Writes to |
|---|---|---|
| Streets & Buildings | Lighting, ground, roads, sidewalks, plaza floor, buildings, stadium and gym structures | `src/server/WorldBuilder.luau`, `src/shared/Layout.luau` |
| Cool Things | Trees, lamps, string lights, stalls, carts, fountain spray, photo-spot statue, butterflies, sparkles | `src/server/world/Decor.luau` (new file only) |
| Games | Builds the reason-to-stay loop from the designer's doc (quests or obby) | its own new files under `src/server/games/` (starts after the design doc) |
| Hangout Researcher | Studies what makes top hangout/roleplay games sticky and good-looking; turns it into rules we can use (no copying) | `studio/brightville/research_*.md` |
| Gameplay Designer | Designs the reason to stay: quests, obby, pet levels, per-video drops | `studio/brightville/design_*.md` |
| Art Critic | Reviews each build from screenshots and code; scores look, life, clarity, phone-friendliness | `studio/brightville/critic_*.md` |

## Rules
- Each code agent owns its own files. Nobody edits another agent's files; the lead wires modules into Main.server.luau.
- Agents don't publish. The lead publishes via Open Cloud (works only while Studio is closed on the place).
- Kid-safe, no real brands, no copied maps or assets, original characters only.
- The owner (and their cousin) judge from real in-game screenshots.
