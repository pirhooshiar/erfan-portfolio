# 11 · Concept 2: "La Maison" (current direction)

> Replaces the peach-story concepts. Page: `../website/house.html`
> **Internal only:** the target audience is never mentioned anywhere on the website.

## The entrance: a living, shoppable living room
A full-screen **cinemagraph** of a modern, warm, expensive living room: everything is still except what's burning. The fireplace flickers, the candle flames move, oud smoke curls from a brass burner, an incense stick smokes by the window. A bowl of peaches sits on the coffee table.

On top of the video sit **"shop the look" hotspots** (pulsing dots). Tap one and a product card opens:
| Hotspot | Opens |
|---|---|
| Oud burner | Dubai (oud · amber · saffron), $20, Add to bag |
| Candles on the mantel | Candles, coming soon, Join the waitlist |
| Incense by the window | The Starter Set, $34, Add to bag |
| Bowl of peaches | Peach (white peach · musk · cream), $20, Add to bag |

Under the scene, a row of icon buttons (Oud · Candles · Incense · Peach) does the same thing, so it's easy on phones and accessible. Hotspot positions are percentages in `house.html`, adjusted once the real video exists (separate positions for the phone version).

### The hero video brief (for AI video, a freelancer or a real shoot)
- **Room:** modern living room, peach-warm and expensive: limewash or plaster walls in warm peach/sand, a lit fireplace (stone or travertine surround), low bouclé or linen sofa, travertine or marble coffee table, brass details, a large arched mirror or window, dusk light plus lamps.
- **On set:** candles burning on the mantel, a brass oud burner with smoke, one incense stick in a ceramic holder by the window, a ceramic bowl of ripe peaches on the coffee table, our product box placed naturally.
- **Camera:** locked-off (no movement) or a very slow push-in. 10–15 s **seamless loop**. Only the fire, flames and smoke move.
- **Two versions:** landscape 16:9 (laptop) and vertical 9:16 (phone, objects in the upper half; the text sits at the bottom).
- **Format:** MP4 H.264, 1920 px, under ~8 MB, no sound; plus `house.jpg` = first frame.
- **Real-shoot option (best quality, later):** rent a styled apartment with a fireplace for an afternoon (Airbnb or a photo-studio rental), film on a tripod with your actual products. The same footage doubles as ads.

AI prompt:
```
Cinemagraph, locked-off camera. A modern luxury living room at dusk in warm peach, sand and cream tones: limewash plaster walls, a lit travertine fireplace, candles burning on the mantel, a brass incense burner with oud smoke slowly curling up, a single incense stick smoking on a side table by an arched window, a bouclé sofa, a travertine coffee table with a ceramic bowl of ripe peaches. Only the fire, candle flames and smoke move. Soft lamplight, shallow depth of field, high-end interior and fragrance campaign, seamless loop, no people, no text.
```

## The flow
1. **Video entrance.** Full-screen video of a warm, cosy house at dusk: candles burning, oud smoke curling from a brass burner, incense by the window. Headline *"Smells expensive. Isn't."* As you scroll, the video frame quickly closes into an arched window and *"Welcome to La Maison"* appears (fast, under one screen of scrolling).
2. **Around the house.** Scrolling down walks you sideways through three rooms, each with its own short video in an arch: **the living room** (oud), **the salon** (candles, coming soon), **the bedroom** (incense).
3. **Key ingredients.** Staggered oval photos (like the reference screenshot) that drift sideways as you scroll: oud, saffron, amber resin, hinoki, white tea, Damask rose, fig, white peach. Each says which scent it's in.
4. **The four scents.** Colour cards with Add to bag.
5. **The Starter Set.** Photo, price, details, Add to bag.
6. **Reviews.** Social proof. Currently marked as example layout; real reviews replace them after launch (never fake reviews presented as real).
7. **Le Club** signup, footer with contact and shipping links.

## Media needed (drop into `../website/media/`; the page uses them automatically)

| File | What | Where to get it |
|---|---|---|
| `house.mp4` + `house.jpg` (first frame) | 8–15 s loop, cosy living room at dusk, candles, smoke, warm lamps, slow camera drift | Pexels / Pixabay free video: search "cozy candles living room", "candle night interior", "incense smoke room". Or AI video (prompt below) |
| `oud.mp4` (or `.jpg`) | Brass burner, smoke rising, close-up | Search "bakhoor burner", "oud smoke", "incense burner smoke" |
| `candle.mp4` (or `.jpg`) | Candles burning on a mantel or table | Search "candles burning table night" |
| `incense.mp4` (or `.jpg`) | One incense stick, smoke in window light | Search "incense stick smoke window" |
| `ing-oud.jpg` … `ing-peach.jpg` (8) | Close-up of each ingredient, portrait crop | Unsplash / Pexels: "agarwood", "saffron threads", "amber resin", "cypress wood", "white tea leaves", "damask rose", "fresh fig", "white peach" |
| `set.jpg` | The Starter Set (real product photo once samples arrive) | Own photo |

Free stock sites like Pexels and Unsplash allow commercial use, but check each file's license page before launch.

**Video tips:** MP4 (H.264), 1920 px wide, under about 8 MB, no sound needed (it plays muted). A vertical version helps on phones later.

### AI video prompt (if not using stock)
```
Cinematic slow dolly through a warm, cosy Parisian living room at dusk. Candles burning on a marble mantel, a brass incense burner releasing curling oud smoke, soft lamplight, linen sofa, peach and cream tones, golden hour fading to evening, shallow depth of field, luxury home fragrance commercial, no people, no text.
```
