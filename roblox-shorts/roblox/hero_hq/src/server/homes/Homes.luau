--[[
	Homes
	-----
	Maple Lane (Zones id "MapleLane", rect X -370..-170, Z 95..300): a quiet
	street of six houses kids can move into for the session. Everything is
	under one Model, workspace.BrightvilleMapleLane.

	  * The lane     leaves Main Street's south sidewalk at X -200..-190,
	                 runs south to Z 185, then turns west along Z 175..185 to
	                 a cul-de-sac with a maple on a little island at (-324, 180).
	  * Houses       three north of the street (fronts at Z 153) and three
	                 south (fronts at Z 207): cottage, two-storey, modern box.
	                 Each has a living room (couch Seats, TV), kitchen counter,
	                 a bed Seat and an open 7-stud doorway. Doors never lock.
	  * Move in      the mailbox prompt gives you that house for the session
	                 (one per player; moving again frees the old one; freed
	                 when you leave). The name plate shows "<name>'s home".
	  * Paint        the owner's paint can by the door cycles six wall colours.
	  * Street       lamps that glow at night, a little park with swings and
	                 benches, maple trees and a "Maple Lane" sign.

	Two calls from Main.server.luau:
	    Homes.build()  -- static parts; skips if the model already exists
	    Homes.init()   -- prompts, owners, lamps (works with no players)
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local DayNight = require(script.Parent.Parent.city.DayNight)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local HouseKit = require(script.Parent.HouseKit)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local part = CityParts.part

local Homes = {}

Homes.ROOT_NAME = "BrightvilleMapleLane"

local ASPHALT = Color3.fromRGB(70, 72, 82)
local WALK = Color3.fromRGB(214, 212, 206)
local SIGN_GREEN = Color3.fromRGB(40, 128, 82)
local PARK_GRASS = Color3.fromRGB(128, 208, 104)
local STEEL = Color3.fromRGB(96, 100, 112)
local WARM = Color3.fromRGB(255, 214, 150)
local LAMP_TAG = "StreetLamp"

local TRIM = CityParts.trim()

-- Six lots. `x` is the front-door line's centre, `z` the front wall,
-- `south` houses face north (toward lower Z).
local LOTS = {
	{ x = -228, z = 153, south = false, design = "Cottage", paint = 4, roof = Color3.fromRGB(186, 78, 66) },
	{ x = -262, z = 153, south = false, design = "TwoStorey", paint = 3, roof = Color3.fromRGB(76, 98, 140) },
	{ x = -296, z = 153, south = false, design = "Modern", paint = 1, roof = Color3.fromRGB(70, 74, 86) },
	{ x = -236, z = 207, south = true, design = "TwoStorey", paint = 5, roof = Color3.fromRGB(150, 70, 90) },
	{ x = -270, z = 207, south = true, design = "Modern", paint = 6, roof = Color3.fromRGB(60, 66, 80) },
	{ x = -304, z = 207, south = true, design = "Cottage", paint = 2, roof = Color3.fromRGB(70, 120, 92), half = 9 },
}

local ACCENTS = {
	Color3.fromRGB(230, 96, 70),
	Color3.fromRGB(70, 150, 220),
	Color3.fromRGB(240, 170, 40),
	Color3.fromRGB(160, 100, 210),
	Color3.fromRGB(40, 170, 140),
	Color3.fromRGB(230, 110, 160),
}
local COUCHES = {
	Color3.fromRGB(90, 140, 200),
	Color3.fromRGB(200, 90, 90),
	Color3.fromRGB(110, 170, 110),
	Color3.fromRGB(230, 160, 60),
	Color3.fromRGB(140, 110, 190),
	Color3.fromRGB(70, 160, 170),
}
local BLANKETS = {
	Color3.fromRGB(255, 170, 190),
	Color3.fromRGB(150, 200, 255),
	Color3.fromRGB(255, 220, 120),
	Color3.fromRGB(170, 230, 170),
	Color3.fromRGB(210, 180, 250),
	Color3.fromRGB(255, 190, 140),
}

---------------------------------------------------------------------------
-- Build helpers (world space)
---------------------------------------------------------------------------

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

-- A street lamp standing on y = baseY; the lantern hangs toward `dir`.
local function lamp(parent: Instance, x: number, baseY: number, z: number, dir: Vector3)
	local m = CityParts.model(parent, "StreetLamp")
	local h = 10
	slab(m, "LampBase", x - 0.6, x + 0.6, baseY, baseY + 0.6, z - 0.6, z + 0.6, STEEL)
	CityParts.pillar(m, "LampPost", 0.45, h, x, baseY + 0.6, z, STEEL)
	local top = Vector3.new(x, baseY + 0.6 + h, z)
	local tip = top + dir * 2.2
	CityParts.beam(m, "LampArm", top - dir * 0.2, tip + dir * 0.2, 0.3, STEEL, TRIM)
	part(m, "Lantern", Vector3.new(1.3, 0.45, 1.3), CFrame.new(tip - Vector3.new(0, 0.35, 0)), STEEL, TRIM)
	local bulb = part(m, "Bulb", Vector3.new(1, 1, 1), CFrame.new(tip - Vector3.new(0, 1.05, 0)), WARM, {
		shape = Enum.PartType.Ball,
		canCollide = false,
		castShadow = false,
	})
	local light = Instance.new("PointLight")
	light.Name = "LampLight"
	light.Brightness = 1.4
	light.Range = 20
	light.Color = WARM
	light.Shadows = false
	light.Enabled = false
	light.Parent = bulb
	CollectionService:AddTag(m, LAMP_TAG)
end

local function bench(parent: Instance, cf: CFrame)
	local m = CityParts.model(parent, "Bench")
	local wood = C.Wood
	part(m, "BenchSeat", Vector3.new(5, 0.4, 1.6), cf * CFrame.new(0, 1.6, 0), wood, { className = "Seat" })
	part(m, "BenchBack", Vector3.new(5, 1.6, 0.3), cf * CFrame.new(0, 2.6, 0.75), wood)
	for _, x in { -2.1, 2.1 } do
		part(m, "BenchLeg", Vector3.new(0.4, 1.4, 1.4), cf * CFrame.new(x, 0.7, 0), STEEL)
	end
end

local function swings(parent: Instance, cx: number, cz: number)
	local m = CityParts.model(parent, "Swings")
	local barY = 9
	for _, x in { cx - 5.5, cx + 5.5 } do
		slab(m, "SwingPost", x - 0.3, x + 0.3, 0, barY + 0.6, cz - 0.3, cz + 0.3, C.Red)
	end
	slab(m, "SwingBar", cx - 5.8, cx + 5.8, barY, barY + 0.6, cz - 0.3, cz + 0.3, C.Royal)
	for _, sx in { cx - 2.6, cx + 2.6 } do
		slab(m, "SwingSeat", sx - 1.1, sx + 1.1, 2.2, 2.5, cz - 0.55, cz + 0.55, C.Gold, { className = "Seat" })
		for _, rx in { sx - 0.9, sx + 0.9 } do
			slab(m, "SwingRope", rx - 0.08, rx + 0.08, 2.5, barY, cz - 0.08, cz + 0.08, STEEL, TRIM)
		end
	end
end

local function flowerBed(parent: Instance, x0: number, x1: number, z0: number, z1: number)
	local m = CityParts.model(parent, "FlowerBed")
	slab(m, "Soil", x0, x1, 0, 0.6, z0, z1, Color3.fromRGB(120, 84, 60))
	local colors = { Color3.fromRGB(255, 120, 160), Color3.fromRGB(255, 210, 80), Color3.fromRGB(180, 130, 240) }
	local n = 0
	for x = x0 + 1.2, x1 - 1, 2 do
		n += 1
		local pos = Vector3.new(x, 1.1, (z0 + z1) / 2 + (if n % 2 == 0 then 1.2 else -1.2))
		part(m, "Flower", Vector3.new(1.2, 1.2, 1.2), CFrame.new(pos), colors[n % #colors + 1], {
			shape = Enum.PartType.Ball,
			canCollide = false,
			castShadow = false,
		})
	end
end

local function streetSign(parent: Instance, x: number, z: number)
	local m = CityParts.model(parent, "StreetSign")
	CityParts.pillar(m, "SignPost", 0.5, 8, x, 0, z, STEEL)
	local board = slab(m, "SignBoard", x - 4, x + 4, 8, 9.8, z - 0.15, z + 0.15, SIGN_GREEN)
	CityParts.sign(board, Enum.NormalId.Front, "Maple Lane", C.White)
	CityParts.sign(board, Enum.NormalId.Back, "Maple Lane", C.White)
end

---------------------------------------------------------------------------
-- Build
---------------------------------------------------------------------------

local function buildStreet(root: Model)
	local street = CityParts.model(root, "Street")
	-- Road surfaces (top 0.25) and sidewalks (top 0.4, like Main Street's).
	slab(street, "LaneAsphalt", -200, -190, 0, 0.25, 90, 185, ASPHALT, { castShadow = false })
	slab(street, "LaneAsphalt", -312, -200, 0, 0.25, 175, 185, ASPHALT, { castShadow = false })
	CityParts.disc(street, "CulDeSac", 28, 0.25, -324, 0.25, 180, ASPHALT, { castShadow = false })
	CityParts.disc(street, "IslandGrass", 9, 0.35, -324, 0.35, 180, Color3.fromRGB(110, 190, 90), {
		castShadow = false,
	})
	HouseKit.mapleTree(street, -324, 0.35, 180, 1)
	slab(street, "Sidewalk", -204, -200, 0, 0.4, 90, 171, WALK, { castShadow = false })
	slab(street, "Sidewalk", -190, -186, 0, 0.4, 90, 185, WALK, { castShadow = false })
	slab(street, "Sidewalk", -309, -200, 0, 0.4, 171, 175, WALK, { castShadow = false })
	slab(street, "Sidewalk", -309, -186, 0, 0.4, 185, 189, WALK, { castShadow = false })
	-- Dashed centre line on the lane (flat paint, no collisions).
	for z = 100, 165, 13 do
		slab(street, "LaneLineDash", -195.2, -194.8, 0.25, 0.27, z, z + 6, C.White, TRIM)
	end

	streetSign(street, -207.5, 97)

	local lamps = CityParts.model(street, "Lamps")
	lamp(lamps, -187.4, 0.4, 118, Vector3.new(-1, 0, 0))
	lamp(lamps, -187.4, 0.4, 152, Vector3.new(-1, 0, 0))
	lamp(lamps, -202.6, 0.4, 135, Vector3.new(1, 0, 0))
	lamp(lamps, -246, 0.4, 171.9, Vector3.new(0, 0, 1))
	lamp(lamps, -283, 0.4, 171.9, Vector3.new(0, 0, 1))
	lamp(lamps, -217, 0.4, 188.1, Vector3.new(0, 0, -1))
	lamp(lamps, -255, 0.4, 188.1, Vector3.new(0, 0, -1))
	lamp(lamps, -292, 0.4, 188.1, Vector3.new(0, 0, -1))

	-- Maple trees along the lane and behind the houses.
	local trees = CityParts.model(street, "Trees")
	local spots = {
		{ -178, 128 },
		{ -178, 160 },
		{ -208, 120 },
		{ -208, 152 },
		{ -246, 112 },
		{ -281, 110 },
		{ -318, 118 },
		{ -252, 262 },
		{ -287, 266 },
		{ -320, 258 },
	}
	for i, s in spots do
		HouseKit.mapleTree(trees, s[1], 0, s[2], i)
	end
end

local function buildPark(root: Model)
	local park = CityParts.model(root, "Park")
	slab(park, "ParkLawn", -216, -178, 0, 0.08, 192, 238, PARK_GRASS, TRIM)
	slab(park, "ParkPath", -199, -195, 0, 0.25, 189, 206, Color3.fromRGB(214, 200, 176), { castShadow = false })
	swings(park, -205, 218)
	bench(park, CFrame.new(-205, 0, 231))
	bench(park, CFrame.new(-185, 0, 214) * CFrame.Angles(0, math.pi / 2, 0))
	flowerBed(park, -192, -181, 228, 234)
	HouseKit.mapleTree(park, -213, 0, 234, 3)
	HouseKit.mapleTree(park, -182, 0, 197, 2)
end

local function buildHouses(root: Model)
	local folder = CityParts.model(root, "Houses")
	for i, lot in LOTS do
		local base = CFrame.new(lot.x, 0, lot.z)
		if lot.south then
			base *= CFrame.Angles(0, math.pi, 0)
		end
		HouseKit.build(folder, base, {
			id = i,
			design = lot.design :: HouseKit.Design,
			paint = lot.paint,
			roof = lot.roof,
			accent = ACCENTS[i],
			couch = COUCHES[i],
			blanket = BLANKETS[i],
			lawnHalf = lot.half,
			tvScene = i,
		})
	end
end

function Homes.build(): Model?
	if workspace:FindFirstChild(Homes.ROOT_NAME) then
		return nil
	end
	local start = CityParts.count
	local root = Instance.new("Model")
	root.Name = Homes.ROOT_NAME
	buildStreet(root)
	buildPark(root)
	buildHouses(root)
	root:SetAttribute("PartCount", CityParts.count - start)
	root.Parent = workspace
	return root
end

---------------------------------------------------------------------------
-- Runtime: moving in, painting, lamps
---------------------------------------------------------------------------

type House = {
	model: Model,
	walls: { BasePart },
	labels: { TextLabel },
	movePrompt: ProximityPrompt?,
	paintPrompt: ProximityPrompt?,
	lid: BasePart?,
	defaultPaint: number,
	owner: Player?,
}

local houses: { House } = {}
local owned: { [Player]: House } = {}
local initialized = false

local function applyPaint(house: House, index: number)
	local color = HouseKit.PALETTE[index]
	if not color then
		return
	end
	for _, w in house.walls do
		w.Color = color
	end
	if house.lid then
		house.lid.Color = color
	end
	house.model:SetAttribute("PaintIndex", index)
end

local function setOwner(house: House, player: Player?)
	house.owner = player
	house.model:SetAttribute("OwnerUserId", if player then player.UserId else 0)
	local text = if player then player.DisplayName .. "'s home" else HouseKit.FOR_RENT
	for _, label in house.labels do
		label.Text = text
	end
	if house.movePrompt then
		house.movePrompt.Enabled = player == nil
	end
	if not player then
		applyPaint(house, house.defaultPaint)
	end
end

local function release(player: Player)
	local house = owned[player]
	owned[player] = nil
	if house and house.owner == player then
		setOwner(house, nil)
	end
end

local function collectHouse(model: Model): House
	local house: House = {
		model = model,
		walls = {},
		labels = {},
		movePrompt = nil,
		paintPrompt = nil,
		lid = nil,
		defaultPaint = tonumber(model:GetAttribute("DefaultPaint")) or 1,
		owner = nil,
	}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if d:GetAttribute("Paintable") == true then
				table.insert(house.walls, d)
			elseif d.Name == "PaintLid" then
				house.lid = d
			end
		elseif d:IsA("ProximityPrompt") then
			if d.Name == "MoveInPrompt" then
				house.movePrompt = d
			elseif d.Name == "PaintPrompt" then
				house.paintPrompt = d
			end
		elseif d:IsA("TextLabel") and d.Parent and d.Parent.Parent and d.Parent.Parent.Name == "NamePlate" then
			table.insert(house.labels, d)
		end
	end
	return house
end

local function wireLamps(root: Instance)
	local lamps: { { bulb: BasePart, light: Light } } = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Light") and d.Name == "LampLight" and d.Parent and d.Parent:IsA("BasePart") then
			table.insert(lamps, { bulb = d.Parent :: BasePart, light = d })
		end
	end
	local function apply()
		local night = DayNight.isNight(Lighting.ClockTime)
		for _, l in lamps do
			l.light.Enabled = night
			l.bulb.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
		end
	end
	apply()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(apply)
end

function Homes.init()
	if initialized then
		return
	end
	initialized = true
	local root = workspace:FindFirstChild(Homes.ROOT_NAME) or Homes.build()
	if not root then
		return
	end

	wireLamps(root)

	local moveLimiter = RateLimiter.new(4, 30, 1.5)
	local paintLimiter = RateLimiter.new(20, 20, 0.35)

	local folder = root:FindFirstChild("Houses")
	if folder then
		for _, m in folder:GetChildren() do
			if m:IsA("Model") and m:GetAttribute("HouseId") ~= nil then
				local house = collectHouse(m)
				table.insert(houses, house)
				setOwner(house, nil)

				if house.movePrompt then
					house.movePrompt.Triggered:Connect(function(player: Player)
						if not moveLimiter:check(player.UserId) then
							return
						end
						if house.owner ~= nil or not player.Parent then
							return
						end
						release(player)
						owned[player] = house
						setOwner(house, player)
					end)
				end

				if house.paintPrompt then
					house.paintPrompt.Triggered:Connect(function(player: Player)
						if house.owner ~= player then
							return
						end
						if not paintLimiter:check(player.UserId) then
							return
						end
						local current = tonumber(house.model:GetAttribute("PaintIndex")) or house.defaultPaint
						applyPaint(house, current % #HouseKit.PALETTE + 1)
					end)
				end
			end
		end
	end

	Players.PlayerRemoving:Connect(function(player: Player)
		release(player)
		moveLimiter:clear(player.UserId)
		paintLimiter:clear(player.UserId)
	end)
end

return Homes
