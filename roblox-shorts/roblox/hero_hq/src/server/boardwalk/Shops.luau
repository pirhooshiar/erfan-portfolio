--[[
	Shops
	-----
	The shop row around Sunny Square: six open-front shops you can walk into
	and sit in (real Seats). Nothing is sold - the game is free; each shop
	just has a "Today's special" board that changes every in-game day.

	Each shop is built in a local frame: origin = centre of the open front on
	the paving (Y 0.4), -Z = out to the square, +Z = into the shop.
	Footprint: W (across) x D (deep); walls H tall; the front is open apart
	from a sign header 3 studs deep at the top.
]]

local CollectionService = game:GetService("CollectionService")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Kit = require(script.Parent.Kit)

local K = Kit.Colors
local box = Kit.box

local Shops = {}

local W, D, H = 20, 20, 11
local Y0 = 0.2 -- floor top in the local frame (floor sits on the paving)

export type Spec = {
	id: string,
	name: string,
	kind: string,
	front: Vector3, -- centre of the open front on the paving
	outward: Vector3, -- direction from the shop to the square
	wall: Color3,
	accent: Color3,
	awning: Color3,
	floor: Color3,
	specials: { string },
}

-- Menu boards, so Boardwalk.init can rotate the specials each day.
Shops.menus = {} :: { { label: TextLabel, specials: { string } } }

Shops.list = {
	{
		id = "Cafe",
		name = "CAPE & CUP CAFE",
		kind = "cafe",
		front = Vector3.new(-58, 0.4, 146),
		outward = Kit.EAST,
		wall = K.Cream,
		accent = K.Coral,
		awning = K.Coral,
		floor = K.Plank,
		specials = { "Cocoa Clouds", "Hero Hot Choc", "Cinnamon Swirl" },
	},
	{
		id = "Pizza",
		name = "HERO SLICE PIZZA",
		kind = "pizza",
		front = Vector3.new(-58, 0.4, 166),
		outward = Kit.EAST,
		wall = K.Butter,
		accent = K.Red,
		awning = K.Red,
		floor = K.Stone,
		specials = { "Meteor Pepperoni", "Veggie Volcano", "Triple Cheese Tower" },
	},
	{
		id = "Comics",
		name = "COMET COMICS & CARDS",
		kind = "comics",
		front = Vector3.new(-58, 0.4, 186),
		outward = Kit.EAST,
		wall = K.Sky,
		accent = K.Royal,
		awning = K.Royal,
		floor = K.Plank,
		specials = { "Blokko #1 Reprint", "Glow Hero Card Pack", "Comic Swap Day" },
	},
	{
		id = "Arcade",
		name = "ZAP ZONE ARCADE",
		kind = "arcade",
		front = Vector3.new(58, 0.4, 146),
		outward = Kit.WEST,
		wall = Color3.fromRGB(92, 70, 150),
		accent = K.Lilac,
		awning = K.Pink,
		floor = Color3.fromRGB(60, 52, 90),
		specials = { "Star Blaster High Score", "Robo Race Cup", "Two-Player Tuesday" },
	},
	{
		id = "Smoothie",
		name = "SPLASH SMOOTHIES",
		kind = "smoothie",
		front = Vector3.new(58, 0.4, 166),
		outward = Kit.WEST,
		wall = K.Mint,
		accent = K.Teal,
		awning = K.Lime,
		floor = K.White,
		specials = { "Mango Rocket", "Berry Blast", "Minty Lime Zoom" },
	},
	{
		id = "Waffles",
		name = "WAVY WAFFLES",
		kind = "waffles",
		front = Vector3.new(58, 0.4, 186),
		outward = Kit.WEST,
		wall = K.Peach,
		accent = K.Orange,
		awning = K.Orange,
		floor = K.Plank,
		specials = { "Sunrise Stack", "Choco Chip Waffle", "Berry Cloud Waffle" },
	},
} :: { Spec }

-- Floor frame inside the shop at local (x, z), facing `dir` in local terms.
local function spot(cf: CFrame, x: number, z: number, look: Vector3?): CFrame
	local p = (cf * CFrame.new(x, Y0, z)).Position
	local d = cf:VectorToWorldSpace(look or Vector3.new(0, 0, -1))
	return CFrame.lookAt(p, p + d)
end

local function counter(m: Model, cf: CFrame, x: number, spec: Spec)
	box(m, "Counter", Vector3.new(10, 3.2, 2), cf, x, Y0 + 1.6, D - 5, spec.accent)
	box(m, "CounterTop", Vector3.new(10.6, 0.3, 2.6), cf, x, Y0 + 3.35, D - 5, K.White)
end

local function tableSets(m: Model, cf: CFrame, spots: { { number } }, spec: Spec)
	for _, s in spots do
		Kit.tableSet(m, spot(cf, s[1], s[2], Vector3.new(0, 0, -1)), K.White, spec.accent)
	end
end

local furnish: { [string]: (Model, CFrame, Spec) -> () } = {}

furnish.cafe = function(m, cf, spec)
	counter(m, cf, 0, spec)
	tableSets(m, cf, { { -4.5, 5 }, { 4.5, 9 } }, spec)
	box(m, "CoffeeMachine", Vector3.new(2.2, 2, 1.4), cf, -3, Y0 + 4.5, D - 5, K.Steel)
	box(m, "CakeDome", Vector3.new(1.6, 1.2, 1.6), cf, 2.5, Y0 + 4.1, D - 5, K.Pink, Kit.trim())
end

furnish.pizza = function(m, cf, spec)
	counter(m, cf, 1.5, spec)
	tableSets(m, cf, { { -4.5, 5 }, { 4.5, 9 } }, spec)
	box(m, "Oven", Vector3.new(3, 4, 3), cf, -7.5, Y0 + 2, D - 2.5, Color3.fromRGB(190, 96, 70), {
		material = Enum.Material.Brick,
	})
	Kit.ball(m, "OvenDome", 3, (cf * CFrame.new(-7.5, Y0 + 4.4, D - 2.5)).Position, Color3.fromRGB(170, 84, 62))
	local fire = box(m, "OvenFireGlow", Vector3.new(1.8, 0.9, 0.2), cf, -7.5, Y0 + 1.4, D - 4.1, K.Orange, {
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
	Kit.light(fire, K.Orange, 0.8, 8, false)
end

furnish.comics = function(m, cf, spec)
	counter(m, cf, 0, spec)
	local stripColors = { K.Red, K.Butter, K.Mint }
	for _, side in { -1, 1 } do
		box(m, "Shelf", Vector3.new(1.2, 7, 10), cf, side * 8.4, Y0 + 3.5, 8, K.DarkWood)
		for i, y in { 2, 4.2, 6.4 } do
			box(
				m,
				"ComicRow",
				Vector3.new(0.2, 1.2, 9.4),
				cf,
				side * 7.7,
				Y0 + y,
				8,
				stripColors[(i + (side > 0 and 1 or 0)) % 3 + 1],
				Kit.trim()
			)
		end
		Kit.chair(m, spot(cf, side * 4.6, 11.5, Vector3.new(side, 0, 0)), K.Butter)
	end
	Kit.tableSet(m, spot(cf, 0, 5), K.White, spec.accent)
	for i, color in { K.Gold, K.Coral, K.Mint } do
		local card = box(m, "HeroCard", Vector3.new(1.2, 1.8, 0.2), cf, -3 + i * 1.5, Y0 + 4.4, D - 5.6, color, {
			canCollide = false,
			castShadow = false,
		})
		Kit.sign(card, Enum.NormalId.Front, "★", K.White)
	end
end

local GAMES = { "STAR BLASTER", "ROBO RACE", "CAPE DASH", "PIXEL PUPS", "METEOR MAZE", "SKY HOPPER" }
local SCREENS = { K.Sky, K.Pink, K.Lime, K.Butter, K.Coral, K.Mint }

furnish.arcade = function(m, cf, spec)
	counter(m, cf, 0, spec)
	local n = 0
	for _, side in { -1, 1 } do
		for j, z in { 3.5, 7.5, 11.5 } do
			n += 1
			local cab = CityParts.model(m, "ArcadeCabinet")
			box(cab, "Body", Vector3.new(2.4, 6, 3), cf, side * 7.8, Y0 + 3, z, Color3.fromRGB(40, 36, 70))
			local face = if side < 0 then Enum.NormalId.Right else Enum.NormalId.Left
			local screen = box(cab, "ScreenGlow", Vector3.new(0.2, 2.2, 2.4), cf, side * 6.5, Y0 + 4.2, z, SCREENS[n], {
				material = Enum.Material.Neon,
				canCollide = false,
				castShadow = false,
			})
			local marquee = box(cab, "Marquee", Vector3.new(0.3, 0.9, 3), cf, side * 6.45, Y0 + 5.75, z, K.Dark, {
				canCollide = false,
				castShadow = false,
			})
			Kit.sign(marquee, face, GAMES[n], SCREENS[n])
			CollectionService:AddTag(screen, "ArcadeScreen")
			if j ~= 2 then
				Kit.stool(m, spot(cf, side * 4.8, z, Vector3.new(side, 0, 0)), spec.awning)
			end
		end
	end
	box(m, "FloorGlowStrip", Vector3.new(1.2, 0.05, 13), cf, 0, Y0 + 0.025, 7.5, K.Lilac, {
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
end

furnish.smoothie = function(m, cf, spec)
	counter(m, cf, 0, spec)
	for _, x in { -4, -1.3, 1.3, 4 } do
		Kit.stool(m, spot(cf, x, D - 7.4, Vector3.new(0, 0, 1)), K.Coral)
	end
	for i, color in { K.Orange, K.Pink, K.Lime } do
		Kit.ball(m, "Fruit", 1.2, (cf * CFrame.new(-4.2 + i * 1.4, Y0 + 4.1, D - 4.6)).Position, color, Kit.trim())
	end
	for _, x in { 2.6, 3.8 } do
		box(m, "Blender", Vector3.new(0.8, 1.6, 0.8), cf, x, Y0 + 4.3, D - 4.6, K.Pink, {
			canCollide = false,
			castShadow = false,
			transparency = 0.3,
		})
	end
	tableSets(m, cf, { { 0, 5 } }, spec)
end

furnish.waffles = function(m, cf, spec)
	counter(m, cf, 0, spec)
	tableSets(m, cf, { { -4.5, 5 }, { 4.5, 9 } }, spec)
	box(m, "WaffleStack", Vector3.new(2.2, 0.5, 2.2), cf, 0, Y0 + 3.75, D - 5, K.Gold, Kit.trim())
	box(m, "WaffleStack", Vector3.new(2, 0.5, 2), cf, 0, Y0 + 4.25, D - 5, K.Butter, Kit.trim())
end

local function buildShop(parent: Instance, spec: Spec): Model
	local m = CityParts.model(parent, spec.id)
	local cf = CFrame.lookAt(spec.front, spec.front + spec.outward)

	-- Shell: floor, three walls, a roof, and a sign header over the open front.
	box(m, "Floor", Vector3.new(W, 0.2, D), cf, 0, 0.1, D / 2, spec.floor, { material = Enum.Material.WoodPlanks })
	for _, side in { -1, 1 } do
		box(m, "Wall", Vector3.new(1, H, D), cf, side * (W / 2 - 0.5), Y0 + H / 2, D / 2, spec.wall)
	end
	box(m, "BackWall", Vector3.new(W - 2, H, 1), cf, 0, Y0 + H / 2, D - 0.5, spec.wall)
	box(m, "Header", Vector3.new(W - 2, 3, 1), cf, 0, Y0 + H - 1.5, 0.5, spec.wall)
	box(m, "Roof", Vector3.new(W + 1, 1, D + 1), cf, 0, Y0 + H + 0.5, D / 2, K.White)
	box(m, "RoofTrim", Vector3.new(W + 1, 0.8, 0.6), cf, 0, Y0 + H + 1.4, -0.2, spec.accent, Kit.trim())

	local board = box(m, "SignBoard", Vector3.new(W - 4, 2.4, 0.3), cf, 0, Y0 + H - 1.5, -0.15, spec.accent, {
		castShadow = false,
	})
	Kit.sign(board, Enum.NormalId.Front, spec.name, K.White)
	box(m, "SignGlow", Vector3.new(W - 4, 0.25, 0.35), cf, 0, Y0 + H - 0.175, -0.175, K.Butter, {
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})

	-- Striped awning sloping out over the doorway.
	for i = 1, 4 do
		local x = -W / 2 + (i - 0.5) * W / 4
		CityParts.part(
			m,
			"Awning",
			Vector3.new(W / 4, 0.3, 4.2),
			cf * CFrame.new(x, Y0 + H - 3.6, -2.1) * CFrame.Angles(math.rad(-16.7), 0, 0),
			if i % 2 == 0 then K.White else spec.awning,
			{ canCollide = false, castShadow = true }
		)
	end
	box(m, "AwningValance", Vector3.new(W, 0.6, 0.2), cf, 0, Y0 + H - 4.5, -4.1, spec.awning, Kit.trim())

	-- Warm ceiling light (always on, a little brighter at night).
	local lamp = box(m, "CeilingLight", Vector3.new(4, 0.3, 4), cf, 0, Y0 + H - 0.15, D / 2, K.Cream, {
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
	local light = Kit.light(lamp, K.WarmLight, 1, 24, false)
	CollectionService:AddTag(light, "ShopLight")

	-- Today's special board on the back wall.
	local menu = box(m, "MenuBoard", Vector3.new(10, 3.6, 0.2), cf, 0, Y0 + 7.6, D - 1.1, K.Dark, {
		canCollide = false,
		castShadow = false,
	})
	local label = Kit.board(menu, Enum.NormalId.Front, "TODAY'S SPECIAL", spec.specials[1], K.White)
	table.insert(Shops.menus, { label = label, specials = spec.specials })

	local fn = furnish[spec.kind]
	if fn then
		fn(m, cf, spec)
	end
	return m
end

function Shops.build(parent: Instance): Model
	local row = CityParts.model(parent, "ShopRow")
	for _, spec in Shops.list do
		buildShop(row, spec)
	end
	return row
end

-- Show special number `day` (1-based, wraps) on every menu board.
function Shops.setDay(day: number)
	for _, menu in Shops.menus do
		local n = #menu.specials
		menu.label.Text = menu.specials[(day - 1) % n + 1]
	end
end

return Shops
