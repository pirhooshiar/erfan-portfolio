# 12 · Website audit and plan to make it feel premium

> Written after the first live deploy (erfan-portfolio-maison-peach.vercel.app).
> Based on: a full capture of the current page (laptop + phone), the reference screenshots (Penelope, Lexington, Nook, CANCAN), Shopify's 7 e-commerce tips, and a look at the incense market.
> Limitation: penelope-care.com and buckssauce.com could not be opened live from the work environment; a live teardown can be done from a session in the "erfan-portfolio (Maison Peach)" environment.

## 1. The honest verdict
The founder's read is right: it looks like a first draft. Not because of one thing, but because of five:

| # | Problem | Why it reads "cheap" |
|---|---|---|
| 1 | **Empty or fake visuals** | Dark empty arches, blurry colour blobs instead of ingredient photos, an empty Starter Set photo box, a still image where motion was promised. Empty slots are the single biggest "template" signal. |
| 2 | **Type that tries too hard** | Every section has the same formula: tiny spaced-out uppercase label + thin serif headline + one *italic terracotta word*. Repeated 8 times it becomes a gimmick (this is the classic AI-draft pattern). Body text is thin (weight 300), small and grey, so it's hard to read. |
| 3 | **Weak header** | The logo is thin, widely spaced text that blends into the peach wall. Nav labels are 12 px uppercase. It doesn't feel like a brand mark. |
| 4 | **Patchwork colour and layout** | Cream sections, dark brown arches, four different coloured scent cards, white review cards, a black Le Club box. Each section looks like it came from a different site. |
| 5 | **Unclear buying path** | The same four products appear in four places (hotspots, rooms, scent cards, Starter Set) but there is no real product photo, no product page, and trust details (shipping, returns, low smoke, origin) are buried. |

Bugs found: on phones, the sideways "rooms" section shows overlapping text ("CanCandlelight", "CoconuCoconut") as cards slide past each other. Reviews are labelled "example review", which is honest but looks unfinished.

## 2. What the good references do (and we should copy the principles, not the look)

**Penelope (from the screenshot):**
- One background colour for the whole page; sections are separated by space, not by colour blocks.
- One typeface family, few sizes, normal weights. Headlines are big but calm.
- One image shape (the oval) used consistently, always with a real photo inside.
- Floating white pill navigation; nothing boxed in, almost no borders or shadows.

**Lexington / Bucks-style one-page shop:**
- A strong, simple identity: one colour, one big headline, product on the first scroll, add-to-cart right on the homepage.
- Personality comes from one bold idea (the giant type, the curved marquee), not from many small effects.

**Nook / CANCAN (furniture):**
- The hero is a real, beautiful photo of a room; the product lives inside the scene ("shop the look").
- Navigation is simple and by category; search and cart always visible.

**The market (incense):**
- Mass brands (Hem, Satya, Nandita) sell around $5–15 and look like supermarket packaging ([Aroma Paradise](https://aromaparadise.com/blogs/news/best-incense-brands-2026-hem-satya-nandita-aum)).
- Luxury labels (Astier de Villatte, Aesop's incense) are reviewed as the "best luxury" picks, with Japanese luxury sticks around $30+ ([Who What Wear](https://www.whowhatwear.com/beauty/fragrance/best-incense)).
- Press notes boutique luxury incense is on the rise ([Robb Report](https://robbreport.com.sg/?p=106914)).
- **Our gap:** the look and feel of the luxury labels at $20. The website has to *prove* "smells expensive" visually, because nobody can smell a screen.

## 3. Shopify's 7 tips: where we stand

| Tip | Now | Fix |
|---|---|---|
| 1 Keep it simple | ✗ Too many sections and styles | Cut to 7 sections, one visual system |
| 2 Express your brand | ~ Idea is strong (the house), execution generic | Real logo, one type system, our own imagery everywhere |
| 3 Right platform | ✓ Shopify planned | Build so it ports to a Shopify theme |
| 4 High-quality images | ✗ Placeholders and soft stills | Kling batch (below), then real product photos once samples arrive |
| 5 Professionalism | ~ Footer has contact; no policies, placeholder email | Shipping/returns line near every Add to bag, real contact, consistent copy |
| 6 Social proof | ✗ Example reviews | Hide the section until real reviews exist; use "Founding batch" or press quotes later |
| 7 Checkout | n/a yet (Shopify) | Cart drawer, Shop Pay, free-shipping progress bar, no detours |

## 4. The new page (simpler, more expensive)

**Design rules**
- **Colour:** cream background everywhere (one tone), espresso text, one accent (terracotta) used only for buttons and small details. All other colour comes from photos and video.
- **Type:** one headline face (a refined serif at normal weight), one clean sans for everything else at 16–17 px, weight 400, dark enough to read. No italic accent word except once, in the hero. No uppercase labels on every section.
- **Logo:** a proper wordmark (vector), solid and legible, dark on light, light on dark.
- **Shapes:** one image shape (the arch) used consistently, always filled with a real image.
- **Motion:** the hero video, plus one gentle fade-up as sections enter. Nothing else moves.
- **No empty slots ever.** If an image doesn't exist yet, the section doesn't ship.

**Sections (top to bottom)**
1. **Hero:** the living-room video, logo, "Smells expensive. Isn't.", one button (Shop the Starter Set · $34), shop-the-look dots.
2. **Trust strip:** three short promises in one line: Free shipping over $50 · Low-smoke incense · 30-day returns (confirm policy).
3. **The Starter Set:** large photo, price, what's inside, Add to bag, shipping line. The main thing we sell, shown once and properly.
4. **Shop the scents:** four tiles, each with a mood photo, name, notes, $20, quick add. Same layout as each other.
5. **Key ingredients:** the oval row, with real macro photos (Penelope principle).
6. **The ritual:** three steps (light, let it glow, breathe) with one short video or three photos. Answers "how do I use it" and safety.
7. **Email + footer:** 10% off first order, policies, contact, socials.
Cut: the sideways rooms (the hotspots already do that job), the duplicated scent cards, the example reviews (until real ones exist), Le Club (becomes a line in the footer until it launches).

## 5. Images to make in Kling (one consistent world)
Same room, same light, same palette as the hero. All landscape and portrait versions where needed.

| Use | Image |
|---|---|
| Starter Set | The box and ceramic holder on the travertine table by the window, one stick lit (AI stand-in until real product photos) |
| Scent tiles ×4 | Dubai: brass burner, oud chips, amber light · Kyoto: hinoki bowl, white tea, morning light · Marrakech: roses, figs, zellige tile · Peach: bowl of peaches on travertine |
| Ingredients ×8 | Macro on warm cream: agarwood chips, saffron threads, amber resin, hinoki wood, white tea leaves, damask rose, fresh fig, white peach |
| The ritual ×3 | A hand-free close-up of a match lighting a stick, smoke rising, the holder with ash |

**Honesty rule:** AI images of the product are fine as mood and as stand-ins for the concept, but before taking orders the product photos must show the real box and sticks customers receive.

## 6. Order of work
1. ✅ **Hero finished:** live Kling videos (laptop + phone), seamless loop.
2. ✅ **Design system v1 (header + hero):** Marcellus wordmark centred, plain-language nav, bag icon, header turns solid on scroll, phone menu; headlines Cormorant 400, text Jost 400; one dark primary button + text link + trust line; cream fade under phone text. Next: apply to sections 2–7 as they're rebuilt.
3. **Kling image batch** (section 5), credits confirmed before each batch.
4. **Rebuild sections 2–7** one at a time, each approved on a phone before the next.
5. **Product page + cart drawer** (where ads land).
6. **Port to a Shopify theme.**
