--[[
	StreetLife
	----------
	The "City Life" layer along Main Street, so Brightville feels like a real
	little city. Inspired by how real towns dress a high street; nothing is
	copied from another game.

	  * Traffic lights at four junctions (Boardwalk Lane X 0, the two Sunny
	    Avenues X -132 / 130, Hero Street X 246), with green street-name blades
	    on the south poles and zebra stripes at the three new junctions.
	    StreetLife.client.luau cycles the lamps (green, amber, red).
	  * Three bus shelters on the north verge, each with a bench Seat, a route
	    board listing the Places (from Shared.Zones) and a "BUS" sign on the
	    curb. Decorative only (the town's little bus loops Main Street).
	  * Street furniture: fire hydrants, post boxes, bins, bike racks,
	    newspaper-style boxes (no text), planters and a Maple Lane sign post.
	  * Diamond bunting strung across Main Street near the plaza (cords at
	    Y 17.3, flags no lower than Y 15.7, well above the traffic).

	Where things go: the north grass verge (Z 65..70) holds the bigger props.
	Poles stand on the curbs (Z 73.65 / 86.35), clear of the walkers' lines
	(Z 72 and 88) and of the road. Only paint touches the road. A few hydrants
	sit at the back edge of the south sidewalk away from the house fronts and
	the new side streets, leaving at least 3 studs to walk.

	build() makes workspace.BrightvilleStreetLife (skipped if it exists).
	init() switches the shelter lights at night with the same rule as
	Decor's street lamps (Lighting.ClockTime >= 18 or < 6.3).
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Furniture = require(script.Parent.Furniture)
local Signals = require(script.Parent.Signals)
local Layout = require(ReplicatedStorage.Shared.Layout)
local Zones = require(ReplicatedStorage.Shared.Zones)

local C = Layout.Colors

local StreetLife = {}

local ROOT_NAME = "BrightvilleStreetLife"

local VERGE_Z = 67.6 -- middle of the grass verge (Z 65..70)
local CURB_N = 73.65 -- north curb (Z 73.3..74, top 0.44)
local CURB_S = 86.35 -- south curb (Z 86..86.7, top 0.44)
local CURB_TOP = 0.44
local WALK_TOP = 0.4
local SOUTH_BACK_Z = 89.45 -- back edge of the south sidewalk (props <= 0.9 deep)

-- Junctions: x of the side street, where its two light poles stand, the
-- cross-street name, the zebra width (nil = the road already has one) and
-- the cycle offset so neighbouring lights are not all in step.
type Junction = {
	name: string,
	x: number,
	cross: string,
	north: Vector3,
	south: Vector3,
	zebra: number?,
	phase: number,
}

local JUNCTIONS: { Junction } = {
	{
		-- The plaza crossing: the north pole stands on the verge beside the walkway.
		name = "BoardwalkLane",
		x = 0,
		cross = "Boardwalk Lane",
		north = Vector3.new(-7.5, 0, 69.3),
		south = Vector3.new(-7.5, CURB_TOP, CURB_S),
		zebra = nil,
		phase = 0,
	},
	{
		name = "SunnyAvenueWest",
		x = -132,
		cross = "Sunny Avenue",
		north = Vector3.new(-120.5, CURB_TOP, CURB_N),
		south = Vector3.new(-143.5, CURB_TOP, CURB_S),
		zebra = 8,
		phase = 6,
	},
	{
		name = "SunnyAvenueEast",
		x = 130,
		cross = "Sunny Avenue",
		north = Vector3.new(118.5, CURB_TOP, CURB_N),
		south = Vector3.new(141.5, CURB_TOP, CURB_S),
		zebra = 8,
		phase = 12,
	},
	{
		name = "HeroStreet",
		x = 246, -- Hero Street's road is X 240..252
		cross = "Hero Street",
		north = Vector3.new(238, CURB_TOP, CURB_N),
		south = Vector3.new(253.6, CURB_TOP, CURB_S),
		zebra = 8,
		phase = 3,
	},
}

-- Bus shelters on the north verge (x of the shelter, x of the curb sign).
local BUS_STOPS = {
	{ x = -250, sign = -243 },
	{ x = -24, sign = -17.5 },
	{ x = 190, sign = 197 },
}

-- Bunting lines across the road near the plaza.
local BUNTING_X = { -60, -36, 36, 60 }
local BUNTING_COLORS = {
	C.Red,
	C.Gold,
	C.Royal,
	Color3.fromRGB(120, 220, 180),
	Color3.fromRGB(255, 150, 196),
	Color3.fromRGB(255, 150, 60),
}

-- Props: kind, x, and where ("verge" = north grass, "south" = back of the
-- south sidewalk). Spaced clear of the shelters, poles, the walkway (X -6..6),
-- the pine tree at X -73 and the new side streets.
type Prop = { kind: string, x: number, where: string }
local PROPS: { Prop } = {
	{ kind = "planter", x = -330, where = "verge" },
	{ kind = "hydrant", x = -300, where = "verge" },
	{ kind = "bin", x = -262, where = "verge" },
	{ kind = "paperBox", x = -237, where = "verge" },
	{ kind = "planter", x = -210, where = "verge" },
	{ kind = "planter", x = -160, where = "verge" },
	{ kind = "hydrant", x = -126, where = "verge" },
	{ kind = "planter", x = -100, where = "verge" },
	{ kind = "bikeRack", x = -88, where = "verge" },
	{ kind = "bin", x = -50, where = "verge" },
	{ kind = "postBox", x = -14, where = "verge" },
	{ kind = "paperBox", x = 10, where = "verge" },
	{ kind = "postBox", x = 13, where = "verge" },
	{ kind = "planter", x = 22, where = "verge" },
	{ kind = "bin", x = 48, where = "verge" },
	{ kind = "hydrant", x = 70, where = "verge" },
	{ kind = "bikeRack", x = 88, where = "verge" },
	{ kind = "planter", x = 100, where = "verge" },
	{ kind = "postBox", x = 140, where = "verge" },
	{ kind = "planter", x = 160, where = "verge" },
	{ kind = "bin", x = 177, where = "verge" },
	{ kind = "paperBox", x = 203, where = "verge" },
	{ kind = "bikeRack", x = 225, where = "verge" },
	{ kind = "hydrant", x = 250, where = "verge" },
	{ kind = "bin", x = 265, where = "verge" },
	{ kind = "planter", x = 300, where = "verge" },
	{ kind = "postBox", x = 340, where = "verge" },
	-- South sidewalk, back edge (away from house doors and side streets).
	{ kind = "hydrant", x = -320, where = "south" },
	{ kind = "hydrant", x = -240, where = "south" },
	{ kind = "hydrant", x = 150, where = "south" },
	{ kind = "hydrant", x = 300, where = "south" },
	{ kind = "hydrant", x = 345, where = "south" },
}

-- Stop list for the route boards: every Place, in menu order.
local function stopList(): string
	local zones = table.clone(Zones.list)
	table.sort(zones, function(a, b)
		return a.order < b.order
	end)
	local names = {}
	for _, z in zones do
		table.insert(names, z.name)
	end
	return table.concat(names, " · ")
end

local function buildBunting(parent: Instance, x: number, colorOffset: number)
	local m = CityParts.model(parent, "Bunting")
	local top = 17.6
	local cordY = 17.3
	local zN, zS = 69.2, CURB_S
	local pole = Color3.fromRGB(58, 62, 74)
	CityParts.pillar(m, "Pole", 0.35, top, x, 0, zN, pole)
	CityParts.pillar(m, "Pole", 0.35, top - CURB_TOP, x, CURB_TOP, zS, pole)
	for _, z in { zN, zS } do
		CityParts.part(
			m,
			"PoleCap",
			Vector3.new(0.7, 0.7, 0.7),
			CFrame.new(x, top + 0.2, z),
			C.Gold,
			{ shape = Enum.PartType.Ball, canCollide = false, castShadow = false }
		)
	end
	CityParts.beam(m, "Cord", Vector3.new(x, cordY, zN), Vector3.new(x, cordY, zS), 0.12, C.White, CityParts.trim())
	local n = 8
	local half = 1.1 * math.sqrt(2) / 2
	for i = 1, n do
		local z = zN + (zS - zN) * i / (n + 1)
		local color = BUNTING_COLORS[(i + colorOffset) % #BUNTING_COLORS + 1]
		CityParts.part(
			m,
			"Pennant",
			Vector3.new(0.08, 1.1, 1.1),
			CFrame.new(x, cordY - half, z) * CFrame.Angles(math.rad(45), 0, 0),
			color,
			CityParts.trim()
		)
	end
end

local function buildProp(parent: Instance, prop: Prop, i: number)
	local baseY = if prop.where == "south" then WALK_TOP else 0
	local z = if prop.where == "south" then SOUTH_BACK_Z else VERGE_Z
	local k = prop.kind
	if k == "planter" then
		Furniture.planter(parent, prop.x, baseY, z, Furniture.FLOWERS[i % #Furniture.FLOWERS + 1])
	elseif k == "hydrant" then
		Furniture.hydrant(parent, prop.x, baseY, z)
	elseif k == "bin" then
		Furniture.bin(parent, prop.x, baseY, z, Furniture.BINS[i % #Furniture.BINS + 1])
	elseif k == "paperBox" then
		Furniture.paperBox(parent, prop.x, baseY, z, Furniture.BOXES[i % #Furniture.BOXES + 1])
	elseif k == "postBox" then
		Furniture.postBox(parent, prop.x, baseY, z)
	elseif k == "bikeRack" then
		Furniture.bikeRack(parent, prop.x, baseY, z)
	end
end

function StreetLife.build(): Model?
	if workspace:FindFirstChild(ROOT_NAME) then
		return nil
	end
	local root = Instance.new("Model")
	root.Name = ROOT_NAME

	local lights = CityParts.model(root, "TrafficLights")
	local crossings = CityParts.model(root, "Crossings")
	for _, j in JUNCTIONS do
		Signals.light(lights, j.name .. "North", j.north.X, j.north.Y, j.north.Z, j.phase)
		local south = Signals.light(lights, j.name .. "South", j.south.X, j.south.Y, j.south.Z, j.phase)
		Signals.blade(south, "Main Street", j.south.X, 6.9, j.south.Z, true)
		Signals.blade(south, j.cross, j.south.X, 7.55, j.south.Z, false)
		if j.zebra then
			Signals.crossing(crossings, j.x, j.zebra)
		end
	end
	-- Maple Lane (X -204..-186) has no lights: a sign post on the south curb, west of it.
	Signals.signPost(root, -205, CURB_TOP, CURB_S, "Maple Lane")

	local stops = CityParts.model(root, "BusStops")
	local stopText = stopList()
	for _, s in BUS_STOPS do
		Furniture.busStop(stops, s.x, s.sign, stopText)
	end

	local props = CityParts.model(root, "StreetFurniture")
	for i, prop in PROPS do
		buildProp(props, prop, i)
	end

	local bunting = CityParts.model(root, "Bunting")
	for i, x in BUNTING_X do
		buildBunting(bunting, x, i)
	end

	local count = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			count += 1
		end
	end
	root:SetAttribute("PartCount", count)
	root.Parent = workspace
	print(string.format("[StreetLife] Main Street dressed: %d parts.", count))
	return root
end

local started = false

local function isNight(clock: number): boolean
	return clock >= 18 or clock < 6.3
end

function StreetLife.init()
	if started then
		return
	end
	started = true
	local wasNight: boolean? = nil
	local function apply()
		local night = isNight(Lighting.ClockTime)
		if night == wasNight then
			return
		end
		wasNight = night
		for _, p in CollectionService:GetTagged(Furniture.GLOW_TAG) do
			if p:IsA("BasePart") then
				p.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
				local light = p:FindFirstChildOfClass("PointLight")
				if light then
					light.Enabled = night
				end
			end
		end
	end
	apply()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(apply)
end

return StreetLife
