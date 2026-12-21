--[[
	Kit
	---
	Small furniture builders for the Sunny Boardwalk (benches, chairs, tables,
	lamps, trees, planters, umbrella tables, signs). All of them sit on a
	floor point given as a CFrame whose LookVector (-Z) is the "front" (the
	way you face when you sit). Everything is anchored and smooth (CityParts).

	Lights that should switch with the clock are tagged "NightLight"; bulbs
	that should turn Neon at night are tagged "NightGlow" (Boardwalk.init).
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local Kit = {}

Kit.Colors = {
	Coral = Color3.fromRGB(255, 120, 90),
	Peach = Color3.fromRGB(255, 196, 160),
	Mint = Color3.fromRGB(120, 220, 180),
	Sky = Color3.fromRGB(110, 190, 255),
	Butter = Color3.fromRGB(255, 226, 130),
	Lilac = Color3.fromRGB(190, 160, 240),
	Cream = Color3.fromRGB(255, 244, 222),
	Pink = Color3.fromRGB(255, 150, 196),
	Lime = Color3.fromRGB(150, 220, 80),
	Orange = Color3.fromRGB(255, 150, 60),
	Teal = Color3.fromRGB(40, 170, 170),
	Steel = Color3.fromRGB(70, 74, 90),
	Stone = Color3.fromRGB(210, 204, 192),
	DarkWood = Color3.fromRGB(150, 104, 64),
	Plank = Color3.fromRGB(196, 150, 100),
	Sand = Color3.fromRGB(240, 220, 170),
	Water = Color3.fromRGB(80, 180, 235),
	WarmLight = Color3.fromRGB(255, 214, 150),
	Leaf = C.Leaf,
	LeafLight = Color3.fromRGB(110, 196, 92),
	Trunk = C.Trunk,
	White = C.White,
	Dark = C.Dark,
	Gold = C.Gold,
	Red = C.Red,
	Royal = C.Royal,
	Wood = C.Wood,
	Paving = C.Paving,
}
local K = Kit.Colors

Kit.part = CityParts.part
Kit.trim = CityParts.trim

local SEAT_OPTS: CityParts.Options = { className = "Seat", canTouch = true, material = Enum.Material.SmoothPlastic }

-- A box placed in a local frame.
function Kit.box(
	parent: Instance,
	name: string,
	size: Vector3,
	frame: CFrame,
	x: number,
	y: number,
	z: number,
	color: Color3,
	options: CityParts.Options?
): BasePart
	return CityParts.part(parent, name, size, frame * CFrame.new(x, y, z), color, options)
end

-- A vertical cylinder in a local frame, bottom at local y.
function Kit.post(
	parent: Instance,
	name: string,
	diameter: number,
	height: number,
	frame: CFrame,
	x: number,
	y: number,
	z: number,
	color: Color3,
	options: CityParts.Options?
): BasePart
	local opts: CityParts.Options = table.clone(options or {})
	opts.shape = Enum.PartType.Cylinder
	return CityParts.part(
		parent,
		name,
		Vector3.new(height, diameter, diameter),
		frame * CFrame.new(x, y + height / 2, z) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		opts
	)
end

function Kit.ball(
	parent: Instance,
	name: string,
	diameter: number,
	pos: Vector3,
	color: Color3,
	options: CityParts.Options?
): BasePart
	local opts: CityParts.Options = table.clone(options or {})
	opts.shape = Enum.PartType.Ball
	return CityParts.part(parent, name, Vector3.one * diameter, CFrame.new(pos), color, opts)
end

-- A floor CFrame at (x, y, z) facing `dir` (a unit vector on the ground).
function Kit.facing(x: number, y: number, z: number, dir: Vector3): CFrame
	local p = Vector3.new(x, y, z)
	return CFrame.lookAt(p, p + dir)
end

Kit.NORTH = Vector3.new(0, 0, -1)
Kit.SOUTH = Vector3.new(0, 0, 1)
Kit.EAST = Vector3.new(1, 0, 0)
Kit.WEST = Vector3.new(-1, 0, 0)

-- Bench with a real Seat: two legs, a seat and a back (4 parts).
function Kit.bench(parent: Instance, cf: CFrame, color: Color3?): Model
	local m = CityParts.model(parent, "Bench")
	local wood = color or K.Wood
	for _, x in { -2, 2 } do
		Kit.box(m, "Leg", Vector3.new(0.5, 1.4, 1.4), cf, x, 0.7, 0, K.Steel)
	end
	local seatOpts = table.clone(SEAT_OPTS)
	seatOpts.material = Enum.Material.Wood
	Kit.box(m, "Seat", Vector3.new(5, 0.4, 1.6), cf, 0, 1.6, 0, wood, seatOpts)
	Kit.box(m, "Back", Vector3.new(5, 1.4, 0.3), cf, 0, 2.5, 0.75, wood, { material = Enum.Material.Wood })
	return m
end

-- Chair with a real Seat (3 parts).
function Kit.chair(parent: Instance, cf: CFrame, color: Color3): Model
	local m = CityParts.model(parent, "Chair")
	Kit.box(m, "Leg", Vector3.new(0.8, 1.4, 0.8), cf, 0, 0.7, 0, K.Steel)
	Kit.box(m, "Seat", Vector3.new(2, 0.4, 2), cf, 0, 1.6, 0, color, SEAT_OPTS)
	Kit.box(m, "Back", Vector3.new(2, 1.6, 0.3), cf, 0, 2.6, 0.85, color)
	return m
end

-- Bar stool with a real Seat (2 parts).
function Kit.stool(parent: Instance, cf: CFrame, color: Color3): Model
	local m = CityParts.model(parent, "Stool")
	Kit.post(m, "Post", 0.5, 1.6, cf, 0, 0, 0, K.Steel)
	Kit.box(m, "Seat", Vector3.new(1.6, 0.4, 1.6), cf, 0, 1.8, 0, color, SEAT_OPTS)
	return m
end

-- Round-ish table on a pedestal (2 parts). Top at y + 2.9.
function Kit.table(parent: Instance, cf: CFrame, color: Color3): Model
	local m = CityParts.model(parent, "Table")
	Kit.box(m, "Pedestal", Vector3.new(0.7, 2.6, 0.7), cf, 0, 1.3, 0, K.Steel)
	Kit.box(m, "Top", Vector3.new(3.4, 0.3, 3.4), cf, 0, 2.75, 0, color)
	return m
end

-- A table with two chairs facing it along the frame's X axis (8 parts).
function Kit.tableSet(parent: Instance, cf: CFrame, tableColor: Color3, chairColor: Color3): Model
	local m = CityParts.model(parent, "TableSet")
	Kit.table(m, cf, tableColor)
	for _, side in { -1, 1 } do
		local p = (cf * CFrame.new(side * 2.6, 0, 0)).Position
		Kit.chair(m, CFrame.lookAt(p, cf.Position), chairColor)
	end
	return m
end

-- Table, two chairs and a sun umbrella (10 parts).
function Kit.umbrellaSet(parent: Instance, cf: CFrame, canopy: Color3, chairColor: Color3): Model
	local m = Kit.tableSet(parent, cf, K.White, chairColor)
	m.Name = "UmbrellaTable"
	Kit.post(m, "UmbrellaPole", 0.3, 5.4, cf, 0, 2.9, 0, K.White, Kit.trim())
	CityParts.part(
		m,
		"UmbrellaCanopy",
		Vector3.new(0.6, 7, 7),
		cf * CFrame.new(0, 8.6, 0) * CFrame.Angles(0, 0, math.rad(90)),
		canopy,
		{ shape = Enum.PartType.Cylinder, canCollide = false }
	)
	return m
end

-- Street lamp (5 parts). The lantern hangs toward the frame's front (-Z).
function Kit.lamp(parent: Instance, cf: CFrame, accent: Color3?): Model
	local m = CityParts.model(parent, "Lamp")
	Kit.box(m, "Base", Vector3.new(1.4, 0.6, 1.4), cf, 0, 0.3, 0, K.Steel)
	Kit.post(m, "Post", 0.5, 10.4, cf, 0, 0.6, 0, K.Steel)
	Kit.box(m, "Arm", Vector3.new(0.3, 0.3, 2.4), cf, 0, 10.7, -1, accent or K.Gold, Kit.trim())
	Kit.box(m, "Lantern", Vector3.new(1.2, 0.5, 1.2), cf, 0, 10.35, -2, K.Steel, Kit.trim())
	local bulb = CityParts.part(
		m,
		"LampBulb",
		Vector3.one * 0.9,
		cf * CFrame.new(0, 9.7, -2),
		K.Cream,
		{ shape = Enum.PartType.Ball, canCollide = false, castShadow = false }
	)
	CollectionService:AddTag(bulb, "NightGlow")
	Kit.light(bulb, K.WarmLight, 1.3, 20, true)
	return m
end

-- A PointLight; night lights start off and are switched by Boardwalk.init.
function Kit.light(part: BasePart, color: Color3, brightness: number, range: number, night: boolean): PointLight
	local light = Instance.new("PointLight")
	light.Color = color
	light.Brightness = brightness
	light.Range = range
	light.Shadows = false
	light.Enabled = not night
	light.Parent = part
	if night then
		CollectionService:AddTag(light, "NightLight")
	end
	return light
end

-- A round tree (3 parts): solid trunk, two soft leaf balls.
function Kit.tree(parent: Instance, x: number, z: number, scale: number, leaf: Color3?): Model
	local m = CityParts.model(parent, "Tree")
	local frame = CFrame.new(x, 0, z)
	Kit.post(m, "Trunk", 1.4 * scale, 7 * scale, frame, 0, 0, 0, K.Trunk)
	Kit.ball(m, "Leaves", 8 * scale, Vector3.new(x, 8.5 * scale, z), leaf or K.Leaf, { canCollide = false })
	Kit.ball(
		m,
		"Leaves",
		5.5 * scale,
		Vector3.new(x + 1.6 * scale, 11 * scale, z + 0.8 * scale),
		K.LeafLight,
		{ canCollide = false, castShadow = false }
	)
	return m
end

-- A planter box with a bush and two flowers (5 parts). Bottom at baseY.
function Kit.planter(parent: Instance, x: number, baseY: number, z: number, box: Color3, flower: Color3): Model
	local m = CityParts.model(parent, "Planter")
	local frame = CFrame.new(x, baseY, z)
	Kit.box(m, "Box", Vector3.new(4, 1.6, 4), frame, 0, 0.8, 0, box)
	Kit.box(m, "Soil", Vector3.new(3.4, 0.2, 3.4), frame, 0, 1.6, 0, K.Trunk, Kit.trim())
	Kit.ball(m, "Bush", 3, Vector3.new(x, baseY + 2.8, z), K.Leaf, { canCollide = false })
	Kit.ball(m, "Flower", 1, Vector3.new(x + 1.2, baseY + 3.2, z - 0.6), flower, Kit.trim())
	Kit.ball(m, "Flower", 1, Vector3.new(x - 1, baseY + 3.5, z + 0.8), K.Butter, Kit.trim())
	return m
end

-- Bold one-line text on a face, with an outline so it reads on any colour.
function Kit.sign(part: BasePart, face: Enum.NormalId, text: string, color: Color3, stroke: Color3?): TextLabel
	local label = CityParts.sign(part, face, text, color)
	label.TextStrokeColor3 = stroke or K.Dark
	label.TextStrokeTransparency = 0.35
	return label
end

-- A two-line board: a heading and a body (used for menus and specials).
function Kit.board(part: BasePart, face: Enum.NormalId, heading: string, body: string, color: Color3): TextLabel
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0
	gui.Parent = part
	local head = Instance.new("TextLabel")
	head.Name = "Heading"
	head.Size = UDim2.fromScale(0.92, 0.4)
	head.Position = UDim2.fromScale(0.04, 0.05)
	head.BackgroundTransparency = 1
	head.Font = Enum.Font.FredokaOne
	head.TextScaled = true
	head.TextColor3 = K.Butter
	head.Text = heading
	head.Parent = gui
	local label = Instance.new("TextLabel")
	label.Name = "Body"
	label.Size = UDim2.fromScale(0.92, 0.45)
	label.Position = UDim2.fromScale(0.04, 0.5)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.TextColor3 = color
	label.Text = body
	label.Parent = gui
	return label
end

return Kit
