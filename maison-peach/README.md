# La Maison Peach

Affordable-luxury home fragrance for Canada and the US. Incense first, then candles, and possibly beauty products later.

> **One line:** a $70 home-scent experience for about $20–35. Luxury home fragrance inspired by the world's great scent cultures.

## Folder layout

```
maison-peach/
├── README.md                  ← you are here (overview + decisions so far)
├── docs/
│   ├── 01-strategy.md         ← business model, market, shipping, Canada notes
│   ├── 02-brand-identity.md   ← name, voice, colours, fonts, logo plan + ChatGPT prompts
│   ├── 03-products.md         ← trial lineup, scents, pricing, what comes later
│   ├── 04-suppliers.md        ← incense + candle + holder suppliers with prices
│   ├── 05-budget-launch.md    ← trial budget, 30-day plan, kill rules
│   ├── 06-website-plan.md     ← site map, page-by-page content, tech stack
│   ├── 07-cinematic-site-concept.md ← scroll-story homepage + ad landing page concepts
│   ├── 08-scene-image-prompts.md ← AI image prompts for every homepage scene
│   ├── 10-luxe-concept.md     ← luxury-commercial homepage + photoreal image prompts
│   ├── 11-house-concept.md    ← "La Maison" video-led homepage + media list
│   ├── 12-audit-and-plan.md   ← ⭐ audit of the live page + plan to make it premium
│   └── 09-film-shot-list.md   ← ⭐ the homepage film: 13 shots, keyframes, motion prompts (no characters)
├── assets/
│   └── logo/                  ← drop logo explorations / final SVG here
└── website/
    ├── index.html             ← first homepage concept (open in a browser)
    ├── maison-story.html      ← cinematic homepage mockup v1 (static scenes)
    ├── peach-story.html       ← v2 "The Forbidden Peach": drag-to-cut peach, powder dissolves, 3D box
    ├── house.html             ← ⭐ CURRENT: video entrance, rooms, key ingredients (media goes in media/)
    ├── luxe.html              ← concept 1: dark luxury, scroll-driven keyframes (images go in luxe/)
    ├── scroll-demo.html       ← ⭐ the opening, scroll-driven: peach snaps, falls into the house, dive inside, scent escapes
    ├── film.html              ← ⭐ v3 the film: scroll-scrubbed video clips (shows storyboard cards until clips exist)
    ├── clips/ · clips-m/      ← drop the AI video clips here (s01.mp4 …)
    ├── tools/clips-to-frames.sh ← turns clips into scroll frames + film/manifest.js
    └── scenes/                ← drop the generated paintings here (scene-00.jpg, scene-00-m.jpg …)
```

## Decisions so far

| Topic | Decision |
|---|---|
| Name | **La Maison Peach** (full / domain), **Maison Peach** (logo). Not "Le": *maison* is feminine. |
| Domain to check | lamaisonpeach.com · maisonpeach.com · .ca versions |
| Category | Home fragrance. No cosmetics for now (avoids Health Canada and FDA paperwork). |
| Trial product | **Incense sticks** + ceramic holder. Candles in phase 2. |
| Audience | Women aged 20–38 and gay men who care about aesthetics, live on TikTok and Instagram, and currently buy from Bath & Body Works and HomeSense. |
| Positioning | Looks and feels more premium than Bath & Body Works and HomeSense, priced below Aesop, Diptyque and Le Labo. |
| Story | "Scents from around the world": Dubai, Kyoto, Marrakech, plus a signature Peach scent. |
| Origin claims | **Honest.** "Inspired by Dubai" is fine. Never claim "Made in X" unless it is true. |
| Markets | Test in Canada first (cheaper ads), then the US. |
| Fulfillment | Supplier ships direct, or a small batch shipped from home. **Never** stock goods in Canada and reship to the US. |
| Budget | About $700–1,400 on product, **most of the budget on ads** (about $50/day). |
| Platform | Shopify with a custom theme (not a from-scratch store). |

## Next steps

1. [ ] Check domain + Instagram/TikTok handle availability
2. [ ] Trademark search: CIPO (Canada) and USPTO, candles and incense classes
3. [ ] Run logo prompts in ChatGPT, pick a favourite, get it redrawn as a vector file
4. [ ] Email incense suppliers (Kohgen first), order samples
5. [x] Build website concept (`website/`)
6. [ ] Quote-comparison spreadsheet
7. [x] Cinematic homepage mockup skeleton (`website/maison-story.html`)
8. [x] v2 interactive prototype (`website/peach-story.html`)
9. [x] Film player (`website/film.html`) + shot list (`docs/09`)
10. [ ] Make keyframes + clips s01–s06 (the hook), convert, review
11. [ ] Ad landing page (Lexington-style, `docs/07` §10)
