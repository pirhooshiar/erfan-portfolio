--[[
	WorldBuilder
	------------
	Generates Brightville from code: the town plaza (with a stadium edge, a
	giant screen and a Ferris wheel) and the school gym (bleachers, scoreboard,
	climbing rope). Bright, clean and blocky. No real brands or logos.

	WorldBuilder.build() skips the work if workspace.Brightville already exists,
	so you can "bake" the map in Studio Edit mode from the command bar:

	    require(game.ServerScriptService.HeroHQ.WorldBuilder).build()

	then move things around by hand and save; the game keeps your edits.

	Parts that need client-side motion are tagged by name/attributes:
	  * Brightville.Plaza.FerrisWheel  (Wheel model + Carts folder, attributes Center/Radius)
	  * Brightville.Plaza.GiantScreen  (SurfaceGui with a "Ticker" TextLabel)
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local FLOOR = Layout.FLOOR_Y
local WorldBuilder = {}

local WORLD_NAME = "Brightville"

---------------------------------------------------------------------------
-- Small building helpers
---------------------------------------------------------------------------

type BlockOptions = {
	material: Enum.Material?,
	shape: Enum.PartType?,
	className: string?,
	transparency: number?,
	castShadow: boolean?,
	canCollide: boolean?,
}

local function block(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	options: BlockOptions?
): BasePart
	local opts = options or {}
	local part = Instance.new(opts.className or "Part") :: BasePart
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = opts.material or Enum.Material.SmoothPlastic
	part.Anchored = true
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	if opts.shape and part:IsA("Part") then
		(part :: Part).Shape = opts.shape
	end
	if opts.transparency then
		part.Transparency = opts.transparency
	end
	if opts.castShadow ~= nil then
		part.CastShadow = opts.castShadow
	end
	if opts.canCollide ~= nil then
		part.CanCollide = opts.canCollide
	end
	part.Parent = parent
	return part
end

-- A block whose bottom sits on y = baseY at (x, z).
local function standing(parent, name, size: Vector3, x: number, baseY: number, z: number, color, options: BlockOptions?)
	return block(parent, name, size, CFrame.new(x, baseY + size.Y / 2, z), color, options)
end

-- A vertical cylinder (Roblox cylinders run along X, so we tip them up).
local function pillar(
	parent,
	name,
	diameter: number,
	height: number,
	x: number,
	baseY: number,
	z: number,
	color,
	material: Enum.Material?
)
	return block(
		parent,
		name,
		Vector3.new(height, diameter, diameter),
		CFrame.new(x, baseY + height / 2, z) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		{ shape = Enum.PartType.Cylinder, material = material }
	)
end

-- A beam of square cross-section between two points.
local function beam(parent, name, from: Vector3, to: Vector3, thickness: number, color: Color3, options: BlockOptions?)
	local length = (to - from).Magnitude
	local cf = CFrame.lookAt((from + to) / 2, to)
	return block(parent, name, Vector3.new(thickness, thickness, length), cf, color, options)
end

local function folder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

local function model(parent: Instance, name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

-- Puts big, bold text on one face of a part.
local function sign(
	part: BasePart,
	face: Enum.NormalId,
	text: string,
	textColor: Color3,
	background: Color3?
): TextLabel
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 30
	gui.LightInfluence = 0
	gui.Parent = part
	local label = Instance.new("TextLabel")
	label.Name = "Label"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = if background then 0 else 1
	label.BackgroundColor3 = background or Color3.new(0, 0, 0)
	label.BorderSizePixel = 0
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = textColor
	label.Text = text
	label.Parent = gui
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0.04, 0)
	padding.PaddingRight = UDim.new(0.04, 0)
	padding.PaddingTop = UDim.new(0.08, 0)
	padding.PaddingBottom = UDim.new(0.08, 0)
	padding.Parent = label
	return label
end

local function tree(parent: Instance, x: number, z: number, size: number)
	local m = model(parent, "Tree")
	pillar(m, "Trunk", 1.4 * size, 6 * size, x, 0, z, C.Trunk)
	block(
		m,
		"Leaves",
		Vector3.new(7, 7, 7) * size,
		CFrame.new(x, 8 * size, z),
		C.Leaf,
		{ shape = Enum.PartType.Ball, material = Enum.Material.SmoothPlastic }
	)
	block(
		m,
		"LeavesTop",
		Vector3.new(4.5, 4.5, 4.5) * size,
		CFrame.new(x + 1 * size, 11 * size, z - 0.5 * size),
		Color3.fromRGB(90, 190, 96),
		{ shape = Enum.PartType.Ball }
	)
end

local function lamp(parent: Instance, x: number, z: number)
	local m = model(parent, "Lamp")
	pillar(m, "Post", 0.6, 10, x, FLOOR, z, C.Dark)
	local bulb =
		block(m, "Bulb", Vector3.new(1.6, 1.6, 1.6), CFrame.new(x, FLOOR + 10.6, z), Color3.fromRGB(255, 244, 200), {
			shape = Enum.PartType.Ball,
			material = Enum.Material.Neon,
		})
	local light = Instance.new("PointLight")
	light.Brightness = 1
	light.Range = 16
	light.Color = Color3.fromRGB(255, 236, 190)
	light.Parent = bulb
end

local function bench(parent: Instance, cf: CFrame)
	local m = model(parent, "Bench")
	block(m, "Seat", Vector3.new(6, 0.4, 1.8), cf * CFrame.new(0, 1.6, 0), C.Wood)
	block(m, "Back", Vector3.new(6, 1.6, 0.3), cf * CFrame.new(0, 2.6, 0.8), C.Wood)
	for _, x in { -2.5, 2.5 } do
		block(m, "Leg", Vector3.new(0.4, 1.4, 1.6), cf * CFrame.new(x, 0.7, 0), C.Dark)
	end
end

-- A simple seated "fan": a colourful body and a round peach head.
local fanShirts = {
	Color3.fromRGB(230, 70, 70),
	Color3.fromRGB(70, 130, 230),
	Color3.fromRGB(250, 200, 60),
	Color3.fromRGB(90, 200, 120),
	Color3.fromRGB(180, 100, 220),
	Color3.fromRGB(250, 150, 60),
	C.White,
}
local fanSkins = { C.SkinPeach, C.SkinPale, C.SkinWarm, Color3.fromRGB(150, 100, 70) }
local function fan(parent: Instance, cf: CFrame, rng: Random)
	local shirt = fanShirts[rng:NextInteger(1, #fanShirts)]
	local skin = fanSkins[rng:NextInteger(1, #fanSkins)]
	block(parent, "FanBody", Vector3.new(1.6, 1.6, 0.9), cf * CFrame.new(0, 0.8, 0), shirt, { castShadow = false })
	block(parent, "FanHead", Vector3.new(1.1, 1.1, 1.1), cf * CFrame.new(0, 2.15, 0), skin, {
		shape = Enum.PartType.Ball,
		castShadow = false,
	})
	if rng:NextNumber() < 0.35 then
		-- Some fans hold up a little foam finger or flag.
		block(
			parent,
			"FanFlag",
			Vector3.new(0.2, 1.4, 0.9),
			cf * CFrame.new(0.9, 2.4, 0),
			fanShirts[rng:NextInteger(1, #fanShirts)],
			{
				castShadow = false,
			}
		)
	end
end

---------------------------------------------------------------------------
-- Sections
---------------------------------------------------------------------------

local function buildGroundAndSpawn(world: Instance)
	-- The Rojo project already contains Ground and SpawnLocation; this only
	-- fills them in if the map is built in a place that does not have them.
	if not workspace:FindFirstChild("Ground") then
		block(
			workspace,
			"Ground",
			Vector3.new(800, 2, 800),
			CFrame.new(0, -1, 0),
			C.Grass,
			{ material = Enum.Material.Grass }
		)
	end
	if not workspace:FindFirstChildOfClass("SpawnLocation") then
		local spawn = Instance.new("SpawnLocation")
		spawn.Name = "SpawnLocation"
		spawn.Size = Vector3.new(8, 1, 8)
		spawn.CFrame = CFrame.new(Layout.Spawn)
		spawn.Anchored = true
		spawn.Neutral = true
		spawn.Duration = 0
		spawn.Color = C.Gold
		spawn.Material = Enum.Material.SmoothPlastic
		spawn.Parent = workspace
	end

	-- Invisible walls at the edge of the map so nobody falls off the world.
	local edges = folder(world, "MapEdges")
	local half = 380
	for _, spec in
		{
			{ Vector3.new(half * 2, 80, 2), Vector3.new(0, 40, -half) },
			{ Vector3.new(half * 2, 80, 2), Vector3.new(0, 40, half) },
			{ Vector3.new(2, 80, half * 2), Vector3.new(-half, 40, 0) },
			{ Vector3.new(2, 80, half * 2), Vector3.new(half, 40, 0) },
		}
	do
		block(edges, "Edge", spec[1], CFrame.new(spec[2]), C.White, { transparency = 1, castShadow = false })
	end

	-- Soft green hills on the horizon (nice backdrop for wide shots).
	local hills = folder(world, "Hills")
	for i, spec in
		{
			{ -260, -300, 180 },
			{ -40, -330, 220 },
			{ 220, -290, 170 },
			{ 330, -60, 160 },
			{ 300, 250, 190 },
			{ -320, 120, 200 },
			{ -60, 330, 170 },
		}
	do
		local tint = if i % 2 == 0 then Color3.fromRGB(96, 176, 90) else Color3.fromRGB(118, 196, 104)
		block(
			hills,
			"Hill",
			Vector3.new(spec[3], spec[3], spec[3]),
			CFrame.new(spec[1], -spec[3] * 0.3, spec[2]),
			tint,
			{
				shape = Enum.PartType.Ball,
				material = Enum.Material.Grass,
				castShadow = false,
			}
		)
	end
end

local function buildPlaza(world: Instance)
	local plaza = model(world, "Plaza")
	local size = Layout.Plaza.size

	-- Paving with two blue stripes crossing in the middle.
	block(plaza, "Paving", Vector3.new(size, FLOOR, size), CFrame.new(0, FLOOR / 2, 0), C.Paving)
	block(plaza, "StripeX", Vector3.new(size, 0.02, 6), CFrame.new(0, FLOOR + 0.01, 0), C.PavingStripe)
	block(plaza, "StripeZ", Vector3.new(6, 0.02, size), CFrame.new(0, FLOOR + 0.01, 0), C.PavingStripe)

	-- Fountain with a gold star on top (the city's hero star).
	local fountain = model(plaza, "Fountain")
	pillar(fountain, "Rim", 18, 1.6, 0, FLOOR, 0, C.White)
	pillar(fountain, "Water", 16, 1.7, 0, FLOOR, 0, C.Water, Enum.Material.Glass).Transparency = 0.25
	pillar(fountain, "Column", 2, 7, 0, FLOOR, 0, C.White)
	local star = block(
		fountain,
		"Star",
		Vector3.new(0.6, 4, 4),
		CFrame.new(0, FLOOR + 9, 0) * CFrame.Angles(0, 0, math.rad(90)),
		C.Gold,
		{
			shape = Enum.PartType.Cylinder,
			material = Enum.Material.Neon,
		}
	)
	star.Name = "StarDisc"

	-- Benches around the fountain.
	for i = 0, 5 do
		local angle = math.rad(i * 60 + 30)
		local pos = Vector3.new(math.sin(angle) * 20, FLOOR, math.cos(angle) * 20)
		bench(plaza, CFrame.lookAt(pos, Vector3.new(0, FLOOR, 0)) * CFrame.Angles(0, math.rad(180), 0))
	end

	-- Trees and lamps around the edge (leaving gaps for the path and the stadium).
	local decor = folder(plaza, "Decor")
	for i = 0, 15 do
		local angle = math.rad(i * 22.5 + 11.25)
		local x, z = math.sin(angle) * 58, math.cos(angle) * 58
		local nearPath = x > 40 and math.abs(z) < 14
		local nearStadium = z < -40
		if not nearPath and not nearStadium then
			if i % 2 == 0 then
				tree(decor, x, z, 1)
			else
				lamp(decor, x, z)
			end
		end
	end
	for _, pos in { Vector3.new(-30, 0, -45), Vector3.new(30, 0, -45), Vector3.new(-45, 0, 10), Vector3.new(45, 0, 30) } do
		lamp(decor, pos.X, pos.Z)
	end

	-- Code kiosk: a little booth with a gold roof. Its prompt opens the code box.
	local kiosk = model(plaza, "CodeKiosk")
	local k = Layout.Kiosk
	standing(kiosk, "Counter", Vector3.new(6, 3.5, 3), k.X, FLOOR, k.Z, C.Royal)
	for _, dx in { -2.7, 2.7 } do
		standing(kiosk, "Pole", Vector3.new(0.5, 7, 0.5), k.X + dx, FLOOR, k.Z + 1, C.White)
	end
	standing(kiosk, "Roof", Vector3.new(7.5, 0.8, 4.5), k.X, FLOOR + 7, k.Z + 0.5, C.Gold)
	local board = standing(kiosk, "Sign", Vector3.new(6, 1.6, 0.3), k.X, FLOOR + 7.8, k.Z - 1.5, C.White)
	sign(board, Enum.NormalId.Front, "SECRET CODES", C.Royal)
	-- Rotate the kiosk to face the spawn point.
	local kioskPivot = kiosk:GetPivot()
	kiosk:PivotTo(
		CFrame.lookAt(kioskPivot.Position, Vector3.new(Layout.Spawn.X, kioskPivot.Position.Y, Layout.Spawn.Z))
	)
	local counter = kiosk:FindFirstChild("Counter") :: BasePart
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "OpenCodes"
	prompt.ActionText = "Enter a code"
	prompt.ObjectText = "Secret Codes"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt.Parent = counter

	-- Welcome sign by the spawn.
	local welcome = standing(plaza, "WelcomeSign", Vector3.new(16, 4, 0.6), 0, FLOOR + 4, 52, C.Royal)
	sign(welcome, Enum.NormalId.Front, "WELCOME TO BRIGHTVILLE", C.White)
	sign(welcome, Enum.NormalId.Back, "BLOKKO HERO HQ", C.Gold)
	for _, dx in { -7, 7 } do
		standing(plaza, "WelcomePost", Vector3.new(0.6, 4.2, 0.6), dx, FLOOR, 52, C.White)
	end
end

local function buildStadium(world: Instance)
	local stadium = model(world, "StadiumEdge")
	local st = Layout.Stadium
	local rng = Random.new(2026)
	local arc = math.rad(st.arcDegrees)
	local seatColors = { C.Royal, C.Gold }
	local crowd = folder(stadium, "Crowd")

	for seg = 0, st.segments - 1 do
		local a0 = -arc / 2 + arc * (seg / st.segments)
		local a1 = a0 + arc / st.segments
		local am = (a0 + a1) / 2
		local dir = Vector3.new(math.sin(am), 0, -math.cos(am)) -- am = 0 points north (-Z)
		local seatColor = seatColors[seg % 2 + 1]

		for row = 0, st.rows - 1 do
			local radius = st.innerRadius + st.rowDepth * (row + 0.5)
			local height = st.rowRise * (row + 1)
			local chord = 2 * radius * math.sin((a1 - a0) / 2) + 0.4
			local center = st.center + dir * radius
			-- Face the plaza (the arc's centre).
			local facing = CFrame.lookAt(Vector3.new(center.X, 0, center.Z), Vector3.new(st.center.X, 0, st.center.Z))
			block(
				stadium,
				"Step",
				Vector3.new(chord, height, st.rowDepth + 0.05),
				facing * CFrame.new(0, height / 2, 0),
				C.Concrete
			)
			-- Seat cushion along the front edge of the step.
			local seatCF = facing * CFrame.new(0, height + 0.3, -(st.rowDepth / 2 - 0.8))
			block(stadium, "Seat", Vector3.new(chord - 0.6, 0.6, 1.2), seatCF, seatColor)
			-- A few fans per row so the stands feel alive.
			local fans = math.floor(chord / 2.6)
			for f = 1, fans do
				if rng:NextNumber() < 0.45 then
					local offsetX = -chord / 2 + (f - 0.5) * (chord / fans)
					fan(crowd, seatCF * CFrame.new(offsetX, 0.3, 0.2), rng)
				end
			end
		end

		-- Back wall behind the top row.
		local wallRadius = st.innerRadius + st.rowDepth * st.rows + 0.6
		local wallHeight = st.rowRise * st.rows + 5
		local wallChord = 2 * wallRadius * math.sin((a1 - a0) / 2) + 0.4
		local wallCenter = st.center + dir * wallRadius
		local wallFacing =
			CFrame.lookAt(Vector3.new(wallCenter.X, 0, wallCenter.Z), Vector3.new(st.center.X, 0, st.center.Z))
		block(
			stadium,
			"BackWall",
			Vector3.new(wallChord, wallHeight, 1.2),
			wallFacing * CFrame.new(0, wallHeight / 2, 0),
			C.White
		)
		-- Gold trim on top.
		block(
			stadium,
			"Trim",
			Vector3.new(wallChord, 0.8, 1.4),
			wallFacing * CFrame.new(0, wallHeight + 0.4, 0),
			C.Gold
		)

		-- Low blue railing in front of the first row.
		local railRadius = st.innerRadius - 0.5
		local railChord = 2 * railRadius * math.sin((a1 - a0) / 2) + 0.3
		local railCenter = st.center + dir * railRadius
		local railFacing =
			CFrame.lookAt(Vector3.new(railCenter.X, 0, railCenter.Z), Vector3.new(st.center.X, 0, st.center.Z))
		block(stadium, "Railing", Vector3.new(railChord, 1.4, 0.5), railFacing * CFrame.new(0, 0.7, 0), C.Royal)
	end

	-- Light towers at both ends of the arc.
	for _, side in { -1, 1 } do
		local angle = side * (arc / 2 + math.rad(4))
		local dir = Vector3.new(math.sin(angle), 0, -math.cos(angle))
		local base = st.center + dir * (st.innerRadius + st.rowDepth * st.rows - 2)
		local tower = model(stadium, "LightTower")
		standing(tower, "Mast", Vector3.new(1.4, 40, 1.4), base.X, 0, base.Z, C.Concrete)
		local panel = block(
			tower,
			"Lights",
			Vector3.new(8, 4, 1),
			CFrame.lookAt(Vector3.new(base.X, 42, base.Z), Vector3.new(st.center.X, 0, st.center.Z)),
			Color3.fromRGB(255, 252, 235),
			{ material = Enum.Material.Neon }
		)
		local light = Instance.new("SpotLight")
		light.Brightness = 2
		light.Range = 60
		light.Angle = 70
		light.Face = Enum.NormalId.Front
		light.Parent = panel
	end

	-- Bunting flags on poles in front of the stands.
	for i = -3, 3 do
		local angle = math.rad(i * 12)
		local dir = Vector3.new(math.sin(angle), 0, -math.cos(angle))
		local pos = st.center + dir * (st.innerRadius - 4)
		standing(stadium, "FlagPole", Vector3.new(0.4, 12, 0.4), pos.X, FLOOR, pos.Z, C.White)
		local flagColor = if i % 2 == 0 then C.Red else C.Royal
		block(
			stadium,
			"Flag",
			Vector3.new(3, 2, 0.1),
			CFrame.lookAt(pos + Vector3.new(1.5, 11, 0), pos + Vector3.new(1.5, 11, 10)),
			flagColor,
			{
				castShadow = false,
			}
		)
	end
end

local function buildScreen(world: Instance)
	local s = Layout.Screen
	local screenModel = model(world, "GiantScreen")
	local pos = s.position
	local facing = CFrame.lookAt(pos, pos + Vector3.new(0, 0, 1)) -- faces the plaza
	block(screenModel, "Frame", Vector3.new(s.size.X + 2, s.size.Y + 2, 1.6), facing, C.Dark)
	local panel = block(
		screenModel,
		"Panel",
		Vector3.new(s.size.X, s.size.Y, 0.2),
		facing * CFrame.new(0, 0, -0.85),
		Color3.fromRGB(20, 30, 60),
		{
			castShadow = false,
		}
	)
	for _, dx in { -s.size.X / 3, s.size.X / 3 } do
		standing(screenModel, "Leg", Vector3.new(2, pos.Y - s.size.Y / 2, 2), pos.X + dx, 0, pos.Z + 0.5, C.Dark)
	end

	-- Screen content: a gradient sky with a big ticker message.
	local gui = Instance.new("SurfaceGui")
	gui.Name = "ScreenGui"
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 25
	gui.LightInfluence = 0
	gui.Brightness = 1.6
	gui.Parent = panel
	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1)
	bg.BorderSizePixel = 0
	bg.BackgroundColor3 = Color3.new(1, 1, 1)
	bg.Parent = gui
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Color = ColorSequence.new(Color3.fromRGB(70, 140, 255), Color3.fromRGB(30, 50, 140))
	gradient.Parent = bg
	local title = Instance.new("TextLabel")
	title.Name = "Title"
	title.Size = UDim2.fromScale(0.9, 0.22)
	title.Position = UDim2.fromScale(0.05, 0.08)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.FredokaOne
	title.TextScaled = true
	title.TextColor3 = C.Gold
	title.Text = "BRIGHTVILLE"
	title.Parent = bg
	local ticker = Instance.new("TextLabel")
	ticker.Name = "Ticker"
	ticker.Size = UDim2.fromScale(0.9, 0.5)
	ticker.Position = UDim2.fromScale(0.05, 0.38)
	ticker.BackgroundTransparency = 1
	ticker.Font = Enum.Font.FredokaOne
	ticker.TextScaled = true
	ticker.TextWrapped = true
	ticker.TextColor3 = C.White
	ticker.Text = "WELCOME TO BLOKKO HERO HQ!"
	ticker.Parent = bg
end

local function buildFerrisWheel(world: Instance)
	local f = Layout.Ferris
	local center = f.center
	local wheelRoot = model(world, "FerrisWheel")
	wheelRoot:SetAttribute("Center", center)
	wheelRoot:SetAttribute("Radius", f.radius)

	local wheel = model(wheelRoot, "Wheel")
	local rimColor = C.White
	local spokeColor = Color3.fromRGB(120, 180, 240)
	local bulbColors = { C.Gold, C.Red, Color3.fromRGB(90, 220, 120), C.Royal }

	for _, dz in { -1.8, 1.8 } do
		-- Rim: a polygon of straight segments.
		for i = 0, f.rimSegments - 1 do
			local a0 = (i / f.rimSegments) * math.pi * 2
			local a1 = ((i + 1) / f.rimSegments) * math.pi * 2
			local p0 = center + Vector3.new(math.cos(a0) * f.radius, math.sin(a0) * f.radius, dz)
			local p1 = center + Vector3.new(math.cos(a1) * f.radius, math.sin(a1) * f.radius, dz)
			beam(wheel, "Rim", p0, p1, 0.9, rimColor, { castShadow = false })
		end
		-- Spokes.
		for i = 0, f.spokes - 1 do
			local a = (i / f.spokes) * math.pi * 2
			local tip = center + Vector3.new(math.cos(a) * f.radius, math.sin(a) * f.radius, dz)
			beam(wheel, "Spoke", center + Vector3.new(0, 0, dz), tip, 0.5, spokeColor, { castShadow = false })
		end
	end
	-- Light bulbs around the rim.
	for i = 0, f.rimSegments - 1 do
		local a = (i / f.rimSegments) * math.pi * 2
		local pos = center + Vector3.new(math.cos(a) * f.radius, math.sin(a) * f.radius, -2.4)
		block(wheel, "Bulb", Vector3.new(1, 1, 1), CFrame.new(pos), bulbColors[i % #bulbColors + 1], {
			shape = Enum.PartType.Ball,
			material = Enum.Material.Neon,
			castShadow = false,
		})
	end
	-- Hub (a cylinder along Z).
	block(wheel, "Hub", Vector3.new(5, 4, 4), CFrame.new(center) * CFrame.Angles(0, math.rad(90), 0), C.Gold, {
		shape = Enum.PartType.Cylinder,
	})
	wheel.WorldPivot = CFrame.new(center)

	-- A-frame stand on both sides.
	local stand = model(wheelRoot, "Stand")
	for _, dz in { -4, 4 } do
		local hub = center + Vector3.new(0, 0, dz)
		for _, dx in { -16, 16 } do
			beam(stand, "Leg", Vector3.new(center.X + dx, 0, center.Z + dz), hub, 1.4, C.Concrete)
		end
	end
	block(stand, "Axle", Vector3.new(9, 1.2, 1.2), CFrame.new(center) * CFrame.Angles(0, math.rad(90), 0), C.Dark, {
		shape = Enum.PartType.Cylinder,
	})
	standing(stand, "Platform", Vector3.new(14, 1, 10), center.X, 0, center.Z, C.Concrete)

	-- Carts hang from the rim and stay upright as the wheel turns (client side).
	local carts = folder(wheelRoot, "Carts")
	local cartColors = { C.Red, C.Royal, C.Gold, Color3.fromRGB(90, 200, 120), Color3.fromRGB(180, 100, 220) }
	for i = 0, f.carts - 1 do
		local angle = (i / f.carts) * math.pi * 2
		local hang = center + Vector3.new(math.cos(angle) * f.radius, math.sin(angle) * f.radius, 0)
		local cart = model(carts, "Cart")
		cart:SetAttribute("Angle0", angle)
		local color = cartColors[i % #cartColors + 1]
		block(
			cart,
			"Rod",
			Vector3.new(0.3, 2, 0.3),
			CFrame.new(hang + Vector3.new(0, -1, 0)),
			C.Dark,
			{ castShadow = false }
		)
		block(
			cart,
			"Roof",
			Vector3.new(3.4, 0.4, 2.8),
			CFrame.new(hang + Vector3.new(0, -1.2, 0)),
			color,
			{ castShadow = false }
		)
		block(
			cart,
			"Cup",
			Vector3.new(3, 2.2, 2.6),
			CFrame.new(hang + Vector3.new(0, -3.6, 0)),
			color,
			{ castShadow = false }
		)
		cart.WorldPivot = CFrame.new(hang)
	end
end

local function buildPath(world: Instance)
	local p = Layout.Path
	local pathModel = model(world, "PathToGym")
	local length = p.to.X - p.from.X
	block(
		pathModel,
		"Path",
		Vector3.new(length, FLOOR, p.width),
		CFrame.new((p.from.X + p.to.X) / 2, FLOOR / 2, 0),
		C.Concrete
	)
	for x = p.from.X + 8, p.to.X - 6, 16 do
		tree(pathModel, x, p.width / 2 + 5, 0.8)
		tree(pathModel, x + 8, -(p.width / 2 + 5), 0.8)
	end
	local arrow =
		standing(pathModel, "GymSign", Vector3.new(10, 2.5, 0.4), p.from.X + 4, FLOOR + 5, p.width / 2 + 1.5, C.Royal)
	arrow.CFrame = arrow.CFrame * CFrame.Angles(0, math.rad(90), 0)
	sign(arrow, Enum.NormalId.Front, "SCHOOL GYM", C.White)
	sign(arrow, Enum.NormalId.Back, "TOWN PLAZA", C.White)
	standing(pathModel, "GymSignPost", Vector3.new(0.5, 5, 0.5), p.from.X + 4, FLOOR, p.width / 2 + 1.5, C.White)
end

local function buildGym(world: Instance)
	local g = Layout.Gym
	local gym = model(world, "SchoolGym")
	local cx, cz = g.center.X, g.center.Z
	local w, h, d = g.size.X, g.size.Y, g.size.Z
	local x0, x1 = cx - w / 2, cx + w / 2
	local z0, z1 = cz - d / 2, cz + d / 2
	local wallColor = Color3.fromRGB(244, 236, 216)
	local roofColor = Color3.fromRGB(190, 70, 60)
	-- Walls and roof don't cast shadows, so the inside stays bright for filming.
	local noShadow: BlockOptions = { castShadow = false }

	-- Floor.
	block(
		gym,
		"Floor",
		Vector3.new(w, FLOOR, d),
		CFrame.new(cx, FLOOR / 2, cz),
		C.Wood,
		{ material = Enum.Material.WoodPlanks }
	)

	-- North and east walls.
	block(gym, "WallNorth", Vector3.new(w + 4, h, 2), CFrame.new(cx, h / 2, z0 - 1), wallColor, noShadow)
	block(gym, "WallEast", Vector3.new(2, h, d), CFrame.new(x1 + 1, h / 2, cz), wallColor, noShadow)

	-- South wall with high windows (the "high window" from the series).
	block(gym, "WallSouthLow", Vector3.new(w + 4, 20, 2), CFrame.new(cx, 10, z1 + 1), wallColor, noShadow)
	block(
		gym,
		"WallSouthTop",
		Vector3.new(w + 4, h - 26, 2),
		CFrame.new(cx, 26 + (h - 26) / 2, z1 + 1),
		wallColor,
		noShadow
	)
	local windows = 7
	for i = 0, windows do
		local x = x0 - 2 + (w + 4) * (i / windows)
		block(gym, "WindowPost", Vector3.new(2, 6, 2), CFrame.new(x, 23, z1 + 1), wallColor, noShadow)
	end
	for i = 0, windows - 1 do
		local x = x0 - 2 + (w + 4) * ((i + 0.5) / windows)
		block(
			gym,
			"WindowGlass",
			Vector3.new((w + 4) / windows - 2, 6, 0.3),
			CFrame.new(x, 23, z1 + 1),
			Color3.fromRGB(170, 220, 255),
			{
				material = Enum.Material.Glass,
				transparency = 0.5,
				castShadow = false,
			}
		)
	end

	-- West wall with a wide door facing the plaza.
	local doorHalf = g.doorWidth / 2
	local sideLength = d / 2 - doorHalf
	block(
		gym,
		"WallWestA",
		Vector3.new(2, h, sideLength),
		CFrame.new(x0 - 1, h / 2, z0 + sideLength / 2),
		wallColor,
		noShadow
	)
	block(
		gym,
		"WallWestB",
		Vector3.new(2, h, sideLength),
		CFrame.new(x0 - 1, h / 2, z1 - sideLength / 2),
		wallColor,
		noShadow
	)
	block(
		gym,
		"WallWestTop",
		Vector3.new(2, h - g.doorHeight, g.doorWidth),
		CFrame.new(x0 - 1, g.doorHeight + (h - g.doorHeight) / 2, cz),
		wallColor,
		noShadow
	)

	-- A red stripe around the outside, and the roof.
	for _, spec in
		{
			{ Vector3.new(w + 4.4, 2, 0.2), CFrame.new(cx, 6, z0 - 2.1) },
			{ Vector3.new(w + 4.4, 2, 0.2), CFrame.new(cx, 6, z1 + 2.1) },
			{ Vector3.new(0.2, 2, d), CFrame.new(x1 + 2.1, 6, cz) },
		}
	do
		block(gym, "Stripe", spec[1], spec[2], C.Red, noShadow)
	end
	block(gym, "Roof", Vector3.new(w + 6, 1, d + 6), CFrame.new(cx, h + 0.5, cz), roofColor, noShadow)

	-- Sign above the door, outside.
	local gymSign =
		block(gym, "GymSign", Vector3.new(0.6, 4, 26), CFrame.new(x0 - 2.4, g.doorHeight + 4, cz), C.Royal, noShadow)
	sign(gymSign, Enum.NormalId.Left, "BRIGHTVILLE SCHOOL GYM", C.White)

	-- Ceiling lamps (soft light inside).
	for _, lx in { cx - 24, cx, cx + 24 } do
		local lampPart = block(
			gym,
			"CeilingLamp",
			Vector3.new(6, 0.4, 2),
			CFrame.new(lx, h - 1, cz),
			Color3.fromRGB(255, 250, 230),
			{
				material = Enum.Material.Neon,
				castShadow = false,
			}
		)
		local light = Instance.new("SurfaceLight")
		light.Face = Enum.NormalId.Bottom
		light.Brightness = 1.5
		light.Range = 30
		light.Angle = 120
		light.Parent = lampPart
	end

	-- Court lines.
	local lineColor = C.White
	local lineY = FLOOR + 0.01
	-- The court sits between the bleachers (north) and the south wall.
	local courtMinZ, courtMaxZ = z0 + 17, z1 - 4
	local courtMidZ = (courtMinZ + courtMaxZ) / 2
	local courtLength = courtMaxZ - courtMinZ
	block(gym, "LineSide1", Vector3.new(w - 8, 0.02, 0.4), CFrame.new(cx, lineY, courtMinZ), lineColor)
	block(gym, "LineSide2", Vector3.new(w - 8, 0.02, 0.4), CFrame.new(cx, lineY, courtMaxZ), lineColor)
	block(gym, "LineEnd1", Vector3.new(0.4, 0.02, courtLength), CFrame.new(x0 + 4, lineY, courtMidZ), lineColor)
	block(gym, "LineEnd2", Vector3.new(0.4, 0.02, courtLength), CFrame.new(x1 - 4, lineY, courtMidZ), lineColor)
	block(gym, "LineCenter", Vector3.new(0.4, 0.02, courtLength), CFrame.new(cx, lineY, courtMidZ), lineColor)
	block(
		gym,
		"CenterCircle",
		Vector3.new(0.02, 12, 12),
		CFrame.new(cx, lineY, courtMidZ) * CFrame.Angles(0, 0, math.rad(90)),
		lineColor,
		{
			shape = Enum.PartType.Cylinder,
		}
	)
	block(
		gym,
		"CenterCircleInner",
		Vector3.new(0.03, 11.2, 11.2),
		CFrame.new(cx, lineY + 0.005, courtMidZ) * CFrame.Angles(0, 0, math.rad(90)),
		C.Royal,
		{
			shape = Enum.PartType.Cylinder,
		}
	)

	-- Bleachers along the north wall, with seated fans.
	local bleachers = model(gym, "Bleachers")
	local rng = Random.new(1226)
	local crowd = folder(bleachers, "Crowd")
	for row = 0, g.bleacherRows - 1 do
		local stepHeight = 1.6 * (row + 1)
		-- Front row's front edge is 15 studs from the north wall; rows climb back to the wall.
		local z = z0 + 13.5 - 3 * row
		block(
			bleachers,
			"Step",
			Vector3.new(60, stepHeight, 3),
			CFrame.new(cx, FLOOR + stepHeight / 2, z),
			Color3.fromRGB(200, 200, 210)
		)
		local seatCF = CFrame.lookAt(
			Vector3.new(cx, FLOOR + stepHeight + 0.25, z - 0.6),
			Vector3.new(cx, FLOOR + stepHeight + 0.25, z + 10)
		)
		block(bleachers, "Bench", Vector3.new(60, 0.5, 1.4), seatCF, C.Royal)
		for f = 1, 22 do
			if rng:NextNumber() < 0.4 then
				fan(crowd, seatCF * CFrame.new(-30 + (f - 0.5) * (60 / 22), 0.25, 0.2), rng)
			end
		end
	end

	-- Scoreboard hanging over the top row on two chains.
	local scoreboard = model(gym, "Scoreboard")
	local sb = g.scoreboard
	local boardCF = CFrame.lookAt(sb, sb + Vector3.new(0, 0, 1))
	local board = block(scoreboard, "Board", Vector3.new(16, 8, 1.2), boardCF, C.Dark, noShadow)
	for _, dx in { -5, 5 } do
		local top = Vector3.new(sb.X + dx, h, sb.Z)
		beam(scoreboard, "Chain", Vector3.new(sb.X + dx, sb.Y + 4, sb.Z), top, 0.3, Color3.fromRGB(150, 150, 160), {
			material = Enum.Material.Metal,
			castShadow = false,
		})
	end
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 30
	gui.LightInfluence = 0
	gui.Brightness = 1.5
	gui.Parent = board
	local layout = {
		{ text = "HOME", pos = UDim2.fromScale(0.05, 0.08), size = UDim2.fromScale(0.35, 0.2), color = C.White },
		{ text = "GUEST", pos = UDim2.fromScale(0.6, 0.08), size = UDim2.fromScale(0.35, 0.2), color = C.White },
		{
			text = "00",
			pos = UDim2.fromScale(0.05, 0.3),
			size = UDim2.fromScale(0.35, 0.45),
			color = Color3.fromRGB(255, 90, 70),
		},
		{
			text = "00",
			pos = UDim2.fromScale(0.6, 0.3),
			size = UDim2.fromScale(0.35, 0.45),
			color = Color3.fromRGB(255, 90, 70),
		},
		{ text = "12:00", pos = UDim2.fromScale(0.35, 0.78), size = UDim2.fromScale(0.3, 0.18), color = C.Gold },
	}
	for _, item in layout do
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Position = item.pos
		label.Size = item.size
		label.Font = Enum.Font.Code
		label.TextScaled = true
		label.TextColor3 = item.color
		label.Text = item.text
		label.Parent = gui
	end

	-- Climbing rope from the ceiling, with a soft mat. An invisible truss
	-- inside the rope makes it climbable.
	local ropeModel = model(gym, "ClimbingRope")
	local r = g.rope
	pillar(ropeModel, "Rope", 0.7, h - 1, r.X, FLOOR + 0.5, r.Z, Color3.fromRGB(196, 160, 110), Enum.Material.Fabric)
	for i = 1, 5 do
		block(
			ropeModel,
			"Knot",
			Vector3.new(1.1, 1.1, 1.1),
			CFrame.new(r.X, FLOOR + i * 5, r.Z),
			Color3.fromRGB(176, 140, 92),
			{
				shape = Enum.PartType.Ball,
				material = Enum.Material.Fabric,
			}
		)
	end
	local truss = Instance.new("TrussPart")
	truss.Name = "ClimbTruss"
	truss.Size = Vector3.new(2, h - 4, 2)
	truss.CFrame = CFrame.new(r.X, FLOOR + (h - 4) / 2 + 1, r.Z)
	truss.Anchored = true
	truss.Transparency = 1
	truss.CastShadow = false
	truss.Parent = ropeModel
	standing(ropeModel, "Mat", Vector3.new(9, 0.8, 9), r.X, FLOOR, r.Z, C.Royal)
	block(ropeModel, "Mount", Vector3.new(3, 0.6, 3), CFrame.new(r.X, h - 0.3, r.Z), C.Dark, noShadow)

	-- Basketball hoops at both ends (high on the walls).
	for _, side in { -1, 1 } do
		local hoop = model(gym, "Hoop")
		local wallX = if side < 0 then x0 + 1 else x1 - 1
		local inward = -side
		block(hoop, "Backboard", Vector3.new(0.4, 4, 7), CFrame.new(wallX, 18, cz), C.White, noShadow)
		block(hoop, "Square", Vector3.new(0.45, 1.8, 2.4), CFrame.new(wallX, 17.6, cz), C.Red, noShadow)
		local rimCenter = Vector3.new(wallX + inward * 1.8, 16, cz)
		for i = 0, 7 do
			local a0 = i / 8 * math.pi * 2
			local a1 = (i + 1) / 8 * math.pi * 2
			beam(
				hoop,
				"Rim",
				rimCenter + Vector3.new(math.cos(a0) * 1.3, 0, math.sin(a0) * 1.3),
				rimCenter + Vector3.new(math.cos(a1) * 1.3, 0, math.sin(a1) * 1.3),
				0.2,
				Color3.fromRGB(250, 120, 40),
				noShadow
			)
		end
	end

	-- Cheer banner on the east wall, inside.
	local banner = block(gym, "Banner", Vector3.new(0.2, 4, 22), CFrame.new(x1 - 0.1, 24, cz + 8), C.Gold, noShadow)
	sign(banner, Enum.NormalId.Left, "GO BRIGHTVILLE!", C.Royal)
end

local function buildHouses(world: Instance)
	local houses = model(world, "Houses")
	local rng = Random.new(77)
	local wallColors = {
		Color3.fromRGB(255, 196, 160),
		Color3.fromRGB(170, 215, 255),
		Color3.fromRGB(255, 236, 160),
		Color3.fromRGB(200, 240, 190),
		Color3.fromRGB(240, 190, 230),
	}
	local roofColors = { C.Red, C.Royal, Color3.fromRGB(120, 90, 70), Color3.fromRGB(80, 160, 90) }

	local function house(x: number, z: number, faceToward: Vector3)
		local m = model(houses, "House")
		local w = rng:NextInteger(14, 20)
		local d = rng:NextInteger(12, 16)
		local hgt = rng:NextInteger(12, 20)
		local cf = CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(faceToward.X, 0, faceToward.Z))
		block(
			m,
			"Body",
			Vector3.new(w, hgt, d),
			cf * CFrame.new(0, hgt / 2, 0),
			wallColors[rng:NextInteger(1, #wallColors)]
		)
		block(
			m,
			"Roof",
			Vector3.new(w + 1.5, 1.2, d + 1.5),
			cf * CFrame.new(0, hgt + 0.6, 0),
			roofColors[rng:NextInteger(1, #roofColors)]
		)
		block(m, "Door", Vector3.new(3, 6, 0.3), cf * CFrame.new(0, 3, -d / 2 - 0.1), Color3.fromRGB(110, 70, 50))
		for _, wx in { -w / 2 + 3, w / 2 - 3 } do
			for wy = 4, hgt - 4, 6 do
				block(
					m,
					"Window",
					Vector3.new(2.6, 2.6, 0.3),
					cf * CFrame.new(wx, wy + 1, -d / 2 - 0.1),
					Color3.fromRGB(190, 230, 255)
				)
			end
		end
	end

	-- A row along the south edge, facing the plaza.
	for x = -105, 105, 30 do
		house(x, 92, Vector3.new(x, 0, 0))
	end
	-- A few behind the path, near the gym.
	for _, x in { 90, 120 } do
		house(x, 52, Vector3.new(x, 0, 0))
		house(x, -48, Vector3.new(x, 0, 0))
	end
end

---------------------------------------------------------------------------
-- Lighting
---------------------------------------------------------------------------

function WorldBuilder.applyLighting()
	Lighting.ClockTime = 14.5
	Lighting.Brightness = 2.6
	Lighting.Ambient = Color3.fromRGB(120, 120, 130)
	Lighting.OutdoorAmbient = Color3.fromRGB(150, 150, 165)
	Lighting.GlobalShadows = true
	Lighting.EnvironmentDiffuseScale = 0.5
	Lighting.EnvironmentSpecularScale = 0.5

	if not Lighting:FindFirstChildOfClass("Sky") then
		Instance.new("Sky").Parent = Lighting -- default bright Roblox sky
	end
	if not Lighting:FindFirstChildOfClass("Atmosphere") then
		local atmosphere = Instance.new("Atmosphere")
		atmosphere.Density = 0.25
		atmosphere.Haze = 0.6
		atmosphere.Color = Color3.fromRGB(200, 225, 255)
		atmosphere.Decay = Color3.fromRGB(140, 180, 230)
		atmosphere.Parent = Lighting
	end
	if not Lighting:FindFirstChild("HeroHQColor") then
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "HeroHQColor"
		cc.Saturation = 0.15
		cc.Contrast = 0.05
		cc.Brightness = 0.02
		cc.Parent = Lighting
	end
	if not Lighting:FindFirstChild("HeroHQBloom") then
		local bloom = Instance.new("BloomEffect")
		bloom.Name = "HeroHQBloom"
		bloom.Intensity = 0.4
		bloom.Size = 24
		bloom.Threshold = 0.95
		bloom.Parent = Lighting
	end
end

---------------------------------------------------------------------------
-- Entry point
---------------------------------------------------------------------------

-- Builds Brightville unless it already exists. Returns the world model.
function WorldBuilder.build(): Model
	local existing = workspace:FindFirstChild(WORLD_NAME)
	if existing then
		return existing :: Model
	end

	local world = Instance.new("Model")
	world.Name = WORLD_NAME

	buildGroundAndSpawn(world)
	buildPlaza(world)
	buildStadium(world)
	buildScreen(world)
	buildFerrisWheel(world)
	buildPath(world)
	buildGym(world)
	buildHouses(world)

	-- Group the plaza props under one model for easy lookup by the client.
	local plaza = world:FindFirstChild("Plaza") :: Model
	for _, name in { "GiantScreen", "FerrisWheel", "StadiumEdge" } do
		local child = world:FindFirstChild(name)
		if child then
			child.Parent = plaza
		end
	end

	world.Parent = workspace
	WorldBuilder.applyLighting()
	return world
end

return WorldBuilder
