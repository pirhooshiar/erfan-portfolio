--[[
	HeroPark
	--------
	A brand-new district of Brightville, north of the stadium and the skyline:
	a park full of things to do. Everything is built from parts in code. No
	asset ids, no Toolbox models, no real brands; every sign uses a made-up name.

	Zones (all inside X -200..200, Z -180..-420; the map edge wall is at Z -380):
	  * Entrance   - a wide path from behind the stadium (between the skyline
	                 towers), a HERO PARK arch, a round plaza and a fingerpost
	                 that points to every zone.
	  * Training   - the Hero Training Course: a short obby with jump steps, a
	                 jump pad, moving platforms, a spinning bar, a zipline and a
	                 finish podium with a golden star. No damage. Checkpoints:
	                 fall onto the soft mat and you go back to your last one.
	  * Playground - a big spiral tube slide, a merry-go-round, swings, spring
	                 riders and a sandpit.
	  * Splash     - a splash pad with pulsing water jets.
	  * Pond       - a swimmable pond (terrain water) with lily pads to hop on,
	                 a dock and paddle boats you can ride (2 seats each).
	  * Falls      - a waterfall at the back of the pond. The SECRET: a cave
	                 behind the falling water, with a treasure chest.
	  * Lookout    - a tower on top of the big hill north of town, with a
	                 spiral staircase, a viewing deck, a telescope and a
	                 spinning gold star you can see from the entrance.
	  * Picnic     - tables, blankets with cushions, trees, flower beds, lamps.

	Usage (server, AFTER QuestService so GlowService is running):

	    step("HeroPark", require(script.Parent.world.HeroPark).init)

	HeroPark.init() builds the park (skipped if workspace.HeroPark already
	exists, so it can be baked in Studio Edit mode) and starts the server side:
	checkpoints, the finish line, the boat dock, the treasure chest and the
	lamps. Smooth motion runs on each client (src/client/HeroPark.client.luau):
	models with an HPMotion attribute ("spin", "slide", "swing", "bob").

	Rewards (server-checked, once per player, saved through DataService):
	  * finishing the course in order  -> data.found.HeroParkCourse, +30 Glow
	  * opening the cave's chest       -> data.found.HeroParkCave,   +20 Glow
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local Geometry = require(ReplicatedStorage.Shared.Geometry)

local HeroPark = {}

HeroPark.ROOT_NAME = "HeroPark"
HeroPark.COURSE_ID = "HeroParkCourse"
HeroPark.CAVE_ID = "HeroParkCave"
HeroPark.COURSE_REWARD = 30
HeroPark.CAVE_REWARD = 20
HeroPark.CHECKPOINTS = 5
HeroPark.MIN_COURSE_SECONDS = 8 -- faster than this is not a real run
HeroPark.BOUNDS = { minX = -200, maxX = 200, minZ = -420, maxZ = -180 }

-- Key spots (other modules and the smoke test can read these).
HeroPark.Spots = {
	PathStart = Vector3.new(0, 0, -98),
	Plaza = Vector3.new(0, 0, -200),
	CourseStart = Vector3.new(-104, 0, -206),
	Finish = Vector3.new(-163, 0, -364),
	Playground = Vector3.new(57, 0, -214),
	Splash = Vector3.new(100, 0, -255),
	Pond = Vector3.new(100, 0, -305),
	Dock = Vector3.new(64, 0, -305),
	Chest = Vector3.new(100, 5, -349),
	Picnic = Vector3.new(-66, 0, -224),
}

local M = Enum.Material
local C = Layout.Colors
local V = Vector3.new
local CF = CFrame.new
local RAD = math.rad

local P = {
	Path = Color3.fromRGB(236, 222, 196),
	Pink = Color3.fromRGB(255, 150, 196),
	Mint = Color3.fromRGB(120, 220, 180),
	Sky = Color3.fromRGB(110, 190, 255),
	Orange = Color3.fromRGB(255, 150, 60),
	Purple = Color3.fromRGB(170, 120, 230),
	Lime = Color3.fromRGB(150, 220, 80),
	Teal = Color3.fromRGB(64, 190, 190),
	Cream = Color3.fromRGB(255, 244, 214),
	WarmLight = Color3.fromRGB(255, 226, 170),
	Soil = Color3.fromRGB(110, 78, 56),
	Steel = Color3.fromRGB(70, 74, 90),
	Stone = Color3.fromRGB(168, 164, 158),
	StoneDark = Color3.fromRGB(128, 122, 116),
	Rock = Color3.fromRGB(140, 128, 116),
	Sand = Color3.fromRGB(236, 212, 160),
	Plank = Color3.fromRGB(196, 150, 100),
	PlankDark = Color3.fromRGB(160, 116, 76),
	Foam = Color3.fromRGB(255, 170, 205),
	PadBlue = Color3.fromRGB(180, 222, 245),
	Lily = Color3.fromRGB(86, 180, 86),
	Crystal = Color3.fromRGB(140, 220, 255),
}
local RAINBOW = { C.Red, P.Orange, C.Gold, P.Lime, P.Sky, P.Purple, P.Pink }
local FLOWERS = { C.Red, C.Gold, P.Pink, P.Purple, C.White, P.Orange, P.Sky }

---------------------------------------------------------------------------
-- Part helpers
---------------------------------------------------------------------------

local partCount = 0
-- Ground height at (x, z); defined with the hill helpers below.
local groundY: (number, number) -> number

type Opts = {
	class: string?,
	material: Enum.Material?,
	shape: Enum.PartType?,
	transparency: number?,
	collide: boolean?,
	touch: boolean?,
	shadow: boolean?,
}

local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, opts: Opts?): BasePart
	local o: Opts = opts or {}
	local p = Instance.new(o.class or "Part") :: BasePart
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = o.material or M.SmoothPlastic
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if o.shape and p:IsA("Part") then
		(p :: Part).Shape = o.shape
	end
	if o.transparency then
		p.Transparency = o.transparency
	end
	if o.collide == false then
		p.CanCollide = false
		p.CanTouch = o.touch == true
		p.CanQuery = false
	elseif o.touch == false then
		p.CanTouch = false
	end
	if o.shadow == false then
		p.CastShadow = false
	end
	p.Parent = parent
	partCount += 1
	return p
end

local function deco(extra: Opts?): Opts
	local o: Opts = { collide = false, shadow = false }
	if extra then
		for k, v in extra :: any do
			(o :: any)[k] = v
		end
	end
	return o
end

local function withShape(shape: Enum.PartType, opts: Opts?): Opts
	local o: Opts = {}
	if opts then
		for k, v in opts :: any do
			(o :: any)[k] = v
		end
	end
	o.shape = shape
	return o
end

-- Upright cylinder centred on `pos`.
local function cyl(parent, name, d: number, h: number, pos: Vector3, color, opts: Opts?): BasePart
	return part(
		parent,
		name,
		V(h, d, d),
		CF(pos) * CFrame.Angles(0, 0, RAD(90)),
		color,
		withShape(Enum.PartType.Cylinder, opts)
	)
end

-- Flat round disc whose bottom is at `y0`.
local function disc(parent, name, d: number, h: number, x: number, y0: number, z: number, color, opts: Opts?): BasePart
	return cyl(parent, name, d, h, V(x, y0 + h / 2, z), color, opts)
end

local function ball(parent, name, d: number, pos: Vector3, color, opts: Opts?): BasePart
	return part(parent, name, V(d, d, d), CF(pos), color, withShape(Enum.PartType.Ball, opts))
end

-- A frame at `mid` whose -Z points from a to b (safe for vertical lines).
local function alongFrame(a: Vector3, b: Vector3): CFrame
	local mid = (a + b) / 2
	local dir = (b - a).Unit
	local up = if math.abs(dir.Y) > 0.98 then V(1, 0, 0) else V(0, 1, 0)
	return CFrame.lookAt(mid, mid + dir, up)
end

-- Box between two points (thickness t).
local function beam(parent, name, a: Vector3, b: Vector3, t: number, color, opts: Opts?): BasePart
	return part(parent, name, V(t, t, (b - a).Magnitude), alongFrame(a, b), color, opts)
end

-- Cylinder between two points.
local function rod(parent, name, a: Vector3, b: Vector3, d: number, color, opts: Opts?): BasePart
	return part(
		parent,
		name,
		V((b - a).Magnitude, d, d),
		alongFrame(a, b) * CFrame.Angles(0, RAD(90), 0),
		color,
		withShape(Enum.PartType.Cylinder, opts)
	)
end

-- A platform whose TOP is at `top`.
local function slabTop(parent, name, x: number, top: number, z: number, sx: number, sz: number, color, opts: Opts?)
	local h = 1
	return part(parent, name, V(sx, h, sz), CF(x, top - h / 2, z), color, opts)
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

-- Paths: flat slabs, each a hair thicker than the last so overlaps never flicker.
local pathIndex = 0
local function path(parent, a: Vector3, b: Vector3, width: number, color: Color3?)
	pathIndex += 1
	local t = 0.2 + pathIndex * 0.004
	local flatA, flatB = V(a.X, t / 2, a.Z), V(b.X, t / 2, b.Z)
	local len = (flatB - flatA).Magnitude + width * 0.5
	return part(parent, "Path", V(width, t, len), alongFrame(flatA, flatB), color or P.Path, {
		material = M.Brick,
		shadow = false,
	})
end

-- A sign board with text on the front (and optionally the back).
local function label(board: BasePart, face: Enum.NormalId, text: string, fg: Color3)
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Text" .. face.Name
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0.2
	local t = Instance.new("TextLabel")
	t.Size = UDim2.new(1, 0, 1, 0)
	t.BackgroundTransparency = 1
	t.Text = text
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.TextColor3 = fg
	t.Parent = gui
	gui.Parent = board
end

-- Board centred at `pos`, its front facing `toward`.
local function sign(
	parent,
	name: string,
	text: string,
	pos: Vector3,
	toward: Vector3,
	w: number,
	h: number,
	bg: Color3,
	fg: Color3,
	backText: string?
): BasePart
	local look = V(toward.X, pos.Y, toward.Z)
	local board = part(parent, name, V(w, h, 0.4), CFrame.lookAt(pos, look), bg)
	label(board, Enum.NormalId.Front, text, fg)
	if backText then
		label(board, Enum.NormalId.Back, backText, fg)
	end
	return board
end

-- Sign on two posts (bottom of the board at `y`).
-- `y` is the board's bottom; posts start at `groundAt` (default 0, or the hill's surface).
local function postSign(parent, name: string, text: string, x, z, toward: Vector3, w, h, y, bg, fg, backText: string?)
	local m = model(parent, name)
	local board = sign(m, "Board", text, V(x, y + h / 2, z), toward, w, h, bg, fg, backText)
	local right = board.CFrame.RightVector
	for _, s in { -1, 1 } do
		local base = V(x, 0, z) + right * (s * (w / 2 - 0.6))
		local foot = groundY(base.X, base.Z) - 0.3
		local len = y + h + 0.4 - foot
		part(m, "Post", V(0.6, len, 0.6), CF(base.X, foot + len / 2, base.Z), C.White)
	end
	return m
end

---------------------------------------------------------------------------
-- The hill north of town (WorldBuilder's "Hills"). It is a non-colliding
-- backdrop ball; Hero Park gives it an invisible collider so you can climb it,
-- and puts the lookout tower on top.
---------------------------------------------------------------------------

type Hill = { center: Vector3, radius: number, part: BasePart }
local hill: Hill? = nil

local function findHill(): Hill?
	local world = workspace:FindFirstChild("Brightville")
	local hills = world and world:FindFirstChild("Hills")
	if not hills then
		return nil
	end
	local B = HeroPark.BOUNDS
	local best: Hill? = nil
	for _, h in hills:GetChildren() do
		if h:IsA("BasePart") then
			local s = h.Size
			local pos = h.CFrame.Position
			local round = math.abs(s.X - s.Y) < 0.01 and math.abs(s.Y - s.Z) < 0.01
			local inside = pos.X > B.minX and pos.X < B.maxX and pos.Z > B.minZ and pos.Z < B.maxZ
			if round and inside and pos.Y + s.X / 2 > 10 and (not best or s.X / 2 > best.radius) then
				best = { center = pos, radius = s.X / 2, part = h }
			end
		end
	end
	return best
end

-- Height of the walkable ground at (x, z): the hill's surface or 0.
function groundY(x: number, z: number): number
	local h = hill
	if not h then
		return 0
	end
	local dx, dz = x - h.center.X, z - h.center.Z
	local d2 = dx * dx + dz * dz
	local r2 = h.radius * h.radius
	if d2 >= r2 then
		return 0
	end
	return math.max(0, h.center.Y + math.sqrt(r2 - d2))
end

---------------------------------------------------------------------------
-- Props
---------------------------------------------------------------------------

local lampTag = "StreetLamp"

local function lamp(parent, x: number, z: number)
	local y0 = groundY(x, z)
	local m = model(parent, "StreetLamp")
	part(m, "Base", V(1.4, 0.8, 1.4), CF(x, y0 + 0.4, z), P.Steel)
	cyl(m, "Post", 0.5, 10, V(x, y0 + 5.8, z), P.Steel)
	part(m, "Cap", V(1.6, 0.4, 1.6), CF(x, y0 + 11.9, z), C.Gold, deco())
	local bulb = ball(m, "Bulb", 1.4, V(x, y0 + 11.2, z), P.Cream, deco())
	local light = Instance.new("PointLight")
	light.Brightness = 1.4
	light.Range = 20
	light.Color = P.WarmLight
	light.Shadows = false
	light.Enabled = false
	light.Parent = bulb
	CollectionService:AddTag(m, lampTag)
	return m
end

local function tree(parent, x: number, z: number, s: number, rng: Random)
	local y0 = groundY(x, z)
	local m = model(parent, "Tree")
	cyl(m, "Trunk", 1.4 * s, 6 * s, V(x, y0 + 3 * s - 0.3, z), C.Trunk, { material = M.Wood })
	local g = rng:NextNumber(-0.08, 0.08)
	local leaf =
		Color3.new(math.clamp(C.Leaf.R + g, 0, 1), math.clamp(C.Leaf.G + g * 0.5, 0, 1), math.clamp(C.Leaf.B + g, 0, 1))
	ball(m, "Leaves", 7 * s, V(x, y0 + 7.4 * s, z), leaf, deco({ material = M.LeafyGrass, shadow = true }))
	ball(
		m,
		"Leaves",
		5 * s,
		V(x + 1.4 * s, y0 + 9.6 * s, z - 0.8 * s),
		leaf:Lerp(C.White, 0.08),
		deco({ material = M.LeafyGrass, shadow = true })
	)
	return m
end

local function flowerBed(parent, x: number, z: number, rng: Random)
	local y0 = groundY(x, z)
	local m = model(parent, "FlowerBed")
	disc(m, "Soil", 4.4, 0.5, x, y0, z, P.Soil, deco({ material = M.Ground }))
	for i = 1, 5 do
		local a = i * 72 + rng:NextNumber(-15, 15)
		local r = if i == 5 then 0 else 1.3
		local fx, fz = x + r * math.cos(RAD(a)), z + r * math.sin(RAD(a))
		ball(m, "Flower", 1, V(fx, y0 + 0.9, fz), FLOWERS[rng:NextInteger(1, #FLOWERS)], deco())
	end
	return m
end

-- Bench with a real Seat. `cf` is the ground point, front (where you look) = -Z.
local function bench(parent, cf: CFrame, color: Color3)
	local m = model(parent, "Bench")
	part(m, "Seat", V(5, 0.4, 1.6), cf * CF(0, 1.6, 0), color, { class = "Seat", material = M.Wood })
	part(m, "Back", V(5, 1.4, 0.3), cf * CF(0, 2.6, 0.75) * CFrame.Angles(RAD(-8), 0, 0), color, {
		material = M.Wood,
	})
	for _, x in { -2.1, 2.1 } do
		part(m, "Leg", V(0.4, 1.4, 1.4), cf * CF(x, 0.7, 0), P.Steel)
	end
	return m
end

local function facing(x: number, z: number, tx: number, tz: number): CFrame
	return CFrame.lookAt(V(x, 0, z), V(tx, 0, tz))
end

-- Water spray emitter (uses the engine's default particle texture).
local function spray(p: BasePart, speed: number, rate: number, dir: Enum.NormalId): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = "Spray"
	e.EmissionDirection = dir
	e.Color = ColorSequence.new(Color3.fromRGB(210, 240, 255), Color3.fromRGB(120, 200, 255))
	e.Size = NumberSequence.new(0.7, 0.25)
	e.Transparency = NumberSequence.new(0.1, 1)
	e.Lifetime = NumberRange.new(0.9, 1.3)
	e.Speed = NumberRange.new(speed * 0.85, speed)
	e.SpreadAngle = Vector2.new(6, 6)
	e.Acceleration = V(0, -55, 0)
	e.Rate = rate
	e.LightEmission = 0.3
	e.Parent = p
	return e
end

-- Motion tags read by HeroPark.client.luau.
local function spinMotion(m: Model, center: Vector3, speed: number, bob: number?)
	m:SetAttribute("HPMotion", "spin")
	m:SetAttribute("Center", center)
	m:SetAttribute("Speed", speed)
	if bob then
		m:SetAttribute("Bob", bob)
	end
end

---------------------------------------------------------------------------
-- Entrance: path from behind the stadium, arch, plaza, fingerpost
---------------------------------------------------------------------------

local function buildEntrance(root: Instance, rng: Random)
	local f = folder(root, "Entrance")
	-- The wide path runs north from behind the giant screen, through the gap
	-- between the skyline towers (x -41..40), into the park.
	path(f, V(0, 0, -98), V(0, 0, -186), 12)
	for _, x in { -6.3, 6.3 } do
		part(f, "PathEdge", V(0.6, 0.3, 88), CF(x, 0.15, -142), C.Gold, { material = M.Brick, shadow = false })
	end
	for _, z in { -104, -126, -148, -170 } do
		lamp(f, -9, z)
		lamp(f, 9, z)
	end
	postSign(
		f,
		"ThisWaySign",
		"HERO PARK - THIS WAY!",
		10.5,
		-101,
		V(10.5, 0, 0),
		8,
		2,
		6,
		C.Royal,
		C.White,
		"BACK TO TOWN"
	)
	-- Two pointers on the grass at the stadium ends, so kids find the way round.
	for _, s in { -1, 1 } do
		postSign(
			f,
			"StadiumSign",
			"HERO PARK: GO ROUND THE STADIUM!",
			80 * s,
			-62,
			V(0, 0, 0),
			8,
			2,
			5,
			C.Royal,
			C.White
		)
	end

	-- Arch.
	local arch = model(f, "Arch")
	for _, x in { -9, 9 } do
		part(arch, "Pillar", V(2.6, 15, 2.6), CF(x, 7.5, -184), C.Red)
		part(arch, "PillarCap", V(3.2, 0.8, 3.2), CF(x, 15.4, -184), C.Gold)
	end
	part(arch, "Beam", V(21, 2.4, 2.4), CF(0, 14.4, -184), C.Royal)
	local board = sign(arch, "ArchSign", "HERO PARK", V(0, 17.6, -184), V(0, 17.6, 0), 15, 3.6, C.Gold, C.Royal)
	label(board, Enum.NormalId.Back, "SEE YOU SOON, HERO!", C.Royal)
	for _, spec in Geometry.star(CF(0, 21.6, -184), 1.8, 0.75, 0.5) do
		part(
			arch,
			"ArchStar",
			spec.size,
			spec.cframe,
			C.Gold,
			deco({ class = spec.className, shape = spec.shape, material = M.Neon })
		)
	end

	-- Balloons tied to the arch (they bob on the client).
	local balloons = model(f, "Balloons")
	balloons:SetAttribute("HPMotion", "bob")
	balloons:SetAttribute("Amp", 0.6)
	balloons:SetAttribute("Period", 3.4)
	for i = 1, 6 do
		local side = if i <= 3 then -1 else 1
		local k = (i - 1) % 3
		local x = side * (12.6 + k * 1.2)
		local top = V(x, 13 + k * 1.6, -183 + (k - 1) * 1.3)
		ball(balloons, "Balloon", 2, top, RAINBOW[i], deco({ material = M.SmoothPlastic, shadow = true }))
		rod(balloons, "String", V(side * 10.4, 6, -184), top - V(0, 1, 0), 0.08, C.White, deco())
	end

	-- Plaza.
	disc(f, "PlazaRim", 34, 0.26, 0, 0, -200, C.Gold, { material = M.Brick, shadow = false })
	disc(f, "PlazaFloor", 31, 0.32, 0, 0, -200, P.Cream, { material = M.Brick, shadow = false })

	-- Fingerpost pointing at every zone.
	local post = model(f, "Fingerpost")
	cyl(post, "Post", 0.9, 14, V(0, 7.3, -200), C.White)
	ball(post, "Top", 1.6, V(0, 14.6, -200), C.Gold)
	local zones = {
		{ "TRAINING COURSE", HeroPark.Spots.CourseStart, C.Red },
		{ "PLAYGROUND", HeroPark.Spots.Playground, P.Orange },
		{ "SPLASH POND", HeroPark.Spots.Pond, P.Sky },
		{ "HERO LOOKOUT", V(-40, 0, -330), C.Royal },
		{ "PICNIC LAWN", HeroPark.Spots.Picnic, P.Lime },
	}
	for i, z in zones do
		local dir = V(z[2].X, 0, z[2].Z - -200).Unit
		local y = 12.6 - (i - 1) * 1.7
		local center = V(0, y, -200) + dir * 3.9
		-- Local X points at the zone; the front face (-Z) is to its side.
		local cf = CFrame.lookAt(center, center + dir) * CFrame.Angles(0, RAD(90), 0)
		local arm = part(post, "Arm", V(6.6, 1.3, 0.3), cf, z[3])
		label(arm, Enum.NormalId.Front, "< " .. z[1], C.White)
		label(arm, Enum.NormalId.Back, z[1] .. " >", C.White)
		part(post, "Tip", V(0.3, 0.92, 0.92), cf * CF(3.3, 0, 0) * CFrame.Angles(RAD(45), 0, 0), z[3])
	end
	for _, i in { 0, 2, 3, 4, 5 } do
		local a = RAD(i * 60 + 30) -- (skips 90 degrees: the main path comes in there)
		flowerBed(f, 11 * math.cos(a), -200 + 11 * math.sin(a), rng)
	end
	bench(f, facing(-12, -190, 0, -200), C.Red)
	bench(f, facing(12, -190, 0, -200), C.Royal)
end

---------------------------------------------------------------------------
-- Paths between zones
---------------------------------------------------------------------------

local function buildPaths(root: Instance)
	local f = folder(root, "Paths")
	path(f, V(-16, 0, -200), V(-99, 0, -205), 8) -- plaza -> course start / picnic
	path(f, V(16, 0, -200), V(28, 0, -203), 8) -- plaza -> playground
	path(f, V(-9, 0, -212), V(-38, 0, -240), 7) -- plaza -> hill stairs
	path(f, V(84, 0, -236), V(96, 0, -243), 7) -- playground -> splash pad
	path(f, V(90, 0, -266), V(60, 0, -298), 7) -- splash pad -> dock stairs
	-- Course finish -> back to the start (so kids can go again).
	path(f, V(-152, 0, -356), V(-131, 0, -330), 6)
	path(f, V(-131, 0, -330), V(-121, 0, -252), 6)
	path(f, V(-121, 0, -252), V(-100, 0, -213), 6)
end

---------------------------------------------------------------------------
-- Hero Training Course (obby)
---------------------------------------------------------------------------

local COURSE_X = -163

local function checkpoint(parent, index: number, x: number, top: number, z: number, size: number, color: Color3)
	local pad = slabTop(parent, "Checkpoint" .. index, x, top, z, size, size, color)
	pad:SetAttribute("HPCheckpoint", index)
	-- A flag on the pad's corner.
	local fx, fz = x + size / 2 - 0.8, z + size / 2 - 0.8
	cyl(parent, "FlagPole", 0.35, 7, V(fx, top + 3.5, fz), C.White, deco())
	local flag = part(parent, "Flag", V(0.15, 2, 3), CF(fx, top + 6, fz - 1.6), color, deco({ material = M.Neon }))
	label(flag, Enum.NormalId.Left, tostring(index), C.White)
	label(flag, Enum.NormalId.Right, tostring(index), C.White)
	return pad
end

local function buildCourse(root: Instance, rng: Random)
	local f = folder(root, "Course")
	local X = COURSE_X

	-- Start (checkpoint 1), on the ground at the end of the west path.
	checkpoint(f, 1, -104, 1, -206, 10, P.Lime)
	local arch = model(f, "StartArch")
	for _, z in { -200.4, -211.6 } do
		part(arch, "Post", V(0.8, 10, 0.8), CF(-99.6, 5, z), C.White)
	end
	sign(
		arch,
		"Banner",
		"HERO TRAINING COURSE",
		V(-99.6, 11, -206),
		V(0, 11, -206),
		12.4,
		2.4,
		C.Red,
		C.White,
		"GO, HERO, GO!"
	)
	postSign(
		f,
		"Rules",
		"No falling worries! Land on the soft mat and you pop back to your last flag.",
		-97,
		-215,
		V(-60, 0, -200),
		7,
		3,
		1.5,
		C.White,
		C.Royal
	)

	-- Jump steps, rising.
	local steps = { { -112.5, 2.5, -207 }, { -119.5, 4, -208 }, { -126.5, 5.5, -208 }, { -133.5, 7, -208 } }
	for i, s in steps do
		slabTop(f, "Step", s[1], s[2], s[3], 5, 5, RAINBOW[i])
	end
	checkpoint(f, 2, -143, 7, -208, 8, P.Orange)

	-- Jump pad: launches you up to the corner platform.
	local padBase = slabTop(f, "JumpPadBase", -151.5, 7, -208, 5, 5, P.Steel)
	padBase:SetAttribute("HPLaunch", V(-16, 88, 0))
	local padTop = part(f, "JumpPad", V(4, 0.3, 4), CF(-151.5, 7.15, -208), C.Gold, { material = M.Neon })
	padTop:SetAttribute("HPLaunch", V(-16, 88, 0))
	sign(f, "JumpSign", "BOING!", V(-151.5, 7.55, -210.4), V(-151.5, 7.55, -190), 3, 1.2, C.Gold, C.Red)

	checkpoint(f, 3, X, 17, -208, 12, C.Gold)

	-- Moving platforms (slide side to side on the client).
	for i, z in { -220, -231, -242 } do
		local m = model(f, "MovingPlatform")
		slabTop(m, "Platform", X, 17, z, 7, 7, RAINBOW[i + 3])
		m:SetAttribute("HPMotion", "slide")
		m:SetAttribute("Axis", V(5, 0, 0))
		m:SetAttribute("Period", 4.2)
		m:SetAttribute("Phase", if i == 2 then math.pi else 0)
	end
	checkpoint(f, 4, X, 17, -254, 10, P.Sky)

	-- Spinning bar: jump over it! (pushes you, never hurts you)
	slabTop(f, "SpinFloor", X, 17, -275, 22, 22, P.Purple)
	local pillar = cyl(f, "SpinPillar", 2.2, 4, V(X, 19, -275), C.White)
	-- It stands on SpinFloor (top Y 17); the QA support check misses rotated
	-- cylinders (a backdrop hill used to hide that), so mark it as checked.
	pillar:SetAttribute("QAAllowFloat", true)
	local spinner = model(f, "SpinBar")
	local bar = part(spinner, "Bar", V(20, 1.2, 1.2), CF(X, 18.4, -275), C.Red)
	bar.CustomPhysicalProperties = PhysicalProperties.new(1, 0.3, 0.5)
	part(spinner, "Cap", V(2.6, 1.6, 2.6), CF(X, 18.4, -275), C.Gold, deco())
	spinMotion(spinner, V(X, 18.4, -275), 1.25)

	-- Rising blocks to the zipline tower.
	for i, s in { { 19, -291 }, { 21, -298 }, { 23, -305 } } do
		slabTop(f, "Climb", X, s[1], s[2], 5, 5, RAINBOW[i + 1])
	end
	checkpoint(f, 5, X, 25, -316, 10, P.Pink)
	for _, dx in { -4.4, 4.4 } do
		for _, dz in { -4.4, 4.4 } do
			part(f, "TowerLeg", V(1.2, 24, 1.2), CF(X + dx, 12, -316 + dz), C.White)
		end
	end

	-- Zipline from the tower to the finish.
	local zipFrom, zipTo = V(X, 33, -321.5), V(X, 12.5, -359)
	local zip = model(f, "Zipline")
	for _, dx in { -3, 3 } do
		part(zip, "Post", V(0.8, 9.5, 0.8), CF(X + dx, 29.75, -320.6), P.Steel)
	end
	part(zip, "TopBar", V(7, 0.8, 0.8), CF(X, 34.2, -320.6), P.Steel)
	rod(zip, "Cable", zipFrom, zipTo, 0.3, C.Dark, deco())
	part(zip, "EndPost", V(1, 12.5, 1), CF(X, 7.25, -360.5), P.Steel) -- stands on the finish pad
	local handle = part(zip, "Handle", V(2.4, 0.5, 0.5), CF(zipFrom - V(0, 1.6, 0)), C.Red)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "ZipPrompt"
	prompt.ActionText = "Zip down!"
	prompt.ObjectText = "Zipline"
	prompt.MaxActivationDistance = 9
	prompt.RequiresLineOfSight = false
	prompt:SetAttribute("HPKind", "zip")
	prompt:SetAttribute("From", zipFrom)
	prompt:SetAttribute("To", zipTo)
	prompt.Parent = handle

	-- Finish podium with a golden star.
	local fin = model(f, "Podium")
	local finishPad = disc(fin, "FinishPad", 18, 1, X, 0, -364, C.Gold, { material = M.Brick })
	finishPad:SetAttribute("HPFinish", true)
	part(fin, "Step1", V(10, 1.5, 4), CF(X, 1.75, -368), C.White)
	part(fin, "Step2", V(6, 3, 3.6), CF(X, 2.5, -370.6), C.Royal)
	local star = model(fin, "GoldStar")
	local starCenter = V(X, 9.5, -370.6)
	for _, spec in Geometry.star(CF(starCenter), 3, 1.25, 0.8) do
		part(
			star,
			"Star",
			spec.size,
			spec.cframe,
			C.Gold,
			deco({ class = spec.className, shape = spec.shape, material = M.Neon })
		)
	end
	spinMotion(star, starCenter, 1.1)
	local glow = Instance.new("PointLight")
	glow.Color = C.Gold
	glow.Range = 16
	glow.Brightness = 1.5
	glow.Parent = finishPad
	local confettiHost = part(fin, "ConfettiHost", V(1, 1, 1), CF(X, 12, -366), C.Gold, deco({ transparency = 1 }))
	local confetti = Instance.new("ParticleEmitter")
	confetti.Name = "Confetti"
	confetti.Enabled = false
	confetti.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, C.Red),
		ColorSequenceKeypoint.new(0.33, C.Gold),
		ColorSequenceKeypoint.new(0.66, P.Sky),
		ColorSequenceKeypoint.new(1, P.Pink),
	})
	confetti.Size = NumberSequence.new(0.45)
	confetti.Lifetime = NumberRange.new(2, 3)
	confetti.Speed = NumberRange.new(18, 28)
	confetti.SpreadAngle = Vector2.new(60, 60)
	confetti.Acceleration = V(0, -25, 0)
	confetti.Drag = 1
	confetti.RotSpeed = NumberRange.new(-200, 200)
	confetti.Parent = confettiHost
	sign(fin, "FinishSign", "HERO FINISH!", V(X, 4.9, -372.6), V(X, 4.9, -340), 7, 1.6, C.Royal, C.Gold)

	-- Soft mats under the high parts of the course.
	local matA =
		part(f, "SoftMat", V(34, 0.4, 16), CF(-155, 0.2, -208), P.Foam, { material = M.Fabric, shadow = false })
	local matB =
		part(f, "SoftMat", V(26, 0.42, 112), CF(X, 0.21, -270), P.Foam, { material = M.Fabric, shadow = false })
	matA:SetAttribute("HPSafetyMat", true)
	matB:SetAttribute("HPSafetyMat", true)

	lamp(f, -96, -199)
	lamp(f, -146, -366)
	for _, t in
		{
			{ -184, -226 },
			{ -186, -262 },
			{ -140, -238 },
			{ -140, -300 },
			{ -186, -332 },
			{ -136, -348 },
			{ -182, -362 },
		}
	do
		tree(f, t[1], t[2], rng:NextNumber(0.9, 1.25), rng)
	end
	-- The obby's floating platforms are meant to float (tells the QA harness).
	local floaters = {
		JumpSign = true,
		Step = true,
		JumpPadBase = true,
		JumpPad = true,
		Climb = true,
		SpinFloor = true,
		Platform = true,
	}
	for _, d in f:GetDescendants() do
		if d:IsA("BasePart") and (floaters[d.Name] or (d:GetAttribute("HPCheckpoint") or 0) > 1) then
			d:SetAttribute("QAAllowFloat", true)
		end
	end
	bench(f, facing(-150, -372, X, -364), C.Red)
	bench(f, facing(-176, -372, X, -364), C.Royal)
end

---------------------------------------------------------------------------
-- Picnic lawn
---------------------------------------------------------------------------

local function picnicTable(parent, x: number, z: number, yaw: number, color: Color3, umbrella: boolean)
	local m = model(parent, "PicnicTable")
	local cf = CF(x, 0, z) * CFrame.Angles(0, RAD(yaw), 0)
	part(m, "Top", V(6, 0.4, 3.4), cf * CF(0, 2.8, 0), color, { material = M.Wood })
	for _, dx in { -2.3, 2.3 } do
		part(m, "Leg", V(0.5, 2.6, 2.6), cf * CF(dx, 1.3, 0), P.PlankDark, { material = M.Wood })
	end
	for _, dz in { -2.6, 2.6 } do
		part(m, "Seat", V(6, 0.4, 1.2), cf * CF(0, 1.6, dz), P.Plank, { class = "Seat", material = M.Wood })
		part(m, "SeatLeg", V(0.6, 1.4, 0.9), cf * CF(0, 0.7, dz), P.PlankDark, { material = M.Wood })
	end
	if umbrella then
		cyl(m, "Pole", 0.3, 7, (cf * CF(0, 3.5, 0)).Position, C.White, deco())
		disc(m, "Canopy", 8, 0.5, x, 7, z, color, deco({ shadow = true }))
	end
	return m
end

local function blanket(parent, x: number, z: number, yaw: number, color: Color3)
	local m = model(parent, "Blanket")
	local cf = CF(x, 0, z) * CFrame.Angles(0, RAD(yaw), 0)
	part(m, "Cloth", V(7, 0.14, 5), cf * CF(0, 0.07, 0), color, { material = M.Fabric, shadow = false })
	for _, dx in { -1.5, 1.5 } do
		part(m, "Stripe", V(0.7, 0.16, 5.02), cf * CF(dx, 0.08, 0), C.White, deco({ material = M.Fabric }))
	end
	for _, dx in { -2.2, 2.2 } do
		part(m, "Cushion", V(2, 0.5, 2), cf * CF(dx, 0.4, 0.6), P.Cream, { class = "Seat", material = M.Fabric })
	end
	part(m, "Basket", V(1.6, 1, 1.1), cf * CF(0, 0.6, -1.4), P.Plank, { material = M.WoodPlanks })
	return m
end

local function buildPicnic(root: Instance, rng: Random)
	local f = folder(root, "Picnic")
	disc(f, "Lawn", 52, 0.06, -66, 0, -224, Color3.fromRGB(118, 200, 96), deco({ material = M.LeafyGrass }))
	picnicTable(f, -84, -216, 10, C.Red, true)
	picnicTable(f, -70, -228, -15, P.Sky, false)
	picnicTable(f, -52, -216, 5, C.Gold, true)
	picnicTable(f, -92, -234, 30, P.Mint, false)
	blanket(f, -62, -237, 12, C.Red)
	blanket(f, -78, -240, -20, P.Purple)
	blanket(f, -42, -228, 40, P.Sky)
	for _, t in { { -100, -224 }, { -104, -244 }, { -30, -222 }, { -58, -246 }, { -88, -250 } } do
		tree(f, t[1], t[2], rng:NextNumber(0.95, 1.3), rng)
	end
	for _, b in { { -40, -210 }, { -60, -211 }, { -80, -212 }, { -20, -236 }, { -74, -222 } } do
		flowerBed(f, b[1], b[2], rng)
	end
	for _, l in { { -30, -207.5 }, { -65, -209.5 }, { -86, -210 } } do
		lamp(f, l[1], l[2])
	end
	postSign(f, "PicnicSign", "SUNNY PICNIC LAWN", -24, -209, V(-24, 0, -196), 7, 1.8, 3.5, P.Lime, C.White)
end

---------------------------------------------------------------------------
-- Hill stairs and the Hero Lookout tower
---------------------------------------------------------------------------

local function buildLookout(root: Instance, rng: Random)
	local f = folder(root, "Lookout")
	local h = hill
	local cx, cz = -40, -330
	if h then
		cx, cz = h.center.X, h.center.Z
		-- Let players climb the hill: an invisible ball that matches it exactly.
		local collider = part(f, "HillCollider", h.part.Size, h.part.CFrame, C.Grass, {
			shape = Enum.PartType.Ball,
			transparency = 1,
			shadow = false,
			touch = false,
		})
		collider.CanQuery = false

		-- Stone stairs straight up the south face (each step's top is flat).
		local stairs = model(f, "HillStairs")
		local R, cy = h.radius, h.center.Y
		local prevD = math.sqrt(math.max(0, R * R - cy * cy)) + 0.6
		local prevY = 0
		local y = 1.2
		local topY = groundY(cx, cz)
		local i = 0
		while y < topY - 1 do
			local d = math.sqrt(math.max(0, R * R - (y - cy) ^ 2))
			local depth = math.max(prevD - d, 0.4) + 0.5
			local midD = (prevD + d) / 2
			local hgt = y - prevY + 0.8
			i += 1
			part(
				stairs,
				"HillStep",
				V(6, hgt, depth),
				CF(cx, y - hgt / 2, cz + midD),
				if i % 2 == 0 then P.Stone else P.StoneDark,
				{
					material = M.Slate,
				}
			)
			prevD, prevY = d, y
			y += 1.25
			if d < 13 then
				break
			end
		end
		for _, dd in { 70, 46, 24 } do
			lamp(f, cx + 5, cz + dd)
		end
		-- Trees dotted over the hill (not on the stairs).
		for k = 1, 11 do
			local a = RAD(k * (360 / 11) + 12)
			local dd = rng:NextNumber(32, 74)
			local tx, tz = cx + dd * math.cos(a), cz + dd * math.sin(a)
			if math.abs(tx - cx) > 8 or tz < cz then
				if tz > HeroPark.BOUNDS.minZ + 45 then
					tree(f, tx, tz, rng:NextNumber(1, 1.4), rng)
				end
			end
		end
	end

	local base = groundY(cx, cz)
	local T0 = base + 0.4
	local tower = model(f, "LookoutTower")
	disc(tower, "BasePad", 26, 1.2, cx, base - 0.8, cz, P.Stone, { material = M.Slate })
	local H = 30
	cyl(tower, "Core", 12, H, V(cx, T0 + H / 2, cz), P.Cream)
	for k, yy in { 7, 15, 23 } do
		cyl(tower, "Stripe", 12.4, 1.5, V(cx, T0 + yy, cz), if k == 2 then C.Royal else C.Red, deco())
	end
	-- Spiral stairs around the outside: 30 steps, 24 degrees and 1 stud each.
	-- Step 1 sits where the hill stairs arrive (south, +Z), so the way up is clear.
	for s = 1, H do
		local a = RAD(66 + s * 24)
		local r = 8.5
		part(
			tower,
			"Stair",
			V(5, 1, 4.2),
			CF(cx + r * math.cos(a), T0 + s - 0.5, cz + r * math.sin(a)) * CFrame.Angles(0, -a, 0),
			RAINBOW[(s - 1) % #RAINBOW + 1]
		)
	end
	-- Deck: sectors around the core top, leaving a gap above the last steps.
	local deckTop = T0 + H
	-- (Steps 25-30 run from 294 to 78 degrees; sectors 4..12 leave that open.)
	for k = 4, 12 do
		local a = RAD(k * 22.5 + 11.25)
		local chord = 2 * 12 * math.sin(RAD(11.25)) + 0.3
		local sector = CF(cx + 9 * math.cos(a), deckTop - 0.5, cz + 9 * math.sin(a)) * CFrame.Angles(0, -a, 0)
		part(tower, "Deck", V(6, 1, chord), sector, P.Plank, { material = M.WoodPlanks })
		part(tower, "Rail", V(0.4, 3, chord), sector * CF(2.8, 2, 0), C.White)
	end
	local edgeA = RAD(292.5)
	part(
		tower,
		"Rail",
		V(6, 3, 0.4),
		CF(cx + 9 * math.cos(edgeA), deckTop + 1.5, cz + 9 * math.sin(edgeA)) * CFrame.Angles(0, -edgeA, 0),
		C.White
	)
	-- Roof on four posts, and the spinning star (the landmark).
	for k = 0, 3 do
		local a = RAD(45 + k * 90)
		part(
			tower,
			"RoofPost",
			V(0.6, 8, 0.6),
			CF(cx + 4.4 * math.cos(a), deckTop + 4, cz + 4.4 * math.sin(a)),
			C.White
		)
	end
	disc(tower, "Roof", 13, 0.8, cx, deckTop + 8, cz, C.Red)
	disc(tower, "RoofTop", 8, 0.8, cx, deckTop + 8.8, cz, C.Gold)
	local star = model(tower, "TowerStar")
	local starCenter = V(cx, deckTop + 14, cz)
	for _, spec in Geometry.star(CF(starCenter), 4, 1.7, 1) do
		part(
			star,
			"Star",
			spec.size,
			spec.cframe,
			C.Gold,
			deco({ class = spec.className, shape = spec.shape, material = M.Neon })
		)
	end
	spinMotion(star, starCenter, 0.7)
	local starLight = Instance.new("PointLight")
	starLight.Color = C.Gold
	starLight.Range = 30
	starLight.Brightness = 2
	starLight.Parent = star:FindFirstChildWhichIsA("BasePart")

	-- Telescope on the deck, looking south over Brightville.
	local scope = model(tower, "Telescope")
	local sa = RAD(112)
	local sp = V(cx + 9 * math.cos(sa), deckTop, cz + 9 * math.sin(sa))
	local aim = (V(0, 0, 0) - V(sp.X, 0, sp.Z)).Unit
	cyl(scope, "Stand", 0.6, 3.4, sp + V(0, 1.7, 0), P.Steel)
	local tube = rod(scope, "Tube", sp + V(0, 3.7, 0) - aim * 1.3, sp + V(0, 4.2, 0) + aim * 1.5, 0.9, C.Royal)
	ball(scope, "Lens", 1.1, sp + V(0, 4.22, 0) + aim * 1.6, P.Crystal, deco({ material = M.Glass }))
	local look = Instance.new("ProximityPrompt")
	look.Name = "LookPrompt"
	look.ActionText = "Look"
	look.ObjectText = "Telescope"
	look.MaxActivationDistance = 8
	look.RequiresLineOfSight = false
	look:SetAttribute("HPKind", "telescope")
	look:SetAttribute("Eye", sp + V(0, 4.4, 0))
	look:SetAttribute("Target", V(0, 8, 0))
	look.Parent = tube

	postSign(
		f,
		"LookoutSign",
		"HERO LOOKOUT - best view in Brightville!",
		cx + 7,
		cz + 14,
		V(cx + 7, 0, cz + 40),
		7,
		2.2,
		base + 1.5,
		C.Royal,
		C.Gold
	)
end

---------------------------------------------------------------------------
-- Playground
---------------------------------------------------------------------------

local function buildPlayground(root: Instance, rng: Random)
	local f = folder(root, "Playground")
	part(f, "SoftFloor", V(64, 0.26, 48), CF(57, 0.13, -214), P.Teal, { material = M.Fabric, shadow = false })
	for _, spec in
		{
			{ V(64.8, 0.6, 0.8), CF(57, 0.3, -190) },
			{ V(64.8, 0.6, 0.8), CF(57, 0.3, -238) },
			{ V(0.8, 0.6, 48), CF(25, 0.3, -214) },
			{ V(0.8, 0.6, 48), CF(89, 0.3, -214) },
		}
	do
		part(f, "Curb", spec[1], spec[2], C.Gold, { shadow = false })
	end
	postSign(f, "PlaygroundSign", "WHIZZ-BANG PLAYGROUND", 27, -194, V(0, 0, -198), 8, 1.8, 4, P.Orange, C.White)

	-- Merry-go-round (spins on the client; you ride it).
	local mx, mz = 40, -204
	disc(f, "MerryBase", 16, 0.5, mx, 0.2, mz, P.Steel)
	local merry = model(f, "MerryGoRound")
	disc(merry, "Platform", 15, 0.7, mx, 0.7, mz, C.White)
	for k = 0, 3 do
		local a = RAD(k * 90 + 45)
		part(
			merry,
			"Sector",
			V(5.4, 0.12, 5.4),
			CF(mx + 3.4 * math.cos(a), 1.46, mz + 3.4 * math.sin(a)) * CFrame.Angles(0, -a + RAD(45), 0),
			RAINBOW[k * 2 + 1],
			deco()
		)
		local ua = RAD(k * 90)
		local ux, uz = mx + 5.4 * math.cos(ua), mz + 5.4 * math.sin(ua)
		part(merry, "Handle", V(0.35, 2.6, 0.35), CF(ux, 2.7, uz), C.Gold)
		beam(merry, "Bar", V(ux, 4, uz), V(mx, 4, mz), 0.35, C.Gold)
	end
	cyl(merry, "Pole", 1, 3.2, V(mx, 3, mz), C.Red)
	spinMotion(merry, V(mx, 0, mz), 0.9)

	-- Swings.
	local sx, sz = 72, -232
	for _, x in { sx - 10, sx + 10 } do
		beam(f, "SwingLeg", V(x, 0, sz - 3), V(x, 10, sz), 0.6, C.Red)
		beam(f, "SwingLeg", V(x, 0, sz + 3), V(x, 10, sz), 0.6, C.Red)
	end
	rod(f, "SwingBar", V(sx - 10.4, 10, sz), V(sx + 10.4, 10, sz), 0.7, C.Gold)
	for i, x in { sx - 6, sx, sx + 6 } do
		local swing = model(f, "Swing")
		for _, dx in { -0.9, 0.9 } do
			rod(swing, "Rope", V(x + dx, 9.8, sz), V(x + dx, 2.2, sz), 0.12, P.Steel, deco())
		end
		part(swing, "Seat", V(2.2, 0.3, 1.2), CF(x, 2, sz), RAINBOW[i + 3], { class = "Seat" })
		swing:SetAttribute("HPMotion", "swing")
		swing:SetAttribute("Pivot", CF(x, 10, sz))
		swing:SetAttribute("Amp", 0.42)
		swing:SetAttribute("Period", 3.2)
		swing:SetAttribute("Phase", i * 1.3)
	end

	-- Big spiral tube slide from a little tower.
	local tx, tz, topY = 84, -200, 12
	slabTop(f, "SlideDeck", tx, topY, tz, 8, 8, C.Royal)
	for _, dx in { -3.6, 3.6 } do
		for _, dz in { -3.6, 3.6 } do
			part(f, "SlideLeg", V(0.8, topY - 1, 0.8), CF(tx + dx, (topY - 1) / 2, tz + dz), C.White)
		end
	end
	local truss = part(f, "Ladder", V(2, topY, 2), CF(tx + 5, topY / 2, tz), C.Gold, { class = "TrussPart" })
	truss.Material = M.Metal
	part(f, "DeckRail", V(8, 2.4, 0.4), CF(tx, topY + 1.2, tz - 3.8), C.White)
	part(f, "DeckRail", V(8, 2.4, 0.4), CF(tx, topY + 1.2, tz + 3.8), C.White)
	for _, dz in { -3.6, 3.6 } do
		part(f, "RoofPost", V(0.5, 7, 0.5), CF(tx + 3.6, topY + 3.5, tz + dz), C.White)
	end
	part(f, "SlideRoof", V(9, 0.6, 9), CF(tx, topY + 7.2, tz), C.Red)
	local scx, scz, r = 72, -200, 6
	local segs, turn = 15, RAD(450)
	local slide = model(f, "TubeSlide")
	local endY = 0.9
	for k = 0, segs - 1 do
		local a0, a1 = turn * k / segs, turn * (k + 1) / segs
		local y0 = topY - (topY - endY) * k / segs
		local y1 = topY - (topY - endY) * (k + 1) / segs
		local p0 = V(scx + r * math.cos(a0), y0, scz + r * math.sin(a0))
		local p1 = V(scx + r * math.cos(a1), y1, scz + r * math.sin(a1))
		local cf = CFrame.lookAt((p0 + p1) / 2, p1)
		local len = (p1 - p0).Magnitude + 0.7
		-- Local +X points to the slide's centre (inner side); -X is the outer side.
		local floor = part(slide, "Chute", V(4.2, 0.4, len), cf * CF(0, -0.2, 0), C.Gold)
		floor.CustomPhysicalProperties = PhysicalProperties.new(0.7, 0.05, 0.2, 100, 1)
		part(slide, "InnerWall", V(0.4, 1.2, len), cf * CF(2.2, 0.4, 0), C.Royal)
		if k > 0 then -- the first piece stays open on the deck side so you can get in
			part(slide, "OuterWall", V(0.4, 5.4, len), cf * CF(-2.2, 2.5, 0), C.Royal)
			part(slide, "Tube", V(4.8, 0.3, len), cf * CF(0, 5.4, 0), P.Sky, deco({ transparency = 0.35 }))
		end
	end
	part(f, "RunOut", V(8, 0.3, 4.4), CF(scx - 5, 0.4, scz + r), P.Foam, { material = M.Fabric, shadow = false })
	sign(f, "SlideSign", "SUPER TUBE", V(tx, topY + 7.9, tz + 4.55), V(tx, topY + 7.9, tz + 20), 6, 1.2, C.Red, C.White)

	-- Sandpit.
	local px, pz = 40, -228
	part(f, "Sand", V(14, 0.5, 12), CF(px, 0.25, pz), P.Sand, { material = M.Sand, shadow = false })
	for _, spec in
		{
			{ V(15, 0.9, 0.8), CF(px, 0.45, pz - 6.4) },
			{ V(15, 0.9, 0.8), CF(px, 0.45, pz + 6.4) },
			{ V(0.8, 0.9, 12), CF(px - 7.1, 0.45, pz) },
			{ V(0.8, 0.9, 12), CF(px + 7.1, 0.45, pz) },
		}
	do
		part(f, "SandBorder", spec[1], spec[2], P.Plank, { material = M.Wood })
	end
	cyl(f, "Castle", 2.4, 1.6, V(px - 2, 1.3, pz - 1), P.Sand:Lerp(C.Wood, 0.3), { material = M.Sand })
	cyl(f, "CastleTop", 1.4, 1.2, V(px - 2, 2.7, pz - 1), P.Sand:Lerp(C.Wood, 0.3), { material = M.Sand })
	cyl(f, "Bucket", 1.1, 1.2, V(px + 2.5, 1.1, pz + 2), C.Red, deco())
	part(f, "Spade", V(0.3, 0.1, 2), CF(px + 3.6, 0.56, pz + 0.5) * CFrame.Angles(0, RAD(30), 0), P.Sky, deco())

	-- Spring riders (bob on the client).
	for i, spot in { { 54, -224 }, { 60, -224 } } do
		local x, z = spot[1], spot[2]
		disc(f, "RiderBase", 2.4, 0.3, x, 0.26, z, P.Steel)
		local rider = model(f, "SpringRider")
		cyl(rider, "Spring", 0.8, 1.8, V(x, 1.4, z), C.White)
		part(rider, "Body", V(1.6, 1.6, 3.2), CF(x, 2.9, z), if i == 1 then P.Lime else P.Purple)
		ball(rider, "Head", 1.7, V(x, 3.9, z - 1.7), if i == 1 then P.Lime else P.Purple)
		part(rider, "Seat", V(1.3, 0.3, 1.3), CF(x, 3.85, z + 0.3), C.Red, { class = "Seat" })
		rider:SetAttribute("HPMotion", "bob")
		rider:SetAttribute("Amp", 0.25)
		rider:SetAttribute("Period", 1.4)
		rider:SetAttribute("Phase", i)
	end

	bench(f, facing(30, -235, 40, -228), C.Royal)
	bench(f, facing(52, -236, 60, -226), C.Red)
	bench(f, facing(86, -228, 72, -232), P.Mint)
	lamp(f, 23, -236)
	lamp(f, 91, -192)
	lamp(f, 91, -236)
	for _, t in { { 108, -198 }, { 130, -206 }, { 128, -232 }, { 20, -244 } } do
		tree(f, t[1], t[2], rng:NextNumber(0.95, 1.3), rng)
	end
end

---------------------------------------------------------------------------
-- Splash pad
---------------------------------------------------------------------------

local function buildSplash(root: Instance, rng: Random)
	local f = folder(root, "Splash")
	local x, z = HeroPark.Spots.Splash.X, HeroPark.Spots.Splash.Z
	disc(f, "Pad", 30, 0.3, x, 0, z, P.PadBlue, { material = M.Concrete, shadow = false })
	disc(f, "Ring", 20, 0.34, x, 0, z, C.White, deco())
	disc(f, "Center", 12, 0.38, x, 0, z, P.Sky, deco())
	-- Mushroom fountain in the middle.
	cyl(f, "Stem", 1.4, 6, V(x, 3.3, z), C.White)
	local cap = disc(f, "Cap", 7, 0.8, x, 6.2, z, C.Red)
	spray(cap, 6, 60, Enum.NormalId.Bottom)
	for k = 0, 2 do
		ball(
			f,
			"Dot",
			1.2,
			V(x + 2.4 * math.cos(RAD(k * 120)), 7.05, z + 2.4 * math.sin(RAD(k * 120))),
			C.White,
			deco()
		)
	end
	-- Ground jets in two groups that take turns (client).
	for k = 0, 7 do
		local a = RAD(k * 45)
		local jx, jz = x + 9.5 * math.cos(a), z + 9.5 * math.sin(a)
		local nozzle = disc(f, "Jet", 1.2, 0.3, jx, 0.3, jz, C.Gold, deco({ material = M.Metal }))
		local e = spray(nozzle, 30, 45, Enum.NormalId.Top)
		e:SetAttribute("HPJetGroup", k % 2 + 1)
	end
	-- Two spray arches.
	for _, s in { -1, 1 } do
		local ax = x + 12.5 * s
		local legL, legR = V(ax, 0, z - 2.5), V(ax, 0, z + 2.5)
		beam(f, "ArchLeg", legL, legL + V(0, 6, 0), 0.6, P.Orange)
		beam(f, "ArchLeg", legR, legR + V(0, 6, 0), 0.6, P.Orange)
		local top = part(f, "ArchTop", V(0.6, 0.6, 5.6), CF(ax, 6.2, z), P.Orange)
		spray(top, 3, 40, Enum.NormalId.Bottom)
	end
	postSign(f, "SplashSign", "SPLASH ZONE", x - 20, z + 5, V(0, 0, -200), 6, 1.6, 3, P.Sky, C.White)
	bench(f, facing(x + 18, z + 6, x, z), P.Pink)
	bench(f, facing(x + 18, z - 6, x, z), P.Mint)
	lamp(f, x - 16, z - 6)
	lamp(f, x + 17, z + 13)
	for _, t in { { 136, -246 }, { 140, -272 }, { 62, -262 } } do
		tree(f, t[1], t[2], rng:NextNumber(0.95, 1.25), rng)
	end
end

---------------------------------------------------------------------------
-- Pond, dock, boats, lily pads, the falls and the secret cave
---------------------------------------------------------------------------

local POND_R = 28
local WATER_TOP = 4

local function boat(parent, center: Vector3, radius: number, angle: number, color: Color3, index: number)
	local m = model(parent, "PaddleBoat")
	-- Same frame the client uses: rotate about the pond centre, boat at local +X, nose = -Z.
	local frame = CF(center) * CFrame.Angles(0, angle, 0) * CF(radius, 0, 0)
	part(m, "Hull", V(5, 1.4, 7), frame * CF(0, WATER_TOP + 0.2, 0), color)
	part(m, "Back", V(5, 1.6, 0.6), frame * CF(0, WATER_TOP + 1.5, 3.2), C.White)
	cyl(m, "Neck", 0.9, 3, (frame * CF(0, WATER_TOP + 2.2, -3)).Position, C.White)
	ball(m, "Head", 1.6, (frame * CF(0, WATER_TOP + 3.9, -3.2)).Position, C.White)
	part(m, "Beak", V(0.5, 0.4, 0.8), frame * CF(0, WATER_TOP + 3.8, -4.2), P.Orange, deco())
	for _, dx in { -1.2, 1.2 } do
		local seat =
			part(m, "Seat", V(1.8, 0.4, 1.8), frame * CF(dx, WATER_TOP + 1.1, 0.8), P.Cream, { class = "Seat" })
		seat:SetAttribute("HPBoatSeat", index)
	end
	part(m, "Paddle", V(1.4, 2.4, 2.4), frame * CF(2.8, WATER_TOP + 0.6, 1.2), C.Gold, {
		shape = Enum.PartType.Cylinder,
	})
	spinMotion(m, center, 2 * math.pi / 60, 0.12)
	m:SetAttribute("HPBoat", index)
	return m
end

local function buildPond(root: Instance, rng: Random)
	local f = folder(root, "Pond")
	local center = HeroPark.Spots.Pond
	local cx, cz = center.X, center.Z
	disc(f, "PondBed", POND_R * 2, 0.3, cx, 0, cz, P.Sand:Lerp(P.Soil, 0.3), { material = M.Sand, shadow = false })

	-- Water: real terrain water you can swim in (a part if terrain fails).
	local okWater = pcall(function()
		workspace.Terrain:FillCylinder(CF(cx, WATER_TOP / 2, cz), WATER_TOP, POND_R - 1.5, M.Water)
	end)
	if not okWater then
		disc(f, "Water", POND_R * 2 - 2, WATER_TOP - 0.3, cx, 0.3, cz, C.Water, deco({ transparency = 0.35 }))
	end

	-- Stone rim.
	local n = 20
	for k = 0, n - 1 do
		local a = RAD((k + 0.5) * 360 / n)
		local chord = 2 * (POND_R + 1.2) * math.sin(math.pi / n) + 0.6
		part(
			f,
			"Rim",
			V(2.4, WATER_TOP + 0.6, chord),
			CF(cx + (POND_R + 1.2) * math.cos(a), (WATER_TOP + 0.6) / 2, cz + (POND_R + 1.2) * math.sin(a))
				* CFrame.Angles(0, -a, 0),
			if k % 2 == 0 then P.Stone else P.StoneDark,
			{ material = M.Slate }
		)
	end
	-- Steps up onto the rim by the splash pad.
	for i, s in { { 1.6, 3.2 }, { 3.2, 1.6 } } do
		part(f, "RimStep", V(3.4, s[1], 1.8), CF(cx + 8, s[1] / 2, cz + POND_R + 2.4 + s[2] - 0.6 * i), P.Stone, {
			material = M.Slate,
		})
	end

	-- Lily pads around the east side: hop from the south rim to the falls.
	for k = 0, 8 do
		local a = RAD(80 - k * (165 / 8))
		local lx, lz = cx + 22 * math.cos(a), cz + 22 * math.sin(a)
		disc(f, "LilyPad", 5, 0.4, lx, WATER_TOP + 0.2, lz, P.Lily)
		if k % 3 == 1 then
			ball(f, "LilyFlower", 1.1, V(lx + 1, WATER_TOP + 1, lz), P.Pink, deco())
		end
	end

	-- Dock and stairs on the west shore.
	local dock = model(f, "Dock")
	local deckTop = WATER_TOP + 1.2
	part(dock, "Deck", V(20, 0.6, 8), CF(72, deckTop - 0.3, cz), P.Plank, { material = M.WoodPlanks })
	for _, dz in { -2.4, 0, 2.4 } do
		part(dock, "Plank", V(20, 0.05, 0.25), CF(72, deckTop + 0.02, cz + dz), P.PlankDark, deco())
	end
	for _, px in { 63, 67, 79 } do -- (clear of the stone rim at x 69.6..72)
		for _, dz in { -3.6, 3.6 } do
			cyl(
				dock,
				"Post",
				0.8,
				deckTop + 0.8,
				V(px, (deckTop + 0.8) / 2, cz + dz),
				P.PlankDark,
				{ material = M.Wood }
			)
		end
	end
	for i = 1, 4 do
		local top = deckTop * i / 4
		part(dock, "Stair", V(1.6, top, 8), CF(62 - (4 - i) * 1.6 - 0.8, top / 2, cz), P.Plank, { material = M.Wood })
	end
	local bell = part(dock, "BoatPost", V(1, 4, 1), CF(66, deckTop + 2, cz - 3.4), C.Red)
	local boatPrompt = Instance.new("ProximityPrompt")
	boatPrompt.Name = "BoatPrompt"
	boatPrompt.ActionText = "Ride a paddle boat"
	boatPrompt.ObjectText = "Swan Boats"
	boatPrompt.MaxActivationDistance = 10
	boatPrompt.RequiresLineOfSight = false
	boatPrompt:SetAttribute("HPKind", "boat")
	boatPrompt.Parent = bell
	sign(
		dock,
		"BoatSign",
		"SWAN BOATS - free rides! Jump to hop off.",
		V(66, deckTop + 5.2, cz - 3.4),
		V(40, deckTop + 5.2, cz - 3.4),
		6,
		2,
		P.Sky,
		C.White
	)
	postSign(
		dock,
		"HintSign",
		"Some say a hero once found something behind the falls...",
		52,
		cz + 13,
		V(52, 0, cz + 40),
		6,
		2.2,
		2.5,
		C.White,
		C.Royal
	)

	local boats = folder(f, "Boats")
	for i, color in { C.Red, P.Purple, P.Lime } do
		boat(boats, V(cx, 0, cz), 15, (i - 1) * 2 * math.pi / 3, color, i)
	end

	lamp(f, 58, cz - 6)
	lamp(f, cx + 24, cz + 30)
	for _, t in { { 58, -330 }, { 62, -352 }, { 138, -305 }, { 138, -334 }, { 140, -360 } } do
		tree(f, t[1], t[2], rng:NextNumber(1, 1.35), rng)
	end
	for _, b in { { 60, -282 }, { 136, -290 }, { 70, -340 } } do
		flowerBed(f, b[1], b[2], rng)
	end
end

local function buildFalls(root: Instance)
	local f = folder(root, "Falls")
	local x = HeroPark.Spots.Pond.X
	local front = -336 -- just behind the pond rim (its outer edge reaches z -335.4)
	local rock = { material = M.Slate }
	-- Cliff blocks around a hollow cave (inside: X 94..106, Z -335..-352, Y 5..13).
	part(f, "CaveFloor", V(16, 5, 19), CF(x, 2.5, front - 9.5), P.Rock, rock)
	part(f, "CliffLeft", V(18, 20, 25), CF(x - 15, 10, front - 12.5), P.Rock, rock)
	part(f, "CliffRight", V(18, 20, 25), CF(x + 15, 10, front - 12.5), P.Rock, rock)
	part(f, "CliffBack", V(12, 20, 8), CF(x, 10, front - 21), P.Rock, rock)
	part(f, "CaveRoof", V(12, 7, 17), CF(x, 16.5, front - 8.5), P.Rock, rock)
	part(f, "CliffTop", V(36, 6, 18), CF(x, 23, front - 16), P.Rock:Lerp(C.Leaf, 0.15), rock)
	part(f, "Boulder", V(9, 8, 9), CF(x - 20, 4, front - 2) * CFrame.Angles(0, RAD(25), RAD(8)), P.StoneDark, rock)
	part(f, "Boulder", V(8, 7, 8), CF(x + 20, 3.5, front - 2) * CFrame.Angles(0, RAD(-20), RAD(-6)), P.StoneDark, rock)
	part(f, "Boulder", V(10, 6, 10), CF(x - 12, 28, front - 18) * CFrame.Angles(0, RAD(40), 0), P.Rock, rock)
	ball(f, "Bush", 6, V(x + 13, 27, front - 12), C.Leaf, deco({ material = M.LeafyGrass, shadow = true }))
	ball(f, "Bush", 5, V(x - 15, 21.5, front - 3), C.Leaf, deco({ material = M.LeafyGrass, shadow = true }))

	-- Water: a stream on top, a small upper fall and the big curtain over the cave mouth.
	local water = deco({ transparency = 0.3, material = M.Glass })
	part(f, "Stream", V(8, 0.3, 8), CF(x, 20.15, front - 3.5), C.Water, water)
	part(f, "UpperFall", V(8, 6, 0.3), CF(x, 23, front - 6.9), C.Water, water)
	part(f, "Curtain", V(13, 17, 0.4), CF(x, 12.5, front + 0.25), C.Water, water)
	local top = part(f, "FallTop", V(13, 0.4, 0.6), CF(x, 20.8, front + 0.25), C.White, deco({ transparency = 1 }))
	local streaks = Instance.new("ParticleEmitter")
	streaks.Name = "FallStreaks"
	streaks.EmissionDirection = Enum.NormalId.Bottom
	streaks.Color = ColorSequence.new(Color3.fromRGB(235, 248, 255), Color3.fromRGB(150, 210, 255))
	streaks.Size = NumberSequence.new(0.9, 0.6)
	streaks.Transparency = NumberSequence.new(0.2, 0.8)
	streaks.Lifetime = NumberRange.new(0.8, 1)
	streaks.Speed = NumberRange.new(14, 18)
	streaks.Acceleration = V(0, -12, 0)
	streaks.SpreadAngle = Vector2.new(2, 2)
	streaks.Rate = 70
	streaks.Parent = top
	local foamHost =
		part(f, "Foam", V(13, 0.4, 3), CF(x, WATER_TOP + 0.2, front + 2), C.White, deco({ transparency = 1 }))
	local foam = Instance.new("ParticleEmitter")
	foam.Name = "Mist"
	foam.EmissionDirection = Enum.NormalId.Top
	foam.Color = ColorSequence.new(C.White)
	foam.Size = NumberSequence.new(1.5, 4)
	foam.Transparency = NumberSequence.new(0.4, 1)
	foam.Lifetime = NumberRange.new(1, 1.6)
	foam.Speed = NumberRange.new(2, 4)
	foam.SpreadAngle = Vector2.new(40, 40)
	foam.Rate = 25
	foam.Parent = foamHost

	-- The secret cave.
	local cave = model(f, "SecretCave")
	local floorTop = 5
	for i, spec in { { -4.6, -340, 25 }, { 4.8, -344, -20 }, { -4.2, -349, 15 }, { 4.4, -350, -35 } } do
		local crystal = part(
			cave,
			"Crystal",
			V(1, 3 + i % 2, 1),
			CF(x + spec[1], floorTop + 1.5, spec[2]) * CFrame.Angles(RAD(spec[3]), RAD(i * 40), RAD(spec[3] / 2)),
			if i % 2 == 0 then P.Crystal else P.Purple,
			deco({ material = M.Neon })
		)
		if i == 1 then
			local l = Instance.new("PointLight")
			l.Color = P.Crystal
			l.Range = 18
			l.Brightness = 1.6
			l.Parent = crystal
		end
	end
	local chestPos = HeroPark.Spots.Chest
	local chest = model(cave, "TreasureChest")
	local body = part(chest, "Body", V(4, 2, 2.6), CF(chestPos + V(0, 1, 0)), P.PlankDark, { material = M.Wood })
	-- Lid hinged at the back (-Z), propped open.
	part(
		chest,
		"Lid",
		V(4, 0.8, 2.6),
		CF(chestPos + V(0, 2, -1.3)) * CFrame.Angles(RAD(-50), 0, 0) * CF(0, 0.4, 1.3),
		P.Plank,
		{ material = M.Wood }
	)
	part(chest, "Band", V(4.1, 0.3, 2.7), CF(chestPos + V(0, 1.6, 0)), C.Gold, deco({ material = M.Metal }))
	ball(chest, "Coins", 2.6, chestPos + V(0, 2, 0), C.Gold, deco({ material = M.Neon }))
	part(chest, "Lock", V(0.6, 0.7, 0.2), CF(chestPos + V(0, 1.6, 1.36)), C.Gold, deco({ material = M.Metal }))
	local sparkle = Instance.new("Sparkles")
	sparkle.SparkleColor = C.Gold
	sparkle.Parent = body
	local chestPrompt = Instance.new("ProximityPrompt")
	chestPrompt.Name = "ChestPrompt"
	chestPrompt.ActionText = "Open"
	chestPrompt.ObjectText = "Treasure Chest"
	chestPrompt.HoldDuration = 0.6
	chestPrompt.MaxActivationDistance = 8
	chestPrompt.RequiresLineOfSight = false
	chestPrompt:SetAttribute("HPKind", "chest")
	chestPrompt.Parent = body
	sign(
		cave,
		"CaveSign",
		"SECRET FALLS CAVE - only true heroes find it!",
		V(x, floorTop + 5, front - 16.8),
		V(x, floorTop + 5, front),
		9,
		2,
		P.Purple,
		C.Gold
	)
end

---------------------------------------------------------------------------
-- Extra trees, so no view is empty
---------------------------------------------------------------------------

local function buildGreenery(root: Instance, rng: Random)
	local f = folder(root, "Greenery")
	for _, t in
		{
			{ -28, -186 },
			{ 40, -183 },
			{ -186, -196 },
			{ 150, -196 },
			{ 170, -214 },
			{ 186, -196 },
			{ -150, -190 },
			{ 46, -252 },
			{ 18, -262 },
			{ -6, -258 },
		}
	do
		tree(f, t[1], t[2], rng:NextNumber(0.95, 1.35), rng)
	end
	for _, b in { { 26, -252 }, { -14, -232 }, { 120, -200 }, { 150, -226 } } do
		flowerBed(f, b[1], b[2], rng)
	end
end

---------------------------------------------------------------------------
-- Build
---------------------------------------------------------------------------

-- Builds Hero Park unless workspace.HeroPark already exists. Returns the root model.
function HeroPark.build(): Model
	local existing = workspace:FindFirstChild(HeroPark.ROOT_NAME)
	if existing then
		return existing :: Model
	end
	partCount = 0
	pathIndex = 0
	hill = findHill()
	local rng = Random.new(7311)
	local root = Instance.new("Model")
	root.Name = HeroPark.ROOT_NAME

	local function try(name: string, fn: (Instance, Random) -> ())
		local ok, err = pcall(fn, root, rng)
		if not ok then
			warn(string.format("[HeroPark] %s failed: %s", name, tostring(err)))
		end
	end
	try("Entrance", buildEntrance)
	try("Paths", buildPaths)
	try("Course", buildCourse)
	try("Picnic", buildPicnic)
	try("Lookout", buildLookout)
	try("Playground", buildPlayground)
	try("Splash", buildSplash)
	try("Pond", buildPond)
	try("Falls", function(r)
		buildFalls(r)
	end)
	try("Greenery", buildGreenery)

	root:SetAttribute("PartCount", partCount)
	root.Parent = workspace
	return root
end

function HeroPark.partCount(): number
	return partCount
end

---------------------------------------------------------------------------
-- Server runtime: checkpoints, finish, boats, chest, lamps
---------------------------------------------------------------------------

type Progress = { touched: { [number]: boolean }, last: number, startedAt: number }

local progress: { [Player]: Progress } = {}
local best: { [Player]: number } = {}
local touchGate: { [Player]: number } = {}
local event: RemoteEvent? = nil
local initialized = false

local function tell(player: Player, kind: string, payload: any?)
	if event and player.Parent == Players then
		event:FireClient(player, kind, payload)
	end
end

local function playerFromHit(hit: BasePart): (Player?, Model?)
	local character = hit.Parent
	if not character or not character:IsA("Model") then
		return nil, nil
	end
	local player = Players:GetPlayerFromCharacter(character)
	if not player then
		return nil, nil
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return nil, nil
	end
	return player, character
end

-- Lazily loaded (they need the game services to be running).
local services: { Glow: any, Data: any }? = nil
local function getServices()
	if not services then
		local server = script.Parent.Parent
		services = {
			Glow = require(server.games.GlowService),
			Data = require(server.DataService),
		}
	end
	return services :: { Glow: any, Data: any }
end

-- Gives a one-time reward. Returns true the first time only.
local function grantOnce(player: Player, id: string, amount: number, reason: string): boolean
	local s = getServices()
	local data = s.Data.get(player)
	if not data or data.found[id] then
		return false
	end
	s.Data.markFound(player, id)
	s.Glow.grant(player, amount, reason, true)
	return true
end

local function wireCourse(root: Instance)
	local course = root:FindFirstChild("Course")
	if not course then
		return
	end
	local pads: { [number]: BasePart } = {}
	for _, d in course:GetDescendants() do
		if d:IsA("BasePart") then
			local index = d:GetAttribute("HPCheckpoint")
			if type(index) == "number" then
				pads[index] = d
			end
		end
	end

	for index, pad in pads do
		pad.Touched:Connect(function(hit)
			local player = playerFromHit(hit)
			if not player then
				return
			end
			local now = os.clock()
			local p = progress[player]
			if index == 1 then
				-- Standing on the start (re)starts the run and the timer.
				if not p or p.last ~= 1 or now - p.startedAt > 0.5 then
					local fresh = not p or p.last ~= 1
					progress[player] = { touched = { [1] = true }, last = 1, startedAt = now }
					if fresh then
						tell(player, "checkpoint", { index = 1, total = HeroPark.CHECKPOINTS })
					end
				end
			elseif p and not p.touched[index] then
				p.touched[index] = true
				p.last = math.max(p.last, index)
				tell(player, "checkpoint", { index = index, total = HeroPark.CHECKPOINTS })
			end
		end)
	end

	-- Soft mats send you back to your last checkpoint (only once you started).
	for _, d in course:GetDescendants() do
		if d:IsA("BasePart") and d:GetAttribute("HPSafetyMat") then
			d.Touched:Connect(function(hit)
				local player, character = playerFromHit(hit)
				local p = player and progress[player]
				if not player or not character or not p then
					return
				end
				local now = os.clock()
				if now - (touchGate[player] or 0) < 1 then
					return
				end
				touchGate[player] = now
				local pad = pads[p.last]
				if pad then
					character:PivotTo(CF(pad.CFrame.Position + V(0, 4, 0)) * CFrame.Angles(0, RAD(90), 0))
					tell(player, "back", { index = p.last })
				end
			end)
		end
	end

	local finish = course:FindFirstChild("FinishPad", true)
	if finish and finish:IsA("BasePart") then
		local finishPos = finish.CFrame.Position
		finish.Touched:Connect(function(hit)
			local player = playerFromHit(hit)
			local p = player and progress[player]
			if not player or not p then
				return
			end
			for i = 1, HeroPark.CHECKPOINTS do
				if not p.touched[i] then
					return
				end
			end
			local s = getServices()
			local distance = s.Glow.distanceTo(player, finishPos)
			if not distance or distance > 20 then
				return
			end
			local seconds = os.clock() - p.startedAt
			progress[player] = nil
			if seconds < HeroPark.MIN_COURSE_SECONDS then
				return
			end
			local record = best[player]
			local isBest = not record or seconds < record
			if isBest then
				best[player] = seconds
			end
			local first = grantOnce(player, HeroPark.COURSE_ID, HeroPark.COURSE_REWARD, "Hero Course")
			tell(player, "finish", {
				seconds = math.floor(seconds * 10) / 10,
				best = math.floor((best[player] or seconds) * 10) / 10,
				newBest = isBest,
				first = first,
				reward = if first then HeroPark.COURSE_REWARD else 0,
			})
		end)
	end
end

local function findPrompt(root: Instance, kind: string): ProximityPrompt?
	for _, d in root:GetDescendants() do
		if d:IsA("ProximityPrompt") and d:GetAttribute("HPKind") == kind then
			return d
		end
	end
	return nil
end

-- Where a boat is on everyone's screen right now (same maths as the client).
local function boatPosition(boatModel: Model, hull: BasePart, now: number): Vector3
	local center = boatModel:GetAttribute("Center")
	local speed = boatModel:GetAttribute("Speed")
	if typeof(center) ~= "Vector3" or type(speed) ~= "number" then
		return hull.CFrame.Position
	end
	local offset = CF(center):ToObjectSpace(hull.CFrame)
	return (CF(center) * CFrame.Angles(0, (speed * now) % (2 * math.pi), 0) * offset).Position
end

local function wireBoats(root: Instance, RateLimiter: any)
	local prompt = findPrompt(root, "boat")
	if not prompt then
		return
	end
	local limiter = RateLimiter.new(12, 60, 1)
	local post = prompt.Parent :: BasePart
	local dockEnd = V(84, 0, HeroPark.Spots.Pond.Z)
	prompt.Triggered:Connect(function(player: Player)
		if not limiter:check(player.UserId) then
			return
		end
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not humanoid or humanoid.Health <= 0 or humanoid.Sit then
			return
		end
		local distance = getServices().Glow.distanceTo(player, post.CFrame.Position)
		if not distance or distance > 16 then
			return
		end
		local now = workspace:GetServerTimeNow()
		local bestSeat, bestDistance = nil, math.huge
		for _, d in root:GetDescendants() do
			if d:IsA("Seat") and d:GetAttribute("HPBoatSeat") and not d.Occupant then
				local boatModel = d.Parent :: Model
				local hull = boatModel:FindFirstChild("Hull") :: BasePart?
				if hull then
					local pos = boatPosition(boatModel, hull, now)
					local dist = (V(pos.X, 0, pos.Z) - dockEnd).Magnitude
					if dist < bestDistance then
						bestSeat, bestDistance = d, dist
					end
				end
			end
		end
		if bestSeat then
			bestSeat:Sit(humanoid)
		else
			tell(player, "boatsFull")
		end
	end)
end

local function wireChest(root: Instance, RateLimiter: any)
	local prompt = findPrompt(root, "chest")
	if not prompt then
		return
	end
	local limiter = RateLimiter.new(10, 60, 1)
	local chest = prompt.Parent :: BasePart
	local chestPos = chest.CFrame.Position
	prompt.Triggered:Connect(function(player: Player)
		if not limiter:check(player.UserId) then
			return
		end
		local distance = getServices().Glow.distanceTo(player, chestPos)
		if not distance or distance > 14 then
			return
		end
		local first = grantOnce(player, HeroPark.CAVE_ID, HeroPark.CAVE_REWARD, "Secret Falls Cave")
		tell(player, "chest", { first = first, reward = if first then HeroPark.CAVE_REWARD else 0 })
	end)
end

local function runLamps(root: Instance)
	local lights: { { bulb: BasePart, light: PointLight } } = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Model") and CollectionService:HasTag(d, lampTag) then
			local bulb = d:FindFirstChild("Bulb")
			local light = bulb and bulb:FindFirstChildOfClass("PointLight")
			if bulb and light then
				table.insert(lights, { bulb = bulb :: BasePart, light = light })
			end
		end
	end
	local lastNight: boolean? = nil
	task.spawn(function()
		while root.Parent do
			local t = Lighting.ClockTime
			local night = t >= 18 or t < 6.3
			if night ~= lastNight then
				lastNight = night
				for _, l in lights do
					l.light.Enabled = night
					l.bulb.Material = if night then M.Neon else M.SmoothPlastic
				end
			end
			task.wait(2)
		end
	end)
end

function HeroPark.start(root: Instance)
	local remotes = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotes then
		remotes = Instance.new("Folder")
		remotes.Name = "Remotes"
		remotes.Parent = ReplicatedStorage
	end
	local ev = remotes:FindFirstChild("HeroPark")
	if not ev then
		ev = Instance.new("RemoteEvent")
		ev.Name = "HeroPark"
		ev.Parent = remotes
	end
	event = ev :: RemoteEvent

	local RateLimiter = require(script.Parent.Parent.RateLimiter)
	wireCourse(root)
	wireBoats(root, RateLimiter)
	wireChest(root, RateLimiter)
	runLamps(root)

	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(function()
			progress[player] = nil
		end)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		progress[player] = nil
		best[player] = nil
		touchGate[player] = nil
	end)
end

function HeroPark.init()
	if initialized then
		return
	end
	initialized = true
	local root = HeroPark.build()
	print(string.format("[HeroPark] ready (%d parts)", root:GetAttribute("PartCount") or partCount))
	HeroPark.start(root)
end

return HeroPark
