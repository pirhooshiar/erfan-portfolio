--[[
	WorldBuilder
	------------
	Generates Brightville from code: the ground, roads and sidewalks, the town
	plaza floor (with a fountain, the stadium edge, the giant screen and the
	Ferris wheel), the path to the school gym, the gym itself, the houses and
	shops, and a skyline backdrop. It also sets up the lighting.

	Bright, clean and blocky. No real brands or logos. Every sign uses a
	made-up Brightville name.

	Small decorations (trees, lamps, benches, stalls, carts, flags, fountain
	spray, birds and so on) are NOT built here. They live in
	src/server/world/Decor.luau, which runs after this module and checks for
	overlaps against what is built here. The old simple trees, lamps, benches
	and flags are still here as a fallback (WorldBuilder.LEGACY_DECOR), but
	they are off by default so they don't block the Decor layer.

	WorldBuilder.build() skips the world if workspace.Brightville already
	exists, so you can "bake" the map in Studio Edit mode from the command bar:

	    require(game.ServerScriptService.HeroHQ.WorldBuilder).build()

	then move things around by hand and save; the game keeps your edits. The
	lighting is always (re)applied, even when the world already exists.

	Parts that need client-side motion are found by name/attributes:
	  * Brightville.Plaza.FerrisWheel  (Wheel model + Carts folder, attributes Center/Radius)
	  * Brightville.Plaza.GiantScreen  (Panel part with a SurfaceGui "Ticker" TextLabel)

	Street parts are named honestly (Road, RoadLine, Crosswalk, Sidewalk, Curb)
	so the Decor layer can keep its props off them.
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local Geometry = require(ReplicatedStorage.Shared.Geometry)

local C = Layout.Colors
local FLOOR = Layout.FLOOR_Y
local WorldBuilder = {}

local WORLD_NAME = "Brightville"

-- The old, simple trees/lamps/benches/flags. Off: Decor.luau owns decoration now.
WorldBuilder.LEGACY_DECOR = false

local M = Enum.Material

-- Town palette: a few warm hero colours plus soft pastels for the houses.
local P = {
	Cream = Color3.fromRGB(250, 240, 220),
	Sand = Color3.fromRGB(228, 206, 170),
	Terracotta = Color3.fromRGB(204, 122, 92),
	Coral = Color3.fromRGB(255, 128, 110),
	Sky = Color3.fromRGB(120, 196, 255),
	Mint = Color3.fromRGB(150, 222, 180),
	Butter = Color3.fromRGB(255, 226, 140),
	Peach = Color3.fromRGB(255, 196, 160),
	Lilac = Color3.fromRGB(206, 186, 240),
	Asphalt = Color3.fromRGB(70, 72, 82),
	Pavement = Color3.fromRGB(206, 206, 212),
	CurbStone = Color3.fromRGB(232, 232, 236),
	Steel = Color3.fromRGB(78, 84, 100),
	Glass = Color3.fromRGB(150, 206, 245),
	Maple = Color3.fromRGB(232, 188, 132),
	Brick = Color3.fromRGB(176, 86, 70),
	LawnDark = Color3.fromRGB(88, 170, 78),
	LawnLight = Color3.fromRGB(128, 200, 96),
	Gravel = Color3.fromRGB(214, 196, 164),
}

---------------------------------------------------------------------------
-- Small building helpers
---------------------------------------------------------------------------

type BlockOptions = {
	material: Enum.Material?,
	shape: Enum.PartType?,
	className: string?,
	transparency: number?,
	reflectance: number?,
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
	part.Material = opts.material or M.SmoothPlastic
	part.Anchored = true
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	if opts.shape and part:IsA("Part") then
		(part :: Part).Shape = opts.shape
	end
	if opts.transparency then
		part.Transparency = opts.transparency
	end
	if opts.reflectance then
		part.Reflectance = opts.reflectance
	end
	if opts.castShadow ~= nil then
		part.CastShadow = opts.castShadow
	end
	if opts.canCollide ~= nil then
		part.CanCollide = opts.canCollide
		if opts.canCollide == false then
			-- Pure decoration: skip touch and query work too.
			part.CanTouch = false
			part.CanQuery = false
		end
	end
	part.Parent = parent
	return part
end

-- Options for small trim pieces: no collisions, no shadow.
local function trim(material: Enum.Material?): BlockOptions
	return { material = material, canCollide = false, castShadow = false }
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

-- A flat, horizontal disc whose top face is at y = top.
local function disc(
	parent,
	name,
	diameter: number,
	thickness: number,
	x: number,
	top: number,
	z: number,
	color,
	options: BlockOptions?
)
	local opts: BlockOptions = table.clone(options or {})
	opts.shape = Enum.PartType.Cylinder
	return block(
		parent,
		name,
		Vector3.new(thickness, diameter, diameter),
		CFrame.new(x, top - thickness / 2, z) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		opts
	)
end

-- A flat slab whose top face is at y = top (for floors, roads, paint).
local function slab(
	parent,
	name,
	sizeX: number,
	sizeZ: number,
	x: number,
	top: number,
	z: number,
	thickness: number,
	color,
	options: BlockOptions?
)
	return block(
		parent,
		name,
		Vector3.new(sizeX, thickness, sizeZ),
		CFrame.new(x, top - thickness / 2, z),
		color,
		options
	)
end

-- A beam of square cross-section between two points.
local function beam(parent, name, from: Vector3, to: Vector3, thickness: number, color: Color3, options: BlockOptions?)
	local length = (to - from).Magnitude
	local cf = CFrame.lookAt((from + to) / 2, to)
	return block(parent, name, Vector3.new(thickness, thickness, length), cf, color, options)
end

-- A round rod (cylinder) between two points.
local function rod(parent, name, from: Vector3, to: Vector3, diameter: number, color: Color3, options: BlockOptions?)
	local opts: BlockOptions = table.clone(options or {})
	opts.shape = Enum.PartType.Cylinder
	local length = (to - from).Magnitude
	-- lookAt points -Z at the target; turning 90 degrees about Y lines the cylinder's X axis up with it.
	local cf = CFrame.lookAt((from + to) / 2, to) * CFrame.Angles(0, math.rad(90), 0)
	return block(parent, name, Vector3.new(length, diameter, diameter), cf, color, opts)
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

---------------------------------------------------------------------------
-- Legacy decoration (off by default; Decor.luau replaces it)
---------------------------------------------------------------------------

local function tree(parent: Instance, x: number, z: number, size: number)
	local m = model(parent, "Tree")
	pillar(m, "Trunk", 1.4 * size, 6 * size, x, 0, z, C.Trunk)
	block(m, "Leaves", Vector3.new(7, 7, 7) * size, CFrame.new(x, 8 * size, z), C.Leaf, { shape = Enum.PartType.Ball })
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
			material = M.Neon,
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

local function buildLegacyDecor(world: Instance)
	local decor = folder(world, "LegacyDecor")
	for i = 0, 5 do
		local angle = math.rad(i * 60 + 30)
		local pos = Vector3.new(math.sin(angle) * 20, FLOOR, math.cos(angle) * 20)
		bench(decor, CFrame.lookAt(pos, Vector3.new(0, FLOOR, 0)) * CFrame.Angles(0, math.rad(180), 0))
	end
	for i = 0, 15 do
		local angle = math.rad(i * 22.5 + 11.25)
		local x, z = math.sin(angle) * 58, math.cos(angle) * 58
		if not (x > 40 and math.abs(z) < 14) and z >= -40 then
			if i % 2 == 0 then
				tree(decor, x, z, 1)
			else
				lamp(decor, x, z)
			end
		end
	end
	local p = Layout.Path
	for x = p.from.X + 8, p.to.X - 6, 16 do
		tree(decor, x, p.width / 2 + 5, 0.8)
		tree(decor, x + 8, -(p.width / 2 + 5), 0.8)
	end
	-- Flags on poles in front of the stands.
	local st = Layout.Stadium
	for i = -3, 3 do
		local angle = math.rad(i * 12)
		local dir = Vector3.new(math.sin(angle), 0, -math.cos(angle))
		local pos = st.center + dir * (st.innerRadius - 4)
		standing(decor, "FlagPole", Vector3.new(0.4, 12, 0.4), pos.X, FLOOR, pos.Z, C.White)
		block(
			decor,
			"Flag",
			Vector3.new(3, 2, 0.1),
			CFrame.lookAt(pos + Vector3.new(1.5, 11, 0), pos + Vector3.new(1.5, 11, 10)),
			if i % 2 == 0 then C.Red else C.Royal,
			{ castShadow = false }
		)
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
			trim()
		)
	end
end

---------------------------------------------------------------------------
-- Ground, lawns, roads and sidewalks
---------------------------------------------------------------------------

local function buildGroundAndSpawn(world: Instance)
	-- The Rojo project already contains Ground and SpawnLocation; this only
	-- fills them in if the map is built in a place that does not have them.
	local ground = workspace:FindFirstChild("Ground")
	if not ground then
		ground = block(workspace, "Ground", Vector3.new(800, 2, 800), CFrame.new(0, -1, 0), C.Grass, {
			material = M.Grass,
		})
	end
	if ground and ground:IsA("BasePart") then
		ground.Material = M.Grass
		ground.Color = Color3.fromRGB(106, 186, 84)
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
		spawn.Material = M.SmoothPlastic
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
			{ -430, -320, 180 }, -- moved out for Splash Islands (Dec 22)
			{ -40, -330, 220 },
			{ 220, -290, 170 },
			{ 330, -60, 160 },
			{ 430, 230, 190 }, -- moved out for Hero Street (Dec 21)
			{ -430, 170, 200 }, -- moved out for Maple Lane (Dec 21)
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
				material = M.Grass,
				castShadow = false,
				canCollide = false,
			}
		)
	end

	-- Lawn patches: big, very flat discs in two greens so the grass is not one flat colour.
	-- Each one is a hair thicker than the last so overlapping patches never flicker.
	local lawns = folder(world, "Lawns")
	for i, spec in
		{
			{ -100, 10, 70, true },
			{ -150, -60, 90, false },
			{ -90, -110, 60, true },
			{ 95, -30, 50, false },
			{ 100, 30, 46, true },
			{ 60, -120, 80, true },
			{ 240, -60, 110, false },
			{ 230, 60, 90, true },
			{ -230, 40, 120, true },
			{ 0, 150, 110, false },
			{ -40, -150, 70, false },
		}
	do
		local thickness = 0.02 + i * 0.004
		disc(
			lawns,
			"LawnPatch",
			spec[3],
			thickness,
			spec[1],
			thickness,
			spec[2],
			if spec[4] then P.LawnDark else P.LawnLight,
			{ material = M.LeafyGrass, castShadow = false, canCollide = false }
		)
	end

	-- A gravel path from the plaza's west edge to the Ferris wheel platform.
	local f = Layout.Ferris
	local gravel = model(world, "GravelPaths")
	local fromX = -Layout.Plaza.size / 2
	local toX = f.center.X + 7 -- the platform's east edge
	local pathZ = f.center.Z - 1
	slab(gravel, "GravelPath", fromX - toX, 5, (fromX + toX) / 2, 0.12, pathZ, 0.12, P.Gravel, {
		material = M.Pebble,
		castShadow = false,
	})
end

-- The main street along the south side: road, lane lines, a crosswalk, two
-- sidewalks with curbs, and front paths up to the south row of buildings.
local function buildStreets(world: Instance)
	local r = Layout.Road
	local streets = model(world, "Streets")
	local length = r.to - r.from
	local midX = (r.from + r.to) / 2
	local roadTop = 0.12
	local zN = r.z - r.width / 2 -- north edge of the road
	local zS = r.z + r.width / 2 -- south edge
	local sw = r.sidewalk

	slab(streets, "Road", length, r.width, midX, roadTop, r.z, roadTop, P.Asphalt, {
		material = M.Asphalt,
		castShadow = false,
	})
	-- White edge lines.
	for _, z in { zN + 0.8, zS - 0.8 } do
		slab(streets, "RoadLineEdge", length, 0.4, midX, roadTop + 0.02, z, 0.04, C.White, trim())
	end
	-- Yellow centre dashes (skipping the crosswalk).
	local cw = r.crosswalkWidth
	local x = r.from + 6
	while x < r.to - 6 do
		if math.abs(x) > cw / 2 + 3 then
			slab(streets, "RoadLineDash", 6, 0.45, x, roadTop + 0.02, r.z, 0.04, C.Gold, trim())
		end
		x += 14
	end
	-- Zebra crosswalk at x = 0, lined up with the plaza's south entrance.
	local bars = math.floor((r.width - 1) / 2)
	for i = 0, bars - 1 do
		local z = zN + 1.25 + i * 2 + 0.5
		slab(streets, "CrosswalkBar", cw, 1.1, 0, roadTop + 0.02, z, 0.04, C.White, trim())
	end

	-- Sidewalks (Pavement) with a lighter curb on the road side.
	local walkTop = 0.4
	for _, side in { -1, 1 } do
		local roadEdge = if side < 0 then zN else zS
		local center = roadEdge + side * sw / 2
		slab(streets, "Sidewalk", length, sw, midX, walkTop, center, walkTop, P.Pavement, {
			material = M.Pavement,
			castShadow = false,
		})
		slab(streets, "Curb", length, 0.7, midX, walkTop + 0.04, roadEdge + side * 0.35, walkTop + 0.04, P.CurbStone, {
			material = M.Concrete,
			castShadow = false,
		})
	end

	-- A short paved walkway from the plaza's south edge to the north sidewalk.
	local plazaEdge = Layout.Plaza.size / 2
	local walkStart = plazaEdge
	local walkEnd = zN - sw
	if walkEnd > walkStart then
		slab(streets, "Walkway", cw + 2, walkEnd - walkStart, 0, 0.25, (walkStart + walkEnd) / 2, 0.25, P.Sand, {
			material = M.Pavement,
			castShadow = false,
		})
	end
end

---------------------------------------------------------------------------
-- Plaza
---------------------------------------------------------------------------

local function buildPlaza(world: Instance)
	local plaza = model(world, "Plaza")
	local size = Layout.Plaza.size
	local half = size / 2
	local floor = model(plaza, "Floor")
	local noShadow: BlockOptions = { castShadow = false }

	-- Layered paving. Every layer sits a hair above the one below (never coplanar).
	--   0.20 base cobblestone   0.23 brick cross bands   0.25 blue ring
	--   0.26 cream tile circle  0.27 gold inner ring     0.28 rays
	block(floor, "Paving", Vector3.new(size, FLOOR, size), CFrame.new(0, FLOOR / 2, 0), P.Sand, {
		material = M.Cobblestone,
		castShadow = false,
	})
	slab(floor, "BandX", size, 10, 0, 0.23, 0, 0.05, P.Terracotta, { material = M.Brick, castShadow = false })
	slab(floor, "BandZ", 10, size, 0, 0.23, 0, 0.05, P.Terracotta, { material = M.Brick, castShadow = false })
	disc(floor, "BlueRing", 64, 0.07, 0, 0.25, 0, C.Royal, { material = M.CeramicTiles, castShadow = false })
	disc(floor, "TileCircle", 60, 0.08, 0, 0.26, 0, P.Cream, { material = M.CeramicTiles, castShadow = false })
	disc(floor, "GoldRing", 29, 0.09, 0, 0.27, 0, C.Gold, { material = M.CeramicTiles, castShadow = false })
	disc(floor, "InnerTiles", 27, 0.095, 0, 0.275, 0, P.Cream, { material = M.CeramicTiles, castShadow = false })
	-- Eight sun rays from the gold ring out to the blue ring.
	for i = 0, 7 do
		local a = math.rad(i * 45 + 22.5)
		local dir = Vector3.new(math.sin(a), 0, math.cos(a))
		local mid = dir * 22
		block(
			floor,
			"Ray",
			Vector3.new(1.4, 0.1, 15),
			CFrame.lookAt(Vector3.new(mid.X, 0.23, mid.Z), Vector3.new(0, 0.23, 0)),
			if i % 2 == 0 then C.Gold else P.Terracotta,
			{ material = M.CeramicTiles, castShadow = false }
		)
	end

	-- A low stone edge round the plaza, with gaps for the gravel path (west),
	-- the gym path (east) and the walkway to the street (south). Top at 0.45,
	-- so it is easy to step over.
	local edgeColor = P.CurbStone
	local function edgeX(x: number, z0: number, z1: number)
		if z1 - z0 > 0.5 then
			block(floor, "PlazaEdge", Vector3.new(1, 0.45, z1 - z0), CFrame.new(x, 0.225, (z0 + z1) / 2), edgeColor, {
				material = M.Concrete,
			})
		end
	end
	local function edgeZ(z: number, x0: number, x1: number)
		if x1 - x0 > 0.5 then
			block(floor, "PlazaEdge", Vector3.new(x1 - x0, 0.45, 1), CFrame.new((x0 + x1) / 2, 0.225, z), edgeColor, {
				material = M.Concrete,
			})
		end
	end
	-- The edges start a little south of the north corners, where the stadium's
	-- end light towers stand.
	local gravelZ = Layout.Ferris.center.Z - 1
	local northStart = -half + 10
	edgeX(-half + 0.5, northStart, gravelZ - 3.5)
	edgeX(-half + 0.5, gravelZ + 3.5, half)
	local pathHalf = Layout.Path.width / 2
	edgeX(half - 0.5, northStart, -pathHalf)
	edgeX(half - 0.5, pathHalf, half)
	local walkHalf = Layout.Road.crosswalkWidth / 2 + 1
	edgeZ(half - 0.5, -half + 1, -walkHalf)
	edgeZ(half - 0.5, walkHalf, half - 1)

	-- Fountain (same size as before; Decor adds the water spray on top of it).
	local fountain = model(plaza, "Fountain")
	pillar(fountain, "Rim", 18, 1.6, 0, FLOOR, 0, P.Cream, M.Marble)
	local water = pillar(fountain, "Water", 16, 1.7, 0, FLOOR, 0, C.Water, M.Glass)
	water.Transparency = 0.25
	pillar(fountain, "Column", 2, 7, 0, FLOOR, 0, P.Cream, M.Marble)
	disc(fountain, "Bowl", 6, 0.6, 0, FLOOR + 5.2, 0, P.Cream, { material = M.Marble })
	local star = block(
		fountain,
		"Star",
		Vector3.new(0.6, 4, 4),
		CFrame.new(0, FLOOR + 9, 0) * CFrame.Angles(0, math.rad(90), 0), -- upright, rests on the column
		C.Gold,
		{
			shape = Enum.PartType.Cylinder,
			material = M.Neon,
		}
	)
	star.Name = "StarDisc"

	-- Code kiosk: a little booth with a gold roof. Its prompt opens the code box.
	local kiosk = model(plaza, "CodeKiosk")
	local k = Layout.Kiosk
	standing(kiosk, "Counter", Vector3.new(6, 3.5, 3), k.X, FLOOR, k.Z, C.Royal)
	standing(kiosk, "CounterTop", Vector3.new(6.4, 0.3, 3.4), k.X, FLOOR + 3.5, k.Z, C.White, trim())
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

	-- Welcome sign by the spawn (same spot and size as before).
	local welcome = standing(plaza, "WelcomeSign", Vector3.new(16, 4, 0.6), 0, FLOOR + 4, 52, C.Royal, noShadow)
	sign(welcome, Enum.NormalId.Front, "WELCOME TO BRIGHTVILLE", C.White)
	sign(welcome, Enum.NormalId.Back, "BLOKKO HERO HQ", C.Gold)
	for _, dx in { -7, 7 } do
		standing(plaza, "WelcomePost", Vector3.new(0.6, 4.2, 0.6), dx, FLOOR, 52, C.White)
	end
	-- A gold frame round the board (top and bottom bars).
	for _, dy in { -0.15, 4.15 } do
		block(plaza, "WelcomeTrim", Vector3.new(16.4, 0.3, 0.8), CFrame.new(0, FLOOR + 4 + dy, 52), C.Gold, trim())
	end
end

---------------------------------------------------------------------------
-- Stadium edge
---------------------------------------------------------------------------

local function buildStadium(world: Instance)
	local stadium = model(world, "StadiumEdge")
	local st = Layout.Stadium
	local rng = Random.new(2026)
	local arc = math.rad(st.arcDegrees)
	-- Stadium accent: royal blue with gold, and sky-blue sections.
	local sectionColors = { C.Royal, P.Sky }
	local railTexts = { "GO HEROES!", "BRIGHTVILLE", "CHEER LOUD!", "HERO ARENA" }
	local crowd = folder(stadium, "Crowd")
	local stepColor = Color3.fromRGB(214, 216, 224)

	for seg = 0, st.segments - 1 do
		local a0 = -arc / 2 + arc * (seg / st.segments)
		local a1 = a0 + arc / st.segments
		local am = (a0 + a1) / 2
		local dir = Vector3.new(math.sin(am), 0, -math.cos(am)) -- am = 0 points north (-Z)
		local seatColor = sectionColors[seg % 2 + 1]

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
				stepColor,
				{ material = M.Concrete }
			)
			-- Seat cushion along the front edge of the step. The top row is gold.
			local seatCF = facing * CFrame.new(0, height + 0.3, -(st.rowDepth / 2 - 0.8))
			block(
				stadium,
				"Seat",
				Vector3.new(chord - 0.6, 0.6, 1.2),
				seatCF,
				if row == st.rows - 1 then C.Gold else seatColor
			)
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
		-- A royal band on the plaza side of the wall, then gold trim on top.
		block(
			stadium,
			"WallBand",
			Vector3.new(wallChord, 1.6, 0.2),
			wallFacing * CFrame.new(0, wallHeight - 1.4, -0.7),
			C.Royal,
			trim()
		)
		block(
			stadium,
			"Trim",
			Vector3.new(wallChord, 0.8, 1.4),
			wallFacing * CFrame.new(0, wallHeight + 0.4, 0),
			C.Gold
		)

		-- Railing in front of the first row: a royal board with cheer text and a metal handrail.
		local railRadius = st.innerRadius - 0.5
		local railChord = 2 * railRadius * math.sin((a1 - a0) / 2) + 0.3
		local railCenter = st.center + dir * railRadius
		local railFacing =
			CFrame.lookAt(Vector3.new(railCenter.X, 0, railCenter.Z), Vector3.new(st.center.X, 0, st.center.Z))
		local rail =
			block(stadium, "Railing", Vector3.new(railChord, 1.4, 0.5), railFacing * CFrame.new(0, 0.7, 0), C.Royal)
		sign(rail, Enum.NormalId.Front, railTexts[seg % #railTexts + 1], C.Gold)
		block(
			stadium,
			"Handrail",
			Vector3.new(railChord, 0.3, 0.3),
			railFacing * CFrame.new(0, 2.3, 0),
			Color3.fromRGB(200, 204, 214),
			{ material = M.Metal, castShadow = false }
		)
		block(
			stadium,
			"RailPost",
			Vector3.new(0.25, 0.9, 0.25),
			railFacing * CFrame.new(railChord / 2 - 0.2, 1.85, 0),
			Color3.fromRGB(200, 204, 214),
			{ material = M.Metal, castShadow = false }
		)
	end

	-- Light towers: two at the ends of the arc and two taller ones behind the wall.
	local function lightTower(angleDeg: number, radius: number, mastHeight: number)
		local angle = math.rad(angleDeg)
		local dir = Vector3.new(math.sin(angle), 0, -math.cos(angle))
		local base = st.center + dir * radius
		local tower = model(stadium, "LightTower")
		pillar(tower, "Mast", 1.6, mastHeight, base.X, 0, base.Z, Color3.fromRGB(190, 194, 204), M.Metal)
		standing(tower, "Footing", Vector3.new(3, 1, 3), base.X, 0, base.Z, P.Pavement, { material = M.Concrete })
		local headCF =
			CFrame.lookAt(Vector3.new(base.X, mastHeight + 2, base.Z), Vector3.new(st.center.X, 0, st.center.Z))
		local head = block(tower, "Lights", Vector3.new(9, 5.4, 0.8), headCF, P.Steel, { castShadow = false })
		for _, lx in { -2.9, 0, 2.9 } do
			for _, ly in { -1.3, 1.3 } do
				block(
					tower,
					"Lamp",
					Vector3.new(2.4, 2, 0.3),
					headCF * CFrame.new(lx, ly, -0.5),
					Color3.fromRGB(255, 252, 235),
					{ material = M.Neon, canCollide = false, castShadow = false }
				)
			end
		end
		local light = Instance.new("SpotLight")
		light.Brightness = 2
		light.Range = 60
		light.Angle = 70
		light.Face = Enum.NormalId.Front
		light.Shadows = false
		light.Parent = head
	end
	local endAngle = st.arcDegrees / 2 + 4
	local endRadius = st.innerRadius + st.rowDepth * st.rows - 2
	lightTower(-endAngle, endRadius, 40)
	lightTower(endAngle, endRadius, 40)
	lightTower(-28, endRadius + 11, 44)
	lightTower(28, endRadius + 11, 44)
end

---------------------------------------------------------------------------
-- Giant screen
---------------------------------------------------------------------------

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

	-- Thin gold neon trim round the screen's border (on the frame's front face).
	local w, h = s.size.X, s.size.Y
	for _, spec in
		{
			{ Vector3.new(w + 2, 0.45, 0.2), Vector3.new(0, h / 2 + 0.75, 0) },
			{ Vector3.new(w + 2, 0.45, 0.2), Vector3.new(0, -h / 2 - 0.75, 0) },
			{ Vector3.new(0.45, h + 1, 0.2), Vector3.new(w / 2 + 0.75, 0, 0) },
			{ Vector3.new(0.45, h + 1, 0.2), Vector3.new(-w / 2 - 0.75, 0, 0) },
		}
	do
		block(screenModel, "Trim", spec[1], facing * CFrame.new(spec[2].X, spec[2].Y, -0.85), C.Gold, trim(M.Neon))
	end
	-- Header board above the screen.
	local header = block(
		screenModel,
		"Header",
		Vector3.new(26, 3.6, 1),
		facing * CFrame.new(0, h / 2 + 1 + 1.8, 0),
		C.Royal,
		{ castShadow = false }
	)
	sign(header, Enum.NormalId.Front, "HERO ARENA", C.Gold)
	-- Speaker boxes on the legs.
	for _, dx in { -s.size.X / 3, s.size.X / 3 } do
		block(
			screenModel,
			"Speaker",
			Vector3.new(3.4, 4.4, 2.4),
			CFrame.new(pos.X + dx, pos.Y - h / 2 - 4, pos.Z + 1.2),
			C.Dark,
			{ castShadow = false }
		)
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

---------------------------------------------------------------------------
-- Ferris wheel (unchanged: WorldFX and Decor depend on its parts)
---------------------------------------------------------------------------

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
			material = M.Neon,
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
		block(cart, "Rod", Vector3.new(0.3, 2, 0.3), CFrame.new(hang + Vector3.new(0, -1, 0)), C.Dark, {
			castShadow = false,
		})
		block(cart, "Roof", Vector3.new(3.4, 0.4, 2.8), CFrame.new(hang + Vector3.new(0, -1.2, 0)), color, {
			castShadow = false,
		})
		block(cart, "Cup", Vector3.new(3, 2.2, 2.6), CFrame.new(hang + Vector3.new(0, -2.5, 0)), color, {
			castShadow = false,
		})
		cart.WorldPivot = CFrame.new(hang)
	end
end

---------------------------------------------------------------------------
-- Path to the gym
---------------------------------------------------------------------------

local function buildPath(world: Instance)
	local p = Layout.Path
	local pathModel = model(world, "PathToGym")
	local length = p.to.X - p.from.X
	local midX = (p.from.X + p.to.X) / 2
	block(
		pathModel,
		"Path",
		Vector3.new(length, FLOOR, p.width),
		CFrame.new(midX, FLOOR / 2, 0),
		P.Terracotta,
		{ material = M.Brick, castShadow = false }
	)
	-- A cream centre strip and low edging stones on both sides.
	slab(pathModel, "PathStrip", length, 3, midX, FLOOR + 0.03, 0, 0.06, P.Cream, {
		material = M.Pavement,
		castShadow = false,
	})
	for _, side in { -1, 1 } do
		block(
			pathModel,
			"PathEdge",
			Vector3.new(length, 0.45, 0.8),
			CFrame.new(midX, 0.225, side * (p.width / 2 + 0.4)),
			P.CurbStone,
			{ material = M.Concrete }
		)
	end
	local arrow =
		standing(pathModel, "GymSign", Vector3.new(10, 2.5, 0.4), p.from.X + 4, FLOOR + 5, p.width / 2 + 1.5, C.Royal)
	arrow.CFrame = arrow.CFrame * CFrame.Angles(0, math.rad(90), 0)
	sign(arrow, Enum.NormalId.Front, "SCHOOL GYM", C.White)
	sign(arrow, Enum.NormalId.Back, "TOWN PLAZA", C.White)
	standing(pathModel, "GymSignPost", Vector3.new(0.5, 5, 0.5), p.from.X + 4, FLOOR, p.width / 2 + 1.5, C.White)
end

---------------------------------------------------------------------------
-- School gym
---------------------------------------------------------------------------

local function buildGym(world: Instance)
	local g = Layout.Gym
	local gym = model(world, "SchoolGym")
	local cx, cz = g.center.X, g.center.Z
	local w, h, d = g.size.X, g.size.Y, g.size.Z
	local x0, x1 = cx - w / 2, cx + w / 2
	local z0, z1 = cz - d / 2, cz + d / 2
	local wallColor = Color3.fromRGB(246, 238, 220)
	local roofColor = Color3.fromRGB(196, 72, 60)
	-- Walls and roof don't cast shadows, so the inside stays bright for filming.
	local noShadow: BlockOptions = { castShadow = false }
	-- Gym accent: red, with royal blue and gold for the home team.

	-- Floor: light maple planks.
	block(gym, "Floor", Vector3.new(w, FLOOR, d), CFrame.new(cx, FLOOR / 2, cz), P.Maple, { material = M.WoodPlanks })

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
				material = M.Glass,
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

	-- Outside: a brick base course round the building, a white band above it,
	-- and the roof with a red edge.
	local exterior = model(gym, "Exterior")
	local brickH = 7
	for _, spec in
		{
			{ Vector3.new(w + 4.6, brickH, 0.3), Vector3.new(cx, brickH / 2, z0 - 2.15) },
			{ Vector3.new(w + 4.6, brickH, 0.3), Vector3.new(cx, brickH / 2, z1 + 2.15) },
			{ Vector3.new(0.3, brickH, d + 4.6), Vector3.new(x1 + 2.15, brickH / 2, cz) },
			{
				Vector3.new(0.3, brickH, sideLength + 2.3),
				Vector3.new(x0 - 2.15, brickH / 2, z0 - 2.3 + (sideLength + 2.3) / 2),
			},
			{
				Vector3.new(0.3, brickH, sideLength + 2.3),
				Vector3.new(x0 - 2.15, brickH / 2, z1 + 2.3 - (sideLength + 2.3) / 2),
			},
		}
	do
		block(exterior, "BrickBase", spec[1], CFrame.new(spec[2]), P.Brick, { material = M.Brick, castShadow = false })
		local bandSize = Vector3.new(spec[1].X + 0.2, 0.8, spec[1].Z + 0.2)
		block(exterior, "Band", bandSize, CFrame.new(spec[2].X, brickH + 0.4, spec[2].Z), C.White, trim())
	end
	block(gym, "Roof", Vector3.new(w + 6, 1, d + 6), CFrame.new(cx, h + 0.5, cz), roofColor, noShadow)
	block(exterior, "RoofEdge", Vector3.new(w + 6.4, 1.2, d + 6.4), CFrame.new(cx, h + 1.4, cz), C.Red, noShadow)
	block(exterior, "RoofTop", Vector3.new(w + 5, 1.2, d + 5), CFrame.new(cx, h + 1.5, cz), wallColor, noShadow)
	-- Door frame and an entrance canopy on two posts.
	local frameColor = C.Royal
	for _, side in { -1, 1 } do
		block(
			exterior,
			"DoorFrame",
			Vector3.new(0.6, g.doorHeight, 1),
			CFrame.new(x0 - 2.3, g.doorHeight / 2, cz + side * (doorHalf + 0.5)),
			frameColor,
			trim()
		)
	end
	block(
		exterior,
		"DoorFrame",
		Vector3.new(0.6, 1, g.doorWidth + 2),
		CFrame.new(x0 - 2.3, g.doorHeight + 0.5, cz),
		frameColor,
		trim()
	)
	local canopyDepth = 7
	block(
		exterior,
		"Canopy",
		Vector3.new(canopyDepth, 0.6, g.doorWidth + 6),
		CFrame.new(x0 - 2 - canopyDepth / 2, g.doorHeight + 1.3, cz),
		C.Red,
		{ castShadow = true }
	)
	for _, side in { -1, 1 } do
		pillar(
			exterior,
			"CanopyPost",
			0.7,
			g.doorHeight + 1,
			x0 - 2 - canopyDepth + 0.8,
			0,
			cz + side * (g.doorWidth / 2 + 2.2),
			C.White,
			M.Metal
		)
	end

	-- Sign above the door, outside (above the canopy).
	local gymSign =
		block(gym, "GymSign", Vector3.new(0.6, 4, 26), CFrame.new(x0 - 2.4, g.doorHeight + 4, cz), C.Royal, noShadow)
	sign(gymSign, Enum.NormalId.Left, "BRIGHTVILLE SCHOOL GYM", C.White)

	-- Inside: a white ceiling, steel trusses and two rows of bright ceiling lamps.
	local inside = model(gym, "Interior")
	block(inside, "Ceiling", Vector3.new(w, 0.2, d), CFrame.new(cx, h - 0.1, cz), C.White, trim())
	for i = -2, 2 do
		block(
			inside,
			"Truss",
			Vector3.new(0.8, 1.6, d),
			CFrame.new(cx + i * 15, h - 1.2, cz),
			Color3.fromRGB(150, 156, 170),
			{ material = M.Metal, castShadow = false, canCollide = false }
		)
	end
	for _, lz in { cz - 7, cz + 13 } do
		for _, dx in { -24, 0, 24 } do
			local lx = cx + dx
			block(inside, "LampHousing", Vector3.new(5.6, 0.5, 2.8), CFrame.new(lx, h - 2.75, lz), P.Steel, trim())
			for _, hx in { -2, 2 } do
				block(
					inside,
					"LampHanger",
					Vector3.new(0.2, 2.4, 0.2),
					CFrame.new(lx + hx, h - 1.3, lz),
					P.Steel,
					trim()
				)
			end
			local lampPart = block(
				inside,
				"CeilingLamp",
				Vector3.new(5, 0.3, 2.2),
				CFrame.new(lx, h - 3.1, lz),
				Color3.fromRGB(255, 250, 232),
				trim(M.Neon)
			)
			local light = Instance.new("SurfaceLight")
			light.Face = Enum.NormalId.Bottom
			light.Brightness = 1.6
			light.Range = 32
			light.Angle = 120
			light.Shadows = false
			light.Parent = lampPart
		end
	end

	-- Blue wall pads round the floor (not behind the bleachers).
	local padH = 4
	local padY = FLOOR + padH / 2
	block(
		inside,
		"WallPad",
		Vector3.new(w, padH, 0.5),
		CFrame.new(cx, padY, z1 - 0.25),
		C.Royal,
		{ material = M.Fabric }
	)
	block(
		inside,
		"WallPad",
		Vector3.new(0.5, padH, d),
		CFrame.new(x1 - 0.25, padY, cz),
		C.Royal,
		{ material = M.Fabric }
	)
	for _, side in { -1, 1 } do
		local zc = cz + side * (doorHalf + sideLength / 2)
		block(
			inside,
			"WallPad",
			Vector3.new(0.5, padH, sideLength),
			CFrame.new(x0 + 0.25, padY, zc),
			C.Royal,
			{ material = M.Fabric }
		)
	end
	-- A red stripe on the walls above the pads.
	block(inside, "WallStripe", Vector3.new(w, 1, 0.2), CFrame.new(cx, FLOOR + 6, z1 - 0.1), C.Red, trim())
	block(inside, "WallStripe", Vector3.new(0.2, 1, d), CFrame.new(x1 - 0.1, FLOOR + 6, cz), C.Red, trim())

	-- Court paint.
	local lineColor = C.White
	local lineY = FLOOR + 0.01
	-- The court sits between the bleachers (north) and the south wall.
	local courtMinZ, courtMaxZ = z0 + 17, z1 - 4
	local courtMidZ = (courtMinZ + courtMaxZ) / 2
	local courtLength = courtMaxZ - courtMinZ
	local court = model(gym, "Court")
	block(court, "LineSide1", Vector3.new(w - 8, 0.02, 0.4), CFrame.new(cx, lineY, courtMinZ), lineColor, trim())
	block(court, "LineSide2", Vector3.new(w - 8, 0.02, 0.4), CFrame.new(cx, lineY, courtMaxZ), lineColor, trim())
	block(
		court,
		"LineEnd1",
		Vector3.new(0.4, 0.02, courtLength),
		CFrame.new(x0 + 4, lineY, courtMidZ),
		lineColor,
		trim()
	)
	block(
		court,
		"LineEnd2",
		Vector3.new(0.4, 0.02, courtLength),
		CFrame.new(x1 - 4, lineY, courtMidZ),
		lineColor,
		trim()
	)
	block(court, "LineCenter", Vector3.new(0.4, 0.02, courtLength), CFrame.new(cx, lineY, courtMidZ), lineColor, trim())
	block(
		court,
		"CenterCircle",
		Vector3.new(0.02, 12, 12),
		CFrame.new(cx, lineY, courtMidZ) * CFrame.Angles(0, 0, math.rad(90)),
		lineColor,
		{ shape = Enum.PartType.Cylinder, canCollide = false, castShadow = false }
	)
	block(
		court,
		"CenterCircleInner",
		Vector3.new(0.03, 11.2, 11.2),
		CFrame.new(cx, lineY + 0.005, courtMidZ) * CFrame.Angles(0, 0, math.rad(90)),
		C.Royal,
		{ shape = Enum.PartType.Cylinder, canCollide = false, castShadow = false }
	)
	disc(court, "CenterDot", 4, 0.04, cx, FLOOR + 0.036, courtMidZ, C.Gold, trim())
	-- Painted keys and free-throw circles at both ends. Heights stack upward:
	-- circle rim 0.212, circle fill 0.216, key border 0.222, key fill 0.228.
	local keyLen, keyWide = 14, 12
	for _, side in { -1, 1 } do
		local endX = if side < 0 then x0 + 4 else x1 - 4
		local keyMidX = endX - side * keyLen / 2
		local ftX = endX - side * keyLen
		disc(court, "FreeThrowRim", 8.6, 0.012, ftX, FLOOR + 0.012, courtMidZ, lineColor, trim())
		disc(court, "FreeThrowFill", 7.8, 0.016, ftX, FLOOR + 0.016, courtMidZ, C.Royal, trim())
		slab(
			court,
			"KeyBorder",
			keyLen + 0.4,
			keyWide + 0.8,
			keyMidX,
			FLOOR + 0.022,
			courtMidZ,
			0.022,
			lineColor,
			trim()
		)
		slab(
			court,
			"KeyFill",
			keyLen - 0.4,
			keyWide,
			keyMidX - side * 0.2,
			FLOOR + 0.028,
			courtMidZ,
			0.028,
			C.Red,
			trim()
		)
	end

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
			Color3.fromRGB(206, 208, 218),
			{ material = M.Concrete }
		)
		local seatCF = CFrame.lookAt(
			Vector3.new(cx, FLOOR + stepHeight + 0.25, z - 0.6),
			Vector3.new(cx, FLOOR + stepHeight + 0.25, z + 10)
		)
		block(bleachers, "Bench", Vector3.new(60, 0.5, 1.4), seatCF, if row % 2 == 0 then C.Royal else C.Gold)
		for f = 1, 22 do
			if rng:NextNumber() < 0.4 then
				fan(crowd, seatCF * CFrame.new(-30 + (f - 0.5) * (60 / 22), 0.25, 0.2), rng)
			end
		end
	end
	-- Sloped side panels at both ends of the bleachers (high side against the wall).
	local bleacherDepth = 3 * g.bleacherRows
	local bleacherTop = 1.6 * g.bleacherRows + 0.6
	for _, side in { -1, 1 } do
		block(
			bleachers,
			"SidePanel",
			Vector3.new(0.4, bleacherTop, bleacherDepth),
			CFrame.new(cx + side * 30.2, FLOOR + bleacherTop / 2, z0 + bleacherDepth / 2) * CFrame.Angles(0, math.pi, 0),
			C.Royal,
			{ className = "WedgePart" }
		)
	end

	-- Scoreboard hanging over the top row on two chains.
	local scoreboard = model(gym, "Scoreboard")
	local sb = g.scoreboard
	local boardCF = CFrame.lookAt(sb, sb + Vector3.new(0, 0, 1))
	local board = block(scoreboard, "Board", Vector3.new(16, 8, 1.2), boardCF, C.Dark, noShadow)
	block(scoreboard, "BoardTrim", Vector3.new(16.6, 0.5, 1.3), boardCF * CFrame.new(0, 4.2, 0), C.Red, trim())
	for _, dx in { -5, 5 } do
		local top = Vector3.new(sb.X + dx, h, sb.Z)
		beam(scoreboard, "Chain", Vector3.new(sb.X + dx, sb.Y + 4, sb.Z), top, 0.3, Color3.fromRGB(150, 150, 160), {
			material = M.Metal,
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
	pillar(ropeModel, "Rope", 0.7, h - 1, r.X, FLOOR + 0.5, r.Z, Color3.fromRGB(196, 160, 110), M.Fabric)
	for i = 1, 5 do
		block(
			ropeModel,
			"Knot",
			Vector3.new(1.1, 1.1, 1.1),
			CFrame.new(r.X, FLOOR + i * 5, r.Z),
			Color3.fromRGB(176, 140, 92),
			{
				shape = Enum.PartType.Ball,
				material = M.Fabric,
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

	-- Basketball hoops at both ends (high on the walls), lined up with the court.
	for _, side in { -1, 1 } do
		local hoop = model(gym, "Hoop")
		local face = if side < 0 then x0 else x1 -- inner face of the end wall
		local inward = -side
		local boardX = face + inward * 1.6
		block(
			hoop,
			"Bracket",
			Vector3.new(1.6, 0.6, 0.6),
			CFrame.new(face + inward * 0.8, 18, courtMidZ),
			C.Dark,
			noShadow
		)
		block(hoop, "Backboard", Vector3.new(0.4, 4, 7), CFrame.new(boardX, 18, courtMidZ), C.White, noShadow)
		block(
			hoop,
			"Square",
			Vector3.new(0.45, 1.8, 2.4),
			CFrame.new(boardX + inward * 0.05, 17.6, courtMidZ),
			C.Red,
			noShadow
		)
		local rimCenter = Vector3.new(boardX + inward * 1.6, 16, courtMidZ)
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

	-- Pennant banners on the north wall above the bleachers (clear of the scoreboard).
	local pennants = {
		{ dx = -30, text = "BOLTS", color = C.Royal, textColor = C.Gold },
		{ dx = -19, text = "CHAMPS", color = C.Red, textColor = C.White },
		{ dx = 19, text = "HEROES", color = C.Red, textColor = C.White },
		{ dx = 30, text = "STARS", color = C.Royal, textColor = C.Gold },
	}
	for _, pen in pennants do
		local bx = cx + pen.dx
		local bz = z0 + 0.15
		local rect = block(inside, "Pennant", Vector3.new(6, 6, 0.2), CFrame.new(bx, 23, bz), pen.color, trim())
		sign(rect, Enum.NormalId.Back, pen.text, pen.textColor)
		-- Pointed bottom: a triangle hanging from the banner's bottom edge (its tip points down).
		local tipFrame = CFrame.new(bx, 20, bz) * CFrame.Angles(0, 0, math.pi)
		for _, spec in Geometry.isoTriangle(tipFrame, 3, 2.5, 0.2) do
			block(inside, "PennantTip", spec.size, spec.cframe, pen.color, {
				className = spec.className,
				canCollide = false,
				castShadow = false,
			})
		end
		block(inside, "PennantRod", Vector3.new(6.8, 0.3, 0.3), CFrame.new(bx, 26.15, bz), P.Steel, trim())
	end
end

---------------------------------------------------------------------------
-- Houses, shops and the skyline
---------------------------------------------------------------------------

-- Builds a gable roof (wall-coloured gable ends + two sloped roof slabs + a ridge cap)
-- on a box of width w (local X) and depth d (local Z) whose top is at `top` in `cf`.
local function gableRoof(m: Model, cf: CFrame, w: number, d: number, top: number, rh: number, wallColor, roofColor)
	-- Gable fill: two wedges whose high edge (local +Y,+Z) meets at the ridge.
	block(m, "Gable", Vector3.new(w, rh, d / 2), cf * CFrame.new(0, top + rh / 2, -d / 4), wallColor, {
		className = "WedgePart",
	})
	block(
		m,
		"Gable",
		Vector3.new(w, rh, d / 2),
		cf * CFrame.new(0, top + rh / 2, d / 4) * CFrame.Angles(0, math.pi, 0),
		wallColor,
		{ className = "WedgePart" }
	)
	-- Roof slabs lying on the two slopes, overhanging the eaves and the gable ends.
	local t, overhang = 0.6, 1.4
	local half = d / 2
	local len = math.sqrt(rh * rh + half * half)
	for _, s in { -1, 1 } do
		-- In (y, z): eave at (top, s*half), ridge at (top + rh, 0).
		local uy, uz = rh / len, -s * half / len -- unit vector eave -> ridge
		local ny, nz = half / len, s * rh / len -- outward normal
		local midY, midZ = top + rh / 2, s * half / 2
		local cy = midY - uy * overhang / 2 + ny * t / 2
		local cz = midZ - uz * overhang / 2 + nz * t / 2
		local rel = CFrame.fromMatrix(Vector3.new(0, cy, cz), Vector3.xAxis, Vector3.new(0, ny, nz))
		block(m, "Roof", Vector3.new(w + 2, t, len + overhang), cf * rel, roofColor)
	end
	block(m, "Ridge", Vector3.new(w + 2.2, 0.8, 1.4), cf * CFrame.new(0, top + rh + 0.55, 0), roofColor)
end

-- A framed window on the front face (local -Z) at (x, y). `faceZ` is the wall's local Z.
local function window(m: Model, cf: CFrame, x: number, y: number, faceZ: number, frameColor, shutterColor: Color3?)
	block(m, "WindowFrame", Vector3.new(3.4, 3.6, 0.3), cf * CFrame.new(x, y, faceZ - 0.1), frameColor, trim())
	block(m, "WindowGlass", Vector3.new(2.8, 3.0, 0.3), cf * CFrame.new(x, y, faceZ - 0.2), P.Glass, {
		material = M.Glass,
		reflectance = 0.1,
		canCollide = false,
		castShadow = false,
	})
	block(m, "WindowSill", Vector3.new(3.8, 0.3, 0.6), cf * CFrame.new(x, y - 1.95, faceZ - 0.3), frameColor, trim())
	if shutterColor then
		for _, s in { -1, 1 } do
			block(
				m,
				"Shutter",
				Vector3.new(0.9, 3.4, 0.15),
				cf * CFrame.new(x + s * 2.25, y, faceZ - 0.1),
				shutterColor,
				trim()
			)
		end
	end
end

-- A cute house. `cf` is the ground point under its centre; its front faces local -Z.
local function house(parent: Instance, cf: CFrame, rng: Random, wallColor: Color3, roofColor: Color3)
	local m = model(parent, "House")
	local w = rng:NextInteger(16, 20)
	local d = rng:NextInteger(12, 15)
	local floors = rng:NextInteger(1, 2)
	local hgt = floors * 7 + 1
	local base = 1 -- foundation height
	local top = base + hgt
	block(
		m,
		"Foundation",
		Vector3.new(w + 1, base, d + 1),
		cf * CFrame.new(0, base / 2, 0),
		Color3.fromRGB(176, 176, 186),
		{
			material = M.Concrete,
		}
	)
	block(m, "Body", Vector3.new(w, hgt, d), cf * CFrame.new(0, base + hgt / 2, 0), wallColor)
	for _, s in { -1, 1 } do
		block(
			m,
			"CornerTrim",
			Vector3.new(0.6, hgt, 0.6),
			cf * CFrame.new(s * w / 2, base + hgt / 2, -d / 2),
			C.White,
			trim()
		)
	end
	local rh = math.clamp(d * 0.4, 4.5, 6.5)
	gableRoof(m, cf, w, d, top, rh, wallColor, roofColor)
	if rng:NextNumber() < 0.6 then
		local chH = rh * 0.7 + 1.5
		block(
			m,
			"Chimney",
			Vector3.new(1.6, chH, 1.6),
			cf * CFrame.new(w / 4, top + rh * 0.3 + chH / 2, d / 4),
			P.Brick,
			{ material = M.Brick }
		)
	end
	-- Door with a frame, a step and a little awning.
	local front = -d / 2
	local doorColor = Color3.fromRGB(120, 78, 56)
	block(m, "DoorFrame", Vector3.new(3.6, 6.6, 0.3), cf * CFrame.new(0, base + 3.3, front - 0.1), C.White, trim())
	block(m, "Door", Vector3.new(2.8, 6, 0.3), cf * CFrame.new(0, base + 3, front - 0.2), doorColor)
	block(m, "DoorKnob", Vector3.new(0.4, 0.4, 0.4), cf * CFrame.new(0.9, base + 3, front - 0.45), C.Gold, {
		shape = Enum.PartType.Ball,
		canCollide = false,
		castShadow = false,
	})
	block(
		m,
		"DoorStep",
		Vector3.new(4.4, base, 1.6),
		cf * CFrame.new(0, base / 2, front - 1.3),
		Color3.fromRGB(196, 196, 204),
		{
			material = M.Concrete,
		}
	)
	block(m, "DoorAwning", Vector3.new(4.6, 0.9, 1.8), cf * CFrame.new(0, base + 7.1, front - 0.9), roofColor, {
		className = "WedgePart",
		canCollide = false,
	})
	-- Front windows: one each side of the door on every floor, plus one over the door upstairs.
	local shutter = roofColor
	for f = 0, floors - 1 do
		local y = base + 3.9 + f * 7
		for _, s in { -1, 1 } do
			window(m, cf, s * (w / 2 - 3.3), y, front, C.White, shutter)
		end
		if f > 0 then
			window(m, cf, 0, y, front, C.White, nil)
		end
	end
	-- One window on each side wall per floor.
	for _, s in { -1, 1 } do
		local sideCF = cf * CFrame.Angles(0, s * math.rad(90), 0)
		for f = 0, floors - 1 do
			window(m, sideCF, 0, base + 3.9 + f * 7, -w / 2, C.White, nil)
		end
	end
	return m, w, d
end

-- A shop: flat roof with a cornice, a big shop window, a striped awning and a name board.
local function shop(
	parent: Instance,
	cf: CFrame,
	w: number,
	wallColor: Color3,
	stripeA: Color3,
	stripeB: Color3,
	title: string
)
	local m = model(parent, "Shop")
	local d = 14
	local hgt = 15
	local base = 1
	local top = base + hgt
	local front = -d / 2
	block(
		m,
		"Foundation",
		Vector3.new(w + 1, base, d + 1),
		cf * CFrame.new(0, base / 2, 0),
		Color3.fromRGB(176, 176, 186),
		{
			material = M.Concrete,
		}
	)
	block(m, "Body", Vector3.new(w, hgt, d), cf * CFrame.new(0, base + hgt / 2, 0), wallColor)
	block(m, "Cornice", Vector3.new(w + 1, 1.2, d + 1), cf * CFrame.new(0, top + 0.6, 0), C.White)
	block(m, "Parapet", Vector3.new(w + 1.2, 0.5, d + 1.2), cf * CFrame.new(0, top + 1.45, 0), stripeA)
	-- Shop front: a dark frame with two display windows and a glass door.
	local sfH = 6.6
	block(
		m,
		"ShopFront",
		Vector3.new(w - 1.5, sfH, 0.3),
		cf * CFrame.new(0, base + sfH / 2, front - 0.1),
		C.Dark,
		trim()
	)
	local paneW = (w - 1.5 - 4.4) / 2 - 0.8
	for _, s in { -1, 1 } do
		block(
			m,
			"DisplayWindow",
			Vector3.new(paneW, 4.6, 0.3),
			cf * CFrame.new(s * (2.2 + 0.4 + paneW / 2), base + 3.6, front - 0.2),
			P.Glass,
			{ material = M.Glass, reflectance = 0.1, canCollide = false, castShadow = false }
		)
	end
	block(m, "Door", Vector3.new(3.2, 5.8, 0.3), cf * CFrame.new(0, base + 2.9, front - 0.2), P.Glass, {
		material = M.Glass,
		reflectance = 0.1,
	})
	-- Striped awning: alternating sloped strips plus a short valance at the front.
	local stripes = math.max(4, math.floor(w / 2.6))
	local sw = (w - 1) / stripes
	local backY, frontY = base + sfH + 1.4, base + sfH - 0.2
	local backZ, frontZ = front, front - 3.2
	local dy, dz = frontY - backY, frontZ - backZ
	local len = math.sqrt(dy * dy + dz * dz)
	local dir = Vector3.new(0, dy, dz) / len
	for i = 1, stripes do
		local x = -(w - 1) / 2 + (i - 0.5) * sw
		local color = if i % 2 == 0 then stripeB else stripeA
		local mid = Vector3.new(x, (backY + frontY) / 2, (backZ + frontZ) / 2)
		block(m, "Awning", Vector3.new(sw + 0.02, 0.2, len), cf * CFrame.lookAt(mid, mid + dir), color, {
			material = M.Fabric,
			canCollide = false,
		})
		block(m, "Valance", Vector3.new(sw + 0.02, 0.8, 0.12), cf * CFrame.new(x, frontY - 0.45, frontZ), color, {
			material = M.Fabric,
			canCollide = false,
			castShadow = false,
		})
	end
	-- Name board above the awning.
	local board = block(
		m,
		"NameBoard",
		Vector3.new(w - 3, 2.6, 0.4),
		cf * CFrame.new(0, base + sfH + 3, front - 0.25),
		C.White,
		trim()
	)
	sign(board, Enum.NormalId.Front, title, stripeA)
	-- Upstairs windows.
	for _, x in { -w / 3, 0, w / 3 } do
		window(m, cf, x, base + 12.2, front, C.White, nil)
	end
	return m, w, d
end

local function buildHouses(world: Instance)
	local houses = model(world, "Houses")
	local rng = Random.new(77)
	local wallColors = { P.Peach, P.Sky, P.Butter, P.Mint, P.Lilac, P.Cream }
	local roofColors = { C.Red, C.Royal, Color3.fromRGB(120, 90, 70), Color3.fromRGB(70, 150, 96), P.Terracotta }

	local function pick(list, i)
		return list[(i - 1) % #list + 1]
	end

	-- The south row faces the street (north). Houses at the ends, shops in the middle.
	local r = Layout.Road
	local rowZ = r.z + r.width / 2 + r.sidewalk + 12 -- front yards ~4 studs deep
	local walkTop = 0.4
	local frontPaths = model(houses, "FrontPaths")
	local shops = {
		[-45] = { "SUNNY SCOOPS", P.Coral, C.White, P.Cream },
		[-15] = { "BRIGHT BAKES", C.Royal, C.White, P.Butter },
		[15] = { "PIXEL TOYS", C.Red, C.Gold, P.Sky },
		[45] = { "BLOOM & CO", Color3.fromRGB(70, 150, 96), C.White, P.Peach },
	}
	local i = 0
	for x = -105, 105, 30 do
		i += 1
		local cf = CFrame.lookAt(Vector3.new(x, 0, rowZ), Vector3.new(x, 0, rowZ - 10))
		local d
		local info = shops[x]
		if info then
			_, _, d = shop(houses, cf, 24, info[4], info[2], info[3], info[1])
		else
			_, _, d = house(houses, cf, rng, pick(wallColors, i), pick(roofColors, i + 2))
		end
		-- A paved front path from the sidewalk to the door.
		local fromZ = r.z + r.width / 2 + r.sidewalk
		local toZ = rowZ - d / 2 - 0.5
		if toZ > fromZ then
			slab(frontPaths, "FrontPath", 3.6, toZ - fromZ, x, walkTop - 0.15, (fromZ + toZ) / 2, 0.25, P.Sand, {
				material = M.Pavement,
				castShadow = false,
			})
		end
	end

	-- A few behind the path, near the gym, facing the path.
	local k = 0
	for _, x in { 90, 120 } do
		for _, z in { 52, -48 } do
			k += 1
			house(
				houses,
				CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(x, 0, 0)),
				rng,
				pick(wallColors, k + 3),
				pick(roofColors, k)
			)
		end
	end
end

-- Taller, simpler blocks far behind the stadium: a town skyline for wide shots.
local function buildSkyline(world: Instance)
	local skyline = model(world, "Skyline")
	local colors = { P.Peach, P.Sky, P.Butter, P.Mint, P.Lilac, P.Cream, P.Coral }
	local specs = {
		-- x, z, width, height
		{ -152, -150, 24, 40 },
		{ -118, -172, 20, 56 },
		{ -84, -142, 22, 32 },
		{ -50, -162, 18, 46 },
		{ 50, -162, 20, 50 },
		{ 84, -144, 24, 34 },
		{ 118, -170, 20, 58 },
		{ 152, -150, 24, 42 },
	}
	for i, s in specs do
		local x, z, w, hgt = s[1], s[2], s[3], s[4]
		local d = 16
		local bm = model(skyline, "Tower")
		local color = colors[(i - 1) % #colors + 1]
		standing(bm, "Body", Vector3.new(w, hgt, d), x, 0, z, color, { canCollide = false })
		standing(bm, "RoofCap", Vector3.new(w + 1, 1.4, d + 1), x, hgt, z, C.White, { canCollide = false })
		-- Window bands on the face that looks at the town (+Z).
		for y = 6, hgt - 4, 6 do
			block(bm, "WindowBand", Vector3.new(w - 3, 2.4, 0.3), CFrame.new(x, y, z + d / 2 + 0.1), P.Glass, {
				material = M.Glass,
				reflectance = 0.15,
				canCollide = false,
				castShadow = false,
			})
		end
		if i % 3 == 0 then
			pillar(bm, "WaterTank", 5, 4, x + w / 4, hgt + 1.4, z, C.Red)
		end
	end
end

---------------------------------------------------------------------------
-- Lighting
---------------------------------------------------------------------------

-- Finds a child by class (and name, if given), or makes one.
local function getOrMake(className: string, name: string?): Instance
	local existing = if name then Lighting:FindFirstChild(name) else Lighting:FindFirstChildOfClass(className)
	if existing and existing:IsA(className) then
		return existing
	end
	local inst = Instance.new(className)
	if name then
		inst.Name = name
	end
	inst.Parent = Lighting
	return inst
end

-- Warm, sunny afternoon. Safe to call again at any time (it only sets values).
function WorldBuilder.applyLighting()
	-- Technology can only be set by Studio/plugins; the Rojo project sets it to
	-- Future. This pcall just covers places that were made without the project.
	pcall(function()
		(Lighting :: any).Technology = Enum.Technology.Future
	end)
	Lighting.ClockTime = 14.6
	Lighting.GeographicLatitude = 30
	Lighting.Brightness = 3
	Lighting.ExposureCompensation = 0.1
	Lighting.Ambient = Color3.fromRGB(104, 104, 120)
	Lighting.OutdoorAmbient = Color3.fromRGB(140, 140, 160)
	Lighting.ColorShift_Top = Color3.fromRGB(255, 236, 214)
	Lighting.ColorShift_Bottom = Color3.fromRGB(0, 0, 0)
	Lighting.GlobalShadows = true
	Lighting.ShadowSoftness = 0.25
	Lighting.EnvironmentDiffuseScale = 0.6
	Lighting.EnvironmentSpecularScale = 0.5

	-- Sky: Roblox's built-in sky (no asset ids), with a big soft sun.
	local sky = getOrMake("Sky") :: Sky
	sky.SunAngularSize = 14
	sky.MoonAngularSize = 10
	sky.StarCount = 3000
	sky.CelestialBodiesShown = true

	local atmosphere = getOrMake("Atmosphere") :: Atmosphere
	atmosphere.Density = 0.3
	atmosphere.Offset = 0.2
	atmosphere.Color = Color3.fromRGB(199, 222, 250)
	atmosphere.Decay = Color3.fromRGB(110, 150, 205)
	atmosphere.Glare = 0.3
	atmosphere.Haze = 1.2

	local cc = getOrMake("ColorCorrectionEffect", "HeroHQColor") :: ColorCorrectionEffect
	cc.Saturation = 0.15
	cc.Contrast = 0.1
	cc.Brightness = 0.02
	cc.TintColor = Color3.fromRGB(255, 250, 240)

	local bloom = getOrMake("BloomEffect", "HeroHQBloom") :: BloomEffect
	bloom.Intensity = 0.6
	bloom.Size = 26
	bloom.Threshold = 0.95

	local rays = getOrMake("SunRaysEffect", "HeroHQSunRays") :: SunRaysEffect
	rays.Intensity = 0.05
	rays.Spread = 0.7

	-- Slowly drifting 3D clouds, pushed by a light breeze.
	local terrain = workspace:FindFirstChildOfClass("Terrain")
	if terrain then
		local clouds = terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
		local c = clouds :: Clouds
		c.Cover = 0.55
		c.Density = 0.5
		c.Color = Color3.fromRGB(255, 255, 255)
		c.Parent = terrain
	end
	pcall(function()
		workspace.GlobalWind = Vector3.new(6, 0, 3)
	end)
end

---------------------------------------------------------------------------
-- Entry point
---------------------------------------------------------------------------

-- Builds Brightville unless it already exists. Returns the world model.
function WorldBuilder.build(): Model
	WorldBuilder.applyLighting()

	local existing = workspace:FindFirstChild(WORLD_NAME)
	if existing then
		return existing :: Model
	end

	local world = Instance.new("Model")
	world.Name = WORLD_NAME

	buildGroundAndSpawn(world)
	buildStreets(world)
	buildPlaza(world)
	buildStadium(world)
	buildScreen(world)
	buildFerrisWheel(world)
	buildPath(world)
	buildGym(world)
	buildHouses(world)
	buildSkyline(world)
	if WorldBuilder.LEGACY_DECOR then
		buildLegacyDecor(world)
	end

	-- Group the plaza props under one model for easy lookup by the client.
	local plaza = world:FindFirstChild("Plaza") :: Model
	for _, name in { "GiantScreen", "FerrisWheel", "StadiumEdge" } do
		local child = world:FindFirstChild(name)
		if child then
			child.Parent = plaza
		end
	end

	world.Parent = workspace
	return world
end

return WorldBuilder
