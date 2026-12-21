--[[
	Boardwalk
	---------
	The Sunny Boardwalk district, south of Main Street (Zones id "Boardwalk",
	rect X -160..160, Z 114..300). Everything goes under one Model,
	workspace.BrightvilleBoardwalk.

	  * Ways in      a lane through the gap between the two middle shops on
	                 Main Street (X 0, under a SUNNY BOARDWALK arch), two
	                 side lanes (X +-30) and two wide avenues with arches past
	                 both ends of the house row (X -132 and X 130).
	  * Sunny Square paved square X -80..80, Z 116..198 with the clock tower
	                 at (0, 157) (its hands show the game clock), benches,
	                 planters, lamps and umbrella tables.
	  * Shop row     six open-front shops you can walk into and sit in
	                 (Shops.luau): three on each side of the square.
	  * Parks        trees, benches and flowers west and east of the shops.
	  * Waterfront   boardwalk deck, shallow lake, pier and Sunset Gazebo,
	                 pedal boats (Lake.luau).

	Two calls from Main.server.luau:
	    Boardwalk.build()  -- static parts; skips if the model already exists
	    Boardwalk.init()   -- lamps and signs follow the clock, the tower's
	                       -- hands turn, menu specials change each morning
	Nothing here uses asset ids, DataStores or players.
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local CityParts = require(script.Parent.Parent.city.CityParts)
local DayNight = require(script.Parent.Parent.city.DayNight)
local Kit = require(script.Parent.Kit)
local Shops = require(script.Parent.Shops)
local Lake = require(script.Parent.Lake)

local K = Kit.Colors
local part = CityParts.part

local Boardwalk = {}

Boardwalk.ROOT_NAME = "BrightvilleBoardwalk"
local PAVE_TOP = 0.4
local TOWER = Vector3.new(0, 0, 157)

type Clock = { frame: CFrame, hour: BasePart, minute: BasePart }
local clocks: { Clock } = {}
local initialized = false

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

local PAVING: CityParts.Options = { material = Enum.Material.Pavement, castShadow = false }

---------------------------------------------------------------------------
-- Ways in from Main Street
---------------------------------------------------------------------------

local function arch(parent: Instance, x0: number, x1: number, z: number, baseY: number, height: number)
	local m = CityParts.model(parent, "Arch")
	local w = 1.2
	for _, x in { x0 + w / 2, x1 - w / 2 } do
		slab(m, "Pillar", x - w / 2, x + w / 2, baseY, baseY + height, z - w / 2, z + w / 2, K.White)
	end
	local beam = slab(m, "SignBeam", x0, x1, baseY + height, baseY + height + 2.6, z - 0.6, z + 0.6, K.Coral)
	Kit.sign(beam, Enum.NormalId.Front, "SUNNY BOARDWALK", K.White)
	Kit.sign(beam, Enum.NormalId.Back, "MAIN STREET", K.White)
	slab(m, "ArchGlow", x0 + w, x1 - w, baseY + height - 0.3, baseY + height, z - 0.2, z + 0.2, K.Butter, {
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
end

local function buildWaysIn(root: Instance)
	local m = CityParts.model(root, "WaysIn")
	-- Lanes through the 5-stud gaps between the middle shops (X -2.5..2.5 etc).
	for _, x in { -30, 0, 30 } do
		slab(m, "Lane", x - 2.2, x + 2.2, 0.1, PAVE_TOP, 90, 116, K.Paving, PAVING)
	end
	-- Wide avenues past both ends of the house row.
	slab(m, "Avenue", -142, -122, 0.1, PAVE_TOP, 90, 116, K.Paving, PAVING)
	slab(m, "Avenue", 120, 140, 0.1, PAVE_TOP, 90, 116, K.Paving, PAVING)
	arch(m, -142, -122, 104, PAVE_TOP, 11)
	arch(m, 120, 140, 104, PAVE_TOP, 11)

	-- A slim arch over the middle lane, just behind the shops (seen from the crossing).
	local mid = CityParts.model(m, "LaneArch")
	for _, x in { -3.4, 3.4 } do
		slab(mid, "Pillar", x - 0.45, x + 0.45, 0, 10.4, 112.55, 113.45, K.White)
	end
	local beam = slab(mid, "SignBeam", -3.85, 3.85, 10.4, 12.2, 112.5, 113.5, K.Coral)
	Kit.sign(beam, Enum.NormalId.Front, "SUNNY BOARDWALK", K.White)
	Kit.sign(beam, Enum.NormalId.Back, "MAIN STREET", K.White)
end

---------------------------------------------------------------------------
-- Sunny Square and the clock tower
---------------------------------------------------------------------------

local function clockFace(m: Model, center: Vector3, normal: Vector3)
	local frame = CFrame.lookAt(center, center + normal)
	local face = part(m, "ClockFace", Vector3.new(0.3, 7, 7), frame * CFrame.Angles(0, math.rad(90), 0), K.White, {
		shape = Enum.PartType.Cylinder,
		castShadow = false,
	})
	CollectionService:AddTag(face, "NightGlow")
	local hour = part(m, "HourHand", Vector3.new(0.5, 2.2, 0.15), frame, K.Dark, Kit.trim())
	local minute = part(m, "MinuteHand", Vector3.new(0.35, 3, 0.15), frame, K.Dark, Kit.trim())
	table.insert(clocks, { frame = frame, hour = hour, minute = minute })
end

local function setHands(clock: number)
	local h = (clock % 12) / 12 * math.pi * 2
	local mn = (clock % 1) * math.pi * 2
	for _, c in clocks do
		c.hour.CFrame = c.frame * CFrame.Angles(0, 0, h) * CFrame.new(0, 0.8, -0.25)
		c.minute.CFrame = c.frame * CFrame.Angles(0, 0, mn) * CFrame.new(0, 1.2, -0.35)
	end
end

local function buildTower(parent: Instance)
	local m = CityParts.model(parent, "ClockTower")
	local x, z = TOWER.X, TOWER.Z
	local stone: CityParts.Options = { material = Enum.Material.Pavement }
	slab(m, "Plinth", x - 8, x + 8, PAVE_TOP, 0.9, z - 8, z + 8, K.Stone, stone)
	slab(m, "Plinth", x - 6.5, x + 6.5, 0.9, 1.4, z - 6.5, z + 6.5, K.Stone, stone)
	slab(m, "Shaft", x - 4, x + 4, 1.4, 29.4, z - 4, z + 4, K.Cream)
	for _, sx in { -4, 4 } do
		for _, sz in { -4, 4 } do
			slab(m, "CornerTrim", x + sx - 0.5, x + sx + 0.5, 1.4, 29.4, z + sz - 0.5, z + sz + 0.5, K.Coral)
		end
	end
	for _, y in { 10.4, 20.4 } do
		slab(m, "Band", x - 4.6, x + 4.6, y, y + 0.8, z - 4.6, z + 4.6, K.Gold)
	end
	local plaque = slab(m, "Plaque", x - 3, x + 3, 4, 5.6, z - 4.2, z - 4, K.Royal, { castShadow = false })
	Kit.sign(plaque, Enum.NormalId.Front, "SUNNY SQUARE", K.White)

	-- Clock box with a face on every side.
	slab(m, "ClockBox", x - 5, x + 5, 29.4, 37.4, z - 5, z + 5, K.Royal)
	for _, n in { Kit.NORTH, Kit.SOUTH, Kit.EAST, Kit.WEST } do
		clockFace(m, Vector3.new(x, 33.4, z) + n * 5.15, n)
	end

	-- Open belfry with a golden bell, then a stepped roof and a glowing star.
	for _, sx in { -4.5, 4.5 } do
		for _, sz in { -4.5, 4.5 } do
			slab(m, "BelfryPost", x + sx - 0.5, x + sx + 0.5, 37.4, 43.4, z + sz - 0.5, z + sz + 0.5, K.White)
		end
	end
	slab(m, "BellHanger", x - 0.2, x + 0.2, 42.4, 43.4, z - 0.2, z + 0.2, K.Steel, Kit.trim())
	Kit.ball(m, "Bell", 3, Vector3.new(x, 40.9, z), K.Gold, { canCollide = false })
	slab(m, "Roof", x - 6, x + 6, 43.4, 44.4, z - 6, z + 6, K.Coral)
	slab(m, "Roof", x - 4.5, x + 4.5, 44.4, 46.4, z - 4.5, z + 4.5, K.White)
	slab(m, "Roof", x - 3, x + 3, 46.4, 48.4, z - 3, z + 3, K.Coral)
	slab(m, "Roof", x - 1.5, x + 1.5, 48.4, 50.4, z - 1.5, z + 1.5, K.White)
	CityParts.pillar(m, "Spire", 0.6, 4, x, 50.4, z, K.Gold, Kit.trim())
	local star = Kit.ball(m, "StarGlow", 1.8, Vector3.new(x, 55.2, z), K.Gold, {
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
	Kit.light(star, K.WarmLight, 2, 30, true)

	-- Benches around the tower (facing out) and planters on the corners.
	for _, n in { Kit.NORTH, Kit.SOUTH, Kit.EAST, Kit.WEST } do
		local p = TOWER + n * 12
		Kit.bench(m, Kit.facing(p.X, PAVE_TOP, p.Z, n), K.Coral)
	end
	local flowers = { K.Pink, K.Coral, K.Lilac, K.Red }
	local i = 0
	for _, sx in { -10.5, 10.5 } do
		for _, sz in { -10.5, 10.5 } do
			i += 1
			Kit.planter(m, x + sx, PAVE_TOP, z + sz, K.White, flowers[i])
		end
	end
end

local function buildSquare(root: Instance)
	local m = CityParts.model(root, "SunnySquare")
	slab(m, "Paving", -80, 80, 0.1, PAVE_TOP, 116, 198, K.Paving, PAVING)
	slab(m, "Paving", -142, -80, 0.1, PAVE_TOP, 116, 126, K.Paving, PAVING)
	slab(m, "Paving", 80, 140, 0.1, PAVE_TOP, 116, 126, K.Paving, PAVING)
	-- Painted pattern: a ring around the tower and a stripe from the lane to the lake.
	local paint: CityParts.Options = { canCollide = false, castShadow = false }
	CityParts.disc(m, "PaintRing", 34, 0.04, TOWER.X, PAVE_TOP + 0.04, TOWER.Z, K.Peach, paint)
	slab(m, "PaintStripe", -2.5, 2.5, PAVE_TOP, PAVE_TOP + 0.03, 116, 140, K.Coral, paint)
	slab(m, "PaintStripe", -2.5, 2.5, PAVE_TOP, PAVE_TOP + 0.03, 174, 198, K.Coral, paint)

	buildTower(m)

	-- Umbrella tables in front of the cafe, pizza place and smoothie bar.
	local tables = CityParts.model(m, "UmbrellaTables")
	for _, s in
		{
			{ -47, 140, K.Coral },
			{ -47, 152, K.Butter },

			{ 47, 162, K.Mint },
			{ 47, 180, K.Orange },
		}
	do
		Kit.umbrellaSet(tables, CFrame.new(s[1], PAVE_TOP, s[2]), s[3], K.White)
	end

	-- Lamps, lanterns facing into the square.
	local lamps = CityParts.model(m, "Lamps")
	for _, s in { { -26, 122 }, { 26, 122 }, { -26, 192 }, { 26, 192 }, { -40, 157 }, { 40, 157 } } do
		local dir = if s[1] < 0 then Kit.EAST else Kit.WEST
		Kit.lamp(lamps, Kit.facing(s[1], PAVE_TOP, s[2], dir), K.Coral)
	end

	-- Welcome board by the middle lane.
	local board = CityParts.model(m, "WelcomeBoard")
	for _, x in { 9, 15 } do
		slab(board, "Post", x - 0.2, x + 0.2, PAVE_TOP, 6.6, 121.8, 122.2, K.DarkWood)
	end
	local panel = slab(board, "Panel", 9.2, 14.8, 2.8, 6.4, 121.85, 122.15, K.Dark, { castShadow = false })
	Kit.board(panel, Enum.NormalId.Front, "SUNNY SQUARE", "Shops, snacks, seats & the lake pier!", K.White)
	Kit.board(panel, Enum.NormalId.Back, "TODAY'S SPECIALS", "Look for the menu board in every shop", K.White)
end

---------------------------------------------------------------------------
-- Little parks beside the shops
---------------------------------------------------------------------------

local function buildParks(root: Instance)
	local m = CityParts.model(root, "Parks")
	for _, side in { -1, 1 } do
		local park = CityParts.model(m, if side < 0 then "WestPark" else "EastPark")
		for i, t in { { 140, 134 }, { 110, 138 }, { 96, 176 }, { 140, 190 } } do
			Kit.tree(park, side * t[1], t[2], if i % 2 == 0 then 1.1 else 0.95)
		end
		Kit.bench(park, Kit.facing(side * 112, 0, 150, Kit.SOUTH), K.Sky)
		Kit.bench(park, Kit.facing(side * 136, 0, 172, Vector3.new(-side, 0, 0)), K.Mint)
		Kit.bench(park, Kit.facing(side * 110, 0, 190, Kit.SOUTH), K.Sky)
		Kit.planter(park, side * 124, 0, 184, K.Wood, K.Lilac)
	end
end

---------------------------------------------------------------------------
-- build / init
---------------------------------------------------------------------------

function Boardwalk.build(): Instance
	local existing = workspace:FindFirstChild(Boardwalk.ROOT_NAME)
	if existing then
		return existing
	end
	local before = CityParts.count
	local root = Instance.new("Model")
	root.Name = Boardwalk.ROOT_NAME

	buildWaysIn(root)
	buildSquare(root)
	Shops.build(root)
	buildParks(root)
	Lake.build(root)
	setHands(Lighting.ClockTime)

	local count = CityParts.count - before
	root:SetAttribute("PartCount", count)
	root.Parent = workspace
	print(string.format("[Boardwalk] Sunny Boardwalk ready: %d parts.", count))
	return root
end

function Boardwalk.init()
	if initialized then
		return
	end
	initialized = true
	local root = workspace:FindFirstChild(Boardwalk.ROOT_NAME)
	if not root then
		return
	end

	local nightLights: { Light } = {}
	local glows: { BasePart } = {}
	local shopLights: { Light } = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Light") then
			if CollectionService:HasTag(d, "NightLight") then
				table.insert(nightLights, d)
			elseif CollectionService:HasTag(d, "ShopLight") then
				table.insert(shopLights, d)
			end
		elseif d:IsA("BasePart") and CollectionService:HasTag(d, "NightGlow") then
			table.insert(glows, d)
		end
	end

	local wasNight: boolean? = nil
	local day = 1
	local function apply()
		local clock = Lighting.ClockTime
		local night = DayNight.isNight(clock)
		if night ~= wasNight then
			if wasNight == true and not night then
				day += 1
				Shops.setDay(day)
			end
			wasNight = night
			for _, light in nightLights do
				light.Enabled = night
			end
			for _, light in shopLights do
				light.Brightness = if night then 1.6 else 0.8
			end
			for _, p in glows do
				p.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
			end
		end
		setHands(clock)
	end
	apply()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(apply)
end

return Boardwalk
