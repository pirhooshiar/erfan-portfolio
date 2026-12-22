--[[
	Islands
	-------
	Splash Islands (zone "SplashIslands", X -370..-200, Z -380..-185).

	  * a shallow lagoon you can wade in (sand floor, see-through water)
	  * six small islands with palms, linked by rope bridges
	  * a ship with a ramp, a steering-wheel seat and a crow's nest (truss)
	  * a treasure chest on the far island: ProximityPrompt "Open" gives
	    +10 Glow once per 10 minutes per player (server checks distance)
	  * hammocks, a beach umbrella with towels, a lighthouse lantern that
	    glows at night (DayNight.isNight)

	Everything lives under workspace.BrightvilleIslands; build() skips if it
	already exists. All parts are built here, no assets.
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local CityParts = require(script.Parent.Parent.city.CityParts)
local DayNight = require(script.Parent.Parent.city.DayNight)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local Layout = require(ReplicatedStorage.Shared.Layout)

local P = CityParts
local C = Layout.Colors

local Islands = {}

Islands.ROOT_NAME = "BrightvilleIslands"
Islands.TREASURE_GLOW = 10
Islands.TREASURE_COOLDOWN = 600
Islands.TREASURE_RANGE = 12

local SAND = Color3.fromRGB(240, 222, 165)
local WET_SAND = Color3.fromRGB(222, 198, 140)
local LAGOON = Color3.fromRGB(110, 225, 215)
local GRASS = Color3.fromRGB(120, 200, 100)
local HULL = Color3.fromRGB(150, 100, 60)
local SAIL = Color3.fromRGB(250, 246, 236)
local ROPE = Color3.fromRGB(196, 164, 112)
local FABRIC = Color3.fromRGB(255, 120, 150)
local TEAL = Color3.fromRGB(40, 200, 200)

local FLOOR_TOP = 0.3
local WATER_TOP = 1.4
local ISLAND_TOP = 2.6

type Island = { x: number, z: number, r: number }

local ISLANDS: { Island } = {
	{ x = -242, z = -242, r = 9 },
	{ x = -268, z = -252, r = 8 },
	{ x = -288, z = -232, r = 7 },
	{ x = -286, z = -274, r = 8 },
	{ x = -310, z = -298, r = 9 },
	{ x = -318, z = -330, r = 8 },
}

local lamps: { { bulb: BasePart, light: PointLight } } = {}

---------------------------------------------------------------------------
-- pieces
---------------------------------------------------------------------------

-- A cylinder whose axis runs from `a` to `b`.
local function rod(
	parent: Instance,
	name: string,
	a: Vector3,
	b: Vector3,
	d: number,
	color: Color3,
	opts: CityParts.Options?
)
	local o: CityParts.Options = table.clone(opts or {})
	o.shape = Enum.PartType.Cylinder
	return P.part(
		parent,
		name,
		Vector3.new((b - a).Magnitude, d, d),
		CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.rad(90), 0),
		color,
		o
	)
end

local function palm(parent: Instance, x: number, baseY: number, z: number, leanDeg: number)
	local m = P.model(parent, "Palm")
	local dir = CFrame.Angles(0, math.rad(leanDeg), 0)
	local pts = { Vector3.new(0, 0, 0), Vector3.new(0, 3.5, -0.5), Vector3.new(0, 7, -1.3), Vector3.new(0, 10, -2.4) }
	local base = Vector3.new(x, baseY, z)
	local prev = base
	for i = 2, #pts do
		local p = base + dir:VectorToWorldSpace(pts[i])
		rod(m, "Trunk", prev, p, 1.2 - i * 0.1, C.Trunk)
		prev = p
	end
	for i = 1, 5 do
		local leaf = CFrame.new(prev) * CFrame.Angles(0, math.rad(i * 72), 0) * CFrame.Angles(math.rad(-22), 0, 0)
		P.part(m, "Leaf", Vector3.new(1.8, 0.25, 6), leaf * CFrame.new(0, 0, -3), C.Leaf, P.trim())
	end
	P.part(
		m,
		"Coconut",
		Vector3.new(0.9, 0.9, 0.9),
		CFrame.new(prev + Vector3.new(0, -0.7, 0)),
		C.Trunk,
		{ shape = Enum.PartType.Ball, canCollide = false, castShadow = false }
	)
	return m
end

-- A rope bridge between two top-surface points.
local function bridge(parent: Instance, a: Vector3, b: Vector3)
	local m = P.model(parent, "RopeBridge")
	local flat = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
	local side = Vector3.new(-flat.Z, 0, flat.X).Unit
	local len = (b - a).Magnitude
	local n = math.max(2, math.ceil(len / 2.2))
	local step = len / n
	for i = 0, n - 1 do
		local t = (i + 0.5) / n
		local top = a:Lerp(b, t)
		local cf = CFrame.lookAt(top, top + (b - a)) * CFrame.new(0, -0.2, 0)
		P.part(m, "Plank", Vector3.new(5, 0.4, step - 0.25), cf, C.Wood)
	end
	for _, s in { 1, -1 } do
		local pa = a + side * 2.9 * s
		local pb = b + side * 2.9 * s
		P.pillar(m, "Post", 0.5, 3.4, pa.X, pa.Y, pa.Z, C.Trunk)
		P.pillar(m, "Post", 0.5, 3.4, pb.X, pb.Y, pb.Z, C.Trunk)
		P.beam(m, "Rope", pa + Vector3.new(0, 3, 0), pb + Vector3.new(0, 3, 0), 0.25, ROPE, P.trim())
	end
end

local function edge(from: Island, to: Island): Vector3
	local d = Vector3.new(to.x - from.x, 0, to.z - from.z).Unit
	local p = Vector3.new(from.x, ISLAND_TOP, from.z) + d * (from.r - 1.2)
	return p
end

local function hammock(parent: Instance, a: Vector3, b: Vector3, baseY: number)
	local m = P.model(parent, "Hammock")
	local mid = (a + b) / 2
	local span = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
	local seatLen = span.Magnitude - 4
	local cf = CFrame.lookAt(Vector3.new(mid.X, baseY + 2, mid.Z), Vector3.new(b.X, baseY + 2, b.Z))
		* CFrame.Angles(0, math.rad(90), 0)
	P.part(m, "HammockSeat", Vector3.new(seatLen, 0.4, 2.4), cf, FABRIC, { className = "Seat" })
	local ends = { cf * Vector3.new(-seatLen / 2, 0, 0), cf * Vector3.new(seatLen / 2, 0, 0) }
	P.beam(m, "Rope", ends[1], Vector3.new(a.X, baseY + 3, a.Z), 0.2, ROPE, P.trim())
	P.beam(m, "Rope", ends[2], Vector3.new(b.X, baseY + 3, b.Z), 0.2, ROPE, P.trim())
end

---------------------------------------------------------------------------
-- sections
---------------------------------------------------------------------------

local function buildLagoon(root: Model)
	local m = P.model(root, "Lagoon")
	-- Dry beach (also the landing area around the travel spot).
	P.part(m, "Beach", Vector3.new(150, 0.2, 187), CFrame.new(-280, 0.1, -281.5), SAND)
	P.part(m, "LagoonFloor", Vector3.new(120, 0.1, 140), CFrame.new(-285, 0.25, -295), WET_SAND)
	P.part(
		m,
		"Water",
		Vector3.new(120, WATER_TOP - FLOOR_TOP, 140),
		CFrame.new(-285, (FLOOR_TOP + WATER_TOP) / 2, -295),
		LAGOON,
		{ material = Enum.Material.Glass, transparency = 0.4, canCollide = false, castShadow = false }
	)
	-- Boardwalk from Hero Park's west side to the landing area.
	P.part(m, "Boardwalk", Vector3.new(16, 0.25, 4), CFrame.new(-199, 0.125, -200), C.Wood)
	local board = P.standing(m, "SignBoard", Vector3.new(7, 2.4, 0.4), -222, 2.6, -190, TEAL)
	P.sign(board, Enum.NormalId.Back, "Splash Islands", C.White)
	P.pillar(m, "SignPost", 0.5, 2.6, -225, 0.2, -190, C.Trunk)
	P.pillar(m, "SignPost", 0.5, 2.6, -219, 0.2, -190, C.Trunk)
	for _, p in { { -330, -212, 20 }, { -268, -200, -40 }, { -350, -262, 120 }, { -228, -330, -90 } } do
		palm(m, p[1], 0.2, p[2], p[3])
	end
	-- Beach umbrella and towels.
	local u = P.model(m, "BeachUmbrella")
	P.pillar(u, "Pole", 0.4, 6.2, -300, 0.2, -212, C.White)
	P.disc(u, "Canopy", 8, 0.4, -300, 6.4, -212, C.Red, { canCollide = false, castShadow = true })
	P.disc(u, "CanopyTop", 4, 0.4, -300, 6.8, -212, C.White, P.trim())
	P.part(u, "Towel", Vector3.new(3, 0.3, 5.5), CFrame.new(-302.5, 0.35, -212), TEAL, { className = "Seat" })
	P.part(u, "Towel", Vector3.new(3, 0.3, 5.5), CFrame.new(-297.5, 0.35, -212), C.Gold, { className = "Seat" })
end

local function buildIslands(root: Model)
	local m = P.model(root, "Islands")
	for i, isl in ISLANDS do
		local im = P.model(m, "Island" .. i)
		P.disc(im, "Shore", isl.r * 2 + 3, WATER_TOP + 0.1 - FLOOR_TOP, isl.x, WATER_TOP + 0.1, isl.z, SAND)
		P.disc(im, "Sand", isl.r * 2, ISLAND_TOP - FLOOR_TOP, isl.x, ISLAND_TOP, isl.z, SAND)
		P.disc(im, "Grass", isl.r * 2 - 5, 0.1, isl.x, ISLAND_TOP + 0.1, isl.z, GRASS)
	end
	local I = ISLANDS
	local b = P.model(m, "Bridges")
	bridge(b, Vector3.new(-242, 0.2, -222), Vector3.new(-242, ISLAND_TOP, -242 + I[1].r - 1.2))
	for _, pair in { { 1, 2 }, { 2, 3 }, { 2, 4 }, { 4, 5 }, { 5, 6 } } do
		local a, c = I[pair[1]], I[pair[2]]
		bridge(b, edge(a, c), edge(c, a))
	end
	-- Palms and hammocks.
	palm(m, -237, ISLAND_TOP, -247, -135)
	palm(m, -264, ISLAND_TOP, -258, -150)
	palm(m, -304, ISLAND_TOP, -302, -130)
	palm(m, -323, ISLAND_TOP, -327, 100)
	local h1a, h1b = Vector3.new(-292, 0, -235), Vector3.new(-285, 0, -228)
	palm(m, h1a.X, ISLAND_TOP, h1a.Z, 135)
	palm(m, h1b.X, ISLAND_TOP, h1b.Z, -45)
	hammock(m, h1a, h1b, ISLAND_TOP)
	local h2a, h2b = Vector3.new(-290.5, 0, -269.5), Vector3.new(-281.5, 0, -278.5)
	palm(m, h2a.X, ISLAND_TOP, h2a.Z, 45)
	palm(m, h2b.X, ISLAND_TOP, h2b.Z, -135)
	hammock(m, h2a, h2b, ISLAND_TOP)

	-- Lighthouse lantern post on island 5.
	local lh = P.model(m, "Lighthouse")
	local lx, lz = -315, -293
	P.pillar(lh, "Base", 3, 4, lx, ISLAND_TOP, lz, C.Red)
	P.pillar(lh, "Middle", 2.6, 4, lx, ISLAND_TOP + 4, lz, C.White)
	P.pillar(lh, "Top", 2.2, 3, lx, ISLAND_TOP + 8, lz, C.Red)
	local bulb = P.standing(lh, "Lantern", Vector3.new(1.8, 1.8, 1.8), lx, ISLAND_TOP + 11, lz, C.Gold, P.trim())
	P.disc(lh, "Cap", 2.8, 0.5, lx, ISLAND_TOP + 13.3, lz, C.Red, P.trim())
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 220, 140)
	light.Range = 28
	light.Brightness = 2
	light.Enabled = false
	light.Parent = bulb
	table.insert(lamps, { bulb = bulb, light = light })
end

local function buildShip(root: Model)
	local m = P.model(root, "Ship")
	local x, deck = -262, 4.7
	P.part(m, "Hull", Vector3.new(10, 4, 26), CFrame.new(x, FLOOR_TOP + 2, -324), HULL)
	P.part(m, "Bow", Vector3.new(10, 4, 6), CFrame.new(x, FLOOR_TOP + 2, -340), HULL, { className = "WedgePart" })
	P.part(m, "Deck", Vector3.new(10.4, 0.4, 29), CFrame.new(x, deck - 0.2, -325.5), C.Wood)
	for _, s in { -1, 1 } do
		P.part(m, "Stripe", Vector3.new(0.1, 0.6, 26), CFrame.new(x + s * 5.05, 3, -324), C.Gold, P.trim())
		for k = 0, 2 do
			P.part(
				m,
				"Porthole",
				Vector3.new(0.1, 1, 1),
				CFrame.new(x + s * 5.05, 1.8, -332 + k * 8),
				TEAL,
				P.trim(Enum.Material.Neon)
			)
		end
	end
	-- Rails (gap on the east side for the ramp).
	P.part(m, "RailW", Vector3.new(0.6, 1.6, 29), CFrame.new(x - 4.9, deck + 0.8, -325.5), HULL)
	P.part(m, "RailE", Vector3.new(0.6, 1.6, 14), CFrame.new(x + 4.9, deck + 0.8, -333), HULL)
	P.part(m, "RailE", Vector3.new(0.6, 1.6, 9), CFrame.new(x + 4.9, deck + 0.8, -315.5), HULL)
	P.part(m, "RailBow", Vector3.new(9.2, 1.6, 0.6), CFrame.new(x, deck + 0.8, -339.7), HULL)
	P.part(m, "RailStern", Vector3.new(9.2, 1.6, 0.6), CFrame.new(x, deck + 0.8, -311.3), HULL)
	-- Ramp from the lagoon floor up to the gap.
	local ra, rb = Vector3.new(x + 17, FLOOR_TOP, -322), Vector3.new(x + 5.2, deck, -322)
	P.part(
		m,
		"Ramp",
		Vector3.new(4, 0.4, (rb - ra).Magnitude),
		CFrame.lookAt((ra + rb) / 2, rb) * CFrame.new(0, -0.2, 0),
		C.Wood
	)
	-- Mast, sail with a star emblem, crow's nest and ladder.
	local mz = -327
	P.pillar(m, "Mast", 1.6, 20, x, deck, mz, C.Trunk)
	P.part(m, "Sail", Vector3.new(8, 9, 0.3), CFrame.new(x, 12.5, mz + 1), SAIL, { canCollide = false })
	P.beam(m, "Yard", Vector3.new(x - 4.5, 17.2, mz + 1), Vector3.new(x + 4.5, 17.2, mz + 1), 0.5, C.Trunk, P.trim())
	for _, a in { 0, 45 } do
		P.part(
			m,
			"Star",
			Vector3.new(3, 3, 0.1),
			CFrame.new(x, 12.5, mz + 1.2) * CFrame.Angles(0, 0, math.rad(a)),
			C.Gold,
			P.trim()
		)
	end
	local nestTop = 19
	P.disc(m, "CrowsNest", 6, 0.4, x, nestTop, mz, C.Wood)
	P.part(m, "NestRail", Vector3.new(0.3, 1.4, 5), CFrame.new(x - 2.85, nestTop + 0.7, mz), HULL)
	P.part(m, "NestRail", Vector3.new(0.3, 1.4, 5), CFrame.new(x + 2.85, nestTop + 0.7, mz), HULL)
	P.part(m, "NestRail", Vector3.new(5, 1.4, 0.3), CFrame.new(x, nestTop + 0.7, mz + 2.85), HULL)
	P.part(m, "Ladder", Vector3.new(2, nestTop + 1 - deck, 2), CFrame.new(x, (nestTop + 1 + deck) / 2, mz - 4), HULL, {
		className = "TrussPart",
	})
	-- Steering wheel and its seat at the stern.
	P.pillar(m, "WheelPost", 0.6, 2.4, x, deck, -314.6, C.Trunk)
	local wheel = CFrame.new(x, deck + 2.6, -314.9)
	P.part(
		m,
		"Wheel",
		Vector3.new(0.3, 2.6, 2.6),
		wheel * CFrame.Angles(0, math.rad(90), 0),
		C.Wood,
		{ shape = Enum.PartType.Cylinder, canCollide = false }
	)
	for _, a in { 0, 90 } do
		P.part(
			m,
			"Spoke",
			Vector3.new(3.4, 0.25, 0.25),
			wheel * CFrame.new(0, 0, 0.2) * CFrame.Angles(0, 0, math.rad(a)),
			C.Gold,
			P.trim()
		)
	end
	P.part(m, "WheelSeat", Vector3.new(2, 1, 2), CFrame.new(x, deck + 0.5, -312.6), C.Red, { className = "Seat" })
end

local function buildChest(root: Model)
	local m = P.model(root, "TreasureChest")
	local cx, cz = -319, -333.5
	local base = P.standing(m, "ChestBase", Vector3.new(4, 2.2, 2.6), cx, ISLAND_TOP, cz, HULL)
	P.part(m, "Band", Vector3.new(4.1, 0.3, 2.7), CFrame.new(cx, ISLAND_TOP + 1.1, cz), C.Gold, P.trim())
	P.part(m, "Lock", Vector3.new(0.7, 0.7, 0.2), CFrame.new(cx, ISLAND_TOP + 1.9, cz + 1.4), C.Gold, P.trim())

	P.part(m, "Lid", Vector3.new(4, 0.8, 2.6), CFrame.new(cx, ISLAND_TOP + 2.6, cz), HULL, { canCollide = false })
	local sparkle = Instance.new("Sparkles")
	sparkle.Name = "Sparkle"
	sparkle.SparkleColor = Color3.fromRGB(255, 230, 120)
	sparkle.Enabled = false
	sparkle.Parent = base
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Open"
	prompt.ObjectText = "Treasure Chest"
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = base
end

---------------------------------------------------------------------------
-- build / init
---------------------------------------------------------------------------

function Islands.build()
	if workspace:FindFirstChild(Islands.ROOT_NAME) then
		return
	end
	local start = P.count
	local root = Instance.new("Model")
	root.Name = Islands.ROOT_NAME
	buildLagoon(root)
	buildIslands(root)
	buildShip(root)
	buildChest(root)
	root.Parent = workspace
	print(("[Islands] built Splash Islands (%d parts)"):format(P.count - start))
end

local function applyNight()
	local night = DayNight.isNight(Lighting.ClockTime)
	for _, l in lamps do
		l.light.Enabled = night
		l.bulb.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

local initDone = false

function Islands.init()
	if initDone then
		return
	end
	initDone = true
	local root = workspace:FindFirstChild(Islands.ROOT_NAME)
	if not root then
		return
	end
	applyNight()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(applyNight)

	local chest = root:FindFirstChild("TreasureChest")
	local base = chest and chest:FindFirstChild("ChestBase") :: BasePart?
	local lid = chest and chest:FindFirstChild("Lid") :: BasePart?
	local prompt = base and base:FindFirstChildOfClass("ProximityPrompt")
	if not (base and lid and prompt) then
		return
	end
	local closed = lid.CFrame
	local hinge = closed * CFrame.new(0, -0.4, -1.3)
	local opened = hinge * CFrame.Angles(math.rad(-70), 0, 0) * hinge:ToObjectSpace(closed)
	local sparkle = base:FindFirstChild("Sparkle") :: Sparkles?
	local limiter = RateLimiter.new(4, 10, 1)
	local lastClaim: { [number]: number } = {}
	local busy = false

	local function animate()
		if busy then
			return
		end
		busy = true
		TweenService:Create(lid, TweenInfo.new(0.4), { CFrame = opened }):Play()
		if sparkle then
			sparkle.Enabled = true
		end
		task.delay(2.5, function()
			if sparkle then
				sparkle.Enabled = false
			end
			TweenService:Create(lid, TweenInfo.new(0.4), { CFrame = closed }):Play()
			task.wait(0.5)
			busy = false
		end)
	end

	prompt.Triggered:Connect(function(player: Player)
		local ok, err = pcall(function()
			if not limiter:check(player.UserId) then
				return
			end
			local character = player.Character
			local hrp = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not hrp or (hrp.Position - base.Position).Magnitude > Islands.TREASURE_RANGE then
				return
			end
			animate()
			local now = os.time()
			local last = lastClaim[player.UserId]
			if last and now - last < Islands.TREASURE_COOLDOWN then
				return
			end
			lastClaim[player.UserId] = now
			local okGrant, grantErr = pcall(function()
				local GlowService = require(script.Parent.Parent.games.GlowService) :: any
				GlowService.grant(player, Islands.TREASURE_GLOW, "Island treasure")
			end)
			if not okGrant then
				warn("[Islands] treasure grant failed: " .. tostring(grantErr))
			end
		end)
		if not ok then
			warn("[Islands] chest error: " .. tostring(err))
		end
	end)
end

return Islands
