# 06 · Website plan

## Platform
- **Shopify** with a **custom theme**: checkout, Shop Pay, taxes, ad tracking for Meta and TikTok, reviews, subscriptions.
- Don't build checkout from scratch.
- Build the concept as static HTML/CSS first (`../website/`), then port it to a Shopify theme (Liquid). A fully custom front end (Hydrogen) is an option much later.

## Feel
Warm, slow, sensual, editorial. Lots of cream space, big serif headlines, golden-hour imagery, subtle motion (drifting smoke, soft fades). It should feel like a $70 brand while the prices say $20.

## Site map

| Page | Purpose |
|---|---|
| **Home** | Brand, story, starter set offer |
| **Shop / Collections** | Dubai · Kyoto · Marrakech · Peach |
| **Product page** | Convert |
| **Starter set** | Where ads send people (focused, few distractions) |
| **Le Club** | Subscription (phase 2) |
| **Our Story** | "Scents from around the world" |
| **The Ritual** | How to burn incense, safety, tips (good for search traffic) |
| **FAQ / Shipping** | Canada and US shipping, returns |

## Home page, section by section
1. **Announcement bar:** "Free shipping over $50 · Canada & US"
2. **Hero:** full-screen slow-motion smoke video. Headline: *"Smells expensive. Isn't."* Button: **Shop the Starter Set**
3. **The journeys:** four cards (Dubai, Kyoto, Marrakech, Peach), each with mood, notes and an image
4. **Featured product:** starter set with price and add to cart
5. **Brand story:** short paragraph plus an image ("the world's scent rituals, brought home")
6. **The ritual:** three steps (light, let it glow, breathe) with icons
7. **Social proof:** reviews and customer videos
8. **Le Club teaser:** "A new scent, every month. $16."
9. **Email signup:** 10% off the first order
10. **Footer:** links, socials, bilingual note

## Product page
- Image gallery plus a short burning video
- Name, collection, price, Subscribe & save toggle
- **Scent notes:** top, heart, base
- **Mood:** "a warm night in the old souk"
- Details: stick count, burn time per stick, smoke level, origin (honest)
- Pairs well with (cross-sell)
- Reviews
- Safety information

## Design tokens
See `02-brand-identity.md`. Crème `#FAF4EE`, Soft Peach `#F2C4AE`, Terracotta `#D9826A`, Espresso `#2B1E1A`, Gold `#B8915A`. Cormorant Garamond for headlines, Jost for body text.

## Must-haves
- Mobile first (most traffic comes from TikTok and Instagram)
- Fast load times (compress video, lazy-load images)
- Meta Pixel + Conversions API, TikTok Pixel
- Clear shipping and returns policy (builds trust and reduces chargebacks)
- French-language version later (Quebec)
