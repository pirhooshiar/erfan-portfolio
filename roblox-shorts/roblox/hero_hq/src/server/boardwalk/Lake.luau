--[[
	Lake
	----
	The south end of the Sunny Boardwalk:

	  * Boardwalk deck  X -150..150, Z 202..222, top Y 2 (two wide steps up
	                    from the square), a railing on the water side, benches
	                    facing the water and lamps.
	  * Lake            Z 222..292, shallow (0.6 deep, you can wade in it;
	                    the ground is the floor). Its west part stops short
	                    of the big backdrop hill south-west of town.
	  * Pier            X -4..4 out to the Sunset Gazebo (Z 262..284) with
	                    benches looking out over the water.
	  * Pedal boats     three swan boats with real seats.
]]

local CollectionService = game:GetService("CollectionService")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Kit = require(script.Parent.Kit)

local K = Kit.Colors
local part = CityParts.part

local Lake = {}

local DECK_TOP = 2
local WATER_TOP = 0.6

local function slab(
	parent: Instance,
	name: string,
	x0: number,
	x1: number,
	y0: number,
	y1: number,
	z0: number,
	z1: number,
	color: Color3,
	options: CityParts.Options?
): BasePart
	return part(
		parent,
		name,
		Vector3.new(x1 - x0, y1 - y0, z1 - z0),
		CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
		color,
		options
	)
end

local function buildDeck(parent: Instance)
	local m = CityParts.model(parent, "BoardwalkDeck")
	slab(m, "Step", -150, 150, 0, 0.9, 198, 200, K.Stone, { material = Enum.Material.Pavement })
	slab(m, "Step", -150, 150, 0, 1.45, 200, 202, K.Stone, { material = Enum.Material.Pavement })
	slab(m, "Deck", -150, 150, 0, DECK_TOP, 202, 222, K.Plank, { material = Enum.Material.WoodPlanks })

	-- Railing along the water, open at the pier.
	local rail = CityParts.model(m, "Railing")
	for _, seg in { { -150, -5 }, { 5, 150 } } do
		local a, b = seg[1], seg[2]
		local n = math.ceil((b - a) / 16)
		for i = 0, n do
			local x = a + (b - a) * i / n
			x = math.clamp(x, -149.75, 149.75)
			slab(rail, "RailPost", x - 0.25, x + 0.25, DECK_TOP, DECK_TOP + 2.8, 221.25, 221.75, K.White)
		end
		slab(rail, "TopRail", a, b, DECK_TOP + 2.8, DECK_TOP + 3.2, 221.2, 221.8, K.White)
	end

	-- Benches facing the water, lamps on the town side.
	local seats = CityParts.model(m, "Benches")
	for _, x in { -136, -108, -80, -52, -24, 24, 52, 80, 108, 136 } do
		Kit.bench(seats, Kit.facing(x, DECK_TOP, 219.2, Kit.SOUTH), if x < 0 then K.Coral else K.Sky)
	end
	local lamps = CityParts.model(m, "Lamps")
	for _, x in { -122, -86, -50, -16, 16, 50, 86, 122 } do
		Kit.lamp(lamps, Kit.facing(x, DECK_TOP, 205, Kit.SOUTH), K.Coral)
	end
end

local function buildWater(parent: Instance)
	local m = CityParts.model(parent, "Lake")
	local water: CityParts.Options = { canCollide = false, castShadow = false, transparency = 0.2 }
	-- Three pieces so the lake stays clear of the backdrop hill (south-west).
	for _, r in { { -150, -12, 222, 258 }, { -12, -2, 222, 284 }, { -2, 150, 222, 292 } } do
		local w = slab(m, "Water", r[1], r[2], 0, WATER_TOP, r[3], r[4], K.Water, water)
		w.Reflectance = 0.15
	end
	-- Sandy shores (a hair above the water).
	local sand: CityParts.Options = { material = Enum.Material.Sand }
	slab(m, "Beach", -150, -12, 0, 0.7, 258, 266, K.Sand, sand)
	slab(m, "Beach", -158, -150, 0, 0.7, 222, 266, K.Sand, sand)
	slab(m, "Beach", 150, 158, 0, 0.7, 222, 298, K.Sand, sand)
	slab(m, "Beach", -2, 150, 0, 0.7, 292, 298, K.Sand, sand)
	-- Lily pads in the quiet west corner.
	for _, p in { { -130, 240 }, { -118, 250 }, { -96, 236 }, { -70, 248 }, { -40, 242 } } do
		CityParts.disc(m, "LilyPad", 2.6, 0.1, p[1], WATER_TOP + 0.05, p[2], K.Leaf, Kit.trim())
	end
end

local function buildPier(parent: Instance)
	local m = CityParts.model(parent, "Pier")
	local plank: CityParts.Options = { material = Enum.Material.WoodPlanks }
	slab(m, "PierDeck", -4, 4, DECK_TOP - 0.6, DECK_TOP, 222, 262, K.Plank, plank)
	for _, z in { 230, 242, 254 } do
		for _, x in { -3.4, 3.4 } do
			CityParts.pillar(m, "PierPost", 0.8, DECK_TOP - 0.6, x, 0, z, K.DarkWood)
		end
	end
	for _, x in { -4, 3.6 } do
		slab(m, "PierRail", x, x + 0.4, DECK_TOP, DECK_TOP + 1.2, 222, 262, K.White)
	end

	-- Sunset Gazebo at the end of the pier.
	local g = CityParts.model(m, "SunsetGazebo")
	slab(g, "Platform", -11, 11, DECK_TOP - 0.6, DECK_TOP, 262, 284, K.Plank, plank)
	for _, x in { -9.5, 9.5 } do
		for _, z in { 264, 282 } do
			CityParts.pillar(g, "PlatformPost", 1, DECK_TOP - 0.6, x, 0, z, K.DarkWood)
		end
	end
	-- Low rails on three sides; the north side is open to the pier.
	slab(g, "Rail", -11, -10.6, DECK_TOP, DECK_TOP + 1.2, 262, 284, K.White)
	slab(g, "Rail", 10.6, 11, DECK_TOP, DECK_TOP + 1.2, 262, 284, K.White)
	slab(g, "Rail", -10.6, 10.6, DECK_TOP, DECK_TOP + 1.2, 283.6, 284, K.White)
	for _, x in { -9, 9 } do
		for _, z in { 264.5, 281.5 } do
			slab(g, "Pillar", x - 0.5, x + 0.5, DECK_TOP, 11, z - 0.5, z + 0.5, K.White)
		end
	end
	slab(g, "Roof", -12, 12, 11, 11.8, 261, 285, K.Coral)
	slab(g, "Roof", -8.5, 8.5, 11.8, 13, 264.5, 281.5, K.White)
	slab(g, "Roof", -5.5, 5.5, 13, 14.2, 267.5, 278.5, K.Coral)
	slab(g, "Roof", -2.5, 2.5, 14.2, 15.4, 270.5, 275.5, K.White)
	Kit.ball(
		g,
		"FinialGlow",
		1.4,
		Vector3.new(0, 16.05, 273),
		K.Gold,
		{ material = Enum.Material.Neon, canCollide = false, castShadow = false }
	)
	local lantern =
		slab(g, "HangingLantern", -0.7, 0.7, 9.4, 11, 272.3, 273.7, K.Cream, { canCollide = false, castShadow = false })
	CollectionService:AddTag(lantern, "NightGlow")
	Kit.light(lantern, K.WarmLight, 1.5, 24, true)
	local board =
		slab(g, "GazeboSign", -7, 7, 9.2, 10.8, 261.2, 261.5, K.Royal, { canCollide = false, castShadow = false })
	Kit.sign(board, Enum.NormalId.Front, "SUNSET GAZEBO", K.White)
	-- Benches looking out over the water.
	Kit.bench(g, Kit.facing(-8.6, DECK_TOP, 273, Kit.WEST), K.Coral)
	Kit.bench(g, Kit.facing(8.6, DECK_TOP, 273, Kit.EAST), K.Coral)
	Kit.bench(g, Kit.facing(-4, DECK_TOP, 281.6, Kit.SOUTH), K.Sky)
	Kit.bench(g, Kit.facing(4, DECK_TOP, 281.6, Kit.SOUTH), K.Sky)
end

-- A pedal boat shaped like a swan (7 parts), resting on the shallow lake bed.
local function boat(parent: Instance, x: number, z: number, yaw: number, color: Color3)
	local m = CityParts.model(parent, "PedalBoat")
	local cf = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(yaw), 0)
	Kit.box(m, "Hull", Vector3.new(5, 1.2, 8), cf, 0, 0.6, 0, color)
	Kit.box(m, "Neck", Vector3.new(0.8, 3, 0.8), cf, 0, 2.7, -3.4, K.White)
	Kit.box(m, "Head", Vector3.new(1.2, 1, 1.8), cf, 0, 4.6, -3.7, K.White)
	for _, sx in { -1.1, 1.1 } do
		Kit.box(m, "Seat", Vector3.new(2, 0.4, 2), cf, sx, 1.4, 0.8, K.White, { className = "Seat", canTouch = true })
	end
	Kit.box(m, "Backrest", Vector3.new(4.4, 1.4, 0.4), cf, 0, 1.9, 2, K.White)
	for _, sx in { -2.9, 2.9 } do
		CityParts.part(m, "PaddleWheel", Vector3.new(0.6, 2.4, 2.4), cf * CFrame.new(sx, 1, 1), K.Butter, {
			shape = Enum.PartType.Cylinder,
			canCollide = false,
		})
	end
end

function Lake.build(parent: Instance): Model
	local m = CityParts.model(parent, "Waterfront")
	buildDeck(m)
	buildWater(m)
	buildPier(m)
	local boats = CityParts.model(m, "Boats")
	boat(boats, 34, 246, 20, K.Pink)
	boat(boats, 66, 268, -15, K.Sky)
	boat(boats, 100, 244, 35, K.Mint)
	return m
end

return Lake
