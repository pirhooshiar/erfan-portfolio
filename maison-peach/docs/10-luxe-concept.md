# 10 · Concept 1: the luxury-commercial homepage

> Direction chosen: photoreal, cinematic, like a high-end perfume campaign. Macro detail, slow motion, golden light. No people. No cartoons.
> **Night → golden hour:** the opening starts at night (dark, dramatic). When the scent escapes, warm light floods in and the rest of the page is cream and peach (light, warm, inviting for shopping).
> Page: `../website/luxe.html`

## How the page works
- **The opening is pinned and scroll-driven.** Six keyframes play in order as you scroll: each one slowly pushes in (a camera move), then crossfades into the next. Scroll up and it rewinds.
- Soft golden motes and veils of smoke float over everything, so even still images feel alive.
- From shot 5 the page warms from night to golden hour; the header, text and backgrounds switch from dark to cream.
- Below the film (light theme): the four scents, the Starter Set, a brand line, Le Club signup.
- **Images:** save them into `../website/luxe/` with the names below. The page picks them up automatically, with no code changes. Until then, each slot shows a dark golden-light placeholder and a small note saying which image belongs there.
- **Later (phase B):** the same keyframes become short AI video clips (`docs/09` and `film.html`), so the transitions become real motion: the peach actually falling, the camera actually diving in.

## The look in one line (paste at the start of every prompt)
```
Photorealistic luxury fragrance campaign, cinematic still. Deep warm espresso-black background (for k01–k04; k05 goes from dark to light; k06 and set.jpg are bright golden hour), dramatic golden raking light, soft rim light, shallow depth of field, 100mm macro lens, rich film grain, high-end perfume advertising, quiet and expensive. No people, no hands, no text, no logos.
```

## The six keyframes + product shot

Make each one **landscape 1536×1024** (save as `k01.jpg` …) and, if possible, **vertical 1024×1536** for phones (`k01-m.jpg` …). Leave the **left side calm and dark** (top on vertical) for the headline.

| File | Prompt (after the look line) |
|---|---|
| `k01.jpg` The temptation | A single perfect ripe peach hanging from a slender dark branch with two glossy leaves, right third of the frame. Velvety fuzz, tiny dew drops, blush from deep coral to warm gold. Delicate wisps of translucent golden smoke curling around it. Empty dark space on the left. |
| `k02.jpg` The fall | The same peach captured mid-fall in slow motion through darkness, slightly rotated, a few blurred leaves and petals drifting past, motion trails of golden light. |
| `k03.jpg` La Maison | The same peach resting on an antique silver tray on a white marble table in a dim, elegant Parisian salon; gilded mirror and tall window softly out of focus behind; one beam of golden light. |
| `k04.jpg` The heart | Extreme macro of the peach split in half, glowing golden-orange flesh, the dark stone, a drop of juice catching the light, backlit so the flesh looks luminous. |
| `k05.jpg` The escape | Ribbons of golden, luminous smoke rising out of darkness at the bottom of the frame and curling upward into warm, glowing sunlight at the top: the image goes from night to golden hour. Elegant and slow, like silk in water. |
| `k06.jpg` The ritual | Golden hour (light, not dark): a slim cream incense box with a peach wax seal and a matte ceramic holder on cream marble by a tall window, warm sunlight, soft peach and cream tones, one incense stick lit, a thread of smoke catching the light. |
| `set.jpg` The Starter Set (portrait 1024×1536) | Bright and warm: the cream incense box, lid open, two bundles of incense inside wrapped in peach paper, the ceramic holder beside it, on veined marble with soft golden window light. |

## Tips
- Attach `k01` as a reference when making `k02`–`k04`, and say "the same peach," so it stays consistent.
- If a result looks too "AI" (plastic shine, odd leaves), add: "natural imperfections, real photography, Kodak Portra film grain."
- Compress each image (for example squoosh.app) to under about 400 KB.
- Real product photos replace `k06` and `set.jpg` once samples arrive.
