# Brightville / Blokko Hero HQ: headless QA report

**Date:** 2026-12-21

**What was tested:**
- **HEAD** = commit `2b59f8e`. This is what is committed, and presumably live.
- **The working tree** at the time of the run. Other agents were editing `src/` while this ran, so the working tree was a moving target. That includes the uncommitted `city/`, `world/HeroPark.luau`, `Life.luau`, `Layout.luau` and `QuestSpots.luau`.

**Harness:** `roblox-shorts/roblox/hero_hq/tests/`. Run it with `tests/run_qa.sh` (about 5 seconds); see `tests/README.md`.

**Raw reports:** `tests/out/head.md`, `tests/out/wt.md` and `tests/out/wt_day.md` (a full 20-minute day). They are gitignored and regenerated on every run.

## Summary

| | HEAD 2b59f8e | Working tree |
|---|---|---|
| P0 | **3** (Cheer Stars inside solid parts) | 0 |
| P1 | 3 | 6 |
| P2 | 0 | 2 |
| P3 | 2 | 26 (23 are obby platforms that float on purpose) |
| Runtime errors or warnings | 0 | 0 |
| Syntax errors (all 44+ src files) | 0 | 0 |
| BaseParts in Workspace | 3,111 | 4,194 (budget 6,000) |

**Self-test:** passed (10 of 10). One bug per check was planted, and every one was caught. The allowed floaters were not reported.

**Runtime:** these steps ran without one error or warning:
- WorldBuilder, NPCs, Decor, City.build, HeroPark (build and init), Life and City.init
- a full simulated day: ClockTime ran 0 to 24, and the night fireworks, balloons and parade events all fired.

## Prioritised bug list

Coordinates are world studs (X, Y, Z). "Live" means it is in HEAD.

### P0: in the live build (HEAD), already fixed in the working tree. Commit and publish the fix.

**1. Cheer Stars #1, #3 and #9 sit inside solid parts in HEAD.** Kids can see them but may not be able to grab them.

| Star | Position | Inside | HEAD entry |
|---|---|---|---|
| #1 | (-30, 2.8, 30) | `BrightvilleDecor.HeroStatue.Plinth2` | `src/shared/QuestSpots.luau:61` |
| #3 | (-40, 2.8, -15) | `BrightvilleDecor.MarketStall.Counter` (SUNNY FRUIT) | `:63` |
| #9 | (-30.6, 9.8, -75.7) | `Brightville.Plaza.StadiumEdge.Crowd.FanHead` (a seated fan's head) | `:70` |

**Fix:** the uncommitted `QuestSpots.luau` in the working tree moves all three: #1 to (-22, 30), #3 to (-32, -18), and the bleacher stars back by `STADIUM_BACK = 0.8`. The harness confirms all three are clear now. **Commit that file and publish.**

Star #5 at HEAD (40, 2.8, 42) was also moved by the other agent ("inside the HERO HATS stall"). The harness did *not* flag it. The point sits behind the stall counter, right at the back post, so it is boxed in but not inside a solid. That is an honest false negative; see "can't check" below.

### P1

**2. `City.luau` is never called from Main.**
- **File:** `src/server/Main.server.luau`.
- **Problem:** `src/server/city/City.luau` (dance stage, welcome arch, play park, rooftop run, hoops and day/night) is never called. None of it will exist in the live game.
- **Fix:** add `step("City", City.build)` after Decor (before Life, because Life's dancers read the stage floor) and `step("CityInit", City.init)` after QuestService, as the City.luau header says.

**3. `HeroPark.luau` is never called from Main.**
- **File:** `src/server/Main.server.luau`.
- **Problem:** `src/server/world/HeroPark.luau` (928 parts) is never called either.
- **Fix:** add `step("HeroPark", require(script.Parent.world.HeroPark).init)` after QuestService. HeroPark.init ran headless without errors.

**4. Ferris wheel cart cups hang in mid-air under their roofs.**
- **Where:** `src/server/WorldBuilder.luau:1021-1029` (`buildFerrisWheel`, the cart loop).
- **Problem:** in every cart, `Roof` sits at `hang - 1.2` (bottom at -1.4) and `Cup` at `hang - 3.6` (top at -2.5). That leaves a **1.1-stud open gap** with nothing joining them. The harness flags the carts at (-120.7, 5.8, -45) and (-103.3, 5.8, -45), and at a tighter tolerance also the two top carts at Y 59. All 10 carts are built the same way.
- **Fix:** move the Cup to `hang + Vector3.new(0, -2.5, 0)` so its top meets the roof. Or keep the drop and add two 0.2-wide side posts from the roof to the cup.

**5. Fountain "StarDisc" lies flat and floats 1.7 studs above the column.**
- **Where:** `src/server/WorldBuilder.luau:647-658`, at (0, 9.2, 0).
- **Problem:** the cylinder (0.6 × 4 × 4) is rotated with `CFrame.Angles(0, 0, math.rad(90))`. That turns its axis vertical, so it lies flat at Y 8.9 to 9.5 above a column whose top is at Y 7.2.
- **Fix:** use `CFrame.Angles(0, math.rad(90), 0)`. The disc then stands upright facing the spawn (+Z), and its bottom edge (9.2 - 2 = 7.2) rests exactly on the column top. This looks like the original intent.

**6. HeroPark "BOING!" jump sign floats with no post.**
- **Where:** `src/server/world/HeroPark.luau:655` (`sign(f, "JumpSign", ...)`), at (-151.5, 9.2, -210.4).
- **Problem:** the board's bottom is at 8.6. The pad base top is at 7.0, so the board hangs 1.3 studs (P1 by size; cosmetically more like P2).
- **Fix:** lower both Y values from 9.2 to 7.6 so it sits on the pad base's back edge. Or build it with `postSign(...)` like the Rules sign.

### P2

**7. HeroPark Falls cave floor overlaps the Pond rim.**
- **Where:** `HeroPark.Falls.CaveFloor` overlaps `HeroPark.Pond.Rim` by about 7 stud³ at (95.4, 2.4, -333.8), `src/server/world/HeroPark.luau:1363`.
- **Problem:** this is harmless unless the two top faces are coplanar, in which case they flicker (z-fighting).
- **Fix:** check it in Studio, and drop the cave floor 0.05 if the tops line up.

**8. A HeroPark Lookout piece is buried in the big hill.**
- **Where:** about 17 stud³ inside `Brightville.Hills.Hill` at (-35.9, 24.1, -316), `src/server/world/HeroPark.luau:305`.
- **Problem:** this is probably intentional (the tower base set into the hill). The harness uses the real ball shape here, so the overlap is real.
- **Fix:** confirm it looks right from the path.

**9. Welcome fingerpost arms don't touch the post.**
- **Where:** `src/server/city/Welcome.luau:149`, at (1.7, 9.1, 43.7) and (8.3, 10.4, 43.9).
- **Problem:** each arm's centre is `dir * 3.3` from the post, with a half-length of 2.8. Its inner end therefore stops about 0.1 to 0.2 studs off the post surface. The two diagonal arms visibly float. This is below the 0.5-stud threshold, so it was found only with a tighter tolerance sweep.
- **Fix:** use `dir * 3.1`.

### P3, confirm in Play

**10. 23 obby platforms float on purpose:**
- 12 `RooftopRun.Platform`s, at X 141 to 207, Y 2.5 to 30, Z 35/41 (`src/server/city/RooftopRun.luau:70`)
- 11 `HeroPark.Course` steps, checkpoints, climbs, the jump-pad base and moving platforms (`HeroPark.luau:631/666`)

The harness lists them as P3 "confirm intentional". Once their jumps are tested in Play, set `QAAllowFloat = true` on them (or their model) and they drop out of the report.

Jumps worth testing in Play:
- **RooftopRun:** each step is +2.5 studs up with about 2 studs between edges.
- **RooftopRun, last platform to the roof:** from (207, 30, 35) to the gym roof (top Y 32.1, edge at Z ~28) is about 5 studs across and 2.1 up.

**11. Slightly sunk parts:** `HeroStatue.Cloud` ×2 (bottom at -0.55) and `HeroPark.Falls.Boulder` (bottom at -0.59). These are intentional and cosmetic.

**12. Cheer Star #16** is 14.2 studs up the gym climbing rope at (182, 15.2, 11.5). The harness counts it as reachable because the invisible `ClimbTruss` is next to it. Verify in Play that kids can climb to it within the 10-stud pickup range.

## Part counts (BaseParts in Workspace after the server build)

| Model | HEAD | Working tree |
|---|---|---|
| Brightville (WorldBuilder) | 1,709 | 1,709 |
| HeroPark | - | 928 |
| BrightvilleDecor | 715 | 715 |
| BrightvilleLife (people 448, traffic 130) | 584 | 584 |
| BrightvilleCity | - | 155 |
| HeroNPCs | 101 | 101 |
| Ground + SpawnLocation | 2 | 2 |
| **Total** | **3,111** | **4,194** |

Both are under the 6,000 warning line.

Largest second-level models:

| Model | Parts |
|---|---|
| Brightville.Plaza (includes stadium, screen and Ferris wheel) | 819 |
| Brightville.Houses | 453 |
| Life.People | 448 |
| Brightville.SchoolGym | 273 |
| HeroPark.Playground | 163 |
| HeroPark.Lookout | 154 |

These counts do **not** include:
- client-made parts (Cheer Stars and quest items are drawn by the client, plus WorldFX, Life.client, pets and the HeroPark/City client effects)
- player characters
- Terrain (the HeroPark pond is Terrain water)

Life's 584 parts are parked in ServerStorage during film scenes.

## What the harness cannot check

- **Physics:**
  - Real jumps, falls and the obby/roof gaps
  - The trampolines and the bounce-only cloud
  - The slide, the HeroPark jump pad (`HPLaunch`), the boats and the zipline
  - Unanchored parts settling, and Humanoid pathing: townspeople "walk" by teleporting to their MoveTo targets, so only their targets are checked
- **Looks:**
  - Lighting, shadows, night-time lamps, colours and materials
  - Z-fighting between coplanar faces, and SurfaceGui/Billboard text legibility
  - Anything that is "ugly but valid"
- **Client-side scripts:** the Ferris wheel spin (which moves the carts), WorldFX, Life.client, City.client, HeroPark.client motion (`HPMotion`), GlowQuests drawing and the HUD. These are only compiled, not run.
- **Terrain:** the HeroPark pond water is not modelled. Lily pads and boats are allowlisted because they float on it.
- **Services not run:** DataService, PetService, CodeService, Glow/Star/QuestService and FilmService. These cover rewards, DataStores, codes, pets and filming.
- **Performance:** server and client FPS on phones, memory use and network replication.
- **Shapes:** contact checks treat every part as a box (wedges included). Rotated parts get inflated boxes, so floating parts can be *missed* (for example, only 2 of the 10 Ferris carts were flagged). Containment checks use the real ball and cylinder shapes.
- **Small gaps:** gaps under 0.5 studs, like the fingerpost, are not reported by default.

### False positives seen, and how the harness handles them

| What | Handling |
|---|---|
| Obby platforms | Listed as P3 "confirm intentional" |
| Pond lily pads and boats | Allowlisted by name |
| Invisible colliders such as `HeroPark.Lookout.HillCollider` vs the hills and the map edge | Skipped |
| Hills | Real ball shape, so no fake overlap |
| `HPMotion` (moving) models | Allowed |

To silence a deliberate floater, set the attribute `QAAllowFloat = true`.

## How to run it before every publish

```bash
cd roblox-shorts/roblox/hero_hq
tests/run_qa.sh          # self-test + HEAD baseline + working tree, NEW marks regressions; exit 1 on any P0
tests/run_qa.sh --quick  # working tree only
tests/run_qa.sh --sim 1300   # also simulate a whole day/night cycle (~10 s)
```

**Needs:** rojo 7 and lune 0.10 or newer. The script uses `$LUNE`, then `tests/.tools/bin/lune`, then `lune` on the PATH. If none is found, it installs lune 0.11.2 into `tests/.tools` with cargo.

**Tools:**
- `lune run tests/probe.luau -- tests/out/wt.rbxl X Y Z [r]` lists every part near a point, to double-check a finding.
- `tests/selftest.luau` proves the checks still fire.

Nothing was published or committed, and `src/` was not touched.
