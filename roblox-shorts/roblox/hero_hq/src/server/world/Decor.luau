--[[
	Decor
	-----
	The "cool things" layer of Brightville: trees, bushes, flower beds, street
	lamps, string lights, bunting, market stalls, food carts, benches, bins,
	planters, balloons, a swing set, bean bags, fountain spray, butterflies,
	birds, sparkles, confetti, swaying flags, neon trim on the Ferris wheel stand
	and a big photo-spot statue. Everything is built from parts in code. No
	asset ids, no real brands, no real people.

	Usage (from the server, AFTER WorldBuilder.build() so overlap checks work):

	    require(script.Parent.world.Decor).init()

	Decor.init() skips the work if workspace.BrightvilleDecor already exists,
	so it can be baked in Studio Edit mode like the WorldBuilder.

	Placement is data-driven: edit the PLACEMENTS table at the bottom. Each
	entry is checked before it is built, and skipped with a warning if it would
	overlap a road, a building, the stadium, the screen, the kiosk, the spawn,
	an NPC spot or another decor item. Every builder is also exposed as
	Decor.builders.<kind>(parent, cframe, rng, placement) for reuse.

	Lamps are tagged "StreetLamp" (CollectionService). Their PointLights switch
	on at night (Lighting.ClockTime) by themselves.
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Layout = require(ReplicatedStorage.Shared.Layout)
local Geometry = require(ReplicatedStorage.Shared.Geometry)

local C = Layout.Colors
local Decor = {}

local ROOT_NAME = "BrightvilleDecor"
local LAMP_TAG = "StreetLamp"
local SEED = 4242

-- When true, an entry that overlaps something is skipped (with a warning).
-- Set to false to build everything anyway (handy while moving things around).
Decor.STRICT = true
-- Extra space kept around every important spot (studs).
Decor.MARGIN = 2

---------------------------------------------------------------------------
-- Palette (bright, warm, kid-safe)
---------------------------------------------------------------------------

local P = {
	Pink = Color3.fromRGB(255, 150, 196),
	Blossom = Color3.fromRGB(255, 184, 214),
	Orange = Color3.fromRGB(255, 150, 60),
	Lime = Color3.fromRGB(150, 220, 80),
	Mint = Color3.fromRGB(120, 220, 180),
	Sky = Color3.fromRGB(110, 190, 255),
	Purple = Color3.fromRGB(170, 120, 230),
	Cream = Color3.fromRGB(255, 244, 214),
	WarmLight = Color3.fromRGB(255, 226, 170),
	Soil = Color3.fromRGB(110, 78, 56),
	Pine = Color3.fromRGB(46, 140, 84),
	Steel = Color3.fromRGB(70, 74, 90),
}

local FLOWER_COLORS = { C.Red, C.Gold, P.Pink, P.Purple, C.White, P.Orange, P.Sky }
local BALLOON_COLORS = { C.Red, C.Gold, C.Royal, P.Pink, P.Lime, P.Purple, P.Orange, P.Sky }
local BULB_COLORS = { P.WarmLight, C.Gold, P.Pink, P.Sky, P.Lime, P.Orange }

---------------------------------------------------------------------------
-- Types
---------------------------------------------------------------------------

export type Placement = {
	kind: string, -- builder name (see Decor.builders)
	at: Vector3?, -- ground point (Y is ignored; the ground is found by raycast)
	faceTo: Vector3?, -- point the item's front looks at (optional)
	yaw: number?, -- or a fixed rotation in degrees (0 = front faces north / -Z)
	style: string?, -- variant name (trees, planters, carts...)
	scale: number?,
	name: string?, -- sign text for stalls / carts
	from: Vector3?, -- for string lights and bunting (ground points of the poles)
	to: Vector3?,
	height: number?, -- pole height for string lights and bunting
	sag: number?,
	count: number?,
	radius: number?,
	offset: number?, -- streetRow: distance from the street's centre line
	spacing: number?, -- streetRow: distance between items on one side
	pattern: { string }?, -- streetRow: kinds to cycle through
}

type BlockOptions = {
	material: Enum.Material?,
	shape: Enum.PartType?,
	className: string?,
	transparency: number?,
	castShadow: boolean?,
	collide: boolean?, -- default false (small decor); true for trunks, posts, seats...
}

type Builder = (parent: Instance, cf: CFrame, rng: Random, p: Placement) -> Instance

---------------------------------------------------------------------------
-- Small helpers
---------------------------------------------------------------------------

local partCount = 0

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
	part.CanCollide = opts.collide == true
	-- Seats need touch to work; everything else skips touch events (cheaper).
	part.CanTouch = part:IsA("Seat")
	part.Parent = parent
	partCount += 1
	return part
end

local function ball(
	parent: Instance,
	name: string,
	diameter: number,
	cframe: CFrame,
	color: Color3,
	options: BlockOptions?
)
	local opts: BlockOptions = options or {}
	opts.shape = Enum.PartType.Ball
	return block(parent, name, Vector3.new(diameter, diameter, diameter), cframe, color, opts)
end

-- A vertical cylinder whose bottom sits at `base` (a CFrame at ground level).
local function pillar(
	parent: Instance,
	name: string,
	diameter: number,
	height: number,
	base: CFrame,
	color: Color3,
	options: BlockOptions?
): BasePart
	local opts: BlockOptions = options or {}
	opts.shape = Enum.PartType.Cylinder
	return block(
		parent,
		name,
		Vector3.new(height, diameter, diameter),
		base * CFrame.new(0, height / 2, 0) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		opts
	)
end

-- A square-section rod between two world points.
local function rod(
	parent: Instance,
	name: string,
	from: Vector3,
	to: Vector3,
	thickness: number,
	color: Color3,
	options: BlockOptions?
): BasePart
	local length = (to - from).Magnitude
	return block(
		parent,
		name,
		Vector3.new(thickness, thickness, length),
		CFrame.lookAt((from + to) / 2, to),
		color,
		options
	)
end

local function model(parent: Instance, name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

local function folder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

local function fromSpecs(
	parent: Instance,
	name: string,
	specs: { Geometry.PartSpec },
	color: Color3,
	options: BlockOptions?
)
	local parts = {}
	for _, spec in specs do
		local opts: BlockOptions = table.clone(options or {})
		opts.className = spec.className
		opts.shape = spec.shape
		table.insert(parts, block(parent, name, spec.size, spec.cframe, color, opts))
	end
	return parts
end

-- Big bold text on one face of a part. Made-up names only.
local function sign(part: BasePart, face: Enum.NormalId, text: string, textColor: Color3, background: Color3?)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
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
	padding.PaddingLeft = UDim.new(0.05, 0)
	padding.PaddingRight = UDim.new(0.05, 0)
	padding.PaddingTop = UDim.new(0.1, 0)
	padding.PaddingBottom = UDim.new(0.1, 0)
	padding.Parent = label
	return label
end

local function attach(part: BasePart, worldPos: Vector3): Attachment
	local a = Instance.new("Attachment")
	a.Parent = part
	a.WorldPosition = worldPos
	return a
end

-- A thin "wire" or "string" (a Beam: costs no parts).
local function wire(a0: Attachment, a1: Attachment, color: Color3, width: number)
	local b = Instance.new("Beam")
	b.Attachment0 = a0
	b.Attachment1 = a1
	b.Color = ColorSequence.new(color)
	b.Width0 = width
	b.Width1 = width
	b.FaceCamera = true
	b.LightInfluence = 1
	b.Segments = 1
	b.Parent = a0.Parent
	return b
end

-- Picks a colour and nudges it a little, so rows of things don't look copy-pasted.
local function vary(color: Color3, rng: Random, amount: number): Color3
	local h, s, v = color:ToHSV()
	h = (h + rng:NextNumber(-amount, amount) * 0.15) % 1
	s = math.clamp(s + rng:NextNumber(-amount, amount), 0, 1)
	v = math.clamp(v + rng:NextNumber(-amount, amount), 0, 1)
	return Color3.fromHSV(h, s, v)
end

local function pick<T>(list: { T }, rng: Random): T
	return list[rng:NextInteger(1, #list)]
end

-- An invisible, non-interactive part that only carries an emitter or a light.
local function emitterHolder(parent: Instance, name: string, cf: CFrame, size: Vector3): BasePart
	return block(parent, name, size, cf, C.White, { transparency = 1, castShadow = false })
end

local function setQueryOff(part: BasePart)
	part.CanQuery = false
end

---------------------------------------------------------------------------
-- Animation (server, very light: looping tweens + one shared clock)
---------------------------------------------------------------------------

-- Gently moves a part between its current CFrame and `goal`, forever.
local function bob(part: BasePart, goal: CFrame, seconds: number, phase: number)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	local tween = TweenService:Create(part, info, { CFrame = goal })
	task.delay(phase, function()
		tween:Play()
	end)
end

type Flyer = {
	parts: { BasePart },
	center: Vector3,
	radius: number,
	speed: number,
	phase: number,
	bobHeight: number,
	flap: number,
	kind: string,
}

local flyers: { Flyer } = {}

-- One NumberValue tweened forever drives every butterfly and bird.
local function startFlyers(root: Instance)
	if #flyers == 0 then
		return
	end
	local clock = Instance.new("NumberValue")
	clock.Name = "FlyClock"
	clock.Parent = root
	local period = 3600
	local tween = TweenService:Create(
		clock,
		TweenInfo.new(period, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1),
		{ Value = period }
	)
	local lastUpdate = -1
	local allParts: { BasePart } = {}
	local cframes: { CFrame } = {}
	for _, f in flyers do
		for _, part in f.parts do
			table.insert(allParts, part)
		end
	end
	clock.Changed:Connect(function(t: number)
		if math.abs(t - lastUpdate) < 1 / 30 then
			return -- ~30 updates a second is plenty
		end
		lastUpdate = t
		table.clear(cframes)
		for _, f in flyers do
			local a = f.phase + t * f.speed
			local wobble = 1 + 0.15 * math.sin(a * 3)
			local pos = f.center
				+ Vector3.new(
					math.cos(a) * f.radius * wobble,
					math.sin(a * 2) * f.bobHeight,
					math.sin(a) * f.radius * wobble
				)
			local tangent = Vector3.new(-math.sin(a), 0, math.cos(a)) * math.sign(f.speed)
			local body = CFrame.lookAt(pos, pos + tangent)
			local wing = math.rad(f.flap) * math.sin(t * (if f.kind == "bird" then 9 else 22) + f.phase)
			local half = f.parts[2].Size.X / 2
			table.insert(cframes, body)
			table.insert(cframes, body * CFrame.Angles(0, 0, wing) * CFrame.new(-half, 0, 0))
			table.insert(cframes, body * CFrame.Angles(0, 0, -wing) * CFrame.new(half, 0, 0))
		end
		workspace:BulkMoveTo(allParts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
	end)
	tween:Play()
end

-- Lamps: their lights switch on at night.
type Lamp = { bulb: BasePart, light: Light }
local lamps: { Lamp } = {}

local function isNight(): boolean
	local t = Lighting.ClockTime
	return t >= 18 or t < 6.3
end

local function applyNight()
	local night = isNight()
	for _, lamp in lamps do
		lamp.light.Enabled = night
		lamp.bulb.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

---------------------------------------------------------------------------
-- Builders: nature
---------------------------------------------------------------------------

local builders: { [string]: Builder } = {}

-- Layered round tree: a trunk with a cluster of overlapping leaf balls.
local function roundTree(parent: Instance, cf: CFrame, rng: Random, p: Placement): Instance
	local m = model(parent, "RoundTree")
	local s = (p.scale or 1) * rng:NextNumber(0.85, 1.2)
	local leaf = vary(C.Leaf, rng, 0.08)
	local trunkH = 6 * s
	pillar(m, "Trunk", 1.3 * s, trunkH, cf, vary(C.Trunk, rng, 0.05), { collide = true })
	ball(m, "Leaves", 7 * s, cf * CFrame.new(0, trunkH + 1.5 * s, 0), leaf)
	for i = 1, 3 do
		local a = math.rad(i * 120 + rng:NextNumber(-25, 25))
		local r = 2.6 * s
		ball(
			m,
			"Leaves",
			rng:NextNumber(4, 5.2) * s,
			cf * CFrame.new(math.cos(a) * r, trunkH + rng:NextNumber(0.2, 1.6) * s, math.sin(a) * r),
			vary(leaf, rng, 0.06)
		)
	end
	ball(m, "LeavesTop", 4.4 * s, cf * CFrame.new(0.4 * s, trunkH + 4.4 * s, -0.3 * s), leaf:Lerp(P.Lime, 0.3))
	return m
end

-- Pine: stacked square tiers that turn as they go up (a cute low-poly fir).
local function pineTree(parent: Instance, cf: CFrame, rng: Random, p: Placement): Instance
	local m = model(parent, "PineTree")
	local s = (p.scale or 1) * rng:NextNumber(0.85, 1.25)
	local green = vary(P.Pine, rng, 0.06)
	local trunkH = 2.4 * s
	pillar(m, "Trunk", 1.1 * s, trunkH + 1, cf, vary(C.Trunk, rng, 0.05), { collide = true })
	local tiers = 4
	local y = trunkH
	local turn = rng:NextNumber(0, 90)
	for i = 0, tiers - 1 do
		local w = (6.4 - i * 1.4) * s
		local h = 1.9 * s
		block(
			m,
			"Tier",
			Vector3.new(w, h, w),
			cf * CFrame.new(0, y + h / 2, 0) * CFrame.Angles(0, math.rad(turn + i * 22.5), 0),
			green:Lerp(P.Lime, i * 0.08)
		)
		y += h * 0.85
	end
	block(
		m,
		"Tip",
		Vector3.new(0.9, 1.4, 0.9) * s,
		cf * CFrame.new(0, y + 0.6 * s, 0) * CFrame.Angles(0, math.rad(45), 0),
		green:Lerp(P.Lime, 0.4)
	)
	return m
end

-- Blossom tree: a forked trunk with pink puffs and a few drifting petals.
local function blossomTree(parent: Instance, cf: CFrame, rng: Random, p: Placement): Instance
	local m = model(parent, "BlossomTree")
	local s = (p.scale or 1) * rng:NextNumber(0.85, 1.15)
	local bark = Color3.fromRGB(110, 76, 66)
	local pink = vary(P.Blossom, rng, 0.05)
	local trunkH = 4.5 * s
	pillar(m, "Trunk", 1.2 * s, trunkH, cf, bark, { collide = true })
	local fork = (cf * CFrame.new(0, trunkH - 0.3, 0)).Position
	local tips = {}
	for i, a in { 0, 150, 260 } do
		local ang = math.rad(a + rng:NextNumber(-20, 20))
		local tip = (cf * CFrame.new(math.cos(ang) * 2.4 * s, trunkH + 2.6 * s, math.sin(ang) * 2.4 * s)).Position
		rod(m, "Branch", fork, tip, 0.7 * s, bark)
		tips[i] = tip
	end
	for _, tip in tips do
		ball(m, "Blossom", rng:NextNumber(4.2, 5.2) * s, CFrame.new(tip + Vector3.new(0, 0.8 * s, 0)), pink)
	end
	local crown = ball(m, "BlossomTop", 5 * s, cf * CFrame.new(0, trunkH + 4.4 * s, 0), pink:Lerp(C.White, 0.25))
	local petals = Instance.new("ParticleEmitter")
	petals.Name = "Petals"
	petals.Color = ColorSequence.new(P.Blossom, C.White)
	petals.Size = NumberSequence.new(0.25)
	petals.Lifetime = NumberRange.new(4, 6)
	petals.Rate = 1.5
	petals.Speed = NumberRange.new(0.5, 1.2)
	petals.SpreadAngle = Vector2.new(180, 180)
	petals.Acceleration = Vector3.new(0.4, -1.2, 0)
	petals.Drag = 0.6
	petals.RotSpeed = NumberRange.new(-90, 90)
	petals.Rotation = NumberRange.new(0, 360)
	petals.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(0.8, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	petals.LightInfluence = 0.6
	petals.Parent = crown
	return m
end

builders.tree = function(parent, cf, rng, p)
	local style = p.style or pick({ "round", "pine", "blossom" }, rng)
	if style == "pine" then
		return pineTree(parent, cf, rng, p)
	elseif style == "blossom" then
		return blossomTree(parent, cf, rng, p)
	end
	return roundTree(parent, cf, rng, p)
end

builders.bush = function(parent, cf, rng, p)
	local m = model(parent, "Bush")
	local s = (p.scale or 1) * rng:NextNumber(0.8, 1.2)
	local green = vary(C.Leaf, rng, 0.07)
	-- Balls are sunk a little into the ground so the bush sits, not floats.
	ball(m, "Leaves", 3.4 * s, cf * CFrame.new(0, 1.3 * s, 0), green, { material = Enum.Material.Grass })
	ball(m, "Leaves", 2.6 * s, cf * CFrame.new(1.5 * s, 0.9 * s, 0.4 * s), green:Lerp(P.Lime, 0.2), {
		material = Enum.Material.Grass,
	})
	ball(m, "Leaves", 2.4 * s, cf * CFrame.new(-1.4 * s, 0.85 * s, -0.3 * s), green:Lerp(P.Pine, 0.2), {
		material = Enum.Material.Grass,
	})
	if p.style == "flowering" or rng:NextNumber() < 0.4 then
		local bloom = pick(FLOWER_COLORS, rng)
		for i = 1, 3 do
			local a = math.rad(i * 120 + rng:NextNumber(-20, 20))
			ball(
				m,
				"Bloom",
				0.6,
				cf * CFrame.new(math.cos(a) * 1.5 * s, 2.3 * s, math.sin(a) * 1.4 * s),
				bloom,
				{ castShadow = false }
			)
		end
	end
	return m
end

builders.flowerBed = function(parent, cf, rng, p)
	local m = model(parent, "FlowerBed")
	local s = p.scale or 1
	local w, d = 6 * s, 3 * s
	local wood = C.Wood
	-- Wooden border (four boards), then a grassy top, then the flowers.
	block(m, "Board", Vector3.new(w, 0.9, 0.4), cf * CFrame.new(0, 0.45, -d / 2 + 0.2), wood, { collide = true })
	block(m, "Board", Vector3.new(w, 0.9, 0.4), cf * CFrame.new(0, 0.45, d / 2 - 0.2), wood, { collide = true })
	block(m, "Board", Vector3.new(0.4, 0.9, d - 0.8), cf * CFrame.new(-w / 2 + 0.2, 0.45, 0), wood, { collide = true })
	block(m, "Board", Vector3.new(0.4, 0.9, d - 0.8), cf * CFrame.new(w / 2 - 0.2, 0.45, 0), wood, { collide = true })
	block(m, "Soil", Vector3.new(w - 0.8, 0.7, d - 0.8), cf * CFrame.new(0, 0.35, 0), C.Leaf, {
		material = Enum.Material.Grass,
	})
	local cols = math.max(2, math.floor(w / 1.2))
	local rows = 2
	for r = 1, rows do
		for c = 1, cols do
			local x = -w / 2 + 0.4 + (c - 0.5) * ((w - 0.8) / cols) + rng:NextNumber(-0.15, 0.15)
			local z = -d / 2 + 0.4 + (r - 0.5) * ((d - 0.8) / rows)
			ball(
				m,
				"Flower",
				rng:NextNumber(0.6, 0.85),
				cf * CFrame.new(x, 0.7 + rng:NextNumber(0.25, 0.5), z),
				pick(FLOWER_COLORS, rng),
				{ castShadow = false }
			)
		end
	end
	return m
end

builders.planter = function(parent, cf, rng, p)
	local m = model(parent, "Planter")
	local s = p.scale or 1
	local w = 4 * s
	block(m, "Box", Vector3.new(w, 1.6, w), cf * CFrame.new(0, 0.8, 0), C.Wood, {
		material = Enum.Material.Wood,
		collide = true,
	})
	block(m, "Rim", Vector3.new(w + 0.4, 0.3, w + 0.4), cf * CFrame.new(0, 1.65, 0), C.White, { collide = true })
	block(m, "Grass", Vector3.new(w - 0.4, 0.2, w - 0.4), cf * CFrame.new(0, 1.85, 0), C.Leaf, {
		material = Enum.Material.Grass,
	})
	local top = cf * CFrame.new(0, 1.9, 0)
	if p.style == "tree" then
		roundTree(m, top, rng, { kind = "tree", scale = 0.55 * s })
	else
		ball(m, "Bush", 2.6 * s, top * CFrame.new(0, 0.9 * s, 0), vary(C.Leaf, rng, 0.06), {
			material = Enum.Material.Grass,
		})
	end
	for _, corner in { Vector3.new(1, 0, 1), Vector3.new(-1, 0, 1), Vector3.new(1, 0, -1), Vector3.new(-1, 0, -1) } do
		ball(
			m,
			"Flower",
			0.7,
			top * CFrame.new(corner * (w / 2 - 0.6) + Vector3.new(0, 0.3, 0)),
			pick(FLOWER_COLORS, rng),
			{
				castShadow = false,
			}
		)
	end
	return m
end

---------------------------------------------------------------------------
-- Builders: street furniture
---------------------------------------------------------------------------

-- Street lamp: a dark post, a little arm and a hanging lantern. Front = -Z.
builders.lamp = function(parent, cf, _rng, p)
	local m = model(parent, "StreetLamp")
	local h = 11 * (p.scale or 1)
	block(m, "Base", Vector3.new(1.4, 0.8, 1.4), cf * CFrame.new(0, 0.4, 0), P.Steel, { collide = true })
	pillar(m, "Post", 0.5, h, cf * CFrame.new(0, 0.8, 0), P.Steel, { collide = true })
	block(m, "Cap", Vector3.new(0.9, 0.4, 0.9), cf * CFrame.new(0, h + 1, 0), C.Gold)
	block(m, "Arm", Vector3.new(0.3, 0.3, 2.4), cf * CFrame.new(0, h + 0.4, -1.1), P.Steel)
	block(m, "Lantern", Vector3.new(1.3, 0.45, 1.3), cf * CFrame.new(0, h + 0.1, -2.1), P.Steel)
	local bulb = ball(m, "Bulb", 1, cf * CFrame.new(0, h - 0.5, -2.1), P.Cream, { castShadow = false })
	local light = Instance.new("PointLight")
	light.Brightness = 1.3
	light.Range = 18
	light.Color = P.WarmLight
	light.Shadows = false
	light.Parent = bulb
	table.insert(lamps, { bulb = bulb, light = light })
	CollectionService:AddTag(m, LAMP_TAG)
	return m
end

-- Bench with a real Seat. Front (where you sit facing) = -Z.
builders.bench = function(parent, cf, rng, p)
	local m = model(parent, "Bench")
	local wood = if p.style == "painted" then pick({ C.Red, C.Royal, P.Mint, C.Gold }, rng) else C.Wood
	block(m, "Seat", Vector3.new(5, 0.4, 1.6), cf * CFrame.new(0, 1.6, 0), wood, {
		className = "Seat",
		material = Enum.Material.Wood,
		collide = true,
	})
	block(
		m,
		"Back",
		Vector3.new(5, 1.4, 0.3),
		cf * CFrame.new(0, 2.6, 0.75) * CFrame.Angles(math.rad(-8), 0, 0),
		wood,
		{ material = Enum.Material.Wood, collide = true }
	)
	for _, x in { -2.1, 2.1 } do
		block(m, "Leg", Vector3.new(0.4, 1.4, 1.4), cf * CFrame.new(x, 0.7, 0), P.Steel, { collide = true })
		block(m, "Arm", Vector3.new(0.3, 0.3, 1.5), cf * CFrame.new(x * 1.12, 2.3, 0), P.Steel)
	end
	return m
end

builders.bin = function(parent, cf, rng, p)
	local m = model(parent, "TrashBin")
	local color = if p.style == "recycle" then C.Royal else pick({ P.Lime, C.Royal }, rng)
	pillar(m, "Body", 1.8, 2.6, cf, color)
	pillar(m, "Band", 1.9, 0.35, cf * CFrame.new(0, 1.7, 0), C.White)
	pillar(m, "Lid", 2, 0.3, cf * CFrame.new(0, 2.6, 0), P.Steel)
	return m
end

builders.balloons = function(parent, cf, rng, p)
	local m = model(parent, "Balloons")
	local weight = block(m, "Weight", Vector3.new(0.8, 0.6, 0.8), cf * CFrame.new(0, 0.3, 0), C.Gold)
	local tie = attach(weight, (cf * CFrame.new(0, 0.6, 0)).Position)
	local n = p.count or 5
	for i = 1, n do
		local a = math.rad(i * (360 / n) + rng:NextNumber(-15, 15))
		local r = rng:NextNumber(0.6, 1.3)
		local pos = cf * CFrame.new(math.cos(a) * r, rng:NextNumber(6.2, 8), math.sin(a) * r)
		local b = ball(m, "Balloon", 1.7, pos, pick(BALLOON_COLORS, rng), { castShadow = false })
		b.Reflectance = 0.08
		wire(attach(b, (pos * CFrame.new(0, -0.85, 0)).Position), tie, C.White, 0.05)
		bob(b, pos * CFrame.new(rng:NextNumber(-0.2, 0.2), 0.45, 0), rng:NextNumber(2.2, 3.2), rng:NextNumber(0, 2))
	end
	return m
end

-- A two-seat swing set (static; the seats are real Seats).
builders.swings = function(parent, cf, _rng, _p)
	local m = model(parent, "SwingSet")
	local h, half = 8, 5
	for _, x in { -half, half } do
		local top = (cf * CFrame.new(x, h, 0)).Position
		for _, z in { -2.2, 2.2 } do
			rod(m, "Leg", (cf * CFrame.new(x, 0, z)).Position, top, 0.5, C.Red, { collide = true })
		end
	end
	block(m, "TopBar", Vector3.new(half * 2 + 0.6, 0.5, 0.5), cf * CFrame.new(0, h, 0), C.Gold, { collide = true })
	for _, x in { -2.2, 2.2 } do
		block(m, "Seat", Vector3.new(2, 0.3, 1), cf * CFrame.new(x, 1.8, 0), C.Royal, {
			className = "Seat",
			collide = true,
		})
		for _, dx in { -0.85, 0.85 } do
			rod(
				m,
				"Chain",
				(cf * CFrame.new(x + dx, 1.95, 0)).Position,
				(cf * CFrame.new(x + dx, h - 0.25, 0)).Position,
				0.12,
				Color3.fromRGB(180, 180, 190)
			)
		end
	end
	return m
end

-- Bean bag: a squashy cushion with a hidden Seat on top. Front = -Z.
builders.beanBag = function(parent, cf, rng, p)
	local m = model(parent, "BeanBag")
	local color = if p.style
		then (P :: any)[p.style] or C.Red
		else pick({ C.Red, P.Purple, P.Orange, P.Sky, P.Pink }, rng)
	pillar(m, "Base", 3, 1, cf, color, { material = Enum.Material.Fabric, collide = true })
	ball(m, "Back", 2.4, cf * CFrame.new(0, 1.1, 0.7), color:Lerp(C.White, 0.1), { material = Enum.Material.Fabric })
	block(m, "Seat", Vector3.new(2, 0.3, 1.6), cf * CFrame.new(0, 1.15, -0.3), color, {
		className = "Seat",
		transparency = 1,
		collide = true,
	})
	return m
end

---------------------------------------------------------------------------
-- Builders: lights and bunting between two points
---------------------------------------------------------------------------

-- Points along a hanging rope (a parabola is a close match for a catenary at
-- this sag). Returns n+1 points from a to b, inclusive.
local function ropePoints(a: Vector3, b: Vector3, sag: number, n: number): { Vector3 }
	local pts = {}
	for i = 0, n do
		local t = i / n
		table.insert(pts, a:Lerp(b, t) - Vector3.new(0, sag * 4 * t * (1 - t), 0))
	end
	return pts
end

local function rope(parent: Instance, groundA: Vector3, groundB: Vector3, height: number): (BasePart, BasePart)
	local caps = {}
	for i, g in { groundA, groundB } do
		local base = CFrame.new(g)
		pillar(parent, "Pole", 0.4, height, base, C.White, { collide = true })
		caps[i] = ball(parent, "PoleTop", 0.8, base * CFrame.new(0, height + 0.2, 0), C.Gold)
	end
	return caps[1], caps[2]
end

-- `cf` is unused: string lights are placed by p.from / p.to.
builders.stringLights = function(parent, _cf, rng, p)
	local m = model(parent, "StringLights")
	local h = p.height or 10
	local from = p.from :: Vector3
	local to = p.to :: Vector3
	local capA, capB = rope(m, from, to, h)
	local a = from + Vector3.new(0, h, 0)
	local b = to + Vector3.new(0, h, 0)
	local n = math.max(4, math.floor((b - a).Magnitude / 2.4))
	local pts = ropePoints(a, b, p.sag or 2.5, n)
	local prev = attach(capA, a)
	local offset = rng:NextInteger(0, #BULB_COLORS)
	for i = 2, #pts - 1 do
		local bulb = ball(
			m,
			"Bulb",
			0.55,
			CFrame.new(pts[i] - Vector3.new(0, 0.3, 0)),
			BULB_COLORS[(i + offset) % #BULB_COLORS + 1],
			{
				material = Enum.Material.Neon,
				castShadow = false,
			}
		)
		setQueryOff(bulb)
		local at = attach(bulb, pts[i])
		wire(prev, at, Color3.fromRGB(60, 60, 70), 0.08)
		prev = at
	end
	wire(prev, attach(capB, b), Color3.fromRGB(60, 60, 70), 0.08)
	return m
end

builders.bunting = function(parent, _cf, rng, p)
	local m = model(parent, "Bunting")
	local h = p.height or 11
	local from = p.from :: Vector3
	local to = p.to :: Vector3
	local capA, capB = rope(m, from, to, h)
	local a = from + Vector3.new(0, h, 0)
	local b = to + Vector3.new(0, h, 0)
	local n = math.max(4, math.floor((b - a).Magnitude / 2))
	local pts = ropePoints(a, b, p.sag or 2, n)
	local flat = Vector3.new(b.X - a.X, 0, b.Z - a.Z).Unit
	local colors = { C.Red, C.Gold, C.Royal, P.Lime, P.Pink, P.Orange }
	local offset = rng:NextInteger(0, #colors)
	local prev = attach(capA, a)
	for i = 2, #pts - 1 do
		-- Frame: X along the rope (flat), Y pointing down, so the triangle hangs.
		local frame = CFrame.fromMatrix(pts[i], flat, Vector3.new(0, -1, 0))
		local parts =
			fromSpecs(m, "Flag", Geometry.isoTriangle(frame, 0.75, 1.5, 0.08), colors[(i + offset) % #colors + 1], {
				material = Enum.Material.Fabric,
				castShadow = false,
			})
		local at = attach(parts[1], pts[i])
		wire(prev, at, C.White, 0.07)
		prev = at
	end
	wire(prev, attach(capB, b), C.White, 0.07)
	return m
end

---------------------------------------------------------------------------
-- Builders: market stalls and carts (made-up names only)
---------------------------------------------------------------------------

local STALL_NAMES = { "SUNNY FRUIT", "BLOOP TOYS", "COMET COOKIES", "HERO HATS", "STARRY SWEETS" }

-- Market stall with a striped, sloped awning. Front (customer side) = -Z.
builders.stall = function(parent, cf, rng, p)
	local m = model(parent, "MarketStall")
	local stripeColors =
		pick({ { C.Red, C.White }, { C.Royal, C.White }, { P.Lime, C.White }, { P.Pink, C.White } }, rng)
	local w = 6
	block(m, "Counter", Vector3.new(w, 3, 2.4), cf * CFrame.new(0, 1.5, -0.8), stripeColors[1]:Lerp(C.White, 0.35), {
		material = Enum.Material.Wood,
		collide = true,
	})
	block(m, "CounterTop", Vector3.new(w + 0.4, 0.3, 2.8), cf * CFrame.new(0, 3.15, -0.8), C.Wood, {
		material = Enum.Material.Wood,
		collide = true,
	})
	-- Posts: shorter at the front so the awning slopes towards customers.
	local backY, frontY, backZ, frontZ = 8.4, 7.2, 2, -2.8
	for _, x in { -w / 2, w / 2 } do
		block(
			m,
			"Post",
			Vector3.new(0.4, frontY, 0.4),
			cf * CFrame.new(x, frontY / 2, -2.5),
			C.Wood,
			{ collide = true }
		)
		block(m, "Post", Vector3.new(0.4, backY, 0.4), cf * CFrame.new(x, backY / 2, 1.8), C.Wood, { collide = true })
	end
	local run, drop = backZ - frontZ, backY - frontY
	local length = math.sqrt(run * run + drop * drop)
	local tilt = -math.atan2(drop, run)
	local stripes = 6
	local sw = (w + 0.6) / stripes
	for i = 0, stripes - 1 do
		local x = -(w + 0.6) / 2 + sw * (i + 0.5)
		local color = stripeColors[i % 2 + 1]
		block(
			m,
			"Awning",
			Vector3.new(sw, 0.2, length),
			cf * CFrame.new(x, (backY + frontY) / 2 + 0.1, (backZ + frontZ) / 2) * CFrame.Angles(tilt, 0, 0),
			color,
			{ material = Enum.Material.Fabric }
		)
		-- Scalloped valance hanging off the front edge.
		block(m, "Valance", Vector3.new(sw - 0.1, 0.8, 0.12), cf * CFrame.new(x, frontY - 0.3, frontZ - 0.05), color, {
			material = Enum.Material.Fabric,
			castShadow = false,
		})
	end
	local name = p.name or pick(STALL_NAMES, rng)
	local front = block(m, "Sign", Vector3.new(w - 1, 1.2, 0.2), cf * CFrame.new(0, 2, -2.1), C.White)
	sign(front, Enum.NormalId.Front, name, stripeColors[1])
	local top =
		block(m, "TopSign", Vector3.new(w - 1, 1.4, 0.25), cf * CFrame.new(0, backY + 0.8, 1.8), stripeColors[1])
	sign(top, Enum.NormalId.Front, name, C.White)
	-- Goods on the counter: fruit, toys, treats.
	for i = 1, 5 do
		local x = -w / 2 + 0.6 + (i - 0.5) * ((w - 1.2) / 5)
		local d = rng:NextNumber(0.7, 0.95)
		ball(
			m,
			"Goods",
			d,
			cf * CFrame.new(x, 3.3 + d / 2, -0.8 + rng:NextNumber(-0.4, 0.4)),
			pick(FLOWER_COLORS, rng),
			{
				castShadow = false,
			}
		)
	end
	return m
end

local function cartBase(m: Model, cf: CFrame, bodyColor: Color3, trim: Color3)
	block(m, "Body", Vector3.new(4.2, 2.4, 2.2), cf * CFrame.new(0, 2, 0), bodyColor, { collide = true })
	block(m, "Trim", Vector3.new(4.4, 0.3, 2.4), cf * CFrame.new(0, 3.35, 0), trim, { collide = true })
	for _, x in { -1.4, 1.4 } do
		for _, z in { -1.15, 1.15 } do
			-- Cylinder axis turned to run along Z: the wheels sit on the cart's sides.
			block(
				m,
				"Wheel",
				Vector3.new(0.3, 1.4, 1.4),
				cf * CFrame.new(x, 0.7, z) * CFrame.Angles(0, math.rad(90), 0),
				P.Steel,
				{ shape = Enum.PartType.Cylinder }
			)
		end
	end
	rod(m, "Handle", (cf * CFrame.new(2.1, 2.6, 0)).Position, (cf * CFrame.new(3.2, 3.2, 0)).Position, 0.25, P.Steel)
end

builders.iceCreamCart = function(parent, cf, rng, p)
	local m = model(parent, "IceCreamCart")
	cartBase(m, cf, P.Cream, P.Pink)
	local s = block(m, "Sign", Vector3.new(3.8, 1.2, 0.15), cf * CFrame.new(0, 2.1, -1.18), C.White)
	sign(s, Enum.NormalId.Front, p.name or "FROSTY SCOOPS", P.Pink)
	-- Umbrella: a pole and eight tilted panels in two colours.
	pillar(m, "Pole", 0.25, 5, cf * CFrame.new(-1.3, 3.5, 0.6), C.White)
	local hub = cf * CFrame.new(-1.3, 8.4, 0.6)
	for k = 0, 7 do
		block(
			m,
			"Umbrella",
			Vector3.new(2, 0.15, 2.8),
			hub
				* CFrame.Angles(0, math.rad(k * 45), 0)
				* CFrame.new(0, -0.35, -1.35)
				* CFrame.Angles(math.rad(-15), 0, 0),
			if k % 2 == 0 then P.Pink else C.White,
			{ material = Enum.Material.Fabric, castShadow = k % 2 == 0 }
		)
	end
	ball(m, "Knob", 0.5, hub * CFrame.new(0, 0.1, 0), C.Gold)
	-- A giant cone with three scoops on the counter.
	block(
		m,
		"Cone",
		Vector3.new(0.9, 1.3, 0.9),
		cf * CFrame.new(1.2, 4.15, 0) * CFrame.Angles(0, math.rad(45), 0),
		C.Wood
	)
	for i, color in { P.Pink, P.Mint, P.Cream } do
		ball(m, "Scoop", 1.15 - i * 0.12, cf * CFrame.new(1.2, 4.6 + i * 0.75, 0), color, { castShadow = false })
	end
	ball(m, "Cherry", 0.4, cf * CFrame.new(1.2, 7.3, 0), C.Red, { castShadow = false })
	return m
end

builders.snackCart = function(parent, cf, rng, p)
	local m = model(parent, "SnackCart")
	cartBase(m, cf, C.Red, C.Gold)
	local s = block(m, "Sign", Vector3.new(3.8, 1.2, 0.15), cf * CFrame.new(0, 2.1, -1.18), C.Gold)
	sign(s, Enum.NormalId.Front, p.name or "POP & CRUNCH", C.Red)
	-- Glass case full of popcorn.
	block(m, "Case", Vector3.new(2.6, 2, 1.8), cf * CFrame.new(-0.5, 4.5, 0), C.White, {
		transparency = 0.6,
		castShadow = false,
	})
	for i = 1, 6 do
		ball(
			m,
			"Popcorn",
			0.75,
			cf * CFrame.new(-1.4 + ((i - 1) % 3) * 0.9, 3.9 + math.floor((i - 1) / 3) * 0.55, rng:NextNumber(-0.4, 0.4)),
			Color3.fromRGB(255, 240, 170),
			{ castShadow = false }
		)
	end
	-- Flat striped canopy on two poles.
	for _, x in { -1.9, 1.9 } do
		pillar(m, "Pole", 0.2, 3.6, cf * CFrame.new(x, 3.5, 0.9), C.White)
	end
	for i = 0, 3 do
		block(
			m,
			"Canopy",
			Vector3.new(1.2, 0.2, 2.8),
			cf * CFrame.new(-1.8 + i * 1.2, 7.2, 0.2),
			if i % 2 == 0 then C.Red else C.White,
			{ material = Enum.Material.Fabric }
		)
	end
	return m
end

---------------------------------------------------------------------------
-- Builders: effects and life
---------------------------------------------------------------------------

-- Fountain spray: a ring of arcing jets plus a central plume.
-- `cf` is the base of the fountain; p.radius is the water radius, p.height the water surface.
function Decor.fountainSpray(parent: Instance, position: Vector3, radius: number?, surface: number?): Instance
	local m = model(parent, "FountainSpray")
	local r = radius or 6
	local y = surface or 1.8
	local ring =
		emitterHolder(m, "RingJets", CFrame.new(position + Vector3.new(0, y, 0)), Vector3.new(r * 2, 0.1, r * 2))
	setQueryOff(ring)
	local jets = Instance.new("ParticleEmitter")
	jets.Name = "Jets"
	jets.Shape = Enum.ParticleEmitterShape.Cylinder
	jets.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	jets.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	jets.EmissionDirection = Enum.NormalId.Top
	jets.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	jets.Color = ColorSequence.new(Color3.fromRGB(220, 245, 255), C.Water)
	jets.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0.9) })
	jets.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
	jets.Lifetime = NumberRange.new(1.1, 1.4)
	jets.Rate = 70
	jets.Speed = NumberRange.new(11, 13)
	jets.SpreadAngle = Vector2.new(6, 6)
	jets.Acceleration = Vector3.new(0, -26, 0)
	jets.LightEmission = 0.3
	jets.Parent = ring
	local plume = emitterHolder(m, "Plume", CFrame.new(position + Vector3.new(0, y + 5.4, 0)), Vector3.new(1, 0.1, 1))
	setQueryOff(plume)
	local spray = jets:Clone()
	spray.Name = "Spray"
	spray.Shape = Enum.ParticleEmitterShape.Box
	spray.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	spray.Rate = 40
	spray.Speed = NumberRange.new(6, 9)
	spray.SpreadAngle = Vector2.new(35, 35)
	spray.Acceleration = Vector3.new(0, -18, 0)
	spray.Parent = plume
	return m
end

builders.fountainSpray = function(parent, cf, _rng, p)
	return Decor.fountainSpray(parent, cf.Position, p.radius, p.height)
end

-- Gentle sparkles floating around a point.
function Decor.sparkles(parent: Instance, position: Vector3, size: number?): Instance
	local holder = emitterHolder(parent, "Sparkles", CFrame.new(position), Vector3.one * (size or 4))
	setQueryOff(holder)
	local e = Instance.new("ParticleEmitter")
	e.Name = "Sparkles"
	e.Shape = Enum.ParticleEmitterShape.Box
	e.Color = ColorSequence.new(C.Gold, C.White)
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2),
		NumberSequenceKeypoint.new(0.5, 0.5),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Lifetime = NumberRange.new(1.2, 2)
	e.Rate = 8
	e.Speed = NumberRange.new(0.5, 1.5)
	e.SpreadAngle = Vector2.new(180, 180)
	e.LightEmission = 1
	e.Parent = holder
	return holder
end

-- Slow, colourful confetti drifting down from a point.
function Decor.confetti(parent: Instance, position: Vector3, size: number?): Instance
	local holder = emitterHolder(parent, "Confetti", CFrame.new(position), Vector3.new(size or 6, 0.2, size or 6))
	setQueryOff(holder)
	local e = Instance.new("ParticleEmitter")
	e.Name = "Confetti"
	e.Shape = Enum.ParticleEmitterShape.Box
	e.EmissionDirection = Enum.NormalId.Top
	e.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, C.Red),
		ColorSequenceKeypoint.new(0.25, C.Gold),
		ColorSequenceKeypoint.new(0.5, P.Lime),
		ColorSequenceKeypoint.new(0.75, C.Royal),
		ColorSequenceKeypoint.new(1, P.Pink),
	})
	e.Size = NumberSequence.new(0.3)
	e.Squash = NumberSequence.new(0.6)
	e.Lifetime = NumberRange.new(3, 4.5)
	e.Rate = 10
	e.Speed = NumberRange.new(3, 6)
	e.SpreadAngle = Vector2.new(40, 40)
	e.Acceleration = Vector3.new(0, -4, 0)
	e.Drag = 1
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-200, 200)
	e.Parent = holder
	return holder
end

builders.sparkles = function(parent, cf, _rng, p)
	return Decor.sparkles(parent, cf.Position + Vector3.new(0, p.height or 4, 0), p.radius)
end

builders.confetti = function(parent, cf, _rng, p)
	return Decor.confetti(parent, cf.Position + Vector3.new(0, p.height or 10, 0), p.radius)
end

-- Butterflies (low, near flowers) or birds (high, over the plaza) flying circles.
builders.flyers = function(parent, cf, rng, p)
	local f = folder(parent, "Flyers")
	local bird = p.style == "birds"
	local count = p.count or 3
	for i = 1, count do
		local color = if bird
			then pick({ C.White, P.Sky, C.Gold }, rng)
			else pick({ P.Orange, P.Pink, P.Sky, C.Gold, P.Purple }, rng)
		local center = cf.Position
			+ Vector3.new(
				rng:NextNumber(-2, 2),
				(p.height or (if bird then 32 else 4)) + rng:NextNumber(-1, 1),
				rng:NextNumber(-2, 2)
			)
		local start = CFrame.new(center)
		local bodySize = if bird then Vector3.new(0.6, 0.5, 1.5) else Vector3.new(0.2, 0.2, 0.7)
		local wingSize = if bird then Vector3.new(1.6, 0.1, 0.7) else Vector3.new(0.8, 0.05, 0.7)
		local body = block(
			f,
			if bird then "Bird" else "Butterfly",
			bodySize,
			start,
			if bird then C.White else C.Dark,
			{ castShadow = false }
		)
		local w1 = block(f, "Wing", wingSize, start, color, { castShadow = false })
		local w2 = block(f, "Wing", wingSize, start, color, { castShadow = false })
		for _, part in { body, w1, w2 } do
			setQueryOff(part)
		end
		table.insert(flyers, {
			parts = { body, w1, w2 },
			center = center,
			radius = (p.radius or (if bird then 30 else 4)) * rng:NextNumber(0.7, 1.2),
			speed = (if bird then 0.18 else 0.6)
				* rng:NextNumber(0.8, 1.2)
				* (if rng:NextNumber() < 0.5 then -1 else 1),
			phase = rng:NextNumber(0, math.pi * 2) + i,
			bobHeight = if bird then 2 else 0.8,
			flap = if bird then 25 else 55,
			kind = if bird then "bird" else "butterfly",
		})
	end
	return f
end

-- A flag on a pole that sways gently in the breeze. Flag flies to +X.
builders.flag = function(parent, cf, rng, p)
	local m = model(parent, "SwayFlag")
	local h = p.height or 14
	pillar(m, "Pole", 0.35, h, cf, C.White, { collide = true })
	ball(m, "Top", 0.7, cf * CFrame.new(0, h + 0.3, 0), C.Gold)
	local color = if p.style
		then (C :: any)[p.style] or (P :: any)[p.style] or C.Royal
		else pick({ C.Royal, C.Red, P.Lime, C.Gold }, rng)
	local hinge = cf * CFrame.new(0, h - 1.4, 0)
	local cloth = block(m, "Flag", Vector3.new(4, 2.6, 0.12), hinge * CFrame.new(2.2, 0, 0), color, {
		material = Enum.Material.Fabric,
	})
	local star = block(
		m,
		"Star",
		Vector3.new(1, 1, 0.14),
		hinge * CFrame.new(2.2, 0, 0) * CFrame.Angles(0, 0, math.rad(45)),
		C.White,
		{
			castShadow = false,
		}
	)
	local swing = math.rad(16)
	for _, part in { cloth, star } do
		local rel = hinge:ToObjectSpace(part.CFrame)
		part.CFrame = hinge * CFrame.Angles(0, -swing, 0) * rel
		bob(part, hinge * CFrame.Angles(0, swing, 0) * rel, rng:NextNumber(1.8, 2.4), 0)
	end
	return m
end

-- Thin neon trim on the Ferris wheel's A-frame legs and platform (separate
-- parts, the wheel builder is untouched). Reads Layout.Ferris.
builders.ferrisTrim = function(parent, _cf, _rng, p)
	local m = model(parent, "FerrisTrim")
	local f = Layout.Ferris
	local center = f.center
	local spread = p.radius or 16 -- matches WorldBuilder's leg spread (dx = +-16)
	local depth = 4 -- legs sit at dz = +-4
	local glow = { material = Enum.Material.Neon, castShadow = false }
	for _, dz in { -depth, depth } do
		local hub = center + Vector3.new(0, 0, dz)
		local out = Vector3.new(0, 0, math.sign(dz) * 0.85)
		for _, dx in { -spread, spread } do
			local base = Vector3.new(center.X + dx, 0, center.Z + dz)
			rod(
				m,
				"LegTrim",
				base:Lerp(hub, 0.04) + out,
				base:Lerp(hub, 0.86) + out,
				0.25,
				if dz < 0 then C.Gold else P.Pink,
				glow
			)
		end
	end
	-- Platform edge (WorldBuilder: 14 x 1 x 10, standing on the ground).
	for _, spec in
		{
			{ Vector3.new(14.3, 0.2, 0.2), Vector3.new(0, 0.9, 5.05) },
			{ Vector3.new(14.3, 0.2, 0.2), Vector3.new(0, 0.9, -5.05) },
			{ Vector3.new(0.2, 0.2, 10.3), Vector3.new(7.05, 0.9, 0) },
			{ Vector3.new(0.2, 0.2, 10.3), Vector3.new(-7.05, 0.9, 0) },
		}
	do
		block(m, "PlatformTrim", spec[1], CFrame.new(center.X, 0, center.Z) + spec[2], P.Sky, glow)
	end
	return m
end

---------------------------------------------------------------------------
-- Builder: the photo spot (an original Brightville hero statue + rainbow arch)
---------------------------------------------------------------------------

-- Front (where people pose and the statue looks) = -Z.
builders.photoSpot = function(parent, cf, _rng, _p)
	local m = model(parent, "HeroStatue")
	local statue = C.Gold
	local stone = C.White
	-- Two-step round plinth.
	pillar(m, "Plinth", 10, 1.2, cf, stone, { collide = true })
	pillar(m, "Plinth2", 7.5, 1.4, cf * CFrame.new(0, 1.2, 0), C.Royal, { collide = true })
	-- Plaque standing on the lower step, leaning back a little.
	local plaque = block(
		m,
		"Plaque",
		Vector3.new(4, 1, 0.3),
		cf * CFrame.new(0, 1.7, -4.3) * CFrame.Angles(math.rad(10), 0, 0),
		C.Gold
	)
	sign(plaque, Enum.NormalId.Front, "EVERY KID IS A HERO", C.Royal)

	-- The hero: a blocky figure (scale s) with a cape, raising a glowing star.
	local s = 2.4
	local feet = cf * CFrame.new(0, 2.6, 0)
	local function body(name: string, size: Vector3, rel: CFrame, color: Color3?, opts: BlockOptions?)
		local o: BlockOptions = opts or {}
		if o.collide == nil then
			o.collide = true
		end
		return block(m, name, size * s, feet * CFrame.new(rel.Position * s) * rel.Rotation, color or statue, o)
	end
	body("Leg", Vector3.new(0.95, 2, 1), CFrame.new(-0.5, 1, 0))
	body("Leg", Vector3.new(0.95, 2, 1), CFrame.new(0.5, 1, 0))
	body("Torso", Vector3.new(2, 2, 1), CFrame.new(0, 3, 0))
	body("Belt", Vector3.new(2.05, 0.3, 1.05), CFrame.new(0, 2.2, 0), C.Royal)
	body("Head", Vector3.new(1.2, 1.2, 1.2), CFrame.new(0, 4.6, 0))
	body("Mask", Vector3.new(1.24, 0.3, 0.1), CFrame.new(0, 4.75, -0.6), C.Royal, { collide = false })
	-- Raised arm, tilted 15 degrees outward from the shoulder at (1.5, 3.6).
	local tilt = math.rad(15)
	body(
		"ArmUp",
		Vector3.new(1, 2, 1),
		CFrame.new(1.5 + math.sin(tilt), 3.6 + math.cos(tilt), 0) * CFrame.Angles(0, 0, -tilt)
	)
	-- Other arm: hand on hip, hanging 10 degrees out.
	local tilt2 = math.rad(10)
	body(
		"ArmHip",
		Vector3.new(1, 2, 1),
		CFrame.new(-1.5 - math.sin(tilt2), 3.9 - math.cos(tilt2), 0) * CFrame.Angles(0, 0, -tilt2)
	)
	-- Cape: from the back of the shoulders down to the knees, flaring back.
	local capeTop, capeBottom = Vector3.new(0, 3.9, 0.55), Vector3.new(0, 0.9, 1.3)
	local capeLen = (capeTop - capeBottom).Magnitude
	local capeTilt = -math.atan2(capeBottom.Z - capeTop.Z, capeTop.Y - capeBottom.Y)
	body(
		"Cape",
		Vector3.new(2.2, capeLen, 0.15),
		CFrame.new((capeTop + capeBottom) / 2) * CFrame.Angles(capeTilt, 0, 0),
		C.Red,
		{ collide = false, material = Enum.Material.Fabric }
	)
	-- Chest star (flat, royal blue) and the big glowing star held up high.
	local chest = feet * CFrame.new(0, 3.1 * s, -0.5 * s - 0.04) * CFrame.Angles(0, math.rad(180), 0)
	fromSpecs(m, "ChestStar", Geometry.star(chest, 0.75 * s / 2, 0.3 * s / 2, 0.1), C.Royal)
	local hand = Vector3.new(1.5 + 2 * math.sin(tilt), 3.6 + 2 * math.cos(tilt), 0)
	local starCF = feet * CFrame.new((hand + Vector3.new(0.1, 0.6, 0)) * s)
	local starParts = fromSpecs(m, "HeroStar", Geometry.star(starCF, 2.2, 0.9, 0.5), C.Gold, {
		material = Enum.Material.Neon,
		castShadow = false,
	})
	local glow = Instance.new("PointLight")
	glow.Color = C.Gold
	glow.Range = 14
	glow.Brightness = 1.2
	glow.Parent = starParts[#starParts]
	Decor.sparkles(m, starCF.Position, 5)

	-- Rainbow arch behind the statue (the photo backdrop).
	local archCenter = cf * CFrame.new(0, 0, 4.5)
	local bands = { C.Red, P.Orange, C.Gold, P.Lime, C.Royal }
	local segments = 9
	for b, color in bands do
		local r = 12.5 - (b - 1)
		local chord = 2 * r * math.sin(math.pi / segments / 2) + 0.15
		for i = 0, segments - 1 do
			local theta = math.pi * (i + 0.5) / segments
			block(
				m,
				"Rainbow",
				Vector3.new(chord, 1, 1),
				archCenter
					* CFrame.new(math.cos(theta) * r, math.sin(theta) * r, 0)
					* CFrame.Angles(0, 0, theta + math.pi / 2),
				color,
				{ castShadow = false }
			)
		end
	end
	-- Fluffy clouds hide the rainbow's feet.
	for _, x in { -10.5, 10.5 } do
		ball(m, "Cloud", 4, archCenter * CFrame.new(x, 1.2, 0), C.White)
		ball(m, "Cloud", 3, archCenter * CFrame.new(x + math.sign(x) * 1.8, 0.9, -0.6), C.White)
		ball(m, "Cloud", 2.6, archCenter * CFrame.new(x - math.sign(x) * 1.8, 0.8, 0.5), C.White)
	end
	-- "Stand here" marker on the floor in front.
	local marker = block(
		m,
		"PhotoMarker",
		Vector3.new(0.1, 5, 5),
		cf * CFrame.new(0, 0.05, -9) * CFrame.Angles(0, 0, math.rad(90)),
		C.Gold,
		{
			shape = Enum.PartType.Cylinder,
			castShadow = false,
		}
	)
	local top =
		block(m, "PhotoSign", Vector3.new(4, 0.02, 1.2), cf * CFrame.new(0, 0.11, -9), C.Gold, { castShadow = false })
	sign(top, Enum.NormalId.Top, "PHOTO SPOT", C.White)
	marker.Name = "PhotoMarker"
	-- A soft spotlight so the statue reads from spawn.
	local lightHolder =
		emitterHolder(m, "StatueLight", cf * CFrame.new(0, 0.5, -12) * CFrame.Angles(math.rad(-35), 0, 0), Vector3.one)
	setQueryOff(lightHolder)
	local spot = Instance.new("SpotLight")
	spot.Face = Enum.NormalId.Back -- the holder's back looks at the statue
	spot.Angle = 50
	spot.Range = 24
	spot.Brightness = 1.5
	spot.Color = P.WarmLight
	spot.Parent = lightHolder
	return m
end

Decor.builders = builders

---------------------------------------------------------------------------
-- Footprints (X width, Y height, Z depth) used by the overlap checks.
---------------------------------------------------------------------------

local FOOTPRINT: { [string]: Vector3 } = {
	tree = Vector3.new(8, 12, 8),
	bush = Vector3.new(5, 3, 4),
	flowerBed = Vector3.new(6.4, 1.5, 3.4),
	planter = Vector3.new(4.4, 3, 4.4),
	lamp = Vector3.new(1.6, 12, 5),
	bench = Vector3.new(5.4, 3, 2.4),
	bin = Vector3.new(2, 3, 2),
	balloons = Vector3.new(3, 4, 3),
	swings = Vector3.new(11, 8, 5),
	beanBag = Vector3.new(3, 2, 3),
	stall = Vector3.new(7, 9, 5.6),
	iceCreamCart = Vector3.new(7, 7, 3),
	snackCart = Vector3.new(7, 7, 3),
	flag = Vector3.new(1, 12, 1),
	pole = Vector3.new(1, 10, 1),
	photoSpot = Vector3.new(26, 13, 24),
}

-- Effects that sit in the air or hug existing structures: no ground check.
local NO_CHECK = { fountainSpray = true, sparkles = true, confetti = true, flyers = true, ferrisTrim = true }

-- Parts with these words in their name are roads: decor never sits on them.
-- (Sidewalks are fine: that is where benches and lamps belong.)
local ROAD_WORDS = { "road", "street", "crosswalk", "asphalt", "lane" }

---------------------------------------------------------------------------
-- Keep-out zones from Layout (so nothing lands on important spots)
---------------------------------------------------------------------------

type Zone = { name: string, test: (pos: Vector3, radius: number) -> boolean }

local function circleZone(name: string, center: Vector3, r: number): Zone
	return {
		name = name,
		test = function(pos, radius)
			local d = Vector2.new(pos.X - center.X, pos.Z - center.Z).Magnitude
			return d < r + radius + Decor.MARGIN
		end,
	}
end

local function rectZone(name: string, minX: number, maxX: number, minZ: number, maxZ: number): Zone
	return {
		name = name,
		test = function(pos, radius)
			local m = radius + Decor.MARGIN
			return pos.X > minX - m and pos.X < maxX + m and pos.Z > minZ - m and pos.Z < maxZ + m
		end,
	}
end

local function buildKeepOut(): { Zone }
	local zones: { Zone } = {}
	table.insert(zones, circleZone("SpawnLocation", Layout.Spawn, 6))
	table.insert(zones, circleZone("CodeKiosk", Layout.Kiosk, 5))
	table.insert(zones, circleZone("Fountain", Layout.Plaza.center, 11))
	for id, spot in Layout.NPC do
		table.insert(zones, circleZone("NPC " .. id, spot.pos, 4))
	end
	local path = Layout.Path
	-- The path only keeps items' centres off it, so benches and lamps can line its edges.
	local pathHalf = path.width / 2 + 1
	table.insert(zones, {
		name = "Path",
		test = function(pos, _radius)
			return pos.X > math.min(path.from.X, path.to.X)
				and pos.X < math.max(path.from.X, path.to.X)
				and math.abs(pos.Z - path.from.Z) < pathHalf
		end,
	})
	local g = Layout.Gym
	table.insert(
		zones,
		rectZone(
			"Gym",
			g.center.X - g.size.X / 2 - 2,
			g.center.X + g.size.X / 2 + 2,
			g.center.Z - g.size.Z / 2 - 2,
			g.center.Z + g.size.Z / 2 + 2
		)
	)
	local sc = Layout.Screen
	table.insert(
		zones,
		rectZone(
			"GiantScreen",
			sc.position.X - sc.size.X / 2 - 2,
			sc.position.X + sc.size.X / 2 + 2,
			sc.position.Z - 4,
			sc.position.Z + 4
		)
	)
	local f = Layout.Ferris
	table.insert(
		zones,
		rectZone("FerrisWheel", f.center.X - f.radius - 3, f.center.X + f.radius + 3, f.center.Z - 9, f.center.Z + 9)
	)
	local st = Layout.Stadium
	local outer = st.innerRadius + st.rowDepth * st.rows + 4
	local halfArc = math.rad(st.arcDegrees / 2 + 8)
	table.insert(zones, {
		name = "Stadium",
		test = function(pos, radius)
			local dx, dz = pos.X - st.center.X, pos.Z - st.center.Z
			local d = math.sqrt(dx * dx + dz * dz)
			-- angle 0 = north (-Z), like WorldBuilder.
			local ang = math.atan2(dx, -dz)
			return math.abs(ang) < halfArc and d > st.innerRadius - 6 - radius - Decor.MARGIN and d < outer + radius
		end,
	})
	return zones
end

---------------------------------------------------------------------------
-- Ground + overlap checks
---------------------------------------------------------------------------

local function topOf(part: BasePart): number
	local cf, s = part.CFrame, part.Size
	local halfY = 0.5
		* (math.abs(cf.RightVector.Y) * s.X + math.abs(cf.UpVector.Y) * s.Y + math.abs(cf.LookVector.Y) * s.Z)
	return part.Position.Y + halfY
end

local function isRoad(part: BasePart): boolean
	local n = string.lower(part.Name)
	for _, word in ROAD_WORDS do
		if string.find(n, word, 1, true) then
			return true
		end
	end
	return false
end

local function groundY(x: number, z: number, root: Instance): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { root }
	local hit = workspace:Raycast(Vector3.new(x, 4, z), Vector3.new(0, -12, 0), params)
	if hit and hit.Position.Y < 1.5 then
		return hit.Position.Y
	end
	return 0
end

-- Returns the name of whatever blocks this spot, or nil if it is free.
local function blocker(cf: CFrame, size: Vector3, root: Instance): string?
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclude: { Instance } = { root, workspace.Terrain }
	local ground = workspace:FindFirstChild("Ground")
	if ground then
		table.insert(exclude, ground)
	end
	params.FilterDescendantsInstances = exclude
	local baseY = cf.Position.Y
	local box = cf * CFrame.new(0, size.Y / 2, 0)
	for _, part in workspace:GetPartBoundsInBox(box, size, params) do
		if isRoad(part) then
			return part:GetFullName()
		end
		if part.Transparency < 1 and topOf(part) > baseY + 0.6 then
			return part:GetFullName()
		end
	end
	return nil
end

---------------------------------------------------------------------------
-- PLACEMENTS: lead will adjust after the streets pass
--
-- Coordinates are ground points (X, ignored Y, Z). Current free space is from
-- Layout (plaza -65..65, stadium north, gym east, Ferris north-west, houses
-- south at Z ~ 84+). Anything that lands on a road, building or key spot is
-- skipped and reported in the Output, so moving things here is safe.
---------------------------------------------------------------------------

local V = Vector3.new
local PLAZA_CENTER = V(0, 0, 0)

local PLACEMENTS: { Placement } = {
	-- Photo spot: statue faces the spawn / fountain, rainbow arch behind it.
	{ kind = "photoSpot", at = V(-32, 0, 30), faceTo = V(0, 0, 30) },
	{ kind = "confetti", at = V(-32, 0, 30), height = 14, radius = 10 },
	{ kind = "flag", at = V(-40, 0, 14), style = "Royal" },
	{ kind = "flag", at = V(-40, 0, 46), style = "Red" },
	{ kind = "flowerBed", at = V(-20, 0, 40), faceTo = V(-20, 0, 0) },
	{ kind = "flowerBed", at = V(-22, 0, 16), faceTo = V(-22, 0, 60) },
	{ kind = "balloons", at = V(-22, 0, 44) },
	{ kind = "flyers", at = V(-22, 0, 30), count = 3, height = 4, radius = 5 },

	-- Fountain spray on the existing fountain (water radius 8, surface ~1.9).
	{ kind = "fountainSpray", at = PLAZA_CENTER, radius = 6.5, height = 1.9 },

	-- West market row (stalls face east into the plaza).
	{ kind = "stall", at = V(-41, 0, -24), faceTo = V(0, 0, -24), name = "SUNNY FRUIT" },
	{ kind = "stall", at = V(-41, 0, -13), faceTo = V(0, 0, -13), name = "BLOOP TOYS" },
	{ kind = "iceCreamCart", at = V(-30, 0, -6), faceTo = V(0, 0, 0) },
	{ kind = "stringLights", from = V(-35, 0, -31), to = V(-35, 0, -9), height = 10, sag = 2 },
	{ kind = "bin", at = V(-42, 0, -34) },
	{ kind = "balloons", at = V(-26, 0, -9) },
	{ kind = "bench", at = V(-30, 0, -36), faceTo = V(-30, 0, 0), style = "painted" },

	-- East market row (stalls face north into the plaza).
	{ kind = "stall", at = V(26, 0, 40), faceTo = V(26, 0, 0), name = "COMET COOKIES" },
	{ kind = "stall", at = V(38, 0, 40), faceTo = V(38, 0, 0), name = "HERO HATS" },
	{ kind = "snackCart", at = V(38, 0, -16), faceTo = V(0, 0, -16) },
	{ kind = "stringLights", from = V(20, 0, 46), to = V(44, 0, 46), height = 10, sag = 2.2 },
	{ kind = "bin", at = V(20, 0, 36) },
	{ kind = "bin", at = V(34, 0, -22), style = "recycle" },
	{ kind = "bench", at = V(32, 0, 28), faceTo = V(32, 0, 60) },

	-- Gateway to the gym path: bunting across, planters on both sides.
	{ kind = "bunting", from = V(54, 0, -22), to = V(54, 0, 22), height = 12, sag = 2.5 },
	{ kind = "planter", at = V(58, 0, -14), style = "tree" },
	{ kind = "planter", at = V(58, 0, 14), style = "tree" },

	-- Bean bags in front of the stands for watching the giant screen.
	{ kind = "beanBag", at = V(-24, 0, -28), faceTo = V(0, 0, -97), style = "Purple" },
	{ kind = "beanBag", at = V(-19, 0, -31), faceTo = V(0, 0, -97), style = "Orange" },
	{ kind = "beanBag", at = V(19, 0, -31), faceTo = V(0, 0, -97), style = "Sky" },
	{ kind = "beanBag", at = V(24, 0, -28), faceTo = V(0, 0, -97), style = "Pink" },

	-- Sparkles over the code kiosk roof so kids find it.
	{ kind = "sparkles", at = Layout.Kiosk, height = 10, radius = 4 },

	-- Birds circling high over the plaza.
	{ kind = "flyers", at = V(0, 0, 0), style = "birds", count = 4, height = 34, radius = 36 },

	-- Neon trim on the Ferris wheel stand.
	{ kind = "ferrisTrim" },

	-- West green belt (grass between the plaza and the Ferris wheel).
	{ kind = "tree", at = V(-74, 0, -22), style = "pine" },
	{ kind = "tree", at = V(-79, 0, -8), style = "round" },
	{ kind = "tree", at = V(-73, 0, 6), style = "blossom" },
	{ kind = "tree", at = V(-80, 0, 20), style = "pine" },
	{ kind = "tree", at = V(-74, 0, 34), style = "round" },
	{ kind = "tree", at = V(-80, 0, 48), style = "blossom" },
	{ kind = "tree", at = V(-73, 0, 62), style = "pine" },
	{ kind = "bush", at = V(-70, 0, -14) },
	{ kind = "bush", at = V(-70, 0, 14), style = "flowering" },
	{ kind = "bush", at = V(-70, 0, 42) },
	{ kind = "flyers", at = V(-76, 0, 27), count = 2, height = 4, radius = 6 },

	-- Play corner on the grass, west of the tree belt (south of the Ferris wheel).
	{ kind = "swings", at = V(-94, 0, 2), faceTo = V(0, 0, 2) },
	{ kind = "bench", at = V(-94, 0, 14), faceTo = V(-94, 0, 2) },
	{ kind = "lamp", at = V(-86, 0, -8), faceTo = V(-94, 0, 2) },
	{ kind = "bin", at = V(-88, 0, 16) },

	-- Trees around the stadium ends and behind the giant screen.
	{ kind = "tree", at = V(-72, 0, -72), style = "round" },
	{ kind = "tree", at = V(72, 0, -72), style = "round" },
	{ kind = "tree", at = V(-62, 0, -84), style = "pine" },
	{ kind = "tree", at = V(62, 0, -84), style = "pine" },
	{ kind = "tree", at = V(-40, 0, -112), style = "pine" },
	{ kind = "tree", at = V(40, 0, -112), style = "pine" },
	{ kind = "tree", at = V(-14, 0, -116), style = "round" },
	{ kind = "tree", at = V(14, 0, -116), style = "round" },
	{ kind = "bush", at = V(-36, 0, -106) },
	{ kind = "bush", at = V(36, 0, -106) },

	-- Street furniture along both edges of the gym path (lamp, bench, planter...).
	-- streetRow expands into single items; reuse it for every new street.
	{ kind = "streetRow", from = V(65, 0, 0), to = V(118, 0, 0), offset = 8.5, spacing = 16 },

	-- Grass between the plaza and the gym (north and south of the path).
	{ kind = "tree", at = V(76, 0, -28), style = "blossom" },
	{ kind = "tree", at = V(102, 0, -30), style = "round" },
	{ kind = "tree", at = V(76, 0, 30), style = "blossom" },
	{ kind = "tree", at = V(104, 0, 30), style = "pine" },
	{ kind = "flowerBed", at = V(88, 0, -24), faceTo = V(88, 0, 0) },
	{ kind = "flowerBed", at = V(88, 0, 24), faceTo = V(88, 0, 0) },
	{ kind = "flyers", at = V(88, 0, 24), count = 2, height = 4, radius = 5 },

	-- Extra lamps along the plaza's quiet corners (tagged StreetLamp).
	{ kind = "lamp", at = V(-24, 0, 52), faceTo = V(-24, 0, 0) },
	{ kind = "lamp", at = V(24, 0, 52), faceTo = V(24, 0, 0) },
	{ kind = "lamp", at = V(52, 0, -26), faceTo = V(0, 0, -26) },
}

Decor.PLACEMENTS = PLACEMENTS

---------------------------------------------------------------------------
-- Entry point
---------------------------------------------------------------------------

type Spot = { pos: Vector3, radius: number }

-- Turns each "streetRow" entry into single lamps / benches / planters lining
-- both sides of a straight street, facing it. The two sides are staggered by
-- half a step so they don't mirror each other (and miss the path's trees).
local function expandRows(list: { Placement }): { Placement }
	local out: { Placement } = {}
	for _, p in list do
		if p.kind ~= "streetRow" then
			table.insert(out, p)
			continue
		end
		local from = p.from :: Vector3
		local to = p.to :: Vector3
		local flat = Vector3.new(to.X - from.X, 0, to.Z - from.Z)
		local len = flat.Magnitude
		local dir = flat.Unit
		local normal = Vector3.new(-dir.Z, 0, dir.X)
		local spacing = p.spacing or 16
		local offset = p.offset or 8
		local pattern = p.pattern or { "lamp", "bench", "planter" }
		for _, side in { -1, 1 } do
			local k = 0
			local t = if side < 0 then spacing / 2 else spacing
			while t <= len - 1 do
				local pos = from + dir * t + normal * side * offset
				table.insert(out, {
					kind = pattern[k % #pattern + 1],
					at = pos,
					faceTo = pos - normal * side,
				})
				k += 1
				t += spacing
			end
		end
	end
	return out
end

function Decor.init(): Instance?
	if workspace:FindFirstChild(ROOT_NAME) then
		return workspace:FindFirstChild(ROOT_NAME)
	end
	local root = Instance.new("Model")
	root.Name = ROOT_NAME
	root.Parent = workspace

	local rng = Random.new(SEED)
	local zones = buildKeepOut()
	local placed: { Spot } = {}
	local skipped = 0

	local function check(kind: string, cf: CFrame, footprint: Vector3, label: string): boolean
		local pos = cf.Position
		local radius = math.max(footprint.X, footprint.Z) / 2
		local reason: string? = nil
		for _, zone in zones do
			if zone.test(pos, radius) then
				reason = zone.name
				break
			end
		end
		if not reason then
			for _, other in placed do
				local d = Vector2.new(pos.X - other.pos.X, pos.Z - other.pos.Z).Magnitude
				if d < (radius + other.radius) * 0.8 then
					reason = "other decor"
					break
				end
			end
		end
		reason = reason or blocker(cf, footprint, root)
		if reason then
			if Decor.STRICT then
				skipped += 1
				warn(string.format("[Decor] skipped %s at (%.0f, %.0f): too close to %s", label, pos.X, pos.Z, reason))
				return false
			end
			warn(string.format("[Decor] %s at (%.0f, %.0f) overlaps %s (STRICT is off)", label, pos.X, pos.Z, reason))
		end
		table.insert(placed, { pos = pos, radius = radius })
		return true
	end

	local function baseCFrame(p: Placement): CFrame
		local at = p.at or Vector3.zero
		local y = groundY(at.X, at.Z, root)
		local pos = Vector3.new(at.X, y, at.Z)
		if p.faceTo then
			local look = Vector3.new(p.faceTo.X, y, p.faceTo.Z)
			if (look - pos).Magnitude > 0.01 then
				return CFrame.lookAt(pos, look)
			end
		end
		return CFrame.new(pos) * CFrame.Angles(0, math.rad(p.yaw or 0), 0)
	end

	for i, p in expandRows(PLACEMENTS) do
		local ok, err = pcall(function()
			local builder = builders[p.kind]
			if not builder then
				warn("[Decor] unknown kind: " .. tostring(p.kind))
				return
			end
			local label = string.format("#%d %s", i, p.kind)
			if p.kind == "stringLights" or p.kind == "bunting" then
				-- Only the two poles touch the ground.
				local from = p.from :: Vector3
				local to = p.to :: Vector3
				local fromCF = CFrame.new(from.X, groundY(from.X, from.Z, root), from.Z)
				local toCF = CFrame.new(to.X, groundY(to.X, to.Z, root), to.Z)
				if not check(p.kind, fromCF, FOOTPRINT.pole, label .. " pole A") then
					return
				end
				if not check(p.kind, toCF, FOOTPRINT.pole, label .. " pole B") then
					return
				end
				local q = table.clone(p)
				q.from = fromCF.Position
				q.to = toCF.Position
				builder(root, fromCF, rng, q)
				return
			end
			local cf = baseCFrame(p)
			if not NO_CHECK[p.kind] then
				local fp = FOOTPRINT[p.kind] or Vector3.new(4, 4, 4)
				local s = p.scale or 1
				if not check(p.kind, cf, Vector3.new(fp.X * s, fp.Y * s, fp.Z * s), label) then
					return
				end
			end
			builder(root, cf, rng, p)
		end)
		if not ok then
			warn(string.format("[Decor] placement #%d (%s) failed: %s", i, tostring(p.kind), tostring(err)))
		end
	end

	-- Life: lamps follow the clock, flyers start flying.
	applyNight()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(applyNight)
	startFlyers(root)

	root:SetAttribute("PartCount", partCount)
	print(string.format("[Decor] Brightville decor ready: %d parts, %d skipped.", partCount, skipped))
	return root
end

return Decor
