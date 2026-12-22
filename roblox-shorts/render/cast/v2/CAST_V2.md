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
| cast/blokko | cast/v2/blokko | Spiky bold dark-brown hair, brass goggles on his head, charcoal puffer vest (orange trim) over the red hoodie. Variant `blokko_hood`: red hood up. |
| cast/mia | cast/v2/mia | Streetwear kid: teal space buns, star + bar hair clips, cropped yellow puffer, crossbody bag, baggy cargos. |
| cast/kai | cast/v2/kai | Backwards orange cap over white spikes, open black jacket with orange sleeve stripes. Headphones removed. |
| cast/theo | cast/v2/theo | Emo/grunge kid: navy bangs over his right eye with blue tips, black tee over striped sleeves, wallet chain, neck chain, studded belt. Keeps the gold string. |
| cast/leo | cast/v2/leo | Big curly top, orange dotted bandana with knot tails, lime hoodie. |
| cast/nova | cast/v2/nova | Black wolf cut with purple tips, black beanie with a purple cuff, open green jacket with pockets. |
| cast/rex | cast/v2/rex | Cool rival: black swept-back spikes with crimson tips, long black coat with crimson lining and tall collar, glowing red pendant. Faces map smug/happy -> evil_grin. `rex_power`: red glowing eyes. |
| cast/tim | cast/v2/tim | Preppy: neat part + cowlick, round 3D glasses, navy sweater vest over a white long-sleeve shirt and collar. |
| cast/zack | cast/v2/zack | Huge wild blond spikes with gold tips, red track jacket with gold sleeve stripes. `zack_power`: red cape + glowing emblem. |
| (new) | cast/v2/milo | Four Colors: white upswept hair, dark band over the eyes (knot tails), long dark coat. `milo_eyes`: band off, glowing blue eyes. |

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
