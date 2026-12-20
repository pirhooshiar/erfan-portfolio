# Brightville: what makes Roblox hangouts look great and keep kids coming back

These are patterns to learn from, not things to copy. Do not use any other game's map, assets, names or characters.

## 1. Look rules

1. **Use Future lighting.** It gives sharp shadows and real glow from lamps. *Code:* `Lighting.Technology = Enum.Technology.Future`.
2. **Pick one warm, bright palette and stick to it.** Use 5–6 main colours, with one accent colour for each zone. *Code:* keep a `PALETTE` table and never call `BrickColor.random()`.
3. **Push the colour a little after lighting.** Small changes look polished. Big ones look fake. *Code:* `ColorCorrectionEffect` with Contrast and Saturation at about 0.1–0.2 and a faint warm TintColor.
4. **Add air and depth.** Haze hides the map edge and makes distance feel real. It needs a custom sky. *Code:* `Atmosphere` with Density 0.3, Haze 1–2 and a light blue Color, plus a `Sky` object.
5. **Add soft glow, but keep it light.** *Code:* `BloomEffect` with Intensity 0.4–0.8 and Threshold 0.9–1.0, and `SunRaysEffect` with Intensity about 0.05.
6. **Use toy-like materials.** Cartoon worlds read as bright colour plus SmoothPlastic, not low-poly alone. Save texture for the ground. *Code:* `Material.SmoothPlastic` for buildings, `Brick` or `Pavement` for paths, `Grass` for lawns, and Neon only for small signs and trims.
7. **Avoid hard boxes.** Rounded edges and trims make shapes look designed. *Code:* add a thin trim part along the top of each wall, use `Ball` and `Cylinder` part shapes, and use rounded `WedgePart` roofs.
8. **Give each zone one tall landmark.** Tall objects help kids find their way. Put landmarks at corners and path ends, not in the middle of a street. *Code:* keep the Ferris wheel, screen and a hero statue each visible from spawn, and light each one with a `SpotLight`.
9. **Fill the ground layer.** Empty floors look unfinished. *Code:* run a scatter function that places benches, bins, planters, lamps and flowers every 8–12 studs along paths, with small random rotation.
10. **Make a small map feel big with a backdrop.** Walls and big shapes at the edge make players wonder what lies beyond. *Code:* put low-detail hills or skyline blocks 300–600 studs out, with `CanCollide=false`, and let Atmosphere fade them.
11. **Run a slow day/night cycle so the town changes.** *Code:* step `Lighting.ClockTime` in a loop, roughly 12–20 minutes per day. Turn lights on with range checks such as `ClockTime >= 18 or ClockTime < 6`, never `==`. Use CollectionService tags for lamps.
12. **Make night look like a reward.** *Code:* `PointLight` lamps, Neon strips on the stage and wheel, and the giant screen's `SurfaceGui` at full brightness.
13. **Add life that moves.** *Code:* `ParticleEmitter` for fountain spray, leaves and confetti at the stage, plus TweenService for flags, the wheel turning and balloons bobbing.
14. **Give each zone its own sound.** *Code:* client-side zone music that fades between tracks when you enter a region (an invisible part or a `GetPartBoundsInBox` check), plus 3D `Sound` objects for the fountain and crowd. Use only audio that is free to use from the Creator Store.

## 2. Stay rules

| # | Feature | Effort | Kid-safety notes |
|---|---|---|---|
| 1 | **Sit spots everywhere.** Benches, bean bags, bleachers and swings. Sitting is what hanging out is. | S | Safe. |
| 2 | **Emote or dance wheel and a stage.** Kids gather where they can perform. | S–M | Use only Roblox's built-in emote system or our own clean animations. |
| 3 | **Music zones with a chill track and a party track.** Lofi and music hangouts are a whole genre. | S | Free-to-use audio only. Add a mute button. |
| 4 | **Roleplay props.** Hero capes, a ball, a phone, a camera and a snack cart. Open-ended play with no goal is why big town roleplay games win. | M | No romance or "dating" props. Avoid house-locking tools that let kids trap other players. |
| 5 | **Things to find.** Hidden collectibles, secret rooms and badges. | M | Safe. Use `BadgeService`. |
| 6 | **A pet or sidekick that follows you.** A cosmetic only. | M | Free to earn. No paid loot boxes or random paid items. |
| 7 | **Friend features.** Playing with friends raises retention a lot. Add a "friends joined" pop-up, two-seat rides and a group photo spot. | S–M | Use Roblox's own friend and invite APIs (`SocialService:PromptGameInvite`). No custom chat. Roblox's chat settings by age apply as they are. |
| 8 | **A visible daily reward calendar.** Put the best rewards on days 2–5. | M | Cosmetic only. No pressure to spend. Keep streak loss gentle. |
| 9 | **Timed events.** A night fireworks show on the screen, a weekly theme and holiday decorations. | M–L | Safe. Use server-wide moments, not FOMO purchases. |
| 10 | **Creator Cam to hide the UI.** Kids film Shorts of the game themselves, and it helps our own filming. | S | Safe. |
| 11 | **Games inside the hangout.** Ferris wheel rides, a mini obby in the gym and a ball game in the stadium. Hangouts need a gimmick, not just space. | M | Safe. |
| 12 | **Avoid friction for groups.** Make private servers free or cheap. | S | Follows Roblox's own design advice. |

Safety baseline: complete Roblox's Maturity & Compliance Questionnaire, aim for a "Minimal" label, and keep everything suitable for Roblox Kids (5–8) and Select (9–15) accounts.

## 3. Top 5 for Brightville now

1. **A lighting stack in one script.** Use Future lighting, Atmosphere, a custom Sky, light ColorCorrection, Bloom and SunRays. This is the biggest visual jump for the least work.
2. **A palette and material pass.** Choose one palette of warm hero colours (sky blue, sunshine yellow, coral red, mint and cream). Use SmoothPlastic for buildings, textured ground and Neon accents only. Give each zone (plaza, stadium, wheel, gym) its own accent colour.
3. **A prop scatter and sit-spot pass.** Add benches, lamps, planters, flowers and bins along every path, plus bleacher seats, swings and bean bags. This removes the empty look and gives kids places to stay.
4. **Night mode with lights and motion.** Add a day/night cycle, tagged lamps, a glowing Ferris wheel, a fountain and confetti particles, and a timed fireworks show on the giant screen. It looks great in Shorts.
5. **Zone music, emotes and a stage.** Add client-side zone music with a mute button, a dance stage in the plaza and an emote button. This gives the hangout its "chill" reason to stay.

## 4. Don'ts

- Don't leave large flat grey baseplates or open floors with nothing on them.
- Don't use random rainbow colours, or more than one bright accent per zone.
- Don't use Neon on big surfaces or windows, because it glows into a blur.
- Don't use the default sky with no Atmosphere. It reads as "new place".
- Don't set Bloom, Blur or Saturation too high, because the result looks muddy or cheap.
- Don't use the same unrotated prop in a grid. Vary rotation and size a little.
- Don't leave visible map edges or let players fall into the void. Use backdrops and invisible walls.
- Don't make the game silent. Silence feels empty even with players present.
- Don't make one huge map for a small player count. Tight spaces feel busier.
- Don't use pop-ups, paywalls or long tutorials at spawn. Let kids play straight away.
- Don't lock the best fun behind Robux.

## 5. Sources

- https://devforum.roblox.com/t/guide-to-lighting/2764787
- https://devforum.roblox.com/t/tips-tricks-for-improving-your-game-using-lighting/1062421
- https://devforum.roblox.com/t/the-complete-guide-to-lighting-in-roblox-studio/1876371
- https://create.roblox.com/docs/tutorials/3D-art/enhancing-outdoor-environments-with-future-lighting
- https://create.roblox.com/docs/tutorials/core/building/customize-global-lighting
- https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets
- https://create.roblox.com/docs/tutorials/curriculums/environmental-art/optimize-your-experience
- https://devforum.roblox.com/t/how-to-make-the-best-cartoony-feel/680546
- https://devforum.roblox.com/t/how-to-achieve-a-cartoony-styled-game/530900
- https://devforum.roblox.com/t/ruskis-tutorial-5-how-to-design-an-open-world-map/3554962
- https://devforum.roblox.com/t/how-to-make-players-feel-smallimmersed-withing-your-games-world/3521988
- https://devforum.roblox.com/t/day-night-cycle-smooth/1988171
- https://devforum.roblox.com/t/simple-street-light-script-beginners-tutorial/1375666
- https://devforum.roblox.com/t/ambientreverb-in-specific-areas/890033
- https://create.roblox.com/docs/reference/engine/classes/SoundService
- https://devforum.roblox.com/t/what-makes-these-rp-games-so-popular/2651246
- https://screenwiseapp.com/guides/brookhaven-roblox
- https://create.roblox.com/docs/production/game-design/design-for-roblox
- https://create.roblox.com/docs/get-started/strategies
- https://devforum.roblox.com/t/how-should-i-make-a-hang-out/806857
- https://devforum.roblox.com/t/how-could-i-make-a-social-hangout-game-popular/3159300
- https://medium.com/@RobloxDevRel/from-the-devs-how-social-loops-keep-players-playing-6b24b299c124
- https://medium.com/roblox-developer/outstanding-achievement-developers-discuss-update-that-got-adopt-me-over-400k-concurrent-players-f3592d06a88
- https://www.gamedeveloper.com/business/the-science-craft-of-designing-daily-rewards-and-why-ftp-games-need-them
- https://www.elitedaily.com/p/the-best-roblox-games-to-play-with-friends-include-so-many-chill-options-51561668
- https://progameguides.com/roblox/10-best-roblox-games-to-make-friends-on/
- https://about.roblox.com/newsroom/2026/05/what-families-should-know-roblox-kids-select
- https://about.roblox.com/safety-by-age
- https://create.roblox.com/docs/production/publishing/kids-and-select
- https://www.commonsensemedia.org/website-reviews/brookhaven-rp/

Note: page fetches to devforum.roblox.com, create.roblox.com and medium.com were blocked in this session, so these findings come from search-result summaries of those pages.
