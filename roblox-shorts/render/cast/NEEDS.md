# Cast library: requests for the render lead

The cast library (`cast/`, `assets/cast/`) works today without core changes: a shot uses
`"asset": "cast/<id>"` and pastes the character's `wear` block (from `assets/cast/index.json` or `cast/<id>.json`)
into the actor. These small core changes would make it fully drop-in:

1. **Auto-wear for cast assets (one line, web/wardrobe.js or scene.js).**
   `import { CAST_WEAR } from '../cast/cast_wear.js'; Object.assign(WARDROBE, CAST_WEAR);`
   (render.js would need to serve `/cast/` from `ROOT/cast`, or copy `cast_wear.js` into `web/`.)
   Then `{"asset": "cast/kai"}` dresses itself, like the core assets do. Until then: always pass `wear`.
2. **A real `laugh` expression in faces.js** (eyes `happy` + mouth `grin` open + blush). The face sets map
   `laugh -> cheering` for now (CAST_FACES in cast_wear.js has every character's 9-face mapping).
3. **Speed-trail FX for Jax** (ghost copies / streak ribbons behind a running actor). Stand-in: `embers` in `#39b8ff`.
4. **Point-light glow for small emissives** (Theo's pocket easter egg, Grandma's lamp glow). Grandma uses `glow` + `aura` for now.
5. **Optional `scale` on props attached to hands** (Lulu is 1.02 scale with a 1.28 head; hand props look small on her).
6. Crowd: add `cast/crowd_01..12` to the default `bodies` list in `crowdSpecs` if you want them in every crowd.
   They use only the recolourable materials (top/acc/acc2), so `crowdWear()` dresses them.
