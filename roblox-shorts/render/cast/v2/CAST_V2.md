# Blokko cast v2 (cooler looks, Dec 22)

Same R6 rig and node names as v1, so every pose and shot feature works. v1 files (`cast/*.json`, `assets/cast/*.glb`,
`cast/cast_wear.js`, `assets/cast/index.json`) are untouched: old shots render pixel-identically. A shot opts in to v2 by
changing `"asset"` to the v2 path and pasting the v2 `wear` (from `assets/cast/v2/index.json`).

```
python cast/v2/build_v2.py [-- ids|pets]     # cast/v2/*.json + kits.json -> assets/cast/v2/*.glb, index.json, cast_wear_v2.js, MAP.json
python3 cast/v2/lineup.py lineup|faces [id]|kits|one <id>   # three.js previews (render.js), no Blender needed
```

| v1 | v2 | what changed |
|---|---|---|
| cast/blokko | cast/v2/blokko | Fluffy messy dark-brown hair (side-swept bangs), brass goggles on his head, charcoal puffer vest (orange trim) over the red hoodie. Variant `blokko_hood`: red hood up. |
| cast/mia | cast/v2/mia | Streetwear kid: teal space buns, star + bar hair clips, cropped yellow puffer, crossbody bag, baggy cargos. |
| cast/kai | cast/v2/kai | Backwards orange cap over white fluffy curtain-bang hair, open black jacket with orange sleeve stripes. Headphones removed. |
| cast/theo | cast/v2/theo | Emo/grunge kid: navy bangs over his right eye with blue tips, black tee over striped sleeves, wallet chain, neck chain, studded belt. Keeps the gold string. |
| cast/leo | cast/v2/leo | Big curly top, orange dotted bandana with knot tails, lime hoodie. |
| cast/nova | cast/v2/nova | Black wolf cut with purple tips, black beanie with a purple cuff, open green jacket with pockets. |
| cast/rex | cast/v2/rex | Cool rival: slicked-back black hair with crimson tips, long black coat with crimson lining and tall collar, glowing red pendant. Faces map smug/happy -> evil_grin. `rex_power`: red glowing eyes. |
| cast/tim | cast/v2/tim | Preppy: neat part + cowlick, round 3D glasses, navy sweater vest over a white long-sleeve shirt and collar. |
| cast/zack | cast/v2/zack | Fluffy blond undercut top with gold tips, red track jacket with gold sleeve stripes. `zack_power`: red cape + glowing emblem. |
| (new) | cast/v2/milo | Four Colors: white upswept anime hair (soft rounded clumps), dark band over the eyes (knot tails), long dark coat. `milo_eyes`: band off, glowing blue eyes. |

Face sets: v2 characters use `wear.face.anime` (big anime eyes, iris colour `wear.face.iris`) and map the 9-face set to the
v3 face pack (laugh -> squint_laugh, shocked -> huge_shock, sad -> teary, angry -> rage, smug -> chill_smirk,
scared -> sweat_nervous, determined -> fired_up). Face pack (web/faces.js, any actor can use them): huge_shock, squint_laugh,
skeptical, teary, fired_up, smirk_cool, sweat_nervous, starry, rage, sleepy_z, sob, evil_grin, chill_smirk, blush_shy,
sparkle_eyes, glow_red, glow_green, glow_blue, glow_gray, glow_blue_calm (glow faces light up the decal).

Outfit kits (`cast/v2/kits.json`; add `"kits": [...]` to a spec or variant): `medieval_knight` (tunic + sash, armour plates,
cape), `medieval_royal` (fur-trim robe, crown), `medieval_scholar` (robe, wizard hat), `winter` (puffer, long scarf, pom
beanie), `school` (collar, sweater vest, backpack), `adventure` (belt pouches, satchel, goggles, scarf), `power` (cape + emblem).
Built examples: blokko_knight, blokko_winter, mia_winter, theo_adventure, leo_school, nova_royal, tim_scholar, zack_power.
Garment/accessory pieces in `cast/castlib_v2.py` can also be mixed by hand. Neon pets (props): `cast/v2/pets/{fox,dragon,owl,axolotl}`.

## Hair v3 (Dec 22): clump hair, Roblox catalog look

The owner's note: "the spiky hair doesn't look like a Roblox character, everyone has it". All ten crew members now
use clump hair from `blender/hair_clump.py`: chunky rounded locks with soft tips, layered in rows over a thin shell,
painted in `web/scene.js` (`hairTexC`) with dark roots -> lighter or dyed (`hairTip`) ends, strand lines and a sheen.

| who | style (`build.hair.style`) |
|---|---|
| Blokko | `fluffy_swept`: fluffy messy brown, side-swept bangs, goggles on top (hood variant: fringe only) |
| Mia | `space_buns`: teal space buns (coiled locks), front bangs, face-framing tendrils |
| Kai | `curtain_cap`: white fluffy curtain bangs + fluffy sides under the backwards cap |
| Theo | `emo_swoop`: navy swoop over his right eye, choppy layers, blue tips |
| Leo | `fluffy_curls`: big soft curls on top, short sides, the headband under the curls |
| Nova | `wolf_cut`: shaggy wolf cut / mullet, curtain fringe, purple tips |
| Milo | `anime_up`: the one anime look: white hair swept up and back, soft rounded clumps |
| Tim | `neat_part`: neat side part, one cowlick at the crown |
| Zack | `fluffy_undercut`: fluffy blond top flopping forward, short sides |
| Rex | `slick_back`: slicked back with a quiff, crimson tips flicking out behind |

The old spike style names still build (aliased to these). Hats (cap2, beanie2, wizard hat) lay the covered part of each
lock flat on the scalp, so hair comes out from under the rim instead of poking through. Loose locks (bangs, side locks,
nape flicks, buns) are a separate node `HairCFlow` (origin = head centre); `web/hairmotion.js` bounces it a few degrees
behind the head (damped spring, pre-simulated per shot, so it is in every chunk and in the Blender bake). Shot or actor
`"hairMotion": false` turns it off. Previews: `python3 cast/v2/lineup.py lineup3 | heads | kits`.
