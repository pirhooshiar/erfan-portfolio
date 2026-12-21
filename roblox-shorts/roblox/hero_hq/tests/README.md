# Hero HQ headless QA

These checks build the place with rojo and run the server build code in [lune](https://github.com/lune-org/lune) with a small fake engine. They then look for layout bugs. Nothing is published and no paid APIs are called. A run takes about 5 seconds.

## Run it (before every publish)

```bash
tests/run_qa.sh            # self-test, then HEAD (baseline) and the working tree; NEW = not in HEAD
tests/run_qa.sh --quick    # working tree only
tests/run_qa.sh --rev abc1 # one commit
tests/run_qa.sh --sim 1300 # simulate a full 20-minute day (DayNight, night fireworks); still ~10 s
```

- **Needs:** `rojo` (7.x) and `lune` 0.10 or newer. The script finds lune in this order: `$LUNE`, then `tests/.tools/bin/lune`, then `lune` on the PATH. If none is found, it runs `cargo install lune --version 0.11.2 --root tests/.tools`.
- **Output:** `tests/out/<label>.md`, a readable report, and `tests/out/<label>.json`, used for baseline diffs. Both are gitignored.
- **Exit code:** 1 if the working tree has any **P0**, a build step crashed, or the self-test failed.

Other entry points:

```bash
lune run tests/qa_world.luau -- --place x.rbxl --src src --label x --out tests/out [--baseline tests/out/head.json] [--sim 20] [--speed 20] [--echo] [--no-fail]
lune run tests/selftest.luau -- --place x.rbxl --src src   # plants one bug per check, asserts each is caught
lune run tests/probe.luau -- x.rbxl <x> <y> <z> [radius]    # list every part near a point
```

## What runs

The harness runs these steps in the same order as `src/server/Main.server.luau`. Each step only runs if its module exists:

`WorldBuilder.build`, `NPCs.init`, `world.Decor.init`, `city.City.build`, `HeroPark` (build/init, anywhere under HeroHQ), `world.Life.init`, `city.City.init`

After that, the clock runs for `--sim` fake seconds (default 20) with Heartbeat firing, which exercises the loops in Life, DayNight and Hoops. Every `.luau` file under `src/` is also compiled, so syntax errors in client scripts and in services that never run here are still caught.

**Not run:** DataService, PetMeshes, PetService, CodeService, Glow/Star/QuestService, FilmService and all client scripts. They need players, DataStores or assets. The report lists them every time.

## Checks

| check | rule | severity |
|---|---|---|
| runtime | Any `error` raised in a build step, spawned thread or signal handler | P0 |
| runtime | Any `warn` containing "fail" | P1 |
| runtime | Any other `warn` | P2 |
| runtime | Syntax errors in any src file | P0 |
| runtime | `city/City.luau` exists but `Main.server.luau` never calls it | P1 |
| floating | Anchored parts are grouped when their bounding boxes are within 0.5 studs of each other. A group with no part whose bottom is at or below Y 0.5 on the Ground is reported, with the gap to the highest surface below it within a 2-stud footprint. | P1 if solid or ≥3 studs, else P2 |
| floating (hover) | A Decor item or City model whose lowest part is more than 0.5 studs above the surface straight below it | P1 if >1.5 studs, else P2 |
| buried | A part whose top is below Y -0.5 | P2 |
| buried | A visible part whose bottom is below Y -0.5. Names containing foundation, footing, base, plinth, curb, hill and similar are allowed. | P3 |
| spawn_npc | A solid part (CanCollide, visible or not) that overlaps the space a player uses above the SpawnLocation (pad + 1 stud, 7 high) by ≥0.5 stud³. Steps up to 0.6 studs are allowed. | P0 if big, else P3 |
| spawn_npc | The same rule around each hero NPC (4×7×4) and the code kiosk's walk-up area (kiosk + 3 studs) | P1 if big, else P3 |
| spawn_npc | A townsperson standing on the spawn, an NPC or the kiosk | P2 |
| quest_spots | A Cheer Star, quest item or secret inside a solid part (real Ball/Cylinder shapes) | P0 |
| quest_spots | More than 10 studs above the surface below, with no solid surface within 6 studs and 7.5 studs below it | P0 |
| quest_spots | Below the ground or off the map | P0 |
| quest_spots | Inside the solid-part bounds of a prop (boxed in) | P2 |
| quest_spots | Inside a visible non-solid part (hidden) | P2 |
| placements | A Decor item, Life prop or City piece standing on a road part (road, asphalt, lane or crosswalk in the name), or inside a House, Shop or Gym footprint | P1 |
| placements | A townsperson starting on the road (crosswalk excepted), inside a building, or inside a solid part. Also, people who walk onto the road during the simulation. | P1 / P2 |
| placements | A Life vehicle off the road | P2 |
| placements | Separately built pieces clipping each other by ≥1 stud³ or ≥50 % of the smaller part | P1 if both solid and ≥4 stud³, else P2 |
| totals | More than 6,000 BaseParts in Workspace. Counts per top-level and second-level model are always listed. | P2 |

### Allowing an intentional floater

Use either method:

- Put a word from `Checks.FLOAT_OK_WORDS` in the part's name or any ancestor's name. The list includes balloon, cloud, bird, butterfly, bulb, lantern, light, bunting, pennant, flag, confetti, sparkle, firework, string, wire, rope, chain, obby, rooftoprun and others.
- Set the attribute `QAAllowFloat = true` on the part or its model. This is the preferred way for new content.

## Known blind spots (read before trusting a clean run)

- **Shapes:** every part is treated as a box for contact and floating checks. That includes wedges, and balls and cylinders except in the containment tests. Rotated parts get inflated bounding boxes, so the floating check tends to *miss* things (they look like they touch) rather than invent them.
- **Physics:** there is none. Unanchored parts never fall, nothing collides, and people "walk" by teleporting to their MoveTo targets. Jump distances in the obby and on the roof are not checked.
- **Rendering:** there is no lighting, shadows, z-fighting, text legibility, colours or how anything *looks*. Coplanar overlapping decals and surfaces are not detected.
- **Client:** client-side animation (Ferris spin, WorldFX, Life.client, City.client, GlowQuests drawing) is not run, only compiled.
- **Thresholds:** a 0.2-0.4 stud gap is below the 0.5 tolerance and won't be reported, even though you may see it up close.
- **Raycasts:** Decor and Life place things using our raycast and overlap stand-ins (box maths over a grid). Results should match Studio for box-shaped geometry, but may differ slightly around wedges and balls.
