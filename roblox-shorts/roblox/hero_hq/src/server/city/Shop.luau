--[[
	Shop (DISABLED STUB - sells nothing)
	------------------------------------
	A placeholder for LATER cosmetic sales. Right now it is switched off:
	  * Shop.ENABLED is false and nothing calls into this module,
	  * it never touches MarketplaceService, so no purchase prompt can appear,
	  * it has no remotes and no UI.

	Rules for when it is turned on (see studio/brightville/monetization_plan.md):
	  * cosmetic only, never pay-to-win (no Glow, no quest skips, no speed),
	  * fixed prices, the item is shown before buying, never paid random boxes,
	  * codes from the videos stay free forever, and nothing the story needs
	    is ever paid,
	  * every paid item is also clearly marked as optional.

	To turn it on later, a person (not an agent) must: create the products in
	the Creator Dashboard, add their ids below, write the purchase handler
	(ProcessReceipt for products, UserOwnsGamePassAsync for the pass) with
	DataStore saving, and review it against the plan.
]]

local Shop = {}

Shop.ENABLED = false

export type Idea = {
	id: string,
	kind: "petSkin" | "glowColor" | "trail" | "pass",
	name: string,
	note: string,
	productId: number?, -- filled in only when it is really for sale
}

-- Future cosmetic ideas. Nothing here is for sale.
Shop.IDEAS = {
	{ id = "BatSkinMidnight", kind = "petSkin", name = "Midnight Shadow Bat", note = "dark blue bat skin" },
	{ id = "BatSkinCandy", kind = "petSkin", name = "Candy Shadow Bat", note = "pink and mint bat skin" },
	{ id = "BatSkinGoldTrim", kind = "petSkin", name = "Gold Trim Bat", note = "gold edges (not the Level 5 aura)" },
	{ id = "GlowSky", kind = "glowColor", name = "Sky Blue Glow", note = "pet glow colour" },
	{ id = "GlowBerry", kind = "glowColor", name = "Berry Glow", note = "pet glow colour" },
	{ id = "GlowMint", kind = "glowColor", name = "Mint Glow", note = "pet glow colour" },
	{ id = "TrailRainbow", kind = "trail", name = "Rainbow Trail", note = "a trail behind your avatar" },
	{ id = "TrailStars", kind = "trail", name = "Star Sparkle Trail", note = "little stars behind you" },
	{
		id = "VIP",
		kind = "pass",
		name = "Brightville VIP",
		note = "VIP name tag colour + a VIP bench; no gameplay boost",
	},
} :: { Idea }

-- Always false while the shop is disabled. Kept so later code has one place to ask.
function Shop.isForSale(_id: string): boolean
	return false
end

-- Does nothing while the shop is disabled.
function Shop.init()
	if not Shop.ENABLED then
		return
	end
	warn("[Shop] Shop.ENABLED is true but no purchase code exists yet; nothing is sold.")
end

return Shop
