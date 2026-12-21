# Brightville: monetization plan (for later, nothing is sold now)

Status, Dec 20, 2026: **the game sells nothing.** `src/server/city/Shop.luau` is a disabled stub. `Shop.ENABLED = false`, nothing calls into it, and no script in the game uses `MarketplaceService`, so no purchase prompt can appear.

## When to switch it on

Only after the free game has proved itself (see ROBLOX_HANDOFF "Money plan"):
- Weeks 1–2 are free. Watch visits from Shorts, code redemptions, session length and Day-1 return in the Creator Dashboard.
- The first money is free money: **Premium Payouts** (Roblox pays for time Premium players spend in the game). It needs no paid items.
- Paid cosmetics come only if engagement is good. A person, not an agent, makes the products and reviews the purchase code.

## Kid-safe rules (hard rules, never break them)

1. **Cosmetic only.** Pet skins, glow colours, trails, name-tag colours and a VIP look. Nothing paid changes gameplay.
2. **Never pay-to-win.** No paid Glow, no quest skips, no star magnets, no speed or jump boosts, no "2x Glow" passes and no exclusive areas that hold game content.
3. **No paid random boxes.** No eggs, spins, crates or mystery items for Robux. Every paid item is shown exactly before you buy it, at a fixed price.
4. **Codes from the videos stay free forever.** A code never needs a purchase, a like, a comment, a subscribe or a share.
5. **Nothing the story needs is paid.** Quest chapters, story pets and items from the hero series stay free.
6. **No pressure.** No countdown timers on offers, no "only 3 left", no pop-ups at spawn and no begging NPCs. The shop opens only when a player taps it.
7. **Free players stay first-class.** Everything that is fun (the stage, the play park, the rooftop run, hoops, quests, stars, the pet and its Level 5 aura) stays free.
8. **Honest labels.** Every paid button says the price in Robux and "optional". Prices are small and fixed.
9. **Roblox's rules apply.** Follow Roblox's monetization and Kids/Select policies, answer the Maturity & Compliance Questionnaire honestly, and let Roblox's spending controls for parents work as they are.

## Ideas list (the same as `Shop.IDEAS`)

| Kind | Ideas |
|---|---|
| Pet skins | Midnight Shadow Bat, Candy Shadow Bat, Gold Trim Bat (not the earned Level 5 aura) |
| Glow colours | Sky Blue, Berry, Mint |
| Trails | Rainbow Trail, Star Sparkle Trail |
| VIP pass (game pass) | VIP name-tag colour and a VIP bench by the stage. No gameplay boost and no locked area with content. |
| Private servers | Free or very cheap, so friend groups can play together |

## How to turn it on later (checklist)

1. Create each product or pass in the Creator Dashboard, with fixed prices.
2. Put the ids in `Shop.IDEAS[...].productId`.
3. Write the purchase handler: `ProcessReceipt` for developer products, or `UserOwnsGamePassAsync` for the pass. Grant the item and save it in `PlayerData` before returning `PurchaseGranted`.
4. Add a small SHOP button and panel that shows the exact item and price. Don't show it at spawn.
5. Review the work against this file, test in Studio, then publish.
