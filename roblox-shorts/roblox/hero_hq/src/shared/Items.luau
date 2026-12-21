--[[
	Items
	-----
	Every collectable in Blokko Hero HQ. The Collection screen shows
	SLOT_COUNT slots; any slot without an item here shows as a locked "???".

	To add a new episode item later:
	  1. Add an entry below (unique id, slot 2, 3 or 4).
	  2. If it is a pet, add a builder for it in PetModels.
	  3. Publish the place, THEN add its code through Open Cloud (see README).
	A code that points at an item id that is not in this list is refused
	politely ("coming soon"), and the player can try again after the update.
]]

export type Item = {
	id: string,
	name: string,
	kind: "Pet" | "Held" | "Wear",
	slot: number,
	blurb: string,
}

local Items = {}

Items.SLOT_COUNT = 4

Items.list = {
	{
		id = "ShadowBat",
		name = "Gloom's Shadow Bat",
		kind = "Pet",
		slot = 1,
		blurb = "A tiny bat that glows gold when you jump.",
	},
	{
		id = "PuffyJacket",
		name = "Benji's Puffy Jacket",
		kind = "Wear",
		slot = 3,
		blurb = "A big cosy puffy jacket. Benji always has one!",
	},
	-- Planned for Part 2, no code yet: Kai's Foam Finger, kind "Held",
	-- model in HeldModels.FoamFinger. Re-add it here with its new code later.
} :: { Item }

Items.byId = {} :: { [string]: Item }
Items.bySlot = {} :: { [number]: Item }
for _, item in Items.list do
	Items.byId[item.id] = item
	Items.bySlot[item.slot] = item
end

function Items.isValid(id: any): boolean
	return type(id) == "string" and Items.byId[id] ~= nil
end

return Items
